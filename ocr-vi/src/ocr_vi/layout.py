"""Reading order and line roles of a Việt page (body / heading / footnote / header / page number),
and removal of inline footnote markers. Rules are relative to page size, so they work at any DPI."""

from __future__ import annotations

import difflib
import re
import unicodedata
from statistics import median

from .base import OcrLine

_PAGE_NO_VI = re.compile(r"^\d{1,4}$")
_VI_HEADING = re.compile(r"^(HỒI|CHƯƠNG|TIẾT|QUYỂN|PHẦN)\b", re.IGNORECASE)
_FOOTNOTE_START = re.compile(r"^\(?\d{1,3}[.)]\s")
def _is_tbung_label(text: str) -> bool:
    """Fuzzy-match the short label, which OCR commonly reads as “Phiên ám”."""
    plain = unicodedata.normalize("NFD", text.casefold())
    plain = "".join(c for c in plain if unicodedata.category(c) != "Mn").replace("đ", "d")
    folded = re.sub(r"[^a-z]", "", plain)
    return any(folded.startswith(word[:4]) and difflib.SequenceMatcher(None, folded, word).ratio() >= 0.78
               for word in ("phienam", "dichnghia", "dichtho"))


# ---------------- Việt: horizontal lines, footnotes at the bottom ----------------
# woodblock profile (work/<book>/book.json): a book of short lives under generation titles.
_WB_HEAD = re.compile(r"^(Thế hệ thứ|Thiền sư)\b", re.IGNORECASE)
_WB_YEAR = re.compile(r"\d{3,4}\)\s*$")           # "(? – 957)", "(1025–1096)"; a garbled "3?626)" too
_WB_SHORT = 0.6                                   # a title line is shorter than this share of the body width


def book_profile(workdir) -> dict:
    """work/<book>/book.json, e.g. {"profile": "woodblock"}. Absent: the default rules."""
    import json  # noqa: PLC0415
    from pathlib import Path  # noqa: PLC0415

    f = Path(workdir) / "book.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


def vi_layout(lines: list[OcrLine], page_w: int, page_h: int, region_mode: bool = False,
              woodblock: bool = False) -> list[OcrLine]:
    if not lines:
        return []
    lines = sorted(lines, key=lambda ln: (ln.y0 + ln.y1) / 2)
    heights = [ln.h for ln in lines if ln.w > 0.3 * page_w] or [ln.h for ln in lines]
    line_h = median(heights)
    left = min((ln.x0 for ln in lines if ln.w > 0.3 * page_w), default=0)
    right = max((ln.x1 for ln in lines if ln.w > 0.3 * page_w), default=page_w)

    # Footnote zone: from the first footnote-looking line in the lower part of the page
    # that is smaller than body text or preceded by a large gap.
    foot_y = None
    prev = None
    label_seen = False
    title_seen = False
    for ln in lines:
        lower = ln.y0 > 0.55 * page_h
        small = ln.h < 0.88 * line_h
        gap = prev is not None and ln.y0 - prev.y1 > (0.5 if woodblock else 1.2) * line_h      # footnotes are set as tight as body
        if lower and _FOOTNOTE_START.match(ln.text.strip()) and (small or gap):
            foot_y = ln.y0 - 2
            break
        prev = ln

    for ln in lines:
        text = ln.text.strip()
        center = (ln.x0 + ln.x1) / 2
        if _PAGE_NO_VI.match(text) and (ln.y0 > 0.85 * page_h or ln.y1 < 0.12 * page_h):
            ln.kind = "page_no"
        elif foot_y is not None and ln.y0 >= foot_y:
            ln.kind = "footnote"
        elif ln.y1 < 0.08 * page_h and ln.h < 0.9 * line_h:
            ln.kind = "header"
        elif region_mode and _is_tbung_label(text):
            ln.kind = "item_label"
            label_seen = True
        elif region_mode and text.startswith("(") and text.endswith(")"):
            ln.kind = "ann_vi"
        elif region_mode and label_seen and not title_seen:
            ln.kind = "title_vi"
            title_seen = True
        elif ((_VI_HEADING.match(text) and not (woodblock and ln.w >= _WB_SHORT * (right - left))) or
              (text.isupper() and len(text) > 3) or
              (woodblock and ln.w < _WB_SHORT * (right - left) and len(text) < 60
               and (_WB_HEAD.match(text) or _WB_YEAR.search(text)))) and \
                abs(center - (left + right) / 2) < 0.12 * page_w:
            ln.kind = "title_vi" if region_mode else "heading"
        elif region_mode and ln.h < 0.78 * line_h and (ln.y0 > 0.15 * page_h or len(text) < 80):
            ln.kind = "ann_vi"
        else:
            ln.kind = "body"
    if region_mode:      # a region image is read top to bottom; reviewers count lines the same way
        return sorted(lines, key=lambda ln: (ln.y0 + ln.y1) / 2)
    order = {"body": 0, "heading": 0, "title_vi": 0, "item_label": 0, "ann_vi": 0,
             "footnote": 1, "header": 2, "page_no": 2, "noise": 3}
    return sorted(lines, key=lambda ln: (order[ln.kind], (ln.y0 + ln.y1) / 2))


_SUPERSCRIPT = re.compile(r"\s*[¹²³⁴⁵⁶⁷⁸⁹⁰]+")


def strip_footnote_markers(lines: list[OcrLine]) -> None:
    """Remove inline footnote numbers from Việt body lines (Guideline §5: drop [1], (1)…).

    Only numbers that have a matching footnote on the same page are removed, so real
    numbers in the text survive.
    """
    notes = set()
    for ln in lines:
        if ln.kind == "footnote":
            m = _FOOTNOTE_START.match(ln.text.strip())
            if m:
                notes.add(re.sub(r"\D", "", m.group()))
    for ln in lines:
        if ln.kind not in ("body", "heading") or "reviewed" in ln.flags:   # reviewed text is final
            continue
        text = _SUPERSCRIPT.sub("", ln.text)
        # VietOCR reads superscript note numbers and curly quotes as '?':
        #   "Lam Giang ?"  "kim chích ? đi"  -> note marker (Vietnamese '?' never follows a space)
        #   "nói: ?Đây"                      -> opening quote
        #   "biết cả?."                       -> closing quote
        if notes:
            # "Lam Giang ? Đây": superscript + full stop read as ' ?' before a new sentence
            text = re.sub(r"(?<=[^\W\d_])\s+\?(?=\s+[A-ZÀ-ỸĐ\"“])", ".", text)
            text = re.sub(r"(?<=[^\W\d_])\s+\?(?=[\s.,;:)]|$)", "", text)
        text = re.sub(r"(?:(?<=\s)|^)\?(?=[^\W\d_])", "“", text)
        text = re.sub(r"(?<=[^\W\d_])\?(?=[.,;])", "”", text)
        text = re.sub(r"(?<=:)\s*\?\s*$", " “", text)    # 'hỏi: ?' at line end: quote opens on next line
        text = text.replace("??", "?”")
        text = re.sub(r"\s*[\[(](\d{1,3})[\])]", lambda m: "" if m.group(1) in notes else m.group(), text)
        for n in notes:
            # "Đại Đồng 1 tìm", "cái ăn 2 ." : a lone note number after a word
            text = re.sub(rf"(?<=[^\W\d_])(?<![Tt]hứ)\s+{n}(?=\s*(?:[.,;:!?\"”’)]|\s+[^\W\d_]|$))", "", text)
        ln.text = re.sub(r"\s+([.,;:!?])", r"\1", text) if text != ln.text else text
