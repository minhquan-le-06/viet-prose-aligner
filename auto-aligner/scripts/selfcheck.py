"""Tự kiểm tra bản nộp văn xuôi (Hán, Việt) và thơ (Hán, Dịch âm, Dịch nghĩa, Dịch thơ). Chỉ dùng thư viện chuẩn.

    python selfcheck.py check  <thư_mục_nộp>   # kiểm tự động
    python selfcheck.py sample <thư_mục_nộp>   # bốc mẫu cho người chấm
    python selfcheck.py score  <thư_mục_nộp>   # tính tỷ lệ lỗi từ mẫu đã chấm

Thơ: dòng tiêu đề (số dòng TSV trong tu_kiem_tra/<mã>_tieu_de.txt) không tính là cặp.
Máy chỉ kiểm được hình thức. Tỷ lệ lỗi dịch (Guideline mục 8) đến từ người chấm mẫu.
"""
import csv, random, re, sys, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

WORKS = ('VPR_01', 'VPR_02', 'VPR_03', 'VPR_04', 'VPR_04_tho')
POEMS = {'VPR_03', 'VPR_04_tho'}  # VPR_04_tho: phần thơ, nằm chung thư mục CV03_VPR_04
SAMPLE_SIZE, SEED = 50, 3
VERDICTS = ('OK', 'OMISSION', 'ADDITION', 'MISSING')
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
CJK = re.compile('[㐀-鿿豈-﫿\U00020000-\U0003ffff]')


def work_dir(root, code):
    return root / f"CV03_{code.removesuffix('_tho')}"


def columns(code):
    return ['Hán', 'Dịch âm', 'Dịch nghĩa', 'Dịch thơ'] if code in POEMS else ['Hán', 'Việt']


def headings(root, code):
    path = root / 'tu_kiem_tra' / f'{code}_tieu_de.txt'
    return {int(n) for n in path.read_text(encoding='utf-8').split()} if path.exists() else set()


def tsv_rows(work, code):
    text = (work / '04_dong_hang' / f'{code}_parallel.tsv').read_text(encoding='utf-8-sig')
    return [line.split('\t') for line in text.splitlines()]


def xlsx_rows(path, width=2):
    """Cell values of sheet DONG_HANG, or None if the workbook has no such sheet."""
    rel = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
    with zipfile.ZipFile(path) as z:
        sheets = {s.get('name'): s.get(rel) for s in ET.fromstring(z.read('xl/workbook.xml')).iter(f'{NS}sheet')}
        if 'DONG_HANG' not in sheets:
            return None
        rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        target = next(r.get('Target') for r in rels if r.get('Id') == sheets['DONG_HANG'])
        target = target.lstrip('/') if target.startswith('/') else f'xl/{target}'
        shared = []
        if 'xl/sharedStrings.xml' in z.namelist():
            shared = [''.join(t.text or '' for t in si.iter(f'{NS}t'))
                      for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        rows = []
        for row in ET.fromstring(z.read(target)).iter(f'{NS}row'):
            values = {}
            for c in row.iter(f'{NS}c'):
                column = re.match(r'[A-Z]+', c.get('r')).group()
                if c.get('t') == 's':
                    values[column] = shared[int(c.find(f'{NS}v').text)]
                else:
                    values[column] = ''.join(t.text or '' for t in c.iter() if t.tag in (f'{NS}t', f'{NS}v'))
            if any(values.values()):
                keys = 'ABCD'[:width]
                extra = [values[k] for k in sorted(values) if k not in keys and values[k]]
                rows.append([*(values.get(k, '') for k in keys), *extra])
    return rows


def check(root, code):
    work = work_dir(root, code)
    errors, warnings = {}, {}

    def err(name, where):
        errors.setdefault(name, []).append(where)

    def warn(name, where):
        warnings.setdefault(name, []).append(where)

    for sub in ('01_nguon/han', '01_nguon/viet', '02_ocr_tho/han', '02_ocr_tho/viet'):
        d = work / sub
        if not d.is_dir() or not any(d.iterdir()):
            err('thiếu hoặc rỗng', sub)
        elif sub.startswith('02'):
            for p in d.iterdir():
                if not re.fullmatch(r'\d{4}\.txt', p.name):
                    err('02 có mục không phải NNNN.txt', f'{sub}/{p.name}')
    for f in ('03_text_sach/han.txt', '03_text_sach/viet.txt', f'04_dong_hang/{code}_parallel.tsv',
              f'04_dong_hang/{code}_parallel.xlsx', *(() if code in POEMS else ('BAO_CAO.md',))):
        if not (work / f).is_file():
            err('thiếu file', f)
    if errors.get('thiếu file'):
        return 0, errors, warnings

    rows = tsv_rows(work, code)
    head, poem = columns(code), code in POEMS
    titles = headings(root, code)
    if poem and not titles:
        warn('thiếu danh sách dòng tiêu đề trong tu_kiem_tra', code)
    xlsx = xlsx_rows(work / '04_dong_hang' / f'{code}_parallel.xlsx', len(head))
    if xlsx is None:
        err('XLSX không có sheet DONG_HANG', code)
    elif xlsx[0] != head:
        err('header XLSX sai', str(xlsx[0]))
    elif xlsx[1:] != rows:
        err('XLSX khác TSV', f'{len(xlsx) - 1} dòng so với {len(rows)}')

    previous = None
    for n, row in enumerate(rows, 1):
        full = len(row) == len(head) and (row[0].strip() and any(c.strip() for c in row[1:]) if poem
                                          else all(c.strip() for c in row))
        if not full:
            err('sai số cột hoặc thiếu vế', n)
            continue
        han, viet = row[0], ' '.join(c for c in row[1:] if c)
        if any(c != c.strip() for c in row):
            err('thừa khoảng trắng đầu/cuối ô', n)
        if re.search(r'[,.:;?!"()\s]', han):
            err('vế Hán có dấu ASCII hoặc khoảng trắng', n)
        if re.search('["«»！？，：；（）]| {2}', viet):
            err('vế Việt có dấu sai dạng hoặc 2 khoảng trắng', n)
        if re.search(r'[\[(（]\d{1,2}[\])）]|\*', han + viet):
            warn('còn chỉ mục chú thích', n)
        if CJK.search(viet):
            warn('vế Việt có chữ Hán', n)
        if re.search('[A-Za-z0-9]', han):
            warn('vế Hán có chữ Latin hoặc số', n)
        if row == previous:
            warn('hai cặp liền nhau trùng hệt', n)
        previous = row
        chars, words = len(CJK.findall(han)), len(viet.split())
        if not poem and chars >= 6 and not 0.5 <= words / chars <= 3:
            warn('tỷ lệ dài Việt/Hán bất thường (nghi thiếu hoặc thừa ý)', n)

    for lang in ('han', 'viet'):
        for n, line in enumerate((work / '03_text_sach' / f'{lang}.txt').read_text(encoding='utf-8-sig').splitlines(), 1):
            if re.search(r'[\[(（]\d{1,2}[\])）]|\*', line):
                warn(f'03 {lang}.txt còn chỉ mục chú thích', n)
    if not poem and f'**{len(rows)}**' not in (work / 'BAO_CAO.md').read_text(encoding='utf-8'):
        err('BAO_CAO.md không ghi đúng số cặp', len(rows))
    return len(rows) - len(titles), errors, warnings


def sample_path(root, code):
    return root / 'tu_kiem_tra' / f'{code}_mau.csv'


def sample(root, code):
    path = sample_path(root, code)
    if path.exists():
        return f'{path} đã có, giữ nguyên để không mất kết quả chấm'
    rows = tsv_rows(work_dir(root, code), code)
    pool = [i for i in range(len(rows)) if i + 1 not in headings(root, code)]
    picked = sorted(random.Random(SEED).sample(pool, min(SAMPLE_SIZE, len(pool))))
    path.parent.mkdir(exist_ok=True)
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        out = csv.writer(f)
        out.writerow(['dong_tsv', *columns(code), 'ket_qua', 'ghi_chu'])
        out.writerows([i + 1, *rows[i], '', ''] for i in picked)
    return f'đã ghi {path} ({len(picked)} cặp)'


def score(root, code):
    path = sample_path(root, code)
    if not path.exists():
        return f'{code}: chưa có mẫu, chạy lệnh sample trước'
    text = path.read_text(encoding='utf-8-sig')
    delimiter = max(',;\t', key=text.split('\n', 1)[0].count)  # Excel may save with ; or tab
    graded = list(csv.DictReader(text.splitlines(), delimiter=delimiter))
    marks = [r['ket_qua'].strip().upper() for r in graded]
    bad = [r['dong_tsv'] for r, m in zip(graded, marks) if m and m not in VERDICTS]
    if bad:
        return f'{code}: giá trị ket_qua lạ ở dòng TSV {", ".join(bad)} (chỉ nhận {", ".join(VERDICTS)})'
    done = [m for m in marks if m]
    if len(done) < len(marks):
        return f'{code}: mới chấm {len(done)}/{len(marks)} cặp'
    wrong = sum(m != 'OK' for m in done)
    rate = wrong / len(done)
    detail = ', '.join(f'{v} {done.count(v)}' for v in VERDICTS[1:])
    return (f'{code}: kiểm {len(done)} cặp ngẫu nhiên, lỗi {wrong} ({rate:.1%}; {detail}). '
            f'{"Đạt" if rate <= 0.30 else "KHÔNG đạt"} ngưỡng 30%.')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) != 3 or sys.argv[1] not in ('check', 'sample', 'score'):
        sys.exit(__doc__)
    command, root = sys.argv[1], Path(sys.argv[2])
    failed = False
    for code in WORKS:
        if command == 'sample':
            print(sample(root, code))
        elif command == 'score':
            print(score(root, code))
        else:
            count, errors, warnings = check(root, code)
            failed |= bool(errors)
            print(f'== {code}: {count} cặp, {len(errors)} loại lỗi, {len(warnings)} loại cảnh báo')
            for label, found in (('LỖI', errors), ('xem lại', warnings)):
                for name, where in found.items():
                    shown = ', '.join(map(str, where[:15])) + (' …' if len(where) > 15 else '')
                    print(f'  [{label}] {name}: {len(where)} — {shown}')
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
