"""One self-contained Windows review package for Thượng sĩ ngữ lục: poems (tsnl-tho) and prose (tsnl-van).

    human-labelling/.venv/Scripts/python.exe -X utf8 human-labelling/package/make_tsnl_package.py

Output: tsnl-ket-qua.zip at the repo root. Rebuilding after a new `prep` run changes unit ids.
"""
from __future__ import annotations

import pickle
import sys
import zipfile
from pathlib import Path

from human_labelling.loader import Fitter, load_params

from make_packages import HERE, REPO, SKIP, WORK_FILES, copy, runtime
import shutil

TOP = "tsnl-align-review"

RUN = '''"""run.py tho | van: open a review UI; run.py pack: zip the saved reviews to send back."""
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "human-labelling" / "src"), str(ROOT / "auto-aligner" / "src")]
REVIEW = ROOT / "human-labelling" / "review"
NAME = ROOT / "reviewer.txt"


def reviewer() -> str:
    name = NAME.read_text(encoding="utf-8").strip() if NAME.exists() else ""
    while not name:
        name = "".join(c for c in input("Ten cua ban (khong dau, vd: an): ") if c.isalnum() or c in "-_")
        NAME.write_text(name, encoding="utf-8")
    return name


def pack() -> None:
    files = sorted(p for p in REVIEW.rglob("*") if p.suffix in (".json", ".jsonl"))
    if not files:
        print("Chua co gi duoc luu. Trong UI, bam Luu (Ctrl+S) truoc.")
        return
    out = ROOT / f"ketqua_tsnl_{reviewer()}_{time.strftime('%m%d_%H%M')}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, p.relative_to(REVIEW).as_posix())
    print(f"Da tao: {out} ({len(files)} file). Gui file nay cho nguoi tong hop.")


def serve(which: str) -> int:
    from human_labelling.cli import main

    book = "tsnl-" + which
    port = {"tho": "8771", "van": "8772"}[which]
    args = ["serve", "--book", book, "--work", str(ROOT / "auto-aligner" / "work" / book),
            "--review", str(REVIEW / book), "--reviewer", reviewer(), "--port", port,
            "--cache", str(ROOT / "cache" / book)]
    if which == "tho":
        args += ["--book-pdf", str(ROOT / "sach_goc.pdf")]
    else:
        args += ["--vi-lines", str(ROOT / "ocr-vi" / "out" / "tsnl-van-vi" / "lines.jsonl"),
                 "--zh-lines", str(ROOT / "ocr-zh" / "out" / "tsnl-zh" / "lines.jsonl"),
                 "--vi-pdf", str(ROOT / "sach_goc.pdf"), "--zh-pdf", str(ROOT / "han_van.pdf")]
    print(f"Dang mo http://localhost:{port}  (giu cua so nay mo; dong cua so la tat)")
    return main(args + sys.argv[2:])


if sys.argv[1] == "pack":
    pack()
else:
    sys.exit(serve(sys.argv[1]))
'''

BAT = '@echo off\ncd /d "%~dp0"\n"%~dp0python\\python.exe" -X utf8 -I "%~dp0run.py" {arg}\npause\n'

GUIDE = """REVIEW GIÓNG HÁN – VIỆT: THƯỢNG SĨ NGỮ LỤC (Windows 64-bit, không cần cài gì)

1. Giải nén TOÀN BỘ file zip ra một thư mục (đừng chạy ngay trong cửa sổ zip).
2. Chạy 1_THO.bat (40 bài thơ) hoặc 2_VAN_XUOI.bat (Đối cơ = tiết 1.1, Tụng cổ = tiết 1.2).
   Lần đầu nhập tên. Trình duyệt tự mở. Windows chặn: More info > Run anyway.
   Giữ cửa sổ đen mở trong lúc làm.
3. LƯU thường xuyên (Ctrl+S). Chưa lưu thì mất khi đóng.
4. Xong: chạy 3_DONG_GOI_KET_QUA.bat, gửi file ketqua_tsnl_<tên>_<ngày>.zip cho người tổng hợp.

Bản máy chưa được người nào duyệt: xem mọi hàng, kể cả hàng "auto".

PHẦN THƠ
Mỗi hàng là một câu Hán, kèm phiên âm, dịch nghĩa, dịch thơ. Kiểm tra các ô cùng hàng đúng là cùng một câu;
sai thì chuyển dòng; chữ OCR sai thì sửa. Cột "Khác" không vào kết quả.
Phím: mũi tên chọn dòng · Alt+↑↓ chuyển hàng · 1/2/3/0 đổi cột · E sửa (Ctrl+Enter tách xuống hàng dưới) · N thêm dòng trống · J nối · M ghi chú ·
F đã duyệt bài · Ctrl+Z hoàn tác · O / P bài trước / sau · A gợi ý · H / V xem trang sách.

PHẦN VĂN XUÔI
Hán làm chuẩn: mỗi hàng là một hoặc vài câu Hán và đoạn Việt tương ứng. Câu Hán không được dịch thì để trống Việt.
- Nhiều đoạn đối đáp Hán thiếu dấu nên hàng còn dài (tới 8 vế Việt): tách bằng phím s.
- Dấu 。 trong chữ Hán là của người duyệt OCR, bản khắc gốc không có.
- Vài chỗ in 曰 nhưng đang ghi 日 (quanh trang 928): gặp thì sửa bằng phím e.
Phím: a / Enter đúng · ↑ ↓ hàng trước / sau · ← → đẩy vế Hán · Shift+← → đẩy đơn vị Việt ·
m / Backspace gộp · s tách · e sửa · Delete rác · u hoàn tác · o xem trang PDF · F xong tiết.
"""


def main() -> int:
    out = REPO / "tsnl-ket-qua.zip"
    if out.exists():
        raise SystemExit(f"{out} exists - remove it first")
    base = REPO / "dist" / "tsnl-review" / "_base"
    shutil.rmtree(base, ignore_errors=True)
    runtime(base / "python")
    # run.py sets sys.path itself; the app/ paths of the shared runtime do not apply to this layout
    (base / "python" / "Lib" / "site-packages" / "app.pth").unlink()
    for proj, pkg in (("human-labelling", "human_labelling"), ("auto-aligner", "auto_aligner")):
        shutil.copytree(REPO / proj / "src" / pkg, base / proj / "src" / pkg, ignore=SKIP)
    copy(REPO / "auto-aligner" / "data" / "hanviet" / "hanviet.tsv",
         base / "auto-aligner" / "data" / "hanviet" / "hanviet.tsv")

    tho = REPO / "auto-aligner" / "work" / "tsnl-tho"
    for p in tho.glob("0*.jsonl"):
        copy(p, base / "auto-aligner" / "work" / "tsnl-tho" / p.name)
    van = REPO / "auto-aligner" / "work" / "tsnl-van"
    van_out = base / "auto-aligner" / "work" / "tsnl-van"
    for f in WORK_FILES:
        copy(van / f, van_out / f)
    fitter = Fitter(van / "04_signals.npz", params=load_params(van), cache=REPO / "human-labelling" / ".cache" / "tsnl-van")
    fitter.done.wait()
    if fitter.error:
        raise fitter.error
    (van_out / "pots.pkl").write_bytes(pickle.dumps(dict(fitter.pots), protocol=pickle.HIGHEST_PROTOCOL))

    for rel in ("ocr-vi/out/tsnl-van-vi/lines.jsonl", "ocr-zh/out/tsnl-zh/lines.jsonl",
                "ocr-vi/out/tsnl-tho-vi/lines.jsonl", "ocr-zh/out/tsnl-tho-zh/lines.jsonl",
                "ocr-vi/work/tsnl-tho-vi/vi.pdf", "ocr-vi/work/tsnl-tho-vi/tbung_regions.json",
                "ocr-zh/work/tsnl-tho-zh/han.pdf", "ocr-zh/work/tsnl-tho-zh/tbung_regions.json"):
        copy(REPO / rel, base / rel)
    copy(REPO / "ocr-vi" / "kaggle_upload_tsnl" / "vi.pdf", base / "sach_goc.pdf")  # the whole scanned book
    copy(REPO / "ocr-zh" / "kaggle_upload_tsnl" / "han.pdf", base / "han_van.pdf")

    crlf = lambda s: s.replace("\n", "\r\n")
    (base / "run.py").write_text(RUN, encoding="utf-8")
    for name, arg in (("1_THO.bat", "tho"), ("2_VAN_XUOI.bat", "van"), ("3_DONG_GOI_KET_QUA.bat", "pack")):
        (base / name).write_bytes(crlf(BAT.format(arg=arg)).encode("ascii"))
    (base / "HUONG_DAN.txt").write_bytes(crlf(GUIDE).encode("utf-8-sig"))

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in sorted(base.rglob("*")):
            if p.is_file():
                z.write(p, f"{TOP}/{p.relative_to(base).as_posix()}")
    shutil.rmtree(base)
    print(f"{out}  {out.stat().st_size / 1e6:.0f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
