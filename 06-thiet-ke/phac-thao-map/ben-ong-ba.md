# Phác thảo layout Bến Ông Ba (map tân thủ)

Đây chỉ là sơ đồ để duyệt bố cục, chưa phải map thật; map hiện có và `src/map_xom.py` chưa đổi.
Ảnh sơ đồ: `ben-ong-ba.png` (nhìn từ trên xuống, lưới mỗi 500 px, thước tỉ lệ có người 100 px, khung một màn 1672x941 đặt ở spawn).

## 1. Cỡ map

- Đề xuất 4200x2100 px thế giới, khoảng 2,5 x 2,2 màn nhìn mặc định 1672x941.
- Cỡ cũ là 2508x1411; cỡ mới rộng hơn khoảng 2,5 lần diện tích, chủ yếu để có hồ lớn đủ 30 người câu.
- Đi bộ (135 px/giây): spawn tới Ông Ba khoảng 5 giây, spawn tới đầu cầu câu khoảng 11 giây, spawn tới cổng khoảng 21 giây.
- Vùng đi được nằm trong hàng rào tre, khoảng x 260-3940, y 300-1900.

## 2. Khu và vật chính (toạ độ gần đúng, px thế giới)

| Khu, vật | Toạ độ | Ghi chú |
| --- | --- | --- |
| Spawn | (1300, 900) | quảng trường đất nhỏ, quay mặt xuống |
| Bảng 1 (cách đi) | (1450, 860) | ngay cạnh spawn |
| Nhà lá Ông Ba | chân giữa (705, 660), khối x 470-940 | sân đất trước nhà x 330-1080, y 660-880 |
| Ông Ba | (705, 720), ở hiên | cách spawn khoảng 620 px, thấy ngay khi vào |
| Chòi phơi lưới | (1100, 600) | lối đất nhỏ nối từ spawn |
| Bồ rơm, lu nước | (375, 700), (1010, 700) | trang trí quanh nhà |
| Lối đất chính | y khoảng 900, x 520 tới mép phải, rộng 160 | nhánh xuống hồ ở x 2600 |
| Lối đá ven hồ | x 1700-3500, y 1040-1150 | 4 ghế băng ở y 1030 |
| Hồ lớn | x 1700-3500, y 1150-1860 (khoảng 1800x710) | nước sâu ở giữa, lá sen ở góc |
| Cầu gỗ chữ T | thân x 2540-2660, y 1140-1700; đầu x 2420-2780, y 1700-1790 | đi được, vẽ vào nền |
| Bảng 2 (cách câu) | (2470, 1000) | ở đầu cầu |
| Bãi cát bờ tây | x 1400-1760, y 1170-1720 | chỗ đứng chơi, chưa tính chỗ câu |
| Bảng 3 (bán cá ở Ao Làng) | (3600, 840) | trên lối ra |
| Bảng chỉ đường "Ao Làng" | (3870, 790) | cạnh cổng |
| Cổng tre đầu xóm | trụ ở x khoảng 3930, khe y 790-1010 | vùng chạm x 4080-4200, y 820-980; người từ Ao Làng sang xuất hiện khoảng (4000, 900), quay trái |
| Mương nước | mép dưới, y từ khoảng 1960 | chặn mép dưới |
| Bụi tre, cây | ngoài hàng rào ở ba mép còn lại | không có tường vô hình |
| Cây trong map | bàng (2050, 560) và (800, 1550), xoài (3050, 560), dừa (3350, 560), (1580, 1120), (3640, 1380), chuối (520, 1250), (1150, 1300), (3700, 1650) | trang trí dày ở rìa, thưa ở lối và chỗ câu |

Đường đi gợi ý cho người mới: spawn, bảng 1, Ông Ba (nhận Cần Tre và giun), bảng 2, ra cầu gỗ hoặc bờ đá câu thử, bảng 3, cổng tre sang Ao Làng.
Cổng cách Ông Ba và chỗ câu hơn một màn, đúng luật cổng ở `chuyen-map.md` mục 3.3.

## 3. Đủ 30 chỗ đứng câu

Mỗi chỗ cách chỗ kề bên 80 px (người rộng khoảng 50 px), đánh số trên sơ đồ:

- 1-7: bờ bắc phía tây cầu, trên lối đá ven hồ, x 1960-2440, y 1100, quay mặt xuống.
- 8-14: bờ bắc phía đông cầu, x 2760-3240, y 1100, quay mặt xuống.
- 15-20: mép tây thân cầu, x 2560, y 1260-1660, quay mặt trái.
- 21-26: mép đông thân cầu, x 2640, y 1260-1660, quay mặt phải.
- 27-30: mép nam đầu cầu chữ T, y 1770, x 2460, 2540, 2660, 2740, quay mặt xuống.

Tổng 7 + 7 + 6 + 6 + 4 = 30.
Còn chỗ dự phòng: bờ bắc dài khoảng 1800 px, nếu cần có thể thêm khoảng 6 chỗ ở hai đầu lối đá mà không đổi bố cục.

## 4. Vật dùng lại và vật phải vẽ mới

Dùng lại từ thư viện (`03-asset-xu-ly/map/vat/atlas.json`):

- Nhà, chòi: `nha-la-ong-ba`, `choi-rom` (làm chòi phơi lưới), `bo-rom`, `lu-nuoc`.
- Bảng: `bang-go-huong-dan` (3 bảng), `bang-chi-duong-go`.
- Cây và tường cảnh vật: `cay-bang`, `cay-xoai`, `cay-dua`, `cay-chuoi-1`, `cay-chuoi-2`, `bui-tre-1`, `bui-tre-2`, `bui-hoa-trang`, `bui-hoa-hong`, `bui-xanh`, `hang-rao-tre-1`, `hang-rao-tre-2`.
- Đồ ven hồ: `ghe-bang-go`, `ghe-nhua-do`, `coc-go`, `coc-go-doi`, `cay-lau`, `lo-dan`, `xo-go`, `xuong-ba-la` (neo cạnh cầu, tuỳ chọn).
- Bake vào nền: hoa, cỏ, sỏi, đá viền, lá sen, sen hồng; ô chất liệu cỏ, đất, nước, ván gỗ, đá lát, cát.

Phải vẽ mới hoặc làm lại:

- Cổng tre đầu xóm có xà ngang và mái lá nhỏ (bản hiện có chỉ là hai trụ `tru-cong-tre`).
- Cầu gỗ chữ T dài khoảng 650 px, vẽ bằng script từ ô ván gỗ như cầu ao cũ nhưng thêm lan can thấp hoặc cọc dọc mép để nhìn ra là bến câu.
- Viền đá xám cho bờ hồ và mép lối đá dài hơn nhiều so với ao cũ (dùng lại hình đá viền, chỉ cần chỉnh màu xám giữ được sau bước ép màu pixel).
- Mép mương có viền bờ, lục bình hoặc cỏ lau cho đỡ trơn.
- Tuỳ chọn: giàn phơi lưới riêng nếu không muốn dùng `choi-rom`.

## 5. Câu hỏi mở cho người dùng

1. Chỗ câu dồn ở bờ bắc và cầu gỗ chữ T (gần lối đi, dễ thấy nhau) có được không, hay muốn rải đều quanh hồ, kể cả bờ nam và bãi cát?
2. Cỡ 4200x2100 (từ spawn ra cổng khoảng 21 giây) có vừa với người mới không, hay thu nhỏ còn khoảng 3600x1800 (hồ nhỏ lại, vẫn đủ 30 chỗ nhưng sát nhau hơn)?
3. Mép dưới đang là mương nước chặn đường; có muốn đổi thành một con sông nhỏ có xuồng ba lá neo để gợi ý đường sang Bờ Sông sau này không?
