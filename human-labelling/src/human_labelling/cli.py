"""human-labelling command line."""
from __future__ import annotations

import argparse
import getpass
import json
import sys
from pathlib import Path

from .loader import load_engine
from .server import Crops, serve, SourceBook

REPO = Path(__file__).resolve().parents[3]


PDF_GLOB = {"hoan-chau-ky": "Hoan Ch*_{suffix}.pdf", "kien-van-luc": "kien_van_luc_{suffix}.pdf"}


def find_pdf(folder: Path, suffix: str, book: str = "hoan-chau-ky") -> Path | None:
    """The book's own page PDF (never another book's: crops would come from the wrong pages)."""
    pat = PDF_GLOB.get(book, book.replace("-", "_") + "_{suffix}.pdf").format(suffix=suffix)
    hits = sorted(folder.glob(pat)) if folder.exists() else []
    return hits[0] if hits else None


def cache_dir(a: argparse.Namespace) -> Path:
    return Path(a.cache) if getattr(a, "cache", None) else Path(a.review).resolve().parents[1] / ".cache" / a.book


def is_poetry(work: str) -> bool:
    return (Path(work) / "06_poem_rows.jsonl").exists()


def ocr_sources(book: str) -> tuple[dict, dict]:
    """Defaults for books whose OCR runs live in `out/<book>-vi|zh` and whose line boxes refer to the cropped
    page PDF the OCR job read (`work/<book>-vi/vi.pdf`, `work/<book>-zh/han.pdf`)."""
    lines, pdfs = {}, {}
    for side, root, short, name in (("vi", "ocr-vi", "vi", "vi.pdf"), ("zh", "ocr-zh", "zh", "han.pdf")):
        run = REPO / root / "out" / f"{book}-{short}" / "lines.jsonl"
        if run.exists() and not (REPO / root / "out" / book / "lines.jsonl").exists():
            lines[side], pdfs[side] = run, REPO / root / "work" / f"{book}-{short}" / name
    return lines, pdfs


def job_pdfs(book: str) -> dict:
    """Page PDFs of a Kaggle OCR job kept in `ttvh2-ocr/<book>/{han,vi}/` (line boxes refer to these pages)."""
    root = REPO / "ttvh2-ocr" / book
    hits = {"zh": root / "han" / "han.pdf", "vi": root / "vi" / "vi.pdf"}
    return {side: p for side, p in hits.items() if p.exists()}


# scanned books outside the repo, for "view in book": (default path, PDF page - printed page[, dpi of region boxes])
SOURCE_BOOKS = {"tbung": (Path(r"D:\University\Sem5\IntroToNLP\Lab\Midterm\ThoVanTrangBungPhungKhacKhoan_BuiDuyTan.pdf"), 5),
                "tsnl-tho": (Path(r"D:\University\Sem5\IntroToNLP\Lab\Midterm\Tong Tap Van Hoc Viet Nam 02.pdf"), 1, 300)}


def read_part(a: argparse.Namespace) -> dict:
    p = getattr(a, "part", None)
    return json.loads(Path(p).read_text(encoding="utf-8")) if p else {}


def build(a: argparse.Namespace):
    review = Path(a.review)
    if is_poetry(a.work):
        from .poems import PoemEngine
        return PoemEngine(a.book, Path(a.work), review, a.reviewer)
    eng, _ = load_engine(a.book, Path(a.work), review, a.reviewer, fit=a.cmd == "serve" and not a.no_fit,
                         cache=cache_dir(a), sections=read_part(a).get("sections"))
    return eng


def cmd_serve(a: argparse.Namespace) -> int:
    eng = build(a)
    lines, run_pdfs = ocr_sources(a.book)
    run_pdfs = {**job_pdfs(a.book), **run_pdfs}
    vi_lines = Path(a.vi_lines or lines.get("vi") or REPO / "ocr-vi" / "out" / a.book / "lines.jsonl")
    zh_lines = Path(a.zh_lines or lines.get("zh") or REPO / "ocr-zh" / "out" / a.book / "lines.jsonl")
    pdfs = {"vi": Path(a.vi_pdf) if a.vi_pdf else run_pdfs.get("vi") or find_pdf(REPO / "ocr-vi" / "docs" / "pdf", "vi", a.book),
            "zh": Path(a.zh_pdf) if a.zh_pdf else run_pdfs.get("zh") or find_pdf(REPO / "ocr-zh" / "docs" / "pdf", "han", a.book)}
    crops = Crops({"vi": vi_lines, "zh": zh_lines}, pdfs, {"vi": a.vi_dpi, "zh": a.zh_dpi},
                  cache_dir(a))
    print("images:", crops.available(), flush=True)
    path, offset, *box_dpi = SOURCE_BOOKS.get(a.book, (None, 0))
    path = Path(a.book_pdf) if a.book_pdf else path
    book = SourceBook(path, crops, offset, *box_dpi) if path else None
    print("source book:", bool(book and book.info()), flush=True)
    return serve(eng, crops, a.port, not a.no_browser, book, a.result, read_part(a).get("name"))


def cmd_export(a: argparse.Namespace) -> int:
    eng = build(a)
    print(eng.export_gold())
    return 0


def cmd_import(a: argparse.Namespace) -> int:
    """Unpack reviewers' result files into the review dir (then run `auto-aligner export`)."""
    from auto_aligner.io import read_jsonl
    from .core import units_hash
    sha = units_hash(read_jsonl(Path(a.work) / "02_units.jsonl"))
    results = [json.loads(Path(f).read_text(encoding="utf-8")) for f in a.files]
    review, seen = Path(a.review), {}
    for f, r in zip(a.files, results):  # check everything before writing anything
        if r.get("format") != "human-labelling-result" or r.get("units_sha1") != sha:
            print(f"{f}: not a result file of this corpus (02_units differs) - nothing written", file=sys.stderr)
            return 1
        for sec in r["sections"]:
            if sec not in r["assigned"] or not all(x.isdigit() for x in sec.split(".")):
                print(f"{f}: unexpected section {sec!r} - nothing written", file=sys.stderr)
                return 1
            if sec in seen:
                print(f"section {sec} is in both {seen[sec]} and {f} - nothing written", file=sys.stderr)
                return 1
            seen[sec] = f
            if (review / f"{sec}.json").exists() and not a.force:
                print(f"{review / (sec + '.json')} exists (use --force) - nothing written", file=sys.stderr)
                return 1
    review.mkdir(parents=True, exist_ok=True)
    for f, r in zip(a.files, results):
        for sec, st in r["sections"].items():
            (review / f"{sec}.json").write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
        todo = [s for s in r["assigned"] if s not in r["reviewed"]]
        print(f"{Path(f).name}: {r['reviewer']}, reviewed {len(r['reviewed'])}/{len(r['assigned'])} sections"
              + (f", NOT reviewed: {' '.join(todo)}" if todo else ""))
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
    p.add_argument("--book-pdf", help="the whole scanned book (poem mode: view a line on its page)")
    p.add_argument("--vi-lines"), p.add_argument("--zh-lines")
    p.add_argument("--vi-dpi", type=int, default=300)
    p.add_argument("--zh-dpi", type=int, default=200)
    p.add_argument("--cache", help="rendered page cache (default human-labelling/.cache/<book>)")
    p.add_argument("--part", help="part.json of a review package: {name, sections}")
    p.add_argument("--result", help="where the export button writes the file to send back")
    q = sub.add_parser("import-results", help="unpack reviewers' result files into a review dir")
    q.add_argument("files", nargs="+"), q.add_argument("--work", required=True), q.add_argument("--review", required=True)
    q.add_argument("--force", action="store_true", help="overwrite existing section review files")
    q.set_defaults(func=cmd_import)
    p = sub.add_parser("migrate", help="carry a section's review (locks/edits/splits/tags/junk/summary) to a new align run")
    p.add_argument("--old-work", required=True), p.add_argument("--old-review", required=True, help="old <sec>.json")
    p.add_argument("--new-work", required=True), p.add_argument("--out", required=True, help="new <sec>.json (never overwritten without --force)")
    p.add_argument("--force", action="store_true"), p.add_argument("--report", help="also write the report here")
    p.set_defaults(func=cmd_migrate)
    a = ap.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    raise SystemExit(main())
