# Xóm Câu: luật bắt buộc cho người và AI làm game

File này là luật bắt buộc mỗi khi thêm hoặc sửa sinh vật, trang phục, NPC, map, GUI hay code của Xóm Câu.
Phong cách đã chốt: asset mới phải trông như do cùng một người vẽ với các ảnh chuẩn ở mục 2.
Nếu yêu cầu mới trái với luật ở đây thì hỏi lại người dùng trước khi làm.
Bản đồ repo (cái gì ở đâu, link chạy thử): `README.md`.
Cách làm việc bằng omp và Orca, trạng thái hiện tại và bước tiếp theo: `tai-lieu/quy-trinh-agent/`.

## 1. Thư mục

- Mỗi phần của game một thư mục ở gốc repo: `nhan-vat/`, `npc/`, `sinh-vat/`, `vat-pham/`, `map/`, `gui/`, `choi-chung/` (chơi nhiều người, `supabase/migrations/` là phần máy chủ của nó); code chạy ở `game/`, hàm Python dùng chung ở `cong-cu-chung/`, tài liệu chung ở `tai-lieu/`.
- Trong một phần, chia như nhau:
  - `anh/`: ảnh game nạp.
  - `nguon/`: ảnh gốc AI và nguồn để dựng lại.
  - `cong-cu/`: script dựng.
  - `du-lieu.json`: dữ liệu của phần, mỗi thứ một nguồn duy nhất.
  - `xem/`: trang thử và ảnh duyệt mới nhất.
  - `README.md`: có gì, định dạng dữ liệu, lệnh dựng, luật riêng, chỗ còn yếu.
- Thứ chỉ một phần dùng thì để trong phần đó; nhiều phần dùng thì để ở `cong-cu-chung/` hoặc `tai-lieu/`.
- Script Python lấy đường dẫn từ `cong-cu-chung/duong_dan.py`, không tự tính đường tới gốc repo.
- Không tạo lại thư mục kiểu cũ (`src/`, `02-asset-goc/`, `03-asset-xu-ly/`, `04-man-hinh/`, `ban-moi/`).
- Không giữ file của hướng đã bỏ, bản thử, ảnh duyệt cũ, báo cáo lịch sử: thông tin còn đúng gộp vào `README.md` của phần, phần còn lại xoá (git giữ lịch sử, mốc `truoc-chuan-hoa` là trước lần dọn lớn).
- Ảnh chụp, ảnh soi tạm để ngoài repo; chỉ ảnh duyệt mới nhất của mỗi phần được vào `xem/`.

## 2. Ảnh chuẩn (so mọi thứ với các file này)

- `map/ben-ong-ba/xem/map-toan-canh.png`: map chuẩn (bố cục, độ thoáng, cách vẽ pixel, màu).
- `nhan-vat/xem/pixel-b.png` và `nhan-vat/nguon/pixel/nam-1-dung-di1.webp`: nhân vật chuẩn (pixel B: nét, màu, viền, cỡ khối); đồ, tóc, nón, xe, thú cưng mới so với ảnh này. `vat-pham/xem/xe-pixel-b.png`, `vat-pham/xem/thu-cung-pixel-b.png`: xe, thú cưng chuẩn (góc nhìn cao như map, thấy nóc, yên, lưng).
- `sinh-vat/nguon/sheet-ca-rac.webp` và `sinh-vat/xem/24-sinh-vat-that.png`: sinh vật chuẩn.
- `nhan-vat/xem/pixel-b-dau.png`, `pixel-b-do.png`, `pixel-b-mat.png`: tóc, nón, áo, quần, dép, gương mặt pixel B chuẩn; `npc/xem/npc-trang-phuc.png`: NPC chuẩn.
- Game (`index.html`) và `gui/xem/xem-bo-gui.png`: GUI chuẩn (bộ khung, nút, icon, chữ ở mục 8).
- `gui/the-share/share-the-ca.html`, `gui/the-share/share-loa-phuong.html`: hai mẫu thẻ share.
- `tai-lieu/anh-chuan/nen-avatar-style-goc.webp`: nền gốc ban đầu, mốc màu và góc nhìn.

Khi sinh ảnh bằng AI (GPT Image), luôn đưa ảnh chuẩn liên quan vào làm ảnh tham chiếu.

## 3. Phong cách chung (mọi asset)

- Thế giới nhìn chéo từ trên xuống (góc 3/4) như phòng câu của Avatar (TeaMobi), chibi, chia hai lớp:
  - Cảnh là pixel 2D: map, vật map, con vật trên map; lưới map 960x540 ô cho một màn, 1 ô = 1672/960 px thế giới. Góc nhìn cố định mọi thiết bị (người dùng chốt): khung 960x540 ô phủ kín màn; vẽ phóng nguyên lần trên canvas, màn không khớp số nguyên thì co cả canvas về màn bằng lọc mịn (không phóng lẻ kiểu nearest).
  - Nhân vật (người chơi, NPC, người câu giả), xe, thú cưng là pixel B: 2 px sprite mỗi ô map, người cao khoảng 114 px sprite (57 ô), viền `#3F2E2B`, bảng màu map cộng màu nối thêm (`nhan-vat/cong-cu/mau-them-pixel.json`, xe và thú nối tiếp `vat-pham/cong-cu/mau-them-xe.json`), alpha cứng, lọc nearest, 5 hướng vẽ thật.
  - Diễn viên mềm: chỉ sinh vật giơ trên tay; hiện ở độ phân giải thật của màn, không thu về lưới pixel, không ép bảng màu.
- Người dùng chốt nhân vật pixel B sau bản thử A (1 px mỗi ô) và B (2 px mỗi ô): B giữ gần đủ nét mặt, hoa văn; nhân vật mềm trước đó trông như dán lên map pixel (rig mềm đã bỏ ở PB4).
- GUI và chữ là pixel kiểu bản cũ (người dùng chốt sau khi so cũ và mới, mục 8); cần câu trên tay, dây câu, phao vẽ mịn ở độ phân giải thật của màn (mục 9).
- Asset pixel (cảnh, GUI) sắc như ben-dua (`tai-lieu/tham-khao/ben-dua/bao-cao.md`) nhưng nét hơn một chút: lưới đều, alpha cứng (0 hoặc 255), không dither, không làm mờ, bảng màu dùng chung cho cả nhóm asset.
- Các kiểu đã bị loại, không làm lại: pixel hoá lại ảnh vốn đã là pixel, ép bảng màu riêng cho từng ảnh (cỏ thành đốm cam), phóng không nguyên lần (răng cưa), "pixel mềm", nhân vật vẽ từng khung kiểu "nhân vật A", lưới 640x360, nhân vật pixel thu về lưới map (1 px mỗi ô, bản A), thu nhỏ ảnh mềm thành pixel (phải vẽ pixel từ đầu bằng AI rồi bắt lưới).
- Không đen tuyền: viền và mảng tối là nâu than.
- Viền nhân vật, đồ, vật map là nâu đậm `#3F2E2B`; viền sprite GUI, sinh vật x1, GUI là `#2A1A14`.
- Mỗi mảng màu đổ bóng 2-3 tông, sáng phía trên; không gradient mượt kiểu vector, không texture ảnh chụp.
- Hình khối to, tròn, đọc rõ ở cỡ nhỏ.
- Chủ đề làng quê, sông nước Việt Nam; đồ vật, trang phục, công trình phải quen thuộc với người Việt.
- Ban ngày, màu tươi sáng và ấm; không tông u tối, không pastel nhạt.

Màu mốc (không cần khớp tuyệt đối):

| Thứ | Màu |
| --- | --- |
| Viền nhân vật, đồ | `#3F2E2B` |
| Nâu than cho vùng tối | `#362824` |
| Da nhân vật | `#F7A95C` |
| Cỏ, lá cây | `#77C947` |
| Nước | `#3CBBF0` |
| Lối đá | `#EADBBD` |
| Ngói đỏ | `#D94935` |
| Mái rơm | `#F0BE59` |
| Gỗ | `#A66E3C` |

## 4. Nhân vật và trang phục

Chi tiết cách dựng, lệnh, chỗ còn yếu: `nhan-vat/README.md`.

- Game chỉ có một thân nhân vật: đầu chiếm hơn nửa chiều cao, mắt bầu dục nâu đậm, má hồng, miệng cười nhỏ.
- Nam và nữ chỉ khác kiểu tóc và gương mặt mặc định (tóc nữ: mặt Xinh có mi); mọi món đồ, mọi gương mặt mặc được cho cả hai.
- Hướng: 5 hướng vẽ thật xuong, xuong-trai, trai, len-trai, len; ba hướng phải là lật hướng trái tương ứng.
- Tư thế (khung pixel): `dung` (1), `di` (4), `quang` (3), `cho` (1), `can` (1), `keo` (2), `gioCa` (1), `ngoi` xe (1); món mới phải đúng ở cả 5 hướng và mọi khung.
- Ô đồ: `toc`, `ao`, `quan`, `dep`, `non`, cộng gương mặt `mat` (một khoá của bộ đồ, người chơi chọn ở Tạo nhân vật và Tủ đồ); mỗi ô một lớp cùng neo chân; thứ tự vẽ: thân, `quan`, `ao`, `dep`, đầu trọc, `mat`, `toc`, `non`, rồi phần tay vẽ trước mặt.
- Khung pixel vẽ bằng GPT Image 2 (gom nhiều khung một sheet, đưa ảnh chuẩn và khung trước của cùng món làm tham chiếu) rồi bắt lưới, ép bảng bằng `nhan-vat/cong-cu/dung_pixel.py`; áo, quần, dép dáng thường vẽ bằng code trên mặt nạ vùng của khung.
- Gương mặt mới vẽ bằng GPT Image 2 (tượng bán thân bộ mặc định, 4 biểu cảm x 3 hướng có mặt) rồi bắt lưới vào lớp `mat`; nét riêng (nếp nhăn, râu, sẹo) phải đọc ra ở cỡ thật; không vẽ mặt bằng code (người dùng thấy mặt code yếu). Mặt Tươi, Xinh lấy từ sheet dáng, biểu cảm sửa trên lưới bằng code.
- Họa tiết mảnh nét 1 px trên lưới sprite, không chấm vụn.
- Màu vải bão hoà, ấm; viền kim tuyến vàng `#F0C254`; trắng lụa `#F6F2E8`, không dùng trắng tinh cho mảng lớn.
- Mọi người (người chơi, người thật khác, người câu giả, NPC, NPC động) vẽ pixel B; món nào trong danh mục (`nhan-vat/du-lieu.json`) cũng phải có bản pixel; id lạ (bản lưu có món đã bỏ) vẽ món mặc định của ô.

## 5. NPC

- NPC là nhân vật pixel B mặc bộ đồ riêng (`tp`: tóc, áo, quần, dép, nón và gương mặt `mat`), không vẽ sprite riêng, không vẽ người vào ảnh map; ảnh duyệt mọi NPC: `npc/xem/npc-trang-phuc.png`.
- Gương mặt theo vai: người già Cụ ông, Cụ bà (`ong`, `ba`), giang hồ `ngau`, còn lại Tươi, Xinh (`nam`, `nu`).
- Mọi thông tin NPC (tên, bộ đồ, vai, chợ, lời thoại) ở `npc/du-lieu.json`; JSON của map chỉ giữ vị trí, hướng, việc.
- Đồ riêng của NPC không bán cho người chơi và không mặc cho người câu giả.

## 6. Sinh vật và vật phẩm

Chi tiết: `sinh-vat/README.md`, `vat-pham/README.md`.

- Dữ liệu mọi sinh vật (tên, độ hiếm, map, loại nước, cỡ cm, giá, hành vi, câu meme, cách dựng ảnh) ở một nguồn: `sinh-vat/du-lieu.json`; vật phẩm (cần, skin, mồi, vật liệu, giá trang phục, bạn đồng hành) ở `vat-pham/du-lieu.json`.
- Sheet AI giống `sinh-vat/nguon/sheet-ca-rac.webp`: nhìn ngang, đầu quay sang phải, viền nâu đậm dày, vảy và vây 2-3 tông.
- Sinh vật tưởng tượng có mắt to, biểu cảm hoặc phụ kiện hài; loài có thật vẽ đúng dáng, màu, hoa văn, vây, râu như ngoài đời, không phụ kiện hài; rác là đồ vật Việt quen thuộc.
- Mỗi sinh vật có bản trong cảnh (cá giơ trên đầu, vẽ mềm cắt từ sheet như ảnh thẻ, cỡ theo người) và bản GUI x1 (sprite pixel, bảng màu chung, viền 1 px `#2A1A14`), cộng bóng một màu `#16262C` cho mục chưa mở.
- Xe, thú cưng là pixel B (mục 3), người dùng chốt sau bản thử A, B: GPT Image 2 vẽ pixel (camera cao nhìn chéo xuống như map, thấy nóc xe, yên, sàn để chân, lưng thú; đưa ảnh map làm tham chiếu góc) rồi bắt lưới; 8 hướng (5 hướng vẽ riêng, 3 hướng bên phải lật), xe có bánh quay theo pha, lớp trước che người lái, điểm neo đất và điểm ngồi cho khung `ngoi` của người pixel; thú 6 tư thế; dữ liệu ở `vat-pham/du-lieu.json`.
- Bảng màu chung chỉ được nối thêm màu ở cuối để sprite cũ không đổi pixel; atlas chỉ nối khung mới, giữ toạ độ khung cũ.
- Hoa văn, râu, mắt, môi mảnh đặt tay trên lưới x1: nét liền 1 ô, đốm khối đặc, không chấm vụn.
- Cỡ x1: cá 42-62 px (cá thân dài tới 72 px), rác 24-38 px, cần câu 66 px.
- Biến thể màu làm bằng code, không vẽ thêm.
- Mỗi con có tên tiếng Việt (vui, chơi chữ với con tưởng tượng; tên thật với loài có thật), độ hiếm (Rác, Thường, Khá, Hiếm, Quý, Huyền Thoại, Thần Thoại), cỡ cm, map, hành vi khi câu và câu meme.

## 7. Map

Chi tiết lưới, cách vẽ, định dạng JSON, lệnh dựng: `map/README.md`; thiết kế các map và cách đi giữa map: `tai-lieu/thiet-ke/thiet-ke-game.md`.

- Quy trình bắt buộc: phác thảo layout trước (sơ đồ khối màu có nhãn nhìn từ trên xuống, `map/phac-thao/`), người dùng duyệt rồi mới dựng map thật.
- Vật map dùng lại được (cây lớn, cây nhỏ, bụi, hoa, đá, ghế, đèn, rào, con vật...) vẽ một lần rồi lưu vào thư viện vật chung của `map/` để mọi map lấy lại; chỉ vật riêng một map (cây gạo, quán nước Ông Ba) mới để trong thư mục map đó.
- Map vẽ thẳng pixel trên lưới ô (AI vẽ pixel rồi bắt lưới, sửa nét trên lưới bằng code), không vẽ mịn rồi thu nhỏ.
- Map có hồn nhưng thoáng: đủ cho 20-30 người cùng đi lại và đứng câu; cây cối dồn ra rìa và sau nhà, đồ nhỏ gom thành cụm có ý nghĩa, chi tiết nền vừa phải; giảm chứ không xoá sạch.
- Không có hình người vẽ sẵn trong map (người chèo đò, khách...): chỉ NPC do game đặt; con vật (trâu, gà, vịt, chó, cò) được có.
- Câu cá: đứng ở chỗ đi được, chân cách mép nước không quá 30 ô là câu được; không có chỗ câu cố định.
- Map rộng hơn màn hình, camera bám nhân vật, dừng ở mép map; màn rộng hơn thì thấy thêm map, không dải đen.
- Một nền bake cắt mảnh tối đa 512x512 ô, vật riêng xếp theo y và mờ khi người đi sau; vùng đi được, nước, cổng là đa giác trong JSON, không phải ảnh.
- Lối đi chính liền mạch, rộng ít nhất 90 ô; mép map không phải cổng thì chặn bằng cảnh vật, không tường vô hình.
- Mặt nước có bờ viền rõ; gợn nước là các gạch trắng ngắn.

## 8. GUI

Chi tiết kiểu dáng, font, icon, cỡ theo thiết bị, lệnh dựng: `gui/README.md`.

- Người dùng so GUI pixel cũ (commit `ed8b846`) với GUI mịn (commit `37b0512`) từng thứ một rồi chốt: GUI, HUD nhìn như bản cũ; chỉ icon và hình bên trong làm nét hơn.
- Khung, nút, chip, ô, thanh, ruy băng, loa phường, bảng tin, bóng nói, nút đóng, nút câu: pixel bản cũ (`gui/cong-cu/gui_kit.py`, 9 mảnh `border-image`, `image-rendering: pixelated`, phóng nguyên lần).
- Chữ: font và viền cứng, bóng đặc kiểu bản cũ (cả chữ trong GUI lẫn chữ trên cảnh); chữ vector đúng độ phân giải màn, không vẽ chữ thành bitmap.
- Icon (nút HUD, mồi, tiền, sao, bản đồ trên chip, giỏ trên ruy băng, nút câu): vẫn là pixel kiểu bản cũ nhưng nhiều pixel hơn (gấp đôi số pixel ở cùng cỡ trên màn) để nét, rõ; không mịn kiểu ảnh AI.
- Ảnh sinh vật, vật phẩm và bóng mục chưa mở: ảnh thẻ nét của bản mới (`sinh-vat/anh/the/`, `the-bong/`), đặt trong thẻ, ô, khung kiểu cũ.
- Máy tính: cỡ GUI như bản cũ. Điện thoại: kiểu dáng cũ nhưng cỡ và cách gom như bản mới (`game/gui-co.js`: nút Túi gom 8 nút, loa thành dải mảnh, tin tự ẩn, hộp thoại gần kín màn, chữ nhỏ nhất khoảng 11-13 px CSS, có nút chat vẽ kiểu cũ); HUD điện thoại không che quá khoảng 20% màn; GUI nằm trong vùng an toàn (tai thỏ).
- Màu và font lấy từ `game/tokens.css`; độ hiếm luôn dùng `--r-rac`, `--r-thuong`, `--r-kha`, `--r-hiem`, `--r-quy`, `--r-huyen-thoai`, `--r-than-thoai`.
- HUD bốn góc: trên trái thẻ người chơi, giữa trên loa phường, trên phải tiền và nút chức năng, dưới trái chat và gợi ý, dưới phải nút mồi và nút câu; trên điện thoại được gom gọn.
- Bảng đặt ở rìa, gọn; không che lối đi và mặt nước; hộp thoại dài thì cuộn bên trong.
- Hình trong GUI: sinh vật và vật phẩm là ảnh thẻ nét; nhân vật là ảnh ghép từ rig.
- Thẻ share: 360x450 px CSS, xuất gấp 3 (1080x1350), kiểu bản mới.
- Cấm kiểu "AI slop": kính mờ, gradient neon, bảng tối kiểu dashboard, bóng mờ lan.
- Chữ tiếng Việt, giọng vui, gần gũi; không dùng em dash, dùng "-" hoặc ":".

## 9. Code game

Chi tiết module, tham số, lưu tiến trình: `game/README.md`.

- Game là web chạy được trên điện thoại: mọi màn hình phải vừa, không dải đen; tối ưu tải và bộ nhớ.
- Điện thoại: cầm dọc thì hiện màn yêu cầu xoay ngang, chỉ chơi khi ngang; toàn màn hình khi được (Android tự vào, iPhone qua "Thêm vào Màn hình chính"); game phủ cả vùng tai thỏ, GUI nằm trong vùng an toàn.
- Cảnh pixel vẽ theo lưới ô: camera, vật làm tròn về ô, hệ số phóng nguyên, ảnh cảnh lọc nearest; nhân vật, xe, thú cưng pixel B lọc nearest, neo làm tròn về nửa ô (1 px sprite); canvas cảnh ở độ phân giải thiết bị để diễn viên mềm (cá giơ tay) lọc tuyến tính có mipmap, đi mượt không nhảy ô; cần câu, dây, phao, chữ vẽ mịn ở độ phân giải thiết bị, thân người đứng trước che chúng như vật map.
- Dữ liệu đọc từ `du-lieu.json` của từng phần, không chép cứng số liệu vào code.
- Chơi nhiều người thật (server) làm sau; hiện dùng người câu giả (`?nguoi=N`) để thử độ thoáng.
- Comment trong code chỉ để AI đọc lại cho nhanh: ngắn, nêu lý do hoặc hợp đồng khó thấy; không viết giải thích dài cho người đọc, người dùng chỉ xem kết quả chạy chứ không đọc code.

## 10. Kiểm tra trước khi giao

- Chạy thật trong trình duyệt ở cỡ cửa sổ thật (ví dụ 1568x712 màn 125%, 1920x970, điện thoại ngang 844x390 DPR 3): mọi hướng, tư thế, trạng thái liên quan; soi phóng to.
- Không được lộ: khe hở khớp, đồ xuyên chân, viền đen tuyền, mép răng cưa hoặc nhoè khác nền.
- Không có lỗi JS; mọi ảnh tải được.
- GUI: khung, icon đúng bội số nguyên px thiết bị, chữ nét; HUD điện thoại không che quá khoảng 20% màn; ruy băng và nút đóng không bị cắt.
- Script dựng chạy lại được và ra đúng đầu ra.
- Cập nhật `README.md` của phần đã sửa; thay ảnh duyệt cũ trong `xem/` bằng ảnh mới; xoá file tạm.
- Commit không ghi agent làm đồng tác giả.
