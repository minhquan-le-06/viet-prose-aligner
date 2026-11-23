# Thơ văn Trạng Bùng: hướng dẫn OCR + review

Sách này có Hán và Việt **chung một PDF**. Các bài đã được cắt sẵn thành hai PDF nhỏ, chỉ giữ phần cần OCR:
- `han.pdf`: chữ Hán của từng bài.
- `vi.pdf`: **Phiên âm**, **Dịch nghĩa** và **Dịch thơ** của từng bài (cùng một luồng OCR tiếng Việt).
Chú thích cuối trang, số trang, URL, lời tựa/phụ lục đã bị bỏ. Bạn không phải cắt gì. Cách làm như hai quyển trước:
upload lên Kaggle, chạy, tải kết quả về, review.

## Bạn nhận được (một trong ba file `tbung-phan1.zip`, `tbung-phan2.zip`, `tbung-phan3.zip`)
Mỗi người nhận một phần sách, chỉ chạy phần của mình:
| Phần | Bài |
|---|---|
| 1 | T001–T052 |
| 2 | T053–T105 |
| 3 | T106–T160 |

Trong mỗi file có:
| File | Dùng để |
|---|---|
| `HUONG_DAN_TBUNG.md` | file này |
| `kaggle_ocr_tbung.ipynb` | notebook import vào Kaggle, chạy cả Hán lẫn phiên âm |
| `tbung-dataset.zip` | dataset Kaggle (có sẵn bản Hán `zh/` và phiên âm `vi/`) |

## 0. Chuẩn bị (một lần)
1. Pull git `main`, cài lại: `pip install -e ".[dev]"` trong `ocr-zh`, `pip install -e .` trong `ocr-vi`.
2. Giải nén `tbung-phan*.zip` lấy `tbung-dataset.zip`, rồi giải nén tiếp vào **thư mục gốc của repo** thành `tbung-ocr/` (cần PDF `tbung-ocr/zh/han.pdf` và
   `tbung-ocr/vi/vi.pdf` cho bước review; thư mục này đã được git bỏ qua).

## 1. OCR trên Kaggle (một lần chạy cho cả Hán và phiên âm)
1. kaggle.com → *Datasets → New Dataset*: upload **nguyên file `tbung-dataset.zip`** (lấy từ `tbung-phan*.zip`; Kaggle tự giải nén), đặt tên
   `tbung-ocr`, để **Private**.
2. *Code → New Notebook → File → Import Notebook*: chọn `kaggle_ocr_tbung.ipynb`.
   *Add Input* gắn dataset `tbung-ocr` (gỡ mọi input khác), chọn **GPU T4 x2**, bật **Internet**, *Save & Run All*.
   Không sửa gì trong notebook. Nó chạy bản Hán trước, rồi bản phiên âm.
3. Chạy xong, tab Output tải **`bundle_han.zip`** và **`bundle_vi.zip`** về.
   Cả hai bản mất khoảng 8 giờ; notebook tự dừng sau khoảng 10 giờ và vẫn ghi bundle. Chưa xong thì gắn output lần trước vào input rồi chạy lại,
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
- Bản Việt có 3 loại vùng của mỗi bài: Phiên âm, Dịch nghĩa, Dịch thơ. Mỗi vùng bắt đầu bằng dòng nhãn
  ("Phiên âm:", "Dịch nghĩa:", "Dịch thơ:"), nhãn đó cũng được đếm là dòng 1. Cột `region_part` trong `lines.jsonl`
  ghi vùng nào (`pa`, `dn`, `dt`). Không cần sửa dòng nhãn hay số trang.
- Chữ nhỏ nâng (¹ ² ³) trong Dịch nghĩa/Dịch thơ là số chú thích, hệ thống tự bỏ; nếu còn sót thì xóa tay.

Sửa xong, chạy lại lệnh `export` ở mục 2 (thêm `--reviews review/tbung/<tên-bạn>.json` cho bản phiên âm) để ra
`lines.jsonl` cuối cùng (có cột `item_id`, `source_page`).

## 4. Gửi lại
Gửi cho người tổng hợp (một lần, qua chat riêng):
- `review/tbung/<tên-bạn>.json` (file review)
- `out/tbung-zh/lines.jsonl` và `out/tbung-vi/lines.jsonl` (kết quả sau review)
- Ghi rõ đã làm phần nào (1, 2 hoặc 3). Người tổng hợp sẽ ghép ba phần lại.

## Khi gặp sự cố
- 6 bài khó (số dòng Hán ≠ số dòng phiên âm theo vùng cắt): T058, T061, T087, T140, T152, T153. Gặp thì cứ làm tay,
  báo lại nhóm.
- `ocr-zh status --workdir work/tbung-zh` xem số vùng đã đọc.
