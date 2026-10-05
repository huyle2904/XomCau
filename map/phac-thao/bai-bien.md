# Bãi Biển: kè đá và hải đăng vươn khơi

Phác thảo để duyệt bố cục, đơn vị là ô của lưới map (1 ô = 1 pixel cảnh, người cao khoảng 57 ô, một màn 960x540 ô).
Sơ đồ: `bai-bien.png` (dựng từ `bai-bien.json` bằng `map/cong-cu/ve_phac_thao.py`).
Chỉ là sơ đồ khối màu và nhãn để người dùng và main duyệt trước khi vẽ map thật; không vẽ map thật và chưa nạp vào game ở bước này.

## 1. Chủ đề và cảnh biểu tượng

- Chủ đề: Làng chài ven biển duyên hải Nam Trung Bộ Việt Nam (kiểu Mũi Né, Ninh Thuận, Nam Ô) vào buổi sáng nắng ấm rực rỡ.
- Cảnh quan: Biển xanh ngọc, bãi cát vàng thoai thoải, rặng dừa và rừng phi lao chắn gió rì rào, bãi thuyền thúng tròn đặc trưng của ngư dân Việt Nam.
- Khác biệt với các map trước: Bến Cây Gạo là sông ruộng đồng bằng; Phố Cầu Son là hồ phố sầm uất; Đồi Thông Thác Bạc là cao nguyên suối thác nước lạnh; Bãi Biển là đại dương bao la với sóng bờ, ghềnh đá mặn và cầu cảng vươn khơi.
- Cảnh biểu tượng: Bờ kè đá chạy từ bãi cát bên trái ra biển bên phải, kết thúc bằng sân đá rộng có hải đăng Mũi Ghềnh.
- Theo hình người dùng ngày 2026-10-03: giữ quan hệ đất trái, biển phải, kè nối dài ra hải đăng; hình chỉ gợi ý cấu trúc, không giới hạn cả map vào một bờ kè.
- Nhìn là nhớ: Bờ cát uốn lượn theo trục bắc nam, xóm chài dưới hàng dừa, vịnh thúng kín gió phía nam kè và ghềnh đá có rạn cạn phía bắc.

## 2. Cỡ map

- 1792x1024 ô, map ngang; chiều ngang dành cho hành trình từ xóm chài tới hải đăng ngoài khơi.
- Trục tây đông phân chia rõ: đất liền và bãi cát ở phía tây, biển nông rồi biển sâu về phía đông.
- Đường bờ cong quanh x=610 đến 760; kè đá ở y=470 đến 610 nối ra sân hải đăng x=1315 đến 1615.
- Mép tây chặn bằng phi lao, cụm nhà và cây; cổng Cầu Phố mở ở mép tây bắc.
- Mép bắc và nam của phần đất chặn bằng cây và đụn cát; phần biển tiếp tục tới ba mép còn lại.
- Không lặp lại bố cục đất ở nửa trên, nước ở nửa dưới.

## 3. Các khu

| Khu | Vị trí | Có gì |
| --- | --- | --- |
| Cầu Phố và xóm chài | Tây bắc | Cổng về Phố Cầu Son, điểm đến rộng, nhà ngư dân, quán hải sản Chú Năm |
| Đường dạo bóng dừa | Dọc đất liền phía tây | Đường rộng 110 ô nối quán, trạm đổi rác, chòi cứu hộ và bến thúng; cây gom phía sau, không chắn luồng đi |
| Bãi cát | Dải giữa xóm chài và mép biển | Bãi thoáng với hai cụm chòi nghỉ, rau muống biển, dã tràng; giữ khoảng trống cho 20-30 người |
| Ghềnh đá và rạn cạn | Phía bắc gốc kè | Lối từ cát lên mặt đá phẳng, nước trong có rạn san hô; khu câu mực và tôm hùm |
| Bờ kè đá | Từ gốc bãi cát vươn về đông | Mặt kè rộng 140 ô, nhánh tiếp cận rộng 110 ô; hai bên câu được, không thêm cầu cảng gỗ dài song song |
| Hải đăng Mũi Ghềnh | Đầu ngoài khơi | Sân đá bo tự nhiên khoảng 300x295 ô, hải đăng ở nửa trên sân, chừa lối đi vòng và sân nhìn biển ở phía nam |
| Vịnh thúng | Phía nam kè | Vùng kín gió, bến gỗ rộng 100 ô nối trực tiếp từ bãi cát, cụm thúng neo ngoài bến và quầy mồi Chị Ngọc |

Bờ kè là công trình chắn sóng bằng đá, không phải chiếc cầu gỗ trên cọc.
Sân đầu kè là điểm tụ họp và ngắm biển; vị trí hải đăng lệch lên trên để không bịt lối.
Hai bên kè khác nhau: rạn cạn phía bắc, vịnh bến thúng phía nam, biển sâu ở đầu đông.

## 4. Vùng câu: khoảng 100 chỗ, 5 kiểu

Đứng ở chỗ đi được, chân cách mép nước không quá 30 ô là câu được cá theo quy định AGENTS.md mục 7.
Số chỗ là ước tính bố cục theo khoảng cách 46 ô giữa hai người, chưa phải kết quả đo va chạm của map thật.

| Kiểu nước | Số chỗ | Vị trí | Nhóm loài câu được |
| --- | --- | --- | --- |
| `song-bo` (sóng bờ) | ~24 | Mép cát cong phía đông đất liền, trước và sau gốc kè | Cá Nục Gai, Cá Trích Biển, Cua Cát Vàng; rác Dép Lào Dạt Bờ |
| `ghenh-da` (ghềnh đá) | ~18 | Mặt đá phẳng phía bắc gốc kè và mép sân hải đăng | Cá Mú Bông, Cá Hanh Biển, Cá Đuối Hoa; rác Phao Xốp Cũ |
| `cau-cang` (kè ngoài khơi) | ~28 | Hai bên kè đá và đầu đông sân hải đăng; giữ khóa nội dung đã phác thảo | Cá Bớp Biển, Cá Thu Ảo, Cá Ngừ Đại Dương; rác Phao Xốp Cũ |
| `ran-san-ho` (rạn san hô) | ~10 | Mép mặt đá sát rạn cạn phía bắc | Mực Ống Tươi, Tôm Hùm Bông; Thần Rùa Biển (chỉ trong sự kiện); rác Vỏ Ốc Biển |
| Bến thúng (`song-bo`/`ran-san-ho`) | ~20 | Hai mép và đầu bến gỗ phía nam kè | Cá Nục Gai, Mực Ống Tươi, Cua Cát Vàng |

## 5. Sinh vật biển (12 loài mới + 3 rác biển)

Mỗi loài đều có tên tiếng Việt, độ hiếm chuẩn, kích thước cm, giá tiền xu phác thảo, loại nước phân bố, hành vi khi câu và câu meme vui vẻ.
Đúng luật cân bằng kinh tế: Mỗi loại nước đều có ít nhất một loài cá Thường và một món rác để tỷ lệ rớt đồ ổn định.
Loài cá có thật được vẽ đúng dáng, vây, màu sắc ngoài đời; sinh vật đặc biệt mang nét dân gian làng chài thân thuộc.

| Tên loài | id | Độ hiếm | Cỡ cm | Giá xu | Nơi sống (`nuoc`) | Hành vi kéo câu | Câu meme |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cá Nục Gai | `ca-nuc-gai` | Thường | 15 - 28 | 35 | `song-bo`, `ghenh-da`, `cau-cang` | Bơi nhanh, rỉa mồi 1-2 nhịp rồi cắn, giãy nhẹ | Nhỏ mà có võ, kho tiêu chấm rau muống là hết nồi cơm. |
| Cá Trích Biển | `ca-trich` | Thường | 12 - 22 | 30 | `song-bo` | Đi theo đàn, cắn rộ rất nhanh, ít giãy | Cá trích làm gỏi, thêm đĩa đậu phộng là quên lối về. |
| Cua Cát Vàng | `cua-cat` | Thường | 8 - 16 | 40 | `song-bo` | Đè nặng đáy, không giãy, kéo lên như cục đá | Chạy ngang như cua, bị kéo lên vẫn giơ hai càng đòi đánh. |
| Cá Mú Bông | `ca-mu-bong` | Khá | 30 - 65 | 180 | `ghenh-da` | Kéo rất nặng tay, giãy mạnh từng đợt, hay ghìm đáy hốc đá | Cá mú chui hang, cần tre giật ẩu là gãy đọt liền tay. |
| Cá Hanh Biển | `ca-hanh-bien` | Khá | 25 - 50 | 160 | `ghenh-da` | Rỉa tinh ranh 3-4 lần, giãy giật liên tục | Ăn mồi kén chọn như giám khảo chấm thi ẩm thực. |
| Mực Ống Tươi | `muc-ong` | Khá | 18 - 40 | 190 | `ran-san-ho`, `cau-cang` | Giật lùi từng nhịp dứt khoát, phun mực làm chao phao | Chưa kịp nướng sa tế trên than hồng đã chui tọt vào giỏ. |
| Cá Đuối Hoa | `ca-duoi-hoa` | Hiếm | 40 - 90 | 420 | `ghenh-da` | Đè sát mặt đáy, sức kéo lì lợm, khó cuộn dây | Bơi uốn lượn như cánh diều dưới đại dương xanh. |
| Cá Bớp Biển | `ca-bop` | Hiếm | 50 - 110 | 460 | `cau-cang` | Lao vút đi xa, giãy cuồng nhiệt, cần máy cuộn mỏi tay | Đặc sản lẩu bớp măng chua, thịt béo ngậy ai cũng mê mẩn. |
| Cá Thu Ảo | `ca-thu-ao` | Hiếm | 45 - 95 | 450 | `cau-cang` | Tốc độ cực nhanh, đổi hướng đột ngột sang hai bên | Nhanh như chớp giật, không tập trung là sổng cá trong một nốt nhạc. |
| Cá Ngừ Đại Dương | `ca-ngu-dai-duong` | Quý | 70 - 150 | 1.800 | `cau-cang` | Sức kéo khủng khiếp, giãy dữ dội, đòi hỏi Cần Máy cấp cao | Vua tốc độ biển khơi, kéo được một chú là cả xóm ra xem mặt. |
| Tôm Hùm Bông | `tom-hum-bong` | Quý | 25 - 55 | 2.100 | `ran-san-ho` | Rất nặng, giật lùi gắt gao bằng đuôi, lực căng dây cao | Hoàng đế giáp xác biển sâu, râu dài vỏ bóng bảy màu lấp lánh. |
| Thần Rùa Biển | `than-rua-bien` | Huyền Thoại | 90 - 180 | 9.900 | `ran-san-ho` (chỉ sự kiện) | Lực kéo thâm hậu, trôi chậm rãi uy nghi, cửa sổ giật ngắn | Cụ rùa trăm tuổi ghé thăm rạn san hô, mang lại may mắn cho cả làng chài. |
| Dép Lào Dạt Bờ | `dep-lao-dat-bo` | Rác | null | 4 | `song-bo` | Nằm im dưới cát, kéo nhẹ | Chiếc dép lào màu xanh bộ đội, ai đi tắm biển đánh rơi trôi dạt vào đây. |
| Phao Xốp Cũ | `phao-xop-cu` | Rác | null | 5 | `ghenh-da`, `cau-cang` | Nổi lềnh bềnh, phao nhấp nhô nhẹ | Mẩu phao cứu sinh của tàu đánh cá trôi dạt qua bao mùa bão. |
| Vỏ Ốc Biển | `vo-oc-bien` | Rác | null | 7 | `ran-san-ho` | Nặng trĩu cát, không nhúc nhích | Vỏ ốc xà cừ óng ánh, áp vào tai nghe tiếng sóng biển rì rào. |

## 6. NPC có việc làm, bán hàng

| NPC | Vị trí | Nghề nghiệp / Vai trò | Hoạt động / Cửa hàng |
| --- | --- | --- | --- |
| Chú Năm Hải Sản | Trước quán phía tây bắc (500, 260) | Chủ quán hải sản tươi sống | Thu mua cá biển tươi sống tại chỗ (giá đúng giá chợ); bán lẩu cá bớp nạp năng lượng |
| Anh Phong Cứu Hộ | Bãi cát phía nam gốc kè (545, 740) | Đội trưởng cứu hộ bờ biển | Chòi canh cờ hiệu biển êm; giao việc ngày "tuần tra an toàn biển", cảnh báo vùng nước sâu |
| Chị Ngọc Bến Thúng | Lối xuống bến thúng (565, 820) | Ngư dân chèo thúng | Bán mồi biển đặc sản: mồi mực tươi, mồi tép biển; ý tưởng thuê thúng chỉ triển khai khi có cơ chế lái |
| Bác Sáu Nhặt Rác | Trước trạm phía tây (220, 565) | Tình nguyện viên môi trường | Đổi rác biển (dép lào, phao xốp, vỏ ốc) lấy quà (xu, mồi câu, vỏ sò phong thủy) |
| Bác Tài Cầu Phố | Gần điểm tới phía tây bắc (195, 100) | Xe ôm làng chài | Đứng đón khách từ Phố Cầu Son sang; kể chuyện truyền thuyết biển đảo |

## 7. Sự sống & Chuyển động

- Con vật: Đàn chim hải âu chao lượn trên nền trời và đậu nghỉ trên bãi cát; dã tràng xe cát thoăn thoắt bò ven mép sóng; cua đá nhỏ bò lấp ló trong hốc ghềnh đá.
- Chuyển động cảnh quan: Sóng biển nhấp nhô vỗ bờ cát theo nhịp thở đại dương; bọt sóng trắng dập dềnh quanh chân vách ghềnh đá đen; cờ hiệu đỏ sao vàng trên chòi cứu hộ phất phới; bầy thuyền thúng bập bềnh theo từng con sóng.
- Điểm nghỉ chân tương tác: Các dãy chòi dù che nắng lợp lá dừa trên bãi cát; ghế đá nghỉ chân ven đường dạo rợp bóng dừa; mỏm đá ngắm cảnh bên hải đăng Mũi Ghềnh.

## 8. Sự kiện: Sáng sớm ra khơi

- Thời gian: Diễn ra mỗi 15 phút, kéo dài 2 phút 30 giây (báo trước 60 giây qua loa phát thanh làng chài).
- Bối cảnh: Tiếng còi tàu và chuông cảng ngân vang báo hiệu đoàn thuyền đánh cá trở về trong ánh bình minh rạng rỡ.
- Hiệu ứng lên cá trong giờ sự kiện:
  - Tại `song-bo`: Cá Trích Biển và Cá Nục Gai xuất hiện dày đặc, cắn câu nhanh gấp 3 lần bình thường.
  - Tại `cau-cang` & `ran-san-ho`: Tỷ lệ cắn câu của Mực Ống Tươi và Tôm Hùm Bông tăng gấp đôi.
  - Tại `ran-san-ho`: Huyền thoại Thần Rùa Biển bơi ngang qua rạn đá; chỉ trong khung giờ này mới có thể cắn câu Thần Rùa Biển.
- Không vi phạm luật thế giới ban ngày: Sự kiện tái hiện khung cảnh ban mai nhộn nhịp của làng chài Việt Nam mà không dùng cảnh đêm tối.

## 9. Kinh tế & Cần phù hợp

- Thu nhập mục tiêu (ước tính mô phỏng Cần Máy và mồi giun/tép):
  - Sóng bờ cát: khoảng 220 đến 280 xu/phút (chỗ câu thư giãn, gom cá Thường và rác đổi quà).
  - Ghềnh đá đen: khoảng 380 đến 460 xu/phút (cá Khá và Hiếm kéo nặng).
  - Cầu cảng biển sâu: khoảng 520 đến 650 xu/phút (khu vực thu nhập cao nhất, săn cá ngừ đại dương và cá bớp).
  - Rạn san hô: khoảng 450 đến 580 xu/phút (trong giờ sự kiện có thể đạt trên 800 xu/phút nếu gặp cụ rùa).
- Cần câu khuyến nghị:
  - Cần Tre: Câu được ở sóng bờ cát và rạn san hô cạn; khi gặp cá Mú, cá Bớp hoặc cá Ngừ sẽ rất dễ đứt dây nếu không nhả khéo.
  - Cần Máy (hoặc Cần Máy nâng cấp): Hoàn toàn phù hợp cho toàn bộ các vùng nước của Bãi Biển.
  - Cần Nam Châm: Rất thích hợp để gom rác biển và vỏ ốc quý đổi quà tại trạm Bác Sáu.
- Thẻ Bản đồ gợi ý: Cấp độ gợi ý Cấp 8, Hợp Cần Máy (hoặc Cần Biển sau này).

## 10. Nối map & Cổng đi lại

- Cổng Cầu Phố: Nối trực tiếp từ mép nam Phố Cầu Son (rào chắn đang sửa ở Cầu Phố được tháo dỡ).
- Cơ chế qua cổng: Người chơi bước qua cổng Cầu Phố ở mép tây (x=0 đến 45, y=55 đến 145) để chuyển map qua màn xe buýt dạo biển ("Đang tới Bãi Biển làng chài...").
- Điểm xuất hiện (spawn): Đặt tại (250, 100), bên trong đường vào rộng 100 ô, không đè lên NPC bác tài.
- Đi nhanh: Sau khi đã đặt chân tới Bãi Biển một lần, người chơi có thể mở Bản đồ để "Đi nhanh tới" tự do không tốn phí.
- Đúng luật giao thông mở của game: Không khoá đường bộ bằng cấp độ, tiền xu hay vé; mọi người chơi đều có thể đi bộ sang ngắm biển bất kỳ lúc nào.

## 11. Vật cần vẽ vào thư viện chung

- Vật thư viện chung (`map/thu-vien/` dùng lại cho các map sau):
  - Cây dừa nghiêng ven biển, rặng cây phi lao chắn cát.
  - Thuyền thúng nan tròn đan tre trét chai, mái chèo gỗ.
  - Chòi dù che nắng lợp lá dừa, ghế xếp bãi biển.
  - Bồn hoa dừa cạn, thảm rau muống biển hoa tím.
  - Chòi canh cứu hộ gỗ có còi báo và cờ hiệu.
  - Hòm gỗ đựng cá ướp đá, sọt tre đựng cá làng chài.
- Vật riêng của Bãi Biển:
  - Ngọn hải đăng Mũi Ghềnh (gạch đá trắng đỏ cao khoảng 180 ô).
  - Bờ kè chắn sóng đá rộng 140 ô và sân hải đăng bo tự nhiên; không giữ cầu cảng chữ T của bố cục đã bỏ.
  - Vách ghềnh đá đen sóng biển (khối đá bazan ven biển sắc nhọn).
  - Quán hải sản mái lá Chú Năm.

## 12. Câu hỏi cho người dùng duyệt

1. Bố cục mới đất trái, biển phải, kè đá nối ra hải đăng có đúng ý không?
   Giữ cỡ 1792x1024 ô để đường từ xóm chài ra biển đủ dài mà không trải thêm một dải biển trống.
2. Tên gọi map chốt là "Bãi Biển" hay tên địa danh cụ thể như "Bãi Nam Ô", "Bãi Mũi Né", "Biển Rạng"?
   Khuyến nghị: Tên gọi "Bãi Biển" mộc mạc, gần gũi đúng tinh thần Xóm Câu.
3. Bến thúng trong vịnh kín gió phía nam kè có phù hợp không?
   Phác thảo giữ bến gỗ cố định để đi và đứng câu; thúng neo là cảnh, chưa tạo tính năng chèo thuyền.
4. Sự kiện ban ngày "Sáng sớm ra khơi" (thay vì câu mực đêm vi phạm luật ban ngày) có đủ hào hứng không?
   Khuyến nghị: Rất phù hợp, vừa giữ đúng luật ánh sáng ấm ban ngày, vừa tái hiện nét đẹp văn hóa chợ cá sớm của người Việt.
5. Về loài đặc biệt: Thần Rùa Biển (Huyền Thoại) hay muốn thêm loài Thần Thoại như "Cá Voi Lưng Gù Khổng Lồ" (Cá Ông biển)?
   Khuyến nghị: Thần Rùa Biển hiền hòa bơi qua rạn san hô rất hợp với quy mô map; Cá Ông có thể dành cho sự kiện đi tàu khơi xa sau này.

## 13. Chỗ còn yếu / Rủi ro mở

- Biển chiếm phần lớn phía đông: Khi dựng thật cần soi camera tại đầu kè, giữ cả hải đăng, sân đá và sóng trong khung, không để phần chơi trở thành một màn nước trống.
- Hiệu ứng sóng biển vỗ bờ: Cần thiết kế gạch bọt sóng trắng nhấp nhô theo chu kỳ nhẹ máy, tránh tốn quá nhiều draw call trên điện thoại.
- Độ dốc bãi cát: Cần phân biệt rõ bằng 2-3 tông màu cát vàng sáng và cát ướt ven sóng để người chơi nhận biết ranh giới an toàn khi đứng câu.
