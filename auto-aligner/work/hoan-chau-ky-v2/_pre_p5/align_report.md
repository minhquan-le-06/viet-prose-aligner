# align report

Scorer tự giám sát, 2 vòng; potential bead null (0-1, 1-0) = -5.0. Chưa có gold nên posterior **chưa hiệu chỉnh**; mọi con số dưới đây là của mô hình, không phải độ đúng.

## Huấn luyện

| vòng | dương | âm |
|---|---|---|
| 1 | 1274 | 10721 |
| 2 | 1032 | 8576 |

Trọng số (đặc trưng đã chuẩn hoá): `len_d2` +2.63, `len_abs` -4.30, `emb` +0.72, `emb_m` +0.33, `mt` +0.65, `mt_m` +0.42, `chrf` -0.63, `chrf_m` +0.75, `hv` -0.35, `hv_m` +0.58, `hv_mass` +0.99, `ent_hit` +0.01, `ent_miss` -0.32, `num_hit` +0.07, `num_miss` -0.23, `cut_mid` -1.98, `a_gt1` +0.00, `b_lin` -2.82, `b_sq` +2.02, bias -4.00

Prior Hán-first cố định (cộng vào logit, đơn vị thô): `a_gt1` -3.00, `cut_mid` +1.50, `quote_agree` +2.00 — self-supervision không học được hai chi phí này (dương lấy từ chính đường MAP vốn ít cắt giữa câu).

## Kiểu bead (đường MAP)

Hàng = câu Hán (a) × vế Việt (b).

| kiểu | số | tỉ lệ | posterior TB |
|---|---|---|---|
| 1-2 | 691 | 30.3% | 0.944 |
| 1-1 | 639 | 28.0% | 0.966 |
| 1-3 | 422 | 18.5% | 0.916 |
| 1-4 | 224 | 9.8% | 0.902 |
| 1-5 | 128 | 5.6% | 0.892 |
| 1-6 | 54 | 2.4% | 0.885 |
| 1-0 | 36 | 1.6% | 0.819 |
| 1-7 | 28 | 1.2% | 0.835 |
| 1-8 | 21 | 0.9% | 0.797 |
| 1-9 | 12 | 0.5% | 0.790 |
| 0-1 | 10 | 0.4% | 0.683 |
| 1-12 | 8 | 0.4% | 0.830 |
| 1-11 | 5 | 0.2% | 0.707 |
| 1-10 | 3 | 0.1% | 0.859 |

## Tách thêm ở ；

Hàng có câu Hán chứa ； bên trong: 20; thử tách (1 câu Hán, ≥ 2 vế Việt): 20; nhận đề xuất `semi_split` (mọi bead con posterior ≥ 0.9 trên HMM cục bộ): **14**.

## Cắt giữa câu Việt

540/2245 hàng có Việt (24.1%) bắt đầu hoặc kết thúc giữa một câu Việt (ở dấu phẩy / chấm phẩy / hai chấm).

### 20 ví dụ (ngẫu nhiên, seed 0) — `|` = ranh giới vế, **đậm** = phần thuộc hàng

**1.2 1-2** p=0.984
- 漢 `zh1.2-0021` 是日，會選丁壯，得數百餘人，俱備器械，設屯所以防禦之。
  - MT: Vào ngày đó, người ta tuyển chọn những người trai khỏe mạnh, thu được hơn vài trăm người; tất cả đều được trang bị vũ khí, và người ta dựng các trại để phòng thủ.
- Vi: **Ngay ngày hôm ấy tổ chức tuyển dinh tráng,** | **được hơn vài trăm người có đầy đủ khí giới,** | lập đồn sở để phòng chống giặc.

**1.3 1-1** p=0.968
- 漢 `zh1.3-0091` 息。
  - MT: Dừng lại.
- Vi: Ngờ đầu tên gian thần Tứ Dương hầu Phạm Tử Nghi mưu lập Chính trung Hoàng vương để gây nội loạn, | hiện đang chiếm cứ vùng đất nằm giữa Ngự Thiên và Hoa Dương, | làm cho lòng người chao đảo, | **không thể sống yên.**

**1.3 1-2** p=0.930
- 漢 `zh1.3-0097` 及會，與謙王莫敬典，進攻弘王正中泗陽侯，范子議等事，不提。
  - MT: Khi gặp nhau, cùng với Vương Khiêm Mạc Kính Điển, tấn công Hồng Vương và Tứ Dương hầu; các vấn đề liên quan đến Phạm Tử Nghị không được đề cập.
- Vi: Nguyễn Kính đọc xong chiếu thư, | ngay ngày hôm ấy chỉnh đốn binh mã, | **thủy bộ cùng tiến phát theo hướng huyện Tân Hưng thuộc Sơn Nam để hội kiến cùng Khiêm Vương Mạc Kính Điển bàn việc tiến công Hoằng vương Chính trung Tứ Dương hầu Phạm Tử Nghi,** | **ở đây không đề cập tới nữa.**

**2.1 1-2** p=0.939
- 漢 `zh2.1-0056` 望見莫兵猥目，乃督水步鏖戰一場。
  - MT: Thấy bọn binh của Mạc nhìn một cách dâm đãng, liền chỉ huy quân đội chiến đấu ác liệt trên mặt nước.
- Vi: **Trông thấy quân Mạc đông nghịt,** | **Lai quận công bèn đốc thúc quân thủy bộ đánh thục mạng,** | tả xung hữu đột.

**2.1 1-2** p=0.925
- 漢 `zh2.1-0057` 左衝右突，勢不能出。
  - MT: Xông trái đâm phải, nhưng không thể thoát ra được.
- Vi: Trông thấy quân Mạc đông nghịt, | Lai quận công bèn đốc thúc quân thủy bộ đánh thục mạng, | **tả xung hữu đột.** | **Nhưng xem chừng không thoát nổi,** | Lai quận công cho các tướng dồn quân về một phía, | quyết tử chiến.

**2.1 1-1** p=1.000
- 漢 `zh2.1-0083` 賴公按兵分據其地，以防守之。
  - MT: Lại Công điều quân đóng giữ các vị trí ở đó để phòng thủ.
- Vi: Nguyễn Quyện nghe tin ba mặt giáp công, | liệu thế đất Quan Trung khó bề chốt giữ, | mà rút lui cũng không được, | bèn chuyển quân theo hướng thượng lưu, | **Lại An công bố trí binh lực giữ cứ điểm Quan Trung để phòng thủ.**

**2.4 1-1** p=0.988
- 漢 `zh2.4-0037` 後屬陽郡公阮有
  - MT: Sau đó phục vụ dưới quyền Dương Quận Công Nguyễn Có.
- Vi: **Sau lại hoạt động trong doanh lữ của Dương quận công Nguyễn Hữu Liêu,** | tuân thủ mọi hiệu lệnh và điều động của Liêu.

**3.1 1-1** p=0.767
- 漢 `zh3.1-0061` 是月上元丙子日，下令發卒平消京城。
  - MT: Vào ngày Bính Tý, tháng đầu tiên của tháng ấy, người ta ra lệnh điều quân đến san phẳng các bức tường thành ở kinh đô.
- Vi: **Ngày Bính Tý - Thượng Nguyên tháng đó,** | hạ lệnh cho quân lính san bằng lũy đất quanh kinh thành.

**3.1 1-2** p=0.986
- 漢 `zh3.1-0074` 却說莫朝於官軍西旋之後，君臣既得安寢。
  - MT: Còn nói về Mạc Triều, sau khi quân nhà vua rút về phía tây, vua tôi đều có thể yên giấc.
- Vi: **Lại nói đến triều Mạc sau khi quan quân nhà Lê quay về phía Tây,** | **vua tôi được yên nghỉ,** | nhân dân Đông Bắc cũng tạm thảnh thơi.

**3.2 1-1** p=0.968
- 漢 `zh3.2-0031` 又擒得莫太后，送歸京師。
  - MT: Lại bắt được Hoàng thái hậu Mạc, đưa về kinh đô.
- Vi: **Lại bắt được cả Mạc Thái hậu đưa về Kinh sư,** | đến Bồ Đề, | Mạc Thái hậu vì quá lo sợ mà chết.

**3.2 1-1** p=0.991
- 漢 `zh3.2-0140` 今當復寫本申奏朝廷，嚴查辨白。」
  - MT: Hiện nên viết bản tấu lại để trình lên triều đình, điều tra kỹ lưỡng và làm rõ sự việc.
- Vi: Vương Kiến Lập đáp: | “Việc này là do những người làm ở Thượng ty, | chứ nhà nước thì trăm công nghìn chuyện, | **làm sao có thể xem xét và làm cho rõ sự việc này”.**

**3.3 1-1** p=0.920
- 漢 `zh3.3-0033` 本在王心持一統，誰知世態却
  - MT: Vốn dĩ trong lòng vua mong muốn thống nhất mọi thứ, ai ngờ tình hình thế sự lại như vậy.
- Vi: **Vốn biết lòng vua mong nhất thống,** | Ai dè thế thái lại đa đoan.

**3.4 1-2** p=0.512
- 漢 `zh3.4-0054` 復用莫氏乾統年號牌林禁止，詔安城市。
  - MT: Lại sử dụng niên hiệu Kiến Thống của họ Mạc, ban lệnh cấm rừng cây, ổn định thành phố An.
- Vi: **Lại dùng niên hiệu Kiền Thống của họ Mạc để đề trên các biển gỗ cấm chỉ.** | **Chiêu an thành phố,** | mở yến tiệc để khoản dãi cấp dưới.

**4.1 1-4** p=0.991
- 漢 `zh4.1-0030` 忽聞向道者飛來告急，謂莫兵被甲陳船漫江塞野，掩襲三路，欲引官軍入依危地，以施截擊之謀焉。
  - MT: Bỗng nghe có kẻ đi đường bay đến báo tin khẩn cấp, nói rằng quân địch mặc giáp, xếp thuyền chắn khắp dòng sông và vùng đồng ruộng, tấn công từ ba hướng, muốn dụ quân chính quy vào vùng nguy hiểm để thực hiện kế hoạch phục kích.
- Vi: **Bỗng thấy người dẫn đường chạy đến cấp báo rằng:** | **“Quân Mạc đang bày binh thuyền đầy rầy,** | **định tập kích quân ta từ ba mặt.** | **Chúng muốn dồn quan quân vào thế nguy để thực hiện âm mưu cắt đường tiến của ta,** | Vinh quốc công được tin, | liền sai người cấp báo về Thăng Long.

**4.1 1-1** p=1.000
- 漢 `zh4.1-0093` 恰遇冬至節，誕辰。
  - MT: Đúng vào dịp Tết Đông chí, cũng là ngày sinh nhật.
- Vi: **Vừa gặp ngày sinh nhật của Vương đúng vào dịp Đông Chí,** | các quan văn võ liêu thuộc đều vào phủ đường làm lễ chúc thọ.

**4.2 1-1** p=0.975
- 漢 `zh4.2-0041` 揚武威勇功臣特進輔國上將軍錦衣衛都指揮使署衛事駙馬
  - MT: Tướng quân cấp cao phụ trách việc bảo vệ đất nước, người có công lớn trong việc khôi phục lại sức mạnh quân sự; người được phong chức chỉ huy toàn bộ lực lượng vệ binh hoàng gia.
- Vi: **Ông Dương Vũ uy dùng công thần Đặc tiến phụ quốc thượng tướng quân Cẩm y vệ Đô chỉ huy sứ Thị vệ sự Phò mã Đô úy Quảng Phú hầu Nguyễn tôn công là người lừng danh trong hàng tướng võ,** | sánh duyên cùng công chúa cao quý, | lòng từ bi vốn sẵn tính trời.

**4.3 1-1** p=0.999
- 漢 `zh4.3-0132` 謀同德功臣，都將節制各處水步諸營，兼總內外平章軍國重事，太尉清國公鄭梉，肖前德業，冠古英
  - MT: Những bậc công thần có công lớn trong việc xây dựng đức hạnh, sẽ phụ trách kiểm soát các đội quân ở khắp mọi nơi, đồng thời đảm nhận việc quản lý mọi vấn đề quan trọng liên quan đến quân sự và chính trị cả trong nước lẫn ngoài nước. Thái úy, Công tước Qing Quốc là Zheng Jin – người có công lao vượt trội, xứng đáng được coi là anh hùng vĩ đại nhất từ xưa đến nay.
- Vi: **Nay Hiệp mưu đồng đức công thần Độ tướng Tiết chế các xứ thủy bộ chư doanh kiêm Tổng nội ngoại Bình chương quân quốc trọng sự Thái úy Thanh quốc công Trịnh Tráng là bậc đức nghiệp như người trước,** | anh hùng vượt cổ nhân.

**4.4 1-3** p=0.786
- 漢 `zh4.4-0006` 清都王類癸亥年八月，有隨征、進發攻破僞春光，在株橋有功，朝廷簽議膺升都督同知職，榮封翊運
  - MT: Vào tháng Tám năm Quý Hợi, dưới triều vua Thanh Đô, có người đã theo quân tiến đánh và chiếm được thành Phù Xuân Quang; nhờ công lao ở Trụ Kiều, triều đình quyết định thăng chức cho người này lên làm Đô đốc đồng tri, đồng thời ban tặng danh hiệu Dực Vận.
- Vi: “Sắc cho Dương Vũ uy dũng công thần Đặc tiến Phụ quốc Thượng tướng quân Đô đốc phủ Tả Đô đốc thiêm sự Thắng quận công trụ quốc thượng trật Nguyễn Cảnh Hà đã đi theo Nguyên soái thống quốc chính Thanh Đô vương đánh giặc vào tháng 8 năm Quý Hợi, | **công phá ngụy Xuân Quang tại Châu Cầu có công,** | **triều đình bàn bạc,** | **đáng được thăng chức Đô đốc đồng tri,** | vinh phong mỹ tự Dực vận tán trị công thần, | nay cho làm Dương vũ uy dũng Dực vận tán trị công thần Đặc tiến Phụ quốc Thượng tướng quân Nam quân Đô đốc phủ Đô đốc đồng tri Thắng quận công trụ quốc thượng trật.

**4.4 1-3** p=0.502
- 漢 `zh4.4-0062` 於戲，正功稽於師六，朕既施於正始之時。
  - MT: Hỡi thần dân, công lao chính đáng được ghi nhận từ thầy tổ; trẫm đã ban thưởng ngay từ thời kỳ khởi đầu.
- Vi: **Ôi!** | **Chính công kê ở Sư lục,** | **trầm đã ở vào thời chính thủy rồi;** | tòng sự tiến ở Khôn tam. | khanh đang giúp nghiệp trung hưng đấy.

**4.4 1-5** p=0.825
- 漢 `zh4.4-0075` 令輟朝三日，頒賜古錢二千貫，差官將兵船十五隻，護送勝郡公靈輀回到義安南塘華林社江津。
  - MT: Ra lệnh tạm ngừng triều chính ba ngày, ban tặng hai nghìn quan tiền cổ, cử quan lại cùng mười lăm chiếc thuyền binh để hộ tống linh cữu Công tước Thắng Quận trở về Giang Tân, xã Hoa Lâm, Nham Điền, Ý An.
- Vi: Thanh vương nghe tin, | thương xót vô cùng, | **ra lệnh bãi chầu ba ngày,** | **ban cho hai ngàn quan tiền cổ,** | **sai quan đem mười lăm chiếc thuyền chiến đưa linh cữu Thắng quận công về bến sông xã Hoa Lâm,** | **huyện Nam Đường,** | **Nghệ An.**

## Posterior của bead trên đường MAP

2281 bead; ≥ 0.9: **79.4%**, ≥ 0.95: **71.9%**.

| khoảng | số | |
|---|---|---|
| [0.00, 0.10) | 0 |  |
| [0.10, 0.20) | 0 |  |
| [0.20, 0.30) | 2 |  |
| [0.30, 0.40) | 13 |  |
| [0.40, 0.50) | 41 | █ |
| [0.50, 0.60) | 56 | █ |
| [0.60, 0.70) | 85 | ██ |
| [0.70, 0.80) | 107 | ███ |
| [0.80, 0.90) | 166 | ████ |
| [0.90, 0.95) | 170 | ████ |
| [0.95, 0.99) | 399 | ██████████ |
| [0.99, 1.00] | 1242 | █████████████████████████████████ |

Đơn vị nằm trong bead ≥ 0.9: Hán 1808/2271 (79.6%), Việt 4311/5810 (74.2%).

## Theo tiết

| tiết | bead | ≥0.9 | null |
|---|---|---|---|
| 1.1 | 148 | 64.2% | 9 |
| 1.2 | 116 | 69.8% | 0 |
| 1.3 | 145 | 82.8% | 2 |
| 1.4 | 155 | 76.8% | 2 |
| 2.1 | 161 | 84.5% | 0 |
| 2.2 | 144 | 95.1% | 0 |
| 2.3 | 149 | 83.9% | 3 |
| 2.4 | 124 | 78.2% | 0 |
| 3.1 | 138 | 84.8% | 0 |
| 3.2 | 151 | 84.8% | 5 |
| 3.3 | 158 | 74.1% | 4 |
| 3.4 | 184 | 81.5% | 2 |
| 4.1 | 109 | 80.7% | 1 |
| 4.2 | 121 | 66.9% | 9 |
| 4.3 | 149 | 85.9% | 3 |
| 4.4 | 129 | 71.3% | 6 |

## Ablation (độ khớp với mô hình đầy đủ, thay cho gold)

| tín hiệu | bead ≥0.9 | F1 bead (khớp hẳn) | F1 liên kết đơn vị |
|---|---|---|---|
| len + shape | 43.2% | 0.741 | 0.875 |
| len + hv + shape | 68.1% | 0.902 | 0.962 |
| len + chrf + hv + shape | 75.5% | 0.933 | 0.979 |
| len + emb + mtemb + shape | 79.7% | 0.951 | 0.985 |
| len + emb + mtemb + chrf + hv + shape | 79.4% | 1.000 | 1.000 |

## 30 bead posterior < 0.9 (ngẫu nhiên, seed 0; tổng 470)

**1.1 1-3** p=0.842 (emb 0.64, mt 0.69, chrf 0.18, hv 0.17, len_abs 0.68)
- 漢 `zh1.1-0061` 足雖程途，眼迷風水，貴人之步，尚且寬遲，不覺始到花林。
  - MT: Dù đôi chân phải bước đi xa, nhưng ánh mắt lại say đắm cảnh sắc thiên nhiên. Ngay cả bước chân của người quý tộc cũng chậm rãi, nên họ không nhận ra rằng mình đã đến khu rừng hoa rồi.
- Vi `vi1.1-0178` Chân tay bước mà mắt vẫn say nhìn cảnh đẹp xung quanh.
- Vi `vi1.1-0179` Thủng tha thủng thỉnh,
- Vi `vi1.1-0180` bất giác đi đến Hoa Lâm,

**1.1 1-2** p=0.622 (emb 0.73, mt 0.80, chrf 0.34, hv 0.17, len_abs 0.90)
- 漢 `zh1.1-0132` 囑畢辭去。
  - MT: Dặn xong rồi từ biệt.
- Vi `vi1.1-0382` Dặn dò xong,
- Vi `vi1.1-0383` cụ già từ biệt ra đi.

**1.2 1-1** p=0.529 (emb 0.53, mt 0.79, chrf 0.55, hv 0.35, len_abs 0.68)
- 漢 `zh1.2-0049` 知賊帥乃東烈人，名繩弼，及大同人阮伯高輩也。
  - MT: Biết tướng giặc chính là người Đông Liệt, tên là Thằng Bật, cùng với Nguyễn Bá Cao người Đại Đồng.
- Vi `vi1.2-0117` biết đấy là bọn Thàng Bật người xã Đông Liệt và Nguyễn Bá Cao người xã Đại Đồng.

**1.3 1-1** p=0.670 (emb 0.70, mt 0.83, chrf 0.18, hv 0.29, len_abs 0.95)
- 漢 `zh1.3-0136` 驩等謝恩而出。
  - MT: Huan cùng mọi người cảm tạ ân huệ rồi ra về.
- Vi `vi1.3-0331` Bọn Hoan tạ ơn ra về.

**1.4 1-4** p=0.856 (emb 0.56, mt 0.77, chrf 0.25, hv 0.20, len_abs 0.37)
- 漢 `zh1.4-0065` 阮驩謝拜恩命，旋歸私第，間歇觀花，偶見夢熊之兆。
  - MT: Nguyễn Hoan cảm tạ ân mệnh, rồi về nhà riêng; thỉnh thoảng ngắm hoa, và có lần gặp điềm mộng hổ.
- Vi `vi1.4-0176` Nguyễn Hoan bái tạ ơn trên,
- Vi `vi1.4-0177` trở lại dinh riêng của mình.
- Vi `vi1.4-0178` Trong khi thơ thần ngắm hoa,
- Vi `vi1.4-0179` bỗng thấy điểm sinh con trai.

**1.4 1-2** p=0.889 (emb 0.66, mt 0.79, chrf 0.40, hv 0.32, len_abs 0.73)
- 漢 `zh1.4-0106` 却說鄭太師於丁卯年方有疾寢，亦乘轎出征，略定西南地界。
  - MT: Nói về Đại sư Trịnh, vào năm Đinh Mão ông mới bị ốm phải nằm viện, nhưng vẫn ngồi kiệu ra trận để chinh phục các vùng đất ở phía tây nam.
- Vi `vi1.4-0294` Lại nói Trịnh Thái sư năm Đinh Mão (1567) tuy đang có bệnh,
- Vi `vi1.4-0295` vẫn đi kiệu ra trận dẹp yên được vùng biên giới Tây Nam.

**1.4 1-3** p=0.837 (emb 0.72, mt 0.76, chrf 0.40, hv 0.62, len_abs 0.67)
- 漢 `zh1.4-0144` 九月，差少傅晉郡公鄭模、萊郡公潘公績將兵往救之。
  - MT: Tháng Chín, triệu Tả Phụ, Công chúa huyện Tấn là Trịnh Mô và Công chúa huyện Lai là Phan Công Tích dẫn quân đi cứu viện.
- Vi `vi1.4-0407` Tháng 9,
- Vi `vi1.4-0408` lại sai Thiếu phó Tấn quận công Trịnh Mô,
- Vi `vi1.4-0409` Lai quận công Phan Công Tích đem quân đến cứu.

**2.1 1-12** p=0.887 (emb 0.67, mt 0.77, chrf 0.51, hv 0.49, len_abs 1.43)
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

**2.3 1-6** p=0.838 (emb 0.75, mt 0.79, chrf 0.31, hv 0.48, len_abs 1.34)
- 漢 `zh2.3-0037` 黎朝順天應人，平吴復國，功德有在，内外皆臣，綱常已立矣。
  - MT: Nhà Lê tuân theo trời, đáp ứng lòng dân, dẹp yên nhà Ngô và khôi phục quốc gia; công đức của nhà vua rất lớn. Cả trong nước lẫn ngoài nước đều phục tùng, các nguyên tắc đạo đức đã được thiết lập.
- Vi `vi2.3-0087` Triều Lê trên thuận lòng trời,
- Vi `vi2.3-0088` dưới đáp lòng người,
- Vi `vi2.3-0089` bình Ngô phục quốc,
- Vi `vi2.3-0090` công đức vẫn còn đó;
- Vi `vi2.3-0091` trong triều ngoài nội ai ai cũng là bề tôi,
- Vi `vi2.3-0092` cương thường được tạo dựng.

**2.3 1-3** p=0.401 (emb 0.55, mt 0.66, chrf 0.23, hv 0.25, len_abs 0.02)
- 漢 `zh2.3-0139` 因具棺材衾歛，阮倦并將佐軍士，親送晉公靈柩至東津處。
  - MT: Vì đã chuẩn bị sẵn quan tài và vải liệm, Nguyễn Quyện cùng các sĩ binh phụ tá đã trực tiếp đưa linh cữu của Công Tấn đến nơi ở Đông Tân.
- Vi `vi2.3-0370` Chúa Mạc đồng ý.
- Vi `vi2.3-0371` Thạch quận công thân hành đưa linh cữu Tấn quận công đến bến Đông,
- Vi `vi2.3-0372` đặt ngay ngắn trên một chiếc thuyền chiến,

**2.4 1-1** p=0.608 (emb 0.72, mt 0.74, chrf 0.29, hv 0.55, len_abs 0.94)
- 漢 `zh2.4-0011` 地方將佐感激，咸會祭之。
  - MT: Các quan lại địa phương vô cùng biết ơn, đều tụ họp lại để tế lễ cho ngài.
- Vi `vi2.4-0041` Các tướng tá ở địa phương đều cảm kích,

**2.4 1-4** p=0.858 (emb 0.70, mt 0.68, chrf 0.16, hv 0.17, len_abs 1.22)
- 漢 `zh2.4-0058` 莫兵不意追之，伏兵四起，斬賊不可勝數。
  - MT: Đừng để quân địch kịp phản ứng, quân ẩn náu bốn phía bất ngờ xuất hiện, chém giết bọn cướp không sao đếm xuể.
- Vi `vi2.4-0157` Quân Mạc không biết đây là mưu kế,
- Vi `vi2.4-0158` cắm cổ đuổi theo.
- Vi `vi2.4-0159` Bỗng bốn bề phục binh nổi dậy,
- Vi `vi2.4-0160` giết không biết bao nhiêu là địch.

**3.1 1-9** p=0.883 (emb 0.61, mt 0.76, chrf 0.35, hv 0.20, len_abs 0.67)
- 漢 `zh3.1-0087` 一日，與阮氏在後園觀花翫賞，怎見階前有一人侍旁，紅粉輕施，翠蛾巧畫，服穿玄羅，露凝脂之玉争，鞋摇赤嘴，動舞掌之金蓮。
  - MT: Một ngày nọ, ông cùng bà Nguyễn Thị ngắm hoa chơi đùa trong vườn sau, bỗng thấy có một người đứng bên cạnh bậc thang: khuôn mặt trang điểm nhẹ nhàng, lông mày được vẽ tinh xảo, mặc áo lụa màu đen, làn da trắng mịn như ngọc, đôi giày màu đỏ rực rỡ, đôi bàn chân như hoa sen vàng lấp lánh.
- Vi `vi3.1-0196` Bỗng một hôm,
- Vi `vi3.1-0197` trong lúc cùng Nguyễn thị ngắm hoa ở vườn sau,
- Vi `vi3.1-0198` chúa Mạc thấy ngay trước thêm có một cô hầu lộng lẫy:
- Vi `vi3.1-0199` phấn hồng phớt thoa,
- Vi `vi3.1-0200` mày xanh khéo kẻ,
- Vi `vi3.1-0201` mặc áo lụa huyền,
- Vi `vi3.1-0202` để lộ nước da trắng tựa ngọc,
- Vi `vi3.1-0203` chân đi hài mũi đỏ,
- Vi `vi3.1-0204` tay động búp sen vàng.

**3.1 1-2** p=0.857 (emb 0.55, mt 0.56, chrf 0.31, hv 0.17, len_abs 1.07)
- 漢 `zh3.1-0113` 郎君既見其機，寧可事乎？
  - MT: Chàng đã nhìn thấy cơ hội ấy, sao lại chẳng nên nắm lấy?
- Vi `vi3.1-0261` Chàng đã sớm nhìn thấy cơ sự,
- Vi `vi3.1-0262` mà còn có thể tiếp tục thờ chúa Mạc hay sao?

**3.2 1-3** p=0.606 (emb 0.71, mt 0.72, chrf 0.31, hv 0.28, len_abs 0.76)
- 漢 `zh3.2-0067` 二十七日壬午，諸將獻俘於軍門。
  - MT: Ngày 27, mùa Hạ, các tướng dâng những kẻ bị bắt về trước cổng quân doanh.
- Vi `vi3.2-0153` Sai giải tất cả về doanh trại.
- Vi `vi3.2-0154` Ngày Nhâm Ngọ 27,
- Vi `vi3.2-0155` các tướng nộp tù binh trước cửa quân.

**3.2 1-4** p=0.775 (emb 0.66, mt 0.87, chrf 0.40, hv 0.53, len_abs 0.38)
- 漢 `zh3.2-0106` 正是：扁鵲家傳敦祖業，丹溪力展濟人間。
  - MT: Đúng là: Biển Thước kế thừa truyền thống gia đình để phụng sự tổ tiên, Đan Khê nỗ lực giúp đỡ mọi người trên thế gian.
- Vi `vi3.2-0226` Thật là:
- Vi `vi3.2-0227` Biển Thước gia truyền,
- Vi `vi3.2-0228` thừa nghiệp tổ;
- Vi `vi3.2-0229` Đan Khê rộng mở cứu nhân dân.

**3.2 1-3** p=0.480 (emb 0.66, mt 0.68, chrf 0.28, hv 0.00, len_abs 0.75)
- 漢 `zh3.2-0146` 其燕見言語堪是奇人。
  - MT: Người ấy nói năng thật đáng kinh ngạc, quả là một bậc kỳ nhân.
- Vi `vi3.2-0337` Qua cách cư xử,
- Vi `vi3.2-0338` nói năng,
- Vi `vi3.2-0339` có thể thấy đây là một bậc hiền tài”.

**3.3 1-1** p=0.724 (emb 0.51, mt 0.55, chrf 0.03, hv 0.00, len_abs 0.22)
- 漢 `zh3.3-0077` 潢即步履出迎。
  - MT: Hoàng lập tức bước ra chào đón.
- Vi `vi3.3-0199` Người gác cổng vào trình báo.

**3.3 1-3** p=0.794 (emb 0.66, mt 0.73, chrf 0.35, hv 0.14, len_abs 0.98)
- 漢 `zh3.3-0155` 窺見者咸云：國爾忘家隨意舉，機中先物有誰知。
  - MT: Những người nhìn thấy đều nói: Quốc gia này quên mất gia đình mà hành động tùy ý, trong kế hoạch ấy, ai có thể biết trước được điều gì sẽ xảy ra.
- Vi `vi3.3-0390` Những người nom thấy đều nói:
- Vi `vi3.3-0391` Vì nước quên nhà tùy ý chọn,
- Vi `vi3.3-0392` Cơ mưu sắp đặt có ai hay.

**4.1 1-2** p=0.507 (emb 0.62, mt 0.74, chrf 0.34, hv 0.20, len_abs 0.81)
- 漢 `zh4.1-0069` 景河令收繫寺內諸僧考問，果乘乾王正身，乃檻送京師解納。
  - MT: Cảnh Hà ra lệnh bắt giữ các nhà sư trong chùa để thẩm vấn; quả nhiên họ chính là những kẻ giả dạng thành hoàng tử Thiên, rồi bị nhốt lại và đưa về kinh đô để xử lý.
- Vi `vi4.1-0161` Cảnh Hà ra lệnh bắt trói tất cả sư sãi trong chùa mang tới tra hỏi,
- Vi `vi4.1-0162` quả nhiên tóm được đúng Kiến vương,

**4.2 1-0** p=0.721
- 漢 `zh4.2-0045` 其
  - MT: Đó là

**4.2 1-3** p=0.614 (emb 0.70, mt 0.77, chrf 0.27, hv 0.24, len_abs 1.12)
- 漢 `zh4.2-0047` 此尊公之功德蕩蕩滿圓，宜尊公之子孫振振蕃衍。
  - MT: Phước đức của vị thánh này vô cùng to lớn và trọn vẹn, nên con cháu của ngài cũng sẽ phát triển mạnh mẽ và thịnh vượng.
- Vi `vi4.2-0100` công đức của tôn ông thật dồi dào,
- Vi `vi4.2-0101` trọn vẹn.
- Vi `vi4.2-0102` Tôn ông xứng đáng có con cháu đông đúc,

**4.2 0-1** p=0.451
- Vi `vi4.2-0217` đồng thời gia phong cho là Hiệp mưu Dương Vũ uy dũng Dực vận tán trị công thần Đặc tiến Phụ quốc Thượng tướng quân Nam quốc Đô đốc phủ tả Đô đốc Thự phủ sự Tri Thái y viện chưởng viện sự Thiếu phó tả Tư không Thư quận công (sau lại phong thêm là Mặc tướng hồng đồ, tặng làm Thái bảo).

**4.2 1-2** p=0.777 (emb 0.59, mt 0.81, chrf 0.73, hv 0.66, len_abs 0.86)
- 漢 `zh4.2-0109` 迨癸亥年己未月，平安王感冒。
  - MT: Đến năm Quý Hợi, tháng Kỷ Mùi, Vương Bình An bị cảm lạnh.
- Vi `vi4.2-0262` Đến tháng Kỷ Mùi năm Quý Hợi (1623),
- Vi `vi4.2-0263` Bình An vương bị cảm.

**4.3 1-4** p=0.748 (emb 0.63, mt 0.83, chrf 0.45, hv 0.35, len_abs 0.43)
- 漢 `zh4.3-0090` 却說莫慶王敬寬僭擬於高平日久，以乾統既殖之後，遂即位，改元曰「隆泰」。
  - MT: Người ta nói rằng Vương Mạc Khánh Khoan đã tự xưng ngôi vua từ lâu dưới thời Cao Phong. Sau khi lực lượng của ông ngày càng mạnh lên, ông liền lên ngôi và đổi niên hiệu thành “Long Thái”.
- Vi `vi4.3-0229` Lại nói Mạc Khánh vương Kính Khoan tiếm giữ đất Cao Bằng đã lâu.
- Vi `vi4.3-0230` Sau khi Kiền Thống mất,
- Vi `vi4.3-0231` Kính Khoan liền lên ngôi,
- Vi `vi4.3-0232` đổi niên hiệu là Long Thái.

**4.3 1-6** p=0.849 (emb 0.68, mt 0.83, chrf 0.26, hv 0.36, len_abs 2.32)
- 漢 `zh4.3-0146` 是時，王復念文武百官勤義有功者，悉命類升無遺。
  - MT: Vào lúc đó, vua lại nhớ đến những quan lại văn võ nào siêng năng và có công lao, liền ra lệnh thăng chức cho tất cả họ mà không bỏ sót ai.
- Vi `vi4.3-0331` Lễ xong,
- Vi `vi4.3-0332` bấy giờ Vương lại nhớ tới những người mẫn cán,
- Vi `vi4.3-0333` tiết nghĩa,
- Vi `vi4.3-0334` có công lao trong số văn võ bá quan,
- Vi `vi4.3-0335` bèn sai phân loại thăng thưởng,
- Vi `vi4.3-0336` không để sót một người nào.

**4.4 1-2** p=0.877 (emb 0.71, mt 0.82, chrf 0.66, hv 0.24, len_abs 0.09)
- 漢 `zh4.4-0074` 清王聞之，哀矜酬甚。
  - MT: Vua nhà Thanh nghe tin, vô cùng thương xót và ban thưởng hậu hĩnh.
- Vi `vi4.4-0163` Thanh vương nghe tin,
- Vi `vi4.4-0164` thương xót vô cùng,

**4.4 1-5** p=0.825 (emb 0.68, mt 0.77, chrf 0.50, hv 0.36, len_abs 0.90)
- 漢 `zh4.4-0075` 令輟朝三日，頒賜古錢二千貫，差官將兵船十五隻，護送勝郡公靈輀回到義安南塘華林社江津。
  - MT: Ra lệnh tạm ngừng triều chính ba ngày, ban tặng hai nghìn quan tiền cổ, cử quan lại cùng mười lăm chiếc thuyền binh để hộ tống linh cữu Công tước Thắng Quận trở về Giang Tân, xã Hoa Lâm, Nham Điền, Ý An.
- Vi `vi4.4-0165` ra lệnh bãi chầu ba ngày,
- Vi `vi4.4-0166` ban cho hai ngàn quan tiền cổ,
- Vi `vi4.4-0167` sai quan đem mười lăm chiếc thuyền chiến đưa linh cữu Thắng quận công về bến sông xã Hoa Lâm,
- Vi `vi4.4-0168` huyện Nam Đường,
- Vi `vi4.4-0169` Nghệ An.

**4.4 1-2** p=0.867 (emb 0.55, mt 0.84, chrf 0.62, hv 0.84, len_abs 0.61)
- 漢 `zh4.4-0104` 玉軒嫁恩榮侯。
  - MT: Ngọc Hiên gả cho Hầu Ân Vinh.
- Vi `vi4.4-0205` Ngọc Hiên gả cho Ân Vinh hầu.
- Vi `vi4.4-0206` Ngọc Triều,

**4.4 1-4** p=0.812 (emb 0.50, mt 0.56, chrf 0.09, hv 0.15, len_abs 7.00)
- 漢 `zh4.4-0105` 玉朝嫁振郡公。
  - MT: Ngọc Triều gả cho Công chúa Chấn Quận.
- Vi `vi4.4-0207` Ngọc Tuế,
- Vi `vi4.4-0208` gả cho Hào Lương hầu,
- Vi `vi4.4-0209` Ngọc Giao gả cho người trong bản xã).
- Vi `vi4.4-0210` Con nuôi là Lê Duy Đệ (có bản chép Duy Phất) và Nguyễn Cảnh Đang.

<!-- notes: everything below this line is kept when the report is regenerated -->
