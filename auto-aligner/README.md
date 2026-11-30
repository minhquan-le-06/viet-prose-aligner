# auto-aligner

Gióng hàng Hán–Việt từ hai file `lines.jsonl` đã OCR và review. Dữ liệu đầu vào: [CONTEXT.md](CONTEXT.md).

Pipeline (mỗi bước đọc file của bước trước, ghi vào `work/<sách>/`):

```
prep (clean → structure → segment) → signals (Kaggle) → scorer → align → triage → review → export
```

Tất cả các bước đã chạy cho các sách của bản nộp; `review` là module [`../human-labelling`](../human-labelling/README.md).
Sách thơ (`tbung`, `tsnl-tho`) chỉ dùng prep → align → review → export, chạy CPU.

| Mã nộp | Book | Mục bên dưới |
|---|---|---|
| VPR_01 | `kien-van-luc` | Kiến Văn Lục |
| VPR_02 | `hoan-chau-ky` (`work/hoan-chau-ky-v2b`) | prep → triage |
| VPR_03 | `tbung` | Thơ |
| VPR_04 | `khoa-hu-luc`, `tsnl-tho`, `tsnl-van`, `thien-uyen-tap-anh`, `tam-to-thuc-luc` | các mục cùng tên, và `scripts/` |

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
| `work/<sách>/02_units.jsonl` | Đơn vị để gióng (Hán = câu, Việt = vế): `id`, `side`, `sec` (hồi.tiết), `para`, `kind` (`prose`/`verse`), `text`, `src` (`[page, idx, start, end]`, vị trí trong `text` của `01_lines`); Hán thêm `semi` (vị trí ngay sau mỗi `；` bên trong câu), Việt thêm `sent` (số thứ tự câu Việt trong tiết) |
| `work/<sách>/mt_vi.jsonl` | MT được chuyển sang câu Hán mới (remap-mt, không chạy lại Hy-MT2): `id`, `mt_vi`, `parts` (MT của từng vế `；` cũ), `zh` (câu Hán mà MT được dịch từ đó) |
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
- **Cắt đơn vị** (hàng do câu Hán dẫn, theo Guideline: `1–n` = một đơn vị Hán ↔ nhiều câu Việt):
  - **Hán = câu**, cắt theo `。！？` (kèm dấu đóng ngoặc). `；` không cắt nữa; vị trí của nó lưu ở `semi` làm gợi ý cho bước tách thêm.
  - **Việt = vế.** Trước hết cắt câu theo `.?!;…` khi câu sau mở bằng chữ hoa (như cũ), rồi cắt mỗi câu tại `, ; : . ? ! …`. Chặn:
    - không cắt trong ngoặc `(…)` / `[…]`, giữa chữ số (`1,5`, `1.000`), sau chữ viết tắt;
    - lời thoại trong `“…”` vẫn cắt, vì bên Hán cũng tách lời thoại thành câu;
    - vế dưới 2 âm tiết được gộp vào vế bên cạnh.
  - Không cắt qua đoạn hoặc qua khối thơ.
  - Prep kiểm tra: 16/16 tiết; câu Hán không còn `。！？` bên trong; mọi vế Việt khớp lại `src`; ghép các vế của mỗi câu = câu Việt cũ.
- **remap-mt** (trong prep): một câu Hán mới là một dãy đơn vị cũ (cắt ở `；`) liền nhau, nên MT của nó là các MT cũ ghép theo thứ tự. Khớp cũ → mới qua `src`. Chạy lại prep là an toàn (mới → mới là ánh xạ đồng nhất).

## signals (Kaggle, GPU T4×2)

`kaggle/signals.py` là nguồn của notebook. Build notebook bằng `python kaggle/build_nb.py`.

Notebook làm hai việc:
- **MT:** `tencent/Hy-MT2-7B` dịch từng đơn vị Hán sang Việt, kèm 2 đơn vị trước làm ngữ cảnh → `mt_vi.jsonl`.
  Mặc định `EMB_ONLY = True` (đầu `kaggle/signals.py`): bỏ bước này, đọc `mt_vi.jsonl` có sẵn trong dataset.
- **Embedding:** BGE-M3 cho span 1–3 câu Hán (và MT) và 1–8 vế Việt liền nhau → `emb.npz` (`zh`/`mt` `[n, 3, 1024]`, `vi` `[m, 8, 1024]`).

```bash
cp work/hoan-chau-ky/02_units.jsonl work/hoan-chau-ky/mt_vi.jsonl kaggle_upload/
kaggle datasets version -p kaggle_upload -m "units"   # lần đầu: kaggle datasets create -p kaggle_upload
python kaggle/build_nb.py signals && kaggle kernels push -p kaggle --accelerator NvidiaTeslaT4
kaggle kernels output lmcu000/aa-signals -p work/hoan-chau-ky
```

Chỉ embedding: khoảng 4 phút; có MT: khoảng 22 phút.
- `mt_vi.jsonl` được commit.
- `emb.npz` (50 MB) bị gitignore; tải lại bằng lệnh cuối ở trên.

## signals-local + align

```bash
auto-aligner signals-local --work work/hoan-chau-ky   # -> 04_signals.npz (gitignore, ~1.8M bead, ~1 phút)
auto-aligner align --work work/hoan-chau-ky           # -> 05_align.jsonl, align_report.md (~2 phút có ablation)
```

**Bảng âm Hán-Việt:** `data/hanviet/hanviet.tsv`, build bằng `python -I data/hanviet/fetch_unihan.py`.
Nguồn chính là bảng của ph0ngp (MIT); chữ còn thiếu lấy từ Unihan `kVietnamese`, rồi từ biến thể chữ trong Unihan.

**Đặc trưng của mỗi bead:**
- độ dài kiểu Gale–Church, tỉ lệ ước lượng riêng từng tiết;
- cos BGE-M3 Hán–Việt và MT–Việt, mỗi loại kèm bản margin (trừ trung bình hàng/cột);
- chrF dạng tập n-gram ký tự 2–4 giữa MT và câu Việt;
- độ trùng âm Hán-Việt có trọng số IDF;
- thực thể khớp/lệch: chuỗi Việt viết hoa ↔ chuỗi chữ Hán, và số;
- `cut_mid`: số đầu mút của span Việt nằm giữa một câu Việt (0–2); `a_gt1`: số câu Hán gộp thêm (a − 1);
- one-hot kiểu bead.

Nhóm đặc trưng (`signals.GROUPS`): `len`, `emb` (BGE Hán–Việt), `mtemb` (BGE MT–Việt), `chrf`, `hv`, `shape`.

**Scorer:** hồi quy logistic tự giám sát, 2 vòng.
- Dương: bead trên đường MAP mà mọi tín hiệu đồng ý, hoặc có neo thực thể.
- Âm: bead dịch ±1/±2 vế; thừa/thiếu một vế ở đầu hoặc cuối; ±1 câu Hán; và cùng các lỗi đó ở mức câu Việt (để `cut_mid` không thành dấu hiệu "âm").
- **Prior Hán-first** cố định cộng vào logit: −`merge_pen` (3.0) mỗi câu Hán gộp thêm, +`cut_relief` (1.5) mỗi đầu mút cắt giữa câu. Self-supervision không học được hai chi phí này: dương lấy từ chính đường MAP vốn hiếm khi cắt giữa câu, nên trọng số học được của `cut_mid` quá nặng và HMM gộp câu Hán thay vì cắt. Chỉnh bằng `align --merge-pen / --cut-relief`.
- `align` lưu ba scorer vào `work/<sách>/scorer.json`: `full`, `noemb` (len + chrF + Hán-Việt + shape) và `nomt` (len + Hán-Việt + shape), kèm `null_pot`, `ratio` và `width_vi` từng tiết.

**Gióng:** HMM trên bead a câu Hán × b vế Việt, a ∈ 1..3, b ∈ 1..8, cộng `0-1`, `1-0` (`align.BEADS`).
- Dải quanh đường chéo: `signals-local --width 12` câu, đổi sang số vế theo tỉ lệ vế/câu của từng tiết; bỏ bead có |d| Gale–Church > `--max-d 4`.
- Chạy forward–backward để có posterior từng bead, rồi lấy đường Viterbi.
- `align.run(..., links=[(p, q)])` nhận ràng buộc cứng: đường gióng phải đi qua điểm lưới (p, q). Bước review dùng chỗ này.

**Tách thêm ở `；`** (`refine.py`): hàng 1 câu Hán có `；` bên trong và ≥ 2 vế Việt được thử tách thành các phần Hán × dãy vế, chấm bằng scorer `noemb` (MT của từng phần lấy từ `parts`) trên HMM cục bộ của riêng hàng đó. Nhận khi đường MAP có ≥ 2 bead, không bead null và mọi bead con có posterior ≥ 0.9. Kết quả là đề xuất `semi_split` trên hàng (id và ranh giới hàng không đổi).

Mỗi dòng `05_align.jsonl` gồm `sec`, `type`, `zh`, `vi` (id đơn vị), `posterior`, `logit`, `features`, và `semi_split` nếu có.
`align_report.md` so sánh kiểu bead với lần gióng câu × câu trước (`baseline_types.json`) và liệt kê 20 hàng cắt giữa câu Việt.
Posterior **chưa hiệu chỉnh**; cần gold.

### Scorer CPU cho văn bản đã sửa (review UI)

```python
from auto_aligner.cpu import cpu_potentials
r = cpu_potentials(work, sec, overrides=None, atoms=None, stale_mt=None, only=None, max_d=4.0)
# r = {"n", "m", "zids", "vids", "pot": {(i, j, a, b): float}, "model": {(i, j, a, b): "noemb" | "nomt" | "null"}}
res = align.run(r["n"], r["m"], r["pot"], links=...)
```

- `work`: `work/<sách>` (cần `02_units.jsonl`, `mt_vi.jsonl`, `scorer.json`); `sec`: ví dụ `"1.1"`.
- `overrides`: `{atom_id: text_mới}`, văn bản đã sửa của các đơn vị có sẵn.
- `atoms`: tuỳ chọn `{"zh": [unit, ...], "vi": [unit, ...]}`, danh sách đơn vị đầy đủ của tiết theo thứ tự, thay cho `02_units` (dùng khi đã tách đơn vị, ví dụ `vi1.1-0007a`/`b`). Mỗi unit cần `id`, `text`; vế Việt nên có `sent`.
- `stale_mt`: id câu Hán có MT không còn đúng; mặc định = câu Hán bị sửa hoặc chưa có MT.
- `only`: tuỳ chọn, chỉ trả bead chạm một trong các id này.
- Bead chạm câu Hán có MT cũ dùng scorer `nomt`; bead khác dùng `noemb`; bead null nhận `null_pot` đã lưu. Không dùng embedding, không chạy MT. Một tiết mất khoảng 4 giây (tính đặc trưng cả tiết, vì đặc trưng margin cần cả hàng/cột). Trên tiết 1.1, đường MAP của `noemb` trùng 74% bead với mô hình `full`.
- Chỉ số i/j đếm đơn vị của tiết theo thứ tự đã cho, giống `05_align` và `align.run`.

### mt-refresh (MT cho câu Hán đã sửa)

```bash
auto-aligner mt-refresh --work work/hoan-chau-ky --review ../human-labelling/review/hoan-chau-ky          # liệt kê
auto-aligner mt-refresh --work work/hoan-chau-ky --review ../human-labelling/review/hoan-chau-ky --push   # gửi Kaggle
auto-aligner mt-refresh --work work/hoan-chau-ky --pull                                                  # gộp kết quả
```

Câu Hán **cũ MT** khi văn bản hiện tại (02_units, phủ `edits` của file review) khác `zh` trong `mt_vi.jsonl`, hoặc chưa có MT. Lệnh ghi `mt_requests.jsonl` và `mt_stale.json`; `--push` đưa lô lên dataset `lmcu000/aa-mt-requests` và chạy kernel `lmcu000/aa-mt` (`kaggle/mt.py` → `kaggle/mt/`, Hy-MT2-7B, cùng prompt với signals); `--pull` tải `mt_refresh.jsonl` và thay các dòng tương ứng trong `mt_vi.jsonl`. Luôn truyền `--review` khi liệt kê, vì sau khi pull, `zh` của dòng MT là văn bản đã sửa.

## triage (Kaggle LLM, GPU T4×2)

```bash
auto-aligner triage-requests --work work/hoan-chau-ky --tau 0.9   # -> llm_requests.jsonl
cp work/hoan-chau-ky/llm_requests.jsonl kaggle_upload_llm/
kaggle datasets version -p kaggle_upload_llm -m "requests"         # lần đầu: kaggle datasets create
python kaggle/build_nb.py llm && kaggle kernels push -p kaggle/llm --accelerator NvidiaTeslaT4
kaggle kernels output lmcu000/aa-llm -p work/hoan-chau-ky        # -> llm_raw.jsonl (~16 phút)
auto-aligner triage --work work/hoan-chau-ky --tau 0.9            # -> 06_triage.jsonl, triage_report.md
```

**LLM:** `kaggle/llm.py` chạy vLLM + `Qwen/Qwen3-14B-AWQ` (TP=2, fp16, tắt thinking) trong venv riêng.
Nếu vLLM lỗi thì dùng transformers + `Qwen/Qwen3-8B`. Engine thực sự dùng được ghi trong `llm_raw.jsonl`.

Hai loại yêu cầu:
- **Judge** mỗi bead trên đường MAP: nhãn `ok` / `OMISSION` / `ADDITION` / `MISSING` kèm lý do ngắn.
  Bead 0-1 / 1-0 không hỏi LLM: gán thẳng `ADDITION` / `OMISSION`.
- **Gióng lại vùng bất định.** Vùng là dải bead liên tiếp có posterior < τ hoặc là bead null, nới thêm 1 bead mỗi bên.
  LLM nhận các câu Hán H1..Hn (kèm MT) và đoạn Việt với các vế đánh số `[1] … [m]`, trả về với mỗi câu Hán số của vế Việt cuối cùng thuộc câu đó, cùng một nhãn: `{"ends": [...], "labels": [...]}` (`triage.parse_ends`).
  - Câu Hán k nhận các vế (ends[k−1], ends[k]]. Dải rỗng: nhãn `ok` → gộp vào hàng trước; nhãn khác → bead 1-0. Vế sau số cuối → bead 0-1 `ADDITION`.
  - Câu trả lời sai luật được sửa: bỏ giá trị không phải số, kẹp vào 0..m, cắt/bù cho đủ n số, số giảm thì nâng bằng số trước.
  - Câu trả lời dạng cũ `{"groups": [...]}` vẫn đọc được (`parse_groups`, có sửa: bỏ chỉ số dùng lại/ngoài khoảng, bỏ nhóm không liền/bắt chéo, câu sót thành bead một vế).
  - Nhóm đúng một kiểu bead thì thành đúng bead đó. Nhóm khác (1-4, 3-2, …) được tách theo đường tốt nhất của scorer.
  - `p_llm` (trong `features`) = posterior của bead khi thả hai ranh giới của nhóm nó, giữ các nhóm bên cạnh.

**Luật trạng thái** (`triage.status`):
- bead null → `human`;
- bead trong vùng, nhãn nhóm `ok`, judge `ok`, và (trùng MAP hoặc `p_llm` ≥ τ) → `llm`;
- posterior ≥ τ và judge `ok` → `auto`;
- còn lại → `human`.

`06_triage.jsonl` = mọi trường của `05_align.jsonl` cộng `status` (`auto`/`llm`/`human`), `region` (số vùng hoặc `null`) và `judge` `{label, reason}`.

## Kiến Văn Lục (`kien-van-luc`)

Khác Hoan Châu Ký: không có hồi/tiết; **mỗi truyện là một tiết** `quyển.số` (1.1–1.13, 2.1–2.22 = 35 tiết). Cấu hình trong `books.py`: `vi_pages` 22–108, `zh_pages` 24–81, `vi_starts` / `zh_starts` = `(trang, idx)` dòng mở đầu từng truyện (viết tay từ OCR; Hán 2.3 mất dòng tiêu đề nên lấy dòng thân bài đầu). Lời tựa (Việt 6–21, Hán 17–23) chưa gióng. Prep ở chế độ này còn bỏ tiêu đề chạy (`(見聞録)`, `卷之X`, `KIẾN-VĂN-LỤC`, `TÊN TRUYỆN <số trang>`) và dòng Việt chỉ toàn chữ Hán; không có bước tách câu đối/phiên âm.

```bash
(cd ../ocr-vi && .venv/Scripts/ocr-vi export --workdir work/kien-van-luc --out out/kien-van-luc)
(cd ../ocr-zh && .venv/Scripts/python -X utf8 -m ocr_zh.cli export --workdir work/kien-van-luc --out out/kien-van-luc --reviews review/kien-van-luc)
auto-aligner prep --book kien-van-luc --vi ../ocr-vi/out/kien-van-luc/lines.jsonl --zh ../ocr-zh/out/kien-van-luc/lines.jsonl     --work work/kien-van-luc --out out/kien-van-luc        # 823 câu Hán, 2.876 vế Việt, 35/35 tiết
# GPU (đã chạy trên Kaggle): chưa có mt_vi.jsonl nên notebook chạy cả MT + embedding (~22+ phút, T4x2)
kaggle datasets create -p kaggle_upload_kvl && kaggle kernels push -p kaggle/signals_kvl --accelerator NvidiaTeslaT4
kaggle kernels output lmcu000/aa-signals-kvl -p work/kien-van-luc     # -> mt_vi.jsonl, emb.npz
auto-aligner signals-local --work work/kien-van-luc && auto-aligner align --work work/kien-van-luc
# rồi triage như Hoan Châu Ký (tuỳ chọn); mở UI: human-labelling serve --book kien-van-luc --work ../auto-aligner/work/kien-van-luc --review review/kien-van-luc
```

Lưu ý: Việt/Hán ký tự lệch nhiều ở vài truyện (2.9 = 2,2; 2.14 = 8,7; 2.7, 2.10 > 6.9) vì bản Việt có phần giải nghĩa/diễn dịch/lời bàn không có ở Hán; aligner sẽ ra nhiều hàng `0-1`.

## Thơ (`tbung`, Thơ văn Trạng Bùng)

`mode: "poems"` trong `books.py`, mã ở `poetry.py`. Bài = `item_id` (4 bài bị tách hai mã được gộp bằng `merge`), hàng của bảng = một dòng thơ Hán, bốn cột Hán / phiên âm / dịch nghĩa / dịch thơ. Chấm bằng âm Hán-Việt, không MT/embedding/GPU.

- **Không bỏ dòng Việt nào.** Mỗi dòng có `lane` (`pa`, `dn`, `dt`, `khac` = nhãn phần/tên người dịch/dòng lạc), sửa tự động khi bảng âm cho phép (`lane_auto` ghi lại).
- **Mục đề** (đề, số thứ tự, lời chú đứng trước câu thơ đầu) gộp thành một hàng đầu bài (`head`), tính như một câu; export có cột `loại` = `đề` / `dẫn` / `thơ`. Hàng đề không tham gia chấm điểm.
- Phiên âm gióng theo âm.
- **Dịch nghĩa / dịch thơ** gióng theo câu Hán (câu Hán làm chuẩn, mỗi dòng thơ ↔ một cụm Việt):
  - Dòng OCR xuống hàng theo khổ trang chứ không theo câu, nên văn bản được cắt lại thành cụm. Chỗ cắt là sau dấu câu khi chữ kế tiếp viết hoa, đầu dòng viết hoa, và chỗ bắt đầu chú thích chân trang.
  - Một DP đơn điệu cho mỗi câu Hán 1–4 cụm (hoặc hai câu Hán chung một cụm). Điểm dựa trên tỉ lệ độ dài của cả sách, âm Hán-Việt trùng và dấu câu.
  - Cụm thừa ở hai đầu (lời bàn, bài khác dán sau) và chú thích chân trang đi vào `other`.
  - Cờ: `dn_thap` / `dt_thap` (độ tin thấp), `dn_thua` / `dt_thua` (có cụm bị bỏ ra), `dn_gop` / `dt_gop` (hai câu Hán chung một cụm). Bài không có câu Hán thì cả khối nằm ở hàng đầu (`dn_khoi`).
- **Bài dẫn** (văn xuôi trước khối thơ, như T017):
  - Nhận ra khi phần Hán dài hơn dòng thơ được phiên âm đọc trúng. Mỗi câu Hán thành một hàng `dan` (loại `dẫn` khi export).
  - Với bài từ (詞, câu dài ngắn khác nhau, như T058), bài dẫn là ≥ 2 hàng Hán (≥ 30 chữ) ở cuối phần đề được phiên âm kết bằng ":" đọc trúng.
  - Hai câu Hán được dịch gộp thành một thì nằm chung một hàng dẫn.
  - Câu Hán cắt theo dấu chấm của phiên âm, chiếu sang chữ Hán bằng LCS.
  - Dịch nghĩa gióng bằng scorer văn xuôi CPU `work/kien-van-luc/scorer.json`; thiếu file thì cả khối nằm ở hàng dẫn đầu. Cờ `dan_thap`.
- `align` ghi `05_align.jsonl`, `06_poem_rows.jsonl` (đầu vào của review), `poem_table.md/.tsv`, `align_report.md` (cờ từng bài).
- `export` đọc thêm `--review` (bài đã lưu trên UI) và ghi `tbung_parallel.tsv/.xlsx` theo định dạng nộp: 4 cột Hán / Phiên âm / Dịch nghĩa / Dịch thơ, TSV không tiêu đề; bỏ hàng đề và hàng thiếu Hán hoặc thiếu mọi cột Việt; chữ Hán viết liền; năm trong ngoặc người dịch chú thêm bị bỏ.

```
auto-aligner prep --book tbung --vi ../ocr-vi/out/tbung-vi/lines.jsonl --zh ../ocr-zh/out/tbung-zh/lines.jsonl --work work/tbung --out out/tbung
auto-aligner align --work work/tbung
auto-aligner export --book tbung --work work/tbung --review ../human-labelling/review/tbung --out out/tbung
```

Review: xem `human-labelling/README.md`, mục "Thơ". Chạy lại `prep` sau khi đã review làm đổi mã dòng; bài đã lưu khi đó bị từ chối mở. Triage chưa hỗ trợ. Chữ thiếu trong OCR (cả khối hay vài câu) không bù được ở đây: phải cắt vùng và OCR lại.

## Thiền uyển tập anh (`thien-uyen-tap-anh`): câu Việt làm chuẩn

Bản khắc Hán gần như không có dấu câu nên chiều gióng đảo so với HCK: **một hàng = một câu Việt + 1–8 vế Hán**.

- Hán: model `raynardj/classical-chinese-punctuation-guwen-biaodian` (CPU) chèn dấu, cắt vế ở `，。！？；：`. Chỉ chèn dấu, không đổi chữ.
- Việt: câu (`. ? ! …`); lời dẫn "Sư đáp: –" là đơn vị riêng; kệ cắt theo dòng thụt; đề mục là một đơn vị.
- Kệ in hai lần (phiên âm, "Dịch:", bản dịch): chỉ **bản dịch** đem gióng với Hán. Dòng phiên âm được nhận bằng bảng âm Hán-Việt (`01_phien_am.jsonl`), gắn vào vế Hán tương ứng (`pa`), hiện dưới chữ Hán trong UI và xuất thêm `<book>_phien_am.tsv`. Phiên âm không có "Dịch:" đi kèm thì giữ nguyên là văn Việt.
- Section: Bài tựa `0.1`, mỗi truyện một `1.k`. Đề mục không khớp được liệt kê trong `prep_report.md`; sửa tay bằng `work/<book>/sections_override.json` (`{"<tên Việt>": [trang, idx] | null}`).
- Dải tìm kiếm quanh đường chéo là ±96 đơn vị (HCK: 12): đường đúng có thể lệch xa đường chéo; với 12, tiết 1.8 gióng lệch mà posterior vẫn cao.
- Bộ gióng tự nhận chế độ này (unit Hán có `zsent`). Hàng null được nối lại không xét vị trí (`pass2.py`, ghi dạng `swap`). `triage` chạy không cần LLM.

```powershell
$B="thien-uyen-tap-anh"; $PY=".venv\Scripts\python.exe"
& $PY -X utf8 -m auto_aligner.cli punct --book $B --zh ..\ocr-zh\out\$B\lines.jsonl --work work\$B
& $PY -X utf8 -m auto_aligner.cli prep --book $B --vi ..\ocr-vi\out\$B\lines.jsonl --zh ..\ocr-zh\out\$B\lines.jsonl --work work\$B --out out\$B
Copy-Item work\$B\02_units.jsonl kaggle_upload_tuta\
& $PY -X utf8 kaggle\build_tuta.py
kaggle datasets create -p kaggle_upload_tuta        # lần sau: datasets version -p ... -m "..."
kaggle kernels push -p kaggle/signals_tuta --accelerator NvidiaTeslaT4
kaggle kernels status lmcu000/aa-signals-tuta
kaggle kernels output lmcu000/aa-signals-tuta -p work\$B   # mt_vi.jsonl, emb.npz
& $PY -X utf8 -m auto_aligner.cli signals-local --work work\$B
& $PY -X utf8 -m auto_aligner.cli align --work work\$B
& $PY -X utf8 -m auto_aligner.cli triage --work work\$B
# UI (từ gốc repo): cổng 8768
human-labelling\.venv\Scripts\human-labelling.exe serve --book $B --work auto-aligner\work\$B --review human-labelling\review\$B --port 8768
# xuất (--vi-first: cột Việt | Hán)
& $PY -X utf8 -m auto_aligner.cli export --work work\$B --review ..\human-labelling\review\$B --out out\$B --vi-first
```

Giới hạn đã biết (ghi ở lần chạy `prep` đầu, 2026-11-26, trước khi người duyệt sửa):

- 4932 vế Hán, 3185 đơn vị Việt (đã tách 552 dòng phiên âm), 63 section; 6/68 đề mục truyện chưa khớp (gộp vào section trước).
- Kết quả gióng lại 2026-11-26 (sau khi tách phiên âm): 3191 hàng, posterior ≥0.9 59%, triage auto 1716 / human 1475 (chưa có gold).
- 6 dấu "Dịch:" không tìm được phiên âm phía trên (xem `prep_report.md`); các dòng đó vẫn nằm trong đơn vị Việt.
- Section 1.2 Cảm Thành: bản scan Hán thiếu phần giữa truyện (78 chữ Hán / 2345 chữ cái Việt), phần Việt đó sẽ thành hàng 0-1.
- Section 1.37 Pháp Hiền có tỷ lệ Việt/Hán thấp (2.5): nên soát mốc.

## Khóa hư lục (`khoa-hu-luc`): khuôn Tam tổ thực lục

Khác Tam tổ thực lục ở chỗ:
- 56 section theo từng bài / từng bước khóa lễ (`1.1`–`1.19` quyển thượng, `2.1`–`2.37` quyển hạ). Mốc đề mục hai bên nằm trong `_KHL` ở `books.py`.
- Hán gióng với **dịch nghĩa**. Phiên âm và dịch thơ không vào đơn vị gióng, giữ trong `work/khoa-hu-luc/01_lines.jsonl` (`role` = `phien_am` / `dich_tho`). Đây là suy luận từ guideline (guideline không có quy tắc cho văn xen thơ); bản nộp làm theo cách này và ghi rõ trong báo cáo VPR_04.
- Bỏ khỏi gióng: chữ ký dịch giả, nhãn "Phiên âm/Dịch nghĩa", phụ đề Hán-Việt trong ngoặc, chú thích; phía Hán bỏ 禪宗指南序 và 無心金剛三昧經序 (tr. 44–57, bản Việt không dịch).
- Cột kệ Hán bị OCR gán `header` được đưa lại vào thân bài (`zh_verse`, đọc từng cột từ trên xuống, thêm `。` cuối câu kệ). Các cột này chưa qua review OCR nên còn vài chữ giản thể (晓, 阴, 难); sửa ở UI. Chú nhỏ "再拈香胡跪" bị tách riêng thì không lấy.
- Còn lọt 4 vế Việt (hàng 0-1): câu cuối một bài dịch thơ (trang 10 dòng 8, mục 1.2) và đoạn cuối một chú thích (trang 111 dòng 27–29, mục 2.30). Xóa khi duyệt; sửa trong `books.py` chỉ khi chạy lại Kaggle bước 1.
- Dữ liệu: `ocr-{zh,vi}/out/khoa-hu-luc/lines.jsonl` (đã áp review); ảnh trang `ttvh2-ocr/khoa-hu-luc/{han/han.pdf,vi/vi.pdf}` (vi.pdf = trang 33–153 của PDF Tổng tập).

```powershell
$B="khoa-hu-luc"; $PY=".venv\Scripts\python.exe"     # chạy trong auto-aligner/
& $PY -X utf8 -m auto_aligner.cli prep --book $B --vi ..\ocr-vi\out\$B\lines.jsonl --zh ..\ocr-zh\out\$B\lines.jsonl --work work\$B --out out\$B   # 2699 đơn vị Hán, 2895 vế Việt
Copy-Item work\$B\02_units.jsonl kaggle_upload_khl\
& $PY -X utf8 kaggle\build_khl.py
# GPU 1: MT + embedding
kaggle datasets create -p kaggle_upload_khl           # lần sau: datasets version -p ... -m "..."
kaggle kernels push -p kaggle/signals_khl --accelerator NvidiaTeslaT4
kaggle kernels status lmcu000/aa-signals-khl
kaggle kernels output lmcu000/aa-signals-khl -p work\$B   # mt_vi.jsonl, emb.npz
& $PY -X utf8 -m auto_aligner.cli signals-local --work work\$B --width 48 --max-zh 3
& $PY -X utf8 -m auto_aligner.cli align --work work\$B --merge-pen 1.0 --pass2
# GPU 2: LLM triage
& $PY -X utf8 -m auto_aligner.cli triage-requests --work work\$B --tau 0.9
Copy-Item work\$B\llm_requests.jsonl kaggle_upload_llm_khl\
kaggle datasets create -p kaggle_upload_llm_khl
kaggle kernels push -p kaggle/llm_khl --accelerator NvidiaTeslaT4
kaggle kernels output lmcu000/aa-llm-khl -p work\$B       # llm_raw.jsonl
& $PY -X utf8 -m auto_aligner.cli triage --work work\$B --tau 0.9
# UI (từ gốc repo), cổng 8773
human-labelling\.venv\Scripts\human-labelling.exe serve --book $B --work auto-aligner\work\$B --review human-labelling\review\$B --port 8773
# xuất
& $PY -X utf8 -m auto_aligner.cli export --work work\$B --review ..\human-labelling\review\$B --out out\$B
```

## Tam tổ thực lục (`tam-to-thuc-luc`): như Hoan Châu Ký, Hán làm chuẩn

Khác HCK ở chỗ:
- Ba truyện thay cho hồi/tiết (tiết `1.1`–`1.3`). Nhãn OCR hai bên đã được người review nên prep không đoán nhãn, không sửa chữ; mốc tiêu đề, 4 vùng chú thích bị nhãn `body` và chữ ký dịch giả khai trong `layout` ở `books.py`.
- Đơn vị Hán cắt ở `。` do reviewer chấm (~6 chữ, ngắn như một vế): cho phép 1–3 đơn vị Hán một hàng (`--max-zh 3`, phạt gộp nhẹ `--merge-pen 1.0`).
- Tiết dài (460–740 đơn vị Hán) nên dải quanh đường chéo là ±48 (HCK 12).
- `--pass2`: nối các hàng 1-0 / 0-1 còn lại không xét vị trí (ghi dạng `swap`).
- Dữ liệu: `ocr-{zh,vi}/out/tam-to-thuc-luc/lines.jsonl`; ảnh trang cho UI: `ttvh2-ocr/tam-to-thuc-luc/{han/han.pdf,vi/vi.pdf}` (vi.pdf = trang 714–749 của PDF Tổng tập).

```powershell
$B="tam-to-thuc-luc"; $PY=".venv\Scripts\python.exe"     # chạy trong auto-aligner/
& $PY -X utf8 -m auto_aligner.cli prep --book $B --vi ..\ocr-vi\out\$B\lines.jsonl --zh ..\ocr-zh\out\$B\lines.jsonl --work work\$B --out out\$B   # 1806 đơn vị Hán, 1509 vế Việt
Copy-Item work\$B\02_units.jsonl kaggle_upload_tttl\
& $PY -X utf8 kaggle\build_tttl.py
# GPU 1: MT + embedding
kaggle datasets create -p kaggle_upload_tttl          # lần sau: datasets version -p ... -m "..."
kaggle kernels push -p kaggle/signals_tttl --accelerator NvidiaTeslaT4
kaggle kernels status lmcu000/aa-signals-tttl
kaggle kernels output lmcu000/aa-signals-tttl -p work\$B   # mt_vi.jsonl, emb.npz
& $PY -X utf8 -m auto_aligner.cli signals-local --work work\$B --width 48 --max-zh 3
& $PY -X utf8 -m auto_aligner.cli align --work work\$B --merge-pen 1.0 --pass2
# GPU 2: LLM triage
& $PY -X utf8 -m auto_aligner.cli triage-requests --work work\$B --tau 0.9
Copy-Item work\$B\llm_requests.jsonl kaggle_upload_llm_tttl\
kaggle datasets create -p kaggle_upload_llm_tttl
kaggle kernels push -p kaggle/llm_tttl --accelerator NvidiaTeslaT4
kaggle kernels output lmcu000/aa-llm-tttl -p work\$B       # llm_raw.jsonl
& $PY -X utf8 -m auto_aligner.cli triage --work work\$B --tau 0.9
# UI (từ gốc repo), cổng 8769
human-labelling\.venv\Scripts\human-labelling.exe serve --book $B --work auto-aligner\work\$B --review human-labelling\review\$B --port 8769
# xuất
& $PY -X utf8 -m auto_aligner.cli export --work work\$B --review ..\human-labelling\review\$B --out out\$B
```

Sau khi `align` với tín hiệu thật, kiểm đường gióng không chạm biên dải ±48; nếu chạm thì tăng `--width`.

### Chia review cho nhóm (TTTL)

3 zip tự chạy trên Windows, mỗi zip một tiết (`dist/tam-to-thuc-luc-review/`); hướng dẫn cho người review ở
`human-labelling/package/HUONG_DAN_tam-to-thuc-luc.txt`. Đừng chạy lại `prep`/`align`/`triage` khi đang review.

```powershell
human-labelling/.venv/Scripts/python.exe -X utf8 human-labelling/package/make_packages.py --book tam-to-thuc-luc
```

Gộp kết quả trả về:

```powershell
human-labelling/.venv/Scripts/human-labelling.exe import-results KET_QUA_phan1.json KET_QUA_phan2.json KET_QUA_phan3.json --work auto-aligner/work/tam-to-thuc-luc --review human-labelling/review/tam-to-thuc-luc
```

## Thượng sĩ ngữ lục (`tsnl-tho`, `tsnl-van`)

Sách có hai phần khác bản chất nên chạy thành hai book. Dữ liệu là OCR **đã review** (`KETQUA_TSNL_GiaHuy.zip`); giải nén ở gốc repo phải **ghi đè** (`unzip -o`), vì `out/` có thể còn bản OCR trước review.

- `tsnl-tho`: 40 bài thơ (S001–S040), mode `poems` như Trạng Bùng, chỉ CPU. S000 (lời giới thiệu) bị bỏ; đoạn cuối dịch nghĩa bài 40 nằm ở đầu trang 219 (file OCR văn xuôi) được ghép vào (`vi_tail`).
- `tsnl-van`: Đối cơ (`1.1`) và Tụng cổ (`1.2`), Hán làm chuẩn như Tam tổ thực lục. Hán là bản khắc đọc theo cột: `layout` đưa các cột kệ bị nhãn `header` vào đúng chỗ (trang 915, 917) và bỏ chữ ghi lề. Giữ nguyên dấu 。 của reviewer.

```powershell
$PY=".venv\Scripts\python.exe"     # chạy trong auto-aligner/
# Thơ (xong, không cần GPU)
& $PY -X utf8 -m auto_aligner.cli prep --book tsnl-tho --vi ..\ocr-vi\out\tsnl-tho-vi\lines.jsonl --zh ..\ocr-zh\out\tsnl-tho-zh\lines.jsonl --work work\tsnl-tho --out out\tsnl-tho
& $PY -X utf8 -m auto_aligner.cli align --work work\tsnl-tho
& $PY -X utf8 -m auto_aligner.cli export --book tsnl-tho --work work\tsnl-tho --review ..\human-labelling\review\tsnl-tho --out out\tsnl-tho
# Văn xuôi (đã duyệt)
& $PY -X utf8 -m auto_aligner.cli prep --book tsnl-van --vi ..\ocr-vi\out\tsnl-van-vi\lines.jsonl --zh ..\ocr-zh\out\tsnl-zh\lines.jsonl --work work\tsnl-van --out out\tsnl-van   # 307 đơn vị Hán, 537 vế Việt
Copy-Item work\tsnl-van\02_units.jsonl kaggle_upload_tsnl\
& $PY -X utf8 kaggle\build_tsnl.py
# GPU 1: MT + embedding
kaggle datasets create -p kaggle_upload_tsnl          # lần sau: datasets version -p ... -m "..."
kaggle kernels push -p kaggle/signals_tsnl --accelerator NvidiaTeslaT4
kaggle kernels status lmcu000/aa-signals-tsnl
kaggle kernels output lmcu000/aa-signals-tsnl -p work\tsnl-van   # mt_vi.jsonl, emb.npz
& $PY -X utf8 -m auto_aligner.cli signals-local --work work\tsnl-van --width 48 --max-zh 3
& $PY -X utf8 -m auto_aligner.cli align --work work\tsnl-van --merge-pen 1.0 --pass2
# GPU 2: LLM triage
& $PY -X utf8 -m auto_aligner.cli triage-requests --work work\tsnl-van --tau 0.9
Copy-Item work\tsnl-van\llm_requests.jsonl kaggle_upload_llm_tsnl\
kaggle datasets create -p kaggle_upload_llm_tsnl
kaggle kernels push -p kaggle/llm_tsnl --accelerator NvidiaTeslaT4
kaggle kernels output lmcu000/aa-llm-tsnl -p work\tsnl-van       # llm_raw.jsonl
# Chỉ lấy nhãn judge, giữ cách nhóm của align (xem ghi chú dưới)
Copy-Item work\tsnl-van\llm_raw.jsonl work\tsnl-van\llm_raw.full.jsonl
Get-Content work\tsnl-van\llm_raw.full.jsonl -Encoding utf8 | Where-Object { $_ -notmatch '"key": *"region:' } | ForEach-Object -Begin { $l=@() } -Process { $l+=$_ } -End { [IO.File]::WriteAllLines("$PWD\work\tsnl-van\llm_raw.jsonl", [string[]]$l) }
& $PY -X utf8 -m auto_aligner.cli triage --work work\tsnl-van --tau 0.9
& $PY -X utf8 -m auto_aligner.cli export --work work\tsnl-van --review ..\human-labelling\review\tsnl-van --out out\tsnl-van
```

Giới hạn đã biết:

- `tsnl-van`: LLM nhóm lại vùng không chắc hay lệch một câu và để trống nhiều (hàng trống tăng từ 12 lên 73), nên bản đang dùng bỏ phần nhóm lại. Bản đầy đủ để đối chiếu: `work/tsnl-van/06_triage.llm-regroup.jsonl`. Kết quả: 224 hàng, 59 `auto`, 165 `human` (chưa có gold, chưa đo độ đúng).
- `tsnl-van`: một số đơn vị Hán vẫn dài (21 đơn vị >25 chữ, dài nhất 78) vì ở đó không có dấu; tách tay khi duyệt.
- Ảnh trang 928 in `曰。` nhưng bản review ghi `日。` (2 dòng); chưa sửa.
- Cột cuối trang 935 có thể thiếu chữ (`旨前三三與後`).
- Trang 912 dòng 0–2 (tên sách, người khảo đính / biên) không có bản dịch nên không vào corpus.

## scripts/ (nộp bài và kiểm tra)

Chạy từ gốc repo.

| File | Việc |
|---|---|
| `build_vpr04.py [thư_mục_deliver]` | Xoá và dựng lại `CV03_VPR_04` từ dữ liệu review (export lại, chuẩn hoá dấu câu, tiêu đề theo `vpr04_titles.json`, sửa sau chấm mẫu theo `vpr04_fixes.json`). Cần `pymupdf`, `openpyxl` |
| `selfcheck.py check\|sample\|score <thư_mục_nộp>` | Kiểm hình thức bản nộp, bốc mẫu 50 cặp, tính tỷ lệ lỗi từ mẫu người đã chấm |
| `grade_ui.py [thư_mục_deliver]` | Web chấm các dòng mẫu còn trống (cổng 8820) |
| `textlayer_diff.py run`, `textlayer_edit.py` | So lớp chữ có sẵn trong PDF với văn bản đã review (VPR_01, VPR_03) và làm trang chọn bản đúng; kết quả tóm tắt ở `analysis/textlayer/` |
| `tuta_raw_ocr.py`, `tuta_witness_check.py` | Thiền uyển tập anh: trích OCR thô; chỉ giữ chữ sửa ở bước gióng nếu có model OCR đọc như vậy |

`build_vpr04.py` còn cần các đầu vào **không có trên git**: PDF gốc trong `ocr-vi/docs/pdf/`, `ocr-*/out/` (kể cả
`ocr-zh/out/khoa-hu-luc.pre-review/`) và gói OCR máy Khóa hư lục `nop_GiaHuy_ttvh2_khl_vi.zip` trong `Downloads`.
OCR trước review của Thượng sĩ ngữ lục lấy từ `tsnl-ocr/pre-review-backup/` (có trên git).

## Test

```bash
.venv/Scripts/python -m pytest -q
```

`tests/test_hoan_chau_ky.py` chạy trên dữ liệu thật; nếu chưa export `ocr-*/out/` thì test này được bỏ qua.
