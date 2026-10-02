# Đợt cải thiện 1 (sau chơi thử lần 1)

Nguồn: `tai-lieu/danh-gia/choi-thu-01.md` (feedback vai người chơi 19 tuổi, bảng ưu tiên cuối file).
Người dùng vắng và giao main tự quyết; main chia việc, ghép, chạy thử, commit, push `main`, deploy Vercel ở mỗi mốc ổn.
Nhánh `moc-truoc-cai-thien` trên GitHub giữ nguyên bản trước đợt này để quay lại khi cần.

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
| I. Map 3 Đồi Thông Thác Bạc (khung mẫu rồi đủ map) | Map 3 (xhigh, terminal Sinh vật cũ) | `map/` (vật mới, script riêng) |

Quyết định online sau nghiên cứu: Supabase Realtime tính một tin cho mỗi người nhận, gói Free có 200 kết nối, 100 tin mỗi giây cả project, 2 triệu tin mỗi tháng.
Đợt này chỉ dùng Supabase như người dùng chọn: phòng tối đa 8 người, giao thức gửi ý định (điểm đích, sự kiện), đăng nhập ẩn danh + kênh private + RLS (hàm `vao_phong` xếp chỗ, migration ở `supabase/migrations/`); `game/mang.js` tách giao thức khỏi đường truyền để sau này chuyển phòng sang Cloudflare Durable Objects (báo cáo tính khoảng 5 USD mỗi tháng cho một phòng đầy chạy cả ngày) khi mở rộng, việc đó chờ người dùng chốt.

## Hợp đồng giữa các việc

- Âm thanh (B làm, A và C gọi): `game/am-thanh.js` xuất `amThanh.phat(ten, tuyChon?)` với tên: `quang`, `phaoRoi`, `ria`, `can`, `keo`, `cangDay`, `dutDay`, `song`, `duoc`, `duocHiem`, `bam`, `moThe`, `tin`; nhạc nền và tiếng môi trường theo map do B tự bật.
- Sự kiện câu (A làm, B và C dùng): `cau-ca.js` gọi móc `moc.khiDoiBuoc?.(buoc, thongTin)` mỗi lần đổi bước (`quang`, `cho`, `can`, `keo`, `len`, `khoe`, `khong`, `dut`, `song`) và `moc.khiDuoc` như cũ; B dùng để tính nhiệm vụ, C để phát cho người khác trong phòng.
- Tin trên bảng tin (B làm): một hàm thêm tin có loại (`toi`, `nguoiThat`, `nguoiGia`, `heThong`); B quyết loại nào hiện; C gửi tin người thật qua hàm này.
- File dùng chung (`game/choi.js`, `game/canh.js`, `game/gui-man.js`): sửa từng chỗ nhỏ, đọc lại ngay trước khi sửa, không viết lại cả file, không đổi định dạng chỗ không liên quan.
- Không terminal nào commit, push hay deploy; main làm sau khi ghép và chạy thử.

## Kiểm tra (người dùng vắng nên không ai thử hộ)

- Mỗi việc tự chạy thử thật trong trình duyệt (máy tính 1920x970 màn 125% và điện thoại ngang 844x390 DPR 3), soi ảnh chụp, không lỗi JS, ảnh tải đủ, đúng luật `AGENTS.md` mục 8, 9, 10.
- Báo lại bằng `worker_done`: file đã sửa, cách đã thử, chỗ còn yếu.
