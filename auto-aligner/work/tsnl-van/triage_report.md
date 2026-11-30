# triage report

τ_auto = 0.9 (chưa hiệu chỉnh trên gold). LLM: `vllm:Qwen/Qwen3-14B-AWQ`.
Vùng bất định: 23, trả lời LLM dùng được: 0 (0 đúng luật ngay, 0 phải sửa, 0 giá trị/nhóm bị sửa hoặc bỏ; 0 trả lời đọc được nhưng không có đường trên lưới của vùng). LLM đổi cách nhóm: 0.

Prompt vùng: câu Hán H1..Hn (kèm MT) và đoạn Việt chia vế `[1]..[m]`; LLM trả số vế cuối của mỗi câu Hán (`{"ends": [...], "labels": [...]}`). Sửa: kẹp vào 0..m, cắt/bù cho đủ n số, số giảm thì nâng bằng số trước. Vùng không dùng được giữ bead MAP với trạng thái theo luật thường. Nhóm của LLM vẫn phải qua judge `ok` và (trùng MAP hoặc `p_llm` ≥ τ) mới thành `llm`.

## Trạng thái

| status | bead | đv Hán | đv Việt |
|---|---|---|---|
| auto | 59 (26.3%) | 64 | 66 |
| llm | 0 (0.0%) | 0 | 0 |
| human | 165 (73.7%) | 243 | 471 |

## Judge trên bead posterior ≥ 0.9

39/98 (39.8%) bị judge chấm khác `ok`: OMISSION 28, MISSING 8, ADDITION 3

Nhãn judge trên toàn bộ bead: ok 95, OMISSION 76, MISSING 36, ADDITION 17

### 10 ví dụ posterior cao nhưng judge không ok

- **1.1 1-1** p=0.994 OMISSION: Thiếu từ 'các' trước 'môn đệ' và không đề cập 'cửa phụ'
  - 漢 次門僧侍立。
  - Vi môn đệ sau trước đứng hầu.
- **1.1 1-1** p=0.989 ADDITION: Thêm 'pháp thân' không có trong văn Hán
  - 漢 無穢垢念是清淨身。
  - Vi Không có niệm nhơ bẩn tức là pháp thân thanh tịnh.
- **1.1 1-1** p=1.000 OMISSION: Bản Việt thiếu ý 'vốn dĩ chẳng có gì' và không trọn vẹn nghĩa so với bản Hán.
  - 漢 本來無垢淨。
  - Vi Xưa nay không bẩn, sạch, Bẩn,
- **1.1 1-1** p=1.000 OMISSION: Thiếu từ 'bẩn' và 'tổng' trong bản dịch Việt.
  - 漢 垢淨總虛名。
  - Vi sạch đều hư danh.
- **1.1 1-1** p=0.990 MISSING: Vế Việt không tương ứng với vế Hán
  - 漢 潙山道。
  - Vi Quy Sơn nói:
- **1.1 1-1** p=0.965 OMISSION: Thiếu ý 'ngân vang' và 'tàn' từ câu Hán
  - 漢 紅稻咏殘鸚鵡粒。
  - Vi Nếp hồng mổ lụi hạt anh vũ,
- **1.1 2-8** p=0.977 OMISSION: Thiếu phần giải thích về 'ý chỉ' của Nam Tuyền và kết thúc không đầy đủ
  - 漢 進云。昔悉達太子入天神廟神像拜足其事如何師云開拳元是掌捏目又千差問南泉賣身意旨如何師云正未賣命。
  - Vi Lại nói: Xưa Thái tử Tất Đạt Đa vào miếu Thiên Thần, tượng thần sụp lạy dưới chân, việc ấy thế nào? Sư đáp: Xòe ra vẫn một bàn tay, Ấn vào mắt đã hóa ngay nghìn hình. Hỏi: Nam Tuyền bán mình,
- **1.1 1-1** p=0.996 OMISSION: Thiếu ý 'cười lớn' trong bản dịch Việt.
  - 漢 大笑起來。
  - Vi Trỗi dậy cả cười,
- **1.1 2-8** p=1.000 OMISSION: Bản Việt thiếu nội dung 'đáng tiếc khi Sư Tiến Vân phải sống cuộc đời như vậy' và phần cuối 'Sư đáp:' không khớp với văn bản Hán.
  - 漢 大似狗子意旨如何師云這老漢用得捏聚掃蕩之機然可惜許進云師作麽生。師云。
  - Vi “Lớn như con chó”, đó là ý gì? Sư đáp: Lão ấy đã nắm được cái cơ rũ sạch lâng lâng. Nhưng có điều đáng tiếc. Lại hỏi: Còn ý Sư thế nào? Sư đáp:
- **1.1 1-1** p=1.000 OMISSION: Thiếu từ 'kia' trong bản dịch Việt so với bản dịch máy và văn bản Hán.
  - 漢 狗子。
  - Vi Con chó.

## 15 vùng LLM đổi cách nhóm

