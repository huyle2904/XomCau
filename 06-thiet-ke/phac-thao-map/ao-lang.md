# Phác thảo layout Ao Làng

Đây chỉ là sơ đồ để duyệt bố cục, chưa phải map thật.
Ảnh sơ đồ: `ao-lang.png` (cùng kiểu với `ben-ong-ba.png`); sơ đồ nối 3 map: `tong-quan.png`.
Bến Ông Ba giữ nguyên các giả định trong `ben-ong-ba.md` (chưa có trả lời cho 3 câu hỏi của nó).

## 1. Cỡ map

- Đề xuất 3600x2400 px thế giới, khoảng 2,2 x 2,6 màn nhìn mặc định 1672x941.
- Cỡ cũ trong kế hoạch là 3344x1882; cao thêm để có dãy nhà ngói phía trên, ao lớn 1500x800 với lối đá vòng quanh và giếng làng ở góc dưới.
- Ao Làng là nơi người chơi tụ đông nhất (chợ cá Bà Năm) nên chọn 40 chỗ câu, nhiều hơn Bến Ông Ba (30).
- Lối chính từ cổng trái tới cổng phải dài khoảng 3940 px, đi bộ khoảng 29 giây (135 px/giây).
- Con số này hơi quá mục tiêu khoảng 25 giây ở `chuyen-map.md` mục 3.3; muốn đạt 25 giây thì phải bớt rộng còn khoảng 3200 px (ao hẹp lại, chợ sát ao hơn).
- Vùng đi được nằm trong hàng rào tre, khoảng x 260-3340, y 280-2200.

## 2. Khu và vật chính (toạ độ gần đúng, px thế giới)

| Khu, vật | Toạ độ | Ghi chú |
| --- | --- | --- |
| Cổng trái (về Bến Ông Ba) | vùng chạm x 0-120, y 820-980 | cùng hàng y với cổng phải của Bến Ông Ba |
| Điểm xuất hiện khi từ Bến Ông Ba sang | (200, 900), quay phải | khung một màn trên sơ đồ đặt ở đây |
| Bảng chỉ đường "Bến Ông Ba" | (330, 820) | |
| Đường làng (lối đất) | y khoảng 900, x 0-2900, rộng 160 | rẽ xuống chợ và cổng phải |
| Dãy 4 nhà ngói đỏ | chân ở y 760; x 520, 1040, 2560, 3080 | mỗi nhà rộng khoảng 440 |
| Cổng làng mái ngói (trang trí) | chân (1800, 800), rộng 340 | phía sau là lũy tre, không đi qua; lối đá từ đây xuống ao |
| Cột loa phường | (2260, 790) | gần giữa, cạnh đường làng |
| Lối đá vòng quanh ao | x 890-2710, y 980-2100, rộng 160 | liền mạch, nối đường làng ở cổng làng |
| Ao lớn | x 1050-2550, y 1140-1940 (1500x800) | viền đá xám, nước sâu ở giữa, lá sen và sen hồng góc tây |
| Ghế băng, ghế nhựa đỏ | mép ngoài lối đá, 4 ghế băng và 4 ghế nhựa | không chắn chỗ câu |
| Hang cua (vùng `ao-lang-bo-da`) | góc đông nam ao, x 2330-2560, y 1740-1950 | chỗ câu 19-22 nằm sát vùng này |
| Chòi rơm chợ cá Bà Năm | chân (3150, 1180) | sân đất x 2880-3480, y 1120-1480 |
| Bà Năm | (3150, 1250), trước chòi | có lối từ bờ đông ao sang (y 1300) |
| Bảng chợ cá | (3000, 860) | trên đường làng, chỉ xuống chợ |
| Giếng làng (vùng bí mật, Cá Bống Của Tấm) | (550, 2060) | góc dưới trái, lối đá nhánh từ bờ tây ao |
| Bảng chỉ đường "Bờ Sông" | (3380, 1480) | |
| Cổng phải dưới (sang Bờ Sông) | vùng chạm x 3480-3600, y 1500-1660 | nửa dưới mép phải |
| Điểm xuất hiện khi từ Bờ Sông về | (3400, 1580), quay trái | |
| Cây, bụi | cây đa (500, 1400), cây xoài (700, 1090) và (2950, 1900), cây bàng (3250, 2000), chuối (750, 1750) | trang trí ở rìa |
| Tường cảnh vật | bụi tre, cây ngoài hàng rào ở cả bốn mép | chừa khe ở hai cổng |

## 3. Đếm 40 chỗ câu

Chỗ đứng trên lối đá, cách mép nước 40 px, chỗ kề nhau cách 80 px, đánh số theo chiều kim đồng hồ:

- 1-12: bờ bắc, y 1100, x 1360-2240, quay mặt xuống.
- 13-20: bờ đông, x 2590, y 1260-1820, quay mặt trái.
- 21-32: bờ nam, y 1980, x 2240-1360, quay mặt lên.
- 33-40: bờ tây, x 1010, y 1820-1260, quay mặt phải.

Tổng 12 + 8 + 12 + 8 = 40.
Bốn góc ao chừa trống cho ghế nhựa và lối đi lại.
Giếng làng là chỗ câu bí mật riêng, không tính vào 40.
Nếu cần thêm, mỗi cạnh dài còn chỗ cho khoảng 2 chỗ nữa (tối đa khoảng 48).

## 4. Vật dùng lại và vật phải vẽ mới

Dùng lại từ thư viện (`03-asset-xu-ly/map/vat/atlas.json`):

- `nha-ngoi-do` (4 nhà, có thể đổi màu mái bằng code), `cong-lang-ngoi`, `cot-loa-phuong`, `choi-rom` (chòi chợ cá), `gieng-lang`.
- `ghe-bang-go`, `ghe-nhua-do`, `bang-go-huong-dan`, `bang-chi-duong-go`, `lu-nuoc`, `bo-rom`.
- `cay-bang`, `cay-xoai`, `cay-chuoi-1`, `cay-chuoi-2`, `bui-tre-1`, `bui-tre-2`, `bui-hoa-trang`, `bui-hoa-hong`, `bui-xanh`, `hang-rao-tre-1`, `hang-rao-tre-2`, `cay-lau`.
- Bake vào nền: đá viền, lá sen, sen hồng, hoa, cỏ; ô chất liệu đá lát (lối đá), đất, nước, cỏ.

Phải vẽ mới hoặc làm lại:

- Cây đa to (cao khoảng 380, tán rộng hơn cây bàng).
- Nhà ngói đỏ cao hơn (bản hiện có chỉ cao 244, dưới mốc 300-380).
- Sạp cá trước chòi Bà Năm (thúng cá, cân, mẹt) để chòi đọc ra là chợ cá.
- Viền đá xám quanh ao giữ được màu xám sau bước ép màu pixel.
- Hang cua nhìn thấy được ở góc ao (khe đá tối, bọt nước).

## 5. Câu hỏi mở cho người dùng

1. Lối chính từ cổng tới cổng khoảng 29 giây: giữ cỡ 3600x2400 cho rộng rãi, hay thu còn khoảng 3200 rộng để về khoảng 25 giây?
2. Chợ cá Bà Năm đặt ở bờ đông, ngay trên đường ra Bờ Sông: có được không, hay muốn chợ nằm giữa map, sát đường làng?
3. Cổng làng mái ngói chỉ để trang trí (phía sau là lũy tre): có muốn cho nó dẫn tới một khu khác sau này (ví dụ đình làng) không?
