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
import re
import subprocess
import sys
import time
import traceback
from difflib import SequenceMatcher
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
_NOT_HAN = re.compile("[^〇㐀-鿿豈-﫿\U00020000-\U0003ffff]")


def row_chars(text: str) -> str:
    """The Han characters of a row reading: a poem row has no marks, no markup and no line breaks."""
    from .vote_zh import clean_vlm  # noqa: PLC0415

    return _NOT_HAN.sub("", clean_vlm(text))


def _drift(text: str, expected: int | None, max_chars: int | None = None) -> str | None:
    """Why a row reading cannot be that row, or None. `expected` and `max_chars` are measured on the image."""
    if not text:
        return "empty"
    if expected and abs(len(text) - expected) > 1:
        return f"length {len(text)} of {expected}"
    if max_chars and len(text) > max_chars:
        return f"length {len(text)} over {max_chars}"
    return None


def read_backwards(text: str, left: str, share: float) -> bool | None:
    """Was the row read right to left? `left` is a reading of the left part of the row alone, which holds `share` of
    it: its characters must be the first ones of the row. None when they do not tell."""
    from collections import Counter  # noqa: PLC0415

    from .variants import fold_text  # noqa: PLC0415

    text, left = fold_text(text), fold_text(left)
    n = round(len(text) * share)
    if not left or not 0 < n < len(text):
        return None
    head, tail = text[:n], text[::-1][:n]
    got = Counter(left)
    in_head, in_tail = (sum((got & Counter(part)).values()) for part in (head, tail))
    return None if in_head == in_tail else in_tail > in_head


def row_texts(workdir: Path, p: int, read_line, retries=()) -> dict | None:
    """Read a horizontal poem region one row at a time: read_line(crop) -> text.

    A row whose length is not the one measured on the image is read again in the same run, by each function of
    `retries` in turn on a crop with a wider white margin; the reading nearest to the measured length is kept.
    The book prints rows left to right, but a model may read a row right to left (old signboards run that way). The
    left part of every row is read alone to find that out, and such a reading is turned round.
    Returns None when the region cannot be split into rows."""
    import numpy as np  # noqa: PLC0415
    from PIL import Image, ImageOps  # noqa: PLC0415

    from .rows import middle_gap, split_rows, verse_length  # noqa: PLC0415

    img = Image.open(page_image(workdir, p)).convert("RGB")
    gray = np.asarray(img.convert("L"))
    rows, why = split_rows(gray)
    if rows is None:
        log(f"han page {p}: not split into rows ({why})")
        return None
    length = verse_length(gray, rows)
    texts, retried, left_bad, turned, unsure = [], [], [], [], []

    def oriented(i: int, r, crop, text: str) -> str:
        if len(text) < 2 or text == text[::-1]:
            return text
        x = middle_gap(gray, r)
        part = crop.crop((max(0, r.x0 - 12), 0, x, crop.height))
        back = read_backwards(text, row_chars(read_line(part)), (x - r.x0) / (r.x1 - r.x0))
        if back is None:
            unsure.append(i)
        elif back:
            turned.append(i)
            return text[::-1]
        return text

    for i, r in enumerate(rows):
        above = rows[i - 1].y1 if i else 0
        below = rows[i + 1].y0 if i + 1 < len(rows) else img.height
        crop = img.crop((0, max(r.y0 - 8, above), img.width, min(r.y1 + 8, below)))
        expected = length if r.verse else None
        best = row_chars(read_line(crop))
        if best and (not expected or len(best) == expected) and len(best) <= r.max_chars:
            texts.append(oriented(i, r, crop, best))
            continue
        retried.append(i)
        for again in retries:
            got = row_chars(again(ImageOps.expand(crop, border=40, fill="white")))
            off = [abs(len(t) - expected) if expected else max(0, len(t) - r.max_chars) for t in (got, best)]
            if got and (not best or off[0] < off[1]):
                best = got
            if best and (not expected or len(best) == expected) and len(best) <= r.max_chars:
                break
        if _drift(best, expected, r.max_chars):
            left_bad.append(i)
        texts.append(oriented(i, r, crop, best))
    return {"layout": "rows", "size": list(img.size), "verse_length": length, "verse": [r.verse for r in rows],
            "max_chars": [r.max_chars for r in rows], "rows": texts, "retried": retried, "left_bad": left_bad,
            "turned": turned, "unsure": unsure}


def _region_page(workdir: Path, p: int, read_line, retries, read_block) -> dict | None:
    """Reading of one region crop: by row, or as one block (flagged when merged) when it has no separate rows."""
    from PIL import Image  # noqa: PLC0415

    got = row_texts(workdir, p, read_line, retries)
    if got is not None:
        return got
    img = Image.open(page_image(workdir, p)).convert("RGB")
    return {"layout": "block", "size": list(img.size), "text": read_block(img)}


def _read_before(workdir: Path, reader: str, p: int) -> bool:
    """A reading that can be kept. Region readings of older versions were whole blocks in a wrong order: read again."""
    if not (workdir / "tbung_regions.json").exists():
        return alt_file(workdir, reader, p).exists()
    return bool((_load(alt_file(workdir, reader, p)) or {}).get("layout"))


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
        if _read_before(workdir, reader, p):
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
            return _region_page(workdir, p, lambda c: _chat(proc, model, c, CROP_PROMPT, 120),
                                (lambda c: _chat(proc, model, c, CROP_PROMPT, 120, repetition_penalty=1.08),
                                 lambda c: _chat(proc, model, c, TBUNG_ROW_RETRY_PROMPT, 120)),
                                lambda b: _chat(proc, model, b, CROP_PROMPT, 1024, repetition_penalty=1.08))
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


def frame_lines(a: dict, horizontal_rows: bool = False, woodblock: bool = False) -> list[dict]:
    """Reader `cols` page → lines in reading order with layout kinds and paragraph starts."""
    from .base import OcrLine  # noqa: PLC0415
    from .layout_zh import han_layout  # noqa: PLC0415

    w, h = a["size"]
    ols = [OcrLine(ln["x0"], ln["y0"], ln["x1"], ln["y1"], ln["text"], float(ln.get("conf", 1.0)), engine="cols")
           for ln in a["lines"] if ln["text"].strip()]
    return [o.to_dict() for o in han_layout(ols, w, h, horizontal_rows=horizontal_rows, woodblock=woodblock) if o.text]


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
            return _region_page(workdir, p, lambda c: _chat(proc, model, c, HUNYUAN_DOC_PROMPT, 120),
                                (lambda c: _chat(proc, model, c, HUNYUAN_DOC_PROMPT, 120, repetition_penalty=1.08),
                                 lambda c: _chat(proc, model, c, TBUNG_ROW_PROMPT, 120)),
                                lambda b: _chat(proc, model, b, TBUNG_HAN_PROMPT, 1024, repetition_penalty=1.08))
        a = _load(alt_file(workdir, "cols", p))
        if not a:
            raise RuntimeError("no column reading for this page yet")
        box = body_box(frame_lines(a), a["size"])
        if box is None:
            return None
        img = _fit(Image.open(page_image(workdir, p)).convert("RGB").crop(box), max_side=cfg["hunyuan_max_side"])
        text = _chat(proc, model, img, HUNYUAN_DOC_PROMPT, 2048, repetition_penalty=1.08)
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
            return _region_page(workdir, p, lambda c: _chat(proc, model, c, TBUNG_ROW_PROMPT, 120),
                                (lambda c: _chat(proc, model, c, TBUNG_ROW_RETRY_PROMPT, 120),
                                 lambda c: _chat(proc, model, c, CROP_PROMPT, 120)),
                                lambda b: _chat(proc, model, b, TBUNG_HAN_PROMPT, 1024))
        img = _fit(Image.open(page_image(workdir, p)).convert("RGB"), max_pixels=cfg["qwen_max_pixels"])
        prompt = QWEN_PROMPT
        text = _chat(proc, model, img, prompt, 2048)
        return {"text": text} if text else None

    _each_page("qwen", workdir, pages, one)


def _alike(a: str, b: str) -> float:
    """Share of characters two readings have in common, in order (variant glyphs count as the same)."""
    from .variants import fold_text  # noqa: PLC0415

    return SequenceMatcher(None, fold_text(a), fold_text(b), autojunk=False).ratio() if a and b else 0.0


REGION_READERS = ("qwen", "hpage", "cols")
_NO_STATS = {"chars": 0, "marks_changed": 0, "marks_disputed": 0, "markers": 0, "char_voted": 0, "char_inserted": 0,
             "char_disagree": 0, "char_extra": 0, "notes": 0}


def merge_row(texts: dict[str, str], expected: int | None, max_chars: int | None) -> tuple[str | None, dict, list[str]]:
    """(primary reader, usable readings, flags) of one row read by several readers.

    Gate 1, the image: a reading whose length is not the measured one is out. Gate 2, the direction: a Hunyuan reading
    (hpage, cols) that matches Qwen only when turned round is turned to Qwen's side. They are one model and make the
    same mistake, so their two votes never decide the direction; it was checked on the image when the row was read.
    Gate 3: a Hunyuan reading that matches nobody while the two others match is out. A row nobody read well keeps its
    best reading, flagged."""
    flags, ok = [], {}
    for name, text in texts.items():
        why = _drift(text, expected, max_chars)
        if why is None:
            ok[name] = text
        else:
            flags.append(f"row_drift:{name}:{why}")
    if not ok:
        left = {n: t for n, t in texts.items() if t}
        if not left:
            return None, {}, [*flags, "row_unread"]
        name = min(left, key=lambda n: abs(len(left[n]) - (expected or max_chars or len(left[n]))))
        return name, {name: left[name]}, [*flags, "row_all_drift"]
    if "qwen" in ok:
        for name in [n for n in ok if n != "qwen"]:
            if _alike(ok[name][::-1], ok["qwen"]) >= 0.6 and _alike(ok[name], ok["qwen"]) < 0.5:
                ok[name] = ok[name][::-1]
                flags.append(f"row_direction:{name}")
        for name in [n for n in ok if n != "qwen"]:
            rest = [n for n in ok if n not in ("qwen", name)]
            if rest and _alike(ok["qwen"], ok[rest[0]]) >= 0.6 and \
                    max(_alike(ok[name], ok["qwen"]), _alike(ok[name], ok[rest[0]])) < 0.4:
                flags.append(f"row_drift:{name}:unlike the others")
                del ok[name]
                break
    primary = max(ok, key=lambda n: (len(ok[n]) == expected if expected else 0,
                                     round(sum(_alike(ok[n], t) for m, t in ok.items() if m != n), 3)))
    if len(ok) == 1:
        flags.append("row_single")
    elif min(_alike(ok["qwen"], t) for n, t in ok.items() if n != "qwen") < 0.5 if "qwen" in ok else False:
        flags.append("row_disagree")
    elif max(_alike(ok[primary], t) for n, t in ok.items() if n != primary) < 0.5:
        flags.append("row_disagree")
    return primary, ok, flags


def majority_glyphs(ok: dict[str, str], primary: str) -> str:
    """The primary reading with each glyph variant (開/开, 爲/為) settled: the book is printed in traditional glyphs, so
    a simplified one loses to any reader's traditional one (Hunyuan slips into simplified in both its readings);
    between the others the majority wins."""
    from collections import Counter  # noqa: PLC0415

    from .variants import fold, is_simplified  # noqa: PLC0415

    text = ok[primary]
    others = [t for n, t in ok.items() if n != primary and len(t) == len(text)]
    out = []
    for a, *rest in zip(text, *others):
        same = [a, *(c for c in rest if fold(c) == fold(a))]
        pool = Counter([c for c in same if not is_simplified(c)] or same)
        out.append(max(pool, key=lambda c: (pool[c], c == a)))
    return "".join(out)


def merge_rows_page(workdir: Path, p: int, chars: bool = True,
                    use: tuple[str, ...] = REGION_READERS) -> tuple[list[dict], dict]:
    """Merge one poem region read row by row by the three readers. Every row of the image gives one line."""
    from collections import Counter  # noqa: PLC0415

    from .base import OcrLine  # noqa: PLC0415
    from .vote_zh import merge_page  # noqa: PLC0415

    alts = {r: a for r in use if (a := _load(alt_file(workdir, r, p))) and a.get("layout") == "rows"}
    if alts:      # every reader has the same split; a file of another split (another page image) is left out
        most = Counter(len(a["rows"]) for a in alts.values()).most_common(1)[0][0]
        alts = {r: a for r, a in alts.items() if len(a["rows"]) == most}
    if not alts:
        return _merge_block(workdir, p, chars, use)
    ref = next(iter(alts.values()))
    size, length = ref["size"], ref["verse_length"]
    totals, lines_out, drift_rows = Counter(), [], 0
    for i in range(len(ref["rows"])):
        verse = bool(ref["verse"][i])
        expected = length if verse else None
        texts = {r: a["rows"][i] for r, a in alts.items()}
        if verse and not expected:      # no clear grid: the length two readers agree on, for this row
            votes = Counter(len(t) for t in texts.values() if t).most_common(1)
            expected = votes[0][0] if votes and votes[0][1] >= 2 else None
        primary, ok, flags = merge_row(texts, expected, ref["max_chars"][i])
        kind = "poem_zh" if verse else "title_zh" if i == 0 else "ann_zh"
        if primary is None:
            line = OcrLine(0, 0, size[0], size[1], "□" * (expected or 1), 0.0, engine="rows", kind=kind).to_dict()
            line["flags"], line["edits"] = flags, []
            lines_out.append(line)
            drift_rows += 1
            continue
        if i == 0 and length and len(ok) > 1 and all(len(t) != length for t in ok.values()):
            kind, expected = "title_zh", None      # a title as wide as the verse rows
        ok[primary] = majority_glyphs(ok, primary)
        line = OcrLine(0, 0, size[0], size[1], ok[primary], 1.0, engine=primary, kind=kind).to_dict()
        out, st = merge_page([line], {r: t for r, t in ok.items() if r != primary}, chars=chars, punctuation=False)
        for ln in out:
            if expected and len(ln["text"]) != expected:
                flags.append(f"row_length:{len(ln['text'])} of {expected}")
            ln["flags"] = [f for f in ln.get("flags") or [] if f.startswith("char_")] + flags
        drift_rows += any(f.startswith(("row_drift", "row_direction", "row_all_drift")) for f in flags)
        lines_out += out
        totals.update({k: v for k, v in st.items() if isinstance(v, int)})
    return lines_out, {**_NO_STATS, **{k: totals[k] for k in _NO_STATS}, "readers": ["rows", *alts],
                       "row_drift": drift_rows}


def _merge_block(workdir: Path, p: int, chars: bool, use: tuple[str, ...]) -> tuple[list[dict], dict]:
    """A region without separate rows: the block reading that agrees most with the others, checked against them."""
    from .vote_zh import merge_page  # noqa: PLC0415

    texts = {r: a["text"] for r in use if (a := _load(alt_file(workdir, r, p))) and a.get("text")}
    if not texts:
        return [], {**_NO_STATS, "readers": ["none"], "row_drift": 0}
    primary = max(texts, key=lambda n: sum(_alike(texts[n], t) for m, t in texts.items() if m != n))
    size = (_load(alt_file(workdir, primary, p)) or {}).get("size") or [0, 0]
    lines, stats = merge_page(region_qwen_lines(texts[primary], size),
                              {r: t for r, t in texts.items() if r != primary}, chars=chars, punctuation=False)
    for ln in lines:
        ln["flags"] = [f for f in ln.get("flags") or [] if f.startswith("char_")] + ["layout_block"]
    return lines, {**stats, "readers": ["block", *texts], "row_drift": 0}


def book_profile(workdir: Path) -> dict:
    """work/<book>/book.json, e.g. {"profile": "woodblock"}: a printed-without-punctuation book; with
    "marks": "ring" it prints 。 and no other mark. Absent: defaults."""
    f = workdir / "book.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def merge_pages(workdir: Path, pages: list[int], use: tuple[str, ...] = ("hpage", "qwen"), post: bool = True,
                save: bool = True, chars: bool = True, glossary: dict[str, str] | None = None) -> dict[int, list[dict]]:
    """Vote and post-process the pages in order (the marker count and paragraph ends run across pages)."""
    from .post_zh import post_page, strip_page_markers  # noqa: PLC0415
    from .vote_zh import drop_junk, flag_sparse, merge_page  # noqa: PLC0415

    horizontal_rows = (workdir / "tbung_regions.json").exists()
    profile = book_profile(workdir)
    woodblock, rings = profile.get("profile") == "woodblock", profile.get("marks") == "ring"
    dotted = set(profile.get("ring_pages", []))      # only these pages print marks (a preface); the layout stays
    done: dict[int, tuple[list[dict], dict]] = {}
    expected = 1
    for p in sorted(pages):
        if horizontal_rows:      # poem regions: row by row, the three readers checked against each other
            done[p] = merge_rows_page(workdir, p, chars=chars and bool(use))      # raw (use=()): same lines, no vote
            continue
        a = _load(alt_file(workdir, "cols", p))
        if not a:
            continue
        lines = frame_lines(a, horizontal_rows=False, woodblock=woodblock and not rings)   # ornaments look like notes
        others = {r: (_load(alt_file(workdir, r, p)) or {}).get("text") for r in use}
        if rings and use:
            drop_junk(lines, others)
        if post and not rings:      # markers first, in page order: their count must not depend on the other readers
            expected = strip_page_markers(lines, expected)
        lines, stats = merge_page(lines, others, chars=chars, punctuation=not woodblock,
                                  rings=(rings or p in dotted) and bool(use))
        for ln in lines:      # small-print note of two columns: the vote would have dropped the brackets
            if "note_pair" in ln["flags"] and not ln["text"].startswith("（"):
                ln["text"] = "（" + ln["text"] + "）"
        done[p] = (lines, stats)
    if rings and use:
        flag_sparse([lines for lines, _ in done.values()])
    elif dotted and use:
        flag_sparse([done[p][0] for p in sorted(dotted & done.keys())])
    order = sorted(done)
    for i, p in enumerate(order):
        lines, stats = done[p]
        if post:
            nxt = done[order[i + 1]][0] if i + 1 < len(order) and order[i + 1] == p + 1 else []
            first = next((ln for ln in nxt if ln["kind"] in ("body", "heading")), None)
            post_page(lines, next_starts_para=bool(first and (first["para"] or first["kind"] == "heading")), markers=False,
                      stops=not woodblock)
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
    region_mode = (workdir / "tbung_regions.json").exists()
    gpus = torch.cuda.device_count()
    if not gpus:
        raise SystemExit("the Hán readers need a GPU (run them on Kaggle and import the bundle)")
    for reader in [r for r in READERS if r in cfg["readers"]]:      # cols first: the others need its frame
        if force:
            for p in pages:
                alt_file(workdir, reader, p).unlink(missing_ok=True)
        todo = [p for p in pages if not _read_before(workdir, reader, p)]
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
        if reader == "cols" and not region_mode:      # the other readers of a book page need its frame
            pages = [p for p in pages if alt_file(workdir, "cols", p).exists()]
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
