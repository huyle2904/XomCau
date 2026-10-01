# Trạng thái dự án (bàn giao giữa các phiên)

Cập nhật lần cuối: 2026-10-01, máy cũ (Windows, `D:\Folder2\xom-cau-demo`).
Main cập nhật file này cuối mỗi phiên.

## 1. Đã xong

- GUI pixel: bộ khung, nút, icon, chữ pixel (`src/gui_kit.py`, `src/man-hinh/gui-pixel.css`, `src/man-hinh/chu-pixel.js`), chuẩn ở trang 21; luật ở `AGENTS.md` mục 7.
- Nhân vật theo chuẩn pixel mới: `PIXEL = 1.5`, bảng màu nhân vật dùng chung, alpha cứng, mặt vẽ trên lưới (`AGENTS.md` mục 4).
- Họa tiết đồ vẽ lại trên lưới bằng `HoaTiet`: đồ và mũ người nhện, áo dài đỏ, áo bà ba nâu.
- NPC Ông Ba: các món `toc-ong-ba`, `ao-ba-ba-nau`, `quan-dai-den` trên rig.
- Trang 16 (nhân vật, tủ đồ, câu thử): luôn thấy đủ khung cảnh chính ở mọi cỡ cửa sổ, phần dư lấp bằng nền mở rộng `03-asset-xu-ly/nen/nen-ao-lang-pixel-rong.webp`, không viền đen.
- Nghiên cứu ben-dua: `05-tham-khao/ben-dua/bao-cao.md` (map lớn, camera bám, độ phóng, cách làm asset).
- Thiết kế: `06-thiet-ke/ke-hoach-3-map.md` (3 map, sinh vật theo map, cách dựng, tối ưu điện thoại), `06-thiet-ke/chuyen-map.md` (cổng, bến, bản đồ).
- Map đợt 1 (Bến Ông Ba bản nhỏ, trang 22 `22-map-chay-thu.html`): chạy được, nhưng sẽ làm lại theo layout mới và chuẩn pixel mới.
- Phác thảo layout 3 map: `06-thiet-ke/phac-thao-map/` (`ben-ong-ba`, `ao-lang`, `bo-song`, `tong-quan.png`).
- Sinh vật: 40 con mới trong `SINH_VAT_MOI` (`src/xu_ly_sprite.py`) đã có x1, x4, bóng, atlas (59 khung), bản trong cảnh trong `CA`.
  - Đợt 2: 10 con ở `ke-hoach-3-map.md` mục 2.4.
  - Đợt người dùng giao thẳng cho terminal Vẽ sinh vật: 20 con (nòng nọc, ếch ca sĩ, ốc bươu vàng, cà cuống, cá trắm cỏ, cá koi, rùa tai đỏ, ba khía, cá lăng...).
  - Đợt 3: 10 loài có thật, ảnh duyệt `04-man-hinh/24-sinh-vat-that.png`, báo cáo `06-thiet-ke/bao-cao-ve-sinh-vat-2.md`.
  - Trang duyệt theo đợt: `src/man-hinh/23-sinh-vat-xem.html`; độ hiếm, map, giá, hành vi, câu meme đề xuất nằm ở `src/man-hinh/sinh-vat-moi.js`.

## 2. Đang chờ người dùng chốt

Nhân vật:

- Duyệt nhân vật và đồ ở trang 16 sau khi vẽ lại họa tiết; duyệt xong mới làm map thật rồi GUI.

Sinh vật đợt 3 (đề xuất map, độ hiếm, cỡ cm; chưa đưa vào dữ liệu):

| Map | Con | Độ hiếm | cm |
| --- | --- | --- | --- |
| Bến Ông Ba | Cá Bảy Màu, Cá Lìm Kìm | Thường | 2-5, 5-12 |
| Bến Ông Ba | Cá Mè Vinh | Khá | 15-35 |
| Ao Làng | Cá Diêu Hồng, Cá Hường | Khá | 20-40, 10-25 |
| Ao Làng | Ba Ba | Hiếm | 20-50 |
| Bờ Sông | Cá Thát Lát Cườm | Khá | 20-40 |
| Bờ Sông | Cá Chạch Lấu, Cá Bống Tượng | Hiếm | 30-70, 20-50 |
| Bờ Sông | Cá Leo | Quý | 50-150 |

Phác thảo Bến Ông Ba (`06-thiet-ke/phac-thao-map/ben-ong-ba.md` mục 5):

1. Chỗ câu dồn ở bờ bắc và cầu gỗ chữ T có được không, hay rải đều quanh hồ, kể cả bờ nam và bãi cát?
2. Giữ cỡ 4200x2100 hay thu còn khoảng 3600x1800? Main đề xuất thu, vì map tân thủ đang rộng hơn cả hai map sau.
3. Mép dưới để mương chặn, hay đổi thành sông nhỏ có xuồng neo gợi ý đường sang Bờ Sông?

Phác thảo Ao Làng và Bờ Sông (`ao-lang.md`, `bo-song.md` mục 5):

1. Giữ cỡ 3600x2400 và 3600x2000, hay thu hẹp còn khoảng 3200 rộng?
2. Chợ cá Bà Năm ở bờ đông ngay đường ra Bờ Sông, hay dời vào giữa làng sát đường chính?
3. Vùng nước sâu Cá Hô chỉ 4 chỗ ở đầu bến, hay mở rộng để nhiều người cùng săn?
4. Cầu khỉ là lối duy nhất vào Bờ Sông, hay thêm một lối vòng?
5. Cổng làng mái ngói chỉ trang trí, hay để dành dẫn tới khu khác (đình làng)?

Chuyển map (`06-thiet-ke/chuyen-map.md`): 4 câu chưa được trả lời rõ, đang làm theo mặc định (cổng đi bộ tự chuyển sau 0,35 giây, đi nhanh tới map đã đến miễn phí hồi 30 giây, Biển Khơi cần thuyền, không khoá theo cấp).

## 3. Bước tiếp theo (theo thứ tự)

1. Người dùng duyệt nhân vật (trang 16) và layout 3 map.
2. Dựng map thật theo layout đã duyệt, chuẩn pixel mới (`AGENTS.md` mục 2, 6): nền và vật dựng từ nguồn phân giải cao, bảng màu cảnh dùng chung khoảng 200 màu trở lên, phóng nguyên lần, màn rộng thì thấy thêm map.
   Điểm yếu map đợt 1 cần tránh: cổng tre chỉ có 2 trụ, nhà ngói đỏ thấp, mương trơn, lá sen đứng yên, độ phóng mặc định trên điện thoại nên khoảng 115-125%.
3. Sửa hiển thị trang 21 (GUI) và 22 (map) sang phóng nguyên lần như trang 16.
4. GUI: khung và chữ nét hơn, vẫn giữ chất pixel.
5. Dữ liệu GUI (`src/man-hinh/gui-xem-truoc-man.js`): thêm 40 sinh vật trong `SINH_VAT_MOI` vào `LOAI` và `CO_X1` (chưa con nào có), lấy độ hiếm, map, giá từ `src/man-hinh/sinh-vat-moi.js` sau khi người dùng duyệt; giá các món Ông Ba trong `GIA_DO` hoặc `KHONG_PHAT_HANH`.
6. Màn Bản đồ cho 3 map; cập nhật `index.html`.
7. Mượt hơn: HUD chạy theo khung hình dùng transform thay left/top, gợn nước làm sprite, bóng HUD bake sẵn.
   Người dùng thấy giật là do trình duyệt (ben-dua cũng giật trên cùng trình duyệt, mượt trên điện thoại).

## 4. Ghi chú

- Đồ người nhện là bản quyền Marvel, chỉ để thử, không phát hành.
- Đăng nhập ben-dua do người dùng tự gõ, không bao giờ ghi lại.
- Ảnh chụp tạm để soi nằm ngoài repo (thư mục Temp của máy), không commit.
