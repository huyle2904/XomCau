# Map vẽ mềm mà vẫn nét: các game làm thế nào, và quy trình cho Bãi Biển

Ngày khảo sát: 2026-10-06.
Phạm vi: chỉ đọc nguồn và mã trong repo, không chơi thử, không sửa code game.
Quy ước: [ĐÃ KIỂM] là đã đọc trong nguồn có link (hoặc file trong repo); [SUY LUẬN] là suy luận, ước lượng hoặc đề xuất.
Nguồn gốc ưu tiên: blog nhà làm game (Factorio Friday Facts, Supergiant), trả lời của nhà làm game (Massive Monster trên Steam), mã kịch bản game (Don't Starve Together), tài liệu engine và công cụ (PixiJS, Tiled, Godot, Unity, MapleStory Worlds).
Một số nguồn là mã do cộng đồng viết hoặc dịch ngược (client MapleStory tự viết, client Ngọc Rồng Online dịch ngược, tài liệu định dạng Ragnarok); chỉ dùng để hiểu cấu trúc dữ liệu, ghi rõ ở từng dòng.
Mạng máy khảo sát chặn steamcommunity.com và gamerant.com: hai trang đó đọc qua proxy văn bản r.jina.ai (nội dung vẫn là trang gốc).

## 0. Tóm tắt

- Mọi game có nguồn trong mẫu đều ghép map từ nền vân lặp hoặc ô nền, mép chuyển tiếp, vật lẻ có điểm neo và lớp chồng, không game nào vẽ cả map thành một bức tranh liền (Don't Starve, Factorio, MapleStory, Ragnarok, Bastion) [ĐÃ KIỂM, mục 2].
- Mẹo chống "lặp ô" có nguồn rõ nhất là Factorio: lớp chất liệu lớn dưới cùng, cắt hình bằng mặt nạ alpha dùng chung giữa các loại đất, rồi thêm chi tiết và mảng rải (decal) lên trên [ĐÃ KIỂM, FFF-150, FFF-214].
- Với Bãi Biển, đề xuất bake offline (script Python như `map/cong-cu/`) thay vì trộn vân bằng shader lúc chạy: nền là ảnh đã ghép sẵn, cắt mảnh, lúc chạy chỉ vẽ Sprite [SUY LUẬN, mục 5].
- Độ phân giải đề xuất 2 px ảnh mỗi ô (k=2), đúng bằng mật độ nhân vật pixel B, cho ảnh nền 3584x2048 px và vẽ 1:1 px thiết bị ở hệ số phóng s=2 của điện thoại và màn 1080p [ĐÃ KIỂM AGENTS.md, map/README.md; SUY LUẬN cỡ].
- Cái giá là bộ nhớ: nền k=2 tốn khoảng 29 MB GPU, gấp 4 lần nền pixel hiện tại (7,3 MB); k=3 tốn khoảng 66 MB nên chỉ nên là bản phụ cho màn 1440p trở lên [SUY LUẬN, tính ở mục 1.3].
- PixiJS 8 làm được đủ thứ cần: tô vân theo đa giác (Graphics fill texture, FillPattern, TilingSprite), trộn bằng Mesh có shader riêng, dải bọt sóng bằng MeshRope, gợn bằng DisplacementFilter, LUT bằng ColorMapFilter của pixi-filters [ĐÃ KIỂM tài liệu PixiJS, mục 4].
- Mảnh nền nên tối đa 1024x1024 px: 100% thiết bị WebGL2 trong Web3D Survey có MAX_TEXTURE_SIZE từ 4096, riêng Android chỉ 76% có 8192 [ĐÃ KIỂM web3dsurvey].
- Nước động chỉ cần lớp phủ rẻ: vân lấp lánh trượt chậm, dải bọt sóng thở theo nhịp, gợn quanh thúng và kè; Ragnarok và Ngọc Rồng Online đều làm nước động bằng xoay vòng khung ảnh chứ không bằng hậu kỳ toàn màn [ĐÃ KIỂM, mục 2].
- Giữ đồng nhất vật sinh riêng bằng GPT Image 2: ảnh chuẩn phong cách đính kèm mọi lần, khối lời nhắc cố định, ánh sáng trên trái, không bóng trong ảnh (bóng vẽ bằng code), sinh to rồi thu về k=2, chuẩn hoá viền và áp một LUT chung cho mọi vật như Factorio làm bằng script [ĐÃ KIỂM Factorio FFF-320; SUY LUẬN quy trình].
- Rủi ro lớn nhất không nằm ở kỹ thuật mà ở luật phong cách: AGENTS.md đang chốt "cảnh là pixel 2D" và cấm vẽ mịn, nên map mềm cần người dùng chốt lại luật và thử một khung 960x540 ô có nhân vật pixel B đứng trong đó trước khi làm cả map [ĐÃ KIỂM AGENTS.md; SUY LUẬN].

## 1. Game này hiện tại (để so)

### 1.1 Cách dựng map đang dùng

- Map v2 là pixel trên lưới ô: 1 ô = 1 px nghệ thuật, một màn 960x540 ô, người cao khoảng 57 ô [ĐÃ KIỂM `map/README.md` mục 4].
- Nền cắt mảnh tối đa 512x512 ô, vật để trong atlas `vat.png` với `neo` (điểm chân), `chan` (hộp chặn), `mo` (mờ khi người đi sau), vẽ xếp theo y [ĐÃ KIỂM `map/README.md` mục 6].
- Phố Cầu Son có thêm "lớp che" cắt từ ảnh theo đa giác `lopTruoc` để người đi sau tháp, xe bị che [ĐÃ KIỂM `map/README.md` mục 14.2].
- Bóng đổ của vật hiện là elip tối một bậc màu nền, không trong mờ [ĐÃ KIỂM `map/README.md` mục 5].
- Game chạy PixiJS 8.21.0 (`game/vendor/pixi-8.21.0.min.js`), mặc định mọi texture lọc nearest (`game/canh.js` dòng 61), ảnh pixel B tự đổi nearest hoặc tuyến tính theo cỡ hiện (`game/loc-pixel.js`) [ĐÃ KIỂM].
- Nhân vật, xe, thú cưng là pixel B: 2 px sprite mỗi ô map, người cao khoảng 114 px sprite [ĐÃ KIỂM `AGENTS.md` mục 3].
- Đã có đường vẽ "diễn viên mềm" (sinh vật giơ tay) ở độ phân giải thật của màn, lọc tuyến tính có mipmap [ĐÃ KIỂM `AGENTS.md` mục 3, mục 9].

### 1.2 Hệ số phóng thực tế

- Công thức phóng nguyên lần `s = max(1, round(min(W/960, H/540)), ceil(max(W/rộng map, H/cao map)))` theo px thiết bị [ĐÃ KIỂM `map/README.md` mục 4].
- Điện thoại 844x390 CSS DPR 3 (2532x1170 px) cho s=2; màn 1920x1080 cho s=2; laptop 1536x776 DPR 1,25 cho s=2; màn 2560x1440 cho s=3; màn 4K cho s=4 [SUY LUẬN, tính theo công thức trên].
- Vậy đa số máy hiện 2 px thiết bị mỗi ô, màn to hiện 3-4 px mỗi ô [SUY LUẬN].

### 1.3 Bộ nhớ nền của Bãi Biển (1792x1024 ô)

GPU giữ ảnh không nén 4 byte mỗi px; mipmap cộng thêm khoảng một phần ba [SUY LUẬN, cách tính chuẩn].

| Phương án | Cỡ ảnh nền | GPU (không mipmap) | GPU (có mipmap) |
| --- | --- | --- | --- |
| Pixel hiện tại, 1 px mỗi ô | 1792x1024 | 7,3 MB | 9,8 MB |
| Mềm k=2 (đề xuất) | 3584x2048 | 29,4 MB | 39 MB |
| Mềm k=3 (bản phụ màn to) | 5376x3072 | 66 MB | 88 MB |
| Trộn vân lúc chạy: 6 vân 512x512 + mặt nạ RGBA 1792x1024 | | 13,6 MB | 15 MB |
| Một atlas vật 2048x2048 | | 16,8 MB | 22 MB |

## 2. Bảng kỹ thuật x game

Cột "Tin cậy" nói về cách làm của game đó; phần "học gì cho Bãi Biển" luôn là [SUY LUẬN].

| Kỹ thuật | Game, công cụ | Cách làm | Nguồn | Tin cậy |
| --- | --- | --- | --- | --- |
| Nền vân lặp + mặt nạ | Don't Starve Together | Mỗi loại đất khai báo hai ảnh: ảnh hình ô `levels/tiles/<name>` (nhiều loại đất dùng chung một hình như `cave`, `marsh`, `grass`) và ảnh vân lớn `noise_texture` ở `levels/textures/`; mỗi loại còn có bản `mini` cho bản đồ nhỏ | [tiledefs.lua](https://github.com/taichunmin/dont-starve-together-game-scripts/blob/master/tiledefs.lua), [tilemanager.lua](https://github.com/taichunmin/dont-starve-together-game-scripts/blob/master/tilemanager.lua) | [ĐÃ KIỂM] cấu trúc file; cách engine ghép hai ảnh là [SUY LUẬN] (mã C++ đóng) |
| Nền vân lặp + mặt nạ | Factorio | Bê tông vẽ hai lớp: chất liệu lớn trải theo lưới đều dưới cả thế giới, cắt hình bằng mặt nạ alpha, chi tiết ô 1x1, 2x2, 4x4 phủ lên; mặt nạ dùng chung cho nhiều loại đất để tiết kiệm bộ nhớ video | [FFF-214](https://factorio.com/blog/post/fff-214) | [ĐÃ KIỂM] |
| Nền vân lặp | Ragnarok Online | Mặt đất là lưới khối, mỗi mặt có ID ảnh vân và toạ độ UV riêng, cộng màu đỉnh và lightmap, bóng tính sẵn (ô 8x8) | [GND, Ragnarok Research Lab](https://ragnarokresearchlab.github.io/file-formats/gnd/) | [ĐÃ KIỂM] (tài liệu cộng đồng mổ định dạng) |
| Nền vân + viền theo đường cong | Unity Sprite Shape | Một hình khép kín có ảnh tô (fill) lặp bên trong và ảnh mép dán dọc đường viền, đổi ảnh mép theo góc của cạnh | [Unity 2D Sprite Shape](https://docs.unity3d.com/Packages/com.unity.2d.spriteshape@10.0/manual/index.html) | [ĐÃ KIỂM] |
| Autotile mép | Tiled | Bộ góc (2 địa hình 16 ô), bộ cạnh (16 ô), bộ trộn (256 ô, rút gọn còn 47 ô kiểu Blob, 15 ô nếu cho xoay) | [Tiled: Using Terrains](https://doc.mapeditor.org/en/stable/manual/terrain) | [ĐÃ KIỂM] |
| Autotile mép | Godot 4 | Terrain set chế độ khớp góc, khớp cạnh hoặc cả hai, mỗi ô đánh "peering bits" với 8 ô kề | [Godot: Using TileSets](https://docs.godotengine.org/en/stable/tutorials/2d/using_tilesets.html) | [ĐÃ KIỂM] |
| Autotile mép | Factorio | Dời dải chuyển tiếp đất nước sang ô nước để đất không bị "phình", đổi lại phải có hình cho các ca chữ O, U, L; sau chuyển sang mặt nạ dùng chung | [FFF-199](https://www.factorio.com/blog/post/fff-199), [FFF-214](https://factorio.com/blog/post/fff-214) | [ĐÃ KIỂM] |
| Autotile mép | MapleStory | Ô nền lấy theo `Tile/<tS>/<u>/<no>`: mỗi lớp một bộ ô chủ đề `tS`, `u` là kiểu mảnh (giữa, mép, dốc), `no` là biến thể; MapleStory Worlds chỉ cho một TileSet mỗi lớp map | [Tile.cpp](https://raw.githubusercontent.com/ryantpayton/MapleStory-Client/master/Gameplay/MapleMap/Tile.cpp), [MapleStory Worlds: TileMap](https://maplestoryworlds-creators.nexon.com/en/docs?postId=747) | [ĐÃ KIỂM] cấu trúc (client cộng đồng, tài liệu Nexon); nghĩa từng giá trị `u` là [SUY LUẬN] |
| Ô nền theo bộ | Ngọc Rồng Online (TeaMobi) | Ô 24 px, mỗi map một bộ ô `/t/<tileID>/` (tới 100 ảnh), file map là rộng, cao rồi chỉ số ô; cờ kiểu ô (thác, dòng chảy, mép trên) quyết hoạt ảnh nước | [TileMap.cs (dịch ngược, cộng đồng)](https://github.com/nntruong02069999/ngoc-rong-online/blob/main/Client/Source/TileMap.cs) | [ĐÃ KIỂM] cho NRO; Avatar cùng hãng dùng cách tương tự là [SUY LUẬN] (không tìm được nguồn map của Avatar) |
| Decal rải | Factorio | Một biome gồm ô nền, doodad (cây, đá), "tile patches" (mảng nứt, hố, vệt) và cây riêng; khó nhất là trông thật ở mọi mức zoom, phóng xa thì lộ lặp | [FFF-150](https://direct.factorio.com/blog/post/fff-150) | [ĐÃ KIỂM] |
| Decal, set piece | Cozy Grove | Thế giới 2D isometric, khu của mỗi gấu được sinh thủ tục từ set piece đã vẽ; phác ý tưởng và lên bảng màu cho set piece trước khi vẽ hoàn chỉnh | [Game Rant phỏng vấn lead artist](https://gamerant.com/cozy-grove-art-interview) (đọc qua r.jina.ai) | [ĐÃ KIỂM] |
| Thư viện vật theo bộ, điểm neo | MapleStory | Vật lấy theo `Obj/<oS>.img/<l0>/<l1>/<l2>` (bộ chủ đề, nhóm, món), có lật ngang `f`, thứ tự `z`, hoạt ảnh; mọi ảnh có `origin` làm điểm neo | [Obj.cpp](https://raw.githubusercontent.com/ryantpayton/MapleStory-Client/master/Gameplay/MapleMap/Obj.cpp), [Texture.cpp](https://raw.githubusercontent.com/ryantpayton/MapleStory-Client/master/Graphics/Texture.cpp) | [ĐÃ KIỂM] (client cộng đồng đọc dữ liệu gốc) |
| Thư viện vật, đặt tay | Bastion, Supergiant | Map isometric vẽ tay, ô, cây, sạp chợ đặt tay chứ không sinh thủ tục; tuyển hoạ sĩ môi trường 2D làm "isometric tilesets" và "set dressing", đưa map từ graybox tới bản cuối, dùng Photoshop và công cụ sửa map | [Engadget 2011](https://www.engadget.com/2011-04-07-bastion-preview.html), [Supergiant tuyển 2D Environment Artist](https://www.supergiantgames.com/blog/2d-environment-artist-supergiant) | [ĐÃ KIỂM] |
| Bóng đổ tách khỏi vật | Factorio | Tách bóng cây khỏi ảnh cây: đỡ tốn chỗ atlas, các bóng chồng nhau gộp lại nên không có mảng đen chồng đen | [FFF-227](https://www.factorio.com/blog/post/fff-227) | [ĐÃ KIỂM] |
| Bóng, ánh sáng tính sẵn | Ragnarok Online | Lightmap và ambient occlusion bake sẵn vào mặt đất | [GND](https://ragnarokresearchlab.github.io/file-formats/gnd/) | [ĐÃ KIỂM] |
| Xếp theo y | Godot | `y_sort_enabled` trên CanvasItem, chỉ xếp giữa các nút cùng `z_index` | [Godot CanvasItem](https://docs.godotengine.org/en/stable/classes/class_canvasitem.html) | [ĐÃ KIỂM] |
| Xếp theo chiều sâu | Cult of the Lamb | Mọi hình vẽ 2D rồi đặt vào thế giới 3D, vật 2D ghi độ sâu, xoay về phía camera; Spine bóp lưới cho có khối | [Massive Monster trả lời trên Steam](https://steamcommunity.com/app/1313140/discussions/0/3448087385671383167) (đọc qua r.jina.ai) | [ĐÃ KIỂM] |
| Lớp che, cận cảnh | MapleStory | Nền `Back` có kiểu lặp, thị sai `rx`, `ry`, độ trong `a`, cờ `front` để vẽ đè lên nhân vật | [MapBackgrounds.cpp](https://raw.githubusercontent.com/ryantpayton/MapleStory-Client/master/Gameplay/MapleMap/MapBackgrounds.cpp) | [ĐÃ KIỂM] |
| Nước động | Ragnarok Online | Mặt nước là mặt phẳng lặp vân, có biên độ sóng, tốc độ, độ cong, và chu kỳ đổi ảnh vân | [GND bản 1.8, 1.9](https://ragnarokresearchlab.github.io/file-formats/gnd/) | [ĐÃ KIỂM] |
| Nước động | Ngọc Rồng Online | Ô thác, ô dòng chảy vẽ khung theo `gameTick % 4` hoặc `% 8` | [TileMap.cs](https://github.com/nntruong02069999/ngoc-rong-online/blob/main/Client/Source/TileMap.cs) | [ĐÃ KIỂM] (dịch ngược) |
| Chỉnh màu đồng tông | Factorio | Chỉnh sáng, bão hoà toàn bộ sprite rồi sửa tay từng sprite hỏng; dùng LUT đổi bảng màu đêm thay lớp đen trong mờ; áp LUT cho ảnh bằng script công khai | [FFF-320](https://factorio.com/blog/post/fff-320), [factorio-LUT-tool](https://github.com/wube/factorio-LUT-tool) | [ĐÃ KIỂM] |
| Đồng nhất tài sản làm khác cách | Hades | Mô hình 3D nhân vật: tắt ánh sáng trong Substance, tô màu nền phẳng theo tranh 2D, vẽ tay nét viền đen để khớp tranh | [Game Developer](https://www.gamedeveloper.com/art/learn-how-supergiant-brought-i-hades-i-hand-painted-characters-to-life) | [ĐÃ KIỂM] |
| Đồng tông theo bảng màu | Cozy Grove | Lên bảng màu cho từng set piece; thế giới bắt đầu nhạt như sổ phác, tô màu dần khi chơi; ít tương phản để dễ tìm đồ | [Game Rant](https://gamerant.com/cozy-grove-art-interview) | [ĐÃ KIỂM] |
| Bộ nhớ, độ phân giải | Factorio | Sprite độ phân giải cao cần khoảng 2,4 GB VRAM; tách atlas theo nhóm vẽ cùng nhau (đất, bóng, GUI, icon); bật mipmap cho đất và decal để zoom xa không tụt khung | [FFF-227](https://www.factorio.com/blog/post/fff-227) | [ĐÃ KIỂM] |
| Bộ nhớ, đổi map | Ngọc Rồng Online | Đổi bộ ô thì xoá ảnh cũ (`texture = null`) rồi gọi dọn bộ nhớ trước khi nạp bộ mới | [TileMap.cs](https://github.com/nntruong02069999/ngoc-rong-online/blob/main/Client/Source/TileMap.cs) | [ĐÃ KIỂM] (dịch ngược) |

## 3. Điều học được từ từng nguồn

### 3.1 Don't Starve Together

- Tên trường cho thấy hai thứ tách nhau: hình ô và vân màu; ví dụ đất `rocky` dùng `noise_rocky`, bãi sỏi dùng `noise_pebblebeach`, cả hai đều có bản `mini` [ĐÃ KIỂM tiledefs.lua].
- Áp cho Bãi Biển: "cát khô", "cát ướt", "đá kè" là vân riêng, còn hình mép là mặt nạ dùng chung [SUY LUẬN].

### 3.2 Factorio

- Chuyển tiếp nên nằm phía nước, không lấn sang đất, để vùng đi được và hình vẽ khớp nhau [ĐÃ KIỂM FFF-199].
- Lớp chất liệu lớn cộng mặt nạ cho họ "thoát" khỏi việc vẽ ô 32x32 phải khớp nhau, hoạ sĩ vẽ thoải mái hơn [ĐÃ KIỂM FFF-214].
- Chỉnh màu toàn cục để cuối, khi phần lớn đồ hoạ đã xong, vì sợ phá tính nhất quán; nền phải giữ tương phản dịu để vật và icon nổi lên [ĐÃ KIỂM FFF-320].
- Áp cho Bãi Biển: LUT là bước cuối của khâu bake, nền cát không được bão hoà hơn vật [SUY LUẬN].

### 3.3 MapleStory

- Ba tầng dữ liệu tách bạch: ô theo bộ chủ đề, vật theo bộ chủ đề có neo, nền xa có thị sai và cận cảnh `front` [ĐÃ KIỂM client].
- Áp cho Bãi Biển: thư viện vật bờ biển nên là một "bộ chủ đề" (`map/thu-vien/` cho vật chung, thư mục map cho hải đăng, kè), mỗi vật có neo chân và cờ lật [SUY LUẬN].

### 3.4 Ragnarok Online

- Bóng và ánh sáng nằm sẵn trong mặt đất (lightmap), nước là lớp riêng có tham số sóng [ĐÃ KIỂM GND].
- Áp cho Bãi Biển: bóng vật tĩnh bake vào nền, nước động là lớp riêng điều khiển bằng vài số [SUY LUẬN].

### 3.5 Avatar TeaMobi và Ngọc Rồng Online

- Không tìm được tài liệu hay mã map của Avatar; repo server Avatar công khai chỉ có server Java và dữ liệu nén [ĐÃ KIỂM](https://github.com/nuhoangcodon99/Avatar_2x_Tea_Java).
- Bản PC các game TeaMobi viết bằng Unity [ĐÃ KIỂM](https://nomi.dev/posts/mod-teamobi-pc/).
- Mã dịch ngược Ngọc Rồng Online cho thấy cách TeaMobi làm map: ô 24 px, bộ ô theo map, nước động bằng khung [ĐÃ KIỂM, mục 2].
- Ảnh nền gốc của game này (`tai-lieu/anh-chuan/nen-avatar-style-goc.webp`) là mốc màu và góc nhìn: cỏ xanh tươi, đá viền xám, nước xanh dương có gạch gợn trắng [ĐÃ KIỂM ảnh, AGENTS.md mục 2].

### 3.6 Bastion, Hades

- Bastion: thế giới isometric vẽ tay ghép từ ô và vật đặt tay [ĐÃ KIỂM Engadget].
- Supergiant mô tả việc của hoạ sĩ môi trường 2D: vẽ, đưa vào pipeline, "beautify" map từ graybox theo yêu cầu kỹ thuật [ĐÃ KIỂM tin tuyển dụng].
- Hades cho thấy cách ép tài sản làm bằng công cụ khác về cùng một phong cách: bỏ ánh sáng của công cụ, màu phẳng theo tranh mẫu, nét vẽ tay [ĐÃ KIỂM Game Developer].
- Áp cho Bãi Biển: phác thảo khối màu hiện có (`map/phac-thao/bai-bien.png`) chính là graybox; GPT Image 2 là "công cụ khác" cần ép về một phong cách bằng hậu kỳ cố định [SUY LUẬN].

### 3.7 Cult of the Lamb, Cozy Grove

- Cult of the Lamb giải bài che khuất bằng độ sâu 3D thay vì xếp theo y [ĐÃ KIỂM]; game này là 2D nên giữ xếp theo y như hiện tại [SUY LUẬN].
- Cozy Grove lấy Don't Starve làm mốc tỉ lệ nhân vật, và ghi rằng góc isometric 2D là thử thách kỹ thuật lớn của đội hoạ [ĐÃ KIỂM Game Rant].

## 4. PixiJS 8: kiểm khả năng

Tài liệu đọc ngày khảo sát; vài trang là bản `dev` có thể mới hơn 8.21.0 của repo, cần thử lại trên bản đang dùng [SUY LUẬN].

| Việc | Cách làm trong PixiJS 8 | Tài liệu | Ghi chú |
| --- | --- | --- | --- |
| Tô vân lặp theo đa giác | `Graphics.poly(...).fill({ texture, textureSpace: 'global' })`: vân bám theo hệ toạ độ của Graphics, liền qua mọi hình; có `matrix` để co giãn vân | [Graphics Fill](https://pixijs.com/8.x/guides/components/scene-objects/graphics/graphics-fill) | [ĐÃ KIỂM]; WebGL1 cần ảnh cạnh luỹ thừa 2 để lặp, WebGL2 thì không |
| Tô vân lặp theo đa giác | `FillPattern` với `repetition: 'repeat'`, mặc định `textureSpace: 'global'` | [FillPattern](https://pixijs.download/dev/docs/scene.FillPattern.html) | [ĐÃ KIỂM] bản dev |
| Tô vân lặp hình chữ nhật | `TilingSprite` với `tilePosition`, `tileScale`, `tileRotation`; cắt theo đa giác bằng `mask` là Graphics | [Tiling Sprite](https://pixijs.com/8.x/guides/components/scene-objects/tiling-sprite), [Performance Tips](https://pixijs.com/8.x/guides/concepts/performance-tips) | [ĐÃ KIỂM]: mask hình chữ nhật nhanh nhất (scissor), mask Graphics nhì (stencil), mask Sprite đắt nhất (dùng filter) |
| Mesh có UV tự tính | `MeshSimple` hoặc `Mesh` + `MeshGeometry` (positions, uvs, indices); `wrapMode = 'repeat'` trên TextureSource | [Mesh](https://pixijs.com/8.x/guides/components/scene-objects/mesh), [Textures](https://pixijs.com/8.x/guides/components/textures) | [ĐÃ KIỂM] |
| Dải dọc đường cong (bọt sóng, mép kè) | `MeshRope` uốn ảnh theo dãy điểm, `textureScale > 0` thì lặp ảnh dọc dây | [Mesh](https://pixijs.com/8.x/guides/components/scene-objects/mesh) | [ĐÃ KIỂM] |
| Trộn hai vân bằng mặt nạ | `Mesh` với `Shader.from({ gl: { vertex, fragment }, resources })` đọc vân A, vân B, mặt nạ; hoặc `Filter` với `GlProgram` | [Mesh](https://pixijs.com/8.x/guides/components/scene-objects/mesh), [Filters](https://pixijs.com/8.x/guides/components/filters) | [ĐÃ KIỂM] API; Mesh rẻ hơn Filter vì không vẽ qua texture trung gian là [SUY LUẬN]; muốn chạy cả WebGPU phải viết thêm `gpuProgram` |
| Gợn nước | `DisplacementFilter` dùng kênh đỏ, xanh lá của ảnh làm độ lệch | [DisplacementFilter](https://pixijs.download/release/docs/filters.DisplacementFilter.html) | [ĐÃ KIỂM]; tài liệu hiệu năng ghi filter đắt, nên chỉ dùng vùng nhỏ hoặc máy tính |
| LUT, chỉnh màu | `ColorMapFilter` của pixi-filters (ảnh LUT, `mix` 0-1), `ColorMatrixFilter` có sẵn | [ColorMapFilter](https://pixijs.io/filters/docs/ColorMapFilter.html), [Filters](https://pixijs.com/8.x/guides/components/filters) | [ĐÃ KIỂM] |
| Cắt nền thành mảnh | Mỗi mảnh một Sprite; bật `cullable` hoặc `CullerPlugin` để bỏ mảnh ngoài màn | [Culler Plugin](https://pixijs.com/8.x/guides/components/application/culler-plugin), [Performance Tips](https://pixijs.com/8.x/guides/concepts/performance-tips) | [ĐÃ KIỂM]; culling tắt mặc định |
| Giữ toạ độ ô khi ảnh k=2 | `TextureSource.resolution` làm ảnh 2 px hiện bằng 1 đơn vị | [Textures](https://pixijs.com/8.x/guides/components/textures) | [ĐÃ KIỂM] thuộc tính; đặt `resolution: 2` cho nền mềm là [SUY LUẬN] |
| Giới hạn texture | `cacheAsTexture` trên khối lớn hơn 4096x4096 có thể hỏng tuỳ GPU; nên chia nhỏ | [Cache As Texture](https://pixijs.com/8.x/guides/components/scene-objects/container/cache-as-texture) | [ĐÃ KIỂM] |
| Giới hạn texture | WebGL2: 100% báo cáo có MAX_TEXTURE_SIZE từ 4096, 97% từ 8192; Android 76% từ 8192; iOS 100% từ 8192 | [Web3D Survey](https://web3dsurvey.com/webgl2/parameters/MAX_TEXTURE_SIZE) | [ĐÃ KIỂM] |
| Giảm bộ nhớ | KTX2, Basis qua `import 'pixi.js/ktx2'` trước `Assets.load`; AssetPack sinh sẵn bản nén và PNG dự phòng | [Compressed Textures](https://pixijs.com/8.x/guides/components/assets/compressed-textures) | [ĐÃ KIỂM]; vân vẽ mềm có thể lộ khối khi nén mạnh là [SUY LUẬN] |
| Giải phóng khi đổi map | `Assets.unload`, `texture.destroy()`, `texture.source.unload()` (rời GPU, giữ trong RAM) | [Textures](https://pixijs.com/8.x/guides/components/textures) | [ĐÃ KIỂM] |
| Xếp theo y | `zIndex` + `sortableChildren`, sắp lại tốn khi nhiều con | [Container](https://pixijs.com/8.x/guides/components/scene-objects/container) | [ĐÃ KIỂM] |

- Kết luận phần PixiJS: mọi thứ làm được, nhưng thứ rẻ nhất trên điện thoại vẫn là Sprite từ ảnh đã bake; shader trộn vân chỉ đáng dùng nếu bộ nhớ là nút thắt, vì mỗi px phải đọc 3-5 texture [SUY LUẬN].
- Nền mềm cần lọc tuyến tính riêng cho từng TextureSource vì `game/canh.js` đặt nearest làm mặc định toàn cục [ĐÃ KIỂM dòng 61; SUY LUẬN cách sửa].
- Ở s=2 với k=2, mỗi px ảnh trùng một px thiết bị nên tuyến tính hay nearest cho ra cùng kết quả và ảnh nét tuyệt đối; ở s=3 ảnh phóng 1,5 lần sẽ hơi mềm, đó là lý do có bản k=3 phụ [SUY LUẬN].

## 5. Đề xuất quy trình cho Bãi Biển

### 5.1 Hướng chung

- Giữ đúng ý người dùng: nền trống ghép từ chất liệu, vật lẻ vẽ riêng rồi đặt lên [SUY LUẬN].
- Không sinh cả map thành một bức tranh rồi phóng to: GPT Image 2 qua công cụ omp ra tối đa khoảng 1536x1024 mỗi lần, ghép 16 mảnh như Phố Cầu Son sẽ lệch tông ở đường nối và mờ khi phóng tới 3584 px [SUY LUẬN, dựa trên `map/README.md` mục 3].
- API gốc của gpt-image-2 cho cỡ tự do tới cạnh 3840 px (trên 2560x1440 là thử nghiệm) và nền trong suốt bản xem trước; nếu công cụ omp mở được cỡ này thì vân lặp 2048x2048 sinh thẳng được [ĐÃ KIỂM](https://developers.openai.com/api/docs/guides/image-generation), [ĐÃ KIỂM](https://developers.openai.com/api/docs/guides/tools-image-generation).
- `bai-bien/du-lieu.json` (đa giác đi được, nước, kè, cát, cỏ) là nguồn duy nhất; ảnh nền sinh ra từ đa giác nên va chạm và hình luôn khớp, ngược với Phố Cầu Son vốn đo đa giác trên ảnh đã duyệt [SUY LUẬN].
- Bake offline bằng Python (numpy, Pillow, OpenCV như `map/cong-cu/`), lúc chạy chỉ thêm lớp nước động [SUY LUẬN].
- Làm thử một khung 960x540 ô quanh gốc kè trước (có bãi cát, mép sóng, kè, chòi cứu hộ, vài thúng, nhân vật pixel B đứng thử), duyệt xong mới làm cả map [SUY LUẬN].

### 5.2 Độ phân giải, mảnh, bộ nhớ

- k=2 (2 px ảnh mỗi ô): nền 3584x2048 px, cắt 4x2 mảnh 1024x1024 px (đúng 512x512 ô như mảnh hiện tại), WebP có mất mát chất lượng khoảng 85 [SUY LUẬN].
- Ước tải về khoảng 2-4 MB cho cả nền ở WebP; con số thật phải đo sau lần bake đầu [SUY LUẬN].
- Bản k=3 chỉ dựng khi người dùng thấy hơi mềm trên màn 1440p; nạp theo s như hậu tố `@0.5x` của PixiJS [ĐÃ KIỂM hậu tố trong Performance Tips; SUY LUẬN áp dụng].
- Nạp nền với `resolution: 2` (hoặc co Sprite 0,5) để mọi toạ độ JSON vẫn là ô [SUY LUẬN].
- Không mipmap cho nền k=2 vì góc nhìn cố định không thu nhỏ; bật mipmap nếu sau này có góc nhìn xa [SUY LUẬN, Factorio bật mipmap vì zoom xa: FFF-227].
- Ngân sách GPU riêng map khoảng 30 MB nền + 1-2 atlas vật 2048x2048 (17-34 MB); đổi map thì `Assets.unload` nền cũ [SUY LUẬN].

### 5.3 Lớp nền: chất liệu

Mỗi chất liệu là một ảnh vân lặp 1024x1024 px (lặp mỗi 512 ô ở k=2), 2-3 biến thể, nhìn thẳng từ trên xuống, không bóng, không vật nổi [SUY LUẬN].

| Chất liệu | Vân | Ghi chú |
| --- | --- | --- |
| Cát khô | cát vàng ấm, hạt nhỏ, vệt gió mờ | tông sáng nhất nhưng không chói; Factorio cũng cam hoá cát vừa phải để nền không giành chỗ của vật (FFF-320) |
| Cát ướt | cát sẫm hơn một bậc, bóng nhẹ, vệt nước rút | dải 30-60 ô sát mép nước, cũng là dấu "đứng đây câu được" mà phác thảo đã nêu (`bai-bien.md` mục 13) |
| Cỏ, đất xóm chài | cỏ thấp xen cát, lối đất nện | tông lấy từ ảnh nền gốc Avatar |
| Đường dạo | gạch hoặc đất nện có viền | dùng lại cách vẽ lối có viền tối của map pixel |
| Mặt kè, sân hải đăng | đá khối, bê tông cũ có vết nứt | vết nứt và rêu để decal, không vẽ chết vào vân |
| Ghềnh đá | đá bazan đen, mặt phẳng đi được | phân biệt rõ với vách đá chặn |
| Nước nông | xanh ngọc trong, thấy cát và đá đáy | màu theo khoảng cách tới bờ |
| Nước sâu | xanh dương đậm | chuyển mềm từ nước nông theo trường khoảng cách |
| Rạn san hô | san hô nhìn qua nước | là decal dưới lớp nước, không phải vật |

Cách làm vân lặp từ GPT Image 2 [SUY LUẬN]:

- Sinh 1024x1024 ảnh vân nhìn thẳng từ trên xuống, kèm ảnh chuẩn phong cách.
- Dời ảnh nửa cạnh theo hai chiều, để GPT Image 2 vẽ lại dải chữ thập ở giữa bằng mặt nạ (inpaint), lặp tới khi không thấy đường nối.
- Kiểm bằng cách lát 3x3 rồi thu nhỏ xem có "lưới" lộ ra không (Factorio nói phóng xa mới lộ lặp: FFF-150).
- Thêm biến đổi tần số thấp lúc bake (nhiễu lớn đổi sáng tối, đổi tông 3-5%) để mỗi lần lặp khác nhau.

### 5.4 Mép: bờ cát, sóng, kè, ghềnh, bến

- Mặt nạ mỗi chất liệu dựng từ đa giác, làm mềm mép rồi cộng nhiễu và cắt ngưỡng bằng smoothstep hẹp: mép hữu cơ mà vẫn sắc, không nhoè [SUY LUẬN].
- Đặt dải chuyển tiếp phía nước như Factorio (FFF-199): vùng đi được giữ nguyên, cát ướt và bọt lấn ra mặt nước [ĐÃ KIỂM nguồn; SUY LUẬN áp dụng].
- Dải mép vẽ thành ảnh dài lặp ngang (ví dụ 1024x128 px) rồi uốn dọc đường cong lúc bake, cách giống Unity Sprite Shape [ĐÃ KIỂM Sprite Shape; SUY LUẬN áp dụng]:
  - bờ cát: viền cát ướt, đường bọt khô, vỏ sò vụn;
  - kè đá cạnh nam (hướng về camera): mặt đứng đá hộc cao khoảng 20-30 ô, chân có bọt; cạnh bắc chỉ thấy gờ trên mỏng;
  - ghềnh: viền đá đen ướt, rong;
  - bến gỗ: ván, cọc mỗi khoảng 26 ô như cầu gỗ Đồi Thông.
- Chọn ảnh mép theo góc cạnh (nam, bắc, đông, tây) giống "angle ranges" của Sprite Shape, vì góc 3/4 làm cạnh nam lộ mặt đứng còn cạnh bắc thì không [SUY LUẬN].
- Phần mép tĩnh bake vào nền; chỉ bọt sóng là động (mục 5.8) [SUY LUẬN].

### 5.5 Decal rải

- Rải bằng Poisson disk trong mặt nạ chất liệu, cấm trên lối chính 90-110 ô và quanh chỗ câu, như cách map hiện tại giữ lối thoáng [SUY LUẬN, luật lối từ `bai-bien.md` mục 3].
- Danh sách: vỏ sò, sao biển, rong dạt, dấu chân, vết bánh xe đẩy, vũng nước nhỏ, đá cuội, muống biển hoa tím, cỏ lác, vết nứt và rêu trên kè, rác dạt nhẹ (dép lào, phao xốp) gắn với nội dung câu rác [SUY LUẬN].
- Decal là ảnh nhỏ phẳng, không bóng, cùng LUT; bake vào nền, không thành vật [SUY LUẬN].

### 5.6 Vật lẻ bờ biển Việt Nam

Cỡ ô là ước lượng theo thước người 57 ô, trừ hải đăng lấy từ phác thảo; "Thư viện" là `map/thu-vien/`, "Riêng" là thư mục map [SUY LUẬN].

| Vật | Nơi để | Cỡ ước (ô) | Ghi chú |
| --- | --- | --- | --- |
| Hải đăng Mũi Ghềnh trắng đỏ | Riêng | cao 180 | sinh khổ dọc 1024x1536, lớp che, mờ khi người đứng sau; đèn quay là vật động vẽ code |
| Thuyền thúng (thúng chai) | Thư viện | 40-50 | 2-3 biến thể, có bản úp trên cát và bản nổi; bản nổi bập bềnh bằng code |
| Thuyền gỗ, ghe câu mũi cong sơn xanh đỏ có mắt thuyền | Thư viện | 140x50 | bản trên cát và bản neo; thư viện đã có thuyền gỗ pixel 109x46 dùng ở Đồi Thông |
| Mái chèo, neo, cuộn dây thừng | Thư viện | 15-40 | đặt cụm cạnh thúng |
| Giàn phơi lưới, đống lưới, phao xốp | Thư viện | giàn 120x70 | Bến Cây Gạo đã có giàn lưới pixel |
| Giàn phơi mực, cá khô | Thư viện | 100x60 | nét làng chài rất Việt |
| Chòi canh cứu hộ có cờ | Thư viện | 80x130 | cờ phất là khung động vẽ code |
| Chòi lá, dù lá dừa | Thư viện | 90x90 | hai cụm trên bãi cát |
| Ghế bố, ghế xếp, bàn nhựa ghế nhựa đỏ xanh | Thư viện | 20-40 | ghế nhựa đỏ đã có trong ảnh nền gốc |
| Quán hải sản mái lá Chú Năm | Riêng | 200x130 | có bể kính, thùng xốp, biển chữ để trống cho game viết |
| Xe đẩy bán hàng, thùng xốp, thùng đá, sọt tre, giỏ cá | Thư viện | 20-60 | gom thành cụm có ý nghĩa |
| Dừa thẳng, dừa nghiêng | Thư viện | cao 150-200 | lớp che, mờ khi đứng sau, lá đung đưa nhẹ bằng code nếu cần |
| Phi lao (rặng chắn gió) | Thư viện | cao 150 | chặn mép tây theo phác thảo |
| Bàng biển, dứa dại, xương rồng thấp | Thư viện | 40-120 | xen kẽ để mép map không đều |
| Đá ghềnh lớn, cụm đá bazan | Riêng | 60-150 | vách chặn, cùng bộ với ghềnh đá |
| Khối bê tông chắn sóng 4 chân | Thư viện | 40 | xếp dọc chân kè phía khơi |
| Cầu bến gỗ, cọc tre buộc thuyền | Riêng | rộng 100 | bến thúng phía nam |
| Phao cứu sinh, biển cảnh báo, cột đèn | Thư viện | 20-60 | |
| Am thờ nhỏ hoặc lăng Ông (cá Ông) | Riêng | 80x80 | gắn truyện biển của bác tài; nên hỏi người dùng trước |
| Hải âu, dã tràng, cua | Con vật | 10-30 | vẽ khung động, đúng dòng "Sự sống" của phác thảo |

### 5.7 Giữ đồng nhất phong cách giữa các lần sinh GPT Image 2

- Ảnh chuẩn phong cách: một tấm gồm 6-8 vật đã duyệt, một mẩu cát, một mẩu nước và một bóng người xám cao 57 ô làm thước; đính kèm mọi lần sinh, kèm ảnh không khí của map [SUY LUẬN, nối tiếp cách `map/README.md` mục 5 đang làm].
- Khối lời nhắc cố định, dán nguyên văn đầu mọi lời nhắc [SUY LUẬN]:
  - góc nhìn chéo từ trên xuống 3/4 giống ảnh chuẩn, camera cao, thấy nóc và mặt trước;
  - ánh sáng từ trên trái, mặt trên sáng, mặt phải dưới tối, cùng độ tương phản;
  - không bóng đổ xuống đất, không nền đất dưới chân, nền một màu phẳng hoặc trong suốt;
  - viền nâu đậm `#3F2E2B` đều nét, mảng màu 2-3 tông, chuyển mềm trong mảng, không ảnh chụp, không chữ;
  - nhiều vật một ảnh thì xếp rời nhau, cùng thước.
- Hướng sáng và bóng: bóng không lấy từ AI mà vẽ bằng code, cùng hướng (đổ xuống phải), cùng độ tối, nhân với nền; vật tĩnh thì bake bóng vào nền để không chồng đen như Factorio tránh (FFF-227) [ĐÃ KIỂM nguồn; SUY LUẬN áp dụng].
- Sinh to rồi thu nhỏ: vật nên chiếm ít nhất gấp đôi cỡ đích trong ảnh AI, thu về k=2 bằng lọc diện tích hoặc Lanczos rồi làm nét nhẹ; đây là nguồn chính của độ "nét" [SUY LUẬN].
- Hậu kỳ cố định cho mọi vật, chạy bằng script [SUY LUẬN]:
  - tách nền, alpha mép 1-2 px sạch, không quầng trắng;
  - vẽ lại viền ngoài cùng màu, cùng độ dày ở k=2;
  - kéo màu về ảnh chuẩn (khớp trung bình và độ lệch chuẩn trong không gian Lab), rồi áp chung một LUT như Factorio áp LUT cho sprite bằng script (FFF-320, factorio-LUT-tool);
  - ghép thử vật lên nền cát cạnh nhân vật pixel B, ra ảnh duyệt như `xem/` hiện có.
- Học Hades: ép mọi nguồn về "màu phẳng theo tranh mẫu + nét tay", không để mỗi lần sinh mang một kiểu ánh sáng riêng [ĐÃ KIỂM nguồn; SUY LUẬN áp dụng].
- Ghi `nguon` (ảnh nguồn, lời nhắc, số thứ tự) trong `vat.json` như hiện nay để sinh lại được [ĐÃ KIỂM `map/README.md` mục 5].

### 5.8 Bake ra ảnh và chạy nhẹ

Thứ tự bake [SUY LUẬN]:

1. Đọc `du-lieu.json`: đa giác chất liệu, đường bờ, kè, bến, vùng cấm decal.
2. Dựng mặt nạ từng chất liệu ở k=2, mép nhiễu, cắt ngưỡng.
3. Trộn vân lặp theo mặt nạ, cộng biến đổi tần số thấp.
4. Nước: màu theo trường khoảng cách tới bờ (nông tới sâu), rạn san hô, bóng kè trên nước.
5. Dải mép uốn theo đường cong (cát ướt, bọt khô, mặt đứng kè, viền ghềnh).
6. Decal rải.
7. Bóng của vật tĩnh (hướng cố định).
8. Một LUT chung cho cả nền.
9. Cắt mảnh 1024x1024 px WebP, ghi JSON, xuất ảnh duyệt toàn cảnh và khung 960x540 ô ở x2, x3.

Lớp lúc chạy, từ dưới lên [SUY LUẬN]:

| Lớp | Cách vẽ | Ghi chú |
| --- | --- | --- |
| Nền mềm | 8 Sprite mảnh, lọc tuyến tính, cullable | không filter |
| Lấp lánh mặt biển | TilingSprite vân lấp lánh 512 px, alpha thấp, trượt `tilePosition` chậm, mask Graphics đa giác nước | một mask stencil; trên điện thoại yếu có thể tắt |
| Bọt sóng bờ | 2-3 MeshRope dọc đường bờ, lệch pha, dịch ra vào và đổi alpha theo nhịp 3-5 giây | thay "gạch bọt sóng" mà phác thảo lo tốn draw call |
| Gợn quanh kè, thúng, ghềnh | vật động khung hình như gợn nước hiện có | cách Ragnarok, Ngọc Rồng: xoay vòng khung |
| Vật, NPC, người | xếp theo y bằng `neo`, `mo` khi người đứng sau | giữ nguyên định dạng `vat.json` |
| Lớp che cận cảnh | tán dừa, mái chòi, đỉnh hải đăng | như `lopTruoc` của Phố Cầu Son |
| Chỉnh màu sự kiện | ColorMapFilter chỉ trên khối cảnh trong giờ "Sáng sớm ra khơi", `mix` tăng giảm dần | thử khung hình trên điện thoại trước khi giữ |

- DisplacementFilter toàn biển chỉ là tuỳ chọn cho máy tính; điện thoại dùng lấp lánh trượt là đủ [SUY LUẬN, dựa trên "filters are expensive" của Performance Tips].
- Nếu sau này cần giảm bộ nhớ hơn nữa, chuyển nền sang KTX2 hoặc sang shader trộn vân (13,6 MB thay 29 MB), nhưng phải thử độ lộ khối và tốc độ tô trên máy yếu [SUY LUẬN].

### 5.9 Tiêu chí duyệt khung thử

- Ở s=2 trên điện thoại ngang và màn 1080p: không thấy mờ, không thấy đường nối mảnh, không thấy lưới lặp của vân khi xem toàn cảnh [SUY LUẬN].
- Ở s=3: chấp nhận được hoặc quyết định dựng bản k=3 [SUY LUẬN].
- Nhân vật pixel B đứng trên nền mềm không trông "dán lên"; đây là câu hỏi người dùng phải trả lời bằng mắt [SUY LUẬN].
- Mép cát ướt đọc ra là "đứng đây câu được"; bọt sóng không che phao [SUY LUẬN].
- Đo bộ nhớ GPU và thời gian nạp map trên một máy Android tầm trung [SUY LUẬN].

## 6. Rủi ro

- Luật phong cách: AGENTS.md chốt "cảnh là pixel 2D", "map vẽ thẳng pixel trên lưới ô", "không gradient mượt kiểu vector"; map mềm là đổi luật, cần người dùng chốt và sửa AGENTS.md trước khi làm thật [ĐÃ KIỂM AGENTS.md mục 3, mục 7].
- Lệch phong cách giữa các map: ba map pixel cạnh một map mềm sẽ thấy rõ khi đi qua cổng; người dùng phải chọn giữ hai kiểu hay vẽ lại dần [SUY LUẬN].
- Nhân vật pixel B trên nền mềm có thể trông như dán lên, đúng điều người dùng từng chê ở chiều ngược lại (nhân vật mềm trên map pixel) [ĐÃ KIỂM AGENTS.md mục 3; SUY LUẬN].
- GPT Image 2 trôi phong cách giữa các lần sinh và giữa các phiên bản mô hình; ảnh chuẩn và hậu kỳ cố định giảm chứ không xoá được [SUY LUẬN].
- Vân lặp từ AI hay có đường nối và chi tiết nổi bật làm lộ lặp; phải có biến thể và biến đổi tần số thấp [SUY LUẬN, Factorio cũng gặp ở FFF-150].
- Mờ khi phóng: k=2 hiện 1:1 ở s=2 nhưng phóng 1,5 lần ở s=3; bản k=3 tốn gấp 2,25 lần bộ nhớ [SUY LUẬN].
- Bộ nhớ và tải: nền gấp 4 lần pixel; trình duyệt điện thoại có thể đóng tab khi tổng bộ nhớ ảnh quá lớn, nhất là khi giữ nhiều map trong bộ nhớ cùng lúc [SUY LUẬN]; phải unload map cũ.
- Android: chỉ 76% máy có MAX_TEXTURE_SIZE 8192, nên không được dùng mảnh hay atlas lớn hơn 4096 [ĐÃ KIỂM Web3D Survey].
- Hình và va chạm lệch nhau nếu vẽ tay sửa ảnh nền sau khi bake; mọi sửa phải đi qua `du-lieu.json` hoặc một lớp "vẽ thêm" có ghi lại [SUY LUẬN].
- Định dạng và luật lọc: mặc định nearest toàn cục trong `game/canh.js` phải loại trừ nền mềm, nếu quên thì ở s lẻ sẽ răng cưa [ĐÃ KIỂM dòng 61; SUY LUẬN hệ quả].
- Nguồn dịch ngược (Ngọc Rồng Online) và client tự viết (MapleStory) chỉ để hiểu cách làm; không chép mã hay tài sản [SUY LUẬN].

## 7. Nguồn

- Don't Starve Together: [tiledefs.lua](https://github.com/taichunmin/dont-starve-together-game-scripts/blob/master/tiledefs.lua), [tilemanager.lua](https://github.com/taichunmin/dont-starve-together-game-scripts/blob/master/tilemanager.lua) (bản chép kịch bản game công khai).
- Factorio: [FFF-150](https://direct.factorio.com/blog/post/fff-150), [FFF-199](https://www.factorio.com/blog/post/fff-199), [FFF-214](https://factorio.com/blog/post/fff-214), [FFF-227](https://www.factorio.com/blog/post/fff-227), [FFF-320](https://factorio.com/blog/post/fff-320), [factorio-LUT-tool](https://github.com/wube/factorio-LUT-tool).
- Cult of the Lamb: [Massive Monster trên Steam](https://steamcommunity.com/app/1313140/discussions/0/3448087385671383167).
- Cozy Grove: [Game Rant phỏng vấn Noemí Gomez](https://gamerant.com/cozy-grove-art-interview).
- MapleStory: [MapleStory Worlds: Create a MapleStory TileMap](https://maplestoryworlds-creators.nexon.com/en/docs?postId=747), client cộng đồng [MapTilesObjs.cpp](https://raw.githubusercontent.com/ryantpayton/MapleStory-Client/master/Gameplay/MapleMap/MapTilesObjs.cpp), [Tile.cpp](https://raw.githubusercontent.com/ryantpayton/MapleStory-Client/master/Gameplay/MapleMap/Tile.cpp), [Obj.cpp](https://raw.githubusercontent.com/ryantpayton/MapleStory-Client/master/Gameplay/MapleMap/Obj.cpp), [MapBackgrounds.cpp](https://raw.githubusercontent.com/ryantpayton/MapleStory-Client/master/Gameplay/MapleMap/MapBackgrounds.cpp), [Texture.cpp](https://raw.githubusercontent.com/ryantpayton/MapleStory-Client/master/Graphics/Texture.cpp).
- Ragnarok Online: [GND, Ragnarok Research Lab](https://ragnarokresearchlab.github.io/file-formats/gnd/).
- TeaMobi: [TileMap.cs Ngọc Rồng Online (dịch ngược)](https://github.com/nntruong02069999/ngoc-rong-online/blob/main/Client/Source/TileMap.cs), [Mod game TeaMobi PC](https://nomi.dev/posts/mod-teamobi-pc/), [server Avatar 2.x](https://github.com/nuhoangcodon99/Avatar_2x_Tea_Java).
- Bastion, Hades: [Engadget Bastion preview](https://www.engadget.com/2011-04-07-bastion-preview.html), [Supergiant tuyển 2D Environment Artist](https://www.supergiantgames.com/blog/2d-environment-artist-supergiant), [Game Developer về nhân vật Hades](https://www.gamedeveloper.com/art/learn-how-supergiant-brought-i-hades-i-hand-painted-characters-to-life).
- Công cụ: [Tiled: Using Terrains](https://doc.mapeditor.org/en/stable/manual/terrain), [Godot: Using TileSets](https://docs.godotengine.org/en/stable/tutorials/2d/using_tilesets.html), [Godot CanvasItem](https://docs.godotengine.org/en/stable/classes/class_canvasitem.html), [Unity 2D Sprite Shape](https://docs.unity3d.com/Packages/com.unity.2d.spriteshape@10.0/manual/index.html).
- PixiJS 8: [Graphics Fill](https://pixijs.com/8.x/guides/components/scene-objects/graphics/graphics-fill), [FillPattern](https://pixijs.download/dev/docs/scene.FillPattern.html), [Tiling Sprite](https://pixijs.com/8.x/guides/components/scene-objects/tiling-sprite), [Mesh](https://pixijs.com/8.x/guides/components/scene-objects/mesh), [Filters](https://pixijs.com/8.x/guides/components/filters), [DisplacementFilter](https://pixijs.download/release/docs/filters.DisplacementFilter.html), [ColorMapFilter](https://pixijs.io/filters/docs/ColorMapFilter.html), [Textures](https://pixijs.com/8.x/guides/components/textures), [Cache As Texture](https://pixijs.com/8.x/guides/components/scene-objects/container/cache-as-texture), [Compressed Textures](https://pixijs.com/8.x/guides/components/assets/compressed-textures), [Culler Plugin](https://pixijs.com/8.x/guides/components/application/culler-plugin), [Container](https://pixijs.com/8.x/guides/components/scene-objects/container), [Performance Tips](https://pixijs.com/8.x/guides/concepts/performance-tips).
- Giới hạn WebGL: [Web3D Survey MAX_TEXTURE_SIZE WebGL2](https://web3dsurvey.com/webgl2/parameters/MAX_TEXTURE_SIZE).
- GPT Image 2: [OpenAI Image generation guide](https://developers.openai.com/api/docs/guides/image-generation), [Image generation tool](https://developers.openai.com/api/docs/guides/tools-image-generation).
- Trong repo: `AGENTS.md`, `map/README.md`, `map/phac-thao/bai-bien.md`, `map/phac-thao/bai-bien.png`, `tai-lieu/anh-chuan/nen-avatar-style-goc.webp`, `game/canh.js`, `game/loc-pixel.js`.
