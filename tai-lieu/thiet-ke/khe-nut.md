# Khe nứt và trời đổi: lý do có sinh vật đặc biệt, sự kiện môi trường, màn mở đầu

Bản thiết kế để người dùng duyệt, chưa sửa game.
Bản này theo các câu người dùng chốt ngày 2026-10-04 (mục 0.1, hai lượt); thay hai bản trước ("một cổng Thuỷ Cung", "khe nứt có chỗ cố định và sức khoẻ nước").
Mọi con số (khung giờ, tỉ lệ, giá, số kỷ vật) là số đề xuất để thử, chỉnh khi làm.
Đọc kèm: `tai-lieu/thiet-ke/thiet-ke-game.md`, `sinh-vat/du-lieu.json`, `vat-pham/du-lieu.json` (cần, nâng cần, vật liệu), `npc/du-lieu.json` (chuỗi người mới `nm-*`), `game/README.md` mục 6.

## 0. Tóm tắt

- Con người tác động xấu tới sông nước lâu ngày, đáy nước nứt ra những khe; từ khe có sinh vật đặc biệt trồi lên. Chỉ kể chung chung, không nói khe ở đâu, mở khi nào.
- Khe nứt chỉ là lý do giải thích vì sao có sinh vật đặc biệt, không thành cơ chế, không có vật hay vùng "khe" trên map.
- Sinh vật chia 2 nhóm: Thật (loài có thật) và Sinh vật khe nứt (huyền ảo, tích Việt); 13 con Tếu tạm gác, giữ nguyên trong game, chưa xét.
- Sinh vật khe nứt: 5 con hiện có cộng 2 con mới (Rùa Đá Sơn Tinh ở Đồi Thông, Ốc Gạo Thần ở Bến Cây Gạo, đều bậc Quý); Kraken Con đổi tên thành Bạch Tuộc Con Nhà Hà Bá; 3 con ở map đang gác dời về map đang mở.
- Map Bến Ông Ba đổi tên hiện thành Bến Cây Gạo (id `ben-ong-ba` giữ nguyên); Ông Ba vẫn là NPC ở đó.
- Tính năng mới "Trời đổi": trong vài khung giờ, đôi khi môi trường đổi (trời sầm, mưa rào, nước xoáy, sương, giông); lúc đó mới ra con Huyền Thoại, Thần Thoại và tỉ lệ cao hơn.
- Sinh vật khe nứt bán như cá thường (càng hiếm càng nhiều xu) và còn cho thêm một "kỷ vật" riêng của con đó.
- Kỷ vật dùng để nâng cần quá bậc hiện có, đổi skin cần và phao mang dáng con đó, đổi đồ trang trí nhà, gom đủ bộ đổi Cần Khương Tử Nha.
- Màn mở đầu 7 câu của Ông Ba, khoảng 1 phút, bỏ qua được, gộp vào bước `nm-chao`; người đã có tiến trình không bị ép xem.
- Tên NPC giữ như hiện tại; sức khoẻ nước chưa làm.
- Phase 2 ước khoảng 16 ngày làm của agent, chia 3 nhánh song song (mục 7).

### 0.1 Người dùng đã chốt (2026-10-04)

| Câu | Chốt |
| --- | --- |
| Nguyên nhân | Nói chung chung: những tác động xấu gây ảnh hưởng, từ đó khe nứt xuất hiện |
| Sức khoẻ nước | Tạm thời chưa làm |
| Chỗ khe nứt | Không nêu rõ ở đâu, khi nào; chỉ là lý do có sinh vật đặc biệt |
| Bán sinh vật khe nứt | Bán như bình thường, càng hiếm càng nhiều xu; thêm nguyên liệu để nâng cần, mở khoá |
| Nhịp khe | Bỏ (không còn khe theo lịch) |
| Kraken Con | Đổi tên |
| Con mới cho Đồi Thông | Có (Rùa Đá Sơn Tinh) |
| Đổi tên NPC | Tạm giữ như hiện tại |
| Tầng Tếu | Tạm bỏ qua: nhiều con hơi lố, không hài |
| Trời tối, mưa, xoáy nước | Hay: làm thành sự kiện trong khung giờ nhất định, có tỉ lệ ra sinh vật thần thoại xịn, hiếm hơn |
| Dời 3 con ở map đang gác | Có dời |
| Tên map Bến Ông Ba | Đổi thành Bến Cây Gạo, chỉ đổi tên hiện, giữ id `ben-ong-ba` (mục 6.5) |
| Kỷ vật | Làm luôn mọi cách dùng: Nâng ngọc, skin cần và phao, đồ nhà, Cần Khương Tử Nha |
| Con khe nứt Quý cho Bến Cây Gạo | Thêm (Ốc Gạo Thần) |

## 1. Câu chuyện nền

- Mấy năm nay người ta xả rác, hút cát, chích điện cá, đổ nước thải xuống sông, hồ, suối; nước bị hành lâu ngày.
- Đáy nước chịu không nổi, nứt ra những khe; ở đâu, từ hồi nào thì không ai chắc.
- Từ khe, thỉnh thoảng có sinh vật kỳ lạ trồi lên: bống của cô Tấm, thuồng luồng con, cá chép đang hoá rồng...
- Hễ trời đổi bất thường (sầm tối, mưa rào, nước xoáy) là mấy con đó hay lên nhất.
- Ông bà nói dưới đó là Thuỷ Cung; thiệt hay không thì Ông Ba cũng chịu, game giữ làm bí ẩn.
- Giọng kể là chuyện xóm, than mà vẫn cười, không giảng đạo; không nêu tên ai, không chỉ chỗ.
- Người kể: Ông Ba ở màn mở đầu; loa phường và NPC thỉnh thoảng nhắc một câu bóng gió (ví dụ cụ Tám: "Trời sầm kiểu này là dưới sông có con gì lạ lên đó.").
- Map mới sau này (ven biển, đảo giữa biển) cũng có sinh vật khe nứt riêng, cùng một lý do, không cần kể thêm.

## 2. Hai nhóm sinh vật

| Nhóm | Là gì | Độ hiếm | Ra khi nào | Hình |
| --- | --- | --- | --- | --- |
| Thật | Loài có thật, tên thật, dáng thật | Thường tới Thần Thoại | Đúng map và nước; Thường tới Quý mọi lúc, Huyền Thoại và Thần Thoại theo luật Trời đổi như nhóm khe nứt | Như ngoài đời, không phụ kiện hài (`AGENTS.md` mục 6) |
| Sinh vật khe nứt | Sinh vật bị nước xấu làm biến dạng hoặc đổi tính khí; bậc cao gắn tích và truyền thuyết Việt | Thường tới Thần Thoại | Thường, Khá, Hiếm, Quý mọi lúc; Huyền Thoại, Thần Thoại chủ yếu Nước xoáy theo luật hiện có | Mắt to, biểu cảm hài ở bậc thấp; nét huyền ảo và tích Việt ở bậc cao |

- Chốt 2026-10-05: cả hai nhóm đều có đủ sáu bậc, không suy nhóm từ độ hiếm.
- Mỗi map đang mở có 14 loài thật (4 Thường, 3 Khá, 3 Hiếm, 2 Quý, 1 Huyền Thoại, 1 Thần Thoại) và 9 con khe nứt (2 Thường, 2 Khá, 2 Hiếm, 1 Quý, 1 Huyền Thoại, 1 Thần Thoại).
- 13 con Tếu chuyển thành `nhom: "khe-nut"` bậc Thường tới Hiếm, dùng lại ảnh và sửa câu chuyện; con ở map đang gác chuyển tới map đang mở.
- Cá Ông ở map biển sau này được câu để chụp ảnh rồi thả, không bán và không vào giỏ; biển hiện chỉ thiết kế, chưa vẽ khi chưa duyệt map.
- Rác không thuộc nhóm sinh vật; đợt mở rộng thêm 25 món Việt quen thuộc, hình không có thương hiệu thật.
- Bảng đầy đủ loài mới, loài đổi, lý do, rác, tỉ lệ và thiết kế biển ở `sinh-vat-mo-rong.md`, thay các ô trái chốt mới trong bảng lịch sử mục 8.
- Dữ liệu dùng `nhom` (`that`, `khe-nut`), `troiDoi` (`"chi"`, `{"gap": N}`, tuỳ chọn `"kieu": [...]`) và `kyVat` cho con có kỷ vật; không tự cấp kỷ vật cho mọi con bậc thấp.

## 3. Sinh vật khe nứt

### 3.1 Danh sách

| id | Tên | Độ hiếm | Map, nước | Ra khi nào | Kỷ vật |
| --- | --- | --- | --- | --- | --- |
| `bach-tuoc-con` (id cũ `kraken-con`) | Bạch Tuộc Con Nhà Hà Bá | Quý | Phố Cầu Son, `song-sau` (dời từ Bờ Sông) | Mọi lúc, Trời đổi gấp 3 | Núm Ti Hà Bá |
| `rua-da-son-tinh` (mới) | Rùa Đá Sơn Tinh | Quý | Đồi Thông, `ho-thong`, `suoi` | Mọi lúc, Trời đổi gấp 3 | Mảnh Mai Đá |
| `oc-gao-than` (mới) | Ốc Gạo Thần | Quý | Bến Cây Gạo, `ruong`, `muong` | Mọi lúc, Trời đổi gấp 3 | Hạt Gạo Thần |
| `ca-bong-cua-tam` | Cá Bống Của Tấm | Huyền Thoại | Bến Cây Gạo, giếng nhà Ông Ba (dời từ Ao Làng) | Gọi bằng câu chat (mục 3.2); lúc Trời đổi gọi dễ ra hơn | Vảy Bống Vàng |
| `ca-chep-hoa-rong` | Cá Chép Hóa Rồng | Huyền Thoại | Phố Cầu Son, `quanh-dao` | Chỉ lúc Trời đổi | Vảy Rồng Chép |
| `than-thac-bac` | Thần Thác Bạc | Huyền Thoại | Đồi Thông, `vuc-thac` | Cá hồi vượt thác (như nay) hoặc lúc Trời đổi | Bọt Thác Bạc |
| `thuong-luong-con` | Thuồng Luồng Con | Thần Thoại | Bến Cây Gạo, `sau` (dời từ Bờ Sông) | Chỉ lúc Nước xoáy hoặc Giông | Râu Thuồng Luồng |

- Dời 3 con (Bạch Tuộc Con, Cá Bống Của Tấm, Thuồng Luồng Con) vì Ao Làng, Bờ Sông đang gác nên hiện không câu được; khi hai map đó làm lại thì không dời ngược.
- Sau dời và thêm 2 con mới, mỗi map đủ luật mục 2: Bến Cây Gạo có Quý, Huyền Thoại, Thần Thoại; Phố có Quý, Huyền Thoại; Đồi Thông có Quý, Huyền Thoại.
- Dời và thêm loài làm Sổ cá Bến Cây Gạo từ 11 lên 14 loài, Phố từ 21 lên 22, Đồi Thông từ 10 lên 11 (mốc `thuongSoCa` "het" tự theo); danh hiệu "mở hết loài của map" (Trùm Bến Cây Gạo, Chúa Hồ Son) nên bỏ qua nhóm khe nứt để người mới không phải câu Thần Thoại mới có danh hiệu.

### 3.2 Cá Bống Của Tấm: gọi bằng câu

- Đứng trong 40 ô quanh giếng nhà Ông Ba, gõ chat (hoặc câu nói nhanh mới) "bống bống bang bang" thì mở 60 giây câu giếng riêng của người đó (nước mới `gieng`, ngoài lúc đó vẫn là `camCau`).
- Nước giếng sủi bọt pixel, chữ bay "Bống ơi!"; không đổi trời cả map.
- Mỗi người gọi một lần mỗi 10 phút; lúc Trời đổi tỉ lệ bống ngoi lên gấp đôi.

### 3.3 Con mới: Rùa Đá Sơn Tinh

- Dữ liệu đề xuất: `hiem: "quy"`, `map: "doi-thong-thac-bac"`, `nuoc: ["ho-thong", "suoi"]`, `cm: [30, 70]`, `gia: 1500` (ngang Cá Tầm), `keo` như Cá Tầm (kéo nặng, ít giãy), `noi: "Đồi Thông Thác Bạc"`.
- Hành vi: "Rụt vào mai nằm lì như tảng đá, kéo nặng trịch, lâu lâu thò đầu ra giật một cú."
- Meme: "Hồi Sơn Tinh dời núi chặn nước, nó ngủ quên trên một tảng đá; tỉnh dậy mai đã thành đá, rêu mọc xanh lè."
- Hình: rùa mai đá xám chia mảng như đá chồng, phủ rêu xanh, một cây dương xỉ nhỏ mọc trên mai, mắt to hiền, chân như đá cuội; vẽ theo sheet chuẩn `sinh-vat/nguon/sheet-ca-rac.webp` (nhìn ngang, đầu quay phải, viền nâu đậm dày), có bản thẻ, bản cảnh, bản GUI x1 như mọi con.

### 3.4 Con mới: Ốc Gạo Thần

- Dữ liệu đề xuất: `hiem: "quy"`, `map: "ben-ong-ba"`, `nuoc: ["ruong", "muong"]`, `cm: [6, 14]`, `gia: 1200` (ngang Cua Càng Máy Xúc), `keo` bậc Quý nhưng ít giãy, nặng như ốc (gần Ốc Bươu Vàng, độ bền gấp đôi), `noi: "Bến Cây Gạo"`.
- Hành vi: "Bám lưỡi nằm im, kéo nặng trịch, gần lên bờ thì nhả hạt gạo ra dụ cá khác giành mồi."
- Meme: "Hồi cô Tấm cho bống ăn, nó lượm hạt gạo rơi giữ tới giờ. Ai câu được thì cả năm khỏi lo đói."
- Hình: con ốc to vỏ trắng ngà xoắn có vân vàng nhạt như hạt gạo, ngậm một hạt gạo trắng to bằng nửa thân sáng ngọc, mắt to hiền; vẽ theo sheet chuẩn (nhìn ngang, đầu quay phải, viền nâu đậm dày), có bản thẻ, bản cảnh, bản GUI x1.
- Tên chơi chữ "gạo" (hạt gạo, cây gạo) hợp tên map mới.

## 4. Trời đổi (tính năng mới)

### 4.1 Game đang có gì

- Giờ chung theo máy chủ (`suKien.bayGio`), con nước 30 phút ở sông Bến Cây Gạo và Phố, sự kiện theo map (Đò cập bến, Thi câu Hồ Son, Cá hồi vượt thác), lịch lễ.
- Không có ngày đêm, mưa, sương: cảnh luôn ban ngày, trời quang.
- `su-kien.js` mỗi map chỉ một sự kiện (`suKienMap` dùng `find`), nên Trời đổi là module riêng.

### 4.2 Lịch

- Module mới `game/troi-doi.js` theo mẫu `con-nuoc.js`: tính từ giờ chung, mọi máy ra cùng kết quả, không gửi gì qua mạng; dữ liệu `troiDoi` mới trong `choi-chung/du-lieu.json`.
- Chia ngày thành ô 15 phút; mỗi ô, mỗi map gieo một lần (hàm băm của map và mốc giờ) xem có Trời đổi không và kiểu gì.
- Khung giờ dễ trời đổi (giờ Việt Nam): sáng sớm 5-7 giờ, chiều tà 17-19 giờ, tối 20-23 giờ; trong khung mỗi ô 35% có Trời đổi, ngoài khung 8% (giờ nào chơi cũng có lúc gặp, nhưng canh khung giờ thì gặp nhiều hơn).
- Mỗi lần dài 3-5 phút, báo trước 60 giây; không chồng lên sự kiện lớn của map (Thi câu Hồ Son, Cá hồi vượt thác), trùng thì bỏ ô đó.
- Đổi map giữa chừng thì thấy đúng trạng thái trời của map mới.
- Ép để thử: `?troiDoi=<kiểu>:<giây>`.

### 4.3 Các kiểu

| Kiểu | Hình | Tác dụng (nhân vào tỉ lệ bậc hiện có) | Map | Tỉ lệ trong các lần trời đổi |
| --- | --- | --- | --- | --- |
| Trời sầm | Lớp phủ màu chàm `#1E2A4A` alpha 0 lên 0,25 trên cảnh pixel, không phủ GUI | Huyền Thoại gấp 3; con khe nứt Quý gấp 3 | Mọi map | 35% |
| Mưa rào | Hạt mưa pixel 1x3 ô rơi chéo, gợn mưa 1 ô trên mặt nước, trời sầm nhẹ 0,15; người câu giả đội nón, NPC trú dưới mái | Cá cắn nhanh 1,3 lần; Huyền Thoại gấp 2; con khe nứt Quý gấp 3 | Mọi map | 30% |
| Nước xoáy | Một vòng xoáy gạch trắng quay ở một chỗ nước câu được chọn ngẫu nhiên mỗi lần (không cố định, không gọi là khe), mặt nước quanh đó ánh ngọc pixel | Trong vòng xoáy: Thần Thoại có thể ra, Huyền Thoại gấp 4; ngoài vòng như Trời sầm | Map có sông, hồ | 20% |
| Sương | 3-4 dải sương pixel trắng ngà trôi ngang | Huyền Thoại gấp 3 | Đồi Thông (thay Mưa rào một nửa số lần) | 10% ở đồi |
| Giông | Sầm 0,3, mưa nặng, chớp trắng 2 khung (alpha cứng) mỗi 20-40 giây, nước xoáy | Thần Thoại gấp 2 ở mọi chỗ nước của map, Huyền Thoại gấp 4 | Mọi map | 5% |

- Bản beta (2026-10-05) chỉ bật Nước xoáy: `tiLe` của Trời sầm, Mưa rào, Giông về 0, `theoMap` rỗng, Sương vốn 0 (`choi-chung/du-lieu.json`); code 4 kiểu kia giữ nguyên, để sau, `?troiDoi=<kiểu>:<giây>` vẫn ép được để thử.
  Bật lại: trả `tiLe` về 35, 30, 5 và `theoMap` `{"doi-thong-thac-bac": {"mua": 20, "suong": 10}}`, sửa lại câu Ông Ba bước 5, việc `kn-troi-doi`, câu cụ Tám (`npc/du-lieu.json`).
- Màu ánh ngọc dùng 4 màu xanh ngọc đã nối thêm cho Đồi Thông (`#86E3D8`, `#3FCDC4`, `#22AEB0`, `#138A93`, `map/README.md`).
- Mọi hình theo luật pixel: lưới ô, alpha cứng, không blur, không glow, không gradient; lớp phủ là một hình chữ nhật màu đặc có alpha, mưa và sương là vật pixel lặp, chỉ vẽ trong khung nhìn.
- Âm thanh WebAudio (`am-thanh.js`): sầm thì nhạc nền chuyển giọng ngũ cung trầm; mưa thì tiếng ồn hồng lọc thành tiếng mưa và nước nhỏ giọt; xoáy thì tiếng nước cuộn thấp; giông thêm sấm xa.
- Con nước vẫn chạy song song; Thuồng Luồng Con lúc Nước xoáy trùng nước lớn thì gấp đôi nữa.

### 4.4 Báo trước và kết thúc

1. Loa phường 60 giây trước: Trời sầm "Alo alo! Trời sầm sì kìa bà con, dưới sông coi bộ có động!"; Mưa rào "Mưa tới rồi, ai có nón đội vô, cá mê mưa lắm nha!"; Nước xoáy "Nước xoáy kìa! Ra mép nước coi thử có con gì lạ!"; Giông "Giông tới! Bà con câu cẩn thận, nghe nói giông là có con lớn lên!".
2. Chip trên trái "<kiểu> · m:ss" (icon pixel mới: mây sầm, mưa, xoáy, sương, sét), cùng hàng chip sự kiện, con nước.
3. 20 giây đầu chuyển dần (lớp phủ, mưa thưa tới dày).
4. Hết: trời sáng lại 3 giây, loa "Trời quang rồi, ai gặp con lạ thì đem Ông Ba coi nha!".

### 4.5 Lúc sinh vật khe nứt cắn, kéo, lên bờ

- Cắn: phao đổi sang phao ngọc (vẽ mịn như phao hiện tại), vòng gợn ngọc pixel quanh phao, tiếng chuông một nhịp; thước lực viền ngọc.
- Lên bờ: chớp trắng 2 khung, nhân vật giơ con lên như cá thường, sao pixel cạnh cứng nổ 3 giây; người chơi khác cùng map thấy cột ngọc pixel ở chỗ đó 3 giây (gửi kèm sự kiện "câu được" đã có).
- Màn kết quả biến thể: ruy băng 9 mảnh mới màu ngọc và vàng kim `#F0C254` "SINH VẬT KHE NỨT!", dòng "<tên> · <bậc>", meme của con; dòng "Bán sẽ được thêm 1 <kỷ vật>".
- Loa phường đọc ngay; Huyền Thoại trở lên vẫn đi loa toàn xóm như hiện nay (`loa-xom.js`).

## 5. Bán và kỷ vật

### 5.1 Bán

- Sinh vật khe nứt bán ở mọi chỗ thu mua như cá thường, giá theo `gia` và cỡ (70% tới 130%) như luật hiện có; càng hiếm càng nhiều xu.
- Bán một con thì được thêm kỷ vật của con đó: Quý 1, Huyền Thoại 2, Thần Thoại 3; ghi ở dòng thưởng của màn bán.
- Thả vào bể cá vẫn được (khoe), nhưng không có kỷ vật; bán từ bể ra thì vẫn được kỷ vật.
- Kỷ vật nằm trong túi vật liệu (`vatLieu` của `vat-pham/du-lieu.json`, cạnh Vảy cá), có icon pixel riêng.

### 5.2 Dùng kỷ vật

| Dùng | Ở đâu | Cần | Ghi chú |
| --- | --- | --- | --- |
| Nâng cần quá bậc 5 ("Nâng ngọc", bậc 6 và 7) | Màn Cần câu | Xu, vảy cá như nay, cộng kỷ vật bất kỳ: bậc 6 cần 2 kỷ vật Quý, bậc 7 cần 1 kỷ vật Huyền Thoại | Mọi cần đều nâng ngọc được; thanh chỉ số kéo dài thêm 2 nấc |
| Skin cần và phao mang dáng con đó (ví dụ cần Thuồng Luồng, phao Bống Vàng, phao Mai Đá) | Anh Tuấn, tiệm đồ câu Phố Cầu Son, thẻ mới "Đồ khe nứt" | 3 kỷ vật của đúng con đó và xu | Skin có hiệu ứng nhỏ như skin hiện có |
| Đồ trang trí nhà (tượng gỗ hay tranh con đó) | Cô Út, Phố Cầu Son, thẻ Nội thất | 2 kỷ vật của đúng con đó và xu | Gắn với nhà riêng đang có |
| Cần Khương Tử Nha | Ông Ba, Bến Cây Gạo | Mỗi loại kỷ vật đang có trong game 1 cái (hiện 7) | Hiện chợ ghi "rơi từ chúa vùng"; thay bằng nguồn này, mỗi map mới thêm loại kỷ vật mới vào bộ cần đổi nên không bao giờ đổi xong sớm |

- Làm hết trong phase 2 (người dùng chốt).
- Mỗi con khe nứt có một bộ đồ đổi bằng kỷ vật của nó:

| Con | Kỷ vật | Skin cần | Phao | Đồ nhà |
| --- | --- | --- | --- | --- |
| Ốc Gạo Thần | Hạt Gạo Thần | Cần Bông Lúa (cán tre vàng, ngọn bông lúa) | Phao Hạt Gạo | Hũ gạo sành có con ốc bò trên nắp |
| Bạch Tuộc Con Nhà Hà Bá | Núm Ti Hà Bá | Cần Xúc Tu (cán tím quấn xúc tu) | Phao Núm Ti | Bể kính nhỏ có bạch tuộc ngậm ti |
| Rùa Đá Sơn Tinh | Mảnh Mai Đá | Cần Đá Rêu (cán đá xám phủ rêu) | Phao Mai Đá | Chậu non bộ có rùa đá |
| Cá Bống Của Tấm | Vảy Bống Vàng | Cần Tấm Cám (cán tre buộc khăn mỏ quạ) | Phao Bống Vàng | Giếng mini có bống ngoi lên |
| Cá Chép Hóa Rồng | Vảy Rồng Chép | Cần Vượt Vũ Môn (cán đỏ, ngọn đầu rồng) | Phao Ngọc Rồng | Tranh Đông Hồ cá chép vượt Vũ Môn |
| Thần Thác Bạc | Bọt Thác Bạc | Cần Thác Bạc (cán trắng bạc, ngọn bọt sóng) | Phao Bọt Thác | Thác nước non bộ chảy được |
| Thuồng Luồng Con | Râu Thuồng Luồng | Cần Thuồng Luồng (cán xanh ngọc cuộn vảy) | Phao Râu Rồng | Tượng gỗ thuồng luồng cuộn |

- Phao là món mới: game hiện chỉ có một phao; thêm ô "Phao" trong màn Cần câu, phao chỉ đổi hình (vẽ mịn như phao hiện tại), không đổi chỉ số.
- Skin cần có hiệu ứng nhỏ như skin hiện có (`skin` của `vat-pham/du-lieu.json`), mỗi skin một hiệu ứng nhẹ liên quan con đó (ví dụ Cần Bông Lúa: rác ít hơn 5%).
- Đồ nhà vào `noiThat[]` (nhóm `trang-tri`), cấp nhà 1, chỉ đổi được bằng kỷ vật, không mua bằng xu.
- Cần Khương Tử Nha: bộ đổi hiện là 7 kỷ vật (mỗi loại một); map mới mở thì thêm kỷ vật của map đó vào bộ đổi cho người chưa đổi.

## 6. Màn mở đầu và hướng dẫn

### 6.1 Khi nào chạy

- Chạy một lần ngay sau "Vào xóm câu" của nhân vật mới, khi đang ở Bến Cây Gạo và bước người mới là `nm-chao` (`S.nguoiMoi.buoc` 0, chưa có khoá `S.moDau`).
- Vào bằng link mời tới map khác thì không chạy ở đó; chạy khi lần đầu bấm nói chuyện với Ông Ba.
- Bản lưu đã qua `nm-chao`, hay có từ trước khi có chuỗi người mới: ghi `S.moDau = 'cu'`, không chạy; loa đọc một lần "Alo alo! Ông Ba có chuyện lạ dưới sông muốn kể, ghé quán nước nghe nha.".
- Hộp nói chuyện của Ông Ba luôn có nút "Nghe chuyện khe nứt" để xem lại (không thưởng).
- `S.moDau` (`'xong'`, `'bo-qua'`, `'cu'`) lưu trong bản lưu và lưu mây (gộp: có giá trị ở bên nào thì giữ).

### 6.2 Cách hiện

- Cảnh vẫn là map thật đang chạy: HUD ẩn, hai dải gỗ pixel trượt vào trên và dưới, nhân vật đứng yên.
- Hộp thoại dưới kiểu bảng gỗ cũ: chân dung Ông Ba ghép từ rig, ruy băng tên, chữ chạy khoảng 30 ký tự mỗi giây.
- "Tiếp" (chạm hộp, Space, Enter): lần một hiện hết chữ, lần hai sang câu; "Bỏ qua" (Esc) luôn ở góc phải hộp.
- Camera trượt về đích tạm theo ô nguyên (cần thêm đích camera tạm vào `canh.js`, hiện camera luôn bám nhân vật), không zoom.
- Bước 2 hiện một ô tranh pixel nhỏ trong khung gỗ (rác trôi, ghe hút cát, ống nước thải, đáy nước nứt), không thêm vật vào map.
- Bước 5 cho xem trước Trời đổi bằng chính hiệu ứng thật (sầm, mưa lắc rắc, xoáy) trong 4 giây rồi tắt.
- Điện thoại: hộp cao tối đa 30% màn, chữ không dưới 13 px CSS, trong vùng an toàn; cầm dọc thì màn xoay ngang che như hiện nay, xoay lại tiếp đúng câu.
- Trong lúc xem: loa phường, NPC động, người câu giả tới gần đều tạm dừng với người này; người chơi khác thấy nhân vật đứng yên.

### 6.3 Kịch bản (Ông Ba xưng "Ông", gọi "con")

| Bước | Cảnh | Lời Ông Ba | Nút |
| --- | --- | --- | --- |
| 0 | Màn xe buýt sáng dần, dải gỗ trượt vào; Ông Ba ở quán quay sang, có "!" trên đầu, đi 3 bước lại gần | (không lời, khoảng 1,5 giây) | - |
| 1 | Hai người trước quán, cây gạo phía sau | "Ê, người mới về xóm hả con? Ông là Ông Ba, câu ở bến này từ hồi còn để chỏm." | Tiếp, Bỏ qua |
| 2 | Ô tranh pixel: rác trôi, ghe hút cát, ống nước thải | "Mấy năm nay người ta xả rác, hút cát, chích điện cá đủ trò, sông nước bị hành dữ lắm." | Tiếp, Bỏ qua |
| 3 | Camera xuống mặt sông, một ánh ngọc loé dưới nước rồi tắt | "Hành riết, đáy nước nứt ra mấy khe. Ở đâu, từ hồi nào thì không ai chắc." | Tiếp, Bỏ qua |
| 4 | Bóng lớn lướt qua dưới nước | "Từ đó thỉnh thoảng có con kỳ lạ trồi lên: bống của cô Tấm, thuồng luồng con, cá chép đang hoá rồng..." | Tiếp, Bỏ qua |
| 5 | Xem trước Trời đổi 4 giây: sầm, mưa lắc rắc, xoáy | "Hễ trời đổi bất thường, sầm tối, mưa rào, nước xoáy, là mấy con đó hay lên nhất. Loa phường la làng là biết." | Tiếp, Bỏ qua |
| 6 | Trời sáng lại, camera về hai người | "Ông bà nói dưới đó là Thuỷ Cung, thiệt hay không Ông cũng chịu. Con câu được thì đem Ông, Ông trả giá cao." | "Dạ!", Bỏ qua |
| 7 | Hiện quà Cần Tre, 20 giun (chữ bay như thưởng hiện tại); dải gỗ rút, HUD hiện, mũi tên chỉ bến đá | "Nè, cây Cần Tre với 20 con giun. Ra bến đá câu thử 3 con cá hiền trước, được thì đem lại Ông." | Cảm ơn Ông |

- Tổng khoảng 150 chữ, khoảng 60 giây đọc với chữ chạy, cộng 8-10 giây cảnh.
- "Bỏ qua" ở bước nào cũng vậy: đóng màn, vẫn nhận Cần Tre và 20 giun, xong `nm-chao`, bảng tin ghi "Ông Ba: Đáy sông nứt khe rồi, thỉnh thoảng có con lạ trồi lên. Trời đổi thì canh nha!"; `S.moDau = 'bo-qua'`.
- Bước 7 là lời `nm-chao` hiện tại viết lại, nên `nm-chao` không còn hộp nói chuyện riêng.

### 6.4 Nối với chuỗi người mới `nm-*`

Giữ đúng thứ tự 5 bước hiện có (chào, câu 3 con, bán, mua mồi, sổ cá); chỉ đổi lời, thưởng giữ nguyên.

| id | Đổi gì | Lời mới đề xuất |
| --- | --- | --- |
| `nm-chao` | Xong bằng màn mở đầu (bước 7 hoặc Bỏ qua); `moTa` mới | moTa: "Ra quán nước nghe Ông Ba kể chuyện, Ông có quà cho người mới." |
| `nm-cau` | Sửa `xong` | "Giỏi lắm! Toàn cá hiền. Bữa nào trời đổi thì canh mấy con lạ nghe. Đem cá lại quán, Ông mua cho." |
| `nm-ban` | Sửa `xong` | "Có tiền rồi đó. Con lạ dưới khe lên mà bán thì còn được thêm kỷ vật, để dành nâng cần. Sắm thêm mồi đi, hết mồi là chỉ câu được rác với cá Thường thôi." |
| `nm-moi` | Giữ | (giữ lời hiện có) |
| `nm-so-ca` | Sửa `xong` | "Sổ có cá thường với sinh vật khe nứt, con lạ có khung riêng. Mỗi ngày xóm có 3 việc nhỏ, bấm <b>Việc</b> coi." |

Chuỗi phụ "Chuyện khe nứt" (`loai: "kheNut"`), mở sau `nm-so-ca`, chạy song song việc ngày, không chặn gì:

| id | Việc | Thưởng đề xuất |
| --- | --- | --- |
| `kn-troi-doi` | Câu 1 con cá lúc Trời đổi | 3 tép |
| `kn-khe` | Câu 1 sinh vật khe nứt bất kỳ (Bạch Tuộc Con, Rùa Đá Sơn Tinh bậc Quý cũng được) | 1 bánh mì nhúng sữa, Ông Ba kể về kỷ vật |
| `kn-ky-vat` | Dùng kỷ vật lần đầu (Nâng ngọc hay đổi đồ) | 100 xu |

- Việc ngày thêm vào kho của các NPC: "Câu 3 con lúc Trời đổi", "Bán 1 sinh vật khe nứt".
- Cần điều kiện mới trong `nhiem-vu.js`: `cauDuoc` kèm `troiDoi` và `nhom`, `su: "dungKyVat"`.

### 6.5 Đổi tên map: Bến Ông Ba thành Bến Cây Gạo

- Lý do: tên map trùng tên NPC; cây gạo hoa đỏ là cảnh biểu tượng của map (`map/phac-thao/ben-ong-ba.md`); Ông Ba vẫn là NPC đứng quán nước ở đó.
- Chỉ đổi tên hiện (người dùng chốt): id `ben-ong-ba`, thư mục `map/ben-ong-ba/`, khoá trong bản lưu (`S.map`, `soCaNhan`, `thuongSoCa`) và bảng máy chủ giữ nguyên, nên bản lưu không phải chuyển.
- Đổi chữ ở mọi chỗ người chơi thấy: `ten` trong `map/ben-ong-ba/ben-ong-ba.json`, thẻ Bản đồ (`VUNG` của `gui-man.js`), màn xe buýt "Đang tới...", loa và tin cố định, lời NPC, `noi` của 11 loài trong `sinh-vat/du-lieu.json`, chữ trong `vat-pham/du-lieu.json`, thẻ share, `index.html`; danh hiệu "Trùm Ao Ông Ba" đổi thành "Trùm Bến Cây Gạo" (giữ id danh hiệu).
- Tài liệu (`game/README.md`, `map/README.md`, `thiet-ke-game.md`, README các phần) đổi theo; báo cáo lịch sử trong `tai-lieu/danh-gia/` giữ nguyên vì là ghi chép cũ.
- Hiện có khoảng 180 chỗ chữ "Bến Ông Ba" trong khoảng 30 file; trong code chỉ khoảng 25 chỗ (`choi.js`, `nha.js`, `canh.js`, `du-lieu.js`), còn lại là dữ liệu và tài liệu.
- Kiểm cả chữ vẽ sẵn trong ảnh (bảng chỉ đường, thẻ share mẫu): bảng chỉ đường không có chữ trong ảnh (`thiet-ke-game.md` mục 2.2) nên chỉ đổi chữ GUI.

## 7. Việc code phase 2 và ước lượng

Ước theo ngày làm của một agent, gồm cả kiểm tra trình duyệt theo `AGENTS.md` mục 10.

| # | Việc | File chính | Ước |
| --- | --- | --- | --- |
| 1 | Dữ liệu sinh vật: `nhom`, `troiDoi`, `kyVat`; đổi tên, đổi id `kraken-con` thành `bach-tuoc-con` (chuyển bản lưu một lần), meme; dời 3 con; dữ liệu Rùa Đá Sơn Tinh, Ốc Gạo Thần; README | `sinh-vat/du-lieu.json`, `sinh-vat/README.md`, `gui-man.js` `napS` | 0,5 ngày |
| 2 | Trời đổi: lịch theo giờ chung, khung giờ, kiểu, chip, loa, hệ số lên cá, chỗ xoáy ngẫu nhiên, ép thử bằng URL | `game/troi-doi.js` (mới), `choi.js` `chonCa`, `cau-ca.js`, `choi-chung/du-lieu.json` | 1,5 ngày |
| 3 | Hiệu ứng: lớp sầm, mưa và gợn mưa pixel, xoáy, ánh ngọc, sương, chớp, âm thanh; người câu giả đội nón, NPC trú mưa; đo FPS điện thoại | `canh.js` (lớp phủ, móc `themVeNuoc`), `am-thanh.js`, `choi.js` | 2 ngày |
| 4 | Màn mở đầu: dải gỗ, hộp thoại chân dung, ô tranh, chữ chạy, đích camera tạm, xem trước Trời đổi, bỏ qua, `S.moDau`, gộp lưu mây, nút nghe lại | `game/mo-dau.js` (mới), `canh.js`, `gui-man.js`, `luu-may.js`, `npc/du-lieu.json` | 2 ngày |
| 5 | Màn ăn mừng sinh vật khe nứt, phao ngọc, cột ngọc cho người khác thấy | `gui-man.js`, `cau-ca.js`, `choi-chung.js` | 1 ngày |
| 6 | Kỷ vật: 7 vật liệu mới, bán kèm kỷ vật, Nâng ngọc bậc 6-7, thẻ "Đồ khe nứt" ở anh Tuấn, ô Phao trong màn Cần câu, đồ nhà đổi bằng kỷ vật ở cô Út, Cần Khương Tử Nha ở Ông Ba | `vat-pham/du-lieu.json`, `gui-man.js`, `can-cau.js`, `nha-gui.js` | 2 ngày |
| 7 | GUI pixel mới: ruy băng ngọc, 5 icon Trời đổi, 7 icon kỷ vật, ô tranh mở đầu | `gui/cong-cu/`, `gui/anh/` | 1 ngày |
| 8 | Rùa Đá Sơn Tinh, Ốc Gạo Thần: sheet AI, ảnh thẻ, ảnh cảnh, GUI x1, `rig.json` `ca` | `sinh-vat/`, `nhan-vat/anh/rig.json` | 1 ngày |
| 8b | Đồ khe nứt: 7 skin cần, 7 phao (vẽ mịn như cần, phao hiện có), 7 đồ nhà (pixel như nội thất hiện có) | `vat-pham/`, `nhan-vat/` (ảnh cần) | 2 ngày |
| 8c | Đổi tên hiện Bến Ông Ba thành Bến Cây Gạo (mục 6.5) | dữ liệu, `gui-man.js`, `choi.js`, tài liệu | 0,5 ngày |
| 9 | Cá Bống gọi bằng chat, nước `gieng` Bến Cây Gạo | `choi-chung.js`, script dựng Bến Cây Gạo | 0,5 ngày |
| 10 | Lời `nm-*`, chuỗi "Chuyện khe nứt", việc ngày mới; Sổ cá: khung ngọc, chip nhóm; danh hiệu mở hết map bỏ qua nhóm khe nứt | `npc/du-lieu.json`, `nhiem-vu.js`, `gui-man.js`, `vat-pham/du-lieu.json` | 1 ngày |
| 11 | Kiểm tra E2E 3 cỡ màn, người mới và người cũ, nhiều người cùng map thấy cùng Trời đổi, ảnh duyệt, README | | 1 ngày |

- Tổng khoảng 16 ngày; chia 3 nhánh song song: (a) dữ liệu, đổi tên map, Trời đổi, kỷ vật, nhiệm vụ (1, 8c, 2, 6, 10), (b) màn mở đầu, ăn mừng, GUI (4, 5, 7), (c) hiệu ứng, 2 con mới, đồ khe nứt, Cá Bống (3, 8, 8b, 9); việc 11 làm cuối.
- Đổi tên map (8c) nên làm đầu tiên để các nhánh khác viết chữ mới ngay.
- Rủi ro: lớp phủ, mưa trên canvas độ phân giải thiết bị tốn thêm lượt vẽ trên điện thoại (phải đo, giới hạn số hạt mưa); dời loài đổi số Sổ cá và mốc `thuongSoCa`; hệ số Huyền Thoại, Thần Thoại phải đo lại kinh tế để con khe nứt vẫn hiếm.

## 8. Bảng sinh vật (71 con hiện có và 2 con mới)

Đếm: Khe nứt 7 (Quý 3, Huyền Thoại 3, Thần Thoại 1, gồm 2 con mới), Thật 33 (Thường 14, Khá 11, Hiếm 5, Quý 3), Tạm gác (Tếu) 13, rác 20 (15 rác thường, 5 rác lễ).
"Giữ" là giữ nguyên tên và meme; cột `noi` của loài ở Bến Cây Gạo đổi chữ theo tên map mới; con Ao Làng, Bờ Sông (trừ 3 con dời) hiện chưa câu được vì hai map đang gác (`game/README.md` mục 3).

| id | Tên hiện tại | Độ hiếm | Nhóm | Xuất hiện ở đâu, khi nào | Tên, meme | Kỷ vật (khe nứt) |
| --- | --- | --- | --- | --- | --- | --- |
| `ca-chep-hoa-rong` | Cá Chép Hóa Rồng | Huyền Thoại | Khe nứt | Phố Cầu Son, quanh đảo tháp (`quanh-dao`): chỉ trong lúc trời đổi | Giữ tên, sửa meme: "Đang vượt Vũ Môn thì lọt khe nứt, trồi lên Hồ Son, nửa cá nửa rồng đang hỏi đường về." | Vảy Rồng Chép |
| `than-thac-bac` | Thần Thác Bạc | Huyền Thoại | Khe nứt | Đồi Thông, vực thác: Cá hồi vượt thác (như hiện nay) hoặc lúc trời đổi ở đồi | Giữ tên, giữ meme | Bọt Thác Bạc |
| `ca-bong-cua-tam` | Cá Bống Của Tấm | Huyền Thoại | Khe nứt | Dời về giếng nhà Ông Ba, Bến Cây Gạo (thêm nước `gieng`): ngoi lên 60 giây sau khi gõ chat 'bống bống bang bang' cạnh giếng, lúc trời đổi ra nhiều hơn | Giữ tên, sửa meme: "Bống của cô Tấm, trốn Cám mấy trăm năm dưới đáy nước, gặp khe nứt mới ngoi lên. Gõ 'bống bống bang bang' cạnh giếng là nó chào." | Vảy Bống Vàng |
| `kraken-con` | Kraken Con Chưa Cai Sữa | Quý | Khe nứt | Dời về Phố Cầu Son, sông sâu (`song-sau`): mọi lúc, lúc trời đổi ra nhiều hơn | Đổi tên "Bạch Tuộc Con Nhà Hà Bá", đổi id `bach-tuoc-con` (chuyển bản lưu một lần), giữ ảnh, meme: "Lạc mẹ trôi lên qua khe nứt, còn ngậm ti mà hút sạch mồi trong thùng. Câu hoài là mẹ nó lên đòi con." | Núm Ti Hà Bá |
| `thuong-luong-con` | Thuồng Luồng Con | Thần Thoại | Khe nứt | Dời về Bến Cây Gạo, nước sông sâu (`sau`): chỉ trong Nước xoáy hoặc Giông | Giữ tên, sửa meme: "Đang ngủ dưới đáy sông thì bị khe nứt dội lên. Ông bà nó ngày xưa đòi người qua sông, nó giờ chỉ dám đòi mồi." | Râu Thuồng Luồng |
| `rua-da-son-tinh` (mới) | Rùa Đá Sơn Tinh | Quý | Khe nứt | Đồi Thông, hồ thông và suối (`ho-thong`, `suoi`): mọi lúc, lúc trời đổi ra nhiều hơn | Con mới (mục 3.3) | Mảnh Mai Đá |
| `oc-gao-than` (mới) | Ốc Gạo Thần | Quý | Khe nứt | Bến Cây Gạo, ruộng và mương (`ruong`, `muong`): mọi lúc, lúc trời đổi ra nhiều hơn | Con mới (mục 3.4) | Hạt Gạo Thần |
| `ca-bay-mau` | Cá Bảy Màu | Thường | Thật | Bến Cây Gạo: mương; mọi lúc | Giữ | - |
| `ca-lim-kim` | Cá Lìm Kìm | Thường | Thật | Bến Cây Gạo: sông, nước sâu; mọi lúc | Giữ | - |
| `ca-long-tong` | Cá Lòng Tong | Thường | Thật | Bến Cây Gạo: sông, mương; ra nhiều hơn khi Đò cập bến; mọi lúc | Giữ | - |
| `nong-noc` | Nòng Nọc Mập | Thường | Thật | Bến Cây Gạo: ruộng; mọi lúc | Giữ | - |
| `oc-buou-vang` | Ốc Bươu Vàng | Thường | Thật | Bến Cây Gạo: ruộng, mương; mọi lúc | Giữ | - |
| `ca-me-vinh` | Cá Mè Vinh | Khá | Thật | Bến Cây Gạo: sông, nước sâu; mọi lúc | Giữ | - |
| `ca-lau-kieng` | Cá Lau Kiếng | Thường | Thật | Phố Cầu Son: sông, sông sâu; mọi lúc | Giữ | - |
| `ca-sac-ran` | Cá Sặc Rằn | Thường | Thật | Phố Cầu Son: hồ, đài phun; mọi lúc | Giữ | - |
| `ca-chep` | Cá Chép | Khá | Thật | Phố Cầu Son: hồ; mọi lúc | Giữ | - |
| `ca-dieu-hong` | Cá Diêu Hồng | Khá | Thật | Phố Cầu Son: hồ; mọi lúc | Giữ | - |
| `ca-huong` | Cá Hường | Khá | Thật | Phố Cầu Son: quanh đảo tháp; mọi lúc | Giữ | - |
| `ca-lang` | Cá Lăng Đuôi Đỏ | Khá | Thật | Phố Cầu Son: sông sâu; mọi lúc | Giữ | - |
| `ca-tra` | Cá Tra | Khá | Thật | Phố Cầu Son: sông; mọi lúc | Giữ | - |
| `ca-vang-mat-loi` | Cá Vàng Mắt Lồi | Khá | Thật | Phố Cầu Son: đài phun; mọi lúc | Giữ, sửa meme: "Trốn khỏi bể kính nhà giàu, ra đài phun nước sống tự do." | - |
| `ca-ho` | Cá Hô Khổng Lồ | Quý | Thật | Phố Cầu Son: sông sâu; mọi lúc | Giữ | - |
| `ca-bong-suoi` | Cá Bống Suối | Thường | Thật | Đồi Thông: suối, vực thác; mọi lúc | Giữ | - |
| `ca-muong` | Cá Mương | Thường | Thật | Đồi Thông: suối, vực thác, hồ thông, bè cá; mọi lúc | Giữ | - |
| `cua-da` | Cua Đá | Thường | Thật | Đồi Thông: suối; mọi lúc | Giữ | - |
| `ca-tram-den` | Cá Trắm Đen | Khá | Thật | Đồi Thông: hồ thông, bè cá; mọi lúc | Giữ | - |
| `ca-chinh-hoa` | Cá Chình Hoa | Hiếm | Thật | Đồi Thông: hồ thông, bè cá; mọi lúc | Giữ | - |
| `ca-hoi-van` | Cá Hồi Vân | Hiếm | Thật | Đồi Thông: vực thác; ra nhiều hơn khi Cá hồi vượt thác; mọi lúc | Giữ | - |
| `ca-tam` | Cá Tầm | Quý | Thật | Đồi Thông: vực thác, bè cá; mọi lúc | Giữ | - |
| `ca-ro-dong` | Cá Rô Đồng | Thường | Thật | Ao Làng (đang gác): mương, ao; mọi lúc | Giữ | - |
| `ba-ba` | Ba Ba | Hiếm | Thật | Ao Làng (đang gác); mọi lúc | Giữ | - |
| `ba-khia` | Ba Khía Muối | Thường | Thật | Bờ Sông (đang gác); mọi lúc | Giữ | - |
| `ca-linh` | Cá Linh | Thường | Thật | Bờ Sông (đang gác); mọi lúc | Giữ | - |
| `ca-loc` | Cá Lóc | Khá | Thật | Bờ Sông (đang gác); mọi lúc | Giữ | - |
| `ca-noc` | Cá Nóc Phồng | Khá | Thật | Bờ Sông (đang gác); mọi lúc | Giữ | - |
| `ca-that-lat` | Cá Thát Lát Cườm | Khá | Thật | Bờ Sông (đang gác); mọi lúc | Giữ | - |
| `ca-bong-tuong` | Cá Bống Tượng | Hiếm | Thật | Bờ Sông (đang gác); mọi lúc | Giữ | - |
| `ca-chach-lau` | Cá Chạch Lấu | Hiếm | Thật | Bờ Sông (đang gác); mọi lúc | Giữ | - |
| `ca-leo` | Cá Leo | Quý | Thật | Bờ Sông (đang gác); mọi lúc | Giữ | - |
| `ca-chep-do-tet` | Cá Chép Đỏ Tết | Thường | Thật | Mọi vùng nước trong ba ngày đầu Tết | Giữ | - |
| `ech-ca-si` | Ếch Ộp Ca Sĩ | Khá | Tạm gác | Bến Cây Gạo: ruộng; mọi lúc | Giữ nguyên, chưa xét (đợt Tếu tạm gác) | - |
| `ca-cuong` | Cà Cuống Cay Cú | Hiếm | Tạm gác | Bến Cây Gạo: ruộng; mọi lúc | Giữ nguyên, chưa xét (đợt Tếu tạm gác) | - |
| `ca-lia-thia` | Cá Lia Thia Võ Sĩ | Hiếm | Tạm gác | Bến Cây Gạo: ruộng, mương; mọi lúc | Giữ nguyên, chưa xét (đợt Tếu tạm gác) | - |
| `ca-tram-co` | Cá Trắm Cỏ Ăn Chay | Thường | Tạm gác | Phố Cầu Son: hồ, quanh đảo tháp; mọi lúc | Giữ nguyên, chưa xét (đợt Tếu tạm gác) | - |
| `ca-ro-phi-cong` | Cá Rô Phi Công | Hiếm | Tạm gác | Phố Cầu Son: hồ; mọi lúc | Giữ nguyên, chưa xét (đợt Tếu tạm gác) | - |
| `rua-tai-do` | Rùa Tai Đỏ Lì Lợm | Hiếm | Tạm gác | Phố Cầu Son: quanh đảo tháp; mọi lúc | Giữ nguyên, chưa xét (đợt Tếu tạm gác) | - |
| `ca-koi` | Cá Koi Đại Gia | Quý | Tạm gác | Phố Cầu Son: quanh đảo tháp; mọi lúc | Giữ nguyên, chưa xét (đợt Tếu tạm gác) | - |
| `ca-tre-trau` | Cá Trê Trâu | Hiếm | Tạm gác | Ao Làng (đang gác); mọi lúc | Giữ nguyên, chưa xét (đợt Tếu tạm gác) | - |
| `cua-cang-may-xuc` | Cua Càng Máy Xúc | Quý | Tạm gác | Ao Làng (đang gác); mọi lúc | Giữ nguyên, chưa xét (đợt Tếu tạm gác) | - |
| `ca-thoi-loi` | Cá Thòi Lòi Chạy Bộ | Thường | Tạm gác | Bờ Sông (đang gác); mọi lúc | Giữ nguyên, chưa xét (đợt Tếu tạm gác) | - |
| `con-luon-leo` | Con Lươn Lẹo | Hiếm | Tạm gác | Bờ Sông (đang gác): bãi bùn; mọi lúc | Giữ nguyên, chưa xét (đợt Tếu tạm gác) | - |
| `tom-cang-xanh` | Tôm Càng Xanh Lực Sĩ | Hiếm | Tạm gác | Bờ Sông (đang gác); mọi lúc | Giữ nguyên, chưa xét (đợt Tếu tạm gác) | - |
| `ca-sau-hoa-ca` | Cá Sấu Hoa Cà | Quý | Tạm gác | Bờ Sông (đang gác); mọi lúc | Giữ nguyên, chưa xét (đợt Tếu tạm gác) | - |
| `bich-tra-da` | Bịch Trà Đá | Rác | Rác | Bến Cây Gạo: sông, mương; mọi lúc | Giữ | - |
| `lon-mop` | Lon Móp | Rác | Rác | Bến Cây Gạo: sông, mương, ruộng, nước sâu; mọi lúc | Giữ | - |
| `banh-xe-dap` | Bánh Xe Đạp Cong | Rác | Rác | Phố Cầu Son: sông, sông sâu; mọi lúc | Giữ | - |
| `dep-to-ong` | Dép Tổ Ong Lẻ | Rác | Rác | Phố Cầu Son: hồ; mọi lúc | Giữ | - |
| `dien-thoai-vang` | Điện Thoại Cục Gạch Vàng | Rác | Rác | Phố Cầu Son: sông; mọi lúc | Sửa meme: "Ai làm rơi xuống sông, nước dội ngược lên trả. Nghe nói vẫn còn 2 vạch pin." | - |
| `dong-xu-uoc-nguyen` | Đồng Xu Ước Nguyện | Rác | Rác | Phố Cầu Son: đài phun; mọi lúc | Giữ | - |
| `heo-dat` | Heo Đất Mẻ Tai | Rác | Rác | Phố Cầu Son: hồ, quanh đảo tháp; mọi lúc | Giữ | - |
| `non-bao-hiem` | Nón Bảo Hiểm Nứt | Rác | Rác | Phố Cầu Son: sông; mọi lúc | Giữ | - |
| `ve-so-trat` | Vé Số Trật | Rác | Rác | Phố Cầu Son: đài phun; mọi lúc | Giữ | - |
| `binh-nuoc-quan-dung` | Bình Nước Quân Dụng Móp | Rác | Rác | Đồi Thông: suối, vực thác; mọi lúc | Giữ | - |
| `dep-tong-lac-trai` | Dép Tông Lạc Trại | Rác | Rác | Đồi Thông: hồ thông, bè cá; mọi lúc | Giữ | - |
| `cap-long` | Cặp Lồng Cơm Nhôm | Rác | Rác | Ao Làng (đang gác); mọi lúc | Giữ | - |
| `non-la-thung` | Nón Lá Thủng | Rác | Rác | Ao Làng (đang gác); mọi lúc | Giữ | - |
| `luc-binh` | Lục Bình Trôi | Rác | Rác | Bờ Sông (đang gác); mọi lúc | Giữ | - |
| `trai-dua` | Trái Dừa Trôi | Rác | Rác | Bờ Sông (đang gác); mọi lúc | Giữ | - |
| `banh-tro` | Bánh Tro Trôi Bờ | Rác | Rác | Mọi vùng nước vào Tết Đoan Ngọ | Giữ | - |
| `banh-trung-thu` | Bánh Trung Thu Lạc Trăng | Rác | Rác | Mọi vùng nước vào rằm tháng Tám | Giữ | - |
| `bao-li-xi` | Bao Lì Xì Ướt | Rác | Rác | Mọi vùng nước trong ba ngày đầu Tết | Giữ | - |
| `lich-nam-moi` | Lịch Đầu Năm Ướt | Rác | Rác | Mọi vùng nước ngày 1 tháng 1 | Giữ | - |
| `long-den-troi` | Đèn Sao Trôi Sông | Rác | Rác | Mọi vùng nước vào rằm tháng Tám | Giữ | - |

- Nòng Nọc Mập, Ốc Bươu Vàng, Ba Khía, Cá Nóc Phồng có mặt hoạt hình nhưng không phụ kiện, xếp Thật.

## 9. Ảnh phác (để duyệt, không phải asset game)

Ở `C:/Users/Administrator/AppData/Local/Temp/thuy-cung/`, sinh bằng GPT Image 2 với ảnh chuẩn làm tham chiếu.

- `khung-4.png` (ghe hút cát, đáy sông nứt sáng): còn dùng được làm mẫu cho ô tranh bước 2, cần thêm rác trôi và ống nước thải cho đúng ý "tác động xấu chung chung".
- `khung-6.png` (Cá Chép Hóa Rồng trồi lên ở Hồ Son, ruy băng "SINH VẬT KHE NỨT!"): còn dùng được làm mẫu màn ăn mừng; khe nứt dưới đáy hồ trong ảnh thay bằng vòng Nước xoáy.
- `khung-1.png` tới `khung-3.png`, `khung-5.png` thuộc các hướng cũ (cổng Thuỷ Cung, bản đồ khe và thanh sức khoẻ nước), không còn đúng.

## 10. Câu hỏi còn mở

Không còn; chờ người dùng duyệt bản này để làm phase 2.
