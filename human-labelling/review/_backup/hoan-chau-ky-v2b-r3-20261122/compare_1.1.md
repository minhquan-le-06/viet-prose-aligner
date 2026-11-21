# So sánh tiết 1.1: bản trước duyệt ↔ bản đã duyệt (v2b r3)

Nguồn: `ui_section_1.1.json` (156 hàng UI trước khi duyệt) và `GET /api/section?sec=1.1` (151 hàng, chỉ đọc) ↔ `review/hoan-chau-ky-v2b/1.1.json` (log 34 thao tác, người duyệt `semic`, 21/11 17:12–17:22). Tiết **chưa** bấm «đã duyệt» (`reviewed=false`).

## Số liệu

| Mục | Trước | Sau |
|---|---|---|
| Số hàng | 156 | 151 |
| Hàng khoá (`done`) | 15 | 34 |
| Hàng `human` (cần xem) | 50 | 27 |
| Hàng 0-1 / 1-0 | 9 / 7 | 4 / 5 (cả 9 đều là rác) |
| Hàng rác | 0 | 10 |
| Nhãn lỗi (`t`), «Việt tóm lược» (`x`) | 0 | 0 |
| Hàng giữ nguyên id Hán/Việt | – | 146/156 |

Chữ Hán: không đổi (2965 ký tự, y hệt). Chữ Việt: không sửa chữ nào, chỉ **xoá** một đoạn 91 ký tự («Khổ nổi sau cơn loạn lạc, … không được cấy trồng.») và dịch chuyển đoạn giữa các hàng.

Phân loại 34 thao tác trong `log`:

| Loại | Op | Số lần | Ghi chú |
|---|---|---|---|
| Sửa chữ Việt (gõ lại ô, Enter; `flow=false`) | `edit` | 12 | 11 lần dời đoạn giữa câu qua ranh giới hai hàng, 1 lần xoá đoạn thừa. Không lần nào là sửa lỗi OCR |
| Dời ranh giới (Shift+←/→, một đơn vị Việt) | `move` | 9 | toàn bộ ở hàng «Khổ nổi…»/«Luật nhân đó…»; sau đó bỏ cách này, chuyển sang gộp + xoá |
| Gộp (`m`) | `merge` | 1 | gộp 4 hàng 0-1 «Khổ nổi…» vào hàng 因結屋於山下 |
| Rác (`Delete`) | `junk` | 12 | 10 hàng rác thực tế (hàng 90 bật rồi tắt; 1 lần bật hàng 1-2 Việt rỗng) |
| Tách (`s`) | `split` | 0 | không dùng |
| Nhãn lỗi / tóm lược | – | 0 | không dùng |

(Lưu ý: 15 hàng khoá «trước» là kết quả migrate từ bản duyệt cũ, không phải do người mẫu duyệt lần này; vì vậy `edits` trong file có 84 mục.)

## Từng nhóm thay đổi (trước → sau)

### G1
- trước: [0-1]  || Cuối đời cụ như thế nào,
- trước: [1-2] 晚年不記，葬處不詳。 || không thấy ghi chép. Nơi an táng cũng không rõ.
+ sau: [1-3] 晚年不記，葬處不詳。 || Cuối đời cụ như thế nào, không thấy ghi chép. Nơi an táng cũng không rõ.
### G2
- trước: [0-1]  || Khổ nổi sau cơn loạn lạc,
- trước: [0-1]  || lại xẩy ra mất mùa,
- trước: [0-1]  || phương dân đói kém,
- trước: [0-1]  || hàng nghìn dặm ruộng nương không được cấy trồng.
- trước: [1-1] 因結屋於山下。 || Luật nhân đó dựng túp nhà dưới chân Rú Nguộc để ở.
+ sau: [1-5] 因結屋於山下。 || Luật nhân đó dựng túp nhà dưới chân Rú Nguộc để ở.    
### G3
- trước: [1-0] 只聽得家主傳餐，令以糯米半勺，黑豆一斗煮飯。 || 
- trước: [1-4] 又烹割鷄觜一半既熟，盛以竹編盤，拜告祖先嘗。 || Bàn định xong đâu đấy, gia đình người thợ cày cứ thế mà làm. Sau khi cúng gia tiên, chủ nhà đem đồ cúng ra mời khách.
+ sau: [1-2] 只聽得家主傳餐，令以糯米半勺，黑豆一斗煮飯。 || Bàn định xong đâu đấy, gia đình người thợ cày cứ thế mà làm.
+ sau: [1-2 J] 又烹割鷄觜一半既熟，盛以竹編盤，拜告祖先嘗。 ||  
### G4
- trước: [1-0] 禮畢，後捧出廬外間撫起老翁父子，始以進食。 || 
+ sau: [1-1] 禮畢，後捧出廬外間撫起老翁父子，始以進食。 || Sau khi cúng gia tiên, chủ nhà đem đồ cúng ra mời khách.

### G5. Rác hàng loạt (10 hàng đổi cờ, không đổi nội dung)

Việt (0-1, có `swap`): «Năm mất không thấy ghi (chỉ biết về sau, …»; «Đến khoảng niên hiệu Hoàng Định (1601 1619),»; «lại được phong làm Á quận công).»; «Ông sinh được một người con trai lớn tên là Cảnh.»
Hán (1-0): 至後世子孫有大功於國…演福侯。 (swap), 弘定年間，復加贈亞郡公。 (swap), 其父考景呂蒙贈肇先侯。, 人皆謂此地之鍾靈云。, 所生一男，諱灝。 (swap)
Hàng thứ 10: 又烹割鷄觜一半既熟… (G3). Tất cả đánh `Delete`.

## Chữ nghi lỗi OCR đọc thẳng từ văn bản (chưa đối chiếu ảnh)

| Đơn vị | Chữ hiện tại | Nghi | Căn cứ |
|---|---|---|---|
| vi1.1-0065 | «chuyện **hồ** vừa mai táng Luật» | «hổ» (mất dấu hỏi) | Hán 具以虎葬語之: 虎 = hổ |
| vi1.1-0417 | «Cả **thầy** chín người» | «thảy» | Hán 凡九人焉 |
| vi1.1-0059 | «(1601 1619)» | thiếu dấu gạch «1601–1619» | – |
| vi1.1-0328 | «ông cụ **gắn** ghi vào lòng» | không chắc («khắc ghi»?) | Hán 牢記在心; cần xem ảnh |

Người mẫu chưa sửa các chỗ này vì chưa làm bước rà OCR cho 1.1.
