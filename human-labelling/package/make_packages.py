"""Build self-contained Windows review packages, one zip per reviewer (no Python / git needed on their side).

    human-labelling/.venv/Scripts/python.exe human-labelling/package/make_packages.py --book thien-uyen-tap-anh

Output: dist/<book>-review/<book>_review_phan<N>.zip. The unzipped layout mirrors the repo under app/, bundles this
machine's Python runtime, and ships the scorer's potentials (pots.pkl) instead of the signals it was fitted on.
Rebuilding after any `prep` run changes unit ids: results from older packages no longer import.
"""
from __future__ import annotations

import argparse
import json
import os
import pickle
import shutil
import sys
import zipfile
from pathlib import Path

from human_labelling.cli import job_pdfs
from human_labelling.loader import Fitter, load_params

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
WORK_FILES = ("02_units.jsonl", "05_align.jsonl", "06_triage.jsonl", "mt_vi.jsonl", "scorer.json")
SITE_PACKAGES = ("numpy", "numpy.libs", "PIL", "pymupdf", "fitz")
SKIP = shutil.ignore_patterns("__pycache__", "*.pyc", "test", "tests", "idlelib", "tkinter", "turtledemo",
                              "ensurepip", "site-packages")

BAT = """@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist "python\\python.exe" (
  echo Hay GIAI NEN toan bo file zip ra mot thu muc roi chay lai.
  pause
  exit /b 1
)
echo Dang khoi dong, trinh duyet se tu mo. Giu cua so nay trong luc review.
python\\python.exe -I -X utf8 -m human_labelling.cli serve --book {book} --work app\\auto-aligner\\work\\{book} --review review --reviewer {name} --part part.json --result {result} --cache cache --port {port}
pause
"""


def split(secs: list[str], rows: dict[str, int], weights: list[float]) -> list[list[str]]:
    """One contiguous run of sections per weight, row counts as close to the weights' shares as possible."""
    n, k = len(secs), len(weights)
    acc = [0]
    for s in secs:
        acc.append(acc[-1] + rows[s])
    want = [acc[-1] * w / sum(weights) for w in weights]
    best: dict[tuple[int, int], tuple[float, list[int]]] = {(0, 0): (0.0, [])}
    for p in range(1, k + 1):
        for j in range(1, n + 1):
            cands = [(best[(p - 1, i)][0] + (acc[j] - acc[i] - want[p - 1]) ** 2, best[(p - 1, i)][1] + [j])
                     for i in range(j) if (p - 1, i) in best]
            if cands:
                best[(p, j)] = min(cands)
    cuts = [0] + best[(k, n)][1]
    return [secs[a:b] for a, b in zip(cuts, cuts[1:])]


def runtime(dst: Path) -> None:
    """A relocatable copy of the running Python: interpreter, stdlib and only the packages the UI imports."""
    base = Path(sys.base_prefix)
    site = Path(sys.prefix) / "Lib" / "site-packages"
    dst.mkdir(parents=True)
    for f in base.iterdir():
        if f.is_file() and (f.suffix.lower() in (".exe", ".dll") or f.name == "LICENSE.txt"):
            shutil.copy2(f, dst / f.name)
    # PyMuPDF needs the C++ runtime, which a fresh Windows may lack
    shutil.copy2(Path(os.environ["SystemRoot"]) / "System32" / "msvcp140.dll", dst / "msvcp140.dll")
    shutil.copytree(base / "DLLs", dst / "DLLs", ignore=SKIP)
    shutil.copytree(base / "Lib", dst / "Lib", ignore=SKIP)
    sp = dst / "Lib" / "site-packages"
    sp.mkdir()
    for name in SITE_PACKAGES:
        shutil.copytree(site / name, sp / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "tests"))
    # paths relative to site-packages, so the folder works wherever it is unzipped
    (sp / "app.pth").write_text("../../../app/human-labelling/src\n../../../app/auto-aligner/src\n", encoding="ascii")


def copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", default="thien-uyen-tap-anh")
    ap.add_argument("--parts", type=int, default=3)
    ap.add_argument("--ratio", help="share of rows per package, e.g. 30:40:30 (overrides --parts)")
    ap.add_argument("--groups", help="explicit sections per package, e.g. 1.1-1.17,1.19;1.18,2.1-2.9 (overrides --parts)")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    book = a.book
    out = a.out or REPO / "dist" / f"{book}-review"
    work = REPO / "auto-aligner" / "work" / book

    saved = sorted((REPO / "human-labelling" / "review" / book).glob("[0-9]*.json"))
    if saved:
        print(f"warning: {len(saved)} review files already saved locally; packages start from the pipeline output",
              file=sys.stderr)

    rows: dict[str, int] = {}
    for line in (work / "05_align.jsonl").read_text(encoding="utf-8").splitlines():  # rows the UI shows
        sec = json.loads(line)["sec"]
        rows[sec] = rows.get(sec, 0) + 1
    secs = sorted(rows, key=lambda s: [int(x) for x in s.split(".")])
    if a.groups:
        parts, labels = [], []
        for group in a.groups.split(";"):
            part = []
            for span in group.split(","):
                lo, _, hi = span.partition("-")
                part += secs[secs.index(lo):secs.index(hi or lo) + 1]
            parts.append(part)
            labels.append("tiết " + ", ".join(s.replace("-", " đến ") for s in group.split(",")))
        if sorted(s for p in parts for s in p) != sorted(secs):
            raise SystemExit("--groups must list every section exactly once")
    else:
        parts = split(secs, rows, [float(x) for x in a.ratio.split(":")] if a.ratio else [1.0] * a.parts)
        labels = [f"tiết {p[0]} đến {p[-1]}" for p in parts]

    fitter = Fitter(work / "04_signals.npz", params=load_params(work), cache=REPO / "human-labelling" / ".cache" / book)
    fitter.done.wait()
    if fitter.error:
        raise fitter.error

    base = out / "_base"
    shutil.rmtree(base, ignore_errors=True)
    runtime(base / "python")
    app = base / "app"
    for proj, pkg in (("human-labelling", "human_labelling"), ("auto-aligner", "auto_aligner")):
        shutil.copytree(REPO / proj / "src" / pkg, app / proj / "src" / pkg, ignore=SKIP)
    copy(REPO / "auto-aligner" / "data" / "hanviet" / "hanviet.tsv", app / "auto-aligner" / "data" / "hanviet" / "hanviet.tsv")
    for f in WORK_FILES:
        copy(work / f, app / "auto-aligner" / "work" / book / f)
    for side in ("vi", "ocr-vi"), ("zh", "ocr-zh"):
        copy(REPO / side[1] / "out" / book / "lines.jsonl", app / side[1] / "out" / book / "lines.jsonl")
    pdfs = job_pdfs(book)
    if set(pdfs) != {"vi", "zh"}:
        raise SystemExit(f"page PDFs of both sides are needed under ttvh2-ocr/{book}/")
    for p in pdfs.values():
        copy(p, app / p.relative_to(REPO))

    own_guide = HERE / f"HUONG_DAN_{book}.txt"
    guide = (own_guide if own_guide.exists() else HERE / "HUONG_DAN.txt").read_text(encoding="utf-8")
    shared = [p for p in base.rglob("*") if p.is_file()]
    for n, part in enumerate(parts, 1):
        name = f"phan{n}"
        result = f"KET_QUA_{name}.json"
        count = sum(rows[s] for s in part)
        info = f"Phần {n}/{len(parts)}: {labels[n - 1]} ({len(part)} tiết, {count} hàng)."
        own = {
            "CHAY.bat": BAT.format(book=book, name=name, result=result, port=8870 + n).replace("\n", "\r\n").encode("ascii"),
            "HUONG_DAN.txt": guide.replace("{PART_INFO}", info).replace("{RESULT}", result)
                                  .replace("\n", "\r\n").encode("utf-8-sig"),
            "part.json": json.dumps({"name": name, "sections": part}).encode("ascii"),
            f"app/auto-aligner/work/{book}/pots.pkl": pickle.dumps({s: fitter.pots[s] for s in part},
                                                                  protocol=pickle.HIGHEST_PROTOCOL),
        }
        zp = out / f"{book}_review_{name}.zip"
        top = f"{book}_{name}"
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for p in shared:
                z.write(p, f"{top}/{p.relative_to(base).as_posix()}")
            for rel, data in own.items():
                z.writestr(f"{top}/{rel}", data)
        print(f"{zp}  {info}  {zp.stat().st_size / 1e6:.0f} MB")
    shutil.rmtree(base)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
