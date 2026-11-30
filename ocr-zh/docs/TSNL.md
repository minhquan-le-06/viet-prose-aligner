# Thượng sĩ ngữ lục (Tuệ Trung): OCR Hán + Việt, chưa review

Nguồn: `Tong Tap Van Hoc Viet Nam 02.pdf`. Số trang là trang PDF (trang in = PDF − 1).

## Bố cục
- **154–218**: 40 bài thơ. Mỗi bài: chữ Hán gõ sẵn in **ngang**, Phiên âm, Dịch nghĩa, Dịch thơ. Chạy theo vùng cắt kiểu Trạng Bùng (`TBUNG.md`).
- **219–234**: ngữ lục hỏi đáp (văn xuôi). Trang 219 mở đầu bằng đoạn cuối Dịch nghĩa bài 40.
- **912–935**: bản khắc chữ Hán in **dọc**, bắt đầu từ phần Đối cơ, **không chứa chữ Hán của các bài thơ**. 909, 911 trống; 910 tên sách; 936 sang Thiền uyển tập anh.

## Cắt vùng
`tools/tsnl_regions.py` (chạy trong `ocr-zh`):

    python -X utf8 tools/tsnl_regions.py --pdf <sách.pdf> --lines ../ocr-vi/out/tsnl-vi/lines.jsonl --out ../tsnl-ocr2

Hàng Hán nhận theo chiều cao và hình chữ trên ảnh; nhãn "Phiên âm/Dịch nghĩa/Dịch thơ" và chỗ bắt đầu chú thích lấy từ một lần OCR Việt nguyên trang (`out/tsnl-vi`, chỉ dùng để định vị, **không dùng chữ của nó cho trang thơ**). Kết quả: 40 bài, 42 vùng Hán, 121 vùng Việt. Bài 28, 30, 39, 40 không có Dịch thơ ngay sau bài.

## Chạy
Kaggle T4, dataset private `lmcu000/tsnl-han-tho`, `lmcu000/tsnl-vi-tho`; kernel cùng tên thêm `-run`. Wheel build từ HEAD. Bản khắc dùng lần chạy `lmcu000/tsnl-han` (chế độ cột). Readers: Hán cols+hpage+qwen (200 dpi), Việt vietocr+hunyuan+qwen (300 dpi).

## Kết quả
| Bộ | Thư mục | Số dòng | Có cờ |
|---|---|---|---|
| Hán thơ | `ocr-zh/{work,out}/tsnl-tho-zh` | 304 hàng, đủ số hàng của cả 40 bài | 7 |
| Việt thơ | `ocr-vi/{work,out}/tsnl-tho-vi` | 1004 | 14 cần soát |
| Việt văn xuôi (219–234) | `ocr-vi/{work,out}/tsnl-van-vi` (tách từ `tsnl-vi`) | 539 | 21 cần soát |
| Bản khắc | `ocr-zh/{work,out}/tsnl-zh` | 261 cột | 91, trong đó 9 dòng có `□` |

## Lỗi đã biết
Đối chiếu số chữ mỗi hàng Hán với số âm phiên âm, và so giữa các model. Cách này không bắt được chữ sai mà đủ số chữ.
- Trang 178: tiêu đề thiếu 西, câu 1 thiếu 内. `rows.py` đếm sai số chữ mỗi câu (ra 3 thay vì 7) nên loại hai model đọc đúng; hàng có cờ.
- Trang 213: 杖策優遊兮方外 thiếu 方. Trang 216: tiêu đề thiếu 而.
- Phiên âm bài 20, 21, 39 mất một chữ lặp (trừng trừng, mang mang, thâm thâm) và **không có cờ**: có model đọc đủ nhưng kết quả ghép lấy bản thiếu. Có thể xảy ra tương tự ở sách khác.
- Bài 31 phiên âm: "phàm" thành "phà m".
- Bản khắc: số trang, chữ ở lề bị đọc thành dòng rác ngắn.

Các lỗi trên chưa sửa trong dữ liệu. Chưa review.
