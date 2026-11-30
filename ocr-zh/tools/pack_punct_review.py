"""Self-contained zip for a review of one book: every line but the noise, with all its flags, the page images and
the review UI itself (a reviewer needs Python, not the repo and not Pillow).

python -X utf8 tools/pack_punct_review.py khoa-hu-luc <dest.zip> "<tên sách>" [page:idx,...]
The last argument names junk columns that the export still takes for text; they are left out too.
Text and indices are those of out/<book>/lines.jsonl, so the returned review/<name>.json can be applied with
`ocr-zh export --reviews review/<book>` as long as the machine text has not changed."""
from __future__ import annotations

import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ocr_zh.review.core import MUST_CHAR, flag_type  # noqa: E402
from ocr_zh.review.png1 import write_1bit  # noqa: E402

BAT = """@echo off\r
cd /d "%~dp0"\r
set PYTHONPATH=%~dp0app\r
set /p TEN=Ten cua ban (khong dau, vd GiaHuy): \r
if "%TEN%"=="" set TEN=review\r
set PY=\r
python -c "import sys; sys.exit(sys.version_info[:2] < (3, 9))" >nul 2>nul && set PY=python\r
if not defined PY py -3 -c "import sys" >nul 2>nul && set PY=py -3\r
if not defined PY echo Khong tim thay Python 3.9 tro len. Cai tai python.org roi chay lai.\r
if not defined PY goto het\r
%PY% -X utf8 -m ocr_zh.review --out out --work work --port 8771 --state review/%TEN%.json\r
:het\r
pause\r
"""
GUIDE = """# Soát dấu câu: {title} (bản Hán)

> **Việc của bạn: soát dấu 。 trên {n} cột nhãn `punct` và `both`.** Chữ sai cứ để nguyên.

## Mở giao diện
Cần Python 3.9 trở lên. Không cần cài thêm gì, không cần repo, không cần GPU.
1. Giải nén cả thư mục, đừng chạy thẳng trong file zip. Nếu còn mở bản cũ thì đóng cửa sổ đen của nó trước.
2. Windows: nhấp đúp `chay_review.bat`, gõ tên bạn (không dấu, không cách).
   macOS/Linux, chạy trong thư mục vừa giải nén: `PYTHONPATH=app python3 -X utf8 -m ocr_zh.review --out out --work work --port 8771 --state review/<tên>.json`
3. Trình duyệt mở http://127.0.0.1:8771/. Lần sau mở lại bằng **đúng tên đó** để làm tiếp.

## Cách soát
Sách chỉ in một loại dấu: **vòng tròn nhỏ 。**, thường ở mép phải cột, ngay dưới bên phải chữ. Khi nhìn ảnh:
- Ô chữ có 。 mà ảnh không có vòng: **xóa**. Máy có chỗ tự chấm câu theo nghĩa, có cột thừa 4 dấu liền.
- Ảnh có vòng mà ô chữ thiếu: **thêm** 。 ngay sau chữ đó.
- Không tự chấm câu theo nghĩa. Chỉ ghi dấu thấy trên ảnh. Vòng mờ, đứt nét mà vẫn nhận ra được thì tính là có.
- Chữ đậm lem, không chắc có vòng hay không: giữ nguyên.
- Đừng dùng ，、；：. Chữ lỗi và ghi chú nhỏ hai hàng: bỏ qua.
- Dấu nằm sau chữ cuối cột thì ghi ở cuối cột đó.

Xong một cột, kể cả khi không phải sửa gì, bấm **Xong & tiếp** (Ctrl+Enter).

## Thứ tự (ô chọn loại ở đầu danh sách)
1. `punct`, tích thêm **phải xem kỹ** ({must} cột, nhãn đỏ `punct !`): nhiều khả năng **thiếu dấu**.
2. `punct`, bỏ tích ({single} cột còn lại): dấu chỉ một máy thấy, chủ yếu tìm dấu **thừa**.
3. `both` ({both} cột): vừa nghi chữ vừa nghi dấu. Chỉ soát dấu.

Nhãn `char` ({char} cột) chỉ nghi lỗi chữ: bỏ qua. Cột không có cờ không bắt buộc; gặp dấu sai khi đọc ngữ cảnh thì cứ sửa.
Số trang trên giao diện là trang của bản Hán cắt sẵn (số in dưới trang lớn hơn 2).

## Gửi lại
Chỉ gửi file `review/<tên>.json` (không cần bấm Apply).
"""


def main(book: str, dest: str, title: str, junk: str = "") -> int:
    lines = [json.loads(x) for x in (ROOT / "out" / book / "lines.jsonl").read_text(encoding="utf-8").splitlines() if x]
    drop = set(filter(None, junk.split(",")))
    unknown = drop - {f"{ln['page']}:{ln['idx']}" for ln in lines}
    if unknown:
        raise SystemExit(f"no such line: {sorted(unknown)}")
    total = len(lines)
    lines = [ln for ln in lines if ln["kind"] != "noise" and f"{ln['page']}:{ln['idx']}" not in drop]
    pages = sorted({ln["page"] for ln in lines})
    top = f"{book}-punct-review/"
    count = Counter()
    for ln in lines:
        if ln["flags"] and ln["kind"] in ("body", "heading"):
            kind = flag_type(ln["flags"])
            count[kind + "!" if kind == "punct" and any(f in MUST_CHAR for f in ln["flags"]) else kind] += 1
    guide = GUIDE.format(title=title, n=count["punct"] + count["punct!"] + count["both"], must=count["punct!"],
                         single=count["punct"], both=count["both"], char=count["char"])
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(top + "HUONG_DAN.md", guide)
        z.writestr(top + "chay_review.bat", BAT)
        z.writestr(top + "review/.keep", "")
        z.writestr(top + "out/lines.jsonl", "".join(json.dumps(ln, ensure_ascii=False) + "\n" for ln in lines))
        z.write(ROOT / "src/ocr_zh/__init__.py", top + "app/ocr_zh/__init__.py")
        for name in ("__init__.py", "__main__.py", "core.py", "server.py", "png1.py", "review.html"):
            z.write(ROOT / "src/ocr_zh/review" / name, top + "app/ocr_zh/review/" + name)
        for p in pages:
            im = Image.open(ROOT / f"work/{book}/pages/han_{p:04d}.png").convert("L")
            im = im.point(lambda v: 255 if v >= 128 else 0).convert("1")      # the scan is 1-bit
            z.writestr(top + f"work/pages/han_{p:04d}.png", write_1bit(im.width, im.height, im.tobytes()))
    print(f"{dest}: {len(lines)} lines ({total - len(lines)} noise left out) on {len(pages)} pages, {dict(count)}, "
          f"{Path(dest).stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
