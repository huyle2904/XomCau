# Game

Toàn bộ code chạy của Xóm Câu: cảnh map, đi lại, câu cá, GUI, bộ vẽ nhân vật rig, CSS và PixiJS.
Trang vào game là `index.html` ở gốc repo, không có bước build, mọi file là ES module nạp thẳng.
Luật hình ảnh chung ở `AGENTS.md`; file này là chi tiết của phần code.

## 1. Chạy

```sh
python -m http.server 8765 --bind 127.0.0.1
```

- Mở `http://127.0.0.1:8765/` là chơi; gõ tên, chọn Nam hoặc Nữ, bấm "Vào xóm câu".
- Sau khi đổi ảnh hoặc code, bấm Ctrl+F5 một lần: JSON dữ liệu, `rig.json` và JSON map luôn hỏi lại máy chủ, còn ảnh PNG thì theo bộ đệm trình duyệt.
- Phím: WASD hoặc mũi tên đi, Space câu, giật, giữ để kéo, B giỏ cá, R cần câu, T tủ đồ, F sổ cá, H chợ cá, M bản đồ, L loa phường, P hồ sơ, Enter chat, Esc đóng hoặc mở cài đặt.
- Chuột hoặc chạm: bấm đất để tự đi, bấm mặt nước để tự ra bờ rồi quăng về phía điểm bấm, bấm NPC để đi tới nói chuyện (NPC bán hàng có nút "Xem hàng").

### Tham số URL

| Tham số | Tác dụng |
| --- | --- |
| `?dev=1` | Bảng gỡ lỗi bên trái (map, toạ độ, fps, s và khung nhìn theo ô, thanh góc nhìn % cho map cũ), phím G hoặc nút G bật lớp va chạm, vùng đi được, nước, cổng. |
| `?nguoi=N` | N người câu giả trên Bến Ông Ba (0 đến 80) để thử độ thoáng: khoảng một nửa đứng câu rải dọc bờ, cách nhau khoảng 46 ô, số còn lại đi lại giữa sân, lối, quán. Không có tham số thì Bến Ông Ba có 4 người đứng câu; Ao Làng, Bờ Sông luôn 2 đến 5 người đứng câu ở các chỗ câu của map. |

Hai tham số ghép được: `?dev=1&nguoi=25`.
Người câu giả có rig, tóc, bộ đồ và tên khác nhau; họ chỉ mặc đồ đã phát hành (`vat-pham/du-lieu.json`), không mặc đồ riêng của NPC hay đồ có bản quyền.

## 2. Cấu trúc

| File | Việc |
| --- | --- |
| `choi.js` | Nối mọi thứ: cảnh, câu, GUI, lưu, phím, HUD theo cảnh, bản đồ nhỏ, người câu giả, loa phường, bảng dev. Có `window.xomCau` để kiểm tra tự động. |
| `canh.js` | Cảnh map trên PixiJS: nền mảnh, vật xếp theo y, mờ khi đi sau, NPC, va chạm, tìm đường A*, camera, cổng, gợn nước. Hai kiểu map (mục 3). |
| `cau-ca.js` | Vòng câu của người chơi (quăng, chờ, cắn, giật, kéo, cá lên tay, giơ cá) và người câu giả (đứng câu, đi lại); vẽ phao và dây câu ở lớp mịn (`veMin`). |
| `can-cau.js` | Hình cần câu vẽ mịn cho 6 loại (4 cần và 2 skin): thân thon, cán, khoen, máy quay, chi tiết theo loại; lớp `Ghi` ghi lệnh vẽ rồi phát lại ở Canvas2D. |
| `ung-dung/` | Khung chạy trên điện thoại: `khung-chay.js` và `khung-chay.css` (xoay ngang, toàn màn hình, gợi ý cài, chặn cử chỉ, vùng an toàn), manifest, icon ứng dụng (`gui/cong-cu/dung_icon_ung_dung.py` dựng lại icon). |
| `gui-man.js` | Các màn GUI (chào, kết quả, giỏ cá, cần câu, tủ đồ, sổ cá, nói chuyện với NPC, cửa hàng NPC, bản đồ, loa, hồ sơ, cài đặt, khoe, xác nhận, chọn mồi) và trạng thái người chơi `S`. |
| `rig-nhan-vat.js` | Bộ vẽ rig ghép mảnh dựng từ `nhan-vat/anh/rig.json` (diễn viên mềm, lọc tuyến tính có mipmap): tư thế đứng, đi, quăng, chờ, cắn, kéo, giơ cá; dùng chung cho game và trang xem. |
| `hinh-hoc.js` | Hàm thuần cho map cũ: đa giác, va chạm theo hộp, A*, camera, điểm rơi phao theo px thế giới. |
| `hinh-hoc-o.js` | Hàm thuần cho map lưới ô: đa giác thành lưới ô, trường khoảng cách tới nước, va chạm theo hộp chân, A*, điểm rơi phao theo ô; hằng số lưới và luật câu ở đầu file. |
| `du-lieu.js` | Mọi đường tới ảnh, map, rig (`DUONG`), tên 3 map, và `taiDuLieu()` đọc 3 file JSON dữ liệu. |
| `bac-hiem.js` | Bậc độ hiếm: tên, điểm bảng vàng, kinh nghiệm, trọng số ra cá. Là luật game, không phải dữ liệu từng loài. |
| `tokens.css` | Màu, font (`--font-tieu-de`, `--font-chu`; trong game chữ thường là Be Vietnam Pro), bậc độ hiếm `--r-<bậc>`, viền chữ mềm `--vien-mem` của thẻ share. |
| `gui-pixel.css` | Thành phần GUI pixel kiểu bản cũ (commit `ed8b846`): khung gỗ, tre, giấy dó, sơn mài đỏ, nút có gờ, chip, huy hiệu, thanh, nhãn độ hiếm, bóng nói, nút tròn câu, lớp chữ `tx-*`, ảnh thẻ `.anh-the`, vùng an toàn `--at`, `--ap`, `--atr`, `--ad` (`gui/README.md`). |
| `gui-co.js` | Cỡ GUI theo thiết bị: `datCoGui()` zoom `#gui` để mỗi pixel GUI là n px thiết bị nguyên, đặt viền chữ cứng `--tv*`, lớp `gon`, `dien-thoai`, phát sự kiện `gui-doi-co`; `heSoGui()` là hệ số zoom hiện tại. |
| `gui-man.css` | Bố cục HUD và từng màn (bố cục máy tính đầy đủ, khung pixel bản cũ). |
| `choi.css` | Bố cục trang game: canvas, nhãn trên cảnh, thông báo, HUD gọn (`#gui.gon`), HUD và hộp thoại điện thoại kiểu pixel (`#gui.dien-thoai`). |
| `vendor/pixi-8.21.0.min.js` | PixiJS 8.21. |

### Dữ liệu game đọc

| File | Nội dung | README |
| --- | --- | --- |
| `sinh-vat/du-lieu.json` | 52 sinh vật: tên, độ hiếm, map, nước, cm, giá, hành vi, câu meme. | `sinh-vat/README.md` |
| `npc/du-lieu.json` | NPC: tên, bộ đồ, vai, lời nói chuyện, cửa hàng (nhóm hàng bán). | `npc/README.md` |
| `vat-pham/du-lieu.json` | Cần, skin, mồi, vật liệu, giá và phát hành đồ mặc, bạn đồng hành, đồ của người mới. | `vat-pham/README.md` |
| `map/<id>/<id>.json` | Map: nền, vật, vùng đi được, nước, cổng, vị trí NPC. | `map/README.md` |
| `nhan-vat/anh/rig.json` | Rig nhân vật: xương, đồ theo ô, mặt, danh mục tủ đồ, sinh vật trong cảnh (`ca`: ảnh, tên, cm, rộng). | `nhan-vat/README.md` |

Ảnh sinh vật, vật phẩm trong GUI là ảnh thẻ nét (`DUONG.sinhVat.the`, `DUONG.vatPham.the`, bóng mục chưa mở `theBong`); `gui-man.js` chọn thư mục theo id có trong `vat-pham/du-lieu.json` hay không (chỗ dùng: `gui/README.md`, mục Ảnh sinh vật, vật phẩm).
Sinh vật giơ trên tay là ảnh mềm `sinh-vat/anh/canh/` (`DUONG.anhCa`), co về đúng `rig.ca[id].rong` px thế giới.

## 3. Hai kiểu map

| | Map lưới ô (Bến Ông Ba v2) | Map cũ (Ao Làng, Bờ Sông) |
| --- | --- | --- |
| Dữ liệu | `map/ben-ong-ba/ben-ong-ba.json`, `vat.json`, `vat.png`, `nen/` | `map/<id>/<id>.json`, `nen/`, vật ở `map/vat-cu/` |
| Đơn vị | ô (1 ô = 1 pixel nghệ thuật của map = `HO.PX_O` px thế giới cũ) | px thế giới (người cao 100 px) |
| Cách vẽ | Canvas cỡ px thiết bị, cảnh phóng nguyên lần s (mục 4) | RenderTexture (cảnh nearest) rồi co lọc tuyến tính ("sharp bilinear") |
| Va chạm | Lưới ô đã co theo hộp chân (±6 x ±3 ô) | Đa giác `diDuoc`, `chan`, hộp vật |
| Nước, câu | Raster đa giác `nuoc` theo `loai`; câu được khi chân cách mép nước câu được không quá 30 ô | Đa giác `nuoc`, mặt nạ màu nền; câu được khi cách mép nước không quá 50 px |

`canh.js` biết kiểu map qua `maps[id].vat` (có là map lưới ô).
Đường ảnh trong JSON map tính từ thư mục chứa JSON; vật map cũ tính từ thư mục chứa `map/vat-cu/atlas.json`.
Map cũ đóng băng tới khi dựng Ao Làng, Bờ Sông v2; khi đó xoá nhánh map cũ ở `canh.js`, `cau-ca.js`, `hinh-hoc.js` và thư mục `map/vat-cu/`.
Cổng hai chiều: vào lại một map từ cổng thì xuất hiện ở `spawn` của cổng đó (cổng phải của Bến Ông Ba v2 sang Ao Làng, cổng trái của Ao Làng về Bến Ông Ba).

## 4. Luật một lưới (map lưới ô)

- Cảnh pixel (map, vật, con vật, gợn nước, bóng dưới chân) cùng một lưới ô: không xoay, không co giãn lẻ, chỉ lật ngang. Diễn viên mềm (nhân vật, NPC, người câu giả, cá giơ tay) không thuộc lưới: lọc tuyến tính có mipmap, đi mượt không làm tròn về ô. Cần câu, dây câu, phao, vòng đếm cổng vẽ mịn ở lớp riêng (mục "Hai lớp vẽ").
- `s = max(1, round(min(W / 960, H / 540)), ceil(max(W / rộng map, H / cao map)))` với W, H là px thiết bị (đo bằng `ResizeObserver` hộp `device-pixel-content-box`, lệch thì lấy `innerWidth x DPR`).
- Canvas Pixi cỡ px thiết bị (`vw * s` x `vh * s`, `vw = ceil(W / s)`, `vh = ceil(H / s)`), `theGioi` phóng s lần: map, vật, gợn nước nearest phóng nguyên lần; nhân vật, NPC, người câu giả, cá lọc tuyến tính có mipmap (mảnh ảnh gốc co khoảng 3 lần mà không lấp lánh).
- Khung nhìn không lớn hơn map (nhờ số hạng `ceil`), nên màn rộng thì thấy thêm map, không dải đen, camera kẹp trong map.
- Camera làm tròn về px thiết bị (1/s ô) để người đi mượt mà ô map vẫn trùng lưới px thiết bị. Vật làm tròn khi dựng.
- Vị trí người đi mượt theo giây (số lẻ), không làm tròn; `lamTron` chỉ dời bóng dưới chân (elip pixel) về trùng lưới ô ngay trước lần vẽ của app, `traLai` trả lại sau.
- Nhân vật phóng `tl = 1 / HO.PX_O` (đơn vị rig là px thế giới cũ, `HO.PX_O` = 1672 / 960 ở `hinh-hoc-o.js`); sprite mảnh co `rig.tiLeAnh` (px thế giới mỗi px ảnh).
- Góc nhìn trong Cài đặt: Xa, Vừa, Gần, Sát là s - 1, s, s + 1, s + 2 (không nhỏ hơn mức vừa đủ che hết khung); lưu số 0 đến 3; mặc định máy tính Vừa, điện thoại Gần.
  Trên map cũ cùng bốn cấp ứng với 100, 120, 150, 200 % của góc nhìn chuẩn (thấy ít nhất 1672 x 941 px thế giới).
- Cá trong cảnh là ảnh mềm `sinh-vat/anh/canh/` (độ phân giải cao), co về `rig.ca[id].rong` px thế giới nhân `tl()` (`choi.js` `texCa`), không làm tròn về ô, xoay khi bay lên.
- Gợn nước khi phao rơi, cá cắn: bốn khung vòng elip nở dần, mỗi nét 1 ô, màu đặc.

### Hai lớp vẽ: pixel và mịn

`canh.js` vẽ mỗi khung hai lớp chồng nhau, lớp mịn nằm trên:

| Lớp | Là gì | Cách vẽ |
| --- | --- | --- |
| Cảnh | map, vật, gợn nước (pixel); nhân vật, NPC, người câu giả, cá giơ lên (diễn viên mềm) | Pixi, canvas cỡ px thiết bị: cảnh nearest phóng nguyên lần s, diễn viên mềm lọc tuyến tính có mipmap (map cũ: `rt` như trước) |
| Mịn | cần câu trên tay (mọi người), dây câu, phao, vòng đếm cổng | Canvas2D riêng `canvas.lop-min` đè lên canvas Pixi, khử răng cưa, toạ độ thế giới không làm tròn |

- Lớp mịn có độ phân giải `min(DPR, 2)` px bitmap mỗi px CSS (`DPR_MIN_TOI_DA` ở `canh.js`): nét cần, dây vẫn mịn (dây dày 1,25 px bitmap, viền cần 1 px bitmap) mà canvas phủ cả màn không nặng như ở DPR 3 đủ; số đo FPS ở mục 8.
- Khung vẽ chung `MIN` (`canh.min`): `g` (Canvas2D), `k` (px bitmap mỗi đơn vị thế giới), `ox`, `oy` (gốc), `netVe` (đơn vị rig mỗi px bitmap), `pd` (px bitmap mỗi px thiết bị).
  Mỗi khung `capNhatLopMin` xoá lớp, vẽ cần của mọi người xếp theo y (`NhanVat.veCanMin`), rồi gọi `khiVeMin` (`cau-ca.js`: dây và phao), rồi vòng đếm cổng.
  Chạy sau `lamTron` nên cần luôn khớp bàn tay vừa vẽ ở ô nguyên.
- Cần câu: `NhanVat.kieuCan` là id cần hoặc skin (`choi.js` đặt `nv.kieuCan = kieuCanTu(S.can, S.skin)` mỗi khung; người câu giả có `kieuCan` riêng chọn theo trọng số).
  `can-cau.js` dựng hình theo đơn vị rig từ gốc nắm tay, dùng chung cho mọi người cùng kiểu (khoá theo kiểu, độ cong, chiều cong, phía máy quay, cỡ px); `veCanMin` chỉ đặt ma trận rồi phát lại.
  Thêm loại cần mới: thêm mục vào `KIEU_CAN` và `DAC_TA` của `can-cau.js` (màu thân, `veTrang`, khoen, máy quay nếu có), id trùng id trong `vat-pham/du-lieu.json`.
  Trang thử nhân vật (không có lớp mịn) vẫn vẽ cần bằng `GraphicsContext` gắn vào nút cần của tay (`layContextCan`), cùng hình.
- Dây: đường cong bậc hai từ ngọn cần (`ngonMin`, đúng chỗ đã vẽ) tới chóp phao, võng xuống khi chờ, kéo thẳng khi kéo; một nét nâu nhạt 2,4 px bitmap dưới nét kem 1,25 px để thấy được trên nền cát.
- Phao: tròn đỏ trên trắng dưới, que có chóp đỏ, viền nâu mảnh; nhấp nhô theo sin (không làm tròn ô).
- Chữ trên đầu, chữ bay, bong bóng "!" của NPC là phần tử HTML trong `#gui` (font của `tokens.css`, viền cứng `--tv*`), vẽ bằng trình duyệt ở đúng độ phân giải thiết bị; không có chữ vẽ trong canvas.

### GUI

Kiểu dáng, font, icon, cỡ theo thiết bị, phần nào lấy từ bản pixel cũ và phần nào giữ của bản mới: `gui/README.md`.

- GUI là pixel kiểu bản cũ (commit `ed8b846`, người dùng chọn sau khi so với bản GUI mịn `37b0512`): khung, nút cắt 9 mảnh `gui/anh/khung/` phóng x2, icon pixel `gui/anh/icon-px/` hiện x1, `image-rendering: pixelated`.
- `gui-co.js` zoom `#gui` hệ số k = n / (2 x DPR) để mỗi pixel nghệ thuật GUI là n px thiết bị nguyên.
  - Máy tính (như bản cũ): n = round(2 x DPR x s), s = min(rộng / 1600, cao / 860), không nhỏ hơn 0,6.
  - Điện thoại: n là số nguyên gần 2 x DPR x (cao / 400, kẹp 0,92 đến 1,08), nên cỡ gần bản GUI mịn của điện thoại.
- `choi.js` gọi `datCoGui()` một lần lúc khởi động, lấy k bằng `heSoGui()` và lấy lại khi có sự kiện `gui-doi-co`; toạ độ màn hình đổi sang toạ độ trong `#gui` thì chia k.
- Ảnh pixel trong GUI (bản đồ nhỏ) có `data-k`: `khopPixel` đặt cỡ mỗi ảnh là `round(data-k x k x DPR)` px thiết bị mỗi pixel ảnh; icon (`data-icon`, `data-co`) thì `khopPixel` chọn ảnh 24, 40 hay 64 và hệ số nguyên gần cỡ mong muốn nhất (`gui/README.md`, mục Icon); sinh vật, vật phẩm là ảnh thẻ nét thu mịn trong ô, khung pixel.
- Ảnh nhân vật (thẻ người chơi, tủ đồ, hồ sơ, màn chào, NPC): `anhXem` ghép ở độ phân giải ảnh mảnh rồi thu mịn (chất lượng cao) đúng cỡ px thiết bị lúc hiện; phần tử có `data-min`, `khopPixel` vẽ lại (`_veLai`) khi cỡ GUI hoặc DPR đổi.
- Chú thích khi rê chuột (`#chu-thich`, nằm ngoài `#gui`) zoom cùng k.

| Khung | DPR | n | k | Lớp trên `#gui` |
| --- | --- | --- | --- | --- |
| 1920x970 | 1,25 | 3 | 1,2 | (đầy đủ) |
| 1568x712 | 1,25 | 2 | 0,8 | (đầy đủ) |
| 1366x657 | 1 | 2 | 1 | `gon` |
| 844x390 | 3 | 6 | 1 | `gon dien-thoai` |
| 667x375 | 2 | 4 | 1 | `gon dien-thoai` |

Số trong bảng tính theo công thức, chưa đo lại trên trình duyệt sau khi dựng lại GUI pixel.

### Điện thoại: xoay ngang, toàn màn hình, cài lên Màn hình chính

Mã ở `game/ung-dung/` (`khung-chay.js` nạp từ `choi.js`, `khung-chay.css` nạp ở `index.html`).

- Xoay ngang: màn cảm ứng (`pointer: coarse`) đang cầm dọc thì lớp phủ `#man-xoay` ("Xoay ngang điện thoại để chơi", hình điện thoại xoay) phủ kín bằng CSS thuần, nên không có khoảnh khắc nào game lộ ra, kể cả màn chào.
  Cầm dọc thì `choi.js` dừng `ticker` của Pixi, bỏ phím và chạm (`coDieuKhien` trả false) và dừng người câu giả nói chuyện, loa phường; xoay ngang thì lớp phủ tự tắt và chơi tiếp đúng chỗ cũ.
  Máy tính (chuột) không bao giờ hiện lớp phủ.
- Toàn màn hình, Android (Chrome và trình duyệt có Fullscreen API): lần chạm đầu tiên khi đang ngang (ví dụ nút "Vào xóm câu") gọi `requestFullscreen({ navigationUI: 'hide' })` rồi `screen.orientation.lock('landscape')` nếu được.
  Thoát toàn màn hình (hoặc trình duyệt từ chối hai lần) thì hiện nút tròn nhỏ ở mép phải để vào lại.
- iPhone: mọi trình duyệt trên iOS là WebKit, không có Fullscreen API cho trang thường, nên trang không tự ẩn được thanh công cụ của Safari hay Chrome iOS.
  Cách duy nhất: cài game như ứng dụng (`apple-mobile-web-app-capable`, `apple-mobile-web-app-status-bar-style = black-translucent`, `apple-touch-icon`, `game/ung-dung/xom-cau.webmanifest` với `display: fullscreen`, `orientation: landscape`, icon 192, 512, 512 maskable).
  Chạy trong trình duyệt trên iPhone (chưa ở chế độ `standalone`) thì lần chạm đầu tiên hiện một lần (nhớ trong `localStorage`, khoá `xom-cau:goi-y-cai:v1`) gợi ý đóng được: "Bấm Chia sẻ rồi Thêm vào Màn hình chính để chơi toàn màn hình".
  Mở từ biểu tượng ở Màn hình chính thì không còn thanh trình duyệt, và manifest cùng thẻ meta cho game đúng chiều ngang.
- Phủ kín và vùng an toàn: `viewport-fit=cover`; canvas pixel, canvas mịn và `#gui` phủ cả vùng tai thỏ; `:root` có `--an-trai`, `--an-phai`, `--an-tren`, `--an-duoi` lấy từ `env(safe-area-inset-*)` để GUI đặt HUD trong vùng an toàn.
- Chặn cử chỉ: `touch-action: none` và `overscroll-behavior: none` ở `html`, `body` (vùng cuộn trong hộp thoại có `touch-action: pan-y`), `user-select: none`, `-webkit-touch-callout: none`, chặn `gesturestart`, chạm hai ngón và menu chuột phải ngoài ô nhập.
- Icon ứng dụng dựng lại bằng `python gui/cong-cu/dung_icon_ung_dung.py` (ảnh thẻ cá chép trên bờ ao).

### Chữ

- Kiểu chữ bản cũ: Baloo 2 (`--font-tieu-de`) cho tiêu đề, nhãn nút, chip; Nunito 900 cho tên và số; Be Vietnam Pro (`--font-chu` trong game) cho chữ dài; lý do chọn ở `gui/README.md`, mục Chữ.
- Chữ là chữ vector do trình duyệt vẽ đúng độ phân giải màn; "chút pixel" ở viền cứng và bóng đặc lệch xuống (`text-shadow` blur 0, độ lệch nguyên px thiết bị, biến `--tv*` do `gui-co.js` đặt), cả chữ trong GUI lẫn chữ đè lên cảnh (tên trên đầu `.ten-nv`, chữ bay `.chu-bay`, nhãn NPC `.vien-chu`).
- Nhãn đặt bằng transform (tên trên đầu, bóng nói, thanh kéo, nhãn NPC) nằm trên lớp riêng, nên `canh.datNhanMan` làm tròn vị trí về px thiết bị; nếu không, trình duyệt nội suy chữ thành mờ mỗi khi vị trí lẻ.
- Cỡ chữ nhỏ nhất trong CSS là 12 px thiết kế (thẻ cá trong game 10,5 px, trên điện thoại 11 px): máy tính như bản cũ (9,6 px CSS ở 1568x712, k = 0,8), điện thoại khoảng 11 đến 13 px CSS.

## 5. Đổi đơn vị (1 ô bằng khoảng 1,7417 px thế giới cũ)

| Số đo cũ (px thế giới) | Trên map lưới ô (ô) |
| --- | --- |
| Tốc độ đi 220 px/giây | 126 ô/giây (`TOC_DO_O`); nhịp bước của rig giữ nguyên nên chân không trượt |
| Câu được khi chân cách nước 50 px | 30 ô (`TAM_CAU`), chân đứng trên chỗ đi được |
| Phao rơi cách chân 60 đến 170 px | 36 đến 96 ô, lệch ngang nhẹ |
| Hộp chân ±11 x ±5 px | ±6 x ±3 ô |
| Ô lưới tìm đường A* 16 px | 6 ô |
| Cung bay phao 70 px, phao kéo 55 px/giây, cá bay 80 px | 40 ô, 32 ô/giây, 46 ô (mọi số trong `cau-ca.js` nhân `tl()`) |
| Người cao khoảng 100 px | 57 ô |
| Bấm trúng NPC 44 x 118 px | 25 x 68 ô |
| Cách NPC khi đi bán 48, 64 px; gần chợ 90 px | 28, 37 ô; 52 ô |

- `canh.tl()` trả số ô (hoặc px thế giới) trên mỗi px thế giới cũ: 1 trên map cũ, `1 / HO.PX_O` trên map lưới ô; mọi số đo cũ nhân `tl()` khi chạy trên map lưới ô.
- Điểm rơi phao: cách chân 36 đến 96 ô, trên nước câu được (không phải bờ, lá sen, vật nổi, `camCau`); không đủ rộng thì lùi dần, thử lệch ngang tới 30 ô, rồi mới lấy ô nước hẹp gần nhất.
- Bấm lên nước khi ở xa: đi tới điểm đi được cách mép nước không quá 27 ô rồi quăng về phía điểm bấm.
- Bấm mặt nước lúc cá đang bay lên hoặc đang giơ khoe thì bỏ qua (`batDauCau` trong `cau-ca.js`): quăng lại lúc đó sẽ ghi đè bước câu, mất màn kết quả (thẻ cá lần đầu, kỷ lục) hoặc mất luôn con cá.
- Cá ra theo `loai` của điểm phao rơi (truyền vào `chonCa` như `nuocId` của map cũ): con có `nuoc` chỉ ra ở loại nước đó và dễ ra hơn 4 lần; loại nước không con nào khai thì lấy con không kén nước.

## 6. Cách chơi và luật game

- Câu ở bất kỳ chỗ nào chân đủ gần nước (mục 5), không có ô chỗ câu cố định; xa nước thì nút câu mờ và gợi ý "Lại gần nước để câu".
- Vòng câu: phao bay, chờ (phao nhấp là cá rỉa), cá cắn hiện "!" và nút đỏ "Giật!" (1,1 giây để bấm), giữ Space hoặc nút để kéo (buông ra thì cá kéo ngược), cá bay lên đầu, vào giỏ.
  Lần đầu câu một loài, kỷ lục mới hoặc cá Hiếm trở lên thì mở thẻ cá, còn lại hiện bảng báo nhỏ bên phải.
- Qua map: đi vào cổng ở mép map, đứng 0,35 giây; bản đồ (M) có "Đi nhanh tới" cho map đã tới, hồi 30 giây. Mỗi lần đổi map (cổng, đi nhanh, vào lại game với map đã lưu) có màn xe buýt (mục "Màn xe buýt" dưới đây).
- Bấm NPC nào cũng được: nhân vật đi tới đứng chéo trước mặt, mở hộp nói chuyện (tên, vai, một câu đổi theo ngày, "Nói tiếp"); NPC bán hàng có nút "Xem hàng" mở cửa hàng của riêng NPC đó, chỉ các thẻ NPC bán (`cho.nhom` trong `npc/du-lieu.json`).
- Nút "Chợ cá" (H) đi tới NPC trong map thu mua cá (hoặc NPC bán đúng thẻ cần mở, như "Ra chợ mua mồi" trong giỏ); map không có ai bán thì báo mở Bản đồ.
- Ông Ba (Bến Ông Ba), Bà Năm (Ao Làng) bán đủ 4 thẻ (bán cá, mồi, cần, trang phục); Bờ Sông không có chợ. Người mới có 200 xu, 30 mồi giun, nón lá, hai kiểu tóc và bộ ba lỗ trắng.
- Tỉ lệ ra cá theo độ hiếm (`bac-hiem.js`: Rác 14, Thường 55, Khá 22, Hiếm 7, Quý 1,6, Huyền Thoại 0,35, Thần Thoại 0,08); hết mồi thì chỉ ra Rác và Thường.
- Có hơi người: người câu giả thỉnh thoảng câu được cá (chữ bay, tin ở bảng tin) và nói chuyện; loa phường đọc tin khi vào game, rồi mỗi 50 giây, và đọc tên ai câu được cá Quý trở lên.
- Kinh tế, tỉ lệ ra cá, giá đồ là số tạm để chơi thử.

### Màn xe buýt khi chuyển map

- Mọi lần đổi map (cổng, đi nhanh, vào lại game ở map đã lưu) đi qua `canh.batDauChuyen(den)`: lớp `#phu` hiện dần 0,3 giây, phủ kín ít nhất 1,5 giây (`THOI_XE`) và tới khi map đích nạp xong, rồi sáng dần 0,3 giây.
- Lúc phủ kín: bỏ map cũ (sprite, nhãn, ảnh nền và ảnh vật của map lưới ô qua `Assets.unload`, xoá khỏi bộ nhớ đệm map) rồi mới nạp map đích, nên không giữ hai map cùng lúc; nạp lỗi thì về lại map cũ (hoặc Bến Ông Ba).
- Máy tính vẫn tải ngầm map đích khi tới gần cổng; màn cảm ứng (`pointer: coarse`) thì không, để điện thoại chỉ giữ một map.
- Người mới (chưa lưu) vẫn qua màn đang tải và màn chào; người chơi cũ vào thẳng map đã lưu bằng màn xe buýt.
- Nội dung (`choi.js` `xeBuyt`, móc `khiChuyen`): ảnh và số đo ở `gui/anh/chuyen-map/chuyen-map.json` (`DUONG.chuyenMap`). Nền pixel: lớp xa trên lớp gần lặp ngang, trôi sang trái mỗi bước đúng 1 pixel nghệ thuật, phóng nguyên lần n px thiết bị mỗi ô (như pixel thế giới ở góc nhìn Vừa, nhỏ lại nếu cảnh cao quá 60% màn hoặc xe rộng quá 95% màn). Xe buýt là diễn viên mềm: thân ảnh độ phân giải cao (`tiLeAnh`) nhún ở khung 2, 4, hai bánh (ảnh riêng) quay tại tâm theo chiều kim đồng hồ, góc bằng quãng đường mặt đường trôi chia bán kính.
- Trên cảnh là "Đang tới <tên map>..." (`tx-lon`), dưới là một mẹo hoặc tên vài loài của map đích đã mở trong sổ cá (khung `k-toi`); chữ zoom theo cỡ GUI, đặt trong vùng an toàn.

## 7. Lưu tiến trình

- Khoá `localStorage`: `xom-cau:choi:v1`; lưu mỗi 2 giây khi có thay đổi, khi bán, khi câu được và khi rời trang.
- Nội dung là trạng thái `S` của `gui-man.js` (xu, giỏ, sổ cá, đồ, cần, mồi, cài đặt, map, chỗ đứng), các `Set` lưu thành mảng.
- Chỗ đứng lưu kèm `kieu: "o"` khi đứng trên map lưới ô; bản lưu cũ (toạ độ px của Bến Ông Ba cũ) hoặc toạ độ không đứng được thì đặt về `spawn`, xu, cá, đồ giữ nguyên.
- Góc nhìn lưu số 0 đến 3; giá trị lưu cũ (100, 120, 150, 200) về mặc định.
- Cài đặt (Esc) có "Chơi lại từ đầu" (xác nhận rồi xoá bản lưu).

## 8. Kiểm tra tự động (`window.xomCau`)

- `xomCau.san`: đã dựng xong; `xomCau.logLoi`: danh sách lỗi (rỗng là tốt); `xomCau.trangThai()`: map, vị trí, bước câu, s, khung nhìn.
- `xomCau.canh` (cảnh: `napMap`, `datViTri`, `diToi`, `phim`, `ganNuoc`, `tl`), `xomCau.cauCa` (`cau.buoc`, `batDauCau`, `huyCau`), `xomCau.G` (`mo(màn)`, `dong()`), `xomCau.S`, `xomCau.nv`.
- `xomCau.epCa(id)`: ép con cá kế tiếp; `xomCau.luuNgay()`: lưu ngay.

Cách kiểm đã dùng khi chuẩn hoá thư mục: trình duyệt không giao diện (CDP đặt DPR thật), 1568x712 DPR 1,25 và 844x390 DPR 3, từ bản lưu trống:

- vào game, đi, câu đủ vòng, chợ Ông Ba và Bà Năm, qua 3 map hai chiều, mở 10 màn GUI (giỏ cá, cần câu, tủ đồ, sổ cá, chợ, bản đồ, loa, hồ sơ, cài đặt, chọn mồi) cộng khoe, F5 giữ tiến trình;
- không lỗi JS, không ảnh lỗi, không request 4xx (đếm bằng `performance.getEntriesByType('resource')` có `responseStatus`).

FPS máy tính đo trước khi chuẩn hoá (code vẽ không đổi) bằng `requestAnimationFrame` 7 giây đứng yên rồi 7 giây đi, `?dev=1&nguoi=25`, trình duyệt ẩn, trần 100 Hz:

| Cỡ | Đứng yên | Đi |
| --- | --- | --- |
| 1920x970, DPR 1,25 (s 2) | 99,7 đến 99,9 fps | 94 đến 100 fps |
| 844x390, DPR 3 (s 2) | 74 đến 100 fps | 88 đến 100 fps |

- CPU mỗi khung khoảng 3 đến 5 ms (logic 1, vẽ 2 đến 3, nhãn 0,3); `?nguoi=60` ở 1920x970 vẫn 98,9 fps.
- Có lúc đo thấp hơn nhiều (3 đến 43 fps, khung dừng tới 1 giây) khi máy đang bận vì nhiều trình duyệt chạy cùng lúc; CPU mỗi khung vẫn 3 đến 5 ms nên không phải vòng lặp game, nhưng chưa rõ nguyên nhân.
- Dựng map lưới ô: 543 ms lần đầu mỗi lần tải trang (raster ô và trường khoảng cách tới nước, 1504 x 864), 81 ms các lần vào lại.

Kiểm điện thoại (giả lập `isMobile`, cảm ứng, UA iPhone hoặc Android qua CDP `Emulation.setDeviceMetricsOverride` cho phần khung chạy; Chrome thật `--force-device-scale-factor` cho phần vẽ):

- Sáu cỡ: iPhone SE 667x375 DPR 2, iPhone 14 844x390 DPR 3, Pro Max 932x430 DPR 3, Android 915x412 DPR 2,625, máy tính 1568x712 và 1920x970 DPR 1,25.
- Cầm dọc: `#man-xoay` hiện, phần tử ở giữa màn là lớp phủ, `ticker.started` là false; cầm ngang: lớp phủ `display: none`, `ticker` chạy, canvas pixel và canvas mịn phủ đúng 0 tới innerWidth, innerHeight (không dải trống).
- Vùng an toàn: `Emulation.setSafeAreaInsetsOverride` (trái, phải 47, dưới 21) cho `--an-*` đúng 47, 47, 21 px; canvas vẫn phủ 0 tới innerWidth.
- Toàn màn hình: ở giả lập Chrome, chạm đầu tiên làm `document.fullscreenElement` có giá trị; thoát thì nút nhỏ hiện, bấm nút vào lại được; xoá `requestFullscreen` (giả lập iOS) thì hiện gợi ý Chia sẻ đúng một lần.
- Chưa thử trên iPhone và Android thật (giả lập không có thanh công cụ trình duyệt thật, không có `standalone` thật).

FPS `?nguoi=25` (25 người câu giả) ở 844x390 DPR 3 và 915x412 DPR 2,625, trước (`git archive` commit 9ae3b3b: canvas cỡ ô, cần vẽ trong cảnh, không có lớp mịn) và sau (hai lớp: lớp mịn Canvas2D `min(DPR, 2)`, xoá vật che cần). Đo `requestAnimationFrame` 5 giây đứng yên rồi 5 giây đi, ba lượt xen kẽ trước sau, trung bình (từng lượt trong ngoặc):

| Cách đo | Cỡ | Trước (đứng yên / đi) | Sau (đứng yên / đi) |
| --- | --- | --- | --- |
| Chrome thật, tắt vsync (đo sức dư; máy chủ vẽ phần mềm, không GPU) | 844x390 DPR 3 | 127,5 / 123,5 (130, 130, 122 / 129, 127, 115) | 97,1 / 90,1 (86, 101, 105 / 89, 84, 98) |
| Chrome thật, tắt vsync | 915x412 DPR 2,625 | 145,1 / 123,1 (146, 142, 147 / 125, 113, 132) | 93,8 / 87,7 (84, 86, 112 / 72, 84, 108) |
| Giả lập điện thoại, trần vsync 100 Hz | 844x390 DPR 3 | 92,2 / 88,1 (100, 100, 76 / 100, 100, 64) | 82,9 / 80,6 (49, 100, 100 / 42, 100, 100) |
| Giả lập điện thoại, trần vsync 100 Hz | 915x412 DPR 2,625 | 86,3 / 86,4 (100, 100, 59 / 100, 100, 59) | 68,8 / 53,5 (47, 100, 59 / 38, 100, 23) |

- Khi tắt vsync, bản sau còn khoảng 88 đến 97 fps (giảm khoảng 24 đến 35%), vẫn gấp rưỡi một màn 60 Hz; ở trần 100 Hz hai bản đều chạm trần ở lượt máy rảnh.
- Các lượt thấp (23 đến 59 fps, cả bản trước) trùng lúc nhiều trình duyệt của các terminal khác chạy cùng, nên số lẻ dao động; so sánh theo trung bình ba lượt và theo cách tắt vsync.
- Các hướng đã thử trước khi chốt, cùng cách đo tắt vsync ở 844x390 DPR 3: vẽ cần, dây, phao bằng Pixi `Graphics` trong canvas Pixi cỡ px thiết bị có MSAA khoảng 22 fps (không MSAA khoảng 37 fps); cùng cách đó với canvas giới hạn DPR 2 khoảng 39 fps; một canvas Canvas2D riêng `min(DPR, 2)` khoảng 75 đến 85 fps. Nên chọn Canvas2D riêng: máy chủ vẽ phần mềm rất đắt với MSAA và canvas phủ cả màn.
- Chưa đo trên điện thoại thật (GPU thật có thể nhanh hơn nhiều với MSAA); nếu máy yếu tụt, hạ `DPR_MIN_TOI_DA` ở `canh.js` xuống 1,5.

## 9. Chỗ còn yếu

- Hai bộ hình học và va chạm cùng tồn tại (`hinh-hoc.js` cho map cũ, `hinh-hoc-o.js` cho map lưới ô), `canh.js` và `cau-ca.js` có nhánh theo kiểu map; gọn lại khi Ao Làng, Bờ Sông lên v2.
- Diễn viên mềm đứng trên cảnh pixel: canvas cỡ px thiết bị nặng hơn canvas cỡ ô (844x390 DPR 3, góc nhìn Gần: 2532x1170 px mỗi khung); chưa đo FPS trên điện thoại thật, chưa giới hạn độ phân giải vẽ (giới hạn chỉ được khi s chia hết, nếu không map hết phóng nguyên lần).
- Rig xoay mảnh nên chân tay lúc đi, quăng, kéo xoay góc lẻ (mịn, không nhảy hàng pixel); tay cầm cần là xương của rig.
- Bóng dưới chân bám lưới ô nên nhích từng ô so với người đi mượt.
- 1366x657 ở DPR 1 theo công thức ra s = 1, người chỉ cao 57 px; cấp Gần (s = 2) bù được nhưng mặc định máy tính là Vừa.
- Cá trong cảnh của các con sửa tay trên x1 (`SUA_X1`) mang nét sheet AI gốc, thiếu hoa văn, râu sửa tay (`sinh-vat/README.md`).
- Phao rơi: khoảng 98,5% nằm trọn trên nước; còn lại ở chỗ nước hẹp thì hình phao đè lên mép bờ một chút. Phao mịn không bị nước che (nằm trên cả gợn nước và cá).
- NPC đứng yên (rig không có tư thế rót chè, vá lưới, đánh cờ, chăn trâu); người đi lại không né nhau và không né người chơi.
- Màn xe buýt luôn hiện ít nhất 1,5 giây kể cả khi map đích đã có sẵn (cố ý, để khó nhảy map liên tục); xoay màn hay đổi cỡ cửa sổ giữa lúc đang chạy thì cảnh xe không tính lại cỡ tới lần chuyển sau; hai màu trời và mặt đường quanh cảnh ghi cứng trong `choi.css` theo hàng trên cùng, dưới cùng của ảnh.
- Bỏ ảnh map cũ khi chuyển map nên quay lại map vừa rời phải tải lại ảnh (trình duyệt có bộ đệm HTTP nên thường nhanh).
- Hộp nói chuyện chưa có tư thế hay biểu cảm của NPC, chưa có nhiệm vụ, trao đổi đồ (cách thêm: `npc/README.md`); NPC Phố Cầu Son mới có dữ liệu, chưa có trong game.
- Map cũ còn mép mềm tối đa 1 px thiết bị, khi camera trượt nhìn kỹ thấy mép hơi "lăn tăn".
- Tủ đồ mở ở mép phải có thể che NPC đứng bên phải màn hình; 1568x712 DPR 1,25 cho n = 2, k = 0,8 (như bản GUI pixel cũ) nên chữ HUD nhỏ (chữ phụ 9,6 px CSS).
- HUD và hộp thoại điện thoại kiểu pixel dựng lại theo số đo của bản GUI mịn, chưa đo lại phần trăm HUD che màn; khung pixel vẫn x2 nên khung tre hộp thoại chiếm nhiều chỗ hơn bản mịn.
- Trên giả lập điện thoại, worker giải mã ảnh của Pixi treo nên game tắt worker (`preferWorkers: false`); chưa thử trên điện thoại thật, chưa thử chạm thật (chỉ gọi hàm và bấm chuột).
- Toàn màn hình trên iPhone chỉ có khi cài vào Màn hình chính: trong Safari hay Chrome iOS vẫn có thanh công cụ (hạn chế của WebKit, không có cách gọi từ trang). Lớp phủ xoay ngang không thể khoá hướng ở iOS, chỉ nhắc.
- Cần, dây, phao nằm ở lớp mịn đè lên cảnh nên không tự bị vật che; `capNhatLopMin` xếp mọi việc vẽ theo y và "xoá" phần vật nằm trước phủ lên (`destination-out` với ảnh vật theo độ mờ đang hiện). Người đứng trước không che cần của người đứng sau (chỉ vật che).
- Lớp mịn ở DPR 3 chỉ 2 px bitmap mỗi px CSS (phóng 1,5 lần bởi trình duyệt): nét mềm hơn một chút so với DPR 3 đủ; chưa thử trên điện thoại thật.
- FPS chỉ đo trên trình duyệt không giao diện (trần 100 Hz); vẽ rig nhiều mảnh ảnh rời (chưa gom atlas) là chỗ tốn nhất khi số người tăng.
- Máy chủ tĩnh `python -m http.server` không gửi header chống cache nên cần Ctrl+F5 sau khi đổi ảnh.
- Chưa có nhiều người chơi thật (server); người câu giả chỉ để thử độ thoáng.
- Nhãn dưới nút HUD ẩn ở HUD gọn của máy tính (`#gui.gon`, ví dụ 1366x657) vì không đủ chỗ; trên điện thoại nhãn hiện trong bảng Túi.
- Font Baloo 2, Nunito, Be Vietnam Pro tải từ Google Fonts (`tokens.css`); mạng chặn `fonts.gstatic.com` thì chữ rơi về font hệ thống (vẫn nét nhưng khác kiểu, bề rộng đổi nên bố cục xê dịch). Chưa tự lưu font trong repo.
