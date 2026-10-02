# Thiết kế game Xóm Câu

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
| `ben-ong-ba` | Bến Ông Ba | Map tân thủ: làng quê đồng bằng, Ông Ba tặng cần đầu tiên, nước hiền, cá nhỏ | Đã dựng v2 trên lưới 960x540 |
| `pho-cau-son` | Phố Cầu Son | Map phố, chợ của game: mọi cửa hàng NPC, cá hồ phố, cá sông phố, thi câu | Phác thảo đã có (`map/phac-thao/pho-cau-son.md`), đang dựng |
| `doi-thong-thac-bac` | Đồi Thông Thác Bạc | Map cao nguyên: cá nước lạnh hiếm, cắm trại, vườn dâu, cá hồi vượt thác | Phác thảo đã có, dựng sau Phố Cầu Son |
| `ao-lang`, `bo-song` | Ao Làng, Bờ Sông | Map cũ | Tạm gác; ẩn khỏi game khi Phố Cầu Son vào game, giữ dữ liệu để làm lại sau |
| (sau này) | Bãi Biển | Map biển | Chưa thiết kế; nối từ Cầu Phố của Phố Cầu Son |

```mermaid
flowchart LR
  BOB["Bến Ông Ba<br/>làng, tân thủ"] <-->|"xe buýt"| PHO["Phố Cầu Son<br/>phố, cửa hàng"]
  PHO <-->|"xe khách"| DOI["Đồi Thông Thác Bạc<br/>cao nguyên"]
  PHO -.->|"Cầu Phố, sau này"| BIEN["Bãi Biển"]
```

### 1.1 Mỗi map khác nhau ở đâu

| | Bến Ông Ba | Phố Cầu Son | Đồi Thông Thác Bạc |
| --- | --- | --- | --- |
| Cảnh | làng quê, sông, ruộng | phố, hồ, quảng trường, sông kè | thác, suối đá, hồ thông, rừng thông |
| Loại nước | sông, mương, ruộng | hồ, quanh đảo, đài phun nước, sông, sông sâu | vực thác, suối, hồ, bè cá |
| Cá riêng | 11 con cá đồng, cá nhỏ dễ câu | 21 con cá hồ phố và cá sông phố (3 con mới) | khoảng 11 con cá nước lạnh, đều mới |
| Cửa hàng | Ông Ba thu mua cá, chú Tư bán giun | cần, mồi, đồ mặc, bạn đồng hành, xe, đồ uống, thu mua cá | đồ cắm trại, mồi dâu, thuê ngựa, đổi rác lấy quà, chụp ảnh |
| Sự kiện | Đò cập bến | Thi câu Hồ Son | Cá hồi vượt thác |
| Cần hợp | Cần Tre | Cần Tre, cá Quý cần nâng cần | Cần Máy trở lên |

- Mỗi loài chỉ ở một map (trường `map` trong `sinh-vat/du-lieu.json`), nên muốn đầy sổ cá phải đi đủ map.
- Trong một map, mỗi loại nước có nhóm cá riêng (trường `nuoc`), nên đứng câu ở chỗ khác nhau ra cá khác nhau.

### 1.2 Cá của Phố Cầu Son

| Loại nước | Loài |
| --- | --- |
| `ho` (hồ) | Cá Chép, Cá Trắm Cỏ Ăn Chay, Cá Sặc Rằn, Cá Rô Phi Công, Cá Diêu Hồng, Dép Tổ Ong Lẻ, Heo Đất Mẻ Tai |
| `quanh-dao` (quanh đảo tháp, dưới Cầu Son) | Cá Hường, Rùa Tai Đỏ Lì Lợm, Cá Koi Đại Gia, Cá Chép Hóa Rồng |
| `dai-phun` (đài phun nước) | Cá Vàng Mắt Lồi, Đồng Xu Ước Nguyện (mới), Vé Số Trật (mới) |
| `song` (sông phố) | Cá Lau Kiếng (mới), Cá Tra, Bánh Xe Đạp Cong, Nón Bảo Hiểm Nứt, Điện Thoại Cục Gạch Vàng |
| `song-sau` (quanh Cầu Phố, bến tàu) | Cá Lăng Đuôi Đỏ, Cá Hô Khổng Lồ |

- 18 con lấy từ Ao Làng, Bờ Sông (hai map đang gác); các con còn lại của hai map đó giữ nguyên chờ làm lại.

### 1.3 Cá của Đồi Thông Thác Bạc (dự kiến, đều mới)

| Loại nước | Loài |
| --- | --- |
| `vuc-thac` | Cá Hồi Vân (Hiếm), Cá Tầm (Quý, có cả ở bè cá), Thần Thác Bạc (Huyền Thoại, chỉ trong sự kiện) |
| `suoi` | Cá Bống Suối, Cua Đá, Cá Mương, Bình Nước Quân Dụng Móp (rác) |
| `ho-thong`, `be-ca` | Cá Trắm Đen (Khá), Cá Chình Hoa (Hiếm), Dép Tông Lạc Trại (rác) |

### 1.4 NPC tương tác

- Mỗi map có vài NPC bấm vào được: nói chuyện (lời thoại vui, đổi theo ngày), cửa hàng nếu có, sau này thêm nhiệm vụ và trao đổi đồ.
- Bến Ông Ba: Ông Ba, chú Tư Lưới, cụ Tám, cụ Chín, bé Bin.
- Phố Cầu Son: chú Bảy (cà phê), anh Tuấn (cần, mồi), cô Mai (đồ mặc), bé Na (bạn đồng hành), chị Hai (xe), cô Ba (xe bánh mì, mồi bánh mì), bà Sáu (thu mua cá, đặc sản theo ngày), ông Tư (dưỡng sinh), bác tài xe khách.
- Đồi Thông Thác Bạc: anh Kiệt (đồ cắm trại), cô Hoa (mồi dâu), chú Ba (thuê ngựa), bác Lâm (đổi rác lấy quà), chị Thảo (chụp ảnh check-in), bác tài xe khách.
- Dữ liệu NPC ở `npc/du-lieu.json`; nhiệm vụ để chỗ trong dữ liệu, chưa làm cơ chế.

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
- Cổng ra khỏi Bến Ông Ba cách Ông Ba và chỗ câu tập sự ít nhất một màn hình, để người mới không bước nhầm ra ngoài.
- Hai cổng liền kề cách nhau không quá khoảng 25 giây đi bộ.
- Máy tính và cảm ứng như nhau: đi vào vùng cổng thì hiện vòng đếm quanh nhân vật, bước ra thì huỷ; bấm hoặc chạm bảng chỉ đường thì tự đi tới cổng.
- Sang map (qua cổng hay đi nhanh đều vậy): mờ dần, hiện màn xe buýt chạy trên đường (bánh xe quay, cảnh hai bên trôi), dòng "Đang tới <tên map>..." và một mẹo hoặc tên vài loài cá của map đích; đổi map xong thì sáng dần.
- Màn xe buýt hiện ít nhất khoảng 1,5 giây, lâu hơn nếu map đích chưa tải xong; lúc này bỏ ảnh map cũ khỏi bộ nhớ rồi mới nạp map mới.
- Màn này không làm server nhẹ đi, vì số ảnh, số dữ liệu phải tải vẫn vậy (hiện game là file tĩnh trên Vercel, chưa có server); nó che thời gian tải, giữ bộ nhớ điện thoại thấp vì không giữ hai map cùng lúc, sau này là lúc vào phòng của map mới, và thời gian tối thiểu làm người chơi khó nhảy map liên tục.
- Người chơi xuất hiện ở `spawn` của cổng đối ứng, quay mặt vào trong; cổng đối ứng nghỉ tới khi bước ra khỏi vùng thêm 0,5 giây để không bị sang lại ngay.
- Tới gần cổng (khoảng 400 px thế giới) thì tải ngầm map đích; phần dùng chung (rig, GUI, ảnh cá) tải một lần.
- Tải lại trang thì về đúng map và toạ độ đã lưu.
- Cổng mềm cho người mới: chưa nhận cần từ Ông Ba mà bước vào cổng ra khỏi Bến Ông Ba thì hỏi một lần "Ông Ba có cần câu cho đấy, đi nhận không?" với "Quay lại" và "Cứ đi"; chọn "Cứ đi" thì đi bình thường, không hỏi lại.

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
- Cần khuyến nghị: Bến Ông Ba hợp Cần Tre; Ao Làng thì Cần Tre câu được cá thường, cá đặc biệt cần nâng Cần Tre; Bờ Sông hợp Cần Máy, Cần Tre quá yếu với cá Khá trở lên.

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
- Ở Bến Ông Ba ông có việc ở quán nước và thu mua cá; Bà Năm bán và mua cá ở chợ Ao Làng; các NPC khác có việc riêng theo phác thảo v2.
- Tên, bộ đồ, vai, lời thoại của mọi NPC ở `npc/du-lieu.json`; vị trí, hướng, việc ở JSON map.

Vòng hướng dẫn (chưa có trong game):

1. Bảng 1 cạnh chỗ xuất hiện: cách đi (phím, chạm, bấm đường).
2. Nói chuyện với Ông Ba: chào, nhận Cần Tre và 20 giun.
3. Bảng 2 ở chỗ câu tập sự: quăng cần, chờ phao chìm hẳn rồi giật, giữ để kéo.
4. Câu được con đầu tiên: Ông Ba khen, chỉ Giỏ cá.
5. Bảng 3 ở lối ra: sang Ao Làng bán cá cho Bà Năm, tích tiền nâng cần.

- Quà là Cần Tre, cần thấp nhất đang có.
- Bảng hướng dẫn là vật trên map không có chữ; chữ hiện bằng GUI khi lại gần.
- Nội dung chữ của bảng và lời Ông Ba làm ở bước GUI.

## 4. Kinh tế

- Tiền vào: bán cá và rác ở chợ (Bà Năm ở Ao Làng, Ông Ba thu mua ở Bến Ông Ba).
- Tiền ra: mồi, mua và nâng cần, đồ mặc, skin cần.
- Cần câu là trục tiến trình: cần tốt mới giữ được cá to ở map khó; không có khoá map.
- Đi nhanh miễn phí để tiền dồn vào nâng cần.
- Độ hiếm 7 bậc: Rác, Thường, Khá, Hiếm, Quý, Huyền Thoại, Thần Thoại.
- Giá cá ở `sinh-vat/du-lieu.json`; giá cần, mồi, skin, đồ mặc ở `vat-pham/du-lieu.json`; tỉ lệ rơi theo độ hiếm nằm trong code game.
- Mọi giá, cỡ cm, tỉ lệ rơi, giá nâng cần và công thức độ hợp cần là số đề xuất, chỉnh khi làm kinh tế.

### 4.1 Phương tiện

- Ba xe đầu tiên: xe đạp, xe máy, xe điện mini kiểu VF3; bán ở showroom của chị Hai (Phố Cầu Son).
- Xe là diễn viên mềm như nhân vật (`AGENTS.md` mục 3): vẽ mịn cùng nét ảnh gốc nhân vật, hiện ở độ phân giải thật của màn; đủ 8 hướng: xuống, xuống trái, trái, lên trái, lên vẽ riêng; ba hướng bên phải là lật hướng trái.
- Mỗi hướng có điểm ngồi để sau này gắn nhân vật lên xe; nhân vật sau này cũng có 8 hướng.
- Công dụng xe (đi nhanh hơn trong map, khoe, đi map xa) chưa chốt.
- Xe VF3 là mẫu xe thật có nhãn hiệu: vẽ dáng gợi nhớ, không logo, không chữ; tên bán trong game chốt trước khi phát hành.

## 5. Chơi nhiều người (làm sau, cần server)

- Hiện chưa có server; người câu khác trong game là giả lập.
- Map là khuôn tĩnh, phòng là bản chạy của khuôn: một map chạy nhiều phòng song song, mỗi phòng 20-30 người (thử tải trên điện thoại trước khi tăng).
- Chat, thấy người khác và sự kiện chung thuộc về phòng; tiền, giỏ cá, cần câu, tiến trình thuộc về tài khoản.
- Sang map thì xếp phòng theo thứ tự: vào phòng của bạn nếu đi cùng bạn và còn chỗ (thêm vài chỗ mềm); giữ số phòng cũ nếu phòng cùng số ở map đích còn chỗ; không được thì vào phòng đông nhất còn ít nhất 25% chỗ trống; chưa có thì mở phòng mới.
- Đổi phòng bằng tay trong Bản đồ (chip "Phòng 2 14/20"); phòng đầy khi sang map thì tự xếp phòng khác và báo.
- Đi cùng bạn sang map mình chưa tới thì chỉ được "Chỉ đường", để giữ khám phá.
- Phòng đầy hoặc quá khoảng 5 giây thì xếp phòng thay thế; vẫn lỗi thì giữ người chơi ở map cũ, đẩy lùi khỏi vùng cổng và báo.
- Dữ liệu đi lại lưu cùng tài khoản: vị trí (map, phòng, x, y), danh sách map đã tới, bí mật đã biết, số phòng, lúc hết hồi đi nhanh, đã hỏi cổng mềm chưa.

## 6. Ngân sách điện thoại (bắt buộc)

Đây là web game chơi cả trên điện thoại; mọi cách làm phải tối ưu tải và bộ nhớ.

- Không ảnh nào lớn hơn 2048 px một cạnh; nền cắt mảnh, chỉ giữ trong GPU các mảnh trong khung nhìn cộng một vòng.
- Một lớp nền bake duy nhất; nước, vùng đi được, va chạm là dữ liệu đa giác, không phải ảnh.
- Thư viện vật tải một lần; mỗi map chỉ tải nền của nó; bỏ map cũ khỏi bộ nhớ sau khi sang.
- Nền mỗi map tối đa khoảng 2,5 MB tải về, thư viện vật tối đa khoảng 3 MB, bộ nhớ ảnh GPU khi ở một map dưới khoảng 64 MB.
- Vật ngoài khung nhìn bỏ qua khi vẽ; không dùng filter (blur, glow) trên vật mỗi khung hình, mờ vật bằng alpha.
- Đo FPS với người câu giả trước khi tăng sức chứa (cách đo ở `game/README.md`).
