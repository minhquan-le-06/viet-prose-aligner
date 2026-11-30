"""Triage: LLM judge on every MAP bead + LLM re-grouping of uncertain regions -> auto / llm / human.

Two steps around one Kaggle run (kaggle/llm.py):
  triage-requests: 05_align.jsonl -> llm_requests.jsonl   (judge prompts + region prompts)
  triage:          llm_raw.jsonl  -> 06_triage.jsonl, triage_report.md

Region = maximal run of MAP beads with posterior < tau or of null type (0-1 / 1-0), extended by one bead
on each side; overlapping regions are merged. Its outer grid points lie on confident beads, so it can be
re-grouped on its own sub-lattice ("box").

Region prompt: the Hán sentences H1..Hn (with MT) and the Việt text with its clauses numbered [1]..[m];
the LLM answers, for every Hán sentence, the number of the clause it ends on ({"ends": [...]}, one integer
per sentence, non-decreasing) plus a label per sentence. Hán k takes clauses (ends[k-1], ends[k]]; an
empty range means Hán k shares the previous row (label ok: merged into it) or is untranslated (1-0);
clauses after the last end are additions (0-x). parse_ends() turns that into groups; the older
{"groups": [...]} answer format is still accepted (parse_groups).
The groups become hard links on the box lattice:
  - a group whose shape is a bead type becomes exactly that bead; any other group (e.g. 1-4, 0-2, 3-2)
    is split by the best path of the scorer inside the group;
  - `p_llm` of a bead = its posterior when the links at its own group's two ends are released
    (the neighbouring groups stay fixed): how much the scorer agrees with this local choice.
  - `posterior` of a bead = posterior on the box with no inner links (only the region ends fixed).

Status rule (status()):
  null bead (0-1, 1-0)                                       -> human
  region bead, grouping parsed, label ok, (bead on MAP or p_llm >= tau) -> llm
  posterior >= tau and judge ok                              -> auto
  otherwise                                                  -> human
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

from . import align
from .io import read_jsonl, write_jsonl

LABELS = ("ok", "OMISSION", "ADDITION", "MISSING")

JUDGE_SYS = (
    "Bạn là người kiểm định song ngữ Hán–Việt. Mỗi lần nhận một cặp: vế Hán (văn cổ), một bản dịch máy để "
    "tham khảo nghĩa (có thể sai tên riêng), và vế Việt (bản dịch in trong sách). Xét xem vế Việt có phải là "
    "bản dịch của đúng vế Hán không.\n"
    "Nhãn:\n"
    "- ok: hai vế tương ứng. Dịch thoáng, thêm bớt vài chữ cho trôi chảy, đổi tên gọi (ông/cụ/tên riêng) vẫn là ok.\n"
    "- OMISSION: vế Việt thiếu một ý hoặc mệnh đề đáng kể có trong vế Hán.\n"
    "- ADDITION: vế Việt có thêm một ý hoặc mệnh đề đáng kể không có trong vế Hán.\n"
    "- MISSING: hai vế không tương ứng (sai cặp), hoặc một vế trống.\n"
    'Chỉ trả lời một dòng JSON: {"label": "ok|OMISSION|ADDITION|MISSING", "reason": "<= 20 từ tiếng Việt"}'
)

REGION_SYS = (
    "Bạn gióng hàng Hán–Việt theo từng câu Hán. Nhận các câu Hán H1..Hn (kèm bản dịch máy để tham khảo nghĩa, "
    "có thể sai tên riêng) và đoạn Việt tương ứng, đã chia thành các vế đánh số [1], [2], ... theo đúng thứ tự "
    "trong sách. Bản Việt dịch lần lượt từng câu Hán; một câu Hán có thể ứng với một hay nhiều vế Việt, và có "
    "thể kết thúc ở giữa một câu Việt (ở dấu phẩy).\n"
    "Với mỗi câu Hán, cho biết số của vế Việt cuối cùng thuộc về câu đó. Các số phải không giảm. Câu Hán k "
    "gồm các vế sau vế cuối của câu k-1 đến hết vế đã nêu. Nếu câu Hán không có vế Việt riêng thì lặp lại số "
    "của câu trước (nhãn ok nếu nó được dịch gộp trong các vế của câu trước, OMISSION nếu không được dịch).\n"
    "Nhãn từng câu: ok, OMISSION (Việt thiếu ý đáng kể), ADDITION (Việt thêm ý đáng kể), MISSING (không tương ứng).\n"
    'Chỉ trả lời JSON: {"ends": [số vế cuối của H1, của H2, ...], "labels": ["ok", ...]}'
)


# ---------------------------------------------------------------- regions

def is_null(r: dict) -> bool:
    return not r["zh"] or not r["vi"]


def find_regions(rows: list[dict], tau: float) -> list[tuple[int, int]]:
    """[(start, end)) index ranges into rows (one section's MAP beads, in order or mixed sections)."""
    out = []
    k = 0
    while k < len(rows):
        if rows[k]["posterior"] < tau or is_null(rows[k]):
            sec = rows[k]["sec"]
            e = k
            while e < len(rows) and rows[e]["sec"] == sec and (rows[e]["posterior"] < tau or is_null(rows[e])):
                e += 1
            s0 = k - 1 if k > 0 and rows[k - 1]["sec"] == sec else k
            e0 = e + 1 if e < len(rows) and rows[e]["sec"] == sec else e
            if out and out[-1][1] > s0 and rows[out[-1][0]]["sec"] == sec:
                out[-1] = (out[-1][0], e0)
            else:
                out.append((s0, e0))
            k = e
        else:
            k += 1
    return out


# ---------------------------------------------------------------- prompts

def judge_messages(zh: list[str], mt: list[str], vi: list[str]) -> list[dict]:
    """zh: Hán sentences, vi: Việt clauses (joined back into running text)."""
    user = ("HÁN:\n" + ("\n".join(zh) or "(trống)") + "\n\nDỊCH MÁY:\n" + ("\n".join(mt) or "(trống)") +
            "\n\nVIỆT:\n" + (" ".join(vi) or "(trống)"))
    return [{"role": "system", "content": JUDGE_SYS}, {"role": "user", "content": user}]


def region_messages(zh: list[str], mt: list[str], vi: list[str]) -> list[dict]:
    lines = []
    for k, (z, m) in enumerate(zip(zh, mt), 1):
        lines.append(f"H{k}: {z}\n    (dịch máy: {m})")
    lines += ["", "VIỆT: " + " ".join(f"[{k}] {v}" for k, v in enumerate(vi, 1)), "",
              f"Trả lời {len(zh)} số trong \"ends\" (từ 0 đến {len(vi)}) và {len(zh)} nhãn."]
    return [{"role": "system", "content": REGION_SYS}, {"role": "user", "content": "\n".join(lines)}]


def build_requests(work: Path, tau: float) -> tuple[list[dict], list[tuple[int, int]]]:
    rows = read_jsonl(work / "05_align.jsonl")
    text = {u["id"]: u["text"] for u in read_jsonl(work / "02_units.jsonl")}
    mt = {r["id"]: r["mt_vi"] for r in read_jsonl(work / "mt_vi.jsonl")}
    reqs = []
    for k, r in enumerate(rows):
        if is_null(r):
            continue
        reqs.append({"key": f"judge:{k}", "max_tokens": 120,
                     "messages": judge_messages([text[z] for z in r["zh"]], [mt[z] for z in r["zh"]],
                                                [text[v] for v in r["vi"]])})
    regions = find_regions(rows, tau)
    for g, (s, e) in enumerate(regions):
        zh = [z for r in rows[s:e] for z in r["zh"]]
        vi = [v for r in rows[s:e] for v in r["vi"]]
        reqs.append({"key": f"region:{g}", "max_tokens": 80 + 16 * len(zh),
                     "messages": region_messages([text[z] for z in zh], [mt[z] for z in zh], [text[v] for v in vi])})
    return reqs, regions


# ---------------------------------------------------------------- parsing

def extract_json(s: str):
    s = re.sub(r"<think>.*?</think>", "", s or "", flags=re.S)
    s = re.sub(r"```(?:json)?", "", s)
    a, b = s.find("{"), s.rfind("}")
    if a < 0 or b <= a:
        return None
    try:
        return json.loads(s[a:b + 1])
    except json.JSONDecodeError:
        return None


def parse_judge(s: str) -> dict:
    j = extract_json(s)
    if not isinstance(j, dict):
        return {"label": "unparsed", "reason": (s or "").strip()[:200]}
    label = str(j.get("label", "")).strip()
    norm = {x.lower(): x for x in LABELS}.get(label.lower())
    return {"label": norm or "unparsed", "reason": str(j.get("reason", "")).strip()[:300]}


def parse_groups(s: str, n: int, m: int, repair: bool = False, info: dict | None = None):
    """LLM grouping -> list of (zh idx list, vi idx list, label, reason) covering 0..n-1 / 0..m-1 in order.

    Unmentioned units become single-sided groups at their place.
    strict (repair=False): None if the output is not valid JSON, uses an index twice or out of range,
    has a non-contiguous group, or crosses.
    repair=True: keep the groups in the order given; drop bad / out-of-range / already used indices, then
    drop a group that is left non-contiguous or would cross an earlier kept group. Its units fall back to
    single-sided groups (-> human). `info["dropped"]` counts dropped groups. None only if no JSON."""
    j = extract_json(s)
    if not isinstance(j, dict) or not isinstance(j.get("groups"), list):
        return None
    groups, used_h, used_v = [], set(), set()
    last_h = last_v = -1
    dropped = 0

    def ints(xs, hi):
        out = []
        for x in xs if isinstance(xs, list) else []:
            try:
                k = int(x) - 1
            except (TypeError, ValueError):
                if not repair:
                    raise
                continue
            if not 0 <= k < hi:
                if not repair:
                    raise ValueError
                continue
            out.append(k)
        return sorted(out)

    for g in j["groups"]:
        if not isinstance(g, dict):
            if not repair:
                return None
            dropped += 1
            continue
        try:
            h, v = ints(g.get("h", []) or [], n), ints(g.get("v", []) or [], m)
        except (TypeError, ValueError):
            return None
        clash = used_h & set(h) or used_v & set(v) or len(set(h)) != len(h) or len(set(v)) != len(v)
        if clash and not repair:
            return None
        h = sorted(set(h) - used_h)
        v = sorted(set(v) - used_v)
        if not h and not v:
            dropped += bool(g.get("h") or g.get("v"))
            continue
        bad = ((h and h[-1] - h[0] + 1 != len(h)) or (v and v[-1] - v[0] + 1 != len(v))
               or (h and h[0] <= last_h) or (v and v[0] <= last_v))
        if bad:
            if not repair:
                return None
            dropped += 1
            continue
        used_h |= set(h)
        used_v |= set(v)
        last_h = h[-1] if h else last_h
        last_v = v[-1] if v else last_v
        lab = {x.lower(): x for x in LABELS}.get(str(g.get("label", "")).strip().lower(), "unparsed")
        groups.append((h, v, lab, str(g.get("reason", "")).strip()[:300]))
    if info is not None:
        info["dropped"] = dropped
    # insert unmentioned units as single-sided groups and produce one sequence
    out, hi, vi = [], 0, 0
    for h, v, lab, rs in groups:
        h0 = h[0] if h else hi
        v0 = v[0] if v else vi
        if h0 < hi or v0 < vi:
            return None
        while hi < h0:
            out.append(([hi], [], "OMISSION", "LLM không xếp câu này"))
            hi += 1
        while vi < v0:
            out.append(([], [vi], "ADDITION", "LLM không xếp câu này"))
            vi += 1
        out.append((h, v, lab, rs))
        hi = h[-1] + 1 if h else hi
        vi = v[-1] + 1 if v else vi
    out += [([k], [], "OMISSION", "LLM không xếp câu này") for k in range(hi, n)]
    out += [([], [k], "ADDITION", "LLM không xếp câu này") for k in range(vi, m)]
    return out


def parse_ends(s: str, n: int, m: int, repair: bool = False, info: dict | None = None):
    """{"ends": [e1..en], "labels": [...]} -> groups (zh idx list, vi idx list, label, reason), as parse_groups.

    strict: None unless there are n integers in 0..m, non-decreasing. repair=True: drop non-integers, clamp
    to 0..m, cut or pad (with the last value) to n, and replace a decrease by the running maximum;
    `info["dropped"]` counts the fixed entries. A Hán sentence with an empty range joins the previous group
    when its label is ok (merge), else becomes a 1-0 group; clauses before H1's range cannot occur (H1 starts
    at clause 1), clauses after the last end become 0-1 ADDITION groups. None if there is no "ends" list."""
    j = extract_json(s)
    if not isinstance(j, dict) or not isinstance(j.get("ends"), list):
        return None
    fixed = 0
    ends = []
    for x in j["ends"]:
        try:
            e = int(x)
        except (TypeError, ValueError):
            if not repair:
                return None
            fixed += 1
            continue
        if not 0 <= e <= m:
            if not repair:
                return None
            fixed += 1
            e = min(max(e, 0), m)
        ends.append(e)
    if len(ends) != n:
        if not repair or not ends:
            return None
        fixed += abs(len(ends) - n)
        ends = ends[:n] + [ends[-1]] * (n - len(ends))
    for k in range(1, n):
        if ends[k] < ends[k - 1]:
            if not repair:
                return None
            fixed += 1
            ends[k] = ends[k - 1]
    raw = j.get("labels") if isinstance(j.get("labels"), list) else []
    norm = {x.lower(): x for x in LABELS}
    labels = [norm.get(str(raw[k]).strip().lower(), "unparsed") if k < len(raw) else "unparsed" for k in range(n)]
    reason = str(j.get("reason", "")).strip()[:300]
    if info is not None:
        info["dropped"] = fixed
    groups, prev = [], 0
    for k in range(n):
        v = list(range(prev, ends[k]))
        if v or not groups or labels[k] != "ok" or not groups[-1][1]:
            groups.append(([k], v, labels[k] if v else ("OMISSION" if labels[k] in ("ok", "unparsed") else labels[k]),
                           reason))
        else:  # empty range, label ok: translated together with the previous sentence
            h, v0, lab, rs = groups[-1]
            groups[-1] = (h + [k], v0, lab, rs)
        prev = ends[k]
    groups += [([], [q], "ADDITION", "vế Việt sau câu Hán cuối của vùng") for q in range(prev, m)]
    return groups


def parse_region(s: str, n: int, m: int, repair: bool = False, info: dict | None = None):
    """Region answer in either format: {"ends": ...} (current prompt) or {"groups": ...} (older one)."""
    j = extract_json(s)
    if isinstance(j, dict) and "ends" in j:
        return parse_ends(s, n, m, repair, info)
    return parse_groups(s, n, m, repair, info)


# ---------------------------------------------------------------- status

def status(null: bool, posterior: float, judge: str, region_ok: bool, on_map: bool, p_llm: float | None,
           tau: float) -> str:
    if null:
        return "human"
    if region_ok and judge == "ok" and (on_map or (p_llm is not None and p_llm >= tau)):
        return "llm"
    if posterior >= tau and judge == "ok":
        return "auto"
    return "human"


# ---------------------------------------------------------------- box lattice

def box_pot(pot: dict, i0: int, j0: int, i1: int, j1: int) -> dict:
    return {(i - i0, j - j0, a, b): v for (i, j, a, b), v in pot.items()
            if i >= i0 and j >= j0 and i + a <= i1 and j + b <= j1}


def regroup(pot: dict, box, groups) -> list[dict] | None:
    """Beads of the LLM grouping on the box lattice, with posterior and p_llm (see module doc)."""
    i0, j0, i1, j1 = box
    bp = box_pot(pot, *box)
    n, m = i1 - i0, j1 - j0
    bounds, p, q = [], 0, 0
    for h, v, _, _ in groups:
        p += len(h)
        q += len(v)
        bounds.append((p, q))
    try:
        free = align.run(n, m, bp)
    except ValueError:
        return None
    path, lo = [], (0, 0)  # a group that is a bead type is exactly one bead; others: best path inside it
    for gk, (h, v, _, _) in enumerate(groups):
        if (len(h), len(v)) in align.BEADS:
            path.append((lo[0], lo[1], len(h), len(v), gk))
        else:
            sub = box_pot(bp, lo[0], lo[1], *bounds[gk])
            try:
                sp = align.run(len(h), len(v), sub)["path"]
            except ValueError:
                return None
            path += [(i + lo[0], j + lo[1], a, b, gk) for i, j, a, b in sp]
        lo = bounds[gk]
    out = []
    for i, j, a, b, gk in path:
        bd = (i, j, a, b)
        lo = bounds[gk - 1] if gk > 0 else (0, 0)
        hi_ = bounds[gk]
        links = [x for x in bounds[:-1] if x not in (lo, hi_)]
        try:
            loc = align.run(n, m, bp, links=links)["post"].get(bd, 0.0)
        except ValueError:
            loc = 0.0
        out.append({"bead": (i + i0, j + j0, a, b), "group": gk, "posterior": free["post"].get(bd, 0.0),
                    "p_llm": loc})
    return out


def sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-x))


# ---------------------------------------------------------------- apply

def section_pots(secs, model, null_pot: float) -> dict[str, dict]:
    out = {}
    for s in secs:
        lg = model.logit(s["X"])
        P = {tuple(map(int, bd)): float(v) for bd, v in zip(s["beads"], lg)}
        for bd in s["nulls"]:
            P[tuple(map(int, bd))] = null_pot
        out[s["sec"]] = P
    return out


def judge_of(raw: dict, k: int, r: dict) -> dict:
    if not r["zh"]:
        return {"label": "ADDITION", "reason": "câu Việt không có câu Hán tương ứng (bead 0-1)"}
    if not r["vi"]:
        return {"label": "OMISSION", "reason": "câu Hán không có câu Việt tương ứng (bead 1-0)"}
    return parse_judge(raw.get(f"judge:{k}", ""))


def apply(work: Path, tau: float, null_pot: float = -5.0) -> tuple[list[dict], dict]:
    from . import scorer, signals
    from .report import FULL
    from .signals import NAMES

    rows = read_jsonl(work / "05_align.jsonl")
    raw_path = work / "llm_raw.jsonl"
    raw_rows = read_jsonl(raw_path) if raw_path.exists() else []  # no LLM round: posterior triage only
    raw = {r["key"]: r["out"] for r in raw_rows}
    engine = raw_rows[0].get("engine") if raw_rows else None
    if not raw_rows:  # no LLM round yet: auto = a non-null bead the scorer is sure of
        out = [{**r, "status": "human" if is_null(r) or r.get("tag") == "swap" or r["posterior"] < tau else "auto",
                "region": None, "judge": None} for r in rows]
        write_jsonl(work / "06_triage.jsonl", out)
        return out, {"regions": 0, "parsed": 0, "repaired": 0, "dropped": 0, "changed": 0, "examples": [],
                     "engine": None}
    regions = find_regions(rows, tau)

    secs = signals.load_saved(work / "04_signals.npz")
    if (work / "scorer.json").exists():  # the model saved by `align` (same potentials as 05_align)
        models, meta = scorer.load_models(work / "scorer.json")
        model, null_pot = models["full"], meta["null_pot"]
    else:
        model, _, _ = scorer.fit_align(secs, FULL, null_pot=null_pot)
    info = {s["sec"]: s for s in secs}
    pots = section_pots(secs, model, null_pot)
    feat_row = {s["sec"]: {tuple(map(int, bd)): r for r, bd in enumerate(s["beads"])} for s in secs}

    starts, pos = [], {}  # grid start of each MAP bead, section coordinates
    for r in rows:
        p = pos.get(r["sec"], (0, 0))
        starts.append(p)
        pos[r["sec"]] = (p[0] + len(r["zh"]), p[1] + len(r["vi"]))

    stats = {"regions": len(regions), "parsed": 0, "repaired": 0, "dropped": 0, "changed": 0, "examples": [], "engine": engine}
    reg_of = {k: g for g, (s, e) in enumerate(regions) for k in range(s, e)}
    out, k = [], 0
    while k < len(rows):
        if k not in reg_of:
            r = rows[k]
            jd = judge_of(raw, k, r)
            out.append({**r, "status": status(is_null(r), r["posterior"], jd["label"], False, True, None, tau),
                        "region": None, "judge": jd})
            k += 1
            continue
        g = reg_of[k]
        s, e = regions[g]
        sec = rows[s]["sec"]
        i0, j0 = starts[s]
        i1, j1 = starts[e - 1][0] + len(rows[e - 1]["zh"]), starts[e - 1][1] + len(rows[e - 1]["vi"])
        zids, vids, X = info[sec]["zids"], info[sec]["vids"], info[sec]["X"]
        out_g = raw.get(f"region:{g}", "")
        groups = parse_region(out_g, i1 - i0, j1 - j0)
        if groups is None:
            rep = {}
            groups = parse_region(out_g, i1 - i0, j1 - j0, repair=True, info=rep)
            if groups is not None:
                stats["repaired"] += 1
                stats["dropped"] += rep["dropped"]
        beads = regroup(pots[sec], (i0, j0, i1, j1), groups) if groups else None
        if groups and beads is None:
            stats["no_path"] = stats.get("no_path", 0) + 1
        map_beads = {(starts[x][0], starts[x][1], len(rows[x]["zh"]), len(rows[x]["vi"])): x for x in range(s, e)}
        if beads is None:
            for x in range(s, e):
                r = rows[x]
                jd = judge_of(raw, x, r)
                out.append({**r, "status": status(is_null(r), r["posterior"], jd["label"], False, True, None, tau),
                            "region": g, "judge": jd})
            k = e
            continue
        stats["parsed"] += 1
        ex = None
        if {b["bead"] for b in beads} != set(map_beads):
            stats["changed"] += 1
            ex = {"region": g, "sec": sec, "llm": [],
                  "map": [(rows[x]["zh"], rows[x]["vi"], rows[x]["posterior"]) for x in range(s, e)]}
            stats["examples"].append(ex)
        for b in beads:
            i, j, a, bb = b["bead"]
            zh, vi = zids[i:i + a], vids[j:j + bb]
            on_map = b["bead"] in map_beads
            lab, reason = groups[b["group"]][2], groups[b["group"]][3]
            if on_map:
                x = map_beads[b["bead"]]
                row = dict(rows[x])
                jd = judge_of(raw, x, rows[x])
                if jd["label"] == "unparsed":
                    jd = {"label": lab, "reason": reason}
            else:
                fr = feat_row[sec].get(b["bead"])
                row = {"sec": sec, "type": f"{a}-{bb}", "zh": zh, "vi": vi, "posterior": round(b["posterior"], 4),
                       "logit": round(float(model.logit(X[[fr]])[0]), 3) if fr is not None else None,
                       "features": ({n: round(float(v), 4) for n, v in zip(NAMES, X[fr]) if not n.startswith("t")}
                                    if fr is not None else {})}
                jd = {"label": lab, "reason": reason}
            row["features"] = {**row.get("features", {}), "p_llm": round(b["p_llm"], 4)}
            st = status(not zh or not vi, row["posterior"], jd["label"], lab == "ok", on_map, b["p_llm"], tau)
            out.append({**row, "status": st, "region": g, "judge": jd})
            if ex is not None:
                ex["llm"].append((zh, vi, st, jd["label"]))
        k = e
    # every unit exactly once, in the same order as 05
    assert [z for r in out for z in r["zh"]] == [z for r in rows for z in r["zh"]]
    assert [v for r in out for v in r["vi"]] == [v for r in rows for v in r["vi"]]
    write_jsonl(work / "06_triage.jsonl", out)
    return out, stats


def render_report(work: Path, out: list[dict], stats: dict, tau: float) -> str:
    from collections import Counter
    text = {u["id"]: u["text"] for u in read_jsonl(work / "02_units.jsonl")}
    if out and out[0].get("judge") is None and not stats["regions"]:  # no LLM round
        c = Counter(r["status"] for r in out)
        return ("# triage report - chưa chạy LLM; auto = bead hai phía có posterior đủ ngưỡng (chưa hiệu chỉnh trên gold). "
                f"Ngưỡng {tau}; auto {c['auto']}/{len(out)}, human {c['human']}.")
    L = ["# triage report", "",
         f"τ_auto = {tau} (chưa hiệu chỉnh trên gold). LLM: `{stats['engine']}`.",
         f"Vùng bất định: {stats['regions']}, trả lời LLM dùng được: {stats['parsed']} "
         f"({stats['parsed'] - stats['repaired']} đúng luật ngay, {stats['repaired']} phải sửa, {stats['dropped']} giá trị/nhóm "
         f"bị sửa hoặc bỏ; {stats.get('no_path', 0)} trả lời đọc được nhưng không có đường trên lưới của vùng). "
         f"LLM đổi cách nhóm: {stats['changed']}.",
         "", "Prompt vùng: câu Hán H1..Hn (kèm MT) và đoạn Việt chia vế `[1]..[m]`; LLM trả số vế cuối của mỗi câu Hán "
         "(`{\"ends\": [...], \"labels\": [...]}`). Sửa: kẹp vào 0..m, cắt/bù cho đủ n số, số giảm thì nâng bằng số trước. "
         "Vùng không dùng được giữ bead MAP với trạng thái theo luật thường. Nhóm của LLM vẫn phải qua judge `ok` và "
         "(trùng MAP hoặc `p_llm` ≥ τ) mới thành `llm`.", "",
         "## Trạng thái", "", "| status | bead | đv Hán | đv Việt |", "|---|---|---|---|"]
    for st in ("auto", "llm", "human"):
        rs = [r for r in out if r["status"] == st]
        L.append(f"| {st} | {len(rs)} ({len(rs) / len(out):.1%}) | {sum(len(r['zh']) for r in rs)} | "
                 f"{sum(len(r['vi']) for r in rs)} |")
    L.append("")
    hi = [r for r in out if r["posterior"] >= tau and r["zh"] and r["vi"]]
    bad = [r for r in hi if r["judge"]["label"] != "ok"]
    L += [f"## Judge trên bead posterior ≥ {tau}", "",
          f"{len(bad)}/{len(hi)} ({len(bad) / max(len(hi), 1):.1%}) bị judge chấm khác `ok`: " +
          ", ".join(f"{k} {v}" for k, v in Counter(r['judge']['label'] for r in bad).most_common()), "",
          "Nhãn judge trên toàn bộ bead: " +
          ", ".join(f"{k} {v}" for k, v in Counter(r["judge"]["label"] for r in out).most_common()), "",
          "### 10 ví dụ posterior cao nhưng judge không ok", ""]
    for r in bad[:10]:
        L.append(f"- **{r['sec']} {r['type']}** p={r['posterior']:.3f} {r['judge']['label']}: {r['judge']['reason']}")
        L.append(f"  - 漢 {''.join(text[z] for z in r['zh'])}")
        L.append(f"  - Vi {' '.join(text[v] for v in r['vi'])}")
    L += ["", "## 15 vùng LLM đổi cách nhóm", ""]
    for ex in stats["examples"][:15]:
        L += [f"### vùng {ex['region']} (tiết {ex['sec']})",
              "MAP: " + " · ".join(f"{len(z)}-{len(v)} p={p:.2f}" for z, v, p in ex["map"]), ""]
        for z, v, st, lab in ex["llm"]:
            L.append(f"- **{len(z)}-{len(v)} → {st}** ({lab})")
            L += [f"  - 漢 {text[x]}" for x in z]
            L += [f"  - Vi {text[x]}" for x in v]
        L.append("")
    return "\n".join(L) + "\n"
