# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 59 | 444 |
| 2 | 34 | 239 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` +1.09, `len_abs` -1.60, `emb` +0.73, `emb_m` +1.19, `mt` +0.32, `mt_m` +0.35, `chrf` +0.46, `chrf_m` +0.40, `hv` +0.42, `hv_m` +0.25, `hv_mass` +0.98, `ent_hit` +0.20, `ent_miss` -1.21, `num_hit` +0.26, `num_miss` -0.09, `cut_mid` +0.45, `a_gt1` -0.04, `t11` +1.43, `t12` -1.60, `t13` -0.16, `t14` +0.00, `t15` +0.00, `t16` +0.00, `t17` +0.00, `t18` -0.36, `t19` +0.00, `t110` +0.00, `t111` +0.00, `t112` +0.00, `t113` +0.00, `t114` +0.00, `t115` +0.00, `t116` +0.00, `t21` -0.13, `t22` -0.53, `t23` -0.24, `t24` +0.00, `t25` +0.00, `t26` -0.17, `t27` -0.25, `t28` +0.73, `t29` +0.00, `t210` +0.00, `t211` +0.00, `t212` +0.00, `t213` +0.00, `t214` +0.00, `t215` +0.00, `t216` +0.00, `t31` +0.22, `t32` -0.19, `t33` +0.00, `t34` +0.00, `t35` +0.00, `t36` +0.00, `t37` +0.00, `t38` -0.15, `t39` +0.00, `t310` +0.00, `t311` +0.00, `t312` +0.00, `t313` +0.00, `t314` +0.00, `t315` +0.00, `t316` +0.00, bias -4.50

Prior Hán-first cố định (cộng vào logit, đơn vị thô): `a_gt1` -1.00, `cut_mid` +1.50 — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).

## Kiểu bead (đường MAP)

Hàng = câu Hán (a) × vế Việt (b).

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-1 | 136 | 60.7% | 0.881 |
| 2-8 | 17 | 7.6% | 0.711 |
| 2-1 | 8 | 3.6% | 0.758 |
| 3-6 | 7 | 3.1% | 0.377 |
| 0-1 | 6 | 2.7% | 0.634 |
| 3-4 | 6 | 2.7% | 0.405 |
| 1-0 | 6 | 2.7% | 0.385 |
| 2-4 | 5 | 2.2% | 0.407 |
| 3-5 | 5 | 2.2% | 0.376 |
| 3-7 | 4 | 1.8% | 0.527 |
| 1-5 | 3 | 1.3% | 0.853 |
| 1-7 | 3 | 1.3% | 0.490 |
| 3-1 | 3 | 1.3% | 0.700 |
| 1-3 | 2 | 0.9% | 0.633 |
| 1-6 | 2 | 0.9% | 0.625 |
| 1-4 | 2 | 0.9% | 0.481 |
| 2-5 | 2 | 0.9% | 0.589 |
| 1-8 | 2 | 0.9% | 0.607 |
| 2-3 | 1 | 0.4% | 0.627 |
| 2-7 | 1 | 0.4% | 0.710 |
| 3-3 | 1 | 0.4% | 0.417 |
| 2-6 | 1 | 0.4% | 0.741 |
| 3-2 | 1 | 0.4% | 0.216 |

## Tách thêm ở ；

Hàng có câu Hán chứa ； bên trong: 0; thử tách (1 câu Hán, ≥ 2 vế Việt): 0; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): **0**.

## Đảo thứ tự (swap) và Việt thừa (đề xuất 5)

Liên kết phi đơn điệu tách khỏi DP: **0** (hàng 1-0 của câu Hán + hàng 0-1 của vế Việt, `tag: swap`). Vùng 校勘記 "bản Việt dài hơn": 0; hàng 0-1 gắn `vi_extra`: 0.


## Cắt giữa câu Việt

182/218 hàng có Việt (83.5%) bắt đầu hoặc kết thúc giữa một câu Việt (ở dấu phẩy / chấm phẩy / hai chấm).

### 20 ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng

**1.1 1-1** p=0.994
- 漢 `zh1.1-0018` 無心是道。
  - MT: Vô tâm chính là đạo.
- Vi: Lại hỏi: | Hàng đại đức xưa nói: | **“Vô tâm tức là đạo”,** | đúng chăng?

**1.1 1-1** p=1.000
- 漢 `zh1.1-0043` 本來無垢淨。
  - MT: Vốn dĩ chẳng có gì trong sạch.
- Vi: **Xưa nay không bẩn, sạch, Bẩn,** | sạch đều hư danh.

**1.1 2-3** p=0.627
- 漢 `zh1.1-0060` 問水潦和尙。
  - MT: Hỏi thiền sư Thủy Lạo.
- 漢 `zh1.1-0061` 初參馬祖。
  - MT: Lần đầu đến tham học với Mã Tổ.
- Vi: Sư quát lên, | **và đi ra.** | **Hỏi:** | **Hòa thượng Thủy Lạo lần đầu tiên đến tham bái Mã Tổ,** | hỏi về ý nghĩa việc “từ phương Tây tới”.

**1.1 1-1** p=0.792
- 漢 `zh1.1-0090` 口說不是身逢。
  - MT: Nói thì biết, nhưng chưa từng trải qua.
- Vi: Sư đáp: | **Miệng nói không bằng mình gặp.**

**1.1 1-1** p=0.900
- 漢 `zh1.1-0104` 如何是法身。
  - MT: Pháp thân là gì?
- Vi: Lại hỏi: | **Thế nào là Pháp thân?**

**1.1 1-1** p=0.993
- 漢 `zh1.1-0107` 月下喜三人。
  - MT: Vui mừng có ba người dưới ánh trăng.
- Vi: Bên ao thấy một đôi, | **Dưới trăng vui ba người.**

**1.1 2-1** p=0.761
- 漢 `zh1.1-0114` 問。
  - MT: Hỏi.
- 漢 `zh1.1-0115` 世尊道。
  - MT: Thế Tôn dạy.
- Vi: **Hỏi: Phật Thế Tôn nói:** | “Suốt bốn mươi chín năm nay, | ta chưa hề nói một tiếng nào”, | thế thì mười hai phận giáo do đâu mà có?

**1.1 1-1** p=0.816
- 漢 `zh1.1-0125` 大廈一夜眠。
  - MT: Tòa nhà ngủ yên suốt một đêm.
- Vi: **Một đêm cùng ngủ nhà to,** | Gặp con sông rộng chung đò cùng sang.

**1.1 1-1** p=0.712
- 漢 `zh1.1-0149` 水中葚味。
  - MT: Vị của quả mọng dưới nước.
- Vi: **Vị muối trong nước biển,** | Sắc keo giữa màu xanh.

**1.1 1-1** p=0.887
- 漢 `zh1.1-0159` 君王下軾鬬蛙池。
  - MT: Vua xuống xe để đấu với ếch bên hồ.
- Vi: Sư đáp: | **Vua chúa xuống xe chào ếch bướng.**

**1.1 1-1** p=0.515
- 漢 `zh1.1-0167` 云會麽。
  - MT: Mây có gặp nhau không?
- Vi: Sư im lặng giây lâu, hỏi: | **Đã hiểu chưa?**

**1.1 1-1** p=0.872
- 漢 `zh1.1-0171` 汝有色身麼進云。
  - MT: Ngươi có thân xác màu sắc chứ, hãy vào mây đi.
- Vi: Sư nói: | **Người có sắc thân không?**

**1.2 1-1** p=1.000
- 漢 `zh1.2-0010` 是生滅法。
  - MT: Đó chính là quy luật sinh diệt.
- Vi: Muôn vật vô thường, | **Ấy sinh diệt pháp**

**1.2 1-1** p=1.000
- 漢 `zh1.2-0022` 舉生滅滅已。
  - MT: Giơ tay lên, mọi sự sinh diệt đều chấm dứt.
- Vi: Trúc Thiên dịch Dẫn cổ: | **Sinh diệt diệt hết,** | Tịch diệt là vui Sư nói: | Uyên Minh chau mày làm gì?

**1.2 1-1** p=0.990
- 漢 `zh1.2-0034` 頌日。
  - MT: Tán ngợi mặt trời.
- Vi: **Tụng rằng:** | Quán thân thực tướng, | Quán Phật thế thôi Tìm kim dưới đất, | Ngửa mặt nhìn trời.

**1.2 1-1** p=0.999
- 漢 `zh1.2-0035` 觀身實相。
  - MT: Quan sát bản chất thực sự của thân.
- Vi: Tụng rằng: | **Quán thân thực tướng,** | Quán Phật thế thôi Tìm kim dưới đất, | Ngửa mặt nhìn trời.

**1.2 2-6** p=0.741
- 漢 `zh1.2-0043` 處處眠時獨自行。
  - MT: Mọi nơi lúc ngủ đều đi một mình.
- 漢 `zh1.2-0044` 不管夜闌猶夢裏。
  - MT: Dù đêm khuya vẫn như trong mộng.
- Vi: Cao giọng để im đi, | **Bỏ bánh mà ăn bột.** | **Tụng rằng:** | **Đạo thì múa lưỡi trộ sinh linh,** | **Khắp chốn giấc say,** | **việc tự mình.** | **Chẳng kể suốt đêm còn mộng mị,** | Lầu son chuông đã giục tàn canh.

**1.2 1-1** p=0.866
- 漢 `zh1.2-0056` 動在汝邊。
  - MT: Sự chuyển động ở bên ngươi.
- Vi: Hai phía đều chẳng động, | **Động ở phía nhà ngươi.**

**1.2 2-8** p=0.800
- 漢 `zh1.2-0072` 頌日。
  - MT: Tán ngợi mặt trời.
- 漢 `zh1.2-0073` 寶鏡緘封一向前提撕妍醜自俱全破將卻負鎔來意只許清光自在懸舉老子曰寵辱若驚拈云手中巧畫千般物。
  - MT: Gương báu được niêm phong, từ trước đã sẵn đủ vẻ đẹp lẫn xấu xí; dù phá vỡ nó đi cũng chỉ mang theo ý nghĩa của sự hủy diệt mà thôi. Chỉ nên để ánh sáng trong trẻo tự do lơ lửng mà thôi. Lão Tử nói: Danh vọng hay sỉ nhục đều khiến người ta kinh ngạc; trong bàn tay khéo léo ấy, có thể vẽ ra muôn vàn vật thể.
- Vi: **Phong gói trình lên một tấm gương.** | **Nhắc cho xấu đẹp đủ đôi đường.** | **Đập đi nỡ phụ người trao tặng,** | **Tự tại treo cao vẻ rõ ràng.** | **Huệ Chi dịch Dẫn cổ:** | **Lão Tử nói:** | **“Vinh nhục đều sợ như nhau” Sư nói:** | **Tay khéo vẽ nên ngàn sự vật,** | Lòng càng thêm nẩy vạn lo âu.

**1.2 3-6** p=0.244
- 漢 `zh1.2-0113` 龍女八歲成佛又作麽生師云龍女十八變汝與老僧試一變看。
  - MT: Nữ Long tám tuổi đã thành Phật, vậy còn phải tái sinh nữa sao? Thầy nói: Nữ Long có mười tám hóa thân, ngươi hãy thử biến hóa một lần xem với lão sư đi.
- 漢 `zh1.2-0114` 尼曰變得只是野狐精師乃打趂師云是即是猶滯一線道。
  - MT: Ni nói: “Nếu biến thành thì cũng chỉ là yêu quái cáo mà thôi.” Sư liền đuổi đi và nói rằng đó vẫn còn là việc lưu lạc trên con đường tu hành.
- 漢 `zh1.2-0115` 頌日。
  - MT: Tán dương mặt trời.
- Vi: Sư nói: | **– Ánh trăng chẳng phải là sinh kế một nhà.** | **Vị hành giả lại hỏi:** | **“Thế nào là Phật?”.** | **Sư bèn đánh ông ta.** | **Ông ta cũng đánh lại.** | **Sư nói:** | “Ngươi đánh ta là có đạo lý.

## Posterior của bead trên đường MAP

224 bead; ≥ 0.9: **43.8%**, ≥ 0.95: **37.9%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 0 |  |
| [0.10, 0.20) | 3 | █ |
| [0.20, 0.30) | 13 | ███ |
| [0.30, 0.40) | 17 | █████ |
| [0.40, 0.50) | 15 | ████ |
| [0.50, 0.60) | 9 | ██ |
| [0.60, 0.70) | 21 | ██████ |
| [0.70, 0.80) | 19 | █████ |
| [0.80, 0.90) | 29 | ████████ |
| [0.90, 0.95) | 13 | ███ |
| [0.95, 0.99) | 30 | ████████ |
| [0.99, 1.00] | 55 | ███████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 113/307 (36.8%), Việt 167/537 (31.1%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 1.1 | 138 | 41.3% | 4 |
| 1.2 | 86 | 47.7% | 8 |

## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)

| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |
|---|---|---|---|
| len + shape | 35.5% | 0.297 | 0.365 |
| len + hv + shape | 56.0% | 0.550 | 0.640 |
| len + chrf + hv + shape | 54.7% | 0.594 | 0.702 |
| len + emb + mtemb + shape | 60.7% | 0.569 | 0.673 |
| len + emb + mtemb + chrf + hv + shape | 43.8% | 1.000 | 1.000 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 126)

**1.1 1-1** p=0.667 (emb 0.48, mt 0.57, chrf 0.00, hv 0.27, len_abs 0.47)
- 漢 `zh1.1-0012` 師云。
  - MT: Thầy nói.
- Vi `vi1.1-0011` Sư đáp:

**1.1 2-1** p=0.802 (emb 0.74, mt 0.86, chrf 0.35, hv 0.21, len_abs 0.84)
- 漢 `zh1.1-0023` 若他說無心是道。
  - MT: Nếu người ấy nói rằng vô tâm chính là đạo.
- 漢 `zh1.1-0024` 卽一切草木皆是道。
  - MT: Tức là tất cả cỏ cây đều chính là Đạo.
- Vi `vi1.1-0027` Nếu họ bảo “Vô tâm là đạo” thì tất cả cây cỏ đều là đạo cả sao?

**1.1 3-6** p=0.616 (emb 0.63, mt 0.82, chrf 0.29, hv 0.18, len_abs 0.38)
- 漢 `zh1.1-0034` 師曰。
  - MT: Thầy nói:
- 漢 `zh1.1-0035` 爬疥非他疥饑飡只汝飡進云如何是清淨法身。
  - MT: Bò trên vết ngứa chẳng phải là vết ngứa khác, đói khát chỉ có mình ngươi mới biết. Vậy thì làm sao gọi được là thân Pháp thanh tịnh?
- 漢 `zh1.1-0036` 師日。
  - MT: Thầy nói:
- Vi `vi1.1-0048` Sư đáp:
- Vi `vi1.1-0049` Gãi ngứa phải đâu ngứa của người,
- Vi `vi1.1-0050` Đói ăn chính thật bụng nhà ngươi.
- Vi `vi1.1-0051` Lại hỏi:
- Vi `vi1.1-0052` Thế nào là thanh tịnh Pháp thân?
- Vi `vi1.1-0053` Sư đáp:

**1.1 1-1** p=0.889 (emb 0.63, mt 0.63, chrf 0.41, hv 0.00, len_abs 0.27)
- 漢 `zh1.1-0037` 出入牛洩內。
  - MT: Ra vào trong khe nứt của con bò.
- Vi `vi1.1-0054` Ra vào trong nước đái trâu,

**1.1 1-1** p=0.806 (emb 0.46, mt 0.44, chrf 0.00, hv 0.00, len_abs 0.28)
- 漢 `zh1.1-0067` 進云。
  - MT: Tiến Vân.
- Vi `vi1.1-0098` Lại hỏi:

**1.1 3-4** p=0.232 (emb 0.76, mt 0.77, chrf 0.28, hv 0.26, len_abs 0.33)
- 漢 `zh1.1-0077` 僧禮退。
  - MT: Tu sĩ lễ bái rồi rút lui.
- 漢 `zh1.1-0078` 問啓咨上士。
  - MT: Kính hỏi sĩ quan cấp cao.
- 漢 `zh1.1-0079` 靑靑翠竹總是法身。
  - MT: Trúc xanh mướt luôn là pháp thân.
- Vi `vi1.1-0118` lui ra.
- Vi `vi1.1-0119` Hỏi: – Dám bạch Thượng sĩ:
- Vi `vi1.1-0120` “Trúc xanh biêng biếc,
- Vi `vi1.1-0121` Thảy đều pháp thân”,

**1.1 2-8** p=0.860 (emb 0.57, mt 0.77, chrf 0.36, hv 0.23, len_abs 0.79)
- 漢 `zh1.1-0080` 是否師云沙彌昨日飱溪笋莫是如今汝法身進云鬱鬱黃花無非般若意作麽生。
  - MT: Liệu thầy có nói rằng hôm qua Tỳ Sa Mị đã ăn măng bên suối, chẳng lẽ bây giờ pháp thân của ngươi lại trở thành cảnh non xanh um tùm, hoa vàng rực rỡ; tất cả đều là biểu hiện của ý nghĩa Bát Nhã sao?
- 漢 `zh1.1-0081` 師云。
  - MT: Thầy nói:
- Vi `vi1.1-0122` đúng chăng?
- Vi `vi1.1-0123` Sư đáp:
- Vi `vi1.1-0124` Sa Di măng suối chén ngày xưa,
- Vi `vi1.1-0125` Nào phải pháp thân người hiện giờ.
- Vi `vi1.1-0126` Lại hỏi:
- Vi `vi1.1-0127` “Rực rỡ hoa vàng,
- Vi `vi1.1-0128` đều là bát nhã” ý nghĩa thế nào?”
- Vi `vi1.1-0129` Sư đáp:

**1.1 1-1** p=0.829 (emb 0.67, mt 0.71, chrf 0.28, hv 0.00, len_abs 1.13)
- 漢 `zh1.1-0085` 月落無妨澗底深。
  - MT: Trăng lặn cũng chẳng sao, dưới khe sâu thẳm.
- Vi `vi1.1-0141` Trăng chìm tận đáy,

**1.1 1-1** p=0.748 (emb 0.62, mt 0.55, chrf 0.00, hv 0.17, len_abs 1.07)
- 漢 `zh1.1-0088` 意作麽生。
  - MT: Ý muốn sống như thế nào?
- Vi `vi1.1-0146` đó là ý gì?

**1.1 1-1** p=0.721 (emb 0.48, mt 0.77, chrf 0.00, hv 0.27, len_abs 0.47)
- 漢 `zh1.1-0089` 師云。
  - MT: Thầy nói:
- Vi `vi1.1-0147` Sư đáp:

**1.1 2-1** p=0.761 (emb 0.56, mt 0.72, chrf 0.37, hv 0.44, len_abs 0.14)
- 漢 `zh1.1-0114` 問。
  - MT: Hỏi.
- 漢 `zh1.1-0115` 世尊道。
  - MT: Thế Tôn dạy.
- Vi `vi1.1-0185` Hỏi: Phật Thế Tôn nói:

**1.1 3-7** p=0.284 (emb 0.65, mt 0.73, chrf 0.30, hv 0.25, len_abs 0.47)
- 漢 `zh1.1-0126` 長江同渡船。
  - MT: Thuyền đò qua sông Dương Tử.
- 漢 `zh1.1-0127` 進云如何是古佛心師云盡道滿城無國艷。
  - MT: Tiến Vân thế nào mới là tâm của Phật cổ? Sư Vân nói rằng khắp thành không có gì đẹp bằng.
- 漢 `zh1.1-0128` 不知朱戶有嬋娟。
  - MT: Không biết phòng đỏ có cô gái xinh đẹp.
- Vi `vi1.1-0201` Gặp con sông rộng chung đò cùng sang.
- Vi `vi1.1-0202` Lại hỏi:
- Vi `vi1.1-0203` – Thế nào là tâm của cổ Phật?
- Vi `vi1.1-0204` Sư đáp:
- Vi `vi1.1-0205` Đều bảo khắp thành không quốc sắc,
- Vi `vi1.1-0206` Hay đâu cửa tía có thuyền quyên.
- Vi `vi1.1-0207` Lại hỏi:

**1.1 3-5** p=0.391 (emb 0.65, mt 0.59, chrf 0.16, hv 0.38, len_abs 3.16)
- 漢 `zh1.1-0134` 進云。
  - MT: Tiến vân.
- 漢 `zh1.1-0135` 恁麼則無識亦無知。
  - MT: Như vậy thì chẳng có nhận thức cũng chẳng có hiểu biết.
- 漢 `zh1.1-0136` 師云。
  - MT: Thầy nói.
- Vi `vi1.1-0225` – Thế nào là “vô thức cũng vô tri”?
- Vi `vi1.1-0226` Sư đáp:
- Vi `vi1.1-0227` Khổng Nhân chưa trình rõ,
- Vi `vi1.1-0228` Tài “thức” ngựa “truy phong”;
- Vi `vi1.1-0229` Tiết Chúc hẳn khó lòng,

**1.1 1-1** p=0.601 (emb 0.50, mt 0.47, chrf 0.39, hv 0.67, len_abs 0.28)
- 漢 `zh1.1-0139` 如何上士家風。
  - MT: Làm thế nào để có được phong cách gia đình của người quý tộc?
- Vi `vi1.1-0238` Gia phong của Thượng sĩ thế nào?

**1.1 1-6** p=0.635 (emb 0.64, mt 0.71, chrf 0.28, hv 0.34, len_abs 0.72)
- 漢 `zh1.1-0155` 夜雪紛紛月色天進云逸多不修定慧爲什麼成佛無疑。
  - MT: Tuyết rơi dày đặc giữa đêm, trăng sáng chiếu khắp bầu trời. Tiến Vân dù không tu tập trí tuệ nhưng vẫn chứng Phật, điều này thật không nghi ngờ gì.
- Vi `vi1.1-0259` Tuyết đêm lất phất dưới bầu trời trăng.
- Vi `vi1.1-0260` Lại hỏi:
- Vi `vi1.1-0261` Dật Đa không tu định tuệ,
- Vi `vi1.1-0262` tại sao vẫn thành Phật như thường?
- Vi `vi1.1-0263` Sư đáp:
- Vi `vi1.1-0264` Trên cây,

**1.1 3-5** p=0.559 (emb 0.62, mt 0.78, chrf 0.29, hv 0.24, len_abs 1.39)
- 漢 `zh1.1-0156` 師云。
  - MT: Thầy nói.
- 漢 `zh1.1-0157` 紅桃樹上眞時節黃菊籬邊不是春進云坐禪習定時如何。
  - MT: Trên cây hoa hồng, đúng mùa thì hoa cúc vàng nở bên hàng rào; chẳng phải là mùa xuân sao? Khi ngồi thiền, tu tập chánh niệm thì sao?
- 漢 `zh1.1-0158` 師云。
  - MT: Thầy nói:
- Vi `vi1.1-0265` đào thắm đúng kỳ,
- Vi `vi1.1-0266` Cúc vàng bên dậu chắc gì đã xuân.
- Vi `vi1.1-0267` Lại hỏi:
- Vi `vi1.1-0268` Ngồi thiền tập định thì thế nào?
- Vi `vi1.1-0269` Sư đáp:

**1.1 2-8** p=0.657 (emb 0.68, mt 0.74, chrf 0.32, hv 0.27, len_abs 0.17)
- 漢 `zh1.1-0160` 進云不坐禪定時如何師云自適江湖范蠡舟問欲達無生路須知識本源。
  - MT: Nếu Tiến Vân không ngồi thiền để đạt trạng thái tĩnh tâm thì sao? Sư nói: Hãy sống tự tại như Phạm Lãi giữa dòng sông nước. Muốn tìm con đường thoát khỏi vòng luân hồi, cần phải hiểu rõ nguồn gốc của tri thức.
- 漢 `zh1.1-0161` 如何是本源。
  - MT: Bản nguyên là gì?
- Vi `vi1.1-0271` Lại hỏi:
- Vi `vi1.1-0272` Không ngồi thiền tập định thì thế nào?
- Vi `vi1.1-0273` Sư đáp:
- Vi `vi1.1-0274` Thuyền Phạm Lãi sông hồ thỏa thích.
- Vi `vi1.1-0275` Hỏi: “Muốn đạt đến đường vô sinh,
- Vi `vi1.1-0276` cần biết rõ cội nguồn”.
- Vi `vi1.1-0277` Thế nào là cội nguồn?
- Vi `vi1.1-0278` Sư đáp:

**1.1 1-0** p=0.658
- 漢 `zh1.1-0162` 師云。
  - MT: Thầy nói: “Vua xuống thuyền để đấu với ếch trong hồ. Có người hỏi rằng khi đang thiền định thì sao? Thầy đ

**1.1 1-1** p=0.423 (emb 0.46, mt 0.45, chrf 0.00, hv 0.00, len_abs 0.28)
- 漢 `zh1.1-0168` 進云。
  - MT: Tiến Vân.
- Vi `vi1.1-0288` Đáp lại:

**1.1 2-1** p=0.312 (emb 0.58, mt 0.72, chrf 0.30, hv 0.23, len_abs 0.56)
- 漢 `zh1.1-0176` 汝見空有相貌麽。
  - MT: Ngươi có thấy hình dạng của Không không?
- 漢 `zh1.1-0177` 進云。
  - MT: Tiến Vân.
- Vi `vi1.1-0296` Người có nhìn thấy cái “không” có trạng mạo gì không?

**1.1 3-4** p=0.302 (emb 0.52, mt 0.57, chrf 0.17, hv 0.22, len_abs 0.16)
- 漢 `zh1.1-0180` 何謂空卽是色。
  - MT: Cái gọi là Không chính là Sắc.
- 漢 `zh1.1-0181` 進云。
  - MT: Tiến Vân.
- 漢 `zh1.1-0182` 畢竟如何。
  - MT: Dù sao đi nữa.
- Vi `vi1.1-0299` Vậy sao nói “không tức là sắc”.
- Vi `vi1.1-0300` Lại hỏi:
- Vi `vi1.1-0301` Phạm Lãi:
- Vi `vi1.1-0302` Danh sĩ nước Sở,

**1.1 2-8** p=0.190 (emb 0.71, mt 0.73, chrf 0.29, hv 0.43, len_abs 0.24)
- 漢 `zh1.1-0186` 色僧禮謝師云聽吾偈曰色即是空空是色。
  - MT: Tăng sĩ màu sắc cảm tạ Thầy Vân đã lắng nghe bài kệ của con: Màu sắc chính là Không, còn Không chính là màu sắc.
- 漢 `zh1.1-0187` 三世如來方便力空本無色色無空。
  - MT: Ba thế giới của Đức Từ Phụ, nhờ vào oai lực biện pháp mà “không” vốn dĩ không có màu sắc; còn “màu sắc” thì cũng không phải là “không”.
- Vi `vi1.1-0308` Không vốn không phải sắc.
- Vi `vi1.1-0309` Môn tăng lễ tạ.
- Vi `vi1.1-0310` Sư bảo:
- Vi `vi1.1-0311` – Nghe kệ ta đây:
- Vi `vi1.1-0312` Sắc tức là không,
- Vi `vi1.1-0313` không tức sắc,
- Vi `vi1.1-0314` Ba đời chư Phật quyền biến đặt,
- Vi `vi1.1-0315` Không vốn không sắc,

**1.2 1-8** p=0.752 (emb 0.72, mt 0.81, chrf 0.35, hv 0.09, len_abs 2.04)
- 漢 `zh1.2-0042` 一切法不滅若能如是解諸佛常現前師云看看又云高聲告靜止餠喫麵喝頌曰黃頭饒舌賺眾生。
  - MT: Mọi pháp đều không diệt. Nếu có thể hiểu như vậy, thì chư Phật luôn hiện diện trước mắt. Thầy bảo: “Nhìn xem!” rồi lại nói to: “Hãy yên lặng!” Ăn bánh, uống súp, ngâm tụng rằng: “Kẻ đầu vàng, lời nói nhiều, kiếm lợi từ chúng sinh.”
- Vi `vi1.2-0061` Mọi pháp đều không mất.
- Vi `vi1.2-0062` Nếu thấu rõ lẽ này,
- Vi `vi1.2-0063` Phật hiện ngay trước mắt.
- Vi `vi1.2-0064` Sư nói:
- Vi `vi1.2-0065` Xem đi!
- Vi `vi1.2-0066` Xem đi!
- Vi `vi1.2-0067` Lại nói:
- Vi `vi1.2-0068` Cao giọng để im đi,

**1.2 0-1** p=0.774
- Vi `vi1.2-0101` “Động và bất động là cảnh giới nào?”

**1.2 0-1** p=0.789
- Vi `vi1.2-0102` Sư nói:

**1.2 1-1** p=0.854 (emb 0.41, mt 0.46, chrf 0.04, hv 0.37, len_abs 0.29)
- 漢 `zh1.2-0057` 頌日。
  - MT: Tán dương mặt trời.
- Vi `vi1.2-0105` Tụng răng:

**1.2 2-8** p=0.800 (emb 0.62, mt 0.72, chrf 0.26, hv 0.17, len_abs 0.28)
- 漢 `zh1.2-0072` 頌日。
  - MT: Tán ngợi mặt trời.
- 漢 `zh1.2-0073` 寶鏡緘封一向前提撕妍醜自俱全破將卻負鎔來意只許清光自在懸舉老子曰寵辱若驚拈云手中巧畫千般物。
  - MT: Gương báu được niêm phong, từ trước đã sẵn đủ vẻ đẹp lẫn xấu xí; dù phá vỡ nó đi cũng chỉ mang theo ý nghĩa của sự hủy diệt mà thôi. Chỉ nên để ánh sáng trong trẻo tự do lơ lửng mà thôi. Lão Tử nói: Danh vọng hay sỉ nhục đều khiến người ta kinh ngạc; trong bàn tay khéo léo ấy, có thể vẽ ra muôn vàn vật thể.
- Vi `vi1.2-0145` Phong gói trình lên một tấm gương.
- Vi `vi1.2-0146` Nhắc cho xấu đẹp đủ đôi đường.
- Vi `vi1.2-0147` Đập đi nỡ phụ người trao tặng,
- Vi `vi1.2-0148` Tự tại treo cao vẻ rõ ràng.
- Vi `vi1.2-0149` Huệ Chi dịch Dẫn cổ:
- Vi `vi1.2-0150` Lão Tử nói:
- Vi `vi1.2-0151` “Vinh nhục đều sợ như nhau” Sư nói:
- Vi `vi1.2-0152` Tay khéo vẽ nên ngàn sự vật,

**1.2 1-1** p=0.775 (emb 0.55, mt 0.60, chrf 0.35, hv 0.37, len_abs 0.29)
- 漢 `zh1.2-0075` 頌曰。
  - MT: Tán rằng.
- Vi `vi1.2-0154` Tụng rằng:

**1.2 1-1** p=0.637 (emb 0.67, mt 0.67, chrf 0.29, hv 0.00, len_abs 1.39)
- 漢 `zh1.2-0076` 寒自著衣熱脫衣。
  - MT: Lạnh thì mặc áo, nóng thì cởi áo.
- Vi `vi1.2-0155` Nồng cởi áo ra,

**1.2 2-8** p=0.261 (emb 0.61, mt 0.81, chrf 0.32, hv 0.21, len_abs 2.35)
- 漢 `zh1.2-0091` 舉陳尊者問僧什麽處來僧瞪目視之師云驢前馬後漢道將一句來僧無語。
  - MT: Vị tăng Trần Tôn hỏi những vị sư kia đến từ đâu. Các vị sư nhìn chằm chằm vào ngài. Vị sư phụ nói: “Đi trước bằng lừa, đi sau bằng ngựa.” Một vị sư trong số họ không thể nói được gì.
- 漢 `zh1.2-0092` 頌日。
  - MT: Tán ngợi mặt trời.
- Vi `vi1.2-0181` Trần Tôn giả hỏi một Thiền Tăng từ đâu đến.
- Vi `vi1.2-0182` Thiền Tăng trừng mắt nhìn ông.
- Vi `vi1.2-0183` Sư nói:
- Vi `vi1.2-0184` Anh chàng lừa trước ngựa sau,
- Vi `vi1.2-0185` Nói thử một tiếng xem nào?
- Vi `vi1.2-0186` Tăng không đáp.
- Vi `vi1.2-0187` Tụng rằng:
- Vi `vi1.2-0188` Ngựa sau lừa trước đừng hùng hổ,

<!-- notes: everything below this line is kept when the report is regenerated -->
