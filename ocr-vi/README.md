# ocr-vi — OCR tiếng Việt cho sách scan

For the shared-language **Thơ văn Trạng Bùng** PDF, OCR only the manually marked
`Phiên âm` crops. See [docs/HUONG_DAN.md](docs/HUONG_DAN.md) and
[`ocr-zh/docs/TBUNG.md`](../ocr-zh/docs/TBUNG.md) for the separate `work/tbung-vi`
flow, crop manifests, review state files, and exports.

Module 1 trong 4 module của dự án gióng hàng Hán–Việt (`ocr-vi`, `ocr-zh`, `auto-aligner`, `human-labelling`).
Đầu vào là PDF scan bản dịch tiếng Việt; đầu ra là văn bản theo từng dòng, kèm hộp toạ độ, loại dòng và cờ
cho người soát.

**Cộng tác viên: đọc [docs/HUONG_DAN.md](docs/HUONG_DAN.md)** (phân công trang, OCR, review, nộp bài).

## Vì sao không dùng một engine

Bộ gióng hàng cắt hàng theo dấu kết câu, nên OCR Việt phải đúng dấu câu, ngoặc kép, chữ hoa tên riêng và
không lẫn chú thích; dấu thanh của từ thường là ưu tiên thấp hơn. VietOCR một mình sai đúng các chỗ đó.
Module này chạy ba bản đọc rồi bỏ phiếu theo từng từ:

| Bản đọc | Model | Vai trò |
|---|---|---|
| `vietocr` | PP-OCRv6 dò dòng; mỗi dòng đọc bằng VietOCR (nguyên dòng, cắt 2, cắt 3) và `vgg_seq2seq` | Khung dòng + hộp toạ độ; bản dự phòng chạy được trên CPU |
| `hunyuan` | `tencent/HunyuanOCR` trên vùng thân bài | Từ và dấu câu chính |
| `qwen` | `Qwen/Qwen3-VL-8B-Instruct` nguyên trang | Phân xử khi hai bản trên khác nhau |

Quy tắc ghép: lấy từ của `hunyuan`; nếu `vietocr` và `qwen` cùng khác thì theo hai bản đó. Dấu câu theo
`hunyuan`, ngoặc thẳng đổi thành `“ ”`.

Bước phụ `pprec` (PP-OCRv6 rec, lấy dấu câu và chữ hoa cho bản `vietocr`) chạy sau cùng và chỉ trên những
trang `hunyuan` không đọc được hoặc bỏ sót dòng, vì trên CPU nó mất khoảng một phút mỗi trang. Máy không có
GPU thì mọi trang đều qua bước này.

Đo trên 5 trang Hoan Châu ký (PDF pp.7–11, 1954 từ thân bài; bản tham chiếu do Claude đọc ảnh, nhóm đã
duyệt):

| Cấu hình | WER pp.7–9 | WER pp.10–11 | Lỗi ranh giới câu |
|---|---|---|---|
| VietOCR gốc | 3.79 % | 5.20 % | 21/55 và 9/52 |
| Chỉ `vietocr` (có hậu xử lý) | 1.5 % | 2.5 % | 4/55 và 3/52 |
| Ba bản đọc (chạy thật trên Kaggle, notebook này) | 0.90 % | 0.71 % | 0/55 và 0/52 |

Chi tiết phép đo và các phương án đã loại (Vintern-1B, sửa dấu bằng XLM-R…): [docs/MEASUREMENTS.md](docs/MEASUREMENTS.md).

## Cài đặt

```bash
pip install -e .
```

Chạy model trên máy (không bắt buộc, Kaggle tự cài):

```bash
pip install -e ".[ocr]"
```

## Chạy OCR

Kaggle / máy cục bộ, `pack`, `import`, `review`: xem [docs/HUONG_DAN.md](docs/HUONG_DAN.md).

## Đầu ra

`ocr-vi export` ghi vào `out/<sách>/`:

| File | Nội dung |
|---|---|
| `lines.jsonl` | **File giao cho `auto-aligner`.** Mỗi dòng OCR một bản ghi (xem dưới). |
| `03_text_sach/viet.txt` | Thân bài và tiêu đề, đã bỏ chú thích, số trang, ký hiệu chú thích. |
| `02_ocr_tho/viet/vi_NNNN.txt` | OCR thô từng trang (VietOCR nguyên dòng, chưa xử lý) để truy vết. |
| `review_flags.tsv` | Các dòng cần người soát. |

Một bản ghi trong `lines.jsonl`:

```json
{"page": 9, "idx": 6, "kind": "body", "text": "ông rẽ vào nghĩ tại nhà một người bạn. Cạnh nhà, có một ông lão",
 "merged": "…", "flags": ["ocr_disagree"], "conf": 0.91, "engine": "vi_ensemble:vietocr+hunyuan+qwen",
 "box": [337.0, 601.0, 2069.0, 644.0]}
```

Ví dụ trên là một dòng thật bị gắn cờ: ảnh in "rẽ vào **nghỉ**", bản ghép ra "nghĩ" vì ba bản đọc không
thống nhất (`vietocr` đọc "nghi", `hunyuan` đọc "nghĩ"). Cờ `ocr_disagree` báo người soát sửa đúng chỗ này.

- `page`: số trang PDF (từ 1). `idx`: thứ tự đọc trong trang; thân bài trước, chú thích sau.
- `kind`: `body`, `heading` (HỒI, TIẾT…), `footnote`, `header`, `page_no`. Bộ gióng hàng chỉ dùng `body` và `heading`.
- `text`: văn bản đã bỏ ký hiệu chú thích. `merged`: văn bản ngay sau khi ghép, trước bước đó.
- `box`: `[x0, y0, x1, y1]` theo pixel của ảnh trang ở DPI trong `job.json` (mặc định 300).
- `flags`:
  - `ocr_disagree`: có từ mà các bản đọc không thống nhất được; cần người nhìn ảnh.
  - `ocr_fallback`: `hunyuan` không phủ dòng này (bỏ sót hoặc lỗi), dòng giữ bản `vietocr`.
  - `verse`: dòng thơ (thụt sâu và ngắn); bộ gióng hàng nên giữ mỗi dòng một đơn vị.

Dòng vẫn là dòng in trên trang: nối dòng thành câu, ghép câu qua trang và tách câu là việc của `auto-aligner`.

Mỗi sách một thư mục `work/<sách>/` (`work/hoan-chau-ky`, `work/kien-van-luc`; `--workdir`/`--out` là bắt buộc)
vì file trang chỉ đặt tên theo số trang. Trong đó: `ocr/vi_NNNN.json` (kết quả ghép từng trang), `ocr_alt/<bản đọc>/vi_NNNN.json` (từng bản đọc,
giữ lại để ghép lại hoặc đối chiếu), `pages/` (ảnh trang).

## Cấu trúc code

| File | Việc |
|---|---|
| `src/ocr_vi/readers.py` | Chạy ba bản đọc (mỗi bản một tiến trình), lưu theo trang, ghép. |
| `src/ocr_vi/post.py` | Ghép 5 lần đọc của một dòng thành bản `vietocr` (dấu, chữ hoa, dấu câu, luật âm tiết). |
| `src/ocr_vi/vote.py` | Bỏ phiếu theo từ giữa ba bản đọc, gắn cờ. |
| `src/ocr_vi/layout.py` | Phân loại dòng, bỏ ký hiệu chú thích. |
| `src/ocr_vi/cli.py` | Lệnh `run`, `export`, `status`, `pack`, `bundle`, `import`. |
| `eval/` | Chấm điểm so với 5 trang tham chiếu: `PAGES=7,8,9 python eval/score_cache.py work`. |
| `tests/` | `pytest` cho phần xử lý văn bản (không cần model). |

## Giới hạn đã biết

- Mới đo trên 5 trang của một cuốn sách; bố cục khác (hai cột, bảng, nhiều thơ) chưa thử.
- Lỗi còn lại chủ yếu là dấu thanh mà cả hai VLM cùng đoán theo nghĩa quen (ngước → ngược, biếu → biểu); cờ
  `ocr_disagree` không bắt được loại này.
- Phát hiện chú thích dựa vào dòng bắt đầu bằng `1.` ở nửa dưới trang; chú thích kiểu khác cần sửa `layout.py`.
- Cờ `verse` chỉ dựa vào hình học dòng.
