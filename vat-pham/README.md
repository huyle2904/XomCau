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
| `anh/xe/<id>/<hướng>.png` | Ảnh tĩnh từng hướng của 8 xe mềm (xe đạp mini, Cúp 50, số Giấc Mơ, xe máy, ga Lưỡi Gió, ga Sang, xe điện mini, Siêu xe Bò Tót); 5 hướng vẽ, 3 hướng phải lật. |
| `anh/xe/<id>/<hướng>-than.png` | Thân xe đã cắt rỗng phần bánh để ghép khớp quay. |
| `anh/xe/<id>/<hướng>-banh<n>.png` | Đĩa quay 129x129 px của từng bánh xe, lăn theo elip lốp. |
| `anh/xe/<id>/<hướng>-truoc.png` | Lớp thân xe phía trước che người lái (xe hai bánh; xe điện mini và siêu xe không có). |
| `anh/the/<id>.webp` | Ảnh thẻ nét cho GUI chợ và túi đồ (cắt từ hướng xuống trái, cạnh dài tối đa 384 px). |
| `nguon/xe-may-mem.webp`, `xe-dap-mem.webp`, `vf3-mem.webp` | Sheet AI 5 hướng của từng xe (nền trong suốt). |
| `nguon/xe-cub-mem.webp`, `xe-dream-mem.webp`, `xe-air-blade-mem.webp`, `xe-sh-mem.webp`, `sieu-xe-mem.webp` | Sheet AI 5 hướng của 5 xe vẽ theo xe thật (mục Xe vẽ theo xe thật); siêu xe xếp 5 hàng dọc. |
| `nguon/xe-may-xuong-mem.webp` | Hướng xuống của xe máy vẽ lại riêng. |
| `nguon/xe-buyt-mem.webp`, `nen-duong.webp` | Xe buýt và dải cảnh xa của màn chuyển map (ra ở `gui/anh/chuyen-map/`). |
| `cong-cu/dung_xe.py` | Dựng khớp nối xe, ảnh thẻ, khoá `xe` của `du-lieu.json`, ảnh màn chuyển map, ảnh duyệt. |
| `xem/xe-8-huong.png` | Ảnh duyệt 8 xe x 8 hướng ghép lớp cạnh người mềm và bảng phóng to có dấu khớp. |
| `nguon/<id>-mem.webp` | Bốn sheet thú cưng mềm: mèo mướp, chó vàng, vịt con, gà con; 6 hàng tư thế x 3 cột hướng, GPT Image 2 tham chiếu ảnh gốc nhân vật. |
| `cong-cu/dung_thu_cung.py` | Tách thú cưng, đo neo và cỡ, ghi `banDongHanh[].anh`, ảnh thẻ ba loài mới và ảnh duyệt. |
| `anh/thu-cung/<id>/<tư-thế>-<hướng>.png` | Khung mềm giữ độ phân giải gốc, lọc tuyến tính có mipmap trong cảnh. |
| `xem/thu-cung.png` | Ảnh duyệt bốn loài, mọi tư thế và hướng. |
| `README.md` | File này. |

- Ảnh mồi và vật liệu là icon GUI mịn ở `gui/anh/icon/<icon>.webp`, không có ảnh trong thư mục này.
- Ảnh đồ mặc nằm trong rig (`nhan-vat/anh/do/<ô>/<món>-<hướng>-<xương>.png`); ở đây chỉ có giá và trạng thái phát hành của món.
- Không có script dựng lại x1 và bóng của 7 món này: chúng là ảnh đã chốt từ `nguon/sheet-can-cau.webp`, giữ nguyên như tài sản gốc.

## `du-lieu.json`

| Mục | Kiểu | Trường |
| --- | --- | --- |
| `can` | mảng (4 cần) | `id`, `ten`, `hiem`, `hop` (nơi hợp), `gia` (không có = không bán), `capMo` (cấp mở mua), `nguon` (cách có khi không bán), `chiSo` (`[tên, % thanh, chữ]` x 4, cũng là chỉ số thật của vòng câu), `hieuUng` (tác dụng của nết ẩn), `nangCap` (nâng cần, không có = không nâng được), `net` (nết ẩn), `netKhoa` (gợi ý nết khoá) |
| `skin` | mảng (2 skin) | `id`, `ten`, `hiem`, `gia` hoặc `nguon`, `ghiChu` |
| `moi` | mảng (5 mồi) | `id`, `ten`, `icon` (tên icon pixel trong `gui/anh/icon-px/`), `ghiChu`, `gia` (mỗi con), `capMo`, `rac` (tỉ lệ ra rác), `hiem` (nhân trọng số bậc cá, tuỳ chọn), `loai` (nhân loài, tuỳ chọn), `cho` (nhân thời gian chờ, tuỳ chọn), `rieng` (chỉ NPC ghi mồi trong `chiBan` mới bán, tuỳ chọn) |
| `vatLieu` | mảng (3 loại) | `id`, `ten`, `icon`, `ghiChu` |
| `do` | object theo id món trong `rig.json` | `{ "gia": 150 }` là bán ở chợ; thêm `"le": "<id lễ>"` (id trong `leHoi.ds` của `choi-chung/du-lieu.json`) là đồ lễ, chợ chỉ bày trong dịp đó (`duocBan` của `game/gui-man.js`); `{ "phatHanh": false, "lyDo": "..." }` là không bán, không vào tủ đồ; món không có mục là đồ mặc định, người chơi dùng từ đầu |
| `banDongHanh` | mảng (4 thú cưng) | `id`, `ten`, `gia`, `moTa`, `hinh` (`nguon`, `caoO`), `net` (luật riêng), `anh` do script dựng: tư thế -> hướng -> `{file, neo: [x,y], oMoiPx}` |
| `doAnThu` | object | `ten`, `gia` mỗi phần hạt, `giayNo` thời gian no bụng tính theo giây chơi đang hiện |
| `nguoiMoi` | object | người chơi mới: `do` (id các món đang có), `can` (cần đang chọn), `moi` (mồi đang chọn); cần và mồi chưa có trong túi: Cần Tre và 20 giun do Ông Ba tặng ở bước đầu chuỗi người mới (`thuong` của việc `nm-chao` trong `npc/du-lieu.json`) |
| `beCa` | object | bể cá trưng bày (`game/be-ca.js`): `bac` là mảng bậc theo thứ tự nâng, mỗi bậc `sucChua` (số con), bậc sau bậc đầu có `xu` (giá nâng lên bậc đó); bậc đầu là bể của người mới; bậc cuối cũng là số cá tối đa gửi cho người cùng phòng (16), tăng thì sửa `GUI_TOI_DA` của `be-ca.js` và ngân sách presence (`choi-chung/README.md`); người chơi lưu chỉ số bậc (`S.beCa.bac`) nên chỉ nối thêm bậc ở cuối |
| `doUong` | mảng (5 ly) | quán nước chú Bảy (`game/quan-nuoc.js`): `id`, `ten`, `icon` (icon pixel `uong-<id>` trong `gui/anh/icon-px/`, vẽ bằng code ở `gui/cong-cu/lam_icon_px.py`), `gia` (xu mỗi ly), `phut` (phút chơi có tác dụng), `hieuUng` (đúng một khoá: `cho` nhân thời gian chờ cá cắn, `cuon` nhân tốc độ cuộn, `muCm` nhân số mũ cỡ cá, nhỏ hơn 1 là cá to hơn, `hiemTroLen` nhân trọng số bậc Hiếm trở lên, `kn` nhân kinh nghiệm mỗi con), `moTa` (câu vui dưới tên); chữ tác dụng tính từ `hieuUng` |
| `thuongSoCa` | object theo id map | mốc thưởng Sổ cá: mảng mốc theo thứ tự, mỗi mốc `so` (số loài đã mở ở map đó, hoặc `"het"` là đủ mọi loài), `thuong` như thưởng nhiệm vụ (`xu`, `kn`, `moi`, `vatLieu`), `danhHieu` (tuỳ chọn, id trong `danhHieu`, chỉ để ghi kèm trên thẻ mốc: danh hiệu vẫn trao theo luật của nó); người chơi lưu khoá mốc đã nhận (`S.soCaNhan[map]`, khoá là `so` dạng chữ) nên đổi `so` của mốc cũ là người chơi nhận lại được |
| `danhHieu` | mảng (13) | xem mục Danh hiệu |
| `noiThat` | mảng (36 món), đặt trước `xe`, script ghi | xem mục Nội thất |
| `nha` | mảng (3 cấp), sau `noiThat`, sửa tay | xem mục Nội thất (cấp nhà) |
| `xe` | mảng (8 xe), khoá cuối file, script ghi | xem mục Phương tiện |

- `hiem` dùng cùng bậc với sinh vật: `rac`, `thuong`, `kha`, `hiem`, `quy`, `huyen-thoai`, `than-thoai` (nhãn và màu ở `game/bac-hiem.js`, `game/tokens.css`).
- Giá tính bằng xu, theo thang tiền câu cá (rác 1 đến 8 xu, cá Thường 14 đến 60 xu, Khá 120 đến 240 xu; câu giỏi ở Bến Ông Ba khoảng 180 đến 230 xu mỗi phút): vài chuyến câu là mua được một món đồ rẻ, Cần Máy khoảng 20 đến 26 phút ở Bến Ông Ba, 15 tới 18 phút ở Phố Cầu Son.
- Đồ uống chỉ lời chút ít khi câu giỏi (trà đá, cà phê sữa đá ở hồ, quanh đảo Phố Cầu Son: thêm khoảng 10 tới 30 xu mỗi phút sau khi trừ tiền ly), sinh tố bơ và nước mía lỗ nếu chỉ tính xu; mô phỏng ở `game/README.md` mục 6, Quán nước, đơn bà Sáu, sổ cá có thưởng.
- Cần Khương Tử Nha (`huyen-thoai`, `nguon: "Rơi từ chúa vùng"`) và skin Xương Kraken (`nguon: "Sự kiện Kraken Mẹ"`) không có `gia`, nên không bán.
- Đồ bán: 27 món có `gia`, 9 món cũ (ba lỗ, áo dài đỏ, quần đùi, dép lào đỏ, nón lá, mũ tai bèo, khăn đóng; 80 đến 1.200 xu), 14 món mới (áo thun in cá 320, áo phông Tết 450, sơ mi ca rô 400, áo khoác gió 650, váy hoa 700, quần jean 350, short kaki 220, dép tổ ong 120, giày thể thao 500, tóc xoăn 400, tóc mái bằng 400, mũ rơm 250, nón bảo hiểm 450, khăn rằn quàng cổ 200) và 4 đồ lễ (áo dài Tết 2.500 `le: "tet"`, nón ông sao 800 `le: "trung-thu"`, khăn rằn quấn đầu 600 `le: "doan-ngo"`, nón giấy năm mới 700 `le: "tet-duong-lich"`); bảng mô tả ở `nhan-vat/README.md`, mục Đồ bán cho người chơi.
  Shop cô Mai bán mọi món có giá; Ông Ba chỉ bán 9 món cũ, mũ rơm, dép tổ ong, khăn rằn và 4 đồ lễ (`chiBan.do` của `ong-ba` trong `npc/du-lieu.json`); đồ lễ chỉ bày đúng dịp ở cả hai chợ, mua rồi mặc quanh năm.
- Đồ chưa phát hành: đồ người nhện và mũ người nhện (nhân vật có bản quyền, chỉ để thử) và đồ riêng của NPC (Ông Ba, 9 NPC Phố Cầu Son, 6 NPC Đồi Thông), `lyDo` ghi NPC nào mặc.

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
- Mồi: `rac` là tỉ lệ ra rác (giun 17%, cám 12%, tép 8%, mồi dâu 8%, bánh mì 5%; tay không 40% là luật ở `luat-cau.js`); `hiem` nhân trọng số từng bậc cá (`{ "kha": 1.6 }`); `cho` nhân thời gian phao nổi trước khi cá cắn.
- `loai` nhân riêng từng loài (`{ "ca-tam": 4 }`): `choi.js` (`chonCa`) gắn hệ số này vào `heSo` của loài như sự kiện, `chonLoai` nhân trọng số của loài trong bậc và phần của bậc theo hệ số trung bình, nên chỉ loài đó ra nhiều hơn.
- Mồi dâu tây (`dau`, 60 xu, cô Hoa ở Đồi Thông Thác Bạc bán, `rieng`): `hiem` Hiếm, Quý x1,5, cá hồi vân x1,5, cá tầm x4, cắn nhanh hơn (x0,85), rác như tép.
  Đo bằng `xomCau.chonCa('doi-thong-thac-bac', <nước>)` ở Đồi Thông, Cần Máy, 8.000 lần mỗi mồi (giun, tép, dâu): vực thác cá hồi vân 6,9%, 13,8%, 14,2%, cá tầm 1,6%, 2,4%, 8,3%; bè cá cá tầm 1,6%, 2,7%, 8,9%; suối (không có cá hồi, cá tầm) dâu như tép, rác 7,8%.
  Vực thác có thêm cá Thường và rác "cũng ra" (`tai-lieu/thiet-ke/thiet-ke-game.md` mục 1.3), nên cá hồi vân x1,5 bù cho dâu chỉ nhân Hiếm x1,5 (tép x2,2): dâu ngang tép về cá hồi vân, hơn hẳn về cá tầm; mô phỏng xu mỗi phút với dâu ở `game/README.md` mục 6.
- Mồi chỉ trừ một con khi cá đã cắn câu (câu được, đứt dây, sổng); giật sớm, giật trễ không mất mồi.

Cách game dùng:

- `gui-man.js` đọc `can`, `skin`, `moi`, `vatLieu`, `banDongHanh`, `xe`, `nguoiMoi` và `do` (hàm `giaDo`, `phatHanh`); ảnh thẻ (`anhThe`) chọn `vat-pham/anh/` khi `id` có trong `can`, `skin`, `banDongHanh`, `xe`, còn lại chọn `sinh-vat/anh/`.
- Tủ đồ chỉ liệt kê món `phatHanh !== false`; thẻ Trang phục của chợ liệt kê món có `gia`.
- `choi.js` chọn bộ đồ người câu giả từ mọi món của rig trừ món `phatHanh: false` (đồ lễ vẫn được chọn ngoài dịp).
- Trạng thái người chơi (`S.canCo`, `S.skinCo`, `S.soMoi`, `S.vatLieu`, `S.doCo`, `S.xe.co`) lưu theo id, nên đổi `id` là mất món trong bản lưu cũ.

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

Xe là diễn viên mềm (`AGENTS.md` mục 3, 6): ảnh AI giữ độ phân giải gốc (khoảng 6-12 px ảnh mỗi ô map), cùng nét viền nâu, đổ bóng như ảnh gốc nhân vật, không thu về lưới, không ép bảng màu.
Mỗi xe có 8 hướng: `xuong`, `xuong-trai`, `trai`, `len-trai`, `len` vẽ riêng (cùng một sheet AI, cùng camera hơi từ trên xuống); `xuong-phai`, `phai`, `len-phai` lật ngang từ hướng trái tương ứng.
Xe không logo, không chữ nhãn hiệu, biển số trống; tên bán không ghi nhãn hiệu thật.

Cỡ duyệt trong game (ô map, rộng x cao; người cao 57 ô):

| Xe | `xuong` | `xuong-trai` | `trai` | `len-trai` | `len` |
| --- | --- | --- | --- | --- | --- |
| `xe-dap` | 22 x 35 | 35 x 39 | 52 x 37 | 33 x 39 | 24 x 38 |
| `xe-cub` | 26 x 44 | 44 x 46 | 57 x 44 | 32 x 45 | 27 x 46 |
| `xe-dream` | 28 x 56 | 42 x 50 | 60 x 46 | 34 x 49 | 27 x 50 |
| `xe-may` | 33 x 49 | 46 x 51 | 57 x 47 | 43 x 55 | 35 x 53 |
| `xe-air-blade` | 30 x 48 | 42 x 49 | 64 x 47 | 41 x 50 | 30 x 50 |
| `xe-sh` | 32 x 48 | 47 x 50 | 63 x 47 | 43 x 51 | 29 x 49 |
| `vf3` | 75 x 74 | 95 x 78 | 112 x 75 | 94 x 76 | 66 x 74 |
| `sieu-xe` | 75 x 42 | 119 x 43 | 142 x 40 | 106 x 44 | 74 x 39 |

### Xe vẽ theo xe thật

Năm xe thêm sau vẽ sát xe thật (người dùng yêu cầu), giữ nét game; chị Hai bán cả tám xe (showroom liệt kê mọi mục của khoá `xe` theo giá).

| `id` | Tên bán | Giá xu | `tocDo` | Xe thật | Ảnh tham chiếu |
| --- | --- | --- | --- | --- | --- |
| `xe-cub` | Xe Cúp 50 | 5.000 | 1,6 | Honda Super Cub 50 Super Custom 1983, xanh ngọc kem | ảnh ngang global.honda (`/en/Cub/models/1983_super-cub-50-super-custom`) |
| `xe-dream` | Xe số Giấc Mơ | 7.000 | 1,7 | Honda Dream II (Dream Thái), nâu đỏ yếm kem, có giỏ | ảnh ngang và 3/4 trước của bài VnExpress "Honda Dream II - biểu tượng nồi đồng cối đá" |
| `xe-air-blade` | Xe ga Lưỡi Gió | 14.000 | 1,95 | Honda Air Blade 160 Đỏ Đen | 5 khung 360 độ honda.com.vn (`air-blade-160125`, phiên bản Tiêu Chuẩn) |
| `xe-sh` | Xe ga Sang | 30.000 | 2,0 | Honda SH160i Xám Đen | 5 khung 360 độ honda.com.vn (`sh160i125i`, phiên bản Đặc Biệt) |
| `sieu-xe` | Siêu xe Bò Tót | 120.000 | 2,5 | Lamborghini Aventador S, vàng cam, kính tối không thấy người lái | ảnh báo chí 3/4 trước, ngang, 3/4 sau (netcarshow.com, Aventador S 2017) |

- Sinh: GPT Image 2 (role image của omp), ảnh vào là sheet xe đã duyệt cùng loại (`xe-may-mem.webp` cho xe hai bánh, `vf3-mem.webp` cho siêu xe) để giữ góc nhìn, cỡ, nét; ảnh xe thật để giữ nhận dạng; Cúp và Dream thêm sheet cũ của chính xe đó để lấy đủ 5 góc vì xe thật chỉ có ảnh ngang, 3/4.
  Ảnh tham chiếu tải về để ngoài repo; mỗi sheet được main duyệt trước khi đo, dựng.
- Sheet bốn xe hai bánh mới là một hàng 5 hướng nhưng gương, bánh lấn sang dải cột của nhau, nên tách theo vùng liền (`TACH_VAT` của `dung_xe.py`: co mặt nạ alpha tới khi còn đúng 5 vùng, rồi mỗi pixel về vùng gần nhất); siêu xe 5 hàng dọc cho đủ độ phân giải xe dài.
- AI vẽ hướng lên trái của Cúp, Dream quay sang phải: script lật lại khi đọc (`latNguon`).
- Khớp nối đo trên ảnh nguồn (`toaDoNguon`): `JOINTS`, `CHE`, `HAND` nhân hệ số cỡ của hướng; thân xe cùng tông lốp (Air Blade đen, SH xám đen) thêm cung `[a1, a2]` độ vào elip bánh để phần dè, ốp trên lốp không bị lấy vào đĩa quay.
- Siêu xe giống xe điện mini: `anNguoi`, không có lớp `truoc`; `hop` 66 x 12 (ngang), 52 x 18 (chéo), 34 x 16 (dọc) theo thân dài.

### Khoá `xe` của `du-lieu.json`

Mỗi xe gồm các trường sửa tay (script giữ nguyên, không xoá; xe mới chưa có trong file thì lấy từ `THONG_TIN_TAY` của script một lần): `id`, `ten` (tên bán, không ghi nhãn hiệu thật), `gia` (xu), `tocDo` (lần tốc độ đi bộ), `moTa` (một câu dưới tên trong showroom), `hop` (hộp va chạm theo hướng nhìn, nửa rộng và nửa sâu theo ô map: `ngang` cho trái, phải; `cheo` cho bốn hướng chéo; `doc` cho xuống, lên), `nguoiLai` (tư thế người lái: `chom` độ chồm thân ở hướng nghiêng, chéo; `dap` có đạp chân theo quãng đường; xe ẩn người lái thì không có); tiếp theo là các trường do script sinh: `mem: true`, `tiLeAnh` (px thế giới mỗi px ảnh), `anNguoi` (`true` với xe điện mini và siêu xe, `false` với xe hai bánh), `lat` (hướng phải lấy ảnh hướng trái nào), `huong`.
Mỗi hướng trong `huong` (toạ độ là px của ảnh hướng đó, gốc trên trái):

| Trường | Nghĩa |
| --- | --- |
| `file` | Đường dẫn ảnh tĩnh của hướng xe. |
| `anh` | Cỡ `[rộng, cao]` px ảnh gốc. |
| `o` | Cỡ theo ô map ở tỉ lệ duyệt trong game, để đối chiếu. |
| `neo` | Tâm xe trên mặt đất `[x, y]`: đặt điểm này vào vị trí xe trong thế giới, là gốc xếp lớp theo y. |
| `ngoi` | Chỗ đặt hông người lái `[x, y]` (hoặc lưng ghế lái với xe điện mini, siêu xe). |
| `tay` | Toạ độ tay nắm lái `[x, y]` (xe hai bánh) hoặc `null` (xe điện mini, siêu xe). |
| `than` | Đường dẫn ảnh thân xe đã cắt rỗng phần bánh (`<h>-than.png`). |
| `truoc` | Đường dẫn ảnh lớp thân che phía trước người lái (`<h>-truoc.png`; xe điện mini, siêu xe không có). |
| `banh` | Mảng các bánh xe, mỗi bánh `{ file, tam: [cx, cy], banKinh: [rx, ry] }` với đĩa quay 129x129 px. |

Cách game dùng (`game/xe-ve.js` vẽ, `game/xe.js` luật, `game/xe-gui.js` showroom; mua, lên xuống, va chạm, presence ở `game/README.md` mục 6, Xe):

- Cỡ trên màn: px ảnh x `tiLeAnh` / (1672/960) x s, s là px thiết bị mỗi ô; lọc mịn có mipmap như nhân vật.
- Hướng phải: lấy ảnh theo `lat`, lật ngang cả xe quanh `neo` (bánh lật theo nên vẫn lăn đúng chiều).
- Khớp nối: bánh xe là đĩa 129x129 px xoay trong một khớp co theo elip lốp (`banKinh`), góc quay = quãng đường / bán kính dọc nên bánh lăn không trượt; khung `than` nhún nhẹ khi chạy, bánh đứng trên đất; người lái ngồi ở `ngoi`, vẽ giữa `than` và lớp che trước `truoc`, tay hướng về `tay`.

### Dựng lại

- Lệnh: `python vat-pham/cong-cu/dung_xe.py` (khoảng 30 giây); ghi ảnh `anh/xe/`, ảnh thẻ `anh/the/`, `anh/the-bong/`, khoá `xe`, ảnh màn chuyển map ở `gui/anh/chuyen-map/` và `xem/xe-8-huong.png`, in cỡ, hệ số, neo, điểm ngồi từng hướng.
- Tỉ lệ duyệt (SCALE ô map mỗi px ảnh): xe đạp 0.085, Cúp 0.088, Dream 0.09, Air Blade 0.092, SH 0.093, xe máy 0.105, siêu xe 0.15, xe điện mini 0.36692 / (1672/960); `tiLeAnh = SCALE * 1672 / 960`.
- Ảnh nguồn: GPT Image 2, nền trong suốt, tham chiếu `nhan-vat/nguon/goc/nam-xuong.png`, `nam-trai.png` (nét, viền, màu) và ảnh xe đã duyệt (dáng); một xe 5 hướng một hàng, cùng cỡ, cùng đường đất, camera hơi từ trên xuống khoảng 15 độ, chiếu song song.
  Xe máy hướng xuống của sheet cho thấy yên cao hơn đèn pha (lệch góc nhìn với các hướng khác) nên vẽ lại riêng ở camera gần ngang mắt, yên khuất sau đầu xe.
- Tách ảnh: alpha AI dưới 10 thành 0, trên 248 thành 255; cắt từng xe theo dải cột trống (sheet trong `TACH_VAT` tách theo vùng liền); sau cùng quầng mờ (alpha dưới 16) bỏ đi và pixel mờ sáng sát nền lấy màu nét viền, nên mép không có viền sáng.
- Tách khớp nối:
  - Cắt rỗng bánh xe trên ảnh tĩnh để tạo thân xe `than` bằng mặt nạ màu thân xe và hình con nhộng che càng, ống xả, bàn đạp (`CHE`).
  - Tạo đĩa bánh quay 129x129 px `banh`: lấy mẫu nan, mâm và lốp; bù vùng khuất bằng đối xứng (xe đạp) và trung bình vành tròn 48 dải bán kính chuẩn hoá; che mặt nạ tròn 128 px.
  - Tách lớp thân che người lái `truoc` theo hình chữ nhật từng hướng (xe hai bánh; xe điện mini, siêu xe không có lớp này).
- Ảnh thẻ: cắt từ hướng `xuong-trai`, thu về cạnh dài tối đa 384 px có lề, ghi `anh/the/<id>.webp` và `anh/the-bong/<id>.webp` cho GUI chợ.
- Script tự đo phần còn lại:
  - Điểm chạm: hàng thấp nhất của bóng quanh `cham`.
  - Độ nghiêng camera `k` (px dọc mỗi px sâu): ở hai hướng chéo, cos b = khoảng cách ngang hai điểm chạm / chiều dài cơ sở (hướng trái), k = chênh dọc / (chiều dài cơ sở x sin b).
  - `neo`: giữa hai điểm chạm; hướng `xuong`, `len` lùi từ điểm chạm bánh gần lên nửa chiều dài cơ sở x k; xe điện mini lùi thêm nửa vệt bánh về phía xa.
  - Cỡ từng hướng: cao tay lái và cao yên tính từ `neo` (trừ phần cao do chiều sâu x k) phải bằng hướng trái; ảnh hướng đó phóng hoặc thu mịn theo trung bình nhân hai tỉ số, nên mọi hướng một `tiLeAnh`.
  - Yên khuất ở hướng `xuong` (xe máy, xe đạp): `ngoi` tính từ yên đo ở hướng trái cộng độ lùi của yên x k.
- Ảnh duyệt `xem/xe-8-huong.png`: trên là bảng s = 2 (cỡ duyệt thật trong game, người mềm đứng cạnh xe ghép đủ lớp `than`, `banh`, `truoc`), dưới là bảng phóng s = 4 có dấu `neo` (xanh lá), `ngoi` (đỏ), `tay` (xanh dương) và các elip bánh xe.

## Thú cưng

| Loài | Giá xu | Cao lúc ngồi (ô) | Nết riêng |
| --- | --- | --- | --- |
| Mèo Mướp Xin Cá | 9.000 | 22 | Cứ 10 cá câu được xin một cá Thường nhỏ trong giỏ; no bụng nhân thời gian chờ cá cắn 0,8. |
| Chó Vàng Đào Giun | 10.000 | 24 | Mỗi 180 giây chơi có 35% đào được 1 giun; no bụng tăng lên 65%. |
| Vịt Con Mò Rác | 6.000 | 14 | Cạnh nước mỗi 180 giây có 35% mò được một rác thường đúng map và loại nước để bán (không ra rác hiếm `hiemHon` như Heo Đất, Điện Thoại Cục Gạch Vàng); no bụng tăng lên 65%; giỏ đầy thì không thêm. |
| Gà Con Nhặt Vảy | 7.000 | 12 | Mỗi 210 giây chơi có 35% nhặt được 1 vảy cá; no bụng tăng lên 65%. |

Hạt giá 30 xu mỗi phần, no bụng 300 giây chơi; không cộng dồn khi bé đang no.
Giá nhắm tới khoảng 40-60 phút chơi ở thang tiền hiện tại; số liệu duy nhất ở `du-lieu.json`.
Mèo chỉ lấy cá có cỡ không lớn hơn trung điểm khoảng cỡ loài, không ăn cá hiếm hay rác.
Nếu chưa có cá nhỏ thì giữ lượt xin, không xoá kỷ lục, sổ cá hay kinh nghiệm đã nhận.

### Dựng và hình ảnh

Chạy `python vat-pham/cong-cu/dung_thu_cung.py` sau khi chốt dữ liệu và nguồn (vài giây).
Sheet AI không chia lưới đều (sprite hàng này lấn sang ô hàng kia), nên script tách theo vùng liền của alpha trên cả sheet (nới 2 px để chân, tai rời vẫn chung một sprite, bỏ vết nhỏ hơn 0,2% sheet), xếp hàng theo tâm dọc, cột theo tâm ngang; sheet phải ra đúng 18 vùng, sai là báo lỗi.
Script giữ nguyên nét mềm, màu và alpha mép, chỉ bỏ phần sprite bên cạnh lọt vào hộp và RGB rác ở alpha thấp.
Neo đất: đáy hộp sprite, ngang là trung vị các cột có điểm ở 12% dưới cùng (giữa các chân, không theo đuôi).
Một hệ số cỡ cho mọi tư thế của cùng loài, lấy chiều cao lúc ngồi hướng xuống làm mốc; nằm không phóng to, nhảy không co nhỏ.
Mỗi sheet có hai bước đi, ngồi, nằm, xin ăn, vui; hướng xuống, trái, lên, hướng phải lật trái.
Ảnh thẻ (`anh/the/`, `anh/the-bong/`) của cả bốn loài là tư thế ngồi hướng xuống của chính sheet mềm, nên thẻ ở tiệm trông đúng con người chơi nhận; ảnh x1 pixel cũ của mèo mướp giữ nguyên.
Ảnh duyệt `xem/thu-cung.png`: mỗi khung cỡ x3 trong game, đứng trên đường đất nâu, chấm đỏ là neo.

### Module và móc nối game

- `game/thu-cung.js`: luật sở hữu, mua, chọn, đặt tên, cho ăn, nết và dữ liệu presence; không DOM/Pixi.
  Tên bé chỉ chữ, số, khoảng trắng và `_ . -`, tối đa 16 ký tự, qua bộ lọc chat (từ cấm, link, số điện thoại); chưa đặt thì gọi bằng hai chữ đầu tên loài ("Mèo Mướp", "Chó Vàng").
- `game/thu-cung-canh.js`: diễn viên mềm xếp theo y, có bóng mềm dưới chân như người (`canh.texBong`), tên là nhãn HTML `.ten-nv.thu` nhỏ hơn tên người một bậc (thú người khác chỉ hiện tên khi ở gần mình).
  Đi theo: bước lại đúng vệt chân của chủ (chỗ chủ đã đứng được nên không lội nước, không xuyên vật), cách sau khoảng 24 ô, tốc độ theo phần vệt còn dư (tối đa 175 ô/giây, nhân hệ số tốc độ xe khi chủ cưỡi xe) nên đi đều, không đi rồi đứng; đổi khung bước theo quãng đã đi.
  Chủ dừng: thú ra ngồi cạnh, bên không quay ra nước, không sát chân người hay thú khác, đường thẳng tới đó đi được; không có chỗ thì ngồi sau lưng chủ trên vệt.
  Câu thì ngồi canh, nghỉ hơn 12 giây thì nằm, thỉnh thoảng xin ăn, chủ giơ cá thì nhảy vui.
  Chủ đổi map, qua cổng, xe buýt, dịch chuyển xa hay vừa hiện lại sau khi khuất thì đặt lại thú cạnh chủ; chưa có chỗ trống thì chưa hiện (không đè lên chân chủ); chủ bị gỡ thì gỡ thú.
- `game/thu-cung-gui.js`: màn thú cưng (tab Thú cưng, Đồ ăn) dùng khung, chip, dòng hàng sẵn có, màn đặt tên dùng ô `.o-nhap` (Enter là lưu); NPC có `thuCung.nut` mở tiệm.
  Mua thú và hạt chỉ khi đứng gần Bé Na; mở từ tiệm thì mua, đặt tên, cho ăn xong vẫn ở tiệm; dẫn đi, để ở nhà, đặt tên, cho ăn dùng thú đã sở hữu ở mọi nơi.

Trạng thái `S.thuCung` phải khởi tạo trước `napS`: `{co: [], dang: '', ten: {}, no: {}, demCa: 0, tim: 0, doAn: 0}`.
`co` là mảng id đã mua, `dang` là id đang dẫn hoặc chuỗi rỗng, `ten` và `no` là object theo id.
Lưu đám mây (`game/luu-may.js`, `gop`): con đã mua ở bên nào cũng giữ, tên đã đặt bên mới phủ bên kia, giây no lấy lớn hơn, hạt cộng như đồ đếm theo bản gốc; con đang dẫn, bộ đếm cá, đồng hồ nết theo bản mới.
Nết chỉ chạy ở máy người sở hữu thú: gọi `capNhat(dt, {ganNuoc, map, loaiNuoc})` khi đang chơi và tab hiện, gọi `khiCauDuoc(id, cm)` sau khi GUI đã thêm cá vào giỏ.
`heSoCho()` nhân vào hệ số chờ hiện có, không thay nết cần hay đồ uống.
`loaiRac(map, loaiNuoc)` lấy loài rác từ dữ liệu sinh vật thật, không có danh sách rác chép riêng.
`khiTimDuoc(id)` gọi `lamViec(khoá-chủ)` của cảnh: chó cào chân đào, gà cúi mổ, vịt bơi tới điểm nước thật, lặn rồi quay về bờ.
`hoSo()` trả `{id, ten}` hoặc `null` để gửi presence; bên nhận kiểm id có trong dữ liệu và lọc tên trước khi đưa vào cảnh.
Mỗi người chỉ có một thú đang dẫn; thú người giả và người thật dùng cùng diễn viên, không chạy nết ở máy người xem.

## Nội thất

Đồ đặt trong nhà riêng (`tai-lieu/thiet-ke/thiet-ke-game.md` mục 7.2, map nhà ở `map/README.md` mục 16); bán ở cô Út (Phố Cầu Son, `cho.nhom` có `noiThat`).
Nội thất là cảnh pixel như vật map (`AGENTS.md` mục 3): 1 px ảnh = 1 ô map, cỡ theo người cao 57 ô, 59 màu gốc của `map/cong-cu/bang-mau.json`, alpha cứng, viền ngoài 1 ô `#3F2E2B`.

| Đường | Nội dung |
| --- | --- |
| `nguon/noi-that-1.webp` .. `noi-that-4.webp` | 4 sheet GPT Image 2 nền trong suốt (tham chiếu Bến Ông Ba và đồ thư viện map), 8-10 món mỗi sheet vẽ nhỏ để ô AI gần ô đích. |
| `cong-cu/dung_noi_that.py` | Bảng `MON` (sheet, số thứ tự vật, rộng ô, sâu hộp chân, trường tay ban đầu), dựng ảnh, thẻ, khoá `noiThat`, ảnh duyệt. |
| `anh/noi-that/<id>.png`, `<id>-lat.png` | Ảnh pixel từng món; bản lật ngang khi `xoay`. |
| `anh/the/<id>.webp`, `anh/the-bong/<id>.webp` | Ảnh thẻ GUI cắt từ sheet AI (alpha mịn, cạnh dài tối đa 384 px) và bóng `#16262C`. |
| `xem/noi-that.png` | Ảnh duyệt: mọi món x3 theo nhóm, khung đỏ là hộp chân, khung xanh là màn tivi, người làm thước 57 ô. |

Mỗi mục `noiThat`:

| Trường | Ai ghi | Nghĩa |
| --- | --- | --- |
| `id`, `ten`, `gia`, `capNha`, `nhom`, `chan`, `xoay`, `moTa` | tay (script giữ nguyên; món mới lấy giá trị đầu ở `MON`) | `capNha` là cấp nhà tối thiểu; `nhom`: `giuong`, `ban`, `ghe`, `tu`, `dien-tu`, `trang-tri`, `tham` (phẳng trên sàn, vẽ dưới mọi thứ), `tranh` (treo trong `nha.tuongTreo` của map nhà); `chan` là có chặn đi không; `xoay` là có bản lật ngang |
| `kich` | script | `[rộng, sâu]` hộp chân (ô); món phẳng và đồ treo thì bằng cả ảnh |
| `neo` | script | góc trên trái hộp chân trong ảnh: đặt món ở ô (x, y) (`S.nha.noiThat`) là vẽ ảnh ở (x - neo[0], y - neo[1]); xếp lớp theo y + kich[1] |
| `co` | script | cỡ ảnh `[w, h]` |
| `anh`, `anhLat` | script | đường ảnh tính từ gốc repo |
| `manHinh` | script | tivi: `[x, y, w, h]` màn hình tính từ `neo` (y âm là phía trên hộp chân), màn tối phẳng `#362824` viền máy `#44473A`, game đặt khung YouTube đúng chỗ này |

Cách dựng mỗi món: tách vật trong sheet (`map/cong-cu/tach_vat.py`), bắt lưới đều mỗi ô = bề rộng vật / rộng đích (`bat_luoi_deu`), ánh xạ Lab (bỏ 2 màu tím; tranh cá bỏ thêm xám rêu), lọc đa số 3x3 bớt lấm tấm (màu gần nhau, giữ viền và chi tiết khác hẳn), tivi tô lại màn phẳng.
Dựng lại: `python vat-pham/cong-cu/dung_noi_that.py` (khoảng 20 giây); món mới thì thêm vào sheet mới `nguon/noi-that-<n>.webp` và một dòng `MON`, không đổi thứ tự vật trong sheet cũ.

36 món: giường tre, giường nệm; bàn trà, bàn ăn (lồng bàn), bàn thờ nhỏ; ghế gỗ, ghế nhựa đỏ, võng xếp, sofa; tủ chén, kệ sách, tủ quần áo; tivi nhỏ, vừa, lớn, loa thùng, quạt cây, bếp ga, tủ lạnh, máy hát đĩa than, bàn DJ, đèn disco; đèn dầu, đèn ngủ, bình hoa sen, chậu kiểng, bếp củi, bể cá mini, giỏ cá, gương đứng; chiếu cói, thảm hoa văn; tranh cá chép, lịch bloc, đồng hồ quả lắc, xe đạp treo tường.
Giá 60 đến 9.000 xu (nhà cấp 1 giá 15.000 xu); đồ cấp 1 là đồ quê, cấp 2 đồ nhà gạch (sofa, giường nệm, tủ lạnh...), cấp 3 bàn DJ, đèn disco.

Cấp nhà `nha`: `{ cap, ten, gia, map }` (Nhà lá 15.000, Nhà gạch 60.000, Nhà lầu 200.000 xu; `map` là map nhà `map/nha-cap-<cap>/`); mua cấp 1 rồi nâng lần lượt ở cô Út (thẻ `nha`, `noiThat` của khung chợ).
Trong game (`game/nha.js`, `game/README.md` mục 6 "Nhà riêng"): món chỉ mua được khi nhà đủ `capNha`; đồ sàn có chặn không đè nhau, đồ `chan: false` (đèn dầu) đứng trên đồ có chặn và vẽ trên đồ đó, thảm (`nhom: "tham"`) nằm dưới mọi thứ, đồ `nhom: "tranh"` chỉ treo trong `nha.tuongTreo` của map nhà.

## Thêm vật phẩm mới

- Cần hoặc skin: thêm ảnh x1 và bóng cùng tên `<id>.png` vào `anh/x1/`, `anh/bong/` (viền 1 px `#2A1A14`, alpha 0 hoặc 255, bảng màu chung `cong-cu-chung/bang-mau-chung.npy`), rồi thêm mục vào `can` hoặc `skin`; giữ ảnh nguồn ở `nguon/`.
  Cần có `chiSo` đủ 4 hàng ("Sức kéo", "Độ bền", "Tầm quăng", "Độ nhạy"), `hieuUng` nếu nết ẩn có tác dụng trong vòng câu (mục "Cần và mồi trong vòng câu"), và `net`; hình cần trong tay vẽ bằng code ở `game/can-cau.js` (thêm mục vào `KIEU_CAN`, `DAC_TA`).
- Mồi: thêm icon pixel `gui/anh/icon-px/<icon>-<cỡ>.png` (ảnh nguồn và lệnh dựng ở `gui/README.md`, mục Icon), thêm mục vào `moi` với `rac` (và `hiem`, `loai`, `cho` nếu mồi đổi bậc cá, loài hay tốc độ cắn); mồi chỉ một NPC bán thì thêm `rieng: true` và id mồi vào `chiBan.moi` của NPC đó; mồi tặng người mới ghi ở `thuong.moi` của bước chuỗi người mới (`npc/du-lieu.json`).
- Vật liệu: thêm icon và mục vào `vatLieu`; vật liệu nào tiêu ở đâu là luật trong `gui-man.js` (hiện chỉ vảy cá dùng để nâng cấp cần).
- Đồ mặc mới: làm trong rig (`nhan-vat/README.md`, mục thêm món), rồi thêm `"<id món>": { "gia": ... }` vào `do` để bán ở chợ, hoặc `{ "phatHanh": false, ... }` nếu chưa bán.
- Bạn đồng hành: thêm sheet mềm theo cấu trúc mục Thú cưng, thêm dữ liệu `banDongHanh` rồi chạy `dung_thu_cung.py`; không dùng sprite pixel làm diễn viên trên cảnh.
- Xe mới: thêm sheet AI 5 hướng vào `nguon/` (sheet lấn cột thì thêm vào `TACH_VAT`), thêm mục vào `XE`, `SCALE` và các bảng `JOINTS`, `CHE`, `HAND`, `THONG_TIN_TAY` (giá, tốc độ, mô tả, `hop`, `nguoiLai` ban đầu), luật màu thân trong `get_body_mask` của `cong-cu/dung_xe.py` rồi chạy lệnh; xe kín không thấy người lái thêm vào `XE_HOI`.

## Chỗ còn yếu

- Nội thất: cấu tạo theo sheet AI nên vài món còn hơi lấm tấm khi phóng to (tủ quần áo, bể cá); lịch bloc là tờ đỏ trống (không vẽ chữ); đèn disco, bàn DJ chưa có hoạt ảnh sáng.
- Nết ẩn có tác dụng ngay cả khi người chơi chưa "lộ" nết (`netKhoa`); chưa có cơ chế lộ nết.
- Danh hiệu `loai: "dem"` (Khai Cần Đón Tết, Tay Câu Đoan Ngọ, Bạn Câu Trăng Rằm, Lộc Cá Đầu Năm) đếm theo khoá `dem` mà việc lễ của Ông Ba ghi ở `danhHieuDem`; chưa có thưởng riêng ngoài danh hiệu.
- Đồ uống chỉ có tác dụng cho người uống, không có hình nhân vật cầm ly; chưa có ly nào bán theo giờ trong ngày hay theo map.
- Giá, cấp mở mua, chỉ số là số tạm để chơi thử.
- 7 ảnh x1 và bóng không dựng lại được bằng lệnh; muốn đổi phải vẽ lại thủ công từ sheet nguồn.
- Hướng chéo: trục xe trên ảnh chỉ nghiêng khoảng 10-15 độ so với phương ngang (kiểu góc 3/4 của AI), không phải 45 độ của hướng đi chéo trên màn; game chọn ảnh theo cùng 8 góc 45 độ như người (`huongTheo8`) nên lúc chạy chéo xe trông hơi ngang hơn hướng đi.
- Hộp va chạm `hop` là hình chữ nhật theo trục map, đo tay theo ảnh: hướng chéo của xe điện mini (dài) chỉ là hộp gần đúng nên mũi xe có thể chồm nhẹ lên mép vật khi lách chỗ hẹp (game lùi về hộp nhỏ nhất của xe để không kẹt).
- Người lái là rig đứng có chân một mảnh (không có gối): ngồi xe là chân xoay cả khúc ra trước; hai tay cùng vươn về một điểm tay lái `tay` (chưa có hai điểm tay nắm trái, phải).
- AI vẽ mỗi hướng lệch nhau tới khoảng 10% (xe máy `len-trai`, `len` phải phóng 1,1 lần; xe đạp `xuong` thu 0,92) và cao yên, cao tay lái không khớp nhau hoàn toàn trong một hướng (lệch 3-8%); hệ số là trung bình hai số đo.
- `k` lấy từ hai hướng chéo (xe máy 0,21, xe đạp 0,10, VF 3 0,18, năm xe mới khoảng 0,12-0,17): các sheet AI không cùng một độ nghiêng camera.
- Đĩa bánh xe mới lấy từ ảnh tĩnh: nan, phanh đĩa của bánh chỉ thấy một phần (bị phuộc, ống xả che) được bù bằng trung bình vành nên đĩa quay hơi mờ ở chỗ khuất; xe nhìn nhỏ trong game nên khó thấy.
- Điểm ngồi ở hướng `xuong` của xe máy, xe đạp là số tính hình học do yên khuất sau đầu xe; điểm ngồi xe điện mini là ước lượng lưng ghế qua kính, ở `len-trai` khó phân ghế nào.
- Moay-ơ vẽ bởi AI thường hơi lệch tâm elip lốp nên khớp quay đặt theo tâm elip lốp ngoài thay vì tâm moay-ơ.
- Số đo tay (`JOINTS`, `CHE`, `HAND`, `cham`, `ngoi`) gắn chặt với ảnh nguồn hiện tại: vẽ lại sheet là phải đo lại.
