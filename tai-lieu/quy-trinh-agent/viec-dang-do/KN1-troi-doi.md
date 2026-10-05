# KN1: Trời đổi (khe-nut.md mục 4.1-4.4)

Đọc trước: C:/Users/Administrator/AppData/Local/Temp/xomcau-spec/KN-chung.txt (luật chung, hợp đồng).

Làm:
1. game/troi-doi.js theo mẫu game/con-nuoc.js: lịch theo giờ chung (suKien.bayGio), ô 15 phút, hàm băm (map, mốc), khung giờ VN 5-7, 17-19, 20-23 (35%) và ngoài khung (8%), dài 3-5 phút, báo trước 60 giây, không chồng sự kiện lớn của map (su-kien.js), các kiểu và tỉ lệ đúng bảng 4.3; dữ liệu `troiDoi` trong choi-chung/du-lieu.json (không chép cứng số vào code); `?troiDoi=<kieu>:<giây>`.
2. Lọc loài và hệ số trong chonCa (choi.js): Huyền Thoại/Thần Thoại nhóm khe-nut chỉ ra khi đúng điều kiện; hệ số theo bảng; vòng nước xoáy chọn ngẫu nhiên (theo băm) ở chỗ nước câu được; mưa: cá cắn nhanh 1,3 (cau-ca.js). Con nước vẫn chạy song song.
3. Hiệu ứng pixel (canh.js lớp phủ, móc themVeNuoc như con-nuoc): lớp sầm màu chàm #1E2A4A alpha theo kiểu, mưa hạt pixel 1x3 ô + gợn mưa trên nước, vòng xoáy gạch trắng + ánh ngọc 4 màu ngọc (map/README.md), sương dải pixel, chớp 2 khung alpha cứng; chỉ vẽ trong khung nhìn; không blur, không glow, không gradient. Người câu giả đội nón khi mưa nếu dễ (không bắt buộc), NPC giữ nguyên.
4. Âm thanh WebAudio trong am-thanh.js theo 4.3.
5. Loa phường báo trước và kết thúc, chip "<kiểu> · m:ss" cùng hàng chip sự kiện/con nước với 5 icon pixel mới (mây sầm, mưa, xoáy, sương, sét) dựng bằng gui/cong-cu (kiểu icon hiện có, gấp đôi pixel).
6. Export xemTruocTroiDoi(kieu, giay) cho KN3.
7. Đo FPS điện thoại (844x390 DPR3, ?nguoi=12) lúc Giông/Mưa; giới hạn số hạt cho mượt.
8. Cập nhật game/README.md (module mới, tham số thử).

Nghiệm thu: ảnh chụp mỗi kiểu ở 3 map, chip và loa đúng, ép bằng URL, không lỗi JS, FPS điện thoại ghi trong báo cáo.
