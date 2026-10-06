# GUI

Bộ giao diện pixel của game: khung, nút, ô, thanh, ruy băng, bóng nói, nút tròn vẽ bằng code; icon pixel gấp đôi số pixel; ảnh thẻ nét cho sinh vật, vật phẩm; mẫu thẻ share.
Code giao diện chạy trong game ở `game/` (`tokens.css`, `gui-pixel.css`, `gui-man.css`, `choi.css`, `gui-man.js`, `gui-co.js`); thư mục này giữ ảnh, nguồn, lệnh dựng, ảnh duyệt và mẫu thẻ share.

## Lấy từ đâu

Người dùng so GUI pixel cũ (commit `ed8b846`) với GUI mịn (commit `37b0512`) từng thứ một rồi chốt: "GUI, HUD,.. nhìn như bản cũ, chỉ có Icon cần làm nét hơn, có thể làm theo kiểu nhiều pixel hơn để nhìn đẹp, sinh vật và bóng sinh vật thì bản mới đã ổn".

| Phần | Lấy từ | Ghi chú |
| --- | --- | --- |
| Bảng HUD, khung hộp thoại, ruy băng tiêu đề, loa phường, nút lớn, chip, nhãn độ hiếm, huy hiệu, nút đóng, ô lưới, thanh, bảng tin, gợi ý, chat, bóng nói | Bản cũ | 50 mảnh `anh/khung/`, CSS ở `game/gui-pixel.css`, `game/gui-man.css`, `game/choi.css` |
| Font, viền chữ cứng, chữ trên cảnh (tên trên đầu, chữ bay, nhãn NPC) | Bản cũ | Lớp `tx-*`, biến `--tv*` |
| Cỡ GUI trên máy tính | Bản cũ | 1 pixel nghệ thuật GUI = n px thiết bị nguyên |
| Nút câu tròn, nút mồi tròn | Bản cũ, nét hơn | Vẽ lại gấp đôi số pixel (`gui_kit.py`, `X_TRON`) |
| Icon | Kiểu bản cũ, nét hơn | `anh/icon-px/`, gấp đôi số pixel (`cong-cu/lam_icon_px.py`); riêng nút HUD, nút điện thoại, chat, xe, mồi, nút câu dùng icon mịn `anh/icon/` (người dùng chốt 2026-10-06, mục Icon) |
| Ảnh sinh vật, vật phẩm, bóng mục chưa mở | Bản mới | Ảnh thẻ nét đặt trong ô, khung pixel cũ |
| HUD và hộp thoại trên điện thoại | Kiểu bản cũ, cỡ và cách gom như bản mới | Nút Túi, loa dải mảnh, tin tự ẩn, nút chat ô gỗ, hộp thoại sát mép |
| Thẻ share | Bản mới | `the-share/` giữ nguyên |
| Cần câu trên tay, dây câu, phao | Bản mới | Vẽ mịn, không thuộc GUI (`game/can-cau.js`, `game/cau-ca.js`) |
| Bắt xoay ngang, toàn màn hình, vùng tai thỏ, chặn cử chỉ | Bản mới | `game/ung-dung/` |

## Yêu cầu người dùng chốt ngày 2026-10-03 (lượt làm tiếp, chưa đổi code)

### Loa phường

- Dải thông báo loa phường luôn hiển thị trên màn hình như phiên bản cũ, không tự thu về chỉ còn nút loa sau vài giây.
- Dải này hiển thị thông báo mới nhất; khi có thông báo mới thì thay nội dung đang hiện.
- Bấm vào phần loa mở danh sách để xem nhiều thông báo hơn.
- Áp dụng cho cả máy tính và điện thoại, giữ kiểu khung pixel đã chốt.
- Nghiệm thu: để yên qua thời gian tự thu cũ thì tin vẫn hiện; tin mới thay tin cũ; bấm loa xem được các tin trước đó.

### Kích thước khung Túi và Sổ cá

- Mỗi loại khung có kích thước ổn định, hợp lý với màn hình đang dùng.
- Không thu nhỏ vì có ít nội dung và không nở lớn vì có nhiều nội dung, kể cả khi đổi tab, lọc danh sách hoặc chọn mục khác.
- Nội dung thiếu thì khung vẫn giữ cỡ; nội dung nhiều thì cuộn hoặc phân trang bên trong khung.
- Kích thước được điều chỉnh theo thiết bị, viewport và vùng an toàn, không theo số vật phẩm hoặc số loài đang hiện.
- Không bắt buộc Túi và Sổ cá có cùng kích thước; mỗi khung giữ cỡ riêng ổn định trên cùng viewport.
- Nghiệm thu: so trạng thái trống, một mục, nhiều mục và đổi tab trên máy tính/điện thoại; khung ngoài không nhảy kích thước theo nội dung.


## Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `anh/khung/<tên>.png` | 50 mảnh khung, nút, ô, thanh, huy hiệu, ruy băng, bóng nói (cỡ 1x, cắt 9 mảnh), nút tròn `nut-cau*.png`, `nut-tron.png`, đế và núm cần đi `de-can.png`, `num-can.png` và 8 mũi tên chỉ đích `mui-ten-<hướng>.png` (cỡ x2). |
| `anh/man-tai/` | Ảnh màn tải và màn chào: `nen.png` (512x288 ô, làng ven sông có khe nứt thủy cung), `logo.png` (logo "Khe Nứt Thủy Cung" 215x113 ô) (`cong-cu/dung_man_tai.py`). |
| `nguon/logo-khe-nut-thuy-cung.png`, `nguon/nen-man-vao.png`, `nguon/icon-ung-dung.webp` | Ảnh gốc GPT Image 2 của logo, nền màn vào game, icon ứng dụng (vòng nước nứt của logo, không chữ). |
| `du-lieu.json` | `meo`: mẹo vui hiện ở màn tải và màn xe buýt; `manTai`: đường và cỡ ô của nền, logo màn tải (script ghi). |
| `anh/icon-px/<tên>-24.png`, `-40.png`, `-64.png` | 57 icon pixel, mỗi icon 3 cỡ hiện x1: 24 đi kèm chữ (chip, dòng), 40 nút HUD, dòng, tiêu đề, 64 ô lớn; 6 icon `bc-*` là biểu cảm khi chơi chung (`choi-chung/README.md`); `noi-nhanh` (nút câu nói nhanh) là icon chat vẽ thêm ba chấm bằng code; `noi-npc` (nút Nói khi đứng gần NPC, thay icon cần câu trên nút câu) là `noi-nhanh` đổi ruột sang vàng bằng code; `moi-dau` là mồi dâu tây của cô Hoa (Đồi Thông Thác Bạc); 5 icon `uong-*` là đồ uống quán nước chú Bảy (trà đá, cà phê sữa đá, nước mía, sinh tố bơ, rau má), vẽ hẳn bằng code; `xe` (nút lên xuống xe, màn xe) từ ảnh xe máy nhìn ngang `nguon/icon-xe-may.webp` (chép từ ảnh xe mềm cũ trước khi xe chuyển sang pixel B); `nha` (nhà lá), `trang-tri` (bình sen), `tv` (tivi râu ăng-ten) của nhà riêng vẽ hẳn bằng code (`VE_NHA`). |
| `anh/icon/<tên>.webp` | 30 icon mịn 160 px (`cong-cu/lam_icon.py`): game dùng các tên trong `ICON_MIN` của `game/du-lieu.js` (mục Icon); thẻ share tin loa và bảng so icon cũng dùng. |
| `nguon/sheet-icon.webp`, `nguon/sheet-icon-2.webp` | Sheet AI icon, 4 cột x 3 hàng mỗi tấm. |
| `nguon/sheet-icon-min.webp` | Sheet 16 icon mịn (4 x 4, nền trắng) cho các icon game dùng bản mịn, sinh bằng GPT Image 2 (2026-10-06) với `sheet-icon.webp`, `sheet-icon-2.webp` làm ảnh mẫu: cùng hình, bảng màu ấm, viền nâu than dày, 3 tông sáng trên trái, nhưng nét cong mịn thay cho nét khối. |
| `nguon/sheet-bieu-cam.webp` | Sheet 6 biểu cảm (3 cột x 2 hàng: vẫy tay, cười, tim, wow, buồn, khoe cá), sinh bằng GPT Image với `sheet-icon.webp` và ảnh nhân vật chuẩn làm ảnh mẫu; ô vẫy tay ghép từ một ảnh AI riêng (bàn tay). |
| `nguon/icon-<tên>.webp` | Icon lẻ vẽ thêm cùng kiểu, nền trong suốt (`icon-tui.webp`: nút Túi trên điện thoại; `icon-viec.webp`: giấy dó ghi việc có dấu tick, nút Việc và khung theo dõi việc; `icon-moi-dau.webp`: hai trái dâu tây, mồi dâu), sinh bằng GPT Image với `sheet-icon-2.webp` làm ảnh mẫu, nền trắng tách bằng tô loang từ mép ảnh; `icon-xe-may.webp`: xe máy mềm nhìn ngang cho icon `xe`. |
| `cong-cu/gui_kit.py` | Lệnh dựng khung, nút, nút tròn (vẽ bằng code). |
| `cong-cu/lam_icon_px.py` | Lệnh dựng icon pixel từ ảnh nguồn. |
| `cong-cu/lam_icon.py` | Lệnh dựng icon mịn `anh/icon/*.webp` (từ các sheet AI, `sheet-icon-min.webp` ghi đè tên trùng; `icon-tui.webp`; `noi-npc` vẽ thêm trên `chat`). |
| `cong-cu/dung_icon_ung_dung.py` | Lệnh dựng favicon và icon ứng dụng `game/ung-dung/icon-*.png` từ `nguon/icon-ung-dung.webp`. |
| `cong-cu/dung_man_tai.py` | Lệnh dựng nền, logo màn tải và ghi `manTai` vào `du-lieu.json`; hàm tách nền trắng theo vùng liên thông từ mép, bắt lưới ảnh GPT dùng chung với `dung_icon_ung_dung.py`. |
| `xem/xem-bo-gui.png` | Bảng xem nhanh mọi mảnh khung, nút (`gui_kit.py` ghi ra). |
| `xem/bo-gui.html` | Trang xem bộ GUI ghép bằng đúng CSS của game (hộp thoại, nút, chip, nhãn, HUD, chữ, icon). |
| `xem/xem-icon-px.png` | Bảng so icon cũ 20 px x2, icon pixel mới 40 px x1, icon mịn (`lam_icon_px.py` ghi ra). |
| `xem/xem-icon.png` | Bảng xem icon mịn (`lam_icon.py` ghi ra). |
| `the-share/share-the-ca.html`, `the-share/share-loa-phuong.html` | Hai trang mẫu thẻ share (thẻ cá, tin loa phường), 360x450 px CSS, vẽ bằng đúng hàm của game (`game/the-share.js`); thẻ ảnh check-in (chị Thảo) chỉ có trong game vì ảnh là cảnh chụp lúc chơi. |
| `the-share/anh/`, `the-share/xem/` | Ảnh trong thẻ share và ảnh thẻ đã xuất 1080x1350. |

## Bộ khung

- Khung, nút vẽ bằng code vì phải cắt 9 mảnh (CSS `border-image`) nên mép phải đều tuyệt đối từng pixel; ảnh AI không làm được.
- Mảnh cắt 9 ở cỡ 1 pixel nghệ thuật = 1 px ảnh; CSS phóng đúng x2 (1 pixel nghệ thuật = 2 px thiết kế) với `image-rendering: pixelated`.
- Nút tròn (nút câu bốn màu theo bước, nút mồi) vẽ gấp đôi số pixel ở cùng cỡ (`nut_tron(..., t=2)`): viền và vành dày gấp đôi nên dáng như bản cũ, còn mép tròn và các dải màu mịn hơn; CSS hiện x1 (88x94 và 60x64 px thiết kế).
- Cần đi trên màn chạm (`game/can-di.js`, kiểu ở `game/choi.css` `.can-di`): đế `de-can.png` 116x120 là đĩa gỗ nhạt viền nâu than, vành gỗ sáng trên trái, rãnh gỗ tối, lòng lõm (lưỡi liềm tối trên trái), 4 khấc tam giác, gờ gỗ tối dưới (`de_can`); núm `num-can.png` 48x52 là nút tròn sơn mài đỏ vành vàng mỏng (`nut_tron(DO, r=11, vanh=2)`); cả hai gấp đôi số pixel, hiện x1, vị trí làm tròn nguyên px thiết kế; không trong mờ, không bóng lan.
- Viền ngoài nâu đậm `#2A1A14` như sprite sinh vật, sáng trên trái, tối dưới phải.
- Chất liệu (mỗi chất một dải màu tối tới sáng trong `gui_kit.py`): gỗ, giấy dó, tre khô, dây, vàng, đỏ sơn mài, xanh lá, cam, đá.
- Cắt 9 mảnh theo `SLICE` trong `gui_kit.py` (trên, phải, dưới, trái tính bằng pixel nghệ thuật); CSS dùng `border-width` gấp đôi.
- Nút, chip có 6 màu (`vang`, `xanh`, `do`, `go`, `giay`, `cam`), mỗi màu có bản thường và bản ấn (`-an`).
- Vai của từng khung: gỗ dày (bảng bên tủ đồ), gỗ mỏng (thẻ người chơi, bảng nút, báo cá, chọn mồi, bảng Túi, khung theo dõi việc), tre buộc dây (hộp thoại), giấy dó (ô, dòng, ô nhập, dòng việc), vàng (thứ đang chọn, dòng việc chờ nhận thưởng), gỗ tối trong mờ (bảng tin, gợi ý, chú thích, ô tiền, nhãn trên cảnh), sơn mài đỏ (loa phường), ô gỗ có gờ (nút HUD, ảnh đại diện, nút Túi, nút chat điện thoại, nút loa).
- Mũi tên chỉ đích (chuỗi người mới): vàng viền nâu than, thân rộng 5, đầu rộng 13, dài 16 pixel nghệ thuật, vẽ gấp đôi số pixel như nút tròn; 8 hướng là đa giác xoay bội 45 độ rồi raster theo tâm ô (không xoay ảnh nên không nhoè), bóng tính sau khi xoay nên hướng nào cũng sáng trên trái (`mui_ten` trong `gui_kit.py`).
  Game hiện mỗi pixel ảnh bằng round(k x DPR) px thiết bị, vị trí làm tròn về px thiết bị (`game/choi.js` `veMuiTen`); nhấp nhô theo nguyên pixel ảnh.
- Nút, thẻ cần bấm theo bước người mới (`.goi-bam`): viền vàng `#ffe08a` 3 px nhấp nháy theo nhịp (đổi màu cứng, không mờ, không phát sáng lan).
- Màn Tài khoản (`game/tai-khoan.js`, kiểu ở `game/choi-chung.css` `.tai-khoan`): ba ô nhập khung giấy dó như ô tên ở màn chào (nhãn in hoa nhỏ màu gỗ đậm phía trên: Tên đăng nhập, Mật khẩu, Nhập lại mật khẩu), nút chính vàng "Đăng ký và giữ tiến trình" hoặc "Đăng nhập", chip đổi chế độ, chip "Đăng xuất" khi đã đăng nhập, dòng lỗi đỏ dưới ô nhập; không email, không link thư.
- Cổng vào (màn chào, `game/gui-man.js` `veChao`, kiểu ở `game/gui-man.css` mục màn chào và `game/choi.css` cho `gon`, `dien-thoai`): logo ảnh pixel "Khe Nứt Thủy Cung" (`anh/man-tai/logo.png`, `data-k` 1,6, khung thấp 0,7) và dòng phụ "câu cá chill, đôi khi dính... Thủy Cung" trên hộp tre có ruy băng tiêu đề "Vào xóm câu", "Đăng ký" hoặc "Tạo nhân vật"; nền là ảnh màn tải giữ lại (tối 20%), mở lại sau khi vào game thì cảnh map tối 50%.
  Trang đầu hai cột, "Chơi ngay" là hành động nổi bật nhất: cột trái (đứng trước, gờ giấy bên phải) có lời mời, nút cam to "Chơi ngay" (cao 58 px thiết kế, chữ 23 px), một dòng "Chơi khách, đăng ký giữ tiến trình sau cũng được." và chip "Đăng ký tài khoản"; cột phải là ô nhập giấy dó, dòng lỗi đỏ, nút giấy "Đăng nhập".
  Trang đăng ký giữ hai cột cũ: ô nhập, nút cam "Đăng ký" bên trái; cột phải nút giấy "Quay lại".
  Tạo nhân vật như màn chào cũ (ô tên, hai ô gỗ Nam/Nữ, nút cam "Vào xóm câu"), chân hộp một dòng ghi chú và chip "Quay lại đăng nhập" khi là khách.
  Nút chip "Toàn màn hình" nhỏ ở góc trên phải, không nằm trong hộp; bỏ chip map, số người, ghi chú tóc của màn chào cũ.
  Dưới hộp một dòng chữ sáng dịu viền cứng 14 px thiết kế (`.ban-thu`): "Bản thử nghiệm: tiến trình có thể bị đặt lại khi game cập nhật."; khung thấp (`gon`, điện thoại ngang) hết chỗ dưới hộp nên dòng này lên góc trên trái, đối xứng nút "Toàn màn hình".
- Màn tải (`#dang-tai`, `game/man-tai.js`, kiểu ở `game/choi.css`): ảnh `anh/man-tai/nen.png` (ảnh GPT Image 2 `nguon/nen-man-vao.png`, khối khoảng 3,27 px, bắt về lưới 512x288 ô bằng `pixel_luoi.py` của `nhan-vat/cong-cu`, bảng màu riêng 256 màu, khoảng 105 KB) phóng nguyên lần phủ kín màn dưới lớp tối 20%; khe nứt nằm giữa dưới nên màn điện thoại (cắt hai mép trên dưới) vẫn thấy.
  Logo ảnh `anh/man-tai/logo.png` (ảnh GPT `nguon/logo-khe-nut-thuy-cung.png`, tách nền theo vùng trắng liên thông từ mép, khối 6,6 px, bảng 64 màu, 215x113 ô) mỗi ô 2,5 px thiết kế làm tròn về nguyên px thiết bị (khung thấp 1), dòng phụ khung tối, chữ "Đang vào xóm câu..." và phần trăm viền cứng, thanh `.thanh` vàng rộng 560 (điện thoại 460) px thiết kế, bề rộng phần vàng theo bội 4 px thiết kế; mẹo khung tối đổi mỗi 4,5 giây (`meo` của `du-lieu.json`, cũng là mẹo màn xe buýt).
- Chip HUD "Chơi chung · N người" (`#chip-mang`, cạnh chip map) thay chip phòng cũ: xám khi "Ngoại tuyến", không có số phòng.

## Icon

- Kiểu bản cũ (cùng sheet AI, cùng `pixelize` về bảng màu chung, viền nâu than) nhưng gấp đôi số pixel: icon 24, 40, 64 px hiện x1 ở chỗ icon cũ 12, 20, 32 px hiện x2, nên cùng cỡ trên màn mà nét, rõ hơn.
- Dựng bằng `cong-cu/lam_icon_px.py` (chi tiết các bước ở đầu file).
- Trong game: `anhIcon(tên, cỡ)` (`game/du-lieu.js`, mặc định cỡ 24) ghi `<img class="px" src="gui/anh/icon-px/<tên>-<cỡ>.png" data-icon="<tên>" data-co="<cỡ>">`, hoặc bản mịn khi tên nằm trong `ICON_MIN` (dưới đây).
- `khopPixel` (`game/choi.js`) chọn ảnh 24, 40 hay 64 và hệ số nguyên m sao cho cỡ x m px thiết bị gần nhất với cỡ mong muốn (gần bằng nhau thì lấy ảnh nhiều pixel hơn): mỗi pixel GUI 2 px thiết bị thì icon 40 x1; 3 px (1920x970 DPR 1,25) thì icon 64 x1 thay cho icon 40 (40 x1 hay x2 đều lệch 33%); 6 px (điện thoại DPR 3) thì icon 40 x3.
- Icon trên nền CSS (sao cấp độ) hiện đúng 1 px ảnh = 1 px thiết kế.
- Icon mịn (người dùng chốt 2026-10-06: icon pixel nhìn mờ ở các nút này, vẽ lại bằng GPT Image cho đẹp hơn mà cùng kiểu): 8 nút chức năng (Giỏ cá, Cần câu, Tủ đồ, Sổ cá, Chợ cá, Bản đồ, Việc, Cài đặt), 3 nút vuông điện thoại (Bản đồ, Nhiệm vụ, Thông tin), chat, xe, mồi (`moi-*`) và icon trên nút câu (`can-cau`, `noi-npc` khi đứng gần NPC); nguồn `nguon/sheet-icon-min.webp`.
  Tên icon nằm trong `ICON_MIN` của `game/du-lieu.js` thì mọi chỗ trong game dùng bản mịn `anh/icon/<tên>.webp` (cả tiêu đề hộp thoại, chip, dòng mồi), để một icon không có hai kiểu.
  `anhIcon` ghi `<img class="px min">` có sẵn `width`, `height`; `khopPixel` đặt đúng cỡ `data-co` px thiết kế, ảnh 160 px thu mịn (`img.px.min { image-rendering: auto }` ở `game/gui-pixel.css`), không chọn cỡ ảnh, không phóng nguyên lần.
  Nút câu: khung là nền của `.nut-cau` (pixelated), icon là lớp `::before` riêng lấy ảnh từ biến `--icon-nut` (mặc định `can-cau` mịn; `#nut.noi` là `noi-npc`; nút Trang trí, TV trong nhà giữ icon pixel và đặt `::before` pixelated, `game/nha.css`).
  Thêm hay bớt icon mịn: sửa `ICON_MIN`; icon chưa có bản mịn thì vẽ bằng GPT Image với `nguon/sheet-icon-min.webp` làm ảnh mẫu (nền trắng phẳng), thêm tấm vào `TAM` và `NEN_TRANG` của `cong-cu/lam_icon.py` (khe kín nhìn xuyên qua: thêm tên vào `LO_TRONG`) rồi chạy lại.
- Thêm icon: vẽ cùng kiểu với `nguon/sheet-icon.webp` làm ảnh mẫu, lưu vào `nguon/`, thêm tên vào `lam_icon_px.py`, chạy lại; icon chỉ khác icon có sẵn một chi tiết nhỏ thì vẽ bằng code trên icon đó (`PHAI_SINH` của `lam_icon_px.py`, như `noi-nhanh`).
- Đồ uống (`uong-<id>`) vẽ hẳn bằng code trên lưới 32 ô rồi qua cùng bước dựng 3 cỡ (`DO_UONG`, `ve_do_uong` của `lam_icon_px.py`): ly nhựa trong viền nâu than, nước 2-3 tông theo từng món, đá viên, ống hút; sinh ảnh AI lúc làm bị lỗi nên không có ảnh nguồn, thêm món thì thêm một dòng màu vào `DO_UONG`.
- Nhà riêng (`nha`, `trang-tri`, `tv`; nút Nhà, nút Trang trí, thẻ Nhà của cô Út, mục TV) vẽ hẳn bằng code ở 400 px cùng cách đồ uống (`VE_NHA`): viền nâu than, mảng 3 tông sáng trên trái, màu mốc mái rơm, gỗ, nước của `AGENTS.md`.
- Nút Trang trí trong nhà là nút câu `nut-cau.png` với icon `trang-tri` (đang trang trí thì nền `nut-cau-cho.png`, lún xuống); nút Nhà là nút tròn `nut-tron.png` ở chỗ nút mồi (`game/nha.css`).

## Ảnh sinh vật, vật phẩm

- Giữ của bản mới: GUI dùng ảnh thẻ nét cắt thẳng từ ảnh gốc AI, không dùng sprite x1 phóng to.
  - Sinh vật: `sinh-vat/anh/the/<id>.webp`; vật phẩm (cần, skin): `vat-pham/anh/the/<id>.webp`; cạnh dài tới 384 px, nền trong suốt. Xe, thú cưng: khung pixel B phóng nguyên lần (`vat-pham/cong-cu/dung_xe.py`, `dung_thu_cung.py`).
  - Mục chưa mở: bóng một màu cùng hình ở `the-bong/<id>.webp`.
  - Dựng bằng `sinh-vat/cong-cu/xuat_the.py`; đường ở `DUONG.sinhVat.the`, `.theBong`, `DUONG.vatPham.the`, `.theBong` (`game/du-lieu.js`).
- Đặt trong ô, khung pixel bản cũ: ô lưới `.o-vat .anh`, khung độ hiếm `.khung-hiem`, ô nhỏ `.khung-nho`, báo cá `.bao-ca .khung-anh`, khung cần `.khung-can`, thẻ cá `.the-ca .ca`, ô đột biến `.o-db`, thẻ vùng bản đồ.
- Lớp `.anh-the` (`game/gui-pixel.css`): ảnh lấp khung cha trừ lề `--le-the`, `object-fit: contain`, thu mịn (không pixelated).
- Đột biến (Sổ cá) là ảnh thẻ của loài tô lại bằng lớp `.db-<đột biến>` (`game/gui-man.css`).

## Chữ

- Chữ vector vẽ đúng độ phân giải màn, không bitmap: Baloo 2 800 cho tiêu đề, nhãn nút, chip; Nunito 900 cho tên và số; Be Vietnam Pro cho chữ dài (mô tả, lời thoại).
- "Chút pixel" ở viền cứng và bóng đặc lệch xuống bằng `text-shadow` blur 0 với độ lệch nguyên px thiết bị: chữ nhỏ viền 1 px thiết bị (một nửa pixel GUI khi pixel GUI từ 4 px thiết bị trở lên), tiêu đề gấp đôi, logo gấp bốn.
- Biến `--tv1`, `--tv1b`, `--tv2b`, `--tv2r`, `--tv4b` do `game/gui-co.js` đặt trên `#gui` theo zoom và DPR; lớp chữ `tx-ruy`, `tx-tieu-de`, `tx-ten`, `tx-so`, `tx-vang`, `tx-lon` ở `game/gui-pixel.css`; `.vien-chu` cho nhãn nút HUD, nhãn NPC.
- Font khai báo ở `game/tokens.css`: trong game `--font-chu` là Be Vietnam Pro (gán trên `#gui`, `#chu-thich`, `#dang-tai`); thẻ share và trang xem giữ Nunito như bản mới.
- Font nằm tại chỗ ở `gui/font/` (`font.css` cùng 21 file woff2 subset latin, latin-ext, vietnamese, khoảng 390 KB), `game/tokens.css` `@import` file này; dựng lại bằng `python gui/cong-cu/tai_font.py` (tải từ Google Fonts) khi đổi họ font hay độ đậm. Trước đây `@import` thẳng Google Fonts chặn cả script game khi mạng tới Google chậm.
- Lý do không dùng font pixel: font pixel có sẵn gần như đều thiếu dấu tiếng Việt; VT323 và Handjet có dấu nhưng đọc kém ở cỡ nhỏ.

## Cỡ theo thiết bị

- `game/gui-co.js` là nơi duy nhất quyết định cỡ GUI: zoom `#gui` (và `#chu-thich`) hệ số k = n / (2 x DPR), mỗi pixel nghệ thuật GUI là n px thiết bị nguyên; tự tính lại khi xoay máy, đổi cửa sổ, đổi DPR; mỗi lần đổi phát sự kiện `gui-doi-co`.
- Máy tính (như bản cũ): n = round(2 x DPR x s), s = min(rộng / 1600, cao / 860), không nhỏ hơn 0,6; khung thiết kế thấp hơn 800 hoặc hẹp hơn 1300 thì thêm lớp `gon` (bảng nút hẹp, bỏ nhãn dưới nút, hộp thoại cuộn trong).
- Điện thoại (cạnh ngắn dưới 500 px CSS, hoặc màn chạm cạnh ngắn dưới 600): n là số nguyên gần nhất với 2 x DPR x (cao / 400, kẹp 0,92 đến 1,08), nên cỡ gần bản mới mà khung vẫn phóng nguyên lần (ví dụ 844x390 DPR 3: n = 6, k = 1); lớp `dien-thoai` (và `gon`); bố cục ở `game/choi.css`:
  - Nút không chữ (ô gỗ chat, biểu cảm, nói nhanh, Túi, nút câu, mồi, xe, ô ảnh đại diện) thu `scale: --z-nut` = (n - 1) / n (`gui-co.js` đặt, `choi.css` dùng): mỗi pixel nghệ thuật n - 1 px thiết bị (DPR 3: 5, DPR 2: 3), vẫn nguyên; gốc thu ở góc neo, các nút xếp chồng tính chỗ theo `--z-nut`; icon trong đó khớp lại theo hệ số này (`NUT_Z`, `datIcon` của `game/choi.js`). Không dùng `zoom` vì Chrome làm tròn bề dày viền 9 mảnh dưới zoom lẻ nên lệch 1 px.
  - Trên trái (người dùng chốt 2026-10-05, `game/hud-dt.js`): chỉ thẻ người chơi gỗ mỏng rộng 150 (ô ảnh gỗ, tên chữ 14, thanh kinh nghiệm không số) và ngay dưới là hàng 3 nút vuông ô gỗ 48x48 vừa khít bề ngang thẻ: Bản đồ (màn Bản đồ), Nhiệm vụ (màn Việc, chấm đỏ theo `#cham-viec`), Thông tin (icon `thong-tin`, vẽ bằng `ve_thong_tin` của `cong-cu/lam_icon_px.py`).
    Hàng chip, khung theo dõi việc, ly đồ uống ẩn trên điện thoại; bảng Thông tin (`.bang-thong-tin`, giấy dó) liệt kê mỗi chip đang hiện (sự kiện, con nước, Trời đổi, lễ, bạn bè, câu cùng bạn) và mỗi ly: icon, chữ của chip với đếm ngược, một câu giải thích (lấy từ `choi-chung/du-lieu.json`), bấm dòng là bấm chip gốc; lúc Nước xoáy đang có, viền nút Thông tin đổi cứng gỗ, vàng.
  - Trên phải: nút Túi (ô gỗ); 8 nút chức năng có nhãn và ô xu nằm trong bảng bật ra (lớp `mo-tui`), chấm đỏ trên Túi khi Sổ cá có loài mới hoặc có thưởng việc chờ nhận.
  - Giữa trên: dải loa luôn hiện tin mới nhất một dòng chữ 12, co theo chữ, rộng tối đa 300; bấm mở danh sách tin.
  - Dưới trái: một nút gom ô gỗ (`#nut-giao-tiep`, icon chat); bấm thì Chat, Biểu cảm, Nói nhanh bung thành hàng bên phải (lớp `#gui.mo-giao-tiep`), chọn một nút hoặc chạm ra ngoài là thu; gợi ý tối đa 2 dòng, tự ẩn sau 6 giây; bảng tin mỗi tin một dòng, tự mờ sau 7 giây, ẩn khi gợi ý đang hiện hoặc hàng giao tiếp đang bung.
  - Dưới trái, khi chạm: cần đi nổi hiện tại chỗ chạm ở nửa trái dưới, nằm dưới các nút HUD, nhấc tay thì ẩn nên không tính vào phần HUD che màn (`game/README.md` mục Phím, chạm).
  - Dưới phải: nút câu, nút mồi; nút xe (cùng nút tròn `nut-tron.png`, icon `xe`, chỉ hiện khi đã có xe, lún xuống khi đang cưỡi) bên trái nút mồi; bảng chọn mồi mở bên trái (đè lên nút xe khi mở). Vùng chạm sau khi thu (844x390): ô gỗ 47x50, mồi 50x53, câu 73x78 px CSS.
    HUD che màn (đo bằng ảnh chụp có và không có `#hud`, bỏ dòng bảng tin, 2026-10-05, xu thử 99.999.999): 844x390 DPR 3 ban đầu 25,8%, sau lượt gom đầu 16,1%, sau HUD gọn 12,3%; 932x430 DPR 3: 20,1%, 13,2%, 10,2%; 667x375 DPR 2: 30,6%, 18,5%, 14,3%.
  - Hộp thoại sát mép, ruy băng đè lên thanh tre, thân hộp cuộn bên trong; lưới trong hộp tự đổi số cột.
  - Tủ đồ (bảng bên `#bang-ben`, rộng tới 560): ảnh xem nhân vật nhỏ (117x126) đứng cột trái cạnh danh sách, 8 nút hướng xếp 4 x 2 dưới ảnh; cột phải là hàng thẻ (Tóc, Áo...) và lưới 3 cột ô đồ 54 px có tên, thấy trọn ít nhất hai hàng; ảnh nhân vật trong ô vẽ 2/3 cỡ (`data-k-hien`) cho sắc nét ở cỡ nhỏ.
  - Cửa hàng mọi quầy (Ông Ba, anh Tuấn, cô Mai, chị Hai, bé Na, cô Út) và Bản đồ: ô hàng nằm ngang (ảnh 64 bên trái, bên phải là tên, loại và nút giá cao 40), ảnh thẻ Bản đồ thấp 64 px, nên nút chính (Mua, Bán hết, Đi nhanh tới) thấy ngay ở 844x390 không cần cuộn.
  - Chế độ tập trung (`#gui.tap-trung`: đang hướng dẫn, mở hộp thoại, bảng bên hay bảng Trang trí): bảng Thi câu thu thành chip (bấm để mở). Lúc mở bảng (`#gui.mo-bang`) bóng nói NPC động ẩn và trên điện thoại loa thu một dòng ngắn rộng tối đa 220; lúc hướng dẫn bóng nói NPC động và loa vẫn hiện trọn.
  - Chữ theo thiết bị chạm: lời NPC có biến `{nutXe}` (`npc/du-lieu.json`) thành "nút xe trên màn hình" hay "phím X"; showroom xe, lời mua xe cũng vậy; không còn nhắc Space, X, WASD trên màn chạm.
- Khung pixel không co giãn lẻ: trên điện thoại đổi chỗ, đổi cỡ hộp, đổi cỡ chữ, nút không chữ thu n - 1 px thiết bị mỗi pixel; chữ nhỏ nhất khoảng 11 đến 12 px CSS (nhãn "Câu" trên nút câu đã thu khoảng 11 px).
- Vùng chạm nhỏ nhất khoảng 40 px CSS (chip nhỏ được nới vùng bấm vô hình).
- Vùng an toàn: `game/ung-dung/khung-chay.css` đặt `--an-trai`, `--an-phai`, `--an-tren`, `--an-duoi` (px CSS); `gui-pixel.css` đổi ra px thiết kế `--at`, `--ap`, `--atr`, `--ad` và mọi góc HUD, hộp thoại cộng thêm các biến này.

## Thẻ share

- Giữ của bản mới: 360x450 px CSS, xuất gấp 3 (1080x1350); chữ Baloo 2 và Nunito, viền mềm, góc bo.
- Một nguồn vẽ: `game/the-share.js` vẽ thẻ bằng Canvas2D (thẻ cá: tia sáng theo màu bậc, ảnh thẻ cá, tên, chip bậc, cỡ, nơi, câu meme; thẻ tin loa phường: dải LOA PHƯỜNG, tin, cảnh, chip), dùng cho màn Khoe trong game và hai trang mẫu, nên mẫu và ảnh game xuất luôn giống nhau.
- Mọi thẻ có dòng mời "<tên> rủ bạn câu ở <map>" (tên map không ngắt dòng) và mã QR là link `?map=<map>&moi=<tên>` vào đúng map đó (`game/qr.js`, tự sinh, không gọi dịch vụ ngoài); ô QR nền trắng, mỗi ô QR là số nguyên px thật nên mép sắc, camera đọc được.
- Trong game: điện thoại gửi ảnh và link qua Web Share, máy tính tải ảnh và chép link (`game/README.md` mục 6, Khoe và link mời).
- Thẻ cá trong game (`.the-ca`, màn kết quả, sổ cá) là khung pixel cũ, cá là ảnh thẻ nét vừa vùng 300x196 giữa thẻ.
- Ảnh trong `the-share/xem/`: mở trang ở khung 360x450 DPR 3 rồi chụp (`?the=bach-tuoc`, `?the=bong` cho thẻ cá; `share-loa-phuong.html?the=ca` là tin câu được cá); mã QR trong ảnh giải được bằng `cv2.QRCodeDetector`.

## Dựng lại

- `python gui/cong-cu/gui_kit.py`: xoá rồi tạo lại `gui/anh/khung/` và ghi `gui/xem/xem-bo-gui.png` (không đụng icon).
- `python gui/cong-cu/lam_icon_px.py`: dựng lại `gui/anh/icon-px/` và `gui/xem/xem-icon-px.png`.
- `python gui/cong-cu/lam_icon.py`: dựng lại icon mịn `gui/anh/icon/*.webp`.
- `python gui/cong-cu/dung_man_tai.py`: dựng lại `gui/anh/man-tai/` từ `gui/nguon/` (khoảng 1 phút) và mục `manTai` của `gui/du-lieu.json` (giữ `meo`).
- `python gui/cong-cu/dung_icon_ung_dung.py`: dựng lại favicon và icon ứng dụng.

## Chỗ còn yếu

- Bố cục điện thoại kiểu pixel mới dựng lại từ số đo của bản mới, chưa đo lại tỉ lệ HUD che màn và chữ nhỏ nhất trên máy thật.
- Khung pixel trên điện thoại vẫn phóng x2 như máy tính nên dày hơn khung mịn của bản mới (khung tre hộp thoại 28 px thiết kế mỗi cạnh): hộp thoại có ít chỗ cho thân hơn.
- Icon trên nền CSS (sao cấp độ) không qua `khopPixel` nên khi mỗi pixel GUI là số lẻ px thiết bị (1920x970 DPR 1,25) có thể không đều từng pixel; icon chọn cỡ 64 thay 40 thì to hơn khung chứa khoảng 7%.
- Khung vẽ bằng code: đổi phong cách khung phải sửa hàm vẽ trong `gui_kit.py`, không thay bằng ảnh AI được.
