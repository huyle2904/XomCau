# Thiết kế game Khe Nứt Thủy Cung

Tài liệu này gộp phần còn đúng hướng của kế hoạch 3 map và cơ chế chuyển map (bản cũ của hai tài liệu đó còn trong mốc git `truoc-chuan-hoa`).
Ở đây chỉ có thiết kế và luật chơi; cách dựng, định dạng dữ liệu và code nằm ở README của từng phần.
Mọi con số (giá, cỡ, thời gian, sức chứa) là số đề xuất để thử, chỉnh khi làm kinh tế và khi đo trên điện thoại.

| Cần gì | Đọc ở đâu |
| --- | --- |
| Luật lưới 960x540, định dạng JSON map (cổng, nước, va chạm, NPC), cách dựng map | `map/README.md` |
| Phác thảo 3 map v2: khu, chỗ câu, NPC có việc, sự sống, sự kiện | `map/phac-thao/` |
| Sinh vật: map, độ hiếm, cỡ cm, giá, loại nước | `sinh-vat/du-lieu.json` |
| NPC: tên, bộ đồ, vai, chợ, lời thoại | `npc/du-lieu.json` |
| Cần, mồi, skin, giá đồ mặc | `vat-pham/du-lieu.json` |
| Code game, cách chạy, số đã cài trong code | `game/README.md` |
| Luật hình ảnh | `AGENTS.md` |
| Tham khảo ben-dua (map cuộn, camera, phòng) | `tai-lieu/tham-khao/ben-dua/bao-cao.md` |

## 1. Các map và nội dung

Nội dung trước, map sau: mỗi map phải có lý do riêng để người chơi tới và quay lại, chốt trên giấy trước khi dựng.
Một map chỉ được dựng khi đã rõ: loài cá riêng của map (theo từng loại nước), NPC tương tác được, cửa hàng hoặc việc riêng, sự kiện riêng.
Thà ít map mà map nào cũng đặc sắc, còn hơn nhiều map giống nhau làm game loãng.

| id | Tên | Vai trò | Trạng thái |
| --- | --- | --- | --- |
| `ben-ong-ba` | Bến Cây Gạo | Map tân thủ: làng quê đồng bằng, Ông Ba tặng cần đầu tiên, nước hiền, cá nhỏ | Đã dựng v2 trên lưới 960x540, có trong game |
| `pho-cau-son` | Phố Cầu Son | Map phố, chợ của game: mọi cửa hàng NPC, cá hồ phố, cá sông phố, thi câu | Đã dựng v2 (`map/pho-cau-son/`), có trong game: cá theo 5 loại nước, 9 NPC, tàu buýt sông, Thi câu Hồ Son; đặc sản bà Sáu chưa làm |
| `doi-thong-thac-bac` | Đồi Thông Thác Bạc | Map cao nguyên: cá nước lạnh hiếm, cắm trại, vườn dâu, cá hồi vượt thác | Đã dựng v2 (`map/doi-thong-thac-bac/`, map dọc 1280x1536 ô), có trong game: xe khách từ Phố Cầu Son, cá theo 4 loại nước, 6 NPC (mồi dâu, đổi rác, ảnh check-in), Cá hồi vượt thác; đồ cắm trại, thuê ngựa chưa làm |
| `ao-lang`, `bo-song` | Ao Làng, Bờ Sông | Map cũ | Tạm gác, đã ẩn khỏi game (bản lưu đang ở đó vào lại Bến Cây Gạo), giữ dữ liệu để làm lại sau |
| `bai-bien` (phác thảo) | Bãi Biển | Map biển | Chờ duyệt bố cục: đất trái, biển phải, kè đá vươn ra hải đăng; nối từ Cầu Phố của Phố Cầu Son; chưa dựng hoặc mở trong game |

```mermaid
flowchart LR
  BOB["Bến Cây Gạo<br/>làng, tân thủ"] <-->|"xe buýt"| PHO["Phố Cầu Son<br/>phố, cửa hàng"]
  PHO <-->|"xe khách"| DOI["Đồi Thông Thác Bạc<br/>cao nguyên"]
  PHO -.->|"Cầu Phố, sau này"| BIEN["Bãi Biển"]
```

### 1.1 Mỗi map khác nhau ở đâu

| | Bến Cây Gạo | Phố Cầu Son | Đồi Thông Thác Bạc |
| --- | --- | --- | --- |
| Cảnh | làng quê, sông, ruộng | phố, hồ, quảng trường, sông kè | thác, suối đá, hồ thông, rừng thông |
| Loại nước | sông, mương, ruộng | hồ, quanh đảo, đài phun nước, sông, sông sâu | vực thác, suối, hồ, bè cá |
| Cá riêng | 11 con cá đồng, cá nhỏ dễ câu | 21 con cá hồ phố và cá sông phố (3 con mới) | 10 con cá nước lạnh, đều mới |
| Cửa hàng | Ông Ba thu mua cá, chú Tư bán giun | cần, mồi, đồ mặc, bạn đồng hành, xe, đồ uống, thu mua cá | đồ cắm trại, mồi dâu, thuê ngựa, đổi rác lấy quà, chụp ảnh |
| Sự kiện | Đò cập bến | Thi câu Hồ Son | Cá hồi vượt thác |
| NPC động (cả 3 map) | Anh Bảnh chạy xe máy, 5 nhân vật mạng chế ghé nói chuyện, Tư Chích chích điện, Ba Chọi nhảy sông | như cột trái | như cột trái |
| Cần hợp | Cần Tre | Cần Tre, cá Quý cần nâng cần | Cần Máy trở lên |

- Mỗi loài chỉ ở một map (trường `map` trong `sinh-vat/du-lieu.json`), nên muốn đầy sổ cá phải đi đủ map.
- Sự kiện chạy theo giờ thật, cùng lịch cho mọi người (giờ máy chủ), lịch và hiệu ứng ở `choi-chung/du-lieu.json`; cách làm ở `choi-chung/README.md` mục Sự kiện theo map.
  Cả ba sự kiện đã có trong game.
- Thi câu Hồ Son khác phác thảo (`map/phac-thao/pho-cau-son.md` mục 7) ở hai chỗ: bảng tính theo map (mọi người ở Phố Cầu Son cùng một vòng thi); thưởng xu theo hạng 1 tới 3, còn "danh hiệu tuần" thành danh hiệu giữ mãi "Vua Hồ Son" mở khi thắng một vòng (chưa có bảng tuần).
- Trong một map, mỗi loại nước có nhóm cá riêng (trường `nuoc`), nên đứng câu ở chỗ khác nhau ra cá khác nhau.
- NPC động (`npc/npc-dong.json`, thiết kế `tai-lieu/thiet-ke/npc-dong.md`, code `game/npc-dong.js`): sự kiện nhỏ chen giữa các sự kiện lớn, cùng giờ chung, một map một NPC động một lúc, khoảng 1 tới 2 phút lại có một người ra.
  - Nhân vật mạng chế (tên chế, chỉ gợi ngoại hình, câu meme viết lại sang chuyện câu cá): Anh Bảnh chạy xe máy qua lối chính, dừng chào khi người chơi đứng gần; Anh Lê Phú, Chú Trường, Bác Huấn, Anh Lâm Dẻ, Thầy Lộc đi bộ tới đứng cạnh người chơi nói câu cửa miệng (câu được cá hay sổng cá thì có câu riêng).
  - Tư Chích (nhân vật bịa) chích điện người đang câu: mất lượt câu đang dở, khoá điều khiển 2 giây, rung màn, loa phường; không mất xu, cá, mồi; người mới (dưới cấp 2 hay đang làm hướng dẫn) không bị giật, hắn giật người câu giả để xem.
  - Ba Chọi (nhân vật bịa) bị hai công an xã dí, nhảy xuống nước gần người chơi: gợn lớn, loa phường, nước động 90 giây trong 120 ô (cá cắn chậm gấp đôi, phao đang chờ thì cá chạy), rồi bình thường lại.

### 1.2 Cá của Phố Cầu Son

| Loại nước | Loài |
| --- | --- |
| `ho` (hồ) | Cá Chép, Cá Trắm Cỏ Ăn Chay, Cá Sặc Rằn, Cá Rô Phi Công, Cá Diêu Hồng, Dép Tổ Ong Lẻ, Heo Đất Mẻ Tai |
| `quanh-dao` (quanh đảo tháp, dưới Cầu Son) | Cá Hường, Rùa Tai Đỏ Lì Lợm, Cá Koi Đại Gia, Cá Chép Hóa Rồng; cũng ra Cá Trắm Cỏ Ăn Chay, Heo Đất Mẻ Tai |
| `dai-phun` (đài phun nước) | Cá Vàng Mắt Lồi, Đồng Xu Ước Nguyện (mới), Vé Số Trật (mới); cũng ra Cá Sặc Rằn |
| `song` (sông phố) | Cá Lau Kiếng (mới), Cá Tra, Bánh Xe Đạp Cong, Nón Bảo Hiểm Nứt, Điện Thoại Cục Gạch Vàng |
| `song-sau` (quanh Cầu Phố, bến tàu) | Cá Lăng Đuôi Đỏ, Cá Hô Khổng Lồ; cũng ra Cá Lau Kiếng, Bánh Xe Đạp Cong |

- 18 con lấy từ Ao Làng, Bờ Sông (hai map đang gác); các con còn lại của hai map đó giữ nguyên chờ làm lại.
- Loài "cũng ra" có hai loại nước trong `nuoc` để loại nước nào cũng có cá Thường và rác, tỉ lệ cá như Bến Cây Gạo (cân kinh tế, `game/README.md` mục 6); con đặc trưng của mỗi loại nước vẫn chỉ ra ở đó.

### 1.3 Cá của Đồi Thông Thác Bạc (đều mới)

| Loại nước | Loài |
| --- | --- |
| `vuc-thac` (vực dưới Thác Bạc) | Cá Hồi Vân (Hiếm), Cá Tầm (Quý, có cả ở bè cá), Thần Thác Bạc (Huyền Thoại, chỉ trong sự kiện); cũng ra Cá Bống Suối, Cá Mương, Bình Nước Quân Dụng Móp |
| `suoi` (suối đá, đá kê, cầu treo) | Cá Bống Suối, Cua Đá, Cá Mương, Bình Nước Quân Dụng Móp (rác) |
| `ho-thong` (hồ thông, cầu gỗ chữ T) | Cá Trắm Đen (Khá), Cá Chình Hoa (Hiếm), Dép Tông Lạc Trại (rác); cũng ra Cá Mương |
| `be-ca` (quanh bè cá) | Cá Tầm, Cá Trắm Đen, Cá Chình Hoa, Dép Tông Lạc Trại; cũng ra Cá Mương |

- Loài "cũng ra" như Phố Cầu Son (mục 1.2): vực thác thiếu cá Thường và rác nên Cần Tre ở vực ra toàn Cá Hồi Vân (khoảng 1.200 xu mỗi phút); thêm loài "cũng ra" và hạ giá cá Đồi Thông để chỉ nhanh hơn phố một chút, bè cá và vực thác trong giờ sự kiện là chỗ lời nhất (`game/README.md` mục 6).
- Thẻ Bản đồ của Đồi Thông có chip "Gợi ý Cấp 5" và "Hợp Cần Máy": chỉ là gợi ý, không khoá đường (mục 2.1).

### 1.4 NPC tương tác

- Mỗi map có vài NPC bấm vào được: nói chuyện (lời thoại vui, đổi theo ngày), cửa hàng nếu có, sau này thêm nhiệm vụ và trao đổi đồ.
- Bến Cây Gạo: Ông Ba, chú Tư Lưới, cụ Tám, cụ Chín, bé Bin.
- Phố Cầu Son: chú Bảy (cà phê), anh Tuấn (cần, mồi), cô Mai (đồ mặc), bé Na (bạn đồng hành), chị Hai (xe), cô Ba (xe bánh mì, mồi bánh mì), bà Sáu (thu mua cá, đặc sản theo ngày), ông Tư (dưỡng sinh), bác tài xe khách.
- Đồi Thông Thác Bạc: anh Kiệt (đồ cắm trại), cô Hoa (mồi dâu), chú Ba (thuê ngựa), bác Lâm (đổi rác lấy quà), chị Thảo (chụp ảnh check-in), bác tài xe khách.
- Dữ liệu NPC ở `npc/du-lieu.json`; nhiệm vụ để chỗ trong dữ liệu, chưa làm cơ chế.
- NPC động (mục 1.1) không bấm được, dữ liệu ở `npc/npc-dong.json`.

### 1.5 Luật chung của map

- Map rộng hơn một màn hình; camera bám nhân vật và dừng ở mép map.
- Mỗi map có sinh vật thường, sinh vật đặc biệt (Hiếm trở lên, đáng khoe) và rác.
- Câu cá: đứng gần nước là câu được, không có chỗ câu cố định (luật đo khoảng cách ở `map/README.md`).
- Mép map không phải cổng thì chặn bằng cảnh vật (nước sâu, hàng rào, bụi tre, nhà), không dùng tường vô hình.
- Vật vẽ một lần, lưu thư viện vật chung, dùng lại ở nhiều map; mọi map đồng nhất artstyle theo `AGENTS.md`.
- Sức chứa: mỗi map phải thoáng cho 20-30 người câu cùng lúc, lối chính không bị vật chặn; thử bằng người câu giả `?nguoi=N` (xem `game/README.md`).

## 2. Đi giữa các map: Cổng, Bến, Bản đồ

Một cơ chế duy nhất, ba bộ mặt dùng chung một dữ liệu là cổng.

### 2.1 Luật nền

1. Mọi map đi tới được: không khoá theo cấp, tiền hay vé cho đường bộ.
2. Cần câu chỉ hạn chế việc câu (cá lớn dễ đứt dây, dễ thoát), không bao giờ chặn đường.
3. Ngoại lệ phải có lý do trong thế giới: nơi cần phương tiện (sau này Biển Khơi cần thuyền).
4. Chỉ rời map cũ sau khi map đích đã tải xong.
5. Lần đầu tới một map phải đi bằng đường thật; tới rồi thì map được đánh dấu "đã tới" và mở đi nhanh.

### 2.2 Cổng

| Loại | Đặt ở | Kích hoạt | Dùng cho |
| --- | --- | --- | --- |
| `duong` | Cuối một lối đi ở mép map, có bảng chỉ đường | Chạm: đứng trong vùng cổng 0,35 giây | Map đất liền kề nhau |
| `cua` | Cửa nhà, cổng đình | Bấm nút "Vào" | Map trong nhà (nếu có) |
| `ben` | Bến đò, bến cảng | Bấm; nhiều đích thì hiện hộp "Chọn điểm đến" | Nơi xa, cần phương tiện |
| `bi-mat` | Do nội dung quyết | Chạm, ẩn tới khi tìm ra | Map ẩn (chưa có map nào) |

- Cổng nằm cuối một lối đi nhìn thấy, không nằm giữa bãi câu.
- Mỗi cổng có bảng chỉ đường ghi tên map đích và chip độ hợp cần (mục 2.4); ảnh bảng không có chữ, chữ do GUI.
- Cổng ra khỏi Bến Cây Gạo cách Ông Ba và chỗ câu tập sự ít nhất một màn hình, để người mới không bước nhầm ra ngoài.
- Hai cổng liền kề cách nhau không quá khoảng 25 giây đi bộ.
- Máy tính và cảm ứng như nhau: đi vào vùng cổng thì hiện vòng đếm quanh nhân vật, bước ra thì huỷ; bấm hoặc chạm bảng chỉ đường thì tự đi tới cổng.
- Sang map (qua cổng hay đi nhanh đều vậy): mờ dần, hiện màn xe buýt chạy trên đường (bánh xe quay, cảnh hai bên trôi), dòng "Đang tới <tên map>..." và một mẹo hoặc tên vài loài cá của map đích; đổi map xong thì sáng dần.
- Màn xe buýt hiện ít nhất khoảng 1,5 giây, lâu hơn nếu map đích chưa tải xong; lúc này bỏ ảnh map cũ khỏi bộ nhớ rồi mới nạp map mới.
- Màn này không làm server nhẹ đi, vì số ảnh, số dữ liệu phải tải vẫn vậy (hiện game là file tĩnh trên Vercel, chưa có server); nó che thời gian tải, giữ bộ nhớ điện thoại thấp vì không giữ hai map cùng lúc, sau này là lúc vào phòng của map mới, và thời gian tối thiểu làm người chơi khó nhảy map liên tục.
- Người chơi xuất hiện ở `spawn` của cổng đối ứng, quay mặt vào trong; cổng đối ứng nghỉ tới khi bước ra khỏi vùng thêm 0,5 giây để không bị sang lại ngay.
- Tới gần cổng (khoảng 400 px thế giới) thì tải ngầm map đích; phần dùng chung (rig, GUI, ảnh cá) tải một lần.
- Tải lại trang thì về đúng map và toạ độ đã lưu.
- Cổng mềm cho người mới: chưa nhận cần từ Ông Ba mà bước vào cổng ra khỏi Bến Cây Gạo thì hỏi một lần "Ông Ba có cần câu cho đấy, đi nhận không?" với "Quay lại" và "Cứ đi"; chọn "Cứ đi" thì đi bình thường, không hỏi lại.

### 2.3 Bản đồ và đi nhanh

- Bản đồ là sơ đồ nối 3 map, mỗi map có thẻ: tên, một câu giới thiệu, chip độ hợp cần.
- Map đã tới: nút "Đi nhanh tới", dùng được ở mọi nơi trừ lúc đang thả hoặc kéo cá, xuất hiện ở `diemDenNhanh` của map đích, miễn phí, hồi 30 giây.
- Map chưa tới: nút "Chỉ đường" hiện mũi tên trên HUD hướng về cổng kế tiếp, không tự đi hộ.
- Map chưa mở (Ven Biển): hiện "Sắp mở"; nơi cần thuyền hiện "Cần thuyền".

### 2.4 Chip độ hợp cần

| Mức | Màu | Ý nghĩa |
| --- | --- | --- |
| `hop` | xanh | Cần đủ sức, đúng loại nước |
| `yeu` | vàng | Câu được nhưng dễ đứt dây, hay thả cá lớn |
| `qua-yeu` | đỏ | Câu được cá nhỏ, cá lớn nhất định thoát |

- Cả ba mức đều cho quăng cần.
- Hiện ở năm chỗ: bảng chỉ đường, Bản đồ, banner vừa sang map (kèm nút "Xem cần hợp"), chip nhỏ trên HUD, giao diện câu.
- Mức tính từ chỉ số cần đang dùng so với `cau.canKhuyenNghi` trong JSON map; công thức chưa chốt.
- Cần khuyến nghị: Bến Cây Gạo hợp Cần Tre; Ao Làng thì Cần Tre câu được cá thường, cá đặc biệt cần nâng Cần Tre; Bờ Sông hợp Cần Máy, Cần Tre quá yếu với cá Khá trở lên; Đồi Thông Thác Bạc hợp Cần Máy (hiện mới có chip "Hợp Cần Máy" trên thẻ Bản đồ, chưa chia mức theo cần đang dùng).

### 2.5 Mặc định chờ người dùng chốt

Bốn câu dưới đây người dùng chưa trả lời rõ; game đang làm theo cột "Mặc định" cho tới khi chốt.

| Câu hỏi | Mặc định | Lựa chọn khác |
| --- | --- | --- |
| Cổng đường tự sang hay phải bấm? | Chạm, đứng 0,35 giây là sang | Luôn bấm nút; chạm rồi hỏi xác nhận |
| Đi nhanh thế nào? | Tới map đã tới, từ mọi nơi, miễn phí, hồi 30 giây | Chỉ ở bến; tốn ít xu theo khoảng cách; không có đi nhanh |
| Biển Khơi (sau này) có cần thuyền? | Cần thuyền (mua hoặc mở khoá) | Đi như map thường; mua vé đò mỗi lần |
| Cấp độ có khoá map không? | Không khoá; cần câu là trục tiến trình | Chỉ làm gợi ý hiển thị; khoá vài map đặc biệt |

## 3. NPC Ông Ba và vòng hướng dẫn người mới

- Ông Ba là ông lão câu cá hiền lành ở đầu xóm: tóc bạc ngắn, râu bạc, nón lá, áo bà ba nâu, quần dài đen, dép lào.
- Ông vẽ bằng rig như mọi nhân vật, bộ đồ `toc-ong-ba`, `ao-ba-ba-nau`, `quan-dai-den`, `dep-lao-xanh`, `non-la`; đồ riêng của NPC không bán cho người chơi.
- Ở Bến Cây Gạo ông có việc ở quán nước và thu mua cá; Bà Năm bán và mua cá ở chợ Ao Làng; các NPC khác có việc riêng theo phác thảo v2.
- Tên, bộ đồ, vai, lời thoại của mọi NPC ở `npc/du-lieu.json`; vị trí, hướng, việc ở JSON map.

Vòng hướng dẫn (đã có trong game từ đợt cải thiện 1; dữ liệu `nhiemVu` của Ông Ba trong `npc/du-lieu.json`, luật `game/nhiem-vu.js`, cách chơi `game/README.md` mục 6):

1. Mới vào: gợi ý cách đi đúng thiết bị (phím hoặc chạm), mũi tên pixel chỉ Ông Ba, khung theo dõi việc "Ông Ba nhờ".
2. Nói chuyện với Ông Ba: chào, nhận Cần Tre và 20 giun (chưa có cần thì chưa câu được).
3. Câu 3 con ở bến đá trước cây gạo: mũi tên chỉ bến, tới mép nước thì chỉ nút câu; gợi ý quăng, chờ phao chìm hẳn rồi giật, kéo hiện tới khi làm được 3 lần.
4. Bán cá cho Ông Ba (Ông Ba thu mua ngay ở bến, nên không phải sang map khác bán như bản thiết kế đầu).
5. Mua thêm mồi ở quán Ông Ba (Ông tặng thêm 10 giun).
6. Mở Sổ cá; xong chuỗi thì mở 3 việc mỗi ngày.

- Mỗi bước có thưởng nhỏ (xu, kinh nghiệm, mồi); bỏ qua được trong bảng Việc, vẫn nhận cần và mồi.
- Quà là Cần Tre, cần thấp nhất đang có.
- Chưa làm: bảng hướng dẫn là vật trên map (không có chữ, chữ hiện bằng GUI khi lại gần); hiện thay bằng gợi ý dưới trái và mũi tên.

Việc mỗi ngày (kiểu Nook Miles+ của Animal Crossing, `tai-lieu/tham-khao/game-cau-ca/bao-cao.md` mục 8): 3 việc nhỏ, đổi lúc 5 giờ sáng giờ Việt Nam, NPC trong xóm giao (Ông Ba, chú Tư Lưới, cụ Tám, cụ Chín, bé Bin), không phạt đứt chuỗi ngày; nhận thưởng trong bảng Việc.

## 4. Kinh tế

- Tiền vào: bán cá và rác ở chợ (Bà Năm ở Ao Làng, Ông Ba thu mua ở Bến Cây Gạo).
- Tiền ra: mồi, mua và nâng cần, đồ mặc, skin cần.
- Cần câu là trục tiến trình: cần tốt mới giữ được cá to ở map khó; không có khoá map.
- Đi nhanh miễn phí để tiền dồn vào nâng cần.
- Độ hiếm 7 bậc: Rác, Thường, Khá, Hiếm, Quý, Huyền Thoại, Thần Thoại.
- Giá cá ở `sinh-vat/du-lieu.json`; giá cần, mồi, skin, đồ mặc ở `vat-pham/du-lieu.json`; tỉ lệ rơi theo độ hiếm nằm trong code game.
- Mọi giá, cỡ cm, tỉ lệ rơi, giá nâng cần và công thức độ hợp cần là số đề xuất, chỉnh khi làm kinh tế.

### 4.1 Phương tiện

- Ba xe đầu tiên: xe đạp, xe máy, xe điện mini kiểu VF3; bán ở showroom của chị Hai (Phố Cầu Son).
- Xe là diễn viên mềm như nhân vật (`AGENTS.md` mục 3): vẽ mịn cùng nét ảnh gốc nhân vật, hiện ở độ phân giải thật của màn; đủ 8 hướng: xuống, xuống trái, trái, lên trái, lên vẽ riêng; ba hướng bên phải là lật hướng trái.
- Mỗi hướng xe có điểm ngồi để ghép người lên xe; lượt tiếp theo phải hoàn thiện nhân vật 8 hướng và tư thế ngồi/điều khiển xe, không tiếp tục để phần này ở "sau này".
- Công dụng xe (đi nhanh hơn trong map, khoe, đi map xa) chưa chốt.
- Xe VF3 là mẫu xe thật có nhãn hiệu: vẽ dáng gợi nhớ, không logo, không chữ; tên bán trong game chốt trước khi phát hành.

#### Yêu cầu hoàn thiện trong lượt tiếp theo, bổ sung ngày 2026-10-03

- Nhân vật giữ rig mềm dùng chung, đủ 8 hướng cho mọi trang phục và 7 tư thế câu/đi/đứng hiện có, cộng tư thế điều khiển phù hợp từng loại xe.
- Phần phương tiện phải kết thúc ở xe dùng được trong game: mua ở chị Hai, chọn xe, lên/xuống, di chuyển và ghép người đúng điểm neo ở cả 8 hướng.
- Lưu quyền sở hữu/lựa chọn xe và đồng bộ hướng, trạng thái cưỡi xe để người chơi khác cùng map nhìn thấy đúng.
- Nghiệm thu cả bộ đồ nam/nữ, các món trang phục, đổi hướng, lên/xuống xe, va chạm và chuyển map trên máy tính/điện thoại.
- Thực hiện nhân vật 8 hướng trước khi chốt phần ghép người lên xe; cả hai việc nằm trước các nhánh nội dung/map/lễ hội/thú cưng trong thứ tự bàn giao.
- Công dụng bổ sung như tăng tốc hay đi map xa và tên xe điện mini vẫn cần chốt, nhưng không được vì vậy bỏ phần mua/cưỡi xe khỏi danh sách việc.


## 5. Chơi nhiều người

### 5.1 Yêu cầu người dùng chốt ngày 2026-10-03 (đã làm, bản chạy mô tả ở `choi-chung/README.md`)

- Khe Nứt Thủy Cung là game online: ai cũng chơi khách được ngay, không bắt đăng ký trước khi vào game.
- Đăng ký trong Cài đặt bằng tên đăng nhập và mật khẩu, không email, không OTP, không OAuth; đăng ký giữ nguyên tiến trình khách (cùng UID) và cho chơi tiếp trên máy khác bằng đăng nhập.
  Tiến trình, bạn bè, bể cá theo tài khoản; khách chưa đăng ký vẫn được lưu trên máy chủ theo trình duyệt.
- Tất cả người chơi vào cùng một server/thế giới chung, không chia phòng hay tạo nhiều bản chạy của cùng map.
  Ví dụ có 20 người chơi đăng nhập thì cả 20 ở cùng thế giới; nếu cùng map thì thấy nhau.
  Nếu ở khác map thì chỉ thấy người đang ở map của mình.
- Không có phòng 8 người, xếp phòng, chỗ mềm, tạo/chọn/đổi phòng hay số phòng trên HUD; chip HUD chỉ ghi "Chơi chung · N người".
  Đi cùng bạn hoặc link mời không được đưa hai người cùng map vào hai nhóm tách biệt.
- Kênh truyền tin theo map là chi tiết triển khai được phép dùng, nhưng không được biến thành nhiều phòng/instance của một map.
  Giới hạn hoặc chi phí của Supabase phải được giải bằng kiến trúc truyền tin phù hợp, không tự chia người chơi thành phòng trái yêu cầu.
- Kiểm tra nghiệm thu: 20 người chơi thật cùng đăng nhập, vào cùng map và cùng thấy nhau; chuyển map chỉ thay nhóm người được thấy theo map, không tạo phòng mới.

### 5.2 Giới hạn còn lại

Đường truyền là Supabase Realtime gói Free (100 sự kiện mỗi giây cả project): 20 người cùng map chơi dồn tiêu khoảng 4.200 sự kiện mỗi phút cho trạng thái, nên mỗi người cập nhật khoảng 10 lần mỗi phút.
Muốn 20 người đi lại mượt (mỗi giây một lần) phải lên gói Pro hoặc đổi đường truyền; không được giải bằng cách chia người chơi thành phòng.
Chưa có đổi mật khẩu, lấy lại mật khẩu, CAPTCHA, trang kiểm duyệt; tiến trình vẫn do máy tự khai, chưa kiểm ở máy chủ.
Người câu giả chỉ phục vụ thử độ thoáng, không thay cho kiểm tra 20 người chơi thật và không bao giờ chat.

## 6. Ngân sách điện thoại (bắt buộc)

Đây là web game chơi cả trên điện thoại; mọi cách làm phải tối ưu tải và bộ nhớ.

- Không ảnh nào lớn hơn 2048 px một cạnh; nền cắt mảnh, chỉ giữ trong GPU các mảnh trong khung nhìn cộng một vòng.
- Một lớp nền bake duy nhất; nước, vùng đi được, va chạm là dữ liệu đa giác, không phải ảnh.
- Thư viện vật tải một lần; mỗi map chỉ tải nền của nó; bỏ map cũ khỏi bộ nhớ sau khi sang.
- Nền mỗi map tối đa khoảng 2,5 MB tải về, thư viện vật tối đa khoảng 3 MB, bộ nhớ ảnh GPU khi ở một map dưới khoảng 64 MB.
- Vật ngoài khung nhìn bỏ qua khi vẽ; không dùng filter (blur, glow) trên vật mỗi khung hình, mờ vật bằng alpha.
- Đo FPS với người câu giả trước khi tăng sức chứa (cách đo ở `game/README.md`).

## 7. Nhà riêng: mua, trang trí, nâng cấp, TV YouTube, mời bạn (người dùng chốt ngày 2026-10-04)

Người dùng duyệt làm trước phần nhà; kết hôn và con (NPC kịch bản) làm sau, chừa móc dữ liệu.

### 7.1 Mua và vào nhà

- Mỗi người chơi có tối đa một nhà, mua ở cô Út Nội Thất (NPC mới ở Phố Cầu Son, cạnh dãy cửa hàng); giá cấp 1 là 15.000 xu.
- Cửa vào nhà là cổng "Xóm Nhà" ở Bến Cây Gạo (vật cổng gỗ có bảng tên, đặt cạnh lối chính, không chặn lối 90 ô); bước vào thì về nhà mình bằng màn xe buýt ngắn.
  Chưa có nhà thì bảng báo "Ghé cô Út ở Phố mua nhà nha".
- Nhà là map lưới ô riêng `map/nha-cap-1`, `nha-cap-2`, `nha-cap-3` (nhà lá 480x320, nhà gạch 640x400, nhà lầu 800x480 ô), vẽ pixel như map ngoài, có cửa ra (cổng về Bến Cây Gạo), sàn gỗ, tường, cửa sổ nhìn ra vườn.
- Trong nhà không câu cá; thú cưng, xe (đỗ ngoài cửa) và trang phục giữ nguyên.

### 7.2 Nội thất và trang trí

- Dữ liệu `vat-pham/du-lieu.json` `noiThat[]`: `id`, `ten`, `gia`, `capNha` (cấp nhà tối thiểu), `kich` [rộng, cao] ô chân, `chan` (có chặn đi không), `xoay` (có bản lật ngang không), `nhom` (giuong, ban, ghe, tu, dien-tu, trang-tri, tham, tranh), `anh`.
- Khoảng 36 món lúc đầu: giường tre, giường nệm, bàn trà, bàn ăn, ghế gỗ, ghế sofa, tủ chén, tủ quần áo, kệ sách, bếp củi, bếp ga, tủ lạnh, quạt cây, đèn dầu, đèn ngủ, bình hoa, chậu kiểng, tranh cá, lịch, đồng hồ, thảm, chiếu, bàn thờ nhỏ, bể cá mini, gương, võng, xe đạp treo, giỏ cá, tivi (3 cỡ), loa thùng, bàn DJ, đèn disco, máy hát.
- Đặt đồ: nút "Trang trí" trong nhà mở chế độ đặt: chọn món trong kho, kéo trên lưới ô, xoay, lật; không đè nhau, không chặn cửa; lưu `S.nha = { cap, noiThat: [{ id, x, y, lat }], tv: { video, batDau } }` trong bản lưu và lưu mây.
- Nâng cấp: cấp 2 là 60.000 xu, cấp 3 là 200.000 xu, giữ nguyên đồ (đồ không vừa chỗ thì về kho).

### 7.3 TV mở YouTube và mời bạn

- Tivi phát video YouTube qua IFrame Player API chính thức, khung video đặt đúng mặt tivi theo toạ độ màn hình (lớp HTML như nhãn tên), có nút "Chạm để phát" cho iPhone; video bị chặn nhúng thì báo và tắt.
- Chủ nhà dán link; máy chủ ghi `{ video, batDau }` (giờ chung) vào bảng `nha`; khách vào tính vị trí phát theo giờ chung; chủ đổi video thì gửi qua kênh nhà.
- Mời bạn: trong Bạn bè có "Tới nhà bạn" (bạn đang ở nhà và cho phép) và "Mời qua nhà"; quyền vào nhà: Bạn bè, Mọi người, Khoá (Cài đặt trong nhà).
- Kênh mạng riêng mỗi nhà `nha:<uid>`, giống kênh map, tối đa 8 người trong một nhà.
- Loa thùng, bàn DJ: playlist YouTube; đèn disco và nhảy theo nhịp là hình trong nhà (chưa có nhạc riêng).

### 7.4 Chừa móc cho sau

- Kết hôn: hai người ở chung một nhà (`nha.chu` là mảng 2 uid), nhẫn trong `vat-pham`.
- Con: NPC rig nhỏ trong nhà, hội thoại kịch bản, việc ngày cho ba mẹ; dữ liệu `nha.con`.

Giới hạn đã biết: YouTube không tự phát trên iPhone và không phát nền; gói Supabase Free 100 sự kiện/giây dùng chung với map ngoài.
