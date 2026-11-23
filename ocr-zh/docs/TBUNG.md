# Thơ văn Trạng Bùng: hướng dẫn OCR + review

Sách này có Hán và phiên âm **chung một PDF**. Các bài đã được cắt sẵn thành hai PDF nhỏ (chỉ còn vùng chữ Hán và vùng
phiên âm, bỏ dịch nghĩa/dịch thơ/chú thích/số trang). Bạn không phải cắt gì. Cách làm như hai quyển trước: upload
lên Kaggle, chạy, tải kết quả về, review.

## Bạn nhận được (`tbung-handover.zip`)
| File | Dùng để |
|---|---|
| `HUONG_DAN_TBUNG.md` | file này |
| `kaggle_ocr_tbung.ipynb` | notebook import vào Kaggle, chạy cả Hán lẫn phiên âm |
| `tbung-dataset.zip` | dataset Kaggle (có sẵn bản Hán `zh/` và phiên âm `vi/`) |

## 0. Chuẩn bị (một lần)
1. Pull git `main`, cài lại: `pip install -e ".[dev]"` trong `ocr-zh`, `pip install -e .` trong `ocr-vi`.
2. Giải nén `tbung-dataset.zip` vào **thư mục gốc của repo** thành `tbung-ocr/` (cần PDF `tbung-ocr/zh/han.pdf` và
   `tbung-ocr/vi/vi.pdf` cho bước review; thư mục này đã được git bỏ qua).

## 1. OCR trên Kaggle (một lần chạy cho cả Hán và phiên âm)
1. kaggle.com → *Datasets → New Dataset*: upload **nguyên file `tbung-dataset.zip`** (Kaggle tự giải nén), đặt tên
   `tbung-ocr`, để **Private**.
2. *Code → New Notebook → File → Import Notebook*: chọn `kaggle_ocr_tbung.ipynb`.
   *Add Input* gắn dataset `tbung-ocr` (gỡ mọi input khác), chọn **GPU T4 x2**, bật **Internet**, *Save & Run All*.
   Không sửa gì trong notebook. Nó chạy bản Hán trước, rồi bản phiên âm.
3. Chạy xong, tab Output tải **`bundle_han.zip`** và **`bundle_vi.zip`** về.
   Notebook tự dừng sau khoảng 10 giờ và vẫn ghi bundle. Chưa xong thì gắn output lần trước vào input rồi chạy lại,
   phần đã xong được bỏ qua.

## 2. Nạp kết quả vào máy
Bản Hán (trong thư mục `ocr-zh`):
```powershell
python -X utf8 -m ocr_zh.cli import bundle_han.zip --workdir work/tbung-zh --review-dir review/tbung
python -X utf8 -m ocr_zh.cli render --pdf ../tbung-ocr/zh/han.pdf --workdir work/tbung-zh
python -X utf8 -m ocr_zh.cli export --workdir work/tbung-zh --out out/tbung-zh --reviews review/tbung
```
(`render` dựng ảnh trang, bắt buộc chạy trước `export` và review.)

Bản phiên âm (trong thư mục `ocr-vi`):
```powershell
python -X utf8 -m ocr_vi.cli import bundle_vi.zip --workdir work/tbung-vi
python -X utf8 -m ocr_vi.cli export --workdir work/tbung-vi --out out/tbung-vi
```

## 3. Review
Bản Hán (trang mở ở http://127.0.0.1:8766/):
```powershell
python -X utf8 -m ocr_zh.review --out out/tbung-zh --work work/tbung-zh --state review/tbung/<tên-bạn>.json
```
Bản phiên âm (trang mở ở http://127.0.0.1:8765/):
```powershell
python -X utf8 -m ocr_vi.cli review --workdir work/tbung-vi --out out/tbung-vi --pdf ../tbung-ocr/vi/vi.pdf --state review/tbung/<tên-bạn>.json
```
Cách dùng giao diện giống hai quyển trước (xem `docs/HUONG_DAN.md`). Chỗ khác của sách này:
- Mỗi vùng ảnh OCR có các dòng được **đánh số 1, 2, 3… từ trên xuống**. Không cần quan tâm dòng nào là tiêu đề,
  chú thích hay thơ. UI ghi "dòng N", bạn chỉ cần đếm từ trên xuống trong ảnh để tìm đúng dòng đó.
  Bản Hán hiện nguyên vùng ảnh, bản phiên âm hiện ảnh từng dòng.
- Chữ Hán ở đây viết **ngang**, không có dấu câu: đừng thêm dấu câu cho bản Hán.
- Dòng có cờ **`suspect_item`** nghĩa là cả bài đó OCR có vẻ bị bịa chữ (thường là bài tựa văn xuôi dài).
  Với bài này hãy gõ lại từ ảnh thay vì sửa từng chữ.
- Chỉ cần Hán và phiên âm: không cần sửa dòng nhãn "Phiên âm:" hay số trang.

Sửa xong, chạy lại lệnh `export` ở mục 2 (thêm `--reviews review/tbung/<tên-bạn>.json` cho bản phiên âm) để ra
`lines.jsonl` cuối cùng (có cột `item_id`, `source_page`). Nộp file `review/tbung/<tên-bạn>.json` như hai quyển trước.

## Khi gặp sự cố
- 6 bài khó (số dòng Hán ≠ số dòng phiên âm theo vùng cắt): T058, T061, T087, T140, T152, T153. Gặp thì cứ làm tay,
  báo lại nhóm.
- `ocr-zh status --workdir work/tbung-zh` xem số vùng đã đọc.
