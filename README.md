# ocr-vi — OCR tiếng Việt cho sách scan

Module 1 trong 4 module của dự án gióng hàng Hán–Việt (`ocr-vi`, `ocr-zh`, `auto-aligner`, `human-labelling`).
Đầu vào là PDF scan bản dịch tiếng Việt; đầu ra là văn bản theo từng dòng, kèm hộp toạ độ, loại dòng và cờ
cho người soát.

**Cộng tác viên: đọc [docs/HUONG_DAN.md](docs/HUONG_DAN.md)** (phân công trang, OCR, review, nộp bài).

## Chạy nhanh

Kaggle (khuyến nghị, cần GPU T4 x2):

1. `ocr-vi pack kaggle_upload --pdf sach_vi.pdf --pages 1-300` rồi tải `kaggle_upload/` lên làm dataset riêng tư.
2. Chạy `notebooks/kaggle_ocr_vi.ipynb` với dataset đó (GPU T4 x2, Internet bật, *Save & Run All*). Ô ước lượng
   in số giờ dự kiến trước khi đọc.
3. Tải `bundle_vi.zip` về: `ocr-vi import bundle_vi.zip --workdir work`, rồi `ocr-vi export --workdir work --out out`.

Máy cục bộ:

1. `pip install -e ".[ocr]"`
2. `ocr-vi run --pdf sach_vi.pdf --pages 7-11 --workdir work` (không có GPU thì chỉ chạy bản `vietocr`).
3. `ocr-vi export --workdir work --out out`

Chọn trang bằng `--pages "7-11,20"` (số trang PDF, từ 1; bỏ trống = cả file), chọn bản đọc bằng
`--readers vietocr,hunyuan`. Trên Kaggle có thể ghi đè `PAGES`, `READERS`, `MAX_HOURS` ở ô đầu notebook.
Xem trước thời gian: `ocr-vi estimate --pdf sach_vi.pdf --pages 1-300 --hours 11`.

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

## Chạy trên Kaggle (khuyến nghị)

`hunyuan` và `qwen` cần GPU (Kaggle T4 x2). Máy không có GPU chỉ chạy được `vietocr`, khoảng 4 phút/trang.
Kaggle (Python 3.13) không có bản Paddle cho GPU, nên PP-OCR chạy bằng CPU ở đó; notebook tự cài đúng gói.

1. Đóng gói PDF và khoảng trang:
   ```bash
   ocr-vi pack kaggle_upload --pdf sach_vi.pdf --pages 1-300
   ```
2. Tải thư mục `kaggle_upload/` lên Kaggle thành dataset **riêng tư**. Bằng Kaggle CLI: tạo
   `kaggle_upload/dataset-metadata.json` với nội dung `{"title": "ocr-vi-upload", "id": "<user>/ocr-vi-upload", "licenses": [{"name": "other"}]}`
   rồi chạy `kaggle datasets create -p kaggle_upload` (lần sau: `kaggle datasets version -p kaggle_upload -m "..."`).
3. Mở `notebooks/kaggle_ocr_vi.ipynb` trên Kaggle, gắn dataset, chọn **GPU T4 x2**, bật Internet, *Save & Run All*.
   Notebook không cần sửa: trang, DPI, danh sách bản đọc lấy từ `job.json` trong dataset.
4. Tải `bundle_vi.zip` ở tab Output về máy:
   ```bash
   ocr-vi import bundle_vi.zip --workdir work
   ```
   ```bash
   ocr-vi export --workdir work --out out
   ```

Duyệt các dòng nghi ngờ bằng `ocr-vi review` (trang web local): xem [docs/HUONG_DAN.md](docs/HUONG_DAN.md).

Sách dài:
- Mỗi trang được lưu ngay khi một bản đọc xong. Notebook tự dừng sau `MAX_HOURS` (11 giờ) và vẫn ghi bundle.
- Chạy tiếp: gắn output của lần trước (hoặc tải `bundle_vi.zip` lên làm dataset) rồi chạy lại; trang đã xong được bỏ qua.
- Chia cho nhiều tài khoản: mỗi tài khoản `pack` một khoảng `--pages` khác nhau, về máy `import` lần lượt từng bundle.

Tốc độ đo trên Kaggle T4 x2 (12 trang): `vietocr` và `hunyuan` chạy hai tiến trình, mỗi GPU một nửa số trang
(khoảng 18 và 25 giây/trang); `qwen` cần cả hai GPU để chứa model nên đọc từng trang (75 giây/trang). Tổng khoảng
2 phút/trang: một phiên 11 giờ đọc được khoảng 330 trang, sách 850 trang cần khoảng 28 giờ (chia 3 phiên hoặc 3
tài khoản). Bỏ `qwen` (`--readers vietocr,hunyuan`) còn khoảng 43 giây/trang, 850 trang trong khoảng 10 giờ, WER
đo được 1.6–2.0 % thay vì 0.7–0.9 %. Notebook in ước lượng trước khi đọc và thời gian thật ở ô cuối.

## Chạy trên máy

```bash
ocr-vi run --pdf sach_vi.pdf --pages 7-11 --workdir work
```

Không có GPU thì `hunyuan` và `qwen` bị bỏ qua; kết quả là bản `vietocr`. Nếu sau đó `import` bundle có hai
bản đọc kia, chạy lại lệnh `run` để ghép (không đọc lại trang đã có).

## Đầu ra

`ocr-vi export` ghi vào `out/`:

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

Trong `work/`: `ocr/vi_NNNN.json` (kết quả ghép từng trang), `ocr_alt/<bản đọc>/vi_NNNN.json` (từng bản đọc,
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
