# Hướng dẫn làm việc (3 người)

Sách hiện tại: **Kiến Văn Lục**, bản tiếng Việt, file `docs/pdf/kien_van_luc_vi.pdf` (110 trang).
Số trang là số trang PDF (bắt đầu từ 1), không phải số in trên trang sách.
Mọi lệnh bên dưới chạy trong thư mục `ocr-vi/` của repo.

Với PDF chung **Thơ văn Trạng Bùng**, chỉ chạy các crop Phiên âm trong `work/tbung-vi`; dùng review state
`review/tbung/<tên>.json`. Xem [quy trình crop và export](../../ocr-zh/docs/TBUNG.md).

Mỗi sách có thư mục làm việc riêng vì file trang chỉ đặt tên theo số trang (`vi_NNNN.json`):

| Sách | Thư mục làm việc (`--workdir`) | Kết quả (`--out`) | Trạng thái |
|---|---|---|---|
| Hoan Châu Ký | `work/hoan-chau-ky` | `out/hoan-chau-ky` | Xong (trang 7–129). Không sửa |
| Kiến Văn Lục | `work/kien-van-luc` | `out/kien-van-luc` | Trang 73–74 đã OCR thử (chưa review); còn lại chưa OCR |

**Luôn ghi rõ `--workdir work/kien-van-luc`** (lệnh sẽ báo lỗi nếu thiếu). Nhầm thư mục, nhất là khi
`import` bundle, sẽ ghi đè trang cùng số của sách khác.

## Phân công

Chỉ OCR trang **6–108**: bài tựa (6–21) và phần truyện (22–108, tức trang sách 3–89).
Bỏ trang 1 (bìa), 2–3 (lời giới thiệu của nhà xuất bản), 4–5 (mục lục), 109–110 (danh mục sách).

| Người | Khoảng trang | Nội dung |
|---|---|---|
| 1 | 6–38 | 4 bài tựa + Quyển I truyện 1–6 (Dốc Lôi Thủ … Ông Phạm Viên) |
| 2 | 39–72 | Quyển I truyện 7–13 + Quyển II truyện 1–5 (Truyện tình ở Thanh Trì … Bà đồng) |
| 3 | 73–108 | Quyển II truyện 6–22 (Bà Lan Quận Công … Động Hải Sơn) |

Ranh giới trùng trang mở đầu truyện (39: truyện 7 Quyển I, 73: truyện 6 Quyển II). Mỗi người làm cả OCR lẫn review khoảng của mình. Trang 73–74 đã OCR sẵn (bản chạy thử): người 3 chỉ cần review hai trang này và OCR 75–108. Các khoảng không chồng nhau nên merge không xung đột.
Không sửa trang của người khác.

## Chuẩn bị (một lần)

1. Lấy file PDF từ nhóm (không commit lên git), đặt vào `docs/pdf/` và **đổi tên thành `kien_van_luc_vi.pdf`**
   (tên có dấu dễ bị lưu ở dạng Unicode khác, lệnh `run`/`pack` sẽ báo không thấy file).
2. Cài đặt, Python ≥ 3.10:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -e .
   ```
   OCR trên máy cần thêm `pip install -e ".[ocr]"`. Kaggle tự cài, máy bạn không cần.
3. Tạo nhánh riêng: `git checkout -b <tên-bạn>/kvl-ocr`

## 1. OCR

Dưới đây ví dụ người 2 (trang 39–72); thay bằng khoảng của bạn (người 3: `--pages 75-108`).

### Cách A: Kaggle (khuyến nghị, GPU T4 x2, đủ cả ba bản đọc)

1. Đóng gói PDF và khoảng trang:
   ```bash
   ocr-vi pack kaggle_upload --pdf docs/pdf/kien_van_luc_vi.pdf --pages 39-72
   ```
2. Tải thư mục `kaggle_upload/` lên Kaggle thành dataset **riêng tư** (giao diện web, hoặc Kaggle CLI: tạo
   `kaggle_upload/dataset-metadata.json` = `{"title": "ocr-vi-upload", "id": "<user>/ocr-vi-upload", "licenses": [{"name": "other"}]}`
   rồi `kaggle datasets create -p kaggle_upload`, lần sau dùng `kaggle datasets version -p kaggle_upload -m kvl`).
3. Mở `notebooks/kaggle_ocr_vi.ipynb` trên Kaggle, gắn dataset, chọn **GPU T4 x2**, bật **Internet**, *Save & Run All*.
   Không cần sửa notebook; trang và bản đọc lấy từ `job.json` trong dataset.
   Nếu notebook còn gắn output của lần chạy Hoan Châu Ký thì **gỡ ra**: nó tự `import` mọi `bundle*.zip` trong input.
4. Xong thì tải `bundle_vi.zip` ở tab Output về và nạp vào thư mục của Kiến Văn Lục:
   ```bash
   ocr-vi import bundle_vi.zip --workdir work/kien-van-luc
   ```

Thời gian khoảng 2 phút/trang (35 trang ≈ 1,2 giờ). Notebook tự dừng sau 11 giờ và vẫn ghi bundle; chạy tiếp thì
gắn output lần trước (hoặc tải `bundle_vi.zip` lên làm dataset) rồi chạy lại, trang đã xong được bỏ qua.

### Cách B: trên máy

```bash
ocr-vi run --pdf docs/pdf/kien_van_luc_vi.pdf --pages 39-72 --workdir work/kien-van-luc
```

Không có GPU thì chỉ chạy bản `vietocr` (khoảng 4 phút/trang), ít chính xác hơn Kaggle. Sau này `import` bundle có
đủ ba bản đọc rồi chạy lại lệnh `run` để ghép (trang đã có không đọc lại).

## 2. Review

```bash
ocr-vi export --workdir work/kien-van-luc --out out/kien-van-luc
ocr-vi review --workdir work/kien-van-luc --out out/kien-van-luc --pdf docs/pdf/kien_van_luc_vi.pdf
```

Trang mở ở http://127.0.0.1:8765/ và liệt kê **mọi** dòng bị đánh dấu nghi ngờ, kể cả trang ngoài phần của bạn.
Chỉ làm các dòng có "tr.N" nằm trong khoảng của bạn.
Sửa ô soạn rồi Enter (lưu và sang dòng tiếp); Alt+1..4 dùng nguyên một bản đọc; Ctrl+←/→ đổi dòng.
Xong thì bấm **Apply** để ghi vào `work/kien-van-luc/ocr` và bỏ cờ.

### Lưu ý bố cục Kiến Văn Lục

Bộ chia dòng (thân bài / tiêu đề / chú thích / đầu trang / số trang) được chỉnh trên Hoan Châu Ký; sách này khác ở
mấy chỗ sau. Sau khi `export`, mở `out/kien-van-luc/03_text_sach/viet.txt` xem các trang của bạn có lẫn những dòng
này vào thân bài không, có thì ghi lại số trang để báo nhóm:

- **Đầu trang ở trên cùng:** trang chẵn "KIẾN-VĂN-LỤC" + số trang, trang lẻ tên truyện + số trang
  (ví dụ "DỐC LÔI-THỦ 5"). Trang mở đầu truyện có số trang ở đáy, giữa.
- **Số trang La Mã** ở đáy các trang tựa (ix … xxiv): bộ chia dòng chỉ nhận số Ả Rập.
- **Trang bị cắt ngắn:** nhiều trang cuối truyện chỉ còn nửa trang (ví dụ 17, 24, 30, 38, 64, 70); vị trí đầu
  trang / chú thích tính theo chiều cao trang nên dễ chia sai trên các trang này.
- **Tiêu đề truyện** dạng "1. DỐC LÔI THỦ" kèm tên phụ trong ngoặc "(Dốc Đầu Sấm)".
- **Chú thích** dưới gạch ngang, đánh "(1)", "(2)", có khi chứa chữ Hán (trang 8, 15, 83): giữ chữ Hán nếu đọc được.
- Lời thoại dùng ngoặc « … ».

## 3. Nộp bài

Chỉ nộp kết quả OCR và review (`work/kien-van-luc/ocr`, `work/kien-van-luc/ocr_alt`), không nộp `out/`, PDF hay `.zip`.

**Cách 1: Pull Request (mặc định)**

```bash
git add work/kien-van-luc/ocr work/kien-van-luc/ocr_alt
git commit -m "KVL: OCR + review trang 39-72"
git push -u origin HEAD
```

Mở Pull Request vào `main`.

**Cách 2: file zip (dự phòng khi merge lỗi)**

```bash
ocr-vi bundle nop_<tên-bạn>.zip --workdir work/kien-van-luc --pages 39-72
```

Gửi file zip cho người gom. Người gom nạp lần lượt từng file rồi export:

```bash
ocr-vi import nop_<tên>.zip --workdir work/kien-van-luc
ocr-vi export --workdir work/kien-van-luc --out out/kien-van-luc
```

Khi cả ba đã nộp, văn bản cuối là `out/kien-van-luc/03_text_sach/viet.txt`.
