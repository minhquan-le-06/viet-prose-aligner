# triage report

τ_auto = 0.9 (chưa hiệu chỉnh trên gold). LLM: `vllm:Qwen/Qwen3-14B-AWQ`.
Vùng bất định: 136, trả lời LLM dùng được: 136 (132 đúng luật ngay, 4 phải sửa, 9 giá trị/nhóm bị sửa hoặc bỏ; 0 trả lời đọc được nhưng không có đường trên lưới của vùng). LLM đổi cách nhóm: 123.

Prompt vùng: câu Hán H1..Hn (kèm MT) và đoạn Việt chia vế `[1]..[m]`; LLM trả số vế cuối của mỗi câu Hán (`{"ends": [...], "labels": [...]}`). Sửa: kẹp vào 0..m, cắt/bù cho đủ n số, số giảm thì nâng bằng số trước. Vùng không dùng được giữ bead MAP với trạng thái theo luật thường. Nhóm của LLM vẫn phải qua judge `ok` và (trùng MAP hoặc `p_llm` ≥ τ) mới thành `llm`.

## Trạng thái

| status | bead | đv Hán | đv Việt |
|---|---|---|---|
| auto | 433 (30.3%) | 535 | 467 |
| llm | 140 (9.8%) | 155 | 154 |
| human | 857 (59.9%) | 1116 | 888 |

## Judge trên bead posterior ≥ 0.9

265/787 (33.7%) bị judge chấm khác `ok`: OMISSION 192, MISSING 46, ADDITION 27

Nhãn judge trên toàn bộ bead: ok 966, OMISSION 343, ADDITION 65, MISSING 56

### 10 ví dụ posterior cao nhưng judge không ok

- **1.1 1-1** p=0.936 OMISSION: Thiếu tên 'An Tử' và không đề cập 'Trúc Lâm Đại Sĩ' trong văn Hán
  - 漢 安子山第一祖。
  - Vi VỊ TỔ THỨ NHẤT TRÚC LÂM ĐẠI SĨ Ở NÚI YÊN TỬ
- **1.1 1-1** p=1.000 OMISSION: Thiếu từ 'nghĩa là' hoặc 'chính là' để nhấn mạnh tính xác định
  - 漢 乃聖宗之子也。
  - Vi con của Thánh Tông,
- **1.1 3-1** p=1.000 OMISSION: Thiếu thông tin về sự kiện 'lên ngôi' trong văn bản Hán
  - 漢 戊寅年。二月。十二日。
  - Vi lên ngôi ngày 12 tháng 2 năm Mậu Dần (1278).
- **1.1 1-1** p=0.999 OMISSION: Bản Việt thiếu ý 'đã' hoặc 'thì' để hoàn chỉnh câu.
  - 漢 即位。
  - Vi Khi lên ngôi,
- **1.1 1-1** p=1.000 OMISSION: Thiếu ý 'của' hoặc 'vua' trong vế Hán
  - 漢 及出世。
  - Vi Đến khi vua sinh ra,
- **1.1 1-1** p=1.000 ADDITION: Thêm 'da' và 'ròng' không có trong văn Hán
  - 漢 色如黃金。
  - Vi màu da như vàng ròng,
- **1.1 1-1** p=0.998 MISSING: Vế Việt không tương ứng với vế Hán
  - 漢 皆不久。
  - Vi nhưng đều không được chấp thuận.
- **1.1 3-1** p=1.000 OMISSION: Thiếu thông tin về việc gả con gái cả và danh xưng 'Quốc mẫu'
  - 漢 元慈國母。長女配之。即欽慈太后也。
  - Vi Vua kết duyên với trưởng nữ của Nguyên Từ Quốc mẫu là Khâm Từ Thái hậu,
- **1.1 1-1** p=0.999 ADDITION: Bổ sung chi tiết 'ngủ trưa' không có trong văn Hán.
  - 漢 常於大內資福寺。
  - Vi Vua thường ngủ trưa ở chùa Tư Phúc trong đại nội,
- **1.1 2-1** p=0.998 OMISSION: Thiếu ý 'chú trọng tông phái tâm linh' từ văn Hán
  - 漢 旁招禪客。講究心宗。
  - Vi vua mời các khách Thiền đến giảng dạy tâm tông,

## 15 vùng LLM đổi cách nhóm

### vùng 0 (tiết 1.1)
MAP: 1-1 p=1.00 · 1-1 p=0.81 · 0-1 p=0.80 · 3-1 p=0.99 · 1-2 p=0.65 · 0-1 p=0.66 · 1-1 p=0.48 · 2-1 p=0.28 · 1-1 p=0.52 · 1-1 p=0.60 · 3-1 p=0.61 · 1-1 p=0.99

- **1-1 → human** (OMISSION)
  - 漢 即位。
  - Vi Khi lên ngôi,
- **1-1 → llm** (ok)
  - 漢 改元紹寶。
  - Vi vua đổi niên hiệu là Thiệu Bảo.
- **1-1 → human** (ok)
  - 漢 初元聖皇太后。
  - Vi Trước đó,
- **1-1 → human** (ok)
  - 漢 常夢神人授兩釧。
  - Vi Nguyên Thánh Hoàng Thái hậu nằm mộng thấy Thần nhân đưa cho hai lưỡi kiếm, bảo:
- **1-1 → human** (ok)
  - 漢 曰。
  - Vi “Có lệnh của Thượng đế,
- **1-1 → human** (ok)
  - 漢 上帝有勑聽汝自擇。
  - Vi cho phép người được chọn lấy”.
- **1-1 → human** (ok)
  - 漢 后不覺失喜。
  - Vi Vì ngẫu nhiên được cây kiếm ngắn,
- **1-1 → human** (ok)
  - 漢 偶
  - Vi Thái hậu bất giác mất vui,
- **1-1 → human** (ok)
  - 漢 得其短者。
  - Vi do đó có thai.
- **1-1 → human** (OMISSION)
  - 漢 由是有娠養胎之月。
  - Vi Những tháng dưỡng thai,
- **1-1 → human** (ADDITION)
  - 漢 不擇
  - Vi chẳng cần kiêng cữ,
- **2-1 → human** (ok)
  - 漢 胎忌。
  - 漢 厨進輒食。
  - Vi nhà bếp dâng thức gì Thái hậu cứ dùng như thường mà thai cũng chẳng sao,
- **2-1 → human** (ok)
  - 漢 而胎亦不損。
  - 漢 后覺有所祐然也。
  - Vi nên Thái hậu biết có nơi che chở.

### vùng 1 (tiết 1.1)
MAP: 1-1 p=1.00 · 0-1 p=0.60 · 1-1 p=0.60 · 3-1 p=0.82 · 1-1 p=0.99 · 1-3 p=0.80 · 1-1 p=0.82 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 擬入安子山。
  - Vi định vào núi Yên Tử,
- **1-1 → human** (ok)
  - 漢 至東究山塔寺。
  - Vi nhưng khi đến chùa Tháp,
- **1-1 → human** (ok)
  - 漢 天明。
  - Vi núi Đông Cứu thì trời vừa sáng,
- **1-1 → human** (ok)
  - 漢 困甚。
  - Vi lại vì quá mệt nên phải vào nghỉ trong tháp.
- **1-1 → human** (ok)
  - 漢 入憩塔中。
  - Vi Vị Tăng chùa ấy thấy vua tướng mạo khác thường,
- **1-1 → human** (ok)
  - 漢 寺僧見狀貌異常。
  - Vi liền đem thức ăn lên mời.
- **1-2 → human** (ADDITION)
  - 漢 爲之獻食首本作天明是日太后具以聞聖宗。
  - Vi Ngày hôm đó,
  - Vi Thái hậu đem chuyện ấy thuật lại đầy đủ với Thánh Tông.
- **1-2 → human** (ok)
  - 漢 勑羣臣四散尋索。
  - Vi Thánh Tông sai quần thần đi tìm khắp bốn phương,
  - Vi bất đắc dĩ vua phải trở về.
- **1-0 → human** (OMISSION)
  - 漢 不得已而自還。

### vùng 2 (tiết 1.1)
MAP: 1-1 p=1.00 · 1-1 p=0.78 · 1-3 p=0.62 · 1-1 p=0.98

- **1-1 → llm** (ok)
  - 漢 以其夢敍于聖宗。
  - Vi vua đem giấc mộng ấy thuật lại với Thánh Tông,
- **1-1 → llm** (ok)
  - 漢 甚加異之。
  - Vi Thánh Tông lấy làm lạ.
- **1-2 → human** (ok)
  - 漢 由是常甘蔬素不御葷膳。
  - Vi Do đó,
  - Vi vua thường dùng chay lạt,
- **1-2 → human** (ok)
  - 漢 龍顏羸瘦。
  - Vi chẳng ăn thức mặn,
  - Vi nên long nhan trở nên gầy yếu.

### vùng 4 (tiết 1.1)
MAP: 1-1 p=1.00 · 2-2 p=0.65 · 1-1 p=0.86 · 1-1 p=0.87 · 2-1 p=0.87 · 1-1 p=1.00

- **3-2 → human** (ok)
  - 漢 乃雲遊方外。
  - 漢 至布政寨。
  - 漢 立知見庵以居。
  - Vi Điều Ngự lại vân du đây đó,
  - Vi đến trại Bố Chính lập am Tri Kiến để cư trú.
- **1-2 → human** (ok)
  - 漢 甲辰十二年。
  - Vi Năm Giáp Thìn,
  - Vi niên hiệu Hưng Long thứ 12 (1304),
- **2-2 → human** (ok)
  - 漢 周行聚落。
  - 漢 化除淫祠。
  - Vi Điều Ngự đi khắp xóm làng,
  - Vi dạy dân chúng phá bỏ các dâm từ và thực hành thập thiện.
- **2-1 → human** (ok)
  - 漢 教行十善。
  - 漢 是年冬。
  - Vi Mùa đông năm ấy,

### vùng 5 (tiết 1.1)
MAP: 2-1 p=0.91 · 1-1 p=0.85 · 2-3 p=0.63 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 備禮迎駕。
  - Vi bá quan sắm lễ nghi đầy đủ đón rước xa giá của Điều Ngự,
- **1-1 → human** (ok)
  - 漢 王公百官。
  - Vi rồi cùng thọ giới pháp..
- **1-0 → human** (OMISSION)
  - 漢 同受戒法。
- **2-3 → human** (ADDITION)
  - 漢 後卓錫至靈山。
  - 漢 崇嚴寺。
  - Vi Đức
  - Vi Sau đó,
  - Vi Điều Ngự trác tích lại chùa Sùng Nghiêm núi Chí Linh,
- **1-1 → human** (OMISSION)
  - 漢 闡揚宗敎。
  - Vi xiển dương Thiền chỉ.

### vùng 6 (tiết 1.1)
MAP: 1-1 p=0.96 · 2-2 p=0.49 · 1-1 p=0.76 · 3-1 p=1.00

- **1-1 → human** (OMISSION)
  - 漢 拈香報恩罷。
  - Vi Điều Ngự niệm hương báo ân,
- **1-1 → human** (ok)
  - 漢 乃就座上首白槌云。
  - Vi lễ xong,
- **1-1 → human** (ok)
  - 漢 云。
  - Vi bước lên pháp tòa,
- **1-1 → human** (MISSING)
  - 漢 如彼調御。
  - Vi đánh chuông, nói:
- **1-1 → human** (ok)
  - 漢 乃云釋迦文佛。
  - Vi “Đức Điều Ngự Thích Ca Văn Phật vì một việc lớn mà xuất hiện trong đời,
- **1-0 → human** (OMISSION)
  - 漢 爲一大事。
- **1-0 → human** (OMISSION)
  - 漢 出現于世。

### vùng 7 (tiết 1.1)
MAP: 1-1 p=0.95 · 0-1 p=0.84 · 1-1 p=0.88 · 2-5 p=0.65 · 1-1 p=0.89 · 1-0 p=0.79 · 1-1 p=0.86 · 3-1 p=0.59 · 1-1 p=0.65 · 1-0 p=0.43 · 1-1 p=0.78 · 1-1 p=0.97 · 3-1 p=0.77 · 1-1 p=0.79 · 3-1 p=0.45 · 1-1 p=0.85 · 1-1 p=0.85 · 1-0 p=0.75 · 1-1 p=0.89 · 3-1 p=0.93

- **1-1 → human** (OMISSION)
  - 漢 復擊一下云。
  - Vi Lại đánh một tiếng chuông nữa,
- **1-1 → human** (ok)
  - 漢 莫有底麼。
  - Vi ngài tiếp:
- **1-1 → human** (ok)
  - 漢 出來出來僧問如何是佛。
  - Vi Chẳng có cái đó sao?
- **1-1 → human** (ok)
  - 漢 曰。
  - Vi Đưa ra đi!
- **1-1 → human** (ok)
  - 漢 認著依前還不是。
  - Vi Đưa ra đi!
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Vị Tăng bước ra hỏi:
- **1-1 → llm** (ok)
  - 漢 如何是法。
  - Vi Thế nào là Phật?
- **1-1 → llm** (ok)
  - 漢 曰。
  - Vi Điều Ngự đáp:
- **1-1 → llm** (ok)
  - 漢 認著依前還不是。
  - Vi Chấp nhận như xưa là không đúng.
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Thế nào là pháp?
- **1-1 → human** (ok)
  - 漢 畢竟如何。
  - Vi Chấp nhận như xưa là không đúng.
- **1-1 → human** (ok)
  - 漢 曰。
  - Vi Rốt cuộc như thế nào?
- **1-1 → llm** (ok)
  - 漢 八字打開分付了。
  - Vi Tám chữ tháo tung giao phó hết,
- **1-1 → llm** (ok)
  - 漢 更無餘事可呈君。
  - Vi Còn điều chi nữa nói cùng ông?
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Thế nào là Tăng?
- **1-1 → human** (ok)
  - 漢 如何是僧。
  - Vi Chấp nhận như xưa là không đúng.
- **1-1 → human** (ok)
  - 漢 曰。
  - Vi Rốt cuộc như thế nào?
- **1-1 → human** (ok)
  - 漢 認著依前還不是。
  - Vi Tám chứ tháo tung giao phó hết,
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Còn điều chi nữa nói cùng ông?
- **1-1 → human** (ok)
  - 漢 畢竟如何。
  - Vi Thế nào là một việc hướng thượng?
- **7-1 → human** (ok)
  - 漢 曰。
  - 漢 八字打開分付了。
  - 漢 更無餘事可呈君。
  - 漢 進云。
  - 漢 如何是向上一事。
  - 漢 曰。
  - 漢 拄杖頭挑日月。
  - Vi Khèo nhật nguyệt trên đầu tích trượng.
- **1-0 → human** (OMISSION)
  - 漢 進云。

### vùng 8 (tiết 1.1)
MAP: 1-1 p=0.99 · 3-1 p=0.72 · 1-1 p=0.79 · 3-1 p=0.79 · 1-1 p=0.92

- **2-1 → human** (ok)
  - 漢 用舊公案作麼。
  - 漢 曰。
  - Vi Dùng công án cũ mà làm gì?
- **1-1 → human** (ok)
  - 漢 一回拈出一回新。
  - Vi Mỗi lần dùng đến lại thành mới tinh.
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Thế nào là truyền riêng ngoài giáo điển?
- **3-1 → human** (ok)
  - 漢 如何是敎外別傳。
  - 漢 曰。
  - 漢 蝦蟆跳不出斗。
  - Vi Con ănh ương nhảy không khỏi cái đấu.
- **2-1 → human** (ok)
  - 漢 進云。
  - 漢 出後如何。
  - Vi Sau khi nhảy khỏi thì sao?

### vùng 9 (tiết 1.1)
MAP: 1-1 p=0.99 · 1-2 p=0.79 · 1-0 p=0.67 · 1-1 p=0.86 · 1-1 p=0.99

- **1-1 → llm** (ok)
  - 漢 調御乃抗聲曰。
  - Vi Điều Ngự lớn tiếng quát:
- **1-2 → llm** (ok)
  - 漢 瞎漢見箇什麽。
  - Vi Gã mù kia,
  - Vi thấy được cái gì đấy?
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Tôn đức gạt người ta làm gì?
- **2-1 → human** (ok)
  - 漢 大尊德嚇人作麼。
  - 漢 調御乃噓噓。
  - Vi Điều Ngự hừ hừ.

### vùng 10 (tiết 1.1)
MAP: 1-1 p=1.00 · 3-5 p=0.78 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 兩喝。
  - Vi thế là hai tiếng hét,
- **1-1 → llm** (ok)
  - 漢 畢竟作麼生。
  - Vi vậy rốt cuộc thế nào?
- **1-1 → human** (ok)
  - 漢 速道速道。
  - Vi Nói mau!
- **1-3 → human** (ok)
  - 漢 僧擬議調御復一喝云。
  - Vi Nói mau!
  - Vi Vị Tăng đắn đo toan nói.
  - Vi Điều Ngự lại hét một tiếng, nói:
- **1-1 → llm** (ok)
  - 漢 這野狐精。
  - Vi Con chồn hoang kia,

### vùng 11 (tiết 1.1)
MAP: 1-1 p=1.00 · 1-1 p=0.53 · 0-1 p=0.53 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 今在甚麽處。
  - Vi bây giờ ở đâu?
- **1-1 → human** (OMISSION)
  - 漢 僧禮退問。
  - Vi Vị Tăng đành lễ rút lui.
- **1-2 → human** (ok)
  - 漢 大德勤苦修行久經歲服。
  - Vi Một vị Tăng khác hỏi:
  - Vi Đại đức cần khổ tu hành trải nhiều năm tháng,

### vùng 12 (tiết 1.1)
MAP: 1-1 p=0.99 · 1-0 p=0.97 · 1-1 p=0.98 · 1-1 p=0.81 · 1-0 p=0.67 · 3-1 p=0.85 · 1-1 p=0.88 · 1-1 p=0.99

- **1-0 → human** (OMISSION)
  - 漢 也得六通。
- **1-1 → human** (ok)
  - 漢 進三云。
  - Vi Cũng được lục thông.
- **1-1 → llm** (ok)
  - 漢 五通則且置。
  - Vi Ngũ thông tạm gác lại,
- **1-1 → llm** (ok)
  - 漢 如何是他心通。
  - Vi còn tha tâm thông như thế nào?
- **1-1 → human** (ok)
  - 漢 曰。
  - Vi Trong bấy nhiêu quốc độ (nhiều như cát sông Hằng) ấy có bao nhiêu thứ tâm Như Lai thấy hết,
- **1-0 → human** (OMISSION)
  - 漢 爾所國土。
- **1-0 → human** (OMISSION)
  - 漢 若干種心。
- **2-1 → human** (ok)
  - 漢 如來悉知。
  - 漢 如來悉見。
  - Vi Như Lai biết hết.
- **1-1 → human** (OMISSION)
  - 漢 僧竪起拳頭云。
  - Vi Vị Tăng đưa nắm tay lên hỏi:

### vùng 13 (tiết 1.1)
MAP: 1-1 p=0.99 · 1-1 p=0.61 · 1-1 p=0.59 · 3-1 p=1.00

- **1-0 → human** (OMISSION)
  - 漢 如有如無。
- **1-1 → human** (ok)
  - 漢 非空非色。
  - Vi dường như không,
- **1-0 → human** (OMISSION)
  - 漢 問。
- **2-2 → human** (ok)
  - 漢 昔僧問瑯琊和尚。
  - 漢 清淨本然。
  - Vi chẳng phải không,
  - Vi chẳng phải sắc.
- **1-1 → human** (ok)
  - 漢 云何忽生山河大地。
  - Vi Xưa kia có vị Tăng hỏi Hòa thượng Lang Gia câu “Cái bản thể thanh tịnh vì sao bỗng sinh ra đất đai sông núi?”,

### vùng 14 (tiết 1.1)
MAP: 1-1 p=0.99 · 3-1 p=0.80 · 1-1 p=1.00

- **1-0 → human** (OMISSION)
  - 漢 意旨是如何。
- **1-1 → human** (ok)
  - 漢 曰。
  - Vi ý chỉ ấy thế nào?
- **1-1 → human** (ok)
  - 漢 大似漁船出海。
  - Vi Tựa hồ thuyền chài ra bể.
- **1-0 → human** (OMISSION)
  - 漢 進云。
- **1-1 → llm** (ok)
  - 漢 此意如何。
  - Vi Ý nghĩa này thế nào?

### vùng 15 (tiết 1.1)
MAP: 3-1 p=0.99 · 1-1 p=0.88 · 1-0 p=0.58 · 1-1 p=0.70 · 1-1 p=1.00

- **1-0 → human** (OMISSION)
  - 漢 曰。
- **2-1 → human** (ok)
  - 漢 誰知遠煙浪別有好商量。
  - 漢 問。
  - Vi Ai biết được nơi khói sóng xa xôi lại có việc đáng bàn luận.
- **1-1 → llm** (ok)
  - 漢 如何是過去佛家風。
  - Vi Gia phong của Phật quá khứ thế nào?
- **2-1 → human** (ok)
  - 漢 曰。
  - 漢 園林寂寞無人管。
  - Vi Vườn rừng vắng bóng người chăm sóc,
- **1-1 → llm** (ok)
  - 漢 李白桃紅自在華。
  - Vi Lý trắng đào hồng vẫn nở hoa.

