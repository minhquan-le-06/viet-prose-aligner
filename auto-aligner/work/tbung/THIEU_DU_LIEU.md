# tbung: bài thiếu phiên âm / dịch nghĩa trong dữ liệu (26/11/2026)

"Thiếu" = có trong sách PDF nhưng không có trong `lines.jsonl`. Số trang là số in trên sách (PDF − 5).

**Tổng: 10 bài thiếu** (8 bài thiếu phiên âm, 2 bài thiếu dịch nghĩa). **Không thấy bài nào thiếu cả hai.**

## Thiếu trọn khối

| Mã | Tên bài | Trang | Thiếu |
|---|---|---|---|
| T004 | 記嚴父示訓詩 (Ký nghiêm phụ thị huấn thi) | 105 | dịch nghĩa |
| T036 | 秋夜有懷, bài 2 (Thu dạ hữu hoài, kỳ nhị) | 155–156 | dịch nghĩa |
| T061 | 樂天談道 (Lạc thiên đàm đạo) | 193 | phiên âm |
| T087 | 行年 (Hành niên) | 233 | phiên âm |

## Thiếu một phần phiên âm (dịch nghĩa của các bài này vẫn còn)

| Mã | Tên bài | Trang | Câu bị mất |
|---|---|---|---|
| T026 | 遣悶, bài 4 (Khiển muộn, kỳ tứ) | 140–141 | 2/8: câu 7–8 |
| T058 | 沁園春詞 (Thưởng xuân từ, điệu Thấm viên xuân) | 188 | 1/16: "Cái khai thái kiền khôn…" |
| T080 | 端午藥 (Đoan ngọ dược) | 221 | 6/8: câu 1–6 (vùng này trong dữ liệu chứa nhầm chữ của dịch nghĩa và dịch thơ) |
| T145 + T146 | 肅次芝峰使公韻, bài 2 (tên suy ra từ chùm bài) | 340 | 3/8: câu 6–8 |
| T153 + T154 | 肅次芝峰使公長律十韻 (Túc thứ Chi Phong sứ công trường luật thập vận) | 354 | 5/20: câu 16–20 |
| T158 + T159 | 答次海東使金羊逸士詩韻, bài 2 | 362 | 4/8: câu 5–8 |

Đính chính: trước đó tôi báo T145, T153, T158 "không mất, chỉ bị tách mã". Chỉ đúng một phần: ba bài này **vừa bị tách mã, vừa mất thật** một số câu phiên âm.

## Không mất, nhưng nhãn sai (align sẽ bỏ sót)

| Mã | Trang | Dòng | Đang gán nhãn |
|---|---|---|---|
| T012 | 119 | phiên âm "Hao tương lục nghị…" (OCR sai dấu) | `ann_vi` |
| T080 | 222 | phiên âm câu 7 | `header` |
| T085 | 230 | phiên âm "Thân tử ninh từ vương sự nan" | `header` |
| T153 + T154 | 354 | phiên âm câu 3 "Đông Tây Nam Bắc giới" | `header` |

Đây chỉ là các dòng gặp khi dò chỗ nghi thiếu, **không phải danh sách đầy đủ** các nhãn sai.

## Bài bị tách thành hai mã

| Một bài | Trang | Tình trạng sau khi ghép |
|---|---|---|
| T145 + T146 | 339–340 | thiếu một phần phiên âm |
| T151 + T152 | 348–351 | đủ |
| T153 + T154 | 352–355 | thiếu một phần phiên âm |
| T158 + T159 | 361–362 | thiếu một phần phiên âm |

## Cách kiểm và độ tin cậy
- Quét cả 155 mã (4 cặp trên được gộp lại): khớp âm Hán-Việt từng câu Hán với phiên âm; so số dòng dịch nghĩa với số câu Hán.
- Các bài trong hai bảng "thiếu" đã **đối chiếu bằng mắt với trang PDF**.
- Bị loại sau khi kiểm (dữ liệu có): cờ phiên âm ở T047, T059, T090, T133; cờ dịch nghĩa một phần ở T003, T011, T017, T055, T074, T075, T085, T099, T107, T112, T122, T148, T153.
- **Phiên âm:** phép quét có thể sót câu mất nếu một câu khác trong bài giống nó.
- **Dịch nghĩa:** chỉ bắt chắc khối mất trọn. Mất lẻ một vài dòng ở bài có lời tựa/chú thích dài có thể không lộ ra, vì bản dịch không đối được theo âm.
- Dịch thơ không nằm trong đợt quét này.
- Chưa sửa dữ liệu, chưa cắt lại hay OCR lại.

## Cập nhật 26/11: đã bổ sung
- Thêm 68 dòng đọc từ PDF vào `ocr-vi/out/tbung-vi/lines.jsonl` (`engine: manual:pdf`, `seq` giữ thứ tự), mỗi khối là một trang cắt mới (488–499) trong `ocr-vi/work/tbung-vi/vi.pdf`.
- Đổi 3 dòng phiên âm bị gán `header` thành `body`; đổi dòng đề thứ hai của T085 trong OCR Hán thành `title_zh`.
- Sửa lỗi 11 trang cắt tiếng Việt bị xếp lệch so với dòng OCR (242–244, 441–444, 470–471, 486–487).
- Còn trống: một ô dịch nghĩa ở T153 (do dóng hàng, người duyệt sửa).
- Chạy lại `ocr-vi export` sẽ ghi đè các sửa này.
