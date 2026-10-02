# Vật phẩm

Mọi thứ người chơi sở hữu hoặc mua mà không phải sinh vật: cần câu, skin cần, mồi, vật liệu, đồ mặc (giá và phát hành), bạn đồng hành, phương tiện (xe), danh hiệu (thành tựu đeo dưới tên).
Sinh vật (cá, rác) ở `sinh-vat/`; ảnh từng món đồ mặc ở `nhan-vat/anh/do/` (ghép trên rig).
Luật hình ảnh chung ở `AGENTS.md`.

## Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `du-lieu.json` | Nguồn duy nhất của dữ liệu vật phẩm; game đọc lúc nạp trang (`game/du-lieu.js`). |
| `anh/x1/<id>.png` | Bản GUI cỡ thật của cần (4), skin cần (2), mèo mướp (1): giỏ, cần câu, chợ, hồ sơ. |
| `anh/bong/<id>.png` | Bóng một màu cho mục chưa mở (cần, skin chưa có). |
| `nguon/sheet-can-cau.webp` | Sheet AI gốc của cần, skin, mèo mướp. |
| `anh/xe/<id>/<hướng>.png` | Ảnh tĩnh từng hướng của 3 xe mềm (xe máy, xe đạp mini, VinFast VF 3); 5 hướng vẽ, 3 hướng phải lật. |
| `anh/xe/<id>/<hướng>-khung.png` | 4 khung bánh quay cạnh nhau, chỉ có ở hướng thấy mặt bánh. |
| `nguon/xe-may-mem.webp`, `xe-dap-mem.webp`, `vf3-mem.webp` | Sheet AI 5 hướng của từng xe (nền trong suốt). |
| `nguon/xe-may-xuong-mem.webp` | Hướng xuống của xe máy vẽ lại riêng. |
| `nguon/xe-buyt-mem.webp`, `nen-duong.webp` | Xe buýt và dải cảnh xa của màn chuyển map (ra ở `gui/anh/chuyen-map/`). |
| `cong-cu/dung_xe.py` | Dựng ảnh xe, khoá `xe` của `du-lieu.json`, ảnh màn chuyển map, ảnh duyệt. |
| `xem/xe-8-huong.png` | Ảnh duyệt 3 xe x 8 hướng cạnh người mềm. |
| `README.md` | File này. |

- Ảnh mồi và vật liệu là icon GUI mịn ở `gui/anh/icon/<icon>.webp`, không có ảnh trong thư mục này.
- Ảnh đồ mặc nằm trong rig (`nhan-vat/anh/do/<ô>/<món>-<hướng>-<xương>.png`); ở đây chỉ có giá và trạng thái phát hành của món.
- Không có script dựng lại x1 và bóng của 7 món này: chúng là ảnh đã chốt từ `nguon/sheet-can-cau.webp`, giữ nguyên như tài sản gốc.

## `du-lieu.json`

| Mục | Kiểu | Trường |
| --- | --- | --- |
| `can` | mảng (4 cần) | `id`, `ten`, `hiem`, `hop` (nơi hợp), `gia` (không có = không bán), `capMo` (cấp mở mua), `nguon` (cách có khi không bán), `chiSo` (`[tên, % thanh, chữ]` x 4, cũng là chỉ số thật của vòng câu), `hieuUng` (tác dụng của nết ẩn), `nangCap` (nâng cần, không có = không nâng được), `net` (nết ẩn), `netKhoa` (gợi ý nết khoá) |
| `skin` | mảng (2 skin) | `id`, `ten`, `hiem`, `gia` hoặc `nguon`, `ghiChu` |
| `moi` | mảng (4 mồi) | `id`, `ten`, `icon` (tên icon trong `gui/anh/icon/`), `ghiChu`, `gia` (mỗi con), `capMo`, `rac` (tỉ lệ ra rác), `hiem` (nhân trọng số bậc cá, tuỳ chọn), `cho` (nhân thời gian chờ, tuỳ chọn) |
| `vatLieu` | mảng (3 loại) | `id`, `ten`, `icon`, `ghiChu` |
| `do` | object theo id món trong `rig.json` | `{ "gia": 150 }` là bán ở chợ; `{ "phatHanh": false, "lyDo": "..." }` là không bán, không vào tủ đồ; món không có mục là đồ mặc định, người chơi dùng từ đầu |
| `banDongHanh` | mảng (1: mèo mướp) | `id` (ảnh `anh/x1/<id>.png`), `ten`, `moTa` |
| `nguoiMoi` | object | người chơi mới: `do` (id các món đang có), `can` (cần đang chọn), `moi` (mồi đang chọn); cần và mồi chưa có trong túi: Cần Tre và 20 giun do Ông Ba tặng ở bước đầu chuỗi người mới (`thuong` của việc `nm-chao` trong `npc/du-lieu.json`) |
| `danhHieu` | mảng (13) | xem mục Danh hiệu |
| `xe` | mảng (3 xe), khoá cuối file, script ghi | xem mục Phương tiện |

- `hiem` dùng cùng bậc với sinh vật: `rac`, `thuong`, `kha`, `hiem`, `quy`, `huyen-thoai`, `than-thoai` (nhãn và màu ở `game/bac-hiem.js`, `game/tokens.css`).
- Giá tính bằng xu, theo thang tiền câu cá (rác 1 đến 8 xu, cá Thường 14 đến 60 xu, Khá 120 đến 240 xu; câu giỏi ở Bến Ông Ba khoảng 180 đến 230 xu mỗi phút): vài chuyến câu là mua được một món đồ rẻ, Cần Máy khoảng 25 đến 30 phút.
- Cần Khương Tử Nha (`huyen-thoai`, `nguon: "Rơi từ chúa vùng"`) và skin Xương Kraken (`nguon: "Sự kiện Kraken Mẹ"`) không có `gia`, nên không bán.
- Đồ chưa phát hành hiện có 5 món: đồ người nhện và mũ người nhện (nhân vật có bản quyền, chỉ để thử), tóc bạc râu bạc, áo bà ba nâu, quần dài đen (đồ riêng của NPC Ông Ba).

### Cần và mồi trong vòng câu

Game đọc ở `game/luat-cau.js` (`chiSoCan`, `chonLoai`); luật vòng câu và bảng số đầy đủ ở `game/README.md` mục 6, "Vòng câu".

- `chiSo` là chỉ số thật, GUI màn Cần câu hiện đúng số này; bốn tên phải đủ, đúng chữ (thiếu thì game báo lỗi khi câu):
  - "Độ bền" b: sức chịu lực căng b (đơn vị lực của trận kéo); căng vượt quá 0,2 giây là đứt dây. Mỗi cấp nâng của cần đó (từ +2) thêm 5%.
  - "Sức kéo" s: tốc độ cuộn 0,6 + s / 100 (Cần Tre 42: 1,02; Cần Máy 64: 1,24).
  - "Tầm quăng" q: quăng xa nhất (0,5 + q / 200) phần tầm quăng của map (Cần Tre khoảng 73 ô, Cần Máy 86 ô trên map lưới ô).
  - "Độ nhạy" n: cửa sổ giật nhân 0,7 + n / 200 (Cần Tre 1,05, Cần Máy 1,0, Cần Nam Châm 0,9).
- `hieuUng` (nết ẩn, cùng nghĩa với chữ `net`): `hiemTroLen` nhân trọng số cá Hiếm trở lên (Cần Tre 1,04), `cuon` nhân tốc độ cuộn (Cần Máy 1,15), `racHiem` nhân tỉ lệ rác hiếm (mỗi con 2% thành 6% với Cần Nam Châm 3), `tuCan: true` cá tự cắn câu, không cần giật (Cần Khương Tử Nha).
- `nangCap` `{ "xu", "vayCa", "toiDa", "thanh" }`: mỗi cần một cấp riêng (lưu ở `S.capCan[id]`, chưa nâng là +1, tối đa `toiDa`); lên cấp n + 1 tốn `xu` x n xu và `vayCa` x n vảy cá, thành với tỉ lệ `thanh`, hỏng thì chỉ mất vảy cá, giữ xu. Cần Tre 600 xu, 3 vảy (+2 tới +5 tổng 6.000 xu, 30 vảy, Độ bền 80 thành 96); Cần Máy 1.500 xu, 5 vảy; Cần Nam Châm 2.000 xu, 6 vảy; Cần Khương Tử Nha không nâng. Vảy cá có khi thả cá về ao (Giỏ cá).
- Cần Máy đổi Độ bền từ 90 lên 95 để 5.000 xu đáng tiền với cá Khá trở lên (cá Quý kéo 12 giây thay vì 25 giây, ít đứt dây hơn hẳn).
- Mồi: `rac` là tỉ lệ ra rác (giun 17%, cám 12%, tép 8%, bánh mì 5%; tay không 40% là luật ở `luat-cau.js`); `hiem` nhân trọng số từng bậc cá (`{ "kha": 1.6 }`); `cho` nhân thời gian phao nổi trước khi cá cắn.
- Mồi chỉ trừ một con khi cá đã cắn câu (câu được, đứt dây, sổng); giật sớm, giật trễ không mất mồi.

Cách game dùng:

- `gui-man.js` đọc `can`, `skin`, `moi`, `vatLieu`, `banDongHanh`, `nguoiMoi` và `do` (hàm `giaDo`, `phatHanh`); `spr(id)` và `bong(id)` chọn `vat-pham/anh/` khi `id` có trong `can`, `skin`, `banDongHanh`, còn lại chọn `sinh-vat/anh/`.
- Tủ đồ chỉ liệt kê món `phatHanh !== false`; thẻ Trang phục của chợ liệt kê món có `gia`.
- `choi.js` chọn bộ đồ người câu giả từ mọi món của rig trừ món `phatHanh: false`.
- Trạng thái người chơi (`S.canCo`, `S.skinCo`, `S.soMoi`, `S.vatLieu`, `S.doCo`) lưu theo id, nên đổi `id` là mất món trong bản lưu cũ.

### Danh hiệu

Khoá `danhHieu`: mỗi mục là một danh hiệu (thành tựu), thứ tự trong mảng là thứ tự hiện ở Hồ sơ; luật ở `game/danh-hieu.js`, cách hiện, báo, thưởng ở `game/README.md` mục 6, Danh hiệu.

| Trường | Ý nghĩa |
| --- | --- |
| `id` | khoá lưu trong `S.danhHieuCo`; đổi `id` là người chơi mất danh hiệu đã có |
| `ten` | tên hiện dưới tên người chơi (HUD, trên đầu, người cùng phòng thấy) |
| `dk` | chữ điều kiện hiện ở Hồ sơ |
| `loai` | `vao` (vào xóm lần đầu), `moLoai` (mở hết loài khớp bộ lọc), `denMap` (tới mọi map đang mở), `soCon` (câu tổng `so` con khớp bộ lọc), `xu` (có `so` xu cùng lúc), `thiCau` (thắng `so` vòng Thi câu Hồ Son), `dem` (bộ đếm `dem` đủ `so`: `suKien` là câu trong lúc map đang có sự kiện, `cungBan` là câu khi trong phòng có người chơi thật khác) |
| `map`, `nuoc`, `hiem`, `loaiCa` | bộ lọc loài của `moLoai`, `soCon`: map, loại nước (`nuoc` của loài trong `sinh-vat/du-lieu.json`), mảng bậc, mảng id loài; không ghi `hiem` thì không tính rác; `moLoai` chỉ đếm loài của map đang mở |
| `so` | số cần đạt (`soCon`, `xu`, `thiCau`, `dem`) |
| `an` | `true`: chưa đạt thì giấu tiến độ ("???") |
| `thuong` | thưởng khi đạt, như thưởng nhiệm vụ: `xu`, `kn`, `moi` `{ id: số }`, `vatLieu` `{ id: số }` |

- Danh hiệu theo loại nước dùng `nuoc` khớp tên vùng nước của map (`ao`, `ruong` ở Bến Ông Ba; `ho` ở Phố Cầu Son); thêm loài mới vào vùng nước đó thì danh hiệu tự cần thêm loài.
- Danh hiệu mới chỉ cần thêm mục vào mảng; điều kiện kiểu mới phải thêm `loai` vào `tienDo` của `game/danh-hieu.js`.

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

## Phương tiện (xe)

Xe là diễn viên mềm (`AGENTS.md` mục 3, 6): ảnh AI giữ độ phân giải gốc (khoảng 6-9 px ảnh mỗi ô map), cùng nét viền nâu, đổ bóng như ảnh gốc nhân vật, không thu về lưới, không ép bảng màu.
Mỗi xe có 8 hướng: `xuong`, `xuong-trai`, `trai`, `len-trai`, `len` vẽ riêng (cùng một sheet AI, cùng camera hơi từ trên xuống); `xuong-phai`, `phai`, `len-phai` lật ngang từ hướng trái tương ứng.
VF 3 không logo, không chữ, không hình chữ V, biển số trống.

Cỡ hiện tại (ô map, rộng x cao; người cao 57 ô):

| Xe | `xuong` | `xuong-trai` | `trai` | `len-trai` | `len` |
| --- | --- | --- | --- | --- | --- |
| `xe-may` | 46 x 69 | 65 x 71 | 80 x 66 | 60 x 77 | 49 x 75 |
| `xe-dap` | 34 x 54 | 53 x 60 | 80 x 56 | 50 x 59 | 36 x 58 |
| `vf3` | 75 x 74 | 95 x 78 | 112 x 75 | 94 x 76 | 66 x 74 |

### Khoá `xe` của `du-lieu.json`

Mỗi xe: `id`, `ten`, `mem: true`, `tiLeAnh` (px thế giới mỗi px ảnh, chung mọi hướng), `nhun` (px ảnh), `soKhung` (4), `buocKhung` (px thế giới xe đi được mỗi khung bánh), `lat` (hướng phải lấy ảnh hướng trái nào), `huong`.
Mỗi hướng trong `huong` (toạ độ là px của ảnh hướng đó, gốc trên trái):

| Trường | Nghĩa |
| --- | --- |
| `file`, `anh` | Ảnh tĩnh (bằng khung 0) và cỡ `[rộng, cao]` px ảnh. |
| `o` | Cỡ theo ô map, để đối chiếu. |
| `neo` | Tâm xe trên mặt đất: đặt điểm này vào vị trí của xe trong thế giới; là gốc xếp lớp theo y. |
| `ngoi` | Chỗ đặt hông người lái; VF 3: đỉnh lưng ghế lái nhìn qua kính. |
| `goi` | Hàng y làm gối nhún: phần ảnh trên hàng này kéo giãn khi nhún, phần dưới (bánh) đứng yên. |
| `khung` | Ảnh 4 khung cạnh nhau (mỗi khung cỡ `anh`), bánh quay ngược chiều kim đồng hồ (xe đi sang trái); không có ở hướng `xuong`, `len` (bánh nhìn thẳng) và hướng bánh bị che (xe máy `len-trai`). |

Cách game dùng (chưa có code, `game/` chưa đọc khoá này):

- Cỡ trên màn: px ảnh x `tiLeAnh` / (1672/960) x s, s là px thiết bị mỗi ô; lọc mịn có mipmap như nhân vật.
- Hướng phải: lấy ảnh theo `lat`, lật ngang quanh trục dọc ảnh; `neo`, `ngoi` đổi x thành `anh[0] - x`. Bánh lật theo nên quay đúng chiều khi xe đi sang phải.
- Bánh quay: khi xe chạy, khung = floor(quãng đường px thế giới / `buocKhung`) mod `soKhung`; nên giới hạn khoảng 15 khung mỗi giây để không nhấp nháy.
- Nhún: khi chạy, cứ khoảng 0,15 giây đổi giữa ảnh thường và ảnh nhún; ảnh nhún vẽ phần dưới `goi` như cũ và phần trên `goi` kéo dài thêm `nhun` px ảnh lên trên (đỉnh lên `nhun` px, mép `goi` đứng yên).
  Điểm `(x, y)` trên `goi` dịch lên `nhun * (goi - y) / goi` px ảnh, nên người lái ở `ngoi` nhún theo xe.

### Dựng lại

- Lệnh: `python vat-pham/cong-cu/dung_xe.py` (vài chục giây); ghi ảnh `anh/xe/`, khoá `xe`, ảnh màn chuyển map ở `gui/anh/chuyen-map/` và `xem/xe-8-huong.png`, in cỡ, hệ số, neo, điểm ngồi từng hướng.
- Ảnh nguồn: GPT Image 2, nền trong suốt, tham chiếu `nhan-vat/nguon/goc/nam-xuong.png`, `nam-trai.png` (nét, viền, màu) và ảnh xe đã duyệt (dáng); một xe 5 hướng một hàng, cùng cỡ, cùng đường đất, camera hơi từ trên xuống khoảng 15 độ, chiếu song song.
  Xe máy hướng xuống của sheet cho thấy yên cao hơn đèn pha (lệch góc nhìn với các hướng khác) nên vẽ lại riêng ở camera gần ngang mắt, yên khuất sau đầu xe.
- Tách ảnh: alpha AI dưới 10 thành 0, trên 248 thành 255; cắt từng xe theo dải cột trống; sau cùng quầng mờ (alpha dưới 16) bỏ đi và pixel mờ sáng sát nền lấy màu nét viền, nên mép không có viền sáng.
- Số đo tay ghi trong `XE` của script, theo toạ độ ảnh vừa tách khỏi sheet: hoành độ điểm chạm đất từng bánh (`cham`), tâm tay nắm (`tay`), chỗ ngồi (`ngoi`), elip mâm hoặc vòng lốp kem và moay-ơ của bánh quay (`banh`), hình con nhộng che bánh (càng, ống xả, bàn đạp).
  Đổi ảnh nguồn thì đo lại các số này trên ảnh phóng có lưới rồi chạy lại lệnh.
- Script tự đo phần còn lại:
  - Điểm chạm: hàng thấp nhất của bóng quanh `cham`.
  - Độ nghiêng camera `k` (px dọc mỗi px sâu): ở hai hướng chéo, cos b = khoảng cách ngang hai điểm chạm / chiều dài cơ sở (hướng trái), k = chênh dọc / (chiều dài cơ sở x sin b).
  - `neo`: giữa hai điểm chạm; hướng `xuong`, `len` lùi từ điểm chạm bánh gần lên nửa chiều dài cơ sở x k; VF 3 lùi thêm nửa vệt bánh về phía xa.
  - Cỡ từng hướng: cao tay lái và cao yên tính từ `neo` (trừ phần cao do chiều sâu x k) phải bằng hướng trái; ảnh hướng đó phóng hoặc thu mịn theo trung bình nhân hai tỉ số, nên mọi hướng một `tiLeAnh`.
    Hướng trái đặt cỡ cả xe: xe máy dài 80 ô, xe đạp cao 56 ô, VF 3 cao 75 ô (giữ cỡ đã duyệt ở bước 1).
    VF 3 chỉ có một số đo (lưng ghế lái) nên in tỉ số nhưng giữ cỡ của sheet (tỉ số đo được 0,95 đến 1,06).
  - Yên khuất ở hướng `xuong` (xe máy, xe đạp): `ngoi` tính từ yên đo ở hướng trái cộng độ lùi của yên x k.
- Bánh quay: điểm trong vùng quay có toạ độ (rho, t), điểm = moay-ơ + rho x (vành(t) - moay-ơ), nên lỗ, nan luôn nối moay-ơ với vành dù AI vẽ moay-ơ lệch tâm.
  Bánh mâm (xe máy 12 lỗ, VF 3 8 lỗ): khung i lấy mẫu ảnh ở t + i x chu kỳ / 4, chỗ khuất lấy ở góc lệch bội số chu kỳ; pixel thân đè lên bánh (màu thân, nét viền tối dính thân, hình con nhộng che) giữ nguyên.
  Bánh nan xe đạp: nan AI không đều nên vẽ lại 20 nan bằng code (màu trung vị nan gốc, mép tối hơn, đan chéo 15 độ) từ moay-ơ tới mép trong vòng lốp kem đo theo từng góc; moay-ơ, vòng lốp, khung xe giữ ảnh gốc.
- Ảnh duyệt `xem/xe-8-huong.png`: trên trái bảng s = 2 (cỡ thật trong game, người mềm đứng cạnh, chân người cùng hàng `neo`), trên phải 4 khung bánh quay (nửa dưới xe, s = 4), dưới bảng s = 4 có dấu `neo` (xanh) và `ngoi` (đỏ).

## Thêm vật phẩm mới

- Cần hoặc skin: thêm ảnh x1 và bóng cùng tên `<id>.png` vào `anh/x1/`, `anh/bong/` (viền 1 px `#2A1A14`, alpha 0 hoặc 255, bảng màu chung `cong-cu-chung/bang-mau-chung.npy`), rồi thêm mục vào `can` hoặc `skin`; giữ ảnh nguồn ở `nguon/`.
  Cần có `chiSo` đủ 4 hàng ("Sức kéo", "Độ bền", "Tầm quăng", "Độ nhạy"), `hieuUng` nếu nết ẩn có tác dụng trong vòng câu (mục "Cần và mồi trong vòng câu"), và `net`; hình cần trong tay vẽ bằng code ở `game/can-cau.js` (thêm mục vào `KIEU_CAN`, `DAC_TA`).
- Mồi: thêm icon `gui/anh/icon/<icon>.webp` (cách vẽ và lệnh dựng ở `gui/README.md`, mục Icon), thêm mục vào `moi` với `rac` (và `hiem`, `cho` nếu mồi đổi bậc cá hay tốc độ cắn); mồi tặng người mới ghi ở `thuong.moi` của bước chuỗi người mới (`npc/du-lieu.json`).
- Vật liệu: thêm icon và mục vào `vatLieu`; vật liệu nào tiêu ở đâu là luật trong `gui-man.js` (hiện chỉ vảy cá dùng để nâng cấp cần).
- Đồ mặc mới: làm trong rig (`nhan-vat/README.md`, mục thêm món), rồi thêm `"<id món>": { "gia": ... }` vào `do` để bán ở chợ, hoặc `{ "phatHanh": false, ... }` nếu chưa bán.
- Bạn đồng hành: thêm ảnh x1 vào `anh/x1/` và mục vào `banDongHanh`; hồ sơ liệt kê mọi mục trong mảng, nhưng hành vi (xin cá, kêu meo) chưa có trong code.
- Xe mới: thêm sheet AI 5 hướng vào `nguon/`, thêm mục vào `XE` của `cong-cu/dung_xe.py` với số đo tay (mục Phương tiện, Dựng lại) rồi chạy lệnh; giá, cách mua xe chưa có.

## Chỗ còn yếu

- Nết ẩn có tác dụng ngay cả khi người chơi chưa "lộ" nết (`netKhoa`); chưa có cơ chế lộ nết.
- Nâng cần mỗi cấp chỉ thêm 5% Độ bền; thanh "Độ bền" ở màn Cần câu vẫn hiện số gốc, phần cộng thêm ghi ở dòng nâng cấp.
- Mèo mướp chỉ hiện ở hồ sơ, chưa ngồi cạnh nhân vật lúc câu.
- Giá, cấp mở mua, chỉ số là số tạm để chơi thử.
- 7 ảnh x1 và bóng không dựng lại được bằng lệnh; muốn đổi phải vẽ lại thủ công từ sheet nguồn.
- Xe chưa có trong game: chưa mua, chưa cưỡi; khoá `xe` mới là ảnh và số đo.
- Chưa tách lớp che người lái: đầu xe, tay lái, giỏ (hướng xuống, chéo) và thân VF 3 (mọi hướng) phải vẽ đè lên người ngồi; hiện mỗi hướng một ảnh, người vẽ sau sẽ đè lên xe.
- Hướng chéo: trục xe trên ảnh chỉ nghiêng khoảng 10-15 độ so với phương ngang (kiểu góc 3/4 của AI), không phải 45 độ của hướng đi chéo trên màn; nên chọn ảnh theo góc gần nhất chứ không chia đều 8 góc 45 độ.
- AI vẽ mỗi hướng lệch nhau tới khoảng 10% (xe máy `len-trai`, `len` phải phóng 1,1 lần; xe đạp `xuong` thu 0,92) và cao yên, cao tay lái không khớp nhau hoàn toàn trong một hướng (lệch 3-8%); hệ số là trung bình hai số đo.
- `k` lấy từ hai hướng chéo (xe máy 0,21, xe đạp 0,10, VF 3 0,18): ba sheet AI không cùng một độ nghiêng camera.
- Điểm ngồi ở hướng `xuong` của xe máy, xe đạp là số tính (yên khuất); điểm ngồi VF 3 là lưng ghế lái nhìn qua kính, ở `len-trai` khó phân ghế nào.
- Bánh: hướng `xuong`, `len` không quay (bánh nhìn thẳng, chỉ nhún); xe máy `len-trai` và bánh sau xe máy `xuong-trai`, các bánh phía xa của VF 3 bị che nên đứng yên.
  Lỗ mâm AI không đều nên khung 3 sang khung 0 hơi giật; sát càng, ống xả, chắn xích còn vài chấm của ảnh gốc đứng yên (thấy khi phóng to, không thấy ở cỡ thật).
  Nan xe đạp là nét vẽ bằng code (20 nan thẳng), sạch hơn nan AI; moay-ơ AI nhỏ đi do vùng nan bắt đầu từ 0,2 bán kính.
- Số đo tay (`cham`, `tay`, `ngoi`, elip bánh, hình che) gắn với ảnh nguồn hiện tại: vẽ lại sheet là phải đo lại.
