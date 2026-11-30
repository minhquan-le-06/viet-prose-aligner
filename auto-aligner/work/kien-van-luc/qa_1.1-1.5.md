# QA đọc tay: KVL tiết 1.1–1.5 (`05_align.jsonl`)

Đọc toàn bộ 99 bead (#0–#98 theo dòng file, đếm từ 0), ghép chữ từ `02_units.jsonl`, đối chiếu nghĩa Hán–Việt bằng đọc hiểu; không dùng posterior. Nguyên nhân tra trong `01_lines.jsonl` (`role`, `reason`, `para`) và `src/auto_aligner/clean.py`.
Ký hiệu: `#g [sec:k]` = dòng g trong file, bead thứ k của tiết; id viết gọn `zh0003` = `zh1.x-0003`.

## Tổng hợp theo tiết

| Tiết | Bead | Gióng đúng | Bead sạch hoàn toàn | (a) gióng/ranh giới | (b) 1-0/0-1 sai | (c) chú thích/số trang/tiêu đề lọt | (d) OCR | (e) tách đơn vị | (f) |
|---|---|---|---|---|---|---|---|---|---|
| 1.1 | 22 | 18 | 13 | 2 | 1 | 4 | 6 | 2 (nhẹ) | 0 |
| 1.2 | 21 | 21 | 10 | 0 | 0 | 2 | 15 | 2 (nhẹ) | 0 |
| 1.3 | 13 | 13 | 4 | 0 | 0 | 3 | 8 | 1 | 0 |
| 1.4 | 16 | 16 | 11 | 0 | 0 | 0 | 5 | 1 (nhẹ) | 1 |
| 1.5 | 27 | 21 | 14 | 4 | 0 | 0 | 10 | 1 | 1 |
| **Tổng** | **99** | **89 (90%)** | **52** | **6** | **1** | **9** | **44** | **7** | **2** |

"Gióng đúng" = tập câu Hán và câu Việt trong bead khớp nghĩa đúng ranh giới (bỏ qua lỗi chữ). Một lỗi ranh giới làm sai cả 2 bead kề nhau. Đếm (d) theo từng chữ/cụm sai.

Kết luận nhanh: thuật toán gióng (align) chủ yếu đúng; 1-1 không có lỗi nào trong 5 tiết này. Lỗi gióng còn lại đều cùng một kiểu: **phần đầu/cuối câu Hán dài bị đẩy sang bead kề bên** (vế Việt mở đầu câu Hán sau bị gán vào bead trước, hoặc vế đuôi tách thành 0-1). Phần lớn lỗi nằm ở dữ liệu đầu vào (OCR Việt, lọc chú thích).

## Mẫu lỗi lặp lại và khâu nghi gây ra

1. **Dấu hỏi đọc thành dấu huyền (ocr-vi)**: bề→bể (≥8 lần), đề→để (≥6), kề/kè→kể, sồ→sổ, nồi→nổi, trồ→trổ, khầu→khẩu, Căm→Cầm, cời→cởi, quyền→quyển, iắm→lắm. Lỗi có hệ thống của mô hình OCR Việt; nên có bước sửa hậu kỳ (từ điển/LM) hoặc ít nhất là danh sách thay thế `bề→bể, đề→để` theo ngữ cảnh.
2. **Chú thích cuối trang lọt vào thân bài Việt (prep `clean.py` + ocr-vi)**: trang 24, 27, 28. ocr-vi gán `kind=body` cho dòng chú thích và khoảng cách < `FOOTNOTE_GAP` (25px), nên `_vi_footnote_zones` không bắt. Ở p24 OCR còn dính "(1)" vào cuối dòng thân bài ("…hôm đó. (1)"); ở p28 mất luôn "(1)". Các trang khác có `kind=footnote` thì lọc tốt. Cách sửa: thêm luật dự phòng "dòng bắt đầu bằng `(\d)`/`(I)` sau khi câu thân bài đã kết thúc ở cuối trang ⇒ mở vùng chú thích", và luật "trang cuối của tiết: các dòng sau dòng có `(n)` trùng số dấu chú thích trong trang".
3. **Dấu chú thích "(1)", "(I)", "(3)" còn nằm trong câu Việt** (vi1.1-0054, vi1.2-0027, vi1.3-0032, vi1.3-0041): prep chưa xóa marker trong thân bài. Nên xóa `\s?\((\d|I)\)` trong text đơn vị Việt.
4. **Số trang ở đầu trang** ("5" p24 dòng 1, `role=body`, `para=True`): clean.py chỉ bỏ `page_no` khi ocr-vi gán `kind=page_no`; dòng chỉ gồm 1–3 chữ số ở đầu/cuối trang cần luật riêng cho phía Việt.
5. **Tiêu đề phụ / "LỜI BÀN" lọt vào thân bài**: "(Dốc Đầu Sám)" (p22 dòng 1, ngay dưới dòng `tiet`) và "LỜI BÀN của LAN-TRÌ NGU-GIẢ" (p26 dòng 1). Prep chỉ nhận dòng `tiet`, không nhận phụ đề trong ngoặc và tiêu đề "LỜI BÀN". Với LỜI BÀN thì về nghĩa nó tương ứng "蘭池漁者曰" nên có thể giữ, nhưng nên tách thành đơn vị riêng/đánh dấu `kind=heading`.
6. **Chữ Hán giản thể (ocr-zh)**: chỉ có ở 1.3 (zh0003–0005: 觅丛见狞恶骇妇无归), tập trung trong 3 câu liền nhau, có lẽ là 1 vùng ảnh OCR theo kiểu khác. Đổi sang phồn thể bằng OpenCC `s2t`, giới hạn vào các chữ này.
7. **Ngắt trang giữa câu làm cắt đơn vị Việt (ocr-vi export `para`)**: dòng đầu trang mới hay có `para=True` dù câu chưa hết (p24 "5 nồi lên", p33 dòng 13 "chỗ tôi trọ…"), nên prep tách thành đơn vị mới ("Đây với" | "chỗ tôi trọ…"). Gộp lại khi dòng trước không kết thúc bằng dấu câu kết.
8. **Dòng OCR lặp ở ranh giới dòng** (p34 dòng 5–6 "…nhà cửa nào cả." / "nào cả. Mới…"): ocr-vi nhân đôi cụm từ ở chỗ nối dòng. Cần bước loại bỏ trùng lặp khi nối dòng.
9. **Lỗi gióng = câu Hán dài nuốt/đẩy vế đầu-cuối** (align): 1.1 #0/#1, #19/#20; 1.5 #73–#75, #80–#82. Đều ở câu Hán ≥40 chữ, bên Việt tách 8+ vế. Có vẻ giới hạn kiểu bead tối đa 1-8 buộc phải cắt: zh1.1-0001 cần 10 vế Việt, zh1.5-0004 cần 8, zh1.5-0010 cần 10 ⇒ **trần 1-8 là nguyên nhân trực tiếp** (cả sách không có bead nào quá 1-8, và 68/843 bead = 8% nằm đúng ở trần 1-8, nên lỗi này nhiều khả năng lặp ở các tiết khác; `max_vi` trong `signals.build`/`align.bead_types`). Nên nâng trần lên 1-12 hoặc gộp vế Việt ngắn (cắt ở dấu phẩy) trước khi gióng.
10. Para của phía Việt lệch nhiều (1.4 toàn `p0`, 1.5 nhảy p3→p9 trong một đoạn): do ocr-vi export `para` theo dòng ngoặc kép/đầu trang. Không làm sai bead ở 5 tiết này, nhưng làm feature para kém tin cậy.

## Chi tiết lỗi

### 1.1 (22 bead, #0–#21)

| Bead | Id | Hán / Việt (rút gọn) | Loại | Sửa đúng / nguyên nhân |
|---|---|---|---|---|
| #0 [1.1:1] | vi0001 | "(Dốc Đầu Sám)" | c | Phụ đề dưới tên truyện "I. DỐC LÔI THỦ" (p22 dòng 1, role body). Bỏ khỏi thân bài. Đúng chữ là "Đầu Sấm" (chú thích (2) p22). Khâu: prep (chỉ nhận dòng `tiet`). |
| #0/#1 [1.1:1–2] | zh0001; vi0009–0010 | 「…昏霧冥黑，不知路徑，匍匐共憩於榕樹下」/ "trông không rõ đường lối nữa, ngồi co-ro nghỉ ở dưới gốc đa." | a | vi0009–0010 thuộc zh0001, không thuộc zh0002. Đúng: zh0001 ↔ vi0002–0010 (1-9), zh0002 ↔ vi0011–0016 (1-6). Khâu: align (trần 1-8). |
| #5 [1.1:6] | vi0030 | "tuổi chừng trên dư ýi ba mươi" | d | "trên dưới ba mươi". ocr-vi. |
| #8 [1.1:9] | zh0009 | 「且戒之曰：一夜如有所見，但寐無譁。」 | d | 「一夜」→「「夜」: dấu mở ngoặc 「 bị OCR thành 一 (thiếu ngoặc mở, ngoặc đóng thừa). ocr-zh. |
| #8 [1.1:9] | vi0038 | "Ăn xorg sai người…" | d | "Ăn xong". ocr-vi. |
| #12 [1.1:13] | vi0054 | "Làm sồ Hoạnh-tử (I) mãi…" | c+d | Bỏ dấu chú thích "(I)"; "sồ"→"sổ". prep (chưa xóa marker) + ocr-vi. |
| #15 [1.1:16] | vi0060 | 「顧見屋側卧人」/ "nằm ở trái nhà" | d (nghi) | 屋側 = "chái nhà"; "trái" có lẽ OCR sai "chái". Cần xem ảnh. |
| #15/#16 | zh0016–0017 | 「何處來？｜得無漏吾言。」 | e (nhẹ) | Câu Hán bị cắt ở "？" giữa ngoặc kép; bead vẫn khớp (vi0062 / vi0063) nên không hại. prep split. |
| #19/#20 [1.1:20–21] | zh0020; vi0078 (0-1) | 「…芭蕉雨下，葉如禾結，驚駭而歸。」/ "Hai người sợ hãi lần đi về." | a+b | 0-1 sai: "sợ hãi lần đi về" = 驚駭而歸, cuối zh0020. Đúng: zh0020 ↔ vi0070–0078 (1-9), bỏ bead 0-1. Khâu: align (trần 1-8). |
| #21 [1.1:22] | vi0080 | "5 nồi lên như ong," | c+d | "5" là số trang đầu trang p24 (dòng 1 `role=body`, `para=True`) bị dính vào câu; "nồi"→"nổi". Vì `para=True` nên câu "Năm sau trộm cướp | nổi lên như ong" bị cắt làm 2 đơn vị và 2 đoạn (e). prep + ocr-vi. |
| #21 [1.1:22] | vi0083 | "tỉnh Đông và tỉnh Bắc (1)" | c | Bỏ "(1)". |
| #21 [1.1:22] | vi0085–0086 | "(1) Hải-Dương tên nôm là tỉnh Đông, Kinh-Bắc tên nôm là tỉnh Bắc." | c | Chú thích cuối trang p24 dòng 4–6 (OCR dính "(1)" vào cuối dòng thân bài, `kind` body, không có gap) lọt vào thân bài. Bỏ đi. Đúng: zh0021 ↔ vi0079–0084 (1-6). prep `_vi_footnote_zones` + ocr-vi. |

Còn lại đúng: #2–#4, #6, #7, #9–#11, #13, #14, #16–#18 (zh0012 "見一丈夫，峩冠絳袍" ↔ "trượng-phu đội mũ cao, mặc áo bào đỏ" khớp; zh0015 "海陽京北…西南清化" khớp).

### 1.2 (21 bead, #22–#42): gióng đúng cả 21

| Bead | Id | Hán / Việt | Loại | Sửa / nguyên nhân |
|---|---|---|---|---|
| #23 [1.2:2] | vi0005 | "ba vị công-chúa chúa nhảy xuống bề tuận tiết" | d | Bỏ "chúa" lặp; "bề"→"bể". ocr-vi. |
| #24 [1.2:3] | vi0009–0010 | 「寺僧睹其衣服異而收葬」/ "thấy các thầy mặc…", "mới vứt lên chôn" | d | "các thây" (xác), "vớt lên". ocr-vi. |
| #25 [1.2:4] | vi0011–0012 | "linh thiêng iắm", "liệt vào tự điền" | d | "lắm", "tự điển" (列在祀典). ocr-vi. |
| #26–#27 | zh0005/zh0006 | 「…匠殊拙。｜今海神造宫…」 | e (nhẹ) | Cắt câu Hán trong ngoặc kép; bead vẫn khớp. |
| #27 [1.2:6] | vi0019, vi0021 | "thần Bề", "chạm trồ" | d | "thần Bể", "chạm trổ". |
| #29 [1.2:8] | vi0024 | "Vài hộm sau" | d | "hôm". |
| #29 [1.2:8] | vi0027 | "hơn một tuần (3)" | c | Bỏ marker "(3)" (p25 dòng 19). prep. |
| #29 [1.2:8] | vi0029 | "đề đúng vị trí… không sai tắc nào" | d | "để", "tấc" (不失尺寸). |
| #31 [1.2:10] | vi0033 | "LỜI BÀN của LAN-TRÌ NGU-GIẢ" | c | Tiêu đề (p26 dòng 1). Về nghĩa ứng với "蘭池漁者曰" nên bead không sai, nhưng nên đánh dấu là tiêu đề. prep. vi0037–0038 "bề"→"bể". |
| #33 [1.2:12] | vi0042 | "không nõ chép… sóng bè" | d | "nỡ", "sóng bể". |
| #34 [1.2:13] | vi0044 | "truyện khầu-truyền" | d | "khẩu-truyền". zh0013–0016 cắt trong ngoặc 「…」 (e nhẹ, bead vẫn đúng). vi0050 "bề"→"bể". |
| #39 [1.2:18] | vi0054, vi0057 | "nghc tin biến lớn ở Nhại-Sơn", "hết hy vọug" | d | "nghe", "Nhai-Sơn", "hy vọng". |
| #41 [1.2:20] | vi0059 | "Hoặc giả thầy Thái-Hậu có trôi lại" | d | "thây". |
| #42 [1.2:21] | vi0064 | "các Công bà nhà quê kề sai lạc" | d | "các ông bà", "kể". |

Đúng không lỗi: #22, #26, #28, #30, #32, #35–#38, #40. (vi0036 "vỗ bụng" cho 撫膺 là cách dịch, không phải lỗi gióng.)

### 1.3 (13 bead, #43–#55): gióng đúng cả 13

| Bead | Id | Hán / Việt | Loại | Sửa / nguyên nhân |
|---|---|---|---|---|
| #43 [1.3:1] | vi0003 | "ngoảnh lưng vào sườn núi đề ở" | d | "để ở". |
| #45 [1.3:3] | zh0003 | 「搜觅，至一丛莽，见其妻…牙甲狞恶」 | d | Giản thể: 觅→覓, 丛→叢, 见→見, 狞恶→獰惡. ocr-zh. |
| #45 [1.3:3] | zh0003 | 「其大如桶」/ "to bằng cái hoành nhà" | d (nghi) | Bản Việt dịch "hoành nhà" (= 桁); nhiều khả năng nguyên bản là 「其大如桁」, OCR thành 桶. Cần xem ảnh. |
| #45 [1.3:3] | vi0010 | "nanh vầy" | d | "nanh vẩy" (牙甲). |
| #46 [1.3:4] | zh0004 | 「夫骇愕而返」 | d | 骇→駭. |
| #47 [1.3:5] | zh0005 | 「妇竟无恙而归」 | d | 妇→婦, 无→無, 归→歸. |
| #49 [1.3:7] | vi0015, vi0022 | "kề hết sự đã thấy", "bị nó làm ầu" | d | "kể"; "làm ầu" nghi là "làm nhục/làm càn" (遂爲所輕薄), xem ảnh. |
| #50 [1.3:8] | vi0023 | "nói sợ anh giận nên phải giấu." | d (nghi) | "nói" thừa/OCR sai (có lẽ "nhưng" hoặc "vì"). |
| #52 [1.3:10] | vi0032 | "như lần trước (1)." | c | Bỏ "(1)". |
| #54 [1.3:12] | vi0037–0039 | "Thằng bé không có gì khác cả, chỉ" / "(1) Như lần trước nghĩa là vẫn thấy rắn là chàng trai đẹp cưỡng hiếp." / "da đen như quét sơn thôi." | c+e | Chú thích cuối trang p27 dòng 24–25 (`role=body`, `para=True`) chèn giữa câu. Bỏ vi0038, gộp vi0037+vi0039 thành "…chỉ da đen như quét sơn thôi." Đúng: zh0012 ↔ vi0034–0037(+0039). prep + ocr-vi. |
| #55 [1.3:13] | vi0041 | "huyện Lâm-Thao (I) là Nguyễn-Quyền kè cho nghe" | c+d | Bỏ "(I)", "kể". |
| #55 [1.3:13] | vi0045–0046 | "Lâm-Thao thuộc tỉnh Phú-Thọ Bắc-Việt, sau đổi là phủ-" | c | Chú thích p28 dòng 6 (OCR mất "(1)", cụt cuối trang). Bỏ. Đúng: zh0013 ↔ vi0040–0044 (1-5). |

Đúng không lỗi: #44, #48, #51, #53.

### 1.4 (16 bead, #56–#71): gióng đúng cả 16

| Bead | Id | Hán / Việt | Loại | Sửa / nguyên nhân |
|---|---|---|---|---|
| #56 [1.4:1] | vi0003 | "thuê thuyền vượt bề" | d | "bể". |
| #57 [1.4:2] | vi0006 | "Trên núi cỏ cày sầm-uặt" | d | "cỏ cây sầm-uất". |
| #58 [1.4:3] | vi0011–0012 | "cả lũ rủ nhau cầm sào, | gậy rẽ qua…" | e (nhẹ) | Cắt vế giữa liệt kê "sào, gậy" (持篙挺); bead vẫn đúng. prep (cắt ở mọi dấu phẩy). |
| #64 [1.4:9] | vi0028 | "bèn cời thắt lưng" | d | "cởi". |
| #66 [1.4:11] | vi0040–0041 | "…đưa cho Lộc và bào:", "Căm cành này mà đi" | d | "bảo", "Cầm". |
| #68/#69 | vi0051 | "mới bơi thuyền đến đỗ ở đây," | f | Câu dịch thêm (không có chữ Hán tương ứng trực tiếp), là cầu nối sang 「此處去舊泊…」 zh0014. Để ở #68 chấp nhận được; về nghĩa gần zh0014 hơn. Không cần sửa. |

Đúng không lỗi: #59–#63, #65, #67, #70, #71 (zh0015 「得無異物耶」 ↔ "Anh đã hóa ma rồi chăng?" khớp). Toàn bộ vi 1.4 có `para=0` (mất ngắt đoạn, ocr-vi export).

### 1.5 (27 bead, #72–#98)

| Bead | Id | Hán / Việt | Loại | Sửa / nguyên nhân |
|---|---|---|---|---|
| #73 [1.5:2] | vi0006 | "bỡn cợt khội hài" | d | "khôi hài". |
| #73/#74 [1.5:2–3] | zh0002/zh0003; vi0010–0011 | "Một hôm kỳ sát hạch đầu tháng, làm văn ở trên thềm trường," | a | = 「一日朔課，於堂上做文」 đầu zh0003. Đúng: zh0002 ↔ vi0004–0009 (1-6). |
| #74/#75 [1.5:3–4] | zh0003/zh0004; vi0015–0019 | "Lúc ấy Quỳnh còn đương vắt trán… mượn quyền xem… tứ văn đã đầy-đủ," | a | = 「瓊方苦思索，驚嘆其敏，借觀全稿，則文思贍麗」 đầu zh0004. Đúng: zh0003 ↔ vi0010–0014 (1-5); zh0004 ↔ vi0015–0027 (1-13). Khâu: align (trần 1-8 + bị đẩy dây chuyền từ #73). |
| #74 [1.5:3] | vi0014 | "đã xong quyền rồi" | d | "quyển" (cả vi0018, vi0041 "không nộp quyền"). |
| #75 [1.5:4] | zh0004 | 「皆已思不能及者」 | d (nghi) | Đúng nghĩa phải là 「皆己思不能及者」 (己 = mình). ocr-zh hoặc nguyên bản. |
| #80/#81 [1.5:9–10] | zh0009/zh0010; vi0046–0047 | "Gặp nhau vui mừng lắm, dắt tay nhau cùng đi," | a | = 「相見歡甚，握手同行」 đầu zh0010. Đúng: zh0009 ↔ vi0042–0045 (1-4). |
| #81/#82 [1.5:10–11] | zh0010/zh0011; vi0056–0058 | "không có vật gì khác nữa, cả đến nghiên, bút, sách vở cũng không," | a | = 「竟無別物，亦無筆硯書籍」 cuối zh0010. Đúng: zh0010 ↔ vi0046–0058 (1-13); zh0011 ↔ vi0059–0062 (1-4). |
| #82 [1.5:11] | vi0062 | "cái nghề chạm trò tỉ-mi ấy" | d | "chạm trổ tỉ-mỉ". |
| #84 [1.5:13] | vi0070 | "đề mong được mắt Bá.Nhạc" | d | "để", "Bá-Nhạc". (zh0013 「欲唱素陽」 khớp chú thích (3) p32 "dục xướng tố dương", không phải lỗi.) |
| #86 [1.5:15] | vi0074 | "hai mún canh rau" | d | "món". |
| #90 [1.5:19] | vi0085–0086 | "Đây với" / "chỗ tôi trọ ở Kinh gần nhau thôi mà." | e | Câu bị cắt ở ngắt trang p33→p33 dòng 13 `para=True`. Gộp thành một đơn vị. ocr-vi export `para`. |
| #91 [1.5:20] | vi0090 | "món lộ phi này" | d | "lộ phí". |
| #93 [1.5:22] | vi0100 | "nào cả." | d | Trùng lặp: OCR p34 dòng 5 kết "…nhà cửa nào cả." và dòng 6 lặp "nào cả." Bỏ vi0100; đúng zh0022 ↔ vi0096–0099 (1-4). ocr-vi. |
| #97 [1.5:26] | vi0110 | "tiêu một vài đồng tiền đề mua rượu" | d | "để". |
| #72–#98 | vi para | p0…p9 nhảy theo dòng ngoặc kép/đầu trang | f | ocr-vi export `para` không đáng tin; không gây sai bead ở đây. |

Đúng không lỗi: #72, #76–#78, #83, #85, #87–#89, #92, #94–#96, #98.

## Gợi ý ưu tiên sửa
1. align: nâng trần kiểu bead (1-8 → 1-12+) hoặc gộp vế Việt ngắn trước khi gióng; đã sửa được hết 6 lỗi (a)/(b) trong 5 tiết này.
2. prep `clean.py` phía Việt: luật dự phòng cho chú thích không có `kind=footnote` (dòng bắt đầu "(n)" ở cuối trang), xóa marker "(n)/(I)" trong thân bài, bỏ dòng chỉ chứa số trang, bỏ phụ đề "(…)" ngay sau dòng `tiet`.
3. Gộp đơn vị Việt qua ngắt trang khi dòng trước chưa kết câu; khử trùng lặp chỗ nối dòng.
4. Hậu kỳ OCR Việt cho lỗi hỏi→huyền (bề/đề/kề…); OpenCC s2t có giới hạn cho phía Hán.
