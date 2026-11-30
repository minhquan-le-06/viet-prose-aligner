# Trạng Bùng (tbung): đầu vào cho auto-aligner (ghép 26/11/2026, CHƯA chạy aligner)

- Hán: `ocr-zh/out/tbung-zh/lines.jsonl` (1429 dòng, 198 trang ảnh vùng)
- Việt: `ocr-vi/out/tbung-vi/lines.jsonl` (4137 dòng, 487 trang ảnh vùng)
- `out/` nằm trong .gitignore: hai file chỉ có trên máy này.
- 155 bài (T001-T159, trừ T104, T108, T118, T144), đủ cả hai bên.
- `page` đánh lại liên tục qua 3 phần; `part`, `part_page` giữ số trang gốc; `source_page` = trang PDF sách.
- Khóa gióng tự nhiên: `item_id`; Hán `kind=poem_zh` ứng với Việt `region_part=pa`, `kind=body`.

## Nguồn
| Phần | OCR Hán | OCR Việt | Review |
|---|---|---|---|
| 1 | tbung-handover/output/output-phan1.zip | nop_GiaHuy_tbung_phan1.zip | GiaHuy |
| 2 | output-phan2.zip | bundle_vi (1).zip (review nằm sẵn trong file) | baophuc (Hán) |
| 3 | output-phan3.zip | output-phan3.zip | PR #8 (BackiWa) |

File review Việt mang `applied: true`; phải đặt lại `false` trên bản sao trước khi áp vào bundle mới.

## Còn lại
- 52/155 bài có số hàng thơ Hán khác số dòng phiên âm (dòng xuống hàng, hoặc nhãn kind sai; T061, T087, T151, T153 không có dòng pa `body`).
- auto-aligner chưa hỗ trợ sách này: `books.py` không có `tbung`, `prep` viết cho văn xuôi hồi/tiết.
