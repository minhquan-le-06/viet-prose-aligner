"""Step 1: turn the OCR `lines.jsonl` of each side into a stream of labelled lines.

Every input line comes out with a `role`:
  body / verse          text that goes into alignment units
  hoi / tiet            structure markers (section boundaries; not aligned)
  title                 the couplet title printed under a TIẾT heading (Việt: phiên âm + dịch)
  phien_am              Việt: Hán-Việt reading of a poem (not a translation; kept as an anchor)
  connective            Việt: the "Nghĩa là:" line between a phiên âm and its translation
  drop                  not text of the work (`reason` says why)
and, for body/verse lines, `sec` ("hồi.tiết") and `para` (starts a paragraph).
Known OCR label errors (auto-aligner/CONTEXT.md) are fixed here.
"""
from __future__ import annotations

import re
import statistics
import unicodedata

NUM = {"MỘT": 1, "NHẤT": 1, "HAI": 2, "BA": 3, "BỐN": 4, "TƯ": 4, "一": 1, "二": 2, "三": 3, "四": 4}

HOI_VI = re.compile(r"^HỒI (MỘT|HAI|BA|BỐN)$")
TIET_VI = re.compile(r"^TIẾT THỨ (NHẤT|HAI|BA|TƯ)$")
FOOTNOTE_START = re.compile(r"^\d{1,2}\.\s")
NGHIA_LA = re.compile(r"^Nghĩa là\s*:$")
VI_SENT_END = re.compile(r"[.!?…][”\"’)]*$")

HOI_ZH = re.compile(r"^第([一二三四])回$")
TIET_ZH = re.compile(r"^第([一二三四])節")
# page numbers of the printed collection that the OCR read into the text: (二八七), (三三七。)
ZH_PAGE_NO = re.compile(r"[(（][〇一二三四五六七八九十百]+。?[)）]")

# OCR junk on the Hán side: bare page numbers (二八五) and the scan watermark 好學 / 近平知 / PDG
# story mode: scan running heads "(見聞録)" and volume lines "卷之一"
ZH_RUNNING = re.compile(r"^[(（]?見聞[録錄][。.]?[)）]?$")
ZH_VOLUME = re.compile(r"^卷之[一二三四五六七八九十]$")
# Việt story mode: running title "ÔNG PHẠM-VIÊN 19", "KIẾN-VĂN-LỤC", and lines that are only Chinese characters
VI_RUNNING = re.compile(r"^(?:KIẾN\s?-?\s?VĂN\s?-?\s?LỤC|[A-ZĐÀ-Ỵ][A-ZĐÀ-Ỵ\s,.’'()\-]+\s+\d{1,3})$")
VI_HAN_ONLY = re.compile(r"^[一-鿿㐀-䶿\s，。、]+$")
ZH_NUM_LINE = re.compile(r"^[〇一二三四五六七八九十百]{1,4}$")
ZH_WATERMARK = re.compile(r"好[學覺]|近[乎平]知|PDG|PD|[ 　]")
ZH_WATERMARK_WORDS = ("好學", "好覺", "近乎知", "近平知", "PDG")
# unterminated units: a date line (永定元年月日 / 崇康十一年 + 月 + 日 on separate lines) and closing formulas
ZH_DATE = re.compile(r"^(?:[一-鿿]{1,6}年)?(?:閏?[〇一二三四五六七八九十]{0,3}月)?(?:[初〇一二三四五六七八九十]{0,3}日)?。?$")
ZH_DATE_TAIL = re.compile(r"^(?:閏?[〇一二三四五六七八九十]{0,3}月)?(?:[初〇一二三四五六七八九十]{0,3}日)?。?$")
ZH_CLOSING = re.compile(r"(?:[茲兹]書|[茲兹]詞|謹表|謹啟|謹啓)。?$")

FOOTNOTE_GAP = 25      # px at 300 dpi: footnote block starts after a visible gap
PARA_INDENT = 50       # px at 300 dpi: first-line indent of a Việt paragraph
PHIEN_AM_MAX = 14      # longest poem block (lines) searched back from "Nghĩa là:"
TITLE_SEARCH = 6       # "Nghĩa là:" of a tiết title must come within this many lines
TITLE_MAX_CHARS = 45   # a translated-only tiết title fits on one short line
COLOPHON_MAX = 2       # unflagged date/signature lines between a poem and "Nghĩa là:"


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s).strip()


def _base(r: dict, side: str) -> dict:
    return {"side": side, "page": r["page"], "idx": r["idx"], "text": _nfc(r["text"]),
            "kind": r["kind"], "flags": r.get("flags", []), "box": r.get("box"),
            "role": None, "reason": None, "sec": None, "para": False, "alone": None}


def _drop(line: dict, reason: str) -> None:
    line["role"], line["reason"] = "drop", reason


def _by_page(lines: list[dict]) -> dict[int, list[dict]]:
    pages: dict[int, list[dict]] = {}
    for ln in lines:
        pages.setdefault(ln["page"], []).append(ln)
    return pages


# ---------------------------------------------------------------- Việt

def _vi_footnote_zones(lines: list[dict]) -> list[dict]:
    """Footnotes the OCR labelled `body`: from a numbered line ("1. ...") that follows a gap,
    or after which only footnotes remain, to the end of the page. Returns the zone starts."""
    starts = []
    for rows in _by_page(lines).values():
        prev = None
        for k, ln in enumerate(rows):
            if ln["kind"] == "body" and FOOTNOTE_START.match(ln["text"]):
                gap = ln["box"][1] - prev["box"][3] if prev and ln["box"] and prev["box"] else 0
                rest = {r["kind"] for r in rows[k + 1:]}
                if gap >= FOOTNOTE_GAP or rest <= {"footnote", "page_no", "header"}:
                    starts.append(ln)
                    # OCR sometimes glues the start of the footnote onto the text line above ("... tây. 1. Ý")
                    tail = re.search(r"\s(\d{1,2}\.\s?\S{0,4})$", prev["text"]) if prev else None
                    if tail and ln["text"].startswith(tail.group(1)):
                        prev["text"] = prev["text"][:tail.start()].rstrip()
                    for r in rows[k:]:
                        if r["kind"] in ("body", "heading"):
                            _drop(r, "footnote_zone")
                    break
            if ln["kind"] in ("body", "heading"):
                prev = ln
        else:
            # footnote 1 whose number the OCR lost: body lines right above the first `footnote`
            # line, set off from the text by a gap
            first = next((k for k, r in enumerate(rows) if r["kind"] == "footnote"), None)
            if first is None:
                continue
            k = first
            while k > 0 and first - k < 4 and rows[k - 1]["kind"] == "body" and rows[k - 1]["role"] is None:
                k -= 1
            for s in range(k, first):
                if s > 0 and _gap(rows[s - 1], rows[s]) >= FOOTNOTE_GAP:
                    starts.append(rows[s])
                    for r in rows[s:first]:
                        _drop(r, "footnote_zone")
                    break
    return starts


def _gap(a: dict, b: dict) -> float:
    return b["box"][1] - a["box"][3] if a["box"] and b["box"] else 0


def _width(ln: dict) -> float:
    return ln["box"][2] - ln["box"][0] if ln["box"] else 0


def _vi_paragraph_starts(stream: list[dict]) -> None:
    """Mark first-line indents: x0 clearly right of the local left margin of the page."""
    for rows in _by_page(stream).values():
        prose = [ln for ln in rows if ln["role"] == "body"]
        for i, ln in enumerate(prose):
            near = [p["box"][0] for p in prose[max(0, i - 6): i + 7] if p is not ln]
            if near and ln["box"][0] - statistics.median(near) > PARA_INDENT:
                ln["para"] = True


def _phien_am_block(stream: list[dict], j: int) -> list[dict]:
    """Lines of the poem reading that ends right before stream[j] ("Nghĩa là:"), last line first.

    Walk back over the poem until the line that introduces it ("... rằng:", "Thật là:") or a prose
    sentence end. A poem may end with up to COLOPHON_MAX unflagged lines (date / signature) before
    "Nghĩa là:"; if the walk hits PHIEN_AM_MAX lines, keep only the OCR-flagged verse lines.
    """
    for skip in range(0, COLOPHON_MAX + 1):
        start = j - 1 - skip
        if start < 0 or any(stream[k]["role"] is not None for k in range(start + 1, j)):
            break
        if skip and "verse" not in stream[start]["flags"]:
            continue  # skipping a colophon only makes sense if a verse block sits behind it
        block, stopped = list(stream[start + 1:j][::-1]), False
        for k in range(start, max(-1, start - PHIEN_AM_MAX), -1):
            p = stream[k]
            verse = "verse" in p["flags"]
            if p["role"] is not None or (not verse and (p["text"].endswith(":") or VI_SENT_END.search(p["text"]))):
                stopped = True
                break
            block.append(p)
        if not stopped:
            block = list(stream[start + 1:j][::-1])
            for k in range(start, -1, -1):
                if stream[k]["role"] is None and "verse" in stream[k]["flags"]:
                    block.append(stream[k])
                else:
                    break
        if len(block) > skip:
            return block
    return []


def clean_vi(raw: list[dict], pages: tuple[int, int], starts=None) -> tuple[list[dict], dict]:
    lines = [_base(r, "vi") for r in raw]
    lo, hi = pages
    for ln in lines:
        if not lo <= ln["page"] <= hi:
            _drop(ln, "outside_pages")
        elif ln["kind"] in ("footnote", "header", "page_no"):
            _drop(ln, ln["kind"])
        elif not ln["text"]:
            _drop(ln, "empty")
        elif ln["text"] == "HẾT":
            _drop(ln, "end_mark")
    live = [ln for ln in lines if ln["role"] is None]
    fn_starts = _vi_footnote_zones(live)
    stream = [ln for ln in live if ln["role"] is None]

    # structure markers; other `heading` lines are body text the OCR mislabelled
    if starts:  # story mode (Kiến Văn Lục)
        _vi_story_cleanup(stream)
        stream = [ln for ln in stream if ln["role"] is None]
        _mark_starts(stream, starts, "vi")
    for ln in stream:
        if starts:
            break
        if HOI_VI.match(ln["text"]):
            ln["role"] = "hoi"
        elif TIET_VI.match(ln["text"]):
            ln["role"] = "tiet"

    report = {"footnote_zones": [(l["page"], l["idx"], l["text"][:50]) for l in fn_starts],
              "titles": [], "phien_am": [], "warnings": []}

    # tiết titles: phiên âm couplet, "Nghĩa là:", translated couplet
    for m, ln in enumerate(stream):
        if ln["role"] != "tiet" or starts:
            continue
        j = next((k for k in range(m + 1, min(m + 1 + TITLE_SEARCH, len(stream)))
                  if NGHIA_LA.match(stream[k]["text"])), None)
        if j is None:
            # translated title only (no phiên âm): one short line followed by a paragraph start
            t = stream[m + 1] if m + 1 < len(stream) else None
            nxt = stream[m + 2] if m + 2 < len(stream) else None
            short = t and nxt and _width(t) < 0.75 * _width(nxt)
            if short and t["role"] is None and len(t["text"]) <= TITLE_MAX_CHARS:
                t["role"] = "title"
                report["titles"].append((ln["page"], ln["text"], t["text"]))
            else:
                report["warnings"].append(f"no title couplet after {ln['text']} (p{ln['page']})")
            continue
        n_before = j - m - 1
        k = j + 1
        if k < len(stream) and "verse" in stream[k]["flags"]:
            while k < len(stream) and "verse" in stream[k]["flags"]:
                k += 1
        else:
            k = j + 1 + n_before
        for t in stream[m + 1:k]:
            t["role"] = "title"
        report["titles"].append((ln["page"], ln["text"], " / ".join(t["text"] for t in stream[j + 1:k])))

    # poems: phiên âm block right before "Nghĩa là:"
    for j, ln in enumerate(stream):
        if ln["role"] is not None or not NGHIA_LA.match(ln["text"]):
            continue
        ln["role"] = "connective"
        block = _phien_am_block(stream, j)
        if not block:
            report["warnings"].append(f"'Nghĩa là:' without phiên âm block (p{ln['page']} idx {ln['idx']})")
        for p in block:
            p["role"] = "phien_am"
        block.reverse()
        report["phien_am"].append((ln["page"], len(block), " / ".join(p["text"] for p in block)[:80]))

    for ln in stream:
        if ln["role"] is None:
            ln["role"] = "verse" if "verse" in ln["flags"] else "body"
    _vi_paragraph_starts(stream)
    _assign_sections(stream, report, starts)
    return lines, report


# ---------------------------------------------------------------- Hán

def clean_zh(raw: list[dict], pages: tuple[int, int], starts=None) -> tuple[list[dict], dict]:
    lines = [_base(r, "zh") for r in raw]
    for ln, r in zip(lines, raw):
        ln["para"] = bool(r.get("para"))
    lo, hi = pages
    report = {"jiaokanji": [], "running_heads": 0, "warnings": [],
              "junk": {"page_no": [], "watermark": []}, "alone": []}
    for rows in _by_page(lines).values():
        # 校勘記 runs from its marker column to the left edge of the page (text reads right → left);
        # use the column position, since reading order can put note columns before the marker
        marker = next((ln for ln in rows if "校勘記" in ln["text"]), None)
        cut_x = marker["box"][2] if marker and marker["box"] else None
        if marker:
            report["jiaokanji"].append((marker["page"], marker["idx"]))
        for ln in rows:
            ln["text"] = ZH_PAGE_NO.sub("", ln["text"]).strip()
            if not lo <= ln["page"] <= hi:
                _drop(ln, "outside_pages")
            elif cut_x is not None and ln["box"] and ln["box"][0] <= cut_x:
                _drop(ln, "jiaokanji")
            elif ln["kind"] in ("noise", "header", "page_no"):
                _drop(ln, ln["kind"])
            elif starts and (ZH_RUNNING.match(ln["text"]) or ZH_VOLUME.match(ln["text"])):
                _drop(ln, "running_head")
                report["running_heads"] += 1
            elif not ln["text"]:
                _drop(ln, "empty")
            elif ln["kind"] == "body" and ZH_NUM_LINE.match(ln["text"]):
                _drop(ln, "ocr_page_no")
                report["junk"]["page_no"].append((ln["page"], ln["idx"], ln["text"]))
            elif _is_watermark(ln, report):
                pass
            elif ln["kind"] == "heading" and not starts:
                t = ln["text"]
                if "回" in t and "節" in t:
                    _drop(ln, "running_head")
                    report["running_heads"] += 1
                elif HOI_ZH.match(t):
                    ln["role"] = "hoi"
                elif TIET_ZH.match(t):
                    ln["role"] = "tiet"
                else:
                    ln["role"], ln["alone"] = "body", "heading"  # demoted heading: its own unit
                    report["warnings"].append(f"unrecognised heading kept as body: p{ln['page']} {t}")
            else:
                ln["role"] = "body"
    stream = [ln for ln in lines if ln["role"] is not None and ln["role"] != "drop"]
    if starts:
        _mark_starts(stream, starts, "zh")
    _mark_alone(stream, report)
    _assign_sections(stream, report, starts)
    return lines, report


def _is_watermark(ln: dict, report: dict) -> bool:
    """Strip the scan watermark; a line that was only watermark is dropped."""
    t = ln["text"]
    if not any(w in t for w in ZH_WATERMARK_WORDS):
        return False
    rest = ZH_WATERMARK.sub("", t)
    report["junk"]["watermark"].append((ln["page"], ln["idx"], t))
    if rest:
        ln["text"] = rest  # watermark glued to real text (顺化鎮好學近平知PD)
        return False
    _drop(ln, "watermark")
    return True


def _mark_alone(stream: list[dict], report: dict) -> None:
    """Hán lines that end without 。！？ yet are units of their own: a date line (possibly broken over
    several lines: 崇康十一年 / 月 / 日) and a line ending in a closing formula (兹書, 謹表 ...).
    A demoted heading was already marked in clean_zh. Wrapped mid-sentence lines are left alone."""
    prev = None
    for ln in stream:
        if ln["role"] != "body":
            prev = None
            continue
        t = ln["text"]
        if ln["alone"] is None:
            if ZH_DATE.match(t) and ("年" in t or (prev is not None and prev["alone"] == "date" and ZH_DATE_TAIL.match(t))):
                ln["alone"] = "date"
            elif ZH_CLOSING.search(t):
                ln["alone"] = "closing"
        if ln["alone"]:
            report["alone"].append((ln["page"], ln["idx"], ln["alone"], t[-20:]))
        prev = ln


# ---------------------------------------------------------------- shared

def _marker_num(ln: dict) -> int:
    t = ln["text"]
    m = HOI_VI.match(t) or TIET_VI.match(t) or HOI_ZH.match(t) or TIET_ZH.match(t)
    return NUM[m.group(1)]


def _vi_story_cleanup(stream: list[dict]) -> None:
    for ln in stream:
        if ln["kind"] != "heading" and VI_RUNNING.match(ln["text"]) and not re.match(r"^\d+\.", ln["text"]):
            _drop(ln, "running_head")
        elif VI_HAN_ONLY.match(ln["text"]):
            _drop(ln, "han_only")  # the Chinese original of a quoted poem line, printed on its own line


def _mark_starts(stream: list[dict], starts: list, side: str) -> None:
    """Story mode: the line at each (page, idx) of `starts` opens the next story (role `tiet`, or kept as
    body when it is already text, like zh 2.3). Every other heading is body text."""
    from .books import story_ids
    ids = story_ids(len(starts))
    at = {tuple(s): sid for s, sid in zip(starts, ids)}
    seen = 0
    for ln in stream:
        sid = at.get((ln["page"], ln["idx"]))
        if sid:
            seen += 1
            ln["marker_sec"] = sid
            if side == "vi" or not re.search(r"[。，！？；：「」]", ln["text"]):
                ln["role"] = "tiet"
    if seen != len(starts):
        raise SystemExit(f"{side}: {seen}/{len(starts)} story starts found in the stream")


def _assign_sections(stream: list[dict], report: dict, starts=None) -> None:
    if starts:
        cur, sections = None, []
        for ln in stream:
            if ln.get("marker_sec"):
                cur = ln["marker_sec"]
                sections.append(cur)
            if ln["role"] == "tiet":
                continue
            if ln["role"] in ("body", "verse", "title", "phien_am", "connective"):
                if cur is None:
                    _drop(ln, "before_first_section")
                else:
                    ln["sec"] = cur
        report["sections"] = sections
        return
    hoi = tiet = None
    sections = []
    for ln in stream:
        if ln["role"] == "hoi":
            hoi, tiet = _marker_num(ln), None
        elif ln["role"] == "tiet":
            tiet = _marker_num(ln)
            sections.append(f"{hoi}.{tiet}")
        elif ln["role"] in ("body", "verse", "title", "phien_am", "connective"):
            if hoi is None or tiet is None:
                _drop(ln, "before_first_section")
            else:
                ln["sec"] = f"{hoi}.{tiet}"
    report["sections"] = sections
