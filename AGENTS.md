# Xóm Câu: luật thiết kế hình ảnh

File này là luật bắt buộc mỗi khi thiết kế thêm sinh vật, trang phục, map hoặc GUI cho Xóm Câu.
Phong cách đã chốt: asset mới phải trông như do cùng một người vẽ với các ảnh chuẩn ở mục 1.
Nếu yêu cầu mới trái với luật ở đây thì hỏi lại người dùng trước khi làm.
Cách làm việc bằng omp và Orca (terminal chính giao việc cho các terminal con), trạng thái hiện tại và bước tiếp theo: `07-quy-trinh-agent/`.

## 1. Ảnh chuẩn (so mọi thứ với các file này)

- `02-asset-goc/nen-avatar-style-goc.webp`: nền chuẩn 1672x941, quyết định góc nhìn, bảng màu, độ nét và tỉ lệ.
- `02-asset-goc/sheet-nhan-vat-4-huong.webp`: nhân vật chuẩn (2 hàng nam, nữ x 4 cột xuống, trái, phải, lên).
- `02-asset-goc/sheet-ca-rac.webp`: sinh vật và rác chuẩn (3 cột x 4 hàng).
- `02-asset-goc/sheet-non.webp` và `02-asset-goc/sheet-khan-dong.webp`: đồ đội đầu chuẩn (mỗi hàng 3 cột: xuống, trái, lên).
- `04-man-hinh/20-trang-phuc-moi.png` và `04-man-hinh/19-nhan-vat-nam-nu-tu-do.png`: trang phục mặc trên rig.
- `src/man-hinh/21-gui-xem-truoc.html` và `03-asset-xu-ly/gui/xem-bo-gui.png`: GUI chuẩn (bộ khung, nút, icon, chữ pixel ở mục 7).
- `src/man-hinh/share-the-ca.html`, `src/man-hinh/share-loa-phuong.html`: hai mẫu thẻ share.

Khi sinh ảnh bằng AI (GPT Image), luôn đưa ảnh chuẩn liên quan vào làm ảnh tham chiếu.

## 2. Phong cách chung (mọi asset)

- Pixel 2D chibi, nhìn chéo từ trên xuống (góc 3/4) như phòng câu của Avatar (TeaMobi).
- Chuẩn pixel mới cho asset trong cảnh: pixel art sắc như ben-dua (`05-tham-khao/ben-dua/bao-cao.md`) nhưng nét hơn một chút.
  Lưới pixel đều, alpha cứng (0 hoặc 255), không dither, không làm mờ, bảng màu dùng chung cho cả nhóm asset.
- Nhân vật và đồ đã theo chuẩn này (mục 4); map sẽ dựng lại theo chuẩn này (mục 6); cá trong cảnh (`CA`) vẫn là bản mềm.
- Các kiểu đã bị loại, không làm lại: pixel hoá lại ảnh vốn đã là pixel, ép bảng màu riêng cho từng ảnh (cỏ thành đốm cam), phóng không nguyên lần (răng cưa), xoay tay chân lệch lưới.
- Không đen tuyền: viền và mảng tối là nâu than; 1% pixel tối nhất của nền chuẩn vẫn sáng khoảng 45/255.
- Viền nhân vật và đồ là nâu đậm `#3F2E2B`, dày, bao kín từng mảng.
- Mỗi mảng màu đổ bóng 2-3 tông, sáng phía trên; không gradient mượt kiểu vector, không texture ảnh chụp.
- Hình khối to, tròn, đọc rõ ở cỡ nhỏ; chi tiết hài được khuyến khích (mũ lưỡi trai cho cá trê, kính phi công cho cá rô phi).
- Chủ đề làng quê, sông nước Việt Nam; đồ vật, trang phục, công trình phải quen thuộc với người Việt.
- Ban ngày, màu tươi sáng và ấm; không tông u tối, không pastel nhạt.

Màu đo trên nền chuẩn (dùng làm mốc, không cần khớp tuyệt đối):

| Thứ | Màu |
| --- | --- |
| Viền nhân vật, đồ | `#3F2E2B` |
| Nâu than cho vùng tối | `#362824` |
| Da nhân vật | `#F7A95C` |
| Cỏ, lá cây | `#77C947` |
| Nước | `#3CBBF0` |
| Trời | `#5DC7FD` |
| Lối đá | `#EADBBD` |
| Đá viền bờ ao | `#D7D5D4` |
| Ngói đỏ | `#D94935` |
| Mái rơm | `#F0BE59` |
| Gỗ | `#A66E3C` |

## 3. Xử lý ảnh AI cho khớp nền

Đây là đường xử lý bản mềm, hiện chỉ còn dùng cho cá trong cảnh (`CA`); nhân vật theo mục 4, map theo mục 6.

- Sheet AI phải có nền trong suốt, xếp lưới đều, mỗi ô một vật, không chạm mép ô, không chữ, không khung, không bóng đổ dưới chân.
- Tách sprite bằng `extract_sprites(sheet, cols, rows)` trong `src/xu_ly_sprite.py`.
- Nâng vùng tối bằng `nang_vung_toi` trong `src/nhan_vat_4_huong.py` (`NGUONG_TOI = 100`, nâng về `MAU_SAN = (54, 40, 36)`).
- Thu về cỡ trên nền bằng `thu_nho_khop_nen`: thu nhỏ BOX trên kênh đã nhân alpha, chừa 3 px, làm mềm Gauss `SIGMA = 0.45`.
- Tỉ lệ gốc của mọi thứ trong cảnh: nhân vật nam hướng xuống cao 100 px trên nền rộng 1672 px (`CAO_TREN_NEN`).
- Không làm nét lại, không thêm viền đen, không đổi bảng màu sau bước này.

## 4. Nhân vật và trang phục

- Game chỉ có một thân nhân vật: đầu chiếm hơn nửa chiều cao, mắt bầu dục nâu đậm, má hồng, miệng cười nhỏ.
- Nam và nữ chỉ khác kiểu tóc; mọi món đồ phải mặc được cho cả hai.
- Hướng dùng trong rig: xuống, trái, lên; hướng phải là lật hướng trái.
- Tư thế: `dung`, `di`, `quang`, `cho`, `can`, `keo`, `gioCa`; món mới phải đúng ở cả 3 hướng và 7 tư thế.
- Ô đồ: `toc`, `ao`, `quan`, `dep`, `non`, cộng lớp mặt `mat`.
- Thứ tự vẽ trên cùng một xương: `quan`, `ao`, `dep`, `mat`, `toc`, `non`.
- Mọi món khai báo trong `src/nhan_vat_manh.py`; chạy `python src/nhan_vat_manh.py` để xuất lại mảnh và `rig.json` (thư mục `03-asset-xu-ly/nhan-vat/manh/` bị xoá rồi tạo lại).
- Chuẩn pixel của nhân vật: `PIXEL = 1.5` px thế giới cho mỗi pixel nghệ thuật (người hướng xuống cao khoảng 67 pixel nghệ thuật), ghi vào `rig.json` trường `"pixel"`; rig vẽ phóng nearest theo số này.
- Mảnh dựng từ ảnh gốc độ phân giải cao rồi thu thẳng về lưới nghệ thuật; mọi màu ánh xạ về bảng chung `src/bang-mau-nhan-vat.npy` (khoảng 224-256 màu), alpha cứng, viền ngoài kín 1 ô `#3F2E2B`, mặt (mắt, má, miệng) vẽ thẳng trên lưới.
- Muốn đổi độ nét: sửa `PIXEL` rồi chạy lại script, không sửa tay từng mảnh.

Chọn một trong ba cách làm món mới:

1. Đổi màu món có sẵn: thêm dòng vào `AO`, `QUAN` hoặc `DEP`; `doi_mau` giữ nếp vải và viền.
2. Đồ đội đầu: sinh sheet AI 1 hàng x 3 cột (xuống, trái, lên) giống `sheet-khan-dong.webp`, khai báo trong `NON` (ô theo hướng, hệ số rộng so với đầu, đáy vành theo hướng).
   Tóc chỉ hiện dưới mép vành (`tocHien`); đồ dạng vòng phải lấp lỗ giữa.
3. Đồ ôm người (áo dài, đồ liền thân): vẽ bằng code thẳng lên dáng mảnh thân, tay, chân như `ao_dai` và `do_nguoi_nhen`, không vẽ tay từng khung.
   Nhuộm bằng `nhuom_phang` (giữ sáng tối gốc, viền `#3F2E2B`).
   Họa tiết mảnh (lưới nhện, viền kim tuyến, khuy, đường may, ranh hai mảng vải) vẽ bằng `HoaTiet` thẳng trên lưới nghệ thuật SAU khi thu nhỏ: mỗi nét liền 1 ô, không vẽ ở cỡ lớn rồi thu nhỏ (sẽ vỡ thành chấm).
   Phần nằm sau hai chân (tà sau) là mảnh `thanSau`.
   Món che ô khác khai báo `che` (đồ liền che quần, dép; mũ trùm che tóc, mặt).
   Món phủ kín ảnh nền của xương khai báo `anNen` và xuất với `thay_nen=True` để mép không mỏng đi.

- Màu vải bão hoà, ấm; viền kim tuyến vàng `#F0C254`; trắng lụa `#F6F2E8`, không dùng trắng tinh cho mảng lớn.
- Không đưa nhân vật có bản quyền vào bản phát hành; đồ người nhện chỉ để thử, phát hành phải đổi thành hình tự nghĩ.

## 5. Sinh vật (cá, sinh vật, rác)

- Sheet AI giống `sheet-ca-rac.webp`: nhìn ngang, đầu quay sang phải, viền nâu đậm dày, vảy và vây 2-3 tông.
- Sinh vật hiếm có mắt to, biểu cảm hoặc phụ kiện hài; rác là đồ vật Việt quen thuộc (dép tổ ong, lon móp, điện thoại cục gạch).
- Loài có thật (đợt 3, `06-thiet-ke/bao-cao-ve-sinh-vat-2.md`) vẽ đúng dáng, màu, hoa văn, vây, râu như ngoài đời, không phụ kiện hài, tên là tên loài thật.
- Mỗi sinh vật có hai bản:
  - Trong cảnh (cá bị kéo lên, giơ trên đầu): bản mềm qua mục 3, khai báo trong `CA` của `src/nhan_vat_manh.py`; cá thường rộng 40-60 px trên nền.
  - Trong GUI, thẻ share, sổ cá, gallery: sprite pixel x1 qua `pixelize` với bảng màu chung `src/bang-mau-chung.npy` và viền 1 px `#2A1A14`, kèm bản x4 (NEAREST), bóng một màu `#16262C` cho mục chưa mở trong `03-asset-xu-ly/bong/` và atlas (`pack_atlas`).
  - Bảng màu chung chỉ được nối thêm màu ở cuối (96 màu đầu là bảng gốc `BANG_CU`), để sprite cũ không đổi pixel; atlas chỉ nối khung mới, giữ toạ độ khung cũ.
  - Hoa văn, râu, mắt, môi mảnh đặt tay trên lưới x1 (`SUA_X1` trong `src/xu_ly_sprite.py`): nét liền 1 ô, đốm khối đặc, không để chấm vụn.
- Icon GUI (mục 7) đi đúng đường xử lý của bản GUI này, chỉ khác là ép vừa hộp vuông 12, 20, 32 px.
- Cỡ sprite x1 theo mốc có sẵn: cá 42-62 px (cá thân dài như lìm kìm, chạch, cá da trơn dài tới 72 px), rác 24-38 px, cần câu 66 px.
- Biến thể màu làm bằng code trong `src/dot_bien.py`, không vẽ thêm.
- Nội dung: tên tiếng Việt vui, chơi chữ (Cá Trê Trâu, Kraken Con Chưa Cai Sữa, Cá Bống Của Tấm).
- Mỗi con có độ hiếm (Rác, Thường, Khá, Hiếm, Quý, Huyền Thoại, Thần Thoại), cỡ cm, nơi sống, một hành vi khi câu và một câu meme.

## 6. Map

- Ba map đầu (Bến Ông Ba, Ao Làng, Bờ Sông) và cách dựng: `06-thiet-ke/ke-hoach-3-map.md`; cổng và chuyển map: `06-thiet-ke/chuyen-map.md`.
- Quy trình bắt buộc: phác thảo layout trước (sơ đồ khối màu có nhãn nhìn từ trên xuống, `06-thiet-ke/phac-thao-map/`), người dùng duyệt layout rồi mới dựng map thật.
- Map rộng hơn màn hình, camera bám nhân vật và dừng ở mép map; màn rộng hơn thì thấy thêm map, không cắt mất cảnh, không viền đen.
- Dựng theo lớp: một nền bake cắt mảnh tối đa 1024 px, vật riêng xếp theo y và mờ khi nhân vật đi sau; vùng đi được, nước, chỗ câu, cổng là đa giác trong JSON của map, không phải ảnh.
- Đủ chỗ cho đông người cùng câu: khoảng 30-40 chỗ đứng câu mỗi map, chỗ kề nhau cách khoảng 80 px.
- Cùng góc nhìn và tỉ lệ với nền chuẩn: người 100 px, ghế nhựa đỏ khoảng 31x34 px, ghế băng khoảng 112 px, mái nhà khoảng 113 px, chòi mái rơm khoảng 195 px.
- Mặt nước có bờ viền rõ; gợn nước là các gạch trắng ngắn; lá sen, sen hồng làm điểm nhấn.
- Lối đi liền mạch, rộng ít nhất 140 px, đi hết được mọi chỗ quan trọng; mép map không phải cổng thì chặn bằng cảnh vật, không tường vô hình.
- Hiển thị: phóng nguyên lần theo lưới pixel; trang tĩnh một màn (trang 16) dựng ở cỡ nghệ thuật nhân nguyên lần rồi co vừa màn, phần dư lấp bằng cảnh nối tiếp.
- Kiểm tra bằng cách đi hết mọi lối, qua mọi cổng và câu ở mọi khu câu.

## 7. GUI

GUI là bộ pixel art đồng bộ với cảnh, chuẩn ở `src/man-hinh/21-gui-xem-truoc.html`.
Bản GUI trước (bảng giấy bo tròn mịn, chip viên thuốc, nút phẳng, chữ chỉ dùng font tròn) bị chê đơn điệu, chưa ra chất pixel chibi, không quay lại kiểu đó.

Khung, nút, thanh:

- Vẽ bằng code trong `src/gui_kit.py` (chạy `python src/gui_kit.py`, ra `03-asset-xu-ly/gui/khung/`), không vẽ bằng AI vì cắt 9 mảnh cần mép đều từng pixel.
- 1 pixel nghệ thuật = 1 px ảnh; CSS luôn phóng đúng x2 bằng `border-image` với `image-rendering: pixelated`, border-width bằng slice x 2 (slice ghi ở `SLICE`).
- Chất liệu làng quê, mỗi chất liệu một vai:
  - Gỗ đinh tán `khung-go`: bảng HUD, bảng bên (tủ đồ).
  - Gỗ mỏng `khung-go-mong`: bảng nhỏ (thẻ người chơi, chọn mồi, báo cá).
  - Tre buộc dây đay `khung-tre`: hộp thoại.
  - Giấy dó `khung-giay`: ô, dòng trong hộp thoại; viền vàng `khung-vang` (ô HUD là `o-vang`) cho thứ đang chọn.
  - Gỗ tối trong mờ `khung-toi`: chat, gợi ý, chú thích, ô tiền.
  - Sơn mài đỏ viền vàng `khung-do`: loa phường, phần thưởng.
  - Ruy băng đỏ `ruy-bang`: tiêu đề hộp thoại, kèm icon cỡ 20 bên trái chữ.
- Nút nào cũng có gờ dày phía dưới và tụt xuống khi bấm (bản `-an`): `nut-*` cho nút lớn, `chip-*` cho nút nhỏ, `o-go` cho ô icon HUD, nút đóng đỏ ở góc.
- Nút tròn câu đổi màu theo bước: cam để câu, gỗ khi chờ, đỏ nhún khi cần giật, xanh lá khi kéo.
- Lớp CSS dùng chung ở `src/man-hinh/gui-pixel.css` (`.k-*`, `.nut-chinh`, `.nut-phu`, `.chip`, `.chip-thong-tin`, `.nut-dong`, `.thanh`, `.bong-noi`, `.nhan-hiem`, `.nut-cau`).
  Màn mới dùng lại các lớp này, không tự làm khung bằng `border-radius`, viền CSS hay bóng mờ.

Icon:

- Nguồn là hai sheet AI 4x3 ô: `02-asset-goc/sheet-icon.webp` và `02-asset-goc/sheet-icon-2.webp` (sheet sau sinh bằng GPT Image với sheet đầu làm ảnh tham chiếu).
- `xu_ly_icon` trong `src/gui_kit.py` tách và pixel hoá như sinh vật (mục 5), ra `03-asset-xu-ly/gui/icon/<tên>-{12,20,32}.png`: 12 đi kèm chữ, 20 cho nút HUD và tiêu đề, 32 cho ô lớn.
- Đặt icon bằng `<img class="px" data-k="2">` để `khopPixel` phóng nguyên lần.
- Icon mới: sinh thêm sheet cùng kiểu với `sheet-icon.webp` làm tham chiếu, rồi thêm tên vào `ICON` trong `src/gui_kit.py`.

Chữ:

- Tiêu đề, tên, số là chữ pixel vẽ bằng `src/man-hinh/chu-pixel.js`: gắn `data-px` (`ruy`, `tieu-de`, `ten`, `ten-vang`, `so`, `so-vang`, `lon`, `logo`) rồi gọi `pixelHoa(gốc)` sau khi vẽ HTML.
- Lý do không dùng font pixel: font pixel trên Google Fonts hoặc thiếu dấu tiếng Việt (Pixelify Sans, Silkscreen, Press Start 2P, Jersey, Tiny5) hoặc dấu xấu (VT323).
  Chữ pixel được vẽ từ Baloo 2 800 (tiêu đề) và Nunito 900 (tên, số) ở cỡ nhỏ, cắt ngưỡng alpha 160, thêm viền và bóng 1 px rồi phóng nguyên lần.
- Chữ dài (mô tả, tin, ghi chú) giữ Be Vietnam Pro (400-700) cho dễ đọc; nhãn nút, chip, tên vật phẩm dùng Baloo 2 (700, 800).
- Nhãn nhỏ trên gỗ hoặc trên cảnh (nhãn nút HUD, tên trên đầu, chữ bay khi câu được) dùng chữ viền nâu 2 px bằng `text-shadow` (như `.vien-chu`), không vẽ thành chữ pixel vì sẽ quá rộng.

Màu:

- Màu và font lấy từ `src/man-hinh/tokens.css`; màu ngoài token chỉ được là sắc sáng, tối của một token (như nền thẻ cá theo màu độ hiếm), màu nhận diện của một mẫu thẻ có sẵn (đỏ loa phường `#b3202c`) hoặc bảng màu chất liệu trong `src/gui_kit.py`.
- Màu chính: viền `--vien #2a1a14`, giấy `--giay #f6e7c8`, giấy đậm `--giay-dam #e8d2a6`, gỗ `--go-dam #6b4028`, `--go #94613f`, `--go-sang #c9954f`, nhấn `--vang #f8c24a`, `--cam #ef8a4c`, `--do #d62839`, chữ `--chu #2a1a14`, `--chu-nhat #6b5443`, `--chu-sang #fff6e0`.
- Độ hiếm luôn dùng `--r-rac`, `--r-thuong`, `--r-kha`, `--r-hiem`, `--r-quy`, `--r-huyen-thoai`, `--r-than-thoai`.
- Viền khung, icon, chữ pixel luôn là `#2a1a14`; bóng là nâu trong mờ, không dùng đen.

Bố cục:

- HUD bốn góc: trên trái thẻ người chơi (ảnh, sao cấp, tên, danh hiệu, thanh kinh nghiệm, chỗ đang ở), giữa trên loa phường, trên phải bảng tiền và 8 nút icon có nhãn, dưới trái chat và gợi ý, dưới phải nút mồi và nút câu.
- Bảng đặt ở rìa, gọn; nhiều nút thì xuống dòng chứ không phình rộng (tủ đồ cố định rộng 400 px); không che lối đi và mặt nước.
- Hình trong GUI: sinh vật và vật phẩm là sprite pixel x1 phóng nguyên lần; nhân vật là ảnh ghép từ rig (`anh_xem`), không vẽ riêng.
- Thẻ share: 360x450 px CSS, xuất gấp 3 (1080x1350), theo hai mẫu thẻ cá và tin loa phường.
- Cấm kiểu giao diện "AI slop": kính mờ, gradient neon, bảng tối kiểu dashboard, bóng mờ lan, khung bo tròn không viền.
  Các màn MMO và phòng câu cũ bị loại vì kiểu này.
- Chữ tiếng Việt, giọng vui, gần gũi; không dùng em dash, dùng "-" hoặc ":".

## 8. Kiểm tra trước khi giao

- Chạy thật trong trình duyệt: mọi hướng, mọi tư thế, mọi trạng thái; chụp ở DPR 1 và soi phóng to.
- Không được lộ: vệt sáng ở chỗ giáp tay và thân, khe hở khớp, đồ xuyên chân, viền đen tuyền, mép răng cưa hoặc mép nhoè khác nền.
- Không có lỗi JS; mọi ảnh tải được.
- GUI: mọi `img.px` và chữ `data-px` hiện đúng bội số nguyên cỡ gốc (đo bằng script trong trình duyệt), ruy băng và nút đóng không bị cắt.
- Xuất ảnh tổng hợp có nhãn và clip vào `04-man-hinh/`, cập nhật `index.html`, xoá file tạm.
- Commit không ghi agent làm đồng tác giả.
