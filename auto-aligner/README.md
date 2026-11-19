# auto-aligner

Gióng hàng Hán–Việt từ hai file `lines.jsonl` đã OCR và review. Dữ liệu đầu vào: [CONTEXT.md](CONTEXT.md).

Pipeline (mỗi bước đọc file của bước trước, ghi vào `work/<sách>/`):

```
prep (clean → structure → segment) → signals (Kaggle) → scorer → align → triage → review → export
```

Hiện có: **prep**, **signals** (Kaggle + local), **align** (scorer + HMM posterior), **triage** (LLM judge + gióng lại vùng bất định).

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

## signals (Kaggle, GPU T4×2)

`kaggle/signals.py` là nguồn của notebook. Build notebook bằng `python kaggle/build_nb.py`.

Notebook làm hai việc:
- **MT:** `tencent/Hy-MT2-7B` dịch từng đơn vị Hán sang Việt, kèm 2 đơn vị trước làm ngữ cảnh → `mt_vi.jsonl`.
- **Embedding:** BGE-M3 cho span 1–4 đơn vị liền nhau (Hán, Việt, MT) → `emb.npz`.

```bash
cp work/hoan-chau-ky/02_units.jsonl kaggle_upload/
kaggle datasets version -p kaggle_upload -m "units"   # lần đầu: kaggle datasets create -p kaggle_upload
kaggle kernels push -p kaggle --accelerator NvidiaTeslaT4
kaggle kernels output lmcu000/aa-signals -p work/hoan-chau-ky
```

Thời gian chạy khoảng 22 phút.
- `mt_vi.jsonl` được commit.
- `emb.npz` (50 MB) bị gitignore; tải lại bằng lệnh cuối ở trên.

## signals-local + align

```bash
auto-aligner signals-local --work work/hoan-chau-ky   # -> 04_signals.npz (gitignore, ~20 s)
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
- one-hot kiểu bead.

**Scorer:** hồi quy logistic tự giám sát, 2 vòng.
- Dương: bead trên đường MAP mà mọi tín hiệu đồng ý, hoặc có neo thực thể.
- Âm: bead dịch ±1/±2 đơn vị, hoặc thừa/thiếu một đơn vị.

**Gióng:** HMM trên bead `{1-1, 1-2, 2-1, 1-3, 3-1, 2-2, 0-1, 1-0}` trong dải ±30 đơn vị quanh đường chéo.
- Chạy forward–backward để có posterior từng bead, rồi lấy đường Viterbi.
- `align.run(..., links=[(p, q)])` nhận ràng buộc cứng: đường gióng phải đi qua điểm lưới (p, q). Bước review sẽ dùng chỗ này.

Mỗi dòng `05_align.jsonl` gồm `sec`, `type`, `zh`, `vi` (id đơn vị), `posterior`, `logit`, `features`.
Posterior **chưa hiệu chỉnh**; cần gold.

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
  LLM nhận câu Hán (kèm MT) và câu Việt, trả về các nhóm đơn điệu, mỗi nhóm có nhãn.
  - Câu trả lời sai luật được sửa:
    - bỏ chỉ số dùng lại hoặc ngoài khoảng;
    - bỏ nhóm không liền hoặc bắt chéo;
    - câu còn sót thành bead một vế.
  - Nhóm đúng một kiểu bead thì thành đúng bead đó. Nhóm khác (1-4, 3-2, …) được tách theo đường tốt nhất của scorer.
  - `p_llm` (trong `features`) = posterior của bead khi thả hai ranh giới của nhóm nó, giữ các nhóm bên cạnh.

**Luật trạng thái** (`triage.status`):
- bead null → `human`;
- bead trong vùng, nhãn nhóm `ok`, judge `ok`, và (trùng MAP hoặc `p_llm` ≥ τ) → `llm`;
- posterior ≥ τ và judge `ok` → `auto`;
- còn lại → `human`.

`06_triage.jsonl` = mọi trường của `05_align.jsonl` cộng `status` (`auto`/`llm`/`human`), `region` (số vùng hoặc `null`) và `judge` `{label, reason}`.

## Test

```bash
.venv/Scripts/python -m pytest -q
```

`tests/test_hoan_chau_ky.py` chạy trên dữ liệu thật; nếu chưa export `ocr-*/out/` thì test này được bỏ qua.
