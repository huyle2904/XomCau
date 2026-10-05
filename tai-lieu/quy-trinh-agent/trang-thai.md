# Trạng thái dự án (bàn giao giữa các phiên)

Cập nhật lần cuối: 2026-10-05 22:35, người dùng dừng mọi việc để mai làm tiếp ở máy khác.
Main cập nhật file này cuối mỗi phiên và ở mỗi mốc.

## 0. Bàn giao 2026-10-05 tối: việc đang dở (nhánh `dang-lam-2026-10-05`)

Ba việc dưới đây bị dừng giữa chừng và đẩy nguyên trạng lên nhánh `dang-lam-2026-10-05` (tách từ `main` `715333e`, chưa gộp, chưa deploy).
Nhánh cũ `dang-lam` trên remote là của đợt trước, đã gộp vào `main`, không dùng nữa.
Bản online https://xom-cau.vercel.app/ là `main` `715333e`: góc nhìn cố định mọi thiết bị, thử thân Meowa (`?than=meowa`), tóc và vành nón không hở.
Lúc dừng: mọi file JS sửa đổi qua `node --check`; game chưa được nghiệm thu lại sau khi ghép ba việc.
Đề bài đầy đủ của từng việc (kèm trạng thái lúc dừng) ở `tai-lieu/quy-trinh-agent/viec-dang-do/SV.md`, `FX1.md`, `FX2.md`: mở terminal con bằng Claude Opus 5.5 (`omp --model=anthropic/claude-opus-5-5:high`), giao đúng file đó; GPT chỉ để sinh ảnh.

### Việc dở

1. SV, mở rộng sinh vật và rác (`tai-lieu/thiet-ke/sinh-vat-mo-rong.md`): mỗi map đang mở khoảng 30 sinh vật, đủ 6 bậc ở cả loài thật và khe nứt; 13 con Tếu thành khe nứt bậc thấp; 25 rác mới (ủng, Nokia 1280, ống chích thú y, quần xì hoa...); con săn theo giờ, con nước, Nước xoáy; 42 `goiY`.
   Ảnh, dữ liệu, atlas, `rig.json` mục `ca` đã xong (ảnh duyệt `sinh-vat/xem/mo-rong.png`, `mo-rong-dot-2.png`); còn soi trong game máy tính và điện thoại, ảnh duyệt cuối, README.
   Biển (cá mập, cá mập sát thủ, Cá Ông chỉ chụp rồi thả) mới thiết kế, chưa vẽ.
2. FX1, GUI điện thoại theo báo cáo chơi thử (`viec-dang-do/bao-cao-choi-thu.md`; ảnh của báo cáo không đẩy lên, nằm ở máy cũ `%TEMP%/xomcau-ct/`): Tủ đồ màn thấp, nút hành động shop và Bản đồ, chữ cảm ứng thay phím, bớt chữ lúc học câu, Thi câu chốt danh sách dự thi đầu vòng, Chơi ngay nổi bật, đặt đồ trong nhà.
   Còn kiểm màn đầu, đặt đồ trong nhà, máy tính, README.
3. FX2, lối chơi điện thoại: cá tập trong hướng dẫn, Dẫn tới nhà, joystick trượt qua góc vật, Bật TV, phóng phòng trong nhà, Mục tiêu tiếp, việc ngày tính từ lúc tạo nhân vật.
   Đang kẹt: trên điện thoại giả lập trang tự tải lại khoảng 3 giây một lần, chưa rõ do sửa của FX2 hay có sẵn; tìm nguyên nhân trước (thử cùng cảnh trên `main`).
4. Main: nghiệm thu chung (máy tính 1536x776, 1920x970; điện thoại 844x390, 740x360 DPR 3, thao tác chạm), gộp vào `main`, deploy theo quy trình cũ.

### Luật người dùng đặt trong phiên này

- Terminal con chạy Claude Opus 5.5; GPT chỉ để sinh ảnh; không dùng Fable. Hết hạn mức thật thì dừng, không đổi model.
- Bộ canh quota 70% đã tắt theo lời người dùng; nếu bật lại thì đóng terminal con thay vì gửi Esc (Esc làm omp nhảy model sang Fable).
- Góc nhìn cố định mọi thiết bị như màn 1960x888 thấy 980x445 ô (`AGENTS.md` mục 3, `game/README.md`).
- Ông Năm Chèo là cá sấu khổng lồ sống lâu thành tinh (sinh vật khe nứt Thần Thoại), không phải rắn.

### Chờ người dùng

- Thân Meowa: muốn dùng thật thì cần mua thêm credit Meowa (còn 30) để sửa 2 hướng chéo to hơn 7% và làm dáng đi các hướng còn lại.
- Duyệt phác thảo bãi biển (`map/phac-thao/bai-bien.png`), rồi mới vẽ sinh vật biển.
- Supabase Free (100 sự kiện/giây) hay nâng gói/Cloudflare.
- Đổi mật khẩu `admin2904`, xoay key Meowa đã lộ trong chat; chạy một lần lịch sao lưu bằng PowerShell quyền admin.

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
