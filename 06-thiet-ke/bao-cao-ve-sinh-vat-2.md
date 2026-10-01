# Báo cáo vẽ sinh vật đợt 3: 10 loài có thật

Terminal "Vẽ sinh vật" vẽ 10 loài cá, bò sát nước ngọt có thật của Việt Nam theo danh sách main đã chốt.
Quy trình giống đợt trước (`06-thiet-ke/bao-cao-ve-sinh-vat.md`): sheet AI, `pixelize` về x1 với bảng màu chung, x4 NEAREST, bóng một màu `#16262C`, atlas, khai báo bản trong cảnh trong `CA`.
Lượt 2 sửa các điểm yếu main nêu sau khi duyệt ảnh lượt đầu (mục 2).
Lượt 3 sửa tiếp 5 con sau khi main soi x1 phóng 8 lần (mục 3).
Map, độ hiếm, cỡ cm, giá là đề xuất của main; main tự đưa vào kế hoạch và dữ liệu GUI sau khi người dùng duyệt hình.
Chưa commit, chưa push.

## 1. Lượt đầu

- Sinh 3 sheet AI bằng GPT Image, lấy `sheet-ca-rac.webp` và `sheet-sinh-vat-2.webp` làm ảnh tham chiếu.
  - Prompt đòi vẽ đúng loài ngoài đời (dáng, màu, hoa văn, vây, râu), không phụ kiện, không đồ chế, mắt tự nhiên.
- Cá Hường ở lượt đầu bị vẽ thêm hai sợi râu (loài thật không có râu), nên sinh lại riêng một sheet có 2 bản, dùng bản bên trái.
- Tên sheet: `sheet-sinh-vat-5` đến `-10` đã dùng cho đợt 20 con trước, nên main duyệt đặt tên mới `sheet-sinh-vat-11` đến `-14`.
- Bản GUI: viền 1 px `#2A1A14`, alpha chỉ 0 hoặc 255; x4 và bóng như các con cũ.
- Bảng màu chung `src/bang-mau-chung.npy` không có hồng phấn và xanh dương, nên main duyệt nối thêm 8 màu vào cuối bảng (96 lên 104): 3 hồng phấn, 3 xanh dương, 2 xanh ngọc.
  - Thứ tự 96 màu cũ giữ nguyên; `BANG_CU = 96` trong `src/xu_ly_sprite.py` bắt mọi sinh vật xuất trước đó dùng đúng 96 màu đầu.
- Atlas: `dong_atlas` giữ nguyên toạ độ khung đã có và xếp khung mới nối xuống dưới (49 lên 59 khung).

## 2. Lượt 2: sửa điểm yếu

### 2.1. Cách sửa

- Hoa văn mảnh sửa như bộ đồ người nhện: thu về lưới x1 trước, rồi đặt tay từng nét, từng đốm trên lưới.
  - `src/xu_ly_sprite.py` có lớp `LuoiX1` và bảng `SUA_X1` (tên sinh vật: hàm sửa).
  - `xuat_sinh_vat` gọi hàm sửa sau `pixelize` (chưa kẻ viền), rồi mới kẻ viền 1 px `#2A1A14`, rồi vẽ các nét nằm ngoài thân (râu).
  - Nét là 1 ô liền mạch, đốm là khối đặc, khoảng cách đều; mọi màu tô về màu gần nhất của bảng màu chung.
- Nền thân lốm đốm của ảnh AI được tô lại thành 3 đến 5 bậc màu phẳng theo độ sáng đã làm mượt (`LuoiX1.to_bac`), giữ khối sáng tối nhưng bỏ hạt lẻ, để hoa văn đặt tay đọc rõ.
  - Mắt được tìm (ô tối nhất vùng đầu) trước khi tô bậc, rồi vẽ lại thành con ngươi 2x2 có một ô sáng.
- Hoa văn, râu AI vẽ rối nên sinh lại 4 ô thân trơn (không hoa văn, Cá Leo không râu) trong một ảnh 2x2, rồi dán đè đúng ô cũ:
  - `sheet-sinh-vat-12.webp` ô 2 (Cá Thát Lát Cườm có gù cao, vây hậu môn dài nối đuôi) và ô 3 (Cá Chạch Lấu).
  - `sheet-sinh-vat-13.webp` ô 0 (Cá Bống Tượng) và ô 1 (Cá Leo).
  - Lưới sheet trong `SHEET` không đổi; ô 0, 1 của sheet 12 và cả sheet 11, 14 giữ nguyên.

### 2.2. Từng con

Phần của Ba Ba, Cá Chạch Lấu, Cá Leo, Cá Thát Lát Cườm, Cá Hường dưới đây đã được lượt 3 thay (mục 3).

- Cá Lìm Kìm: x1 rộng 46 lên 64 px; ảnh nguồn kéo cao thêm 15% (`NGUON_KEO_DOC`) nên thân đầy hơn, cao 21 px.
  - Tô phẳng 5 bậc bỏ lốm đốm xanh rêu; mỏ kim hàm dưới, mắt, vây lưng lùi sát đuôi đều rõ.
- Ba Ba: x1 rộng 60 px.
  - Mai tô phẳng một màu; mép mai mềm sáng hơn mai một tông.
  - Đốm nhỏ tối hơn mai rải đều so le: hàng lẻ đốm 1 ô, hàng chẵn đốm 2 ô, cách nhau 6 ô.
  - Đầu, cổ, chân tô phẳng 3 bậc, mắt một ô.
- Cá Chạch Lấu: x1 rộng 70 px trên thân trơn sinh lại.
  - Nền vàng nâu 4 bậc; lưới nâu đậm 1 ô liền mạch (hai họ đường chéo cách 6 ô, mắt lưới đều cỡ) trên lưng và hông, bụng để sáng.
  - Hàng gai lưng nhỏ cách 3 ô; mõm vòi nhọn; mắt đặt lại.
- Cá Bống Tượng: x1 rộng 60 px trên thân trơn sinh lại.
  - Nền vàng nâu 4 bậc làm mượt, không còn hạt lẻ.
  - 4 mảng yên ngựa nâu đậm khối đặc từ lưng xuống hông, giữa mảng sâu hơn hai mép.
  - Mắt lồi nhô 1 ô trên đỉnh đầu (khối sáng 4x3, con ngươi 2x2); vạch miệng rộng chúi xuống 8 ô.
- Cá Leo: x1 rộng 70 px trên thân không râu sinh lại.
  - Thân xám hồng 5 bậc; mắt đặt lại; vạch miệng rộng 8 ô.
  - Một cặp râu dài 1 ô: từ khoé miệng chéo 45 độ xuống qua họng, uốn dốc 1:2, rồi chạy thẳng ra sau dưới vây ngực.
  - Hai râu song song cách nhau 1 ô, râu xa khuất sau thân (chỉ lộ phần ngoài), không chạm nhau.
  - Một cặp râu cằm ngắn 2 ô mọc thẳng xuống từ viền cằm, trước khoé miệng 3 và 5 ô.
- Cá Thát Lát Cườm (tên hiển thị mới, id `ca-that-lat` giữ nguyên): x1 rộng 60 px trên thân sinh lại có gù cao ở trước, thân dẹt thon về đuôi, vây hậu môn dài dọc bụng nối đuôi.
  - Thân bạc 5 bậc; mắt đặt lại.
  - 4 đốm cườm thành hàng ở nửa sau thân phía dưới, trên gốc vây hậu môn: lõi đen 2x2, vòng trắng sáng 1 ô, cách nhau 2 ô.
- Cá Bảy Màu: x1 rộng 36 lên 44 px, chỉ đổi cỡ.
- Cá Hường: thân hồng phẳng 3 bậc; môi dày chu ra 2 ô trước mõm, cao 3 ô, màu hồng đậm hơn thân, có vạch miệng giữa hai môi.
  - Khung nới 2 px cho môi nên x1 rộng 50 px (khai báo 48).
- Cá Mè Vinh, Cá Diêu Hồng: không đổi.

### 2.3. Bảng màu, atlas, bản trong cảnh

- Bảng màu chung có thêm 1 màu ở cuối (104 lên 105): hồng đậm `(180, 70, 100)` cho môi Cá Hường.
  - `pixelize` của sheet 11 đến 14 vẫn chỉ dùng 104 màu đầu (`BANG_DOT3`); màu mới chỉ dùng khi sửa tay, nên xuất lại Cá Mè Vinh, Cá Diêu Hồng vẫn y nguyên.
- Atlas: `dong_atlas(xep_lai)` xếp lại 10 khung đợt 3 ở đáy.
  - 59 khung; 49 khung cũ giữ đúng toạ độ và giống từng pixel; atlas 256x536 px (trước 256x533).
- Bản trong cảnh (`CA` trong `src/nhan_vat_manh.py`):
  - Đổi tên hiển thị `ca-that-lat` thành "Cá Thát Lát Cườm"; rộng trên nền theo cỡ mới (bảng mục 3).
  - Hàm mới `anh_ca`: con nào có trong `SUA_X1` thì bản trong cảnh dùng thẳng ảnh x1 đã sửa tay (rộng trong `CA` phải bằng rộng x1), để hoa văn, râu, môi trong cảnh khớp bản GUI.
  - Các con khác vẫn là bản mềm thu từ ô sheet như cũ.
  - Không chạy lại `python src/nhan_vat_manh.py` vì task không cho đụng mảnh nhân vật và rig; đã gọi `anh_ca` cho cả 46 mục `CA` ra thư mục tạm (đã xoá), 7 con sửa tay ra đúng từng pixel của x1.

### 2.4. Đã kiểm

- 10 file x1 mới: alpha chỉ 0 hoặc 255, mọi màu nằm trong bảng màu chung, viền ngoài `#2A1A14` (Cá Leo trừ các ô râu, vẽ sau viền).
- x4 đúng bằng x1 phóng NEAREST 4 lần; bóng chỉ một màu `(22, 38, 44, 235)`; khung atlas của 10 con giống từng pixel x1.
- Xuất lại 32 con không sửa (30 con đợt 1, 2 cùng Cá Mè Vinh, Cá Diêu Hồng) ra thư mục tạm bằng code mới: x1, x4, bóng giống từng pixel file đang có.
- 153 file x1, x4, bóng của các con khác không bị ghi đè (so md5 trước và sau khi xuất).

## 3. Lượt 3: sửa tiếp 5 con

### 3.1. Ảnh gốc sinh lại

- Sinh một ảnh AI 2x2 mới (lấy `sheet-sinh-vat-12.webp` làm ảnh tham chiếu phong cách): Cá Thát Lát Cườm, Cá Chạch Lấu, Cá Hường, thêm một bản Cá Thát Lát Cườm dự phòng (không dùng).
  - Cá Thát Lát Cườm: nửa sau thân thon nhọn về đuôi, vây hậu môn dài có tia chạy dọc bụng nối vây đuôi nhỏ nhọn, thân trơn không đốm.
  - Cá Chạch Lấu: đuôi nhỏ liền thân, vây lưng và vây hậu môn thấp chạy dọc nửa sau thân, thân trơn.
  - Cá Hường: vây lưng, vây hậu môn dài, vây đuôi, vây ngực hồng cam có tia, tách hẳn màu thân hồng nhạt; mắt to; môi dày.
  - Bản Cá Hường có hai sợi vây bụng dài như râu; đã xoá hai sợi này trên ảnh gốc (một đa giác ngay dưới bụng, bên phải mép vây hậu môn) trước khi dán.
- Dán đè: `sheet-sinh-vat-12.webp` ô 2 (Cá Thát Lát Cườm) và ô 3 (Cá Chạch Lấu), `sheet-sinh-vat-14.webp` ô 0 (Cá Hường); lưới `SHEET` không đổi.

### 3.2. Từng con

- Cá Thát Lát Cườm (`sua_that_lat`):
  - Thân bạc 2 tông (lưng đậm hơn), nửa sau thân thon nhọn theo dáng ảnh gốc mới.
  - Vây hậu môn là dải nhạt hơn thân dọc mép bụng từ giữa thân (56% chiều dài) tới đuôi, cao 2 đến 4 ô, đầu trước vát, tia vây 1 ô cách 4 cột.
  - Dải vây liền vây đuôi nhỏ nhọn (4 cột cuối cùng màu vây).
  - 5 đốm cườm (lõi nâu đen, vòng trắng sáng 1 ô) ở nửa sau thân, đáy vòng ngay trên dải vây; 3 đốm lõi 2x2 rồi 2 đốm lõi 1 ô về phía đuôi.
- Cá Hường (`sua_huong`):
  - Vây tách theo màu ảnh gốc (độ đỏ R - G đã làm mượt từ 72 trở lên, trước vùng đầu), làm liền mảng; phần còn lại là thân.
  - Thân đổ bóng 3 tông: lưng hồng, giữa hồng nhạt, bụng kem.
  - Vây lưng, vây hậu môn dài, vây ngực hồng đậm hơn thân, tia vây 1 ô đậm hơn nữa cách 3 cột; vây đuôi tia ngang cách 3 hàng từ cuống đuôi.
  - Mắt to: vòng vàng 4x4 bỏ góc, con ngươi 2x2 có một ô sáng.
  - Môi dày chu ra 2 ô trước mõm, cao 3 ô, hồng đậm, có vạch miệng.
- Ba Ba (`sua_ba_ba`): giữ màu mai và mép mai sáng hơn một tông.
  - Đốm rải tự nhiên: lưới thưa 4 ô so le, mỗi đốm xê dịch ngẫu nhiên 1 ô (hạt ngẫu nhiên cố định nên xuất lại y nguyên).
  - Cỡ lẫn nhau: 1 ô, 2 ô ngang hoặc 2 ô dọc; không đốm nào chạm nhau.
  - Càng ra mép mai càng thưa: xác suất giữ đốm từ 0,2 ở mép tới 1 ở giữa mai.
- Cá Leo (`sua_leo`): bỏ râu thòng dưới bụng, khung không còn nới xuống.
  - Râu dài 1 ô mọc từ khoé miệng, chạy ra sau sát dọc má, dốc nhẹ xuống, luôn trong thân và cách viền bụng ít nhất 1 ô, dài tới gốc vây ngực (15 cột).
  - Râu màu nâu xám sáng hơn vạch miệng để tách khỏi miệng.
  - Hai râu cằm ngắn 3 ô mọc từ viền cằm.
- Cá Chạch Lấu (`sua_chach_lau`):
  - Đoạn đuôi (18% chiều dài từ mút) cắt dáng để không cột nào cao hơn cột phía trước nó, mút vát tròn 2 cột: đuôi thuôn nhỏ, tròn đầu, liền thân.
  - Vây lưng và vây hậu môn thấp: hàng ô trên cùng và dưới cùng của nửa sau thân (2 hàng chỗ thân cao từ 10 ô) màu vàng vây, tia 1 ô cách 3 cột, nối vào đuôi.
  - Lưới nâu đậm vẫn 1 ô liền mạch nhưng nút lưới xê dịch ngẫu nhiên 1 ô (hạt cố định), nên ô lưới lệch nhẹ, bớt cứng.
  - Gai lưng nhỏ chỉ còn ở nửa trước, trước vây lưng; mắt tìm lại trên ảnh mới.

### 3.3. Đã kiểm

- Chỉ xuất lại 5 con; 162 file x1, x4, bóng của các con khác giữ nguyên md5.
- Xuất lại 35 con không sửa ra thư mục tạm: giống từng pixel file đang có.
- Atlas 59 khung, 49 khung cũ giữ toạ độ và giống từng pixel; atlas 256x535 px.
- 10 file x1 đợt 3: alpha chỉ 0 hoặc 255, mọi màu trong bảng màu chung, không có đen thuần; x4 đúng x1 phóng NEAREST 4 lần; bóng một màu; khung atlas giống từng pixel x1.
- `anh_ca` của 5 con ra đúng từng pixel x1; rộng trong `CA` không đổi vì rộng x1 không đổi.
- Bảng màu không nối thêm màu.

### 3.4. Trang duyệt `23-sinh-vat-xem.html`

- `src/man-hinh/sinh-vat-moi.js`: thêm `DOT` 3 "Đợt 3: 10 loài có thật" và 10 dòng theo đề xuất của main.
  - Map, độ hiếm, cm: Cá Bảy Màu (Bến Ông Ba, Thường, 2-5), Cá Lìm Kìm (Bến Ông Ba, Thường, 5-12), Cá Mè Vinh (Bến Ông Ba, Khá, 15-35), Cá Diêu Hồng (Ao Làng, Khá, 20-40), Cá Hường (Ao Làng, Khá, 10-25).
  - Tiếp theo: Ba Ba (Ao Làng, Hiếm, 20-50), Cá Thát Lát Cườm (Bờ Sông, Khá, 20-40), Cá Chạch Lấu (Bờ Sông, Hiếm, 30-70), Cá Bống Tượng (Bờ Sông, Hiếm, 20-50), Cá Leo (Bờ Sông, Quý, 50-150).
  - Giá xu đề xuất theo cùng thang các con khác: 12, 25, 140, 160, 130, 420, 200, 380, 450, 1.800.
  - Hành vi và câu meme cùng giọng các con khác nhưng đúng sự thật về loài, không đồ chế (ví dụ cá bảy màu ăn lăng quăng, lìm kìm rình côn trùng mặt nước, bống tượng nằm phục mồi, cá leo miệng rộng răng nhọn).
  - `rig.json` chưa có 10 con này nên mỗi dòng ghi tạm `ten`, `cm` (đúng như `CA`); trang dùng khi `rig.json` thiếu.
- `src/man-hinh/sinh-vat-xem.js`:
  - Nhóm hợp lệ lấy từ `DOT` (mọi đợt khác 0 và `tat-ca`); không có tham số `nhom` thì mở đợt mới nhất (đợt 3).
  - Thêm nút nhóm cho đợt chưa có trong HTML ("Đợt 3 (10)", trước nút đợt 2), nút "Cả hai" đổi nhãn thành "Tất cả (40)"; không sửa file HTML.
  - `tenCua`, `cmCua` dùng `ten`, `cm` ghi tạm khi `rig.json` thiếu; "Tất cả" gồm cả 3 đợt.
- Đã kiểm trên Chromium không giao diện (đo số, không chụp ảnh), 5 địa chỉ: bảng đợt 3 kèm con cũ, x1 đợt 3, trong cảnh đợt 3 nền lối đá, bảng tất cả, địa chỉ không tham số.
  - `window.loi` rỗng, không có `pageerror`, không có lỗi hay cảnh báo console, không có ảnh hay script nào trả mã HTTP lỗi.
  - Bảng đợt 3 kèm con cũ: 16 mục, canvas 1420x3780 px; x1 đợt 3: 10 mục, 1368x448 px; trong cảnh: 10 mục, 1764x984 px; tất cả: 46 mục, 1420x10620 px.
  - Dòng trạng thái báo "chưa có" đúng 10 con đợt 3, vì `rig.json` chưa có bản trong cảnh; x1 và bóng của cả 10 tải được.

## 4. Bảng 10 con

Ảnh ở `03-asset-xu-ly/x1/<id>.png`, `x4/<id>.png`, `bong/<id>.png`; nguồn là sheet và ô trong `SINH_VAT_MOI` (`src/xu_ly_sprite.py`).
Số màu x1 tính cả màu viền.

| id | Tên | Sheet, ô | Cỡ x1 lượt đầu (px) | Cỡ x1 cuối (px) | Số màu x1 | Rộng trong cảnh (px) |
| --- | --- | --- | --- | --- | --- | --- |
| `ca-bay-mau` | Cá Bảy Màu | `sheet-sinh-vat-11.webp`, ô 0 | 36x21 | 44x26 | 65 | 42 (bản mềm) |
| `ca-lim-kim` | Cá Lìm Kìm | `sheet-sinh-vat-11.webp`, ô 1 | 46x13 | 64x21 | 7 | 64 (x1) |
| `ca-me-vinh` | Cá Mè Vinh | `sheet-sinh-vat-11.webp`, ô 2 | 50x31 | 50x31 | 37 | 48 (bản mềm) |
| `ca-dieu-hong` | Cá Diêu Hồng | `sheet-sinh-vat-11.webp`, ô 3 | 52x32 | 52x32 | 32 | 50 (bản mềm) |
| `ca-huong` | Cá Hường | `sheet-sinh-vat-14.webp`, ô 0 | 48x29 | 50x28 | 10 | 50 (x1) |
| `ba-ba` | Ba Ba | `sheet-sinh-vat-12.webp`, ô 1 | 54x27 | 60x30 | 6 | 60 (x1) |
| `ca-that-lat` | Cá Thát Lát Cườm | `sheet-sinh-vat-12.webp`, ô 2 | 56x26 | 60x29 | 8 | 60 (x1) |
| `ca-chach-lau` | Cá Chạch Lấu | `sheet-sinh-vat-12.webp`, ô 3 | 60x23 | 70x19 | 8 | 70 (x1) |
| `ca-bong-tuong` | Cá Bống Tượng | `sheet-sinh-vat-13.webp`, ô 0 | 54x26 | 60x30 | 7 | 60 (x1) |
| `ca-leo` | Cá Leo | `sheet-sinh-vat-13.webp`, ô 1 | 62x27 | 70x25 | 10 | 70 (x1) |

Ô 0 của `sheet-sinh-vat-12.webp` (Cá Hường có râu) và ô 1 của `sheet-sinh-vat-14.webp` không dùng.

## 5. File đã sửa, tạo

- `02-asset-goc/sheet-sinh-vat-11.webp`, `-14.webp` (lượt đầu); `-12.webp` ô 2, 3 và `-13.webp` ô 0, 1 dán đè bản thân trơn ở lượt 2; `-12.webp` ô 2, 3 và `-14.webp` ô 0 dán đè lại ở lượt 3.
- `src/xu_ly_sprite.py`:
  - Lượt đầu: thêm 4 sheet vào `SHEET`, 10 dòng vào `SINH_VAT_MOI`, `BANG_CU`, `SHEET_BANG_DU`; `pack_atlas` nhận khung cần giữ.
  - Lượt 2: cỡ mới trong `SINH_VAT_MOI`; `BANG_DOT3`, `NGUON_KEO_DOC`; tách `them_vien` khỏi `pixelize`; lớp `LuoiX1`, các hàm `sua_*`, bảng `SUA_X1`; `dong_atlas(xep_lai)`.
  - Lượt 3: viết lại `sua_that_lat`, `sua_huong`, `sua_ba_ba`, `sua_leo`, `sua_chach_lau`; thêm `_do_bong`, `_cach_xa`, `_dom_cuom`.
- `src/bang-mau-chung.npy`: 105 màu (nối 8 màu ở lượt đầu, 1 màu ở lượt 2, lượt 3 không nối).
- `src/nhan_vat_manh.py`: 10 dòng trong `CA` (cỡ mới, tên Cá Thát Lát Cườm), hàm `anh_ca` dùng trong vòng xuất cá (lượt 2; lượt 3 không đổi).
- `03-asset-xu-ly/x1/`, `x4/`, `bong/`: 10 file của đợt 3 (lượt 3 xuất lại 5 con); `03-asset-xu-ly/atlas.png`, `atlas.json`: 59 khung.
- `04-man-hinh/24-sinh-vat-that.png`: dựng lại bằng PIL với cỡ và hình cuối, ô rộng 300 px cho x4 rộng nhất 280 px.
- `src/man-hinh/sinh-vat-moi.js`, `src/man-hinh/sinh-vat-xem.js` (lượt 3): đợt 3 trên trang duyệt (mục 3.4).

## 6. Chỗ còn yếu

- Các con sửa tay chỉ còn 6 đến 10 màu nên trông phẳng, gọn hơn các con cũ (25 đến 50 màu, sáng tối mịn hơn); đứng cạnh nhau vẫn hợp nhưng khác chút về độ chi tiết.
- Cá Bảy Màu không sửa tay nên vẫn 65 màu, đuôi còn hạt màu nhỏ.
- Bản trong cảnh của 7 con sửa tay là pixel art x1 (1 ô = 1 px thế giới), các con khác là bản mềm; cần xem trong cảnh thật khi main chạy lại `nhan_vat_manh.py`.
- Cá Thát Lát Cườm ở x1 có dáng tam giác khá gắt (gù cao, nửa sau vát thẳng về đuôi), hơi giống cá mập nhỏ khi nhìn xa.
- Cá Hường: vây lưng và vây hậu môn chiếm khá nhiều diện tích nửa sau thân, đúng loài nhưng làm thân trông ngắn.
- Lưới Cá Chạch Lấu vẫn là lưới thoi (chỉ lệch nhẹ), chưa thành ô tổ ong như ngoài đời.
- Râu dài Cá Leo nằm trên má nên chỉ đọc rõ ở x4 trở lên; ở x1 là một nét nâu xám mảnh.
- Cá Diêu Hồng ở x1 hơi ngả đỏ nâu so với bản AI; Cá Mè Vinh khá giống cá chép bạc ở cỡ nhỏ (không thuộc phạm vi sửa lượt này).
- `03-asset-xu-ly/bang-mau-chung.png` (ảnh minh hoạ bảng màu trong `index.html`) chưa vẽ lại cho 105 màu vì ngoài phạm vi.
- `manh/ca/` và `rig.json` chưa có 10 con cho tới khi chạy lại `python src/nhan_vat_manh.py`; trang duyệt vì vậy hiện "chưa có bản mềm" ở cột trong cảnh của 10 con.
- Trang duyệt chỉ kiểm bằng số (không lỗi JS, cỡ canvas, số mục), chưa nhìn bằng mắt.
