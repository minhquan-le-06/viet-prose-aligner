"""Hán post-processing: punctuation, footnote markers and paragraph ends. Characters are left alone.

Works on the lines of one page in reading order (columns right to left). Each line is a dict with
`text`, `kind` (body | heading | note | header | page_no), `flags` and `para` (True when the column starts a
paragraph, i.e. it is indented).
"""

from __future__ import annotations

import re

STOPS = "。！？"
PUNCT = "。，、；：？！"
OPEN, CLOSE = "「『《（〈", "」』》）〉"
ENDERS = STOPS + "：；…" + CLOSE          # a paragraph may end with any of these
MARKS = PUNCT + OPEN + CLOSE

_NORMAL = str.maketrans({
    "﹁": "「", "﹂": "」", "﹃": "『", "﹄": "』", "︽": "《", "︾": "》", "︵": "（", "︶": "）", "︿": "〈", "﹀": "〉",
    "︰": "：", "︒": "。", "︑": "、", "︐": "，", "｡": "。", "､": "、", "｢": "「", "｣": "」",
    ",": "，", ".": "。", ";": "；", ":": "：", "?": "？", "!": "！", "(": "（", ")": "）",
})
_NUM = "一二三四五六七八九十"
_VALUE = {c: i + 1 for i, c in enumerate(_NUM)}
_BRACKETED = re.compile(r"[〔\[［（【]\s*(?:[" + _NUM + r"〇]{1,3}|\d{1,3})\s*[〕\]］）】]")
# a marker the OCR read as body text: a numeral (plus an optional piece of the bracket) right before a mark
_BARE = re.compile(r"(?<=[㐀-鿿])([" + _NUM + r"]{1,2})([口囗□〕\]］]?)(?=[" + PUNCT + CLOSE + r"])")
_NEW_CHAPTER = re.compile(r"^第[〇一二三四五六七八九十百千]+回")
_JUNK = re.compile(r"[口囗□〕\]］](?=[" + PUNCT + r"])")


def number(s: str) -> int:
    """一 → 1, 十 → 10, 十二 → 12, 二十 → 20."""
    if len(s) == 1:
        return _VALUE[s]
    a, b = s
    if a == "十":
        return 10 + _VALUE[b]
    return _VALUE[a] * 10 if b == "十" else 0


def normalise(text: str, kind: str = "body") -> str:
    """Full-width marks, horizontal bracket forms; body text has no spaces."""
    text = text.translate(_NORMAL)
    return re.sub(r"\s+", "", text) if kind in ("body", "note") else text.strip()


def strip_markers(text: str, expected: int = 1) -> tuple[str, int, list[str]]:
    """Remove footnote markers. `expected` is the number of the next marker in the chapter.

    A bracketed numeral always goes. A bare numeral before a mark goes when a piece of the bracket is still
    attached, or when it is exactly the next marker; a little ahead of the sequence it is only flagged."""
    flags: list[str] = []
    for m in _BRACKETED.finditer(text):
        digits = re.sub(r"[^" + _NUM + r"\d]", "", m.group())
        n = int(digits) if digits.isdigit() else (number(digits) if 0 < len(digits) < 3 else 0)
        expected = max(expected, n + 1)
    text = _BRACKETED.sub("", text)

    out, last = [], 0
    for m in _BARE.finditer(text):
        n = number(m.group(1))
        if m.group(2) or n == expected:
            out.append(text[last:m.start()])
            last = m.end()
            expected = max(expected, n + 1)
            flags.append("marker_removed")
        elif expected < n <= expected + 3:
            flags.append("marker_suspect")
    text = "".join(out) + text[last:]
    return text, expected, sorted(set(flags))


def balance(text: str) -> list[str]:
    """Bracket problems of one paragraph, e.g. ['」 without 「']."""
    issues, stack = [], []
    for ch in text:
        if ch in OPEN:
            stack.append(ch)
        elif ch in CLOSE:
            want = OPEN[CLOSE.index(ch)]
            if stack and stack[-1] == want:
                stack.pop()
            else:
                issues.append(f"{ch} without {want}")
    return issues + [f"{ch} not closed" for ch in stack]


def paragraphs(lines: list[dict]) -> list[list[dict]]:
    """Body lines grouped by paragraph (a line with `para` starts a new one)."""
    groups: list[list[dict]] = []
    for ln in lines:
        if ln.get("kind", "body") != "body":
            continue
        if ln.get("para") or not groups:
            groups.append([])
        groups[-1].append(ln)
    return groups


def strip_page_markers(lines: list[dict], expected: int = 1) -> int:
    """Normalise the marks and remove the footnote markers of one page; returns the next expected number.

    Runs before the vote: the count of markers must not depend on what the other readers saw."""
    for ln in lines:
        kind = ln.get("kind", "body")
        flags = set(ln.get("flags") or [])
        text = normalise(ln["text"], kind)
        if kind == "heading" and _NEW_CHAPTER.match(text):
            expected = 1                 # the note numbers start again in every 回
        if kind in ("body", "note", "heading"):
            text, expected, new = strip_markers(text, expected)
            flags.update(new)
        ln["text"], ln["flags"] = text, sorted(flags)
    return expected


def post_page(lines: list[dict], expected: int = 1, next_starts_para: bool = False, markers: bool = True,
              stops: bool = True) -> int:
    """Fix the lines of one page in place; returns the next expected marker number.

    `markers=False` when strip_page_markers already ran (before the vote).

    `stops=False` (woodblock books, which print no punctuation) adds no 。 at paragraph ends.

    `next_starts_para` says the following page opens with an indented column, so this page's last
    paragraph is complete."""
    if markers:
        expected = strip_page_markers(lines, expected)
    groups = paragraphs(lines)
    for i, group in enumerate(groups):
        complete = i + 1 < len(groups) or next_starts_para
        last = group[-1]
        if stops and complete and last["text"] and last["text"][-1] in "·‧・":      # 又曰： read as 又曰·
            last["text"] = last["text"][:-1] + "："
            last["flags"] = sorted(set(last["flags"]) | {"punct_fixed"})
        if stops and complete and last["text"] and last["text"][-1] not in ENDERS:
            last["text"] += "。"
            last["flags"] = sorted(set(last["flags"]) | {"punct_added"})
        if complete and balance("".join(ln["text"] for ln in group)):
            for ln in group:
                if any(c in OPEN + CLOSE for c in ln["text"]):
                    ln["flags"] = sorted(set(ln["flags"]) | {"quote_unbalanced"})
    return expected


def leftovers(text: str) -> list[str]:
    """Marker remains still in the text (for evaluation)."""
    return _BRACKETED.findall(text) + _JUNK.findall(text)
