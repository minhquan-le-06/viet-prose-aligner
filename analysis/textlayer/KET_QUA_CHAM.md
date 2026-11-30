# Kết quả chấm mẫu: bản review hay lớp chữ đúng hơn

Chấm đủ 111 mục VPR_01 và 124 mục VPR_03, hai cách đọc trộn ngẫu nhiên. Tỉ lệ dưới đây ước lượng theo tầng (nhóm A/B/C) trên **toàn bộ chỗ lệch**, kèm khoảng tin cậy 95%.

| | VPR_01 (662 chỗ lệch) | VPR_03 (1639 chỗ lệch) |
|---|---|---|
| Bản review đúng | 66,6% (58–75) | 90,5% |
| Lớp chữ đúng | 21,3% (14–29) | 5,2% |
| Cả hai sai | 6,3% (2–11) | 1,0% |
| Không rõ | 5,8% (2–9) | 3,3% (0–7) |
| **Bản cuối sai** (số chỗ) | **khoảng 182 (130–234)** | **khoảng 102 (27–176)** |
| So với tổng số từ | khoảng 1,0% | khoảng 0,4% |
| Đã xác nhận trong mẫu | 30 | 8 |

## Đính chính VPR_03 (2026-11-30): khớp nhầm dòng
Một số dòng **dịch thơ** bị script khớp vào dòng **phiên âm** gần giống, nên báo "lỗi" giả. OCR thô cũng khớp theo dòng nhầm đó, nên các mục này rơi vào nhóm A.
- Đối chiếu với ảnh, 7 chỗ đề xuất sửa bị bác (bản hiện tại đúng): `03-0104`, `0106`, `0108`, `0109`, `0514`, `0921`, `1500` (`0514` bị bác nhưng không do khớp nhầm). 6 chỗ thuộc mẫu chấm, đã tính lại là "review đúng" ở cột VPR_03.
- Dò tự động thấy 15 mục VPR_03 nghi khớp nhầm, 0 mục xác nhận của VPR_01. Phép dò **bỏ sót** (chỉ bắt 3/7 chỗ trên), nên mục nào ở dòng thơ của VPR_03 cũng phải xem ảnh trước khi sửa.
- Các mục mẫu còn lại chưa được kiểm lại bằng ảnh: số của VPR_03 vẫn có thể cao hơn thực tế.

## Kết luận
- **Bản review đúng hơn lớp chữ ở cả hai tác phẩm**, rõ nhất ở VPR_03.
- Bản cuối vẫn còn lỗi, VPR_01 nhiều hơn. Lớp chữ có ích để **tìm lỗi**, không dùng để thay bản review.
- VPR_01: nhiều lỗi nằm ở nhóm B (bản cuối trùng OCR thô), tức là chỗ review chưa phát hiện: 23/81 mục mẫu nhóm này sai.

## Lỗi đã xác nhận
Xem `loi_da_xac_nhan.csv` (44 dòng; 6 dòng VPR_03 đã đánh dấu `BAC_BO`). Trước khi sửa cần để ý:
- `03-0774` (`giờ` so với `ỊỊÍỜ`) được chấm "lớp chữ đúng": gần như chắc bấm nhầm, cần xem lại.
- "Cả hai sai" không có cách đọc đúng đi kèm, phải xem ảnh.
- Một số mục (vd `quyển` so với `quyền`, `để` so với `đề`) cần quyết quy ước: giữ đúng chữ in, hay sửa lỗi in.
- Vài mục là bản cuối **thiếu cụm từ** (vd `01-0297` "biết đâu mà", `01-0363`).

## Giới hạn
- Số lỗi trên là **cận dưới** cho cả bản cuối: chỗ hai bản cùng sai, đoạn không phủ và dấu câu không được đo.
- Một lượt chấm, không có người chấm thứ hai.
- Đừng chạy lại `textlayer_diff.py run` nếu còn dùng các mã mục này.
