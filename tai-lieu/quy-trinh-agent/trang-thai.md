# Trạng thái dự án (bàn giao giữa các phiên)

Cập nhật lần cuối: 2026-10-05, người dùng dừng mọi việc để mai làm tiếp ở máy khác.
Main cập nhật file này cuối mỗi phiên và ở mỗi mốc.

## 0. Bàn giao 2026-10-05: việc đang dở (nhánh `dang-lam`)

Mọi việc dưới đây bị dừng giữa chừng và đẩy nguyên trạng lên nhánh `dang-lam` (chưa gộp vào `main`, chưa deploy).
Bản online https://xom-cau.vercel.app/ vẫn là mốc 5 (`855d91f`).
Lúc dừng: game vào được, đổi map được, không lỗi JS (kiểm 1536x776), mọi file `game/*.js` qua `node --check`, mọi JSON đọc được.
Đề bài của từng việc dở nằm ở `tai-lieu/quy-trinh-agent/viec-dang-do/` (giao lại cho terminal con bằng đúng file đó, nói rõ "làm tiếp, đọc file đã sửa trước").

### Đã xong trong nhánh

- Pixel B (người dùng duyệt phase 1): nhân vật pixel 2 px mỗi ô, 5 hướng vẽ thật + 3 hướng lật, mọi tư thế; mọi người (người chơi, NPC, NPC động, người câu giả) vẽ pixel (PB4).
  Phase 2: 26 món đồ người chơi còn lại (`python nhan-vat/cong-cu/dung_pixel.py`, ảnh duyệt `nhan-vat/xem/pixel-b*.png`).
  Phase 3: 8 xe (góc 3/4 từ trên, thấy nóc) và 4 thú cưng (`vat-pham/cong-cu/dung_xe.py`, `dung_thu_cung.py`, ảnh duyệt `vat-pham/xem/xe-pixel-b.png`, `thu-cung-pixel-b.png`).
  Thân người che cần, dây, phao khi quay lưng (lỗi người dùng báo).
- Bộ Luffy (mũ rơm dải đỏ, áo, quần, dép rơm) và đồ người nhện vẽ lại pixel, bán ở cô Mai (người dùng cho phép đồ có bản quyền: dự án cá nhân).
- Thiết kế đã duyệt: `tai-lieu/thiet-ke/khe-nut.md` (câu chuyện khe nứt, Trời đổi, sinh vật khe nứt, kỷ vật, màn mở đầu, đổi tên Bến Ông Ba thành Bến Cây Gạo).

### Dở dang (làm tiếp theo thứ tự)

1. PB4 xong (`viec-dang-do/PB4-pixel-b-npc.md`): mọi NPC, NPC động, người câu giả vẽ pixel B đúng bộ (22 áo, 5 quần, 8 nón, 3 dép NPC, 5 tóc NPC); gương mặt Tươi, Xinh, Cụ ông, Cụ bà, Giang hồ (3 mặt sau GPT Image 2, `nhan-vat/xem/pixel-b-mat.png`), chọn ở Tạo nhân vật và Tủ đồ, lưu trong `trangPhuc.mat`, gửi qua presence; rig mềm của người đã bỏ (`rig.json` chỉ còn `ca`, `nhan-vat/cong-cu/xuat_ca.py`); danh mục đồ ở `nhan-vat/du-lieu.json`; ảnh duyệt NPC `npc/xem/npc-trang-phuc.png`. `sinh-vat/README.md` còn nhắc `nhan_vat_manh.py` (KN2 sửa: lệnh ghi `ca` nay là `python nhan-vat/cong-cu/xuat_ca.py`).
2. KN1-KN3 xong phần chạy thử (BETA1, 2026-10-05): Trời đổi chỉ bật Nước xoáy (4 kiểu kia `tiLe` 0, code giữ, `?troiDoi=<kiểu>:<giây>` vẫn ép được); gọi bống, bản lưu `kraken-con`, 2 con mới, màn mở đầu 7 bước (máy tính, điện thoại, Bỏ qua, nghe lại), việc "câu lúc trời đổi", ăn mừng, cột ngọc người khác thấy (2 máy thật), bảng kéo khung ngọc, bán cộng kỷ vật đều đã thử.
   Kỷ vật đang ẩn khỏi GUI (`HIEN_KY_VAT = false` ở `game/gui-man.js`; cách bật lại: `game/README.md` mục Khe nứt và Trời đổi).
   BETA1 cũng: tải lại nhanh hơn (trường khoảng cách Felzenszwalb, bỏ giữ màn xe buýt lần nạp đầu, font tại chỗ `gui/font/`), HUD điện thoại gọn theo ảnh người dùng (`game/hud-dt.js`: nút gom giao tiếp, 3 nút Bản đồ, Nhiệm vụ, Thông tin; che 12,3% ở 844x390), góc nhìn Xa, Vừa luôn khác nhau (mặc định Xa). Số đo ở `game/README.md`, `gui/README.md`.
3. Còn của khe nứt: thước lực, ăn mừng đã có; chưa có ảnh soi trên điện thoại thật; FPS chỉ đo bằng Chromium headless.
5. KN5 Dùng kỷ vật (`KN5-ky-vat.md`): vừa giao, gần như chưa làm.
6. KN4 Đổi tên hiện Bến Ông Ba thành Bến Cây Gạo (`khe-nut.md` mục 6.5): làm sau cùng, khi các việc trên xong.
7. Nghiệm thu toàn bộ (máy tính 1536x776 DPR1.25, điện thoại 844x390 DPR3), gộp `dang-lam` vào `main`, deploy.

### Luật người dùng đặt trong phiên này

- Quota Claude 7 ngày chạm 70% thì dừng mọi task, chừa 30% cho người dùng (bộ canh: `viec-dang-do/canh-quota.py 69`, chạy nền; nó gửi Esc cho mọi terminal con, chắc nhất là đóng terminal con).
- Quota GPT (Codex 7 ngày, gói Plus) lúc dừng khoảng 60%; mỗi terminal dừng sinh ảnh ở 80%.
- Chỉ dùng model Claude và GPT; vẽ bằng GPT Image 2 kèm ảnh chuẩn làm tham chiếu.
- Xe, thú: luôn góc 3/4 từ trên (thấy nóc, yên, lưng), không vẽ như nhìn ngang.
- Tên NPC giữ như hiện tại; 13 con Tếu tạm gác; sức khoẻ nước chưa làm.

### Chờ người dùng

- Duyệt phác thảo bãi biển (`map/phac-thao/bai-bien.png`).
- Supabase Free (100 sự kiện/giây) hay nâng gói/Cloudflare.
- Vịt con và gà con pixel khá giống nhau (cùng vàng), có thể cần đổi màu gà con.

## 1. Hướng đã chốt

- Thế giới pixel (`AGENTS.md` mục 3): cảnh, GUI và diễn viên (nhân vật, NPC, người câu giả, xe, thú cưng) đều pixel; diễn viên là pixel B (2 px mỗi ô, 5 hướng vẽ thật + 3 lật); cá giơ tay, cần, dây, phao vẽ mịn.
- GUI, HUD là pixel kiểu bản cũ `ed8b846`; icon pixel nét gấp đôi; ảnh sinh vật trong GUI là ảnh thẻ nét; cần, dây, phao vẽ mịn.
- Nội dung trước, map sau: mỗi map có cá riêng theo loại nước, NPC tương tác, cửa hàng hoặc việc riêng, sự kiện riêng (`tai-lieu/thiet-ke/thiet-ke-game.md` mục 1).
- Map đang mở: Bến Cây Gạo, Phố Cầu Son, Đồi Thông Thác Bạc, 3 nhà riêng; Ao Làng, Bờ Sông tạm gác; bãi biển chờ duyệt phác thảo.
- Vật map dùng lại được lưu thư viện chung `map/thu-vien/`.
- Chuyển map luôn qua màn xe buýt; NPC bấm vào nói chuyện, cửa hàng theo từng NPC.
- Chơi nhiều người thật bằng Supabase Realtime (project `xom-cau`, ref `ydsochspzftcoofghezz`, Singapore; khoá công khai và mật khẩu database ở `C:\Users\Administrator\.xomcau\`, không vào repo).
- Đẩy code: mỗi mốc ổn thì commit, push `main`, deploy `https://xom-cau.vercel.app/` (deploy từ `git archive HEAD` bằng `npx vercel deploy --prod`); nhánh `moc-truoc-cai-thien` giữ bản push đầu (`929f994`) để quay lại.

## 2. Đã xong (tới commit `929f994`)

- GUI pixel bản cũ, icon pixel nét, phần điện thoại của bản mới.
- Diễn viên mềm, bỏ bộ nhân vật pixel; ảnh chuẩn `nhan-vat/xem/nhan-vat-chuan.png`.
- Bến Cây Gạo lược chi tiết, sông tới mép dưới, ruộng 3 thửa lúa nước.
- Màn xe buýt khi chuyển map; NPC nói chuyện, 9 NPC Phố Cầu Son trong `npc/du-lieu.json`.
- Sửa mất thẻ cá khi bấm mặt nước lúc cá đang lên.
- Phác thảo Phố Cầu Son, Đồi Thông Thác Bạc (`map/phac-thao/`, script `map/cong-cu/ve_phac_thao.py`); khung mẫu Phố Cầu Son, thư viện vật chung.
- Xe mềm bước 1 (xe máy 8 hướng, xe đạp, xe kiểu VF3, xe buýt mềm cho màn chuyển map).
- Chơi thử lần 1 bằng vai người chơi 19 tuổi: `tai-lieu/danh-gia/choi-thu-01.md`.

Mốc đã đẩy (push `main` và deploy `https://xom-cau.vercel.app/`):

- `dc83ad0` mốc 2: câu có kỹ năng, chơi chung thật (Supabase, phòng 8 người, đăng nhập ẩn danh), người mới với Ông Ba, việc ngày, HUD gọn, âm thanh WebAudio, Phố Cầu Son vào game, ẩn Ao Làng và Bờ Sông.
- `84481c4` mốc 3: sự kiện theo map, bảng cá to nhất hôm nay, thẻ khoe có QR mời, danh hiệu, bóng chân, kinh tế phố; commit này chụp cả cây làm việc lúc đó nên có phần dở của các việc đang chạy (bể cá, bạn bè, đồ NPC, map 3), game vẫn chạy được.

## 3. Đang làm: đợt cải thiện 1

Kế hoạch, hợp đồng, người làm, việc đã xong: `tai-lieu/quy-trinh-agent/dot-cai-thien-1.md`; chơi thử: `tai-lieu/danh-gia/`.
Terminal (Opus 5.5 xhigh): Gameplay, Nội dung HUD, Lập trình, Vẽ map, Vẽ diễn viên, Map 3.
Main tự duyệt mẫu thay người dùng khi vắng (người dùng cho phép), ghi lý do duyệt ở báo cáo mốc.
Cách chụp mốc: chụp cây làm việc ra thư mục tạm, chạy thử trên bản chụp (cổng 8770), đạt thì commit bản chụp qua git worktree tách rời, push `main`, deploy từ `git archive`, rồi `git reset --mixed origin/main` ở cây chính để giữ việc đang dở.

## 4. Chờ người dùng

- Phác thảo: câu hỏi mục 10 của `map/phac-thao/pho-cau-son.md` và `doi-thong-thac-bac.md` (đang làm theo mặc định trong phác thảo).
- Công dụng của xe (trang trí, đi nhanh trong map, đi map xa) chưa chốt.
- Tên bán trong game của xe kiểu VF3 (nhãn hiệu thật) trước khi phát hành.
- 4 con có ảnh thẻ khác bản x1 đã duyệt (danh sách ở `sinh-vat/README.md`).
- Hình thức đăng ký tài khoản đơn giản chưa chốt; nếu dùng email thì cần SMTP riêng trước khi mở công khai vì máy gửi mặc định Supabase Free chỉ 2 thư mỗi giờ cho cả project và không sửa được mẫu thư.
- Đường truyền cho thế giới chung: giữ Supabase hay chuyển Cloudflare Durable Objects (`tai-lieu/tham-khao/choi-nhieu-nguoi/bao-cao.md`), có bật Turnstile chống bot không; không còn câu hỏi về cỡ phòng vì người dùng đã chốt không chia phòng.
- Hỏi luật sư về giấy phép G1 (NĐ 147/2024) trước khi phát hành công khai.

## 5. Ghi chú

- Ảnh chụp tạm để soi nằm ngoài repo (`%TEMP%\xom-so-gui` phục vụ ở cổng 8767), không commit.
- Python: dùng `C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe`; `python` trên PATH là stub Microsoft Store.
- Server thử: 8765 phục vụ repo (game ở `/`), 8767 phục vụ ảnh soi tạm.
