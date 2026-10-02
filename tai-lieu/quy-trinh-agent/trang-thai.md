# Trạng thái dự án (bàn giao giữa các phiên)

Cập nhật lần cuối: 2026-10-02, máy `D:\Folder2\xom-cau-demo`.
Main cập nhật file này cuối mỗi phiên.

## 1. Hướng đã chốt

- Người dùng chơi so hai bản rồi chốt: nhân vật, GUI và mọi thứ khác lấy từ bản cũ; bố cục và thiết kế map lấy từ bản mới.
- Cả cảnh chung một lưới pixel 960x540 ô phóng nguyên lần; nhân vật rig xuất lại theo lưới map (`PIXEL = 1672/960`, cao 57 ô).
- Map thoáng cho 20-30 người; không vẽ người vào map (chỉ NPC do game đặt), con vật được; giảm chi tiết chứ không xoá sạch.
- Đứng gần nước ở đâu cũng câu được; không có chỗ câu cố định.
- Chơi nhiều người thật (server) làm sau khi xong map; hiện dùng người câu giả `?nguoi=N`.
- Repo chuẩn hoá theo từng phần (`AGENTS.md` mục 1, `README.md`); bản trước lần dọn nằm ở mốc git `truoc-chuan-hoa`.
- GUI, mọi chữ, cần câu, dây, phao KHÔNG còn pixel (mịn, nét ở độ phân giải thiết bị); thế giới (map, nhân vật, con vật) vẫn pixel.
- Điện thoại: bắt xoay ngang; toàn màn hình (Android tự vào, iPhone qua "Thêm vào Màn hình chính" vì WebKit không cho trang tự ẩn thanh công cụ).
- Ảnh sinh vật, vật phẩm trong GUI dùng ảnh thẻ nét cắt từ ảnh gốc AI (`sinh-vat/anh/the/`, `vat-pham/anh/the/`).
- Bản chạy trên mạng để thử bằng điện thoại: `https://xom-cau.vercel.app/` (deploy: `npx vercel deploy --prod`).

## 2. Đã xong

- Game `index.html`: Bến Ông Ba v2 đã làm thoáng (bỏ người vẽ sẵn, cây 66 còn 38, đồ nhỏ 16 còn 9, chi tiết nền giảm khoảng một nửa), 3 map qua cổng, HUD, chợ, sổ cá, tủ đồ, lưu tiến trình, người câu giả.
- Nhân vật theo lưới map: ảnh duyệt `nhan-vat/xem/26-nhan-vat-luoi-map.png`.
- 52 sinh vật có ảnh x1, bóng, ảnh thẻ nét; 46 có bản trong cảnh; 10 loài có thật đợt 3 (`sinh-vat/xem/24-sinh-vat-that.png`, ảnh thẻ `sinh-vat/xem/the-net.png`).
- GUI mịn theo bản `c3a3f79` (giấy kem bo tròn, viền nâu mảnh, nút cam), icon mịn, font Baloo 2 và Nunito, cỡ GUI theo thiết bị (`game/gui-co.js`; HUD điện thoại ngang khoảng 15% màn, 8 nút gom vào nút Túi).
- Khung điện thoại: màn xoay ngang, toàn màn hình, manifest và icon ứng dụng (`game/ung-dung/`), phủ vùng tai thỏ; cần câu 6 loại vẽ lại mịn (`game/can-cau.js`).
- Phác thảo layout v2 cho 3 map: `map/phac-thao/`.
- Thiết kế game gộp ở `tai-lieu/thiet-ke/thiet-ke-game.md`.

## 3. Đang chờ người dùng chốt

- Duyệt GUI mới (so cũ và mới đã gửi người dùng) và mẫu Bến Ông Ba v2 trên điện thoại.
- 4 con có ảnh thẻ (cắt từ ảnh gốc AI) khác bản pixel đã duyệt: Cá Thát Lát Cườm (thiếu đốm cườm), Cá Chạch Lấu (thiếu lưới nâu), Cá Bống Tượng (thiếu vằn yên ngựa), Cá Leo (không râu); giữ ảnh gốc hay vẽ lại bằng GPT Image 2 (danh sách ở `sinh-vat/README.md`).
- Câu hỏi phác thảo map v2: mục cuối của `map/phac-thao/*.md` (Bến Ông Ba đã dựng theo mặc định).
- Map, độ hiếm, cỡ cm của 10 loài đợt 3: đang là đề xuất trong `sinh-vat/du-lieu.json`.
- 4 câu về đi giữa map: `tai-lieu/thiet-ke/thiet-ke-game.md` mục 2.5 (đang theo mặc định).

## 4. Bước tiếp theo (theo thứ tự)

1. Người dùng duyệt mẫu Bến Ông Ba; sửa theo góp ý.
2. Dựng Ao Làng, Bờ Sông v2 theo phác thảo và luật làm thoáng (`map/README.md`), thay map cũ đóng băng; xoá map cũ và thư viện `map/vat-cu/` khi không còn ai dùng.
3. Lặt vặt đã thấy khi kiểm:
   - Lời chào đầu game còn ghi "ra cầu gỗ hoặc bờ hồ" (map mới là sông, bến đá, cầu tre).
   - GUI trên máy tính còn nhỏ ở cửa sổ 1568x712 (đề xuất tăng khoảng 25-30%).
   - Tủ đồ trên điện thoại chiếm nửa phải màn, nút "Mặt" rớt dòng.
   - FPS khi đông người giảm khoảng 25-35% từ khi vẽ lớp mịn (đo máy tính còn gần 90 fps); chưa đo trên điện thoại thật.
   - Tay chân rig xoay mảnh nên khi đi, quăng vẫn hơi nhảy pixel.
   - NPC đứng yên (chưa có tư thế rót chè, vá lưới, đánh cờ, chăn trâu); người câu giả đi lại không né nhau.
   - Trang 16 vẫn dùng nền ao làng cũ (`nhan-vat/xem/nen-ao-lang-pixel-rong.webp`), nên đổi sang cảnh map v2.
4. Vòng hướng dẫn người mới với Ông Ba (`thiet-ke-game.md` mục 3).
5. Server nhiều người (`thiet-ke-game.md` mục 5).

Terminal con (Orca, cùng một Run): Research, Vẽ sinh vật, Vẽ map, Lập trình; vai trò ở `vai-tro-terminal-con.md`.

## 5. Ghi chú

- Đồ người nhện là bản quyền Marvel, chỉ để thử, không phát hành.
- Đăng nhập ben-dua do người dùng tự gõ, không bao giờ ghi lại.
- Ảnh chụp tạm để soi nằm ngoài repo, không commit.
- Máy có thể có lệnh `python` là stub Microsoft Store tới khi mở lại Orca; dùng đường dẫn đầy đủ tới python.exe nếu gặp.
