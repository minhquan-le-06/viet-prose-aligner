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

Cả hai module để mỗi sách một thư mục: `work/<sách>/`, `out/<sách>/` (và `ocr-zh/review/<sách>/` cho bài review Hán),
với `<sách>` là `hoan-chau-ky` hoặc `kien-van-luc`.

| Sách | Bản Việt (`ocr-vi`) | Bản Hán (`ocr-zh`) |
|---|---|---|
| Thơ văn Trạng Bùng (PDF chung 471 trang; trang in = trang PDF − 5) | OCR theo các vùng `Phiên âm` trong `work/tbung-vi` | OCR theo các vùng Hán trong `work/tbung-zh`; xem [ocr-zh/docs/TBUNG.md](ocr-zh/docs/TBUNG.md) |
| Hoan Châu Ký (Việt 129 trang, Hán 103 trang PDF) | **Xong.** Trang 7–129 đã OCR và review (0 dòng còn cờ); `export` ra 3.928 dòng thân bài | **Xong.** Trang 8–102 đã OCR và review (0 dòng còn cờ); `export` ra 1.441 dòng thân bài và tiêu đề |
| Kiến Văn Lục (Việt 110 trang PDF) | Phạm vi trang 6–108 (tựa 6–21, truyện 22–108), chia 3 người: [ocr-vi/docs/HUONG_DAN.md](ocr-vi/docs/HUONG_DAN.md). Trang **61–108** đã OCR và review xong (0 dòng còn cờ; `export` ra 1.067 dòng thân bài), gồm cả 61–72 vốn thuộc khoảng của người 2. **Trang 6–60 chưa OCR** | Chưa OCR. PDF `ocr-zh/docs/pdf/kien_van_luc_han.pdf` = trang 1–87 của tập 15 《越南漢文小説集成》; OCR trang **17–81** (tựa 17–24, truyện 25–81; bỏ 提要, 目録, 補編 82–87), 1 người làm: [ocr-zh/docs/HUONG_DAN.md](ocr-zh/docs/HUONG_DAN.md) |

Tên file trang chỉ theo số trang (`vi_NNNN`, `han_NNNN`), nên mỗi sách phải có thư mục làm việc riêng; trong
cả `ocr-vi` lẫn `ocr-zh`, các đường dẫn thư mục (`--workdir`, `--out`, …) là bắt buộc để không ghi nhầm sang sách khác.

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
