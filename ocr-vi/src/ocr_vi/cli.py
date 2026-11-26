"""ocr-vi command line.

  ocr-vi run --pdf vi.pdf --pages 7-11 --workdir work/<book>         render, read, merge -> <workdir>/ocr/vi_NNNN.json
  ocr-vi export --workdir work/<book> --out out/<book>               text files + lines.jsonl for the aligner
  ocr-vi review --workdir work/<book> --out out/<book> --pdf vi.pdf  web page: check flagged lines, Apply writes them back
  ocr-vi estimate --pdf vi.pdf --pages 1-300 --workdir work/<book>   time a Kaggle T4 x2 session needs
  ocr-vi status --workdir work/<book>                                pages per reader, disputed words
  ocr-vi pack kaggle_upload --pdf vi.pdf --pages 1-300               folder to upload as a private Kaggle dataset
  ocr-vi bundle out.zip --workdir work/<book> / ocr-vi import out.zip --workdir work/<book>
One workdir per book (work/hoan-chau-ky, work/kien-van-luc): page files are named by page number only.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from . import __version__, readers, render

BUNDLE_VERSION = 1


def _device(name: str) -> str:
    if name != "auto":
        return name
    try:
        import torch  # noqa: PLC0415

        return "cuda" if torch.cuda.is_available() else "cpu"
    except ImportError:
        return "cpu"


def _job(args) -> dict:
    """Settings: defaults < job.json < command line."""
    job = {"pages": "", "dpi": 300, "readers": list(readers.READERS)}
    if getattr(args, "job", None):
        job.update(json.loads(Path(args.job).read_text(encoding="utf-8")))
    if getattr(args, "pages", None) is not None:
        job["pages"] = args.pages
    if getattr(args, "dpi", None):
        job["dpi"] = args.dpi
    if getattr(args, "readers", None):
        job["readers"] = [r.strip() for r in args.readers.split(",") if r.strip()]
    return job


def _done_pages(workdir: Path) -> list[int]:
    return sorted(int(f.stem.split("_")[1]) for f in (workdir / "ocr").glob("vi_*.json"))


def cmd_run(args) -> int:
    job, workdir, pdf = _job(args), Path(args.workdir), Path(args.pdf)
    region_file = workdir / "tbung_regions.json"
    if not region_file.exists() and job.get("regions") is not None:
        workdir.mkdir(parents=True, exist_ok=True)
        region_file.write_text(json.dumps({"regions": job["regions"]}, ensure_ascii=False, indent=1), encoding="utf-8")
    region_map = json.loads(region_file.read_text(encoding="utf-8")).get("regions", {}) if region_file.exists() else {}
    pages = render.parse_pages(job["pages"], max(map(int, region_map), default=0)) if region_file.exists() else \
        render.parse_pages(job["pages"], render.page_count(pdf))
    device = _device(args.device)
    print(f"ocr-vi {__version__}: {len(pages)} pages of {pdf.name}, readers {job['readers']}, {device}", flush=True)
    have_crops = region_file.exists() and all(readers.page_image(workdir, p).exists() for p in pages)
    if not have_crops and (not region_file.exists() or job.get("crop_pdf")):
        for p in pages:
            render.render_page(pdf, p, int(job["dpi"]), readers.page_image(workdir, p))
    (workdir / "job.json").parent.mkdir(parents=True, exist_ok=True)
    (workdir / "job.json").write_text(json.dumps({**job, "pdf": pdf.name}, ensure_ascii=False), encoding="utf-8")
    t = readers.run_ensemble(workdir, pages, device, int(job["dpi"]), job, args.force)
    print(f"merged {t['pages']} pages, {t['words']} words, {t['unresolved']} disputed words, "
          f"{t['fallback_lines']} fallback lines", flush=True)
    missing = [p for p in pages if not (workdir / "ocr" / f"vi_{p:04d}.json").exists()]
    if missing:
        print(f"{len(missing)} pages have no result yet (first: {missing[:10]}); run again to continue", flush=True)
    return 0


def cmd_estimate(args) -> int:
    job, workdir = _job(args), Path(args.workdir)
    pages = render.parse_pages(job["pages"], render.page_count(Path(args.pdf)))
    e = readers.estimate(workdir, pages, job["readers"])
    print(json.dumps(e, ensure_ascii=False))
    print(f"Estimate (Kaggle T4 x2): {e['pages']} pages, readers {job['readers']}, about {e['seconds_per_page']:.0f} s/page "
          f"-> {e['hours']:.1f} h for the pages still to read.")
    if args.hours and e["hours"] > args.hours:
        per = max(1, int((args.hours * 3600 - readers.SETUP_SECS) / max(e["seconds_per_page"], 1)))
        print(f"WARNING: longer than the {args.hours:g} h session. It stops by itself and keeps what is done; run again "
              f"to continue, or pack about {per} pages per session / account.")
    return 0


def cmd_status(args) -> int:
    workdir = Path(args.workdir)
    n = {r: len(list((workdir / "ocr_alt" / r).glob("vi_*.json"))) for r in readers.READERS}
    secs = {}
    for r in readers.READERS:
        v = [json.loads(f.read_text(encoding="utf-8")).get("secs", 0) for f in (workdir / "ocr_alt" / r).glob("vi_*.json")]
        if v:
            secs[r] = round(sum(v) / len(v), 1)
    st = [json.loads((workdir / "ocr" / f"vi_{p:04d}.json").read_text(encoding="utf-8")).get("stats", {})
          for p in _done_pages(workdir)]
    out = {"pages_per_reader": n, "merged_pages": len(st), "words": sum(s.get("words", 0) for s in st),
           "disputed_words": sum(s.get("unresolved", 0) for s in st),
           "fallback_lines": sum(s.get("fallback_lines", 0) for s in st), "seconds_per_page": secs}
    print(json.dumps(out, ensure_ascii=False))
    if args.require and len(st) < args.require:
        print(f"ERROR: {len(st)} merged pages, expected at least {args.require}", file=sys.stderr)
        return 1
    return 0


def page_lines(workdir: Path, p: int):
    """Merged lines of one page after layout and footnote-marker removal (what the aligner gets)."""
    from .base import OcrLine  # noqa: PLC0415
    from .layout import book_profile, strip_footnote_markers, vi_layout  # noqa: PLC0415

    data = json.loads((workdir / "ocr" / f"vi_{p:04d}.json").read_text(encoding="utf-8"))
    a = json.loads(readers.alt_file(workdir, "vietocr", p).read_text(encoding="utf-8"))
    lines = vi_layout([OcrLine.from_dict(d) for d in data["lines"]], *a["size"],
                      region_mode=(workdir / "tbung_regions.json").exists(),
                      woodblock=book_profile(workdir).get("profile") == "woodblock")
    raws = [ln.text for ln in lines]
    strip_footnote_markers(lines)
    return lines, raws, a


def cmd_export(args) -> int:
    export(Path(args.workdir), Path(args.out), [Path(p) for p in (args.reviews or [])])
    return 0


def cmd_review(args) -> int:
    from . import review  # noqa: PLC0415

    workdir = Path(args.workdir)
    state = Path(args.state) if args.state else None
    pdf = review.resolve_pdf(args.pdf, workdir, state)
    return review.serve(workdir, Path(args.out), pdf, args.port, not args.no_browser,
                        state)


def export(workdir: Path, out: Path, reviews: list[Path] | None = None) -> None:
    if reviews:
        from . import review  # noqa: PLC0415
        for state in reviews:
            cache = review.read_cache(workdir, state)
            review.apply_reviews(workdir, cache)
            review.write_cache(workdir, cache, state)
    region_file = workdir / "tbung_regions.json"
    region_map = json.loads(region_file.read_text(encoding="utf-8")).get("regions", {}) if region_file.exists() else {}
    raw_dir, clean_dir = out / "02_ocr_tho" / "viet", out / "03_text_sach"
    raw_dir.mkdir(parents=True, exist_ok=True)
    clean_dir.mkdir(parents=True, exist_ok=True)
    clean, flagged, n = [], [], 0
    with open(out / "lines.jsonl", "w", encoding="utf-8", newline="\n") as jl:
        for p in _done_pages(workdir):
            lines, raws, a = page_lines(workdir, p)
            # raw OCR = the untouched VietOCR whole-line reading, top to bottom
            raw = [ln["vt"] for ln in sorted(a["lines"], key=lambda d: (d["y0"] + d["y1"]) / 2)]
            (raw_dir / f"vi_{p:04d}.txt").write_text("\n".join(raw) + "\n", encoding="utf-8")
            for i, (ln, before) in enumerate(zip(lines, raws)):
                region = region_map.get(str(p), {})
                jl.write(json.dumps({"page": p, "idx": i, "kind": ln.kind, "text": ln.text, "merged": before,
                                     **({"source_page": region.get("page"), "item_id": region.get("item_id"),
                                        "region_kind": region.get("kind"), "region_part": region.get("part", "pa"),
                                        "region_line_kind": ln.kind} if region else {}),
                                     "flags": ln.flags, "conf": round(ln.conf, 3), "engine": ln.engine,
                                     "box": [ln.x0, ln.y0, ln.x1, ln.y1]}, ensure_ascii=False) + "\n")
                n += 1
                if ln.kind in ("body", "heading"):
                    clean.append(ln.text)
                    if any(f in ln.flags for f in ("ocr_disagree", "ocr_fallback")):
                        flagged.append(f"{p}\t{i}\t{','.join(ln.flags)}\t{ln.text}")
    (clean_dir / "viet.txt").write_text("\n".join(clean) + "\n", encoding="utf-8")
    (out / "review_flags.tsv").write_text("page\tidx\tflags\ttext\n" + "\n".join(flagged) + ("\n" if flagged else ""),
                                          encoding="utf-8")
    print(f"{out}: {n} lines from {len(_done_pages(workdir))} pages, {len(clean)} body lines, {len(flagged)} to review")


def cmd_bundle(args) -> int:
    workdir, out = Path(args.workdir), Path(args.out)
    files = sorted((workdir / "ocr").glob("vi_*.json")) + sorted((workdir / "ocr_alt").glob("*/vi_*.json"))
    if args.pages:       # only these PDF pages, e.g. one collaborator's share
        keep = set(render.parse_pages(args.pages, 10**6))
        files = [f for f in files if int(f.stem.split("_")[1]) in keep]
    job = workdir / "job.json"
    region_file = workdir / "tbung_regions.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps({"version": BUNDLE_VERSION, "ocr_vi": __version__, "files": len(files) + int(region_file.exists()),
                                                "job": json.loads(job.read_text(encoding="utf-8")) if job.exists() else {}}))
        for f in files:
            z.write(f, f.relative_to(workdir).as_posix())
        if region_file.exists():
            z.write(region_file, "tbung_regions.json")
    print(f"{out}: {len(files)} files" + (" + tbung_regions.json" if region_file.exists() else ""))
    return 0


def cmd_import(args) -> int:
    workdir, n = Path(args.workdir), 0
    with zipfile.ZipFile(args.src) as z:
        if json.loads(z.read("manifest.json")).get("version") != BUNDLE_VERSION:
            raise SystemExit("bundle version mismatch")
        for name in z.namelist():
            parts = name.split("/")
            ok = name.endswith(".json") and ".." not in name and parts[-1].startswith("vi_") and (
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
    print(f"imported {n} files from {args.src} into {workdir}")
    return 0


def cmd_pack(args) -> int:
    out, pdf = Path(args.out), Path(args.pdf)
    root = Path(__file__).resolve().parents[2]
    if not (root / "pyproject.toml").exists():
        raise SystemExit("pack needs the source checkout (pip install -e .), not an installed wheel")
    out.mkdir(parents=True, exist_ok=True)
    for old in [*out.glob("*.whl"), *out.glob("*.pdf")]:
        old.unlink()
    subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-deps", "-q", "-w", str(out), str(root)], check=True)
    shutil.copy(pdf, out / "vi.pdf")
    job = _job(args)
    (out / "job.json").write_text(json.dumps({**job, "source": pdf.name}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{out}: wheel + vi.pdf + job.json {job}. Upload it as a private Kaggle dataset, "
          "then run notebooks/kaggle_ocr_vi.ipynb with that dataset attached.")
    return 0


def main(argv: list[str] | None = None) -> None:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(prog="ocr-vi", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def job_args(p):
        p.add_argument("--job", help="job.json with pages / dpi / readers (command-line options win)")
        p.add_argument("--pages", help='e.g. "7-11,20"; default: every page')
        p.add_argument("--dpi", type=int)
        p.add_argument("--readers", help="comma list from: " + ",".join(readers.READERS))

    p = sub.add_parser("run", help="render + read + merge")
    p.add_argument("--pdf", required=True)
    p.add_argument("--workdir", required=True, help="one folder per book, e.g. work/kien-van-luc")
    p.add_argument("--device", choices=["auto", "cuda", "cpu"], default="auto")
    p.add_argument("--force", action="store_true", help="read the pages again")
    job_args(p)
    p.set_defaults(fn=cmd_run)

    p = sub.add_parser("estimate", help="hours a Kaggle T4 x2 session needs for the pages not read yet")
    p.add_argument("--pdf", required=True)
    p.add_argument("--workdir", required=True, help="one folder per book, e.g. work/kien-van-luc")
    p.add_argument("--hours", type=float, default=0, help="warn when the estimate is longer than this session")
    job_args(p)
    p.set_defaults(fn=cmd_estimate)

    p = sub.add_parser("status", help="progress as one JSON line")
    p.add_argument("--workdir", required=True, help="one folder per book, e.g. work/kien-van-luc")
    p.add_argument("--require", type=int, default=0, help="exit 1 unless at least N pages are merged")
    p.set_defaults(fn=cmd_status)

    p = sub.add_parser("export", help="raw text, clean text, lines.jsonl, review list")
    p.add_argument("--workdir", required=True, help="one folder per book, e.g. work/kien-van-luc")
    p.add_argument("--out", required=True, help="e.g. out/kien-van-luc")
    p.add_argument("--reviews", action="append", help="review state JSON to reapply (repeatable)")
    p.set_defaults(fn=cmd_export)

    p = sub.add_parser("review", help="web page to check the flagged lines against the PDF")
    p.add_argument("--workdir", required=True, help="one folder per book, e.g. work/kien-van-luc")
    p.add_argument("--out", required=True, help="e.g. out/kien-van-luc")
    p.add_argument("--pdf", help="PDF path, relative to the current folder (remembered in <workdir>/review.json)")
    p.add_argument("--state", help="review JSON; e.g. review/tbung/ten.json")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--no-browser", action="store_true")
    p.set_defaults(fn=cmd_review)

    p = sub.add_parser("bundle", help="zip the results for another machine")
    p.add_argument("out")
    p.add_argument("--workdir", required=True, help="one folder per book, e.g. work/kien-van-luc")
    p.add_argument("--pages", help='only these pages, e.g. "48-88"; default: all')
    p.set_defaults(fn=cmd_bundle)

    p = sub.add_parser("import", help="unzip a bundle into the workdir")
    p.add_argument("src")
    p.add_argument("--workdir", required=True, help="one folder per book, e.g. work/kien-van-luc")
    p.set_defaults(fn=cmd_import)

    p = sub.add_parser("pack", help="build the Kaggle dataset folder")
    p.add_argument("out", nargs="?", default="kaggle_upload")
    p.add_argument("--pdf", required=True)
    job_args(p)
    p.set_defaults(fn=cmd_pack)

    args = ap.parse_args(argv)
    sys.exit(args.fn(args))


if __name__ == "__main__":
    main()
