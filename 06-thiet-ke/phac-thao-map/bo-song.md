# Phác thảo layout Bờ Sông

Đây chỉ là sơ đồ để duyệt bố cục, chưa phải map thật.
Ảnh sơ đồ: `bo-song.png` (cùng kiểu với `ben-ong-ba.png`); sơ đồ nối 3 map: `tong-quan.png`.

## 1. Cỡ map

- Đề xuất 3600x2000 px thế giới, khoảng 2,2 x 2,1 màn nhìn mặc định 1672x941.
- Cỡ cũ trong kế hoạch là 4180x1411; cao thêm để sông chiếm khoảng 40% chiều cao phía dưới mà phần đất vẫn đủ đường, nhà sàn, chòi, cây; hẹp lại để đi từ cổng tới bến đò không quá lâu.
- Chọn 40 chỗ câu, ngang Ao Làng, vì đây là map cá to người chơi sẽ ở lâu.
- Lối chính từ cổng trái tới bến đò dài khoảng 3780 px, đi bộ khoảng 28 giây (135 px/giây), hơi quá mục tiêu khoảng 25 giây.
- Vùng đi được: phần đất từ y khoảng 290 tới mép nước, cộng bến gỗ và cầu khỉ.

## 2. Khu và vật chính (toạ độ gần đúng, px thế giới)

| Khu, vật | Toạ độ | Ghi chú |
| --- | --- | --- |
| Cổng trái (về Ao Làng) | vùng chạm x 0-120, y 640-800 | |
| Điểm xuất hiện khi từ Ao Làng sang | (200, 720), quay phải | khung một màn trên sơ đồ đặt ở đây |
| Bảng chỉ đường "Ao Làng" | (330, 640) | |
| Đường đất ven sông | y khoảng 720, x 0-3350, rộng 160 | cuối đường rẽ xuống bến đò |
| Rạch nhỏ | chảy từ (700, 260) xuống sông ở (900, 1220), rộng 120 | chặn đường, chỉ qua được bằng cầu khỉ |
| Cầu khỉ (đi được) | x 700-930, y 680-760 | trên đường đất |
| Mép sông | y khoảng 1140-1220, cong tự nhiên | sông và nước sâu phía dưới, lục bình trôi |
| Bờ đất, bãi cát xen cỏ | dải 140 px trên mép nước; bãi cát ở x 250-650, 1050-1550, 2050-2550 | chỗ câu dọc bờ |
| Bến gỗ dài | thân x 1740-1860, y 1080-1700; đầu chữ T x 1640-1960, y 1700-1790 | ở giữa map, lối đất từ đường xuống |
| Nước sâu đầu bến (vùng `bo-song-nuoc-sau`, Cá Hô) | x 1520-2080, y 1660-1960 | chỗ câu 25-28 ở đầu bến |
| Xuồng ba lá neo | cạnh bến, khoảng (2070, 1310) | trang trí |
| Bãi bùn (vùng `bo-song-bai-bun`, Lươn) | x 2700-3240, lấn ra sông khoảng 110 px | chỗ câu 35-40 |
| Nhà sàn ven sông | x 1330-1670, chân y 620 | phía trên đường |
| Chòi lá | x 2480-2720, chân y 610 | dùng lại chòi rơm |
| Cây bần | (2100, 450), (560, 1020), (2620, 1030) | ven sông và phía trên |
| Dừa nước | (1100, 470), (1000, 940), (3120, 930) | ven rạch và bờ |
| Bến đò (cổng `ben` chưa mở, sang Ven Biển) | bến x 3350-3600, y 1080-1200; vùng x 3460-3600, y 1060-1220 | biển "Đò chưa chạy", trạng thái `dong-tam` |
| Tường cảnh vật | bụi tre và hàng rào ở mép trên, hai bên phần đất; sông chặn mép dưới | chừa khe cho rạch và hai cổng |

## 3. Đếm 40 chỗ câu

Chỗ đứng cách mép nước 40 px (trên bờ) hoặc trên mép bến gỗ, chỗ kề nhau cách 80 px:

- 1-4: bờ phía tây rạch, x 300-540.
- 5-12: bờ giữa rạch và bến gỗ, x 1060-1620.
- 13-18: mép tây thân bến, x 1760, y 1250-1650.
- 19-24: mép đông thân bến, x 1840, y 1250-1650.
- 25-28: đầu bến chữ T, y 1780, x 1680-1920 (vùng nước sâu, Cá Hô).
- 29-34: bờ giữa bến gỗ và bãi bùn, x 2120-2520.
- 35-40: bãi bùn, x 2760-3160 (vùng bãi bùn, Lươn).

Tổng 4 + 8 + 6 + 6 + 4 + 6 + 6 = 40.
Các chỗ không thuộc nước sâu hay bãi bùn là vùng câu thường `bo-song`.
Bờ còn trống ở hai đầu bãi cát và quanh bến đò nếu cần thêm khoảng 6 chỗ.

## 4. Vật dùng lại và vật phải vẽ mới

Dùng lại từ thư viện (`03-asset-xu-ly/map/vat/atlas.json`):

- `nha-san`, `choi-rom` (chòi lá), `xuong-ba-la`, `cay-ban`, `dua-nuoc`, `luc-binh`, `cay-xoai`, `cay-chuoi-1`, `cay-chuoi-2`.
- `bui-tre-1`, `bui-tre-2`, `hang-rao-tre-1`, `hang-rao-tre-2`, `bui-xanh`, `cay-lau`, `coc-go`, `coc-go-doi`, `lo-dan`, `xo-go`.
- `bang-go-huong-dan`, `bang-chi-duong-go`.
- Bake vào nền: ô chất liệu cát, bùn, đất, nước, ván gỗ, cỏ; hoa, cỏ, sỏi.

Phải vẽ mới hoặc làm lại:

- Cầu khỉ (thân tre một cây, tay vịn tre), vẽ vào nền như cầu gỗ.
- Bến gỗ dài và bến đò nhỏ, vẽ bằng script từ ô ván gỗ, thêm cọc dọc mép.
- Biển "Đò chưa chạy" (ảnh bảng gỗ không chữ có sẵn, chữ hiện bằng GUI) và một chiếc đò hoặc ghe lớn neo trang trí ở bến đò.
- Mép sông cong có viền bờ đất ướt, gợn nước, lục bình trôi (lớp nước động).
- Bãi bùn có lỗ hang, vệt bùn ướt để nhìn ra chỗ có lươn.

## 5. Câu hỏi mở cho người dùng

1. Bến gỗ giữa map với đầu chữ T ra nước sâu (4 chỗ câu Cá Hô) có đủ không, hay muốn vùng nước sâu rộng hơn để nhiều người cùng săn Cá Hô?
2. Rạch và cầu khỉ chỉ chặn một khúc phía trái: có muốn cầu khỉ là lối duy nhất vào map (vui nhưng hơi bất tiện), hay thêm một lối vòng?
3. Lối từ cổng trái tới bến đò khoảng 28 giây: giữ cỡ 3600x2000, hay thu hẹp còn khoảng 3200 rộng (bớt bờ sông, vẫn giữ 40 chỗ nhờ kéo dài bến gỗ)?
