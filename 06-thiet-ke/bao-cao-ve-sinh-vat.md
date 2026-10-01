# Báo cáo vẽ sinh vật và NPC Ông Ba cho 3 map đầu

Terminal "Vẽ sinh vật" làm theo `06-thiet-ke/ke-hoach-3-map.md` mục 2.4, 3, 6 và `AGENTS.md` mục 3, 4, 5.
Không đụng `src/map_xom.py`, `03-asset-xu-ly/map/`, trang map, file GUI, `AGENTS.md`, `index.html`.
Chưa commit, chưa push.

## 1. Đã làm gì

### 1.1 Mười sinh vật mới

- Sinh sheet AI bằng GPT Image, lấy `sheet-ca-rac.webp` làm ảnh tham chiếu.
  - Nhìn ngang, đầu quay phải, nền trong suốt, lưới đều, viền nâu đậm dày.
- Đợt 1 sinh đủ 10 con, nhưng xếp cạnh con cũ thì một nửa lệch phong cách hoặc sai hình, nên sinh lại ba đợt nữa.
  - Cá Sặc Rằn đợt 1 thành cá thần tiên (cao, hình tam giác).
    Đợt 2 thân bầu dục đúng cá sặc, sọc chéo, sợi vây bụng dài.
  - Cá Hô đợt 1 trông như Cá Chép.
    Đợt 2 đã khác nhưng mặt cau có.
    Đợt 3 có đầu u tròn, vảy bạc viền vàng, mắt dịu hơn, khác hẳn Cá Chép.
  - Cá Lia Thia đợt 1 và 2 chìm mặt trong vây đỏ ở cỡ 48 px.
    Đợt 3 đầu xanh to, băng đô đỏ, vây chỉ còn một quạt đuôi.
  - Bánh Xe Đạp đợt 1 và 2 mất nan ở cỡ 38 px.
    Đợt 4 nan to, vành cam gỉ, lốp tối, cong vênh, gãy một nan.
  - Nón Lá Thủng lấy đợt 3 vì thấy rõ lỗ thủng và vành.
  - Cá Lòng Tong lấy đợt 2 (bạc trơn, mắt to) để khác Cá Linh (đuôi đỏ vàng).
- Bản GUI: `pixelize` về (rộng - 2) px với bảng màu chung, thêm viền 1 px `#2A1A14`, nên PNG ra đúng cỡ mục 2.4 (42, 48, 48, 34, 44, 60, 58, 62, 38, 38).
  - Bản x4 là `upscale` NEAREST.
  - Bản bóng là hình bóng một màu `#16262C` (alpha 235, giống 19 file cũ).
- Bản mềm trong cảnh: khai báo cả 10 con trong `CA` của `src/nhan_vat_manh.py`.
  - Rộng trên nền 40, 46, 46, 40, 42, 56, 54, 96, 40, 40 px theo thứ tự bảng mục 2.4.
  - Cá Hô Khổng Lồ to hẳn 96 px cho vui.
- Atlas đóng lại từ mọi file trong `x1`: 29 khung (19 cũ và 10 mới).
  - Tên khung của con cũ giữ nguyên.
  - Điểm ảnh của con cũ trong atlas khớp từng pixel với `x1` cũ.

### 1.2 NPC Ông Ba (đúng id trong kế hoạch)

- `toc-ong-ba`: tóc ngắn nhuộm bạc 3 tông, kèm râu bạc vẽ bằng code.
  - Tóc dùng chung mặt nạ với `toc-ngan` nên mọi nón đều cắt tóc đúng.
  - Râu nằm trong ô tóc nên đè lên lớp mặt.
  - Râu gồm dải ôm hàm và chòm râu dê, mép trên nằm dưới miệng nên không che miệng (đã xem bình thường, vui, ngạc nhiên).
  - Hướng lên không thấy râu.
- `ao-ba-ba-nau`: áo bà ba nâu vẽ bằng code như `ao_dai`.
  - Cổ áo bao lỗ cổ, tay dài có bo, hàng 5 khuy ở phía trước, lưng có đường may giữa.
  - Gấu áo cong, phủ lên phần trên của quần.
  - Áo không che ô nào và không ẩn ảnh nền, nên mặc chung với quần đùi vẫn đúng.
- `quan-dai-den`: quần dài đen than, không đen tuyền, tới trên mắt cá.
  - Phần hông theo đúng dáng quần đùi gốc, hai ống phủ chân.
  - Dép vẽ sau nên đè lên gấu quần.
- Dùng lại `dep-lao-xanh` và `non-la`.
- Ba món có đủ 3 hướng.
  - Đã thử 7 tư thế x 4 hướng (phải là lật trái), mặc cho nam và nữ.
  - Đã trộn với `ao-ba-lo-trang`, `quan-dui-xanh`, `ao-dai-do`, `do-nguoi-nhen`, `mu-nguoi-nhen`, `khan-dong-do`, `mu-tai-beo`.
- Thêm `bo_gai_lung`: bỏ cái gai mảnh (nét viền tay sót lại) ở lưng hướng nghiêng.
  - Gai lộ rõ trên áo nâu lúc thân nhún lên.
  - Thay đổi này áp cho mọi nhân vật, chỉ vài pixel ở lưng hướng trái.

## 2. File nào

Sheet AI trong `02-asset-goc/` (ô đếm từ trái sang phải, từ trên xuống):

| Sheet | Lưới | Ô dùng |
| --- | --- | --- |
| `sheet-sinh-vat-1.webp` | 2x5 | 4 Cá Linh, 5 Cá Tra |
| `sheet-sinh-vat-2.webp` | 2x4 | 0 Cá Lòng Tong, 2 Cá Sặc Rằn, 4 Tôm Càng Xanh, 7 Lục Bình |
| `sheet-sinh-vat-3.webp` | 2x2 | 0 Cá Lia Thia, 2 Cá Hô, 3 Nón Lá Thủng |
| `sheet-sinh-vat-4.webp` | 2x2 | 1 Bánh Xe Đạp |

Các ô không dùng được giữ nguyên trong sheet để biết đã thử gì.

Mã:

- `src/xu_ly_sprite.py`: thêm `SHEET`, `SINH_VAT_MOI` (sheet, ô, cỡ x1 của từng con), `tach_sheet`, `xuat_sinh_vat`, `dong_atlas`.
  - Chạy `python src/xu_ly_sprite.py` để ghi x1, x4, bóng của 10 con rồi đóng lại atlas.
- `src/nhan_vat_manh.py`: `CA` đổi thành `(sheet, ô, rộng, tên, cm nhỏ, cm lớn)` và có đủ 16 mục.
  - `DO_VE` thêm 3 món Ông Ba, cùng các hàm `toc_ong_ba`, `ve_rau`, `hinh_rau`, `nhuom_bac`, `ao_ba_ba`, `quan_dai_den`, `bo_gai_lung`.
  - `tuDo` trong `rig.json` giờ sinh từ `DO_VE` cho mọi ô.
  - Chạy `python src/nhan_vat_manh.py` để xuất lại rig.
- `src/dot_bien.py`: không đổi.
  - `all_variants` chạy được trên 10 sprite mới.

Ảnh xuất:

- `03-asset-xu-ly/x1/`, `x4/`, `bong/`: thêm 10 file mỗi thư mục.
- `03-asset-xu-ly/atlas.png`, `atlas.json`: 29 khung.
- `03-asset-xu-ly/nhan-vat/manh/`: `ca/` thêm 10 ảnh mềm, `do/toc`, `do/ao`, `do/quan` thêm mảnh của ba món, `rig.json` có 16 mục `ca` và ba id mới.
- `04-man-hinh/23-sinh-vat-moi.png`: bảng có nhãn gồm 5 con cũ và 10 con mới.
  - Mỗi hàng có x1 đúng cỡ, x4, bóng, bản mềm phóng x2 trên nền.
  - Cuối bảng có 16 cá giơ trên đầu cạnh người cao 100 px.
- `04-man-hinh/23-npc-ong-ba.png`: Ông Ba đứng 4 hướng (đội nón, bỏ nón) cạnh nam và nữ thường.
  - Có hàng nữ mặc áo, quần Ông Ba, 7 tư thế x 4 hướng, và ảnh soi phóng to x6.

## 3. Đã kiểm tra

- Mười file x1: đúng chiều rộng theo mục 2.4, mọi màu nằm trong bảng màu chung, alpha chỉ 0 hoặc 255.
  - Mỗi x4 bằng `upscale` của x1, mỗi bóng chỉ có `#16262C` alpha 235, mỗi khung atlas bằng x1.
  - Mười chín khung cũ trong atlas bằng đúng x1 cũ.
- Bản mềm: độ sáng điểm ảnh ở phân vị 1% của 10 con mới từ 61 đến 77, của con cũ từ 56 đến 67, nên không đen tuyền.
- Trang `16-nhan-vat-ghep-manh.html` (server tĩnh của main, không dừng): ba món hiện trong tủ đồ và mặc được.
  - Đã xoay cả bốn hướng và chạy một vòng quăng cần, chờ, cá cắn, giật, kéo.
  - Không lỗi JS, không dòng nào trong console.
- Trang thử riêng (tạm, đã xoá) dựng 28 ô = 7 tư thế x 4 hướng bằng đúng `rig-nhan-vat.js`, chụp ở DPR 1, soi phóng x3 đến x14.
  - Không thấy vệt sáng chỗ giáp tay và thân, không khe khớp, không đồ xuyên chân, gấu quần không lộ da.
- Trang `21-gui-xem-truoc.html` nạp rig mới không lỗi, nhưng lần kiểm tra này chỉ tải trang, chưa câu thử (xem mục 6).

## 4. Chỗ còn yếu

- Cá Lia Thia ở x1: bảng màu chung thiếu xanh dương nên đầu xanh bị ép thành xanh ngọc có chấm hồng.
  - Mặt vẫn đọc được nhưng kém rõ hơn bản mềm.
- Tôm Càng Xanh ở x1: hai càng xanh dương bị ép sang xanh tím.
- Bánh Xe Đạp Cong và Cá Lòng Tong: ở cỡ 38 và 42 px chỉ còn thấy hình dáng, nan xe và chấm cam ở đuôi mờ đi.
- Nón Lá Thủng ở 34 px: lỗ thủng nhỏ, đọc ra nón lá nhờ hình nón.
- Cá Hô: mí mắt nặng nên nhìn nghiêm hơn "mắt hiền như ông cụ" trong mô tả.
  - Vẫn oai và khác Cá Chép.
- Bản x1 của 19 file cũ không được xuất lại.
  - Chạy lại các bước trên `sheet-ca-rac.webp` hiện tại cho dáng (alpha) khớp hoàn toàn với 12 con cá, rác cũ, nhưng lệch màu ở 2 đến 27% điểm ảnh.
  - Chưa rõ nguyên nhân (đoán: sheet hoặc bảng màu đã đổi sau lần xuất cũ).
  - Vì vậy script chỉ ghi 10 con mới.
- Toạ độ khung của 19 con cũ trong `atlas.json` đổi vì đóng lại theo chiều cao.
  - Tên khung giữ nguyên.
  - Chỉ `index.html` hiển thị ảnh atlas, không có mã nào đọc toạ độ.
- Ông Ba: tóc dùng chung mặt nạ với tóc ngắn nên khá rậm, chưa "ngắn gọn" như một ông lão thật.
  - Không có lông mày bạc.
  - Râu chỉ thấy ở hướng xuống và nghiêng.
  - Chân nhân vật ngắn nên ống quần dài chỉ cao khoảng 8 px trên nền.
- Quần "đen" là xám than tím `(70, 64, 74)` theo luật không dùng đen tuyền.

## 5. Việc cho main

- Ba id mới (`toc-ong-ba`, `ao-ba-ba-nau`, `quan-dai-den`) tự hiện trong tủ đồ ở màn 21 và trang 16 vì `tuDo` sinh từ rig.
  - Ở màn 21 chúng hiện khoá, giá 0 xu, cho tới khi thêm vào `GIA_DO` hoặc `KHONG_PHAT_HANH` trong `gui-xem-truoc-man.js`.
- Ba mươi sinh vật (đợt 1 và 2) chưa có trong dữ liệu GUI.
  - Cần thêm vào `LOAI` và `CO_X1`; độ hiếm, map, giá, hành vi, meme đã có sẵn trong `src/man-hinh/sinh-vat-moi.js`.
- Muốn có ảnh đột biến cho con mới thì gọi `dot_bien.all_variants(Image.open(x1))`, chưa xuất file nào.

## 6. Đợt 2: 20 sinh vật mới và trang duyệt (người dùng giao trực tiếp)

- Sinh 5 sheet `sheet-sinh-vat-5.webp` đến `-9.webp` (4 con mỗi sheet), lấy `sheet-ca-rac.webp` và một sheet đợt 1 làm ảnh tham chiếu.
  - Prompt đòi mỗi con một nét nhận diện to để đọc được ở 34-62 px.
  - Nòng nọc quá mảnh ở 36 px nên sinh lại cho tròn gọn (`sheet-sinh-vat-10.webp`, ô 1).
- Hai mươi con khai báo trong `SINH_VAT_MOI` và `CA`, đã xuất x1, x4, bóng, bản mềm; atlas còn 49 khung, khung nào cũng khớp x1.
- Trang duyệt `src/man-hinh/23-sinh-vat-xem.html` vẽ mọi thứ lên một canvas PixiJS ở DPR 1, nút "Xuất PNG" tải đúng canvas đó.
  - Ba kiểu xem: bảng duyệt, cỡ thật x1 và x2, trong cảnh x2.
  - Dữ liệu duyệt (độ hiếm, map, giá, hành vi, meme) ở `src/man-hinh/sinh-vat-moi.js`.
- Ảnh xuất từ trang: `04-man-hinh/23-sinh-vat-dot-2-bang.png`, `23-sinh-vat-x1-tat-ca.png`, `23-sinh-vat-dot-2-canh.png`.
- Lỗi đã sửa: trang 21 bốc cá ngẫu nhiên từ `rig.json`, nên câu trúng con chưa có trong `LOAI` thì lỗi JS (`loai(id).cm` là undefined).
  - Lỗi có từ đợt 1, lần kiểm tra trước bỏ sót.
  - Người dùng duyệt cách chặn: `layCa` và `CA_NPC` trong `gui-xem-truoc.js` chỉ bốc con đã có trong `LOAI`.
  - Đã câu thử 5 lần (có cả con mới) và để người chơi NPC chạy thêm 12 giây: không lỗi JS.
