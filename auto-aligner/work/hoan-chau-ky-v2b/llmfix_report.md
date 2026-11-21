# llmfix report (đề xuất 7)

LLM: `vllm:Qwen/Qwen3-14B-AWQ`. Cửa sổ: 126, có trả lời: 126, dùng được: 121 (17 phải sửa), không đọc được: 5, không có đường trên lưới: 0, cũ (05_align đã đổi): 0. LLM đổi cách xếp: **15** cửa sổ; bỏ 73 cửa sổ có tổng pot kém MAP quá 2.0.

Trạng thái 06_triage: auto 1746, llm 148, human 400

## Ví dụ cửa sổ LLM đổi cách xếp

### cửa sổ 12 (tiết 1.2)
MAP: 1-2 p=1.00 · 1-1 p=0.68 · 1-2 p=0.68 · 1-4 p=0.87
- **1-2** (ok) 漢 有渠盜美積者，自負勇健，潛心詐作刺客，唤將手下，猖鯁者三十餘人，陰議到募選所與丁 | Vi Lúc ấy bọn Mỹ Tích tự cho mình là hùng mạnh, ngầm sai thủ hạ hơn ba mươi tên trà trộn vào đám người 
- **1-2** (ok) 漢 又報他賊俱爲救應，以成內攻外擊之勢。 | Vi Lại liên kết với các nhóm giặc khác để ứng cứu cho nhau, hình thành thế nội công ngoại kích,
- **1-1** (ok) 漢 因此，遂與其黨奔入總屯寨所不提。 | Vi thừa sơ hở đột nhập vào đồn trại...
- **1-4** (ok) 漢 却说阮暉方以牛酒犒軍，一時快飲，不暇他顧，各向飽醉。 | Vi Lại nói chuyện Nguyễn Huy giết trâu khao quân, trong khi ăn uống thoải mái, không ai để ý để phòng. 

### cửa sổ 32 (tiết 1.4)
MAP: 1-0 p=0.51 · 1-1 p=0.51 · 1-3 p=0.96
- **1-1** (ok) 漢 不知爲何？ | Vi chẳng hiểu vì sao mà lược bớt như vậy.
- **1-0** (OMISSION) 漢 姑略其説。 | Vi 
- **1-3** (ok) 漢 却說莫氏聞太王已賓天，欲乘其釁，遂遣敬典出傾城兵馬入寇清華。 | Vi Lại nói họ Mạc nghe tin Thái vương đã chầu trời, muốn nhân cơ hội này để gỡ gạc, bèn sai Kính Điển v

### cửa sổ 33 (tiết 1.4)
MAP: 1-2 p=0.96 · 0-1 p=0.64 · 0-1 p=0.60 · 0-1 p=0.49 · 1-12 p=0.51 · 1-3 p=0.72 · 1-2 p=1.00
- **1-2** (ok) 漢 英宗敕封太王子福良侯鄭松爲長郡公，節制水步諸營，統兵討賊。 | Vi Anh Tông sắc phong cho con Thái vương là Phúc Lương hầu Trịnh Tùng làm Trưởng quốc công tiết chế thủ
- **1-15** (ok) 漢 是日，節制長郡公大開宴筵，與諸武將榮郡公黄廷愛、晉郡公鄭模、良郡公史失姓名、端武 | Vi Ngày hôm đó Tiết chế Trưởng quốc công mở tiệc lớn chiêu đãi quân sĩ, cùng các tướng võ như Vinh quận
- **1-3** (ok) 漢 誓畢，各分兵守壘門，鑿壕樹栅，以防莫兵。 | Vi Thể xong, ai nấy chia nhau giữ các cửa thành lũy, đào hào cắm chông để đề phòng quân nhà Mạc.
- **1-2** (ok) 漢 莫兵進攻安場壘，日夜不息。 | Vi Quân Mạc tiến đánh lũy Yên Trường, ngày đêm không nghỉ.

### cửa sổ 37 (tiết 2.1)
MAP: 1-2 p=0.98 · 1-4 p=0.43 · 1-5 p=0.40 · 1-1 p=1.00
- **1-2** (ok) 漢 語畢，即令傳餐，披甲。 | Vi Nói xong, liền truyền lệnh ăn cơm và chuẩn bị khí giới.
- **1-2** (ok) 漢 是夜漏下正四鼓，令諸軍啣枚静進，團團圍了兩肩山外。 | Vi Đúng trống điểm canh tư đêm ấy, Quyện cho quân lính bí mật đến vây chặt núi Lưỡng Kiên.
- **1-7** (ok) 漢 平旦，倦望見其勢自可乘勝，喜謂其衆曰：「萊郡駐兵之地，名曰『兩肩山』，兩肩則無首 | Vi Trời tảng sáng, nhìn thế trận bố trí, Quyện đã nắm chắc được phần thắng. Quyện hớn hở bảo mọi người 
- **1-1** (ok) 漢 即推官軍索戰，驟向萊郡公中軍屯所大發砲箭。 | Vi Nói xong liên thúc quân khiêu chiến dồn tên đạn bắn vào cánh quân giữa của Lai quận công.

### cửa sổ 38 (tiết 2.1)
MAP: 1-2 p=1.00 · 1-5 p=0.74 · 1-7 p=0.74 · 1-3 p=0.95
- **1-2** (ok) 漢 却說晉郡公聞萊郡公報援之日，即整兵進出梶處。 | Vi Lại nói Tấn quận công hôm nghe tin Lai quận công xin cứu viện, đã lập tức chỉnh đốn binh mã tiến ra 
- **1-6** (ok) 漢 忽見鋼江曲一時認得萊公戰船數十隻，令軍人收拽到白河津，疑東城已破，未敢輕進，暫頓 | Vi Chợt thấy ở khúc sông Gang có vài chục chiến thuyền, nhận ngay được đấy là thuyền của Lai quận công.
- **1-6** (ok) 漢 俄有小將三人，從後者數十餘人，慌忙詣於屯所，稱謂颢郡、通郡、渭郡，俱爲萊公屬將， | Vi Được một lát, có ba viên tiểu tướng cùng vài chục người theo sau hốt hoảng tới tự xưng là Dinh quận,
- **1-3** (ok) 漢 晉公令延入，賜以宴食，許以衣糧。 | Vi Tấn quận công bảo dẫn vào, cho ăn nghỉ và hứa giúp quần áo, lương thực,

### cửa sổ 44 (tiết 2.2)
MAP: 1-2 p=1.00 · 1-1 p=0.78 · 1-3 p=0.77 · 1-3 p=1.00
- **1-2** (ok) 漢 身尚知黎、鄭朝，面肯慚忠義鬼。 | Vi Thân còn biết triều Lê Trịnh, Mặt không thẹn ma trung nghĩa.
- **1-2** (ok) 漢 顔唐、文宋 | Vi Gương Chân Khanh, Thiên Tường,
- **1-2** (ok) 漢 並前賢，烈日秋霜垂後世。 | Vi Nắng hạ, sương thu truyền hậu thế.
- **1-3** (ok) 漢 皇朝嘉泰四年八月中秋日。 | Vi Ngày tết Trung thu tháng 8, năm Gia Thái thứ tư (1576) triều Lê.

### cửa sổ 51 (tiết 2.3)
MAP: 0-1 p=0.85 · 1-4 p=0.42 · 1-2 p=0.99
- **1-5** (ok) 漢 因具棺材衾歛，阮倦并將佐軍士，親送晉公靈柩至東津處。 | Vi Bèn sai sắm quan tài khâm liệm và xin chúa Mạc cho đưa thi hài về táng ở Hoan Châu. Chúa Mạc đồng ý.
- **1-2** (ok) 漢 時商人名浪川，名翁黑，名婆企助等奉載靈柩越海而歸。 | Vi Bấy giờ trong đám khách buôn có tên Lãng Xuyên, ông Trùm Hắc và bà Trùm Trợ phụng đưa linh cữu Tấn q

### cửa sổ 56 (tiết 2.4)
MAP: 1-2 p=1.00 · 1-4 p=0.59 · 1-4 p=0.62 · 1-2 p=0.98 · 1-2 p=0.98 · 1-3 p=0.63 · 1-6 p=0.63 · 1-3 p=0.99
- **1-2** (ok) 漢 時值隆冬，三軍忍饑冒寒而進。 | Vi Bấy giờ gặp tiết trời lạnh, ba quân đi trong đói rét.
- **1-3** (ok) 漢 及至馬鞍山脚，遇糧，始駐兵馬三日夜。 | Vi Khi đến chân núi Mã Yên, được tiếp tế lương thực, bèn trú quân lại ba ngày.
- **1-5** (ok) 漢 後，復進至吴山寺一云吾山寺休兵息旅，慰勞官軍，困頓陰探，以觀動静。 | Vi Sau đó tiếp tục hành quân. Đến chùa Ngô Sơn (có bản không chép “Ngô” là họ Ngô, mà chép “ngô” là ta)
- **1-2** (ok) 漢 遂差鎮義營先進粉上，列兵安頓。 | Vi Sai doanh Trấn Nghĩa đến Phấn Thượng trước để bày binh bố trận, đâu đấy sắn sàng.
- **1-2** (ok) 漢 却說莫朝以邊寨静密，曾無虞慮。 | Vi Lại nói triều Mạc cho rằng nơi biên trại đã yên tĩnh, không có gì phải lo lắng.
- **1-3** (ok) 漢 卒聞西道告急，謂清華兵來侵，聲勢驟發，朝野驚怖。 | Vi Chợt nghe Tây đạo cấp báo quân Thanh Hoa ra xâm lấn, Thanh thế chấn động. Trong kinh ngoài trấn do đ
- **1-6** (ok) 漢 莫主下詔，催調四鎮四衛王府兵馬，約十餘萬，期以本月十六日，並到協上協下會點，以備 | Vi Chúa Mạc xuống chiếu điều binh mã bốn trấn, bốn vệ, năm phủ ước hơn mười vạn, hẹn đến ngày 16 tháng 
- **1-3** (ok) 漢 遂遣沱國公莫玉瓓，常國公阮倦等，分督諸道兵馬，候傳進撥。 | Vi Sai bọn Đà quốc công Mạc Ngọc Liễn, Thường quốc công Nguyễn Quyện chia nhau đốc thúc binh mã các đạo

### cửa sổ 60 (tiết 2.4)
MAP: 1-1 p=1.00 · 1-3 p=0.50 · 1-3 p=0.53 · 1-2 p=0.91
- **1-1** (ok) 漢 正是： | Vi Thật là:
- **1-2** (ok) 漢 五鬼既驅清臘晦，五雷復向賀元辰。 | Vi Ngũ quý xua đi cùng tháng cũ. Năm quân quay lại đón tân niên.
- **1-4** (ok) 漢 慶賀之間，不忘忠敬，勤王靡忽，的堪好節。 | Vi Trong lúc tấu nhạc vui xuân, vẫn không quên niềm trung kính. Chí cần vương chẳng dám nhãng xao, thật
- **1-2** (ok) 漢 不知後歸如何，且看下面分解。 | Vi Không biết về sau như thế nào, xem hồi sau sẽ rõ.

### cửa sổ 63 (tiết 3.1)
MAP: 1-1 p=1.00 · 1-1 p=0.57 · 1-1 p=0.57 · 1-1 p=1.00
- **1-1** (ok) 漢 節制官從之。 | Vi Quan Tiết chế nghe theo.
- **1-2** (ok) 漢 是月上元丙子日，下令發卒平消京城。 | Vi Ngày Bính Tý - Thượng Nguyên tháng đó, hạ lệnh cho quân lính san bằng lũy đất quanh kinh thành.
- **1-0** (ok) 漢 土壘悉爲夷坦。 | Vi 
- **1-1** (ok) 漢 正是： | Vi Thật là:

### cửa sổ 68 (tiết 3.2)
MAP: 1-1 p=0.94 · 1-4 p=0.77 · 1-2 p=0.49 · 0-1 p=0.49
- **1-1** (ok) 漢 四方名醫咸就第宅，參求妙理焉。 | Vi Danh y bốn phương cũng tìm tới để học hỏi về diệu lý nghề làm thuốc.
- **1-4** (ok) 漢 正是：扁鵲家傳敦祖業，丹溪力展濟人間。 | Vi Thật là: Biển Thước gia truyền, thừa nghiệp tổ; Đan Khê rộng mở cứu nhân dân.
- **1-3** (ok) 漢 此古人謂其上醫醫國，其次醫醫人。 | Vi Cho nên người xưa nói rằng: Nghề thuốc loại một chuyên chữa bệnh cho nước; Nghề thuốc loại hai chuyê

### cửa sổ 75 (tiết 3.3)
MAP: 1-2 p=1.00 · 1-1 p=0.46 · 1-5 p=0.45 · 1-2 p=0.99
- **1-2** (ok) 漢 旱久不雨，滿地嘉苗枯幾旬。 | Vi Hạn hán lâu ngày không mưa, lúa má khắp nơi bị khô héo đến mấy mươi ngày.
- **1-3** (ok) 漢 平安王深自側席儆戒，燕居深念。 | Vi Bình An vương tự ngồi lánh sang một bên có ý tự răn mình, không dám làm gì, nghĩ ngợi rất sâu.
- **1-3** (ok) 漢 迨秋八月二十四日，世宗毅皇帝上賓於天矣。 | Vi Ngày 24 tháng 8, mùa thu, Thế Tông Nghị Hoàng đế về chầu trời.
- **1-2** (ok) 漢 次日，禮部揭榜，官民品服。 | Vi Ngày hôm sau, Bộ Lễ yết bảng về phẩm phục của thần dân như sau:

### cửa sổ 83 (tiết 3.3)
MAP: 0-1 p=0.57 · 1-1 p=0.62 · 1-1 p=1.00
- **1-2** (ok) 漢 端公始具以形所告美郡者告之。 | Vi Đoan quốc công lúc này mới không cần úp mở gì nữa, đem những điều đã nói với Mỹ quận công nói lại ch
- **1-1** (ok) 漢 二人聽說，辭謝去了。 | Vi Hai người nghe xong từ tạ ra về.

### cửa sổ 124 (tiết 4.4)
MAP: 1-1 p=1.00 · 1-1 p=0.80 · 1-0 p=0.80
- **1-1** (ok) 漢 景檥其母姓夏諱使，東城桃人夏氏第二女也。 | Vi Cảnh Nghị (mẹ họ Hạ, húy Sử, là con gái thứ hai của Hai Đạo Nhân ở Đông Thành, được ấm phong Á phu n
- **1-0** (ok) 漢 蔭封亞夫人。 | Vi 
- **1-1** (ok) 漢 官至正隊長，封倫義侯。 | Vi phong Luân Nghĩa hầu.

### cửa sổ 125 (tiết 4.4)
MAP: 1-1 p=1.00 · 1-4 p=0.31 · 1-1 p=0.47 · 0-1 p=0.81
- **1-1** (ok) 漢 嫁全忠侯。 | Vi gả cho Toàn Trung hầu.
- **1-1** (ok) 漢 玉軒嫁恩榮侯。 | Vi Ngọc Hiên gả cho Ân Vinh hầu.
- **1-3** (OMISSION) 漢 玉朝嫁振郡公。 | Vi Ngọc Triều, Ngọc Tuế, gả cho Hào Lương hầu,
- **0-1** (ADDITION) 漢  | Vi Ngọc Giao gả cho người trong bản xã).
- **0-1** (ADDITION) 漢  | Vi Con nuôi là Lê Duy Đệ (có bản chép Duy Phất) và Nguyễn Cảnh Đang.

