# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 1275 | 10770 |
| 2 | 971 | 8081 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` +1.37, `len_abs` -3.52, `emb` +0.77, `emb_m` +0.32, `mt` +0.81, `mt_m` +0.46, `chrf` -0.50, `chrf_m` +0.54, `hv` -1.22, `hv_m` +1.50, `hv_mass` +0.92, `ent_hit` -0.00, `ent_miss` -0.42, `num_hit` +0.11, `num_miss` -0.19, `cut_mid` -2.18, `a_gt1` -0.83, `t11` +0.85, `t12` +0.21, `t13` -0.05, `t14` -0.20, `t15` -0.15, `t16` -0.13, `t17` -0.84, `t18` +0.05, `t21` +0.03, `t22` -0.54, `t23` -0.65, `t24` -0.40, `t25` -0.31, `t26` -0.19, `t27` +0.00, `t28` -0.06, `t31` -0.01, `t32` +0.00, `t33` +0.00, `t34` +0.00, `t35` +0.00, `t36` +0.00, `t37` +0.00, `t38` +0.00, bias -4.79

Prior Hán-first cố định (cộng vào logit, đơn vị thô): `a_gt1` -3.00, `cut_mid` +1.50 — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).

## Kiểu bead (đường MAP)

Hàng = câu Hán (a) × vế Việt (b).

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-2 | 671 | 29.0% | 0.946 |
| 1-1 | 610 | 26.4% | 0.963 |
| 1-3 | 421 | 18.2% | 0.930 |
| 1-4 | 225 | 9.7% | 0.908 |
| 1-5 | 140 | 6.1% | 0.880 |
| 1-8 | 62 | 2.7% | 0.843 |
| 0-1 | 61 | 2.6% | 0.717 |
| 1-6 | 60 | 2.6% | 0.906 |
| 1-0 | 42 | 1.8% | 0.765 |
| 2-7 | 6 | 0.3% | 0.609 |
| 2-1 | 6 | 0.3% | 0.789 |
| 2-2 | 2 | 0.1% | 0.604 |
| 1-7 | 2 | 0.1% | 0.624 |
| 2-8 | 1 | 0.0% | 0.392 |
| 3-4 | 1 | 0.0% | 0.419 |

## So với căn câu × câu (trước khi đổi)

bead types before the Han-sentence x Viet-clause rework (commit 2150e47): align = 05_align MAP path, triage = 06_triage rows

| nhóm kiểu | trước (align) | trước (triage) | sau (align) |
|---|---|---|---|
| 1-x (một câu Hán) | 1753 | 1858 | 2191 |
| 2-x, 3-x (gộp câu Hán) | 242 | 150 | 16 |
| null (1-0, 0-1) | 59 | 196 | 103 |
| **tổng** | 2054 | 2204 | 2310 |

## Tách thêm ở ；

Hàng có câu Hán chứa ； bên trong: 20; thử tách (1 câu Hán, ≥ 2 vế Việt): 20; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): **15**.

## Cắt giữa câu Việt

592/2268 hàng có Việt (26.1%) bắt đầu hoặc kết thúc giữa một câu Việt (ở dấu phẩy / chấm phẩy / hai chấm).

### 20 ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng

**1.4 0-1** p=0.539
- Vi: Ngày hôm đó Tiết chế Trưởng quốc công mở tiệc lớn chiêu đãi quân sĩ, | cùng các tướng võ như Vinh quận công Hoàng Đình Ái, | Tấn quận công Trịnh Mô, | Lương quận công (sử không ghi họ tên), | Đoan Vũ hầu Lê Cập Đệ, | Vệ Dương hầu Trịnh Bách, | Văn phong hầu Trịnh Vinh Thiệu, | Nghĩa quận công Đặng Huấn, | Lai quận công Phan Công Tích, | Vị quận công Lê Khắc Thận, | Dương quận công Nguyễn Hữu Liêu, | Hùng Trà hầu Phạm Văn Khoái, | Tây Hưng hầu Hà Thọ Lộc và ba mươi viên tướng hiệu, | mười hai viên văn thần gồm bọn Lại bộ thượng thư Từ quận công Nguyễn Đình... | **chỉ tay lên trời mà thề.**

**1.2 1-2** p=0.996
- 漢 `zh1.2-0004` 後到都梁，娶蔡氏女諱細也，年十三戊辰年生。
  - MT: Sau đó đến Đô Lương, kết hôn với con gái họ Tài, tên là Tế Dã, sinh năm Mậu Thìn, 13 tuổi.
- Vi: Hồi đầu ông lấy người con gái ở Hiến Lãng sinh ra Noãn, | **sau đến Đô Lương,** | **lấy thêm người con gái nhà họ Thái tên là Tế mới mười ba tuổi (sinh năm Mậu Thìn, 1508),** | nhân đó làm luôn nhà tại Đô Lương để ở.

**1.3 1-1** p=0.716
- 漢 `zh1.3-0087` 故特命汝西郡公提兵進討，務使蕩平阿
  - MT: Vì vậy, bệ hạ đặc biệt ra lệnh cho công tước xứ Tây quân dẫn quân tiến đánh, nhất định phải dẹp sạch A.
- Vi: “Trẫm nối dòng chính thống của tiên đế, | mới lên cầm quyền, | nghĩ tới dân một phương đang gặp cảnh binh loạn, | lòng rất lo lắng, | **đã đặc biệt sai người là Tây quận công đưa quân đến đó đánh dẹp cốt làm cho trong cõi được yên.**

**1.4 1-2** p=0.900
- 漢 `zh1.4-0126` 英宗會諸將議大進兵，以復境土。
  - MT: Hoàng đế Anh Tông triệu tập các tướng lĩnh để bàn kế hoạch tiến quân mạnh mẽ nhằm giành lại lãnh thổ.
- Vi: **A h Tôn,** | **bội các tướng bàn việc mở chiến dịch để lấy lại đất đai.** | gày h n đó b phong cho Trưởng quốc công làm Tả tướng tiết chế,

**2.1 1-3** p=0.998
- 漢 `zh2.1-0004` 晉封太尉長國公鄭松爲都將，節制各處水步諸營，兼總內外平章軍國重事。
  - MT: Phong Tể tướng, Công quốc Trường Quốc là Zheng Song làm Đô tướng, chỉ huy các đội quân trên bộ và dưới nước ở khắp mọi nơi, đồng thời phụ trách toàn bộ những công việc quan trọng liên quan đến quân sự và chính sự trong nước.
- Vi: Nha môn bộ Lại, | căn cứ vào tờ cáo, | ban hành chế sắc, | **tấn phong cho Thái úy Trưởng quốc công Trịnh Tùng làm Đô tướng,** | **điều hành doanh trại thủy bộ các nơi,** | **kiêm chức Tổng nội ngoại bình chương quân quốc trọng sự.**

**2.3 1-5** p=0.991
- 漢 `zh2.3-0070` 既畢，商人竊語曰：「妾等宿於舟裏間，聞旁有驩州商客，偶語細聲曰願以黃金二百兩，陰獻貴營，乞私贖晉公生命逃去之，後不敢負德。
  - MT: Khi mọi việc đã xong, vị thương nhân thì thầm rằng: “Chúng tôi ở lại trên thuyền; nghe thấy có những thương nhân từ Huy Châu ở gần đó, họ thì thầm với nhau rằng sẵn sàng dùng hai trăm lượng vàng để âm thầm tặng cho doanh trại quý tộc, mong được chuộc mạng cho Công tước Tấn để ông ta có thể trốn thoát. Sau này chúng tôi sẽ không dám phản bội lòng tốt ấy đâu.”
- Vi: **Ăn xong,** | **mấy người lái buôn thầm thì với Quận chúa rằng:** | **“Chúng em trọ ngoài thuyền,** | **nghe có khách buôn Hoan Châu nói rỉ tai với nhau là họ muốn đem hai trăm lạng vàng bí mật hiến cho quý doanh để chuộc sinh mệnh của Tấn quận công đưa về,** | **sau này không dám phụ ơn,** | nhưng họ không biết ý của Quận chúa như thế nào?”.

**2.4 1-1** p=1.000
- 漢 `zh2.4-0063` 壽郡公黎和直宿御營。
  - MT: Công tước huyện Thọ, Lê Hòa, ở lại doanh trại suốt đêm.
- Vi: Sai bọn Điền quận công Trịnh Văn Hải, | Thái quận công Nguyễn Thất Lý đem tinh binh trấn giữ các cửa biển, | **Thọ quận công Lê Hòa túc trực ở ngự doanh.**

**2.4 1-3** p=0.671
- 漢 `zh2.4-0122` 五鬼既驅清臘晦，五雷復向賀元辰。
  - MT: Năm yêu quái đã được xua đuổi khỏi những ngày cuối năm, năm tia sấm lại tiếp tục chúc mừng ngày đầu năm mới.
- Vi: **Ngũ quý xua đi cùng tháng cũ.** | **Năm quân quay lại đón tân niên.** | **Trong lúc tấu nhạc vui xuân,** | vẫn không quên niềm trung kính.

**3.1 1-2** p=0.940
- 漢 `zh3.1-0068` 節制官督兵攻略西、南二道各縣而回。
  - MT: Kiềm chế quan lại, chỉ huy binh sĩ tiến công các huyện thuộc hai tuyến Tây và Nam rồi quay trở về.
- Vi: Thấy chưa có cơ hội đánh lớn, | **quan Tiết chế đốc thúc binh lính,** | **đi đánh lấy các huyện thuộc hai đạo Tây và Nam rồi trở về Thàng Long.**

**3.1 1-1** p=0.989
- 漢 `zh3.1-0124` 庶得望蒙拯救，請爲響導，以効寸功。
  - MT: Kính mong được nhận sự cứu giúp, xin hãy dẫn đường để tôi có thể đóng góp chút công sức nhỏ.
- Vi: Lúc này vì Thế Tông húy là Đàm, | nên đổi ra như thế), | **ngõ hầu được cứu nguy và xin làm hướng đạo để góp chút công nhỏ.**

**3.2 1-2** p=1.000
- 漢 `zh3.2-0027` 至芙蓉柳涇，百姓開門迎降。
  - MT: Đến Phù Dung Liễu Kinh, người dân mở cửa chào đón quân đội đầu hàng.
- Vi: Ngày 25, | Tiết chế tiến quân lấy Hải Dương, | **đến Liễu Kinh thuộc huyện Phù Dung,** | **nhân dân mở cửa nghênh đón.**

**3.3 1-3** p=0.993
- 漢 `zh3.3-0093` 雖南徙跋涉，終不以艱險爲恨，區區忠敬。
  - MT: Dù phải di cư về phương Nam và trải qua bao gian khó, nhưng tôi chẳng hề oán trách điều ấy, chỉ giữ vững lòng trung thành và kính trọng mà thôi.
- Vi: **Tuy phải trèo đèo lội suối vào Nam,** | **ta trước sau vẫn không nề gian nan nguy hiểm,** | **một lòng trung kính,** | lúc nào cũng chỉ nghĩ đến việc khuông phò vua.

**3.4 1-3** p=0.904
- 漢 `zh3.4-0027` 臣等各已窺見，恐禍及己，有傾家業。
  - MT: Thần chúng tôi đều đã nhìn thấy rõ, lo sợ tai họa sẽ ập đến bản thân, khiến cả gia nghiệp tan vỡ.
- Vi: Ngờ đâu anh của bọn thần là Thư quận công Nguyễn Cảnh Kiên coi thường lời dạy của cha, | mù quáng cùng tên gian thần Nguyễn Hoàng âm mưu kết bè kết đảng, | **bọn thần ai cũng nom thấy.** | **Vì sợ vạ lây đến bản thân,** | **có nguy cơ trúc đổ cả gia nghiệp,** | bọn thần đã mạo muội đến đây để thưa hết sự thật.

**3.4 1-2** p=0.988
- 漢 `zh3.4-0099` 華郡公吴廷峨收其殘卒，據守城門。
  - MT: Công quốc Hoa Quận là Ngô Đình Nga tập hợp những binh sĩ còn sót lại, giữ vững cổng thành.
- Vi: Chợt có đạn từ trong quân của bà Nguyễn bắn tới, | Ngạn bị trúng đạn, | chết giữa Hoàng Giang, | **Hoa quận công Ngô Đình Nga thu nhặt tàn quân của Ngạn,** | **giữ chặt cửa thành.**

**3.4 1-2** p=0.917
- 漢 `zh3.4-0146` 戰到數合，以勢難抵敵，乃棄船奔回京師。
  - MT: Chiến đấu vài hiệp, thấy sức mình không thể chống lại kẻ địch, bèn bỏ thuyền quay trở về kinh đô.
- Vi: Đình Luân đánh nhau với giặc được mấy hiệp, | **liệu thế khó địch nổi,** | **bèn bỏ thuyền chạy về Kinh sư.**

**4.2 1-5** p=0.589
- 漢 `zh4.2-0079` 冒雪衝霜，於矢石之間，多有勳勞。
  - MT: Vượt qua tuyết giá, xuyên qua làn đạn đá, đã có nhiều công lao xuất sắc.
- Vi: **Đó là Thần Tông Uyên Hoàng đế,** | **Vinh Tộ năm thứ nhất (1619).** | **Thư quân công hồi này tuổi đã cao,** | **nhiều lần vâng mệnh đi đánh dẹp ở các đạo,** | **cảm nhiễm sương gió,** | sức lực suy giảm, | cuối cùng bị ốm nặng.

**4.2 1-8** p=0.991
- 漢 `zh4.2-0112` 次日丁丑，自率本兵象馬，銃彈列擺亭昂處，推使屬將奠郡、蟠郡衝入府內，掠取金銀財物，延燒畿内營奇鋪舍。
  - MT: Ngày hôm sau, tức ngày Đinh Sửu, ông tự dẫn quân lính cùng voi ngựa, xếp súng đạn ở những chỗ cao, rồi sai các tướng dưới quyền là Điền Quận và Bàn Quận xông vào trong phủ, cướp lấy vàng bạc và của cải, đồng thời đốt cháy các doanh trại và cửa hàng trong vùng lân cận.
- Vi: Ngày hôm sau, | **Đinh Sửu,** | **Xuân tự đem quân lính,** | **voi ngựa,** | **súng đạn,** | **bản bộ dàn ra ở xứ Đình Ngang.** | **Sai bọn thuộc tướng là Điện quận công,** | **Bàn quận công vào Nội phủ cướp lấy vàng bạc của cải,** | **rồi phóng lửa đốt cháy cả dinh cơ phố xá trong Kinh kỳ.**

**4.3 1-1** p=0.999
- 漢 `zh4.3-0054` 凡爾所爲，此其視冒頓、楊廣之態不遠也。
  - MT: Những việc hắn làm, quả thực cũng chẳng khác gì thái độ của Mạt Đốn và Dương Quang.
- Vi: **Tất cả những điều mày làm không khác chi lắm so với thái độ của bọn Mặc Độc,** | Dương Quảng vậy mà còn dùng những từ rối rắm rỗng tuếch để trang sức, | ai tin nổi mày!”.

**4.3 1-2** p=0.929
- 漢 `zh4.3-0083` 吾非不忠，有何避焉。」
  - MT: Ta không phải là kẻ bất trung, thì còn đâu phải tránh né nữa.
- Vi: Nhạc quận công nói: | “Quyền sinh quyền sát là do tự bể trên, | **tôi không phải là kẻ bất trung,** | **việc gì phải lần tránh!”.**

**4.4 1-2** p=0.815
- 漢 `zh4.4-0007` 贊治功臣字，可爲揚武威勇翊運贊治功臣，特進輔國上將軍南軍都督府都督，同知勝郡公柱國上
  - MT: Danh hiệu dành cho những bậc công thần có công lao xuất chúng, có thể gọi là “Công thần có công vang dội, giúp nâng cao uy danh quân đội”. Họ được phong chức Tướng quân cấp cao phụ trách quân đội phía Nam, đồng thời cũng được phong tước “Công tước thịnh quận”.
- Vi: “Sắc cho Dương Vũ uy dũng công thần Đặc tiến Phụ quốc Thượng tướng quân Đô đốc phủ Tả Đô đốc thiêm sự Thắng quận công trụ quốc thượng trật Nguyễn Cảnh Hà đã đi theo Nguyên soái thống quốc chính Thanh Đô vương đánh giặc vào tháng 8 năm Quý Hợi, | công phá ngụy Xuân Quang tại Châu Cầu có công, | triều đình bàn bạc, | đáng được thăng chức Đô đốc đồng tri, | **vinh phong mỹ tự Dực vận tán trị công thần,** | **nay cho làm Dương vũ uy dũng Dực vận tán trị công thần Đặc tiến Phụ quốc Thượng tướng quân Nam quân Đô đốc phủ Đô đốc đồng tri Thắng quận công trụ quốc thượng trật.**

## Posterior của bead trên đường MAP

2310 bead; ≥ 0.9: **79.0%**, ≥ 0.95: **72.0%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 2 |  |
| [0.10, 0.20) | 1 |  |
| [0.20, 0.30) | 9 |  |
| [0.30, 0.40) | 21 | █ |
| [0.40, 0.50) | 29 | █ |
| [0.50, 0.60) | 71 | ██ |
| [0.60, 0.70) | 86 | ██ |
| [0.70, 0.80) | 115 | ███ |
| [0.80, 0.90) | 152 | ████ |
| [0.90, 0.95) | 161 | ████ |
| [0.95, 0.99) | 377 | ██████████ |
| [0.99, 1.00] | 1286 | █████████████████████████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 1811/2266 (79.9%), Việt 4353/5810 (74.9%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 1.1 | 146 | 61.6% | 8 |
| 1.2 | 122 | 73.0% | 9 |
| 1.3 | 141 | 85.8% | 4 |
| 1.4 | 164 | 80.5% | 13 |
| 2.1 | 164 | 80.5% | 3 |
| 2.2 | 146 | 89.7% | 2 |
| 2.3 | 149 | 81.2% | 9 |
| 2.4 | 130 | 78.5% | 7 |
| 3.1 | 139 | 82.7% | 2 |
| 3.2 | 151 | 84.8% | 5 |
| 3.3 | 157 | 76.4% | 4 |
| 3.4 | 185 | 82.2% | 4 |
| 4.1 | 108 | 82.4% | 0 |
| 4.2 | 125 | 64.8% | 15 |
| 4.3 | 149 | 83.9% | 4 |
| 4.4 | 134 | 71.6% | 14 |

## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)

| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |
|---|---|---|---|
| len + shape | 51.3% | 0.705 | 0.836 |
| len + hv + shape | 67.3% | 0.863 | 0.949 |
| len + chrf + hv + shape | 70.4% | 0.889 | 0.949 |
| len + emb + mtemb + shape | 76.1% | 0.953 | 0.983 |
| len + emb + mtemb + chrf + hv + shape | 79.0% | 1.000 | 1.000 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 486)

**1.1 1-3** p=0.593 (emb 0.62, mt 0.61, chrf 0.15, hv 0.13, len_abs 0.26)
- 漢 `zh1.1-0033` 聞得藥師阮灝係是名醫，即使人延之。
  - MT: Nghe nói lương y Nguyễn Hạo là bác sĩ giỏi, nên mọi người đều mời ông đến.
- Vi `vi1.1-0105` Nghe Cảnh là danh y,
- Vi `vi1.1-0106` ông lão liền cho người sang mời.
- Vi `vi1.1-0107` Khách vào nhà vừa ngồi,

**1.1 1-4** p=0.649 (emb 0.81, mt 0.86, chrf 0.20, hv 0.06, len_abs 1.68)
- 漢 `zh1.1-0120` 老翁曰：「昨者，禮非曰少，敬也有餘。
  - MT: Lão nhân nói: “Hôm qua, lễ nghi không hề ít, sự kính trọng cũng vô cùng dồi dào.”
- Vi `vi1.1-0350` Cụ già nói:
- Vi `vi1.1-0351` “Hôm trước,
- Vi `vi1.1-0352` lấy lễ đối xử với nhau không thể nói rằng ít,
- Vi `vi1.1-0353` mà sự trọng vọng nhau cũng đã có thừa.

**1.2 1-1** p=0.767 (emb 0.53, mt 0.79, chrf 0.55, hv 0.35, len_abs 0.68)
- 漢 `zh1.2-0049` 知賊帥乃東烈人，名繩弼，及大同人阮伯高輩也。
  - MT: Biết tướng giặc chính là người Đông Liệt, tên là Thằng Bật, cùng với Nguyễn Bá Cao người Đại Đồng.
- Vi `vi1.2-0117` biết đấy là bọn Thàng Bật người xã Đông Liệt và Nguyễn Bá Cao người xã Đại Đồng.

**1.4 1-0** p=0.821
- 漢 `zh1.4-0012` 一隅江左優遊，
  - MT: Một góc ở phía tây sông, yên bình thư thái.

**1.4 0-1** p=0.239
- Vi `vi1.4-0349` Hùng Trà hầu Phạm Văn Khoái,

**1.4 1-3** p=0.667 (emb 0.73, mt 0.78, chrf 0.29, hv 0.27, len_abs 0.30)
- 漢 `zh1.4-0122` 誓畢，各分兵守壘門，鑿壕樹栅，以防莫兵。
  - MT: Sau khi tuyên thệ xong, mọi người chia quân canh giữ các cổng phòng thủ, đào hào và dựng rào để ngăn chặn quân địch.
- Vi `vi1.4-0353` Thể xong,
- Vi `vi1.4-0354` ai nấy chia nhau giữ các cửa thành lũy,
- Vi `vi1.4-0355` đào hào cắm chông để đề phòng quân nhà Mạc.

**2.1 1-2** p=0.687 (emb 0.73, mt 0.79, chrf 0.22, hv 0.00, len_abs 2.33)
- 漢 `zh2.1-0013` 帝崩，不提。
  - MT: Hoàng đế băng hà, không nhắc đến.
- Vi `vi2.1-0039` Vua mất.
- Vi `vi2.1-0040` Việc này thôi không nhắc tới ở đây nữa.

**2.1 1-3** p=0.713 (emb 0.63, mt 0.64, chrf 0.19, hv 0.34, len_abs 0.70)
- 漢 `zh2.1-0031` 正是：一條軍旅嚴屯所，萬賴江山總帖聲。
  - MT: Đúng là: Một đồn quân sự vững chắc, toàn nhờ tiếng tăm của bậc anh hùng để củng cố.
- Vi `vi2.1-0095` Thực là:
- Vi `vi2.1-0096` Một đoàn quân lính nghiêm đồn sở,
- Vi `vi2.1-0097` Vạn Lại non sông vẫn lắng yên.

**2.2 0-1** p=0.579
- Vi `vi2.2-0274` tôi mới hay là chủ tướng đã bị bắt rồi.

**2.3 1-3** p=0.636 (emb 0.62, mt 0.70, chrf 0.29, hv 0.04, len_abs 0.32)
- 漢 `zh2.3-0075` 俄聞玉珂聲還，遽令商客住於别室，即踐履出門以迎。
  - MT: Nghe thấy tiếng ngọc khích vang lại, liền bảo các thương nhân ở lại phòng khác, rồi vội vàng ra ngoài để đón tiếp.
- Vi `vi2.3-0205` Bỗng nghe tiếng Quyện trở về.
- Vi `vi2.3-0206` Quận chúa vội vàng bảo khách lánh sang phòng bên,
- Vi `vi2.3-0207` rồi đi ra cửa đón chồng vào.

**2.3 1-2** p=0.731 (emb 0.70, mt 0.80, chrf 0.27, hv 0.39, len_abs 0.13)
- 漢 `zh2.3-0137` 時商人名浪川，名翁黑，名婆企助等奉載靈柩越海而歸。
  - MT: Vào thời đó, có những thương nhân tên là Lãng Xuyên, Ông Hắc, Bà Kỳ Trợ, v.v., họ cùng nhau chở linh cữu băng qua biển để trở về.
- Vi `vi2.3-0374` Bấy giờ trong đám khách buôn có tên Lãng Xuyên,
- Vi `vi2.3-0375` ông Trùm Hắc và bà Trùm Trợ phụng đưa linh cữu Tấn quận công vượt biển mà về.

**2.3 1-3** p=0.725 (emb 0.74, mt 0.73, chrf 0.21, hv 0.28, len_abs 0.35)
- 漢 `zh2.3-0143` 正是：鞠躬盡力終時己，追奬封君累世加。
  - MT: Đúng là: Cống hiến hết mình suốt cuộc đời, được truy tặng tước vị qua nhiều thế hệ.
- Vi `vi2.3-0397` Thật là:
- Vi `vi2.3-0398` Cúc cung tận tụy cho đến phút chót,
- Vi `vi2.3-0399` Truy tặng Tấn quận phẩm trật đời đời.

**3.1 1-2** p=0.882 (emb 0.69, mt 0.74, chrf 0.16, hv 0.15, len_abs 0.35)
- 漢 `zh3.1-0007` 五更初，詢知洪寧於末夜時已出宫去矣。」
  - MT: Vào lúc bình minh, mới biết rằng Hồng Ninh đã rời cung từ tối hôm trước.
- Vi `vi3.1-0019` Đến đầu canh năm,
- Vi `vi3.1-0020` tin tuần tra cho biết Hồng Ninh vừa bỏ kinh thành chạy trốn”.

**3.1 1-5** p=0.721 (emb 0.69, mt 0.81, chrf 0.34, hv 0.39, len_abs 0.05)
- 漢 `zh3.1-0037` 倦被圍，進退無路，乃率其子保忠、義澤及手下精兵，並以力戰脱圍爲念。
  - MT: Bị vây khốn, không còn đường tiến thoái, ông liền dẫn theo con trai là Bảo Trung, Nghĩa Tạc cùng những binh sĩ tinh nhuệ dưới quyền, quyết tâm chiến đấu để phá vỡ vòng vây.
- Vi `vi3.1-0090` Quyện bị vây,
- Vi `vi3.1-0091` hết đường tiến thoái,
- Vi `vi3.1-0092` bèn cùng hai con là Bảo Trung và Nghĩa Trạch chỉ huy bọn thủ hạ cố sức đánh,
- Vi `vi3.1-0093` hy vọng phá vây.
- Vi `vi3.1-0094` Mặc dù tả xung hữu đột,

**3.1 1-4** p=0.794 (emb 0.61, mt 0.71, chrf 0.20, hv 0.14, len_abs 0.04)
- 漢 `zh3.1-0089` 莫洪寧見此，目中睥睨，唇上嗟呀，直指問曰：「此是何物？
  - MT: Thấy cảnh này, Mạc Hồng Ninh liếc nhìn một cách khinh thường, thở dài rồi hỏi thẳng: “Đây là thứ gì vậy?”
- Vi `vi3.1-0206` quấy lên lòng thèm muốn làm mờ mắt quân vương.
- Vi `vi3.1-0207` Mạc Hồng Ninh nhìn lấm la lấm lét,
- Vi `vi3.1-0208` hai môi lắp bắp,
- Vi `vi3.1-0209` chỉ tay hỏi rằng:

**3.1 1-2** p=0.883 (emb 0.80, mt 0.81, chrf 0.27, hv 0.13, len_abs 0.75)
- 漢 `zh3.1-0103` 吾當寫本獻汝於王，庶盡事君之道。」
  - MT: Ta sẽ viết một bản tấu lên vua để dâng nàng cho ngài, hy vọng như vậy có thể hoàn thành trách nhiệm phục vụ bề trên.
- Vi `vi3.1-0241` Ta sẽ viết giấy hiến nàng cho chúa,
- Vi `vi3.1-0242` ngõ hầu trọn đạo thờ vua”.

**3.2 1-1** p=0.823 (emb 0.67, mt 0.68, chrf 0.13, hv 0.08, len_abs 0.31)
- 漢 `zh3.2-0057` 時官軍至錦江。
  - MT: Lúc đó, quân chính phủ đã đến sông Kim Giang.
- Vi `vi3.2-0133` quân tiến thẳng về phía Hai Dương.

**3.3 1-2** p=0.804 (emb 0.47, mt 0.66, chrf 0.36, hv 0.37, len_abs 0.82)
- 漢 `zh3.3-0031` 司空宅百揆，冢宰總六官。
  - MT: Tư Không là người quản lý mọi công việc trong triều, còn Chủ tể thì chịu trách nhiệm điều phối sáu cơ quan quan trọng.
- Vi `vi3.3-0074` Quan tư không coi việc triều chính.
- Vi `vi3.3-0075` Quản Trùng tế đứng đầu Lục quan.

**3.3 1-4** p=0.845 (emb 0.71, mt 0.72, chrf 0.20, hv 0.40, len_abs 1.18)
- 漢 `zh3.3-0114` 其間凡有機權密變者，萊公一一悉多致意於我焉。
  - MT: Trong thời gian đó, mỗi khi có chuyện quan trọng hay bí mật nào xảy ra, Lai Công đều gửi lời chúc mừng đến tôi một cách tỉ mỉ.
- Vi `vi3.3-0288` Lúc ấy,
- Vi `vi3.3-0289` phàm có việc gì cơ mật,
- Vi `vi3.3-0290` quyền biến,
- Vi `vi3.3-0291` Lai công đều nhất nhất kể lại cho ta hay.

**4.2 1-3** p=0.872 (emb 0.54, mt 0.71, chrf 0.22, hv 0.15, len_abs 0.24)
- 漢 `zh4.2-0037` 夭閲星霜而孛陀已銅駝矣，遺址僅存。
  - MT: Tinh sương đã trôi qua, Bột Đà giờ chỉ còn là đống đổ nát; di tích chỉ còn sót lại một ít.
- Vi `vi4.2-0078` Trải bao năm tháng,
- Vi `vi4.2-0079` chùa Bụt Đà đã trở thành Ông Phồng,
- Vi `vi4.2-0080` chỉ còn trơ lại một cái nền thôi,

**4.2 1-1** p=0.555 (emb 0.62, mt 0.55, chrf 0.24, hv 0.90, len_abs 1.66)
- 漢 `zh4.2-0041` 揚武威勇功臣特進輔國上將軍錦衣衛都指揮使署衛事駙馬
  - MT: Tướng quân cấp cao phụ trách việc bảo vệ đất nước, người có công lớn trong việc khôi phục lại sức mạnh quân sự; người được phong chức chỉ huy toàn bộ lực lượng vệ binh hoàng gia.
- Vi `vi4.2-0087` Ông Dương Vũ uy dùng công thần Đặc tiến phụ quốc thượng tướng quân Cẩm y vệ Đô chỉ huy sứ Thị vệ sự Phò mã Đô úy Quảng Phú hầu Nguyễn tôn công là người lừng danh trong hàng tướng võ,

**4.2 1-2** p=0.872 (emb 0.65, mt 0.81, chrf 0.32, hv 0.48, len_abs 0.85)
- 漢 `zh4.2-0072` 是日乘勝直抵錦花州，擊嚴王，大敗走。
  - MT: Vào ngày đó, nhân cơ hội chiến thắng, quân đội tiến thẳng đến châu Kim Hoa, tấn công vua Nghiêm, khiến đối phương bị đánh bại và phải chạy trốn.
- Vi `vi4.2-0162` Ngày hôm ấy thừa thắng trẩy quân tới châu Cẩm Hoa đánh ngụy Nghiêm vương.
- Vi `vi4.2-0163` Nghiêm vương thua chạy.

**4.2 0-1** p=0.543
- Vi `vi4.2-0194` sức lực suy giảm,

**4.3 1-2** p=0.886 (emb 0.80, mt 0.84, chrf 0.39, hv 0.52, len_abs 0.88)
- 漢 `zh4.3-0022` 協心同德，翊贊皇朝，保持家業也。
  - MT: Hợp tâm đồng đức, phụ trợ hoàng triều, gìn giữ gia nghiệp.
- Vi `vi4.3-0054` Như thế là có ý muốn anh em đồng tâm hiệp lực phò giúp Hoàng triều,
- Vi `vi4.3-0055` giữ bền gia nghiệp.

**4.3 1-5** p=0.484 (emb 0.74, mt 0.85, chrf 0.33, hv 0.36, len_abs 0.70)
- 漢 `zh4.3-0077` 景河曰：一國家老將，忠貫日月，若聞上命，當先就道，何事驚疑！
  - MT: Cảnh Hà nói: “Một vị tướng lão thành của quốc gia, trung thành suốt ngày đêm; nếu nhận được mệnh lệnh từ triều đình, thì nên lập tức lên đường, còn gì phải lo sợ nghi ngờ nữa!”
- Vi `vi4.3-0196` Cảnh Hà đáp:
- Vi `vi4.3-0197` “Bậc Lão tướng của nước nhà lòng trung thành thấu nhật nguyệt.
- Vi `vi4.3-0198` Nếu nghe có mệnh vua,
- Vi `vi4.3-0199` đến trước để nhận lãnh,
- Vi `vi4.3-0200` thì việc gì mà phải ngờ sợ!

**4.4 0-1** p=0.708
- Vi `vi4.4-0084` do đó trọng dụng,

**4.4 0-1** p=0.709
- Vi `vi4.4-0085` cho phép vào triều dự bàn chính sự,

**4.4 1-2** p=0.782 (emb 0.68, mt 0.71, chrf 0.34, hv 0.38, len_abs 0.41)
- 漢 `zh4.4-0053` 嘉老臣以品重，廣答洪勳。
  - MT: Vị quan lão thành ấy được trọng dụng nhờ phẩm chất cao quý, đã đáp lại những công lao to lớn một cách hào phóng.
- Vi `vi4.4-0124` cho Lão thần được tước trọng,
- Vi `vi4.4-0125` đền đáp cộng lao.

**4.4 1-0** p=0.819
- 漢 `zh4.4-0055` 揚武威勇翊運贊
  - MT: Phát huy oai dũng, giúp nâng đỡ vận mệnh.

**4.4 1-3** p=0.532 (emb 0.56, mt 0.55, chrf 0.19, hv 0.46, len_abs 1.28)
- 漢 `zh4.4-0062` 於戲，正功稽於師六，朕既施於正始之時。
  - MT: Hỡi thần dân, công lao chính đáng được ghi nhận từ thầy tổ; trẫm đã ban thưởng ngay từ thời kỳ khởi đầu.
- Vi `vi4.4-0141` Ôi!
- Vi `vi4.4-0142` Chính công kê ở Sư lục,
- Vi `vi4.4-0143` trầm đã ở vào thời chính thủy rồi;

<!-- notes: everything below this line is kept when the report is regenerated -->

> Các nhận xét viết tay dưới đây là của lần gióng câu × câu (commit 2150e47), trước khi đổi sang câu Hán × vế Việt; số liệu bead trong đó không còn khớp các bảng phía trên. Phần về tín hiệu (bảng Hán-Việt, MT) vẫn đúng.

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
