"""human-labelling command line."""
from __future__ import annotations

import argparse
import getpass
import sys
from pathlib import Path

from .loader import load_engine
from .server import Crops, serve

REPO = Path(__file__).resolve().parents[3]


PDF_GLOB = {"hoan-chau-ky": "Hoan Ch*_{suffix}.pdf", "kien-van-luc": "kien_van_luc_{suffix}.pdf"}


def find_pdf(folder: Path, suffix: str, book: str = "hoan-chau-ky") -> Path | None:
    """The book's own page PDF (never another book's: crops would come from the wrong pages)."""
    pat = PDF_GLOB.get(book, book.replace("-", "_") + "_{suffix}.pdf").format(suffix=suffix)
    hits = sorted(folder.glob(pat)) if folder.exists() else []
    return hits[0] if hits else None


def cache_dir(a: argparse.Namespace) -> Path:
    return Path(a.cache) if getattr(a, "cache", None) else Path(a.review).resolve().parents[1] / ".cache" / a.book


def build(a: argparse.Namespace):
    review = Path(a.review)
    eng, _ = load_engine(a.book, Path(a.work), review, a.reviewer, fit=a.cmd == "serve" and not a.no_fit,
                         cache=cache_dir(a))
    return eng


def cmd_serve(a: argparse.Namespace) -> int:
    eng = build(a)
    vi_lines = Path(a.vi_lines or REPO / "ocr-vi" / "out" / a.book / "lines.jsonl")
    zh_lines = Path(a.zh_lines or REPO / "ocr-zh" / "out" / a.book / "lines.jsonl")
    pdfs = {"vi": Path(a.vi_pdf) if a.vi_pdf else find_pdf(REPO / "ocr-vi" / "docs" / "pdf", "vi", a.book),
            "zh": Path(a.zh_pdf) if a.zh_pdf else find_pdf(REPO / "ocr-zh" / "docs" / "pdf", "han", a.book)}
    crops = Crops({"vi": vi_lines, "zh": zh_lines}, pdfs, {"vi": a.vi_dpi, "zh": a.zh_dpi},
                  cache_dir(a))
    print("images:", crops.available(), flush=True)
    return serve(eng, crops, a.port, not a.no_browser)


def cmd_export(a: argparse.Namespace) -> int:
    eng = build(a)
    print(eng.export_gold())
    return 0


def cmd_migrate(a: argparse.Namespace) -> int:
    from .migrate import migrate
    migrate(Path(a.old_work), Path(a.old_review), Path(a.new_work), Path(a.out), a.force,
            Path(a.report) if a.report else None)
    return 0


def main(argv=None) -> int:
    for f in (sys.stdout, sys.stderr):
        if hasattr(f, "reconfigure"):
            f.reconfigure(encoding="utf-8", errors="replace")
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
    p = sub.add_parser("migrate", help="carry a section's review (locks/edits/splits/tags/junk/summary) to a new align run")
    p.add_argument("--old-work", required=True), p.add_argument("--old-review", required=True, help="old <sec>.json")
    p.add_argument("--new-work", required=True), p.add_argument("--out", required=True, help="new <sec>.json (never overwritten without --force)")
    p.add_argument("--force", action="store_true"), p.add_argument("--report", help="also write the report here")
    p.set_defaults(func=cmd_migrate)
    a = ap.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    raise SystemExit(main())
