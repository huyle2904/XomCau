# Vật phẩm

Mọi thứ người chơi sở hữu hoặc mua mà không phải sinh vật: cần câu, skin cần, mồi, vật liệu, đồ mặc (giá và phát hành), bạn đồng hành.
Sinh vật (cá, rác) ở `sinh-vat/`; ảnh từng món đồ mặc ở `nhan-vat/anh/do/` (ghép trên rig).
Luật hình ảnh chung ở `AGENTS.md`.

## Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `du-lieu.json` | Nguồn duy nhất của dữ liệu vật phẩm; game đọc lúc nạp trang (`game/du-lieu.js`). |
| `anh/x1/<id>.png` | Bản GUI cỡ thật của cần (4), skin cần (2), mèo mướp (1): giỏ, cần câu, chợ, hồ sơ. |
| `anh/bong/<id>.png` | Bóng một màu cho mục chưa mở (cần, skin chưa có). |
| `nguon/sheet-can-cau.webp` | Sheet AI gốc của cần, skin, mèo mướp. |
| `README.md` | File này. |

- Ảnh mồi và vật liệu là icon GUI mịn ở `gui/anh/icon/<icon>.webp`, không có ảnh trong thư mục này.
- Ảnh đồ mặc nằm trong rig (`nhan-vat/anh/do/<ô>/<món>-<hướng>-<xương>.png`); ở đây chỉ có giá và trạng thái phát hành của món.
- Không có script dựng lại x1 và bóng của 7 món này: chúng là ảnh đã chốt từ `nguon/sheet-can-cau.webp`, giữ nguyên như tài sản gốc.

## `du-lieu.json`

| Mục | Kiểu | Trường |
| --- | --- | --- |
| `can` | mảng (4 cần) | `id`, `ten`, `hiem`, `hop` (nơi hợp), `gia` (không có = không bán), `capMo` (cấp mở mua), `nguon` (cách có khi không bán), `chiSo` (`[tên, % thanh, chữ]` x 4), `net` (nết ẩn), `netKhoa` (gợi ý nết khoá) |
| `skin` | mảng (2 skin) | `id`, `ten`, `hiem`, `gia` hoặc `nguon`, `ghiChu` |
| `moi` | mảng (4 mồi) | `id`, `ten`, `icon` (tên icon trong `gui/anh/icon/`), `ghiChu`, `gia` (mỗi con), `capMo` |
| `vatLieu` | mảng (3 loại) | `id`, `ten`, `icon`, `ghiChu` |
| `do` | object theo id món trong `rig.json` | `{ "gia": 150 }` là bán ở chợ; `{ "phatHanh": false, "lyDo": "..." }` là không bán, không vào tủ đồ; món không có mục là đồ mặc định, người chơi dùng từ đầu |
| `banDongHanh` | mảng (1: mèo mướp) | `id` (ảnh `anh/x1/<id>.png`), `ten`, `moTa` |
| `nguoiMoi` | object | đồ và mồi của người chơi mới: `do` (id các món đang có), `can`, `moi`, `soMoi` (`{ "giun": 30 }`) |

- `hiem` dùng cùng bậc với sinh vật: `rac`, `thuong`, `kha`, `hiem`, `quy`, `huyen-thoai`, `than-thoai` (nhãn và màu ở `game/bac-hiem.js`, `game/tokens.css`).
- Giá tính bằng xu, theo thang tiền câu cá (cá Thường 10 đến 60 xu, Khá 120 đến 220 xu): vài chuyến câu là mua được một món đồ rẻ.
- Cần Khương Tử Nha (`huyen-thoai`, `nguon: "Rơi từ chúa vùng"`) và skin Xương Kraken (`nguon: "Sự kiện Kraken Mẹ"`) không có `gia`, nên không bán.
- Đồ chưa phát hành hiện có 5 món: đồ người nhện và mũ người nhện (nhân vật có bản quyền, chỉ để thử), tóc bạc râu bạc, áo bà ba nâu, quần dài đen (đồ riêng của NPC Ông Ba).

Cách game dùng:

- `gui-man.js` đọc `can`, `skin`, `moi`, `vatLieu`, `banDongHanh`, `nguoiMoi` và `do` (hàm `giaDo`, `phatHanh`); `spr(id)` và `bong(id)` chọn `vat-pham/anh/` khi `id` có trong `can`, `skin`, `banDongHanh`, còn lại chọn `sinh-vat/anh/`.
- Tủ đồ chỉ liệt kê món `phatHanh !== false`; thẻ Trang phục của chợ liệt kê món có `gia`.
- `choi.js` chọn bộ đồ người câu giả từ mọi món của rig trừ món `phatHanh: false`.
- Trạng thái người chơi (`S.canCo`, `S.skinCo`, `S.soMoi`, `S.vatLieu`, `S.doCo`) lưu theo id, nên đổi `id` là mất món trong bản lưu cũ.

## Ảnh thẻ (nét)

GUI vẽ mịn, nên thẻ cần câu, skin, mèo mướp (giỏ, cần câu, chợ, hồ sơ, bóng mục chưa có) dùng ảnh thẻ thay cho x1 phóng to; x1 và bóng x1 giữ nguyên.

| Đường | Nội dung |
| --- | --- |
| `anh/the/<id>.webp` | Ảnh thẻ 7 món: webp có alpha mịn, cạnh dài 384 px. |
| `anh/the-bong/<id>.webp` | Bóng mục chưa có: cùng hình, một màu `#16262C`, alpha mịn nhân 235/255. |
| `nguon/meo-muop.webp` | Ảnh gốc mèo mướp (GPT Image 2, nền trắng, lấy x1 phóng to làm tham chiếu dáng, màu, tư thế; cùng kiểu `sheet-can-cau.webp`, `sinh-vat/nguon/sheet-ca-rac.webp`). |

- `nguon/sheet-can-cau.webp` chỉ có 6 cần xếp 3 cột x 2 hàng: Cần Tre, Cần Máy, Cần Nam Châm, Cần Khương Tử Nha, Neon Sài Gòn, Xương Kraken; mèo mướp không nằm trong sheet này (x1 cũ không còn ảnh gốc), nên có ảnh gốc riêng `nguon/meo-muop.webp`.
- Ô của từng món khai ở `NGUON_VAT_PHAM` trong `sinh-vat/cong-cu/xuat_the.py`; ảnh nguồn nền trắng được xoá nền (vùng gần trắng nối ra mép ảnh, mép vật nhận alpha theo độ khác trắng) rồi cắt như sinh vật (`sinh-vat/README.md`, mục Ảnh thẻ).
- Dựng lại: `python sinh-vat/cong-cu/xuat_the.py [id ...]`; món mới thêm vào `NGUON_VAT_PHAM` rồi chạy lệnh.

## Thêm vật phẩm mới

- Cần hoặc skin: thêm ảnh x1 và bóng cùng tên `<id>.png` vào `anh/x1/`, `anh/bong/` (viền 1 px `#2A1A14`, alpha 0 hoặc 255, bảng màu chung `cong-cu-chung/bang-mau-chung.npy`), rồi thêm mục vào `can` hoặc `skin`; giữ ảnh nguồn ở `nguon/`.
  Cần có `chiSo` đủ 4 hàng và `net`; chưa có cơ chế đổi hình cần trong cảnh (cần trong tay vẽ bằng code theo rig).
- Mồi: thêm icon `gui/anh/icon/<icon>.webp` (cách vẽ và lệnh dựng ở `gui/README.md`, mục Icon), thêm mục vào `moi`, và nếu người mới có sẵn thì thêm vào `nguoiMoi.soMoi`.
  Độ hiệu quả của mồi theo loài chưa nối vào code: chỉ có mồi hết thì ra rác và cá Thường (xem `choi.js`, hàm `chonCa`).
- Vật liệu: thêm icon và mục vào `vatLieu`; vật liệu nào tiêu ở đâu là luật trong `gui-man.js` (hiện chỉ vảy cá dùng để nâng cấp cần).
- Đồ mặc mới: làm trong rig (`nhan-vat/README.md`, mục thêm món), rồi thêm `"<id món>": { "gia": ... }` vào `do` để bán ở chợ, hoặc `{ "phatHanh": false, ... }` nếu chưa bán.
- Bạn đồng hành: thêm ảnh x1 vào `anh/x1/` và mục vào `banDongHanh`; hồ sơ liệt kê mọi mục trong mảng, nhưng hành vi (xin cá, kêu meo) chưa có trong code.

## Chỗ còn yếu

- Chọn cần hay skin mới chỉ đổi ở GUI: cần trong cảnh luôn là cần tre vẽ bằng code theo rig, `chiSo` và nết ẩn (`net`) chưa ảnh hưởng vòng câu.
- Nâng cấp cần (Cần Tre +2, 2.400 xu và 12 vảy cá) là một mục cứng trong `gui-man.js`, chưa theo từng cần.
- Mèo mướp chỉ hiện ở hồ sơ, chưa ngồi cạnh nhân vật lúc câu.
- Giá, cấp mở mua, chỉ số là số tạm để chơi thử.
- 7 ảnh x1 và bóng không dựng lại được bằng lệnh; muốn đổi phải vẽ lại thủ công từ sheet nguồn.
