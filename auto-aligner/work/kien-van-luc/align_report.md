# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 361 | 2907 |
| 2 | 188 | 1435 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` +3.22, `len_abs` -4.94, `emb` +0.52, `emb_m` +0.94, `mt` -0.07, `mt_m` +0.89, `chrf` +0.55, `chrf_m` -0.27, `hv` +0.46, `hv_m` -0.17, `hv_mass` +0.22, `ent_hit` +0.53, `ent_miss` -0.84, `num_hit` +0.18, `num_miss` -0.14, `cut_mid` -2.21, `a_gt1` +0.00, `t11` +0.46, `t12` +0.38, `t13` +0.12, `t14` -0.30, `t15` -0.36, `t16` -0.29, `t17` -0.23, `t18` -0.34, `t19` -0.42, `t110` -0.32, `t111` +0.15, `t112` -0.04, `t21` +0.00, `t22` +0.00, `t23` +0.00, `t24` +0.00, `t25` +0.00, `t26` +0.00, `t27` +0.00, `t28` +0.00, `t29` +0.00, `t210` +0.00, `t211` +0.00, `t212` +0.00, `t31` +0.00, `t32` +0.00, `t33` +0.00, `t34` +0.00, `t35` +0.00, `t36` +0.00, `t37` +0.00, `t38` +0.00, `t39` +0.00, `t310` +0.00, `t311` +0.00, `t312` +0.00, bias -3.84

Prior Hán-first cố định (cộng vào logit, đơn vị thô): `a_gt1` -3.00, `cut_mid` +1.50 — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).

## Kiểu bead (đường MAP)

Hàng = câu Hán (a) × vế Việt (b).

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-2 | 189 | 22.4% | 0.897 |
| 1-3 | 181 | 21.5% | 0.887 |
| 1-1 | 112 | 13.3% | 0.903 |
| 1-4 | 103 | 12.2% | 0.857 |
| 1-5 | 80 | 9.5% | 0.841 |
| 1-6 | 61 | 7.2% | 0.790 |
| 1-0 | 39 | 4.6% | 0.713 |
| 1-7 | 27 | 3.2% | 0.796 |
| 0-1 | 19 | 2.3% | 0.571 |
| 1-11 | 14 | 1.7% | 0.733 |
| 1-8 | 11 | 1.3% | 0.762 |
| 1-9 | 5 | 0.6% | 0.864 |
| 1-12 | 1 | 0.1% | 0.740 |

## Tách thêm ở ；

Hàng có câu Hán chứa ； bên trong: 12; thử tách (1 câu Hán, ≥ 2 vế Việt): 10; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): **8**.

## Đảo thứ tự (swap) và Việt thừa (đề xuất 5)

Liên kết phi đơn điệu tách khỏi DP: **0** (hàng 1-0 của câu Hán + hàng 0-1 của vế Việt, `tag: swap`). Vùng 校勘記 "bản Việt dài hơn": 0; hàng 0-1 gắn `vi_extra`: 0.


## Cắt giữa câu Việt

314/803 hàng có Việt (39.1%) bắt đầu hoặc kết thúc giữa một câu Việt (ở dấu phẩy / chấm phẩy / hai chấm).

### 20 ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng

**1.13 0-1** p=0.577
- Vi: Hai câu này nói về tài đức của ông Tạ-An khi còn ẩn ở Cối-kê đề hàm ý cảnh non nước ở đó đẹp đẽ thanh kỳ, | **khiến khách tài-hoa đạo-đức phải say mê.**

**1.12 1-5** p=0.675
- 漢 `zh1.12-0044` 邑中多有富室，我輩夜試往偷，或得些小錢粟，庶幾度日。』
  - MT: Trong thị trấn có nhiều nhà giàu, chúng tôi bí mật đến trộm vào ban đêm, hy vọng có thể lấy được chút tiền gạo để qua ngày.
- Vi: **Ta đã vào tòng sự tại Phủ Đô-đốc rồi,** | **nếu anh theo ta được,** | **ta sẽ tiến cử giúp!”** | **Tên trộm nói:** | **“Xin vâng lời ngài dạy!”** | liền về từ biệt vợ con mà đi theo.

**1.13 1-2** p=0.893
- 漢 `zh1.13-0015` 適社中春祭，窗友邀與看玩。
  - MT: Đúng dịp lễ mùa xuân của trường, bạn học bên cửa sổ mời cùng đi xem.
- Vi: **Gặp kỳ hội Xuân-tế trong làng,** | **các bạn học rủ ộng đi xem,** | trai gái làng đua nhau ăn mặc diêm-dúa xem hội.

**1.13 1-6** p=0.819
- 漢 `zh1.13-0052` 公留之不可，厚贈亦不受，固强之，妓曰：「無緣作丞相妻，此等銀錢，安能有福消受耶？」
  - MT: Ngài cố gắng giữ lại nàng nhưng không được, tặng nàng nhiều của cũng không nhận, vẫn tiếp tục thuyết phục, thì nàng nói: “Không có duyên trở thành vợ của Thủ tướng, làm sao có thể dùng số tiền này để mà hưởng phúc được chứ?”
- Vi: Chôn cất xong, | nàng xin đi, | Ông giữ lại không được, | **tiễn tặng nhiều nàng cũng không lấy,** | **ép phải nhận,** | **thì nàng nói:** | **“Tôi đã không có duyên được làm vợ ông Tè-Tướng,** | **thì cái số tiền bạc này,** | **đâu có đủ phúc-đức tiêu thụ được ! »**

**1.5 1-6** p=0.786
- 漢 `zh1.5-0002` 性儻倜不羈，尤喜詼諧，常肄於國學，連居優項，頗自得。
  - MT: Tính cách phóng khoáng, tự tại, đặc biệt thích sự hài hước. Thường theo học các môn văn học truyền thống, liên tục đạt thành tích xuất sắc và rất tự hào về bản thân.
- Vi: Nguyễn-Quỳnh là người làng Bột-Thượng huyện Hoàng-Hóa, | năm 20 tuổi đã đậu Hương-cống, | nức tiếng hay chữ, | **tính phóng túng khác người,** | **không câu nệ lễ phép,** | **nhất là thích bỡn cợt khôi hài,** | **thường tập văn ở trường Quốc-Học,** | **luôn luôn được liệt vào ưu hạng,** | **vẫn lấy thế làm tự đắc lắm.**

**1.6 1-1** p=1.000
- 漢 `zh1.6-0037` 子自歸可耳。」
  - MT: Con tự về là được rồi.
- Vi: Ông Phạm nói: | “Ta đến đây rồi, | lẽ nào trở lại nữa, | **con về một mình cũng được!”**

**1.7 1-1** p=0.919
- 漢 `zh1.7-0049` 官按律重打甲夫婦，而追償謝錢如律。
  - MT: Quan lại xử phạt vợ chồng A một cách nghiêm khắc theo luật định, đồng thời buộc họ phải trả lại số tiền mà họ đã lấy trộm theo quy định của pháp luật.
- Vi: Người con chạy đến thấy cha bị Giáp đánh, | giận lắm, | liền đưa ông và bắt vợ chồng Giáp đi trình quan, | **quan chiếu luật đánh vợ chồng Giáp đau lắm và bắt phải đền tiền thuốc thang cùng tiền tạ lỗi đúng như luật định.**

**1.8 1-4** p=0.966
- 漢 `zh1.8-0025` 後十餘年，樵老死，臨葬，虎突來墓所跳躍。
  - MT: Hơn mười năm sau, người thợ củi già qua đời. Khi tổ chức lễ chôn cất, con hổ bất ngờ xuất hiện tại mộ và nhảy múa quanh đó.
- Vi: **Hơn mười năm sau,** | **người tiêu phu già chết,** | **lúc sắp chôn,** | **hồ bỗng đến chỗ mả nhảy lồng lộn,** | bọn đưa ma chạy tan rã.

**2.10 1-5** p=0.269
- 漢 `zh2.10-0006` 生顧見一人，袍笏而出，審之，亡友高生也。
  - MT: Sinh nhìn thấy một người mặc áo choàng, cầm quyền trượng bước ra; nhìn kỹ mới biết đó chính là bạn cũ Gao Sheng.
- Vi: **Ông ngó lại thấy một người mặc áo bào cầm hốt đi ra,** | **nhìn rõ thì ra bạn cũ đã mất rồi là Cao-Sinh.** | **Ông lại gần hỏi bước may rủi trên đường công danh sau này của mình ra sao,** | **thì Cao-Sinh nói:** | **Tôi biết,** | nhưng không dám tiết lộ.

**2.14 1-3** p=0.927
- 漢 `zh2.14-0020` 秩曰：「兄何不早告，弟有鹽一斗在此。」
  - MT: Chí nói: “Anh sao không nói sớm hơn, em có một đấu muối ở đây mà.”
- Vi: **Ông nói:** | **“Sao anh không nói ngay,** | **tôi có sẵn một đấu muối ở đây”,** | rồi ông đưa ngay muối ra chữa bệnh thì khỏi ngay và dìu nhau về nhà trọ.

**2.15 1-6** p=0.898
- 漢 `zh2.15-0009` 天明，某迫試期，趁早告别，且訂歸期相訪。
  - MT: Khi trời sáng, vì đến kỳ thi, người ấy liền chia tay từ sớm và hẹn ngày quay lại thăm nhau.
- Vi: **Trời sáng,** | **ông vội đi thi,** | **dạy sớm,** | **từ biệt cô,** | **hẹn khi về sẽ lại hỏi thăm.** | **Cô gái từ khi mắc bệnh ác độc,** | không ai đếm xỉa đến, | bỗng đâu gặp vị thiếu niên tài mạo song toàn, | thật hà ước ao, | rồi ngậm ngùi than rằng: | THÁP BÁO ÂN

**2.15 1-2** p=1.000
- 漢 `zh2.15-0032` 某具道始末，請以妻禮改葬女。
  - MT: Người kia kể rõ toàn bộ sự việc, xin hãy tổ chức lễ an táng cô ấy theo nghi thức dành cho vợ.
- Vi: **Ông mới kể rõ đầu đuôi,** | **rồi xin lấy lễ chồng chôn vợ mà cải táng cho nàng,** | khăn áo trắng vào đứng tế, | thần chủ đề quan-hàm mình đúng như lễ.

**2.16 1-4** p=0.693
- 漢 `zh2.16-0003` 生隨旁呆視，美女出寺上輿，生又徘徊其側，輿夫叱不去，鞭之始退。
  - MT: Chàng trai đứng nhìn một cách ngây người bên cạnh; khi cô gái xinh đẹp rời khỏi chùa và lên kiệu, chàng lại tiếp tục đứng lảng vảng bên cạnh. Người kéo kiệu quát mắng nhưng chàng không đi, phải đến khi bị đánh mới rời đi.
- Vi: Cô gái ra khỏi chùa lên kiệu, | **Sinh cứ quanh-quần ở bên,** | **lũ phu khiêng kiệu thét cũng không đi,** | **phải cầm roi đánh mới chịu lui,** | **và nghe thấy cô gái trong kiệu thét hầu tớ rằng:**

**2.16 1-2** p=0.999
- 漢 `zh2.16-0020` 生大笑曰：「卿無嚇我！
  - MT: Người kia cười lớn và nói: “Ngươi đừng cố dọa ta!”
- Vi: **Sinh cười vang lên, nói: “** | **Cô đừng dọa tôi,** | tôi mà sợ chết thì đã chẳng dám vào đây!

**2.19 1-2** p=0.471
- 漢 `zh2.19-0010` 廟神曰：「白龍魚服，困於豫且。
  - MT: Vị thần trong đền nói: “Con rồng trắc mặc y phục cá, đang bị mắc kẹt ở Dự Thảo.”
- Vi: Vị thần kia nói: | “Ban ngày em đi chơi ở trong núi, | bị một tên tiểu-lại nó dọa-nạt nhục-nhã, | tính số đường đi, | thì bây giờ chắc nó ở trong này, | em muốn bắt đề báo thù cho hả dạ” Thần miếu nói: | Sách có câu: | **Bạch long ngư phục,** | **khốn ư Dự-Thư (rồng trắng mặc lốt cá, bị người phường chài là Dự-Thư làm khổ).**

**2.2 1-5** p=0.609
- 漢 `zh2.2-0008` 船主害商分貨，順流而行，十餘日亦抵洞海。
  - MT: Chủ thuyền chiếm lấy phần hàng của thương nhân, rồi tiếp tục đi xuôi dòng; sau hơn mười ngày cũng đến được Động Hải.
- Vi: **Tên chủ thuyền đã giết được X rồi,** | **mới chia nhau các hàng hóa,** | **rồi thuận buồm vượt bề.** | **Hơn mười ngày nữa,** | **tên này cũng đến Đồng-Hới,** | neo thuyền lên bờ, | bỗng trông thấy X, | giật mình hoảng chạy.

**2.22 1-4** p=0.970
- 漢 `zh2.22-0002` 有漁子數人，舟行，因風至一山，草木幽邃。
  - MT: Có vài ngư phủ, đi thuyền; do gió thổi nên họ đến một ngọn núi, nơi có cỏ cây um tùm.
- Vi: **Có mấy người thuyền chài thuyền bị gió bạt đến một hòn núi,** | **cỏ cây sầm uất,** | **âm u,** | **mới rủ nhau níu cây nọ,** | đu dây kia mà lên, | thấy nhiều cỏ thơm hoa quý, | đều là những thứ mắt chưa từng thấy.

**2.6 1-11** p=0.742
- 漢 `zh2.6-0004` 最後見一男子，年十七八，眉目清秀，公視之有貴表，問其名貫，曰：「姓阮名實，雲恬社人也。」
  - MT: Cuối cùng, ngài thấy một chàng trai khoảng mười bảy, mười tám tuổi, khuôn mặt thanh tú. Nhìn thấy vẻ ngoài ấy, ngài đoán anh ta là người quý phái, liền hỏi tên họ. Anh ta đáp: “Họ Nguyễn, tên Thực, người làng Vân Điềm.”
- Vi: Cụ Thượng-Thư chống gậy bắc ghế ra ngồi coi, | hễ thấy ai khiêng vác hay gồng gánh đi qua, | **cụ đều hỏi tên trông sồ mà cho về dận dần.** | **Cuối cùng cụ thấy một chàng trai trẻ,** | **chừng mười bảy mười tám tuổi,** | **mặt mày sáng sủa tươi đẹp.** | **Cụ nhìn thấy có quý tướng,** | **mới hỏi họ tên gì và người làng nào,** | **thì chàng đáp:** | **BÀ LAN-QUẬN-CÔNG Thưa,** | **con tên là Nguyễn Thật,** | **người làng Vân-Điềm.** | **— Điềm "**

**2.6 1-3** p=1.000
- 漢 `zh2.6-0038` 孫室、審、杜並登科甲，簪笏至今不絕，爲北江望族云。
  - MT: Tôn Thất, Thẩm và Đỗ đều đỗ cử nhân, dòng họ của họ từ đó vẫn tiếp tục có người đỗ đạt, được coi là một gia tộc danh giá ở Bắc Giang.
- Vi: Sau con trưởng ông Thật là Nghi 宜 cũng đỗ Tiến-Sĩ, | cha con cùng làm Thượng-Thư với nhau trong Triều, | **cháu là Quai 星 Thầm 審 Đỗ 杜 đều đỗ đại-khoa cả,** | **giòng dõi trâm anh đến giờ vẫn thịnh,** | **thành một họ to nổi tiếng ở vùng Bắc-Giang.**

**2.9 1-3** p=0.332
- 漢 `zh2.9-0003` 乃守節不嫁，孝事公姑父母三十餘年，生事死喪，一一合禮。
  - MT: Bà quyết giữ trinh tiết, không lấy chồng khác, hiếu thảo chăm sóc bố mẹ chồng suốt hơn ba mươi năm; từ việc sinh hoạt hàng ngày đến tang lễ khi qua đời, tất cả đều tuân theo nghi lễ.
- Vi: **Rồi bà thủ tiết không cải-giá,** | **chăm nuôi bố mẹ chồng,** | **bố mẹ mình hơn ba mươi năm,** | mọi việc phụng dưỡng khi sống, | ma chay khi chết, | thầy đều nợp lễ.

## Posterior của bead trên đường MAP

842 bead; ≥ 0.9: **63.7%**, ≥ 0.95: **55.9%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 0 |  |
| [0.10, 0.20) | 2 |  |
| [0.20, 0.30) | 10 | █ |
| [0.30, 0.40) | 28 | ██ |
| [0.40, 0.50) | 38 | ███ |
| [0.50, 0.60) | 55 | ████ |
| [0.60, 0.70) | 53 | ████ |
| [0.70, 0.80) | 56 | ████ |
| [0.80, 0.90) | 64 | █████ |
| [0.90, 0.95) | 65 | █████ |
| [0.95, 0.99) | 139 | ██████████ |
| [0.99, 1.00] | 332 | ████████████████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 535/823 (65.0%), Việt 1637/2718 (60.2%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 1.1 | 21 | 85.7% | 0 |
| 1.2 | 21 | 90.5% | 0 |
| 1.3 | 13 | 84.6% | 0 |
| 1.4 | 16 | 87.5% | 0 |
| 1.5 | 27 | 70.4% | 0 |
| 1.6 | 45 | 66.7% | 1 |
| 1.7 | 50 | 80.0% | 1 |
| 1.8 | 29 | 72.4% | 2 |
| 1.9 | 12 | 100.0% | 0 |
| 1.10 | 30 | 70.0% | 2 |
| 1.11 | 14 | 7.1% | 3 |
| 1.12 | 54 | 14.8% | 12 |
| 1.13 | 62 | 48.4% | 6 |
| 2.1 | 33 | 63.6% | 0 |
| 2.2 | 10 | 50.0% | 0 |
| 2.3 | 20 | 40.0% | 2 |
| 2.4 | 32 | 65.6% | 1 |
| 2.5 | 15 | 73.3% | 0 |
| 2.6 | 39 | 46.2% | 1 |
| 2.7 | 24 | 75.0% | 0 |
| 2.8 | 8 | 100.0% | 0 |
| 2.9 | 19 | 5.3% | 9 |
| 2.10 | 14 | 57.1% | 0 |
| 2.11 | 12 | 100.0% | 0 |
| 2.12 | 29 | 44.8% | 10 |
| 2.13 | 20 | 75.0% | 3 |
| 2.14 | 26 | 76.9% | 0 |
| 2.15 | 35 | 54.3% | 1 |
| 2.16 | 42 | 76.2% | 4 |
| 2.17 | 12 | 83.3% | 0 |
| 2.18 | 9 | 88.9% | 0 |
| 2.19 | 17 | 88.2% | 0 |
| 2.20 | 12 | 100.0% | 0 |
| 2.21 | 8 | 87.5% | 0 |
| 2.22 | 12 | 83.3% | 0 |

## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)

| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |
|---|---|---|---|
| len + shape | 32.3% | 0.430 | 0.667 |
| len + hv + shape | 46.4% | 0.692 | 0.859 |
| len + chrf + hv + shape | 56.1% | 0.694 | 0.900 |
| len + emb + mtemb + shape | 62.8% | 0.917 | 0.980 |
| len + emb + mtemb + chrf + hv + shape | 63.7% | 1.000 | 1.000 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 306)

**1.6 1-3** p=0.780 (emb 0.69, mt 0.76, chrf 0.32, hv 0.03, len_abs 1.23)
- 漢 `zh1.6-0012` 諸門生醵錢製一布衣以贈，先生受而寄諸翁，亦未嘗著也。
  - MT: Các môn đồ góp tiền may một bộ quần áo vải để tặng, thầy nhận lấy rồi gửi cho ông lão, nhưng cũng chẳng bao giờ mặc nó.
- Vi `vi1.6-0039` Lũ học-trò đóng tiền đề may một chiếc áo vải mới biểu thầy,
- Vi `vi1.6-0040` thầy nhận nhưng gửi chủ nhà,
- Vi `vi1.6-0041` không mặc đến.

**1.7 1-3** p=0.826 (emb 0.74, mt 0.87, chrf 0.21, hv 0.00, len_abs 0.57)
- 漢 `zh1.7-0027` 叟曰：「守此可富矣。
  - MT: Ông lão nói: “Giữ lấy thứ này thì sẽ giàu có thôi.”
- Vi `vi1.7-0088` Ông cụ dặn rằng:
- Vi `vi1.7-0089` « Giữ lấy số vàng này,
- Vi `vi1.7-0090` làm giàu được rồi.

**1.8 1-6** p=0.492 (emb 0.66, mt 0.82, chrf 0.44, hv 0.02, len_abs 0.19)
- 漢 `zh1.8-0015` 提斧往視，見一白額虎，俯首搔地，跳躑上下，時以手探喉，開口如箕，涎血流溢。
  - MT: Cầm rìu tiến lại nhìn, thấy một con hổ trán trắng, cúi đầu gãi đất, nhảy lên nhảy xuống, thỉnh thoảng dùng tay sờ cổ, miệng mở to như cái rổ, nước bọt chảy ra liên tục.
- Vi `vi1.8-0047` thì thấy một con hồ trán trắng,
- Vi `vi1.8-0048` lúc thì cúi gầm đầu mà cào đất,
- Vi `vi1.8-0049` lúc thì nhảy lên nhảy xuống,
- Vi `vi1.8-0050` thỉnh thoáng lại lấy tay thò vào họng,
- Vi `vi1.8-0051` miệng há ra như cái sọt,
- Vi `vi1.8-0052` rãi máu chảy lai láng.

**1.10 1-4** p=0.731 (emb 0.56, mt 0.89, chrf 0.35, hv 0.45, len_abs 0.61)
- 漢 `zh1.10-0001` 東山縣陶生，農家子，豐姿俊異。
  - MT: Đông Sơn huyện, người tên là Đào Sinh, xuất thân từ gia đình nông dân, có vẻ ngoài khá ưu tú.
- Vi `vi1.10-0001` Đào Sinh,
- Vi `vi1.10-0002` người huyện Đông-Sơn,
- Vi `vi1.10-0003` là con nhà làm ruộng,
- Vi `vi1.10-0004` mặt mày tuấn tú khác người,

**1.10 1-5** p=0.734 (emb 0.76, mt 0.84, chrf 0.36, hv 0.12, len_abs 0.59)
- 漢 `zh1.10-0002` 父母使之讀書，甚慧，十六七歲，具舉業，家貧不能延師，別村有舉人某設館，生往受業。
  - MT: Cha mẹ bắt cậu học sách; cậu rất thông minh. Ở tuổi mười sáu, mười bảy, cậu đã đỗ các kỳ thi. Nhưng vì nhà nghèo nên không thể thuê thầy dạy. Ở làng khác có một người đỗ cử nhân mở lớp dạy học, cậu liền đến đó để học.
- Vi `vi1.10-0005` cha mẹ cho đi học thông minh lắm.
- Vi `vi1.10-0006` Năm mười sáu tuổi đã đủ lề lối thi cử.
- Vi `vi1.10-0007` Nhà nghèo không đón được thầy dạy.
- Vi `vi1.10-0008` Có ông Cử ở làng bên mở trường dạy học,
- Vi `vi1.10-0009` Sinh đến xin thụ nghiệp.

**1.11 1-2** p=0.695 (emb 0.46, mt 0.45, chrf 0.01, hv 0.00, len_abs 0.28)
- 漢 `zh1.11-0013` 蘭池搔首曰：「余婦人也。」
  - MT: Lan Trì gãi đầu nói: “Ta là phụ nữ mà.”
- Vi `vi1.11-0027` bèn chia gia-sản làm đòi,
- Vi `vi1.11-0028` mỗi con một nửa.

**1.12 1-3** p=0.694 (emb 0.63, mt 0.64, chrf 0.23, hv 0.04, len_abs 0.19)
- 漢 `zh1.12-0005` 客笑曰：「某有金，豈不能自守，何煩店翁留意？」
  - MT: Vị khách cười nói: “Tôi có vàng mà, làm sao lại không thể tự bảo vệ được? Cần gì phải bận tâm nhờ chủ quán lo lắng chứ?”
- Vi `vi1.12-0016` Ở đây kẻ trộm tai-quái lắm,
- Vi `vi1.12-0017` không nên coi thường.
- Vi `vi1.12-0018` Người khách kia cười nói:

**1.12 1-2** p=0.227 (emb 0.55, mt 0.52, chrf 0.15, hv 0.00, len_abs 0.78)
- 漢 `zh1.12-0038` 問之，曰：「已從都督府，以軍功補率隊。」
  - MT: Hỏi người đó, thì nói: “Tôi đã rời khỏi dinh tổng đốc, và được bổ nhiệm làm chỉ huy đội quân nhờ công lao chiến đấu.”
- Vi `vi1.12-0105` Khách nói:
- Vi `vi1.12-0106` “Nghề anh tức là nghề ta lúc thiếu thì đó.

**1.12 1-1** p=0.669 (emb 0.63, mt 0.64, chrf 0.00, hv 0.00, len_abs 0.45)
- 漢 `zh1.12-0045` 是夜相將而去。
  - MT: Đêm ấy, bọn họ cùng nhau lên đường.
- Vi `vi1.12-0125` liền về từ biệt vợ con mà đi theo.

**1.13 0-1** p=0.577
- Vi `vi1.13-0034` khiến khách tài-hoa đạo-đức phải say mê.

**1.13 1-2** p=0.722 (emb 0.68, mt 0.61, chrf 0.12, hv 0.12, len_abs 0.20)
- 漢 `zh1.13-0013` 舉人稱嘆，給食，使與諸生讀。
  - MT: Người đỗ cử nhân thốt lên kinh ngạc, rồi cho mang bài thơ đó ra để các học trò đọc.
- Vi `vi1.13-0043` Ông Cử khen tấm tắc là hay,
- Vi `vi1.13-0044` bèn nuôi cho ăn đề cùng học với các môn sinh.

**1.13 1-4** p=0.700 (emb 0.70, mt 0.83, chrf 0.28, hv 0.20, len_abs 0.41)
- 漢 `zh1.13-0030` 向來不敢唐突，今相别，願得鄉貫姓名，爲後會相尋之地。」
  - MT: Tôi vốn không dám làm điều gì thiếu lễ nghĩa, nay khi chia tay, xin được biết họ tên quê quán của ngài, để sau này có thể tìm đến gặp lại.
- Vi `vi1.13-0104` Từ trước đến giờ tôi sợ đường-đột không dám hỏi.
- Vi `vi1.13-0105` Nay sắp từ biệt nhau,
- Vi `vi1.13-0106` xin Cô cho biết quê quán họ tên,
- Vi `vi1.13-0107` đề sau này biết nơi tìm nhau tái hội”.

**2.1 1-6** p=0.802 (emb 0.63, mt 0.65, chrf 0.19, hv 0.20, len_abs 0.98)
- 漢 `zh2.1-0025` 初，生去家，孑身往高平，依鎮將爲幕客，以善歌見寵。
  - MT: Ban đầu, cô gái rời nhà, một mình đến Gao Ping, làm người hầu cho tướng quân ở đó, và nhờ khả năng ca hát giỏi mà được yêu mến.
- Vi `vi2.1-0092` Hồi trước,
- Vi `vi2.1-0093` lúc Sinh ra đi,
- Vi `vi2.1-0094` trơ trọi một thân lên Cao- Bằng,
- Vi `vi2.1-0095` vào nương nhờ quan Trấn-Tướng làm người giúp việc trong buồng giấy,
- Vi `vi2.1-0096` vì hát hay,
- Vi `vi2.1-0097` được ngài yêu quí.

**2.1 1-4** p=0.567 (emb 0.71, mt 0.74, chrf 0.25, hv 0.14, len_abs 0.86)
- 漢 `zh2.1-0029` 禮畢，翁延坐，生請觀藏石，翁出櫝示之。
  - MT: Sau khi tiến hành nghi lễ, ông già mời người kia ngồi xuống. Người kia xin được xem những tảng đá quý mà ông giấu giữ, ông liền lấy chúng ra cho xem.
- Vi `vi2.1-0109` Làm lễ xong,
- Vi `vi2.1-0110` Ông mời ngồi,
- Vi `vi2.1-0111` Sinh xin cho xem cục đá,
- Vi `vi2.1-0112` Ông đem hộp giở ra cho coi,

**2.1 1-1** p=0.765 (emb 0.72, mt 0.74, chrf 0.14, hv 0.07, len_abs 0.63)
- 漢 `zh2.1-0033` 生遵母命，乃聘焉。
  - MT: Người con trai tuân theo lệnh mẹ, nên đã tổ chức lễ cưới.
- Vi `vi2.1-0123` Sinh nghe lời mẹ cưới cô ấy làm vợ.

**2.3 1-6** p=0.833 (emb 0.67, mt 0.90, chrf 0.33, hv 0.03, len_abs 1.25)
- 漢 `zh2.3-0006` 女初見猴甚怖，老猴携女就牀同坐，餌以山菓，久稍相熟，餓則向猴啼饑。
  - MT: Lần đầu gặp khỉ, cô gái rất sợ hãi. Con khỉ già dẫn cô ngồi cùng trên giường, cho cô ăn trái cây núi. Dần dần hai người quen nhau hơn; khi đói thì cô liền kêu gọi con khỉ cho ăn.
- Vi `vi2.3-0019` Lúc mới thấy con khỉ này,
- Vi `vi2.3-0020` cô sợ lắm.
- Vi `vi2.3-0021` Nó dắt cô lên cùng ngồi trên giường,
- Vi `vi2.3-0022` đưa những quả hái ở núi về cho ăn,
- Vi `vi2.3-0023` lâu dần thành quen nhau,
- Vi `vi2.3-0024` hễ đói thì kêu với nó.

**2.4 1-3** p=0.504 (emb 0.66, mt 0.73, chrf 0.29, hv 0.07, len_abs 0.71)
- 漢 `zh2.4-0017` 老婦無以相贈，圈中猪請一餐。」
  - MT: Bà lão không có gì để tặng, xin dùng một bữa thịt lợn trong chuồng làm quà.
- Vi `vi2.4-0061` Tôi không lấy gì kính tặng Sơn-Quân được,
- Vi `vi2.4-0062` xin dâng con lợn ở trong chuồng,
- Vi `vi2.4-0063` ngài sơi cho!

**2.4 1-1** p=0.746 (emb 0.57, mt 0.80, chrf 0.35, hv 0.00, len_abs 0.37)
- 漢 `zh2.4-0023` 媪令發冢，無所見。
  - MT: Bà bảo đào mộ lên, nhưng chẳng thấy gì cả.
- Vi `vi2.4-0078` mả cháu đấy” Bà cụ sai đào mả lên không thấy gì cả,

**2.6 1-2** p=0.517 (emb 0.61, mt 0.69, chrf 0.34, hv 0.08, len_abs 0.53)
- 漢 `zh2.6-0006` 曰：「小子從塾中讀書歸，始就役。」
  - MT: Nói rằng: “Thằng nhỏ vừa học xong ở trường sách rồi mới đến làm việc.”
- Vi `vi2.6-0023` Thưa, vì con đến trường nghe giảng sách về,
- Vi `vi2.6-0024` rồi mới đến đây lực-dịch.

**2.6 1-5** p=0.363 (emb 0.58, mt 0.60, chrf 0.19, hv 0.08, len_abs 0.01)
- 漢 `zh2.6-0020` 父母喜出望外，家貧不能具禮，公皆爲辦，蠲吉嬪女於阮家。
  - MT: Cha mẹ vô cùng mừng rỡ. Vì nhà nghèo không thể chuẩn bị lễ vật, ông đã lo liệu tất cả mọi thứ, đồng thời miễn trừ việc nộp tiền cưới cho con gái mình cho gia đình họ阮.
- Vi `vi2.6-0079` nhưng nhà nghèo,
- Vi `vi2.6-0080` không sao lo được đủ lễ cưới,
- Vi `vi2.6-0081` cụ Thượng đều sắm sửa cho cả;
- Vi `vi2.6-0082` rồi kén ngày tốt đưa phu-nhân về làm dâu nhà họ Nguyễn,
- Vi `vi2.6-0083` Cụ khuyên phu-nhân rằng:

**2.7 1-3** p=0.362 (emb 0.69, mt 0.81, chrf 0.13, hv 0.00, len_abs 1.87)
- 漢 `zh2.7-0002` 少頴異，有膽氣，讀書數行俱下。
  - MT: Từ nhỏ đã có vẻ ngoài khác biệt, dũng cảm, đọc sách vài dòng là thuộc lòng.
- Vi `vi2.7-0003` lúc bé đã sớm thông minh khác người,
- Vi `vi2.7-0004` xem sách đưa mắt một lượt được những mấy dòng.
- Vi `vi2.7-0005` Ông lại là người có can-dảm.

**2.9 1-5** p=0.691 (emb 0.68, mt 0.72, chrf 0.48, hv 0.02, len_abs 1.25)
- 漢 `zh2.9-0002` 阮生没時，婦年十九，無所出，公姑父母俱在，婦哭曰：「死非難事，但兩邊父母，晨昏誰依？」
  - MT: Khi Nguyễn Sinh mất, người vợ mới mười chín tuổi, chưa có con cái. Cha mẹ chồng và cha mẹ vợ đều còn sống. Người phụ nữ khóc và nói: “Chết không phải là chuyện khó, nhưng cha mẹ ở hai bên, lúc sáng lúc tối ai sẽ chăm sóc họ?”
- Vi `vi2.9-0003` bà mới mười chín tuổi,
- Vi `vi2.9-0004` không có con,
- Vi `vi2.9-0005` và hai bên cha mẹ đều còn cả.
- Vi `vi2.9-0006` Bà khóc nói:
- Vi `vi2.9-0007` “chết dễ lắm,

**2.10 1-5** p=0.269 (emb 0.60, mt 0.66, chrf 0.29, hv 0.26, len_abs 1.60)
- 漢 `zh2.10-0006` 生顧見一人，袍笏而出，審之，亡友高生也。
  - MT: Sinh nhìn thấy một người mặc áo choàng, cầm quyền trượng bước ra; nhìn kỹ mới biết đó chính là bạn cũ Gao Sheng.
- Vi `vi2.10-0020` Ông ngó lại thấy một người mặc áo bào cầm hốt đi ra,
- Vi `vi2.10-0021` nhìn rõ thì ra bạn cũ đã mất rồi là Cao-Sinh.
- Vi `vi2.10-0022` Ông lại gần hỏi bước may rủi trên đường công danh sau này của mình ra sao,
- Vi `vi2.10-0023` thì Cao-Sinh nói:
- Vi `vi2.10-0024` Tôi biết,

**2.10 1-2** p=0.872 (emb 0.69, mt 0.76, chrf 0.17, hv 0.13, len_abs 0.26)
- 漢 `zh2.10-0009` 謂生曰：「牢記勿洩。」
  - MT: Nói với học trò rằng: “Hãy ghi nhớ kỹ và đừng tiết lộ.”
- Vi `vi2.10-0047` Và dặn ông:
- Vi `vi2.10-0048` Nhớ cho kỹ hai câu này và không được tiết lộ.

**2.12 1-3** p=0.769 (emb 0.72, mt 0.77, chrf 0.31, hv 0.23, len_abs 1.13)
- 漢 `zh2.12-0004` 公常曰：「此女才色，何家大福力方能對！」
  - MT: Ngài thường nói: “Cô gái này vừa tài giỏi vừa xinh đẹp, phải là gia đình có phúc lớn mới sánh kịp!”
- Vi `vi2.12-0015` Cụ tôi thường nói:
- Vi `vi2.12-0016` Cô này tài sắc được cả,
- Vi `vi2.12-0017` nhà nào có phúc đức lắm mới xứng đáng.

**2.12 1-2** p=0.799 (emb 0.55, mt 0.63, chrf 0.16, hv 0.00, len_abs 0.23)
- 漢 `zh2.12-0017` 公爲嘆息，命家人炤顧。
  - MT: Ngài thở dài, ra lệnh cho người nhà quan sát xem.
- Vi `vi2.12-0065` Cụ tôi cũng thở-than,
- Vi `vi2.12-0066` cám cảnh cho cô ta,

**2.13 1-2** p=0.826 (emb 0.66, mt 0.72, chrf 0.24, hv 0.58, len_abs 2.05)
- 漢 `zh2.13-0001` 王府大祭，各鎮並獻山獸。
  - MT: Lễ tế lớn của hoàng gia, các thị trấn cũng dâng lên những con thú rừng làm lễ vật.
- Vi `vi2.13-0001` Có cuộc tế lễ to ở trong Vương-Phủ.
- Vi `vi2.13-0002` Các Trấn đều phải dâng thú rừng về đề sửa lễ.

**2.15 1-3** p=0.566 (emb 0.77, mt 0.82, chrf 0.40, hv 0.00, len_abs 1.13)
- 漢 `zh2.15-0004` 父母兄弟不敢近，乃構小茅屋於村外路旁以居女，給以衣食。
  - MT: Cha mẹ và anh em không dám lại gần, bèn dựng một túp lều nhỏ bên lề đường ngoài làng để cô gái ở, đồng thời cung cấp quần áo và thức ăn cho cô.
- Vi `vi2.15-0010` Cha mẹ anh em không dám ở gần,
- Vi `vi2.15-0011` mới làm một cái nhà tranh ở dia đường ngoài làng cho cô ở,
- Vi `vi2.15-0012` và cho cơm ăn áo mặc tử-tế.

**2.15 1-1** p=0.708 (emb 0.64, mt 0.72, chrf 0.29, hv 0.13, len_abs 0.66)
- 漢 `zh2.15-0025` 醒則君卷在焉。
  - MT: Khi tỉnh dậy, quyển sách của ngài vẫn ở đó.
- Vi `vi2.15-0079` Tôi bừng tỉnh dậy thì thấy quyền của ông ở đó,

**2.17 1-2** p=0.550 (emb 0.69, mt 0.79, chrf 0.37, hv 0.27, len_abs 0.90)
- 漢 `zh2.17-0007` 及入場，賦題果如所夢。
  - MT: Khi bước vào, đề bài quả nhiên y hệt như trong mộng.
- Vi `vi2.17-0020` Hôm vào thi,
- Vi `vi2.17-0021` đầu bài phú đúng như trong mộng,

<!-- notes: everything below this line is kept when the report is regenerated -->
