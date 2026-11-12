# Hướng dẫn làm việc (3 người)

Sách: `Hoan Châu Ký_han.pdf` (bản Hán, 103 trang, scan in dọc). Số trang là số trang PDF (bắt đầu từ 1).
Trang 1–7 là bìa và mục lục, trang 103 là trang bản quyền (chữ ngang): không OCR. Nội dung là trang **8–102**.
Hiện trang 8–12 đã OCR (chưa review), các trang còn lại chưa OCR.
Mọi lệnh bên dưới chạy trong thư mục `ocr-zh/` của repo.

OCR Hán ưu tiên **dấu câu, số chú thích, ranh giới câu**; chữ được sửa tự động bằng bỏ phiếu ba bản đọc và bảng
thay chữ, người review chỉ xem những chỗ bị đánh dấu.

## Phân công

Mỗi người một khoảng liền nhau, 31–32 trang, làm cả OCR lẫn review:

| Người | Khoảng trang | Đã OCR sẵn (chỉ review) | Chưa OCR (OCR rồi review) |
|---|---|---|---|
| 1 | 8–39 | 8–12 | 13–39 |
| 2 | 40–71 | không | 40–71 |
| 3 | 72–102 | không | 72–102 |

Các khoảng không chồng nhau nên merge không xung đột. Không sửa trang của người khác.

## Chuẩn bị (một lần)

1. Lấy file PDF từ nhóm (không commit lên git), đặt vào `docs/pdf/` với đúng tên `Hoan Châu Ký_han.pdf`.
   Trên PowerShell tên có dấu hay bị lỗi, nên các lệnh dưới viết `"docs/pdf/*_han.pdf"`.
2. Cài đặt, Python ≥ 3.10:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -e .
   ```
   OCR chạy trên Kaggle (cần GPU), máy bạn không cần cài model.
3. Tạo nhánh riêng: `git checkout -b <tên-bạn>/ocr-zh`
4. Trên PowerShell luôn chạy Python với `python -X utf8` khi gọi module (các lệnh `ocr-zh` đã tự đặt UTF-8).

## 1. OCR các trang chưa có

Dưới đây ví dụ người 2 (trang 40–71); thay bằng khoảng của bạn. Người 1 chỉ OCR 13–39.

1. Đóng gói PDF và khoảng trang:
   ```bash
   ocr-zh pack kaggle_upload --pdf "docs/pdf/*_han.pdf" --pages 40-71
   ```
2. Tải thư mục `kaggle_upload/` lên Kaggle thành dataset **riêng tư** (giao diện web, hoặc Kaggle CLI: tạo
   `kaggle_upload/dataset-metadata.json` = `{"title": "ocr-zh-upload", "id": "<user>/ocr-zh-upload", "licenses": [{"name": "other"}]}`
   rồi `kaggle datasets create -p kaggle_upload`).
3. Trên Kaggle: *Create → New Notebook → File → Import Notebook*, chọn `notebooks/kaggle_ocr_zh.ipynb`. Gắn dataset
   (*Add Input*), chọn **GPU T4 x2**, bật **Internet**, *Save & Run All*. Không cần sửa notebook; trang và bản đọc lấy
   từ `job.json` trong dataset.
4. Xong thì tải `bundle_han.zip` ở tab Output về và nạp vào `work/`:
   ```bash
   ocr-zh import bundle_han.zip --workdir work
   ```

Thời gian khoảng 2 phút/trang trên T4 x2 (32 trang ≈ 1 giờ 5 phút, cộng khoảng 6 phút cài và tải model; số đo trên
5 trang, chưa chạy cả khoảng). Notebook tự
dừng sau 11 giờ và vẫn ghi bundle; chạy tiếp thì gắn output lần trước (hoặc tải `bundle_han.zip` lên làm dataset) rồi
chạy lại, trang đã xong được bỏ qua.

Không có cách chạy trên máy không GPU: HunyuanOCR và Qwen3-VL cần GPU.

## 2. Review

Cần ảnh trang để xem (Kaggle không gửi ảnh về):

```bash
ocr-zh render --pdf "docs/pdf/*_han.pdf" --pages 40-71 --workdir work
ocr-zh export --workdir work --out out --glossary glossary/hoan_chau_ky.tsv
python -X utf8 -m ocr_zh.review --out out --work work --state review/<tên-bạn>.json
```

Trang mở ở http://127.0.0.1:8766/ và liệt kê **mọi** dòng bị đánh dấu trong `work/`, kể cả trang ngoài phần của bạn.
Chỉ làm các dòng có "Trang N" nằm trong khoảng của bạn. Điền tên vào ô "Người soát".

Mỗi dòng là một cột chữ dọc: ảnh cột bên trái, ô sửa bên phải, chữ bị nghi được tô vàng kèm nút bấm thay bằng
chữ của các bản đọc khác. Nút `。，、；：？！「」『』《》（）` chèn tại con trỏ.
Bấm `Xong ✔` (Ctrl+Enter) để lưu và sang dòng kế.

Các cờ và việc cần làm:

| Loại | Cờ | Việc |
|---|---|---|
| Dấu câu | `punct_*`, `marker_*`, `quote_unbalanced` | Nhìn ảnh, sửa dấu cho đúng; số chú thích nhỏ `〔一〕` không được còn trong chữ |
| Chữ, **bắt buộc xem** | `char_disagree`, `char_extra` | Các bản đọc đọc khác nhau; chọn chữ đúng theo ảnh |
| Chữ, xem lướt | `char_voted`, `char_inserted`, `char_glossary` | Máy đã tự sửa; chỉ cần nhìn xem có đúng không |

Quy ước khi review:
- Giữ chữ đúng như in trong ảnh, kể cả dị thể (爲, 說…). Việc chuẩn hóa dị thể khi gióng hàng là quyết định chung
  của nhóm, chưa chốt; đừng tự đổi sang chữ hiện đại.
- Chú nhỏ hai hàng trong dòng: bọc trong `（）`. Các bản đọc chưa tự đánh dấu được loại này.
- Chữ không đọc được: để nguyên chữ máy và ghi lại số trang cho người gom.
- Bấm **Apply** (có hỏi xác nhận) để ghi các dòng đã "xong" vào `out/lines.jsonl` và bỏ cờ của chúng, giống `ocr-vi`.
  Việc này chỉ cập nhật bản `out/` trên máy bạn; kết quả bền nằm ở `review/<tên-bạn>.json` và được áp lại mỗi lần `export`.

Khi `export` chạy lại (ví dụ sau khi import thêm trang), các dòng bạn đã review được áp lại tự động. Nếu chữ
máy của dòng đó đã đổi so với lúc bạn review (đọc lại bằng bản đọc khác, đổi luật), dòng bị để nguyên và ghi vào
`out/review_conflicts.tsv` để review lại.

## 3. Nộp bài

Chỉ nộp kết quả OCR và review: `work/ocr_alt` và `review/<tên-bạn>.json`. Không nộp `out/`, `work/ocr/`, `work/pages/`,
PDF hay `.zip` lên git.

**Cách 1: Pull Request (mặc định)**

```bash
git add work/ocr_alt review/<tên-bạn>.json
git commit -m "OCR + review Hán trang 40-71"
git push -u origin HEAD
```

Mở Pull Request vào `main`.

**Cách 2: file zip (dự phòng khi merge lỗi)**

```bash
ocr-zh bundle nop_<tên-bạn>.zip --workdir work --pages 40-71 --review review/<tên-bạn>.json
```

Gửi file zip cho người gom. Người gom nạp lần lượt từng file rồi export:

```bash
ocr-zh import nop_<tên>.zip --workdir work
ocr-zh export --workdir work --out out --glossary glossary/hoan_chau_ky.tsv
```

Khi cả ba đã nộp, `out/lines.jsonl` (kèm `out/text/han_NNNN.txt`) là bản giao cho `auto-aligner`.

## Khi gặp sự cố

- `ocr-zh status --workdir work`: số trang đã đọc và giây/trang của từng bản đọc.
- Kaggle báo thiếu GPU: chưa chọn **GPU T4 x2** trong Settings của notebook.
- Lỗi chữ lạ khi gõ đường dẫn có dấu: dùng `"docs/pdf/*_han.pdf"` như trên.
- Trang bị đọc lệch cột hoặc sai thứ tự câu: ghi số trang và báo người gom, đừng sửa tay cả đoạn.
- Một tên riêng bị đọc sai ở mọi trang (như `灝`): báo người gom thêm vào `glossary/hoan_chau_ky.tsv`.
