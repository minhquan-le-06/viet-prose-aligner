"""Steps 2–3: group cleaned lines into sections and paragraphs, then cut paragraphs into atoms.

Hán atom = one sentence (ended by 。！？); the offsets just after each ； are kept as `semi`, a hint for
splitting a row further. Việt atom = one clause: every sentence is cut at , ; : . ? ! … (not inside
brackets, numbers or abbreviations; quoted speech is cut too, since the Hán side splits it into sentences; clauses under 2 syllables are merged into a neighbour), and
each clause keeps `sent`, the number of its sentence in the section. Rows are driven by Hán sentences;
the aligner decides how many Việt clauses each one takes. Paragraph and verse-block boundaries are hard.
Each unit keeps `src`: [[page, idx, start, end], ...] character ranges in the OCR lines.
"""
from __future__ import annotations

ZH_TERM = set("。！？")
ZH_SEMI = "；"
ZH_CLOSE = set("」』）)》〉”’")
VI_TERM = set(".?!;…")
VI_CLOSE = set("”\"’)»]")
VI_OPEN = set("“\"‘(«[-–—")
VI_ABBR = {"v.v", "tr", "Tp", "TS", "ThS", "St", "Ng"}
VI_CUT = set(",;:.?!…")
VI_PAIRS = {"(": ")", "[": "]"}  # no clause cut inside brackets (translator notes, years)
MIN_SYL = 2
# Proposal 6 (off by default: it changes the Việt units, so emb.npz must be recomputed on Kaggle):
# also cut a long clause before a conjunction, so one Việt sentence that translates two Hán sentences
# without a comma ("… đi một hồi thì tới chân Ngọc Sơn") can be shared by two rows.
CONJ_SPLIT = False
VI_CONJ = ("thì", "rồi", "bèn")
CONJ_MIN_SYL = 12   # only clauses at least this long
CONJ_SIDE = (4, 3)  # syllables needed before the conjunction / from it to the end of the clause

UNIT_ROLES = ("body", "verse")


def _break_between(prev: dict, ln: dict) -> bool:
    """Lines flagged `alone` (clean.py: demoted heading, date, closing formula) are units of their own.
    A date broken over several lines (崇康十一年 / 月 / 日) stays one unit; a closing ends its paragraph."""
    a, b = prev.get("alone"), ln.get("alone")
    if b == "heading_cont":  # further line of a multi-line title
        return False
    if a in ("heading", "heading_cont", "closing") or b == "heading":
        return True
    if a == "date":
        return b != "date"
    return b == "date"


def paragraphs(lines: list[dict]) -> list[dict]:
    """Consecutive body/verse lines of one section; a new paragraph on `para`, role or section change,
    and around `alone` lines."""
    out: list[dict] = []
    cur = None
    prev_kept = None
    for ln in lines:
        if ln["role"] not in UNIT_ROLES:
            if ln["role"] != "drop":
                prev_kept = ln  # markers, titles, phiên âm, "Nghĩa là:" break paragraphs
            continue
        new = (cur is None or ln["para"] or ln["sec"] != cur["sec"] or ln["role"] != cur["kind"]
               or prev_kept is not cur["lines"][-1] or _break_between(cur["lines"][-1], ln))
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


def zh_semi(text: str) -> list[int]:
    """Offsets right after each inner ；(and its closing quotes): places where a Hán row may be split."""
    out = []
    for k, ch in enumerate(text):
        if ch == ZH_SEMI:
            j = k + 1
            while j < len(text) and text[j] in ZH_CLOSE:
                j += 1
            if text[j:].strip():
                out.append(j)
    return out


def _syllables(text: str) -> int:
    return sum(1 for w in text.split() if any(ch.isalpha() or ch.isdigit() for ch in w))


def split_vi_clauses(text: str, a: int = 0, b: int | None = None) -> list[tuple[int, int]]:
    """Cut the sentence text[a:b] into clauses at , ; : . ? ! … (with any closing quotes after them).

    No cut inside (…) or […], between digits (1,5 / 1.000), or after an abbreviation. Quoted speech
    (“…”) is cut like plain text: Hán splits dialogue into sentences, so the Việt side must be able to follow. Clauses with fewer than MIN_SYL syllables are merged into the previous clause (the
    next one at the start of the sentence).
    """
    b = len(text) if b is None else b
    cuts, stack = [], []
    i = a
    while i < b:
        ch = text[i]
        if ch in VI_PAIRS:
            stack.append(VI_PAIRS[ch])
        elif stack and ch == stack[-1]:
            stack.pop()
        elif ch in VI_CUT and not stack:
            digit = ch in ",." and 0 < i < b - 1 and text[i - 1].isdigit() and text[i + 1].isdigit()
            abbr = ch == "." and _vi_abbrev(text, i)
            j = i + 1
            while j < b and (text[j] in VI_CUT or text[j] in VI_CLOSE):
                j += 1
            if not digit and not abbr and j < b and text[j] == " ":
                cuts.append(j)
                i = j
                continue
        i += 1
    bounds = [a] + cuts + [b]
    spans = []
    for x, y in zip(bounds, bounds[1:]):
        while x < y and text[x].isspace():
            x += 1
        while y > x and text[y - 1].isspace():
            y -= 1
        if x < y:
            spans.append([x, y])
    k = 0
    while len(spans) > 1 and k < len(spans):
        x, y = spans[k]
        if _syllables(text[x:y]) < MIN_SYL:
            if k > 0:
                spans[k - 1][1] = y
            else:
                spans[1][0] = x
            del spans[k]
        else:
            k += 1
    return [tuple(sp) for sp in spans]


def conj_cuts(text: str, a: int, b: int) -> list[int]:
    """Offsets (start of the conjunction word) where the clause text[a:b] is cut by proposal 6."""
    if _syllables(text[a:b]) < CONJ_MIN_SYL:
        return []
    words, k = [], a
    for w in text[a:b].split(" "):
        words.append((k, w))
        k += len(w) + 1
    out, last = [], a
    for k, w in words:
        if w.lower() in VI_CONJ and k > a:
            if _syllables(text[last:k]) >= CONJ_SIDE[0] and _syllables(text[k:b]) >= CONJ_SIDE[1]:
                out.append(k)
                last = k
    return out


def split_conj(text: str, spans: list[tuple[int, int]]) -> list[tuple[int, int]]:
    out = []
    for x, y in spans:
        cuts = conj_cuts(text, x, y)
        bounds = [x] + cuts + [y]
        for p, q in zip(bounds, bounds[1:]):
            while q > p and text[q - 1].isspace():
                q -= 1
            out.append((p, q))
    return out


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


def units(lines: list[dict], side: str, clauses: bool = True, conj: bool | None = None) -> list[dict]:
    """Hán: one unit per sentence (+ `semi`). Việt: one unit per clause (+ `sent`); clauses=False keeps
    whole Việt sentences (used by the prep checks). conj (default CONJ_SPLIT): proposal 6, also cut long
    clauses before thì / rồi / bèn (the pieces get `conj: true`)."""
    conj = CONJ_SPLIT if conj is None else conj
    sep, split = ("", split_zh) if side == "zh" else (" ", split_vi)
    out, counters, para_no, sents = [], {}, {}, {}
    for p in paragraphs(lines):
        sec = p["sec"]
        para_no[sec] = para_no.get(sec, -1) + 1
        text, cmap = join(p["lines"], sep)
        flagged = {(l["page"], l["idx"]) for l in p["lines"] if l.get("untranslated")}
        for a, b in split(text):
            while a < b and text[a].isspace():
                a += 1
            while b > a and text[b - 1].isspace():
                b -= 1
            if a == b:
                continue
            sents[sec] = sents.get(sec, 0) + 1
            pieces = [(a, b)] if side == "zh" or not clauses else split_vi_clauses(text, a, b)
            orig = set(map(tuple, pieces))
            if conj and side == "vi" and clauses:
                pieces = split_conj(text, pieces)
            for x, y in pieces:
                counters[sec] = counters.get(sec, 0) + 1
                u = {"id": f"{side}{sec}-{counters[sec]:04d}", "side": side, "sec": sec,
                     "para": para_no[sec], "kind": "verse" if p["kind"] == "verse" else "prose",
                     "text": text[x:y], "src": _src(cmap, x, y)}
                if side == "zh":
                    u["semi"] = zh_semi(u["text"])
                    if flagged and u["src"] and tuple(u["src"][0][:2]) in flagged:
                        u["untranslated"] = True  # clean.mark_untranslated_comments: no Việt counterpart
                else:
                    u["sent"] = sents[sec]
                    if (x, y) not in orig:
                        u["conj"] = True
                out.append(u)
    return out
