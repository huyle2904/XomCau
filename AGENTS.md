# Xóm Câu: luật thiết kế hình ảnh

File này là luật bắt buộc mỗi khi thiết kế thêm sinh vật, trang phục, map hoặc GUI cho Xóm Câu.
Phong cách đã chốt: asset mới phải trông như do cùng một người vẽ với các ảnh chuẩn ở mục 1.
Nếu yêu cầu mới trái với luật ở đây thì hỏi lại người dùng trước khi làm.

## 1. Ảnh chuẩn (so mọi thứ với các file này)

- `02-asset-goc/nen-avatar-style-goc.webp`: nền chuẩn 1672x941, quyết định góc nhìn, bảng màu, độ nét và tỉ lệ.
- `02-asset-goc/sheet-nhan-vat-4-huong.webp`: nhân vật chuẩn (2 hàng nam, nữ x 4 cột xuống, trái, phải, lên).
- `02-asset-goc/sheet-ca-rac.webp`: sinh vật và rác chuẩn (3 cột x 4 hàng).
- `02-asset-goc/sheet-non.webp` và `02-asset-goc/sheet-khan-dong.webp`: đồ đội đầu chuẩn (mỗi hàng 3 cột: xuống, trái, lên).
- `04-man-hinh/20-trang-phuc-moi.png` và `04-man-hinh/19-nhan-vat-nam-nu-tu-do.png`: trang phục mặc trên rig.
- `src/man-hinh/tokens.css`, `src/man-hinh/16-nhan-vat-ghep-manh.html`, `src/man-hinh/share-the-ca.html`, `src/man-hinh/share-loa-phuong.html`: GUI chuẩn.

Khi sinh ảnh bằng AI (GPT Image), luôn đưa ảnh chuẩn liên quan vào làm ảnh tham chiếu.

## 2. Phong cách chung (mọi asset)

- Pixel 2D chibi, nhìn chéo từ trên xuống (góc 3/4) như phòng câu của Avatar (TeaMobi).
- Kiểu "pixel mềm": giữ nét vẽ của ảnh AI, không ép lưới pixel, không ép bảng màu cho asset trong cảnh.
- Bản nền pixel hoá cứng đã bị loại, không làm lại kiểu đó.
- Không đen tuyền: viền và mảng tối là nâu than; 1% pixel tối nhất của nền chuẩn vẫn sáng khoảng 45/255.
- Viền nhân vật và đồ là nâu đậm `#3F2E2B`, dày, bao kín từng mảng.
- Mỗi mảng màu đổ bóng 2-3 tông, sáng phía trên; không gradient mượt kiểu vector, không texture ảnh chụp.
- Hình khối to, tròn, đọc rõ ở cỡ nhỏ; chi tiết hài được khuyến khích (mũ lưỡi trai cho cá trê, kính phi công cho cá rô phi).
- Chủ đề làng quê, sông nước Việt Nam; đồ vật, trang phục, công trình phải quen thuộc với người Việt.
- Ban ngày, màu tươi sáng và ấm; không tông u tối, không pastel nhạt.

Màu đo trên nền chuẩn (dùng làm mốc, không cần khớp tuyệt đối):

| Thứ | Màu |
| --- | --- |
| Viền nhân vật, đồ | `#3F2E2B` |
| Nâu than cho vùng tối | `#362824` |
| Da nhân vật | `#F7A95C` |
| Cỏ, lá cây | `#77C947` |
| Nước | `#3CBBF0` |
| Trời | `#5DC7FD` |
| Lối đá | `#EADBBD` |
| Đá viền bờ ao | `#D7D5D4` |
| Ngói đỏ | `#D94935` |
| Mái rơm | `#F0BE59` |
| Gỗ | `#A66E3C` |

## 3. Xử lý ảnh AI cho khớp nền

- Sheet AI phải có nền trong suốt, xếp lưới đều, mỗi ô một vật, không chạm mép ô, không chữ, không khung, không bóng đổ dưới chân.
- Tách sprite bằng `extract_sprites(sheet, cols, rows)` trong `src/xu_ly_sprite.py`.
- Nâng vùng tối bằng `nang_vung_toi` trong `src/nhan_vat_4_huong.py` (`NGUONG_TOI = 100`, nâng về `MAU_SAN = (54, 40, 36)`).
- Thu về cỡ trên nền bằng `thu_nho_khop_nen`: thu nhỏ BOX trên kênh đã nhân alpha, chừa 3 px, làm mềm Gauss `SIGMA = 0.45`.
- Tỉ lệ gốc của mọi thứ trong cảnh: nhân vật nam hướng xuống cao 100 px trên nền rộng 1672 px (`CAO_TREN_NEN`).
- Không làm nét lại, không thêm viền đen, không đổi bảng màu sau bước này.

## 4. Nhân vật và trang phục

- Game chỉ có một thân nhân vật: đầu chiếm hơn nửa chiều cao, mắt bầu dục nâu đậm, má hồng, miệng cười nhỏ.
- Nam và nữ chỉ khác kiểu tóc; mọi món đồ phải mặc được cho cả hai.
- Hướng dùng trong rig: xuống, trái, lên; hướng phải là lật hướng trái.
- Tư thế: `dung`, `di`, `quang`, `cho`, `can`, `keo`, `gioCa`; món mới phải đúng ở cả 3 hướng và 7 tư thế.
- Ô đồ: `toc`, `ao`, `quan`, `dep`, `non`, cộng lớp mặt `mat`.
- Thứ tự vẽ trên cùng một xương: `quan`, `ao`, `dep`, `mat`, `toc`, `non`.
- Mọi món khai báo trong `src/nhan_vat_manh.py`; chạy `python src/nhan_vat_manh.py` để xuất lại mảnh và `rig.json` (thư mục `03-asset-xu-ly/nhan-vat/manh/` bị xoá rồi tạo lại).

Chọn một trong ba cách làm món mới:

1. Đổi màu món có sẵn: thêm dòng vào `AO`, `QUAN` hoặc `DEP`; `doi_mau` giữ nếp vải và viền.
2. Đồ đội đầu: sinh sheet AI 1 hàng x 3 cột (xuống, trái, lên) giống `sheet-khan-dong.webp`, khai báo trong `NON` (ô theo hướng, hệ số rộng so với đầu, đáy vành theo hướng).
   Tóc chỉ hiện dưới mép vành (`tocHien`); đồ dạng vòng phải lấp lỗ giữa.
3. Đồ ôm người (áo dài, đồ liền thân): vẽ bằng code thẳng lên dáng mảnh thân, tay, chân như `ao_dai` và `do_nguoi_nhen`, không vẽ tay từng khung.
   Nhuộm bằng `nhuom_phang` (giữ sáng tối gốc, viền `#3F2E2B`), ranh giới hai mảng vải dùng `ranh_vai`.
   Phần nằm sau hai chân (tà sau) là mảnh `thanSau`.
   Món che ô khác khai báo `che` (đồ liền che quần, dép; mũ trùm che tóc, mặt).
   Món phủ kín ảnh nền của xương khai báo `anNen` và xuất với `thay_nen=True` để mép không mỏng đi.

- Màu vải bão hoà, ấm; viền kim tuyến vàng `#F0C254`; trắng lụa `#F6F2E8`, không dùng trắng tinh cho mảng lớn.
- Không đưa nhân vật có bản quyền vào bản phát hành; đồ người nhện chỉ để thử, phát hành phải đổi thành hình tự nghĩ.

## 5. Sinh vật (cá, sinh vật, rác)

- Sheet AI giống `sheet-ca-rac.webp`: nhìn ngang, đầu quay sang phải, viền nâu đậm dày, vảy và vây 2-3 tông.
- Sinh vật hiếm có mắt to, biểu cảm hoặc phụ kiện hài; rác là đồ vật Việt quen thuộc (dép tổ ong, lon móp, điện thoại cục gạch).
- Mỗi sinh vật có hai bản:
  - Trong cảnh (cá bị kéo lên, giơ trên đầu): bản mềm qua mục 3, khai báo trong `CA` của `src/nhan_vat_manh.py`; cá thường rộng 40-60 px trên nền.
  - Trong GUI, thẻ share, sổ cá, gallery: sprite pixel x1 qua `pixelize` với bảng màu chung `src/bang-mau-chung.npy` và viền 1 px `#2A1A14`, kèm bản x4 (NEAREST), bóng một màu `#16262C` cho mục chưa mở trong `03-asset-xu-ly/bong/` và atlas (`pack_atlas`).
- Cỡ sprite x1 theo mốc có sẵn: cá 42-62 px, rác 24-38 px, cần câu 66 px.
- Biến thể màu làm bằng code trong `src/dot_bien.py`, không vẽ thêm.
- Nội dung: tên tiếng Việt vui, chơi chữ (Cá Trê Trâu, Kraken Con Chưa Cai Sữa, Cá Bống Của Tấm).
- Mỗi con có độ hiếm (Rác, Thường, Khá, Hiếm, Quý, Huyền Thoại, Thần Thoại), cỡ cm, nơi sống, một hành vi khi câu và một câu meme.

## 6. Map (khu câu mới)

- Một tấm nền vẽ sẵn 1672x941 (16:9), sinh bằng AI với `nen-avatar-style-goc.webp` làm ảnh tham chiếu, giữ bản mềm như mục 2.
- Cùng góc nhìn và tỉ lệ với nền chuẩn: người 100 px, ghế nhựa đỏ khoảng 31x34 px, ghế băng khoảng 112 px, mái nhà khoảng 113 px, chòi mái rơm khoảng 195 px.
- Mặt nước lớn ở giữa, bờ viền rõ; gợn nước là các gạch trắng ngắn; lá sen, sen hồng làm điểm nhấn.
- Lối đi vòng quanh nước, liền mạch, đủ rộng cho nhân vật; vật trên lối đi phải được khai báo để nhân vật tránh.
- Trang trí đặt ở rìa; bốn góc chừa cho GUI (trên trái tiêu đề, trên phải bảng, dưới trái gợi ý, dưới phải nút câu).
- Mỗi map phải kèm dữ liệu đo trên ảnh như `src/man-hinh/nhan-vat-ghep-manh.js`: dải lối đi `BANG`, vòng đi `VONG`, vùng thả phao `NUOC`, chỗ đứng câu `MEP`, vật cản `LA_SEN`, `GHE`.
- Kiểm tra bằng cách đi hết mọi lối và câu từ cả bốn bờ.

## 7. GUI

- Chữ và khung là HTML/CSS nét, đè lên canvas game; không pixel hoá chữ.
- Màu và font lấy từ `src/man-hinh/tokens.css`; màu ngoài token chỉ được là sắc sáng, tối của một token (như nền thẻ cá theo màu độ hiếm) hoặc màu nhận diện của một mẫu thẻ có sẵn (đỏ loa phường `#b3202c`).
- Font: Baloo 2 (700, 800) cho tiêu đề, nút, nhãn; Be Vietnam Pro (400-700) cho chữ thường.
- Màu chính: viền `--vien #2a1a14`, giấy `--giay #f6e7c8`, giấy đậm `--giay-dam #e8d2a6`, gỗ `--go-dam #6b4028`, `--go #94613f`, `--go-sang #c9954f`, nhấn `--vang #f8c24a`, `--cam #ef8a4c`, `--do #d62839`, chữ `--chu #2a1a14`, `--chu-nhat #6b5443`, `--chu-sang #fff6e0`.
- Độ hiếm luôn dùng `--r-rac`, `--r-thuong`, `--r-kha`, `--r-hiem`, `--r-quy`, `--r-huyen-thoai`, `--r-than-thoai`.

Thành phần chuẩn (lấy nguyên từ trang chạy thử và thẻ share):

- Bảng giấy: nền `rgba(246, 231, 200, .94)`, viền 2 px `--vien`, bo 12 px, bóng cứng `0 3px 0 rgba(42, 26, 20, .35)`.
- Chip, nút viên thuốc: Baloo 2 700 13 px, nền `#fffaf0`, viền 2 px, bo tròn hẳn; đang chọn `--vang`, rê chuột `--giay-dam`, bị che hoặc khoá thì mờ 0.42 kèm chú thích khi rê chuột.
- Nút hành động chính: tròn 92 px, nền `--cam`, viền 3 px, bóng cứng `0 4px 0`, chữ trắng Baloo 2 800 có bóng nâu; đang chờ `--go-sang`, cần bấm gấp `--do` và nhún.
- Hộp thoại: phủ tối `rgba(21, 32, 26, .62)`, thẻ nền `--giay`, viền 3 px, bo 16 px, bóng cứng `0 5px 0`.
- Dải gợi ý: nền `rgba(42, 26, 20, .72)`, chữ `--chu-sang`, từ khoá `--vang`.
- Chữ bay khi câu được: Baloo 2 700 17 px, trắng, viền nâu 2 px, tên và số nổi bằng `--vang`.
- Bong bóng "!" tròn trắng, viền nâu, chấm than đỏ `--do`; thanh kéo nền nâu mờ, vệt xanh lá sang vàng.
- Bảng đặt ở rìa, gọn; nhiều nút thì xuống dòng chứ không phình rộng (tủ đồ cố định rộng 360 px); không che lối đi và mặt nước.
- Hình trong GUI: sinh vật và vật phẩm là sprite pixel x1 phóng nguyên lần với `image-rendering: pixelated`; nhân vật là ảnh ghép từ rig (`anh_xem`), không vẽ riêng.
- Icon GUI mới: sinh bằng AI theo mục 2 rồi xử lý như bản GUI của sinh vật (mục 5); bộ icon cũ đã bỏ vì lệch phong cách.
- Thẻ share: 360x450 px CSS, xuất gấp 3 (1080x1350), theo hai mẫu thẻ cá và tin loa phường.
- Cấm kiểu giao diện "AI slop": kính mờ, gradient neon, bảng tối kiểu dashboard, bóng mờ lan, khung bo tròn không viền.
  Các màn MMO và phòng câu cũ bị loại vì kiểu này.
- Chữ tiếng Việt, giọng vui, gần gũi; không dùng em dash, dùng "-" hoặc ":".

## 8. Kiểm tra trước khi giao

- Chạy thật trong trình duyệt: mọi hướng, mọi tư thế, mọi trạng thái; chụp ở DPR 1 và soi phóng to.
- Không được lộ: vệt sáng ở chỗ giáp tay và thân, khe hở khớp, đồ xuyên chân, viền đen tuyền, mép răng cưa hoặc mép nhoè khác nền.
- Không có lỗi JS; mọi ảnh tải được.
- Xuất ảnh tổng hợp có nhãn và clip vào `04-man-hinh/`, cập nhật `index.html`, xoá file tạm.
- Commit không ghi agent làm đồng tác giả.
