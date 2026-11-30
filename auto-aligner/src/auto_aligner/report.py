"""align: fit the scorer, align every section, write 05_align.jsonl and align_report.md (+ ablation)."""
from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path

import numpy as np

from . import align, scorer
from .io import read_jsonl, write_jsonl
from .signals import NAMES

FULL = scorer.FULL
ABLATION = [["len", "shape"], scorer.NOMT, scorer.NOEMB, ["len", "emb", "mtemb", "shape"], FULL]
SAVED = {"full": FULL, "noemb": scorer.NOEMB, "nomt": scorer.NOMT}  # -> scorer.json
NOTES = "<!-- notes: everything below this line is kept when the report is regenerated -->"


def beads_out(secs, results, model):
    rows = []
    for s, res in zip(secs, results):
        index = {tuple(map(int, bd)): r for r, bd in enumerate(s["beads"])}
        for bd in res["path"]:
            i, j, a, b = bd
            r = index.get(bd)
            feats = {n: round(float(v), 4) for n, v in zip(NAMES, s["X"][r]) if not n.startswith("t")} if r is not None else {}
            rows.append({"sec": s["sec"], "type": f"{a}-{b}", "zh": s["zids"][i:i + a], "vi": s["vids"][j:j + b],
                         "posterior": round(res["post"][bd], 4),
                         "logit": round(float(model.logit(s["X"][[r]])[0]), 3) if r is not None else None,
                         "features": feats})
    return rows


def links(rows):
    return {(z, v) for r in rows for z in r["zh"] for v in r["vi"]}


def f1(a: set, b: set) -> float:
    return 2 * len(a & b) / (len(a) + len(b)) if a or b else 1.0


def bead_keys(rows):
    return {(tuple(r["zh"]), tuple(r["vi"])) for r in rows}


def summary(rows):
    P = np.array([r["posterior"] for r in rows])
    return {"beads": len(rows), "ge90": float((P >= 0.9).mean()), "ge95": float((P >= 0.95).mean())}


def run_align(work: Path, secs, null_pot: float, rounds: int, ablation: bool = True,
              merge_pen: float = scorer.MERGE_PEN, cut_relief: float = scorer.CUT_RELIEF,
              quote_w: float = 0.0, type_prior: str = "onehot", null_ctx: tuple | None = None,
              grid: dict | None = None, swap_p: dict | None = None, pass2_on: bool = False):
    """swap_p: the proposal-5 keys of scorer.json (swap_thr, swap_k, ..., extra_pot); None / swap_thr None = off."""
    from . import swap
    lock_tails(work, secs)
    swap_p = dict(swap_p or {})
    swap_kw = swap.params_of(swap_p)
    ranges = extra_ranges(work, secs) if swap_p.get("extra_pot") is not None else []
    extra = {}
    for sec, lo, hi, *_ in ranges:
        extra.setdefault(sec, []).append(((lo, hi), float(swap_p["extra_pot"])))
    kw = {"rounds": rounds, "null_pot": null_pot, "merge_pen": merge_pen, "cut_relief": cut_relief,
          "quote_w": quote_w, "type_prior": type_prior, "null_ctx": null_ctx, "swap_kw": swap_kw, "extra": extra,
          "null_cut": swap_p.get("null_cut")}
    model, results, stats = scorer.fit_align(secs, FULL, **kw)
    rows = beads_out(secs, results, model)
    n_swaps = sum(len(r.get("swaps") or {}) for r in results)
    for s, res in zip(secs, results):
        if res.get("swaps"):
            swap.annotate(rows, s["sec"], res["swaps"], s["zids"], s["vids"])
    tagged = swap.label_extra(rows, [(r[0], r[4], r[5], r[3]) for r in ranges]) if ranges else 0
    if secs[0].get("anchor") == "vi":
        from . import pass2
        n_swaps += pass2.run(work, rows, model, {s["sec"]: s["ratio"] for s in secs})
    elif pass2_on:  # Hán-first: re-pair the leftover 1-0 / 0-1 rows regardless of position
        from . import pass2
        g = grid or {}
        n_swaps += pass2.run(work, rows, model, {s["sec"]: s["ratio"] for s in secs}, max_a=g.get("max_zh") or 1,
                             max_b=g.get("max_vi") or 8, width=12)
    stats.append({"swaps": n_swaps, "vi_extra": tagged, "extra_ranges": [r[:4] for r in ranges]})
    models, abl = {"full": model}, []
    for g in ABLATION if ablation else [g for g in SAVED.values() if g != FULL]:
        if g == FULL:
            r2 = rows
        else:
            m2, res2, _ = scorer.fit_align(secs, g, **{**kw, "swap_kw": None})
            r2 = beads_out(secs, res2, m2)
            models.update({k: m2 for k, v in SAVED.items() if v == g})
        abl.append((g, summary(r2), f1(bead_keys(r2), bead_keys(rows)), f1(links(r2), links(rows))))
    # the shared parameter set (docs: work/<book>/PARAMS.md); align / UI / cpu_potentials read it back
    params = {"merge_pen": merge_pen, "cut_relief": cut_relief, "quote_w": quote_w, "type_prior": type_prior,
              "null_ctx_pot": None if null_ctx is None else null_ctx[0],
              "null_ctx_thr": None if null_ctx is None else null_ctx[1], **(grid or {}), **swap_p}
    scorer.save_models(work / "scorer.json", models, null_pot, **params, groups=SAVED,
                       ratio={s["sec"]: s["ratio"] for s in secs},
                       width_vi={s["sec"]: s.get("width_vi") for s in secs})
    from .refine import refine_semi
    units = {u["id"]: u for u in read_jsonl(work / "02_units.jsonl")}
    mt_rows = {r["id"]: r for r in read_jsonl(work / "mt_vi.jsonl")} if (work / "mt_vi.jsonl").exists() else {}
    stats.append({"refine": refine_semi(rows, units, mt_rows, models["noemb"], {s["sec"]: s["ratio"] for s in secs},
                                        null_pot)})
    write_jsonl(work / "05_align.jsonl", rows)
    (work / "align_report.md").write_text(render(work, rows, model, stats, abl, null_pot), encoding="utf-8")
    return rows


def lock_tails(work: Path, secs) -> int:
    """Hán units flagged `untranslated` (clean.mark_untranslated_comments, Kiến Văn Lục) sit at the end of their
    section with no Việt counterpart: set s["tail0"] = index of the first one (scorer.lock_tail makes them 1-0).
    Books without the flag are untouched."""
    up = work / "02_units.jsonl"
    if not up.exists():
        return 0
    flagged = {u["id"] for u in read_jsonl(up) if u.get("untranslated")}
    n = 0
    for s in secs:
        idx = [i for i, z in enumerate(s["zids"]) if z in flagged]
        if idx:
            s["tail0"] = min(idx)
            n += 1
    return n


def extra_ranges(work: Path, secs) -> list[tuple]:
    """校勘記 ranges (swap.jiaokanji_ranges) as Hán grid points: [(sec, i_lo, i_hi, where, zh_from, zh_to)]."""
    from . import swap
    lp, up = work / "01_lines.jsonl", work / "02_units.jsonl"
    if not (lp.exists() and up.exists()):
        return []
    zh = [u for u in read_jsonl(up) if u["side"] == "zh"]
    pos = {z: (s["sec"], i) for s in secs for i, z in enumerate(s["zids"])}
    out = []
    for sec, za, zb, where in swap.jiaokanji_ranges(read_jsonl(lp), zh):
        if za in pos and zb in pos:
            out.append((sec, pos[za][1], pos[zb][1] + 1, where, za, zb))
    return out


def _group(t: str) -> str:
    a, b = map(int, t.split("-"))
    return "null (1-0, 0-1)" if 0 in (a, b) else ("1-x (một câu Hán)" if a == 1 else "2-x, 3-x (gộp câu Hán)")


def compare_types(work: Path, rows) -> list[str]:
    path = work / "baseline_types.json"
    if not path.exists():
        return []
    base = json.loads(path.read_text(encoding="utf-8"))
    now = Counter(_group(r["type"]) for r in rows)
    cols = [k for k in ("align", "triage") if k in base]
    old = {k: Counter() for k in cols}
    for k in cols:
        for t, n in base[k].items():
            old[k][_group(t)] += n
    out = ["## So với căn câu × câu (trước khi đổi)", "", base.get("note", ""), "",
           "| nhóm kiểu | " + " | ".join(f"trước ({k})" for k in cols) + " | sau (align) |",
           "|---|" + "---|" * (len(cols) + 1)]
    for g in ("1-x (một câu Hán)", "2-x, 3-x (gộp câu Hán)", "null (1-0, 0-1)"):
        out.append(f"| {g} | " + " | ".join(str(old[k][g]) for k in cols) + f" | {now[g]} |")
    out.append("| **tổng** | " + " | ".join(str(sum(old[k].values())) for k in cols) + f" | {len(rows)} |")
    return out + [""]


def mid_cuts(rows, units, mt, k: int = 20) -> list[str]:
    """Rows whose Việt span starts or ends inside a sentence (on a clause boundary)."""
    def sent(v):
        return (units[v]["sec"], units[v].get("sent"))
    bysent = {}
    for v, u in units.items():
        if u["side"] == "vi":
            bysent.setdefault(sent(v), []).append(v)
    cut = []
    for r in rows:
        if not r["vi"]:
            continue
        s0, s1 = bysent[sent(r["vi"][0])], bysent[sent(r["vi"][-1])]
        if s0[0] != r["vi"][0] or s1[-1] != r["vi"][-1]:
            cut.append(r)
    nz = sum(1 for r in rows if r["vi"])
    out = [f"## Cắt giữa câu Việt", "",
           f"{len(cut)}/{nz} hàng có Việt ({len(cut) / max(nz, 1):.1%}) bắt đầu hoặc kết thúc giữa một câu Việt "
           "(ở dấu phẩy / chấm phẩy / hai chấm).", "",
           f"### {min(k, len(cut))} ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng", ""]
    rng = random.Random(0)
    for r in sorted(rng.sample(cut, min(k, len(cut))), key=lambda r: r["zh"][0] if r["zh"] else r["vi"][0]):
        out.append(f"**{r['sec']} {r['type']}** p={r['posterior']:.3f}")
        for z in r["zh"]:
            out.append(f"- 漢 `{z}` {units[z]['text']}")
            if z in mt:
                out.append(f"  - MT: {mt[z]}")
        mine = set(r["vi"])
        ss = list(dict.fromkeys(v for x in r["vi"] for v in bysent[sent(x)]))
        out.append("- Vi: " + " | ".join(f"**{units[v]['text']}**" if v in mine else units[v]["text"] for v in ss))
        out.append("")
    return out


def render(work: Path, rows, model, stats, abl, null_pot) -> str:
    units = {u["id"]: u for u in read_jsonl(work / "02_units.jsonl")}
    mt_path = work / "mt_vi.jsonl"
    mt = {r["id"]: r["mt_vi"] for r in read_jsonl(mt_path)} if mt_path.exists() else {}
    s = summary(rows)
    out = ["# align report", "",
           f"Scorer tự giám sát, {sum('round' in x for x in stats)} vòng; potential bead null (0-1, 1-0) = {null_pot}. "
           "Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.", ""]
    out += ["## Huấn luyện", "", "| vòng | dương | âm |", "|---|---|---|"]
    out += [f"| {x['round']} | {x['pos']} | {x['neg']} |" for x in stats if "round" in x]
    out += ["", "Trọng số (đặc trưng đã chuẩn hoá): " +
            ", ".join(f"`{NAMES[c]}` {w:+.2f}" for c, w in zip(model.cols, model.w)) + f", bias {model.w[-1]:+.2f}", "",
            "Prior Hán-first cố định (cộng vào logit, đơn vị thô): " +
            ", ".join(f"`{f}` {w:+.2f}" for f, w in model.prior.items()) +
            " — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).", ""]

    tc = Counter(r["type"] for r in rows)
    vi_anchor = any("zsent" in u for u in units.values())
    if vi_anchor:
        cap = sum(len(r["zh"]) == align.MAX_ZH and bool(r["vi"]) for r in rows)
        long_vi = sum(u["side"] == "vi" and len(u["text"]) > 200 for u in units.values())
        out += [f"Lấy câu Việt làm chuẩn: hàng chạm trần {align.MAX_ZH} vế Hán: **{cap}** (nên soát); "
                f"câu Việt dài hơn 200 ký tự: {long_vi}.", ""]
    out += ["## Kiểu bead (đường MAP)", "",
            "Hàng = vế Hán (a) × câu Việt (b)." if vi_anchor else "Hàng = câu Hán (a) × vế Việt (b).", "",
            "| kiểu | số | tỉ lệ | posterior TB |", "|---|---|---|---|"]
    for t, n in tc.most_common():
        pm = np.mean([r["posterior"] for r in rows if r["type"] == t])
        out.append(f"| {t} | {n} | {n / len(rows):.1%} | {pm:.3f} |")
    out.append("")
    out += compare_types(work, rows)
    ref = next((x["refine"] for x in stats if "refine" in x), None)
    if ref:
        out += ["## Tách thêm ở ；", "",
                f"Hàng có câu Hán chứa ； bên trong: {ref['rows_with_semi']}; thử tách (1 câu Hán, ≥ 2 vế Việt): "
                f"{ref['tried']}; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): "
                f"**{ref['accepted']}**.", ""]
    sw = next((x for x in stats if "swaps" in x), None)
    if sw is not None:
        out += ["## Đảo thứ tự (swap) và Việt thừa (đề xuất 5)", "",
                f"Liên kết phi đơn điệu tách khỏi DP: **{sw['swaps']}** (hàng 1-0 của câu Hán + hàng 0-1 của vế Việt, "
                f"`tag: swap`). Vùng 校勘記 \"bản Việt dài hơn\": {len(sw['extra_ranges'])}; hàng 0-1 gắn `vi_extra`: "
                f"{sw['vi_extra']}.", ""]
        for r in rows:
            if r.get("tag") == "swap" and r["zh"]:
                out.append(f"- {r['sec']} {r['zh'][0]} ↔ {', '.join(r['swap']['vi'])} (pot {r['swap']['pot']}): "
                           f"{''.join(units[z]['text'] for z in r['zh'])[:40]} ↔ "
                           f"{' '.join(units[v]['text'] for v in r['swap']['vi'])[:80]}")
        out += [f"- 校勘記 {w}: tiết {sec}, Hán lưới {lo}..{hi}" for sec, lo, hi, w in sw["extra_ranges"]]
        out.append("")
    out += mid_cuts(rows, units, mt)

    P = np.array([r["posterior"] for r in rows])
    edges = [0, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95, .99, 1.0001]
    h, _ = np.histogram(P, bins=edges)
    out += ["## Posterior của bead trên đường MAP", "",
            f"{s['beads']} bead; ≥ 0.9: **{s['ge90']:.1%}**, ≥ 0.95: **{s['ge95']:.1%}**.", "",
            "| khoảng | số | |", "|---|---|---|"]
    for lo, hi, n in zip(edges, edges[1:], h):
        out.append(f"| [{lo:.2f}, {min(hi, 1):.2f}{']' if hi > 1 else ')'} | {n} | {'█' * int(round(60 * n / len(P)))} |")
    nz = sum(len(r["zh"]) for r in rows if r["posterior"] >= 0.9)
    nv = sum(len(r["vi"]) for r in rows if r["posterior"] >= 0.9)
    tz = sum(len(r["zh"]) for r in rows)
    tv = sum(len(r["vi"]) for r in rows)
    out += ["", f"Đơn vị nằm trong bead ≥ 0.9: Hán {nz}/{tz} ({nz / tz:.1%}), Việt {nv}/{tv} ({nv / tv:.1%}).", ""]

    out += ["## Theo tiết", "", "| tiết | bead | ≥0.9 | null |", "|---|---|---|---|"]
    for sec in dict.fromkeys(r["sec"] for r in rows):
        rs = [r for r in rows if r["sec"] == sec]
        out.append(f"| {sec} | {len(rs)} | {np.mean([r['posterior'] >= 0.9 for r in rs]):.1%} | "
                   f"{sum(r['type'] in ('0-1', '1-0') for r in rs)} |")
    out.append("")

    if abl:
        out += ["## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)", "",
                "| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |", "|---|---|---|---|"]
        for g, sm, fb, fl in abl:
            out.append(f"| {' + '.join(g)} | {sm['ge90']:.1%} | {fb:.3f} | {fl:.3f} |")
        out.append("")

    low = [r for r in rows if r["posterior"] < 0.9]
    rng = random.Random(0)
    pick = sorted(rng.sample(range(len(low)), min(30, len(low))))
    out += [f"## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng {len(low)})", ""]
    for k in pick:
        r = low[k]
        f = r["features"]
        fs = ", ".join(f"{n} {f[n]:.2f}" for n in ("emb", "mt", "chrf", "hv", "len_abs") if n in f)
        out.append(f"**{r['sec']} {r['type']}** p={r['posterior']:.3f}" + (f" ({fs})" if fs else ""))
        for z in r["zh"]:
            out.append(f"- 漢 `{z}` {units[z]['text']}")
            if z in mt:
                out.append(f"  - MT: {mt[z]}")
        for v in r["vi"]:
            out.append(f"- Vi `{v}` {units[v]['text']}")
        out.append("")

    old = (work / "align_report.md").read_text(encoding="utf-8") if (work / "align_report.md").exists() else ""
    kept = old.split(NOTES, 1)[1] if NOTES in old else "\n"
    return "\n".join(out) + "\n" + NOTES + kept
