# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 1274 | 10721 |
| 2 | 1032 | 8581 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` +2.72, `len_abs` -4.36, `emb` +0.67, `emb_m` +0.39, `mt` +0.73, `mt_m` +0.34, `chrf` -0.71, `chrf_m` +0.84, `hv` -0.29, `hv_m` +0.53, `hv_mass` +0.95, `ent_hit` +0.02, `ent_miss` -0.32, `num_hit` +0.10, `num_miss` -0.23, `cut_mid` -2.00, `a_gt1` +0.00, `b_lin` -2.57, `b_sq` +1.70, bias -4.01

Prior Hán-first cố định (cộng vào logit, đơn vị thô): `a_gt1` -3.00, `cut_mid` +1.50, `quote_agree` +2.00 — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).

## Kiểu bead (đường MAP)

Hàng = câu Hán (a) × vế Việt (b).

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-2 | 694 | 30.3% | 0.945 |
| 1-1 | 636 | 27.7% | 0.965 |
| 1-3 | 423 | 18.5% | 0.918 |
| 1-4 | 223 | 9.7% | 0.905 |
| 1-5 | 129 | 5.6% | 0.891 |
| 1-6 | 52 | 2.3% | 0.885 |
| 1-0 | 37 | 1.6% | 0.820 |
| 1-7 | 30 | 1.3% | 0.806 |
| 0-1 | 21 | 0.9% | 0.719 |
| 1-8 | 20 | 0.9% | 0.825 |
| 1-9 | 11 | 0.5% | 0.843 |
| 1-11 | 6 | 0.3% | 0.607 |
| 1-12 | 6 | 0.3% | 0.846 |
| 1-10 | 4 | 0.2% | 0.720 |

## Tách thêm ở ；

Hàng có câu Hán chứa ； bên trong: 20; thử tách (1 câu Hán, ≥ 2 vế Việt): 20; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): **14**.

## Đảo thứ tự (swap) và Việt thừa (đề xuất 5)

Liên kết phi đơn điệu tách khỏi DP: **4** (hàng 1-0 của câu Hán + hàng 0-1 của vế Việt, `tag: swap`). Vùng 校勘記 "bản Việt dài hơn": 1; hàng 0-1 gắn `vi_extra`: 7.

- 1.1 zh1.1-0024 ↔ vi1.1-0058 (pot 3.63): 至後世子孫有大功於國，加封阮景律爲開國推忠揚義輔國功臣，管領鐵突忠聖翊將演福侯。 ↔ Năm mất không thấy ghi (chỉ biết về sau, khi con cháu có công lớn với bản triều,
- 1.1 zh1.1-0025 ↔ vi1.1-0059, vi1.1-0060 (pot 4.039): 弘定年間，復加贈亞郡公。 ↔ Đến khoảng niên hiệu Hoàng Định (1601 1619), lại được phong làm Á quận công).
- 1.1 zh1.1-0028 ↔ vi1.1-0061 (pot 0.845): 所生一男，諱灝。 ↔ Ông sinh được một người con trai lớn tên là Cảnh.
- 1.2 zh1.2-0097 ↔ vi1.2-0250 (pot 2.005): 一向耕種常事不提。 ↔ Ở đây ký giả xin miễn nhắc tới.
- 校勘記 p13 idx2: tiết 1.1, Hán lưới 4..36

## Cắt giữa câu Việt

542/2255 hàng có Việt (24.0%) bắt đầu hoặc kết thúc giữa một câu Việt (ở dấu phẩy / chấm phẩy / hai chấm).

### 20 ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng

**2.3 0-1** p=0.578
- Vi: Thạch quận công thân hành đưa linh cữu Tấn quận công đến bến Đông, | đặt ngay ngắn trên một chiếc thuyền chiến, | **rồi gọi bọn lái buôn Hoan Châu tới lĩnh nhận để chuyển về quê quán.**

**1.1 1-3** p=1.000
- 漢 `zh1.1-0130` 前三峰，後三峰，子孫世世出英雄。
  - MT: Ba ngọn núi phía trước, ba ngọn núi phía sau, từ đời này sang đời khác luôn sản sinh ra những anh hùng.
- Vi: **Ba trước ba sau,** | **núi trập trùng,** | **Đời đời con cháu phát anh hùng,** | Hiềm vì Cấn Dần dùng nước phá, | Con gái thường hay dễ góa chồng.

**1.3 1-1** p=1.000
- 漢 `zh1.3-0071` 差人即受指示辭去。
  - MT: Người được cử lập tức nhận lệnh rồi rời đi.
- Vi: **Sau khi sai nhân nhận lệnh chỉ ra về,** | Nguyễn Kính liền hạ lệnh cho các quân thủy bộ trang bị đầy đủ khí giới theo đường tắt vào Thanh Hoa, | chặn lối đi của binh mã Sầm Châu, | cắt đứt đường vận chuyển lương thảo của họ.

**1.3 1-2** p=0.995
- 漢 `zh1.3-0086` 朕以先帝嫡嗣，新御洪圖。
  - MT: Ta là người kế vị chính thống của đức hoàng đế trước, nay lên nắm quyền cai trị đất nước.
- Vi: **“Trẫm nối dòng chính thống của tiên đế,** | **mới lên cầm quyền,** | nghĩ tới dân một phương đang gặp cảnh binh loạn, | lòng rất lo lắng, | đã đặc biệt sai người là Tây quận công đưa quân đến đó đánh dẹp cốt làm cho trong cõi được yên.

**2.1 1-3** p=0.997
- 漢 `zh2.1-0004` 晉封太尉長國公鄭松爲都將，節制各處水步諸營，兼總內外平章軍國重事。
  - MT: Phong Tể tướng, Công quốc Trường Quốc là Zheng Song làm Đô tướng, chỉ huy các đội quân trên bộ và dưới nước ở khắp mọi nơi, đồng thời phụ trách toàn bộ những công việc quan trọng liên quan đến quân sự và chính sự trong nước.
- Vi: Nha môn bộ Lại, | căn cứ vào tờ cáo, | ban hành chế sắc, | **tấn phong cho Thái úy Trưởng quốc công Trịnh Tùng làm Đô tướng,** | **điều hành doanh trại thủy bộ các nơi,** | **kiêm chức Tổng nội ngoại bình chương quân quốc trọng sự.**

**2.1 1-5** p=0.890
- 漢 `zh2.1-0026` 世卿等至乂安，分屯各所。
  - MT: Thái Phó An Quận Công Lại Thế Khanh cùng các người khác đến Yên An, rồi phân quân đóng ở các nơi khác nhau.
- Vi: **Bọn Thế Khanh đến Nghệ An chia quân đóng các nơi.** | **Tấn quận công thân đốc các thuộc tướng gộm Thế quận công Ngô Cảnh Hựu,** | **Thanh quận công Đặng Kính,** | **Trình quận công,** | **Bảng quận công,** | Thắng quận công, | (người viết không biết họ tên ba người vừa nêu), | Trung quận công Nguyễn Hân, | Cường quận công Nguyễn Văn, | Lập quận công Nguyễn Chiêu (cả ba người đều là em ruột của Tấn quận công), | Phú quận công (con nuôi của Tấn quận công), | Phấn Vũ hầu, | Phấn quận công, | Hào Lương hầu, | Nham Lĩnh hầu (có tài liệu nói đây là Cảnh Kiên, người con trai thứ của Tấn quận công) v.v... | Tất cả ba mươi viên chiến tướng cùng với một vạn quân tinh nhuệ tới đóng doanh trại ở đạo Thanh Thủy, | xây dựng nhà cửa.

**2.1 1-2** p=0.936
- 漢 `zh2.1-0056` 望見莫兵猥目，乃督水步鏖戰一場。
  - MT: Thấy bọn binh của Mạc nhìn một cách dâm đãng, liền chỉ huy quân đội chiến đấu ác liệt trên mặt nước.
- Vi: **Trông thấy quân Mạc đông nghịt,** | **Lai quận công bèn đốc thúc quân thủy bộ đánh thục mạng,** | tả xung hữu đột.

**3.1 1-5** p=0.999
- 漢 `zh3.1-0043` 語及明康太王豢養厚恩，常國赫然嘆曰：「天之亡莫，雖有英雄智，其何能爲！」
  - MT: Khi nói đến sự nuôi dưỡng và ân huệ hào phóng mà Minh Khang Thái Vương đã dành cho, Thường Quốc thở dài rằng: “Trời muốn diệt ai thì diệt, dù có anh hùng tài trí cũng chẳng thể làm gì được!”
- Vi: Quan Tiết chế sai cởi trói, | đãi theo lễ tân khách, | **nói đến công ơn nuôi dưỡng của Minh Khang Thái Vương.** | **Thường quốc công thẹn đỏ mặt,** | **than rằng:** | **“Trời đã bỏ họ Mạc,** | **thì dù có mưu trí anh hùng cũng chẳng làm gì được”.**

**3.1 1-1** p=0.724
- 漢 `zh3.1-0062` 土壘悉爲夷坦。
  - MT: Các đống đất đều được san phẳng hết.
- Vi: Ngày Bính Tý - Thượng Nguyên tháng đó, | **hạ lệnh cho quân lính san bằng lũy đất quanh kinh thành.**

**3.1 1-1** p=0.981
- 漢 `zh3.1-0124` 庶得望蒙拯救，請爲響導，以効寸功。
  - MT: Kính mong được nhận sự cứu giúp, xin hãy dẫn đường để tôi có thể đóng góp chút công sức nhỏ.
- Vi: Lúc này vì Thế Tông húy là Đàm, | nên đổi ra như thế), | **ngõ hầu được cứu nguy và xin làm hướng đạo để góp chút công nhỏ.**

**3.2 1-4** p=0.957
- 漢 `zh3.2-0082` 雅樂偕行，入昇龍城，正值光興十六年夏四月十六日庚子。
  - MT: Nhạc khí tuyệt vời đi kèm, tiến vào thành Thăng Long, đúng vào ngày 16 tháng 4 mùa hè năm thứ 16 triều Quang Hưng, tức ngày Canh Tý.
- Vi: **Có nhã nhạc cùng đi theo thánh giá vào thành Thăng Long.** | **Đúng ngày Canh Tý,** | **16 tháng 4,** | **mùa hạ năm Quang Hưng thứ mười sáu (1593),** | vua bước lên chính điện, | nhận lễ chúc mừng của trăm quan.

**3.2 1-4** p=0.685
- 漢 `zh3.2-0139` 王建立曰：「這事出於上司門下，而國家一日萬幾，豈及細察。
  - MT: Vương Kiến Lập nói: “Chuyện này xuất phát từ cấp trên, còn đất nước thì ngày càng bận rộn, làm sao có thể kiểm tra kỹ lưỡng được.”
- Vi: Cư xử như vậy thật không đúng chút nào với cái nghĩa “nhu viễn”, | **tức làm cho yên lòng cõi xa!”.** | **Vương Kiến Lập đáp:** | **“Việc này là do những người làm ở Thượng ty,** | **chứ nhà nước thì trăm công nghìn chuyện,** | làm sao có thể xem xét và làm cho rõ sự việc này”.

**3.4 1-2** p=0.669
- 漢 `zh3.4-0036` 其舒郡公阮景堅當前跪歃血誓曰：
  - MT: Công tước huyện Thư là Nguyễn Cảnh Kiên lúc đó quỳ xuống và thề bằng máu rằng:
- Vi: **Người đầu tiên là Thư quận công Nguyễn Cảnh Kiên bước lên phía trước,** | **quỳ xuống sáp huyết thể rằng:** | “Thần tên là Nguyễn Cảnh Kiên, | người xã Nông Sơn, | huyện Nam Đường, | phủ Anh Đô, | hiện giữ chức Nam quân Tả đô đốc thự phủ sự kiêm Thái y viện chưởng viện sự, | tước Thư quận công, | là bề tôi thờ Vua Lê Thận Đức Hoàng Thượng và Chúa Trịnh Bình An vương, | vốn một lòng trung nghĩa, | mong hưởng tước lộc vinh quang.

**3.4 1-2** p=0.988
- 漢 `zh3.4-0135` 數日後，薊郡弟瓊郡公藩出首。
  - MT: Vài ngày sau, công tử Phàn của quận Kế xuất hiện.
- Vi: **Mấy ngày hôm sau,** | **em trai của Kế quận là Quỳnh quận công họ Phan ra đầu thú,** | cũng được Vương tha tội cho.

**4.1 1-1** p=0.993
- 漢 `zh4.1-0084` 舒郡公拜謝恩命而回。
  - MT: Công tước Thư Quận cảm tạ mệnh lệnh ân huệ rồi trở về.
- Vi: **Thư quận công sau khi bái tạ ân mệnh trở về,** | chờ ngày lành tháng tốt, | sai gia nhân chuẩn bị một trăm quả cây chín ngon thơm thuộc đủ các loại, | cùng ngọc quý, bạc, tiền... | mang đến nhà họ Trịnh làm sính lễ.

**4.2 1-3** p=0.646
- 漢 `zh4.2-0037` 夭閲星霜而孛陀已銅駝矣，遺址僅存。
  - MT: Tinh sương đã trôi qua, Bột Đà giờ chỉ còn là đống đổ nát; di tích chỉ còn sót lại một ít.
- Vi: **Trải bao năm tháng,** | **chùa Bụt Đà đã trở thành Ông Phồng,** | **chỉ còn trơ lại một cái nền thôi,** | ai trông thấy cũng không thể không ngậm ngùi về cảnh “thố quỳ, | yến mạch”.

**4.3 1-3** p=0.454
- 漢 `zh4.3-0117` 太尉清國公數奉差討賊於嘉林道東畬、土塊地方，有功優於衆，應升職
  - MT: Thái úy, Công quốc Thanh Quốc nhiều lần được cử đi đánh giặc ở vùng Đông Lũ và Thổ Khối thuộc đạo Gia Lâm; công lao của ngài vượt trội hơn hẳn mọi người, xứng đáng được thăng chức.
- Vi: “Sắc cho Dương Vũ uy dụng công thần Đặc tiến phụ quốc thượng tướng quân Cẩm y vệ Đô chỉ huy sứ Chưởng vệ sự Thắng quận công, | **đã được quan Khâm sai Đô tướng Tiết chế thủy bộ chư doanh kiêm tổng nội ngoại Bình chương quân quốc trọng sự Thái úy Thanh quốc công sai đi đánh giặc ở vùng Đông Dư,** | **Thổ Khối thuộc đạo Gia Lâm,** | **có công hơn những người khác,** | đáng thăng chức phẩm.

**4.3 1-1** p=1.000
- 漢 `zh4.3-0144` 仍差官復賫捧金册追封恭和寛正哲王。
  - MT: Vẫn cử quan lại mang sổ vàng để truy phong cho Vua Gonghe Kuanzheng Zhe.
- Vi: Sau khi Văn Tố Nghị vương nhận kim sách, | Hoàng thượng lại nhớ tới công đức của tiên Thánh vương, | **nhân đó sai quan bưng kim sách đến truy phong là Cung hòa khoan chính Triết vương.**

**4.4 1-1** p=0.894
- 漢 `zh4.4-0060` 是用隆陷
  - MT: Chính là do sự sa sút.
- Vi: **Thế là thang mây nhẹ bước,** | Thiếu phó vinh thăng.

**4.4 1-1** p=0.946
- 漢 `zh4.4-0069` 都督府左都督少傅左司馬上柱國上秩。
  - MT: Tổng đốc phủ, Tả đô đốc, Thiếu phó, Tả sĩ mã, Thượng trụ quốc, cấp bậc cao.
- Vi: Nay nhân lúc lên ngôi đổi niên hiệu, | Đại Nguyên soái thống quốc chính Sư phụ Thanh vương có xin thăng cho những quan viên văn võ có công mỗi người một bậc, | đã đưa xuống cho triều đình bàn bạc, | đánh thăng cho người chức Thiếu phó, | **nay cho làm Dương Vũ uy dũng Dực vận tán trị công thần Đặc tiến Phụ quốc Thượng tướng quân Đô đốc phủ Tả Đô đốc Thiếu phó Tả Tư mã Thượng trụ quốc thượng trật.**

## Posterior của bead trên đường MAP

2292 bead; ≥ 0.9: **80.0%**, ≥ 0.95: **72.1%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 0 |  |
| [0.10, 0.20) | 0 |  |
| [0.20, 0.30) | 4 |  |
| [0.30, 0.40) | 12 |  |
| [0.40, 0.50) | 42 | █ |
| [0.50, 0.60) | 66 | ██ |
| [0.60, 0.70) | 79 | ██ |
| [0.70, 0.80) | 109 | ███ |
| [0.80, 0.90) | 146 | ████ |
| [0.90, 0.95) | 181 | █████ |
| [0.95, 0.99) | 389 | ██████████ |
| [0.99, 1.00] | 1264 | █████████████████████████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 1826/2271 (80.4%), Việt 4371/5810 (75.2%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 1.1 | 158 | 62.7% | 19 |
| 1.2 | 117 | 70.9% | 2 |
| 1.3 | 145 | 82.8% | 2 |
| 1.4 | 155 | 80.0% | 2 |
| 2.1 | 161 | 84.5% | 0 |
| 2.2 | 144 | 94.4% | 0 |
| 2.3 | 149 | 85.9% | 3 |
| 2.4 | 124 | 79.0% | 0 |
| 3.1 | 138 | 85.5% | 0 |
| 3.2 | 151 | 85.4% | 5 |
| 3.3 | 158 | 74.1% | 4 |
| 3.4 | 184 | 82.6% | 2 |
| 4.1 | 109 | 82.6% | 1 |
| 4.2 | 121 | 67.8% | 9 |
| 4.3 | 149 | 85.9% | 3 |
| 4.4 | 129 | 72.9% | 6 |

## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)

| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |
|---|---|---|---|
| len + shape | 43.0% | 0.741 | 0.876 |
| len + hv + shape | 67.5% | 0.901 | 0.964 |
| len + chrf + hv + shape | 75.4% | 0.933 | 0.980 |
| len + emb + mtemb + shape | 80.1% | 0.953 | 0.986 |
| len + emb + mtemb + chrf + hv + shape | 80.0% | 1.000 | 1.000 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 458)

**1.1 1-5** p=0.374 (emb 0.68, mt 0.70, chrf 0.14, hv 0.06, len_abs 1.74)
- 漢 `zh1.1-0032` 時有鄰叟年老，偶攖足疾，已經一載。
  - MT: Thỉnh thoảng có người hàng xóm già, tình cờ bị bệnh chân, đã một năm rồi.
- Vi `vi1.1-0100` Cạnh nhà,
- Vi `vi1.1-0101` có một ông lão thuộc hạng khá giả,
- Vi `vi1.1-0102` con cháu đông đúc,
- Vi `vi1.1-0103` tuổi ngoại 60,
- Vi `vi1.1-0104` ốm từ một năm rồi mà nay vẫn chưa khỏi.

**1.1 1-0** p=0.573
- 漢 `zh1.1-0114` 忽聽路上馳驢到門前下來。
  - MT: Bỗng nghe thấy tiếng lừa chạy trên đường dừng lại trước cửa.

**1.2 1-4** p=0.872 (emb 0.60, mt 0.73, chrf 0.25, hv 0.13, len_abs 1.48)
- 漢 `zh1.2-0026` 却说阮暉方以牛酒犒軍，一時快飲，不暇他顧，各向飽醉。
  - MT: Người ta nói rằng lúc đó, Nguyễn Huy đang dùng thịt bò và rượu để đãi quân sĩ; mọi người uống một cách say sưa, chẳng kịp quan tâm đến điều gì khác, ai nấy đều say mèm.
- Vi `vi1.2-0068` Lại nói chuyện Nguyễn Huy giết trâu khao quân,
- Vi `vi1.2-0069` trong khi ăn uống thoải mái,
- Vi `vi1.2-0070` không ai để ý để phòng.
- Vi `vi1.2-0071` Mọi người vui say cho đến lúc trời gần xế bóng.

**1.3 1-2** p=0.752 (emb 0.70, mt 0.87, chrf 0.19, hv 0.11, len_abs 0.85)
- 漢 `zh1.3-0113` 帝復列象排兵，發令炮聲，大推衝擊。
  - MT: Hoàng đế lại bố trí voi và quân lính, ra lệnh bắn pháo, tấn công mạnh mẽ.
- Vi `vi1.3-0273` Vua lại dàn voi bày trận,
- Vi `vi1.3-0274` nổ pháo hiệu thúc quân xông lên.

**1.4 1-3** p=0.729 (emb 0.72, mt 0.82, chrf 0.31, hv 0.55, len_abs 0.47)
- 漢 `zh1.4-0022` 後太師提統水步諸營繼發，略定西南地界。
  - MT: Sau đó, Thái sư chỉ huy các đội quân bộ và thủy quân tiếp tục tiến quân, từng bước chiếm lĩnh vùng tây nam.
- Vi `vi1.4-0052` Tiếp đó,
- Vi `vi1.4-0053` Thái sư đôn đốc các doanh trại thủy bộ đi theo sau,
- Vi `vi1.4-0054` tiến vào bình định vùng địa giới tây nam.

**1.4 1-3** p=0.583 (emb 0.74, mt 0.81, chrf 0.18, hv 0.14, len_abs 0.31)
- 漢 `zh1.4-0041` 正是：沿河洗甲舒兵力，滿几提盃唱捷歌。
  - MT: Đúng là: Dọc theo sông rửa giáp, nghỉ ngơi cho binh sĩ; cầm chén rượu hát những bài ca chiến thắng.
- Vi `vi1.4-0108` Thật là:
- Vi `vi1.4-0109` Ven sông gươm rửa ngừng chinh chiến,
- Vi `vi1.4-0110` Đẩy tiệc chén mừng cất tiếng ca.

**1.4 1-3** p=0.847 (emb 0.72, mt 0.76, chrf 0.40, hv 0.62, len_abs 0.67)
- 漢 `zh1.4-0144` 九月，差少傅晉郡公鄭模、萊郡公潘公績將兵往救之。
  - MT: Tháng Chín, triệu Tả Phụ, Công chúa huyện Tấn là Trịnh Mô và Công chúa huyện Lai là Phan Công Tích dẫn quân đi cứu viện.
- Vi `vi1.4-0407` Tháng 9,
- Vi `vi1.4-0408` lại sai Thiếu phó Tấn quận công Trịnh Mô,
- Vi `vi1.4-0409` Lai quận công Phan Công Tích đem quân đến cứu.

**2.1 1-12** p=0.880 (emb 0.67, mt 0.77, chrf 0.51, hv 0.49, len_abs 1.43)
- 漢 `zh2.1-0027` 晉郡公親督屬將世郡公吴景祐、清郡公鄧璥、禎郡公、榜郡公、勝郡公記者昧姓名、忠郡公阮昕、强郡公阮晚、立郡公阮昭三人者皆晉郡公弟、扶郡公公之養子、奮武侯、奮郡公、豪良侯、岩嶺侯一云次男景堅名也等戰將凡三十員，精兵號一萬，就營清水道處，開作寨舍。
  - MT: Công tước huyện Tấn trực tiếp chỉ huy các tướng dưới quyền gồm Công tước huyện Thế là Ngô Kính Hựu, Công tước huyện Thanh là Đặng Kiệt, Công tước huyện Chân, Công tước huyện Bảng, Công tước huyện Thắng – tên người này không được ghi chép, Công tước huyện Trung là Nguyễn Hân, Công tước huyện Cường là Nguyễn Vãn, Công tước huyện Lập là Nguyễn Chiêu; ba người này đều là em trai của Công tước huyện Tấn, cùng với con nuôi của Công tước huyện Phù, các tướng như Hầu Phấn Vũ, Công tước huyện Phấn, Hầu Hào Lương, Hầu Nham Lĩnh – còn có người nói tên thứ hai là Kính Kiên – tổng cộng ba mươi vị tướng chiến, kèm theo mười nghìn binh sĩ tinh nhuệ, đóng trại tại khu vực đường Thanh Thủy để xây dựng doanh trại.
- Vi `vi2.1-0075` Thắng quận công,
- Vi `vi2.1-0076` (người viết không biết họ tên ba người vừa nêu),
- Vi `vi2.1-0077` Trung quận công Nguyễn Hân,
- Vi `vi2.1-0078` Cường quận công Nguyễn Văn,
- Vi `vi2.1-0079` Lập quận công Nguyễn Chiêu (cả ba người đều là em ruột của Tấn quận công),
- Vi `vi2.1-0080` Phú quận công (con nuôi của Tấn quận công),
- Vi `vi2.1-0081` Phấn Vũ hầu,
- Vi `vi2.1-0082` Phấn quận công,
- Vi `vi2.1-0083` Hào Lương hầu,
- Vi `vi2.1-0084` Nham Lĩnh hầu (có tài liệu nói đây là Cảnh Kiên, người con trai thứ của Tấn quận công) v.v...
- Vi `vi2.1-0085` Tất cả ba mươi viên chiến tướng cùng với một vạn quân tinh nhuệ tới đóng doanh trại ở đạo Thanh Thủy,
- Vi `vi2.1-0086` xây dựng nhà cửa.

**2.3 1-5** p=0.822 (emb 0.63, mt 0.74, chrf 0.34, hv 0.23, len_abs 0.56)
- 漢 `zh2.3-0014` 豈意後君宴駕，二子乘舟，而鄭氏輕視皇宗，别尊遠屬，何以報藍山平吴之功德？
  - MT: Làm sao ngờ rằng sau này, khi bậc quân vương tổ chức yến tiệc, hai người con lại đi thuyền; trong khi đó họ họ Zheng coi thường dòng dõi hoàng tộc, ưu ái những người xa thuộc, thì làm sao có thể báo đáp công lao của họ trong việc dẹp loạn ở núi Lam Sơn?
- Vi `vi2.3-0029` Nào dè khi vua hậu Lê qua đời,
- Vi `vi2.3-0030` hai người con cũng nên thuyền về với chủ cũ.
- Vi `vi2.3-0031` Họ Trịnh coi thường Hoàng tộc,
- Vi `vi2.3-0032` lập người họ xa,
- Vi `vi2.3-0033` như vậy làm sao báo đáp được công ơn của Lam Sơn bình Ngô ngày trước?

**2.3 1-6** p=0.747 (emb 0.73, mt 0.75, chrf 0.26, hv 0.19, len_abs 2.73)
- 漢 `zh2.3-0141` 會得浪平風順，不過數日，船到丹涯海門，安駐殯所既定，乃使人詣安場訃告。
  - MT: May mắn thay, biển cả yên bình, chỉ sau vài ngày, thuyền đã đến cửa biển Dan Ya. Sau khi chọn xong nơi an táng, người ta liền cử người đến nơi tổ chức lễ tang để thông báo tin buồn.
- Vi `vi2.3-0376` May gặp lúc trời yên gió thuận chỉ qua vài ngày,
- Vi `vi2.3-0377` thuyền đã đến cửa biển Đan Nhai.
- Vi `vi2.3-0378` Đám khách buôn đỗ thuyền lại,
- Vi `vi2.3-0379` cho người về cấp báo với bà con thân quyến cùng bè bạn của Tấn quận công.
- Vi `vi2.3-0380` Khi linh cữu rước về tới quê nhà,
- Vi `vi2.3-0381` bèn dựng trại để cử hành tang lễ.

**2.4 1-3** p=0.514 (emb 0.62, mt 0.81, chrf 0.55, hv 0.18, len_abs 0.23)
- 漢 `zh2.4-0013` 後次子景堅陰知此事，乃使其妻阮氏回貫以財求之。
  - MT: Lần sau, con trai thứ hai là Cảnh Kiên biết được chuyện này, bèn sai vợ mình là bà Nguyễn Thị quay về quê hương dùng của cải để xin lại.
- Vi `vi2.4-0053` người con thứ hai là Cảnh Kiên biết được chuyện này,
- Vi `vi2.4-0054` đã ngầm sai vợ là Nguyễn thị về quê,
- Vi `vi2.4-0055` dùng tiền chuộc lại hài cốt thật.

**2.4 1-3** p=0.555 (emb 0.75, mt 0.84, chrf 0.29, hv 0.38, len_abs 0.20)
- 漢 `zh2.4-0074` 卒聞西道告急，謂清華兵來侵，聲勢驟發，朝野驚怖。
  - MT: Bỗng nhiên nghe tin từ phía tây báo có nguy cấp, nói rằng quân Thanh Hoa đang xâm lược, tình hình diễn ra rất nhanh chóng, khiến cả triều đình lẫn dân chúng đều hoảng sợ.
- Vi `vi2.4-0195` Chợt nghe Tây đạo cấp báo quân Thanh Hoa ra xâm lấn,
- Vi `vi2.4-0196` Thanh thế chấn động.
- Vi `vi2.4-0197` Trong kinh ngoài trấn do đó đều khiếp đảm.

**3.1 1-2** p=0.864 (emb 0.55, mt 0.56, chrf 0.31, hv 0.17, len_abs 1.07)
- 漢 `zh3.1-0113` 郎君既見其機，寧可事乎？
  - MT: Chàng đã nhìn thấy cơ hội ấy, sao lại chẳng nên nắm lấy?
- Vi `vi3.1-0261` Chàng đã sớm nhìn thấy cơ sự,
- Vi `vi3.1-0262` mà còn có thể tiếp tục thờ chúa Mạc hay sao?

**3.1 1-7** p=0.433 (emb 0.64, mt 0.69, chrf 0.31, hv 0.48, len_abs 2.56)
- 漢 `zh3.1-0117` 是夕，陰傳本部人馬，一一整備糧草，星夜舉家拔營，奔回山南嘉遠，擁兵不出。
  - MT: Đêm hôm đó, ông ra lệnh cho binh sĩ chuẩn bị sẵn lương thực, rồi cả nhà rời trại vào ban đêm, quay trở về Gia Viễn ở phía nam núi, giữ quân không ra ngoài.
- Vi `vi3.1-0268` Bùi Văn Khuê bèn bất hết bọn nội quan giam vào nhà tối.
- Vi `vi3.1-0269` Đêm hôm đó,
- Vi `vi3.1-0270` ngầm truyền (98,962),(151,987) lệnh cho bản bộ nhất nhất chuẩn bị người ngựa lương thảo,
- Vi `vi3.1-0271` nhân đêm sao,
- Vi `vi3.1-0272` nhổ toàn bộ doanh trại chạy về huyện Gia Viễn,
- Vi `vi3.1-0273` xứ Sơn Nam,
- Vi `vi3.1-0274` đóng quân ở đấy không ra nữa.

**3.2 1-2** p=0.458 (emb 0.61, mt 0.64, chrf 0.34, hv 0.00, len_abs 0.13)
- 漢 `zh3.2-0107` 此古人謂其上醫醫國，其次醫醫人。
  - MT: Người xưa nói rằng bậc thầy y thuật giỏi nhất là người chữa trị cho cả quốc gia, còn những người kém hơn thì chữa trị cho từng cá nhân.
- Vi `vi3.2-0230` Cho nên người xưa nói rằng:
- Vi `vi3.2-0231` Nghề thuốc loại một chuyên chữa bệnh cho nước;

**3.2 1-0** p=0.484
- 漢 `zh3.2-0118` 宗之變。
  - MT: Biến cố trong dòng họ.

**3.3 1-3** p=0.870 (emb 0.68, mt 0.72, chrf 0.19, hv 0.22, len_abs 0.70)
- 漢 `zh3.3-0009` 於是朝廷以一事大惟供時」命姑且從之，以休兵息旅。
  - MT: Vì vậy, triều đình quyết định tạm thời chấp nhận yêu cầu này, nhằm ngừng chiến và cho quân đội nghỉ ngơi.
- Vi `vi3.3-0023` Triều đình của ta nghĩ rằng:
- Vi `vi3.3-0024` “thờ nước lớn cốt phải cung kính phụng mệnh”,
- Vi `vi3.3-0025` do đó đã tạm nghe theo nhà Minh để binh lính được nghỉ ngơi.

**3.3 1-2** p=0.649 (emb 0.77, mt 0.79, chrf 0.39, hv 0.05, len_abs 1.45)
- 漢 `zh3.3-0102` 當今高飛遠走之謀，從何處見，願開迷路。」
  - MT: Kế hoạch bay cao bay xa ngày nay, lấy đâu mà thấy được? Xin hãy chỉ lối cho kẻ lạc đường.
- Vi `vi3.3-0262` nay kế cao bay xa chạy như thế nào,
- Vi `vi3.3-0263` xin bày đường chỉ lối”.

**3.3 1-6** p=0.832 (emb 0.68, mt 0.80, chrf 0.33, hv 0.31, len_abs 0.06)
- 漢 `zh3.3-0141` 俄聞哨馬來報，非他外賊，只聽薊郡、美郡、壯郡三人已棄本營，喝起爲叛矣。
  - MT: Nghe tin báo từ những kỵ sĩ truyền tin, hóa ra không phải quân xâm lược ngoại bang, mà chỉ thấy ba người thuộc các quận Kế, Mỹ, Tráng đã rời bỏ doanh trại của mình và tuyên bố nổi loạn.
- Vi `vi3.3-0357` Được một lát,
- Vi `vi3.3-0358` nghe thám mã về báo rằng:
- Vi `vi3.3-0359` “Không phải giặc đâu xa,
- Vi `vi3.3-0360` chỉ thấy ba người là Kế quận công,
- Vi `vi3.3-0361` Mỹ quận công và Tráng quận công bỏ bản doanh,
- Vi `vi3.3-0362` kêu gọi làm phản”.

**3.4 1-5** p=0.847 (emb 0.67, mt 0.71, chrf 0.33, hv 0.42, len_abs 0.33)
- 漢 `zh3.4-0022` 是日，駕至屈山駐蹕，大點軍馬，頒賜銀糧，命朝廷議論加封揚武功臣。
  - MT: Vào ngày đó, bệ hạ đến nghỉ tại núi Quật Sơn, triệu tập toàn bộ quân đội, ban thưởng bạc và lương thực, đồng thời ra lệnh cho triều đình bàn bạc việc phong tặng thêm cho những công thần có công lớn trong chiến trận.
- Vi `vi3.4-0066` Hôm ấy xa giá đến đóng ở Khuất Sơn,
- Vi `vi3.4-0067` kiểm điểm binh mã,
- Vi `vi3.4-0068` ban thưởng vàng bạc lương thảo.
- Vi `vi3.4-0069` Sai triều thần bàn bạc,
- Vi `vi3.4-0070` gia phong cho các công thần lập được chiến công.

**4.1 1-2** p=0.600 (emb 0.69, mt 0.74, chrf 0.35, hv 0.21, len_abs 0.54)
- 漢 `zh4.1-0096` 平安王以終日視朝，因而甘睡。
  - MT: Vương Bình An vì phải xử lý công việc triều chính suốt cả ngày nên sẵn lòng đi ngủ sớm.
- Vi `vi4.1-0237` Bình An vương vì suốt ngày coi châu,
- Vi `vi4.1-0238` tối đến ngủ say,

**4.2 1-2** p=0.737 (emb 0.68, mt 0.82, chrf 0.47, hv 0.22, len_abs 1.04)
- 漢 `zh4.2-0073` 次日，又擊智水，大破之。
  - MT: Ngày hôm sau, lại tấn công Trí Thủy và đánh bại chúng một cách thảm hại.
- Vi `vi4.2-0164` Ngày hôm sau lại tiến đánh ngụy Trí Thủy.
- Vi `vi4.2-0165` Trí Thủy cũng thua chạy.

**4.2 1-7** p=0.775 (emb 0.46, mt 0.45, chrf 0.10, hv 0.08, len_abs 5.89)
- 漢 `zh4.2-0079` 冒雪衝霜，於矢石之間，多有勳勞。
  - MT: Vượt qua tuyết giá, xuyên qua làn đạn đá, đã có nhiều công lao xuất sắc.
- Vi `vi4.2-0188` Đổi niên hiệu và đại xá.
- Vi `vi4.2-0189` Đó là Thần Tông Uyên Hoàng đế,
- Vi `vi4.2-0190` Vinh Tộ năm thứ nhất (1619).
- Vi `vi4.2-0191` Thư quân công hồi này tuổi đã cao,
- Vi `vi4.2-0192` nhiều lần vâng mệnh đi đánh dẹp ở các đạo,
- Vi `vi4.2-0193` cảm nhiễm sương gió,
- Vi `vi4.2-0194` sức lực suy giảm,

**4.2 1-2** p=0.633 (emb 0.56, mt 0.54, chrf 0.24, hv 0.42, len_abs 0.67)
- 漢 `zh4.2-0117` 正是：世民玄武推鋒日，佛瑪乾元覺變秋。
  - MT: Đúng là: Thời Đế Thông, Xuyên Vũ tiến quân mạnh mẽ; thời Phật Ma, Càn Nguyên xảy ra biến động vào mùa thu.
- Vi `vi4.2-0284` Thật là:
- Vi `vi4.2-0285` Thế Dân vung kiếm cung Huyền Vũ Phật Mã ra tay điện Kiền Nguyên.

**4.3 1-2** p=0.585 (emb 0.64, mt 0.75, chrf 0.25, hv 0.36, len_abs 2.01)
- 漢 `zh4.3-0076` 今卒聞阮郎駙馬提兵押寨，甚有震恐。」
  - MT: Nay tôi vừa nghe nói rằng Phu quân Nguyễn Lang dẫn quân đến chiếm giữ trại, thật khiến tôi hoảng sợ.
- Vi `vi4.3-0194` vậy mà nay bỗng dưng được tin phò mã Nguyễn lang mang quân tới áp sát doanh trại,
- Vi `vi4.3-0195` khiến già này phát hoảng là cớ làm sao?”.

**4.3 1-4** p=0.755 (emb 0.63, mt 0.83, chrf 0.45, hv 0.35, len_abs 0.43)
- 漢 `zh4.3-0090` 却說莫慶王敬寬僭擬於高平日久，以乾統既殖之後，遂即位，改元曰「隆泰」。
  - MT: Người ta nói rằng Vương Mạc Khánh Khoan đã tự xưng ngôi vua từ lâu dưới thời Cao Phong. Sau khi lực lượng của ông ngày càng mạnh lên, ông liền lên ngôi và đổi niên hiệu thành “Long Thái”.
- Vi `vi4.3-0229` Lại nói Mạc Khánh vương Kính Khoan tiếm giữ đất Cao Bằng đã lâu.
- Vi `vi4.3-0230` Sau khi Kiền Thống mất,
- Vi `vi4.3-0231` Kính Khoan liền lên ngôi,
- Vi `vi4.3-0232` đổi niên hiệu là Long Thái.

**4.4 1-2** p=0.801 (emb 0.60, mt 0.61, chrf 0.26, hv 0.89, len_abs 0.00)
- 漢 `zh4.4-0007` 贊治功臣字，可爲揚武威勇翊運贊治功臣，特進輔國上將軍南軍都督府都督，同知勝郡公柱國上
  - MT: Danh hiệu dành cho những bậc công thần có công lao xuất chúng, có thể gọi là “Công thần có công vang dội, giúp nâng cao uy danh quân đội”. Họ được phong chức Tướng quân cấp cao phụ trách quân đội phía Nam, đồng thời cũng được phong tước “Công tước thịnh quận”.
- Vi `vi4.4-0017` vinh phong mỹ tự Dực vận tán trị công thần,
- Vi `vi4.4-0018` nay cho làm Dương vũ uy dũng Dực vận tán trị công thần Đặc tiến Phụ quốc Thượng tướng quân Nam quân Đô đốc phủ Đô đốc đồng tri Thắng quận công trụ quốc thượng trật.

**4.4 1-1** p=0.461 (emb 0.49, mt 0.53, chrf 0.25, hv 0.61, len_abs 4.99)
- 漢 `zh4.4-0040` 本貫南塘、真福二縣皆在連該連給。
  - MT: Huyện quê gốc của ông là Nam Đường và Chân Phúc, cả hai đều nằm trong khu vực được phân phát lương thực.
- Vi `vi4.4-0095` thuyền cỏ không thể nào kể hết (Ghi chú: Họ Nguyễn từ đời Tấn quốc công đến giờ, triều đình đã chuẩn cấp dân hai huyện Nam Đường và Chân Phúc, cho phép được liên cai liên doanh.

**4.4 1-4** p=0.839 (emb 0.50, mt 0.56, chrf 0.09, hv 0.15, len_abs 7.00)
- 漢 `zh4.4-0105` 玉朝嫁振郡公。
  - MT: Ngọc Triều gả cho Công chúa Chấn Quận.
- Vi `vi4.4-0207` Ngọc Tuế,
- Vi `vi4.4-0208` gả cho Hào Lương hầu,
- Vi `vi4.4-0209` Ngọc Giao gả cho người trong bản xã).
- Vi `vi4.4-0210` Con nuôi là Lê Duy Đệ (có bản chép Duy Phất) và Nguyễn Cảnh Đang.

**4.4 1-7** p=0.703 (emb 0.59, mt 0.75, chrf 0.31, hv 0.10, len_abs 0.31)
- 漢 `zh4.4-0122` 凡遊於康衢者，孰不携手通街，盤膝賣店，而喚之曰：滿酌兕觴他館子，將來大俎爾屠夫！
  - MT: Những ai đi dạo trên những con phố rộng lớn ấy, ai mà chẳng nắm tay nhau đi khắp các ngả phố, ngồi bán hàng giữa đường, rồi gọi to rằng: “Rót đầy rượu vào chén đi! Những quán khác thì sao? Còn ngươi, hãy làm thịt gia súc đi!”
- Vi `vi4.4-0273` Phàm những người rong chơi trên đại lộ,
- Vi `vi4.4-0274` không ai là không khoác tay nhau tha thần,
- Vi `vi4.4-0275` ngồi xếp bằng trong hàng quân mà gọi to lên rằng:
- Vi `vi4.4-0276` Rượu đầy rót tiếp,
- Vi `vi4.4-0277` ơi ông quán,
- Vi `vi4.4-0278` Thớt lớn mang ra,
- Vi `vi4.4-0279` hỡi nhà hàng.

<!-- notes: everything below this line is kept when the report is regenerated -->
