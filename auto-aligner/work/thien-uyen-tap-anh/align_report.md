# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 1184 | 12067 |
| 2 | 509 | 4729 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` +0.76, `len_abs` -2.29, `emb` -0.94, `emb_m` +1.67, `mt` +0.71, `mt_m` +0.65, `chrf` -3.83, `chrf_m` +3.79, `hv` +0.77, `hv_m` +0.34, `hv_mass` -0.12, `ent_hit` +0.19, `ent_miss` -0.95, `num_hit` +0.12, `num_miss` -0.31, `cut_mid` +0.00, `a_gt1` +0.00, `b_lin` +0.00, `b_sq` +0.00, bias -3.63

Prior Hán-first cố định (cộng vào logit, đơn vị thô): `a_gt1` -0.00, `cut_mid` +0.00 — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).

Lấy câu Việt làm chuẩn: hàng chạm trần 8 vế Hán: **22** (nên soát); câu Việt dài hơn 200 ký tự: 8.

## Kiểu bead (đường MAP)

Hàng = vế Hán (a) × câu Việt (b).

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-1 | 1651 | 51.7% | 0.920 |
| 2-1 | 517 | 16.2% | 0.805 |
| 0-1 | 451 | 14.1% | 0.755 |
| 3-1 | 287 | 9.0% | 0.768 |
| 4-1 | 141 | 4.4% | 0.692 |
| 5-1 | 70 | 2.2% | 0.623 |
| 6-1 | 32 | 1.0% | 0.677 |
| 8-1 | 22 | 0.7% | 0.445 |
| 7-1 | 14 | 0.4% | 0.350 |
| 1-0 | 6 | 0.2% | 0.575 |

## Tách thêm ở ；

Hàng có câu Hán chứa ； bên trong: 0; thử tách (1 câu Hán, ≥ 2 vế Việt): 0; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): **0**.

## Đảo thứ tự (swap) và Việt thừa (đề xuất 5)

Liên kết phi đơn điệu tách khỏi DP: **0** (hàng 1-0 của câu Hán + hàng 0-1 của vế Việt, `tag: swap`). Vùng 校勘記 "bản Việt dài hơn": 0; hàng 0-1 gắn `vi_extra`: 0.


## Cắt giữa câu Việt

0/3185 hàng có Việt (0.0%) bắt đầu hoặc kết thúc giữa một câu Việt (ở dấu phẩy / chấm phẩy / hai chấm).

### 0 ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng

## Posterior của bead trên đường MAP

3191 bead; ≥ 0.9: **59.1%**, ≥ 0.95: **50.5%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 9 |  |
| [0.10, 0.20) | 19 |  |
| [0.20, 0.30) | 33 | █ |
| [0.30, 0.40) | 85 | ██ |
| [0.40, 0.50) | 162 | ███ |
| [0.50, 0.60) | 236 | ████ |
| [0.60, 0.70) | 225 | ████ |
| [0.70, 0.80) | 219 | ████ |
| [0.80, 0.90) | 318 | ██████ |
| [0.90, 0.95) | 273 | █████ |
| [0.95, 0.99) | 506 | ██████████ |
| [0.99, 1.00] | 1106 | █████████████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 2396/4932 (48.6%), Việt 1884/3185 (59.2%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 0.1 | 54 | 13.0% | 12 |
| 1.1 | 95 | 40.0% | 27 |
| 1.2 | 97 | 39.2% | 79 |
| 1.3 | 44 | 63.6% | 10 |
| 1.4 | 41 | 41.5% | 4 |
| 1.5 | 66 | 59.1% | 8 |
| 1.6 | 51 | 56.9% | 8 |
| 1.7 | 24 | 75.0% | 2 |
| 1.8 | 376 | 78.5% | 28 |
| 1.9 | 52 | 61.5% | 1 |
| 1.10 | 18 | 55.6% | 4 |
| 1.11 | 24 | 50.0% | 1 |
| 1.12 | 15 | 40.0% | 2 |
| 1.13 | 79 | 57.0% | 5 |
| 1.14 | 31 | 64.5% | 2 |
| 1.15 | 47 | 70.2% | 2 |
| 1.16 | 29 | 44.8% | 3 |
| 1.17 | 2 | 100.0% | 0 |
| 1.18 | 30 | 73.3% | 3 |
| 1.19 | 30 | 56.7% | 3 |
| 1.20 | 34 | 64.7% | 6 |
| 1.21 | 45 | 77.8% | 8 |
| 1.22 | 23 | 56.5% | 4 |
| 1.23 | 92 | 72.8% | 11 |
| 1.24 | 42 | 71.4% | 4 |
| 1.25 | 96 | 68.8% | 5 |
| 1.26 | 38 | 60.5% | 3 |
| 1.27 | 66 | 60.6% | 5 |
| 1.28 | 43 | 79.1% | 3 |
| 1.29 | 36 | 91.7% | 4 |
| 1.30 | 76 | 57.9% | 7 |
| 1.31 | 51 | 62.7% | 4 |
| 1.32 | 85 | 69.4% | 8 |
| 1.33 | 22 | 45.5% | 4 |
| 1.34 | 51 | 47.1% | 2 |
| 1.35 | 9 | 66.7% | 2 |
| 1.36 | 42 | 50.0% | 6 |
| 1.37 | 30 | 40.0% | 2 |
| 1.38 | 56 | 75.0% | 5 |
| 1.39 | 41 | 53.7% | 7 |
| 1.40 | 29 | 51.7% | 2 |
| 1.41 | 29 | 48.3% | 5 |
| 1.42 | 58 | 70.7% | 2 |
| 1.43 | 6 | 33.3% | 1 |
| 1.44 | 18 | 50.0% | 3 |
| 1.45 | 89 | 65.2% | 14 |
| 1.46 | 7 | 57.1% | 2 |
| 1.47 | 129 | 47.3% | 12 |
| 1.48 | 29 | 48.3% | 11 |
| 1.49 | 15 | 60.0% | 2 |
| 1.50 | 50 | 52.0% | 6 |
| 1.51 | 16 | 50.0% | 3 |
| 1.52 | 49 | 32.7% | 11 |
| 1.53 | 88 | 65.9% | 13 |
| 1.54 | 42 | 59.5% | 1 |
| 1.55 | 56 | 57.1% | 6 |
| 1.56 | 88 | 40.9% | 21 |
| 1.57 | 10 | 60.0% | 3 |
| 1.58 | 46 | 41.3% | 20 |
| 1.59 | 15 | 53.3% | 2 |
| 1.60 | 22 | 45.5% | 5 |
| 1.61 | 47 | 34.0% | 1 |
| 1.62 | 70 | 60.0% | 7 |

## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)

| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |
|---|---|---|---|
| len + shape | 8.9% | 0.269 | 0.352 |
| len + hv + shape | 46.5% | 0.772 | 0.854 |
| len + chrf + hv + shape | 52.4% | 0.857 | 0.928 |
| len + emb + mtemb + shape | 56.1% | 0.848 | 0.900 |
| len + emb + mtemb + chrf + hv + shape | 59.1% | 1.000 | 1.000 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 1306)

**1.1 2-1** p=0.772 (emb 0.55, mt 0.68, chrf 0.21, hv 0.06, len_abs 0.06)
- 漢 `zh1.1-0079` 凡坐靣壁未甞。
  - MT: Chưa bao giờ ngồi tựa tường.
- 漢 `zh1.1-0080` 言說累年。
  - MT: Nói suốt nhiều năm.
- Vi `vi1.1-0066` Thường ngày sư ngồi quay mặt vào tường, không nói một lời.

**1.2 0-1** p=0.632
- Vi `vi1.2-0074` Xưa nay nhật nguyệt

**1.4 1-1** p=0.727 (emb 0.60, mt 0.58, chrf 0.02, hv 0.27, len_abs 0.10)
- 漢 `zh1.4-0038` 師豁然省悟。
  - MT: Thầy bỗng chốc ngộ ra.
- Vi `vi1.4-0029` Sư bừng tỉnh, sụp xuống lạy tạ.

**1.4 0-1** p=0.582
- Vi `vi1.4-0041` (2 người, chỉ chép một người)

**1.5 7-1** p=0.188 (emb 0.35, mt 0.39, chrf 0.10, hv 0.00, len_abs 2.17)
- 漢 `zh1.5-0021` 凢期果至。
  - MT: Ngày hẹn cuối cùng cũng đến.
- 漢 `zh1.5-0022` 會云。
  - MT: Hội Vân.
- 漢 `zh1.5-0023` 待朝明日。
  - MT: Chờ đến ngày ra triều ngày mai.
- 漢 `zh1.5-0024` 衆與汝證明。
  - MT: Mọi người sẽ chứng minh cho ngươi thấy.
- 漢 `zh1.5-0025` 師豁然省悟。
  - MT: Thầy bỗng chốc ngộ ra.
- 漢 `zh1.5-0026` 禮拜。
  - MT: Tuần.
- 漢 `zh1.5-0027` 㑹云。
  - MT: Mây mù.
- Vi `vi1.5-0004` Ông người hương Cát Lị, họ Ngô trước tên là Chân Lưu, hậu duệ của Ngô Thuận Đế.

**1.8 0-1** p=0.474
- Vi `vi1.8-0117` Dịch:

**1.8 0-1** p=0.472
- Vi `vi1.8-0118` Quách công chẳng khứng chịu, Can

**1.8 1-1** p=0.752 (emb 0.43, mt 0.40, chrf 0.00, hv 0.00, len_abs 0.93)
- 漢 `zh1.8-0228` 進云。
  - MT: Tiến Vân.
- Vi `vi1.8-0224` Hỏi:

**1.16 1-1** p=0.585 (emb 0.39, mt 0.39, chrf 0.09, hv 0.00, len_abs 2.02)
- 漢 `zh1.16-0001` 第九世八人(三人大人)
  - MT: Thế hệ thứ chín: Tám người (ba vị lãnh đạo)
- Vi `vi1.16-0001` Thiền sư Đạo Huệ 1073)

**1.22 3-1** p=0.672 (emb 0.70, mt 0.62, chrf 0.28, hv 0.44, len_abs 0.20)
- 漢 `zh1.22-0030` 天資。
  - MT: Tài năng bẩm sinh.
- 漢 `zh1.22-0031` 嘉瑞五年庚申正月九日。
  - MT: Ngày 9 tháng giêng năm Gengshen, niên thứ 5 của triều Jiarui.
- 漢 `zh1.22-0032` 師告疾示衆偈云。
  - MT: Thầy giảng dạy, trình bày cho mọi người những bài kệ như vậy.
- Vi `vi1.22-0018` Ngày 9 tháng giêng năm Canh Thân niên hiệu Thiên Tư Gia Thụy 5 (1190) sư lâm bệnh, gọi tăng chúng đến đọc kệ rằng:

**1.23 0-1** p=0.747
- Vi `vi1.23-0074` Sĩ hữu anh hùng khóa đắc Y.

**1.25 3-1** p=0.425 (emb 0.72, mt 0.75, chrf 0.31, hv 0.00, len_abs 0.99)
- 漢 `zh1.25-0142` 草葉微細。
  - MT: Lá cỏ rất mịn.
- 漢 `zh1.25-0143` 彼所不與。
  - MT: Điều mà người ấy không cho.
- 漢 `zh1.25-0144` 我不當取。
  - MT: Tôi không nên lấy.
- Vi `vi1.25-0082` Bé mọn như lá cỏ, nếu người ta không cho thì mình cũng không nên lấy, huống gì là vật khác?

**1.27 1-1** p=0.682 (emb 0.63, mt 0.51, chrf 0.12, hv 0.00, len_abs 1.42)
- 漢 `zh1.27-0099` 我又甞謂曰。
  - MT: Ta cũng từng nói rằng.
- Vi `vi1.27-0051` Sư lại nói:

**1.29 4-1** p=0.895 (emb 0.74, mt 0.76, chrf 0.26, hv 0.46, len_abs 1.14)
- 漢 `zh1.29-0032` 所以三世諸佛。
  - MT: Vì vậy, chư Phật ba thế.
- 漢 `zh1.29-0033` 歷代祖師。
  - MT: Các bậc tổ sư qua các thời đại.
- 漢 `zh1.29-0034` 印受心傳。
  - MT: Truyền pháp bằng ấn ký và lời dạy.
- 漢 `zh1.29-0035` 亦如是說。
  - MT: Cũng nói như vậy.
- Vi `vi1.29-0019` Cho nên chư Phật Tam thế, chư Tổ các đời truyền thụ tâm ân đều như thuyết ấy.

**1.31 2-1** p=0.662 (emb 0.75, mt 0.89, chrf 0.44, hv 0.29, len_abs 1.06)
- 漢 `zh1.31-0039` 當知。
  - MT: Nên biết rằng.
- 漢 `zh1.31-0040` 無有少許心空無佛身。
  - MT: Không hề có chút trống rỗng nào trong tâm, cũng không có thân Phật.
- Vi `vi1.31-0029` Nên biết rằng nếu tâm trống không thì không một kẽ hở nào không phải là Phật thân.

**1.33 1-1** p=0.472 (emb 0.60, mt 0.56, chrf 0.03, hv 0.00, len_abs 1.79)
- 漢 `zh1.33-0029` 賊賊安用非人得其便。
  - MT: Kẻ trộm làm gì cần dùng đến kẻ vô nhân tính để mưu lợi cho mình.
- Vi `vi1.33-0019` Ai có phận người nấy.

**1.34 2-1** p=0.506 (emb 0.58, mt 0.58, chrf 0.12, hv 0.20, len_abs 0.29)
- 漢 `zh1.34-0061` 终成窮乏。
  - MT: Cuối cùng rơi vào cảnh nghèo khó.
- 漢 `zh1.34-0062` 於是遍逰叢林。
  - MT: Vì vậy, người ấy đi khắp các khu rừng.
- Vi `vi1.34-0011` Sư bèn đi vân du khắp chốn tùng lâm tìm thầy học đạo.

**1.37 1-1** p=0.022 (emb 0.40, mt 0.42, chrf 0.23, hv 0.00, len_abs 0.01)
- 漢 `zh1.37-0051` 亦天徳府華林郷。
  - MT: Cũng là Hóa Lâm hương, phủ Thiên Đức.
- Vi `vi1.37-0025` Thiền tông phương Nam hưng thịnh từ đó.

**1.40 5-1** p=0.496 (emb 0.65, mt 0.62, chrf 0.20, hv 0.20, len_abs 0.09)
- 漢 `zh1.40-0007` 将有退志。
  - MT: Sẽ nảy sinh ý định từ bỏ.
- 漢 `zh1.40-0008` 後聞禅衆通善。
  - MT: Sau đó nghe nói chúng tu thiền đều rất giỏi.
- 漢 `zh1.40-0009` 㑹下一語。
  - MT: Lời nói tiếp theo.
- 漢 `zh1.40-0010` 心地開豁。
  - MT: Tâm hồn thoáng đãng.
- 漢 `zh1.40-0011` 乃服事焉。
  - MT: Bèn phục vụ người ấy.
- Vi `vi1.40-0005` Sau nghe một lời thuyết pháp của thiền sư Thông Thiện ở chùa Thiền Chúng mà khai ngộ, bèn theo hầu Thông Thiện để được học hỏi.

**1.42 1-1** p=0.480 (emb 0.49, mt 0.58, chrf 0.00, hv 0.03, len_abs 1.34)
- 漢 `zh1.42-0020` 师由是長明深自悔咎。
  - MT: Vì thế, vị thầy ấy càng day dứt và hối hận sâu sắc.
- Vi `vi1.42-0008` Sau đó sư bị mù lòa cả hai mắt.

**1.47 1-1** p=0.868 (emb 0.58, mt 0.62, chrf 0.13, hv 0.15, len_abs 0.44)
- 漢 `zh1.47-0166` 并異日必寓胎官。
  - MT: Và rồi một ngày nào đó chắc chắn sẽ được bổ nhiệm làm quan phụ trách việc nuôi dưỡng thai nhi.
- Vi `vi1.47-0096` Ngày sau, xin đầu thai vào cung để đáp tạ ơn đức.

**1.47 5-1** p=0.790 (emb 0.69, mt 0.74, chrf 0.22, hv 0.21, len_abs 0.83)
- 漢 `zh1.47-0197` 吾夙因未了。
  - MT: Ta từ trước vẫn còn chuyện chưa giải quyết.
- 漢 `zh1.47-0198` 猶且復岀世間。
  - MT: Vẫn quay trở lại thế gian nữa.
- 漢 `zh1.47-0199` 暫為國王。
  - MT: Tạm thời làm vua.
- 漢 `zh1.47-0200` 及壽終時。
  - MT: Khi đến lúc qua đời.
- 漢 `zh1.47-0201` 又為三十二天太子。
  - MT: Lại là Thái tử ba mươi hai ngày.
- Vi `vi1.47-0112` Nhân duyên của ta chưa hết, còn phải thác sinh để tạm giữ ngôi vua, đến khi thọ chung sẽ được làm thiên tử ở cõi trời thứ ba mươi ba.

**1.48 0-1** p=0.186
- Vi `vi1.48-0021` Tử, người đời buồn rầu,

**1.51 5-1** p=0.711 (emb 0.66, mt 0.70, chrf 0.33, hv 0.31, len_abs 0.33)
- 漢 `zh1.51-0006` 神姿𤕤拔。
  - MT: Dáng vẻ oai nghiêm, xuất chúng.
- 漢 `zh1.51-0007` 梵唄清朗。
  - MT: Tiếng tụng Phạn trong trẻo.
- 漢 `zh1.51-0008` 常習摠持陀羅尼門。
  - MT: Thường tu tập việc trì tụng các môn chú.
- 漢 `zh1.51-0009` 背而讀誦。
  - MT: Đọc tụng mà quay lưng.
- 漢 `zh1.51-0010` 一字不遺。
  - MT: Không sót một chữ nào.
- Vi `vi1.51-0005` Ông thần thái tinh anh, sáng láng; tiếng nói trong vang, thường tụng niệm kinh Tống trì Đà La Ni, có thể đọc ngược từ đầu đến cuối không sót một chữ.

**1.52 2-1** p=0.358 (emb 0.39, mt 0.51, chrf 0.18, hv 0.15, len_abs 0.09)
- 漢 `zh1.52-0023` 師还故里耕焉。
  - MT: Thầy trở về quê cũ để cày cấy.
- 漢 `zh1.52-0024` 泉聞逹時李神宗方要花矢遺仰。
  - MT: Khi tin về nguồn nước đến, vua Lý Thần Tông đang muốn gửi tặng những mũi tên hoa.
- Vi `vi1.52-0014` Bấy giờ vua Lý Thần Tông vừa bị mắc bệnh lạ, tâm thần hoảng loạn, đau đớn kêu la như tiếng hổ gầm, rất đáng sợ.

**1.53 3-1** p=0.652 (emb 0.57, mt 0.59, chrf 0.27, hv 0.27, len_abs 0.22)
- 漢 `zh1.53-0053` 何如。
  - MT: Thế nào?
- 漢 `zh1.53-0054` 眼如擬開口。
  - MT: Mắt như sắp mở miệng.
- 漢 `zh1.53-0055` 師喝云。
  - MT: Thầy quát: “Vân!”
- Vi `vi1.53-0048` Tịnh Nhãn, Tịnh Như toan mở miệng trả lời, sư bèn quát:

**1.56 3-1** p=0.347 (emb 0.45, mt 0.65, chrf 0.31, hv 0.43, len_abs 0.64)
- 漢 `zh1.56-0001` 扶蘭曹頼山祝𫆅寺真空禅師僊逕扶董人。
  - MT: Phù Lan Tào Lại Sơn, chùa Chúc Tiên, vị thiền sư Trống Không, đã trực tiếp hướng dẫn người dân ở Phù Đồng.
- 漢 `zh1.56-0002` 姓王氏。
  - MT: Họ Vương.
- 漢 `zh1.56-0003` 諱海瞻。
  - MT: Tên khai sinh là Hải Chiêm.
- Vi `vi1.56-0004` Thiền sư người hương Phù Đổng, huyện Tiên Du, họ Vương, tên húy là Hải Thiền, xuất thân trong một gia đình vọng tộc.

**1.56 0-1** p=0.455
- Vi `vi1.56-0084` Ngậm ngùi rừng đạo đổ vầng thông.

**1.59 1-1** p=0.723 (emb 0.71, mt 0.80, chrf 0.24, hv 0.00, len_abs 0.40)
- 漢 `zh1.59-0020` 昼夜聞鍾開。
  - MT: Ngày đêm nghe tiếng chuông vang.
- Vi `vi1.59-0012` Sớm tối nghe chuông dần tỉnh ngộ,

**1.61 2-1** p=0.888 (emb 0.73, mt 0.75, chrf 0.29, hv 0.25, len_abs 1.53)
- 漢 `zh1.61-0079` 是罔不興。
  - MT: Điều gì cũng được phát triển.
- 漢 `zh1.61-0080` 反是罔不亡。
  - MT: Ngược lại thì chẳng gì không diệt vong.
- Vi `vi1.61-0032` Được như thế không thể không hưng thịnh, ngược lại không thể không suy vong.

<!-- notes: everything below this line is kept when the report is regenerated -->
