"""Cut the Thượng sĩ ngữ lục poem pages (Tổng tập 02, PDF 154-218) into TBUNG-style region crops.

Each poem page holds typed Han (large glyphs, horizontal) plus Phiên âm / Dịch nghĩa / Dịch thơ. The Han blocks go to
ocr-zh (row mode), the rest to ocr-vi. Han rows are found on the image by their height; the labels and the footnote
start come from an earlier full-page ocr-vi export (--lines).

    python tools/tsnl_regions.py --pdf <book.pdf> --lines ../ocr-vi/out/tsnl-vi/lines.jsonl --out ../tsnl-ocr2
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ocr_zh.rows import INK, ink_bands, split_rows  # noqa: E402

FIRST, LAST, DPI = 154, 218, 300
HAN_H = (120, 215)          # ink height of a typed Han row at 300 dpi; Vietnamese lines are 60-126
LABELS = {"phienam": "pa", "dichnghia": "dn", "dichtho": "dt"}


def plain(text: str) -> str:
    t = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return re.sub(r"[^a-z]", "", "".join(c for c in t if not unicodedata.combining(c)))


def page_gray(doc, p: int) -> np.ndarray:
    px = doc[p - 1].get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY)
    return np.frombuffer(px.samples, np.uint8).reshape(px.height, px.width)


def page_bands(gray: np.ndarray) -> list[dict]:
    m = int(0.04 * gray.shape[1])                       # scan edges
    out = []
    for y0, y1 in ink_bands(gray[:, m:-m], gap=4):
        xs = np.flatnonzero((gray[y0:y1, m:-m] < INK).any(axis=0))
        # drop specks far from the text (scan dust: few inked columns), they shift the band and open a fake gap
        groups = np.split(xs, np.flatnonzero(np.diff(xs) > 100) + 1)
        xs = np.concatenate([g for g in groups if len(g) >= 50] or groups)
        out.append({"y0": y0, "y1": y1, "x0": int(xs[0]) + m, "x1": int(xs[-1]) + 1 + m, "inked": len(xs)})
    return out


def han_shaped(gray: np.ndarray, b: dict) -> bool:
    """Typed Han: separate square glyphs. A bold Vietnamese title of the same height has words much wider than tall."""
    h = b["y1"] - b["y0"]
    cols = np.flatnonzero((gray[b["y0"]:b["y1"], b["x0"]:b["x1"]] < INK).any(axis=0))
    cut = np.flatnonzero(np.diff(cols) > 11)
    widths = cols[np.r_[cut, len(cols) - 1]] - cols[np.r_[0, cut + 1]] + 1
    gaps = cols[cut + 1] - cols[cut]                    # a wide hole: a short line and a translator name merged
    return bool(widths.max() <= 1.35 * h and (not len(gaps) or gaps.max() <= 2.6 * h))


def label_of(band: dict, ocr: list[dict]) -> str | None:
    if band["x0"] > 700:
        return None
    for ln in ocr:
        x0, y0, x1, y1 = ln["box"]
        if y0 < (band["y0"] + band["y1"]) / 2 < y1 and x0 < 700:
            t = plain(ln["text"])
            for key, part in LABELS.items():
                if t.startswith(key):
                    return part
    return None


def footnote_top(bands: list[dict], ocr: list[dict], height: int) -> float:
    cuts = [ln["box"][1] + 15 for ln in ocr if ln["kind"] in ("footnote", "page_no") and ln["box"][1] > 0.4 * height]
    cuts += [b["y0"] for b in bands if b["y1"] - b["y0"] <= 45 and b["inked"] > 800 and b["x0"] < 700   # a solid rule, not two far specks
             and b["y0"] > 0.4 * height]
    cuts += [b["y0"] for b in bands if b["y0"] > 0.9 * height]      # page number
    return min(cuts, default=height)


def build(pdf: Path, lines: Path):
    by_page: dict[int, list[dict]] = {}
    for row in map(json.loads, lines.read_text(encoding="utf-8").splitlines()):
        by_page.setdefault(row["page"], []).append(row)
    regions, warnings, item, part = [], [], 0, "intro"
    with pymupdf.open(pdf) as doc:
        for p in range(FIRST, LAST + 1):
            gray = page_gray(doc, p)
            H, W = gray.shape
            ocr, bands = by_page.get(p, []), page_bands(gray)
            cut = footnote_top(bands, ocr, H)
            current = None
            for b in bands:
                h, w = b["y1"] - b["y0"], b["x1"] - b["x0"]
                if b["y0"] >= cut - 5 or h < 22 or (h < 40 and w < 150):
                    continue
                label = label_of(b, ocr)
                centred = abs((b["x0"] + b["x1"]) / 2 - W / 2) < 600
                is_han = label is None and HAN_H[0] <= h <= HAN_H[1] and centred and han_shaped(gray, b) and not (p == FIRST and b["y0"] < 0.5 * H)
                if is_han:
                    if part != "han":
                        item, part = item + 1, "han"
                elif label:
                    part = label
                elif part == "han":
                    warnings.append(f"p{p} y={b['y0']} h={h}: non-Han band right after Han, no label")
                if h > HAN_H[1]:
                    warnings.append(f"p{p} y={b['y0']} h={h}: very tall band (touching rows?) in {part}")
                key = (item, part)
                if current is None or current["key"] != key:
                    current = {"key": key, "page": p, "item": item, "part": part, "bands": []}
                    regions.append(current)
                current["bands"].append(b)
        for r in regions:                                   # crop box: bands plus a margin
            H, W = page_gray(doc, r["page"]).shape
            bs = r.pop("bands")
            r["box"] = [max(0, min(b["x0"] for b in bs) - 30), max(0, bs[0]["y0"] - 14),
                        min(W, max(b["x1"] for b in bs) + 30), min(H, bs[-1]["y1"] + 14)]
            r.pop("key")
    return regions, warnings


def write_dataset(pdf: Path, regions: list[dict], lang: str, folder: Path, sheets: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    mine = [r for r in regions if (r["part"] == "han") == (lang == "zh")]
    packed, meta, thumbs = pymupdf.open(), {}, []
    with pymupdf.open(pdf) as doc:
        for n, r in enumerate(mine, 1):
            x0, y0, x1, y1 = r["box"]
            crop = Image.fromarray(page_gray(doc, r["page"])[y0:y1, x0:x1])
            tmp = sheets / "crop.png"
            crop.save(tmp)
            page = packed.new_page(width=crop.width * 72 / DPI, height=crop.height * 72 / DPI)
            page.insert_image(page.rect, stream=tmp.read_bytes())
            meta[str(n)] = {"page": r["page"], "item_id": f"S{r['item']:03d}", "kind": "zh" if lang == "zh" else "vi",
                            **({} if lang == "zh" else {"part": r["part"]}), "box_px": r["box"]}
            t = crop.convert("RGB")
            t.thumbnail((330, 400))
            thumbs.append((f"{n} p{r['page']} S{r['item']:03d} {r['part']}", t))
    name = "han.pdf" if lang == "zh" else "vi.pdf"
    packed.save(folder / name, garbage=4, deflate=True)
    job = {"pages": f"1-{len(mine)}", "dpi": 200 if lang == "zh" else 300,
           "readers": ["cols", "hpage", "qwen"] if lang == "zh" else ["vietocr", "hunyuan", "qwen"],
           "crop_pdf": True, "region_crops": True, "regions": meta, "source": name}
    (folder / "job.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
    for s in range(0, len(thumbs), 30):                     # contact sheets for a visual check
        sheet = Image.new("RGB", (6 * 340, 5 * 420), (150, 150, 150))
        for i, (title, t) in enumerate(thumbs[s:s + 30]):
            x, y = (i % 6) * 340, (i // 6) * 420
            sheet.paste(t, (x + 5, y + 18))
            ImageDraw.Draw(sheet).text((x + 5, y + 4), title, fill="red")
        sheet.save(sheets / f"{lang}_{s // 30:02d}.png")
    print(lang, len(mine), "regions")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True, type=Path)
    ap.add_argument("--lines", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    regions, warnings = build(a.pdf, a.lines)
    sheets = a.out / "sheets"
    sheets.mkdir(parents=True, exist_ok=True)
    (a.out / "regions.json").write_text(json.dumps(regions, ensure_ascii=False), encoding="utf-8")
    for w in warnings:
        print("WARN", w)
    items = sorted({r["item"] for r in regions if r["item"]})
    for i in items:
        parts = {r["part"] for r in regions if r["item"] == i}
        if parts != {"han", "pa", "dn", "dt"}:
            print("WARN item", i, "parts", sorted(parts), "pages", sorted({r["page"] for r in regions if r["item"] == i}))
    print("items", len(items))
    # Han verse rows per item, to compare with the phiên âm lines after OCR
    rows = {}
    with pymupdf.open(a.pdf) as doc:
        for r in regions:
            if r["part"] == "han":
                x0, y0, x1, y1 = r["box"]
                got, why = split_rows(page_gray(doc, r["page"])[y0:y1, x0:x1])
                if got is None:
                    print("WARN item", r["item"], "p", r["page"], "rows not split:", why)
                rows[r["item"]] = rows.get(r["item"], 0) + len(got or [])
    (a.out / "han_rows.json").write_text(json.dumps(rows), encoding="utf-8")
    write_dataset(a.pdf, regions, "zh", a.out / "zh", sheets)
    write_dataset(a.pdf, regions, "vi", a.out / "vi", sheets)


if __name__ == "__main__":
    main()
