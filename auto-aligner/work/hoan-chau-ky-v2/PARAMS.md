# Tham số v2 (`scorer.json` của work dir)

`align` ghi các khoá này ở **cấp cao nhất** của `scorer.json`; `align` lần sau, `cpu.cpu_potentials` và UI đọc lại từ đó.
Khoá vắng = giá trị v1 (`scorer.LEGACY_PARAMS`), nên work dir v1 chạy y như cũ. Đọc bằng `scorer.params_from(meta)`.
Thứ tự ưu tiên của `align` CLI: cờ dòng lệnh > `scorer.json` (+ tham số lưới trong `04_signals.npz`) > v1.

| khoá | v2 | v1 (vắng) | ý nghĩa |
|---|---|---|---|
| `null_pot` | -5.0 | -5.0 | potential bead 0-1 / 1-0 |
| `cut_relief` | 1.5 | 1.5 | cộng lại cho mỗi đầu mút Việt giữa câu (prior cố định). (Pipeline v1 từng chạy 0.5, UI 1.5; v2 thống nhất 1.5.) |
| `merge_pen` | 3.0 | 3.0 | phạt mỗi câu Hán gộp thêm (a_gt1) |
| `quote_w` | 2.0 | 0 | trọng số prior của `quote_agree` (+1 Hán kết 」/』 và Việt kết ” ; −1 nếu chỉ một bên ; 0 nếu không bên nào). Áp cho cả 3 scorer full/noemb/nomt qua `model.prior` |
| `type_prior` | `smooth` | `onehot` | `smooth`: bỏ trọng số one-hot theo kiểu bead t{a}{b}, thay bằng `b_lin`, `b_sq` |
| `null_ctx_pot` | -10.0 | null (tắt) | potential 1-0 sâu hơn khi cả hai câu Hán láng giềng đều có bead tốt |
| `null_ctx_thr` | 0.0 | 0.0 | "bead tốt" = potential tốt nhất của hàng láng giềng ≥ ngưỡng này |
| `max_vi` | 12 | 8 | số vế Việt tối đa mỗi bead trong lưới |
| `max_zh` | 1 | 1 | số câu Hán tối đa mỗi bead (người dùng bắt buộc 1) |
| `max_d` | 4.0 | 4.0 | ngưỡng tỉa độ dài Gale–Church |
| `max_d_short` | 8.0 | null (= `max_d`) | ngưỡng nới cho Hán ≤ `short_zh` ký tự |
| `short_zh` | 20 | 20 | ngưỡng "Hán ngắn" |

Giao diện Python (tương thích ngược, tham số mới có mặc định):
- `scorer.fit_align(secs, groups, rounds, null_pot, l2, merge_pen, cut_relief, quote_w=0.0, type_prior="onehot", null_ctx=None)` — `null_ctx=(pot, thr)`.
- `scorer.run_sections(secs, pots, null_pot, links=None, null_ctx=None)`; `scorer.add_nulls(P, nulls, n, null_pot, null_ctx)` thêm bead null vào dict potential (dùng ở UI nếu tự dựng potential).
- `scorer.params_from(meta)`, `scorer.null_ctx_of(params)`.
- `cpu.cpu_potentials(work, sec, ..., max_d=None)`: `max_d=None` → đọc `scorer.json`; `max_vi`, `max_d_short`, `null_ctx` tự đọc. Prior (`quote_agree`, a_gt1, cut_mid) nằm trong `model.prior` đã lưu nên UI không cần tham số riêng khi gọi `model.logit`.
- UI refit (`fit_align`) cần truyền: `merge_pen, cut_relief, quote_w, type_prior, null_ctx=scorer.null_ctx_of(p)` từ `p = scorer.params_from(meta)`, và `null_pot=p["null_pot"]`; lưới lấy từ `04_signals.npz` (`signals.load_params`).
- `signals.load_saved` tự ánh xạ cột theo tên nếu file cũ thiếu cột mới (`quote_agree`, `b_lin`, `b_sq`, t19..t312 → 0).

Ghi chú: embedding span Việt dài 9–12 vế được **xấp xỉ** (tổng chuẩn hoá span-8 đầu + span phần còn lại; `signals.span_vi`), vì `emb.npz` chỉ có span ≤ 8 và chưa chạy lại bge-m3. Muốn chính xác: Kaggle `signals.py` với `SPAN_VI = 12`.

## Đề xuất 5 (thêm 2026-11-21; `swap.py`; khoá vắng = tắt)
| khoá | v2 | vắng | ý nghĩa |
|---|---|---|---|
| `swap_thr` | 2.0 | null (tắt) | pot tối thiểu của bead mutual-best nằm ngoài đường MAP để thành swap |
| `swap_k` | 3 | 3 | bead đó phải cách câu Hán đang giữ các vế ít nhất bấy nhiêu câu |
| `swap_near`, `swap_near_thr` | 4, 0.5 | 4, 0.5 | ứng viên yếu (không cần mutual-best) chỉ được nhận khi cách một swap đã nhận ≤ 4 câu/vế |
| `swap_pen` | 3.0 | 3.0 | phạt mỗi swap trong phép thử: (điểm DP mới + pot swap − phạt) phải lớn hơn điểm DP đơn điệu |
| `swap_rounds` | 2 | 2 | số lần dò lại |
| `extra_pot` | -2.0 | null (= `null_pot`) | pot của bead 0-1 trong vùng 校勘記 ghi bản Việt dài hơn |

Giao diện Python:
- `scorer.run_sections(..., swap_kw=swap.params_of(p), extra=...)`
- `scorer.section_P(s, pot, null_pot, null_ctx, extra)`
- `swap.run(n, m, P, ...)` → (kết quả của `align.run`, swaps)
- `swap.constrain(P, swaps)`
- `report.extra_ranges(work, secs)`
