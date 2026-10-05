## TIẾP TỤC VIỆC DỞ (đọc trước)
Bạn tiếp nhận việc của một terminal trước đã bị dừng giữa chừng vì hết quota. Việc dở nằm sẵn trong cây làm việc D:/XomCau (chưa commit): xem `git status`, `git diff` các file thuộc phần của bạn, đọc README phần liên quan, rồi làm tiếp đúng spec bên dưới, không làm lại từ đầu, không xoá việc dở của terminal khác.
Model: bạn chạy Claude Opus 5.5. GPT CHỈ dùng để sinh ảnh (xd://generate_image, đã cấu hình gpt-image-2); không đổi model, không dùng Fable.
Người dùng cho chạy tiếp không cần canh quota; nếu bị lỗi hết hạn mức thật thì dừng, không đổi sang model khác.
Ba terminal chạy song song: SV (sinh vật), FX1 (GUI điện thoại), FX2 (lối chơi điện thoại); handle mới main sẽ nhắn sau, cần phối hợp thì nhắn main bằng `orca orchestration send --type status`.

Trạng thái lúc dừng (22:30): đã kiểm bằng chạm 844x390, 740x360: Tủ đồ, mọi quầy shop, showroom, thú cưng, nội thất, Bản đồ thấy nút hành động; lời phím X hết trên cảm ứng; Thi câu D11 đã thử một vòng khớp. Còn: màn đầu Chơi ngay, đặt đồ trong nhà (D6), máy tính 1536x776 và 1920x970, node --check, README.

Repo D:/XomCau (game web "Khe Nứt Thủy Cung"), nhánh main. Người dùng muốn sửa hết điểm dở trong báo cáo chơi thử điện thoại: C:/Users/Administrator/AppData/Local/Temp/xomcau-ct/bao-cao.md (đọc kỹ mục 3 D1-D11 và mục 4, ảnh cùng thư mục).
Đọc trước: AGENTS.md (bắt buộc, nhất là mục 8 GUI, 9, 10), game/README.md, gui/README.md.
Luật chung:
- KHÔNG commit, KHÔNG deploy (main làm). Không dùng em dash. Chữ tiếng Việt giọng vui.
- Cùng thư mục làm việc với 2 terminal khác đang chạy: SV (term_1aa1678e) giữ sinh-vat/*, game/luat-cau.js, sổ cá, màn ăn mừng sinh vật; terminal FX còn lại sửa phần khác (xem phân việc). Trước MỖI lần sửa file dùng chung (game/gui-man.js, game/choi.js, game/canh.js, game/tokens.css...) phải đọc lại đoạn đó; sửa hẹp, không định dạng lại file, không ghi đè cả file. Cần đụng phần của người khác thì nhắn họ bằng `orca orchestration send --to <handle> --type status`.
- GUI giữ kiểu pixel bản cũ (gui/cong-cu/gui_kit.py, 9 mảnh), không "AI slop". Máy tính không được xấu đi.
- Kiểm thật: server http://127.0.0.1:8765/ (?mang=0, ?xu=999999). Giả điện thoại bằng CDP Emulation.setDeviceMetricsOverride (iPhone 844x390 DPR 3 mobile touch, Android 740x360 DPR 3) và thao tác bằng chạm (Input.dispatchTouchEvent); kiểm máy tính 1536x776 và 1920x970. Đọc lại window.devicePixelRatio. Không lỗi JS, mọi ảnh tải được. Ảnh trước/sau lưu %TEMP%/xomcau-fx/<ten>/ (ngoài repo).
- node --check mọi file JS đã sửa. Cập nhật README của phần đã sửa.
- Xong gửi main `orca orchestration send --type worker_done` (lỗi ownership thì `--type status` subject "<ten> xong"): mỗi điểm đã sửa gì, file, ảnh trước/sau, điểm nào chưa làm được và vì sao.

# FX1: GUI điện thoại (bảng, chữ, màn đầu)

Việc của bạn (theo báo cáo chơi thử):
1. D1 Nặng, ưu tiên 1: Tủ đồ trên màn ngang thấp (844x390, 740x360): xem trước nhỏ lại (hoặc đặt cạnh danh sách), danh sách đồ có chiều cao dùng được, thấy trọn ít nhất 2 hàng ô đồ có tên; chọn món hàng hai bằng một chạm. Nút 8 hướng gọn lại. Máy tính giữ như cũ hoặc tốt hơn.
2. D2, ưu tiên 2: Shop (mọi quầy: cô Mai, anh Tuấn, chị Hai xe, thú cưng, cô Út nội thất, nhà) và Bản đồ: nút hành động chính (Mua, Dùng, Đi nhanh) thấy ngay không cần cuộn trên 844x390; giảm ảnh thẻ lớn trên màn thấp.
3. D3, ưu tiên 3: Có cảm ứng (game đã có hàm biết thiết bị chạm, tìm `coCamUng`/`pointer: coarse` sẵn có) thì mọi lời hướng dẫn, lời NPC, gợi ý, showroom không nhắc Space, phím X, WASD, Enter...; thay bằng tên nút trên màn ("nút Câu", "nút Lên xe", "cần điều khiển"). Dữ liệu lời ở npc/du-lieu.json, gui/du-lieu.json: dùng biến thể cảm ứng thay vì chép cứng hai bản nếu có thể.
4. D10, ưu tiên 10: Lúc đang học câu (bước người mới) và lúc mở bảng: bớt lớp chữ chạy (loa thu gọn, NPC động không nói chèn, bảng Thi câu thu nhỏ thành chip nếu người chơi không tham gia).
5. D11: bảng Thi câu Hồ Son lúc gần hết giờ có hạng "Anh Bống 1,98 kg" rồi kết thúc lại nói "chưa ai câu được": tìm nguyên nhân (người câu giả vs người thật, trạng thái lệch) và sửa cho nhất quán.
6. Màn đầu: nút "Chơi ngay" là hành động nổi bật nhất; đăng nhập/đăng ký là lựa chọn phụ (vẫn đủ chức năng), không đổi luồng tài khoản.
7. D6 phần bảng: lúc vào chế độ đặt đồ trong nhà, có lời ngắn báo phòng đã dời chỗ và bảng đóng; ô trên màn khi đặt đúng chỗ sàn hiện tại (không để chạm theo vị trí cũ thành "ra ngoài nhà").
Không làm: TV, dẫn tới nhà, joystick, câu cá tập, kinh tế, việc ngày (terminal FX2 làm).
