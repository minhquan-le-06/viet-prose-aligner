# tbung: nhánh thơ của auto-aligner, chạy thử 7 bài (26/11/2026)

> **Cập nhật 26/11/2026:** nội dung dưới đây tả bản chạy thử cũ. Bản hiện tại (phân làn mọi dòng Việt, gộp 4 cặp mã, review UI 4 cột, export) xem `auto-aligner/README.md` mục "Thơ"; output toàn sách nằm ngay trong thư mục này.

## Thiết kế
- Section = `item_id`; đơn vị = một hàng OCR. Hán `kind=poem_zh` ↔ Việt `region_part=pa`, `kind=body`. Mã: `src/auto_aligner/poetry.py`.
- Chấm điểm = Dice của chuỗi chữ khớp âm Hán-Việt theo thứ tự (LCS, `data/hanviet/hanviet.tsv`). Lý do: phiên âm là chuyển tự 1 chữ = 1 âm tiết, nên không cần MT, BGE-M3, scorer học được hay GPU. **Không đụng Kaggle.**
- Gióng đơn điệu trong từng bài, bead tối đa 3×3 (hàng bị ngắt dòng), thêm 1-0 / 0-1.
- `dn` / `dt` không tham gia chấm điểm (là bản dịch, không phải chuyển tự); dòng thô lưu ở `poems_extra.jsonl`.
- **Đầu ra 4 cột** (Hán, phiên âm, dịch nghĩa, dịch thơ): `poem_table.md` / `poem_table.tsv`, `align` tự sinh, mỗi bead một hàng.
  - dn/dt ghép theo **thứ tự dòng**, không kiểm bằng nội dung. Chỉ tách khi mọi dòng Hán của bài cùng số chữ và số dòng dịch đúng bằng số dòng Hán (dt: được 2 dòng / dòng Hán). Dòng dn bị ngắt theo khổ trang được nối lại trước.
  - Không tách được thì cả khối nằm ở hàng đầu của bài, cột ghi chú nói rõ; thiếu phần thì ghi "không có …". Dòng "… dịch" (tên người dịch) chuyển sang ghi chú.
  - Đếm toàn sách: dn tách được 105 bài, để khối 44, không có 6; dt tách 22, khối 34, không có 99.
- Không sửa dữ liệu: dòng sai nhãn/rỗng không thành đơn vị; báo cáo chỉ gợi ý.
- Sách văn xuôi không đổi đường chạy (rẽ nhánh theo `mode: "poems"` và `kind: "poem_line"`).

## Chạy lại
    auto-aligner prep --book tbung --vi ../ocr-vi/out/tbung-vi/lines.jsonl --zh ../ocr-zh/out/tbung-zh/lines.jsonl \
        --work work/tbung/pilot --out out/tbung-pilot --items T001,T004,T012,T030,T061,T140,T142
    auto-aligner align --work work/tbung/pilot        # signals-local không cần

## Toàn sách (chỉ đếm ở prep, KHÔNG chạy align)
155 bài; 1.195 dòng thơ Hán, 1.232 dòng phiên âm; 52 bài lệch số dòng; không có phiên âm: T061, T087, T151 (4 dòng rỗng), T153.
Bảng âm phủ 8.368/8.370 lượt chữ Hán của dòng thơ.

## Kết quả thử (61 bead: 37 1-1, 12 1-0, 12 0-1; 27 cần xem)
Đã đọc tay các cặp của T004, T012, T030, T140, T142: mọi bead 1-1 ghép đúng dòng. T001 đúng 8/8 theo điểm 1.00. Đây là kiểm bằng mắt trên mẫu nhỏ, chưa có gold.

| bài | Hán / pa | kết quả | nguyên nhân phần không ghép |
|---|---|---|---|
| T001 | khớp | 8/8 1-1, điểm 1.00 | |
| T004 | 8 / 10 | 7 cặp | đề thơ gán `poem_zh`; 2 dòng lời dẫn gán `body`; câu 3 Hán gán `ann_zh` |
| T012 | 8 / 6 | 6 cặp | pa câu 2 gán `title_vi`, câu 5 gán `ann_vi` |
| T030 | 7 / 13 | 7 cặp | lời tựa 4 dòng gán `body`; 2 vế ngắn phía Hán gán `ann_zh` |
| T061 | 8 / 0 | toàn 1-0 | không có phiên âm |
| T140 | 2 / 4 | 2 cặp | 2 hàng Hán giữa gán `ann_zh` |
| T142 | khớp số | 7 cặp | một dòng `NHỊ` (đề) gán `body`; một câu pa gán `title_vi` |

## Bảng 4 cột trên 7 bài thử
- Đủ theo dòng: T001, T142 (dn + dt), T012, T061 (dn; không có dt). Đã đọc tay: dn/dt đúng dòng.
- T030, T140: dn để cả khối (số chữ mỗi dòng không đều).
- T004: không có dn trong dữ liệu (trang dn chỉ còn nhãn và đề), không có dt.
- T140: khối dn lẫn lời bàn dài (gán `body`) và thiếu dòng đầu (gán `title_vi`) — lỗi nhãn, giữ nguyên.

## Giới hạn
- Lỗi chủ yếu là **nhãn kind sai**, không phải xuống hàng: các câu đó rơi thành 1-0/0-1 và bị thiếu trong cặp song ngữ. `align_report.md` gợi ý dòng bị bỏ khớp âm với nó; gợi ý bỏ sót khi OCR sai dấu (T012 `Hao tương lục nghị…`).
- Trường hợp xuống hàng thật (1-2, 2-1) mới được kiểm bằng test tổng hợp; 7 bài thử không có bead nhiều dòng.
- Đảo thứ tự đọc không xử lý được (gióng đơn điệu).
- Posterior chưa hiệu chỉnh; bead null cạnh nhau có posterior thấp chỉ vì thứ tự 1-0/0-1 tuỳ ý (T004: 0.31). Tham số phạt đặt tay.
- Chưa làm: triage, review UI, export cho thơ (không có `scorer.json`, `mt_vi.jsonl`); dn/dt chưa được gióng theo nội dung; chưa tách đề/lời dẫn.
- `work/tbung/` và `out/` đang bị gitignore: kết quả chỉ có trên máy này.

## Dò các khối bị trống (26/11/2026)
**Bản đầy đủ và mới hơn: `THIEU_DU_LIEU.md`.** Mục dưới đây có chỗ sai: T145, T153, T158 còn mất thật một số câu phiên âm.

Đính chính: trong 8 bài từng báo trống, chỉ 4 bài mất thật; 4 bài kia là một bài thơ bị tách thành hai mã (chữ Hán vắt qua trang), nội dung Việt nằm ở mã kia. Số trang là số in trên sách (PDF − 5).

**Mất thật (sách có, `lines.jsonl` không có).** Vùng ảnh cắt cho OCR Việt không chứa khối đó (`ocr-vi/work/tbung-vi/tbung_regions.json`), tức mất ở bước cắt vùng (`ocr-zh/tools/tbung_regions.py`); chưa xác định dòng logic nào gây ra.

| Bài | Thiếu | Trang | Vùng cắt |
|---|---|---|---|
| T004 | dịch nghĩa | 105 | chỉ có nhãn + đề |
| T036 | dịch nghĩa | 155–156 | chỉ có nhãn |
| T061 | phiên âm | 193 | không có vùng |
| T087 | phiên âm | 233 | không có vùng |

**Tách mã (không mất).**

| Một bài | Trang | Ghi chú |
|---|---|---|
| T145 + T146 | 339–340 | T146 là 2 câu Hán cuối; dn/dt và một phần pa nằm ở T146; T145 pa lẫn chữ Hán |
| T151 + T152 | 348– | bài 十韻: 2 + 18 câu; pa ở T152; 4 hàng pa của T151 để rỗng |
| T153 + T154 | 352–353 | bài 十韻: 4 + 16 câu; pa/dn/dt ở T154 |
| T158 + T159 | 361–362 | 4 + 4 câu; một phần pa và dn ở T159 |

Hệ quả: gióng theo `item_id` sẽ để hụt cả 8 mã này cho đến khi ghép cặp. Quét cả sách bằng khớp âm chỉ ra thêm không cặp nào ngoài các cặp trên (T145+T146 thấy bằng đọc tay; phép quét không bắt được kiểu này, nên có thể còn sót).
