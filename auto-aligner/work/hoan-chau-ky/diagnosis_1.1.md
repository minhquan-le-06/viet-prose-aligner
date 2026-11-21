# Chẩn đoán lỗi auto-align tiết 1.1 (Hoan Châu Ký)

Chỉ đọc + chạy lại DP trên `04_signals.npz`; không sửa code/work. Script: scratchpad `…\scratchpad\{fit,cases,sens,g}.py`.

## 0. "Gold" thực sự có gì
- `gold.jsonl` rỗng; `1.1.json` có 21 khoá (≈10 vùng sửa tay: zh 0016–17, 0069–70, 0076–78, 0093–94, 0098–100, 0113–14, 0131–32) + 39 text-edit + 3 split, `reviewed:false`. **Chỉ ~10 vùng là sự thật đã kiểm; phần còn lại là DP thô** → không có accuracy toàn tiết, chỉ có "đồng thuận với DP".
- Tôi fit lại scorer như UI (`fit_align`, `null_pot −5`, prior mặc định) rồi chạy DP: trùng **150/158** bead của `1.1.json` (8 bead khác = chỗ người sửa). `05_align.jsonl` chỉ trùng **128/158**: pipeline chạy `cut_relief 0.5` (align_report), còn UI (`loader.py:43`) không truyền → dùng `CUT_RELIEF=1.5` (`scorer.py:28`). **Hai baseline khác nhau** (~30 bead lệch).
- Ảnh = DP thô + 10 vùng đã sửa, nên lỗi A–H phần lớn là lỗi DP thật.

## 1. Cơ chế gây lỗi (đo được)
1. **MAX_VI=8** (`align.py:13`): một câu Hán chỉ ôm ≤8 vế Việt, nhưng Việt dài ~4.5× Hán và cắt theo vế (423 vế / 147 câu). Bead 1-11 *không tồn tại* trong lưới → DP buộc cắt giữa câu.
2. **Lưới bị tỉa theo độ dài** (Gale–Church `max_d`): Hán ngắn mà Việt diễn giải dài (zh0019: 13 chữ ↔ ~170 ký tự) → bead 1-6 (vi64–69) bị loại (`(18,63,1,6)` không có trong lưới).
3. **Bias kiểu bead học tự giám sát bị méo**: `t17` (1-7) có w/sd = **−8.1** (1-7 hiếm, sd 0.11 → chuẩn hoá phình) trong khi `t18`=+0.1, `t16`=−1.2. 1-7 bị cấm ngầm (25 bead toàn sách vs 51 bead 1-8) → 1-8 "hút" thừa 1 vế.
4. **null_pot −5 ≈ ngưỡng**: bead đúng nhưng Việt ngắn hơn Hán×tỉ lệ có pot −5.4 < null → DP chọn 1-0 và dồn Việt sang câu bên cạnh (B, D).
5. **Không có đặc trưng đóng ngoặc kép**: khi câu Hán kết bằng 」, 193/215 (90%) bead có vế Việt cuối kết bằng ”; 22 bead vi phạm + 29 bead ngược lại (≈2.2% bead toàn sách) là ứng viên lỗi.
6. **Đơn điệu + MAX_ZH=1**: Việt đảo thứ tự (G) và Việt dồn nhiều câu Hán vào một câu (F, C) không biểu diễn được.

## 2. Bảng ca → nhóm nguyên nhân
Nhóm: (1) cắt/ghép/DP/tham số · (2) model/scorer · (3) OCR · (4) Việt diễn ý/đảo/thêm.

| Ca | Hán / Việt | Nhóm | Bằng chứng |
|---|---|---|---|
| A | zh0108–0111 / vi306–330 | **(1)** MAX_VI | Đúng: 0109↔309–319 (**11 vế**) → không có trong lưới. DP dời ranh giới 2 lần: 0110 nhận 317–322, 0111 nhận 323–330 (cut_mid=1 mỗi chỗ). Tổng đường auto −6.9; đường đúng biểu diễn được (1-8 + 3 null) ≈ −17.3. Ranh giới câu Việt (sent 123/124/125) đúng, chỉ DP sai. |
| B | zh0098–0100 / vi280–286 | **(2)+(1)** | Đúng: 0099↔282–283 (pot −3.26), 0100↔284–286 (−5.56, len_d2 11.8: Việt tóm lược danh sách vật phẩm, ngắn hơn Hán). Auto: 0099=1-0 (−5), 0100↔282–286 (−1.63). Tổng đúng −4.47 < auto −2.29. Đơn vị Việt đã cắt đúng (0281 kết ”., 0282 mở câu mới). Sửa được bằng null_pot −10 (§4). |
| C | zh0087, 0089 (1-0) | **(4)** | Việt gộp 3 câu Hán (0087–0089: ra lệnh nấu, cúng, bưng ra) thành "Bàn định xong đâu đấy… chủ nhà đem đồ cúng ra mời khách" (0251–0254). 1-0 là biểu diễn chấp nhận được; chỉ cần gắn nhãn, không phải lỗi. |
| D | zh0076–0078 / vi221–227 | **(2)** | Đúng: 0077↔222–223 pot **−5.37** (len_d2 3.7) < null −5 → DP chọn 1-0, 0078 nuốt 222–227 (+3.3). Không phải lỗi cắt đơn vị: 0221/0222 đã tách đúng ở dấu chấm (người dùng tạo split 0221a/b chỉ để chỉnh tay). Sửa được bằng null_pot −10. |
| E | zh0069–0070 / vi198–206 | **(2)** | Đúng: 0069↔198–199 (−0.66), 0070↔200–206 là **1-7** (−9.17, bias t17 −8.1). Auto: 0069↔198 (−1.2), 0070↔1-8 (199–206, +2.0). Hán 0069 kết 」 còn vi198 không kết ” (vi199 kết ”) → vi phạm quy tắc ngoặc. Bỏ phạt t17 + thưởng ngoặc ⇒ DP ra đúng (§4). |
| F | zh0063–0064 / vi183 | **(1)** | Một câu Việt 0183 ("Hai thầy trò rẽ xuống ven sông đi một hồi thì tới chân Ngọc Sơn") dịch **2 câu Hán**, không có dấu phẩy để cắt, MAX_ZH=1. DP: 0183↔0063 (−1.11), 0064↔184–186 (−5.47). Cần bead 2-1 hoặc cắt Việt ở "thì". |
| G | zh0017–0033 / vi46–110 | **(4)+(1)** | (i) **Đảo thứ tự**: vi58–61 (phong tặng Luật, Hoàng Định, sinh Cảnh) chứa nội dung zh0024, 0025, 0028 nhưng nằm *trước* vi62 (↔zh0018). Pot lệch hàng rất mạnh: zh24↔vi58 **+3.29** (tốt nhất trong mọi zh cho vi58), zh25↔vi59–60 **+4.13**, zh28↔vi61 +0.84. DP đơn điệu không nối được → zh0024–0028 thành 1-0 và Việt 0083+ bị kéo lệch ~6 vế đến zh0033 (zh0029 nhận 0089 thay vì 0083…). Việt không dịch zh0026–27. (ii) vi42–45 "Khổ nổi sau cơn loạn lạc…" và vi47–56 không có Hán: Việt dịch theo bản khác — 校勘記 trang 13: "底本簡約…叙事詳盡", "此前底本脫漏,現據補足". Hán OCR liền mạch (01_lines p8 idx8→9, không dòng bị bỏ) → **không phải OCR thiếu**. (iii) zh0017 cần 12 vế (46–57) > MAX_VI nên người dùng buộc dùng 1-1 + các 0-1. |
| H | zh0019–0020 / vi64–76 | **(1)** | Đúng: 0019↔64–69 (1-6) **không có trong lưới** (tỉa độ dài). Auto 0019↔64–68 (len_d2 12.3, pot −8.3), 0020 nuốt vi69 ("đã kể lại hết cho Cảnh…"), cắt giữa câu 25 (cut_mid=1). vi70 "Cảnh tạ ơn gạt lệ trở về" không có Hán (Việt thêm, nhóm 4). |

Tóm: lỗi do **DP/lưới/scorer** (1)+(2): A, B, D, E, F, H, phần lớn G. **Việt diễn ý/đảo/thêm** (4): C, G (đảo + thêm), một phần H. **OCR** (3): không ca nào trong 8 ca (dòng `drop:noise` ở p10/11/12 là catchword trùng văn bản đã có, bỏ đúng).

## 3. Số liệu
- Tiết 1.1: 147 Hán / 423 Việt. DP: 1-0 ×7, 0-1 ×11, 1-8 ×8 (chạm trần MAX_VI). Toàn sách (05_align): 1-8 = 51, 1-7 = 25, 1-0 = 69, 0-1 = 68 (1-8 có posterior TB thấp nhất, 0.78).
- Bead bị ảnh hưởng trong 8 ca ≈ 31/158 (~20%): A 3, B 2, C 2 (hợp lệ), D 2, E 2, F 2, G ≈ 16 (zh0017–0033), H 2. Theo nguyên nhân (ước lượng): trần MAX_VI/tỉa độ dài ~9; null/length 4; type-prior/ngoặc 2; đảo thứ tự ~10; hợp lệ (diễn ý) 2; MAX_ZH 2.
- `06_triage`/`llm_raw` là của lần chạy cũ (id không khớp: zh0019 1-7 ở vi63–69 so với 1-5 hiện nay). Judge chỉ nhìn từng bead, không đề xuất sửa, nên không bắt được lệch láng giềng (B, D); không dùng được làm gold.

## 4. Thử độ nhạy (DP trên pot đã fit, chỉ 1.1; ✓ = ra đúng bead người đã sửa tay)
| Cấu hình | B | D | E | Số bead đổi so với baseline |
|---|---|---|---|---|
| cut_relief 0.5 (như pipeline) | ✗ | ✗ | ✗ | 14 |
| null_pot −3 / −2 / −1 | ✗ | ✗ | ✗ | 26 / 43 / 71 |
| null_pot −7 | ✗ | ✗ | ✗ | 23 |
| null_pot −10 | ✓ | ✓ | ✗ | 28 |
| bỏ phạt t17 (+8.1) | ✗ | ✗ | ✗ | 23 |
| thưởng ngoặc ±1.5…3 + bỏ phạt t17 | ✗ | ✗ | ✓ | 9 |

→ Nới null_pot (−3…−1) không giúp mà xáo thêm. Chỉ null sâu hơn (−10) sửa B, D nhưng đổi 28 bead chưa kiểm và có nguy cơ ép khớp các 1-0 hợp lệ như C → không đổi cả bảng. Ghi chú: "bead đổi" chưa biết là sửa hay phá vì thiếu gold.

## 5. Đề xuất (xếp theo tác động/chi phí)
1. **Thống nhất baseline** (rất rẻ): lưu `merge_pen/cut_relief` vào `scorer.json`, UI đọc từ đó (hiện UI=1.5, pipeline=0.5 → ~30 bead lệch). Làm đầu tiên để mọi số đo sau có nghĩa.
2. **Đặc trưng ngoặc kép** (rẻ): `quote_agree` = Hán kết 」 ⇔ Việt kết ”, thêm vào `signals.py`; 90% bead khớp; ~50 bead toàn sách đáng nghi (~2%); sửa E và ca câu hỏi/đáp trong ngoặc.
3. **Sửa bias kiểu bead** (rẻ, làm cùng 2): bỏ one-hot `t1b` hoặc dùng prior trơn theo b; hết cấm ngầm 1-7 (−8.1).
4. **Nâng MAX_VI 8→12 và nới `max_d`** cho Hán ngắn/Việt dài (vừa; phải tính lại `04_signals` và refit, `emb.npz` có sẵn): sửa A, H, một phần G. Cần đo lại độ trễ lưới (~1.5× bead).
5. **Phát hiện đảo thứ tự trước DP** (vừa, hiệu quả nhất cho G ~10 bead): tìm cặp mutual-best ngoài band (zh24↔vi58 +3.3, zh25↔vi59–60 +4.1); nếu pot > ngưỡng và lệch band > K câu thì tách khỏi DP (liên kết phi đơn điệu, tag `swap`) rồi chạy DP phần còn lại. Việt thừa (vi42–56, vi70) tự thành 0-1; có thể đối chiếu dòng `drop:jiaokanji` (bản VHv.4199 dài hơn) để gắn nhãn "Việt thừa".
6. **Bead 2-1 / cắt Việt không dấu phẩy** (vừa; ít ca): `MAX_ZH=2` chỉ cho Hán ngắn liền kề, hoặc tách Việt ở liên từ ("thì", "rồi", "bèn") khi chênh dài (F).
7. **LLM sửa vùng** (vừa–đắt): chỉ cho cửa sổ nghi vấn (posterior thấp, ≥2 bead 1-0/0-1 sát nhau, chuỗi 1-8) đưa cả Hán+Việt cho LLM sắp lại; hiện judge nhìn từng bead nên bỏ sót lệch láng giềng. Làm sau 4–5.
8. **Null_pot theo ngữ cảnh** (rẻ, tác động nhỏ): null sâu hơn chỉ cho Hán mà hai bên đều có bead tốt (B, D); UI gợi ý "thử ghép 1-0 với Việt láng giềng".
9. **Nhãn vùng "Việt tóm lược"** (rẻ, UI/export): C — chuỗi 1-0 liền nhau trong cùng đoạn được giữ nguyên thay vì ép khớp.
10. **OCR**: không cần làm gì cho 8 ca.
