# viet-prose-aligner

Gióng hàng văn xuôi Hán–Việt: từ bản scan tiếng Việt và tiếng Hán đến các cặp câu đã gióng hàng và được người soát.
Mỗi bước là một module trong repo này, nối nhau bằng file dữ liệu.

| Module | Việc | Trạng thái |
|---|---|---|
| [`ocr-vi/`](ocr-vi/) | OCR bản dịch tiếng Việt, có giao diện web để review dòng nghi ngờ | Đã có. Trang 7–70 của Hoan Châu Ký đã OCR, chưa review |
| `ocr-zh/` | OCR bản Hán | Chưa có |
| `auto-aligner/` | Tự động gióng hàng Hán–Việt (đọc `ocr-vi/out/lines.jsonl`) | Chưa có |
| `human-labelling/` | Người soát lại kết quả gióng hàng | Chưa có |

Hiện đang xử lý một sách: `Hoan Châu Ký` bản tiếng Việt (129 trang PDF).

## Bắt đầu

Cộng tác viên đang làm OCR và review: đọc [ocr-vi/docs/HUONG_DAN.md](ocr-vi/docs/HUONG_DAN.md)
(phân công trang, chạy OCR trên Kaggle hoặc máy, review, nộp bài). Chi tiết kỹ thuật của module: [ocr-vi/README.md](ocr-vi/README.md).

## Quy ước chung

- Mỗi module có `pyproject.toml` và môi trường ảo riêng (các thư viện OCR rất nặng và dễ xung đột phiên bản).
- File PDF nguồn và file `.zip` không đưa lên git; chia sẻ riêng trong nhóm.
- Kết quả trung gian cần chia sẻ (ví dụ `ocr-vi/work/ocr`) thì commit; kết quả sinh lại được (`out/`) thì không.
