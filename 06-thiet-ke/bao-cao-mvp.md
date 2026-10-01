# Báo cáo: Xóm Câu bản MVP chơi được (choi.html)

Ngày: 2026-10-01.
Người làm: terminal Research.

## 1. Mở game

Mở `http://127.0.0.1:8765/choi.html` là chơi.
Thêm `?dev=1` để hiện công cụ gỡ lỗi (toạ độ, fps, hệ số vẽ, thanh góc nhìn tự do 75-300%, nút và phím G bật lớp va chạm).
Sau khi cập nhật code, nếu trình duyệt còn giữ file cũ trong bộ nhớ đệm thì bấm Ctrl+F5 một lần.

## 2. Cách chơi

1. Màn chào: gõ tên, chọn Nam hoặc Nữ, bấm "Vào xóm câu".
2. Vào Bến Ông Ba, đứng cạnh Ông Ba.
3. Đi bằng WASD hoặc mũi tên, hoặc bấm (chạm) lên đường để tự tìm đường đi tới.
4. Câu ở bất kỳ chỗ nào chân cách mép nước không quá 50 px: bấm Space hoặc nút tròn "Câu".
   Đứng xa nước thì nút câu mờ, gợi ý ghi "Lại gần nước để câu".
   Bấm lên mặt nước khi ở xa: nhân vật tự đi tới chỗ đứng sát nước gần điểm bấm nhất rồi quăng về phía điểm bấm.
   Phía trước không có nước thì nhân vật tự quay về phía nước.
5. Vòng câu: phao bay, chờ (phao nhấp là cá rỉa), cá cắn hiện "!" và nút đỏ "Giật!" (1,1 giây để bấm), giữ Space hoặc giữ nút để kéo (buông ra thì cá kéo ngược), cá bay lên đầu, vào giỏ.
   Lần đầu câu được một loài, kỷ lục mới hoặc cá Hiếm trở lên thì mở màn kết quả (thẻ cá), còn lại hiện bảng báo cá nhỏ bên phải.
6. Qua map: đi vào cổng ở mép map (đứng 0,35 giây).
   Bến Ông Ba (mép phải) sang Ao Làng (mép trái), Ao Làng (mép phải dưới) sang Bờ Sông (mép trái).
   Bản đồ (M) có nút "Đi nhanh tới" cho map đã tới, hồi 30 giây.
7. Bán cá: chỉ bán ở chợ, bấm Ông Ba (Bến Ông Ba) hoặc Bà Năm (Ao Làng), hoặc nút "Chợ cá" (H) thì nhân vật tự đi tới NPC rồi mở chợ.
   Ở Bờ Sông không có chợ, bấm "Chợ cá" sẽ báo chợ ở đâu.
8. Chợ có 4 thẻ: bán cá, mồi, cần, trang phục; tủ đồ (T) mặc đồ đã có, người mới có sẵn nón lá, hai kiểu tóc và bộ ba lỗ trắng.
9. Tiến trình tự lưu vào localStorage (khoá `xom-cau:choi:v1`) mỗi 2 giây khi có thay đổi, khi bán, câu được và khi rời trang.
   F5 vào lại đúng map, đúng chỗ đứng, đúng đồ.
   Cài đặt (Esc) có "Chơi lại từ đầu" (xác nhận rồi xoá bản lưu) và Góc nhìn (Xa 100%, Vừa 120%, Gần 150%, Sát 200%).

Phím: WASD hoặc mũi tên đi, Space câu, giật, giữ để kéo, B giỏ cá, R cần câu, T tủ đồ, F sổ cá, H chợ cá, M bản đồ, L loa phường, P hồ sơ, Enter chat, Esc đóng hoặc mở cài đặt.

Có hơi người: mỗi map 2-5 người câu giả (tên, danh hiệu, đồ riêng) đứng ở các chỗ câu cũ, thỉnh thoảng câu được cá (chữ bay, tin ở bảng tin), thỉnh thoảng nói chuyện.
Loa phường đọc tin đầu khi vào game, rồi mỗi 50 giây; ai câu được cá Quý trở lên thì loa đọc tên.

## 3. Răng cưa: cách sửa và số đo

Nguyên nhân (đo ở 1920x970, DPR 1,25, góc nhìn 100%): trang 22 vẽ thẳng ra canvas DPR 1,25 với zoom 1,148 px CSS mỗi px thế giới, tức 1,435 px thiết bị mỗi px thế giới.
Một pixel nghệ thuật của nhân vật (1,5 px thế giới) thành 2,15 px thiết bị, của cảnh (2 px thế giới) thành 2,87 px thiết bị; vẽ nearest nên khối lúc 2 lúc 3 px, bậc thang không đều.
Không thể chọn mức phóng nguyên lần cho cả hai lưới cùng lúc: cần px thiết bị trên px thế giới là bội của 2 (khối 3 và 4), tức thấy chỉ khoảng 1200x600 px thế giới trên màn 1920, quá gần trên laptop 1366 và điện thoại.

Cách đã chọn: kiểu "sharp bilinear" (cách b của đặc tả), không đổi PIXEL của nhân vật, không đổi asset.

- Thế giới vẽ nearest vào RenderTexture với hệ số q = số chẵn nhỏ nhất không nhỏ hơn px thiết bị trên px thế giới (q = 2 ở mọi cỡ đã thử).
  Ở q = 2, mỗi pixel nghệ thuật của nhân vật là khối đúng 3x3 px, của cảnh là đúng 4x4 px; camera làm tròn theo lưới của RenderTexture.
- RenderTexture co về màn hình bằng lọc tuyến tính, hệ số co 0,72 ở 1920x970 DPR 1,25 (luôn trong khoảng 0,5 đến 1): mỗi khối hiện đều 2,15 và 2,87 px thiết bị, mép mềm tối đa 1 px thiết bị, không còn bậc 2-3 xen kẽ.
- Canvas đúng độ phân giải thiết bị (resolution = DPR, không giới hạn 2), trình duyệt không kéo giãn thêm.
- Phao vẽ thành sprite pixel 7x9 ô trên lưới nhân vật; dây câu là chuỗi ô 1 pixel nghệ thuật; gợn nước và sóng loang là ô 1 pixel nghệ thuật của cảnh; bóng dưới chân là elip pixel trên lưới nhân vật (chỉ trong game).
- Code: `src/game/canh.js` (khối "sharp bilinear", hàm `datCamera`), hệ số ở `heSoVe` trong `src/game/hinh-hoc.js`.

GUI: `#gui` zoom k = n / (2 x DPR) với n nguyên, nên 1 pixel nghệ thuật của khung, nút, icon là đúng n px thiết bị.
Ảnh `img.px`, canvas nhân vật và chữ pixel (`data-px`) đặt cỡ theo cùng nguyên tắc.

| Khung | DPR | k GUI | px thiết bị mỗi pixel GUI | Kiểu HUD |
| --- | --- | --- | --- | --- |
| 1920x970 | 1,25 | 1,2 | 3 | đầy đủ |
| 1568x712 | 1,25 | 0,8 | 2 | đầy đủ |
| 1366x657 | 1 | 1 | 2 | gọn |
| 844x390 | 3 | 0,667 | 4 | gọn |

Đo bằng script trong trình duyệt ở cả 4 khung: 0 ảnh `img.px`, canvas, chữ `data-px` nào lệch khỏi bội số nguyên (sai số 0,02), qua HUD và 12 màn (chào, giỏ cá, cần câu, sổ cá, bản đồ, loa phường, hồ sơ, cài đặt, khoe, chợ, kết quả, tủ đồ).
Không hộp thoại, ruy băng, nút đóng, bảng HUD nào ra ngoài khung ở 4 cỡ trên (sau khi sửa màn chào điện thoại thành hai cột).

Ảnh soi phóng nearest x6 ở 1920x970 DPR 1,25 (ngoài repo):

- `C:\Users\Administrator\AppData\Local\Temp\xomcau-soi\soi-nv-x6.png`: nhân vật đội nón lá.
- `C:\Users\Administrator\AppData\Local\Temp\xomcau-soi\soi-vat-x6.png`: bụi tre và mép khung GUI.
- `C:\Users\Administrator\AppData\Local\Temp\xomcau-soi\soi-ong-ba-x6.png`: Ông Ba.
- Khung gốc: `C:\Users\Administrator\AppData\Local\Temp\xomcau-soi\khung-1920-125.png`.

## 4. Tốc độ đi

`TOC_DO = 220` px mỗi giây (trước 135), một hằng số trong `src/man-hinh/rig-nhan-vat.js`, game và các trang 16, 21, 22 cùng dùng.
Nhịp bước của tư thế `di` tỉ lệ theo tốc độ (giữ 79,4 px mỗi chu kỳ hai bước như bản cũ, thành 2,77 chu kỳ mỗi giây) để chân không trượt.
Đi hết Bến Ông Ba từ chỗ xuất hiện tới cổng phải mất khoảng 13 giây.

## 5. Dữ liệu cá

Bảng loài trong game có 52 con: 12 con cũ của bản xem trước GUI xếp lại về 3 map, cộng 40 con trong `src/man-hinh/sinh-vat-moi.js` (độ hiếm, map, giá đề xuất, chưa duyệt, dùng tạm).
Con cũ xếp lại: Cá Rô Đồng, Cá Chép, Cá Trê Trâu, Cá Rô Phi Công, Cua Càng Máy Xúc, Dép Tổ Ong, Điện Thoại Cục Gạch Vàng về Ao Làng; Lon Móp về Bến Ông Ba; Cá Lóc, Con Lươn Lẹo (chỉ ở bãi bùn), Kraken Con (chỉ ở nước sâu) về Bờ Sông; Cá Bống Của Tấm chỉ ra ở giếng làng (Ao Làng).
Tỉ lệ ra cá theo độ hiếm (Rác 14, Thường 55, Khá 22, Hiếm 7, Quý 1,6, Huyền Thoại 0,35, Thần Thoại 0,08); hết mồi thì chỉ ra Rác và Thường.

Thiếu ảnh x1 GUI: không con nào thiếu (cả 52 con đều có `03-asset-xu-ly/x1/<id>.png` và bóng).
Thiếu ảnh trong cảnh (không có trong `rig.json` mục `ca`), trong cảnh tạm dùng ảnh x1 ở cỡ 1 px x1 = 1 px thế giới: `cua-cang-may-xuc`, `lon-mop`, `dien-thoai-vang`, `con-luon-leo`, `ca-bong-cua-tam`, `kraken-con`.

Giá đồ trong chợ hạ khoảng 5 lần cho hợp tiền câu (ví dụ Dép lào đỏ 80 xu, Ba lỗ xanh 150 xu, Nón lá 300 xu, Áo dài đỏ 1.200 xu); người mới có 200 xu, 30 mồi giun.

## 6. Sửa dữ liệu map (JSON, không vẽ lại ảnh)

- `03-asset-xu-ly/map/ben-ong-ba.json`: `spawn` và `diemDenNhanh` từ (1300, 900) về (800, 860), để vừa vào game là thấy Ông Ba, không bị bảng HUD che (kể cả trên điện thoại ngang).
- `03-asset-xu-ly/map/bo-song.json`: bụi tre `bui-tre-2` ở (136, 880) phủ kín lối đi chỗ xuất hiện và cổng sang Ao Làng, dời về (40, 1120) ở mép trái dưới lối đi.

Trang 22 dùng chung JSON nên cũng xuất hiện ở chỗ mới.

## 7. Đã kiểm tra (trình duyệt headless của omp)

Ở 1920x970 DPR 1,25 và 844x390 DPR 3 (giả lập điện thoại ngang), chạy trọn một lượt từ trạng thái trống:

- Màn chào, gõ tên, vào game.
- Câu được một con ở Bến Ông Ba, qua cổng sang Ao Làng câu một con, qua cổng sang Bờ Sông câu một con, đi ngược về Ao Làng rồi Bến Ông Ba.
- Bán hết giỏ ở Ông Ba (xu tăng, giỏ về 0), mặc nón lá trong tủ đồ, F5 giữ nguyên map, chỗ đứng, xu, đồ.
- 0 lỗi JS (`xomCau.logLoi` rỗng, không có pageerror), 0 ảnh lỗi trong 393 lượt tải khi mở hết các màn.

Ở 1568x712 DPR 1,25 cũng chạy trọn lượt trên với luật câu cũ (đứng ở ô chỗ câu), trước khi đổi sang luật câu mới; luật câu mới đã chạy lại trọn lượt ở 1920x970 và 844x390.
Ở 1366x657 DPR 1 chỉ quét bố cục HUD và 12 màn.
Câu ở chỗ không phải ô chỗ câu: 4 điểm quanh ao Ao Làng đều quăng được, phao rơi đúng mặt nước, nhân vật tự quay về phía nước; đứng xa nước thì nút mờ và báo "Lại gần nước để câu".
Lá sen, đá bờ: mặt nạ màu nền bake (lưới 4 px) loại 1,9% diện tích đa giác ao Ao Làng khỏi chỗ phao được rơi.

Trang 16, 21, 22, 23 mở không lỗi JS, không ảnh lỗi; trang 22 đi được với tốc độ 220.

## 8. File

Tạo mới:

- `choi.html`: trang game.
- `src/game/choi.js`: nối cảnh, câu, GUI, lưu, phím, HUD theo cảnh, bản đồ nhỏ, người câu giả, loa, công cụ dev.
- `src/game/canh.js`: cảnh map (tách từ trang 22), vẽ sharp bilinear, khoảng cách tới nước, mặt nạ mặt nước.
- `src/game/hinh-hoc.js`: hàm thuần (tách từ phần hàm thuần của trang 22), thêm hướng quăng, điểm rơi, tìm điểm gần.
- `src/game/cau-ca.js`: vòng câu người chơi và người câu giả (logic từ trang 21).
- `src/game/gui-man.js`: dữ liệu và các màn GUI của game (tách từ `gui-xem-truoc-man.js`): 52 loài, 3 map, người chơi thật, chợ theo NPC, bản đồ 3 map, hồ sơ và danh hiệu tính từ tiến trình, lên cấp.
- `src/game/choi.css`: bố cục game, hộp thoại tự cuộn, HUD gọn, màn chào và kết quả khung thấp.

Sửa (giữ nguyên hình và cách chạy của trang cũ):

- `src/man-hinh/rig-nhan-vat.js`: thêm `TOC_DO = 220`, nhịp bước theo tốc độ.
- `src/man-hinh/gui-xem-truoc.js` (trang 21), `src/man-hinh/map-chay-thu.js` (trang 22), `src/man-hinh/nhan-vat-ghep-manh.js` (trang 16): chỉ đổi sang dùng `TOC_DO` chung.
- `src/man-hinh/chu-pixel.js`: thêm tuỳ chọn `TI_LE` (mặc định tắt, trang cũ vẽ như trước) để game làm tròn cỡ chữ pixel theo px thiết bị, và `khopChu` để đặt lại cỡ khi đổi cỡ cửa sổ.
- `03-asset-xu-ly/map/ben-ong-ba.json`, `03-asset-xu-ly/map/bo-song.json`: mục 6.

## 9. Chỗ còn yếu

- Code trùng: `src/game/gui-man.js` và `src/game/canh.js` là bản tách từ code của trang 21 và 22, vì trang cũ phải giữ nguyên; sửa GUI hay cảnh về sau phải sửa ở bản game.
- Sharp bilinear vẫn có mép mềm 1 px thiết bị; khi camera trượt, độ mềm ở mép đổi theo vị trí nên nhìn kỹ thấy mép hơi "lăn tăn".
- Bộ nhớ GPU ước tính 64,7 MB ở 1920x970 DPR 1,25 (RenderTexture 3346x1692 và canvas 2400x1213 chiếm 32,7 MB), sát ngân sách 64 MB của `ke-hoach-3-map.md` mục 4.6; điện thoại DPR 3 RenderTexture 2789x1290.
- Cá trong tay vẫn là bản mềm; cần câu vẽ bằng đa giác xoay, không nằm trên lưới; vòng đếm cổng là đồ hoạ mịn.
- Người câu giả đặt phao lúc dựng map, trước khi có mặt nạ mặt nước, nên phao của họ thỉnh thoảng nằm sát lá sen.
- Trên giả lập điện thoại, worker giải mã ảnh của Pixi treo nên game tắt worker (`preferWorkers: false`); chưa thử trên điện thoại thật, chưa thử chạm thật (chỉ gọi hàm và bấm chuột).
- 1568x712 DPR 1,25 chọn k = 0,8 nên chữ HUD nhỏ (chữ 13 px còn khoảng 13 px thiết bị).
- Tủ đồ mở ở mép phải có thể che NPC đứng bên phải màn hình.
- Kinh tế, tỉ lệ ra cá, giá đồ là số tạm để chơi thử; danh sách 40 con mới chưa được duyệt.
- Máy chủ tĩnh `python -m http.server` không gửi header chống cache: sau mỗi lần cập nhật code có thể cần Ctrl+F5; khi tắt cache và tải dồn, máy chủ từng từ chối kết nối (ERR_CONNECTION_REFUSED) trong lúc kiểm tra.
