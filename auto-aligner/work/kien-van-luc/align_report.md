# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 334 | 2650 |
| 2 | 116 | 829 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` +1.95, `len_abs` -4.03, `emb` +0.22, `emb_m` +1.25, `mt` -0.52, `mt_m` +0.96, `chrf` +0.32, `chrf_m` +0.26, `hv` +0.38, `hv_m` -0.17, `hv_mass` +0.41, `ent_hit` +0.70, `ent_miss` -0.77, `num_hit` +0.17, `num_miss` -0.29, `cut_mid` -2.09, `a_gt1` +0.00, `t11` +0.38, `t12` +0.09, `t13` +0.00, `t14` -0.60, `t15` -0.25, `t16` -0.01, `t17` +0.13, `t18` +0.26, `t19` +0.00, `t110` +0.00, `t111` +0.00, `t112` +0.00, `t21` +0.00, `t22` +0.00, `t23` +0.00, `t24` +0.00, `t25` +0.00, `t26` +0.00, `t27` +0.00, `t28` +0.00, `t29` +0.00, `t210` +0.00, `t211` +0.00, `t212` +0.00, `t31` +0.00, `t32` +0.00, `t33` +0.00, `t34` +0.00, `t35` +0.00, `t36` +0.00, `t37` +0.00, `t38` +0.00, `t39` +0.00, `t310` +0.00, `t311` +0.00, `t312` +0.00, bias -3.87

Prior Hán-first cố định (cộng vào logit, đơn vị thô): `a_gt1` -3.00, `cut_mid` +1.50 — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).

## Kiểu bead (đường MAP)

Hàng = câu Hán (a) × vế Việt (b).

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-3 | 192 | 22.8% | 0.840 |
| 1-2 | 177 | 21.0% | 0.856 |
| 1-1 | 117 | 13.9% | 0.890 |
| 1-4 | 69 | 8.2% | 0.809 |
| 1-8 | 68 | 8.1% | 0.723 |
| 1-5 | 68 | 8.1% | 0.843 |
| 1-6 | 56 | 6.6% | 0.748 |
| 1-7 | 45 | 5.3% | 0.704 |
| 1-0 | 31 | 3.7% | 0.566 |
| 0-1 | 20 | 2.4% | 0.561 |

## Tách thêm ở ；

Hàng có câu Hán chứa ； bên trong: 12; thử tách (1 câu Hán, ≥ 2 vế Việt): 11; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): **5**.

## Đảo thứ tự (swap) và Việt thừa (đề xuất 5)

Liên kết phi đơn điệu tách khỏi DP: **0** (hàng 1-0 của câu Hán + hàng 0-1 của vế Việt, `tag: swap`). Vùng 校勘記 "bản Việt dài hơn": 0; hàng 0-1 gắn `vi_extra`: 0.


## Cắt giữa câu Việt

329/812 hàng có Việt (40.5%) bắt đầu hoặc kết thúc giữa một câu Việt (ở dấu phẩy / chấm phẩy / hai chấm).

### 20 ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng

**2.6 0-1** p=0.679
- Vi: **Cuối cùng cụ thấy một chàng trai trẻ,** | chừng mười bảy mười tám tuổi, | mặt mày sáng sủa tươi đẹp.

**1.12 1-1** p=0.565
- 漢 `zh1.12-0024` 偷出見門大開，遂奔逐。
  - MT: Lén ra ngoài thì thấy cửa mở toang, liền vội vàng đuổi theo.
- Vi: Câu này bản chữ Hán là : | Thâu tác thử tẩu trạng (tên trộm giả làm chuột chạy), | như thế thì nghĩa không đúng, | vì trên đã giả làm mèo nhá chuột, | làm mèo cào vào chân khách cho khách vừa bực vừa ghê, | **thì làm gì còn « chuột chạy » được nữa.**

**1.13 1-3** p=0.700
- 漢 `zh1.13-0006` 好衣美味，私其所生，公則藍縷鮮温飽，父亦不能庇。
  - MT: Quần áo đẹp, thức ăn ngon đều dành cho kẻ sinh ra mình; còn người con trai thì chỉ có quần áo vải xanh, ăn uống qua loa, thậm chí cha cũng không thể bảo vệ được.
- Vi: Năm mười sáu tuổi đã bắt đi cày, | mà còn ép làm một cách rất cay-nghiệt khắc khổ, | **miếng ngon áo đẹp dành riêng cho con đẻ;** | **còn ông thì ăn mặc rách rưới ít khi no ấm,** | **cha không bênh vực được.**

**1.13 1-1** p=0.912
- 漢 `zh1.13-0010` 曰：「知。」
  - MT: Đáp rằng: “Biết.”
- Vi: Ông Cử nghe truyện, | biết là ông đã đi học, | mới hỏi có biết làm thơ không, | **ông thưa rằng có.**

**1.13 1-3** p=0.792
- 漢 `zh1.13-0024` 妓正色拒之，曰：「妾若淫蕩，天下豈少美男子？
  - MT: Cô gái mại dâm từ chối một cách nghiêm túc, nói rằng: “Nếu ta là kẻ dâm đãng, thì trên đời này làm sao lại thiếu những chàng trai đẹp?”
- Vi: **“Nếu tôi ham đường nguyệt-hoa,** | **thì thiên hạ thiếu gì trai đẹp để bảnh bao!** | **Tôi biết phận tôi là con nhà hát xướng,** | đâu đáng sánh duyên đôi lứa với cậu.

**1.5 1-8** p=0.946
- 漢 `zh1.5-0002` 性儻倜不羈，尤喜詼諧，常肄於國學，連居優項，頗自得。
  - MT: Tính cách phóng khoáng, tự tại, đặc biệt thích sự hài hước. Thường theo học các môn văn học truyền thống, liên tục đạt thành tích xuất sắc và rất tự hào về bản thân.
- Vi: Nguyễn-Quỳnh là người làng Bột-Thượng huyện Hoàng-Hóa, | năm 20 tuổi đã đậu Hương-cống, | nức tiếng hay chữ, | **tính phóng túng khác người,** | **không câu nệ lễ phép,** | **nhất là thích bỡn cợt khội hài,** | **thường tập văn ở trường Quốc-Học,** | **luôn luôn được liệt vào ưu hạng,** | **vẫn lấy thế làm tự đắc lắm.** | **Một hôm kỳ sát hạch đầu tháng,** | **làm văn ở trên thềm trường,** | có một người học trò trẻ tuổi, | vẻ mặt tuấn tú lạ lùng cầm bút hơi nghĩ qua rồi viết luôn mấy tờ thao thao không hết chữ, | mới non trưa đã xong quyền rồi.

**1.6 1-5** p=0.996
- 漢 `zh1.6-0039` 攬竹杖騰空而去，瞬息及地，已在村外，抵家訪之，已二年矣。
  - MT: Cầm chiếc gậy tre bay lên không trung, chốc lát đã chạm đất, đã ở ngoài làng rồi. Đến nhà thăm thì đã hai năm trôi qua.
- Vi: **Nguyễn vừa cầm cưỡi lên thì gậy bay lên trời mà đi,** | **một thoáng đã đến đất,** | **mở mắt ra thì thấy ở ngay bên làng mình.** | **Về đến nhà,** | **hỏi ra thì đã đi được hai năm rồi,** | nhìn đến chiếc gậy tre bỗng không thấy đâu nữa.

**1.8 1-5** p=0.278
- 漢 `zh1.8-0014` 諒江樵某，於山麓劈柴，遠望前山凹處，草木震動不止。
  - MT: Người thợ chặt củi tên Lương Giang, khi đang chặt củi dưới chân núi, nhìn về phía khe núi phía trước thì thấy cỏ cây rung động không ngừng.
- Vi: **II** | **Người tiều phu X ở phủ Lạng-giang,** | **một hôm đốn củi ở rừng sườn núi,** | **trông xa thấy ở chỗ trũng trái núi trước mặt,** | **cỏ cây rung động mãi,** | mới vác búa sang xem, | thì thấy một con hồ trán trắng, | lúc thì cúi gầm đầu mà cào đất, | lúc thì nhảy lên nhảy xuống, | thỉnh thoáng lại lấy tay thò vào họng, | miệng há ra như cái sọt, | rãi máu chảy lai láng.

**2.1 1-1** p=1.000
- 漢 `zh2.1-0008` 母乃以幣贄，凂鄰媪先容於陳翁。
  - MT: Mẹ liền dùng của cải làm lễ vật, nhờ bà hàng xóm giới thiệu trước với ông Trần.
- Vi: **Mẹ mới đi sắm đồ chạm mặt và nhờ bà hàng xóm đi ướm trước với phú ông,** | nhưng ông không gả.

**2.12 1-2** p=0.433
- 漢 `zh2.12-0009` 公叩其姓名，則蓮湖郡君之女也。
  - MT: Ngài hỏi tên cô ấy, thì biết đó chính là con gái của quận chúa Liên Hồ.
- Vi: Hoa, Đình nguyên khoa Mậu Tuất, | làm đến Lại Bộ Thượng Thư, | **phong Quận công.** | **(2) Liên Hồ đây có lẽ là Hờ Kim Liên bây giờ.**

**2.12 1-3** p=0.095
- 漢 `zh2.12-0013` 弁戍諒山，五年前没於戍所，遺一孤女，年餘更殤。
  - MT: Biện thủ ở núi Lượng Sơn, năm năm trước mất tại chỗ thủ tiễu, để lại một cô con gái mồ côi; hơn một năm sau thì cô bé cũng qua đời.
- Vi: “Cha con mất rồi, | **anh con hư hỏng, chè-rượu, đầu-đĩ, cờ-bạc,** | **chưa hết trở,** | **cơ-nghiệp đã tan tành hết sạch.**

**2.13 1-3** p=0.940
- 漢 `zh2.13-0009` 惟某一家仰活於某，君不見饒，當納命。』
  - MT: Chỉ có một mình tôi phụ thuộc vào ngài để sống; nếu ngài không tha cho tôi, thì tôi đành phải giao mạng mình thôi.
- Vi: Tôi không biết làm thế nào, | đành ngó xuống, | cất đầu lên lễ, nói: | CON HỒ NHÂN ĐỨC “Tôi một mình ở nơi đất khách, | tính mạng treo ở trước miệng ông, | duy cả nhà tôi, | **chỉ trông vào mình tôi đề có miếng ăn.** | **Nếu ông không tha,** | **thì tôi xin lộp mạng”.**

**2.14 1-2** p=0.946
- 漢 `zh2.14-0003` 四十外仍遲鈍，而從學不已。
  - MT: Hơn bốn mươi tuổi vẫn còn chậm hiểu, nhưng vẫn không ngừng học hỏi.
- Vi: **Năm ngoài bốn mươi tuổi vẫn một mực trì độn,** | **nhưng vẫn theo học mãi,** | thày thương lắm.

**2.15 1-5** p=0.781
- 漢 `zh2.15-0015` 某喜出望外，輿馬赴京，重過女屋，至則茅屋無人，旁有新冢。
  - MT: Một người vô cùng mừng rỡ, lên đường đến kinh đô bằng xe ngựa, quay trở lại ngôi nhà cũ của mình. Khi đến nơi, thấy ngôi nhà tranh đã không còn ai, bên cạnh là một ngôi mộ mới.
- Vi: Mười ngày sau, | người hầu tớ chạy về báo tin đỗ, | **ông mừng rỡ lạ lùng,** | **sắm sửa xe ngựa về Kinh,** | **lại đi lối qua nhà cô gái,** | **thì thấy nhà bỏ không,** | **bên cạnh có cái mả mới,** | ông kinh ngạc lắm hỏi người làng đó, | thì họ nói đó là mồ cô gái hủi ở làng này mới chết, | và kề rõ can-có làm sao mà chết.

**2.17 1-7** p=0.640
- 漢 `zh2.17-0008` 二生大喜，以爲必獲高選，歸房擬抄，全然不記，相呼問，皆不記，勉做完卷。
  - MT: Hai học trò vô cùng mừng rỡ, nghĩ rằng chắc chắn sẽ đạt điểm cao. Về phòng, họ bắt đầu sao chép đề thi nhưng lại hoàn toàn không nhớ gì cả. Họ gọi nhau hỏi thì cũng chẳng ai nhớ được, cuối cùng mới miễn cưỡng hoàn thành bài làm.
- Vi: Hôm vào thi, | đầu bài phú đúng như trong mộng, | **hai ông mừng lắm,** | **tưởng thế nào cũng đỗ cao,** | **về lều định chép ra,** | **thì chẳng nhớ chữ nào nữa,** | **gọi nhỏ hỏi nhau,** | **thì đều quên cả,** | **đành cố làm cho xong quyền.**

**2.19 1-5** p=0.993
- 漢 `zh2.19-0002` 一屬吏負牒勾訟人，行山中，遇一蛇當徑而卧，大如桶。
  - MT: Một viên chức mang theo giấy tờ để xử lý các vụ kiện, đang đi trên núi thì gặp một con rắn nằm ngang đường, to bằng cái thùng.
- Vi: Năm Giáp Thân đời vua Cảnh-Hưng, | ông ngoại tôi là cụ Trần-Công, | làm Hiệp-Trấn tỉnh Thanh-Hóa, | **một viên thuộc lại ma:** | **g giấy Tòa đi bắt người bị kiện.** | **Khi đi trong hẻm núi,** | **gặp mộc con rắn to bằng cái xà nhà,** | **nằm chắn ngang lối đi.**

**2.20 1-4** p=0.953
- 漢 `zh2.20-0010` 十餘年，以軍功官鎮守，兼管數道。
  - MT: Hơn mười năm, nhờ công lao quân sự mà được bổ nhiệm làm quan cai quản nhiều vùng lãnh thổ.
- Vi: **Hơn mười năm nữa,** | **vì có quân công to,** | **được giữ chức Trấn-thủ,** | **kiêm quản những mấy đạo,** | có 2 con trai đều đeo ấn tướng-quân.

**2.4 1-7** p=0.939
- 漢 `zh2.4-0014` 兒曰：「日暮，父獨携上山，坐樹下，久待父不至，懼而哭，見一猫大如牛，携來置此而去，不知是婆家也。」
  - MT: Đứa trẻ nói: “Khi mặt trời lặn, cha tôi một mình mang tôi lên núi, ngồi dưới gốc cây. Chờ mãi mà cha không về, tôi sợ hãi nên khóc. Rồi tôi thấy một con mèo to bằng con bò, nó ôm tôi đến đây rồi bỏ đi; tôi không biết đây có phải là nhà mẹ đẻ hay không.”
- Vi: Thằng bé nói: | Chiều hôm qua, | **bố cháu mang cháu lên núi,** | **rồi đề cháu ngồi một mình dưới gốc cây.** | **Cháu đợi mãi không thấy bố cháu trở lại,** | **sợ quá khóc mãi,** | **bỗng thấy một con mèo to bằng con trâu,** | **đến ôm cháu mang lại đây rồi bỏ đi,** | **cháu không biết đây là nhà bà!**

**2.6 1-3** p=0.801
- 漢 `zh2.6-0030` 公愈加愛重，戒諸女曰：「眼前貴富，何足輕重？
  - MT: Chúa ngày càng yêu quý bà hơn, răn các cô gái rằng: “Sự giàu sang trước mắt này, có gì đáng để coi trọng chứ?”
- Vi: Phu-nhân lại càng giữ kẽ không dám ngồi cùng các chị, | Cụ Thượng thấy thế càng thêm yêu quý, | **thường răn các con rằng:** | **Cái nghèo hay giàu ở trước mắt bây giờ,** | **đâu đủ làm cho ta bên khinh bên trọng.**

**2.7 1-8** p=0.590
- 漢 `zh2.7-0024` 弘定間，有廷莪之變，車駕回清華，杜公諫不納，進發時，爲軍士所殺。
  - MT: Vào thời Hồng Định, xảy ra sự biến ở Đình Nga, hoàng đế phải rút về Thanh Hoa. Ông Du khuyên can nhưng không được chấp nhận; khi lên đường, ông bị binh sĩ giết hại.
- Vi: **(5) Về cái chết của Ông Uông cũng mỗi chỗ nói một khác:** | **bài này thì nói:** | **bị quân sĩ giết.** | **Đăng-Khoa Lục thì nói:** | **Vì không theo Vua vào Thanh Hoa bị giết,** | **Quốc Sử Tục Biên thì nói:** | **Bị quân khỏi loạn giết (vì loạn-binh sở sát) Tóm lại,** | **chắc là do mật-lệnh của Trịnh.Tùng sai giết Ông Uông,** | vì bấy giờ Tùng đương thù ghét bọn hàng.thần nhà Mạc nổi loạn, | lại ngờ Ông muốn giữ Vua Lê ở Bắc để dễ thông với bọn kia.

## Posterior của bead trên đường MAP

843 bead; ≥ 0.9: **54.1%**, ≥ 0.95: **45.9%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 4 |  |
| [0.10, 0.20) | 17 | █ |
| [0.20, 0.30) | 18 | █ |
| [0.30, 0.40) | 31 | ██ |
| [0.40, 0.50) | 43 | ███ |
| [0.50, 0.60) | 54 | ████ |
| [0.60, 0.70) | 69 | █████ |
| [0.70, 0.80) | 72 | █████ |
| [0.80, 0.90) | 79 | ██████ |
| [0.90, 0.95) | 69 | █████ |
| [0.95, 0.99) | 125 | █████████ |
| [0.99, 1.00] | 262 | ███████████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 455/823 (55.3%), Việt 1410/2878 (49.0%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 1.1 | 22 | 77.3% | 1 |
| 1.2 | 21 | 85.7% | 0 |
| 1.3 | 13 | 69.2% | 0 |
| 1.4 | 16 | 75.0% | 0 |
| 1.5 | 27 | 70.4% | 0 |
| 1.6 | 44 | 70.5% | 0 |
| 1.7 | 49 | 65.3% | 0 |
| 1.8 | 28 | 71.4% | 1 |
| 1.9 | 13 | 69.2% | 1 |
| 1.10 | 32 | 56.2% | 3 |
| 1.11 | 13 | 0.0% | 3 |
| 1.12 | 55 | 45.5% | 8 |
| 1.13 | 59 | 52.5% | 3 |
| 2.1 | 33 | 51.5% | 0 |
| 2.2 | 10 | 60.0% | 0 |
| 2.3 | 20 | 50.0% | 2 |
| 2.4 | 31 | 54.8% | 0 |
| 2.5 | 17 | 35.3% | 2 |
| 2.6 | 39 | 46.2% | 2 |
| 2.7 | 26 | 15.4% | 3 |
| 2.8 | 8 | 75.0% | 0 |
| 2.9 | 19 | 10.5% | 8 |
| 2.10 | 15 | 40.0% | 1 |
| 2.11 | 14 | 42.9% | 2 |
| 2.12 | 26 | 19.2% | 4 |
| 2.13 | 20 | 95.0% | 3 |
| 2.14 | 26 | 11.5% | 1 |
| 2.15 | 34 | 52.9% | 0 |
| 2.16 | 42 | 59.5% | 2 |
| 2.17 | 12 | 58.3% | 0 |
| 2.18 | 9 | 100.0% | 0 |
| 2.19 | 18 | 61.1% | 1 |
| 2.20 | 12 | 100.0% | 0 |
| 2.21 | 8 | 0.0% | 0 |
| 2.22 | 12 | 66.7% | 0 |

## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)

| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |
|---|---|---|---|
| len + shape | 2.3% | 0.236 | 0.530 |
| len + hv + shape | 10.5% | 0.508 | 0.817 |
| len + chrf + hv + shape | 35.9% | 0.709 | 0.877 |
| len + emb + mtemb + shape | 50.5% | 0.775 | 0.899 |
| len + emb + mtemb + chrf + hv + shape | 54.1% | 1.000 | 1.000 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 387)

**1.5 1-7** p=0.797 (emb 0.64, mt 0.68, chrf 0.17, hv 0.25, len_abs 1.18)
- 漢 `zh1.5-0013` 曰：「久聞大名，欲唱素陽，恐涉唐突，試一揮灑，求伯樂之顧耳。」
  - MT: Nói rằng: “Tôi đã nghe danh tiếng của ngài từ lâu, muốn sáng tác thơ ca nhưng sợ sẽ làm phiền ngài. Vì vậy tôi chỉ cố gắng thử sức một chút, hy vọng có được sự quan tâm từ ngài.”
- Vi `vi1.5-0064` Đáp:
- Vi `vi1.5-0065` “Tôi nghe tiếng Ông hay chữ đã lâu,
- Vi `vi1.5-0066` vẫn muốn đến làm thơ xướng họa cùng Ông,
- Vi `vi1.5-0067` nhưng e đường đột.
- Vi `vi1.5-0068` Hôm ấy nhân tiện kỳ văn,
- Vi `vi1.5-0069` đến thử múa bút một phen,
- Vi `vi1.5-0070` đề mong được mắt Bá.Nhạc đoái ngó đến thôi.

**1.7 1-4** p=0.700 (emb 0.63, mt 0.78, chrf 0.30, hv 0.37, len_abs 1.89)
- 漢 `zh1.7-0002` 兄甲貪吝不悌，嫂亦惡悍。
  - MT: Anh trai tham lam, không biết hiếu thảo; chị dâu cũng hung dữ, độc ác.
- Vi `vi1.7-0004` Anh tên là Giáp,
- Vi `vi1.7-0005` tính tham lam biền lận,
- Vi `vi1.7-0006` không có lòng yêu quí em,
- Vi `vi1.7-0007` người chị dâu cũng bạc ác dữ tợn lắm.

**1.7 1-1** p=0.577 (emb 0.66, mt 0.69, chrf 0.24, hv 0.20, len_abs 1.36)
- 漢 `zh1.7-0031` 歲三四往，盡金之半，得錢巨萬矣。
  - MT: Ba bốn năm trôi qua, tiền trong túi đã hết một nửa, nhưng anh ta lại kiếm được một số tiền vô cùng lớn.
- Vi `vi1.7-0103` Mới bán hết nửa số vàng đã được số tiền hàng ức vạn.

**1.7 1-8** p=0.695 (emb 0.55, mt 0.73, chrf 0.38, hv 0.06, len_abs 1.73)
- 漢 `zh1.7-0038` 歲餘，自外歸，適一翁黃冠敝袍，俯僂而過，甲夫婦争挽入室，迫之上坐，不暇問所從來，殺雞爲黍，斫魚調鱠，給奉甚厚。
  - MT: Hơn một năm sau, khi trở về từ bên ngoài, tình cờ có một ông lão đội mũ vàng, mặc áo cũ kỹ, cúi người đi qua. Vợ chồng A vội vàng kéo ông vào nhà, bắt ông ngồi xuống; chẳng kịp hỏi ông đến từ đâu, họ liền giết gà nấu cơm, làm cá chế biến món ăn, chiêu đãi ông rất hậu hĩnh.
- Vi `vi1.7-0129` Hơn một năm sau,
- Vi `vi1.7-0130` một hôm hai vợ chồng Giáp đi đâu về,
- Vi `vi1.7-0131` vừa hay gặp một ông cụ đầu đội mũ vàng,
- Vi `vi1.7-0132` mình khoác áo rách,
- Vi `vi1.7-0133` lủ khủi đi qua.
- Vi `vi1.7-0134` Vợ chồng thi nhau mời kéo vào nhà,
- Vi `vi1.7-0135` bắt ngồi lên ghế sang nhất,
- Vi `vi1.7-0136` không kịp hỏi là ở đâu lại,

**1.10 1-8** p=0.848 (emb 0.61, mt 0.69, chrf 0.23, hv 0.06, len_abs 0.19)
- 漢 `zh1.10-0008` 生固請，語漸狎，女曰：「君讀書佳士，妾亦閨女知禮者，君如不棄，盍委媒求之妾父母？
  - MT: Anh nhất quyết mời, lời nói ngày càng thân mật, nàng nói: “Anh là người hiền tài am hiểu sách vở, còn tôi cũng là cô gái biết giữ phép tắc. Nếu anh không từ bỏ, sao không nhờ người mai mối để gặp cha mẹ tôi?”
- Vi `vi1.10-0033` Sinh cố nài,
- Vi `vi1.10-0034` nói ra giọng lả-lơi.
- Vi `vi1.10-0035` Nàng bảo rằng:
- Vi `vi1.10-0036` “Thầy là người học trò đứng đắn.
- Vi `vi1.10-0037` Tôi cũng là con nhà khá,
- Vi `vi1.10-0038` biết lễ nghĩa.
- Vi `vi1.10-0039` Nếu thầy có lòng yêu quý tôi,
- Vi `vi1.10-0040` thì xin cho mỗi lái đến nói với thầy mẹ tôi.

**1.10 1-3** p=0.604 (emb 0.61, mt 0.72, chrf 0.38, hv 0.00, len_abs 0.10)
- 漢 `zh1.10-0014` 至村外，見一男子，赭衣荷笠而秉耒，一婦饁於田畔，近之則女也。
  - MT: Đến ngoại ô làng, thấy một người đàn ông mặc áo màu nâu, đội mũ rơm và cầm cuốc cày; bên cạnh đó có một người phụ nữ đang làm việc bên ruộng, khi tiến lại gần mới biết đó chính là cô gái kia.
- Vi `vi1.10-0058` thấy một người con trai mặc áo đỏ đội nón màu lá sen mà cày ruộng,
- Vi `vi1.10-0059` một người đàn bà đưa cơm đứng ở đầu bờ.
- Vi `vi1.10-0060` Sinh lại gần thì chính là cô gái nọ.

**1.12 1-0** p=0.517
- 漢 `zh1.12-0042` 適歲歉米貴，人無傭者，家中衣服器物鐺釜典質都盡。
  - MT: Vào năm mùa màng kém, giá gạo tăng cao, không ai muốn thuê người làm việc; toàn bộ quần áo, đồ dùng trong nhà cùng nồi niêu chảo đều phải thế chấp hết.

**1.13 1-3** p=0.757 (emb 0.62, mt 0.73, chrf 0.46, hv 0.16, len_abs 0.42)
- 漢 `zh1.13-0009` 舉人問：「知學能作詩否？」
  - MT: Người có bằng cử nhân hỏi: “Có biết học và làm thơ không?”
- Vi `vi1.13-0023` Ông Cử nghe truyện,
- Vi `vi1.13-0024` biết là ông đã đi học,
- Vi `vi1.13-0025` mới hỏi có biết làm thơ không,

**1.13 1-5** p=0.758 (emb 0.49, mt 0.45, chrf 0.06, hv 0.00, len_abs 3.49)
- 漢 `zh1.13-0013` 舉人稱嘆，給食，使與諸生讀。
  - MT: Người đỗ cử nhân thốt lên kinh ngạc, rồi cho mang bài thơ đó ra để các học trò đọc.
- Vi `vi1.13-0035` khiến khách tài-hoa đạo-đức phải say mê.
- Vi `vi1.13-0036` Câu trên:
- Vi `vi1.13-0037` tuy chưa đón được ông ra giúp nước như Lưu-Huyền-Đức ba lần đến đón,
- Vi `vi1.13-0038` làm Khổng-Minh phải trở dậy.
- Vi `vi1.13-0039` Câu dưới:

**1.13 1-2** p=0.545 (emb 0.59, mt 0.73, chrf 0.34, hv 0.10, len_abs 1.72)
- 漢 `zh1.13-0027` 年餘，公束裝歸，將應秋試。
  - MT: Hơn một năm sau, ngài thu dọn hành trang trở về để chuẩn bị cho kỳ thi mùa thu.
- Vi `vi1.13-0094` Được hơn một năm,
- Vi `vi1.13-0095` Ông thu xếp về,

**2.1 1-8** p=0.411 (emb 0.72, mt 0.78, chrf 0.31, hv 0.20, len_abs 0.73)
- 漢 `zh2.1-0021` 臨終囑父曰：「兒胸中必有異物，沒後願以火葬而驗之。」
  - MT: Trước lúc qua đời, cô dặn cha rằng: “Trong ngực con chắc chắn có vật lạ, sau khi con mất, xin hãy hỏa táng để kiểm tra.”
- Vi `vi2.1-0071` Lúc sắp tắt nghi,
- Vi `vi2.1-0072` dặn lại cha rằng:
- Vi `vi2.1-0073` Trong bụng con tất có vật gì lạ,
- Vi `vi2.1-0074` sau khi con chết,
- Vi `vi2.1-0075` nên hỏa táng mà xem nó thế nào.
- Vi `vi2.1-0076` Cha y lời,
- Vi `vi2.1-0077` khi lửa tắt rồi,
- Vi `vi2.1-0078` bởi đống tro than,

**2.1 1-4** p=0.677 (emb 0.69, mt 0.73, chrf 0.22, hv 0.06, len_abs 0.09)
- 漢 `zh2.1-0024` 翁追憶前事，始疑女爲生而死，悔不及，乃櫝而藏石於女牀上。
  - MT: Ông nhớ lại chuyện xưa, bắt đầu nghi ngờ rằng cô gái đã chết vì mang thai. Hối hận không kịp, ông liền đặt tảng đá vào trên giường của cô.
- Vi `vi2.1-0088` Phú Ông nghĩ nhớ lại việc trước,
- Vi `vi2.1-0089` mới ngờ con gái vì tương tự chàng kia mà chết,
- Vi `vi2.1-0090` nhưng hối không kịp nữa,
- Vi `vi2.1-0091` bèn cất khối ấy vào hộp gỗ mà đề trên bàn thờ Cô.

**2.2 1-5** p=0.584 (emb 0.67, mt 0.67, chrf 0.37, hv 0.28, len_abs 0.81)
- 漢 `zh2.2-0008` 船主害商分貨，順流而行，十餘日亦抵洞海。
  - MT: Chủ thuyền chiếm lấy phần hàng của thương nhân, rồi tiếp tục đi xuôi dòng; sau hơn mười ngày cũng đến được Động Hải.
- Vi `vi2.2-0034` Tên chủ thuyền đã giết được X rồi,
- Vi `vi2.2-0035` mới chia nhau các hàng hóa,
- Vi `vi2.2-0036` rồi thuận buồm vượt bề.
- Vi `vi2.2-0037` Hơn mười ngày nữa,
- Vi `vi2.2-0038` tên này cũng đến Đồng-Hới,

**2.4 1-3** p=0.673 (emb 0.66, mt 0.73, chrf 0.29, hv 0.07, len_abs 0.71)
- 漢 `zh2.4-0017` 老婦無以相贈，圈中猪請一餐。」
  - MT: Bà lão không có gì để tặng, xin dùng một bữa thịt lợn trong chuồng làm quà.
- Vi `vi2.4-0061` Tôi không lấy gì kính tặng Sơn-Quân được,
- Vi `vi2.4-0062` xin dâng con lợn ở trong chuồng,
- Vi `vi2.4-0063` ngài sơi cho!

**2.5 1-5** p=0.722 (emb 0.69, mt 0.69, chrf 0.38, hv 0.11, len_abs 0.70)
- 漢 `zh2.5-0009` 及至，言今天門放榜，人多争看，故來遲耳。
  - MT: Khi đến nơi, người ấy nói rằng hôm nay cửa chính công bố danh sách, có quá nhiều người tranh nhau xem nên mới đến muộn thôi.
- Vi `vi2.5-0015` Khi hồn đến nói:
- Vi `vi2.5-0016` Hôm nay treo bảng ở nhà trời,
- Vi `vi2.5-0017` đông người tranh nhau xem.
- Vi `vi2.5-0018` Cậu cũng vào xem,
- Vi `vi2.5-0019` nên đến chậm.

**2.6 1-3** p=0.843 (emb 0.59, mt 0.81, chrf 0.36, hv 0.11, len_abs 0.67)
- 漢 `zh2.6-0002` 一日，公治第，環邑各點丁男，助負木石。
  - MT: Một ngày nọ, khi ông đang sửa chữa nhà cửa, người dân khắp các làng xung quanh đều đến giúp vác gỗ và đá.
- Vi `vi2.6-0005` Một hôm,
- Vi `vi2.6-0006` nhân ông sửa sang lại nhà,
- Vi `vi2.6-0007` các làng chung quanh đều cắt trai đinh đến giúp mọi việc khuân vác gỗ gạch đất đá (3).

**2.6 1-1** p=0.664 (emb 0.62, mt 0.66, chrf 0.01, hv 0.00, len_abs 1.13)
- 漢 `zh2.6-0011` 公大奇之。
  - MT: Quan vô cùng kinh ngạc.
- Vi `vi2.6-0052` Cụ Thượng nghe câu ông đối lấy làm lạ lắm.

**2.7 1-3** p=0.133 (emb 0.42, mt 0.38, chrf 0.07, hv 0.06, len_abs 0.31)
- 漢 `zh2.7-0019` 問所談何事，杜笑而不言。
  - MT: Hỏi chuyện gì đã nói, Đỗ cười mà không trả lời.
- Vi `vi2.7-0072` Sau Ông Uông đỗ Tiến-sĩ thứ hai khoa Bính-Thìn nhà Mạc (1556),
- Vi `vi2.7-0073` năm ba mươi bốn tuổi,
- Vi `vi2.7-0074` y như lời cô gái ma nói,

**2.7 1-8** p=0.621 (emb 0.34, mt 0.35, chrf 0.05, hv 0.06, len_abs 1.77)
- 漢 `zh2.7-0022` 杜不忘前言，復於榕樹舊處，建廟祀女。
  - MT: Đỗ không quên lời hứa trước, lại xây đền tại chỗ cây đa cũ để thờ nữ nhân ấy.
- Vi `vi2.7-0091` (3) Năm Quý-Tỵ (1593) Lê,
- Vi `vi2.7-0092` Trịnh khôi phục được Thăng- long,
- Vi `vi2.7-0093` năm Ất-Mùi,
- Vi `vi2.7-0094` vua Lê-Thái-Tông ra ngự Kinh thành,
- Vi `vi2.7-0095` đến năm 1600 thì mất,
- Vi `vi2.7-0096` vua Kính-Tông lên thay,
- Vi `vi2.7-0097` bọn Phan- Ngạn,
- Vi `vi2.7-0098` Ngô-đình-Nga và Bùi-văn-Khuê nổi loạn ở Nam-Định.

**2.7 0-1** p=0.722
- Vi `vi2.7-0116` lại ngờ Ông muốn giữ Vua Lê ở Bắc để dễ thông với bọn kia.

**2.9 1-1** p=0.863 (emb 0.55, mt 0.53, chrf 0.00, hv 0.00, len_abs 0.32)
- 漢 `zh2.9-0008` 余因以幣帛贈之。
  - MT: Vì vậy, tôi đã tặng bà ấy vàng bạc và quà cáp.
- Vi `vi2.9-0014` thầy đều nợp lễ.

**2.9 1-1** p=0.410 (emb 0.45, mt 0.38, chrf 0.06, hv 0.00, len_abs 0.43)
- 漢 `zh2.9-0011` 夫琴瑟和鳴，鸞凰比翼，家庭之至樂也。
  - MT: Tiếng đàn và tiếng sáo hòa âm với nhau, chim lân và chim phượng bay cùng một cặp, đó chính là niềm vui tuyệt vời nhất trong gia đình.
- Vi `vi2.9-0017` bà đặc cách được đội ơn tinh biều (1).

**2.10 1-1** p=0.725 (emb 0.36, mt 0.32, chrf 0.03, hv 0.00, len_abs 0.07)
- 漢 `zh2.10-0009` 謂生曰：「牢記勿洩。」
  - MT: Nói với học trò rằng: “Hãy ghi nhớ kỹ và đừng tiết lộ.”
- Vi `vi2.10-0043` (Đại ý tả cảnh Vua tuần hành siêng uăng và cầu hiền sốt-sắng).

**2.12 1-1** p=0.267 (emb 0.54, mt 0.50, chrf 0.03, hv 0.00, len_abs 0.04)
- 漢 `zh2.12-0019` 女辭去，後不知所之。
  - MT: Người phụ nữ rời đi, sau đó không ai biết cô ấy đi đâu.
- Vi `vi2.12-0065` được hơn năm nữa thì cháu lại chết.

**2.14 1-7** p=0.635 (emb 0.66, mt 0.77, chrf 0.33, hv 0.12, len_abs 2.24)
- 漢 `zh2.14-0002` 少讀書甚鈍，三十外未具舉業，身體壯健，同門以其訥而多力，凡學堂灑掃薪水，皆委之。
  - MT: Ít đọc sách nên khá chậm hiểu, qua tuổi ba mươi vẫn chưa đạt được thành tích gì trong học vấn. Dù thân hình khỏe mạnh, nhưng vì tính cách ít nói mà lại rất khỏe mạnh nên các bạn cùng lớp thường giao cho anh ta những công việc như quét dọn, lau chùi và nhận tiền lương thay họ.
- Vi `vi2.14-0004` lúc trẻ học rất đần-độn,
- Vi `vi2.14-0005` năm hơn ba mươi tuổi mà vẫn chưa đủ lề lối thi cử,
- Vi `vi2.14-0006` nhưng được cái sức vóc vạm-vỡ khỏe mạnh.
- Vi `vi2.14-0007` Các bạn đồng môn thấy ông học dốt mà khỏe,
- Vi `vi2.14-0008` những việc quét tước,
- Vi `vi2.14-0009` chẻ củi,
- Vi `vi2.14-0010` gánh nước ở trường học đều giao cho cả.

**2.14 1-7** p=0.750 (emb 0.53, mt 0.60, chrf 0.17, hv 0.22, len_abs 3.23)
- 漢 `zh2.14-0012` 及策期，窗友皆黜，惟秩得入。
  - MT: Đến kỳ thi, tất cả bạn học đều bị loại, chỉ có Chức là người duy nhất được vào.
- Vi `vi2.14-0053` Lệ thi ta trước,
- Vi `vi2.14-0054` kỳ nào cũng chấm xong,
- Vi `vi2.14-0055` loại người bị hỏng đi và yết bảng kể tên người được vào kỳ sau.
- Vi `vi2.14-0056` Đây nói thế,
- Vi `vi2.14-0057` nghĩa là các bạn ông Trật hỏng hết kỳ đệ Tam,
- Vi `vi2.14-0058` chỉ riêng ông Trật đỗ kỳ này và được vào thi kỳ đệ tứ,
- Vi `vi2.14-0059` tức là kỳ thi văn sách.

**2.16 1-3** p=0.358 (emb 0.58, mt 0.54, chrf 0.17, hv 0.04, len_abs 0.84)
- 漢 `zh2.16-0005` 生聞之，又隨其後，至府第，女下輿入室。
  - MT: Nghe vậy, chàng lại theo sau nàng, đến tận dinh thự, nàng bước xuống xe rồi vào trong nhà.
- Vi `vi2.16-0023` Chúng bay không được ngông nghênh khinh người như thế”.
- Vi `vi2.16-0024` Sinh nghe thấy cô nói thế,
- Vi `vi2.16-0025` lại đi theo ở sau.

**2.16 1-3** p=0.336 (emb 0.39, mt 0.34, chrf 0.09, hv 0.15, len_abs 0.14)
- 漢 `zh2.16-0041` 余曰：『曷若有公之才，而無此孟浪遊也，才行安能掩此哉！』
  - MT: Tôi nói: “Làm sao có người sở hữu tài năng xuất chúng mà lại không sống cuộc đời phóng khoáng như vậy được? Làm sao tài năng ấy có thể che giấu được điều đó chứ!”
- Vi `vi2.16-0136` (1).
- Vi `vi2.16-0137` Diện thí là bắt làm bài ngay ở trước mặt mình để thử tài.
- Vi `vi2.16-0138` (2) Ông Đạo đỗ Trạng nguyên khoa Quý-Hợi đời Chính-hòa (1683) năm 33 tuổi.

**2.19 1-8** p=0.463 (emb 0.65, mt 0.72, chrf 0.24, hv 0.16, len_abs 0.81)
- 漢 `zh2.19-0009` 神曰：「日間弟遊山中，被小吏凌辱，計程當在此間，弟願得而甘心。」
  - MT: Thần nói: “Ban ngày, đệ đi dạo trong núi, bị một viên quan nhỏ sỉ nhục; kế hoạch của đệ là ở lại nơi này, đệ sẵn lòng chấp nhận điều đó.”
- Vi `vi2.19-0035` Vị thần kia nói:
- Vi `vi2.19-0036` “Ban ngày em đi chơi ở trong núi,
- Vi `vi2.19-0037` bị một tên tiểu-lại nó dọa-nạt nhục-nhã,
- Vi `vi2.19-0038` tính số đường đi,
- Vi `vi2.19-0039` thì bây giờ chắc nó ở trong này,
- Vi `vi2.19-0040` em muốn bắt đề báo thù cho hả dạ” 86
- Vi `vi2.19-0041` Thần miếu nói:
- Vi `vi2.19-0042` Sách có câu:

**2.22 1-3** p=0.598 (emb 0.69, mt 0.75, chrf 0.11, hv 0.00, len_abs 0.59)
- 漢 `zh2.22-0010` 大懼，擲金而出。
  - MT: Sợ hãi vô cùng, liền ném vàng ra ngoài.
- Vi `vi2.22-0032` sợ lắm,
- Vi `vi2.22-0033` phải quảng trả đồ vàng lại,
- Vi `vi2.22-0034` mới ra được.

<!-- notes: everything below this line is kept when the report is regenerated -->
