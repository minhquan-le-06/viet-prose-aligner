"""align: fit the scorer, align every section, write 05_align.jsonl and align_report.md (+ ablation)."""
from __future__ import annotations

import random
from collections import Counter
from pathlib import Path

import numpy as np

from . import scorer
from .io import read_jsonl, write_jsonl
from .signals import NAMES

FULL = ["len", "emb", "mt", "hv"]
ABLATION = [["len"], ["len", "emb"], ["len", "emb", "mt"], ["len", "hv"], FULL]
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


def run_align(work: Path, secs, null_pot: float, rounds: int, ablation: bool = True):
    model, results, stats = scorer.fit_align(secs, FULL, rounds=rounds, null_pot=null_pot)
    rows = beads_out(secs, results, model)
    write_jsonl(work / "05_align.jsonl", rows)
    abl = []
    if ablation:
        for g in ABLATION:
            if g == FULL:
                r2 = rows
            else:
                m2, res2, _ = scorer.fit_align(secs, g, rounds=rounds, null_pot=null_pot)
                r2 = beads_out(secs, res2, m2)
            abl.append((g, summary(r2), f1(bead_keys(r2), bead_keys(rows)), f1(links(r2), links(rows))))
    (work / "align_report.md").write_text(render(work, rows, model, stats, abl, null_pot), encoding="utf-8")
    return rows


def render(work: Path, rows, model, stats, abl, null_pot) -> str:
    units = {u["id"]: u for u in read_jsonl(work / "02_units.jsonl")}
    mt_path = work / "mt_vi.jsonl"
    mt = {r["id"]: r["mt_vi"] for r in read_jsonl(mt_path)} if mt_path.exists() else {}
    s = summary(rows)
    out = ["# align report", "",
           f"Scorer tự giám sát, {len(stats)} vòng; potential bead null (0-1, 1-0) = {null_pot}. "
           "Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.", ""]
    out += ["## Huấn luyện", "", "| vòng | dương | âm |", "|---|---|---|"]
    out += [f"| {x['round']} | {x['pos']} | {x['neg']} |" for x in stats]
    out += ["", "Trọng số (đặc trưng đã chuẩn hoá): " +
            ", ".join(f"`{NAMES[c]}` {w:+.2f}" for c, w in zip(model.cols, model.w)) + f", bias {model.w[-1]:+.2f}", ""]

    tc = Counter(r["type"] for r in rows)
    out += ["## Kiểu bead (đường MAP)", "", "| kiểu | số | tỉ lệ | posterior TB |", "|---|---|---|---|"]
    for t, n in tc.most_common():
        pm = np.mean([r["posterior"] for r in rows if r["type"] == t])
        out.append(f"| {t} | {n} | {n / len(rows):.1%} | {pm:.3f} |")
    out.append("")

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
