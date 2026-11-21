# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 1277 | 9736 |
| 2 | 1125 | 8566 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` +1.01, `len_abs` -2.87, `emb` +0.93, `emb_m` +0.28, `mt` +0.06, `mt_m` +0.91, `chrf` -0.30, `chrf_m` +0.49, `hv` -0.22, `hv_m` +0.40, `hv_mass` +1.16, `ent_hit` +0.06, `ent_miss` -0.35, `num_hit` -0.00, `num_miss` -0.16, `cut_mid` -2.47, `a_gt1` +0.00, `t11` +0.71, `t12` +0.11, `t13` -0.23, `t14` -0.32, `t15` -0.38, `t16` -0.18, `t17` -0.23, `t18` -0.03, `t21` +0.00, `t22` +0.00, `t23` +0.00, `t24` +0.00, `t25` +0.00, `t26` +0.00, `t27` +0.00, `t28` +0.00, `t31` +0.00, `t32` +0.00, `t33` +0.00, `t34` +0.00, `t35` +0.00, `t36` +0.00, `t37` +0.00, `t38` +0.00, bias -4.30

Prior Hán-first cố định (cộng vào logit, đơn vị thô): `a_gt1` -3.00, `cut_mid` +0.50 — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).

## Kiểu bead (đường MAP)

Hàng = câu Hán (a) × vế Việt (b).

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-2 | 691 | 29.5% | 0.960 |
| 1-1 | 594 | 25.4% | 0.971 |
| 1-3 | 419 | 17.9% | 0.949 |
| 1-4 | 240 | 10.3% | 0.930 |
| 1-5 | 126 | 5.4% | 0.924 |
| 1-0 | 69 | 2.9% | 0.809 |
| 0-1 | 68 | 2.9% | 0.721 |
| 1-6 | 56 | 2.4% | 0.933 |
| 1-8 | 51 | 2.2% | 0.782 |
| 1-7 | 25 | 1.1% | 0.920 |

## So với căn câu × câu (trước khi đổi)

bead types before the Han-sentence x Viet-clause rework (commit 2150e47): align = 05_align MAP path, triage = 06_triage rows

| nhóm kiểu | trước (align) | trước (triage) | sau (align) |
|---|---|---|---|
| 1-x (một câu Hán) | 1753 | 1858 | 2202 |
| 2-x, 3-x (gộp câu Hán) | 242 | 150 | 0 |
| null (1-0, 0-1) | 59 | 196 | 137 |
| **tổng** | 2054 | 2204 | 2339 |

## Tách thêm ở ；

Hàng có câu Hán chứa ； bên trong: 20; thử tách (1 câu Hán, ≥ 2 vế Việt): 20; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): **13**.

## Cắt giữa câu Việt

494/2270 hàng có Việt (21.8%) bắt đầu hoặc kết thúc giữa một câu Việt (ở dấu phẩy / chấm phẩy / hai chấm).

### 20 ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng

**2.3 0-1** p=0.391
- Vi: **Ông bèn bảo triều thần rằng:** | “Tấn quận công là người nghiêm minh dũng nghĩa, | có nhiều công lao, | vâng mệnh giữ đất Hoan Châu để tăng cường thế lực cho Ái Châu, | từng đuổi Nguyễn Quyện chạy dài từ sông Tam Kỳ đến cửa biển Đan Nhai.

**2.4 0-1** p=0.853
- Vi: **Vợ ông họ Nguyễn,** | là chất của Thái sư Cang quốc công, | người xã Thượng Xá, | huyện Chân Phúc.

**1.1 1-2** p=0.796
- 漢 `zh1.1-0062` 擡頭一望，日已啣山。
  - MT: Ngẩng đầu nhìn lên, mặt trời đã khuất sau núi.
- Vi: Thủng tha thủng thỉnh, | bất giác đi đến Hoa Lâm, | **ngẩng mặt trông lên,** | **mặt trời đã gác núi.**

**1.4 1-3** p=0.986
- 漢 `zh1.4-0042` 此日論功行賞，太師以晉郡公多有戰功，加升都督級。
  - MT: Vào ngày này, khi xét xử công lao để ban thưởng, Thái sư vì Tấn Quận Công có nhiều công trạng trong chiến trận nên được thăng lên chức Đô đốc.
- Vi: **Ngày hôm ấy bình công ban thưởng,** | **Thái sư thấy Tấn quận công có nhiều chiến tích,** | **gia thăng cho chức Đô đốc,** | số còn lại đều được phong thưởng theo thứ bậc khác nhau.

**1.4 1-1** p=0.837
- 漢 `zh1.4-0133` 莫兵不敢進，退守筆剛江。
  - MT: Quân Mạc không dám tiến lên, rút về phòng thủ ở sông Bích Cương.
- Vi: **Quân Mạc không dám tiến,** | lui về giữ sông Bút Cương.

**2.1 1-1** p=1.000
- 漢 `zh2.1-0126` 南塘一帶控制益密。
  - MT: Khu vực Nam Đường ngày càng được kiểm soát chặt chẽ hơn.
- Vi: **Một dải Nam Đường khống chế càng chặt,** | Nguyễn Quyện hết cách rút lui, | bèn chuyển quân sang bờ Nam theo dòng sông mà xuống, | thủy bộ đều lặng lẽ tiến trong đêm.

**2.3 1-2** p=0.982
- 漢 `zh2.3-0013` 因與黎氏子孫馳驅，惟以恢復前朝爲念。
  - MT: Vì phải cùng hậu duệ họ Lê nỗ lực không ngừng, nên mục tiêu duy nhất của người ấy chính là khôi phục lại triều đại trước.
- Vi: Chỉ vì lời dèm pha ly gián mà không tránh khỏi treo mũ tháo giày để ngoao du nơi quan đi, | bắt chước chuyện tướng Phục Ba ngày xưa, | **cùng con cháu họ Lê rong ruổi,** | **chỉ mong khôi phục tiên triều.**

**2.3 1-1** p=1.000
- 漢 `zh2.3-0098` 景堅據象大罵曰：「反賊！
  - MT: Cảnh Kiên giận dữ la lên: “Kẻ phản bội!”
- Vi: **Cảnh Kiên ngồi trên lưng voi lớn tiếng mắng rằng:** | “Đồ phản trắc bội chúa hàng giặc, | nay lại tới đây định. | nộp đầu hay sao?”.

**3.1 1-2** p=0.579
- 漢 `zh3.1-0068` 節制官督兵攻略西、南二道各縣而回。
  - MT: Kiềm chế quan lại, chỉ huy binh sĩ tiến công các huyện thuộc hai tuyến Tây và Nam rồi quay trở về.
- Vi: Thấy chưa có cơ hội đánh lớn, | **quan Tiết chế đốc thúc binh lính,** | **đi đánh lấy các huyện thuộc hai đạo Tây và Nam rồi trở về Thàng Long.**

**3.1 1-1** p=0.997
- 漢 `zh3.1-0075` 東北人民同獲息肩矣。
  - MT: Người dân vùng Đông Bắc cũng được yên thân rồi.
- Vi: Lại nói đến triều Mạc sau khi quan quân nhà Lê quay về phía Tây, | vua tôi được yên nghỉ, | **nhân dân Đông Bắc cũng tạm thảnh thơi.**

**3.2 1-1** p=1.000
- 漢 `zh3.2-0008` 命士卒收取糧食。
  - MT: Ra lệnh cho binh sĩ thu gom lương thực.
- Vi: **Quan Tiết chế sai quân sĩ thu góp lương thực,** | rồi ra lệnh cho quân thủy bộ cùng tiến, | đóng quân ở Trại Kiều.

**3.3 1-2** p=1.000
- 漢 `zh3.3-0082` 其振、海、薊、壯等郡出金城以截上路。
  - MT: Các quận như Kỳ Chấn, Hải, Kế, Tráng v.v. xuất quân từ Kim Thành để chặn đường tiến quân của kẻ cướp Thủy Đường.
- Vi: **Các quận công Chấn, Hải, Kế,** | **Tráng ra huyện Kim Thành để chặn đường;** | bọn Hoàng Thái tế tiến đánh phía Bắc, | còn Ngài thì dẫn chúng tôi tiến đánh phía Nam.

**4.2 1-2** p=0.999
- 漢 `zh4.2-0038` 見者不能無「燕麥，兒葵」之感。
  - MT: Nhìn thấy nơi này, ai cũng không khỏi xúc động trước “yến mạch, hạt óc chó”.
- Vi: Trải bao năm tháng, | chùa Bụt Đà đã trở thành Ông Phồng, | chỉ còn trơ lại một cái nền thôi, | **ai trông thấy cũng không thể không ngậm ngùi về cảnh “thố quỳ,** | **yến mạch”.**

**4.2 1-2** p=0.987
- 漢 `zh4.2-0071` 斬賊首不可勝數，大獲雄象七隻，獻納軍門。
  - MT: Chém được vô số tên cướp, bắt được bảy con voi khổng lồ, dâng lên quân đội.
- Vi: Thái phó Thanh quận công lấy Thiếu bảo Thư quận công làm Tiên phong, | đốc đại quân tiến đến Bẩm Châu phá tan đảng giặc, | **bắt được nguy Hùng quận công cùng bảy thớt voi đực,** | **chém mấy trăm thủ cấp đem dâng nạp trước cửa quân.**

**4.3 1-1** p=1.000
- 漢 `zh4.3-0024` 故左公之於季歷而。
  - MT: Vì vậy, Tả Công đối với Kỷ Lịch mà.
- Vi: **Bởi vậy Cổ Công muốn truyền ngôi cho Quý Lịch,** | mà có thể khiến cho Thái Bá, | Trọng Ung biết chạy tới Kinh Man.

**4.3 1-1** p=0.718
- 漢 `zh4.3-0035` 速速早往，不可
  - MT: Hãy nhanh chóng đến ngay, tuyệt đối không được trễ.
- Vi: **Mong con mau mau đến ngay,** | chớ nên chậm trễ.

**4.4 1-1** p=1.000
- 漢 `zh4.4-0021` 吏部施行。
  - MT: Bộ Lại thi hành.
- Vi: Vua xuống chiếu phàm những ai thuộc cơ đội các doanh có công trong đợt tiến đánh Cao Bằng, | diệt trừ giặc Mạc, | đều được gia thăng chức tước, | **Bộ Lại theo đó thi hành.**

**4.4 1-1** p=0.444
- 漢 `zh4.4-0023` 勅揚武威勇翊運贊治功臣，特進輔國上將軍南軍都督府都督同知勝郡公柱國上秩阮景河，爲
  - MT: Chiếu phong tước cho công thần có công lao lớn trong việc bảo vệ đất nước và cai trị đất nước một cách hiệu quả; đặc biệt thăng ông阮景河 lên chức Tổng tư lệnh quân đội phía Nam, kiêm chức vụ Đô đốc quân đội, với cấp bậc cao nhất.
- Vi: **“Sắc cho Dương vũ uy dũng dực vận tán trị công thần Đặc tiến Phụ quốc Thượng tướng quân Nam quân Đô đốc phủ Đô đốc đồng tri Thắng quận công trụ quốc thượng trật Nguyễn Cảnh Hà đã đi theo Nguyên soái thống quốc chính Thanh Đô vương đánh giặc Mạc ở Cao Bằng biết chấp hành mệnh lệnh,** | hăng hái xông lên, | đốt cháy doanh trại quân ngụy, | có công, | triều đình đã bàn bạc, | đáng được thăng chức Tả Đô đốc, | nay cho làm Dương vũ uy dũng Dực vận tán trị công thần Đặc tiến Phụ quốc Thượng tướng quân Đô đốc phủ Tả Đô đốc Thắng quận công trụ quốc thượng trật.

**4.4 1-8** p=0.801
- 漢 `zh4.4-0039` 此時國家倚爲心腹爪牙重任，許以入朝預議政事，加給兵四千，民四縣南塘、真福、芙蓉、青沔，馬百餘，雄象三十隻並舟船、鐵船、草船不勝計焉。
  - MT: Lúc bấy giờ, nhà nước coi người này là trụ cột quan trọng, giao cho nhiệm vụ quan trọng, cho phép ông vào triều tham gia bàn bạc chính sự. Nhà nước cấp cho ông bốn nghìn binh sĩ, bốn huyện Nam Đường, Chân Phúc, Phù Dung, Thanh Miện, hơn một trăm con ngựa, ba mươi con voi khổng lồ, cùng vô số thuyền bè: thuyền sắt, thuyền cỏ.
- Vi: Bấy giờ nhà nước xem Thắng quận công như tay chân tâm phúc, | do đó trọng dụng, | cho phép vào triều dự bàn chính sự, | cấp cho quân bốn nghìn, | dân bốn huyện Nam Đường, | **Chân Phúc,** | **Phù Dung,** | **Thanh Miện,** | **ngựa hơn một trăm con,** | **voi đực ba mươi thớt,** | **cùng thuyền son,** | **thuyền sắt,** | **thuyền cỏ không thể nào kể hết (Ghi chú: Họ Nguyễn từ đời Tấn quốc công đến giờ, triều đình đã chuẩn cấp dân hai huyện Nam Đường và Chân Phúc, cho phép được liên cai liên doanh.**

**4.4 1-3** p=0.774
- 漢 `zh4.4-0052` 受帝位於家傳，甫登大寶。
  - MT: Nhận ngôi hoàng đế từ di chúc gia tộc, vừa lên ngôi cao quý.
- Vi: **“Hoàng thượng chế rằng:** | **Nhân đế vị tự gia truyền,** | **mới lên ngôi báu:** | cho Lão thần được tước trọng, | đền đáp cộng lao.

## Posterior của bead trên đường MAP

2339 bead; ≥ 0.9: **82.9%**, ≥ 0.95: **79.1%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 2 |  |
| [0.10, 0.20) | 3 |  |
| [0.20, 0.30) | 6 |  |
| [0.30, 0.40) | 16 |  |
| [0.40, 0.50) | 30 | █ |
| [0.50, 0.60) | 54 | █ |
| [0.60, 0.70) | 86 | ██ |
| [0.70, 0.80) | 77 | ██ |
| [0.80, 0.90) | 125 | ███ |
| [0.90, 0.95) | 89 | ██ |
| [0.95, 0.99) | 232 | ██████ |
| [0.99, 1.00] | 1619 | ██████████████████████████████████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 1925/2271 (84.8%), Việt 4738/5810 (81.5%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 1.1 | 159 | 61.0% | 22 |
| 1.2 | 123 | 79.7% | 10 |
| 1.3 | 145 | 88.3% | 7 |
| 1.4 | 166 | 81.3% | 14 |
| 2.1 | 162 | 85.8% | 1 |
| 2.2 | 146 | 94.5% | 3 |
| 2.3 | 150 | 84.7% | 7 |
| 2.4 | 132 | 83.3% | 10 |
| 3.1 | 140 | 90.0% | 5 |
| 3.2 | 152 | 86.8% | 6 |
| 3.3 | 157 | 85.4% | 4 |
| 3.4 | 186 | 89.8% | 5 |
| 4.1 | 109 | 84.4% | 1 |
| 4.2 | 127 | 69.3% | 19 |
| 4.3 | 149 | 83.9% | 6 |
| 4.4 | 136 | 76.5% | 17 |

## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)

| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |
|---|---|---|---|
| len + shape | 67.1% | 0.776 | 0.871 |
| len + hv + shape | 76.7% | 0.897 | 0.956 |
| len + chrf + hv + shape | 79.6% | 0.924 | 0.964 |
| len + emb + mtemb + shape | 83.5% | 0.951 | 0.978 |
| len + emb + mtemb + chrf + hv + shape | 82.9% | 1.000 | 1.000 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 399)

**1.1 1-2** p=0.866 (emb 0.53, mt 0.52, chrf 0.27, hv 0.22, len_abs 0.41)
- 漢 `zh1.1-0021` 遂引入那處，指之曰：「此爾先人亡身處也。」
  - MT: Rồi dẫn người kia đến chỗ đó, chỉ vào mà nói: “Đây chính là nơi tổ tiên ngươi mất mạng.”
- Vi `vi1.1-0077` Đoạn dẫn Cảnh vào eo Chó Đẻ chỉ tay nói:
- Vi `vi1.1-0078` “Đây chẳng phải là nơi tiên nhân của anh hóa thân đó sao?”

**1.1 1-2** p=0.796 (emb 0.80, mt 0.82, chrf 0.51, hv 0.00, len_abs 0.18)
- 漢 `zh1.1-0062` 擡頭一望，日已啣山。
  - MT: Ngẩng đầu nhìn lên, mặt trời đã khuất sau núi.
- Vi `vi1.1-0181` ngẩng mặt trông lên,
- Vi `vi1.1-0182` mặt trời đã gác núi.

**1.1 1-2** p=0.828 (emb 0.61, mt 0.68, chrf 0.27, hv 0.04, len_abs 0.12)
- 漢 `zh1.1-0094` 因此，心不忍離，憑守先人舊宅，蓋築卑狹以居家小。
  - MT: Vì vậy, lòng không nỡ rời đi, nên vẫn ở lại ngôi nhà cũ của tổ tiên, xây dựng một căn nhà nhỏ hẹp để sinh sống.
- Vi `vi1.1-0271` Vì mộ các cụ hiện còn tại Chùa Nùng nên chúng tôi không nỡ rời bỏ,
- Vi `vi1.1-0272` định cứ lưu lại đây để giữ chỗ ở cũ của tổ tiên.

**1.1 1-0** p=0.613
- 漢 `zh1.1-0099` 老翁暗知灝意，且言語非出於尋常。
  - MT: Lão nhân biết rõ ý của Hạo, và lời nói ấy không phải là điều bình thường.

**1.2 1-1** p=0.702 (emb 0.62, mt 0.67, chrf 0.05, hv 0.00, len_abs 1.18)
- 漢 `zh1.2-0097` 一向耕種常事不提。
  - MT: Chuyện cày cấy hàng ngày thì không cần nhắc đến.
- Vi `vi1.2-0235` đây khỏi phải bàn thêm.

**1.2 1-1** p=0.811 (emb 0.63, mt 0.63, chrf 0.31, hv 0.28, len_abs 0.09)
- 漢 `zh1.2-0102` 後暉卒。
  - MT: Sau đó,阮暉 qua đời.
- Vi `vi1.2-0251` Sau đó Huy mất,

**1.4 1-2** p=0.748 (emb 0.70, mt 0.81, chrf 0.29, hv 0.42, len_abs 0.93)
- 漢 `zh1.4-0019` 中宗覽表畢，付下廷議。
  - MT: Hoàng đế Trung Tông xem xong bản tấu, liền chuyển sang thảo luận trong triều.
- Vi `vi1.4-0046` Vua Trung Tông xem biểu xong,
- Vi `vi1.4-0047` đưa xuống cho đình thần bàn bạc.

**1.4 1-3** p=0.816 (emb 0.73, mt 0.78, chrf 0.29, hv 0.27, len_abs 0.30)
- 漢 `zh1.4-0123` 誓畢，各分兵守壘門，鑿壕樹栅，以防莫兵。
  - MT: Sau khi tuyên thệ xong, mọi người chia quân canh giữ các cổng phòng thủ, đào hào và dựng rào để ngăn chặn quân địch.
- Vi `vi1.4-0353` Thể xong,
- Vi `vi1.4-0354` ai nấy chia nhau giữ các cửa thành lũy,
- Vi `vi1.4-0355` đào hào cắm chông để đề phòng quân nhà Mạc.

**1.4 1-1** p=0.837 (emb 0.69, mt 0.78, chrf 0.33, hv 0.41, len_abs 0.04)
- 漢 `zh1.4-0134` 退守筆剛江。
  - MT: Rút về phòng thủ ở sông Bích Cương.
- Vi `vi1.4-0381` lui về giữ sông Bút Cương.

**2.1 1-3** p=0.736 (emb 0.63, mt 0.64, chrf 0.19, hv 0.34, len_abs 0.70)
- 漢 `zh2.1-0031` 正是：一條軍旅嚴屯所，萬賴江山總帖聲。
  - MT: Đúng là: Một đồn quân sự vững chắc, toàn nhờ tiếng tăm của bậc anh hùng để củng cố.
- Vi `vi2.1-0095` Thực là:
- Vi `vi2.1-0096` Một đoàn quân lính nghiêm đồn sở,
- Vi `vi2.1-0097` Vạn Lại non sông vẫn lắng yên.

**2.1 1-4** p=0.460 (emb 0.61, mt 0.66, chrf 0.21, hv 0.15, len_abs 1.12)
- 漢 `zh2.1-0151` 正是破彼心腹，彼則徬徨救本不暇，吾以逸待之，曷有不勝？」
  - MT: Chính là phá vỡ tinh thần quân địch, khiến họ bối rối không kịp cứu viện. Ta chờ họ ở nơi an toàn, làm sao mà họ không thua?
- Vi `vi2.1-0414` thì thật là đấm trúng tim gan,
- Vi `vi2.1-0415` khiến họ bàng hoàng không còn sức nào để tự cứu.
- Vi `vi2.1-0416` Ta lấy quân được ngơi nghỉ đương đầu với họ,
- Vi `vi2.1-0417` thì làm gì mà không thắng được”.

**2.2 1-3** p=0.819 (emb 0.76, mt 0.70, chrf 0.15, hv 0.13, len_abs 1.28)
- 漢 `zh2.2-0071` 公若因其不意，設兵伏之，彼必成擒矣。」
  - MT: Nếu ngài bất ngờ bố trí quân ẩn náu để phục kích họ, chắc chắn bọn chúng sẽ bị bắt.
- Vi `vi2.2-0196` Nếu như ngài nhân lúc Tấn quận công không phòng bị,
- Vi `vi2.2-0197` cho quân mai phục,
- Vi `vi2.2-0198` thì thế nào cũng bắt sống được ông ta”.

**2.3 1-1** p=0.883 (emb 0.61, mt 0.63, chrf 0.21, hv 0.13, len_abs 0.16)
- 漢 `zh2.3-0063` 即日，推使軍人，嚴如紐禁，更守甚密。
  - MT: Ngay trong ngày, họ ra lệnh cho binh sĩ kiểm soát chặt chẽ như thắt dây, và giữ bí mật càng kỹ lưỡng hơn nữa.
- Vi `vi2.3-0168` Ngay ngày hôm ấy Quyện ra lệnh cho quân lính cấm ngặt không cho Tấn công đi lại.

**2.3 1-2** p=0.788 (emb 0.65, mt 0.61, chrf 0.22, hv 0.00, len_abs 0.26)
- 漢 `zh2.3-0142` 太王聞之，痛哭，愛惜殊甚。
  - MT: Khi nghe tin ấy, Đại Vương khóc thảm thiết, vô cùng yêu quý người ấy.
- Vi `vi2.3-0384` Phủ tiết chế Trưởng quốc công nghe tin,
- Vi `vi2.3-0385` tiếc thương vô hạn.

**2.4 0-1** p=0.821
- Vi `vi2.4-0093` Người con gái thứ hai là Ngọc Sử (cùng mẹ với Thụy Trung hầu, lúc đầu gả cho Trinh quận công, sau tái giá, lấy Xuân Dương hầu).

**2.4 1-3** p=0.841 (emb 0.60, mt 0.82, chrf 0.49, hv 0.39, len_abs 2.21)
- 漢 `zh2.4-0083` 前鋒陽郡公見應兵既接，即推兵擺陣，使屬將信郡公景堅督銳兵前進，景堅躍爲先衝，與莫兵鏖戰於陣前。
  - MT: Tướng tiên phong Dương Quận Công thấy quân địch đã tiến đến, liền điều quân bố trí thành trận thế, giao cho tướng dưới quyền là Tín Quận Công Cảnh Kiên chỉ huy binh sĩ tinh nhuệ tiến lên. Cảnh Kiên xung phong đi đầu, giao tranh ác liệt với quân Mạc ngay tại trận mạc.
- Vi `vi2.4-0224` Tiên phong Dương quận công thấy lực lượng tiếp viện đã tới,
- Vi `vi2.4-0225` bèn cho quân dàn trận.
- Vi `vi2.4-0226` Sai thuộc tướng là Tín quận công Cảnh Kiên đốc quân tinh nhuệ ấn lên.

**3.1 1-3** p=0.866 (emb 0.61, mt 0.69, chrf 0.46, hv 0.43, len_abs 0.92)
- 漢 `zh3.1-0069` 三月，凱還，從鷹天天關道。
  - MT: Tháng Ba, Khải trở về, đi theo đường ải Thiên Điền.
- Vi `vi3.1-0157` Tháng ba khải hoàn.
- Vi `vi3.1-0158` Quan quân theo đường Ứng Thiên,
- Vi `vi3.1-0159` Thiên Quan mà đi,

**3.2 1-5** p=0.768 (emb 0.68, mt 0.76, chrf 0.30, hv 0.26, len_abs 0.31)
- 漢 `zh3.2-0148` 正是：南國有人誰敢侮，北潘起敬贈交儀。
  - MT: Đúng vậy: Ở nước phương Nam, ai dám xúc phạm người ấy? Người phương Bắc đều kính trọng và dâng tặng những món quà để thể hiện sự tôn kính.
- Vi `vi3.2-0342` Thật là:
- Vi `vi3.2-0343` Nước Nam có nhân tài,
- Vi `vi3.2-0344` ai dám coi nhẹ,
- Vi `vi3.2-0345` Phương Bắc sinh kính trọng,
- Vi `vi3.2-0346` đặt mối hang giao.

**3.3 1-3** p=0.893 (emb 0.62, mt 0.87, chrf 0.63, hv 0.25, len_abs 1.84)
- 漢 `zh3.3-0021` 迨秋八月二十四日，世宗毅皇帝上賓於天矣。
  - MT: Đến ngày 24 tháng 8 mùa thu, Hoàng đế Thế Tông Nghị đã lên thiên đàng.
- Vi `vi3.3-0048` Ngày 24 tháng 8,
- Vi `vi3.3-0049` mùa thu,
- Vi `vi3.3-0050` Thế Tông Nghị Hoàng đế về chầu trời.

**3.3 1-4** p=0.513 (emb 0.57, mt 0.76, chrf 0.26, hv 0.34, len_abs 1.41)
- 漢 `zh3.3-0095` 及太王薨，平安王掌握兵符，進討莫氏，我亦總率鎮兵，効順勤王之義，厥功不在人下。
  - MT: Khi Vua Thái mất, Vua Bình An nắm giữ chìa khóa quân đội, tiến quân đánh dẹp nhà Mạc. Tôi cũng chỉ huy toàn bộ quân đội, thực hiện nghĩa vụ trung thành phục vụ nhà vua; công lao của tôi không kém gì người khác.
- Vi `vi3.3-0239` Đến khi Thái Vương mất,
- Vi `vi3.3-0240` Bình An vương nắm giữ binh quyền để đánh họ Mạc,
- Vi `vi3.3-0241` ta cũng đã đưa hết quân ở phiên trấn ra Bắc,
- Vi `vi3.3-0242` theo nghĩa cần vương.

**3.3 1-2** p=0.673 (emb 0.77, mt 0.79, chrf 0.39, hv 0.05, len_abs 1.45)
- 漢 `zh3.3-0102` 當今高飛遠走之謀，從何處見，願開迷路。」
  - MT: Kế hoạch bay cao bay xa ngày nay, lấy đâu mà thấy được? Xin hãy chỉ lối cho kẻ lạc đường.
- Vi `vi3.3-0262` nay kế cao bay xa chạy như thế nào,
- Vi `vi3.3-0263` xin bày đường chỉ lối”.

**3.4 1-3** p=0.795 (emb 0.60, mt 0.79, chrf 0.35, hv 0.50, len_abs 1.51)
- 漢 `zh3.4-0026` 豈意臣兄舒郡公阮景堅忽先人之言，妄與姦臣阮潢陰謀結黨。
  - MT: Làm sao ngờ được rằng anh trai tôi, công tước xứ Shu là Nguyễn Cảnh Kiên, lại phớt lờ lời dạy của tổ tiên, cùng với kẻ gian phiệt Nguyễn Hoàng âm mưu lập phe.
- Vi `vi3.4-0084` Ngờ đâu anh của bọn thần là Thư quận công Nguyễn Cảnh Kiên coi thường lời dạy của cha,
- Vi `vi3.4-0085` mù quáng cùng tên gian thần Nguyễn Hoàng âm mưu kết bè kết đảng,
- Vi `vi3.4-0086` bọn thần ai cũng nom thấy.

**4.1 1-2** p=0.378 (emb 0.78, mt 0.95, chrf 0.60, hv 0.23, len_abs 0.32)
- 漢 `zh4.1-0072` 乃判謂景河曰：「汝之祖父多有勳勞於國。
  - MT: Rồi ngài phán với Cảnh Hà rằng: “Ông nội ngươi đã có nhiều công lao cho đất nước.”
- Vi `vi4.1-0179` bèn phán bảo Cảnh Hà rằng:
- Vi `vi4.1-0180` “Ông nội của anh đã có nhiều công lao đối với nước.

**4.2 1-2** p=0.572 (emb 0.72, mt 0.77, chrf 0.30, hv 0.11, len_abs 2.45)
- 漢 `zh4.2-0023` 聖址棟宇既完，又有繪作佛像，厥相甚多，尚來功德。
  - MT: Khi các công trình tại địa điểm thiêng liêng được hoàn thành, người ta còn vẽ nhiều tượng Phật; số lượng tượng rất nhiều, thật là một công đức to lớn.
- Vi `vi4.2-0050` Chùa tu sửa xong,
- Vi `vi4.2-0051` lại tạc nhiều tượng Phật để thờ.

**4.2 1-3** p=0.888 (emb 0.72, mt 0.83, chrf 0.28, hv 0.37, len_abs 1.93)
- 漢 `zh4.2-0050` 古人云：「積善必有餘慶」，此之謂也。
  - MT: Người xưa có câu: “Tích thiện tất có dư phúc”, chính là ý này.
- Vi `vi4.2-0105` Người xưa thường nói:
- Vi `vi4.2-0106` “Chứa điều thiện ắt có mọi tốt lành” (tích thiện tất hữu dư khương),
- Vi `vi4.2-0107` ấy là nói về tôn ông đó.

**4.3 1-5** p=0.887 (emb 0.64, mt 0.78, chrf 0.36, hv 0.39, len_abs 0.28)
- 漢 `zh4.3-0071` 却說勝郡公景河兵至義安，聞岳郡公屯於東城満爐處，乃率本部象馬諸軍，移駐於南塘沙南市，以觀動靜。
  - MT: Nói về Tướng quân Thắng, ông Cảnh Hà khi quân đội của mình đến Y An, nghe nói Tướng quân Nhạc đang đóng quân ở khu vực Đông Thành Mãn Lô, liền dẫn theo quân đội và các loại binh mã của mình, chuyển trại đến khu vực Nam Đường Sa Nam Thị để theo dõi tình hình.
- Vi `vi4.3-0171` Lại nói Thắng quận công Cảnh Hà đem quân tới Nghệ An.
- Vi `vi4.3-0172` Nghe tin Nhạc quận công đóng quân ở xứ Vạn Lô,
- Vi `vi4.3-0173` huyện Đông Thành,
- Vi `vi4.3-0174` Cảnh Hà bèn dời quân bản bộ cùng voi ngựa đến đóng ở chợ Sa Nam,
- Vi `vi4.3-0175` huyện Nam Đường để xem động tĩnh.

**4.3 1-5** p=0.477 (emb 0.60, mt 0.71, chrf 0.37, hv 0.54, len_abs 0.77)
- 漢 `zh4.3-0119` 有朝廷簽議，加升都督簽事職，可爲揚武威勇功臣，特進輔國上將軍，南軍都督府都督簽事勝
  - MT: Có sắc lệnh của triều đình nâng chức cho ông lên chức Đô đốc Thiêm sự; vì là người có công lớn trong việc dẹp loạn ở vùng Đông Lũ và Thổ Khối, nên được phong thêm chức Tướng quân phụ quốc cấp cao, đồng thời giữ chức Đô đốc Thiêm sự tại Phủ Đô đốc quân đội miền Nam.
- Vi `vi4.3-0283` Thổ Khối thuộc đạo Gia Lâm,
- Vi `vi4.3-0284` có công hơn những người khác,
- Vi `vi4.3-0285` đáng thăng chức phẩm.
- Vi `vi4.3-0286` Triều đình đã bàn bạc,
- Vi `vi4.3-0287` gia thăng chức Đô đốc Thiêm sự Thắng quận công trụ quốc thượng trật.

**4.4 0-1** p=0.802
- Vi `vi4.4-0083` Bấy giờ nhà nước xem Thắng quận công như tay chân tâm phúc,

**4.4 1-0** p=0.712
- 漢 `zh4.4-0063` 從事迪於坤
  - MT: Cống hiến hết mình cho đất nước.

**4.4 1-4** p=0.623 (emb 0.70, mt 0.70, chrf 0.30, hv 0.32, len_abs 0.65)
- 漢 `zh4.4-0068` 文武有功幹者，各升一次，有朝廷簽議，應升少傅職，可爲揚武威勇翊運贊治功臣，特進輔國上將軍
  - MT: Những người có công lao trong lĩnh vực văn và võ đều được thăng chức một cấp; nếu có sự phê chuẩn của triều đình, họ có thể được bổ nhiệm vào chức Thượng phụ, trở thành những bậc anh hùng dũng cảm góp phần củng cố quốc gia và giúp ích cho việc trị nước, đồng thời được thăng chức lên Tướng quân phụ quốc.
- Vi `vi4.4-0148` Nay nhân lúc lên ngôi đổi niên hiệu,
- Vi `vi4.4-0149` Đại Nguyên soái thống quốc chính Sư phụ Thanh vương có xin thăng cho những quan viên văn võ có công mỗi người một bậc,
- Vi `vi4.4-0150` đã đưa xuống cho triều đình bàn bạc,
- Vi `vi4.4-0151` đánh thăng cho người chức Thiếu phó,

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
