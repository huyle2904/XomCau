# Trạng thái dự án (bàn giao giữa các phiên)

Cập nhật lần cuối: 2026-10-01 tối, máy mới (Windows, `D:\XomCau`, Orca 1.4.218, omp 18.4.4, màn 125%).
Main cập nhật file này cuối mỗi phiên.

## 0. Phiên 2026-10-01 tối: hai bản chạy song song, người dùng đang chơi so

- Bản cũ ghép thành game: `choi.html` (code ở `src/game/`), 3 map qua cổng, HUD trang 21, chợ, sổ cá, tủ đồ, lưu tiến trình; báo cáo `06-thiet-ke/bao-cao-mvp.md`.
- Bản mới thử hướng hình ảnh khác: `ban-moi/` (mở `http://127.0.0.1:8765/ban-moi/`), mọi luật, hợp đồng dữ liệu, ai sửa gì ở `ban-moi/README.md`.
  - Cả game một lưới pixel 960x540 ô phóng nguyên lần (x2 ở 1080p); người dùng thử 640x360 trước rồi bỏ vì nhân vật 38 ô mất nét.
  - Cách vẽ: AI (GPT Image 2) vẽ thẳng pixel rồi bắt lưới bằng `perfect_pixel`; không vẽ mịn rồi thu nhỏ như `pixelize` cũ.
  - Nhân vật vẽ từng khung, không còn rig xoay mảnh; nhân vật A (40x55 ô, đầu và thân AI vẽ cùng một ảnh, giữ nguyên màu AI) người dùng duyệt "Bản A nhìn ổn"; khung đi, câu dựng bằng code từ ô của A.
  - Map Bến Ông Ba v2 dựng ở 1504x864 ô theo phác thảo `06-thiet-ke/phac-thao-map/v2/`.
  - Bản 640x360 bị chê cất ở `ban-moi/luu-640x360/`.
- Luật câu mới cho cả hai bản (người dùng): đứng gần nước ở đâu cũng câu được, bỏ chỗ câu cố định.
- Tốc độ đi tăng lên 220 px/giây (bản mới 126 ô/giây).
- Thử vẽ pixel miễn phí: `06-thiet-ke/bao-cao-thu-pixel.md`, ảnh `04-man-hinh/25-thu-pixel.png`; công cụ `perfect-pixel`, `unfake` (cài theo `README.md` bước 2).
- Meowa (meowa.ai): đã cài skill nhưng chưa có key, chưa dùng; người dùng hỏi cách free nên chuyển sang cách trên.
- Cách làm người dùng muốn: mỗi thứ làm MỘT mẫu cho duyệt, ok rồi mới làm đủ bộ.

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

Bản nào đi tiếp:

- Người dùng đang chơi so `choi.html` (bản cũ) và `ban-moi/` (bản mới), chưa chọn.
- Nếu chọn bản mới, phần nhân vật còn tạm: hướng trái và lên chưa vẽ (dùng dáng hướng xuống), mọi NPC dùng hình Ông Ba, giơ cá chỉ đặt cá trên đầu, chưa đổi đồ được (A chưa có màu khoá), cá trong cảnh ngoài Cá Rô Đồng còn cỡ cũ; làm theo cách mỗi thứ một mẫu.
- Nếu chọn bản mới thì phải viết lại `AGENTS.md` mục 2, 3, 4, 6 theo `ban-moi/README.md` (lưới chung, vẽ thẳng pixel, khung hình thay rig, câu gần nước); hiện `AGENTS.md` vẫn là luật bản cũ.

Câu hỏi phác thảo map v2: mục cuối của `06-thiet-ke/phac-thao-map/v2/*.md` (bản mới đã dựng Bến Ông Ba theo mặc định).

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

Các câu phác thảo map đợt cũ (`06-thiet-ke/phac-thao-map/*.md` bản 1) đã được phác thảo v2 thay; chỉ hỏi lại nếu người dùng chọn bản cũ.

Chuyển map (`06-thiet-ke/chuyen-map.md`): 4 câu chưa được trả lời rõ, đang làm theo mặc định (cổng đi bộ tự chuyển sau 0,35 giây, đi nhanh tới map đã đến miễn phí hồi 30 giây, Biển Khơi cần thuyền, không khoá theo cấp).

## 3. Bước tiếp theo (theo thứ tự)

1. Người dùng chọn bản (cũ hay mới) sau khi chơi so.
2. Nếu bản mới: mẫu hướng trái của A (AI vẽ một khung đứng theo A, duyệt, rồi khung đi dựng bằng code), rồi hướng lên, NPC riêng, giơ cá bằng tay, màu khoá cho đổi đồ; sau đó Ao Làng, Bờ Sông theo phác thảo v2; cuối cùng sửa `AGENTS.md`.
3. Nếu bản cũ: dựng lại map theo phác thảo v2 bằng cách vẽ thẳng pixel, giữ rig; nhân vật vẫn còn răng cưa khi cử động (rig xoay tay chân góc lẻ).
4. Dữ liệu GUI: thêm 40 sinh vật trong `SINH_VAT_MOI` vào `LOAI`, `CO_X1` sau khi người dùng duyệt bảng sinh vật đợt 3 ở trên.
5. Màn Bản đồ cho 3 map; mượt hơn trên trình duyệt máy tính.

Terminal con (Orca, cùng một Run): Research (làm MVP `choi.html`), Vẽ sinh vật (nhân vật, cá), Vẽ map (map), Lập trình (bộ chạy `ban-moi/`); cả bốn đang rảnh, không làm dở việc nào.

## 4. Ghi chú

- Đồ người nhện là bản quyền Marvel, chỉ để thử, không phát hành.
- Đăng nhập ben-dua do người dùng tự gõ, không bao giờ ghi lại.
- Ảnh chụp tạm để soi nằm ngoài repo (thư mục Temp của máy), không commit.
- Máy mới: lệnh `python` trong terminal Orca có thể là stub Microsoft Store tới khi mở lại Orca; dùng `C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe`.
