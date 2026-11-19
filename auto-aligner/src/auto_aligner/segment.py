"""Steps 2–3: group cleaned lines into sections and paragraphs, then cut paragraphs into small units.

Units are deliberately small (one sentence, or one clause ended by ； / ;). The aligner decides
what to merge. Paragraph and verse-block boundaries are hard unit boundaries.
Each unit keeps `src`: [[page, idx, start, end], ...] character ranges in the OCR lines.
"""
from __future__ import annotations

ZH_TERM = set("。！？；")
ZH_CLOSE = set("」』）)》〉”’")
VI_TERM = set(".?!;…")
VI_CLOSE = set("”\"’)»]")
VI_OPEN = set("“\"‘(«[-–—")
VI_ABBR = {"v.v", "tr", "Tp", "TS", "ThS", "St", "Ng"}

UNIT_ROLES = ("body", "verse")


def paragraphs(lines: list[dict]) -> list[dict]:
    """Consecutive body/verse lines of one section; a new paragraph on `para`, role or section change."""
    out: list[dict] = []
    cur = None
    prev_kept = None
    for ln in lines:
        if ln["role"] not in UNIT_ROLES:
            if ln["role"] != "drop":
                prev_kept = ln  # markers, titles, phiên âm, "Nghĩa là:" break paragraphs
            continue
        new = (cur is None or ln["para"] or ln["sec"] != cur["sec"] or ln["role"] != cur["kind"]
               or prev_kept is not cur["lines"][-1])
        if new:
            cur = {"sec": ln["sec"], "kind": ln["role"], "lines": []}
            out.append(cur)
        cur["lines"].append(ln)
        prev_kept = ln
    return out


def join(lines: list[dict], sep: str) -> tuple[str, list]:
    """Concatenate line texts; return the text and a per-character (page, idx, offset) map."""
    text, cmap = [], []
    for i, ln in enumerate(lines):
        if i and sep:
            text.append(sep)
            cmap.append(None)
        text.append(ln["text"])
        cmap.extend((ln["page"], ln["idx"], k) for k in range(len(ln["text"])))
    return "".join(text), cmap


def split_zh(text: str) -> list[tuple[int, int]]:
    spans, start, i, n = [], 0, 0, len(text)
    while i < n:
        if text[i] in ZH_TERM:
            j = i + 1
            while j < n and (text[j] in ZH_CLOSE or text[j] in ZH_TERM):
                j += 1
            spans.append((start, j))
            start = i = j
        else:
            i += 1
    if text[start:].strip():
        spans.append((start, n))
    return spans


def _vi_abbrev(text: str, dot: int) -> bool:
    k = dot
    while k > 0 and not text[k - 1].isspace():
        k -= 1
    word = text[k:dot]
    enum = word.isdigit() and len(word) <= 2  # "1. Sai đem ...": list numbering, not a sentence
    return enum or (len(word) == 1 and word.isupper()) or word in VI_ABBR


def split_vi(text: str) -> list[tuple[int, int]]:
    spans, start, i, n = [], 0, 0, len(text)
    while i < n:
        if text[i] in VI_TERM:
            j = i + 1
            while j < n and (text[j] in VI_TERM or text[j] in VI_CLOSE):
                j += 1
            k = j
            while k < n and text[k] == " ":
                k += 1
            starts_sentence = k < n and k > j and (text[k].isupper() or text[k].isdigit() or text[k] in VI_OPEN)
            if starts_sentence and not (text[i] == "." and _vi_abbrev(text, i)):
                spans.append((start, j))
                start = k
            i = j
        else:
            i += 1
    if text[start:].strip():
        spans.append((start, n))
    return spans


def _src(cmap: list, a: int, b: int) -> list[list[int]]:
    out: list[list[int]] = []
    for pos in range(a, b):
        c = cmap[pos]
        if c is None:
            continue
        page, idx, off = c
        if out and out[-1][0] == page and out[-1][1] == idx and out[-1][3] == off:
            out[-1][3] = off + 1
        else:
            out.append([page, idx, off, off + 1])
    return out


def units(lines: list[dict], side: str) -> list[dict]:
    sep, split = ("", split_zh) if side == "zh" else (" ", split_vi)
    out, counters, para_no = [], {}, {}
    for p in paragraphs(lines):
        sec = p["sec"]
        para_no[sec] = para_no.get(sec, -1) + 1
        text, cmap = join(p["lines"], sep)
        for a, b in split(text):
            while a < b and text[a].isspace():
                a += 1
            while b > a and text[b - 1].isspace():
                b -= 1
            if a == b:
                continue
            counters[sec] = counters.get(sec, 0) + 1
            out.append({"id": f"{side}{sec}-{counters[sec]:04d}", "side": side, "sec": sec,
                        "para": para_no[sec], "kind": "verse" if p["kind"] == "verse" else "prose",
                        "text": text[a:b], "src": _src(cmap, a, b)})
    return out
