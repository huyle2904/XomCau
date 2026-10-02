# Xóm Câu: luật bắt buộc cho người và AI làm game

File này là luật bắt buộc mỗi khi thêm hoặc sửa sinh vật, trang phục, NPC, map, GUI hay code của Xóm Câu.
Phong cách đã chốt: asset mới phải trông như do cùng một người vẽ với các ảnh chuẩn ở mục 2.
Nếu yêu cầu mới trái với luật ở đây thì hỏi lại người dùng trước khi làm.
Bản đồ repo (cái gì ở đâu, link chạy thử): `README.md`.
Cách làm việc bằng omp và Orca, trạng thái hiện tại và bước tiếp theo: `tai-lieu/quy-trinh-agent/`.

## 1. Thư mục

- Mỗi phần của game một thư mục ở gốc repo: `nhan-vat/`, `npc/`, `sinh-vat/`, `vat-pham/`, `map/`, `gui/`; code chạy ở `game/`, hàm Python dùng chung ở `cong-cu-chung/`, tài liệu chung ở `tai-lieu/`.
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
- `nhan-vat/xem/26-nhan-vat-luoi-map.png`: nhân vật và trang phục chuẩn trên lưới map.
- `sinh-vat/nguon/sheet-ca-rac.webp` và `sinh-vat/xem/24-sinh-vat-that.png`: sinh vật chuẩn.
- `nhan-vat/nguon/sheet-non.webp`, `nhan-vat/nguon/sheet-khan-dong.webp`: đồ đội đầu chuẩn (mỗi hàng 3 cột: xuống, trái, lên).
- Game (`index.html`) và `gui/xem/xem-bo-gui.png`: GUI chuẩn (bộ khung, nút, icon, chữ ở mục 8).
- `gui/the-share/share-the-ca.html`, `gui/the-share/share-loa-phuong.html`: hai mẫu thẻ share.
- `tai-lieu/anh-chuan/nen-avatar-style-goc.webp`: nền gốc ban đầu, mốc màu và góc nhìn.

Khi sinh ảnh bằng AI (GPT Image), luôn đưa ảnh chuẩn liên quan vào làm ảnh tham chiếu.

## 3. Phong cách chung (mọi asset)

- Pixel 2D chibi, nhìn chéo từ trên xuống (góc 3/4) như phòng câu của Avatar (TeaMobi).
- Cả cảnh chung một lưới pixel: lưới map 960x540 ô cho một màn, 1 ô = 1672/960 px thế giới, phóng nguyên lần lên màn hình; người cao khoảng 57 ô và 1 pixel nhân vật = 1 ô map.
- Pixel sắc như ben-dua (`tai-lieu/tham-khao/ben-dua/bao-cao.md`) nhưng nét hơn một chút: lưới đều, alpha cứng (0 hoặc 255), không dither, không làm mờ, bảng màu dùng chung cho cả nhóm asset.
- Các kiểu đã bị loại, không làm lại: pixel hoá lại ảnh vốn đã là pixel, ép bảng màu riêng cho từng ảnh (cỏ thành đốm cam), phóng không nguyên lần (răng cưa), "pixel mềm", nhân vật vẽ từng khung kiểu "nhân vật A", lưới 640x360.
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

- Game chỉ có một thân nhân vật dựng bằng rig ghép mảnh: đầu chiếm hơn nửa chiều cao, mắt bầu dục nâu đậm, má hồng, miệng cười nhỏ.
- Nam và nữ chỉ khác kiểu tóc; mọi món đồ phải mặc được cho cả hai.
- Hướng: xuống, trái, lên; hướng phải là lật hướng trái.
- Tư thế: `dung`, `di`, `quang`, `cho`, `can`, `keo`, `gioCa`; món mới phải đúng ở cả 3 hướng và 7 tư thế.
- Ô đồ: `toc`, `ao`, `quan`, `dep`, `non`, cộng lớp mặt `mat`; thứ tự vẽ trên cùng một xương: `quan`, `ao`, `dep`, `mat`, `toc`, `non`.
- `PIXEL = 1672/960` px thế giới mỗi pixel nghệ thuật, ghi vào `nhan-vat/anh/rig.json` trường `"pixel"`; muốn đổi độ nét thì sửa `PIXEL` rồi dựng lại, không sửa tay từng mảnh.
- Mảnh dựng từ ảnh gốc độ phân giải cao rồi thu thẳng về lưới; mọi màu ánh xạ về bảng màu nhân vật dùng chung, alpha cứng, viền ngoài kín 1 ô `#3F2E2B`, mặt vẽ thẳng trên lưới.
- Họa tiết mảnh (lưới, viền kim tuyến, khuy, đường may, ranh hai mảng vải) vẽ thẳng trên lưới SAU khi thu nhỏ: mỗi nét liền 1 ô, không vẽ to rồi thu nhỏ (sẽ vỡ thành chấm).
- Màu vải bão hoà, ấm; viền kim tuyến vàng `#F0C254`; trắng lụa `#F6F2E8`, không dùng trắng tinh cho mảng lớn.
- Không đưa nhân vật có bản quyền vào bản phát hành; đồ người nhện chỉ để thử.

## 5. NPC

- NPC là nhân vật rig mặc bộ đồ riêng, không vẽ sprite riêng, không vẽ người vào ảnh map.
- Mọi thông tin NPC (tên, bộ đồ, vai, chợ, lời thoại) ở `npc/du-lieu.json`; JSON của map chỉ giữ vị trí, hướng, việc.
- Đồ riêng của NPC không bán cho người chơi và không mặc cho người câu giả.

## 6. Sinh vật và vật phẩm

Chi tiết: `sinh-vat/README.md`, `vat-pham/README.md`.

- Dữ liệu mọi sinh vật (tên, độ hiếm, map, loại nước, cỡ cm, giá, hành vi, câu meme, cách dựng ảnh) ở một nguồn: `sinh-vat/du-lieu.json`; vật phẩm (cần, skin, mồi, vật liệu, giá trang phục, bạn đồng hành) ở `vat-pham/du-lieu.json`.
- Sheet AI giống `sinh-vat/nguon/sheet-ca-rac.webp`: nhìn ngang, đầu quay sang phải, viền nâu đậm dày, vảy và vây 2-3 tông.
- Sinh vật tưởng tượng có mắt to, biểu cảm hoặc phụ kiện hài; loài có thật vẽ đúng dáng, màu, hoa văn, vây, râu như ngoài đời, không phụ kiện hài; rác là đồ vật Việt quen thuộc.
- Mỗi sinh vật có bản trong cảnh (cá giơ trên đầu, thu về cỡ ô map) và bản GUI x1 (sprite pixel, bảng màu chung, viền 1 px `#2A1A14`), cộng bóng một màu `#16262C` cho mục chưa mở.
- Bảng màu chung chỉ được nối thêm màu ở cuối để sprite cũ không đổi pixel; atlas chỉ nối khung mới, giữ toạ độ khung cũ.
- Hoa văn, râu, mắt, môi mảnh đặt tay trên lưới x1: nét liền 1 ô, đốm khối đặc, không chấm vụn.
- Cỡ x1: cá 42-62 px (cá thân dài tới 72 px), rác 24-38 px, cần câu 66 px.
- Biến thể màu làm bằng code, không vẽ thêm.
- Mỗi con có tên tiếng Việt (vui, chơi chữ với con tưởng tượng; tên thật với loài có thật), độ hiếm (Rác, Thường, Khá, Hiếm, Quý, Huyền Thoại, Thần Thoại), cỡ cm, map, hành vi khi câu và câu meme.

## 7. Map

Chi tiết lưới, cách vẽ, định dạng JSON, lệnh dựng: `map/README.md`; thiết kế các map và cách đi giữa map: `tai-lieu/thiet-ke/thiet-ke-game.md`.

- Quy trình bắt buộc: phác thảo layout trước (sơ đồ khối màu có nhãn nhìn từ trên xuống, `map/phac-thao/`), người dùng duyệt rồi mới dựng map thật.
- Map vẽ thẳng pixel trên lưới ô (AI vẽ pixel rồi bắt lưới, sửa nét trên lưới bằng code), không vẽ mịn rồi thu nhỏ.
- Map có hồn nhưng thoáng: đủ cho 20-30 người cùng đi lại và đứng câu; cây cối dồn ra rìa và sau nhà, đồ nhỏ gom thành cụm có ý nghĩa, chi tiết nền vừa phải; giảm chứ không xoá sạch.
- Không có hình người vẽ sẵn trong map (người chèo đò, khách...): chỉ NPC do game đặt; con vật (trâu, gà, vịt, chó, cò) được có.
- Câu cá: đứng ở chỗ đi được, chân cách mép nước không quá 30 ô là câu được; không có chỗ câu cố định.
- Map rộng hơn màn hình, camera bám nhân vật, dừng ở mép map; màn rộng hơn thì thấy thêm map, không dải đen.
- Một nền bake cắt mảnh tối đa 512x512 ô, vật riêng xếp theo y và mờ khi người đi sau; vùng đi được, nước, cổng là đa giác trong JSON, không phải ảnh.
- Lối đi chính liền mạch, rộng ít nhất 90 ô; mép map không phải cổng thì chặn bằng cảnh vật, không tường vô hình.
- Mặt nước có bờ viền rõ; gợn nước là các gạch trắng ngắn.

## 8. GUI

Chi tiết bộ khung, icon, lệnh dựng: `gui/README.md`.
Bản GUI cũ (bảng giấy bo tròn mịn, chip viên thuốc, nút phẳng, chữ chỉ dùng font tròn) bị chê đơn điệu, không quay lại kiểu đó.

Khung, nút, thanh:

- Vẽ bằng code (`gui/cong-cu/gui_kit.py`, ra `gui/anh/khung/`), không vẽ bằng AI vì cắt 9 mảnh cần mép đều từng pixel.
- 1 pixel nghệ thuật = 1 px ảnh; CSS phóng nguyên lần bằng `border-image` với `image-rendering: pixelated`.
- Chất liệu làng quê, mỗi chất liệu một vai:
  - Gỗ đinh tán `khung-go`: bảng HUD, bảng bên (tủ đồ).
  - Gỗ mỏng `khung-go-mong`: bảng nhỏ (thẻ người chơi, chọn mồi, báo cá).
  - Tre buộc dây đay `khung-tre`: hộp thoại.
  - Giấy dó `khung-giay`: ô, dòng trong hộp thoại; viền vàng `khung-vang` (ô HUD là `o-vang`) cho thứ đang chọn.
  - Gỗ tối trong mờ `khung-toi`: chat, gợi ý, chú thích, ô tiền.
  - Sơn mài đỏ viền vàng `khung-do`: loa phường, phần thưởng.
  - Ruy băng đỏ `ruy-bang`: tiêu đề hộp thoại, kèm icon cỡ 20 bên trái chữ.
- Nút nào cũng có gờ dày phía dưới và tụt xuống khi bấm; nút tròn câu đổi màu theo bước (cam để câu, gỗ khi chờ, đỏ nhún khi cần giật, xanh lá khi kéo).
- Lớp CSS dùng chung ở `game/gui-pixel.css`; màn mới dùng lại các lớp này, không tự làm khung bằng `border-radius`, viền CSS hay bóng mờ.

Icon:

- Nguồn là các sheet AI trong `gui/nguon/`; dựng ra `gui/anh/icon/<tên>-{12,20,32}.png` (12 đi kèm chữ, 20 cho nút HUD và tiêu đề, 32 cho ô lớn), phóng nguyên lần.
- Icon mới: sinh thêm sheet cùng kiểu với `gui/nguon/sheet-icon.webp` làm tham chiếu.

Chữ:

- Chữ GUI là chữ vector vẽ đúng độ phân giải màn, không vẽ thành bitmap rồi phóng (kiểu chữ pixel cắt ngưỡng đã bị chê vỡ nét, khó nhìn, không quay lại).
- Baloo 2 800 cho tiêu đề, nhãn nút, chip, tên vật phẩm; Nunito 900 cho tên và số; Be Vietnam Pro cho chữ dài (mô tả, tin, lời thoại).
- "Chút pixel" nằm ở viền cứng và bóng đặc lệch xuống (blur 0, dày nguyên px thiết bị: chữ nhỏ 1, tiêu đề 2); nhãn nhỏ (nhãn nút HUD, tên trên đầu, chữ bay) viền mảnh để nét chữ thoáng; chi tiết ở `gui/README.md` mục Chữ.
- Dấu tiếng Việt phải đọc rõ ở cỡ nhỏ nhất (điện thoại ngang); font pixel sẵn có thiếu hoặc nát dấu nên không dùng.

Màu và bố cục:

- Màu và font lấy từ `game/tokens.css`; màu ngoài token chỉ được là sắc sáng, tối của một token, màu nhận diện của một mẫu thẻ có sẵn hoặc bảng màu chất liệu trong `gui_kit.py`.
- Độ hiếm luôn dùng `--r-rac`, `--r-thuong`, `--r-kha`, `--r-hiem`, `--r-quy`, `--r-huyen-thoai`, `--r-than-thoai`.
- HUD bốn góc: trên trái thẻ người chơi, giữa trên loa phường, trên phải bảng tiền và 8 nút icon, dưới trái chat và gợi ý, dưới phải nút mồi và nút câu.
- Bảng đặt ở rìa, gọn; không che lối đi và mặt nước.
- Hình trong GUI: sinh vật và vật phẩm là sprite x1 phóng nguyên lần; nhân vật là ảnh ghép từ rig.
- Thẻ share: 360x450 px CSS, xuất gấp 3 (1080x1350).
- Cấm kiểu "AI slop": kính mờ, gradient neon, bảng tối kiểu dashboard, bóng mờ lan, khung bo tròn không viền.
- Chữ tiếng Việt, giọng vui, gần gũi; không dùng em dash, dùng "-" hoặc ":".

## 9. Code game

Chi tiết module, tham số, lưu tiến trình: `game/README.md`.

- Game là web chạy được trên điện thoại: mọi màn hình phải vừa, không dải đen; tối ưu tải và bộ nhớ.
- Vẽ theo lưới ô: camera, vật, nhân vật, phao, dây làm tròn về ô, hệ số phóng nguyên.
- Dữ liệu đọc từ `du-lieu.json` của từng phần, không chép cứng số liệu vào code.
- Chơi nhiều người thật (server) làm sau; hiện dùng người câu giả (`?nguoi=N`) để thử độ thoáng.

## 10. Kiểm tra trước khi giao

- Chạy thật trong trình duyệt ở cỡ cửa sổ thật (ví dụ 1568x712 màn 125%, 1920x970, điện thoại ngang 844x390 DPR 3): mọi hướng, tư thế, trạng thái liên quan; soi phóng to.
- Không được lộ: khe hở khớp, đồ xuyên chân, viền đen tuyền, mép răng cưa hoặc nhoè khác nền.
- Không có lỗi JS; mọi ảnh tải được.
- GUI: chữ nét ở mọi cỡ màn, icon và khung hiện đúng bội số nguyên px thiết bị, ruy băng và nút đóng không bị cắt.
- Script dựng chạy lại được và ra đúng đầu ra.
- Cập nhật `README.md` của phần đã sửa; thay ảnh duyệt cũ trong `xem/` bằng ảnh mới; xoá file tạm.
- Commit không ghi agent làm đồng tác giả.
