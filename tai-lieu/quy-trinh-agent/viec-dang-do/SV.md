## TIẾP TỤC VIỆC DỞ (đọc trước)
Bạn tiếp nhận việc của một terminal trước đã bị dừng giữa chừng vì hết quota. Việc dở nằm sẵn trong cây làm việc D:/XomCau (chưa commit): xem `git status`, `git diff` các file thuộc phần của bạn, đọc README phần liên quan, rồi làm tiếp đúng spec bên dưới, không làm lại từ đầu, không xoá việc dở của terminal khác.
Model: bạn chạy Claude Opus 5.5. GPT CHỈ dùng để sinh ảnh (xd://generate_image, đã cấu hình gpt-image-2); không đổi model, không dùng Fable.
Người dùng cho chạy tiếp không cần canh quota; nếu bị lỗi hết hạn mức thật thì dừng, không đổi sang model khác.
Ba terminal chạy song song: SV (sinh vật), FX1 (GUI điện thoại), FX2 (lối chơi điện thoại); handle mới main sẽ nhắn sau, cần phối hợp thì nhắn main bằng `orca orchestration send --type status`.

Trạng thái lúc dừng (22:30): x1 9 con cá bạc đợt 2 đã làm lại; Năm Chèo, Cá Đuối x1 đã đạt; đợt 2, 42 goiY, gioCau/conNuoc đã vào du-lieu.json; mốc Sổ cá 10/20/30 (Phố 25/35); Nokia chỉ song-sau. Còn: soi game máy tính 1536x776 và điện thoại 844x390 (epCa mỗi bậc, sổ cá, chợ, lỗi JS, ảnh), ảnh duyệt xem/, README.

# SV: mở rộng sinh vật và rác (thiết kế + dựng ảnh + ghép game)

Repo D:/XomCau, nhánh main. Bạn là chủ tích hợp duy nhất của việc này: chỉ bạn sửa `sinh-vat/du-lieu.json`, `SHEET` trong `cong-cu-chung/xu_ly_sprite.py`, atlas, `nhan-vat/anh/rig.json` mục `ca`. Được dùng subagent (task) song song cho từng lô ảnh/thiết kế, nhưng bạn ghép. KHÔNG commit, KHÔNG deploy (main làm).
Đọc trước: AGENTS.md (mục 2, 3, 6, 10), sinh-vat/README.md (toàn bộ quy trình sheet AI -> x1, thẻ, cảnh), tai-lieu/thiet-ke/khe-nut.md (mục 1, 2, 3, 8), game/luat-cau.js (tỉ lệ bậc, rác, RAC_HIEM), choi-chung/du-lieu.json `troiDoi`.
Python: C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe. Server game: http://127.0.0.1:8765/ (?mang=0, ?xu=999999, xomCau.epCa(id)).
Ảnh AI: xd://generate_image (GPT Image 2), luôn đưa `sinh-vat/nguon/sheet-ca-rac.webp` và `sinh-vat/xem/24-sinh-vat-that.png` làm tham chiếu. Nếu sinh ảnh lỗi "image chain exhausted" thì gửi main prompt + đường dẫn ảnh tham chiếu bằng `orca orchestration send --type status`, main sinh hộ.

## Người dùng muốn (2026-10-05)
- Sinh vật quá ít, nhất là khe nứt. Cả hai nhóm (loài có thật, sinh vật khe nứt) đều phải trải đủ bậc Thường, Khá, Hiếm, Quý, Huyền Thoại, Thần Thoại. Không được kiểu "loài thật thì thường, khe nứt thì hiếm".
- Loài to như cá sấu, Ông Năm Chèo, cá mập, cá mập sát thủ, cá voi là Quý, Huyền Thoại, Thần Thoại.
- Thêm nhiều rác hài, quen với người Việt: ủng, điện thoại Nokia, ống chích, đồ lót...

## Chốt (main chọn mặc định, người dùng cho làm luôn)
1. Mỗi map đang mở (Bến Cây Gạo `ben-ong-ba`, Phố Cầu Son `pho-cau-son`, Đồi Thông Thác Bạc `doi-thong-thac-bac`) có khoảng 23 con, không kể rác:
   loài thật Thường 4, Khá 3, Hiếm 3, Quý 2, Huyền Thoại 1, Thần Thoại 1; khe nứt Thường 2, Khá 2, Hiếm 2, Quý 1, Huyền Thoại 1, Thần Thoại 1. Lệch 1 con mỗi ô được nếu hợp lý.
   Hiện có (đếm `nhom`): Bến thật T5 K1, khe Q1 HT1 TT1; Phố thật T2 K6 Q1, khe Q1 HT1; Đồi thật T3 K1 H2 Q1, khe Q1 HT1. Dời con giữa map/bậc nếu hợp hơn, ghi lý do.
2. 13 con "Tếu" (không có `nhom`, ví dụ Cá Rô Phi Công, Cua Càng Máy Xúc, Cá Sấu Hoa Cà, Ếch Ộp Ca Sĩ, Cà Cuống Cay Cú...) thành `nhom: "khe-nut"` bậc Thường tới Hiếm (giải thích: bị khe nứt làm tính khí lạ); con ở map đang gác (ao-lang, bo-song) dời về map đang mở. Dùng lại ảnh, sửa meme, hanhVi cho hợp cốt truyện.
3. Khe nứt bậc thấp mới: cá bị nước bẩn làm biến dạng (Cá Rô Ba Mắt, Tép Phát Sáng, Cua Hai Mai, Ốc Mắt Ngọc...), có mắt to, biểu cảm hài như luật sinh vật tưởng tượng. Khe nứt bậc cao: tích, truyền thuyết Việt (Ông Năm Chèo / rắn năm chèo miền Tây: Thần Thoại khe nứt ở `song-sau` Phố; còn lại bạn đề xuất).
4. Loài thật bậc cao gợi ý: Cá Sấu Xiêm (Huyền Thoại, sông sâu Bến), Cá Đuối Nước Ngọt Khổng Lồ (Thần Thoại), Cá Tra Dầu (Thần Thoại, Phố), Cá Anh Vũ, Cá Chiên (Đồi). Vẽ đúng loài, không phụ kiện.
5. Biển (cá mập Quý, cá mập sát thủ Huyền Thoại, Cá Ông / cá voi Thần Thoại, cá nục, mực, cá thu, khe nứt biển): CHỈ THIẾT KẾ trong tài liệu, chưa vẽ, vì map biển chưa duyệt. Cá Ông câu được thì chỉ chụp ảnh và thả về (ngư dân thờ), không bán.
6. Rác: thêm khoảng 25 món, mỗi map đang mở ít nhất 8 rác (gồm rác cũ), hợp chỗ nước. Gợi ý: ủng cao su, Nokia 1280 còn pin (rác hiếm `hiemHon`, giá cao), ống chích thú y to (tránh gợi ma tuý), quần xì hoa bay từ sào phơi, ghế nhựa đỏ, gói mì tôm, chai nước mắm, khẩu trang, bỉm, remote TV, thẻ cào, sim rác, cục pin con thỏ, băng cát-xét, vợt muỗi điện, chậu nhựa... Hài nhưng không thô, không người thật, không thương hiệu thật trên hình (Nokia chỉ ở tên là được). Rác vẽ đồ vật Việt quen thuộc, viền nâu đậm, cỡ x1 24-38 px.

## Làm
A. Tài liệu `tai-lieu/thiet-ke/sinh-vat-mo-rong.md` (mỗi câu một dòng, không em dash): bảng đủ mọi con mới và con đổi (id, tên, bậc, nhóm, map, nuoc, cm, gia, kiểu kéo, hanhVi, meme, mô tả hình), rác mới, bảng đếm bậc theo map trước/sau, thay đổi tỉ lệ (khe nứt bậc thấp ra mọi lúc; Huyền Thoại, Thần Thoại cả hai nhóm chủ yếu lúc Nước xoáy, theo luật hiện có), mục Biển. Cập nhật khe-nut.md mục 2 (bỏ "khe nứt chỉ Quý trở lên").
   Xong A thì gửi main status kèm đường dẫn, rồi LÀM TIẾP B ngay, không chờ.
B. Ảnh: sheet GPT Image 2 mỗi tấm tối đa 8 ô, nền trong suốt hoặc trắng (xoá nền theo README), loài thật đúng loài; lô đầu tiên làm xong x1 + thẻ + cảnh thì dựng ảnh duyệt `sinh-vat/xem/mo-rong-lo-1.png` và gửi main status ngay để người dùng xem mẫu, rồi làm tiếp các lô còn lại.
C. Ghép: du-lieu.json (cả `dung`), SHEET, xuat_sinh_vat.py, xuat_the.py, rig.json `ca`, sổ cá (mốc theo map nếu dựa vào số con), luật câu (tỉ lệ, rác hiếm), màn ăn mừng khe nứt đúng cho mọi bậc, việc `kn-khe` nếu cần, chợ giá. Giá theo bậc hiện có.
D. Kiểm: node --check; trang `sinh-vat/xem/23-sinh-vat-xem.html` (thêm `?nhom=8` cho đợt này); game http://127.0.0.1:8765/?mang=0&xu=999999 ở 1536x776 và giả điện thoại 844x390 DPR 3: câu ra con mới (epCa) mỗi bậc, sổ cá đúng số, chợ bán được, không lỗi JS, mọi ảnh tải được. Soi x1 phóng to: viền 1 px `#2A1A14`, không chấm vụn.
E. Cập nhật sinh-vat/README.md, ảnh duyệt `sinh-vat/xem/` mới nhất (xoá ảnh tạm). Báo main `worker_done` (nếu lỗi ownership thì `--type status` subject "SV xong"): số con thêm theo map và bậc, ảnh duyệt, danh sách file, chỗ còn yếu.
