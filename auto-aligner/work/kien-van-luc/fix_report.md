# KVL fix report (sau QA tiết 1.1–1.5)

Mã: `auto-aligner/src/auto_aligner/{clean,kvl_fix,books}.py`; mọi thay đổi chữ ở `fix_log.tsv` (side, page, idx, loại, trước, sau). Không sửa `ocr-*/work`.

| Việc | Kết quả |
|---|---|
| 1. Chú thích "(n)" lọt vào thân bài | `FOOTNOTE_START` nhận "(1)", "(I)"; thêm luật khoảng cách (dòng sau khoảng trống > 1,8 bước dòng, dưới dòng có "(n)") cho trang không có số: bỏ **110** dòng `footnote_zone` (trước 0 cho KVL); còn 0 dòng thân bài mở bằng "(n)" |
| 2. Marker "(n)" giữa câu | xoá **41** marker khỏi chữ Việt |
| 3. Số trang | bỏ **11** dòng chỉ gồm số; "II" đứng riêng (2 dòng) bỏ. "10 lạng bạc" (p44) là số thật nên giữ |
| 4. Ngắt trang / phụ đề / nhãn | `para` đầu trang bỏ khi dòng cuối trang trước chưa kết câu; "(Dốc Đầu Sám)" thành title; `GIẢI NGHĨA:`, `DỊCH THÀNH LỜI VĂN:`, `NGHĨA XUÔI`, `DIỄN DỊCH`, `LỜI BÀN CỦA …`, `HỒ CÓ NGHĨA II` thành title (không gióng); bỏ cụm lặp ở nối dòng p34 (1) |
| 5. Trần bead | `signals-local --max-vi 14` (lưu vào scorer.json), embedding Kaggle `SPAN_VI=16` (`kaggle/build_kvl.py`). Bead 1-9…1-12 xuất hiện (21 bead); 1-8 từ 68 xuống 11 |
| 6. OCR Việt dấu | danh sách từ không tồn tại (9 từ) + luật ngữ cảnh đề→để, kề→kể, nồi→nổi, trồ→trổ, bề→bể, sồ→sổ, quyền→quyển (chỉ đổi dấu); **20** dòng đổi. Ca mơ hồ còn lại (bề/đề/kề… ngoài luật) chưa sửa, cần người soát |
| 7. OCR Hán | chỉ đổi 33 ký tự giản thể không mơ hồ (OpenCC s2t, danh sách `SIMPLIFIED`); không đổi biến thể in sẵn (卧 携 媪 禄 云 余 里 后 …); sửa tay `曰：一夜` → `曰：「一夜`; **20** dòng Hán đổi |

Kết quả: 2.718 vế Việt (trước 2.876), 823 câu Hán, 842 bead, posterior ≥ 0,9: 63,7% (trước 54,1%).
Phân bố: 1-2 189, 1-3 181, 1-1 112, 1-4 103, 1-5 80, 1-6 61, 1-0 39, 1-7 27, 0-1 19, 1-11 14, 1-8 11, 1-9 5, 1-12 1.
Kiểm lại: 1.1 bead #0 (1-9), #1 (1-6) đã đúng về ranh giới; #19/#20 (1.1) vẫn posterior thấp (0,45 / 0,19), để người soát. 1.5 #0 1-3, #1 1-6.
