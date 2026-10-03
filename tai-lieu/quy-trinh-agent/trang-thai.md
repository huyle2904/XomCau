# Trạng thái dự án (bàn giao giữa các phiên)

Cập nhật lần cuối: 2026-10-03, bổ sung yêu cầu người dùng cho lượt Claude tiếp theo.
Main cập nhật file này cuối mỗi phiên và ở mỗi mốc.

## 0. Yêu cầu mới nhất: lượt Claude tiếp theo phải làm theo

Các yêu cầu dưới đây thay thế quyết định cũ về phòng 8 người, đăng nhập ẩn danh và loa tự thu.
Lượt ghi chú này chỉ cập nhật tài liệu, chưa triển khai các thay đổi vào code.

1. **Tài khoản bắt buộc và một server chung:** người chơi đăng ký tài khoản đơn giản rồi đăng nhập để vào game.
   Tất cả vào cùng một thế giới; có 20 người thì cả 20 ở cùng server, cùng map thì cùng thấy nhau.
   Không chia phòng, không tạo nhiều instance của cùng map, không có chọn/đổi phòng.
   Đọc `tai-lieu/thiet-ke/thiet-ke-game.md` mục 5.1 trước khi sửa phần online.
   Không lấy luồng chơi ẩn danh rồi tuỳ chọn giữ tài khoản làm luồng chính; hình thức đăng ký cụ thể chưa chốt.
2. **Loa phường thường trực:** luôn hiện thông báo mới nhất trên màn hình như bản cũ.
   Tin mới thay tin đang hiện, không tự thu về nút loa; bấm phần loa để xem nhiều thông báo hơn.
3. **Khung HUD ổn định:** Túi/Giỏ cá và Sổ cá có cỡ hợp lý theo màn hình, không nhỏ đi khi ít mục hoặc lớn lên khi nhiều mục.
   Giữ cỡ khung ngoài khi đổi tab/lọc nội dung; nội dung dài cuộn hoặc phân trang bên trong.
   Cỡ được thay đổi theo viewport/thiết bị, không theo lượng nội dung.
   Chi tiết và tiêu chí nghiệm thu GUI ở `gui/README.md` mục yêu cầu ngày 2026-10-03.
4. **Nhân vật 8 hướng:** đây là việc phải làm trong lượt tiếp theo, không tiếp tục gác lại dưới nhãn "sau này".
   Bổ sung đủ 8 hướng cho rig mềm dùng chung, toàn bộ trang phục và các tư thế `dung`, `di`, `quang`, `cho`, `can`, `keo`, `gioCa`.
   Bổ sung tư thế ngồi/điều khiển phù hợp từng loại xe; kiểm tra đồ mặc và thứ tự lớp không xuyên hoặc hở khớp.
   Nhân vật của mình, NPC, người câu giả và người chơi thật khác cùng dùng bộ hướng mới đúng cách.
5. **Hoàn thiện phương tiện:** xe đạp, xe máy và xe điện mini phải có thể mua ở chị Hai, chọn, lên/xuống và điều khiển trong game, không chỉ có ảnh 8 hướng.
   Ghép người và xe đúng điểm neo ở cả 8 hướng; lưu xe đã mua/đang chọn và đồng bộ hướng, trạng thái cưỡi cho người chơi khác.
   Kiểm tra di chuyển, va chạm, chuyển map và lên/xuống xe; không lấy việc chưa chốt lợi ích tốc độ hay tên xe làm lý do bỏ cả phần cưỡi xe khỏi kế hoạch.

### Thứ tự việc của lượt tiếp theo

1. Đăng ký/đăng nhập tài khoản.
2. Chuyển online sang một thế giới chung, bỏ phòng.
3. Loa phường hiện tin mới nhất thường trực.
4. Khung Túi/Giỏ cá và Sổ cá giữ cỡ ổn định.
5. Hoàn tất C4 và ghép lưu tiến trình với tài khoản mới.
6. Nhân vật 8 hướng và tư thế ngồi/điều khiển xe.
7. Hoàn thiện phương tiện mua và cưỡi được trong game.
8. Hoàn tất A5: quán nước, đơn bà Sáu, thưởng Sổ cá, độ bền và cá nhỏ trong bể.
9. Chốt D3: làm đẹp Bến Ông Ba và Phố Cầu Son.
10. Hoàn thiện I4: Đồi Thông, điểm xuống xe, thu mua cá, cá hồi nhảy thác và hiệu năng.
11. Hoàn tất B4: lễ hội và chợ phiên.
12. Hoàn thiện J3: thú cưng và các chỉnh sửa trang phục còn dở.
13. Phác thảo Bãi Biển đã đổi theo hình người dùng ngày 2026-10-03: đất/cát bên trái, biển bên phải, kè đá nối ra sân hải đăng, ghềnh phía bắc và vịnh thúng phía nam (`map/phac-thao/bai-bien.png`); chờ người dùng duyệt, chưa dựng map thật.
14. Nghiệm thu toàn bộ trên máy tính, điện thoại DPR 3 và 20 người chơi thật cùng map; kiểm cả nhân vật/xe 8 hướng và giữ các bản vá khởi động.
15. Cập nhật tài liệu, commit, push, deploy và kiểm tra bản online.

### Tiến độ lượt 2026-10-03 (đang ghép, chưa commit)

- Đã sửa và kiểm trong bản đứng riêng: thân nhân vật kín khi đi và khi ngồi xe ở 8 hướng (192 pha thử), bánh xe tách khỏi khung/lốc máy/chắn xích (15/15 hướng ảnh gốc đạt).
- Phố Cầu Son mới (ảnh duyệt 1659x948, `phienBan` `pho-duyet-1659-948`) đã dựng bằng `map/cong-cu/dung_pho_cau_son.py` và chạy trong game: câu được ở hồ, cổng trái về Bến Ông Ba, cổng phải lên Đồi Thông, điện thoại ngang 844x390 DPR 3 không lỗi.
  Bản lưu đứng ở Phố cũ: `choi.js` so `viTri.ban` với `phienBan` của map, khác thì về spawn.
- Thú cưng: khung ảnh 4 con đã dựng (`vat-pham/xem/thu-cung.png`), đang ghép vào game (dispatch J4).
- Đang chạy: lễ hội và chợ phiên (B4, kèm 6 sinh vật/rác lễ và 5 vật trang trí), tài khoản và một thế giới chung (C4), rig 8 hướng và xe trong game.
- Hạn chế đã biết: gói Supabase Free giới hạn 100 sự kiện/giây; 20 người cùng map chỉ đủ khi giữ giao thức theo ý định (gửi khi đổi hướng/đích), cần người dùng chốt nâng gói Pro hay chuyển Cloudflare nếu muốn cập nhật dày hơn.

Khi tiếp tục các việc dở, điều chỉnh chúng theo các yêu cầu này trước; không tiếp tục thiết kế phòng 8 người hoặc loa tự thu dựa trên ghi chép cũ.

## 1. Hướng đã chốt

- Thế giới chia hai lớp (`AGENTS.md` mục 3): cảnh (map, vật map, con vật) và GUI là pixel; diễn viên (nhân vật, NPC, người câu giả, xe, thú cưng, cá giơ tay) là mềm, vẽ mịn đúng nét ảnh gốc `nhan-vat/nguon/goc/`, hiện ở độ phân giải thiết bị.
- GUI, HUD là pixel kiểu bản cũ `ed8b846`; icon pixel nét gấp đôi; ảnh sinh vật trong GUI là ảnh thẻ nét; cần, dây, phao vẽ mịn.
- Nội dung trước, map sau: mỗi map có cá riêng theo loại nước, NPC tương tác, cửa hàng hoặc việc riêng, sự kiện riêng (`tai-lieu/thiet-ke/thiet-ke-game.md` mục 1).
- Map: Bến Ông Ba (đã dựng, đã lược theo khoanh của người dùng), Phố Cầu Son (đang dựng), Đồi Thông Thác Bạc (phác thảo); Ao Làng, Bờ Sông tạm gác, sẽ ẩn khi Phố Cầu Son vào game.
- Vật map dùng lại được lưu thư viện chung `map/thu-vien/`.
- Chuyển map luôn qua màn xe buýt; NPC bấm vào nói chuyện, cửa hàng theo từng NPC.
- Chơi nhiều người thật bằng Supabase Realtime (project `xom-cau`, ref `ydsochspzftcoofghezz`, Singapore; khoá công khai và mật khẩu database ở `C:\Users\Administrator\.xomcau\`, không vào repo).
- Đẩy code: mỗi mốc ổn thì commit, push `main`, deploy `https://xom-cau.vercel.app/` (deploy từ `git archive HEAD` bằng `npx vercel deploy --prod`); nhánh `moc-truoc-cai-thien` giữ bản push đầu (`929f994`) để quay lại.

## 2. Đã xong (tới commit `929f994`)

- GUI pixel bản cũ, icon pixel nét, phần điện thoại của bản mới.
- Diễn viên mềm, bỏ bộ nhân vật pixel; ảnh chuẩn `nhan-vat/xem/nhan-vat-chuan.png`.
- Bến Ông Ba lược chi tiết, sông tới mép dưới, ruộng 3 thửa lúa nước.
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

- Đồ người nhện là bản quyền Marvel, chỉ để thử, không phát hành.
- Ảnh chụp tạm để soi nằm ngoài repo (`%TEMP%\xom-so-gui` phục vụ ở cổng 8767), không commit.
- Python: dùng `C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe`; `python` trên PATH là stub Microsoft Store.
- Server thử: 8765 phục vụ repo (game ở `/`), 8767 phục vụ ảnh soi tạm.
