# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 1267 | 10921 |
| 2 | 1034 | 8834 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` +1.89, `len_abs` -4.28, `emb` +0.62, `emb_m` +0.47, `mt` +0.61, `mt_m` +0.31, `chrf` -0.72, `chrf_m` +0.90, `hv` -0.57, `hv_m` +0.84, `hv_mass` +0.91, `ent_hit` +0.03, `ent_miss` -0.34, `num_hit` +0.06, `num_miss` -0.21, `cut_mid` -2.15, `a_gt1` +0.00, `b_lin` -2.22, `b_sq` +1.35, bias -4.41

Prior Hán-first cố định (cộng vào logit, đơn vị thô): `a_gt1` -3.00, `cut_mid` +1.50, `quote_agree` +2.00 — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).

## Kiểu bead (đường MAP)

Hàng = câu Hán (a) × vế Việt (b).

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-2 | 706 | 30.7% | 0.953 |
| 1-1 | 618 | 26.9% | 0.964 |
| 1-3 | 420 | 18.3% | 0.933 |
| 1-4 | 228 | 9.9% | 0.907 |
| 1-5 | 134 | 5.8% | 0.897 |
| 1-6 | 50 | 2.2% | 0.901 |
| 1-0 | 37 | 1.6% | 0.819 |
| 1-7 | 28 | 1.2% | 0.850 |
| 0-1 | 28 | 1.2% | 0.729 |
| 1-8 | 21 | 0.9% | 0.857 |
| 1-9 | 16 | 0.7% | 0.791 |
| 1-12 | 8 | 0.3% | 0.764 |
| 1-10 | 3 | 0.1% | 0.836 |
| 1-11 | 2 | 0.1% | 0.450 |

## Tách thêm ở ；

Hàng có câu Hán chứa ； bên trong: 20; thử tách (1 câu Hán, ≥ 2 vế Việt): 20; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): **14**.

## Đảo thứ tự (swap) và Việt thừa (đề xuất 5)

Liên kết phi đơn điệu tách khỏi DP: **4** (hàng 1-0 của câu Hán + hàng 0-1 của vế Việt, `tag: swap`). Vùng 校勘記 "bản Việt dài hơn": 1; hàng 0-1 gắn `vi_extra`: 5.

- 1.1 zh1.1-0024 ↔ vi1.1-0058 (pot 3.312): 至後世子孫有大功於國，加封阮景律爲開國推忠揚義輔國功臣，管領鐵突忠聖翊將演福侯。 ↔ Năm mất không thấy ghi (chỉ biết về sau, khi con cháu có công lớn với bản triều,
- 1.1 zh1.1-0025 ↔ vi1.1-0059, vi1.1-0060 (pot 4.373): 弘定年間，復加贈亞郡公。 ↔ Đến khoảng niên hiệu Hoàng Định (1601 1619), lại được phong làm Á quận công).
- 1.1 zh1.1-0028 ↔ vi1.1-0061 (pot 1.07): 所生一男，諱灝。 ↔ Ông sinh được một người con trai lớn tên là Cảnh.
- 1.2 zh1.2-0097 ↔ vi1.2-0252 (pot 2.151): 一向耕種常事不提。 ↔ Ở đây ký giả xin miễn nhắc tới.
- 校勘記 p13 idx2: tiết 1.1, Hán lưới 4..36

## Cắt giữa câu Việt

539/2262 hàng có Việt (23.8%) bắt đầu hoặc kết thúc giữa một câu Việt (ở dấu phẩy / chấm phẩy / hai chấm).

### 20 ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng

**1.2 1-1** p=0.997
- 漢 `zh1.2-0003` 初娶憲朗女，生暖。
  - MT: Lần đầu kết hôn với con gái của Hiến Lãng, sinh ra Ngọan.
- Vi: **Hồi đầu ông lấy người con gái ở Hiến Lãng sinh ra Noãn,** | sau đến Đô Lương, | lấy thêm người con gái nhà họ Thái tên là Tế mới mười ba tuổi (sinh năm Mậu Thìn, 1508), | nhân đó làm luôn nhà tại Đô Lương để ở.

**1.3 1-2** p=0.995
- 漢 `zh1.3-0086` 朕以先帝嫡嗣，新御洪圖。
  - MT: Ta là người kế vị chính thống của đức hoàng đế trước, nay lên nắm quyền cai trị đất nước.
- Vi: **“Trẫm nối dòng chính thống của tiên đế,** | **mới lên cầm quyền,** | nghĩ tới dân một phương đang gặp cảnh binh loạn, | lòng rất lo lắng, | đã đặc biệt sai người là Tây quận công đưa quân đến đó đánh dẹp cốt làm cho trong cõi được yên.

**1.3 1-1** p=0.967
- 漢 `zh1.3-0091` 息。
  - MT: Dừng lại.
- Vi: Ngờ đầu tên gian thần Tứ Dương hầu Phạm Tử Nghi mưu lập Chính trung Hoàng vương để gây nội loạn, | hiện đang chiếm cứ vùng đất nằm giữa Ngự Thiên và Hoa Dương, | làm cho lòng người chao đảo, | **không thể sống yên.**

**2.1 1-3** p=0.997
- 漢 `zh2.1-0004` 晉封太尉長國公鄭松爲都將，節制各處水步諸營，兼總內外平章軍國重事。
  - MT: Phong Tể tướng, Công quốc Trường Quốc là Zheng Song làm Đô tướng, chỉ huy các đội quân trên bộ và dưới nước ở khắp mọi nơi, đồng thời phụ trách toàn bộ những công việc quan trọng liên quan đến quân sự và chính sự trong nước.
- Vi: Nha môn bộ Lại, | căn cứ vào tờ cáo, | ban hành chế sắc, | **tấn phong cho Thái úy Trưởng quốc công Trịnh Tùng làm Đô tướng,** | **điều hành doanh trại thủy bộ các nơi,** | **kiêm chức Tổng nội ngoại bình chương quân quốc trọng sự.**

**2.1 1-5** p=0.506
- 漢 `zh2.1-0026` 世卿等至乂安，分屯各所。
  - MT: Thái Phó An Quận Công Lại Thế Khanh cùng các người khác đến Yên An, rồi phân quân đóng ở các nơi khác nhau.
- Vi: **Bọn Thế Khanh đến Nghệ An chia quân đóng các nơi.** | **Tấn quận công thân đốc các thuộc tướng gộm Thế quận công Ngô Cảnh Hựu,** | **Thanh quận công Đặng Kính,** | **Trình quận công,** | **Bảng quận công,** | Thắng quận công, | (người viết không biết họ tên ba người vừa nêu), | Trung quận công Nguyễn Hân, | Cường quận công Nguyễn Văn, | Lập quận công Nguyễn Chiêu (cả ba người đều là em ruột của Tấn quận công), | Phú quận công (con nuôi của Tấn quận công), | Phấn Vũ hầu, | Phấn quận công, | Hào Lương hầu, | Nham Lĩnh hầu (có tài liệu nói đây là Cảnh Kiên, người con trai thứ của Tấn quận công) v.v... | Tất cả ba mươi viên chiến tướng cùng với một vạn quân tinh nhuệ tới đóng doanh trại ở đạo Thanh Thủy, | xây dựng nhà cửa.

**2.1 1-2** p=0.919
- 漢 `zh2.1-0056` 望見莫兵猥目，乃督水步鏖戰一場。
  - MT: Thấy bọn binh của Mạc nhìn một cách dâm đãng, liền chỉ huy quân đội chiến đấu ác liệt trên mặt nước.
- Vi: **Trông thấy quân Mạc đông nghịt,** | **Lai quận công bèn đốc thúc quân thủy bộ đánh thục mạng,** | tả xung hữu đột.

**2.4 1-1** p=1.000
- 漢 `zh2.4-0038` 僚營，聽從號令差撥。
  - MT: Doanh trại của thuộc hạ, tuân theo mệnh lệnh để được phân công nhiệm vụ.
- Vi: Sau lại hoạt động trong doanh lữ của Dương quận công Nguyễn Hữu Liêu, | **tuân thủ mọi hiệu lệnh và điều động của Liêu.**

**3.1 1-1** p=0.574
- 漢 `zh3.1-0062` 土壘悉爲夷坦。
  - MT: Các đống đất đều được san phẳng hết.
- Vi: Ngày Bính Tý - Thượng Nguyên tháng đó, | **hạ lệnh cho quân lính san bằng lũy đất quanh kinh thành.**

**3.1 1-1** p=0.995
- 漢 `zh3.1-0075` 東北人民同獲息肩矣。
  - MT: Người dân vùng Đông Bắc cũng được yên thân rồi.
- Vi: Lại nói đến triều Mạc sau khi quan quân nhà Lê quay về phía Tây, | vua tôi được yên nghỉ, | **nhân dân Đông Bắc cũng tạm thảnh thơi.**

**3.2 1-2** p=1.000
- 漢 `zh3.2-0027` 至芙蓉柳涇，百姓開門迎降。
  - MT: Đến Phù Dung Liễu Kinh, người dân mở cửa chào đón quân đội đầu hàng.
- Vi: Ngày 25, | Tiết chế tiến quân lấy Hải Dương, | **đến Liễu Kinh thuộc huyện Phù Dung,** | **nhân dân mở cửa nghênh đón.**

**3.2 1-1** p=1.000
- 漢 `zh3.2-0104` 車馬溢於門外。
  - MT: Xe ngựa chen chúc bên ngoài cửa.
- Vi: Trên từ công hầu, | dưới đến dân chúng đều đến nhà ông xin thuốc, | **ngựa xe đầy cổng.**

**3.3 1-3** p=1.000
- 漢 `zh3.3-0023` 其尚父勳王爲社稷重臣，不與百官同列，應服一百日。
  - MT: Thân phụ của ngài là Vương Huân, một quan lại trọng yếu của đất nước; ngài không được xếp cùng hàng với các quan khác, nên phải mặc tang trong 100 ngày.
- Vi: Ngày hôm sau, | Bộ Lễ yết bảng về phẩm phục của thần dân như sau: | **Thượng phụ huân vương là trọng thần của xã tắc,** | **không cùng ngang hàng với các quan,** | **nên để tang trăm ngày.**

**3.4 1-3** p=0.394
- 漢 `zh3.4-0041` 背叛如衆之所告者，乞歃此血盞，願天地岳瀆諸神打死。
  - MT: Nếu phản bội như lời mọi người tố cáo, xin tôi phải uống chén máu này; mong trời đất và các vị thần trừng phạt kẻ phản bội ấy cho chết.
- Vi: Nếu do ngu muội chấp nê mà quên lòng hy sinh vì nước của người cha xưa, | âm mưu kết bè đảng với Đoan quốc công để làm phản như lời nhiều người tố giác, | **xin bôi chén huyết này,** | **nếu có điều gì không phải,** | **xin trời đất và các thần sông núi cứ đánh chết”.**

**3.4 1-2** p=0.998
- 漢 `zh3.4-0174` 逆命若斯，劍不可緩。」
  - MT: Chống lại mệnh lệnh như thế, không thể trì hoãn việc dùng kiếm được.
- Vi: Nhà ngươi bòn rút của dân, | không cung cấp cho nhu cầu đất nước, | **trái mệnh như thế,** | **kiếm không thể trì hoãn”.**

**4.1 1-1** p=1.000
- 漢 `zh4.1-0094` 文武僚屬入府堂中行延壽禮。
  - MT: Các quan văn võ cùng thuộc hạ vào trong đại điện để tiến hành lễ chúc thọ.
- Vi: Vừa gặp ngày sinh nhật của Vương đúng vào dịp Đông Chí, | **các quan văn võ liêu thuộc đều vào phủ đường làm lễ chúc thọ.**

**4.2 1-5** p=0.495
- 漢 `zh4.2-0042` 都尉廣富侯阮尊公，以將閥之華，匹王姬之貴，心慈天賦，認得佛偈名鄉，發叢林勝迹，善心油
  - MT: Đô úy Quảng Phú hầu Nguyễn Tôn Công, với dòng dõi tướng lĩnh cao quý như công chúa, lòng từ bi tự nhiên, biết đến những bài kệ Phật, khám phá những di tích hùng vĩ trong rừng sâu, tràn đầy tâm từ thiện.
- Vi: Ông Dương Vũ uy dùng công thần Đặc tiến phụ quốc thượng tướng quân Cẩm y vệ Đô chỉ huy sứ Thị vệ sự Phò mã Đô úy Quảng Phú hầu Nguyễn tôn công là người lừng danh trong hàng tướng võ, | **sánh duyên cùng công chúa cao quý,** | **lòng từ bi vốn sẵn tính trời.** | **Nhận ra chốn Phật kệ danh hương,** | **phát hiện nơi tùng lâm thắng tích,** | **lòng thiện chan chứa nảy sinh.**

**4.3 1-1** p=0.999
- 漢 `zh4.3-0132` 謀同德功臣，都將節制各處水步諸營，兼總內外平章軍國重事，太尉清國公鄭梉，肖前德業，冠古英
  - MT: Những bậc công thần có công lớn trong việc xây dựng đức hạnh, sẽ phụ trách kiểm soát các đội quân ở khắp mọi nơi, đồng thời đảm nhận việc quản lý mọi vấn đề quan trọng liên quan đến quân sự và chính trị cả trong nước lẫn ngoài nước. Thái úy, Công tước Qing Quốc là Zheng Jin – người có công lao vượt trội, xứng đáng được coi là anh hùng vĩ đại nhất từ xưa đến nay.
- Vi: **Nay Hiệp mưu đồng đức công thần Độ tướng Tiết chế các xứ thủy bộ chư doanh kiêm Tổng nội ngoại Bình chương quân quốc trọng sự Thái úy Thanh quốc công Trịnh Tráng là bậc đức nghiệp như người trước,** | anh hùng vượt cổ nhân.

**4.4 1-3** p=0.817
- 漢 `zh4.4-0006` 清都王類癸亥年八月，有隨征、進發攻破僞春光，在株橋有功，朝廷簽議膺升都督同知職，榮封翊運
  - MT: Vào tháng Tám năm Quý Hợi, dưới triều vua Thanh Đô, có người đã theo quân tiến đánh và chiếm được thành Phù Xuân Quang; nhờ công lao ở Trụ Kiều, triều đình quyết định thăng chức cho người này lên làm Đô đốc đồng tri, đồng thời ban tặng danh hiệu Dực Vận.
- Vi: “Sắc cho Dương Vũ uy dũng công thần Đặc tiến Phụ quốc Thượng tướng quân Đô đốc phủ Tả Đô đốc thiêm sự Thắng quận công trụ quốc thượng trật Nguyễn Cảnh Hà đã đi theo Nguyên soái thống quốc chính Thanh Đô vương đánh giặc vào tháng 8 năm Quý Hợi, | **công phá ngụy Xuân Quang tại Châu Cầu có công,** | **triều đình bàn bạc,** | **đáng được thăng chức Đô đốc đồng tri,** | vinh phong mỹ tự Dực vận tán trị công thần, | nay cho làm Dương vũ uy dũng Dực vận tán trị công thần Đặc tiến Phụ quốc Thượng tướng quân Nam quân Đô đốc phủ Đô đốc đồng tri Thắng quận công trụ quốc thượng trật.

**4.4 1-1** p=0.932
- 漢 `zh4.4-0063` 從事迪於坤
  - MT: Cống hiến hết mình cho đất nước.
- Vi: Chính công kê ở Sư lục, | trầm đã ở vào thời chính thủy rồi; | **tòng sự tiến ở Khôn tam.** | khanh đang giúp nghiệp trung hưng đấy.

**4.4 1-1** p=0.516
- 漢 `zh4.4-0077` 所生得十一男八女。
  - MT: Ông có mười một người con trai và tám người con gái.
- Vi: **Thắng quận công sinh được mười một người con trai,** | tám người con gái.

## Posterior của bead trên đường MAP

2299 bead; ≥ 0.9: **81.6%**, ≥ 0.95: **74.4%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 0 |  |
| [0.10, 0.20) | 1 |  |
| [0.20, 0.30) | 4 |  |
| [0.30, 0.40) | 9 |  |
| [0.40, 0.50) | 48 | █ |
| [0.50, 0.60) | 50 | █ |
| [0.60, 0.70) | 74 | ██ |
| [0.70, 0.80) | 104 | ███ |
| [0.80, 0.90) | 132 | ███ |
| [0.90, 0.95) | 166 | ████ |
| [0.95, 0.99) | 383 | ██████████ |
| [0.99, 1.00] | 1328 | ███████████████████████████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 1871/2271 (82.4%), Việt 4545/5856 (77.6%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 1.1 | 156 | 67.3% | 18 |
| 1.2 | 117 | 75.2% | 2 |
| 1.3 | 145 | 85.5% | 2 |
| 1.4 | 158 | 82.9% | 5 |
| 2.1 | 161 | 82.6% | 0 |
| 2.2 | 144 | 95.1% | 0 |
| 2.3 | 148 | 88.5% | 2 |
| 2.4 | 126 | 79.4% | 2 |
| 3.1 | 138 | 86.2% | 0 |
| 3.2 | 152 | 85.5% | 5 |
| 3.3 | 158 | 78.5% | 3 |
| 3.4 | 184 | 85.3% | 2 |
| 4.1 | 109 | 79.8% | 1 |
| 4.2 | 122 | 66.4% | 10 |
| 4.3 | 149 | 87.2% | 3 |
| 4.4 | 132 | 75.8% | 10 |

## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)

| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |
|---|---|---|---|
| len + chrf + hv + shape | 74.8% | 0.931 | 0.977 |
| len + hv + shape | 66.4% | 0.897 | 0.961 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 422)

**1.1 1-4** p=0.866 (emb 0.66, mt 0.82, chrf 0.27, hv 0.07, len_abs 0.48)
- 漢 `zh1.1-0043` 奈昨者爲我施頒方，又作辭錢意；爲我耆艾，不忍索取？
  - MT: Thật đáng tiếc, hôm kia người ấy vừa viết toa thuốc cho tôi, lại còn từ chối nhận tiền công nữa. Vì tôi đã già yếu, ngài không nỡ đòi tiền sao?
- Vi `vi1.1-0131` Vậy mà hôm trước bốc thuốc,
- Vi `vi1.1-0132` thầy lại cứ từ chối lấy nhiều tiền.
- Vi `vi1.1-0133` Có phải vì cho lão là người già nua bệnh tật,
- Vi `vi1.1-0134` không nỡ nặng tay,

**1.1 1-2** p=0.729 (emb 0.79, mt 0.85, chrf 0.86, hv 0.11, len_abs 1.19)
- 漢 `zh1.1-0144` 所生得七男二女。
  - MT: Bà sinh được bảy người con trai và hai người con gái.
- Vi `vi1.1-0407` Ông bà sinh được bảy người con trai,
- Vi `vi1.1-0408` hai người con gái.

**1.1 1-4** p=0.765 (emb 0.62, mt 0.66, chrf 0.41, hv 0.00, len_abs 0.08)
- 漢 `zh1.1-0146` 正是：七男二女斯爲盛，振起家聲竟是誰？
  - MT: Đúng vậy: Bảy trai hai gái, đó mới chính là sự thịnh vượng; vậy ai mới là người làm rạng danh gia tộc?
- Vi `vi1.1-0418` Cả thầy chín người.
- Vi `vi1.1-0419` Thật là:
- Vi `vi1.1-0420` Bảy trai hai gái cơ phát đạt,
- Vi `vi1.1-0421` Làm rạng danh nhà đố biết ai?

**1.2 1-3** p=0.723 (emb 0.57, mt 0.80, chrf 0.53, hv 0.40, len_abs 0.47)
- 漢 `zh1.2-0100` 丙申歲，阮暉父子俱詣岑州行在，來謁於太師，由是升聞於朝。
  - MT: Năm Bính Thân, cha con họ Nguyễn Huy cùng đến kinh đô ở Tần Châu để bái kiến Thái sư, từ đó được triều đình biết đến.
- Vi `vi1.2-0245` Năm Bính Thân (1536),
- Vi `vi1.2-0246` cha con Nguyễn Huy đến Sầm Châu là nơi vua ở để yết kiến Thái sư,
- Vi `vi1.2-0247` nhờ Thái sư tâu lên triều đình,

**1.2 1-8** p=0.704 (emb 0.64, mt 0.83, chrf 0.30, hv 0.44, len_abs 0.33)
- 漢 `zh1.2-0107` 維次男阮驩之生也，體貌奇秀，剛明智勇，專心韜略，博覽兵書，通天地要機，崇道法驗籙，奇才秘術，鍾藏於手段，擬欲寅緣遭聖主，以展匡時之志焉。
  - MT: Khi con trai thứ hai của Vĩ là Nguyễn Hoan chào đời, cậu ta có vẻ ngoài xuất chúng, thông minh dũng cảm, tập trung vào việc lập kế hoạch chiến lược, am hiểu các sách về quân sự, nắm rõ những bí quyết quan trọng của thế giới. Cậu ta tôn sùng đạo pháp và các phép thuật bí ẩn, tích lũy những tài năng và kỹ năng đặc biệt trong mình. Cậu ta mong muốn gặp được vị vua minh quân để thực hiện khát vọng cứu vãn thời cuộc.
- Vi `vi1.2-0272` Riêng người con trai thứ hai là Nguyễn Hoan lúc mới sinh có dáng mạo khôi ngô,
- Vi `vi1.2-0273` lớn lên cương minh trí dũng,
- Vi `vi1.2-0274` chuyên tâm thao lược,
- Vi `vi1.2-0275` xem rộng binh thư,
- Vi `vi1.2-0276` tinh thông thiên văn địa lý,
- Vi `vi1.2-0277` sùng chuộng bùa phép,
- Vi `vi1.2-0278` kỳ tài bí thuật vốn sẵn thiên bẩm,
- Vi `vi1.2-0279` mong gặp thánh chúa để thỏa chí giúp đời.

**1.4 1-5** p=0.619 (emb 0.78, mt 0.89, chrf 0.43, hv 0.42, len_abs 1.43)
- 漢 `zh1.4-0040` 十四日，大軍過月老江，渡入昇龍城，大開宴筵慰勞將士，一時歡飲。
  - MT: Ngày mười bốn, quân đội vượt sông Nguyệt Lão, tiến vào thành Thăng Long. Người ta tổ chức những bữa tiệc lớn để an ủi các tướng sĩ, mọi người cùng nhau vui vẻ uống rượu.
- Vi `vi1.4-0103` Ngày 14,
- Vi `vi1.4-0104` đại quân qua sông Nguyệt Lão,
- Vi `vi1.4-0105` về đến Thăng Long,
- Vi `vi1.4-0106` mở tiệc lớn úy lao tướng sĩ,
- Vi `vi1.4-0107` ăn uống linh đình.

**2.1 1-4** p=0.872 (emb 0.63, mt 0.84, chrf 0.56, hv 0.63, len_abs 0.53)
- 漢 `zh2.1-0006` 其次以太傅仁國公武公紀爲右相，榮郡公黄廷愛各受秩有差。
  - MT: Thứ đến, Thái phó Nhân Quốc Công Vũ Công Kỷ được bổ làm Tả tướng, còn Vinh Quận Công Hoàng Đình Ái thì mỗi người nhận chức vụ với cấp bậc khác nhau.
- Vi `vi2.1-0021` Tiếp đến,
- Vi `vi2.1-0022` lấy Thái phó Nhân quốc công Vũ Công Kỷ làm Hữu tướng;
- Vi `vi2.1-0023` bọn Vinh quận công Hoàng Đình Ái...
- Vi `vi2.1-0024` cũng đều được tăng phẩm trật theo thứ bậc khác nhau.

**2.1 1-4** p=0.870 (emb 0.60, mt 0.86, chrf 0.52, hv 0.37, len_abs 0.30)
- 漢 `zh2.1-0014` 却説莫氏以侵安場不克，欲撓乂安，以分官軍之勢，乃於崇康九年，遣南道將石郡公阮倦領兵艦越入驩州，侵略乂安。
  - MT: Người ta nói rằng họ Mạc vì không thể chiếm được An Trường nên muốn xâm chiếm Y An, nhằm phân tán sức mạnh của quân chính quyền. Vì vậy, vào năm Thống Khang thứ 9, họ đã cử tướng Nam đạo là Thạch Quận công Nguyễn Quyện dẫn quân thủy binh tiến vào Huy Châu để xâm lược Y An.
- Vi `vi2.1-0041` Lại nói họ Mạc đánh chiếm Yên Trường không được,
- Vi `vi2.1-0042` muốn quấy rối Nghệ An để chia nhỏ thế lực của ta.
- Vi `vi2.1-0043` Năm Sùng Khang thứ chín (1574),
- Vi `vi2.1-0044` nhà Mạc sai tướng Nam đạo là Thạch quận công Nguyễn Quyện dẫn binh thuyền vượt biển vào Hoan Châu chiếm Nghệ An.

**2.1 1-7** p=0.741 (emb 0.68, mt 0.81, chrf 0.38, hv 0.38, len_abs 0.06)
- 漢 `zh2.1-0086` 俄有小將三人，從後者數十餘人，慌忙詣於屯所，稱謂颢郡、通郡、渭郡，俱爲萊公屬將，因具以敗衂事告。
  - MT: Bỗng có ba vị tướng trẻ cùng hơn mấy chục người khác vội vàng đến doanh trại, tự xưng là Hạo Quận, Thông Quận, Vị Quận; tất cả đều là tướng dưới quyền Lai Công. Họ liền kể lại toàn bộ diễn biến của trận thua cho nghe.
- Vi `vi2.1-0249` bèn cho quân tạm dừng lại để thám thính.
- Vi `vi2.1-0250` Được một lát,
- Vi `vi2.1-0251` có ba viên tiểu tướng cùng vài chục người theo sau hốt hoảng tới tự xưng là Dinh quận,
- Vi `vi2.1-0252` Thông quận,
- Vi `vi2.1-0253` Vị quận,
- Vi `vi2.1-0254` đều là thuộc tướng của Lai quận công,
- Vi `vi2.1-0255` đến báo tin bại trận.

**2.1 1-3** p=0.799 (emb 0.68, mt 0.83, chrf 0.27, hv 0.15, len_abs 0.82)
- 漢 `zh2.1-0160` 正是：兩岸長驅嚴雁陣，三軍敵愾振熊威。
  - MT: Đúng vậy: Hai bên bờ sông, quân đội tiến công dũng mạnh như đàn ngỗng trắng; ba đội quân đều tỏ ra hung hãn, oai phong lẫm liệt như gấu.
- Vi `vi2.1-0443` Thực là:
- Vi `vi2.1-0444` Dọc sông quân tiến như đàn nhạn,
- Vi `vi2.1-0445` Khí thế ba quân dậy oai hùng.

**2.2 1-2** p=0.686 (emb 0.83, mt 0.75, chrf 0.16, hv 0.52, len_abs 1.11)
- 漢 `zh2.2-0022` 我以勢乘之，果必收大勝。」
  - MT: Ta sẽ tận dụng thế tiến công, chắc chắn sẽ giành được chiến thắng lớn.
- Vi `vi2.2-0070` ta thừa thế đánh,
- Vi `vi2.2-0071` tất thu đại thắng”.

**2.4 1-9** p=0.513 (emb 0.67, mt 0.78, chrf 0.37, hv 0.32, len_abs 0.88)
- 漢 `zh2.4-0012` 時晉國公諸子，因先公葬事已完，兄弟共會於涼玉處，焚香誓曰：「先考墳墓，已安厥居，系族内不得自私擅移别處〕後有長子瑞忠侯景海，因病篤，盜其靈輪改葬別處，換易他骨，假留舊墳。
  - MT: Vào thời đó, các con trai của công tước nước Tấn, vì việc chôn cất tổ phụ đã hoàn tất, liền cùng nhau tụ họp tại nơi có viên ngọc mát mẻ, đốt hương và thề rằng: “Mộ của tổ phụ đã được an táng ở nơi này; trong dòng họ không ai được tự ý chuyển mộ sang nơi khác.” Sau này, con trai cả là Hầu Quý Trung Cảnh Hải, do bệnh nặng, đã lén lấy hài cốt của tổ phụ để chuyển đi chôn ở nơi khác, thay thế bằng xương của kẻ khác, giả vờ để lại ngôi mộ cũ.
- Vi `vi2.4-0043` Lúc bấy giờ,
- Vi `vi2.4-0044` nhân tang lễ thán phụ vừa xong,
- Vi `vi2.4-0045` những người con của Tấn quốc công họp nhau lại tại xứ Lương Ngọc,
- Vi `vi2.4-0046` đốt hương thể rằng:
- Vi `vi2.4-0047` “Cha của chúng ta đã mồ yên mà đẹp,
- Vi `vi2.4-0048` người trong họ không ai được tự động dời mộ đi nơi khác”.
- Vi `vi2.4-0049` Về sau người con trường là Thụy Trung hầu Cảnh Hải nhân lúc ốm nặng,
- Vi `vi2.4-0050` đã lấy trộm “linh luân” cải táng nơi khác,
- Vi `vi2.4-0051` đem hài cốt giả chôn vào nơi cũ.

**2.4 1-1** p=0.711 (emb 0.57, mt 0.77, chrf 0.46, hv 0.54, len_abs 0.86)
- 漢 `zh2.4-0084` 移時，殺賊將匡定公、新郡公。
  - MT: Một lúc sau, tướng diệt cướp là Quang Định Công và Tân Quận Công đã bị giết.
- Vi `vi2.4-0231` Cảnh Kiên đã giết được hai tướng giặc là Khuông Định công và Tân quận công.

**3.1 1-4** p=0.684 (emb 0.57, mt 0.72, chrf 0.36, hv 0.79, len_abs 1.90)
- 漢 `zh3.1-0016` 南道將常國公阮倦兼統東北軍馬，據莫舍以東爲救應。
  - MT: Tướng quân phương Nam, Quốc công Trường Quốc, Nguyễn Quyện, đồng thời chỉ huy quân đội phía Đông Bắc, chiếm giữ vùng phía đông Mạc Xá để hỗ trợ tiếp ứng.
- Vi `vi3.1-0046` Trong thành Đại La,
- Vi `vi3.1-0047` tướng Nam Đạo là Thường quốc công Nguyễn Quyện kiêm thống lĩnh binh mã vùng Đông Bắc,
- Vi `vi3.1-0048` giữ đoạn từ Mạc Xá trở về phía đông,
- Vi `vi3.1-0049` làm lực lượng ứng cứu.

**3.1 1-8** p=0.692 (emb 0.69, mt 0.77, chrf 0.40, hv 0.20, len_abs 0.98)
- 漢 `zh3.1-0084` 迨至仲秋戊子朔夕，有一流星大作，長五丈，形如絹匹，光芒如電，映照人屋，入地聲振如雷。
  - MT: Đến đêm mùng một tháng Giữa Thu năm Wuzi, có một ngôi sao băng lớn xuất hiện, dài năm trượng, hình dạng giống như tấm lụa, ánh sáng chói lọi như sấm sét, chiếu rọi khắp nhà cửa, tiếng vang khi chạm đất giống như tiếng sấm.
- Vi `vi3.1-0182` mồng một,
- Vi `vi3.1-0183` tiết Trọng Thu,
- Vi `vi3.1-0184` có ngôi sao sa dài năm trượng,
- Vi `vi3.1-0185` trông tựa tấm lụa,
- Vi `vi3.1-0186` sáng rực như ánh chớp,
- Vi `vi3.1-0187` rọi chiếu vào nhà.
- Vi `vi3.1-0188` Khi xuống tới đất,
- Vi `vi3.1-0189` có tiếng nổ vang như sấm.

**3.2 1-3** p=0.752 (emb 0.66, mt 0.68, chrf 0.28, hv 0.00, len_abs 0.75)
- 漢 `zh3.2-0146` 其燕見言語堪是奇人。
  - MT: Người ấy nói năng thật đáng kinh ngạc, quả là một bậc kỳ nhân.
- Vi `vi3.2-0342` Qua cách cư xử,
- Vi `vi3.2-0343` nói năng,
- Vi `vi3.2-0344` có thể thấy đây là một bậc hiền tài”.

**3.3 1-3** p=0.764 (emb 0.58, mt 0.73, chrf 0.23, hv 0.15, len_abs 0.69)
- 漢 `zh3.3-0015` 但見：雙艷奠瓊清曲興，兩班唱賀動城鳴。
  - MT: Chỉ thấy: Hai nàng xinh đẹp ca khúc du dương, hai nhóm ca sĩ hát mừng khiến cả thành phố vang tiếng reo.
- Vi `vi3.3-0034` Chỉ thấy:
- Vi `vi3.3-0035` Đôi tay lướt phím đàn tấu khúc nhạc trong trẻo.
- Vi `vi3.3-0036` Hai ban hát chúc tụng vang dội cả kinh thành.

**3.3 1-2** p=0.746 (emb 0.67, mt 0.72, chrf 0.39, hv 0.07, len_abs 1.30)
- 漢 `zh3.3-0039` 不覺倦臥酣睡，夢天上清朗，渾無礙意。
  - MT: Không biết mệt mà chìm vào giấc ngủ sâu, mơ thấy bầu trời trong xanh, hoàn toàn không có phiền muộn gì.
- Vi `vi3.3-0107` Thần mộng thấy bầu trời trong sáng,
- Vi `vi3.3-0108` không một gợn mây.

**3.3 1-2** p=0.747 (emb 0.71, mt 0.73, chrf 0.27, hv 0.00, len_abs 1.80)
- 漢 `zh3.3-0060` 先言不可記。」
  - MT: “Những lời nói trước đó không nên ghi chép lại.”
- Vi `vi3.3-0155` Lời nói đó cua người xưa,
- Vi `vi3.3-0156` không thể không ghi nhớ”.

**3.3 1-2** p=0.741 (emb 0.67, mt 0.76, chrf 0.32, hv 0.16, len_abs 1.30)
- 漢 `zh3.3-0118` 語畢，傾間薊郡飲。
  - MT: Nói xong, cùng nhau uống rượu tại quận Kế.
- Vi `vi3.3-0302` Hoàng nói xong được một lát,
- Vi `vi3.3-0303` Kế quận công rượu đã ngà ngà,

**3.4 1-3** p=0.882 (emb 0.74, mt 0.70, chrf 0.30, hv 0.41, len_abs 0.50)
- 漢 `zh3.4-0059` 正是：將典帥權扶震海，誰知天命屬兑山。
  - MT: Đúng vậy: Tướng quân Quyền Phù Chấn Hải, ai ngờ số mệnh lại thuộc về Đoái Sơn.
- Vi `vi3.4-0173` Thật là:
- Vi `vi3.4-0174` Tướng nắm soái quyền phò biển động,
- Vi `vi3.4-0175` Ai ngờ thiên mệnh thuộc non tây.

**4.1 1-5** p=0.817 (emb 0.59, mt 0.75, chrf 0.37, hv 0.26, len_abs 1.56)
- 漢 `zh4.1-0034` 統領官榮國公應命臨象，推軍擺作雁行一勢，兩頭寰寰，蟹牙競發。
  - MT: Vị tướng lĩnh Vinh Quốc Công theo mệnh lệnh xuống chiến trường, chỉ huy quân đội xếp thành đội hình giống đàn ngỗng, hai đầu vây quanh, các đội quân tiến lên như răng cua.
- Vi `vi4.1-0073` Quan Thống lĩnh Vinh quốc công sau khi nhận lệnh,
- Vi `vi4.1-0074` đã leo lên mình voi,
- Vi `vi4.1-0075` cho quân dàn thành trận “nhạn”,
- Vi `vi4.1-0076` hình chữ nhất hai đầu to lớn như hình càng cua,
- Vi `vi4.1-0077` quân sĩ tranh nhau mà tiến.

**4.1 1-1** p=0.591 (emb 0.57, mt 0.52, chrf 0.15, hv 0.90, len_abs 0.30)
- 漢 `zh4.1-0062` 錦衣衛都指揮使司、都指揮使同知署衛事。
  - MT: Văn phòng chỉ huy quân đội của Lực lượng Cảnh vệ Hoàng gia, người giữ chức chỉ huy quân đội và phụ trách các công việc liên quan đến quân đội.
- Vi `vi4.1-0146` Đặc tiến phụ quốc Thượng tướng Cẩm y vệ Đô chỉ huy sứ ty Đô chỉ huy đồng tri thự vệ sự hầu tước.

**4.2 1-9** p=0.437 (emb 0.41, mt 0.39, chrf 0.08, hv 0.08, len_abs 7.00)
- 漢 `zh4.2-0079` 冒雪衝霜，於矢石之間，多有勳勞。
  - MT: Vượt qua tuyết giá, xuyên qua làn đạn đá, đã có nhiều công lao xuất sắc.
- Vi `vi4.2-0188` bèn lập Hoàng tử Duy Kỳ lên ngôi tại điện Cần Chính.
- Vi `vi4.2-0189` lúc tuổi mới mười ba.
- Vi `vi4.2-0190` Đổi niên hiệu và đại xá.
- Vi `vi4.2-0191` Đó là Thần Tông Uyên Hoàng đế,
- Vi `vi4.2-0192` Vinh Tộ năm thứ nhất (1619).
- Vi `vi4.2-0193` Thư quân công hồi này tuổi đã cao,
- Vi `vi4.2-0194` nhiều lần vâng mệnh đi đánh dẹp ở các đạo,
- Vi `vi4.2-0195` cảm nhiễm sương gió,
- Vi `vi4.2-0196` sức lực suy giảm,

**4.3 1-5** p=0.545 (emb 0.69, mt 0.75, chrf 0.24, hv 0.35, len_abs 1.52)
- 漢 `zh4.3-0075` 岳郡公問曰：「老某不才，奉守藩野，無他舊隙。
  - MT: Quận công Nhạc hỏi rằng: “Kẻ hèn này tài năng không ra gì, chỉ lo canh giữ vùng biên cương mà thôi, chẳng có mối thù cũ nào cả.”
- Vi `vi4.3-0191` Sau khi ngồi yên,
- Vi `vi4.3-0192` Nhạc quận công lên tiếng hỏi:
- Vi `vi4.3-0193` “Già này bất tài,
- Vi `vi4.3-0194` vâng mệnh giữ nơi phiên trấn,
- Vi `vi4.3-0195` vốn không có hiềm khích với ai,

**4.3 1-2** p=0.392 (emb 0.59, mt 0.60, chrf 0.23, hv 1.00, len_abs 4.65)
- 漢 `zh4.3-0120` 郡公柱國上秩。
  - MT: Hàm Quận Công, Trụ Quốc, cấp bậc cao.
- Vi `vi4.3-0288` Triều đình đã bàn bạc,
- Vi `vi4.3-0289` gia thăng chức Đô đốc Thiêm sự Thắng quận công trụ quốc thượng trật.

**4.3 1-1** p=0.845 (emb 0.65, mt 0.63, chrf 0.10, hv 0.49, len_abs 0.22)
- 漢 `zh4.3-0145` 誼王迎入府堂，拜受禮畢。
  - MT: Vua Nghị được mời vào điện, sau khi thực hiện nghi lễ tế lễ xong.
- Vi `vi4.3-0332` Nghị vương rước kim sách vào phủ đường bái nhận.

**4.4 1-1** p=0.899 (emb 0.63, mt 0.80, chrf 0.34, hv 0.59, len_abs 0.54)
- 漢 `zh4.4-0041` 經三四代，又加給青沔、芙蓉，季税籌俸禄。
  - MT: Sau ba bốn thế hệ, lại thêm vào các huyện Thanh Miên và Phù Dung; thuế hàng năm dùng để trả lương cho họ.
- Vi `vi4.4-0099` được cấp thêm cho hai huyện nữa là Phù Dung và Thanh Miện để hàng quý thu thuế dùng làm bổng lộc).

**4.4 1-3** p=0.549 (emb 0.56, mt 0.55, chrf 0.19, hv 0.46, len_abs 1.28)
- 漢 `zh4.4-0062` 於戲，正功稽於師六，朕既施於正始之時。
  - MT: Hỡi thần dân, công lao chính đáng được ghi nhận từ thầy tổ; trẫm đã ban thưởng ngay từ thời kỳ khởi đầu.
- Vi `vi4.4-0141` Ôi!
- Vi `vi4.4-0142` Chính công kê ở Sư lục,
- Vi `vi4.4-0143` trầm đã ở vào thời chính thủy rồi;

**4.4 1-1** p=0.604 (emb 0.57, mt 0.71, chrf 0.42, hv 1.00, len_abs 1.27)
- 漢 `zh4.4-0086` 封富順侯。
  - MT: Phong làm Hầu Phú Thuận.
- Vi `vi4.4-0188` Cảnh Lâm được phong Phú Thuận hầu.

<!-- notes: everything below this line is kept when the report is regenerated -->
