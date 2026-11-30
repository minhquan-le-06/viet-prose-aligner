# triage report

τ_auto = 0.9 (chưa hiệu chỉnh trên gold). LLM: `vllm:Qwen/Qwen3-14B-AWQ`.
Vùng bất định: 176, trả lời LLM dùng được: 176 (176 đúng luật ngay, 0 phải sửa, 0 giá trị/nhóm bị sửa hoặc bỏ; 0 trả lời đọc được nhưng không có đường trên lưới của vùng). LLM đổi cách nhóm: 147.

Prompt vùng: câu Hán H1..Hn (kèm MT) và đoạn Việt chia vế `[1]..[m]`; LLM trả số vế cuối của mỗi câu Hán (`{"ends": [...], "labels": [...]}`). Sửa: kẹp vào 0..m, cắt/bù cho đủ n số, số giảm thì nâng bằng số trước. Vùng không dùng được giữ bead MAP với trạng thái theo luật thường. Nhóm của LLM vẫn phải qua judge `ok` và (trùng MAP hoặc `p_llm` ≥ τ) mới thành `llm`.

## Trạng thái

| status | bead | đv Hán | đv Việt |
|---|---|---|---|
| auto | 1101 (43.6%) | 1196 | 1205 |
| llm | 295 (11.7%) | 303 | 356 |
| human | 1132 (44.8%) | 1200 | 1334 |

## Judge trên bead posterior ≥ 0.9

417/1680 (24.8%) bị judge chấm khác `ok`: OMISSION 345, MISSING 42, ADDITION 30

Nhãn judge trên toàn bộ bead: ok 1842, OMISSION 532, ADDITION 101, MISSING 53

### 10 ví dụ posterior cao nhưng judge không ok

- **1.1 1-1** p=1.000 ADDITION: Bản Việt thêm 'mọi loài' và 'cánh' không có trong văn Hán.
  - 漢 或化鱗角羽毛。
  - Vi hoặc hóa mọi loài lông, cánh, vẩy, sừng,
- **1.2 1-1** p=0.981 OMISSION: Thiếu ý 'không phân biệt' từ vế Hán
  - 漢 不論上智下愚。
  - Vi Há rằng kẻ trí người ngu,
- **1.2 1-1** p=0.991 OMISSION: Thiếu ý 'do' và 'quyết định' từ vế Hán
  - 漢 盡屬胚胎之由。
  - Vi đều cùng bào thai bao bọc;
- **1.2 1-2** p=0.995 OMISSION: Thiếu ý 'giữa những bậc quan lại tài đức' từ bản Hán
  - 漢 或列宿應賢臣之間出。
  - Vi hoặc các sao ứng điểm, tôi hiền xuất hiện.
- **1.2 1-1** p=0.999 OMISSION: Thiếu ý 'dáng vẻ oai phong' từ bản Hán
  - 漢 男兒誇擲果之姿。
  - Vi Trai cậy phong tư ném quả,
- **1.2 1-1** p=0.997 OMISSION: Thiếu ý 'lần nữa' và 'làm đổ' trong bản dịch Việt.
  - 漢 再笑傾人城。
  - Vi hai nụ cười nghiêng thành;
- **1.2 1-1** p=0.999 MISSING: Vế Việt không tương ứng với vế Hán
  - 漢 爭異鬬珍。
  - Vi tranh lạ đấu kỳ.
- **1.2 1-1** p=0.999 OMISSION: Thiếu ý 'tổng thể' và 'luân hồi' không được dịch trọn vẹn
  - 漢 看來總是輪迴。
  - Vi Xem ra không lọt lưới luân hồi,
- **1.2 2-1** p=0.991 OMISSION: Thiếu ý 'tháng này' và 'năm' trong bản dịch Việt
  - 漢 人之生相。歲乃春時。
  - Vi Tướng sinh của con người là mùa xuân trong năm.
- **1.2 1-1** p=0.989 OMISSION: Thiếu ý 'Tam Dương' và 'phát triển' trong bản dịch Việt.
  - 漢 壯三陽之亨泰。
  - Vi Khỏe khoắn thay sự thịnh vượng của dương xuân,

## 15 vùng LLM đổi cách nhóm

### vùng 0 (tiết 1.1)
MAP: 1-2 p=0.51 · 1-1 p=0.51 · 1-1 p=0.98 · 0-1 p=0.98 · 1-1 p=0.99 · 1-2 p=0.45 · 0-1 p=0.45 · 1-1 p=0.99

- **1-3 → human** (ok)
  - 漢 太宗皇帝御製課虛上卷。
  - Vi Quyển thượng NÓI RỘNG VỀ BỐN NÚI
  - Vi Nguyên lai,
  - Vi tứ đại vốn là không,
- **2-1 → human** (ok)
  - 漢 原夫四大本無。
  - 漢 五蘊非有。
  - Vi ngũ uẩn cũng chẳng có.
- **2-5 → human** (ok)
  - 漢 由空起妄妄成色色自真空。
  - 漢 是妄從空空現妄妄生眾色。
  - Vi Từ không khởi ra hư vọng,
  - Vi từ hư vọng thành ra sắc tướng mà sắc tướng là từ cái chân không.
  - Vi Thế là hư vọng từ không,
  - Vi không lại biểu hiện thành hư vọng,
  - Vi hư vọng sinh ra mọi sắc tướng.
- **1-1 → llm** (ok)
  - 漢 既背無生無化。
  - Vi Đã trái lẽ không sinh không hóa,

### vùng 1 (tiết 1.1)
MAP: 1-1 p=0.99 · 2-4 p=0.61 · 1-1 p=0.99

- **1-1 → llm** (ok)
  - 漢 往往飄沈於苦海。
  - Vi thường thường nổi trội nơi bể khổ.
- **1-2 → human** (ok)
  - 漢 昏昏懵懵豈覺豈知。
  - Vi Mù mù mịt mịt,
  - Vi nào biết nào hay;
- **1-2 → human** (ok)
  - 漢 擾擾匆匆不惺不悟。
  - Vi luẩn quẩn loanh quanh,
  - Vi chẳng giác chẳng ngộ.
- **1-1 → llm** (ok)
  - 漢 盡是縱心放去。
  - Vi Hết thảy đều buông lòng thả ý,

### vùng 2 (tiết 1.2)
MAP: 3-2 p=0.98 · 1-1 p=0.65 · 0-1 p=0.53 · 0-1 p=0.52 · 1-1 p=0.62 · 1-1 p=0.97

- **1-1 → human** (ok)
  - 漢 四山峭壁萬靑叢。
  - Vi Bốn núi chót vót muôn khóm xanh Hiểu ra thì tất cả là hư vô,
- **1-1 → human** (ok)
  - 漢 悟了都無萬物空。
  - Vi vạn vật là không Mừng được con lừa ba chân còn đó,
- **1-1 → human** (ok)
  - 漢 喜得驢兒三腳在。
  - Vi Cưỡi và lên thẳng ngọn núi cao.
- **1-1 → human** (ok)
  - 漢 驀騎打趗上高峯。
  - Vi NÚI THỨ NHẤT
- **1-1 → human** (ok)
  - 漢 一山者生相也。
  - Vi Giải rằng:
- **1-1 → human** (ok)
  - 漢 有差一念。
  - Vi Núi thứ nhất là tướng sinh.
- **0-1 → human** (ADDITION)
  - Vi Có một ý nghĩ sai,

### vùng 3 (tiết 1.2)
MAP: 1-1 p=0.99 · 3-3 p=0.46 · 0-1 p=0.47 · 1-1 p=0.88 · 1-2 p=0.96

- **1-1 → llm** (ok)
  - 漢 眞宰薰陶萬象成。
  - Vi Khuôn thiêng hun nặn nên muôn vàn hình tượng,
- **1-2 → human** (ok)
  - 漢 本來非兆又非萌。
  - Vi Vốn không phải sự báo trước cũng không phải sự
  - Vi manh nha.
- **1-1 → human** (ok)
  - 漢 秪差有念忘無念。
  - Vi Chỉ sai vì niệm “hữu” mà quên mất niệm “vô”
- **1-1 → llm** (ok)
  - 漢 却背无生受有生。
  - Vi Trái với vô sinh nên phải chịu hữu sinh Mũi quện mùi thơm,
- **1-2 → human** (ok)
  - 漢 鼻著諸香舌貪味。
  - Vi lưỡi tham vị ngọt,
  - Vi Mắt mờ vì sắc đẹp,
- **1-1 → human** (ok)
  - 漢 眼盲眾色耳聞聲。
  - Vi tai mê tiếng hát hay.

### vùng 4 (tiết 1.2)
MAP: 1-1 p=0.98 · 0-1 p=0.66 · 3-3 p=0.66 · 1-1 p=0.79 · 2-1 p=0.30 · 1-1 p=0.65 · 1-1 p=0.66 · 1-2 p=0.72 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 日遠家鄕萬里程。
  - Vi Ngày càng xa quê hương muôn vạn dặm đường.
- **1-1 → human** (ok)
  - 漢 二山者。
  - Vi NÚI THỨ HAI
- **1-1 → human** (ok)
  - 漢 老相也。
  - Vi Giảng rằng:
- **1-2 → human** (ok)
  - 漢 形容漸攺。
  - Vi Núi thứ hai là tướng già.
  - Vi Hình dung dần đổi,
- **1-1 → human** (OMISSION)
  - 漢 血氣既衰。
  - Vi khí huyết đã suy;
- **2-1 → human** (OMISSION)
  - 漢 貌則枯年。
  - 漢 則高。
  - Vi mặt võ tuổi cao,
- **1-2 → human** (ok)
  - 漢 饐在前硬在後。
  - Vi ăn uống nghẹn vướng.
  - Vi Tóc xanh má đỏ hóa thành tóc hạc da gà,
- **1-1 → human** (ok)
  - 漢 綠鬚丹臉翻爲鶴髮鷄皮。
  - Vi ngựa trúc áo hoa,
- **1-1 → human** (ok)
  - 漢 竹馬斑衣復有蒲輪鳩杖。
  - Vi lại đổi gậy cưu xe cói.
- **1-1 → llm** (ok)
  - 漢 縱使離婁之目視色難明。
  - Vi Dẫu rằng mắt sáng Ly Lâu cũng khó phân rành mầu sắc;

### vùng 5 (tiết 1.2)
MAP: 2-1 p=1.00 · 3-3 p=0.67 · 1-2 p=0.79 · 1-1 p=0.80 · 1-1 p=0.79 · 1-1 p=0.66 · 0-1 p=0.59 · 0-1 p=0.40 · 1-1 p=0.44 · 1-2 p=0.35 · 1-1 p=1.00

- **1-1 → human** (ok)
  - 漢 人之老相。
  - Vi Tướng già của người là mùa hạ trong năm.
- **1-1 → human** (ok)
  - 漢 歲乃夏時。
  - Vi Trời nồng chảy đá nên vạn vật héo khô;
- **1-1 → human** (ok)
  - 漢 炎天爍石而萬物皆枯。
  - Vi nắng bỏng sôi vàng nên trăm sông dốc cạn.Hoa tàn liễu rạc,
- **1-1 → human** (ok)
  - 漢 煨日流金而百川將涸。
  - Vi còn đâu ngòi chảy bên vườn;
- **1-1 → human** (ok)
  - 漢 殘花疎柳園中溝畔豈能畱。
  - Vi bướm nhộn oanh bay,
- **1-1 → human** (ok)
  - 漢 狂蝶流鶯葉下枝頭徒向老。
  - Vi luống già cỗi ở đầu cành dưới lá.
- **1-1 → llm** (ok)
  - 漢 偈云。
  - Vi Có kệ rằng:
- **1-1 → llm** (ok)
  - 漢 人生在世若浮漚。
  - Vi Người ta sinh ra ở đời cũng như bọt bể lênh đênh,
- **1-1 → llm** (ok)
  - 漢 壽夭因天莫妄求。
  - Vi Sống lâu hay chết yểu là do trời,
- **1-1 → human** (ok)
  - 漢 景逼桑榆將向晚。
  - Vi chớ cầu cạnh cầu thả.
- **1-1 → human** (ok)
  - 漢 身如蒲柳暫經秋。
  - Vi Bóng ngả trên cây dâu,
- **1-4 → human** (OMISSION)
  - 漢 青雕昔日潘郎鬓。
  - Vi cây du chiều đã sắp muộn,
  - Vi Thân người như cây cỏ bồ,
  - Vi cây liễu gượng qua mùa thu.
  - Vi Mái tóc Phan Lang ngày trước xanh mượt.

### vùng 6 (tiết 1.2)
MAP: 1-1 p=0.97 · 0-1 p=0.96 · 3-3 p=0.98

- **1-1 → llm** (ok)
  - 漢 夕陽西去水東流。
  - Vi Mặt trời ngả về tây và nước chảy về đông.
- **1-1 → human** (ok)
  - 漢 三山者。
  - Vi NÚI THỨ BA
- **1-2 → human** (ok)
  - 漢 病相也。
  - Vi Giải rằng:
  - Vi Núi thứ ba là tướng bệnh.
- **1-1 → llm** (ok)
  - 漢 年登癃老。
  - Vi Tuổi đã già lắm,

### vùng 7 (tiết 1.2)
MAP: 1-1 p=1.00 · 1-1 p=0.75 · 3-3 p=0.67 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 體貌衰微。
  - Vi thân thể gầy mòn,
- **1-1 → llm** (ok)
  - 漢 孰是盧人之救。
  - Vi nào kẻ Lư Nhân cứu chữa!
- **1-1 → human** (ok)
  - 漢 親友徒勞省視。
  - Vi Những mệt anh em nâng giấc,
- **1-1 → human** (ok)
  - 漢 弟兄空自扶持。
  - Vi lại phiền bè bạn thăm nom!
- **1-1 → llm** (ok)
  - 漢 沈累月而弗瘳。
  - Vi Ốm lâu mấy tháng chưa lành,
- **1-1 → llm** (ok)
  - 漢 伏枕經旬而未瘥。
  - Vi nằm liệt nhiều tuần chẳng khỏi.

### vùng 8 (tiết 1.2)
MAP: 1-1 p=1.00 · 1-1 p=0.47 · 1-2 p=0.38 · 0-1 p=0.38 · 0-1 p=0.71 · 0-1 p=0.60 · 2-1 p=0.62 · 1-1 p=0.86 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 良藥難命不死春。
  - Vi Nhưng dù thuốc tốt cũng khó khiến mùa xuân bất tử.
- **1-1 → llm** (ok)
  - 漢 早願遠離魔境界。
  - Vi Mong sớm rời xa cõi ma quỷ,
- **1-2 → llm** (ok)
  - 漢 回心向道養天真。
  - Vi Hồi tâm về đạo,
  - Vi nuôi dưỡng thiên chân.
- **1-2 → human** (ok)
  - 漢 四山者。
  - Vi Hồi tâm hướng đạo dưỡng thiên chân.
  - Vi NÚI THỨ TƯ
- **1-1 → human** (ok)
  - 漢 死相也。
  - Vi Giải rằng:
- **1-2 → human** (ok)
  - 漢 病之彌篤。
  - Vi Núi thứ tư là tướng của sự chết.
  - Vi Bệnh càng trầm trọng,
- **1-1 → llm** (ok)
  - 漢 命乃告終。
  - Vi mệnh sắp cáo chung.

### vùng 9 (tiết 1.2)
MAP: 1-2 p=0.94 · 1-2 p=0.89 · 3-1 p=0.75 · 1-1 p=1.00

- **1-2 → llm** (ok)
  - 漢 夜臺幽掩空聞朔吹颼颼。
  - Vi Dạ đài khép kín,
  - Vi luống nghe gió bắc vi vu;
- **1-2 → llm** (ok)
  - 漢 泉一戸長扄但見愁雲。
  - Vi cửa suối đóng dài,
  - Vi những thấy mây sầu ảm đạm.
- **1-1 → human** (ADDITION)
  - 漢 慘慘。
  - Vi Tướng chết của người là mùa đông trong năm.
- **1-0 → human** (ADDITION)
  - 漢 人之死相。
- **2-1 → human** (ok)
  - 漢 歲乃冬時。
  - 漢 乾坤應太歲而周。
  - Vi Càn khôn ứng Thái tuế mà vẫn xoay;

### vùng 10 (tiết 1.2)
MAP: 1-1 p=0.99 · 1-2 p=0.78 · 1-2 p=0.74 · 1-2 p=0.37 · 1-0 p=0.40 · 1-1 p=0.73 · 1-1 p=0.99

- **1-2 → human** (ok)
  - 漢 擺蕩狂風括地生。
  - Vi Bão táp đùng đùng cuốn đất nổi lên,
  - Vi Ông chài say tít,
- **1-1 → human** (ok)
  - 漢 漁翁醉裏釣舟橫。
  - Vi thuyền câu quay ngang.
- **1-2 → llm** (ok)
  - 漢 四垂雲合陰霾色。
  - Vi Bốn ven trời mây tụ,
  - Vi một màu u ám,
- **1-2 → human** (ADDITION)
  - 漢 一派波翻鼓動聲。
  - Vi Một mạch sóng đồi,
  - Vi tiếng trống ầm vang.
- **1-1 → human** (ok)
  - 漢 雨脚陣催颼歷歷。
  - Vi Âm ầm xe sấm chuyển lăn.
- **2-1 → human** (ok)
  - 漢 雷車輪轉怒轟轟。
  - 漢 暫時塵歛天邊淨。
  - Vi Tạm thời bụi cuốn bên trời trong sạch,

### vùng 11 (tiết 1.3)
MAP: 1-1 p=0.98 · 3-3 p=0.77 · 1-2 p=0.93

- **1-1 → llm** (ok)
  - 漢 你可仔細看來。
  - Vi Các người hãy xem lại cho tường,
- **1-1 → human** (ok)
  - 漢 秪這色身未入胞胎之日。
  - Vi “sắc thân” kia khi vào bào thai thì do đâu mà có?
- **1-1 → human** (ok)
  - 漢 那處得有。
  - Vi Ấy là do “niệm” nhóm,
- **1-1 → human** (ok)
  - 漢 蓋由念起緣會。
  - Vi “duyên” tụ;
- **1-1 → human** (ok)
  - 漢 五蘊合成體貌妄生。
  - Vi “ngũ uẩn” hợp thành.
- **0-1 → human** (ADDITION)
  - Vi Dáng vóc lầm sinh;

### vùng 13 (tiết 1.3)
MAP: 1-1 p=0.99 · 1-1 p=0.70 · 1-1 p=0.70 · 1-1 p=0.47 · 2-4 p=0.48 · 1-3 p=0.53 · 1-1 p=0.60 · 1-1 p=0.84 · 1-2 p=0.69 · 1-3 p=0.70 · 1-1 p=0.86 · 1-2 p=0.49 · 1-2 p=0.51 · 1-2 p=0.85 · 1-1 p=1.00

- **1-1 → llm** (ok)
  - 漢 不能這裡自慚。
  - Vi Thế mà không tự thẹn với mình ư;
- **1-1 → llm** (ok)
  - 漢 反向箇中著愛。
  - Vi lại còn chứa lòng yêu thương đắm đuối.
- **1-1 → llm** (ok)
  - 漢 諸人等。
  - Vi Các người,
- **1-1 → human** (OMISSION)
  - 漢 大似機關傀儡。
  - Vi nào có khác gì con rối;
- **1-1 → human** (ok)
  - 漢 全憑絲線牽抽。
  - Vi đều nhờ tơ,
- **1-1 → human** (ok)
  - 漢 弄來弄去與生同。
  - Vi sợi kéo, lôi.
- **1-1 → human** (ok)
  - 漢 放後收時眞死樣。
  - Vi Đùa qua dỡn lại,
- **1-1 → human** (ok)
  - 漢 自起萬般計效。
  - Vi giống sống mà thôi;
- **1-1 → human** (ok)
  - 漢 都緣六賊交攻。
  - Vi buông thả,
- **1-1 → human** (ok)
  - 漢 不憂老病死來。
  - Vi thu hồi,
- **1-1 → human** (ok)
  - 漢 管貪酒色財去。
  - Vi thực là xác chết.
- **1-1 → human** (ok)
  - 漢 徒競蠅頭蝸角。
  - Vi Bắt chước nhau đấy muôn nghìn mưu chước;
- **1-1 → human** (ok)
  - 漢 甘爲利鎻名韁。
  - Vi đều duyên do ở sáu giặc tranh giành.
- **1-1 → human** (ok)
  - 漢 日間費盡倖求。
  - Vi Không lo: già, bệnh, chết,
- **1-1 → human** (ok)
  - 漢 夜裡翻成夢想。
  - Vi đến gần;
- **1-1 → human** (ok)
  - 漢 積得業垢如井。
  - Vi tham tiếc: rượu, sắc, tài,
- **0-1 → human** (ADDITION)
  - Vi đi mất.
- **0-1 → human** (ADDITION)
  - Vi Sừng sên,
- **0-1 → human** (ADDITION)
  - Vi đầu nhặng luống tranh đoạt;
- **0-1 → human** (ADDITION)
  - Vi lợi ràng,
- **0-1 → human** (ADDITION)
  - Vi danh buộc cũng cam lòng.
- **0-1 → human** (ADDITION)
  - Vi Ngày cầu may,
- **0-1 → human** (ADDITION)
  - Vi vung phí sạch không;
- **0-1 → human** (ADDITION)
  - Vi đêm tăm tối,
- **0-1 → human** (ADDITION)
  - Vi trở thành mộng tưởng.
- **0-1 → human** (ADDITION)
  - Vi Chứa chất nghiệp nhơ như giếng;

### vùng 14 (tiết 1.3)
MAP: 1-1 p=1.00 · 1-1 p=0.83 · 2-4 p=0.36 · 1-1 p=0.99

- **1-1 → llm** (ok)
  - 漢 眞如餓鬼。
  - Vi khác nào quỷ đói.
- **1-1 → llm** (ok)
  - 漢 倘欲祈身禱命。
  - Vi Dẫu muốn cầu đảo cho thân,
- **1-3 → human** (ok)
  - 漢 不知殺物傷生。
  - Vi cho mệnh số;
  - Vi hay đâu sát hại đến vật,
  - Vi đến sinh linh.
- **1-2 → human** (ok)
  - 漢 將期一世等長柊。
  - Vi Những hẹn một đời già với bách tùng;
  - Vi bất giác tứ chi rêu như mái dột.
- **1-0 → human** (OMISSION)
  - 漢 不覺四肢真漏屋。

### vùng 16 (tiết 1.3)
MAP: 1-1 p=1.00 · 1-1 p=0.57 · 1-3 p=0.56 · 1-1 p=0.98

- **1-1 → llm** (ok)
  - 漢 同入死亡。
  - Vi đều vào cõi chết.
- **1-2 → human** (ok)
  - 漢 或藏於室則蟲出腐生。
  - Vi Hoặc quàn trong nhà thì bọ sinh,
  - Vi dòi khoét;
- **1-2 → human** (ok)
  - 漢 或棄於路則鴉飡犬食。
  - Vi hoặc vất đường sá thì quạ rỉa,
  - Vi chó tha.
- **1-1 → llm** (ok)
  - 漢 世人皆掩鼻而過。
  - Vi Người người đều bịt mũi đi qua;

