# triage report

τ_auto = 0.9 (chưa hiệu chỉnh trên gold). LLM: `vllm:Qwen/Qwen3-14B-AWQ`.
Vùng bất định: 170, trả lời LLM dùng được: 169 (166 đúng luật ngay, 3 phải sửa, 3 giá trị/nhóm bị sửa hoặc bỏ; 1 trả lời đọc được nhưng không có đường trên lưới của vùng). LLM đổi cách nhóm: 114.

Prompt vùng: câu Hán H1..Hn (kèm MT) và đoạn Việt chia vế `[1]..[m]`; LLM trả số vế cuối của mỗi câu Hán (`{"ends": [...], "labels": [...]}`). Sửa: kẹp vào 0..m, cắt/bù cho đủ n số, số giảm thì nâng bằng số trước. Vùng không dùng được giữ bead MAP với trạng thái theo luật thường. Nhóm của LLM vẫn phải qua judge `ok` và (trùng MAP hoặc `p_llm` ≥ τ) mới thành `llm`.

## Trạng thái

| status | bead | đv Hán | đv Việt |
|---|---|---|---|
| auto | 1198 (51.8%) | 1200 | 2976 |
| llm | 337 (14.6%) | 337 | 926 |
| human | 777 (33.6%) | 729 | 1908 |

## Judge trên bead posterior ≥ 0.9

286/1689 (16.9%) bị judge chấm khác `ok`: OMISSION 243, ADDITION 29, MISSING 14

Nhãn judge trên toàn bộ bead: ok 1907, OMISSION 305, ADDITION 74, MISSING 26

### 10 ví dụ posterior cao nhưng judge không ok

- **1.1 1-1** p=0.991 OMISSION: Thiếu tên 'Cảnh' trong tên nhân vật
  - 漢 生得一男，諱景律。
  - Vi Cụ tổ sinh hạ được một người con trai tên là Luật.
- **1.1 1-3** p=0.998 OMISSION: Thiếu thông tin về tổ tiên đời đầu và tên Nguyễn Cảnh Cường
  - 漢 却說景律阮景强初祖從父居玉山村，以針灸爲業。
  - Vi Luật theo cha cư ngụ tại xóm Ngọc Sơn. Đến khi cha mất, Luật mang bầu giác và kim chích đi làm nghề châm cứu.
- **1.1 1-1** p=0.919 OMISSION: Thiếu thông tin về lý do dựng nhà và tên địa điểm cụ thể.
  - 漢 因結屋於山下。
  - Vi Luật nhân đó dựng túp nhà dưới chân Rú Nguộc để ở.
- **1.1 1-2** p=1.000 ADDITION: Thêm 'sao vàng' và 'chỗ đau' không có trong văn Hán
  - 漢 又令以黑豆牛膝煎湯，擦塗其外。
  - Vi Lại cho đem hắc đậu và ngưu tất sao vàng, sắc lấy nước bôi lên chỗ đau.
- **1.1 1-4** p=0.975 OMISSION: Thiếu ý 'dẫn theo đệ tử' và 'bày tỏ lòng biết ơn' trong bản dịch Việt.
  - 漢 患者依囑常服，纔得月餘而愈，行步康健，遂率徒弟逕往玉山醫家報義。
  - Vi Bệnh nhân theo lời dặn uống thuốc đều, chỉ hơn một tháng bệnh đã khỏi, đi lại được, bèn cùng người nhà đến Rú Nguộc để tạ ơn thầy thuốc.
- **1.1 1-2** p=0.999 OMISSION: Thiếu ý 'đợi' và 'được đãi' trong bản dịch Việt.
  - 漢 賓主安席，待以紅飯藜羹。
  - Vi Khách ngồi được một lát, Cảnh mang cơm hầm canh rau ra tiếp.
- **1.1 1-1** p=1.000 OMISSION: Thiếu thông tin về 'phong vị' và tên 'Thời Hạo' trong bản dịch Việt.
  - 漢 客微顧灝家，的是寒酸風味。
  - Vi Khách chỉ nhìn qua cảnh nhà là biết thầy thuốc nghèo túng.
- **1.1 1-2** p=0.959 OMISSION: Thiếu ý 'bày tỏ lòng biết ơn' và 'dắt một con lừa' thay bằng 'dắt một con bò'.
  - 漢 數日復使親孫牽沙牢一隻，往玉山權以謝醫者。
  - Vi Mấy ngày sau, ông lão sai đứa cháu dắt một con bò đến xóm Ngọc Sơn để biểu thầy thuốc.
- **1.1 1-2** p=0.959 OMISSION: Thiếu từ 'lập nghiệp' và 'lũng' không có trong bản dịch
  - 漢 阮灝既得黃牢，因開墾山下隴田，耕種立業。
  - Vi Có được con bò, Nguyễn Cảnh bèn cày vỡ ruộng rẩy dưới chân núi trồng cấy để sinh sống.
- **1.1 1-2** p=1.000 OMISSION: Thiếu ý 'tận tâm mời gọi' và 'tìm kiếm nơi thuận lợi' từ văn Hán.
  - 漢 因與他結友，潛心迎請，營求吉地。
  - Vi Họ Chu bèn kết giao với cụ già, có ý muốn nhờ cụ tìm hộ cho ngôi đất quý.

## 15 vùng LLM đổi cách nhóm

### vùng 0 (tiết 1.1)
MAP: 1-1 p=0.93 · 1-2 p=0.82 · 1-2 p=0.82 · 1-1 p=1.00 · 1-4 p=0.80 · 1-3 p=0.80 · 1-3 p=0.99

- **1-2 → human** (ok)
  - 漢 天地生我祖享。
  - Vi Trời đất sinh ra tổ tiên ta được hưởng non cao Ngọc Lĩnh,
  - Vi nước biếc Lam Giang.
- **1-1 → human** (ok)
  - 漢 玉嶺之山高，藍江之水秀，真名相將所出。
  - Vi Đây thực là nơi sinh ra nhiều tướng văn tướng võ tài ba,
- **1-2 → llm** (ok)
  - 漢 才大有爲，芳流書劍，輔佐黎皇，洪圖大定。
  - Vi danh lừng thư kiếm,
  - Vi từng phò giúp vua Lê ổn định cơ đồ,
- **1-1 → llm** (ok)
  - 漢 後世子孫，享國恩長，萬代不易。
  - Vi khiến con cháu sau này hưởng ơn nước dài lâu muôn đời không đổi.
- **1-3 → human** (ok)
  - 漢 驩州阮景族鼻祖諱景吕，海陽省東潮縣千里坊人也。
  - Vi Thoạt đầu,
  - Vi cụ tổ tên là Lữ,
  - Vi nguyên người phương Thiên Lý,
- **1-6 → human** (ok)
  - 漢 胡末，吴人南侵，景吕避亂，至清華省嘉遠縣。
  - Vi huyện Đông Triều.
  - Vi Đến cuối đời Hồ,
  - Vi khi người Ngô sang xâm lược nước Nam,
  - Vi cụ tổ chạy loạn tới huyện Gia Viễn trấn Thanh Hoa.
  - Vi Sau đó lại lánh vào làng Tuân Lý,
  - Vi huyện Hương Sơn,
- **1-1 → human** (ok)
  - 漢 後流居驩州，寓於香山縣循禮社。
  - Vi thuộc Hoan Châu.

### vùng 1 (tiết 1.1)
MAP: 1-2 p=0.94 · 1-4 p=0.90 · 1-6 p=0.93

- **1-2 → llm** (ok)
  - 漢 時方兵革，遷徙無常。
  - Vi Hồi bấy giờ đang cơn ly loạn,
  - Vi di chuyển nay đây mai đó vô chừng.
- **1-3 → human** (ok)
  - 漢 幸遇我朝太祖起兵藍山，經已十年，剪除吴賊，天下大定。
  - Vi May gặp lúc Lê Thái Tổ dấy binh ở Lam Sơn,
  - Vi trừ diệt giặc Ngô,
  - Vi thiên hạ đại định.
- **1-7 → human** (ok)
  - 漢 景吕始達岸，過南塘縣長閣、花林、東烈等社，住玉山津，以撑船横渡，濟人爲業。
  - Vi Cụ tổ dời đến bên sông,
  - Vi lần theo các xã Trường Cát,
  - Vi Hoa Lâm,
  - Vi Đông Liệt thuộc huyện Nam Đường,
  - Vi đến cư ngụ tại bến Ngọc Sơn,
  - Vi làm nghề đưa đò ngang,
  - Vi chở người qua sông kiếm tiền độ nhật.

### vùng 4 (tiết 1.1)
MAP: 1-6 p=1.00 · 1-4 p=0.89 · 1-1 p=0.91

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
- **1-0 → human** (OMISSION)
  - 漢 將陋嗇節，姑少待耶？」

### vùng 5 (tiết 1.1)
MAP: 1-2 p=1.00 · 1-4 p=0.86 · 1-3 p=0.90

- **1-2 → human** (OMISSION)
  - 漢 因與他結友，潛心迎請，營求吉地。
  - Vi Họ Chu bèn kết giao với cụ già,
  - Vi có ý muốn nhờ cụ tìm hộ cho ngôi đất quý.
- **1-3 → human** (ok)
  - 漢 老翁以他阻期趣，限以冬來再會於大同，不負其約，仍各餞别。
  - Vi Cụ già cho biết không thể trì hoãn công việc trước mắt của mình,
  - Vi hứa mùa đông tới sẽ gặp lại họ Chu ở xã Đại Đồng,
  - Vi quyết không sai hẹn.
- **1-4 → human** (ok)
  - 漢 後老翁依期，循途而往。
  - Vi Thế rồi họ chia tay nhau.
  - Vi Được ít lâu,
  - Vi y theo lời hẹn,
  - Vi cụ già lần lối trở lại Đại Đồng.

### vùng 6 (tiết 1.1)
MAP: 1-1 p=0.99 · 1-3 p=0.85 · 1-2 p=0.85 · 1-1 p=0.67 · 1-3 p=0.67 · 1-2 p=1.00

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

### vùng 7 (tiết 1.1)
MAP: 1-1 p=0.99 · 1-0 p=0.92 · 1-6 p=0.92

- **1-2 → human** (ok)
  - 漢 耕者催讓老人上坐。
  - Vi Chủ nhà nhường giường cho khách ngồi.
  - Vi Được một lúc,
- **1-1 → human** (ok)
  - 漢 良久，謂曰有作飯者，命童入向竈。
  - Vi chủ nhà sai làm cơm.
- **1-4 → human** (ok)
  - 漢 老翁曰：「原往沙南，經過安全，欲往大同憲朗訪尋舊義，不想到此，故行間有忽於齊備。」
  - Vi Cụ già nói:
  - Vi “Hai cha con tôi từ Sa Nam định qua An Toàn đi Hiến Lãng thuộc tổng Đại Đồng tìm thăm người bạn cũ,
  - Vi không dè lỡ đường,
  - Vi chưa chuẩn bị gì cả”.

### vùng 8 (tiết 1.1)
MAP: 1-3 p=0.99 · 1-5 p=0.44 · 1-2 p=0.71 · 1-0 p=0.64 · 1-4 p=0.52 · 1-0 p=0.57 · 1-4 p=0.69 · 1-5 p=0.74 · 1-5 p=1.00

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
- **1-4 → human** (ok)
  - 漢 禮畢，後捧出廬外間撫起老翁父子，始以進食。
  - Vi tính danh.
  - Vi Gia chủ đáp:
  - Vi “Tôi họ Nguyễn,
  - Vi tên Cảnh.
- **1-3 → human** (ok)
  - 漢 須臾，茶闌芙接，老翁請家主吐實姓名、世業。
  - Vi Ông nội tôi vốn người phường Thiên Lý,
  - Vi huyện Đông Triều (tỉnh Hải Dương).
  - Vi Cuối đời Hồ loạn lạc,
- **1-4 → human** (ok)
  - 漢 主人曰：「吾姓阮，名灝，祖父本東潮千里人也。
  - Vi quân phương Bắc sang xâm lấn.
  - Vi Từ trên nguồn đến dưới biển giặc giã nhiều nhương,
  - Vi dân các nơi đều khốn đốn.
  - Vi Vì vậy các cụ tổ tôi phải dắt díu nhau rời bỏ quê hương lưu lạc đến đây không biết đả bao nhiêu năm.
- **1-0 → human** (OMISSION)
  - 漢 方胡末大亂，北寇來侵，山賊海賊多所攪擾，方民搖動，故先人提携相保，離貫上程，流落於此，不知幾星霜。

### vùng 9 (tiết 1.1)
MAP: 1-3 p=0.98 · 1-2 p=0.72 · 1-3 p=0.74 · 1-1 p=1.00

- **1-2 → human** (ok)
  - 漢 小人遇時飢饉，至親早亡，存權殯於濃寺處。
  - Vi Gặp hồi đói kém,
  - Vi bố mẹ đều mất sớm.
- **1-2 → human** (ok)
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

### vùng 10 (tiết 1.1)
MAP: 1-2 p=0.97 · 1-0 p=0.82 · 1-5 p=0.79 · 1-3 p=0.96 · 1-2 p=0.68 · 1-4 p=0.90 · 1-5 p=0.96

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
- **1-3 → human** (ok)
  - 漢 老翁料想荒歉時節，人心厚待，不可捐忽。
  - Vi mời mọc rất ân cần.
  - Vi Ông cụ nghĩ bụng rằng đang khi đói kém mà người ta lại tiếp đãi hậu hĩnh như thế này,
  - Vi mình sao có thể dửng dưng được.
- **1-4 → llm** (ok)
  - 漢 及辭去，謝曰：「鷄黍厚意，我何時復能報答！」
  - Vi Lúc sắp chia tay,
  - Vi ông cụ từ tạ nói:
  - Vi “Cơm nước hậu tình,
  - Vi chưa biết ngày nào mới có thể đến đáp được!”.
- **1-5 → human** (OMISSION)
  - 漢 灝曰：「飢饉之間，薄湯菲饌未敷本意，豈敢望報。」
  - Vi Cảnh thưa lại rằng:
  - Vi “Đang lúc khó khăn,
  - Vi cơm canh đạm bạc,
  - Vi thật tôi chưa thỏa bụng chút nào,
  - Vi đâu dám trông sự báo đáp”.

### vùng 11 (tiết 1.1)
MAP: 1-3 p=1.00 · 1-3 p=0.71 · 1-8 p=0.79 · 1-6 p=0.69 · 1-8 p=0.83 · 1-2 p=0.99 · 1-4 p=0.84 · 1-0 p=0.83 · 1-2 p=1.00

- **1-2 → human** (ok)
  - 漢 灝本不知老翁有山水才妙，遂分袂入安樂村救病，而放了老翁，逕過同倫馳去。
  - Vi Vốn không biết ông cụ trước mặt mình là một thầy địa lý giỏi,
  - Vi Cảnh chia tay và đi một mạch tới thôn An Lạc chữa bệnh,
- **1-2 → human** (ok)
  - 漢 老翁速入夢山，望地勢祖宗而來。
  - Vi để cho cụ già rẽ qua phía Đồng Luân.
  - Vi Cụ già xăm xăm đi vào núi Mộng Sơn;
- **1-7 → human** (ok)
  - 漢 因「辭樓下殿」，脱到花林社，見一坐玉山，預帳高大有氣，搞得：「辛龍轉巽入左脚，水星結穴」，前後分合可辨，左右龍虎狀如張旗。
  - Vi xem ngôi mộ tổ Nguyễn Cảnh,
  - Vi thấy có kiểu “từ lâu hạ điện”,
  - Vi bèn lần theo long mạch tìm tới xã Hoa Lâm,
  - Vi thấy hòn Ngọc Sơn đỉnh cao to đầy khí thế.
  - Vi Ông cụ phát hiện được ở vùng này một ngôi đất quý:
  - Vi “Tân long chuyển tốn nhập tả hữu,
  - Vi cước kết kim tinh khai thủy huyệt”.
- **1-8 → human** (ok)
  - 漢 向前，大江横過，來水碧清，的是「三公武將」上格龍也。
  - Vi Rất dễ thấy:
  - Vi phía trước thì phân,
  - Vi phía sau thì hợp,
  - Vi bên trái thì rồng,
  - Vi bên phải thì hổ,
  - Vi có vẻ như trương cờ mở lọng vậy.
  - Vi Mặt trước có sông lớn chảy qua,
  - Vi dòng lượn quanh co,
- **1-7 → human** (ok)
  - 漢 那老翁相得此地，堅置一隅牢記在心，不復漏洩，遂向大同、憲朗等社。
  - Vi nước trong leo lẻo.
  - Vi Đây đúng là đất phát “tam công,
  - Vi võ tướng”,
  - Vi một long mạch tuyệt hảo.
  - Vi Tìm được ngôi đất quý,
  - Vi ông cụ gắn ghi vào lòng,
  - Vi không tiết lộ cho ai hay,
- **1-4 → human** (ok)
  - 漢 放入朱家，事跡不在話下。
  - Vi rồi theo con đường cũ,
  - Vi lần qua các xã Đại Đồng,
  - Vi Hiến Lãng tìm đến nhà họ Chu,
  - Vi khỏi phải bàn nữa.
- **1-4 → human** (ADDITION)
  - 漢 却說阮灝自安樂救濟，回到玉山，得三四日後，垂掛疏簾，間看醫旨。
  - Vi Lại nói Nguyễn Cảnh sau khi chữa bệnh ở Yên Lạc về được ba bốn ngày,
  - Vi bỗng một hôm,
  - Vi nhìn qua rèm thưa,
  - Vi thấy có một người từ xa lững thững đi tới.
- **2-2 → human** (ok)
  - 漢 忽聽路上馳驢到門前下來。
  - 漢 來者不是別人，便爲昨夜投宿老翁者也。
  - Vi Người đó không phải ai xa lạ,
  - Vi mà chính là cụ già đêm nao đã ngủ lại ở nhà mình.

### vùng 14 (tiết 1.1)
MAP: 1-3 p=1.00 · 1-2 p=0.51 · 1-2 p=0.50 · 1-2 p=1.00 · 1-3 p=0.80 · 1-1 p=0.99

- **1-3 → human** (OMISSION)
  - 漢 前三峰，後三峰，子孫世世出英雄。
  - Vi Ba trước ba sau,
  - Vi núi trập trùng,
  - Vi Đời đời con cháu phát anh hùng,
- **1-2 → human** (OMISSION)
  - 漢 但嫌水破艮寅宫，女主空房獨宿中。
  - Vi Hiềm vì Cấn Dần dùng nước phá,
  - Vi Con gái thường hay dễ góa chồng.
- **1-2 → llm** (ok)
  - 漢 囑畢辭去。
  - Vi Dặn dò xong,
  - Vi cụ già từ biệt ra đi.
- **1-2 → llm** (ok)
  - 漢 灝謝情益切，送老翁到東烈社安全村而還。
  - Vi Cảnh hết sức biết ơn và tiễn chân ông cụ đến tận thôn An Toàn,
  - Vi xã Đông Liệt mới quay trở lại.
- **1-2 → human** (ok)
  - 漢 灝依囑留心半載，始營塋兆。
  - Vi Cảnh theo lời dặn suy ngẫm đến nửa năm,
  - Vi rồi mới bắt đầu công việc tu tạo mộ triệu,
- **1-2 → human** (ok)
  - 漢 後作成家業，實自此始。
  - Vi đem hài cốt người mẹ cải táng vào đấy.
  - Vi Quả thực từ đấy làm nên gia nghiệp.

### vùng 15 (tiết 1.1)
MAP: 1-8 p=0.95 · 0-1 p=0.71 · 1-4 p=0.73 · 1-3 p=0.96

- **1-7 → human** (ok)
  - 漢 長男諱道，次男諱迪，三男曰宗列，四曰伯芩，五曰暉，六曰暄，七曰昨；其女長曰玉軫，次曰玉奴；凡九人焉。
  - Vi Con trai lớn húy là Đạo.
  - Vi Người thứ hai húy là Địch.
  - Vi Người thứ ba húy là Tông Liệt.
  - Vi Người thứ tư húy là Bá Cầm.
  - Vi Người thứ năm húy là Huy.
  - Vi Người thứ sáu húy là Huyên.
  - Vi Người thứ bảy húy là Tạc.
- **1-6 → human** (ok)
  - 漢 正是：七男二女斯爲盛，振起家聲竟是誰？
  - Vi Người con gái lớn tên là Ngọc Chẩn.
  - Vi Người con gái thứ hai tên là Ngọc Nô.
  - Vi Cả thầy chín người.
  - Vi Thật là:
  - Vi Bảy trai hai gái cơ phát đạt,
  - Vi Làm rạng danh nhà đố biết ai?
- **1-3 → human** (OMISSION)
  - 漢 河圖七二，居南爲連珠，欲識誰爲熊羆梟將，須看下文便見。
  - Vi Theo tranh Hà đồ thì con số 7 và con số ở về phương Nam,
  - Vi xếp thành một chuỗi.
  - Vi Muốn biết người nào có tướng mạo hùng bi chờ xem tiết sau sẽ rõ:

### vùng 16 (tiết 1.2)
MAP: 1-1 p=0.99 · 1-0 p=0.94 · 1-2 p=0.95

- **2-1 → human** (ok)
  - 漢 明年辛己應熊羆之兆，蔡氏懷胎。
  - 漢 冬十二月，即生下孩兒。
  - Vi Đến năm Tân Tị (1521) ứng điểm hùng bi bà họ Thái có mang và đến tháng 12 thì sinh nở.
- **1-1 → human** (ok)
  - 漢 時當昭宗光紹六年。
  - Vi Bấy giờ là thời vua Chiêu Tông,
- **0-1 → human** (ADDITION)
  - Vi niên hiệu Quang Thiệu thứ sáu.

### vùng 17 (tiết 1.2)
MAP: 1-3 p=1.00 · 1-3 p=0.86 · 1-3 p=0.86 · 1-3 p=0.70 · 1-2 p=0.58 · 1-1 p=0.64 · 1-8 p=0.76 · 1-4 p=0.77 · 1-6 p=1.00

- **1-3 → llm** (ok)
  - 漢 後來取諱名驩，是爲晉國公，加封雄毅匡濟澤民大王。
  - Vi Ông đặt tên con là Hoan,
  - Vi tức Tấn quận công,
  - Vi về sau được gia phong Hùng nghị khuông tế trạch dân đại vương.
- **1-2 → human** (ok)
  - 漢 景暉既生驩，自是開墾耕作，寓樂於田園之趣。
  - Vi Từ khi sinh Hoan,
  - Vi Huy chăm vỡ đất cấy trồng vui thú cảnh điền viên,
- **1-3 → human** (ok)
  - 漢 其饑食渴飲，居處常事，不在話下。
  - Vi đói thì ăn,
  - Vi khát thì uống,
  - Vi ấy là chuyện thường nhật,
- **1-4 → human** (ok)
  - 漢 且說統元間海陽古齊人莫登庸篡位，改元明德。
  - Vi ở đây không phải nói gì thêm.
  - Vi Lại nói đến năm Thống Nguyên (1522 - 1527) có Mạc Đăng Dung người làng Cổ Tế,
  - Vi đất Hải Dương nổi lên cướp ngôi vua,
  - Vi đổi niên hiệu là Minh Đức.
- **1-2 → llm** (ok)
  - 漢 黎朝舊臣宿將咸憤莫氏無君，各自雄長爭鋒。
  - Vi Đám cựu thần nhà Lê giận vì họ Mạc vô đạo,
  - Vi đã nổi lên hùng cứ các nơi.
- **1-2 → human** (ok)
  - 漢 方民擾亂，四方盜賊從茲益起，方民擾亂。
  - Vi Bốn phương nhiều loạn,
  - Vi trộm cướp ngày càng nhiều.
- **1-7 → human** (ok)
  - 漢 是時，南塘山路間有名盜竊起烽火者：如東烈則有名美積、名繩弼；同倫社則有名衙泊、名鶴林；及大同之伯高者；一時蜂蟻，窮里聚謀，擾亂方土。
  - Vi Thời đó có những tên lục lâm sừng sỏ hoạt động ở vùng núi Nam Đường.
  - Vi Đông Liệt thì có tên Mỹ Tích,
  - Vi tên Thằng Bật.
  - Vi Xã Đồng Luân thì có tên Nha Bạt,
  - Vi tên Hạc Lâm.
  - Vi Chúng cùng với Bá Cao ở Đại Đồng tự tập nhau lại bàn mưu tính kế,
  - Vi quấy rối khắp vùng.
- **1-4 → llm** (ok)
  - 漢 弘休子阮暉聞此消息，回守濃邦寨，修設壕塹以備不虞。
  - Vi Hoàng Hưu tử Nguyễn Huy nghe tin này,
  - Vi đã về giữ trại Nùng Bang,
  - Vi sửa sang hào lũy,
  - Vi để phòng bất trắc.
- **1-6 → llm** (ok)
  - 漢 因通報總屬各社村莊長者，共會議曰：一方今黎祚中移，莫朝甫創，故人心不定，馴到亂階。
  - Vi Nhân thể ông mời các trưởng xã, thôn,
  - Vi trang trong tổng cùng về họp,
  - Vi bàn rằng:
  - Vi “Nay phúc nhà Lê đã dời đòi,
  - Vi triều Mạc tiếm quyền,
  - Vi lòng người dao động dần đến hoạn lạc.

### vùng 18 (tiết 1.2)
MAP: 1-2 p=1.00 · 1-3 p=0.70 · 1-0 p=0.70 · 1-2 p=0.98 · 1-1 p=0.72 · 1-2 p=0.72 · 1-4 p=0.85 · 1-2 p=0.93

- **1-2 → llm** (ok)
  - 漢 暉即具牛酒祭告鬼神，歃血共爲盟誓。
  - Vi Huy liền sai chuẩn bị trâu rượu để tế cáo qui thần,
  - Vi rồi cùng nhau sáp huyết ăn thế.
- **1-3 → llm** (ok)
  - 漢 是日，會選丁壯，得數百餘人，俱備器械，設屯所以防禦之。
  - Vi Ngay ngày hôm ấy tổ chức tuyển dinh tráng,
  - Vi được hơn vài trăm người có đầy đủ khí giới,
  - Vi lập đồn sở để phòng chống giặc.
- **1-1 → human** (ok)
  - 漢 時鑒伏者漫山。
  - Vi Lúc ấy bọn Mỹ Tích tự cho mình là hùng mạnh,
- **1-1 → human** (ok)
  - 漢 有渠盜美積者，自負勇健，潛心詐作刺客，唤將手下，猖鯁者三十餘人，陰議到募選所與丁壯雜處，以亂內軍。
  - Vi ngầm sai thủ hạ hơn ba mươi tên trà trộn vào đám người ứng tuyển để gây rối.
- **1-2 → human** (ok)
  - 漢 又報他賊俱爲救應，以成內攻外擊之勢。
  - Vi Lại liên kết với các nhóm giặc khác để ứng cứu cho nhau,
  - Vi hình thành thế nội công ngoại kích,
- **1-1 → human** (ok)
  - 漢 因此，遂與其黨奔入總屯寨所不提。
  - Vi thừa sơ hở đột nhập vào đồn trại...
- **1-3 → human** (ok)
  - 漢 却说阮暉方以牛酒犒軍，一時快飲，不暇他顧，各向飽醉。
  - Vi Lại nói chuyện Nguyễn Huy giết trâu khao quân,
  - Vi trong khi ăn uống thoải mái,
  - Vi không ai để ý để phòng.
- **1-3 → human** (ok)
  - 漢 日晡，忽見鄉中紅燄起，路上塵飛。
  - Vi Mọi người vui say cho đến lúc trời gần xế bóng.
  - Vi Bỗng thấy trong làng bốc lửa,
  - Vi ngoài đường bụi bay...

