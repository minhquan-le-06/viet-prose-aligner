# triage report

τ_auto = 0.9 (chưa hiệu chỉnh trên gold). LLM: `vllm:Qwen/Qwen3-14B-AWQ`.
Vùng bất định: 144, trả lời LLM dùng được: 144 (139 đúng luật ngay, 5 phải sửa, 5 giá trị/nhóm bị sửa hoặc bỏ; 0 trả lời đọc được nhưng không có đường trên lưới của vùng). LLM đổi cách nhóm: 108.

Prompt vùng: câu Hán H1..Hn (kèm MT) và đoạn Việt chia vế `[1]..[m]`; LLM trả số vế cuối của mỗi câu Hán (`{"ends": [...], "labels": [...]}`). Sửa: kẹp vào 0..m, cắt/bù cho đủ n số, số giảm thì nâng bằng số trước. Vùng không dùng được giữ bead MAP với trạng thái theo luật thường. Nhóm của LLM vẫn phải qua judge `ok` và (trùng MAP hoặc `p_llm` ≥ τ) mới thành `llm`.

## Trạng thái

| status | bead | đv Hán | đv Việt |
|---|---|---|---|
| auto | 1362 (58.7%) | 1362 | 3476 |
| llm | 238 (10.2%) | 238 | 672 |
| human | 722 (31.1%) | 671 | 1662 |

## Judge trên bead posterior ≥ 0.9

291/1805 (16.1%) bị judge chấm khác `ok`: OMISSION 243, ADDITION 37, MISSING 11

Nhãn judge trên toàn bộ bead: ok 1917, OMISSION 302, ADDITION 86, MISSING 17

### 10 ví dụ posterior cao nhưng judge không ok

- **1.1 1-4** p=0.992 OMISSION: Thiếu thông tin về 'Huy Châu' và tên 'Nguyễn Cảnh' trong bản dịch Việt.
  - 漢 驩州阮景族鼻祖諱景吕，海陽省東潮縣千里坊人也。
  - Vi Thoạt đầu, cụ tổ tên là Lữ, nguyên người phương Thiên Lý, huyện Đông Triều.
- **1.1 1-1** p=0.991 OMISSION: Thiếu tên 'Cảnh' trong tên nhân vật
  - 漢 生得一男，諱景律。
  - Vi Cụ tổ sinh hạ được một người con trai tên là Luật.
- **1.1 1-3** p=0.998 OMISSION: Thiếu thông tin về tổ tiên đời đầu và tên Nguyễn Cảnh Cường
  - 漢 却說景律阮景强初祖從父居玉山村，以針灸爲業。
  - Vi Luật theo cha cư ngụ tại xóm Ngọc Sơn. Đến khi cha mất, Luật mang bầu giác và kim chích đi làm nghề châm cứu.
- **1.1 1-2** p=1.000 ADDITION: Thêm 'sao vàng' và 'chỗ đau' không có trong văn Hán
  - 漢 又令以黑豆牛膝煎湯，擦塗其外。
  - Vi Lại cho đem hắc đậu và ngưu tất sao vàng, sắc lấy nước bôi lên chỗ đau.
- **1.1 1-4** p=0.998 OMISSION: Thiếu ý 'dẫn theo đệ tử' và 'bày tỏ lòng biết ơn' trong bản dịch Việt.
  - 漢 患者依囑常服，纔得月餘而愈，行步康健，遂率徒弟逕往玉山醫家報義。
  - Vi Bệnh nhân theo lời dặn uống thuốc đều, chỉ hơn một tháng bệnh đã khỏi, đi lại được, bèn cùng người nhà đến Rú Nguộc để tạ ơn thầy thuốc.
- **1.1 1-2** p=1.000 OMISSION: Thiếu ý 'đợi' và 'được đãi' trong bản dịch Việt.
  - 漢 賓主安席，待以紅飯藜羹。
  - Vi Khách ngồi được một lát, Cảnh mang cơm hầm canh rau ra tiếp.
- **1.1 1-1** p=1.000 OMISSION: Thiếu thông tin về 'phong vị' và tên 'Thời Hạo' trong bản dịch Việt.
  - 漢 客微顧灝家，的是寒酸風味。
  - Vi Khách chỉ nhìn qua cảnh nhà là biết thầy thuốc nghèo túng.
- **1.1 1-2** p=0.998 OMISSION: Thiếu ý 'bày tỏ lòng biết ơn' và 'dắt một con lừa' thay bằng 'dắt một con bò'.
  - 漢 數日復使親孫牽沙牢一隻，往玉山權以謝醫者。
  - Vi Mấy ngày sau, ông lão sai đứa cháu dắt một con bò đến xóm Ngọc Sơn để biểu thầy thuốc.
- **1.1 1-2** p=0.998 OMISSION: Thiếu từ 'lập nghiệp' và 'lũng' không có trong bản dịch
  - 漢 阮灝既得黃牢，因開墾山下隴田，耕種立業。
  - Vi Có được con bò, Nguyễn Cảnh bèn cày vỡ ruộng rẩy dưới chân núi trồng cấy để sinh sống.
- **1.1 1-2** p=1.000 OMISSION: Thiếu ý 'tận tâm mời gọi' và 'tìm kiếm nơi thuận lợi' từ văn Hán.
  - 漢 因與他結友，潛心迎請，營求吉地。
  - Vi Họ Chu bèn kết giao với cụ già, có ý muốn nhờ cụ tìm hộ cho ngôi đất quý.

## 15 vùng LLM đổi cách nhóm

### vùng 0 (tiết 1.1)
MAP: 1-0 p=0.80 · 1-2 p=0.80 · 1-3 p=0.85 · 1-1 p=1.00

- **1-2 → human** (ok)
  - 漢 天地生我祖享。
  - Vi Trời đất sinh ra tổ tiên ta được hưởng non cao Ngọc Lĩnh,
  - Vi nước biếc Lam Giang.
- **1-1 → human** (ok)
  - 漢 玉嶺之山高，藍江之水秀，真名相將所出。
  - Vi Đây thực là nơi sinh ra nhiều tướng văn tướng võ tài ba,
- **1-2 → human** (ok)
  - 漢 才大有爲，芳流書劍，輔佐黎皇，洪圖大定。
  - Vi danh lừng thư kiếm,
  - Vi từng phò giúp vua Lê ổn định cơ đồ,
- **1-1 → llm** (ok)
  - 漢 後世子孫，享國恩長，萬代不易。
  - Vi khiến con cháu sau này hưởng ơn nước dài lâu muôn đời không đổi.

### vùng 2 (tiết 1.1)
MAP: 1-2 p=1.00 · 0-1 p=0.70 · 1-3 p=0.40 · 0-1 p=0.75 · 0-1 p=0.73 · 0-1 p=0.83 · 0-1 p=0.81 · 1-8 p=0.67 · 0-1 p=0.72 · 0-1 p=0.90 · 0-1 p=0.90 · 0-1 p=0.90 · 0-1 p=0.70 · 1-2 p=0.70 · 1-4 p=0.58 · 0-1 p=0.41 · 1-8 p=0.37 · 1-2 p=0.87 · 1-3 p=0.90 · 1-1 p=0.90 · 1-0 p=0.87 · 1-0 p=0.46 · 1-0 p=0.35 · 1-2 p=0.33 · 1-0 p=0.35 · 1-2 p=0.32 · 1-8 p=0.26 · 1-5 p=0.28 · 1-5 p=0.88 · 1-2 p=0.78 · 1-3 p=0.88 · 1-2 p=1.00

- **1-2 → llm** (ok)
  - 漢 其性和善，人多愛之。
  - Vi Vốn tính hiền lành,
  - Vi được xóm giềng nhiều người yêu mến,
- **1-1 → human** (ok)
  - 漢 因結屋於山下。
  - Vi Luật nhân đó dựng túp nhà dưới chân Rú Nguộc để ở.
- **0-1 → human** (ok)
  - Vi Khổ nổi sau cơn loạn lạc,
- **0-1 → human** (ok)
  - Vi lại xẩy ra mất mùa,
- **0-1 → human** (ok)
  - Vi phương dân đói kém,
- **0-1 → human** (ADDITION)
  - Vi hàng nghìn dặm ruộng nương không được cấy trồng.
- **0-1 → human** (ADDITION)
  - Vi Sống dưới chân Ngọc Sơn được dăm năm,
- **0-1 → human** (ADDITION)
  - Vi một hôm Luật vất bầu giác lên vai đi về phía xóm Sạ Lương,
- **0-1 → human** (ADDITION)
  - Vi xã Đông Liệt để hành nghề.
- **1-8 → human** (MISSING)
  - 漢 經五載餘，一日往東烈社乍梁村，纔到腰狂庭處，忽爲虎所傷，其虎仍以爪掘地埋之。
  - Vi Vừa tới eo Chó Đẻ,
  - Vi ngước thấy rừng cây um tùm,
  - Vi đường sá hoang vắng.
  - Vi Đi chưa được mấy bước,
  - Vi bỗng nghe tiếng gầm vang,
  - Vi rồi Sơn tinh nhảy xổ ra,
  - Vi Nguyễn Luật ngã lăn xuống,
  - Vi hổ không nỡ ăn thịt,
- **0-1 → human** (ADDITION)
  - Vi chỉ dùng chân bới đất lấp kín thi hài.
- **1-5 → human** (ok)
  - 漢 男子灝見父不還，求卜於市。
  - Vi Năm mất không thấy ghi (chỉ biết về sau, khi con cháu có công lớn với bản triều, Luật được phong tặng là khai quốc suy trung dương nghĩa phụ quốc công thần, quản lĩnh Thiết đột trung thánh dục tướng Diễn Phúc hầu.
  - Vi Đến khoảng niên hiệu Hoàng Định (1601 1619),
  - Vi lại được phong làm Á quận công).
  - Vi Ông sinh được một người con trai lớn tên là Cảnh.
  - Vi Cảnh thấy cha không về,
- **1-7 → human** (ok)
  - 漢 卜人善推《易》理，具以虎葬語之。
  - Vi vội vàng chạy ra chợ xem bói.
  - Vi Thầy bói vốn là người thạo về Dịch lý,
  - Vi đã gieo tiền xin âm dương,
  - Vi được quẻ “Kỷ tị nhật thần,
  - Vi đắc Chấn chi nhị”.
  - Vi Thầy bói dựa vào quẻ bói,
  - Vi đã kể lại hết cho Cảnh nghe chuyện hồ vừa mai táng Luật.
- **1-8 → human** (ok)
  - 漢 男子灝因直到乍梁村細問，忽逢村中老叟謂曰：「昨有灸公遇此，不幸爲老翁俗號虎爲老翁所害，棄其瓢篋，人共知之。」
  - Vi Cảnh tạ ơn gạt lệ trở về,
  - Vi rồi đi thẳng đến thôn Sạ Lương hỏi thăm tin tức.
  - Vi Bỗng gặp một ông lão trong thôn cho biết:
  - Vi “Hôm qua có thầy châm cứu tới đây,
  - Vi không may bị lão ông (tục gọi hổ là lão ông) hại chết,
  - Vi vứt cả túi bầu giác ra đó,
  - Vi mọi người đều biết cả”.
  - Vi Đoạn dẫn Cảnh vào eo Chó Đẻ chỉ tay nói:
- **0-1 → human** (ok)
  - Vi “Đây chẳng phải là nơi tiên nhân của anh hóa thân đó sao?”
- **1-3 → human** (ok)
  - 漢 遂引入那處，指之曰：「此爾先人亡身處也。」
  - Vi Cảnh thấy nấm mồ như đã qua tay người đắp,
  - Vi nghĩ rằng đây là dấu hiệu trời cho,
  - Vi không dám tự ý dời đi nơi khác.
- **1-0 → human** (ok)
  - 漢 男子灝見其封墳如人工築成一樣，自謂天予，不敢擅移。
- **1-1 → llm** (ok)
  - 漢 因傳示子孫，認爲祖墓。
  - Vi Bèn cho con cháu nhận đó là ngôi mộ tổ.
- **1-0 → human** (OMISSION)
  - 漢 至後世子孫有大功於國，加封阮景律爲開國推忠揚義輔國功臣，管領鐵突忠聖翊將演福侯。
- **1-0 → human** (OMISSION)
  - 漢 弘定年間，復加贈亞郡公。
- **1-0 → human** (OMISSION)
  - 漢 其父考景呂蒙贈肇先侯。
- **1-0 → human** (ok)
  - 漢 人皆謂此地之鍾靈云。
- **1-7 → human** (ok)
  - 漢 所生一男，諱灝。
  - Vi Cảnh dáng vẻ khoan hòa,
  - Vi thích làm việc thiện.
  - Vi Học được nghề y,
  - Vi ông thường có ý bốc thuốc chữa bệnh để cứu giúp người đời.
  - Vi Già trẻ một vùng đều chịu ơn ông.
  - Vi Giàu lòng nhân đức,
  - Vi ông lên núi hái thuốc và thường vào Nam Phong lấy các loại thuốc như hậu phác,
- **1-4 → human** (ok)
  - 漢 却說男子諱灝體貌温和，其性樂善。
  - Vi ngũ gia bì,
  - Vi ty giải,
  - Vi thổ phục linh v.v...
  - Vi Một hôm,
- **1-6 → human** (ok)
  - 漢 學得醫方，每好濟生度物，施藥療病，一方長幼，咸受其賜。
  - Vi đến xứ Long Tinh lấy mẫu đơn,
  - Vi hoắc hương,
  - Vi trần bì,
  - Vi hương phụ,
  - Vi khi quay về đến xã Đại Đồng,
  - Vi ông rẽ vào nghỉ tại nhà một người bạn.
- **1-8 → human** (ok)
  - 漢 常入南峯採藥，途經大同社，入宿友家。
  - Vi Cạnh nhà,
  - Vi có một ông lão thuộc hạng khá giả,
  - Vi con cháu đông đúc,
  - Vi tuổi ngoại 60,
  - Vi ốm từ một năm rồi mà nay vẫn chưa khỏi.
  - Vi Nghe Cảnh là danh y,
  - Vi ông lão liền cho người sang mời.
  - Vi Khách vào nhà vừa ngồi,
- **1-3 → human** (ok)
  - 漢 時有鄰叟年老，偶攖足疾，已經一載。
  - Vi ông lão đã sai dọn cơm rượu thiết đãi,
  - Vi rồi bỏ luôn ra năm quan tiền nhờ xem bệnh cho thuốc.
  - Vi Cảnh chỉ lấy một quan tiền thuốc,
- **3-1 → human** (ok)
  - 漢 聞得藥師阮灝係是名醫，即使人延之。
  - 漢 此老叟具酒殽款待，已而出錢緍，請爲施藥。
  - 漢 灝止取錢一陌，許以木瓜散，令和酒飲之。
  - Vi đưa gói mộc qua tán bảo hòa với rượu cho bệnh nhân uống.

### vùng 3 (tiết 1.1)
MAP: 1-6 p=0.99 · 1-4 p=0.83 · 1-1 p=0.83 · 1-3 p=1.00

- **1-8 → human** (ok)
  - 漢 而前日賣藥，竟不濫價，因怪問曰：「家居勤苦，須要探囊以給日用。
  - Vi Vậy mà hôm trước khi bốc thuốc,
  - Vi thầy lấy rất ít tiền.
  - Vi Khách ngạc nhiên hỏi:
  - Vi “Gia đình thầy vất vả,
  - Vi khổ sở,
  - Vi chỉ dựa vào túi tiền để chi dụng qua ngày.
  - Vi Vậy mà hôm trước bốc thuốc,
  - Vi thầy lại cứ từ chối lấy nhiều tiền.
- **1-3 → human** (ok)
  - 漢 奈昨者爲我施頒方，又作辭錢意；爲我耆艾，不忍索取？
  - Vi Có phải vì cho lão là người già nua bệnh tật,
  - Vi không nỡ nặng tay,
  - Vi hay vì cho lão là người thô bạo keo kiệt nên thầy chỉ lấy như thế?”.
- **1-3 → human** (ok)
  - 漢 將陋嗇節，姑少待耶？」
  - Vi Cảnh đáp rằng:
  - Vi “Phương thuốc đó tuy chữa khỏi bệnh nhưng tiền nong có đáng là mấy,
  - Vi chẳng lẽ lừa người để vơ tiền sao?”
- **1-0 → human** (OMISSION)
  - 漢 灝答曰：「此藥雖是療方，而價則平易，不到那錢，豈可欺人濫取！」

### vùng 4 (tiết 1.1)
MAP: 1-1 p=0.99 · 1-3 p=0.79 · 1-2 p=0.80 · 1-1 p=0.63 · 1-3 p=0.63 · 1-2 p=1.00

- **1-1 → human** (OMISSION)
  - 漢 纔顧影間，子午已作縫針矣，猶不以爲晚。
  - Vi Trời đã xế chiều mà vẫn ngỡ là chưa muộn.
- **1-3 → llm** (ok)
  - 漢 足雖程途，眼迷風水，貴人之步，尚且寬遲，不覺始到花林。
  - Vi Chân tay bước mà mắt vẫn say nhìn cảnh đẹp xung quanh.
  - Vi Thủng tha thủng thỉnh,
  - Vi bất giác đi đến Hoa Lâm,
- **1-2 → llm** (ok)
  - 漢 擡頭一望，日已啣山。
  - Vi ngẩng mặt trông lên,
  - Vi mặt trời đã gác núi.
- **1-1 → human** (OMISSION)
  - 漢 遂於江沿長進一遭。
  - Vi Hai thầy trò rẽ xuống ven sông đi một hồi thì tới chân Ngọc Sơn.
- **2-5 → human** (ok)
  - 漢 俄就玉山脚下，望於隴旁，忽見一耕夫甚偉，向前問曰：「此耕者何人也？」
  - 漢 耕者曰：「吾鄉人也。」
  - Vi Bỗng thấy bên nương có một người thợ cày thân hình vạm vỡ.
  - Vi Thầy trò bước tới hỏi rằng:
  - Vi “Bác người ở đâu?”.
  - Vi Người thợ cày đáp:
  - Vi “Tôi người làng này”.

### vùng 5 (tiết 1.1)
MAP: 1-1 p=0.99 · 1-0 p=0.87 · 1-6 p=0.87 · 1-3 p=0.99

- **1-1 → human** (MISSING)
  - 漢 耕者催讓老人上坐。
  - Vi Chủ nhà nhường giường cho khách ngồi.
- **1-2 → human** (ok)
  - 漢 良久，謂曰有作飯者，命童入向竈。
  - Vi Được một lúc,
  - Vi chủ nhà sai làm cơm.
- **1-4 → human** (ok)
  - 漢 老翁曰：「原往沙南，經過安全，欲往大同憲朗訪尋舊義，不想到此，故行間有忽於齊備。」
  - Vi Cụ già nói:
  - Vi “Hai cha con tôi từ Sa Nam định qua An Toàn đi Hiến Lãng thuộc tổng Đại Đồng tìm thăm người bạn cũ,
  - Vi không dè lỡ đường,
  - Vi chưa chuẩn bị gì cả”.
- **1-3 → human** (OMISSION)
  - 漢 耕者唤家人謂曰：「夫子在陳，返過范丹塵甑。
  - Vi Người thợ cày gọi người nhà ra một nơi hỏi nhỏ:
  - Vi “Ngày xưa thầy Khổng ở nước Trần,
  - Vi nước Thái đến nỗi không có cái ăn.

### vùng 6 (tiết 1.1)
MAP: 1-3 p=1.00 · 1-5 p=0.43 · 1-2 p=0.70 · 1-0 p=0.60 · 1-4 p=0.48 · 1-0 p=0.56 · 1-4 p=0.97

- **1-3 → llm** (ok)
  - 漢 其人曰：「無慮，自有方便。
  - Vi Người thợ cày nói:
  - Vi “Không lo,
  - Vi sẽ có cách.
- **1-4 → human** (ok)
  - 漢 要當殺鷄飯，以半分預先告祭，一可以先爲孝，二得助老翁父子千里飢勞。」
  - Vi Ta cứ đồ xôi và giết gà đi,
  - Vi lấy một nửa cúng gia tiên,
  - Vi vừa giữ tròn đạo hiếu,
  - Vi vừa có cái để tiếp cha con vị khách đường xa chắc đang đói và mệt lắm.
- **1-3 → human** (ok)
  - 漢 時老翁父子卧在廬外，假作行勞鼾睡，以窺其意思。
  - Vi Nửa xôi và thịt còn lại sẽ dùng để cúng gia tiên chính thức vào ngày mai”.
  - Vi Bấy giờ hai cha con cụ già tuy đang nằm ở phòng ngoài vờ ngáy to lên,
  - Vi kỳ thực họ vẫn chú ý theo dõi đầy đủ câu chuyện.
- **1-4 → human** (ok)
  - 漢 只聽得家主傳餐，令以糯米半勺，黑豆一斗煮飯。
  - Vi Bàn định xong đâu đấy,
  - Vi gia đình người thợ cày cứ thế mà làm.
  - Vi Sau khi cúng gia tiên,
  - Vi chủ nhà đem đồ cúng ra mời khách.
- **1-3 → human** (ok)
  - 漢 又烹割鷄觜一半既熟，盛以竹編盤，拜告祖先嘗。
  - Vi Ăn xong,
  - Vi trong khi trà thuốc,
  - Vi cụ già xin gia chủ cho biết rõ gốc gác,
- **1-1 → human** (ok)
  - 漢 禮畢，後捧出廬外間撫起老翁父子，始以進食。
  - Vi tính danh.
- **1-0 → human** (OMISSION)
  - 漢 須臾，茶闌芙接，老翁請家主吐實姓名、世業。

### vùng 7 (tiết 1.1)
MAP: 1-5 p=0.95 · 1-2 p=0.80 · 1-2 p=0.83 · 1-4 p=0.66 · 1-1 p=1.00

- **1-4 → human** (ok)
  - 漢 方胡末大亂，北寇來侵，山賊海賊多所攪擾，方民搖動，故先人提携相保，離貫上程，流落於此，不知幾星霜。
  - Vi Cuối đời Hồ loạn lạc,
  - Vi quân phương Bắc sang xâm lấn.
  - Vi Từ trên nguồn đến dưới biển giặc giã nhiều nhương,
  - Vi dân các nơi đều khốn đốn.
- **1-3 → human** (ok)
  - 漢 小人遇時飢饉，至親早亡，存權殯於濃寺處。
  - Vi Vì vậy các cụ tổ tôi phải dắt díu nhau rời bỏ quê hương lưu lạc đến đây không biết đả bao nhiêu năm.
  - Vi Gặp hồi đói kém,
  - Vi bố mẹ đều mất sớm.
- **1-2 → human** (OMISSION)
  - 漢 因此，心不忍離，憑守先人舊宅，蓋築卑狹以居家小。
  - Vi Vì mộ các cụ hiện còn tại Chùa Nùng nên chúng tôi không nỡ rời bỏ,
  - Vi định cứ lưu lại đây để giữ chỗ ở cũ của tổ tiên.
- **1-3 → human** (ok)
  - 漢 冬之夜寒，秋之露霧不免侵染。
  - Vi Che chum túp nhà nho nhỏ cho vợ con ở,
  - Vi mùa đông thì lạnh lẽo,
  - Vi mùa thu thì sương móc,
- **1-2 → human** (ok)
  - 漢 我常專醫賣藥以給家小。
  - Vi rất dễ nhiễm bệnh tật.
  - Vi Tôi thường phải đi làm thuốc để nuôi sống gia đình,

### vùng 8 (tiết 1.1)
MAP: 1-2 p=1.00 · 1-0 p=0.61 · 1-5 p=0.61 · 1-3 p=0.99

- **1-2 → llm** (ok)
  - 漢 今蒙及慰問，敢不吐盡真情。」
  - Vi Nay cụ có lòng hỏi tới,
  - Vi há không thổ lộ hết chân tình”.
- **1-2 → human** (ok)
  - 漢 老翁暗知灝意，且言語非出於尋常。
  - Vi Qua cách ăn nói của gia chủ,
  - Vi ông cụ biết Nguyễn Cảnh rất thành thật và cho rằng đây là con người sâu sắc.
- **1-3 → human** (ok)
  - 漢 及天將明，阮灝扛薪柴一擔入鄉中，易剛得米一斗，大酒一樽，帶回仍命家人煮飯，並前糯米半勻，黑豆一斗，合蒸及鷄半隻，一時煮熟具設，煎香拜禮。
  - Vi Sáng hôm sau,
  - Vi Cảnh gánh một gánh củi vào làng đổi được hai đấu gạo trắng và một chai rượu tăm mang về,
  - Vi bảo người nhà nấu cơm và đem các thứ hôm qua còn lại để lại bày cỗ cúng.
- **1-2 → human** (ok)
  - 漢 禮畢，復敬捧酒饌款待老翁父子，一時勸勉，甚敬重焉。
  - Vi Cúng xong,
  - Vi bưng rượu cùng thức ăn ra khoản đãi hai cha con ông cụ,
- **0-1 → human** (ADDITION)
  - Vi mời mọc rất ân cần.

### vùng 9 (tiết 1.1)
MAP: 1-3 p=1.00 · 1-2 p=0.66 · 1-8 p=0.60 · 1-7 p=0.53 · 1-8 p=0.97

- **1-3 → human** (OMISSION)
  - 漢 灝本不知老翁有山水才妙，遂分袂入安樂村救病，而放了老翁，逕過同倫馳去。
  - Vi Vốn không biết ông cụ trước mặt mình là một thầy địa lý giỏi,
  - Vi Cảnh chia tay và đi một mạch tới thôn An Lạc chữa bệnh,
  - Vi để cho cụ già rẽ qua phía Đồng Luân.
- **1-2 → human** (OMISSION)
  - 漢 老翁速入夢山，望地勢祖宗而來。
  - Vi Cụ già xăm xăm đi vào núi Mộng Sơn;
  - Vi xem ngôi mộ tổ Nguyễn Cảnh,
- **1-8 → human** (OMISSION)
  - 漢 因「辭樓下殿」，脱到花林社，見一坐玉山，預帳高大有氣，搞得：「辛龍轉巽入左脚，水星結穴」，前後分合可辨，左右龍虎狀如張旗。
  - Vi thấy có kiểu “từ lâu hạ điện”,
  - Vi bèn lần theo long mạch tìm tới xã Hoa Lâm,
  - Vi thấy hòn Ngọc Sơn đỉnh cao to đầy khí thế.
  - Vi Ông cụ phát hiện được ở vùng này một ngôi đất quý:
  - Vi “Tân long chuyển tốn nhập tả hữu,
  - Vi cước kết kim tinh khai thủy huyệt”.
  - Vi Rất dễ thấy:
  - Vi phía trước thì phân,
- **0-1 → human** (ok)
  - Vi phía sau thì hợp,
- **0-1 → human** (ok)
  - Vi bên trái thì rồng,
- **0-1 → human** (ok)
  - Vi bên phải thì hổ,
- **0-1 → human** (ok)
  - Vi có vẻ như trương cờ mở lọng vậy.
- **1-5 → human** (ok)
  - 漢 向前，大江横過，來水碧清，的是「三公武將」上格龍也。
  - Vi Mặt trước có sông lớn chảy qua,
  - Vi dòng lượn quanh co,
  - Vi nước trong leo lẻo.
  - Vi Đây đúng là đất phát “tam công,
  - Vi võ tướng”,
- **1-6 → human** (ok)
  - 漢 那老翁相得此地，堅置一隅牢記在心，不復漏洩，遂向大同、憲朗等社。
  - Vi một long mạch tuyệt hảo.
  - Vi Tìm được ngôi đất quý,
  - Vi ông cụ gắn ghi vào lòng,
  - Vi không tiết lộ cho ai hay,
  - Vi rồi theo con đường cũ,
  - Vi lần qua các xã Đại Đồng,

### vùng 10 (tiết 1.1)
MAP: 1-4 p=0.98 · 1-0 p=0.98 · 1-2 p=1.00

- **1-2 → human** (ok)
  - 漢 却說阮灝自安樂救濟，回到玉山，得三四日後，垂掛疏簾，間看醫旨。
  - Vi Lại nói Nguyễn Cảnh sau khi chữa bệnh ở Yên Lạc về được ba bốn ngày,
  - Vi bỗng một hôm,
- **1-2 → human** (ok)
  - 漢 忽聽路上馳驢到門前下來。
  - Vi nhìn qua rèm thưa,
  - Vi thấy có một người từ xa lững thững đi tới.
- **1-2 → llm** (ok)
  - 漢 來者不是別人，便爲昨夜投宿老翁者也。
  - Vi Người đó không phải ai xa lạ,
  - Vi mà chính là cụ già đêm nao đã ngủ lại ở nhà mình.

### vùng 11 (tiết 1.1)
MAP: 1-1 p=1.00 · 1-6 p=0.82 · 1-1 p=0.83 · 1-3 p=0.98

- **1-1 → human** (OMISSION)
  - 漢 灝輙起出迎入。
  - Vi Cảnh liền đứng dậy ra cửa đón khách vào nhà.
- **1-5 → human** (ok)
  - 漢 從老翁後者，又有一擔白米當面價六七鉢，雄鷄二觜，北酒一盂，清蕉一房，銅錢二貫，舍隅安置。
  - Vi Theo sau ông cụ là một người gánh khoảng sáu bảy đấu gạo trắng,
  - Vi hai con gà trống,
  - Vi một vò rượu Bắc,
  - Vi một buồng chuối tiêu,
  - Vi 2 quan tiền đồng.
- **1-2 → human** (ok)
  - 漢 老翁喚從者曰：「整設酒饌。」
  - Vi Sau khi xếp gọn các thứ vào một góc nhà,
  - Vi ông cụ bảo người đi theo chuẩn bị thức nhấm.
- **1-3 → llm** (ok)
  - 漢 是夜，主客老翁喚從者曰暢飲，說仁義美處，情好愈密。
  - Vi Đêm hôm ấy cả chủ lẫn khách uống một bữa rượu túy lúy,
  - Vi đàm đạo nghĩa nhân,
  - Vi trò chuyện hết sức tâm đác.

### vùng 13 (tiết 1.1)
MAP: 1-2 p=0.93 · 1-8 p=0.89 · 0-1 p=0.66 · 1-4 p=0.76 · 1-3 p=1.00

- **1-1 → human** (ok)
  - 漢 所生得七男二女。
  - Vi Ông bà sinh được bảy người con trai,
- **0-1 → human** (ok)
  - Vi hai người con gái.
- **1-8 → human** (OMISSION)
  - 漢 長男諱道，次男諱迪，三男曰宗列，四曰伯芩，五曰暉，六曰暄，七曰昨；其女長曰玉軫，次曰玉奴；凡九人焉。
  - Vi Con trai lớn húy là Đạo.
  - Vi Người thứ hai húy là Địch.
  - Vi Người thứ ba húy là Tông Liệt.
  - Vi Người thứ tư húy là Bá Cầm.
  - Vi Người thứ năm húy là Huy.
  - Vi Người thứ sáu húy là Huyên.
  - Vi Người thứ bảy húy là Tạc.
  - Vi Người con gái lớn tên là Ngọc Chẩn.
- **0-1 → human** (ADDITION)
  - Vi Người con gái thứ hai tên là Ngọc Nô.
- **1-4 → llm** (ok)
  - 漢 正是：七男二女斯爲盛，振起家聲竟是誰？
  - Vi Cả thầy chín người.
  - Vi Thật là:
  - Vi Bảy trai hai gái cơ phát đạt,
  - Vi Làm rạng danh nhà đố biết ai?
- **1-3 → human** (OMISSION)
  - 漢 河圖七二，居南爲連珠，欲識誰爲熊羆梟將，須看下文便見。
  - Vi Theo tranh Hà đồ thì con số 7 và con số ở về phương Nam,
  - Vi xếp thành một chuỗi.
  - Vi Muốn biết người nào có tướng mạo hùng bi chờ xem tiết sau sẽ rõ:

### vùng 14 (tiết 1.2)
MAP: 1-1 p=0.99 · 1-0 p=0.99 · 1-2 p=0.99

- **2-1 → human** (ok)
  - 漢 明年辛己應熊羆之兆，蔡氏懷胎。
  - 漢 冬十二月，即生下孩兒。
  - Vi Đến năm Tân Tị (1521) ứng điểm hùng bi bà họ Thái có mang và đến tháng 12 thì sinh nở.
- **1-1 → human** (ok)
  - 漢 時當昭宗光紹六年。
  - Vi Bấy giờ là thời vua Chiêu Tông,
- **0-1 → human** (ADDITION)
  - Vi niên hiệu Quang Thiệu thứ sáu.

### vùng 15 (tiết 1.2)
MAP: 1-3 p=1.00 · 1-3 p=0.79 · 1-3 p=0.79 · 1-3 p=0.98

- **1-3 → llm** (ok)
  - 漢 後來取諱名驩，是爲晉國公，加封雄毅匡濟澤民大王。
  - Vi Ông đặt tên con là Hoan,
  - Vi tức Tấn quận công,
  - Vi về sau được gia phong Hùng nghị khuông tế trạch dân đại vương.
- **2-5 → human** (ok)
  - 漢 景暉既生驩，自是開墾耕作，寓樂於田園之趣。
  - 漢 其饑食渴飲，居處常事，不在話下。
  - Vi Từ khi sinh Hoan,
  - Vi Huy chăm vỡ đất cấy trồng vui thú cảnh điền viên,
  - Vi đói thì ăn,
  - Vi khát thì uống,
  - Vi ấy là chuyện thường nhật,
- **1-4 → human** (ok)
  - 漢 且說統元間海陽古齊人莫登庸篡位，改元明德。
  - Vi ở đây không phải nói gì thêm.
  - Vi Lại nói đến năm Thống Nguyên (1522 - 1527) có Mạc Đăng Dung người làng Cổ Tế,
  - Vi đất Hải Dương nổi lên cướp ngôi vua,
  - Vi đổi niên hiệu là Minh Đức.

### vùng 16 (tiết 1.2)
MAP: 1-3 p=0.98 · 1-0 p=0.98 · 1-2 p=0.99 · 1-1 p=0.64 · 1-2 p=0.64 · 1-4 p=0.90

- **1-3 → llm** (ok)
  - 漢 是日，會選丁壯，得數百餘人，俱備器械，設屯所以防禦之。
  - Vi Ngay ngày hôm ấy tổ chức tuyển dinh tráng,
  - Vi được hơn vài trăm người có đầy đủ khí giới,
  - Vi lập đồn sở để phòng chống giặc.
- **1-2 → human** (ok)
  - 漢 時鑒伏者漫山。
  - Vi Lúc ấy bọn Mỹ Tích tự cho mình là hùng mạnh,
  - Vi ngầm sai thủ hạ hơn ba mươi tên trà trộn vào đám người ứng tuyển để gây rối.
- **1-2 → human** (ok)
  - 漢 有渠盜美積者，自負勇健，潛心詐作刺客，唤將手下，猖鯁者三十餘人，陰議到募選所與丁壯雜處，以亂內軍。
  - Vi Lại liên kết với các nhóm giặc khác để ứng cứu cho nhau,
  - Vi hình thành thế nội công ngoại kích,
- **1-2 → human** (ok)
  - 漢 又報他賊俱爲救應，以成內攻外擊之勢。
  - Vi thừa sơ hở đột nhập vào đồn trại...
  - Vi Lại nói chuyện Nguyễn Huy giết trâu khao quân,
- **1-2 → human** (ok)
  - 漢 因此，遂與其黨奔入總屯寨所不提。
  - Vi trong khi ăn uống thoải mái,
  - Vi không ai để ý để phòng.
- **1-1 → human** (ok)
  - 漢 却说阮暉方以牛酒犒軍，一時快飲，不暇他顧，各向飽醉。
  - Vi Mọi người vui say cho đến lúc trời gần xế bóng.

