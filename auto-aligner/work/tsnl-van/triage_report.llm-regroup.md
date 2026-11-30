# triage report

τ_auto = 0.9 (chưa hiệu chỉnh trên gold). LLM: `vllm:Qwen/Qwen3-14B-AWQ`.
Vùng bất định: 23, trả lời LLM dùng được: 23 (22 đúng luật ngay, 1 phải sửa, 1 giá trị/nhóm bị sửa hoặc bỏ; 0 trả lời đọc được nhưng không có đường trên lưới của vùng). LLM đổi cách nhóm: 22.

Prompt vùng: câu Hán H1..Hn (kèm MT) và đoạn Việt chia vế `[1]..[m]`; LLM trả số vế cuối của mỗi câu Hán (`{"ends": [...], "labels": [...]}`). Sửa: kẹp vào 0..m, cắt/bù cho đủ n số, số giảm thì nâng bằng số trước. Vùng không dùng được giữ bead MAP với trạng thái theo luật thường. Nhóm của LLM vẫn phải qua judge `ok` và (trùng MAP hoặc `p_llm` ≥ τ) mới thành `llm`.

## Trạng thái

| status | bead | đv Hán | đv Việt |
|---|---|---|---|
| auto | 31 (10.4%) | 35 | 31 |
| llm | 29 (9.8%) | 31 | 29 |
| human | 237 (79.8%) | 241 | 477 |

## Judge trên bead posterior ≥ 0.9

25/70 (35.7%) bị judge chấm khác `ok`: OMISSION 18, MISSING 7

Nhãn judge trên toàn bộ bead: ok 204, ADDITION 47, OMISSION 35, MISSING 11

### 10 ví dụ posterior cao nhưng judge không ok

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
- **1.1 1-1** p=0.996 OMISSION: Thiếu ý 'cười lớn' trong bản dịch Việt.
  - 漢 大笑起來。
  - Vi Trỗi dậy cả cười,
- **1.1 2-8** p=1.000 OMISSION: Bản Việt thiếu nội dung 'đáng tiếc khi Sư Tiến Vân phải sống cuộc đời như vậy' và phần cuối 'Sư đáp:' không khớp với văn bản Hán.
  - 漢 大似狗子意旨如何師云這老漢用得捏聚掃蕩之機然可惜許進云師作麽生。師云。
  - Vi “Lớn như con chó”, đó là ý gì? Sư đáp: Lão ấy đã nắm được cái cơ rũ sạch lâng lâng. Nhưng có điều đáng tiếc. Lại hỏi: Còn ý Sư thế nào? Sư đáp:
- **1.1 1-1** p=1.000 OMISSION: Thiếu từ 'kia' trong bản dịch Việt so với bản dịch máy và văn bản Hán.
  - 漢 狗子。
  - Vi Con chó.
- **1.1 1-1** p=0.996 MISSING: Vế Việt không tương ứng với vế Hán
  - 漢 進云。
  - Vi Lại hỏi:
- **1.1 1-1** p=0.990 MISSING: Vế Việt không tương ứng với vế Hán
  - 漢 進云。
  - Vi Lại hỏi:
- **1.1 1-1** p=0.919 MISSING: Vế Việt không tương ứng với vế Hán
  - 漢 師云。
  - Vi Sư đáp:

## 15 vùng LLM đổi cách nhóm

### vùng 0 (tiết 1.1)
MAP: 1-1 p=0.45 · 0-1 p=0.41 · 1-1 p=0.89 · 1-1 p=0.99

- **1-0 → human** (OMISSION)
  - 漢 工對機。
- **1-2 → human** (OMISSION)
  - 漢 一日師燕居。
  - Vi TÙY THEO CƠ DUYÊN MÀ ỨNG ĐỐI
  - Vi Một hôm,
- **1-2 → human** (ok)
  - 漢 次門僧侍立。
  - Vi sư Tuệ Trung rảnh rang,
  - Vi môn đệ sau trước đứng hầu.

### vùng 1 (tiết 1.1)
MAP: 1-1 p=1.00 · 1-1 p=0.80 · 2-1 p=0.53 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 時有僧問。
  - Vi Bấy giờ có một vị sư hỏi:
- **1-1 → human** (OMISSION)
  - 漢 唘杏上士。
  - Vi – Bạch Thượng sĩ.
- **1-1 → human** (ok)
  - 漢 某。
  - Vi Tôi cho rằng sống chết là việc lớn,
- **2-1 → human** (ok)
  - 漢 為生死事大。
  - 漢 無常迅速。
  - Vi vô thường và mau lẹ.

### vùng 2 (tiết 1.1)
MAP: 1-1 p=0.96 · 1-1 p=0.67 · 1-1 p=0.70 · 3-7 p=0.30 · 1-1 p=0.93

- **1-1 → llm** (ok)
  - 漢 死從何去。
  - Vi Chết rồi sẽ đi đâu?
- **1-1 → human** (MISSING)
  - 漢 師云。
  - Vi Sư đáp:
- **2-2 → human** (ok)
  - 漢 長空縱使雙飛轂。
  - 漢 巨海何妨一點漚。
  - Vi Đối vành luân chuyển giữa bầu trời,
  - Vi Biển cả lo gì chút bọt trôi.
- **1-5 → human** (ok)
  - 漢 進云如何是道師云道不在問問不在道。
  - Vi Lại hỏi:
  - Vi – Thế nào là đạo?
  - Vi Sư đáp:
  - Vi – Đạo không ở trong câu hỏi.
  - Vi Câu hỏi không ở trong đạo.
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Lại hỏi:
- **1-1 → llm** (ok)
  - 漢 古德云。
  - Vi Hàng đại đức xưa nói:

### vùng 3 (tiết 1.1)
MAP: 1-1 p=0.99 · 1-1 p=0.47 · 0-1 p=0.45 · 1-1 p=0.65 · 1-1 p=0.94 · 1-1 p=0.82 · 2-1 p=0.80 · 1-1 p=0.99 · 2-8 p=0.37 · 3-6 p=0.12 · 2-4 p=0.44 · 1-1 p=0.69 · 3-6 p=0.62 · 1-1 p=0.89 · 3-4 p=0.50 · 1-1 p=0.99

- **1-1 → llm** (ok)
  - 漢 無心是道。
  - Vi “Vô tâm tức là đạo”,
- **1-1 → llm** (ok)
  - 漢 是否師云。
  - Vi đúng chăng?
- **1-2 → human** (ok)
  - 漢 無心不是道。
  - Vi Sư đáp:
  - Vi Vô tâm nào phải đạo,
- **1-1 → llm** (ok)
  - 漢 無道亦無心。
  - Vi Vô đạo cũng vô tâm.
- **1-1 → llm** (ok)
  - 漢 又云。
  - Vi Sư lại nói tiếp:
- **1-1 → human** (ok)
  - 漢 若他說無心是道。
  - Vi Nếu họ bảo “Vô tâm là đạo” thì tất cả cây cỏ đều là đạo cả sao?
- **1-2 → human** (ok)
  - 漢 卽一切草木皆是道。
  - Vi Bằng ngược lại nói “Vô tâm không phải là đạo”,
  - Vi thì sao còn nói chuyện “hữu”,
- **1-1 → human** (ok)
  - 漢 若卻說無心不是道。
  - Vi “vô” làm gì?
- **1-1 → human** (ok)
  - 漢 何假說有無聽吾偈曰。
  - Vi Hãy nghe bài kệ của ta:
- **1-4 → human** (ok)
  - 漢 本無心無道有道不無心心道元虚寂何處更追尋。
  - Vi Vốn không tâm không đạo,
  - Vi Có đạo chẳng không tâm.
  - Vi Tâm, đạo là hư tịch,
  - Vi Biết nơi nào truy tầm?
- **1-2 → human** (ok)
  - 漢 僧豁然頒旨。
  - Vi Môn tăng bừng tỉnh,
  - Vi lĩnh ý,
- **1-1 → human** (ok)
  - 漢 禮拜退。
  - Vi vái lui ra.
- **1-3 → human** (ok)
  - 漢 問啓答上士如何是佛法大意師云鰲頭打浪蟭螟眼。
  - Vi Hỏi: Bạch Thượng sĩ.
  - Vi Thế nào là đại ý của Phật pháp?
  - Vi Sư đáp:
- **1-4 → human** (ok)
  - 漢 鵬翼搏風螻蟻腸。
  - Vi Đầu ngao vỗ sóng,
  - Vi mắt sâu bọ,
  - Vi Cánh bằng lướt gió,
  - Vi ruột kiến trùng.
- **1-2 → human** (ok)
  - 漢 進云。
  - Vi Lại hỏi:
  - Vi Như vậy thì người học đạo là thế nào để bước vào nơi đó?
- **1-3 → human** (ok)
  - 漢 恁麼則學人得入頭處。
  - Vi Sư đáp:
  - Vi Gãi ngứa phải đâu ngứa của người,
  - Vi Đói ăn chính thật bụng nhà ngươi.
- **1-2 → human** (ok)
  - 漢 師曰。
  - Vi Lại hỏi:
  - Vi Thế nào là thanh tịnh Pháp thân?
- **1-3 → human** (ok)
  - 漢 爬疥非他疥饑飡只汝飡進云如何是清淨法身。
  - Vi Sư đáp:
  - Vi Ra vào trong nước đái trâu,
  - Vi Chui rúc giữa đống phân ngựa.
- **1-2 → human** (ok)
  - 漢 師日。
  - Vi Lại hỏi:
  - Vi Vậy làm thế nào mà chứng ngộ được?
- **5-2 → human** (ok)
  - 漢 出入牛洩內。
  - 漢 鑽研馬糞中。
  - 漢 進云。
  - 漢 恁麼則證入去也師云。
  - 漢 無穢垢念是清淨身。
  - Vi Sư đáp:
  - Vi Không có niệm nhơ bẩn tức là pháp thân thanh tịnh.

### vùng 4 (tiết 1.1)
MAP: 1-1 p=0.99 · 2-1 p=0.81 · 1-1 p=0.82 · 1-1 p=0.81 · 1-1 p=0.97

- **1-1 → human** (MISSING)
  - 漢 潙山道。
  - Vi Quy Sơn nói:
- **1-1 → human** (ok)
  - 漢 老僧百年後。
  - Vi “Trăm năm sau lão tăng này sẽ xuống núi làm con trâu nước”.
- **1-1 → human** (ok)
  - 漢 向山下作一頭水牯牛。
  - Vi Ý nghĩa thế nào?
- **2-1 → human** (ok)
  - 漢 意旨如何。
  - 漢 師云。
  - Vi Sư đáp:
- **1-1 → human** (OMISSION)
  - 漢 紅稻咏殘鸚鵡粒。
  - Vi Nếp hồng mổ lụi hạt anh vũ,

### vùng 5 (tiết 1.1)
MAP: 2-8 p=0.98 · 3-6 p=0.35 · 2-3 p=0.63 · 1-1 p=0.99 · 3-7 p=0.71 · 1-1 p=0.89 · 1-1 p=0.81 · 2-8 p=0.38 · 2-4 p=0.36 · 1-1 p=0.67 · 1-1 p=0.99

- **1-0 → human** (OMISSION)
  - 漢 進云。
- **2-8 → human** (ok)
  - 漢 昔悉達太子入天神廟神像拜足其事如何師云開拳元是掌捏目又千差問南泉賣身意旨如何師云正未賣命。
  - 漢 意旨如何。
  - Vi Lại nói:
  - Vi Xưa Thái tử Tất Đạt Đa vào miếu Thiên Thần,
  - Vi tượng thần sụp lạy dưới chân,
  - Vi việc ấy thế nào?
  - Vi Sư đáp:
  - Vi Xòe ra vẫn một bàn tay,
  - Vi Ấn vào mắt đã hóa ngay nghìn hình.
  - Vi Hỏi: Nam Tuyền bán mình,
- **1-0 → human** (ok)
  - 漢 僧無語。
- **1-0 → human** (ok)
  - 漢 師喝出。
- **1-0 → human** (ok)
  - 漢 問水潦和尙。
- **1-0 → human** (ok)
  - 漢 初參馬祖。
- **3-3 → human** (ok)
  - 漢 問西來意。
  - 漢 祖一蹬蹋倒潦起來大悟拊掌呵呵大笑意作麽生。
  - 漢 師云。
  - Vi ý nghĩa thế nào?
  - Vi Sư hỏi lại:
  - Vi Còn lúc chưa bán mình,
- **3-1 → human** (ok)
  - 漢 龍象蹴蹬。
  - 漢 非驢所堪。
  - 漢 進云。
  - Vi thì ý nghĩ thế nào?
- **6-9 → human** (ok)
  - 漢 後示眾道。
  - 漢 自從一喫馬師蹬直到如今笑不休。
  - 漢 又作麽生。
  - 漢 師云眞獅子之哮吼非野犴之號鳴進云學人不會師以偈示之。
  - 漢 一踏躋倒。
  - 漢 誰解尋討。
  - Vi Môn tăng không đáp được.
  - Vi Sư quát lên,
  - Vi và đi ra.
  - Vi Hỏi:
  - Vi Hòa thượng Thủy Lạo lần đầu tiên đến tham bái Mã Tổ,
  - Vi hỏi về ý nghĩa việc “từ phương Tây tới”.
  - Vi Tổ liền đạp cho một đạp ngã nhào.
  - Vi Thủy Lạo ngồi dậy,
  - Vi bừng tỉnh,
- **0-1 → human** (ADDITION)
  - Vi vỗ tay cười ha ha.
- **0-1 → human** (ADDITION)
  - Vi Vậy là ý thế nào?
- **0-1 → human** (ADDITION)
  - Vi Sư đáp:
- **0-1 → human** (ADDITION)
  - Vi Cái đạp của rồng voi,
- **0-1 → human** (ADDITION)
  - Vi Sức lừa nào chịu nổi.
- **0-1 → human** (ADDITION)
  - Vi Lại hỏi:
- **0-1 → human** (ADDITION)
  - Vi – Về sau,
- **0-1 → human** (ADDITION)
  - Vi mỗi khi gợi bảo cho học trò,
- **0-1 → human** (ADDITION)
  - Vi Thủy Lạo nói:
- **0-1 → human** (ADDITION)
  - Vi “Từ khi ăn đạp của Mã Tổ.
- **0-1 → human** (ADDITION)
  - Vi Cười đến bây giờ vẫn chưa thôi”.
- **0-1 → human** (ADDITION)
  - Vi Thế là ý nghĩa gì?
- **0-1 → human** (ADDITION)
  - Vi Sư đáp:
- **0-1 → human** (ADDITION)
  - Vi Quả thật tiếng gầm sư tử,
- **0-1 → human** (ADDITION)
  - Vi Phải đâu giọng rú cáo đồng.
- **0-1 → human** (ADDITION)
  - Vi Lại hỏi:
- **0-1 → human** (ADDITION)
  - Vi – Đệ tử không hiểu.
- **0-1 → human** (ADDITION)
  - Vi Sư bèn đọc bài kệ để gợi ý:
- **0-1 → human** (ADDITION)
  - Vi Một đạp ngã nhào,
- **0-1 → human** (ADDITION)
  - Vi Ai hay giảng rõ.

### vùng 6 (tiết 1.1)
MAP: 1-1 p=1.00 · 2-4 p=0.28 · 3-4 p=0.23 · 2-8 p=0.86 · 1-1 p=0.92 · 1-5 p=0.82 · 1-5 p=0.76 · 1-1 p=0.83 · 2-4 p=0.63 · 1-1 p=0.75 · 1-1 p=0.72 · 1-1 p=0.79 · 1-1 p=0.80 · 1-1 p=1.00

- **1-1 → human** (OMISSION)
  - 漢 大笑起來。
  - Vi Trỗi dậy cả cười,
- **1-1 → human** (ok)
  - 漢 增生懊惱。
  - Vi Lại sinh buồn khổ.
- **1-2 → human** (ok)
  - 漢 要識西來馬駒喫草
  - Vi Hiểu lẽ “Tây sang”,
  - Vi Ngựa tơ ăn cỏ.
- **1-1 → human** (ok)
  - 漢 僧禮退。
  - Vi Môn tăng vái,
- **1-2 → human** (ok)
  - 漢 問啓咨上士。
  - Vi lui ra.
  - Vi Hỏi: – Dám bạch Thượng sĩ:
- **1-2 → human** (ok)
  - 漢 靑靑翠竹總是法身。
  - Vi “Trúc xanh biêng biếc,
  - Vi Thảy đều pháp thân”,
- **1-7 → human** (ok)
  - 漢 是否師云沙彌昨日飱溪笋莫是如今汝法身進云鬱鬱黃花無非般若意作麽生。
  - Vi đúng chăng?
  - Vi Sư đáp:
  - Vi Sa Di măng suối chén ngày xưa,
  - Vi Nào phải pháp thân người hiện giờ.
  - Vi Lại hỏi:
  - Vi “Rực rỡ hoa vàng,
  - Vi đều là bát nhã” ý nghĩa thế nào?”
- **1-1 → human** (ok)
  - 漢 師云。
  - Vi Sư đáp:
- **1-7 → human** (ok)
  - 漢 桃花不是菩提樹。
  - Vi Bồ Đề nào phải ở hoa đào,
  - Vi Giác ngộ Linh Vân,
  - Vi hỏi cớ sao?
  - Vi Lại hỏi:
  - Vi Có ba vị sư trưởng đi vân du các nơi,
  - Vi giữa đường gặp một con hổ,
  - Vi ai nấy đều đi qua cạnh nó.
- **1-6 → human** (ok)
  - 漢 何事靈雲入道場進云有三酋阿師行腳大路逢一虎各從虎邊過時如何師云。
  - Vi Bấy giờ như thế nào?
  - Vi Sư đáp:
  - Vi Gió xao,
  - Vi hoa rậm quản gì,
  - Vi Trăng chìm tận đáy,
  - Vi nào vì suối sâu.
- **1-3 → human** (ok)
  - 漢 風吹不礙花閒密。
  - Vi Lại hỏi:
  - Vi Quy Tông nói:
  - Vi “Lớn tựa con mèo”,
- **1-3 → human** (ok)
  - 漢 月落無妨澗底深。
  - Vi đó là ý gì?
  - Vi Sư đáp:
  - Vi Miệng nói không bằng mình gặp.
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Lại hỏi:
- **6-1 → human** (ok)
  - 漢 歸宗道大似猫兒。
  - 漢 意作麽生。
  - 漢 師云。
  - 漢 口說不是身逢。
  - 漢 進云。
  - 漢 智堅道。
  - Vi Trí Kiên nói:

### vùng 7 (tiết 1.1)
MAP: 2-8 p=0.91 · 1-0 p=0.37 · 3-5 p=0.35 · 1-1 p=0.90 · 1-1 p=0.89 · 1-1 p=0.98

- **1-4 → human** (ok)
  - 漢 是箇大蟲意旨如何師云腳跟不點地問香嚴通三藏敎為什麽事不現前師云長房持竹杖。
  - Vi “Đó là con trùng lớn”,
  - Vi đó là ý gì?
  - Vi Sư đáp:
  - Vi Chân không chấm đất.
- **1-0 → human** (OMISSION)
  - 漢 進云。
- **3-6 → human** (ok)
  - 漢 擊竹志所知。
  - 漢 意作麽生。
  - 漢 師云。
  - Vi Hỏi: Hương Nghiêm lầu thông Tam Tạng,
  - Vi tại sao sự việc không hiện ra trước mắt?
  - Vi Sư đáp:
  - Vi Trường Phòng cầm gậy trúc.
  - Vi Lại hỏi:
  - Vi Nghe tiếng đánh vào trúc mà quên hết điều hiểu biết ý nghĩa thế nào?
- **4-6 → human** (ok)
  - 漢 漁父失金梭進云。
  - 漢 如何是法身。
  - 漢 師云。
  - 漢 池邊看兩箇。
  - Vi Sư đáp:
  - Vi Ông chài mất cái thoi dệt cửi vàng.
  - Vi Lại hỏi:
  - Vi Thế nào là Pháp thân?
  - Vi Sư đáp:
  - Vi Bên ao thấy một đôi,

### vùng 8 (tiết 1.1)
MAP: 1-1 p=0.93 · 2-1 p=0.76 · 2-7 p=0.71 · 1-1 p=0.99

- **1-1 → llm** (ok)
  - 漢 珠稱琥珀天。
  - Vi Ngọc xưng tên hổ phách.
- **1-1 → human** (ok)
  - 漢 問。
  - Vi Hỏi: Phật Thế Tôn nói:
- **1-2 → human** (ok)
  - 漢 世尊道。
  - Vi “Suốt bốn mươi chín năm nay,
  - Vi ta chưa hề nói một tiếng nào”,
- **1-4 → human** (ok)
  - 漢 四十九年未嘗說一字十二分敎甚處得來師云氣衝出匣求恢復靈寶開瓶欲病銷。
  - Vi thế thì mười hai phận giáo do đâu mà có?
  - Vi Sư đáp:
  - Vi Kiếm vung khỏi hộp mong về lại,
  - Vi Thuốc báu lìa bình muốn bệnh tiêu.
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Lại hỏi:
- **1-1 → llm** (ok)
  - 漢 如何是自己佛。
  - Vi Thế nào là Phật chính mình?

### vùng 9 (tiết 1.1)
MAP: 1-1 p=0.92 · 3-3 p=0.42 · 1-1 p=0.82 · 3-7 p=0.28 · 2-8 p=0.98

- **1-1 → llm** (ok)
  - 漢 稀逢破甕人。
  - Vi Khó tìm người đập hũ.
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Lại hỏi:
- **1-1 → human** (ok)
  - 漢 如何理會。
  - Vi Làm thế nào mà biết được?
- **1-1 → human** (ok)
  - 漢 師云。
  - Vi Sư đáp:
- **1-1 → llm** (ok)
  - 漢 大廈一夜眠。
  - Vi Một đêm cùng ngủ nhà to,
- **1-1 → llm** (ok)
  - 漢 長江同渡船。
  - Vi Gặp con sông rộng chung đò cùng sang.
- **1-1 → human** (ok)
  - 漢 進云如何是古佛心師云盡道滿城無國艷。
  - Vi Lại hỏi:
- **1-1 → human** (ok)
  - 漢 不知朱戶有嬋娟。
  - Vi – Thế nào là tâm của cổ Phật?
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Sư đáp:
- **1-10 → human** (ok)
  - 漢 古人道即心即佛爲什麼佛不現前師云探珠剖蚌雖難得莫向刳魚作別尋進云。
  - Vi Đều bảo khắp thành không quốc sắc,
  - Vi Hay đâu cửa tía có thuyền quyên.
  - Vi Lại hỏi:
  - Vi – Người xưa nói “tức tâm tức Phật”,
  - Vi mà sao Phật không hiện ra trước mắt?
  - Vi Sư đáp:
  - Vi Mổ trai,
  - Vi đầu vẫn khó tìm châu,
  - Vi Mồ cá,
  - Vi đừng mong dễ kiếm đâu.
- **0-1 → human** (ADDITION)
  - Vi Lại hỏi:

### vùng 10 (tiết 1.1)
MAP: 1-1 p=1.00 · 1-7 p=0.68 · 3-5 p=0.39 · 2-8 p=0.41 · 1-1 p=0.60 · 1-1 p=0.56 · 1-1 p=0.70 · 1-3 p=0.31 · 3-6 p=0.34 · 1-1 p=0.99 · 1-1 p=0.71 · 1-1 p=0.69 · 1-1 p=0.71 · 1-1 p=0.97

- **1-1 → llm** (ok)
  - 漢 不可以識識。
  - Vi không thể dùng thức mà “hiểu”,
- **1-1 → human** (ok)
  - 漢 時如何師云木人入海無生唱石女穿雲篳篥吹。
  - Vi thế thì nên làm thế nào?
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Sư đáp:
- **1-1 → human** (ok)
  - 漢 恁麼則無識亦無知。
  - Vi Người gỗ tìm xuống biển,
- **1-1 → human** (ok)
  - 漢 師云。
  - Vi Ca hát khúc vô sinh.
- **1-1 → human** (ok)
  - 漢 孔諲未進追風識。
  - Vi Gái đá lướt mây xanh,
- **1-1 → human** (ok)
  - 漢 薛燭非資截羽知進云見色便聞心意旨如何師云須知國解紗袴莫作邯鄲忘平桃啓問。
  - Vi Thổi điệu buồn tất lật.
- **1-1 → human** (ok)
  - 漢 如何上士家風。
  - Vi Lại hỏi:
- **1-1 → human** (ok)
  - 漢 師云。
  - Vi – Thế nào là “vô thức cũng vô tri”?
- **1-1 → human** (ok)
  - 漢 閑拋巖果呼猿接。
  - Vi Sư đáp:
- **1-1 → human** (ok)
  - 漢 懶釣溪漁引鶴爭。
  - Vi Khổng Nhân chưa trình rõ,
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Tài “thức” ngựa “truy phong”;
- **1-1 → human** (ok)
  - 漢 祖意與教意是同是別師云波水名雖異開含乃一花。
  - Vi Tiết Chúc hẳn khó lòng,
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Giỏi “tri” gươm “tiệt vũ”.
- **1-1 → human** (ok)
  - 漢 菩提煩惱。
  - Vi Lại hỏi:
- **1-1 → human** (ok)
  - 漢 同別如何。
  - Vi – “Thấy sắc liền nghe tâm”,
- **1-1 → human** (ok)
  - 漢 師云。
  - Vi ý nghĩa thế nào?
- **1-1 → human** (ok)
  - 漢 水中葚味。
  - Vi Sư đáp:
- **1-1 → human** (ok)
  - 漢 色裏膠清。
  - Vi Vào nước “cởi trần” nên bỏ khố,
- **0-1 → human** (ADDITION)
  - Vi Đừng ham Hàm Đan quên ngọc đào.
- **0-1 → human** (ADDITION)
  - Vi Dám hỏi:
- **0-1 → human** (ADDITION)
  - Vi Gia phong của Thượng sĩ thế nào?
- **0-1 → human** (ADDITION)
  - Vi Sư đáp:
- **0-1 → human** (ADDITION)
  - Vi Nhàn, kêu vượn đón quả rừng,
- **0-1 → human** (ADDITION)
  - Vi Lưỡi câu cá suối,
- **0-1 → human** (ADDITION)
  - Vi xin cùng hạc tranh.
- **0-1 → human** (ADDITION)
  - Vi Lại hỏi:
- **0-1 → human** (ADDITION)
  - Vi Tổ ý và giáo ý giống nhau hay khác nhau?
- **0-1 → human** (ADDITION)
  - Vi Sư đáp:
- **0-1 → human** (ADDITION)
  - Vi Sóng, nước tuy hai chẳng cách xa,
- **0-1 → human** (ADDITION)
  - Vi Hoa dù nở,
- **0-1 → human** (ADDITION)
  - Vi nụ vẫn là hoa.
- **0-1 → human** (ADDITION)
  - Vi Lại hỏi:
- **0-1 → human** (ADDITION)
  - Vi Bồ Đề và phiền não,
- **0-1 → human** (ADDITION)
  - Vi giống nhau khác nhau thế nào?
- **0-1 → human** (ADDITION)
  - Vi Sư đáp:
- **0-1 → human** (ADDITION)
  - Vi Vị muối trong nước biển,
- **0-1 → human** (ADDITION)
  - Vi Sắc keo giữa màu xanh.

### vùng 11 (tiết 1.1)
MAP: 1-1 p=0.95 · 1-6 p=0.64 · 3-5 p=0.56 · 1-1 p=0.89 · 2-8 p=0.66 · 1-0 p=0.66 · 1-1 p=0.97

- **1-1 → llm** (ok)
  - 漢 秋霜滴滴蘆花岸。
  - Vi Sương thu tí tách bờ lau,
- **2-4 → human** (ok)
  - 漢 夜雪紛紛月色天進云逸多不修定慧爲什麼成佛無疑。
  - 漢 師云。
  - Vi Tuyết đêm lất phất dưới bầu trời trăng.
  - Vi Lại hỏi:
  - Vi Dật Đa không tu định tuệ,
  - Vi tại sao vẫn thành Phật như thường?
- **2-4 → human** (ok)
  - 漢 紅桃樹上眞時節黃菊籬邊不是春進云坐禪習定時如何。
  - 漢 師云。
  - Vi Sư đáp:
  - Vi Trên cây,
  - Vi đào thắm đúng kỳ,
  - Vi Cúc vàng bên dậu chắc gì đã xuân.
- **1-4 → human** (ok)
  - 漢 君王下軾鬬蛙池。
  - Vi Lại hỏi:
  - Vi Ngồi thiền tập định thì thế nào?
  - Vi Sư đáp:
  - Vi Vua chúa xuống xe chào ếch bướng.
- **1-3 → human** (ok)
  - 漢 進云不坐禪定時如何師云自適江湖范蠡舟問欲達無生路須知識本源。
  - Vi Lại hỏi:
  - Vi Không ngồi thiền tập định thì thế nào?
  - Vi Sư đáp:
- **1-3 → human** (ok)
  - 漢 如何是本源。
  - Vi Thuyền Phạm Lãi sông hồ thỏa thích.
  - Vi Hỏi: “Muốn đạt đến đường vô sinh,
  - Vi cần biết rõ cội nguồn”.
- **2-3 → human** (ok)
  - 漢 師云。
  - 漢 尋源非有本。
  - Vi Thế nào là cội nguồn?
  - Vi Sư đáp:
  - Vi Tìm nguồn không có cội,

### vùng 13 (tiết 1.1)
MAP: 1-1 p=0.99 · 2-1 p=0.31 · 1-1 p=0.56 · 1-1 p=0.85 · 3-4 p=0.30 · 3-5 p=0.35 · 2-8 p=0.19 · 1-4 p=0.41

- **1-1 → auto** (ok)
  - 漢 又云。
  - Vi Lại nói tiếp:
- **2-1 → llm** (ok)
  - 漢 汝見空有相貌麽。
  - 漢 進云。
  - Vi Người có nhìn thấy cái “không” có trạng mạo gì không?
- **1-1 → llm** (ok)
  - 漢 無。
  - Vi Đáp lại: Không.
- **1-1 → llm** (ok)
  - 漢 師云。
  - Vi Sư nói:
- **1-1 → llm** (ok)
  - 漢 何謂空卽是色。
  - Vi Vậy sao nói “không tức là sắc”.
- **1-1 → human** (ok)
  - 漢 進云。
  - Vi Lại hỏi:
- **1-1 → human** (ok)
  - 漢 畢竟如何。
  - Vi Phạm Lãi:
- **1-1 → human** (ok)
  - 漢 師云。
  - Vi Danh sĩ nước Sở,
- **1-2 → human** (ok)
  - 漢 色本無空。
  - Vi thời Xuân Thu;
  - Vi thành công xong đi ngao du Ngũ hồ.
- **1-1 → human** (ok)
  - 漢 空本無
  - Vi Rốt cuộc là thế nào?
- **1-2 → human** (ok)
  - 漢 色僧禮謝師云聽吾偈曰色即是空空是色。
  - Vi Sư nói:
  - Vi Sắc vốn chẳng phải không,
- **1-11 → human** (ok)
  - 漢 三世如來方便力空本無色色無空。
  - Vi Không vốn không phải sắc.
  - Vi Môn tăng lễ tạ.
  - Vi Sư bảo:
  - Vi – Nghe kệ ta đây:
  - Vi Sắc tức là không,
  - Vi không tức sắc,
  - Vi Ba đời chư Phật quyền biến đặt,
  - Vi Không vốn không sắc,
  - Vi sắc không không,
  - Vi Thể tính sáng lầu,
  - Vi chẳng được mất.
- **1-0 → human** (ADDITION)
  - 漢 體性明明非失得。
- **0-1 → human** (ADDITION)
  - Vi Đỗ Văn Hỷ – Huệ Chi dịch

### vùng 14 (tiết 1.2)
MAP: 1-1 p=0.82 · 0-1 p=0.82 · 1-1 p=0.99

- **1-1 → human** (MISSING)
  - 漢 頌古。
  - Vi TỤNG CỔ
- **1-1 → human** (ok)
  - 漢 舉涅槃經云。
  - Vi Dẫn cổ:
- **0-1 → human** (ADDITION)
  - Vi Kinh Niết bàn nói:

### vùng 15 (tiết 1.2)
MAP: 1-1 p=1.00 · 3-6 p=0.54 · 2-8 p=0.93

- **1-1 → human** (OMISSION)
  - 漢 舉生滅滅已。
  - Vi Sinh diệt diệt hết,
- **1-1 → human** (ok)
  - 漢 寂滅爲樂。
  - Vi Tịch diệt là vui Sư nói:
- **1-1 → human** (ok)
  - 漢 師云。
  - Vi Uyên Minh chau mày làm gì?
- **1-1 → human** (ok)
  - 漢 淵明攬眉作麽頌曰。
  - Vi Tụng rằng:
- **1-10 → human** (ok)
  - 漢 生滅滅已寂滅為樂鈍鳥謾棲蘆困魚閑止潛不管身起病恐勞手作藥休將負重擔過獨木橋著歸家罷問程從何來失腳萬一不得已依前看謀略。
  - Vi Sinh diệt diệt hết,
  - Vi Tịch diệt là vui
  - Vi Chim mỏi đậu khóm lau,
  - Vi Cá mệt chìm đáy nước.
  - Vi Quản gì thân nhuốm đau,
  - Vi Sợ nhọc tay chế thuốc.
  - Vi Đừng gánh nặng vai mang,
  - Vi Mới qua cầu “khỉ” được.
  - Vi Về nhà chó hỏi đường,
  - Vi Vì đâu mà lạc bước.
- **1-0 → human** (OMISSION)
  - 漢 咦。
- **0-1 → human** (ADDITION)
  - Vi Muôn một không thể dừng,

