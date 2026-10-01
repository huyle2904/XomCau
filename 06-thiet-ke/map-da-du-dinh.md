# Các map (khu câu) Xóm Câu đã dự định

Ngày rà: 2026-10-01.
Phạm vi: chỉ đọc file trong repo và lịch sử git, không tra web.
Đã duyệt cả 4 commit (`git log --all`): `0fb3ac7` (commit đầu), `bef3c69` ("Dọn thư mục", xoá 136 file), `f4f305e` (AGENTS.md), `c3a3f79` (bản xem trước GUI), cộng thư mục làm việc hiện tại.
Quy ước nguồn: `file:dòng` là thư mục làm việc hiện tại (viết tắt TLV); `commit:đường dẫn:dòng` là nội dung trong lịch sử git.
Thư mục làm việc đang có thay đổi chưa commit ở `gui-xem-truoc-man.js`, `AGENTS.md`, `index.html` và vài file khác (`git status`), nên dòng của TLV lệch so với `c3a3f79`; khối `VUNG` giống hệt nhau ở cả hai.

## 0. Kết quả nhanh

- Trong code hiện tại có đúng 5 khu: Ao Làng, Mương Ruộng, Bến Sông, Giếng Làng, Vực Thẳm Lân Quang (mảng `VUNG`).
- Chỉ Ao Làng có ảnh nền và chơi được; 4 khu còn lại chỉ có tên, mô tả, điều kiện mở và một loài cá đặc sản, chưa có ảnh nền.
- Chỉ còn trong lịch sử git: 3 cảnh Ao Làng kiểu cũ (bến câu dọc 360x640, bến MMO 960x540, phòng câu vẽ bằng code) và một ảnh AI "phòng bè cá" ngoài vịnh biển chưa từng được dùng.
- "Ông Ba", "Ven Biển", "Biển Khơi" chưa từng được nhắc ở bất kỳ file hay commit nào trước `06-thiet-ke/chuyen-map.md` (`git grep` ở cả 4 commit và TLV).
- Có nhiều chỗ nguồn mâu thuẫn nhau (mục 2), nặng nhất là nơi ở của Cá Lóc, Cá Bống Của Tấm và Giếng Làng.

## 1. Bảng các map và khu từng được nhắc

Cột "Còn trong code": CÓ là còn ở TLV, XOÁ là chỉ còn trong lịch sử git.

| # | Tên | Nguồn | Mô tả đã có | Điều kiện mở cũ | Cá, loài gắn với map | Ảnh nền | Còn trong code |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Ao Làng (`ao-lang`) | `src/man-hinh/gui-xem-truoc-man.js:61` (`c3a3f79:...:59`); HUD `src/man-hinh/21-gui-xem-truoc.html:29`; `AGENTS.md:93-101` ("Map (khu câu mới)") | "Cá đồng quen mặt, rác vui, thỉnh thoảng có cua đột biến." Có 3 phòng mẫu 18, 20, 14 người, phòng đủ 20 thì "đầy" (`gui-xem-truoc-man.js:61`, `:566`) | Cấp 1 (`cap: 1`) | Cá Rô Đồng (Thường), Cá Lóc (Khá), Cá Chép (Khá), Cá Trê Trâu (Hiếm), Cá Rô Phi Công (Hiếm), Cua Càng Máy Xúc (Quý), 3 món rác (`gui-xem-truoc-man.js:16-24`, tất cả `vung: 'ao-lang'`) | CÓ: `02-asset-goc/nen-avatar-style-goc.webp` 1672x941 (hồ chữ nhật giữa, lối đá, cổng làng đỏ, chòi rơm, giếng góc dưới trái); `gui-xem-truoc.css:346` dùng làm ảnh thẻ | CÓ |
| 1a | Điểm câu con trong Ao Làng: "mương ruộng", "ruộng lúa", "cống thoát nước", "Bờ đá", "Đáy Ao Làng" | trường `noi` ở `gui-xem-truoc-man.js:16` (Rô Đồng), `:17` (Lóc), `:19` (Trê Trâu), `:21` (Cua), `:22-24` (rác) | Là chỗ ghi trên thẻ cá, không phải map riêng | không có | như dòng 1 | không | CÓ |
| 2 | Mương Ruộng (`muong-ruong`) | `gui-xem-truoc-man.js:62` (`c3a3f79:...:60`) | "Nước cạn, bùn non, lươn lẹo đầy mương." | Cấp 5 | Con Lươn Lẹo (Hiếm, `:25`, `vung: 'muong-ruong'`, gợi ý "Sống ở chỗ bùn, không phải ở ao.") | Chưa: thẻ bản đồ chỉ có bóng cá (`:575`, `bong(v.dacSan, 2)`) | CÓ |
| 3 | Bến Sông (`ben-song`) | `gui-xem-truoc-man.js:63` (`c3a3f79:...:61`) | "Cá sông to khoẻ, phải có Cần Máy mới kéo nổi." | Cấp 12 | `dacSan: 'ca-loc'` (Cá Lóc), nhưng thẻ Cá Lóc ghi `vung: 'ao-lang'` (`:17`) | Chưa (chỉ có bóng cá) | CÓ |
| 4 | Giếng Làng (`gieng-lang`) | `gui-xem-truoc-man.js:64` (`c3a3f79:...:62`); `src/man-hinh/share-the-ca.html:54-55` | "Nghe nói phải gọi đúng câu thì giếng mới cho câu." Câu gọi: "bống bống bang bang" cạnh giếng làng | `cap: 0`, hiển thị "Chưa ai biết cách mở" (`:570`): mở bằng bí mật | Cá Bống Của Tấm (Huyền Thoại, `:26`, `vung: 'gieng-lang'`) | Chưa riêng; nhưng giếng đã có trong nền Ao Làng (góc dưới trái) | CÓ |
| 5 | Vực Thẳm Lân Quang (`vuc-tham`) | `gui-xem-truoc-man.js:65` (`c3a3f79:...:63`); `share-the-ca.html:51-52`; `index.html:102` ("Quý · vực thẳm, hút sạch mồi"; `c3a3f79:index.html:101`) | "Tối om, dưới đáy có gì đó phát sáng." | Cấp 25 | Kraken Con Chưa Cai Sữa (Quý, `:27`); "Kraken Mẹ" (câu meme `share-the-ca.html:52`, skin sự kiện `gui-xem-truoc-man.js:45`) | Chưa | CÓ |
| 6 | "Bến câu Ao Làng" bản dọc 360x640 | `0fb3ac7:src/man-hinh/01-ben-cau.html:8` (aria "Bến câu Ao Làng", alt "Bến gỗ bên sông lúc hoàng hôn"); `0fb3ac7:index.html:86` ("Bến câu (chơi chính)"); `0fb3ac7:src/man-hinh/04-so-ca.html:6` ("Sổ Cá · Ao Làng") | Cảnh dọc: bến gỗ phía trên, dưới nước có dép tổ ong và lon móp | không có | Cá và rác của Ao Làng (sổ cá cũ chỉ có Ao Làng) | CÓ trong lịch sử: `0fb3ac7:02-asset-goc/nen-ben-song.webp` 941x1672 | XOÁ (`bef3c69`) |
| 7 | "Bến Ao Làng" bản MMO 960x540 | `0fb3ac7:src/man-hinh/mmo.js:34` (alt "bốn cầu gỗ bên sông, sạp cá và giếng làng"), `:51` ("Xóm Câu · Bến Ao Làng", "Kênh 1 · 126 người"); `0fb3ac7:src/man-hinh/mmo.css:52` (bản đồ nhỏ) | Sông hoàng hôn, 4 cầu gỗ ra nước, sạp cá, cây đa, giếng làng | không có | không ghi riêng | CÓ trong lịch sử: `0fb3ac7:02-asset-goc/ban-do-xom-cau.webp` 1672x941 | XOÁ |
| 8 | "Phòng câu Ao Làng" (vẽ bằng code) | `0fb3ac7:src/man-hinh/10-ao-lang-phong-cau.html:5`; `0fb3ac7:src/ve_nen_avatar.py:1-5` ("hồ giữa, lối lát đá bao quanh, 4 ngả đường, cổng làng phía trên... giếng"); `0fb3ac7:src/ve_nen_don_gian.py:1` | Hồ giữa, lối đá, cổng làng, chòi bán mồi, giếng; cùng bố cục với nền Ao Làng hiện tại [SUY LUẬN: là tiền thân của nền hiện tại] | không có | NPC Ông Tư, Bà Năm trong cảnh (`10-ao-lang-phong-cau.html:103`, `:111`) | CÓ trong lịch sử: `0fb3ac7:02-asset-goc/phong-ao-lang.webp` 1672x941 | XOÁ; commit `bef3c69` ghi giữ "nền ao làng hiện tại" |
| 9 | "Phòng bè cá" (đoán theo tên file) | `0fb3ac7:02-asset-goc/phong-be-ca.webp`; xoá ở `bef3c69`; không file văn bản nào nhắc tới (`git grep` cả 4 commit) | Ảnh AI: bè nuôi cá nổi giữa vịnh, nhà chòi mái xanh, ghe nhỏ, đảo đá vôi, hoàng hôn | không có | không có | CÓ trong lịch sử: 1672x940 | XOÁ (chưa từng được dùng) |
| 10 | Chợ cá Bà Năm | GUI `gui-xem-truoc-man.js:550` (`veCho`), `21-gui-xem-truoc.html:43`; cũ `0fb3ac7:...:10-ao-lang-phong-cau.html:111`, `mmo.js:38-39` | Là NPC và màn GUI nằm trong Ao Làng, không phải map riêng | không có | Cá bán lại, tin loa phường (`gui-xem-truoc-man.js:69`) | Không | CÓ (là GUI) |
| 11 | "Hồ", "Cửa sông" (loại nước, không có map tương ứng) | `gui-xem-truoc-man.js:39` (Cần Máy "hợp: Sông, hồ"); `0fb3ac7:src/man-hinh/03-can-cau.html:64` ("Hợp vùng: Ao · Sông · Cửa sông") | Chữ trong thuộc tính "hợp" của Cần Máy | không có | không | Không | CÓ (hồ), XOÁ (cửa sông) |

Nguồn đã xem mà không có thông tin map: `03-asset-xu-ly/atlas.json` (chỉ 19 khung sprite cá, cần, mèo, Kraken, không có trường map), `03-asset-xu-ly/nhan-vat/manh/rig.json` (không có chữ nào về map), `src/nhan_vat_manh.py` bảng `CA` dòng 106-113 (5 loài cá và dép tổ ong, chỉ có ô sheet, cỡ, cm, không có nơi ở), `04-man-hinh` (ảnh thẻ share và nhân vật), `AGENTS.md` (mục 6 là luật làm map chung, không liệt kê map nào).
`05-tham-khao/zoo-pet` và `05-tham-khao/tutien2d-gameplay.jpg` là ảnh game khác, không phải kế hoạch map của Xóm Câu (ảnh `zoo-pet/07-vung-rung-co-quai.png` là màn "Rừng Nấm Tinh Nghịch" của game khác; `tutien2d` chưa mở xem).

## 2. Những chỗ nguồn mâu thuẫn

1. Cá Lóc ở đâu:
   - `VUNG` cho Bến Sông cá đặc sản là Cá Lóc (`gui-xem-truoc-man.js:63`).
   - Thẻ cá Lóc ghi `noi: 'Ao Làng, ruộng lúa'` và `vung: 'ao-lang'` (`:17`).
   - Hệ quả thật: không loài nào có `vung: 'ben-song'`, nên Sổ Cá không có tab Bến Sông (tab chỉ lấy khu có loài, `:494`).
2. Cá Bống Của Tấm ở đâu:
   - Giếng Làng (`gui-xem-truoc-man.js:64`, `:26`; `share-the-ca.html:54`).
   - "chúa vùng ao làng" (`index.html:103` TLV, `0fb3ac7:index.html:125`).
3. Giếng là khu riêng hay một điểm trong Ao Làng:
   - `VUNG` coi là khu bí mật riêng (`cap: 0`).
   - Nền Ao Làng hiện tại đã có giếng ở góc dưới trái; bản MMO cũ cũng có giếng cạnh bến (`mmo.js:34`); bản vẽ code cũ có giếng (`ve_nen_avatar.py:5`).
4. Tên "Bến Sông" trùng với tên file `nen-ben-song.webp`:
   - File này là bến câu của Ao Làng (`01-ben-cau.html:8`), không liên quan khu "Bến Sông cấp 12".
   - `share-loa-phuong.html:30` vẫn dùng ảnh `03-asset-xu-ly/the-share/nen-ben-song.png` làm nền thẻ share "Ao Làng".
5. Điều kiện mở chồng nhau, mỗi chỗ một kiểu:
   - Theo cấp: `cap` 1, 5, 12, 25 (`gui-xem-truoc-man.js:61-65`).
   - Theo cần: "phải có Cần Máy mới kéo nổi" (`:63`), Cần Tre "hợp Ao, mương", Cần Máy "hợp Sông, hồ" (`:38-39`), "cần hợp vùng thì cá cắn nhanh hơn" (`:446`).
   - Theo bí mật: Giếng Làng (`:64`).
   - Theo "chúa vùng": Cần Khương Tử Nha rơi từ chúa vùng (`:41`, `:535`), skin sự kiện Kraken Mẹ (`:45`).
6. Cần Máy hợp vùng nào: cũ "Ao · Sông · Cửa sông" (`0fb3ac7:03-can-cau.html:64`), nay "Sông, hồ" (`gui-xem-truoc-man.js:39`); "hồ" và "cửa sông" chưa có map nào.
7. Mương Ruộng khoá cấp 5 nhưng cần khởi đầu Cần Tre vốn "hợp Ao, mương" (`:62` và `:38`; `index.html:110`): cần khởi đầu đã hợp với một khu mà cấp lại chặn.
8. Sức chứa và tên phòng:
   - Hiện tại: "Phòng", tối đa 20 người (`:566`; HUD "Phòng 3 14/20" ở `21-gui-xem-truoc.html:29`), tổng "52 người đang câu" (`:329`).
   - Cũ: "Kênh 1 · 126 người" (`0fb3ac7:src/man-hinh/mmo.js:51`).
9. Cá hiếm ngay ở khu đầu: Ao Làng cấp 1 đã có Trê Trâu (Hiếm), Rô Phi Công (Hiếm), Cua Càng Máy Xúc (Quý) (`:19-21`), dù mô tả khu nói "cá đồng quen mặt, rác vui".
10. NPC khởi đầu: bản cũ có Ông Tư (NPC cạnh ghế nhựa đỏ, `10-ao-lang-phong-cau.html:103`; hiện còn chữ "Mồi bí truyền của Ông Tư", `gui-xem-truoc-man.js:52`) và Bà Năm; không có Ông Ba ở đâu trong repo.
11. `AGENTS.md:93` đặt tên mục "Map (khu câu mới)" và luật "một tấm nền 1672x941, mặt nước lớn ở giữa" (`:95`, `:97`) áp cho mọi map mới, trái với hướng map rộng có camera bám (đã nói ở `05-tham-khao/ben-dua/bao-cao.md`); chỉ ghi nhận, không đề xuất sửa ở đây.

## 3. Đối chiếu với ý mới

Ý mới (theo `06-thiet-ke/chuyen-map.md`): map chính có Ông Ba và vùng câu tập sự; các map khác đi được nhưng câu hạn chế theo cần; mở dài tới Ven Biển và Biển Khơi.
Chỉ nêu nhận xét, không viết nội dung mới cho từng map.

| Map cũ | Khớp ý mới? | Nhận xét |
| --- | --- | --- |
| Ao Làng | Khớp vai trò map chính | Có ảnh nền, phòng, Bà Năm, cá Thường và rác. Chưa có Ông Ba (chỉ có Ông Tư cũ). Chưa có "vùng tập sự chỉ cá thường": hiện còn cá Hiếm và Quý trong cùng map (mục 2.9). |
| Mương Ruộng | Khớp, nhưng khoá cấp 5 phải bỏ | Cần Tre đã hợp "ao, mương" nên đây là map kế tiếp tự nhiên; điều kiện mở cũ (cấp) mâu thuẫn ý "đi được mọi map". |
| Bến Sông | Khớp nhất với "câu bị hạn chế theo cần" | Mô tả cũ đã nói "phải có Cần Máy mới kéo nổi"; chỉ cần thay khoá cấp 12 bằng hạn chế theo cần. Thiếu loài gắn với khu (Cá Lóc đang ghi ở Ao Làng) và tên trùng `nen-ben-song`. |
| Giếng Làng | Khớp ý "map ẩn" | Là bí mật nên không cần đi được ngay; còn mơ hồ là khu riêng hay điểm trong Ao Làng. |
| Vực Thẳm Lân Quang | Khớp ý "sâu, ra xa" | Cấp 25 phải bỏ; chưa có vị trí trong sơ đồ (chuyen-map.md Q11 đề xuất nối từ Biển Khơi). Đã có Kraken Con và Kraken Mẹ làm cốt truyện sẵn. |
| Bến câu dọc, Bến MMO, Phòng câu code (đã xoá) | Không cần | Chỉ là 3 bản của Ao Làng, không phải map mới; có thể coi là tư liệu hình ảnh. |
| Phòng bè cá (đã xoá) | Có thể liên quan Ven Biển hoặc Biển Khơi | Là ảnh duy nhất trong repo về biển, vịnh, bè cá; chưa từng gắn với map nào hay tài liệu nào. |
| Chợ cá Bà Năm | Không phải map | Là NPC và GUI trong Ao Làng; không cần chỗ trong sơ đồ nối map. |
| "Hồ", "Cửa sông" | Thiếu hoặc nhập vào map khác | Chỉ là chữ trong thuộc tính cần; "cửa sông" gợi đúng vùng giữa sông và biển nên liên quan Ven Biển. |

Còn thiếu so với ý mới:

- Ven Biển và Biển Khơi chưa có mặt ở đâu trước `06-thiet-ke/chuyen-map.md`.
- Ông Ba và vùng câu tập sự.
- Ảnh nền cho 4 map (Mương Ruộng, Bến Sông, Giếng Làng, Vực Thẳm), Ven Biển, Biển Khơi.
- Không có thông tin nào ở trường `phong` của khu ngoài Ao Làng (chỉ Ao Làng có danh sách phòng, `gui-xem-truoc-man.js:61`).

Nên bỏ hoặc đổi tên (chỉ là nhận xét):

- Bỏ khoá cấp `cap` khỏi mọi khu (xung đột trực tiếp với ý "map nào cũng đi được").
- Cân nhắc đổi tên "Bến Sông" hoặc đổi tên file `nen-ben-song` trong thẻ share, vì hai thứ khác nhau cùng mang tên này.
- Làm rõ "Giếng Làng" là map hay điểm trong Ao Làng trước khi vẽ ảnh nền riêng.

## 4. Giới hạn

- Không tra web, không mở ảnh `tutien2d-gameplay.jpg`.
- Tên "phòng bè cá" là suy đoán từ tên file `phong-be-ca.webp` và nội dung ảnh [SUY LUẬN]; không có văn bản nào xác nhận.
- Dòng của thư mục làm việc có thể đổi nếu main sửa tiếp `gui-xem-truoc-man.js`.
