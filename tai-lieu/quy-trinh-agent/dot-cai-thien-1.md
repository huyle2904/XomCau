# Đợt cải thiện 1 (sau chơi thử lần 1)

Nguồn: `tai-lieu/danh-gia/choi-thu-01.md` (feedback vai người chơi 19 tuổi, bảng ưu tiên cuối file).
Người dùng vắng và giao main tự quyết; main chia việc, ghép, chạy thử, commit, push `main`, deploy Vercel ở mỗi mốc ổn.
Nhánh `moc-truoc-cai-thien` trên GitHub giữ nguyên bản trước đợt này để quay lại khi cần.

## Điều chỉnh bắt buộc theo người dùng ngày 2026-10-03

Trước khi tiếp tục bất kỳ việc dở nào, đọc `trang-thai.md` mục 0.
Người chơi phải đăng ký rồi đăng nhập; tất cả ở cùng server, cùng map thì thấy nhau, không chia phòng.
Loa phường luôn hiện tin mới nhất, bấm mở danh sách tin; không tự thu.
Khung Túi/Giỏ cá và Sổ cá giữ cỡ ổn định theo viewport, không đổi cỡ theo lượng nội dung.
Thiết kế đích ở `tai-lieu/thiet-ke/thiet-ke-game.md` mục 5.1 và `gui/README.md` mục yêu cầu ngày 2026-10-03; các yêu cầu này thay thế quyết định phòng 8 người và loa tự thu bên dưới.
Lượt ghi chú này không giao worker mới, không sửa code và không deploy.


## Việc và người làm

| Việc | Terminal | Sở hữu file chính |
| --- | --- | --- |
| A. Câu có kỹ năng, cần và mồi có tác dụng, cân lại kinh tế | Gameplay (xhigh) | `game/cau-ca.js`, module mới cho minigame kéo, khoá `can`, `moi` trong `vat-pham/du-lieu.json`, giá và độ khó trong `sinh-vat/du-lieu.json` |
| B. Người mới, nhiệm vụ ngày, dọn HUD, sửa chữ sai, âm thanh | Nội dung HUD (xhigh) | `game/gui-man.js`, `game/gui-man.css`, `game/am-thanh.js` (mới), module nhiệm vụ (mới), `npc/du-lieu.json` |
| C. Chơi nhiều người thật (Supabase Realtime) | Lập trình (xhigh) | `game/mang.js` (mới), phần người chơi khác trong `game/canh.js`, phần nối mạng, chat, biểu cảm trong `game/choi.js` |
| D. Map 2 Phố Cầu Son | Vẽ map (xhigh) dựng, Lập trình ghép sau | `map/` |
| E. Xe mềm 8 hướng | Vẽ diễn viên (xhigh) | `vat-pham/` (khoá `xe`), `gui/anh/chuyen-map/` |
| F. Nghiên cứu chơi nhiều người, game câu cá (xong) | Research | `tai-lieu/tham-khao/choi-nhieu-nguoi/bao-cao.md`, `tai-lieu/tham-khao/game-cau-ca/bao-cao.md` |
| G. 3 sinh vật mới của Phố Cầu Son (xong) | Sinh vật (xhigh) | `sinh-vat/` |
| H. 10 sinh vật Đồi Thông Thác Bạc (xong) | Sinh vật (xhigh) | `sinh-vat/` |
| D2. Ghép Phố Cầu Son vào game, ẩn Ao Làng, Bờ Sông, chuyển 18 con cá | Vẽ map (xhigh) | `game/du-lieu.js`, `VUNG` trong `game/gui-man.js`, `sinh-vat/du-lieu.json` (map, nuoc) |
| I. Map 3 Đồi Thông Thác Bạc (khung mẫu rồi đủ map, xong) | Map 3 (xhigh, terminal Sinh vật cũ) | `map/` (vật mới, script riêng) |

Việc nối tiếp (sau chơi thử lần 2, 3; mỗi việc một terminal, xong thì main nhận và giao việc kế):

| Việc | Terminal | Nội dung | Trạng thái |
| --- | --- | --- | --- |
| A2 | Gameplay | Nâng cần theo dữ liệu, chọn cá không lỗi, kinh tế Phố | xong |
| A3 | Gameplay | Bể cá trưng bày, xem bể người khác, câu cùng bạn | xong |
| A4 | Gameplay | Câu nói nhanh, loa toàn xóm (Huyền Thoại trở lên), con nước | xong |
| A5 | Gameplay | Quán nước chú Bảy, đơn bà Sáu mỗi ngày, sổ cá có thưởng, độ bền, cá nhỏ trong bể | đang làm |
| B2 | Nội dung HUD | Thẻ khoe có QR mời, link mời, danh hiệu, bóng chân mềm | xong |
| B3 | Nội dung HUD | Sửa chơi thử 2, 3 (tên mình, người câu giả, đứng khít), 6 NPC Đồi Thông, mồi dâu, đổi rác, ảnh check-in | xong |
| B4 | Nội dung HUD | Lễ hội theo âm lịch (Tết, Đoan Ngọ, Trung Thu, Tết Dương lịch), chợ phiên cuối tuần | đang làm |
| C2 | Lập trình | Sự kiện theo map giờ máy chủ, Thi câu Hồ Son, cá to nhất hôm nay | xong |
| C3 | Lập trình | Bạn bè, chặn, báo cáo, chat qua máy chủ có giới hạn | xong |
| C4 | Lập trình | Lưu tiến trình lên máy chủ, giữ tài khoản bằng email | đang làm |
| D3 | Vẽ map | Làm đẹp Bến Cây Gạo và Phố Cầu Son theo chỗ còn yếu | đang làm |
| I2, I3 | Map 3 | Dựng đủ Đồi Thông, ghép vào game | xong |
| I4 | Map 3 | Cá nhảy thác, thu mua cá ở Đồi, đo FPS; phác thảo Bãi Biển | đang làm |
| J, J2 | Vẽ diễn viên | Đồ riêng 15 NPC, 14 món bán mới | xong |
| J3 | Vẽ diễn viên | Thú cưng đi theo, bán ở bé Na | đang làm |

Quyết định online sau nghiên cứu: Supabase Realtime tính một tin cho mỗi người nhận, gói Free có 200 kết nối, 100 tin mỗi giây cả project, 2 triệu tin mỗi tháng.
Bản thử hiện tại dùng Supabase với phòng tối đa 8 người, đăng nhập ẩn danh, giao thức gửi ý định, kênh private và RLS; đây là hiện trạng phải chuyển đổi, không còn là thiết kế đích.
Lượt làm tiếp phải dùng tài khoản đăng ký/đăng nhập và một thế giới chung theo yêu cầu ngày 2026-10-03.
Đánh giá đường truyền dựa trên khả năng cho 20 người chơi thật cùng map thấy nhau, không giải giới hạn bằng cách chia phòng.

## Hợp đồng giữa các việc

- Âm thanh (B làm, A và C gọi): `game/am-thanh.js` xuất `amThanh.phat(ten, tuyChon?)` với tên: `quang`, `phaoRoi`, `ria`, `can`, `keo`, `cangDay`, `dutDay`, `song`, `duoc`, `duocHiem`, `bam`, `moThe`, `tin`; nhạc nền và tiếng môi trường theo map do B tự bật.
- Sự kiện câu (A làm, B và C dùng): `cau-ca.js` gọi móc `moc.khiDoiBuoc?.(buoc, thongTin)` mỗi lần đổi bước (`quang`, `cho`, `can`, `keo`, `len`, `khoe`, `khong`, `dut`, `song`) và `moc.khiDuoc` như cũ; B dùng để tính nhiệm vụ, C để phát cho người khác trong phòng.
- Tin trên bảng tin (B làm): một hàm thêm tin có loại (`toi`, `nguoiThat`, `nguoiGia`, `heThong`); B quyết loại nào hiện; C gửi tin người thật qua hàm này.
- File dùng chung (`game/choi.js`, `game/canh.js`, `game/gui-man.js`): sửa từng chỗ nhỏ, đọc lại ngay trước khi sửa, không viết lại cả file, không đổi định dạng chỗ không liên quan.
- Không terminal nào commit, push hay deploy; main làm sau khi ghép và chạy thử.

## Kiểm tra (người dùng vắng nên không ai thử hộ)

- Mỗi việc tự chạy thử thật trong trình duyệt (máy tính 1920x970 màn 125% và điện thoại ngang 844x390 DPR 3), soi ảnh chụp, không lỗi JS, ảnh tải đủ, đúng luật `AGENTS.md` mục 8, 9, 10.
- Báo lại bằng `worker_done`: file đã sửa, cách đã thử, chỗ còn yếu.
