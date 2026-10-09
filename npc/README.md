# NPC

Người trong map không phải người chơi.
Bến Cây Gạo: Ông Ba, Chú Tư Lưới, Cụ Tám, Cụ Chín, Bé Bin; Ao Làng (map cũ, đang ẩn khỏi game): Bà Năm.
Phố Cầu Son (có trong game, chỗ đứng ở mục `npc` của `map/pho-cau-son/pho-cau-son.json`): `chu-bay`, `anh-tuan`, `co-mai`, `be-na`, `chi-hai`, `co-ba`, `ba-sau`, `ong-tu`, `bac-tai-xe-khach`.
Đồi Thông Thác Bạc (có trong game, chỗ đứng ở mục `npc` của `map/doi-thong-thac-bac/doi-thong-thac-bac.json`, `map/README.md` mục 15.2, vai theo `map/phac-thao/doi-thong-thac-bac.md` mục 5): `chi-thao` (chụp ảnh check-in), `bac-lam` (kiểm lâm, đổi rác lấy quà), `co-hoa` (vườn dâu, bán mồi dâu), `anh-kiet` (trạm cắm trại), `chu-ba` (bãi ngựa), `bac-tai-xe-khach-doi` (xe khách về phố, thu mua cá: `cho` nhóm `ban`, giá chợ, để không phải về phố bán khi giỏ đầy).
Nhà riêng: `co-ut` (cô Út Nội Thất, vai "Nội thất và nhà", Phố Cầu Son trước nhà ống cửa cuốn giữa tiệm thú cưng và chung cư, toạ độ (884, 281) hệ ảnh xem trong `map/pho-cau-son/du-lieu.json`, việc `ban-noi-that`): mặc đồ bán sẵn (tóc mái bằng, sơ mi ca rô, quần jean, giày thể thao), `cho.nhom` là `nha` (mua, nâng nhà) và `noiThat` (`vat-pham/du-lieu.json` khoá `noiThat`); hai nhóm này do game nhà riêng vẽ (`tai-lieu/thiet-ke/thiet-ke-game.md` mục 7).
NPC động (không đứng một chỗ, ra theo lịch giờ chung ở cả 3 map, `npc-dong.json`, code `game/npc-dong.js`): nhân vật mạng chế (Anh Bảnh, Anh Lê Phú, Chú Trường, Bác Huấn, Anh Lâm Dẻ, Thầy Lộc) và hai trò "phá đám" của nhân vật bịa (Tư Chích chích điện, Ba Chọi bị hai công an xã dí nhảy xuống nước); thiết kế đã duyệt ở `tai-lieu/thiet-ke/npc-dong.md`, nghiên cứu nguồn ở `tai-lieu/tham-khao/nhan-vat-mang/bao-cao.md`.
NPC không có ảnh riêng: game vẽ NPC bằng nhân vật pixel B (`nhan-vat/anh/pixel/rig-pixel.json`, bộ vẽ `game/rig-nhan-vat.js`) mặc bộ đồ và gương mặt khai ở đây.
Luật hình ảnh chung ở `AGENTS.md`.

## Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `du-lieu.json` | Nguồn duy nhất của thông tin NPC: tên, bộ đồ, vai, lời nói chuyện, cửa hàng, nhiệm vụ NPC giao (chuỗi người mới, việc ngày). |
| `npc-dong.json` | NPC động: tên, vai, bộ đồ, kiểu hành vi, lịch, câu nói, thông số chích điện và nước động, tuyến xe máy mỗi map. Bỏ một nhân vật thì xoá đúng một mục trong `nhanVat`. |
| `nguoi-cau.json` | Người câu đặt sẵn mỗi map (`map.<id map>`: danh sách): `ten` kiểu tài khoản người chơi thật, `danhHieu` (tên một danh hiệu có thật), `tp` (bộ đồ đủ ô cả `mat`; thiếu thì bốc bộ đồ đã phát hành, trừ món riêng trong `tp` của người khác ở file này), `can`, `gan` `[x, y]` (đứng câu ở chỗ hợp lệ gần điểm đó nhất, được vào vùng hướng dẫn bến đá). Nhãn trên đầu như người chơi thật (tên trắng, danh hiệu vàng, ở xa vẫn hiện); câu cá, báo cá như người câu giả; mỗi người chơi thật cùng map thay một người. Hiện có: Bến Cây Gạo namtran1 (bộ Luffy), miumiu (đồ người nhện) hai bên bến đá; Phố Cầu Son cauconca, abcxyz, danhdaden; Đồi Thông Thác Bạc thuanrua, W4ve, TaoNe. |
| `map/<id>/<id>.json`, mục `npc` | Chỗ đứng: `id`, `x`, `y`, `huong`, `viec`. Không ghi tên hay bộ đồ ở đây. |
| `nhan-vat/du-lieu.json` | Danh mục đồ mặc được (id, tên tóc, áo, quần, dép, nón) và gương mặt để chọn bộ đồ. |
| `vat-pham/du-lieu.json`, mục `do` | Món nào chưa phát hành (`phatHanh: false`) thì người chơi và người câu giả không mặc; NPC vẫn mặc. |
| `xem/npc-trang-phuc.png` | Ảnh duyệt: mọi NPC đứng (`du-lieu.json`) rồi mọi NPC động (`npc-dong.json`) mặc bộ `tp` của mình (cả mặt): tên, vai, 8 hướng đứng, đi, giơ cá, pixel B phóng 2 lần; dựng cùng `python nhan-vat/cong-cu/dung_pixel.py`, đổi `tp` thì chạy lại lệnh đó. |

## `du-lieu.json`

```json
{
  "anh-tuan": {
    "ten": "Anh Tuấn",
    "tp": {"toc": "toc-ngan", "ao": "ao-gile-cau", "quan": "quan-dui-xanh", "dep": "dep-lao-do", "non": "mu-luoi-trai-reu", "mat": "nam"},
    "vai": "Tiệm đồ câu",
    "noi": ["Cần mới về đó em, cầm thử đi...", "Câu hồ phố thì dùng cám thơm..."],
    "cho": {
      "tieuDe": "Tiệm đồ câu anh Tuấn", "xung": "anh",
      "nhom": ["can", "moi"],
      "chiBan": { "moi": ["giun", "cam", "tep"] },
      "loi": { "can": "...", "moi": "..." }
    }
  }
}
```

- Khoá là `id` của NPC, trùng `id` trong mục `npc` của JSON map.
- `ten`: tên hiện trên đầu, trên hộp nói chuyện và trong cửa hàng.
- `tp`: bộ đồ theo ô `toc`, `ao`, `quan`, `dep`, `non` (id món trong `nhan-vat/du-lieu.json` mục `do`; `non` có thể `null` là không đội) và gương mặt `mat` (`nam` Tươi, `nu` Xinh, `ong` Cụ ông, `ba` Cụ bà, `ngau` Giang hồ; không có thì theo tóc). Người già mặt Cụ ông, Cụ bà; giang hồ mặt Giang hồ.
- `vai`: nhãn nhỏ dưới tên trên đầu và trên hộp nói chuyện, ví dụ "Chợ cá".
- `noi`: các câu nói chuyện (tiếng Việt, vui, không em dash; chữ in đậm dùng `<b>`). Câu đầu đổi theo ngày, mỗi NPC lệch một chút; nút "Nói tiếp" sang câu kế.
- `cho` (tuỳ chọn): NPC bán hàng, hộp nói chuyện có nút "Xem hàng".
  - `tieuDe`: tiêu đề hộp cửa hàng; `xung`: cách NPC xưng ("Bà", "Ông", "anh") trong chữ "Giỏ trống, chưa có gì bán cho Bà".
  - `nhom`: các thẻ NPC bán, theo thứ tự hiện (thẻ đầu mở trước): `ban` (thu mua cá trong giỏ), `moi` (mồi), `can` (cần và skin có giá), `do` (trang phục có giá).
  - `chiBan` (tuỳ chọn): trong một nhóm chỉ bán các id này (id trong `vat-pham/du-lieu.json`); không có thì bán mọi món có giá của nhóm.
  - `loi`: lời NPC nói ở đầu từng thẻ, đủ một câu cho mỗi nhóm trong `nhom`.
- Ông Ba, Bà Năm bán đủ 4 nhóm như trước (trừ mồi `rieng`); Ông Ba chỉ bán đồ quê trong thẻ trang phục (`chiBan.do`: 9 món cũ có giá, mũ rơm, dép tổ ong, khăn rằn quàng cổ); Phố Cầu Son mỗi NPC một tiệm: anh Tuấn (cần, mồi trừ bánh mì), cô Mai (mọi trang phục có giá), cô Ba (mồi bánh mì), bà Sáu (thu mua cá); Đồi Thông: cô Hoa (mồi dâu).
- Mồi có `rieng: true` trong `vat-pham/du-lieu.json` (mồi dâu) chỉ NPC ghi nó trong `chiBan` mới bán.
- `doiRac` (tuỳ chọn, bác Lâm): đổi rác lấy quà, hộp nói chuyện có nút "Đổi rác lấy quà" (màn của `game/viec-npc.js`).
  - `tieuDe`, `xung`, `loi` (lời ở đầu hộp đổi), `camOn` (một câu giữ sông suối sạch, ở chân hộp và chữ báo khi đổi xong).
  - `qua`: bảng quà, mỗi món rác thường đổi được bốc một dòng theo trọng số `ts`: `{"ts": 55, "thuong": {"xu": 6}}`; `thuong` như thưởng nhiệm vụ (`xu`, `moi`); `hiem: true` là quà hiếm (chữ đỏ, báo "trúng mồi hiếm").
  - Rác hiếm (`hiemHon` trong `sinh-vat/du-lieu.json`, như điện thoại vàng, heo đất) không đổi, hiện "Đồ quý, ra chợ bán".
- `checkIn` (tuỳ chọn, chị Thảo): chụp ảnh check-in, nút `nut`; bấm thì chụp vùng cảnh quanh người chơi và mở màn Khoe ở thẻ "Ảnh check-in" (`game/the-share.js`), `loi` hiện cạnh thẻ, một câu `chuThich` ngẫu nhiên viết dưới ảnh.
- `quanNuoc` (tuỳ chọn, chú Bảy): quán nước, hộp nói chuyện có nút `nut` ("Gọi nước"), mở màn của `game/quan-nuoc.js`.
  - `tieuDe` (tiêu đề màn), `loi` (lời chú ở đầu màn), `camOn` (chữ báo khi gọi xong; game nối thêm tên ly, tác dụng và số phút).
  - Đồ uống (tên, giá, phút, tác dụng) không ở đây mà ở `doUong` của `vat-pham/du-lieu.json` (một nguồn số); luật ở `game/README.md` mục 6, Quán nước, đơn bà Sáu, sổ cá có thưởng.
- `datHang` (tuỳ chọn, bà Sáu): đơn hàng mỗi ngày (`game/don-hang.js`), hộp nói chuyện có nút `nut` ("Đơn hàng của Bà"), nhãn trên đầu có "!" khi đơn hôm nay chưa đủ.
  - `tieuDe`: tiêu đề màn đơn.
  - `soCon` `[ít nhất, nhiều nhất]`: số con mỗi đơn (1 tới 2).
  - `heSoGia` `[thấp, cao]`: mỗi con trong đơn một hệ số bước 0,5 trong khoảng này (2 tới 3); giao con nào trả giá chợ của con đó (theo cm) nhân hệ số.
  - `bac`: trọng số bậc khi bốc loài (`{"thuong": 6, "kha": 3, "hiem": 1}`); bậc không có trong bảng thì không đặt (không đặt rác, cá Quý trở lên).
  - `thuongDu`: thưởng thêm khi giao đủ đơn, như thưởng nhiệm vụ (`xu`, `kn`, `moi`, `vatLieu`).
  - `loi`: câu bà nói khi mở hộp nói chuyện thay câu thường: `dat` (chưa giao con nào), `con` (còn thiếu), `du` (đủ rồi), `giao` (chữ báo khi giao một con), `duDon` (chữ báo khi đủ đơn); `{ca}` là tên các con còn thiếu, `{xu}` tiền, `{thuong}` chữ thưởng.
  - Chỉ một NPC có `datHang` (NPC đầu tiên có khoá được dùng); đơn lưu ở `S.donHang`, mỗi máy một đơn riêng.
- `xe` (tuỳ chọn, chị Hai): showroom xe, hộp nói chuyện có nút `nut` ("Xem xe"), mở màn `xe` của `game/xe-gui.js`; chỉ mua được khi đứng gần NPC này.
  Xe bán (tên, giá, tốc độ) ở khoá `xe` của `vat-pham/du-lieu.json`; luật ở `game/README.md` mục 6, Xe.
- `noiLe` (tuỳ chọn): câu NPC nói thay câu thường trong dịp lễ, khoá là id lễ trong `choi-chung/du-lieu.json` (`tet`, `doan-ngo`, `trung-thu`, `tet-duong-lich`); hiện có Ông Ba, chú Bảy, cô Mai, bà Sáu.
- `choPhien` (tuỳ chọn, Ông Ba): chợ phiên cuối tuần, `thu` là các thứ trong tuần theo ngày làng (0 Chủ nhật, 6 Thứ bảy), `heSo` là hệ số giá thu mua, `nhom` là các nhóm cá luân phiên theo tuần (`ten`, `loai` là id loài); thẻ thu mua ghi "Phiên xN" bên cạnh cá được giá, bảng Ngày hội (chip trên HUD) liệt kê nhóm tuần này.

Game đọc file này một lần lúc nạp trang (`game/du-lieu.js`, `taiDuLieu()`).
`canh.js` ghi đè `ten`, `tp` của JSON map bằng dữ liệu ở đây; `choi.js` lấy `vai`, cho mọi NPC có trong file bấm được (nhân vật đi tới rồi mở hộp nói chuyện) và chọn NPC cho nút Chợ (phím H): NPC trong map thu mua cá (`ban`), hoặc bán đúng thẻ cần mở; `gui-man.js` vẽ hộp nói chuyện (`veNpc`), cửa hàng (`veCho`) và bảng Việc (`veViec`); `game/nhiem-vu.js` đọc `nhiemVu`.

### `nhiemVu`: việc NPC giao

```json
"ong-ba": {
  "nhiemVu": [
    {
      "id": "nm-chao", "loai": "nguoiMoi",
      "ten": "Chào Ông Ba", "moTa": "Ra quán nước chào Ông Ba, Ông có quà cho người mới.",
      "dieuKien": {"su": "noiChuyen", "npc": "ong-ba"}, "dich": {"npc": "ong-ba"},
      "loi": "Chào con! ...", "nut": "Cảm ơn Ông",
      "thuong": {"can": "can-tre", "moi": {"giun": 20}}
    },
    {
      "id": "ngay-cau-5", "loai": "ngay",
      "ten": "Câu 5 con cá", "moTa": "Câu 5 con cá cho Ông coi, rác không tính nghe con.",
      "dieuKien": {"su": "cauDuoc", "so": 5, "khongRac": true},
      "thuong": {"xu": 50}
    }
  ]
}
```

- `id`: duy nhất trong cả file (bản lưu ghi theo id, đổi id là mất tiến độ đang làm); `ten`: tên việc ngắn (khung theo dõi, bảng Việc); `moTa`: một câu (bảng Việc).
  Việc ngày hiện "<tên NPC>: <moTa>" nên `moTa` viết như lời NPC nói, không lặp tên NPC; bước người mới dùng `moTa` làm lời dặn nên viết như câu sai bảo.
- `loai`: `nguoiMoi` (chuỗi người mới, làm lần lượt theo thứ tự trong file, hiện có 5 bước của Ông Ba) hoặc `ngay` (kho việc ngày: mỗi ngày bốc 3 việc, ưu tiên mỗi việc một NPC, đổi lúc 5 giờ sáng giờ Việt Nam).
  Sau này chuỗi việc riêng của một NPC thêm loại mới (ví dụ `chuoi` kèm id chuỗi) cùng định dạng, luật ở `game/nhiem-vu.js`.
- `loai: "le"` cần thêm `le` (id lễ trong `choi-chung/du-lieu.json`): việc chỉ có trong các ngày của lễ đó, thêm vào bảng Việc ngoài 3 việc ngày; việc lễ theo ngày lễ (đổi lúc 0 giờ giờ Việt Nam) chứ không theo 5 giờ của việc ngày, nên mỗi ngày lễ làm và nhận một lần, Tết 3 ngày là 3 lần; `danhHieuDem` là khoá đếm cho danh hiệu `loai: "dem"` (nhận thưởng việc này là đếm 1), ví dụ `le-tet` cho "Khai Cần Đón Tết".
- `loai: "kheNut"`: chuỗi phụ "Chuyện khe nứt" (`tai-lieu/thiet-ke/khe-nut.md` mục 6.4), mở sau chuỗi người mới, làm lần lượt song song việc ngày, xong bước là tự cộng thưởng; `an: true` là chưa mở (bỏ khỏi chuỗi): `kn-ky-vat` (dùng kỷ vật) ẩn tới khi có chỗ dùng kỷ vật.
- `keChuyen` của Ông Ba: màn mở đầu (`game/mo-dau.js`): `nut` (nút nghe lại trong hộp nói chuyện), `camera` (đích camera, ô), `khe`, `bong` (chỗ khe ánh ngọc, bóng lớn dưới nước), `buoc` (7 câu `{ "canh", "loi", "nut"?, "quaNguoiMoi"? }`; `canh`: `quan`, `o-tranh`, `khe`, `bong`, `troi-doi` (xem trước Nước xoáy), `ve`, `qua` (tặng quà bước `nm-chao`)).
- `dieuKien`: `su` là sự kiện đếm, `so` là số cần (mặc định 1), `dem` là cách cộng (mặc định 1 mỗi sự kiện; `xu`: cộng số xu; `so`: cộng số món), còn lại là bộ lọc:
  - `cauDuoc` (câu được): `hiem` (danh sách bậc), `hiemTu` (từ bậc này trở lên), `khongRac`, `nuoc` (loại nước của chỗ phao, ví dụ `["muong", "ruong"]`), `map`, `kyLuc`, `lanDau`, `troiDoi: true` (map đang Trời đổi, bản beta chỉ có Nước xoáy), `nhom` (`khe-nut` là sinh vật khe nứt);
  - `buoc` (đổi bước câu): `buoc` (`keo` là giật trúng);
  - `ban` (bán ở chợ): `npc`, `dem: "xu"` hoặc `"so"`, `nhom: "khe-nut"` (đếm số sinh vật khe nứt bán ra); `muaMoi`: `npc`, `dem: "so"`; `moMan` (mở màn GUI): `man` (ví dụ `so-ca`); `dungKyVat` để sẵn cho `kn-ky-vat`;
  - `noiChuyen`: chỉ dùng cho bước người mới, xong bằng nút `nut` trong hộp nói chuyện với `npc`.
- `dich` (bước người mới, mũi tên chỉ đường): `{"npc": id}`, `{"hud": "so-ca"}` (nút HUD có `data-mo` đó), hoặc `{"nuoc": true, "map": id, "diem": [x, y]}` (điểm câu theo toạ độ của map; đã đứng gần nước thì chỉ nút câu).
- `loi` (tuỳ chọn): lời NPC trong hộp nói chuyện khi đang làm bước có `dich.npc` là NPC đó; `xong` (tuỳ chọn): lời NPC khi xong bước (bóng nói trên đầu NPC và bảng tin), nên chỉ sang bước kế.
- `thuong`: `xu`, `kn` (kinh nghiệm), `can` (id cần, vào túi và cầm luôn), `moi` (`{ id: số }`), `vatLieu` (`{ id: số }`).
  Bỏ qua hướng dẫn thì vẫn nhận `can`, `moi` của các bước còn lại, bỏ `xu`, `kn`.

### Thêm việc mới cho NPC (trao đổi đồ...)

Mỗi việc là một khoá riêng cạnh `cho` (như `nhiemVu`, `doiRac`, `checkIn`, `quanNuoc`, `datHang`, sau này `doiDo`), NPC nào không có việc đó thì không có khoá, không ghi khoá rỗng.
Hộp nói chuyện hiện một nút cho mỗi việc NPC có, theo bảng `VIEC_NPC` trong `game/gui-man.js` (`cho` "Xem hàng", `doiRac` "Đổi rác lấy quà", `checkIn` theo `nut`; `nhiemVu` không cần nút vì việc ngày nhận ở bảng Việc, bước người mới thay lời và nút của hộp nói chuyện).
Thêm việc: chốt định dạng của khoá mới, đăng ký nút bằng `themViecNpc(khoa, nut, loi?)` của `gui-man.js` (`nut(id)` trả HTML nút có `data-lam`; `loi(id)` tuỳ chọn trả câu NPC nói khi mở hộp, `null` thì nói câu thường, như bà Sáu nhắc đơn), rồi đăng ký màn và việc của nút bằng `themMan` từ một module riêng (như `game/viec-npc.js`, `game/quan-nuoc.js`, `game/don-hang.js`); các NPC cũ không phải sửa.
Thử NPC của map chưa vào game ở mọi map: `?npcThu=bac-lam,co-hoa,chi-thao` gọi các NPC đó tới đứng thành hàng trên chỗ xuất hiện (`game/choi.js`).

## `npc-dong.json`: NPC động

```json
{
  "lechMapPhut": { "ben-ong-ba": 0, "pho-cau-son": 2, "doi-thong-thac-bac": 4 },
  "nhanVat": {
    "anh-banh": {
      "ten": "Anh Bảnh", "vai": "Dân chơi xe",
      "tp": { "toc": "toc-ngan", "ao": "ao-ba-lo-trang", "quan": "quan-jean", "dep": "giay-the-thao", "non": "non-bao-hiem" },
      "kieu": "chayXe", "xe": "xe-may",
      "lich": { "chuKyPhut": 7, "lechPhut": 1, "keoDaiGiay": 45 },
      "noi": ["Bảnh chào cả xóm nhá!", "..."],
      "noiKhi": { "song": ["Đứt cước rồi, tầm này còn gì nữa đâu mà khóc với sầu!"] }
    }
  },
  "tuyenXe": { "ben-ong-ba": [[1480, 392], [1150, 405], "..."] }
}
```

- `nhanVat`: khoá là id NPC động (không trùng NPC đứng); `ten`, `vai` hiện trên nhãn đầu (kiểu nhãn NPC, luôn hiện tên và vai); `tp` như NPC đứng (`toc` có thể `null`); mọi món đồ riêng NPC động có `phatHanh: false` trong `vat-pham/du-lieu.json`.
- `kieu`: hành vi, code ở `game/npc-dong.js`:
  - `diBo`: vào ở cổng gần người chơi, đi tới đứng cạnh người chơi (đi theo khi người chơi đi chỗ khác), quay mặt nói 1 tới 2 câu rồi về cổng; `tocDo` là hệ số tốc độ đi bộ của người chơi (126 ô/giây).
  - `chayXe`: chạy xe `xe` (id xe trong `vat-pham/du-lieu.json`, tốc độ của xe đó) theo `tuyenXe` của map; thấy người chơi thì chào câu `noi[0]`, người chơi đứng gần đường (150 ô) thì dừng 3 giây nói một câu rồi bốc đầu nhẹ chạy tiếp.
  - `chichDien`: Tư Chích, thông số `chich` (`tam` ô đứng cách khi chích, `khoaGiay`, `rungGiay`, `rungPx`, `capToiThieu`), `kieuCan` là hình cần trên tay (`chich-dien` ở `game/can-cau.js`), `tocDoChay` lúc bỏ chạy, `loa` là câu loa phường (`{map}`, `{ten}` người bị giật).
  - `biDi`: Ba Chọi, `theo` là các NPC chạy đuổi theo (kiểu `duoi`, không có `lich`), `nuocDong` (`giay`, `banKinh` ô, `heSoCho` nhân thời gian chờ cá cắn), `loa` (`{map}`).
- `lich`: ra ở mọi mốc (`lechPhut` + `lechMapPhut[map]`) + k x `chuKyPhut` theo giờ chung, dài tối đa `keoDaiGiay`; một map một NPC động một lúc (lượt bắt đầu khi NPC khác đang ra thì bỏ lượt đó).
- `noi`: câu nói lần lượt; `noiKhi` (tuỳ chọn): câu khi người chơi vừa câu được cá (`duoc`) hay vừa sổng, đứt dây (`song`) trong 20 giây.
  Câu viết lại từ câu meme đã phổ biến sang chuyện câu cá, không chửi tục, không nhắc tội danh hay đời tư người thật (luật ở `tai-lieu/thiet-ke/npc-dong.md` mục 1, 8).
- `tuyenXe`: các mốc (toạ độ ô) cho NPC chạy xe mỗi map, mốc đầu và cuối ở cổng; mốc lệch khỏi chỗ đi được (map vẽ lại) thì lấy chỗ xe đứng vừa gần nhất, các mốc nối bằng A* trên lưới hộp xe nên không vào nước, không xuyên nhà.
- Thử: `?npcDong=<id>[:giây]` chỉ cho NPC đó ra, mỗi (giây + 20) giây một lượt dài `giây` (mặc định `keoDaiGiay`), lượt đầu ra trong vòng 20 giây kể từ lúc vào map.

## Thêm NPC mới

1. Thêm một mục vào `npc` của JSON map (ví dụ `map/ben-ong-ba/ben-ong-ba.json`): `{ "id": "co-sau", "x": 640, "y": 560, "huong": "xuong", "viec": "..." }`; toạ độ theo đơn vị của map (map v2 là ô, gốc trên trái, `x, y` là điểm chân).
2. Thêm mục cùng `id` vào `du-lieu.json` với `ten`, `tp` (chọn id món và gương mặt trong `nhan-vat/du-lieu.json`), `vai`, `noi`, thêm `cho` nếu NPC bán hàng.
3. Tải lại trang (Ctrl+F5): không cần ảnh mới; chạy lại `python nhan-vat/cong-cu/dung_pixel.py` chỉ để cập nhật ảnh duyệt `xem/npc-trang-phuc.png`.
4. NPC cần món đồ riêng chưa có: vẽ món pixel B (plugin `nhan-vat/cong-cu/pixel_them_*.py`, xem `nhan-vat/README.md`), thêm tên vào `nhan-vat/du-lieu.json`, dựng lại, rồi đặt `{ "phatHanh": false, "lyDo": "..." }` cho món đó trong `vat-pham/du-lieu.json` mục `do` để người chơi không mặc được.

## Luật riêng

- Mọi món đồ NPC mặc (cả gương mặt) phải có bản pixel trong `nhan-vat/anh/pixel/rig-pixel.json` (danh mục `nhan-vat/du-lieu.json`); không đưa ảnh NPC vẽ sẵn vào repo.
- Người câu giả không phải NPC: họ sinh lúc chạy (`game/choi.js`), có tên kiểu dân xóm (xưng hô + tên gọi ở nhà, như "Cô Tư", "Bé Na"; không trùng tên NPC), tóc, bộ đồ ngẫu nhiên, chỉ mặc đồ đã phát hành; nhãn tên mờ như nhãn NPC, không danh hiệu, để không lẫn với người chơi thật.

## Chỗ còn yếu

- `viec` trong JSON map (`rot-che`, `va-luoi`, `danh-co`, `chan-trau`) hiện chưa có tư thế tương ứng trong rig, nên NPC đứng yên.
- JSON map cũ `map/ao-lang/ao-lang.json` (đóng băng) vẫn còn `ten`, `tp` trong mục `npc`; game luôn lấy dữ liệu ở `du-lieu.json` trước, bản trong JSON map cũ chỉ là dự phòng.
- 9 NPC Phố Cầu Son có trong game (đã thử nói chuyện từng người và mở cửa hàng của anh Tuấn, cô Mai, cô Ba, bà Sáu); `viec` của họ (`pha-ca-phe`, `thu-can`, `treo-ao`, `choi-meo`, `lau-xe`, `rao-banh-mi`, `can-ca`, `duong-sinh`, `dung-cho-xe`) chưa có tư thế nên đứng yên.
- 9 NPC Phố Cầu Son mặc đồ riêng theo nghề (bảng ở `nhan-vat/README.md`, mục Bộ đồ NPC và đồ bán), không bán, người câu giả không mặc; ông Tư dùng chung tóc bạc và mặt Cụ ông với Ông Ba nên nhìn gần giống Ông Ba, chỉ khác bộ đồ tập trắng.
- Chị Hai bán xe qua khoá `xe` (nút "Xem xe", không phải `cho`); Bé Na bán thú cưng qua khoá `thuCung` (nút "Tiệm thú cưng", `game/thu-cung-gui.js`).
- Ông Tư và bác tài chỉ nói chuyện; lên Đồi Thông thì đi vào cổng bến xe khách, bác tài chưa chở (bấm bác chỉ nói chuyện).
- Đơn bà Sáu bốc ngẫu nhiên ở máy người chơi (không theo hạt giống ngày) nên hai người cùng ngày có đơn khác nhau; chưa có đơn của NPC khác hay đơn theo map.
- 6 NPC Đồi Thông mặc đồ riêng theo nghề (bảng ở `nhan-vat/README.md`, mục Đồ riêng NPC Đồi Thông): áo khoác dã ngoại và mũ len (anh Kiệt), áo len tạp dề và nón rộng vành (cô Hoa), sơ mi bò và mũ cao bồi (chú Ba), đồng phục và mũ kiểm lâm (bác Lâm), áo khoác hồng đeo máy ảnh (chị Thảo), áo khoác da nâu (bác tài); vài món dùng chung đồ bán (quần jean, short kaki, giày thể thao, dép tổ ong, tóc mái bằng) và giày da, quần dài đen của NPC khác.
  Anh Kiệt (lều, ghế, đèn), chú Ba (thuê ngựa) chỉ nói chuyện; bác tài xe khách ở đồi thu mua cá (giá chợ); cô Hoa chưa bán hoa cài nón.
- 6 NPC Đồi Thông đứng ở map Đồi Thông, đã thử nói chuyện từng người và mở cửa hàng của cô Hoa trong game; đổi rác, mồi dâu, ảnh check-in vẫn thử được ở map khác bằng `?npcThu`.
- Bà Sáu chưa có "đặc sản theo ngày" (phác thảo Phố Cầu Son mục 5): giá thu mua như Ông Ba, Bà Năm (cá Chép gấp đôi theo tin loa phường).
- Chú Tư Lưới chưa bán gì; bảng ở `tai-lieu/thiet-ke/thiet-ke-game.md` mục 1.1 ghi chú Tư bán giun, chưa thêm vì Ông Ba đã bán mồi ở cùng map (chú Tư giao việc ngày "Dọn rác dưới nước", "Sắm mồi").
- NPC động không bấm nói chuyện được và không đồng bộ qua mạng: mọi người cùng map thấy NPC ra cùng lúc (giờ chung) nhưng mỗi máy cho NPC đi tới người chơi của máy đó, nên hai người đứng xa nhau thấy NPC đi hai đường khác nhau.
- Ngoại hình nhân vật mạng chế chỉ gợi qua kiểu tóc, kiểu áo (đầu trọc dây chuyền vàng, sơ mi hoa, mũ bảo hộ...), không có điệu bộ riêng: Anh Bảnh chưa có điệu múa quạt (rig chưa có tư thế múa), thay bằng dừng xe chào rồi bốc đầu nhẹ.
