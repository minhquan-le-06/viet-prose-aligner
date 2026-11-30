# Context Tam tổ thực lục cho session xuất bài nộp toàn quyển (29/11/2026)

TTTL = *Tam tổ thực lục* (id `tam-to-thuc-luc`), một tác phẩm trong Tổng tập VHVN tập 02; 3 truyện = tiết 1.1–1.3. Gốc repo: `D:\University\Proj\nlp-vn-prose`. Quy cách nộp: `~\Downloads\HUONG_DAN_NOP_BAI.md`. Văn xuôi, **Hán làm chuẩn**, 2 cột Hán | Việt. Không commit nếu user chưa yêu cầu.

## Nguồn và đường dẫn
| Mục | Hán | Việt |
|---|---|---|
| PDF cắt dùng để OCR (gốc `ocr-vi/docs/pdf/Tong Tap Van Hoc Viet Nam 02.pdf`) | `ttvh2-ocr/tam-to-thuc-luc/han/han.pdf` (87 trang) | `ttvh2-ocr/tam-to-thuc-luc/vi/vi.pdf` (36 trang) |
| Trang trong PDF gốc | khoảng 1085–1171 (**suy ra**, kiểm lại; `ocr-zh/docs/TTVH2_PILOT.md` ghi 1084 là tựa) | 714–749 |
| Trang dùng để dóng (theo PDF cắt) | 2–87 | 2–36 (trang 1 là lời giới thiệu) |
| **02 nộp** (OCR máy sau bỏ phiếu) | `auto-aligner/out/tam-to-thuc-luc/02_ocr_tho/han/NNNN.txt` | `.../02_ocr_tho/viet/NNNN.txt` |
| Dòng đã review OCR | `ocr-zh/out/tam-to-thuc-luc/lines.jsonl` | `ocr-vi/out/tam-to-thuc-luc/lines.jsonl` |

NNNN = số trang trong PDF OCR (nếu cắt lại 01 thì đổi tên theo).
**Không dùng** `ocr-vi/out/.../02_ocr_tho` (chỉ là bản đọc của riêng VietOCR, chưa bỏ phiếu). 02 Việt đã dựng lại từ `ocr-vi/work/.../ocr/*.json`, trả 42 dòng người review đụng tới về chữ máy. 02 Hán chép từ `ocr-zh/out/.../text` (không dính sửa tay; còn số trang, ký hiệu máy đọc).

## Kết quả (nộp từ `auto-aligner/out/tam-to-thuc-luc/`)
- **04:** `tam-to-thuc-luc_parallel.tsv/.xlsx`: **1218 cặp**, Hán | Việt, không còn ô rỗng; xlsx có `DONG_HANG` (header `Hán | Việt`) và `THONG_KE`.
- **03:** `03_text_sach/han.txt`, `viet.txt` (giữ cả nội dung của 30 hàng một phía). Đã kiểm: mọi cặp trong 04 nằm đúng thứ tự trong 03.
- `REPORT.md`: số liệu.

Export lại (từ `auto-aligner/`, PowerShell):
```
.venv\Scripts\python.exe -X utf8 -m auto_aligner.cli export --work work\tam-to-thuc-luc --review ..\human-labelling\review\tam-to-thuc-luc --out out\tam-to-thuc-luc --pairs-only
```
Export không đụng thư mục `02_ocr_tho` trong đó. **Không dùng `--ocr-punct`** (sẽ mất 3 `。` đã đối chiếu ảnh). Không cần `--keep-in-text`: 20 hàng rác chỉ còn rỗng hoặc bản trùng.

Dữ liệu review: `human-labelling/review/tam-to-thuc-luc/` (bản `.bak-20261129` là trước khi khôi phục, đừng dùng).

## Quyết định đã chốt (theo TUTA)
- Chỉ nộp cặp đủ hai phía: **xoá** 30 hàng một phía (không gộp), bỏ 20 hàng rác.
- Mốc chữ = text sau review OCR (`work/.../02_units.jsonl`, khớp `lines.jsonl` đã áp review). Chữ đổi ở bước align chỉ giữ khi có model OCR đọc giống hoặc đã đối chiếu ảnh; chỗ được giữ có cả ở 03 và 04. Không đè sửa nào của người review OCR (đã kiểm).
- Đã khôi phục: 2 đoạn dịch thơ bị xoá (tiết 1.3), dấu `–` thoại, "ngài tiếp:", vài dấu câu; bỏ `Hải Án → Ấn` và một `。` sau 雲煙 (không khớp bản in).
- Giữ 21 chỗ khác mốc: 19 theo ảnh scan (GIẢ, ễnh, Tỵ, tể, Hoàng, Đinh Mão, chuyển, nhãn, `(...)`, bỏ "Đức" và một `”` thừa, 3 `。` Hán) + `mồng` (qwen đọc giống), `trải` (hunyuan đọc giống). `lines.jsonl` và 03 của bước OCR không có 21 sửa này.
- Cắt Hán theo `。` reviewer OCR đã chấm; không thêm dấu bằng model.

## Trạng thái
Dữ liệu 02, 03, 04 **sẵn sàng** cho bước đóng gói. Việc còn lại là quy cách (dưới).

## Còn lệch so với hướng dẫn
1. Việt còn `–` (dấu thoại, có khi ở cuối dòng) và `( )`; dấu câu/NFC chưa rà.
2. `viet.txt` chưa kiểm yêu cầu "ghép đến hết câu"; `han.txt` mỗi dòng là một đơn vị.
3. §8 hướng dẫn cho phép gộp cặp thiếu vế vào cặp bên cạnh; ở đây xoá hết như TUTA. Ghi 30 cặp xoá vào BAO_CAO.
4. Chưa tự kiểm 50 cặp (`auto-aligner/scripts/selfcheck.py` cần thêm tác phẩm vào `WORKS`). Chưa có gold/audit; tiết 1.2, 1.3 gần như không có thao tác chấp nhận từng hàng trong log.
5. Chưa có `BAO_CAO.md`, chưa dựng cây `CV03_VPR_NN` (mã NN chưa biết, hỏi user).
6. Sửa tay trên file export sẽ mất khi export lại; sửa trong dữ liệu review hoặc hậu xử lý riêng.
