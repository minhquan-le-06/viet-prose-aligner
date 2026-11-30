# Context TUTA cho session xuất bài nộp toàn quyển (29/11/2026)

TUTA = *Thiền uyển tập anh* (id `thien-uyen-tap-anh`), một tác phẩm trong Tổng tập VHVN tập 02. Gốc repo: `D:\University\Proj\nlp-vn-prose`. Quy cách nộp: `~\Downloads\HUONG_DAN_NOP_BAI.md`. Không commit nếu user chưa yêu cầu.

## Nguồn và đường dẫn
| Mục | Hán | Việt |
|---|---|---|
| PDF cắt dùng để OCR (bản gốc `Tong Tap Van Hoc Viet Nam 02.pdf`) | `ttvh2-ocr/thien-uyen-tap-anh/han/han.pdf` | `.../vi/vi.pdf` |
| Trang PDF đã OCR (Hán 200 dpi, Việt 300 dpi) | 937–1083 (147 trang) | 556–713 (158 trang) |
| Trang dùng để dóng | 938–1083 (bản khắc) | 559–713 (556–558 là Lời giới thiệu) |
| OCR thô sau bỏ phiếu (02) | `auto-aligner/out/thien-uyen-tap-anh/02_ocr_tho/han/NNNN.txt` | `.../02_ocr_tho/viet/NNNN.txt` |
| Dòng đã review | `ocr-zh/out/.../lines.jsonl` | `ocr-vi/out/.../lines.jsonl` |

- 02 đã dựng lại từ bundle Kaggle gốc (`auto-aligner/scripts/tuta_raw_ocr.py`), không dính sửa tay; NNNN = số trang trong PDF OCR (nếu cắt lại 01 thì đổi tên theo). **Không dùng** `ocr-vi/out/.../02_ocr_tho` và `ocr-zh/out/.../text`: bản tiếng Việt ở đó đã lẫn sửa tay.
- Số trang trong `han.pdf`/`vi.pdf` (1083/1172) lớn hơn phạm vi tác phẩm: kiểm lại và cắt theo phạm vi cho `01_nguon`.

## Kết quả dóng (đã review, user coi là đã người kiểm)
Thư mục `auto-aligner/out/thien-uyen-tap-anh/`:
- `..._parallel.tsv/.xlsx`: **2702 cặp**; xlsx có sheet `DONG_HANG`, `THONG_KE`.
- `..._phien_am.tsv`: Việt | Hán | phiên âm (556 dòng có phiên âm), không thuộc bố cục 2 cột.
- `03_text_sach/han.txt`, `viet.txt`: **dùng làm mục 03** (xem dưới).
- `REPORT.md`: số liệu.

## Mục 03 (text sạch)
Thứ tự: `02_ocr_tho` → review OCR → `03_text_sach` → align → `04_dong_hang`.
- Chữ đổi ở bước align (LLM) đã xử lý tự động: chỉ giữ chỗ có ít nhất một model OCR đọc giống, còn lại trả về text sau review OCR; chỗ được giữ đã vào cả 03 lẫn 04. Script `auto-aligner/scripts/tuta_witness_check.py`, log `dist/thien-uyen-tap-anh-review/witness_changes.log`, review trước đó `dist/thien-uyen-tap-anh-review/review.pre-witness/`.
- 03 để nộp là `03_text_sach/` của thư mục export (không có dấu Hán do model thêm). Hàng rác bị loại, trừ nội dung thật đã đưa lại theo `auto-aligner/work/thien-uyen-tap-anh/keep_in_text.json` (31 đơn vị). Vẫn ở ngoài: chú thích, ghi tên dịch giả, bản scan trùng (trang 951, 1017/1018, 1028/1029), đề mục đã có chỗ khác, và phiên âm (xem `_phien_am.tsv`).
- Không dùng `ocr-vi/out/.../03_text_sach/viet.txt`: cũ, chưa có review OCR.

Export lại (từ gốc repo, bash):
```
PYTHONPATH=auto-aligner/src human-labelling/.venv/Scripts/python.exe -X utf8 -m auto_aligner.cli export --work auto-aligner/work/thien-uyen-tap-anh --review human-labelling/review/thien-uyen-tap-anh --out auto-aligner/out/thien-uyen-tap-anh --vi-first --pairs-only --ocr-punct ocr-zh/out/thien-uyen-tap-anh/lines.jsonl --keep-in-text auto-aligner/work/thien-uyen-tap-anh/keep_in_text.json
```

## Quyết định đã chốt
- Team: bỏ toàn bộ dấu Hán do model thêm, chỉ giữ dấu OCR (còn 27 cặp （）, 2 cặp () nửa độ rộng, một 。). Không thêm lại dấu.
- Chỉ nộp cặp đủ hai phía: đã **xoá** 201 hàng một phía (185 chỉ Việt, 16 chỉ Hán), không gộp. 111 hàng rác cũng bỏ.
- Gióng theo câu Việt vì bản Hán không có dấu (QnA cho phép).
- Teammate align lại bằng LLM: khôi phục 7 dòng dịch thơ bị xoá, giữ 2 đoạn Hán OCR cụt đã đối chiếu ảnh; mọi chữ đổi khác theo quy tắc ở "Mục 03" (vẫn bỏ ghi tên dịch giả, phiên âm trong ngoặc, số chú thích mà teammate đã bỏ).
- Ngoặc lệch giữa hai hàng (10 hàng Hán): để nguyên.

## Trạng thái (29/11)
Dữ liệu 02, 03, 04 đã sẵn sàng cho bước đóng gói bài nộp. Việc còn lại là quy cách (mục dưới).
Chưa quyết, hỏi user nếu cần: phiên âm không nằm trong 03 (chỉ ở `_phien_am.tsv`); 2 chỗ lệch từ bước review OCR Hán (trang 939 dòng 0: `暾` người gõ, file là `𪰴`; trang 946 dòng 2: sửa không được áp).

## Còn lệch so với hướng dẫn
1. TSV/XLSX đang là **Việt | Hán**; nộp cần **Hán | Việt**: export không có `--vi-first`, kiểm lại header xlsx.
2. Hán còn `()` nửa độ rộng: đổi sang `（）`. Việt còn `–`, `[ ]`: xem có phải rác/chú thích.
3. `viet.txt` có gạch thoại `–` (khôi phục theo text sau review OCR): xử lý theo quy cách dấu câu nếu cần. 03 chưa kiểm yêu cầu "ghép đến hết câu".
4. Chưa tự kiểm 50 cặp; `auto-aligner/scripts/selfcheck.py` cần thêm TUTA vào `WORKS`.
5. Chưa có `BAO_CAO.md`, chưa dựng cây `CV03_VPR_NN` (mã NN chưa biết, hỏi user).
6. Chưa có gold/audit đo sai số. Chỗ chưa đối chiếu ảnh: khối Hán khó đọc bị đánh rác ở 1.37 (~trang 1028–1029), cặp "Nguyên chú: Xét quốc sử…" ở 1.47.
7. Sửa tay trên file export sẽ mất khi export lại; sửa trong dữ liệu review hoặc làm bước hậu xử lý riêng.
