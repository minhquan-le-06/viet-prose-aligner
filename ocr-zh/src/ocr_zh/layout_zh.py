"""Hán page layout: vertical columns read right to left, with line roles and paragraph starts.

Ported from the prototype's `han_layout`; rules are relative to the page size, so they hold at any DPI.
"""

from __future__ import annotations

import re
from statistics import median

from .base import OcrLine

_VLM_PREAMBLE = re.compile(r"^\s*(图片中的文本内容是|圖片中的文本內容是|图片中的文字内容是)[：:]\s*")
_PAGE_NO = re.compile(r"^[〇一二三四五六七八九十百千\d]+$")
_CHAPTER = re.compile(r"^第[〇一二三四五六七八九十百千]+[回卷章節节]")
# woodblock profile (work/<book>/book.json): generation headings 第三世, volume titles 卷上, 卷下
_WOODBLOCK_HEAD = re.compile(r"^第[〇一二三四五六七八九十百千]+世|卷[上中下]$")
# what the VLM says about a picture or an empty crop instead of reading it
_WOODBLOCK_JUNK = re.compile(r"^(图片中的(文本|文字)(内容)?是[：:]?|图片中没有(任何)?文字。?|图片[：:])\s*")
NOTE_W = 0.75         # a small-print note column is narrower than this share of a body column
# A column that starts this share of the page height below the body top opens a paragraph (the indent is two
# characters, about 0.034; box widths vary too much from page to page to measure it in column widths).
INDENT = 0.02
SNAP = 0.012          # a column top this close to the body top is stretched to it (less than one character)


def _overlap(a0: float, a1: float, b0: float, b1: float) -> float:
    return max(0.0, min(a1, b1) - max(a0, b0))


def extend_columns(boxes: list[tuple], page_h: int) -> list[tuple]:
    """The detector sometimes stops a column 2-3 characters early. Stretch a tall column down to the body's
    bottom edge when it ends within ~4 characters of it. The top is only stretched by less than one
    character: a larger gap there is a paragraph indent and must stay."""
    tall = [b for b in boxes if (b[3] - b[1]) > 0.3 * page_h and (b[3] - b[1]) > (b[2] - b[0])]
    if len(tall) < 3:
        return boxes
    tops = sorted(b[1] for b in tall)
    bottoms = sorted(b[3] for b in tall)
    top, bottom = tops[len(tops) // 10], bottoms[-1 - len(bottoms) // 10]
    out = []
    for x0, y0, x1, y1 in boxes:
        w = x1 - x0
        if (y1 - y0) > w and (y1 - y0) > 0.3 * page_h:
            if 0 < bottom - y1 < 4 * w:
                y1 = bottom
            if 0 < y0 - top < SNAP * page_h:
                y0 = top
        out.append((x0, y0, x1, y1))
    return out


def pair_notes(lines: list[OcrLine], col_w: float, page_h: int) -> list[OcrLine]:
    """Two-line small print inside a column: two narrow boxes side by side and level with each other become one
    `note_pair` line, right box first (reading order). The wrapping （） is added after the vote, which would
    drop it."""
    cand = sorted((ln for ln in lines if ln.kind == "body" and ln.vertical and ln.w < NOTE_W * col_w
                   and ln.h < 0.5 * page_h), key=lambda ln: -(ln.x0 + ln.x1))
    used: set[int] = set()
    out: list[OcrLine] = []
    for i, a in enumerate(cand):
        if id(a) in used:
            continue
        for b in cand[i + 1:]:
            if id(b) in used or b.x1 > a.x0 + 0.4 * col_w or a.x0 - b.x1 > 0.5 * col_w:
                continue
            if _overlap(a.y0, a.y1, b.y0, b.y1) < 0.6 * min(a.h, b.h):
                continue
            if max(a.x1, b.x1) - min(a.x0, b.x0) > 1.3 * col_w:
                continue
            used.update((id(a), id(b)))
            out.append(OcrLine(min(a.x0, b.x0), min(a.y0, b.y0), max(a.x1, b.x1), max(a.y1, b.y1), a.text + b.text,
                               min(a.conf, b.conf), vertical=True, engine=a.engine, kind="body", flags=["note_pair"]))
            break
    return [ln for ln in lines if id(ln) not in used] + out


def han_layout(lines: list[OcrLine], page_w: int, page_h: int, horizontal_rows: bool = False,
               woodblock: bool = False) -> list[OcrLine]:
    if not lines:
        return []
    for ln in lines:
        ln.text = _VLM_PREAMBLE.sub("", ln.text).strip()
        if woodblock:
            ln.text = _WOODBLOCK_JUNK.sub("", ln.text.replace(chr(0xFEFF), "").strip()).strip()
        ln.vertical = ln.h > ln.w
    if horizontal_rows:
        heights = sorted(ln.h for ln in lines if ln.text.strip())
        typical = heights[len(heights) // 2] if heights else 1
        ordered = sorted(lines, key=lambda ln: ((ln.y0 + ln.y1) / 2, ln.x0))
        for i, ln in enumerate(ordered):
            if i == 0 and ln.h >= 1.2 * typical:
                ln.kind = "title_zh"
            elif ln.h < 0.78 * typical:
                ln.kind = "ann_zh"
            else:
                ln.kind = "poem_zh"
        return ordered
    verticals = [ln for ln in lines if ln.vertical and ln.h > 0.04 * page_h]
    if not verticals:      # e.g. a horizontal preface: top to bottom, left to right
        return sorted(lines, key=lambda ln: (round(ln.y0 / (0.02 * page_h)), ln.x0))

    col_w = median(ln.w for ln in verticals)
    tall = [ln for ln in verticals if ln.h > 0.3 * page_h] or verticals
    body_x0, body_x1 = min(ln.x0 for ln in tall), max(ln.x1 for ln in tall)
    tops = sorted(ln.y0 for ln in tall)
    body_y0 = tops[len(tops) // 10]

    for ln in lines:
        text = ln.text
        is_head = bool(_CHAPTER.match(text) or (woodblock and _WOODBLOCK_HEAD.search(text)))
        if ln.vertical and is_head and ln.w > 0.7 * col_w and ln.x1 > body_x0 - 0.5 * col_w:
            ln.kind = "heading"      # full-size title, may stand right of the body columns
        elif not ln.vertical:
            ln.kind = "page_no" if _PAGE_NO.match(text) else "header"
        elif ln.x1 < body_x0 - 0.5 * col_w or ln.x0 > body_x1 + 0.5 * col_w:
            ln.kind = "page_no" if _PAGE_NO.match(text) else "header"      # margin: running title, page number
        elif ln.y1 < body_y0 - 0.5 * col_w:
            ln.kind = "header"
        elif re.search(r"[A-Za-z]{2,}", text) or (len(text) <= 2 and ln.conf < 0.7) or ln.w > 2.2 * col_w:
            ln.kind = "noise"        # seal fragments; a box over several columns would repeat their text
            ln.flags.append("low_conf")
        elif is_head:
            ln.kind = "heading"
        else:
            ln.kind = "body"
    if woodblock:
        lines = pair_notes(lines, col_w, page_h)

    bodies = [ln for ln in lines if ln.kind == "body"]
    for ln in bodies:                # a box mostly inside a bigger one was read twice
        for big in bodies:
            if big is not ln and big.h * big.w > ln.h * ln.w and \
                    _overlap(ln.x0, ln.x1, big.x0, big.x1) * _overlap(ln.y0, ln.y1, big.y0, big.y1) > 0.6 * ln.w * ln.h:
                ln.kind = "noise"
                ln.flags.append("duplicate")
                break

    body = [ln for ln in lines if ln.kind in ("body", "heading")]
    groups: list[list[OcrLine]] = []
    for ln in sorted(body, key=lambda b: -(b.x0 + b.x1) / 2):
        for g in groups:
            if _overlap(ln.x0, ln.x1, g[0].x0, g[0].x1) > 0.5 * min(ln.w, g[0].w):
                g.append(ln)
                break
        else:
            groups.append([ln])
    ordered: list[OcrLine] = []
    after_heading = False
    for g in sorted(groups, key=lambda g: -sum(b.x0 + b.x1 for b in g) / (2 * len(g))):
        g.sort(key=lambda b: b.y0)
        first = g[0]
        if first.kind == "body":
            first.para = after_heading or first.y0 > body_y0 + INDENT * page_h
        after_heading = first.kind == "heading"
        ordered.extend(g)
    rest = [ln for ln in lines if ln.kind not in ("body", "heading")]
    return ordered + sorted(rest, key=lambda b: -b.x0)
