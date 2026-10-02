# Trạng thái dự án (bàn giao giữa các phiên)

Cập nhật lần cuối: 2026-10-02 tối, máy `D:\XomCau`.
Main cập nhật file này cuối mỗi phiên và ở mỗi mốc.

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

## 3. Đang làm: đợt cải thiện 1

Kế hoạch, hợp đồng, người làm: `tai-lieu/quy-trinh-agent/dot-cai-thien-1.md`.

| Việc | Terminal (Opus 5.5 xhigh) |
| --- | --- |
| A. Câu có kỹ năng, kinh tế | Gameplay |
| B. Người mới, nhiệm vụ ngày, HUD, âm thanh | Nội dung HUD |
| C. Chơi nhiều người Supabase | Lập trình |
| D. Phố Cầu Son đủ map | Vẽ map |
| E. Xe mềm đủ 8 hướng | Vẽ diễn viên |
| F. Nghiên cứu online, game câu cá | Research |

Main tự duyệt mẫu thay người dùng khi vắng (người dùng cho phép), ghi lý do duyệt ở báo cáo mốc.

## 4. Chờ người dùng

- Phác thảo: câu hỏi mục 10 của `map/phac-thao/pho-cau-son.md` và `doi-thong-thac-bac.md` (đang làm theo mặc định trong phác thảo).
- Công dụng của xe (trang trí, đi nhanh trong map, đi map xa) chưa chốt.
- Tên bán trong game của xe kiểu VF3 (nhãn hiệu thật) trước khi phát hành.
- 4 con có ảnh thẻ khác bản x1 đã duyệt (danh sách ở `sinh-vat/README.md`).

## 5. Ghi chú

- Đồ người nhện là bản quyền Marvel, chỉ để thử, không phát hành.
- Ảnh chụp tạm để soi nằm ngoài repo (`%TEMP%\xom-so-gui` phục vụ ở cổng 8767), không commit.
- Python: dùng `C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe`; `python` trên PATH là stub Microsoft Store.
- Server thử: 8765 phục vụ repo (game ở `/`), 8767 phục vụ ảnh soi tạm.
