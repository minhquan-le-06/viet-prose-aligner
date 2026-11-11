"""Việt page text from up to three readers, kept in the line boxes of reader A.

  A  VietOCR post-processed, one text per detected line (vi_post.combine_line)   -> the frame (boxes, order)
  B  HunyuanOCR on the body region, one text per page                              -> base words and punctuation
  C  Qwen3-VL on the whole page, one text per page                                 -> tie-break

Word rule: take B; where A and C agree against B take their word. Punctuation comes from B.
A line whose words B did not cover keeps the A text and gets the flag `ocr_fallback`.
A line with a word on which all readers differ (or only A and B exist and differ) gets `ocr_disagree`.
Measured in OCR_VIET_NOTES.md: WER 0.8 %, no sentence-boundary error on pp.7-11.
"""

from __future__ import annotations

import difflib
import re

from .post import KEEP_LEAD, KEEP_TAIL, QUOTES, curly, nfc, parts, recase, skel

_MARKERS = re.compile(r"\$\s*\^\s*\{?\s*\d{1,3}\s*\}?\s*\$|\^\{\d{1,3}\}|<sup>\s*\d{1,3}\s*</sup>|[¹²³⁴⁵⁶⁷⁸⁹⁰]+")
_MARKDOWN = re.compile(r"(?m)^\s{0,3}(#{1,6}|[-*>])\s+|\*\*|__|`")
DASHES = ("-", "–", "—")
FRAME_KINDS = ("body", "heading")
MAX_STRAY_RUN = 6        # longer runs of B words that match nothing in A are dropped (footnotes, repeats)
MIN_LINE_COVER = 0.6     # share of a line's A words that B must match, else the line keeps A


def clean_vlm(text: str) -> list[str]:
    """Tokens of a VLM transcription without footnote markers and markdown."""
    text = _MARKDOWN.sub("", _MARKERS.sub("", nfc(text or "")))
    out = []
    for tok in text.split():
        lead, core, trail = parts(tok)
        if not core:
            if tok in DASHES or any(c in QUOTES for c in tok):
                out.append(tok)
            elif out and any(c in KEEP_TAIL for c in tok):
                out[-1] += "".join(c for c in tok if c in KEEP_TAIL)
            continue
        lead = "".join(c for c in lead if c in KEEP_LEAD)
        trail = re.sub(r"\.{2,}|…", "...", "".join(c for c in trail if c in KEEP_TAIL))
        out.append(lead + core + trail)
    return out


def _word_map(frame: list[str], other: list[str]) -> dict[int, int]:
    """other word index -> frame word index, for words with the same skeleton in the same order."""
    sm = difflib.SequenceMatcher(None, [skel(parts(t)[1]) for t in other], [skel(parts(t)[1]) for t in frame],
                                 autojunk=False)
    m = {}
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            if parts(other[i + k])[1]:
                m[i + k] = j + k
    return m


def _glue_quotes(tokens: list[str]) -> list[str]:
    """A quote standing alone opens the next word after ':' or ',' and closes the word before otherwise."""
    out: list[str] = []
    k = 0
    while k < len(tokens):
        t = tokens[k]
        if not parts(t)[1] and any(c in QUOTES for c in t):
            opens = k + 1 < len(tokens) and (not out or out[-1][-1:] in (":", ","))
            if opens:
                out.append(t + tokens[k + 1])
                k += 2
                continue
            if out and k + 1 == len(tokens) and out[-1][-1:] in (":", ","):
                out.append("“")          # 'hỏi: "' at a line end: the quotation starts on the next line
                k += 1
                continue
            if out:
                out[-1] += t
                k += 1
                continue
        out.append(t)
        k += 1
    return out


def verse_lines(lines: list[dict]) -> set[int]:
    """Indices of body lines that look like verse: indented well past a paragraph start and short,
    next to another such line."""
    body = [i for i, ln in enumerate(lines) if ln.get("kind") == "body"]
    if len(body) < 4:
        return set()
    left = min(lines[i]["x0"] for i in body)
    right = max(lines[i]["x1"] for i in body)
    width = right - left
    cand = [i for i in body if lines[i]["x0"] > left + 0.11 * width and lines[i]["x1"] < right - 0.15 * width]
    pos = {i: n for n, i in enumerate(body)}
    cs = set(cand)
    return {i for i in cand
            if (pos[i] > 0 and body[pos[i] - 1] in cs) or (pos[i] + 1 < len(body) and body[pos[i] + 1] in cs)}


def merge_page(lines: list[dict], b_text: str | None, c_text: str | None) -> tuple[list[dict], dict]:
    """lines: reader-A lines in reading order, each {"text", "kind", "x0", "x1", ...}.
    Returns (lines with "text" and "flags" set, stats). Input dicts are not modified."""
    out = [dict(ln, flags=list(ln.get("flags", []))) for ln in lines]
    for i in verse_lines(out):
        out[i]["flags"].append("verse")
    stats = {"words": 0, "matched": 0, "disagree": 0, "from_a": 0, "unresolved": 0, "fallback_lines": 0,
             "dropped": 0, "readers": ["vietocr"]}
    frame: list[str] = []        # A tokens of the frame lines
    owner: list[int] = []        # line index of each frame token
    for i, ln in enumerate(out):
        if ln.get("kind", "body") in FRAME_KINDS:
            for t in nfc(ln["text"]).split():
                frame.append(t)
                owner.append(i)
    stats["words"] = sum(1 for t in frame if parts(t)[1])
    b = clean_vlm(b_text) if b_text else []
    if not b or not frame:
        return out, stats
    stats["readers"].append("hunyuan")
    c = clean_vlm(c_text) if c_text else []
    if c:
        stats["readers"].append("qwen")
    mb = _word_map(frame, b)
    c_at = {j: parts(c[i])[1] for i, j in _word_map(frame, c).items()} if c else {}

    # line of every B token: its partner's line, else the line of the matched word before it
    b_line: list[int | None] = [None] * len(b)
    run_start, last = 0, None
    for k in range(len(b) + 1):
        if k == len(b) or k in mb:
            run = [x for x in range(run_start, k)]
            stray_words = sum(1 for x in run if parts(b[x])[1])
            if stray_words > MAX_STRAY_RUN:
                stats["dropped"] += stray_words
            else:
                tgt = last if last is not None else (owner[mb[k]] if k < len(b) else None)
                for x in run:
                    b_line[x] = tgt
            if k < len(b):
                last = owner[mb[k]]
                b_line[k] = last
                run_start = k + 1

    a_words = [0] * len(out)
    a_hit = [0] * len(out)
    for j, t in enumerate(frame):
        if parts(t)[1]:
            a_words[owner[j]] += 1
    for k, j in mb.items():
        a_hit[owner[j]] += 1
    stats["matched"] = len(mb)

    per_line: list[list[str]] = [[] for _ in out]
    disputed = [False] * len(out)
    for k, tok in enumerate(b):
        li = b_line[k]
        if li is None:
            continue
        lead, core, trail = parts(tok)
        if k in mb:
            ca = parts(frame[mb[k]])[1]
            if ca.lower() != core.lower():
                stats["disagree"] += 1
                cc = c_at.get(mb[k])
                if cc and cc.lower() == ca.lower():
                    core = recase(ca.lower(), core)
                    stats["from_a"] += 1
                elif not (cc and cc.lower() == core.lower()):
                    disputed[li] = True
                    stats["unresolved"] += 1
        per_line[li].append(lead + core + trail)

    for i, ln in enumerate(out):
        if ln.get("kind", "body") not in FRAME_KINDS or not a_words[i]:
            continue
        if a_hit[i] / a_words[i] < MIN_LINE_COVER or not per_line[i]:
            ln["flags"].append("ocr_fallback")
            stats["fallback_lines"] += 1
            continue
        ln["text"] = " ".join(curly(_glue_quotes(per_line[i])))
        if disputed[i]:
            ln["flags"].append("ocr_disagree")
    return out, stats
