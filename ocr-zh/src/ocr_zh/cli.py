"""ocr-zh command line: run the readers, move results between machines, export for the aligner.

    One folder per book (page files are named by page number only): work/<book>, out/<book>, review/<book>.
    ocr-zh pack kaggle_upload --pdf docs/pdf/<book>_han.pdf --pages 15-81        laptop → Kaggle dataset folder
    ocr-zh run --pdf han.pdf --pages 15-81 --workdir work/<book>                 GPU machine
    ocr-zh bundle bundle_han.zip --workdir work/<book>                           results back to the laptop
    ocr-zh import bundle_han.zip --workdir work/<book> --review-dir review/<book>
    ocr-zh render --pdf docs/pdf/<book>_han.pdf --pages 15-81 --workdir work/<book>   page images for the review UI
    ocr-zh export --workdir work/<book> --out out/<book> --reviews review/<book>      lines.jsonl + page texts; applies review/<book>/*.json
    ocr-zh variants --workdir work/<book> --out out/<book>/variants              every reader and merge step, for eval_zh.py
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from . import readers, render

BUNDLE_VERSION = 1


def _job(args) -> dict:
    job = {"pages": "", "dpi": 200, "readers": list(readers.READERS)}
    if getattr(args, "job", None):
        job.update(json.loads(Path(args.job).read_text(encoding="utf-8")))
    if getattr(args, "pages", None) is not None:
        job["pages"] = args.pages
    if getattr(args, "dpi", None):
        job["dpi"] = args.dpi
    if getattr(args, "readers", None):
        job["readers"] = [r.strip() for r in args.readers.split(",") if r.strip()]
    return job


def find_pdf(arg: str) -> Path:
    """The PDF for a path that may hold `*`, or whose accents are stored decomposed (NFD) on disk.

    PowerShell 5.1 also mangles non-ASCII arguments, so `--pdf "docs\\pdf\\*_han.pdf"` is the safe way to name it."""
    import unicodedata  # noqa: PLC0415

    path = Path(arg)
    if path.exists():
        return path
    if "*" in path.name:
        hits = sorted(path.parent.glob(path.name))
        if len(hits) == 1:
            return hits[0]
        raise SystemExit(f"{arg}: {len(hits)} files match")
    want = unicodedata.normalize("NFC", path.name)
    for f in path.parent.glob("*.pdf"):
        if unicodedata.normalize("NFC", f.name) == want:
            return f
    raise SystemExit(f"no such PDF: {arg}")


def _pages(workdir: Path, reader: str = "cols") -> list[int]:
    return sorted(int(f.stem.split("_")[1]) for f in (workdir / "ocr_alt" / reader).glob("han_*.json"))


def page_rows(lines: list[dict]) -> list[str]:
    """Lines → the text page format of split_zh.read_page."""
    rows: list[str] = []
    for ln in lines:
        if ln["kind"] in ("heading", "title_zh"):
            rows.append("# " + ln["text"])
        elif ln["kind"] in ("body", "poem_zh"):
            if ln.get("para") and rows:
                rows.append("")
            rows.append(ln["text"])
        elif ln["kind"] == "ann_zh":
            rows.append(ln["text"])
    if rows and lines and next((ln for ln in lines if ln["kind"] in ("body", "heading", "poem_zh", "title_zh")), {}).get("para"):
        rows.insert(0, "")
    return rows


def _glossary(args) -> dict[str, str] | None:
    from .variants import load_glossary  # noqa: PLC0415

    return load_glossary(args.glossary) if getattr(args, "glossary", None) else None


def text_edits(lines: list[dict]) -> list[dict]:
    """Edits of a page, addressed by the rows of its text file: row = n-th body or heading line."""
    rows = [ln for ln in lines if ln["kind"] in ("body", "heading")]
    return [{"row": k, **e} for k, ln in enumerate(rows) for e in ln.get("edits", [])]


CHAR_FLAGS = ("char_", "row_", "layout_", "suspect_item")      # poem regions have no punctuation review


def flag_type(flags: list[str]) -> str:
    """Which review a flagged line belongs to: punct, char, or both."""
    char = any(f.startswith(CHAR_FLAGS) for f in flags)
    punct = any(not f.startswith(CHAR_FLAGS) for f in flags)
    return "both" if char and punct else "char" if char else "punct"


_EDIT_SIGN = {"voted": "→", "inserted": "+", "disagree": "?", "extra": "!"}


def edit_notes(edits: list[dict]) -> str:
    """Character edits of one line for the review list: 瀲→灝@7 (changed), +木瓜@8 (inserted),
    瀲?灝/澈@7 (readers disagree, A kept), !驩州記@6 (only A has it)."""
    out = []
    for e in edits:
        if e["kind"] in ("voted", "glossary"):
            out.append(f"{e['a']}→{e['text']}@{e['pos']}")
        elif e["kind"] == "disagree":
            out.append(f"{e['a']}?{'/'.join(e['votes'].values())}@{e['pos']}")
        else:
            out.append(f"{_EDIT_SIGN[e['kind']]}{e['text']}@{e['pos']}")
    return " ".join(out)


def cmd_run(args) -> int:
    job, workdir, pdf = _job(args), Path(args.workdir), find_pdf(args.pdf)
    region_file = workdir / "tbung_regions.json"
    if not region_file.exists() and job.get("regions") is not None:
        workdir.mkdir(parents=True, exist_ok=True)
        region_file.write_text(json.dumps({"regions": job["regions"]}, ensure_ascii=False, indent=1), encoding="utf-8")
    region_map = json.loads(region_file.read_text(encoding="utf-8")).get("regions", {}) if region_file.exists() else {}
    pages = render.parse_pages(job["pages"], max(map(int, region_map), default=0)) if region_file.exists() else \
        render.parse_pages(job["pages"], render.page_count(pdf))
    print(f"ocr-zh: {len(pages)} pages of {pdf.name}, readers {job['readers']}, {job['dpi']} dpi", flush=True)
    have_crops = region_file.exists() and all(readers.page_image(workdir, p).exists() for p in pages)
    if not have_crops and (not region_file.exists() or job.get("crop_pdf")):
        for p in pages:
            render.render_page(pdf, p, int(job["dpi"]), readers.page_image(workdir, p))
    (workdir / "job.json").write_text(json.dumps({**job, "pdf": pdf.name, "region_crops": bool(region_map)}, ensure_ascii=False), encoding="utf-8")
    readers.run_ensemble(workdir, pages, job, args.force)
    return 0


def cmd_status(args) -> int:
    workdir, out = Path(args.workdir), {}
    for r in readers.READERS:
        secs = [json.loads(f.read_text(encoding="utf-8")).get("secs", 0) for f in (workdir / "ocr_alt" / r).glob("han_*.json")]
        out[r] = {"pages": len(secs), "seconds_per_page": round(sum(secs) / len(secs), 1) if secs else None}
    print(json.dumps(out, ensure_ascii=False))
    return 1 if args.require and out["cols"]["pages"] < args.require else 0


def _suspect_items(item_lines: dict[str, list[dict]], gram: int = 4, min_lines: int = 3) -> set[str]:
    """Items whose OCR looks hallucinated: the same short phrase recurs on many rows."""
    bad = set()
    for item, rows in item_lines.items():
        seen: dict[str, set[int]] = {}
        for i, ln in enumerate(rows):
            t = ln["text"]
            for j in range(len(t) - gram + 1):
                seen.setdefault(t[j:j + gram], set()).add(i)
        if any(len(v) >= min_lines for v in seen.values()):
            bad.add(item)
    return bad


def _region_postfix(merged: dict[int, list[dict]], region_map: dict) -> None:
    """Region mode: only the first page of an item keeps title/annotation kinds; flag suspect items."""
    first: dict[str, int] = {}
    for p in sorted(merged):
        item = region_map.get(str(p), {}).get("item_id")
        if item and region_map[str(p)].get("kind") == "zh":
            first.setdefault(item, p)
    by_item: dict[str, list[dict]] = {}
    for p in sorted(merged):
        reg = region_map.get(str(p), {})
        item = reg.get("item_id")
        if not item:
            continue
        for ln in merged[p]:
            if first.get(item) != p and ln["kind"] in ("title_zh", "ann_zh"):
                ln["kind"] = "poem_zh"
            by_item.setdefault(item, []).append(ln)
    for item in _suspect_items(by_item):
        for ln in by_item[item]:
            if "suspect_item" not in ln["flags"]:
                ln["flags"] = [*ln["flags"], "suspect_item"]



def cmd_export(args) -> int:
    workdir, out = Path(args.workdir), Path(args.out)
    region_file = workdir / "tbung_regions.json"
    region_map = json.loads(region_file.read_text(encoding="utf-8")).get("regions", {}) if region_file.exists() else {}
    (out / "text").mkdir(parents=True, exist_ok=True)
    pages = _pages(workdir)
    if getattr(args, "pages", None):
        keep = set(render.parse_pages(args.pages, max(pages) if pages else 10**6))
        pages = [p for p in pages if p in keep]
    use = tuple(r for r in readers.READERS if r != "cols")
    raw = readers.merge_pages(workdir, pages, use=(), post=False, save=False)
    merged = readers.merge_pages(workdir, pages, use=use, post=not region_file.exists(),
                                 save=not args.dry,
                                 glossary=_glossary(args))
    if region_map:
        _region_postfix(merged, region_map)
    reviewed, conflicts = 0, []
    if args.reviews and Path(args.reviews).is_dir():
        from .review.core import apply_reviews  # noqa: PLC0415

        reviewed, conflicts = apply_reviews(merged, Path(args.reviews))
    (out / "review_conflicts.tsv").unlink(missing_ok=True)
    if conflicts:
        (out / "review_conflicts.tsv").write_text("page\tidx\tfile\tnow\treviewed\n" + "\n".join(conflicts) + "\n",
                                                  encoding="utf-8")
    n, flagged, count = 0, [], {"punct": 0, "char": 0, "both": 0}
    with open(out / "lines.jsonl", "w", encoding="utf-8", newline="\n") as jl:
        for p in sorted(merged):
            (out / "text" / f"han_{p:04d}.txt").write_text("\n".join(page_rows(merged[p])) + "\n", encoding="utf-8")
            for i, (ln, before) in enumerate(zip(merged[p], raw[p])):
                region = region_map.get(str(p), {})
                jl.write(json.dumps({"page": p, "idx": i, "kind": ln["kind"], "text": ln["text"], "merged": before["text"],
                                     **({"source_page": region.get("page"), "item_id": region.get("item_id"),
                                        "region_kind": region.get("kind"), "region_line_kind": ln["kind"]} if region else {}),
                                     "flags": ln["flags"], "conf": round(ln["conf"], 3), "engine": ln["engine"],
                                     "para": ln["para"], "edits": ln.get("edits", []),
                                     "box": [ln["x0"], ln["y0"], ln["x1"], ln["y1"]]},
                                    ensure_ascii=False) + "\n")
                n += 1
                if ln["kind"] in ("body", "heading", "title_zh", "ann_zh", "poem_zh") and ln["flags"] and ln["flags"] != ["reviewed"]:
                    kind = flag_type(ln["flags"])
                    count[kind] += 1
                    flagged.append(f"{p}\t{i}\t{kind}\t{','.join(ln['flags'])}\t{edit_notes(ln.get('edits', []))}\t{ln['text']}")
    (out / "review_flags.tsv").write_text("page\tidx\ttype\tflags\tedits\ttext\n" + "\n".join(flagged) +
                                          ("\n" if flagged else ""), encoding="utf-8")
    print(f"{out}: {n} lines from {len(merged)} pages, {len(flagged)} flagged "
          f"(punct {count['punct']}, char {count['char']}, both {count['both']}), {reviewed} lines corrected by review"
          + (f", {len(conflicts)} review conflicts (out/review_conflicts.tsv)" if conflicts else ""))
    return 0


def cmd_variants(args) -> int:
    """One folder of page texts per configuration, to score with eval/eval_zh.py."""
    from .vote_zh import clean_vlm  # noqa: PLC0415

    workdir, out = Path(args.workdir), Path(args.out)
    pages = _pages(workdir)
    configs = {"cols": ((), False, True), "cols+post": ((), True, True), "cols+hpage+post": (("hpage",), True, True),
               "cols+qwen+post": (("qwen",), True, True), "vote3": (("hpage", "qwen"), False, True),
               "vote3-punct+post": (("hpage", "qwen"), True, False), "vote3+post": (("hpage", "qwen"), True, True)}
    configs = {k: (*v, None) for k, v in configs.items()}
    if _glossary(args):
        configs["cols+post+gloss"] = ((), True, True, _glossary(args))
        configs["vote3+post+gloss"] = (("hpage", "qwen"), True, True, _glossary(args))
    for name, (use, post, chars, gloss) in configs.items():
        (out / name).mkdir(parents=True, exist_ok=True)
        merged = readers.merge_pages(workdir, pages, use=use, post=post, save=False, chars=chars, glossary=gloss)
        for p, lines in merged.items():
            (out / name / f"han_{p:04d}.txt").write_text("\n".join(page_rows(lines)) + "\n", encoding="utf-8")
        edits = {str(p): text_edits(lines) for p, lines in merged.items()}
        (out / name / "edits.json").write_text(json.dumps(edits, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in ("hpage", "qwen"):          # a page reader on its own: one text, no columns
        (out / r).mkdir(parents=True, exist_ok=True)
        for p in _pages(workdir, r):
            text = json.loads(readers.alt_file(workdir, r, p).read_text(encoding="utf-8"))["text"]
            (out / r / f"han_{p:04d}.txt").write_text(clean_vlm(text) + "\n", encoding="utf-8")
    print(f"{out}: {', '.join([*configs, 'hpage', 'qwen'])}")
    return 0


def cmd_bundle(args) -> int:
    """Zip the reader results (work/ocr, work/ocr_alt) and, with --review, one review file, for a person who
    cannot merge through git. --pages keeps only those pages."""
    workdir, out = Path(args.workdir), Path(args.out)
    files = sorted((workdir / "ocr").glob("han_*.json")) + sorted((workdir / "ocr_alt").glob("*/han_*.json"))
    if args.pages:
        keep = set(render.parse_pages(args.pages, 10**6))
        files = [f for f in files if int(f.stem.split("_")[1]) in keep]
    reviews = [Path(r) for r in args.review or []]
    region_file = workdir / "tbung_regions.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps({"version": BUNDLE_VERSION,
                                                  "files": len(files) + len(reviews) + int(region_file.exists())}))
        for f in files:
            z.write(f, f.relative_to(workdir).as_posix())
        if region_file.exists():
            z.write(region_file, "tbung_regions.json")
        for r in reviews:
            z.write(r, f"review/{r.name}")
    print(f"{out}: {len(files)} files + {len(reviews)} review files")
    return 0


def cmd_import(args) -> int:
    workdir, n, review = Path(args.workdir), 0, 0
    with zipfile.ZipFile(args.src) as z:
        if json.loads(z.read("manifest.json")).get("version") != BUNDLE_VERSION:
            raise SystemExit("bundle version mismatch")
        for name in z.namelist():
            parts = name.split("/")
            ok = name.endswith(".json") and ".." not in name and parts[-1].startswith("han_") and (
                (len(parts) == 2 and parts[0] == "ocr") or
                (len(parts) == 3 and parts[0] == "ocr_alt" and parts[1] in readers.READERS))
            if ok:
                dst = workdir.joinpath(*parts)
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(z.read(name))
                n += 1
            elif name == "tbung_regions.json":
                workdir.mkdir(parents=True, exist_ok=True)
                (workdir / name).write_bytes(z.read(name))
            elif len(parts) == 2 and parts[0] == "review" and name.endswith(".json") and ".." not in name:
                dst = Path(args.review_dir) / parts[1]
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(z.read(name))
                review += 1
    print(f"imported {n} files from {args.src} into {workdir}" + (f" and {review} review files into {args.review_dir}" if review else ""))
    return 0


def cmd_render(args) -> int:
    """Page images for the review UI (work/pages/han_NNNN.png, same dpi as the readers saw)."""
    pdf, workdir = find_pdf(args.pdf), Path(args.workdir)
    pages = render.parse_pages(args.pages or "", render.page_count(pdf))
    for p in pages:
        dst = readers.page_image(workdir, p)
        if args.force or not dst.exists():
            render.render_page(pdf, p, args.dpi, dst)
    print(f"{workdir / 'pages'}: {len(pages)} pages at {args.dpi} dpi")
    return 0


def cmd_pack(args) -> int:
    """Kaggle dataset folder: the wheel, job.json and a PDF that holds only the wanted pages."""
    import pymupdf  # noqa: PLC0415

    out, pdf = Path(args.out), find_pdf(args.pdf)
    root = Path(__file__).resolve().parents[2]
    out.mkdir(parents=True, exist_ok=True)
    for old in [*out.glob("*.whl"), *out.glob("*.pdf")]:
        old.unlink()
    subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-deps", "-q", "-w", str(out), str(root)], check=True)
    job = _job(args)
    if job["pages"]:
        # page numbers are kept; every other page is a copy of the first wanted one, so the upload stays small
        with pymupdf.open(pdf) as src:
            keep = render.parse_pages(job["pages"], len(src))
            src.select([p - 1 if p in keep else keep[0] - 1 for p in range(1, max(keep) + 1)])
            src.save(out / "han.pdf", garbage=4, deflate=True)
    else:
        shutil.copy(pdf, out / "han.pdf")
    (out / "job.json").write_text(json.dumps({**job, "source": pdf.name}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{out}: wheel + han.pdf + job.json {job}")
    return 0


def main(argv: list[str] | None = None) -> None:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(prog="ocr-zh", description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    def job_args(p):
        p.add_argument("--job", help="job.json with pages / dpi / readers (command-line options win)")
        p.add_argument("--pages", help='e.g. "8-12"; default: every page')
        p.add_argument("--dpi", type=int)
        p.add_argument("--readers", help="comma list from: " + ",".join(readers.READERS))

    p = sub.add_parser("run", help="render + read + merge (needs a GPU)")
    p.add_argument("--pdf", required=True)
    p.add_argument("--workdir", required=True, help="one folder per book, e.g. work/kien-van-luc")
    p.add_argument("--force", action="store_true")
    job_args(p)
    p.set_defaults(fn=cmd_run)
    p = sub.add_parser("status", help="pages and seconds per page of every reader")
    p.add_argument("--workdir", required=True, help="one folder per book, e.g. work/kien-van-luc")
    p.add_argument("--require", type=int, default=0)
    p.set_defaults(fn=cmd_status)
    p = sub.add_parser("export", help="lines.jsonl, one text file per page, review list")
    p.add_argument("--workdir", required=True, help="one folder per book, e.g. work/kien-van-luc")
    p.add_argument("--out", required=True, help="e.g. out/kien-van-luc")
    p.add_argument("--dry", action="store_true", help="do not rewrite work/ocr")
    p.add_argument("--glossary", help="the book's table of misread characters (wrong<TAB>right)")
    p.add_argument("--reviews", required=True, help="the book's folder of review/<book>/<name>.json (a missing folder applies nothing) whose finished corrections are applied")
    p.add_argument("--pages", help='only these pages, e.g. "56-102"')
    p.set_defaults(fn=cmd_export)
    p = sub.add_parser("variants", help="page texts of every reader and merge step, for eval_zh.py")
    p.add_argument("--workdir", required=True, help="one folder per book, e.g. work/kien-van-luc")
    p.add_argument("--out", required=True, help="e.g. out/kien-van-luc/variants")
    p.add_argument("--glossary", help="adds the +gloss configurations")
    p.set_defaults(fn=cmd_variants)
    p = sub.add_parser("bundle", help="zip the results for another machine")
    p.add_argument("out")
    p.add_argument("--workdir", required=True, help="one folder per book, e.g. work/kien-van-luc")
    p.add_argument("--pages", help='only these pages, e.g. "8-39"')
    p.add_argument("--review", action="append", help="review/<name>.json to add (repeatable)")
    p.set_defaults(fn=cmd_bundle)
    p = sub.add_parser("import", help="unzip a bundle into the workdir")
    p.add_argument("src")
    p.add_argument("--workdir", required=True, help="one folder per book, e.g. work/kien-van-luc")
    p.add_argument("--review-dir", required=True, help="where review files of the bundle go: review/<book>")
    p.set_defaults(fn=cmd_import)
    p = sub.add_parser("render", help="page images for the review UI")
    p.add_argument("--pdf", required=True)
    p.add_argument("--pages", help='e.g. "8-39"; default: every page')
    p.add_argument("--workdir", required=True, help="one folder per book, e.g. work/kien-van-luc")
    p.add_argument("--dpi", type=int, default=200)
    p.add_argument("--force", action="store_true")
    p.set_defaults(fn=cmd_render)
    p = sub.add_parser("pack", help="build the Kaggle dataset folder")
    p.add_argument("out", nargs="?", default="kaggle_upload")
    p.add_argument("--pdf", required=True)
    job_args(p)
    p.set_defaults(fn=cmd_pack)
    args = ap.parse_args(argv)
    raise SystemExit(args.fn(args))


if __name__ == "__main__":
    main()
