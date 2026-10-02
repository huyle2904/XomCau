# Sinh vật

Mọi cá, con vật, rác câu được trong game: dữ liệu, ảnh GUI (x1, bóng), ảnh trong cảnh, atlas, đột biến, sheet AI gốc và lệnh dựng.
Vật phẩm (cần, skin cần, mèo mướp) nằm ở `vat-pham/`, không nằm ở đây.

## Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `du-lieu.json` | Nguồn duy nhất của mọi sinh vật (52 con), game và script Python cùng đọc. |
| `anh/x1/<id>.png` | Bản GUI cỡ thật (sổ cá, chợ, giỏ, thẻ), viền 1 px `#2A1A14`, alpha 0 hoặc 255. |
| `anh/bong/<id>.png` | Bóng một màu `#16262C` alpha 235 cho mục chưa mở. |
| `anh/canh/<id>.png` | Bản trong cảnh (giơ trên đầu khi câu được, NPC câu), 46 con, dựng bởi `nhan-vat/cong-cu/nhan_vat_manh.py`. |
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
  - `rongCanh`: rộng trên nền của bản trong cảnh, `null` nếu không có.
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
5. Bóng một màu, atlas, bản trong cảnh (bản mềm thu từ ô sheet; con trong `SUA_X1` dùng thẳng x1, `rongCanh` phải bằng rộng x1).

## Bảng màu

- `cong-cu-chung/bang-mau-chung.npy`, 105 màu, chỉ được nối thêm ở cuối, không đổi thứ tự màu có sẵn.
- 96 màu đầu (`BANG_CU`) là bảng gốc: mọi ảnh dựng trước khi nối (sinh vật đợt 1, 2, icon GUI) dùng đúng chừng đó để xuất lại vẫn y nguyên.
- Sheet đợt 3 (`SHEET_BANG_DU`) dùng 104 màu đầu (thêm hồng phấn, xanh dương, xanh ngọc); màu thứ 105 (hồng đậm) chỉ dùng khi sửa tay môi cá hường.

## Dựng lại

- `python sinh-vat/cong-cu/xuat_sinh_vat.py [id ...]`: xuất x1, bóng (mặc định mọi con không khoá), rồi đóng lại atlas; khung đã có giữ nguyên toạ độ.
- `python nhan-vat/cong-cu/nhan_vat_manh.py`: dựng lại bản trong cảnh `anh/canh/` (cùng rig nhân vật).
- `python sinh-vat/cong-cu/dot_bien.py [id ...]`: ảnh đột biến (mặc định cá rô đồng, cá chép).

## Chỗ còn yếu

- 12 con đầu không xuất lại được y nguyên (quy trình cũ), nên x1 của chúng khoá.
- Các con sửa tay chỉ còn 6 đến 10 màu, phẳng hơn các con khác (25 đến 50 màu); cá bảy màu không sửa tay nên 65 màu, đuôi còn hạt nhỏ.
- Bản trong cảnh của 7 con sửa tay là pixel art x1, các con khác là bản mềm.
- Cá thát lát cườm ở x1 có dáng tam giác khá gắt; vây cá hường chiếm nhiều diện tích thân; lưới cá chạch lấu là lưới thoi lệch nhẹ, chưa thành ô tổ ong.
- Râu dài cá leo nằm trên má nên ở x1 chỉ là một nét mảnh.
- Cá lia thia đầu xanh bị ép thành xanh ngọc, tôm càng xanh càng ngả tím (đợt 1 dùng bảng 96 màu chưa có xanh dương).
- Bánh xe đạp, cá lòng tong ở 38, 42 px chỉ còn dáng; nón lá thủng đọc ra nhờ hình nón.
- Cá diêu hồng ở x1 hơi ngả đỏ nâu; cá mè vinh ở cỡ nhỏ khá giống cá chép bạc.
- Ảnh đột biến mới có cho cá rô đồng và cá chép.
