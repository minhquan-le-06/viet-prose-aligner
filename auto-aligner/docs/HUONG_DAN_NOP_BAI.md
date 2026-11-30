# Hướng dẫn nộp bài dóng hàng Hán – Việt (bản tổng hợp, 28/11/2026)

Mã đề tài CV03. Phần chính áp dụng cho **văn xuôi** (2 cột Hán, Việt). Thơ xem mục 10.

## 0. Nguồn và thứ tự ưu tiên

Thư mục `D:\University\Sem5\IntroToNLP\Lab\Midterm\guide\` (đọc `whats_in_this_folder.txt` trước): `Guideline.pdf`, `qna.txt`, `nhanxet_aligned.txt`, `aligned.xlsx`, `example.*`, `Hướng dẫn dóng hàng - dịch âm.docx` (thơ).
Demo CV03_VPR_14: <https://drive.google.com/drive/folders/1i2O0MJ1AAu5kK0O9Oi5tz4-c9ZTGZoD7>

Khi mâu thuẫn: **nhận xét/QnA của GVHD > Guideline > demo**.
(Demo dùng `Sheet1` và header `han|vi`, không theo; dùng `DONG_HANG`, `Hán|Việt`.)

Nhãn **[nhóm]** bên dưới là quyết định của nhóm, không phải quy định của GVHD.

## 1. Cây thư mục một tác phẩm

```
CV03_VPR_NN/
├── BAO_CAO.md
├── 01_nguon/
│   ├── han/
│   └── viet/
├── 02_ocr_tho/
│   ├── han/    0001.txt 0002.txt …
│   └── viet/   0001.txt 0002.txt …
├── 03_text_sach/
│   ├── han.txt
│   └── viet.txt
└── 04_dong_hang/
    ├── VPR_NN_parallel.tsv
    └── VPR_NN_parallel.xlsx
```
Tuỳ chọn: `notes.xlsx` ghi chỗ bản dịch sai hoặc khác bản Hán (không sửa nguồn).

## 2. 01_nguon
- Giữ nguyên định dạng nguồn, không sửa nội dung. Được cắt theo phạm vi tác phẩm.
- **Hai quyển riêng:** Hán vào `han/`, Việt vào `viet/`.
- **Cùng quyển, tách khối** (đầu sách / cuối sách): cắt thành hai PDF theo khoảng trang, ghi rõ cùng một quyển gốc.
- **Xen kẽ trong cùng trang:** để cùng một PDF ở cả `han/` và `viet/` (QnA cho phép crop nếu phần Việt vẫn khớp); crop vùng ở bước OCR.
- BAO_CAO ghi khoảng trang và cách ánh xạ trang.

## 3. 02_ocr_tho
- **[nhóm]** Chỉ nộp output **sau bỏ phiếu**, đặt thẳng trong `han/`, `viet/`, không thư mục con, không output từng model.
- Tên `NNNN.txt` = số trang PDF trong 01. Kết quả máy, **không sửa tay** (QnA).
- **[nhóm]** Mọi nguồn đều OCR, kể cả PDF scan đã có sẵn lớp OCR.

## 4. 03_text_sach (text đã sửa)
Bỏ: đầu trang, chân trang, số trang, chú thích chân trang **và chú thích dịch giả lọt vào thân bài**, chỉ mục `(1)` `[1]` `*`, dòng OCR lặp, ký tự rác, bảng, tranh.
Giữ: tên riêng, niên hiệu, số, đơn vị, chính tả cũ (gạch nối), ngoặc chú năm như `(1739)`.

Dấu câu:
- **Hán:** full-width `。？！；，、：（）《》`, ngoặc kép `「」`, trong là `『』`; không có khoảng trắng.
- **Việt:** ASCII `. ? ! ; : , ( )`, ngoặc kép `“”`, trong là `‘’` (đổi `«»` và `"`); NFC; không cách trước dấu câu.
- `viet.txt`: ghép dòng đến hết câu (`. ? ! …`).

## 5. 04_dong_hang
- **TSV:** UTF-8, không header, mỗi dòng `Hán<TAB>Việt`, đúng 1 tab, không dòng trống.
- **XLSX:** sheet `DONG_HANG`, hàng 1 `Hán | Việt`, khớp TSV 1-1; không gộp ô, công thức, STT. Được thêm sheet `THONG_KE`.
- TSV và XLSX phải giống nhau.
- Tiêu đề bài/hồi (nếu có) nằm riêng một dòng.
- Kiểu dóng: 1-1, 1-n, n-1; n-m chỉ khi không tách được. Ưu tiên đơn vị nhỏ nhất đủ ý.

## 6. Ranh giới câu
- Vế Hán có dấu hết câu `。！？` thì theo Hán; không có thì theo tiếng Việt (nhận xét GVHD).
- Không cắt vế Hán giữa câu ở dấu phẩy.
- Không ngắt ở dấu `：` / `:`; phần dẫn đi cùng câu đầu của lời dẫn.
- **[nhóm]** Hán là chuẩn cứng: vế Việt kết thúc bằng `, ; :` vẫn giữ.
- Lỗi hay gặp: Hán bị tách giữa cụm (vd `水步|强壯`, `慎德皇|上`) làm ý bên Việt lệch sang cặp kế.

## 7. Ngoặc kéo qua nhiều dòng
- Giữ đúng vị trí như nguồn (mở ở câu đầu, đóng ở câu cuối), không tự thêm cặp cho từng dòng.
- **[nhóm]** Ngoặc lệch còn lại sau review: để nguyên, không mở lại bước review.

## 8. Cặp thiếu một vế
**[nhóm]** Không để ô rỗng trong 04. Nội dung nằm ở cặp bên cạnh thì **gộp**; không có bản tương ứng thì **xoá** khỏi TSV và XLSX (03 giữ nguyên, trừ khi là chú thích). Ghi số cặp đã xoá vào BAO_CAO.

## 9. BAO_CAO và tự kiểm tra
BAO_CAO cần có:
- Bảng kiểm kê: tên tài liệu, ngôn ngữ, link, tên tệp, **tổng số trang và số trang nội dung**, định dạng, phạm vi, ghi chú. PDF scan có lớp OCR vẫn ghi là "PDF Scan".
- Công cụ và quy trình.
- Số cặp, số dòng Hán, số dòng Việt.
- Kết quả tự kiểm tra.

Tiêu chí cặp đúng: cùng nội dung, không mất ý quan trọng, không thêm nội dung câu khác, tên/số/niên hiệu khớp, ranh giới hợp lý, không phải rác.
Lỗi: `OMISSION` (thiếu ý), `ADDITION` (thừa ý, chú thích), `MISSING` (thiếu vế/cặp).
Tỷ lệ lỗi = cặp lỗi / cặp được kiểm. Đạt ≤ 30%, mục tiêu ≤ 20%.
Guideline **không quy định cỡ mẫu**; nhóm đang dùng 50 cặp/tác phẩm.
Guideline mục 8: **mọi lỗi tìm thấy trong mẫu phải được sửa và rà lỗi tương tự trên toàn file.**

Script (chỉ cho văn xuôi): `D:\University\Proj\nlp-vn-prose\auto-aligner\scripts\selfcheck.py`

```powershell
python auto-aligner\scripts\selfcheck.py check <thư_mục_nộp>
```
```powershell
python auto-aligner\scripts\selfcheck.py sample <thư_mục_nộp>
```
```powershell
python auto-aligner\scripts\selfcheck.py score <thư_mục_nộp>
```
Danh sách tác phẩm nằm ở biến `WORKS` đầu file, cần sửa khi làm tác phẩm mới. Thư mục tác phẩm phải tên `CV03_<WORK>`.

## 10. Thơ (tóm tắt từ qna.txt, chưa áp dụng ở đợt này)
- Cột `Hán | Dịch âm | Dịch nghĩa | Dịch thơ`; cả tuyển tập không có loại nào thì bỏ cột; bài thiếu thì để trống ô.
- Tiêu đề mỗi bài một dòng riêng, không tính là cặp.
- Chỉ dùng bản dịch có sẵn, không tự dịch; ghi ấn bản, dịch giả, số trang.
- Ghép theo ý; không cắt ngang câu chỉ vì dấu phẩy.
- Gợi ý (không bắt buộc): Hán–âm dùng Levenshtein; Hán–nghĩa dùng BERTAlign/VecAlign; Hán–thơ dùng LLM.

## 11. Số lượng và quy tắc khác
- Nguồn ảnh/scan: ≥ 2000 cặp/người, ≥ 8000/nhóm. Nguồn text: ≥ 3000/người, ≥ 12000/nhóm.
- Tên trang cố định độ dài; không đặt tên `final`, `final2`; không để mật khẩu/cookie trong thư mục nộp.
- QnA: bản Hán không có dấu câu thì được dóng theo dấu câu tiếng Việt.

## 12. Hiện trạng
| Tác phẩm | Cặp | Tự kiểm tra (50 cặp, người chấm) |
|---|---:|---|
| VPR_01 Kiến văn lục | 780 | chờ chấm (AI chấm thử: nghi lỗi dòng 405, 482) |
| VPR_02 Hoan Châu Ký | 2204 | chờ chấm (AI chấm thử: nghi lỗi dòng 269, 1598, 1922) |
| VPR_03 (thơ) | 1213 + 205 dòng tiêu đề | mẫu 50 cặp chờ người chấm; chưa có link nguồn trong BAO_CAO |

Bản đã chỉnh: `~\Downloads\deliver_v02\` (bản gốc `auto-aligner\out\deliver\` chưa sửa; export lại từ pipeline sẽ **không** có các chỉnh sửa này).
Còn mở: 5 cặp lỗi trong mẫu chưa sửa; `selfcheck.py` chưa commit.
