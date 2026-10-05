# KN2: Sinh vật khe nứt - dữ liệu, 2 con mới, Cá Bống gọi bằng câu (khe-nut.md mục 2, 3, 8)

Đọc trước: C:/Users/Administrator/AppData/Local/Temp/xomcau-spec/KN-chung.txt (luật chung, hợp đồng). Đọc sinh-vat/README.md, AGENTS.md mục 6.

Làm:
1. sinh-vat/du-lieu.json: thêm `nhom` (that / khe-nut theo bảng mục 8; 13 con Tếu không có khoá), `troiDoi`, `kyVat` cho 7 con khe nứt; đổi Kraken Con thành "Bạch Tuộc Con Nhà Hà Bá", id `bach-tuoc-con` (đổi tên file ảnh liên quan, chuyển bản lưu một lần trong napS: giỏ, bể, sổ cá, kỷ lục, mọi chỗ có id), sửa meme 5 con theo bảng; dời 3 con (Bạch Tuộc Con về Phố song-sau, Cá Bống Của Tấm về Bến Cây Gạo giếng, Thuồng Luồng Con về Bến Cây Gạo sau); `noi` đúng.
2. 2 con mới Rùa Đá Sơn Tinh (Đồi Thông, Quý) và Ốc Gạo Thần (Bến Cây Gạo, Quý) theo mục 3.3, 3.4: vẽ sheet bằng GPT Image 2 (xd://generate_image) với ảnh chuẩn sinh-vat/nguon/sheet-ca-rac.webp và sinh-vat/xem/24-sinh-vat-that.png làm tham chiếu (nhìn ngang, đầu quay phải, viền nâu đậm dày, 2-3 tông); xuất bản thẻ, bản bóng, bản cảnh, GUI x1 bằng pipeline có sẵn (xuat_sinh_vat.py, xuat_the.py; rig.json `ca` chỉ cập nhật bằng script, không sửa tay phần khác của rig.json vì PB2 đang làm nhan-vat). Bảng màu chỉ nối thêm màu ở cuối. Tối đa 6 lượt sinh ảnh.
3. 7 kỷ vật: nối thêm vào vatLieu của vat-pham/du-lieu.json (id, tên, mô tả, icon pixel kiểu icon vật liệu hiện có, dựng bằng script có sẵn của vat-pham/gui nếu có). Không sửa mục khác trong file đó.
4. Cá Bống gọi bằng câu (mục 3.2): nước `gieng` trên miệng giếng nhà Ông Ba trong map/ben-ong-ba JSON (đa giác nhỏ, ngoài lúc gọi là camCau), gõ chat "bống bống bang bang" trong 40 ô quanh giếng mở 60 giây câu giếng riêng người đó, hiệu ứng sủi bọt pixel + chữ bay "Bống ơi!", 10 phút một lần; lúc Trời đổi gấp đôi (đọc troiDoiMap của KN1; nếu KN1 chưa xong thì gọi qua import động có kiểm tồn tại).
5. Sổ cá: chip nhóm, khung ngọc cho con khe nứt (gui-man.js phần Sổ cá, sửa nhỏ); danh hiệu "mở hết loài của map" bỏ qua nhóm khe-nut (danh-hieu.js).
6. Dựng lại sinh-vat/xem/the-net.png, cập nhật sinh-vat/README.md.

Nghiệm thu: 2 con mới hiện đúng ở thẻ, sổ cá, giơ trên tay, GUI x1; bản lưu cũ có kraken-con chuyển sang bach-tuoc-con không mất gì; gọi bống chạy; không lỗi JS.
