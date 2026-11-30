"""Dựng bản nộp CV03_VPR_04 (Tổng tập VHVN tập 02) từ dữ liệu trong repo.

    python auto-aligner/scripts/build_vpr04.py [thư_mục_deliver]

Chạy từ gốc repo, bằng Python có pymupdf và openpyxl. Xoá và dựng lại CV03_VPR_04 mỗi lần chạy.
Dóng hàng lấy từ dữ liệu review (export lại), không sửa tay trong bản nộp.
"""
import difflib, json, re, shutil, subprocess, sys, tempfile, unicodedata, zipfile
from pathlib import Path

import openpyxl
import pymupdf

import selfcheck

R = Path(__file__).resolve().parents[2]
DELIVER = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / 'Downloads' / 'deliver_v02')
W = DELIVER / 'CV03_VPR_04'
SOURCE_PDF = R / 'ocr-vi/docs/pdf/Tong Tap Van Hoc Viet Nam 02.pdf'
KHL_VI_ZIP = Path.home() / 'Downloads' / 'nop_GiaHuy_ttvh2_khl_vi.zip'  # chứa bundle OCR máy
OUT = R / 'auto-aligner/out'
BACKUP = R / 'tsnl-ocr/pre-review-backup'
TITLES = json.loads((Path(__file__).parent / 'vpr04_titles.json').read_text(encoding='utf-8'))

FIXES = json.loads((Path(__file__).parent / 'vpr04_fixes.json').read_text(encoding='utf-8'))  # sửa sau khi chấm mẫu

# Thứ tự trong sách. (id, tên Hán, tên Việt)
WORKS = [
    ('khoa-hu-luc', '課虛錄', 'KHÓA HƯ LỤC'),
    ('tsnl', '慧忠上士語錄', 'TUỆ TRUNG THƯỢNG SĨ NGỮ LỤC'),
    ('thien-uyen-tap-anh', '禪苑集英', 'THIỀN UYỂN TẬP ANH'),
    ('tam-to-thuc-luc', '三祖實錄', 'TAM TỔ THỰC LỤC'),
]
NAMES = {w: (h, v) for w, h, v in WORKS}


def read_lines(path):
    return [x.strip() for x in Path(path).read_text(encoding='utf-8-sig').splitlines() if x.strip()]


def read_tsv(path):
    return [x.split('\t') for x in Path(path).read_text(encoding='utf-8-sig').splitlines() if x]


def key(s):
    return re.sub(r'[\W_]', '', unicodedata.normalize('NFC', s).lower())


# ---------------------------------------------------------------- dấu câu (FORMAT §4)
VI_MAP = str.maketrans({'！': '!', '？': '?', '，': ',', '：': ':', '；': ';', '（': '(', '）': ')', '–': '—', '​': None, '﻿': None})
HAN_MAP = str.maketrans({'(': '（', ')': '）', ',': '，', '.': '。', ':': '：', ';': '；', '?': '？', '!': '！',
                         '“': '「', '”': '」', '​': None, '﻿': None})


def norm_vi(s, state):
    """state: [đang mở ngoặc kép thẳng] — giữ qua các dòng của cùng một file."""
    s = unicodedata.normalize('NFC', s).translate(VI_MAP)
    out = []
    for ch in s:
        if ch == '"':
            ch = '”' if state[0] else '“'
            state[0] = not state[0]
        out.append(ch)
    s = re.sub(r'\s+', ' ', ''.join(out)).strip()
    return re.sub(r' +([,.;:?!])(?![.\d])', r'\1', s)


def norm_han(s):
    return re.sub(r'\s+', '', unicodedata.normalize('NFC', s)).translate(HAN_MAP)


def clean_title_vi(s):
    # tiêu đề OCR lặp năm sinh mất: "1117) (?-1117)" -> "(?-1117)"; "(933-1011) (933-1011)" -> một lần
    s = re.sub(r'\(\d{4} *[-–—]? *\d{4}\) *(?=\(\d{4})', '', s)  # "(1093 1163) (1093-1163)"
    s = re.sub(r' *\?\) *[-–—] *(?=\(\?)', ' ', s)                # "?) - (?-594)"
    s = re.sub(r'\s*\?? *-? *\d{3,4}\)(?= *\(\?)', '', s)
    s = re.sub(r'(?<!\()\? *[-–—] *(\d{3,4})\)', r' (?-\1)', s)          # "CHÂN? - 1101)"
    s = re.sub(r'(\([^()]*\d[^()]*\)) *\1', r'\1', s)
    return re.sub(r'\s+', ' ', s).strip()


# ---------------------------------------------------------------- 04 và 03 theo tác phẩm
def export(tmp):
    """Export lại TUTA (Hán | Việt) và TSNL văn (chỉ cặp đủ hai phía) vào thư mục tạm."""
    py = R / 'human-labelling/.venv/Scripts/python.exe'
    env_path = str(R / 'auto-aligner/src')
    common = ['-X', 'utf8', '-m', 'auto_aligner.cli', 'export', '--pairs-only']
    jobs = {
        'thien-uyen-tap-anh': ['--work', 'auto-aligner/work/thien-uyen-tap-anh',
                               '--review', 'human-labelling/review/thien-uyen-tap-anh',
                               '--ocr-punct', 'ocr-zh/out/thien-uyen-tap-anh/lines.jsonl',
                               '--keep-in-text', 'auto-aligner/work/thien-uyen-tap-anh/keep_in_text.json'],
        'tsnl-van': ['--book', 'tsnl-van', '--work', 'auto-aligner/work/tsnl-van',
                     '--review', 'human-labelling/review/tsnl-van'],
    }
    import os
    for name, args in jobs.items():
        subprocess.run([str(py), *common, *args, '--out', str(tmp / name)], cwd=R, check=True,
                       env={**os.environ, 'PYTHONPATH': env_path}, capture_output=True)
    return {n: tmp / n for n in jobs}


def join_sentences(lines, standalone):
    """Ghép dòng Việt tới hết câu; dòng tiêu đề đứng riêng."""
    out, open_ = [], False
    for line in lines:
        letters = [c for c in line if c.isalpha()]
        title = key(line) in standalone or (len(letters) > 4 and sum(c.isupper() for c in letters) > len(letters) / 2)
        if open_ and not title:
            out[-1] += ' ' + line
        else:
            out.append(line)
        open_ = not title and not re.search(r'[.?!…][”’"\')）\]]*$', line)
    return out


def merge_title(lines, title):
    """Gộp các dòng 03 liên tiếp tạo thành tiêu đề thành một dòng."""
    want = key(title)
    for i in range(len(lines)):
        acc = ''
        for j in range(i, min(i + 6, len(lines))):
            acc += key(lines[j])
            if not want.startswith(acc) and not acc.startswith(want):
                break
            if acc == want:
                lines[i:j + 1] = [title]
                return True
    return False


def sync_lines(lines, cells):
    """Chữ đã sửa ở bước duyệt dóng hàng chưa vào 03: thay đoạn (1-3 dòng) giống nhất bằng ô của 04."""
    done = []
    for cell in cells:
        want = key(cell)
        if not want or want in key(' '.join(lines)):
            continue
        ratio, i, n = max((difflib.SequenceMatcher(None, want, key(' '.join(lines[i:i + n])), autojunk=False).ratio(), i, n)
                          for n in (1, 2, 3) for i in range(len(lines) - n + 1))
        if ratio < 0.8:
            raise SystemExit(f'03 không có đoạn tương ứng: {cell}')
        done.append(f'03 `{" ".join(lines[i:i + n])}` → `{cell}`')
        lines[i:i + n] = [cell]
    return done


def full_title(vi, viet_lines):
    """Cặp tiêu đề chỉ còn dòng tên chùa: lấy lại dòng tên sư và năm đứng ngay trước trong 03."""
    if not re.match(r'(Chùa|Am|Núi) ', vi):
        return vi, 0
    at = next((i for i, x in enumerate(viet_lines) if key(x) == key(vi)), None)
    if at is None:
        return vi, 0
    for back in (1, 2, 3):
        if at >= back and re.match(r'(Thiền [Ss]ư|Quốc sư|Đại sư|Trưởng lão|Tăng |Tầng |Cư sĩ)', viet_lines[at - back]):
            return ' '.join(viet_lines[at - back:at + 1]), back
    return vi, 0


def prose_section(work_id, tsv, text_dir, hlines):
    """-> (rows [(han, vi, is_title)], han03, viet03, title_log)"""
    han03, viet03 = read_lines(text_dir / 'han.txt'), read_lines(text_dir / 'viet.txt')
    titles = set(TITLES.get(work_id, []))
    rows, log, standalone = [], [], set(hlines)
    for han, vi in (r[:2] for r in read_tsv(tsv)):
        t = han in titles
        if t:
            full, back = full_title(vi, viet03)
            new = clean_title_vi(full)
            at = next((i for i, x in enumerate(viet03) if key(x) == key(vi)), None)
            if back and at is not None:
                viet03[at - back:at + 1] = [new]
            elif not merge_title(viet03, vi):
                log.append(f'{work_id}: không tìm thấy tiêu đề trong viet.txt: {vi}')
            if not back:
                viet03 = [new if x == vi else x for x in viet03]
            if new != vi:
                log.append(f'{work_id}: `{vi}` → `{new}`')
            vi = new
            standalone.add(key(vi))
            han_clean = han.rstrip('。')
            han03 = [han_clean if x == han else x for x in han03]
            merge_title(han03, han_clean)
            han = han_clean
        rows.append((han, vi, t))
    missing = titles - {r[0] for r in rows} - {r[0] + '。' for r in rows}
    if missing:
        raise SystemExit(f'{work_id}: tiêu đề không còn khớp export: {missing}')
    return rows, han03, join_sentences(viet03, standalone), log


def heading_keys(work_id):
    path = R / f'ocr-vi/out/{work_id}/lines.jsonl'
    if not path.exists():
        return set()
    return {key(d['text']) for d in map(json.loads, path.read_text(encoding='utf-8').splitlines())
            if d['kind'] == 'heading' and len(key(d['text'])) > 3}


# ---------------------------------------------------------------- 01, 02
def json_text(raw):
    return ''.join(l['text'] + '\n' for l in json.loads(raw)['lines'] if l.get('text'))


def ocr_pages():
    """-> {'han': {trang sách gốc: text}, 'viet': {...}}"""
    pages = {'han': {}, 'viet': {}}

    def add(side, page, text):
        pages[side][page] = pages[side].get(page, '') + text

    def number(p):
        return int(re.search(r'(\d{4})\.\w+$', p.name)[1])

    # Khóa hư lục
    for p in sorted((R / 'ocr-zh/out/khoa-hu-luc.pre-review/text').glob('han_*.txt')):
        add('han', 763 + number(p), p.read_text(encoding='utf-8'))
    with zipfile.ZipFile(KHL_VI_ZIP) as outer, outer.open('ocr-vi/bundle_vi.zip') as f, zipfile.ZipFile(f) as z:
        for n in sorted(z.namelist()):
            m = re.fullmatch(r'ocr/vi_(\d{4})\.json', n)
            if m:
                add('viet', 32 + int(m[1]), json_text(z.read(n)))
    # Thượng sĩ ngữ lục: thơ (trang cắt vùng) + văn
    for side, wid, kind in (('han', 'tsnl-tho-zh', 'zh'), ('viet', 'tsnl-tho-vi', 'vi')):
        root = 'ocr-zh' if kind == 'zh' else 'ocr-vi'
        regions = json.loads((R / root / 'work' / wid / 'tbung_regions.json').read_text(encoding='utf-8'))['regions']
        for crop, info in sorted(regions.items(), key=lambda x: int(x[0])):
            if side == 'viet' and info['page'] >= 219:  # trang 219 đã có bản đọc nguyên trang của phần văn
                continue
            if side == 'han':
                text = (BACKUP / f'ocr-zh/out/{wid}/text/han_{int(crop):04d}.txt').read_text(encoding='utf-8')
            else:
                text = json_text((BACKUP / f'ocr-vi/work/{wid}/ocr/vi_{int(crop):04d}.json').read_bytes())
            add(side, info['page'], text.rstrip('\n') + '\n')
    for p in sorted((BACKUP / 'ocr-zh/out/tsnl-zh/text').glob('han_*.txt')):
        add('han', number(p), p.read_text(encoding='utf-8'))
    for p in sorted((BACKUP / 'ocr-vi/work/tsnl-van-vi/ocr').glob('vi_*.json')):
        add('viet', number(p), json_text(p.read_bytes()))
    # Thiền uyển (số trang gốc) và Tam tổ (số trang của PDF đã cắt)
    for side in ('han', 'viet'):
        for p in sorted((OUT / 'thien-uyen-tap-anh/02_ocr_tho' / side).glob('*.txt')):
            add(side, number(p), p.read_text(encoding='utf-8'))
        offset = 1084 if side == 'han' else 713
        for p in sorted((OUT / 'tam-to-thuc-luc/02_ocr_tho' / side).glob('*.txt')):
            add(side, offset + number(p), p.read_text(encoding='utf-8'))
    return pages


def ranges(numbers):
    out = []
    for n in numbers:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return out


def build_sources(pages):
    src = pymupdf.open(SOURCE_PDF)
    maps = {}
    for side in ('han', 'viet'):
        numbers = sorted(pages[side])
        doc = pymupdf.open()
        for a, b in ranges(numbers):
            doc.insert_pdf(src, from_page=a - 1, to_page=b - 1)
        (W / '01_nguon' / side).mkdir(parents=True)
        doc.save(W / '01_nguon' / side / f'ttvh2_{side}.pdf', garbage=3, deflate=True)
        (W / '02_ocr_tho' / side).mkdir(parents=True)
        lines, start = [], 1
        for i, n in enumerate(numbers, 1):
            (W / '02_ocr_tho' / side / f'{i:04d}.txt').write_text(pages[side][n], encoding='utf-8')
        for a, b in ranges(numbers):
            end = start + b - a
            lines.append(f'{start}–{end} → {a}–{b}' if end > start else f'{start} → {a}')
            start = end + 1
        maps[side] = (len(numbers), lines)
    return maps


# ---------------------------------------------------------------- ghi 04
def write_table(stem, header, rows, stats):
    (W / '04_dong_hang').mkdir(exist_ok=True)
    (W / '04_dong_hang' / f'{stem}_parallel.tsv').write_text(
        ''.join('\t'.join(r) + '\n' for r in rows), encoding='utf-8', newline='\n')
    book = openpyxl.Workbook()
    sheet = book.active
    sheet.title = 'DONG_HANG'
    for r in [header, *rows]:
        sheet.append(r)
    for row in sheet.iter_rows():
        for c in row:
            c.data_type = 's'  # ô bắt đầu bằng "=" không được thành công thức
    other = book.create_sheet('THONG_KE')
    for item in [('Chỉ số', 'Giá trị'), *stats]:
        other.append(item)
    book.save(W / '04_dong_hang' / f'{stem}_parallel.xlsx')


def unbalanced(rows, column):
    found = {}
    for a, b in (('「', '」'), ('『', '』'), ('“', '”'), ('(', ')'), ('（', '）'), ('[', ']')):
        text = ''.join(r[column] for r in rows)
        if text.count(a) != text.count(b):
            found[a + b] = (text.count(a), text.count(b))
    return found


def main():
    if W.exists():
        shutil.rmtree(W)
    W.mkdir(parents=True)
    pages = ocr_pages()
    maps = build_sources(pages)

    with tempfile.TemporaryDirectory() as d:
        ex = export(Path(d))
        van = prose_section('tsnl-van', ex['tsnl-van'] / 'tsnl-van_parallel.tsv', ex['tsnl-van'] / '03_text_sach',
                            set())
        tuta = prose_section('thien-uyen-tap-anh', ex['thien-uyen-tap-anh'] / 'thien-uyen-tap-anh_parallel.tsv',
                             ex['thien-uyen-tap-anh'] / '03_text_sach', heading_keys('thien-uyen-tap-anh'))
    khl = prose_section('khoa-hu-luc', OUT / 'khoa-hu-luc/khoa-hu-luc_parallel.tsv',
                        OUT / 'khoa-hu-luc/03_text_sach', heading_keys('khoa-hu-luc'))
    tttl = prose_section('tam-to-thuc-luc', OUT / 'tam-to-thuc-luc/tam-to-thuc-luc_parallel.tsv',
                         OUT / 'tam-to-thuc-luc/03_text_sach', heading_keys('tam-to-thuc-luc'))

    # 04 văn xuôi
    prose, title_rows, per_work, log = [], [], {}, []
    for wid, parts in (('khoa-hu-luc', khl), ('tsnl', van), ('thien-uyen-tap-anh', tuta), ('tam-to-thuc-luc', tttl)):
        rows = [(*NAMES[wid], True), *parts[0]]
        state_h = [False]
        for han, vi, is_title in rows:
            prose.append([norm_han(han), norm_vi(vi, state_h)])
            if is_title:
                title_rows.append(len(prose))
        per_work[wid] = (sum(not t for *_, t in rows), sum(t for *_, t in rows))
        log += parts[3]

    # 04 thơ
    heads = {int(x) for x in read_lines(OUT / 'tsnl-tho/dong_tieu_de.txt')}
    han_name, vi_name = NAMES['tsnl']
    poem, poem_titles, state = [[han_name, vi_name, 'THƯỢNG SĨ NGỮ LỤC', '']], [1], [False]
    for n, r in enumerate(read_tsv(OUT / 'tsnl-tho/tsnl-tho_parallel.tsv'), 1):
        r = (r + [''] * 4)[:4]
        poem.append([norm_han(r[0]), *(norm_vi(c, state) for c in r[1:])])
        if n in heads:
            poem_titles.append(len(poem))

    for han, vi, new_han, new_vi in FIXES['cap']:
        at = [i for i, r in enumerate(prose) if r == [han, vi]]
        if len(at) != 1:
            raise SystemExit(f'vpr04_fixes: cặp không còn khớp export ({len(at)} lần): {han}')
        prose[at[0]] = [new_han, new_vi]

    pairs, poem_pairs = len(prose) - len(title_rows), len(poem) - len(poem_titles)
    per_work['tsnl-tho'] = (poem_pairs, len(poem_titles))

    # 03
    tho_han = read_lines(OUT / 'tsnl-tho/03_text_sach/han.txt')
    tho_viet = read_lines(OUT / 'tsnl-tho/03_text_sach/viet.txt')
    tho = read_tsv(OUT / 'tsnl-tho/tsnl-tho_parallel.tsv')
    synced = sync_lines(tho_han, [r[0] for r in tho])
    synced += sync_lines(tho_viet, [c for r in tho for c in r[1:] if c])
    log += synced
    sections = [
        ('khoa-hu-luc', khl[1], khl[2]),
        ('tsnl', tho_han, tho_viet),
        (None, van[1], van[2]),
        ('thien-uyen-tap-anh', tuta[1], tuta[2]),
        ('tam-to-thuc-luc', tttl[1], tttl[2]),
    ]
    (W / '03_text_sach').mkdir()
    count03 = {}
    for lang, index, name_index in (('han', 1, 0), ('viet', 2, 1)):
        out, state = [], [False]
        for sec in sections:
            if sec[0]:
                out.append(NAMES[sec[0]][name_index])
            out += [norm_han(x) if lang == 'han' else norm_vi(x, state) for x in sec[index]]
        for old, new in FIXES['han03'] if lang == 'han' else ():
            if out.count(old) != 1:
                raise SystemExit(f'vpr04_fixes: 03 không còn khớp: {old}')
            out[out.index(old)] = new
        (W / '03_text_sach' / f'{lang}.txt').write_text('\n'.join(out) + '\n', encoding='utf-8', newline='\n')
        count03[lang] = len(out)

    def stats(code, n_pairs, n_titles):
        return [('Sách', 'VPR_04'), ('Số cặp', n_pairs), ('Số dòng tiêu đề', n_titles), ('Cặp có vế Hán rỗng', 0),
                ('Ghi chú', f'Tự kiểm tra (người chấm): {graded(code)}')]

    write_table('VPR_04', ['Hán', 'Việt'], prose, stats('VPR_04', pairs, len(title_rows)))
    write_table('VPR_04_tho', ['Hán', 'Dịch âm', 'Dịch nghĩa', 'Dịch thơ'], poem, stats('VPR_04_tho', poem_pairs, len(poem_titles)))
    check_dir = DELIVER / 'tu_kiem_tra'
    check_dir.mkdir(exist_ok=True)
    for stem, numbers in (('VPR_04', title_rows), ('VPR_04_tho', poem_titles)):
        (check_dir / f'{stem}_tieu_de.txt').write_text(''.join(f'{n}\n' for n in numbers), encoding='utf-8')

    brackets = {'VPR_04 Hán': unbalanced(prose, 0), 'VPR_04 Việt': unbalanced(prose, 1),
                'VPR_04_tho Hán': unbalanced(poem, 0), 'VPR_04_tho Dịch nghĩa': unbalanced(poem, 2)}
    (W / 'BAO_CAO.md').write_text(
        report(maps, per_work, pairs, len(title_rows), len(prose), poem_pairs, len(poem_titles), len(poem),
               count03, brackets), encoding='utf-8')

    print(f'văn xuôi: {pairs} cặp + {len(title_rows)} tiêu đề = {len(prose)} dòng')
    print(f'thơ: {poem_pairs} cặp + {len(poem_titles)} tiêu đề = {len(poem)} dòng')
    print('theo tác phẩm (cặp, tiêu đề):', per_work)
    print('01/02 số trang:', {s: m[0] for s, m in maps.items()}, '| 03 số dòng:', count03)
    print('ngoặc lệch:', {k: v for k, v in brackets.items() if v})
    print('\n'.join(log))


def graded(code):
    """Kết quả người chấm, đọc từ tu_kiem_tra/<mã>_mau.csv (không bị xoá khi dựng lại)."""
    return selfcheck.score(DELIVER, code).split(': ', 1)[1]


def report(maps, per_work, pairs, n_titles, n_rows, poem_pairs, poem_titles, poem_rows, count03, brackets):
    off = '\n'.join(f'- {k}: ' + ', '.join(f'`{p}` {a} mở / {b} đóng' for p, (a, b) in v.items())
                    for k, v in brackets.items() if v) or '- Không có.'
    t = per_work
    return f"""# Báo cáo VPR_04: Tổng tập văn học Việt Nam, tập 2

Tác phẩm: Khóa hư lục, Tuệ Trung Thượng sĩ ngữ lục, Thiền uyển tập anh, Tam tổ thực lục. OCR nhiều bộ đọc, bỏ phiếu (`02_ocr_tho/`, không sửa tay) → người review, làm sạch (`03_text_sach/`) → dóng hàng `auto-aligner` → người duyệt → xuất TSV/XLSX. Chi tiết xem báo cáo chung. Script xuất: `auto-aligner/scripts/build_vpr04.py`.

## Số liệu

| File trong `04_dong_hang/` | Cặp | Dòng tiêu đề | Tổng dòng | Cột |
|---|---:|---:|---:|---|
| `VPR_04_parallel` (văn xuôi) | **{pairs}** | {n_titles} | **{n_rows}** | Hán, Việt |
| `VPR_04_tho_parallel` (thơ) | **{poem_pairs}** | {poem_titles} | {poem_rows} | Hán, Dịch âm, Dịch nghĩa, Dịch thơ |

Tổng **{pairs + poem_pairs}** cặp (không tính tiêu đề). `03_text_sach/`: han.txt {count03['han']} dòng, viet.txt {count03['viet']} dòng.

| Tác phẩm (theo thứ tự trong sách) | Cặp | Tiêu đề | Trang PDF gốc, Hán | Trang PDF gốc, Việt |
|---|---:|---:|---|---|
| Khóa hư lục | {t['khoa-hu-luc'][0]} | {t['khoa-hu-luc'][1]} | 764–908 | 33–153 |
| Thượng sĩ ngữ lục (thơ, file thơ) | {t['tsnl-tho'][0]} | {t['tsnl-tho'][1]} | trong 154–217 | 154–234 |
| Thượng sĩ ngữ lục (Đối cơ, Tụng cổ) | {t['tsnl'][0]} | {t['tsnl'][1]} | 912–935 | 154–234 |
| Thiền uyển tập anh | {t['thien-uyen-tap-anh'][0]} | {t['thien-uyen-tap-anh'][1]} | 937–1083 | 556–713 |
| Tam tổ thực lục | {t['tam-to-thuc-luc'][0]} | {t['tam-to-thuc-luc'][1]} | 1085–1171 | 714–749 |

## Nguồn

Nguồn: tài liệu do GVHD giao theo sheet phân công đề tài CV03.

| Trường | Hán | Việt |
|---|---|---|
| Tên tệp | `01_nguon/han/ttvh2_han.pdf` | `01_nguon/viet/ttvh2_viet.pdf` |
| Link nguồn | https://drive.google.com/file/d/1jxZ1P3d97Cgcu4cWK-bTnjnXBCARmVTO/view | cùng tệp (một quyển, 1172 trang) |
| Số trang bản trích | {maps['han'][0]} | {maps['viet'][0]} |
| Định dạng | PDF scan | PDF scan |

## Edge case

- Khóa hư lục: kệ ghép Hán với **dịch nghĩa**, chung file văn xuôi (kệ rất ngắn, xen kẽ văn xuôi). Phiên âm và dịch thơ không vào cặp và không có trong 03 (có trong 02).
- Khóa hư lục: hai bài tựa 禪宗指南序 và 無心金剛三昧經序 (sách không dịch) không có trong cặp.
- Thiền uyển tập anh: bản khắc không có dấu câu, giữ nguyên, dóng theo câu tiếng Việt; không thêm dấu bằng model. Phiên âm không có trong 03 và 04.
- Thượng sĩ ngữ lục (thơ): Hán là chữ in ngang cùng trang với bản Việt nên các trang đó có trong cả hai tệp 01. Chữ sửa khi duyệt dóng hàng được đưa ngược vào 03.
- Chỉ nộp cặp đủ hai phía. Hàng một phía đã xoá khỏi 04 (vẫn ở 03): Khóa hư lục 44 (thêm 2 hàng rác, không giữ), Thượng sĩ ngữ lục văn 12, Thiền uyển tập anh 201, Tam tổ thực lục 30.
- Không gộp cặp ngắn: câu dẫn như `曰：` / `Đáp rằng:` là cặp riêng.
- Tiêu đề trong 04 là tiêu đề đủ hai phía, thêm một dòng tên tác phẩm đầu mỗi tác phẩm; tiêu đề một phía chỉ có trong 03. Số dòng tiêu đề: `tu_kiem_tra/VPR_04_tieu_de.txt`, `VPR_04_tho_tieu_de.txt`.
- Dịch thơ để trống ở bài không có bản dịch thơ.
- Chuẩn hoá dấu câu và NFC; dòng Việt trong 03 gộp tới hết câu.
- Ngoặc lệch cặp (giữ theo nguồn, chưa sửa):
{chr(10).join('  ' + x for x in off.splitlines())}

## Phần của sách chưa làm

Nhóm làm trước bốn tác phẩm có bản khắc chữ Hán riêng ở Phần hai. Sau đó tổng số cặp của cả nhóm đã vượt chỉ tiêu nên phần sau chỉ ghi nhận là chưa làm, không có trong 01–04:

- Trang PDF gốc 236–555 (Hán, phiên âm, dịch nghĩa, dịch thơ) của: Trần Thánh Tông, Lê Văn Hưu, Trần Quốc Tuấn, Trần Quang Khải, Đinh Củng Viên, Trần Nhân Tông, Nguyễn Sĩ Cố, Phạm Ngũ Lão, Bùi Tông Quán, Trần Anh Tông, Trần Khắc Chung, Pháp Loa, Huyền Quang, Trương Hán Siêu, Trần Minh Tông, Trần Hiệu Khả, Phạm Mại, Phạm Ngộ, Mạc Đĩnh Chi, Nguyễn Trung Ngạn.
- Hai bài thơ của Trần Thái Tông đứng trước Khóa hư lục (*Ký Thanh Phong am tăng Đức Sơn*, *Tống Bắc sứ Trương Hiển Khanh*).

## Tự kiểm tra

Mẫu 50 cặp mỗi file (`tu_kiem_tra/VPR_04_mau.csv`, `VPR_04_tho_mau.csv`), người chấm: thành viên nhóm.

- Văn xuôi: {graded('VPR_04')}
- Thơ: {graded('VPR_04_tho')}
- Kết quả trên là lần chấm trước khi sửa; CSV mẫu giữ nội dung và nhãn lúc chấm. Các cặp lỗi trong mẫu đã được sửa sau đó trong `04_dong_hang/`; chưa rà lỗi cùng loại trên toàn file.

## Ánh xạ trang (trang bản trích → trang PDF gốc)

Số `NNNN` trong `02_ocr_tho/` là số trang của bản trích trong `01_nguon/`.

- Hán: {'; '.join(maps['han'][1])}
- Việt: {'; '.join(maps['viet'][1])}
"""


if __name__ == '__main__':
    main()
