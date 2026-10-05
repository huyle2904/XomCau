# KN3: Màn mở đầu, lời người mới, chuỗi "Chuyện khe nứt", màn ăn mừng, bán kèm kỷ vật (khe-nut.md mục 4.5, 5.1, 6.1-6.4)

Bạn là terminal đã viết khe-nut.md. Đọc trước: C:/Users/Administrator/AppData/Local/Temp/xomcau-spec/KN-chung.txt (luật chung, hợp đồng).

Làm:
1. game/mo-dau.js mới: chạy theo 6.1, hiện theo 6.2 (map thật, HUD ẩn, dải gỗ pixel kiểu GUI cũ, hộp thoại chân dung Ông Ba ghép từ rig, chữ chạy, Tiếp/Bỏ qua, Space/Enter/Esc, đích camera tạm theo ô nguyên trong canh.js, không zoom), kịch bản 6.3 (tạm viết "Bến Cây Gạo"), ô tranh pixel bước 2 (vẽ bằng GPT Image 2 rồi bắt lưới pixel như GUI, tham chiếu khung-4.png ở C:/Users/Administrator/AppData/Local/Temp/thuy-cung/ + gui/xem/xem-bo-gui.png; tối đa 3 lượt), bước 5 gọi xemTruocTroiDoi của KN1 (nếu chưa có thì bỏ qua êm). S.moDau lưu và gộp lưu mây (luu-may.js), nút "Nghe chuyện khe nứt" trong hộp nói chuyện Ông Ba. Điện thoại: hộp cao tối đa 30% màn, chữ >= 13 px CSS, vùng an toàn.
2. Lời nm-* và chuỗi phụ "Chuyện khe nứt" (6.4) trong npc/du-lieu.json + điều kiện mới trong nhiem-vu.js (cauDuoc kèm troiDoi, nhom; dungKyVat để sẵn điều kiện, việc kn-ky-vat chỉ mở khi đợt kỷ vật làm xong: ẩn tạm). Việc ngày mới.
3. Màn ăn mừng (4.5): phao ngọc khi con khe nứt cắn (cau-ca.js), sao pixel, ruy băng 9 mảnh màu ngọc + vàng #F0C254 "SINH VẬT KHE NỨT!" (dựng bằng gui/cong-cu/gui_kit.py), cột ngọc người khác cùng map thấy (choi-chung.js, gửi kèm sự kiện câu được đã có), dòng "Bán sẽ được thêm 1 <kỷ vật>".
4. Bán kèm kỷ vật (5.1): bán con khe nứt cộng S.vatLieu[kyVat] Quý 1, Huyền Thoại 2, Thần Thoại 3, hiện ở dòng thưởng màn bán; thả bể không có, bán từ bể vẫn có. Kỷ vật hiện trong túi vật liệu (dữ liệu do KN2 nối vào vatLieu).
5. Cập nhật game/README.md, npc/README.md.

Nghiệm thu: nhân vật mới thấy màn mở đầu đủ 7 bước (chụp từng bước, máy tính và điện thoại), Bỏ qua vẫn nhận quà, bản lưu cũ không bị ép xem, nút nghe lại; câu con khe nứt (ép bằng ?troiDoi + test hook) thấy ăn mừng, bán được kỷ vật; không lỗi JS.
