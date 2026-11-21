# Hướng dẫn review gióng hàng Hán–Việt (Hoan Châu Ký)

> **Từ tiết 1.2 trở đi (bản v2b): xem [`human-labelling/REVIEW_GUIDE.md`](human-labelling/REVIEW_GUIDE.md)** (quy trình, phím, quy tắc quyết định, ví dụ từ tiết 1.1 mẫu).

Giao diện review nằm ở `human-labelling/`. Máy đã gióng sẵn; bạn chỉ sửa chỗ sai, mỗi chỗ sửa thành một ràng buộc cứng và cả tiết được gióng lại ngay.

## 1. Cài đặt (một lần)

Mỗi module một venv riêng. Cần Python 3.10+.

```bash
# 1) dữ liệu OCR (out/ không có trong git, phải export lại từ dữ liệu đã commit)
cd ocr-vi && python -m venv .venv && .venv/Scripts/python -m pip install -e . \
  && .venv/Scripts/ocr-vi export --workdir work/hoan-chau-ky --out out/hoan-chau-ky
cd ../ocr-zh && python -m venv .venv && .venv/Scripts/python -m pip install -e . \
  && .venv/Scripts/python -m ocr_zh.cli export --workdir work/hoan-chau-ky --out out/hoan-chau-ky \
     --reviews review/hoan-chau-ky --glossary glossary/hoan_chau_ky.tsv

# 2) auto-aligner: dữ liệu work/ đã có trong git; chỉ cần cài
cd ../auto-aligner && python -m venv .venv && .venv/Scripts/python -m pip install -e .

# 3) giao diện review
cd ../human-labelling && python -m venv .venv \
  && .venv/Scripts/python -m pip install -e ../auto-aligner -e ".[images]"
```

- Ảnh crop cần `ocr-vi/out/hoan-chau-ky/lines.jsonl`, `ocr-zh/out/hoan-chau-ky/lines.jsonl` và hai PDF trang (`ocr-vi/docs/pdf`, `ocr-zh/docs/pdf`; không có trong git, xin bản chia sẻ riêng). Thiếu PDF thì giao diện vẫn chạy, chỉ không có ảnh.
- Cần `auto-aligner/work/hoan-chau-ky/` có `02_units.jsonl`, `05_align.jsonl`, `06_triage.jsonl`, `mt_vi.jsonl`, `04_signals.npz`.
  `04_signals.npz` (72 MB) không có trong git: xin bản chia sẻ riêng, hoặc tự tạo bằng `kaggle kernels output lmcu000/aa-signals -p work/hoan-chau-ky` rồi `auto-aligner signals-local --work work/hoan-chau-ky`. Thiếu file này thì vẫn xem và duyệt được, nhưng không gióng lại được sau khi sửa.

## 2. Chạy

```bash
cd human-labelling
.venv/Scripts/human-labelling serve --book hoan-chau-ky --work ../auto-aligner/work/hoan-chau-ky \
    --review review/hoan-chau-ky --reviewer TEN_BAN
```

Mở `http://127.0.0.1:8765/` (thêm `#1.1` để vào thẳng tiết 1.1). Lúc khởi động server fit scorer ở nền (1–2 phút): xem và duyệt được ngay, thao tác sửa đợi scorer xong. `Tab` đổi giữa **Queue** (các vùng máy chưa chắc, posterior thấp nhất trước) và **Section** (mọi hàng của một tiết).

## 3. Đọc màn hình

Mỗi hàng là một cặp: Hán | MT (bản dịch máy của từng câu Hán) | Việt. Hàng đang chọn có khung; hai hàng trên và dưới hiện mờ để đọc ngữ cảnh, bấm vào để dời con trỏ. `‖` trong ô Việt là ranh giới câu Việt; một hàng có thể kết thúc giữa câu.

Trạng thái (nhãn trong cột trái):

| Nhãn | Nghĩa |
|---|---|
| `done` | bạn đã duyệt hoặc sửa (khoá cứng) |
| `auto` | máy chắc (posterior cao), chưa ai xem |
| `llm` | LLM đã xem xét và đồng ý, chưa ai xem |
| `human` | máy không chắc, **cần bạn xem** |
| `edited` | chữ trong hàng đã được gõ lại |
| `MT cũ` | bạn đã sửa chữ Hán, bản dịch máy của câu đó không còn đúng |

Dòng cam dưới hàng là lý do của LLM; dòng "gợi ý tách" cho biết hàng có thể tách theo dấu `；`. Số `P` là posterior, `local` là điểm cho văn bản đã sửa.

## 4. Sửa

| Phím | Việc |
|---|---|
| `↑` `↓` | hàng trước / sau (cả tiết hiện một lần, bấm chuột chỉ dời con trỏ) |
| `Shift`+`↑` `↓` | chọn một dải hàng (cho `r`); `Esc` bỏ chọn |
| `a` hoặc `Enter` | hàng đúng: duyệt (khoá) rồi sang hàng sau (nhảy ngay, lưu chạy nền) |
| `←` | đẩy câu **Hán** đầu của hàng này **lên** hàng trên |
| `→` | đẩy câu **Hán** cuối của hàng này **xuống** hàng dưới. Con trỏ đi theo câu, bấm tiếp để đẩy tiếp; hàng rỗng tự biến mất |
| `Shift`+`←` `→` | như trên, một vế **Việt** (mệnh đề) |
| `Alt`+`Shift`+`←` `→` | dời ranh giới Việt cả một câu |
| `m` | gộp hàng với hàng sau (hỏi lại nếu cả hai hàng đều có câu Hán: mỗi hàng chỉ nên có 1 câu Hán) |
| `Backspace` | gộp hàng này vào hàng trên |
| `Delete` | đánh dấu hàng **rác** (gạch ngang, bỏ khỏi TSV/XLSX khi export); bấm lại để bỏ |
| `s` | tách hàng (nhập số đơn vị Hán, số đơn vị Việt của phần đầu) |
| `e` hoặc double-click | gõ lại chữ Hán/Việt: `Enter` lưu (phần xoá là xoá thật), `Ctrl`+`Enter` lưu và đẩy phần bị cắt sang hàng sau, `Esc` huỷ, `Tab` đổi ô |
| `r` | **chia lại nhiều hàng**: hàng đang chọn (hoặc dải `Shift`+`↑↓`, mặc định hàng này và hàng sau) mở thành hai ô Hán/Việt, mỗi dòng một hàng. Dời dấu xuống dòng để chia lại, dòng trống = hàng thiếu một vế, sửa chữ được luôn. `Ctrl`+`Enter` lưu, `Esc` huỷ |
| `v` | tab **Toàn văn**: Hán, MT, Việt từng hàng thẳng nhau; sửa được như tab Tiết (`e`/double-click, mũi tên, `r`...); nút *chép* chép cả cột theo đoạn |
| `t` rồi `1`–`5`, `0` | gán/xoá loại lỗi (xem dưới) |
| `u` | hoàn tác (chữ và khoá cùng lúc) |
| `n` `p` | chỗ bất định kế tiếp / trước |
| `i` | bật ảnh trang để đối chiếu |
| `F` | đánh dấu cả tiết đã review xong |
| `Ctrl`+`S` / nút **Lưu** | ghi mọi thay đổi xuống file review. **Không còn tự lưu**: chưa bấm Lưu thì tắt server là mất; `● chưa lưu` trên topbar báo còn thay đổi chưa ghi |
| nút **Khôi phục** | bỏ mọi thay đổi chưa lưu, quay về lần lưu gần nhất |

**Dời chữ qua hàng khác:** nhanh nhất là `r` (chia lại nhiều hàng). Hoặc trong `e`: xoá đuôi ô Việt rồi bấm `Ctrl`+`Enter` (chỉ `Enter` thì phần xoá bị xoá thật); ranh giới dời tới đó, cắt giữa một vế thì vế được tách làm hai. Sửa lỗi OCR thì chỉ cần gõ lại chữ. Văn bản gốc (`02_units`) không bao giờ bị ghi đè; mọi sửa nằm ở lớp phủ trong file review.

**Loại lỗi** (gán bằng `t`, dùng khi hàng máy gióng không phản ánh được bằng cách dời ranh giới):

1. `OMISSION`: bản Việt bỏ sót nội dung có trong Hán
2. `ADDITION`: bản Việt thêm nội dung không có trong Hán
3. `MISSING`: thiếu đơn vị (câu Hán hoặc Việt không có đối ứng ở đâu cả)
4. `MISALIGN`: lệch cả đoạn, không dời ranh giới sửa được
5. `OTHER`

Phải dời ranh giới hoặc sửa chữ trước, rồi mới gán nhãn nếu nội dung vẫn không khớp.

## 5. Quy tắc làm việc

- **Một tiết thuộc về một người review.** Không hai người cùng sửa một tiết (file `review/hoan-chau-ky/<tiết>.json` mỗi tiết chỉ một người ghi). Báo trước nhóm tiết nào bạn lấy.
- Làm xong cả tiết thì bấm **`F`**: mọi hàng bị khoá, tiết được tính là đã review. Bấm `F` lần nữa để bỏ dấu nếu cần sửa tiếp. Chưa bấm `F` thì tiết chỉ là bản nháp.
- Không cần review hết: tiết chưa ai làm dùng kết quả của máy (`auto`/`llm`/`human`).

## 6. File review và commit

Server tự ghi mỗi thao tác vào `human-labelling/review/hoan-chau-ky/<tiết>.json` (khoá, chữ sửa, tách đơn vị, nhật ký hoàn tác). `gold.jsonl` xuất ra cùng thư mục khi bấm `F`. Tắt rồi mở lại server thì mọi thứ còn nguyên.

Commit chỉ file của tiết bạn làm:

```bash
git add human-labelling/review/hoan-chau-ky/1.1.json
git commit -m "review: tiết 1.1"
```

Không commit `.cache/`, `gold.jsonl` do bạn tự thử, hay file review của tiết người khác. Nếu máy báo file review "không còn khớp đơn vị", corpus đã được prep lại: hỏi người giữ `auto-aligner` trước khi sửa tiếp.

## 7. Xuất kết quả

```bash
cd auto-aligner
.venv/Scripts/auto-aligner export --work work/hoan-chau-ky --review ../human-labelling/review/hoan-chau-ky --out out/hoan-chau-ky
```

Ra `hoan-chau-ky_parallel.tsv`, `hoan-chau-ky_parallel.xlsx` (sheet `DONG_HANG`, `THONG_KE`), `03_text_sach/` và `REPORT.md` (số cặp, loại bead, tỉ lệ auto/llm/human/reviewed, tiết đã review, đếm nhãn lỗi). Lệnh tự kiểm tra (TSV = XLSX, không tab/xuống dòng trong ô, phủ hết đơn vị nguồn) và báo lỗi to nếu hỏng. **Chưa có gold hay audit độc lập**; `REPORT.md` ghi rõ điều này. Không commit `out/`.
