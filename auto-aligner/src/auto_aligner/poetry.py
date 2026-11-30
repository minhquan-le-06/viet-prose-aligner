"""Poetry books (mode "poems"): section = poem (`item_id`), table row = one Hán verse row, four columns
(Hán, phiên âm, dịch nghĩa, dịch thơ). A poem's heading (title, sub-number, notes before the first verse) is one
more row, first, marked `head`: it counts as one sentence.

Phiên âm is a transliteration (one Hán character = one syllable), so the only signal needed is the Hán-Việt
reading table: no MT, no embeddings, no learnt scorer, no GPU. Dịch nghĩa (dn) and dịch thơ (dt) are
translations whose OCR rows wrap at the page width, not at the verse: their text is re-cut into phrases
(`clauses`: after punctuation followed by a capital, at row starts with a capital, at footnotes) and a small
monotone DP (`align_translation`) gives each Hán verse 1–4 phrases (or two verses one phrase), scored by the
length ratio of the book (`book_ratios`), Hán-Việt hits and punctuation; phrases left over at the edges or
detected as footnotes (`footnote_rows`) go to `other`. A prose preface (bài dẫn) found before the verse block
(`find_preface`) becomes rows marked `dan`, one per Hán sentence (cut where the phiên âm puts its full stops,
`project_cuts`); its dịch nghĩa is aligned by the prose CPU scorer (`work/kien-van-luc/scorer.json`).

No Vietnamese OCR row is thrown away. Each one gets a `lane` (pa, dn, dt, khac) from its page region and label,
corrected where the reading table is sure (`lane_auto` records every correction); `khac` = region labels,
signatures, notes after the first verse, stray rows. What the machine cannot decide is left to the reviewer (`human-labelling`, poem mode),
which reads `02_units.jsonl` + `06_poem_rows.jsonl`.
"""
from __future__ import annotations

import json
import math
import re
import unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

from . import align, segment
from . import hanviet as hv
from .io import read_jsonl, write_jsonl, write_lines

KIND = "poem_line"       # `kind` of poetry units; signals-local / align switch on it
MAX_ROWS = 3             # rows per side in one bead (wrapped lines)
MERGE_PEN = 1.0          # per extra row in a bead (low: a 2-syllable wrapped tail must still join its line)
CROSS_PEN = 4.0          # more per row when both sides have several (2-2, 2-3, ...): only if no split fits
NULL_POT = -0.5          # 0-1 / 1-0
LOW = 0.6                # rows with a lower reading score are listed for checking

LANES = ("pa", "dn", "dt")
OTHER = "khac"
COLUMNS = (("zh", "Hán"), ("pa", "phiên âm"), ("dn", "dịch nghĩa"), ("dt", "dịch thơ"))

READS = 0.6              # a labelled-out row of the pa region reading this well is phiên âm
READS_ELSEWHERE = 0.8    # same for a row of the dn/dt regions (translations reuse Hán-Việt words)
NOT_READING = 0.3        # a pa row matching fewer of its syllables than this is not phiên âm
COPY = 0.75              # share of a pa row found in the poem's translations: a stray copy of them

SIGNATURE = re.compile(r"\bdịch\W*$", re.IGNORECASE)  # "Tham Tuyền dịch" under a dịch thơ


def is_poem_work(work: Path) -> bool:
    p = Path(work) / "02_units.jsonl"
    if not p.exists():
        return False
    rows = read_jsonl(p)
    return bool(rows) and rows[0].get("kind") == KIND


# ---------- reading match ----------

def score(zh_text: str, vi_text: str) -> tuple[float, int, int, int]:
    """(Dice of the in-order match, matched, Hán chars, syllables). A character matches a syllable when the
    syllable is one of its Hán-Việt readings; the match is the longest common subsequence."""
    rds = [hv.readings(c) for c in hv.han_chars(zh_text)]
    syl = hv.vi_syllables(vi_text)
    prev = [0] * (len(syl) + 1)
    for r in rds:
        cur = [0]
        for j, s in enumerate(syl):
            cur.append(prev[j] + 1 if s in r else max(prev[j + 1], cur[j]))
        prev = cur
    n, m, hit = len(rds), len(syl), prev[-1]
    return (2 * hit / (n + m) if n + m else 0.0), hit, n, m


def reading_match(chars: list[str], keys: list[str]) -> list[tuple[int, int]]:
    """(character index, syllable index) pairs of the in-order match `score` counts: which Hán character each
    phiên âm syllable (`hv.syl_key`) reads. For the reviewer, who cannot read the Hán."""
    rds = [hv.readings(c) for c in chars]
    n, m = len(rds), len(keys)
    best = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            best[i][j] = best[i + 1][j + 1] + 1 if keys[j] in rds[i] else max(best[i + 1][j], best[i][j + 1])
    out, i, j = [], 0, 0
    while i < n and j < m:
        if keys[j] in rds[i] and best[i][j] == best[i + 1][j + 1] + 1:
            out.append((i, j))
            i, j = i + 1, j + 1
        elif best[i + 1][j] >= best[i][j + 1]:
            i += 1
        else:
            j += 1
    return out


def _bare(key: str) -> str:
    """A reading key without tone or any diacritic: 'hoa1' -> 'hoa', 'ddao2' -> 'dao'."""
    t = unicodedata.normalize("NFD", key.rstrip("0123456789").replace("dd", "d"))
    return "".join(c for c in t if not unicodedata.combining(c))


def score_plain(zh_text: str, vi_text: str) -> float:
    """`score` with every diacritic ignored on both sides: a phiên âm row whose OCR lost its accents
    ("Hao tương lục nghị thu hoa dan" for 好將綠蟻酬華旦). Only for rows of the phiên âm region."""
    rds = [{_bare(k) for k in hv.readings(c)} for c in hv.han_chars(zh_text)]
    syl = [_bare(k) for k in hv.vi_syllables(vi_text)]
    prev = [0] * (len(syl) + 1)
    for r in rds:
        cur = [0]
        for j, x in enumerate(syl):
            cur.append(prev[j] + 1 if x in r else max(prev[j + 1], cur[j]))
        prev = cur
    return 2 * prev[-1] / (len(rds) + len(syl)) if rds or syl else 0.0


def _plain(text: str) -> str:
    """Lower case, no diacritics, letters and single spaces only: for labels and copy detection."""
    t = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return " ".join(re.findall(r"[a-z]+", "".join(c for c in t if not unicodedata.combining(c))))


def _is_label(text: str) -> bool:
    p = _plain(text)
    return len(p.split()) <= 4 and p.startswith(("phien am", "dich nghia", "dich tho"))


def _is_signature(text: str) -> bool:
    return bool(SIGNATURE.search(text)) and len(text.split()) <= 6


def _copied(row: str, pool: str) -> float:
    a = _plain(row)
    if len(a) < 6:
        return 0.0
    blocks = SequenceMatcher(None, a, pool, autojunk=False).get_matching_blocks()
    return sum(b.size for b in blocks if b.size >= 6) / len(a)


# ---------- prep ----------

def assign_lanes(zt: list[str], rows: list[dict], notes: re.Pattern | None = None) -> None:
    """Set `lane` and `lane_auto` ("old→new" or "") on the Vietnamese rows of one poem, given its Hán rows."""
    for r in rows:
        part = r.get("region_part") if r.get("region_part") in LANES else OTHER
        t = r["text"].strip()
        r["_part"] = part
        r["lane"] = part if r["kind"] == "body" else OTHER
        r["_base"] = r["lane"]
        if _is_label(t) or (part in ("dn", "dt") and (_is_signature(t) or (notes and notes.search(t)))):
            r["lane"] = r["_base"] = OTHER
            r["_fixed"] = True
    windows = [" ".join(zt[i:i + k]) for k in (1, 2) for i in range(len(zt) - k + 1)]
    pool = _plain(" ".join(r["text"] for r in rows if r["_part"] in ("dn", "dt")))

    # 1. pa rows that are not phiên âm: Hán text, stray copies of a translation, plain Vietnamese
    for r in rows:
        if r["lane"] != "pa":
            continue
        got = [score(w, r["text"]) for w in windows]
        best = max((s[0] for s in got), default=0.0)
        syl = len(hv.vi_syllables(r["text"]))
        share = max((s[1] for s in got), default=0) / syl if syl else 0.0
        if best < READS_ELSEWHERE and (not syl or share < NOT_READING or _copied(r["text"], pool) >= COPY):
            r["lane"] = OTHER

    # 2. verse lines still without phiên âm take a row labelled out, or filed under a translation, that reads them
    for z in zt:
        if any(r["lane"] == "pa" and score(z, r["text"])[1] >= READS * len(hv.han_chars(z)) for r in rows):
            continue
        cand = [(max(score(z, r["text"])[0], score_plain(z, r["text"]) if r["_part"] == "pa" else 0.0), k)
                for k, r in enumerate(rows) if r["lane"] != "pa" and not r.get("_fixed")]
        cand = [(s, -k) for s, k in cand if s >= (READS if rows[k]["_part"] == "pa" else READS_ELSEWHERE)]
        if cand:
            rows[-max(cand)[1]]["lane"] = "pa"

    # 3. verse lines of a translation that the OCR labelled as header / note
    for r in rows:
        t = r["text"].strip()
        if (r["lane"] == OTHER and not r.get("_fixed") and r["_part"] in ("dn", "dt")
                and r["kind"] in ("header", "ann_vi", "title_vi") and len(t.split()) >= 4 and not t.startswith("(")
                and not t.isupper()):
            r["lane"] = r["_part"]

    for r in rows:
        old = r["_base"] if r["_base"] != OTHER or r["_part"] == OTHER else f"{r['_part']}:{r['kind']}"
        r["lane_auto"] = "" if r["lane"] == r["_base"] else f"{old}→{r['lane']}"
        for k in ("_part", "_base", "_fixed"):
            r.pop(k, None)


def _verse_rows(zr: list[dict], vr: list[dict]) -> list[dict]:
    """The Hán verse rows: `poem_zh`, plus rows labelled as note whose reading is in the pa body."""
    pa = [r["text"] for r in vr if r.get("region_part") == "pa" and r["kind"] == "body"]
    pa = [t for t, inside in zip(pa, _in_note(pa)) if not inside]  # a note read in a "( … )" is no verse
    return [r for r in zr if r["kind"] == "poem_zh"
            or (r["kind"] == "ann_zh" and len(hv.han_chars(r["text"])) >= 4
                and any(score(r["text"], t)[0] >= READS_ELSEWHERE for t in pa))]


def _mixed_metre(zr: list[dict], first: dict, vr: list[dict]) -> list[dict]:
    """Verses of another length right above the first verse (T005: four 5-character lines, then 7-character
    ones): a run of at least two equal-length Hán rows ending at `first`, each read by a phiên âm line outside
    any "( … )" note. A single odd row is a note, not a verse."""
    pa = [r["text"] for r in vr if r.get("region_part") == "pa" and not r["text"].strip().isupper()
          and not _is_label(r["text"])]
    pa = [t for t, inside in zip(pa, _in_note(pa)) if not inside]
    end = next(k for k, r in enumerate(zr) if r is first)
    out: list[dict] = []
    for r in reversed(zr[:end]):
        n = len(hv.han_chars(r["text"]))
        if n < 4 or (out and n != len(hv.han_chars(out[0]["text"]))) \
                or not any(score(r["text"], t)[0] >= READS_ELSEWHERE for t in pa):
            break
        out.insert(0, r)
    if len(out) < 2 or len(hv.han_chars(out[0]["text"])) == len(hv.han_chars(first["text"])):
        return []
    return out


def _is_title(z: dict, vr: list[dict]) -> bool:
    """A Hán title the OCR labelled as a verse: the capital-letter title of the pa region reads it."""
    return any(r.get("region_part") == "pa" and r["kind"] == "title_vi" and r["text"].isupper()
               and score(z["text"], r["text"])[0] >= READS for r in vr)


def _in_note(texts: list[str]) -> list[bool]:
    """Rows of a parenthesised note: from a row opening with "(" to the row closing it. When the OCR lost the
    closing parenthesis (none within 8 rows) only the opening row counts."""
    out = [False] * len(texts)
    for k, t in enumerate(texts):
        if out[k] or not t.strip().startswith("("):
            continue
        depth, end = 0, k
        for j in range(k, min(k + 8, len(texts))):
            depth += texts[j].count("(") - texts[j].count(")")
            if depth <= 0:
                end = j
                break
        out[k:end + 1] = [True] * (end + 1 - k)
    return out


def mark_heading(zt: list[str], vr: list[dict]) -> None:
    """Flag `head` on the Vietnamese rows before the first verse of each region part (title, sub-number, notes);
    they take the column of their part. Region labels and signatures stay in `khac`."""
    windows = [" ".join(zt[i:i + k]) for k in (1, 2) for i in range(len(zt) - k + 1)]
    for part in LANES:
        rows = [r for r in vr if r.get("region_part") == part and not _is_label(r["text"])
                and not (part != "pa" and _is_signature(r["text"]))]
        note = _in_note([r["text"] for r in rows])
        if part == "pa":  # up to the first row that reads a verse (titles are in capitals)
            end = next((k for k, r in enumerate(rows) if not note[k] and not r["text"].strip().isupper()
                        and any(score(w, r["text"])[0] >= 0.5 for w in windows)), None)
            head = rows[:end] if end is not None else [r for r in rows if r["kind"] != "body"]
            head = [r for r in head if hv.vi_syllables(r["text"]) and not hv.han_chars(r["text"])]
        else:  # capitals, parenthesised notes, labelled-out rows that are not translated verses
            end = next((k for k, r in enumerate(rows) if not (
                note[k] or r["text"].strip().isupper() or (r["kind"] != "body" and r["lane"] == OTHER))), len(rows))
            head = rows[:end]
        for r in head:
            r["lane"], r["lane_auto"], r["head"] = part, "", True


CLAUSE_END = re.compile(r"[.,;:!?…][”\"’)»]*\s*(?=[“\"‘(«]?[^\W\d_])")


def clauses(text: str, more: list[int] = ()) -> list[tuple[int, int]]:
    """Spans of a translation cut where a phrase ends and the next starts with a capital letter: the verse
    boundaries of a dịch nghĩa / dịch thơ (each verse starts with a capital), wherever the page wrapped it.
    `more`: further cut positions (a new page starting with a capital: a footnote above it ends there)."""
    cuts = [m.end() for m in CLAUSE_END.finditer(text) if text[m.end():].lstrip("“\"‘(«")[:1].isupper()]
    spans, a = [], 0
    for c in sorted(set(cuts) | set(more)) + [len(text)]:
        if text[a:c].strip():
            spans.append((a, c))
        a = c
    return spans


FOOT_NUM = re.compile(r"^\s*\d{1,2}\s*$")                    # a bare note number
FOOT_TERM = re.compile(r"^\s*([^\W\d][^,.:;]{1,40}):\s+\S")    # "Chân Bái: tên xã…"


def footnote_rows(run: list[dict]) -> list[bool]:
    """Footnote rows of a poem's Vietnamese rows: from a bare note number, or from a row "term: gloss" whose
    term already occurs higher up in the poem (a note glosses a word of the text; "Người xưa nói: Bốn bể…"
    is a verse), to the last row of that page. Footnotes sit at the page foot, between the verses of the page
    above and those of the next page."""
    out = [False] * len(run)
    for t, r in enumerate(run):
        same_page_before = t > 0 and run[t - 1]["page"] == r["page"]
        if t and out[t - 1]:
            out[t] = same_page_before
        elif same_page_before:
            m = FOOT_TERM.match(r["text"])
            above = _plain(" ".join(x["text"] for x in run[:t]))
            out[t] = bool(FOOT_NUM.match(r["text"]) or (m and f" {_plain(m.group(1))} " in f" {above} "))
    return out


def find_preface(heading: list[dict], verse: list[dict], vr: list[dict]) -> tuple[list[dict], list[dict]] | None:
    """(Hán rows, phiên âm rows) of a prose preface (bài dẫn) before the verses, or None.

    The verses are the run of equal-length Hán rows at the end; the rows before them are a preface only if
    a phiên âm row closing with ":" (… vân:) reads the last of them. The preface may begin inside the heading:
    a Hán heading row read by the preface's phiên âm, a phiên âm row that is neither a capital title nor a
    parenthesised note. Verses of unequal length (a 詞) leave no such run: see `_ci_preface`."""
    return _metred_preface(heading, verse, vr) or _ci_preface(heading, vr)


def _ci_preface(heading: list[dict], vr: list[dict]) -> tuple[list[dict], list[dict]] | None:
    """A preface lying wholly before the verses (T058): the last Hán heading rows, at least two and 30
    characters, each read by the phiên âm that closes with ":" (… từ viết:)."""
    pa = [r for r in vr if r["lane"] == "pa"]
    note = _in_note([r["text"] for r in pa])
    prose = [r for r, inside in zip(pa, note) if not inside and not r["text"].strip().isupper()]
    end = next((k for k, r in enumerate(prose) if r.get("head") and r["text"].rstrip().endswith(":")), None)
    if end is None:
        return None
    ppre = prose[:end + 1]
    pool = " ".join(r["text"] for r in ppre)
    zpre: list[dict] = []
    for r in reversed(heading):
        if r["kind"] == "title_zh" or score(r["text"], pool)[1] < READS * len(hv.han_chars(r["text"])):
            break
        zpre.insert(0, r)
    if len(zpre) < 2 or sum(len(hv.han_chars(r["text"])) for r in zpre) < 30:
        return None
    return zpre, ppre


def _metred_preface(heading: list[dict], verse: list[dict], vr: list[dict]):
    if len(verse) < 3:
        return None
    size = len(hv.han_chars(verse[-1]["text"]))
    b = len(verse)
    while b and len(hv.han_chars(verse[b - 1]["text"])) == size:
        b -= 1
    if not b or len(verse) - b < 2:
        return None
    pa = [r for r in vr if r["lane"] == "pa"]
    note = _in_note([r["text"] for r in pa])
    prose = [r for r, inside in zip(pa, note) if not inside and not r["text"].strip().isupper()]
    last = verse[b - 1]["text"]
    end = next((k for k, r in enumerate(prose) if r["text"].rstrip().endswith(":")
                and score(last, r["text"])[1] >= 0.5 * len(hv.han_chars(last))), None)
    if end is None:
        return None
    ppre = prose[:end + 1]
    pool = " ".join(r["text"] for r in ppre)
    zhead = [r for r in heading if score(r["text"], pool)[1] >= READS * len(hv.han_chars(r["text"]))
             and len(hv.han_chars(r["text"])) > size]
    return zhead + verse[:b], ppre


def project_cuts(zh: str, pa: str) -> list[int]:
    """Offsets in `zh` (unpunctuated Hán) where the sentences of `pa` (its punctuated phiên âm) end: each
    syllable is matched to a character by the reading table (longest common subsequence); an unmatched
    syllable counts one character after the last matched one."""
    pos = [k for k, c in enumerate(zh) if hv.han_chars(c)]
    rds = [hv.readings(zh[k]) for k in pos]
    spans = segment.split_vi(pa)
    syl, ends = [], []
    for a, b in spans:
        syl += hv.vi_syllables(pa[a:b])
        ends.append(len(syl))
    n, m = len(rds), len(syl)
    L = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            L[i][j] = L[i + 1][j + 1] + 1 if syl[j] in rds[i] else max(L[i + 1][j], L[i][j + 1])
    match, i, j = {}, 0, 0  # syllable -> character
    while i < n and j < m:
        if syl[j] in rds[i] and L[i][j] == L[i + 1][j + 1] + 1:
            match[j] = i
            i, j = i + 1, j + 1
        elif L[i + 1][j] >= L[i][j + 1]:
            i += 1
        else:
            j += 1
    cuts = []
    for e in ends[:-1]:
        s = max((x for x in match if x < e), default=None)
        c = (match[s] + (e - s)) if s is not None else e  # characters used up to this sentence end
        nxt = min((match[x] for x in match if x >= e), default=n)
        c = max(min(c, nxt, n), cuts[-1] if cuts else 0)
        cuts.append(c)
    return [pos[c] if c < n else len(zh) for c in cuts]


def _units(rows: list[dict], side: str, sec: str) -> list[dict]:
    """Units of one poem side, ids not set. One unit per OCR row, except the translation body (dn / dt rows
    after the heading): its consecutive rows are joined and re-cut into phrases (`clauses`), so that a cell can
    hold exactly the words of one verse even when the page wrapped them across rows."""
    def unit(r, text, src, **kw):
        u = {"side": side, "sec": sec, "para": 0, "kind": KIND, "text": text, "src": src,
             "code": r["item_id"], "kind_ocr": r["kind"], **kw}
        if side == "vi":
            u["lane"], u["lane_auto"] = r["lane"], r["lane_auto"]
        if r.get("head"):
            u["head"] = True
        return u

    out, k = [], 0
    foot_all = footnote_rows(rows) if side == "vi" else [False] * len(rows)
    while k < len(rows):
        r = rows[k]
        if r.get("dan"):  # preface: Hán cut where its phiên âm's sentences end (`project_cuts`), phiên âm by sentence
            e = k
            while e < len(rows) and rows[e].get("dan"):
                e += 1
            text, cmap = segment.join(rows[k:e], "" if side == "zh" else " ")
            if side == "zh":
                cuts = r.get("_dan_cuts", [])
                spans = [(a, b) for a, b in zip([0] + cuts, cuts + [len(text)]) if text[a:b].strip()]
            else:
                spans = segment.split_vi(text)
            for a, b in spans:
                src = segment._src(cmap, a, b)
                first = next(x for x in rows[k:e] if [x["page"], x["idx"]] == src[0][:2])
                out.append(unit(first, text[a:b].strip(), src, dan=True))
            k = e
            continue
        if side == "zh" or r["lane"] not in ("dn", "dt") or r.get("head"):
            out.append(unit(r, r["text"].strip(), [[r["page"], r["idx"], 0, len(r["text"])]]))
            k += 1
            continue
        e = k
        while e < len(rows) and rows[e]["lane"] == r["lane"] and not rows[e].get("head"):
            e += 1
        run = rows[k:e]
        text, cmap = segment.join(run, " ")
        starts = [sum(len(x["text"]) + 1 for x in run[:t]) for t in range(len(run))]
        rowcut = [starts[t] for t in range(1, len(run))
                if run[t]["text"].lstrip("“\"‘(«")[:1].isupper()]  # a capital after a row break may start a verse
        foot = foot_all[k:e]
        cuts = rowcut + [starts[t] for t in range(1, len(run)) if foot[t] and not foot[t - 1]]
        for a, b in clauses(text, cuts):
            src = segment._src(cmap, a, b)
            first = next(x for x in run if [x["page"], x["idx"]] == src[0][:2]) if src else r
            auto = "; ".join(dict.fromkeys(x["lane_auto"] for x in run if x["lane_auto"]
                                           and any([x["page"], x["idx"]] == s[:2] for s in src)))
            u = unit(first, text[a:b].strip(), src)
            u["lane_auto"] = auto
            if foot[run.index(first)]:
                u["note"] = True
            out.append(u)
        k = e
    return out


def prep(zh_rows: list[dict], vi_rows: list[dict], items: list[str] | None = None,
         merge: dict[str, str] | None = None, skip_parts: tuple[str, ...] = (), notes: str | None = None) -> dict:
    """-> {lines, zh_units, vi_units, issues, items, merged}. Row text is not modified; the input rows are not
    changed. `merge` maps an item_id onto the poem it belongs to (one poem split in two codes)."""
    merge = merge or {}
    notes = re.compile(notes) if notes else None  # source notes under a translation: never part of it
    vi_rows = [r for r in vi_rows if r.get("region_part") not in skip_parts]  # e.g. the editors' introduction
    code = lambda r: merge.get(r.get("item_id"), r.get("item_id"))  # noqa: E731
    all_items = sorted({code(r) for r in zh_rows + vi_rows if r.get("item_id")})
    if items:
        items = [merge.get(i, i) for i in items]
        unknown = sorted(set(items) - set(all_items))
        if unknown:
            raise SystemExit(f"unknown item_id: {', '.join(unknown)}")
        all_items = [i for i in all_items if i in set(items)]
    per = {"zh": defaultdict(list), "vi": defaultdict(list)}
    for side, rows in (("zh", zh_rows), ("vi", vi_rows)):
        for r in sorted(rows, key=lambda r: (r.get("seq", r["page"]), r["idx"])):  # seq: rows added later
            if r.get("item_id") and r["text"].strip():  # rows emptied at review carry nothing
                per[side][code(r)].append(dict(r))
    lines, units, issues, merged = [], {"zh": [], "vi": []}, [], {}
    for sec in all_items:
        zr, vr = per["zh"][sec], per["vi"][sec]
        codes = sorted({r["item_id"] for r in zr + vr})
        if len(codes) > 1:
            merged[sec] = codes
        verse = _verse_rows(zr, vr)
        if verse and not any(r["kind"] == "title_zh" for r in zr) and _is_title(verse[0], vr):
            verse = verse[1:]
        # a note before the first verse can read its own phiên âm: it is not a verse unless it is as long as one
        first = next((r for r in verse if r["kind"] == "poem_zh"), None)
        if first:
            k = next(k for k, r in enumerate(verse) if r is first)
            same = [r for r in verse[:k] if len(hv.han_chars(r["text"])) == len(hv.han_chars(first["text"]))]
            verse = (_mixed_metre(zr, first, vr) or same) + verse[k:]
        assign_lanes([r["text"] for r in verse], vr, notes)
        # a split poem repeats some phiên âm lines under both codes: keep the first
        seen: list[tuple[str, str]] = []
        for r in vr:
            if r["lane"] != "pa":
                continue
            p = _plain(r["text"])
            if any(c != r["item_id"] and SequenceMatcher(None, p, q, autojunk=False).ratio() >= 0.9 for q, c in seen):
                r["lane"], r["lane_auto"] = OTHER, "pa→khac (lặp)"
            else:
                seen.append((p, r["item_id"]))
        mark_heading([r["text"] for r in verse], vr)
        heading = zr[:next((k for k, r in enumerate(zr) if verse and r is verse[0]), 0)]
        for r in heading:
            r["head"] = True
        pre = find_preface(heading, verse, vr)
        if pre:
            zpre, ppre = pre
            for r in zpre + ppre:
                r["dan"] = True
                r.pop("head", None)
            heading = [r for r in heading if not r.get("dan")]
            verse = [r for r in verse if not r.get("dan")]
            zpre[0]["_dan_cuts"] = project_cuts("".join(r["text"] for r in zpre), " ".join(r["text"] for r in ppre))
        for side, rows in (("zh", heading + (pre[0] if pre else []) + verse), ("vi", vr)):
            for k, u in enumerate(_units(rows, side, sec)):
                u["id"], u["sent"] = f"{side}{sec}-{k + 1:04d}", k
                units[side].append(u)
        if pre:  # dịch nghĩa phrases before the first verse's translation: the preface's
            dn = [u for u in units["vi"] if u["sec"] == sec and u["lane"] == "dn" and not u.get("head")]
            first = next((x["bead"][1] for x in align_translation([r["text"] for r in verse],
                                                                   [u["text"] for u in dn], "dn")
                          if x["bead"][2]), len(dn))
            for u in dn[:first]:
                u["dan"] = True
        verse = (pre[0] if pre else []) + verse  # for the line roles below
        role = {(r["page"], r["idx"]): "head" for r in heading} | {(r["page"], r["idx"]): "verse" for r in verse}
        lines += [{"side": "zh", "page": r["page"], "idx": r["idx"], "sec": sec, "code": r["item_id"],
                   "role": role.get((r["page"], r["idx"]), "drop"),
                   "reason": "" if (r["page"], r["idx"]) in role else r["kind"], "text": r["text"]} for r in zr]
        lines += [{"side": "vi", "page": r["page"], "idx": r["idx"], "sec": sec, "code": r["item_id"],
                   "role": r["lane"], "reason": r["lane_auto"], "text": r["text"]} for r in vr]
        nz, nv = len(verse), sum(r["lane"] == "pa" and not r.get("head") for r in vr)
        if nz != nv or not nz:
            issues.append({"sec": sec, "zh": nz, "vi": nv})
    return {"lines": lines, "zh_units": units["zh"], "vi_units": units["vi"], "issues": issues,
            "items": all_items, "merged": merged}


def prep_report(res: dict) -> str:
    miss = [x for x in res["issues"] if not x["vi"] or not x["zh"]]
    lanes = Counter(u["lane"] for u in res["vi_units"])
    moved = Counter(u["lane_auto"] for u in res["vi_units"] if u["lane_auto"])
    heads = [u for u in res["zh_units"] + res["vi_units"] if u.get("head")]
    out = ["# prep report (thơ)", "",
           f"- {len(res['items'])} bài; {sum(not u.get('head') for u in res['zh_units'])} dòng thơ Hán, "
           f"{len(res['vi_units'])} dòng Việt",
           f"- mục đề (đề, số thứ tự, lời chú trước câu đầu): {len({u['sec'] for u in heads})} bài, {len(heads)} dòng",
           f"- dòng Việt theo làn: {', '.join(f'{k} {lanes[k]}' for k in (*LANES, OTHER))}",
           f"- bài gộp từ nhiều mã: {', '.join('+'.join(c) for c in res['merged'].values()) or '-'}",
           f"- bài lệch số dòng Hán / phiên âm: {len(res['issues'])}; trong đó thiếu hẳn một bên: {len(miss)} "
           f"({', '.join(x['sec'] for x in miss) or '-'})", "",
           "## Dòng được chuyển làn tự động", ""]
    out += [f"- `{k}`: {n}" for k, n in sorted(moved.items())] or ["- (không có)"]
    out += ["", "## Bài lệch số dòng (giữ nguyên dữ liệu)", "", "| bài | Hán | phiên âm |", "|---|---|---|"]
    out += [f"| {x['sec']} | {x['zh']} | {x['vi']} |" for x in res["issues"]]
    return "\n".join(out) + "\n"


def tail_rows(rows: list[dict], tail: dict) -> list[dict]:
    """Lines `0..to_idx` of page `page`, filed under poem `item` after all its other rows. Their boxes belong to
    the other file's page images, so they are dropped (the review UI shows no crop for them)."""
    return [{**{k: v for k, v in r.items() if k != "box"}, "item_id": tail["item"], "region_part": tail["part"],
             "kind": "body", "source_page": r["page"], "seq": 10**6}
            for r in rows if r["page"] == tail["page"] and r["idx"] <= tail["to_idx"]]


def run_prep(vi_path, zh_path, work: Path, out: Path, items: list[str] | None = None,
             merge: dict[str, str] | None = None, skip_parts: tuple[str, ...] = (), notes: str | None = None,
             vi_tail: dict | None = None) -> str:
    """`vi_tail`: rows of the last poem that the cut put in another OCR file ({path, page, to_idx, item, part})."""
    vi_rows = read_jsonl(vi_path)
    if vi_tail:
        vi_rows += tail_rows(read_jsonl(vi_tail["path"]), vi_tail)
    res = prep(read_jsonl(zh_path), vi_rows, items, merge, skip_parts, notes)
    work, out = Path(work), Path(out)
    write_jsonl(work / "01_lines.jsonl", res["lines"])
    write_jsonl(work / "02_units.jsonl", res["zh_units"] + res["vi_units"])
    write_lines(out / "03_text_sach" / "han.txt", (u["text"] for u in res["zh_units"]))
    write_lines(out / "03_text_sach" / "viet.txt", (u["text"] for u in res["vi_units"] if u["lane"] != OTHER))
    report = prep_report(res)
    (work / "prep_report.md").write_text(report, encoding="utf-8")
    return report


# ---------- align ----------

def align_poem(zt: list[str], vt: list[str]) -> list[dict]:
    """MAP path of one poem over the full lattice, with forward–backward posteriors (uncalibrated)."""
    n, m = len(zt), len(vt)
    pot, info = {}, {}
    for i in range(n + 1):
        for j in range(m + 1):
            if i < n:
                pot[(i, j, 1, 0)] = NULL_POT
            if j < m:
                pot[(i, j, 0, 1)] = NULL_POT
            for a in range(1, min(MAX_ROWS, n - i) + 1):
                for b in range(1, min(MAX_ROWS, m - j) + 1):
                    sc, hit, nz, nv = score(" ".join(zt[i:i + a]), " ".join(vt[j:j + b]))
                    # break-even at Dice 0.5
                    pot[(i, j, a, b)] = 2 * hit - (nz + nv) / 2 - MERGE_PEN * (a + b - 2) - CROSS_PEN * (min(a, b) - 1)
                    info[(i, j, a, b)] = (sc, hit)
    if not pot:
        return []
    res = align.run(n, m, pot)
    return [{"bead": bd, "posterior": res["post"][bd], "pot": pot[bd], "score": info.get(bd, (0.0, 0))[0],
             "hit": info.get(bd, (0.0, 0))[1]} for bd in res["path"]]


# translation columns (dn / dt): Hán verse row = the unit; each row takes a run of whole Vietnamese rows
TR_SIGMA = {"dn": 0.45, "dt": 0.3}  # spread of log(syllables / expected) for one verse
TR_HIT = {"dn": 0.3, "dt": 0.15}    # per Hán-Việt word shared with the verse (translations reuse them)
TR_MAX = 4                          # Vietnamese rows per verse (wrapped lines)
TR_NO_END = 1.5                     # span not ending in punctuation (cut inside a wrapped sentence)
TR_INNER = 0.5                      # an inner phrase without closing punctuation
TR_MID = 1.5                        # span starting in lower case (continues the row before)
TR_MERGE = 0.5                      # per extra row
TR_PAIR = 3.0                       # two verses sharing one span (couplet translated as one sentence)
TR_EXTRA = -2.0                     # 0-1 between verses: a phrase that is no verse's translation (footnote)
TR_EDGE = -0.2                      # 0-1 before the first / after the last verse (commentary, appended texts)
TR_MISS = -6.0                      # 1-0: a verse without translation
TR_LOW = 0.8                        # a verse whose bead has a lower posterior is flagged
END = ".,;:!?…”\")»"
TR_NOTE_EXTRA = 0.0                 # 0-1 for a phrase that looks like a note (below)
TR_NOTE_IN = 3.0                    # a verse span holding such a phrase
NOTE = re.compile(r"^\s*(\d|[^,.:;]{2,40}:\s+\S)")  # "2", "Chân Bái: tên xã…" (rows: `footnote_rows`)


def _is_note(text: str) -> bool:
    return bool(NOTE.match(text))


def _expected_ratio(zt: list[str], vt: list[str]) -> float:
    """Syllables per Hán character, robust to footnotes: median row length / median verse length."""
    zl = sorted(len(hv.han_chars(t)) for t in zt) or [1]
    vl = sorted(len(hv.vi_syllables(t)) for t in vt) or [1]
    return max(vl[len(vl) // 2], 1) / max(zl[len(zl) // 2], 1)


def align_translation(zt: list[str], vt: list[str], lane: str, ratio: float | None = None,
                      notes: list[bool] | None = None) -> list[dict]:
    """Hán verse rows × translation rows: beads (1, b≤3), (2, b) for a couplet in one sentence, (0, 1) for a row
    that translates no verse, (1, 0) for a verse left without one. Hand-set potentials (length on a log scale,
    shared Hán-Việt words, punctuation at the span ends); MAP path with forward–backward posteriors."""
    n, m = len(zt), len(vt)
    note = list(notes) if notes is not None else [_is_note(t) for t in vt]
    r = ratio or _expected_ratio(zt, [t for t, x in zip(vt, note) if not x])
    sig, hit_w = TR_SIGMA[lane], TR_HIT[lane]
    pot, info = {}, {}
    for i in range(n + 1):
        for j in range(m + 1):
            if i < n:
                pot[(i, j, 1, 0)] = TR_MISS
            if j < m:
                pot[(i, j, 0, 1)] = TR_EDGE if i in (0, n) else TR_NOTE_EXTRA if note[j] else TR_EXTRA
            for a in (1, 2):
                if i + a > n:
                    continue
                for b in range(1, (1 if a > 1 else min(TR_MAX, m - j)) + 1):  # a couplet: one phrase only
                    z, v = " ".join(zt[i:i + a]), " ".join(vt[j:j + b])
                    lz, lv = len(hv.han_chars(z)), len(hv.vi_syllables(v))
                    if not lz or not lv:
                        continue
                    sc, hit, _, _ = score(z, v)
                    d = math.log(lv / (r * lz))
                    p = -d * d / (2 * sig * sig) + hit_w * hit - TR_MERGE * (b - 1) - TR_PAIR * (a - 1)
                    if v.rstrip()[-1] not in END:
                        p -= TR_NO_END
                    if v.lstrip()[0].islower():
                        p -= TR_MID
                    p -= TR_NOTE_IN * sum(note[j:j + b])
                    p -= TR_INNER * sum(t.rstrip()[-1:] not in END for t in vt[j:j + b - 1])  # unpunctuated row cut inside
                    pot[(i, j, a, b)] = p
                    info[(i, j, a, b)] = sc
    res = align.run(n, m, pot)
    # confidence of a cell = how sure its first and its last phrase are (the bead posterior itself is spread
    # over near-identical paths that differ only in which footnote phrase sits where)
    start, end = defaultdict(float), defaultdict(float)
    for (i, j, a, b), p in res["post"].items():
        if a and b:
            start[(i, j)] += p
            end[(i + a, j + b)] += p
    return [{"bead": bd, "score": info.get(bd, 0.0),
             "posterior": min(start[bd[:2]], end[(bd[0] + bd[2], bd[1] + bd[3])]) if bd[2] and bd[3]
             else res["post"][bd]} for bd in res["path"]]


def logical_groups(rows: list[str]) -> list[list[int]]:
    """Group dịch nghĩa rows wrapped by the page: a row continues the previous one when it starts in lower case
    or the previous one has no closing punctuation."""
    out: list[list[int]] = []
    for k, t in enumerate(t.strip() for t in rows):
        if out and (t[0].islower() or rows[k - 1].strip()[-1] not in ".,;:!?…”\")"):
            out[-1].append(k)
        else:
            out.append([k])
    return out


def split_by_line(zt: list[str], groups: list[list[int]], per: tuple[int, ...]) -> list[list[int]] | None:
    """One cell per Hán row, by order, or None when order cannot be trusted: the Hán rows must all have the
    same length (no title / preface / ci-poem mixed in) and the translation exactly `k` lines per Hán row."""
    if not zt or len({len(hv.han_chars(t)) for t in zt}) != 1:
        return None
    for k in per:
        if len(groups) == k * len(zt):
            return [sum(groups[i * k:(i + 1) * k], []) for i in range(len(zt))]
    return None


PROSE_LOW = 0.8                     # a preface sentence whose dịch nghĩa bead has a lower posterior is flagged


def prose_aligner(path: Path, vi_texts: list[str]):
    """Prose aligner for prefaces: the saved CPU scorer `nomt` (length + Hán-Việt + shape, no MT, no
    embeddings) of a prose book (default: Kiến Văn Lục's scorer.json). Returns f(zh units, vi units) -> beads
    [{bead, posterior}] or None when the scorer file is missing."""
    if not Path(path).exists():
        return None
    from . import scorer, signals
    models, meta = scorer.load_models(Path(path))
    prm = scorer.params_from(meta)
    ov = hv.Overlap(vi_texts)

    def run(zh: list[dict], vi: list[dict]) -> list[dict]:
        n, m = len(zh), len(vi)
        was, align.ACTIVE_MAX_ZH = align.ACTIVE_MAX_ZH, 2  # a translator may merge two Hán sentences into one
        try:
            f = signals.section_features("dan", list(range(n)), list(range(m)), zh, vi, {}, None, ov, width=12,
                                         max_d=prm["max_d"], max_vi=prm["max_vi"], max_d_short=prm["max_d_short"],
                                         short_zh=prm["short_zh"])
        finally:
            align.ACTIVE_MAX_ZH = was
        pot = {tuple(bd): float(v) for bd, v in zip(f["beads"].tolist(), models["nomt"].logit(f["X"]))}             if len(f["beads"]) else {}
        scorer.add_nulls(pot, f["nulls"], n, float(meta["null_pot"]), scorer.null_ctx_of(prm))
        res = align.run(n, m, pot)
        return [{"bead": bd, "posterior": res["post"][bd]} for bd in res["path"]]
    return run


def preface_rows(zh: list[dict], vi: list[dict], prose) -> tuple[list[dict], bool]:
    """One row per Hán sentence of the preface (`dan`): phiên âm sentence by sentence (they were cut together
    in prep), dịch nghĩa by the prose aligner. A dịch nghĩa sentence left out of every bead joins the row
    before (a preface has no footnote to drop); without a prose scorer the whole dịch nghĩa sits in row one."""
    rows = [{"zh": [u["id"]], "pa": [], "dn": [], "dt": [], "score": 0.0, "posterior": 0.0, "dan": True}
            for u in zh]
    pa = [u for u in vi if u["lane"] == "pa"]
    for x in align_poem([u["text"] for u in zh], [u["text"] for u in pa]):
        i, j, a, b = x["bead"]
        ids = [u["id"] for u in pa[j:j + b]]
        rows[min(i, len(rows) - 1)]["pa"] += ids
        if a and b:
            rows[i]["score"] = round(x["score"], 4)
    dn = [u for u in vi if u["lane"] == "dn"]
    low = False
    run = prose(zh, dn) if prose and dn else None
    if run is None:
        rows[0]["dn"] = [u["id"] for u in dn]
        return rows, bool(dn)
    joined = []  # (first, last+1) Hán sentences translated by one Việt span: they share a row
    for x in run:
        i, j, a, b = x["bead"]
        row = rows[min(max(i - (0 if a else 1), 0), len(rows) - 1)]
        row["dn"] += [u["id"] for u in dn[j:j + b]]
        if a:
            row["dn_post"] = round(x["posterior"], 4)
            low |= x["posterior"] < PROSE_LOW
        if a > 1 and b:
            joined.append((i, i + a))
    for i, end in reversed(joined):
        for r in rows[i + 1:end]:
            for k in ("zh", "pa", "dn"):
                rows[i][k] += r[k]
        del rows[i + 1:end]
    return rows, low


def poem_rows(sec: str, zu: list[dict], vu: list[dict], ratios: dict | None = None,
              prose=None) -> tuple[dict, list[dict]]:
    """(one 06_poem_rows record, the zh↔pa beads of the poem). Rows follow the Hán units; every Vietnamese
    unit ends up in exactly one cell or in `other`."""
    heading = [u for u in zu + vu if u.get("head")]
    codes = sorted({u["code"] for u in zu + vu})
    moved = any(u.get("lane_auto") for u in vu)
    other = [u["id"] for u in vu if u["lane"] == OTHER]
    zu, vu = ([u for u in us if not u.get("head")] for us in (zu, vu))
    pre_z, pre_v = [u for u in zu if u.get("dan")], [u for u in vu if u.get("dan") and u["lane"] != OTHER]
    zu, vu = [u for u in zu if not u.get("dan")], [u for u in vu if not (u.get("dan") and u["lane"] != OTHER)]
    zt = [u["text"] for u in zu]
    lane = {k: [u for u in vu if u["lane"] == k] for k in LANES}
    rows = [{"zh": [u["id"]], "pa": [], "dn": [], "dt": [], "score": 0.0, "posterior": 0.0} for u in zu]
    if not rows:  # no Hán verse at all: one empty row holds the Vietnamese
        rows = [{"zh": [], "pa": [], "dn": [], "dt": [], "score": 0.0, "posterior": 0.0}]

    beads = []
    pa = lane["pa"]
    for x in align_poem(zt, [u["text"] for u in pa]):
        i, j, a, b = x["bead"]
        beads.append({"sec": sec, "type": f"{a}-{b}", "zh": [u["id"] for u in zu[i:i + a]],
                      "vi": [u["id"] for u in pa[j:j + b]], "posterior": round(x["posterior"], 4),
                      "logit": round(x["pot"], 3) if a and b else None,
                      "features": {"hv": round(x["score"], 4), "hv_mass": round(math.log1p(x["hit"]), 4)}
                      if a and b else {}})
        ids = [u["id"] for u in pa[j:j + b]]
        if not a:  # a row without a Hán line stays visible next to the line before it
            rows[min(max(i - 1, 0), len(rows) - 1)]["pa"] += ids
            continue
        for k in range(a):
            row = rows[i + k]
            row["pa"] += (ids[k:k + 1] if a == b else ids if k == 0 else [])
            row["score"], row["posterior"] = round(x["score"], 4) if b else 0.0, round(x["posterior"], 4)
    if not zu:
        rows[0]["pa"] = [u["id"] for u in pa]

    flags = []
    for name in ("dn", "dt"):
        us = lane[name]
        if not us:
            continue
        if not zu:  # no Hán verse: the whole block in the one row
            rows[0][name] = [u["id"] for u in us]
            flags.append(f"{name}_khoi")
            continue
        low = extra = pair = False
        notes = [bool(u.get("note")) or _is_note(u["text"]) for u in us]
        for x in align_translation(zt, [u["text"] for u in us], name, (ratios or {}).get(name), notes):
            i, j, a, b = x["bead"]
            ids = [u["id"] for u in us[j:j + b]]
            if not a:  # translates no verse (footnote, commentary): out of the table, to `other`
                other += ids
                extra = True
                continue
            rows[i][name] += ids
            for k in range(a):
                rows[i + k][f"{name}_post"] = round(x["posterior"], 4)
            low |= x["posterior"] < TR_LOW
            pair |= a > 1
        flags += [f for f, on in ((f"{name}_thap", low), (f"{name}_thua", extra), (f"{name}_gop", pair)) if on]

    flags += [f"thieu_{k}" for k in ("pa", "dn") if not lane[k]]
    if lane["pa"] and any(r["zh"] and not r["pa"] for r in rows):
        flags.append("thieu_pa_cau")
    if any(b["type"] != "1-1" for b in beads) and lane["pa"]:
        flags.append("lech_so_dong")
    if any(b["features"] and b["features"]["hv"] < LOW for b in beads):
        flags.append("diem_thap")
    if moved:
        flags.append("doi_lan")
    if len(codes) > 1:
        flags.append("gop_ma")
    if pre_z:  # preface rows (bài dẫn) between the heading and the verses
        pre_rows, low = preface_rows(pre_z, pre_v, prose)
        rows = pre_rows + rows
        if low:
            flags.append("dan_thap")
    if heading:  # one more row, first; it takes no part in the alignment or the flags above
        cell = {k: [u["id"] for u in heading if (u["side"] if u["side"] == "zh" else u["lane"]) == k]
                for k, _ in COLUMNS}
        rows = [{**cell, "score": 0.0, "posterior": 0.0, "head": True}] + (rows if zu or vu else [])
    rec = {"sec": sec, "src_items": codes, "rows": rows, "other": other, "flags": flags}
    return rec, beads


def table(poems: list[dict], units: list[dict]) -> list[dict]:
    """One row per table row: {sec, kind (đề / dẫn / thơ), zh, pa, dn, dt, note}."""
    text = {u["id"]: u["text"] for u in units}
    return [{"sec": p["sec"], "kind": "đề" if r.get("head") else "dẫn" if r.get("dan") else "thơ", **{k: " ".join(text[x] for x in r[k]) for k, _ in COLUMNS},
             "note": ", ".join(p["flags"]) if n == 0 else ""} for p in poems for n, r in enumerate(p["rows"])]


def write_table(work: Path, rows: list[dict]) -> None:
    keys = ("sec", "kind", "zh", "pa", "dn", "dt", "note")
    write_lines(work / "poem_table.tsv", ["\t".join(["bài", "loại", *(h for _, h in COLUMNS), "ghi chú"])]
                + ["\t".join(" ".join(r[k].split()) for k in keys) for r in rows])
    md = ["# Bảng 4 cột", "", "Hán ↔ phiên âm theo aligner; dịch nghĩa / dịch thơ ghép theo **thứ tự dòng** "
          "(không kiểm bằng nội dung). `dn_khoi` / `dt_khoi`: không tách được, cả khối ở hàng đầu."]
    for sec in dict.fromkeys(r["sec"] for r in rows):
        rs = [r for r in rows if r["sec"] == sec]
        md += ["", f"## {sec}", ""] + ([f"_{rs[0]['note']}_", ""] if rs[0]["note"] else [])
        md += ["| " + " | ".join(h for _, h in COLUMNS) + " |", "|---|---|---|---|"]
        md += ["| " + " | ".join(("**đề** " if r["kind"] == "đề" and k == "zh" else "") + r[k].replace("|", "\\|")
                                 for k, _ in COLUMNS) + " |" for r in rs]
    (work / "poem_table.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def book_ratios(by: dict) -> dict[str, float]:
    """Syllables per Hán character of dn / dt over the book, from the poems whose translation has exactly one
    phrase per verse (no footnote, no commentary): a poem's own ratio is skewed by the notes it carries."""
    out = {}
    for lane in ("dn", "dt"):
        rs = []
        for p in by.values():
            zt = [u["text"] for u in p["zh"] if not u.get("head")]
            vt = [u["text"] for u in p["vi"] if u.get("lane") == lane and not u.get("head")]
            if zt and len(vt) == len(zt):
                rs.append(sum(len(hv.vi_syllables(t)) for t in vt) / max(sum(len(hv.han_chars(t)) for t in zt), 1))
        rs.sort()
        out[lane] = rs[len(rs) // 2] if rs else None
    return out


def run_align(work: Path, prose_scorer: Path | None = None) -> list[dict]:
    work = Path(work)
    units = read_jsonl(work / "02_units.jsonl")
    by = defaultdict(lambda: {"zh": [], "vi": []})
    for u in units:
        by[u["sec"]][u["side"]].append(u)
    poems, beads = [], []
    ratios = book_ratios(by)
    prose = prose_aligner(Path(prose_scorer) if prose_scorer else work.parent / "kien-van-luc" / "scorer.json",
                          [u["text"] for u in units if u["side"] == "vi" and u.get("lane") == "dn"])
    for sec in sorted(by):
        rec, bs = poem_rows(sec, by[sec]["zh"], by[sec]["vi"], ratios, prose)
        poems.append(rec)
        beads += bs
    write_jsonl(work / "05_align.jsonl", beads)
    write_jsonl(work / "06_poem_rows.jsonl", poems)
    write_table(work, table(poems, units))
    (work / "align_report.md").write_text(align_report(poems, beads, units), encoding="utf-8")
    return beads


def needs_check(r: dict) -> bool:
    return not (r["zh"] and r["vi"]) or r["features"]["hv"] < LOW or r["posterior"] < 0.9


def align_report(poems: list[dict], beads: list[dict], units: list[dict]) -> str:
    text = {u["id"]: u["text"] for u in units}
    bad = [r for r in beads if needs_check(r)]
    flags = Counter(f for p in poems for f in p["flags"])
    out = ["# align report (thơ)", "",
           "Điểm = tỉ lệ khớp âm Hán-Việt theo thứ tự (Dice). Không có gold: posterior chưa hiệu chỉnh.", "",
           f"- {len(poems)} bài; bead Hán ↔ phiên âm: "
           f"{', '.join(f'{t} {n}' for t, n in Counter(r['type'] for r in beads).most_common())}",
           f"- cần xem lại (null, điểm < {LOW} hoặc posterior < 0.9): {len(bad)}",
           f"- cờ (số bài): {', '.join(f'{k} {n}' for k, n in flags.most_common())}", "",
           "| bài | mã gốc | cờ |", "|---|---|---|"]
    out += [f"| {p['sec']} | {'+'.join(p['src_items'])} | {', '.join(p['flags'])} |" for p in poems]
    out += ["", "## Bead cần xem lại", ""]
    for r in bad:
        hvs = f", điểm {r['features']['hv']:.2f}" if r["features"] else ""
        out.append(f"**{r['sec']} {r['type']}** p={r['posterior']:.3f}{hvs}")
        out += [f"- 漢 `{z}` {text[z]}" for z in r["zh"]]
        out += [f"- Vi `{v}` {text[v]}" for v in r["vi"]]
        out.append("")
    return "\n".join(out) + "\n"


# ---------- export ----------

EXPORT_HEAD = ["Hán", "Dịch âm", "Dịch nghĩa", "Dịch thơ"]  # the hand-in format: the aligned columns only
_ADDED_YEAR = re.compile(r"\s*[\[(]\s*(1\d{3})\s*[\])]")  # "[1543]": a year the translator added


def corpus_rows(rows: list[dict]) -> list[list[str]]:
    """Hand-in rows: pairs and heading rows (on their own line, not counted as pairs); Hán (written without spaces) plus at least one Vietnamese column; a bracketed
    year stays only when the Hán cell has it."""
    out = []
    for r in rows:
        zh = "".join(r["zh"].split())
        vi = [_ADDED_YEAR.sub(lambda m: m.group(0) if m.group(1) in zh else "", r[k]).strip() for k in LANES]
        if zh and any(vi):
            out.append([zh, *vi])
    return out


def collect(work: Path, review: Path | None) -> tuple[list[dict], dict]:
    """Corpus rows. A poem with `<review>/<sec>.json` uses the reviewer's rows and text (reviewed = marked
    done; partial = saved but not done), the others the aligner's `06_poem_rows.jsonl`."""
    work = Path(work)
    units = {u["id"]: u["text"] for u in read_jsonl(work / "02_units.jsonl")}
    rows, info = [], {"reviewed": [], "partial": [], "auto": [], "edited": 0, "other": 0}
    for p in read_jsonl(work / "06_poem_rows.jsonl"):
        sec, st = p["sec"], None
        path = Path(review) / f"{sec}.json" if review else None
        if path and path.exists():
            st = json.loads(path.read_text(encoding="utf-8"))
        made = {k: v["text"] for k, v in (st or {}).get("made", {}).items()}
        edits = (st or {}).get("edits", {})
        text = {**units, **made, **edits}
        source = "auto" if st is None else "reviewed" if st.get("reviewed") else "partial"
        info[source].append(sec)
        body = st if st is not None else p
        info["edited"] += len(edits)
        info["other"] += len(body.get("other", []))
        blocks = [f"{f[:2]}: cả khối của bài" for f in p["flags"] if f.endswith("_khoi")] if st is None else []
        for n, r in enumerate(body["rows"]):
            missing = [x for x in r.get("zh", []) + sum((r[k] for k in LANES), []) if x not in text]
            if missing:
                raise SystemExit(f"{path}: unknown line ids {missing} (work dir re-prepped after the review?)")
            note = [*(blocks if n == 0 else []), *(x for x in (r.get("flag"), r.get("note")) if x)]
            row = {"sec": sec, "kind": "đề" if r.get("head") else "dẫn" if r.get("dan") else "thơ", **{k: " ".join(" ".join(text[x] for x in r[k]).split()) for k, _ in COLUMNS},
                   "source": source, "note": "; ".join(note)}
            if any(row[k] for k, _ in COLUMNS):
                rows.append(row)
    return rows, info


def export(book: str, work: Path, review: Path | None, out: Path) -> tuple[Path, list[str]]:
    from .export import read_xlsx, write_xlsx
    rows, info = collect(work, review)
    out = Path(out)
    table_rows = corpus_rows(rows)
    tsv = out / f"{book}_parallel.tsv"
    write_lines(tsv, ("\t".join(r) for r in table_rows))  # no header: line n is sheet row n + 1
    xlsx = out / f"{book}_parallel.xlsx"
    kept = [r for r in rows if corpus_rows([r])]  # one per TSV line
    heads = [n for n, r in enumerate(kept, 1) if r["kind"] == "đề"]
    pairs = corpus_rows([r for r in kept if r["kind"] != "đề"])
    stat = [["Chỉ số", "Giá trị"], ["Sách", book], ["Số cặp", len(pairs)], ["Số dòng tiêu đề", len(heads)],
            *[[f"Bài {k}", len(info[k])] for k in ("reviewed", "partial", "auto")],
            ["Ghi chú", "Chưa có gold độc lập, chưa có audit"]]
    write_xlsx(xlsx, [("DONG_HANG", [EXPORT_HEAD, *table_rows]), ("THONG_KE", stat)])
    failures = []
    lines = tsv.read_text(encoding="utf-8").split("\n")[:-1]
    if [(r + [""] * 3)[:4] for r in read_xlsx(xlsx)["DONG_HANG"][1:]] != [ln.split("\t") for ln in lines]:
        failures.append("xlsx and tsv differ")
    report = [f"# Export {book} (thơ, 4 cột)", "",
              "> **Chưa có gold độc lập, chưa có audit.** Bài `auto` là máy gióng, chưa ai xem; dịch nghĩa / dịch "
              "thơ ghép theo thứ tự dòng, không kiểm bằng nội dung.", "",
              f"- {len(pairs)} cặp + {len(heads)} dòng tiêu đề; loại {len(rows) - len(table_rows)} hàng thiếu Hán hoặc thiếu mọi cột Việt",
              f"- bài đã duyệt: {len(info['reviewed'])} ({', '.join(info['reviewed']) or '-'})",
              f"- bài đang duyệt dở: {len(info['partial'])} ({', '.join(info['partial']) or '-'})",
              f"- bài chưa xem (`auto`): {len(info['auto'])}",
              f"- dòng chữ đã sửa tay: {info['edited']}",
              f"- dòng ở làn `khac` (nhãn phần, tên người dịch, dòng lạc; không đưa vào corpus): {info['other']}",
              *[f"- cặp có ô {label} trống: {sum(1 for r in pairs if not r[n])}" for n, label in enumerate(EXPORT_HEAD) if n],
              "", "## Kiểm tra tự động", *([f"- THẤT BẠI: {f}" for f in failures] or ["- Tất cả đạt."])]
    write_lines(out / "dong_tieu_de.txt", map(str, heads))  # TSV line numbers of the heading rows
    (out / "REPORT.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    return out, failures
