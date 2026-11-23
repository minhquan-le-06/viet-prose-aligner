# Hướng dẫn làm việc (bản Hán)

Mọi lệnh bên dưới chạy trong thư mục `ocr-zh/` của repo.

Với PDF chung **Thơ văn Trạng Bùng** (471 trang), dùng crop theo vùng và workdir riêng tại
`work/tbung-zh`; hướng dẫn và giới hạn dữ liệu hiện có ở [docs/TBUNG.md](TBUNG.md).

OCR Hán ưu tiên **dấu câu, số chú thích, ranh giới câu**; chữ được sửa tự động bằng bỏ phiếu ba bản đọc và bảng
thay chữ, người review chỉ xem những chỗ bị đánh dấu.

## Mỗi sách một thư mục

File trang chỉ đặt tên theo số trang (`han_NNNN`), nên mỗi sách có thư mục riêng và **mọi lệnh phải ghi rõ thư mục
của sách** (`--workdir`, `--out`, `--reviews`, `--review-dir`, `--work` đều bắt buộc, không có mặc định):

| | Hoan Châu Ký | Kiến Văn Lục |
|---|---|---|
| PDF (`docs/pdf/`, không commit) | `Hoan Châu Ký_han.pdf` | `kien_van_luc_han.pdf` |
| Kết quả đọc (`--workdir`, `--work`) | `work/hoan-chau-ky` | `work/kien-van-luc` |
| Bản ghép, review UI (`--out`) | `out/hoan-chau-ky` | `out/kien-van-luc` |
| Bài review (`--reviews`, `--review-dir`) | `review/hoan-chau-ky/<tên>.json` | `review/kien-van-luc/<tên>.json` |
| Bảng thay chữ (`--glossary`) | `glossary/hoan_chau_ky.tsv` | `glossary/kien_van_luc.tsv` (tạo khi cần) |

Các ví dụ dưới đây dùng Kiến Văn Lục; với Hoan Châu Ký thay cả năm đường dẫn theo cột bên trái.

> **Cảnh báo khi import bundle (Kaggle hoặc zip nộp bài).** `ocr-zh import` ghi thẳng vào `--workdir` bạn đưa, không
> kiểm bundle thuộc sách nào. Import bundle Kiến Văn Lục vào `work/hoan-chau-ky` sẽ **ghi đè im lặng** các trang Hoan
> Châu Ký trùng số (17–81). Trước khi import, xem lại `job.json` của dataset đã đóng gói (trường `source` là tên PDF)
> và lệnh có đúng `--workdir work/<sách>` và `--review-dir review/<sách>` chưa.

## Sách và phân công

### Hoan Châu Ký

`Hoan Châu Ký_han.pdf` (103 trang, scan in dọc). Số trang là số trang PDF (bắt đầu từ 1).
Trang 1–7 là bìa và mục lục, trang 103 là trang bản quyền (chữ ngang): không OCR. Nội dung là trang **8–102**.
**Xong**: trang 8–102 đã OCR (đủ 3 bản đọc) và review, 0 dòng còn cờ; `export` ra 1.441 dòng thân bài và tiêu đề.
Bài review: `review/hoan-chau-ky/GiaHuy.json` (56–102), `bach.json` (8–55), `MinhQuan.json` (xoá số trang 三二一 bị
xếp nhầm vào thân bài ở trang 55).

### Kiến Văn Lục (見聞録)

Bản Hán nằm trong tập 15 của bộ 《越南漢文小説集成》 (Thượng Hải Cổ tịch), sách trang 1–80. `kien_van_luc_han.pdf` là
trang 1–87 của PDF tập 15, cắt ra giữ nguyên ảnh, nên **số trang `han_NNNN` = số trang PDF của tập 15** (= trang sách + 7).
Nhận file từ nhóm, hoặc tự cắt từ `VN - Viet Nam Han Van Tieu Thuyet Tap Thanh - Chi Ver - 15.pdf`:

```bash
python -c "import pymupdf as f; s=f.open('../ocr-vi/docs/pdf/VN - Viet Nam Han Van Tieu Thuyet Tap Thanh - Chi Ver - 15.pdf'); d=f.open(); d.insert_pdf(s, from_page=0, to_page=86); d.save('docs/pdf/kien_van_luc_han.pdf')"
```

| Trang PDF | Nội dung | OCR? |
|---|---|---|
| 1–7 | bìa, lời nói đầu và mục lục cả tập | không |
| 8 | trang tên sách 見聞録 | không |
| 9–12 | 提要 (lời giới thiệu của người biên tập hiện đại) | không |
| 13–16 | 目録 (mục lục của sách) | không |
| **17–24** | 4 bài tựa 序一–序四 (bản Việt trang 6–21) | **có** |
| **25–81** | 卷之一, 卷之二: 雷首坡 … 海山洞 (bản Việt trang 22–108) | **có** |
| 82–87 | 補編 (6 truyện phụ, bản Việt không có) | không |

**Một người** làm cả khoảng **17–81** (65 trang, OCR rồi review). Chưa trang nào được OCR.

Không sửa trang hay bài review của người khác.

## Chuẩn bị (một lần)

1. Lấy file PDF từ nhóm (không commit lên git), đặt vào `docs/pdf/` đúng tên ở bảng trên. Tên Kiến Văn Lục để ASCII
   (`kien_van_luc_han.pdf`): tên có dấu lưu dạng NFD làm `run`/`pack` không tìm thấy file. Với Hoan Châu Ký, viết
   `"docs/pdf/Hoan*_han.pdf"` thay cho tên có dấu (`"docs/pdf/*_han.pdf"` giờ khớp hai file và bị từ chối).
2. Cài đặt, Python ≥ 3.10:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -e ".[dev]"
   ```
   OCR chạy trên Kaggle (cần GPU), máy bạn không cần cài model.
3. Tạo nhánh riêng: `git checkout -b <tên-bạn>/ocr-zh-kvl`
4. Trên PowerShell luôn chạy Python với `python -X utf8` khi gọi module (các lệnh `ocr-zh` đã tự đặt UTF-8).

## 1. OCR các trang chưa có

1. Đóng gói PDF và khoảng trang:
   ```bash
   ocr-zh pack kaggle_upload --pdf docs/pdf/kien_van_luc_han.pdf --pages 17-81
   ```
2. Tải thư mục `kaggle_upload/` lên Kaggle thành dataset **riêng tư** (giao diện web, hoặc Kaggle CLI: tạo
   `kaggle_upload/dataset-metadata.json` = `{"title": "ocr-zh-kvl", "id": "<user>/ocr-zh-kvl", "licenses": [{"name": "other"}]}`
   rồi `kaggle datasets create -p kaggle_upload`). Dùng tên dataset khác cho mỗi sách để không nhầm bundle.
3. Trên Kaggle: *Create → New Notebook → File → Import Notebook*, chọn `notebooks/kaggle_ocr_zh.ipynb`. Gắn dataset
   (*Add Input*), chọn **GPU T4 x2**, bật **Internet**, *Save & Run All*. Không cần sửa notebook; trang và bản đọc lấy
   từ `job.json` trong dataset.
4. Xong thì tải `bundle_han.zip` ở tab Output về và nạp vào **thư mục của sách** (xem cảnh báo ở trên):
   ```bash
   ocr-zh import bundle_han.zip --workdir work/kien-van-luc --review-dir review/kien-van-luc
   ocr-zh status --workdir work/kien-van-luc
   ```

Thời gian khoảng 2 phút/trang trên T4 x2 (65 trang ≈ 2 giờ 10 phút, cộng khoảng 6 phút cài và tải model; số đo trên
Hoan Châu Ký). Notebook tự dừng sau 11 giờ và vẫn ghi bundle; chạy tiếp thì gắn output lần trước (hoặc tải
`bundle_han.zip` lên làm dataset) rồi chạy lại, trang đã xong được bỏ qua.

Không có cách chạy trên máy không GPU: HunyuanOCR và Qwen3-VL cần GPU.

## 2. Review

Cần ảnh trang để xem (Kaggle không gửi ảnh về):

```bash
ocr-zh render --pdf docs/pdf/kien_van_luc_han.pdf --pages 17-81 --workdir work/kien-van-luc
ocr-zh export --workdir work/kien-van-luc --out out/kien-van-luc --reviews review/kien-van-luc
python -X utf8 -m ocr_zh.review --out out/kien-van-luc --work work/kien-van-luc --state review/kien-van-luc/<tên-bạn>.json
```

(Khi đã có `glossary/kien_van_luc.tsv`, thêm `--glossary glossary/kien_van_luc.tsv` vào `export`.)

Trang mở ở http://127.0.0.1:8766/ và liệt kê **mọi** dòng bị đánh dấu của sách, kể cả trang ngoài phần của bạn.
Chỉ làm các dòng có "Trang N" nằm trong khoảng của bạn. Điền tên vào ô "Người soát".

Mỗi dòng là một cột chữ dọc: ảnh cột bên trái, ô sửa bên phải, chữ bị nghi được tô vàng kèm nút bấm thay bằng
chữ của các bản đọc khác. Nút `。，、；：？！「」『』《》（）` chèn tại con trỏ.
Bấm `Xong ✔` (Ctrl+Enter) để lưu và sang dòng kế.

**Nút "Ngữ cảnh: tắt/bật"** (góc trên, nhớ trạng thái giữa các lần mở). Khi bật:
- danh sách bên trái chen thêm 2 dòng trước và 2 dòng sau mỗi cột có cờ, cùng trang, theo thứ tự đọc (tiêu đề ngang
  trên cùng trước, rồi các cột từ phải sang trái), kể cả tiêu đề, số trang, noise. Các dòng này nền nhạt, nhãn là loại dòng;
- khung chi tiết có thêm một dải ảnh + chữ của các dòng đó, xếp như trên trang (dòng trước bên phải, dòng sau bên
  trái, dòng đang xét viền xanh); bấm vào một ô để nhảy sang dòng đó;
- dòng ngữ cảnh sửa và Apply được như dòng có cờ. Dòng ngữ cảnh không có chữ đánh dấu (không có nút chọn chữ):
  sửa thẳng cả dòng trong ô. Dùng để nối câu bị tách qua cột, sửa chữ máy đọc sai ở cột không bị cờ, hoặc xóa
  chữ của dòng noise đọc ra từ dấu ấn.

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
- Bấm **Apply** (có hỏi xác nhận) để ghi các dòng đã "xong" vào `out/<sách>/lines.jsonl` và bỏ cờ của chúng, giống
  `ocr-vi`. Việc này chỉ cập nhật bản `out/` trên máy bạn; kết quả bền nằm ở `review/<sách>/<tên-bạn>.json` và được
  áp lại mỗi lần `export`.

Khi `export` chạy lại (ví dụ sau khi import thêm trang), các dòng bạn đã review được áp lại tự động. Nếu chữ
máy của dòng đó đã đổi so với lúc bạn review (đọc lại bằng bản đọc khác, đổi luật), dòng bị để nguyên và ghi vào
`out/<sách>/review_conflicts.tsv` để review lại.

### Lưu ý bố cục Kiến Văn Lục

Cùng bộ sách in với Hoan Châu Ký: chữ dọc, đọc phải sang trái; tiêu đề ngang `◇越南漢文小説集成◇` trên cùng mỗi
trang; tiêu đề chạy dọc ở lề (`卷之一 再生`, `序二`, `見聞録`) và số trang chữ Hán (`一三`) ở góc dưới; dấu ấn mờ
"PDG" ở nửa dưới. Ảnh rõ, không thấy trang bị cắt mép ở các trang đã xem (15, 17–27, 36, 40, 60, 79–82). Rủi ro so
với luật trong `src/ocr_zh/layout_zh.py`:
- **Tên truyện** (`雷首坡`, `義虎`, `古鄰烈婦`…) và `卷之一`, `序一` không có dạng `第…回` nên không thành `heading`
  mà thành `body`; tên 2 chữ đọc với độ tin cậy < 0.7 bị coi là `noise` và **mất khỏi bản ghép**. Bật "Ngữ cảnh" để
  thấy và sửa chúng; ghi lại trang có tên truyện bị mất.
- **Dòng ký tên cuối bài tựa** (`表弟天台陳名瑠拜書`) in chữ nhỏ, lệch xuống dưới, nằm đè lên dấu ấn: dễ đọc sai và
  bị coi là đầu đoạn mới.
- **Chữ nhỏ trong dòng** (tác giả tự xưng `瑠` trong bài tựa) cỡ chữ nhỏ hơn: bản đọc có thể bỏ sót.
- **【校勘記】** (chú thích hiệu khám) ở cuối truyện, cột chữ nhỏ bên trái, nằm trong vùng thân bài nên vào `body`
  như ở Hoan Châu Ký; số chú thích `〔一〕` trong thân bài phải khớp với nó.
- **Dấu ấn PDG** chồng lên chữ ở nửa dưới vài trang: có thể sinh dòng noise hoặc chữ sai ở cuối cột.

## 3. Nộp bài

Chỉ nộp kết quả OCR và review: `work/<sách>/ocr_alt` và `review/<sách>/<tên-bạn>.json`. Không nộp `out/`,
`work/<sách>/ocr/`, `work/<sách>/pages/`, PDF hay `.zip` lên git.

**Cách 1: Pull Request (mặc định)**

```bash
git add work/kien-van-luc/ocr_alt review/kien-van-luc/<tên-bạn>.json
git commit -m "KVL: OCR + review Hán trang 17-81"
git push -u origin HEAD
```

Mở Pull Request vào `main`.

**Cách 2: file zip (dự phòng khi merge lỗi)**

```bash
ocr-zh bundle nop_<tên-bạn>.zip --workdir work/kien-van-luc --pages 17-81 --review review/kien-van-luc/<tên-bạn>.json
```

Gửi file zip cho người gom, nói rõ sách nào. Người gom nạp vào đúng thư mục của sách rồi export:

```bash
ocr-zh import nop_<tên>.zip --workdir work/kien-van-luc --review-dir review/kien-van-luc
ocr-zh export --workdir work/kien-van-luc --out out/kien-van-luc --reviews review/kien-van-luc
```

Khi nộp đủ, `out/<sách>/lines.jsonl` (kèm `out/<sách>/text/han_NNNN.txt`) là bản giao cho `auto-aligner`.

## Khi gặp sự cố

- `ocr-zh status --workdir work/<sách>`: số trang đã đọc và giây/trang của từng bản đọc.
- `error: the following arguments are required`: thiếu đường dẫn của sách (xem bảng "Mỗi sách một thư mục").
- Kaggle báo thiếu GPU: chưa chọn **GPU T4 x2** trong Settings của notebook.
- Lỗi chữ lạ khi gõ đường dẫn có dấu: dùng `"docs/pdf/Hoan*_han.pdf"` như trên.
- Trang bị đọc lệch cột hoặc sai thứ tự câu: ghi số trang và báo người gom, đừng sửa tay cả đoạn.
- Một tên riêng bị đọc sai ở mọi trang (như `灝`): báo người gom thêm vào bảng thay chữ của sách
  (`glossary/hoan_chau_ky.tsv`, `glossary/kien_van_luc.tsv`).
