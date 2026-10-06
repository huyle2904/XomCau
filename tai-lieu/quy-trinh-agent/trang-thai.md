# Trạng thái dự án (bàn giao giữa các phiên)

Cập nhật lần cuối: 2026-10-06, SV, FX1, FX2 đã nghiệm thu từng phần; phần Phát hành đang dở, người dùng làm tiếp ở thiết bị khác.
Main cập nhật file này cuối mỗi phiên và ở mỗi mốc.

## 0. Bàn giao 2026-10-05 tối: việc đang dở (nhánh `dang-lam-2026-10-05`)

Ba việc SV, FX1, FX2 nằm trên nhánh `dang-lam-2026-10-05` (tách từ `main` `715333e`), đã nghiệm thu từng phần, chưa gộp, chưa deploy.
Nhánh cũ `dang-lam` trên remote là của đợt trước, đã gộp vào `main`, không dùng nữa.
Bản online https://xom-cau.vercel.app/ là `main` `715333e`: góc nhìn cố định mọi thiết bị, thử thân Meowa (`?than=meowa`), tóc và vành nón không hở.
Đề bài đầy đủ của từng việc ở `tai-lieu/quy-trinh-agent/viec-dang-do/SV.md`, `FX1.md`, `FX2.md`.

### Đã xong (commit `243f21e` và commit ghi file này, cùng nhánh)

1. SV: soi game máy tính 1536x776 và điện thoại 844x390 DPR 3.
   Câu bằng `epCa` 14 loài mẫu mỗi map (Bến, Phố, Đồi), đủ mọi bậc, không lỗi JS.
   Chợ bán hết giỏ 30 con được; Sổ cá đúng số (Bến 41, Phố 46, Đồi 39, tổng 132 kèm lễ hội), không ảnh hỏng.
   Soi 138 x1: không chấm vụn; 5 con có nét 1 px không viền là râu, vây sợi cố ý (cá leo, sặc điệp, tai tượng, tầm, tép râu thông).
   Trang duyệt có thêm `?nhom=9`; ảnh duyệt `mo-rong.png`, `mo-rong-dot-2.png`, `the-net.png` dựng lại, xoá ảnh tạm `mo-rong-lo-1.png`; `sinh-vat/README.md` cập nhật.
   Chỗ còn yếu: x1 Cá Tai Tượng tối hơn ảnh thẻ; râu Tép Râu Thông x1 khác ảnh thẻ.
2. FX1: màn đầu "Chơi ngay" nổi bật, đặt đồ trong nhà, máy tính 1536 và 1920 (Tủ đồ, shop, Bản đồ, Việc, nhà), README.
3. FX2: lỗi "trang tự tải lại 3 giây" không tái hiện trong phiên giả lập sạch (do bộ thử `tab.emulate` và server 8765 chết), không sửa code game.
   Đã kiểm bằng chạm: cá tập, luật một lần cuộn, việc ngày lúc hướng dẫn, Mục tiêu tiếp, Dẫn tới nhà, Nhà của tôi, joystick trượt góc vật, Bật TV và YouTube chạy, phóng phòng.
4. Sửa thêm lúc nghiệm thu: thẻ cá thành lưới 3 hàng (chip không đè con vật), chữ bay xếp chồng không đè nhau, tên mình trên đồ đạc làm mờ (`.nhuong`), nhãn cổng nhà kẹp trong màn, gợi ý vật cản không hiện khi gần nước, huy hiệu "!" tab Sổ cá không che số.

### Phát hành: còn lại (làm theo thứ tự)

1. Xong (2026-10-06): người câu giả không đứng chỗ hình người đè hình vật map (`deVat` trong `game/choi.js` `chonNguoiGiaO`; thử 6 lượt mỗi map với `?nguoi=80`, 40 người đứng câu, không ai đè vật, chó dưới cây gạo trống); Ông Ba dời ra trước góc trái chõng tre (858, 432) vì chõng vẽ đè che mặt (`map/cong-cu/dung_map.py`, dựng lại `ben-ong-ba.json`), nói chuyện vẫn mở được. Người câu giả đè nhân vật ở Đồi là do bộ thử dịch nhân vật bằng `datViTri`, không sửa.
2. Nghiệm thu chung trên nhánh này: máy tính 1536x776 DPR 1,25 và 1920x970; điện thoại 844x390 và 740x360 DPR 3, UA iPhone, thao tác chạm; không lỗi JS, mọi ảnh tải được.
3. Gộp `dang-lam-2026-10-05` vào `main`, push.
4. Deploy từ `git archive HEAD` bằng `npx vercel deploy --prod`, kiểm https://xom-cau.vercel.app/.
5. Cập nhật file này (bỏ mục 0, ghi mốc mới).

Ghi chú bộ thử: server mặc định `python -m http.server` hay rớt kết nối khi tải nặng; phiên trước dùng server tự viết có backlog lớn ở cổng 8770 (ngoài repo).
Không dùng chế độ thiết bị `tab.emulate` của trình duyệt tự động (gây tải lại liên tục); dùng CDP `Emulation.setDeviceMetricsOverride` và `setTouchEmulationEnabled`.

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
