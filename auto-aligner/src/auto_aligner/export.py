"""export: aligned rows -> <MA>_parallel.tsv / .xlsx, clean texts, REPORT.md (+ self-checks).

Per section: if the review dir has `<sec>.json` (written by human-labelling) its saved beads are used, with the
review overlay (`edits`, atom `splits`) applied to the text; 02_units is never rewritten. Otherwise the
06_triage rows are used (05_align when there is no triage). Reads the review JSONs directly, no import from
human-labelling.
"""
from __future__ import annotations

import io
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

from .io import read_jsonl

HEAD = ("Hán", "Việt")
SHEET_ROWS, SHEET_STAT = "DONG_HANG", "THONG_KE"
_CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_WS = re.compile(r"[\t\r\n]+")


def sec_key(s: str) -> list[int]:
    return [int(x) for x in s.split(".")]


def clean_cell(t: str) -> str:
    """No tab / newline / control chars; single-line text with no leading or trailing blanks."""
    return re.sub(r" {2,}", " ", _WS.sub(" ", _CTRL.sub("", t))).strip()


def join_side(side: str, texts: list[str]) -> str:
    texts = [clean_cell(t) for t in texts]
    return ("" if side == "zh" else " ").join(t for t in texts if t)


# ---------------------------------------------------------------- collecting rows

def collect(work: Path, review: Path | None) -> tuple[list[dict], dict]:
    """-> (rows, info). A row: sec, zh/vi (atom ids), zh_text/vi_text, type, source, tag, edited."""
    units = {u["id"]: u for u in read_jsonl(work / "02_units.jsonl")}
    order: dict[str, dict[str, list[str]]] = {}
    for u in units.values():
        order.setdefault(u["sec"], {"zh": [], "vi": []})[u["side"]].append(u["id"])
    tri_p = work / "06_triage.jsonl"
    base = read_jsonl(tri_p) if tri_p.exists() else read_jsonl(work / "05_align.jsonl")
    base_src = "triage" if tri_p.exists() else "align"
    by_sec: dict[str, list[dict]] = {}
    for r in base:
        by_sec.setdefault(r["sec"], []).append(r)

    def status_of(r: dict) -> str:
        return r.get("status") or ("auto" if r.get("posterior", 0) >= 0.9 else "human")

    rows, info = [], {"reviewed": [], "partial": [], "unreviewed": [], "base": base_src, "tags": Counter(),
                      "edited_atoms": 0, "splits": 0, "order": order, "units": units, "junk": [], "covered": []}
    for sec in sorted(order, key=sec_key):
        rp = (review / f"{sec}.json") if review else None
        if rp and rp.exists():
            st = json.loads(rp.read_text(encoding="utf-8"))
            edits = st.get("edits", {})
            info["edited_atoms"] += len(edits)
            info["splits"] += len(st.get("splits", []))
            (info["reviewed"] if st.get("reviewed") else info["partial"]).append(sec)
            tri = {(tuple(r["zh"]), tuple(r["vi"])): status_of(r) for r in by_sec.get(sec, [])}
            for lk in st.get("locks", []):
                if lk.get("tag"):
                    info["tags"][lk["tag"]] += 1
            for b in st["beads"]:
                if st.get("reviewed") or b.get("locked"):
                    src = "reviewed"
                else:
                    src = tri.get((tuple(b["zh"]), tuple(b["vi"])), "auto" if b.get("posterior", 0) >= 0.9 else "human")
                r = _row(sec, b["zh"], b["vi"], units, edits, src, b.get("tag"), edits)
                r["summary"] = bool(b.get("summary"))  # "Việt tóm lược": Han rows the Viet merged into one sentence
                # junk rows (Del in the review UI) are left out of the corpus but still cover their units
                (info["junk"] if b.get("junk") else rows).append(r)
                info["covered"].append(r)
        else:
            info["unreviewed"].append(sec)
            for r in by_sec.get(sec, []):
                rows.append(_row(sec, r["zh"], r["vi"], units, {}, status_of(r), None, {}))
                info["covered"].append(rows[-1])
    return rows, info


def _row(sec, zh, vi, units, edits, source, tag, ed) -> dict:
    def text(uid):
        return edits[uid] if uid in edits else units[uid]["text"]
    return {"sec": sec, "zh": list(zh), "vi": list(vi), "type": f"{len(zh)}-{len(vi)}", "source": source,
            "tag": tag, "edited": any(x in ed for x in zh + vi),
            "zh_text": join_side("zh", [text(x) for x in zh]), "vi_text": join_side("vi", [text(x) for x in vi]),
            "zh_parts": [clean_cell(text(x)) for x in zh], "vi_parts": [clean_cell(text(x)) for x in vi]}


# ---------------------------------------------------------------- writers

def write_tsv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        for r in rows:
            f.write(f"{r['zh_text']}\t{r['vi_text']}\n")


def _col(n: int) -> str:
    s = ""
    n += 1
    while n:
        n, k = divmod(n - 1, 26)
        s = chr(65 + k) + s
    return s


def _sheet_xml(table: list[list]) -> str:
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
           '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>']
    for r, line in enumerate(table, 1):
        out.append(f'<row r="{r}">')
        for c, v in enumerate(line):
            ref = f"{_col(c)}{r}"
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                out.append(f'<c r="{ref}"><v>{v}</v></c>')
            else:
                out.append(f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{escape(str(v))}</t></is></c>')
        out.append("</row>")
    out.append("</sheetData></worksheet>")
    return "".join(out)


def write_xlsx(path: Path, sheets: list[tuple[str, list[list]]]) -> None:
    """Minimal xlsx (stdlib only): text as inline strings, numbers as numbers, no merged cells, no formulas."""
    path.parent.mkdir(parents=True, exist_ok=True)
    ns = "http://schemas.openxmlformats.org/"
    n = len(sheets)
    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
          + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                    for i in range(1, n + 1)) + "</Types>")
    root_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                 f'<Relationship Id="rId1" Type="{ns}officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
    wb = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          f'<workbook xmlns="{ns}spreadsheetml/2006/main" xmlns:r="{ns}officeDocument/2006/relationships"><sheets>'
          + "".join(f'<sheet name="{escape(nm)}" sheetId="{i}" r:id="rId{i}"/>' for i, (nm, _) in enumerate(sheets, 1))
          + "</sheets></workbook>")
    wb_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
               + "".join(f'<Relationship Id="rId{i}" Type="{ns}officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
                         for i in range(1, n + 1)) + "</Relationships>")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", root_rels)
        z.writestr("xl/workbook.xml", wb)
        z.writestr("xl/_rels/workbook.xml.rels", wb_rels)
        for i, (_, table) in enumerate(sheets, 1):
            z.writestr(f"xl/worksheets/sheet{i}.xml", _sheet_xml(table))


def read_xlsx(path: Path) -> dict[str, list[list[str]]]:
    """Read back what write_xlsx wrote (used by the self-check): {sheet: [[cell text, ...], ...]}."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    import xml.etree.ElementTree as ET
    out = {}
    with zipfile.ZipFile(path) as z:
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        for i, sh in enumerate(wb.find("m:sheets", ns), 1):
            root = ET.fromstring(z.read(f"xl/worksheets/sheet{i}.xml"))
            if root.find("m:mergeCells", ns) is not None:
                raise ValueError("merged cells found")
            table = []
            for row in root.iter("{%s}row" % ns["m"]):
                cells = []
                for c in row:
                    if c.find("m:f", ns) is not None:
                        raise ValueError("formula found")
                    t = c.find("m:is/m:t", ns)
                    cells.append(t.text or "" if t is not None else (c.findtext("m:v", "", ns)))
                table.append(cells)
            out[sh.get("name")] = table
    return out


# ---------------------------------------------------------------- checks

def check(rows: list[dict], info: dict, tsv: Path, xlsx: Path) -> list[str]:
    """Self-checks. Returns the list of failures (empty = all good)."""
    bad = []
    lines = tsv.read_text(encoding="utf-8").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if len(lines) != len(rows):
        bad.append(f"TSV has {len(lines)} lines for {len(rows)} rows (newline inside a cell?)")
    for k, ln in enumerate(lines, 1):
        if ln.count("\t") != 1:
            bad.append(f"TSV line {k}: {ln.count(chr(9))} tabs (need exactly 1)")
            if len(bad) > 20:
                break
    try:
        sheets = read_xlsx(xlsx)
        x = sheets.get(SHEET_ROWS)
        if x is None or SHEET_STAT not in sheets:
            bad.append(f"xlsx must have sheets {SHEET_ROWS} and {SHEET_STAT}, has {list(sheets)}")
        else:
            if tuple(x[0]) != HEAD:
                bad.append(f"xlsx header {x[0]} != {list(HEAD)}")
            xt = [tuple(r + [""] * (2 - len(r))) for r in x[1:]]
            tt = [tuple(ln.split("\t")) for ln in lines]
            if xt != tt:
                n = next((i for i, (p, q) in enumerate(zip(xt, tt)) if p != q), min(len(xt), len(tt)))
                bad.append(f"TSV != XLSX (rows {len(tt)} vs {len(xt)}; first difference at pair {n + 1})")
    except Exception as e:  # noqa: BLE001
        bad.append(f"xlsx unreadable or invalid: {e}")
    for k, r in enumerate(rows, 1):
        for side in ("zh", "vi"):
            t = r[f"{side}_text"]
            if re.search(r"[\t\n\r]", t) or t != t.strip() or "  " in t:
                bad.append(f"pair {k} {r['sec']} {side}: stray tab/newline/blank in cell")
            if t != join_side(side, r[f"{side}_parts"]):
                bad.append(f"pair {k} {r['sec']} {side}: cell is not its atoms joined ({'' if side == 'zh' else 'space'})")
    got: dict[str, dict[str, list[str]]] = {}
    keep = {id(r) for r in rows + info.get("junk", [])}  # junk rows still cover their units, in bead order
    for r in [r for r in info.get("covered", []) if id(r) in keep] or rows:
        g = got.setdefault(r["sec"], {"zh": [], "vi": []})
        g["zh"] += r["zh"]
        g["vi"] += r["vi"]
    for sec, o in info["order"].items():
        for side in ("zh", "vi"):
            have = got.get(sec, {}).get(side, [])
            roots = [_root_id(x, info["units"]) for x in have]
            dedup = [x for i, x in enumerate(roots) if i == 0 or x != roots[i - 1]]  # atom split parts share a root
            if dedup != o[side]:
                miss = set(o[side]) - set(dedup)
                extra = len(dedup) - len(set(dedup))
                bad.append(f"section {sec} {side}: source units not covered exactly once in order "
                           f"({len(miss)} missing, {extra} repeated, {len(dedup)}/{len(o[side])})")
    return bad


def _root_id(uid: str, units: dict) -> str:
    """vi1.1-0007a -> vi1.1-0007 (repeat the strip for nested splits)."""
    while uid not in units and uid and uid[-1].isalpha():
        uid = uid[:-1]
    return uid


# ---------------------------------------------------------------- report

def stats(rows: list[dict], info: dict) -> dict:
    n = len(rows)
    types = Counter(r["type"] for r in rows)
    src = Counter(r["source"] for r in rows)
    per_sec: dict[str, Counter] = {}
    for r in rows:
        per_sec.setdefault(r["sec"], Counter())[r["source"]] += 1
    return {"pairs": n, "types": types, "source": src, "per_sec": per_sec,
            "empty_side": sum(1 for r in rows if (not r["zh_text"] or not r["vi_text"]) and not r.get("summary")),
            "summary": sum(1 for r in rows if r.get("summary"))}


def render_report(book: str, rows: list[dict], info: dict, st: dict, failures: list[str]) -> str:
    n = st["pairs"] or 1
    pct = lambda x: f"{x} ({x / n:.1%})"  # noqa: E731
    out = [f"# Export {book}", "",
           "> **Chưa có gold, chưa có audit.** Đây là bản gióng hàng tự động + người rà soát một phần; "
           "chưa có tập vàng kiểm chứng độc lập và chưa đo sai số (calibration/audit). Đừng coi các cặp là đã kiểm định.", ""]
    out += ["## Kiểm tra tự động", *(["- Tất cả đạt."] if not failures else
                                      ["- **THẤT BẠI** (xem bên dưới):", *(f"  - {f}" for f in failures)]), ""]
    out += ["## Số liệu", "", f"- Số cặp: **{st['pairs']}**", f"- Cặp có một vế rỗng (1-0/0-1, không tính hàng Việt tóm lược): {st['empty_side']}",
            f"- Hàng nhãn \"Việt tóm lược\" (bản Việt gộp nhiều câu Hán; hợp lệ, giữ nguyên trong TSV/XLSX): {st['summary']}",
            f"- Nguồn dòng chưa review: `{info['base']}`", "", "### Loại bead", "", "| Loại | Số | Tỉ lệ |", "|---|---:|---:|"]
    out += [f"| {t} | {c} | {c / n:.1%} |" for t, c in sorted(st["types"].items(), key=lambda x: (-x[1], x[0]))]
    out += ["", "### Nguồn dòng", "", "| Nguồn | Số | Tỉ lệ |", "|---|---:|---:|"]
    labels = {"reviewed": "reviewed (người đã duyệt/sửa)", "auto": "auto (HMM, posterior cao)",
              "llm": "llm (LLM xác nhận)", "human": "human (chưa ai xem, cần người)"}
    for k in ("reviewed", "auto", "llm", "human"):
        out.append(f"| {labels[k]} | {st['source'].get(k, 0)} | {st['source'].get(k, 0) / n:.1%} |")
    out += ["", "### Tiết", "",
            f"- Đã review xong (`F`): {', '.join(info['reviewed']) or '(không có)'}",
            f"- Đang review dở: {', '.join(info['partial']) or '(không có)'}",
            f"- Chưa review: {', '.join(info['unreviewed']) or '(không có)'}", "",
            "| Tiết | Cặp | reviewed | auto | llm | human |", "|---|---:|---:|---:|---:|---:|"]
    for sec in sorted(st["per_sec"], key=sec_key):
        c = st["per_sec"][sec]
        out.append(f"| {sec} | {sum(c.values())} | {c['reviewed']} | {c['auto']} | {c['llm']} | {c['human']} |")
    out += ["", "### Nhãn lỗi (từ các khoá trong file review)", ""]
    out += [f"- {t}: {c}" for t, c in sorted(info["tags"].items())] or ["- (chưa có nhãn)"]
    out += ["", f"Văn bản đã sửa tay: {info['edited_atoms']} đơn vị; tách đơn vị: {info['splits']}.",
            f"Hàng đánh dấu rác (bỏ khỏi TSV/XLSX): {len(info.get('junk', []))}.", ""]
    return "\n".join(out)


def stat_table(book: str, st: dict, info: dict) -> list[list]:
    t = [["Chỉ số", "Giá trị"], ["Sách", book], ["Số cặp", st["pairs"]], ["Cặp có vế rỗng", st["empty_side"]], ["Hàng Việt tóm lược", st["summary"]]]
    t += [[f"Loại {k}", v] for k, v in sorted(st["types"].items())]
    t += [[f"Nguồn {k}", st["source"].get(k, 0)] for k in ("reviewed", "auto", "llm", "human")]
    t += [["Tiết đã review", ", ".join(info["reviewed"])], ["Ghi chú", "Chưa có gold, chưa có audit"]]
    return t


# ---------------------------------------------------------------- entry point

def run(book: str, work: Path, review: Path | None, out: Path) -> tuple[Path, list[str]]:
    from . import poetry
    if poetry.is_poem_work(work):  # four columns, one row per Hán verse line
        return poetry.export(book, work, review, out)
    rows, info = collect(work, review)
    tsv, xlsx = out / f"{book}_parallel.tsv", out / f"{book}_parallel.xlsx"
    write_tsv(tsv, rows)
    st = stats(rows, info)
    write_xlsx(xlsx, [(SHEET_ROWS, [list(HEAD)] + [[r["zh_text"], r["vi_text"]] for r in rows]),
                      (SHEET_STAT, stat_table(book, st, info))])
    text = out / "03_text_sach"
    text.mkdir(parents=True, exist_ok=True)
    ids = {s: [] for s in ("zh", "vi")}
    for r in rows:
        for s in ("zh", "vi"):
            ids[s] += [(r[f"{s}_parts"][k]) for k in range(len(r[f"{s}_parts"]))]
    (text / "han.txt").write_text("".join(t + "\n" for t in ids["zh"] if t), encoding="utf-8")
    (text / "viet.txt").write_text("".join(t + "\n" for t in ids["vi"] if t), encoding="utf-8")
    failures = check(rows, info, tsv, xlsx)
    (out / "REPORT.md").write_text(render_report(book, rows, info, st, failures), encoding="utf-8")
    return out, failures
