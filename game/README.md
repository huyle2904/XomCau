# Game

Toàn bộ code chạy của Khe Nứt Thủy Cung (tên cũ Xóm Câu; tên game người chơi thấy là `TEN_GAME` trong `du-lieu.js`): cảnh map, đi lại, câu cá, GUI, bộ vẽ nhân vật rig, CSS và PixiJS.
Trang vào game là `index.html` ở gốc repo, không có bước build, mọi file là ES module nạp thẳng.
Luật hình ảnh chung ở `AGENTS.md`; file này là chi tiết của phần code.

## 1. Chạy

```sh
python -m http.server 8765 --bind 127.0.0.1
```

- Mở `http://127.0.0.1:8765/` là chơi: màn tải, rồi trang Đăng nhập (Đăng ký, Chơi ngay), rồi Tạo nhân vật (Nam hoặc Nữ, gương mặt, tên, "Vào xóm câu"); người đã có tiến trình vào thẳng map (mục 6, Màn tải và cổng vào). Đổi gương mặt sau ở Tủ đồ, thẻ "Mặt" (cùng hàng chip biểu cảm).
- Sau khi đổi ảnh hoặc code, bấm Ctrl+F5 một lần: JSON dữ liệu, `rig.json` và JSON map luôn hỏi lại máy chủ, còn ảnh PNG thì theo bộ đệm trình duyệt.
- Phần chơi chung khởi tạo song song với cảnh, không giữ màn tải nếu request `choi-chung/du-lieu.json` đứng chờ.
  Người chơi có thể vào và đi lại trước khi dữ liệu mạng về; khi khởi tạo xong, game nối vào map chung đang đứng.
  Kiểm tra hồi quy bằng cách giữ request này trong trình duyệt: trang đăng nhập (hoặc tạo nhân vật) phải xuất hiện, nút vào và đi lại phải dùng được; trả request về thì chip "Chơi chung" phải hoạt động mà không tải lại trang.
- Nối GUI (`G.ket`) trước nhiệm vụ (`NV.ket`): nạp bản lưu qua ngày có thể gọi ngay móc `bao('ngayMoi')`, móc này cập nhật HUD và cần GUI sẵn sàng.
  Kiểm tra hồi quy với bản lưu đã xong hướng dẫn và có `viecNgay.ngay` là hôm trước: vào game được, có 3 việc mới, xu, cá, mồi và cần giữ nguyên.
  Bản lưu cùng ngày phải giữ tiến độ và trạng thái đã nhận thưởng; bản lưu trước khi có hướng dẫn và người đang làm hướng dẫn vẫn vào được.
- Phím: WASD hoặc mũi tên đi (giữ hai phím là đi chéo, 8 hướng), Space câu (giữ để lấy đà, thả để quăng; bấm để giật; giữ để cuộn; đứng gần NPC lúc rảnh thì Space là nói chuyện, xem Nút Nói), X lên, xuống xe, B giỏ cá, R cần câu, T tủ đồ, F sổ cá, H chợ cá, M bản đồ, N việc (người mới, việc hôm nay), L loa phường, P hồ sơ, Enter chat, Esc đóng hoặc mở cài đặt.
- Chuột hoặc chạm: nút tròn Câu làm như Space (giữ, thả); nút tròn xe (bên trái nút mồi, chỉ hiện khi đã có xe) lên, xuống xe như phím X; bấm đất để tự đi, bấm mặt nước để tự ra bờ rồi quăng về phía điểm bấm (lúc cá cắn thì bấm mặt nước là giật), bấm NPC để đi tới nói chuyện (NPC bán hàng có nút "Xem hàng").
- Nút Nói (`choi.js` `timNpcNoi`, `noiVoiNpc`): lúc rảnh (không trong vòng câu, không mở hộp thoại, không qua cổng, không trang trí, không bị giật) mà chân cách chân một NPC nói chuyện được dưới 70 ô (bỏ khi quá 84 ô, nên đứng ở mép không nháy; nhiều người thì người gần nhất) thì Space và nút Câu thành Nói: nút cùng khung `nut-cau.png`, icon `noi-npc` (bóng nói ba chấm ruột vàng), chữ "Nói"; tên NPC đó vàng, dưới nhãn có mũi nhọn pixel nhấp nhô; gợi ý dưới trái "Space: nói chuyện với <tên>" (màn chạm "Chạm Nói ...").
  NPC tĩnh (`npc/du-lieu.json`) thì mở hộp nói chuyện như bấm NPC (Ông Ba chưa kể chuyện khe nứt thì kể); NPC động đi bộ, chạy xe (`npcDong.noiDuoc`) thì quay ra nói một câu trong `noi`; chích điện, bị đuổi, công an không nói chuyện.
  NPC trước câu cá: đứng gần NPC cạnh nước thì vẫn câu bằng bấm, chạm mặt nước (gợi ý thêm "bấm mặt nước để câu"); đang câu thì nút, Space vẫn là câu, kéo. Nút Nói mở ở `click` (không ở `pointerdown`), để trên điện thoại cú chạm không rơi tiếp vào hộp vừa mở.
- Cần đi (màn chạm: `#gui.dien-thoai` hoặc `pointer: coarse`, chỉ nhận ngón tay hoặc bút, không nhận chuột; `can-di.js`): chạm chỗ trống nửa trái màn, từ 40% chiều cao trở xuống (ngoài nút HUD), thì đế gỗ hiện tại chỗ chạm (sát mép thì dời vào cho khỏi lòi), kéo núm đi 8 hướng (bắt về góc 45 độ như WASD); lệch dưới 12% bán kính đứng yên, từ đó tốc độ tăng theo độ lệch, quá nửa bán kính (17 px thiết kế) là đủ tốc độ, đi bộ hay xe như nhau, nhịp chân chậm theo (`canh.nhipDi()`); nhấc tay thì dừng và ẩn.
  Không có luồng đi riêng: `canh.datCan(nguon)` và `diChuyen` của `canh.js` đọc `nguon()` mỗi bước như phím (phím đi đang giữ thì bỏ qua cần), cùng va chạm, cùng xe, cùng cổng, huỷ lượt câu như phím (`khiDi`); `dangDiPhim()`, `dungYen()` tính cả cần.
  Ngón khác vẫn bấm nút Câu, nút HUD được (Pointer Events, mỗi cần theo một `pointerId`); đang lấy đà hoặc kéo cá thì cần không đi và khoá tới khi nhấc tay (nên giữ cần rồi bấm Câu thì không tự huỷ lượt vừa quăng); chạm cần mới lúc đang chờ cá thì đi và huỷ câu như phím.
  Chạm nhanh không kéo (dưới 8 px CSS, dưới 0,3 giây) vẫn là bấm cảnh (đi tới, ra bờ quăng, nói chuyện NPC); đã kéo thì `click` theo sau bị chặn.
  Vướng vật (phím hay cần): bước thẳng bị chặn thì `canh.js` `lach` dò hai bên trong tầm 0,25 giây đi, bên gần có lối trống thông phía trước thì bước ngang về đó (trượt qua góc bụi hoa, giếng, chuồng gà); tường dài không có lối thì đứng yên.
  Cần đi bị chặn quá 0,25 giây (không lách được) thì báo "Vướng vật cản rồi! Lùi một chút, kéo chéo để lách nha." (2,5 giây một lần); đứng sát mép nước (`ganNuoc`) không báo vì đó là chỗ câu.
  Cần ẩn khi mở hộp thoại, gõ chat, bị giật điện (`coDieuKhien`), đang trang trí nhà, qua cổng (`khiChuyen`); gợi ý đi trên màn chạm là "Kéo cần bên trái để đi".

### Tham số URL

| Tham số | Tác dụng |
| --- | --- |
| `?dev=1` | Bảng gỡ lỗi bên trái (map, toạ độ, fps, s và khung nhìn theo ô, thanh góc nhìn % cho map cũ), phím G hoặc nút G bật lớp va chạm, vùng đi được, nước, cổng. |
| `?nguoi=N` | N người câu giả trên map lưới ô (Bến Cây Gạo, Phố Cầu Son, Đồi Thông Thác Bạc; 0 đến 80) để thử độ thoáng: khoảng một nửa đứng câu rải dọc bờ, cách nhau khoảng 46 ô, số còn lại đi lại giữa các điểm đến (quán, cửa hàng, quầy cá, bến); không đứng câu, không lấy điểm đến trong 90 ô quanh chỗ xuất hiện (spawn, cổng) và 130 ô quanh vùng hướng dẫn người mới (bến đá, Ông Ba). Người đứng câu không đứng chỗ hình người đè hình vật map: sau vật (vật che người) hay trước vật thấp từ 64 ô trở xuống (chó nằm, chõng, ghế bị người che) (`deVat` trong `chonNguoiGiaO`). Không có tham số thì mỗi map có 4 người đứng câu. |
| `?map=<map>&moi=<tên>` | Link mời chơi chung: mở thẳng map đó (mọi người cùng map thấy nhau, không có phòng); `moi` là tên người mời (màn chào "<tên> mời bạn câu ở <map>", vào map thì ra đứng cạnh người đó nếu còn ở đó); link cũ `?phong=<map>[-<số>]` vẫn mở được map đó, số bị bỏ (mục 6, Khoe và link mời). |
| `?mang=0` | Chơi thử ngoại tuyến (chip "Chơi thử ngoại tuyến"): không chơi chung, bản lưu riêng `xom-cau:choi:ngoai-tuyen` chép từ bản thật lần đầu, không bao giờ lên máy chủ hay gộp vào bản thật; không có trang đăng nhập, người mới vào thẳng Tạo nhân vật. |
| `?npcThu=<id,id>` | Gọi NPC trong `npc/du-lieu.json` tới đứng thành hàng trên chỗ xuất hiện của map đang chạy, để thử việc của NPC ở map khác hay NPC chưa đặt vào map nào (vd `?npcThu=bac-lam,co-hoa,chi-thao`: đổi rác, mồi dâu, ảnh check-in của Đồi Thông Thác Bạc). |
| `?caMap=<map>[:<loại nước>]` | Câu ở đâu cũng ra cá của map đó (và loại nước đó), để thử mồi, cá của map khác hay map chưa vào game (vd `?caMap=doi-thong-thac-bac:vuc-thac`). |
| `?khu=that` | Chỉ ở máy làm game: vào môi trường dữ liệu của game thật (`that`) thay vì môi trường thử (`thu`); đây là tách môi trường, không phải phòng. |
| `?thuLoi=1` | Ném một lỗi JS sau 3 giây để thử báo lỗi tự động (`van-hanh.js`; không có tác dụng lúc `?mang=0`). |
| `?suKien=<id>[:giây]` | Thử sự kiện theo map: sự kiện `id` dài `giây` (mặc định như dữ liệu), lặp mỗi `giây + 30` giây, mọi tab cùng tham số cùng lịch (`choi-chung/README.md`, mục Sự kiện theo map). |
| `?ngay=YYYY-MM-DD` | Thử lịch lễ và việc ngày ở ngày đó (lễ, việc lễ, chợ phiên, trang trí, lời NPC, đồ lễ); không đổi giờ sự kiện ngắn (mục 6, Lễ theo lịch Việt). |
| `?npcDong=<id>[:giây]` | Thử NPC động (`npc/npc-dong.json`): chỉ NPC `id` ra ở map đang đứng, mỗi `giây + 20` giây một lượt dài `giây` (mặc định `keoDaiGiay` của nó), mọi tab cùng tham số cùng lịch (mục 6, NPC động). |
| `?nha=1` | Vào thẳng nhà riêng của mình (đã có nhà) thay vì map đã lưu (mục 6, Nhà riêng). |
| `?than=meowa` | Chỉ để thử: nhân vật người chơi dùng bộ thân Meowa (`nhan-vat/anh/pixel/meowa/`, `nhan-vat/README.md` mục Biến thể thử thân Meowa); người khác, ảnh GUI và bản lưu giữ bộ chuẩn. |
| `?troiDoi=<kiểu>[:giây]` | Thử Trời đổi (`troi-doi.js`): kiểu `xoay` (đang bật), hoặc `sam`, `mua`, `suong`, `giong` (đang tắt bằng dữ liệu, vẫn ép được), dài `giây`, lặp mỗi `giây + 45` giây (báo trước 15 giây), mọi map, mọi tab cùng tham số cùng lịch (mục 6, Khe nứt và Trời đổi). |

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
| `can-cau.js` | Hình cần câu vẽ mịn cho 7 loại (4 cần, 2 skin và cần chích điện `chich-dien` của NPC động Tư Chích): thân thon, cán, khoen, máy quay, chi tiết theo loại; lớp `Ghi` ghi lệnh vẽ rồi phát lại ở Canvas2D. |
| `ung-dung/` | Khung chạy trên điện thoại: `khung-chay.js` và `khung-chay.css` (xoay ngang, toàn màn hình, gợi ý cài, chặn cử chỉ, vùng an toàn), manifest, icon ứng dụng (`gui/cong-cu/dung_icon_ung_dung.py` dựng lại icon). |
| `gui-man.js` | Các màn GUI (chào, kết quả, giỏ cá, cần câu, tủ đồ, sổ cá, nói chuyện với NPC, cửa hàng NPC, bản đồ, loa, hồ sơ và danh hiệu, cài đặt, khoe, xác nhận, chọn mồi, việc), khung theo dõi việc, bảng tin (`themTin`), loa phường (`docLoa`, `docTinMap`), cộng thưởng (`nhanThuong`) và trạng thái người chơi `S`. Module khác thêm màn bằng `themMan(tên, tiêu đề, ve(tham), { 'data-lam': (nút, tham) => ... })` (mở, đóng, Esc, nút như màn có sẵn), dùng chung khung `hop({...})` và hộp hỏi lại `xacNhan({...})`. |
| `nhiem-vu.js` | Luật và trạng thái nhiệm vụ (không DOM): chuỗi người mới với Ông Ba, 3 việc mỗi ngày đổi lúc 5 giờ sáng giờ Việt Nam, đếm sự kiện `su(loai, du)`, thưởng, bỏ qua, đích của mũi tên (mục 6, Người mới và việc ngày). |
| `lich-le.js`, `le-hoi.js` | Lịch lễ Việt và chợ phiên cuối tuần: `lich-le.js` là hàm thuần đọc ngày làng, lễ đang có, thứ và tuần từ `leHoi` của `choi-chung/du-lieu.json`; `le-hoi.js` nối vào game (chip Ngày hội, màn Ngày hội, loa, lọc loài lễ, giá chợ phiên, lời NPC ngày lễ, việc lễ) (mục 6, Lễ theo lịch Việt). |
| `danh-hieu.js` | Luật và trạng thái danh hiệu (không DOM): điều kiện theo `loai` đọc từ `danhHieu` của `vat-pham/du-lieu.json`, tiến độ, đạt thì thưởng và báo, đeo danh hiệu (mục 6, Danh hiệu). |
| `the-share.js`, `qr.js` | Thẻ khoe 1080x1350 vẽ bằng Canvas2D (thẻ cá, thẻ tin loa phường, thẻ ảnh check-in) kèm dòng mời và mã QR; `qr.js` tự sinh mã QR (chế độ byte, mức sửa lỗi M, phiên bản 1 tới 10), không gọi dịch vụ ngoài (mục 6, Khoe và link mời). |
| `can-di.js` | Cần đi nổi trên màn chạm (mục Phím, chạm): đế, núm `#can-di`, nguồn hướng và tốc độ cho `canh.datCan`. |
| `viec-npc.js` | Việc của NPC ngoài cửa hàng (khoá trong `npc/du-lieu.json`): đổi rác lấy quà (`doiRac`, bác Lâm), chụp ảnh check-in (`checkIn`, chị Thảo); đăng ký màn, nút vào `gui-man.js` bằng `themMan` (mục 6, Việc của NPC Đồi Thông). |
| `am-thanh.js` | Âm thanh tổng hợp bằng WebAudio, không file âm thanh: tiếng động `amThanh.phat(tên)`, tiếng môi trường và nhạc nền ngũ cung theo map (mục 6, Âm thanh). |
| `rig-nhan-vat.js` | Nhân vật pixel B (`nhan-vat/anh/pixel/rig-pixel.json`: khung vẽ sẵn 5 hướng x 14 khung, lọc nearest, neo làm tròn nửa ô), 8 hướng (`HUONG_8`; `xuong-phai`, `phai`, `len-phai` lật ngang hướng trái tương ứng): tư thế đứng, đi, lấy đà (`nap`: giữ ở cuối cú vung), quăng, chờ, cắn, kéo (cần cong, tay run theo `cangDay`), giơ cá, ngồi xe (`datXe`); bị giật điện (`giatDien` giây: run người, mặt ngạc nhiên); dùng chung cho game và trang xem. `taiRig` nạp `rig.json` (cá trong cảnh) và `rig-pixel.json`. `new NhanVat(rig, tp)`: `tp` có khoá `O_TP` (ô đồ và gương mặt `mat`); id lạ vẽ món mặc định của ô, không có `mat` thì mặt theo tóc. `anhPixel` ghép ảnh GUI, `xoaMin` xoá phần lớp mịn bị thân che, `locPixel` đổi lọc atlas theo s. |
| `hinh-hoc.js` | Hàm thuần: 8 hướng nhìn (`HUONG_8`, `huongTheo8(dx, dy)`, `laTrai`, `laPhai`, `laLen`, `huongVe`, vectơ quăng `HUONG_VEC`), và cho map cũ: đa giác, va chạm theo hộp, A*, camera, điểm rơi phao theo px thế giới. |
| `hinh-hoc-o.js` | Hàm thuần cho map lưới ô: đa giác thành lưới ô, trường khoảng cách tới nước, va chạm theo hộp chân, A*, điểm rơi phao theo ô; hằng số lưới và luật câu ở đầu file. |
| `du-lieu.js` | Mọi đường tới ảnh, map, rig (`DUONG`; `DUONG.maps` là các map có trong game), tên map (`TEN_MAP`, cả map đang ẩn và chưa dựng), và `taiDuLieu()` đọc 3 file JSON dữ liệu. |
| `bac-hiem.js` | Bậc độ hiếm: tên, điểm bảng vàng, kinh nghiệm, trọng số chọn bậc cá (rác theo mồi). Là luật game, không phải dữ liệu từng loài. |
| `tokens.css` | Màu, font (`--font-tieu-de`, `--font-chu`; trong game chữ thường là Be Vietnam Pro), bậc độ hiếm `--r-<bậc>` (thẻ share đọc màu bậc, font từ đây). |
| `gui-pixel.css` | Thành phần GUI pixel kiểu bản cũ (commit `ed8b846`): khung gỗ, tre, giấy dó, sơn mài đỏ, nút có gờ, chip, huy hiệu, thanh, nhãn độ hiếm, bóng nói, nút tròn câu, lớp chữ `tx-*`, ảnh thẻ `.anh-the`, vùng an toàn `--at`, `--ap`, `--atr`, `--ad` (`gui/README.md`). |
| `gui-co.js` | Cỡ GUI theo thiết bị: `datCoGui()` zoom `#gui` (và `#noi-tai` của màn tải) để mỗi pixel GUI là n px thiết bị nguyên, đặt viền chữ cứng `--tv*`, lớp `gon`, `dien-thoai`, phát sự kiện `gui-doi-co`; `heSoGui()` là hệ số zoom hiện tại. |
| `gui-man.css` | Bố cục HUD và từng màn (bố cục máy tính đầy đủ, khung pixel bản cũ). |
| `choi.css` | Bố cục trang game: canvas, nhãn trên cảnh, thông báo, HUD gọn (`#gui.gon`), HUD và hộp thoại điện thoại kiểu pixel (`#gui.dien-thoai`). |
| `vendor/pixi-8.21.0.min.js` | PixiJS 8.21. |
| `mang.js`, `kenh-cf.js` | Lớp mạng chơi nhiều người: phiên khách hoặc tài khoản, đăng ký thành viên map (`vao_map`; nhà riêng `vao_nha`), kênh người chơi theo map (nhà riêng `nha:<khu>:<uid>`) qua Worker Cloudflare (`kenh-cf.js`: WebSocket, ping, tự nối lại; `?rt=sb` quay về Supabase Realtime), presence, nhịp gửi, nối lại (`choi-chung/README.md`). |
| `choi-chung.js`, `choi-chung.css` | Nối mạng vào game: người chơi khác trên cảnh, chat thật, biểu cảm, thẻ người, chip "Chơi chung · N người", link mời theo map, bớt người câu giả. |
| `su-kien.js` | Sự kiện theo map: giờ chung (giờ máy chủ), lịch từ `choi-chung/du-lieu.json` `suKien`, hiệu ứng lên cá (`suKien` của loài), chip đếm ngược, loa, Thi câu Hồ Son (bảng cả map, chốt, thưởng). |
| `ca-to.js` | Cá to nhất hôm nay theo map: ghi kỷ lục của mình (Supabase `ghi_ca_to`; khu kinh tế máy chủ thì `xong_cau` ghi), thẻ "Cá to hôm nay" trong Hồ sơ. |
| `ten-nguoi-gia.js` | Tên người câu giả (xưng hô + tên gọi ở nhà), dùng cho người câu giả trên map và trên bảng Thi câu máy chủ. |
| `ban-be.js` | Bạn bè và an toàn: Kết bạn, Chặn, Báo cáo trên thẻ người; bảng Bạn bè (bạn đang chơi ở map nào, Tới chỗ bạn, lời mời, đã chặn); hộp hỏi kết bạn; màn Báo cáo; bỏ chat người bị chặn, tắt chat map. |
| `may-chu.js` | Client dữ liệu/Realtime dùng chung cho cả game: phiên khách (`xom-cau:phien-mang`) hoặc phiên tài khoản (`xom-cau:tai-khoan`); đăng ký, đăng nhập, làm mới, đăng xuất qua Edge Function `tai-khoan`; làm mới bị `bi-khoa` (trang quản trị khoá) thì như phiên hết hạn, `phienHetHan().khoa` có lý do, hạn. |
| `luu-may.js` | Lưu đám mây: bản lưu ghi vào bảng `ban_luu`, đọc lúc mở game, đẩy lên thưa, gộp ba chiều khi máy và máy chủ khác nhau (mục 7). |
| `van-hanh.js` | Báo lỗi tự động (`baoLoi`, móc vào `ghiLoi` của `choi.js`, RPC `ghi_loi`) và thống kê chơi (`ghiSuKien`, lô gửi `ghi_su_kien`): `batVanHanh` khi có lưu mây, `daVaoGame`, `xongTai` (`choi-chung/README.md` mục Vận hành và quản trị). |
| `qua-tang.js` | Lúc vào game và mỗi 5 phút đọc `cau_hinh` (Nước xoáy ép, nhân xu bán, bảo trì) và gọi `nhan_qua()`: cộng quà vào `S`, đổi tên, báo khoá chat (`quan-tri/README.md`). |
| `tai-khoan.js` | Trang Đăng nhập, Đăng ký, Chơi ngay của cổng vào (móc `cong` của màn chào) và màn "Tài khoản" trong Cài đặt: đăng ký tên + mật khẩu (giữ nguyên UID và tiến trình khách), đăng nhập ở máy khác, đăng xuất (mục 6 Màn tải và cổng vào, mục 7). |
| `man-tai.js` | Màn tải `#dang-tai`: cảnh pixel làng ven sông có khe nứt thủy cung phóng nguyên lần (giữ lại làm nền màn chào: `xongManTai({ giuNen })`, `boNenChao()`), logo ảnh pixel, thanh tải theo tiến độ thật, mẹo đổi mỗi 4,5 giây; nạp trước `choi.js`; `xongManTai()` gỡ màn, `meoGui` là mẹo dùng chung với màn xe buýt (mục 6, Màn tải và cổng vào). |
| `be-ca.js`, `be-ca.css` | Bể cá trưng bày: màn `be-ca` (đăng ký qua `G.themMan`), thả cá từ giỏ, đem ra, nâng bể, nền bể pixel vẽ bằng code, cá mềm bơi, bấm cá xem tên, xem bể người cùng map, chụp bể (mục 6, Bể cá và câu cùng bạn). |
| `cau-cung.js` | "Câu cùng bạn": chip và hệ số chờ cá cắn khi đứng câu gần người chơi thật (mục 6, Bể cá và câu cùng bạn). |
| `noi-nhanh.js` | Câu nói nhanh: nút ô gỗ cạnh nút biểu cảm, bảng 10 câu ngắn kiểu Việt gửi như chat, phím Q rồi 1-9, 0 (mục 6, Câu nói nhanh, loa toàn xóm, con nước). |
| `loa-xom.js` | Loa toàn xóm: cá Huyền Thoại trở lên thì loa ở mọi map đọc, Thần Thoại có dải loa viền vàng nhấp nháy (mục 6, Câu nói nhanh, loa toàn xóm, con nước). |
| `con-nuoc.js` | Con nước trên sông Bến Cây Gạo và Phố Cầu Son theo giờ chung: hệ số lên cá, cỡ cá, chip, gợn trên sông (móc `canh.themVeNuoc`) (mục 6, Câu nói nhanh, loa toàn xóm, con nước). |
| `troi-doi.js` | Trời đổi theo giờ chung (bản beta chỉ Nước xoáy): lịch, lọc loài, vòng xoáy, lớp phủ pixel, tiếng, chip, loa, `xemTruoc` cho màn mở đầu (mục 6, Khe nứt và Trời đổi). |
| `mo-dau.js`, `mo-dau.css` | Màn mở đầu 7 câu của Ông Ba cho người mới, nghe lại trong hộp nói chuyện; kiểu màn kết quả sinh vật khe nứt (mục 6, Khe nứt và Trời đổi). |
| `an-mung.js` | Hình pixel khi sinh vật khe nứt cắn và lên bờ: vòng gợn ngọc, cột ngọc, sao, chớp; khe ngọc, bóng lớn của màn mở đầu. |
| `goi-bong.js` | Gọi Cá Bống Của Tấm bằng câu chat cạnh giếng nhà Ông Ba. |
| `hud-dt.js` | HUD điện thoại gọn: nút gom Chat, Biểu cảm, Nói nhanh; hàng 3 nút vuông Bản đồ, Nhiệm vụ, Thông tin dưới thẻ người chơi; bảng Thông tin liệt kê sự kiện đang có (`gui/README.md` mục Cỡ theo thiết bị). |
| `npc-dong.js` | NPC động theo giờ chung (`npc/npc-dong.json`): nhân vật mạng chế đi bộ ghé người chơi hay chạy xe máy qua lối chính, Tư Chích chích điện người đang câu, Ba Chọi bị công an xã dí nhảy xuống nước (nước động); tia điện ở lớp mịn, gợn ở lớp nước, rung màn (mục 6, NPC động). |
| `quan-nuoc.js` | Quán nước chú Bảy: màn `quan-nuoc` (nút "Gọi nước" đăng ký qua `themViecNpc`), đồ uống có tác dụng theo phút chơi, hàng chip đồng hồ trên trái (mục 6, Quán nước, đơn bà Sáu, sổ cá có thưởng). |
| `thu-cung.js` | Luật thú cưng (không DOM, Pixi): mua, dẫn, đặt tên (lọc như tên người chơi), cho ăn, nết theo loài, dữ liệu presence `hoSo()` (mục 6, Thú cưng). |
| `thu-cung-canh.js` | Diễn viên thú cưng pixel B trên cảnh (atlas mỗi loài, 5 hướng vẽ, nearest, neo làm tròn nửa ô): đi theo vệt chân chủ, ngồi cạnh lúc câu, nằm khi nghỉ, nhảy vui khi chủ giơ cá, diễn lúc đào, mổ, lặn; dùng chung cho mình, người câu giả, người thật. |
| `thu-cung-gui.js` | Màn `thu-cung` (tiệm Bé Na và tủ thú của mình, tab đồ ăn) và `thu-cung-ten` (đặt tên); nút "Tiệm thú cưng" trong hộp thoại NPC có khoá `thuCung` qua `themViecNpc`. |
| `xe.js` | Luật xe (không DOM): `S.xe` (đã mua, xe đang dùng, đang cưỡi), mua, chọn, lên, xuống (`doiCuoi`), presence `hoSo()`; `ganXe(nv, du)` gắn hình xe cho một diễn viên (mình và người thật khác) (mục 6, Xe). |
| `xe-ve.js` | Diễn viên xe pixel B: atlas mỗi xe, khung xe, lớp trước vẽ đè người lái, mảnh bánh quay theo pha (quãng lăn / bán kính); 8 hướng (hướng phải lật hướng trái), neo làm tròn nửa ô như người pixel; `taiXe` tải atlas một lần mỗi xe. |
| `loc-pixel.js` | Lọc ảnh pixel B của xe, thú cưng theo cỡ hiện (nearest, tuyến tính khi mỗi px sprite dưới 1 px thiết bị), `canh.js` gọi khi đổi s như `locPixel` của rig. |
| `xe-gui.js` | Màn `xe` (showroom chị Hai và xe của mình: mua, chọn xe đang dùng, lên, xuống xe); nút "Xem xe" trong hộp thoại NPC có khoá `xe` qua `themViecNpc`. |
| `nha.js` | Luật nhà riêng (không DOM): `S.nha`, `S.khoNoiThat`, mua, nâng cấp, mua đồ, vào nhà mình (cổng Xóm Nhà, map ảo `nha`), tới nhà bạn, nội thất trên cảnh (`canh.datVatDat`), kiểm chỗ đặt, quyền vào nhà, TV, bảng `nha` và tin kênh nhà (mục 6, Nhà riêng). |
| `nha-gui.js`, `nha.css` | Thẻ `nha`, `noiThat` của cô Út trong khung chợ (`G.themNhomCho`), nút Trang trí và Nhà trong nhà mình, bảng trang trí (kho, chọn, đặt, lật, cất), màn `nha` (quyền vào nhà, TV). |
| `tv.js` | TV YouTube: IFrame Player API (nạp khi vào nhà lần đầu), khung đặt đúng mặt tivi theo camera mỗi khung, phát theo giờ chung, "Chạm để phát", báo lỗi nhúng. |
| `don-hang.js` | Đơn hàng mỗi ngày của bà Sáu: bốc đơn lúc 5 giờ sáng, màn `don-hang`, giao cá trong giỏ, lời nhắc đơn, dấu "!" trên đầu bà (mục 6, Quán nước, đơn bà Sáu, sổ cá có thưởng). |
| `loc-chat.js` | Lọc từ tục tiếng Việt, link, số điện thoại trong chat và tên người khác. |
| `vendor/supabase-js-2.117.2.min.js` | supabase-js 2.117.2 một file ES module (cách dựng ở `choi-chung/README.md`), chỉ nạp khi vào game. |

### Dữ liệu game đọc

| File | Nội dung | README |
| --- | --- | --- |
| `sinh-vat/du-lieu.json` | 65 sinh vật: tên, độ hiếm, map, nước, cm, giá, hành vi, câu meme; game chỉ ra cá và Sổ cá chỉ đếm 32 con của 2 map đang mở. | `sinh-vat/README.md` |
| `npc/du-lieu.json` | NPC: tên, bộ đồ, vai, lời nói chuyện, cửa hàng (nhóm hàng bán), nhiệm vụ (`nhiemVu`: chuỗi người mới, việc ngày), quán nước (`quanNuoc`), đơn hàng (`datHang`). | `npc/README.md` |
| `npc/npc-dong.json` | NPC động: tên, vai, bộ đồ, kiểu hành vi, lịch theo giờ chung, câu nói, thông số chích điện và nước động, tuyến xe máy mỗi map. | `npc/README.md` |
| `vat-pham/du-lieu.json` | Cần, skin, mồi, vật liệu, giá và phát hành đồ mặc, bạn đồng hành, đồ của người mới, các bậc bể cá (`beCa`), đồ uống (`doUong`), mốc thưởng Sổ cá (`thuongSoCa`), xe (`xe`: giá, tốc độ, hộp va chạm, tư thế người lái, ảnh và điểm neo từng hướng). | `vat-pham/README.md` |
| `map/<id>/<id>.json` | Map: nền, vật, vùng đi được, nước, cổng, vị trí NPC. | `map/README.md` |
| `nhan-vat/anh/rig.json`, `nhan-vat/anh/pixel/rig-pixel.json` | `rig.json`: sinh vật trong cảnh (`ca`: ảnh, tên, cm, rộng); `rig-pixel.json`: nhân vật pixel B (khung, atlas từng món, gương mặt, danh mục tủ đồ `tuDo`, `guongMat`, bộ mặc định `macDinh` chép từ `nhan-vat/du-lieu.json`). | `nhan-vat/README.md` |
| `choi-chung/du-lieu.json` | Chơi nhiều người: máy chủ, thế giới chung (`theGioi`), đường truyền thời gian thực (`thoiGianThuc`: URL Worker, giới hạn tin), ngân sách tin Supabase (`nganSach`, đường `?rt=sb`), "câu cùng bạn" (`cauCung`), chat, câu nói nhanh (`cauNhanh`), bạn bè (`banBe`), lý do báo cáo (`baoCao`), lưu đám mây (`luuMay`), giới hạn tên và mật khẩu (`taiKhoan`), 6 biểu cảm, từ cấm, con nước (`conNuoc`), lịch và hiệu ứng sự kiện theo map. | `choi-chung/README.md` |

Ảnh sinh vật, vật phẩm trong GUI là ảnh thẻ nét (`DUONG.sinhVat.the`, `DUONG.vatPham.the`, bóng mục chưa mở `theBong`); `gui-man.js` chọn thư mục theo id có trong `vat-pham/du-lieu.json` hay không (chỗ dùng: `gui/README.md`, mục Ảnh sinh vật, vật phẩm).
Sinh vật giơ trên tay là ảnh mềm `sinh-vat/anh/canh/` (`DUONG.anhCa`), co về đúng `rig.ca[id].rong` px thế giới.

## 3. Hai kiểu map

| | Map lưới ô (Bến Cây Gạo, Phố Cầu Son, Đồi Thông Thác Bạc) | Map cũ (Ao Làng, Bờ Sông; đang ẩn) |
| --- | --- | --- |
| Dữ liệu | `map/<id>/<id>.json`, `vat.json`, `vat.png`, `nen/` | `map/<id>/<id>.json`, `nen/`, vật ở `map/vat-cu/` |
| Đơn vị | ô (1 ô = 1 pixel nghệ thuật của map = `HO.PX_O` px thế giới cũ) | px thế giới (người cao 100 px) |
| Cách vẽ | Canvas cỡ px thiết bị, cảnh phóng nguyên lần s (mục 4) | RenderTexture (cảnh nearest) rồi co lọc tuyến tính ("sharp bilinear") |
| Va chạm | Lưới ô đã co theo hộp chân (±6 x ±3 ô) | Đa giác `diDuoc`, `chan`, hộp vật |
| Nước, câu | Raster đa giác `nuoc` theo `loai`; câu được khi chân cách mép nước câu được không quá 30 ô | Đa giác `nuoc`, mặt nạ màu nền; câu được khi cách mép nước không quá 50 px |

`canh.js` biết kiểu map qua `maps[id].vat` (có là map lưới ô).
Đường ảnh trong JSON map tính từ thư mục chứa JSON; vật map cũ tính từ thư mục chứa `map/vat-cu/atlas.json`.
Map trong game là các map có trong `DUONG.maps` (`du-lieu.js`): Bến Cây Gạo, Phố Cầu Son và Đồi Thông Thác Bạc. Ao Làng, Bờ Sông là map cũ tạm gác, đã bỏ khỏi `DUONG.maps` (dữ liệu giữ trong `map/`, thêm lại một dòng `{ json }` là chạy lại được); không còn map cũ thì `canh.js` không tải `map/vat-cu/atlas.json`.
Bản lưu đang ở map không còn trong game (người chơi cũ ở Ao Làng, Bờ Sông) thì vào lại ở spawn Bến Cây Gạo, xu, cá, đồ giữ nguyên (`choi.js` ngay sau khi nạp bản lưu).
Map cũ đóng băng tới khi dựng Ao Làng, Bờ Sông v2; khi đó xoá nhánh map cũ ở `canh.js`, `cau-ca.js`, `hinh-hoc.js` và thư mục `map/vat-cu/`.
Cổng hai chiều: vào lại một map từ cổng thì xuất hiện ở `spawn` của cổng đó (cổng phải Bến Cây Gạo sang cổng trái "Xe buýt" của Phố Cầu Son và ngược lại; cổng phải "Xe khách" của Phố Cầu Son sang cổng phải "Xe khách" của Đồi Thông Thác Bạc và ngược lại).
Cổng sang map chưa có trong `DUONG.maps` thành cổng `dong-tam`: bước vào thì thông báo "<chữ bảng> đi <tên map>: Sắp mở" (tên map do `tenMap` của `choi.js`), không chuyển map, không lỗi; hiện không còn cổng nào như vậy.

## 4. Luật một lưới (map lưới ô)

- Cảnh pixel (map, vật, con vật, gợn nước) cùng một lưới ô: không xoay, không co giãn lẻ, chỉ lật ngang. Nhân vật pixel B (người chơi, NPC, NPC động, người câu giả), xe, thú cưng là lưới thứ hai mịn gấp đôi (2 px sprite mỗi ô): neo làm tròn về nửa ô, lọc nearest khi mỗi px sprite từ 1 px thiết bị (s chẵn thì đều), s = 1 (Xa) thì lọc tuyến tính (`locPixel`, `loc-pixel.js`). Diễn viên mềm (cá giơ tay) và bóng dưới chân không thuộc lưới: lọc tuyến tính có mipmap, đi mượt. Cần câu, dây câu, phao, vòng đếm cổng vẽ mịn ở lớp riêng (mục "Hai lớp vẽ").
- `s` là s của cấp góc nhìn (dòng Góc nhìn dưới đây), không nhỏ hơn `ceil(max(W / rộng map, H / cao map))`, với W, H là px thiết bị (đo bằng `ResizeObserver` hộp `device-pixel-content-box`, lệch thì lấy `innerWidth x DPR`).
- Canvas Pixi cỡ px thiết bị (`vw * s` x `vh * s`, `vw = ceil(W / s)`, `vh = ceil(H / s)`), `theGioi` phóng s lần: map, vật, gợn nước nearest phóng nguyên lần; nhân vật, xe, thú cưng pixel nearest (1 px sprite = s/2 px thiết bị); diễn viên mềm lọc tuyến tính có mipmap (mảnh ảnh gốc co khoảng 3 lần mà không lấp lánh).
- Khung nhìn không lớn hơn map (nhờ số hạng `ceil`), nên màn rộng thì thấy thêm map, không dải đen, camera kẹp trong map.
- Camera làm tròn về px thiết bị (1/s ô) để người đi mượt mà ô map vẫn trùng lưới px thiết bị. Vật làm tròn khi dựng.
- Vị trí người đi mượt theo giây (số lẻ), không làm tròn.
- Bóng dưới chân (`taoNhanVat` trong `canh.js`, số ở `BONG`): elip mềm 54 x 17 đơn vị rig, tâm đậm, viền mờ dần, sắc nâu than ấm, blend `multiply` nên nền tối đi mà vẫn giữ sắc đất, cỏ, đá; là con của nhân vật nên đi theo người từng px thiết bị, không nhích theo ô.
  Bóng cũ là elip pixel nhạt bám lưới ô, nhích từng ô so với người đi mượt, làm diễn viên mềm trông như dán lên map (`tai-lieu/danh-gia/choi-thu-01.md`).
- Nhân vật phóng `tl = 1 / HO.PX_O` (đơn vị rig là px thế giới cũ, `HO.PX_O` = 1672 / 960 ở `hinh-hoc-o.js`); sprite pixel phóng `PX_O / 2` (`rig.pixel.s`).
- Góc nhìn cố định mọi thiết bị (người dùng chốt theo màn 1960x888 px thiết bị thấy 980x445 ô; không còn dòng Góc nhìn trong Cài đặt): `sF = max(W / 960, H / 540, W / rộng map, H / cao map)` px thiết bị mỗi ô (khung 960x540 ô phủ kín màn), cách số nguyên gần nhất dưới 6% thì lấy số nguyên (`canh.js` `tinhS`); bản lưu cũ có `gocNhin` khác 0 tự về 0.
  sF nguyên: canvas vẽ thẳng px thiết bị, nét nhất (1920x970 DPR 1: s 2, 960x485 ô; 1568x710 DPR 1,25: s 2, 980x444 ô). sF lẻ: vẽ ở `s = ceil(sF)` (map, vật, nhân vật vẫn phóng nguyên lần trên canvas) rồi trình duyệt co canvas về đúng màn, lọc mịn (`image-rendering: auto`), hơi mềm nhưng không răng cưa (1134x640 DPR 1,25: sF 1,48, vẽ s 2, 958x540 ô; 1920x970 DPR 1,25: sF 2,5, vẽ s 3, 960x486 ô; điện thoại 844x390 DPR 3: sF 2,64, vẽ s 3, 960x443 ô).
  Map cũ: 100 % góc nhìn chuẩn (thấy ít nhất 1672 x 941 px thế giới).
- Map nhà (khoá `nha`, `map/nha-cap-<n>`): s là s nguyên lớn nhất cho cả nhà nằm trọn trong màn (tối thiểu 1), nên phòng chiếm phần lớn màn; camera đứng yên, nhà ở giữa ngang, dọc dồn 3/4 chỗ thừa lên trên để HUD trên ít che tường; ngoài nhà là nền nâu than `#362824` (nền renderer, không dải đen tuyền).
  Bảng trang trí báo phần màn bị che (`canh.datVungChe({ phai, duoi })`, px CSS, đo khi đổi kiểu bảng, đổi cỡ màn): bảng bên thì nhà dời vào phần trái còn thấy, thanh gọn khi cầm món thì nhà dời lên trên thanh (cao hơn phần còn thấy thì tràn đều hai đầu); s không đổi nên đặt đồ không nhảy cỡ. Điện thoại đang cầm món thì thanh gọn bỏ hàng tiêu đề và HUD trên ẩn tạm (lớp `#gui.dang-cam-mon`) để chạm được tường treo đồ.
  Cỡ đo (s, khung nhìn theo ô): 1920x970 DPR 1 và 1536x776 DPR 1,25 nhà lá s 3 (640x324, nhà 480x320), nhà gạch, nhà lầu s 2 (960x485); 844x390 DPR 3 nhà lá s 3 (844x390), nhà gạch, nhà lầu s 2 (1266x585).
- Cá trong cảnh là ảnh mềm `sinh-vat/anh/canh/` (độ phân giải cao), co về `rig.ca[id].rong` px thế giới nhân `tl()` (`choi.js` `texCa`), không làm tròn về ô, xoay khi bay lên.
- Gợn nước khi phao rơi, cá cắn: bốn khung vòng elip nở dần, mỗi nét 1 ô, màu đặc.

### Hai lớp vẽ: pixel và mịn

`canh.js` vẽ mỗi khung hai lớp chồng nhau, lớp mịn nằm trên:

| Lớp | Là gì | Cách vẽ |
| --- | --- | --- |
| Cảnh | map, vật, gợn nước, nhân vật, xe, thú cưng pixel B (pixel); cá giơ lên (diễn viên mềm) | Pixi, canvas cỡ px thiết bị: cảnh và diễn viên pixel nearest, diễn viên mềm lọc tuyến tính có mipmap (map cũ: `rt` như trước) |
| Mịn | cần câu trên tay (mọi người), dây câu, phao, vòng đếm cổng | Canvas2D riêng `canvas.lop-min` đè lên canvas Pixi, khử răng cưa, toạ độ thế giới không làm tròn |

- Lớp mịn có độ phân giải `min(DPR, 2)` px bitmap mỗi px CSS (`DPR_MIN_TOI_DA` ở `canh.js`): nét cần, dây vẫn mịn (dây dày 1,25 px bitmap, viền cần 1 px bitmap) mà canvas phủ cả màn không nặng như ở DPR 3 đủ; số đo FPS ở mục 8.
- Khung vẽ chung `MIN` (`canh.min`): `g` (Canvas2D), `k` (px bitmap mỗi đơn vị thế giới), `ox`, `oy` (gốc), `netVe` (đơn vị rig mỗi px bitmap), `pd` (px bitmap mỗi px thiết bị).
  Mỗi khung `capNhatLopMin` xoá lớp, vẽ cần của mọi người xếp theo y (`NhanVat.veCanMin`), rồi gọi `khiVeMin` (`cau-ca.js`: dây và phao), rồi vòng đếm cổng.
  Vật và người (người chơi, NPC, người câu giả, người thật) có y lớn hơn z của việc vẽ nào chồng hộp với mình thì xoá phần mình phủ (`NhanVat.xoaMin`: `destination-out` mọi sprite pixel đang hiện của người).
  Cần theo hướng: quay lên (`laLen`) thì z cần nhỏ hơn y người một chút nên thân và tay che cần (tay nắm trên cần); hướng xuống, ngang thì cần trước thân rồi xoá lại trong vòng nắm tay (`vongTay`, 4 px sprite quanh gốc cần) để nắm tay đè lên cần.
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

- GUI là pixel kiểu bản cũ (commit `ed8b846`, người dùng chọn sau khi so với bản GUI mịn `37b0512`): khung, nút cắt 9 mảnh `gui/anh/khung/` phóng x2, icon pixel `gui/anh/icon-px/` hiện x1, `image-rendering: pixelated`; riêng icon có tên trong `ICON_MIN` (`du-lieu.js`: nút HUD, nút điện thoại, chat, xe, mồi, nút câu) là icon mịn `gui/anh/icon/` (`gui/README.md` mục Icon).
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
- Icon ứng dụng dựng lại bằng `python gui/cong-cu/dung_icon_ung_dung.py` (vòng nước nứt, phao, đuôi cá của logo trên nền kem; `icon-32.png` là favicon).

### Chữ

- Kiểu chữ bản cũ: Baloo 2 (`--font-tieu-de`) cho tiêu đề, nhãn nút, chip; Nunito 900 cho tên và số; Be Vietnam Pro (`--font-chu` trong game) cho chữ dài; lý do chọn ở `gui/README.md`, mục Chữ.
- Chữ là chữ vector do trình duyệt vẽ đúng độ phân giải màn; "chút pixel" ở viền cứng và bóng đặc lệch xuống (`text-shadow` blur 0, độ lệch nguyên px thiết bị, biến `--tv*` do `gui-co.js` đặt), cả chữ trong GUI lẫn chữ đè lên cảnh (tên trên đầu `.ten-nv`, chữ bay `.chu-bay`, nhãn NPC `.vien-chu`).
- Nhãn đặt bằng transform (tên trên đầu, bóng nói, thanh kéo, nhãn NPC) nằm trên lớp riêng, nên `canh.datNhanMan` làm tròn vị trí về px thiết bị; nếu không, trình duyệt nội suy chữ thành mờ mỗi khi vị trí lẻ.
- Cỡ chữ nhỏ nhất trong CSS là 12 px thiết kế (thẻ cá trong game 10,5 px, trên điện thoại 11 px): máy tính như bản cũ (9,6 px CSS ở 1568x712, k = 0,8), điện thoại khoảng 11 đến 13 px CSS.

## 5. Đổi đơn vị (1 ô bằng khoảng 1,7417 px thế giới cũ)

| Số đo cũ (px thế giới) | Trên map lưới ô (ô) |
| --- | --- |
| Tốc độ đi 220 px/giây | 126 ô/giây (`TOC_DO_O`); nhịp bước của rig bằng 0,75 lần nhịp khớp tốc độ (bước dài hơn, người dùng duyệt ở bản thử 8 hướng), nên chân hơi trượt nhẹ; cưỡi xe nhân `tocDo` của xe |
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
  Thẻ cá (`.the-ca` trong `gui-man.css`) là lưới 3 hàng (tiêu đề, khung con vật, khối chữ) nên chip bậc, cỡ xuống dòng cũng không đè con vật; điện thoại thu thẻ còn 296x368 và giấu tiền tố "THẺ CÁ ·" của nhãn.
  Chữ bay trên đầu (`chuHud` trong `choi.js`) gặp chữ `.chu-bay` đang hiện thì xếp xuống dưới, không chồng lên nhau.
- Qua map: đi vào cổng ở mép map, đứng 0,35 giây; bản đồ (M) có "Đi nhanh tới" cho map đã tới, hồi 30 giây. Mỗi lần đổi map (cổng, đi nhanh, vào lại game với map đã lưu) có màn xe buýt (mục "Màn xe buýt" dưới đây).
- Bấm NPC nào cũng được: nhân vật đi tới đứng chéo trước mặt, mở hộp nói chuyện (tên, vai, một câu đổi theo ngày, "Nói tiếp"); NPC bán hàng có nút "Xem hàng" mở cửa hàng của riêng NPC đó, chỉ các thẻ NPC bán (`cho.nhom` trong `npc/du-lieu.json`).
- Nút "Chợ cá" (H) đi tới NPC trong map thu mua cá (hoặc NPC bán đúng thẻ cần mở, như "Ra chợ mua mồi" trong giỏ); map không có ai bán thì báo mở Bản đồ.
- Ông Ba (Bến Cây Gạo) bán đủ 4 thẻ (bán cá, mồi, cần, trang phục). Phố Cầu Son mỗi NPC một tiệm: anh Tuấn (cần, mồi trừ bánh mì), cô Mai (trang phục), cô Ba (mồi bánh mì), bà Sáu (thu mua cá), bé Na (thú cưng), chị Hai (xe); chú Bảy, ông Tư, bác tài chỉ nói chuyện. Người mới có 200 xu, nón lá, hai kiểu tóc và bộ ba lỗ trắng; Cần Tre và 20 giun do Ông Ba tặng ở bước đầu chuỗi người mới, chưa có cần thì bấm câu chỉ báo "Chưa có cần câu, ra gặp Ông Ba".
- Có hơi người: người câu giả thỉnh thoảng câu được cá (chữ bay; bảng tin chỉ báo cá từ Hiếm trở lên) nhưng không bao giờ chat; mỗi người chơi thật cùng map thay một người câu giả; loa phường chỉ đọc tin mới (mục HUD dưới đây).

### Phố Cầu Son trong game

- Map thứ hai (`map/pho-cau-son/`, ảnh đã duyệt 1659x948 ô giữ nguyên pixel, `map/README.md` mục 14): đi cổng tre mép phải Bến Cây Gạo (chữ "Phố Cầu Son") tới trạm xe buýt mép trái phố (chữ "Xe buýt") qua màn xe buýt, về cũng vậy; đã tới thì đi nhanh bằng Bản đồ (xuất hiện ở spawn quảng trường).
- Bản đồ có 3 thẻ (`VUNG` của `gui-man.js`): Bến Cây Gạo, Phố Cầu Son, Đồi Thông Thác Bạc; cổng "Xe khách" ở bến xe mép phải phố lên Đồi Thông (mục dưới). Cầu Phố mép dưới chặn rào "đang sửa" (vùng đi được dừng trước rào), không phải cổng.
- Cá theo `nuoc[].loai` của chỗ phao rơi (`tai-lieu/thiet-ke/thiet-ke-game.md` mục 1.2): `ho` (Hồ Son: Cá Chép, Trắm Cỏ, Sặc Rằn, Rô Phi Công, Diêu Hồng, Dép Tổ Ong, Heo Đất), `quanh-dao` (nước cách đảo tháp, Cầu Son không quá 40 ô: Cá Hường, Rùa Tai Đỏ, Cá Koi, Cá Chép Hóa Rồng, cùng Trắm Cỏ, Heo Đất), `dai-phun` (Cá Vàng Mắt Lồi, Đồng Xu Ước Nguyện, Vé Số Trật, cùng Sặc Rằn), `song` (gần bờ kè: Cá Lau Kiếng, Cá Tra, Bánh Xe Đạp, Nón Bảo Hiểm, Điện Thoại Cục Gạch Vàng), `song-sau` (xa bờ, quanh Cầu Phố, bến tàu: Cá Lăng, Cá Hô, cùng Cá Lau Kiếng, Bánh Xe Đạp); loại nước nào cũng có cá Thường và rác.
  Muốn câu quanh đảo thì đứng trên Cầu Son hay đảo, quăng gần; đài phun câu từ sân đá ngay dưới thành bồn.
- Sổ cá và hồ sơ chỉ đếm, chỉ có tab của map đang mở (`VUNG_MO`, `LOAI_MO`: 11 + 21 + 10 = 42 loài); loài của Ao Làng, Bờ Sông vẫn trong `LOAI` (cá cũ trong giỏ vẫn bán được) nhưng không ra ở đâu.
- 9 NPC (`npc/du-lieu.json`) đứng theo mục `npc` của JSON map, bấm vào là nói chuyện, NPC bán hàng có "Xem hàng" (mục trên); `viec` chưa có tư thế nên đứng yên như Bến Cây Gạo. Phím H ở phố ra bà Sáu (thu mua).
- Thuyền đạp vịt, tàu buýt sông, đài phun là hình tĩnh trong ảnh đã duyệt (`conVat` rỗng, không còn lịch tàu 10 phút của bản phố cũ). Vật cao vẽ sẵn trong ảnh có lớp che theo y (`vat`, mờ khi người đi sau): tháp, xe bánh mì, 5 cây liễu, 2 cây trong bồn, xe khách và 21 cột đèn (`map/README.md` mục 14.2).
- Loa phường có tin riêng của phố (`TIN_CO_DINH` map `pho-cau-son`); tin "Cá Chép giá gấp đôi" theo map của Cá Chép nên giờ đọc ở phố. Danh hiệu liên quan map (mục Danh hiệu): Tay Câu Phố Hồ (mở hết cá Thường, Khá ở phố), Chúa Hồ Son (mở hết cá ở Hồ Son), Dân Khắp Xóm (tới mọi map đang mở), Khắc Tinh Cá Chép, Người Gọi Rồng (Cá Chép Hóa Rồng), Vua Hồ Son (thắng Thi câu Hồ Son).

### Đồi Thông Thác Bạc trong game

- Map thứ ba (`map/doi-thong-thac-bac/`, 1280x1536 ô, map dọc nên camera cuộn cả lên xuống, `map/README.md` mục 15): đi cổng "Xe khách" ở bến xe mép phải Phố Cầu Son qua màn xe buýt ("Đang tới Đồi Thông Thác Bạc..."), xuống ở trạm xe khách mép phải đồi (1180, 660) quay trái; đi vào biển xe khách mép phải đồi thì về bến xe của phố (1568, 531) quay trái.
  Đã tới thì đi nhanh bằng Bản đồ (xuất hiện ở spawn (1180, 690) cạnh trạm xe khách).
- Thẻ Bản đồ có 2 trường mới của `VUNG`: `cap` (cấp gợi ý, lớn hơn 1 thì có chip "Gợi ý Cấp N") và `canHop` (id cần hợp, chip "Hợp <tên cần>"); Đồi Thông `cap: 5`, `canHop: 'can-may'` (`thiet-ke-game.md` mục 1.1), đặc sản Cá Hồi Vân. Chỉ là gợi ý, không khoá đi lại.
- Cá theo `nuoc[].loai` của chỗ phao rơi (`thiet-ke-game.md` mục 1.3): `vuc-thac` (vực dưới Thác Bạc: Cá Hồi Vân, Cá Tầm, Thần Thác Bạc chỉ trong giờ sự kiện, cùng Cá Bống Suối, Cá Mương, Bình Nước Quân Dụng Móp), `suoi` (suối đá, đá kê, cầu treo: Cá Bống Suối, Cua Đá, Cá Mương, Bình Nước Quân Dụng Móp), `ho-thong` (hồ thông: Cá Trắm Đen, Cá Chình Hoa, Cá Mương, Dép Tông Lạc Trại), `be-ca` (quanh sàn bè cá và 2 lồng lưới: Cá Tầm, Cá Trắm Đen, Cá Chình Hoa, Cá Mương, Dép Tông Lạc Trại); loại nước nào cũng có cá Thường và rác.
  Đứng trên đá kê, cầu treo câu được nước `suoi`; cầu gỗ chữ T câu `ho-thong`, sàn bè câu `be-ca`.
- Sự kiện Cá hồi vượt thác (`choi-chung/du-lieu.json`, mỗi 12 phút, dài 2 phút, báo trước 1 phút): trong giờ Cá Hồi Vân ra gấp 3 ở `vuc-thac`, Thần Thác Bạc (Huyền Thoại, `suKien.chi`) chỉ ra trong giờ; ngoài giờ `locLoai` bỏ hẳn Thần Thác Bạc. Mồi dâu của cô Hoa cộng thêm cho cá hồi vân, cá tầm (mục Việc của NPC Đồi Thông).
  Trong giờ, 3 con cá hồi vân (`caNhay` của sự kiện: loài, số con; `vat`: Thác Bạc) lần lượt bật lên ở chân thác theo đường parabol cao một hai thân cá rồi rơi lại, có gợn nước lúc lên và lúc rơi (`su-kien.js`); cá là ảnh trong cảnh mềm như cá giơ tay, chỗ và cỡ nhảy tính theo khung, neo của vật thác; ngoài giờ hay ở map khác thì ẩn, rời map thì huỷ.
- 6 NPC (`npc/du-lieu.json`) đứng theo mục `npc` của JSON map, bấm vào là nói chuyện: chị Thảo (ảnh check-in ở khung trái tim bên vực), bác Lâm (đổi rác ở trạm kiểm lâm), cô Hoa (bán mồi dâu, "Xem hàng"), anh Kiệt (khu cắm trại), chú Ba (bãi ngựa), bác tài xe khách (trạm xe khách, thu mua cá).
  Bác tài gom cá chở về chợ phố (thẻ Bán cá, giá chợ như Ông Ba, bà Sáu) nên phím H ở đồi ra bác tài; bác đứng lùi khỏi vùng cổng xe khách (1180, 612) để chỗ người chơi đứng chéo trước mặt bác không nằm trong cổng (trước đây bấm bác hay H là bị xe chở về phố).
- Vật động (`fps` của `vat.json`): Thác Bạc, dải bọt, sương chân thác, lửa trại và khói; con vật (`conVat`): 2 ngựa trong bãi, sóc dưới rừng thông, 4 bướm, 3 chuồn chuồn.
  Điểm đến của người câu giả (`DIEM_DEN` của `choi.js`) có thêm khung check-in, nhà kính, nhà cô Hoa, trạm cắm trại, trạm kiểm lâm, ghế khúc gỗ bên lửa trại, biển xe khách.
- Loa phường có 4 tin riêng của đồi (`TIN_CO_DINH` map `doi-thong-thac-bac`: cá hồi vân ở vực, cá tầm ở cầu gỗ và bè, câu trên đá kê, cầu treo, giữ rừng sạch); tin xe khách ở phố báo xe đã chạy.
- Âm thanh: thác ầm ở xa, gió reo qua thông, chim rừng thưa; nhạc nền chậm hơn (62 nhịp mỗi phút), giọng thấp hơn (La), câu nhạc dài và thưa (mục Âm thanh).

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
Điện thoại: bảng nằm cố định cạnh nút Câu (mục Người mới, cá tập).
Hàng "Dây": vệt lực căng (xanh khi ổn, vàng khi chùng, đỏ từ 70% sức chịu), vùng chùng tối màu nước ở đầu trái, vùng nguy đỏ thẫm ở cuối (tới mép phải là đứt); hàng "Cá": vệt vàng tiến độ.
Lời nhắc theo một luật lực dây, không đổi chỉ vì cá giãy: căng từ 70% (dây không chùng) là "Nhả tay" (lý do "Dây căng"), còn lại "Giữ chắc" kèm lý do "Dây chùng", "Cá giãy · dây còn xanh" hoặc "Cuộn cá vào"; lý do chỉ hiện trên điện thoại.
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

Đo ở Bến Cây Gạo với Cần Tre, mồi giun, 20.000 lần chọn: sông 17% rác, 62% Thường, 21% Khá; ruộng 17% rác, 55% Thường, 21% Khá, 7% Hiếm; mương 17% rác, 76% Thường, 7% Hiếm.

Kinh tế (giá gốc ở `sinh-vat/du-lieu.json`, giá bán theo cỡ 70% tới 130% giá gốc): mọi rác thường 1 tới 8 xu, rẻ hơn cá Thường rẻ nhất (Nòng Nọc 14 xu, bán ít nhất 10 xu); rác hiếm Heo Đất 300, Điện Thoại Cục Gạch Vàng 400 (bản trước 600, 800: quanh đảo chỉ có Heo Đất là rác nên ra Heo Đất 17% mỗi lần câu).
Bến Cây Gạo: rác Lon Móp 5, Bịch Trà Đá 3; Thường Lòng Tong 18, Nòng Nọc 14, Ốc Bươu Vàng 18, Bảy Màu 16, Lìm Kìm 30; Khá Ếch Ca Sĩ 120, Mè Vinh 140; Hiếm Lia Thia 300, Cà Cuống 350.
Mô phỏng người chơi giỏi (phản xạ 0,3 giây, 60% quăng đẹp, `luat-cau.js` chạy 6.000 vòng mỗi ô, trừ tiền mồi, chưa tính đường đi bán):

| Chỗ câu (Cần Tre) | Giun: xu mỗi phút, phút tới Cần Máy | Cám: xu mỗi phút, phút tới Cần Máy |
| --- | --- | --- |
| Sông | 181, 27 | 187, 26 |
| Ruộng | 233, 21 | 230, 21 |
| Mương | 141, 34 | 94, 51 |

Chạy thật trong trình duyệt (máy tính, bot giữ nhả theo bảng kéo, phản xạ 0,25 giây, 10 vòng ở sông với giun): 553 xu trong 150 giây (khoảng 220 xu mỗi phút), mỗi vòng 13 tới 18 giây kể cả khoảng 0,5 giây trễ của công cụ đo.
Người chơi giỏi thật chậm hơn bot một chút nên câu ở Bến Cây Gạo khoảng 25 tới 30 phút có Cần Máy (5.000 xu); bản cũ khoảng 160 xu mỗi phút mà không cần kỹ năng.

Phố Cầu Son (sau khi mỗi loại nước có cá Thường và rác, giá cá Phố hạ để chỉ nhanh hơn Bến Cây Gạo một chút): Thường Cá Sặc Rằn 35, Cá Trắm Cỏ 30, Cá Lau Kiếng 25; Khá Cá Chép 110 (chợ thu gấp đôi theo tin loa), Cá Diêu Hồng 115, Cá Hường 85, Cá Vàng Mắt Lồi 125, Cá Tra 150, Cá Lăng 140; Hiếm Cá Rô Phi Công 300, Rùa Tai Đỏ 280; Quý Cá Koi 800, Cá Hô 1.500; Huyền Thoại Cá Chép Hóa Rồng 4.000.
Cùng mô phỏng (giun, 8.000 vòng mỗi ô, Cá Chép tính giá gấp đôi):

| Chỗ câu Phố Cầu Son | Cần Tre: xu mỗi phút, phút tới Cần Máy | Cần Máy: xu mỗi phút, phút tới Cần Nam Châm (12.000) |
| --- | --- | --- |
| Hồ | 310, 16 | 341, 35 |
| Sông | 215, 22 | 237, 51 |
| Quanh đảo | 300, 16 | 421, 29 |
| Đài phun | 191, 25 | 203, 59 |
| Sông sâu | 263, 18 | 304, 39 |

Bến Cây Gạo cùng lúc đo: sông 182, ruộng 233, mương 143 xu mỗi phút (Cần Máy sau 26, 21, 33 phút).
Nên người mới câu ở Bến Cây Gạo rồi sang Phố có Cần Máy sau khoảng 15 tới 25 phút; cần kế tiếp (Cần Nam Châm 12.000 xu, Cấp 10) mất thêm khoảng 30 tới 60 phút với Cần Máy, nâng Cần Máy +2 chỉ 1.500 xu và 5 vảy cá.
Tép sống ở sông, đài phun lời rất ít (50 tới 90 xu mỗi phút) vì ở đó không có cá Hiếm: tép là mồi săn cá Hiếm ở hồ, quanh đảo.

Đồi Thông Thác Bạc (ghép map thứ ba; trước khi chỉnh, vực thác chỉ có cá Hiếm, Quý nên Cần Tre ra 98% Cá Hồi Vân, 1.203 xu mỗi phút): mỗi loại nước có cá Thường và rác (Cá Mương ở cả 4 loại nước, Cá Bống Suối và Bình Nước Quân Dụng Móp thêm ở vực thác), giá hạ để chỉ nhanh hơn Phố Cầu Son một chút.
Giá: rác Bình Nước Quân Dụng Móp 6, Dép Tông Lạc Trại 3; Thường Cá Bống Suối 25, Cá Mương 30, Cua Đá 45; Khá Cá Trắm Đen 170 (trước 240); Hiếm Cá Hồi Vân 380 (trước 460), Cá Chình Hoa 380 (trước 480); Quý Cá Tầm 1.500 (trước 2.200); Huyền Thoại Thần Thác Bạc 9.500.
Cùng mô phỏng (giun, phản xạ 0,3 giây, 60% quăng đẹp, trừ tiền mồi):

| Chỗ câu Đồi Thông | Cần Tre: xu mỗi phút, phút tới Cần Máy | Cần Máy: xu mỗi phút, phút tới Cần Nam Châm (12.000) |
| --- | --- | --- |
| Vực thác | 356, 14 | 346, 35 |
| Suối | 108, 46 | 116, 103 |
| Hồ thông | 322, 16 | 322, 37 |
| Bè cá | 449, 11 | 493, 24 |
| Vực thác trong giờ Cá hồi vượt thác | 411 | 563 |

Phố Cầu Son cùng lúc đo: hồ 294 và 300, quanh đảo 349 và 441, sông 213 và 223 xu mỗi phút (Cần Tre và Cần Máy); Bến Cây Gạo sông 193, ruộng 248.
Suối chỉ có cá Thường và rác (chỗ câu nhẹ cho người mới lên đồi); Cá Mương (Thường, 30 xu) chiếm khoảng nửa số cá ở hồ thông và bè cá.
Mồi dâu (60 xu, chỉ cô Hoa bán) lỗ ở suối (-172 xu mỗi phút), lời ở hồ thông (171) và bè cá (407): dâu là mồi săn cá tầm, cá hồi vân; tép sống ở suối cũng lỗ (-59).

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
- Dây, phao của người chơi khác cùng map vẽ qua `themDayPhao` (chơi nhiều người).

Người câu giả và NPC câu chạy vòng giản lược (`capNhatNguoi`): chờ 20 tới 60 giây, phao chìm, kéo 1,6 giây, giơ cá; 15% sổng (chữ "Sổng rồi!" khi đang thấy); loài chọn như người chơi dùng Cần Tre, mồi giun.
Kinh tế, giá đồ là số đề xuất; chỉnh theo mô phỏng trên và số đo khi có người chơi thật.

### Màn xe buýt khi chuyển map

- Mọi lần đổi map (cổng, đi nhanh, vào lại game ở map đã lưu) đi qua `canh.batDauChuyen(den)`: lớp `#phu` hiện dần 0,3 giây, phủ kín ít nhất 1,5 giây (`THOI_XE`) và tới khi map đích nạp xong, rồi sáng dần 0,3 giây; lần nạp đầu (vào game, F5: `tuDau`) không giữ 1,5 giây, nạp xong là sáng.
- Lúc phủ kín: bỏ map cũ (sprite, nhãn, ảnh nền và ảnh vật của map lưới ô qua `Assets.unload`, xoá khỏi bộ nhớ đệm map) rồi mới nạp map đích, nên không giữ hai map cùng lúc; nạp lỗi thì về lại map cũ (hoặc Bến Cây Gạo).
- Máy tính vẫn tải ngầm map đích khi tới gần cổng; màn cảm ứng (`pointer: coarse`) thì không, để điện thoại chỉ giữ một map.
- Người mới (chưa lưu) qua màn tải rồi cổng vào; người chơi cũ vào thẳng map đã lưu bằng màn xe buýt.
- Nội dung (`choi.js` `xeBuyt`, móc `khiChuyen`): ảnh và số đo ở `gui/anh/chuyen-map/chuyen-map.json` (`DUONG.chuyenMap`). Nền pixel: lớp xa trên lớp gần lặp ngang, trôi sang trái mỗi bước đúng 1 pixel nghệ thuật, phóng nguyên lần n px thiết bị mỗi ô (như pixel thế giới ở góc nhìn Vừa, nhỏ lại nếu cảnh cao quá 60% màn hoặc xe rộng quá 95% màn). Xe buýt là diễn viên mềm: thân ảnh độ phân giải cao (`tiLeAnh`) nhún ở khung 2, 4, hai bánh (ảnh riêng) quay tại tâm theo chiều kim đồng hồ, góc bằng quãng đường mặt đường trôi chia bán kính.
- Trên cảnh là "Đang tới <tên map>..." (`tx-lon`), dưới là một mẹo (`meo` của `gui/du-lieu.json`) hoặc tên vài loài của map đích đã mở trong sổ cá (khung `k-toi`); chữ zoom theo cỡ GUI, đặt trong vùng an toàn.

### Màn tải và cổng vào

- Màn tải (`#dang-tai` trong `index.html`, `man-tai.js`, kiểu ở `choi.css`): hiện từ lúc HTML tải tới khi game sẵn sàng hiện màn đầu.
  Nền là ảnh pixel 512x288 ô (16:9) bắt lưới từ ảnh GPT làng ven sông lúc hoàng hôn có khe nứt thủy cung giữa sông (`gui/anh/man-tai/nen.png`, PNG bảng màu khoảng 105 KB, `<link rel="preload">`), CSS vẽ ngay bằng `cover`, rồi `man-tai.js` đặt đúng n px thiết bị mỗi ô (n nguyên nhỏ nhất phủ kín màn, canh giữa), lớp tối nhẹ 20%.
  Người mới: `xongManTai({ giuNen: true })` chuyển lớp nền ra ngay trước `#gui` (trên canvas cảnh, dưới GUI) làm nền màn chào (lớp tối 50% của `.lop-hop-thoai.chao` tắt khi có `.nen-chao`), `vaoGame` gọi `boNenChao()` mờ dần rồi gỡ; người chơi cũ vào thẳng nên nền gỡ cùng màn tải. Số đo ở `manTai` của `gui/du-lieu.json` (`gui/cong-cu/dung_man_tai.py`).
  Logo ảnh `gui/anh/man-tai/logo.png` (215x113 ô): mỗi ô round(2,5 x k x DPR) px thiết bị, khung thấp (`gon`) round(1 x k x DPR); màn chào dùng cùng ảnh qua `data-k="1.6" data-k-gon="0.7"` (`khopPixel` của `choi.js`). Dòng phụ "câu cá chill, đôi khi dính... Thủy Cung", thanh tải `.thanh` vàng, mẹo khung `k-toi` nằm trong `#noi-tai`, zoom như `#gui` (`gui-co.js` đặt cùng k, lớp `dien-thoai`, `gon`, viền chữ `--tv*`), cách mép theo vùng an toàn.
- Thời gian vào game (đo 2026-10-05, máy làm game đang chạy thêm vài trình duyệt khác, F5 có cache, người chơi cũ, `?mang=0`): trước 7,5-8,3 giây, sau 4,6-5,9 giây; máy rảnh: có cache khoảng 1,6-2,9 giây, không cache 4-4,6 giây (Chrome thật).
  Nguyên nhân chậm là CPU: lúc tải có khoảng 250 tài nguyên (73 ảnh cá trong cảnh 3,2 MB, khoảng 80 ảnh nhân vật pixel), trường khoảng cách tới nước của map (`truongKhoangCach`, từ quét 8SSEDT dùng `hypot` khoảng 300 ms sang thuật toán Felzenszwalb khoảng 45 ms trên Bến Cây Gạo), màn xe buýt giữ thêm 1,5 giây (đã bỏ ở lần nạp đầu), CSS `@import` Google Fonts chặn script (đã chuyển font về `gui/font/`); máy bận (giả lập CPU chậm 6 lần) thì trước đây tới 28-32 giây.
- Tiến độ thật: `man-tai.js` nạp trước `choi.js` nên bọc được `fetch` (JSON, ảnh Pixi, rig: số đã xong), cộng tài nguyên khác khi xong (script, css, ảnh qua `PerformanceObserver`); chia cho số lớn hơn của số đã bắt đầu và tổng lần mở trước (`localStorage` `xom-cau:man-tai:tong`, lần đầu 300, đo được khoảng 250-300; trước là 1000 nên lần đầu thanh đứng quanh 15-25% rồi nhảy); thanh chỉ tiến, dừng ở 99% tới khi `xongManTai()` (đầy, mờ dần 0,3 giây, gỡ, trả `fetch` gốc).
- Cổng vào là màn `chao` (`gui-man.js` `veChao`, tham `buoc`), không đóng bằng Esc hay bấm nền, nút nhỏ "Toàn màn hình" ở góc trên phải (ẩn khi đang toàn màn hình hoặc không có Fullscreen API):
  1. `dang-nhap` (ruy băng "Vào xóm câu"): cột trái đứng trước là lối chính, "Vào xóm câu một mẻ nha!" và nút cam to "Chơi ngay", dưới là chip "Đăng ký tài khoản"; cột phải là ô tên đăng nhập, mật khẩu, nút giấy Đăng nhập (lựa chọn phụ, đủ chức năng). Enter trong ô nhập bấm Đăng nhập.
  2. `dang-ky`: tên, mật khẩu, nhập lại (điện thoại xếp hai ô mật khẩu một hàng), nút Đăng ký, nút Quay lại (giữ tên đã gõ).
  3. `nhan-vat`: tên nhân vật, Nam/Nữ, "Vào xóm câu"; chân hộp ghi đã đăng nhập tài khoản nào, hoặc nhắc khách đăng ký sau trong Cài đặt kèm chip "Quay lại đăng nhập".
  Lỗi (sai mật khẩu, tên không hợp lệ, hai lần mật khẩu khác nhau, máy chủ bận) hiện dòng đỏ ngay trong khung, chữ từ `LOI` của `tai-khoan.js`.
- Chọn bước đầu (`choi.js`, cuối phần vào map): có bản lưu với tên thì vào thẳng map (màn xe buýt) như cũ; không thì `dang-nhap` khi có lưu mây và chưa đăng nhập tài khoản (`taiKhoan.coCong()`), còn lại (đã đăng nhập tài khoản chưa có nhân vật, `?mang=0`) là `nhan-vat`.
  `taiKhoan` dựng ngay sau lưu mây (`luuMay.duLieu`), không chờ chơi chung.
- Đăng nhập: `luuMay.truocDoiTaiKhoan`, `dangNhap`, `luuMay.sauDangNhap` rồi tải lại trang để mọi module dựng theo bản lưu của tài khoản; tài khoản có nhân vật thì vào thẳng map (báo "Đã đăng nhập <tên>, chơi tiếp thôi!"), chưa có thì tới `nhan-vat`.
  Đăng ký: phiên khách thành tài khoản (giữ UID) rồi sang `nhan-vat` không tải lại; bản lưu đẩy lên máy chủ ở nhịp đầu sau khi vào game. Chơi ngay: sang `nhan-vat`, phiên khách tạo khi vào game.
  Đăng xuất trong Cài đặt xoá bản trên máy rồi tải lại nên về trang đăng nhập.
- Link mời: dòng "<tên> mời bạn câu ở <map>" hiện trên cả ba bước; tham số giữ qua lần tải lại sau đăng nhập nên vào đúng map.

### Người mới và việc ngày (`nhiem-vu.js`, dữ liệu `nhiemVu` trong `npc/du-lieu.json`)

- Chuỗi người mới với Ông Ba, làm lần lượt: chào Ông Ba (nhận Cần Tre và 20 giun), câu 3 con ở bến đá trước cây gạo (+20 xu), bán cá cho Ông Ba (+30 xu), mua mồi (+10 giun), mở Sổ cá (+50 xu, +20 kinh nghiệm).
  Đây là vòng hướng dẫn ở `tai-lieu/thiet-ke/thiet-ke-game.md` mục 3, đổi bước "sang Ao Làng bán cho Bà Năm" thành bán ngay cho Ông Ba vì Ông Ba đã thu mua cá.
- Bước nói chuyện xong bằng nút trong hộp nói chuyện của NPC ("Cảm ơn Ông"); các bước khác tự xong khi có sự kiện (câu được, bán, mua mồi, mở màn), cộng thưởng ngay, hiện chữ "Xong: ..." và lời NPC (bóng nói trên đầu NPC và bảng tin).
  Trong hộp thoại, nút cần bấm của bước (Xem hàng, Bán hết, thẻ Mồi câu, Mua 10) nhấp nháy viền vàng (`.goi-bam`).
- Mũi tên pixel chỉ đích của bước (`choi.js` `veMuiTen`, ảnh `gui/anh/khung/mui-ten-<hướng>.png`): đích trong màn thì chỉ xuống trên đầu đích (trên nhãn tên NPC); ngoài màn thì nằm ở mép màn (dải giữa, chừa HUD và tai thỏ) chỉ 8 hướng về phía đích; đích là nút HUD (Sổ cá, nút Túi trên điện thoại, nút câu khi đã đứng gần nước, chip bản đồ khi đích ở map khác) thì nằm cạnh nút và nút nhấp nháy viền; đang mở hộp thoại hay đang câu thì ẩn.
  Đích "ra nước câu" (bước "Câu 3 con", `diem` là bậc trên bến đá) chỉ vào chỗ đứng câu được gần điểm đó nhất (`canh.diemDungCau`, tính một lần mỗi map: Bến Cây Gạo (805, 610) thành (807, 633), bậc dưới bến đá, cách mép nước 26 ô); tới đó là nút câu sáng và quăng được.
- Cá tập: con đầu của bước "Câu 3 con" là loài và độ khó ghi ở `caTap` của bước (`{ loai, keo }`, Cá Lòng Tong kéo hiền), `choi.js` `chonCa` và `doKho` dùng nó khi bước còn `dem` 0; hai con sau là cá thường của chỗ đó.
  Một luật kéo duy nhất cho mọi cá (`gui-cau.js` `veBang`): dây từ 0,7 trở lên là đỏ, lời "Nhả tay / Dây căng"; dưới đó "Giữ chắc" kèm lý do ("Cuộn cá vào", "Cá giãy · dây còn xanh", "Dây chùng"); mẹo của bước và gợi ý dưới trái nói đúng luật này.
  Điện thoại: lúc lấy đà, chờ, cắn câu có khung tin `.tin-cau` ngay cạnh nút Câu ("Thả ở vạch vàng", "Chờ phao chìm", "Giật ngay!", có chữ "Cá tập" khi là cá tập); bảng kéo cũng nằm cố định ở đó thay vì trên đầu; nút mồi bên dưới ẩn trong lúc đó.
- Bước hướng dẫn chỉ vào nút HUD (Sổ cá trong Túi) thì không hiện gợi ý "Chạm Nói..." dù đứng cạnh NPC, để lời dưới chân không cãi mũi tên.
- Người câu giả không đứng câu và không chọn điểm đến ở bến đá, quanh Ông Ba và chỗ xuất hiện (mục 1, `?nguoi`), nên người mới tới bến đá không thấy một đám người đứng sẵn.
- NPC đang có việc cho mình có chấm "!" cạnh tên; khung theo dõi dưới chip map hiện bước đang làm và tiến độ, bấm mở bảng Việc (N); bảng Việc có "Bỏ qua hướng dẫn": vẫn nhận cần và mồi của các bước còn lại, bỏ xu và kinh nghiệm.
- Việc ngày tính từ lúc tạo nhân vật: cá câu, xu bán trong vòng hướng dẫn cũng cộng vào 3 việc của ngày (chỉ chưa báo "xong" khi đang hướng dẫn); bốc việc mỗi ngày như cũ, ưu tiên mỗi việc một NPC, ai cũng ra cùng 3 việc trong một ngày (gieo theo ngày); xong việc thì báo ở bảng tin, chấm đỏ trên nút Việc, Túi và khung theo dõi, bấm "Nhận" trong bảng Việc để lấy thưởng.
- Buổi câu đầu (sau hướng dẫn, `loai: "buoiDau"` trong `nhiemVu`): chuỗi 3 việc ngắn tự nhận thưởng (Mẻ cá ra trò 8 con, Tiền áo mới bán 300 xu, Tay câu quen việc 10 con), đứng đầu bảng Việc và trong khung theo dõi ("Mục tiêu tiếp · quà chắc tay"); `S.buoiDau = { buoc, dem }`, `NV.buocBuoiDau()`.
- Mục tiêu tiếp: đầu bảng Việc là món rẻ kế tiếp chưa có (danh sách `nguoiMoi.mucTieu` trong `vat-pham/du-lieu.json`: cần, đồ mặc), giá, thanh xu tới giá và nút "Ra chợ" mở đúng thẻ hàng; giá lấy từ dữ liệu của món, không chép trong code.
- Việc ngày đổi lúc 5 giờ sáng giờ Việt Nam (UTC+7), không theo múi giờ của máy: đặt lại lúc 0 giờ thì người chơi khuya mất việc giữa chừng, còn 0 giờ UTC như Play Together là 7 giờ sáng ở Việt Nam (`tai-lieu/tham-khao/game-cau-ca/bao-cao.md` mục 0.2 và 8); qua giờ đổi thì loa đọc "3 việc mới".
- Sự kiện đếm việc: `cauDuoc` (từ `khiDuoc`, kèm loài, bậc, loại nước, map, kỷ lục, lần đầu), `buoc` (bước `keo` của móc đổi bước `ngheCau`, tức giật trúng), `ban` (bán ở chợ: NPC, số món, xu), `muaMoi`, `moMan`.
- Bản lưu có từ trước khi có chuỗi người mới (không có khoá `nguoiMoi`) thì coi như đã xong chuỗi.

### Danh hiệu (`danh-hieu.js`, dữ liệu `danhHieu` trong `vat-pham/du-lieu.json`)

- 13 danh hiệu, định dạng và các `loai` điều kiện ở `vat-pham/README.md`: vào xóm, mở hết loài theo map, loại nước, bậc (Trùm Bến Cây Gạo, Lão Nông Ruộng Lúa, Chúa Hồ Son, Tay Câu Phố Hồ, Người Gọi Rồng), tới mọi map, số con câu được (Thánh Câu Rác, Khắc Tinh Cá Chép), xu trong túi, thắng Thi câu Hồ Son, câu trong lúc map có sự kiện (Dân Chơi Lễ Hội), câu khi trong phòng có người chơi thật khác (Bạn Câu Chí Cốt).
- `capNhatHud` gọi `DH.xet()` sau mỗi thay đổi trạng thái (câu, bán, nhận thưởng), `choi.js` gọi thêm khi tới map; chỉ xét sau khi vào game (`DH.batDau()` trong `vaoGame`).
  Mỗi lần câu được, `choi.js` báo `DH.demCau({ suKien, cungBan })` trước `khiCauDuoc`: `suKien` là map đang đứng có sự kiện đang diễn ra (`suKien.trangThai(id).dang` của `su-kien.js`), `cungBan` là `choiChung.soNguoiThat() > 0`.
- Đạt một danh hiệu: ghi vào `S.danhHieuCo` (giữ mãi, kể cả khi tiêu bớt xu), cộng thưởng nhỏ bằng `nhanThuong` (xu, kinh nghiệm, mồi, vảy cá), chữ "Danh hiệu mới: ... · thưởng" giữa màn, dòng ở bảng tin chỉ chỗ đeo, tiếng như được cá Quý.
- Hồ sơ, thẻ Danh hiệu: đầu thẻ ghi "Đã có x/13"; danh hiệu chưa có hiện thanh tiến độ (số đếm, xu có dấu chấm nghìn, `an: true` thì "???") và thưởng khi đạt; danh hiệu đã có bấm để đeo (khung vàng, chip "Đang đeo"); danh hiệu đang đeo hiện dưới tên ở HUD, trên đầu và gửi cho người cùng map.
- Bản lưu cũ đang đeo một danh hiệu thì coi như đã có danh hiệu đó (không thưởng lại); danh hiệu đã đạt theo trạng thái cũ được xét và thưởng ở lần vào game đầu tiên.
- Người câu giả không đeo danh hiệu (nhãn mờ như NPC, mục HUD), nên chỉ người chơi thật có danh hiệu dưới tên.

### Khoe và link mời (`the-share.js`, `qr.js`, `choi-chung.js`)

- Nút Khoe (màn kết quả, giỏ cá, sổ cá; tin loa có `khoe`: tin cố định điện giật và tin câu được cá Huyền Thoại trở lên) mở màn Khoe: thẻ cá hoặc thẻ tin loa phường, xem trước đúng ảnh sẽ xuất; chị Thảo chụp ảnh thì màn Khoe có thêm thẻ "Ảnh check-in".
- Thẻ vẽ bằng Canvas2D ở toạ độ thiết kế 360x450, xuất gấp 3 (1080x1350 PNG) kiểu bản mới (AGENTS.md mục 8): thẻ cá có tia sáng theo màu bậc, tên, chip bậc, cỡ, nơi, câu meme; thẻ loa có dải LOA PHƯỜNG, tin, cảnh (người câu bị điện giật, hoặc ảnh cá vừa câu) và chip; thẻ check-in là ảnh lấy liền nghiêng (khung trắng, băng dính vàng) chụp cảnh quanh người chơi, câu chú thích, "<tên> check-in ở <map>", ngày; cả ba có mã QR mời (thẻ cá, thẻ loa có thêm dòng "<tên> rủ bạn câu ở <map> · Phòng N").
  Hai trang mẫu `gui/the-share/share-the-ca.html`, `share-loa-phuong.html` gọi cùng hàm vẽ nên mẫu và ảnh game xuất luôn giống nhau.
- Mã QR là link mời vào đúng phòng đang câu (`choiChung.linkMoi()`: `?phong=<map>-<số>&moi=<tên>`; ngoại tuyến thì `?phong=<map>&moi=<tên>`); mỗi ô QR là số nguyên px thật của canvas, lề trắng làm vùng yên, camera điện thoại đọc được (kiểm bằng `cv2.QRCodeDetector` trên ảnh xuất, cả ảnh chụp nghiêng, nhoè).
- Ảnh dựng sẵn khi mở màn nên nút bấm chạy ngay trong thao tác người dùng: điện thoại (màn chạm, có `navigator.canShare`) là nút "Gửi thẻ cho bạn" (`navigator.share` với tệp PNG và chữ mời kèm link); máy tính là "Tải ảnh thẻ" (tải `xom-cau-<id>.png`, chép link mời vào clipboard). Ô link mời có nút "Chép link".
- Mở link mời lần đầu (chưa có bản lưu): trang đăng nhập và bước tạo nhân vật có dòng "<tên> mời bạn câu ở <map>"; tên trong link chỉ giữ chữ, số, khoảng trắng, `_ . -`, tối đa 16 ký tự, rồi lọc từ cấm như chat (có link, số điện thoại thì bỏ tên). Người chơi cũ mở link thì vào thẳng và báo "<tên> mời bạn câu ở <map>, đang vào map chung...".
- Vào phòng xong, trong 20 giây đầu: người mời có trong phòng (so tên đã lọc) thì người được mời ra đứng cạnh, ở chỗ đi được chưa có ai, quay mặt vào nhau, báo "Tới cạnh <tên> rồi, câu chung thôi!".

### Việc của NPC Đồi Thông (`viec-npc.js`, dữ liệu `npc/du-lieu.json`, `vat-pham/du-lieu.json`)

Sáu NPC của Đồi Thông Thác Bạc (tên, vai, lời nói, bộ đồ): chị Thảo, bác Lâm, cô Hoa, anh Kiệt, chú Ba, bác tài xe khách; đứng ở Đồi Thông (mục Đồi Thông Thác Bạc trong game), thử ở map khác bằng `?npcThu=bac-lam,co-hoa,chi-thao` (mục 1).

- Cô Hoa bán mồi dâu tây (thẻ Mồi câu, `chiBan`); mồi có `rieng: true` nên chỉ cô Hoa bán, chưa có trong túi thì không hiện ở chỗ chọn mồi; tác dụng: bậc Hiếm, Quý x1,5, cá hồi vân x1,5, cá tầm x4 (`loai` của mồi, `chonCa` gắn vào `heSo` của loài như sự kiện), số đo ở `vat-pham/README.md`; icon pixel `moi-dau` cùng bộ (`gui/README.md`).
- Bác Lâm đổi rác lấy quà: nút "Đổi rác lấy quà" mở màn liệt kê rác trong giỏ (Chọn từng món, Chọn hết), bảng quà kèm phần trăm, mỗi món rác thường bốc một món quà theo trọng số (xu, mồi, 1% mồi dâu là quà hiếm), cộng bằng `nhanThuong`; rác hiếm (`hiemHon`) không đổi. Lời bác Lâm và chân hộp nhắc giữ sông suối sạch; điện thoại bỏ lời bác cho danh sách cao hết hộp.
- Chị Thảo chụp ảnh check-in: nút "Chụp ảnh check-in" chụp vùng cảnh 4:3 quanh người chơi (`choi.js` `chupCanh`: vẽ lại stage Pixi ở 2,5 px mỗi px CSS bằng `renderer.extract.canvas` có `frame`, chồng lớp mịn; không có nhãn HTML), rồi mở màn Khoe ở thẻ "Ảnh check-in" với lời chị Thảo; xuất, gửi, chép link như thẻ khác.
- Anh Kiệt (lều, ghế, đèn), chú Ba (thuê ngựa), bác tài chỉ nói chuyện; khi map vào game chỉ cần thêm 6 NPC vào mục `npc` của JSON map (chỗ đứng ở `map/README.md` mục 15.2).

### Lễ theo lịch Việt và chợ phiên cuối tuần (`lich-le.js`, `le-hoi.js`, dữ liệu `leHoi` trong `choi-chung/du-lieu.json`)

- Bốn lễ: Tết Nguyên Đán (mùng 1 tới hết mùng 3), Tết Đoan Ngọ (mùng 5 tháng 5), Trung Thu (rằm tháng 8), Tết Dương Lịch (1 tháng 1); ngày dương của 2026 tới 2030 ghi sẵn trong JSON, game không tính âm lịch; ngày lễ đổi lúc 0 giờ Việt Nam (`muiGio`, `gioDoi`), việc ngày vẫn đổi lúc 5 giờ (`nhiem-vu.js`).
- `taoLeHoi({ D, G, S, NPC, query, bayGio, daVao, khopPixel, luuNgay, khiDoiNgay })` trả `{ lich, phien, locLoai, heSoBan, noiNpc, capNhat }`; `choi.js` dựng nó trong `khoiDongChoiChung` ngay sau `conNuoc` với giờ chung `suKien.bayGio`, rồi `G.ketLeHoi(leHoi)` để chợ và hộp nói chuyện dùng; `xomCau.leHoi` để kiểm tra.
  `lich.ngay()`, `lich.le()`, `lich.dangLe(id, dip?)`; `?ngay=YYYY-MM-DD` ép ngày (kiểm cả việc lễ).
- Trong dịp lễ: chip "Tết Nguyên Đán" (vàng, `.chip-le.bat`) ở hàng chip bên trái mở màn Ngày hội (tên, mô tả, tin loa, nhóm chợ phiên, nút Xem việc và Ra chợ); loa đọc `loa` của lễ một lần mỗi ngày mỗi map, 4 giây sau khi vào map (sau tin cố định của map, để tin lễ là tin đang hiện); Ông Ba thêm việc lễ (`nhiemVu` có `loai: "le"`, thưởng xu và mồi, đếm danh hiệu `dem`) theo ngày lễ (đổi lúc 0 giờ, không theo 5 giờ của việc ngày): qua 5 giờ sáng vẫn giữ tiến độ, mỗi ngày lễ nhận một lần; NPC có `noiLe` nói câu lễ khi mở hộp; đồ mặc có `le` chỉ bán đúng dịp (`duocBan`); 4 món đồ lễ Ông Ba ghi sẵn trong `chiBan` (áo dài Tết, nón ông sao, khăn rằn Đoan Ngọ, nón năm mới) chưa có trong `vat-pham/du-lieu.json` và rig nên chưa hiện.
- Loài lễ (`sinh-vat/du-lieu.json` `map: "le-hoi"`, 6 con từ `sheet-le-hoi.webp`): `leHoi.locLoai(ds)` giữ loài có `le` đúng dịp, `choi.js` `chonCa` gộp chúng vào bảng loài của map đang đứng (mọi vùng nước, `nuoc: null`); Sổ cá có thẻ "Lễ hội" (`VUNG_LE` ở `gui-man.js`) và tổng loài đếm cả 6 con (`LOAI_MO`); không có mốc thưởng Sổ cá cho thẻ này.
- Trang trí lễ: `leHoi.ds[].vat` liệt kê id vật trong `map/thu-vien/` (chậu mai, chậu quất, câu đối; đèn ông sao, đèn kéo quân); `canh.datTrangTri(ids)` tải atlas thư viện (`DUONG.thuVien`) một lần rồi đặt chúng trên map lưới ô đang chạy; `choi.js` gọi khi đổi map (`khiDoiMap`), khi có lịch và khi ngày lễ đổi lúc đang chơi (`khiDoiNgay`), ngoài dịp thì dọn.
  Chỗ đặt (`choTrangTri`): quét lưới 6 ô quanh chỗ xuất hiện, cách spawn 40 tới 220 ô, gần spawn trước; hộp chặn nằm trọn trên đất đi được, hình không đè lên nước, cách mép nước câu được từ 45 ô (không chiếm bến, chỗ đứng câu), cách cổng từ 50 ô, hình không che thân NPC và chân cách NPC từ 40 ô, các vật lễ cách nhau 36 ô; sau khi đặt lối qua chỗ đó vẫn rộng từ 90 ô cả ngang lẫn dọc (không chặn lối chính); lượt 1 nép trước vật cao có hộp chặn (`mo`: quán Ông Ba, nhà, cây) như đồ Tết bày trước hiên, map không có vật cao gần spawn (Phố Cầu Son chỉ có lớp che) thì lượt 2 nép cạnh bất kỳ thứ gì chặn đường trong 16 ô; quét theo thứ tự cố định nên mọi máy đặt cùng chỗ; không có chỗ hợp thì bỏ vật đó.
  Vật lễ vào `M.vats` (xếp theo y, mờ khi đi sau) và `M.trangTri`; hộp chặn cộng vào va chạm qua `M.dungLaiVaCham()` (cũng dùng khi ẩn người câu giả), dọn thì đường thông lại.
  Đã thử: Tết ở Bến Cây Gạo mai, quất, câu đối đứng trước quán Ông Ba; Phố Cầu Son quanh quảng trường; Đồi Thông cạnh bến xe khách (trước xe khách, chưa đẹp); Thứ bảy và ngày thường không có vật lễ.
- Chợ phiên cuối tuần: Ông Ba có `choPhien` (`npc/README.md`), Thứ bảy và Chủ nhật theo ngày làng; `phienCho(lich, cauHinh)` chọn nhóm cá theo số tuần (tuần bắt đầu Thứ hai) nên mọi người cùng thấy một nhóm, giá thu mua nhân `heSo` (`giaBan(c, npc)` qua `heSoBan`), thẻ thu mua ghi "Phiên x1,5" và giá cũ gạch; chip "Chợ phiên cuối tuần" và loa báo khi vào map; bà Sáu không đổi giá.
- Thử: `?ngay=2026-02-17` (Tết), `?ngay=2026-06-19` (Đoan Ngọ), `?ngay=2026-09-25` (Trung Thu), `?ngay=2026-01-01`, `?ngay=2026-10-03` (Thứ bảy, chợ phiên).

### HUD: loa phường, bảng tin, gợi ý, nhãn tên

- Loa phường: dải loa giữa trên luôn hiện tin mới nhất của map đang đứng (hoặc tin toàn xóm), không tự thu; có tin mới thì thay chữ, số tin chưa đọc hiện ở huy hiệu đỏ góc trên phải dải loa (nút loa nhỏ chỉ hiện khi chưa có tin nào); bấm dải loa mở màn Loa phường (lịch sử theo thứ tự phát), mở màn thì số về 0.
  Tin luôn của map đang đứng: tin cố định của map (`TIN_CO_DINH` ở `gui-man.js`, mỗi tin đọc một lần mỗi phiên: khi vào game, khi tới map, rồi khoảng 4 phút một lần nếu còn tin chưa đọc) và tin mới đọc ở map đó.
  Đổi map thì dải thay bằng tin của map mới (`G.loaDoiMap` trong `khiDoiMap`): tin cố định chưa đọc của map đó, không còn thì tin phát gần nhất của map đó; tin toàn xóm và tin chung giữ nguyên.
  Tin mới: người chơi hay người câu giả câu được cá Huyền Thoại trở lên (cá Quý ra khoảng mỗi 14 phút mỗi người, phòng đông thì gần 2 con mỗi phút, đọc hết thì loa thành ồn: `tai-lieu/tham-khao/game-cau-ca/bao-cao.md` mục 0.3, 8), việc ngày mới; tin giá Cá Chép chỉ đọc ở map có Cá Chép.
- Bảng tin dưới trái: một hàm `G.themTin(loai, html, { hiem })` với loại `toi` (việc của mình), `nguoiThat` (người chơi thật, choi-chung.js gửi), `nguoiGia` (người câu giả), `heThong` (hướng dẫn, nhiệm vụ); tin cá của người câu giả chỉ hiện từ Hiếm trở lên (không có `hiem` thì bỏ), của người thật từ Khá trở lên, chat luôn hiện; tối đa 3 dòng (HUD gọn 2), mờ sau 5 giây, mất sau 9 giây (tin hệ thống 8 và 14 giây; điện thoại mờ hẳn sau 7 giây, ẩn khi gợi ý đang hiện); loa không chép tin vào bảng tin nữa.
- Gợi ý dưới trái: đúng thiết bị (màn chạm nói "chạm", không nói WASD, Space), không nhắc kiểu nước của map, chỉ nhắc tên NPC khi đứng gần NPC (nút Nói); mỗi gợi ý tắt hẳn khi đã làm được đủ số lần (lưu `S.daBiet`: tự đi 1 lần, quăng 3, giật trúng 3, kéo lên 3), nên người chơi quen thì không còn dòng gợi ý; đứt dây, sổng cá vẫn nhắc.
- Nhãn tên: NPC chỉ hiện tên (vai hiện khi lại gần, "!" khi có việc cho mình); người câu giả chỉ hiện tên khi lại gần (160 px thế giới cũ); nhãn người khác chồng lên nhãn đã đặt thì ẩn (NPC trước, rồi tên mình, rồi người gần trước).
  Tên mình không bao giờ bị luật này ẩn (chỉ nhường chỗ cho thước lực, dấu "!" và bảng kéo lúc câu): chữ vàng, dưới có mũi nhọn pixel vàng viền nâu than chỉ xuống đầu mình (SVG `crispEdges` 9 x 6 ô trong CSS `.ten-nv.toi::after`); đứng sát NPC thì nhãn mình được đẩy lên trên nhãn NPC, lời mình nói nằm ngay trên nhãn mình.
  Lúc câu, dấu "!" cá cắn (bóng nói có đuôi chỉ xuống đầu mình), thước lực và bảng kéo cũng giữ chỗ: nhãn người khác chồng lên thì ẩn, nên "!" không bao giờ nằm cạnh tên người khác.
  Người câu giả có tên kiểu dân xóm ("Cô Tư", "Chú Bảy", "Bé Na": xưng hô + tên gọi ở nhà, không hậu tố vùng miền, không trùng tên NPC), không danh hiệu, nhãn mờ như nhãn NPC (`.ten-nv.gia`), nên không lẫn với người chơi thật (tên tự đặt kèm danh hiệu, chữ trắng).
- Người chơi thật không đứng khít lên nhau (`canh.js` `khitNguoiThat`, `choTrong`): người thật khác không chặn đường, nên dừng chân (thả phím, tới chỗ bấm: móc `khiDung`) cách chỗ đứng của một người thật dưới 34 px thế giới cũ (khoảng 20 ô, nửa thân) thì tự bước sang chỗ trống gần nhất, cách mọi người đang đứng từ 56 px cũ (khoảng 32 ô, vai sát vai), ưu tiên bước ngang hơn lên xuống; đang đứng câu được thì chỗ mới vẫn câu được.
  Bấm mặt nước mà chỗ đứng câu gần nhất khít với người thật thì đi thẳng tới chỗ trống cạnh họ rồi quăng (`diemDungCau(x, y, true)`); người tới sau bước, người đứng trước đứng yên (máy ai nấy tự xét).
- Vật mờ khi người đi sau (`canh.js` `capNhatO`): vật cao (`mo` trong `vat.json`: nhà, quán, cây) mờ khi chồng bất kỳ phần nào; vật khác (chõng tre trước quán Ông Ba, ghế, kẻng, bụi) mờ khi che từ một phần ba thân người trở lên; độ mờ chuyển dần.
- Giỏ cá, Sổ cá, Túi (bảng bên): hộp ngoài cao theo khung nhìn (`choi.css`: `min(720px, 100%)` của lớp hộp thoại, bảng bên `min(760px, ...)`), không đổi cỡ theo số món, thẻ đang lọc hay thẻ map; phần thân cuộn bên trong, ruy băng và nút đóng không bị cắt.

### Âm thanh (`am-thanh.js`)

- Không có file âm thanh: mọi tiếng tổng hợp bằng WebAudio lúc chạy (một bộ đệm tiếng ồn hồng dùng chung, nút nguồn tự ngắt khi xong).
- Ba đường: nhạc nền (Cài đặt "Nhạc nền"), tiếng môi trường và tiếng động (cùng "Tiếng động"); Tắt, Nhỏ, Vừa, To là 0; 0,35; 0,65; 1; đường tắt thì ngừng hẳn bộ hẹn giờ của đường đó; tất cả qua một bộ nén nhẹ.
- Chỉ bắt đầu sau thao tác đầu tiên của người chơi (chạm, bấm, phím); tab ẩn thì tạm dừng AudioContext, hiện lại thì chạy tiếp.
- Tiếng động `amThanh.phat(tên, { am, muc, hiem })`: `quang`, `phaoRoi`, `ria`, `can`, `keo`, `cangDay`, `dutDay`, `song`, `duoc`, `duocHiem`, `bam`, `moThe`, `tin` (vòng câu do `cau-ca.js` gọi; `bam` mỗi lần bấm nút GUI, `moThe` khi mở thẻ cá, `tin` khi loa đọc hoặc xong việc, `duoc` khi xong bước, nhận thưởng); tiếng lặp nhanh có giới hạn nhịp (`keo` 70 ms, `cangDay` 120 ms).
- Theo map (`amThanh.datMap` khi đổi map, chuyển dần 2 giây): Bến Cây Gạo nước sông chảy, chim, gió nhẹ; Phố Cầu Son nước hồ, chim sẻ, tiếng phố rất nhỏ; Đồi Thông Thác Bạc thác ầm ở xa, gió reo qua thông, chim rừng thưa; map khác tiếng nước và chim.
- Nhạc nền ngũ cung kiểu Việt (Do Re Fa Sol La "hơi Bắc"; Phố Cầu Son Do Re Mi Sol La; Đồi Thông hơi Bắc giọng La, 62 nhịp mỗi phút, nghỉ dài hơn), sinh ngẫu nhiên có gieo nên không lặp y hệt mà vẫn êm: 60 đến 76 nhịp mỗi phút, câu nhạc 2 đến 4 ô nhịp đi gần bậc và dừng ở âm ổn định, nghỉ vài giây giữa các câu để nghe lâu không mệt; tiếng đàn tranh (gảy), sáo, đôi khi đàn bầu (vuốt cao độ), trầm nhẹ đầu ô nhịp.
- Kiểm tra: `xomCau.amThanh.trangThai()` (trạng thái AudioContext, mức tiếng ra `muc`), `xomCau.amThanh.doThu(tên)` dựng tiếng vào OfflineAudioContext, trả độ dài, đỉnh, RMS.

### Chơi nhiều người

Chi tiết (kiến trúc, giao thức, ngân sách tin, máy chủ, chỗ còn yếu): `choi-chung/README.md`.

- Một thế giới: mọi người cùng map trong cùng môi trường (`khu`) thấy nhau, không chia phòng, không sức chứa; kênh `map:<khu>:<map>` là một Durable Object trên Cloudflare (Worker `xom-cau-realtime`), chỉ người đã đăng ký thành viên map (bảng `cho_ngoi`, hàm `vao_map` ở `supabase/migrations/`) mới vào kênh được. Khách (Supabase Auth anonymous) và tài khoản tên + mật khẩu đều là `authenticated`.
- Link mời `?map=<map>&moi=<tên>` (mục Khoe và link mời) mở thẳng map đó; chip "Chơi chung · N người" cạnh chip map ("Đang nối...", "Ngoại tuyến"); Bản đồ không còn danh sách phòng.
- Tin nhắn: presence (hồ sơ và chỗ đứng, track lại khi đổi, tối đa 8 giây một lần, đổi xe thì gửi ngay), `tt` (đích đi tới, chỗ đứng thật `o` để Worker kiểm tốc độ, bước câu, điểm phao, con cá vừa câu), `bc` (biểu cảm), `sk` (điểm thi câu) trên kênh map; chat đi qua bảng `tin_chat` (máy chủ kiểm, giới hạn tốc độ) rồi tới mọi người trên kênh máy chủ `mc:` (chỉ nhận); `choi.js` nối qua các móc `capNhatNguoi`, `khiVeMin`, `khiBamNpc`, `khiChuyen`, `khiDoiMap`, `ngheCau` và ô chat.
- Giới hạn (`choi-chung/README.md`, mục Đường truyền Cloudflare): `tt` gửi khi đổi, cách ít nhất 0,5 giây (đi bằng phím 1 giây), DO bỏ tin vượt 2 tin/giây và đóng socket xả tin; 20 người cùng map đi mượt, không chia phòng; chat tối đa 80 ký tự, 1 câu mỗi 2 giây, lọc từ tục (`loc-chat.js`). `?rt=sb` dùng lại Supabase Realtime với ngân sách `suKienMoiPhutMotMap / N²` (20 người chỉ khoảng 10 lần mỗi phút).
- Mất mạng: kênh Cloudflare tự nối lại (0,5, 1, 2, 5, 10 giây) và giữ người khác 8 giây; vẫn mất thì chip "Ngoại tuyến", chơi một mình như cũ, xếp lại chỗ và vào lại (5, 10, 20, 40, 60 giây).
- Sự kiện theo map (`su-kien.js`): Đò cập bến (Bến Cây Gạo, mỗi 10 phút: lòng tong gấp đôi và cắn nhanh gấp đôi ở bến đá, cầu tre), Thi câu Hồ Son (Phố Cầu Son, mỗi 15 phút: cá chép nặng nhất ở hồ, bảng 3 người dẫn đầu cả phòng, thưởng 500, 250, 120 xu, hạng 1 mở danh hiệu Vua Hồ Son), Cá hồi vượt thác (Đồi Thông Thác Bạc, mỗi 12 phút dài 2 phút: cá hồi vân gấp 3 ở vực thác, Thần Thác Bạc chỉ ra trong giờ); lịch theo giờ máy chủ nên mọi người cùng giờ dù đồng hồ máy lệch; chip đếm ngược cạnh chip phòng, bảng tin báo trước 1 phút, loa đọc lúc bắt đầu và kết quả.
- Cá to nhất hôm nay (`ca-to.js`): bảng Postgres `ca_to_nhat` mỗi người một dòng mỗi map mỗi ngày giờ Việt Nam (RLS chỉ ghi dòng của mình, máy chủ kiểm loài, cỡ, chỉ tăng, 3 giây một lần); xem ở Hồ sơ, thẻ "Cá to hôm nay".
- Loa toàn xóm (`loa-xom.js`, bảng `loa_xom`, kênh `loa:<khu>`): mục Câu nói nhanh, loa toàn xóm, con nước dưới đây.
- Bạn bè (`ban-be.js`): thẻ người có Kết bạn (bên kia đồng ý mới thành bạn), chip "Bạn bè · N" cạnh chip "Chơi chung" mở bảng Bạn bè (bạn đang chơi ở map nào; Tới chỗ bạn qua màn xe buýt rồi ra đứng cạnh, chỉ tới map đã tới; lời mời; đã chặn); lưu trên Supabase theo UID, đăng ký tài khoản thì giữ nguyên, đổi máy đăng nhập là có lại.
- An toàn (`ban-be.js`): Chặn (ẩn chat, bóng nói, biểu cảm của người đó với mình, lưu trên máy chủ), Báo cáo (lý do có sẵn, máy chủ ghi bảng chỉ ghi kèm 10 câu chat gần nhất của map), Cài đặt "Chat trong map: Tắt" (`S.caiDat.chatMap`, bản lưu cũ `chatPhong` được chuyển), chat giới hạn ở máy chủ (1,5 giây một câu, 4 câu mỗi 10 giây, 20 câu mỗi phút).
- Cách thử nhiều người trên một máy: mỗi người một origin (`http://127.0.0.1:8791`, `:8792`, `http://localhost:8791`), `xomCau.choiChung.nguoiThat()`, `xomCau.choiChung.mang.thongKe()`; ép sự kiện `?suKien=thi-cau-ho-son:90`.

### Câu nói nhanh, loa toàn xóm, con nước (`noi-nhanh.js`, `loa-xom.js`, `con-nuoc.js`)

Chi tiết, số đo, cách thử: `choi-chung/README.md` (mục Chat và biểu cảm, Loa toàn xóm, Con nước).

- Câu nói nhanh: điện thoại khó gõ nên có nút ô gỗ bóng chat ba chấm (máy tính bên phải nút biểu cảm, bảng tin dời sang phải thêm; điện thoại trên nút biểu cảm), mở bảng 2 cột 10 câu (`cauNhanh` của `choi-chung/du-lieu.json`); bấm một câu là gửi y như chat (lọc, giới hạn tốc độ, bóng nói, bảng tin). Máy tính: Q mở, tắt bảng, đang mở thì 1 tới 9, 0 chọn câu, Esc đóng (phím 1-6 biểu cảm vẫn dùng khi bảng đóng).
- Loa toàn xóm: câu được cá Huyền Thoại trở lên (vòng câu thật vừa xong, trong `khiDuoc` của `choi.js`) thì gửi lên máy chủ; máy chủ kiểm rồi phát cho mọi người của khu, loa đọc ở mọi map với đầu dải "LOA TOÀN XÓM" (`G.docLoa(html, { map: 'chung', kieu })`); Thần Thoại: dải loa viền vàng 1 pixel nghệ thuật nhấp nháy vàng, cam, đọc lâu hơn, tiếng riêng. Người cùng phòng vẫn nghe loa của phòng như trước.
- Con nước: sông Bến Cây Gạo (`song`, `sau`) và sông Phố Cầu Son (`song`, `song-sau`) có nước lớn 15 phút, nước ròng 15 phút theo giờ chung (`conNuoc`); nước lớn ít rác, nhiều cá Khá trở lên, cá to hơn (cm = min + (max - min) x u^1,2), nước ròng nhiều rác, cá nhỏ (u^2,6; thường u^1,8: `moc.muCm` của `cau-ca.js`); chip "Nước lớn · m:ss" sau chip sự kiện, loa đọc lúc đổi; trên sông có gạch gợn trắng 1 ô (móc `canh.themVeNuoc`), dày khi nước lớn, thưa khi nước ròng.

### Khe nứt và Trời đổi (`troi-doi.js`, `mo-dau.js`, `an-mung.js`, `goi-bong.js`)

Thiết kế đã duyệt: `tai-lieu/thiet-ke/khe-nut.md`; dữ liệu loài (`nhom`, `troiDoi`, `kyVat`, `goi`): `sinh-vat/README.md`; việc `kheNut`, `keChuyen`: `npc/README.md`.

- Trời đổi: lịch theo giờ chung như con nước (ô 15 phút, khung giờ Việt Nam 5-7, 17-19, 20-23 giờ 35%, ngoài khung 8%, dài 3-5 phút, báo trước 60 giây, né Thi câu Hồ Son và Cá hồi vượt thác), số liệu `troiDoi` của `choi-chung/du-lieu.json`; chip "<kiểu> · m:ss" cùng hàng chip con nước, loa báo trước và lúc hết, lọc loài trong `chonCa` (`choi.js`).
- Bản beta chỉ bật Nước xoáy: `tiLe` của `sam`, `mua`, `giong` là 0, `theoMap` rỗng, `suong` vốn 0; code 4 kiểu kia (mưa, gợn mưa, sương, chớp, sấm, `heSoCho` của mưa, nhánh Thần Thoại `moiCho` của Giông, 4 icon) giữ nguyên để bật lại (`khe-nut.md` mục 4.3 ghi số cũ).
  Nước xoáy: vòng gạch trắng quay và ánh ngọc ở một chỗ nước câu được chọn theo băm; phao trong vòng thì Thần Thoại có thể ra (Thuồng Luồng Con), Huyền Thoại gấp 4, ngoài vòng gấp 3; trùng nước lớn thì gấp đôi nữa.
  Đo (Chromium headless, 844x390 DPR 3, `?nguoi=12`): 71 khung/giây lúc Nước xoáy, 72 lúc thường; chưa đo trên điện thoại thật.
- Màn mở đầu (`mo-dau.js`, `mo-dau.css`): nhân vật mới vào game thì Ông Ba kể 7 câu (`keChuyen`), camera trượt theo ô, ô tranh bước 2, khe ngọc, bóng lớn, xem trước Nước xoáy 6 giây, câu cuối tặng Cần Tre và 20 giun (bước `nm-chao`); Tiếp (chạm, Space, Enter), Bỏ qua (Esc) vẫn nhận quà; bản lưu đã qua `nm-chao` không bị ép xem (`S.moDau` `'cu'`); nghe lại bằng nút "Nghe chuyện khe nứt" trong hộp nói chuyện Ông Ba.
- Sinh vật khe nứt cắn: phao ngọc, chuông đồng, vòng gợn ngọc; lúc kéo bảng kéo có khung ngọc viền vàng kim (`gui-cau.js`, lớp `ngoc`); lên bờ: chớp trắng 2 khung, sao ngọc vàng kim quanh con giơ trên đầu, cột ngọc 3 giây ở chỗ câu (người cùng map thấy qua `choi-chung.js`), màn kết quả có ruy băng ngọc "SINH VẬT KHE NỨT!".
- Cá Bống Của Tấm: gõ chat "bống bống bang bang" (không dấu cũng được) trong 40 ô quanh giếng nhà Ông Ba thì giếng mở 60 giây cho người đó câu, sủi bọt pixel, chữ bay "Bống ơi!", 10 phút gọi một lần (`goi-bong.js`, `goi` của loài).
- Kỷ vật: bán sinh vật khe nứt vẫn cộng `S.vatLieu[kyVat]` (Quý 1, Huyền Thoại 2, Thần Thoại 3), nhưng bản beta ẩn mọi chỗ hiện kỷ vật (dòng "Bán sẽ được thêm" ở màn kết quả, nhãn và tổng ở màn bán, hộp xác nhận, chữ báo sau khi bán, kỷ vật trong túi Vật liệu) vì chưa có chỗ dùng (Nâng ngọc, skin, phao, đồ nhà, Cần Khương Tử Nha); việc `kn-ky-vat` có `an: true`.
  Bật lại khi làm phần dùng kỷ vật: `HIEN_KY_VAT = true` ở đầu `gui-man.js`, bỏ `an` của `kn-ky-vat`, sửa lại lời `nm-ban`, `kn-khe` của Ông Ba (`npc/du-lieu.json`) cho nhắc kỷ vật.

### Bể cá và câu cùng bạn (`be-ca.js`, `cau-cung.js`)

- Bể cá: giữ cá (không bán) thả vào bể nhà mình. Mở từ Giỏ cá (nút "Bể cá" ở chân, "Thả vào bể" ở thẻ con đang chọn); màn bể có cột phải "Trong bể" (Ra giỏ) và "Trong giỏ" (Thả vào bể). Rác không thả bể được; bể đầy thì nút Thả mờ và chữ "Bể đầy rồi!"; giỏ đầy thì không đem ra được.
- Sức chứa theo bậc `beCa.bac` của `vat-pham/du-lieu.json` (4, 6, 9, 12, 16 con; nâng 600, 1.800, 4.000, 8.000 xu, hỏi lại trước khi trừ xu); bậc 16 con cũng là số cá tối đa gửi cho người khác.
- Hình bể: khung gỗ dày pixel (`.k-go`), nền vẽ bằng code ở lưới pixel nghệ thuật của GUI (mỗi pixel 2 px thiết kế = n px thiết bị như khung, `image-rendering: pixelated`): nước ba dải và tia nắng, cát có sạn, sỏi, đá viền nâu than, ba bốn bụi rong đung đưa hai khung, vại sành nằm nghiêng sủi bọt; bọt khí và lấp lánh cũng là pixel. Cá là ảnh trong cảnh mềm (`sinh-vat/anh/canh/`, đúng file `rig.ca[id].anh`) vẽ mịn ở độ phân giải thiết bị, cỡ theo `rig.ca[id].rong` và cm nhưng không hẹp hơn `CA_NHO_NHAT` (18 pixel nghệ thuật, 36 px thiết kế) để cá nhỏ (cá bảy màu, lòng tong) vẫn rõ trên bể thấp của điện thoại, lật theo hướng bơi, ngóc đầu khi bơi lên; cá to bơi chậm (tốc độ tỉ lệ nghịch căn bậc hai bề rộng); cá Hiếm trở lên có sao lấp lánh quanh thân (tâm trắng, đầu cánh màu bậc `--r-*`).
- Cỡ bể theo chỗ trống của hộp thoại: rộng hết cột trái, cao 0,64 bề rộng nhưng không quá phần còn trống của lớp hộp thoại (điện thoại 844x390: bể thấp lại, không dẹt quá 2,4 : 1, hộp thoại không phải cuộn); đá, vại nhỏ lại theo bể thấp.
- Bấm (chạm) vào cá: nhãn gỗ tối "tên · cm · bậc" trên đầu con cá đó 3 giây, không ra ngoài bể. "Chụp bể" tải ảnh PNG đúng như đang thấy (`be-ca-xom-cau.png`).
- Xem bể người khác: bấm người chơi thật trên cảnh, thẻ người có nút "Xem bể cá · N con" mở màn bể của người đó (chỉ xem, có danh sách tên, cm). Danh sách đi theo presence (`be`, `bs`, `choi-chung/README.md`), không có tin mới: đổi bể thì người khác thấy sau tối đa 8 giây.
- Câu cùng bạn: đang câu hoặc đứng chỗ câu được mà có người chơi thật trong phòng cách không quá `cauCung.tamO` ô (150, `choi-chung/du-lieu.json`) thì chip vàng "Câu cùng bạn · cắn nhanh 10%" hiện sau chip sự kiện (điện thoại chỉ "Câu cùng bạn") và thời gian chờ cá cắn nhân `cauCung.cho` (0,9), nhân chung với hệ số sự kiện (`heSoCho` của `choi.js`). Người câu giả không tính. Tính tại máy mỗi 0,5 giây và lúc phao chạm nước, không gửi gì qua mạng.

### Quán nước, đơn bà Sáu, sổ cá có thưởng (`quan-nuoc.js`, `don-hang.js`, `gui-man.js`)

Chỗ tiêu xu và mục tiêu ngắn ở Phố Cầu Son; mọi số ở `vat-pham/du-lieu.json` (`doUong`, `thuongSoCa`) và `npc/du-lieu.json` (`quanNuoc` của chú Bảy, `datHang` của bà Sáu), định dạng ở `vat-pham/README.md`, `npc/README.md`.

- Quán nước chú Bảy: hộp nói chuyện có nút "Gọi nước"; màn quán có 5 ly (icon pixel `uong-<id>` vẽ bằng code ở `gui/cong-cu/lam_icon_px.py`):

  | Ly | Giá (xu) | Phút chơi | Tác dụng (`hieuUng`) |
  | --- | --- | --- | --- |
  | Trà đá | 40 | 5 | cuộn dây nhanh hơn 10% (`cuon` 1,1, nhân `cuon` của chỉ số cần trong `canDung` của `choi.js`) |
  | Cà phê sữa đá | 60 | 5 | cá cắn nhanh hơn 15% (`cho` 0,85, nhân vào `heSoCho` của `choi.js` cùng sự kiện, câu cùng bạn) |
  | Nước mía | 60 | 5 | cá cắn câu to hơn chút (`muCm` 0,8: số mũ cỡ cá `MU_CM` 1,8 của `cau-ca.js` thành 1,44, nhân sau con nước) |
  | Sinh tố bơ | 250 | 5 | dễ gặp cá Hiếm trở lên hơn 25% (`hiemTroLen` 1,25, nhân với nết ẩn của cần) |
  | Rau má | 30 | 8 | thêm 50% kinh nghiệm mỗi con (`kn` 1,5, móc `heSoKn` của `khiCauDuoc`) |

  - Không cộng dồn cùng loại: ly đang uống thì chỗ nút thành "Đang uống · m:ss", hết mới gọi lại được; các ly khác nhau dùng cùng lúc được.
  - Phút chơi: đồng hồ 1 giây chỉ đếm khi đã vào game và tab đang hiện (mỗi lần cộng tối đa 5 giây), nên máy khoá hay tab ẩn không mất phút; `S.doUong` `{ id: giây còn lại }` lưu cùng tiến trình, F5 vẫn còn.
  - Mỗi ly đang uống một chip (icon 24 và đồng hồ m:ss) trong hàng `#hang-do-uong` dưới khung việc trên trái; rê chuột xem tác dụng; hết ly thì chip biến mất và bảng tin báo "Hết tác dụng".
- Đơn bà Sáu: mỗi ngày (đổi lúc 5 giờ sáng giờ Việt Nam, `homNay` của `nhiem-vu.js`) bà đặt 1 tới 2 con cá cụ thể ở các map đang mở mà người chơi đã tới, bậc bốc theo trọng số `bac` (Thường 6, Khá 3, Hiếm 1), không rác, không loài chỉ ra trong sự kiện.
  - Mỗi con một hệ số 2; 2,5 hoặc 3: giao con nào trả giá chợ của con đó (theo cm) nhân hệ số, làm tròn 5 xu; giao đủ đơn thêm `thuongDu` (3 vảy cá nâng cần, 20 kinh nghiệm).
  - Hộp nói chuyện với bà có nút "Đơn hàng của Bà"; câu bà nói thay bằng lời nhắc đơn (chưa giao, còn thiếu con nào, đã đủ); nhãn trên đầu bà có "!" khi đơn hôm nay chưa đủ.
  - Màn đơn: mỗi con một dòng (ảnh thẻ, map, hệ số, nút "Giao · N xu" khi trong giỏ có loài đó, lấy con giá cao nhất cùng loài; không có thì "Chưa có trong giỏ").
- Sổ cá có thưởng: mỗi map một dãy mốc theo số loài đã mở ở map đó (`thuongSoCa`: Bến Cây Gạo 5, đủ 11; Phố Cầu Son 5, 10, 15, đủ 21; Đồi Thông 5, đủ 10); mốc thấp ở hai map đầu chỉ cho mồi và kinh nghiệm, mốc đủ loài cho xu, mồi, vảy cá và ghi kèm danh hiệu (danh hiệu vẫn trao theo luật của `danh-hieu.js`).
  - Thẻ mốc ở trên lưới loài của từng tab: số loài cần, quà là icon pixel kèm số, "Nhận quà" khi đủ (viền vàng), "Đã nhận" thì nhạt; tab map có mốc chờ nhận có chấm đỏ, nút Sổ cá trên HUD có chấm đỏ khi còn mốc chờ nhận ở bất kỳ map đang mở nào.
  - Mốc đã nhận lưu ở `S.soCaNhan` `{ map: [khoá mốc] }`.

Mô phỏng lại kinh tế (cách ở mục Vòng câu: bot phản xạ 0,3 giây, 60% quăng đẹp, Cần Tre, giun, 6.000 vòng mỗi ô, Cá Chép giá gấp đôi; trừ tiền ly theo phút, chọn bộ ly lời nhất ở từng chỗ):

| Chỗ câu (Cần Tre) | Không uống: xu mỗi phút, phút tới Cần Máy | Uống lời nhất: xu mỗi phút, phút tới Cần Máy | Ly lời |
| --- | --- | --- | --- |
| Bến Cây Gạo ruộng | 230, 20,9 | 232, 20,7 | trà đá, cà phê |
| Bến Cây Gạo sông | 183, 26,2 | 183, 26,2 | không ly nào |
| Phố Cầu Son hồ | 316, 15,2 | 324, 14,8 | trà đá, cà phê |
| Phố Cầu Son quanh đảo | 295, 16,3 | 322, 14,9 | trà đá, cà phê |
| Phố Cầu Son sông sâu | 262, 18,3 | 263, 18,3 | cà phê |

- Giá ly lúc đầu (trà đá 15, cà phê 40, nước mía 50, sinh tố bơ 150 với `hiemTroLen` 1,3) cho quanh đảo 368 xu mỗi phút, Cần Máy sau 13 phút: dưới mốc 14 phút nên tăng giá và giảm tác dụng như bảng trên.
- Sinh tố bơ và nước mía lỗ nếu chỉ tính xu (để săn cá to, cá Hiếm cho sổ cá, kỷ lục); rau má chỉ tốn xu, đổi lấy kinh nghiệm.
- Đơn bà Sáu: giá chợ trung bình của con được đặt khoảng 64 xu, trung bình 1,5 con nhân 2,5 nên khoảng 240 xu mỗi ngày (thêm khoảng 140 xu so với bán chợ): dưới một phút câu, không làm phình xu.
- Mốc sổ cá trước Cần Máy (Bến Cây Gạo 5 loài, Phố Cầu Son 5 và 10 loài) chỉ cho mồi và kinh nghiệm, không cho xu, nên không rút ngắn thời gian tới Cần Máy; mốc 15 loài và đủ loài (600 tới 1.500 xu) là thưởng khi đã câu lâu.

### Thú cưng (`thu-cung.js`, `thu-cung-canh.js`, `thu-cung-gui.js`)

Dữ liệu `banDongHanh`, `doAnThu` và bảng nết, giá ở `vat-pham/README.md` mục Thú cưng; atlas pixel `vat-pham/anh/thu-cung/<id>.png`.

- Mua ở tiệm Bé Na (Phố Cầu Son, NPC có khoá `thuCung` trong `npc/du-lieu.json`): màn `thu-cung` mở từ hộp thoại Bé Na, nút "Thú cưng" ở Tủ đồ và Hồ sơ; không đứng gần Bé Na thì chỉ xem thú đã có, bấm "Ghé Bé Na" là đi tới (map khác thì nhắc mở Bản đồ).
- Mỗi người dẫn một thú (`S.thuCung.dang`), đổi hoặc "Để ở nhà" bất cứ lúc nào; đặt tên tối đa 16 ký tự, chỉ chữ, số, khoảng trắng và `_ . -`, qua bộ lọc chat (`loc-chat.js`); hạt 30 xu một phần, cho ăn là no 300 giây chơi (chỉ đếm khi tab hiện, như đồ uống). Mở từ tiệm thì mọi thao tác xong vẫn ở tiệm.
- Nết chỉ chạy ở máy chủ của thú (`khiCapNhat` của `choi.js`, sau `cauCa.capNhat`): mèo xin một cá Thường nhỏ trong giỏ sau mỗi 10 con câu được (gọi sau `G.khiCauDuoc`), no thì nhân thời gian chờ 0,8 (`heSoCho`); chó, gà mỗi 180, 210 giây có 35% (no 65%) ra giun, vảy cá; vịt chỉ khi chân gần nước, ra rác thường (không `hiemHon`) của map và loại nước đang đứng (`loaiTaiCho` trên rác của `G.LOAI`), giỏ đầy thì không.
  Lúc ra đồ, cảnh diễn `lamViec`: chó cào đất, gà cúi mổ, vịt lạch bạch qua bờ tới ô nước câu được gần nhất (`nuocO.ganNhat`, trong 70 ô), lặn rồi về bờ.
- Trên cảnh: thú là diễn viên pixel B xếp theo y trong `lopY` (5 hướng vẽ, hướng 8 phía theo vệt), bóng mềm như người, tên là nhãn HTML `.ten-nv.thu` đặt sau camera (ticker ưu tiên -50). Thú bước lại vệt chân của chủ cách sau khoảng 24 ô, tốc độ theo phần vệt dư nên đi đều; chủ dừng thì ra ngồi cạnh bên không quay ra nước, không sát người khác; câu thì ngồi, nghỉ hơn 12 giây thì nằm, thỉnh thoảng xin ăn, chủ giơ cá thì nhảy vui; đổi map, qua cổng, xe buýt hoặc dịch chuyển xa thì đặt lại cạnh chủ (chưa có chỗ trống thì chưa hiện). Chi tiết ở `vat-pham/README.md` mục Thú cưng.
- Người câu giả: mỗi map khoảng 1/6 người dẫn một thú ngẫu nhiên (tên loài rút gọn), chỉ là diễn viên, không có nết. Người thật: `thu` `{ id, ten }` trong presence (`choi-chung.js`), máy nhận kiểm id có trong `banDongHanh`, lọc tên rồi đặt diễn viên khi vào, đổi, rời.
- Kiểm tra tự động: `xomCau.thuCung` (mua, chon, datTen, choAn, muaDoAn, hoSo) và `xomCau.thuCungCanh` (dat, bo, vui, lamViec).

### 8 hướng nhìn

- Mọi người trên cảnh (mình, NPC, người câu giả, người chơi thật khác) quay 8 hướng: `xuong`, `xuong-trai`, `trai`, `len-trai`, `len`, `len-phai`, `phai`, `xuong-phai`; rig có mảnh vẽ cho 5 hướng (`nhan-vat/README.md`), ba hướng có `phai` là lật ngang hướng `trai` tương ứng.
- Hướng theo vectơ đi chia 8 góc 45 độ (`huongTheo8`): bấm hai phím là đi chéo (tốc độ chéo bằng tốc độ thẳng), đi theo đường A* quay theo từng đoạn, quăng câu quay về phía phao (`HUONG_VEC` có 8 hướng).
- Nhân vật pixel có 5 hướng vẽ thật (xuong, xuong-trai, trai, len-trai, len), mỗi hướng 14 khung (`tuThe` của `rig-pixel.json`); điểm nắm tay cầm cần từng khung (`tay`), góc cần từng hướng ở `TU_THE_CAN` của `rig-nhan-vat.js`.
- Mọi chỗ so hướng dùng `laTrai`, `laPhai`, `laLen` (`hinh-hoc.js`): cá giơ tay lật khi hướng có `trai`, bảng kéo đặt dưới chân khi hướng bắt đầu bằng `len`, dây câu xếp sau người khi quay lên; presence nhận đủ 8 giá trị của `h` (`laHuong`), giá trị lạ thì về `xuong`.
- Thú cưng chỉ có 3 hướng vẽ: hướng chéo của chủ dùng ảnh xuống hoặc lên của thú, lật khi có `phai`.

### Xe (`xe.js`, `xe-ve.js`, `xe-gui.js`)

Dữ liệu khoá `xe` của `vat-pham/du-lieu.json` (định dạng, ảnh, lệnh dựng ở `vat-pham/README.md` mục Phương tiện); chị Hai (Phố Cầu Son, NPC có khoá `xe` trong `npc/du-lieu.json`) bán.

| Xe | Giá | Tốc độ (lần đi bộ) | Hộp va chạm ngang, chéo, dọc (±ô) | Người lái |
| --- | --- | --- | --- | --- |
| Xe đạp mini (`xe-dap`) | 3.000 xu | 1,45 | 22 x 4, 16 x 6, 6 x 9 | chồm 14 độ, đạp theo quãng đường |
| Xe Cúp 50 (`xe-cub`) | 5.000 xu | 1,6 | 24 x 5, 19 x 7, 8 x 10 | chồm 5 độ |
| Xe số Giấc Mơ (`xe-dream`) | 7.000 xu | 1,7 | 24 x 5, 19 x 7, 8 x 10 | chồm 5 độ |
| Xe máy (`xe-may`) | 9.000 xu | 1,9 | 24 x 5, 19 x 7, 8 x 10 | chồm 6 độ |
| Xe ga Lưỡi Gió (`xe-air-blade`) | 14.000 xu | 1,95 | 25 x 5, 20 x 7, 8 x 10 | chồm 8 độ |
| Xe ga Sang (`xe-sh`) | 30.000 xu | 2,0 | 26 x 5, 21 x 7, 9 x 11 | chồm 4 độ |
| Xe điện mini (`vf3`) | 36.000 xu | 2,2 | 48 x 12, 38 x 16, 30 x 14 | không thấy người lái (`anNguoi`) |
| Siêu xe Bò Tót (`sieu-xe`) | 120.000 xu | 2,5 | 66 x 12, 52 x 18, 34 x 16 | không thấy người lái (`anNguoi`) |

- Mua: bấm chị Hai, "Xem xe" mở màn `xe` (showroom, chỉ mua được khi đứng gần chị Hai); mua xong xe đó là xe đang dùng.
  Ở chỗ khác, màn `xe` (nút "Xe" ở Hồ sơ) chỉ liệt kê xe đã có để chọn, lên, xuống; "Ghé chị Hai" thì tự đi tới (map khác thì nhắc mở Bản đồ).
- Lên, xuống: phím X, nút tròn xe ở dưới phải (hiện khi đã có xe, lún xuống khi đang cưỡi), nút trong màn `xe`.
  Chỉ lên được trên map lưới ô, khi không đang câu, và khi hộp nhỏ nhất của xe vừa chỗ đứng ("Chỗ này chật quá..."); bắt đầu câu (Space, nút Câu, bấm mặt nước) thì tự xuống xe (`truocCau` của `cau-ca.js`).
- Cưỡi: đi nhanh hơn `tocDo` lần (phím và đường bấm); va chạm theo hộp thân xe của hướng đang nhìn (`hop`: `ngang` cho trái, phải; `doc` cho xuống, lên; `cheo` cho bốn hướng chéo), kiểm bằng lưới đã co theo hộp chân lấy mẫu dày phủ kín hộp xe nên NPC, người đứng câu, vật đều chặn.
  Không đi được thì thử hộp nhỏ nhất của xe (lách chỗ hẹp, vừa quay đầu sát vật); đang kẹt cả hộp nhỏ (vừa qua cổng ra sát vật) thì như chân người để lái ra.
  Bấm đất thì tìm đường trên lưới A* riêng của xe (`canh.js` `luoiDi`, dựng theo hộp nhỏ nhất, dựng lại khi va chạm map đổi).
- Cưỡi giữ qua cổng, đi nhanh, tải lại trang (`S.xe.cuoi`); thú cưng chạy theo kịp (tốc độ bám nhân `tocDo` của xe).
- Hình: xe pixel B (atlas `vat-pham/anh/xe/<id>.png`); người lái pixel là khung `ngoi` đặt điểm mông vào `ngoi` của xe, vẽ giữa khung xe và lớp `truoc`.
  Bánh quay theo quãng lăn (8 pha), xe không nhún. Bóng dưới chân giãn theo cỡ xe từng hướng.
  Xe điện mini ẩn người lái, tên và bóng nói đặt trên nóc xe.
- Người chơi thật khác: presence có `xe` (id hoặc null; máy nhận kiểm id có trong khoá `xe`), người đó hiện trên xe và đi với tốc độ của xe; lên, xuống, đổi xe cập nhật khi presence đổi.
- Kiểm tra tự động: `xomCau.xe` (`ds`, `co(id)`, `dangChon()`, `dangCuoi()`, `mua(id)`, `chon(id)`, `len()`, `xuong()`, `doiCuoi()`, `hoSo()`), `xomCau.trangThai().xe`, `xomCau.canh.T.xe` (thông số cưỡi).

### Nhà riêng (`nha.js`, `nha-gui.js`, `tv.js`)

Thiết kế đã chốt: `tai-lieu/thiet-ke/thiet-ke-game.md` mục 7; dữ liệu `noiThat`, `nha` ở `vat-pham/README.md` mục Nội thất; map nhà `map/nha-cap-1..3` (`map/README.md` mục 16); mạng, bảng, quyền ở `choi-chung/README.md` mục Nhà riêng.

- Mua và nâng cấp ở cô Út (Phố Cầu Son, `cho.nhom` `nha`, `noiThat`): nhà lá 15.000 xu, lên nhà gạch 60.000, nhà lầu 200.000, lần lượt; đồ chỉ mua khi đã có nhà và đủ `capNha`, mua về nằm trong kho `S.khoNoiThat`.
- Vào nhà mình: cổng `xom-nha` ở Bến Cây Gạo có `den` map ảo `nha` (`canh.js` `mapAo`, `giaiDich`): có nhà thì màn xe buýt "Đang tới nhà của bạn..." rồi ra ở cổng `cua` của map nhà theo cấp, chưa có thì báo "Ghé cô Út..." và đứng nghỉ ở cổng.
  Ra về: cổng `cua` của map nhà về cổng `xom-nha`. Tải lại trang trong nhà mình (`S.map = 'nha'`) hoặc `?nha=1` thì vào thẳng nhà mình (giữ chỗ đứng); trong nhà bạn bè thì không giữ chỗ đứng.
  Có nhà thì thẻ Nhà của cô Út có nút "Dẫn tới nhà" ở dòng nhà đang ở, Bản đồ có chip "Nhà của tôi" cạnh dòng "Đang ở" (cả hai đi màn xe buýt thẳng vào nhà, `G.veNha`).
  Cổng `xom-nha` có nhãn tên trên cảnh (`choi.js` `nhanCongNha`, chữ trên bảng gỗ của cổng); cổng ngoài khung nhìn thì nhãn kẹp ở mép màn, giữ trọn chữ trong màn và hạ xuống dưới thẻ người chơi, hàng nút vuông góc trái trên và dải loa phường (`giuNhanCong`); nhãn chồng lên tên mình (vừa ra cổng) thì ẩn.
- Trong nhà: không câu (nút câu, mồi, xe ẩn; Space báo "Trong nhà không câu cá"), xe đỗ ngoài cửa (vào nhà thì xuống xe, X không lên xe), không người câu giả, NPC động, trang trí lễ; tên map trên chip là "Nhà của bạn" hoặc "Nhà <tên chủ>".
- Nội thất: toạ độ món là góc trên trái hộp chân, vẽ như vật map (xếp theo đáy hộp chân, mờ khi đi sau, chặn đường nếu `chan`), thảm dưới mọi thứ, đồ không chặn (đèn dầu) đứng trên giường, bàn và vẽ trên đồ đó; `anhLat` là ảnh lật sẵn.
  Chỗ đặt (`kiemCho`): đồ sàn trong `nha.san`, ngoài `nha.camDat` và cách cổng cửa 16 ô, không đè đồ cùng lớp, không đè người đang đứng; đồ `tranh` trong `nha.tuongTreo`. Mỗi lần vào nhà mình (nâng cấp, bản gộp từ máy khác) món không còn hợp lệ về kho, có báo.
- Trang trí (nút Trang trí, chỉ chủ nhà): bảng bên là kho; chọn món thì bảng thu thành thanh gọn giữa dưới (để thấy cả phòng), bóng món mờ một nửa với viền hộp chân xanh (đặt được) hoặc đỏ kèm lý do; máy tính rê chuột rồi bấm, điện thoại chạm chọn chỗ rồi chạm lần nữa hoặc nút Đặt; bấm món trong nhà để dời, Lật (món `xoay`), Cất kho; Thôi, Esc bỏ món đang cầm. Lưới đặt 4 ô.
  Điện thoại: chọn món thì thanh gọn nói "Bảng kho đóng, phòng dời lên cho dễ thấy. Chạm sàn đang thấy để chọn chỗ."; lúc bảng kho mở, loa thu gọn như khi mở bảng (`#gui.mo-bang`).
- Màn `nha` (nút Nhà): ai được vào (Bạn bè, Mọi người, Khoá cửa), TV (dán link YouTube hoặc mã video: youtube.com, youtu.be, shorts, live, embed; Phát, Tắt), mở Bạn bè để mời.
- TV (`tv.js`): khung `.tv-nha` ở giữa canvas cảnh và `#gui` (hộp thoại, HUD che lên TV; tên trên đầu nằm trên TV), trình phát thật 356x200 px thu vừa mặt tivi (`manHinh` của món); tivi đầu tiên đã đặt là TV của nhà.
  Người chơi đứng trước tivi (vẽ sau tivi) thì khung video bị khoét hộp thân người (`clip-path`), video không đè lên người.
  Chủ đặt video thì `S.nha.tv = { video, batDau: giờ chung }`, mọi máy phát ở (giờ chung - `batDau`) chia lấy dư độ dài video, lệch quá 3 giây thì tua; âm lượng theo Cài đặt "Nhạc nền".
  Trình duyệt chặn tự phát có tiếng thì hiện "Chạm để phát" và khung nhận chạm của chính trình phát YouTube; video không cho nhúng, bị xoá, sai mã thì báo và tắt (chủ tắt luôn cho khách).
  Đứng gần tivi đã đặt (dưới 70 ô tới hộp chân, chủ nhà) thì nút Trang trí thành "Bật TV" (icon TV) và mở màn `nha` phần TV; chạm thẳng vào tivi (ngoài lúc trang trí) cũng mở.
  Tên mình chồng lên hình một món nội thất thì mờ còn 35% (`.ten-nv.toi.nhuong`) để thấy món mà vẫn đọc được tên.
- Khách: "Tới nhà bạn" trong Bạn bè (bạn đang ở nhà mình, quyền cho phép) hoặc hộp "Qua nhà" khi được mời; đọc bảng `nha` để dựng nội thất và TV, máy chủ kiểm quyền và tối đa 8 người trước màn xe buýt; chủ đổi đồ, TV thì khách dựng lại, khoá cửa thì khách ra Bến Cây Gạo; chủ nâng cấp thì khách được mời ra.
- Kiểm tra tự động: `xomCau.nha` (`muaNha()`, `nangCap()`, `muaMon(id)`, `denNhaToi()`, `denNhaBan({ chu, ten })`, `datMon`, `catMon`, `kiemCho`, `datQuyen(q)`, `datVideo(link)`, `tiviDangDat()`, `dangO()`), `xomCau.tv.trangThai()` (video, trạng thái trình phát, giây đang phát và giây mong đợi), `xomCau.canh.T.M.nha`, `.idMang`.
- Camera trong nhà: hiện trọn căn nhà, đứng yên (mục 4, Map nhà).
- Giới hạn: HUD trên (chip map, thẻ người chơi, loa, tiền) vẫn che một phần tường sau khi nhà cao gần hết màn (nhà lá ở 1920x970, nhà lầu ở 844x390); thanh gọn khi cầm món ở 1920x970 nhà lá, 844x390 nhà lá, nhà lầu làm nhà tràn: khoảng 20-40 ô đầu tường và đáy sàn ra ngoài phần thấy; YouTube không tự phát trên iPhone và không phát nền; luồng trực tiếp có thể bị trình duyệt không mã giải báo lỗi nhúng; khách tin bảng `nha` nên chủ sửa code vẫn ghi được cấp, đồ tuỳ ý như mọi bản lưu tự khai.

### NPC động (`npc-dong.js`, dữ liệu `npc/npc-dong.json`)

Thiết kế đã duyệt và luật nhại người thật: `tai-lieu/thiet-ke/npc-dong.md`; định dạng dữ liệu: `npc/README.md` mục `npc-dong.json`.

- Lịch theo giờ chung (`suKien.bayGio`): NPC ra ở mọi mốc (`lechPhut` + `lechMapPhut[map]`) + k x `chuKyPhut`, dài tối đa `keoDaiGiay`; một map một NPC động một lúc.
  Mọi máy cùng lịch, không gửi gì qua mạng; đường đi và hậu quả tính riêng ở máy từng người (NPC đi tới người chơi của máy đó).
  Vào map giữa lượt thì NPC vẫn ra nếu lượt mới bắt đầu dưới 5 giây hoặc còn ít nhất 20 giây; mỗi lượt diễn một lần trên mỗi máy.
- Diễn viên: `canh.T.M.themNguoi({ ..., di: true, dong: true }, false)`, nhân vật pixel B mặc bộ `tp` riêng (cả gương mặt), không chặn đường, không bấm nói chuyện được, nhãn kiểu NPC (tên và vai, luôn hiện khi trong màn), bóng nói `.loi-noi` như người chơi (theo Cài đặt "Hiện chat").
  Hiện dần ở giữa vùng cổng gần nhất (mép map), đi thẳng vào chỗ đi được rồi theo A* (`canh.timDuong`; xe máy `canh.timDuongXe` trên lưới hộp xe), về thì ra lại cổng và mờ dần; `canh.js` gọi `npcDong.capNhatNguoi` cho người có `dong` (nhịp bước theo tốc độ).
- Năm nhân vật đi bộ (`diBo`): tới đứng cạnh người chơi (cách 46 ô ngang, đi theo khi người chơi đi), quay mặt nói câu chào lúc vừa thấy, câu thứ hai sau 4,8 giây, rồi về cổng; người chơi vừa câu được cá hay vừa sổng (20 giây, móc `ngheCau`) thì nói câu `noiKhi` của chuyện đó.
- Anh Bảnh (`chayXe`): xe máy `xe-may` chạy hết `tuyenXe` của map; thấy người chơi thì chào, người chơi đứng cách đường dưới 150 ô thì dừng 3 giây nói một câu rồi bốc đầu nhẹ (xoay cả xe quanh chân 0,16 rad trong 0,9 giây, chỉ ở hướng nghiêng, chéo).
- Tư Chích (`chichDien`): nhắm người chơi đang câu (lấy đà tới kéo; không cưỡi xe, không mở hộp thoại, cấp từ `capToiThieu` trở lên, đã xong chuỗi người mới), không thì người câu giả đang câu gần người chơi nhất, không có ai thì chích cá một mình ở mép nước gần người chơi; chọn lại mỗi 0,8 giây.
  Tới cách `tam` ô thì cầm cần chích điện (`kieuCan` `chich-dien`, tư thế `cho`), tia điện từ ngọn cần sang thân người bị giật 0,75 giây, tiếng `chichDien`.
  Người chơi bị giật: `cauCa.huyCau({ giuMoi: true })` (mất lượt câu đang dở, cá đang kéo sổng; không mất mồi, xu, cá trong giỏ), khoá điều khiển `khoaGiay` (`npcDong.khoa()` chặn trong `coDieuKhien`, phím Space, X, nút câu, nút xe), rung màn `rungGiay` (dời `#san` và `#the-gioi` tối đa `rungPx` px thiết bị), run người (`NhanVat.giatDien` của `rig-nhan-vat.js`: run ngang, nảy, tay giật, mặt ngạc nhiên, tia lách tách quanh thân), chữ bay, loa phường.
  Người câu giả bị giật: run người, thu cần nghỉ (`cauCa.nghiNguoiGia`), loa phường; giật xong hắn nói câu thứ hai rồi chạy ra cổng (`tocDoChay`).
- Ba Chọi (`biDi`): chỗ nhảy là mép nước câu được cách người chơi 60 tới 200 ô (gần 110 ô, trong màn được ưu tiên, đi tới được từ cổng), điểm rơi là nước câu được ngay ngoài mép (tối đa 90 ô); chạy từ cổng gần chỗ nhảy, hai công an vào sau 1,5 và 2,4 giây chạy theo, người thứ nhất hô khi thấy trên màn.
  Nhảy theo vòng cung 0,75 giây, chúi người về phía nước; rơi xuống thì bọt toé, bốn vòng gợn nở to (lớp nước, `canh.themVeNuoc`), tiếng `nhayNuoc`, vệt gợn bơi đi 4 giây, loa phường.
  Nước động: phao rơi trong `banKinh` ô quanh điểm rơi trong `giay` giây thì thời gian chờ nhân `heSoCho` (`npcDong.heSoCho(phao)` nhân vào moc `heSoCho` của `choi.js`); phao đang chờ trong vùng lúc rơi thì cá chạy (`cauCa.caChay`, chọn con khác với thời gian chờ mới); người câu giả trong vùng thu cần nghỉ 6 tới 14 giây; mặt nước trong vùng có gạch gợn trắng xen màu bùn nhạt, thưa dần ở 20 giây cuối.
  Công an tới mép nước đứng 3 giây (người thứ hai nói câu của mình) rồi về cổng.
- Kiểm tra tự động: `xomCau.npcDong` (`trangThai()`: lượt đang diễn, diễn viên, vùng nước động, đang khoá; `lich(map)`: lượt được diễn lúc này; `heSoCho(phao)`; `khoa()`).

## 7. Lưu tiến trình

- Khoá `localStorage`: `xom-cau:choi:v1`; lưu mỗi 2 giây khi có thay đổi, khi bán, khi câu được và khi rời trang.
- Nội dung là trạng thái `S` của `gui-man.js` (xu, giỏ, sổ cá, đồ, cần, cấp nâng của từng cần `capCan` `{ id cần: cấp }`, mồi, cài đặt, map, chỗ đứng, nhiệm vụ `nguoiMoi` và `viecNgay`, danh hiệu đang đeo `danhHieu`, đã có `danhHieuCo` và bộ đếm `demDanhHieu`, gợi ý đã biết `daBiet`, bể cá `beCa` `{ bac, ca: [{ id, cm, luc }] }`, mốc sổ cá đã nhận `soCaNhan` `{ map: [khoá mốc] }`, ly đang uống `doUong` `{ id: giây còn lại }`, đơn bà Sáu `donHang` `{ ngay, ds: [{ id, heSo, giao }], du }`, thú cưng `thuCung` `{ co, dang, ten, no, demCa, tim, doAn }`, xe `xe` `{ co, dang, cuoi }`, nhà riêng `nha` `{ cap, noiThat: [{ id, x, y, lat }], tv, quyen }` hoặc null, kho nội thất `khoNoiThat` `{ id: số món }`), các `Set` lưu thành mảng; bản lưu cũ có `capCan` là một số chung thì thành cấp của Cần Tre. Đang ở trong nhà thì `map` là `nha`.
- Chỗ đứng lưu kèm `kieu: "o"` khi đứng trên map lưới ô; bản lưu cũ (toạ độ px của Bến Cây Gạo cũ) hoặc toạ độ không đứng được thì đặt về `spawn`, xu, cá, đồ giữ nguyên.
- Góc nhìn cố định Xa: `caiDat.gocNhin` luôn 0; giá trị lưu cũ (1 của Vừa, 2, 3 của Gần, Sát; 100, 120, 150, 200 của bản rất cũ) về 0.
- Lưu đám mây (`luu-may.js`, chi tiết và luật gộp ở `choi-chung/README.md` mục Lưu đám mây và giữ tài khoản): cùng nội dung đó ghi vào bảng `ban_luu` của Supabase (RLS: chỉ chủ đọc, ghi).
  - Lúc mở game, có phiên đăng nhập thì đọc bản trên máy chủ trước khi nạp (chờ tối đa 3 giây): máy không đổi gì từ lần đồng bộ trước thì lấy bản trên máy chủ, cả hai cùng đổi thì gộp; bản cũ chỉ ở máy thì đẩy lên lần đầu.
  - Đẩy lên khi đổi map, khi giỏ vơi (bán cá, thả vào bể), mỗi 3 phút nếu có đổi, khi tab ẩn, khi có mạng lại, khi đóng tab; ngoại tuyến thì chỉ lưu máy, có mạng lại thì đẩy.
  - Gộp ba chiều (bản máy, bản máy chủ, bản đồng bộ lần trước): xu và số đếm cộng phần đổi của hai bên, giỏ và bể đếm từng con (con mới câu ở đâu cũng giữ, con đã bán ở đâu thì bỏ), tập hợp lại, kỷ lục lấy lớn hơn, còn lại theo bản đổi sau cùng.
  - Meta đồng bộ ở `localStorage` khoá `xom-cau:choi:may` (người dùng, phiên bản, bản gốc).
- Kinh tế máy chủ (`kinh-te.js`, `choi-chung/README.md` mục Kinh tế máy chủ): khu đã bật thì xu, giỏ cá, sổ cá, đồ do máy chủ giữ; lúc mở game `kt_vao` chạy song song với đọc bản lưu (chờ tối đa 3 giây), ảnh kinh tế của máy chủ đè phần kinh tế của bản lưu trên máy.
  - Câu: phao rơi thì `cau-ca.js` xin vé qua móc `xinVe` (máy chủ gieo loài, cm), lúc chờ vé phao nổi chưa cắn; cá bỏ đi, chậm tay, giật sớm dùng tiếp vé; cá lên gửi `xong_cau` (con cá trong giỏ mang `k` = id vé), đứt dây, sổng, huỷ thì `xongVe`.
  - Bán, thả, mua mồi, cần, đồ: `gui-man.js` tính trước để hiện ngay rồi gửi lệnh (`gui`); nâng cần chờ máy chủ gieo thành/hỏng.
  - Quán nước, thú cưng, xe (`quan-nuoc.js`, `thu-cung.js`, `xe.js`): gọi ly, đón thú, mua hạt, cho ăn, mua xe tính trước rồi gửi `goi_nuoc`, `mua_thu`, `mua_hat`, `cho_an`, `mua_xe` qua `G.gui`.
    Ly đang uống và thú no hết hạn theo giờ thật của máy chủ; ảnh kinh tế trả giây còn lại, đồng hồ ly ở máy đếm cả lúc ẩn tab.
    Mèo xin cá gửi `thu_xin_ca` để máy chủ bỏ đúng con đó khỏi giỏ.
    Thú nhặt đồ (chó, gà, vịt): tới lượt thì gửi `thu_nhat`, máy chủ tính số lượt theo giờ thật từ lần nhặt trước (tối đa `kinhTe.thuNhat.toiDa`), gieo món rồi máy mới báo.
  - Đổi rác (`viec-npc.js`): gửi `doi_rac`, chờ máy chủ bốc quà rồi mới hiện kết quả.
  - Nhà, nội thất (`nha.js`): mua nhà, nâng nhà, mua món tính trước rồi gửi `mua_nha`, `nang_nha`, `mua_noi_that` (NPC của chợ đang mở); đang ở nhà mà nâng thì chờ máy chủ nhận mới dọn sang nhà mới.
    Máy chủ giữ `nha.cap` và `noiThatCo` (số món đã mua); kho ở máy là đã mua trừ đang bày, tính lại sau mỗi ảnh (`khiAp` gọi `nha.apKinhTe`), món bày quá số đã mua thì bỏ.
    Bày, cất, TV, quyền vẫn ở máy; bảng nhà ghi qua `ghi_nha` để máy chủ chặn bày món chưa mua.
  - Bể cá (`be-ca.js`): thả, đem ra, nâng bể tính trước rồi gửi `tha_be`, `ra_gio`, `nang_be` theo `k` của con cá.
  - Đơn bà Sáu (`don-hang.js`): máy chủ bốc đơn (`don_hom_nay`, màn hiện "Bà đang lựa đơn" lúc chờ); giao tính trước rồi gửi `giao_don`, máy chủ trả xu và thưởng đủ đơn một lần.
  - Thi câu Hồ Son (`su-kien.js`): `xong_cau` ghi điểm từ con cá có thật; bảng đọc `bang_thi_cau` (4 giây một lần lúc bảng hiện, ngay sau mỗi con cá thi, khi người cùng map báo `tc`), người câu giả của bảng do máy chủ sinh, tên đặt theo băm vòng (`ten-nguoi-gia.js`) nên mọi máy cùng tên.
    Hết vòng thì máy có điểm gửi `nhan_thuong_thi`, máy chủ xếp hạng, trả thưởng một lần, `S.thiCau` theo ảnh; điểm presence và người câu giả trên máy không tính.
  - Cá to hôm nay (`ca-to.js`) do `xong_cau` ghi, máy không gọi `ghi_ca_to`; loa toàn xóm (`loa-xom.js`) gửi sau khi lệnh đang xếp xong (`kinhTe.xongHang()`), vì máy chủ đòi vé câu được đúng con đó.
  - Việc, danh hiệu, sổ cá, quà (`nhiem-vu.js`, `danh-hieu.js`, `gui-man.js` `nhanSoCa`, `qua-tang.js`): xong bước, nhận việc ngày, bỏ qua hướng dẫn, nhận mốc sổ cá tính trước rồi gửi `nhan_viec`, `bo_qua_huong_dan`, `nhan_so_ca` (lệnh nhận gửi sau lệnh bán, mua của chính sự kiện đó); máy chủ đếm lại từ nhật ký.
    Ảnh trả về: `nguoiMoi`, `buoiDau`, `kheNut`, `viecNgay` do `nhiem-vu.js` tự trộn (`kinhTe.gop`): bước và việc đã nhận theo máy chủ, tiến độ `dem` giữ ở máy, bị từ chối `chua-xong` thì `dem` về số máy chủ đếm.
    Bước xong lúc máy chủ chưa bật (người mới chưa có phiên) thì gửi bù khi có ảnh; máy chủ từ chối thì theo bước của máy chủ.
    Danh hiệu do máy chủ xét sau mỗi lệnh; máy không tự trao, chỉ báo danh hiệu mới thấy trong `danhHieuCo` của ảnh.
    `mapDaDen` máy chủ ghi khi vào map (ghế `cho_ngoi`).
    Quà quản trị gọi `nhan_qua(khu)`, máy chủ cộng, máy chỉ báo.
  - Mất mạng: quăng câu báo "Mất mạng, chưa câu được", lệnh khác báo lỗi và số về theo ảnh của máy chủ lần sau; không xếp hàng lệnh.
  - `xomCau.kinhTe`: `bat`, `sanSang`, `vao()`, `lenh(tên, tham số)`, `doc(tên, tham số)` (đọc không xếp hàng), `xongHang()`, `thongKe()` (thời gian 50 lệnh gần nhất); `?xu=N` chỉ còn khi máy tự tính.
- Tài khoản (`tai-khoan.js`, chi tiết và an toàn mật khẩu ở `choi-chung/README.md` mục Tài khoản): người mới thấy trang Đăng nhập trước (mục 6, Màn tải và cổng vào), "Chơi ngay" là chơi khách không cần đăng ký; Cài đặt, dòng **Tài khoản**, nút **Đăng ký / Đăng nhập** mở màn đăng ký tên (3-24 ký tự `a-z 0-9 _`) + mật khẩu (từ 8 ký tự), không email; đăng ký giữ nguyên UID nên tiến trình, bạn bè, bể cá giữ nguyên; máy khác đăng nhập bằng tên đó, tiến trình khách trên máy đó gộp vào tài khoản; **Đăng xuất** lưu lên máy chủ trước rồi về trang đăng nhập.
- Cài đặt (Esc) có "Chơi lại từ đầu" (xác nhận rồi xoá bản lưu ở máy và trên máy chủ).

## 8. Kiểm tra tự động (`window.xomCau`)

- `xomCau.san`: đã dựng xong; `xomCau.logLoi`: danh sách lỗi (rỗng là tốt); `xomCau.trangThai()`: map, vị trí, bước câu, lực đang nạp (`luc`), trận kéo (`tien`, `cang`, `pha`), s, khung nhìn.
- `xomCau.canh` (cảnh: `napMap`, `datViTri`, `diToi`, `phim`, `ganNuoc`, `tl`), `xomCau.cauCa` (`cau.buoc`, `nhanNut`, `thaNut`, `batDauCau`, `huyCau`, `lucNap()`, `tranKeo()`), `xomCau.G` (`mo(màn)`, `dong()`), `xomCau.S`, `xomCau.nv`.
- `xomCau.epCa(id)`: ép con cá kế tiếp (chọn lúc phao rơi); `xomCau.chonCa(map, nuoc, { dep })`: chọn loài như lúc phao rơi với mồi, cần đang dùng (thử tác dụng mồi, cùng `?caMap`); `xomCau.ngheCau(f)`, `xomCau.nhatKyCau`: móc và nhật ký đổi bước câu (mục 6, Vòng câu); `xomCau.luuNgay()`: lưu ngay.
- `xomCau.choiChung` (chơi nhiều người): `nguoiThat()`, `bieuCam(id)`, `denMap({ map, ten })`, `mang` (`ketNoi`, `map`, `thongKe()`); `xomCau.taiKhoan`: `nguoi()` (`{ id, tenDangNhap, anDanh }`), `capNhat()`; `xomCau.luuMay`: `trangThai()`, `day(lyDo)`; `xomCau.quaTang.lan()`: đọc quà, công tắc ngay (không chờ 5 phút).
- `xomCau.suKien` (sự kiện theo map): `bayGio()`, `trangThai(id)`, `bangThi()`, `locLoai(map, ds, phao)`, `heSoCho(id, phao)`; `xomCau.caTo`: `veBang()` (vẽ lại thẻ Cá to hôm nay).
- `xomCau.banBe` (bạn bè, chặn): `ds()`, `laBan(phien)`, `biChan(phien)`, `taiLai()`.
- `xomCau.beCa` (bể cá): `sucChua()`, `hoSo()` (phần presence), `xem({ ten, phien, be, bs })`, `caDangBoi()` (cá trong bể đang mở: id, cm, toạ độ px CSS, hướng); `xomCau.cauCung`: `ban()` (tên người thật đang câu cùng hoặc null), `heSo()` (0,9 hoặc 1).
- `xomCau.conNuoc` (`trangThai()`, `locLoai(map, nuoc, ds, pha?)`, `muCm(map, nuoc, pha?)`), `xomCau.loaXom` (`gui(id, cm)`, `nhan(tin)`), `xomCau.noiNhanh` (`phim(e)`, `dangMo()`); ép con nước `?conNuoc=<giây>`.
- `xomCau.quanNuoc` (`heSo(loai)` hệ số đang có của một loại tác dụng, `apCan(c)` chỉ số cần sau đồ uống, `dangUong()` `{ id: giây còn lại }`), `xomCau.donHang` (`don()` đơn hôm nay, `coViec(npc)` NPC có đơn chưa đủ).
- `xomCau.NV` (nhiệm vụ: `buocHienTai()`, `viecHomNay()`, `su(loai, du)`, `kiemNgay()`, `boQua()`), `xomCau.amThanh` (`trangThai()`, `doThu(tên)`, `phat(tên)`).

Cách kiểm đợt cải thiện 1 (việc B: người mới, việc ngày, HUD, âm thanh): trình duyệt không giao diện, 1920x970 DPR 1,25 và 844x390 DPR 3 (cảm ứng, `isMobile`), bản lưu trống ở hai origin riêng:

- đi hết chuỗi Ông Ba bằng thao tác thật (bấm, chạm Ông Ba, nút trong hộp thoại, câu 3 con qua minigame bằng phím Space, bán, mua mồi, mở Sổ cá qua nút Túi trên điện thoại), F5 giữ bước đang làm; bỏ qua hướng dẫn ở một bản lưu khác; hoàn thành và nhận thưởng việc "Sắm mồi"; giả qua ngày (`S.viecNgay.ngay` hôm qua, `NV.kiemNgay()`) thì loa đọc tin việc mới;
- loa: số tin chưa đọc tăng, dải loa giữ tin mới nhất, mở màn Loa thì về 0; bảng tin lọc đúng loại; gợi ý đúng thiết bị và tắt khi đã biết; nhãn không chồng; chõng tre mờ khi đứng sau (alpha 0,5), đứng trước thì 1;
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

- Bản lưu cũ đứng ở Ao Làng vào lại ở spawn Bến Cây Gạo, giỏ và sổ cá giữ nguyên; đi cổng phải Bến Cây Gạo sang Phố Cầu Son (màn xe buýt "Đang tới Phố Cầu Son...", xuất hiện ở (80, 340) quay phải), đi cổng trái phố về Bến Cây Gạo (xuất hiện ở (1400, 390) quay trái), đi nhanh bằng Bản đồ (tới spawn (1060, 560)).
- Câu ở 5 loại nước, mỗi chỗ 6 lần (đọc `cau.nuoc`, `cau.loai` khi phao đã rơi): hồ, quanh đảo (đứng Cầu Son và đảo), đài phun (sân đá dưới thành bồn), sông, sông sâu (sàn bến tàu và Cầu Phố) đều ra đúng nhóm cá của loại nước đó; câu đủ vòng một con Cá Chép ở hồ (giật, kéo nhả theo lực căng, cá vào giỏ, kỷ lục).
- Bấm Anh Tuấn trên cảnh: đi tới, mở hộp nói chuyện, "Xem hàng" mở Tiệm đồ câu (Cần câu, Mồi câu); 9 NPC đều nói chuyện được, cửa hàng đúng thẻ (cô Mai Trang phục, cô Ba Mồi câu, bà Sáu Bán cá; chú Bảy, bé Na, chị Hai, ông Tư, bác tài không có nút Xem hàng).
- Cổng Xe khách báo "Sắp mở", không chuyển map; đi xuống Cầu Phố dừng ở y 993 trước rào; tàu buýt sông (ép đồng hồ trang): giây 6 ở x 1756, giây 31 ở x 756, giây 46 và 61 đậu ở bến (x 410), giây 73 ở x 276, giây 81 ở x -44, từ giây 85 ẩn.
- Sổ cá ghi 1/32 loài, 2 tab (Bến Cây Gạo 0/11, Phố Cầu Son 1/21); Bản đồ 3 thẻ, Đồi Thông khoá "Sắp mở"; `xomCau.logLoi` rỗng, không lỗi trang; không còn tải `map/vat-cu/atlas.json`.

FPS Phố Cầu Son so với Bến Cây Gạo, `?nguoi=25`, đổi map xen kẽ ba lượt, mỗi lượt 5 giây đứng yên rồi 5 giây đi, `requestAnimationFrame` và thời gian CPU mỗi khung đo quanh ticker Pixi (máy đang bận vì nhiều terminal chạy trình duyệt nên fps dao động, so CPU mỗi khung):

| Cỡ | Bến Cây Gạo (đứng yên / đi) | Phố Cầu Son (đứng yên / đi) |
| --- | --- | --- |
| 1920x970, DPR 1,25 | 78, 79, 78 / 66, 74, 86 fps; CPU 4,8 đến 5,9 ms | 87, 76, 95 / 94, 73, 88 fps; CPU 5,0 đến 6,2 ms |
| 844x390, DPR 3 | 89, 69, 90 / 96, 86, 79 fps; CPU 4,4 đến 5,6 ms | 93, 90, 58 / 92, 101, 28 fps; CPU 4,2 đến 6,4 ms (lượt cuối 14 ms lúc máy bận) |

- Phố Cầu Son nặng ngang Bến Cây Gạo (178 vật, 8 mảnh nền, 25 người câu giả cộng 9 NPC); các lượt thấp trùng lúc máy bận.

Kiểm khi ghép Đồi Thông Thác Bạc (Chromium không giao diện qua CDP, 1920x970 DPR 1,25 và 844x390 DPR 3, `?dev=1&mang=0`):

- Đi cổng "Xe khách" của phố (màn xe buýt "Đang tới Đồi Thông Thác Bạc...", xuất hiện ở (1180, 660) quay trái), đi vào biển xe khách mép phải đồi về phố (xuất hiện ở (1568, 531) quay trái, phố ảnh duyệt 1659x948), đi nhanh bằng Bản đồ (bấm "Đi nhanh tới" thật, tới spawn (1180, 690)).
- Rà lại (đợt KT): ép `?suKien=ca-hoi-vuot-thac:20`, cá hồi chỉ hiện trong giờ (đếm theo `xomCau.suKien.caNhay()` 70 mẫu: 0 con ngoài giờ, 1 tới 3 con trong giờ), đổi map thì huỷ; phím H ở đồi đi tới bác tài (1208, 626), không chạm cổng, bán hết 4 món đúng tổng giá chợ (9.651 xu).
- Câu ở 4 loại nước (đọc `cau.nuoc`, `cau.loai` khi phao đã rơi): bờ vực ra `vuc-thac`, bờ suối, đá kê (490, 567) và cầu treo (455, 706) ra `suoi`, cầu gỗ chữ T ra `ho-thong`, bè cá ra `be-ca`, mỗi chỗ đúng nhóm cá; đi qua cầu treo (330 tới 610) và qua đá kê (410 tới 575, không vòng qua cầu treo) hai chiều.
- Ép sự kiện `?suKien=ca-hoi-vuot-thac:90`: chip "Cá hồi vượt thác · còn 1:22", `locLoai` trong giờ có Thần Thác Bạc và Cá Hồi Vân `heSo` 3, ngoài giờ không có Thần Thác Bạc; bot câu đủ vòng một con Thần Thác Bạc 122 cm ở vực trong giờ (vào giỏ, mở trong Sổ cá).
- Bấm cô Hoa: nói chuyện, "Xem hàng" mở Vườn dâu cô Hoa (mồi dâu 60 xu); 6 NPC hiện tên và nói chuyện được.
- Vật động đổi khung (`thac-bac`, `bot-thac`, `suong-thac`, `lua-trai`, `khoi-lua-trai`), con vật đi (ngựa, sóc, bướm, chuồn chuồn); camera đứng ở đáy hồ (300, 1340) và ở vực (610, 400) dừng đúng mép map, không dải trống; 25 người câu giả đứng dọc bờ vực, suối, hồ, cầu gỗ, bè và đi lại giữa các điểm đến.
- Sổ cá 42 loài, 3 tab (Đồi Thông Thác Bạc 0/10); Bản đồ 3 thẻ (Đồi Thông: Sổ cá, Gợi ý Cấp 5, Hợp Cần Máy); `xomCau.logLoi` rỗng ở Đồi Thông, không request 4xx.

FPS Đồi Thông so với Phố Cầu Son, `?nguoi=25`, đổi map xen kẽ (5 giây đứng yên rồi 5 giây đi), `requestAnimationFrame` và thời gian ticker Pixi mỗi khung; lúc đo máy bận 78% CPU (34 tiến trình trình duyệt của các terminal khác) nên fps thấp và dao động mạnh, chỉ so được hai map với nhau:

| Cỡ | Phố Cầu Son (đứng yên / đi) | Đồi Thông Thác Bạc (đứng yên / đi) |
| --- | --- | --- |
| 1920x970, DPR 1,25, 3 lượt | 14, 12, 14 / 9, 19, 12 fps; 13 đến 21 ms đứng, 24 đến 29 ms đi | 7, 20, 28 / 11, 9, 7 fps; 17 đến 19 ms đứng, 21 đến 35 ms đi |
| 844x390, DPR 3, 2 lượt | 64, 19 / 23, 10 fps; 4 đến 18 ms đứng, 15 đến 35 ms đi | 25, 19 / 15, 16 fps; 17 đến 19 ms đứng, 27 đến 28 ms đi |

- Đồi Thông nặng ngang Phố Cầu Son (212 vật, 9 mảnh nền, 5 vật động nhiều khung, 10 con vật, 25 người câu giả cộng 6 NPC); cần đo lại lúc máy rảnh.

## 9. Chỗ còn yếu

- Hai bộ hình học và va chạm cùng tồn tại (`hinh-hoc.js` cho map cũ, `hinh-hoc-o.js` cho map lưới ô), `canh.js` và `cau-ca.js` có nhánh theo kiểu map; gọn lại khi Ao Làng, Bờ Sông lên v2. Vòng câu mới (lực quăng, kéo) chưa chạy thử trên map cũ vì hai map đó đang ẩn khỏi game; bóng cá chỉ có trên map lưới ô.
- Phố Cầu Son: thuyền vịt, tàu buýt sông, bồ câu là hình tĩnh của ảnh đã duyệt (không chạy, không bay); chưa có cá chép quẫy, liễu đung đưa, loa báo "Thi câu Hồ Son"; nước `quanh-dao` chỉ cách đảo, Cầu Son 40 ô nên phải đứng trên cầu, đảo và quăng gần. Lớp che cột đèn tách theo màu từ ảnh nên vài đèn dính chút lá liễu, bụi hoa sát bên (mờ cùng đèn khi người đi sau).
- Quán nước, đơn bà Sáu: nhân vật không cầm ly khi uống; đơn bốc ngẫu nhiên ở máy (hai người cùng ngày khác đơn); đơn chỉ đặt loài ở map đã tới nên người mới ở Bến Cây Gạo chỉ thấy cá Bến Cây Gạo. Mốc sổ cá ghi kèm danh hiệu nhưng danh hiệu trao theo luật riêng, nên có thể đã có danh hiệu trước khi nhận mốc.
- Đồi Thông Thác Bạc: ngựa của chú Ba chưa cưỡi được, anh Kiệt chưa bán đồ cắm trại (chỉ nói chuyện); Cá Mương ra khoảng nửa số cá ở hồ thông, bè cá; cá hồi nhảy ở chân thác nên đứng ở bờ nam vực trên điện thoại thì dải loa, hàng chip che mất, đứng bờ đông, bờ tây vực mới thấy rõ; FPS chưa đo lúc máy rảnh.
- Vòng câu: chưa thử bằng tay người thật trên điện thoại thật; độ khó và kinh tế đo bằng bot và mô phỏng (mục 6), người chơi thật có thể thấy cá Hiếm khó hơn bot nhiều. Cửa sổ giật cá Thần Thoại 0,5 giây có thể quá gắt trên điện thoại có độ trễ chạm.
- Bảng kéo đặt theo hướng quay (quay lên thì dưới chân) chứ không theo chỗ phao thật; phao lao ngang lúc cá giãy có thể chạm mép bảng ở màn rất hẹp. Nền giấy của khung gỗ mỏng (`khung-go-mong.png`) hai tông trên dưới nên hàng "Dây" sẫm hơn hàng "Cá".
- Nâng cần theo từng cần (`nangCap` của cần trong `vat-pham/du-lieu.json`, `S.capCan`): mỗi cấp chỉ thêm 5% Độ bền; thanh "Độ bền" ở màn Cần câu hiện số sau nâng (thanh đầy ở 100, chữ vẫn ghi đúng số), các thanh khác không đổi theo cấp.
- Bể cá: cá bơi theo điểm đích ngẫu nhiên, không tránh nhau nên đôi khi chồng lên nhau; "Chụp bể" chỉ tải ảnh canvas (không khung gỗ, không tên chủ bể), chưa thành thẻ khoe 1080x1350 có QR như thẻ cá; bể chỉ là màn GUI, chưa có góc bể trong nhà trên map. Câu cùng bạn chỉ đo khoảng cách (người kia không cần đang câu), chưa có thưởng riêng ngoài cắn nhanh.
- Con nước chỉ đổi gạch gợn trên sông, chưa có mực nước lên xuống, viền ướt bờ; hàng chip trên trái điện thoại đã khá dài (map, phòng, bạn bè, sự kiện, con nước, câu cùng bạn). Loa toàn xóm chưa có loài Thần Thoại ở map đang mở để thử bằng cá thật.
- Diễn viên mềm đứng trên cảnh pixel: canvas cỡ px thiết bị nặng hơn canvas cỡ ô (844x390 DPR 3: 2532x1170 px mỗi khung); chưa đo FPS trên điện thoại thật, chưa giới hạn độ phân giải vẽ (giới hạn chỉ được khi s chia hết, nếu không map hết phóng nguyên lần).
- Rig xoay mảnh nên chân tay lúc đi, quăng, kéo xoay góc lẻ (mịn, không nhảy hàng pixel); tay cầm cần là xương của rig.
- Bóng dưới chân dùng blend `multiply`: mỗi diễn viên ngắt một lô vẽ của Pixi (khoảng 2 lần vẽ thêm mỗi người); chưa đo FPS trên điện thoại thật với map đông người thật.
- Danh hiệu "Bạn Câu Chí Cốt" tính mọi người chơi thật cùng map là bạn (chưa dùng danh sách bạn bè).
- Link mời tìm người mời theo tên (phiên mạng đổi mỗi lần mở trang): hai người trùng tên thì có thể đứng cạnh nhầm người; người mời vào map sau 20 giây thì không dời chỗ.
- Web Share: một số ứng dụng nhận ảnh qua bảng chia sẻ bỏ phần chữ (link mời), nên link còn nằm trong mã QR trên ảnh; mã QR mới kiểm bằng OpenCV trên ảnh xuất, chưa quét bằng camera điện thoại thật.
- 1366x657 ở DPR 1 theo công thức ra s = 1, người chỉ cao 57 px; đã bỏ cấp Gần (s = 2) nên không phóng to hơn được.
- Cá trong cảnh của các con sửa tay trên x1 (`SUA_X1`) mang nét sheet AI gốc, thiếu hoa văn, râu sửa tay (`sinh-vat/README.md`).
- Phao rơi: khoảng 98,5% nằm trọn trên nước; còn lại ở chỗ nước hẹp thì hình phao đè lên mép bờ một chút. Phao mịn không bị nước che (nằm trên cả gợn nước và cá).
- NPC đứng yên (rig không có tư thế rót chè, vá lưới, đánh cờ, chăn trâu); người đi lại không né nhau và không né người chơi.
- Màn xe buýt luôn hiện ít nhất 1,5 giây kể cả khi map đích đã có sẵn (cố ý, để khó nhảy map liên tục); xoay màn hay đổi cỡ cửa sổ giữa lúc đang chạy thì cảnh xe không tính lại cỡ tới lần chuyển sau; hai màu trời và mặt đường quanh cảnh ghi cứng trong `choi.css` theo hàng trên cùng, dưới cùng của ảnh.
- Bỏ ảnh map cũ khi chuyển map nên quay lại map vừa rời phải tải lại ảnh (trình duyệt có bộ đệm HTTP nên thường nhanh).
- Hộp nói chuyện chưa có tư thế hay biểu cảm của NPC, chưa có trao đổi đồ; nhiệm vụ mới có chuỗi người mới và việc ngày, chưa có chuỗi việc riêng của từng NPC (định dạng đã chừa: `npc/README.md`).
- Người mới, việc ngày: chuỗi người mới chỉ ở Bến Cây Gạo; chưa có bảng hướng dẫn là vật trên map (thiết kế mục 3), bước đầu chỉ có gợi ý cách đi; việc ngày gieo theo ngày nên ai cũng cùng 3 việc, kho mới 10 việc; việc "Cá mương cá ruộng" cần đứng gần mương, ruộng lúa ở góc trên phải Bến Cây Gạo.
- Mũi tên chỉ đích: ra nước câu thì chỉ chỗ đứng câu được gần điểm của bước nhất, không xét chỗ đó có người đứng chưa; ngoài màn chỉ có 8 hướng nên lệch tối đa 22,5 độ; đích ở map khác thì chỉ chip bản đồ.
- Người đi lại (người câu giả) vẫn đi ngang bến đá, chỗ xuất hiện, chỉ không dừng ở đó; tên người câu giả có 10 x 20 tổ hợp trừ tên NPC, đủ cho tối đa 80 người không trùng.
- Ảnh check-in chụp lại stage Pixi nên không có nhãn tên, bóng nói, chữ bay; chụp ở map chưa có cảnh thác vẽ sẵn thì ảnh là cảnh đang đứng.
- Không đứng khít người thật: chỉ xét lúc mình dừng chân hoặc bấm mặt nước; hai người tới cùng lúc thì cả hai cùng bước; chỗ quá chật (không có chỗ trống trong khoảng 3 lần 56 px cũ) thì vẫn đứng khít; người dùng bản game cũ không tự bước.
- Lời NPC khi xong bước hiện ở bóng nói trên đầu NPC: NPC ở mép trên màn thì bóng nói có thể đè dải loa hay chữ "Xong" trong vài giây.
- Âm thanh mới thử trên trình duyệt không giao diện (AudioContext chạy, đo đỉnh và RMS từng tiếng bằng OfflineAudioContext), chưa nghe thử trên loa điện thoại thật; iOS chỉ mở tiếng trong thao tác chạm đầu tiên.
- Map cũ còn mép mềm tối đa 1 px thiết bị, khi camera trượt nhìn kỹ thấy mép hơi "lăn tăn".
- Tủ đồ mở ở mép phải có thể che NPC đứng bên phải màn hình; 1568x712 DPR 1,25 cho n = 2, k = 0,8 (như bản GUI pixel cũ) nên chữ HUD nhỏ (chữ phụ 9,6 px CSS).
- HUD và hộp thoại điện thoại kiểu pixel dựng lại theo số đo của bản GUI mịn; HUD điện thoại đo được khoảng 18,7% màn ở 844x390 (có khung theo dõi việc, nút loa, nút biểu cảm, mũi tên); khung pixel vẫn x2 nên khung tre hộp thoại chiếm nhiều chỗ hơn bản mịn.
- Trên giả lập điện thoại, worker giải mã ảnh của Pixi treo nên game tắt worker (`preferWorkers: false`); chưa thử trên điện thoại thật, chưa thử chạm thật (chỉ gọi hàm và bấm chuột).
- Toàn màn hình trên iPhone chỉ có khi cài vào Màn hình chính: trong Safari hay Chrome iOS vẫn có thanh công cụ (hạn chế của WebKit, không có cách gọi từ trang). Lớp phủ xoay ngang không thể khoá hướng ở iOS, chỉ nhắc.
- Cần, dây, phao nằm ở lớp mịn đè lên cảnh nên không tự bị che; `capNhatLopMin` xếp mọi việc vẽ theo y và "xoá" phần vật, người nằm trước phủ lên (`destination-out`).
- Lớp mịn ở DPR 3 chỉ 2 px bitmap mỗi px CSS (phóng 1,5 lần bởi trình duyệt): nét mềm hơn một chút so với DPR 3 đủ; chưa thử trên điện thoại thật.
- FPS chỉ đo trên trình duyệt không giao diện (trần 100 Hz); mỗi người pixel là tới 14 sprite từ atlas từng món, số người tăng thì số lần vẽ tăng theo.
- Máy chủ tĩnh `python -m http.server` không gửi header chống cache nên cần Ctrl+F5 sau khi đổi ảnh.
- Chơi nhiều người: rớt mạng không báo thì người khác thấy rời sau khoảng 60 giây; chat có giới hạn ở máy chủ nhưng đi lại, biểu cảm thì chưa, chưa có CAPTCHA, chưa có cấm chat tự động và trang quản trị báo cáo; chặn chỉ lọc ở máy người chặn; hồ sơ, cá, điểm thi câu và cá to nhất hôm nay do máy gửi tự khai (máy chủ chỉ kiểm loài, cỡ), mỗi máy tự trao thưởng thi câu cho mình (chi tiết `choi-chung/README.md`).
- Nhãn dưới nút HUD ẩn ở HUD gọn của máy tính (`#gui.gon`, ví dụ 1366x657) vì không đủ chỗ; trên điện thoại nhãn hiện trong bảng Túi.
- Font Baloo 2, Nunito, Be Vietnam Pro tải từ Google Fonts (`tokens.css`); mạng chặn `fonts.gstatic.com` thì chữ rơi về font hệ thống (vẫn nét nhưng khác kiểu, bề rộng đổi nên bố cục xê dịch). Chưa tự lưu font trong repo.
