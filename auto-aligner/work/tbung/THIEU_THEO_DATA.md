# tbung: mã bài thiếu phiên âm / dịch nghĩa, CHỈ XÉT DATA (26/11/2026)

Xét từng `item_id` đúng như trong `lines.jsonl` (ocr-zh và ocr-vi): không đối chiếu PDF, không gộp mã. Số trang = `source_page` − 5.

**14 mã:** 4 thiếu cả hai, 8 chỉ thiếu phiên âm, 2 chỉ thiếu dịch nghĩa.

✗ = không có dòng nào cho bài này; n/m = thiếu n trên m câu Hán của mã; ✓ = không phát hiện thiếu.

## Thiếu cả phiên âm và dịch nghĩa (4)

| Mã | Tên bài | Trang | Phiên âm | Dịch nghĩa | Ghi chú theo data |
|---|---|---|---|---|---|
| T145 | (mã không có tên) | 339–340 | 1/6 (câu 6) | ✗ | dịch nghĩa nằm ở T146 |
| T151 | 贈安南使臣排律十韻 | 348–349 | ✗ (4 dòng rỗng) | ✗ | nội dung nằm ở T152 |
| T153 | 肅次芝峰使公長律十韻 | 352–353 | ✗ (chỉ có đề) | ✗ | nội dung nằm ở T154 |
| T158 | 其二 | 361–362 | 1/4 (câu 4) | ✗ | câu 4 và dịch nghĩa nằm ở T159 |

## Chỉ thiếu phiên âm (8)

| Mã | Tên bài | Trang | Phiên âm | Ghi chú theo data |
|---|---|---|---|---|
| T026 | 其四 (遣悶) | 140–142 | 2/8 (câu 7–8) | |
| T058 | 沁園春詞 | 186–189 | 1/16 (câu 4) | |
| T061 | 其二 (樂天談道) | 193–194 | ✗ | |
| T080 | 端午藥 | 221–222 | 6/8 (câu 1–6) | phần `pa` chứa chữ của dịch nghĩa, dịch thơ |
| T087 | 行年 | 233–234 | ✗ | |
| T146 | (nửa sau của bài ở T145) | 340 | ✗ (2/2) | có dòng `pa` nhưng là câu 1–2 của bài, không phải câu của mã này |
| T154 | (nửa sau của bài ở T153) | 353–356 | 5/16 (câu 12–16) | |
| T159 | (nửa sau của bài ở T158) | 362 | ✗ (4/4) | có dòng `pa` nhưng là câu 1–4 của bài |

## Chỉ thiếu dịch nghĩa (2)

| Mã | Tên bài | Trang | Dịch nghĩa |
|---|---|---|---|
| T004 | 記嚴父示訓詩 | 104–105 | ✗ (chỉ có đề) |
| T036 | 其二 (秋夜有懷) | 154–155 | ✗ |

## Cách xét
- Phiên âm: mỗi câu Hán (`poem_zh`) phải khớp âm Hán-Việt (≥ 60% số chữ, đúng thứ tự) với một hoặc hai dòng liền nhau ở phần `pa` **cùng mã**, bất kể nhãn `kind`.
- Không tính là thiếu: T012, T047, T059, T090, T133 (dòng có trong data, chỉ OCR sai dấu hoặc lệch âm); T085 (dòng bị cờ là đề bài gán nhầm `poem_zh`).
- Dịch nghĩa: chỉ bắt chắc trường hợp không có khối; mất lẻ vài dòng có thể không phát hiện được. Dịch thơ không xét.
- Tên trong ngoặc ở cột "Tên bài" lấy từ chùm bài, để dễ tra.

Bản có đối chiếu PDF và gộp mã tách: `THIEU_DU_LIEU.md`.
