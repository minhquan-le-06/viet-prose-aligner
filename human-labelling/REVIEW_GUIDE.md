# Hướng dẫn review căn câu Hán–Việt (Hoan Châu Ký, từ tiết 1.2)

Máy đã gióng sẵn Hán–Việt; bạn chỉ sửa chỗ sai. Mỗi chỗ sửa thành một ràng buộc cứng, cả tiết được gióng lại ngay. Tiết **1.1** đã được duyệt mẫu: đọc mục 4 để biết cách làm. Số liệu chi tiết: `human-labelling/review/_backup/hoan-chau-ky-v2b-r3-20261122/compare_1.1.md`.
Cài đặt môi trường và dữ liệu: xem `REVIEW.md` (mục 1). Bảng phím đầy đủ nằm ngay trên giao diện (khung «phím tắt», chia tab) và trong `human-labelling/README.md`.

## 1. Chạy và quy trình

Làm trên bản **v2b** (không phải `hoan-chau-ky` cũ), bắt đầu từ **tiết 1.2**. Chạy ở thư mục gốc repo:

```powershell
human-labelling/.venv/Scripts/human-labelling.exe serve --book hoan-chau-ky --work auto-aligner/work/hoan-chau-ky-v2b --review human-labelling/review/hoan-chau-ky-v2b --reviewer TEN_BAN --port 8767
```

Mở `http://127.0.0.1:8767/#1.2`. Lúc khởi động server fit scorer ở nền (1–2 phút): xem được ngay, thao tác sửa đợi scorer xong.

Quy trình mỗi tiết:

1. Vào tab **Toàn văn** (tab chính): cả tiết hiện một lần, mỗi hàng là Hán | MT | Việt. Bật/tắt ảnh crop dưới mỗi hàng bằng phím `i` (bật khi cần đối chiếu chữ, tắt cho đỡ rối).
2. Đọc từ trên xuống, sửa hàng sai (mục 2), rà lỗi OCR (mục 3).
3. **Lưu** bằng nút *Lưu* hoặc `Ctrl+S`. **Không có autosave**: chưa lưu thì dấu «● chưa lưu» sáng, và nếu server dừng (tắt máy, đóng terminal) thì phần chưa lưu mất. Lưu thường xuyên, ít nhất sau mỗi vài chục hàng.
4. Nút **Khôi phục** bỏ mọi thay đổi chưa lưu, quay về lần lưu gần nhất (không hoàn tác được; muốn lùi từng bước thì dùng `u`).
5. Xong tiết: lưu, rồi bấm **Đánh dấu tiết đã duyệt** (phím `F`). Mọi hàng bị khoá và `gold.jsonl` được xuất. Bấm lại để bỏ dấu.
6. Commit chỉ `human-labelling/review/hoan-chau-ky-v2b/<tiết>.json` và `gold.jsonl`.

> Tab Toàn văn mở sẵn khi vào UI (thứ tự tab: Toàn văn, Tiết, Hàng đợi). `v` về Toàn văn, `Tab` đổi Hàng đợi ↔ Tiết, `i` bật/tắt ảnh dòng ở cả Toàn văn lẫn Tiết (nhớ trạng thái). Mọi phím sửa ở mục 2 dùng được ngay trong Toàn văn; bảng phím luôn ghim ở đầu trang.

## 2. Thao tác thường dùng

Con trỏ đi theo hàng (hoặc theo câu Hán trong hàng). Bấm chuột vào hàng cũng dời con trỏ. Bảng dưới là các phím dùng hằng ngày; phím khác có trong khung «phím tắt» trên giao diện.

**Chỉnh ranh giới (mũi tên)**

| Phím | Việc |
|---|---|
| `←` | đẩy câu Hán **đầu** của hàng này lên hàng trên |
| `→` | đẩy câu Hán **cuối** của hàng này xuống hàng dưới |
| `Shift`+`←` `→` | như trên, nhưng dời một vế **Việt** |
| `Alt`+`Shift`+`←` `→` | như trên, dời cả **một câu Việt** |

Con trỏ đi theo câu vừa dời: bấm tiếp để đẩy tiếp; hàng rỗng tự biến mất.

**Di chuyển giữa các hàng**

| Phím | Việc |
|---|---|
| `↑` `↓` | hàng trước / sau |

**Xoá dòng**

| Phím | Việc |
|---|---|
| `Delete` | đánh dấu **rác** (gạch ngang, bỏ khỏi TSV/XLSX); bấm lại để bỏ |
| `Backspace` | gộp hàng này vào hàng trên |

**Thao tác với chữ**

| Phím | Việc |
|---|---|
| `e` / bấm đúp | gõ lại chữ của hàng (ô Hán và ô Việt) |
| `Enter` | xong, lưu vào hàng (phần xoá là xoá thật) |
| `Ctrl`+`Enter` | xong + đẩy phần bị cắt xuống đầu hàng sau |
| bấm chuột ra ngoài ô | như `Enter` |
| `Esc` | huỷ |

- **Hàng một bên rỗng** (ví dụ 1-0: có Hán, chưa có Việt): bấm vào ô trống rồi dán/gõ chữ thẳng vào đó.
- Đẩy một đoạn Việt từ hàng này sang hàng kia: `e` ở hàng trên, cắt đoạn thừa rồi `Ctrl+Enter`; hoặc `e` từng hàng rồi `Enter`.
- **Sửa chữ** là lớp phủ trong file review; `02_units.jsonl` không bị đụng. Sửa chữ Hán thì MT của câu đó hiện nhãn «MT cũ» (bình thường).
- Nhãn tự gắn trên hàng: **Việt thừa (VHv.4199)** = Việt có đoạn mà Hán không có; **swap** = Hán và Việt cùng nội dung nhưng đảo thứ tự (rê chuột vào nhãn thấy hàng đối ứng). Xem mục 5.
- `u` hoàn tác từng bước (cả chữ lẫn khoá).

## 3. Rà lỗi OCR

Cùng lúc duyệt, đối chiếu chữ với ảnh crop (`i`): nhìn ảnh thật, không tin chữ trong ô.

- **Thiếu chữ**: câu bị cụt, hoặc một vế Việt trôi sang hàng khác chỉ vì mất vài chữ (nhiều ca «lệch ranh giới» thực ra là thiếu chữ).
- **Sai dấu thanh / âm tiết**: «hồ» ↔ «hổ», «thầy» ↔ «thảy», dấu gạch mất ở năm «1601–1619». Với tên riêng và chức danh, kiểm tra với chữ Hán đối ứng (虎 = hổ).
- **Zoom** (sắp có): bấm vào ảnh hoặc phím `z` mở cửa sổ phóng to chữ + ảnh, dùng khi chữ nhỏ khó đọc.
- Sửa trực tiếp: `e`, sửa, `Enter`. Chỉ sửa khi **thấy trên ảnh**; không chắc thì để nguyên và gắn nhãn `t` `5` (OTHER).

Ví dụ nghi lỗi ở tiết 1.1 (đọc từ chữ, chưa đối chiếu ảnh, người mẫu **chưa** sửa vì chưa làm bước này): «chuyện **hồ** vừa mai táng Luật» (hổ; Hán 虎), «**Cả thầy** chín người» (thảy; Hán 凡九人), «(1601 1619)» (thiếu gạch). Một chỗ khác, «gắn ghi vào lòng», chưa chắc: cần xem ảnh.

## 4. Tiết 1.1 mẫu: cái gì đã đổi

So `ui_section_1.1.json` (trước, 156 hàng) với bản đã lưu (151 hàng); log 34 thao tác:

| Thao tác | Số lần |
|---|---|
| Gõ lại chữ Việt (`e`, Enter), dời đoạn giữa câu qua ranh giới hoặc xoá đoạn thừa | 12 |
| Rác (`Delete`) | 12 bấm = 10 hàng rác |
| Dời ranh giới một vế Việt (`Shift+←/→`) | 9 (rồi bỏ, chuyển sang gộp) |
| Gộp (`m`) | 1 |
| Tách (`s`), nhãn lỗi (`t`), «Việt tóm lược» (`x`) | 0 |

Chữ Hán không đổi. Chữ Việt không sửa chữ nào, chỉ dời và xoá một đoạn 91 ký tự. Phần lớn công việc là **sửa ranh giới câu**.

Các ca đại diện (số `#` là số hàng ở cột trái UI của bản **trước** khi sửa; chi tiết trong `compare_1.1.md`).

### Ca A. Lệch một vế ở ranh giới

- **Hán:** 晚年不記，葬處不詳。
- **Việt trước khi sửa:**
  - #12 (0-1, không có Hán): «Cuối đời cụ như thế nào,»
  - #13 (1-2): «không thấy ghi chép. Nơi an táng cũng không rõ.»
- **Việt sau khi sửa:** một hàng 1-3: «Cuối đời cụ như thế nào, không thấy ghi chép. Nơi an táng cũng không rõ.»
- **Thao tác:**
  1. Đứng ở hàng #13, `e`.
  2. Gõ thêm «Cuối đời cụ như thế nào,» vào đầu ô Việt, `Enter`.
  3. Hàng #12 giờ thừa (0-1): `Delete` hoặc gộp bỏ (người mẫu dùng `m`).
- **Vì sao:** một câu Hán = một hàng. Mẩu Việt ở hàng 0-1 là phần đầu của câu Việt dịch câu Hán này, bị máy cắt nhầm.

### Ca B. Đoạn Việt thừa mà Hán không có (VHv.4199)

- **Hán:** 因結屋於山下。
- **Việt trước khi sửa:**
  - #18 (0-1): «Khổ nổi sau cơn loạn lạc,»
  - #19 (0-1): «lại xẩy ra mất mùa,»
  - #20 (0-1): «phương dân đói kém,»
  - #21 (0-1): «hàng nghìn dặm ruộng nương không được cấy trồng.»
  - #22 (1-1): «Luật nhân đó dựng túp nhà dưới chân Rú Nguộc để ở.»
- **Việt sau khi sửa:** một hàng: «Luật nhân đó dựng túp nhà dưới chân Rú Nguộc để ở.»
- **Thao tác:**
  1. Người mẫu thử `Shift+←/→` 9 lần để dời các mẩu Việt: không ra kết quả, bỏ.
  2. Đứng ở hàng #18, `m` (gộp xuống) 4 lần, gộp cả bốn hàng vào hàng 因結屋於山下. (Hoặc đứng ở #22, `Backspace` 4 lần.)
  3. `e`, xoá bốn câu «Khổ nổi… cấy trồng.», `Enter`.
- **Vì sao:** bản Hán không có đoạn này (nhãn «Việt thừa»); để lại sẽ lệch mọi hàng sau. Xoá thật, không gắn vào hàng Hán khác.

### Ca C. Câu đảo thứ tự (swap): bỏ cả hai phía

- **Hán (đứng sau, năm hàng 1-0):**
  - 至後世子孫有大功於國，加封阮景律爲開國推忠揚義輔國功臣，管領鐵突忠聖翊將演福侯。
  - 弘定年間，復加贈亞郡公。
  - 其父考景呂蒙贈肇先侯。
  - 人皆謂此地之鍾靈云。
  - 所生一男，諱灝。
- **Việt trước khi sửa (đứng sớm hơn, bốn hàng 0-1, có nhãn swap):**
  - «Năm mất không thấy ghi (chỉ biết về sau, khi con cháu có công lớn…»
  - «Đến khoảng niên hiệu Hoàng Định (1601 1619),»
  - «lại được phong làm Á quận công).»
  - «Ông sinh được một người con trai lớn tên là Cảnh.»
- **Việt sau khi sửa:** chữ không đổi; cả bốn hàng Việt và năm hàng Hán đều thành **rác**.
- **Thao tác:** đứng ở từng hàng trong chín hàng (bốn Việt, rồi năm Hán), bấm `Delete`.
- **Vì sao:** hai bản sắp xếp đoạn chú này khác nhau; gióng một-một theo thứ tự thì sai, và không có thao tác dời nào gọn. Loại khỏi dữ liệu an toàn hơn ép gióng sai. Hai hàng Hán 其父考… và 人皆謂… không có nhãn swap nhưng cũng không có Việt, nên loại luôn.

### Ca D. Việt dịch lược: ba câu Hán, hai câu Việt

- **Hán:**
  - 只聽得家主傳餐，令以糯米半勺，黑豆一斗煮飯。
  - 又烹割鷄觜一半既熟，盛以竹編盤，拜告祖先嘗。
  - 禮畢，後捧出廬外間撫起老翁父子，始以進食。
- **Việt trước khi sửa:**
  - #90 (1-0): trống
  - #91 (1-4): «Bàn định xong đâu đấy, gia đình người thợ cày cứ thế mà làm. Sau khi cúng gia tiên, chủ nhà đem đồ cúng ra mời khách.»
  - #92 (1-0): trống
- **Việt sau khi sửa:**
  - 只聽得…: «Bàn định xong đâu đấy, gia đình người thợ cày cứ thế mà làm.»
  - 又烹割…: trống, đánh rác
  - 禮畢…: «Sau khi cúng gia tiên, chủ nhà đem đồ cúng ra mời khách.»
- **Thao tác:**
  1. Hàng #91, `e`: bỏ câu «Sau khi cúng gia tiên…», `Enter`.
  2. Hàng #90, `e`: dán «Bàn định xong…», `Enter`. Hàng #92, `e`: dán «Sau khi cúng gia tiên…», `Enter`.
  3. Hàng #91 (又烹割…, giờ trống), `Delete`.
- **Vì sao:** Việt rút gọn ba câu Hán còn hai câu, bỏ ý «cắt gà, bày mâm». Gắn mỗi câu Việt vào câu Hán sát nghĩa nhất; câu Hán không có Việt thì loại, không bịa Việt. Người mẫu không dùng nhãn «Việt tóm lược» ở đây vì mỗi câu Việt vẫn gắn được vào một câu Hán riêng.

### Ca E. Cắt giữa tên riêng

- **Hán:** 那老翁相得此地…遂向大同、憲朗等社。 / 放入朱家，事跡不在話下。
- **Việt trước khi sửa:**
  - #110: «Tìm được ngôi đất quý, … lần qua các xã Đại Đồng,»
  - #111: «Hiến Lãng tìm đến nhà họ Chu, khỏi phải bàn nữa.»
- **Việt sau khi sửa:**
  - #110: «… lần qua các xã Đại Đồng, Hiến Lãng»
  - #111: «tìm đến nhà họ Chu, khỏi phải bàn nữa.»
- **Thao tác:**
  1. Hàng #111, `e`, xoá «Hiến Lãng » ở đầu, `Enter`.
  2. Hàng #110, `e`, thêm «Hiến Lãng» vào cuối, `Enter`.
- **Vì sao:** 憲朗 = Hiến Lãng nằm trong câu Hán trên; ranh giới phải cắt sau tên riêng.

### Ca F. Cắt giữa câu, phần đuôi nằm sai hàng

- **Hán:** 卜人善推《易》理，具以虎葬語之。 / 男子灝因直到乍梁村細問…
- **Việt trước khi sửa:**
  - #18 (Hán 卜人…): «Thầy bói vốn là người thạo về Dịch lý, đã gieo tiền xin âm dương,»
  - #19 (Hán 男子灝…): «được quẻ “Kỷ tị nhật thần, đắc Chấn chi nhị”. Thầy bói dựa vào quẻ bói, đã kể lại hết cho Cảnh nghe chuyện hồ vừa mai táng Luật. Cảnh tạ ơn gạt lệ trở về…»
- **Việt sau khi sửa:**
  - 卜人…: «Thầy bói … xin âm dương, được quẻ “Kỷ tị nhật thần, đắc Chấn chi nhị”. Thầy bói dựa vào quẻ bói, đã kể lại hết cho Cảnh nghe chuyện hồ vừa mai táng Luật.»
  - 男子灝…: «Cảnh tạ ơn gạt lệ trở về…»
- **Thao tác:**
  1. Hàng 男子灝…, `e`, cắt đoạn «được quẻ … Luật.», `Enter`.
  2. Hàng 卜人…, `e`, dán đoạn vừa cắt vào cuối, `Enter`.
- **Vì sao:** đoạn đó dịch 具以虎葬語之, thuộc hàng trên. («hồ» trong đó là nghi lỗi OCR, xem mục 3.)

### Ca G. Câu cuối bị rơi sang hàng sau

- **Hán:** 長男諱道，…凡九人焉。 / 正是：七男二女斯爲盛，振起家聲竟是誰？
- **Việt trước khi sửa:**
  - hàng 長男…: «Con trai lớn húy là Đạo. … Người con gái thứ hai tên là Ngọc Nô.»
  - hàng 正是…: «Cả thầy chín người. Thật là: Bảy trai hai gái cơ phát đạt, Làm rạng danh nhà đố biết ai?»
- **Việt sau khi sửa:**
  - hàng 長男…: «… Ngọc Nô. Cả thầy chín người.»
  - hàng 正是…: «Thật là: Bảy trai hai gái cơ phát đạt, Làm rạng danh nhà đố biết ai?»
- **Thao tác:**
  1. Hàng 正是…, `e`, xoá «Cả thầy chín người.», `Enter`.
  2. Hàng 長男…, `e`, thêm câu đó vào cuối, `Enter`.
- **Vì sao:** «Cả thầy chín người» dịch 凡九人焉 ở cuối hàng trên.

## 5. Quy tắc quyết định

1. **Một câu Hán mỗi hàng.** Câu Hán nhỏ nhất kết thúc bằng `。！？` hoặc `；` (tuỳ ngữ cảnh). Phía Việt có thể là 1 đến nhiều câu. Hàng 1-3, 1-5 là bình thường; hàng 2-1 thì tách ra.
2. **Ranh giới trước, nội dung sau.** Dùng `←/→`, `Alt+Shift+←/→` nếu chỉ lệch nguyên câu; dùng `e` khi một câu Việt bị cắt giữa chừng (thấy ở 1.1: phần lớn lỗi).
3. **Hàng 1-0 / 0-1 chỉ khi thật sự không có đối ứng.**
   - Việt thừa (nhãn VHv.4199): xoá đoạn đó bằng `e` (Ca B), không gắn vào hàng khác.
   - Hán không có Việt (Việt lược bỏ): đánh `Delete` rác (Ca D). Trong mẫu 1.1, **mọi** hàng 1-0/0-1 còn lại đều là rác.
   - Đừng chèn câu Việt vào hàng Hán không liên quan để cho «đủ hàng».
4. **swap (đảo thứ tự)**: nếu hai bản sắp xếp khác nhau và không dời được bằng một hai thao tác, `Delete` cả hai phía (Ca C). Đừng ép gióng chéo.
5. **«Việt tóm lược»** (`x`): khi Việt gộp **nhiều câu Hán** vào một câu Việt không tách được. Chọn cả dải hàng bằng `Shift+↑↓`, rồi `x`. Mẫu 1.1 chưa có ca nào, nên gặp thì chắc chắn rồi mới gắn; nếu chỉ lệch ranh giới thì sửa ranh giới, không gắn.
6. **Không chắc thì không đoán.** Gắn nhãn `t` + `1–5` (OMISSION mất đoạn, ADDITION thêm đoạn, MISSING thiếu chữ, MISALIGN lệch, OTHER) rồi duyệt tiếp; ghi lại tiết/hàng để hỏi nhóm. Không xoá chữ và không rác nếu chưa chắc.
7. **Không sửa chữ cho «đẹp»**: chỉ sửa OCR khi thấy trên ảnh (mục 3). Nội dung dịch giữ nguyên.
8. Sai sót nặng: `u` hoàn tác từng bước; *Khôi phục* nếu chưa lưu.
