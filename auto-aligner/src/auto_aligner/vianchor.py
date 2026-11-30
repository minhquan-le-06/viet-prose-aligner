"""prep for `mode: vi_anchor` books (Thiền uyển tập anh): the Việt edition is punctuated, the Hán woodblock
is not, so each row is one Việt unit that takes 1..K Hán clauses.

Hán unit = clause cut at the marks of punct.py (`zsent` = Hán sentence number, from 。！？).
Việt unit = sentence; a dialogue lead-in ("Sư đáp: –") is a unit of its own. `sent` = unit number.
Headings are units of their own on both sides. One section per biography: the Việt name lines
("Thiền sư X") are matched to the Hán text through the Hán-Việt reading table (monotone, DP);
"0.1" is the preface. work/sections_override.json {"<Việt name>": [page, idx] | null} fixes a Hán start.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path

from . import clean, hanviet as hv, poetry, punct, segment
from .io import read_jsonl, write_jsonl, write_lines

ZH_RUNNING_HEAD = re.compile(r"^.{0,3}集英$")  # 禅苑集英 and its OCR variants
ZH_TITLE_AFTER = re.compile(r"禪師|禅師|禅师|大師|大师|長老|国師|國師|尼師|道者|居士|禅翁|禪翁")
NAME_PREFIX = re.compile(r"^(Thiền sư|Đại sư|Quốc sư|Trưởng lão|Tăng [Tt]hống|Tầng Thống|Đạo giả|Ni sư|Cư sĩ|VUA)\s+(.+)$")
# woodblock variant forms that the reading table lacks
VARIANTS = str.maketrans("㑹圎㫖禅逰郷卋灵宝", "會圓旨禪遊鄉世靈寶")
DATE_HEADING = re.compile(r"^\(?[\d?\s–\-]+\)?\s*\d*\)?$")
TRANSLATOR = re.compile(r"^[A-ZĐ]\S*(?: [A-ZĐ]\S*){1,4} dịch$")
LEAD_IN = re.compile(r":\s*(?:[–—]\s*)?")
# the label between a poem's phiên âm and its translation, on its own line or ending the last phiên âm line
TRANSLATION_MARK = re.compile(r"(?:^\W*|\s)Dịch(?:\s+(?:nghĩa|thơ))?\s*\d*\s*:\W*$")
PA_MIN = 0.65  # share of a line's syllables that read the Hán in order for it to be phiên âm
PA_VERSE = 0.4  # enough for a line set as verse (the reading table lacks some of the woodblock variants)


# ---------------------------------------------------------------- cleaning

def clean_zh(raw: list[dict], pages: tuple[int, int]) -> list[dict]:
    out = []
    lo, hi = pages
    for r in raw:
        if not lo <= r["page"] <= hi or r["kind"] in ("noise", "header", "page_no"):
            continue
        text = clean.ZH_PAGE_NO.sub("", clean._nfc(r["text"])).strip()
        if any(w in text for w in clean.ZH_WATERMARK_WORDS):
            text = clean.ZH_WATERMARK.sub("", text)
        if not clean.ZH_CJK.search(text) or clean.ZH_NUM_LINE.match(text) or ZH_RUNNING_HEAD.match(text):
            continue
        out.append({"side": "zh", "page": r["page"], "idx": r["idx"], "text": text,
                    "heading": r["kind"] == "heading", "para": bool(r.get("para"))})
    return out


def clean_vi(raw: list[dict], pages: tuple[int, int]) -> list[dict]:
    lines = [clean._base(r, "vi") for r in raw]
    lo, hi = pages
    live = [ln for ln in lines if lo <= ln["page"] <= hi and ln["kind"] in ("body", "heading") and ln["text"]]
    for ln in live:
        ln["text"] = re.sub(r"\\?text(?:bf|it)\{", "", ln["text"]).strip()
    clean._vi_footnote_zones(live)
    out = []
    for ln in live:
        if ln["role"] is not None or TRANSLATOR.match(ln["text"]):
            continue
        ln["text"] = " ".join(clean.INLINE_MARK.sub("", ln["text"]).split())
        if not ln["text"]:
            continue
        ln["role"], ln["heading"] = "body", ln["kind"] == "heading"
        out.append(ln)
    _mark_indents(out)
    return out


def _mark_indents(lines: list[dict]) -> None:
    """para = indented against the page's left margin (10th percentile of x0). Unlike clean's local median
    this still sees every line of a long poem as indented."""
    for rows in clean._by_page(lines).values():
        xs = sorted(ln["box"][0] for ln in rows if ln["box"])
        if not xs:
            continue
        left = xs[len(xs) // 10]
        ends = sorted(ln["box"][2] for ln in rows if ln["box"])
        right = ends[int(len(ends) * 0.9)]
        for ln in rows:
            ln["para"] = bool(ln["box"]) and ln["box"][0] - left > clean.PARA_INDENT
            ln["verse"] = ln["para"] and ln["box"][2] < right - 0.04 * (right - left)


# ---------------------------------------------------------------- verse: phiên âm / translation

def _han_index(chars: list[str]) -> dict[str, list[int]]:
    index: dict[str, list[int]] = {}
    for p, ch in enumerate(chars):
        for r in hv.readings(ch):
            index.setdefault(r, []).append(p)
    return index


def locate_reading(text: str, chars: list[str], index: dict) -> tuple[float, list[tuple[int, int]]]:
    """Best place in `chars` that `text` reads as Hán-Việt -> (share of syllables matched,
    [(character position, syllable number)])."""
    keys = hv.vi_syllables(text)
    votes = Counter(p - k for k, key in enumerate(keys) for p in index.get(key, ()))
    best: list[tuple[int, int]] = []
    near = Counter({d: v + votes.get(d - 1, 0) + votes.get(d + 1, 0) for d, v in votes.items()})
    for d, _ in near.most_common(5):
        a = max(0, d - 1)
        pairs = poetry.reading_match(chars[a:max(a, d + len(keys) + 2)], keys)
        if len(pairs) > len(best):
            best = [(a + i, j) for i, j in pairs]
    return (len(best) / len(keys) if keys else 0.0), best


def split_phien_am(vi: list[dict], zh: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    """A poem printed as phiên âm, "Dịch:", translation: only the translation is aligned with the Hán.
    -> (lines to align, phiên âm lines taken out, marks with no phiên âm found above: left as they were).
    Phiên âm is taken out only above such a mark: a quotation with no translation stays as the Việt text."""
    chars: dict[str, list[str]] = {}
    for ln in zh:
        chars.setdefault(ln["sec"], []).extend(hv.han_chars(ln["text"].translate(VARIANTS)))
    index = {sec: _han_index(c) for sec, c in chars.items()}

    def reads(ln: dict, text: str, after: bool) -> bool:
        n = len(hv.vi_syllables(text))
        if ln["heading"] or text.endswith(":") or n < (2 if after else 3):
            return False
        share, _ = locate_reading(text, chars.get(ln["sec"], []), index.get(ln["sec"], {}))
        return share >= (PA_MIN if n > 3 else 0.99) or ln['verse'] and share >= PA_VERSE

    drop: set[int] = set()
    pa, unfound = [], []
    for i, ln in enumerate(vi):
        m = TRANSLATION_MARK.search(ln["text"])
        if not m or ln["heading"]:
            continue
        head = ln["text"][:m.start()].strip()  # the last phiên âm line may carry the mark
        found = [(i, head)] if head and reads(ln, head, False) else []
        j = i - 1
        while (not head or found) and j >= 0 and j not in drop and vi[j]["sec"] == ln["sec"] \
                and reads(vi[j], vi[j]["text"], bool(found)):
            found.append((j, vi[j]["text"]))
            j -= 1
        if not found:
            unfound.append(ln)
            continue
        pa += [{**vi[k], "text": t} for k, t in reversed(found)]
        drop |= {k for k, _ in found} | {i}
        k = i + 1
        if k < len(vi):
            vi[k]["brk"] = True  # the translation is not part of the sentence that announced the poem
            while k < len(vi) and vi[k]["verse"]:
                k += 1
            if i + 1 < k < len(vi):
                vi[k]["brk"] = True
    return [ln for k, ln in enumerate(vi) if k not in drop], pa, unfound


def attach_phien_am(units: list[dict], pa: list[dict]) -> int:
    """Give each Hán unit the phiên âm words that read it (`u["pa"]`). -> lines that could not be placed."""
    lost = 0
    for sec in dict.fromkeys(ln["sec"] for ln in pa):
        zu = [u for u in units if u["sec"] == sec]
        chars, owner = [], []
        for k, u in enumerate(zu):
            for ch in hv.han_chars(u["text"].translate(VARIANTS)):
                chars.append(ch)
                owner.append(k)
        index = _han_index(chars)
        for ln in (x for x in pa if x["sec"] == sec):
            words = [w for w in ln["text"].split() if hv.vi_syllables(w)]
            at = [n for n, w in enumerate(words) for _ in hv.vi_syllables(w)]  # syllable -> word
            _, pairs = locate_reading(" ".join(words), chars, index)
            if not pairs:
                lost += 1
                continue
            unit_of = {at[j]: owner[p] for p, j in pairs}
            cur = unit_of[min(unit_of)]
            got: dict[int, list[str]] = {}
            for n, w in enumerate(words):
                cur = unit_of.get(n, cur)
                got.setdefault(cur, []).append(w)
            for k, ws in got.items():
                zu[k]["pa"] = " ".join([zu[k].get("pa", ""), *ws]).strip()
    return lost


def blocks(lines: list[dict]) -> list[list[dict]]:
    """Runs of text lines between headings (a heading is a block of its own)."""
    out: list[list[dict]] = []
    for ln in lines:
        if not out or ln["heading"] or out[-1][-1]["heading"] or ln.get("sec") != out[-1][-1].get("sec"):
            out.append([])
        out[-1].append(ln)
    return out


# ---------------------------------------------------------------- sections

def vi_name(ln: dict) -> str | None:
    """The master's name if the line is a biography title."""
    m = NAME_PREFIX.match(ln["text"])
    if not m or len(ln["text"]) > 60 or ln["text"].endswith(":"):
        return None
    words = re.findall(r"[^\W\d_]+", re.split(r"[(?\d]", m.group(2))[0])
    caps = [w for w in words if len(w) > 1 and w.isupper()]
    if not (ln["heading"] or (caps and len(caps) == len(words))):
        return None
    return " ".join(words) or None


def candidates(name: str, text: str, para_at: set[int]) -> list[tuple[int, float]]:
    """(position in the joined Hán text, score) where `text` reads as `name`."""
    syl = [hv.syl_key(w.replace("GL", "GI").replace("Gl", "Gi")) for w in name.split()]
    n = len(syl)
    need = n if n <= 2 else n - 1
    text = text.translate(VARIANTS)

    def match(ch: str, s: str) -> float:  # 1 exact, 0.7 same syllable with another tone
        rds = hv.readings(ch)
        return 1.0 if s in rds else 0.7 if s.rstrip("012345") in {r.rstrip("012345") for r in rds} else 0.0

    out = []
    for p in range(len(text) - n + 1):
        got = [match(text[p + k], s) for k, s in enumerate(syl)]
        hit = sum(got)
        if sum(1 for g in got if g) < need:
            continue
        titled = bool(ZH_TITLE_AFTER.search(text[p + n:p + n + 3]))
        if (n < 2 or hit < n) and not titled:
            continue
        near_para = any(q in para_at for q in range(p - 24, p + 1))
        out.append((p, hit / n * n + (4.0 if titled else 0.0) + (1.0 if near_para else 0.0)))
    return out


def monotone(cands: list[list[tuple[int, float]]], vpos: list[int], vi_end: int, zh_end: int,
             lam: float = 3.0, slack: int = 40) -> list[int | None]:
    """Pick at most one candidate per name, positions strictly increasing. Score = candidate scores
    minus lam * |log| of how far the Hán distance between two picks is from the Việt distance between
    the two names (so a name merely mentioned inside another biography loses). vpos: Việt letters before
    each name; vi_end / zh_end: totals."""
    ratio = vi_end / max(zh_end, 1)

    def gap(dz: int, dv: int) -> float:
        return lam * abs(math.log((dz + slack) / (dv / ratio + slack)))

    nodes = [(0.0, -1, 0, 0, [])]  # (score, name index, Hán pos, Việt pos, picks)
    for k, cs in enumerate(cands):
        add = []
        for p, w in cs:
            prev = [(sc - gap(p - zp, vpos[k] - vp), picks) for sc, _, zp, vp, picks in nodes
                    if zp < p or not picks]
            if prev:
                sc, picks = max(prev, key=lambda x: x[0])
                add.append((sc + w, k, p, vpos[k], picks + [(k, p)]))
        nodes += add
    best = max(nodes, key=lambda n: n[0] - gap(zh_end - n[2], vi_end - n[3]))
    got = dict(best[4])
    return [got.get(k) for k in range(len(cands))]


def assign_sections(zh: list[dict], vi: list[dict], first_story: dict, override: dict) -> list[dict]:
    """Set ln["sec"] on both sides. first_story: {"zh": [page, idx], "vi": [page, idx]} = first line after
    the preface. -> one report row per biography."""
    at = {side: next(i for i, ln in enumerate(ls) if (ln["page"], ln["idx"]) >= tuple(first_story[side]))
          for side, ls in (("zh", zh), ("vi", vi))}
    names = [(i, vi_name(ln)) for i, ln in enumerate(vi) if i >= at["vi"] and vi_name(ln)]

    starts, text, para_at = [], [], set()
    for ln in zh[at["zh"]:]:
        starts.append(sum(map(len, text)))
        if ln["para"]:
            para_at.add(starts[-1])
        text.append(ln["text"])
    text = "".join(text)
    letters = [0]
    for ln in vi[at["vi"]:]:
        letters.append(letters[-1] + sum(ch.isalpha() for ch in ln["text"]))
    picks = monotone([candidates(nm, text, para_at) for _, nm in names],
                     [letters[i - at["vi"]] for i, _ in names], letters[-1], len(text))

    key = {(ln["page"], ln["idx"]): i for i, ln in enumerate(zh)}
    rows, last_zh, last_vi = [], at["zh"], at["vi"]
    for (vk, name), pos in zip(names, picks):
        zk = None
        if name in override:
            zk = None if override[name] is None else key[tuple(override[name])]
        elif pos is not None:
            zk = at["zh"] + max(k for k, s in enumerate(starts) if s <= pos)
        row = {"name": name, "vi": [vi[vk]["page"], vi[vk]["idx"]], "zh": None, "sec": None}
        rows.append(row)
        if zk is None:
            continue
        while vk - 1 > last_vi and vi[vk - 1]["heading"] and not DATE_HEADING.match(vi[vk - 1]["text"]):
            vk -= 1
        while zk - 1 > last_zh and zh[zk - 1]["heading"]:
            zk -= 1
        if sum(1 for r in rows if r["zh"]) == 0:
            vk, zk = at["vi"], at["zh"]  # the volume titles belong to the first biography
        elif vk <= last_vi or zk <= last_zh:
            continue
        row["zh"], row["_k"] = [zh[zk]["page"], zh[zk]["idx"]], (zk, vk)
        last_zh, last_vi = zk, vk

    matched = [r for r in rows if r["zh"]]
    for side, ls, which in (("zh", zh, 0), ("vi", vi, 1)):
        cuts = [r["_k"][which] for r in matched]
        for i, ln in enumerate(ls):
            k = sum(1 for c in cuts if c <= i)
            ln["sec"] = "0.1" if i < at[side] else f"1.{max(k, 1)}"
    for k, r in enumerate(matched, 1):
        r["sec"] = f"1.{k}"
        del r["_k"]
    return rows


# ---------------------------------------------------------------- units

def _src(cmap, a, b):
    return segment._src(cmap, a, b)


def zh_units(lines: list[dict], marks: dict) -> list[dict]:
    out, counters, sent, para = [], Counter(), Counter(), Counter()
    for block in blocks(lines):
        sec = block[0]["sec"]
        text, cmap = segment.join(block, "")
        cut, k = {}, 0
        for ln in block:
            for off, m in marks.get((ln["page"], ln["idx"]), []):
                cut[k + off] = m
            k += len(ln["text"])
        if block[0]["heading"]:
            cut = {}
        para[sec] += 1
        a = 0
        for b in sorted(set(cut) | {len(text)}):
            if b <= a:
                continue
            mark = cut.get(b, "")
            counters[sec] += 1
            out.append({"id": f"zh{sec}-{counters[sec]:04d}", "side": "zh", "sec": sec, "para": para[sec] - 1,
                        "kind": "prose", "text": text[a:b] + ("" if text[a:b].endswith(tuple(punct.CUTS)) else mark),
                        "src": _src(cmap, a, b), "semi": [], "zsent": sent[sec]})
            if mark in punct.SENT_END or b == len(text):
                sent[sec] += 1
            a = b
    return out


def split_vi_units(text: str) -> list[tuple[int, int]]:
    """Sentences, with every "…: –" lead-in cut off as a unit of its own."""
    out = []
    for a, b in segment.split_vi(text):
        start = a
        for m in LEAD_IN.finditer(text, a, b):
            nxt = text[m.end():m.end() + 1]
            if m.end() < b and (nxt.isupper() or nxt in segment.VI_OPEN):
                out.append((start, m.end()))
                start = m.end()
        out.append((start, b))
    trimmed = []
    for a, b in out:
        while a < b and text[a].isspace():
            a += 1
        while b > a and text[b - 1].isspace():
            b -= 1
        if a == b:
            continue
        if trimmed and not any(ch.isalnum() for ch in text[a:b]):
            trimmed[-1] = (trimmed[-1][0], b)
        else:
            trimmed.append((a, b))
    return trimmed


def _vi_paragraphs(lines: list[dict]) -> list[list[dict]]:
    """Blocks, further cut at an indented line that follows a finished sentence or another indented line
    (verse: unpunctuated poem lines must not run together into one unit)."""
    out = []
    for block in blocks(lines):
        cur = [block[0]]
        for prev, ln in zip(block, block[1:]):
            if ln.get("brk") or ln["para"] and prev["para"] or ln["para"] and re.search(r"[.?!…:][”\"’)]*\s*[–—]?$", prev["text"]):
                out.append(cur)
                cur = []
            cur.append(ln)
        out.append(cur)
    return out


def vi_units(lines: list[dict]) -> list[dict]:
    out, counters, para = [], Counter(), Counter()
    for block in _vi_paragraphs(lines):
        sec = block[0]["sec"]
        text, cmap = segment.join(block, " ")
        para[sec] += 1
        spans = [(0, len(text))] if block[0]["heading"] else split_vi_units(text)
        for a, b in spans:
            counters[sec] += 1
            out.append({"id": f"vi{sec}-{counters[sec]:04d}", "side": "vi", "sec": sec, "para": para[sec] - 1,
                        "kind": "prose", "text": text[a:b], "src": _src(cmap, a, b), "sent": counters[sec]})
    return out


# ---------------------------------------------------------------- commands

def run_punct(zh_path, work: Path, pages: tuple[int, int], model: str = punct.MODEL) -> str:
    lines = clean_zh(read_jsonl(zh_path), pages)
    tok, net = punct.load_model(model)
    rows = punct.line_marks(blocks(lines), lambda t: punct.predict(t, tok, net))
    write_jsonl(work / "01_punct.jsonl", rows)
    n = sum(map(len, (ln["text"] for ln in lines)))
    c = Counter(m for r in rows for _, m in r["marks"])
    return f"{n} Hán characters, marks {dict(c)} -> {work / '01_punct.jsonl'}"


def run_prep(vi_path, zh_path, work: Path, out: Path, cfg: dict) -> str:
    punct_p = work / "01_punct.jsonl"
    if not punct_p.exists():
        raise SystemExit(f"{punct_p} missing: run `auto-aligner punct` first")
    marks = {(r["page"], r["idx"]): r["marks"] for r in read_jsonl(punct_p)}
    zh = clean_zh(read_jsonl(zh_path), cfg["zh_pages"])
    vi = clean_vi(read_jsonl(vi_path), cfg["vi_pages"])
    ov = work / "sections_override.json"
    override = json.loads(ov.read_text(encoding="utf-8")) if ov.exists() else {}
    rows = assign_sections(zh, vi, cfg["first_story"], override)
    vi, pa, unfound = split_phien_am(vi, zh)
    zu, vu = zh_units(zh, marks), vi_units(vi)
    lost = attach_phien_am(zu, pa)

    secs = list(dict.fromkeys(u["sec"] for u in zu))
    vsecs = list(dict.fromkeys(u["sec"] for u in vu))
    if secs != vsecs:
        raise SystemExit(f"sections differ: zh {secs} / vi {vsecs}")
    write_jsonl(work / "01_lines.jsonl",
                ({k: ln.get(k) for k in ("side", "page", "idx", "sec", "heading", "text")} for ln in zh + vi))
    write_jsonl(work / "01_phien_am.jsonl", ({k: ln[k] for k in ("page", "idx", "sec", "text")} for ln in pa))
    write_jsonl(work / "02_units.jsonl", zu + vu)
    write_lines(out / "03_text_sach" / "han.txt", (u["text"] for u in zu))
    write_lines(out / "03_text_sach" / "viet.txt", (u["text"] for u in vu))

    names = {r["sec"]: r["name"] for r in rows if r["sec"]}
    rep = ["# prep report (vi-anchor)", "",
           f"- {len(zu)} vế Hán, {len(vu)} đơn vị Việt, {len(secs)} section",
           f"- {len(rows)} đề mục truyện bên Việt, {len(names)} khớp được vị trí Hán", "",
           f"- {len(pa)} dòng phiên âm tách khỏi phần gióng (`01_phien_am.jsonl`), {lost} dòng không gắn được vào Hán",
           f"- {len(unfound)} dấu \"Dịch:\" không thấy phiên âm phía trên: "
           + ", ".join(f"p{ln['page']}#{ln['idx']}" for ln in unfound), "",
           "## Đề mục Việt chưa khớp (gộp vào section trước)",
           *(f"- p{r['vi'][0]} {r['name']}" for r in rows if not r["sec"]), "",
           "## Section", "", "| sec | tên | Hán bắt đầu | vế Hán | đv Việt | chữ Hán | chữ cái Việt | tỷ lệ |",
           "|---|---|---|---|---|---|---|---|"]
    start = {r["sec"]: r["zh"] for r in rows if r["sec"]}
    for s in secs:
        z = [u for u in zu if u["sec"] == s]
        v = [u for u in vu if u["sec"] == s]
        lz = sum(len(hv.han_chars(u["text"])) for u in z)
        lv = sum(sum(ch.isalpha() for ch in u["text"]) for u in v)
        rep.append(f"| {s} | {names.get(s, 'Bài tựa')} | {start.get(s, '')} | {len(z)} | {len(v)} | {lz} | {lv} "
                   f"| {lv / max(lz, 1):.1f} |")
    (work / "prep_report.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    return "\n".join(rep[:6 + sum(1 for r in rows if not r["sec"]) + 2])
