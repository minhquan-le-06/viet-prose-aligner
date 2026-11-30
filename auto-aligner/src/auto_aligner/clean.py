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
FOOTNOTE_START = re.compile(r"^(?:\d{1,2}\.\s|\((?:\d{1,2}|I{1,3}|l)\)\.?\s?\S)")  # "1. " (Hoan Châu Ký) or "(1) " (Kiến Văn Lục)
FOOTNOTE_PAREN = re.compile(r"^\((?:\d{1,2}|I{1,3}|l)\)")
INLINE_MARK = re.compile(r"\((?:\d{1,2}|I{1,3}|l)\)")
FOOTNOTE_GAP_FACTOR = 1.8  # a gap this many line pitches wide, below a "(n)" marker, starts an unmarked footnote
NGHIA_LA = re.compile(r"^Nghĩa là\s*:$")
VI_SENT_END = re.compile(r"[.!?…][”\"’)]*$")

HOI_ZH = re.compile(r"^第([一二三四])回$")
TIET_ZH = re.compile(r"^第([一二三四])節")
# page numbers of the printed collection that the OCR read into the text: (二八七), (三三七。)
ZH_CJK = re.compile(r"[㐀-鿿豈-﫿]")
# 蘭池 (the commentator) opens a 外史氏曰-style comment: 蘭池漁者曰 / 客有問蘭池釣叟曰 ...
ZH_COMMENT_START = re.compile(r"^(?:客[有問]\S{0,3})?蘭池")
VI_COMMENT_MARK = re.compile(r"(?i)l[ờo]i\s*b[àa]n|lan[\s.\-]*tr[ìi]|tác[\s\-]*giả")
ZH_PAGE_NO = re.compile(r"[(（][〇一二三四五六七八九十百]+。?[)）]")

# OCR junk on the Hán side: bare page numbers (二八五) and the scan watermark 好學 / 近平知 / PDG
# story mode: scan running heads "(見聞録)" and volume lines "卷之一"
ZH_RUNNING = re.compile(r"^[(（]?見聞[録錄][。.]?[)）]?$")
ZH_VOLUME = re.compile(r"^卷之[一二三四五六七八九十]$")
# Việt story mode: running title "ÔNG PHẠM-VIÊN 19", "KIẾN-VĂN-LỤC", and lines that are only Chinese characters
VI_RUNNING = re.compile(r"^(?:KIẾN\s?-?\s?VĂN\s?-?\s?LỤC|[A-ZĐÀ-Ỵ][A-ZĐÀ-Ỵ\s,.’'()\-]+\s+\d{1,3})$")
VI_LABEL = re.compile(r"^[A-ZĐÀ-Ỵ][A-ZĐÀ-Ỵ\s\-’',.]+:?$|^[A-ZĐÀ-Ỵ][A-ZĐÀ-Ỵ\s\-’',.]*\s(?:I{1,3}|Ⅱ):?$")
VI_HAN_ONLY = re.compile(r"^[一-鿿㐀-䶿\s，。、]+$")
ZH_NUM_LINE = re.compile(r"^[〇一二三四五六七八九十百]{1,4}$")
ZH_WATERMARK = re.compile(r"好[學覺]|近[乎平]知|PDG|PD|[ 　]")
ZH_WATERMARK_WORDS = ("好學", "好覺", "近乎知", "近平知", "PDG")
# unterminated units: a date line (永定元年月日 / 崇康十一年 + 月 + 日 on separate lines) and closing formulas
ZH_DATE = re.compile(r"^(?:[一-鿿]{1,6}年)?(?:閏?[〇一二三四五六七八九十]{0,3}月)?(?:[初〇一二三四五六七八九十]{0,3}日)?。?$")
ZH_DATE_TAIL = re.compile(r"^(?:閏?[〇一二三四五六七八九十]{0,3}月)?(?:[初〇一二三四五六七八九十]{0,3}日)?。?$")
ZH_CLOSING = re.compile(r"(?:[茲兹]書|[茲兹]詞|謹表|謹啟|謹啓)。?$")

COLUMN_TOL = 60        # px: Hán lines whose left edges differ by less are in the same column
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


def _layout_rows(raw: list[dict], layout: dict, side: str) -> list[dict]:
    """Per-line corrections a `layout` declares, applied to the OCR rows (copies) before cleaning:
    `zh_drop_narrow` drops Hán columns thinner than that (marginal handwriting); `zh_columns` {page: [idx]}
    are text columns labelled out of the body, listed in reading order, which come before the page's other lines."""
    narrow = layout.get("zh_drop_narrow") if side == "zh" else None
    columns = layout.get("zh_columns", {}) if side == "zh" else {}
    verse = layout.get("zh_verse", {}) if side == "zh" else {}
    body = layout.get("zh_body", {}) if side == "zh" else {}
    strip = layout.get("zh_strip") if side == "zh" else None
    rows = []
    for r in raw:
        r = dict(r)
        if strip:
            r["text"] = re.sub(strip, "", r["text"])
        if r["idx"] in verse.get(r["page"], []) and r["text"][-1:] not in "。！？":
            r["text"] += "。"  # a verse line ends there; the unreviewed column lost its mark
        if any(r["idx"] in m.get(r["page"], []) for m in (columns, verse, body)):
            r["kind"] = "body"
        elif narrow and r["kind"] == "body" and r.get("box") and r["box"][2] - r["box"][0] < narrow:
            r["kind"] = "noise"
        rows.append(r)
    for page, order in columns.items():
        at = next(k for k, r in enumerate(rows) if r["page"] == page)
        moved = [next(r for r in rows if (r["page"], r["idx"]) == (page, i)) for i in order]
        rows = [r for r in rows if r not in moved]
        rows[at:at] = moved
    for page in verse:  # the page's text lines again: columns right to left, each column top to bottom
        at = [k for k, r in enumerate(rows) if r["page"] == page and r["kind"] == "body" and r.get("box")]
        for k, r in zip(at, _column_order([rows[k] for k in at])):
            rows[k] = r
    return rows


def _column_order(rows: list[dict]) -> list[dict]:
    cols: list[list[dict]] = []
    for r in sorted(rows, key=lambda r: -r["box"][0]):
        if cols and cols[-1][-1]["box"][0] - r["box"][0] < COLUMN_TOL:
            cols[-1].append(r)
        else:
            cols.append([r])
    return [r for c in cols for r in sorted(c, key=lambda r: r["box"][1])]


def _in(ranges, ln: dict) -> bool:
    return any(a <= (ln["page"], ln["idx"]) <= b for a, b in ranges)


def _vi_layout(live: list[dict], layout: dict, report: dict) -> None:
    """The explicit per-line lists of a `layout`: markup and glued fragments cut, labels / signatures dropped,
    phiên âm and verse translation given their own role (kept in 01_lines, not aligned)."""
    strip, labels = layout.get("vi_strip"), layout.get("vi_labels")
    trim, drop = layout.get("vi_trim", {}), set(layout.get("vi_drop", []))
    for ln in live:
        key = (ln["page"], ln["idx"])
        if strip:
            ln["text"] = re.sub(strip, "", ln["text"]).strip()
        if key in trim:
            ln["text"], n = re.subn(trim[key], "", ln["text"])
            if not n:
                raise SystemExit(f"vi_trim does not match at {key}: {ln['text']}")
        if not ln["text"]:
            _drop(ln, "empty")
        elif key in drop:
            _drop(ln, "listed")
        elif labels and re.match(labels, ln["text"]):
            _drop(ln, "label")
    for role, ranges in layout.get("vi_ranges", {}).items():
        for rng in ranges:
            block = [ln for ln in live if ln["role"] is None and _in([rng], ln)]
            for ln in block:
                ln["role"] = role
            if block:
                report[role].append((block[0]["page"], len(block), " / ".join(l["text"] for l in block)[:80]))


def _drop(line: dict, reason: str) -> None:
    line["role"], line["reason"] = "drop", reason


def _by_page(lines: list[dict]) -> dict[int, list[dict]]:
    pages: dict[int, list[dict]] = {}
    for ln in lines:
        pages.setdefault(ln["page"], []).append(ln)
    return pages


# ---------------------------------------------------------------- Việt

def _vi_footnote_zones(lines: list[dict], story: bool = False) -> list[dict]:
    """Footnotes the OCR labelled `body`: from a numbered line ("1. ...") that follows a gap,
    or after which only footnotes remain, to the end of the page. Returns the zone starts."""
    starts = []
    for rows in _by_page(lines).values():
        prev = None
        for k, ln in enumerate(rows):
            if ln["kind"] == "body" and FOOTNOTE_START.match(ln["text"]):
                gap = ln["box"][1] - prev["box"][3] if prev and ln["box"] and prev["box"] else 0
                rest = {r["kind"] for r in rows[k + 1:]}
                if gap >= FOOTNOTE_GAP or rest <= {"footnote", "page_no", "header"} or FOOTNOTE_PAREN.match(ln["text"]):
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
            if story and _marker_gap_zone(rows, starts):
                continue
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


def _marker_gap_zone(rows: list[dict], starts: list) -> bool:
    """Kiến Văn Lục: a page that cites a footnote "(1)" in its text but whose footnote starts unnumbered
    (the number glued onto the text line above, or lost): the first line after a gap wider than
    FOOTNOTE_GAP_FACTOR line pitches, below the cited line, begins the footnote zone."""
    body = [r for r in rows if r["kind"] == "body" and r["role"] is None and r["box"]]
    if len(body) < 3:
        return False
    pitches = sorted(b["box"][1] - a["box"][1] for a, b in zip(body, body[1:]))
    pitch = pitches[len(pitches) // 2]
    cited = next((i for i, r in enumerate(body) if INLINE_MARK.search(r["text"])), None)
    if cited is None or pitch <= 0:
        return False
    for i in range(cited + 1, len(body)):
        if body[i]["box"][1] - body[i - 1]["box"][1] > FOOTNOTE_GAP_FACTOR * pitch:
            starts.append(body[i])
            for r in body[i:]:
                _drop(r, "footnote_zone")
            return True
    return False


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


def _mark_titles(stream: list[dict], titles: dict, inline: tuple = ()) -> None:
    """Books with a `layout`: the listed title lines open a section and form one unit of their own."""
    at = {tuple(k): (sid, n) for sid, keys in titles.items() for n, k in enumerate(keys)}
    seen = set()
    for ln in stream:
        hit = at.get((ln["page"], ln["idx"]))
        if hit:
            sid, n = hit
            seen.add((ln["page"], ln["idx"]))
            if (ln["page"], ln["idx"]) not in inline:  # inline: the title is glued to running text
                ln["alone"] = "heading_cont" if n else "heading"
            ln["para"] = not n
            if not n:
                ln["marker_sec"] = sid
    if seen != set(at):
        raise SystemExit(f"title lines not found: {sorted(set(at) - seen)}")


def clean_vi(raw: list[dict], pages: tuple[int, int], starts=None, layout=None) -> tuple[list[dict], dict]:
    lines = [_base(r, "vi") for r in raw]
    lo, hi = pages
    for ln in lines:
        if not lo <= ln["page"] <= hi:
            _drop(ln, "outside_pages")
        elif ln["kind"] in ("footnote", "header", "page_no", "noise"):
            _drop(ln, ln["kind"])
        elif not ln["text"]:
            _drop(ln, "empty")
        elif ln["text"] == "HẾT":
            _drop(ln, "end_mark")
    live = [ln for ln in lines if ln["role"] is None]
    if layout:  # reviewed labels: only the listed zones, no guessing
        fn_starts = []
        zones = dict(layout.get("vi_footnotes", []))
        sign = re.compile(layout["vi_signature"]) if layout.get("vi_signature") else None
        for ln in live:
            if ln["page"] in zones and ln["idx"] >= zones[ln["page"]]:
                if ln["idx"] == zones[ln["page"]]:
                    fn_starts.append(ln)
                _drop(ln, "footnote_zone")
            elif sign and len(ln["text"]) < 60 and sign.search(ln["text"]):
                _drop(ln, "signature")
    else:
        fn_starts = _vi_footnote_zones(live, story=bool(starts))
    stream = [ln for ln in live if ln["role"] is None]

    # structure markers; other `heading` lines are body text the OCR mislabelled
    fixes: list = []
    if starts:  # story mode (Kiến Văn Lục)
        _vi_story_cleanup(stream, fixes, starts)
        stream = [ln for ln in stream if ln["role"] is None]
        _mark_starts(stream, starts, "vi")
    for ln in stream:
        if starts or layout:
            break
        if HOI_VI.match(ln["text"]):
            ln["role"] = "hoi"
        elif TIET_VI.match(ln["text"]):
            ln["role"] = "tiet"

    report = {"footnote_zones": [(l["page"], l["idx"], l["text"][:50]) for l in fn_starts],
              "titles": [], "phien_am": [], "dich_tho": [], "warnings": [], "fixes": fixes}
    if layout:
        _vi_layout(stream, layout, report)
        stream = [ln for ln in stream if ln["role"] != "drop"]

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
    if starts:
        _vi_story_after(stream, fixes)
    if layout:
        _mark_titles(stream, layout["titles"]["vi"])
        if layout.get("vi_headings_alone"):
            for ln in stream:
                if ln["kind"] == "heading" and ln["role"] in ("body", "verse") and not ln["alone"]:
                    ln["alone"] = "heading"
    _assign_sections(stream, report, starts or layout)
    return lines, report


# ---------------------------------------------------------------- Hán

def clean_zh(raw: list[dict], pages: tuple[int, int], starts=None, layout=None) -> tuple[list[dict], dict]:
    if layout:
        raw = _layout_rows(raw, layout, "zh")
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
            elif layout and _in(layout.get("zh_exclude", []), ln):
                _drop(ln, "no_vi")
            elif layout and (ln["page"], ln["idx"]) in layout.get("zh_drop", []):
                _drop(ln, "listed")
            elif cut_x is not None and ln["box"] and ln["box"][0] <= cut_x:
                _drop(ln, "jiaokanji")
            elif ln["kind"] in ("noise", "header", "page_no"):
                _drop(ln, ln["kind"])
            elif starts and (ZH_RUNNING.match(ln["text"]) or ZH_VOLUME.match(ln["text"])):
                _drop(ln, "running_head")
                report["running_heads"] += 1
            elif not ln["text"]:
                _drop(ln, "empty")
            elif not ZH_CJK.search(ln["text"]):  # "(I。)" footnote marks, stray digits / Latin letters / punctuation
                _drop(ln, "no_cjk")
            elif ln["kind"] == "body" and ZH_NUM_LINE.match(ln["text"]):
                _drop(ln, "ocr_page_no")
                report["junk"]["page_no"].append((ln["page"], ln["idx"], ln["text"]))
            elif not layout and _is_watermark(ln, report):  # reviewed books: 好學 is real text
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
    report["fixes"] = []
    if starts:
        from .kvl_fix import fix_zh_text
        for ln in stream:
            ln["text"] = fix_zh_text(ln["text"], report["fixes"], (ln["page"], ln["idx"]))
        _mark_starts(stream, starts, "zh")
    if layout:
        _mark_titles(stream, layout["titles"]["zh"], layout.get("zh_inline_titles", ()))
    _mark_alone(stream, report)
    _assign_sections(stream, report, starts or layout)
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


def _vi_story_cleanup(stream: list[dict], fixes: list, starts) -> None:
    from .kvl_fix import fix_vi_text
    for ln in stream:
        t = ln["text"]
        if ln["kind"] != "heading" and VI_RUNNING.match(t) and not re.match(r"^\d+\.", t):
            _drop(ln, "running_head")
        elif VI_HAN_ONLY.match(t):
            _drop(ln, "han_only")  # the Chinese original of a quoted poem line, printed on its own line
        elif re.fullmatch(r"\d{1,3}", t):
            _drop(ln, "ocr_page_no")  # page number the OCR read as text
        elif re.fullmatch(r"I{1,3}|Ⅱ", t):
            _drop(ln, "roman_sub")  # "II" under "HỒ CÓ NGHĨA II"
        else:
            ln["text"] = fix_vi_text(t, fixes, (ln["page"], ln["idx"]))
    keep = {tuple(x) for x in starts}
    for ln in stream:
        if ln["role"] is None and ln["kind"] == "heading" and VI_LABEL.match(ln["text"])                 and (ln["page"], ln["idx"]) not in keep and not re.match(r"^(\d+|I+|Ⅱ)\.", ln["text"]):
            ln["role"], ln["reason"] = "title", "label"  # GIẢI NGHĨA:, DIỄN DỊCH, LỜI BÀN CỦA ..., HỒ CÓ NGHĨA II


def _vi_story_after(stream: list[dict], fixes: list) -> None:
    """After roles are known: a bracketed subtitle under a story title is a title; a paragraph mark on the first
    line of a page is dropped when the previous page's last line did not end a sentence; a phrase repeated
    across a line break is cut."""
    from .kvl_fix import dedup_break
    prev = None
    for k, ln in enumerate(stream):
        if ln["role"] == "tiet" and k + 1 < len(stream):
            nxt = stream[k + 1]
            if nxt["role"] in ("body", "verse") and re.fullmatch(r"\([^()]{1,40}\)", nxt["text"]):
                nxt["role"], nxt["reason"] = "title", "subtitle"
        if ln["role"] in ("body", "verse"):
            if prev is not None and ln["sec"] is None and ln["page"] != prev["page"] and ln["para"]                     and not VI_SENT_END.search(prev["text"]):
                ln["para"] = False
            if prev is not None and ln["page"] == prev["page"] and not ln["para"]:
                ln["text"] = dedup_break(prev["text"], ln["text"], fixes, (ln["page"], ln["idx"]))
            prev = ln
        else:
            prev = None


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
            if ln["role"] in ("body", "verse", "title", "phien_am", "connective", "dich_tho"):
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


def mark_untranslated_comments(zh_lines: list[dict], vi_lines: list[dict], zh_starts, vi_starts) -> dict:
    """Stories mode: the Hán edition ends many stories with a comment by 蘭池 that the Việt edition sometimes
    leaves out. For a story whose Việt side has no trace of it (no "LỜI BÀN" label, no Lan-Trì / tác-giả)
    set `untranslated` on its Hán lines from the comment's first line to the end of the story; align then
    locks those sentences as 1-0 at the end of the section. Returns {sec: (page, idx) of the first line}."""
    import bisect
    from .books import story_ids
    if not (zh_starts and vi_starts):
        return {}
    ids = story_ids(len(zh_starts))

    def sec_of(page, idx, starts):
        k = bisect.bisect_right([tuple(x) for x in starts], (page, idx)) - 1
        return ids[k] if k >= 0 else None

    has_vi = set()
    for ln in vi_lines:  # every Việt line, whatever its role: the label is a dropped title line
        if VI_COMMENT_MARK.search(ln["text"]):
            sec = sec_of(ln["page"], ln["idx"], vi_starts)
            if sec:
                has_vi.add(sec)
    first, flagged = {}, {}
    stream = [ln for ln in zh_lines if ln["role"] == "body" and ln.get("sec")]
    for ln in stream:
        sec = ln["sec"]
        if sec in has_vi:
            continue
        if sec not in first and ZH_COMMENT_START.match(ln["text"].strip()):
            first[sec] = (ln["page"], ln["idx"])
        if sec in first:
            ln["untranslated"] = True
            flagged.setdefault(sec, []).append((ln["page"], ln["idx"]))
    return first
