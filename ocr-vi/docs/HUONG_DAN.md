# Hướng dẫn làm việc (3 người)

Sách: `Hoan Châu Ký_vi.pdf` (bản tiếng Việt, 129 trang). Số trang là số trang PDF (bắt đầu từ 1).
Hiện trang 7–70 đã OCR (chưa review), trang 71–129 chưa OCR.
Mọi lệnh bên dưới chạy trong thư mục `ocr-vi/` của repo.

## Phân công

Mỗi người một khoảng liền nhau, 41 trang, làm cả OCR lẫn review:

| Người | Khoảng trang | Đã OCR sẵn (chỉ review) | Chưa OCR (OCR rồi review) |
|---|---|---|---|
| 1 | 7–47 | 7–47 | không |
| 2 | 48–88 | 48–70 | 71–88 |
| 3 | 89–129 | không | 89–129 |

Các khoảng không chồng nhau nên merge không xung đột. Không sửa trang của người khác.

## Chuẩn bị (một lần)

1. Lấy file PDF từ nhóm (không commit lên git), đặt vào `docs/pdf/` với đúng tên `Hoan Châu Ký_vi.pdf`.
2. Cài đặt, Python ≥ 3.10:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -e .
   ```
   OCR trên máy cần thêm `pip install -e ".[ocr]"`. Kaggle tự cài, máy bạn không cần.
3. Tạo nhánh riêng: `git checkout -b <tên-bạn>/ocr`

## 1. OCR các trang chưa có

Bỏ qua bước này nếu cả khoảng của bạn đã OCR (người 1). Dưới đây ví dụ trang 71–88; thay bằng khoảng chưa OCR của bạn.

### Cách A: Kaggle (khuyến nghị, GPU T4 x2, đủ cả ba bản đọc)

1. Đóng gói PDF và khoảng trang:
   ```bash
   ocr-vi pack kaggle_upload --pdf "docs/pdf/Hoan Châu Ký_vi.pdf" --pages 71-88
   ```
2. Tải thư mục `kaggle_upload/` lên Kaggle thành dataset **riêng tư** (giao diện web, hoặc Kaggle CLI: tạo
   `kaggle_upload/dataset-metadata.json` = `{"title": "ocr-vi-upload", "id": "<user>/ocr-vi-upload", "licenses": [{"name": "other"}]}`
   rồi `kaggle datasets create -p kaggle_upload`).
3. Mở `notebooks/kaggle_ocr_vi.ipynb` trên Kaggle, gắn dataset, chọn **GPU T4 x2**, bật **Internet**, *Save & Run All*.
   Không cần sửa notebook; trang và bản đọc lấy từ `job.json` trong dataset.
4. Xong thì tải `bundle_vi.zip` ở tab Output về và nạp vào `work/`:
   ```bash
   ocr-vi import bundle_vi.zip --workdir work
   ```

Thời gian khoảng 2 phút/trang (41 trang ≈ 1,5 giờ). Notebook tự dừng sau 11 giờ và vẫn ghi bundle; chạy tiếp thì
gắn output lần trước (hoặc tải `bundle_vi.zip` lên làm dataset) rồi chạy lại, trang đã xong được bỏ qua.

### Cách B: trên máy

```bash
ocr-vi run --pdf "docs/pdf/Hoan Châu Ký_vi.pdf" --pages 71-88 --workdir work
```

Không có GPU thì chỉ chạy bản `vietocr` (khoảng 4 phút/trang), ít chính xác hơn Kaggle. Sau này `import` bundle có
đủ ba bản đọc rồi chạy lại lệnh `run` để ghép (trang đã có không đọc lại).

## 2. Review

```bash
ocr-vi export --workdir work --out out
ocr-vi review --workdir work --out out --pdf "docs/pdf/Hoan Châu Ký_vi.pdf"
```

Trang mở ở http://127.0.0.1:8765/ và liệt kê **mọi** dòng bị đánh dấu nghi ngờ, kể cả trang ngoài phần của bạn.
Chỉ làm các dòng có "tr.N" nằm trong khoảng của bạn.
Sửa ô soạn rồi Enter (lưu và sang dòng tiếp); Alt+1..4 dùng nguyên một bản đọc; Ctrl+←/→ đổi dòng.
Xong thì bấm **Apply** để ghi vào `work/ocr` và bỏ cờ.

## 3. Nộp bài

Chỉ nộp kết quả OCR và review (`work/ocr`, `work/ocr_alt`), không nộp `out/`, PDF hay `.zip` lên git.

**Cách 1: Pull Request (mặc định)**

```bash
git add work/ocr work/ocr_alt
git commit -m "OCR + review trang 48-88"
git push -u origin HEAD
```

Mở Pull Request vào `main`.

**Cách 2: file zip (dự phòng khi merge lỗi)**

```bash
ocr-vi bundle nop_<tên-bạn>.zip --workdir work --pages 48-88
```

Gửi file zip cho người gom. Người gom nạp lần lượt từng file rồi export:

```bash
ocr-vi import nop_<tên>.zip --workdir work
ocr-vi export --workdir work --out out
```

Khi cả ba đã nộp, văn bản cuối là `out/03_text_sach/viet.txt`.
