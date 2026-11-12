# OCR Hán: dấu câu, marker, ranh giới câu — số đo và đề xuất (2026-11-11)

Mục tiêu của team: không cần đúng từng chữ; cần đúng dấu câu, bỏ sạch số chú thích, giữ đúng thứ tự và
ranh giới câu. Sách: `Hoan Châu Ký_han.pdf`, đo trên PDF pp.8–12 (第一回 第一節), render 200 dpi.

## Lỗi của OCR hiện tại trên pp.8–9 (PP-OCR cột + HunyuanOCR từng cột), so với ảnh

| Loại | Chỗ sai |
|---|---|
| Số chú thích thành chữ | `等社三口，` `處四，` `煎湯五，`; lần chạy mới còn ra `【一】` `[二]` |
| Thiếu `。` | sau `立業` (hết đoạn) |
| Ngoặc sai dạng | `﹂` thay cho `」` (một lần) |
| Chú nhỏ trong dòng | 3 chỗ đọc liền như thân bài: `阮景强初祖`, `俗號虎爲老翁`, `景呂` |
| Thứ tự cột/câu | đúng hết |

Bản "đã sửa" cũ (`TOOL_OCR_vs_CORRECTED.tsv`) đặt `。` của `立業。` ở đầu dòng sau; bản chuẩn mới
`eval/ref/ref_han8.txt`, `ref_han9.txt` đã đặt đúng. Bản chuẩn chỉ chuẩn về dấu, không chuẩn về chữ.

## Kết quả trên pp.8–9 (có bản chuẩn: 171 dấu, 53 ranh giới câu)

Chạy Kaggle T4 x2, kernel riêng tư `lmcu000/ocr-zh-run`, chấm bằng `eval/eval_zh.py`.

| Cấu hình | F1 dấu câu | thừa / thiếu | ranh giới câu | marker sót | giây/trang |
|---|---|---|---|---|---|
| A `cols`: Hunyuan từng cột | 0.979 | 3 / 4 | 52/53 | 1 | 51 |
| B `hpage`: Hunyuan nguyên vùng thân bài | 0.970 | 1 / 9 | 53/53 | 0 | 34 |
| C `qwen`: Qwen3-VL-8B nguyên trang | 0.977 | 4 / 4 | 53/53 | 0 | 76 |
| A + hậu xử lí | **1.000** | 0 / 0 | 53/53 | 0 | 51 |
| A + B + C bỏ phiếu | 0.994 | 1 / 1 | 53/53 | 0 | 161 |
| A + B + C bỏ phiếu + hậu xử lí | **1.000** | 0 / 0 | 53/53 | 0 | 161 |

Giây/trang là tổng thời gian GPU; A và B chạy 2 tiến trình (mỗi GPU một) nên thời gian thực bằng một nửa.
Cả phiên 5 trang mất 16 phút, trong đó khoảng 5,5 phút cài đặt và tải model.

Hậu xử lí được viết sau khi đã biết lỗi của hai trang này, nên 1.000 ở đây không phải số đo độc lập.

## Kiểm tra trên trang chưa dùng để viết luật: pp.10–12

Chưa có bản chuẩn cho ba trang này. Đã soát bằng mắt trên ảnh 12 chỗ mà A + hậu xử lí và Qwen đọc khác nhau
(hoặc luật hậu xử lí có can thiệp):

| Cấu hình | sai trong 12 chỗ |
|---|---|
| A + hậu xử lí | 4, đều ở p.11: `『` thay `「` (2 cặp), mất `「` ở cuối cột và `」` thành `『`, `；` thay `，` |
| A + B + hậu xử lí | 4 (hai reader lệch nhau thì giữ A) |
| A + C + hậu xử lí | 4 (như trên) |
| A + B + C + hậu xử lí | **0** |

- Không chỗ nào trong 4 lỗi của A làm sai ranh giới câu (`。！？`), nhưng ngoặc lệch làm sai phạm vi lời thoại.
- Qwen tự đọc sai 3 chỗ ở p.10 (thêm `」`/`「` thừa) và bỏ hẳn hai đoạn thơ ở p.12; khi bỏ phiếu thì A và B thắng.
- Một lỗi do chính hậu xử lí: `又曰：` bị đọc thành `又曰·`, luật hết đoạn thêm `。` phía sau. Đã sửa (dấu chấm giữa
  ở cuối đoạn đổi thành `：`, gắn cờ `punct_fixed`).
- Marker `〔六〕` (p.10) và `〔七〕` (p.12) đều được bỏ. Thứ tự cột đúng ở cả đoạn thơ thụt đầu của p.10 và p.12.
- 12 chỗ này là những chỗ hai reader lệch nhau; chỗ cả hai cùng sai giống nhau thì chưa được soát.

## Điều chưa giải quyết

- **Chú nhỏ trong dòng**: không reader nào đánh dấu, kể cả Qwen đã được dặn trong prompt (0/3). Chữ vẫn nằm đúng
  vị trí. Muốn đánh dấu cần dựa vào ảnh (cỡ chữ nhỏ hơn trong cột), chưa làm.
- **Chữ**: xem mục "Sửa chữ" bên dưới.
- **Số marker**: luật dựa vào dãy tăng dần 一, 二, 三… trong mỗi 回. Một số thật đứng ngay trước dấu câu và trùng
  đúng số kế tiếp sẽ bị xóa nhầm (có cờ `marker_removed` để soát). Chưa gặp trong 5 trang.
- Mới đo 5 trang của một cuốn. Cần bản chuẩn dấu câu cho thêm khoảng 5 trang rải trong sách (có thơ, có 校記 cuối
  回) trước khi chạy cả 103 trang.

## Sửa chữ (thêm 2026-11-11)

Cách làm: gióng ký tự ba reader, coi dị thể là cùng một chữ (so bằng dạng giản thể của OpenCC, chỉ để so sánh; chữ
ghi ra vẫn là chữ của A). Hai reader cùng đọc khác A thì thay chữ của A. Sau đó áp bảng thay chữ theo sách
(`glossary/hoan_chau_ky.tsv`) cho chữ mà mọi reader đều sai.

Lỗi chữ trên pp.8–9 (881 chữ, không tính dị thể), dấu câu vẫn F1 1.000 ở mọi cấu hình:

| Cấu hình | chữ sai | ghi chú |
|---|---|---|
| A + hậu xử lí | 13 (1,48 %) | 11 lần tên `灝`, `昌` thay `呂`, `攪` thay `攬` |
| ba reader, chỉ bỏ phiếu dấu câu | 13 (1,48 %) | như trên |
| ba reader, bỏ phiếu cả chữ | 12 (1,36 %) | sửa `昌→呂`; 8 lần tên bị đổi từ chữ sai này sang chữ sai khác (`瀕`) |
| A + hậu xử lí + bảng thay chữ | 2 (0,23 %) | |
| ba reader + bảng thay chữ | **1 (0,11 %)** | còn `攪`: A và Qwen cùng đọc sai, không có cờ |

- Bỏ phiếu chỉ sửa được 1 trong 13 lỗi. 11 lỗi là tên `灝`: ảnh scan chỉ khoảng 120 dpi, không reader nào đọc
  ra, và chính tôi cũng không phân biệt được nét trên ảnh; `灝` là theo quyết định của team. Phần lớn mức giảm lỗi
  đến từ bảng thay chữ chứ không phải từ bỏ phiếu.
- Bản chuẩn chỉ được soát chữ ở 13 chỗ có reader đọc khác (đã đổi `攪乾坤` thành `攬乾坤` theo ảnh, chắc vừa phải).
  Chỗ cả ba reader và bản cũ cùng sai thì chưa ai xem, nên các tỉ lệ trên là cận dưới.
- Trước đây cờ `ocr_disagree` dính 43 trong ~84 cột vì dị thể; nay cờ chữ còn lại rất ít (xem dưới).

pp.10–12 (chưa có bản chuẩn), soát bằng mắt mọi cờ chữ không phải tên:

| Chỗ | Cờ | Ảnh |
|---|---|---|
| p.10 `目→日` | `char_voted` | `日`, sửa đúng |
| p.12 `稟`, B đọc `稾`, C đọc `墓` | `char_disagree` | `稾`: A sai, giữ A và chờ người soát |
| p.12 `帥`, B đọc `帜` | `char_disagree` | không rõ (giống `岫`), cần người soát |
| p.11 dòng chỉ có `曾` | `char_extra` | dấu chìm PDG, không phải chữ của sách |

Danh sách soát của 5 trang: 31 trong 99 dòng, gồm 7 dòng chỉ có cờ dấu câu, 21 dòng chỉ có cờ chữ, 3 dòng có cả
hai. Trong 24 dòng có cờ chữ, 19 dòng chỉ là tên `灝` được thay theo bảng.

Giới hạn:
- Bảng thay chữ đổi mọi `瀕 瀦 瀡 瀾 瀲 瀬` thành `灝`. `瀾` và `瀕` là chữ có thật; nếu sách dùng chúng ở nghĩa
  khác thì sẽ bị đổi nhầm (có cờ `char_glossary`). Chưa gặp trong 5 trang.
- So dị thể bằng dạng giản thể gộp cả vài chữ khác nhau thật (發/髮); lỗi kiểu đó sẽ không được phát hiện.
- Hai reader cùng sai giống nhau sẽ thắng A dù A đúng. Chưa gặp ngoài trường hợp tên.

## Đề xuất pipeline

1. Render 200 dpi → PP-OCRv6 det (CPU) → `layout_zh`: cột phải sang trái, loại đầu trang / số trang / dấu PDG,
   nhận đầu đoạn theo độ thụt.
2. Ba reader: A Hunyuan từng cột (khung dòng), B Hunyuan nguyên vùng thân bài, C Qwen3-VL nguyên trang.
3. `post_zh.strip_page_markers` trên A theo thứ tự trang (đếm marker không phụ thuộc reader khác).
4. `vote_zh`: gióng ký tự; bỏ phiếu chữ (dị thể coi như giống nhau), rồi bỏ phiếu dấu câu theo từng khe; cần 2
   trong 3 mới đổi, hòa thì giữ A và gắn cờ.
5. `post_zh.post_page`: `。` ở cuối đoạn, kiểm cân ngoặc. Sau đó áp bảng thay chữ của sách (`--glossary`).
6. `ocr-zh export` → `lines.jsonl` (cùng hợp đồng với `ocr-vi`, thêm `para` và `edits`) và `review_flags.tsv` có
   cột `type` (`punct` / `char` / `both`) và cột `edits` ghi chữ gốc, chữ mới và vị trí.

Cả sách 103 trang: khoảng 103 × (25 + 17 + 76) giây ≈ 3,4 giờ trên T4 x2, vừa một phiên Kaggle.
Nếu cần tiết kiệm GPU: chỉ A + hậu xử lí đã đủ cho ranh giới câu trên 5 trang đo được; B và C thêm vào để sửa
ngoặc (`「」『』`) và cho cờ tranh chấp. Chỉ thêm một trong hai thì không sửa được gì, vì 2 phiếu lệch nhau luôn giữ A.
