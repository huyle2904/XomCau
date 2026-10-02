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
- Chuột hoặc chạm: bấm đất để tự đi, bấm mặt nước để tự ra bờ rồi quăng về phía điểm bấm, bấm Ông Ba hoặc Bà Năm để ra chợ.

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
| `cau-ca.js` | Vòng câu của người chơi (quăng, chờ, cắn, giật, kéo, cá lên tay, giơ cá) và người câu giả (đứng câu, đi lại). |
| `gui-man.js` | Các màn GUI (chào, kết quả, giỏ cá, cần câu, tủ đồ, sổ cá, chợ, bản đồ, loa, hồ sơ, cài đặt, khoe, xác nhận, chọn mồi) và trạng thái người chơi `S`. |
| `rig-nhan-vat.js` | Bộ vẽ rig ghép mảnh dựng từ `nhan-vat/anh/rig.json`: tư thế đứng, đi, quăng, chờ, cắn, kéo, giơ cá; dùng chung cho game và trang xem. |
| `hinh-hoc.js` | Hàm thuần cho map cũ: đa giác, va chạm theo hộp, A*, camera, điểm rơi phao theo px thế giới. |
| `hinh-hoc-o.js` | Hàm thuần cho map lưới ô: đa giác thành lưới ô, trường khoảng cách tới nước, va chạm theo hộp chân, A*, điểm rơi phao theo ô; hằng số lưới và luật câu ở đầu file. |
| `du-lieu.js` | Mọi đường tới ảnh, map, rig (`DUONG`), tên 3 map, và `taiDuLieu()` đọc 3 file JSON dữ liệu. |
| `bac-hiem.js` | Bậc độ hiếm: tên, điểm bảng vàng, kinh nghiệm, trọng số ra cá. Là luật game, không phải dữ liệu từng loài. |
| `tokens.css` | Màu, font, bậc độ hiếm `--r-<bậc>`. |
| `gui-pixel.css` | Thành phần GUI pixel: khung, nút, chip, thanh, icon (ảnh ở `gui/anh/`) và các lớp chữ `tx-*`. |
| `gui-man.css` | Bố cục HUD và từng màn. |
| `choi.css` | Bố cục trang game: canvas, nhãn trên cảnh, thông báo, HUD gọn (`#gui.gon`), nút câu. |
| `vendor/pixi-8.21.0.min.js` | PixiJS 8.21. |

### Dữ liệu game đọc

| File | Nội dung | README |
| --- | --- | --- |
| `sinh-vat/du-lieu.json` | 52 sinh vật: tên, độ hiếm, map, nước, cm, giá, hành vi, câu meme. | `sinh-vat/README.md` |
| `npc/du-lieu.json` | NPC: tên, bộ đồ, vai, chợ, lời thoại. | `npc/README.md` |
| `vat-pham/du-lieu.json` | Cần, skin, mồi, vật liệu, giá và phát hành đồ mặc, bạn đồng hành, đồ của người mới. | `vat-pham/README.md` |
| `map/<id>/<id>.json` | Map: nền, vật, vùng đi được, nước, cổng, vị trí NPC. | `map/README.md` |
| `nhan-vat/anh/rig.json` | Rig nhân vật: xương, đồ theo ô, mặt, danh mục tủ đồ. | `nhan-vat/README.md` |

Ảnh x1 và bóng: sinh vật ở `sinh-vat/anh/`, vật phẩm (cần, skin, mèo mướp) ở `vat-pham/anh/`; `gui-man.js` chọn thư mục theo id có trong `vat-pham/du-lieu.json` hay không.
Bề rộng ảnh x1 (để chọn hệ số phóng trong khung chi tiết) đọc từ chính ảnh lúc nạp trang, không ghi vào code.

## 3. Hai kiểu map

| | Map lưới ô (Bến Ông Ba v2) | Map cũ (Ao Làng, Bờ Sông) |
| --- | --- | --- |
| Dữ liệu | `map/ben-ong-ba/ben-ong-ba.json`, `vat.json`, `vat.png`, `nen/` | `map/<id>/<id>.json`, `nen/`, vật ở `map/vat-cu/` |
| Đơn vị | ô (1 ô = 1 pixel nghệ thuật = 1 pixel nhân vật) | px thế giới (người cao 100 px) |
| Cách vẽ | Canvas cỡ ô, CSS phóng đúng s px thiết bị mỗi ô | RenderTexture nearest rồi co lọc tuyến tính ("sharp bilinear") |
| Va chạm | Lưới ô đã co theo hộp chân (±6 x ±3 ô) | Đa giác `diDuoc`, `chan`, hộp vật |
| Nước, câu | Raster đa giác `nuoc` theo `loai`; câu được khi chân cách mép nước câu được không quá 30 ô | Đa giác `nuoc`, mặt nạ màu nền; câu được khi cách mép nước không quá 50 px |

`canh.js` biết kiểu map qua `maps[id].vat` (có là map lưới ô).
Đường ảnh trong JSON map tính từ thư mục chứa JSON; vật map cũ tính từ thư mục chứa `map/vat-cu/atlas.json`.
Map cũ đóng băng tới khi dựng Ao Làng, Bờ Sông v2; khi đó xoá nhánh map cũ ở `canh.js`, `cau-ca.js`, `hinh-hoc.js` và thư mục `map/vat-cu/`.
Cổng hai chiều: vào lại một map từ cổng thì xuất hiện ở `spawn` của cổng đó (cổng phải của Bến Ông Ba v2 sang Ao Làng, cổng trái của Ao Làng về Bến Ông Ba).

## 4. Luật một lưới (map lưới ô)

- Cả cảnh một lưới: nền, vật, con vật, nhân vật, NPC, cá, phao, dây câu, gợn nước cùng cỡ ô; không xoay, không co giãn lẻ, chỉ lật ngang (hướng phải là lật hướng trái).
- `s = max(1, round(min(W / 960, H / 540)), ceil(max(W / rộng map, H / cao map)))` với W, H là px thiết bị (đo bằng `ResizeObserver` hộp `device-pixel-content-box`, lệch thì lấy `innerWidth x DPR`).
- Canvas Pixi có đúng cỡ ô (`vw = ceil(W / s)`, `vh = ceil(H / s)`), `resolution = 1`, CSS `image-rendering: pixelated`, rộng `vw * s / DPR` px: 1 ô = đúng s px thiết bị.
- Khung nhìn không lớn hơn map (nhờ số hạng `ceil`), nên màn rộng thì thấy thêm map, không dải đen, camera kẹp trong map.
- Camera là số nguyên ô; vật làm tròn khi dựng; phao, cá làm tròn khi đặt; dây câu là chuỗi ô 1x1.
- Vị trí người đi mượt theo giây (số lẻ) nhưng vẽ ở ô nguyên: `lamTron` làm tròn ngay trước lần vẽ của app và `traLai` trả lại sau, để mọi mảnh thân dời cùng nhau.
- Nhân vật phóng `1 / rig.pixel` để 1 pixel nhân vật đúng 1 ô; code đọc `rig.pixel` (hiện 1672 / 960, khoảng 1,7417), không giả định số cố định.
- Rig có chế độ `luoiO` (chỉ bật trên map lưới ô): nhấp thở, nảy khi đi, nhấc chân làm tròn về pixel nghệ thuật, đứng yên không lắc tay; xoay chân tay lúc đi, quăng, kéo vẫn giữ.
- Góc nhìn trong Cài đặt: Xa, Vừa, Gần, Sát là s - 1, s, s + 1, s + 2 (không nhỏ hơn mức vừa đủ che hết khung); lưu số 0 đến 3; mặc định máy tính Vừa, điện thoại Gần.
  Trên map cũ cùng bốn cấp ứng với 100, 120, 150, 200 % của góc nhìn chuẩn (thấy ít nhất 1672 x 941 px thế giới).
- Cá trong cảnh là bản mềm của `sinh-vat/anh/canh/`; trên map lưới ô thu về cỡ ô (vẽ co mịn rồi cắt alpha 0 hoặc 255) và không xoay khi bay lên.
- Gợn nước khi phao rơi, cá cắn: bốn khung vòng elip nở dần, mỗi nét 1 ô, màu đặc.

### GUI

`#gui` zoom `k = n / (2 x DPR)` với n nguyên, nên 1 pixel nghệ thuật của khung, nút, icon là đúng n px thiết bị; ảnh `img.px` và canvas nhân vật đặt cỡ theo cùng nguyên tắc, chú thích khi rê chuột (`#chu-thich`, nằm ngoài `#gui`) zoom cùng hệ số k.
`k` làm tròn lên 6 chữ số thập phân vì viền khung là `floor(px thiết kế x k x DPR)` px thiết bị, sai số float xuống dưới số nguyên làm mất 1 px viền.

| Khung | DPR | k | px thiết bị mỗi pixel GUI | HUD |
| --- | --- | --- | --- | --- |
| 1920x970 | 1,25 | 1,2 | 3 | đầy đủ |
| 1568x712 | 1,25 | 0,8 | 2 | đầy đủ |
| 1366x657 | 1 | 1 | 2 | gọn |
| 844x390 | 3 | 0,667 | 4 | gọn |

### Chữ

Mọi chữ GUI là chữ vector (Baloo 2 800 cho tiêu đề, nhãn, chip; Nunito 900 cho tên và số; Be Vietnam Pro cho chữ dài) do trình duyệt vẽ đúng độ phân giải màn, không còn bitmap cắt ngưỡng phóng lên.
"Chút pixel" nằm ở viền cứng và bóng đặc lệch xuống (`text-shadow` blur 0), không blur lan, không gradient:

- `choi.js` (`datVienChu`, gọi trong `coGian`) đặt trên `#gui` biến `--d` (1 px thiết bị tính bằng px thiết kế), `--w1` (bề dày viền nhỏ) và các danh sách `text-shadow`: `--tv1` viền mảnh, `--tv1b` viền mảnh cộng bóng, `--tv2b` viền gấp đôi cộng bóng (tiêu đề), `--tv2r` như `--tv2b` nhưng bóng đỏ thẫm (ruy băng), `--tv4b` viền gấp bốn (logo).
  Mọi độ lệch là số nguyên px thiết bị; `gui-pixel.css` có giá trị dự phòng khi trang chưa chạy `choi.js`.
- Bề dày viền nhỏ w = max(1, floor(n / 2)) px thiết bị với n là px thiết bị mỗi pixel GUI: 1 px khi n = 2 hoặc 3, 2 px khi n = 4 (điện thoại DPR 3), nên viền luôn khoảng 1 px thiết kế.
- Lớp chữ trong `gui-pixel.css`: `tx-ruy` (tiêu đề ruy băng), `tx-tieu-de` (tiêu đề bảng bên và hồ sơ, bóng sáng), `tx-ten` và `tx-so` (tên, số ở HUD; thêm `tx-vang` cho chữ vàng), `tx-lon` ("Dính rồi!"), `tx-logo` (logo màn chào).
- Nhãn nhỏ: `.vien-chu` (nhãn nút HUD, `--tv1`), `.ten-nv` (tên trên đầu, `--tv1`), `.chu-bay` (chữ bay, `--tv1b`); nút `nut-chinh`, `nut-xanh`, `nut-do`, `nut-cau`, `nut-dong` dùng `--tv1b`; chip, huy hiệu dùng bóng một bậc `0 var(--w1) 0 màu`.
- Nhãn đặt bằng transform (tên trên đầu, bóng nói, thanh kéo, nhãn NPC) nằm trên lớp riêng, nên `canh.datNhanMan` làm tròn vị trí về px thiết bị; nếu không, trình duyệt nội suy chữ thành mờ mỗi khi vị trí lẻ.
- Thêm chữ mới: dùng lớp `tx-*` hoặc `text-shadow: var(--tv1)` hoặc `var(--tv1b)`; không vẽ chữ lên canvas rồi cắt ngưỡng.
- Cỡ chữ nhỏ nhất 11 px thiết kế (hầu hết chữ phụ 12 px); chân thẻ cá `.the-ca .chan` còn 10,5 px vì khớp khung thẻ 360 px.

Đã so một font pixel có đủ dấu tiếng Việt với Baloo 2 trên nhãn HUD ở DPR 1,25 (viền 1 px thiết bị như nhau).
Trong các font pixel của Google Fonts đã kiểm, chỉ VT323 và Handjet có bộ ký tự tiếng Việt; Pixelify Sans, Silkscreen, Press Start 2P, Tiny5, Jersey, Micro 5 không có.
VT323 ở 16 px mảnh và dấu chồng nát (Ộ, Ặ, Ữ không đọc được), Handjet nét hẹp khó đọc, nên chọn Baloo 2 800 14 px với viền cứng: đọc rõ nhất ở mọi cỡ.

Số đo trước và sau (Chrome 154 thật, DPR ép bằng `--force-device-scale-factor`; mỗi cỡ quét HUD và 11 màn: giỏ cá, cần câu, chợ, sổ cá, bản đồ, loa, cài đặt, tủ đồ, hồ sơ, khoe, kết quả, cộng chú thích):

| Khung | n (px thiết bị mỗi pixel GUI) | Ô chữ bitmap trước (px thiết bị mỗi ô) | Chữ bitmap sau | Khung, ảnh, nền lệch bội số nguyên trước | sau |
| --- | --- | --- | --- | --- | --- |
| 1568x712, DPR 1,25 | 2 | 2 và 3 (59 canvas chữ qua các màn đã quét) | 0 | 1 loại: huy hiệu "!" NPC 2,2 | 0 |
| 1920x970, DPR 1,25 | 3 | 3 và 5 | 0 | huy hiệu "!" NPC 3,3 | 0 |
| 1366x657, DPR 1 | 2 | 2 và 3 | 0 | huy hiệu "!" NPC 2,2 | 0 |
| 1280x720, DPR 1,5 | 2 | 2 và 3 | 0 | huy hiệu "!" NPC 2,2 | 0 |
| 844x390, DPR 3 | 4 | 4 và 6 | 0 | huy hiệu "!" NPC 4,4 | 0 |

Khung (416 đến 443 phần tử có `border-image`), icon và ảnh (190 đến 204 `img`), nền (88 đến 108): tất cả đúng n px thiết bị mỗi pixel ảnh ở cả 5 cỡ (khung đo bằng viền thực tế sau khi trình duyệt làm tròn).
Chú thích khi rê chuột trước đây nằm ngoài zoom của `#gui`: khung 8 px CSS cho ảnh cắt 4 px, tức 2,5 px thiết bị mỗi pixel ở DPR 1,25 và 3 hoặc 6 ở DPR 1,5 hoặc 3 (không theo n); nay zoom cùng k.

Lưu ý khi kiểm tra: giả lập DPR bằng CDP `Emulation.setDeviceMetricsOverride` không cho kết quả như Chrome thật vì viền khung bị làm tròn xuống px CSS (viền 8 px thiết kế ra 7,5), nên mọi số đo trên lấy ở Chrome chạy `--headless=new --force-device-scale-factor=<DPR> --window-size=<w>,<h>`.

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

- `canh.tl()` trả số ô (hoặc px thế giới) trên mỗi px thế giới cũ: 1 trên map cũ, `1 / rig.pixel` trên map lưới ô; mọi số đo cũ nhân `tl()` khi chạy trên map lưới ô.
- Điểm rơi phao: cách chân 36 đến 96 ô, trên nước câu được (không phải bờ, lá sen, vật nổi, `camCau`); không đủ rộng thì lùi dần, thử lệch ngang tới 30 ô, rồi mới lấy ô nước hẹp gần nhất.
- Bấm lên nước khi ở xa: đi tới điểm đi được cách mép nước không quá 27 ô rồi quăng về phía điểm bấm.
- Cá ra theo `loai` của điểm phao rơi (truyền vào `chonCa` như `nuocId` của map cũ): con có `nuoc` chỉ ra ở loại nước đó và dễ ra hơn 4 lần; loại nước không con nào khai thì lấy con không kén nước.

## 6. Cách chơi và luật game

- Câu ở bất kỳ chỗ nào chân đủ gần nước (mục 5), không có ô chỗ câu cố định; xa nước thì nút câu mờ và gợi ý "Lại gần nước để câu".
- Vòng câu: phao bay, chờ (phao nhấp là cá rỉa), cá cắn hiện "!" và nút đỏ "Giật!" (1,1 giây để bấm), giữ Space hoặc nút để kéo (buông ra thì cá kéo ngược), cá bay lên đầu, vào giỏ.
  Lần đầu câu một loài, kỷ lục mới hoặc cá Hiếm trở lên thì mở thẻ cá, còn lại hiện bảng báo nhỏ bên phải.
- Qua map: đi vào cổng ở mép map, đứng 0,35 giây; bản đồ (M) có "Đi nhanh tới" cho map đã tới, hồi 30 giây.
- Bán cá chỉ ở chợ: bấm Ông Ba (Bến Ông Ba) hoặc Bà Năm (Ao Làng), hoặc nút "Chợ cá" (H) để nhân vật tự đi tới NPC rồi mở chợ; Bờ Sông không có chợ.
- Chợ có 4 thẻ (bán cá, mồi, cần, trang phục); người mới có 200 xu, 30 mồi giun, nón lá, hai kiểu tóc và bộ ba lỗ trắng.
- Tỉ lệ ra cá theo độ hiếm (`bac-hiem.js`: Rác 14, Thường 55, Khá 22, Hiếm 7, Quý 1,6, Huyền Thoại 0,35, Thần Thoại 0,08); hết mồi thì chỉ ra Rác và Thường.
- Có hơi người: người câu giả thỉnh thoảng câu được cá (chữ bay, tin ở bảng tin) và nói chuyện; loa phường đọc tin khi vào game, rồi mỗi 50 giây, và đọc tên ai câu được cá Quý trở lên.
- Kinh tế, tỉ lệ ra cá, giá đồ là số tạm để chơi thử.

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

FPS đo trước khi chuẩn hoá (code vẽ không đổi) bằng `requestAnimationFrame` 7 giây đứng yên rồi 7 giây đi, `?dev=1&nguoi=25`, trình duyệt ẩn, trần 100 Hz:

| Cỡ | Đứng yên | Đi |
| --- | --- | --- |
| 1920x970, DPR 1,25 (s 2) | 99,7 đến 99,9 fps | 94 đến 100 fps |
| 844x390, DPR 3 (s 2) | 74 đến 100 fps | 88 đến 100 fps |

- CPU mỗi khung khoảng 3 đến 5 ms (logic 1, vẽ 2 đến 3, nhãn 0,3); `?nguoi=60` ở 1920x970 vẫn 98,9 fps.
- Có lúc đo thấp hơn nhiều (3 đến 43 fps, khung dừng tới 1 giây) khi máy đang bận vì nhiều trình duyệt chạy cùng lúc; CPU mỗi khung vẫn 3 đến 5 ms nên không phải vòng lặp game, nhưng chưa rõ nguyên nhân.
- Dựng map lưới ô: 543 ms lần đầu mỗi lần tải trang (raster ô và trường khoảng cách tới nước, 1504 x 864), 81 ms các lần vào lại.

## 9. Chỗ còn yếu

- Hai bộ hình học và va chạm cùng tồn tại (`hinh-hoc.js` cho map cũ, `hinh-hoc-o.js` cho map lưới ô), `canh.js` và `cau-ca.js` có nhánh theo kiểu map; gọn lại khi Ao Làng, Bờ Sông lên v2.
- Rig xoay mảnh nên chân tay lúc đi, quăng, kéo vẫn lệch lưới (nearest sampling làm nét nhảy hàng pixel); cần câu là đa giác của rig, không theo ô; muốn đúng tuyệt đối phải vẽ từng khung như hướng nhân vật khung hình.
- 1366x657 ở DPR 1 theo công thức ra s = 1, người chỉ cao 57 px; cấp Gần (s = 2) bù được nhưng mặc định máy tính là Vừa.
- Cá trong cảnh là bản mềm (alpha cứng, màu chưa gom bảng màu); 6 con không có bản trong cảnh (`rongCanh: null` trong `sinh-vat/du-lieu.json`: `cua-cang-may-xuc`, `lon-mop`, `dien-thoai-vang`, `con-luon-leo`, `ca-bong-cua-tam`, `kraken-con`) dùng ảnh x1 ở cỡ 1 px x1 = 1 ô.
- Phao rơi: khoảng 98,5% nằm trọn trên nước; còn lại ở chỗ nước hẹp thì hình phao đè lên mép bờ một chút.
- NPC đứng yên (rig không có tư thế rót chè, vá lưới, đánh cờ, chăn trâu); người đi lại không né nhau và không né người chơi.
- Vòng đếm cổng trên map cũ là đồ hoạ mịn; map cũ còn mép mềm tối đa 1 px thiết bị, khi camera trượt nhìn kỹ thấy mép hơi "lăn tăn".
- Tủ đồ mở ở mép phải có thể che NPC đứng bên phải màn hình; 1568x712 DPR 1,25 chọn k = 0,8 nên chữ HUD nhỏ.
- `gui-man.js` tải 52 ảnh x1 lúc nạp trang chỉ để đo bề rộng; nếu chậm thì đưa `rongX1` trong `sinh-vat/du-lieu.json` vào dùng.
- Trên giả lập điện thoại, worker giải mã ảnh của Pixi treo nên game tắt worker (`preferWorkers: false`); chưa thử trên điện thoại thật, chưa thử chạm thật (chỉ gọi hàm và bấm chuột).
- FPS chỉ đo trên trình duyệt không giao diện (trần 100 Hz); vẽ rig nhiều mảnh ảnh rời (chưa gom atlas) là chỗ tốn nhất khi số người tăng.
- Máy chủ tĩnh `python -m http.server` không gửi header chống cache nên cần Ctrl+F5 sau khi đổi ảnh.
- Chưa có nhiều người chơi thật (server); người câu giả chỉ để thử độ thoáng.
- Chữ GUI nhỏ nhất vẫn nhỏ trên điện thoại ngang: 12 px thiết kế ở 844x390 DPR 3 chỉ khoảng 8 px CSS; tăng cỡ chữ phụ cần đổi bố cục các bảng vì `#gui` zoom toàn khối.
- Nhãn dưới nút HUD ẩn ở HUD gọn (`#gui.gon`, gồm 1366x657 và điện thoại ngang) vì không đủ chỗ.
- Font Baloo 2, Nunito, Be Vietnam Pro tải từ Google Fonts (`tokens.css`); mạng chặn `fonts.gstatic.com` thì chữ rơi về font hệ thống (vẫn nét nhưng khác kiểu, bề rộng đổi nên bố cục xê dịch). Chưa tự lưu font trong repo.
