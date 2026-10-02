# Sinh vật

Mọi cá, con vật, rác câu được trong game: dữ liệu, ảnh GUI (x1, bóng), ảnh trong cảnh, atlas, đột biến, sheet AI gốc và lệnh dựng.
Vật phẩm (cần, skin cần, mèo mướp) nằm ở `vat-pham/`, không nằm ở đây.

## Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `du-lieu.json` | Nguồn duy nhất của mọi sinh vật (52 con), game và script Python cùng đọc. |
| `anh/x1/<id>.png` | Bản GUI cỡ thật (sổ cá, chợ, giỏ, thẻ), viền 1 px `#2A1A14`, alpha 0 hoặc 255. |
| `anh/bong/<id>.png` | Bóng một màu `#16262C` alpha 235 cho mục chưa mở. |
| `anh/canh/<id>.png` | Bản trong cảnh (giơ trên đầu khi câu được, NPC câu), 52 con: diễn viên mềm cắt từ ô sheet như ảnh thẻ, dựng bởi `cong-cu/xuat_the.py`. |
| `anh/atlas/atlas.{png,json}` | Mọi x1 sinh vật gom một ảnh rộng 256 px, JSON kiểu TexturePacker "hash". |
| `anh/dot-bien/<id>--<biến thể>.png` | Ảnh đột biến (gốc, vảy vàng, bạch tạng, phát sáng, nhiễm xạ, pha lê, đỏ Tết), hiện có cá rô đồng và cá chép. |
| `nguon/sheet-ca-rac.webp`, `nguon/sheet-sinh-vat-<n>.webp` | Sheet AI gốc; lưới từng sheet khai ở `SHEET` trong `cong-cu-chung/xu_ly_sprite.py`. |
| `cong-cu/xuat_sinh_vat.py` | Lệnh xuất x1, bóng, atlas; chứa `SUA_X1` và các hàm sửa tay. |
| `cong-cu/dot_bien.py` | Đột biến bằng code (giữ viền, đổi dải màu theo độ sáng, quầng sáng). |
| `xem/23-sinh-vat-xem.html` | Trang duyệt: bảng duyệt, cỡ thật x1 và x2, trong cảnh; lọc theo đợt. |
| `xem/24-sinh-vat-that.png` | Ảnh duyệt chuẩn của 10 loài có thật (đợt 3), x4 cạnh x1. |
| `xem/bang-dot-bien.png` | Bảng xem nhanh các biến thể đột biến. |

## `du-lieu.json`

```json
{ "ca-ro-dong": { "ten": "Cá Rô Đồng", "hiem": "thuong", "map": "ao-lang", "nuoc": ["muong", "ao"], "cm": [8, 22], "gia": 40,
                  "noi": "Ao Làng", "hanhVi": "...", "meme": "...", "dot": 0,
                  "dung": { "sheet": "sheet-ca-rac.webp", "o": 0, "rongX1": 42, "rongCanh": 44, "xuatLai": false } } }
```

- `hiem`: `rac`, `thuong`, `kha`, `hiem`, `quy`, `huyen-thoai`, `than-thoai`; `map`: `ben-ong-ba`, `ao-lang`, `bo-song`; nhãn hiển thị nằm trong code game.
- `cm`: cỡ nhỏ nhất, lớn nhất; `null` cho rác.
- `nuoc` (tuỳ chọn): nơi con đó ra; 3 con cũ dùng id vùng nước của map cũ (`bai-bun`, `gieng`, `nuoc-sau`), các con khác dùng kiểu nước của map v2 (`muong`, `ao`, `song`, `ruong`, `sau`).
- `noi`: chữ nơi sống game hiện trong sổ cá; `goiY`, `hiemHon`: chỉ vài con cũ có.
- `dot`: 0 là 12 con đầu, 1 và 2 là 30 con ý tưởng, 3 là 10 loài có thật.
- `dung`: trường dựng ảnh.
  - `sheet`, `o`: sheet trong `nguon/` và ô (đếm trái sang phải, trên xuống).
  - `rongX1`: rộng x1 gồm viền 1 px mỗi bên; sửa tay có thể nới khung (x1 thật của cá hường rộng 50).
  - `rongCanh`: rộng của bản trong cảnh (px thế giới, cỡ theo người cao 100 px); mọi con đều có (6 con trước dùng x1 lấy bằng rộng x1).
  - `xuatLai: false`: 12 con đầu dựng bằng quy trình cũ; xuất lại sẽ lệch màu 18 đến 253 điểm ảnh, nên x1, bóng khoá, không ghi đè.

## Từ sheet AI tới x1

1. Sinh sheet AI (GPT Image) nền trong suốt, mỗi ô một con nhìn nghiêng đầu quay phải, lấy `nguon/sheet-ca-rac.webp` làm ảnh tham chiếu phong cách.
   - Prompt đòi vẽ đúng loài ngoài đời (dáng, màu, hoa văn, vây, râu), không phụ kiện, không đồ chế, mắt tự nhiên, một nét nhận diện to để đọc được ở 34 đến 72 px.
   - Hoa văn mảnh hoặc râu AI vẽ rối thì sinh lại ô thân trơn rồi đặt tay hoa văn trên lưới x1.
2. Khai lưới sheet trong `SHEET`, khai con mới trong `du-lieu.json` (cả trường game và `dung`).
3. `pixelize` về (rongX1 - 2) px: thu trung bình vùng, alpha cứng, bỏ điểm lẻ, ép màu về bảng màu chung, thêm viền 1 px `#2A1A14`.
   - Cá rộng 42 đến 72 px, rác 34 đến 38 px.
4. Sửa tay trên lưới x1 (`SUA_X1`): hàm sửa chạy sau `pixelize` (chưa kẻ viền), rồi kẻ viền, rồi vẽ nét nằm ngoài thân (râu).
   - Nét là 1 ô liền mạch, đốm là khối đặc, khoảng cách đều; nền lốm đốm tô lại 3 đến 5 bậc phẳng (`LuoiX1.to_bac`); mắt tìm ô tối nhất rồi vẽ lại.
5. Bóng một màu, atlas. Bản trong cảnh dựng cùng ảnh thẻ (mục Ảnh thẻ), không từ x1.

## Bảng màu

- `cong-cu-chung/bang-mau-chung.npy`, 105 màu, chỉ được nối thêm ở cuối, không đổi thứ tự màu có sẵn.
- 96 màu đầu (`BANG_CU`) là bảng gốc: mọi ảnh dựng trước khi nối (sinh vật đợt 1, 2) dùng đúng chừng đó để xuất lại vẫn y nguyên.
- Sheet đợt 3 (`SHEET_BANG_DU`) dùng 104 màu đầu (thêm hồng phấn, xanh dương, xanh ngọc); màu thứ 105 (hồng đậm) chỉ dùng khi sửa tay môi cá hường.

## Ảnh thẻ (nét)

GUI vẽ mịn (không pixel), nên mọi chỗ hiện sinh vật to trong GUI (thẻ cá, sổ cá, giỏ cá, chợ, thẻ share, bóng mục chưa mở) dùng ảnh thẻ cắt thẳng từ sheet AI gốc thay cho x1 phóng to; x1, bóng x1 giữ nguyên.
Sinh vật giơ trên tay trong cảnh là diễn viên mềm (`AGENTS.md` mục 3) nên bản trong cảnh cũng cắt cùng cách.

| Đường | Nội dung |
| --- | --- |
| `anh/the/<id>.webp` | Ảnh thẻ 52 con: webp có alpha mịn, cạnh dài tối đa 384 px (ô gốc nhỏ hơn thì giữ cỡ gốc, nhỏ nhất 275 px), đầu quay phải như x1. |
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
- Cá Hường, Cá Lìm Kìm khớp x1; 45 con còn lại cắt từ cùng ô với x1 nên cùng dáng, màu, hướng.

## Dựng lại

- `python sinh-vat/cong-cu/xuat_sinh_vat.py [id ...]`: xuất x1, bóng (mặc định mọi con không khoá), rồi đóng lại atlas; khung đã có giữ nguyên toạ độ.
- `python sinh-vat/cong-cu/xuat_the.py [id ...]`: ảnh thẻ, bóng thẻ và bản trong cảnh `anh/canh/`; sau khi thêm con mới chạy lại `python nhan-vat/cong-cu/nhan_vat_manh.py` để `rig.json` có mục `ca` của con đó.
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
