"""Compare the PDF text layer with the reviewed Vietnamese text (VPR_01, VPR_03).

Read-only on the deliverable; writes xlsx lists, review pages and a metrics report.

  python textlayer_diff.py run   [--deliver DIR] [--out DIR]
  python textlayer_diff.py score DIR/VPR_01_mau.csv ...   # after humans judged the sample
"""
from __future__ import annotations

import argparse
import base64
import collections
import csv
import difflib
import functools
import html
import itertools
import json
import math
import random
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from auto_aligner.hanviet import syl_key  # noqa: E402

BOOKS = {"VPR_01": "kien-van-luc_viet.pdf", "VPR_03": "tbung_viet.pdf"}
WORD = re.compile(r"\d+|[^\W\d_]+")
FULL = re.compile(r"\d+|[^\W\d_]+|[^\w\s]|_")
PUNCT = str.maketrans({"“": '"', "”": '"', "«": '"', "»": '"', "‘": "'", "’": "'", "–": "-", "—": "-"})
GROUPS = {
    "A": "lớp chữ = OCR thô, khác bản cuối (người sửa khác hai máy)",
    "B": "bản cuối = OCR thô, khác lớp chữ",
    "C": "ba bản khác nhau",
}
CLASSES = {"dau": "dấu/thanh", "chu": "chữ cái", "so": "số", "tach": "tách/ghép âm tiết",
           "nhieu": "cụm từ", "thieu": "lớp chữ thiếu", "thua": "lớp chữ thừa"}
MAX_SPAN = 4  # longer unmatched runs count as coverage gaps, not errors


def nfc(s):
    return unicodedata.normalize("NFC", s)


def toks(s):
    return WORD.findall(nfc(s))


def bare(w):
    d = unicodedata.normalize("NFD", w.lower())
    return "".join(c for c in d if not unicodedata.combining(c)).replace("đ", "d")


def lev(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


@functools.lru_cache(maxsize=None)
def sub_cost(x, y):
    if syl_key(x) == syl_key(y):
        return 0.0
    return 0.2 + 0.8 * min(1.0, lev(x.lower(), y.lower()) / max(len(x), len(y)))


def locate(a, b):
    """Align all of `a` to the closest stretch of `b` (free ends in `b`).

    Line by line, because reviewers reordered some lines relative to the printed page.
    Returns [(i, j)] with None for a word that has no partner, and the cost per word of `a`.
    """
    m, n = len(a), len(b)
    D = [[0.0] * (n + 1)]
    for i in range(1, m + 1):
        row, prev, x = [float(i)] + [0.0] * n, D[-1], a[i - 1]
        for j in range(1, n + 1):
            row[j] = min(prev[j - 1] + sub_cost(x, b[j - 1]), prev[j] + 1, row[j - 1] + 1)
        D.append(row)
    i, j = m, min(range(n + 1), key=D[m].__getitem__)
    cost, path = D[m][j] / max(1, m), []
    while i > 0:
        if j > 0 and abs(D[i][j] - D[i - 1][j - 1] - sub_cost(a[i - 1], b[j - 1])) < 1e-9:
            i, j = i - 1, j - 1
            path.append((i, j))
        elif abs(D[i][j] - D[i - 1][j] - 1) < 1e-9:
            i -= 1
            path.append((i, None))
        else:
            j -= 1
            path.append((None, j))
    return path[::-1], cost


def spans(a, b, path):
    """Runs of non-matching positions as (i1, i2, j1, j2); and the matched (i, j)."""
    out, same, cur, i, j = [], [], None, 0, next((q for _, q in path if q is not None), 0)
    for x, y in path:
        if x is not None and y is not None and syl_key(a[x]) == syl_key(b[y]):
            if cur:
                out.append((cur[0], i, cur[1], j))
                cur = None
            same.append((x, y))
        elif cur is None:
            cur = (i, j)
        i += x is not None
        j += y is not None
    if cur:
        out.append((cur[0], i, cur[1], j))
    return out, same


def reading(path, i1, i2):
    """Range of the other sequence aligned to a[i1:i2], including words inserted inside it."""
    at = [k for k, (x, _) in enumerate(path) if x is not None and i1 <= x < i2]
    if not at:
        return 0, 0
    lo, hi = at[0], at[-1]
    while lo > 0 and path[lo - 1][0] is None:
        lo -= 1
    while hi + 1 < len(path) and path[hi + 1][0] is None:
        hi += 1
    js = [y for _, y in path[lo:hi + 1] if y is not None]
    return (min(js), max(js) + 1) if js else (0, 0)


# ---------------------------------------------------------------- loading

def load_final(root):
    words, lines = [], (root / "03_text_sach" / "viet.txt").read_text(encoding="utf-8-sig").splitlines()
    for n, line in enumerate(lines):
        words += [(w, n) for w in toks(line)]
    return words, lines


def load_raw(root):
    words = []
    for f in sorted((root / "02_ocr_tho" / "viet").glob("*.txt")):
        words += [(w, int(f.stem)) for w in toks(f.read_text(encoding="utf-8-sig"))]
    return words


def load_layer(doc):
    pages = {}
    for pno in range(doc.page_count):
        page = doc[pno]
        raw = [w for w in page.get_text("words") if "hopto.org" not in w[4]]
        lines = collections.defaultdict(list)
        for w in raw:
            lines[(w[5], w[6])].append(w)
        box = {k: (min(w[0] for w in v), min(w[1] for w in v), max(w[2] for w in v), max(w[3] for w in v))
               for k, v in lines.items()}
        pages[pno + 1] = [(t, (w[5], w[6]), box[(w[5], w[6])]) for w in raw for t in toks(w[4])]
    return pages


def assign_pages(final, raw):
    """Page of every final word, from its alignment with the per-page raw OCR."""
    page = [None] * len(final)
    ops = difflib.SequenceMatcher(None, [syl_key(w) for w, _ in final], [syl_key(w) for w, _ in raw],
                                  autojunk=False).get_opcodes()
    for tag, i1, i2, j1, j2 in ops:
        if j2 > j1:
            for i in range(i1, i2):
                page[i] = raw[min(j2 - 1, j1 + (i - i1))][1]
    last = raw[0][1]
    for i, p in enumerate(page):
        if p is None:
            page[i] = last
        last = page[i]
    return page


def tsv_rows(root, lines):
    path = next(p for p in (root / "04_dong_hang").glob("*_parallel.tsv") if "_tho_" not in p.name)
    cells = [(n, " ".join(toks(c)).lower()) for n, row in
             enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1) for c in row.split("\t")[1:] if c.strip()]
    out = {}

    def find(i):
        if i not in out:
            key = " ".join(toks(lines[i])).lower()
            out[i] = next((n for n, c in cells if key and (key in c or (len(c) > 20 and c in key))), "")
        return out[i]

    return find


# ---------------------------------------------------------------- comparison

def classify(a, b):
    """Return class of a final/layer difference; None = ignorable (case, tone position)."""
    if [syl_key(x) for x in a] == [syl_key(x) for x in b]:
        return None
    if not a:
        return "thua"
    if not b:
        return "thieu"
    if "".join(a).lower() == "".join(b).lower():
        return "tach"
    if len(a) != len(b):
        return "nhieu"
    if any(x.isdigit() or y.isdigit() for x, y in zip(a, b)):
        return "so"
    if all(bare(x) == bare(y) for x, y in zip(a, b)):
        return "dau"
    return "chu"


def best_page(a, pages, p):
    """(page, path, cost) on page p, or a neighbour when the line is clearly not on p."""
    best = None
    for q in (p, p - 1, p + 1):
        b = pages.get(q)
        if b:
            path, cost = locate(a, [x[0] for x in b])
            if best is None or cost < best[2]:
                best = (q, path, cost)
        if best and best[2] <= 0.2:
            break
    return best


def compare_book(book, deliver):
    import pymupdf

    root = deliver / f"CV03_{book}"
    final, lines = load_final(root)
    raw = load_raw(root)
    doc = pymupdf.open(root / "01_nguon" / "viet" / BOOKS[book])
    layer = load_layer(doc)
    raw_pages = collections.defaultdict(list)
    for w, p in raw:
        raw_pages[p].append((w,))
    fw = [w for w, _ in final]
    page_of = assign_pages(final, raw)
    row_of = tsv_rows(root, lines)

    # one segment per (line, page)
    segments = [list(g) for _, g in itertools.groupby(range(len(final)), key=lambda i: (final[i][1], page_of[i]))]

    diffs, stats = [], collections.Counter(final_words=len(final))
    page_stats = collections.defaultdict(collections.Counter)
    punct_pages = {}
    for idx in segments:
        start, a, ln = idx[0], [fw[i] for i in idx], final[idx[0]][1]
        found = best_page(a, layer, page_of[start])
        if not found or found[2] > 0.5:
            page_stats[page_of[start]]["gap"] += len(a)
            continue
        p, path, _ = found
        lay = layer[p]
        b = [x[0] for x in lay]
        ps = page_stats[p]
        hit = best_page(a, raw_pages, p)
        rpath, rw = (hit[1], [x[0] for x in raw_pages[hit[0]]]) if hit and hit[2] <= 0.5 else ([], [])
        todo, same = spans(a, b, path)
        for i, j in same:
            ps["words"] += 1
            ps["chars"] += len(a[i])
            ps["case"] += a[i] != b[j] and a[i].lower() == b[j].lower()
            ps["tonepos"] += a[i].lower() != b[j].lower()
        for i1, i2, j1, j2 in todo:
            sa, sb = a[i1:i2], b[j1:j2]
            if not sa and (all(x.isdigit() for x in sb) or len(sb) > MAX_SPAN):
                continue
            if len(sa) > MAX_SPAN or len(sb) > MAX_SPAN + 2:
                ps["gap"] += len(sa)
                continue
            ps["words"] += len(sa)
            ps["chars"] += sum(map(len, sa))
            cls = classify(sa, sb)
            if cls is None:
                continue
            ps["werr"] += max(len(sa), len(sb))
            ps["cerr"] += lev(" ".join(sa).lower(), " ".join(sb).lower())

            if sa:
                lo, hi = reading(rpath, i1, i2)
                mine, other = sa, sb
            else:  # extra layer words: widen by one word to locate the raw reading
                lo, hi = reading(rpath, max(0, i1 - 1), i1 + 1)
                mine = a[max(0, i1 - 1):i1 + 1]
                other = b[max(0, j1 - 1):j2 + 1]
            seg = rw[lo:hi]
            key = lambda t: "".join(syl_key(x) for x in t)
            if key(seg) == key(mine):
                grp = "B"
            elif sa and key(seg) == key(other):
                grp = "A"
            else:
                grp = "C"
            gi1, gi2 = start + i1, start + i2
            diffs.append({
                "page": p, "line": ln + 1, "tsv": row_of(ln), "final": " ".join(sa), "layer": " ".join(sb),
                "raw": " ".join(seg),
                "left": " ".join(fw[max(0, gi1 - 6):gi1]), "right": " ".join(fw[gi2:gi2 + 6]),
                "context": lines[ln], "cls": cls, "grp": grp, "box": lay[min(j1, len(lay) - 1)][2],
                "pos": i1 + start - min(i for i, (_, n) in enumerate(final) if n == ln), "len": i2 - i1,
            })

        # same alignment with punctuation, for the CER that includes it
        if p not in punct_pages:
            punct_pages[p] = FULL.findall(nfc(doc[p - 1].get_text()).translate(PUNCT))
        fa = FULL.findall(nfc(lines[ln]).translate(PUNCT))
        if len(WORD.findall(nfc(lines[ln]))) == len(a) and fa:  # whole line on one page
            fb = punct_pages[p]
            todo, same = spans(fa, fb, locate(fa, fb)[0])
            ps["pchars"] += sum(len(fa[i]) for i, _ in same)
            for i1, i2, j1, j2 in todo:
                if i2 - i1 <= 6 and j2 - j1 <= 8:
                    ps["pchars"] += sum(map(len, fa[i1:i2]))
                    ps["pcerr"] += lev(" ".join(fa[i1:i2]), " ".join(fb[j1:j2]))
    for ps in page_stats.values():
        stats += ps
    return diffs, stats, page_stats, doc


# ---------------------------------------------------------------- outputs

HEAD = ["id", "trang_pdf", "dong_viet_txt", "dong_tsv", "ban_cuoi", "lop_chu", "ocr_tho", "ngu_canh",
        "loai", "nhom", "uu_tien", "quyet_dinh", "ghi_chu"]


def write_xlsx(path, diffs):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font

    wb = Workbook()
    ws = wb.active
    ws.title = "LECH"
    ws.append(HEAD)
    for d in diffs:
        ws.append([d["id"], d["page"], d["line"], d["tsv"], d["final"], d["layer"], d["raw"], d["context"],
                   CLASSES[d["cls"]], d["grp"], "cao" if d["grp"] != "B" else "thấp", "", ""])
    for c in ws[1]:
        c.font = Font(bold=True)
    for col, width in zip("ABCDEFGHIJKLM", [9, 9, 9, 9, 18, 18, 18, 70, 14, 6, 8, 14, 20]):
        ws.column_dimensions[col].width = width
    for row in ws.iter_rows(min_row=2, min_col=8, max_col=8):
        row[0].alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    note = wb.create_sheet("CHU_THICH")
    for k, v in GROUPS.items():
        note.append([f"Nhóm {k}", v])
    note.append(["quyet_dinh", "review / lopchu / casai / khongro"])
    wb.save(path)


def crop(doc, d):
    import pymupdf

    if not d["box"]:
        return ""
    page = doc[d["page"] - 1]
    x0, y0, x1, y1 = d["box"]
    h = y1 - y0
    clip = pymupdf.Rect(page.rect.x0, y0 - 1.3 * h, page.rect.x1, y1 + 1.3 * h) & page.rect  # full width: layer lines can be fragments
    if clip.is_empty:
        return ""
    pix = page.get_pixmap(dpi=130, clip=clip)
    return "data:image/jpeg;base64," + base64.b64encode(pix.tobytes("jpeg", jpg_quality=70)).decode()


def write_html(path, doc, book, items, title, seed):
    # blind the two readings: which one is "A" is random per item, so judges are not biased
    rng = random.Random(seed)
    cards, meta = [], []
    for d in items:
        flip = rng.random() < 0.5
        a, b = (d["layer"], d["final"]) if flip else (d["final"], d["layer"])
        e = lambda s: html.escape(s) or "<i>(không có chữ)</i>"
        ctx = lambda s: f"{html.escape(d['left'])} <mark>{e(s)}</mark> {html.escape(d['right'])}"
        radios = "".join(
            f'<label><input type="radio" name="{d["id"]}" value="{v}"> {t}</label>'
            for v, t in [("1", "Cách 1 đúng"), ("2", "Cách 2 đúng"), ("casai", "Cả hai sai"), ("khongro", "Không rõ")])
        cards.append(f'<section><h4>{d["id"]} · trang {d["page"]} · dòng {d["line"]}</h4>'
                     f'<img loading="lazy" src="{crop(doc, d)}" alt="ảnh trang">'
                     f'<p>1: {ctx(a)}</p><p>2: {ctx(b)}</p><div>{radios}</div></section>')
        meta.append({"id": d["id"], "grp": d["grp"], "cls": d["cls"], "one": "lopchu" if flip else "review"})
    key = path.stem
    path.write_text(f"""<!doctype html><meta charset="utf-8"><title>{title}</title>
<style>body{{font:15px/1.5 system-ui;max-width:900px;margin:0 auto;padding:16px}}
section{{border-top:1px solid #ccc;padding:8px 0}}img{{max-width:100%}}label{{margin-right:16px}}
header{{position:sticky;top:0;background:#fff;padding:8px 0;border-bottom:2px solid #333}}</style>
<header><b>{title}</b> — <span id="n"></span> <button id="x">Xuất CSV</button></header>
<p>Xem ảnh, chọn cách đọc đúng với chữ in. Thứ tự hai cách đọc được trộn ngẫu nhiên. Bài làm được nhớ trong trình duyệt.</p>
{''.join(cards)}
<script>
const M={json.dumps(meta)},K={json.dumps(key)};let S={{}};
try{{S=JSON.parse(localStorage.getItem(K))||{{}}}}catch(e){{}}
const count=()=>document.getElementById('n').textContent=Object.keys(S).length+'/'+M.length;
for(const [id,v] of Object.entries(S)){{const r=document.querySelector(`input[name="${{id}}"][value="${{v}}"]`);if(r)r.checked=true}}
document.addEventListener('change',e=>{{S[e.target.name]=e.target.value;try{{localStorage.setItem(K,JSON.stringify(S))}}catch(x){{}}count()}});
document.getElementById('x').onclick=()=>{{
 const rows=['id,nhom,loai,quyet_dinh'].concat(M.map(m=>{{const v=S[m.id]||'';
  const other=m.one==='review'?'lopchu':'review';
  return [m.id,m.grp,m.cls,v==='1'?m.one:v==='2'?other:v].join(',')}}));
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([rows.join('\\n')],{{type:'text/csv'}}));
 a.download=K+'.csv';a.click()}};
count();
</script>""", encoding="utf-8")


def sample(diffs, n, seed):
    """Proportional stratified sample over the three groups, at least 15 per group."""
    rng = random.Random(seed)
    groups = {g: [d for d in diffs if d["grp"] == g] for g in GROUPS}
    out = []
    for g, items in groups.items():
        k = min(len(items), max(15, round(n * len(items) / max(1, len(diffs)))))
        out += rng.sample(items, k)
    rng.shuffle(out)
    return out


def pct(a, b):
    return f"{100 * a / b:.2f}%" if b else "-"


def report(results, out):
    r = ["# Đối chiếu text layer PDF với bản đã review", "",
         "Sinh bởi `auto-aligner/scripts/textlayer_diff.py`. **Các tỉ lệ dưới đây là độ bất đồng giữa hai bản, "
         "không phải tỉ lệ lỗi** của bản nộp.", "",
         "## Phạm vi",
         "- So: VPR_01 bản Việt, VPR_03 bản Việt (phiên âm, dịch nghĩa, dịch thơ).",
         "- Không so được: chữ Hán VPR_03 (lớp chữ chỉ có ký tự rác); VPR_01 Hán, VPR_02, VPR_04 (không có lớp chữ).",
         "- Mốc so: `03_text_sach/viet.txt`; nhóm lệch dựa thêm vào `02_ocr_tho`.", "",
         "## Chỉ số", "",
         "| Tác phẩm | Từ bản cuối | Độ phủ | WER | CER (không dấu câu) | CER (có dấu câu) | Chỉ khác hoa/thường | Chỉ khác vị trí dấu thanh |",
         "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for book, (diffs, s, _, _) in results.items():
        r.append(f"| {book} | {s['final_words']} | {pct(s['words'], s['final_words'])} | {pct(s['werr'], s['words'])} | "
                 f"{pct(s['cerr'], s['chars'])} | {pct(s['pcerr'], s['pchars'])} | {s['case']} | {s['tonepos']} |")
    r += ["", "## Chỗ lệch theo nhóm và loại", ""]
    for book, (diffs, _, pages, _) in results.items():
        c = collections.Counter((d["grp"], d["cls"]) for d in diffs)
        r += [f"### {book}: {len(diffs)} chỗ", "", "| Loại | A | B | C | Tổng |", "|---|---:|---:|---:|---:|"]
        for k, name in CLASSES.items():
            v = [c[(g, k)] for g in GROUPS]
            r.append(f"| {name} | {v[0]} | {v[1]} | {v[2]} | {sum(v)} |")
        v = [sum(1 for d in diffs if d["grp"] == g) for g in GROUPS]
        r.append(f"| **Tổng** | {v[0]} | {v[1]} | {v[2]} | {sum(v)} |")
        worst = sorted(((s["werr"] / s["words"], p) for p, s in pages.items() if s["words"] >= 30), reverse=True)[:8]
        r += ["", "Trang PDF lệch nhiều nhất (WER): " + ", ".join(f"{p} ({100 * w:.1f}%)" for w, p in worst), ""]
    r += ["Nhóm: " + "; ".join(f"**{k}** = {v}" for k, v in GROUPS.items()) + ".", "",
          "## Bản nào đúng hơn", "",
          "**Chưa kết luận.** Cần người chấm `duyet_VPR_0N_mau.html`, bấm *Xuất CSV*, rồi chạy:", "",
          "```powershell", "python auto-aligner/scripts/textlayer_diff.py score <file.csv> --out analysis/textlayer", "```", "",
          "## Khuyết tật của lớp chữ đã thấy",
          "- VPR_03: có trang chữ bị rời từng ký tự (vd trang 10), chữ Hán thành ký tự rác, và đoạn không có chữ; "
          "các đoạn này rơi vào phần không phủ.",
          "- VPR_03: file đăng ký ghi *PDF Text* nhưng `BAO_CAO.md` ghi *PDF Scan* (cả hai đúng một nửa: ảnh scan có lớp chữ OCR sẵn).", "",
          "## Giới hạn",
          "- Chỗ cả hai bản cùng sai giống nhau không phát hiện được.",
          f"- Đoạn lệch dài hơn {MAX_SPAN} từ không tính là lỗi mà tính vào phần không phủ.",
          "- Chữ thừa trong lớp chữ (header, chú thích, chữ Hán vỡ) bị bỏ qua, trừ cụm ngắn nằm giữa một dòng; "
          "vì vậy bản cuối thiếu cả dòng sẽ không hiện ra ở đây.",
          "- Dấu câu chỉ được đo trong CER, không liệt kê từng chỗ."]
    (out / "BAO_CAO_TEXTLAYER.md").write_text("\n".join(r) + "\n", encoding="utf-8")


def run(args):
    deliver, out = Path(args.deliver), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    results = {}
    for book in BOOKS:
        diffs, stats, pages, doc = compare_book(book, deliver)
        for n, d in enumerate(diffs, 1):
            d["id"] = f"{book[-2:]}-{n:04d}"
        results[book] = (diffs, stats, pages, doc)
        write_xlsx(out / f"{book}_lech.xlsx", diffs)
        picked = sample(diffs, args.sample, args.seed)
        write_html(out / f"duyet_{book}_mau.html", doc, book, picked, f"{book}: chấm mẫu", args.seed)
        high = [d for d in diffs if d["grp"] != "B"]
        write_html(out / f"duyet_{book}_uutien.html", doc, book, high, f"{book}: chỗ lệch ưu tiên", args.seed)
        sizes = {g: sum(1 for d in diffs if d["grp"] == g) for g in GROUPS}
        (out / f"{book}_nhom.json").write_text(json.dumps(sizes), encoding="utf-8")
        print(book, "diffs", len(diffs), "sample", len(picked), "high", len(high), dict(stats))
    report(results, out)


def wilson(k, n, z=1.96):
    if not n:
        return 0.0, 0.0
    p = k / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, mid - half), min(1.0, mid + half)


def score(args):
    for f in args.csv:
        book = re.search(r"VPR_0\d", Path(f).name).group(0)
        sizes = json.loads((Path(args.out) / f"{book}_nhom.json").read_text(encoding="utf-8"))
        rows = [r for r in csv.DictReader(open(f, encoding="utf-8-sig")) if r["quyet_dinh"]]
        total = sum(sizes.values())
        print(f"{book}: {len(rows)} mục đã chấm / {total} chỗ lệch")
        for v, name in [("review", "bản review đúng"), ("lopchu", "lớp chữ đúng"),
                        ("casai", "cả hai sai"), ("khongro", "không rõ")]:
            est = 0.0
            for g, size in sizes.items():
                sub = [r for r in rows if r["nhom"] == g]
                if sub:
                    est += size / total * sum(r["quyet_dinh"] == v for r in sub) / len(sub)
            k = sum(r["quyet_dinh"] == v for r in rows)
            lo, hi = wilson(k, len(rows))
            print(f"  {name}: ước lượng theo tầng {100 * est:.1f}% (mẫu thô {k}/{len(rows)}, "
                  f"KTC95 {100 * lo:.0f}-{100 * hi:.0f}%)")
        wrong = sum(size * sum(r["quyet_dinh"] in ("lopchu", "casai") for r in rows if r["nhom"] == g)
                    / max(1, sum(r["nhom"] == g for r in rows)) for g, size in sizes.items())
        print(f"  ước lượng số chỗ bản cuối còn sai trong các chỗ lệch: {wrong:.0f}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--deliver", default=str(Path.home() / "Downloads" / "deliver_v02"))
    r.add_argument("--out", default="analysis/textlayer")
    r.add_argument("--sample", type=int, default=100)
    r.add_argument("--seed", type=int, default=3)
    r.set_defaults(fn=run)
    s = sub.add_parser("score")
    s.add_argument("csv", nargs="+")
    s.add_argument("--out", default="analysis/textlayer")
    s.set_defaults(fn=score)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
