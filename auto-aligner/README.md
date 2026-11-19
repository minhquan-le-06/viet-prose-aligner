# auto-aligner

Gióng hàng Hán–Việt từ hai file `lines.jsonl` đã OCR và review. Dữ liệu đầu vào: [CONTEXT.md](CONTEXT.md).

Pipeline (mỗi bước đọc file của bước trước, ghi vào `work/<sách>/`):

```
prep (clean → structure → segment) → signals (Kaggle) → scorer → align → triage → review → export
```

Hiện có: **prep**.

## Cài đặt

```bash
cd auto-aligner
python -m venv .venv && .venv/Scripts/python -m pip install -e ".[dev]"
```

## prep

```bash
auto-aligner prep --book hoan-chau-ky \
    --vi ../ocr-vi/out/hoan-chau-ky/lines.jsonl --zh ../ocr-zh/out/hoan-chau-ky/lines.jsonl \
    --work work/hoan-chau-ky --out out/hoan-chau-ky
```

| File | Nội dung |
|---|---|
| `work/<sách>/01_lines.jsonl` | Mọi dòng OCR của hai bên, kèm `role` (`body`, `verse`, `hoi`, `tiet`, `title`, `phien_am`, `connective`, `drop`) và `reason` khi bị bỏ |
| `work/<sách>/02_units.jsonl` | Đơn vị để gióng: `id`, `side`, `sec` (hồi.tiết), `para`, `kind` (`prose`/`verse`), `text`, `src` (`[page, idx, start, end]`, vị trí trong `text` của `01_lines`) |
| `work/<sách>/prep_report.md` | Kiểm tra, số đơn vị theo tiết, danh sách chú thích / đề mục / phiên âm đã bỏ |
| `out/<sách>/03_text_sach/han.txt`, `viet.txt` | Văn bản sạch, một đơn vị mỗi dòng |

Những gì prep sửa và bỏ:

- **Hán:**
  - Bỏ tiêu đề chạy lề (`第X回第Y節…`).
  - Bỏ 校勘記: từ cột chứa dấu `【校勘記】` sang trái hết trang. Xét theo vị trí cột chứ không theo thứ tự đọc, vì ở trang 13 các cột ghi chú được đọc trước dấu.
  - Bỏ số trang của sách gốc lẫn trong thân bài (`(二八七)`).
  - Bỏ trang 100–102 (lời bạt bản Việt không dịch, và trang thư mục).
- **Việt:**
  - Bỏ chú thích bị nhãn `body`: từ dòng `1. …` đứng sau một khoảng trống đến cuối trang, kể cả phần OCR dính vào dòng trên.
  - Hạ các `heading` giả xuống thân bài.
  - Bỏ câu đối đề mục dưới mỗi `TIẾT`.
  - Bỏ khối **phiên âm** của thơ và dòng `Nghĩa là:`; giữ bản dịch thơ.
  - Đánh dấu đầu đoạn theo thụt lề.
- **Cắt đơn vị:**
  - Hán cắt theo `。！？；`; Việt cắt theo `.?!;…` khi câu sau mở bằng chữ hoa.
  - Không cắt qua đoạn hoặc qua khối thơ.
  - Cắt nhỏ trước; việc gộp do bước align quyết định.

## Test

```bash
.venv/Scripts/python -m pytest -q
```

`tests/test_hoan_chau_ky.py` chạy trên dữ liệu thật; nếu chưa export `ocr-*/out/` thì test này được bỏ qua.
