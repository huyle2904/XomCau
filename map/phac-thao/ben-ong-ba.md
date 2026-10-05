# Bến Cây Gạo v2: bến đò và quán nước Ông Ba

Phác thảo để duyệt bố cục (đơn vị px thế giới bản cũ, 1 ô map v2 bằng khoảng 1,74 px); bản phác thảo v1 đã xoá, còn trong git ở mốc `truoc-chuan-hoa`.
Sơ đồ: `ben-ong-ba.png`; ảnh không khí: `ben-ong-ba-khong-khi.png` (chỉ để cảm nhận); xem cả 3 map: `tong-quan.png`.

## 1. Chủ đề và cảnh biểu tượng

- Chủ đề: bến đò đầu xóm buổi sáng, nơi người mới gặp Ông Ba và học câu cá.
- Cảnh biểu tượng: cây gạo hoa đỏ trùm quán nước lá của Ông Ba, ngay trên bến đá bậc có đò ngang cập bến.
- Nhìn là nhớ: mảng đỏ của cây gạo giữa màu xanh, hoa gạo rơi trên sân đất, đò mái lá trên sông.

## 2. Cỡ map

- 2600x1500 px thế giới, khoảng 1,6 x 1,6 màn 1672x941; bản cũ 4200x2100, nay còn 44% diện tích.
- Bỏ hồ to và bãi cỏ trống; nước là con sông chạy dọc mép dưới, vừa là chỗ câu vừa chặn mép.
- Đi bộ (135 px/giây): spawn tới Ông Ba khoảng 2 giây, tới bến đá khoảng 2 giây, tới cổng khoảng 10 giây.
- Đi lại giữa các map chủ yếu bằng nút chuyển map nhanh trong GUI; cổng tre vẫn giữ để xóm liền mạch và để người mới biết đường sang Ao Làng.
- Một màn đứng ở spawn thấy cùng lúc cây gạo, quán nước, bến đá, đò, cầu tre và mương ruộng.

## 3. Các khu

| Khu | Vị trí | Có gì |
| --- | --- | --- |
| Nhà Ông Ba | trên trái | nhà lá, sân phơi thóc, chuồng gà, vườn rau, khói bếp |
| Quán nước và cây gạo | giữa | quán lá, 8 ghế đẩu, chõng tre, chiếu cờ tướng dưới gốc gạo, spawn ngay trước quán |
| Bến đá bậc | giữa dưới | bậc đá xuống sông, đò ngang cập bên phải bậc |
| Ruộng lúa | trên phải | ruộng có bờ đi được, mương ruộng chạy dọc lối chính, trâu, cò |
| Chòi vá lưới | trái giữa | chòi lá, giàn phơi lưới, chú Tư Lưới bán giun |
| Sông | mép dưới | cầu tre câu, 2 xuồng neo có ván, bờ cỏ lau, bờ bên kia là bãi ngô và tre |
| Cổng tre mái lá | mép phải | cuối lối đất, bảng chỉ đường "Ao Làng" |

- Lối đất chính rộng 160 px, có một khúc cong qua sân quán; lối ven sông rộng 150 px nối chòi lưới, bến đá, cầu tre.
- Mép trên chặn bằng lũy tre và vườn chuối, hai bên bằng bụi tre, mép dưới bằng sông.

## 4. Chỗ câu: 30 chỗ, 5 kiểu

| Kiểu | Số chỗ | Nhóm cá gợi ý |
| --- | --- | --- |
| Bến đá bậc | 5 | rô đồng, bảy màu: dễ, dành cho người mới |
| Cầu tre câu | 7 | lòng tong, lìm kìm: cá mặt nước, cắn nhanh |
| Xuồng neo giữa dòng | 4 | mè vinh (Khá); rác hay mắc lưỡi |
| Bờ mương ruộng | 7 | lia thia võ sĩ (đặc biệt), rô đồng |
| Bờ cỏ lau | 7 | rô đồng, dép tổ ong, lon móp |

- Chỗ kề nhau cách 80-100 px; cầu tre rộng 140 px, hai hàng chỗ câu cách nhau 100 px.
- Mỗi kiểu chỗ câu là một vùng câu riêng trong JSON, nên bảng cá theo kiểu không cần cơ chế mới.

## 5. NPC có việc làm

- Ông Ba: chủ quán nước, rót chè, tặng Cần Tre và 20 giun.
- Chú Tư Lưới: ngồi vá lưới ở chòi, bán giun và mồi.
- Bác lái đò: chèo đò ngang qua lại giữa bến đá và bờ bên kia.
- Cụ Tám và cụ Chín: đánh cờ tướng dưới gốc gạo, thỉnh thoảng nói câu meme về cá.
- Bé Bin: chăn trâu trên bờ ruộng.

## 6. Sự sống

- Con vật: đàn vịt bơi theo hàng trên sông, gà mẹ gà con ở sân, trâu và cò ở ruộng, chó vàng ngủ dưới gốc gạo, chuồn chuồn trên mương.
- Chuyển động nền: khói bếp, hoa gạo rơi, đò chạy, lúa gợn theo gió, gợn nước gạch trắng.
- Chỗ ngồi chơi: 8 ghế đẩu và chõng tre ở quán, chiếu cờ (2 người chơi, 4 người đứng xem), bậc đá bến.

## 7. Sự kiện: Đò cập bến

- Mỗi 10 phút đò ngang cập bến đá, Ông Ba gõ kẻng báo.
- Trong 2 phút sau đó, lòng tong kéo về bến đá và cầu tre, cắn nhanh gấp đôi.
- Người mới học được nhịp "đợi sự kiện" ngay ở map đầu.

## 8. Vật mới cần vẽ

- Cây gạo hoa đỏ (cao khoảng 380 px) và hoa gạo rơi (bake vào nền).
- Quán nước lá: quầy, ấm chè, nải chuối treo, ghế đẩu, bàn thấp, chõng tre.
- Chiếu cờ tướng.
- Đò ngang có mái lá (dài khoảng 300 px), có người chèo.
- Bến đá bậc và cầu tre câu (vẽ vào nền).
- Ruộng lúa, bờ ruộng, mương ruộng (ô chất liệu lúa mới).
- Chòi vá lưới, giàn phơi lưới, chuồng gà, kẻng.
- Cổng tre có mái lá nhỏ.
- Con vật động: vịt, gà mẹ gà con, trâu, cò, chó vàng, chuồn chuồn.
- Dùng lại: `nha-la-ong-ba`, `xuong-ba-la`, `bo-rom`, `lu-nuoc`, `bang-go-huong-dan`, `bang-chi-duong-go`, bụi tre, chuối, cỏ lau.

## 9. Câu hỏi cho người dùng

1. Cây gạo hoa đỏ làm biểu tượng của bến có được không, hay muốn cây khác (đa, bàng, phượng)?
2. Đò ngang chỉ để trang trí, hay sau này chở người sang Bờ Sông như đường tắt?
3. 30 chỗ câu chia 5 kiểu như trên có ổn không, có cho đứng câu trên xuồng neo không?
4. Sự kiện Đò cập bến 10 phút một lần có vừa không?
5. Cỡ 2600x1500 có vừa với map tân thủ không?
