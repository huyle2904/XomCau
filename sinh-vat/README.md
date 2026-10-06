# Sinh vật

Mọi cá, con vật, rác câu được trong game: dữ liệu, ảnh GUI (x1, bóng), ảnh trong cảnh, atlas, đột biến, sheet AI gốc và lệnh dựng.
Vật phẩm (cần, skin cần, mèo mướp) nằm ở `vat-pham/`, không nằm ở đây.

## Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `du-lieu.json` | Nguồn duy nhất của mọi sinh vật (138 mục: cá, con vật, rác), game và script Python cùng đọc. |
| `anh/x1/<id>.png` | Bản GUI cỡ thật (sổ cá, chợ, giỏ, thẻ), viền 1 px `#2A1A14`, alpha 0 hoặc 255. |
| `anh/bong/<id>.png` | Bóng một màu `#16262C` alpha 235 cho mục chưa mở. |
| `anh/canh/<id>.png` | Bản trong cảnh (giơ trên đầu khi câu được, NPC câu), đủ 138 mục: diễn viên mềm cắt từ ô sheet như ảnh thẻ, dựng bởi `cong-cu/xuat_the.py`. |
| `anh/atlas/atlas.{png,json}` | Mọi x1 sinh vật gom một ảnh rộng 256 px, JSON kiểu TexturePacker "hash". |
| `anh/dot-bien/<id>--<biến thể>.png` | Ảnh đột biến (gốc, vảy vàng, bạch tạng, phát sáng, nhiễm xạ, pha lê, đỏ Tết), hiện có cá rô đồng và cá chép. |
| `nguon/sheet-ca-rac.webp`, `nguon/sheet-sinh-vat-<n>.webp` | Sheet AI gốc; lưới từng sheet khai ở `SHEET` trong `cong-cu-chung/xu_ly_sprite.py`. |
| `cong-cu/xuat_sinh_vat.py` | Lệnh xuất x1, bóng, atlas; chứa `SUA_X1` và các hàm sửa tay. |
| `cong-cu/dot_bien.py` | Đột biến bằng code (giữ viền, đổi dải màu theo độ sáng, quầng sáng). |
| `xem/23-sinh-vat-xem.html` | Trang duyệt: bảng duyệt, cỡ thật x1 và x2, trong cảnh; lọc theo đợt (`?nhom=4` là 3 con Phố Cầu Son, `?nhom=5` là 10 con Đồi Thông Thác Bạc, `?nhom=6` 6 con lễ hội, `?nhom=7` 2 con khe nứt mới, `?nhom=8` mở rộng lần 1: 19 sinh vật và 25 rác, `?nhom=9` mở rộng lần 2: 12 loài thật và 9 khe nứt). |
| `xem/the-net.png` | Ảnh thẻ nét cạnh x1 của mọi con (138) và vật phẩm, dựng bởi `cong-cu/xuat_the.py`. |
| `xem/mo-rong.png`, `xem/mo-rong-dot-2.png` | Ảnh duyệt hai đợt mở rộng (đợt 8, đợt 9): thẻ nét, x1 phóng x3, ảnh cảnh; dựng lại: `python sinh-vat/cong-cu/xuat_the.py --xem-mo-rong`. Thiết kế ở `tai-lieu/thiet-ke/sinh-vat-mo-rong.md`. |
| `xem/24-sinh-vat-that.png` | Ảnh duyệt chuẩn của 10 loài có thật (đợt 3), x4 cạnh x1. |
| `xem/bang-dot-bien.png` | Bảng xem nhanh các biến thể đột biến. |

## `du-lieu.json`

```json
{ "ca-ro-dong": { "ten": "Cá Rô Đồng", "hiem": "thuong", "map": "ao-lang", "nuoc": ["muong", "ao"], "cm": [8, 22], "gia": 40,
                  "noi": "Ao Làng", "hanhVi": "...",
                  "keo": { "ben": 3.0, "luc": 12, "giay": 42, "nhip": 3.0, "dai": 0.7, "bat": 0.1, "cuaSo": 1.1, "ria": 3 },
                  "meme": "...", "dot": 0,
                  "dung": { "sheet": "sheet-ca-rac.webp", "o": 0, "rongX1": 42, "rongCanh": 44, "xuatLai": false } } }
```

- `hiem`: `rac`, `thuong`, `kha`, `hiem`, `quy`, `huyen-thoai`, `than-thoai`; `map`: `ben-ong-ba`, `ao-lang`, `bo-song`, `pho-cau-son`, `doi-thong-thac-bac`; nhãn hiển thị nằm trong code game.
- `map: "le-hoi"` cộng `le: {"id": "tet"}` (id lễ trong `choi-chung/du-lieu.json`, `nuoc: null`): loài lễ, ra ở mọi vùng nước của mọi map trong dịp đó, Sổ cá có thẻ "Lễ hội" riêng; `goiY` hiện khi chưa mở.
  Hiện có 6 con từ `nguon/sheet-le-hoi.webp` (GPT Image 2, tham chiếu `sheet-ca-rac.webp`): Cá Chép Đỏ Tết (Thường, loài thật) và Bao Lì Xì Ướt (Tết), Bánh Trung Thu Lạc Trăng và Đèn Sao Trôi Sông (Trung Thu), Bánh Tro Trôi Bờ (Đoan Ngọ), Lịch Đầu Năm Ướt (Tết Dương Lịch); rác lễ là đồ Việt quen thuộc, không phụ kiện hài.
- Map trong game (`VUNG` của `game/gui-man.js`, `DUONG.maps` của `game/du-lieu.js`): `ben-ong-ba` (14 con), `pho-cau-son` (22 con: 18 con chuyển từ Ao Làng, Bờ Sông theo `tai-lieu/thiet-ke/thiet-ke-game.md` mục 1.2 với `nuoc` là `ho`, `quanh-dao`, `dai-phun`, `song`, `song-sau`, cộng 3 con mới và Bạch Tuộc Con; 5 con Thường, rác có hai loại nước để loại nước nào cũng có cá Thường và rác), `doi-thong-thac-bac` (11 con); Sổ cá đếm con của ba map này (47 loài) cộng thẻ Lễ hội.
- `ao-lang` (6 con), `bo-song` (14 con) là map tạm gác, đã ẩn khỏi game: con của hai map này không ra ở đâu, giữ dữ liệu để làm lại; thử bằng `xomCau.epCa(id)`.
- Sinh vật khe nứt (`tai-lieu/thiet-ke/khe-nut.md` mục 2, 3): `nhom` là `that` (loài có thật) hoặc `khe-nut` (7 con: Bạch Tuộc Con Nhà Hà Bá, Rùa Đá Sơn Tinh, Ốc Gạo Thần Quý; Cá Bống Của Tấm, Cá Chép Hóa Rồng, Thần Thác Bạc Huyền Thoại; Thuồng Luồng Con Thần Thoại); 13 con Tếu chưa có `nhom`.
  - `troiDoi`: `"chi"` là chỉ ra lúc Trời đổi; `{"gap": N}` là lúc Trời đổi ra gấp N lần; thêm `"kieu": [...]` nếu chỉ hợp vài kiểu (Thuồng Luồng Con `xoay`, `giong`); game đọc ở `game/troi-doi.js`.
  - `kyVat`: id kỷ vật trong `vatLieu` của `vat-pham/du-lieu.json`, bán con đó thì cộng (Quý 1, Huyền Thoại 2, Thần Thoại 3); bản beta ẩn kỷ vật khỏi GUI (`game/README.md`, mục Khe nứt).
  - `goi` (Cá Bống Của Tấm): `cau` câu chat gọi, `map`, `nuoc` (`gieng`, đa giác trên miệng giếng nhà Ông Ba), `banKinh` ô, `giay` mở giếng, `hoiPhut` chờ gọi lại, `tiLe` mỗi lần câu ra bống (`game/goi-bong.js`).
  - Id cũ `kraken-con` đổi thành `bach-tuoc-con`; bản lưu cũ đổi một lần lúc nạp (`ID_LOAI_CU` ở `game/gui-man.js`): giỏ, bể, sổ cá, kỷ lục, số con.
- `cm`: cỡ nhỏ nhất, lớn nhất; `null` cho rác.
- `nuoc` (tuỳ chọn): nơi con đó ra; 3 con cũ dùng id vùng nước của map cũ (`bai-bun`, `gieng`, `nuoc-sau`), các con khác dùng kiểu nước của map v2 (`muong`, `ao`, `song`, `ruong`, `sau`; Phố Cầu Son thêm `ho`, `quanh-dao`, `dai-phun`, `song-sau` theo `tai-lieu/thiet-ke/thiet-ke-game.md` mục 1.2; Đồi Thông Thác Bạc thêm `vuc-thac`, `suoi`, `ho-thong`, `be-ca` theo mục 1.3 và `map/phac-thao/doi-thong-thac-bac.md` mục 4).
- `keo`: độ khó của vòng câu từng loài (game đọc ở `game/luat-cau.js`, luật và bảng mặc định theo bậc ở `game/README.md` mục 6, "Vòng câu"):
  - `ben`: giây cuộn liền tay cho đủ tiến độ với cần tốc độ cuộn 1 (Cần Tre); `luc`: lực kéo lúc cá nghỉ; `giay`: lực lúc cá giãy (0 là không giãy, như rác, ốc); lực tính theo đơn vị "Độ bền" của cần (Cần Tre chịu 80).
  - `nhip`: giây giữa hai lần giãy (trung bình); `dai`: giây mỗi lần giãy; `bat` 0 tới 1: độ khó đoán (nhịp lệch nhiều, báo trước ngắn, hay giãy kép, đổi phía).
  - `cuaSo`: giây được giật sau khi phao chìm hẳn (nhân hệ số Độ nhạy của cần); `ria`: số lần rỉa nhiều nhất trước khi cắn (rác 0).
  - Mỗi loài lấy số mặc định của bậc rồi chỉnh theo `hanhVi` (hay rỉa thì `ria` 3 tới 4, kéo nặng thì `luc` cao, dai sức thì `ben` cao, cá lì thì `bat` cao, ăn chậm thì `cuaSo` dài).
  - Con mới lấy số theo con cùng bậc có tính khí giống (cá vọt như cá trê, cá nặng như cá hô, lươn như lươn lẹo, rác như rác); thiếu `keo` thì game tạm mượn con đầu tiên cùng bậc và báo trong console.
- `gia`: giá gốc (xu), giá bán theo cỡ 70% tới 130%; rác thường luôn rẻ hơn cá Thường rẻ nhất (rác 1 tới 8 xu, cá Thường từ 14 xu); rác hiếm đắt (Điện Thoại Cục Gạch Vàng 400, Heo Đất 300) phải có `hiemHon`. Giá cá Phố Cầu Son hạ để Phố chỉ trả hơn Bến Cây Gạo một chút; giá cá Đồi Thông hạ khi ghép map (Cá Hồi Vân 380, Cá Tầm 1.500, Cá Trắm Đen 170, Cá Chình Hoa 380) để đồi chỉ trả hơn Phố một chút (bảng và mô phỏng ở `game/README.md` mục 6, "Vòng câu").
- `suKien` (tuỳ chọn): cách con đó ra trong sự kiện của map (lịch sự kiện ở `choi-chung/du-lieu.json` `suKien`, game đọc ở `game/su-kien.js`): `{ "id": "ca-hoi-vuot-thac", "chi": true }` là chỉ cắn câu trong sự kiện đó, ngoài giờ không bao giờ ra (Thần Thác Bạc); `"gap": N` là trong sự kiện ra gấp N lần (Cá Hồi Vân ở vực thác 3, Cá Lòng Tong khi đò cập bến 2); `"nhanh": N` là trong sự kiện cắn nhanh gấp N lần (thời gian chờ chia N, Cá Lòng Tong 2). Sự kiện có vùng (`vung`) thì chỉ tính khi phao rơi trong vùng; sự kiện tả ở `map/phac-thao/<map>.md` mục 7.
- `noi`: chữ nơi sống game hiện trong sổ cá; `goiY`: chỉ vài con cũ có; `hiemHon`: rác hiếm ra đúng 2% số lần câu ở chỗ nó có (`RAC_HIEM` ở `game/luat-cau.js`, không ăn vào phần rác thường), cá thì nặng 0,15 lần con cùng bậc.
- `dot`: 0 là 12 con đầu, 1 và 2 là 30 con ý tưởng, 3 là 10 loài có thật, 4 là 3 con mới của Phố Cầu Son (Cá Lau Kiếng, Đồng Xu Ước Nguyện, Vé Số Trật), 5 là 10 con Đồi Thông Thác Bạc (Cá Hồi Vân, Cá Tầm, Thần Thác Bạc, Cá Bống Suối, Cua Đá, Cá Mương, Bình Nước Quân Dụng Móp, Cá Trắm Đen, Cá Chình Hoa, Dép Tông Lạc Trại), 6 là 6 con lễ hội, 7 là 2 con khe nứt mới (Rùa Đá Sơn Tinh, Ốc Gạo Thần, `nguon/sheet-sinh-vat-20.webp`).
- `dung`: trường dựng ảnh.
  - `sheet`, `o`: sheet trong `nguon/` và ô (đếm trái sang phải, trên xuống).
  - `rongX1`: rộng x1 gồm viền 1 px mỗi bên; sửa tay có thể nới khung (x1 thật của cá hường rộng 50).
  - `rongCanh`: rộng của bản trong cảnh (px thế giới, cỡ theo người cao 100 px); mọi con đều có (6 con trước dùng x1 lấy bằng rộng x1).
  - `xuatLai: false`: 12 con đầu dựng bằng quy trình cũ; xuất lại sẽ lệch màu 18 đến 253 điểm ảnh, nên x1, bóng khoá, không ghi đè.

## Từ sheet AI tới x1

1. Sinh sheet AI (GPT Image) nền trong suốt, mỗi ô một con nhìn nghiêng đầu quay phải, lấy `nguon/sheet-ca-rac.webp` làm ảnh tham chiếu phong cách.
   - Prompt đòi vẽ đúng loài ngoài đời (dáng, màu, hoa văn, vây, râu), không phụ kiện, không đồ chế, mắt tự nhiên, một nét nhận diện to để đọc được ở 34 đến 72 px.
   - Hoa văn mảnh hoặc râu AI vẽ rối thì sinh lại ô thân trơn rồi đặt tay hoa văn trên lưới x1.
   - Ảnh AI ra nền trắng (như sheet đợt 4, 5, `nguon/sheet-sinh-vat-15.webp` tới `-19`) thì xoá nền bằng `xoa_nen_trang` của `cong-cu/xuat_the.py` rồi lưu webp lossless có alpha (`exact=True`), giữ nguyên bố cục; ô được chia theo tâm mảng (`extract_sprites`), nên vật to chờm sang ô bên vẫn thuộc ô chứa tâm của nó (cá lau kiếng chiếm gần nửa sheet 3 ô).
   - Ảnh có dải xám sáng ngay ngoài nét viền (Thần Thác Bạc, sheet 19) thì bóc thêm các điểm sáng ít màu nối liền với nền trước khi lưu.
   - Mỗi con một ô, ô sinh lỗi loài (thân cao sai dáng, chình gập khúc, thiếu viền) thì sinh lại ở sheet khác, ô cũ ghi "bỏ" trong `SHEET`.
2. Khai lưới sheet trong `SHEET`, khai con mới trong `du-lieu.json` (cả trường game và `dung`).
3. `pixelize` về (rongX1 - 2) px: thu trung bình vùng, alpha cứng, bỏ điểm lẻ, ép màu về bảng màu chung, thêm viền 1 px `#2A1A14`.
   - Cá rộng 42 đến 72 px, rác 24 đến 38 px.
4. Sửa tay trên lưới x1 (`SUA_X1`): hàm sửa chạy sau `pixelize` (chưa kẻ viền), rồi kẻ viền, rồi vẽ nét nằm ngoài thân (râu).
   - Nét là 1 ô liền mạch, đốm là khối đặc, khoảng cách đều; nền lốm đốm tô lại 3 đến 5 bậc phẳng (`LuoiX1.to_bac`); mắt tìm ô tối nhất rồi vẽ lại.
   - Vật hình học bị ảnh gốc làm lổn nhổn mép thì vẽ lại hẳn trên lưới cỡ khung `rongX1`: đồng xu là hình tròn sạch có mép dày, vành, rãnh, hoa sen nổi; vé số là tờ chữ nhật thẳng có góc rách, khung xanh, dải "XỔ SỐ", số 250683 bằng chữ số 3x5 ô (`SO_3X5`).
   - Sửa tay đợt 5 dùng chung vài hàm: `_than_vay` tách thân và vây bằng phép mở hình thái (vây mỏng rơi ra, phần trái cuống đuôi là vây đuôi), `_do_bong` tô thân theo tỉ lệ độ cao (lưng, hông, bụng), `_lop_nguon` chia vùng theo màu ở ảnh nguồn rồi thu về ô x1 (ô lấy vùng có phần diện tích lớn nhất, nhờ `LuoiX1.nguon`) cho con nhiều mảng màu (càng cua, nắp bi đông, quai dép), `_dom_luoi` rải đốm 1 ô so le không chạm nhau, `_mat_dau` đặt mắt theo khoảng cách tới mút mõm, `_luoi_vay` kẻ ranh vảy lưới thoi.
5. Bóng một màu, atlas. Bản trong cảnh dựng cùng ảnh thẻ (mục Ảnh thẻ), không từ x1.

## Bảng màu

- `cong-cu-chung/bang-mau-chung.npy`, 105 màu, chỉ được nối thêm ở cuối, không đổi thứ tự màu có sẵn.
- 96 màu đầu (`BANG_CU`) là bảng gốc: mọi ảnh dựng trước khi nối (sinh vật đợt 1, 2) dùng đúng chừng đó để xuất lại vẫn y nguyên.
- Sheet đợt 3, 4 (`SHEET_BANG_DU`) dùng 104 màu đầu (thêm hồng phấn, xanh dương, xanh ngọc); màu thứ 105 (hồng đậm) chỉ dùng khi sửa tay môi cá hường.

## Ảnh thẻ (nét)

GUI vẽ mịn (không pixel), nên mọi chỗ hiện sinh vật to trong GUI (thẻ cá, sổ cá, giỏ cá, chợ, thẻ share, bóng mục chưa mở) dùng ảnh thẻ cắt thẳng từ sheet AI gốc thay cho x1 phóng to; x1, bóng x1 giữ nguyên.
Sinh vật giơ trên tay trong cảnh là diễn viên mềm (`AGENTS.md` mục 3) nên bản trong cảnh cũng cắt cùng cách.

| Đường | Nội dung |
| --- | --- |
| `anh/the/<id>.webp` | Ảnh thẻ 65 con: webp có alpha mịn, cạnh dài tối đa 384 px (ô gốc nhỏ hơn thì giữ cỡ gốc, nhỏ nhất 275 px), đầu quay phải như x1. |
| `anh/the-bong/<id>.webp` | Bóng mục chưa mở: cùng hình, một màu `#16262C`, alpha mịn nhân 235/255 như bóng x1. |
| `anh/canh/<id>.png` | Bản trong cảnh: cùng cách cắt, cắt sát không lề, rộng 4 px ảnh mỗi px thế giới của `rongCanh` (`PX_CANH`, không phóng to quá ô gốc). Game co về đúng `rongCanh` px thế giới (`rig.json` mục `ca`, trường `rong`), lọc tuyến tính có mipmap, không làm tròn về ô. |
| `cong-cu/xuat_the.py` | Lệnh dựng ảnh thẻ, bóng (sinh vật và vật phẩm) và bản trong cảnh (sinh vật). |
| `xem/the-net.png` | Ảnh duyệt: mỗi ô là ảnh thẻ cạnh x1, tên dưới; hàng cuối là vật phẩm. |

- Cách cắt: ô theo `dung.sheet`, `dung.o`, chọn mảng như `extract_sprites` (vụn nhỏ như tia lấp lánh cá chép hóa rồng, hạt cơm cặp lồng bị bỏ như x1), giữ mép mềm 3 px, alpha kéo về 0 hoặc 255 ở ngoài và trong vật, mép nửa trong suốt sáng hơn điểm đặc gần nhất lấy màu điểm đó (không viền trắng), vùng gần đen nâng về nâu than `#362824`, kéo dọc 1,15 với cá lìm kìm như x1, thu nhỏ trên kênh đã nhân alpha (LANCZOS).
- Không pixel hoá, không ép bảng màu, không làm mờ; ảnh thẻ mang đúng nét vẽ của sheet AI.
- Dựng lại: `python sinh-vat/cong-cu/xuat_the.py [id ...]` (không có id: mọi sinh vật và vật phẩm, khoảng 30 giây, rồi dựng lại `xem/the-net.png`); chỉ dựng lại ảnh duyệt: `--xem`. Chỉ sinh vật: truyền danh sách id trong `du-lieu.json`.
- Con mới: khai `dung.sheet`, `dung.o` trong `du-lieu.json` như x1 rồi chạy lệnh trên.

Con có ảnh gốc khác x1 (x1 đã sửa tay trên lưới trong `SUA_X1`, ảnh thẻ chỉ có nét của sheet AI), chờ người dùng chọn giữ hay vẽ lại ô gốc:

- Cá Thát Lát Cườm: ảnh gốc thân trơn bạc, thiếu đốm đen viền trắng nửa sau thân (nét nhận diện loài).
- Cá Chạch Lấu: ảnh gốc thân trơn vàng, thiếu lưới nâu.
- Cá Bống Tượng: ảnh gốc thân trơn nâu, thiếu vằn yên ngựa nâu đen.
- Cá Leo: ảnh gốc không có râu (x1 có râu dài sát má, râu cằm).
- Ba Ba: đốm mai trong ảnh gốc xếp hàng đều, x1 rải tự nhiên (khác nhẹ).
- Cá Lau Kiếng: ảnh gốc đốm vàng dày, đầu có hoa văn lưới, râu hơi dài so với cá thật; x1 đốm thưa so le, thân và vây tách bằng nét ranh.
- Đồng Xu Ước Nguyện: ảnh gốc có sao lấp lánh, giọt nước, vòng hạt trên vành; x1 vẽ lại tròn sạch, không có các chi tiết đó.
- Vé Số Trật: ảnh gốc nghiêng khoảng 9 độ, có hoa sen trang trí; x1 vẽ thẳng, chỉ giữ khung, dải tiêu đề, số và góc rách.
- Cá Hồi Vân, Cá Tầm, Cá Trắm Đen, Cá Mương: x1 giữ dáng, màu chính và nét nhận diện (dải hồng và chấm đen; hai hàng gai xương; lưới vảy; vạch hông), bỏ chi tiết nhỏ của ảnh thẻ.
- Cá Chình Hoa: ảnh gốc hoa văn loang dày; x1 là hai hàng mảng hoa so le. Cá Bống Suối: x1 có 4 mảng hông và mắt lồi, chấm vây đều hơn ảnh gốc.
- Thần Thác Bạc: ảnh gốc vây là những cuộn sóng có viền; x1 gom thành vây xanh 3 tông viền bọt, thân bạc có vảy chấm, mắt vàng to có nét mày.
- Cua Đá, Bình Nước Quân Dụng Móp, Dép Tông Lạc Trại: x1 tô phẳng theo vùng màu ảnh gốc, mất xích nắp bi đông và lá thông nhỏ trên dép.
- Cá Hường, Cá Lìm Kìm khớp x1; 45 con còn lại cắt từ cùng ô với x1 nên cùng dáng, màu, hướng.

## Dựng lại

- `python sinh-vat/cong-cu/xuat_sinh_vat.py [id ...]`: xuất x1, bóng (mặc định mọi con không khoá), rồi đóng lại atlas; khung đã có giữ nguyên toạ độ.
- `python sinh-vat/cong-cu/xuat_the.py [id ...]`: ảnh thẻ, bóng thẻ và bản trong cảnh `anh/canh/`; sau khi thêm con mới chạy lại `python nhan-vat/cong-cu/nhan_vat_manh.py` để `rig.json` có mục `ca` của con đó (lệnh này xoá và xuất lại cả bộ mảnh nhân vật; chỉ cần mục `ca` thì nạp `rig.json`, gán `rig["ca"] = doc_ca()` của script đó rồi ghi lại bằng `json.dumps(rig, ensure_ascii=False, indent=1)`, như lúc thêm đợt 4, 5).
- `python sinh-vat/cong-cu/dot_bien.py [id ...]`: ảnh đột biến (mặc định cá rô đồng, cá chép).

## Chỗ còn yếu

- 12 con đầu không xuất lại được y nguyên (quy trình cũ), nên x1 của chúng khoá.
- Các con sửa tay chỉ còn 6 đến 10 màu, phẳng hơn các con khác (25 đến 50 màu); cá bảy màu không sửa tay nên 65 màu, đuôi còn hạt nhỏ.
- Bản trong cảnh của các con sửa tay trên x1 (`SUA_X1`) mang nét sheet AI gốc như ảnh thẻ, nên thiếu hoa văn, râu đã sửa tay ở x1 (danh sách ở mục Ảnh thẻ).
- Cá thát lát cườm ở x1 có dáng tam giác khá gắt; vây cá hường chiếm nhiều diện tích thân; lưới cá chạch lấu là lưới thoi lệch nhẹ, chưa thành ô tổ ong.
- Râu dài cá leo nằm trên má nên ở x1 chỉ là một nét mảnh.
- Cá lia thia đầu xanh bị ép thành xanh ngọc, tôm càng xanh càng ngả tím (đợt 1 dùng bảng 96 màu chưa có xanh dương).
- Bánh xe đạp, cá lòng tong ở 38, 42 px chỉ còn dáng; nón lá thủng đọc ra nhờ hình nón.
- Cá diêu hồng ở x1 hơi ngả đỏ nâu; cá mè vinh ở cỡ nhỏ khá giống cá chép bạc.
- Ảnh đột biến mới có cho cá rô đồng và cá chép.
- Cá lau kiếng ở x1 đốm vàng xếp so le khá đều (giống chấm bi hơn đốm báo của cá thật); vây nâu đậm gần màu thân nên ở x1 cỡ thật vây buồm chỉ đọc ra nhờ dáng; trong cảnh cá nâu sẫm, nằm trên nền đất nâu thì kém nổi.
- Hoa sen trên đồng xu ở x1 chỉ 7x5 ô, nhìn giống vương miện nhỏ; vé số ở x1 thẳng còn ảnh thẻ nghiêng.
- Con còn lại của Ao Làng, Bờ Sông chưa xem được trong Sổ cá tới khi các map đó vào game.
- Thần Thác Bạc theo luật `suKien` (`chi`): chỉ ra ở vực thác Đồi Thông trong giờ Cá hồi vượt thác (đã thử: ngoài giờ `locLoai` bỏ hẳn, trong giờ bot Cần Máy câu đủ vòng một con 122 cm); ép câu bằng `xomCau.epCa` thì vẫn cắn như con thường. Với Cần Tre giữ nút liên tục thì Thần Thác Bạc, Cá Tầm đứt dây (đúng ý "map hợp cần tốt").
- Ở x1: dép tông, bi đông đọc ra chủ yếu nhờ màu (cam có quai trắng, xanh kaki có nắp tối), dáng chưa rõ ở cỡ thật; cá chình hoa trông giống khúc gỗ hoa hơn lươn; cua đá chân mảnh còn lổn nhổn; ranh vảy cá trắm đen là lưới thoi khá đều.
- Ảnh thẻ Thần Thác Bạc còn vài đoạn nét viền sáng màu (ảnh gốc AI) và vây cuộn sóng rất chi tiết, thu nhỏ dưới 100 px thì rối.
