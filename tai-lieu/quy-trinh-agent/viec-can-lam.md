# Việc cần làm (trừ Pixel B)

Rà ngày 2026-10-05 trên nhánh `dang-lam` (commit `3effb9a` cộng phần Pixel B đang sửa).
Pixel B phase 4 (`PB4`: gương mặt, đồ NPC, NPC động sang pixel, `rig-nhan-vat.js`) do 3 terminal khác làm, không có trong file này.
Cách rà: đọc code và dữ liệu, chạy thử trình duyệt 1536x776 DPR 1,25 (`?mang=0&xu=99999999&troiDoi=giong:120`, rồi `xoay`).
Người dùng gọi việc theo số ở bảng dưới.
Cột "Ảnh": có cần sinh ảnh bằng GPT Image 2 không.

## 1. Bảng tóm tắt

| # | Việc | Đã tới đâu | Còn lại | Cỡ | Phụ thuộc | Ảnh |
| --- | --- | --- | --- | --- | --- | --- |
| **Khe nứt** | | | | | | |
| 1 | Trời đổi: chỉ giữ Nước xoáy | Code đủ 5 kiểu, chạy được | Tắt 4 kiểu bằng dữ liệu, sửa 3 câu chữ nhắc kiểu khác, README, đo FPS điện thoại | nhỏ | - | không |
| 2 | Sinh vật khe nứt (KN2) | Gần xong: dữ liệu, Bạch Tuộc Con, 2 con mới đủ ảnh, 7 kỷ vật có icon, gọi bống, Sổ cá | README sinh-vat, kiểm `the-net.png`, trang xem lọc đợt 7, chạy thử gọi bống và bản lưu có `kraken-con` | nhỏ | - | không |
| 3 | Màn mở đầu, lời `nm-*`, chuỗi "Chuyện khe nứt" (KN3) | Chạy được đủ bước, nhận quà, nút nghe lại | Việc ngày "câu lúc Trời đổi" chưa có, README game và npc, chụp điện thoại | nhỏ | 1 | không |
| 4 | Màn ăn mừng, bán kèm kỷ vật | Code xong (phao ngọc, ruy băng, cột ngọc, cộng `S.vatLieu`) | Thước lực viền ngọc có thể thiếu, chưa chạy thử câu được con khe nứt tới lúc bán | nhỏ | 1 | không |
| 5 | Nâng ngọc bậc 6, 7 | Chưa làm | Dữ liệu bậc 6, 7, màn Cần câu nhận kỷ vật, thanh chỉ số thêm 2 nấc | vừa | 2 | không |
| 6 | Ô Phao, 7 phao khe nứt | Chưa làm | `S.phao`, ô Phao, 7 phao vẽ code, gửi phao qua chơi chung, 7 icon | vừa | 2 | icon |
| 7 | 7 skin cần, thẻ "Đồ khe nứt" ở anh Tuấn | Chưa làm | 7 skin vẽ mịn kèm hiệu ứng nhẹ, thẻ mới, 7 icon | vừa | 2 | icon |
| 8 | 7 đồ nhà đổi ở cô Út | Chưa làm | Một sheet 7 món pixel, `noiThat` trang-tri, đổi bằng kỷ vật | vừa | 2 | có |
| 9 | Cần Khương Tử Nha đổi ở Ông Ba, mở việc `kn-ky-vat` | Chưa làm, chợ còn ghi "Rơi từ chúa vùng" | Đổi bằng bộ 7 kỷ vật, phát `NV.su('dungKyVat')`, bỏ `an` của `kn-ky-vat` | nhỏ | 5-8 | không |
| 10 | Đổi tên hiện Bến Ông Ba thành Bến Cây Gạo | Chưa làm (0 chỗ "Bến Cây Gạo") | Khoảng 180 chỗ chữ trong 30 file, giữ id `ben-ong-ba` | vừa | Sau cùng: sau Pixel B và 1-9 | không |
| 11 | Nghiệm thu khe nứt E2E | Chưa | Người mới, người cũ, 2 người cùng thấy Trời đổi, 3 map, 2 cỡ màn | vừa | 1-10 | không |
| **Phát hành** | | | | | | |
| 12 | Gộp `dang-lam` vào `main`, deploy | Online vẫn mốc 5 `855d91f` | Chụp mốc, chạy thử, push, deploy Vercel | nhỏ | Pixel B, 11 | không |
| **Map** | | | | | | |
| 13 | Bãi Biển | Phác thảo xong, chờ duyệt 5 câu | Duyệt, vẽ map thật, cá biển, NPC, sự kiện "Sáng sớm ra khơi" | lớn | Người dùng duyệt | có |
| 14 | Ao Làng, Bờ Sông | Tạm gác, ẩn khỏi game | Mỗi map 2 câu chờ duyệt, dựng v2 | lớn | Người dùng mở lại | có |
| 15 | "Map sống" (cảnh động) | Không có tài liệu tên này; Phố còn tĩnh | Thuyền vịt, bồ câu, cá chép quẫy, liễu, gợn nước động, sóng biển | vừa | - | có |
| 16 | Con nước có mực nước lên xuống | Chưa | Mực nước, viền ướt bờ | vừa | - | có |
| 17 | Làm đẹp map còn yếu | Ghi trong `map/README.md` | Cỡ vật Bến Ông Ba, vách đá và thác Đồi Thông, tường và cầu thang nhà riêng | vừa | - | có |
| 18 | Bảng hướng dẫn là vật trên map | Chưa | Vẽ bảng, bấm đọc | vừa | - | có |
| **Online, hạ tầng** | | | | | | |
| 19 | Supabase Free hay nâng gói hay Cloudflare | Chờ người dùng | Quyết; nếu Cloudflare Durable Objects thì viết lại lớp truyền | lớn | Người dùng | không |
| 20 | Kinh tế do máy chủ quyết định | Chưa: bản lưu, điểm thi, cá to nhất do máy tự khai | Máy chủ trao thưởng, kiểm giao dịch, chống sửa bản lưu | lớn | 19 | không |
| 21 | Tài khoản và kiểm duyệt | Đăng nhập tên + mật khẩu | Turnstile, đổi và lấy lại mật khẩu, xoá tài khoản, SMTP nếu dùng email, trang kiểm duyệt chat | vừa | 19 | không |
| 22 | Chặn lạm dụng mạng | Chưa | Giới hạn Broadcast đi lại, biểu cảm; chặn người ở máy chủ | vừa | 19 | không |
| 23 | NPC động đồng bộ qua mạng | Mỗi máy tự diễn, không bấm được | Đồng bộ, bấm nói chuyện | vừa | Pixel B | không |
| 24 | Font Google lưu trong repo | Chưa | Tải về, nạp tại chỗ | nhỏ | - | không |
| 25 | Giấy phép G1 (NĐ 147/2024) | Chờ hỏi luật sư | Việc ngoài code | - | Người dùng | không |
| **Chờ người dùng chốt** | | | | | | |
| 26 | 13 con Tếu | Tạm gác | Sửa hài hơn, chuyển sang Thật, hay bỏ | vừa | Người dùng | có nếu vẽ lại |
| 27 | Sức khoẻ nước | Chưa làm (người dùng chốt) | Thiết kế lại khi mở | lớn | Người dùng | có |
| 28 | Đổi tên NPC | Giữ như hiện tại | Không làm | - | Người dùng | không |
| 29 | Gà con giống vịt con | Cùng vàng | Đổi màu gà con bằng code | nhỏ | Người dùng chọn màu | không |
| 30 | Công dụng xe, tên bán xe kiểu VF3 | Chưa chốt | Quyết rồi làm | vừa | Người dùng | không |
| 31 | 4 mặc định trong thiết kế game | Đang chạy mặc định | Chốt cổng tự sang, đi nhanh, Biển Khơi cần thuyền, cấp khoá map | nhỏ | Người dùng | không |
| 32 | 4 con có ảnh thẻ khác bản x1 | Chờ duyệt | Chọn bản đúng, xuất lại | nhỏ | Người dùng | có thể |
| 33 | Rủi ro pháp lý 4 nhân vật mạng chế | Chờ quyết | Giữ, đổi hay bỏ | - | Người dùng | không |
| **Nội dung, lối chơi** | | | | | | |
| 34 | Đồi Thông còn thiếu | Chưa | Thuê ngựa chú Ba, đồ cắm trại anh Kiệt, hoa cài nón cô Hoa | vừa | - | có |
| 35 | NPC chưa có việc | Chưa | Bà Sáu đặc sản theo ngày, chú Tư Lưới bán gì, bác tài xe khách chở | nhỏ | - | không |
| 36 | NPC làm việc và chuỗi việc riêng | NPC đứng yên | Tư thế rót chè, vá lưới, đánh cờ...; chuỗi việc từng NPC | lớn | Pixel B | có |
| 37 | Bể cá | Chạy được | Cá nhỏ khó thấy, cá chồng nhau, "Chụp bể" thành thẻ khoe, góc bể trong nhà | vừa | - | không |
| 38 | Thú cưng, đồ uống, danh hiệu | Chạy được | Cơ chế lộ nết ẩn, thưởng danh hiệu `dem`, cầm ly đồ uống | nhỏ | - | không |
| 39 | Cân bằng câu | Chạy được | Nâng cần chỉ +5% độ bền, chip độ hợp cần, cửa sổ Thần Thoại 0,5 giây, đơn bà Sáu theo hạt giống ngày | nhỏ | 1, 5 | không |
| 40 | Bạn bè | Chạy được | Danh hiệu Bạn Câu Chí Cốt dùng danh sách bạn, link mời theo tên trùng | nhỏ | - | không |
| 41 | Anh Bảnh múa quạt | Chưa | Tư thế rig | vừa | Pixel B | có |
| **Kỹ thuật, GUI, ảnh** | | | | | | |
| 42 | Tách `game/choi.js` (1695 dòng) | Không có trong tài liệu | Tách theo vai (vào game, chọn cá, nối module) | vừa | Sau Pixel B và 1-10 (file chung) | không |
| 43 | Gộp hai bộ hình học | `hinh-hoc.js` và `hinh-hoc-o.js` song song | Gộp khi Ao Làng, Bờ Sông lên v2 | vừa | 14 | không |
| 44 | Hàng chip HUD dài | Máy tính thấy 5 chip một hàng lúc Trời đổi | Gom chip, nhất là điện thoại | nhỏ | 1 | không |
| 45 | Đo trên máy thật | Chưa | FPS điện thoại, HUD và chữ nhỏ trên máy thật, worker Pixi đang tắt | nhỏ | - | không |
| 46 | Ảnh sinh vật còn yếu | Ghi trong `sinh-vat/README.md` | 12 con đầu x1 khoá, con sửa tay ít màu, lia thia và tôm càng sai màu | vừa | - | có |
| 47 | Nội thất còn yếu | Ghi trong `vat-pham/README.md` | Lấm tấm, lịch bloc trống, đèn disco và bàn DJ chưa sáng | vừa | - | có |
| 48 | Màn tải lại chậm | Thấy lúc chạy thử | Tải lại đứng 15% khoảng 17 giây, vào game sau khoảng 25 giây (máy rà, chưa rõ nguyên nhân) | nhỏ | - | không |
| 49 | Dọn tài liệu cũ | `dot-cai-thien-1.md` còn ghi A5, B4, C4, D3, I4, J3 "đang làm" dù phần lớn đã xong | Cập nhật bảng, `trang-thai.md` | nhỏ | - | không |

## 2. Main đề xuất làm trước

1. Việc 1: Trời đổi chỉ giữ Nước xoáy (nhỏ, không sinh ảnh, mở đường cho 3, 4, 11).
2. Việc 2, 3, 4 gộp một lượt: chốt nốt phần nhỏ của KN2, KN3 và chạy thử câu được con khe nứt tới lúc bán.
3. Việc 5 và 9 trước (Nâng ngọc, Cần Khương Tử Nha: không cần ảnh), rồi 6, 7, 8; nếu chưa làm kịp thì tạm ẩn dòng "Bán sẽ được thêm kỷ vật" để kỷ vật không thành đồ vô dụng.
4. Sau khi Pixel B xong: việc 10 (đổi tên), 11 (nghiệm thu), 12 (gộp `main`, deploy).
5. Song song, chỉ cần người dùng trả lời: việc 13 (duyệt Bãi Biển) và 19 (chọn đường truyền), vì 20-22 chờ 19.

## 3. Trời đổi: giữ một kiểu

### 3.1 Thực tế

- `game/troi-doi.js` (486 dòng) đã đủ: lịch ô 15 phút theo giờ chung, khung giờ VN 35% và ngoài khung 8%, dài 3-5 phút, báo trước 60 giây, né sự kiện lớn, `?troiDoi=<kieu>:<giây>`.
- Đủ 5 kiểu ở cả hình, tiếng, icon: sầm (lớp chàm), mưa (hạt 1x3, gợn nước, cá cắn nhanh 1,3), xoáy (vòng gạch trắng quay, 4 vòng ngọc), sương (4 dải), giông (sầm 0,3, mưa nặng, chớp, xoáy).
- Số liệu ở `choi-chung/du-lieu.json` mục `troiDoi`; lọc loài trong `chonCa` (`choi.js` dòng 536), hệ số cắn qua `heSoCho`.
- Chạy thử thấy: chip "Giông · 1:27" và "Nước xoáy · 4:35" đúng hàng chip, mưa pixel rơi, vòng xoáy ngọc hiện ở bước 5 màn mở đầu, dòng mẹo "Đang nước xoáy...", không lỗi JS.
- Thiếu: `game/README.md` chưa nhắc Trời đổi; chưa đo FPS điện thoại; người câu giả chưa đội nón khi mưa (không bắt buộc); lúc Giông chạy thử, lớp sầm khó thấy bằng mắt.

### 3.2 Đề xuất giữ Nước xoáy

- Là kiểu duy nhất cùng Giông mở được Thần Thoại (Thuồng Luồng Con có `troiDoi: {chi, kieu: ["xoay","giong"]}`); Huyền Thoại `chi` (Cá Chép Hóa Rồng, Thần Thác Bạc) ra với mọi kiểu nên xoáy cũng đủ.
- Có lối chơi riêng: thả phao vào vòng xoáy thì Thần Thoại có thể ra, Huyền Thoại gấp 4; trùng nước lớn thì Thần Thoại gấp đôi nữa.
- Hình đặc trưng nhất (vòng ngọc) và màn mở đầu đã xem trước đúng kiểu này.
- Nhẹ máy hơn Giông (Giông tới 850 hạt mưa và chớp); cả 3 map đang mở đều có nước câu được cho vòng xoáy.
- Lớp sầm 0,2 vẫn dùng cho xoáy nên giữ.

### 3.3 Cách tắt phần còn lại (để dành, không xoá)

- Dữ liệu: `tiLe` của `sam`, `mua`, `suong`, `giong` về 0, `theoMap` của Đồi Thông bỏ `mua`, `suong`; `chonKieu` đã bỏ kiểu trọng số 0 nên không cần sửa code lịch.
- Code nằm im, giữ để mở lại: khối mưa và gợn mưa, khối sương, khối chớp và `samXa`, nhánh Thần Thoại `moiCho` của Giông, `heSoCho` (chỉ mưa dùng), lớp tiếng `lopMua`, `suKienGiot`, các dòng `TROI_AM` khác xoay, 4 icon `troi-sam/mua/suong/giong`.
- `?troiDoi=<kieu khác>` vẫn ép được để thử khi làm tiếp.
- Sửa chữ cho khớp: lời Ông Ba bước 5 (`npc/du-lieu.json` dòng 38 "sầm tối, mưa rào, nước xoáy"), việc `kn-troi-doi` (dòng 142), câu nói NPC dòng 221 "Trời sầm kiểu này"; loa báo chỉ còn câu Nước xoáy.
- Ghi trong `game/README.md` và `khe-nut.md` mục 4.3 là 4 kiểu kia để sau.

## 4. Chi tiết theo nhóm

### 4.1 Khe nứt

- Việc 2: dữ liệu `nhom`, `troiDoi`, `kyVat` đủ 7 con; `kraken-con` thành `bach-tuoc-con` kèm chuyển bản lưu trong `napS` (`gui-man.js` dòng 154-178); Rùa Đá Sơn Tinh, Ốc Gạo Thần có đủ ảnh thẻ, bóng, cảnh, x1, `rig.json` `ca`.
- Việc 2: gọi bống ở `game/goi-bong.js` nối chat, nước `gieng` dựng bằng `map/cong-cu/dung_map.py`, hồi 10 phút; Sổ cá có chip nhóm, khung ngọc; danh hiệu mở hết map bỏ qua nhóm khe nứt.
- Việc 2: `sinh-vat/README.md` còn số cũ (Bến Ông Ba 11 con, Đồi Thông 10 con, đợt tới 5) và chưa nói các khoá mới.
- Việc 3: `game/mo-dau.js` đọc kịch bản `keChuyen` của Ông Ba; chạy thử thấy hộp thoại chân dung, Tiếp, Bỏ qua, bước 5 xoáy, bước cuối tặng Cần Tre và 20 giun, rồi HUD hiện "Ông Ba nhờ · 2/5 Câu 3 con".
- Việc 3: bước 5 xem trước chỉ `xoay` 6 giây (thiết kế ghi sầm, mưa, xoáy 4 giây), khớp với việc giữ Nước xoáy.
- Việc 4: thước lực viền ngọc không thấy trong `gui-cau.js` (chưa chắc, cần chạy thử).
- Việc 5-9: `vat-pham/du-lieu.json` `nangCap.toiDa` vẫn 5, `skin` chỉ 2 món cũ, `noiThat` chưa có món khe nứt, chưa có khoá phao; `choi-chung.js` gửi kiểu cần nhưng chưa gửi phao.
- Việc 10: theo `khe-nut.md` mục 6.5; danh hiệu "Trùm Ao Ông Ba" đổi thành "Trùm Bến Cây Gạo", giữ id; làm sau cùng để không đụng file các terminal đang sửa.

### 4.2 Bãi Biển (việc 13): 5 câu chờ duyệt

- Bố cục đất trái, biển phải, kè đá ra hải đăng, cỡ 1792x1024 ô.
- Tên "Bãi Biển" hay tên địa danh.
- Bến thúng trong vịnh, thúng chỉ là cảnh.
- Sự kiện ban ngày "Sáng sớm ra khơi".
- Loài đặc biệt Thần Rùa Biển (Huyền Thoại) hay thêm Cá Ông (Thần Thoại).
- Rủi ro ghi sẵn: camera đầu kè thành màn nước trống, sóng vỗ bờ tốn lượt vẽ điện thoại, tông cát khô và ướt.
- Map mới theo khe nứt cần thêm 1 con khe nứt và 1 kỷ vật, và bộ đổi Cần Khương Tử Nha thêm kỷ vật đó.

### 4.3 Ý chưa có tài liệu

- "Map sống" (15), "kinh tế do máy chủ" (20 có ghi ở `choi-chung/README.md` mục chỗ còn yếu), "tách choi.js" (42): không có bản thiết kế; cần viết đề bài trước khi giao.

### 4.4 Nguồn

- `tai-lieu/quy-trinh-agent/trang-thai.md` mục 0 và 4, `viec-dang-do/KN*.md`.
- `tai-lieu/thiet-ke/khe-nut.md`, `thiet-ke-game.md`, `npc-dong.md`.
- Mục chỗ còn yếu của `game/`, `map/`, `npc/`, `gui/`, `choi-chung/`, `sinh-vat/`, `vat-pham/` README; `tai-lieu/danh-gia/choi-thu-03.md`; `map/phac-thao/bai-bien.md`, `ao-lang.md`, `bo-song.md`.
