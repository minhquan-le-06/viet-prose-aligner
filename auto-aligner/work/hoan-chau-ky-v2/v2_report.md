# v2 report (tiết 1.1 + toàn sách) — đề xuất 1, 2, 3, 4, 8 (6 hoãn)

Chạy: `signals-local --max-vi 12 --max-d 4 --max-d-short 8` → `align --quote-w 2 --type-prior smooth --null-ctx-pot -10`
(lần chạy cuối không cờ: đọc lại từ `scorer.json`). Tham số: `PARAMS.md`. v1 (`work/hoan-chau-ky`, `review/`) không bị ghi.
So sánh với `05_align.jsonl` hiện có của v1 (pipeline, cut_relief 0.5 → v2 dùng 1.5 như UI).

## Triển khai
- **1** `scorer.json` giữ `null_pot, cut_relief, merge_pen, quote_w, type_prior, null_ctx_*, max_vi, max_zh, max_d, max_d_short`; `align` CLI/`cpu_potentials` đọc từ đó. Khoá vắng = v1.
- **2** `quote_agree` (signals + cpu): prior cố định `quote_w`=2, áp cho full/noemb/nomt.
- **3** `type_prior=smooth`: bỏ trọng số one-hot t{a}{b} (t17 từng −8.1 sd), dùng `b_lin`, `b_sq`.
- **4** `max_vi` 8→12; `max_d_short`=8 cho Hán ≤20 ký tự. Lưới 532k→742k bead (×1.39); DP thuần 2.4s→3.0s; `align` đầy đủ (kèm ablation) ~63s.
  **Embedding span Việt 9–12 vế là xấp xỉ** (không có torch): cần Kaggle `SPAN_VI=12` để chính xác.
- **8** `null_ctx`: 1-0 sâu −10 chỉ khi hai hàng láng giềng đều có bead potential ≥0.
- **6 hoãn**: tách vế Việt ở "thì/rồi/bèn" đổi unit → cần embedding mới (bge-m3) mà không tính được tại chỗ; chưa làm.

## (a) 8 ca A–H (v1 → v2)
| ca | v1 | v2 | kết luận |
|---|---|---|---|
| A zh108–111 | 109↔308–315, 110↔316–322 | 109↔308–319, 110↔320–323, 111↔324–330 | **gần đúng**: 109 ôm 12 vế (đúng ≈309–319, lệch 1 vế ở đầu); ranh giới 110/111 còn lệch |
| B zh98–100 | 99=1-0, 100↔282–286 | 99↔282–283, 100↔284–286 | **sửa được** (nhờ null_ctx) |
| C zh87,89 | 1-0 | 1-0 | giữ (hợp lệ) |
| D zh76–78 | 77=1-0, 78↔222–227 | 77↔222–223, 78↔224–227 | **sửa được** (null_ctx) |
| E zh69–70 | 69↔198, 70↔199–206 | 69↔198–199, 70↔200–206 | **sửa được** (quote_agree; không có quote thì không ra) |
| F zh63–64 | 183 / 184–186 | giống v1 | **chưa** (cần 2-1 / tách Việt = đề xuất 6) |
| G zh17–33 | 17↔49–56, 18↔62–63 | 17↔42–51, 18↔52–57, 19↔59–64 | **chưa, và xấu hơn ở 18–20**: Việt thừa vi42–57 bị hút vào 17/18 (bead dài nay rẻ). Cần đề xuất 5 |
| H zh19–20 | 19↔64–67, 20↔69–76 | 19↔59–64, 20↔65–76 | **chưa**: bead 1-6 (64–69) có trong lưới nhưng bị lệch dây chuyền từ G |

## (b) Vùng người dùng sửa tay (21 lock của `1.1.json`)
Người dùng sửa chữ/tách đơn vị (vi221a/b, 281a/b, 336a/b…) nên so theo **chữ** (difflib ≥0.9 giữa chữ lock và chữ bead cùng zh; lock 0-b: chữ nằm trong các bead 0-1):
**v1 7/21 → v2 11/21**. Lock mới khớp: zh0016, 0069, 0070, 0077, 0099, 0100; mất 3 lock 0-1 vùng G (vi45, 47, 48; v1 khớp). Còn trượt: lock vùng G
(vi42–56 người dùng ép 0-1; v2 gộp vào 17/18), zh0093/94 (0.82/0.84), zh0113/114 (tách 336a/b, không biểu diễn được).
Lưu ý: ở D, B người dùng đã chuyển chữ giữa vế (vi222→221b; vi282→281b) nên v2 khớp ở mức nội dung, không phải id.
Gold còn mỏng (~10 vùng) → tỉ lệ chỉ mang tính chỉ báo.

Biến thể (khớp lock / ca đúng): đầy đủ v2 11 (B,D,E); thay smooth→onehot 10; bỏ quote 9 (mất E); bỏ null_ctx 7 (mất B,D); bỏ `max_d_short` 9.

## (c) Thay đổi toàn sách
- Bead: v1 2339 → v2 2281; giữ nguyên 2067; **đổi 214** (tiết 1.1: 159→148, đổi 27). Posterior ≥0.9: 82.9% → 79.4% (lưới lớn hơn → phân bố loãng hơn; không đồng nghĩa kém hơn).
- Kiểu bead (v1→v2): 1-1 594→639; 1-4 240→224; 1-7 25→28; 1-8 51→21; 1-9…1-12 0→12/3/5/8; 1-0 69→36; **0-1 68→10**.
- ⚠ 0-1 giảm mạnh: Việt thừa nay bị nuốt vào bead dài thay vì thành 0-1 (cùng nguyên nhân hỏng G). Đây là rủi ro chính của v2.
- Ngoặc kép: bead lệch quy tắc (Hán 」 ⇔ Việt ”) 51 → 44 / ~2200.

## Mẫu 10 bead đổi (1.1, ngẫu nhiên; đánh giá bằng mắt, chưa gold)
| kiểu | Hán | Việt | nhận xét |
|---|---|---|---|
| 1-12 | 因「辭樓下殿」，脱到花林社… | thấy có kiểu “từ lâu hạ điện”, … xã Hoa Lâm, … Ngọc Sơn… | ✓ |
| 1-7 | 那老翁相得此地…向大同、憲朗等社 | võ tướng”, một long mạch… Tìm được ngôi đất quý… | ✗ đầu bead thừa nửa câu trước |
| 1-11 | 常入南峯採藥…入宿友家 | ông lên núi hái thuốc… Nam Phong… | ✓ |
| 1-4 | 學得醫方…咸受其賜 | Học được nghề y… Già trẻ một vùng đều chịu ơn ông | ✓ |
| 1-3 | 及天將明，阮灝扛薪柴… | Sáng hôm sau, Cảnh gánh củi… nấu cơm… | ✓ |
| 1-2 | 玉嶺之山高，藍江之水秀… | nước biếc Lam Giang. Đây thực là nơi sinh ra… | ◐ mất vế "núi cao" |
| 1-6 | 男子灝見父不還，求卜於市 | Đi chưa được mấy bước, … Sơn tinh nhảy xổ ra… | ✗ lệch dây chuyền |
| 1-9 | 長男諱道，次男諱迪… | Con trai lớn húy là Đạo… | ✓ |
| 1-2 | 因此，心不忍離… | định cứ lưu lại đây… Che chum túp nhà… | ✓ |
| 1-2 | 此老叟具酒殽款待… | ông lão đã sai dọn cơm rượu… | ✓ |

## Việc còn lại / cần Kaggle
- Kaggle (tuỳ chọn): `SPAN_VI=12` để thay xấp xỉ embedding span 9–12; và embedding mới nếu làm đề xuất 6.
- Đề xuất 5 (đảo thứ tự / Việt thừa) là cách duy nhất sửa G, H và khôi phục 0-1; nên làm trước khi dùng v2 làm baseline sách.
- `triage.py` vẫn dùng `null_pot` hằng (không có null_ctx); chưa cập nhật vì ngoài phạm vi.

---

# Đề xuất 5, 6, 7 (2026-11-21)

Lệnh đã chạy: `align --work work/hoan-chau-ky-v2 --swap-thr 2 --extra-pot -2`. Các khoá này đã ghi vào `scorer.json`, nên các lần chạy sau không cần cờ; muốn tắt thì thêm `--no-swap`.
Bản trước đề xuất 5 được giữ ở `_pre_p5/` (gồm 05_align, scorer.json, align_report). Không ghi gì vào v1.

## Đề xuất 5: phát hiện đảo thứ tự (`swap.py`)
- **Ứng viên:** câu Hán i có bead tốt nhất (i, j, 1, b) mà trên đường MAP, mọi vế j..j+b-1 lại thuộc một câu Hán cách i ít nhất `swap_k`=3 câu.
  - Ứng viên mạnh: là mutual-best (không câu Hán nào có bead tốt hơn trên các vế đó) và pot ≥ `swap_thr`=2.
  - Ứng viên yếu: pot ≥ 0.5, không cần mutual-best, nhưng chỉ được nhận khi nằm sát một swap đã nhận (cách ≤ 4 câu Hán hoặc ≤ 4 vế).
- **Phép thử để nhận một swap:** chạy lại DP với swap đã tách ra. Khi đó câu Hán chỉ còn được là 1-0, các vế chỉ còn được là 0-1, đều với pot 0. Swap được nhận nếu (điểm đường mới + pot swap − `swap_pen`=3) lớn hơn điểm của đường đơn điệu.
  - Bỏ phép thử này thì có 5 dương tính giả: 1.4 hai ca, 2.1, 2.4, 4.4 (ví dụ câu lặp công thức 「領命去了」).
- Swap chỉ được áp ở vòng DP cuối của model đầy đủ. Áp ở mọi vòng fit và mọi ablation thì chạy hơn 10 phút. Hiện `align` đầy đủ mất khoảng 2 phút (trước đây ~1 phút).
- **`extra_pot`=-2:** trong vùng mà 校勘記 (dòng `drop:jiaokanji`) ghi bản Việt VHv.4199 kể chi tiết hơn (「詳盡」) hoặc có bổ sung (「補足」), bead 0-1 dùng pot −2 thay cho −5.
  - Toàn sách chỉ có 1 vùng như vậy: p13 idx2, đoạn 「驩州阮景族鼻祖諱景吕……又令以黑豆牛膝煎湯」, tức zh1.1-0005…0036.
  - Các hàng 0-1 trong vùng được gắn `tag: vi_extra` và `jiaokanji: "p13 idx2"`.
- **Kết quả:** toàn sách có **4 swap**:
  - 3 swap ở tiết 1.1: zh0024↔vi58, zh0025↔vi59–60, zh0028↔vi61. Đây đúng là 3 cặp mà bản chẩn đoán đã chỉ ra.
  - 1 swap ở tiết 1.2: zh0097 「一向耕種常事不提」 ↔ vi250 "Ở đây ký giả xin miễn nhắc tới". Ghép này hợp lý.
  - Ngoài ra có 7 hàng `vi_extra`.
- **Định dạng 05_align:** các hàng vẫn lát đơn điệu, nên UI và export không cần đổi.
  - Hàng 1-0 của câu Hán bị đảo: `{"tag": "swap", "swap": {"vi": [...], "pot": ...}}`.
  - Hàng 0-1 của vế Việt tương ứng: `{"tag": "swap", "swap": {"zh": [...], "pot": ...}}`.
  - Đây là các trường tuỳ chọn. Đã kiểm: 38 test của `human-labelling` pass, `load_engine` đọc v2 không lỗi, self-check của `export` pass.

## Đề xuất 7: LLM sửa vùng (`llmfix.py`, `kaggle/llm_region.py`)
- **`llmfix-requests --work W [--tau 0.8]` chọn cửa sổ nghi vấn.** Một cửa sổ bắt đầu từ:
  - hàng có posterior < 0.8;
  - ≥ 2 hàng null cách nhau ≤ 2 hàng;
  - hàng chạm trần `max_vi`;
  - hàng vi phạm `quote_agree`.

  Sau đó cửa sổ được nới thêm 1 hàng mỗi bên, gộp nếu chồng nhau, không vượt qua hàng swap hay ranh giới tiết, và bị cắt đôi nếu dài hơn 12 câu Hán hoặc 45 vế.
- Trên v2 hiện tại có **131 cửa sổ** (lý do: posterior 112, quote 38, nulls 7, max_vi 6), phủ 637/2300 câu Hán. Prompt dài nhất khoảng 3.9k ký tự.
- **Prompt:** gồm các câu Hán H1..Hn (kèm MT) và đoạn Việt đã đánh số vế. LLM trả `{"rows": [{"v": [đầu, cuối], "label": ...}, ...]}` với đúng một phần tử cho mỗi câu Hán (luật 1 câu Hán/hàng).
  - Vế không thuộc hàng nào thành 0-1; hàng ghi `[]` thành 1-0.
  - Parser có chế độ sửa (kẹp số vế vào khoảng hợp lệ, cắt phần chồng nhau). Quá 2 lỗi thì bỏ cả cửa sổ, giữ hàng MAP.
- **`llmfix --work W`** thay các hàng của cửa sổ trong 05_align bằng hàng của LLM:
  - posterior và p_llm được tính trên lưới cục bộ của cửa sổ bằng potential của scorer, swap vẫn giữ nguyên. Bead đã bị tỉa khỏi lưới vẫn được nhận.
  - 06_triage: `status` là llm khi nhãn ok và hàng trùng MAP hoặc p_llm ≥ 0.5; còn lại là human.
  - Ghi thêm `llmfix_report.md`. Bản trước được lưu một lần thành `*.pre_llmfix.jsonl`.
  - Trường tuỳ chọn mới: `llmfix: {window, label, reason, p_llm, repaired, on_map}`.
- **Chưa chạy LLM thật.** Mới thử khô trên một bản sao trong scratchpad, với câu trả lời giả lập:
  - Các cửa sổ trả lại đúng đường MAP thì không thay đổi gì, vẫn đủ 2292 hàng.
  - Cửa sổ G/H nhận đáp án đúng thì 05/06 ra đúng; UI (`load_engine`) và `export` đều đọc được.

## Đề xuất 6: tách vế Việt ở liên từ (tắt mặc định)
- **Cách bật:** `segment.CONJ_SPLIT = False` là mặc định; bật bằng `prep --conj-split` hoặc `resegment --work W --out DIR --conj-split`.
- **Luật cắt:** cắt trước "thì / rồi / bèn" khi vế dài ≥ 12 âm tiết, phía trước còn ≥ 4 âm tiết và phía sau còn ≥ 3 âm tiết. Các mảnh mới có `conj: true`.
- **Khi tắt cờ:** tạo lại đúng 02_units hiện tại (5810 vế).
- **Khi bật cờ:** thêm 46 vế (thành 5856). Trong đó có ca F: vi1.1-0183 được tách thành "Hai thầy trò rẽ xuống ven sông đi một hồi" | "thì tới chân Ngọc Sơn."
- **Đã chuẩn bị cho Kaggle:**
  - `p6_conj/`: 02_units mới, mt_vi, 01_lines và `dataset-metadata.json` cho dataset `aa-units-p6`.
  - `kaggle/signals_p6/`: kernel `aa-signals-p6`, chạy EMB_ONLY với **SPAN_VI = 12**.
  - **Chưa bật trên v2.**
- `kaggle/signals.py` nay mặc định `SPAN_VI = 12`. `signals.span_vi` đọc độ rộng của cache: với cache 12 thì không còn xấp xỉ, còn cache 8 cũ vẫn chạy như trước.

## Đánh giá 8 ca và lock (tiết 1.1)
| ca | v2 trước đề xuất 5 | v2 + đề xuất 5 (hiện tại) | + đề xuất 7 |
|---|---|---|---|
| A | gần đúng (109↔308–319) | như cũ | cửa sổ 8 (`max_vi`) đang chờ LLM |
| B, D, E | đúng | đúng (không đổi) | — |
| C | 1-0 hợp lệ | như cũ | — |
| F | chưa sửa được (cần bead 2-1) | như cũ | cần đề xuất 6 + embedding mới; ở cửa sổ 5, LLM chỉ có thể cho một trong hai câu Hán là 1-0 |
| G | xấu: Việt thừa vi42–57 bị hút vào zh17/18, swap không biểu diễn được | **gần đúng**: swap 24/25/28 ✓; zh18↔62–63 ✓; vi42–47 thành 0-1 `vi_extra`; zh17↔48–57 (đúng phải là 46–57: lệch 2 vế đầu vì bead 1-12 bị tỉa theo độ dài) | cửa sổ 1 (zh15–17) |
| H | chưa | **chưa**: zh19↔64–65, zh20↔66–76 (đúng phải là 64–69 và 70–76; pot của bead 1-6 = −5.7) | cửa sổ 2 (zh18–21) |

- **Lock:** 21 lock, so theo chữ (difflib ≥ 0.9, cùng cách đo với mục (b)). Số lock khớp: v1 7 → v2 11 → **v2 + đề xuất 5: 14**.
- **Lock còn trượt:**
  - zh0017 và các lock 0-1 vi48, vi49–56: đây là cách người dùng lách trần MAX_VI=8 (zh17↔vi46, các vế còn lại để 0-1). Theo nội dung, đúng phải là zh17↔vi46–57.
  - zh0093/94.
  - zh0113/114 (người dùng đã tách vi336 thành 336a/b).
- **Thử khô đề xuất 7** với đáp án đúng cho G/H: G và H khớp nội dung hoàn toàn. Số lock khớp là 13/21, giảm 1 chính vì lock vùng G nói ở trên.
- **Toàn sách:**
  - Số hàng 2281 → 2292; 1-0 36 → 37; 0-1 10 → 21; posterior ≥ 0.9: 79.4% → 80.0%.
  - 35 bead đổi: 15 ở 1.1 và 20 ở các tiết khác. Các bead đổi ở tiết khác là dịch biên của bead posterior thấp do refit. Đọc lướt thì phần lớn trung tính hoặc tốt hơn; riêng 4.3 「事完」 kém hơn một vế.

## Việc cần chạy trên Kaggle (theo thứ tự)
1. **LLM sửa vùng (đề xuất 7; chạy được ngay):**
   - Tạo dataset: `kaggle datasets create -p work/hoan-chau-ky-v2/kaggle_upload_llmfix` (các lần sau dùng `kaggle datasets version -p … -m "…"`).
   - Dựng notebook và đẩy kernel: `python kaggle/build_nb.py llm_region`, rồi `kaggle kernels push -p kaggle/llm_region --accelerator NvidiaTeslaT4` (chạy trên 2×T4; muốn đổi model thì sửa `MODEL` ở đầu `kaggle/llm_region.py`).
   - Khi kernel COMPLETE: `kaggle kernels output lmcu000/aa-llmfix -p work/hoan-chau-ky-v2`, rồi `auto-aligner llmfix --work work/hoan-chau-ky-v2`.
   - Nếu chạy lại `align` trước bước này, phải tạo lại request (`llmfix-requests`) và chép sang `kaggle_upload_llmfix/`.
2. **(Tuỳ chọn) Embedding SPAN_VI=12 cho v2 hiện tại:**
   - Dataset `aa-units` gồm `02_units.jsonl` và `mt_vi.jsonl` của v2; kernel `aa-signals` (trong `kaggle/`, đã đặt SPAN_VI=12).
   - Đưa `emb.npz` vào v2, chạy `signals-local … --max-vi 12 --max-d 4 --max-d-short 8`, rồi `align`, rồi làm lại bước 1.
3. **Đề xuất 6:**
   - `kaggle datasets create -p work/hoan-chau-ky-v2/p6_conj`, rồi `kaggle kernels push -p kaggle/signals_p6 --accelerator NvidiaTeslaT4`.
   - Đưa `emb.npz` vào một work dir mới (ví dụ `work/hoan-chau-ky-v3`; chép `p6_conj/*` và `scorer.json` của v2 sang).
   - Chạy `signals-local --work … --max-vi 12 --max-d 4 --max-d-short 8`, rồi `align`.
   - Migrate review trong UI, vì id các vế Việt đã đổi.

## Chưa làm / cần sửa ở phần khác
- **UI:** khi người dùng khoá một hàng, UI gióng lại bằng `align.run` thuần nên không biết swap (hàng swap thành 1-0/0-1 bình thường). Cần UI gọi `swap.run`/`swap.constrain` và hiển thị `tag`/`swap`. Việc này phải sửa `human-labelling`, nằm ngoài phạm vi.
- **`export.py`:** chưa ghi `swap`/`vi_extra`, nên câu Hán bị đảo vẫn ra hàng không có vế Việt. Muốn hàng xuất mang vế Việt bị đảo thì phải sửa export (ngoài phạm vi).
- **`triage.py`** (judge cũ) chưa dùng swap/`extra_pot`. Trên v2 nên dùng `llmfix` thay cho phần vùng của triage.
- **H và đầu G** cần LLM (bước 1), hoặc cần bead 1-12 không bị tỉa (nới `max_d` cho zh0017 và tính lại 04_signals).

## v2b: chạy thật đề xuất 6 + 7 trên Kaggle (2026-11-21)
Thư mục: `work/hoan-chau-ky-v2b/` (v2 giữ nguyên). Review tay: `human-labelling/review/hoan-chau-ky-v2b/1.1.json` (migrate từ v1: 21/21 lock, 39/39 sửa chữ, 3/3 tách; báo cáo `work/hoan-chau-ky-v2b/migrate_report.md`).
- **Đề xuất 6** (tách liên từ thì/rồi/bèn): 5856 đơn vị Việt; embedding bge-m3 chạy trên kernel `lmcu000/aa-signals-v2b` (dataset `aa-units-v2b`, SPAN_VI 12). `signals-local --max-d 4 --max-d-short 8` + `align` (scorer.json của v2: swap_thr 2, extra_pot -2): 2324 hàng, posterior ≥0.9: 79.2% (v2: 2292, 80.0%), 5 swap, 14 `vi_extra`. Ca F đúng (zh63↔"Hai thầy trò…", zh64↔"thì tới chân Ngọc Sơn…").
- **Đề xuất 7** (Qwen3-14B-AWQ, vLLM, kernel `lmcu000/aa-llmfix-v2b`, dataset `aa-llmfix-requests-v2b`): 142 cửa sổ, 138 dùng được, 96 đổi cách xếp. Kết quả ở `05_align.llmfix.jsonl` / `06_triage.llmfix.jsonl` + `llmfix_report.md`.
  - Sửa được G (zh17↔vi47–57, đúng là 46–57) và H (zh19↔vi64–69 ✓); nhưng zh20 lệch (vi72–76, đúng 70–76).
  - Khớp lock tay 1.1: trước LLM 12/21, sau LLM 10/21 (v2+P5: 14/21). Mất thêm v0047/v0048 (lock "thừa" vốn là đường vòng cho MAX_VI) và 0132; lấy lại 0099.
  - Vì không cải thiện rõ trên lock, `05_align.jsonl` chính của v2b là bản **trước LLM** (= `05_align.pre_llmfix.jsonl`). Muốn dùng bản LLM: chép `05_align.llmfix.jsonl` → `05_align.jsonl` (và 06 tương ứng).

## v2b r2: sửa lỗi còn lại tiết 1.1 (2026-11-21)
Gold nhỏ theo nội dung: `work/hoan-chau-ky-v2b/gold_cases_1.1.jsonl` (33 hàng, ca A–H + dây chuyền zh26–31; B/D/E lấy từ v2 quy sang id v2b, C chưa đối chiếu nội dung). Không dùng khoá vùng zh17 làm gold.
- **Nguyên nhân chính:** lần chạy r1 quên `--max-vi 12` ở `signals-local` (mặc định 8) → bead 1-11/1-12 (A zh109, G zh17) bị cắt. Lệch dây chuyền zh26–31: bead đúng zh31↔vi88–99 có |d| Gale–Church 8.84 (Việt thêm danh sách vị thuốc) > `max_d_short` 8 nên bị tỉa; DP phải dồn vế Việt lên các câu trước.
- **Sửa:** `signals-local --max-vi 12 --max-d 4 --max-d-short 10` + `align`. Dây chuyền zh26–31 đúng 5/5 (zh26, 27 thành 1-0).
- **LLM theo cửa sổ:** `llmfix --max-loss 8` chỉ nhận cửa sổ khi tổng pot đường LLM không kém đường MAP quá 8 (37/119 cửa sổ được nhận; không ngưỡng thì 86 cửa sổ và gold tụt 27→22). Kaggle `aa-llmfix-v2b` v2 trên 123 cửa sổ mới.
- **Gold:** r1 21/33 → r2 trước LLM 27/33 → r2 + LLM (max_loss 8) **28/33**. Còn sai: G zh17 (vi47–57, đúng 46–57; bead 1-12 bị tỉa theo độ dài), H zh19 (64–65, đúng 64–69: pot 1-6 = −9, rẻ hơn khi để 66–69 thành 0-1 với `extra_pot` −2), B zh100, A ranh giới vế "từ lâu hạ điện" (108/109).
- Khoá tay (tham khảo): 11/21. Toàn sách: 2316 hàng (r1 2324), 177 bead khác r1 (95 do LLM), posterior ≥0.9: 80.8%, 1-0 37, 0-1 45, 5 swap.
- Định dạng: thêm trường tuỳ chọn `swap_to` (id phía bên kia của liên kết swap). Sao lưu: `05_align.v2b-r1.jsonl`, `r1/` (tín hiệu, scorer, LLM r1), `05_align.pre_llmfix.jsonl` (r2 trước LLM). Review `review/hoan-chau-ky-v2b/1.1.json` vẫn dùng được (02_units không đổi).

## v2b r3 (4 lỗi còn lại ở tiết 1.1)

- Sao lưu: `05_align.v2b-r2.jsonl` + `r2/`. 05_align hiện tại = r3 (signals mới + llmfix `--max-loss 2`); bản trước LLM ở `05_align.pre_llmfix.jsonl`.
- **max_d_long 6** (signals: bead có ≥ 8 vế Việt được nới ngưỡng Gale–Church). Bead zh17↔46–57 (d 5.31) trước bị cắt, nay giữ → G 9/9 (zh17 có "Sống dưới chân Ngọc Sơn…").
- **null_cut** (phạt 0-1 giữa câu) đã thử 0.6/1.0: làm hỏng G (vi42–45 bị nuốt) → để tắt (0.0).
- **Anchor prior** (neo theo từ khoá) bỏ: bản Việt có lỗi chính tả "hồ"/"hổ", "mai táng" neo nhầm 埋 ở zh17, vi309 neo mạnh về zh109 ngược gold.
- **LLM r3** (Kaggle v8, 126 cửa sổ): quét max_loss none/2/4/6/8 → 22/27/27/27/28 trên gold; chọn 2 (15 cửa sổ đổi). LLM lần này không sửa được H.
- **UI** (`human-labelling/core.py` local_realign): cửa sổ căn lại nay nuốt cả hàng null kề bên (trừ hàng swap) → khoá zh100 rồi căn lại sửa được zh101↔288–290. `loader.py`: thêm truyền `null_cut` (tối thiểu). Test mới `test_local_realign_takes_in_neighbouring_null_row`.
- **Gold 1.1**: 28/34 (r2: 28/34, nhưng G sửa, zh101 đúng). Còn sai:
  - H zh19/20: bead đúng 19:64–69 có pot −9.2, MAP thắng rõ → cần khoá tay trong UI.
  - B zh99/100: pot nghiêng nhẹ về MAP → khoá tay.
  - A zh108/109: **gold đáng tranh luận** — câu dẫn 辭樓下殿 = "từ lâu hạ điện" nằm ở zh109, nên MAP (vi309 thuộc zh109) có lý; không vá riêng.
- Toàn sách: 2294 bead (r2 2316); 64 bead mới / 86 bead mất so với r2.
- Test: auto-aligner 89 passed, human-labelling 41 passed. Không commit.
