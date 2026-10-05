# Đồi Thông Thác Bạc: thác, suối đá và hồ thông

Phác thảo để duyệt bố cục, đơn vị là ô của lưới map (1 ô = 1 pixel nhân vật, người cao khoảng 57 ô, một màn 960x540 ô).
Sơ đồ: `doi-thong-thac-bac.png` (dựng từ `doi-thong-thac-bac.json` bằng `map/cong-cu/ve_phac_thao.py`).
Ảnh không khí: `doi-thong-thac-bac-khong-khi.png`, chỉ để cảm nhận màu và chất; ảnh AI vẽ dày đồ hơn map thật, map thật thoáng như Bến Cây Gạo.

## 1. Chủ đề và cảnh biểu tượng

- Chủ đề: đồi thông cao nguyên kiểu Đà Lạt buổi sáng: thác, suối đá, hồ thông, cắm trại, vườn dâu.
- Khác hẳn hai map kia: làng quê đồng bằng (Bến Cây Gạo), phố thị (Phố Cầu Son), còn đây là núi rừng, nước chảy, cá nước lạnh.
- Cảnh biểu tượng: Thác Bạc đổ trắng xoá xuống vực xanh ngọc, rừng thông hai bên, cầu treo gỗ vắt qua suối đá.
- Nhìn là nhớ: dải nước trắng giữa vách đá xám, đường đất đỏ bazan, lều cắm trại nhiều màu, luống dâu đỏ.

## 2. Cỡ map

- 1280x1536 ô, map dọc (khoảng 1,3 x 2,8 màn): camera cuộn lên xuống, khác hai map kia cuộn ngang.
- Nước đi từ trên xuống: thác, vực, suối, hồ; người chơi đi ngược dòng lên thác.
- Mép trên chặn bằng vách đá, hai bên bằng rừng thông, mép dưới bằng hồ.
- Đi bộ (126 ô/giây): trạm xe tới vực thác khoảng 7 giây, tới hồ khoảng 6 giây, tới khu cắm trại khoảng 9 giây.

## 3. Các khu

| Khu | Vị trí | Có gì |
| --- | --- | --- |
| Thác Bạc, vực thác | giữa trên | thác trên vách đá, vực xanh ngọc, vành đá phẳng đứng được quanh vực, khung check-in trái tim |
| Suối đá | giữa | suối uốn từ vực xuống hồ, hàng đá kê bước qua suối, cầu treo gỗ |
| Trạm kiểm lâm | trái trên | nhà gỗ nhỏ, bác Lâm đổi rác lấy quà |
| Khu cắm trại | trái giữa | bãi đất, 3 lều, lửa trại có ghế khúc gỗ, trạm cắm trại |
| Vườn dâu, nhà gỗ Cô Hoa | phải trên | luống dâu, nhà kính, nhà gỗ, bồn cẩm tú cầu và dã quỳ |
| Bãi ngựa | phải giữa | rào gỗ, 2 con ngựa, chú Ba cho thuê ngựa |
| Hồ Thông | mép dưới | hồ rộng, lau sậy ven bờ, cầu gỗ chữ T, bè cá nổi có ván nối bờ, thuyền gỗ neo |

- Đường đất đỏ chính rộng 92 ô từ trạm xe (mép phải) qua cầu treo tới khu cắm trại; nhánh lên vực thác, nhánh xuống hồ, nhánh vào vườn dâu.
- Hai bờ suối nối với nhau bằng đá kê và cầu treo, nên đi vòng quanh suối được.

## 4. Vùng câu: khoảng 82 chỗ, 6 kiểu

Đứng ở chỗ đi được, cách mép nước không quá 30 ô là câu được (AGENTS.md mục 7); số chỗ tính theo hai người kề nhau cách 46 ô.

| Kiểu | Số chỗ | Nhóm cá gợi ý |
| --- | --- | --- |
| Vực thác | ~10 | mới: cá hồi vân (Hiếm), cá tầm (Quý), Thần Thác Bạc (Huyền Thoại) |
| Suối đá, đá kê | ~22 | mới: cá bống suối, cua đá; rác: bình nước quân dụng móp |
| Cầu treo | ~4 | cá mương cắn nhanh, cá lòng tong |
| Bờ hồ, lau sậy | ~28 | cá chép, rô phi, mới: cá trắm đen |
| Cầu gỗ hồ | ~10 | cá trắm đen, cá chép to |
| Bè cá | ~8 | lăng đuôi đỏ, cá tầm sổng bè (Quý) |

- Map này hợp cần tốt (cần máy trở lên): nước thác chảy mạnh, cá nước lạnh khoẻ.
- Đứng trên đá kê giữa suối để câu là chỗ câu chỉ map này có.

## 5. NPC có việc làm, bán hàng

| NPC | Ở đâu | Việc | Bán |
| --- | --- | --- | --- |
| Anh Kiệt | trạm cắm trại | nhóm lửa trại | lều, ghế xếp, đèn (đồ trang trí, sau này nội thất) |
| Cô Hoa | vườn dâu | hái dâu | mồi dâu tây (mồi riêng cho cá hồi), hoa cài nón |
| Chú Ba | bãi ngựa | chải lông ngựa | cho thuê ngựa (tính năng sau) |
| Bác Lâm | trạm kiểm lâm, đi tuần bờ suối | nhặt rác | đổi rác câu được lấy quà |
| Chị Thảo | khung check-in bên vực thác | chụp ảnh dạo | chụp ảnh check-in (nối với thẻ share) |
| Bác tài xe khách | trạm xe | đứng cạnh xe | cổng về Phố Cầu Son |

## 6. Sự sống

- Con vật: ngựa ở bãi, sóc chạy trên cây thông, bướm trắng ở vườn hoa, cá hồi nhảy ở chân thác.
- Chuyển động nền: thác chảy, bọt trắng và sương mỏng ở chân thác, suối gợn qua đá, khói lửa trại, lau sậy đung đưa.
- Chỗ ngồi chơi: ghế khúc gỗ quanh lửa trại, xích đu gỗ ngắm thác, mép cầu gỗ hồ.

## 7. Sự kiện: Cá hồi vượt thác

- Mỗi 12 phút, trong 2 phút cá hồi nhảy ngược thác (hoạt ảnh ở chân thác).
- Ở vực thác cá hồi vân ra gấp 3; Thần Thác Bạc chỉ có thể cắn câu trong lúc này.
- Người chơi kéo về vực thác, chỗ câu đông nhất map trong 2 phút đó.

## 8. Nối map

- Trạm xe khách (mép phải): cổng bến, về Phố Cầu Son.
- Đồi Thông chỉ nối với phố, nên người chơi đi qua phố (mua cần tốt) trước khi lên đồi.

## 9. Vật cần vẽ: vào thư viện vật chung để map sau dùng lại

- Vách đá, thác và vực (vẽ vào nền); đá tảng, đá phẳng, đá kê.
- Cây thông lớn, cây thông nhỏ, bụi dương xỉ, cẩm tú cầu, dã quỳ.
- Cầu treo gỗ, cầu gỗ chữ T, bè cá, thuyền gỗ, lau sậy (vẽ vào nền hoặc vật).
- Nhà gỗ, nhà kính, trạm kiểm lâm, trạm cắm trại, trạm xe khách.
- Luống dâu, lều 3 màu, lửa trại, ghế khúc gỗ, xích đu gỗ, hàng rào gỗ, máng cỏ, khung check-in trái tim.
- Con vật, chuyển động: ngựa, sóc, bướm, cá hồi nhảy.

## 10. Câu hỏi cho người dùng

1. Chủ đề đồi thông cao nguyên có hợp không, hay muốn chủ đề khác (chợ nổi miền Tây, rừng tràm, đầm sen)?
2. Map dọc (cuộn lên xuống) có được không, hay giữ ngang như hai map kia?
3. Cửa hàng ở đây (đồ cắm trại, mồi dâu, thuê ngựa, đổi rác lấy quà, chụp ảnh) có đúng ý không?
4. Cho đứng trên đá kê giữa suối để câu có được không?
5. Sự kiện Cá hồi vượt thác 12 phút một lần có hợp không?
