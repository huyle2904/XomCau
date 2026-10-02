# GUI

Bộ giao diện pixel của game: khung, nút, ô, thanh, ruy băng, bóng nói vẽ bằng code, icon tách từ sheet AI, mẫu thẻ share.
Code giao diện chạy trong game ở `game/` (`gui-pixel.css`, `gui-man.css`, `gui-man.js`); thư mục này giữ ảnh, nguồn, lệnh dựng.

## Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `anh/khung/<tên>.png` | 50 mảnh khung, nút, ô, thanh, huy hiệu, ruy băng, bóng nói, cỡ 1x. |
| `anh/icon/<tên>-12.png`, `-20.png`, `-32.png` | 24 icon, mỗi icon 3 cỡ: 12 đi kèm chữ (chip, dòng), 20 nút HUD và tiêu đề, 32 ô lớn. |
| `nguon/sheet-icon.webp`, `nguon/sheet-icon-2.webp` | Sheet AI icon, 4 cột x 3 hàng mỗi tấm. |
| `cong-cu/gui_kit.py` | Lệnh dựng khung, nút (vẽ bằng code) và icon (pixel hoá từ sheet). |
| `xem/xem-bo-gui.png` | Ảnh chuẩn: bảng xem nhanh toàn bộ khung và icon 32, phóng x3. |
| `the-share/share-the-ca.html`, `the-share/share-loa-phuong.html` | Hai mẫu thẻ share (thẻ cá, tin loa phường). |
| `the-share/anh/` | Ảnh dùng trong thẻ share (nền bến sông, nhân vật đội nón lá, cúp, loa). |
| `the-share/xem/` | Ảnh mẫu thẻ share đã dựng. |

## Bộ khung

- Khung, nút vẽ bằng code vì phải cắt 9 mảnh (CSS `border-image`) nên mép phải đều tuyệt đối từng pixel; ảnh AI không làm được.
- Mọi ảnh ở cỡ 1 pixel nghệ thuật = 1 px ảnh; CSS phóng đúng x2 với `image-rendering: pixelated`.
- Viền ngoài nâu đậm `#2A1A14` như sprite sinh vật, sáng trên trái, tối dưới phải.
- Chất liệu (mỗi chất một dải màu tối tới sáng trong `gui_kit.py`): gỗ, giấy dó, tre khô, dây, vàng, đỏ sơn mài, xanh lá, cam, đá.
- Cắt 9 mảnh theo `SLICE` trong `gui_kit.py` (trên, phải, dưới, trái tính bằng pixel nghệ thuật); CSS dùng `border-width` gấp đôi.
- Nút, chip có 6 màu (`vang`, `xanh`, `do`, `go`, `giay`, `cam`), mỗi màu có bản thường và bản ấn (`-an`).

## Icon

- Icon tách từ sheet AI bằng `extract_sprites`, `pixelize` vừa hộp vuông 12, 20, 32 px (cạnh dài nhất) cộng viền 1 px mỗi bên.
- Màu ép về 96 màu đầu của `cong-cu-chung/bang-mau-chung.npy` (bảng gốc lúc dựng icon), để dựng lại vẫn y nguyên từng pixel.
- Thêm icon: vẽ thêm sheet 4 cột x 3 hàng vào `nguon/`, thêm tên vào `ICON` trong `gui_kit.py`, chạy lại lệnh dựng.

## Chữ

- Chữ GUI là chữ vector vẽ đúng độ phân giải màn, không bitmap: Baloo 2 800 cho tiêu đề, nhãn nút, chip; Nunito 900 cho tên và số; Be Vietnam Pro cho chữ dài (mô tả, lời thoại).
- "Chút pixel" ở viền cứng và bóng đặc lệch xuống bằng `text-shadow` blur 0 với độ lệch nguyên px thiết bị: chữ nhỏ viền 1 px thiết bị, chữ tiêu đề gấp đôi, không blur lan, không gradient.
- Viền và bóng do biến `--tv1`, `--tv1b`, `--tv2b`, `--tv2r`, `--tv4b` (đặt trên `#gui` theo zoom và DPR trong `game/choi.js`); lớp chữ `tx-ruy`, `tx-tieu-de`, `tx-ten`, `tx-so`, `tx-lon`, `tx-logo` ở `game/gui-pixel.css`.
- Chi tiết và số đo: `game/README.md`, mục Chữ.
- Lý do chọn: font pixel có sẵn gần như đều thiếu dấu tiếng Việt; VT323 và Handjet có dấu nhưng đọc kém ở cỡ nhỏ (Ộ, Ặ, Ữ nát).
- Thẻ share (`the-share/*.html`) dùng cùng kiểu chữ vector Baloo 2 và Be Vietnam Pro; không dùng canvas chữ.

## Dựng lại

- `python gui/cong-cu/gui_kit.py`: xoá rồi tạo lại `gui/anh/` (khung, icon) và ghi `gui/xem/xem-bo-gui.png`.

## Chỗ còn yếu

- Icon dùng bảng 96 màu gốc nên không có hồng phấn, xanh dương nối thêm sau này.
- Khung vẽ bằng code: đổi phong cách khung phải sửa hàm vẽ trong `gui_kit.py`, không thay bằng ảnh AI được.
