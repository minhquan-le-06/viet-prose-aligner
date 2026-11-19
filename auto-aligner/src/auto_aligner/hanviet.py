"""Hán-Việt readings: syllable overlap and entity anchors between Hán and Việt units.

Table: data/hanviet/hanviet.tsv (built by data/hanviet/fetch_unihan.py).
Việt syllables are compared by a tone-placement-independent key, so `hoà` == `hòa`.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from functools import lru_cache
from pathlib import Path

TABLE = Path(__file__).resolve().parents[2] / "data" / "hanviet" / "hanviet.tsv"
TONES = {"̀": 1, "́": 2, "̃": 3, "̉": 4, "̣": 5}
SYL = re.compile(r"[^\W\d_]+", re.UNICODE)
HAN = re.compile(r"[㐀-鿿\U00020000-\U0003ffff]")


def syl_key(s: str) -> str:
    """Lowercase syllable with the tone moved to the end: 'Hoà' / 'hòa' -> 'hoa1'."""
    tone, base = 0, []
    for ch in unicodedata.normalize("NFD", s.lower()):
        if ch in TONES:
            tone = TONES[ch]
        else:
            base.append(ch)
    return unicodedata.normalize("NFC", "".join(base)).replace("đ", "dd") + str(tone)


@lru_cache(maxsize=1)
def table() -> dict[str, frozenset[str]]:
    out = {}
    with open(TABLE, encoding="utf-8") as f:
        for line in f:
            if line.startswith("#"):
                continue
            ch, rds = line.rstrip("\n").split("\t")
            out[ch] = frozenset(syl_key(r) for r in rds.split())
    return out


def readings(ch: str) -> frozenset[str]:
    return table().get(ch, frozenset())


def han_chars(text: str) -> list[str]:
    return HAN.findall(text)


def vi_syllables(text: str) -> list[str]:
    return [syl_key(w) for w in SYL.findall(text)]


def coverage(texts) -> tuple[int, int, int, int]:
    """(char types covered, types, tokens covered, tokens) over Hán texts."""
    c = Counter(ch for t in texts for ch in han_chars(t))
    t = table()
    return (sum(1 for k in c if k in t), len(c), sum(v for k, v in c.items() if k in t), sum(c.values()))


class Overlap:
    """IDF-weighted share of a Hán span's characters whose Hán-Việt reading occurs in a Việt span.

    Weight of a char = max IDF (over Việt units of the book) of its readings, so frequent syllables
    such as `chi`, `là`, `nhi` count little and rare ones (names, terms) count a lot.
    """

    def __init__(self, vi_texts: list[str]):
        n = len(vi_texts)
        df = Counter(s for t in vi_texts for s in set(vi_syllables(t)))
        self.idf = {s: math.log((n + 1) / (d + 1)) for s, d in df.items()}
        self.max_idf = math.log(n + 1)

    def weight(self, ch: str) -> float:
        rds = readings(ch)
        if not rds:
            return 0.0
        return max(self.idf.get(r, self.max_idf) for r in rds)

    def score(self, zh_chars: list[str], vi_syls: set[str]) -> tuple[float, float]:
        """(weighted recall in [0,1], matched weight)."""
        tot = hit = 0.0
        for ch in zh_chars:
            w = self.weight(ch)
            tot += w
            if readings(ch) & vi_syls:
                hit += w
        return (hit / tot if tot else 0.0), hit


# ---------- entities ----------

HAN_NUM = re.compile(r"[〇一二三四五六七八九十百千萬两兩]+")
HAN_DIGIT = {"〇": 0, "一": 1, "二": 2, "兩": 2, "两": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7,
             "八": 8, "九": 9}
HAN_UNIT = {"十": 10, "百": 100, "千": 1000, "萬": 10000}
VI_DIGIT = {"một": 1, "mốt": 1, "hai": 2, "ba": 3, "bốn": 4, "tư": 4, "năm": 5, "lăm": 5, "sáu": 6,
            "bảy": 7, "bẩy": 7, "tám": 8, "chín": 9}
VI_UNIT = {"mười": 10, "mươi": 10, "trăm": 100, "nghìn": 1000, "ngàn": 1000, "vạn": 10000}


def han_number(s: str) -> int | None:
    total = cur = 0
    for ch in s:
        if ch in HAN_DIGIT:
            cur = cur * 10 + HAN_DIGIT[ch] if cur else HAN_DIGIT[ch]
        elif ch in HAN_UNIT:
            total += (cur or 1) * HAN_UNIT[ch]
            cur = 0
    return total + cur or None


def han_numbers(text: str) -> set[int]:
    out = set()
    for m in HAN_NUM.finditer(text):
        s = m.group()
        if len(s) == 1 and s in "一":  # 一 is mostly 'one/whole', not a count
            continue
        v = han_number(s)
        if v and v > 1:
            out.add(v)
    return out


def vi_numbers(text: str) -> set[int]:
    """Digits, and number-word runs with a unit word or of length >= 2 inside one clause.
    `năm` counts as five only before a unit word (`năm trăm`); otherwise it is `year`."""
    out = {int(d) for d in re.findall(r"\d+", text) if int(d) > 1}
    for clause in re.split(r"[^\w\s]", text.lower()):
        words = SYL.findall(clause)
        i = 0
        while i < len(words):
            j, total, cur, has_unit = i, 0, 0, False
            while j < len(words):
                w = words[j]
                nxt = words[j + 1] if j + 1 < len(words) else ""
                if w == "năm" and nxt not in VI_UNIT:
                    break
                if w in VI_DIGIT:
                    cur = VI_DIGIT[w]
                elif w in VI_UNIT:
                    total += (cur or 1) * VI_UNIT[w]
                    cur, has_unit = 0, True
                elif w not in ("linh", "lẻ"):
                    break
                j += 1
            if j - i >= 2 or has_unit:
                v = total + cur
                if v > 1:
                    out.add(v)
            i = max(j, i + 1)
    return out


def vi_entities(text: str) -> list[tuple[str, ...]]:
    """Capitalised syllable runs as tuples of syllable keys. A single capitalised word at the start of
    a sentence is skipped (it is capitalised for position, not because it is a name)."""
    out, run, run_start = [], [], 0
    words = list(SYL.finditer(text))
    for k, m in enumerate(words + [None]):
        joined = (m is not None and run and text[words[k - 1].end():m.start()] in (" ", "-"))
        if m is not None and m.group()[0].isupper() and (not run or joined):
            if not run:
                run_start = m.start()
            run.append(m.group())
            continue
        if run:
            before = text[:run_start].rstrip()
            sent_start = not before or before[-1] in ".?!:;\"“”«»'(-–—…"
            if len(run) > 1 or not sent_start:
                out.append(tuple(syl_key(s) for s in run))
        run = []
        if m is not None and m.group()[0].isupper():
            run, run_start = [m.group()], m.start()
    return out


def find_han(ent: tuple[str, ...], zh_text: str) -> bool:
    """Is there a run of consecutive Hán chars whose readings spell `ent`?"""
    chars = han_chars(zh_text)
    n = len(ent)
    for i in range(len(chars) - n + 1):
        if all(ent[k] in readings(chars[i + k]) for k in range(n)):
            return True
    return False


def transliterable(ent: tuple[str, ...]) -> bool:
    """True if every syllable is a Hán-Việt reading of some char (keeps names/places, drops `Trời`)."""
    return all(s in _all_readings() for s in ent)


@lru_cache(maxsize=1)
def _all_readings() -> frozenset[str]:
    return frozenset(r for rds in table().values() for r in rds)
