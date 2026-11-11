"""Việt reader A: one line text from five readings of the same line crop (no models here, text only).

Readings per line (made by vi_readers.read_vietocr):
  vt   VietOCR vgg_transformer on the whole line      -> base text
  vt2  same, line cut in 2 at a word gap               -> diacritic vote
  vt3  same, line cut in 3                             -> diacritic vote
  s2s  VietOCR vgg_seq2seq                             -> capital letters (vgg_transformer lower-cases whole lines)
  pp   PP-OCRv6 rec                                    -> punctuation, quotes, capitals (it loses diacritics)

Measured in OCR_VIET_NOTES.md: WER 3.8 % -> 1.5 %, sentence-boundary errors 21 -> 4 of 55 (pp.7-9).
"""

from __future__ import annotations

import difflib
import re
import unicodedata


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def skel(w: str) -> str:
    """Lower-case, no diacritics, đ -> d: the part of a word every reader agrees on."""
    w = w.lower().replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFD", w) if unicodedata.category(c) != "Mn")


def parts(tok: str) -> tuple[str, str, str]:
    """(leading punctuation, word, trailing punctuation)."""
    m = re.match(r"^([\W_]*)(.*?)([\W_]*)$", tok, re.S)
    return m.group(1), m.group(2), m.group(3)


def recase(src: str, like: str) -> str:
    if like.isupper() and len(like) > 1:
        return src.upper()
    if like[:1].isupper():
        return src[:1].upper() + src[1:]
    return src


def align_tokens(a: list[str], b: list[str], min_ratio: float = 0.5) -> list[int | None]:
    """For each token of a, the index of its partner in b (or None). Tolerates broken words in b."""
    sa, sb = [skel(parts(t)[1]) for t in a], [skel(parts(t)[1]) for t in b]
    n, m = len(a), len(b)
    sim = [[(1.0 if sa[i] == sb[j] else difflib.SequenceMatcher(None, sa[i], sb[j]).ratio()) for j in range(m)]
           for i in range(n)]
    gap = 0.6
    D = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        D[i][0] = i * gap
    for j in range(1, m + 1):
        D[0][j] = j * gap
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + gap, D[i][j - 1] + gap, D[i - 1][j - 1] + 1 - sim[i - 1][j - 1])
    res: list[int | None] = [None] * n
    i, j = n, m
    while i and j:
        if abs(D[i][j] - (D[i - 1][j - 1] + 1 - sim[i - 1][j - 1])) < 1e-9:
            if sim[i - 1][j - 1] >= min_ratio:
                res[i - 1] = j - 1
            i -= 1
            j -= 1
        elif abs(D[i][j] - (D[i - 1][j] + gap)) < 1e-9:
            i -= 1
        else:
            j -= 1
    return res


_STOPS = ("p", "t", "c", "ch")
_NANG = {"a": "ạ", "ă": "ặ", "â": "ậ", "e": "ẹ", "ê": "ệ", "i": "ị", "o": "ọ", "ô": "ộ", "ơ": "ợ", "u": "ụ",
         "ư": "ự", "y": "ỵ"}
_TONE_MARKS = {"̀", "́", "̃", "̉", "̣"}


def fix_stop_final(core: str) -> str:
    """A syllable ending in p/t/c/ch must carry sắc or nặng; with no tone mark the under-dot was lost."""
    lw = core.lower()
    if not lw.isalpha() or len(lw) < 2 or not lw.endswith(_STOPS):
        return core
    if any(c in _TONE_MARKS for c in unicodedata.normalize("NFD", lw)):
        return core
    cut = len(lw) - (2 if lw.endswith("ch") else 1)
    vowels = [k for k in range(cut) if lw[k] in _NANG]
    if not vowels:
        return core
    k = vowels[-1]
    return recase(lw[:k] + _NANG[lw[k]] + lw[k + 1:], core)


QUOTES = '"“”'
KEEP_TAIL = QUOTES + ".,;:!?)…"
KEEP_LEAD = QUOTES + "("


def curly(tokens: list[str]) -> list[str]:
    """Straight or wrong-way quotes -> “ before a word, ” after it."""
    out = []
    for t in tokens:
        lead, core, trail = parts(t)
        out.append(re.sub('["”]', "“", lead) + core + re.sub('["“]', "”", trail))
    return out


def _pp_affixes(p: list[str], used: set[int]) -> tuple[dict[int, str], dict[int, str]]:
    """For each PP-OCR word token: (lead, tail) including neighbouring punctuation-only tokens.
    A number with no partner in the base text is a footnote marker ("Châu 7. Hồi"): only its
    punctuation counts."""
    words = [j for j, t in enumerate(p) if parts(t)[1] and (j in used or not parts(t)[1].isdigit())]
    lead = {j: parts(p[j])[0] for j in words}
    tail = {j: parts(p[j])[2] for j in words}
    for n, j in enumerate(words):
        nxt = words[n + 1] if n + 1 < len(words) else len(p)
        for k in range(j + 1, nxt):
            tk, cur = "".join(c for c in p[k] if not c.isalnum()), tail[j]
            if not tk:
                continue
            # a lone quote after ':' / ',' or before a capital opens the next quotation
            if any(c in QUOTES for c in tk) and nxt < len(p) and \
                    (cur[-1:] in (":", ",") or (not cur and parts(p[nxt])[1][:1].isupper())):
                lead[nxt] = tk + lead[nxt]
            else:
                tail[j] = cur + tk
    return lead, tail


def combine_line(vt: str, vt2: str = "", vt3: str = "", s2s: str = "", pp: str = "") -> str:
    """Reader A text of one line. Missing readings ("") simply switch their step off."""
    b, a1, a2, s, p = (nfc(x).split() for x in (vt, vt2, vt3, s2s, pp))
    ia1, ia2, is_, ip = align_tokens(b, a1), align_tokens(b, a2), align_tokens(b, s), align_tokens(b, p)
    # a base token without letters or digits ("?", '"') must not claim a PP-OCR token
    ip = [j if parts(b[i])[1] else None for i, j in enumerate(ip)]
    plead, ptail = _pp_affixes(p, {j for j in ip if j is not None})
    have_pp = bool(p)
    out: list[str] = []
    for i, tok in enumerate(b):
        lead, core, trail = parts(tok)
        pj = ip[i] if ip[i] in plead else None
        if not core:
            if not have_pp:
                out.append(tok)
            elif out and (i == 0 or ip[i - 1] is None):
                # footnote-marker junk ("?", '"', "?."): keep only its sentence marks
                out[-1] += "".join(c for c in tok if c in ".,;:!")
            continue
        new = core
        # 1. diacritics: two other crops of the same recogniser agree against the whole-line reading
        c1 = parts(a1[ia1[i]])[1] if ia1[i] is not None else None
        c2 = parts(a2[ia2[i]])[1] if ia2[i] is not None else None
        if c1 and c2 and c1.lower() == c2.lower() != core.lower() and skel(c1) == skel(core):
            new = recase(c1.lower(), core)
        # 2. capital initial seen by seq2seq (same skeleton) or by PP-OCR
        if new[:1].islower():
            cs = parts(s[is_[i]])[1] if is_[i] is not None else ""
            cp = parts(p[pj])[1] if pj is not None else ""
            if (cs[:1].isupper() and skel(cs) == skel(new)) or (cp[:1].isupper() and skel(cp)[:1] == skel(new)[:1]):
                new = new[:1].upper() + new[1:]
        # 3. punctuation and quotes from PP-OCR
        if have_pp:
            if pj is not None:
                lead = "".join(c for c in plead[pj] if c in KEEP_LEAD)
                pt = re.sub(r"\.{2,}", "...", "".join(c for c in ptail[pj] if c in KEEP_TAIL))
                if not pt and i == len(b) - 1:      # PP-OCR saw nothing at the line end: trust VietOCR there
                    pt = "".join(c for c in trail if c in ".,;:!")
                trail = pt
            else:
                lead = "".join(c for c in lead if c in KEEP_LEAD)
                trail = "".join(c for c in trail if c in KEEP_TAIL and c != "?")
        # 4. lost under-dot on stop-final syllables
        out.append(lead + fix_stop_final(new) + trail)
    return " ".join(curly(out) if have_pp else out)
