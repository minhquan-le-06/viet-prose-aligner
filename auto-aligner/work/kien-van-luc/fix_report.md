# KVL fix report (sau QA tiết 1.1–1.5)

Mã: `auto-aligner/src/auto_aligner/{clean,kvl_fix,books}.py`; mọi thay đổi chữ ở `fix_log.tsv` (side, page, idx, loại, trước, sau). Không sửa `ocr-*/work`.

| Việc | Kết quả |
|---|---|
| 1. Chú thích "(n)" lọt vào thân bài | `FOOTNOTE_START` nhận "(1)", "(I)"; thêm luật khoảng cách (dòng sau khoảng trống > 1,8 bước dòng, dưới dòng có "(n)") cho trang không có số: bỏ **110** dòng `footnote_zone` (trước 0 cho KVL); còn 0 dòng thân bài mở bằng "(n)" |
| 2. Marker "(n)" giữa câu | xoá **41** marker khỏi chữ Việt |
| 3. Số trang | bỏ **11** dòng chỉ gồm số; "II" đứng riêng (2 dòng) bỏ. "10 lạng bạc" (p44) là số thật nên giữ |
| 4. Ngắt trang / phụ đề / nhãn | `para` đầu trang bỏ khi dòng cuối trang trước chưa kết câu; "(Dốc Đầu Sám)" thành title; `GIẢI NGHĨA:`, `DỊCH THÀNH LỜI VĂN:`, `NGHĨA XUÔI`, `DIỄN DỊCH`, `LỜI BÀN CỦA …`, `HỒ CÓ NGHĨA II` thành title (không gióng); bỏ cụm lặp ở nối dòng p34 (1) |
| 5. Trần bead | `signals-local --max-vi 14` (lưu vào scorer.json), embedding Kaggle `SPAN_VI=16` (`kaggle/build_kvl.py`). Bead 1-9…1-12 xuất hiện (21 bead); 1-8 từ 68 xuống 11 |
| 6. OCR Việt dấu | danh sách từ không tồn tại (9 từ) + luật ngữ cảnh đề→để, kề→kể, nồi→nổi, trồ→trổ, bề→bể, sồ→sổ, quyền→quyển (chỉ đổi dấu); **20** dòng đổi. Ca mơ hồ còn lại (bề/đề/kề… ngoài luật) chưa sửa, cần người soát |
| 7. OCR Hán | chỉ đổi 33 ký tự giản thể không mơ hồ (OpenCC s2t, danh sách `SIMPLIFIED`); không đổi biến thể in sẵn (卧 携 媪 禄 云 余 里 后 …); sửa tay `曰：一夜` → `曰：「一夜`; **20** dòng Hán đổi |

Kết quả: 2.718 vế Việt (trước 2.876), 823 câu Hán, 842 bead, posterior ≥ 0,9: 63,7% (trước 54,1%).
Phân bố: 1-2 189, 1-3 181, 1-1 112, 1-4 103, 1-5 80, 1-6 61, 1-0 39, 1-7 27, 0-1 19, 1-11 14, 1-8 11, 1-9 5, 1-12 1.
Kiểm lại: 1.1 bead #0 (1-9), #1 (1-6) đã đúng về ranh giới; #19/#20 (1.1) vẫn posterior thấp (0,45 / 0,19), để người soát. 1.5 #0 1-3, #1 1-6.

## Vòng 2 (QA c1dee4d)

- **type_prior:** KVL chạy `align --type-prior smooth` (lưu trong `scorer.json`; human-labelling đọc lại từ đó; HC không đổi). Thêm lựa chọn `grouped` (onehot cho b ≤ 4 + b_lin/b_sq) vào `scorer.feature_cols`; thử smooth/grouped × cut_relief 1.5/0.75/0: không khác về 3 lỗi dưới, nên giữ smooth + mặc định.
- **Kiểm bằng đọc 3 chỗ:** zh1.1-0020 1-9 và zh0021 1-5 **đã đúng** (trước 1-8/1-6). 1.5: zh0009 1-4 đúng (trước 1-5 ở smooth/1-4 ở c1dee4d), nhưng **zh0003 vẫn 1-6 (đúng 1-5), zh0004 1-12 (đúng 1-13), zh0010 1-12 (đúng 1-13), zh0011 1-5 (đúng 1-4)**: chưa sửa được; scorer thiếu tín hiệu ở ranh giới 1–2 vế này. Bead posterior 0,76–0,82, người soát sẽ thấy.
- **Bead đổi ranh giới so với c1dee4d (tiết 1.1–1.5):** 1.1 zh0020/0021; 1.2 zh0005/0006; 1.4 zh0008/0009; 1.5 zh0010–0013. Đọc: 1.1, 1.2 (đúng), 1.4 (hợp lý), 1.5 zh0012 1-1 và zh0013 1-7 chưa chắc (posterior 0,53).
- **Phân bố mới (833 bead, ≥ 0,9: 67,7%):** 1-2 182, 1-3 179, 1-4 114, 1-1 112, 1-5 81, 1-6 44, 1-0 42, 1-7 31, 1-8 16, 1-9 10, 0-1 10, 1-12 5, 1-11 5, 1-10 2 (c1dee4d: 842 bead, 63,7%).
- **Dấu thanh theo ngữ cảnh:** đề→để (trừ sau đầu/chủ/kỳ/khoa hoặc trước thi/bài/mục/tên/…), bề→bể (sau xuống/vượt/trên/giữa/bờ/to/ra/thần/dưới), kề→kể (trước sai/hết/rõ/lại/cho/rằng/chuyện/truyện/tội hoặc "kề:"). Tổng 72 dòng đổi (xem `fix_log.tsv`, kind `tone/word`). Còn "bề"/"đề"/"kề": 3 (“đầu đề”, “chủ đề quan-hàm”, “ra đề lấy lãi” đã sửa → còn 2–3 đúng nghĩa).  Embedding Kaggle chưa tính lại cho ~50 vế Việt bị đổi dấu (id giữ nguyên, chênh lệch nhỏ); chạy lại `kaggle/build_kvl.py` + push nếu cần chính xác.
- **Gộp đơn vị ngắt trang giữa câu:** đã làm (`_vi_story_after`): 52 chỗ sang trang trong cùng truyện, 38 chỗ dòng cuối chưa kết câu, 0 chỗ còn `para=True`.

## Vòng 3 (QA f0e9aed)

- **Trần bead:** `MAX_VI` 12 → 16 (`align.py`); `--max-vi` hoặc `--max-zh` vượt trần giờ báo lỗi (`SystemExit`) thay vì cắt im lặng. Tương thích HC: `signals.load_saved` ánh xạ cột theo tên; align HC ở layout 12 và 16 cho kết quả y hệt, pytest 89 passed.
- **Chạy lại:** `signals-local --max-vi 14` (cache embedding Kaggle SPAN_VI=16 đủ, không cần chạy lại Kaggle) + `align --type-prior smooth`.
- **Đọc lại 1.5:** zh0003 = 1-5 (vi0010–0014) và zh0004 = 1-13 (vi0015–0027) **đã đúng**. **Còn sai:** zh0010 ra 1-14 và zh0011 ra 1-3; đúng là 1-13 + 1-4 (vi0059 "Quỳnh lấy làm lạ, hỏi," và vi0060 "thì chàng nói:" thuộc 怪問之). Logit scorer: (1-14) +0,56 so với (1-13) −0,57; (1-3) +0,97 so với (1-4) −0,44 — lỗi của mô hình, không phải của trần; posterior 0,85/0,85 nên không vào nhóm ≥ 0,9, để người soát. Chưa có cơ chế neo bead trong CLI.
- **Bead đổi so với f0e9aed (1.1–1.5):** chỉ 4 bead, đều ở 1.5 (zh0003, 0004, 0010, 0011); 1.1–1.4 không đổi. Toàn sách 28/833 bead đổi. Đã đọc cả 1.1 (21 bead) và 1.5 (27 bead): ngoài zh0010/0011 các ranh giới đúng.
- **Dấu thanh:** thêm luật quyền→quyển (sau xong/mượn/nộp/bỏ/lấy/thấy/thành/là/cầm… hoặc “Quyền tôi…”, cả "xong quyền đem nộp"), chạm trò/trồ→chạm trổ, tỉ-mi→tỉ-mỉ, Bá.Nhạc→Bá-Nhạc, giặc/địch/khi/bị nồi→nổi, cửa/trông/làm sồ→sổ, kè cho nghe→kể. Còn "nồi" (cái nồi) giữ nguyên. Diff từng dòng trong `fix_log.tsv` (cột tone/word).
- **Lưu ý:** cache embedding Kaggle sinh từ văn bản trước các sửa dấu vòng 3 (id và hình dạng không đổi); lệch rất nhỏ.
