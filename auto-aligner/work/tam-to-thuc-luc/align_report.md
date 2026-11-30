# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 506 | 3587 |
| 2 | 356 | 2456 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` +1.49, `len_abs` -3.33, `emb` +0.58, `emb_m` +1.30, `mt` +0.61, `mt_m` +0.64, `chrf` -0.18, `chrf_m` +0.02, `hv` +0.28, `hv_m` +1.03, `hv_mass` +0.78, `ent_hit` +0.37, `ent_miss` -0.68, `num_hit` +0.71, `num_miss` -0.72, `cut_mid` -0.34, `a_gt1` -0.29, `t11` +1.39, `t12` -0.80, `t13` -1.13, `t14` -0.21, `t15` -0.06, `t16` +0.00, `t17` +0.00, `t18` +0.00, `t19` +0.00, `t110` +0.00, `t111` +0.00, `t112` +0.00, `t113` +0.00, `t114` +0.00, `t115` +0.00, `t116` +0.00, `t21` +0.06, `t22` -0.65, `t23` -0.59, `t24` -0.15, `t25` +0.00, `t26` -0.07, `t27` +0.00, `t28` +0.00, `t29` +0.00, `t210` +0.00, `t211` +0.00, `t212` +0.00, `t213` +0.00, `t214` +0.00, `t215` +0.00, `t216` +0.00, `t31` +0.67, `t32` -1.00, `t33` -0.22, `t34` -0.32, `t35` -0.04, `t36` +0.00, `t37` +0.00, `t38` +0.00, `t39` +0.00, `t310` +0.00, `t311` +0.00, `t312` +0.00, `t313` +0.00, `t314` +0.00, `t315` +0.00, `t316` +0.00, bias -4.98

Prior Hán-first cố định (cộng vào logit, đơn vị thô): `a_gt1` -1.00, `cut_mid` +1.50 — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).

## Kiểu bead (đường MAP)

Hàng = câu Hán (a) × vế Việt (b).

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-1 | 832 | 62.1% | 0.955 |
| 3-1 | 155 | 11.6% | 0.857 |
| 2-1 | 137 | 10.2% | 0.845 |
| 1-2 | 83 | 6.2% | 0.794 |
| 0-1 | 39 | 2.9% | 0.675 |
| 1-0 | 39 | 2.9% | 0.742 |
| 2-2 | 22 | 1.6% | 0.735 |
| 2-5 | 7 | 0.5% | 0.688 |
| 1-3 | 5 | 0.4% | 0.581 |
| 3-3 | 5 | 0.4% | 0.653 |
| 2-3 | 4 | 0.3% | 0.511 |
| 3-5 | 3 | 0.2% | 0.911 |
| 2-4 | 3 | 0.2% | 0.678 |
| 3-6 | 2 | 0.1% | 0.536 |
| 1-4 | 2 | 0.1% | 0.570 |
| 3-7 | 1 | 0.1% | 0.428 |
| 1-5 | 1 | 0.1% | 0.868 |

## Tách thêm ở ；

Hàng có câu Hán chứa ； bên trong: 0; thử tách (1 câu Hán, ≥ 2 vế Việt): 0; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): **0**.

## Đảo thứ tự (swap) và Việt thừa (đề xuất 5)

Liên kết phi đơn điệu tách khỏi DP: **3** (hàng 1-0 của câu Hán + hàng 0-1 của vế Việt, `tag: swap`). Vùng 校勘記 "bản Việt dài hơn": 0; hàng 0-1 gắn `vi_extra`: 0.

- 1.1 zh1.1-0237 ↔ vi1.1-0119 (pot 2.238): 進曰。 ↔ ngài tiếp:
- 1.2 zh1.2-0274 ↔ vi1.2-0278 (pot 4.088): 大慶元年。 ↔ niên hiệu Đại Khánh thứ ba (1316),
- 1.2 zh1.2-0372 ↔ vi1.2-0345 (pot 3.961): 大慶八年。 ↔ niên hiệu Đại Khánh thứ tám (1321),

## Cắt giữa câu Việt

1072/1301 hàng có Việt (82.4%) bắt đầu hoặc kết thúc giữa một câu Việt (ở dấu phẩy / chấm phẩy / hai chấm).

### 20 ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng

**1.1 0-1** p=0.336
- Vi: **Hôm ấy,** | triều đình và thôn dã tiếc thương, | gào khóc vang động đất trời.

**1.2 0-1** p=0.959
- Vi: Ngày mồng một tháng Giêng năm Ất Sửu, | **niên hiệu Khai Thái thứ hai (1325),** | bảo Huệ Quốc mẫu mời Sư về Cung Dưỡng Phúc giảng Kim cương kinh niệm tụng.

**1.1 3-1** p=1.000
- 漢 `zh1.1-0108` 英宗具表。
  - MT: Vua Anh Tông trình bày bản tấu.
- 漢 `zh1.1-0109` 請入大內。
  - MT: Xin mời vào trong cung.
- 漢 `zh1.1-0110` 受在家菩薩心戒。
  - MT: Giữ giới tâm của Bồ Tát sống tại gia.
- Vi: Mùa đông năm ấy, | **Anh Tông dâng biểu mời Điều Ngự vào đại nội để thọ tâm giới tại gia Bồ Tát.**

**1.1 1-1** p=1.000
- 漢 `zh1.1-0429` 其如佛法命脉何。
  - MT: Vậy mạch sống của Phật pháp thì sao?
- Vi: Tôn đức xuân thu đã cao mà xông pha sương tuyết như vậy, | **thì mạng mạch Phật pháp rồi sẽ ra sao?**

**1.1 1-1** p=1.000
- 漢 `zh1.1-0438` 時節而已矣。
  - MT: Chỉ là thời tiết mà thôi.
- Vi: Điều Ngự bùi ngùi bảo: | **“Thời tiết đó thôi”,** | liền cầm gậy xuống núi, | đi theo chỉ có một thị giả.

**1.1 1-1** p=1.000
- 漢 `zh1.1-0551` 奄然順化。
  - MT: Dần dần thích nghi một cách tự nhiên.
- Vi: Nói xong, | liền nằm theo thế sư tử, | **an nhiên viên tịch.**

**1.1 1-1** p=0.999
- 漢 `zh1.1-0552` 至二日夜間。
  - MT: Đến đêm ngày thứ hai.
- Vi: **Đến đêm thứ hai,** | Bảo Sát phụng di chúc hỏa thiêu Điều Ngự ngay nơi am ấy.

**1.2 3-1** p=0.948
- 漢 `zh1.2-0168` 已嗣蒙其大法者。
  - MT: Những ai đã được thừa hưởng pháp lớn ấy.
- 漢 `zh1.2-0169` 夫何隊眾。
  - MT: Đó là đội ngũ nào vậy?
- 漢 `zh1.2-0170` 猶或泥於常規。
  - MT: Hoặc vẫn mắc kẹt trong quy tắc thông thường.
- Vi: Bởi vì, | **Sư là bậc nối dòng pháp chính thống chứ đâu phải như những Tăng chúng khác mà còn phải câu nệ vào những quy định thông thường.**

**1.2 1-1** p=1.000
- 漢 `zh1.2-0281` 僧堂。
  - MT: Chùa của các nhà sư.
- Vi: Tại chùa Siêu Loại đúc ba pho tượng Phật đều cao 17 thước, | và xây điện Phật, | gác kinh, | **nhà Tăng,** | gồm 33 sở, | Sư đều đặt tên.

**1.2 1-1** p=1.000
- 漢 `zh1.2-0306` 金杵付慧燭。
  - MT: Cây búa vàng được trao cho Huệ Chúc.
- Vi: Tháng 2 năm Đinh Ty, | niên hiệu Đại Khánh thứ tư (1317), | Sư bị bệnh nặng, | bèn đem y và tâm kệ do Điều Ngự truyền lại cho Huyền Quang, | đem pháp khí, | tích trượng trao cho Cảnh Ngung, | phất tử trao cho Cảnh Huy, | trúc bề trao cho Tuệ Quán, | kinh sách và dụng cụ hành pháp trao cho Tuệ Nhiên, | linh vàng trao cho Hải Ấn, | **chày vàng trao cho Tuệ Chúc.**

**1.2 1-1** p=0.924
- 漢 `zh1.2-0379` 先是一英宗與太后及宮嬪等血寫大藏經五千餘卷。
  - MT: Đầu tiên, Vua Anh Tông cùng Hoàng thái hậu và các cung nữ đã cùng nhau viết ra hơn năm nghìn cuốn kinh Đại Tạng bằng máu của mình.
- Vi: **Đại tạng này trước đây Anh Tông cùng Thái hậu và các cung tần chích máu viết hơn 5000 quyển,** | đến khi xong Thái Thượng hoàng mới xuống chiếu khiến Sư viết lời bạt ấy.

**1.2 1-1** p=1.000
- 漢 `zh1.2-0464` 三月十五日。
  - MT: Ngày 15 tháng 3.
- Vi: **Ngày rằm tháng 3,** | Sư phụng chiếu truyền giới xuất gia Bồ tát cho Chiêu Từ Hoàng Thái phi.

**1.2 2-1** p=0.990
- 漢 `zh1.2-0640` 若察及語言。
  - MT: Nếu xem xét đến ngôn ngữ.
- 漢 `zh1.2-0641` 則未見死症。
  - MT: Thì chưa thấy bệnh chết người.
- Vi: Là Tổ sư tự tại, | cần đi thì đi, | cần ở thì ở, | không thể biết được, | **như xét đến giọng nói thì chưa thấy có triệu chứng gì sắp chết.**

**1.2 1-2** p=0.510
- 漢 `zh1.2-0714` 參學有初得法弟子。
  - MT: Có những đệ tử mới bắt đầu học đạo.
- Vi: **Ngoài ra,** | **các đệ tử theo học mới đắc pháp có:** | Tiểu Huệ bà, | Tuyên Từ Hoàng Thái hậu, | Từ Huệ Tỳ kheo ni, | Thiên Trinh Trưởng công chúa, | vua Anh Tông, | Thái Thượng hoàng, | Động Nhiên Tấn, | Tư đồ Văn Huệ công, | Hồ Thiên Đức, | Uy Huệ Vương, | Tùng Liêu Tế, | Chương Văn Thượng Vị hầu, | Luân ở Đẩu Am, | Khôi ở Tố Am, | Quách Sơn, | Nhãn ở Tích Sơn, | Quan ở Ái Châu, | Cư ở Không Sơn, | Di ở Thẩm Am, | Nhu ở Tiên Giá, | Minh ở Hải Triều, | Tiệt ở Hư Đường, | Huệ Đại Tôn giả ở Tế Giang.

**1.3 1-4** p=0.735
- 漢 `zh1.3-0024` 除牧民不受趣樂田園優遊歲月。
  - MT: Ngoại trừ những người chăn nuôi, họ không được tận hưởng cuộc sống yên bình và thư giãn ở nông thôn.
- Vi: **Vì thế vua cho làm quan,** | **nhưng ông từ chối,** | **trở về vui thú ruộng vườn,** | **thảnh thơi ngày tháng,** | ham xem sách lạ truyện kỳ.

**1.3 1-1** p=0.996
- 漢 `zh1.3-0070` 人之爲道豈他尋。
  - MT: Con người tu theo Đạo, đâu cần tìm kiếm nơi khác.
- Vi: **Nhân chi vi đạo khởi tha tầm,** | Tâm tức Phật hề, | Phật tức tâm.

**1.3 1-1** p=1.000
- 漢 `zh1.3-0286` 若詐偽者有罪。
  - MT: Nếu kẻ lừa đảo phạm tội.
- Vi: **Nếu ngươi gian dối tất phải tội,** | ngươi hãy kính cẩn phụng mệnh.

**1.3 3-1** p=0.609
- 漢 `zh1.3-0319` 戶部宫憐憫其情。
  - MT: Bộ Hộ thương xót hoàn cảnh của người đó.
- 漢 `zh1.3-0320` 許供待歲暮。
  - MT: Chờ đợi cúng dường đến cuối năm.
- 漢 `zh1.3-0321` 備將黃金足數進納。
  - MT: Sẽ chuẩn bị đủ số vàng để nộp.
- Vi: Việc ấy đã trình lên bộ Hộ, | **quan trên bộ thương tình cho khất hẹn đến cuối năm phải nộp đủ số,** | quá hạn sẽ tâu lên triều đình, | vợ con điền sản sẽ tịch thu hết.

**1.3 1-1** p=1.000
- 漢 `zh1.3-0404` 待來年再到求道。
  - MT: Đợi đến năm sau sẽ quay lại để tìm đạo.
- Vi: Sư ngâm nga hai ba bận, | lúc đó thiếp bèn bước vào phòng, | từ giã sư xin về thăm cha mẹ, | **hẹn sang năm lại đến học đạo.**

**1.3 3-1** p=0.999
- 漢 `zh1.3-0424` 六供香燈。
  - MT: Sáu thứ dâng lên gồm hương và đèn.
- 漢 `zh1.3-0425` 一齊排辨。
  - MT: Cùng nhau sắp xếp và kiểm tra.
- 漢 `zh1.3-0426` 師知其前日被宮女所試事由。
  - MT: Thầy biết rõ lý do vì sao ngày hôm trước mình lại bị các cung nữ thử thách.
- Vi: Sớm hôm sau tới Hội đàn, | thấy bốn mặt đều căng lụa vàng, | **bên trong bầy lẫn các tạp vật và đồ lục cúng sư hiểu ngay nguyên do là việc cung nữ tới thử hôm trước.**

## Posterior của bead trên đường MAP

1340 bead; ≥ 0.9: **71.3%**, ≥ 0.95: **64.5%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 0 |  |
| [0.10, 0.20) | 0 |  |
| [0.20, 0.30) | 5 |  |
| [0.30, 0.40) | 14 | █ |
| [0.40, 0.50) | 39 | ██ |
| [0.50, 0.60) | 67 | ███ |
| [0.60, 0.70) | 85 | ████ |
| [0.70, 0.80) | 76 | ███ |
| [0.80, 0.90) | 98 | ████ |
| [0.90, 0.95) | 92 | ████ |
| [0.95, 0.99) | 173 | ████████ |
| [0.99, 1.00] | 691 | ███████████████████████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 1236/1806 (68.4%), Việt 1006/1509 (66.7%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 1.1 | 463 | 63.7% | 38 |
| 1.2 | 553 | 73.4% | 23 |
| 1.3 | 324 | 78.7% | 17 |

## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)

| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |
|---|---|---|---|
| len + shape | 21.8% | 0.216 | 0.291 |
| len + hv + shape | 60.0% | 0.770 | 0.862 |
| len + chrf + hv + shape | 64.2% | 0.853 | 0.909 |
| len + emb + mtemb + shape | 67.3% | 0.861 | 0.915 |
| len + emb + mtemb + chrf + hv + shape | 71.3% | 1.000 | 1.000 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 384)

**1.1 2-1** p=0.866 (emb 0.72, mt 0.74, chrf 0.12, hv 0.61, len_abs 1.23)
- 漢 `zh1.1-0105` 化除淫祠。
  - MT: Tiêu trừ các đền thờ dâm dục.
- 漢 `zh1.1-0106` 教行十善。
  - MT: Dạy tu mười điều lành.
- Vi `vi1.1-0094` dạy dân chúng phá bỏ các dâm từ và thực hành thập thiện.

**1.1 3-1** p=0.445 (emb 0.51, mt 0.44, chrf 0.23, hv 0.09, len_abs 1.03)
- 漢 `zh1.1-0155` 進云。
  - MT: Tiến Vân.
- 漢 `zh1.1-0156` 畢竟如何。
  - MT: Dù sao đi nữa thì thế nào.
- 漢 `zh1.1-0157` 曰。
  - MT: Nói rằng:
- Vi `vi1.1-0134` Rốt cuộc như thế nào?

**1.1 3-5** p=0.782 (emb 0.61, mt 0.74, chrf 0.19, hv 0.20, len_abs 0.16)
- 漢 `zh1.1-0191` 畢竟作麼生。
  - MT: Dù sao thì cũng phải sống mà.
- 漢 `zh1.1-0192` 速道速道。
  - MT: Nhanh lên, nhanh lên.
- 漢 `zh1.1-0193` 僧擬議調御復一喝云。
  - MT: Vị sư định điều chỉnh lại, liền quát thêm một tiếng nữa.
- Vi `vi1.1-0159` vậy rốt cuộc thế nào?
- Vi `vi1.1-0160` Nói mau!
- Vi `vi1.1-0161` Nói mau!
- Vi `vi1.1-0162` Vị Tăng đắn đo toan nói.
- Vi `vi1.1-0163` Điều Ngự lại hét một tiếng, nói:

**1.1 0-1** p=0.525
- Vi `vi1.1-0168` Một vị Tăng khác hỏi:

**1.1 1-2** p=0.471 (emb 0.54, mt 0.56, chrf 0.33, hv 0.22, len_abs 1.22)
- 漢 `zh1.1-0265` 黃鶯樹上一枝華時如何。
  - MT: Cành hoa trên cây hoàng oanh lúc nở rộ thì thế nào?
- Vi `vi1.1-0217` Cây cao oanh đậu,
- Vi `vi1.1-0218` một cành hoa.

**1.1 1-1** p=0.545 (emb 0.59, mt 0.70, chrf 0.09, hv 0.00, len_abs 0.14)
- 漢 `zh1.1-0274` 是某甲話。
  - MT: Là lời của người kia.
- Vi `vi1.1-0225` Đó là câu thơ của con.

**1.1 1-0** p=0.491
- 漢 `zh1.1-0363` 問。
  - MT: Hỏi.

**1.1 2-2** p=0.428 (emb 0.51, mt 0.77, chrf 0.46, hv 0.56, len_abs 0.42)
- 漢 `zh1.1-0409` 命法螺開堂住持。
  - MT: Bổ nhiệm Pháp Loa làm trụ trì chùa.
- 漢 `zh1.1-0410` 調御講傳燈錄。
  - MT: Chỉnh biên “Kể chuyện truyền đăng lục”.
- Vi `vi1.1-0327` giải Truyền đăng lục,
- Vi `vi1.1-0328` lại sai Pháp Loa giữ chức trụ trì,

**1.1 1-1** p=0.670 (emb 0.72, mt 0.76, chrf 0.04, hv 0.35, len_abs 1.35)
- 漢 `zh1.1-0417` 惟侍者十人。
  - MT: Chỉ còn mười người hầu.
- Vi `vi1.1-0333` chỉ giữ lại 10 thị giả thân cận để giúp đỡ.

**1.1 2-2** p=0.622 (emb 0.54, mt 0.63, chrf 0.21, hv 0.44, len_abs 0.47)
- 漢 `zh1.1-0553` 寶剎奉遺囑。
  - MT: Bảo Sát tuân theo di chúc.
- 漢 `zh1.1-0554` 以所居庵閣維之。
  - MT: Dùng ngôi am lầu mà mình đang ở để bảo vệ nó.
- Vi `vi1.1-0449` Bảo Sát phụng di chúc hỏa thiêu Điều Ngự ngay nơi am ấy.
- Vi `vi1.1-0450` Khi thiêu,

**1.1 0-1** p=0.495
- Vi `vi1.1-0471` gào khóc vang động đất trời.

**1.1 1-1** p=0.867 (emb 0.56, mt 0.68, chrf 0.21, hv 0.48, len_abs 0.48)
- 漢 `zh1.1-0571` 迎玉骨入于德陵。
  - MT: Đón xương ngọc vào lăng Đức.
- Vi `vi1.1-0477` liền rước ngọc cốt tôn trí vào Đức Lăng,

**1.2 0-1** p=0.673
- Vi `vi1.2-0003` sao chép lại,

**1.2 2-1** p=0.890 (emb 0.68, mt 0.64, chrf 0.12, hv 0.38, len_abs 0.75)
- 漢 `zh1.2-0075` 數四請益。
  - MT: Đếm bốn lần xin lời khuyên.
- 漢 `zh1.2-0076` 調御秖敎自參。
  - MT: Chỉ cần tự mình suy ngẫm lời dạy ấy.
- Vi `vi1.2-0078` Sư thưa hỏi đến bốn lần mà Điều Ngự vẫn bảo phải tự tham cứu lấy.

**1.2 0-1** p=0.325
- Vi `vi1.2-0112` Ngày rằm,

**1.2 1-0** p=0.850
- 漢 `zh1.2-0162` 不拘常律。
  - MT: Không tuân theo quy tắc thông thường.

**1.2 3-3** p=0.578 (emb 0.62, mt 0.72, chrf 0.43, hv 0.59, len_abs 0.45)
- 漢 `zh1.2-0187` 九月奉詔隨御舟。
  - MT: Tháng Chín, theo chiếu chỉ mà đi theo thuyền hoàng đế.
- 漢 `zh1.2-0188` 引調御舍利。
  - MT: Dẫn lấy xá lợi của hoàng đế.
- 漢 `zh1.2-0189` 自大內下隆興府。
  - MT: Từ nội cung xuống phủ Long Hưng.
- Vi `vi1.2-0175` Tháng 9,
- Vi `vi1.2-0176` Sư phụng chiếu theo thuyền vua Nước Xá lợi Điều Ngự từ đại nội xuống phủ Long Hưng,
- Vi `vi1.2-0177` tôn trí vào lăng.

**1.2 1-0** p=0.880
- 漢 `zh1.2-0274` 大慶元年。
  - MT: Năm đầu tiên của triều Đại Khánh.

**1.2 3-1** p=0.516 (emb 0.53, mt 0.69, chrf 0.32, hv 0.45, len_abs 0.62)
- 漢 `zh1.2-0291` 英宗取故宮人范氏田三十畝。
  - MT: Vua Anh Tông chiếm lấy 30 mẫu ruộng của gia đình họ Phạm từ cung điện cũ.
- 漢 `zh1.2-0292` 施師爲常住。
  - MT: Vị sư trụ trì tại đó.
- 漢 `zh1.2-0293` 大慶三年。
  - MT: Năm Đại Khánh thứ ba.
- Vi `vi1.2-0276` Anh Tông đem 30 mẫu ruộng của người cung nữ quá cố là Phạm Thị cúng cho Sư để làm của thường trụ.

**1.2 1-1** p=0.854 (emb 0.55, mt 0.69, chrf 0.41, hv 0.67, len_abs 1.79)
- 漢 `zh1.2-0308` 玄光辭之。
  - MT: Huyền Quang từ biệt người ấy.
- Vi `vi1.2-0292` Huyền Quang từ khước việc phú chúc ấy.

**1.2 1-1** p=0.851 (emb 0.61, mt 0.55, chrf 0.19, hv 0.50, len_abs 1.32)
- 漢 `zh1.2-0352` 師命沙門鶖子禱得驗。
  - MT: Thầy bảo tỳ khưu Tần Tử cầu nguyện, và lời cầu ấy đã được ứng nghiệm.
- Vi `vi1.2-0330` Sư khiến Sa môn Thu Tử cầu,

**1.2 0-1** p=0.664
- Vi `vi1.2-0345` niên hiệu Đại Khánh thứ tám (1321),

**1.2 1-1** p=0.556 (emb 0.51, mt 0.53, chrf 0.10, hv 1.00, len_abs 1.44)
- 漢 `zh1.2-0420` 汝諧。
  - MT: Ngươi hài hước thật.
- Vi `vi1.2-0378` Hữu bật Đoàn Nhữ Hài,

**1.2 3-6** p=0.428 (emb 0.63, mt 0.64, chrf 0.38, hv 0.63, len_abs 1.36)
- 漢 `zh1.2-0538` 於瓊林院鑄彌勒大像。
  - MT: Đúc tượng Maitreya lớn tại viện Quỳnh Lâm.
- 漢 `zh1.2-0539` 及聖僧。
  - MT: Và các vị tu sĩ thánh thiện.
- 漢 `zh1.2-0540` 十月創安馬示溪鶴來等庵。
  - MT: Tháng Mười, lập am tại suối Mã Thị Khê, Hạc Lai và các nơi khác.
- Vi `vi1.2-0454` niên hiệu Khai Thái thứ tư (1327),
- Vi `vi1.2-0455` Sư đúc đại tượng Di lạc và Thánh Tăng tại viện Quỳnh Lâm.
- Vi `vi1.2-0456` Tháng
- Vi `vi1.2-0457` 10, Sư sáng lập các am An Mã,
- Vi `vi1.2-0458` Thị Khê và Hạc Lai.
- Vi `vi1.2-0459` Tháng 3 năm Mậu Thìn,

**1.2 1-1** p=0.608 (emb 0.74, mt 0.72, chrf 0.38, hv 0.00, len_abs 0.39)
- 漢 `zh1.2-0612` 管甚麼風樹聲。
  - MT: Lo gì đến tiếng gió và tiếng cây.
- Vi `vi1.2-0527` Tiếng gió thổi qua cây mà,

**1.2 1-2** p=0.829 (emb 0.69, mt 0.86, chrf 0.20, hv 0.00, len_abs 0.36)
- 漢 `zh1.2-0673` 珍重諸人休借問。
  - MT: Hãy trân trọng mọi người, đừng hỏi thêm nữa.
- Vi `vi1.2-0596` Giã biệt!
- Vi `vi1.2-0597` Xin đừng theo hỏi nữa,

**1.3 2-1** p=0.625 (emb 0.63, mt 0.62, chrf 0.07, hv 0.35, len_abs 1.80)
- 漢 `zh1.3-0021` 爲學生時。
  - MT: Khi còn là học sinh.
- 漢 `zh1.3-0022` 占城入寇。
  - MT: Chămpa xâm lược.
- Vi `vi1.3-0019` Tuệ Tổ còn đang đi học thì gặp lúc giặc Chiêm Thành sang cướp phá,

**1.3 2-1** p=0.500 (emb 0.56, mt 0.52, chrf 0.13, hv 0.00, len_abs 0.41)
- 漢 `zh1.3-0234` 乞試之。
  - MT: Xin cho tôi được thử xem.
- 漢 `zh1.3-0235` 如何得當認其人。
  - MT: Làm thế nào để nhận biết đúng con người họ.
- Vi `vi1.3-0172` (Vẽ hổ, vẽ da, xương khó vẽ, Biết người, biết mặt, khó hay lòng).

**1.3 2-1** p=0.854 (emb 0.67, mt 0.69, chrf 0.11, hv 0.25, len_abs 0.07)
- 漢 `zh1.3-0273` 帝曰。
  - MT: Hoàng đế nói:
- 漢 `zh1.3-0274` 此爲神童女。
  - MT: Đây là cô bé thiên tài.
- Vi `vi1.3-0201` vua thường khen là “cô gái Thần đồng”.

**1.3 3-1** p=0.784 (emb 0.76, mt 0.81, chrf 0.34, hv 0.39, len_abs 0.99)
- 漢 `zh1.3-0374` 諸僧尼。
  - MT: Các vị sư và ni.
- 漢 `zh1.3-0375` 亦以錢財布施。
  - MT: Cũng dùng tiền của để bố thí.
- 漢 `zh1.3-0376` 卻說。
  - MT: Kể lại thì…
- Vi `vi1.3-0268` Các tăng ni cũng đem tiền riêng bố thí.

<!-- notes: everything below this line is kept when the report is regenerated -->
