# Thơ văn Trạng Bùng: hướng dẫn OCR + review

Có 3 phần (xem bảng dưới): phần 1–2 chỉ chạy lại OCR Hán, phần 3 chạy từ đầu cả Hán lẫn phiên âm.

Sách này có Hán và Việt **chung một PDF**. Các bài đã được cắt sẵn thành hai PDF nhỏ, chỉ giữ phần cần OCR:
- `han.pdf`: chữ Hán của từng bài (các vùng bài thơ, dịch nghĩa, dịch thơ).
- `vi.pdf`: **Phiên âm**, **Dịch nghĩa** và **Dịch thơ** của từng bài (cùng một luồng OCR tiếng Việt).

Chú thích cuối trang, số trang, URL, lời tựa/phụ lục đã bị bỏ. Bạn không phải cắt gì.
Cách làm giống hai quyển trước: upload lên Kaggle, chạy, tải kết quả về, review.

## Bạn nhận được
Mỗi người nhận một phần sách, chỉ làm phần của mình:

| Phần | Bài | Việc cần làm |
|---|---|---|
| 1 | T001–T052 | chỉ chạy lại OCR Hán |
| 2 | T053–T105 | chỉ chạy lại OCR Hán |
| 3 | T106–T160 | chạy từ đầu: OCR Hán + phiên âm |

Trong file `tbung-phan{N}.zip` có:

| File | Dùng để |
|---|---|
| `HUONG_DAN_TBUNG.md` | file này |
| `kaggle_ocr_tbung.ipynb` | notebook import vào Kaggle |
| `tbung-dataset.zip` | dataset Kaggle (có cả `zh/` và `vi/`) |

## 0. Chuẩn bị (một lần)
1. Pull git `main`, cài lại: `pip install -e ".[dev]"` trong `ocr-zh`, `pip install -e .` trong `ocr-vi`.
2. Giải nén `tbung-phan{N}.zip` lấy `tbung-dataset.zip`, rồi giải nén tiếp vào **thư mục gốc của repo** thành `tbung-ocr/`.
   Sau bước này phải có `tbung-ocr/zh/han.pdf` và `tbung-ocr/vi/vi.pdf`. Thư mục này đã được git bỏ qua.

## 1. OCR trên Kaggle
1. kaggle.com → *Datasets → New Dataset*: upload **nguyên file `tbung-dataset.zip`** (Kaggle tự giải nén), đặt tên `tbung-ocr`, để **Private**.
   Nếu đã có dataset `tbung-ocr` từ lần trước, chọn *New Version* và upload lại file này.
2. *Code → New Notebook → File → Import Notebook*: chọn `kaggle_ocr_tbung.ipynb`.
   *Add Input* gắn dataset `tbung-ocr` (gỡ mọi input khác), chọn **GPU T4 x2**, bật **Internet**, *Save & Run All*.
   Không sửa gì trong notebook.
3. Notebook chạy bản Hán trước, rồi bản phiên âm. Cả hai mất khoảng 8 giờ; notebook tự dừng sau khoảng 10 giờ và vẫn ghi bundle.
   Tab Output tải về: **`bundle_han.zip`** và **`bundle_vi.zip`**.
   Nếu notebook dừng giữa chừng (quá giờ), gắn output lần trước vào input rồi chạy lại: phần đã xong được bỏ qua.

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
- Mỗi vùng ảnh OCR có các dòng được **đánh số 1, 2, 3… từ trên xuống**. UI ghi "dòng N", bạn đếm từ trên xuống trong ảnh để tìm đúng dòng.
- Bài thơ có tiêu đề và 8 câu (thất ngôn); mỗi câu là một dòng, đọc **từ trái sang phải, từ trên xuống**. Nếu thấy thứ tự lạ hoặc số dòng không khớp, ghi chú lại cho nhóm.
- Bản Hán **không có dấu câu** cho thơ: đừng thêm dấu câu.
- Dòng có cờ **`row_drift`** nghĩa là dòng đó đọc không giống một câu thơ (bị xuống dòng hoặc sai độ dài); hãy đối chiếu với ảnh và sửa tay.
- Dòng có cờ **`suspect_item`** nghĩa là cả bài đó OCR có vẻ bị bịa chữ (thường là bài tựa văn xuôi dài). Với bài này gõ lại từ ảnh thay vì sửa từng chữ.
- Bản phiên âm có 3 loại vùng của mỗi bài: Phiên âm, Dịch nghĩa, Dịch thơ. Mỗi vùng bắt đầu bằng dòng nhãn ("Phiên âm:", "Dịch nghĩa:", "Dịch thơ:"), nhãn đó cũng được đếm là dòng 1. Cột `region_part` trong `lines.jsonl` ghi vùng nào (`pa`, `dn`, `dt`). Không cần sửa dòng nhãn hay số trang.
- Chữ nhỏ nâng (¹ ² ³) trong Dịch nghĩa/Dịch thơ là số chú thích, hệ thống tự bỏ; nếu còn sót thì xóa tay.

Sửa xong, chạy lại lệnh `export` ở mục 2 (bản phiên âm thêm `--reviews review/tbung/<tên-bạn>.json`) để ra `lines.jsonl` cuối cùng (có cột `item_id`, `source_page`).

## 4. Gửi lại
Gửi cho người tổng hợp (một lần, qua chat riêng):
- `review/tbung/<tên-bạn>.json` (file review)
- `out/tbung-zh/lines.jsonl` và `out/tbung-vi/lines.jsonl`
- Ghi rõ đã làm phần nào (1, 2 hoặc 3). Người tổng hợp sẽ ghép ba phần lại.

## Khi gặp sự cố
- 6 bài khó (số dòng Hán khác số dòng phiên âm theo vùng cắt): T058, T061, T087, T140, T152, T153. Gặp thì làm tay, báo lại nhóm.
- Xem tiến độ: `python -X utf8 -m ocr_zh.cli status --workdir work/tbung-zh`.
