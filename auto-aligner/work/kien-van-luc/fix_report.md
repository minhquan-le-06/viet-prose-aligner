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

## Vòng 4 (QA b0d7869: đề xuất 1–3 của qa_summary)

- **Đề xuất 1 (lời bàn Hán không dịch → 1-0 cuối tiết).** `clean.mark_untranslated_comments` (chỉ chạy ở `mode: stories`): dòng Hán mở bằng `蘭池…`/`客有問蘭池…` đánh dấu `untranslated` từ đó đến hết tiết, **nếu** phía Việt của tiết không có dấu vết lời bàn (không có "LỜI BÀN", "Lan-Trì", "tác-giả", tính cả dòng title bị bỏ). `segment.units` chép cờ vào đơn vị Hán; `report.lock_tails` đặt `s["tail0"]`, `scorer.lock_tail` (trong `section_P`) buộc đường đi qua (i0, m) nên các đơn vị đó thành 1-0 liền nhau ở cuối tiết (UI human-labelling gọi cùng `lock_tails`). Khoá 40 đơn vị ở 1.10 (zh30), 1.11 (zh9–13), 1.12 (zh40–53), 2.3 (zh18–20), 2.12, 2.13, 2.16; không khoá 1.2, 1.13, 2.17 (có nhãn), 2.9 (có "tác-giả" ở Việt, tức có dịch một phần).
  - **1.11 đã đúng:** zh0009–0013 1-0; zh0007↔vi25, zh0008↔vi26–28. Còn lệch nhẹ: zh0006 = 1-2 (vi22–23) + vi24 ("mới đem nhau lên quan…") thành 0-1 riêng (đúng ra 1-3).
  - **1.10 zh0030** vẫn 1-0. **1.12** (ngoài khối QA): zh0040–0053 nay 1-0 đúng (trước ghép nhầm vi cuối truyện vào lời bàn), nhưng zh0029–0039 còn lệch ~3 đơn vị trong đoạn đối thoại (vi106–131; vd zh0029 "子所爲乃我少時事也" đang nhận vi100–101, đúng ra là zh0028). Cần người soát.
  - 2.3 zh0003–0004, 2.4 zh0023–0024, 2.14 zh0013–0014 đổi ranh giới do fit lại (đọc: 2.3, 2.4 đúng hơn, 2.14 tương đương). 2.3 vi0063 "KIẾN-VĂN-LỤC 48" (tiêu đề chạy lọt vào Việt) giờ dính zh0017; chưa lọc.
- **Đề xuất 3 (dòng Hán không CJK).** `clean_zh` bỏ dòng không có ký tự CJK (reason `no_cjk`): chỉ zh1.8-0028 "(I。)" (HCK 0 dòng). 823 → 822 câu Hán; `emb.npz` bỏ hàng zh1.8-0028; mt_vi remap tự động.
- **Đề xuất 2 (cut_relief).** Lưu ý: `scorer.json` KVL đang có `cut_relief` **0,75** (không phải 1,5 như qa_summary nói). Thử 1,5 / 2,5 / 3,0 (smooth, cùng signals mới), diff với 0,75 rồi đọc tay:
  - Sửa được: 1.6 zh31/32 (→ 99–104 | 105–106) và 1.7 zh30/31 (→ 96–101 | 102–103), cả ba giá trị.
  - Làm sai bead đang đúng (1,5 trở lên): 1.2 zh5/6 (vi18 "thợ đục vụng lắm" sang zh6), 1.5 zh2/3 (vi9 "vẫn lấy thế làm tự đắc" sang zh3), 1.6 zh27 (vi93 thành 0-1), 1.7 zh18/19 (vi63 thành 0-1). 2,5 còn làm sai 1.8 zh7/8 (vi27 sang zh7); 3,0 làm posterior sụp (≥0,9 chỉ 34%) và sai thêm 1.5 zh9/10, 1.4…
  - Không sửa được: 1.5 zh10/11, 1.8 zh6/7 (ở 1,5; 2,5 sửa zh6 nhưng đổi sang lỗi mới).
  - **Giữ 0,75.** Lỗi A1 là do chọn ranh giới theo nội dung, không giải được bằng một trọng số cắt toàn cục.
- **Kết quả:** 838 bead, ≥ 0,9: 72,2% (833; 67,7% trước đó, tăng chủ yếu vì 1-0 khoá). Bead đổi trong 1.1–1.11 so với c7a4dec: chỉ 1.8 (xoá 1-0 zh0028) và 1.11 (như trên); 1.1–1.7, 1.9, 1.10 không đổi. Toàn sách khác: 1.12, 2.3, 2.4, 2.14.
- **HCK:** chạy `align` trên bản sao work/hoan-chau-ky với mã HEAD và mã mới cho `05_align.jsonl` y hệt từng byte (file commit sẵn của HCK khác cả hai, có từ trước, không do vòng này). pytest 89 + 2 mới passed.
