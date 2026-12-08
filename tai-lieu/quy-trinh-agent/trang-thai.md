# Trạng thái dự án (bàn giao giữa các phiên)

Cập nhật lần cuối: 2026-12-08, hoàn thành **Đợt 1 Hướng A (2D Vẽ Mềm)** kèm bản **Playable Demo tiếng Anh/Việt** (vào thẳng Bãi Biển & Làng Cối Xay Nước, đi bộ, thay đồ, thú cưng, xe, câu cá 32 loài) và gộp lên `main`.
Main cập nhật file này cuối mỗi phiên và ở mỗi mốc.

## 0A. Mốc Đợt 1 Hướng A — Vertical Slice 2D Vẽ Mềm & Recruiter Playable Demo (`main`)

- **Pipeline ảnh mềm chuẩn (`cong-cu-chung/xu_ly_mem.py`)**: tách nền, khử quầng trắng, bỏ chấm vụn, làm mượt mép, gia cố viền `#3F2E2B`, LUT nắng ấm, thu nhỏ premultiplied alpha.
- **Nhân vật 2D vẽ mềm không Spine (`nhan-vat/cong-cu/dung_mem.py`, `game/rig-mem.js`, `game/canh.js`)**: 3 phom vẽ mới 3 hướng (nam gile, nữ váy yếm, bob áo khoác gió + giày thể thao) cùng biến thể màu, 8 tóc, 6 nón, 7 biểu cảm tự động (`binh-thuong`, `chop-mat`, `vui`, `tap-trung`, `ngac-nhien`, `keo`, `buon`), 392 mảnh sạch (0 cảnh báo vụn), đã sửa sạch lỗi mắt kép trong tóc, vạt áo/váy tách khi giơ cá, vết má `ngac-nhien`, cổ cắn/ngồi xe, `anhMem()` nét 2x trên Tủ đồ & Avatar.
- **Thú cưng, xe & vật phẩm mềm (`vat-pham/cong-cu/dung_mem_vp.py`, `sinh-vat/cong-cu/xuat_the.py`, `game/thu-cung-canh.js`, `game/xe-ve.js`)**: 4 thú cưng (72 khung), 8 xe (138 khung), 6 thẻ cần câu/skin 2D mềm mới và toàn bộ 138 bóng Sổ cá mượt không bậc thang pixel.
- **GUI & Icon 100% vẽ mềm (`game/gui-mem.css`, `game/gui-co.js`, `gui/cong-cu/lam_icon.py`, `index.html`)**: 57/57 icon mượt `.webp` 160px (đã vẽ mới 16 icon còn lại), màn tải vẽ mềm không ảnh pixel cũ.
- **Playable Demo EN/VI (`game/i18n.js`, `game/choi.js`, `game/gui-man.js`)**: mặc định tiếng Anh (`en`) + nút chuyển nhanh `EN / VI` (và `?lang=vi`), vào thẳng Bãi Biển (`Sunny Beach`) và chuyển nhanh sang Làng Cối Xay Nước (`Watermill Village`), mở sẵn toàn bộ trang phục mềm, 4 thú cưng, 6 xe, 99 mồi mỗi loại và 32 loài cá/sinh vật khe nứt chia 2 map, bán cá ngay trong Giỏ cá, không phụ thuộc máy chủ Supabase (`?mem=0` giữ bản pixel cũ).
- **Nghiệm thu Chrome thật (CDP)**: đã kiểm tra PC 1568×712 DPR 1,25 (EN/VI, Tủ đồ, Thú cưng, Xe, trọn vòng câu cá lên Thẻ kết quả, bán cá trong Giỏ, Cần câu, Sổ cá, Cài đặt, Bản đồ, đổi sang Làng Cối Xay Nước) và Điện thoại ngang 844×390 DPR 3 (HUD chiếm 9,8% màn); 0 lỗi JS, 0 tài nguyên 4xx, 0 rò rỉ chữ tiếng Việt ở chế độ EN.

## 0. Mốc 2026-10-06: phát hành SV, FX1, FX2

Bản online https://xom-cau.vercel.app/ là `main` `508da70` (gộp nhánh `dang-lam-2026-10-05`): mở rộng sinh vật và rác (132 loài kèm lễ hội), sửa GUI và lối chơi điện thoại, người câu giả không đè vật map, Ông Ba trước chõng tre.
Nghiệm thu chung (server tự viết cổng 8770, CDP `Emulation.setDeviceMetricsOverride`, không dùng `tab.emulate`): máy tính 1536x776 DPR 1,25 và 1920x970, điện thoại 844x390 và 740x360 DPR 3 UA iPhone thao tác chạm; tạo nhân vật, kể chuyện Ông Ba, cá tập, câu đủ 7 bậc ở cả 3 map bằng `epCa`, chợ, tủ đồ, shop, bản đồ, đổi map, nhà (mua, Dẫn tới nhà, đặt đồ, Bật TV phát YouTube), Thi câu tới Kết quả; không lỗi JS, không tài nguyên 4xx.
Sửa lúc nghiệm thu (commit `d5636fb`): video TV khoét hộp thân người khi đứng trước tivi; chữ cổng Xóm Nhà không đè tên mình và hạ dưới loa phường; chân nhân vật trong Tủ đồ không bị hàng nút xoay che, điện thoại đứng trên cỏ; dòng gợi ý bảng Thi câu không còn chữ tối trên nền tối (trùng lớp `.goi-y`); lời Ông Ba căn giữa trên điện thoại; chip trong nhà "người" thay "người câu"; cảnh báo "Cá Hiếm bán rồi là hết khoe" chỉ khi giỏ có cá Hiếm trở lên; tên cá dài chia dòng cân.
Kiểm bản online bằng trình duyệt hiện (844x390): vào game, cá tập, ảnh thẻ sinh vật mới tải được, không lỗi JS.
Chỗ còn yếu: lúc đang hướng dẫn người mới, bảng Thi câu luôn thu gọn (`#gui.tap-trung`) nên không thấy hạng và kết quả; x1 Cá Tai Tượng tối hơn ảnh thẻ, râu Tép Râu Thông x1 khác ảnh thẻ.

### Đang làm

- Người dùng chốt (2026-10-06): cả game chuyển sang kiểu vẽ mềm nét, vật chính diện kiểu Pokemon 2D, không yếu tố quốc gia; bỏ Bến Cây Gạo, Phố Cầu Son; thế giới mở rộng dần nhiều map; luật mới ở `AGENTS.md` (mục 0 tới 10).
- Bãi Biển kiểu mới xong ở nhánh `huyle2904/map-bien-mem` (2400x1400 ô, `?mem=1&map=bai-bien`): chưa có cá biển, NPC, con vật; còn rừng mép lặp cây.
- Nhân vật mềm thử ở nhánh `huyle2904/thu-ban-mem` (`?mem=1`, bộ Luffy): cần gương mặt có tròng mắt và bộ biểu cảm, sửa chấm vụn cạnh mũ khi quay trái.
- Cloudflare Durable Objects (nhánh `huyle2904/cloudflare-realtime`) và kinh tế do máy chủ quyết (nhánh `huyle2904/kinh-te-may-chu`, gồm cả Cloudflare, chỉ bật khu `thu`): xong, chưa gộp; trước khi bật khu `that` kiểm trần chuyển xu với tài khoản `huyln1` (khoảng 100 triệu xu).

### Luật người dùng đặt trong phiên này

- Terminal con chạy Claude Opus 5.5; GPT chỉ để sinh ảnh; không dùng Fable. Hết hạn mức thật thì dừng, không đổi model.
- Bộ canh quota 70% đã tắt theo lời người dùng; nếu bật lại thì đóng terminal con thay vì gửi Esc (Esc làm omp nhảy model sang Fable).
- Góc nhìn cố định mọi thiết bị như màn 1960x888 thấy 980x445 ô (`AGENTS.md` mục 3, `game/README.md`).
- Ông Năm Chèo là cá sấu khổng lồ sống lâu thành tinh (sinh vật khe nứt Thần Thoại), không phải rắn.

### Chờ người dùng

- Thân Meowa: muốn dùng thật thì cần mua thêm credit Meowa (còn 30) để sửa 2 hướng chéo to hơn 7% và làm dáng đi các hướng còn lại.
- Map 1 (khởi đầu) và map 2 của thế giới mới: gợi ý Làng Cối Xay Nước và Thị Trấn Bên Sông; tên NPC, map, cá đổi sang kiểu chung hay giữ tiếng Việt; câu chuyện khe nứt bản chung (người dẫn đường là ông thợ câu từng gác hải đăng).
- Đổi mật khẩu `admin2904`, xoay key Meowa đã lộ trong chat; chạy một lần lịch sao lưu bằng PowerShell quyền admin.

## 1. Hướng đã chốt

- Kiểu vẽ (2026-10-06, thay hướng pixel cũ): `AGENTS.md` mục 3; bản pixel ghi ở dưới chỉ còn mô tả bản đang chạy.
- Bản đang chạy (pixel): cảnh, GUI, diễn viên pixel; diễn viên pixel B; cá giơ tay, cần, dây, phao vẽ mịn.
- Nội dung trước, map sau: mỗi map có cá riêng theo loại nước, NPC tương tác, cửa hàng hoặc việc riêng, sự kiện riêng (`tai-lieu/thiet-ke/thiet-ke-game.md` mục 1).
- Map bản đang chạy: Bến Cây Gạo, Phố Cầu Son, Đồi Thông Thác Bạc, 3 nhà riêng (sẽ thay bằng thế giới mới).
- Vật map kiểu mới lưu thư viện chung `map/thu-vien-mem/` (thư viện pixel cũ `map/thu-vien/`).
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
