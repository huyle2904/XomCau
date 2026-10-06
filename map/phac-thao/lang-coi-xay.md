# Làng Cối Xay Nước: map 1 khởi đầu

Phác thảo để duyệt bố cục, đơn vị là ô của lưới map (người cao khoảng 57 ô, một màn 960x540 ô, ảnh map 2 px mỗi ô).
Sơ đồ: `lang-coi-xay.png` (dựng từ `lang-coi-xay.json` bằng `python map/cong-cu/ve_phac_thao.py lang-coi-xay`).
Chỉ là sơ đồ khối màu và nhãn để duyệt; chưa dựng map thật, chưa nạp vào game.
Kiểu vẽ theo `AGENTS.md` mục 3, 7: mềm nét, nhà và công trình chính diện, không yếu tố quốc gia, map rộng thoáng, đường chính 150 ô thành vòng.

## 1. Chủ đề và điểm nhấn

- Xóm nhỏ ấm cúng trên đồng cỏ, nơi người chơi mới bắt đầu: nước nông, yên, dễ câu.
- Một con suối hiền chảy từ mép bắc xuống, qua cối xay nước rồi đổ vào ao tròn giữa nam làng; ao thoát ra mép nam.
- Điểm nhấn: cối xay nước lớn bên suối, nhìn từ quảng trường đã thấy:
  - nhà cối xay đá và gỗ khoảng 150x160 ô, mái dốc, vẽ chính diện;
  - bánh xe gỗ đường kính khoảng 190 ô cạnh nhà, quay liên tục (vật động: xoay mảnh bánh xe hoặc khung);
  - máng gỗ dẫn nước từ thượng nguồn đổ lên đỉnh bánh xe, chân bánh xe có bọt và nước xoáy.
- Kiểu chung, không yếu tố quốc gia.

## 2. Cỡ map

- 2400x1400 ô (như Bãi Biển), rừng mép trộn nhiều loại cây (sồi, thông, bạch dương, cây ăn quả) chặn mép trên, trái, dưới và góc đông bắc.
- Cổng duy nhất: đường lớn ở mép đông (x 2355-2400, y 545-695) sang Thị Trấn Bên Sông (map 2, chưa có: cổng để sẵn, báo "Sắp mở").

## 3. Các khu

| Khu | Vị trí | Có gì |
| --- | --- | --- |
| Quảng trường cây cổ thụ | Giữa vòng đường, (780, 650) | Sân đá tròn, cây cổ thụ lớn giữa sân, bảng tin làng, giếng đá |
| Xóm | Trong vòng đường | 3 nhà gỗ mái dốc quanh quảng trường, quầy mồi gần ao |
| Cối xay nước | Bờ tây suối, (1400, 380) | Nhà cối xay, bánh xe nước, máng nước, sân đất; thợ xay |
| Cầu gỗ | Đường lớn qua suối, (1505, 610) | Cầu gỗ rộng 150 ô, lan can gỗ |
| Ao tròn | Nam giữa, (1220, 960) | Bến câu gỗ đâm ra ao, lau sậy, vịt; đáy ao có khe nứt (chỉ cốt truyện) |
| Nhà ông thợ câu | Nam ao, (920, 1205) | Ông từng gác hải đăng, người dẫn đường; chỗ xuất hiện người mới ngay trước nhà |
| Vườn rau, chuồng gà | Góc tây nam | Luống rau, chuồng gà có rào |
| Đồng ruộng, đồi hoa | Đông suối | Ruộng lúa mì, rau (cảnh), đồi hoa, bướm |

## 4. Đường

- Đường vòng đất nện rộng 150 ô, cong mềm, quanh xóm và quảng trường; lái xe được hết vòng.
- Nhánh 150 ô từ vòng ra sân cối xay, nhánh 150 ô qua cầu gỗ thành đường lớn ra cổng đông.
- Lối 110 ô từ vòng xuống nhà ông thợ câu.

## 5. Nước câu (khoảng 54 chỗ, 3 kiểu)

| Kiểu nước | Số chỗ | Vị trí | Ghi chú |
| --- | --- | --- | --- |
| Ao tròn (`ao`) | ~26 | Quanh ao, bến câu gỗ | Cá ao hiền, rác đời thường; nơi câu con đầu tiên |
| Suối (`suoi`) | ~22 | Hai bờ suối, trên và dưới cầu, đoạn thoát nam | Cá suối nhỏ, nhanh |
| Chân cối xay (`coi-xay`) | ~6 | Nước xoáy dưới bánh xe | Con hiếm |

Loài cá cụ thể chọn sau (sinh-vat/du-lieu.json), theo luật AGENTS.md mục 6.

## 6. NPC

| NPC | Vị trí | Vai |
| --- | --- | --- |
| Ông thợ câu (từng gác hải đăng) | Trước nhà, (905, 1100) | Dẫn đường người mới, kể chuyện khe nứt |
| Người bán mồi | Quầy mồi, (1020, 850) | Bán mồi, cần cơ bản |
| Thợ xay | Sân cối xay, (1300, 480) | Việc ngày, đổi đồ |

Tên NPC chờ người dùng chốt cách đặt tên (AGENTS.md mục 5).

## 7. Sự sống, chuyển động

- Bánh xe nước quay, nước đổ từ máng, bọt ở chân bánh xe; suối có gợn trôi theo dòng.
- Vịt bơi trên ao, gà trong chuồng, bướm và cánh hoa bay ở đồi hoa.

## 8. Khung thử 960x540 ô

- Khung (1040, 170) tới (2000, 710): cối xay nước, máng, suối, cầu gỗ, một đoạn đường lớn và đường vòng; có nhân vật mềm đứng trên để duyệt kiểu vẽ, cỡ cối xay.

## 9. Câu hỏi cho người dùng duyệt

1. Bố cục: suối từ bắc qua cối xay xuống ao tròn, xóm quanh quảng trường cây cổ thụ, cổng đông sang Thị Trấn Bên Sông có đúng ý không?
2. Cỡ cối xay (nhà 150x160 ô, bánh xe khoảng 190 ô, người cao 57 ô) đủ to chưa?
3. Ruộng phía đông chỉ là cảnh hay sau này làm khu trồng trọt?
