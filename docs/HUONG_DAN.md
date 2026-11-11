# Hướng dẫn làm việc (3 người)

Sách: `Hoan Châu Ký_vi.pdf` (129 trang). Trang 7–70 đã OCR nhưng **chưa ai review**; trang 71–129 chưa OCR.
Số trang là số trang PDF (bắt đầu từ 1).

## Phân công

Mỗi người 41 trang: review một khoảng đã OCR, rồi OCR + review một khoảng chưa OCR.

| Người | Review (đã OCR) | OCR rồi review (chưa OCR) |
|---|---|---|
| 1 | 7–27 | 71–90 |
| 2 | 28–48 | 91–110 |
| 3 | 49–70 | 111–129 |

Các khoảng không chồng nhau nên không bị xung đột khi merge. Không sửa trang của người khác.

## Chuẩn bị (một lần)

1. Lấy file PDF từ nhóm (không commit lên git), đặt vào `docs/pdf/` với đúng tên `Hoan Châu Ký_vi.pdf`.
2. Cài đặt, Python ≥ 3.10:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -e .
   ```
   Chỉ cần `pip install -e ".[ocr]"` nếu OCR trên máy (cần GPU cho `hunyuan`/`qwen`, xem README).
3. Tạo nhánh riêng: `git checkout -b <tên-bạn>/ocr`

## 1. OCR trang chưa có (khoảng "chưa OCR" của bạn)

Khuyến nghị dùng Kaggle (GPU T4 x2), các bước đầy đủ ở [README, mục Kaggle](../README.md#chạy-trên-kaggle-khuyến-nghị):

```bash
ocr-vi pack kaggle_upload --pdf "docs/pdf/Hoan Châu Ký_vi.pdf" --pages 71-90
```

Tải `kaggle_upload/` lên Kaggle làm dataset riêng tư, chạy `notebooks/kaggle_ocr_vi.ipynb`, tải `bundle_vi.zip`, rồi:

```bash
ocr-vi import bundle_vi.zip --workdir work
```

Hoặc OCR trên máy: `ocr-vi run --pdf "docs/pdf/Hoan Châu Ký_vi.pdf" --pages 71-90 --workdir work`.

## 2. Review

```bash
ocr-vi export --workdir work --out out
ocr-vi review --workdir work --out out --pdf "docs/pdf/Hoan Châu Ký_vi.pdf"
```

Trang mở ở http://127.0.0.1:8765/ và liệt kê **mọi** dòng bị đánh dấu nghi ngờ, kể cả các trang ngoài phần của bạn.
Chỉ làm các dòng có "tr.N" nằm trong khoảng của bạn.
Sửa ô soạn rồi Enter (lưu và sang dòng tiếp); Alt+1..4 dùng nguyên một bản đọc; Ctrl+←/→ đổi dòng.
Xong thì bấm **Apply** để ghi vào `work/ocr` và bỏ cờ.

## 3. Nộp bài

Chỉ commit kết quả OCR và review (`work/ocr`, `work/ocr_alt`), không commit `out/`, PDF hay `.zip`:

```bash
git add work/ocr work/ocr_alt
git commit -m "OCR + review trang 71-90"
git push -u origin HEAD
```

Mở Pull Request vào `main`. Khi cả ba đã merge, chạy `ocr-vi export` để ra văn bản cuối ở `out/03_text_sach/viet.txt`.
