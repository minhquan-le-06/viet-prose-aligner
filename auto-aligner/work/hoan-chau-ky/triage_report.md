# triage report

τ_auto = 0.9 (chưa hiệu chỉnh trên gold). LLM: `vllm:Qwen/Qwen3-14B-AWQ`.
Vùng bất định: 110, trả lời LLM đọc được: 59, LLM đổi cách nhóm: 31.

## Trạng thái

| status | bead | đv Hán | đv Việt |
|---|---|---|---|
| auto | 1342 (64.5%) | 1472 | 1472 |
| llm | 111 (5.3%) | 112 | 135 |
| human | 629 (30.2%) | 709 | 795 |

## Judge trên bead posterior ≥ 0.9

329/1752 (18.8%) bị judge chấm khác `ok`: OMISSION 279, ADDITION 41, MISSING 9

Nhãn judge trên toàn bộ bead: ok 1582, OMISSION 359, ADDITION 101, MISSING 40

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
- **1.1 2-1** p=0.991 ADDITION: Bản Việt thêm thông tin về 'Luật' và 'Rú Nguộc' không có trong văn Hán.
  - 漢 其性和善，人多愛之。因結屋於山下。
  - Vi Vốn tính hiền lành, được xóm giềng nhiều người yêu mến, Luật nhân đó dựng túp nhà dưới chân Rú Nguộc để ở.
- **1.1 1-1** p=0.996 ADDITION: Bản Việt thêm ý 'chẳng phải là... đó sao?' không có trong văn Hán.
  - 漢 遂引入那處，指之曰：「此爾先人亡身處也。」
  - Vi Đoạn dẫn Cảnh vào eo Chó Đẻ chỉ tay nói: “Đây chẳng phải là nơi tiên nhân của anh hóa thân đó sao?”
- **1.1 3-1** p=0.978 OMISSION: Thiếu thông tin về tên nhân vật và tính cách trong bản dịch Việt.
  - 漢 却說男子諱灝體貌温和，其性樂善。學得醫方，每好濟生度物，施藥療病，一方長幼，咸受其賜。常入南峯採藥，途經大同社，入宿友家。
  - Vi Giàu lòng nhân đức, ông lên núi hái thuốc và thường vào Nam Phong lấy các loại thuốc như hậu phác, ngũ gia bì, ty giải, thổ phục linh v.v... Một hôm, đến xứ Long Tinh lấy mẫu đơn, hoắc hương, trần bì, hương phụ, khi quay về đến xã Đại Đồng, ông rẽ vào nghỉ tại nhà một người bạn.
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

### vùng 20 (tiết 1.3)
MAP: 1-1 p=0.97 · 2-2 p=0.65 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 帝復列象排兵，發令炮聲，大推衝擊。
  - Vi Vua lại dàn voi bày trận, nổ pháo hiệu thúc quân xông lên.
- **1-1 → human** (ok)
  - 漢 賊始擺開軍勢，與之交攻。
  - Vi Giặc chuẩn bị nghênh chiến thì bỗng nghe phía sau có tiếng sưng lớn vọng tới.
- **1-1 → human** (ok)
  - 漢 忽聞陣後有大噉一聲遠響，不覺太師督諸軍將兵已渡河矣。
  - Vi Không dè Thái sư đã đốc thúc quân sĩ vượt sông sang.
- **1-1 → llm** (ok)
  - 漢 二道夾攻，阮敬腹背受敵，乃引兵退去。
  - Vi Hai đạo cùng giáp công, Nguyễn Kính trước mặt sau lưng đều bị đánh bèn dẫn quân tháo chạy.

### vùng 24 (tiết 1.4)
MAP: 1-1 p=1.00 · 1-1 p=0.86 · 1-2 p=0.84 · 2-1 p=0.99

- **1-1 → llm** (ok)
  - 漢 議決，遂下令班師。
  - Vi Bàn xong, bèn hạ lệnh kéo quân về.
- **1-1 → llm** (ok)
  - 漢 十四日，大軍過月老江，渡入昇龍城，大開宴筵慰勞將士，一時歡飲。
  - Vi Ngày 14, đại quân qua sông Nguyệt Lão, về đến Thăng Long, mở tiệc lớn úy lao tướng sĩ, ăn uống linh đình.
- **1-2 → human** (ok)
  - 漢 正是：沿河洗甲舒兵力，滿几提盃唱捷歌。
  - Vi Thật là:
  - Vi Ven sông gươm rửa ngừng chinh chiến, Đẩy tiệc chén mừng cất tiếng ca.
- **1-1 → human** (ok)
  - 漢 此日論功行賞，太師以晉郡公多有戰功，加升都督級。
  - Vi Ngày hôm ấy bình công ban thưởng, Thái sư thấy Tấn quận công có nhiều chiến tích, gia thăng cho chức Đô đốc, số còn lại đều được phong thưởng theo thứ bậc khác nhau.
- **1-0 → human** (MISSING)
  - 漢 餘皆受職有差。

### vùng 26 (tiết 1.4)
MAP: 1-1 p=0.95 · 2-2 p=0.82 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 莫兵不敢進，退守筆剛江。
  - Vi Quân Mạc không dám tiến, lui về giữ sông Bút Cương.
- **1-0 → human** (MISSING)
  - 漢 退守筆剛江。
- **1-2 → human** (ok)
  - 漢 英宗命造浮橋於安烈江，與左相統大兵渡江，進至金紫，徑逾淳祐，以武師鑠爲先鋒，挑戰於雷津。
  - Vi Anh Tông sai làm cầu phao ở sông An Liệt, cùng Tả tướng thống lĩnh đại quân qua sông, tiến đến xã Kim Tử, tắt qua Thuần Hựu.
  - Vi Lấy Võ sư Thước làm Tiên phong, khiêu chiến ở Lôi Tân.
- **1-1 → llm** (ok)
  - 漢 其左右兩路諸將進攻之，多致克捷。
  - Vi Các tướng ở hai bên tả hữu cùng tiến công giặc, phần nhiều đều thu được thắng lợi.

### vùng 32 (tiết 2.1)
MAP: 1-1 p=0.98 · 2-1 p=0.80 · 1-1 p=0.82 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 事機既迫，即披甲登象。
  - Vi Nhưng cơ sự đã bức bách, không còn cách lựa chọn nào khác là mặc vội áo giáp trèo lên mình voi.
- **1-1 → human** (ok)
  - 漢 望見莫兵猥目，乃督水步鏖戰一場。
  - Vi Trông thấy quân Mạc đông nghịt, Lai quận công bèn đốc thúc quân thủy bộ đánh thục mạng, tả xung hữu đột.
- **1-1 → human** (ok)
  - 漢 左衝右突，勢不能出。
  - Vi Nhưng xem chừng không thoát nổi, Lai quận công cho các tướng dồn quân về một phía, quyết tử chiến.
- **1-1 → human** (ok)
  - 漢 復喚衆將聚兵一面，期以死戰殺發。
  - Vi Thế là ai nấy đều chen nhau xông lên, làm cho quân địch phải chùn lại.
- **1-0 → human** (OMISSION)
  - 漢 衆皆激烈輻輳驅進，敵兵將退。

### vùng 37 (tiết 2.2)
MAP: 1-2 p=1.00 · 2-2 p=0.48 · 1-1 p=0.54 · 1-2 p=1.00

- **1-2 → human** (OMISSION)
  - 漢 語畢，忽聞小卒飛報晉郡兵已到同倫地界，倦即收兵轉作陣勢，乘其高險以待防之。
  - Vi Nói vừa dứt lời, bỗng có tiểu tốt cấp báo quân của Tấn quận công đã đến địa giới Đồng Luân.
  - Vi Quyện vội vàng thu quân bày lại trận thế, chiếm các cao điểm quan trọng để đối phó với quân ta.
- **1-1 → human** (ok)
  - 漢 屯駐嚴整，因題詩句以挑。
  - Vi Sau khi đồn trại đã bố trí xong xuôi, Quyện nhân đề mấy câu thơ gửi sang cho Tấn quận công để khiêu khích.
- **1-0 → human** (MISSING)
  - 漢 遺晉公之意曰：
- **0-1 → human** (ADDITION)
  - Vi Lời thơ rằng:
- **1-1 → llm** (ok)
  - 漢 驩州着脚路崔嵬，萬里行征酒涸疊；
  - Vi Hoan Châu đường sá khá lôi thôi, Muôn dặm hành quân rượu cạn rồi.
- **1-2 → llm** (ok)
  - 漢 將識以何封致晉，南無兩字晉如萊。
  - Vi Nào biết lấy chi phong Tấn nhi?
  - Vi “Nam vô” hai chữ Tấn như Lai!

### vùng 41 (tiết 2.3)
MAP: 1-1 p=1.00 · 2-1 p=0.80 · 1-2 p=0.81 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 阮倦由是以手筆一通，書遺晉公曰：
  - Vi Nguyễn Quyện do vậy tự tay viết một bức thư gửi tới Tấn quận công, nội dung như sau:
- **1-1 → human** (ok)
  - 漢 南道將掌扶南衛石郡公阮手筆，至書驩州晉公。
  - Vi “Tướng Nam đạo chưởng Phù nam vệ, Thạch quận công Nguyễn xin tự tay viết thư gửi tới Tấn quận công ở Hoan Châu rằng:
- **1-0 → human** (MISSING)
  - 漢 曰：
- **1-1 → human** (ok)
  - 漢 大哉家兄，忠義一心，固無慚負。
  - Vi Cao cả thay, đại huynh!
- **1-2 → human** (ADDITION)
  - 漢 但背暗投明之理，尚未留心。
  - Vi Một lòng trung nghĩa, vốn không chút thẹn!
  - Vi Nhưng cái lẽ bỏ chỗ tối, theo chỗ sáng chưa được đại huynh để ý tới.

### vùng 47 (tiết 2.3)
MAP: 1-1 p=1.00 · 2-1 p=0.71 · 1-3 p=0.35 · 1-1 p=1.00 · 1-3 p=0.78 · 0-1 p=0.87 · 1-1 p=0.96

- **1-1 → llm** (ok)
  - 漢 是月十六日，晉郡公鄭模被陷而亡，享齡五十七歲。
  - Vi Ngày 16 tháng đó, Tấn quận công Trịnh Mô bị hãm hại, hưởng thọ 57 tuổi.
- **2-1 → llm** (ok)
  - 漢 石郡公深感念同時英雄名將，有追奬之曰：「忠義剛烈，世所罕有。
  - 漢 後必爲大神。」
  - Vi Thạch quận công bùi ngùi về số phận một anh hùng danh tướng cùng thời, có làm câu khen tặng rằng: “Trung nghĩa, cương liệt, đời hiếm hoi, sau đây át sẽ thành thần lớn”.
- **1-3 → human** (OMISSION)
  - 漢 因具棺材衾歛，阮倦并將佐軍士，親送晉公靈柩至東津處。
  - Vi Bèn sai sắm quan tài khâm liệm và xin chúa Mạc cho đưa thi hài về táng ở Hoan Châu.
  - Vi Chúa Mạc đồng ý.
  - Vi Thạch quận công thân hành đưa linh cữu Tấn quận công đến bến Đông, đặt ngay ngắn trên một chiếc thuyền chiến, rồi gọi bọn lái buôn Hoan Châu tới lĩnh nhận để chuyển về quê quán.
- **1-1 → human** (OMISSION)
  - 漢 時商人名浪川，名翁黑，名婆企助等奉載靈柩越海而歸。
  - Vi Bấy giờ trong đám khách buôn có tên Lãng Xuyên, ông Trùm Hắc và bà Trùm Trợ phụng đưa linh cữu Tấn quận công vượt biển mà về.
- **1-3 → human** (OMISSION)
  - 漢 會得浪平風順，不過數日，船到丹涯海門，安駐殯所既定，乃使人詣安場訃告。
  - Vi May gặp lúc trời yên gió thuận chỉ qua vài ngày, thuyền đã đến cửa biển Đan Nhai.
  - Vi Đám khách buôn đỗ thuyền lại, cho người về cấp báo với bà con thân quyến cùng bè bạn của Tấn quận công.
  - Vi Khi linh cữu rước về tới quê nhà, bèn dựng trại để cử hành tang lễ.
- **0-1 → human** (ADDITION)
  - Vi Chuẩn bị xong đâu đấy, cho người đến Yên Trường cáo phó.
- **0-1 → human** (MISSING)
  - Vi Phủ tiết chế Trưởng quốc công nghe tin, tiếc thương vô hạn.
- **1-0 → human** (OMISSION)
  - 漢 太王聞之，痛哭，愛惜殊甚。

### vùng 48 (tiết 2.3)
MAP: 1-2 p=0.97 · 1-1 p=0.86 · 2-2 p=0.59 · 1-1 p=1.00

- **1-2 → llm** (ok)
  - 漢 因謂朝臣曰：「晉國公爲人嚴明勇義，屢有勳勞，奉守驩州之地，克振驩州之勢，驅逐阮倦自三岐江至丹涯海口，一毫不犯，允是有功於朝廷，不幸死於國事，甚可哀也。
  - Vi Ông bèn bảo triều thần rằng: “Tấn quận công là người nghiêm minh dũng nghĩa, có nhiều công lao, vâng mệnh giữ đất Hoan Châu để tăng cường thế lực cho Ái Châu, từng đuổi Nguyễn Quyện chạy dài từ sông Tam Kỳ đến cửa biển Đan Nhai.
  - Vi Tài sản nhân dân tơ hào không xâm phạm, Tấn quận công thật là người từ lâu có công lớn với triều đình, không may mất vì việc nước, thực đáng thương tiếc.
- **1-1 → llm** (ok)
  - 漢 今委朝廷僉議，加贈爵秩，以彰大節。
  - Vi Nay ủy cho triều đình bàn bạc, gia phong tước trật để nêu cao khí tiết”.
- **1-1 → human** (ok)
  - 漢 以表精忠。
  - Vi Thật là:
- **1-1 → human** (ok)
  - 漢 正是：鞠躬盡力終時己，追奬封君累世加。
  - Vi Cúc cung tận tụy cho đến phút chót, Truy tặng Tấn quận phẩm trật đời đời.
- **1-1 → llm** (ok)
  - 漢 不知贈品如何，且看下文便見。
  - Vi Chưa biết truy tặng phẩm trật như thế nào, xem tiết sau sẽ rõ.

### vùng 49 (tiết 2.4)
MAP: 1-1 p=0.96 · 2-2 p=0.75 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 次日，朝堂議加封故協謀功臣特進金紫榮祿大夫兵部尚書太傅晉郡公鄭模，爲協謀楊武威勇翊運贊治功臣，特進金紫榮祿大夫兵部尚書晉國公，賜謚雄毅。
  - Vi Ngày hôm sau triều đình họp bàn, gia phong cho cô Hiệp mưu công thần Đặc tiến kim tử vinh lộc đại phu Bình bộ Thượng thư thái phó Tấn quận công Trịnh Mô làm Hiệp mưu dương vò uy dũng Dực vận tán trị công thần Đặc tiến kim tử vinh lộc đại phu Bình bộ thượng thư Tấn quốc công, ban tên thụy là Hùng Nghị, sai quân mang sắc văn đến làm lễ phong tặng.
- **1-1 → human** (ok)
  - 漢 仍差官具賚敕文祭儀，致行封贈禮。
  - Vi Khi tiến hành lễ phong tặng, Hoàng thượng tuy còn ít tuổi, vẫn lắng nghe ý kiến bề tôi, ra lệnh nghỉ chầu ba ngày.
- **1-1 → human** (ok)
  - 漢 時皇上雖在幼冲，廣聽下言，命輟朝三日，遣使賚敕，贈爲行下義安道官，并具以金子十二笏，銀子一百笏重加祭物，同在晉國貫第，以吊慰之。
  - Vi Lại sai sứ mang phong tặng Tấn quốc công làm Hành hạ Nghệ An đạo quan, cùng mười hai nén vàng, một tràm nén bạc và các đồ tế lễ đến tận nhà Tấn quốc công phúng viếng.
- **1-1 → llm** (ok)
  - 漢 至弘定二年哲王想念前朝勳舊，加封爵品。
  - Vi (Đến năm Hoàng Định thứ hai (1602), Triết vương tưởng nhớ đến các bậc công huân triều trước, đã phong thêm tước phẩm cho Tấn quốc công.

### vùng 53 (tiết 2.4)
MAP: 1-1 p=1.00 · 2-2 p=0.62 · 1-1 p=0.98 · 1-2 p=0.41 · 1-1 p=0.68 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 兵出西都，循廣平，過天關，途經美良，俱是鳥跡羊腸之地。
  - Vi Quân xuất phát từ Tây Đô, men theo huyện Quảng Bình qua đường Thiên Quan đến Mỹ Lương, đây đều là những nơi khi ho cò gáy.
- **1-1 → human** (ok)
  - 漢 乃鑿山開路，穿樹鑽林，涉溪踰險，日夜兼行。
  - Vi Quan quân phải phá núi mở đường, băng ngàn vượt suối, đi suốt đêm ngày.
- **1-1 → human** (ok)
  - 漢 旬逾，糧絕。
  - Vi Hành quân được khoảng mười hôm thì lương cạn.
- **1-1 → llm** (ok)
  - 漢 時值隆冬，三軍忍饑冒寒而進。
  - Vi Bấy giờ gặp tiết trời lạnh, ba quân đi trong đói rét.
- **1-1 → human** (ok)
  - 漢 及至馬鞍山脚，遇糧，始駐兵馬三日夜。
  - Vi Khi đến chân núi Mã Yên, được tiếp tế lương thực, bèn trú quân lại ba ngày.
- **0-1 → human** (ADDITION)
  - Vi Sau đó tiếp tục hành quân.
- **1-1 → llm** (ok)
  - 漢 後，復進至吴山寺一云吾山寺休兵息旅，慰勞官軍，困頓陰探，以觀動静。
  - Vi Đến chùa Ngô Sơn (có bản không chép “Ngô” là họ Ngô, mà chép “ngô” là ta) quan quân bèn dừng lại nghỉ ngơi, úy lạo binh sĩ, đồng thời cho người bí mật đi dò la tung tích của địch.
- **1-1 → llm** (ok)
  - 漢 遂差鎮義營先進粉上，列兵安頓。
  - Vi Sai doanh Trấn Nghĩa đến Phấn Thượng trước để bày binh bố trận, đâu đấy sắn sàng.

