# Báo cáo ghép map Bến Ông Ba v2 vào choi.html

Map Bến Ông Ba bản mới (`ban-moi/`) được ghép vào game bản cũ `choi.html`, cả cảnh vẽ trên một lưới pixel phóng nguyên lần.
Nhân vật, NPC, người câu giả, HUD, GUI, chợ, sổ cá, tủ đồ, lưu tiến trình giữ nguyên của bản cũ.
Đây là bản MẪU cho người dùng duyệt; chưa commit, chưa push, `ban-moi/` không bị sửa.
Mở thử: `http://127.0.0.1:8765/choi.html` (thêm `?nguoi=25` để thử độ thoáng, `?dev=1` để hiện fps và lớp gỡ lỗi).

## 1. Đã ghép gì

- Bến Ông Ba trong `choi.html` là map v2: `choi.js` truyền `mapO` cho `taoCanh`, `canh.js` đọc thẳng `ban-moi/du-lieu/ben-ong-ba.json` và `ban-moi/asset/map/vat.json` mỗi lần tải trang (`cache: no-cache`), không chép số liệu.
- Từ JSON v2 dùng đủ: nền mảnh (6 ảnh 512), vật xếp theo y và mờ 50% khi người đi sau, hoạt ảnh vật và con vật theo `khung` và `fps`, con vật đi theo `duong` với `tocDo`, vùng đi được (`diDuoc` có lỗ), nước theo `loai`, `camCau`, `npc`, cổng `phai` sang Ao Làng, `spawn`.
- Code vẽ chép từ `ban-moi/src/` sang `src/game/`: `hinh-hoc-o.js` (đa giác, raster ô, trường khoảng cách tới nước, A*, điểm rơi phao), phần dựng cảnh trong `canh.js`, phần quăng phao trên lưới ô trong `cau-ca.js`.
- Ao Làng và Bờ Sông vẫn là map cũ, vẽ theo cách cũ (render texture rồi co lọc tuyến tính), qua cổng hai chiều với Bến Ông Ba v2; vào lại Bến Ông Ba từ Ao Làng thì xuất hiện ở `spawn` của cổng `phai` v2 (1400, 390).
- Nhân vật chính, NPC và người câu giả đều là rig bản cũ, đọc `rig.json` trường `"pixel"` (hiện 1672/960, khoảng 1,7417), không giả định 1,5.
- NPC lấy vị trí từ mục `npc` của JSON v2 và vẽ bằng rig, không dùng hình NPC của `ban-moi/`:
  - Ông Ba: bộ đồ Ông Ba (tóc bạc, áo bà ba nâu, quần dài đen, nón lá), vẫn mở chợ "Thu mua cá" khi bấm.
  - Chú Tư Lưới: áo ba lỗ sọc, quần đùi kaki, mũ tai bèo.
  - Cụ Tám, Cụ Chín: tóc bạc râu bạc, quần dài đen; Cụ Chín đội khăn đóng đỏ.
  - Bé Bin: áo ba lỗ xanh, quần đùi đỏ, nón lá.
- Rig và NPC không có tư thế riêng cho các việc (`rot-che`, `va-luoi`, `danh-co`, `chan-trau`), nên đứng yên.

## 2. Cách vẽ trên một lưới

- Công thức README mục 1: `s = max(1, round(min(W / 960, H / 540)), ceil(max(W / rộng map, H / cao map)))` với W, H là px thiết bị (đo bằng `ResizeObserver` hộp `device-pixel-content-box`, lệch thì dùng `innerWidth x DPR`).
- Trên map v2 canvas Pixi có đúng cỡ ô (`vw x vh` với `vw = ceil(W / s)`), `resolution = 1`, `image-rendering: pixelated`, CSS đặt rộng `vw * s / DPR` px: 1 ô = đúng s px thiết bị.
- Khung nhìn không lớn hơn map (vì có số hạng `ceil`), nên màn rộng thì thấy thêm map, không dải đen, camera kẹp trong map.
- Camera là số nguyên ô (`round(nv.x - vw / 2)`), toạ độ vật làm tròn khi dựng, phao và cá làm tròn khi đặt, dây câu là chuỗi ô 1x1 (`veCongPixel` với ô = 1).
- Vị trí người đi mượt theo giây (số lẻ) nhưng vẽ ở ô nguyên: `lamTron` làm tròn ngay trước lần vẽ của app (ticker ưu tiên -24) và `traLai` trả lại sau (ưu tiên -26), để mọi mảnh thân dời cùng nhau, không tách hàng pixel.
- Nhân vật phóng bằng `nv.scale = 1 / rig.pixel`: mảnh rig scale `rig.pixel` nên 1 pixel nhân vật đúng 1 ô; toạ độ rig đều là bội của `pixel` (bản xuất lại đã kiểm).
- Rig có chế độ `luoiO` (chỉ bật trên map v2): nhấp thở, nảy khi đi, nhấc chân làm tròn về pixel nghệ thuật; đứng yên không lắc tay và cần bằng góc lẻ; nhịp thở là nhấp 1 pixel.
  Xoay chân tay lúc đi, quăng, kéo vẫn giữ (rig xoay mảnh).
- Tuỳ chọn Góc nhìn trong Cài đặt thành cấp số nguyên: Xa = s - 1, Vừa = s, Gần = s + 1, Sát = s + 2, không nhỏ hơn mức vừa đủ che hết khung.
  Giá trị lưu là 0 đến 3; mặc định máy tính Vừa, điện thoại Gần; bản lưu cũ (100, 120, 150, 200) về mặc định.
  Trên map cũ cùng bốn cấp ứng với 100, 120, 150, 200 % như trước.
- Cá trong cảnh là bản mềm của rig: trên map v2 thu về cỡ ô (vẽ co mịn rồi cắt alpha 0 hoặc 255), rộng khoảng 23 đến 34 ô, không xoay khi bay lên.
- Ripple khi phao rơi, cá cắn: bốn khung vòng elip nở dần, mỗi nét 1 ô, màu đặc (`#F6F2E8` rồi `#B2E7F7`).

## 3. Đổi đơn vị (1 ô = 1,7417 px thế giới cũ)

| Số đo cũ (px thế giới) | Trên map v2 (ô) |
| --- | --- |
| Tốc độ đi 220 px/giây | 126 ô/giây (`TOC_DO_O`), nhịp bước của rig giữ nguyên nên chân không trượt |
| Câu được khi chân cách nước 50 px | 30 ô (`TAM_CAU`), chân đứng trên chỗ đi được |
| Phao rơi cách chân 60 đến 170 px | 36 đến 96 ô, lệch ngang nhẹ |
| Hộp chân ±11 x ±5 px | ±6 x ±3 ô |
| Ô lưới tìm đường A* 16 px | 6 ô |
| Cung bay phao 70 px, phao kéo 55 px/giây, cá bay 80 px | 40 ô, 32 ô/giây, 46 ô (mọi số trong `cau-ca.js` nhân `tl = 1 / rig.pixel`) |
| Người cao khoảng 100 px | 57 ô |
| Bấm trúng NPC 44 x 118 px | 25 x 68 ô |
| Cách NPC khi đi bán 48, 64 px; gần chợ 90 px | 28, 37 ô; 52 ô |

- Bấm lên nước khi ở xa: đi tới điểm đi được cách mép nước không quá 27 ô rồi quăng về phía điểm bấm.
- Điểm rơi phao: cùng nước câu được (không phải bờ, lá sen, vật nổi, `camCau`); không đủ rộng thì lùi dần, thử lệch ngang tới 30 ô, rồi mới chịu ô nước hẹp gần nhất.
- Cá ra theo `loai` của điểm phao rơi (truyền vào `chonCa` như `nuocId` của bản cũ); bảng loài vẫn là bảng loài của game cũ.

## 4. Người câu giả (`?nguoi=N`)

- Không có tham số: 4 người đứng câu như bản cũ (bản cũ 2 đến 5 người).
- `?nguoi=N`: `ceil(N / 2)` người đứng câu rải dọc bờ, số còn lại đi lại.
  - Chỗ đứng: ô đi được, cách mép nước 3 đến 22 ô, xa spawn, cổng, NPC trên 60 ô; chọn ngẫu nhiên với khoảng cách tối thiểu 46 ô (hạ dần 38, 30, 22, 14 nếu bờ không đủ chỗ), hướng quay về nước gần nhất, phao rơi cố định; chặn đúng bằng hộp chân.
  - Người đi lại: điểm đến là spawn, cổng, trước mặt NPC, trước quán, giếng, nhà, ghế, bảng, giàn lưới, chuồng gà và vài chỗ xa nước; tìm đường bằng A*, đứng nghỉ 1,5 đến 7 giây rồi đi tiếp, tốc độ như người chơi, không chặn đường.
- Mỗi người một rig, tóc, bộ đồ (không trùng bộ) và tên (không trùng tên); tên dạng `Sáu Mít_BếnTre`.
- Đo với `?nguoi=25`: 13 người đứng câu (khoảng cách gần nhất nhỏ nhất 48 ô, trung bình 88 ô), 12 người đi lại, 25 tên và 25 bộ đồ khác nhau, trong 6 giây 9 trên 12 người đi lại đã dời chỗ, không ai đứng trên ô bị chặn.
- Sau 4 vòng đổi map Bến Ông Ba, Ao Làng, Bờ Sông với 25 người: số đối tượng trong lớp vẽ (187) và nhãn tên (30) không đổi, không lỗi.

## 5. Cổng, bản lưu, map cũ

- Cổng v2 (`vung` dạng mảng, `den` một đích) được đổi về dạng bản cũ khi nạp; qua cổng có màn tối như trước, `nghi` chặn nảy lại.
- Bản lưu cũ `xom-cau:choi:v1` có toạ độ Bến Ông Ba cũ (4200 x 2100): từ nay toạ độ lưu kèm `kieu: "o"` khi đứng trên map lưới ô; vào map v2 mà bản lưu không có `kieu` hoặc toạ độ không đứng được thì đặt về spawn.
  Đã thử hai bản lưu cũ (toạ độ ngoài map 3990, 900 và toạ độ tình cờ nằm trong map 706, 716): cả hai về spawn (860, 560), giữ nguyên xu 777, cá trong giỏ, tên.
- Bản đồ nhỏ trong màn Bản đồ vẽ từ ảnh nền v2 (`def.goc + file`); markers cổng, NPC giữ như cũ.

## 6. Kiểm tra

Đo trong Chromium không giao diện (CDP đặt DPR thật), `?nguoi=25`, không lỗi JS ở cả bốn cỡ.

| Cỡ cửa sổ | DPR | px thiết bị | s (Vừa) | Khung nhìn (ô) | px mỗi ô đo được | Dải thừa |
| --- | --- | --- | --- | --- | --- | --- |
| 1568 x 712 | 1,25 | 1960 x 890 | 2 | 980 x 445 | 2,0000 | 0 |
| 1920 x 970 | 1,25 | 2400 x 1213 | 2 | 1200 x 607 | 2,0000 | 0 ngang, 0,98 px dọc (tràn ra ngoài, bị cắt) |
| 1366 x 657 | 1 | 1366 x 657 | 1 | 1366 x 657 | 1,0000 | 0 |
| 844 x 390 | 3 | 2532 x 1170 | 2 (điện thoại mặc định Gần: 3) | 1266 x 585 (Gần: 844 x 390) | 2,0000 | 0 |

- Cấp Gần, Sát đo ở 1920 x 970: s = 3 (800 x 405 ô), s = 4 (600 x 304 ô); cấp Xa bằng Vừa vì s - 1 nhỏ hơn mức vừa đủ che hết khung.
- Đổi cỡ cửa sổ khi đang chơi (1366, 1920, 844 DPR 3, 2560 DPR 1,5, 1568) đều ra s nguyên, canvas phủ kín, camera trong map.
- Đi bằng phím WASD và bấm chuột (bấm đất đi tới, bấm nước tự ra bờ rồi quăng), câu đủ vòng quăng, chờ, cắn, giật, kéo, cá bay lên, giơ cá, thẻ kết quả, vào giỏ.
- Quăng 600 lần ở các chỗ đứng đủ tầm: 600 trên 600 phao rơi trên ô nước câu được, 591 trên 600 nằm trọn trên nước (cả hình phao), khoảng cách rơi 28 đến 97 ô (trung vị 63).
- Chợ Ông Ba: bấm Ông Ba, nhân vật đi tới, mở chợ, bán hết giỏ (777 xu thành 1027 xu).
- Qua cổng phải sang Ao Làng và quay về (đều bằng phím), F5 giữ vị trí, xu, giỏ.
- Trang 16, 21, 22, 23 mở không lỗi với rig mới; đã thử câu cá trên Ao Làng (map cũ) bình thường.

## 7. FPS (`?dev=1&nguoi=25`)

Đo bằng `requestAnimationFrame` 7 giây đứng yên rồi 7 giây đi bốn hướng, máy yên, trình duyệt ẩn, khoảng 28 đến 30 người (kể cả NPC) trong khung hình.
Trần của trình duyệt này là 100 Hz nên số đo kẹt ở 100.

| Cỡ | Lần | Đứng yên fps (p99 ms) | Đi fps (p99 ms) |
| --- | --- | --- | --- |
| 1920 x 970, DPR 1,25 (s 2, 1200 x 607 ô) | 1 | 99,9 (10,2) | 99,4 (10,2) |
| | 2 | 99,7 (10,2) | 100 (10,1) |
| | 3 | 99,9 (10,2) | 94,4 (29,9) |
| 844 x 390, DPR 3 (s 2, 1266 x 585 ô) | 1 | 73,8 (50,2; một khung dừng 940 ms lúc nạp) | 88,4 (10,2) |
| | 2 | 99,6 (10,2) | 99,6 (10,2) |
| | 3 | 96,1 (20,2) | 99,7 (10,2) |

- Chi phí CPU mỗi khung (đo bằng ticker, đi bốn hướng): 1920 x 970 logic 0,8 ms, vẽ 2,4 ms, nhãn tên 0,3 ms (p50; p95 1,9, 4,3, 0,6); 844 x 390 logic 1,3 ms, vẽ 2,7 ms, nhãn 0,3 ms (p95 2,6, 4,5, 0,6).
- Thử `?nguoi=60` (60 người trong khung hình) ở 1920 x 970: 98,9 fps, vẽ 3,9 ms (p50).
- Dựng map: lần đầu mỗi lần tải trang 543 ms (raster ô và trường khoảng cách tới nước, 1504 x 864), các lần vào lại 81 ms (dùng lại raster).
- Có những lúc đo thấp hơn nhiều (3 đến 43 fps, khung dừng tới 1 giây) khi máy đang bận vì các terminal khác cùng chạy trình duyệt; CPU mỗi khung vẫn 3 đến 5 ms nên không phải do vòng lặp game, nhưng chưa tìm ra nguyên nhân chính xác.

## 8. Chỗ còn lo

- Xoay chân tay: rig xoay mảnh nên khi đi, quăng, kéo các mảnh xoay vẫn lệch lưới (nearest sampling làm nét tay chân nhảy hàng pixel); muốn đúng tuyệt đối phải vẽ từng khung như `ban-moi/` (README mục 4).
  Cần câu vẽ bằng đa giác của rig (không theo ô).
- 1366 x 657 ở DPR 1 theo công thức ra s = 1 nên người chỉ cao 57 px (nhỏ); cấp Gần (s = 2) bù được, nhưng mặc định máy tính là Vừa.
- Cá trong cảnh là bản mềm thu về cỡ ô (alpha cứng nhưng màu chưa gom bảng màu); cá pixel art của `ban-moi/du-lieu/ca.json` chưa dùng.
- Phao rơi: 98,5% nằm trọn trên nước; còn lại ở chỗ nước hẹp thì hình phao đè lên mép bờ một chút.
- NPC đứng yên (rig không có tư thế rót chè, vá lưới, đánh cờ, chăn trâu); người đi lại không né nhau và không né người chơi.
- Giao diện cấp Góc nhìn lưu số 0 đến 3, bản lưu cũ về mặc định; trên map cũ mặc định máy tính nay là 120% (cấp Vừa), trước là 100%.
- Map v2 đang được Terminal Vẽ map sửa: JSON đọc `no-cache` nhưng ảnh PNG vẫn theo bộ đệm trình duyệt, nên sau khi map đổi cần tải lại cứng; `rig.json` nay cũng luôn hỏi lại máy chủ vì `pixel` đổi theo lần xuất.
- FPS chỉ đo trên trình duyệt không giao diện, trần 100 Hz, chưa đo trên điện thoại thật; máy yếu thì vẽ rig nhiều mảnh ảnh rời (chưa gom atlas) là chỗ tốn nhất khi số người tăng.
- Chưa có nhiều người chơi thật (server); người giả chỉ để thử độ thoáng.

## 9. File đã sửa

- `choi.html`: chỉ chú thích đầu trang.
- `src/game/choi.js`: cấp góc nhìn, `?nguoi=N`, hồ sơ NPC v2, cá trên lưới ô, đổi đơn vị chợ, lưu `kieu`, bản đồ nhỏ, bảng dev.
- `src/game/canh.js`: nạp và dựng map lưới ô, chế độ vẽ một lưới, camera `s` nguyên, nước, NPC, cổng, ripple, `lamTron`.
- `src/game/cau-ca.js`: đơn vị theo map, quăng phao v2, người câu giả, người đi lại.
- `src/game/hinh-hoc-o.js` (mới): hàm thuần của lưới ô, chép từ `ban-moi/src/hinh-hoc.js`, thêm `vaChamTu` và `chanThem`, tìm điểm rơi phao rộng hơn.
- `src/man-hinh/rig-nhan-vat.js`: chế độ `luoiO`, `rig.json` luôn hỏi lại máy chủ.
