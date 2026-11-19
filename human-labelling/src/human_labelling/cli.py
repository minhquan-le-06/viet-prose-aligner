"""human-labelling command line."""
from __future__ import annotations

import argparse
import getpass
from pathlib import Path

from .loader import load_engine
from .server import Crops, serve

REPO = Path(__file__).resolve().parents[3]


def find_pdf(folder: Path, suffix: str) -> Path | None:
    hits = sorted(folder.glob(f"Hoan Ch*_{suffix}.pdf")) if folder.exists() else []
    return hits[0] if hits else None


def build(a: argparse.Namespace):
    review = Path(a.review)
    eng, _ = load_engine(a.book, Path(a.work), review, a.reviewer, fit=a.cmd == "serve" and not a.no_fit)
    return eng


def cmd_serve(a: argparse.Namespace) -> int:
    eng = build(a)
    vi_lines = Path(a.vi_lines or REPO / "ocr-vi" / "out" / a.book / "lines.jsonl")
    zh_lines = Path(a.zh_lines or REPO / "ocr-zh" / "out" / a.book / "lines.jsonl")
    pdfs = {"vi": Path(a.vi_pdf) if a.vi_pdf else find_pdf(REPO / "ocr-vi" / "docs" / "pdf", "vi"),
            "zh": Path(a.zh_pdf) if a.zh_pdf else find_pdf(REPO / "ocr-zh" / "docs" / "pdf", "han")}
    crops = Crops({"vi": vi_lines, "zh": zh_lines}, pdfs, {"vi": a.vi_dpi, "zh": a.zh_dpi},
                  Path(a.cache) if a.cache else Path(a.review).resolve().parents[1] / ".cache" / a.book)
    print("images:", crops.available(), flush=True)
    return serve(eng, crops, a.port, not a.no_browser)


def cmd_export(a: argparse.Namespace) -> int:
    eng = build(a)
    print(eng.export_gold())
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="human-labelling")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("serve", cmd_serve), ("export", cmd_export)):
        p = sub.add_parser(name)
        p.add_argument("--book", required=True)
        p.add_argument("--work", required=True, help="auto-aligner work dir, e.g. ../auto-aligner/work/hoan-chau-ky")
        p.add_argument("--review", required=True, help="review dir, e.g. review/hoan-chau-ky")
        p.add_argument("--reviewer", default=getpass.getuser())
        p.set_defaults(func=fn)
    p = sub.choices["serve"]
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--no-browser", action="store_true")
    p.add_argument("--no-fit", action="store_true", help="skip refitting the scorer (re-align is then unavailable)")
    p.add_argument("--vi-pdf"), p.add_argument("--zh-pdf")
    p.add_argument("--vi-lines"), p.add_argument("--zh-lines")
    p.add_argument("--vi-dpi", type=int, default=300)
    p.add_argument("--zh-dpi", type=int, default=200)
    p.add_argument("--cache", help="rendered page cache (default human-labelling/.cache/<book>)")
    a = ap.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    raise SystemExit(main())
