# QA đọc tay: KVL tiết 1.6–1.10 (`05_align.jsonl`, sau vòng 3 c7a4dec)

Đã đọc hết 163 bead (#98–#260 theo số dòng trong file, đếm từ 0). Chữ ghép từ `02_units.jsonl`; nghĩa Hán–Việt đối chiếu bằng đọc hiểu, không dùng posterior. Nguyên nhân tra trong `01_lines.jsonl`.
Ký hiệu: `#g [sec:k]` = dòng g trong file, bead thứ k của tiết; id viết gọn `zh0003` = `zh1.x-0003`. Loại lỗi a–f giống `qa_1.1-1.5.md`.

## Tổng hợp theo tiết

| Tiết | Bead | Gióng đúng | Bead sạch hoàn toàn | (a) gióng/ranh giới | (b) 1-0/0-1 sai | (c) chú thích/số trang/tiêu đề lọt | (d) OCR | (e) tách đơn vị | (f) |
|---|---|---|---|---|---|---|---|---|---|
| 1.6 Phạm Viên | 44 | 42 | 37 | 1 | 0 | 0 | 3 | 2 (nhẹ) | 0 |
| 1.7 Nguyễn Ất | 49 | 47 | 33 | 1 | 0 | 0 | 13 (4 nghi) | 3 (nhẹ) | 0 |
| 1.8 Nghĩa hổ | 28 | 25 | 8 | 1 | 0 | 1 | 28 (21 là "hồ") | 0 | 0 |
| 1.9 Sản dị | 12 | 12 | 9 | 0 | 0 | 0 | 3 | 0 | 0 |
| 1.10 Đào Sinh | 30 | 23 | 15 | 3 | 0 | 0 | 13 (2 bên Hán) | 0 | 1 |
| **Tổng** | **163** | **149 (91%)** | **102** | **6** | **0** | **1** | **60** | **5** | **1** |

"Gióng đúng" = tập câu Hán và câu Việt trong bead khớp nghĩa đúng ranh giới (bỏ qua lỗi chữ). Một lỗi ranh giới làm sai 2–3 bead kề nhau. (d) đếm theo từng chữ/cụm sai.

Kết luận nhanh: ở 5 tiết này các bead dài (1-7…1-11) đều gióng đúng; trần bead không còn là vấn đề. Cả 6 lỗi gióng cùng một kiểu mới (mẫu 1 dưới đây): **ranh giới bị kéo về dấu chấm câu Việt**, trong khi người dịch đã gộp/tách câu khác với câu Hán. 1-0 ở cuối 1.10 là đúng (bản Việt không dịch lời bàn).

## Mẫu lỗi lặp lại và khâu nghi gây ra

1. **Ranh giới bám dấu chấm câu Việt (align)**: cả 6 lỗi (a) đều là 1–2 vế Việt ở đầu hoặc cuối một câu Hán bị đẩy sang bead kề, và chỗ cắt sai luôn nằm ngay sau một vế Việt kết thúc bằng "." hoặc ";", còn chỗ cắt đúng lại rơi giữa câu Việt (sau dấu ","). Lý do: người dịch đã nối vế đầu câu Hán sau vào cuối câu Việt trước (hoặc ngược lại). Ví dụ:
   - 1.8 zh0006/0007: "…rồi lại xoa nắn bụng hồ, **một lát thì hồ đẻ.**" — 頃而虎産 (đầu zh0007) bị nhập vào câu Việt của zh0006.
   - 1.7 zh0030/0031: "…rồi giắt dần vàng ra Kinh-đô bán, **mỗi năm đi vài bốn lần.**" = 歲三四往 (đầu zh0031).
   - 1.10 zh0013/0014/0015: "Sinh buồn chán ra về" (惆悵而返, cuối zh0013) mở đầu câu Việt sau; "Sinh lại gần thì chính là cô gái nọ." (近之則女也, cuối zh0014) mở đầu đoạn sau.
   - Còn lại: 1.6 zh0031/0032, 1.10 zh0005/0006, 1.10 zh0027/0028.
   Căn cứ: ở cả 6 chỗ, nghĩa của vế bị đẩy khớp rõ từng chữ với câu Hán bên kia, và bead sai luôn có ranh giới ngay sau dấu kết câu Việt. Nghi tín hiệu `cut_mid` (và/hoặc độ dài) phạt mạnh việc cắt giữa câu Việt. Gợi ý: giảm trọng số `cut_mid`, hoặc cho người soát xem lại các cặp bead kề nhau mà một vế ở biên có tín hiệu hv/mt khớp với câu Hán bên kia rõ hơn.
2. **Dấu hỏi đọc thành dấu huyền (ocr-vi), còn sót sau vòng 3**: "hồ"→"hổ" **21 lần** chỉ riêng 1.8 (cùng trang lại có "Hổ/hổ" đúng 4 lần), "tiêu phu"→"tiều phu" ×3, cồng→cổng, khò→khổ, Chì→Chỉ, quân (nước)→quán, quằn quại, láng giêng→giềng, cặn kẻ→kẽ, kính cần→cẩn, thồ-nạp→thổ-nạp, hiềm trở→hiểm, cồi→cởi, cầu thà→cẩu thả. Luật vòng 2–3 chưa phủ "hồ"; không thay hết được vì "hồ" (hồ nước) là từ thật. Luật gợi ý: "hồ" ⇒ "hổ" khi có "con/hồ đực/hồ cái/hồ trán trắng/hồ nghe/họng hồ" hoặc cả tiết có 虎 bên Hán (1.8: mọi 虎 ↔ "hồ"). fix_log có dòng p45 đã sửa "đề→để" nhưng giữ "hồ", "tiêu phu", "cồng".
3. **Lỗi OCR Việt khác (ocr-vi)**: nhầm phụ âm/vần: nưng→nâng, la→ỉa ("đái ỉa"), chiều→chiếu, keo bàn→keo bẩn, hàng tượng→hàng tương (賣漿), mời ngon→mồi ngon, đầy→đẩy, công→cõng, chộn→chôn, cược→được, mỗi lái→mối lái, lên sang→lẻn sang, dây→đây, ugười→người, tiền biệt→tiễn biệt, cá→cả. Có 1 chỗ lặp từ "phê cho cho nàng" (vi1.10-0120), giống mẫu 8 ở 1.1–1.5.
4. **Rác "(I。)" lọt thành câu Hán (ocr-zh + prep)**: zh1.8-0028 = "(I。)", từ `01_lines` p39 idx1 (`role=body`, ngay dưới running head 「(見聞録)」, trên dòng `tiet` 產異). Đây là dấu chú thích "(1)" bị OCR thành dòng riêng. Luật marker của vòng 1 chỉ chạy cho phía Việt. Sửa: bỏ dòng Hán không có chữ CJK nào (chỉ có ngoặc/số/I/dấu câu).
5. **OCR Hán (ocr-zh)**: 一悟 → 一晤 (zh1.10-0006, 燈前一晤); 芙菑 → 芙蒥 (zh1.10-0016, trầu cau; bản Việt "miếng trầu"). Đây không phải lỗi giản/phồn nên không thuộc danh sách `SIMPLIFIED`.
6. **Đơn vị Việt bị cắt ở dấu phẩy giữa cụm (prep split, nhẹ)**: "lũ đồng, | bộc" (童僕), "chừng 5, | 6 ngày", "“No | rồi!”", "nói rằng: Tiên | ông chỉ dốc…". Hai ca sau là chỗ ngắt dòng có ngoặc kép/hai chấm. Không làm sai bead (cùng nằm trong một bead), chỉ làm đơn vị vụn.

## Chi tiết lỗi

### 1.6 (44 bead, #98–#141)

| Bead | Id | Hán / Việt (rút gọn) | Loại | Sửa đúng / nguyên nhân |
|---|---|---|---|---|
| #100 [1.6:3] | vi0010 | "học phép thồ-nạp" | d | "thổ-nạp" (吐納). ocr-vi. |
| #112 [1.6:15] | vi0049–0050 | "chắc lũ đồng, \| bộc mong nhớ lắm" | e (nhẹ) | 童僕 = "đồng-bộc", bị tách ở dấu phẩy. prep split. |
| #114 [1.6:17] | vi0057 | "thày cồi ra" | d | "cởi ra". ocr-vi. |
| #119 [1.6:22] | vi0072 | "khó khăn hiềm trở" | d | "hiểm trở". ocr-vi. |
| #121 [1.6:24] | vi0077–0078 | "chừng 5, \| 6 ngày" | e (nhẹ) | 五六日 bị tách ở dấu phẩy. prep split. |
| #128/#129 [1.6:31–32] | zh0031–0032; vi0103–0104 | 「…隔岸呼阮，又返攜阮手。」/ "Thấy Nguyễn không dám sang, ông trở lại cầm lấy tay Nguyễn mà dắt đi," | a | vi0103–0104 = 又返攜阮手, thuộc zh0031. Đúng: zh0031 ↔ vi0099–0104 (1-6), zh0032 阮泣曰… ↔ vi0105–0106 (1-2). align (mẫu 1). |

### 1.7 (49 bead, #142–#190)

| Bead | Id | Hán / Việt (rút gọn) | Loại | Sửa đúng / nguyên nhân |
|---|---|---|---|---|
| #142 [1.7:1] | vi0002 | "mồ côi cá cha mẹ" | d | "cả". ocr-vi. |
| #143 [1.7:2] | vi0005 | 貪吝 / "tham lam biền lận" | d (nghi) | Có lẽ "bỉ lận" (鄙吝). Cần xem ảnh. |
| #144 [1.7:3] | vi0013 | 薄田 / "ruộng áy" | d (nghi) | Có lẽ "ruộng ải/xấu". Cần xem ảnh. |
| #150 [1.7:9] | vi0041 | 嘔穢便溺 / "đái la ra… bực cửa" | d | "đái ỉa ra". ocr-vi. |
| #151 [1.7:10] | vi0042 | "Ất nưng dậy" | d | "nâng dậy". ocr-vi. |
| #153 [1.7:12] | vi0050 | "trải chiều" | d | "trải chiếu" (鋪枕席). ocr-vi. |
| #157 [1.7:16] | vi0056–0057 | "…nói rằng: “No \| rồi!" | e (nhẹ) | Tách giữa từ "No rồi" ở chỗ ngắt dòng. prep split. |
| #164/#165 [1.7:23–24] | vi0081 | 叟固命之 \| 打數柄 / "ông cụ giục mãi mới đánh vài cái," | e (nhẹ) | Một vế Việt gồm cả cuối zh0023 và đầu zh0024 (打數柄); không tách được, bead tạm chấp nhận. |
| #171/#172 [1.7:30–31] | zh0030–0031; vi0102 | 「…囊金赴都，售而歸。」「歲三四往…」/ "mỗi năm đi vài bốn lần." | a | vi0102 = 歲三四往, thuộc zh0031. Đúng: zh0030 ↔ vi0096–0101 (1-6), zh0031 ↔ vi0102–0103 (1-2). align (mẫu 1). |
| #171 [1.7:30] | vi0102 | 三四 / "vài bốn lần" | d (nghi) | Có lẽ "ba bốn lần". Cần xem ảnh. |
| #177 [1.7:36] | vi0120, 0122 | "láng giêng", "giậm gịch" | d (1 nghi) | "láng giềng"; "giậm gịch" có lẽ "rậm rịch". ocr-vi. |
| #178 [1.7:37] | vi0127 | "hỏi cặn kẻ" | d | "cặn kẽ". ocr-vi. |
| #180 [1.7:39] | vi0141–0142 | "kính cần nói rằng: Tiên \| ông chỉ dốc…" | d + e | "kính cẩn"; "Tiên ông" bị tách ở chỗ ngắt dòng, mất ngoặc kép mở. ocr-vi + prep split. |
| #188 [1.7:47] | vi0171 | 賣漿人 / "lão hàng tượng" | d | "hàng tương". ocr-vi. |
| #189 [1.7:48] | vi0172 | "đứa keo bàn" | d | "keo bẩn". ocr-vi. |

### 1.8 (28 bead, #191–#218)

| Bead | Id | Hán / Việt (rút gọn) | Loại | Sửa đúng / nguyên nhân |
|---|---|---|---|---|
| #191–#217 (21 vế) | vi0006, 0009, 0012, 0015, 0016, 0017, 0022, 0023, 0024, 0025, 0035, 0047, 0053, 0054, 0057, 0060, 0064, 0065, 0076, 0078, 0082 | 虎 / "con hồ", "hồ đực", "hồ cái" (21 lần) | d | Đổi hết thành "hổ" (trong tiết này không có "hồ" = hồ nước). ocr-vi (mẫu 2). |
| #196/#197 [1.8:6–7] | zh0006–0007; vi0023 | 「…又爲按磨虎腹。」「頃而虎産…」/ "một lát thì hồ đẻ." | a | vi0023 = 頃而虎産, thuộc zh0007. Đúng: zh0006 ↔ vi0020–0022 (1-3), zh0007 ↔ vi0023–0026 (1-4). align (mẫu 1). |
| #200 [1.8:10] | vi0035 | 若相送者 / "như tiền biệt nhau" | d | "tiễn biệt". ocr-vi. |
| #206 [1.8:16] | vi0055 | 愈探愈深 / "càng đầy vào sâu" | d | "càng đẩy vào sâu". ocr-vi. |
| #212 [1.8:22] | vi0068 | 得野味 / "Ông được mời ngon nào" | d | "mồi ngon". ocr-vi. |
| #213, #215, #217 | vi0070, 0074, 0081 | 樵 / "người tiêu phu" | d | "tiều phu" (cùng tiết có "tiều phu" đúng ở vi0042, 0061). ocr-vi. |
| #217 [1.8:27] | vi0082 | 於門外 / "ở ngoài cồng" | d | "cổng". ocr-vi. |
| #218 [1.8:28] | zh0028 (1-0) | 「(I。)」 | c | Rác: dấu chú thích "(1)" OCR thành dòng Hán riêng (p39 idx1, `role=body`). Bỏ dòng. ocr-zh + prep (mẫu 4). |

### 1.9 (12 bead, #219–#230) — gióng đúng cả 12

| Bead | Id | Hán / Việt (rút gọn) | Loại | Sửa đúng / nguyên nhân |
|---|---|---|---|---|
| #223 [1.9:5] | vi0016 | "khò quá" | d | "khổ quá". ocr-vi. |
| #225 [1.9:7] | vi0020 | 往探之 / "đến quân nước rình" | d | "quán nước". ocr-vi. |
| #227 [1.9:9] | vi0029 | 輾轉而啼 / "quần quại khóc" | d | "quằn quại". ocr-vi. |

### 1.10 (30 bead, #231–#260)

| Bead | Id | Hán / Việt (rút gọn) | Loại | Sửa đúng / nguyên nhân |
|---|---|---|---|---|
| #234 [1.10:4] | vi0017 | 往窺 / "lên sang dòm" | d | "lẻn sang dòm". ocr-vi. |
| #235/#236 [1.10:5–6] | zh0005–0006; vi0023 | 「…東鄰生也。」「累蒙青眼…」/ "đã thường được Cô chiếu cố." | a | vi0023 = 累蒙青眼, thuộc zh0006. Đúng: zh0005 ↔ vi0018–0022 (1-5), zh0006 ↔ vi0023–0025 (1-3). align (mẫu 1). |
| #235 [1.10:5] | vi0022 | "mé đông dây" | d | "đây". ocr-vi. |
| #236 [1.10:6] | zh0006 | 「願得燈前一悟」 | d | 一晤. ocr-zh. |
| #237 [1.10:7] | vi0029, 0032 | "Chì có điều…", "mới cược" | d | "Chỉ", "mới được". ocr-vi. |
| #238 [1.10:8] | vi0040 | 委媒 / "cho mỗi lái" | d | "mối lái". ocr-vi. |
| #239 [1.10:9] | vi0041 | 苟且 / "cầu thà trái lễ" | d | "cẩu thả". ocr-vi. |
| #243/#244/#245 [1.10:13–15] | zh0013–0015; vi0056, vi0060 | 「…惆悵而返。」「至村外…近之則女也。」「生呼其小字…」/ "Sinh buồn chán ra về," ; "Sinh lại gần thì chính là cô gái nọ." | a | vi0056 = 惆悵而返 (cuối zh0013); vi0060 = 近之則女也 (cuối zh0014). Đúng: zh0013 ↔ vi0050–0056 (1-7), zh0014 ↔ vi0057–0060 (1-4), zh0015 ↔ vi0061–0070 (1-10). Sai cả 3 bead. align (mẫu 1). |
| #243 [1.10:13] | vi0053 | 往拜業師 / "sang bài-môn ông Cử" | d | "bái-môn". ocr-vi. |
| #246 [1.10:16] | zh0016 | 「贈以芙菑」 | d | 芙蒥 (trầu; bản Việt "miếng trầu"). ocr-zh. |
| #251 [1.10:21] | vi0086, 0088 | 負女歸 / "công ngay về"; 藁葬 / "lạo thảo chộn ngay" | d | "cõng", "chôn". ocr-vi. |
| #257/#258 [1.10:27–28] | zh0027–0028; vi0115 | 「…乃潛發女墓，則虛棺也。」/ "thì thấy chỉ có áo quan không;" | a | vi0115 = 則虛棺也, thuộc zh0027. Đúng: zh0027 ↔ vi0108–0115 (1-8), zh0028 ↔ vi0116–0117 (1-2). align (mẫu 1). |
| #257 [1.10:27] | vi0111 | "thấy ugười giống vợ" | d | "người". ocr-vi. |
| #259 [1.10:29] | vi0120 | "phê cho cho nàng" | d | Lặp từ; "phê cho nàng". ocr-vi (lặp chỗ nối dòng). |
| #260 [1.10:30] | zh0030 (1-0) | 「蘭池漁者曰：余不奇女之再生，而奇農訟也。」 | f | **1-0 đúng**: bản Việt không dịch lời bàn này (p49 vi kết thúc ở vi0120, sau đó là số trang "30" và tiết "Ⅱ. GÁI HÓA TRAI"). Có thể đánh dấu `kind=comment` để loại khỏi tập huấn luyện. |
