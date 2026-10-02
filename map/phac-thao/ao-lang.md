# Ao Làng v2: đình làng, cây đa, thủy đình múa rối nước, chợ cá Bà Năm

Phác thảo để duyệt bố cục (đơn vị px thế giới bản cũ, 1 ô map v2 bằng khoảng 1,74 px); bản phác thảo v1 đã xoá, còn trong git ở mốc `truoc-chuan-hoa`.
Sơ đồ: `ao-lang.png`; ảnh không khí: `ao-lang-khong-khi.png` (chỉ để cảm nhận); xem cả 3 map: `tong-quan.png`.

## 1. Chủ đề và cảnh biểu tượng

- Chủ đề: trung tâm làng, nơi đông người nhất, có chợ cá để bán cá và hội làng.
- Cảnh biểu tượng: thủy đình mái đỏ đứng giữa ao sen, cầu cuốn đá nối từ sân đình xuống thủy đình.
- Kèm theo: đình làng mái cong ở trên, cây đa cổ thụ trùm giếng làng ở góc trái, chợ cá mái lá ở góc phải.

## 2. Cỡ map

- 3000x1800 px thế giới, khoảng 1,8 x 1,9 màn 1672x941; bản cũ 3600x2400, nay còn 63% diện tích.
- Ao khoảng 1180x660 vừa trọn một màn: đứng ở thủy đình thấy cả vòng ao và sân đình, chợ cá và cây đa nằm ngay ngoài mép màn.
- Đi lại giữa các map chủ yếu bằng nút chuyển map nhanh trong GUI, nên thời gian đi bộ từ cổng tới cổng không còn là ràng buộc.
- Cổng đi bộ vẫn giữ để xóm liền mạch; lối từ cổng trái sang cổng phải vòng qua ao, khoảng 3600 px.

## 3. Các khu

| Khu | Vị trí | Có gì |
| --- | --- | --- |
| Đình làng | giữa trên | đình mái cong, sân gạch, hai cột trụ, trống đình, cờ hội, đèn lồng |
| Cây đa, giếng | trên trái | cây đa có rễ phụ, giếng mái ngói (chỗ câu bí mật Cá Bống Của Tấm), ghế đá |
| Ao sen và thủy đình | giữa | ao viền đá, góc sen bờ tây, thủy đình trên nước, cầu cuốn đá, sân rối nước |
| Bến giặt, cống đá | bờ nam | bậc đá giặt đồ, cống đá thoát nước ra mương, hang cua cạnh cống |
| Chợ cá Bà Năm | trên phải | 2 sạp mái lá, chòi Bà Năm, thúng cá, cân, ghế nhựa đỏ, cột loa phường |
| Nhà, vườn | hai bên | nhà ngói bên trái, nhà Bà Năm có giàn trầu bên phải, vườn rau, đống rơm |

- Lối đá vòng ao rộng 150 px, liền mạch; lối đất 160 px từ cổng trái và ra cổng phải dọc mương.
- Mép trên chặn bằng mái ngói làng và lũy tre, mép dưới bằng hàng rào tre, bụi hoa, ruộng lúa.

## 4. Chỗ câu: 40 chỗ, 7 kiểu

| Kiểu | Số chỗ | Nhóm cá gợi ý |
| --- | --- | --- |
| Bờ đá bắc | 10 | rô đồng, sặc rằn: cá thường |
| Cầu cuốn đá | 4 | cá chép (Khá) |
| Hiên thủy đình | 7 | chép, diêu hồng; giờ rối nước dễ ra cá Khá trở lên |
| Góc sen bờ tây | 6 | trê trâu, rô phi công (đặc biệt) |
| Bến giặt đá | 4 | sặc rằn, ba ba (Hiếm), nón lá thủng |
| Bờ đông | 6 | diêu hồng, cá hường |
| Cống đá, hang cua | 3 | cua càng máy xúc (Quý), điện thoại cục gạch vàng |

- Giếng làng là chỗ câu bí mật riêng, không tính vào 40.
- Chỗ kề nhau cách 80-100 px; bốn góc ao chừa trống cho lối đi.

## 5. NPC có việc làm

- Bà Năm: rao bán cá, mua cá của người chơi.
- Ông Từ: quét sân đình, đánh trống báo giờ rối nước.
- Cô Hai: giặt đồ ở bến giặt.
- Các cụ: ngồi ghế đá gốc đa uống trà, kể chuyện cá to.
- Trẻ con: chơi ô ăn quan trên sân đình.
- Chú Tễu và bạn rối: diễn trước thủy đình theo giờ.

## 6. Sự sống

- Con vật: mèo mướp rình cá ở chợ, chó vàng, gà, đàn vịt trong mương, chuồn chuồn và bướm quanh sen.
- Chuyển động nền: sen đung đưa, lá đa rơi, cờ hội phấp phới, khói nhang ở đình, con rối nhô lên mặt nước.
- Chỗ ngồi chơi: ghế đá gốc đa, bậc đình, ghế nhựa đỏ ở chợ, ghế băng ven ao.

## 7. Sự kiện: Giờ rối nước

- Mỗi 30 phút ông Từ đánh trống, rối nước diễn 3 phút trên sân rối nước trước thủy đình.
- Trong lúc diễn, cá nổi lên xem: chỗ câu quanh thủy đình cắn nhanh và dễ ra cá Khá trở lên.
- Phụ: phiên chợ, loa phường báo một loài Bà Năm mua giá gấp rưỡi trong ngày.

## 8. Vật mới cần vẽ

- Đình làng mái cong (rộng khoảng 600 px), trống đình, cờ hội, đèn lồng.
- Thủy đình trên nước (mái đỏ, cột gỗ), con rối động (chú Tễu, rồng, nông dân).
- Cầu cuốn đá, bến giặt đá, cống đá, hang cua (vẽ vào nền).
- Cây đa cổ thụ có rễ phụ (cao khoảng 400 px), ghế đá.
- Sạp cá mái lá, thúng cá, cân, mẹt.
- Nhà ngói đỏ cao đúng mốc 300-380 px.
- Con vật động: mèo, chó, gà, vịt, chuồn chuồn, bướm.
- Dùng lại: `gieng-lang`, `cot-loa-phuong`, `choi-rom`, `ghe-nhua-do`, `ghe-bang-go`, `bang-chi-duong-go`, cây xoài, cây bàng, bụi tre, hàng rào tre.

## 9. Câu hỏi cho người dùng

1. Thủy đình múa rối nước giữa ao làm cảnh biểu tượng có được không, hay muốn cảnh khác?
2. Đình làng chỉ để trang trí, hay sau này vào được bên trong (cổng `cua`)?
3. Giờ rối nước 30 phút một lần có quá dày hay quá thưa?
4. Chợ cá ở góc trên phải, sát đường làng, có ổn không?
5. Cỡ 3000x1800 có ổn không, hay muốn thu thêm?
