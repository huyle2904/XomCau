# KN5: Dùng kỷ vật (khe-nut.md mục 5.2): Nâng ngọc, skin cần + phao, đồ nhà, Cần Khương Tử Nha

Bạn là terminal đã làm PB3 (xe, thú) nên quen vat-pham/. Đọc trước: C:/Users/Administrator/AppData/Local/Temp/xomcau-spec/KN-chung.txt (luật chung). Đọc tai-lieu/thiet-ke/khe-nut.md mục 5 (bảng đồ của từng con), vat-pham/README.md, game/can-cau.js, game/nha-gui.js, game/gui-man.js (màn Cần câu, cửa hàng anh Tuấn, cô Út, Ông Ba).

Đang chạy song song: PB4 (nhan-vat/, npc/ trang phục), KN1 (troi-doi.js, canh.js lớp phủ, chonCa), KN2 (sinh-vat/, đã nối 7 kỷ vật vào vatLieu: num-ti-ha-ba, manh-mai-da, hat-gao-than, vay-bong-vang, vay-rong-chep, bot-thac-bac, rau-thuong-luong), KN3 (mo-dau.js, màn ăn mừng, bán kèm kỷ vật S.vatLieu). Không sửa phần của họ; gui-man.js là file chung: đọc lại trước khi sửa, sửa nhỏ.

Làm (đúng bảng mục 5.2 và bảng đồ từng con):
1. Nâng ngọc bậc 6, 7 cho mọi cần trong màn Cần câu (xu, vảy cá như nay + kỷ vật bất kỳ: bậc 6 cần 2 kỷ vật Quý, bậc 7 cần 1 kỷ vật Huyền Thoại); thanh chỉ số kéo dài 2 nấc; chỉ số bậc 6, 7 thêm vào dữ liệu (không chép cứng).
2. Ô "Phao" mới trong màn Cần câu: phao mặc định + 7 phao khe nứt (vẽ mịn như phao hiện tại trong cau-ca.js/can-cau.js: phao vẽ bằng code ở độ phân giải thiết bị, nên phao mới cũng vẽ bằng code theo hình mô tả); lưu S.phao; người khác thấy phao đúng (choi-chung presence nếu đã gửi skin cần thì gửi kèm phao).
3. 7 skin cần (cần vẽ mịn như skin cần hiện có trong vat-pham/du-lieu.json skin + can-cau.js), mỗi skin hiệu ứng nhẹ như skin hiện có; bán ở anh Tuấn, thẻ mới "Đồ khe nứt": 3 kỷ vật của đúng con + xu.
4. 7 đồ nhà (noiThat nhóm trang-tri, pixel như nội thất hiện có: vat-pham/cong-cu/dung_noi_that.py), đổi ở cô Út: 2 kỷ vật của đúng con + xu. Vẽ bằng GPT Image 2 (một sheet 7 món, tham chiếu vat-pham/xem/noi-that.png), bắt lưới bằng pipeline nội thất.
5. Cần Khương Tử Nha đổi ở Ông Ba: mỗi loại kỷ vật đang có 1 cái; bỏ chữ "rơi từ chúa vùng".
6. Icon pixel cho 7 skin + 7 phao trong GUI (kiểu icon hiện có). Theo dõi quota GPT Codex 7 ngày; vượt 80% thì dừng, nhắn main. Tối đa 6 lượt sinh ảnh.
7. Mở lại việc kn-ky-vat (KN3 đang ẩn) nếu điều kiện dungKyVat đã có trong nhiem-vu.js; nếu chưa, nhắn KN3 (term_518bee20-dd9a-423e-a900-80e005171471) bằng orca orchestration send.
8. Cập nhật vat-pham/README.md, game/README.md.

Nghiệm thu: ?xu=99999999 + cho kỷ vật bằng test hook: nâng ngọc 6, 7; mua/đổi đủ 7 skin, 7 phao, 7 đồ nhà, Cần Khương Tử Nha; phao và skin thấy khi câu; đồ nhà đặt được trong nhà; 1536x776 DPR1.25 và 844x390 DPR3; không lỗi JS; ảnh chụp gửi main. Không commit. worker_done.
