# Tổng tập Văn học VN tập 2: chạy thử 4 Hán + 4 Việt mỗi quyển

PDF `Tong Tap Van Hoc Viet Nam 02.pdf` (1172 trang, bản scan không có lớp chữ). Trang dưới đây là trang PDF.

## Bản đồ
| Quyển | Việt | Hán (bản khắc) | Trang chạy thử Hán | Trang chạy thử Việt |
|---|---|---|---|---|
| Khóa hư lục | 33–153 | 764–~909 | 780, 812, 860, 884 | 61, 91, 121, 151 |
| Thượng sĩ ngữ lục | 154–~180 (chưa xác nhận điểm cuối) | ~912–935 | 916, 920, 924, 932 | 154, 158, 162, 166 |
| Thiền uyển tập anh | 556–713 | 936(tựa)–1083 | 944, 972, 996, 1036 | 571, 601, 631, 661 |
| Tam tổ thực lục | 714–752 | 1084(tựa)–1171 | 1092, 1116, 1132, 1156 | 716, 721, 735, 742 |

Mục lục ở PDF 752–759. Phần chữ in = trang PDF − 1.

## Kết quả đo (Kaggle T4 x2, kernel `lmcu000/ocr-{zh,vi}-ttvh2-run`)
- Hán: 140 chữ/trang trung bình (HCK: 551). Thiền uyển tập anh gần như không có dấu câu (0–1 dấu/trang); Khóa hư lục, Thượng sĩ, Tam tổ có 4–14 dấu/trang.
- Việt (thân + tiêu đề): Khóa 937 chữ/trang, Thượng sĩ 543, Thiền uyển 1056, Tam tổ 1568.
- HCK làm mốc: 22,8 chữ Hán/bead, 4,3 chữ Việt/chữ Hán, 2290 bead.

## Ước lượng số cặp (bead)
Từ chữ Hán: ~2.700 (2.300–3.500). Từ chữ Việt: ~3.600. Trung bình ~3.000 (2.500–3.600).
Khóa ~1.000 · Thượng sĩ ~150 · Thiền uyển ~1.450 · Tam tổ ~550.
Thấp hơn nhiều so với ước lượng thô ban đầu (6–8 nghìn) vì trang Hán chỉ ~1/4 số chữ của HCK.

## Định dạng
- Khóa hư lục, Thiền uyển, Tam tổ: Việt chỉ có tiếng Việt (văn xuôi + thơ dịch), có chú thích cuối trang: kiểu HCK.
- Thượng sĩ ngữ lục (Tuệ Trung, trang Việt 154–~180): xen kẽ Hán gõ sẵn + Phiên âm + Dịch nghĩa + Dịch thơ trong một trang: kiểu Trạng Bùng. OCR Việt đọc Hán gõ sẵn thành một dòng body, kèm vài dòng rác `ocr_fallback`.
- Thiền uyển tập anh bản Hán không có dấu câu: cần chấm câu trước khi tách đơn vị.

## Thiền uyển tập anh: OCR cả quyển (Hán 937–1083, Việt 556–713)
- Kaggle T4 x2: Hán 149 phút (`lmcu000/tuta-han-run`), Việt 4,2 giờ (`lmcu000/tuta-vi-run`).
- Công tắc `work/thien-uyen-tap-anh/book.json` = `{"profile": "woodblock"}` (cả hai bên): không tự thêm dấu, ghép chú nhỏ hai hàng, nhận tiêu đề, bỏ câu máy tả ảnh. Sách không có file này xuất như cũ.
- Hán: 1931 dòng, 865 dòng có cờ; 23 dấu câu cả quyển. Việt: 5030 dòng, 114 dòng cần xem.
- Còn tồn: trang 1028 không đọc được (mờ; `qwen` lặp vô tận, bộ cắt cột không ra khung); chấm tròn đen in sẵn chỉ có ở bài tựa 938–940 (`book.json` `"ring_pages"`: một máy thấy là đủ, chỉ ba trang này), nhưng máy chỉ đọc được 10 dấu ở 939, còn 938 và 940 không đọc được dấu nào (cờ `punct_sparse`); khoảng 40 dòng năm sinh Việt bị đọc hỏng mà không có cờ; 161 dòng kết thúc bằng `: –`.
- Cho bước gióng: Việt 556 mở đầu bằng "Lời giới thiệu" (không có bản Hán), BÀI TỰA ở 559, Quyển Thượng ở 562.
- Gói review: `ttvh2-handover/ttvh2-tuta.zip` (hướng dẫn và chia việc bên trong).
