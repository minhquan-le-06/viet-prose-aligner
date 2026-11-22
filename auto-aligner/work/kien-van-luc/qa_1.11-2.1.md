> **DANG DỞ**: session K2 bị dừng giữa chừng (phạm vi đổi chỉ còn K1). Phần dưới chỉ là những gì đã ghi kịp.

# QA đọc tay: KVL tiết 1.11–2.1 (`05_align.jsonl`, commit c7a4dec)

Đọc toàn bộ bead của 1.11, 1.12, 1.13, 2.1 (#261–#421 theo dòng file, đếm từ 0), ghép chữ từ `02_units.jsonl`, đối chiếu nghĩa Hán–Việt bằng đọc hiểu; MT chỉ tham khảo, không dùng posterior. Nguyên nhân tra trong `01_lines.jsonl` (`role`, `reason`, `para`).
Ký hiệu: `#g [sec:k]` = dòng g trong file, bead thứ k của tiết; id viết gọn `zh0003` = `zh<tiết>-0003`.

(ĐANG GHI — bảng tổng hợp và mẫu lỗi ở cuối khi đọc xong)

## Chi tiết lỗi

### 1.11 (13 bead, #261–#273)

Bản Việt (p50) **không dịch phần lời bàn** 「客有問蘭池釣叟曰…余婦人也。」 (zh0009–0013): sau "mỗi con một nửa." là chú thích rồi số trang 31, sang p51 là tiết 12. Vậy zh0009–0013 đều 1-0 là đúng. Nhưng align kéo 2 bead nội dung xuống cuối, lệch ranh giới từ zh0006 trở đi:

| Bead | Id | Hán / Việt (rút gọn) | Loại | Sửa đúng / nguyên nhân |
|---|---|---|---|---|
| #266–#268 [1.11:6–8] | zh0006–0008; vi0022–0024 | 「相争不決，以質於官。」/ "…không giải quyết: \| được ai phải ai trái," ; 「官催張至，鬚眉男子也。」 1-0 ; 「問知其故…」/ "mới đem nhau lên quan…" | a+b | vi0024 "mới đem nhau lên quan nhờ phân xử" = 以質於官 ⇒ zh0006 ↔ vi0022–0024 (1-3). zh0007 không được 1-0. Khâu: align. |
| #272 [1.11:12] | zh0012; vi0025 | 「客亦大笑曰：然則君獨爲男子耶？」/ "Quan đòi Trương đến thì đúng là một vị đàn ông mày râu" | a | vi0025 = zh0007 (官催張至，鬚眉男子也). zh0012 phải 1-0. Khâu: align (phần lời bàn không dịch, align nhét vế Việt vào). |
| #273 [1.11:13] | zh0013; vi0026–0028 | 「蘭池搔首曰：余婦人也。」/ "Quan hỏi lão mới rõ duyên cớ, bèn chia gia-sản làm đòi, mỗi con một nửa." | a | vi0026–0028 = zh0008 (問知其故，乃分產而兩之). zh0013 phải 1-0. Đúng: zh0007↔vi0025 (1-1), zh0008↔vi0026–0028 (1-3), zh0009–0013 1-0. |
| #266 [1.11:6] | vi0022/0023 | "không giải quyết: \| được ai phải ai trái" | d+e | Dấu ":" thừa do OCR (p50 dòng 14) làm cắt đơn vị giữa cụm "không giải quyết được ai phải ai trái". ocr-vi → prep split. |
| #261 [1.11:1] | vi0003, vi0005 | "lấy người cùng là Nguyễn-X", "để được một đứa con trai" | d | "cùng làng" (同邑); "đẻ được" (生一男子). ocr-vi (p50 dòng 2–3, gốc OCR đã sai, không phải luật đề→để). |
| #273 [1.11:13] | vi0027 | "chia gia-sản làm đòi" | d | "làm đôi". ocr-vi. |

Còn lại đúng: #261–#265, #269–#271 (1-0 đúng vì không có bản dịch).
