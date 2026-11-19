# triage report

τ_auto = 0.9 (chưa hiệu chỉnh trên gold). LLM: `vllm:Qwen/Qwen3-14B-AWQ`.
Vùng bất định: 110, trả lời LLM dùng được: 110 (59 đúng luật ngay, 51 phải sửa: bỏ chỉ số dùng lại / ngoài khoảng, bỏ 28 nhóm bắt chéo hoặc không liền). LLM đổi cách nhóm: 77.

Nhóm bị bỏ khi sửa: các câu của nhóm đó thành bead một vế → `human`. Nhóm còn lại vẫn phải qua judge `ok` và (trùng MAP hoặc `p_llm` ≥ τ) mới thành `llm`.

## Trạng thái

| status | bead | đv Hán | đv Việt |
|---|---|---|---|
| auto | 1267 (57.5%) | 1382 | 1390 |
| llm | 185 (8.4%) | 189 | 213 |
| human | 752 (34.1%) | 722 | 799 |

## Judge trên bead posterior ≥ 0.9

317/1723 (18.4%) bị judge chấm khác `ok`: OMISSION 272, ADDITION 37, MISSING 8

Nhãn judge trên toàn bộ bead: ok 1659, OMISSION 350, ADDITION 148, MISSING 47

### 10 ví dụ posterior cao nhưng judge không ok

- **1.1 1-1** p=0.996 OMISSION: Thiếu thông tin về 'Huy Châu' và tên 'Nguyễn Cảnh' trong bản dịch Việt.
  - 漢 驩州阮景族鼻祖諱景吕，海陽省東潮縣千里坊人也。
  - Vi Thoạt đầu, cụ tổ tên là Lữ, nguyên người phương Thiên Lý, huyện Đông Triều.
- **1.1 1-1** p=0.999 OMISSION: Thiếu tên 'Cảnh' trong tên nhân vật
  - 漢 生得一男，諱景律。
  - Vi Cụ tổ sinh hạ được một người con trai tên là Luật.
- **1.1 1-2** p=0.998 OMISSION: Thiếu thông tin về tổ tiên đời đầu và tên Nguyễn Cảnh Cường
  - 漢 却說景律阮景强初祖從父居玉山村，以針灸爲業。
  - Vi Luật theo cha cư ngụ tại xóm Ngọc Sơn. Đến khi cha mất, Luật mang bầu giác và kim chích đi làm nghề châm cứu.
- **1.1 1-1** p=0.996 ADDITION: Bản Việt thêm ý 'chẳng phải là... đó sao?' không có trong văn Hán.
  - 漢 遂引入那處，指之曰：「此爾先人亡身處也。」
  - Vi Đoạn dẫn Cảnh vào eo Chó Đẻ chỉ tay nói: “Đây chẳng phải là nơi tiên nhân của anh hóa thân đó sao?”
- **1.1 1-1** p=1.000 ADDITION: Thêm 'sao vàng' và 'chỗ đau' không có trong văn Hán
  - 漢 又令以黑豆牛膝煎湯，擦塗其外。
  - Vi Lại cho đem hắc đậu và ngưu tất sao vàng, sắc lấy nước bôi lên chỗ đau.
- **1.1 1-1** p=1.000 OMISSION: Thiếu ý 'dẫn theo đệ tử' và 'bày tỏ lòng biết ơn' trong bản dịch Việt.
  - 漢 患者依囑常服，纔得月餘而愈，行步康健，遂率徒弟逕往玉山醫家報義。
  - Vi Bệnh nhân theo lời dặn uống thuốc đều, chỉ hơn một tháng bệnh đã khỏi, đi lại được, bèn cùng người nhà đến Rú Nguộc để tạ ơn thầy thuốc.
- **1.1 1-1** p=0.999 OMISSION: Thiếu ý 'đợi' và 'được đãi' trong bản dịch Việt.
  - 漢 賓主安席，待以紅飯藜羹。
  - Vi Khách ngồi được một lát, Cảnh mang cơm hầm canh rau ra tiếp.
- **1.1 1-1** p=1.000 OMISSION: Thiếu thông tin về 'phong vị' và tên 'Thời Hạo' trong bản dịch Việt.
  - 漢 客微顧灝家，的是寒酸風味。
  - Vi Khách chỉ nhìn qua cảnh nhà là biết thầy thuốc nghèo túng.
- **1.1 1-2** p=0.981 OMISSION: Thiếu ý 'không định giá quá cao' và 'ngạc nhiên hỏi' trong bản dịch Việt.
  - 漢 而前日賣藥，竟不濫價，因怪問曰：「家居勤苦，須要探囊以給日用。
  - Vi Vậy mà hôm trước khi bốc thuốc, thầy lấy rất ít tiền. Khách ngạc nhiên hỏi: “Gia đình thầy vất vả, khổ sở, chỉ dựa vào túi tiền để chi dụng qua ngày.
- **1.1 1-1** p=0.970 OMISSION: Thiếu ý 'đáng tiếc' và 'viết toa thuốc' trong bản dịch Việt.
  - 漢 奈昨者爲我施頒方，又作辭錢意；
  - Vi Vậy mà hôm trước bốc thuốc, thầy lại cứ từ chối lấy nhiều tiền.

## 15 vùng LLM đổi cách nhóm

### vùng 0 (tiết 1.1)
MAP: 1-1 p=0.99 · 0-1 p=0.58 · 1-1 p=0.59 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 順天庚戌年，攢造户籍，因著入玉山村。
  - Vi Đến năm Canh Tuất niên hiệu Thuận Thiên (1430), nhân làm hộ tịch, cụ xin nhập tịch làm dân xóm Ngọc Sơn.
- **1-2 → human** (ADDITION)
  - 漢 晚年不記，葬處不詳。
  - Vi Cuối đời cụ như thế nào, không thấy ghi chép.
  - Vi Nơi an táng cũng không rõ.
- **1-1 → human** (OMISSION)
  - 漢 生得一男，諱景律。
  - Vi Cụ tổ sinh hạ được một người con trai tên là Luật.

### vùng 1 (tiết 1.1)
MAP: 2-1 p=0.99 · 0-1 p=0.93 · 1-2 p=0.72 · 0-1 p=0.78 · 0-1 p=1.00 · 0-1 p=1.00 · 0-1 p=0.99 · 1-1 p=0.97 · 0-1 p=0.73 · 1-1 p=0.73 · 1-2 p=0.84 · 1-1 p=1.00

- **1-1 → human** (ok)
  - 漢 其性和善，人多愛之。
  - Vi Vốn tính hiền lành, được xóm giềng nhiều người yêu mến, Luật nhân đó dựng túp nhà dưới chân Rú Nguộc để ở.
- **0-1 → human** (ADDITION)
  - Vi Khổ nổi sau cơn loạn lạc, lại xẩy ra mất mùa, phương dân đói kém, hàng nghìn dặm ruộng nương không được cấy trồng.
- **1-1 → human** (ok)
  - 漢 因結屋於山下。
  - Vi Sống dưới chân Ngọc Sơn được dăm năm, một hôm Luật vất bầu giác lên vai đi về phía xóm Sạ Lương, xã Đông Liệt để hành nghề.
- **1-2 → human** (ok)
  - 漢 經五載餘，一日往東烈社乍梁村，纔到腰狂庭處，忽爲虎所傷，其虎仍以爪掘地埋之。
  - Vi Vừa tới eo Chó Đẻ, ngước thấy rừng cây um tùm, đường sá hoang vắng.
  - Vi Đi chưa được mấy bước, bỗng nghe tiếng gầm vang, rồi Sơn tinh nhảy xổ ra, Nguyễn Luật ngã lăn xuống, hổ không nỡ ăn thịt, chỉ dùng chân bới đất lấp kín thi hài.
- **0-1 → human** (ADDITION)
  - Vi Năm mất không thấy ghi (chỉ biết về sau, khi con cháu có công lớn với bản triều, Luật được phong tặng là khai quốc suy trung dương nghĩa phụ quốc công thần, quản lĩnh Thiết đột trung thánh dục tướng Diễn Phúc hầu.
- **0-1 → human** (ADDITION)
  - Vi Đến khoảng niên hiệu Hoàng Định (1601 1619), lại được phong làm Á quận công).
- **0-1 → human** (ADDITION)
  - Vi Ông sinh được một người con trai lớn tên là Cảnh.
- **1-1 → llm** (ok)
  - 漢 男子灝見父不還，求卜於市。
  - Vi Cảnh thấy cha không về, vội vàng chạy ra chợ xem bói.
- **0-1 → human** (ADDITION)
  - Vi Thầy bói vốn là người thạo về Dịch lý, đã gieo tiền xin âm dương, được quẻ “Kỷ tị nhật thần, đắc Chấn chi nhị”.
- **1-1 → llm** (ok)
  - 漢 卜人善推《易》理，具以虎葬語之。
  - Vi Thầy bói dựa vào quẻ bói, đã kể lại hết cho Cảnh nghe chuyện hồ vừa mai táng Luật.
- **1-2 → human** (OMISSION)
  - 漢 男子灝因直到乍梁村細問，忽逢村中老叟謂曰：「昨有灸公遇此，不幸爲老翁俗號虎爲老翁所害，棄其瓢篋，人共知之。」
  - Vi Cảnh tạ ơn gạt lệ trở về, rồi đi thẳng đến thôn Sạ Lương hỏi thăm tin tức.
  - Vi Bỗng gặp một ông lão trong thôn cho biết: “Hôm qua có thầy châm cứu tới đây, không may bị lão ông (tục gọi hổ là lão ông) hại chết, vứt cả túi bầu giác ra đó, mọi người đều biết cả”.
- **1-1 → human** (ADDITION)
  - 漢 遂引入那處，指之曰：「此爾先人亡身處也。」
  - Vi Đoạn dẫn Cảnh vào eo Chó Đẻ chỉ tay nói: “Đây chẳng phải là nơi tiên nhân của anh hóa thân đó sao?”

### vùng 2 (tiết 1.1)
MAP: 1-1 p=1.00 · 1-0 p=0.99 · 2-2 p=0.88 · 1-1 p=0.82 · 1-0 p=0.84 · 3-1 p=0.98 · 1-1 p=0.55 · 1-1 p=0.53 · 1-1 p=0.98

- **1-1 → llm** (ok)
  - 漢 因傳示子孫，認爲祖墓。
  - Vi Bèn cho con cháu nhận đó là ngôi mộ tổ.
- **0-1 → human** (ADDITION)
  - Vi Cảnh dáng vẻ khoan hòa, thích làm việc thiện.
- **0-1 → human** (ADDITION)
  - Vi Học được nghề y, ông thường có ý bốc thuốc chữa bệnh để cứu giúp người đời.
- **0-1 → human** (ADDITION)
  - Vi Già trẻ một vùng đều chịu ơn ông.
- **1-1 → human** (ok)
  - 漢 至後世子孫有大功於國，加封阮景律爲開國推忠揚義輔國功臣，管領鐵突忠聖翊將演福侯。
  - Vi Giàu lòng nhân đức, ông lên núi hái thuốc và thường vào Nam Phong lấy các loại thuốc như hậu phác, ngũ gia bì, ty giải, thổ phục linh v.v... Một hôm, đến xứ Long Tinh lấy mẫu đơn, hoắc hương, trần bì, hương phụ, khi quay về đến xã Đại Đồng, ông rẽ vào nghỉ tại nhà một người bạn.
- **1-0 → human** (MISSING)
  - 漢 弘定年間，復加贈亞郡公。
- **1-0 → human** (MISSING)
  - 漢 其父考景呂蒙贈肇先侯。
- **1-0 → human** (MISSING)
  - 漢 人皆謂此地之鍾靈云。
- **1-0 → human** (MISSING)
  - 漢 所生一男，諱灝。
- **1-0 → human** (OMISSION)
  - 漢 却說男子諱灝體貌温和，其性樂善。
- **1-0 → human** (OMISSION)
  - 漢 學得醫方，每好濟生度物，施藥療病，一方長幼，咸受其賜。
- **1-0 → human** (ADDITION)
  - 漢 常入南峯採藥，途經大同社，入宿友家。
- **1-1 → human** (ADDITION)
  - 漢 時有鄰叟年老，偶攖足疾，已經一載。
  - Vi Cạnh nhà, có một ông lão thuộc hạng khá giả, con cháu đông đúc, tuổi ngoại 60, ốm từ một năm rồi mà nay vẫn chưa khỏi.
- **1-1 → human** (OMISSION)
  - 漢 聞得藥師阮灝係是名醫，即使人延之。
  - Vi Nghe Cảnh là danh y, ông lão liền cho người sang mời.
- **1-1 → llm** (ok)
  - 漢 此老叟具酒殽款待，已而出錢緍，請爲施藥。
  - Vi Khách vào nhà vừa ngồi, ông lão đã sai dọn cơm rượu thiết đãi, rồi bỏ luôn ra năm quan tiền nhờ xem bệnh cho thuốc.

### vùng 4 (tiết 1.1)
MAP: 1-2 p=1.00 · 1-1 p=0.57 · 1-1 p=0.57 · 1-1 p=0.99 · 1-1 p=0.85 · 2-2 p=0.80 · 1-0 p=0.69 · 1-3 p=0.87 · 1-1 p=1.00

- **1-2 → human** (OMISSION)
  - 漢 唤客美妹招手接，長途遊子適情寧！
  - Vi Vẫy tay gọi khách, cô hàng đẹp.
  - Vi Du tử đường xa thử một phen!
- **1-1 → human** (OMISSION)
  - 漢 《適情寧》者匪特壯遊，抑亦老情有所歆慕。
  - Vi Những khách vào ăn uống thoải mái ở đây nếu không phải là hạng tráng du, thì cũng là người quen lui tới vì hâm mộ.
- **1-1 → llm** (ok)
  - 漢 遂蹇裳入館，以爲大同亦遠，盡括袖中府庫，一時翫飲。
  - Vi Cụ già vén áo bước vào quán, nghĩ rằng Đại Đồng hãy còn xa, thôi thì dốc cả hầu bao say sưa một bữa.
- **1-1 → human** (OMISSION)
  - 漢 及酒蘭茶歇，杖棹童從。
  - Vi Đến khi rượu tàn trà cạn, tớ thầy mới dò lối lên đường.
- **1-1 → human** (OMISSION)
  - 漢 纔顧影間，子午已作縫針矣，猶不以爲晚。
  - Vi Trời đã xế chiều mà vẫn ngỡ là chưa muộn.
- **1-1 → human** (ok)
  - 漢 足雖程途，眼迷風水，貴人之步，尚且寬遲，不覺始到花林。
  - Vi Chân tay bước mà mắt vẫn say nhìn cảnh đẹp xung quanh.
- **2-2 → human** (ok)
  - 漢 擡頭一望，日已啣山。
  - 漢 遂於江沿長進一遭。
  - Vi Thủng tha thủng thỉnh, bất giác đi đến Hoa Lâm, ngẩng mặt trông lên, mặt trời đã gác núi.
  - Vi Hai thầy trò rẽ xuống ven sông đi một hồi thì tới chân Ngọc Sơn.
- **1-2 → human** (ok)
  - 漢 俄就玉山脚下，望於隴旁，忽見一耕夫甚偉，向前問曰：「此耕者何人也？」
  - Vi Bỗng thấy bên nương có một người thợ cày thân hình vạm vỡ.
  - Vi Thầy trò bước tới hỏi rằng: “Bác người ở đâu?”.
- **1-0 → human** (MISSING)
  - 漢 耕者曰：「吾鄉人也。」
- **0-1 → human** (ADDITION)
  - Vi Người thợ cày đáp: “Tôi người làng này”.

### vùng 6 (tiết 1.1)
MAP: 1-1 p=0.99 · 2-2 p=0.85 · 1-2 p=0.49 · 1-0 p=0.51 · 1-1 p=0.99

- **1-1 → llm** (ok)
  - 漢 要當殺鷄飯，以半分預先告祭，一可以先爲孝，二得助老翁父子千里飢勞。」
  - Vi Ta cứ đồ xôi và giết gà đi, lấy một nửa cúng gia tiên, vừa giữ tròn đạo hiếu, vừa có cái để tiếp cha con vị khách đường xa chắc đang đói và mệt lắm.
- **0-1 → human** (ADDITION)
  - Vi Nửa xôi và thịt còn lại sẽ dùng để cúng gia tiên chính thức vào ngày mai”.
- **1-1 → human** (ok)
  - 漢 時老翁父子卧在廬外，假作行勞鼾睡，以窺其意思。
  - Vi Bấy giờ hai cha con cụ già tuy đang nằm ở phòng ngoài vờ ngáy to lên, kỳ thực họ vẫn chú ý theo dõi đầy đủ câu chuyện.
- **1-1 → human** (ok)
  - 漢 只聽得家主傳餐，令以糯米半勺，黑豆一斗煮飯。
  - Vi Bàn định xong đâu đấy, gia đình người thợ cày cứ thế mà làm.
- **1-1 → human** (ok)
  - 漢 又烹割鷄觜一半既熟，盛以竹編盤，拜告祖先嘗。
  - Vi Sau khi cúng gia tiên, chủ nhà đem đồ cúng ra mời khách.
- **1-0 → human** (OMISSION)
  - 漢 禮畢，後捧出廬外間撫起老翁父子，始以進食。
- **1-1 → llm** (ok)
  - 漢 須臾，茶闌芙接，老翁請家主吐實姓名、世業。
  - Vi Ăn xong, trong khi trà thuốc, cụ già xin gia chủ cho biết rõ gốc gác, tính danh.

### vùng 7 (tiết 1.1)
MAP: 1-3 p=1.00 · 1-1 p=0.89 · 1-1 p=0.88 · 1-1 p=0.87 · 2-1 p=0.89 · 1-1 p=1.00 · 2-2 p=0.51 · 1-1 p=0.99

- **1-3 → llm** (ok)
  - 漢 方胡末大亂，北寇來侵，山賊海賊多所攪擾，方民搖動，故先人提携相保，離貫上程，流落於此，不知幾星霜。
  - Vi Cuối đời Hồ loạn lạc, quân phương Bắc sang xâm lấn.
  - Vi Từ trên nguồn đến dưới biển giặc giã nhiều nhương, dân các nơi đều khốn đốn.
  - Vi Vì vậy các cụ tổ tôi phải dắt díu nhau rời bỏ quê hương lưu lạc đến đây không biết đả bao nhiêu năm.
- **1-1 → human** (OMISSION)
  - 漢 小人遇時飢饉，至親早亡，存權殯於濃寺處。
  - Vi Gặp hồi đói kém, bố mẹ đều mất sớm.
- **1-1 → human** (OMISSION)
  - 漢 因此，心不忍離，憑守先人舊宅，蓋築卑狹以居家小。
  - Vi Vì mộ các cụ hiện còn tại Chùa Nùng nên chúng tôi không nỡ rời bỏ, định cứ lưu lại đây để giữ chỗ ở cũ của tổ tiên.
- **1-1 → human** (OMISSION)
  - 漢 冬之夜寒，秋之露霧不免侵染。
  - Vi Che chum túp nhà nho nhỏ cho vợ con ở, mùa đông thì lạnh lẽo, mùa thu thì sương móc, rất dễ nhiễm bệnh tật.
- **1-1 → human** (ok)
  - 漢 我常專醫賣藥以給家小。
  - Vi Tôi thường phải đi làm thuốc để nuôi sống gia đình, nhưng miệng ăn thì nhiều mà tiền của có hạn, sớm hôm thiếu thốn.
- **1-0 → human** (MISSING)
  - 漢 但人口尚繁，厨資不足，故朝夕之間尚有告匱。
- **1-1 → llm** (ok)
  - 漢 今蒙及慰問，敢不吐盡真情。」
  - Vi Nay cụ có lòng hỏi tới, há không thổ lộ hết chân tình”.
- **1-1 → human** (ADDITION)
  - 漢 老翁暗知灝意，且言語非出於尋常。
  - Vi Qua cách ăn nói của gia chủ, ông cụ biết Nguyễn Cảnh rất thành thật và cho rằng đây là con người sâu sắc.
- **1-1 → human** (ok)
  - 漢 及天將明，阮灝扛薪柴一擔入鄉中，易剛得米一斗，大酒一樽，帶回仍命家人煮飯，並前糯米半勻，黑豆一斗，合蒸及鷄半隻，一時煮熟具設，煎香拜禮。
  - Vi Sáng hôm sau, Cảnh gánh một gánh củi vào làng đổi được hai đấu gạo trắng và một chai rượu tăm mang về, bảo người nhà nấu cơm và đem các thứ hôm qua còn lại để lại bày cỗ cúng.
- **1-0 → human** (MISSING)
  - 漢 禮畢，復敬捧酒饌款待老翁父子，一時勸勉，甚敬重焉。
- **0-1 → human** (ADDITION)
  - Vi Cúng xong, bưng rượu cùng thức ăn ra khoản đãi hai cha con ông cụ, mời mọc rất ân cần.

### vùng 8 (tiết 1.1)
MAP: 1-1 p=0.99 · 2-2 p=0.65 · 0-1 p=0.64 · 1-2 p=0.95 · 2-1 p=0.76 · 1-1 p=0.75 · 1-0 p=0.75 · 1-1 p=0.99

- **1-1 → human** (OMISSION)
  - 漢 灝本不知老翁有山水才妙，遂分袂入安樂村救病，而放了老翁，逕過同倫馳去。
  - Vi Vốn không biết ông cụ trước mặt mình là một thầy địa lý giỏi, Cảnh chia tay và đi một mạch tới thôn An Lạc chữa bệnh, để cho cụ già rẽ qua phía Đồng Luân.
- **1-1 → human** (ok)
  - 漢 老翁速入夢山，望地勢祖宗而來。
  - Vi Cụ già xăm xăm đi vào núi Mộng Sơn; xem ngôi mộ tổ Nguyễn Cảnh, thấy có kiểu “từ lâu hạ điện”, bèn lần theo long mạch tìm tới xã Hoa Lâm, thấy hòn Ngọc Sơn đỉnh cao to đầy khí thế.
- **1-2 → human** (ok)
  - 漢 因「辭樓下殿」，脱到花林社，見一坐玉山，預帳高大有氣，搞得：「辛龍轉巽入左脚，水星結穴」，前後分合可辨，左右龍虎狀如張旗。
  - Vi Ông cụ phát hiện được ở vùng này một ngôi đất quý: “Tân long chuyển tốn nhập tả hữu, cước kết kim tinh khai thủy huyệt”.
  - Vi Rất dễ thấy: phía trước thì phân, phía sau thì hợp, bên trái thì rồng, bên phải thì hổ, có vẻ như trương cờ mở lọng vậy.
- **1-2 → human** (OMISSION)
  - 漢 向前，大江横過，來水碧清，的是「三公武將」上格龍也。
  - Vi Mặt trước có sông lớn chảy qua, dòng lượn quanh co, nước trong leo lẻo.
  - Vi Đây đúng là đất phát “tam công, võ tướng”, một long mạch tuyệt hảo.
- **1-1 → human** (ok)
  - 漢 那老翁相得此地，堅置一隅牢記在心，不復漏洩，遂向大同、憲朗等社。
  - Vi Tìm được ngôi đất quý, ông cụ gắn ghi vào lòng, không tiết lộ cho ai hay, rồi theo con đường cũ, lần qua các xã Đại Đồng, Hiến Lãng tìm đến nhà họ Chu, khỏi phải bàn nữa.
- **1-0 → human** (MISSING)
  - 漢 放入朱家，事跡不在話下。
- **1-1 → human** (OMISSION)
  - 漢 却說阮灝自安樂救濟，回到玉山，得三四日後，垂掛疏簾，間看醫旨。
  - Vi Lại nói Nguyễn Cảnh sau khi chữa bệnh ở Yên Lạc về được ba bốn ngày, bỗng một hôm, nhìn qua rèm thưa, thấy có một người từ xa lững thững đi tới.
- **1-1 → human** (ok)
  - 漢 忽聽路上馳驢到門前下來。
  - Vi Người đó không phải ai xa lạ, mà chính là cụ già đêm nao đã ngủ lại ở nhà mình.
- **1-0 → human** (OMISSION)
  - 漢 來者不是別人，便爲昨夜投宿老翁者也。

### vùng 11 (tiết 1.2)
MAP: 3-1 p=1.00 · 2-1 p=0.59 · 1-1 p=0.97

- **1-1 → human** (ok)
  - 漢 初娶憲朗女，生暖。
  - Vi Hồi đầu ông lấy người con gái ở Hiến Lãng sinh ra Noãn, sau đến Đô Lương, lấy thêm người con gái nhà họ Thái tên là Tế mới mười ba tuổi (sinh năm Mậu Thìn, 1508), nhân đó làm luôn nhà tại Đô Lương để ở.
- **1-0 → human** (OMISSION)
  - 漢 後到都梁，娶蔡氏女諱細也，年十三戊辰年生。
- **1-0 → human** (ok)
  - 漢 因結屋於都梁。
- **1-1 → human** (ok)
  - 漢 明年辛己應熊羆之兆，蔡氏懷胎。
  - Vi Đến năm Tân Tị (1521) ứng điểm hùng bi bà họ Thái có mang và đến tháng 12 thì sinh nở.
- **1-0 → human** (ok)
  - 漢 冬十二月，即生下孩兒。
- **1-1 → llm** (ok)
  - 漢 時當昭宗光紹六年。
  - Vi Bấy giờ là thời vua Chiêu Tông, niên hiệu Quang Thiệu thứ sáu.

### vùng 12 (tiết 1.2)
MAP: 1-1 p=0.91 · 2-1 p=0.43 · 2-1 p=0.72 · 1-2 p=0.48 · 1-1 p=0.98

- **1-1 → llm** (ok)
  - 漢 是日，會選丁壯，得數百餘人，俱備器械，設屯所以防禦之。
  - Vi Ngay ngày hôm ấy tổ chức tuyển dinh tráng, được hơn vài trăm người có đầy đủ khí giới, lập đồn sở để phòng chống giặc.
- **1-1 → human** (ok)
  - 漢 時鑒伏者漫山。
  - Vi Lúc ấy bọn Mỹ Tích tự cho mình là hùng mạnh, ngầm sai thủ hạ hơn ba mươi tên trà trộn vào đám người ứng tuyển để gây rối.
- **1-0 → human** (OMISSION)
  - 漢 有渠盜美積者，自負勇健，潛心詐作刺客，唤將手下，猖鯁者三十餘人，陰議到募選所與丁壯雜處，以亂內軍。
- **1-1 → human** (ok)
  - 漢 又報他賊俱爲救應，以成內攻外擊之勢。
  - Vi Lại liên kết với các nhóm giặc khác để ứng cứu cho nhau, hình thành thế nội công ngoại kích, thừa sơ hở đột nhập vào đồn trại...
- **1-0 → human** (OMISSION)
  - 漢 因此，遂與其黨奔入總屯寨所不提。
- **1-1 → human** (ADDITION)
  - 漢 却说阮暉方以牛酒犒軍，一時快飲，不暇他顧，各向飽醉。
  - Vi Lại nói chuyện Nguyễn Huy giết trâu khao quân, trong khi ăn uống thoải mái, không ai để ý để phòng.
- **0-1 → human** (ADDITION)
  - Vi Mọi người vui say cho đến lúc trời gần xế bóng.
- **1-1 → llm** (ok)
  - 漢 日晡，忽見鄉中紅燄起，路上塵飛。
  - Vi Bỗng thấy trong làng bốc lửa, ngoài đường bụi bay...

### vùng 13 (tiết 1.2)
MAP: 2-1 p=1.00 · 1-2 p=0.76 · 2-1 p=0.79 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 暉即轉兵大破衙泊賊黨，拿得賊渠殺之，梟首於辣市。
  - Vi Huy lập tức cho quân quay lại cản phá giặc Nha Bạc, bắt được tướng giặc dem giết đi, bêu đầu ở chợ Lạt, rồi thu quân tiến đánh Đại Đồng.
- **0-1 → human** (ADDITION)
  - Vi Mới đi được một quãng, bỗng nghe tiền quân hô rằng: “Có giặc đang chặn lối”.
- **0-1 → human** (ADDITION)
  - Vi Tình huống thật bất ngờ.
- **0-1 → human** (ADDITION)
  - Vi Huy bèn khua chiêng cho quân dừng lại, sai người đi dò xét, biết đấy là bọn Thàng Bật người xã Đông Liệt và Nguyễn Bá Cao người xã Đại Đồng.
- **1-1 → human** (ok)
  - 漢 遂收軍進攻大同。
  - Vi Ngay ngày hôm đó, ông ra lệnh hạ trại để chống giữ.
- **1-0 → human** (OMISSION)
  - 漢 纔得一道段，忽聞前軍呼曰：「有賊阻攔，其勢難測。」
- **1-0 → human** (OMISSION)
  - 漢 即令鳴鉦止旅，遣人偵探。
- **1-0 → human** (OMISSION)
  - 漢 知賊帥乃東烈人，名繩弼，及大同人阮伯高輩也。
- **1-0 → human** (ok)
  - 漢 即日，令結寨柵以防禦之。

### vùng 14 (tiết 1.2)
MAP: 1-1 p=0.96 · 1-1 p=0.77 · 3-1 p=0.46 · 0-1 p=0.39 · 1-1 p=0.70 · 1-1 p=1.00

- **1-1 → human** (OMISSION)
  - 漢 衆皆曰：「諾。」
  - Vi Mọi người răm rắp nghe theo.
- **1-1 → human** (OMISSION)
  - 漢 遂移清漳，到中林社，掃衙莊地界。
  - Vi Bèn dời quân về đóng ở huyện Thanh Chương.
- **1-1 → human** (ok)
  - 漢 只見隴源膏潤，榔圃青芩；
  - Vi Vừa đến địa đầu trang Tảo Nha thuộc xã Trung Lâm đã thấy một miền thung lũng đất đai màu mỡ, vườn cau xanh tốt, dân cư đông đúc ở kín núi đồi, hoa màu đủ loại đầy nương rẫy, thật là một cảnh ruộng vườn đáng yêu.
- **1-0 → human** (ADDITION)
  - 漢 人家稠密滿山林，花穀碩稀光壟鄰，一景田園終可愛也。
- **1-1 → human** (ok)
  - 漢 從者曰：「伊何此地，自可畜養？」
  - Vi Những người đi theo đều nói dựa vào miền đất này có thể nuôi sống mình được.
- **1-1 → llm** (ok)
  - 漢 弘休子托輞衣而攬曰：「那地乃吾老母之貫塢也。」
  - Vi Ông Hoàng Hưu vén rèm xe nhìn ra nói: “Vùng thung lũng này là quê mẹ của ta”.
- **1-1 → human** (ADDITION)
  - 漢 因入鄉中，與父老接見，乃吐實以本貫，却被盗賊攔破事由，故舉邑跋涉程途，俱往親鄉倚據，乞父老廣念恤及崎嶇提携之旅。
  - Vi Nhân đó vào trong làng gặp gỡ các bậc phụ lão, kể hết sự tình cho bà con hay rằng vì giặc cướp phá, nên cả làng phải lặn lội đến đây tìm nơi nương tựa, xin các cụ rộng lòng thương đến số anh em quân lính đang gặp bước gian truân này”.

### vùng 15 (tiết 1.2)
MAP: 1-2 p=0.96 · 1-1 p=0.79 · 2-1 p=0.67 · 2-1 p=0.64 · 1-1 p=0.64 · 1-1 p=1.00

- **1-2 → llm** (ok)
  - 漢 汝老賊既廢巢穴，遠竄江邊，今復又來，將擾一方民乎？」
  - Vi Thằng giặc già kia!
  - Vi Ngươi đã phải bỏ sào huyệt chạy ra tận ven sông, có sao nay lại trở về quấy nhiễu dân chúng?”
- **1-1 → llm** (ok)
  - 漢 弘休子曰：「吾以仁義自處，不意强賊辯説欺人，以求困我耶？」
  - Vi Hoàng Hưu tử nói: “Ta lấy điều nhân nghĩa để xử sự, không dè lũ hung bạo chúng bay dùng lời lẽ đối trá để bắt bẻ ta!”
- **1-1 → human** (ok)
  - 漢 遂催兵大鬪。
  - Vi Nói xong liền thúc quân xông tới đánh được vài hiệp, đã bao vây bọn giặc, chém chết Hạc Lâm, đem đầu bêu ở xứ Thạch Trúc.
- **1-0 → human** (ok)
  - 漢 纔得數合，將賊黨圍在陣中，斬獲鶴林，以首梟於石竹處。
- **1-1 → human** (ok)
  - 漢 此時，弘休子與衆子驩、昕等，起兵於招募村，掃除凶醜，自是地方稍平，人民復業。
  - Vi Hồi bấy giờ Hoàng Hưu tử cùng các con tên là Hoan và Hân khởi binh ở thôn Chiêu Quả, tiểu trừ lũ hung bao, cả vùng do đó được yên tĩnh, nhân dân trở về nghề cũ cày cấy làm ăn, đây khỏi phải bàn thêm.
- **1-1 → human** (ok)
  - 漢 一向耕種常事不提。
  - Vi Lại nói đến Nguyễn Kim người xã Gia Miêu, huyện Tống Sơn dò tìm được người con của Quang Thiệu đế tên là Lê Ninh lập lên làm vua lưu vong trên đất Ai Lao, đổi niên hiệu là Nguyên Hòa, tức Trang Tông Dụ Hoàng đế.
- **1-1 → human** (ok)
  - 漢 却說宋山嘉苗人阮淦，訪得光紹帝之子黎寧，立於哀牢，改元元和，是爲莊宗裕皇帝。
  - Vi Các hào kiệt miền Tây nghe tin, phần nhiều đều theo về, được Thái sư Nguyễn Kim thu dụng cả.
- **1-0 → human** (ok)
  - 漢 西土豪傑聞之，率多歸附，太師阮淦悉皆收納。

### vùng 16 (tiết 1.2)
MAP: 2-2 p=1.00 · 0-1 p=0.89 · 3-1 p=0.88 · 1-1 p=1.00

- **1-1 → human** (ok)
  - 漢 丙申歲，阮暉父子俱詣岑州行在，來謁於太師，由是升聞於朝。
  - Vi Năm Bính Thân (1536), cha con Nguyễn Huy đến Sầm Châu là nơi vua ở để yết kiến Thái sư, nhờ Thái sư tâu lên triều đình, được vua vời vào yết kiến, phong cho Huy tước Bình Dương hầu, con của Huy là Hoan tước Dương Đường hầu.
- **1-2 → human** (ok)
  - 漢 帝召見之，賜暉爲平陽侯，及子驩爲揚堂侯，各掌兵權，以防差撥各事，記者不提。
  - Vi Cả hai cha con đều nắm binh quyền để phòng khi có việc sai phái.
  - Vi Ở đây ký giả xin miễn nhắc tới.
- **1-1 → human** (ok)
  - 漢 後暉卒。
  - Vi Sau đó Huy mất, không nhớ là vào năm nào, hưởng thọ 61 tuổi, chôn ở xã Nùng Bang (nay do tránh tên húy của vua Anh Tông là Duy Bang nên đổi là Nùng Sơn), gần xứ chùa thôn Nùng, đặt tên thụy là Huệ Nhật Phú Quân (ngày 26 tháng giêng, mùa xuân, niên hiệu Thuận Bình thứ nhất, 1549, nhân khi lên ngôi, Trung Tông Vũ Hoàng đế truy phong các vị cựu công thần, có gia phong cho Nguyễn Huy là Dương Vũ dực vận tán trị công thần, hành hạ Nghệ An đạo đô tổng binh sứ ty tổng binh sứ thiêm sự, quản Tri binh dân sự Bình Dương hầu, tặng Phúc Khánh quận công).
- **1-0 → human** (OMISSION)
  - 漢 卒年不記，享齡六十四歲，葬於濃邦社今避英宗諱維邦，乃改曰濃山社也濃村寺處，謚惠曰府君。
- **1-0 → human** (ADDITION)
  - 漢 順平元年春，正月二十六日中宗武皇帝以初即位，追會舊勳臣，加封阮暉揚武翊運贊治功臣行下乂安道都總兵使司都總兵使僉事，管知兵民事務平陽侯，贈福慶郡公。
- **1-1 → llm** (ok)
  - 漢 生五男一女。
  - Vi Ông sinh hạ được năm người con trai, một người con gái.

### vùng 18 (tiết 1.3)
MAP: 1-1 p=1.00 · 2-1 p=0.78 · 3-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 二人正與籌議進兵，會有莫主福源遣使賫詔書來。
  - Vi Hai người đang bàn bạc kế hoạch tiến quân thì có viên sứ do chúa Mạc Phúc Nguyên sai mang chiếu thư tới.
- **1-1 → human** (ok)
  - 漢 阮敬捧詔書讀之。
  - Vi Nguyễn Kính đỡ lấy chiếu thư đọc:
- **1-1 → human** (ok)
  - 漢 其詞曰：
  - Vi “Trẫm nối dòng chính thống của tiên đế, mới lên cầm quyền, nghĩ tới dân một phương đang gặp cảnh binh loạn, lòng rất lo lắng, đã đặc biệt sai người là Tây quận công đưa quân đến đó đánh dẹp cốt làm cho trong cõi được yên.
- **1-0 → human** (OMISSION)
  - 漢 朕以先帝嫡嗣，新御洪圖。
- **1-0 → human** (OMISSION)
  - 漢 念方寨弄兵，深存燕慮。
- **1-0 → human** (OMISSION)
  - 漢 故特命汝西郡公提兵進討，務使蕩平阿

### vùng 19 (tiết 1.3)
MAP: 1-1 p=1.00 · 1-2 p=0.69 · 2-2 p=0.38 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 却說莊宗在翠嚲日久，聞莫兵已退，復下清華道，立行殿於隆崇册居之，令諸將安集兵衆。
  - Vi Lại nói chuyện Trang Tông ở Thúy Đơn lâu ngày, nghe quân Mạc đã lui, bèn trở về đạo Thanh Hoa, lập hành điện tại sách Long Sùng để ở, ra lệnh cho các tướng tập hợp lực lượng và giữ yên đội ngũ.
- **1-2 → human** (OMISSION)
  - 漢 十二月，消息入昇龍城，莫主以正中子儀已走出安邦，復命阮敬領三道鎮兵入寇清華。
  - Vi Tháng 12, tin tức truyền vào thành Thăng Long.
  - Vi Chúa Mạc thấy Chính trung Tử Nghi đã ra Yên Bang, bèn sai Nguyễn Kính kéo quân đi suốt trong ba ngày tới Mạn Hà, thanh thế vang dội.
- **1-2 → human** (ADDITION)
  - 漢 敬引兵三日至漢河所，聲勢迫近。
  - Vi Nhà vua rút quân qua sông, nhằm hướng chân núi Lôi Dương mà đi.
  - Vi Đến xứ Cao Nguyên dừng lại, ra lệnh trong ngoài canh giữ nghiêm mật.
- **1-1 → human** (ok)
  - 漢 帝退軍渡河，往雷陽山脚，屯於高源處，令內外嚴蹕。
  - Vi Ngày hôm sau, Nguyễn Kính đốc thúc quân đội làm cầu đường, chia quân đi đánh.
- **1-0 → human** (MISSING)
  - 漢 明日，阮敬督軍各除橋路，分道襲擊。

