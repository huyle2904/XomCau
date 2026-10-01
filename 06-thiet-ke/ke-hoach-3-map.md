# Kế hoạch 3 map đầu: Bến Ông Ba, Ao Làng, Bờ Sông

Tài liệu chung cho terminal chính (main) và hai terminal vẽ ("Vẽ map", "Vẽ sinh vật").
Ý tưởng bản đồ cũ (5 khu khoá theo cấp, xem `06-thiet-ke/map-da-du-dinh.md`) đã được người dùng bỏ; tài liệu này thay thế.
Cơ chế chuyển map theo `06-thiet-ke/chuyen-map.md` (cổng đường chạm là sang, cổng cửa và bến thì bấm, không khoá map bằng cấp hay tiền).
Trong lúc chờ main cập nhật `AGENTS.md`, mục 4 và 5 của tài liệu này thay cho mục 6 ("Map") của `AGENTS.md`; mọi mục khác của `AGENTS.md` vẫn bắt buộc.

## 0. Đã chốt với người dùng

- Trước mắt chỉ có 3 map, theo thứ tự người chơi đi: Bến Ông Ba (tân thủ), Ao Làng, Bờ Sông.
- Map rộng hơn một màn hình, camera bám nhân vật, dừng ở mép map (kiểu ben-dua, xem `05-tham-khao/ben-dua/bao-cao.md`).
- Map dựng bằng nền tách lớp cộng vật riêng; nhân vật giữ cao 100 px như hiện tại.
- Đây là web game chơi cả trên điện thoại: mọi cách làm phải tối ưu tải và bộ nhớ (mục 4.6).
- Phải đồng nhất artstyle hiện tại; vật vẽ một lần rồi dùng lại ở nhiều map.
- NPC hướng dẫn là Ông Ba (nhân vật mới), tặng cần câu đầu tiên.
- Mỗi map có sinh vật thường, sinh vật đặc biệt và rác.

## 1. Ba map

Đơn vị là px thế giới: 1 px thế giới = 1 px của nền chuẩn `02-asset-goc/nen-avatar-style-goc.webp`, người cao 100 px.
Khung nhìn mặc định của camera là 1672x941 px thế giới, đúng bằng nền chuẩn.

| id | Tên | Vai trò | Cỡ (px thế giới) | Bằng khoảng |
| --- | --- | --- | --- | --- |
| `ben-ong-ba` | Bến Ông Ba | map tân thủ, người mới vào ở đây | 2508x1411 | 1,5 x 1,5 màn |
| `ao-lang` | Ao Làng | map làng, chợ cá Bà Năm | 3344x1882 | 2 x 2 màn |
| `bo-song` | Bờ Sông | map sông, cá to, cần cùi khó câu | 4180x1411 | 2,5 x 1,5 màn |

```mermaid
flowchart LR
  BOB["Bến Ông Ba<br/>tân thủ"] <-->|"cổng đường"| AL["Ao Làng"]
  AL <-->|"cổng đường"| BS["Bờ Sông"]
  BS -.->|"bến đò, pending"| VB["Ven Biển (sau này)"]
```

### 1.1 Bến Ông Ba (tân thủ)

Không khí: góc vườn nhà Ông Ba ở đầu xóm, buổi sáng, yên và gọn; có đúng một chỗ câu nhỏ.

Bố cục phác (trên là bắc):

```text
+------------------------------------------------------------+
| bụi tre, hàng rào tre (chặn mép)                cây dừa    |
|   [Nhà lá Ông Ba]  sân đất   lu nước                       |
|      Ông Ba đứng ở hiên        bảng 1          lối đất ---->|  cổng tre đầu xóm
|   chuối        * spawn                          bảng 3     |  -> Ao Làng
|          vườn cỏ, hoa     bảng 2                           |
|                    +---------- ao nhỏ ---------+           |
|                    |   cầu ao gỗ (đứng câu)    |   chuối   |
|                    +---------------------------+           |
| bụi tre, mương nhỏ (chặn mép)                              |
+------------------------------------------------------------+
```

- Spawn: giữa map hơi về trái, cạnh bảng hướng dẫn 1, quay mặt xuống.
- Ông Ba đứng ở hiên nhà, cách spawn khoảng nửa màn, nhìn thấy ngay khi vào.
- Chỗ câu: ao nhỏ khoảng 560x320 px, một cầu ao gỗ đâm ra ao, đủ 3-4 người đứng câu; ngoài cầu ao thì bờ ao có hàng rào hoặc cỏ dày, không đứng câu.
- Ba bảng gỗ hướng dẫn (cùng một hình, dùng lại): bảng 1 cạnh spawn (đi lại), bảng 2 ở đầu cầu ao (câu cá), bảng 3 ở lối ra (sang Ao Làng bán cá, nâng cần). Ảnh bảng KHÔNG có chữ; chữ hiện bằng GUI khi lại gần.
- Cổng đường duy nhất: mép phải, cuối lối đất, có cổng tre đầu xóm và bảng chỉ đường "Ao Làng".
- Mép map còn lại chặn bằng cảnh vật (bụi tre, hàng rào tre, mương), không dùng tường vô hình.

### 1.2 Ao Làng

Không khí: giữ đúng tinh thần nền chuẩn hiện tại (ao lớn giữa làng, lối đá vòng quanh, cổng làng mái ngói đỏ, nhà ngói, chòi rơm), nhưng rộng gấp bốn và dựng lại theo lớp.
Nền chuẩn cũ là ảnh tham chiếu phong cách và bố cục, không cắt ra dùng.

- Giữa: ao lớn khoảng 1500x800 px, viền đá xám như nền chuẩn, lá sen và sen hồng, gợn nước gạch trắng ngắn.
- Lối đá vòng quanh ao, liền mạch, rộng ít nhất 140 px; có ghế băng, ghế nhựa đỏ rải quanh bờ.
- Phía trên: cổng làng mái ngói đỏ (trang trí), dãy 3-4 nhà ngói đỏ, cột loa phường gần giữa.
- Phía phải: chòi rơm chợ cá Bà Năm (Bà Năm đứng trước chòi).
- Góc dưới trái: giếng làng (chỗ bí mật của Cá Bống Của Tấm).
- Cây to (bàng hoặc đa), cây xoài, bụi hoa ở rìa; trang trí đặt ở rìa và quanh nhà, không lấn lối đi.
- Chỗ câu: đứng sát viền đá quanh ao, gần như cả vòng ao; góc ao gần bờ đá có hang cua (vùng câu riêng `ao-lang-bo-da` cho Cua Càng Máy Xúc).
- Cổng: mép trái về Bến Ông Ba; mép phải phía dưới ra Bờ Sông.

### 1.3 Bờ Sông

Không khí: bờ sông miền Tây, nước rộng, xuồng ba lá, cây bần, dừa nước, lục bình trôi.

- Sông chạy ngang suốt map, chiếm khoảng 40% chiều cao phía dưới; mép bờ cong tự nhiên, bờ đất và bãi cát xen cỏ.
- Bến gỗ dài đâm ra sông ở khoảng giữa map; đầu bến là vùng nước sâu (vùng câu `bo-song-nuoc-sau`, nơi có Cá Hô).
- Một rạch nhỏ đổ ra sông ở phía trái, có cầu khỉ bắc qua (đi được).
- Phía phải: bãi bùn ven sông (vùng câu `bo-song-bai-bun`, có Con Lươn Lẹo).
- Phía trên: đường đất ven sông, hàng rào, một nhà sàn hoặc chòi lá ven sông, cây bần, dừa nước, tre.
- Xuồng ba lá neo ở bến (trang trí).
- Cổng: mép trái về Ao Làng; bến đò ở mép phải là cổng `ben` chưa mở (pending, biển "Đò chưa chạy"), dành cho Ven Biển sau này.
- Chỗ câu: dọc bờ sông và trên bến gỗ; vùng thường gần bờ là `bo-song`.

## 2. Sinh vật theo map

Độ hiếm theo `HIEM` hiện có: Rác, Thường, Khá, Hiếm, Quý, Huyền Thoại, Thần Thoại.
"Đặc biệt" là con khó, đáng khoe của từng map (Hiếm trở lên).
Cột "Vẽ" ghi CÓ SẴN (đã có sprite trong `03-asset-xu-ly/x1/`) hoặc MỚI (phải vẽ).

### 2.1 Bến Ông Ba

| id | Tên | Hiếm | Nhóm | cm | Giá xu | Vẽ |
| --- | --- | --- | --- | --- | --- | --- |
| `ca-ro-dong` | Cá Rô Đồng | Thường | thường | 8-22 | 40 | CÓ SẴN |
| `ca-long-tong` | Cá Lòng Tong | Thường | thường | 3-7 | 10 | MỚI |
| `ca-lia-thia` | Cá Lia Thia Võ Sĩ | Hiếm | đặc biệt | 4-8 | 300 | MỚI |
| `dep-to-ong` | Dép Tổ Ong Lẻ | Rác | rác | | 5 | CÓ SẴN |
| `lon-mop` | Lon Móp | Rác | rác | | 20 | CÓ SẴN |

### 2.2 Ao Làng

| id | Tên | Hiếm | Nhóm | cm | Giá xu | Vẽ |
| --- | --- | --- | --- | --- | --- | --- |
| `ca-ro-dong` | Cá Rô Đồng | Thường | thường | 8-22 | 40 | CÓ SẴN |
| `ca-sac-ran` | Cá Sặc Rằn | Thường | thường | 10-20 | 50 | MỚI |
| `ca-chep` | Cá Chép | Khá | thường | 20-60 | 150 | CÓ SẴN |
| `ca-tre-trau` | Cá Trê Trâu | Hiếm | đặc biệt | 20-50 | 420 | CÓ SẴN |
| `ca-ro-phi-cong` | Cá Rô Phi Công | Hiếm | đặc biệt | 15-35 | 380 | CÓ SẴN |
| `cua-cang-may-xuc` | Cua Càng Máy Xúc | Quý | đặc biệt (bờ đá) | 10-25 | 1200 | CÓ SẴN |
| `ca-bong-cua-tam` | Cá Bống Của Tấm | Huyền Thoại | bí mật (giếng) | 10-18 | 9999 | CÓ SẴN |
| `non-la-thung` | Nón Lá Thủng | Rác | rác | | 8 | MỚI |
| `lon-mop` | Lon Móp | Rác | rác | | 20 | CÓ SẴN |
| `dien-thoai-vang` | Điện Thoại Cục Gạch Vàng | Rác | rác hiếm | | 800 | CÓ SẴN |

### 2.3 Bờ Sông

| id | Tên | Hiếm | Nhóm | cm | Giá xu | Vẽ |
| --- | --- | --- | --- | --- | --- | --- |
| `ca-linh` | Cá Linh | Thường | thường | 8-15 | 60 | MỚI |
| `ca-loc` | Cá Lóc | Khá | thường | 25-70 | 180 | CÓ SẴN |
| `ca-tra` | Cá Tra | Khá | thường | 40-90 | 220 | MỚI |
| `con-luon-leo` | Con Lươn Lẹo | Hiếm | đặc biệt (bãi bùn) | 30-80 | 400 | CÓ SẴN |
| `tom-cang-xanh` | Tôm Càng Xanh Lực Sĩ | Hiếm | đặc biệt | 15-30 | 480 | MỚI |
| `ca-ho` | Cá Hô Khổng Lồ | Quý | đặc biệt (nước sâu) | 80-200 | 2500 | MỚI |
| `banh-xe-dap` | Bánh Xe Đạp Cong | Rác | rác | | 15 | MỚI |
| `luc-binh` | Lục Bình Trôi | Rác | rác | | 3 | MỚI |

Để dành cho map biển sau này: `kraken-con` (Kraken Con Chưa Cai Sữa).

### 2.4 Mô tả 10 sinh vật mới (để vẽ)

Theo mục 5 `AGENTS.md`: nhìn ngang, đầu quay phải, viền nâu đậm dày, vảy và vây 2-3 tông, con hiếm có biểu cảm hoặc phụ kiện hài.

| id | Hình | Hành vi khi câu | Câu meme | Cỡ x1 (px) |
| --- | --- | --- | --- | --- |
| `ca-long-tong` | cá nhỏ thon bạc ánh xanh, vây đuôi chấm cam, mắt to ngơ ngác | rỉa mồi lăng tăng, phao giật liên tục | Nhỏ xíu mà đông như kiến, câu hoài không hết. | 42 |
| `ca-lia-thia` | cá xiêm đỏ ánh xanh, vây dài phấp phới như áo choàng, đeo băng đô đỏ, mặt hầm hố | cắn câu xong còn quẫy đòi đánh tiếp | Thấy gương là lao vào đánh, kể cả gương chiếu hậu. | 48 |
| `ca-sac-ran` | cá dẹt màu ô liu, sọc đen chéo, vây bụng dài như sợi chỉ | ăn mồi chậm, phao nghiêng từ từ | Phơi khô nướng than, nhậu với bạn hiền. | 48 |
| `non-la-thung` | nón lá cũ ngả vàng, thủng một lỗ to, dây quai đứt | kéo lên nặng nước | Đội lên vẫn thấy trời, theo nghĩa đen. | 34 |
| `ca-linh` | cá nhỏ bạc, lưng xanh nhạt, đuôi đỏ vàng | đi theo đàn, cắn liên tục | Mùa nước nổi về, kéo theo cả nồi lẩu bông điên điển. | 44 |
| `ca-tra` | cá da trơn xám bạc thân dài, râu ngắn, bụng trắng | kéo dai sức, lượn vòng dưới đáy | Ăn tạp, lớn nhanh, xuất khẩu đi khắp thế giới. | 60 |
| `tom-cang-xanh` | tôm càng xanh, hai càng xanh dương to vạm vỡ như tạ tay, ưỡn ngực | kẹp mồi chạy giật lùi | Tập tạ bằng chính hai cái càng của mình. | 58 |
| `ca-ho` | cá to vảy lớn ánh vàng bạc, đầu to, môi dày, mắt hiền như ông cụ, vẻ oai | kéo cực mạnh, cần yếu là đứt dây | Ông hoàng sông Mê Kông, cần cùi đừng mơ. | 62 |
| `banh-xe-dap` | bánh xe đạp cũ cong vênh, nan gãy, rêu bám | kéo lên quay vòng vòng | Xe đạp của ông nội, giờ chỉ còn cái bánh. | 38 |
| `luc-binh` | cụm lục bình xanh có một bông tím, rễ rũ, một con ốc bám | mắc lưỡi, kéo nhẹ tênh | Trôi từ thượng nguồn về, mang theo hai con ốc. | 38 |

## 3. NPC Ông Ba

- Ông lão câu cá hiền lành trong xóm: tóc bạc ngắn, râu bạc, nón lá, áo bà ba nâu, quần dài đen, dép lào.
- Làm trên rig ghép mảnh như mọi nhân vật (mục 4 `AGENTS.md`), không vẽ riêng một sprite nhân vật.
- Bộ đồ dùng đúng các id sau để map và GUI gọi được:
  - `toc: 'toc-ong-ba'`: tóc bạc ngắn kèm râu bạc vẽ trên xương đầu (râu nằm trên lớp mặt).
  - `ao: 'ao-ba-ba-nau'`: áo bà ba nâu tay dài, hàng nút trước, vẽ bằng code lên dáng mảnh như `ao_dai`.
  - `quan: 'quan-dai-den'`: quần dài đen tới mắt cá.
  - `dep: 'dep-lao-xanh'` (có sẵn), `non: 'non-la'` (có sẵn).
- Đồ mới mặc được cho mọi nhân vật như luật mục 4 (người chơi cũng mua được sau này).
- Bà Năm (chợ cá, Ao Làng) giữ bộ đồ hiện tại.

Vòng hướng dẫn (để bước GUI làm sau; map chỉ cần chỗ đặt):

1. Bảng 1: cách đi (phím, chạm, bấm đường).
2. Nói chuyện với Ông Ba: chào, nhận Cần Tre và 20 giun.
3. Bảng 2 ở cầu ao: quăng cần, chờ phao chìm hẳn rồi giật, giữ để kéo.
4. Câu được con đầu tiên, Ông Ba khen, chỉ Giỏ cá.
5. Bảng 3 ở lối ra: sang Ao Làng bán cá cho Bà Năm, tích tiền nâng cần.

Quà là Cần Tre (cần thấp nhất đang có), không vẽ cần mới.

Cần khuyến nghị (cho chip độ hợp ở `chuyen-map.md` mục 3.6): Bến Ông Ba hợp Cần Tre; Ao Làng: Cần Tre câu được cá thường, cá đặc biệt cần nâng Cần Tre; Bờ Sông hợp Cần Máy, Cần Tre quá yếu với cá Khá trở lên.

## 4. Cách dựng map

### 4.1 Lớp

Vẽ từ dưới lên:

1. `nen`: ảnh nền đã ghép sẵn (bake) gồm mọi thứ phẳng, không bao giờ che nhân vật: cỏ, lối đất, lối đá, cát, bùn, mặt nước, viền bờ, bóng đổ của vật, hoa và cỏ nhỏ, đá nhỏ, lá sen tĩnh.
   Cắt thành mảnh 1024x1024 webp.
2. `nuoc-dong`: vài hình động nhỏ trên mặt nước (gợn nước gạch trắng, lục bình trôi, sen đung đưa); không xếp theo y.
3. `vat`: vật đứng (nhà, cây, cổng, hàng rào, ghế, giếng, cột loa, xuồng neo cạnh bờ...) cùng nhân vật và NPC, xếp trước sau theo y của chân.
   Mỗi vật neo ở giữa đáy, có hộp chặn nhỏ ở chân; vật cao (nhà, cây to) có cờ `mo`: nhân vật đi ra sau thì vật mờ còn khoảng 45%.
4. Vật nằm phẳng đi lên được (cầu ao, bến gỗ, cầu khỉ) vẽ vào `nen`, và vùng của nó cộng vào vùng đi được.

### 4.2 Cách làm nền

Đề xuất mặc định (terminal "Vẽ map" được đổi nếu chứng minh bằng ảnh rằng cách khác đẹp và khớp hơn):

- Sinh bằng AI các ô chất liệu liền mạch (tileable) theo đúng phong cách nền chuẩn: cỏ (2-3 biến thể), lối đất đỏ, lối đá lát, cát, bùn, mặt nước.
- Ghép bằng script (`src/map_xom.py`) theo hình dạng khai báo trong dữ liệu map (đa giác, nét lối đi), mép giữa hai chất liệu mềm và có răng cưa tự nhiên như nền chuẩn.
- Viền bờ ao đá, mép bờ sông, bụi cỏ mép lối là chuỗi hình nhỏ rải theo đường viền, rồi bake vào `nen`.
- Rải hoa, cỏ, đá nhỏ bằng script có hạt ngẫu nhiên cố định để không lặp lộ.
- Bóng đổ của vật đứng bake vào `nen` (bóng nâu than mờ, không đen).
- So bản ghép với nền chuẩn cạnh nhau ở cùng tỉ lệ trước khi làm tiếp.

### 4.3 Vật (thư viện dùng chung)

- Vật sinh bằng sheet AI theo mục 3 `AGENTS.md` (nền trong suốt, lưới đều, mỗi ô một vật, không chữ, không bóng dưới chân), dùng nền chuẩn làm ảnh tham chiếu.
- Xử lý như cảnh: `extract_sprites`, `nang_vung_toi`, `thu_nho_khop_nen` về đúng cỡ thế giới (mục 5.2); giữ pixel mềm, không ép bảng màu.
- Gom vào atlas dùng chung cho mọi map, trang tối đa 2048x2048 webp, kèm bảng kê từng vật: `id`, `file`, `khung`, `neo`, `chan` (hộp chặn), `mo`, `nguon` (sheet nào, ô nào), `anhThamChieu`.
- Một vật vẽ một lần, dùng ở nhiều map; biến thể màu (mái ngói đỏ, nâu) làm bằng code nếu được.

### 4.4 Dữ liệu map

Mỗi map một file JSON, theo kiểu `Map` và `Cong` ở `06-thiet-ke/chuyen-map.md` mục 4, cộng:

- `nen`: danh sách mảnh ảnh nền (file, x, y).
- `vat`: danh sách `{ id, x, y, lat }` (lat = lật ngang).
- `diDuoc`: đa giác vùng đi được; `chan`: đa giác hoặc hộp vùng cấm thêm (ngoài hộp chặn của vật).
- `nuoc`: đa giác mặt nước, mỗi cái có `vungCau` (id vùng câu dùng để chọn bảng sinh vật).
- `choCau`: đa giác chỗ đứng câu, kèm hướng quay mặt ra nước.
- `npc`: `{ id, ten, tp, x, y, huong }`; `bang`: chỗ đặt bảng hướng dẫn (id, x, y).
- `spawn` cho người mới (chỉ Bến Ông Ba), `diemDenNhanh`, `cong` (vung, spawn, nhan, den).

### 4.5 Camera và đi lại

- Camera bám nhân vật, kẹp trong mép map; độ phóng = max(độ phóng người chơi, rộng khung / rộng map, cao khung / cao map), như ben-dua.
- Mặc định thấy 1672x941 px thế giới; tuỳ chọn "Góc nhìn" có sẵn trong Cài đặt đổi độ phóng.
- Đi bằng phím và bấm chạm vào đường (tìm đường trên lưới thô khoảng 16 px để tránh vật).

### 4.6 Tối ưu cho điện thoại (bắt buộc)

- Không có ảnh nào lớn hơn 2048 px một cạnh; nền cắt mảnh 1024, chỉ giữ trong GPU các mảnh trong khung nhìn cộng một vòng.
- Một lớp nền bake duy nhất, không chồng 4 lớp RGBA full map; vùng nước, vùng đi được, chỗ câu là dữ liệu đa giác, không phải ảnh.
- Thư viện vật dùng chung, tải một lần; map chỉ tải nền của nó.
- Ngân sách: nền mỗi map tối đa khoảng 2,5 MB tải về; thư viện vật tối đa khoảng 3 MB; bộ nhớ ảnh GPU khi đang ở một map dưới khoảng 64 MB.
- Không dùng filter (blur, glow) trên vật của map mỗi khung hình; mờ vật bằng alpha.
- Độ phân giải canvas tối đa DPR 2.
- Vật ngoài khung nhìn bị bỏ qua khi vẽ (cull).
- Tải trước map kề khi tới gần cổng (theo `chuyen-map.md`), bỏ map cũ khỏi bộ nhớ sau khi sang.

## 5. Bộ luật để đồng nhất artstyle (map)

### 5.1 Chung

- So mọi thứ với `02-asset-goc/nen-avatar-style-goc.webp` (góc nhìn, màu, độ nét, tỉ lệ) và `02-asset-goc/sheet-nhan-vat-4-huong.webp` (tỉ lệ người).
- Góc 3/4 nhìn từ trên xuống như nền chuẩn: nhà thấy mặt tiền và mái, cây thấy tán tròn và gốc.
- Ánh sáng ban ngày từ trên bên trái, màu tươi ấm; mỗi mảng 2-3 tông, sáng phía trên.
- Viền và vùng tối là nâu than (`#3F2E2B`, `#362824`), không đen tuyền.
- Màu mốc lấy bảng màu mục 2 `AGENTS.md` (cỏ `#77C947`, nước `#3CBBF0`, lối đá `#EADBBD`, đá viền ao `#D7D5D4`, ngói `#D94935`, mái rơm `#F0BE59`, gỗ `#A66E3C`).
- Pixel mềm: không ép lưới, không ép bảng màu, không làm nét lại sau `thu_nho_khop_nen`.
- Đồ vật, công trình quen thuộc với làng quê, sông nước miền Tây Việt Nam.
- Không chữ trong ảnh (bảng gỗ để trống, chữ do GUI).

### 5.2 Tỉ lệ (người 100 px)

| Vật | Cỡ trên map (px) |
| --- | --- |
| Ghế nhựa đỏ | khoảng 31x34 (như nền chuẩn) |
| Ghế băng gỗ | rộng khoảng 112 (như nền chuẩn) |
| Cửa nhà | cao 120-130 |
| Nhà một gian (lá, ngói) | rộng 340-440, cao 300-380 |
| Chòi rơm, chòi lá | rộng 200-260 |
| Cổng làng mái ngói | rộng 300-360 |
| Cây to (bàng, đa, xoài) | cao 280-380 |
| Cây dừa, dừa nước | cao 350-420 / 160-220 |
| Cây chuối | cao 170-210 |
| Bụi tre | cao 220-300 |
| Giếng | rộng 90-110 |
| Lu nước | cao 45-55 |
| Bảng gỗ hướng dẫn | cao 75-90 |
| Xuồng ba lá | dài 260-320 |

Số nào lệch thì đặt cạnh người 100 px chụp lại rồi chỉnh, không đoán.

### 5.3 Map

- Lối đi liền mạch, đủ rộng (ít nhất 140 px), đi hết được mọi chỗ quan trọng.
- Mép map không phải cổng phải chặn bằng cảnh vật, không tường vô hình.
- Cổng nằm cuối một lối đi nhìn thấy, có bảng chỉ đường.
- Chỗ đứng câu nhìn ra là biết (bờ đá, cầu ao, bến gỗ), không câu ở chỗ cấm.
- Trang trí dày ở rìa và quanh nhà, thưa ở lối đi và chỗ câu.
- Gợn nước là gạch trắng ngắn, lá sen và sen hồng làm điểm nhấn (như nền chuẩn).

## 6. Chia việc

### Terminal "Vẽ map"

Đợt 1 (giao ngay):

- Thư viện vật cho Bến Ông Ba (mục 1.1, cộng những vật Ao Làng và Bờ Sông sẽ dùng lại nếu tiện).
- Nền và dữ liệu Bến Ông Ba.
- Trang chạy thử `src/man-hinh/22-map-chay-thu.html` (+ `map-chay-thu.js`): tải map JSON, vẽ nền mảnh, vật xếp theo y và mờ khi đi sau, nhân vật rig đi bằng phím và bấm, va chạm, camera, cổng (Bến Ông Ba tạm nối tới một map trống báo "Đang làm"), quăng cần thử ở chỗ câu, lớp gỡ lỗi bật bằng phím hiện vùng đi được, nước, chỗ câu, cổng.
- Main duyệt ảnh với người dùng rồi mới giao đợt 2.

Đợt 2 (sau khi duyệt): Ao Làng, Bờ Sông, nối cổng ba map.

### Terminal "Vẽ sinh vật"

- 10 sinh vật mới ở mục 2.4: sheet AI (theo `sheet-ca-rac.webp`), bản pixel x1, x4, bóng chưa mở, atlas; bản mềm trong cảnh khai báo trong `CA` của `src/nhan_vat_manh.py`.
- NPC Ông Ba: các món ở mục 3 trên rig.

### Ranh giới sửa file

| Ai | Được sửa, tạo | Không đụng |
| --- | --- | --- |
| Vẽ map | `02-asset-goc/map/`, `src/map_xom.py` (mới), `03-asset-xu-ly/map/`, `src/man-hinh/22-map-chay-thu.html`, `src/man-hinh/map-chay-thu.js`, ảnh `04-man-hinh/22-map-*` | `src/nhan_vat_manh.py`, `src/xu_ly_sprite.py`, `03-asset-xu-ly/nhan-vat/`, file GUI, `AGENTS.md`, `index.html` |
| Vẽ sinh vật | `02-asset-goc/sheet-sinh-vat-*.webp`, `src/xu_ly_sprite.py`, `src/nhan_vat_manh.py`, `src/dot_bien.py`, `03-asset-xu-ly/x1`, `x4`, `bong`, `atlas.*`, `03-asset-xu-ly/nhan-vat/`, ảnh `04-man-hinh/23-*` | `src/map_xom.py`, `03-asset-xu-ly/map/`, trang map, file GUI, `AGENTS.md`, `index.html` |
| Main | `AGENTS.md`, `index.html`, `06-thiet-ke/`, dữ liệu GUI (`gui-xem-truoc-man.js`) | |

Giao diện giữa hai terminal: trang chạy thử map đặt Ông Ba bằng bộ đồ ở mục 3; khi rig chưa có món mới thì tạm dùng `{ toc: 'toc-ngan', ao: 'ao-ba-lo-trang', quan: 'quan-dui-xanh', dep: 'dep-lao-xanh', non: 'non-la' }`.
`python src/nhan_vat_manh.py` xoá rồi tạo lại `03-asset-xu-ly/nhan-vat/manh/`: trang map có thể lỗi tải rig trong vài giây lúc đó, tải lại trang là hết.

## 7. Còn mở (main sẽ hỏi người dùng khi cần)

- Tên map tân thủ "Bến Ông Ba" là tên tạm.
- Nội dung chữ của bảng hướng dẫn và lời Ông Ba làm ở bước GUI.
- Giá xu, cỡ cm, công thức độ hợp cần là số đề xuất, chỉnh khi làm kinh tế.
