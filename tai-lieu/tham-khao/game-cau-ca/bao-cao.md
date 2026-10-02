# Game câu cá và game xã hội tham khảo cho Xóm Câu

Ngày khảo sát: 2026-10-02 (giá, đánh giá, số người chơi đọc ngày này).
Phạm vi: chỉ đọc nguồn, không chơi thử, không sửa code game.
Quy ước: [ĐÃ KIỂM] là đã đọc trong nguồn có link; [SUY LUẬN] là suy luận, ước lượng hoặc đề xuất.
Nguồn wiki cộng đồng (Nookipedia, Fischipedia, wiki.gg, Stardew Valley Wiki, Wikipedia) chỉ dùng cho chi tiết cơ chế và được ghi "(wiki)".
Mạng máy khảo sát chặn store.steampowered.com và roblox.com: trang Steam của WEBFISHING đọc qua proxy văn bản r.jina.ai (nội dung vẫn là trang Steam), số liệu Fisch lấy từ API công khai của Roblox.
Phần kỹ thuật chơi nhiều người (đường truyền, giới hạn, an toàn chat) ở `tai-lieu/tham-khao/choi-nhieu-nguoi/bao-cao.md`.

## 0. Kết luận

### 0.1 Điều nên học

- Cả năm game đều lấy "khoảnh khắc khoe cá" làm trung tâm xã hội: ACNH cho dân làng vỗ tay khi câu cá hiếm, Play Together ghi thẳng "show them off to others" trong mô tả, WEBFISHING vẽ cá rất to to hơn cả nhân vật [ĐÃ KIỂM, mục 2-4].
- Xóm Câu đã có đoạn giơ cá lên đầu và câu meme cho từng loài, nên việc online quan trọng nhất là cho người khác nhìn thấy đoạn đó và có nút phản ứng [SUY LUẬN].
- Sự kiện chung của server với một dòng thông báo (Fisch "A Megalodon has been spotted...", WEBFISHING thiên thạch kèm chat "What was that...?") chính là loa phường chạy thật [ĐÃ KIỂM (wiki), SUY LUẬN áp dụng].
- Giải câu 3 phút của ACNH (1 điểm mỗi cá, chơi online cả nhóm đủ 5 cá thì mỗi người +5 điểm) là mẫu "chơi cùng nhau" ngắn và công bằng nhất trong các game đã xem [ĐÃ KIỂM (wiki), SUY LUẬN đánh giá].
- Nook Miles+ của ACNH (vài việc nhỏ mỗi ngày, xong trong vài phút, không phạt đứt chuỗi) hợp phiên chơi ngắn trên điện thoại hơn sự kiện 2 tuần kèm lịch quà của Play Together [ĐÃ KIỂM (wiki), SUY LUẬN đánh giá].
- Cá hiếm phải có tín hiệu riêng trước khi lên: Fisch đổi màu dấu "!" và tiếng cắn theo bậc hiếm, ACNH cho xem bóng cá theo cỡ và cá hiếm đòi phản xạ nhanh hơn [ĐÃ KIỂM (wiki)].
- Sổ cá có gợi ý "khi nào, ở đâu" cho con chưa câu được có ở mọi game (Critterpedia, Fish Book, Bestiary) [ĐÃ KIỂM].
- WEBFISHING cho thấy phòng nhỏ (1-12 người) với nhiều trò nghịch vô hại đủ để đạt 97% đánh giá tích cực trên 50.071 lượt mà không cần nhiệm vụ ngày [ĐÃ KIỂM số liệu, SUY LUẬN kết luận].

### 0.2 Điều nên tránh

- Gacha tỉ lệ rất thấp và hai loại tiền có bậc thang trả tiền (Play Together: cần câu 0,5%, nón 0,3%, Stars mua bằng Gems), bị chính người chơi phàn nàn trên Google Play [ĐÃ KIỂM].
- Đồ giới hạn không bao giờ quay lại (Fisch "Limiteds ... generally do not return") tạo sợ bỏ lỡ; với người 15-25 bận học, đồ Tết, Trung Thu nên quay lại mỗi năm [ĐÃ KIỂM (wiki) câu trích, SUY LUẬN đề xuất].
- Tường cày: 23 bậc hiếm, nhiều tầng nâng cấp cần của Fisch; ACNH cần 8 tháng thật để đủ sổ cá [ĐÃ KIỂM (wiki), SUY LUẬN đánh giá].
- Đặt lại nhiệm vụ lúc 00:00 UTC (Play Together) là 7 giờ sáng ở Việt Nam; Xóm Câu nên đặt lại theo giờ Việt Nam [ĐÃ KIỂM giờ đặt lại, SUY LUẬN đề xuất].
- Nghị định 147/2024 cấm người chơi mua bán vật phẩm ảo với nhau, nên đừng thiết kế chợ trao đổi giữa người chơi trước khi hỏi luật sư [ĐÃ KIỂM, xem báo cáo chơi nhiều người mục 4.4].

### 0.3 Một phát hiện về vòng câu hiện tại

- Xóm Câu hiện chờ cá cắn 1,8-4,2 giây, cả vòng khoảng 8-12 giây [ĐÃ KIỂM `game/cau-ca.js`].
- Các game tham khảo chờ lâu hơn và có nhịp đọc phao: ACNH cho cá rỉa tới 5 lần rồi mới cắn; Stardew chờ 0,6-30 giây (mồi giảm một nửa); WEBFISHING mỗi 2-3 giây mới tung xác suất cắn với tỉ lệ gốc 6% và tăng dần [ĐÃ KIỂM (wiki)].
- Với trọng số hiện tại một người câu liên tục được 1 con Quý trở lên khoảng mỗi 14 phút, phòng 25 người khoảng 1,8 con mỗi phút [SUY LUẬN, tính ở báo cáo chơi nhiều người mục 3.6].
- Đề xuất xem lại: chờ lâu hơn và thay đổi hơn (ví dụ 5-20 giây có rỉa giả), thêm "lắc cần" để rút ngắn chờ như Fisch, cá hiếm cho cửa sổ giật ngắn hơn như ACNH; cá lên ít mà đáng hơn, kinh tế chậm lại, loa phường bớt ồn, mạng bớt tin [SUY LUẬN].

### 0.4 Xóm Câu khác ở đâu

- Bối cảnh làng quê, sông nước, phố Việt (bến, chợ, loa phường, xe buýt giữa map): không game nào ở trên có [SUY LUẬN].
- Lễ và nhịp sống Việt thay Halloween, Giáng Sinh: Tết (cá chép tiễn ông Táo ngày 23 tháng Chạp), Trung Thu, chợ phiên, mưa phùn, nước lên nước ròng [SUY LUẬN].
- Tên cá chơi chữ và câu meme đã có cho 52 sinh vật; WEBFISHING tự quảng cáo "make awful fish puns", tức là trò đùa về cá là thứ người chơi muốn [ĐÃ KIỂM mô tả Steam, SUY LUẬN áp dụng].
- Web mở link là chơi, không cài, hợp gửi qua Messenger, Zalo và phiên 5-10 phút; Play Together và WEBFISHING phải cài, Fisch cần Roblox [SUY LUẬN].
- Phòng 20-30 người lớn hơn WEBFISHING (12) và ACNH (8, bản Switch 2 là 12): đủ đông vui nhưng phải giữ loa và chat không bị ngập [ĐÃ KIỂM số người của các game, SUY LUẬN hệ quả].

### 0.5 Mười ý tưởng đáng làm nhất

Xếp theo tác động trên công sức, ưu tiên thứ giúp "chơi cùng nhau, thấy nhau, trò chuyện" (mục tiêu của đợt này).
Công sức: S dưới 2 ngày, M 2-5 ngày, L trên 1 tuần [SUY LUẬN].
Chi tiết từng ý ở mục 8.

| # | Ý tưởng | Học từ | Công sức | Cần server |
| --- | --- | --- | --- | --- |
| 1 | Thấy nhau câu và khoe cá: đồng bộ cá giơ trên đầu, câu meme của con cá hiện 3 giây, nút phản ứng nhanh cho người đứng gần (vỗ tay, cười, "hên thế", "xịt rồi") | ACNH dân làng vỗ tay và reactions, Play Together khoe cá, WEBFISHING chơi chữ | S-M | Có |
| 2 | Loa phường thật: đọc cá Huyền Thoại trở lên trong phòng, Thần Thoại toàn game, kèm tin sự kiện xóm ("Cá Lăng vừa nổi ở khúc sông dưới!") | Fisch săn Megalodon, WEBFISHING thiên thạch | S | Có |
| 3 | Bánh xe biểu cảm và câu nhanh kiểu Việt (8 biểu cảm, 12 câu), chat tự do có lọc, chặn, báo cáo | Play Together chat soạn sẵn, emotion, chặn 100 người | S-M | Có |
| 4 | Giải câu 3 phút của xóm: một người bấm bắt đầu, cả phòng đếm ngược, 1 điểm mỗi cá, cả phòng đủ mốc thì ai cũng được thưởng thêm | ACNH Fishing Tourney của C.J. | M | Có |
| 5 | Việc vặt trong ngày: 3 việc nhỏ (câu 5 con, câu 1 con ở map khác, chào 2 người), đặt lại 5 giờ sáng giờ Việt Nam, không phạt đứt chuỗi | ACNH Nook Miles+ | S-M | Nên có (lưu theo tài khoản) |
| 6 | Trời và con nước chung của phòng: mưa phùn mở vài loài cá mưa, nước ròng lộ cá đáy, mây mưa trôi qua map | WEBFISHING cá mưa và mây mưa, Fisch thời tiết, ACNH thời tiết | M | Có (gieo thời tiết theo phòng) |
| 7 | Tín hiệu cá hiếm: dấu "!" đổi màu và tiếng cắn riêng theo 7 bậc, bóng cá theo cỡ trước khi cắn, chờ lâu hơn có rỉa giả | Fisch bậc hiếm, ACNH bóng cá và rỉa | S-M | Không |
| 8 | Câu cạnh nhau có lợi: đứng gần một người đang câu thì chờ cá ngắn hơn một chút | Fisch cần "Cupid's Embrace", ACNH thưởng co-op | S | Có |
| 9 | Bảng "cá to nhất xóm hôm nay" ở bến, kỷ lục cm từng loài trong sổ cá | Stardew kỷ lục chiều dài, Fisch "Largest Fish Caught" | M | Có |
| 10 | Lễ Việt quay lại mỗi năm: bản cá đặc biệt dịp Tết, Trung Thu trong sổ cá; chợ phiên đổi hàng mỗi ngày, tỉ lệ công khai | Fisch biến thể và Daily Shop, ACNH theo mùa và cửa hàng xoay vòng | M | Nên có (chống chỉnh giờ máy) |

## 1. Xóm Câu hiện tại (để so)

- Vòng câu: phao bay, chờ (phao nhấp là cá rỉa), cá cắn hiện "!" và nút đỏ "Giật!" (1,1 giây để bấm), giữ để kéo (buông ra thì cá kéo ngược), cá bay lên đầu, vào giỏ [ĐÃ KIỂM `game/README.md` mục 6].
- Chờ 1,8-4,2 giây, cá bay 0,6 giây, giơ khoe 1,8 giây [ĐÃ KIỂM `game/cau-ca.js`].
- Lần đầu câu một loài, kỷ lục mới hoặc cá Hiếm trở lên thì mở thẻ cá [ĐÃ KIỂM `game/README.md` mục 6].
- 7 bậc hiếm với trọng số Rác 14, Thường 55, Khá 22, Hiếm 7, Quý 1,6, Huyền Thoại 0,35, Thần Thoại 0,08; hết mồi chỉ ra Rác và Thường [ĐÃ KIỂM `game/bac-hiem.js`, `game/README.md`].
- 52 sinh vật có tên tiếng Việt, cỡ cm, câu meme; sổ cá, chợ NPC, tủ đồ, cần và skin cần; người mới có 200 xu và 30 mồi giun [ĐÃ KIỂM `game/README.md`].
- Người câu giả và loa phường giả lập tạo hơi người; chat hiện chỉ hiện ở máy mình [ĐÃ KIỂM `game/README.md`, `game/choi.js`].

## 2. Play Together (HAEGIN, điện thoại, 2021)

- Lý do xem: game "đời sống xã hội" quen nhất với người 15-25 ở Việt Nam và là game người dùng nêu tên.
- HAEGIN công bố 100 triệu lượt tải toàn cầu trong chưa đầy một năm, từng đứng số 1 game miễn phí trên App Store và Google Play ở Việt Nam [ĐÃ KIỂM] [HAEGIN press](https://www.haegin.kr/story_view.php?bo_table=press_en&lang=en&lang=en&wr_id=6).
- Google Play: 4,3 sao, 2,16 triệu đánh giá, hơn 10 triệu lượt tải, có quảng cáo và mua trong ứng dụng; mô tả có "over 600 species of fish" [ĐÃ KIỂM] [Google Play](https://play.google.com/store/apps/details?id=com.haegin.playtogether&hl=en).

### 2.1 Vòng câu

- Cầm cần, đứng gần nước đủ sâu; chọn và mua mồi ngay khi cầm cần; mồi đổi xác suất loại cá; ra khơi bằng thuyền để câu xa bờ [ĐÃ KIỂM] [How can I Fish](https://help-playtogether.haegin.kr/hc/en-us/articles/1500008500742-How-can-I-Fish).
- Cá ra theo ngày đêm, địa điểm và thời điểm [ĐÃ KIỂM] [What is Fishing](https://help-playtogether.haegin.kr/hc/en-us/articles/1500008527181-What-is-Fishing).
- Nâng cấp cần gắn thuộc tính ngẫu nhiên cho minigame kéo: tăng tỉ lệ thành công, lực căng, lực kéo, tỉ lệ làm cá choáng, chí mạng [ĐÃ KIỂM] [Rod enhancement](https://help-playtogether.haegin.kr/hc/en-us/articles/33084176150169-Enhancement-Probability-of-Fishing-Rod-2); từ đó suy ra minigame kéo có thanh căng dây và nhịp kéo thả [SUY LUẬN].
- Cá khổng lồ (6/2023) có cách câu riêng: cá cố thoát, phải cuộn đúng lúc, dây chuyển đỏ khi cuộn sai, sai lần nữa mất cá; cá thường vẫn câu cách cũ [ĐÃ KIỂM] [Gigantic Fish](https://help-playtogether.haegin.kr/hc/en-us/articles/19324595960345).

### 2.2 Sưu tập, thời gian, xã hội

- Fish Book ghi cá đã câu và gợi ý cá chưa câu; cá bán ở cửa hàng hoặc thả bể cá trong nhà; Aquarium riêng trưng cá có vương miện, cá khổng lồ chỉ trưng ở đó [ĐÃ KIỂM] [Fish Book](https://help-playtogether.haegin.kr/hc/en-us/articles/1500008500182-What-is-the-Fish-Book), [Gigantic Fish](https://help-playtogether.haegin.kr/hc/en-us/articles/19324595960345).
- "Hot Time Event": trong khung giờ, câu cá và minigame cho thưởng nhiều hơn, báo bằng pop-up [ĐÃ KIỂM] [Hot Time](https://help-playtogether.haegin.kr/hc/en-us/articles/4403719279897).
- Đảo chỉ mở cuối tuần; sự kiện theo bản cập nhật với sổ nhiệm vụ, điểm danh, lịch quà 25 ngày, hết sự kiện thì hết [ĐÃ KIỂM] [hướng dẫn chính thức](https://hub.playtogether.haegin.kr/homegame-guide/whats-the-play-together), [cập nhật 24/05/2023](https://help-playtogether.haegin.kr/hc/en-us/articles/18851832049177).
- Chat hiện trên đầu nhân vật, có chat gõ tay và chat soạn sẵn, lọc theo ngôn ngữ; tối đa 13 biểu cảm chọn sẵn; chặn tối đa 100 người [ĐÃ KIỂM] [Chat](https://help-playtogether.haegin.kr/hc/en-us/articles/1500008523221-What-is-Chat), [Emotions](https://help-playtogether.haegin.kr/hc/en-us/articles/1500008523001-What-are-Emotions), [Block](https://help-playtogether.haegin.kr/hc/en-us/articles/1500008495522).
- Bạn bè có "Follow" (tới chỗ bạn) và "Summon" (gọi bạn tới); Game Party 30 người thi loại trực tiếp; Home Party mời bạn vào nhà [ĐÃ KIỂM] [hướng dẫn chính thức](https://hub.playtogether.haegin.kr/homegame-guide/whats-the-play-together).

### 2.3 Kinh tế và giữ chân

- Hai loại tiền Stars và Gems, mua được bằng tiền thật; Stars mua được bằng Gems [ĐÃ KIỂM] [Stars](https://help-playtogether.haegin.kr/hc/en-us/articles/1500008519081), [Gems](https://help-playtogether.haegin.kr/hc/en-us/articles/1500008493262).
- Gacha có bảng tỉ lệ công khai, ví dụ cần cá mập máy 0,50% [ĐÃ KIỂM] [Deep Sea Expedition Draw](https://help-playtogether.haegin.kr/hc/en-us/articles/32883571262873-Deep-Sea-Expedition-Draw).
- Một đánh giá 1 sao ngày 04/09/2026 phàn nàn khó kiếm Gems, Stars nếu không trả tiền và quảng cáo quá dài [ĐÃ KIỂM] [Google Play](https://play.google.com/store/apps/details?id=com.haegin.playtogether&hl=en).
- Nhiệm vụ ngày đặt lại 00:00 UTC; thành tựu 5 bậc [ĐÃ KIỂM] [Daily Missions](https://help-playtogether.haegin.kr/hc/en-us/articles/1500008517781).

## 3. Animal Crossing: New Horizons (Nintendo, Switch, 2020)

### 3.1 Vòng câu

- Thấy bóng cá thì quăng; cỡ và hình bóng gợi ý loài, bóng có vây có thể là cá mập; đi chậm vì chạy làm cá sợ [ĐÃ KIỂM] [Play Nintendo](https://play.nintendo.com/news-tips/tips-tricks/fishing-new-horizons-tips-and-tricks).
- Cá rỉa phao tới 5 lần; bấm đúng lúc phao chìm kèm tiếng "kerplunk", bấm sớm thì cá bỏ đi [ĐÃ KIỂM] cùng trang.
- Lần rỉa thứ 5 chắc chắn là cắn; cá hiếm đòi phản xạ nhanh hơn; tay cầm rung theo cỡ cá; câu xong nhân vật giơ cá và nói một câu đùa [ĐÃ KIỂM (wiki)] [Nookipedia Fishing](https://nookipedia.com/wiki/Fishing).
- Câu được cả rác (giày, lon, lốp); mồi chế từ nghêu, thả xuống gọi cá [ĐÃ KIỂM (wiki)] cùng trang.

### 3.2 Sưu tập và thời gian

- Critterpedia ghi cá đã câu và lúc nào câu được tiếp; lần đầu bắt loài mới nhân vật reo lên; tặng bảo tàng của Blathers để trưng cho mọi người xem [ĐÃ KIỂM] [Nintendo JP hướng dẫn](https://www.nintendo.com/jp/ichikara/acbaa/02_en.html), [Critterpedia (wiki)](https://nookipedia.com/wiki/Critterpedia).
- Cá đổi theo giờ, mùa, thời tiết [ĐÃ KIỂM] [Play Nintendo](https://play.nintendo.com/news-tips/tips-tricks/fishing-new-horizons-tips-and-tricks).
- Fishing Tourney: thứ Bảy thứ hai của tháng 1, 4, 7, 10; câu nhiều nhất trong 3 phút; 1 điểm mỗi cá, +2 khi từ 3 cá trở lên; chơi online vé miễn phí và cả nhóm đủ 5 cá thì mỗi người +5 điểm [ĐÃ KIỂM (wiki)] [Nookipedia Fishing Tourney](https://nookipedia.com/wiki/Fishing_Tourney).
- Cửa hàng đổi hàng mỗi ngày, có "hot item" bán giá cao [ĐÃ KIỂM] [Nintendo JP hướng dẫn](https://www.nintendo.com/jp/ichikara/acbaa/02_en.html).

### 3.3 Xã hội, kinh tế, giữ chân

- Tối đa 8 người trên một đảo; thăm đảo bạn qua sân bay [ĐÃ KIỂM] [Nintendo UK](https://www.nintendo.com/en-gb/News/2020/November/Take-your-friends-along-for-the-ride-with-Animal-Crossing-New-Horizons-1884238.html); bản Switch 2 Edition tới 12 người [ĐÃ KIỂM] [Nintendo UK ACNH](https://www.nintendo.com/en-gb/Games/Nintendo-Switch-games/Animal-Crossing-New-Horizons-1438623.html).
- NookLink cho gõ chat bằng điện thoại, hiện thành bong bóng trong game, bấm reaction từ điện thoại [ĐÃ KIỂM] [NookLink](https://www.nintendo.com/us/mobile-apps/nintendo-switch-app/nooklink/).
- 88 reaction học dần từ dân làng; dân làng vỗ tay khi bạn câu cá hiếm, giật mình khi câu rác [ĐÃ KIỂM (wiki)] [Nookipedia Reaction](https://nookipedia.com/wiki/Reaction).
- Hai loại tiền Bells và Nook Miles, mua game một lần, không gacha [ĐÃ KIỂM] [Nintendo UK ACNH](https://www.nintendo.com/en-gb/Games/Nintendo-Switch-games/Animal-Crossing-New-Horizons-1438623.html).
- Nook Miles+: việc nhỏ mỗi ngày, ví dụ câu 5 cá được 150 miles, câu một loài chỉ định 200-500 miles, nói chuyện với 3 hàng xóm 200 miles; thành tựu dài hạn từ 10 tới 5.000 cá [ĐÃ KIỂM (wiki)] [Nookipedia Nook Miles+](https://nookipedia.com/wiki/Nook_Miles%2B).

## 4. WEBFISHING (lamedeveloper, Steam, 2024)

- Lý do chọn: game câu cá "phòng chat" đúng nghĩa, nhỏ, rẻ, một người làm, rất được giới trẻ trên Steam yêu thích.
- Trang Steam: $4,99; 97% tích cực trên 50.071 đánh giá tiếng Anh; phát hành 11/10/2024; "a multiplayer chatroom-focused fishing game"; "Nearly 100 different creatures"; "make awful fish puns"; có chat, đàn guitar, vẽ phấn [ĐÃ KIỂM] [Steam](https://store.steampowered.com/app/3146520/WEBFISHING/).
- Phòng 1-12 người; bản đầu làm trong 8 ngày cho một game jam năm 2022 [ĐÃ KIỂM (Wikipedia)] [Wikipedia](https://en.wikipedia.org/wiki/Webfishing).

### 4.1 Vòng câu

- Giữ chuột để nạp lực ném, mũi tên báo chỗ phao rơi; mỗi 2-3 giây tung xác suất cắn, gốc 0,06, trượt thì tăng dần; mưa và nhích phao làm tăng [ĐÃ KIỂM (wiki)] [WEBFISHING wiki Fishing](https://webfishing.wiki.gg/wiki/Fishing).
- Minigame: giữ chuột để đầy thanh, gặp 1-5 "chỗ giật" thì phải bấm giật; thanh đỏ chạy ngược đua với thanh tiến độ [ĐÃ KIỂM (wiki)] cùng trang.
- Rác 5%, rương 2%; chất lượng cá 6 bậc theo mồi; cá có cỡ ngẫu nhiên, con rất to vẽ to hơn nhân vật [ĐÃ KIỂM (wiki)] cùng trang.

### 4.2 Sự kiện và xã hội

- Mỗi 10 giây server tung sự kiện: gợn sóng (câu lên gợn tăng tỉ lệ cắn rất mạnh), thiên thạch hiếm kèm chat "What was that...?", mây mưa trôi qua map khoảng 9 phút mở cá mưa, cổng Void trung bình 67 phút một lần [ĐÃ KIỂM (wiki)] [WEBFISHING wiki Events](https://webfishing.wiki.gg/wiki/Events).
- Mua một lần, không bán gì trong game; không có nhiệm vụ ngày, động lực là sổ cá, sự kiện ngẫu nhiên và bạn bè [ĐÃ KIỂM Steam, SUY LUẬN về động lực].

## 5. Fisch (Roblox, 2024)

- Lý do chọn: game câu cá có nhiều người chơi cùng lúc nhất hiện nay, quen với thế hệ chơi Roblox.
- API Roblox: tạo 13/03/2024, cập nhật 26/09/2026; 3.032.790 thích và 308.943 không thích (khoảng 91% tích cực) [ĐÃ KIỂM] [Roblox universe](https://develop.roblox.com/v1/universes/5750914919), [Roblox votes](https://games.roblox.com/v1/games/votes?universeIds=5750914919).
- Fischipedia ghi đỉnh hơn 1,2 triệu người chơi cùng lúc, hơn 4,5 tỉ lượt vào, lấy cảm hứng từ Stardew Valley và Animal Crossing [ĐÃ KIỂM (wiki)] [Fischipedia](https://fischipedia.org/wiki/Fisch).

### 5.1 Vòng câu

- Hướng dẫn trong mô tả game: giữ để ném; chờ cắn, có thể lắc cần cho cá cắn nhanh hơn; khi cắn thì giữ hoặc bấm để bám theo vạch, "it's okay to mess up a few times!" [ĐÃ KIỂM] [Roblox universe](https://develop.roblox.com/v1/universes/5750914919).
- Mỗi lần lắc trừ 0,5-1,5 giây chờ; tiến độ tăng hoặc giảm 12% mỗi giây tuỳ cá trong hay ngoài thanh; kéo không lần nào hụt là "perfect catch" có thưởng [ĐÃ KIỂM (wiki)] [Fischipedia Fishing](https://fischipedia.org/wiki/Fishing).
- Cá có cân nặng, giá theo cân; "Big", "Giant"; biến thể màu ("mutation") tăng giá [ĐÃ KIỂM (wiki)] [Fischipedia Fish](https://fischipedia.org/wiki/Fish).
- Từ bậc Legendary trở lên dấu "!" đổi màu và có tiếng cắn riêng [ĐÃ KIỂM (wiki)] [Fischipedia Rarity](https://fischipedia.org/wiki/Rarity).

### 5.2 Thời gian, xã hội, kinh tế

- Một ngày trong game 25-30 phút, mỗi ngày đêm có thời tiết ảnh hưởng cá; sự kiện lớn gần như mỗi tháng [ĐÃ KIỂM (wiki)] [Fischipedia](https://fischipedia.org/wiki/Fisch), [Events](https://fischipedia.org/wiki/Events).
- Sự kiện theo server: "A Megalodon has been spotted past Ancient Isle!", kéo dài 15 phút hoặc tới khi có người bắt được [ĐÃ KIỂM (wiki)] [Megalodon Hunt](https://fischipedia.org/wiki/Megalodon_Hunt).
- Cửa hàng ngày 6 ô, đặt lại 12:00 UTC, có nút xem tỉ lệ công khai [ĐÃ KIỂM (wiki)] [Daily Shopkeeper](https://fischipedia.org/wiki/Daily_Shopkeeper).
- Cần "Cupid's Embrace" cộng 25% tốc độ khi đứng gần người khác cũng dùng cần đó [ĐÃ KIỂM (wiki)] [Fischipedia Fishing](https://fischipedia.org/wiki/Fishing).
- Gamepass Robux chủ yếu là tiện ích và trang trí; đồ "Limiteds ... generally do not return" [ĐÃ KIỂM (wiki)] [Fischipedia Shop](https://fischipedia.org/wiki/Shop).
- Người mới học ở đảo đầu với NPC dạy câu, chỉ rời đảo khi đủ tiền mua thuyền [ĐÃ KIỂM (wiki)] [Fischipedia](https://fischipedia.org/wiki/Fisch).

## 6. Stardew Valley (ConcernedApe, 2016)

- Lý do chọn: không phải game xã hội, nhưng minigame câu của Stardew là mẫu "kỹ năng thật, nhìn là hiểu" mà nhiều game sau học theo, và game có bản điện thoại [ĐÃ KIỂM] [Stardew Valley](https://www.stardewvalley.net/).
- Giữ để nạp lực ném; cá cắn thì "!" trên đầu kèm tiếng; minigame giữ ô xanh bám theo con cá tới khi đầy thanh, ô có quán tính [ĐÃ KIỂM (wiki)] [Stardew Wiki Fishing](https://stardewvalleywiki.com/Fishing).
- Chờ cắn 0,6-30 giây, mồi giảm một nửa; kéo không để cá ra khỏi ô là "Perfect!" tăng chất lượng cá [ĐÃ KIỂM (wiki)] cùng trang.
- Ném xa bờ thì cá to hơn, ít rác hơn; lần đầu bắt loài mới hiện "First catch!", sổ ghi kỷ lục chiều dài từng loài [ĐÃ KIỂM (wiki)] cùng trang.

## 7. Bảng so sánh

| Game | Vòng câu | Sưu tập | Theo thời gian | Xã hội | Kinh tế | Giữ chân |
| --- | --- | --- | --- | --- | --- | --- |
| Xóm Câu hiện tại | Chờ 1,8-4,2 giây, giật trong 1,1 giây, giữ để kéo | Sổ cá, kỷ lục, thẻ cá lần đầu | Chưa có | Người câu giả, loa giả lập, chat một người | Một loại xu, mồi, cần, đồ mặc | Chưa có |
| Play Together | Mồi quyết định loài; cần có thuộc tính căng dây, lực kéo; cá khổng lồ có cách kéo riêng | Fish Book có gợi ý; bể cá, Aquarium | Ngày đêm; Hot Time; đảo cuối tuần; sự kiện 2 tuần | Chat trên đầu, chat soạn sẵn, 13 biểu cảm, theo bạn, gọi bạn, Game Party 30 người | Stars và Gems, quảng cáo thưởng, gacha công khai tỉ lệ | Nhiệm vụ ngày, điểm danh, lịch quà |
| ACNH | Bóng cá theo cỡ; rỉa tới 5 lần; cá hiếm cửa sổ ngắn | Critterpedia, bảo tàng | Giờ, mùa, thời tiết; giải câu 3 phút 4 lần mỗi năm | 8 người mỗi đảo (Switch 2: 12), reaction, chat qua điện thoại, thưởng co-op | Bells, Nook Miles, mua một lần | Nook Miles+ mỗi ngày, thành tựu dài hạn |
| WEBFISHING | Nạp lực ném; xác suất cắn mỗi 2-3 giây; giữ để kéo, bấm giật ở chỗ giật | Sổ cá, 6 bậc chất lượng | Sự kiện ngẫu nhiên của server: gợn sóng, mưa, thiên thạch | Phòng 12 người, chat, guitar, vẽ phấn | Mua một lần $4,99 | Không có nhiệm vụ ngày |
| Fisch | Lắc để cắn nhanh; bám vạch 12% mỗi giây; perfect catch | Bestiary theo vùng; cân nặng, biến thể; 23 bậc hiếm | Ngày 25-30 phút, thời tiết, sự kiện tháng, săn Megalodon 15 phút | Server đông, biểu cảm, cần thưởng khi đứng gần nhau | Một loại tiền trong game, gamepass Robux, đồ giới hạn | Cửa hàng ngày, cập nhật tuần |
| Stardew Valley | Giữ ô xanh bám cá; Perfect tăng chất lượng | Kỷ lục chiều dài, "First catch!" | Mùa, thời tiết, giờ | Co-op nhỏ | Mua một lần | Nhịp ngày và mùa |

Nguồn từng ô ở mục 1-6.

## 8. Ý tưởng chi tiết

Mọi mục là [SUY LUẬN] (đề xuất), nguồn cảm hứng đã kiểm ở mục 2-6.

1. Thấy nhau câu và khoe cá.
   Đồng bộ đoạn cá bay lên đầu và giơ khoe (đã có trong `cau-ca.js`) cho cả phòng, hiện câu meme của con cá 3 giây trên đầu, người đứng gần có 4-6 nút phản ứng hiện thành bong bóng.
   Hợp người 15-25 vì không cần gõ chữ trên điện thoại và tạo cớ để nói chuyện.
   Có thể thêm nút "chụp" xuất ảnh kiểu thẻ share (đã có mẫu ở `gui/the-share/`) để gửi Messenger, TikTok.
2. Loa phường thật.
   Ngưỡng theo tần suất tính được: Huyền Thoại trở lên đọc trong phòng, Thần Thoại đọc toàn game, Quý chỉ hiện chữ bay và bảng tin (báo cáo chơi nhiều người mục 3.6).
   Thêm tin sự kiện xóm theo giờ ("Chiều nay chợ cá Ông Ba thu mua cá rô giá gấp đôi").
3. Biểu cảm, câu nhanh, chat an toàn.
   Bánh xe 8 biểu cảm và 12 câu soạn sẵn kiểu Việt; chat tự do có lọc từ tục, chặn, báo cáo (thiết kế ở báo cáo chơi nhiều người mục 4).
4. Giải câu 3 phút của xóm.
   Một người bấm bắt đầu, loa đếm ngược, mỗi cá 1 điểm, cả phòng đủ mốc (ví dụ 15 cá) thì ai tham gia cũng được thưởng thêm; thưởng là xu hoặc đồ mặc, không phải đồ hiếm độc quyền.
5. Việc vặt trong ngày.
   Ba việc nhỏ làm trong 10 phút, đặt lại 5 giờ sáng giờ Việt Nam, không có chuỗi ngày để mất; lời giao việc do NPC nói (Ông Ba, chú Tư Lưới) cho có giọng làng.
6. Trời và con nước chung của phòng.
   Server giữ thời tiết phòng; mưa phùn vài phút mở 3-4 loài cá mưa; nước lên nước ròng theo giờ thật đổi bảng cá; cả phòng cùng thấy một trời nên có chuyện để nói.
7. Tín hiệu cá hiếm và nhịp chờ.
   Dấu "!" mỗi bậc một màu (dùng đúng `--r-*` của `game/tokens.css`) và tiếng cắn riêng; bóng cá theo cỡ trước khi cắn; chờ dài hơn, có rỉa giả, có lắc cần để rút ngắn; cá hiếm cửa sổ giật ngắn hơn.
8. Câu cạnh nhau có lợi.
   Đứng trong bán kính ngắn với người đang câu thì chờ cá ngắn hơn 10-15%; khuyến khích rủ bạn mà không ép.
9. Bảng cá to nhất xóm hôm nay.
   Bảng gỗ ở bến hiện 5 con to nhất của map trong ngày; bấm vào thấy sổ cá công khai của người đó.
10. Lễ Việt quay lại mỗi năm.
   Tết, Trung Thu có bản cá đặc biệt (ví dụ cá chép đội mũ ông Táo) và đồ mặc theo mùa, năm sau quay lại; chợ phiên 6 ô đổi mỗi ngày, công khai tỉ lệ.

Ý tưởng khác chưa xếp vào mười: danh hiệu xóm đùa hiện cạnh tên ("Vua câu rác", "Hụt 10 lần liên tiếp"), chuyến buýt lạ cuối tuần tới một bãi câu nhỏ có cá riêng (học Play Together đảo cuối tuần), điểm danh 7 ngày không phạt đứt chuỗi, cần vàng khi đủ sổ cá (ACNH), rác câu được đem bán cho NPC tái chế.

## 9. Giới hạn khảo sát

- Chưa chơi thử game nào trong phiên này; mọi cơ chế đọc từ trang chính thức và wiki.
- Minigame kéo cá thường của Play Together chỉ suy ra từ bảng thuộc tính cần, chưa có mô tả chính thức.
- Số người chơi Fisch đang online lấy từ wiki, chưa đối chiếu với trang Roblox (bị chặn trên máy khảo sát).
- Công sức S, M, L là ước lượng thô theo code hiện tại, chưa tính phần server.

## 10. Nguồn chính

- Play Together: [Google Play](https://play.google.com/store/apps/details?id=com.haegin.playtogether&hl=en), [HAEGIN press](https://www.haegin.kr/story_view.php?bo_table=press_en&lang=en&lang=en&wr_id=6), [hướng dẫn chính thức](https://hub.playtogether.haegin.kr/homegame-guide/whats-the-play-together), [trung tâm trợ giúp](https://help-playtogether.haegin.kr/hc/en-us).
- Animal Crossing: New Horizons: [Play Nintendo](https://play.nintendo.com/news-tips/tips-tricks/fishing-new-horizons-tips-and-tricks), [Nintendo UK](https://www.nintendo.com/en-gb/Games/Nintendo-Switch-games/Animal-Crossing-New-Horizons-1438623.html), [Nintendo JP hướng dẫn](https://www.nintendo.com/jp/ichikara/acbaa/02_en.html), [NookLink](https://www.nintendo.com/us/mobile-apps/nintendo-switch-app/nooklink/), Nookipedia (wiki): [Fishing](https://nookipedia.com/wiki/Fishing), [Fishing Tourney](https://nookipedia.com/wiki/Fishing_Tourney), [Critterpedia](https://nookipedia.com/wiki/Critterpedia), [Nook Miles+](https://nookipedia.com/wiki/Nook_Miles%2B), [Reaction](https://nookipedia.com/wiki/Reaction).
- WEBFISHING: [Steam](https://store.steampowered.com/app/3146520/WEBFISHING/), [Wikipedia](https://en.wikipedia.org/wiki/Webfishing), wiki: [Fishing](https://webfishing.wiki.gg/wiki/Fishing), [Events](https://webfishing.wiki.gg/wiki/Events).
- Fisch: [Roblox universe API](https://develop.roblox.com/v1/universes/5750914919), [Roblox votes API](https://games.roblox.com/v1/games/votes?universeIds=5750914919), Fischipedia (wiki): [Fisch](https://fischipedia.org/wiki/Fisch), [Fishing](https://fischipedia.org/wiki/Fishing), [Fish](https://fischipedia.org/wiki/Fish), [Rarity](https://fischipedia.org/wiki/Rarity), [Events](https://fischipedia.org/wiki/Events), [Megalodon Hunt](https://fischipedia.org/wiki/Megalodon_Hunt), [Daily Shopkeeper](https://fischipedia.org/wiki/Daily_Shopkeeper), [Shop](https://fischipedia.org/wiki/Shop).
- Stardew Valley: [trang chủ](https://www.stardewvalley.net/), [Stardew Valley Wiki Fishing](https://stardewvalleywiki.com/Fishing).
