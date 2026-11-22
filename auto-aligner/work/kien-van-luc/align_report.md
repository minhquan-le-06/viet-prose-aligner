# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 364 | 2930 |
| 2 | 254 | 1996 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` +2.26, `len_abs` -3.57, `emb` +0.49, `emb_m` +0.99, `mt` +0.06, `mt_m` +0.71, `chrf` +0.19, `chrf_m` -0.03, `hv` +0.10, `hv_m` +0.14, `hv_mass` +0.14, `ent_hit` +0.43, `ent_miss` -0.53, `num_hit` +0.10, `num_miss` -0.36, `cut_mid` -2.40, `a_gt1` +0.00, `b_lin` -1.16, `b_sq` +0.53, bias -3.42

Prior Hán-first cố định (cộng vào logit, đơn vị thô): `a_gt1` -3.00, `cut_mid` +0.75 — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).

## Kiểu bead (đường MAP)

Hàng = câu Hán (a) × vế Việt (b).

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-3 | 180 | 21.5% | 0.915 |
| 1-2 | 179 | 21.4% | 0.917 |
| 1-4 | 115 | 13.7% | 0.882 |
| 1-1 | 106 | 12.6% | 0.917 |
| 1-5 | 81 | 9.7% | 0.903 |
| 1-0 | 48 | 5.7% | 0.888 |
| 1-6 | 45 | 5.4% | 0.884 |
| 1-7 | 31 | 3.7% | 0.798 |
| 1-8 | 16 | 1.9% | 0.816 |
| 0-1 | 16 | 1.9% | 0.685 |
| 1-9 | 10 | 1.2% | 0.916 |
| 1-11 | 6 | 0.7% | 0.747 |
| 1-13 | 2 | 0.2% | 0.713 |
| 1-14 | 1 | 0.1% | 0.837 |
| 1-12 | 1 | 0.1% | 0.760 |
| 1-10 | 1 | 0.1% | 0.551 |

## Tách thêm ở ；

Hàng có câu Hán chứa ； bên trong: 12; thử tách (1 câu Hán, ≥ 2 vế Việt): 9; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): **5**.

## Đảo thứ tự (swap) và Việt thừa (đề xuất 5)

Liên kết phi đơn điệu tách khỏi DP: **0** (hàng 1-0 của câu Hán + hàng 0-1 của vế Việt, `tag: swap`). Vùng 校勘記 "bản Việt dài hơn": 0; hàng 0-1 gắn `vi_extra`: 0.


## Cắt giữa câu Việt

255/790 hàng có Việt (32.3%) bắt đầu hoặc kết thúc giữa một câu Việt (ở dấu phẩy / chấm phẩy / hai chấm).

### 20 ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng

**1.12 0-1** p=1.000
- Vi: Vài năm sau, | có một thầy đội-nhất vào nghỉ ở quán lão chủ trước, | **ngắm ra là tên trộm,** | hỏi thì hắn nói đã theo phủ Đô-đốc, | và có quân công đã được làm Suất-đội.

**1.13 0-1** p=0.409
- Vi: **Câu trên:** | tuy chưa đón được ông ra giúp nước như Lưu-Huyền-Đức ba lần đến đón, | làm Khổng-Minh phải trở dậy.

**1.13 0-1** p=0.571
- Vi: Câu dưới: | **Mà người ta đã biết trước rằng hễ ông ra thì thế nào cũng làm cho thiên hạ bình yên theo chính thống,** | như Quản-Di-Ngô giúp vua Tề-hoàn thu phục thiên hạ theo về một chính thống.

**1.10 1-7** p=0.817
- 漢 `zh1.10-0027` 一日冬季，女於近市買物，農適往，怪其似女，問之，知爲生妻，乃潛發女墓，則虛棺也。
  - MT: Một ngày mùa đông, người phụ nữ đi mua sắm gần thị trấn. Người nông dân tình cờ đi ngang qua, thấy cô ấy trông giống một người phụ nữ nên hỏi thăm. Khi biết cô ấy là vợ của người nông dân, ông ta liền lén đào mộ của cô ấy, nhưng chỉ thấy chiếc quan tài trống rỗng mà thôi.
- Vi: **Một hôm về cuối năm,** | **nàng về chợ gần làng sắm tết.** | **Gã nông-phu tình cờ cũng đi chợ,** | **thấy ugười giống vợ mình trước như đồ khuôn,** | **lấy làm quái lạ,** | **hỏi ra biết là vợ Sinh.** | **Gã về ngầm đào mả vợ xem,** | thì thấy chỉ có áo quan không; | gã tức lắm, | phát đơn kiện Sinh là dỗ vợ mình.

**1.13 1-3** p=0.884
- 漢 `zh1.13-0006` 好衣美味，私其所生，公則藍縷鮮温飽，父亦不能庇。
  - MT: Quần áo đẹp, thức ăn ngon đều dành cho kẻ sinh ra mình; còn người con trai thì chỉ có quần áo vải xanh, ăn uống qua loa, thậm chí cha cũng không thể bảo vệ được.
- Vi: Năm mười sáu tuổi đã bắt đi cày, | mà còn ép làm một cách rất cay-nghiệt khắc khổ, | **miếng ngon áo đẹp dành riêng cho con đẻ;** | **còn ông thì ăn mặc rách rưới ít khi no ấm,** | **cha không bênh vực được.**

**1.3 1-2** p=0.906
- 漢 `zh1.3-0006` 夫問之，秘而不言。
  - MT: Chồng hỏi, nhưng vợ giấu kín không nói.
- Vi: **Chồng hỏi,** | **vợ giấu kín không nói,** | chồng mới kể hết sự đã thấy cho nghe.

**1.9 1-4** p=0.999
- 漢 `zh1.9-0008` 傍午，果見婦來，問之，不答而走，轉瞬而沒。
  - MT: Vào buổi trưa, quả nhiên thấy người phụ nữ kia đến. Khi hỏi, cô ấy không trả lời mà bỏ chạy, trong chốc lát đã biến mất.
- Vi: Hôm sau chồng mụ đến quân nước rình, | **gần trưa quả nhiên thấy mụ đến,** | **chồng hỏi,** | **mụ chạy không trả lời,** | **và thoáng cái biến mất.**

**2.1 1-4** p=0.659
- 漢 `zh2.1-0029` 禮畢，翁延坐，生請觀藏石，翁出櫝示之。
  - MT: Sau khi tiến hành nghi lễ, ông già mời người kia ngồi xuống. Người kia xin được xem những tảng đá quý mà ông giấu giữ, ông liền lấy chúng ra cho xem.
- Vi: **Làm lễ xong,** | **Ông mời ngồi,** | **Sinh xin cho xem cục đá,** | **Ông đem hộp giở ra cho coi,** | Sinh cầm xem mà khóc, | nước mắt rơi vào cục đá, | cục đá bỗng tan loãng ra; | rỏ xuống đầm đìa cả vạt áo Sinh, | loáng lồ hóa vết máu tươi.

**2.1 1-3** p=0.839
- 漢 `zh2.1-0032` 時翁次女已長，翁致意於生母，請爲生婚。
  - MT: Con gái thứ hai của ông đã trưởng thành, ông xin gửi lời chúc đến mẹ của chàng trai và nhờ bà sắp xếp hôn sự cho chàng.
- Vi: **Bấy giờ người thứ nữ của Ông đã lớn,** | **Ông đánh tiếng cho mẹ Sinh biết,** | **xin gả cho Sinh,** | Sinh nghe lời mẹ cưới cô ấy làm vợ.

**2.14 1-3** p=0.991
- 漢 `zh2.14-0020` 秩曰：「兄何不早告，弟有鹽一斗在此。」
  - MT: Chí nói: “Anh sao không nói sớm hơn, em có một đấu muối ở đây mà.”
- Vi: **Ông nói:** | **“Sao anh không nói ngay,** | **tôi có sẵn một đấu muối ở đây”,** | rồi ông đưa ngay muối ra chữa bệnh thì khỏi ngay và dìu nhau về nhà trọ.

**2.15 1-2** p=0.798
- 漢 `zh2.15-0016` 某愕然，問村人，曰：「此鄉中瘋女新墓也。」
  - MT: Người kia sửng sốt, hỏi dân làng rằng: “Đây là mộ mới của cô gái điên trong làng này.”
- Vi: Mười ngày sau, | người hầu tớ chạy về báo tin đỗ, | ông mừng rỡ lạ lùng, | sắm sửa xe ngựa về Kinh, | lại đi lối qua nhà cô gái, | thì thấy nhà bỏ không, | bên cạnh có cái mả mới, | **ông kinh ngạc lắm hỏi người làng đó,** | **thì họ nói đó là mồ cô gái hủi ở làng này mới chết,** | và kể rõ can-có làm sao mà chết.

**2.16 1-2** p=0.999
- 漢 `zh2.16-0019` 汝宜尋路而出，饒汝性命。」
  - MT: Ngươi nên tìm đường mà đi, để giữ mạng cho mình.
- Vi: Tội mày thật đáng chết chỉ e nỗi tiếng tao khó rửa sạch, | **thôi mày nên kiếm đường lên ra ngay,** | **tao tha chết cho!"**

**2.16 1-3** p=0.773
- 漢 `zh2.16-0029` 此子或有所抱負，當面試之。
  - MT: Đứa trẻ này có lẽ có chí hướng, nên thử xem nó ra sao.
- Vi: Ông Phạm nói: | “Đã dám làm việc phi thường, | tất phải có tài phi thường, | **anh này có lẽ có tài,** | **chí khác đời đây!** | **Xin hãy diện thí xem,** | nếu quả có tài thì gây dựng cho, | nếu không tài thì sẽ chiếu luật trị tội, | việc gì phải giận dữ!”.

**2.18 1-2** p=0.999
- 漢 `zh2.18-0001` 陸岸縣山分民阮某，以採木爲業。
  - MT: Người dân sống ở vùng núi thuộc huyện Lục Ngạn, tên là Nguyễn, có nghề khai thác gỗ.
- Vi: **Người dân miền núi huyện Lục-ngạn là Nguyễn X...** | **làm nghề đón gỗ,** | chuyến nào đi cũng mang gạo muối vào ở luôn trong rừng, | quen đi coi là sự thường, | khi gặp rắn độc hay thú dữ, | thì hoặc đuổi, | hoặc tránh cũng quen đi không sợ hãi.

**2.18 1-5** p=0.999
- 漢 `zh2.18-0002` 每行，常携鹽米，栖止山中，習以爲常，遇毒蛇惡獸，或驅或避，習慣不以爲懼。
  - MT: Mỗi ngày, ông thường mang theo muối và gạo, sống ở trong núi; coi đó là chuyện bình thường. Khi gặp rắn độc hay thú dữ, ông hoặc xua đuổi chúng hoặc tránh xa, đã quen và không còn sợ hãi nữa.
- Vi: Người dân miền núi huyện Lục-ngạn là Nguyễn X... | làm nghề đón gỗ, | **chuyến nào đi cũng mang gạo muối vào ở luôn trong rừng,** | **quen đi coi là sự thường,** | **khi gặp rắn độc hay thú dữ,** | **thì hoặc đuổi,** | **hoặc tránh cũng quen đi không sợ hãi.**

**2.18 1-2** p=0.742
- 漢 `zh2.18-0008` 某堅抱舟，少頃聲寂。
  - MT: Người kia bám chặt thuyền, một lúc sau tiếng động im bặt.
- Vi: Hồ đương ngủ say vùng dậy, | mở mắt thấy gấu, | hét lên, | xông lại cắn gấu; | gấu dơ vuốt ra cào hồ, | rồi hai con hết sức đánh nhau, | vùng nhảy tứ tung, | **thuyền muốn lật ra,** | **nhưng X cố co thuyền xuống.**

**2.19 1-2** p=0.989
- 漢 `zh2.19-0004` 蛇不動，若不相知。
  - MT: Con rắn không nhúc nhích, tỏ vẻ như chẳng biết gì.
- Vi: **Con rắn không nhúc nhích,** | **hình như không biết có người,** | Viên lại vì mới uống rượu xong, | nên to gan lắm, | rút gươm ra thét rằng:

**2.21 1-2** p=0.997
- 漢 `zh2.21-0007` 去家半更許，尋路歸。
  - MT: Đi khỏi nhà nửa canh, rồi tìm đường trở về.
- Vi: Trời sáng rõ, | bỗng không thấy bọn ngựa xa đâu nữa, | ngạc nhiên nhìn tứ phía, | thì ra đã ở dưới đèn đức Chiều-Trưng Đại-Vương, | **chỉ cách nhà anh độ nửa canh nữa thôi,** | **bèn tìm đường về,** | tính ra hơn nghìn dặm đường mà chỉ đi chốc lát đã đến.

**2.3 1-2** p=0.837
- 漢 `zh2.3-0005` 少刻羣猴散去，留女與老猴。
  - MT: Chẳng bao lâu, đàn khỉ liền tản đi, chỉ còn lại cô gái và con khỉ già.
- Vi: Đàn Khỉ kia ríu-rít như nói với nhau, | **được một lát tan đi cả,** | **để cô gái ở lại với con khỉ già.**

**2.6 1-3** p=0.998
- 漢 `zh2.6-0026` 二姊皆配名家，歸寧車馬塞巷。
  - MT: Hai chị gái đều lấy được những người gia thế cao quý, xe ngựa đến thăm nhà khiến con hẻm chật kín.
- Vi: **Hai bà chị phu-nhân đều lấy chồng chỗ danh giá,** | **khi về thăm nhà,** | **ngựa xe đầy ngõ,** | còn vợ chồng ông thì thui thủi đi bộ, | chẳng ai đưa đón, | các anh chị đều khinh rẻ, | gọi giấu là Quan Nghè Kẻ Đóm.

## Posterior của bead trên đường MAP

838 bead; ≥ 0.9: **72.2%**, ≥ 0.95: **65.3%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 0 |  |
| [0.10, 0.20) | 1 |  |
| [0.20, 0.30) | 6 |  |
| [0.30, 0.40) | 22 | ██ |
| [0.40, 0.50) | 15 | █ |
| [0.50, 0.60) | 53 | ████ |
| [0.60, 0.70) | 26 | ██ |
| [0.70, 0.80) | 48 | ███ |
| [0.80, 0.90) | 62 | ████ |
| [0.90, 0.95) | 58 | ████ |
| [0.95, 0.99) | 106 | ████████ |
| [0.99, 1.00] | 441 | ████████████████████████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 600/822 (73.0%), Việt 1857/2718 (68.3%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 1.1 | 21 | 85.7% | 0 |
| 1.2 | 21 | 100.0% | 0 |
| 1.3 | 13 | 69.2% | 0 |
| 1.4 | 16 | 87.5% | 0 |
| 1.5 | 27 | 70.4% | 0 |
| 1.6 | 44 | 75.0% | 0 |
| 1.7 | 49 | 83.7% | 0 |
| 1.8 | 27 | 77.8% | 0 |
| 1.9 | 12 | 100.0% | 0 |
| 1.10 | 30 | 60.0% | 1 |
| 1.11 | 14 | 71.4% | 6 |
| 1.12 | 58 | 69.0% | 20 |
| 1.13 | 62 | 58.1% | 6 |
| 2.1 | 33 | 75.8% | 1 |
| 2.2 | 10 | 30.0% | 0 |
| 2.3 | 20 | 85.0% | 3 |
| 2.4 | 31 | 64.5% | 0 |
| 2.5 | 15 | 100.0% | 0 |
| 2.6 | 38 | 63.2% | 1 |
| 2.7 | 24 | 66.7% | 0 |
| 2.8 | 8 | 100.0% | 0 |
| 2.9 | 19 | 0.0% | 10 |
| 2.10 | 14 | 71.4% | 0 |
| 2.11 | 12 | 100.0% | 0 |
| 2.12 | 28 | 60.7% | 9 |
| 2.13 | 20 | 75.0% | 3 |
| 2.14 | 26 | 76.9% | 0 |
| 2.15 | 34 | 61.8% | 0 |
| 2.16 | 42 | 81.0% | 4 |
| 2.17 | 12 | 58.3% | 0 |
| 2.18 | 9 | 66.7% | 0 |
| 2.19 | 17 | 88.2% | 0 |
| 2.20 | 12 | 100.0% | 0 |
| 2.21 | 8 | 100.0% | 0 |
| 2.22 | 12 | 66.7% | 0 |

## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)

| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |
|---|---|---|---|
| len + shape | 54.5% | 0.673 | 0.805 |
| len + hv + shape | 59.7% | 0.777 | 0.925 |
| len + chrf + hv + shape | 65.7% | 0.824 | 0.939 |
| len + emb + mtemb + shape | 72.0% | 0.956 | 0.988 |
| len + emb + mtemb + chrf + hv + shape | 72.2% | 1.000 | 1.000 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 233)

**1.5 1-6** p=0.797 (emb 0.74, mt 0.84, chrf 0.20, hv 0.47, len_abs 1.21)
- 漢 `zh1.5-0002` 性儻倜不羈，尤喜詼諧，常肄於國學，連居優項，頗自得。
  - MT: Tính cách phóng khoáng, tự tại, đặc biệt thích sự hài hước. Thường theo học các môn văn học truyền thống, liên tục đạt thành tích xuất sắc và rất tự hào về bản thân.
- Vi `vi1.5-0004` tính phóng túng khác người,
- Vi `vi1.5-0005` không câu nệ lễ phép,
- Vi `vi1.5-0006` nhất là thích bỡn cợt khôi hài,
- Vi `vi1.5-0007` thường tập văn ở trường Quốc-Học,
- Vi `vi1.5-0008` luôn luôn được liệt vào ưu hạng,
- Vi `vi1.5-0009` vẫn lấy thế làm tự đắc lắm.

**1.6 1-2** p=0.737 (emb 0.58, mt 0.68, chrf 0.21, hv 0.10, len_abs 0.25)
- 漢 `zh1.6-0033` 僕凡骨，效之必飽渠口矣。」
  - MT: Ta chỉ là kẻ phàm tục, làm theo thì chắc chắn sẽ bị no đến nghẹt thở mà thôi.
- Vi `vi1.6-0107` con là kẻ phàm trần,
- Vi `vi1.6-0108` bắt chước thầy thì vào bụng nó mất!”.

**1.7 1-1** p=0.891 (emb 0.66, mt 0.66, chrf 0.22, hv 0.19, len_abs 1.36)
- 漢 `zh1.7-0031` 歲三四往，盡金之半，得錢巨萬矣。
  - MT: Ba bốn năm trôi qua, tiền trong túi cạn mất một nửa, nhưng anh ta đã kiếm được một số tiền vô cùng lớn.
- Vi `vi1.7-0103` Mới bán hết nửa số vàng đã được số tiền hàng ức vạn.

**1.8 1-2** p=0.726 (emb 0.67, mt 0.75, chrf 0.11, hv 0.00, len_abs 1.02)
- 漢 `zh1.8-0013` 是歲饑，嫗賴以活。
  - MT: Năm đó xảy ra nạn đói, bà phải dựa vào việc này để sống.
- Vi `vi1.8-0040` Năm ấy mất mùa đói kém.
- Vi `vi1.8-0041` Mụ nhờ có số bạc ấy mới sống được.

**1.11 1-2** p=0.512 (emb 0.70, mt 0.70, chrf 0.31, hv 0.25, len_abs 2.45)
- 漢 `zh1.11-0006` 相争不決，以質於官。
  - MT: tranh chấp không thể giải quyết, liền mang việc ra cho quan xét xử.
- Vi `vi1.11-0022` Hai người tranh nhau không giải quyết:
- Vi `vi1.11-0023` được ai phải ai trái,

**1.12 1-1** p=0.816 (emb 0.76, mt 0.81, chrf 0.17, hv 0.06, len_abs 0.97)
- 漢 `zh1.12-0019` 偷方與妻燈下點銀歡笑，自謂高手。
  - MT: Kẻ trộm cùng vợ mình ngồi dưới ánh đèn, cười vui vẻ trong lúc chế tạo vàng giả, tự xem mình là bậc thầy.
- Vi `vi1.12-0066` thấy tên trộm đang đếm bạc với vợ ở dưới đèn và vui cười tự đắc là tay tài bợm lắm.

**1.12 1-6** p=0.701 (emb 0.66, mt 0.79, chrf 0.30, hv 0.11, len_abs 3.99)
- 漢 `zh1.12-0025` 客潛入，以笱罩婦首，破箱取銀而回，客店燈猶在也。
  - MT: Kẻ trộm lẻn vào, dùng cái xô đậy lên đầu người phụ nữ, phá chiếc rương lấy vàng rồi quay về; ánh đèn trong quán trọ vẫn còn sáng.
- Vi `vi1.12-0086` Khách lên ngay vào trong nhà,
- Vi `vi1.12-0087` lấy đó úp vào đầu mụ vợ trộm,
- Vi `vi1.12-0088` cạy rương ra lấy gói bạc đem về,
- Vi `vi1.12-0089` quán trọ đèn vẫn còn sáng.
- Vi `vi1.12-0090` Tên trộm lùng đuổi mãi ở ngoài đường cái,
- Vi `vi1.12-0091` chẳng thấy ai cả.

**1.12 1-4** p=0.573 (emb 0.42, mt 0.45, chrf 0.09, hv 0.07, len_abs 0.27)
- 漢 `zh1.12-0034` 我已隸都督府帳下，君能相從，當爲提拔。」
  - MT: Ta đã thuộc quyền chỉ huy của tổng đốc, nếu ngài sẵn lòng theo ta, chắc chắn sẽ được thăng chức.
- Vi `vi1.12-0111` Anh nghĩ coi:
- Vi `vi1.12-0112` Cái cuộc được đó,
- Vi `vi1.12-0113` mất đó đêm qua,
- Vi `vi1.12-0114` phỏng còn nghĩa lý gì và thú vị gì!

**1.13 1-1** p=0.740 (emb 0.52, mt 0.48, chrf 0.08, hv 0.22, len_abs 0.10)
- 漢 `zh1.13-0002` 父舉於鄉。
  - MT: Cha tôi được mọi người trong làng kính trọng.
- Vi `vi1.13-0003` là con trai viên Hương-cống.

**1.13 1-3** p=0.811 (emb 0.75, mt 0.63, chrf 0.30, hv 0.00, len_abs 0.48)
- 漢 `zh1.13-0014` 二年餘，課業大進，塾中無對手。
  - MT: Hơn hai năm sau, kiến thức học tập tiến bộ vượt bậc, không ai trong trường dạy kèm có thể sánh kịp.
- Vi `vi1.13-0045` Năm hai mươi tuổi,
- Vi `vi1.13-0046` văn bài tấn tới lắm,
- Vi `vi1.13-0047` trong trường không ai địch nổi.

**1.13 1-5** p=0.725 (emb 0.67, mt 0.76, chrf 0.35, hv 0.06, len_abs 1.77)
- 漢 `zh1.13-0046` 對人談往事，輒嗟悼自責，使人求妓不可得。
  - MT: Khi nói về chuyện xưa với người khác, ông luôn than thở và tự trách mình, đến nỗi không ai có thể tìm được gái mại dâm cho ông.
- Vi `vi1.13-0154` Khi nói truyện với mọi người,
- Vi `vi1.13-0155` nhắc đến chuyện xưa,
- Vi `vi1.13-0156` Ông vẫn thở than thương tiếc và ân hận trách mình bội bạc.
- Vi `vi1.13-0157` Ông đã sai người đi tìm nàng,
- Vi `vi1.13-0158` nhưng không sao thấy được.

**2.1 1-4** p=0.600 (emb 0.56, mt 0.69, chrf 0.25, hv 0.06, len_abs 0.14)
- 漢 `zh2.1-0006` 生商諸母，母曰：「貧富懸隔，安可妄想？」
  - MT: Chàng trai kể chuyện cho mẹ nghe, mẹ nói: “Khoảng cách giữa người giàu và người nghèo quá lớn, làm sao có thể mơ mộng vô ích được?”
- Vi `vi2.1-0029` Nhà mình thì nghèo thế,
- Vi `vi2.1-0030` nhà người ta thì giàu thế,
- Vi `vi2.1-0031` cách nhau xa quá,
- Vi `vi2.1-0032` ước mong càn thế nào được.

**2.1 1-5** p=0.661 (emb 0.76, mt 0.82, chrf 0.35, hv 0.05, len_abs 0.46)
- 漢 `zh2.1-0030` 生持而泣，淚滴石上，忽然冰裂淋漓，生衣袖間斑斑鮮血。
  - MT: Chàng cầm lấy nó mà khóc, nước mắt rơi xuống tảng đá, bỗng nhiên tảng đá vỡ ra thành từng mảnh; trên ống tay áo chàng xuất hiện những vệt máu tươi.
- Vi `vi2.1-0113` Sinh cầm xem mà khóc,
- Vi `vi2.1-0114` nước mắt rơi vào cục đá,
- Vi `vi2.1-0115` cục đá bỗng tan loãng ra;
- Vi `vi2.1-0116` rỏ xuống đầm đìa cả vạt áo Sinh,
- Vi `vi2.1-0117` loáng lồ hóa vết máu tươi.

**2.4 1-3** p=0.676 (emb 0.66, mt 0.73, chrf 0.29, hv 0.07, len_abs 0.71)
- 漢 `zh2.4-0017` 老婦無以相贈，圈中猪請一餐。」
  - MT: Bà lão không có gì để tặng, xin dùng một bữa thịt lợn trong chuồng làm quà.
- Vi `vi2.4-0061` Tôi không lấy gì kính tặng Sơn-Quân được,
- Vi `vi2.4-0062` xin dâng con lợn ở trong chuồng,
- Vi `vi2.4-0063` ngài sơi cho!

**2.4 1-2** p=0.753 (emb 0.59, mt 0.71, chrf 0.36, hv 0.07, len_abs 1.27)
- 漢 `zh2.4-0022` 引媼至野外，指土堆曰：「此兒墓也。」
  - MT: Dẫn bà ra ngoài đồng, chỉ vào đống đất mà nói: “Đây là mộ của đứa trẻ.”
- Vi `vi2.4-0076` Liền dẫn bà cụ ra ngoài đồng trở mồ đất, nói:
- Vi `vi2.4-0077` “Thưa bà,

**2.4 1-8** p=0.593 (emb 0.68, mt 0.82, chrf 0.26, hv 0.22, len_abs 1.31)
- 漢 `zh2.4-0028` 媪以事叫官，黄逃别村，人惡其行，解納官，一訊具服，官監責杖。
  - MT: Bà ta báo cáo chuyện này với quan lại, Hoàng bỏ trốn sang làng khác. Mọi người ghét bỏ hành vi của hắn, nộp hắn cho quan lại. Sau khi thẩm vấn, hắn đã thú nhận tất cả, và bị quan lại trừng phạt bằng roi.
- Vi `vi2.4-0093` Bà cụ đưa việc ấy lên quan xét.
- Vi `vi2.4-0094` Hoàng trốn sang làng khác,
- Vi `vi2.4-0095` nhưng thấy hắn bất nhân,
- Vi `vi2.4-0096` ai cũng ghét,
- Vi `vi2.4-0097` bắt đem nộp quan.
- Vi `vi2.4-0098` Đem ra tra hỏi,
- Vi `vi2.4-0099` Hoàng thú hết tội lỗi.
- Vi `vi2.4-0100` Quan phạt giam và đánh đòn rất đau.

**2.4 1-4** p=0.777 (emb 0.56, mt 0.80, chrf 0.25, hv 0.16, len_abs 0.39)
- 漢 `zh2.4-0029` 黄回，夜抵里門，虎卒至，含去。
  - MT: Hoàng quay trở lại, đến cổng làng vào ban đêm, bọn lính hổ đến và bắt giữ ông ta mang đi.
- Vi `vi2.4-0101` Khi được tha,
- Vi `vi2.4-0102` Hoàng đi đêm về.
- Vi `vi2.4-0103` Lúc tới cổng làng,
- Vi `vi2.4-0104` bỗng hổ đâu nhẩy đến tha đi.

**2.6 1-1** p=0.373 (emb 0.62, mt 0.66, chrf 0.01, hv 0.00, len_abs 1.13)
- 漢 `zh2.6-0011` 公大奇之。
  - MT: Quan vô cùng kinh ngạc.
- Vi `vi2.6-0052` Cụ Thượng nghe câu ông đối lấy làm lạ lắm.

**2.7 1-5** p=0.611 (emb 0.67, mt 0.79, chrf 0.23, hv 0.05, len_abs 1.29)
- 漢 `zh2.7-0010` 女曰：「知君膽士，未嘗失禮，何唐突至此，謂我不能對君耶？」
  - MT: Nữ nói: “Tôi biết ngài là người dũng cảm, chưa bao giờ thiếu lễ nghĩa. Tại sao lại đột ngột đến thế, coi như tôi không thể đối đáp với ngài ư?”
- Vi `vi2.7-0032` Nàng nói:
- Vi `vi2.7-0033` “Tôi vẫn biết anh là người có can đảm rồi,
- Vi `vi2.7-0034` nào có dám hỗn-hào trêu-ghẹo anh bao giờ,
- Vi `vi2.7-0035` mà anh lại sỗ sàng quá như vậy?
- Vi `vi2.7-0036` Có lẽ anh tưởng tôi không làm gì được anh chăng?

**2.9 1-1** p=0.389 (emb 0.33, mt 0.41, chrf 0.23, hv 0.14, len_abs 0.20)
- 漢 `zh2.9-0001` 節婦石炭，舉人阮生之妻也。
  - MT: Nữ tử tiết phụ Thạch Thán, chính là vợ của người đỗ cử nhân Nguyễn Sinh.
- Vi `vi2.9-0002` Lúc Ông Cử Nguyễn mất,

**2.9 1-0** p=0.270
- 漢 `zh2.9-0004` 景興丙戌年，詔旌孝子節婦，州縣上其事，特蒙旌表。
  - MT: Vào năm Bính Tuất thời Kính Hưng, nhà vua ban sắc tôn vinh những người con hiếu thảo và phụ nữ giữ gìn đức hạnh. Các châu huyện báo cáo những câu chuyện về họ lên triều đình, và họ được ban tặng danh dự đặc biệt.

**2.12 1-4** p=0.480 (emb 0.53, mt 0.68, chrf 0.26, hv 0.25, len_abs 3.64)
- 漢 `zh2.12-0009` 公叩其姓名，則蓮湖郡君之女也。
  - MT: Ngài hỏi tên cô ấy, thì biết đó chính là con gái của quận chúa Liên Hồ.
- Vi `vi2.12-0037` Mụ vừa khóc vừa lễ,
- Vi `vi2.12-0038` cụ tôi hỏi họ tên,
- Vi `vi2.12-0039` thì ra là cô gái con Quận-Công Liên-Hồ;
- Vi `vi2.12-0040` cụ tôi hỏi vì sao lại đến nỗi thế,

**2.14 1-7** p=0.895 (emb 0.66, mt 0.77, chrf 0.33, hv 0.12, len_abs 0.38)
- 漢 `zh2.14-0002` 少讀書甚鈍，三十外未具舉業，身體壯健，同門以其訥而多力，凡學堂灑掃薪水，皆委之。
  - MT: Ít đọc sách nên khá chậm hiểu, qua tuổi ba mươi vẫn chưa đạt được thành tích gì trong học vấn. Dù thân hình khỏe mạnh, nhưng vì tính cách ít nói mà lại rất khỏe mạnh nên các bạn cùng lớp thường giao cho anh ta những công việc như quét dọn, lau chùi và nhận tiền lương thay họ.
- Vi `vi2.14-0004` lúc trẻ học rất đần-độn,
- Vi `vi2.14-0005` năm hơn ba mươi tuổi mà vẫn chưa đủ lề lối thi cử,
- Vi `vi2.14-0006` nhưng được cái sức vóc vạm-vỡ khỏe mạnh.
- Vi `vi2.14-0007` Các bạn đồng môn thấy ông học dốt mà khỏe,
- Vi `vi2.14-0008` những việc quét tước,
- Vi `vi2.14-0009` chẻ củi,
- Vi `vi2.14-0010` gánh nước ở trường học đều giao cho cả.

**2.14 1-2** p=0.509 (emb 0.72, mt 0.84, chrf 0.50, hv 0.12, len_abs 1.06)
- 漢 `zh2.14-0013` 是夕，夢一人告曰：「來日入場，宜携一斗鹽，有用處。」
  - MT: Đêm hôm đó, tôi mơ thấy một người nói rằng: “Ngày sau khi vào kỳ thi, nên mang theo một gói muối, sẽ rất hữu ích.”
- Vi `vi2.14-0038` Đêm hôm ấy ông mơ thấy một người bảo ông rằng:
- Vi `vi2.14-0039` Ngày mai nên mang một đấu muối vào trường,

**2.15 1-2** p=0.847 (emb 0.73, mt 0.73, chrf 0.49, hv 0.11, len_abs 0.46)
- 漢 `zh2.15-0014` 十日後，家人馳報中選。
  - MT: Mười ngày sau, người nhà vội vàng báo tin ông đã trúng tuyển.
- Vi `vi2.15-0048` Mười ngày sau,
- Vi `vi2.15-0049` người hầu tớ chạy về báo tin đỗ,

**2.15 1-5** p=0.625 (emb 0.69, mt 0.77, chrf 0.22, hv 0.38, len_abs 0.04)
- 漢 `zh2.15-0019` 至京，謁房師，禮畢，房師留之，問：「貴妻何名氏？」
  - MT: Đến kinh đô, ông đến gặp thầy Phòng. Sau khi hoàn tất nghi lễ, thầy Phòng giữ ông lại và hỏi: “Vợ ngài tên là gì?”
- Vi `vi2.15-0060` Lúc tới Kinh,
- Vi `vi2.15-0061` ông vào bái yết phòng-sư.
- Vi `vi2.15-0062` Lễ chào xong,
- Vi `vi2.15-0063` Quan Chủ-Khảo mời ở lại rồi hỏi:
- Vi `vi2.15-0064` Bà vợ ông họ tên là gì?

**2.16 1-7** p=0.728 (emb 0.69, mt 0.78, chrf 0.35, hv 0.08, len_abs 2.71)
- 漢 `zh2.16-0003` 生隨旁呆視，美女出寺上輿，生又徘徊其側，輿夫叱不去，鞭之始退。
  - MT: Chàng trai đứng nhìn một cách ngây người bên cạnh; khi cô gái xinh đẹp rời khỏi chùa và lên kiệu, chàng lại tiếp tục đứng lảng vảng bên cạnh. Người kéo kiệu quát mắng nhưng chàng không đi, phải đến khi bị đánh mới rời đi.
- Vi `vi2.16-0014` Sinh đi theo ở bên,
- Vi `vi2.16-0015` ngây người nhìn mãi.
- Vi `vi2.16-0016` Cô gái ra khỏi chùa lên kiệu,
- Vi `vi2.16-0017` Sinh cứ quanh-quần ở bên,
- Vi `vi2.16-0018` lũ phu khiêng kiệu thét cũng không đi,
- Vi `vi2.16-0019` phải cầm roi đánh mới chịu lui,
- Vi `vi2.16-0020` và nghe thấy cô gái trong kiệu thét hầu tớ rằng:

**2.16 1-5** p=0.765 (emb 0.61, mt 0.80, chrf 0.49, hv 0.12, len_abs 0.45)
- 漢 `zh2.16-0006` 生於門外茶店少歇，問茶媪此何官府，媪曰：「此吴侯之第。
  - MT: Học trò nghỉ ngơi một lát tại quán trà bên ngoài cổng, rồi hỏi bà chủ quán về dinh thự này là của cơ quan nào. Bà ta đáp: “Đây là dinh thự của Hầu tước Ngô.”
- Vi `vi2.16-0028` Sinh ngồi ở quán nước ngoài cổng,
- Vi `vi2.16-0029` hỏi bà hàng:
- Vi `vi2.16-0030` đây là dinh quan nào?
- Vi `vi2.16-0031` Bà nói:
- Vi `vi2.16-0032` “Đây là dinh quan Hầu-tước họ Ngô,

**2.16 1-2** p=0.745 (emb 0.71, mt 0.71, chrf 0.28, hv 0.10, len_abs 1.50)
- 漢 `zh2.16-0017` 生搥牀而笑。
  - MT: Chàng vỗ giường cười.
- Vi `vi2.16-0077` Sinh không trả lời,
- Vi `vi2.16-0078` cứ vỗ giường mà cười ròn.

**2.19 1-7** p=0.396 (emb 0.67, mt 0.74, chrf 0.24, hv 0.16, len_abs 0.81)
- 漢 `zh2.19-0009` 神曰：「日間弟遊山中，被小吏凌辱，計程當在此間，弟願得而甘心。」
  - MT: Thần nói: “Ban ngày, đệ đi dạo trong núi, bị một viên quan nhỏ sỉ nhục; kế hoạch của đệ là ở lại nơi này, đệ sẵn lòng chấp nhận điều đó.”
- Vi `vi2.19-0035` Vị thần kia nói:
- Vi `vi2.19-0036` “Ban ngày em đi chơi ở trong núi,
- Vi `vi2.19-0037` bị một tên tiểu-lại nó dọa-nạt nhục-nhã,
- Vi `vi2.19-0038` tính số đường đi,
- Vi `vi2.19-0039` thì bây giờ chắc nó ở trong này,
- Vi `vi2.19-0040` em muốn bắt để báo thù cho hả dạ” Thần miếu nói:
- Vi `vi2.19-0041` Sách có câu:

<!-- notes: everything below this line is kept when the report is regenerated -->
