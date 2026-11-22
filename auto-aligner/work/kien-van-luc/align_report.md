# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 363 | 2930 |
| 2 | 241 | 1902 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` +2.36, `len_abs` -3.70, `emb` +0.48, `emb_m` +1.05, `mt` +0.09, `mt_m` +0.62, `chrf` +0.35, `chrf_m` -0.22, `hv` +0.05, `hv_m` +0.20, `hv_mass` +0.11, `ent_hit` +0.46, `ent_miss` -0.49, `num_hit` +0.11, `num_miss` -0.36, `cut_mid` -2.40, `a_gt1` +0.00, `b_lin` -1.30, `b_sq` +0.64, bias -3.43

Prior Hán-first cố định (cộng vào logit, đơn vị thô): `a_gt1` -3.00, `cut_mid` +0.75 — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).

## Kiểu bead (đường MAP)

Hàng = câu Hán (a) × vế Việt (b).

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-3 | 183 | 22.0% | 0.902 |
| 1-2 | 181 | 21.7% | 0.906 |
| 1-4 | 112 | 13.4% | 0.889 |
| 1-1 | 110 | 13.2% | 0.899 |
| 1-5 | 81 | 9.7% | 0.902 |
| 1-6 | 44 | 5.3% | 0.896 |
| 1-0 | 43 | 5.2% | 0.651 |
| 1-7 | 32 | 3.8% | 0.780 |
| 1-8 | 16 | 1.9% | 0.813 |
| 1-9 | 10 | 1.2% | 0.917 |
| 0-1 | 10 | 1.2% | 0.544 |
| 1-11 | 6 | 0.7% | 0.752 |
| 1-13 | 2 | 0.2% | 0.716 |
| 1-14 | 1 | 0.1% | 0.855 |
| 1-12 | 1 | 0.1% | 0.786 |
| 1-10 | 1 | 0.1% | 0.552 |

## Tách thêm ở ；

Hàng có câu Hán chứa ； bên trong: 12; thử tách (1 câu Hán, ≥ 2 vế Việt): 9; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): **6**.

## Đảo thứ tự (swap) và Việt thừa (đề xuất 5)

Liên kết phi đơn điệu tách khỏi DP: **0** (hàng 1-0 của câu Hán + hàng 0-1 của vế Việt, `tag: swap`). Vùng 校勘記 "bản Việt dài hơn": 0; hàng 0-1 gắn `vi_extra`: 0.


## Cắt giữa câu Việt

249/790 hàng có Việt (31.5%) bắt đầu hoặc kết thúc giữa một câu Việt (ở dấu phẩy / chấm phẩy / hai chấm).

### 20 ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng

**1.13 0-1** p=0.413
- Vi: **Câu trên:** | tuy chưa đón được ông ra giúp nước như Lưu-Huyền-Đức ba lần đến đón, | làm Khổng-Minh phải trở dậy.

**1.13 0-1** p=0.572
- Vi: Câu dưới: | Mà người ta đã biết trước rằng hễ ông ra thì thế nào cũng làm cho thiên hạ bình yên theo chính thống, | **như Quản-Di-Ngô giúp vua Tề-hoàn thu phục thiên hạ theo về một chính thống.**

**1.10 1-7** p=0.828
- 漢 `zh1.10-0027` 一日冬季，女於近市買物，農適往，怪其似女，問之，知爲生妻，乃潛發女墓，則虛棺也。
  - MT: Một ngày mùa đông, người phụ nữ đi mua sắm gần thị trấn. Người nông dân tình cờ đi ngang qua, thấy cô ấy trông giống một người phụ nữ nên hỏi thăm. Khi biết cô ấy là vợ của người nông dân, ông ta liền lén đào mộ của cô ấy, nhưng chỉ thấy chiếc quan tài trống rỗng mà thôi.
- Vi: **Một hôm về cuối năm,** | **nàng về chợ gần làng sắm tết.** | **Gã nông-phu tình cờ cũng đi chợ,** | **thấy ugười giống vợ mình trước như đồ khuôn,** | **lấy làm quái lạ,** | **hỏi ra biết là vợ Sinh.** | **Gã về ngầm đào mả vợ xem,** | thì thấy chỉ có áo quan không; | gã tức lắm, | phát đơn kiện Sinh là dỗ vợ mình.

**1.13 1-1** p=0.906
- 漢 `zh1.13-0004` 母以過被出。
  - MT: Mẹ bị đuổi khỏi nhà vì lỗi lầm.
- Vi: **Mẹ đẻ vì có lỗi bị cha bỏ,** | mẹ kế ác nghiệt, | bắt ông bỏ học đi chăn trâu.

**1.13 1-1** p=0.994
- 漢 `zh1.13-0021` 以錢及衣服贈之，珍重而别。
  - MT: Tặng tiền và quần áo cho cô ấy, trân trọng chào tạm biệt.
- Vi: “Bực anh-hùng mà long-đong cùng-cực đến thế này a!” | **rồi đưa tiền và quần áo tặng ông và từ biệt Ông một cách rất trân trọng.**

**1.3 1-2** p=0.912
- 漢 `zh1.3-0006` 夫問之，秘而不言。
  - MT: Chồng hỏi, nhưng vợ giấu kín không nói.
- Vi: **Chồng hỏi,** | **vợ giấu kín không nói,** | chồng mới kể hết sự đã thấy cho nghe.

**1.9 1-4** p=0.999
- 漢 `zh1.9-0008` 傍午，果見婦來，問之，不答而走，轉瞬而沒。
  - MT: Vào buổi trưa, quả nhiên thấy người phụ nữ kia đến. Khi hỏi, cô ấy không trả lời mà bỏ chạy, trong chốc lát đã biến mất.
- Vi: Hôm sau chồng mụ đến quân nước rình, | **gần trưa quả nhiên thấy mụ đến,** | **chồng hỏi,** | **mụ chạy không trả lời,** | **và thoáng cái biến mất.**

**2.15 1-2** p=0.802
- 漢 `zh2.15-0016` 某愕然，問村人，曰：「此鄉中瘋女新墓也。」
  - MT: Người kia sửng sốt, hỏi dân làng rằng: “Đây là mộ mới của cô gái điên trong làng này.”
- Vi: Mười ngày sau, | người hầu tớ chạy về báo tin đỗ, | ông mừng rỡ lạ lùng, | sắm sửa xe ngựa về Kinh, | lại đi lối qua nhà cô gái, | thì thấy nhà bỏ không, | bên cạnh có cái mả mới, | **ông kinh ngạc lắm hỏi người làng đó,** | **thì họ nói đó là mồ cô gái hủi ở làng này mới chết,** | và kể rõ can-có làm sao mà chết.

**2.15 1-2** p=1.000
- 漢 `zh2.15-0032` 某具道始末，請以妻禮改葬女。
  - MT: Người kia kể rõ toàn bộ sự việc, xin hãy tổ chức lễ an táng cô ấy theo nghi thức dành cho vợ.
- Vi: **Ông mới kể rõ đầu đuôi,** | **rồi xin lấy lễ chồng chôn vợ mà cải táng cho nàng,** | khăn áo trắng vào đứng tế, | thần chủ đề quan-hàm mình đúng như lễ.

**2.16 1-1** p=1.000
- 漢 `zh2.16-0036` 次年，生比於鄉第一名。
  - MT: Năm sau, chàng trai này đứng đầu trong số những người ở quê nhà.
- Vi: **Năm sau Sinh đỗ đầu thi Hương (Giải-nguyên),** | Hầu-tước mới làm lễ cưới và để ở rể, | năm sau nữa đỗ Hội, | vào thi Đình đỗ Trạng-nguyên.

**2.17 1-2** p=1.000
- 漢 `zh2.17-0006` 時常披誦，一字不遺。
  - MT: Thường xuyên đọc thuộc, không bỏ sót một chữ nào.
- Vi: Hai ông nằm nghe, | ngầm nhớ rất tường tận, | lúc tỉnh dậy chép thành quyển mà giấu kín, | **thỉnh thoảng lại giở ra đọc lại,** | **không bỏ sót một chữ nào.**

**2.19 1-3** p=0.956
- 漢 `zh2.19-0001` 景興甲申年，余外祖陳公，爲清化協鎮。
  - MT: Vào năm Kính Hưng Giáp Thân, ông ngoại tôi là Trần Công, giữ chức vụ quan cai trị tại Qinghua.
- Vi: **Năm Giáp Thân đời vua Cảnh-Hưng,** | **ông ngoại tôi là cụ Trần-Công,** | **làm Hiệp-Trấn tỉnh Thanh-Hóa,** | một viên thuộc lại ma: | g giấy Tòa đi bắt người bị kiện.

**2.19 1-5** p=0.948
- 漢 `zh2.19-0002` 一屬吏負牒勾訟人，行山中，遇一蛇當徑而卧，大如桶。
  - MT: Một viên chức mang theo giấy tờ để xử lý các vụ kiện, đang đi trên núi thì gặp một con rắn nằm ngang đường, to bằng cái thùng.
- Vi: Năm Giáp Thân đời vua Cảnh-Hưng, | ông ngoại tôi là cụ Trần-Công, | làm Hiệp-Trấn tỉnh Thanh-Hóa, | **một viên thuộc lại ma:** | **g giấy Tòa đi bắt người bị kiện.** | **Khi đi trong hẻm núi,** | **gặp mộc con rắn to bằng cái xà nhà,** | **nằm chắn ngang lối đi.**

**2.19 1-7** p=0.403
- 漢 `zh2.19-0009` 神曰：「日間弟遊山中，被小吏凌辱，計程當在此間，弟願得而甘心。」
  - MT: Thần nói: “Ban ngày, đệ đi dạo trong núi, bị một viên quan nhỏ sỉ nhục; kế hoạch của đệ là ở lại nơi này, đệ sẵn lòng chấp nhận điều đó.”
- Vi: **Vị thần kia nói:** | **“Ban ngày em đi chơi ở trong núi,** | **bị một tên tiểu-lại nó dọa-nạt nhục-nhã,** | **tính số đường đi,** | **thì bây giờ chắc nó ở trong này,** | **em muốn bắt để báo thù cho hả dạ” Thần miếu nói:** | **Sách có câu:** | Bạch long ngư phục, | khốn ư Dự-Thư (rồng trắng mặc lốt cá, bị người phường chài là Dự-Thư làm khổ).

**2.2 1-6** p=0.665
- 漢 `zh2.2-0009` 泊舟登岸，見商驚走，商呼屯兵捕得之，一訊具服。
  - MT: Cập bến lên đất, thấy người thương nhân hoảng sợ chạy trốn, người thương nhân kêu gọi binh lính bắt giữ hắn, sau khi thẩm vấn hắn liền khai hết tội.
- Vi: Hơn mười ngày nữa, | tên này cũng đến Đồng-Hới, | **neo thuyền lên bờ,** | **bỗng trông thấy X,** | **giật mình hoảng chạy.** | **X kêu lính đồn đuổi bắt được,** | **tra hỏi,** | **tên này nhận tội ngay.**

**2.20 1-3** p=0.999
- 漢 `zh2.20-0008` 麾下或笑或怒，皆咎相士。
  - MT: Dưới trướng, kẻ thì cười kẻ thì giận, tất cả đều trách móc nhà bói toán.
- Vi: Lúc bấy giờ ông Phan quần áo lam-lũ, | mày mặt nhem nhuốc, | **bọn binh sĩ người thì cười,** | **người thì tức,** | **đều la 6 người thày tướng.**

**2.22 1-4** p=0.867
- 漢 `zh2.22-0009` 漁人或攫金器以出，及外門，石犬大吼，懷金者兩目如瞽，牽不能行。
  - MT: Ngư phu hoặc cố lấy những vật bằng vàng rồi ra ngoài, đến cửa ngoài thì những con chó bằng đá gầm lên dữ dội; kẻ mang vàng thì mắt như mù, không thể kéo đi được.
- Vi: **Trong bọn có người lấy cắp một thứ đồ vàng đem ra.** | **Khi đến cửa,** | **đôi chó đá sủa ầm lên,** | **người mang vàng hai mắt quáng lên như lòa mà hình như có người kéo lại không đi ra được,** | sợ lắm, | phải quảng trả đồ vàng lại, | mới ra được.

**2.3 1-2** p=0.322
- 漢 `zh2.3-0004` 見女至，喜躍，羣猴啁哳，若相語者。
  - MT: Thấy cô gái đến, con khỉ vui mừng nhảy lên; đám khỉ khác kêu líu lo, tựa như đang trò chuyện với nhau.
- Vi: Một con Khỉ già ngồi ở trên, | to bằng thằng bé mươi lăm tuổi, | thấy cô đến, | **nó mừng nhảy múa lên.** | **Đàn Khỉ kia ríu-rít như nói với nhau,** | được một lát tan đi cả, | để cô gái ở lại với con khỉ già.

**2.4 1-3** p=1.000
- 漢 `zh2.4-0003` 黄時來岳家探兒，或抱歸家，旬日乃返。
  - MT: Huang Shi Lai đến nhà vợ để thăm con trai, đôi khi ông cũng ôm con về nhà, rồi mới quay trở lại sau vài ngày.
- Vi: Tên Hoàng X ở thôn Bảo-Lộc, | gia tư vào bực khá giả, | lấy vợ họ Nguyễn người cùng làng, | được vài năm thì vợ chết, | để lại một đứa con nhỏ, | gửi bà ngoại họ Nguyễn nuôi, | **thỉnh thoảng Hoàng lại nhà mẹ vợ thăm con,** | **đôi khi mang về nhà mươi hôm,** | **rồi lại gửi sang bà ngoại.**

**2.6 1-3** p=1.000
- 漢 `zh2.6-0038` 孫室、審、杜並登科甲，簪笏至今不絕，爲北江望族云。
  - MT: Tôn Thất, Thẩm và Đỗ đều đỗ cử nhân, dòng họ của họ từ đó vẫn tiếp tục có người đỗ đạt, được coi là một gia tộc danh giá ở Bắc Giang.
- Vi: Sau con trưởng ông Thật là Nghi 宜 cũng đỗ Tiến-Sĩ, | cha con cùng làm Thượng-Thư với nhau trong Triều, | **cháu là Quai 星 Thầm 審 Đỗ 杜 đều đỗ đại-khoa cả,** | **giòng dõi trâm anh đến giờ vẫn thịnh,** | **thành một họ to nổi tiếng ở vùng Bắc-Giang.**

## Posterior của bead trên đường MAP

833 bead; ≥ 0.9: **67.9%**, ≥ 0.95: **61.2%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 0 |  |
| [0.10, 0.20) | 1 |  |
| [0.20, 0.30) | 12 | █ |
| [0.30, 0.40) | 25 | ██ |
| [0.40, 0.50) | 22 | ██ |
| [0.50, 0.60) | 46 | ███ |
| [0.60, 0.70) | 45 | ███ |
| [0.70, 0.80) | 50 | ████ |
| [0.80, 0.90) | 66 | █████ |
| [0.90, 0.95) | 56 | ████ |
| [0.95, 0.99) | 112 | ████████ |
| [0.99, 1.00] | 398 | █████████████████████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 566/823 (68.8%), Việt 1827/2718 (67.2%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 1.1 | 21 | 85.7% | 0 |
| 1.2 | 21 | 100.0% | 0 |
| 1.3 | 13 | 69.2% | 0 |
| 1.4 | 16 | 93.8% | 0 |
| 1.5 | 27 | 66.7% | 0 |
| 1.6 | 44 | 75.0% | 0 |
| 1.7 | 49 | 83.7% | 0 |
| 1.8 | 28 | 71.4% | 1 |
| 1.9 | 12 | 100.0% | 0 |
| 1.10 | 30 | 60.0% | 1 |
| 1.11 | 13 | 30.8% | 4 |
| 1.12 | 53 | 35.8% | 11 |
| 1.13 | 62 | 61.3% | 6 |
| 2.1 | 33 | 75.8% | 1 |
| 2.2 | 10 | 30.0% | 0 |
| 2.3 | 20 | 65.0% | 2 |
| 2.4 | 31 | 61.3% | 0 |
| 2.5 | 15 | 100.0% | 0 |
| 2.6 | 38 | 60.5% | 1 |
| 2.7 | 24 | 66.7% | 0 |
| 2.8 | 8 | 100.0% | 0 |
| 2.9 | 19 | 0.0% | 10 |
| 2.10 | 14 | 71.4% | 0 |
| 2.11 | 12 | 100.0% | 0 |
| 2.12 | 28 | 42.9% | 9 |
| 2.13 | 20 | 75.0% | 3 |
| 2.14 | 26 | 76.9% | 0 |
| 2.15 | 34 | 61.8% | 0 |
| 2.16 | 42 | 76.2% | 4 |
| 2.17 | 12 | 58.3% | 0 |
| 2.18 | 9 | 66.7% | 0 |
| 2.19 | 17 | 88.2% | 0 |
| 2.20 | 12 | 100.0% | 0 |
| 2.21 | 8 | 100.0% | 0 |
| 2.22 | 12 | 66.7% | 0 |

## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)

| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |
|---|---|---|---|
| len + shape | 55.3% | 0.593 | 0.755 |
| len + hv + shape | 56.5% | 0.695 | 0.845 |
| len + chrf + hv + shape | 61.8% | 0.768 | 0.902 |
| len + emb + mtemb + shape | 69.0% | 0.941 | 0.979 |
| len + emb + mtemb + chrf + hv + shape | 67.9% | 1.000 | 1.000 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 267)

**1.6 1-1** p=0.732 (emb 0.53, mt 0.56, chrf 0.24, hv 0.20, len_abs 1.36)
- 漢 `zh1.6-0002` 父質，登進士，員其長子也。
  - MT: Phụ thân là người đỗ cử nhân, còn Viên chính là con trai cả của ông.
- Vi `vi1.6-0003` là con trưởng Ông Nghè Phạm-Chất.

**1.6 1-4** p=0.794 (emb 0.71, mt 0.87, chrf 0.35, hv 0.03, len_abs 0.03)
- 漢 `zh1.6-0013` 又年餘，先生辭去，翁怪問曰：「曩言無家，今忽何往？」
  - MT: Thêm một năm nữa, thầy xin từ biệt. Ông lão ngạc nhiên hỏi: “Trước đây nói rằng không có nhà, bây giờ đột nhiên sẽ đi đâu?”
- Vi `vi1.6-0042` Được hơn năm nữa thầy từ giã xin về.
- Vi `vi1.6-0043` Chủ nhà lấy làm lạ, hỏi:
- Vi `vi1.6-0044` “Trước kia thầy nói không có nhà.
- Vi `vi1.6-0045` Nay thầy về thì về đâu?”

**1.6 1-2** p=0.714 (emb 0.58, mt 0.68, chrf 0.21, hv 0.10, len_abs 0.25)
- 漢 `zh1.6-0033` 僕凡骨，效之必飽渠口矣。」
  - MT: Ta chỉ là kẻ phàm tục, làm theo thì chắc chắn sẽ bị no đến nghẹt thở mà thôi.
- Vi `vi1.6-0107` con là kẻ phàm trần,
- Vi `vi1.6-0108` bắt chước thầy thì vào bụng nó mất!”.

**1.6 1-3** p=0.643 (emb 0.81, mt 0.86, chrf 0.33, hv 0.00, len_abs 1.22)
- 漢 `zh1.6-0041` 又數年，有山賊漫出，其村爲賊所焚。
  - MT: Vài năm sau, có bọn cướp núi xuất hiện, làng của họ bị chúng đốt cháy.
- Vi `vi1.6-0127` Được vài năm sau,
- Vi `vi1.6-0128` có lũ giặc núi tràn ra,
- Vi `vi1.6-0129` làng bị giặc đốt,

**1.7 1-1** p=0.885 (emb 0.66, mt 0.66, chrf 0.22, hv 0.19, len_abs 1.36)
- 漢 `zh1.7-0031` 歲三四往，盡金之半，得錢巨萬矣。
  - MT: Ba bốn năm trôi qua, tiền trong túi cạn mất một nửa, nhưng anh ta đã kiếm được một số tiền vô cùng lớn.
- Vi `vi1.7-0103` Mới bán hết nửa số vàng đã được số tiền hàng ức vạn.

**1.8 1-3** p=0.893 (emb 0.59, mt 0.75, chrf 0.22, hv 0.00, len_abs 1.78)
- 漢 `zh1.8-0007` 頃而虎産，雄虎喜弄其子，雌虎委頓伏卧，若不勝倦。
  - MT: Một lúc sau, con hổ sinh con. Con hổ đực vui vẻ chơi đùa với con mình, còn con hổ cái thì nằm yên, trông như kiệt sức không còn sức lực nữa.
- Vi `vi1.8-0024` Hồ đực vui mừng vờn mãi con.
- Vi `vi1.8-0025` Hồ cái nằm lả xuống,
- Vi `vi1.8-0026` hình như mệt quá lắm.

**1.11 1-3** p=0.196 (emb 0.47, mt 0.40, chrf 0.01, hv 0.00, len_abs 2.61)
- 漢 `zh1.11-0013` 蘭池搔首曰：「余婦人也。」
  - MT: Lan Trì gãi đầu nói: “Ta là phụ nữ mà.”
- Vi `vi1.11-0026` Quan hỏi lão mới rõ duyên cớ,
- Vi `vi1.11-0027` bèn chia gia-sản làm đòi,
- Vi `vi1.11-0028` mỗi con một nửa.

**1.12 1-1** p=0.816 (emb 0.76, mt 0.81, chrf 0.17, hv 0.06, len_abs 0.97)
- 漢 `zh1.12-0019` 偷方與妻燈下點銀歡笑，自謂高手。
  - MT: Kẻ trộm cùng vợ mình ngồi dưới ánh đèn, cười vui vẻ trong lúc chế tạo vàng giả, tự xem mình là bậc thầy.
- Vi `vi1.12-0066` thấy tên trộm đang đếm bạc với vợ ở dưới đèn và vui cười tự đắc là tay tài bợm lắm.

**1.12 1-7** p=0.725 (emb 0.77, mt 0.85, chrf 0.35, hv 0.10, len_abs 1.20)
- 漢 `zh1.12-0020` 客披窗而笑，偷驚問是誰，客曰：「弟偷也，聞兄獲大利，來求分矣。」
  - MT: Vị khách đứng bên cửa sổ cười, kẻ trộm hoảng sợ hỏi là ai. Vị khách nói: “Tôi chính là kẻ trộm đây. Nghe nói anh đã kiếm được nhiều lợi, nên tôi đến xin chia sẻ một phần.”
- Vi `vi1.12-0067` Khách đầy tung cửa sổ ra mà cười.
- Vi `vi1.12-0068` Tên trộm giật mình hỏi:
- Vi `vi1.12-0069` Ai đó?
- Vi `vi1.12-0070` Khách thưa:
- Vi `vi1.12-0071` Em là kẻ trộm!
- Vi `vi1.12-0072` Nghe anh mới quớ được món to,
- Vi `vi1.12-0073` đến xin chia phần đây!.

**1.12 1-0** p=0.467
- 漢 `zh1.12-0032` 我誓不爲此五年矣，爲君之故，不覺復弄技耳，君何必學也！
  - MT: Ta thề rằng sẽ không làm việc này nữa trong năm năm tới; vì ngài mà ta không hay rằng mình lại bắt đầu luyện tập kỹ năng ấy. Ngài sao cần phải học chứ!

**1.13 0-1** p=0.568
- Vi `vi1.13-0039` Mà người ta đã biết trước rằng hễ ông ra thì thế nào cũng làm cho thiên hạ bình yên theo chính thống,

**2.2 1-3** p=0.850 (emb 0.74, mt 0.90, chrf 0.45, hv 0.08, len_abs 0.73)
- 漢 `zh2.2-0004` 即見魚鼓浪而行，疾如箭，視魚長約百餘丈。
  - MT: Ngay lập tức thấy con cá ấy vùng vẫy trong sóng, di chuyển nhanh như mũi tên; chiều dài của con cá khoảng hơn một trăm trượng.
- Vi `vi2.2-0018` Bỗng thấy con cá vùng sóng bơi đi,
- Vi `vi2.2-0019` nhanh như tên,
- Vi `vi2.2-0020` nhìn thân cá dài có đến hơn trăm trượng.

**2.2 1-5** p=0.610 (emb 0.67, mt 0.67, chrf 0.37, hv 0.28, len_abs 0.81)
- 漢 `zh2.2-0008` 船主害商分貨，順流而行，十餘日亦抵洞海。
  - MT: Chủ thuyền chiếm lấy phần hàng của thương nhân, rồi tiếp tục đi xuôi dòng; sau hơn mười ngày cũng đến được Động Hải.
- Vi `vi2.2-0034` Tên chủ thuyền đã giết được X rồi,
- Vi `vi2.2-0035` mới chia nhau các hàng hóa,
- Vi `vi2.2-0036` rồi thuận buồm vượt bể.
- Vi `vi2.2-0037` Hơn mười ngày nữa,
- Vi `vi2.2-0038` tên này cũng đến Đồng-Hới,

**2.4 1-8** p=0.574 (emb 0.68, mt 0.82, chrf 0.26, hv 0.22, len_abs 1.31)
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

**2.4 1-4** p=0.763 (emb 0.56, mt 0.80, chrf 0.25, hv 0.16, len_abs 0.39)
- 漢 `zh2.4-0029` 黄回，夜抵里門，虎卒至，含去。
  - MT: Hoàng quay trở lại, đến cổng làng vào ban đêm, bọn lính hổ đến và bắt giữ ông ta mang đi.
- Vi `vi2.4-0101` Khi được tha,
- Vi `vi2.4-0102` Hoàng đi đêm về.
- Vi `vi2.4-0103` Lúc tới cổng làng,
- Vi `vi2.4-0104` bỗng hổ đâu nhẩy đến tha đi.

**2.6 1-1** p=0.308 (emb 0.70, mt 0.76, chrf 0.34, hv 0.00, len_abs 0.73)
- 漢 `zh2.6-0005` 問來何遲？
  - MT: Hỏi tại sao đến muộn?
- Vi `vi2.6-0021` Sao đến chậm thế?

**2.9 0-1** p=0.664
- Vi `vi2.9-0001` Bà tiết-phụ đây là vợ Ông Cử-nhân họ Nguyễn ở làng Thạch-Thán.

**2.9 0-1** p=0.425
- Vi `vi2.9-0008` chỉ nỗi hai bên cha mẹ sớm tối biết trông cậy vào ai thôi!”

**2.9 1-2** p=0.291 (emb 0.35, mt 0.41, chrf 0.05, hv 0.00, len_abs 0.11)
- 漢 `zh2.9-0005` 時余守國威，親往其門，見御賜金匾「欽賜節婦」四字焜煌。
  - MT: Vào thời điểm ấy, tôi đang giữ chức vụ quan trọng, đã tự mình đến nhà bà, và thấy tấm biển vàng do hoàng đế ban tặng, trên đó có ghi bốn chữ “Nữ tiết được hoàng đế ban tặng”, rất lộng lẫy.
- Vi `vi2.9-0012` mọi việc phụng dưỡng khi sống,
- Vi `vi2.9-0013` ma chay khi chết,

**2.9 1-2** p=0.529 (emb 0.37, mt 0.37, chrf 0.10, hv 0.00, len_abs 0.32)
- 漢 `zh2.9-0012` 忽焉玉軫拋，鏡影孤，悲火燒心，五内崩裂，顧瞻几席，徘徊庭院，拂拭床席，觸處皆殞涕傷心事也。
  - MT: Bỗng nhiên, chiếc vòng ngọc rơi xuống; bóng trong gương cũng biến mất. Nỗi buồn thiêu đốt trái tim, tâm hồn như vỡ vụn. Nhìn quanh căn phòng, lang thang trong sân, lau chùi giường chiếu; mọi nơi đều khiến người ta rơi lệ, đau khổ vô hạn.
- Vi `vi2.9-0016` Quan Phủ Huyện sở tại tâu rõ việc bà lên vua biết,
- Vi `vi2.9-0017` bà đặc cách được đội ơn tinh biều.

**2.9 1-0** p=0.536
- 漢 `zh2.9-0016` 嗚呼！
  - MT: Ôi thôi!

**2.12 0-1** p=0.422
- Vi `vi2.12-0014` thật là tài sắc vẹn toàn.

**2.12 1-4** p=0.496 (emb 0.53, mt 0.68, chrf 0.26, hv 0.25, len_abs 3.64)
- 漢 `zh2.12-0009` 公叩其姓名，則蓮湖郡君之女也。
  - MT: Ngài hỏi tên cô ấy, thì biết đó chính là con gái của quận chúa Liên Hồ.
- Vi `vi2.12-0037` Mụ vừa khóc vừa lễ,
- Vi `vi2.12-0038` cụ tôi hỏi họ tên,
- Vi `vi2.12-0039` thì ra là cô gái con Quận-Công Liên-Hồ;
- Vi `vi2.12-0040` cụ tôi hỏi vì sao lại đến nỗi thế,

**2.12 1-0** p=0.705
- 漢 `zh2.12-0021` 王牆作胡婦，西子隨鴟夷，究竟都無好處。
  - MT: Vương Tường trở thành phụ nữ dân tộc Hồ, Tây Tử theo Ngô Di, cuối cùng đều chẳng có gì tốt đẹp.

**2.15 1-4** p=0.581 (emb 0.74, mt 0.80, chrf 0.35, hv 0.00, len_abs 0.19)
- 漢 `zh2.15-0004` 父母兄弟不敢近，乃構小茅屋於村外路旁以居女，給以衣食。
  - MT: Cha mẹ và anh em không dám lại gần, bèn dựng một túp lều nhỏ bên lề đường ngoài làng để cô gái ở, đồng thời cung cấp quần áo và thức ăn cho cô.
- Vi `vi2.15-0010` Cha mẹ anh em không dám ở gần,
- Vi `vi2.15-0011` mới làm một cái nhà tranh ở dia đường ngoài làng cho cô ở,
- Vi `vi2.15-0012` và cho cơm ăn áo mặc tử-tế.
- Vi `vi2.15-0013` Cô ra ở đấy được hơn một năm.

**2.15 1-2** p=0.846 (emb 0.73, mt 0.73, chrf 0.49, hv 0.11, len_abs 0.46)
- 漢 `zh2.15-0014` 十日後，家人馳報中選。
  - MT: Mười ngày sau, người nhà vội vàng báo tin ông đã trúng tuyển.
- Vi `vi2.15-0048` Mười ngày sau,
- Vi `vi2.15-0049` người hầu tớ chạy về báo tin đỗ,

**2.16 1-7** p=0.718 (emb 0.69, mt 0.78, chrf 0.35, hv 0.08, len_abs 2.71)
- 漢 `zh2.16-0003` 生隨旁呆視，美女出寺上輿，生又徘徊其側，輿夫叱不去，鞭之始退。
  - MT: Chàng trai đứng nhìn một cách ngây người bên cạnh; khi cô gái xinh đẹp rời khỏi chùa và lên kiệu, chàng lại tiếp tục đứng lảng vảng bên cạnh. Người kéo kiệu quát mắng nhưng chàng không đi, phải đến khi bị đánh mới rời đi.
- Vi `vi2.16-0014` Sinh đi theo ở bên,
- Vi `vi2.16-0015` ngây người nhìn mãi.
- Vi `vi2.16-0016` Cô gái ra khỏi chùa lên kiệu,
- Vi `vi2.16-0017` Sinh cứ quanh-quần ở bên,
- Vi `vi2.16-0018` lũ phu khiêng kiệu thét cũng không đi,
- Vi `vi2.16-0019` phải cầm roi đánh mới chịu lui,
- Vi `vi2.16-0020` và nghe thấy cô gái trong kiệu thét hầu tớ rằng:

**2.16 1-2** p=0.735 (emb 0.71, mt 0.71, chrf 0.28, hv 0.10, len_abs 1.50)
- 漢 `zh2.16-0017` 生搥牀而笑。
  - MT: Chàng vỗ giường cười.
- Vi `vi2.16-0077` Sinh không trả lời,
- Vi `vi2.16-0078` cứ vỗ giường mà cười ròn.

**2.18 1-5** p=0.845 (emb 0.64, mt 0.77, chrf 0.25, hv 0.06, len_abs 0.81)
- 漢 `zh2.18-0009` 某起視，則熊頸斷，虎腸出，死於巖下。
  - MT: Khi người kia ngẩng đầu lên, thì thấy cổ con gấu đã gãy, ruột con hổ lòi ra ngoài; cả hai đều chết dưới tảng đá.
- Vi `vi2.18-0028` Được một lúc thấy im cả,
- Vi `vi2.18-0029` X dạy xem thì gấu đứt cổ,
- Vi `vi2.18-0030` mà hổ lòi ruột,
- Vi `vi2.18-0031` cả 2 cùng chết ở dưới chân núi.
- Vi `vi2.18-0032` S-1

**2.19 1-7** p=0.403 (emb 0.67, mt 0.74, chrf 0.24, hv 0.16, len_abs 0.81)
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
