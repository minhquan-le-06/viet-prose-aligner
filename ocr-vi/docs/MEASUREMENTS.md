# Giảm lỗi OCR tiếng Việt — hậu xử lý và model thay thế (2026-11-11)

Thân bài Việt, bỏ chú thích và số trang. pp.7–9 = 1108 từ (trang dùng để chỉnh luật); pp.10–11 = 846 từ (trang kiểm tra, không dùng để chỉnh).
`work/hva.sqlite` và `src/hva/` không bị sửa. Mọi thứ nằm ở `work/bench/vi_post/` (script, bản tham chiếu, kernel Kaggle, output của 3 model).

**Độ tin cậy:** bản tham chiếu là bản Claude đọc ảnh 130 dpi, người dùng đã duyệt. 31 chỗ nghi ngờ đã soi lại trên ảnh 300 dpi (`work/bench/vi_post/REF_SUSPECTS.md`); sửa 1 chỗ p.8 "Kỳ tị" → "Kỷ tị" (người dùng xác nhận), số liệu pp.7–9 dưới đây đã chấm lại sau khi sửa.

## Kết quả

Cột: WER / lỗi hoa-thường / lỗi dấu / ngoặc cong đúng / lỗi ranh giới câu (thiếu hoặc thừa `. ? !`).

| Cấu hình | pp.7–9 | pp.10–11 |
|---|---|---|
| Tool hiện tại (VietOCR) | 3.88 % / 15 / 26 / 0 của 12 / 21 của 55 | 5.20 % / 13 / 31 / 0 của 23 / 9 của 52 |
| A. VietOCR + hậu xử lý ghép engine (CPU) | 1.62 % / 1 / 15 / 12 / 4 | 2.48 % / 1 / 20 / 21 / 3 |
| B. HunyuanOCR, cắt vùng thân bài | 1.90 % / 0 / 21 / 6 / 0 | 1.65 % / 0 / 13 / 8 / 0 |
| B'. B + đổi ngoặc thẳng sang cong | 1.90 % / 0 / 21 / 12 / 0 | 1.65 % / 0 / 13 / 23 / 0 |
| C. Qwen3-VL-8B, nguyên trang | 2.08 % / 0 / 22 / 12 / 0 | 4.26 % / 0 / 19 / 23 / 0 (bỏ sót dòng cuối p.10, 14 từ) |
| D. Vintern-1B-v3_5 (tốt nhất trong 3 chế độ) | 18.5 % | 17.4 % |
| **E. Bỏ phiếu B' + A + C theo từng từ** | **0.72 % / 0 / 8 / 12 / 0** | **0.83 % / 0 / 6 / 23 / 0** |

## Hậu xử lý A (script `post.py`, bước 1–4)
1. Bỏ phiếu dấu giữa 3 lần đọc VietOCR (nguyên dòng, cắt 2, cắt 3).
2. Chữ hoa lấy từ vgg_seq2seq và PP-OCRv6 rec (VietOCR viết thường cả dòng).
3. Dấu câu và ngoặc kép lấy từ PP-OCRv6 rec, đổi sang “ ”; bỏ ký hiệu chú thích bị đọc thành `?`, `"`, số.
4. Âm tiết kết thúc p/t/c/ch không dấu → dấu nặng (Thoat → Thoạt).

Bước XLM-R chọn giữa các phương án engine: thêm 3 từ đúng trên pp.7–9, chậm, không đưa vào mặc định. XLM-R sửa tự do: 3 đúng 3 sai, bỏ.
Chi phí: khoảng 3 phút/trang trên CPU (gấp 4–5 lần hiện tại).

## Ba model trên Kaggle (T4 x2, kernel riêng tư `lmcu000/hva-ocr-vi-bench`, dataset `lmcu000/hva-ocr-vi-pages`)
Mỗi model chạy 3 chế độ: nguyên trang, cắt vùng thân bài, từng dòng (hộp dòng của PP-OCR).
- **HunyuanOCR (1B):** tốt nhất ở chế độ cắt vùng thân bài, 23–53 s/trang. Hoa/thường và ranh giới câu không sai chỗ nào. Từng dòng kém hơn (4.15 % / 3.66 %). Nguyên trang 300 dpi: chép cả chú thích và hết bộ nhớ GPU ở p.10.
- **Qwen3-VL-8B:** nguyên trang 2.08 % / 4.26 %, ngoặc cong đúng hết, ~70 s/trang; có lần bỏ sót dòng cuối trang. Từng dòng hỏng (thêm ~270 từ thừa).
- **Vintern-1B-v3_5:** không dùng được cho trang sách: ngữ cảnh 1700 token nên cắt cụt/lặp ở nguyên trang (mất ~200 từ, p.10 sinh 1250 từ thừa), từng dòng 18–39 %. Phải ghim transformers 4.45.2 mới nạp được.

Lỗi dấu của Hunyuan, Qwen và VietOCR phần lớn không trùng nhau, nên bỏ phiếu (E) giảm mạnh. Lỗi cả hai VLM cùng mắc là do đoán theo nghĩa quen: ngước → ngược, biếu → biểu, vơ → vợ, hẩm → hầm, nhiễu → nhiều, điếm → điểm.

## Đề xuất
1. Engine Việt mới = HunyuanOCR trên vùng thân bài (đã có sẵn trong tool cho bên Hán) + đổi ngoặc cong.
2. Chạy thêm A (CPU) và Qwen3-VL-8B (Kaggle) làm bản đọc thứ hai và thứ ba; bỏ phiếu theo từ (E, script `ens.py`).
3. Từ nào Hunyuan và A khác nhau thì gắn cờ cho người soát: 62 / 1983 từ (3.1 %) trên 5 trang.
4. Nếu không muốn phụ thuộc Kaggle: chỉ dùng A (1.5–2.5 % WER, vẫn sửa được hoa/thường, ngoặc kép, phần lớn ranh giới câu).

Ước lượng cho cả sách (~129 trang Việt): Hunyuan ~1.5 giờ, Qwen ~2.5 giờ trên T4.

## Chưa làm
- Chưa tích hợp vào `src/hva/`. Hunyuan chế độ vùng thân bài không cho hộp từng dòng, nên giao diện soát sẽ cần ghép lại văn bản với hộp dòng của PP-OCR.
- Chưa đo trên trang có bố cục khác (đầu hồi, trang nhiều thơ) ngoài p.10.
- Chưa thử Tesseract `vie`, PaddleOCR-VL, dots.ocr.

## Cập nhật: pipeline đã xây và chạy thử trên Kaggle (2026-11-11)
- Code: `src/hva/ocr/vi_readers.py`, `vi_post.py`, `vi_vote.py`; engine `vi_ensemble` trong `config.yaml`; notebook `notebooks/kaggle_ocr_vi.ipynb`. Bản độc lập: `D:/University/Proj/nlp-vn-prose/ocr-vi`.
- Chạy thật trên Kaggle T4 x2, pp.7–11, nhập bundle về máy rồi chấm: WER 0.90 % (pp.7–9) và 0.71 % (pp.10–11), 0/107 lỗi ranh giới câu, ngoặc cong 35/35, 5 dòng gắn cờ `ocr_disagree` (4 dòng có lỗi thật).
- Tốc độ: vietocr 34 s/trang, hunyuan 45, qwen 70 → khoảng 2.5 phút/trang, tức ~35 giờ GPU cho 850 trang (cao hơn ước lượng 30 giờ trước đó).
- Kaggle dùng Python 3.13: không có Paddle bản GPU, `pip install vietocr` hỏng vì ghim Pillow cũ. Notebook cài Paddle CPU và `vietocr --no-deps`.
- PP-OCR rec trên CPU Kaggle mất ~56 s/trang nên chỉ chạy cho trang Hunyuan không phủ; kết quả ghép không đổi.

## Cập nhật: chạy trên 2 GPU (2026-11-11)
- `vietocr` và `hunyuan` chạy 2 tiến trình, mỗi GPU một nửa số trang; đo trên pp.7–18 (12 trang): khoảng 18 và 25 giây/trang, `qwen` 75 giây/trang (một tiến trình trên cả hai GPU). Tổng khoảng 2 phút/trang, phiên 11 giờ đọc được khoảng 330 trang.
- Kết quả pp.7–11 không đổi: WER 0.90 % / 0.71 %, 0/107 lỗi ranh giới câu, ngoặc cong 35/35.
- Đọc `qwen` theo lô 4 trang (`qwen_batch`) hết bộ nhớ GPU; mặc định để 1, chưa chỉnh tiếp.
- Lỗi đã sửa: hai tiến trình cùng tải trọng số VietOCR làm hỏng file; giờ một tiến trình tải trước.
