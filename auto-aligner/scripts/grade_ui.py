"""UI chấm các dòng mẫu còn trống ket_qua. python grade_ui.py [thư_mục_deliver] -> http://localhost:8820"""
import csv, html, io, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

import selfcheck

D = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / 'Downloads' / 'deliver_v02')
CODES = ('VPR_01', 'VPR_02', 'VPR_04')


def load(code):
    text = (D / f'tu_kiem_tra/{code}_mau.csv').read_text(encoding='utf-8-sig')
    d = max(',;\t', key=text.split('\n', 1)[0].count)
    rows = [r for r in csv.reader(io.StringIO(text), delimiter=d) if r]
    if 'ghi_chu' not in rows[0]:
        rows[0].append('ghi_chu')
    return [r + [''] * (len(rows[0]) - len(r)) for r in rows], d


def save(code, line, verdict, note):
    rows, d = load(code)
    head = rows[0]
    row = next(r for r in rows[1:] if r and r[0] == line)
    row[head.index('ket_qua')], row[head.index('ghi_chu')] = verdict, note
    out = io.StringIO()
    csv.writer(out, delimiter=d).writerows(rows)
    (D / f'tu_kiem_tra/{code}_mau.csv').write_bytes(b'\xef\xbb\xbf' + out.getvalue().encode('utf-8'))


# Các dòng đang chờ chấm, chốt lúc khởi động để chấm rồi vẫn sửa lại được.
TODO = [(c, r[0]) for c in CODES for rows in [load(c)[0]] for r in rows[1:] if r and not r[rows[0].index('ket_qua')].strip()]


def page():
    cards, left = [], 0
    for code, line in TODO:
        rows = load(code)[0]
        head = rows[0]
        row = next(r for r in rows[1:] if r and r[0] == line)
        verdict, note = row[head.index('ket_qua')], row[head.index('ghi_chu')]
        left += not verdict
        tsv = selfcheck.tsv_rows(selfcheck.work_dir(D, code), code)
        n = int(line)
        context = ''.join(
            f'<tr class="{"hit" if i == n else ""}"><td>{i}</td><td class="han">{html.escape(tsv[i-1][0])}</td>'
            f'<td>{html.escape(tsv[i-1][1])}</td></tr>' for i in range(max(1, n - 2), min(len(tsv), n + 2) + 1))
        buttons = ''.join(f'<button name="v" value="{v}" class="{"on" if v == verdict else ""}">{v}</button>'
                          for v in selfcheck.VERDICTS)
        cards.append(f'<section id="{code}-{line}"><h2>{code} · dòng {line} {"✓ " + verdict if verdict else ""}</h2>'
                     f'<table>{context}</table><form method="post"><input type="hidden" name="c" value="{code}">'
                     f'<input type="hidden" name="n" value="{line}">'
                     f'<input name="note" placeholder="ghi chú (tuỳ chọn)" value="{html.escape(note)}">{buttons}</form></section>')
    return f"""<!doctype html><meta charset="utf-8"><title>Chấm lại mẫu</title><style>
body{{font:16px system-ui;max-width:1000px;margin:auto;padding:16px}}table{{border-collapse:collapse;width:100%}}
td{{border:1px solid #ccc;padding:6px;vertical-align:top}}tr:not(.hit){{color:#888}}.hit{{background:#fff6cc}}
.han{{width:40%;font-size:19px}}input[name=note]{{width:40%;padding:6px}}button{{margin:8px 4px;padding:6px 14px}}
button.on{{background:#176;color:#fff}}</style>
<h1>Còn {left}/{len(TODO)} dòng chưa chấm</h1><p>Chấm dòng tô vàng; dòng mờ là ngữ cảnh. Bấm nút là lưu ngay vào CSV.</p>
{''.join(cards)}"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = page().encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        form = parse_qs(self.rfile.read(int(self.headers['Content-Length'])).decode('utf-8'))
        code, line, verdict = form['c'][0], form['n'][0], form.get('v', [''])[0]
        # chỉ nhận form từ chính trang này
        origin = self.headers.get('Origin', '')
        if (code, line) in TODO and verdict in selfcheck.VERDICTS and origin.endswith(':8820'):
            save(code, line, verdict, form.get('note', [''])[0])
        self.send_response(303)
        self.send_header('Location', f'/#{code}-{line}')
        self.end_headers()


if __name__ == '__main__':
    print(f'{len(TODO)} dòng chờ chấm: http://localhost:8820')
    HTTPServer(('127.0.0.1', 8820), Handler).serve_forever()
