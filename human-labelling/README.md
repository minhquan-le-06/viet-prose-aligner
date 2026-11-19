# human-labelling

Giao diện người soát cho bước gióng Hán–Việt (`../auto-aligner`). Chỉ hiện chỗ máy chưa chắc; mỗi chỗ sửa là một **ràng buộc cứng**, tiết đó được gióng lại và posterior cập nhật ngay.

## Cài đặt

```bash
cd human-labelling
python -m venv .venv && .venv/Scripts/python -m pip install -e ../auto-aligner -e ".[images,dev]"
```

## Chạy

```bash
.venv/Scripts/human-labelling serve --book hoan-chau-ky --work ../auto-aligner/work/hoan-chau-ky --review review/hoan-chau-ky [--port 8765] [--reviewer TEN]
```

Mở `http://127.0.0.1:8765/` (`#1.1` để vào thẳng tiết). Lúc khởi động server fit lại scorer ở nền (~1–2 phút, cùng lệnh với `auto-aligner align`); trong lúc đó xem và duyệt bình thường, thao tác sửa đợi scorer xong.
Không có `04_signals.npz` hoặc `--no-fit` thì chỉ duyệt/ghi quyết định, không gióng lại được.

Đầu vào đọc từ `--work`: `02_units.jsonl`, `05_align.jsonl`, `mt_vi.jsonl`, `04_signals.npz`, và `06_triage.jsonl` nếu có (bead có `status`, `region`, `judge`; nếu không có thì posterior < 0.9 là `human`).
Ảnh crop theo `box` của `ocr-*/out/<book>/lines.jsonl`, render từ `ocr-vi/docs/pdf` (300 dpi) và `ocr-zh/docs/pdf` (200 dpi) vào `.cache/` (không commit); thiếu PDF thì giao diện vẫn chạy, chỉ không có ảnh (`--vi-pdf --zh-pdf --vi-dpi --zh-dpi` để đổi).

## Hai chế độ (`Tab`)

- **Queue:** các vùng bead `human` liên tiếp, posterior thấp nhất trước. Duyệt xong thì vùng co lại.
- **Section:** mọi bead của một tiết theo thứ tự. Dùng để duyệt trọn một tiết làm gold: sửa xong bấm `F` (*Mark section reviewed*), mọi bead được khoá và `gold.jsonl` được xuất.

Mỗi dòng hiện bead hiện tại ±2 bead lân cận, Hán và Việt cạnh nhau, posterior, trạng thái (`done`/`auto`/`llm`/`human`), lý do của judge, MT của bead đang chọn; `i` bật ảnh crop.

## Phím

| Phím | Việc |
|---|---|
| `↑` `↓` | bead trước / sau |
| `a`, `Enter` | duyệt bead (khoá) rồi sang bead sau |
| `←` `→` | dời ranh giới Hán giữa bead này và bead sau (−1 / +1 đơn vị) |
| `Shift`+`←` `→` | như trên, phía Việt |
| `m` | gộp với bead sau |
| `s` | tách (nhập `số đv Hán,số đv Việt` của phần đầu) |
| `t` rồi `1–5` | gán loại lỗi: OMISSION, ADDITION, MISSING, MISALIGN, OTHER (`0` xoá) |
| `e` / double-click | gõ lại chữ của hàng: ô Hán và ô Việt thành textarea; `Enter` lưu, `Esc` huỷ, `Tab` đổi ô |
| `Alt`+`Shift`+`←` `→` | dời ranh giới Việt cả một câu (theo `sent` của đơn vị; không có `sent` thì một đơn vị) |
| `u` | hoàn tác |
| `n` `p` | vùng / bead bất định kế tiếp / trước |
| `i` | bật ảnh crop |
| `F` | đánh dấu cả tiết đã duyệt (hoặc bỏ dấu) |

## Dải ngữ cảnh và gõ chữ

- Dải ngữ cảnh: hàng k−2…k+2, mỗi hàng có Hán | MT (từng câu Hán một dòng) | Việt, kèm trạng thái và posterior. Hàng lân cận mờ; bấm vào để dời con trỏ. `‖` đánh dấu ranh giới câu (`sent`) trong một hàng.
- **Gõ chữ:** sửa là **lớp phủ** trong JSON review (`edits: {id đơn vị: chữ mới}`, `splits`: đơn vị bị tách thành `…a`/`…b`); `02_units.jsonl` không bị ghi. Hàng sửa thành khoá cứng. Nếu chữ gõ vào ô là **tiền tố** của văn bản hai hàng liền nhau (xoá đuôi, hoặc gõ thêm phần đầu hàng sau) thì ranh giới dời tới đó và đơn vị bị cắt giữa chừng được tách thành hai nguyên tử. Bỏ trống ô để dời hết sang hàng sau.
- Sau khi tách, các bead chưa khoá vẫn dùng điểm cũ (ánh xạ chỉ số); bead nằm trong vùng đã sửa có điểm cục bộ `local` (CPU, không embedding: độ dài + trùng âm Hán-Việt + thực thể/số; thêm chrF với MT khi MT còn đúng). Đây là bản dự phòng đến khi auto-aligner mở hàm chấm không-embedding.
- Sửa chữ **Hán**: MT của câu đó bị đánh dấu cũ (nhãn **MT cũ**), `local` bỏ chrF/MT. Sửa chữ **Việt**: MT vẫn đúng. Không chạy lại Hy-MT2 ở đây.
- `gold.jsonl` đọc lớp phủ (thêm `edited`, `mt_stale`). `u` hoàn tác cả chữ lẫn khoá.

## Cách sửa thành ràng buộc

Bead đã khoá `(i, j, a, b)` = `zh[i:i+a] ↔ vi[j:j+b]` của tiết. Hai góc của nó thành `links` cho `auto_aligner.align.run`; mọi bead ứng viên nằm bên trong bị loại, nên bead khoá là đường duy nhất qua đoạn đó và **có thể mang hình dạng bất kỳ** (không giới hạn kiểu bead của HMM). Phần còn lại được gióng lại, nên các bead sau tự chắc hơn.
Sửa không có đường khả dĩ (ví dụ bead khoá nằm ngoài dải ±30 đơn vị) bị từ chối và trạng thái giữ nguyên. Tiết khoá kín từng bead thì không cần scorer.

## Dữ liệu ra (commit)

- `review/<book>/<sec>.json`: `locks` (bead khoá, id đơn vị, loại lỗi, người, thời điểm), `log` (hoàn tác được, tối đa 200), `reviewed`, `reviewer`, `updated`, `beads` (đường gióng hiện tại).
- `review/<book>/gold.jsonl`: bead cuối của các tiết đã đánh dấu duyệt xong (`sec, type, zh, vi, zh_text, vi_text, tag, posterior, reviewer, ts`). Tự ghi lại mỗi lần đổi dấu duyệt; hoặc `human-labelling export --book ... --work ... --review ...`.

## Test

```bash
.venv/Scripts/python -m pytest -q
```

## Chấm điểm văn bản đã sửa

Khi tiết có `edits`/`splits`, Engine gọi `auto_aligner.cpu.cpu_potentials(work, sec, overrides, atoms, stale_mt)`
(scorer không embedding; bead chạm câu Hán cũ MT dùng `nomt`) để tính lại thế năng cho cả tiết; kết quả được cache theo
trạng thái overlay (~4 giây lần đầu). Điểm hiển thị ở dòng "local". Nếu không import được `auto_aligner.cpu` thì dùng
`local.py` (dự phòng). Dòng triage có `semi_split` hiển thị gợi ý tách theo `；` khi trỏ vào dòng đó; dấu ‖ trong ô Việt
đánh dấu ranh giới câu (`sent`).
