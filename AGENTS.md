# Khe Nứt Thủy Cung: luật bắt buộc cho người và AI làm game

File này là luật bắt buộc mỗi khi thêm hoặc sửa sinh vật, trang phục, NPC, map, GUI hay code của game.
Phong cách đã chốt (người dùng, 2026-10-06): đồ hoạ **vẽ mềm, nét** (không pixel), vật và công trình nhìn **chính diện** kiểu Pokemon 2D hay RPG Maker, **không mang yếu tố của quốc gia nào**.
Asset mới phải trông như do cùng một người vẽ với các ảnh chuẩn ở mục 2.
Nếu yêu cầu mới trái với luật ở đây thì hỏi lại người dùng trước khi làm.
Bản đồ repo (cái gì ở đâu, link chạy thử): `README.md`.
Cách làm việc bằng omp và Orca, trạng thái hiện tại và bước tiếp theo: `tai-lieu/quy-trinh-agent/`.

## 0. Đang chuyển kiểu

- Game đang chạy (nhánh `main`) vẫn là bản pixel cũ: map Bến Cây Gạo, Phố Cầu Son, Đồi Thông Thác Bạc, nhân vật pixel B, GUI pixel.
- Người dùng đã bỏ hướng đó: hai map Bến Cây Gạo, Phố Cầu Son không làm tiếp; thế giới thiết kế lại theo kiểu mới (mục 7), map mới đầu tiên là Bãi Biển (nhánh `huyle2904/map-bien-mem`), nhân vật mềm thử ở nhánh `huyle2904/thu-ban-mem` (`?mem=1`).
- Không thêm asset pixel mới, không sửa luật pixel cũ nữa; code và asset pixel còn lại chỉ giữ cho bản đang chạy tới khi kiểu mới thay hết, rồi xoá.
- README của từng phần còn mô tả bản pixel đang chạy; phần nào chuyển sang kiểu mới thì viết lại README phần đó.

## 1. Thư mục

- Mỗi phần của game một thư mục ở gốc repo: `nhan-vat/`, `npc/`, `sinh-vat/`, `vat-pham/`, `map/`, `gui/`, `choi-chung/` (chơi nhiều người, `supabase/migrations/` là phần máy chủ của nó); code chạy ở `game/`, hàm Python dùng chung ở `cong-cu-chung/`, tài liệu chung ở `tai-lieu/`.
- Trong một phần, chia như nhau:
  - `anh/`: ảnh game nạp.
  - `nguon/`: ảnh gốc AI và nguồn để dựng lại.
  - `cong-cu/`: script dựng.
  - `du-lieu.json`: dữ liệu của phần, mỗi thứ một nguồn duy nhất.
  - `xem/`: trang thử và ảnh duyệt mới nhất.
  - `README.md`: có gì, định dạng dữ liệu, lệnh dựng, luật riêng, chỗ còn yếu.
- Vật map dùng lại được nằm ở thư viện vật chung `map/thu-vien-mem/`; chỉ vật riêng một map mới để trong thư mục map đó.
- Thứ chỉ một phần dùng thì để trong phần đó; nhiều phần dùng thì để ở `cong-cu-chung/` hoặc `tai-lieu/`.
- Script Python lấy đường dẫn từ `cong-cu-chung/duong_dan.py`, không tự tính đường tới gốc repo.
- Không tạo lại thư mục kiểu cũ (`src/`, `02-asset-goc/`, `03-asset-xu-ly/`, `04-man-hinh/`, `ban-moi/`).
- Không giữ file của hướng đã bỏ, bản thử, ảnh duyệt cũ, báo cáo lịch sử: thông tin còn đúng gộp vào `README.md` của phần, phần còn lại xoá (git giữ lịch sử).
- Ảnh chụp, ảnh soi tạm để ngoài repo; chỉ ảnh duyệt mới nhất của mỗi phần được vào `xem/`.

## 2. Ảnh chuẩn (so mọi thứ với các file này)

- `map/bai-bien/xem/map-toan-canh.png`: map chuẩn (bố cục thoáng, nền vẽ mềm nét, vật chính diện, màu).
- `map/thu-vien-mem/xem/thu-vien-mem.png`: vật map chuẩn (nhà, quán, cổng, ghế, cây, đá, thuyền vẽ mềm, chính diện, viền nâu đậm).
- `nhan-vat/xem/mem.html` và ảnh Luffy mềm trong `nhan-vat/anh/mem/`: nhân vật và trang phục mềm chuẩn (cách ghép mảnh, nét, màu, viền).
- `sinh-vat/anh/the/`, `sinh-vat/xem/the-net.png`: sinh vật chuẩn (ảnh thẻ mềm nét).
- `tai-lieu/anh-chuan/nen-avatar-style-goc.webp`: mốc màu và độ ấm.
- Ba ảnh chuẩn map và nhân vật đầu tiên hiện nằm ở nhánh `huyle2904/map-bien-mem` và `huyle2904/thu-ban-mem`, có ở `main` khi gộp.

Khi sinh ảnh bằng AI (GPT Image 2), luôn đưa ảnh chuẩn liên quan vào làm ảnh tham chiếu và dùng khối lời nhắc cố định của loại asset đó (lưu trong script dựng).

## 3. Phong cách chung (mọi asset)

- Kiểu vẽ: minh hoạ 2D vẽ mềm, đổ bóng phẳng 2-3 tông (cel-shaded), viền nâu đậm, chibi, hình khối to tròn đọc rõ ở cỡ nhỏ; không pixel, không lưới pixel, không dither, không ảnh chụp, không gradient mượt kiểu vector, không AI slop (kính mờ, neon, bóng mờ lan).
- Nét: mọi asset vẽ hoặc sinh to rồi thu nhỏ về cỡ dùng (thu bằng diện tích rồi Lanczos trên kênh đã nhân alpha); không phóng to ảnh lên quá cỡ gốc; mép alpha mềm 1 px, không răng cưa, không quầng sáng hay tối, không chấm vụn quanh vật (tự kiểm: một khối liền, không cụm rời, không viền quầng).
- Độ phân giải cảnh: 2 px ảnh mỗi ô map (k = 2); 1 ô = 1672/960 px thế giới như cũ; người cao khoảng 57 ô.
- Góc nhìn: thế giới nhìn từ trên xuống, chéo 3/4; nhà, công trình, quầy, cổng, ghế, bàn, biển, rào vẽ **chính diện** (mặt tiền quay thẳng vào camera, cạnh ngang thẳng ngang, cạnh đứng thẳng đứng, thấy mái hay mặt trên từ trên xuống một chút, không isometric, không xiên, không điểm tụ) và đặt song song mép màn; vật tự nhiên (cây, đá, bụi) và thuyền không bắt buộc.
- Khối lời nhắc cố định cho vật nhân tạo có câu: "front-facing orthographic top-down 3/4 view like classic 2D Pokemon / RPG Maker towns: facade faces the camera straight on, all horizontal edges perfectly horizontal, vertical edges perfectly vertical, roof seen from slightly above, NO isometric, NO diagonal angle, NO perspective".
- Chủ đề: game câu cá ở một thế giới chung, **không mang yếu tố của quốc gia nào** (không kiến trúc, trang phục, thuyền, đồ vật, tích truyện đặc trưng một nước, kể cả Việt Nam); lời nhắc có "generic, no specific country or culture".
- Ánh sáng ban ngày từ trên bên trái, màu tươi sáng và ấm; không tông u tối, không pastel nhạt; không đen tuyền: viền và mảng tối là nâu than.
- Bóng đổ của vật vẽ bằng code cùng một hướng, cùng độ đậm (không để AI vẽ bóng); vật đồng tông nhờ ảnh chuẩn, khối lời nhắc và bước chỉnh màu chung bằng script.

Màu mốc (không cần khớp tuyệt đối):

|Thứ|Màu|
|---|---|
|Viền nhân vật, vật|`#3F2E2B`|
|Nâu than cho vùng tối|`#362824`|
|Da nhân vật|`#F7A95C`|
|Cỏ, lá cây|`#77C947`|
|Nước nông|`#3CBBF0`|
|Cát|`#EED49A`|
|Gỗ|`#A66E3C`|

## 4. Nhân vật và trang phục

- Nhân vật mềm ghép mảnh (rig cắt mảnh): một thân chung, mỗi bộ phận (đầu, thân, tay trước, tay sau, chân trước, chân sau, bàn chân) là một mảnh gắn vào xương có điểm xoay ở tâm khớp tròn; chibi nên tay, chân mỗi cái một mảnh (không khuỷu, không gối); mảnh chồng lấn 3-5 ô ở vai, hông; góc xoay nhỏ, trong khoảng đã thử.
- Hướng: 4 hướng (xuống, lên, trái, phải); vẽ thật 3 hướng (xuống, lên, trái), phải là lật trái; đi chéo dùng hướng gần nhất.
- Tư thế: đứng, đi, lấy đà, quăng, chờ, cắn, kéo (cần cong, tay run theo lực), giơ cá, ngồi xe; thêm tư thế bằng khung khoá góc xương trong dữ liệu, không vẽ thêm ảnh đồ.
- Ô đồ: `toc`, `ao`, `quan`, `dep`, `non`, cộng gương mặt `mat`; mỗi món là các mảnh theo đúng mảnh thân của từng hướng; thứ tự vẽ theo bảng lớp của từng hướng và tư thế (tay trước vẽ trên thân khi quăng, kéo); món che món khác (áo dài che quần, mũ trùm che tóc) là luật dữ liệu.
- Làm một món: GPT Image 2 vẽ cả người mặc món đó trên thân mẫu, mỗi hướng một ảnh (ảnh thân mẫu cùng hướng làm tham chiếu); script cắt thành mảnh theo mặt nạ vùng của thân mẫu, chừa phần chồng ở khớp, xoá nền, tự kiểm vụn; biến thể màu đổi bằng code.
- Gương mặt: mắt có tròng màu, đốm sáng, mí; bộ biểu cảm (bình thường, chớp, chăm chú lúc chờ, ngạc nhiên lúc cắn, gắng sức lúc kéo, cười lúc giơ cá, buồn lúc sổng cá, đứt dây, biểu cảm chat) vẽ bằng GPT trên một tờ cho cùng khuôn mặt ở các hướng thấy mặt, cắt thành mảnh mặt đổi theo tình huống.
- Nam và nữ chỉ khác kiểu tóc và gương mặt mặc định; mọi món đồ, mọi gương mặt mặc được cho cả hai.
- Không được lộ: khe hở khớp, đồ xuyên chân, đồ lệch thân ở bất kỳ hướng hay tư thế nào.

## 5. NPC

- NPC là nhân vật mềm mặc bộ đồ riêng (`tp`: tóc, áo, quần, dép, nón và gương mặt `mat`), không vẽ sprite riêng, không vẽ người vào ảnh map.
- Mọi thông tin NPC (tên, bộ đồ, vai, chợ, lời thoại) ở `npc/du-lieu.json`; JSON của map chỉ giữ vị trí, hướng, việc.
- Đồ riêng của NPC không bán cho người chơi và không mặc cho người câu giả.
- Bộ đồ, vai, tên NPC không mang yếu tố quốc gia (cách đặt tên chờ người dùng chốt; tạm dùng tên hiện có).

## 6. Sinh vật và vật phẩm

- Dữ liệu mọi sinh vật (tên, độ hiếm, map, loại nước, cỡ cm, giá, hành vi, câu meme, cách dựng ảnh) ở một nguồn: `sinh-vat/du-lieu.json`; vật phẩm (cần, skin, mồi, vật liệu, giá trang phục, bạn đồng hành) ở `vat-pham/du-lieu.json`.
- Sinh vật vẽ mềm như ảnh thẻ hiện có: nhìn ngang, đầu quay sang phải, viền nâu đậm, đổ bóng 2-3 tông; ảnh thẻ dùng cho cả GUI lẫn cá giơ trên tay (không làm bản pixel x1 mới).
- Hai nhóm: loài có thật (vẽ đúng loài, không phụ kiện hài) và sinh vật khe nứt (tưởng tượng, mắt to, biểu cảm hài hoặc linh vật); cả hai nhóm trải đủ bậc Thường, Khá, Hiếm, Quý, Huyền Thoại, Thần Thoại; rác là đồ vật đời thường hài, không mang yếu tố quốc gia.
- Xe, thú cưng vẽ mềm cùng kiểu nhân vật, 4 hướng (phải lật trái), xe có lớp trước che người lái và điểm ngồi cho tư thế ngồi xe.
- Mỗi con có tên, độ hiếm, cỡ cm, map, loại nước, hành vi khi câu và câu meme; tên không gắn tích truyện của một nước cụ thể.

## 7. Map

Cách dựng chi tiết: `map/README.md` và `tai-lieu/tham-khao/map-ve-mem/bao-cao.md`.

- Thế giới là mạng map mở rộng dần (không giới hạn số map): mỗi map thuộc một vùng nước và tầng tiến trình, nối với vài map khác bằng cổng, đò, xe; thêm map là thêm một gói dữ liệu, không sửa map cũ.
- Quy trình bắt buộc: phác thảo layout trước (sơ đồ khối màu có nhãn nhìn từ trên xuống, `map/phac-thao/`), người dùng duyệt, làm một khung thử 960x540 ô có nhân vật đứng trên cho người dùng duyệt, rồi mới dựng cả map.
- Nền: bake offline bằng script từ vân lặp liền mép (GPT vẽ), mép chuyển (bờ cát, bọt sóng, chân kè, viền đường), decal rải và bóng đổ của vật, tô theo đa giác vùng trong dữ liệu map; k = 2; cắt mảnh 512 px, nạp theo camera; không dùng một ảnh AI nguyên tấm cho cả map.
- Vật: lấy từ thư viện vật mềm, mỗi vật có điểm neo, hộp chặn chân, vùng che người đi sau, xếp theo y.
- Map rộng rãi: đủ cho 20-30 người đi lại và đứng câu, nhiều khoảng trống; vật gom thành cụm có ý nghĩa, không rải dày, không lặp một vật nhiều lần liền; cây dồn ra rìa và trộn nhiều loại.
- Đường chính liền mạch, rộng ít nhất 150 ô, cong mềm, nối thành vòng, không vật chắn giữa đường; lái xe được hết các lối chính.
- Không có hình người vẽ sẵn trong map: chỉ NPC do game đặt; con vật được có.
- Câu cá: đứng ở chỗ đi được, chân cách mép nước không quá 30 ô là câu được; không có chỗ câu cố định.
- Map rộng hơn màn hình, camera bám nhân vật, dừng ở mép map; màn rộng hơn thì thấy thêm map, không dải đen.
- Mép map không phải cổng thì chặn bằng cảnh vật, không tường vô hình; vùng đi được, nước, cổng là đa giác trong JSON, không phải ảnh.
- Nước có lớp động rẻ: lấp lánh trượt chậm, bọt sóng ra vào, gợn quanh vật nổi.

## 8. GUI

Chi tiết: `gui/README.md`.

- GUI theo cùng kiểu vẽ mềm nét của game (khung, nút, chip, thanh, ruy băng, icon vẽ mềm, viền nâu đậm, màu ấm); GUI pixel bản cũ chỉ còn ở bản đang chạy, làm lại dần theo kiểu này.
- Chữ: font và màu từ `game/tokens.css`; chữ vector đúng độ phân giải màn, không vẽ chữ thành bitmap; độ hiếm luôn dùng `--r-rac`, `--r-thuong`, `--r-kha`, `--r-hiem`, `--r-quy`, `--r-huyen-thoai`, `--r-than-thoai`.
- Ảnh sinh vật, vật phẩm và bóng mục chưa mở: ảnh thẻ nét; nhân vật là ảnh ghép từ rig.
- Máy tính: HUD bốn góc (trên trái thẻ người chơi, giữa trên loa phường, trên phải tiền và nút chức năng, dưới trái chat và gợi ý, dưới phải nút mồi và nút câu). Điện thoại: gom gọn (`game/gui-co.js`, `game/hud-dt.js`), chữ nhỏ nhất khoảng 11-13 px CSS, HUD không che quá khoảng 20% màn, GUI nằm trong vùng an toàn (tai thỏ).
- Bảng đặt ở rìa, gọn; không che lối đi và mặt nước; hộp thoại dài thì cuộn bên trong.
- Thẻ share: 360x450 px CSS, xuất gấp 3 (1080x1350).
- Chữ trong game là tiếng Việt, giọng vui, gần gũi; không dùng em dash, dùng "-" hoặc ":".

## 9. Code game

Chi tiết module, tham số, lưu tiến trình: `game/README.md`.

- Game là web chạy được trên điện thoại: mọi màn hình phải vừa, không dải đen; tối ưu tải và bộ nhớ (nền nạp theo mảnh gần camera, ảnh webp).
- Điện thoại: cầm dọc thì hiện màn yêu cầu xoay ngang, chỉ chơi khi ngang; toàn màn hình khi được; game phủ cả vùng tai thỏ, GUI nằm trong vùng an toàn.
- Cảnh vẽ ở độ phân giải thiết bị, lọc tuyến tính có mipmap, camera đi mượt; góc nhìn cố định mọi thiết bị: khung khoảng 960x540 ô phủ kín màn (người dùng chốt).
- Cần câu, dây, phao, chữ vẽ mịn ở độ phân giải thiết bị; thân người đứng trước che chúng như vật map.
- Dữ liệu đọc từ `du-lieu.json` của từng phần, không chép cứng số liệu vào code.
- Kinh tế (xu, cá, đồ, điểm) do máy chủ quyết (`tai-lieu/thiet-ke/kinh-te-may-chu.md`); chơi chung qua Cloudflare Durable Objects (`choi-chung/README.md`).
- Comment trong code chỉ để AI đọc lại cho nhanh: ngắn, nêu lý do hoặc hợp đồng khó thấy.

## 10. Kiểm tra trước khi giao

- Chạy thật trong trình duyệt ở cỡ cửa sổ thật (ví dụ 1568x712 màn 125%, 1920x970, điện thoại ngang 844x390 DPR 3 giả bằng CDP `Emulation.setDeviceMetricsOverride` và chạm, không dùng chế độ thiết bị `tab.emulate`): mọi hướng, tư thế, trạng thái liên quan; soi phóng to 200%.
- Không được lộ: khe hở khớp, đồ xuyên chân, mép răng cưa, quầng viền, chấm vụn, vật xiên góc ở chỗ phải chính diện, ảnh mờ do phóng to.
- Không có lỗi JS; mọi ảnh tải được.
- GUI: chữ nét, HUD điện thoại không che quá khoảng 20% màn; ruy băng và nút đóng không bị cắt.
- Script dựng chạy lại được và ra đúng đầu ra.
- Cập nhật `README.md` của phần đã sửa; thay ảnh duyệt cũ trong `xem/` bằng ảnh mới; xoá file tạm.
- Commit không ghi agent làm đồng tác giả.
