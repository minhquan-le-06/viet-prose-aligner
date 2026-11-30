# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 1017 | 7387 |
| 2 | 842 | 5982 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` -2.90, `len_abs` -2.95, `emb` -0.54, `emb_m` +2.08, `mt` +1.04, `mt_m` +0.31, `chrf` +0.74, `chrf_m` -0.20, `hv` -1.14, `hv_m` +1.29, `hv_mass` +1.34, `ent_hit` +0.33, `ent_miss` -0.72, `num_hit` +0.21, `num_miss` -0.65, `cut_mid` -0.35, `a_gt1` -0.37, `t11` +1.05, `t12` -0.55, `t13` -0.18, `t14` -0.56, `t15` -0.10, `t16` -0.00, `t17` -0.00, `t18` +0.00, `t19` +0.00, `t110` +0.00, `t111` +0.00, `t112` +0.00, `t113` +0.00, `t114` +0.00, `t115` +0.00, `t116` +0.00, `t21` -0.10, `t22` -1.05, `t23` -0.40, `t24` -0.00, `t25` -0.00, `t26` +0.00, `t27` +0.00, `t28` +0.00, `t29` +0.00, `t210` +0.00, `t211` +0.00, `t212` +0.00, `t213` +0.00, `t214` +0.00, `t215` +0.00, `t216` +0.00, `t31` -0.01, `t32` -0.07, `t33` +0.45, `t34` -0.11, `t35` +0.00, `t36` +0.00, `t37` +0.00, `t38` +0.00, `t39` +0.00, `t310` +0.00, `t311` +0.00, `t312` +0.00, `t313` +0.00, `t314` +0.00, `t315` +0.00, `t316` +0.00, bias -6.61

Prior Hán-first cố định (cộng vào logit, đơn vị thô): `a_gt1` -1.00, `cut_mid` +1.50 — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).

## Kiểu bead (đường MAP)

Hàng = câu Hán (a) × vế Việt (b).

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-1 | 1758 | 74.7% | 0.961 |
| 1-2 | 214 | 9.1% | 0.828 |
| 2-1 | 119 | 5.1% | 0.910 |
| 3-3 | 81 | 3.4% | 0.727 |
| 1-3 | 54 | 2.3% | 0.818 |
| 1-0 | 35 | 1.5% | 0.806 |
| 0-1 | 32 | 1.4% | 0.675 |
| 3-1 | 29 | 1.2% | 0.949 |
| 2-4 | 13 | 0.6% | 0.623 |
| 3-2 | 8 | 0.3% | 0.826 |
| 2-6 | 3 | 0.1% | 0.639 |
| 2-5 | 2 | 0.1% | 0.619 |
| 3-5 | 2 | 0.1% | 0.606 |
| 1-5 | 1 | 0.0% | 0.684 |
| 1-6 | 1 | 0.0% | 0.995 |
| 2-7 | 1 | 0.0% | 0.926 |

## Tách thêm ở ；

Hàng có câu Hán chứa ； bên trong: 0; thử tách (1 câu Hán, ≥ 2 vế Việt): 0; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): **0**.

## Đảo thứ tự (swap) và Việt thừa (đề xuất 5)

Liên kết phi đơn điệu tách khỏi DP: **0** (hàng 1-0 của câu Hán + hàng 0-1 của vế Việt, `tag: swap`). Vùng 校勘記 "bản Việt dài hơn": 0; hàng 0-1 gắn `vi_extra`: 0.


## Cắt giữa câu Việt

1983/2318 hàng có Việt (85.5%) bắt đầu hoặc kết thúc giữa một câu Việt (ở dấu phẩy / chấm phẩy / hai chấm).

### 20 ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng

**1.11 1-1** p=0.998
- 漢 `zh1.11-0007` 無破者名爲外道。
  - MT: Kẻ không phá vỡ được gọi là kẻ ngoại đạo.
- Vi: Cho nên nói rằng: | kẻ hiểu rõ được điều đó được tên là Tì Khưu, | **kẻ không hiểu rõ được điều đó gọi là ngoại đạo.**

**1.13 1-1** p=1.000
- 漢 `zh1.13-0027` 秪因行則縱步。
  - MT: Chỉ vì khi đi nên mới bước tự tại.
- Vi: **Chỉ vì đi thì thả bước,** | đứng thì sinh mệt, | nằm thì mờ tối mà yên tĩnh.

**1.16 1-1** p=1.000
- 漢 `zh1.16-0048` 到這裏也不得放過一著。
  - MT: Đến đây cũng không thể bỏ lỡ một nước đi.
- Vi: **Đến nơi ấy cũng không được bỏ qua một nước,** | vì học ngược thì khác chi liếc trông vách núi, | càng khó tiến chân.

**1.16 1-1** p=0.907
- 漢 `zh1.16-0112` 久作麽生道。
  - MT: Lâu nay sống trên con đường ấy.
- Vi: Chỉ một con đường hướng lên này, | **xưa nay nói thế nào?**

**1.18 1-1** p=1.000
- 漢 `zh1.18-0009` 不須船子與浮囊。
  - MT: Không cần thuyền nhân và bóng nổi.
- Vi: Cao bước dạo chơi ngoài khoảng cách, | **Không cần thuyền mảng với phao bè.**

**1.18 2-1** p=0.934
- 漢 `zh1.18-0048` 擧劍賓國王秉劍。
  - MT: Rút kiếm, vua Bân cầm kiếm.
- 漢 `zh1.18-0049` 謂二十四祖尊者云。
  - MT: Người ta nói về bậc Tổ thứ hai mươi tư.
- Vi: **Nêu: Vua nước Kê Tân cầm kiếm hỏi vị tổ thứ hai mươi bốn rằng:** | Sư đã chứng được ngũ uẩn là không chưa?

**1.18 1-1** p=0.732
- 漢 `zh1.18-0219` 我在靑州作一領布衫重七斤。
  - MT: Tôi ở Thanh Châu may một chiếc áo vải nặng bảy cân.
- Vi: Nêu: Triệu Châu nói: | **khi ở Thanh Châu ta làm một chiếc áo vải nặng bảy cân.**

**1.18 1-1** p=0.960
- 漢 `zh1.18-0241` 這語都來未是全。
  - MT: Những lời này chưa phải là toàn bộ.
- Vi: Xứ Phật, | có không, | đều tránh cả, | **Xét ra lời dạy vẫn chưa tuyền,** | Sau cùng dù có dơ hoa giảng, | Nửa bước không lùi, | tới Tây thiên.

**1.18 1-1** p=0.895
- 漢 `zh1.18-0323` 半雙跛鼈。
  - MT: Nửa đôi rùa què.
- Vi: Một con rùa mù, | **Nửa đôi ba ba cụt.**

**1.19 1-1** p=0.999
- 漢 `zh1.19-0056` 朕以是事載之于懷。
  - MT: Bệ hạ ghi nhớ chuyện này trong lòng.
- Vi: **Trẫm lấy điều đó ghi nhớ trong lòng,** | thương cảm ngổn ngang, | quên ăn mất ngủ.

**1.2 1-1** p=0.997
- 漢 `zh1.2-0085` 心生暗鬼。
  - MT: Trong lòng nảy sinh những ý nghĩ xấu xa.
- Vi: **Lòng sinh những tên quỷ ám,** | mắt nảy bao đóa hoa không.

**2.20 1-2** p=0.998
- 漢 `zh2.20-0008` 一老來愚與智。
  - MT: Tuổi già, kẻ ngu và người khôn.
- Vi: **Tuổi già đến,** | **nào kể gì khôn dại,** | Việc chết thì xưa cũng như nay.

**2.24 1-1** p=1.000
- 漢 `zh2.24-0024` 上床難保下床。
  - MT: Lên giường khó đảm bảo xuống giường được.
- Vi: **Lên ghế chắc đâu xuống ghế;** | đêm nay há biết đêm sau.

**2.28 1-1** p=1.000
- 漢 `zh2.28-0009` 天地生成。
  - MT: Trời đất được tạo thành.
- Vi: Hương này, | âm dương kết tụ; | **trời đất sinh thành.**

**2.29 1-1** p=0.984
- 漢 `zh2.29-0020` 蝴蝶夢甘。
  - MT: Giấc mơ bướm ngọt ngào.
- Vi: Tiếng tử quy da diết; | **giấc hồ điệp say sưa.**

**2.31 1-1** p=0.999
- 漢 `zh2.31-0009` 八願取目亦為親。
  - MT: Tám nguyện lấy mắt cũng làm thân.
- Vi: Bảy nguyền có người xin đầu cho ngay không tiếc, | **Tám nguyền dù có người khoét mắt mình vẫn thân ái.**

**2.31 1-1** p=0.999
- 漢 `zh2.31-0012` 十一願生生無著愛。
  - MT: Thập nhất nguyện: Sinh sinh vô trụ ái.
- Vi: **Mười một nguyền đời đời không vướng vào yêu thương,** | Mười hai nguyền kiếp kiếp xa lánh cõi trần ồn ào.

**2.34 1-2** p=0.586
- 漢 `zh2.34-0035` 若能快下承當。
  - MT: Nếu có thể nhanh chóng gánh vác.
- Vi: **Nếu biết nhanh lấy,** | **chóng theo,** | sẽ được hiện trước mắt.

**2.37 1-1** p=1.000
- 漢 `zh2.37-0004` 猶貪北首眠甜黑。
  - MT: Vẫn tham muốn ngủ yên trong giấc mộng đen ở phương Bắc.
- Vi: **Còn ham quay đầu về Bắc ngủ say mềm,** | Phó mặc phương Đông mặt trời đã mọc đỏ.

**2.37 1-1** p=1.000
- 漢 `zh2.37-0009` 他日那逢黄面公。
  - MT: Ngày nào đó gặp được ông mặt vàng.
- Vi: Sớm nay nếu không chăm chỉ hành đạo, | **Ngày khác sao gặp được Hoàng diện công.**

## Posterior của bead trên đường MAP

2353 bead; ≥ 0.9: **78.4%**, ≥ 0.95: **72.5%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 0 |  |
| [0.10, 0.20) | 0 |  |
| [0.20, 0.30) | 2 |  |
| [0.30, 0.40) | 23 | █ |
| [0.40, 0.50) | 37 | █ |
| [0.50, 0.60) | 83 | ██ |
| [0.60, 0.70) | 86 | ██ |
| [0.70, 0.80) | 129 | ███ |
| [0.80, 0.90) | 148 | ████ |
| [0.90, 0.95) | 140 | ████ |
| [0.95, 0.99) | 315 | ████████ |
| [0.99, 1.00] | 1390 | ███████████████████████████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 2038/2699 (75.5%), Việt 2061/2895 (71.2%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 1.1 | 22 | 77.3% | 2 |
| 1.2 | 133 | 70.7% | 11 |
| 1.3 | 115 | 66.1% | 1 |
| 1.4 | 181 | 87.8% | 0 |
| 1.5 | 33 | 93.9% | 1 |
| 1.6 | 29 | 79.3% | 1 |
| 1.7 | 25 | 80.0% | 1 |
| 1.8 | 26 | 80.8% | 1 |
| 1.9 | 32 | 90.6% | 1 |
| 1.10 | 39 | 84.6% | 1 |
| 1.11 | 31 | 83.9% | 1 |
| 1.12 | 78 | 92.3% | 2 |
| 1.13 | 51 | 88.2% | 0 |
| 1.14 | 37 | 67.6% | 0 |
| 1.15 | 23 | 87.0% | 0 |
| 1.16 | 112 | 83.9% | 1 |
| 1.17 | 46 | 52.2% | 2 |
| 1.18 | 391 | 65.5% | 5 |
| 1.19 | 79 | 91.1% | 2 |
| 2.1 | 6 | 66.7% | 0 |
| 2.2 | 16 | 75.0% | 1 |
| 2.3 | 5 | 100.0% | 0 |
| 2.4 | 4 | 50.0% | 0 |
| 2.5 | 38 | 81.6% | 1 |
| 2.6 | 56 | 85.7% | 2 |
| 2.7 | 6 | 100.0% | 1 |
| 2.8 | 4 | 100.0% | 0 |
| 2.9 | 5 | 100.0% | 1 |
| 2.10 | 14 | 64.3% | 1 |
| 2.11 | 9 | 100.0% | 0 |
| 2.12 | 54 | 75.9% | 0 |
| 2.13 | 36 | 72.2% | 3 |
| 2.14 | 12 | 66.7% | 2 |
| 2.15 | 9 | 55.6% | 0 |
| 2.16 | 22 | 86.4% | 1 |
| 2.17 | 31 | 80.6% | 0 |
| 2.18 | 45 | 77.8% | 2 |
| 2.19 | 10 | 100.0% | 0 |
| 2.20 | 13 | 92.3% | 0 |
| 2.21 | 9 | 55.6% | 0 |
| 2.22 | 9 | 100.0% | 0 |
| 2.23 | 20 | 70.0% | 0 |
| 2.24 | 27 | 77.8% | 2 |
| 2.25 | 71 | 78.9% | 2 |
| 2.26 | 13 | 84.6% | 1 |
| 2.27 | 11 | 100.0% | 2 |
| 2.28 | 21 | 100.0% | 0 |
| 2.29 | 38 | 86.8% | 0 |
| 2.30 | 73 | 82.2% | 6 |
| 2.31 | 11 | 72.7% | 1 |
| 2.32 | 12 | 50.0% | 2 |
| 2.33 | 20 | 70.0% | 0 |
| 2.34 | 32 | 71.9% | 0 |
| 2.35 | 85 | 92.9% | 2 |
| 2.36 | 14 | 85.7% | 1 |
| 2.37 | 9 | 100.0% | 0 |

## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)

| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |
|---|---|---|---|
| len + shape | 27.9% | 0.593 | 0.658 |
| len + hv + shape | 75.5% | 0.848 | 0.869 |
| len + chrf + hv + shape | 79.0% | 0.895 | 0.909 |
| len + emb + mtemb + shape | 78.2% | 0.919 | 0.932 |
| len + emb + mtemb + chrf + hv + shape | 78.4% | 1.000 | 1.000 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 508)

**1.2 1-2** p=0.785 (emb 0.58, mt 0.70, chrf 0.24, hv 0.15, len_abs 0.19)
- 漢 `zh1.2-0063` 狂蝶流鶯葉下枝頭徒向老。
  - MT: Bướm điên bay lượn dưới lá, chim hót vô ích trên cành, chỉ biết chờ đợi thời gian trôi qua.
- Vi `vi1.2-0072` bướm nhộn oanh bay,
- Vi `vi1.2-0073` luống già cỗi ở đầu cành dưới lá.

**1.3 1-1** p=0.699 (emb 0.61, mt 0.67, chrf 0.29, hv 0.00, len_abs 0.87)
- 漢 `zh1.3-0036` 反向箇中著愛。
  - MT: Yêu thương nảy sinh ngược lại trong ấy.
- Vi `vi1.3-0041` lại còn chứa lòng yêu thương đắm đuối.

**1.3 1-2** p=0.781 (emb 0.56, mt 0.74, chrf 0.15, hv 0.00, len_abs 0.01)
- 漢 `zh1.3-0088` 樵牧踏穿成蹊徑。
  - MT: Người chặt củi và chăn thú đã đi nhiều lần nên tạo thành con đường.
- Vi `vi1.3-0115` chăn trâu hái củi,
- Vi `vi1.3-0116` dẫm sạt lối mòn.

**1.6 1-1** p=0.899 (emb 0.70, mt 0.73, chrf 0.32, hv 0.21, len_abs 0.86)
- 漢 `zh1.6-0026` 鑿壁穿墻意不休。
  - MT: Cố tình đục tường phá vách, không ngừng nghỉ.
- Vi `vi1.6-0031` Ý định đào tường khoét vách không bao giờ thôi,

**1.10 2-1** p=0.800 (emb 0.64, mt 0.68, chrf 0.21, hv 0.18, len_abs 0.21)
- 漢 `zh1.10-0019` 故以此種善伏道。
  - MT: Vì thế, hãy theo con đường thiện lành này.
- 漢 `zh1.10-0020` 謂初中後善。
  - MT: Gọi là thiện sau khi đã loại bỏ những ô uế sơ khai.
- Vi `vi1.10-0017` Cho nên đem các loại điều thiện này mà cúi theo đạo thì gọi là giai đoạn đầu,

**1.11 1-0** p=0.648
- 漢 `zh1.11-0002` 夫淨戒者。
  - MT: Người giữ giới thanh tịnh.

**1.13 1-1** p=0.879 (emb 0.62, mt 0.73, chrf 0.26, hv 0.00, len_abs 0.65)
- 漢 `zh1.13-0012` 端坐六三。
  - MT: Ngồi thẳng, sáu ba.
- Vi `vi1.13-0008` ngồi ngay ngắn trong sáu năm,

**1.14 1-1** p=0.478 (emb 0.59, mt 0.71, chrf 0.25, hv 0.16, len_abs 0.46)
- 漢 `zh1.14-0034` 若心既定而反生邪解。
  - MT: Nếu tâm đã quyết định mà lại nảy sinh những hiểu lầm sai lạc.
- Vi `vi1.14-0023` lại nảy sinh kiến giải không ngay thẳng,

**1.17 1-1** p=0.742 (emb 0.40, mt 0.70, chrf 0.00, hv 0.00, len_abs 0.28)
- 漢 `zh1.17-0007` 帝云。
  - MT: Đế nói:
- Vi `vi1.17-0006` Vua đáp:

**1.17 1-2** p=0.653 (emb 0.71, mt 0.61, chrf 0.14, hv 0.38, len_abs 0.33)
- 漢 `zh1.17-0033` 劍爲不平開寶匣。
  - MT: Kiếm là công cụ dùng để mở chiếc hộp chứa bảo vật trong lúc thế giới còn đầy bất công.
- Vi `vi1.17-0040` Bởi bất bình,
- Vi `vi1.17-0041` kiếm rời hộp báu,

**1.18 1-1** p=0.779 (emb 0.60, mt 0.89, chrf 0.49, hv 0.15, len_abs 0.44)
- 漢 `zh1.18-0021` 迦葉破顔微笑。
  - MT: Ca Diếp mỉm cười rạng rỡ.
- Vi `vi1.18-0026` Ca Diếp nét mặt rạng rỡ,

**1.18 2-4** p=0.844 (emb 0.54, mt 0.65, chrf 0.15, hv 0.09, len_abs 0.05)
- 漢 `zh1.18-0071` 拈著眼看休瞌睡。
  - MT: Cầm hoa nhìn lên, đừng ngủ gật.
- 漢 `zh1.18-0072` 頌鵬摶一奮到南溟。
  - MT: Ca ngợi Phượng bay vút tới Nam Minh.
- Vi `vi1.18-0083` Niệm:
- Vi `vi1.18-0084` Mở mắt nhìn,
- Vi `vi1.18-0085` thôi ngủ gật Tụng:
- Vi `vi1.18-0086` Chim bằng vỗ cánh vượt muôn trùng,

**1.18 1-2** p=0.605 (emb 0.64, mt 0.79, chrf 0.35, hv 0.13, len_abs 0.09)
- 漢 `zh1.18-0191` 拈彈雀失珠。
  - MT: Nhặt đạn, chim sẻ mất hạt ngọc.
- Vi `vi1.18-0241` Niệm:
- Vi `vi1.18-0242` Bắn sẻ mất hạt châu,

**1.18 1-1** p=0.883 (emb 0.60, mt 0.70, chrf 0.21, hv 0.82, len_abs 0.05)
- 漢 `zh1.18-0198` 五臺山勘破婆子。
  - MT: Núi Ngũ Đài, soi rõ bản chất của người phụ nữ ấy.
- Vi `vi1.18-0254` đã khám phá ra bà già ở Ngũ Đài Sơn.

**1.18 1-2** p=0.422 (emb 0.62, mt 0.72, chrf 0.42, hv 0.11, len_abs 0.34)
- 漢 `zh1.18-0238` 拈水到渠成。
  - MT: Nhặt nước để dòng chảy tự thành.
- Vi `vi1.18-0309` Niệm:
- Vi `vi1.18-0310` Nước chảy thành ngòi,

**1.18 3-3** p=0.539 (emb 0.67, mt 0.65, chrf 0.11, hv 0.07, len_abs 0.34)
- 漢 `zh1.18-0245` 卽背。
  - MT: Ngay lập tức quay lưng.
- 漢 `zh1.18-0246` 且喚作什麼。
  - MT: Vậy gọi là gì đây.
- 漢 `zh1.18-0247` 拈勿動著。
  - MT: Cầm lấy mà đừng di chuyển.
- Vi `vi1.18-0323` Thế thì gọi là cái gì.
- Vi `vi1.18-0324` Niệm:
- Vi `vi1.18-0325` Không được động đậy,

**1.18 1-2** p=0.431 (emb 0.69, mt 0.78, chrf 0.34, hv 0.12, len_abs 0.37)
- 漢 `zh1.18-0348` 猶在途中萬里程。
  - MT: Vẫn còn trên đường, hàng vạn dặm.
- Vi `vi1.18-0445` Vạn dặm đường xa,
- Vi `vi1.18-0446` mới nửa vời.

**1.18 1-2** p=0.701 (emb 0.62, mt 0.62, chrf 0.19, hv 0.20, len_abs 0.02)
- 漢 `zh1.18-0391` 頌縱儞明明悟了人。
  - MT: Tán dương người ấy đã sáng suốt hiểu rõ con người.
- Vi `vi1.18-0495` Tụng:
- Vi `vi1.18-0496` Ví thử lòng người bừng giác ngộ,

**2.12 1-2** p=0.827 (emb 0.72, mt 0.80, chrf 0.27, hv 0.00, len_abs 0.16)
- 漢 `zh2.12-0027` 竊聞鄰鷄報午。
  - MT: Nghe nói tiếng gà hàng xóm báo giờ trưa.
- Vi `vi2.12-0032` Trộm nghe,
- Vi `vi2.12-0033` gà xóm gáy trưa,

**2.13 2-1** p=0.642 (emb 0.64, mt 0.63, chrf 0.14, hv 0.11, len_abs 0.35)
- 漢 `zh2.13-0005` 自從無始無量劫來。
  - MT: Kể từ vô số kiếp vô thủy.
- 漢 `zh2.13-0006` 失却本心。
  - MT: Mất đi tâm chân thật.
- Vi `vi2.13-0003` bọn chúng tôi từ bao kiếp tới nay bỏ mất gốc tâm;

**2.15 1-1** p=0.839 (emb 0.58, mt 0.67, chrf 0.13, hv 0.09, len_abs 0.23)
- 漢 `zh2.15-0003` 回頭曦馭又當離。
  - MT: Quay đầu, ánh bình minh lại khiến phải rời đi.
- Vi `vi2.15-0003` Ngoảnh đầu mặt trời lại đã đứng bóng

**2.17 1-2** p=0.862 (emb 0.57, mt 0.41, chrf 0.10, hv 0.00, len_abs 0.42)
- 漢 `zh2.17-0007` 竊聞丹霞冠嶺。
  - MT: Nghe nói núi Đan Hà rất hùng vĩ.
- Vi `vi2.17-0007` Trộm nghe:
- Vi `vi2.17-0008` ráng đỏ phủ đầu non;

**2.20 1-2** p=0.755 (emb 0.66, mt 0.71, chrf 0.15, hv 0.36, len_abs 0.81)
- 漢 `zh2.20-0002` 景逼西山暮。
  - MT: Cảnh vật bên Tây Sơn dần chìm vào hoàng hôn.
- Vi `vi2.20-0002` Cảnh gần về chiều,
- Vi `vi2.20-0003` mặt trời khuất non tây,

**2.23 1-1** p=0.833 (emb 0.62, mt 0.56, chrf 0.15, hv 0.00, len_abs 0.00)
- 漢 `zh2.23-0020` 一縷氣通。
  - MT: Một dải khí thông suốt.
- Vi `vi2.23-0020` một sơi buông xông,

**2.25 1-1** p=0.796 (emb 0.55, mt 0.57, chrf 0.11, hv 0.15, len_abs 0.69)
- 漢 `zh2.25-0065` 喧呶佛念。
  - MT: Tiếng ồn ào khi tụng kinh Phật.
- Vi `vi2.25-0061` ba hoa trước Phật điện.

**2.26 1-0** p=0.856
- 漢 `zh2.26-0002` 再跪拈香。
  - MT: Quỳ xuống lấy hương nữa.

**2.30 1-0** p=0.527
- 漢 `zh2.30-0004` 志心懺悔。
  - MT: Hết lòng ăn năn.

**2.30 1-1** p=0.668 (emb 0.47, mt 0.48, chrf 0.00, hv 0.21, len_abs 0.66)
- 漢 `zh2.30-0030` 以行厭禱。
  - MT: Dùng hành động thay cho lời cầu nguyện.
- Vi `vi2.30-0029` đem về yểm đảo;

**2.34 1-1** p=0.897 (emb 0.66, mt 0.80, chrf 0.34, hv 0.00, len_abs 0.61)
- 漢 `zh2.34-0028` 由於昏散二字。
  - MT: Do hai chữ mê loạn.
- Vi `vi2.34-0032` chỉ bởi u mê hai chữ.

**2.34 3-3** p=0.511 (emb 0.71, mt 0.71, chrf 0.28, hv 0.12, len_abs 0.04)
- 漢 `zh2.34-0029` 為再直開一線道。
  - MT: Để mở thêm một con đường thẳng.
- 漢 `zh2.34-0030` 將來啻與作家看。
  - MT: Tương lai chỉ đáng xem như của một nhà văn mà thôi.
- 漢 `zh2.34-0031` 當知人命難常。
  - MT: Cần biết rằng mạng người khó mà vững bền.
- Vi `vi2.34-0033` Vì người mở một con đường,
- Vi `vi2.34-0034` để lại người sau xem xét.
- Vi `vi2.34-0035` Nêu hay nhân mệnh chẳng trường tồn,

<!-- notes: everything below this line is kept when the report is regenerated -->
