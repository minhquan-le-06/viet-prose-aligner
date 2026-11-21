"""Proposal 7: the LLM re-aligns suspicious windows of 05_align (whole Hán + Việt passage, 1 Hán sentence/row).

Two steps around one Kaggle run (kaggle/llm_region.py):
  llmfix-requests: 05_align.jsonl -> llmfix_requests.jsonl + llmfix_windows.json
  llmfix:          llmfix_raw.jsonl -> 05_align.jsonl, 06_triage.jsonl (originals kept as *.pre_llmfix.jsonl)

Window seeds (one section's MAP rows, in order):
  - a non-null row with posterior < tau;
  - >= 2 null rows (1-0 / 0-1) at most `gap` rows apart;
  - a row with as many Việt clauses as the lattice allows (max_vi, the "ceiling");
  - a row violating quote_agree (Hán ends with 」 but Việt not with ”, or the reverse).
A seed is padded by `pad` rows on each side; overlapping / touching windows merge; a window never crosses a
swap row (proposal 5: those are fixed) nor a section; one larger than `max_zh` Hán sentences or `max_vi`
clauses is cut at its most confident inner row.

Prompt: Hán sentences H1..Hn (with MT) and the Việt passage with clauses [1]..[m]. The LLM answers one
entry per Hán sentence: the first and last clause of its row ([] when it has none), plus a label.
Clauses no row takes are Việt-only rows (0-1). Rows must keep the book order and not overlap.

Apply: the parsed rows replace the window's MAP rows in 05_align (1 Hán/row, monotone: the UI and
export need nothing new); optional fields: "llmfix": {"window", "label", "reason", "p_llm", "repaired"}.
`posterior` = posterior of the bead on the window's own lattice (scorer potentials, swaps kept out),
`p_llm` = its posterior when only its own two ends are released (as triage.regroup). Status in 06_triage:
  LLM row, label ok, Hán and Việt both non-empty, and (same as the MAP row or p_llm >= tau_llm) -> llm
  any other row of a used window                                                            -> human
  rows outside windows: kept from an existing 06_triage, else auto (posterior >= tau, not null) / human.
A window whose answer cannot be parsed (even with repair) keeps its MAP rows (status human).
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from . import align, triage
from .io import read_jsonl, write_jsonl

LABELS = triage.LABELS

SYS = (
    "Bạn gióng hàng Hán–Việt cho một đoạn truyện chữ Hán cổ và bản dịch Việt in trong sách. LUẬT: mỗi hàng đúng "
    "MỘT câu Hán. Nhận các câu Hán H1..Hn (kèm bản dịch máy để tham khảo nghĩa, có thể sai tên riêng) và đoạn "
    "Việt tương ứng, đã chia thành các vế đánh số [1], [2], ... theo đúng thứ tự trong sách.\n"
    "Với mỗi câu Hán, cho biết vế Việt đầu và vế Việt cuối dịch câu đó: [đầu, cuối]. Một câu Hán có thể ứng với "
    "một hay nhiều vế liền nhau; ranh giới có thể nằm giữa một câu Việt (ở dấu phẩy). Các hàng giữ thứ tự sách, "
    "không chồng nhau.\n"
    "- Câu Hán không có vế Việt riêng (không được dịch, hoặc được dịch gộp vào vế của câu khác): ghi [] và nhãn "
    "OMISSION (không dịch) hoặc ok (dịch gộp).\n"
    "- Vế Việt không dịch câu Hán nào (bản Việt thêm, hoặc dịch theo bản khác dài hơn): không đưa vào hàng nào.\n"
    "Nhãn từng hàng: ok, OMISSION (Việt thiếu ý đáng kể), ADDITION (Việt thêm ý đáng kể), MISSING (không tương ứng).\n"
    'Chỉ trả lời JSON: {"rows": [{"v": [đầu, cuối], "label": "ok"}, ...]} với đúng n phần tử theo thứ tự H1..Hn.'
)


# ---------------------------------------------------------------- windows

def _null(r: dict) -> bool:
    return not r["zh"] or not r["vi"]


def seeds(rows: list[dict], tau: float = 0.8, max_vi: int = 12, gap: int = 2) -> dict[int, list[str]]:
    """{row index: [reasons]} for one section's rows."""
    out: dict[int, list[str]] = {}
    nulls = [k for k, r in enumerate(rows) if _null(r) and r.get("tag") != "swap"]
    for k, r in enumerate(rows):
        if r.get("tag") == "swap":
            continue
        why = []
        if not _null(r) and r["posterior"] < tau:
            why.append("posterior")
        if len(r["vi"]) >= max_vi:
            why.append("max_vi")
        if (r.get("features") or {}).get("quote_agree", 0) < 0:
            why.append("quote")
        if k in nulls and any(k2 != k and abs(k2 - k) <= gap for k2 in nulls):
            why.append("nulls")
        if why:
            out[k] = why
    return out


def windows(rows: list[dict], tau: float = 0.8, max_vi: int = 12, pad: int = 1, max_zh: int = 12,
            max_cl: int = 45) -> list[dict]:
    """Windows over all rows (05_align order): [{"sec", "start", "end" (row indices, end excluded), "why"}]."""
    out = []
    by_sec: dict[str, list[int]] = {}
    for k, r in enumerate(rows):
        by_sec.setdefault(r["sec"], []).append(k)
    for sec, idx in by_sec.items():
        srows = [rows[k] for k in idx]
        sd = seeds(srows, tau, max_vi)
        spans = []
        for k in sorted(sd):
            a, b = max(0, k - pad), min(len(srows), k + pad + 1)
            # never cross a swap row: clip to the swap-free stretch around k
            while a < k and any(srows[x].get("tag") == "swap" for x in range(a, k)):
                a += 1
            while b > k + 1 and any(srows[x].get("tag") == "swap" for x in range(k + 1, b)):
                b -= 1
            if spans and a <= spans[-1][1] and not any(srows[x].get("tag") == "swap"
                                                     for x in range(spans[-1][0], b)):
                spans[-1] = (spans[-1][0], max(b, spans[-1][1]), spans[-1][2] | set(sd[k]))
            else:
                spans.append((a, b, set(sd[k])))
        for a, b, why in spans:
            for a2, b2 in _cut(srows, a, b, max_zh, max_cl):
                if not any(srows[x]["zh"] for x in range(a2, b2)) or not any(srows[x]["vi"] for x in range(a2, b2)):
                    continue  # nothing to re-align (e.g. a run of 1-0 rows only)
                out.append({"sec": sec, "start": idx[a2], "end": idx[b2 - 1] + 1, "why": sorted(why)})
    return out


def _cut(srows, a, b, max_zh, max_cl):
    nz = sum(len(srows[x]["zh"]) for x in range(a, b))
    nv = sum(len(srows[x]["vi"]) for x in range(a, b))
    if (nz <= max_zh and nv <= max_cl) or b - a <= 2:
        return [(a, b)]
    inner = range(a + 1, b - 1)
    c = max(inner, key=lambda x: (not _null(srows[x]), srows[x]["posterior"]))
    return _cut(srows, a, c + 1, max_zh, max_cl) + _cut(srows, c, b, max_zh, max_cl)


# ---------------------------------------------------------------- requests

def messages(zh: list[str], mt: list[str], vi: list[str]) -> list[dict]:
    lines = []
    for k, (z, m) in enumerate(zip(zh, mt), 1):
        lines.append(f"H{k}: {z}\n    (dịch máy: {m})")
    lines += ["", "VIỆT: " + " ".join(f"[{k}] {v}" for k, v in enumerate(vi, 1)), "",
              f"Trả lời đúng {len(zh)} phần tử trong \"rows\" (H1..H{len(zh)}), số vế từ 1 đến {len(vi)}."]
    return [{"role": "system", "content": SYS}, {"role": "user", "content": "\n".join(lines)}]


def build_requests(work: Path, tau: float = 0.8, max_vi: int | None = None) -> tuple[list[dict], list[dict]]:
    rows = read_jsonl(work / "05_align.jsonl")
    if max_vi is None:
        meta = json.loads((work / "scorer.json").read_text(encoding="utf-8")) if (work / "scorer.json").exists() else {}
        max_vi = int(meta.get("max_vi") or 8)
    text = {u["id"]: u["text"] for u in read_jsonl(work / "02_units.jsonl")}
    mt = {r["id"]: r["mt_vi"] for r in read_jsonl(work / "mt_vi.jsonl")} if (work / "mt_vi.jsonl").exists() else {}
    wins = windows(rows, tau, max_vi)
    reqs = []
    for g, w in enumerate(wins):
        rs = rows[w["start"]:w["end"]]
        w["zh"] = [z for r in rs for z in r["zh"]]
        w["vi"] = [v for r in rs for v in r["vi"]]
        w["key"] = f"llmfix:{g}"
        reqs.append({"key": w["key"], "max_tokens": 60 + 24 * len(w["zh"]),
                     "messages": messages([text[z] for z in w["zh"]], [mt.get(z, "") for z in w["zh"]],
                                          [text[v] for v in w["vi"]])})
    return reqs, wins


# ---------------------------------------------------------------- parsing

def parse(s: str, n: int, m: int, repair: bool = False, info: dict | None = None):
    """-> groups [(zh idx list, vi idx list, label, reason)] in order (1 Hán per group; 0-1 groups for the
    clauses no row takes), or None.

    strict: n entries, each [] / [a, b] with 1 <= a <= b <= m, increasing and not overlapping.
    repair: clamp to 1..m, swap a > b, cut / pad (with []) to n entries, trim an entry's start past the
    previous end (empty if nothing is left); `info["fixed"]` counts the fixes."""
    j = triage.extract_json(s)
    if not isinstance(j, dict) or not isinstance(j.get("rows"), list):
        return None
    ents, fixed = [], 0
    for e in j["rows"]:
        v, lab = (e.get("v"), e.get("label")) if isinstance(e, dict) else (e, None)
        if v in (None, [], [0, 0], 0):
            ents.append((None, lab))
            continue
        try:
            v = [int(x) for x in (v if isinstance(v, list) else [v])]
            if len(v) == 1:
                v = v * 2
            if len(v) != 2:
                raise ValueError
        except (TypeError, ValueError):
            if not repair:
                return None
            fixed += 1
            ents.append((None, lab))
            continue
        a, b = v
        if not (1 <= a <= b <= m):
            if not repair:
                return None
            fixed += 1
            a, b = sorted((min(max(a, 1), m), min(max(b, 1), m)))
        ents.append(((a - 1, b), lab))
    if len(ents) != n:
        if not repair:
            return None
        fixed += abs(len(ents) - n)
        ents = ents[:n] + [(None, None)] * (n - len(ents))
    norm = {x.lower(): x for x in LABELS}
    groups, prev = [], 0
    for k, (span, lab) in enumerate(ents):
        lab = norm.get(str(lab or "").strip().lower(), "unparsed")
        if span is not None:
            a, b = span
            if a < prev:
                if not repair:
                    return None
                fixed += 1
                a = prev
            if a >= b:
                span = None
            else:
                groups += [([], [q], "ADDITION", "vế Việt không thuộc câu Hán nào") for q in range(prev, a)]
                groups.append(([k], list(range(a, b)), lab, ""))
                prev = b
        if span is None:
            groups.append(([k], [], lab if lab != "unparsed" else "OMISSION", ""))
    groups += [([], [q], "ADDITION", "vế Việt không thuộc câu Hán nào") for q in range(prev, m)]
    if info is not None:
        info["fixed"] = fixed
    return groups


# ---------------------------------------------------------------- apply

def _swaps_from_rows(rows: list[dict], sec: str, zids: list[str], vids: list[str]) -> dict:
    zi, vi = {z: i for i, z in enumerate(zids)}, {v: j for j, v in enumerate(vids)}
    out = {}
    for r in rows:
        if r["sec"] == sec and r.get("tag") == "swap" and r["zh"] and r.get("swap"):
            qs = sorted(vi[v] for v in r["swap"]["vi"])
            out[zi[r["zh"][0]]] = (zi[r["zh"][0]], qs[0], 1, len(qs), float(r["swap"].get("pot", 0.0)))
    return out


def apply(work: Path, tau: float = 0.9, tau_llm: float = 0.5, raw_name: str = "llmfix_raw.jsonl",
          max_fixed: int = 2, max_loss: float | None = None) -> tuple[list[dict], list[dict], dict]:
    from . import report, scorer, signals, swap
    from .signals import NAMES

    p05, p06 = work / "05_align.jsonl", work / "06_triage.jsonl"
    rows = read_jsonl(p05)
    wins = json.loads((work / "llmfix_windows.json").read_text(encoding="utf-8"))
    raw = {r["key"]: r["out"] for r in read_jsonl(work / raw_name)}
    engine = next(iter(read_jsonl(work / raw_name)), {}).get("engine")
    old_tri = {(tuple(r["zh"]), tuple(r["vi"])): r for r in read_jsonl(p06)} if p06.exists() else {}

    models, meta = scorer.load_models(work / "scorer.json")
    model = models["full"]
    p = scorer.params_from(meta)
    secs = {s["sec"]: s for s in signals.load_saved(work / "04_signals.npz")}
    extra = {}
    if p.get("extra_pot") is not None:
        for sec, lo, hi, *_ in report.extra_ranges(work, list(secs.values())):
            extra.setdefault(sec, []).append(((lo, hi), float(p["extra_pot"])))
    pots = {}

    starts, pos = [], {}
    for r in rows:
        q = pos.get(r["sec"], (0, 0))
        starts.append(q)
        pos[r["sec"]] = (q[0] + len(r["zh"]), q[1] + len(r["vi"]))

    stats = {"windows": len(wins), "answered": 0, "parsed": 0, "repaired": 0, "unparsed": 0, "stale": 0,
             "changed": 0, "rejected": 0, "max_loss": max_loss, "no_path": 0, "engine": engine, "examples": []}
    replace: dict[int, tuple[int, list[dict]]] = {}
    for g, w in enumerate(wins):
        s0, e0, sec = w["start"], w["end"], w["sec"]
        rs = rows[s0:e0]
        if [z for r in rs for z in r["zh"]] != w["zh"] or [v for r in rs for v in r["vi"]] != w["vi"]:
            stats["stale"] += 1  # 05_align changed since llmfix-requests
            continue
        out = raw.get(w["key"])
        if out is None:
            continue
        stats["answered"] += 1
        n, m = len(w["zh"]), len(w["vi"])
        info: dict = {}
        groups = parse(out, n, m)
        rep = False
        if groups is None:
            groups = parse(out, n, m, repair=True, info=info)
            rep = True
            if groups is None or info.get("fixed", 0) > max_fixed:
                stats["unparsed"] += 1
                replace[s0] = (e0, [{**r, "llmfix": {"window": g, "label": "unparsed"}} for r in rs])
                continue
            stats["repaired"] += 1
        stats["parsed"] += 1
        s = secs[sec]
        if sec not in pots:
            P = scorer.section_P(s, model.logit(s["X"]), p["null_pot"], scorer.null_ctx_of(p), extra,
                                     p.get("null_cut"))
            pots[sec] = swap.constrain(P, _swaps_from_rows(rows, sec, s["zids"], s["vids"]))
        i0, j0 = starts[s0]
        box = (i0, j0, i0 + n, j0 + m)
        bp = dict(pots[sec])
        q = (i0, j0)
        for h, v, _, _ in groups:  # an LLM bead the lattice pruned still gets a (null-level) potential
            bd = (q[0], q[1], len(h), len(v))
            bp.setdefault(bd, p["null_pot"])
            q = (q[0] + len(h), q[1] + len(v))
        beads = triage.regroup(bp, box, groups)
        if beads is None:
            stats["no_path"] += 1
            continue
        feat_row = {tuple(map(int, bd)): k for k, bd in enumerate(s["beads"])}
        map_beads = {(starts[x][0], starts[x][1], len(rows[x]["zh"]), len(rows[x]["vi"])) for x in range(s0, e0)}
        new_rows = []
        for b in beads:
            i, j, a, bb = b["bead"]
            lab, reason = groups[b["group"]][2], groups[b["group"]][3]
            fr = feat_row.get(b["bead"])
            new_rows.append({
                "sec": sec, "type": f"{a}-{bb}", "zh": s["zids"][i:i + a], "vi": s["vids"][j:j + bb],
                "posterior": round(b["posterior"], 4),
                "logit": round(float(model.logit(s["X"][[fr]])[0]), 3) if fr is not None else None,
                "features": ({n_: round(float(x), 4) for n_, x in zip(NAMES, s["X"][fr]) if not n_.startswith("t")}
                             if fr is not None else {}),
                "llmfix": {"window": g, "label": lab, "reason": reason, "p_llm": round(b["p_llm"], 4),
                           "repaired": rep, "on_map": b["bead"] in map_beads}})
        llm_beads = {tuple(b["bead"]) for b in beads}
        if max_loss is not None and llm_beads != map_beads:
            # keep the LLM path only if the scorer does not find it much worse than the MAP path
            sc_map = sum(pots[sec].get(bd, p["null_pot"]) for bd in map_beads)
            sc_llm = sum(bp.get(bd, p["null_pot"]) for bd in llm_beads)
            if sc_llm < sc_map - max_loss:
                stats["rejected"] += 1
                continue
        if llm_beads != map_beads:
            stats["changed"] += 1
            if len(stats["examples"]) < 20:
                stats["examples"].append({"window": g, "sec": sec, "map": [(r["zh"], r["vi"], r["posterior"]) for r in rs],
                                          "llm": [(r["zh"], r["vi"], r["llmfix"]["label"]) for r in new_rows]})
        replace[s0] = (e0, new_rows)

    new05, k = [], 0
    while k < len(rows):
        if k in replace:
            e0, nr = replace[k]
            new05 += nr
            k = e0
        else:
            new05.append(rows[k])
            k += 1
    if p.get("extra_pot") is not None:  # 0-1 rows the LLM made inside a 校勘記 range: "vi_extra" again
        swap.label_extra(new05, [(r[0], r[4], r[5], r[3]) for r in report.extra_ranges(work, list(secs.values()))])
    assert [z for r in new05 for z in r["zh"]] == [z for r in rows for z in r["zh"]]
    assert [v for r in new05 for v in r["vi"]] == [v for r in rows for v in r["vi"]]

    tri = []
    for r in new05:
        lf = r.get("llmfix")
        key = (tuple(r["zh"]), tuple(r["vi"]))
        if lf is None:
            if key in old_tri:
                t = {**old_tri[key], **{k2: r[k2] for k2 in r}}
            else:
                t = {**r, "status": "auto" if r["posterior"] >= tau and not _null(r) else "human", "region": None,
                     "judge": None}
        else:
            ok = (lf["label"] == "ok" and not _null(r) and (lf.get("on_map") or lf.get("p_llm", 0) >= tau_llm))
            t = {**r, "status": "llm" if ok else "human", "region": f"llmfix:{lf['window']}",
                 "judge": {"label": lf["label"], "reason": lf.get("reason", "")}}
        tri.append(t)

    for pth in (p05, p06):  # keep the pre-LLM versions once
        bak = pth.with_suffix(".pre_llmfix.jsonl")
        if pth.exists() and not bak.exists():
            shutil.copyfile(pth, bak)
    write_jsonl(p05, new05)
    write_jsonl(p06, tri)
    return new05, tri, stats


def render_report(work: Path, tri: list[dict], stats: dict) -> str:
    from collections import Counter
    text = {u["id"]: u["text"] for u in read_jsonl(work / "02_units.jsonl")}
    c = Counter(r["status"] for r in tri)
    L = ["# llmfix report (đề xuất 7)", "",
         f"LLM: `{stats['engine']}`. Cửa sổ: {stats['windows']}, có trả lời: {stats['answered']}, dùng được: "
         f"{stats['parsed']} ({stats['repaired']} phải sửa), không đọc được: {stats['unparsed']}, "
         f"không có đường trên lưới: {stats['no_path']}, cũ (05_align đã đổi): {stats['stale']}. "
         f"LLM đổi cách xếp: **{stats['changed']}** cửa sổ"
         + (f"; bỏ {stats.get('rejected', 0)} cửa sổ có tổng pot kém MAP quá {stats['max_loss']}" if stats.get("max_loss") is not None else "")
         + ".", "",
         "Trạng thái 06_triage: " + ", ".join(f"{k} {c[k]}" for k in ("auto", "llm", "human")), "",
         "## Ví dụ cửa sổ LLM đổi cách xếp", ""]
    for ex in stats["examples"]:
        L.append(f"### cửa sổ {ex['window']} (tiết {ex['sec']})")
        L.append("MAP: " + " · ".join(f"{len(z)}-{len(v)} p={p:.2f}" for z, v, p in ex["map"]))
        for z, v, lab in ex["llm"]:
            L.append(f"- **{len(z)}-{len(v)}** ({lab}) 漢 {''.join(text[x] for x in z)[:40]} | Vi "
                     f"{' '.join(text[x] for x in v)[:100]}")
        L.append("")
    return "\n".join(L) + "\n"
