"""Hán OCR readers and their merge.

Each reader writes one JSON per page under <workdir>/ocr_alt/<reader>/han_<page>.json and skips pages that
are already there, so a stopped run continues where it was. Readers run in separate processes:

  cols   PP-OCRv6 column boxes; HunyuanOCR reads every column crop (the frame)    GPU (detector on CPU is fine)
  hpage  HunyuanOCR on the body region of the page, one text                      GPU
  qwen   Qwen3-VL on the whole page, one text, small notes in （）                 GPU (2 x T4)

merge_pages() votes them (vote_zh), post-processes (post_zh) and writes <workdir>/ocr/han_<page>.json.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path

READERS = ("cols", "hpage", "qwen")
DEFAULTS = {"readers": list(READERS), "hunyuan_model": "tencent/HunyuanOCR",
            "qwen_model": "Qwen/Qwen3-VL-8B-Instruct", "qwen_max_pixels": 2_000_000, "hunyuan_max_side": 2600}
CROP_PROMPT = "请提取图片中的文字内容。"
HUNYUAN_DOC_PROMPT = ("提取文档图片中正文的所有信息用markdown格式表示，其中页眉、页脚部分忽略，表格用html格式表达，"
                      "文档中公式用latex格式表示，按照阅读顺序组织进行解析。")
QWEN_PROMPT = ("這是一頁豎排的漢文古籍排印本，由右至左、由上至下閱讀。請逐字抄錄正文，保留原書的繁體字形與全部標點"
               "（。，、；：？！「」『』《》），不要改寫或簡化。正文中的雙行小字夾注用全形括號（）括起，放在原位置。"
               "校記號碼寫作〔一〕〔二〕。略去頁眉、頁碼和印章。只輸出抄錄的文字，每段一行。")
TBUNG_HAN_PROMPT = ("這是繁體漢文詩作的橫排掃描圖，按每一行由左至右、由上至下抄錄。保留繁體字，不要補標點、"
                    "不要合併或改寫行。大字標題、小字注釋和詩行各自另起一行。只輸出漢文，不要輸出越南文或解釋。")


def log(msg: str) -> None:
    print(msg, flush=True)


def settings(job: dict) -> dict:
    return {**DEFAULTS, **{k: v for k, v in (job or {}).items() if k in DEFAULTS}}


def page_image(workdir: Path, p: int) -> Path:
    return workdir / "pages" / f"han_{p:04d}.png"


def alt_file(workdir: Path, reader: str, p: int) -> Path:
    return workdir / "ocr_alt" / reader / f"han_{p:04d}.json"


def out_file(workdir: Path, p: int) -> Path:
    return workdir / "ocr" / f"han_{p:04d}.json"


def past_deadline() -> bool:
    """HVA_OCR_DEADLINE (epoch seconds): stop starting new pages after it (Kaggle session limit)."""
    d = os.environ.get("HVA_OCR_DEADLINE")
    return bool(d) and time.time() > float(d)


def _save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, path)


def _load(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def detect(image_path: str, tier: str = "medium") -> list[tuple[float, float, float, float]]:
    """PP-OCRv6 text boxes (x0, y0, x1, y1). CPU: Kaggle's Python has no CUDA build of Paddle."""
    from paddleocr import TextDetection  # noqa: PLC0415

    if "det" not in _CACHE:
        _CACHE["det"] = TextDetection(model_name=f"PP-OCRv6_{tier}_det", device="cpu", enable_mkldnn=False)
    res = _CACHE["det"].predict(image_path)[0]
    j = res.json["res"] if hasattr(res, "json") else res
    return [(min(float(pt[0]) for pt in poly), min(float(pt[1]) for pt in poly),
             max(float(pt[0]) for pt in poly), max(float(pt[1]) for pt in poly)) for poly in j["dt_polys"]]


_CACHE: dict = {}


def _hunyuan(cfg: dict):
    import torch  # noqa: PLC0415
    from transformers import AutoProcessor, HunYuanVLForConditionalGeneration  # noqa: PLC0415

    proc = AutoProcessor.from_pretrained(cfg["hunyuan_model"], use_fast=False)
    model = HunYuanVLForConditionalGeneration.from_pretrained(cfg["hunyuan_model"], torch_dtype=torch.float16,
                                                              device_map="cuda").eval()
    return proc, model


def _chat(proc, model, img, prompt: str, max_new: int, **gen) -> str:
    import torch  # noqa: PLC0415

    msgs = [{"role": "user", "content": [{"type": "image", "image": img}, {"type": "text", "text": prompt}]}]
    inp = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True,
                                   return_tensors="pt").to(model.device)
    with torch.no_grad():
        g = model.generate(**inp, max_new_tokens=max_new, do_sample=False, **gen)
    return proc.batch_decode(g[:, inp["input_ids"].shape[1]:], skip_special_tokens=True)[0].strip()


def _chat_conf(proc, model, img, prompt: str, max_new: int, **gen) -> tuple[str, float]:
    """Like _chat, with the mean top probability of the generated tokens (layout uses it to drop seal noise)."""
    import torch  # noqa: PLC0415

    msgs = [{"role": "user", "content": [{"type": "image", "image": img}, {"type": "text", "text": prompt}]}]
    inp = proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True, return_dict=True,
                                   return_tensors="pt").to(model.device)
    with torch.no_grad():
        g = model.generate(**inp, max_new_tokens=max_new, do_sample=False, output_scores=True,
                           return_dict_in_generate=True, **gen)
    text = proc.batch_decode(g.sequences[:, inp["input_ids"].shape[1]:], skip_special_tokens=True)[0].strip()
    probs = [float(torch.softmax(s[0].float(), -1).max()) for s in g.scores] or [0.0]
    return text, sum(probs) / len(probs)


TBUNG_ROW_PROMPT = "這是一行橫排的漢字，從左到右讀。只輸出這一行的漢字，不要加標點，不要解釋。"
TBUNG_ROW_RETRY_PROMPT = "圖中只有一行漢字，按從左到右的順序逐字抄錄，不要換行，不要解釋。"


def row_texts(workdir: Path, p: int, read_line, retry_line=None) -> dict:
    """Read a horizontal poem region one row at a time: read_line(crop) -> text for each row crop.

    A poem row that fails the drift check (multi-line, or not the poem's row length: the model read another order)
    is read again with retry_line, in the same run. Returns {"layout": "rows", "header": n, "rows": [...],
    "retried": [...], "left_bad": [...]} when the split looks like a poem, else {"layout": "refused", ...}."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    from .rows import split_poem  # noqa: PLC0415

    img = Image.open(page_image(workdir, p)).convert("RGB")
    split, why = split_poem(np.asarray(img.convert("L")))
    if split is None:
        return {"layout": "refused", "reason": why}
    header, poem = split
    crops = [img.crop((0, max(0, y0 - 8), img.width, min(img.height, y1 + 8))) for y0, y1 in header + poem]
    out = [read_line(c).strip() for c in crops]
    retried, left_bad = [], []
    if retry_line is not None:
        from collections import Counter  # noqa: PLC0415

        body = [len(t) for t in out[len(header):] if t and "\n" not in t]
        expected = Counter(body).most_common(1)[0][0] if body else None
        for i in range(len(header), len(out)):
            if _drift(out[i], expected) is None:
                continue
            retried.append(i)
            out[i] = retry_line(crops[i]).strip()
            if _drift(out[i], expected) is not None:
                left_bad.append(i)
    return {"layout": "rows", "header": len(header), "rows": out, "retried": retried, "left_bad": left_bad}


def _fit(img, max_side: int | None = None, max_pixels: int | None = None):
    from PIL import Image  # noqa: PLC0415

    w, h = img.size
    s = 1.0
    if max_side:
        s = min(s, max_side / max(w, h))
    if max_pixels:
        s = min(s, (max_pixels / (w * h)) ** 0.5)
    return img if s >= 1 else img.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)


def _each_page(reader: str, workdir: Path, pages: list[int], read_one) -> None:
    """read_one(page) -> dict to save, or None. One bad page does not stop the others."""
    for p in pages:
        if alt_file(workdir, reader, p).exists():
            continue
        if past_deadline():
            log(f"han reader {reader}: time budget used up before page {p}; run again to continue")
            break
        t0 = time.time()
        try:
            data = read_one(p)
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            log(f"han reader {reader} page {p}: FAILED ({type(exc).__name__}: {exc})")
            continue
        if not data:
            log(f"han reader {reader} page {p}: empty")
            continue
        secs = round(time.time() - t0, 1)
        _save(alt_file(workdir, reader, p), {"reader": reader, "page": p, **data, "secs": secs})
        log(f"han reader {reader} page {p}: {secs:.0f}s")


def read_cols(workdir: Path, pages: list[int], cfg: dict, pad: int = 12) -> None:
    from PIL import Image  # noqa: PLC0415

    from .layout_zh import extend_columns  # noqa: PLC0415

    proc, model = _hunyuan(cfg)

    def one(p: int) -> dict:
        if (workdir / "tbung_regions.json").exists():      # region crops: one row at a time
            return row_texts(workdir, p, lambda c: _chat(proc, model, c, CROP_PROMPT, 200, repetition_penalty=1.08))
        path = page_image(workdir, p)
        img = Image.open(path).convert("RGB")
        lines = []
        for x0, y0, x1, y1 in extend_columns(detect(str(path)), img.height):
            crop = img.crop((max(0, x0 - pad), max(0, y0 - pad), min(img.width, x1 + pad), min(img.height, y1 + pad)))
            text, conf = _chat_conf(proc, model, crop, CROP_PROMPT, 200, repetition_penalty=1.08)
            if text:
                lines.append({"x0": x0, "y0": y0, "x1": x1, "y1": y1, "text": text, "conf": round(conf, 4)})
        return {"size": [img.width, img.height], "lines": lines}

    _each_page("cols", workdir, pages, one)


def frame_lines(a: dict, horizontal_rows: bool = False) -> list[dict]:
    """Reader `cols` page → lines in reading order with layout kinds and paragraph starts."""
    from .base import OcrLine  # noqa: PLC0415
    from .layout_zh import han_layout  # noqa: PLC0415

    w, h = a["size"]
    ols = [OcrLine(ln["x0"], ln["y0"], ln["x1"], ln["y1"], ln["text"], float(ln.get("conf", 1.0)), engine="cols")
           for ln in a["lines"] if ln["text"].strip()]
    return [o.to_dict() for o in han_layout(ols, w, h, horizontal_rows=horizontal_rows) if o.text]


def ink_rows(image_path, n_rows: int) -> list[tuple[int, int, int, int]] | None:
    """Real text-row boxes of a horizontal Han crop, from the ink projection; None unless exactly n_rows are found."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    try:
        g = np.asarray(Image.open(image_path).convert("L"))
    except (OSError, ValueError):
        return None
    h, w = g.shape
    ink = g < 140
    rows = np.flatnonzero(ink.sum(axis=1) >= max(2, 0.004 * w))
    if not len(rows):
        return None
    bands, start, prev = [], rows[0], rows[0]
    for y in rows[1:]:
        if y - prev > 4:
            bands.append([start, prev + 1])
            start = y
        prev = y
    bands.append([start, prev + 1])
    tall = np.median([b1 - b0 for b0, b1 in bands])
    bands = [b for b in bands if b[1] - b[0] >= 0.25 * tall]   # drop specks
    while len(bands) > n_rows:    # glue the closest pair (a character split in two by a thin gap)
        gaps = [bands[i + 1][0] - bands[i][1] for i in range(len(bands) - 1)]
        i = int(np.argmin(gaps))
        bands[i:i + 2] = [[bands[i][0], bands[i + 1][1]]]
    if len(bands) != n_rows:
        return None
    out = []
    for y0, y1 in bands:
        cols = np.flatnonzero(ink[y0:y1].any(axis=0))
        out.append((int(max(0, cols[0] - 6)), int(max(0, y0 - 4)), int(min(w, cols[-1] + 7)), int(min(h, y1 + 4))))
    return out


def region_qwen_lines(text: str, size: list[int], image_path=None) -> list[dict]:
    """Qwen is the reliable row reader for horizontal Han region crops.

    The crop image is already just the text region, so every row's box is the whole region (the review UI shows the
    region image). Row heights from the ink projection only decide the kinds, when it finds one band per Qwen row: the first row is the title (later pages of an item are demoted at export), short rows
    are annotations, the rest poem rows.
    """
    from .base import OcrLine  # noqa: PLC0415

    rows = [row.strip() for row in (text or "").splitlines() if row.strip()]
    if not rows:
        return []
    w, h = size
    boxes = ink_rows(image_path, len(rows)) if image_path else None
    if boxes:
        heights = sorted(b[3] - b[1] for b in boxes)
        typical = heights[len(heights) // 2]
        out = []
        for i, (row, (x0, y0, x1, y1)) in enumerate(zip(rows, boxes)):
            bh = y1 - y0
            kind = "title_zh" if i == 0 else "ann_zh" if bh < 0.78 * typical else "poem_zh"
            out.append(OcrLine(0, 0, w, h, row, 1.0, engine="qwen", kind=kind).to_dict())   # box = whole region
        return out
    out = []
    for i, row in enumerate(rows):
        kind = "title_zh" if i == 0 else "ann_zh" if i == 1 else "poem_zh"
        out.append(OcrLine(0, 0, w, h, row, 1.0, engine="qwen", kind=kind).to_dict())
    return out


def body_box(lines: list[dict], size: list[int], pad: int = 30) -> list[int] | None:
    body = [ln for ln in lines if ln["kind"] in ("body", "heading")]
    if not body:
        return None
    return [int(max(0, min(ln["x0"] for ln in body) - pad)), int(max(0, min(ln["y0"] for ln in body) - pad)),
            int(min(size[0], max(ln["x1"] for ln in body) + pad)), int(min(size[1], max(ln["y1"] for ln in body) + pad))]


def read_hpage(workdir: Path, pages: list[int], cfg: dict) -> None:
    from PIL import Image  # noqa: PLC0415

    proc, model = _hunyuan(cfg)

    def one(p: int) -> dict | None:
        if (workdir / "tbung_regions.json").exists():      # region crops: one row at a time, no cols frame needed
            return row_texts(workdir, p, lambda c: _chat(proc, model, c, HUNYUAN_DOC_PROMPT, 120,
                                                         repetition_penalty=1.08))
        a = _load(alt_file(workdir, "cols", p))
        if not a:
            raise RuntimeError("no column reading for this page yet")
        box = body_box(frame_lines(a), a["size"])
        if box is None:
            return None
        img = _fit(Image.open(page_image(workdir, p)).convert("RGB").crop(box), max_side=cfg["hunyuan_max_side"])
        prompt = TBUNG_HAN_PROMPT if (workdir / "tbung_regions.json").exists() else HUNYUAN_DOC_PROMPT
        text = _chat(proc, model, img, prompt, 2048, repetition_penalty=1.08)
        return {"text": text} if text else None

    _each_page("hpage", workdir, pages, one)


def read_qwen(workdir: Path, pages: list[int], cfg: dict) -> None:
    import torch  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415
    from transformers import AutoModelForImageTextToText, AutoProcessor  # noqa: PLC0415

    proc = AutoProcessor.from_pretrained(cfg["qwen_model"])
    model = AutoModelForImageTextToText.from_pretrained(cfg["qwen_model"], torch_dtype=torch.float16,
                                                        device_map="auto").eval()

    def one(p: int) -> dict | None:
        if (workdir / "tbung_regions.json").exists():
            d = row_texts(workdir, p, lambda c: _chat(proc, model, c, TBUNG_ROW_PROMPT, 60),
                          retry_line=lambda c: _chat(proc, model, c, TBUNG_ROW_RETRY_PROMPT, 40))
            if d["layout"] == "rows":
                return d
            # a page that is not a poem layout is read whole, and flagged when it is merged
            return {**d, "text": _chat(proc, model, Image.open(page_image(workdir, p)).convert("RGB"),
                                       TBUNG_HAN_PROMPT, 2048)}
        img = _fit(Image.open(page_image(workdir, p)).convert("RGB"), max_pixels=cfg["qwen_max_pixels"])
        prompt = QWEN_PROMPT
        text = _chat(proc, model, img, prompt, 2048)
        return {"text": text} if text else None

    _each_page("qwen", workdir, pages, one)


def _earlier_qwen_text(workdir: Path, p: int) -> str | None:
    """Qwen's rows of a page read by an earlier run: its merged result (work/ocr) had one line per Qwen row."""
    data = _load(out_file(workdir, p))
    if not data or data.get("engine") != "han_ensemble":
        return None
    rows = [ln["text"] for ln in data.get("lines", []) if ln.get("text", "").strip()]
    return "\n".join(rows) or None


def _text_rows(alt: dict | None) -> list[str] | None:
    """The row texts of a page read by row (None when the page was refused or not read)."""
    if not alt or alt.get("layout") != "rows":
        return None
    return [r.strip() for r in alt.get("rows", [])]


def _drift(text: str, expected: int | None) -> str | None:
    """Why a row reading is not one poem row of about `expected` characters, or None when it is one."""
    if "\n" in text or not text:
        return "multi-line"
    if expected and abs(len(text) - expected) > 1:
        return f"length {len(text)}"
    return None


def merge_rows_page(workdir: Path, p: int, chars: bool = True) -> tuple[list[dict], dict]:
    """Merge one poem region read row by row by qwen, hpage and cols.

    Each row is taken from the first reader whose row passes the drift gate, then the other readers vote its
    characters. A reader whose row is multi-line or the wrong length has read the block in another order (down the
    columns, or across a block), so that row is not used from it; the rejection is written on the line."""
    from collections import Counter  # noqa: PLC0415

    from .base import OcrLine  # noqa: PLC0415
    from .vote_zh import merge_page  # noqa: PLC0415

    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415

    readers = {r: _text_rows(_load(alt_file(workdir, r, p))) for r in ("qwen", "hpage", "cols")}
    layout = next((r for r in ("qwen", "hpage", "cols") if readers[r] is not None), None)
    size = [0, 0]
    with Image.open(page_image(workdir, p)) as im:
        size = list(im.size)
    if layout is None:      # no reader found a poem layout: keep the whole-block reading, flagged
        whole = (_load(alt_file(workdir, "qwen", p)) or {}).get("text") or ""
        lines = region_qwen_lines(whole, size, None)
        for ln in lines:
            ln["flags"] = ["layout_refused"]
            ln["engine"] = "qwen"
        return lines, {"readers": ["qwen"], "chars": 0, "marks_changed": 0, "marks_disputed": 0, "markers": 0,
                       "char_voted": 0, "char_inserted": 0, "char_disagree": 0, "char_extra": 0, "notes": 0,
                       "row_drift": 0}
    n = len(readers[layout])
    header = int((_load(alt_file(workdir, layout, p)) or {}).get("header", 0))
    poem_len = Counter(len(t) for name in readers if readers[name] for t in readers[name][header:]
                       ).most_common(1)[0][0] if n > header else 0
    totals = Counter()
    lines_out, drift_rows = [], 0
    for i in range(n):
        ok, rejected = {}, []
        for name in ("qwen", "hpage", "cols"):
            rows = readers[name]
            if rows is None or i >= len(rows):
                continue
            text = rows[i]
            if i < header:          # title / annotation: only needs a line
                if text and "\n" not in text:
                    ok[name] = text
                continue
            why = _drift(text, poem_len)
            if why is None:
                ok[name] = text
            else:
                rejected.append(f"{name}:{why}")
        if not ok:
            continue
        drift_rows += bool(rejected)
        primary = next(r for r in ("qwen", "hpage", "cols") if r in ok)
        kind = "title_zh" if i == 0 else "ann_zh" if i < header else "poem_zh"
        line = OcrLine(0, 0, size[0], size[1], ok[primary], 1.0, engine=primary, kind=kind).to_dict()
        others = {r: t for r, t in ok.items() if r != primary}
        out, st = merge_page([line], others, chars=chars, punctuation=False)
        for ln in out:
            ln["engine"] = "rows:" + "+".join(sorted(ok))
            ln["flags"] = list(ln.get("flags") or []) + [f"row_drift:{x}" for x in rejected]
        lines_out += out
        for k, v in st.items():
            if isinstance(v, int):
                totals[k] += v
    stats = {"readers": ["rows"] + [r for r in ("qwen", "hpage", "cols") if readers[r] is not None],
             "chars": totals["chars"], "marks_changed": 0, "marks_disputed": 0, "markers": 0,
             "char_voted": totals["char_voted"], "char_inserted": totals["char_inserted"],
             "char_disagree": totals["char_disagree"], "char_extra": totals["char_extra"], "notes": 0,
             "row_drift": drift_rows}
    return lines_out, stats


def merge_pages(workdir: Path, pages: list[int], use: tuple[str, ...] = ("hpage", "qwen"), post: bool = True,
                save: bool = True, chars: bool = True, glossary: dict[str, str] | None = None) -> dict[int, list[dict]]:
    """Vote and post-process the pages in order (the marker count and paragraph ends run across pages)."""
    from .post_zh import post_page, strip_page_markers  # noqa: PLC0415
    from .vote_zh import merge_page  # noqa: PLC0415

    region_file = workdir / "tbung_regions.json"
    horizontal_rows = region_file.exists()
    done: dict[int, tuple[list[dict], dict]] = {}
    expected = 1
    for p in sorted(pages):
        if horizontal_rows:      # poem regions: row by row, the three readers checked against each other
            done[p] = merge_rows_page(workdir, p, chars=chars)
            continue
        a = _load(alt_file(workdir, "cols", p))
        if not a:
            continue
        lines = frame_lines(a, horizontal_rows=False)
        others = {r: (_load(alt_file(workdir, r, p)) or {}).get("text") for r in use}
        if post:      # markers first, in page order: their count must not depend on the other readers
            expected = strip_page_markers(lines, expected)
        lines, stats = merge_page(lines, others, chars=chars)
        done[p] = (lines, stats)
    order = sorted(done)
    for i, p in enumerate(order):
        lines, stats = done[p]
        if post:
            nxt = done[order[i + 1]][0] if i + 1 < len(order) and order[i + 1] == p + 1 else []
            first = next((ln for ln in nxt if ln["kind"] in ("body", "heading")), None)
            post_page(lines, next_starts_para=bool(first and (first["para"] or first["kind"] == "heading")), markers=False)
        if glossary:
            from .variants import apply_glossary  # noqa: PLC0415

            stats["char_glossary"] = apply_glossary(lines, glossary)
        tag = "han:" + "+".join(stats["readers"]) + ("+post" if post else "")
        for ln in lines:
            ln["engine"] = tag
        if save:
            _save(out_file(workdir, p), {"engine": "han_ensemble", "lines": lines, "stats": stats})
            log(f"ocr han page {p}: [{tag}] chars {stats['chars']}, marks changed {stats['marks_changed']}, "
                f"disputed {stats['marks_disputed']}, markers {stats['markers']}, notes {stats['notes']}; characters voted "
                f"{stats['char_voted']}, inserted {stats['char_inserted']}, disputed {stats['char_disagree']}, "
                f"only in A {stats['char_extra']}")
    return {p: lines for p, (lines, _) in done.items()}


def run_ensemble(workdir: Path, pages: list[int], job: dict, force: bool = False) -> None:
    """Run every configured reader that still has pages to do (one process per GPU), then merge."""
    import torch  # noqa: PLC0415

    cfg = settings(job)
    gpus = torch.cuda.device_count()
    if not gpus:
        raise SystemExit("the Hán readers need a GPU (run them on Kaggle and import the bundle)")
    for reader in [r for r in READERS if r in cfg["readers"]]:      # cols first: the others need its frame
        if force:
            for p in pages:
                alt_file(workdir, reader, p).unlink(missing_ok=True)
        todo = [p for p in pages if not alt_file(workdir, reader, p).exists()]
        if reader == "qwen" and (workdir / "tbung_regions.json").exists():     # reuse Qwen rows of an earlier run
            todo = [p for p in todo if _earlier_qwen_text(workdir, p) is None]
        if not todo or past_deadline():
            continue
        n = 1 if reader == "qwen" else min(gpus, len(todo))      # qwen needs both T4s for its weights
        log(f"han reader {reader}: {len(todo)} pages, {n} worker(s)")
        base = [sys.executable, "-m", "ocr_zh.readers", reader, "--workdir", str(workdir), "--settings", json.dumps(cfg)]
        if reader == "cols":      # downloads the detector weights once, before the workers start
            subprocess.run([*base, "--pages", ""], env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        procs = []
        for i in range(n):
            env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
            if n > 1:
                env["CUDA_VISIBLE_DEVICES"] = str(i)
            procs.append(subprocess.Popen([*base, "--pages", ",".join(map(str, todo[i::n]))], env=env))
        rc = max(abs(pr.wait()) for pr in procs)
        if rc != 0:
            log(f"han reader {reader}: stopped with exit code {rc}; pages done so far are kept")
        if reader == "cols":
            pages = [p for p in pages if alt_file(workdir, "cols", p).exists()]
    region_mode = (workdir / "tbung_regions.json").exists()
    merge_pages(workdir, pages, tuple(r for r in cfg["readers"] if r != "cols"), post=not region_mode)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Run one Hán OCR reader (used by run_ensemble).")
    ap.add_argument("reader", choices=READERS)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--pages", required=True, help="comma-separated 1-based page numbers")
    ap.add_argument("--settings", default="{}")
    a = ap.parse_args(argv)
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    workdir, pages, cfg = Path(a.workdir), [int(x) for x in a.pages.split(",") if x], settings(json.loads(a.settings))
    if a.reader == "cols" and not pages:
        from paddleocr import TextDetection  # noqa: PLC0415

        TextDetection(model_name="PP-OCRv6_medium_det", device="cpu", enable_mkldnn=False)
        return
    {"cols": read_cols, "hpage": read_hpage, "qwen": read_qwen}[a.reader](workdir, pages, cfg)


if __name__ == "__main__":
    main()
