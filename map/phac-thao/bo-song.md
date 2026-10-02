# Bờ Sông v2: cầu khỉ, nhà sàn, xuồng ba lá, nước lớn nước ròng

Phác thảo để duyệt bố cục (đơn vị px thế giới bản cũ, 1 ô map v2 bằng khoảng 1,74 px); bản phác thảo v1 đã xoá, còn trong git ở mốc `truoc-chuan-hoa`.
Sơ đồ: `bo-song.png`; ảnh không khí: `bo-song-khong-khi.png` (chỉ để cảm nhận); xem cả 3 map: `tong-quan.png`.

## 1. Chủ đề và cảnh biểu tượng

- Chủ đề: bờ sông miền Tây, cá to, câu lâu, nhịp sống theo con nước.
- Cảnh biểu tượng: cầu khỉ bắc qua rạch ngay lối vào, rồi nhà sàn có cầu tàu, xuồng ba lá và ghe chợ nổi neo quanh bến gỗ dài.
- Ảnh không khí vẽ cầu khỉ thành cầu ván có tay vịn; khi vẽ thật phải là cầu khỉ một cây tre, tay vịn tre.

## 2. Cỡ map

- 3200x1700 px thế giới, khoảng 1,9 x 1,8 màn 1672x941; bản cũ 3600x2000, nay còn 76% diện tích.
- Sông chiếm khoảng 40% chiều cao phía dưới, là chỗ câu chính và chặn mép dưới.
- Đi lại giữa các map chủ yếu bằng nút chuyển map nhanh trong GUI, nên thời gian đi bộ từ cổng tới bến đò không còn là ràng buộc.

## 3. Các khu

| Khu | Vị trí | Có gì |
| --- | --- | --- |
| Quán cà phê võng | trên trái | chòi lá, 6 võng, dừa nước, chị Út chủ quán |
| Rạch và cầu khỉ | trái | rạch chảy từ mép trên ra sông; cầu khỉ ở lối chính, cầu ván ở lối vòng phía trên |
| Nhà sàn | giữa | nhà sàn có võng, giàn bông giấy, cầu tàu riêng ra sông |
| Bến gỗ dài | giữa dưới | bến chữ T ra vùng nước sâu, 2 ghe chợ nổi neo bên đông |
| Xuồng neo | giữa phải | 3 xuồng ba lá neo vuông góc bờ, có ván bước xuống |
| Bãi bùn | phải | bãi bùn có lỗ hang, thòi lòi, cò, trâu dằm sình; nước lớn thì ngập |
| Bến đò ghe lớn | mép phải | cổng `ben` đi Ven Biển, trạng thái `dong-tam` ("Đò chưa chạy") |
| Vườn | trên phải | vườn xoài và chòi lá ông Sáu, vườn dừa, chuồng vịt |

- Đường đất ven sông rộng 160 px; lối ven bờ 150 px nối nhà sàn, bến gỗ, xuồng, bãi bùn.
- Cầu khỉ vẽ hẹp nhưng vùng đi được vẫn rộng 140 px; nhân vật đi chậm và lắc lư khi qua.
- Mép trên chặn bằng vườn dừa, bụi tre, hàng rào; mép dưới là sông lớn.

## 4. Chỗ câu: 40 chỗ, 6 kiểu

| Kiểu | Số chỗ | Nhóm cá gợi ý |
| --- | --- | --- |
| Cầu khỉ và bờ rạch | 6 | cá lóc, cá rô: rạch nước chảy |
| Bờ lục bình | 3 | tôm càng xanh, lục bình trôi |
| Cầu tàu nhà sàn | 6 | cá tra, thát lát cườm |
| Bến gỗ dài | 14 | cá tra, cá linh; 4 chỗ đầu bến nước sâu: Cá Hô, cá leo |
| Xuồng ba lá neo | 6 | cá linh theo đàn, tôm càng xanh |
| Bãi bùn | 5 | lươn lẹo, chạch lấu, bống tượng (khi nước ròng) |

- Chỗ kề nhau cách 80-110 px; 2 chỗ đứng trên cầu khỉ cho vui, người khác vẫn đi qua được.
- Khi nước lớn, 5 chỗ bãi bùn lùi lên mép bờ phía trên.

## 5. NPC có việc làm

- Chị Út: chủ quán cà phê võng.
- Ông Sáu Ghe: bán trái cây và mồi trên ghe chợ nổi neo cạnh bến gỗ.
- Cô Bảy: phơi đồ, hát vọng cổ trên nhà sàn.
- Anh Hai: đứng xuồng quăng chài ngoài sông.
- Tụi nhỏ: nhảy sông tắm ở đầu lối ven bờ.

## 6. Sự sống

- Con vật: đàn vịt bơi, vịt chạy đồng trong vườn, cò trắng và thòi lòi ở bãi bùn, trâu dằm sình, chuồn chuồn.
- Chuyển động nền: lục bình trôi, xuồng trôi ngang, chài bung ra rồi kéo về, dừa nước đung đưa, gợn nước gạch trắng.
- Chỗ ngồi chơi: 6 võng ở quán, sàn nhà sàn ngồi thõng chân, đầu bến gỗ.

## 7. Sự kiện: Nước lớn, nước ròng

- Chu kỳ 20 phút: 10 phút nước lớn, 10 phút nước ròng.
- Nước lớn: bãi bùn ngập, Cá Hô vào gần đầu bến gỗ, tỉ lệ cá to tăng.
- Nước ròng: bãi bùn lộ ra, câu được lươn, chạch, bống tượng, thấy thòi lòi và cua bò.
- Làm bằng một lớp nước động phủ riêng vùng bãi bùn, không bake hai bản nền.

## 8. Vật mới cần vẽ

- Cầu khỉ một cây tre có tay vịn, cầu ván qua rạch (vẽ vào nền).
- Cầu tàu nhà sàn, bến gỗ dài chữ T, bến đò nhỏ (vẽ vào nền từ ô ván gỗ, thêm cọc dọc mép).
- Quán cà phê võng: chòi lá, võng.
- Ghe chợ nổi chở dừa, xoài, chuối, có cây bẹo treo hàng; ghe lớn ở bến đò.
- Bãi bùn có lỗ hang, vệt bùn ướt (ô chất liệu `bun` đã có, thêm lỗ hang).
- Con vật động: thòi lòi, cò, trâu dằm sình, vịt, chuồn chuồn; người quăng chài.
- Dùng lại: `nha-san`, `xuong-ba-la`, `luc-binh`, `cay-ban`, `dua-nuoc`, `choi-rom`, `coc-go`, `lo-dan`, `bang-chi-duong-go`, bụi tre, hàng rào tre.

## 9. Câu hỏi cho người dùng

1. Cầu khỉ ở lối chính (đi chậm, lắc lư) và một lối vòng qua cầu ván phía trên, có ổn không?
2. Nước lớn, nước ròng 20 phút một chu kỳ, hay theo giờ thật trong ngày?
3. Ghe chợ nổi bán mồi thật cho người chơi, hay chỉ bán đồ ăn trang trí?
4. 4 chỗ câu nước sâu ở đầu bến cho Cá Hô có đủ không?
5. Cỡ 3200x1700 có ổn không?
