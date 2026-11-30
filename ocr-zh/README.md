# ocr-zh — OCR Hán cho sách scan in dọc

Đã dùng cho: Hoan Châu Ký, Kiến văn lục, Thơ văn Trạng Bùng và bốn tác phẩm trong Tổng tập văn học Việt Nam tập 2.
Sách chữ Hán in ngang lẫn tiếng Việt (Trạng Bùng, thơ Thượng sĩ ngữ lục) dùng cách cắt vùng trong
[docs/TBUNG.md](docs/TBUNG.md) và [docs/TSNL.md](docs/TSNL.md).

Module 2 trong 4 module của dự án gióng hàng Hán–Việt (`ocr-vi`, `ocr-zh`, `auto-aligner`, `human-labelling`).
Đầu vào là PDF scan bản Hán (cột chữ dọc, đọc từ phải sang trái); đầu ra là văn bản theo từng cột, kèm hộp toạ độ,
loại dòng và cờ cho người soát.

**Cộng tác viên: đọc [docs/HUONG_DAN.md](docs/HUONG_DAN.md)** (phân công trang, OCR, review, nộp bài).

## Mục tiêu và cách làm

Bộ gióng hàng cắt câu theo dấu kết câu, nên OCR Hán phải đúng **dấu câu (。，、；：？！「」『』《》), số chú thích
và thứ tự câu** trước; chữ đúng là ưu tiên thứ hai và được sửa bằng bỏ phiếu cộng bảng thay chữ theo sách.
Module chạy ba bản đọc rồi bỏ phiếu theo từng ký tự:

| Bản đọc | Model | Vai trò |
|---|---|---|
| `cols` | PP-OCRv6 dò cột; mỗi cột đọc bằng `tencent/HunyuanOCR` | Khung cột + hộp toạ độ + thứ tự đọc |
| `hpage` | `tencent/HunyuanOCR` trên vùng thân bài | Phiếu về chữ và dấu câu |
| `qwen` | `Qwen/Qwen3-VL-8B-Instruct` nguyên trang | Phiếu về chữ và dấu câu |

```
render → PP-OCR dò cột → layout_zh → ba bản đọc → xóa số chú thích → bỏ phiếu → hậu xử lý → export → review
```

- Xóa số chú thích: dạng có ngoặc (`〔一〕`) luôn xóa; dạng trần chỉ xóa khi đúng số kế tiếp trong dãy của mỗi 回.
- Bỏ phiếu: gióng ký tự ba bản đọc; dị thể (爲/為) coi như cùng chữ và giữ chữ của `cols`. Hai bản đọc cùng khác
  `cols` thì thay; ba bản đọc khác nhau thì giữ `cols` và gắn cờ. Dấu câu bỏ phiếu theo từng khe giữa hai chữ.
- Hậu xử lý: chuẩn hóa dấu, `。` cuối đoạn, kiểm cân ngoặc, rồi áp bảng thay chữ của sách (`glossary/`).

Số đo trên 5 trang Hoan Châu ký (PDF pp.8–12): dấu câu F1 = 1.000 và 53/53 ranh giới câu trên pp.8–9 (có bản chuẩn),
lỗi chữ 13 → 1 trên 881 chữ. Con số pp.8–9 **không độc lập** (luật được viết sau khi xem chính hai trang này).
Chi tiết, các phương án đã thử và giới hạn: [docs/MEASUREMENTS.md](docs/MEASUREMENTS.md).

### Bản khắc (`work/<sách>/book.json`)

`{"profile": "woodblock"}`: không tự thêm dấu câu, ghép chú nhỏ hai hàng thành `（）`, nhận tiêu đề. Thêm
`"ring_pages": [938, 939, 940]` cho những trang có chấm câu in sẵn (chỉ cần một bản đọc thấy là giữ). Sách không có
file này chạy như bản in thường. Ghi chú lần chạy thật: [docs/TTVH2_PILOT.md](docs/TTVH2_PILOT.md).

## Cài đặt

```bash
pip install -e .
```

Model chỉ chạy trên Kaggle (GPU T4 x2); máy bạn không cần cài. Muốn chạy trên máy có GPU: `pip install -e ".[ocr]"`.

## Chạy OCR và review

Kaggle (`pack`, `import`), `render`, `review`, nộp bài: xem [docs/HUONG_DAN.md](docs/HUONG_DAN.md). Tóm tắt:

```bash
# mỗi sách một thư mục: work/<sách>, out/<sách>, review/<sách> (hoan-chau-ky, kien-van-luc); các đường dẫn là bắt buộc
ocr-zh pack kaggle_upload --pdf docs/pdf/kien_van_luc_han.pdf --pages 17-81      # rồi chạy notebooks/kaggle_ocr_zh.ipynb
ocr-zh import bundle_han.zip --workdir work/kien-van-luc --review-dir review/kien-van-luc
ocr-zh render --pdf docs/pdf/kien_van_luc_han.pdf --pages 17-81 --workdir work/kien-van-luc
ocr-zh export --workdir work/kien-van-luc --out out/kien-van-luc --reviews review/kien-van-luc
python -X utf8 -m ocr_zh.review --out out/kien-van-luc --work work/kien-van-luc --state review/kien-van-luc/<tên-bạn>.json
```

Trên PowerShell luôn dùng `python -X utf8` khi gọi module; tên PDF có dấu thì viết dạng `"docs/pdf/Hoan*_han.pdf"`.
Hoan Châu Ký: thay bằng `work/hoan-chau-ky`, `out/hoan-chau-ky`, `review/hoan-chau-ky`, `--glossary glossary/hoan_chau_ky.tsv`.

## Giao diện review

Mở `http://127.0.0.1:8766/`. Bên trái: danh sách dòng có cờ (lọc `punct` / `char` / `both`, chỉ dòng
`char_disagree`/`char_extra`, ẩn dòng đã xong). Giữa: ảnh cột (khung theo `box`) cạnh ô sửa chữ; chữ có
`edits` được tô vàng, mỗi edit có nút chữ gốc / chữ hiện tại / chữ của `hpage`, `qwen` để bấm thay một lần.
Nút `。，、；：？！「」『』《》（）` chèn tại con trỏ. `Xong ✔` lưu và sang dòng kế (Ctrl+Enter).
Nút "Ngữ cảnh: tắt/bật" (nhớ trong localStorage) chen 2 dòng trước/sau mỗi cột có cờ (mọi loại dòng, cùng trang,
theo `reading_order`: dòng ngang trước, rồi cột phải sang trái) vào danh sách và thêm dải ảnh + chữ của chúng; các
dòng đó sửa nguyên dòng (không có chip) và Apply được như dòng có cờ.

- Mỗi lần lưu ghi ngay vào file `--state` (mặc định `out/<sách>/review_state.json`; cộng tác viên dùng `review/<sách>/<tên>.json`,
  file này được commit). Mỗi dòng page:idx: `orig`, `text`, `done`, `by`, `at`.
- `ocr-zh export` tự áp lại mọi `review/<sách>/*.json` (thư mục `--reviews`) (chỉ dòng "xong") lên kết quả vừa ghép; dòng có chữ máy khác với `orig`
  lúc review thì để nguyên và ghi vào `out/<sách>/review_conflicts.tsv`. Hai người cùng sửa một dòng: lần sau thắng.
- Nút **Apply** (như `ocr-vi`): ghi các cột đã xong vào `out/<sách>/lines.jsonl` (cờ → `reviewed`; bản cũ ở `lines.jsonl.bak`),
  bỏ dòng đó khỏi `review_flags.tsv` và viết lại `out/text/han_NNNN.txt`. Chỉ ảnh hưởng `out/` của máy bạn.
- Nút "Xuất trang đã sửa" hoặc `python -X utf8 -m ocr_zh.review --export` ghi `out/review_text/han_NNNN.txt`.
- Vị trí `pos` của edit theo văn bản gốc; nếu chèn/xóa chữ làm lệch độ dài cột thì nút có thể trỏ sai chữ: thay chữ
  trước, chèn/xóa dấu sau.
- Chỉ dùng thư viện chuẩn + Pillow.

## Đầu ra

`ocr-zh export` ghi vào `out/`:

| File | Nội dung |
|---|---|
| `lines.jsonl` | **File giao cho `auto-aligner`.** Mỗi cột chữ một bản ghi (xem dưới). |
| `text/han_NNNN.txt` | Văn bản từng trang: một cột một dòng, dòng trống trước đầu đoạn, `# ` trước tiêu đề. |
| `review_flags.tsv` | Các dòng cần người soát: `page, idx, type (punct/char/both), flags, edits, text`. |
| `review_conflicts.tsv` | Dòng đã review nhưng chữ máy đã đổi sau đó (chỉ có khi có xung đột). |

Một bản ghi trong `lines.jsonl`:

```json
{"page": 9, "idx": 2, "kind": "body", "text": "定年間，復加贈亞郡公。其父考景呂蒙贈肇先侯。人皆謂此地之鍾靈云。所生一男，諱灝。",
 "merged": "定年間，復加贈亞郡公。其父考景昌蒙贈肇先侯。人皆謂此地之鍾靈云。所生一男，諱瀡。",
 "flags": ["char_glossary", "char_voted"], "conf": 0.974, "engine": "han:cols+hpage+qwen+post", "para": false,
 "edits": [{"pos": 15, "kind": "voted", "a": "昌", "text": "呂", "votes": {"hpage": "呂", "qwen": "呂"}},
           {"pos": 38, "kind": "glossary", "a": "瀕", "text": "灝", "votes": {}}],
 "box": [1252.0, 295.0, 1304.0, 1791.0]}
```

Ví dụ là một dòng thật: `cols` đọc `景昌` (ảnh in `景呂`), hai bản đọc kia cùng đọc `呂` nên được thay (`char_voted`);
tên `灝` được thay theo bảng (`char_glossary`). Cả hai chỗ chỉ cần xem lướt.

- `page`: số trang PDF (từ 1). `idx`: thứ tự đọc trong trang (cột bên phải trước).
- `kind`: `heading` (回, 節…), `body`, `header`, `page_no`, `noise`. Bộ gióng hàng chỉ dùng `body` và `heading`.
- `text`: văn bản đã xóa số chú thích và áp bỏ phiếu. `merged`: văn bản của `cols` trước các bước đó.
- `para`: cột này mở đầu một đoạn. Cột là cột in trên trang: nối cột thành câu, ghép câu qua trang và tách câu
  là việc của `auto-aligner` (`src/ocr_zh/split_zh.py` có hàm tách câu mẫu).
- `box`: `[x0, y0, x1, y1]` theo pixel của ảnh trang ở DPI trong `job.json` (mặc định 200).
- `edits`: từng chữ đã đổi hoặc bị nghi, `pos` là vị trí trong `text`.

## Cờ

Dấu câu (`type = punct`): `marker_removed`, `marker_suspect`, `punct_voted`, `punct_disagree`, `punct_added`,
`punct_fixed`, `quote_unbalanced`, `note_marked`.

Chữ (`type = char`), chi tiết từng chỗ nằm trong trường `edits`:

| Cờ | Nghĩa | Ghi trong cột `edits` | Cần soát |
|---|---|---|---|
| `char_voted` | hai bản đọc cùng khác `cols`, đã thay | `昌→呂@15` | xem lướt |
| `char_inserted` | hai bản đọc cùng có chữ mà `cols` thiếu, đã chèn | `+木瓜@8` | xem lướt |
| `char_glossary` | thay theo bảng của sách | `瀕→灝@2` | xem lướt |
| `char_disagree` | các bản đọc đọc khác nhau, giữ `cols` | `稟?稾/墓@9` | **có** |
| `char_extra` | chỉ `cols` có đoạn chữ này, giữ nguyên | `!曾@0` | **có** |

Dòng đã review có cờ `reviewed`. Bảng thay chữ: `glossary/<sách>.tsv`, mỗi dòng `các chữ đọc sai<TAB>chữ đúng`.

Trong `work/<sách>/`: `ocr_alt/<bản đọc>/han_NNNN.json` (từng bản đọc, **commit**, đủ để ghép lại), `ocr/` (kết quả ghép, sinh lại
được, không commit), `pages/` (ảnh trang, không commit). `review/<sách>/<tên>.json` ở thư mục gốc của module (commit).

## Cấu trúc code

| File | Việc |
|---|---|
| `src/ocr_zh/readers.py` | Chạy ba bản đọc (mỗi GPU một tiến trình), lưu theo trang, ghép theo thứ tự trang. |
| `src/ocr_zh/layout_zh.py` | Cột phải sang trái, phân loại dòng, nhận đầu đoạn. |
| `src/ocr_zh/vote_zh.py` | Bỏ phiếu chữ và dấu câu theo ký tự, gắn cờ. |
| `src/ocr_zh/variants.py` | So dị thể (OpenCC t2s), bảng thay chữ theo sách. |
| `src/ocr_zh/post_zh.py` | Chuẩn hóa dấu, xóa số chú thích, `。` cuối đoạn, kiểm cân ngoặc. |
| `src/ocr_zh/split_zh.py` | Tách câu; định dạng trang văn bản. |
| `src/ocr_zh/review/` | Giao diện review, lưu trạng thái, áp lại `review/<sách>/*.json`. |
| `src/ocr_zh/cli.py` | Lệnh `run`, `export`, `status`, `pack`, `bundle`, `import`, `render`, `variants`. |
| `eval/eval_zh.py` | Chấm dấu câu và lỗi chữ so với `eval/ref/` (bản chuẩn pp.8–9). |
| `tests/` | `pytest` cho phần xử lý văn bản và review (không cần model). |

`python -X utf8 -m pytest` chạy test; `python -X utf8 eval/eval_zh.py --ref eval/ref --hyp tests/data --post` chấm
dấu câu trên dữ liệu mẫu; `ocr-zh variants` ghi từng bản đọc và từng bước ghép vào `out/variants/` để chấm.

## Giới hạn đã biết

- Dấu câu và lỗi chữ mới đo trên 5 trang của một cuốn sách; các sách khác được người review sửa nhưng không đo.
- **Chú nhỏ hai hàng trong dòng chưa tự đánh dấu** (không bản đọc nào làm được); người review tự bọc `（）`.
- Tên `灝` đọc sai ở mọi bản đọc (ảnh scan mờ); bảng thay chữ đổi `瀕 瀦 瀡 瀾 瀲 瀬` thành `灝`, có thể đổi nhầm nếu sách
  dùng các chữ đó ở nghĩa khác (có cờ `char_glossary` để xem).
- Hai bản đọc cùng sai giống nhau sẽ thắng `cols` dù `cols` đúng; chỗ cả ba bản đọc cùng sai thì không có cờ.
- Số chú thích trần trùng đúng số kế tiếp sẽ bị xóa nhầm số thật (có cờ `marker_removed`).
- Thời gian tham khảo trên T4 x2: Thiền uyển tập anh phần Hán (147 trang) mất 149 phút.
