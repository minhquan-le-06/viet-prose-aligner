# QA KVL — tổng hợp (tiết 1.1–1.10, một phần 1.11)

Nguồn: `qa_1.1-1.5.md` (đọc trước vòng 3, các lỗi ở đó phần lớn đã sửa trong c1dee4d/f0e9aed/c7a4dec), `qa_1.6-1.10.md` (đọc sau vòng 3, 163 bead), `qa_1.11-2.1.md` (**dang dở**, chỉ có 1.11). Phần còn lại của sách (1.12–2.22) chưa đọc máy, để người review trên UI.
Số liệu theo đọc nội dung, không dùng posterior. Số `#g` = dòng trong `05_align.jsonl` hiện tại (c7a4dec).

| Khối | Bead | Gióng đúng | Bead sạch hoàn toàn |
|---|---|---|---|
| 1.1–1.5 (trước vòng 3) | 99 | 89 | 52 |
| 1.6–1.10 (sau vòng 3) | 163 | 149 (91%) | 102 |
| 1.11 (dang dở) | 13 | 9 | — |

## 1. Lỗi hệ thống còn lại theo khâu

### signals / scorer / align
- **A1. Ranh giới bám dấu kết câu Việt** (6 lỗi ở 1.6–1.10 + lỗi đã biết 1.5): người dịch nối vế đầu câu Hán sau vào cuối câu Việt trước (hoặc ngược lại); align cắt ở "."/";" của bản Việt thay vì giữa câu Việt. Ví dụ: zh1.8-0006/0007 ("…một lát thì hồ đẻ." = 頃而虎産), zh1.7-0030/0031 ("mỗi năm đi vài bốn lần." = 歲三四往), zh1.10-0013/0014/0015, zh1.6-0031/0032, zh1.10-0005/0006, zh1.10-0027/0028, zh1.5-0010/0011.
  Căn cứ code: `signals.py:229` `cut_mid` = số đầu span Việt rơi giữa câu; `scorer.hanfirst_prior` cộng lại `cut_relief` (mặc định 1.5) để bù trọng số học được. `fix_report.md` vòng 3 đã thử cut_relief 1.5/0.75/0 (chỉ giảm), không đổi gì với các lỗi lúc đó. Hướng còn lại chưa thử là **tăng** relief.
- **A2. Lời bàn Hán không có bản dịch kéo lệch ranh giới**: 1.11 bản Việt bỏ phần 「客有問蘭池釣叟曰…」 (zh0009–0013), nhưng align không để chúng 1-0 liền nhau mà rải vế Việt xuống cuối ⇒ sai zh0006–0008 và zh0012–0013 (4 bead). 1.10 cuối (zh0030 1-0) cũng là lời bàn không dịch, lần này align làm đúng. Đây là mẫu lặp lại được (bản dịch KVL hay bỏ lời bàn) nên có thể còn ở các tiết sau.

### prep / clean / segment
- **P1. Dấu chú thích Hán "(I。)" lọt thành câu Hán**: zh1.8-0028, từ `01_lines` p39 idx1. `clean.py:33` `ZH_PAGE_NO` chỉ bắt số Hán 〇一二…, `INLINE_MARK`/`FOOTNOTE_PAREN` chỉ dùng phía Việt ⇒ chữ Latin "I" trong ngoặc Hán không bị lọc.
- **P2. Đơn vị Việt bị cắt ở dấu phẩy/hai chấm giữa cụm** (nhẹ, không làm sai bead): "lũ đồng, | bộc", "chừng 5, | 6 ngày", "không giải quyết: | được ai phải ai trái" (vi1.11-0022/0023, dấu ":" do OCR).
- **P3. Lặp cụm ở chỗ nối dòng**: "phê cho cho nàng" (vi1.10-0120), cùng kiểu với p34 ở 1.1–1.5.

### ocr-vi
- **V1. Hỏi→huyền còn sót sau vòng 3**: "hồ"→"hổ" ×21 ở 1.8 (cả tiết có 虎 bên Hán), "tiêu phu"→"tiều phu" ×3 (chiều ngược: OCR mất dấu huyền), cồng→cổng, khò→khổ, Chì→Chỉ, kính cần→cẩn, thồ-nạp→thổ-nạp, hiềm trở→hiểm, cồi→cởi, cầu thà→cẩu thả, cặn kẻ→kẽ, láng giêng→giềng.
- **V2. Nhầm phụ âm/vần lẻ**: nưng→nâng, chiều→chiếu, keo bàn→keo bẩn, mời ngon→mồi ngon, đầy→đẩy, cược→được, lên sang→lẻn sang, ugười→người, tiền biệt→tiễn biệt, "cùng là"→cùng làng, "để được"→đẻ được, "làm đòi"→làm đôi… (đọc từng chỗ trong file qa của khối).

### ocr-zh
- **Z1. Nhầm chữ gần hình (không phải giản thể)**: 一悟→一晤 (zh1.10-0006), 芙菑→芙蒥 (zh1.10-0016). Ít, sửa tay.

## 2. Đề xuất chỉnh hệ thống (xếp theo ưu tiên)

1. **Lời bàn không dịch ⇒ khoá 1-0 (A2)**. `clean.py` (phía Hán): gắn cờ `comment=True` cho các đơn vị từ câu mở lời bàn (`蘭池…曰`, `客有問蘭池…`) đến hết tiết; nếu tiết đó phía Việt không có nhãn "LỜI BÀN" (đã có `VI_LABEL`), thì `align.py` đẩy cả khối này ra 1-0 trước khi chạy HMM (hoặc đặt null_pot rất cao chỉ cho các đơn vị đó). Kỳ vọng: sửa 4 bead ở 1.11, ngăn lặp lại ở các tiết sau bỏ lời bàn. Rủi ro HCK: thấp, HCK không có mẫu `蘭池`; cờ gắn theo regex riêng của KVL. Cần pytest + so sánh align HC trước/sau.
2. **Thử tăng `cut_relief` (A1)**: chạy `align --cut-relief 2.5` và `3.0` (cùng `--type-prior smooth`), diff `05_align.jsonl` với hiện tại, đọc tay các bead đổi (7 cặp ở trên là danh sách kiểm). Nếu sửa được mà không phá bead dài 1-7…1-11 đúng ở 1.6–1.10 thì lưu vào `scorer.json` riêng KVL. Rủi ro HCK: không có nếu chỉ lưu trong scorer.json KVL; nếu đổi mặc định `CUT_RELIEF` trong `scorer.py` thì phải align lại HC và đọc diff. Rủi ro KVL: cắt giữa câu Việt nhiều hơn ở chỗ không cần (bead 1-1 bị tách ra 2-1/1-2 sai), nên phải đọc diff chứ không xem số liệu.
3. **Lọc dòng Hán không có chữ CJK (P1)**: `clean.py` phía Hán, bỏ dòng body chỉ gồm ngoặc/số/chữ Latin/dấu câu (vd regex `^[\s()（）\dIl。.、，]+$`). Sửa zh1.8-0028. Rủi ro HCK: rất thấp (HC không có dòng Hán toàn ký tự Latin); kiểm số đơn vị Hán HC không đổi.
4. **Sửa hỏi→huyền theo ngữ cảnh, mở rộng bảng của vòng 2–3 (V1)**: thêm luật "hồ→hổ khi tiết có 虎 bên Hán và cụm con/đực/cái/trán trắng/họng hồ", và các cặp cố định ít mơ hồ: cồng→cổng, khò→khổ, kính cần→kính cẩn, thồ-nạp→thổ-nạp, hiềm trở→hiểm trở, cầu thà→cẩu thả, láng giêng→láng giềng, tiêu phu→tiều phu (theo cụm 2 chữ, không thay chữ đơn). Ghi vào `fix_log.tsv` như các vòng trước. Rủi ro HCK: luật đặt trong bảng riêng KVL, không ảnh hưởng.
5. **Khử lặp từ ở chỗ nối dòng (P3)** và **không tách đơn vị Việt ở ","/":" khi vế sau bắt đầu bằng chữ thường và ngắn ≤3 âm tiết (P2)**: ưu tiên thấp, không làm sai bead; rủi ro HCK trung bình (luật tách câu dùng chung) ⇒ chỉ làm nếu kèm align lại HC + đọc diff.
6. **OCR Hán lẻ (Z1)** và **V2**: sửa tay trong UI, không đáng viết luật.

## 3. Bead lỗi gióng lẻ cho người soát (chưa sửa)

| Bead | Id | Ghi chú |
|---|---|---|
| 1.5 zh0010/zh0011 | zh1.5-0010 nuốt "Quỳnh lấy làm lạ, hỏi," của zh0011 | A1 |
| #128/#129 [1.6:31–32] | zh1.6-0031–0032; vi0103–0104 | A1 |
| #171/#172 [1.7:30–31] | zh1.7-0030–0031; vi0102 | A1 |
| #196/#197 [1.8:6–7] | zh1.8-0006–0007; vi0023 | A1 |
| #218 [1.8:28] | zh1.8-0028 "(I。)" 1-0 | P1, xoá đơn vị |
| #235/#236 [1.10:5–6] | zh1.10-0005–0006; vi0023 | A1 |
| #243–#245 [1.10:13–15] | zh1.10-0013–0015; vi0056, vi0060 | A1 |
| #257/#258 [1.10:27–28] | zh1.10-0027–0028; vi0115 | A1 |
| #266–#268, #272, #273 [1.11] | zh1.11-0006–0008, 0012, 0013; vi0022–0028 | A2: đúng là zh0006↔vi0022–0024, zh0007↔vi0025, zh0008↔vi0026–0028, zh0009–0013 1-0 |

Lỗi chữ (OCR Việt/Hán) từng chỗ: xem bảng chi tiết trong `qa_1.6-1.10.md` và `qa_1.11-2.1.md`.
