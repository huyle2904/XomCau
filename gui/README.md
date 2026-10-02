# GUI

Bộ giao diện mịn (không pixel) của game: bảng giấy kem bo tròn, viền nâu mảnh, nút cam, chip tròn, thêm chút chất làng quê.
Code giao diện chạy trong game ở `game/` (`tokens.css`, `gui.css`, `gui-man.css`, `choi.css`, `gui-man.js`, `gui-co.js`); thư mục này giữ icon, ảnh nguồn, lệnh dựng, ảnh duyệt và mẫu thẻ share.

## Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `anh/icon/<tên>.webp` | 25 icon mịn 160x160, nền trong suốt, đủ nét cho icon 52 px CSS ở DPR 3. |
| `nguon/sheet-icon.webp`, `nguon/sheet-icon-2.webp` | Sheet AI icon, 4 cột x 3 hàng mỗi tấm (tên theo thứ tự đọc ở `ICON` trong `lam_icon.py`). |
| `nguon/icon-<tên>.webp` | Icon lẻ vẽ thêm bằng GPT Image 2 cùng kiểu hai sheet (hiện có `icon-tui.webp`, nút Túi trên điện thoại). |
| `cong-cu/lam_icon.py` | Lệnh dựng icon mịn từ ảnh nguồn. |
| `xem/xem-bo-gui.png` | Ảnh chuẩn bộ GUI: hộp thoại, nút, chip, nhãn độ hiếm, HUD máy tính và điện thoại, chữ, icon. |
| `xem/bo-gui.html` | Trang dựng ảnh trên bằng đúng CSS của game. |
| `xem/xem-icon.png` | Bảng xem icon ở cỡ gốc và cỡ 24 px (lệnh dựng icon ghi ra). |
| `the-share/share-the-ca.html`, `the-share/share-loa-phuong.html` | Hai mẫu thẻ share (thẻ cá, tin loa phường), 360x450 px CSS. |
| `the-share/anh/` | Ảnh trong thẻ share (nền bến sông, nhân vật đội nón lá). |
| `the-share/xem/` | Ảnh thẻ share đã xuất 1080x1350. |

## Kiểu dáng

- Gốc là bản xem trước GUI mịn ở commit `c3a3f79`, dựng bằng CSS thuần, không ảnh khung, không `border-image`, không `image-rendering: pixelated` cho GUI.
- Thành phần ở `game/gui.css`:
  - `.bang-giay`: giấy kem 95% đục, viền 2 px `--vien`, bo 12 px, bóng đặc lệch xuống 3 px.
  - `.nut-chinh` (cam), `.nut-phu` (kem), `.nut-xanh`, `.nut-do`: viên thuốc viền 3 px, gờ dưới đặc, cao tối thiểu 44 px.
  - `.chip`, `.chip-thong-tin`, `.nhan-hiem`: viên thuốc nhỏ; `.dem` (vàng) và `.cham-do` (đỏ) là huy hiệu tròn trên nút.
  - `.nut-dong`: nút tròn kem 44 px; `.thanh`: thanh tiến độ bo tròn.
  - `.bong-noi`, `.loi-noi`: bóng nói kem có đuôi.
  - `.ic`: icon mịn, cỡ mặc định 26 px, `.nho` 18 px, `.lon` 40 px.
- Chất làng quê, toàn bằng CSS (vector nên nét ở mọi DPR):
  - Thớ giấy dó: nhiễu `feTurbulence` vẽ bằng SVG trong biến `--tho-giay`, phủ rất nhạt lên bảng giấy và hộp thoại.
  - Thanh tre ngang trên mép mỗi hộp thoại (`--than-tre`, đốt tre mỗi 92 px).
  - Tiêu đề hộp thoại là bảng tên gỗ (`.ruy`, vân gỗ `--van-go`) đóng hai đinh tre.
  - Loa phường là bảng sơn đỏ `--do-loa`.
- Bóng: chỉ bóng đặc lệch xuống (gờ nút, đáy bảng); không kính mờ, không gradient neon, không bảng tối kiểu dashboard, không bóng mờ lan.
- Chữ đè lên cảnh (tên trên đầu, chữ bay, nhãn NPC `.vien-chu`) dùng viền mềm `--vien-mem`: vài lớp bóng mờ 1,5 đến 4 px quanh chữ, vừa đủ đọc, không viền cứng kiểu pixel.
- Sinh vật, vật phẩm trong GUI là ảnh thẻ nét vẽ mịn (mục Ảnh sinh vật, vật phẩm); nhân vật là ảnh ghép từ rig (canvas pixel, `game/choi.js` phóng nguyên lần theo px thiết bị).

## Chữ

- `--font-tieu-de`: Baloo 2 (500 đến 800) cho tiêu đề, tên, số, nút, chip.
- `--font-chu`: Nunito (600 đến 900) cho chữ thường, mô tả, lời thoại, bảng tin.
- Khai báo trong `game/tokens.css` (nạp Google Fonts bằng `@import`); chữ vẽ trong canvas đọc hai biến này bằng `getComputedStyle`.
- Be Vietnam Pro vẫn được nạp vì trang duyệt sinh vật (`sinh-vat/xem/`) vẽ chữ canvas bằng font này; GUI game không dùng.
- Cách chọn: so sáu font Baloo 2, Mali, Itim, Patrick Hand, Quicksand, Nunito trên HUD và một hộp thoại ở điện thoại 844x390 DPR 3, chữ nhỏ nhất 11 đến 12 px.
  - Baloo 2: tròn, đậm, dấu gọn nằm trong dòng, dễ thương kiểu chibi; hợp tiêu đề, tên, số; nhưng chữ dài đậm đặc khó đọc.
  - Nunito: tròn, thoáng, dấu tiếng Việt tách rõ (ỗ, ữ, ặ, ỡ) ngay ở 11 px; chữ dài dễ đọc nhất.
  - Mali, Quicksand: dễ thương nhưng nét mảnh và rộng, chữ 11 px nhạt, tràn dòng ở bảng hẹp.
  - Itim: dấu sát chữ, khó phân biệt ở cỡ nhỏ.
  - Patrick Hand: hẹp, kiểu viết tay, dấu nhỏ, đọc mệt.
  - Chọn cặp Baloo 2 cho tiêu đề và Nunito cho chữ thường: vừa chibi vừa đọc rõ khi nhỏ.
- Chữ nhỏ nhất trong CSS là 12 px thiết kế (huy hiệu, chữ phụ), ra 11,25 đến 12,9 px CSS trên 4 điện thoại đã đo.

## Icon

- Nguồn là hai sheet AI độ phân giải cao (`nguon/sheet-icon*.webp`) và icon lẻ `nguon/icon-<tên>.webp`.
- Mỗi icon (`cong-cu/lam_icon.py`):
  1. Làm sạch alpha: bỏ hạt bụi alpha thấp, phần thân về đặc 255, mép giữ dải chuyển mịn.
  2. Giữ các mảng liền đủ lớn có tâm nằm trong ô của icon (bỏ hạt lẻ và phần lấn của icon bên cạnh).
  3. Làm mượt mép: tranh nguồn vẽ kiểu khối nên bóng icon và nét viền tối đi bậc thang; làm mờ rồi cắt lại hai mặt nạ đó để bậc thang thành đường cong, màu lấy từ tranh gốc.
  4. Cắt sát, đặt giữa hình vuông có lề 4%, thu về 160x160 bằng Lanczos trên màu nhân alpha (không viền trắng, không viền đen).
- Thêm icon: vẽ bằng GPT Image 2 với một sheet cũ làm ảnh mẫu (cùng kiểu, nền trong suốt, không chữ), lưu `nguon/icon-<tên>.webp`, chạy lại lệnh dựng; trong code dùng `<img class="ic" src="gui/anh/icon/<tên>.webp">` (hàm `ic()` trong `game/gui-man.js`).

## Ảnh sinh vật, vật phẩm

- GUI dùng ảnh thẻ nét cắt thẳng từ ảnh gốc AI, không dùng sprite x1 phóng to (x1 phóng lên thì mờ, vỡ khối).
  - Sinh vật: `sinh-vat/anh/the/<id>.webp`; vật phẩm (cần, skin, bạn đồng hành): `vat-pham/anh/the/<id>.webp`; cạnh dài tới 384 px, nền trong suốt.
  - Mục chưa mở: bóng một màu cùng hình ở `the-bong/<id>.webp`.
  - Dựng bằng `sinh-vat/cong-cu/xuat_the.py`; đường ở `DUONG.sinhVat.the`, `.theBong`, `DUONG.vatPham.the`, `.theBong` (`game/du-lieu.js`).
- Chỗ dùng (hàm `anhThe(id, { chuaMo, lop })` trong `game/gui-man.js`):
  - Thẻ kết quả câu và thẻ khoe (`.the-ca .ca`), báo cá nhỏ góc phải (`.bao-ca`).
  - Giỏ cá: ô lưới và khung chi tiết; Sổ cá: ô lưới, khung chi tiết, bóng mục chưa mở, hàng đột biến.
  - Chợ: bán cá, tab cần câu; Cần câu: khung trưng bày và lưới cần, skin (cần chưa có thì hiện bóng).
  - Hồ sơ: bạn đồng hành; Bản đồ: bóng cá đặc sản của map chưa tới.
  - Thẻ share cá `the-share/share-the-ca.html`.
  - Mồi, vật liệu là icon; trang phục trong chợ và tủ đồ là nhân vật ghép từ rig (canvas), không có ảnh thẻ.
- Cách vẽ (`game/gui.css`, lớp `.anh-the`): ảnh vẽ mịn (không `image-rendering: pixelated`, không phóng nguyên lần), lấp khung cha trừ lề `--le-the`, `object-fit: contain` nên giữ tỉ lệ và căn giữa; ô nhỏ trong lưới để trình duyệt thu nhỏ mịn.
- Đột biến (Sổ cá) không có ảnh riêng: ảnh thẻ của loài tô lại bằng lớp `.db-<đột biến>` (`game/gui-man.css`, bộ lọc màu và quầng sáng) theo hướng màu của bản x1 vẽ sẵn ở `sinh-vat/anh/dot-bien/`.
- Sprite x1 chỉ còn dùng trong cảnh (cá giơ trên đầu lúc câu được, `game/choi.js`), không đụng.

## Cỡ theo thiết bị

- `game/gui-co.js` là nơi duy nhất quyết định cỡ GUI: `datCoGui()` zoom `#gui` (và `#chu-thich`) hệ số k, đặt rộng, cao `#gui` bằng khung nhìn chia k, tự tính lại khi xoay máy, đổi cửa sổ, đổi DPR; mỗi lần đổi phát sự kiện `gui-doi-co`.
- Máy tính: k = min(rộng / 1600, cao / 860) kẹp 0,9 đến 1,3; khung thiết kế thấp hơn 800 hoặc hẹp hơn 1300 thì thêm lớp `gon` (bảng nút hẹp, bỏ nhãn dưới nút, hộp thoại cuộn trong).
- Điện thoại (cạnh ngắn dưới 500 px CSS, hoặc màn chạm cạnh ngắn dưới 600): k = cao / 400 kẹp 0,92 đến 1,08, lớp `dien-thoai` (và `gon`); bố cục ở `game/choi.css`:
  - Trên trái: thẻ người chơi nhỏ (ảnh 44 px, tên, thanh kinh nghiệm), chip map không kèm số người.
  - Trên phải: tiền và nút Túi; 8 nút chức năng nằm trong bảng Túi bật ra (lớp `mo-tui`), chấm đỏ trên Túi khi Sổ cá có loài mới.
  - Giữa trên: loa phường là dải mảnh một dòng; khi loa đang đọc thì ẩn chip hiệu lực loa.
  - Dưới trái: nút chat tròn (điện thoại không có phím Enter); gợi ý tối đa 2 dòng, tự ẩn sau 6 giây; bảng tin mỗi tin một dòng, tự mờ sau 7 giây, ẩn khi gợi ý đang hiện.
  - Dưới phải: nút câu 78 px, nút mồi 50 px; bảng chọn mồi mở bên trái hai nút.
  - Hộp thoại sát mép, bảng tên và thanh tre nhỏ lại, thân hộp cuộn bên trong; lưới trong hộp tự đổi số cột.
- Vùng chạm nhỏ nhất khoảng 40 px CSS (chip nhỏ được nới vùng bấm vô hình).
- Vùng an toàn: game đặt `--an-trai`, `--an-phai`, `--an-tren`, `--an-duoi` trên `:root` (px CSS, mặc định 0); `gui.css` đổi ra px thiết kế `--at`, `--ap`, `--atr`, `--ad` và mọi góc HUD, hộp thoại cộng thêm các biến này.

Số đo (trình duyệt headless giả lập điện thoại: `isMobile`, `hasTouch`, UA iPhone; phần trăm là hợp các khung HUD trên khung nhìn; "đỉnh" là lúc vừa vào, gợi ý và loa đang hiện; "ổn định" là sau 9 giây):

| Cỡ | k | HUD trước | HUD sau, đỉnh | HUD sau, ổn định | Chữ nhỏ nhất (px CSS) |
| --- | --- | --- | --- | --- | --- |
| iPhone SE 667x375 DPR 2 | 0,94 | | 19,9% | 18,2% | 11,25 |
| iPhone 14 844x390 DPR 3 | 0,975 | 23,4% | 17,9% | 15,1% | 11,7 |
| Pro Max 932x430 DPR 3 | 1,075 | | 17,7% | 14,8% | 12,9 |
| Android 915x412 DPR 2,625 | 1,03 | | 17,3% | 14,4% | 12,36 |
| Máy tính 1568x712 DPR 1,25 | 0,9 | 11,9% | 13,5% | 10,4% | 10,8 |
| Máy tính 1920x970 DPR 1,25 | 1,128 | | 14,3% | 11,6% | 13,5 |

Ở cả 6 cỡ đã mở đủ các màn (chào, HUD, Túi, chọn mồi, giỏ cá, cần câu, tủ đồ, sổ cá, chợ Bà Năm, Ông Ba, trang phục, bản đồ, loa phường, hồ sơ, bảng vàng, cài đặt, khoe thẻ cá, khoe tin loa, kết quả câu, xác nhận): không lỗi JS, không phần tử tràn khung nhìn, hộp thoại cuộn bên trong.

## Thẻ share

- 360x450 px CSS, xuất gấp 3 (1080x1350); cùng font, viền mềm, chip viên thuốc, icon mịn với GUI.
- Thẻ cá giống thẻ cá trong game (`.the-ca` ở `game/gui-man.css`): cá là ảnh thẻ nét `sinh-vat/anh/the/<id>.webp` vẽ mịn, vừa vùng 300x196 giữa thẻ; trên điện thoại thẻ trong game nhỏ lại 288x360 và bỏ dòng "Chơi ngay".
- Ảnh trong `the-share/xem/`: mở trang ở khung 360x450 DPR 3 rồi chụp (`?the=kraken`, `?the=bong` cho thẻ cá).

## Dựng lại

- `python gui/cong-cu/lam_icon.py`: dựng lại `gui/anh/icon/*.webp` và `gui/xem/xem-icon.png` từ `gui/nguon/`.
- `gui/xem/xem-bo-gui.png`: mở `http://127.0.0.1:8765/gui/xem/bo-gui.html` ở khung 1600x900 DPR 2 rồi chụp.

## Chỗ còn yếu

- Hai sheet icon gốc vẽ kiểu khối: mép và nét viền đã làm mượt, nhưng mảng tô bên trong vẫn có bậc nhỏ, thấy được khi icon to hơn khoảng 40 px CSS ở DPR 3.
- Font tải từ Google Fonts; mạng chặn `fonts.gstatic.com` thì chữ rơi về font hệ thống (bố cục xê dịch).
- Số đo HUD lấy lúc đứng trên bờ; lúc đang câu, gợi ý đổi theo từng bước nên hiện lại 6 giây sau mỗi bước.
- Ảnh thẻ cạnh dài tối đa 384 px (bằng cỡ ô trong sheet AI gốc): cá trên thẻ kết quả ở điện thoại DPR 3 (240x152 px CSS) và thẻ share xuất 1080x1350 (300x196 px CSS gấp 3) phải phóng khoảng 1,9 đến 2,3 lần nên hơi mềm (mịn, không vỡ khối); muốn nét hơn cần ảnh gốc lớn hơn.
