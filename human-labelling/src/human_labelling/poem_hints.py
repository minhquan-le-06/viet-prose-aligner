"""Reading hints for the poetry review UI: the team cannot read Hán, so every Hán character gets its Hán-Việt
reading and the Vietnamese words that carry one are marked.

Per row, as character offsets into the current text of each line:
- zh: [[character, reading, state]], state "hit" (the phiên âm of the row reads it), "miss" (it does not),
  "" (no phiên âm in the row, or not a Hán character).
- pa: [[start, end, "miss"]]: syllables that read no character of the row (not for the heading).
- dn / dt: [[start, end, mark]]: "same" = reads a character of this row, "near" = reads only a character of the
  row above or below (a sign the lines are shifted). Words frequent in the book's translations are skipped.
"""
from __future__ import annotations

import math
from collections import Counter
from functools import lru_cache

from auto_aligner import hanviet as hv
from auto_aligner.poetry import reading_match

MAX_DF = 0.04  # a syllable in more than this share of the translation lines proves nothing ("có", "là", "chi")


@lru_cache(maxsize=1)
def _table() -> dict[str, list[str]]:
    """Readings as written (with diacritics), in table order."""
    out = {}
    with open(hv.TABLE, encoding="utf-8") as f:
        for line in f:
            if not line.startswith("#"):
                ch, rds = line.rstrip("\n").split("\t")
                out[ch] = rds.split()
    return out


def common_syllables(translations: list[str]) -> set[str]:
    df = Counter(s for t in translations for s in set(hv.vi_syllables(t)))
    limit = max(3, math.ceil(MAX_DF * len(translations)))
    return {s for s, d in df.items() if d > limit}


def _words(text: str) -> list[tuple[int, int, str]]:
    return [(m.start(), m.end(), hv.syl_key(m.group())) for m in hv.SYL.finditer(text)]


def row_hints(rows: list[dict], text, common: set[str]) -> list[dict]:
    """`rows` are the grid rows of one poem, `text(uid)` the current text of a line."""
    chars = [[c for uid in r["zh"] for c in text(uid) if hv.HAN.match(c)] for r in rows]
    keys = [{k for c in cs for k in hv.readings(c)} - common for cs in chars]
    out = []
    for n, r in enumerate(rows):
        words = [(uid, a, b, k) for uid in r["pa"] for a, b, k in _words(text(uid))]
        pairs = reading_match(chars[n], [w[3] for w in words])
        read = {i: text(words[j][0])[words[j][1]:words[j][2]].lower() for i, j in pairs}
        matched = {j for _, j in pairs}
        hint: dict[str, dict] = {"zh": {}, "pa": {}, "dn": {}, "dt": {}}
        i = 0
        for uid in r["zh"]:
            cells = []
            for c in text(uid):
                if not hv.HAN.match(c):
                    cells.append([c, "", ""])
                    continue
                state = "" if not words else "hit" if i in read else "miss"
                cells.append([c, read.get(i) or (_table().get(c) or [""])[0], state])
                i += 1
            hint["zh"][uid] = cells
        if chars[n] and not r.get("head"):
            for j, (uid, a, b, _) in enumerate(words):
                if j not in matched:
                    hint["pa"].setdefault(uid, []).append([a, b, "miss"])
        near = set().union(*(keys[k] for k in (n - 1, n + 1) if 0 <= k < len(rows))) - keys[n]
        for lane in ("dn", "dt"):
            for uid in r[lane]:
                for a, b, k in _words(text(uid)):
                    mark = "same" if k in keys[n] else "near" if k in near else ""
                    if mark:
                        hint[lane].setdefault(uid, []).append([a, b, mark])
        out.append(hint)
    return out
