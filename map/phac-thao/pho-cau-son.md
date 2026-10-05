# Phố Cầu Son: phố hồ, chợ đồ và bến sông

Phác thảo để duyệt bố cục, đơn vị là ô của lưới map (1 ô = 1 pixel nhân vật, người cao khoảng 57 ô, một màn 960x540 ô).
Sơ đồ: `pho-cau-son.png` (dựng từ `pho-cau-son.json` bằng `map/cong-cu/ve_phac_thao.py`).
Ảnh không khí: `pho-cau-son-khong-khi.png`, chỉ để cảm nhận màu và chất; ảnh AI vẽ dày đồ hơn map thật, map thật thoáng như Bến Cây Gạo.

## 1. Chủ đề và cảnh biểu tượng

- Chủ đề: thị trấn ven hồ buổi sáng, nơi người chơi ra phố mua sắm, khoe đồ và câu cá giữa phố.
- Đây là map "chợ" của game: mọi cửa hàng của NPC bán đồ (cần, đồ mặc, bạn đồng hành, xe, sau này nội thất) gom về một dãy phố.
- Cảnh biểu tượng: Cầu Son đỏ cong vồng nối bờ hồ liễu rủ ra đảo tháp cổ giữa hồ.
- Nhìn là nhớ: dãy nhà ống mái hiên sọc sặc sỡ phía trên, mặt hồ xanh có thuyền đạp vịt trắng, đài phun nước giữa quảng trường.

## 2. Cỡ map

- 1792x1024 ô, khoảng 1,9 x 1,9 màn; rộng hơn Bến Cây Gạo (1504x864) vì có dãy cửa hàng.
- Nhà quay mặt xuống dưới (hợp góc nhìn 3/4); mép trên chặn bằng dãy nhà, mép dưới bằng sông.
- Đi bộ (126 ô/giây): trạm xe buýt tới đài phun nước khoảng 9 giây, tới showroom xe khoảng 12 giây.
- Một màn đứng ở spawn thấy cùng lúc Cầu Son, đảo tháp, đài phun nước, quầy cá và chân dãy phố.

## 3. Các khu

| Khu | Vị trí | Có gì |
| --- | --- | --- |
| Dãy phố cửa hàng | mép trên | 5 nhà ống: cà phê vỉa hè, tiệm đồ câu, shop thời trang, tiệm thú cưng, một nhà cửa cuốn "sắp khai trương"; chung cư cũ làm nền |
| Showroom Xe Phố Son | trên phải | nhà to góc phố, xe máy, xe đạp xếp hàng trước cửa |
| Phố đi bộ | dưới dãy phố | lối chính rộng 130 ô chạy ngang cả map, đèn cổ, ghế đá, không có xe chạy |
| Hồ Son | trái giữa | hồ bầu dục, lối dạo lát gạch vòng quanh rộng khoảng 65 ô, liễu rủ, đảo tháp cổ, Cầu Son |
| Quảng trường | phải giữa | sân đá tròn, đài phun nước, bồn cây, chim bồ câu, bảng thi câu |
| Bến xe khách | mép phải | xe khách đậu, mái chờ, cổng lên Đồi Thông |
| Quầy Cá Phố | giữa dưới | ki-ốt thu mua cá ngay trên đường ven sông |
| Đường ven sông | mép dưới | bờ kè có lan can, bến tàu buýt sông, Cầu Phố bằng thép bắc qua sông |

- Mép trái: trạm xe buýt về Bến Cây Gạo ở đầu phố đi bộ.
- Cầu Phố chạy ra mép dưới, đầu cầu có rào "đang sửa"; sau này mở thành đường sang Bãi Biển.
- Cây dồn ra rìa và quanh hồ; quảng trường, phố đi bộ để trống cho 20-30 người đi lại.

## 4. Vùng câu: khoảng 91 chỗ, 6 kiểu

Đứng ở chỗ đi được, cách mép nước không quá 30 ô là câu được (AGENTS.md mục 7); số chỗ tính theo hai người kề nhau cách 46 ô.

| Kiểu | Số chỗ | Nhóm cá gợi ý |
| --- | --- | --- |
| Bờ hồ | ~30 | chép, rô phi công, trắm cỏ ăn chay; dép tổ ong, heo đất mẻ tai |
| Cầu Son | ~6 | cá koi đại gia (Quý), cá vàng mắt lồi |
| Đảo tháp | ~6 | rùa tai đỏ lì lợm, cá chép hoá rồng (Huyền Thoại) |
| Đài phun nước | ~7 | mới: đồng xu ước nguyện, vé số trật (rác vui); cá vàng mắt lồi |
| Bờ kè sông | ~32 | cá tra, trê trâu, mới: cá lau kiếng; bánh xe đạp cong, nón bảo hiểm nứt |
| Cầu Phố, bến tàu | ~10 | lăng đuôi đỏ, cá hô khổng lồ (Quý) |

- Phần lớn cá dùng lại từ Ao Làng (cá hồ) và Bờ Sông (cá sông), vì hai map đó đang tạm gác.
- Mỗi kiểu là một loại nước riêng trong JSON (`ho`, `dao`, `dai-phun`, `song`...), bảng cá theo loại nước như Bến Cây Gạo.

## 5. NPC có việc làm, bán hàng

| NPC | Ở đâu | Việc | Bán |
| --- | --- | --- | --- |
| Chú Bảy | cà phê vỉa hè | pha cà phê phin | đồ uống (để ngồi chơi, sau này có thể tăng may mắn) |
| Anh Tuấn | tiệm đồ câu | thử cần trước cửa | cần, mồi, phao |
| Cô Mai | shop thời trang | treo áo lên móc | đồ mặc |
| Bé Na | tiệm thú cưng | chơi với mèo | bạn đồng hành |
| Chị Hai | showroom xe | lau xe | xe đạp, xe máy (tính năng sau) |
| Cô Ba | đẩy xe bánh mì quanh quảng trường | rao bánh mì | mồi bánh mì |
| Bà Sáu | quầy Cá Phố | cân cá | thu mua cá; mỗi ngày một loài "đặc sản" giá cao |
| Ông Tư | lối dạo bên hồ | tập dưỡng sinh | (nói câu meme về cá) |
| Bác tài xe khách | bến xe khách | đứng cạnh xe | cổng đi Đồi Thông |

- Nhà cửa cuốn "sắp khai trương" giữ chỗ cho cửa hàng sau này (nội thất, nhà riêng).
- Đồ riêng của NPC không bán cho người chơi (AGENTS.md mục 5).

## 6. Sự sống

- Con vật: chim bồ câu ở quảng trường (bay lên khi người đi gần), mèo ngủ trên ghế đá, cá chép quẫy mặt hồ.
- Chuyển động nền: thuyền đạp vịt trôi chậm trên hồ, tàu buýt sông cập bến 10 phút một lần, nước phun, liễu đung đưa.
- Chỗ ngồi chơi: bàn ghế nhựa cà phê vỉa hè, ghế đá quanh hồ và quảng trường, bậc đài phun nước.
- Xích lô chỉ đậu làm cảnh (không có người kéo vẽ sẵn).

## 7. Sự kiện: Thi câu Hồ Son

- Mỗi 15 phút, loa trên bảng thi câu báo mở vòng thi 3 phút.
- Ai câu được cá chép nặng nhất ở hồ thì thắng; bảng thi câu hiện 3 người dẫn đầu, thưởng xu và danh hiệu tuần.
- Khác Bến Cây Gạo (sự kiện cá kéo về), ở phố là sự kiện thi đấu, hợp với nơi đông người.

## 8. Nối map

- Trạm xe buýt (mép trái) và Bến Cây Gạo: cổng đường; bảng ở Bến Cây Gạo đổi từ "Ao Làng" thành "Phố Cầu Son".
- Bến xe khách (mép phải): cổng bến, bấm để lên Đồi Thông Thác Bạc; sau này thêm điểm đến khác.
- Cầu Phố (mép dưới): sau này sang Bãi Biển, giờ chặn rào "đang sửa".

## 9. Vật cần vẽ: vào thư viện vật chung để map sau dùng lại

- Nhà ống mặt tiền ghép mô-đun (thân, mái hiên sọc, biển không chữ, cửa) 5 màu; nhà cửa cuốn; chung cư cũ; showroom xe.
- Xe máy, xe đạp trưng bày; xe khách, mái chờ; xích lô đậu.
- Đèn đường cổ, ghế đá, bồn cây, bồn hoa, thùng rác, lan can bờ kè, bàn ghế nhựa.
- Liễu rủ, cây sấu, cây bàng (cây lớn, cây nhỏ).
- Đài phun nước, tháp cổ, Cầu Son (vẽ vào nền), Cầu Phố thép (vẽ vào nền), bến tàu nổi.
- Ki-ốt cá, xe bánh mì, bảng thi câu.
- Con vật, chuyển động: chim bồ câu, mèo, thuyền đạp vịt, tàu buýt sông.
- Dùng lại từ Bến Cây Gạo: bụi hoa giấy, bụi xanh, sen, cỏ lau.

## 10. Câu hỏi cho người dùng

1. Cầu Son đỏ và đảo tháp làm biểu tượng phố có được không, hay muốn biểu tượng khác (nhà hát, chợ, tháp đồng hồ)?
2. Dãy 5 cửa hàng (cà phê, đồ câu, thời trang, thú cưng, sắp khai trương) và showroom xe có đúng ý không, muốn thêm cửa hàng gì?
3. Xe mua ở showroom để làm gì: chỉ trang trí, chạy nhanh hơn trong map, hay để đi map xa?
4. Có muốn câu ở đài phun nước (ra đồng xu, vé số cho vui) không?
5. Sự kiện Thi câu Hồ Son 15 phút một lần có hợp không?
