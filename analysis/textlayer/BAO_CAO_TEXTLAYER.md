# Đối chiếu text layer PDF với bản đã review

Sinh bởi `auto-aligner/scripts/textlayer_diff.py`. **Các tỉ lệ dưới đây là độ bất đồng giữa hai bản, không phải tỉ lệ lỗi** của bản nộp.

## Phạm vi
- So: VPR_01 bản Việt, VPR_03 bản Việt (phiên âm, dịch nghĩa, dịch thơ).
- Không so được: chữ Hán VPR_03 (lớp chữ chỉ có ký tự rác); VPR_01 Hán, VPR_02, VPR_04 (không có lớp chữ).
- Mốc so: `03_text_sach/viet.txt`; nhóm lệch dựa thêm vào `02_ocr_tho`.

## Chỉ số

| Tác phẩm | Từ bản cuối | Độ phủ | WER | CER (không dấu câu) | CER (có dấu câu) | Chỉ khác hoa/thường | Chỉ khác vị trí dấu thanh |
|---|---:|---:|---:|---:|---:|---:|---:|
| VPR_01 | 18335 | 99.17% | 4.71% | 2.74% | 4.58% | 12 | 1 |
| VPR_03 | 26612 | 97.61% | 7.86% | 3.28% | 3.98% | 95 | 0 |

## Chỗ lệch theo nhóm và loại

### VPR_01: 662 chỗ

| Loại | A | B | C | Tổng |
|---|---:|---:|---:|---:|
| dấu/thanh | 66 | 364 | 30 | 460 |
| chữ cái | 3 | 60 | 2 | 65 |
| số | 1 | 2 | 0 | 3 |
| tách/ghép âm tiết | 1 | 4 | 0 | 5 |
| cụm từ | 2 | 22 | 7 | 31 |
| lớp chữ thiếu | 3 | 53 | 2 | 58 |
| lớp chữ thừa | 0 | 31 | 9 | 40 |
| **Tổng** | 76 | 536 | 50 | 662 |

Trang PDF lệch nhiều nhất (WER): 28 (27.7%), 74 (14.5%), 107 (13.4%), 26 (12.9%), 93 (11.7%), 30 (10.5%), 81 (10.4%), 90 (9.8%)

### VPR_03: 1639 chỗ

| Loại | A | B | C | Tổng |
|---|---:|---:|---:|---:|
| dấu/thanh | 14 | 622 | 23 | 659 |
| chữ cái | 8 | 773 | 34 | 815 |
| số | 0 | 3 | 0 | 3 |
| tách/ghép âm tiết | 0 | 75 | 2 | 77 |
| cụm từ | 0 | 58 | 9 | 67 |
| lớp chữ thiếu | 2 | 13 | 0 | 15 |
| lớp chữ thừa | 0 | 2 | 1 | 3 |
| **Tổng** | 24 | 1546 | 69 | 1639 |

Trang PDF lệch nhiều nhất (WER): 239 (33.3%), 153 (32.1%), 108 (31.6%), 151 (25.8%), 15 (25.4%), 72 (24.5%), 221 (22.1%), 62 (21.6%)

Nhóm: **A** = lớp chữ = OCR thô, khác bản cuối (người sửa khác hai máy); **B** = bản cuối = OCR thô, khác lớp chữ; **C** = ba bản khác nhau.

## Bản nào đúng hơn

**Chưa kết luận.** Cần người chấm `duyet_VPR_0N_mau.html`, bấm *Xuất CSV*, rồi chạy:

```powershell
python auto-aligner/scripts/textlayer_diff.py score <file.csv> --out analysis/textlayer
```

## Khuyết tật của lớp chữ đã thấy
- VPR_03: có trang chữ bị rời từng ký tự (vd trang 10), chữ Hán thành ký tự rác, và đoạn không có chữ; các đoạn này rơi vào phần không phủ.
- VPR_03: file đăng ký ghi *PDF Text* nhưng `BAO_CAO.md` ghi *PDF Scan* (cả hai đúng một nửa: ảnh scan có lớp chữ OCR sẵn).

## Giới hạn
- Chỗ cả hai bản cùng sai giống nhau không phát hiện được.
- Đoạn lệch dài hơn 4 từ không tính là lỗi mà tính vào phần không phủ.
- Chữ thừa trong lớp chữ (header, chú thích, chữ Hán vỡ) bị bỏ qua, trừ cụm ngắn nằm giữa một dòng; vì vậy bản cuối thiếu cả dòng sẽ không hiện ra ở đây.
- Dấu câu chỉ được đo trong CER, không liệt kê từng chỗ.
