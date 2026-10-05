# NPC động: nhân vật mạng chế, người chích cá, bị công an dí

Main duyệt toàn bộ bản này, giữ cả 4 nhân vật rủi ro vừa (người dùng yêu cầu đích danh; rủi ro ghi ở mục 8), thêm hai luật: Tư Chích không giật người dưới cấp 2 hay đang làm hướng dẫn Ông Ba; giật điện và nước động hiện cả với người câu giả gần đó (chỉ để xem).
Đã làm: dữ liệu ở `npc/npc-dong.json`, code ở `game/npc-dong.js`, định dạng ở `npc/README.md`, luật chạy ở `game/README.md` mục 6 NPC động.
Nghiên cứu nguồn (câu cửa miệng, ngoại hình gợi ý, lưu ý pháp lý, đường dẫn báo): `tai-lieu/tham-khao/nhan-vat-mang/bao-cao.md`.

## 1. Luật chung

- NPC động là diễn viên rig mềm như NPC đứng (`AGENTS.md` mục 5): không vẽ sprite riêng, mặc bộ đồ riêng NPC (không bán, người câu giả không mặc).
- Tên trong game là tên chế, không dùng tên thật; ngoại hình chỉ gợi (kiểu tóc, kiểu áo, điệu bộ), không vẽ mặt, hình xăm hay ảnh thật.
- Câu nói là câu meme đã phổ biến viết lại sang chuyện câu cá: không chửi tục, không nhắc tội danh thật, không cờ bạc, ma tuý, đòi nợ, đánh nhau.
- Lịch theo giờ chung của máy chủ (`su-kien.js` `bayGio`): mọi người cùng map thấy NPC xuất hiện cùng lúc; đường đi, hậu quả tính tại máy từng người (không gửi qua mạng).
- Một map chỉ có một NPC động một lúc (lịch lệch nhau); không xuất hiện lúc đang chuyển map, ở map cũ, hay khi người chơi chưa vào game.
- Đường đi: các điểm mốc theo lối chính của từng map ghi trong `npc/npc-dong.json` (toạ độ ô); lúc chạy nối các mốc bằng A* trên lưới đi được (xe máy dùng lưới hộp xe của `canh.js`), mốc lệch khỏi chỗ đi được (map vẽ lại) thì lấy ô đi được gần nhất, nên không bao giờ đi vào nước hay xuyên nhà.
- Bóng chat trên đầu dùng bóng nói kiểu bản cũ (`.loi-noi` của `choi.js`), nói tối đa 2 câu mỗi lần xuất hiện, không đè bảng kéo khi người chơi đang câu.
- Thử: `?npcDong=<id>[:giây]` chỉ cho NPC đó ra ở map đang đứng, mỗi `giây + 20` giây một lượt (lượt đầu trong vòng 20 giây).

## 2. Danh sách

| id | Tên trong game | Gợi ý từ | Ngoại hình (bộ đồ) | Phương tiện, hành vi |
| --- | --- | --- | --- | --- |
| `anh-banh` | Anh Bảnh | Khá Bảnh | áo ba lỗ trắng, quần jean, giày thể thao, nón bảo hiểm (đồ có sẵn) | xe máy chạy qua lối chính, gần người chơi thì dừng 3 giây nói một câu rồi bốc đầu nhẹ chạy tiếp (múa quạt cần tư thế rig mới, chưa làm) |
| `anh-le-phu` | Anh Lê Phú | Phú Lê | đầu trọc (tóc mới `dau-troc`), áo ba lỗ đen có dây chuyền vàng to (đồ mới `ao-ba-lo-den-xich`), quần jean, dép lào | đi bộ chậm, dừng cạnh người chơi |
| `chu-truong` | Chú Trường | Trường Con | mũ lưỡi trai rêu sụp, sơ mi ca rô rộng, quần đùi kaki, dép lào đỏ (đồ có sẵn) | đi bộ; người chơi vừa câu được cá trong 20 giây trước thì lon ton tới xin phần |
| `bac-huan` | Bác Huấn | Huấn Hoa Hồng | sơ mi hoa đỏ (đồ mới `ao-so-mi-hoa-do`), quần tây xám, giày da (có sẵn) | đi bộ, dừng giảng đạo lý câu cá |
| `anh-lam-de` | Anh Lâm Dẻ | Lê Dương Bảo Lâm | tóc xoăn, sơ mi hoa vàng chanh (đồ mới `ao-so-mi-hoa-vang`), quần jean, giày thể thao | đi bộ; người chơi vừa giơ cá khoe hay vừa sổng cá thì trêu |
| `thay-loc` | Thầy Lộc | Lộc Fuho | mũ bảo hộ vàng (đồ mới `mu-bao-ho`), áo thun xám (đồ mới `ao-thun-xam`), quần dài đen, dép tổ ong | đi bộ, dừng "dạy nghề câu" |
| `tu-chich` | Tư Chích | không ai (nhân vật bịa) | mũ tai bèo, áo bình ắc quy đeo lưng (đồ mới `ao-binh-chich`), quần đùi xanh, dép lào; cầm cần chích (cần mới `chich-dien` ở `can-cau.js`) | cơ chế 1: người chích cá |
| `ba-choi` | Ba Chọi | không ai (nhân vật bịa) | áo bà ba nâu, quần đùi kaki, khăn rằn (có sẵn) | cơ chế 2: bị công an dí, nhảy sông |
| `cong-an-1`, `cong-an-2` | Công an xã | không ai | áo, quần, mũ công an xã (đồ mới `ao-cong-an`, `quan-cong-an`, `mu-cong-an`; màu xanh lá, không phù hiệu, không chữ) | chạy đuổi theo Ba Chọi |

Đồ mới làm theo cách G1 làm đồ lễ: áo vẽ bằng code trong `nhan_vat_manh.py` (`DO_VE`, `HAM_DO_VE`), mũ công an và mũ bảo hộ từ sheet GPT Image 2 `nhan-vat/nguon/sheet-mu-cong-an-bao-ho.webp` (tham chiếu `sheet-mu-rom-bao-hiem.webp`, `sheet-non-le.webp`); mọi món có `{ "phatHanh": false, "lyDo": "đồ riêng NPC động (...)" }` trong `vat-pham/du-lieu.json`; tự có 5 hướng vẽ (hướng chéo uốn từ hướng thẳng).

## 3. Câu nói (đã viết lại, không câu nào nguyên văn có từ tục)

- Anh Bảnh: "Bảnh chào cả xóm nhá!"; "Chào 500 anh em cần thủ nhá!"; "Anh em mình là cái gì nào? Hội ghiền câu!"; "Đứt cước rồi, tầm này còn gì nữa đâu mà khóc với sầu!".
- Anh Lê Phú: "Móm trước cá sau, thế mới giàu em ơi!"; "Cá to cá nhỏ đều là phù du, anh em rủ nhau đi câu mới là trường tồn!"; "Đứng mép bờ thì đứng cho vững, kẻo lộn cổ xuống sông!".
- Chú Trường: "Câu được cá to thì nhớ phần chú một con nướng trui nghen!"; "Thôi cá sẩy rồi thì ok đi em, lát thả cần mẻ khác!"; "Các cháu đi câu nhớ giữ sạch bờ sông nghen!".
- Bác Huấn: "Có làm thì mới có ăn, có buông cần thì mới có cá!"; "Không chịu đào giun mà đòi cá to thì chỉ có hóng gió!"; "Câu bến chung phải kính trên nhường dưới nghen các em!".
- Anh Lâm Dẻ: "Mới câu con lòng tong mà khoe cả xóm, sao hay ra dẻ quá à!"; "Ra bến câu là phải vui vẻ, đừng để cái mặt như cái tô!"; "Mũi tên uất hận, giật hụt con cá cụ!".
- Thầy Lộc: "Các em chuẩn bị cần câu chưa, hôm nay thầy dạy móc giun nè!"; "Tay cầm cần vai vác giỏ, thầy vẫn đẹp trai nhất xóm!"; "Làm nghề gì cũng được, miễn lương thiện các em ơi!".
- Tư Chích: "Chích một phát là cả đàn nổi lên!"; "Bà con né ra, điện cao thế đó!" (câu của kẻ xấu, chỉ để người chơi biết mà tránh).
- Ba Chọi: "Con gà nhà tui chỉ tập thể dục thôi mà!"; "Né ra né ra, tui nhảy đây!".
- Công an xã: "Đứng lại! Tụ tập đá gà gây mất trật tự!"; "Lại nhảy xuống nước nữa rồi!".

## 4. Lịch theo giờ chung

| NPC | Chu kỳ | Lệch theo map | Thời lượng tối đa |
| --- | --- | --- | --- |
| Anh Bảnh | 7 phút | Bến Cây Gạo 1, Phố 3, Đồi 5 phút | 45 giây |
| 5 NPC đi bộ còn lại | mỗi người 17 phút, lệch nhau 3 phút | theo map | 60 giây |
| Tư Chích | 13 phút | lệch 6 phút với Anh Bảnh | 90 giây |
| Ba Chọi và công an | 11 phút | lệch 8 phút | 40 giây |

- Trùng giờ thì NPC xếp sau đợi lượt kế (một map một NPC động một lúc).
- Số liệu trong `npc/npc-dong.json`, chỉnh không phải sửa code.

## 5. Cơ chế 1: Tư Chích chích điện

- Xuất hiện ở cổng gần nhất, đi bộ tới người chơi nếu người chơi đang câu (từ lấy đà tới kéo); người chơi không câu (hay được miễn, xem dưới) thì đi tới người câu giả đang câu gần người chơi nhất, không có ai thì ra mép nước gần người chơi chích cá một mình (tia điện xuống mặt nước, gợn) rồi bỏ đi.
- Tới cách người bị nhắm 40 ô (hai người không đứng chồng lên nhau) thì chích: tia điện vàng lõi trắng viền nâu từ đầu cần sang thân người đó, người chơi bị giật:
  - mất lượt câu đang dở (phao thu về, cá đang kéo sổng mất), không mất xu, không mất cá trong giỏ, không mất mồi;
  - run người 2 giây (rig `giatDien` chồng lên mọi tư thế: run ngang, nảy, tay giật, đầu lắc, mặt ngạc nhiên, tia lách tách quanh thân; không thêm tư thế rig mới) và khoá điều khiển 2 giây (phím, chạm, nút câu, nút xe không có tác dụng);
  - màn rung nhẹ 0,5 giây (lệch tối đa 2 px thiết bị), chữ bay "Bị giật tê người! Mất lượt câu";
  - loa phường: "Alo alo! Có người chích điện cá ở <map>, <tên> bị giật tê cả người. Chích điện là phạm luật, hại cá con, bà con thấy thì tránh xa nha!".
- Mỗi lần xuất hiện chỉ giật một lần; giật xong Tư Chích chạy ra cổng; người chơi cất cần trước khi hắn tới thì thoát (hắn chọn lại người bị nhắm mỗi 0,8 giây).
- Không giật người chơi đang mở hộp thoại, đang chuyển map, đang cưỡi xe (xe chạy nhanh hơn, coi như né được), dưới cấp 2 hay đang làm hướng dẫn Ông Ba; người câu giả bị giật thì run, thu cần nghỉ rồi câu lại, loa vẫn đọc tên họ.

## 6. Cơ chế 2: Ba Chọi bị công an dí, nhảy sông

- Ba Chọi chạy từ cổng (1,15 lần tốc độ đi bộ) tới một chỗ mép nước câu được gần người chơi (cách người chơi 60 tới 200 ô, ưu tiên trong màn), hai công an vào sau 1,5 và 2,4 giây chạy theo.
- Tới mép nước thì nhảy theo vòng cung, rơi xuống nước: bọt trắng, bốn vòng gợn lớn, rồi bơi mất (vệt gợn đi ra xa 4 giây).
- Nước động: trong 90 giây, phao rơi trong bán kính 120 ô quanh chỗ nhảy thì thời gian chờ cá cắn nhân 2 (tỉ lệ cắn còn 50%); phao đang chờ trong vùng lúc Ba Chọi nhảy thì cá sợ chạy (chọn lại con và thời gian chờ, chữ "Nước động, cá chạy hết rồi!"); cá đã cắn câu hay đang kéo thì không sao.
  Trong 90 giây đó vùng nước có gợn lăn tăn để người chơi biết mà né.
- Công an tới mép nước dừng 3 giây (một người nói câu của mình), rồi về cổng.
- Loa phường: "Alo alo! Ba Chọi bị công an xã dí vì tụ tập đá gà, nhảy luôn xuống nước ở <map>. Bà con câu gần đó chịu khó chờ cá về nha!".
- Người câu giả đứng câu trong vùng thì thu cần nghỉ 6 tới 14 giây (chữ "Cá chạy hết rồi!").

## 7. Tránh phá game

- Không hậu quả nào mất xu, cá trong giỏ, mồi, đồ hay tiến trình; giật chỉ mất lượt câu đang dở và 2 giây điều khiển; nước động chỉ chậm cắn trong 90 giây ở một vùng 120 ô.
- Mỗi người chơi bị giật nhiều nhất một lần mỗi 13 phút (một lần mỗi lượt Tư Chích).
- NPC động không chặn đường người chơi (không có hộp va chạm), không bấm nói chuyện được, không làm nhiệm vụ hỏng.
- Điện thoại: bóng chat và chữ bay dùng lớp có sẵn, không thêm phần tử HUD.

## 8. Rủi ro pháp lý (dựa trên người thật)

- Bộ luật Dân sự 2015 Điều 32 (hình ảnh) và Điều 34 (danh dự, nhân phẩm, uy tín): dùng hình ảnh người thật phải được đồng ý, vì thương mại phải trả thù lao; luật Việt Nam không có ngoại lệ "nhại" rõ ràng như luật Mỹ.
- Nghị định 15/2020 (sửa bởi 14/2022) phạt đăng nội dung xúc phạm danh dự người khác, cổ vũ cờ bạc, bạo lực.
- Cách giảm rủi ro trong bản này: đổi tên, không vẽ mặt hay hình xăm, chỉ dùng câu meme đã phổ biến viết lại vui vẻ, không nhắc tội danh hay chuyện đời tư, nhân vật làm việc tốt hoặc vô hại; hai việc xấu (chích điện, đá gà) giao cho nhân vật bịa và có hậu quả.
- Rủi ro còn lại: thấp tới vừa với người chưa có án (Anh Lâm Dẻ, Thầy Lộc); vừa với người từng có án hoặc đang bị điều tra (Anh Bảnh, Anh Lê Phú, Chú Trường, Bác Huấn) vì báo chí từng phê phán việc thần tượng hoá "giang hồ mạng"; nếu muốn an toàn hơn có thể bỏ bốn nhân vật này, giữ hai nhân vật không có án và hai nhân vật bịa.
