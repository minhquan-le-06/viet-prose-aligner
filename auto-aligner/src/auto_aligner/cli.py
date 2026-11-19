"""auto-aligner command line. Paths are required so one book never overwrites another."""
from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

from . import clean, segment
from .books import book_config
from .io import read_jsonl, write_jsonl, write_lines


def cmd_prep(a: argparse.Namespace) -> None:
    cfg = book_config(a.book)
    work, out = Path(a.work), Path(a.out)
    vi_lines, vi_rep = clean.clean_vi(read_jsonl(a.vi), cfg["vi_pages"])
    zh_lines, zh_rep = clean.clean_zh(read_jsonl(a.zh), cfg["zh_pages"])

    keep = ("side", "page", "idx", "role", "reason", "sec", "para", "text")
    write_jsonl(work / "01_lines.jsonl", ({k: ln[k] for k in keep} for ln in zh_lines + vi_lines))

    zh_units = segment.units(zh_lines, "zh")
    vi_units = segment.units(vi_lines, "vi")
    write_jsonl(work / "02_units.jsonl", zh_units + vi_units)
    write_lines(out / "03_text_sach" / "han.txt", (u["text"] for u in zh_units))
    write_lines(out / "03_text_sach" / "viet.txt", (u["text"] for u in vi_units))

    report = render_report(cfg, zh_lines, vi_lines, zh_units, vi_units, zh_rep, vi_rep)
    (work / "prep_report.md").write_text(report, encoding="utf-8")
    print(report.split("\n## Chi tiết")[0])


def render_report(cfg, zh_lines, vi_lines, zh_units, vi_units, zh_rep, vi_rep) -> str:
    out = ["# prep report", ""]
    checks = []
    for side, rep in (("zh", zh_rep), ("vi", vi_rep)):
        secs = rep["sections"]
        ok = len(secs) == cfg["sections"] and len(set(secs)) == len(secs)
        checks.append(f"- [{'x' if ok else ' '}] {side}: {len(secs)} tiết, khác nhau: {len(set(secs))}")
    same = zh_rep["sections"] == vi_rep["sections"]
    checks.append(f"- [{'x' if same else ' '}] cùng thứ tự tiết hai bên")
    left = sum(1 for u in zh_units if "校勘記" in u["text"])
    checks.append(f"- [{'x' if left == 0 else ' '}] 0 đơn vị Hán chứa 校勘記 (còn {left})")
    out += ["## Kiểm tra", *checks, ""]

    def roles(lines):
        c = Counter(ln["role"] if ln["role"] != "drop" else f"drop:{ln['reason']}" for ln in lines)
        return ", ".join(f"{k} {v}" for k, v in sorted(c.items()))
    out += ["## Dòng", f"- Hán: {roles(zh_lines)}", f"- Việt: {roles(vi_lines)}", ""]

    out += ["## Đơn vị theo tiết", "",
            "| tiết | Hán đv | Việt đv | Hán đoạn | Việt đoạn | Hán ký tự | Việt ký tự | Việt/Hán ký tự |",
            "|---|---|---|---|---|---|---|---|"]
    tot = [0] * 6
    for sec in zh_rep["sections"]:
        zu = [u for u in zh_units if u["sec"] == sec]
        vu = [u for u in vi_units if u["sec"] == sec]
        row = [len(zu), len(vu), len({u["para"] for u in zu}), len({u["para"] for u in vu}),
               sum(len(u["text"]) for u in zu), sum(len(u["text"]) for u in vu)]
        tot = [a + b for a, b in zip(tot, row)]
        ratio = row[5] / row[4] if row[4] else 0
        out.append(f"| {sec} | " + " | ".join(map(str, row)) + f" | {ratio:.2f} |")
    out.append("| **tổng** | " + " | ".join(map(str, tot)) + f" | {tot[5] / max(tot[4], 1):.2f} |")
    out.append("")

    warn = zh_rep["warnings"] + vi_rep["warnings"]
    out += ["## Cảnh báo", *(f"- {w}" for w in warn or ["(không có)"]), ""]
    out += ["## Chi tiết", "", f"Hán: 校勘記 ở {len(zh_rep['jiaokanji'])} trang, bỏ {zh_rep['running_heads']} tiêu đề chạy lề.", "",
            "### Việt: vùng chú thích bị nhãn `body`"]
    out += [f"- p{p} idx {i}: {t}" for p, i, t in vi_rep["footnote_zones"]]
    out += ["", "### Việt: câu đối đề mục tiết (bỏ)"]
    out += [f"- p{p} {h}: {t}" for p, h, t in vi_rep["titles"]]
    out += ["", "### Việt: khối phiên âm (bỏ khỏi vế Việt)"]
    out += [f"- p{p} ({n} dòng): {t}" for p, n, t in vi_rep["phien_am"]]
    return "\n".join(out) + "\n"


def cmd_signals_local(a: argparse.Namespace) -> None:
    from . import hanviet, signals
    work = Path(a.work)
    zh, vi, mt, emb = signals.load(work)
    ct, t, ck, k = hanviet.coverage(u["text"] for u in zh)
    print(f"Han-Viet coverage: {ct}/{t} char types, {ck}/{k} tokens ({ck / k:.2%})")
    print(f"MT: {len(mt)}/{len(zh)} units; embeddings: {'yes' if emb is not None else 'no (emb.npz missing)'}")
    secs = signals.build(work, width=a.width)
    signals.save(secs, work / "04_signals.npz")
    print(f"{sum(len(s['beads']) for s in secs)} candidate beads -> {work / '04_signals.npz'}")


def cmd_align(a: argparse.Namespace) -> None:
    from . import report, signals
    work = Path(a.work)
    secs = signals.load_saved(work / "04_signals.npz")
    rows = report.run_align(work, secs, null_pot=a.null_pot, rounds=a.rounds, ablation=not a.no_ablation)
    s = report.summary(rows)
    print(f"{s['beads']} beads, posterior >= 0.9: {s['ge90']:.1%}, >= 0.95: {s['ge95']:.1%}"
          f" -> {work / '05_align.jsonl'}, {work / 'align_report.md'}")


def cmd_triage_requests(a: argparse.Namespace) -> None:
    from . import triage
    work = Path(a.work)
    reqs, regions = triage.build_requests(work, a.tau)
    write_jsonl(work / "llm_requests.jsonl", reqs)
    print(f"{len(reqs)} requests ({len(regions)} regions) -> {work / 'llm_requests.jsonl'}")


def cmd_triage(a: argparse.Namespace) -> None:
    from . import triage
    work = Path(a.work)
    out, stats = triage.apply(work, a.tau, a.null_pot)
    (work / "triage_report.md").write_text(triage.render_report(work, out, stats, a.tau), encoding="utf-8")
    c = Counter(r["status"] for r in out)
    print(f"{len(out)} beads: " + ", ".join(f"{k} {c[k]}" for k in ("auto", "llm", "human")) +
          f" -> {work / '06_triage.jsonl'}, {work / 'triage_report.md'}")


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="auto-aligner")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prep", help="clean + structure + segment: lines.jsonl -> units")
    p.add_argument("--book", required=True)
    p.add_argument("--vi", required=True, help="ocr-vi/out/<book>/lines.jsonl")
    p.add_argument("--zh", required=True, help="ocr-zh/out/<book>/lines.jsonl")
    p.add_argument("--work", required=True, help="e.g. work/<book>")
    p.add_argument("--out", required=True, help="e.g. out/<book>")
    p.set_defaults(func=cmd_prep)
    p = sub.add_parser("signals-local", help="bead features from units + Kaggle cache -> 04_signals.npz")
    p.add_argument("--work", required=True)
    p.add_argument("--width", type=int, default=30, help="band half-width around the diagonal, in units")
    p.set_defaults(func=cmd_signals_local)
    p = sub.add_parser("align", help="scorer + HMM forward-backward -> 05_align.jsonl, align_report.md")
    p.add_argument("--work", required=True)
    p.add_argument("--rounds", type=int, default=2)
    p.add_argument("--null-pot", type=float, default=-5.0, help="potential of 0-1 / 1-0 beads")
    p.add_argument("--no-ablation", action="store_true")
    p.set_defaults(func=cmd_align)
    p = sub.add_parser("triage-requests", help="05_align -> llm_requests.jsonl (judge + region prompts) for Kaggle")
    p.add_argument("--work", required=True)
    p.add_argument("--tau", type=float, default=0.9, help="τ_auto: posterior below it starts a region")
    p.set_defaults(func=cmd_triage_requests)
    p = sub.add_parser("triage", help="llm_raw.jsonl -> 06_triage.jsonl (auto/llm/human), triage_report.md")
    p.add_argument("--work", required=True)
    p.add_argument("--tau", type=float, default=0.9, help="τ_auto (use the same value as triage-requests)")
    p.add_argument("--null-pot", type=float, default=-5.0, help="must match the align run")
    p.set_defaults(func=cmd_triage)
    a = ap.parse_args(argv)
    a.func(a)


if __name__ == "__main__":
    main()
