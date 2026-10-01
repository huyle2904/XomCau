# Báo cáo vẽ map đợt 1: thư viện vật, Bến Ông Ba, trang chạy thử

Ngày: 2026-10-01.
Phạm vi: mục 6 "Vẽ map" đợt 1 của `06-thiet-ke/ke-hoach-3-map.md`.

## 1. Đã làm gì

- Sinh 8 sheet AI bằng GPT Image, lần nào cũng đưa `02-asset-goc/nen-avatar-style-goc.webp` làm ảnh tham chiếu, lưu ở `02-asset-goc/map/`.
- Viết `src/map_xom.py`: chạy `python src/map_xom.py` thì xoá rồi tạo lại toàn bộ `03-asset-xu-ly/map/` (khoảng 40 giây, không cảnh báo).
- Dựng map Bến Ông Ba 2508x1411 px thế giới theo mục 1.1 và 5.3: nền bake cắt 6 mảnh, 97 vật đứng, 4 bảng, dữ liệu va chạm, nước, chỗ câu, NPC, cổng.
- Làm map đích tạm `ao-lang` (trống, `trangThai: pending`) để thử cổng, trang hiện biển "Đang làm".
- Viết trang chạy thử `src/man-hinh/22-map-chay-thu.html` và `src/man-hinh/map-chay-thu.js` (PixiJS 8.21, rig nhân vật dùng lại `rig-nhan-vat.js`).
- Xuất ảnh tổng `04-man-hinh/22-map-ben-ong-ba.png` và clip `04-man-hinh/22-map-ben-ong-ba.mp4` (43 giây: đi tới Ông Ba, ra sau nhà, đi vòng, câu thử ở cầu ao, bật lớp gỡ lỗi, qua cổng sang "Đang làm").

Đầu ra của `src/map_xom.py`:

| File | Nội dung |
| --- | --- |
| `vat/atlas-0.webp` | thư viện vật dùng chung, một trang 2013x987 webp không mất dữ liệu |
| `vat/atlas.json` | bảng kê từng vật: `trang`, `khung`, `neo`, `chan`, `mo`, `vungMo`, `nguon`, `anhThamChieu`, `rong`, `cao` |
| `chat-lieu/*.png` | 8 ô chất liệu liền mạch đã xử lý (cỏ a, cỏ b, đất, nước, ván gỗ, đá lát, cát, bùn) |
| `nen/ben-ong-ba-<cột>-<hàng>.webp` | nền Bến Ông Ba cắt mảnh 1024 |
| `ben-ong-ba.json` | dữ liệu map theo mục 4.4 và kiểu `Map`, `Cong` của `chuyen-map.md` |
| `ao-lang.json` | map đích tạm, trống |
| `xem-thu-vien.png` | ảnh xem mọi vật cạnh người cao 100 px, kèm tên và cỡ |

## 2. Cách làm vật

- Sheet AI nền trong suốt, lưới đều, mỗi ô một vật, không chữ, không bóng dưới chân; bảng gỗ để trống mặt.
- Mỗi vật đi đúng đường của cảnh: `extract_sprites` tách ô, `nang_vung_toi` nâng vùng tối về nâu than, `thu_nho_khop_nen` thu về cỡ thế giới (BOX trên kênh đã nhân alpha, chừa 3 px, Gauss 0,45).
- Không làm nét lại, không ép bảng màu, không thêm viền.
- Cỡ thế giới khai báo trong `SHEETS` của `src/map_xom.py` theo bảng 5.2 (theo chiều cao hoặc chiều rộng tuỳ vật), rồi đặt cạnh người 100 px trong `xem-thu-vien.png` để soát.
- Neo là giữa đáy phần đặc của vật; hộp chặn `chan` khai báo theo (rộng, sâu, lệch x) quanh neo, vật hai chân (cổng làng, nhà sàn) có nhiều hộp.
- Vật cao có cờ `mo`; `vungMo` là hộp thân vật quanh neo, trang dùng để biết nhân vật có bị che không.
- Gom atlas bằng xếp kệ theo chiều cao, trang tối đa 2048x2048 (hiện vừa một trang); không dùng `pack_atlas` có sẵn vì hàm đó cố định rộng 256 px và không có bảng kê neo, chặn.
- Hoa, cỏ, sỏi, đá viền ao, lá sen là nhóm `tri`: chỉ dùng để bake vào nền, không vào atlas.

## 3. Cách làm nền

- Ô chất liệu: cắt từ 2 sheet chất liệu AI, thu nhỏ BOX rồi Gauss 0,45 như vật, làm liền mạch bằng cách trộn với bản dịch nửa ô (trọng số cosin), chỉnh màu trung bình về mốc đo trên nền chuẩn (cỏ `#79C949`, nước `#3CBBF0`).
- Cỏ bị giảm tương phản chùm cỏ in sẵn còn một nửa và trộn hai biến thể theo mảng nhiễu thấp tần, nên nền phẳng 2-3 tông như nền chuẩn và không lộ lặp.
- Đất bị giảm chấm sỏi, vết nứt và độ bão hoà để lối đất đọc như mảng phẳng.
- Hình dạng khai báo bằng số trong `src/map_xom.py` (`DUONG_CHINH`, `DUONG_AO`, `SAN_BEN`, ao siêu elip `AO_C`, cầu ao `BE_THAN`, mương ở mép dưới).
- Mép giữa hai chất liệu tính bằng khoảng cách có dấu cộng nhiễu mịn, chuyển mềm 3 px, nên có răng cưa tự nhiên; mép trong lối đất tối nhẹ.
- Bờ ao là bờ đất ướt rồi chuỗi đá xám xoay theo tiếp tuyến đường viền (bỏ chỗ cầu ao); nước có vệt tối dưới bờ.
- Cầu ao vẽ vào nền: bóng trên mặt nước, mặt đứng gỗ tối, ván lát, viền nâu than.
- Bóng đổ của mọi vật đứng là elip mờ nâu than lệch xuống phải, bake vào nền.
- Hoa, cỏ, sỏi rải bằng hạt ngẫu nhiên cố định, mỗi ô lưới một hình, tránh lối, sân, bờ ao và chân vật; thêm chùm cỏ dọc mép lối và hoa quanh gốc bụi.
- Mảnh nền là webp chất lượng 94.

So artstyle với nền chuẩn (ảnh tổng, ô 4 và ô 11-13):

- Độ nét đo bằng tỉ lệ Laplacian/gradient ở mép trên khung 1672x941: nền chuẩn 0,198, Bến Ông Ba 0,190.
- 1% pixel tối nhất: nền chuẩn sáng 46/255, Bến Ông Ba 62/255; không có đen tuyền.
- Màu cỏ, nước, gỗ, rơm, đá viền cùng họ với nền chuẩn; viền vật là nâu than dày như cây, bụi, ghế của nền chuẩn.

## 4. Map Bến Ông Ba

- Cỡ 2508x1411 px thế giới; khung mặc định thấy 1672x941.
- Spawn (1130, 706) giữa map hơi về trái, quay mặt xuống, cạnh bảng 1.
- Nhà lá Ông Ba ở trái trên; Ông Ba đứng ở hiên (470, 676), cách spawn khoảng 660 px (nửa màn), thấy ngay khi vào.
- Ông Ba đặt bằng bộ đồ mục 3 (`toc-ong-ba`, `ao-ba-ba-nau`, `quan-dai-den`, `dep-lao-xanh`, `non-la`); rig hiện đã có đủ món nên không phải dùng bộ tạm (trang vẫn tự rơi về bộ tạm từng ô nếu rig thiếu món).
- Ba bảng gỗ hướng dẫn cùng một hình `bang-go-huong-dan`: bảng 1 cạnh spawn, bảng 2 ở đầu cầu ao, bảng 3 ở lối ra; thêm `bang-chi-duong-go` cạnh cổng.
- Ao nhỏ khoảng 640x370 viền đá, lá sen và sen hồng; cầu ao gỗ hình chữ T đâm ra giữa ao, đầu cầu rộng 320 px, có 3 vùng `choCau` (trái, phải, mép nam) đủ 3-4 người đứng câu; bờ ao còn lại không câu được (vùng đi được chừa vành 34 px quanh ao).
- Lối đất rộng khoảng 148 px chạy ngang từ sân nhà qua spawn ra cổng tre đầu xóm ở mép phải (hai trụ tre) có bảng chỉ đường; cổng `phai` chạm 0,35 giây sang `ao-lang`.
- Mép trên và hai bên chặn bằng bụi tre, chuối, bụi hoa; mép dưới là mương nước cùng hàng bụi thấp, hàng rào tre; không có tường vô hình lộ ra.
- Trang trí dày ở rìa và quanh nhà (bồ rơm, ghế nhựa đỏ, lu nước, ghế băng, hàng rào tre, lờ đan, xô gỗ, cọc gỗ, cỏ lau), thưa ở lối và cầu ao.
- Vùng đi được là một khối liền (5961 ô lưới 16 px, 1 thành phần liên thông); từ spawn tìm được đường tới Ông Ba, cả 4 bảng, cả 3 chỗ câu và cổng.

## 5. Trang chạy thử

`http://127.0.0.1:8765/src/man-hinh/22-map-chay-thu.html` (query `?map=`, `?tay=1` chạy tay bằng `xomMap.step`, `?fps=1`).

- Nền mảnh có cull: chỉ giữ texture các mảnh giao khung nhìn cộng `baoTruoc` 400 px, mảnh ra ngoài quá 3 giây thì `Assets.unload`.
- Vật và NPC xếp theo y của chân; vật ngoài khung bị ẩn; vật `mo` mờ còn 0,45 bằng alpha khi nhân vật đi ra sau, không filter.
- Đi bằng WASD hoặc mũi tên (8 hướng, 135 px/giây, trượt dọc vật cản) và bấm chạm (A* lưới 16 px, làm thẳng đường, bấm chỗ cấm thì kéo về ô đi được gần nhất, bấm mặt nước thì đi tới chỗ câu gần nhất rồi quăng).
- Va chạm 5 điểm quanh chân theo `diDuoc`, `chan`, hộp chặn vật và NPC.
- Camera bám tức thì, kẹp mép; độ phóng = max(góc nhìn x cơ sở, rộng khung / rộng map, cao khung / cao map), cơ sở = max(rộng khung / 1672, cao khung / 941); thanh "Góc nhìn" 75-200%.
- Cổng chạm 0,35 giây có vòng đếm, mờ 0,25 giây, tải map đích, đặt ở `spawn` của cổng đối ứng, sáng lại; map pending hiện "Đang làm".
- Đứng ở chỗ câu: Space hoặc nút "Quăng" thì phao bay vòng cung xuống vùng `nuoc`, nhấp nhô, có dây và sóng loang; bấm lại là cất cần.
- Gợn nước gạch trắng ngắn vẽ bằng một `Graphics` trong vùng nước trong khung.
- Phím G (hoặc nút G) bật lớp gỡ lỗi: đi được, chặn, nước, chỗ câu, cổng, điểm chân.
- API `window.xomMap` (step, phim, diToi, datViTri, datGocNhin, goLoi, cau, chuyenMap, anNhanVat, trangThai, thongKe, diDuocTai, timDuong, danhSachDich, logLoi) dùng để kiểm tra và chụp ảnh.

## 6. Đã kiểm tra

- `python src/map_xom.py` chạy sạch, tạo lại đủ thư mục.
- Trang không lỗi JS, `xomMap.logLoi` rỗng ở 1672x941, 1280x720 và 844x390; mọi ảnh tải được.
- Trên dữ liệu cuối, đi bằng phím từ 50 điểm ngẫu nhiên và bấm đi tới 12 đích ngẫu nhiên (8 966 vị trí chân; bản dữ liệu trước đó thêm 100 lượt, 16 272 vị trí): một script Python độc lập đọc lại JSON và atlas, xác nhận không lần nào chân nằm ngoài `diDuoc`, trong mặt nước hay trong hộp chặn của nhà, cây, hàng rào, NPC.
- Ra sau nhà lá: nhà mờ 0,45; ra sau cây bàng: cây mờ 0,45; đứng trước thì đặc lại.
- Camera đứng ở 4 góc: biên khung (0, 0, 1672, 941), (836, 0, 2508, 941), (0, 470, 1672, 1411), (836, 470, 2508, 1411), đúng mép map.
- Quăng phao từ cả 3 chỗ câu trên cầu ao; đứng ngoài chỗ câu thì nút ẩn và Space không quăng.
- Cổng phải: vòng đếm hiện, sau 0,35 giây chuyển sang `ao-lang`, hiện "Đang làm"; đi trái vào cổng `trai` của map tạm thì quay về.
- Ảnh DPR 1 và ảnh soi x3 ở `04-man-hinh/22-map-ben-ong-ba.png`.

## 7. Số đo tối ưu điện thoại (mục 4.6)

| Mục | Số đo | Ngân sách |
| --- | --- | --- |
| Nền Bến Ông Ba tải về | 6 mảnh, 330 KB | khoảng 2,5 MB |
| Thư viện vật tải về | 1 trang atlas 1,29 MB + bảng kê 11 KB | khoảng 3 MB |
| Dữ liệu map | 15 KB | |
| Ảnh lớn nhất | 2013 px (trang atlas) | 2048 px |
| Bộ nhớ ảnh GPU ước tính | 21,7 MB (nền 13,5 + atlas 7,6 + rig) | dưới 64 MB |
| Vật trong khung (1672x941) | khoảng 57/101 hiện, phần còn lại bị cull | |

FPS đo trong Chromium không giao diện, giả lập điện thoại ngang 844x390 DPR 2, chạy thật bằng `requestAnimationFrame` trong 6 giây:

| Trạng thái | CPU thường | CPU chậm 4 lần |
| --- | --- | --- |
| Đứng yên | 99,9 fps | 95,0 fps |
| Đang đi (camera cuộn) | 95,8 fps | 90,9 fps, khung p95 20 ms |
| Một bước logic (`step`) | 0,23 ms | 1,45 ms trung bình, p95 3,6 ms |

Chrome không giới hạn khung theo màn hình khi chạy không giao diện nên số fps trên 60 chỉ cho biết còn dư nhiều; GPU máy đo là GPU máy bàn, chưa đo trên điện thoại thật.

## 8. Thư viện vật

37 vật trong atlas (cỡ là phần đặc, px thế giới):

| id | Cỡ | mo | Dùng ở |
| --- | --- | --- | --- |
| `nha-la-ong-ba` | 470x302 | có | Bến Ông Ba |
| `nha-ngoi-do` | 440x244 | có | Ao Làng (dãy nhà ngói) |
| `nha-san` | 340x316 | có | Bờ Sông |
| `choi-rom` | 240x177 | có | Ao Làng (chợ cá Bà Năm) |
| `cong-lang-ngoi` | 340x234 | có | Ao Làng |
| `cay-dua` | 371x390 | có | mọi map |
| `cay-bang` | 363x335 | có | mọi map |
| `cay-xoai` | 360x330 | có | Ao Làng |
| `cay-ban` | 307x300 | có | Bờ Sông |
| `dua-nuoc` | 211x190 | có | Bờ Sông |
| `cay-chuoi-1`, `cay-chuoi-2` | 202x195, 194x185 | có | mọi map |
| `bui-tre-1`, `bui-tre-2` | 232x265, 219x232 | có | mọi map (chặn mép) |
| `cot-loa-phuong` | 178x250 | có | Ao Làng |
| `gieng-lang` | 104x116 | có | Ao Làng (giếng bí mật) |
| `tru-cong-tre` | 73x140 | có | Bến Ông Ba (cổng tre) |
| `bui-hoa-trang`, `bui-hoa-hong`, `bui-xanh` | khoảng 92x86 | | mọi map |
| `hang-rao-tre-1`, `hang-rao-tre-2` | 102x70 | | mọi map |
| `xuong-ba-la` | 290x177 | | Bờ Sông |
| `luc-binh` | 86x77 | | Bờ Sông |
| `ghe-bang-go` | 112x48 | | Ao Làng |
| `ghe-nhua-do` | 31x27 | | Ao Làng |
| `bang-go-huong-dan` | 71x84 | | 3 bảng hướng dẫn |
| `bang-chi-duong-go`, `bang-chi-duong-mui-ten` | 75x92, 80x90 | | bảng chỉ đường ở cổng |
| `bang-mai-rom` | 106x92 | | bảng tin làng |
| `lu-nuoc` | 54x52 | | quanh nhà |
| `bo-rom` | 74x73 | | quanh nhà, chòi |
| `lo-dan`, `xo-go` | 62x49, 29x36 | | bờ ao, bến |
| `coc-go`, `coc-go-doi` | 36x62, 53x66 | | cầu ao, bến gỗ |
| `cay-lau` | 83x78 | | bờ ao, bờ sông |

16 hình trang trí chỉ để bake vào nền: `hoa-trang`, `hoa-vang`, `hoa-hong`, `cum-hoa`, `co-sang`, `co-dam`, `co-ba-tro`, `co-mep-loi`, `soi`, `da-vien-1`, `da-vien-2`, `da-vien-3`, `da-goc`, `la-sen-lon`, `la-sen-nho`, `sen-hong`.

8 ô chất liệu: cỏ a, cỏ b, đất đỏ, nước, ván gỗ, đá lát, cát, bùn (đá lát, cát, bùn chưa dùng ở Bến Ông Ba, để cho Ao Làng và Bờ Sông).

## 9. Chỗ còn yếu

- Nhà lá rộng 470 px, hơi quá mốc 340-440 vì ảnh AI nhà dẹt; để cao đạt 300 px thì phải rộng 470, cửa nhà cao khoảng 110 px (mốc 120-130).
- `nha-ngoi-do` cao 244 px, thấp hơn mốc 300-380; chưa dùng ở đợt này, đợt 2 nên sinh lại nhà ngói cao hơn hoặc thu theo chiều cao.
- Cổng tre đầu xóm chỉ là hai trụ tre đơn, chưa có xà ngang hay mái; đọc được là lối ra nhờ bảng chỉ đường và lối đất, nhưng chưa có dáng "cổng".
- Mương ở mép dưới là nước phẳng có vệt bờ, chưa có viền cỏ, lục bình hay gợn riêng nên hơi trơn so với ao.
- Cầu ao vẽ bằng script từ ô ván gỗ, mặt đứng còn đơn giản (một mảng gỗ tối); nhìn gần vẫn ra chất gỗ nhưng ít chi tiết hơn vật AI.
- Lớp nước động mới có gạch gợn trắng; lá sen, sen hồng đang tĩnh trong nền.
- Độ phóng mặc định 100% trên điện thoại ngang 844x390 thu cảnh về 0,5 lần, nhân vật còn cao khoảng 50 px màn hình; đọc được nhưng nhỏ, nên cân nhắc mặc định 115-125% trên màn hẹp.
- FPS mới đo bằng giả lập trên máy bàn; chưa đo trên điện thoại thật.
- Atlas lưu không mất dữ liệu (1,29 MB); nếu cần nhẹ hơn có thể dùng webp có mất dữ liệu cho kênh màu khi thư viện lớn lên.

## 10. Đề xuất cho đợt 2

- Dùng lại `src/map_xom.py`: tách khai báo bố cục mỗi map thành một hàm như `bo_cuc_vat` và `map_ben_ong_ba`, giữ chung phần ghép nền và atlas.
- Ao Làng: thêm lối đá lát vòng ao (ô `da-lat` đã có), viền đá xám như nền chuẩn bằng `chuoi_da`, sinh thêm 2-3 nhà ngói cao hơn và biến thể mái nâu bằng code.
- Bờ Sông: mép bờ cong bằng khoảng cách có dấu như ao, bãi cát và bãi bùn bằng ô `cat`, `bun`, bến gỗ dài vẽ vào nền như cầu ao.
- Sinh lại cổng tre đầu xóm có xà ngang và mái lá nhỏ, dùng cho cổng giữa Bến Ông Ba và Ao Làng ở cả hai phía.
- Thêm lớp `nuoc-dong`: lá sen đung đưa, lục bình trôi, chuồn chuồn, dùng chung một `Graphics` hoặc vài sprite atlas.
- Nối cổng ba map thật, tải trước map kề khi tới gần cổng và bỏ map cũ khỏi bộ nhớ.
- Đo FPS và bộ nhớ trên một điện thoại Android tầm trung thật.
