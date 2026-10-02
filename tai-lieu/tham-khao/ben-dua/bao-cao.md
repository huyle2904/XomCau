# Nghiên cứu ben-dua.vercel.app và đề xuất bước tiếp theo cho Xóm Câu

Ngày khảo sát: 2026-10-01.
Phạm vi: chỉ đọc, không sửa code, asset hay AGENTS.md của Xóm Câu.
Mọi ảnh trong thư mục này là ảnh chụp màn hình ở DPR 1 (1280x720) hoặc ảnh cắt nhỏ/thu nhỏ, chỉ để tham khảo, không phải asset gốc của ben-dua.
Không có file asset, âm thanh hay code gốc của ben-dua nào được lưu vào repo.

## 0. Tóm tắt nhanh

- Tên đầy đủ: "Bến Dừa Online" (tiêu đề trang: "Xóm Nước - Một mùa hè ở Bến Dừa"), game web nông trại và xóm quê miền Tây, có đăng nhập, nhiều người chơi, chat theo khu, câu cá (tiểu trò chơi canh vạch), xe, thú cưng.
- Câu hỏi chính: asset nhà, cây, nhân vật là ảnh do AI sinh ra (công cụ tên "ImageGen") rồi xử lý bằng script: nền trong suốt 1 bit, lọc nearest, ép bảng màu tối đa 80 màu (nhà) hoặc 32 màu (đồ nhỏ).
  Đây là bằng chứng trực tiếp trong bundle JS của game (mục 1.1), không phải gói asset mua sẵn và không phải vẽ tay từng pixel.
  Quy trình gần như trùng với quy trình Xóm Câu đang dùng (sheet AI, tách sprite, pixel hoá, bảng màu chung).
- Điểm khác biệt làm ben-dua trông đẹp và "đã" hơn không nằm ở công cụ vẽ.
  Nó nằm ở kiến trúc map: nền chia 4 lớp (nước, bờ, lối đi, đất), nhà và cây là sprite riêng đặt theo toạ độ, sắp xếp theo y, mái nhà tự mờ đi khi nhân vật đi sau, khối va chạm khai báo bằng số, camera Phaser bám nhân vật.
- Map của ben-dua không lớn: 1536x1024 (vườn, Hội An), 1448x1086 (chợ), 768x512 (nhà trong).
  Ở độ phóng mặc định 115% trên màn 1280x720, người chơi thấy khoảng 72% x 61% bề mặt map vườn.
- Đề xuất ưu tiên số 1: làm một bản chạy thử "map cuộn" cho Xóm Câu cỡ khoảng 3200x2140 px (người cao 100 px), nền ghép từ nhiều mảnh, camera bám nhân vật có kẹp mép, rồi tách nhà/cây thành sprite riêng.
  Chi tiết ở mục 6.

## 1. Asset nhà, cây, nhân vật của ben-dua được tạo từ gì

### 1.1 Bằng chứng trực tiếp: bảng kê asset trong bundle JS

Bundle chính của game: <https://ben-dua.vercel.app/assets/main-iwgQUEQi.js> (1,8 MB, không có source map: `.../main-iwgQUEQi.js.map` trả 404).
Trong bundle có sẵn bảng kê asset của "gói Hội An" (`hoi-an-assets-v1`), mỗi mục ghi như sau (trích nguyên văn một mục):

```text
{id:"lantern-shop",name:"Tiệm đèn lồng",category:"buildings",file:"sprites/lantern-shop.png",
 canvas:{width:256,height:288},bounds:{x:24,y:25,width:208,height:255},anchor:{x:128,y:280},
 source:"ImageGen redraw",raw:"raw/lantern-shop.png",transparency:"binary alpha",filter:"nearest",maxPalette:80}
```

Thống kê trên 18 mục có `source:"ImageGen redraw"` (tôi tách bằng regex từ bundle):

| Nhóm | Số mục | Cỡ canvas | maxPalette |
| --- | --- | --- | --- |
| buildings (nhà, quán, tiệm) | 7 | 256x256 đến 256x384 | 80 |
| landmarks (Chùa Cầu) | 1 | 512x288 | 80 |
| waterside (sàn câu cá, ghe tam bản, bậc đá) | 3 | 128x160 đến 192x160 | 80 |
| props (đèn lồng, giàn hoa giấy, ghế nhựa) | 7 | 32x40 đến 128x208 | 32 |

Tất cả có `transparency:"binary alpha"` và `filter:"nearest"`.
Mỗi mục có `anchor` ở giữa đáy sprite (ví dụ x:128, y:280 trên canvas 256x288) và `bounds` là hộp ôm sát vật thể.
Có thêm 10 mục `category:"existing"` ghi `source:"Original game sprite, byte-identical"`, kèm `original:"public/assets/pixel/tamarind-empty.png"` và `sha256`.
Nghĩa là gói Hội An dùng lại nguyên bản các sprite cây và đồ cũ của game, chỉ thêm 18 sprite mới.
Đường dẫn `public/assets/pixel/...` và `raw/...` cho thấy dự án là một dự án Vite có thư mục ảnh thô riêng, không công khai [SUY LUẬN: repo riêng tư, vì không có link GitHub trong bundle].

Diễn giải:

- "ImageGen" là tên công cụ sinh ảnh (nhiều khả năng là công cụ tạo ảnh của OpenAI hoặc của tác nhân lập trình mà tác giả dùng) [SUY LUẬN: file không ghi tên mô hình].
- "redraw" nghĩa là sinh lại từ một ảnh tham chiếu, giống cách Xóm Câu dùng ảnh chuẩn làm ảnh tham chiếu cho GPT Image.
- File `raw/<tên>.png` là ảnh thô trước xử lý, sau đó script cắt nền (alpha nhị phân), thu về cỡ canvas bằng nearest và ép bảng màu.

### 1.2 Bằng chứng từ chính các file ảnh game tải

Tôi tải tạm một số file về thư mục tạm để đo, sau đó đã xoá.
Số liệu đo bằng Pillow và NumPy:

| File (dưới `https://ben-dua.vercel.app/assets/`) | Cỡ | Chế độ | Số màu | Alpha nửa trong |
| --- | --- | --- | --- | --- |
| `pixel/actor-player-male.png` | 256x256 | P (bảng màu) | 252 | 0 |
| `pixel/mango.png` | 174x180 | P | 255 | 0 |
| `pixel/coconut-tall.png` | 150x180 | P | 253 | 0 |
| `pixel/house-wall.png` | 340x152 | P | 255 | 0 |
| `pixel/thatched-stilt-house.png` | 280x256 | RGBA | 128 | 0 |
| `pixel/wooden-three-bay-house.png` | 280x219 | RGBA | 128 | 0 |
| `pixel/tin-roof-farmhouse.png` | 280x238 | RGBA | 128 | 0 |
| `pixel/blue-shophouse.png` | 200x280 | RGBA | 128 | 0 |
| `pixel/ui-dialog.png` | 320x223 | P | 253 | 0 |
| `pixel/cow.png` | 70x49 | P | 255 | 0 |
| `ca-ban-dia-v1/sprites/ca-ro-dong.png` | 64x40 | RGBA | 15 | 0 |
| `maps/layered-v2/garden-land.png` | 1536x1024 | RGBA | 124 | 0 |
| `hoi-an-assets-v1/terrain/base.png` | 1536x1024 | RGB | 85 279 | không có alpha |

Kết luận từ số đo:

- Mọi sprite đều có alpha 1 bit (không có điểm bán trong suốt) và bảng màu 128 hoặc 255 màu: đúng chữ ký của bước "ép bảng màu + alpha nhị phân" trong bảng kê.
- Không có lưới pixel phóng to: tôi đo vị trí các cạnh màu theo chu kỳ k = 2 đến 8, tỉ lệ cạnh rơi đúng pha chỉ xấp xỉ 1/k (0,50; 0,33; 0,25...), và độ dài đoạn cùng màu trung vị bằng 1 px.
  Nghĩa là sprite không phải pixel art thấp phân giải phóng nguyên lần, mà là ảnh đã thu về cỡ cuối rồi ép bảng màu, mỗi pixel là một chi tiết riêng.
- Nhà ở đây là nhà Việt rất cụ thể (nhà sàn lợp lá, nhà ba gian mái ngói, nhà mái tôn cửa xanh, nhà phố xanh có mái hiên sọc): không thể là gói asset phương Tây có sẵn.
  Xem ảnh xem trước các sprite này ở file `nha-cay-mai-mo-di-sau-zoom200.png` và `nha-cay-cau-thang-zoom200.png` (chụp từ game đang chạy).
  Dấu hiệu "ảnh AI rồi xử lý": chi tiết mềm, viền tối dày đều, chi tiết nhỏ (ngói, lá, nan tre) không đều như tay vẽ pixel.
  Đây là nhận xét bằng mắt [SUY LUẬN].

### 1.3 Nhân vật

- Nhân vật người chơi là sheet 256x256 chia lưới 4x4 ô 64x64 (khai báo trong bundle: `"actor-player-male":{url:"/assets/pixel/actor-player-male.png",w:256,h:256,frameWidth:64,frameHeight:64}`).
- Hàng là hướng (khai báo `{down:0,left:1,right:2,up:3}`), cột là 4 khung đi.
- Đo bằng alpha: nhân vật cao 47 đến 50 px trong ô 64x64, chân nằm ở y = 59, rộng khoảng 28 px.
- Đầu to kiểu chibi, viền gần đen (màu phổ biến nhất trong bảng là (0,0,0) và (1,1,0)).
- Mỗi bộ đồ là một sheet 16 khung hoàn chỉnh riêng, không ghép lớp: ví dụ `fashion-v1/jet-mien-tay.png` (256x256), và có thêm sheet xe đạp, xe máy riêng cho từng bộ đồ (`fashion-v1/<bộ>-bike.png`, `-motorbike.png`, `riding/player-*-shirt-mask.png`).
  Bằng chứng: bundle có `sprite:{key:"skin-jet-mien-tay",url:"/assets/fashion-v1/jet-mien-tay.png"...}` trong mỗi mục đồ.
- Có thêm chân dung 96x96 với 4 trạng thái cho thoại: `portrait-<tên>.png`, `-blink`, `-rest`, `-talk`.
- Ảnh cắt nhỏ minh hoạ hàng "đi xuống" (x3, chỉ để tham khảo): `sprite-nhan-vat-hang-xuong-x3.png`.
- Nhân vật cũng nhiều khả năng sinh bằng AI rồi xử lý chung quy trình với nhà và cây [SUY LUẬN: không có bảng kê cho nhóm `pixel/actor-*`, nhưng cùng chữ ký 252 đến 255 màu, alpha 1 bit, đặt tên `-v1/-v2` theo đợt].

### 1.4 So với các gói asset nổi tiếng

| Gói | Đặc điểm (nguồn) | Khớp ben-dua? |
| --- | --- | --- |
| Sprout Lands (Cup Nooble) | gói nông trại màu pastel, tải miễn phí hoặc trả tuỳ ý: <https://cupnooble.itch.io/sprout-lands-asset-pack> | Không: ben-dua không có lưới tile, không pastel, nhà Việt riêng |
| LimeZu Modern Exteriors / Modern Farm | tileset 16x16: <https://limezu.itch.io/modernexteriors> | Không: không có tile 16x16, không phải nhà hiện đại phương Tây |
| Ninja Adventure (Pixel-Boy) | CC0, đề tài ninja: <https://pixel-boy.itch.io/ninja-adventure-asset-pack> | Không: khác đề tài và khác kiểu nhân vật |
| Mana Seed (Seliel the Shaper) | tự giới thiệu "inspired by 16-bit RPG classics", có giấy phép riêng: <https://selieltheshaper.weebly.com/user-license.html> | Không: không có chữ ký lưới và đề tài khác (chưa kiểm cỡ khung của gói này trong phiên) |
| Kenney, Cute Fantasy | gói tile theo lưới (chưa kiểm lại trang gói trong phiên này) | Không: ben-dua không có chữ ký lưới, không có tile |

Mức chắc chắn: CAO rằng ben-dua không dùng các gói trên (không lưới, nội dung Việt cụ thể, bảng kê nội bộ ghi nguồn là ImageGen).
Tôi chưa kiểm lại kích thước tile của Sprout Lands, Cute Fantasy, Kenney trong phiên này; kết luận không dựa vào con số đó mà dựa vào việc ben-dua không có lưới tile nào.

### 1.5 Credit, license, bài đăng của tác giả

- Không có trang credit, license, `humans.txt`, `CREDITS.md`, `LICENSE`, `sitemap.xml`, `security.txt` (đều trả 404; đã thử từng file một).
- Không có link GitHub, Facebook, TikTok, itch.io, mailto trong bundle (đã tìm chuỗi; chỉ có chuỗi `github.com` bên trong thư viện Supabase của bundle `auth-service`).
- Không có source map.
- Hộp "Chơi ở Bến Dừa" (nút "?") và Cài đặt không có mục giới thiệu tác giả hay credit.
- Tìm web bằng tên miền, tên game và các từ khoá tiếng Việt chỉ ra rác (trang quảng cáo cờ bạc, trang không liên quan); không tìm thấy bài đăng của tác giả.
  Nếu người dùng biết nơi thấy link (Facebook, Threads, TikTok...), nên gửi lại link để đối chiếu thêm.
- Phần mềm: không thấy dấu hiệu Aseprite hay Tiled trong sản phẩm (các chuỗi "Aseprite" và "tilemapTiledJSON" nằm trong mã thư viện Phaser, không phải file của game; xem 3.2).

## 2. Chơi thử và quan sát

Cách làm: đăng nhập bằng tài khoản người dùng cung cấp qua main, mở bằng Chromium (Puppeteer), cửa sổ 1280x720, DPR 1.
Thao tác chỉ gồm đi lại, mở bảng, đổi độ phóng, vào ra nhà; không mua bán, không gieo trồng, không gửi chat, không đổi thông tin tài khoản.
Không ghi email, mật khẩu hay token vào báo cáo, ảnh hay file nào.
Chưa chơi sang map Chợ và Hội An (đi xe buýt có thể tốn tiền trong game); số liệu của hai map này lấy từ code (bảng `Wt`).

Ảnh chụp trong thư mục này:

| File | Nội dung |
| --- | --- |
| `toan-canh-map-zoom75.png` | toàn cảnh map vườn ở độ phóng thấp nhất (75%, thực tế bị kẹp về 83%): thấy trọn chiều ngang map |
| `man-hinh-mac-dinh-zoom115.png` | màn hình mặc định (115%) khi vừa vào game |
| `nhan-vat-can-canh-zoom200.png` | nhân vật "Wave" cận cảnh ở 200%, thấy tên trên đầu và nhà ngoại |
| `nha-cay-mai-mo-di-sau-zoom200.png` | nhà, cây, cột điện ở 200%; nhân vật đi sau nhà làm mái nhà mờ đi |
| `nha-cay-cau-thang-zoom200.png` | nhà ngoại, cây dừa, vại nước, chó ở 200%; có lời nhắc "E Vào nhà ngoại" |
| `gui-ba-lo.png` | GUI ba lô (5 thẻ: Ba lô, Máy & xe, Người quen, Thú cưng, Giỏ cá) |
| `gui-cai-dat-goc-nhin.png` | GUI cài đặt: điều khiển, thanh độ phóng 75 đến 200% |
| `gui-nong-trai.png` | GUI "Nông trại của mình": cấp, kinh nghiệm, ô đất, bảng hạt giống |
| `gui-huong-dan.png` | hộp hướng dẫn "Chơi ở Bến Dừa" |
| `noi-that-nha-ngoai-zoom200.png` | map nhà trong (768x512) ở 200% |
| `sprite-nhan-vat-hang-xuong-x3.png` | ảnh cắt nhỏ hàng "đi xuống" của sheet nhân vật, phóng x3 (tham khảo) |
| `thumb-4-lop-dia-hinh-vuon-ngoai.png` | ảnh thu nhỏ 4 lớp địa hình map vườn (tham khảo) |

### 2.1 Đi lại

- Đăng nhập bắt buộc (email và mật khẩu qua Supabase Auth), không có chế độ khách.
  Có "Vườn mẫu - chơi thử" nhưng chỉ vào được sau đăng nhập.
- Cài đặt có hai nhóm điều khiển (`gui-cai-dat-goc-nhin.png`):
  - Điện thoại: joystick tròn (kéo nhẹ để đi bộ, kéo ra vòng ngoài để chạy) hoặc nút hướng ▲◀▼▶.
  - PC: "Bàn phím" (WASD hoặc phím mũi tên) hoặc "Chuột / click" (click đường, ô đất hay mũi tên để đi tới; WASD ngắt đường đi ngay).
- Phím: E tương tác, B ba lô, Space chăm cây (dòng gợi ý cuối màn hình).
- Click để đi: nhân vật tự đi tới điểm đã click; tôi click điểm ở rìa trên màn và nhân vật tự đi lên khu nhà ngoại (có chặng đi theo lối đất); có tìm đường tránh vật cản hay không thì chưa kiểm [SUY LUẬN].

### 2.2 Camera

Đo từ code và ảnh chụp:

- Đoạn code thiết lập camera (trong `main-iwgQUEQi.js`): `m.setZoom(Qa(M,L,b.w,b.h,Se.zoomPercent)),m.roundPixels=!0,m.setBounds(0,0,b.w,b.h),m.startFollow(this.player,!0,1,1),m.centerOn(J.state.x,J.state.y)`.
- `startFollow(player, roundPixels=true, lerpX=1, lerpY=1)`: bám tức thì, không trễ, không vùng chết.
- `setBounds(0,0,w,h)`: camera dừng ở mép map.
  Quan sát: ảnh `nha-cay-mai-mo-di-sau-zoom200.png` chụp lúc nhân vật đi sát mép trên map, nhân vật nằm gần mép trên màn hình chứ không ở giữa.
- Công thức độ phóng: `zoom = max(zoomNgườiDùng/100, viewW/mapW, viewH/mapH)`, nghĩa là không bao giờ phóng nhỏ đến mức thấy ngoài map ("cover").
- Cấu hình thanh phóng: `{min:75, max:200, step:5, default:115}`, lưu ở `localStorage` khoá `ben-dua:view-settings:v1`.
- Với cửa sổ 1280x720 và map vườn 1536x1024: mặc định 115% thấy vùng thế giới 1113x626 px (72% x 61% map); ở 75% bị kẹp về 0,833 nên thấy 1536x864 px (trọn chiều ngang, 84% chiều dọc), xem `toan-canh-map-zoom75.png`.
- Phóng 200% thấy rất rõ pixel to (`nhan-vat-can-canh-zoom200.png` và `nha-cay-mai-mo-di-sau-zoom200.png`).
- Nhân vật hiện ở giữa màn hình khi camera chưa chạm mép: lúc đứng cạnh nhà ngoại, chân nhân vật nằm ở y = 360 trên màn 720 (giữa dọc).

### 2.3 Cỡ map

Từ bảng `Wt` trong code (px của map, không phải px màn hình):

| Map | Cỡ | Ghi chú |
| --- | --- | --- |
| Xóm vườn Bến Dừa (`garden`) | 1536x1024 | map chính, 4 lớp địa hình |
| Chợ Bến Dừa (`market`) | 1448x1086 | phố chợ, chợ cá, chợ nổi, bến sông |
| Hội An (`hoiAn`) | 1536x1024 | Chùa Cầu, phố đèn lồng, bến câu cá |
| Nhà ngoại, tạp hoá, vật tư, sửa xe, trạm y tế, hàng xóm, nhà văn hoá, quán | 768x512 mỗi nơi | nội thất |
| `riverbank`, `floatingMarket`, `fishMarket` | 960x640 | hàm `_e()` ánh xạ toạ độ của ba nơi này sang map chợ [SUY LUẬN: khu cũ đã gộp vào map chợ] |

- Tổng cộng 25 địa điểm khai báo trong `Wt` (hoiAn, 9 cửa hàng trong `me`, garden, home, market, shop, grocery, seedShop, workshop, clinic, riverbank, floatingMarket, fishMarket, neighborMai, neighborNam, civicHall, tavern) nhưng chỉ khoảng 10 nhóm ảnh nền (Hội An; vườn 4 lớp; chợ 4 lớp; `terrain.webp`; `room.webp`; `interior-shop`, `interior-grocery`, `interior-seedShop`, `interior-workshop`, `interior-clinic`): 9 cửa hàng (`me`: cà phê, hớt tóc, may, xay lúa, trái cây, rau củ, bưu điện, vựa cá, hủ tiếu) dùng chung 4 nền nội thất (`interior-shop`, `interior-workshop`, `interior-seedShop`, `interior-clinic`).
- Đổi map bằng E tại cửa, bến, trạm xe buýt: tôi vào "Nhà ngoại" bằng E và ra bằng E, chuyển tức thì, không màn hình tải.
- Cỡ tương đối: người cao 48 px trên map rộng 1536 px, tức map rộng khoảng 32 người, cao khoảng 21 người.
  Xóm Câu hiện tại: người 100 px trên nền 1672 px, tức nền rộng khoảng 17 người.

### 2.4 Va chạm và xếp lớp

- Va chạm: hàm `canWalk(place, x, y)` trong code, kết hợp hộp chặn khai báo từng vật.
  Ví dụ khai báo: `dt("standing-fan",675,326,30)` sinh `{key, x, y, w, block:{x:x-w*.38,y:y-19,w:w*.76,h:17}, fade:true}`: mỗi vật có hộp chặn nhỏ ở chân vật.
  Khi đứng ở cửa nhà ngoại và giữ phím W khoảng 15 giây, nhân vật không đi xuyên vào thân nhà (ảnh trung gian không lưu); đây là quan sát, chưa tách được nguyên nhân giữa hộp chặn và chế độ điều khiển.
- Xếp lớp: `setDepth(y + hằng số)` (bóng `y - 0,5`, thân `y + 0,2`, dấu chấm than `y + 1`): xếp theo toạ độ y của chân.
- Cờ `fade:true` làm vật lớn mờ đi khi nhân vật đi sau: ảnh `nha-cay-mai-mo-di-sau-zoom200.png` cho thấy mái nhà ngoại trong mờ (xanh nhạt) khi nhân vật đứng sau nhà, và ảnh `nhan-vat-can-canh-zoom200.png`, `nha-cay-cau-thang-zoom200.png` cho thấy mái ngói tôn đặc khi nhân vật đứng trước nhà.

### 2.5 Hiệu ứng

- Nước và lá có chuyển động: tôi so hai ảnh chụp cách nhau 3 giây khi camera đứng yên, vùng ao đổi 5,7% số pixel, vùng tán cây và cỏ đổi 7,5% (có thể lẫn NPC đi qua), vùng nhà đổi 0,3%.
- Lớp nước là ảnh riêng (`maps/layered-v2/garden-water.png`) nên dễ làm gợn nước [SUY LUẬN: cách làm chuyển động chưa xác định].
- Có lớp "đêm": class `nightAmbience` vẽ bóng tối trong sự kiện `POST_RENDER` của Phaser, với đom đóm (`ambient/firefly-v1/firefly-flight.png`, ô 32x32) và đèn hoa đăng bốn màu (`ambient/hoa-dang-v1/*.png`).
  Chưa quan sát ban đêm trong phiên (giờ game là 10:5x) [SUY LUẬN: bật theo giờ chung].
- Động vật tự đi lại: gà, vịt, heo, bò, trâu, chó, mèo, cò trắng (`egret-flight-0..3.png`), cá koi (`koi-v1/`).

### 2.6 Vòng chơi chính và GUI

- Nông trại: gieo hạt, tưới, hái (8 loại cây theo thời gian lớn 2 phút đến 8 giờ; xem `gui-nong-trai.png`), cây tự lớn theo giờ chung kể cả khi rời game, bán ở vựa.
- Mở dần 75 ô đất (đang mở 3), cấp nông trại có điểm kinh nghiệm.
- Ba lô có 5 thẻ: Ba lô, Máy & xe, Người quen, Thú cưng, Giỏ cá (`gui-ba-lo.png`).
- Có nhiều cửa hàng và NPC có tên, sở thích, câu thoại; có chân dung nhân vật 4 trạng thái.
- Có xe đạp, xe máy, ô tô VF3, xe tải rồng (khai báo trong code và sheet `riding/*`, `vehicles/dragon-truck-v1/*`; chưa lái thử); có thể chở người khác qua RPC `vehicle_ride_action` với tham số mục tiêu và lời mời [SUY LUẬN từ chữ ký hàm `rideAction`].
- Câu cá: có tiểu trò chơi (class có các pha `cast` 600 ms, `wait` 2 đến 8 s, `bite` 850 ms, `timing`).
  Ở pha `timing`, một vạch chạy qua lại (tốc độ 0,34 đến 1,28 theo cá) và người chơi phải dừng trong vùng xanh 3 lần liên tiếp, quá 8 s thì cá nhả mồi.
  6 loài cá bản địa (cá rô đồng, lóc đồng, trê vàng, sặc rằn, thát lát, tra) với giá gốc 750 đến 1700 đ, chiều dài ngẫu nhiên theo phân phối lệch.
  Có sheet câu cá cho từng bộ đồ: `fishing-animation-v1/sheets/*.png` (ví dụ `default-male.png` cỡ 640x480) và `fishing-animation-v1/props/can-cau-tre.png`, `phao-do-trang.png`.
- GUI là lớp HTML đè lên canvas (`#hud`), không vẽ trong canvas:
  - Khung dùng `border-image` cắt 9 mảnh từ ảnh PNG (ví dụ `border-image:url(/assets/pixel/ui-dialog.png) 28 fill / var(--frame) / 0 stretch`), kèm `image-rendering:pixelated` (30 chỗ trong CSS `main-Bxu_Nm38.css`).
  - Phông chữ "Ben Dua Pixel" (font-family khai báo trong CSS), tải từ `/fonts/VT323-Regular.ttf` (tên file là VT323); toàn bộ chữ HUD dùng một font này.
  - Bố cục: thẻ giờ và tiền ở góc trên trái, 6 nút icon ở góc trên phải, nút chat ở trái, thẻ hạt giống ở dưới phải, dòng gợi ý phím ở dưới.
  - Ảnh khung được sinh bằng AI rồi cắt 9 mảnh (`ui-dialog.png` 320x223 có 253 màu), nên viền không đều từng pixel như khung vẽ bằng code của Xóm Câu.
- Số liệu: tiền hiển thị theo đồng ("6.000đ"), "giờ chung" theo giờ Việt Nam lấy từ máy chủ (request `/api/clock`).

### 2.7 Nhiều người chơi

- Có thấy người khác và chat: khung chat tên "Vườn ngoại" ghi "Chỉ người ở Vườn ngoại thấy tin nhắn" (chat theo khu) và có tin của nhiều người chơi thật (tên đăng nhập hiển thị công khai).
- Đồng bộ vị trí bằng RPC, không dùng WebSocket: class `ld` gọi `exchange_shared_world_presence` qua Supabase, chờ 400 ms giữa hai lần gọi khi tab đang mở, 5 giây khi tab ẩn, lùi theo luỹ thừa đến tối đa 10 giây khi lỗi; giới hạn 80 người một phòng (`M.players.length>80` thì bỏ).
- Các RPC khác: `recent_player_chat_in_room`, `send_player_chat_in_room`, `social_roster`, `write_player_save`, `read_player_save`, `publish_player_ranking`, `read_player_ranking`, `visit_friend_garden`, `pick_friend_crop`, `vehicle_ride_action`.
- Trạng thái lưu lên máy chủ (hiện "Đã lưu máy chủ"), có bản sao trong `localStorage`.

## 3. Game làm bằng gì

### 3.1 Engine và hạ tầng (bằng chứng)

| Thành phần | Bằng chứng |
| --- | --- |
| Engine: Phaser 3.90.0 | `VERSION:"3.90.0"` trong <https://ben-dua.vercel.app/assets/main-iwgQUEQi.js>; cấu hình `new Phaser.Game({type:AUTO,parent:"game",backgroundColor:"#263e31",pixelArt:true,roundPixels:true,antialias:false,scale:{mode:RESIZE,...}})` |
| Build | Vite: hàm `__vite__mapDeps` trong <https://ben-dua.vercel.app/assets/index-D1q9Ogjp.js>; tên file băm; đường dẫn gốc `public/assets/...` trong bảng kê |
| Hosting | tiêu đề phản hồi `Server: Vercel`, `X-Vercel-Id` (kiểm bằng `curl -I`) |
| Đăng nhập, dữ liệu | Supabase: bundle <https://ben-dua.vercel.app/assets/auth-service-DoNMDAyQ.js> chứa thư viện Supabase; request tới `hcczjpkcirrrstitesnf.supabase.co/auth/v1/user`, `/rest/v1/player_profiles`, `/rest/v1/rpc/...` |
| Không dùng Firebase, Colyseus, Socket.IO, Kaplay, PixiJS | tìm chuỗi trong cả hai bundle: không có |
| Không dùng Tiled/LDtk | không có request `.tmj`, `.tsx`, `.json` bản đồ; toàn bộ tài nguyên là PNG/WebP (226 PNG, 7 WebP, 1 JSON là `version.json`) |
| Phiên bản triển khai | `<meta name="ben-dua-version" content="ben-dua-72e5fe339de8">` và `/version.json` trả `{"version":"ben-dua-72e5fe339de8"}`; game gọi `version.json` định kỳ để nhắc tải lại |
| Thư viện chữ | VT323 (file `/fonts/VT323-Regular.ttf`) |
| PWA | `manifest.webmanifest`, `orientation:"landscape"` |

### 3.2 Cách dựng map

- Map là ảnh nền nhiều lớp cộng sprite đặt theo toạ độ, không phải tilemap.
- Map vườn tải 4 file PNG 1536x1024, mỗi file là một lớp có alpha 1 bit (danh sách từ `performance.getEntriesByType('resource')` của trang):
  - `maps/layered-v2/garden-water.png` (60 màu): hai ao và dòng sông phía nam.
  - `maps/layered-v2/garden-bank.png` (248 màu): viền bờ ao.
  - `maps/layered-v2/garden-path.png` (64 màu): lối đất.
  - `maps/layered-v2/garden-land.png` (124 màu): cỏ hai tông xanh, có lỗ cho ao và lối.
  - Map chợ có bộ 4 lớp tương tự (`market-water`, `market-land`, `market-path`, `market-bank`, cỡ 1448x1086).
  - Xem ảnh thu nhỏ `thumb-4-lop-dia-hinh-vuon-ngoai.png`.
- Map Hội An dùng một ảnh nền `hoi-an-assets-v1/terrain/base.png` (1536x1024 RGB, 85 279 màu, 1,7 MB): lát gạch và kênh có cạnh thẳng nên nhiều khả năng dựng bằng script rồi tô [SUY LUẬN]; chưa tối ưu dung lượng.
- Vật thể (nhà, cây, đồ) là sprite riêng, khai báo trong mảng ở code kiểu `{key,x,y,w,block:{...},fade:true}` (xem 2.4), neo ở giữa đáy sprite.
- File tham chiếu `maps/garden-reference.png` và `maps/market-reference.png` được khai báo trong code (`Ai={garden:{url:"/assets/maps/garden-reference.png",w:1536,h:1024},...}`) nhưng trả 404 trên máy chủ [SUY LUẬN: ảnh tham chiếu dùng khi dựng và đo toạ độ, không đưa lên bản chạy; cách làm giống cách Xóm Câu đo toạ độ trên `nen-avatar-style-goc.webp`].
- Các lớp địa hình ít màu (60 đến 248) với mảng cỏ hữu cơ nhìn như do script hoặc ảnh AI rồi tách lớp [SUY LUẬN: chưa có bằng chứng trực tiếp cho cách sinh].

### 3.3 Mạng và lưu trữ

- Toàn bộ qua HTTPS: Supabase REST (RPC) và Auth; không thấy WebSocket trong request quan sát được (kiểm bằng `tab.requests()`: chỉ có `fetch`, `xhr`, `image`).
- Thời gian chung từ `/api/clock` của chính trang.
- Lưu `localStorage` các khoá: `ben-dua:view-settings:v1`, `ben-dua:input-settings:v1`, `ben-dua:shop-layout-locked:v1`, bản sao nông trại theo tài khoản; token đăng nhập ở khoá `ben-dua-auth`.

## 4. Những điều hay đáng học và cách áp dụng cho Xóm Câu

| Điều hay | Bằng chứng | Áp dụng cho Xóm Câu |
| --- | --- | --- |
| Map vừa phải, camera bám tức thì, kẹp mép, không thấy ngoài map | `startFollow(..,1,1)`, `setBounds`, công thức `max(zoom, vw/mw, vh/mh)` | dùng nguyên công thức; thêm tuỳ chọn trễ nhẹ vì nét "mềm" của Xóm Câu hợp chuyển động mượt |
| Nền chia lớp (nước, bờ, lối, đất) có alpha | `layered-v2/*.png` | tách lớp nước để làm gợn nước, vùng thả phao, vùng câu; tách lối đi để làm va chạm |
| Nhà, cây là sprite riêng neo giữa đáy, xếp theo y, mái tự mờ khi đi sau | `setDepth(y)`, `fade:true`, `block` | nhà, cây, mái chòi thành sprite riêng; nhân vật đi sau được; làm nền một tấm ảnh thì không làm được |
| Khai báo từng sprite bằng bảng kê (canvas, bounds, anchor, palette, nguồn) | bảng kê Hội An | lập `manifest` cho asset Xóm Câu: nguồn (GPT Image hay code), ảnh tham chiếu, anchor, cỡ, bảng màu |
| Tái dùng nền nội thất cho nhiều cửa hàng | 9 cửa hàng dùng 4 nền | làm vài nền chuẩn (nhà, quán, vựa, chòi) rồi tái dùng |
| Chat và trạng thái theo khu (room) | `recent_player_chat_in_room`; "Chỉ người ở Vườn ngoại thấy tin nhắn" | mỗi map một phòng chat và một phòng thấy người |
| Giờ chung từ máy chủ, tiến trình chạy cả khi offline | `/api/clock`; "Cây đã tưới tự lớn cả khi rời game" | hợp câu cá: giờ vàng, mùa cá, ao cá lớn dần theo giờ chung |
| Câu cá là tiểu trò chơi canh vạch + phân bố chiều dài ngẫu nhiên | class câu cá | so với "cửa sổ giật 1,1 s" hiện có của Xóm Câu: thêm pha "kéo" canh vạch 3 lần là hướng tham khảo |
| Chân dung thoại 4 trạng thái | `portrait-*-{blink,rest,talk}.png` | rẻ và duyên cho NPC trong xóm |
| Bảng tab ba lô: Ba lô, Máy & xe, Người quen, Thú cưng, Giỏ cá | `gui-ba-lo.png` | "Giỏ cá" và "Máy & xe" (thuyền, xe) khớp hướng mua xe, mua thuyền sau này |
| Phương tiện làm chỗ mở khoá tính năng | `vehicle_ride_action`, sheet xe | thuyền mở bến mới, xe mở map xa |
| Không khí: cò bay, vịt, cá koi, đom đóm, đèn hoa đăng ban đêm | `ambient/*`, `egret-flight-*`, `koi-v1/*` | rẻ mà sống động; hợp với câu cá |

Chỉ lấy ý tưởng hợp với câu cá làm gốc:

- Lấy: map cuộn, lớp địa hình, sprite y-sort, chat theo khu, giờ chung, giỏ cá và vựa, thú cưng đi theo, phương tiện, không khí ban đêm.
- Không lấy: 75 ô đất, hạt giống, nuôi gà heo bò (vòng chơi của ben-dua), mở đất theo cấp.
  Nếu cần nhịp giữ chân người chơi thì làm ao nuôi cá, bẫy lờ (ben-dua có NPC "Bác Năm đan lờ"), cá lớn dần theo giờ chung.

## 5. So sánh ben-dua với Xóm Câu hiện tại

Cột "Xóm Câu hiện tại" là trạng thái ngày khảo sát (trước map v2 và lưới 960x540); thiết kế đang theo nằm ở `tai-lieu/thiet-ke/thiet-ke-game.md`.

| Tiêu chí | ben-dua | Xóm Câu hiện tại |
| --- | --- | --- |
| Phong cách, độ đẹp asset | nhà, cây có chi tiết dày, bóng và viền đồng nhất, trông "hoàn chỉnh"; bộ nhà Việt đa dạng (nhà sàn, ba gian, mái tôn, nhà phố) | nền AI rất đẹp nhưng chỉ có một cảnh; thiếu thư viện nhà, cây tách rời |
| Pixel thật hay mềm | pixel sắc, `pixelArt:true` (lọc nearest), nhưng không phải lưới thấp phân giải phóng nguyên lần; ở 115% pixel to nhỏ không đều (đo trên ảnh: đoạn cùng màu dài 1, 2, 3 px lẫn lộn), ở 200% đều 2 px | "pixel mềm" giữ nét AI, `antialias:true`, không ép lưới (AGENTS.md mục 2, 3) |
| Cỡ nhân vật | cao 48 px trong ô 64x64; map rộng ~32 người | cao 100 px trên nền 1672; nền rộng ~17 người |
| Góc nhìn | chéo từ trên xuống, nhà nhìn gần chính diện, rất giống kiểu Avatar | chéo 3/4 như Avatar (TeaMobi) |
| Map | 1536x1024 (vườn), 1448x1086 (chợ), 768x512 (nhà); nền 4 lớp + sprite; 25 địa điểm, khoảng 10 nhóm ảnh nền | 1 tấm nền 1672x941 vừa một màn hình, chưa có map cuộn |
| Camera | Phaser, bám tức thì, kẹp mép, độ phóng 75 đến 200% mặc định 115%, luôn phủ kín khung | `phongTo` tuỳ chọn trong tấm nền (hàm `camera()` của trang xem trước GUI cũ, đã xoá khi chuẩn hoá thư mục): `kep(W/2 - nv.x*phongTo, W - W*phongTo, 0)`, không có map lớn hơn màn hình |
| Cách làm asset | AI "ImageGen redraw", alpha 1 bit, nearest, ≤80 hoặc ≤32 màu, bảng kê có anchor, bounds, sha256 | sheet AI (GPT Image) rồi `extract_sprites`, `pixelize` với bảng màu chung (cá, GUI); nền và cảnh giữ mềm; nhân vật rig ghép mảnh trên PixiJS 8.21.0 |
| Trang phục | mỗi bộ đồ là sheet 16 khung riêng (nặng, khó phối) | trang phục là lớp trên rig, mặc được cả nam và nữ, 3 hướng, 7 tư thế |
| GUI | HTML + `border-image` từ ảnh AI cắt 9 mảnh, font VT323 | khung vẽ bằng code (`gui/cong-cu/gui_kit.py`), 1 px nghệ thuật = 2 px, chữ pixel vẽ từ Baloo 2 và Nunito; đều tay hơn |
| Va chạm, xếp lớp | hộp chặn khai báo từng vật; y-sort; mái mờ khi đi sau | dải lối đo tay trên ảnh (`BANG`, `VONG`, `NUOC`, `MEP`, `LA_SEN`, `GHE`); theo code hiện tại chỉ có một tấm nền dưới nhân vật nên không có vật che phía trước |
| Nhiều người chơi | Supabase RPC, đồng bộ 400 ms, 80 người một phòng, chat theo khu | chưa có máy chủ; người chơi khác là giả lập |
| Vòng chơi | trồng trọt, nuôi, bán, mở đất, cửa hàng, xe; có câu cá canh vạch | câu cá làm gốc (thả phao, cửa sổ giật 1,1 s); sau này thêm xe, thuyền |
| Âm thanh | nhạc nền và tiếng động chỉnh riêng trong Cài đặt | chưa khảo sát trong phiên này |

## 6. Đề xuất bước phát triển tiếp theo cho Xóm Câu

Thứ tự ưu tiên, mỗi bước có tiêu chí nghiệm thu.

### Ưu tiên 1: dựng bản chạy thử "map cuộn" (làm trước, chạy trong thư mục xem trước)

Việc cần làm:

- Cỡ map ngoài trời đề xuất: khoảng 3200x2140 px (tỉ lệ 3:2, người cao 100 px).
  Cách tính: ben-dua rộng 32 người x cao 21 người; với người 100 px thì 3200x2140.
  Gần đúng 1,9 lần chiều ngang và 2,3 lần chiều dọc của nền 1672x941 hiện có, tức gần bốn màn hình.
- Khu nhỏ (nhà, chòi, quán): 1672x941 hoặc nhỏ hơn, tương đương nội thất 768x512 của ben-dua (16 người rộng).
- Tránh một tấm quá lớn: 3200x2140 còn dưới giới hạn 4096 của nhiều GPU di động, nhưng chiếm khoảng 27 MB VRAM khi chưa nén; nên cắt thành 4 mảnh 1600x1070 (webp) và tải theo mảnh, hoặc tách lớp như mục ưu tiên 2.
  Tham khảo dung lượng của ben-dua: bốn lớp vườn 1536x1024 tổng cộng khoảng 0,53 MB (300 KB đất, 97 KB nước, 61 KB lối, 71 KB bờ).
- Camera (copy công thức ben-dua, giữ nét mềm của Xóm Câu):
  - `zoom = max(zoomNgườiDùng, viewW/mapW, viewH/mapH)` để không bao giờ thấy ngoài map.
  - Bám nhân vật có trễ nhẹ (lerp khoảng 0,12 đến 0,2) thay cho lerp 1, vì không có `roundPixels` (nét mềm không cần làm tròn pixel); kẹp mép bằng hàm `kep` đã có.
  - Mặc định thấy khoảng một màn 1672x941 thế giới; khoảng chỉnh 0,75 đến 2,0 như ben-dua (lưu `localStorage`).
  - Khi đang thả phao hoặc kéo cá, giữ camera cố định (không bám) để phao không trượt khỏi tầm nhìn [ý kiến thiết kế, chưa thử].
  - GUI giữ là lớp HTML cố định theo màn hình (đã đúng hướng); thẻ share vẫn theo mẫu hiện có.
- Nghiệm thu: đi đến cả bốn mép map, camera dừng ở mép; zoom nhỏ nhất vẫn phủ kín khung; thả phao và câu được từ ít nhất ba bờ; không lỗi JS (đúng mục 8 của AGENTS.md).

### Ưu tiên 2: tách nền thành lớp và đưa nhà, cây thành sprite riêng

Lý do: một tấm nền duy nhất không cho nhân vật đi sau cây, sau mái nhà, không gợn nước riêng, không dùng lại được ở nhiều map.
Việc cần làm:

- Địa hình 4 lớp có alpha: đất, lối đi, bờ, nước (giống ben-dua); lớp nước tách để làm gợn và để xác định vùng thả phao, vùng nước làm va chạm chính xác.
- Vật thể to thành sprite riêng neo giữa đáy, `zIndex = y của chân`, kèm hộp chặn nhỏ ở chân và cờ làm mờ khi nhân vật đi sau (đúng cách ben-dua: `block:{x:x-w*.38,y:y-19,w:w*.76,h:17}`, `fade:true`).
- Một file `manifest` cho asset cảnh: `id`, `file`, `canvas`, `bounds`, `anchor`, `nguon` (GPT Image hay code), `anhThamChieu`, `bangMau`, `sha256`.
- Cách làm sprite vẫn theo mục 3 của AGENTS.md: sheet AI trong suốt xếp lưới đều, `extract_sprites`, thu về cỡ cuối bằng `thu_nho_khop_nen`.
- Nghiệm thu: nhân vật đi sau cây và sau mái nhà thì bị che (hoặc mái mờ), đi trước thì che lại; không đi xuyên thân cây, tường.

### Ưu tiên 3: công cụ dựng map

- Dùng Tiled (miễn phí, định dạng `.tmj` JSON) chỉ với lớp ảnh và lớp đối tượng, không dùng lớp tile: nền AI mềm không lát gạch được.
  Đối tượng gồm: vật thể (tên sprite), hộp hoặc đa giác va chạm, cổng chuyển map, điểm xuất hiện, vùng câu (đa giác trên nước).
  Đoạn nạp khoảng vài chục dòng JS (đọc `objects`), thay cho việc đo tay toạ độ bằng ảnh như `BANG`, `VONG`, `NUOC`, `MEP`.
- Phương án thay: viết chế độ đặt vật thể ngay trong trang xem trước (kéo thả, xuất JSON); giá trị ở chỗ không thêm công cụ ngoài, nhưng tốn công viết trình soạn.
  Chọn Tiled vì chuẩn và bền (chi phí phát triển không phải tiêu chí chính theo quy ước của người dùng).
- Nghiệm thu: đổi một cây, một ghế bằng cách sửa file bản đồ và tải lại, không sửa code.

### Ưu tiên 4: nhiều map và chuyển map

- Danh bạ địa điểm kiểu ben-dua: `{id, ten, w, h, lop[], vatThe[], vaCham[], cong[], vungCau[]}`.
- Chuyển map bằng phím E tại cổng (cầu thang nhà, bến, thuyền, xe buýt), có mờ dần ngắn; nhớ vị trí và map cuối.
- Bắt đầu với ba map: làng ao (mở rộng), bến chợ cá, một nội thất tái dùng (quán hoặc nhà); sau đó tái dùng nền nội thất cho nhiều cửa hàng như ben-dua (9 cửa hàng chung 4 nền).
- Mỗi map một phòng chat và một phòng thấy người; giới hạn khoảng 80 người một phòng như ben-dua.
- Nghiệm thu: đi qua cổng sang map khác và quay lại đúng chỗ, không rò đối tượng của map cũ.

### Ưu tiên 5: asset nhà, cây, nhân vật đẹp hơn mà vẫn khớp AGENTS.md

Những gì ben-dua làm mà Xóm Câu đã có hoặc có thể có ngay trong luật hiện tại:

- Sinh từng nhóm vật bằng sheet AI với ảnh chuẩn làm tham chiếu, một nhà một ô, nền trong suốt; đây chính là quy trình mục 3 và 5 của AGENTS.md.
- Cỡ tương đối tham chiếu từ ben-dua (người 48 px): cây ăn trái cao khoảng 3,75 người (xoài 174x180, dừa 150x180), nhà một tầng rộng khoảng 4,3 người (208 px).
  Với người 100 px của Xóm Câu: cây cao khoảng 350 đến 375 px, nhà một tầng rộng khoảng 430 px, nhà phố hai tầng cao khoảng 580 px.
- Nhân vật: giữ rig ghép mảnh (linh hoạt hơn sheet 16 khung cho mỗi bộ đồ của ben-dua); thêm chân dung 3 đến 4 trạng thái cho NPC khi cần.

Luật trong AGENTS.md nên bổ sung hoặc đổi, kèm lý do:

- Mục 6 ("Một tấm nền vẽ sẵn 1672x941", "mái nhà khoảng 113 px"): cần thêm quy tắc cho map cuộn nhiều lớp, nếu không sẽ mâu thuẫn với ưu tiên 1 và 2; và thêm cỡ nhà, cây cho khu mới (theo số ở trên), vì mái 113 px và người 100 px làm nhà quá bé so với nhà ben-dua.
- Mục 2 và 3 ("không ép bảng màu cho asset trong cảnh"): giữ nguyên làm mặc định.
  Nếu muốn nét sắc và đồng bộ như ben-dua (alpha 1 bit, bảng màu ≤128), nên chạy thử trước: sinh ba vật (nhà, cây, cổng) theo hai cách ở cùng cỡ thế giới, đặt vào bản chạy thử và chụp ở DPR 1, quyết bằng ảnh.
  Chưa đề xuất đổi luật vì phong cách "bản nền pixel hoá cứng đã bị loại" là quyết định đã chốt.
- Mục 2 ("không đen tuyền", viền `#3F2E2B`): ben-dua dùng viền gần đen (màu phổ biến nhất (0,0,0)); không nên theo, giữ luật hiện tại.
- Mục 7 (chữ): ben-dua dùng VT323 cho toàn HUD và đọc được tiếng Việt ở cỡ đó, nhưng AGENTS.md đã loại VT323 vì dấu xấu; không đề xuất đổi.

### Ưu tiên 6: xã hội và vòng chơi (sau khi có map cuộn)

- Máy chủ nhiều người chơi: ben-dua chỉ dùng Supabase Auth và RPC gọi mỗi 400 ms, không WebSocket, giới hạn 80 người một phòng; đơn giản và đủ cho bản đầu.
  Với Xóm Câu có thể làm cùng cách trước, rồi xét Supabase Realtime hoặc Colyseus khi cần nhiều người hơn [ý kiến, chưa kiểm thử].
- Vòng chơi: giữ câu cá làm gốc; thêm giờ chung và tiến trình chạy cả khi offline (ao nuôi, lờ), giỏ cá và vựa bán cá, thuyền và xe là phần thưởng mở map.
- Không khí: cò, vịt, cá koi, đom đóm và đèn hoa đăng ban đêm; rẻ và hợp chủ đề sông nước.

### Rủi ro bản quyền

- Không chép file asset, bố cục map, tên riêng hay nhân vật của ben-dua vào Xóm Câu.
  Asset là sản phẩm của tác giả ben-dua; không có giấy phép công khai (không có file license, không có credit) nên mặc định là "mọi quyền được bảo lưu".
  Phần đầu ra do AI sinh có thể không được bảo hộ (xem bên dưới), nhưng ben-dua còn có phần do người làm (chọn, sửa, ghép, script xử lý, bố cục map) và có thể có điều khoản dịch vụ; chép nguyên file vẫn là rủi ro không đáng.
- Học phong cách và quy trình thì an toàn hơn: góc nhìn, tỉ lệ, cách tách lớp, y-sort, mái mờ, bảng kê asset đều là ý tưởng kỹ thuật, không phải nội dung có bản quyền; vẫn nên vẽ lại hoàn toàn bằng ảnh tham chiếu của Xóm Câu.
- Dùng gói asset có sẵn: kiểm giấy phép từng gói trước khi dùng (ví dụ Mana Seed có giấy phép riêng: <https://selieltheshaper.weebly.com/user-license.html>; Ninja Adventure là CC0: <https://pixel-boy.itch.io/ninja-adventure-asset-pack>).
  Các gói tile 16x16 khác phong cách "pixel mềm" của Xóm Câu và lệch khung nhìn, nên không đề xuất.
- Asset do AI sinh: Văn phòng Bản quyền Hoa Kỳ phân tích mức đóng góp của con người đối với đầu ra của AI, nên phần đầu ra do AI sinh ra có thể không được bảo hộ nếu thiếu đóng góp sáng tạo của người: <https://www.copyright.gov/ai/Copyright-and-Artificial-Intelligence-Part-2-Copyrightability-Report.pdf>.
  Hệ quả thực tế: người khác có thể sao chép asset AI của Xóm Câu khó bị ngăn; nên giữ ảnh thô, ảnh tham chiếu và nhật ký chỉnh sửa, và có phần dựng, cắt, ghép, tô lại do người làm.
  Đây là nhận xét chung, không phải tư vấn pháp lý; cần kiểm điều khoản của dịch vụ sinh ảnh đang dùng.
- Lấy mẫu bố cục hay giao diện từ game thương mại (Avatar của TeaMobi) cũng chỉ nên lấy ý tưởng thể loại, không lấy hình.

## 7. Giới hạn của khảo sát

- Chỉ chơi map vườn và nhà ngoại; chưa vào Chợ và Hội An, chưa thấy ban đêm, chưa nghe âm thanh, chưa quan sát điều khiển cảm ứng (đọc từ code và hộp hướng dẫn).
- Không đo được thuộc tính camera trực tiếp từ đối tượng Phaser (game không đưa `Phaser` ra `window`; thử chèn móc vào `Object.prototype.scene` không thành công), nên số về camera lấy từ mã nguồn trong bundle và ảnh chụp, không phải từ giá trị chạy.
- Chưa tìm thấy bài đăng, repo hay trang credit của tác giả; mọi kết luận về công cụ dựa vào bảng kê trong bundle và số đo file.
- Các số đo tỉ lệ (người 48 px, nhà 208 px) từ file sprite và ảnh chụp, không phải từ tài liệu của tác giả.

## 8. Phụ lục: nguồn và cách kiểm lại

Mọi lệnh chỉ đọc, gửi vài request tới ben-dua.vercel.app (không dồn dập).

- Tải trang gốc: <https://ben-dua.vercel.app/> (tiêu đề "Xóm Nước - Một mùa hè ở Bến Dừa", preload `/assets/pixel/title-background.webp`, `/fonts/VT323-Regular.ttf`).
- Bundle: <https://ben-dua.vercel.app/assets/main-iwgQUEQi.js> (tìm `ImageGen redraw`, `maxPalette`, `startFollow`, `setBounds`, `Wt=`, `Ge=[{id:"ca-ro-dong"`, `class ld`).
- Bundle đăng nhập: <https://ben-dua.vercel.app/assets/auth-service-DoNMDAyQ.js> (Supabase).
- Manifest PWA: <https://ben-dua.vercel.app/manifest.webmanifest>.
- Phiên bản: <https://ben-dua.vercel.app/version.json>.
- Lớp địa hình vườn: `/assets/maps/layered-v2/garden-{water,bank,path,land}.png`.
- Nền Hội An: `/assets/hoi-an-assets-v1/terrain/base.png`.
- Cách kiểm Phaser: tìm `VERSION:"3.90.0"` trong `main-iwgQUEQi.js`.
- Cách kiểm công thức camera: tìm `function Qa(` (trả `Math.max(As(M)/100,O/S,m/b)`) và `ee={min:75,max:200,step:5,default:115}`.
- Xóm Câu (đọc trong repo lúc khảo sát): trang xem trước GUI cũ (đã xoá khi chuẩn hoá thư mục, còn trong mốc git `truoc-chuan-hoa`) dòng 8 đến 31 (cỡ nền, `BANG`, `VONG`, `NUOC`), dòng 771 đến 779 (`camera()`), `AGENTS.md` mục 2, 3, 6, 7.
