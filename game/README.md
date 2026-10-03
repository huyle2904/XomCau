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
- Phần chơi chung khởi tạo song song với cảnh, không giữ màn tải nếu request `choi-chung/du-lieu.json` đứng chờ.
  Người chơi có thể vào và đi lại trước khi dữ liệu mạng về; khi khởi tạo xong, game nối vào phòng của map đang đứng.
  Kiểm tra hồi quy bằng cách giữ request này trong trình duyệt: màn chào phải xuất hiện, nút vào và đi lại phải dùng được; trả request về thì chip phòng phải hoạt động mà không tải lại trang.
- Nối GUI (`G.ket`) trước nhiệm vụ (`NV.ket`): nạp bản lưu qua ngày có thể gọi ngay móc `bao('ngayMoi')`, móc này cập nhật HUD và cần GUI sẵn sàng.
  Kiểm tra hồi quy với bản lưu đã xong hướng dẫn và có `viecNgay.ngay` là hôm trước: vào game được, có 3 việc mới, xu, cá, mồi và cần giữ nguyên.
  Bản lưu cùng ngày phải giữ tiến độ và trạng thái đã nhận thưởng; bản lưu trước khi có hướng dẫn và người đang làm hướng dẫn vẫn vào được.
- Phím: WASD hoặc mũi tên đi, Space câu (giữ để lấy đà, thả để quăng; bấm để giật; giữ để cuộn), B giỏ cá, R cần câu, T tủ đồ, F sổ cá, H chợ cá, M bản đồ, N việc (người mới, việc hôm nay), L loa phường, P hồ sơ, Enter chat, Esc đóng hoặc mở cài đặt.
- Chuột hoặc chạm: nút tròn Câu làm như Space (giữ, thả); bấm đất để tự đi, bấm mặt nước để tự ra bờ rồi quăng về phía điểm bấm (lúc cá cắn thì bấm mặt nước là giật), bấm NPC để đi tới nói chuyện (NPC bán hàng có nút "Xem hàng").

### Tham số URL

| Tham số | Tác dụng |
| --- | --- |
| `?dev=1` | Bảng gỡ lỗi bên trái (map, toạ độ, fps, s và khung nhìn theo ô, thanh góc nhìn % cho map cũ), phím G hoặc nút G bật lớp va chạm, vùng đi được, nước, cổng. |
| `?nguoi=N` | N người câu giả trên map lưới ô (Bến Ông Ba, Phố Cầu Son; 0 đến 80) để thử độ thoáng: khoảng một nửa đứng câu rải dọc bờ, cách nhau khoảng 46 ô, số còn lại đi lại giữa các điểm đến (sân, quán, cửa hàng, quầy cá, bến). Không có tham số thì mỗi map có 4 người đứng câu. |
| `?phong=<map>-<số>&moi=<tên>` | Link mời chơi chung: mở thẳng map đó, vào đúng phòng đó nếu còn chỗ; `moi` là tên người mời (màn chào "<tên> mời bạn câu ở <map>", vào phòng thì ra đứng cạnh người đó); `?phong=<map>` (không số) là link tạo lúc ngoại tuyến, máy chủ tự xếp phòng (mục 6, Khoe và link mời). |
| `?mang=0` | Tắt chơi chung, chơi một mình (chip "Ngoại tuyến"). |
| `?sucChua=N`, `?khu=that` | Chỉ ở máy làm game: sức chứa phòng N để thử phòng đầy; vào phòng của game thật thay vì phòng thử. |
| `?suKien=<id>[:giây]` | Thử sự kiện theo map: sự kiện `id` dài `giây` (mặc định như dữ liệu), lặp mỗi `giây + 30` giây, mọi tab cùng tham số cùng lịch (`choi-chung/README.md`, mục Sự kiện theo map). |

Các tham số ghép được: `?dev=1&nguoi=25`.
Người câu giả có rig, tóc, bộ đồ và tên khác nhau; họ chỉ mặc đồ đã phát hành (`vat-pham/du-lieu.json`), không mặc đồ riêng của NPC hay đồ có bản quyền.

## 2. Cấu trúc

| File | Việc |
| --- | --- |
| `choi.js` | Nối mọi thứ: cảnh, câu, GUI, lưu, phím, HUD theo cảnh (gợi ý, nhãn tên không chồng, mũi tên chỉ đích), bản đồ nhỏ, người câu giả, nhiệm vụ, âm thanh, bảng dev. Có `window.xomCau` để kiểm tra tự động. |
| `canh.js` | Cảnh map trên PixiJS: nền mảnh, vật xếp theo y, mờ khi đi sau, NPC, va chạm, tìm đường A*, camera, cổng, gợn nước. Hai kiểu map (mục 3). |
| `cau-ca.js` | Vòng câu của người chơi (lấy đà, quăng, chờ, rỉa, cắn, giật, kéo, đứt dây, sổng, cá lên tay, giơ cá; móc `khiDoiBuoc`, âm thanh) và người câu giả (vòng giản lược, đi lại); vẽ phao, dây câu ở lớp mịn (`dsMin`), bóng cá dưới nước ở lớp cảnh (mục 6, Vòng câu). |
| `luat-cau.js` | Luật vòng câu, hàm thuần: chỉ số cần từ `chiSo`, `hieuUng`; thước lực quăng; chọn loài theo bậc với mồi, cần; thời gian chờ, rỉa, cửa sổ giật; trận kéo (lực căng, cá giãy, đứt dây, sổng). |
| `gui-cau.js`, `gui-cau.css` | GUI pixel của vòng câu trên cảnh: thước lực lúc lấy đà, bảng kéo (lực căng, tiến độ, lời nhắc), màu dấu "!" theo bậc. |
| `can-cau.js` | Hình cần câu vẽ mịn cho 6 loại (4 cần và 2 skin): thân thon, cán, khoen, máy quay, chi tiết theo loại; lớp `Ghi` ghi lệnh vẽ rồi phát lại ở Canvas2D. |
| `ung-dung/` | Khung chạy trên điện thoại: `khung-chay.js` và `khung-chay.css` (xoay ngang, toàn màn hình, gợi ý cài, chặn cử chỉ, vùng an toàn), manifest, icon ứng dụng (`gui/cong-cu/dung_icon_ung_dung.py` dựng lại icon). |
| `gui-man.js` | Các màn GUI (chào, kết quả, giỏ cá, cần câu, tủ đồ, sổ cá, nói chuyện với NPC, cửa hàng NPC, bản đồ, loa, hồ sơ và danh hiệu, cài đặt, khoe, xác nhận, chọn mồi, việc), khung theo dõi việc, bảng tin (`themTin`), loa phường (`docLoa`, `docTinMap`), cộng thưởng (`nhanThuong`) và trạng thái người chơi `S`. |
| `nhiem-vu.js` | Luật và trạng thái nhiệm vụ (không DOM): chuỗi người mới với Ông Ba, 3 việc mỗi ngày đổi lúc 5 giờ sáng giờ Việt Nam, đếm sự kiện `su(loai, du)`, thưởng, bỏ qua, đích của mũi tên (mục 6, Người mới và việc ngày). |
| `danh-hieu.js` | Luật và trạng thái danh hiệu (không DOM): điều kiện theo `loai` đọc từ `danhHieu` của `vat-pham/du-lieu.json`, tiến độ, đạt thì thưởng và báo, đeo danh hiệu (mục 6, Danh hiệu). |
| `the-share.js`, `qr.js` | Thẻ khoe 1080x1350 vẽ bằng Canvas2D (thẻ cá, thẻ tin loa phường) kèm dòng mời và mã QR; `qr.js` tự sinh mã QR (chế độ byte, mức sửa lỗi M, phiên bản 1 tới 10), không gọi dịch vụ ngoài (mục 6, Khoe và link mời). |
| `am-thanh.js` | Âm thanh tổng hợp bằng WebAudio, không file âm thanh: tiếng động `amThanh.phat(tên)`, tiếng môi trường và nhạc nền ngũ cung theo map (mục 6, Âm thanh). |
| `rig-nhan-vat.js` | Bộ vẽ rig ghép mảnh dựng từ `nhan-vat/anh/rig.json` (diễn viên mềm, lọc tuyến tính có mipmap): tư thế đứng, đi, lấy đà (`nap`: giữ ở cuối cú vung), quăng, chờ, cắn, kéo (cần cong, tay run theo `cangDay`), giơ cá; dùng chung cho game và trang xem. |
| `hinh-hoc.js` | Hàm thuần cho map cũ: đa giác, va chạm theo hộp, A*, camera, điểm rơi phao theo px thế giới. |
| `hinh-hoc-o.js` | Hàm thuần cho map lưới ô: đa giác thành lưới ô, trường khoảng cách tới nước, va chạm theo hộp chân, A*, điểm rơi phao theo ô; hằng số lưới và luật câu ở đầu file. |
| `du-lieu.js` | Mọi đường tới ảnh, map, rig (`DUONG`; `DUONG.maps` là các map có trong game), tên map (`TEN_MAP`, cả map đang ẩn và chưa dựng), và `taiDuLieu()` đọc 3 file JSON dữ liệu. |
| `bac-hiem.js` | Bậc độ hiếm: tên, điểm bảng vàng, kinh nghiệm, trọng số chọn bậc cá (rác theo mồi). Là luật game, không phải dữ liệu từng loài. |
| `tokens.css` | Màu, font (`--font-tieu-de`, `--font-chu`; trong game chữ thường là Be Vietnam Pro), bậc độ hiếm `--r-<bậc>` (thẻ share đọc màu bậc, font từ đây). |
| `gui-pixel.css` | Thành phần GUI pixel kiểu bản cũ (commit `ed8b846`): khung gỗ, tre, giấy dó, sơn mài đỏ, nút có gờ, chip, huy hiệu, thanh, nhãn độ hiếm, bóng nói, nút tròn câu, lớp chữ `tx-*`, ảnh thẻ `.anh-the`, vùng an toàn `--at`, `--ap`, `--atr`, `--ad` (`gui/README.md`). |
| `gui-co.js` | Cỡ GUI theo thiết bị: `datCoGui()` zoom `#gui` để mỗi pixel GUI là n px thiết bị nguyên, đặt viền chữ cứng `--tv*`, lớp `gon`, `dien-thoai`, phát sự kiện `gui-doi-co`; `heSoGui()` là hệ số zoom hiện tại. |
| `gui-man.css` | Bố cục HUD và từng màn (bố cục máy tính đầy đủ, khung pixel bản cũ). |
| `choi.css` | Bố cục trang game: canvas, nhãn trên cảnh, thông báo, HUD gọn (`#gui.gon`), HUD và hộp thoại điện thoại kiểu pixel (`#gui.dien-thoai`). |
| `vendor/pixi-8.21.0.min.js` | PixiJS 8.21. |
| `mang.js` | Lớp mạng chơi nhiều người: đăng nhập ẩn danh, xếp phòng, kênh Supabase Realtime, presence, gửi theo ngân sách tin, nối lại (`choi-chung/README.md`). |
| `choi-chung.js`, `choi-chung.css` | Nối mạng vào game: người chơi khác trên cảnh, chat thật, biểu cảm, thẻ người, chip phòng, đổi phòng và mời bạn trong Bản đồ, bớt người câu giả. |
| `su-kien.js` | Sự kiện theo map: giờ chung (giờ máy chủ), lịch từ `choi-chung/du-lieu.json` `suKien`, hiệu ứng lên cá (`suKien` của loài), chip đếm ngược, loa, Thi câu Hồ Son (bảng cả phòng, chốt, thưởng). |
| `ca-to.js` | Cá to nhất hôm nay theo map: ghi kỷ lục của mình (Supabase `ghi_ca_to`), thẻ "Cá to hôm nay" trong Hồ sơ. |
| `loc-chat.js` | Lọc từ tục tiếng Việt, link, số điện thoại trong chat và tên người khác. |
| `vendor/supabase-js-2.117.2.min.js` | supabase-js 2.117.2 một file ES module (cách dựng ở `choi-chung/README.md`), chỉ nạp khi vào game. |

### Dữ liệu game đọc

| File | Nội dung | README |
| --- | --- | --- |
| `sinh-vat/du-lieu.json` | 65 sinh vật: tên, độ hiếm, map, nước, cm, giá, hành vi, câu meme; game chỉ ra cá và Sổ cá chỉ đếm 32 con của 2 map đang mở. | `sinh-vat/README.md` |
| `npc/du-lieu.json` | NPC: tên, bộ đồ, vai, lời nói chuyện, cửa hàng (nhóm hàng bán), nhiệm vụ (`nhiemVu`: chuỗi người mới, việc ngày). | `npc/README.md` |
| `vat-pham/du-lieu.json` | Cần, skin, mồi, vật liệu, giá và phát hành đồ mặc, bạn đồng hành, đồ của người mới. | `vat-pham/README.md` |
| `map/<id>/<id>.json` | Map: nền, vật, vùng đi được, nước, cổng, vị trí NPC. | `map/README.md` |
| `nhan-vat/anh/rig.json` | Rig nhân vật: xương, đồ theo ô, mặt, danh mục tủ đồ, sinh vật trong cảnh (`ca`: ảnh, tên, cm, rộng). | `nhan-vat/README.md` |
| `choi-chung/du-lieu.json` | Chơi nhiều người: máy chủ, sức chứa phòng, ngân sách tin, chat, 6 biểu cảm, từ cấm, lịch và hiệu ứng sự kiện theo map. | `choi-chung/README.md` |

Ảnh sinh vật, vật phẩm trong GUI là ảnh thẻ nét (`DUONG.sinhVat.the`, `DUONG.vatPham.the`, bóng mục chưa mở `theBong`); `gui-man.js` chọn thư mục theo id có trong `vat-pham/du-lieu.json` hay không (chỗ dùng: `gui/README.md`, mục Ảnh sinh vật, vật phẩm).
Sinh vật giơ trên tay là ảnh mềm `sinh-vat/anh/canh/` (`DUONG.anhCa`), co về đúng `rig.ca[id].rong` px thế giới.

## 3. Hai kiểu map

| | Map lưới ô (Bến Ông Ba, Phố Cầu Son) | Map cũ (Ao Làng, Bờ Sông; đang ẩn) |
| --- | --- | --- |
| Dữ liệu | `map/<id>/<id>.json`, `vat.json`, `vat.png`, `nen/` | `map/<id>/<id>.json`, `nen/`, vật ở `map/vat-cu/` |
| Đơn vị | ô (1 ô = 1 pixel nghệ thuật của map = `HO.PX_O` px thế giới cũ) | px thế giới (người cao 100 px) |
| Cách vẽ | Canvas cỡ px thiết bị, cảnh phóng nguyên lần s (mục 4) | RenderTexture (cảnh nearest) rồi co lọc tuyến tính ("sharp bilinear") |
| Va chạm | Lưới ô đã co theo hộp chân (±6 x ±3 ô) | Đa giác `diDuoc`, `chan`, hộp vật |
| Nước, câu | Raster đa giác `nuoc` theo `loai`; câu được khi chân cách mép nước câu được không quá 30 ô | Đa giác `nuoc`, mặt nạ màu nền; câu được khi cách mép nước không quá 50 px |

`canh.js` biết kiểu map qua `maps[id].vat` (có là map lưới ô).
Đường ảnh trong JSON map tính từ thư mục chứa JSON; vật map cũ tính từ thư mục chứa `map/vat-cu/atlas.json`.
Map trong game là các map có trong `DUONG.maps` (`du-lieu.js`): Bến Ông Ba và Phố Cầu Son. Ao Làng, Bờ Sông là map cũ tạm gác, đã bỏ khỏi `DUONG.maps` (dữ liệu giữ trong `map/`, thêm lại một dòng `{ json }` là chạy lại được); không còn map cũ thì `canh.js` không tải `map/vat-cu/atlas.json`.
Bản lưu đang ở map không còn trong game (người chơi cũ ở Ao Làng, Bờ Sông) thì vào lại ở spawn Bến Ông Ba, xu, cá, đồ giữ nguyên (`choi.js` ngay sau khi nạp bản lưu).
Map cũ đóng băng tới khi dựng Ao Làng, Bờ Sông v2; khi đó xoá nhánh map cũ ở `canh.js`, `cau-ca.js`, `hinh-hoc.js` và thư mục `map/vat-cu/`.
Cổng hai chiều: vào lại một map từ cổng thì xuất hiện ở `spawn` của cổng đó (cổng phải Bến Ông Ba sang cổng trái "Xe buýt" của Phố Cầu Son và ngược lại).
Cổng sang map chưa có trong `DUONG.maps` (cổng phải "Xe khách" của Phố Cầu Son sang Đồi Thông Thác Bạc) thành cổng `dong-tam`: bước vào thì thông báo "Xe khách đi Đồi Thông Thác Bạc: Sắp mở" (tên map do `tenMap` của `choi.js`), không chuyển map, không lỗi.

## 4. Luật một lưới (map lưới ô)

- Cảnh pixel (map, vật, con vật, gợn nước) cùng một lưới ô: không xoay, không co giãn lẻ, chỉ lật ngang. Diễn viên mềm (nhân vật, NPC, người câu giả, cá giơ tay) và bóng dưới chân của họ không thuộc lưới: lọc tuyến tính có mipmap, đi mượt không làm tròn về ô. Cần câu, dây câu, phao, vòng đếm cổng vẽ mịn ở lớp riêng (mục "Hai lớp vẽ").
- `s = max(1, round(min(W / 960, H / 540)), ceil(max(W / rộng map, H / cao map)))` với W, H là px thiết bị (đo bằng `ResizeObserver` hộp `device-pixel-content-box`, lệch thì lấy `innerWidth x DPR`).
- Canvas Pixi cỡ px thiết bị (`vw * s` x `vh * s`, `vw = ceil(W / s)`, `vh = ceil(H / s)`), `theGioi` phóng s lần: map, vật, gợn nước nearest phóng nguyên lần; nhân vật, NPC, người câu giả, cá lọc tuyến tính có mipmap (mảnh ảnh gốc co khoảng 3 lần mà không lấp lánh).
- Khung nhìn không lớn hơn map (nhờ số hạng `ceil`), nên màn rộng thì thấy thêm map, không dải đen, camera kẹp trong map.
- Camera làm tròn về px thiết bị (1/s ô) để người đi mượt mà ô map vẫn trùng lưới px thiết bị. Vật làm tròn khi dựng.
- Vị trí người đi mượt theo giây (số lẻ), không làm tròn.
- Bóng dưới chân (`taoNhanVat` trong `canh.js`, số ở `BONG`): elip mềm 54 x 17 đơn vị rig, tâm đậm, viền mờ dần, sắc nâu than ấm, blend `multiply` nên nền tối đi mà vẫn giữ sắc đất, cỏ, đá; là con của nhân vật nên đi theo người từng px thiết bị, không nhích theo ô.
  Bóng cũ là elip pixel nhạt bám lưới ô, nhích từng ô so với người đi mượt, làm diễn viên mềm trông như dán lên map (`tai-lieu/danh-gia/choi-thu-01.md`).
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
  Chạy ngay trước lần vẽ của app (ticker ưu tiên -24,5) nên cần luôn khớp bàn tay vừa vẽ.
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
| Cung bay phao 70 px, phao kéo 55 px/giây (95 lúc cá giãy), cá bay 80 px | 40 ô, 32 ô/giây (55 ô/giây), 46 ô (mọi số trong `cau-ca.js` nhân `tl()`) |
| Người cao khoảng 100 px | 57 ô |
| Bấm trúng NPC 44 x 118 px | 25 x 68 ô |
| Cách NPC khi đi bán 48, 64 px; gần chợ 90 px | 28, 37 ô; 52 ô |

- `canh.tl()` trả số ô (hoặc px thế giới) trên mỗi px thế giới cũ: 1 trên map cũ, `1 / HO.PX_O` trên map lưới ô; mọi số đo cũ nhân `tl()` khi chạy trên map lưới ô.
- Điểm rơi phao: cách chân từ 36 ô tới tầm quăng của cần theo lực quăng (tối đa 96 ô, mục 6 "Vòng câu"), lệch ngang tới 4 ô, trên nước câu được (không phải bờ, lá sen, vật nổi, `camCau`); không đủ rộng thì lùi dần, thử lệch ngang tới 30 ô, rồi mới lấy ô nước hẹp gần nhất.
- Bấm lên nước khi ở xa: đi tới điểm đi được cách mép nước không quá 27 ô rồi quăng về phía điểm bấm.
- Bấm mặt nước lúc cá đang bay lên hoặc đang giơ khoe thì bỏ qua (`batDauCau` trong `cau-ca.js`): quăng lại lúc đó sẽ ghi đè bước câu, mất màn kết quả (thẻ cá lần đầu, kỷ lục) hoặc mất luôn con cá.
  Đang lấy đà, đang kéo, vừa đứt dây hay sổng cũng bỏ qua (chạm nhầm không làm mất con đang kéo); lúc phao chìm (cá cắn) thì bấm mặt nước là giật.
- Cá ra theo `loai` của điểm phao rơi (`luat-cau.js` `loaiTaiCho`): con có `nuoc` chỉ ra ở loại nước đó, con không kén nước ra mọi nơi; loại nước không con nào thì lùi về rác của map, rồi mọi con của map; map không có loài nào thì báo "Chỗ này chưa có cá nào" và cất cần (vòng câu không kẹt); loài chưa có ảnh trong cảnh (`ca` của `rig.json`) không ra, báo một lần trong console; chọn bậc rồi chọn loài (mục 6, "Vòng câu").

## 6. Cách chơi và luật game

- Câu ở bất kỳ chỗ nào chân đủ gần nước (mục 5), không có ô chỗ câu cố định; xa nước thì nút câu mờ và gợi ý "Lại gần mép nước để câu" (tới khi đã quăng được 3 lần, mục HUD dưới đây).
- Vòng câu: giữ nút để lấy đà, thả để quăng; chờ phao chìm hẳn rồi giật; giữ để cuộn, nhả khi cá giãy; chi tiết và số ở "Vòng câu" dưới đây.
  Lần đầu câu một loài, kỷ lục mới hoặc cá Hiếm trở lên thì mở thẻ cá, còn lại hiện bảng báo nhỏ bên phải.
- Qua map: đi vào cổng ở mép map, đứng 0,35 giây; bản đồ (M) có "Đi nhanh tới" cho map đã tới, hồi 30 giây. Mỗi lần đổi map (cổng, đi nhanh, vào lại game với map đã lưu) có màn xe buýt (mục "Màn xe buýt" dưới đây).
- Bấm NPC nào cũng được: nhân vật đi tới đứng chéo trước mặt, mở hộp nói chuyện (tên, vai, một câu đổi theo ngày, "Nói tiếp"); NPC bán hàng có nút "Xem hàng" mở cửa hàng của riêng NPC đó, chỉ các thẻ NPC bán (`cho.nhom` trong `npc/du-lieu.json`).
- Nút "Chợ cá" (H) đi tới NPC trong map thu mua cá (hoặc NPC bán đúng thẻ cần mở, như "Ra chợ mua mồi" trong giỏ); map không có ai bán thì báo mở Bản đồ.
- Ông Ba (Bến Ông Ba) bán đủ 4 thẻ (bán cá, mồi, cần, trang phục). Phố Cầu Son mỗi NPC một tiệm: anh Tuấn (cần, mồi trừ bánh mì), cô Mai (trang phục), cô Ba (mồi bánh mì), bà Sáu (thu mua cá); chú Bảy, bé Na, chị Hai, ông Tư, bác tài chỉ nói chuyện. Người mới có 200 xu, nón lá, hai kiểu tóc và bộ ba lỗ trắng; Cần Tre và 20 giun do Ông Ba tặng ở bước đầu chuỗi người mới, chưa có cần thì bấm câu chỉ báo "Chưa có cần câu, ra gặp Ông Ba".
- Có hơi người: người câu giả thỉnh thoảng câu được cá (chữ bay; bảng tin chỉ báo cá từ Hiếm trở lên) nhưng không bao giờ chat; mỗi người chơi thật trong phòng thay một người câu giả; loa phường chỉ đọc tin mới (mục HUD dưới đây).

### Phố Cầu Son trong game

- Map thứ hai (`map/pho-cau-son/`, `map/README.md` mục 14): đi cổng tre mép phải Bến Ông Ba (chữ "Phố Cầu Son") tới trạm xe buýt mép trái phố (chữ "Xe buýt") qua màn xe buýt, về cũng vậy; đã tới thì đi nhanh bằng Bản đồ (xuất hiện ở spawn quảng trường).
- Bản đồ có 3 thẻ (`VUNG` của `gui-man.js`): Bến Ông Ba, Phố Cầu Son, Đồi Thông Thác Bạc (`sapMo`: thẻ khoá, chip "Sắp mở", không đi nhanh); cổng "Xe khách" ở bến xe mép phải phố báo "Sắp mở" (mục 3). Cầu Phố mép dưới chặn rào "đang sửa" (vùng đi được dừng trước rào), không phải cổng.
- Cá theo `nuoc[].loai` của chỗ phao rơi (`tai-lieu/thiet-ke/thiet-ke-game.md` mục 1.2): `ho` (Hồ Son: Cá Chép, Trắm Cỏ, Sặc Rằn, Rô Phi Công, Diêu Hồng, Dép Tổ Ong, Heo Đất), `quanh-dao` (nước cách đảo tháp, Cầu Son không quá 40 ô: Cá Hường, Rùa Tai Đỏ, Cá Koi, Cá Chép Hóa Rồng, cùng Trắm Cỏ, Heo Đất), `dai-phun` (Cá Vàng Mắt Lồi, Đồng Xu Ước Nguyện, Vé Số Trật, cùng Sặc Rằn), `song` (gần bờ kè: Cá Lau Kiếng, Cá Tra, Bánh Xe Đạp, Nón Bảo Hiểm, Điện Thoại Cục Gạch Vàng), `song-sau` (xa bờ, quanh Cầu Phố, bến tàu: Cá Lăng, Cá Hô, cùng Cá Lau Kiếng, Bánh Xe Đạp); loại nước nào cũng có cá Thường và rác.
  Muốn câu quanh đảo thì đứng trên Cầu Son hay đảo, quăng gần; đài phun câu từ sân đá ngay dưới thành bồn.
- Sổ cá và hồ sơ chỉ đếm, chỉ có tab của map đang mở (`VUNG_MO`, `LOAI_MO`: 11 + 21 = 32 loài); loài của Ao Làng, Bờ Sông, Đồi Thông vẫn trong `LOAI` (cá cũ trong giỏ vẫn bán được) nhưng không ra ở đâu.
- 9 NPC (`npc/du-lieu.json`) đứng theo mục `npc` của JSON map, bấm vào là nói chuyện, NPC bán hàng có "Xem hàng" (mục trên); `viec` chưa có tư thế nên đứng yên như Bến Ông Ba. Phím H ở phố ra bà Sáu (thu mua).
- Con vật (`conVat`): 2 thuyền đạp vịt trên hồ, 4 bồ câu trên sân đài phun, 2 chuồn chuồn; tàu buýt sông có `chuKy: 600`, `dung: [[1, 30]]`: mỗi 10 phút (tính theo `Date.now()` nên mọi người chơi thấy cùng lúc) chạy vào từ mép phải, cập bến tàu 30 giây rồi ra mép trái, ngoài lượt chạy thì ẩn (`canh.js` `capNhatO`, định dạng ở `map/README.md` mục 6).
- Loa phường có tin riêng của phố (`TIN_CO_DINH` map `pho-cau-son`); tin "Cá Chép giá gấp đôi" theo map của Cá Chép nên giờ đọc ở phố. Danh hiệu liên quan map (mục Danh hiệu): Tay Câu Phố Hồ (mở hết cá Thường, Khá ở phố), Chúa Hồ Son (mở hết cá ở Hồ Son), Dân Khắp Xóm (tới mọi map đang mở), Khắc Tinh Cá Chép, Người Gọi Rồng (Cá Chép Hóa Rồng), Vua Hồ Son (thắng Thi câu Hồ Son).

### Vòng câu

Luật và số chung ở `luat-cau.js` (hàm thuần, không DOM, chạy thử được ngoài trình duyệt); số riêng của từng loài (`keo` trong `sinh-vat/du-lieu.json`), từng cần (`chiSo`, `hieuUng`) và từng mồi (`rac`, `hiem`, `cho` trong `vat-pham/du-lieu.json`) nằm ở dữ liệu.
Vòng chạy ở `cau-ca.js`, thước lực và bảng kéo ở `gui-cau.js`, `gui-cau.css`, nối ở `choi.js` (`chonCa`, `doKho`, `canDung`, `moiDung`, `matMoi`).
Một vòng khoảng 10 đến 15 giây với cá Thường, 15 đến 20 giây với cá Khá trở lên.

1. Quăng: giữ nút Câu (hoặc Space) để lấy đà; nhân vật vung cần ra sau và giữ ở đó (tư thế `nap` của rig), thước lực trên đầu chạy từ rỗng tới đầy rồi về, chu kỳ 1,4 giây.
   Thả tay là quăng, xa theo lực: 36 ô tới tầm quăng của cần (Cần Tre khoảng 73 ô, Cần Máy 86 ô).
   Thả khi vệt vào vạch vàng (từ 86%) là "Quăng đẹp!": chờ cá ngắn hơn 25% và cá Khá trở lên dễ ra hơn 25%.
   Bấm nhanh (dưới 0,18 giây) là lực vừa 55%; bấm mặt nước vẫn quăng thẳng tới điểm bấm như cũ (lực vừa, không thước).
2. Chờ: phao nổi 3 tới 7,5 giây (nhân `cho` của mồi, nhân 0,75 nếu quăng đẹp); con dưới phao được chọn ngay lúc phao rơi.
   Bản cũ chờ 1,8 tới 4,2 giây, ngắn quá không kịp đọc phao (`tai-lieu/tham-khao/game-cau-ca/bao-cao.md` mục 0.3); 3 tới 7,5 giây vẫn giữ một vòng dưới khoảng 15 giây.
   Cá rỉa 0 tới `keo.ria` lần (mặc định 2, cá hay rỉa 3 tới 4), mỗi lần phao chìm nửa bóng 0,22 giây; rác không rỉa.
   Con không phải rác hiện bóng một màu dưới nước, dài theo cỡ con đó trong cảnh (cá to bóng to), bơi từ xa lại gần phao trước lần rỉa đầu, nằm dưới phao lúc cắn và kéo (như bóng cá của Animal Crossing).
   Giật lúc phao chưa chìm hẳn là "Giật sớm": cá sợ bỏ đi, chọn con khác, chờ thêm 1,2 giây.
3. Cắn: phao chìm hẳn (chỉ còn chóp que và vòng gợn), "!" trên đầu (cá Hiếm trở lên đổi màu theo bậc `--r-*`, như Fisch), nút đỏ "Giật!".
   Cửa sổ giật là `keo.cuaSo` nhân hệ số Độ nhạy của cần (Cần Tre: cá Thường khoảng 1,15 giây, Khá 0,95, Hiếm 0,75, Quý 0,65, Thần Thoại 0,5); trễ thì "cá chạy", chờ con khác; Cần Khương Tử Nha thì cá tự cắn câu.
4. Kéo (`taoTranKeo`): giữ để cuộn, thả để nhả; lực căng tính theo đơn vị của "Độ bền" cần (Cần Tre chịu 80, Cần Máy 95).
   Giữ thì lực căng tiến về lực cá + 30 (lên chậm, 0,35 giây), thả thì về lực cá x 0,25 (xuống nhanh, 0,22 giây).
   Cá nghỉ kéo `keo.luc`; giãy kéo `keo.giay` trong `keo.dai` giây, cách nhau khoảng `keo.nhip` giây, báo trước 0,45 giây (phao lắc, lời "Cá sắp giãy..."); cá lì (`keo.bat` cao) báo ngắn hơn, có khi giãy kép, đổi phía lao ngang; cá mệt dần (lực giảm tới 25% khi gần lên).
   Căng vượt sức chịu quá 0,2 giây là đứt dây (mất cá, mất mồi); căng dưới 15% sức chịu quá 1,6 giây là cá sổng (mất mồi).
   Tiến độ tăng theo tốc độ cuộn của cần chia `keo.ben` (giây cuộn liền tay), lúc cá giãy chỉ tăng 30%; thả lúc cá giãy thì cá kéo dây ra; đủ tiến độ thì cá bay lên đầu, khoe, vào giỏ.
   Cá Thường giữ liền tay cũng không đứt Cần Tre (căng tới khoảng 90%); cá Khá trở lên phải nhả khi giãy; cá Quý trở lên với Cần Tre căng sát vạch đứt ngay cả lúc cá nghỉ, nên phải nâng cần hay đổi cần tốt.
5. Đứt dây: dây biến mất, phao trôi ra mờ dần 1,1 giây; sổng: phao nổi lên rồi cuốn về ngọn cần 0,75 giây; cả hai về bước `khong`, phải quăng lại.
   Đi chỗ khác lúc đang kéo cũng mất cá và mất mồi.

Mồi chỉ trừ khi cá đã cắn câu (câu được, đứt dây, sổng); giật sớm, giật trễ không mất mồi.

Bảng kéo (GUI pixel bản cũ: khung gỗ mỏng, rãnh `thanh.png`, vệt `thanh-xanh`, `thanh-vang`, `thanh-do`) đặt trên đầu nhân vật; quay lên (phao ở phía trên) thì đặt dưới chân để không che mặt nước chỗ phao; đứng sát mép màn thì lệch vào trong; nằm trên chữ bay của người khác.
Hàng "Dây": vệt lực căng (xanh khi ổn, vàng khi chùng, đỏ từ 85%), vùng chùng tối màu nước ở đầu trái, vùng nguy đỏ thẫm ở cuối (tới mép phải là đứt); hàng "Cá": vệt vàng tiến độ.
Lời nhắc trên khung theo thứ tự ưu tiên: "Sắp đứt dây! Nhả tay!", "Dây chùng! Giữ để cuộn!", "Cá giãy! Nhả tay!" hoặc "Cá giãy! Giữ chắc!" (căng dưới 70%), "Cá sắp giãy...", "Đang cuộn...".
Thước lực lúc lấy đà là một rãnh trên đầu, vạch vàng thẫm ở cuối là vùng quăng đẹp, vệt đổi vàng khi vào vùng đó.
Độ dài vệt và mốc vùng làm tròn về pixel nghệ thuật (2 px thiết kế); dây ửng đỏ và cần cong, tay run theo lực căng (rig `cangDay`).
Mũi tên chỉ đích của chuỗi người mới ẩn khi đang câu để không đè bảng kéo.

Chọn loài (`chonLoai`, không bao giờ ném lỗi): rác thường ra đúng tỉ lệ `rac` của mồi (không phụ thuộc số loài rác ở chỗ đó), mỗi con rác hiếm (`hiemHon`: Heo Đất, Điện Thoại Cục Gạch Vàng) ra thêm đúng 2% số lần câu ở chỗ nó có (`RAC_HIEM`; Cần Nam Châm gấp 3) dù chỗ đó có rác khác hay không; phần còn lại chọn bậc cá theo `TRONG_SO` của `bac-hiem.js` (Thường 55, Khá 22, Hiếm 7, Quý 1,6, Huyền Thoại 0,35, Thần Thoại 0,08) nhân tác dụng mồi, nết cần, quăng đẹp; bậc không có loài ở chỗ đó dồn phần của nó về bậc thấp nhất có loài (nên cá Hiếm trở lên giữ đúng tỉ lệ dù chỗ đó ít loài); rồi chọn loài trong bậc (loài kén loại nước này gấp 4, cá `hiemHon` 0,15; loài có `heSo` của sự kiện ra gấp `heSo` lần trong bậc, và phần của bậc nhân theo tổng trọng số mới chia tổng cũ, nên loài đó ra nhiều hơn thật chứ không chỉ lấn chỗ loài cùng bậc).
Sự kiện theo map (`su-kien.js` `locLoai`, gọi trong `chonCa` của `choi.js` cho cả người chơi và người câu giả): ngoài giờ bỏ loài `suKien.chi`, trong giờ (và phao trong `vung` của sự kiện) gắn `heSo` = `suKien.gap`; thời gian chờ cá cắn nhân `moc.heSoCho(id, phao)` (= 1 / `suKien.nhanh`).
Hết mồi (tay không): chỉ ra rác (40%) và bậc cá thấp nhất ở chỗ đó (thường là cá Thường).
Thử bằng mô phỏng (127.400 lần chọn trên mọi map, mọi loại nước có và không có, mọi mồi, cộng các ca lạ: bậc lạ, chỉ rác hiếm, `heSo` 0, cần rỗng, danh sách rỗng): không lần nào lỗi, map có loài thì luôn ra một loài của map.
Bản cũ chọn thẳng từng loài theo trọng số bậc nên chỗ có hai loài rác ra rác gấp đôi, và Lon Móp (20 xu) đắt hơn Cá Lòng Tong (10 xu); người chơi thử thấy gần nửa số lần câu ra rác.

| Mồi | Giá | Rác | Tác dụng khác |
| --- | --- | --- | --- |
| Tay không | 0 | 40% | chỉ bậc cá thấp nhất ở chỗ đó |
| Giun đất | 5 | 17% | không |
| Cám thơm | 15 | 12% | Khá x1,6, chờ x0,9 |
| Tép sống | 40 | 8% | Khá x1,2, Hiếm x2,2, Quý x1,8, Huyền Thoại và Thần Thoại x1,5, chờ x0,9 |
| Bánh mì nhúng sữa (Cấp 10) | 120 | 5% | Khá x1,3, Hiếm x2,5, Quý trở lên x3, chờ x0,8 |

Đo ở Bến Ông Ba với Cần Tre, mồi giun, 20.000 lần chọn: sông 17% rác, 62% Thường, 21% Khá; ruộng 17% rác, 55% Thường, 21% Khá, 7% Hiếm; mương 17% rác, 76% Thường, 7% Hiếm.

Kinh tế (giá gốc ở `sinh-vat/du-lieu.json`, giá bán theo cỡ 70% tới 130% giá gốc): mọi rác thường 1 tới 8 xu, rẻ hơn cá Thường rẻ nhất (Nòng Nọc 14 xu, bán ít nhất 10 xu); rác hiếm Heo Đất 300, Điện Thoại Cục Gạch Vàng 400 (bản trước 600, 800: quanh đảo chỉ có Heo Đất là rác nên ra Heo Đất 17% mỗi lần câu).
Bến Ông Ba: rác Lon Móp 5, Bịch Trà Đá 3; Thường Lòng Tong 18, Nòng Nọc 14, Ốc Bươu Vàng 18, Bảy Màu 16, Lìm Kìm 30; Khá Ếch Ca Sĩ 120, Mè Vinh 140; Hiếm Lia Thia 300, Cà Cuống 350.
Mô phỏng người chơi giỏi (phản xạ 0,3 giây, 60% quăng đẹp, `luat-cau.js` chạy 6.000 vòng mỗi ô, trừ tiền mồi, chưa tính đường đi bán):

| Chỗ câu (Cần Tre) | Giun: xu mỗi phút, phút tới Cần Máy | Cám: xu mỗi phút, phút tới Cần Máy |
| --- | --- | --- |
| Sông | 181, 27 | 187, 26 |
| Ruộng | 233, 21 | 230, 21 |
| Mương | 141, 34 | 94, 51 |

Chạy thật trong trình duyệt (máy tính, bot giữ nhả theo bảng kéo, phản xạ 0,25 giây, 10 vòng ở sông với giun): 553 xu trong 150 giây (khoảng 220 xu mỗi phút), mỗi vòng 13 tới 18 giây kể cả khoảng 0,5 giây trễ của công cụ đo.
Người chơi giỏi thật chậm hơn bot một chút nên câu ở Bến Ông Ba khoảng 25 tới 30 phút có Cần Máy (5.000 xu); bản cũ khoảng 160 xu mỗi phút mà không cần kỹ năng.

Phố Cầu Son (sau khi mỗi loại nước có cá Thường và rác, giá cá Phố hạ để chỉ nhanh hơn Bến Ông Ba một chút): Thường Cá Sặc Rằn 35, Cá Trắm Cỏ 30, Cá Lau Kiếng 25; Khá Cá Chép 110 (chợ thu gấp đôi theo tin loa), Cá Diêu Hồng 115, Cá Hường 85, Cá Vàng Mắt Lồi 125, Cá Tra 150, Cá Lăng 140; Hiếm Cá Rô Phi Công 300, Rùa Tai Đỏ 280; Quý Cá Koi 800, Cá Hô 1.500; Huyền Thoại Cá Chép Hóa Rồng 4.000.
Cùng mô phỏng (giun, 8.000 vòng mỗi ô, Cá Chép tính giá gấp đôi):

| Chỗ câu Phố Cầu Son | Cần Tre: xu mỗi phút, phút tới Cần Máy | Cần Máy: xu mỗi phút, phút tới Cần Nam Châm (12.000) |
| --- | --- | --- |
| Hồ | 310, 16 | 341, 35 |
| Sông | 215, 22 | 237, 51 |
| Quanh đảo | 300, 16 | 421, 29 |
| Đài phun | 191, 25 | 203, 59 |
| Sông sâu | 263, 18 | 304, 39 |

Bến Ông Ba cùng lúc đo: sông 182, ruộng 233, mương 143 xu mỗi phút (Cần Máy sau 26, 21, 33 phút).
Nên người mới câu ở Bến Ông Ba rồi sang Phố có Cần Máy sau khoảng 15 tới 25 phút; cần kế tiếp (Cần Nam Châm 12.000 xu, Cấp 10) mất thêm khoảng 30 tới 60 phút với Cần Máy, nâng Cần Máy +2 chỉ 1.500 xu và 5 vảy cá.
Tép sống ở sông, đài phun lời rất ít (50 tới 90 xu mỗi phút) vì ở đó không có cá Hiếm: tép là mồi săn cá Hiếm ở hồ, quanh đảo.

Độ khó mặc định theo bậc (mỗi loài có `keo` riêng, chỉnh theo `hanhVi`; định dạng ở `sinh-vat/README.md`):

| Bậc | ben (giây) | luc | giay | nhip (giây) | dai (giây) | bat | cuaSo (giây) | ria |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Rác | 2,2 | 30 | 0 | 0 | 0 | 0 | 1,2 | 0 |
| Thường | 3 | 12 | 42 | 3 | 0,7 | 0,1 | 1,1 | 2 |
| Khá | 4,5 | 20 | 62 | 2,4 | 0,9 | 0,3 | 0,9 | 2 |
| Hiếm | 6 | 28 | 85 | 2 | 1 | 0,5 | 0,7 | 2 |
| Quý | 7,5 | 38 | 105 | 1,8 | 1,1 | 0,6 | 0,6 | 2 |
| Huyền Thoại | 9 | 50 | 130 | 1,6 | 1,2 | 0,75 | 0,5 | 2 |
| Thần Thoại | 11 | 62 | 155 | 1,5 | 1,3 | 0,85 | 0,45 | 2 |

Mô phỏng trận kéo (bot phản xạ 0,3 giây; "ham" là giữ tới khi căng 97%): Thường lên hết cả khi ham (khoảng 3,4 giây với Cần Tre); Khá lên hết khi nhả đúng (7 giây Cần Tre, 5 giây Cần Máy), ham thì đứt 20%; Hiếm lên hết khi nhả đúng (10,5 giây Cần Tre, 7 giây Cần Máy), ham thì đứt hết; Quý với Cần Tre 25 giây, phản xạ 0,45 giây thì đứt 66%, Cần Máy 12 giây; Huyền Thoại gần như không lên với Cần Tre, Cần Máy 22 giây.

Móc cho việc khác (hợp đồng `tai-lieu/quy-trinh-agent/dot-cai-thien-1.md`):

- `cau-ca.js` gọi `moc.khiDoiBuoc(buoc, thongTin)` mỗi lần người chơi đổi bước; `choi.js` chuyển cho mọi hàm đăng ký bằng `xomCau.ngheCau(f)` (trả về hàm huỷ) và ghi 40 lần gần nhất vào `xomCau.nhatKyCau`.
- Bước và `thongTin`: `quang` `{ luc, dep, ngam }`; `cho` `{ lyDo: 'phaoRoi' | 'giatSom' | 'tre' }`; `can`, `keo`, `dut`, `song` `{ id, hiem }`; `len` `{ id, hiem, cm }`; `khoe` `{ id, hiem, cm, kq }`; `khong` khi về nghỉ (sau khoe, đứt, sổng) hoặc `{ lyDo: 'huy' }` khi bỏ dở. Lúc lấy đà (`nap`) không gọi móc.
- Âm thanh qua `amThanh.phat` (`am-thanh.js`): `quang`, `phaoRoi`, `ria`, `can` (`{ hiem }`), `keo` (lúc móc được cá và mỗi 0,09 giây khi cuộn, `{ muc }` theo tốc độ cuộn), `cangDay` (`{ muc }` từ 75% lực căng), `dutDay`, `song`, `duoc`, `duocHiem` (`{ hiem }`, cá Hiếm trở lên).
- Dây, phao của người chơi khác trong phòng vẽ qua `themDayPhao` (chơi nhiều người).

Người câu giả và NPC câu chạy vòng giản lược (`capNhatNguoi`): chờ 20 tới 60 giây, phao chìm, kéo 1,6 giây, giơ cá; 15% sổng (chữ "Sổng rồi!" khi đang thấy); loài chọn như người chơi dùng Cần Tre, mồi giun.
Kinh tế, giá đồ là số đề xuất; chỉnh theo mô phỏng trên và số đo khi có người chơi thật.

### Màn xe buýt khi chuyển map

- Mọi lần đổi map (cổng, đi nhanh, vào lại game ở map đã lưu) đi qua `canh.batDauChuyen(den)`: lớp `#phu` hiện dần 0,3 giây, phủ kín ít nhất 1,5 giây (`THOI_XE`) và tới khi map đích nạp xong, rồi sáng dần 0,3 giây.
- Lúc phủ kín: bỏ map cũ (sprite, nhãn, ảnh nền và ảnh vật của map lưới ô qua `Assets.unload`, xoá khỏi bộ nhớ đệm map) rồi mới nạp map đích, nên không giữ hai map cùng lúc; nạp lỗi thì về lại map cũ (hoặc Bến Ông Ba).
- Máy tính vẫn tải ngầm map đích khi tới gần cổng; màn cảm ứng (`pointer: coarse`) thì không, để điện thoại chỉ giữ một map.
- Người mới (chưa lưu) vẫn qua màn đang tải và màn chào; người chơi cũ vào thẳng map đã lưu bằng màn xe buýt.
- Nội dung (`choi.js` `xeBuyt`, móc `khiChuyen`): ảnh và số đo ở `gui/anh/chuyen-map/chuyen-map.json` (`DUONG.chuyenMap`). Nền pixel: lớp xa trên lớp gần lặp ngang, trôi sang trái mỗi bước đúng 1 pixel nghệ thuật, phóng nguyên lần n px thiết bị mỗi ô (như pixel thế giới ở góc nhìn Vừa, nhỏ lại nếu cảnh cao quá 60% màn hoặc xe rộng quá 95% màn). Xe buýt là diễn viên mềm: thân ảnh độ phân giải cao (`tiLeAnh`) nhún ở khung 2, 4, hai bánh (ảnh riêng) quay tại tâm theo chiều kim đồng hồ, góc bằng quãng đường mặt đường trôi chia bán kính.
- Trên cảnh là "Đang tới <tên map>..." (`tx-lon`), dưới là một mẹo hoặc tên vài loài của map đích đã mở trong sổ cá (khung `k-toi`); chữ zoom theo cỡ GUI, đặt trong vùng an toàn.

### Người mới và việc ngày (`nhiem-vu.js`, dữ liệu `nhiemVu` trong `npc/du-lieu.json`)

- Chuỗi người mới với Ông Ba, làm lần lượt: chào Ông Ba (nhận Cần Tre và 20 giun), câu 3 con ở bến đá trước cây gạo (+20 xu), bán cá cho Ông Ba (+30 xu), mua mồi (+10 giun), mở Sổ cá (+50 xu, +20 kinh nghiệm).
  Đây là vòng hướng dẫn ở `tai-lieu/thiet-ke/thiet-ke-game.md` mục 3, đổi bước "sang Ao Làng bán cho Bà Năm" thành bán ngay cho Ông Ba vì Ông Ba đã thu mua cá.
- Bước nói chuyện xong bằng nút trong hộp nói chuyện của NPC ("Cảm ơn Ông"); các bước khác tự xong khi có sự kiện (câu được, bán, mua mồi, mở màn), cộng thưởng ngay, hiện chữ "Xong: ..." và lời NPC (bóng nói trên đầu NPC và bảng tin).
  Trong hộp thoại, nút cần bấm của bước (Xem hàng, Bán hết, thẻ Mồi câu, Mua 10) nhấp nháy viền vàng (`.goi-bam`).
- Mũi tên pixel chỉ đích của bước (`choi.js` `veMuiTen`, ảnh `gui/anh/khung/mui-ten-<hướng>.png`): đích trong màn thì chỉ xuống trên đầu đích (trên nhãn tên NPC); ngoài màn thì nằm ở mép màn (dải giữa, chừa HUD và tai thỏ) chỉ 8 hướng về phía đích; đích là nút HUD (Sổ cá, nút Túi trên điện thoại, nút câu khi đã đứng gần nước, chip bản đồ khi đích ở map khác) thì nằm cạnh nút và nút nhấp nháy viền; đang mở hộp thoại hay đang câu thì ẩn.
- NPC đang có việc cho mình có chấm "!" cạnh tên; khung theo dõi dưới chip map hiện bước đang làm và tiến độ, bấm mở bảng Việc (N); bảng Việc có "Bỏ qua hướng dẫn": vẫn nhận cần và mồi của các bước còn lại, bỏ xu và kinh nghiệm.
- Xong (hoặc bỏ qua) chuỗi người mới thì có 3 việc mỗi ngày, bốc từ kho việc `loai: "ngay"` của các NPC, ưu tiên mỗi việc một NPC; ai cũng ra cùng 3 việc trong một ngày (gieo theo ngày); xong việc thì báo ở bảng tin, chấm đỏ trên nút Việc, Túi và khung theo dõi, bấm "Nhận" trong bảng Việc để lấy thưởng.
- Việc ngày đổi lúc 5 giờ sáng giờ Việt Nam (UTC+7), không theo múi giờ của máy: đặt lại lúc 0 giờ thì người chơi khuya mất việc giữa chừng, còn 0 giờ UTC như Play Together là 7 giờ sáng ở Việt Nam (`tai-lieu/tham-khao/game-cau-ca/bao-cao.md` mục 0.2 và 8); qua giờ đổi thì loa đọc "3 việc mới".
- Sự kiện đếm việc: `cauDuoc` (từ `khiDuoc`, kèm loài, bậc, loại nước, map, kỷ lục, lần đầu), `buoc` (bước `keo` của móc đổi bước `ngheCau`, tức giật trúng), `ban` (bán ở chợ: NPC, số món, xu), `muaMoi`, `moMan`.
- Bản lưu có từ trước khi có chuỗi người mới (không có khoá `nguoiMoi`) thì coi như đã xong chuỗi.

### Danh hiệu (`danh-hieu.js`, dữ liệu `danhHieu` trong `vat-pham/du-lieu.json`)

- 13 danh hiệu, định dạng và các `loai` điều kiện ở `vat-pham/README.md`: vào xóm, mở hết loài theo map, loại nước, bậc (Trùm Ao Ông Ba, Lão Nông Ruộng Lúa, Chúa Hồ Son, Tay Câu Phố Hồ, Người Gọi Rồng), tới mọi map, số con câu được (Thánh Câu Rác, Khắc Tinh Cá Chép), xu trong túi, thắng Thi câu Hồ Son, câu trong lúc map có sự kiện (Dân Chơi Lễ Hội), câu khi trong phòng có người chơi thật khác (Bạn Câu Chí Cốt).
- `capNhatHud` gọi `DH.xet()` sau mỗi thay đổi trạng thái (câu, bán, nhận thưởng), `choi.js` gọi thêm khi tới map; chỉ xét sau khi vào game (`DH.batDau()` trong `vaoGame`).
  Mỗi lần câu được, `choi.js` báo `DH.demCau({ suKien, cungBan })` trước `khiCauDuoc`: `suKien` là map đang đứng có sự kiện đang diễn ra (`suKien.trangThai(id).dang` của `su-kien.js`), `cungBan` là `choiChung.soNguoiThat() > 0`.
- Đạt một danh hiệu: ghi vào `S.danhHieuCo` (giữ mãi, kể cả khi tiêu bớt xu), cộng thưởng nhỏ bằng `nhanThuong` (xu, kinh nghiệm, mồi, vảy cá), chữ "Danh hiệu mới: ... · thưởng" giữa màn, dòng ở bảng tin chỉ chỗ đeo, tiếng như được cá Quý.
- Hồ sơ, thẻ Danh hiệu: đầu thẻ ghi "Đã có x/13"; danh hiệu chưa có hiện thanh tiến độ (số đếm, xu có dấu chấm nghìn, `an: true` thì "???") và thưởng khi đạt; danh hiệu đã có bấm để đeo (khung vàng, chip "Đang đeo"); danh hiệu đang đeo hiện dưới tên ở HUD, trên đầu và gửi cho người cùng phòng.
- Bản lưu cũ đang đeo một danh hiệu thì coi như đã có danh hiệu đó (không thưởng lại); danh hiệu đã đạt theo trạng thái cũ được xét và thưởng ở lần vào game đầu tiên.
- Người câu giả đeo ngẫu nhiên một danh hiệu trong dữ liệu (trừ "Tay Câu Mới").

### Khoe và link mời (`the-share.js`, `qr.js`, `choi-chung.js`)

- Nút Khoe (màn kết quả, giỏ cá, sổ cá; tin loa có `khoe`: tin cố định điện giật và tin câu được cá Huyền Thoại trở lên) mở màn Khoe: thẻ cá hoặc thẻ tin loa phường, xem trước đúng ảnh sẽ xuất.
- Thẻ vẽ bằng Canvas2D ở toạ độ thiết kế 360x450, xuất gấp 3 (1080x1350 PNG) kiểu bản mới (AGENTS.md mục 8): thẻ cá có tia sáng theo màu bậc, tên, chip bậc, cỡ, nơi, câu meme; thẻ loa có dải LOA PHƯỜNG, tin, cảnh (người câu bị điện giật, hoặc ảnh cá vừa câu) và chip; cả hai có dòng mời "<tên> rủ bạn câu ở <map> · Phòng N" và mã QR.
  Hai trang mẫu `gui/the-share/share-the-ca.html`, `share-loa-phuong.html` gọi cùng hàm vẽ nên mẫu và ảnh game xuất luôn giống nhau.
- Mã QR là link mời vào đúng phòng đang câu (`choiChung.linkMoi()`: `?phong=<map>-<số>&moi=<tên>`; ngoại tuyến thì `?phong=<map>&moi=<tên>`); mỗi ô QR là số nguyên px thật của canvas, lề trắng làm vùng yên, camera điện thoại đọc được (kiểm bằng `cv2.QRCodeDetector` trên ảnh xuất, cả ảnh chụp nghiêng, nhoè).
- Ảnh dựng sẵn khi mở màn nên nút bấm chạy ngay trong thao tác người dùng: điện thoại (màn chạm, có `navigator.canShare`) là nút "Gửi thẻ cho bạn" (`navigator.share` với tệp PNG và chữ mời kèm link); máy tính là "Tải ảnh thẻ" (tải `xom-cau-<id>.png`, chép link mời vào clipboard). Ô link mời có nút "Chép link".
- Mở link mời lần đầu (chưa có bản lưu): màn chào có dòng "<tên> mời bạn câu ở <map> · Phòng N"; tên trong link chỉ giữ chữ, số, khoảng trắng, `_ . -`, tối đa 16 ký tự, rồi lọc từ cấm như chat (có link, số điện thoại thì bỏ tên). Người chơi cũ mở link thì vào thẳng và báo "<tên> mời bạn câu ở <map>, đang vào phòng...".
- Vào phòng xong, trong 20 giây đầu: người mời có trong phòng (so tên đã lọc) thì người được mời ra đứng cạnh, ở chỗ đi được chưa có ai, quay mặt vào nhau, báo "Tới cạnh <tên> rồi, câu chung thôi!".

### HUD: loa phường, bảng tin, gợi ý, nhãn tên

- Loa phường: nút loa nhỏ giữa trên có số tin chưa đọc; có tin mới thì dải loa mở ra từ nút (cắt từ giữa ra, không co giãn), khoảng 6 giây rồi thu về nút; mở màn Loa phường thì số về 0.
  Tin luôn của map đang đứng: tin cố định của map (`TIN_CO_DINH` ở `gui-man.js`, mỗi tin đọc một lần mỗi phiên: khi vào game, khi tới map, rồi khoảng 4 phút một lần nếu còn tin chưa đọc) và tin mới đọc ở map đó.
  Tin mới: người chơi hay người câu giả câu được cá Huyền Thoại trở lên (cá Quý ra khoảng mỗi 14 phút mỗi người, phòng đông thì gần 2 con mỗi phút, đọc hết thì loa thành ồn: `tai-lieu/tham-khao/game-cau-ca/bao-cao.md` mục 0.3, 8), việc ngày mới; tin giá Cá Chép chỉ đọc ở map có Cá Chép.
- Bảng tin dưới trái: một hàm `G.themTin(loai, html, { hiem })` với loại `toi` (việc của mình), `nguoiThat` (người chơi thật, choi-chung.js gửi), `nguoiGia` (người câu giả), `heThong` (hướng dẫn, nhiệm vụ); tin cá của người câu giả chỉ hiện từ Hiếm trở lên (không có `hiem` thì bỏ), của người thật từ Khá trở lên, chat luôn hiện; tối đa 3 dòng (HUD gọn 2), mờ sau 5 giây, mất sau 9 giây (tin hệ thống 8 và 14 giây; điện thoại mờ hẳn sau 7 giây, ẩn khi gợi ý đang hiện); loa không chép tin vào bảng tin nữa.
- Gợi ý dưới trái: đúng thiết bị (màn chạm nói "chạm", không nói WASD, Space), không nhắc tên NPC hay kiểu nước của map; mỗi gợi ý tắt hẳn khi đã làm được đủ số lần (lưu `S.daBiet`: tự đi 1 lần, quăng 3, giật trúng 3, kéo lên 3), nên người chơi quen thì không còn dòng gợi ý; đứt dây, sổng cá vẫn nhắc.
- Nhãn tên: NPC chỉ hiện tên (vai hiện khi lại gần, "!" khi có việc cho mình); người câu giả chỉ hiện tên khi lại gần (160 px thế giới cũ); nhãn chồng lên nhãn đã đặt thì ẩn (NPC trước, rồi tên mình, rồi người gần trước), nên đứng sát NPC thì tên mình ẩn cho nhãn NPC đọc được; người câu giả không trùng tên NPC.
- Vật mờ khi người đi sau (`canh.js` `capNhatO`): vật cao (`mo` trong `vat.json`: nhà, quán, cây) mờ khi chồng bất kỳ phần nào; vật khác (chõng tre trước quán Ông Ba, ghế, kẻng, bụi) mờ khi che từ một phần ba thân người trở lên; độ mờ chuyển dần.

### Âm thanh (`am-thanh.js`)

- Không có file âm thanh: mọi tiếng tổng hợp bằng WebAudio lúc chạy (một bộ đệm tiếng ồn hồng dùng chung, nút nguồn tự ngắt khi xong).
- Ba đường: nhạc nền (Cài đặt "Nhạc nền"), tiếng môi trường và tiếng động (cùng "Tiếng động"); Tắt, Nhỏ, Vừa, To là 0; 0,35; 0,65; 1; đường tắt thì ngừng hẳn bộ hẹn giờ của đường đó; tất cả qua một bộ nén nhẹ.
- Chỉ bắt đầu sau thao tác đầu tiên của người chơi (chạm, bấm, phím); tab ẩn thì tạm dừng AudioContext, hiện lại thì chạy tiếp.
- Tiếng động `amThanh.phat(tên, { am, muc, hiem })`: `quang`, `phaoRoi`, `ria`, `can`, `keo`, `cangDay`, `dutDay`, `song`, `duoc`, `duocHiem`, `bam`, `moThe`, `tin` (vòng câu do `cau-ca.js` gọi; `bam` mỗi lần bấm nút GUI, `moThe` khi mở thẻ cá, `tin` khi loa đọc hoặc xong việc, `duoc` khi xong bước, nhận thưởng); tiếng lặp nhanh có giới hạn nhịp (`keo` 70 ms, `cangDay` 120 ms).
- Theo map (`amThanh.datMap` khi đổi map, chuyển dần 2 giây): Bến Ông Ba nước sông chảy, chim, gió nhẹ; Phố Cầu Son nước hồ, chim sẻ, tiếng phố rất nhỏ; map khác tiếng nước và chim.
- Nhạc nền ngũ cung kiểu Việt (Do Re Fa Sol La "hơi Bắc"; Phố Cầu Son Do Re Mi Sol La), sinh ngẫu nhiên có gieo nên không lặp y hệt mà vẫn êm: 60 đến 76 nhịp mỗi phút, câu nhạc 2 đến 4 ô nhịp đi gần bậc và dừng ở âm ổn định, nghỉ vài giây giữa các câu để nghe lâu không mệt; tiếng đàn tranh (gảy), sáo, đôi khi đàn bầu (vuốt cao độ), trầm nhẹ đầu ô nhịp.
- Kiểm tra: `xomCau.amThanh.trangThai()` (trạng thái AudioContext, mức tiếng ra `muc`), `xomCau.amThanh.doThu(tên)` dựng tiếng vào OfflineAudioContext, trả độ dài, đỉnh, RMS.

### Chơi nhiều người

Chi tiết (kiến trúc, giao thức, ngân sách tin, máy chủ, chỗ còn yếu): `choi-chung/README.md`.

- Kênh: Supabase Realtime, mỗi phòng một kênh private `phong:<khu>:<map>:<số>`; đăng nhập ẩn danh, chỉ người đang giữ chỗ trong phòng (bảng `cho_ngoi`, hàm `vao_phong` ở `supabase/migrations/`) mới vào kênh được.
- Phòng: tối đa `phong.sucChua` người (8, `choi-chung/du-lieu.json`) cộng 2 chỗ mềm cho link mời; vào map thì vào phòng theo luật thiết kế mục 5; link `?phong=<map>-<số>&moi=<tên>` (mục Khoe và link mời); chip "Phòng N · x/8" cạnh chip map; đổi phòng, mời bạn trong Bản đồ (chép link kèm tên mình); sang map giữ số phòng nếu còn chỗ.
- Tin nhắn: presence (hồ sơ và chỗ đứng, track lại khi đổi, tối đa 8 giây một lần), `tt` (đích đi tới, bước câu, điểm phao, con cá vừa câu), `chat`, `bc` (biểu cảm), `sk` (điểm thi câu); `choi.js` nối qua các móc `capNhatNguoi`, `khiVeMin`, `khiBamNpc`, `khiChuyen`, `khiDoiMap`, `ngheCau` và ô chat.
- Giới hạn: mỗi người gửi tối đa `suKienMoiPhutMotPhong / N²` tin mỗi phút (kẹp 4 tới 30), phòng 8 người chơi dồn khoảng 1.700 sự kiện mỗi phút, gói Free chạy được 3 phòng đầy song song; chat tối đa 80 ký tự, 1 câu mỗi 2 giây, lọc từ tục (`loc-chat.js`).
- Mất mạng hoặc Supabase lỗi: chip "Ngoại tuyến", chơi một mình như cũ, tự nối lại (5, 10, 20, 40, 60 giây).
- Sự kiện theo map (`su-kien.js`): Đò cập bến (Bến Ông Ba, mỗi 10 phút: lòng tong gấp đôi và cắn nhanh gấp đôi ở bến đá, cầu tre), Thi câu Hồ Son (Phố Cầu Son, mỗi 15 phút: cá chép nặng nhất ở hồ, bảng 3 người dẫn đầu cả phòng, thưởng 500, 250, 120 xu, hạng 1 mở danh hiệu Vua Hồ Son), Cá hồi vượt thác (chờ map Đồi Thông Thác Bạc); lịch theo giờ máy chủ nên mọi người cùng giờ dù đồng hồ máy lệch; chip đếm ngược cạnh chip phòng, bảng tin báo trước 1 phút, loa đọc lúc bắt đầu và kết quả.
- Cá to nhất hôm nay (`ca-to.js`): bảng Postgres `ca_to_nhat` mỗi người một dòng mỗi map mỗi ngày giờ Việt Nam (RLS chỉ ghi dòng của mình, máy chủ kiểm loài, cỡ, chỉ tăng, 3 giây một lần); xem ở Hồ sơ, thẻ "Cá to hôm nay".
- Cách thử nhiều người trên một máy: mỗi người một origin (`http://127.0.0.1:8791`, `:8792`, `http://localhost:8791`), `xomCau.choiChung.nguoiThat()`, `xomCau.choiChung.mang.thongKe()`; ép sự kiện `?suKien=thi-cau-ho-son:90`.

## 7. Lưu tiến trình

- Khoá `localStorage`: `xom-cau:choi:v1`; lưu mỗi 2 giây khi có thay đổi, khi bán, khi câu được và khi rời trang.
- Nội dung là trạng thái `S` của `gui-man.js` (xu, giỏ, sổ cá, đồ, cần, cấp nâng của từng cần `capCan` `{ id cần: cấp }`, mồi, cài đặt, map, chỗ đứng, nhiệm vụ `nguoiMoi` và `viecNgay`, danh hiệu đang đeo `danhHieu`, đã có `danhHieuCo` và bộ đếm `demDanhHieu`, gợi ý đã biết `daBiet`), các `Set` lưu thành mảng; bản lưu cũ có `capCan` là một số chung thì thành cấp của Cần Tre.
- Chỗ đứng lưu kèm `kieu: "o"` khi đứng trên map lưới ô; bản lưu cũ (toạ độ px của Bến Ông Ba cũ) hoặc toạ độ không đứng được thì đặt về `spawn`, xu, cá, đồ giữ nguyên.
- Góc nhìn lưu số 0 đến 3; giá trị lưu cũ (100, 120, 150, 200) về mặc định.
- Cài đặt (Esc) có "Chơi lại từ đầu" (xác nhận rồi xoá bản lưu).

## 8. Kiểm tra tự động (`window.xomCau`)

- `xomCau.san`: đã dựng xong; `xomCau.logLoi`: danh sách lỗi (rỗng là tốt); `xomCau.trangThai()`: map, vị trí, bước câu, lực đang nạp (`luc`), trận kéo (`tien`, `cang`, `pha`), s, khung nhìn.
- `xomCau.canh` (cảnh: `napMap`, `datViTri`, `diToi`, `phim`, `ganNuoc`, `tl`), `xomCau.cauCa` (`cau.buoc`, `nhanNut`, `thaNut`, `batDauCau`, `huyCau`, `lucNap()`, `tranKeo()`), `xomCau.G` (`mo(màn)`, `dong()`), `xomCau.S`, `xomCau.nv`.
- `xomCau.epCa(id)`: ép con cá kế tiếp (chọn lúc phao rơi); `xomCau.ngheCau(f)`, `xomCau.nhatKyCau`: móc và nhật ký đổi bước câu (mục 6, Vòng câu); `xomCau.luuNgay()`: lưu ngay.
- `xomCau.choiChung` (chơi nhiều người): `nguoiThat()`, `bieuCam(id)`, `doiPhong(số)`, `mang` (`ketNoi`, `phong`, `thongKe()`).
- `xomCau.suKien` (sự kiện theo map): `bayGio()`, `trangThai(id)`, `bangThi()`, `locLoai(map, ds, phao)`, `heSoCho(id, phao)`; `xomCau.caTo`: `veBang()` (vẽ lại thẻ Cá to hôm nay).
- `xomCau.NV` (nhiệm vụ: `buocHienTai()`, `viecHomNay()`, `su(loai, du)`, `kiemNgay()`, `boQua()`), `xomCau.amThanh` (`trangThai()`, `doThu(tên)`, `phat(tên)`).

Cách kiểm đợt cải thiện 1 (việc B: người mới, việc ngày, HUD, âm thanh): trình duyệt không giao diện, 1920x970 DPR 1,25 và 844x390 DPR 3 (cảm ứng, `isMobile`), bản lưu trống ở hai origin riêng:

- đi hết chuỗi Ông Ba bằng thao tác thật (bấm, chạm Ông Ba, nút trong hộp thoại, câu 3 con qua minigame bằng phím Space, bán, mua mồi, mở Sổ cá qua nút Túi trên điện thoại), F5 giữ bước đang làm; bỏ qua hướng dẫn ở một bản lưu khác; hoàn thành và nhận thưởng việc "Sắm mồi"; giả qua ngày (`S.viecNgay.ngay` hôm qua, `NV.kiemNgay()`) thì loa đọc tin việc mới;
- loa: số tin chưa đọc tăng, dải loa thu về sau 6 giây, mở màn Loa thì về 0; bảng tin lọc đúng loại; gợi ý đúng thiết bị và tắt khi đã biết; nhãn không chồng; chõng tre mờ khi đứng sau (alpha 0,5), đứng trước thì 1;
- `amThanh.trangThai().ctx` là `running` sau thao tác đầu, Cài đặt tắt nhạc và tiếng động thì mức tiếng ra về 0; HUD điện thoại che khoảng 18,7% màn (đo bằng hộp các phần tử HUD, gồm cả mũi tên và nút biểu cảm); không lỗi JS (`xomCau.logLoi` rỗng).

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

Kiểm khi ghép Phố Cầu Son (Chromium không giao diện qua CDP, 1920x970 DPR 1,25 và 844x390 DPR 3, `?dev=1`):

- Bản lưu cũ đứng ở Ao Làng vào lại ở spawn Bến Ông Ba, giỏ và sổ cá giữ nguyên; đi cổng phải Bến Ông Ba sang Phố Cầu Son (màn xe buýt "Đang tới Phố Cầu Son...", xuất hiện ở (80, 340) quay phải), đi cổng trái phố về Bến Ông Ba (xuất hiện ở (1400, 390) quay trái), đi nhanh bằng Bản đồ (tới spawn (1060, 560)).
- Câu ở 5 loại nước, mỗi chỗ 6 lần (đọc `cau.nuoc`, `cau.loai` khi phao đã rơi): hồ, quanh đảo (đứng Cầu Son và đảo), đài phun (sân đá dưới thành bồn), sông, sông sâu (sàn bến tàu và Cầu Phố) đều ra đúng nhóm cá của loại nước đó; câu đủ vòng một con Cá Chép ở hồ (giật, kéo nhả theo lực căng, cá vào giỏ, kỷ lục).
- Bấm Anh Tuấn trên cảnh: đi tới, mở hộp nói chuyện, "Xem hàng" mở Tiệm đồ câu (Cần câu, Mồi câu); 9 NPC đều nói chuyện được, cửa hàng đúng thẻ (cô Mai Trang phục, cô Ba Mồi câu, bà Sáu Bán cá; chú Bảy, bé Na, chị Hai, ông Tư, bác tài không có nút Xem hàng).
- Cổng Xe khách báo "Sắp mở", không chuyển map; đi xuống Cầu Phố dừng ở y 993 trước rào; tàu buýt sông (ép đồng hồ trang): giây 6 ở x 1756, giây 31 ở x 756, giây 46 và 61 đậu ở bến (x 410), giây 73 ở x 276, giây 81 ở x -44, từ giây 85 ẩn.
- Sổ cá ghi 1/32 loài, 2 tab (Bến Ông Ba 0/11, Phố Cầu Son 1/21); Bản đồ 3 thẻ, Đồi Thông khoá "Sắp mở"; `xomCau.logLoi` rỗng, không lỗi trang; không còn tải `map/vat-cu/atlas.json`.

FPS Phố Cầu Son so với Bến Ông Ba, `?nguoi=25`, đổi map xen kẽ ba lượt, mỗi lượt 5 giây đứng yên rồi 5 giây đi, `requestAnimationFrame` và thời gian CPU mỗi khung đo quanh ticker Pixi (máy đang bận vì nhiều terminal chạy trình duyệt nên fps dao động, so CPU mỗi khung):

| Cỡ | Bến Ông Ba (đứng yên / đi) | Phố Cầu Son (đứng yên / đi) |
| --- | --- | --- |
| 1920x970, DPR 1,25 | 78, 79, 78 / 66, 74, 86 fps; CPU 4,8 đến 5,9 ms | 87, 76, 95 / 94, 73, 88 fps; CPU 5,0 đến 6,2 ms |
| 844x390, DPR 3 | 89, 69, 90 / 96, 86, 79 fps; CPU 4,4 đến 5,6 ms | 93, 90, 58 / 92, 101, 28 fps; CPU 4,2 đến 6,4 ms (lượt cuối 14 ms lúc máy bận) |

- Phố Cầu Son nặng ngang Bến Ông Ba (178 vật, 8 mảnh nền, 25 người câu giả cộng 9 NPC); các lượt thấp trùng lúc máy bận.

## 9. Chỗ còn yếu

- Hai bộ hình học và va chạm cùng tồn tại (`hinh-hoc.js` cho map cũ, `hinh-hoc-o.js` cho map lưới ô), `canh.js` và `cau-ca.js` có nhánh theo kiểu map; gọn lại khi Ao Làng, Bờ Sông lên v2. Vòng câu mới (lực quăng, kéo) chưa chạy thử trên map cũ vì hai map đó đang ẩn khỏi game; bóng cá chỉ có trên map lưới ô.
- Phố Cầu Son: tàu buýt sông theo đồng hồ máy người chơi (máy lệch giờ thì thấy tàu lệch lượt); bồ câu chưa bay lên khi người tới gần, chưa có cá chép quẫy, liễu đung đưa, loa báo "Thi câu Hồ Son"; bà Sáu chưa có đặc sản theo ngày (chỉ tin Cá Chép gấp đôi); nước `quanh-dao` chỉ cách đảo, Cầu Son 40 ô nên phải đứng trên cầu, đảo và quăng gần; thẻ Đồi Thông "Sắp mở" trên Bản đồ chỉ có icon bản đồ, chưa có ảnh map.
- Vòng câu: chưa thử bằng tay người thật trên điện thoại thật; độ khó và kinh tế đo bằng bot và mô phỏng (mục 6), người chơi thật có thể thấy cá Hiếm khó hơn bot nhiều. Cửa sổ giật cá Thần Thoại 0,5 giây có thể quá gắt trên điện thoại có độ trễ chạm.
- Bảng kéo đặt theo hướng quay (quay lên thì dưới chân) chứ không theo chỗ phao thật; phao lao ngang lúc cá giãy có thể chạm mép bảng ở màn rất hẹp. Nền giấy của khung gỗ mỏng (`khung-go-mong.png`) hai tông trên dưới nên hàng "Dây" sẫm hơn hàng "Cá".
- Nâng cần theo từng cần (`nangCap` của cần trong `vat-pham/du-lieu.json`, `S.capCan`): mỗi cấp chỉ thêm 5% Độ bền; thanh "Độ bền" ở màn Cần câu vẫn hiện số gốc, phần cộng thêm chỉ ghi ở dòng nâng cấp.
- Diễn viên mềm đứng trên cảnh pixel: canvas cỡ px thiết bị nặng hơn canvas cỡ ô (844x390 DPR 3, góc nhìn Gần: 2532x1170 px mỗi khung); chưa đo FPS trên điện thoại thật, chưa giới hạn độ phân giải vẽ (giới hạn chỉ được khi s chia hết, nếu không map hết phóng nguyên lần).
- Rig xoay mảnh nên chân tay lúc đi, quăng, kéo xoay góc lẻ (mịn, không nhảy hàng pixel); tay cầm cần là xương của rig.
- Bóng dưới chân dùng blend `multiply`: mỗi diễn viên ngắt một lô vẽ của Pixi (khoảng 2 lần vẽ thêm mỗi người); chưa đo FPS trên điện thoại thật với phòng đông.
- Danh hiệu "Bạn Câu Chí Cốt" tính mọi người chơi thật cùng phòng là bạn (chưa có danh sách bạn bè); danh hiệu, bộ đếm lưu ở máy, chưa theo tài khoản.
- Link mời tìm người mời theo tên (phiên mạng đổi mỗi lần mở trang): hai người trùng tên thì có thể đứng cạnh nhầm người; người mời vào phòng sau 20 giây thì không dời chỗ.
- Web Share: một số ứng dụng nhận ảnh qua bảng chia sẻ bỏ phần chữ (link mời), nên link còn nằm trong mã QR trên ảnh; mã QR mới kiểm bằng OpenCV trên ảnh xuất, chưa quét bằng camera điện thoại thật.
- 1366x657 ở DPR 1 theo công thức ra s = 1, người chỉ cao 57 px; cấp Gần (s = 2) bù được nhưng mặc định máy tính là Vừa.
- Cá trong cảnh của các con sửa tay trên x1 (`SUA_X1`) mang nét sheet AI gốc, thiếu hoa văn, râu sửa tay (`sinh-vat/README.md`).
- Phao rơi: khoảng 98,5% nằm trọn trên nước; còn lại ở chỗ nước hẹp thì hình phao đè lên mép bờ một chút. Phao mịn không bị nước che (nằm trên cả gợn nước và cá).
- NPC đứng yên (rig không có tư thế rót chè, vá lưới, đánh cờ, chăn trâu); người đi lại không né nhau và không né người chơi.
- Màn xe buýt luôn hiện ít nhất 1,5 giây kể cả khi map đích đã có sẵn (cố ý, để khó nhảy map liên tục); xoay màn hay đổi cỡ cửa sổ giữa lúc đang chạy thì cảnh xe không tính lại cỡ tới lần chuyển sau; hai màu trời và mặt đường quanh cảnh ghi cứng trong `choi.css` theo hàng trên cùng, dưới cùng của ảnh.
- Bỏ ảnh map cũ khi chuyển map nên quay lại map vừa rời phải tải lại ảnh (trình duyệt có bộ đệm HTTP nên thường nhanh).
- Hộp nói chuyện chưa có tư thế hay biểu cảm của NPC, chưa có trao đổi đồ; nhiệm vụ mới có chuỗi người mới và việc ngày, chưa có chuỗi việc riêng của từng NPC (định dạng đã chừa: `npc/README.md`).
- Người mới, việc ngày: chuỗi người mới chỉ ở Bến Ông Ba; chưa có bảng hướng dẫn là vật trên map (thiết kế mục 3), bước đầu chỉ có gợi ý cách đi; việc ngày gieo theo ngày nên ai cũng cùng 3 việc, kho mới 10 việc; việc "Cá mương cá ruộng" cần đứng gần mương, ruộng lúa ở góc trên phải Bến Ông Ba; tiến độ việc ngày lưu ở máy, chưa theo tài khoản.
- Mũi tên chỉ đích: đích là điểm cố định của bước (bến đá trước cây gạo), không tìm chỗ câu gần nhất; ngoài màn chỉ có 8 hướng nên lệch tối đa 22,5 độ; đích ở map khác thì chỉ chip bản đồ.
- Lời NPC khi xong bước hiện ở bóng nói trên đầu NPC: NPC ở mép trên màn thì bóng nói có thể đè dải loa hay chữ "Xong" trong vài giây.
- Âm thanh mới thử trên trình duyệt không giao diện (AudioContext chạy, đo đỉnh và RMS từng tiếng bằng OfflineAudioContext), chưa nghe thử trên loa điện thoại thật; iOS chỉ mở tiếng trong thao tác chạm đầu tiên.
- Map cũ còn mép mềm tối đa 1 px thiết bị, khi camera trượt nhìn kỹ thấy mép hơi "lăn tăn".
- Tủ đồ mở ở mép phải có thể che NPC đứng bên phải màn hình; 1568x712 DPR 1,25 cho n = 2, k = 0,8 (như bản GUI pixel cũ) nên chữ HUD nhỏ (chữ phụ 9,6 px CSS).
- HUD và hộp thoại điện thoại kiểu pixel dựng lại theo số đo của bản GUI mịn; HUD điện thoại đo được khoảng 18,7% màn ở 844x390 (có khung theo dõi việc, nút loa, nút biểu cảm, mũi tên); khung pixel vẫn x2 nên khung tre hộp thoại chiếm nhiều chỗ hơn bản mịn.
- Trên giả lập điện thoại, worker giải mã ảnh của Pixi treo nên game tắt worker (`preferWorkers: false`); chưa thử trên điện thoại thật, chưa thử chạm thật (chỉ gọi hàm và bấm chuột).
- Toàn màn hình trên iPhone chỉ có khi cài vào Màn hình chính: trong Safari hay Chrome iOS vẫn có thanh công cụ (hạn chế của WebKit, không có cách gọi từ trang). Lớp phủ xoay ngang không thể khoá hướng ở iOS, chỉ nhắc.
- Cần, dây, phao nằm ở lớp mịn đè lên cảnh nên không tự bị vật che; `capNhatLopMin` xếp mọi việc vẽ theo y và "xoá" phần vật nằm trước phủ lên (`destination-out` với ảnh vật theo độ mờ đang hiện). Người đứng trước không che cần của người đứng sau (chỉ vật che).
- Lớp mịn ở DPR 3 chỉ 2 px bitmap mỗi px CSS (phóng 1,5 lần bởi trình duyệt): nét mềm hơn một chút so với DPR 3 đủ; chưa thử trên điện thoại thật.
- FPS chỉ đo trên trình duyệt không giao diện (trần 100 Hz); vẽ rig nhiều mảnh ảnh rời (chưa gom atlas) là chỗ tốn nhất khi số người tăng.
- Máy chủ tĩnh `python -m http.server` không gửi header chống cache nên cần Ctrl+F5 sau khi đổi ảnh.
- Chơi nhiều người: rớt mạng không báo thì người khác thấy rời sau khoảng 60 giây; không giới hạn tốc độ ở máy chủ, chưa có CAPTCHA, báo cáo, chặn; hồ sơ, cá, điểm thi câu và cá to nhất hôm nay do máy gửi tự khai (máy chủ chỉ kiểm loài, cỡ), mỗi máy tự trao thưởng thi câu cho mình (chi tiết `choi-chung/README.md`).
- Nhãn dưới nút HUD ẩn ở HUD gọn của máy tính (`#gui.gon`, ví dụ 1366x657) vì không đủ chỗ; trên điện thoại nhãn hiện trong bảng Túi.
- Font Baloo 2, Nunito, Be Vietnam Pro tải từ Google Fonts (`tokens.css`); mạng chặn `fonts.gstatic.com` thì chữ rơi về font hệ thống (vẫn nét nhưng khác kiểu, bề rộng đổi nên bố cục xê dịch). Chưa tự lưu font trong repo.
