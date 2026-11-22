# Context cho auto-aligner (dữ liệu hiện có)

Ghi chép về **dữ liệu đầu vào hiện có** (19/11/2026). Không bàn cách gióng hàng.

## Sách và tình trạng

| Sách | Bản Việt (`ocr-vi`) | Bản Hán (`ocr-zh`) |
|---|---|---|
| Hoan Châu Ký (`hoan-chau-ky`) | Xong: trang PDF 7–129, đã review | Xong: trang PDF 8–102, đã review, 0 dòng còn cờ |
| Kiến Văn Lục (`kien-van-luc`) | Xong: trang 6–108 (2.609 dòng; gióng 22–108) | Xong: trang 17–81 (821 dòng; gióng 24–81). Đã `prep`; chưa chạy Kaggle, xem README mục Kiến Văn Lục |

Hiện chỉ Hoan Châu Ký có đủ hai bản.

## Lấy dữ liệu

`out/` không có trong git, phải export lại từ dữ liệu đã commit (mỗi module một venv riêng):

```bash
cd ocr-vi && ocr-vi export --workdir work/hoan-chau-ky --out out/hoan-chau-ky
cd ocr-zh && python -m ocr_zh.cli export --workdir work/hoan-chau-ky --out out/hoan-chau-ky \
    --reviews review/hoan-chau-ky --glossary glossary/hoan_chau_ky.tsv
```

Kết quả: `ocr-vi/out/hoan-chau-ky/lines.jsonl` và `ocr-zh/out/hoan-chau-ky/lines.jsonl`.
Kèm theo: `ocr-vi/out/<sách>/03_text_sach/viet.txt` (thân bài + tiêu đề, bỏ chú thích), `ocr-zh/out/<sách>/text/han_NNNN.txt`.
Ảnh trang: `docs/pdf/` của mỗi module (không có trong git, chia sẻ riêng).

## Định dạng `lines.jsonl`

Mỗi dòng in trên trang là một bản ghi; chưa nối dòng thành câu, chưa ghép qua trang.

Chung: `page` (số trang PDF, từ 1), `idx` (thứ tự đọc trong trang), `kind`, `text`, `merged` (văn bản trước hậu xử lý),
`flags`, `conf`, `engine`, `box` (`[x0, y0, x1, y1]`, pixel ảnh trang).

| | Việt | Hán |
|---|---|---|
| Chiều chữ | ngang, trên → dưới | dọc, cột phải → trái |
| `kind` | `body`, `heading`, `footnote`, `header`, `page_no` | `body`, `heading`, `header`, `page_no`, `noise` |
| Trường riêng | — | `para` (cột mở đầu đoạn), `edits` (chỗ sửa khi bỏ phiếu) |
| `flags` còn lại | `verse` (dòng thơ), `reviewed` | `reviewed` (dòng đã sửa khi review) |
| DPI ảnh | 300 | 200 |

Chú thích bản Việt có `kind: footnote` riêng; ký hiệu chú thích đã bỏ khỏi `text`.

## Số liệu Hoan Châu Ký (bản export 19/11)

| | Việt | Hán |
|---|---|---|
| body | 3.891 | 1.415 |
| heading | 37 | 41 |
| khác | footnote 498, page_no 122 | header 203, page_no 64, noise 60 |

Cấu trúc: 4 hồi × 4 tiết = 16 tiết ở cả hai bản (Việt `HỒI MỘT`, `TIẾT THỨ NHẤT`…; Hán `第一回`, `第一節…`).

## Nhãn đã biết là sai (chưa sửa)

- **Hán, tiêu đề chạy ở lề trang:** 21 dòng `heading` dạng `第二回第三節…` lặp ở lề trái các trang tiếp theo.
  Tiêu đề thật: 4 dòng `第X回` + 16 dòng `第X節…` ở trang mở đầu tiết.
- **Hán, 【校勘記】 (ghi chú hiệu khảo) trong `body`:** khoảng 34 dòng trên 15 trang, từ dòng `【校勘記】` đến cuối trang,
  dạng `「…」，「X」原作「Y」，據文意改。`. Bản Việt không có phần tương ứng. Một số dòng 校勘記 khác bị xếp vào `noise`.
- **Hán, `noise`:** phần lớn là dấu ấn `好學近乎知` / `PDG`, số trang, vài ghi chú hiệu khảo. Trang 42 có một dòng
  `noise` (idx 18) đọc khác thân bài ở cùng chỗ (`…時予方燎衣於竈…`), chưa đối chiếu ảnh.
- **Việt, 17 dòng `heading` không phải tiêu đề hồi/tiết:** phần lớn là dòng thân bài mở bằng "Hồi bấy giờ…", "Hồi đó…"
  hoặc dòng giữa đoạn; trang 45 có 2 dòng câu đối đề mục của tiết. Tiêu đề thật: 4 dòng `HỒI …` + 16 dòng `TIẾT THỨ …`.

## Tài liệu liên quan

- `ocr-vi/README.md` (mục "Đầu ra"), `ocr-zh/README.md`: chi tiết trường và cờ.
- `ocr-vi/docs/HUONG_DAN.md`, `ocr-zh/docs/HUONG_DAN.md`: phân công trang, lệnh chạy.
