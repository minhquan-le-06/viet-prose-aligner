# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 361 | 2907 |
| 2 | 234 | 1835 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` +2.58, `len_abs` -3.93, `emb` +0.33, `emb_m` +1.17, `mt` +0.01, `mt_m` +0.76, `chrf` +0.23, `chrf_m` -0.13, `hv` +0.22, `hv_m` +0.03, `hv_mass` +0.12, `ent_hit` +0.47, `ent_miss` -0.56, `num_hit` +0.15, `num_miss` -0.34, `cut_mid` -2.37, `a_gt1` +0.00, `b_lin` -1.27, `b_sq` +0.56, bias -3.49

Prior Hán-first cố định (cộng vào logit, đơn vị thô): `a_gt1` -3.00, `cut_mid` +0.75 — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).

## Kiểu bead (đường MAP)

Hàng = câu Hán (a) × vế Việt (b).

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-2 | 182 | 21.8% | 0.902 |
| 1-3 | 179 | 21.5% | 0.914 |
| 1-4 | 114 | 13.7% | 0.880 |
| 1-1 | 112 | 13.4% | 0.893 |
| 1-5 | 81 | 9.7% | 0.905 |
| 1-6 | 44 | 5.3% | 0.908 |
| 1-0 | 42 | 5.0% | 0.671 |
| 1-7 | 31 | 3.7% | 0.786 |
| 1-8 | 16 | 1.9% | 0.821 |
| 1-9 | 10 | 1.2% | 0.908 |
| 0-1 | 10 | 1.2% | 0.440 |
| 1-12 | 5 | 0.6% | 0.668 |
| 1-11 | 5 | 0.6% | 0.813 |
| 1-10 | 2 | 0.2% | 0.532 |

## Tách thêm ở ；

Hàng có câu Hán chứa ； bên trong: 12; thử tách (1 câu Hán, ≥ 2 vế Việt): 9; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): **6**.

## Đảo thứ tự (swap) và Việt thừa (đề xuất 5)

Liên kết phi đơn điệu tách khỏi DP: **0** (hàng 1-0 của câu Hán + hàng 0-1 của vế Việt, `tag: swap`). Vùng 校勘記 "bản Việt dài hơn": 0; hàng 0-1 gắn `vi_extra`: 0.


## Cắt giữa câu Việt

263/791 hàng có Việt (33.2%) bắt đầu hoặc kết thúc giữa một câu Việt (ở dấu phẩy / chấm phẩy / hai chấm).

### 20 ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng

**1.10 1-4** p=0.836
- 漢 `zh1.10-0001` 東山縣陶生，農家子，豐姿俊異。
  - MT: Đông Sơn huyện, người tên là Đào Sinh, xuất thân từ gia đình nông dân, có vẻ ngoài khá ưu tú.
- Vi: **Đào Sinh,** | **người huyện Đông-Sơn,** | **là con nhà làm ruộng,** | **mặt mày tuấn tú khác người,** | cha mẹ cho đi học thông minh lắm.

**1.10 1-2** p=0.929
- 漢 `zh1.10-0010` 生知不可强而去。
  - MT: Chàng biết rằng không thể cưỡng bức mà rời đi được.
- Vi: **Sinh biết không sao ép được,** | **bỏ về,** | rồi nhờ mối đến nói với ông cụ, | nhưng ông chê nhà Sinh nghèo không gả.

**1.13 1-6** p=0.326
- 漢 `zh1.13-0012` 公應筆成詩，有句云：「三聘未幡諸葛亮，一匡已卜管夷吾。」
  - MT: Quan ấy nên dùng bút để sáng tác thơ; có một câu rằng: “Ba lần mời mà Gia Cát Lượng vẫn chưa đến, chỉ cần một lần mời thì Quản Duy đã sẵn sàng ra tay.”
- Vi: Câu trên: | tuy chưa đón được ông ra giúp nước như Lưu-Huyền-Đức ba lần đến đón, | **làm Khổng-Minh phải trở dậy.** | **Câu dưới:** | **Mà người ta đã biết trước rằng hễ ông ra thì thế nào cũng làm cho thiên hạ bình yên theo chính thống,** | **như Quản-Di-Ngô giúp vua Tề-hoàn thu phục thiên hạ theo về một chính thống.** | **Gia-Cát: vua chưa ba bận đón Di-Ngô:** | **dân đã một niềm tin.**

**1.5 1-5** p=0.762
- 漢 `zh1.5-0011` 瓊怪問之，曰：「無心仕進，不學雕蟲技也。」
  - MT: Quỳnh hỏi lại một cách ngạc nhiên, người kia đáp: “Tôi chẳng có ý muốn làm quan, cũng chẳng học những kỹ năng tinh xảo gì cả.”
- Vi: Trong nhà, | ngoài mấy cái: ghế, chiếu, đèn, nồi, ra, | không có vật gì khác nữa, | cả đến nghiên, bút, | **sách vở cũng không,** | **Quỳnh lấy làm lạ, hỏi,** | **thì chàng nói:** | **“Tôi không chí tâm về đường công danh,** | **nên không học cái nghề chạm trò tỉ-mi ấy”.**

**1.6 1-1** p=1.000
- 漢 `zh1.6-0029` 行也無懼。」
  - MT: Đi nữa cũng chẳng sợ gì.
- Vi: Ông Phạm nói: | Qua cái ngòi này tức là nhà thầy đó, | **cứ đi không sợ gì cả!**

**1.7 1-5** p=1.000
- 漢 `zh1.7-0004` 傭樵自給，年二十餘，貧不能娶，兄不之顧，弟亦不之求也。
  - MT: Người làm nghề chặt củi tự lo cuộc sống cho mình; ở tuổi hơn hai mươi mà nghèo đến mức không thể lấy vợ. Anh trai thì chẳng quan tâm, còn em trai cũng chẳng nhờ vả gì.
- Vi: Khi Ất đã lớn, | anh em chia của ở riêng, | bao nhiêu tiền tài, | sản nghiệp của cha, | anh chiếm hết, | Ất chỉ được một số ruộng áy và một chiếc nhà nát, | **phải đi làm thuê hay kiếm củi để ăn,** | **tuổi đã ngoài hai mươi,** | **nghèo không lấy được vợ,** | **anh chẳng đoái hoài đến,** | **mà em cũng chẳng thèm hỏi nhờ.**

**1.7 1-2** p=0.981
- 漢 `zh1.7-0012` 叟少醒，鋪枕席使卧坐。
  - MT: Ông lão tỉnh dậy một chút, người kia bày gối chiếu để ông có thể nằm hoặc ngồi.
- Vi: Ất mở cửa dìu ông cụ vào trong nhà, | rót nước nóng mời uống; | **ông cụ hơi tỉnh lại,** | **Ất lại trải chiều và lấy gối mời ông cụ ngồi, nằm.**

**2.1 1-1** p=0.837
- 漢 `zh2.1-0033` 生遵母命，乃聘焉。
  - MT: Người con trai tuân theo lệnh mẹ, nên đã tổ chức lễ cưới.
- Vi: Bấy giờ người thứ nữ của Ông đã lớn, | Ông đánh tiếng cho mẹ Sinh biết, | xin gả cho Sinh, | **Sinh nghe lời mẹ cưới cô ấy làm vợ.**

**2.11 1-3** p=1.000
- 漢 `zh2.11-0012` 王憐之，許復爲人，﻿即今生也。
  - MT: Vua thương xót người ấy, cho phép người đó được sống lại, ngay trong kiếp này.
- Vi: Hồn về đến đền Diêm.Vương, | trình là đã mãn hạn, | **Diêm.Vương có lòng thương,** | **lại cho làm người,** | **tức là kiếp này.**

**2.14 1-1** p=1.000
- 漢 `zh2.14-0004` 師憐之。
  - MT: Thầy thương xót người ấy.
- Vi: Năm ngoài bốn mươi tuổi vẫn một mực trì độn, | nhưng vẫn theo học mãi, | **thày thương lắm.**

**2.15 1-5** p=0.723
- 漢 `zh2.15-0015` 某喜出望外，輿馬赴京，重過女屋，至則茅屋無人，旁有新冢。
  - MT: Một người vô cùng mừng rỡ, lên đường đến kinh đô bằng xe ngựa, quay trở lại ngôi nhà cũ của mình. Khi đến nơi, thấy ngôi nhà tranh đã không còn ai, bên cạnh là một ngôi mộ mới.
- Vi: Mười ngày sau, | người hầu tớ chạy về báo tin đỗ, | **ông mừng rỡ lạ lùng,** | **sắm sửa xe ngựa về Kinh,** | **lại đi lối qua nhà cô gái,** | **thì thấy nhà bỏ không,** | **bên cạnh có cái mả mới,** | ông kinh ngạc lắm hỏi người làng đó, | thì họ nói đó là mồ cô gái hủi ở làng này mới chết, | và kể rõ can-có làm sao mà chết.

**2.15 1-2** p=1.000
- 漢 `zh2.15-0033` 素服臨祭，主題官銜如禮。
  - MT: Mặc quần áo màu trắng để dự lễ tế, chức vụ của người chủ trì được xác định theo nghi lễ.
- Vi: Ông mới kể rõ đầu đuôi, | rồi xin lấy lễ chồng chôn vợ mà cải táng cho nàng, | **khăn áo trắng vào đứng tế,** | **thần chủ đề quan-hàm mình đúng như lễ.**

**2.19 1-6** p=0.986
- 漢 `zh2.19-0005` 吏酒後膽大，拔劍叱曰：「若神靈，不應頑冥；若蟲類，當看吾劍！」
  - MT: Quan lại say rượu trở nên liều lĩnh, rút kiếm ra và quát: “Nếu là thần linh thì đừng cứng đầu; nếu là loài côn trùng thì hãy nhìn xem thanh kiếm của ta!”
- Vi: Con rắn không nhúc nhích, | hình như không biết có người, | **Viên lại vì mới uống rượu xong,** | **nên to gan lắm,** | **rút gươm ra thét rằng:** | **“Nếu là thần linh thì không nên bướng ngu như thế,** | **nếu chỉ là con rắn,** | **thì coi gươm ta đây!”** | rồi dài bước sấn lại, | con rắn thoáng cái biến mất.

**2.2 1-6** p=0.679
- 漢 `zh2.2-0009` 泊舟登岸，見商驚走，商呼屯兵捕得之，一訊具服。
  - MT: Cập bến lên đất, thấy người thương nhân hoảng sợ chạy trốn, người thương nhân kêu gọi binh lính bắt giữ hắn, sau khi thẩm vấn hắn liền khai hết tội.
- Vi: Hơn mười ngày nữa, | tên này cũng đến Đồng-Hới, | **neo thuyền lên bờ,** | **bỗng trông thấy X,** | **giật mình hoảng chạy.** | **X kêu lính đồn đuổi bắt được,** | **tra hỏi,** | **tên này nhận tội ngay.**

**2.20 1-2** p=0.999
- 漢 `zh2.20-0007` 時潘衣服藍縷，面目蕭條。
  - MT: Lúc bấy giờ, Phan mặc quần áo màu xanh, khuôn mặt tiều tụy.
- Vi: **Lúc bấy giờ ông Phan quần áo lam-lũ,** | **mày mặt nhem nhuốc,** | bọn binh sĩ người thì cười, | người thì tức, | đều la 6 người thày tướng.

**2.22 1-3** p=0.936
- 漢 `zh2.22-0003` 拾級而上，芳草名花，皆不常見。
  - MT: Bước lên từng bậc thang, cỏ thơm hoa đẹp, tất cả đều là những thứ hiếm khi được thấy.
- Vi: Có mấy người thuyền chài thuyền bị gió bạt đến một hòn núi, | cỏ cây sầm uất, | âm u, | mới rủ nhau níu cây nọ, | **đu dây kia mà lên,** | **thấy nhiều cỏ thơm hoa quý,** | **đều là những thứ mắt chưa từng thấy.**

**2.22 1-4** p=0.872
- 漢 `zh2.22-0009` 漁人或攫金器以出，及外門，石犬大吼，懷金者兩目如瞽，牽不能行。
  - MT: Ngư phu hoặc cố lấy những vật bằng vàng rồi ra ngoài, đến cửa ngoài thì những con chó bằng đá gầm lên dữ dội; kẻ mang vàng thì mắt như mù, không thể kéo đi được.
- Vi: **Trong bọn có người lấy cắp một thứ đồ vàng đem ra.** | **Khi đến cửa,** | **đôi chó đá sủa ầm lên,** | **người mang vàng hai mắt quáng lên như lòa mà hình như có người kéo lại không đi ra được,** | sợ lắm, | phải quảng trả đồ vàng lại, | mới ra được.

**2.4 1-1** p=0.721
- 漢 `zh2.4-0018` 即聞攫猪聲。
  - MT: Ngay lập tức nghe thấy tiếng kẻ nào đó bắt lợn.
- Vi: Tôi không lấy gì kính tặng Sơn-Quân được, | xin dâng con lợn ở trong chuồng, | ngài sơi cho! | **” Lập tức nghe tiếng vồ lợn.**

**2.6 1-2** p=0.944
- 漢 `zh2.6-0027` 舉人夫妻，踽踽獨行。
  - MT: Vợ chồng người đỗ cử nhân, lẻ loi đi một mình.
- Vi: Hai bà chị phu-nhân đều lấy chồng chỗ danh giá, | khi về thăm nhà, | ngựa xe đầy ngõ, | **còn vợ chồng ông thì thui thủi đi bộ,** | **chẳng ai đưa đón,** | các anh chị đều khinh rẻ, | gọi giấu là Quan Nghè Kẻ Đóm.

**2.6 1-4** p=0.640
- 漢 `zh2.6-0030` 公愈加愛重，戒諸女曰：「眼前貴富，何足輕重？
  - MT: Chúa ngày càng yêu quý bà hơn, răn các cô gái rằng: “Sự giàu sang trước mắt này, có gì đáng để coi trọng chứ?”
- Vi: Phu-nhân lại càng giữ kẽ không dám ngồi cùng các chị, | **Cụ Thượng thấy thế càng thêm yêu quý,** | **thường răn các con rằng:** | **Cái nghèo hay giàu ở trước mắt bây giờ,** | **đâu đủ làm cho ta bên khinh bên trọng.**

## Posterior của bead trên đường MAP

833 bead; ≥ 0.9: **67.7%**, ≥ 0.95: **60.7%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 0 |  |
| [0.10, 0.20) | 2 |  |
| [0.20, 0.30) | 6 |  |
| [0.30, 0.40) | 31 | ██ |
| [0.40, 0.50) | 25 | ██ |
| [0.50, 0.60) | 42 | ███ |
| [0.60, 0.70) | 48 | ███ |
| [0.70, 0.80) | 39 | ███ |
| [0.80, 0.90) | 76 | █████ |
| [0.90, 0.95) | 58 | ████ |
| [0.95, 0.99) | 115 | ████████ |
| [0.99, 1.00] | 391 | ████████████████████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 564/823 (68.5%), Việt 1817/2718 (66.9%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 1.1 | 21 | 85.7% | 0 |
| 1.2 | 21 | 90.5% | 0 |
| 1.3 | 13 | 69.2% | 0 |
| 1.4 | 16 | 100.0% | 0 |
| 1.5 | 27 | 70.4% | 0 |
| 1.6 | 44 | 75.0% | 0 |
| 1.7 | 49 | 83.7% | 0 |
| 1.8 | 28 | 71.4% | 1 |
| 1.9 | 12 | 100.0% | 0 |
| 1.10 | 30 | 60.0% | 1 |
| 1.11 | 13 | 23.1% | 3 |
| 1.12 | 53 | 35.8% | 11 |
| 1.13 | 62 | 58.1% | 6 |
| 2.1 | 33 | 75.8% | 1 |
| 2.2 | 10 | 30.0% | 0 |
| 2.3 | 20 | 60.0% | 2 |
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
| 2.14 | 26 | 84.6% | 0 |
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
| len + shape | 53.1% | 0.592 | 0.755 |
| len + hv + shape | 57.3% | 0.710 | 0.870 |
| len + chrf + hv + shape | 61.4% | 0.766 | 0.905 |
| len + emb + mtemb + shape | 69.7% | 0.936 | 0.975 |
| len + emb + mtemb + chrf + hv + shape | 67.7% | 1.000 | 1.000 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 269)

**1.6 1-1** p=0.741 (emb 0.53, mt 0.56, chrf 0.24, hv 0.20, len_abs 1.36)
- 漢 `zh1.6-0002` 父質，登進士，員其長子也。
  - MT: Phụ thân là người đỗ cử nhân, còn Viên chính là con trai cả của ông.
- Vi `vi1.6-0003` là con trưởng Ông Nghè Phạm-Chất.

**1.6 1-4** p=0.805 (emb 0.71, mt 0.87, chrf 0.35, hv 0.03, len_abs 0.03)
- 漢 `zh1.6-0013` 又年餘，先生辭去，翁怪問曰：「曩言無家，今忽何往？」
  - MT: Thêm một năm nữa, thầy xin từ biệt. Ông lão ngạc nhiên hỏi: “Trước đây nói rằng không có nhà, bây giờ đột nhiên sẽ đi đâu?”
- Vi `vi1.6-0042` Được hơn năm nữa thầy từ giã xin về.
- Vi `vi1.6-0043` Chủ nhà lấy làm lạ, hỏi:
- Vi `vi1.6-0044` “Trước kia thầy nói không có nhà.
- Vi `vi1.6-0045` Nay thầy về thì về đâu?”

**1.6 1-2** p=0.743 (emb 0.58, mt 0.68, chrf 0.21, hv 0.10, len_abs 0.25)
- 漢 `zh1.6-0033` 僕凡骨，效之必飽渠口矣。」
  - MT: Ta chỉ là kẻ phàm tục, làm theo thì chắc chắn sẽ bị no đến nghẹt thở mà thôi.
- Vi `vi1.6-0107` con là kẻ phàm trần,
- Vi `vi1.6-0108` bắt chước thầy thì vào bụng nó mất!”.

**1.6 1-3** p=0.644 (emb 0.81, mt 0.86, chrf 0.33, hv 0.00, len_abs 1.22)
- 漢 `zh1.6-0041` 又數年，有山賊漫出，其村爲賊所焚。
  - MT: Vài năm sau, có bọn cướp núi xuất hiện, làng của họ bị chúng đốt cháy.
- Vi `vi1.6-0127` Được vài năm sau,
- Vi `vi1.6-0128` có lũ giặc núi tràn ra,
- Vi `vi1.6-0129` làng bị giặc đốt,

**1.8 1-3** p=0.883 (emb 0.59, mt 0.75, chrf 0.22, hv 0.00, len_abs 1.78)
- 漢 `zh1.8-0007` 頃而虎産，雄虎喜弄其子，雌虎委頓伏卧，若不勝倦。
  - MT: Một lúc sau, con hổ sinh con. Con hổ đực vui vẻ chơi đùa với con mình, còn con hổ cái thì nằm yên, trông như kiệt sức không còn sức lực nữa.
- Vi `vi1.8-0024` Hồ đực vui mừng vờn mãi con.
- Vi `vi1.8-0025` Hồ cái nằm lả xuống,
- Vi `vi1.8-0026` hình như mệt quá lắm.

**1.11 1-0** p=0.294
- 漢 `zh1.11-0012` 客亦大笑曰：「然則君獨爲男子耶？」
  - MT: Vị khách cũng cười lớn và nói: “Vậy thì ngài chỉ là đàn ông thôi sao?”

**1.12 1-4** p=0.680 (emb 0.73, mt 0.85, chrf 0.37, hv 0.00, len_abs 1.75)
- 漢 `zh1.12-0017` 乃携笱出門，登樹遥望，聞近村有犬吠聲，即隨到其處。
  - MT: Rồi mang cái giỏ ra khỏi nhà, trèo lên cây nhìn từ xa; nghe thấy tiếng chó sủa ở gần làng, liền đi đến nơi đó ngay.
- Vi `vi1.12-0058` Nói rồi khách mang cái đó mở cửa đi ra,
- Vi `vi1.12-0059` trèo lên cây trông xa tứ phía,
- Vi `vi1.12-0060` nghe có tiếng chó sủa ở xóm gần đấy,
- Vi `vi1.12-0061` liền xuống đi ngay tới chỗ ấy.

**1.12 1-0** p=0.419
- 漢 `zh1.12-0031` 子思夜間得失，意味何如？
  - MT: Việc Tử Tư mất được vào ban đêm, ý nghĩa ra sao?

**1.13 0-1** p=0.318
- Vi `vi1.13-0035` Câu trên:

**2.1 1-3** p=0.836 (emb 0.71, mt 0.75, chrf 0.21, hv 0.27, len_abs 0.72)
- 漢 `zh2.1-0032` 時翁次女已長，翁致意於生母，請爲生婚。
  - MT: Con gái thứ hai của ông đã trưởng thành, ông xin gửi lời chúc đến mẹ của chàng trai và nhờ bà sắp xếp hôn sự cho chàng.
- Vi `vi2.1-0120` Bấy giờ người thứ nữ của Ông đã lớn,
- Vi `vi2.1-0121` Ông đánh tiếng cho mẹ Sinh biết,
- Vi `vi2.1-0122` xin gả cho Sinh,

**2.2 1-3** p=0.886 (emb 0.70, mt 0.76, chrf 0.44, hv 0.05, len_abs 0.75)
- 漢 `zh2.2-0005` 夜半，見魚側身休止，商舉目視之，抵洞海岸矣。
  - MT: Nửa đêm, thấy con cá nằm nghỉ sang một bên, Thương ngước mắt nhìn lên, thì đã đến bờ biển của hang động rồi.
- Vi `vi2.2-0021` Nửa đêm thấy cá nghiêng mình nghỉ lại.
- Vi `vi2.2-0022` X ngước mắt nhìn coi,
- Vi `vi2.2-0023` thì ra đã đến bờ Đông-Hải (Đồng Hới).

**2.3 1-3** p=0.888 (emb 0.72, mt 0.77, chrf 0.28, hv 0.00, len_abs 1.62)
- 漢 `zh2.3-0012` 初，女不返，父母謂害於虎，遍搜殘骨不見。
  - MT: Ban đầu, cô gái không trở về, cha mẹ nghĩ rằng cô đã bị hổ giết, nên tìm khắp nơi nhưng chẳng thấy xác cô đâu cả.
- Vi `vi2.3-0044` Hồi trước cha mẹ không thấy cô về,
- Vi `vi2.3-0045` cho là đã bị hò bắt,
- Vi `vi2.3-0046` đi tìm mãi nắm xương thừa mà không thấy đâu.

**2.4 1-1** p=0.430 (emb 0.57, mt 0.80, chrf 0.35, hv 0.00, len_abs 0.37)
- 漢 `zh2.4-0023` 媪令發冢，無所見。
  - MT: Bà bảo đào mộ lên, nhưng chẳng thấy gì cả.
- Vi `vi2.4-0078` mả cháu đấy” Bà cụ sai đào mả lên không thấy gì cả,

**2.4 1-4** p=0.424 (emb 0.69, mt 0.86, chrf 0.50, hv 0.07, len_abs 0.47)
- 漢 `zh2.4-0024` 媪笑曰：「是必多殉衣服，姦人竊拋屍矣。
  - MT: Bà cười nói: “Chắc hẳn có nhiều quần áo dùng để chôn theo, kẻ gian đã lén lấy mất xác rồi.”
- Vi `vi2.4-0079` Bà cười nói:
- Vi `vi2.4-0080` “Chắc anh chôn theo nhiều quần áo,
- Vi `vi2.4-0081` quân gian đã bới lên lấy trộm,
- Vi `vi2.4-0082` và vất xác cháu đi đâu rồi.

**2.4 1-8** p=0.554 (emb 0.68, mt 0.82, chrf 0.26, hv 0.22, len_abs 1.31)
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

**2.7 1-5** p=0.598 (emb 0.67, mt 0.79, chrf 0.23, hv 0.05, len_abs 1.29)
- 漢 `zh2.7-0010` 女曰：「知君膽士，未嘗失禮，何唐突至此，謂我不能對君耶？」
  - MT: Nữ nói: “Tôi biết ngài là người dũng cảm, chưa bao giờ thiếu lễ nghĩa. Tại sao lại đột ngột đến thế, coi như tôi không thể đối đáp với ngài ư?”
- Vi `vi2.7-0032` Nàng nói:
- Vi `vi2.7-0033` “Tôi vẫn biết anh là người có can đảm rồi,
- Vi `vi2.7-0034` nào có dám hỗn-hào trêu-ghẹo anh bao giờ,
- Vi `vi2.7-0035` mà anh lại sỗ sàng quá như vậy?
- Vi `vi2.7-0036` Có lẽ anh tưởng tôi không làm gì được anh chăng?

**2.7 1-3** p=0.826 (emb 0.69, mt 0.76, chrf 0.29, hv 0.10, len_abs 0.45)
- 漢 `zh2.7-0022` 杜不忘前言，復於榕樹舊處，建廟祀女。
  - MT: Đỗ không quên lời hứa trước, lại xây đền tại chỗ cây đa cũ để thờ nữ nhân ấy.
- Vi `vi2.7-0075` ông nhớ lời nàng dặn,
- Vi `vi2.7-0076` lập miếu thờ nàng ở chỗ cây đa trước.
- Vi `vi2.7-0077` QUAN THƯỢNG THƯ HỌ ĐỖ

**2.9 1-5** p=0.367 (emb 0.68, mt 0.72, chrf 0.48, hv 0.02, len_abs 1.25)
- 漢 `zh2.9-0002` 阮生没時，婦年十九，無所出，公姑父母俱在，婦哭曰：「死非難事，但兩邊父母，晨昏誰依？」
  - MT: Khi Nguyễn Sinh mất, người vợ mới mười chín tuổi, chưa có con cái. Cha mẹ chồng và cha mẹ vợ đều còn sống. Người phụ nữ khóc và nói: “Chết không phải là chuyện khó, nhưng cha mẹ ở hai bên, lúc sáng lúc tối ai sẽ chăm sóc họ?”
- Vi `vi2.9-0003` bà mới mười chín tuổi,
- Vi `vi2.9-0004` không có con,
- Vi `vi2.9-0005` và hai bên cha mẹ đều còn cả.
- Vi `vi2.9-0006` Bà khóc nói:
- Vi `vi2.9-0007` “chết dễ lắm,

**2.9 1-1** p=0.464 (emb 0.55, mt 0.53, chrf 0.00, hv 0.00, len_abs 0.12)
- 漢 `zh2.9-0008` 余因以幣帛贈之。
  - MT: Vì vậy, tôi đã tặng bà ấy vàng bạc và quà cáp.
- Vi `vi2.9-0014` thầy đều nợp lễ.

**2.9 1-2** p=0.513 (emb 0.37, mt 0.37, chrf 0.10, hv 0.00, len_abs 0.32)
- 漢 `zh2.9-0012` 忽焉玉軫拋，鏡影孤，悲火燒心，五内崩裂，顧瞻几席，徘徊庭院，拂拭床席，觸處皆殞涕傷心事也。
  - MT: Bỗng nhiên, chiếc vòng ngọc rơi xuống; bóng trong gương cũng biến mất. Nỗi buồn thiêu đốt trái tim, tâm hồn như vỡ vụn. Nhìn quanh căn phòng, lang thang trong sân, lau chùi giường chiếu; mọi nơi đều khiến người ta rơi lệ, đau khổ vô hạn.
- Vi `vi2.9-0016` Quan Phủ Huyện sở tại tâu rõ việc bà lên vua biết,
- Vi `vi2.9-0017` bà đặc cách được đội ơn tinh biều.

**2.10 1-12** p=0.333 (emb 0.57, mt 0.58, chrf 0.23, hv 0.23, len_abs 3.68)
- 漢 `zh2.10-0007` 生近問前程得失，高生曰：「我知之，不敢洩耳。」
  - MT: Sinh tiến lại hỏi về tương lai và kết quả sẽ ra sao, Cao Sinh nói: “Tôi biết rồi, nhưng không dám tiết lộ.”
- Vi `vi2.10-0023` thì Cao-Sinh nói:
- Vi `vi2.10-0024` Tôi biết,
- Vi `vi2.10-0025` nhưng không dám tiết lộ.
- Vi `vi2.10-0026` Ông hỏi mãi,
- Vi `vi2.10-0027` Cao-Sinh mới đưa cho một câu đối rằng: \
- Vi `vi2.10-0028` PHIÊN ÂM Xán-lạn
- Vi `vi2.10-0029` long-chu nguyệt súc,
- Vi `vi2.10-0030` biến quan dân tục chi dị đồng.
- Vi `vi2.10-0031` ĐIỀM TRƯỚC
- Vi `vi2.10-0032` Huy-hoàng phượng chiếu tinh truyền,
- Vi `vi2.10-0033` giản bạt nhân trung chi tuấn ngạn.
- Vi `vi2.10-0034` Chiếc thuyền rồng rực-rỡ,

**2.12 1-4** p=0.538 (emb 0.65, mt 0.79, chrf 0.31, hv 0.08, len_abs 2.74)
- 漢 `zh2.12-0003` 其子頑蕩，不入範程；其女聰慧，過目成誦，才色俱全。
  - MT: Con trai ông thì nghịch ngợm, không chịu tuân theo quy tắc; còn con gái thì thông minh, chỉ cần đọc một lần là có thể thuộc lòng, vừa có tài năng vừa xinh đẹp.
- Vi `vi2.12-0010` Cậu trai thì bướng bỉnh chơi bời,
- Vi `vi2.12-0011` không chịu theo khuôn phép học-hành;
- Vi `vi2.12-0012` cô gái thì thông minh linh lợi,
- Vi `vi2.12-0013` học đâu qua mắt thuộc ngay,

**2.12 1-2** p=0.692 (emb 0.55, mt 0.63, chrf 0.16, hv 0.00, len_abs 0.23)
- 漢 `zh2.12-0017` 公爲嘆息，命家人炤顧。
  - MT: Ngài thở dài, ra lệnh cho người nhà quan sát xem.
- Vi `vi2.12-0065` Cụ tôi cũng thở-than,
- Vi `vi2.12-0066` cám cảnh cho cô ta,

**2.14 1-5** p=0.546 (emb 0.65, mt 0.68, chrf 0.24, hv 0.22, len_abs 1.24)
- 漢 `zh2.14-0022` 場官看卷，將置首選，及看末段不工，置之第七。
  - MT: Quan phụ trách xem hồ sơ, định chọn người ở vị trí hàng đầu; nhưng khi xem phần cuối thì thấy chưa tốt, nên xếp người đó ở vị trí thứ bảy.
- Vi `vi2.14-0069` Khi Quan trường chấm quyển ông,
- Vi `vi2.14-0070` đã định lấy đổ đầu,
- Vi `vi2.14-0071` nhưng khi chấm đến đoạn cuối,
- Vi `vi2.14-0072` thấy không hay,
- Vi `vi2.14-0073` đánh xuống ÔNG NGUYỄN-TRẬT thứ 7. Hôm treo bảng,

**2.15 1-4** p=0.598 (emb 0.74, mt 0.80, chrf 0.35, hv 0.00, len_abs 0.19)
- 漢 `zh2.15-0004` 父母兄弟不敢近，乃構小茅屋於村外路旁以居女，給以衣食。
  - MT: Cha mẹ và anh em không dám lại gần, bèn dựng một túp lều nhỏ bên lề đường ngoài làng để cô gái ở, đồng thời cung cấp quần áo và thức ăn cho cô.
- Vi `vi2.15-0010` Cha mẹ anh em không dám ở gần,
- Vi `vi2.15-0011` mới làm một cái nhà tranh ở dia đường ngoài làng cho cô ở,
- Vi `vi2.15-0012` và cho cơm ăn áo mặc tử-tế.
- Vi `vi2.15-0013` Cô ra ở đấy được hơn một năm.

**2.15 1-5** p=0.655 (emb 0.70, mt 0.79, chrf 0.32, hv 0.18, len_abs 0.73)
- 漢 `zh2.15-0026` 再閱文理舛錯，欲黜，又夢如初，慇勤固請。
  - MT: Đọc lại thì thấy văn phong và lý lẽ đều sai lệch, muốn bác bỏ, nhưng lại mơ thấy cảnh như trước, nên kiên nhẫn van xin.
- Vi `vi2.15-0080` mới giở ra xem lại,
- Vi `vi2.15-0081` thấy văn-lý sai lầm,
- Vi `vi2.15-0082` vẫn muốn đánh hỏng,
- Vi `vi2.15-0083` rồi lại mơ thấy như trước,
- Vi `vi2.15-0084` và nàng khần khoản cố xin mãi.

**2.16 1-5** p=0.841 (emb 0.61, mt 0.80, chrf 0.49, hv 0.12, len_abs 0.45)
- 漢 `zh2.16-0006` 生於門外茶店少歇，問茶媪此何官府，媪曰：「此吴侯之第。
  - MT: Học trò nghỉ ngơi một lát tại quán trà bên ngoài cổng, rồi hỏi bà chủ quán về dinh thự này là của cơ quan nào. Bà ta đáp: “Đây là dinh thự của Hầu tước Ngô.”
- Vi `vi2.16-0028` Sinh ngồi ở quán nước ngoài cổng,
- Vi `vi2.16-0029` hỏi bà hàng:
- Vi `vi2.16-0030` đây là dinh quan nào?
- Vi `vi2.16-0031` Bà nói:
- Vi `vi2.16-0032` “Đây là dinh quan Hầu-tước họ Ngô,

**2.17 1-5** p=0.672 (emb 0.57, mt 0.69, chrf 0.23, hv 0.25, len_abs 0.06)
- 漢 `zh2.17-0009` 及榜出，二生不第，而首名乃農貢古堆人黎賓也。
  - MT: Khi danh sách được công bố, hai học trò này không đỗ, còn người đạt vị trí nhất lại chính là Lê Bân, người làng Nông Cống Cổ Đài.
- Vi `vi2.17-0029` Khi ra bảng hai ông cùng hỏng,
- Vi `vi2.17-0030` người đỗ đầu là Lê-Tân ở làng Cò-Đội,
- Vi `vi2.17-0031` huyện Nông-cống.
- Vi `vi2.17-0032` Hai ông đến hỏi bài phú làm thế nào,
- Vi `vi2.17-0033` thì sực nhớ ra,

**2.18 1-2** p=0.771 (emb 0.58, mt 0.66, chrf 0.17, hv 0.00, len_abs 0.27)
- 漢 `zh2.18-0008` 某堅抱舟，少頃聲寂。
  - MT: Người kia bám chặt thuyền, một lúc sau tiếng động im bặt.
- Vi `vi2.18-0026` thuyền muốn lật ra,
- Vi `vi2.18-0027` nhưng X cố co thuyền xuống.

**2.18 1-5** p=0.845 (emb 0.64, mt 0.77, chrf 0.25, hv 0.06, len_abs 0.81)
- 漢 `zh2.18-0009` 某起視，則熊頸斷，虎腸出，死於巖下。
  - MT: Khi người kia ngẩng đầu lên, thì thấy cổ con gấu đã gãy, ruột con hổ lòi ra ngoài; cả hai đều chết dưới tảng đá.
- Vi `vi2.18-0028` Được một lúc thấy im cả,
- Vi `vi2.18-0029` X dạy xem thì gấu đứt cổ,
- Vi `vi2.18-0030` mà hổ lòi ruột,
- Vi `vi2.18-0031` cả 2 cùng chết ở dưới chân núi.
- Vi `vi2.18-0032` S-1

<!-- notes: everything below this line is kept when the report is regenerated -->
