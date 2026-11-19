# viet-prose-aligner

Gióng hàng văn xuôi Hán–Việt: từ bản scan tiếng Việt và tiếng Hán đến các cặp câu đã gióng hàng và được người soát.
Mỗi bước là một module trong repo này, nối nhau bằng file dữ liệu.

| Module | Việc | Trạng thái |
|---|---|---|
| [`ocr-vi/`](ocr-vi/) | OCR bản dịch tiếng Việt, có giao diện web để review dòng nghi ngờ | Đã có, đã chạy xong một sách |
| [`ocr-zh/`](ocr-zh/) | OCR bản Hán (cột dọc), sửa dấu câu / chữ bằng bỏ phiếu, giao diện web để review | Đã có, đang chạy |
| `auto-aligner/` | Tự động gióng hàng Hán–Việt (đọc `ocr-vi/out/<sách>/lines.jsonl`) | Chưa có |
| `human-labelling/` | Người soát lại kết quả gióng hàng | Chưa có |

## Tiến độ theo sách

`ocr-vi` để mỗi sách một thư mục: `ocr-vi/work/<sách>/` và `ocr-vi/out/<sách>/` (`hoan-chau-ky`, `kien-van-luc`).
`ocr-zh/work/` chưa tách, hiện chỉ chứa **Hoan Châu Ký**.

| Sách | Bản Việt (`ocr-vi`) | Bản Hán (`ocr-zh`) |
|---|---|---|
| Hoan Châu Ký (Việt 129 trang, Hán 103 trang PDF) | **Xong.** Trang 7–129 đã OCR và review (0 dòng còn cờ); `export` ra 3.928 dòng thân bài | Trang 56–102 đã OCR và review xong. Trang 8–12 đã OCR, còn 31 dòng có cờ chưa review. **Trang 13–55 chưa OCR** |
| Kiến Văn Lục (Việt 110 trang PDF) | Trang 73–74 đã OCR thử trên Kaggle (chưa review), còn lại chưa OCR. Phạm vi trang 6–108 (tựa 6–21, truyện 22–108), chia 3 người: [ocr-vi/docs/HUONG_DAN.md](ocr-vi/docs/HUONG_DAN.md) | Chưa bắt đầu (để sau; cần tách `ocr-zh/work/` theo sách trước) |

Tên file trang chỉ theo số trang (`vi_NNNN`, `han_NNNN`), nên mỗi sách phải có thư mục làm việc riêng; trong
`ocr-vi`, `--workdir` và `--out` là bắt buộc để không ghi nhầm sang sách khác.

## Bắt đầu

Cộng tác viên đang làm OCR và review:
- Bản tiếng Việt: [ocr-vi/docs/HUONG_DAN.md](ocr-vi/docs/HUONG_DAN.md) (phân công trang, chạy OCR trên Kaggle hoặc máy,
  review, nộp bài). Chi tiết kỹ thuật: [ocr-vi/README.md](ocr-vi/README.md).
- Bản Hán: [ocr-zh/docs/HUONG_DAN.md](ocr-zh/docs/HUONG_DAN.md) (OCR trên Kaggle, review từng cột, nộp bài).
  Chi tiết kỹ thuật: [ocr-zh/README.md](ocr-zh/README.md).

## Quy ước chung

- Mỗi module có `pyproject.toml` và môi trường ảo riêng (các thư viện OCR rất nặng và dễ xung đột phiên bản).
- File PDF nguồn và file `.zip` không đưa lên git; chia sẻ riêng trong nhóm.
- Kết quả trung gian cần chia sẻ (ví dụ `ocr-vi/work/ocr`) thì commit; kết quả sinh lại được (`out/`) thì không.
