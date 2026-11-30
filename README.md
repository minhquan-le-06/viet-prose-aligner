# viet-prose-aligner

Đồ án CV03: dựng bộ dữ liệu song ngữ Hán–Việt từ bản scan sách. Đầu vào là PDF chữ Hán và bản dịch tiếng Việt;
đầu ra là các cặp câu (văn xuôi) hoặc dòng thơ đã gióng hàng và được người trong nhóm duyệt.

## Bộ dữ liệu

| Mã | Sách | Book id trong repo | Cột | Số cặp |
|---|---|---|---|---:|
| VPR_01 | Kiến văn lục | `kien-van-luc` | Hán, Việt | 780 |
| VPR_02 | Hoan Châu Ký | `hoan-chau-ky` (bản gióng dùng cuối: `hoan-chau-ky-v2b`) | Hán, Việt | 2204 |
| VPR_03 | Thơ văn Trạng Bùng Phùng Khắc Khoan (phần thơ) | `tbung` | Hán, Dịch âm, Dịch nghĩa, Dịch thơ | 1213 |
| VPR_04 | Tổng tập văn học Việt Nam, tập 2: Khóa hư lục, Thượng sĩ ngữ lục, Thiền uyển tập anh, Tam tổ thực lục | `khoa-hu-luc`, `tsnl-tho`, `tsnl-van`, `thien-uyen-tap-anh`, `tam-to-thuc-luc` | Hán, Việt (văn xuôi); 4 cột (thơ) | 6839 |
| | **Tổng** | | | **11036** |

Số cặp không tính dòng tiêu đề, lời đề. Bản nộp (gồm PDF nguồn, OCR thô, văn bản sạch, bảng gióng hàng và báo cáo)
được giao riêng, không nằm trong repo này.

## Pipeline

```
PDF Việt ── ocr-vi ──┐   người review OCR
                     ├── auto-aligner ── human-labelling ── export (TSV/XLSX) ── tự kiểm (selfcheck)
PDF Hán ─── ocr-zh ──┘   gióng hàng       người duyệt
```

Mỗi bước là một module, nối nhau bằng file dữ liệu:

| Module | Việc | Đầu ra chính |
|---|---|---|
| [`ocr-vi/`](ocr-vi/README.md) | OCR bản dịch tiếng Việt: ba bản đọc bỏ phiếu theo từ, web review dòng nghi ngờ | `out/<sách>/lines.jsonl` |
| [`ocr-zh/`](ocr-zh/README.md) | OCR bản Hán (cột dọc, bản khắc): bỏ phiếu theo ký tự và dấu câu, web review | `out/<sách>/lines.jsonl` |
| [`auto-aligner/`](auto-aligner/README.md) | Làm sạch, tách đơn vị, gióng hàng (tín hiệu độ dài, embedding, dịch máy, âm Hán-Việt + HMM), LLM triage, export | `work/<sách>/`, TSV/XLSX |
| [`human-labelling/`](human-labelling/README.md) | Web duyệt kết quả gióng; mỗi chỗ sửa là ràng buộc cứng và phần còn lại được gióng lại | `review/<sách>/*.json` |

Dịch máy, embedding, LLM và OCR chạy trên Kaggle (GPU T4 ×2); phần còn lại chạy CPU.

## Cài đặt

Cần Python 3.10 trở lên. Mỗi module có `pyproject.toml` và môi trường ảo riêng (thư viện OCR nặng và dễ xung đột).
Lệnh dưới đây là PowerShell, chạy trong thư mục module:

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

Riêng `human-labelling` cài thêm `auto-aligner`: `pip install -e ../auto-aligner -e ".[images,dev]"`.
`ocr-vi`, `ocr-zh` chỉ cần `pip install -e .` nếu không chạy model trên máy.

## Repo có gì và không có gì

Có trên git:
- mã nguồn, test, notebook Kaggle của cả 4 module;
- kết quả OCR từng trang (`ocr-*/work/<sách>/`) và bài review OCR (`ocr-*/review/<sách>/`);
- dữ liệu trung gian của bước gióng (`auto-aligner/work/<sách>/`) và quyết định của người duyệt (`human-labelling/review/<sách>/`).

Không có trên git:
- PDF sách nguồn, file `.zip` bàn giao;
- cache embedding và đặc trưng (`emb.npz`, `*.npz`): tạo lại theo hướng dẫn trong `auto-aligner/README.md`;
- `out/`: sinh lại bằng lệnh `export` của từng module.

Vì vậy clone mới **không đủ để dựng lại nguyên bản nộp**: cần PDF nguồn, và một số đầu vào chỉ có trên máy nhóm
(xem mục `scripts/` trong [auto-aligner/README.md](auto-aligner/README.md)). Với Trạng Bùng, dữ liệu trung gian ở
`auto-aligner/work/tbung/` và bài review OCR ở `ocr-*/review/tbung/`; ảnh cắt vùng không được lưu.

## Tài liệu cho người làm dữ liệu

- OCR và review: [ocr-vi/docs/HUONG_DAN.md](ocr-vi/docs/HUONG_DAN.md), [ocr-zh/docs/HUONG_DAN.md](ocr-zh/docs/HUONG_DAN.md),
  [ocr-zh/docs/TBUNG.md](ocr-zh/docs/TBUNG.md), [ocr-zh/docs/TSNL.md](ocr-zh/docs/TSNL.md).
- Duyệt gióng hàng: [human-labelling/REVIEW_GUIDE.md](human-labelling/REVIEW_GUIDE.md), [REVIEW.md](REVIEW.md) (Hoan Châu Ký).
- Quy cách nộp bài: [auto-aligner/docs/HUONG_DAN_NOP_BAI.md](auto-aligner/docs/HUONG_DAN_NOP_BAI.md).

Phân công và ghi chú theo ngày trong các tài liệu này là hồ sơ làm việc của nhóm tại thời điểm viết.
