# Thượng sĩ ngữ lục (TSNL): context cho bài nộp toàn quyển

Số liệu ngày 2026-11-29, branch `minhquan/tsnl-align` (chưa commit). Đường dẫn tính từ gốc repo. Quy cách: `HUONG_DAN_NOP_BAI.md`. Nền: `ocr-zh/docs/TSNL.md`.

## Nguồn và đường dẫn
Tổng tập VHVN tập 02: `D:\University\Sem5\IntroToNLP\Lab\Midterm\Tong Tap Van Hoc Viet Nam 02.pdf`. Số trang là trang PDF (trang in = PDF − 1). Hán và Việt cùng một PDF.

| | Thơ (`tsnl-tho`, 40 bài) | Văn xuôi (`tsnl-van`: Đối cơ, Tụng cổ) |
|---|---|---|
| Trang Việt | 154–218 + đầu p219 (đuôi bài 40) | 219–234 (p235 trắng) |
| Trang Hán | cùng trang với Việt (chữ in ngang) | 912–935 (khắc gỗ, dọc) |
| 02 (xem dưới) | `ocr-vi/work/tsnl-tho-vi/ocr`, `ocr-zh/work/tsnl-tho-zh/ocr` | `ocr-vi/work/tsnl-van-vi/ocr`, `ocr-zh/work/tsnl-zh/ocr` |
| 03 | `auto-aligner/out/tsnl-tho/03_text_sach/` (Hán 304 dòng, Việt 822) | `auto-aligner/out/tsnl-van/03_text_sach/` (Hán 376, Việt 538) |
| 04 | `auto-aligner/out/tsnl-tho/tsnl-tho_parallel.tsv` + `.xlsx` | `auto-aligner/out/tsnl-van/tsnl-van_parallel.tsv` + `.xlsx` |
| Review (GiaHuy, đủ) | `human-labelling/review/tsnl-tho/` | `human-labelling/review/tsnl-van/` |

p154 phần giới thiệu tác giả (S000) bỏ; p910 trang bìa Hán, p936 sang Thiền uyển tập anh.

### 02 OCR thô: CHƯA dựng
- Dùng bản **trước review**: `tsnl-ocr/pre-review-backup/` (cùng cấu trúc `ocr-vi/work/...`, `ocr-zh/work/...`). Vi: `work/<id>/ocr/*.json` (đã voting vietocr+hunyuan+qwen, 0 dòng `reviewed`). Hán: `ocr-zh/out/<id>/text/*.txt` trong backup.
- Không dùng: `ocr-vi/out/*/02_ocr_tho` (chỉ VietOCR), và `work`/`out` hiện tại (đã dính chữ người review).
- File thơ là trang crop: tra `regions[n].page` trong `tbung_regions.json` của work dir hiện tại để đặt tên `NNNN.txt` theo trang PDF (nhiều crop gộp một trang).

## Kết quả và export
- Thơ: 304 hàng = 264 cặp + 40 hàng tiêu đề (số hàng ở `out/tsnl-tho/dong_tieu_de.txt`), 4 cột `Hán | Dịch âm | Dịch nghĩa | Dịch thơ`; Dịch thơ trống ở 104 hàng (64 cặp + 40 tiêu đề), giữ trống.
- Văn xuôi: 354 hàng, trong đó 12 hàng một bên; chạy `--pairs-only` thì còn 342 (**chưa chạy**).

```
cd auto-aligner
.venv\Scripts\python.exe -X utf8 -m auto_aligner.cli export --book tsnl-tho --work work\tsnl-tho --review ..\human-labelling\review\tsnl-tho --out out\tsnl-tho
.venv\Scripts\python.exe -X utf8 -m auto_aligner.cli export --book tsnl-van --work work\tsnl-van --review ..\human-labelling\review\tsnl-van --out out\tsnl-van --pairs-only
```

## Quyết định đã chốt
- Làm cả thơ và văn xuôi; văn xuôi lấy Hán làm chuẩn.
- Giữ dấu 。 do người review thêm (bản khắc không có): không chạy model chấm câu, không dùng `--ocr-punct`.
- Hàng một bên của văn xuôi xóa khi nộp (như TUTA), ghi số lượng vào BAO_CAO.

## Còn lệch so với quy cách
- 02 chưa dựng; chưa có BAO_CAO.md và cây `CV03_VPR_NN` (chưa biết NN).
- 12 hàng một bên: chỉ Việt 17, 61, 182 (lời dẫn "Sư đáp:", "Thủy Lạo nói:", "Dẫn cổ:"); chỉ Hán 346–354 (đoạn cuối không được dịch).
- 14 hàng văn xuôi có câu Hán > 25 chữ (dài nhất 59). Hàng cuối `旨前三三與後` có thể thiếu chữ.
- p912 ba cột đầu (tên sách, người biên tập) không vào corpus.
- Chưa kiểm: dấu câu Việt (`–`, ngoặc kép, NFC); các lỗi OCR liệt kê trong `TSNL.md` (p178, p213, p216, bài 20/21/39) đã được review sửa chưa.
- Chưa tự kiểm 50 cặp (`auto-aligner/scripts/selfcheck.py` chỉ cho văn xuôi, thêm vào `WORKS`); không có gold/audit.
