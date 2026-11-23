"""Vote of several Hán readers, character by character.

Reader A gives the frame: one line per column, in reading order. The other readers give one text per page.
Their characters are aligned to A's. First the characters are voted: variant glyphs (爲/為) count as the same
character and A's glyph stays; A is only overruled by two readers that agree. Then, for every gap between two
characters, the marks are put to the vote. A numeral or bracket piece that A has and the others do not is a
footnote marker. Character flags start with `char_`, so a reviewer can tell them from the punctuation flags.
"""

from __future__ import annotations

import re
from collections import Counter
from difflib import SequenceMatcher

from .post_zh import _BRACKETED, MARKS, OPEN, normalise
from .variants import fold, fold_text

NOTE = "（）"
VOTED = "".join(m for m in MARKS if m not in NOTE)
MAX_NOTE = 12                  # longest inline note taken from a reader, in characters
MAX_INSERT = 8                 # longest run of characters taken from the other readers when A has nothing there
_MARKERISH = set("一二三四五六七八九十口囗□〕]］")
_PREAMBLE = re.compile(r"^\s*(图片中的文本内容是|圖片中的文本內容是|图片中的文字内容是)[：:]\s*")
_MARKDOWN = re.compile(r"(?m)^\s{0,3}(#{1,6}|[-*>])\s+|\*\*|__|`|<[^>]{1,12}>|\$[^$\n]{0,24}\$")   # $ {}^{〔二〕} $
_QUOTES = str.maketrans({"“": "「", "”": "」", "‘": "『", "’": "』", "[": "〔", "]": "〕"})


def clean_vlm(text: str) -> str:
    """One page text of a VLM reader → plain Hán text with our marks, bracketed markers removed."""
    text = _MARKDOWN.sub("", _PREAMBLE.sub("", text or "")).translate(_QUOTES)
    return _BRACKETED.sub("", normalise(text))


def skeleton(text: str, marks: str = VOTED) -> tuple[str, list[str]]:
    """Characters without marks, and for every gap the marks standing in it (gap i is before character i)."""
    chars, gaps = [], [""]
    for ch in text:
        if ch.isspace() or (ch in MARKS and ch not in marks):
            continue
        if ch in marks:
            gaps[-1] += ch
        else:
            chars.append(ch)
            gaps.append("")
    return "".join(chars), gaps


def align(a: str, b: str) -> dict[int, int]:
    """Index in a → index in b for aligned characters (equal, or replaced one for one). Variants count as equal."""
    pos = {}
    for tag, i0, i1, j0, j1 in SequenceMatcher(None, fold_text(a), fold_text(b), autojunk=False).get_opcodes():
        if tag == "equal" or (tag == "replace" and i1 - i0 == j1 - j0):
            for k in range(i1 - i0):
                pos[i0 + k] = j0 + k
    return pos


def gap_of(pos: dict[int, int], g: int, n: int) -> int | None:
    """Gap g of A (before character g) in the other reader, when both sides of the gap are aligned."""
    if g == 0:
        return 0 if pos.get(0) == 0 else None
    if g == n:
        return pos[n - 1] + 1 if n - 1 in pos else None
    if g - 1 in pos and g in pos and pos[g] == pos[g - 1] + 1:
        return pos[g]
    return None


def _glyph(candidates: list[str]) -> str:
    """Of glyphs with one key, the traditional one when a reader kept it (the book is in traditional characters)."""
    return next((c for c in candidates if fold(c) != c), candidates[0])


def vote_chars(a_chars: str, a_gaps: list[str], owner: list[int], readers: list[tuple[str, str, dict]],
               drop: set[int]) -> tuple[str, list[str], list[int], list[dict]]:
    """Characters of A after the vote, with gaps and owners to match, and one record per change or doubt.

    readers: (name, characters, A index → reader index). A record is {i, kind, a, text, votes}; i is the index in
    the returned characters, kind one of voted / inserted / disagree / extra."""
    n = len(a_chars)
    chars: list[str] = []
    gaps, own, edits = [a_gaps[0]], [], []
    for i, ch in enumerate(a_chars):
        if 0 < i:                             # characters that two readers have between i-1 and i, and A has not
            found = [c[pos[i - 1] + 1:pos[i]] for _, c, pos in readers
                     if i - 1 in pos and i in pos and pos[i] - pos[i - 1] > 1]
            if len(found) >= 2 and len(found) * 2 > len(readers) + 1 and 0 < len(found[0]) <= MAX_INSERT and \
                    len({fold_text(f) for f in found}) == 1:
                text = "".join(_glyph([f[k] for f in found]) for k in range(len(found[0])))
                edits.append({"i": len(chars), "kind": "inserted", "a": "", "text": text,
                              "votes": {name: c[pos[i - 1] + 1:pos[i]] for name, c, pos in readers
                                        if i - 1 in pos and i in pos}})
                for x in text:
                    chars.append(x)
                    own.append(owner[i - 1])
                    gaps.append("")          # A's marks stay before the insertion; the mark vote settles them
        if i in drop:
            gaps[-1] += a_gaps[i + 1]
            continue
        got = {name: c[pos[i]] for name, c, pos in readers if i in pos}
        text, kind = ch, None
        if got and any(fold(x) != fold(ch) for x in got.values()):
            keys = Counter([fold(ch)] + [fold(x) for x in got.values()])
            best, count = keys.most_common(1)[0]
            if len(got) >= 2 and count * 2 > len(got) + 1:
                if best != fold(ch):
                    text, kind = _glyph([x for x in got.values() if fold(x) == best]), "voted"
            else:
                kind = "disagree"
        elif not got and len(readers) >= 2 and ch not in _MARKERISH and ch not in "·‧・":
            kind = "extra"
        if kind:
            last = edits[-1] if edits else None
            if kind == "extra" and last and last["kind"] == "extra" and last["i"] + len(last["text"]) == len(chars) \
                    and own and own[-1] == owner[i]:
                last["a"] += ch
                last["text"] += ch
            else:
                edits.append({"i": len(chars), "kind": kind, "a": ch, "text": text, "votes": got})
        chars.append(text)
        own.append(owner[i])
        gaps.append(a_gaps[i + 1])
    assert len(gaps) == len(chars) + 1 and len(own) == len(chars), (n, len(chars), len(gaps))
    return "".join(chars), gaps, own, edits


def merge_page(lines: list[dict], others: dict[str, str | None], chars: bool = True,
               punctuation: bool = True) -> tuple[list[dict], dict]:
    """Vote the frame lines of reader A against the page texts of the other readers.

    Returns the lines (text, flags and edits changed in place) and counts for the log. chars=False leaves A's
    characters as they are and votes the marks only."""
    frame = [ln for ln in lines if ln.get("kind", "body") in
             ("body", "heading", "title_zh", "ann_zh", "poem_zh")]
    for ln in frame:
        ln["text"] = _BRACKETED.sub("", normalise(ln["text"], "body"))
        ln["flags"] = list(ln.get("flags") or [])
        ln["edits"] = []
    stats = {"readers": ["cols"], "chars": 0, "marks_changed": 0, "marks_disputed": 0, "markers": 0,
             "char_voted": 0, "char_inserted": 0, "char_disagree": 0, "char_extra": 0, "notes": 0}
    texts = {name: clean_vlm(t) for name, t in others.items() if t and t.strip()}
    a_chars, a_gaps, owner = "", [""], []
    for k, ln in enumerate(frame):
        c, g = skeleton(ln["text"])
        a_gaps[-1] += g[0]
        a_gaps.extend(g[1:])
        a_chars += c
        owner += [k] * len(c)
    n = len(a_chars)
    stats["chars"] = n
    if not n or not texts:
        return lines, stats

    used = {}
    for name, t in texts.items():
        c, _ = skeleton(t)
        pos = align(a_chars, c)
        if len(pos) >= 0.5 * n:              # else another page, or a reader that lost its way: leave it out
            used[name] = (t, c, pos)
            stats["readers"].append(name)
    if not used:
        return lines, stats

    flags: list[set] = [set() for _ in frame]
    drop = set()
    # footnote markers that only A read as text
    for i, ch in enumerate(a_chars):
        if ch not in _MARKERISH or not (a_gaps[i + 1] or (i + 1 < n and a_chars[i + 1] in _MARKERISH)):
            continue
        seen = [i in pos for _, _, pos in used.values() if i - 1 in pos or i + 1 in pos]
        if seen and not any(seen):
            drop.add(i)
            flags[owner[i]].add("marker_removed")
            stats["markers"] += 1
        elif seen and not all(seen):
            flags[owner[i]].add("marker_suspect")

    # characters: the marker characters go, then two readers that agree overrule A
    trio = [(name, c, pos) for name, (_, c, pos) in used.items()]
    if chars:
        a_chars, a_gaps, owner, edits = vote_chars(a_chars, a_gaps, owner, trio, drop)
    else:
        a_chars, a_gaps, owner, edits = vote_chars(a_chars, a_gaps, owner, [], drop)
    n = len(a_chars)
    for e in edits:
        flags[owner[e["i"]]].add("char_" + e["kind"])
        stats["char_" + e["kind"]] += 1

    readers = []
    for name, (t, c, _) in used.items():
        _, g = skeleton(t)
        _, ng = skeleton(t, VOTED + NOTE)    # same characters, gaps with the note brackets as well
        readers.append((name, c, g, align(a_chars, c), ng))

    gaps = list(a_gaps)
    if punctuation:
        # marks: majority per gap, A wins a tie
        for g in range(n + 1):
            votes = [a_gaps[g]] + [rg[h] for _, _, rg, pos, _ in readers if (h := gap_of(pos, g, n)) is not None]
            if len(set(votes)) == 1:
                continue
            k = owner[min(g, n - 1)] if g == 0 else owner[g - 1]
            best, count = Counter(votes).most_common(1)[0]
            if count * 2 > len(votes) and len(votes) > 2:
                if best != a_gaps[g]:
                    gaps[g] = best
                    flags[k].add("punct_voted")
                    stats["marks_changed"] += 1
            else:
                flags[k].add("punct_disagree")
                stats["marks_disputed"] += 1

    # inline small notes: a （…） pair of one reader that sits inside one column
    opens, closes = set(), set()
    for _, _, _, pos, ng in readers:
        back = {j: i for i, j in pos.items()}
        start = None
        for j, marks in enumerate(ng):
            if "）" in marks and start is not None and 0 < j - start <= MAX_NOTE and \
                    start in back and j - 1 in back and owner[back[start]] == owner[back[j - 1]]:
                opens.add(back[start])
                closes.add(back[j - 1] + 1)
                start = None
            if "（" in marks:
                start = j
    for i in opens:
        flags[owner[i]].add("note_marked")
    stats["notes"] = len(opens)

    # rebuild the lines: marks trail the character before them, opening brackets lead the next one
    parts = [""] * len(frame)
    at = {e["i"]: e for e in edits}

    def split(marks: str) -> tuple[str, str]:
        cut = next((x for x, m in enumerate(marks) if m in OPEN), len(marks))
        return marks[:cut], marks[cut:]

    for g in range(n + 1):
        tail, lead = split(gaps[g])
        if g in closes:
            tail = "）" + tail
        if g in opens:
            lead += "（"
        if g > 0:
            parts[owner[g - 1]] += tail
        elif tail:
            lead = tail + lead
        if g < n:
            parts[owner[g]] += lead
            if g in at:                      # where the change sits in the finished line
                e = at[g]
                frame[owner[g]]["edits"].append({"pos": len(parts[owner[g]]), "kind": e["kind"], "a": e["a"],
                                                 "text": e["text"], "votes": e["votes"]})
            parts[owner[g]] += a_chars[g]
        elif lead:
            parts[owner[n - 1]] += lead
    for k, ln in enumerate(frame):
        ln["text"] = parts[k]
        ln["flags"] = sorted(set(ln["flags"]) | flags[k])
    return lines, stats
