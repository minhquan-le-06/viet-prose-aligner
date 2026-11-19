# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 1397 | 8547 |
| 2 | 1258 | 7647 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` +1.44, `len_abs` -4.61, `emb` +0.71, `emb_m` +1.03, `mt` +0.91, `mt_m` +0.64, `chrf` -1.18, `chrf_m` +1.51, `hv` -1.54, `hv_m` +1.89, `hv_mass` +1.48, `ent_hit` +0.07, `ent_miss` -0.47, `num_hit` -0.03, `num_miss` -0.21, `t11` +0.81, `t12` -0.48, `t21` -0.37, `t13` -0.15, `t31` +0.06, `t22` -0.37, bias -6.30

## Kiểu bead (đường MAP)

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-1 | 1489 | 72.5% | 0.982 |
| 1-2 | 211 | 10.3% | 0.924 |
| 2-1 | 155 | 7.5% | 0.923 |
| 1-3 | 53 | 2.6% | 0.909 |
| 2-2 | 46 | 2.2% | 0.826 |
| 0-1 | 44 | 2.1% | 0.848 |
| 3-1 | 41 | 2.0% | 0.874 |
| 1-0 | 15 | 0.7% | 0.689 |

## Posterior của bead trên đường MAP

2054 bead; ≥ 0.9: **87.4%**, ≥ 0.95: **84.5%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 0 |  |
| [0.10, 0.20) | 0 |  |
| [0.20, 0.30) | 1 |  |
| [0.30, 0.40) | 7 |  |
| [0.40, 0.50) | 17 |  |
| [0.50, 0.60) | 36 | █ |
| [0.60, 0.70) | 43 | █ |
| [0.70, 0.80) | 58 | ██ |
| [0.80, 0.90) | 96 | ███ |
| [0.90, 0.95) | 60 | ██ |
| [0.95, 0.99) | 194 | ██████ |
| [0.99, 1.00] | 1542 | █████████████████████████████████████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 1965/2293 (85.7%), Việt 2054/2402 (85.5%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 1.1 | 146 | 71.2% | 17 |
| 1.2 | 107 | 85.0% | 4 |
| 1.3 | 121 | 94.2% | 0 |
| 1.4 | 144 | 94.4% | 2 |
| 2.1 | 150 | 86.7% | 1 |
| 2.2 | 138 | 94.2% | 1 |
| 2.3 | 129 | 82.9% | 2 |
| 2.4 | 123 | 87.8% | 8 |
| 3.1 | 119 | 91.6% | 0 |
| 3.2 | 135 | 83.7% | 4 |
| 3.3 | 139 | 89.9% | 1 |
| 3.4 | 166 | 95.2% | 2 |
| 4.1 | 101 | 92.1% | 2 |
| 4.2 | 103 | 66.0% | 9 |
| 4.3 | 128 | 89.8% | 1 |
| 4.4 | 105 | 90.5% | 5 |

## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)

| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |
|---|---|---|---|
| len | 27.0% | 0.678 | 0.768 |
| len + emb | 86.6% | 0.971 | 0.988 |
| len + emb + mt | 88.3% | 0.978 | 0.991 |
| len + hv | 75.9% | 0.932 | 0.964 |
| len + emb + mt + hv | 87.4% | 1.000 | 1.000 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 258)

**1.1 1-1** p=0.598 (emb 0.65, mt 0.76, chrf 0.36, hv 0.24, len_abs 1.04)
- 漢 `zh1.1-0080` 老翁曰：「原往沙南，經過安全，欲往大同憲朗訪尋舊義，不想到此，故行間有忽於齊備。」
  - MT: Ông lão nói: “Tôi vốn muốn đi về phía nam sa mạc, sau khi qua được khu vực an toàn thì muốn đến Đại Đồng Hiến Lãng để tìm gặp những người bạn cũ. Không ngờ lại đến nơi này, nên trong chuyến đi mới có chút sơ suất.”
- Vi `vi1.1-0089` Cụ già nói: “Hai cha con tôi từ Sa Nam định qua An Toàn đi Hiến Lãng thuộc tổng Đại Đồng tìm thăm người bạn cũ, không dè lỡ đường, chưa chuẩn bị gì cả”.

**1.1 1-1** p=0.886 (emb 0.58, mt 0.62, chrf 0.30, hv 0.00, len_abs 2.66)
- 漢 `zh1.1-0095` 小人遇時飢饉，至親早亡，存權殯於濃寺處。
  - MT: Kẻ hèn này gặp năm đói kém, người thân thì mất sớm, thi thể được an táng tại chùa Nùng.
- Vi `vi1.1-0107` Gặp hồi đói kém, bố mẹ đều mất sớm.

**1.1 1-1** p=0.894 (emb 0.63, mt 0.72, chrf 0.25, hv 0.06, len_abs 1.72)
- 漢 `zh1.1-0120` 老翁喚從者曰：「整設酒饌。」
  - MT: Ông lão gọi người theo hầu rằng: “Hãy chuẩn bị rượu thức ăn đi.”
- Vi `vi1.1-0131` Sau khi xếp gọn các thứ vào một góc nhà, ông cụ bảo người đi theo chuẩn bị thức nhấm.

**1.2 1-1** p=0.643 (emb 0.61, mt 0.87, chrf 0.44, hv 0.57, len_abs 1.50)
- 漢 `zh1.2-0102` 却說宋山嘉苗人阮淦，訪得光紹帝之子黎寧，立於哀牢，改元元和，是爲莊宗裕皇帝。
  - MT: Kể lại rằng Nguyễn Cám, người tộc Miao ở Sơn Gia, đã tìm được Lê Ninh – con trai của hoàng đế Quang Thiệu – và lập ông lên ngôi tại Ai Lao. Ông đổi niên hiệu thành Nguyên Hòa; đó chính là hoàng đế Trang Tông Dụ.
- Vi `vi1.2-0095` Lại nói đến Nguyễn Kim người xã Gia Miêu, huyện Tống Sơn dò tìm được người con của Quang Thiệu đế tên là Lê Ninh lập lên làm vua lưu vong trên đất Ai Lao, đổi niên hiệu là Nguyên Hòa, tức Trang Tông Dụ Hoàng đế.

**1.3 1-2** p=0.717 (emb 0.64, mt 0.88, chrf 0.49, hv 0.54, len_abs 0.88)
- 漢 `zh1.3-0140` 太師哀感酬甚，乃尊立皇太子暄即皇帝位，以明年改元順平，是爲中宗武皇帝。
  - MT: Thái sư vô cùng đau xót, bèn tôn lập Hoàng thái tử Huân lên ngôi hoàng đế, đồng thời quyết định đổi niên hiệu sang Thuận Bình vào năm sau; vị hoàng đế này chính là Trung Tông Vũ Hoàng đế.
- Vi `vi1.3-0132` Thần dân ai nấy đều tiếc thương, nhất là Thái sư đau xót vô cùng.
- Vi `vi1.3-0133` Bèn tôn lập Hoàng Thái tử Huyên lên ngôi vua, lấy năm sau cải nguyên làm Thuận Bình năm thứ nhất (1549), đó là Trung Tông Vũ Hoàng đế.

**1.4 3-1** p=0.294 (emb 0.32, mt 0.35, chrf 0.06, hv 0.00, len_abs 4.31)
- 漢 `zh1.4-0012` 急要當
  - MT: Cần phải nhanh chóng thực hiện ngay.
- 漢 `zh1.4-0013` 今張皇致討，撞海陽極腥之魚迹，直入神京；
  - MT: Hiện nay vội vàng tiến quân, đụng phải dấu vết của những con cá tanh tưởi ở Hải Dương, rồi thẳng tiến vào kinh đô.
- 漢 `zh1.4-0014` 光如益相親之虎祥，庶孚人望。
  - MT: Ánh sáng tựa hình ảnh con hổ mang lại may mắn, khiến mọi người đều tin tưởng.
- Vi `vi1.4-0008` Sao có thể nấn ná để riêng mình được yên?

**1.4 1-2** p=0.866 (emb 0.56, mt 0.68, chrf 0.18, hv 0.17, len_abs 1.65)
- 漢 `zh1.4-0158` 以賓襯主，遥遥相對，不知英宗遷播何如，須看下回分解。
  - MT: Dùng khách để làm nổi bật chủ, đối diện nhau từ xa; chưa biết số phận của Hoàng đế Anh Tông ra sao, phải chờ phần tiếp theo mới rõ.
- Vi `vi1.4-0166` Lấy việc người mà ngắm việc ta, các sự kiện tuy thời điểm xa cách, nhưng nội dung lại tương tự nhau!
- Vi `vi1.4-0167` Không biết Anh Tông xiêu giạt ra sao, chờ xem hồi sau sẽ rõ.

**2.1 0-1** p=0.659
- Vi `vi2.1-0041` Nhân đó, Quyện nói về cách thức tiến công nhổ đồn trại đối phương.

**2.1 1-1** p=0.841 (emb 0.72, mt 0.71, chrf 0.20, hv 0.46, len_abs 0.76)
- 漢 `zh2.1-0162` 晉郡公始督諸兵馬一時繼進。
  - MT: Công tước Jin bắt đầu chỉ huy các binh sĩ tiến lên ngay lập tức.
- Vi `vi2.1-0175` Tấn quận công đốc thúc binh mã cùng tiến theo sau.

**2.3 2-1** p=0.824 (emb 0.70, mt 0.73, chrf 0.32, hv 0.26, len_abs 1.00)
- 漢 `zh2.3-0012` 但爲讒言所間，不免掛冠脱履，遨遊開寨間，效他伏波將軍故事。
  - MT: Nhưng vì bị lời vu khống, đành phải từ bỏ chức vụ, rong ruổi khắp nơi, noi gương câu chuyện của tướng Phục Ba.
- 漢 `zh2.3-0013` 因與黎氏子孫馳驅，惟以恢復前朝爲念。
  - MT: Vì phải cùng hậu duệ họ Lê nỗ lực không ngừng, nên mục tiêu duy nhất của người ấy chính là khôi phục lại triều đại trước.
- Vi `vi2.3-0012` Chỉ vì lời dèm pha ly gián mà không tránh khỏi treo mũ tháo giày để ngoao du nơi quan đi, bắt chước chuyện tướng Phục Ba ngày xưa, cùng con cháu họ Lê rong ruổi, chỉ mong khôi phục tiên triều.

**2.3 2-2** p=0.593 (emb 0.73, mt 0.69, chrf 0.28, hv 0.22, len_abs 1.21)
- 漢 `zh2.3-0143` 以表精忠。
  - MT: Để thể hiện lòng trung thành tận tụy.
- 漢 `zh2.3-0144` 正是：鞠躬盡力終時己，追奬封君累世加。
  - MT: Đúng là: Cống hiến hết mình suốt cuộc đời, được truy tặng tước vị qua nhiều thế hệ.
- Vi `vi2.3-0159` Thật là:
- Vi `vi2.3-0160` Cúc cung tận tụy cho đến phút chót, Truy tặng Tấn quận phẩm trật đời đời.

**2.4 1-2** p=0.875 (emb 0.70, mt 0.68, chrf 0.16, hv 0.15, len_abs 1.23)
- 漢 `zh2.4-0058` 莫兵不意追之，伏兵四起，斬賊不可勝數。
  - MT: Đừng để quân địch kịp phản ứng, quân ẩn náu bốn phía bất ngờ xuất hiện, chém giết bọn cướp không sao đếm xuể.
- Vi `vi2.4-0072` Quân Mạc không biết đây là mưu kế, cắm cổ đuổi theo.
- Vi `vi2.4-0073` Bỗng bốn bề phục binh nổi dậy, giết không biết bao nhiêu là địch.

**2.4 1-1** p=0.845 (emb 0.68, mt 0.77, chrf 0.27, hv 0.41, len_abs 1.06)
- 漢 `zh2.4-0075` 莫主下詔，催調四鎮四衛王府兵馬，約十餘萬，期以本月十六日，並到協上協下會點，以備攻計。
  - MT: Chúa Mạc ban sắc lệnh, ra lệnh triệu tập quân đội từ bốn thị trấn và bốn vương phủ, tổng cộng hơn một trăm nghìn người, yêu cầu họ phải có mặt tại điểm tập kết vào ngày 16 của tháng này, nhằm chuẩn bị cho các kế hoạch tấn công.
- Vi `vi2.4-0091` Chúa Mạc xuống chiếu điều binh mã bốn trấn, bốn vệ, năm phủ ước hơn mười vạn, hẹn đến ngày 16 tháng ấy cùng đến Hiếp Thượng, Hiếp Hạ, hội quân kiểm điểm để chuẩn bị tiến đánh.

**2.4 1-1** p=0.854 (emb 0.70, mt 0.64, chrf 0.11, hv 0.27, len_abs 1.55)
- 漢 `zh2.4-0103` 是夕也，天色幽昧，民舍蕭條：
  - MT: Đêm ấy, trời tối om, những ngôi nhà của dân chúng thì vắng lặng không một bóng người:
- Vi `vi2.4-0125` Màn trời âm u, thôn xóm tiêu điều.

**2.4 1-3** p=0.724 (emb 0.65, mt 0.73, chrf 0.25, hv 0.14, len_abs 0.19)
- 漢 `zh2.4-0118` 期以守歲夕，便得寧寢，豈意事機到此，驚惶潰膽，遂與主后及宫妾，包括金帛財物，同出軍門，待旦以遁。
  - MT: Hy vọng rằng qua đêm giao thừa, mình sẽ có thể ngủ yên, ai ngờ mọi chuyện lại diễn ra như vậy, khiến tôi hoảng sợ đến mức mất hết can đảm. Thế là tôi cùng hoàng hậu và các cung nữ, kèm theo vàng bạc và tài sản, cùng nhau rời khỏi cổng quân doanh để trốn thoát vào lúc bình minh.
- Vi `vi2.4-0146` Kinh sư giới nghiêm, mong được yên ổn trong đêm ba mươi tết.
- Vi `vi2.4-0147` Không dè cơ sự lại xảy ra như vậy.
- Vi `vi2.4-0148` Hồng Ninh sợ vỡ mật, bèn cùng chúa hậu và các cung nữ gói ghém vàng bạc của cải, tụ tập ở cửa quân, chờ trời sáng để chạy trốn.

**3.2 1-2** p=0.834 (emb 0.62, mt 0.73, chrf 0.29, hv 0.34, len_abs 0.07)
- 漢 `zh3.2-0056` 二將領命，引兵直望海陽進發。
  - MT: Hai vị tướng nhận lệnh, dẫn quân tiến thẳng về phía Hải Dương.
- Vi `vi3.2-0054` Hai tướng nhận mệnh, dẫn.
- Vi `vi3.2-0055` Vĩnh Lại: Tên huyện, nay thuộc Hải Hưng.

**3.2 1-0** p=0.603
- 漢 `zh3.2-0084` 大赦。
  - MT: Ân xá toàn quốc.

**3.3 1-1** p=0.594 (emb 0.70, mt 0.83, chrf 0.38, hv 0.16, len_abs 0.10)
- 漢 `zh3.3-0126` 端公曰：「古人曰，兎死狗烹，鳥盡弓藏，合可爲鑑。
  - MT: Đoan Công nói: “Người xưa có câu, thỏ chết thì chó bị giết, chim hết thì cung bị cất đi, đó đều là những bài học đáng lấy làm gương.”
- Vi `vi3.3-0127` Đoan quốc công đáp: “Người xưa nói thỏ hết thì chó săn cũng thịt, mà chim hết thì cung cũng xếp xó.

**4.1 1-1** p=0.855 (emb 0.56, mt 0.70, chrf 0.30, hv 0.44, len_abs 0.70)
- 漢 `zh4.1-0050` 始差官入清華行在，奏乞御駕進至京師。
  - MT: Ban đầu, nhà vua cử quan lại đến Thanh Hoa để tâu xin ngài hạ lệnh tiến vào kinh đô.
- Vi `vi4.1-0055` Bấy giờ sai quân vào hành tại Thanh Hoa tâu xin rước xa giá về kinh.

**4.1 1-2** p=0.685 (emb 0.66, mt 0.84, chrf 0.41, hv 0.35, len_abs 0.87)
- 漢 `zh4.1-0070` 平安王聞之，撫手大獎，判曰：「天下其鬥勇略者，多其人，而廣富侯乃晉國之孫，舒郡之子，名家閥閲，勇略過人，登山涉海，赴險當危如入無人之境，孰敢當之。」
  - MT: Vương Bình An nghe xong, vỗ tay khen ngợi và phán rằng: “Trên thế gian này, những kẻ có dũng khí và mưu lược thì rất nhiều, nhưng Quảng Phú Hầu lại là cháu của nước Tấn, con trai của quận Thư, xuất thân từ gia tộc danh giá; dũng khí và mưu lược của ông vượt trội hơn người. Dù phải leo núi, vượt biển, đối mặt với hiểm nguy như bước vào vùng không người, thì ai dám sánh kịp ông chứ?”
- Vi `vi4.1-0075` Bình An vương được tin, vỗ tay tán thưởng rằng: “Thiên hạ đấu nhau, hạng dũng mãnh có nhiều.
- Vi `vi4.1-0076` Riêng Quảng Phú hầu, cháu của Tấn quốc công, con của Thư quận công là hạng danh gia phiệt duyệt, trí dũng hơn đời, trèo non vượt biển nguy hiểm như vào cõi không người, ai dám đối địch?”.

**4.2 2-2** p=0.896 (emb 0.64, mt 0.75, chrf 0.41, hv 0.54, len_abs 1.45)
- 漢 `zh4.2-0021` 是歲十一月，廣富侯阮景河與公主鄭氏玉清欲興布施以圖廣嗣，乃崇尚佛道，擇取穀日，收近良材唤起工匠，重修孛陀山寺者，無限損費。
  - MT: Vào tháng 11 năm đó, Hầu quốc Guangfu là阮景河 cùng công chúa họ Trịnh tên Ngọc Thanh muốn làm từ thiện để mong có nhiều con cháu, bèn tôn sùng Phật giáo và Đạo giáo, chọn ngày tốt, thu gom nguyên vật liệu tốt, triệu tập thợ thủ công để tu sửa lại chùa Bạt Đà Sơn; việc này khiến chi phí tốn kém vô cùng.
- 漢 `zh4.2-0022` 一營修甘露上殿三間，燒香三間，前堂七間，寺左三間，右庵三，及三關重屋下制三間。
  - MT: Một đội xây dựng ba gian nhà chính trên núi Cam Lộ, ba gian dùng để đốt hương, bảy gian cho sảnh phía trước, ba gian ở bên trái chùa, ba gian ở bên phải, cùng ba gian được xây dưới ba tòa nhà lớn.
- Vi `vi4.2-0021` Tháng 11 năm đó.
- Vi `vi4.2-0022` Quảng Phú hầu Nguyễn Cảnh Hà cùng công chúa Trịnh Thị Ngọc Thanh muốn chăm việc bố thí để rộng mong đường kế tự, bèn sùng chuộng đạo Phật, chọn ngày lành, tìm gỗ tốt gần đấy, gọi thợ tới trùng tu chùa trên núi But Đà, tiêu tốn không biết bao nhiêu mà kể, sửa chữa cam lộ thượng điện ba gian, thiêu hương ba gian, tiền đường bảy gian, tả vu ba gian, am bên phải ba gian và tam quan có gác ba gian.

**4.2 1-1** p=0.851 (emb 0.61, mt 0.70, chrf 0.24, hv 0.51, len_abs 0.45)
- 漢 `zh4.2-0033` 天南之州古有名藍孛陀寺。
  - MT: Tại các vùng phía nam trời xưa kia có một ngôi chùa nổi tiếng tên là Lan Bạt Đà.
- Vi `vi4.2-0032` Châu Thiên Nam từ xưa có chùa Bụt Đà là một danh lam.

**4.2 3-1** p=0.892 (emb 0.68, mt 0.75, chrf 0.36, hv 0.34, len_abs 0.98)
- 漢 `zh4.2-0043` 然而生。
  - MT: Thế mà vẫn được sinh ra.
- 漢 `zh4.2-0044` 乃於乙卯年一陽月，穀日，排荆材鳩郢工，修佛寺，繪佛像，輪奂玉殿，光點金身。
  - MT: Vì thế, vào năm Ất Mão, tháng Nhất Dương, ngày Cốc, người ta đã dọn dẹp cỏ dại, thuê thợ để xây dựng chùa Phật, vẽ tượng Phật; những điện ngọc lộng lẫy được xây dựng, còn thân tượng Phật thì được mạ vàng rực rỡ.
- 漢 `zh4.2-0045` 其
  - MT: Đó là
- Vi `vi4.2-0040` Vào ngày lành tháng Nhất dương năm Ất Mão (1615), ông bèn cho phát dọn gai góc, nhóm thợ khởi công tu sửa chùa, tạc tượng Phật, đổi mới điện ngọc, tô điểm thân vàng.

**4.2 1-1** p=0.618 (emb 0.37, mt 0.48, chrf 0.00, hv 1.00, len_abs 0.29)
- 漢 `zh4.2-0053` 旨：
  - MT: Ý nghĩa:
- Vi `vi4.2-0045` “Chỉ...

**4.2 2-2** p=0.774 (emb 0.61, mt 0.82, chrf 0.26, hv 0.11, len_abs 0.51)
- 漢 `zh4.2-0061` 甫撰。
  - MT: Vừa soạn xong.
- 漢 `zh4.2-0062` 碑文既成，傳史騰書，令工勒石，龜趺完畢，載入義安，置孛陀寺左側，不顯。
  - MT: Khi bia văn được hoàn thành, sử gia Đằng Thư đã ghi chép lại, ra lệnh cho thợ khắc lên đá. Sau khi việc khắc xong, bia được đưa về Y An, đặt ở phía bên trái chùa Bột Đà, nhưng không để người ta dễ nhìn thấy.
- Vi `vi4.2-0054` Bài văn bia làm xong, đưa cho sử quan chép lại rõ ràng chân phương rồi sai khắc vào đá.
- Vi `vi4.2-0055` Xong xuôi đầu đấy, chở bia đến Nghệ An dựng bên trái chùa Bụt Đà, ở đây không phải nhắc tới nữa.

**4.2 2-2** p=0.670 (emb 0.73, mt 0.80, chrf 0.36, hv 0.23, len_abs 0.99)
- 漢 `zh4.2-0081` 皇上甚憫之。
  - MT: Bệ hạ vô cùng thương xót người ấy.
- 漢 `zh4.2-0082` 命中使齎敕文一道，并藥錢五百貫遺之，問安不已。
  - MT: Đã sai người mang theo một sắc lệnh, cùng năm trăm quan tiền thuốc để lại, liên tục hỏi thăm tình hình sức khỏe.
- Vi `vi4.2-0085` Hoàng thượng thương tình, sai Trung sứ mang sắc dụ cùng thuốc men và năm trăm quan tiền đến ban cấp cho ông chữa bệnh.
- Vi `vi4.2-0086` Sau đó còn nhiều lần cho người tới thăm hỏi.

**4.2 2-2** p=0.396 (emb 0.61, mt 0.78, chrf 0.51, hv 0.54, len_abs 0.02)
- 漢 `zh4.2-0098` 長女曰玉號「一娘」，與勝郡公同母。
  - MT: Con gái cả tên là Ngọc Hào, có biệt danh “Nhất Nương”, cùng mẹ với Công tước Thắng Quận.
- 漢 `zh4.2-0099` 嫁夫威禄侯，一云大禄。
  - MT: Kết hôn với Hầu Vi Lộc, còn có tên gọi là Đại Lộc.
- Vi `vi4.2-0102` Người con gái trưởng là Ngọc (hiệu Nhất Nương, cùng mẹ với Thắng quận công, gả cho Uy Lộc hầu.
- Vi `vi4.2-0103` Có thuyết nói là Đại Lộc hầu).

**4.3 2-1** p=0.837 (emb 0.63, mt 0.83, chrf 0.48, hv 0.55, len_abs 0.43)
- 漢 `zh4.3-0018` 親父都元帥總國政尚父平安王，書遺男子副掌兵權太保萬郡公椿：若曰，予藉先考明康太王
  - MT: Thân phụ ta, Đô nguyên soái, người quản lý mọi công việc trong nước, vua Bình An, để lại thư cho con trai mình – người phụ trách việc quân sự, Tài bảo Vạn Quận Công Chuẩn – rằng: Nếu có ai hỏi, ta là con trai của vua Minh Khang Thái Vương.
- 漢 `zh4.3-0019` 之業，卒能收撫賢豪，整督義旅，殄除僭偽，恢復皇圖，以有今日富貴者，蓋由經營百戰，甚艱難也。
  - MT: Nhờ công sức ấy, cuối cùng ngài mới có thể thu phục được những bậc anh hào tài giỏi, tổ chức và chỉ huy các đội quân chính nghĩa, tiêu diệt những kẻ mạo danh, khôi phục lại ngai vàng. Sự giàu sang phú quý mà ngài có được ngày nay, chính là nhờ vào việc trải qua hàng trăm trận chiến gian khổ.
- Vi `vi4.3-0017` “Phụ thân là Đô nguyên soái thống quốc chính thượng phủ Bình An vương viết thư cho con trai là Phó Chưởng binh quyền Thái bảo Vạn quận công Xuân: Nếu nói rằng ta được thừa hưởng cơ nghiệp của tiên khảo Minh Khang Thái vương, cuối cùng có thể thu phục anh hùng hào kiệt, chỉnh đốn nghĩa quân, diệt trừ bọn tiếm nguy, khôi phục Hoàng đồ để có ngày phú quý như hôm nay, ấy là nhờ trải qua hàng trăm trận gian nguy.

**4.3 1-1** p=0.502 (emb 0.53, mt 0.58, chrf 0.02, hv 0.00, len_abs 0.04)
- 漢 `zh4.3-0027` 職此故也。
  - MT: Chính vì lý do này mà thôi.
- Vi `vi4.3-0023` Đấy là chuyện đã qua.

**4.3 1-1** p=0.800 (emb 0.57, mt 0.80, chrf 0.52, hv 0.27, len_abs 0.84)
- 漢 `zh4.3-0142` 永祚五年十一月十一日
  - MT: Ngày 11 tháng 11 năm thứ 5 đời Vĩnh Tộ
- Vi `vi4.3-0135` Ngày 11 tháng 11, niên hiệu Vĩnh Tộ thứ năm (1623) a.

<!-- notes: everything below this line is kept when the report is regenerated -->

## Nhận xét (viết tay, 2026-11-19)

**Tín hiệu.**
- Bảng Hán-Việt (`data/hanviet/hanviet.tsv`, 19 280 chữ) phủ 99,96% ký tự Hán của sách (2628/2641 loại chữ).
  Chỉ riêng Unihan `kVietnamese` thì phủ 86,8% (thiếu cả 以, 而, 聞), nên đã gộp thêm bảng của ph0ngp và các biến thể chữ trong Unihan.
- Trong tiết 1.1, 122/148 chuỗi viết hoa bên Việt khớp được một chuỗi chữ Hán trong cùng tiết.
- MT dùng `tencent/Hy-MT2-7B` (có thật, ra ngày 21/5/2026), fp16 trên T4×2, greedy, kèm 2 câu trước làm ngữ cảnh: 20 phút cho 2293 câu, 0 câu rỗng.

**Kiểm tra MT trên tiết 1.1 (20 câu, zh 0005–0024).**
- Văn trôi chảy, sát nghĩa.
- Tên riêng phần lớn ra âm Hán-Việt đúng (Cảnh Lữ, Đông Triều, Gia Viễn, Canh Tuất, Thuận Thiên, Ngọc Sơn).
- Vẫn có lỗi tên: 驩州 → "Huy Châu" (phải là Hoan Châu), 藍山 → "Lãm Sơn", 黎皇 → "hoàng đế Lý". Ở chỗ khác lọt cả pinyin: "Shu Jun", "Công tước Jin".
- Bản Việt dịch thoáng và có thêm câu (vi 0016 "Khổ nổi…", 0018 "Vừa tới eo Chó Đẻ…").
- Bản Việt còn đảo thứ tự: vi 0020–0021 ứng với zh 0024 nằm phía sau.
  Bead đơn điệu không biểu diễn được chỗ đảo, nên các câu này thành 0-1. Bước triage/người phải xử lý.

**Kết quả** (null potential −5; với −3 thì có 83,6% bead ≥ 0.9 và 131 bead null; với −7 thì nhiều câu thêm bị gộp sai thành 1-3).
- 87,4% bead trên đường MAP có posterior ≥ 0.9.
- Hai tiết yếu là 1.1 và 4.2, cả hai nhiều câu thêm/đảo.
- Mẫu < 0.9 phần lớn là cặp **đúng** nhưng dịch thoáng, tức posterior đang thiên về thận trọng. Lỗi thật tập trung ở:
  - đơn vị Hán bị cắt vụn (`急要當`);
  - câu Việt thêm/đảo, khiến bead 1-1 lẽ ra là 1-2 thành 0-1 + 1-1.

**Ablation** (độ khớp với mô hình đầy đủ, chưa phải độ đúng).
- Embedding mang phần lớn thông tin: len + emb đã có F1 liên kết 0,988.
- MT thêm một ít (0,991).
- Hán-Việt một mình kém embedding (0,964) nhưng vẫn có ích: được trọng số dương lớn (`hv_m`, `hv_mass`). Đó là tín hiệu duy nhất chạy CPU, không cần Kaggle.
- `ent_hit` gần như không có trọng số, vì `hv_mass` đã gánh phần tên riêng. `ent_miss` có trọng số âm như mong đợi.

**Việc tiếp theo** (ngoài phạm vi bước này):
- Gold 1 tiết: chọn 1.1 hoặc 4.2 để thấy lỗi thật.
- Dùng gold để chọn `--null-pot` và hiệu chỉnh isotonic.
- Thêm kiểu bead 1-4 / 4-1, hoặc cho phép gộp đơn vị Hán bị cắt vụn.
