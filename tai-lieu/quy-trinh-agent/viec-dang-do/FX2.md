## TIẾP TỤC VIỆC DỞ (đọc trước)
Bạn tiếp nhận việc của một terminal trước đã bị dừng giữa chừng vì hết quota. Việc dở nằm sẵn trong cây làm việc D:/XomCau (chưa commit): xem `git status`, `git diff` các file thuộc phần của bạn, đọc README phần liên quan, rồi làm tiếp đúng spec bên dưới, không làm lại từ đầu, không xoá việc dở của terminal khác.
Model: bạn chạy Claude Opus 5.5. GPT CHỈ dùng để sinh ảnh (xd://generate_image, đã cấu hình gpt-image-2); không đổi model, không dùng Fable.
Người dùng cho chạy tiếp không cần canh quota; nếu bị lỗi hết hạn mức thật thì dừng, không đổi sang model khác.
Ba terminal chạy song song: SV (sinh vật), FX1 (GUI điện thoại), FX2 (lối chơi điện thoại); handle mới main sẽ nhắn sau, cần phối hợp thì nhắn main bằng `orca orchestration send --type status`.

Trạng thái lúc dừng: đã làm (cần kiểm lại trong diff) câu cá tập trong hướng dẫn, nút Dẫn tới nhà, phản hồi joystick vật cản, Bật TV gần TV và tên không che đồ nhỏ, phóng phòng trong nhà, mục tiêu ngắn sau hướng dẫn, việc ngày tính cả vòng tân thủ. Lần cuối có lỗi 'F5 to retry' giữa lúc chạy javascript. Đang ở bước Kiểm: chạy thử lối chơi đã sửa trên điện thoại và máy tính, kiểm JS, README, báo main. Lúc dừng (22:30): trên điện thoại giả lập trang tự tải lại khoảng 3 giây một lần, chưa rõ do sửa của FX2 hay lỗi có sẵn: tìm nguyên nhân trước tiên.

Repo D:/XomCau (game web "Khe Nứt Thủy Cung"), nhánh main. Người dùng muốn sửa hết điểm dở trong báo cáo chơi thử điện thoại: C:/Users/Administrator/AppData/Local/Temp/xomcau-ct/bao-cao.md (đọc kỹ mục 3 D1-D11 và mục 4, ảnh cùng thư mục).
Đọc trước: AGENTS.md (bắt buộc, nhất là mục 8 GUI, 9, 10), game/README.md, gui/README.md.
Luật chung:
- KHÔNG commit, KHÔNG deploy (main làm). Không dùng em dash. Chữ tiếng Việt giọng vui.
- Cùng thư mục làm việc với 2 terminal khác đang chạy: SV (term_1aa1678e) giữ sinh-vat/*, game/luat-cau.js, sổ cá, màn ăn mừng sinh vật; terminal FX còn lại sửa phần khác (xem phân việc). Trước MỖI lần sửa file dùng chung (game/gui-man.js, game/choi.js, game/canh.js, game/tokens.css...) phải đọc lại đoạn đó; sửa hẹp, không định dạng lại file, không ghi đè cả file. Cần đụng phần của người khác thì nhắn họ bằng `orca orchestration send --to <handle> --type status`.
- GUI giữ kiểu pixel bản cũ (gui/cong-cu/gui_kit.py, 9 mảnh), không "AI slop". Máy tính không được xấu đi.
- Kiểm thật: server http://127.0.0.1:8765/ (?mang=0, ?xu=999999). Giả điện thoại bằng CDP Emulation.setDeviceMetricsOverride (iPhone 844x390 DPR 3 mobile touch, Android 740x360 DPR 3) và thao tác bằng chạm (Input.dispatchTouchEvent); kiểm máy tính 1536x776 và 1920x970. Đọc lại window.devicePixelRatio. Không lỗi JS, mọi ảnh tải được. Ảnh trước/sau lưu %TEMP%/xomcau-fx/<ten>/ (ngoài repo).
- node --check mọi file JS đã sửa. Cập nhật README của phần đã sửa.
- Xong gửi main `orca orchestration send --type worker_done` (lỗi ownership thì `--type status` subject "<ten> xong"): mỗi điểm đã sửa gì, file, ảnh trước/sau, điểm nào chưa làm được và vì sao.

# FX2: lối chơi điện thoại (câu, đi lại, nhà, tiến trình)

Việc của bạn (theo báo cáo chơi thử):
1. D4, ưu tiên 4: Dạy kéo cần cho người mới: lần câu đầu trong hướng dẫn là một "cá tập" dễ, tín hiệu giữ/nhả to, rõ, đặt sát nút Câu (không bắt đọc câu dài ở 3 chỗ). Làm rõ khi nào "Nhả tay" và khi nào "Giữ chắc" (nếu theo nết cá thì hiện nhãn nết hoặc biểu tượng); một quy tắc nhất quán với mẹo trong hướng dẫn. Không đổi độ khó cá thường sau hướng dẫn trừ chỗ mâu thuẫn chữ.
2. D5, ưu tiên 5: Mua nhà xong có nút "Dẫn tới nhà" (đi nhanh hoặc mũi tên chỉ đường tới cổng Xóm Nhà); cổng nhà có tên rõ trên cảnh; Bản đồ có mục Nhà của tôi khi đã có nhà.
3. D5, ưu tiên 6: Joystick/chạm đi bị vật cản: có phản hồi (nhân vật trượt dọc vật cản nếu được, hoặc chấm/nhịp báo chạm) để không đứng im giữ hướng; kiểm các chỗ báo cáo nêu (bụi hoa gần quán Ông Ba, chuồng gà, giếng, tre lối ra phố). Không bỏ va chạm.
4. D7, ưu tiên 7: TV và đồ nhỏ: đứng gần TV thì nút Câu thành "Bật TV" (giống nút Nói gần NPC, game/README.md), chạm TV cũng mở; tên và danh hiệu nhân vật không che đồ nhỏ (đẩy nhãn lên hoặc làm mờ khi chồng). Kiểm phát video YouTube TV thật.
5. D6 phần cảnh: nhà nhỏ giữa mảng nâu lớn: xem lại tinhS map nhà trong game/canh.js (góc nhìn đã cố định cho map thường, map nhà lấy s nguyên lớn nhất trừ một nấc): cho phòng chiếm phần lớn màn trên điện thoại và máy tính (bỏ trừ nấc nếu vừa, vẫn thấy trọn phòng), nền ngoài nhà vẫn nâu than.
6. D8, ưu tiên 8: Tiến trình đầu: thêm nấc mục tiêu ngắn 5-10 phút sau hướng dẫn (ví dụ chuỗi việc nhỏ có thưởng xu, mồi, món đồ rẻ; hiện "Mục tiêu tiếp" với giá và tiến độ xu tới món kế tiếp hợp lý như cần kế tiếp, áo rẻ). Không đổi giá đồ lớn; số liệu ở du-lieu.json của phần liên quan, không chép cứng trong code. Không đụng giá sinh vật (SV đang làm).
7. D9, ưu tiên 9: Việc hằng ngày tính cả cá câu và xu bán trong lúc hướng dẫn (hoặc bắt đầu ngày ngay lúc tạo nhân vật), để người mới không thấy công sức đầu bị bỏ.
Không làm: Tủ đồ, shop, bản đồ bố cục, chữ phím trên cảm ứng, màn đầu, Thi câu (terminal FX1 làm). Nếu cần thêm nút trong Bản đồ (mục 2) thì nhắn FX1.
