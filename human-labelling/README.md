# human-labelling

Đã dùng để duyệt: Kiến văn lục, Hoan Châu Ký (`hoan-chau-ky-v2b`), thơ Trạng Bùng (`tbung`) và bốn tác phẩm của Tổng tập tập 2
(`khoa-hu-luc`, `tsnl-tho`, `tsnl-van`, `thien-uyen-tap-anh`, `tam-to-thuc-luc`). Quyết định của người duyệt nằm trong `review/<book>/`.

Giao diện người soát cho bước gióng Hán–Việt (`../auto-aligner`). Chỉ hiện chỗ máy chưa chắc; mỗi chỗ sửa là một **ràng buộc cứng**, tiết đó được gióng lại và posterior cập nhật ngay.

## Cài đặt

```bash
cd human-labelling
python -m venv .venv && .venv/Scripts/python -m pip install -e ../auto-aligner -e ".[images,dev]"
```

## Chạy

```bash
.venv/Scripts/human-labelling serve --book hoan-chau-ky --work ../auto-aligner/work/hoan-chau-ky --review review/hoan-chau-ky [--port 8765] [--reviewer TEN]
```

Mở `http://127.0.0.1:8765/` (`#1.1` để vào thẳng tiết). Lúc khởi động server fit lại scorer ở nền (~1–2 phút, cùng lệnh với `auto-aligner align`); trong lúc đó xem và duyệt bình thường, thao tác sửa đợi scorer xong.
Không có `04_signals.npz` hoặc `--no-fit` thì chỉ duyệt/ghi quyết định, không gióng lại được.

Đầu vào đọc từ `--work`: `02_units.jsonl`, `05_align.jsonl`, `mt_vi.jsonl`, `04_signals.npz`, và `06_triage.jsonl` nếu có (bead có `status`, `region`, `judge`; nếu không có thì posterior < 0.9 là `human`).
Ảnh crop theo `box` của `ocr-*/out/<book>/lines.jsonl`, render từ `ocr-vi/docs/pdf` (300 dpi) và `ocr-zh/docs/pdf` (200 dpi) vào `.cache/` (không commit); thiếu PDF thì giao diện vẫn chạy, chỉ không có ảnh (`--vi-pdf --zh-pdf --vi-dpi --zh-dpi` để đổi).

## Ba tab (`Tab`, `v`)

Thứ tự tab: **Toàn văn** (mặc định khi mở UI hoặc chọn tiết), Tiết, Hàng đợi. Toàn văn là một lưới hàng: Hán, MT, Việt của cùng một hàng thẳng nhau; sửa chữ ngay trong đó (`e`/double-click/`Enter`), `i` bật/tắt ảnh dòng (ảnh Hán bên trái ô Hán, ảnh Việt dưới ô Việt; nhớ trạng thái trong trình duyệt; ảnh tải lười).

- **Queue:** các vùng bead `human` liên tiếp, posterior thấp nhất trước. Duyệt xong thì vùng co lại.
- **Section:** mọi bead của một tiết theo thứ tự. Dùng để duyệt trọn một tiết làm gold: sửa xong bấm `F` (*Mark section reviewed*), mọi bead được khoá và `gold.jsonl` được xuất.

Mỗi dòng hiện bead hiện tại ±2 bead lân cận, Hán và Việt cạnh nhau, posterior, trạng thái (`done`/`auto`/`llm`/`human`), lý do của judge, MT của bead đang chọn; `i` bật ảnh crop.

## Phím

| Phím | Việc |
|---|---|
| `↑` `↓` | bead trước / sau |
| `a`, `Enter` | duyệt bead (khoá) rồi sang bead sau |
| `←` `→` | op `move`: đẩy đơn vị Hán đầu của hàng lên hàng trên (`←`, d=−1) / đơn vị cuối xuống hàng dưới (`→`, d=+1); focus theo đơn vị, bead rỗng bị bỏ (op `shift` cũ vẫn còn) |
| `Shift`+`←` `→` | như trên, phía Việt |
| `m` | gộp với bead sau (hỏi lại nếu tạo bead 2-n) |
| `Backspace` | gộp vào bead trên |
| `Delete` | bật/tắt cờ `junk` (khoá; export bỏ hàng khỏi TSV/XLSX) |
| `r` | chia lại dải hàng (`Shift`+`↑↓` chọn): op `resplit`, mỗi dòng textarea một hàng |
| `v` | chuyển Toàn văn ↔ Tiết |
| `s` | tách (nhập `số đv Hán,số đv Việt` của phần đầu) |
| `t` rồi `1–5` | gán loại lỗi: OMISSION, ADDITION, MISSING, MISALIGN, OTHER (`0` xoá) |
| `e` / double-click | gõ lại chữ của hàng: ô Hán và ô Việt thành textarea; `Enter` lưu, `Ctrl`+`Enter` lưu và đẩy phần cắt xuống bead sau, `Esc` huỷ, `Tab` đổi ô |
| `Alt`+`Shift`+`←` `→` | dời ranh giới Việt cả một câu (theo `sent` của đơn vị; không có `sent` thì một đơn vị) |
| `u` | hoàn tác |
| `n` `p` | vùng / bead bất định kế tiếp / trước |
| `i` | bật/tắt ảnh dòng (cả tab Tiết và Toàn văn) |
| `F` | đánh dấu cả tiết đã duyệt (hoặc bỏ dấu) |

## Dải ngữ cảnh và gõ chữ

- Cả tiết vẽ một lần (đổi focus chỉ đổi class, không dựng lại DOM); mỗi hàng có Hán | MT (từng câu Hán một dòng) | Việt, kèm trạng thái và posterior. Bấm vào hàng để dời con trỏ. `‖` đánh dấu ranh giới câu (`sent`) trong một hàng.
- **Gõ chữ:** sửa là **lớp phủ** trong JSON review (`edits: {id đơn vị: chữ mới}`, `splits`: đơn vị bị tách thành `…a`/`…b`); `02_units.jsonl` không bị ghi. Hàng sửa thành khoá cứng. Với `Ctrl`+`Enter`, nếu chữ gõ vào ô là **tiền tố** của văn bản hai hàng liền nhau (xoá đuôi, hoặc gõ thêm phần đầu hàng sau) thì ranh giới dời tới đó và đơn vị bị cắt giữa chừng được tách thành hai nguyên tử. Bỏ trống ô để dời hết sang hàng sau.
- Sau khi tách, các bead chưa khoá vẫn dùng điểm cũ (ánh xạ chỉ số); bead nằm trong vùng đã sửa có điểm cục bộ `local` (CPU, không embedding: độ dài + trùng âm Hán-Việt + thực thể/số; thêm chrF với MT khi MT còn đúng). Đây là bản dự phòng đến khi auto-aligner mở hàm chấm không-embedding.
- Sửa chữ **Hán**: MT của câu đó bị đánh dấu cũ (nhãn **MT cũ**), `local` bỏ chrF/MT. Sửa chữ **Việt**: MT vẫn đúng. Không chạy lại Hy-MT2 ở đây.
- `gold.jsonl` đọc lớp phủ (thêm `edited`, `mt_stale`). `u` hoàn tác cả chữ lẫn khoá.

## Cách sửa thành ràng buộc

Bead đã khoá `(i, j, a, b)` = `zh[i:i+a] ↔ vi[j:j+b]` của tiết. Hai góc của nó thành `links` cho `auto_aligner.align.run`; mọi bead ứng viên nằm bên trong bị loại, nên bead khoá là đường duy nhất qua đoạn đó và **có thể mang hình dạng bất kỳ** (không giới hạn kiểu bead của HMM). Phần còn lại được gióng lại, nên các bead sau tự chắc hơn.
Sửa không có đường khả dĩ (ví dụ bead khoá nằm ngoài dải ±30 đơn vị) bị từ chối và trạng thái giữ nguyên. Tiết khoá kín từng bead thì không cần scorer.

## Dữ liệu ra (commit)

- `review/<book>/<sec>.json`: `locks` (bead khoá, id đơn vị, loại lỗi, người, thời điểm), `log` (hoàn tác được, tối đa 200), `reviewed`, `reviewer`, `updated`, `beads` (đường gióng hiện tại).
- `review/<book>/gold.jsonl`: bead cuối của các tiết đã đánh dấu duyệt xong (`sec, type, zh, vi, zh_text, vi_text, tag, posterior, reviewer, ts`). Tự ghi lại mỗi lần đổi dấu duyệt; hoặc `human-labelling export --book ... --work ... --review ...`.

## Test

```bash
.venv/Scripts/python -m pytest -q
```

## Chấm điểm văn bản đã sửa

Khi tiết có `edits`/`splits`, Engine gọi `auto_aligner.cpu.cpu_potentials(work, sec, overrides, atoms, stale_mt)`
(scorer không embedding; bead chạm câu Hán cũ MT dùng `nomt`) để tính lại thế năng cho cả tiết; kết quả được cache theo
trạng thái overlay (~4 giây lần đầu). Điểm hiển thị ở dòng "local". Nếu không import được `auto_aligner.cpu` thì dùng
`local.py` (dự phòng). Dòng triage có `semi_split` hiển thị gợi ý tách theo `；` khi trỏ vào dòng đó; dấu ‖ trong ô Việt
đánh dấu ranh giới câu (`sent`).

## Chạy trên bản align khác (v2) và chuyển review

- Mỗi bản align có thư mục review riêng, ví dụ `--work ../auto-aligner/work/hoan-chau-ky-v2 --review review/hoan-chau-ky-v2 --port 8766`.
- Tham số `null_pot`, `cut_relief`, `merge_pen`, `max_vi`, `max_zh`, `max_d` được đọc từ `<work>/scorer.json` (mặc định cũ nếu thiếu; chỉ truyền cho hàm nhận chúng).
- `human-labelling migrate --old-work A --old-review A_review/1.1.json --new-work B --out B_review/1.1.json [--force] [--report r.md]`:
  mang locks/edits/splits/loại lỗi/rác/tóm lược/reviewed theo chữ của unit; chỉ mang lock khi mọi unit map rõ ràng; không ghi đè file đích nếu chưa có `--force`; in báo cáo phần không mang được.
- Phím `x`: gắn/bỏ nhãn «Việt tóm lược» cho hàng (hoặc dải chọn bằng Shift+↑↓); được giữ trong `gold.jsonl`, TSV/XLSX và REPORT.

## Chạy cho team trên v2b

```powershell
human-labelling/.venv/Scripts/human-labelling.exe serve --book hoan-chau-ky --work auto-aligner/work/hoan-chau-ky-v2b --review human-labelling/review/hoan-chau-ky-v2b --port 8767
```

Review được ghi vào `human-labelling/review/hoan-chau-ky-v2b/<tiết>.json` khi bấm Lưu (`Ctrl`+`S`).

File cần có ngoài git (đều bị `.gitignore`):

| File | Cần cho | Thiếu thì |
|---|---|---|
| `auto-aligner/work/hoan-chau-ky-v2b/04_signals.npz` | gióng lại sau khi khoá/sửa (fit scorer nền) | vẫn xem, duyệt, sửa chữ; không gióng lại được |
| `auto-aligner/work/hoan-chau-ky-v2b/emb.npz` | chỉ để tạo lại signals | UI không dùng, chạy bình thường |
| `ocr-vi/out/hoan-chau-ky/lines.jsonl`, `ocr-zh/out/hoan-chau-ky/lines.jsonl` | toạ độ ảnh dòng | không có ảnh |
| `ocr-vi/docs/pdf/Hoan Ch*_vi.pdf`, `ocr-zh/docs/pdf/Hoan Ch*_han.pdf` | ảnh dòng (cắt từ PDF, cache ở `human-labelling/.cache/`) | không có ảnh: thanh trạng thái ghi "ảnh không có", `i` báo nhẹ, giao diện vẫn chạy |

Đường dẫn khác thì dùng `--vi-pdf --zh-pdf --vi-lines --zh-lines`. Đã kiểm UI khởi động và đọc/duyệt được khi thiếu `emb.npz` và thiếu hẳn PDF/lines.

## Kiến Văn Lục

Mỗi truyện là một tiết (`1.1`–`2.22`). Khi `auto-aligner/work/kien-van-luc` đã có `05_align.jsonl` (xem `auto-aligner/README.md`, mục Kiến Văn Lục):

```powershell
human-labelling/.venv/Scripts/human-labelling.exe serve --book kien-van-luc --work auto-aligner/work/kien-van-luc --review human-labelling/review/kien-van-luc --port 8768
```

`review/kien-van-luc/` chứa review của người soát. Sách này không chạy triage LLM (không có `06_triage.jsonl`). Muốn gióng lại sau khi sửa cần `04_signals.npz` (tạo bằng `auto-aligner signals-local`); không có thì dùng `--no-fit`.

## Thơ (`tbung`)

Tự nhận chế độ thơ khi work dir có `06_poem_rows.jsonl` (`poems.py`, `poems.html`; UI văn xuôi không đổi). Chạy từ thư mục repo:

```
human-labelling/.venv/Scripts/human-labelling serve --book tbung --work auto-aligner/work/tbung --review human-labelling/review/tbung
```

**Gợi ý âm** (cho người không đọc được chữ Hán): âm Hán-Việt hiện dưới mỗi chữ; âm đỏ / gạch đỏ = phiên âm không khớp chữ. Trong bản dịch, nền xanh = từ đọc được từ chữ Hán cùng hàng, nền cam = chỉ có ở hàng kề (xem lại có lệch hàng không). Hàng không có màu nào thì gợi ý không nói được gì, không có nghĩa là đúng hay sai.

Khung trên là bảng; khung dưới là toàn bộ ảnh cắt từ PDF của bài (Hán trái, Việt phải). Mỗi khung có nút thu nhỏ. Ảnh là các vùng đã đưa vào OCR, nên phần bị sót khi cắt vùng không hiện ở đây. Ô "Ẩn bài không có cờ" lọc danh sách. **Xem trong sách** (hai nút trên khung ảnh: Hán phím `H`, Việt phím `V`): popup hiện nguyên trang sách gốc và tô dòng đang chọn, hoặc dòng bên kia ở cùng hàng (chưa chọn thì vùng đầu bài); `←` `→` lật trang, `Esc` đóng. Dòng Việt tô đúng dòng, chữ Hán tô cả khối. File sách nằm ngoài repo: mặc định theo `SOURCE_BOOKS` trong `cli.py`, đổi bằng `--book-pdf`; không có file thì nút bị ẩn.

Lưới: hàng đầu là mục đề (đề, số thứ tự, lời chú); nếu bài có bài dẫn văn xuôi thì tiếp theo là các hàng `dẫn 1, 2, …` (mỗi hàng một câu Hán, nền xanh nhạt, `dan` trong gold); sau đó mỗi hàng một dòng thơ Hán, cột Hán / phiên âm / dịch nghĩa / dịch thơ; cuối bài là `Khác` (không vào corpus). Danh sách bài xếp bài nhiều cờ lên trước. Vàng = máy đã đổi cột, xanh = đã sửa chữ; chọn dòng để xem ảnh cắt.

| Phím | Việc |
|---|---|
| ↑↓←→ | chọn dòng |
| Alt+↑ / Alt+↓ | dòng này và các dòng trên / dưới nó trong ô lên / xuống một hàng |
| 1 / 2 / 3 / 0 | chuyển sang phiên âm / dịch nghĩa / dịch thơ / khác (dòng lấy từ `Khác`: bấm vào hàng đích trước khi bấm số) |
| E | sửa chữ (Enter lưu; Ctrl+Enter tách tại con trỏ: phần sau xuống một hàng mới chèn bên dưới, mọi cột lùi 1 hàng) |
| N | chèn hàng trống dưới hàng đang chọn, mọi cột lùi 1 hàng |
| J | nối với dòng sau trong ô |
| M | đánh dấu hàng MISSING / OTHER kèm ghi chú |
| F, Ctrl+S, Ctrl+Z, O / P (hoặc PgUp/PgDn) | đã duyệt, lưu, hoàn tác, bài trước / sau |
| A | bật/tắt gợi ý âm Hán-Việt |

Tách khối dịch để cả ở hàng thơ 1: chọn dòng thứ hai, Alt+↓; chọn dòng kế, Alt+↓; cứ thế. Chỉ ghi file khi lưu; sửa bài đã duyệt thì phải đánh dấu duyệt lại. `gold.jsonl` chỉ gồm bài đã duyệt.

## Sách lấy câu Việt làm chuẩn (`thien-uyen-tap-anh`)

Cột xếp Việt | MT | Hán; một hàng là một câu Việt với 1–8 vế Hán. Ảnh dòng lấy từ `ttvh2-ocr/<book>/{han,vi}/`. Điểm của hàng vừa sửa được chấm trong cửa sổ ±20 đơn vị mỗi phía quanh hàng đó. Lệnh chạy: xem `auto-aligner/README.md`.

## Cột cờ và xem trang PDF

- Toàn văn có cột **Cờ** ở đầu: số hàng, kiểu, trạng thái, posterior và các cờ. Chỉ hàng **nguy hiểm** bị tô đỏ (chưa khoá và: posterior < 0.5, hoặc chạm trần 8 vế Hán, hoặc có Hán mà không có Việt); ngưỡng là `LOW_P` / `dangerOf` trong `review.html`.
- Nút **Xem trang PDF** (phím `o`): cả trang của hàng đang chọn, hai phía, các dòng của hàng được tô vàng (tô cả dòng, không tới từng chữ); `←` `→` hoặc ô số trang để lật, "về hàng" để quay lại.

## Chia cho teammate review (gói zip, không cần git)

```powershell
human-labelling\.venv\Scripts\python.exe -X utf8 human-labelling\package\make_packages.py
```

- Ra 3 zip trong `dist/<book>-review/`, chia tiết liên tiếp cho số hàng gần bằng nhau (hoặc theo tỉ lệ: `--ratio 30:40:30`). Mỗi zip tự đủ: Python, mã, dữ liệu, PDF trang, `CHAY.bat`, `HUONG_DAN.txt` (mẫu ở `package/HUONG_DAN.txt`).
- Teammate bấm **Xuất file kết quả** và gửi lại `KET_QUA_phanN.json`.
- Gộp lại (từ chối nếu `02_units` đã đổi hoặc file tiết đã có; `--force` để ghi đè), rồi chạy `auto-aligner export`:

```powershell
human-labelling\.venv\Scripts\python.exe -m human_labelling.cli import-results KET_QUA_phan1.json KET_QUA_phan2.json KET_QUA_phan3.json --work auto-aligner\work\thien-uyen-tap-anh --review human-labelling\review\thien-uyen-tap-anh
```

- **Không chạy lại `prep`/align sau khi đã phát gói**: id đơn vị đổi thì kết quả không nhập được.

## Thượng sĩ ngữ lục

Chạy từ thư mục repo. Thơ (UI thơ; ảnh cắt vùng cần `vi.pdf` / `han.pdf` trong `ocr-vi/work/tsnl-tho-vi/` và `ocr-zh/work/tsnl-tho-zh/`, chép từ `kaggle_upload_tsnl_tho/`):

```powershell
human-labelling\.venv\Scripts\human-labelling.exe serve --book tsnl-tho --work auto-aligner\work\tsnl-tho --review human-labelling\review\tsnl-tho --port 8771
```

Văn xuôi (sau khi `align`):

```powershell
human-labelling\.venv\Scripts\human-labelling.exe serve --book tsnl-van --work auto-aligner\work\tsnl-van --review human-labelling\review\tsnl-van --port 8772 --vi-lines ocr-vi\out\tsnl-van-vi\lines.jsonl --zh-lines ocr-zh\out\tsnl-zh\lines.jsonl --vi-pdf ocr-vi\kaggle_upload_tsnl\vi.pdf --zh-pdf ocr-zh\kaggle_upload_tsnl\han.pdf
```

Gói review cho teammate (một zip, cả thơ lẫn văn xuôi, ra `tsnl-ket-qua.zip` ở gốc repo, không đưa lên git): `human-labelling\.venv\Scripts\python.exe -X utf8 human-labelling\package\make_tsnl_package.py`. Teammate gửi lại `ketqua_tsnl_*.zip`; giải nén vào `human-labelling\review\` rồi chạy `export` cho từng book. Không chạy lại `prep`/align sau khi đã phát gói.

