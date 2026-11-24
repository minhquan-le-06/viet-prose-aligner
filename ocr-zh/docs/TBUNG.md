# Thơ văn Trạng Bùng: OCR + review

Sách này có Hán và Việt **chung một PDF**. Các bài đã được cắt sẵn, bạn không phải cắt gì:
- `han.pdf`: chữ Hán của từng bài.
- `vi.pdf`: **Phiên âm, Dịch nghĩa, Dịch thơ** của từng bài (chung một luồng OCR tiếng Việt).

Chữ Hán trong sách in **ngang**: mỗi câu một hàng, đọc trái sang phải, trên xuống dưới. Bản cũ để model đọc cả bài một
lần nên có bài bị đọc theo cột. Bản mới cắt từng hàng rồi cho 3 model đọc riêng; hàng nào sai số chữ so với ảnh thì đọc
lại ngay trong lần chạy đó, rồi 3 model chấm chéo nhau.

## Chia phần
| Phần | Bài | Việc cần làm |
|---|---|---|
| 1 | T001–T052 (67 vùng Hán) | chạy lại OCR Hán; **giữ nguyên** kết quả OCR Việt đã chạy |
| 2 | T053–T105 (65 vùng Hán) | chạy lại OCR Hán; **giữ nguyên** kết quả OCR Việt đã chạy |
| 3 | T106–T159 (66 vùng Hán, 167 vùng Việt) | chạy từ đầu cả Hán và Việt |

T104 và T160 là mã trống, T108, T118, T144 đã gộp vào T107, T117, T143: không có mấy mã này là bình thường.

Mỗi người nhận một `tbung-phanN.zip` gồm hướng dẫn riêng của phần đó (`HUONG_DAN_TBUNG.md`), notebook `kaggle_ocr_tbung.ipynb`
và `tbung-dataset.zip`. Làm theo file hướng dẫn trong zip; dưới đây là các lệnh chung.

## Chuẩn bị
1. Pull git `main` rồi cài lại (bắt buộc, code đã đổi):
   ```powershell
   git pull
   pip install -e "ocr-zh[dev]"
   pip install -e ocr-vi
   ```
2. Giải nén `tbung-dataset.zip` vào `tbung-ocr/` ở gốc repo. Phần 1–2 giữ nguyên `tbung-ocr/vi/` cũ, và đổi tên kết quả Hán cũ
   (`ocr-zh/work/tbung-zh`, `ocr-zh/out/tbung-zh`, `ocr-zh/review/tbung`) trước khi nạp bản mới.

## Nạp kết quả
Bản Hán (trong `ocr-zh`):
```powershell
python -X utf8 -m ocr_zh.cli import <đường-dẫn>/bundle_han.zip --workdir work/tbung-zh --review-dir review/tbung
python -X utf8 -m ocr_zh.cli render --pdf ../tbung-ocr/zh/han.pdf --workdir work/tbung-zh
python -X utf8 -m ocr_zh.cli export --workdir work/tbung-zh --out out/tbung-zh --reviews review/tbung
```
(`render` dựng ảnh trang, bắt buộc chạy trước khi review.)

Bản Việt (trong `ocr-vi`):
```powershell
python -X utf8 -m ocr_vi.cli import <đường-dẫn>/bundle_vi.zip --workdir work/tbung-vi
python -X utf8 -m ocr_vi.cli export --workdir work/tbung-vi --out out/tbung-vi
```

## Review
Bản Hán (trong `ocr-zh`, mở http://127.0.0.1:8766/):
```powershell
python -X utf8 -m ocr_zh.review --out out/tbung-zh --work work/tbung-zh --state review/tbung/<tên-bạn>.json
```
Bản Việt (trong `ocr-vi`, mở http://127.0.0.1:8765/):
```powershell
python -X utf8 -m ocr_vi.cli review --workdir work/tbung-vi --out out/tbung-vi --pdf ../tbung-ocr/vi/vi.pdf --state review/tbung/<tên-bạn>.json
```

- Mỗi vùng ảnh có các dòng **đánh số 1, 2, 3… từ trên xuống**; đếm từ trên xuống trong ảnh để tìm đúng dòng N.
  Không cần quan tâm dòng nào là tiêu đề, chú thích hay thơ.
- Thơ Hán **không có dấu câu**: đừng thêm.
- UI Hán mở lên chỉ hiện hàng có cờ (rất ít). Bấm nút **Tất cả hàng** (cạnh nút Ngữ cảnh) để soát **mọi hàng** theo ảnh:
  hàng không cờ vẫn có thể sai khi cả 3 model cùng đọc sai. Hàng đúng thì Ctrl+Enter, sai thì sửa rồi Ctrl+Enter.
- Ý nghĩa các cờ ở bản Hán:
  | Cờ | Nghĩa là |
  |---|---|
  | `char_voted` | 2 model thắng model còn lại ở một chữ; liếc qua là được |
  | `char_disagree`, `char_extra` | các model không thống nhất một chữ: **nhìn ảnh** |
  | `row_drift:<model>:…` | model đó đọc sai hàng này và đã bị loại; chữ lấy từ các model còn lại |
  | `row_direction:<model>` | model đó đọc ngược chiều với Qwen, đã lật theo Qwen: **nhìn ảnh xem chữ đầu hàng bên trái có đúng không** |
  | `row_single` | chỉ còn một model dùng được: **nhìn ảnh** |
  | `row_disagree` | các model đọc khác hẳn nhau: **nhìn ảnh** |
  | `row_length`, `row_all_drift` | số chữ không khớp với ảnh: **sửa theo ảnh** |
  | `row_unread` (hàng toàn `□`) | không model nào đọc được: **gõ từ ảnh** |
  | `suspect_item` | cụm chữ lặp lại trên nhiều hàng, có thể model bịa chữ: soát cả bài |
- Bản Việt có 3 loại vùng mỗi bài: Phiên âm, Dịch nghĩa, Dịch thơ. Dòng nhãn ("Phiên âm:"…) cũng tính là một dòng, không cần
  sửa. Cột `region_part` trong `lines.jsonl` ghi loại vùng (`pa`, `dn`, `dt`).
- Số chú thích nhỏ (¹ ² ³) hệ thống tự bỏ; còn sót thì xóa tay.
- 6 bài khó (số hàng Hán khác số dòng phiên âm): T058, T061, T087, T140, T152, T153. Làm tay và báo lại nhóm.

Sửa xong, chạy lại hai lệnh `export` ở mục trên (bản Việt thêm `--reviews review/tbung/<tên-bạn>.json`).

## Gửi lại
Gửi cho người tổng hợp qua chat riêng, một lần:
- `ocr-zh/review/tbung/<tên-bạn>.json` và `ocr-vi/review/tbung/<tên-bạn>.json`
- `ocr-zh/out/tbung-zh/lines.jsonl` và `ocr-vi/out/tbung-vi/lines.jsonl`
- hai file `bundle_han.zip` và `bundle_vi.zip`
- ghi rõ bạn làm phần nào (1, 2 hoặc 3). Người tổng hợp sẽ ghép ba phần.
