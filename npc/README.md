# NPC

Người trong map không phải người chơi.
Bến Ông Ba: Ông Ba, Chú Tư Lưới, Cụ Tám, Cụ Chín, Bé Bin; Ao Làng (map cũ, đang ẩn khỏi game): Bà Năm.
Phố Cầu Son (có trong game, chỗ đứng ở mục `npc` của `map/pho-cau-son/pho-cau-son.json`): `chu-bay`, `anh-tuan`, `co-mai`, `be-na`, `chi-hai`, `co-ba`, `ba-sau`, `ong-tu`, `bac-tai-xe-khach`.
NPC không có ảnh riêng: game vẽ NPC bằng rig nhân vật (`nhan-vat/anh/rig.json`, bộ vẽ `game/rig-nhan-vat.js`) mặc bộ đồ khai ở đây.
Luật hình ảnh chung ở `AGENTS.md`.

## Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `du-lieu.json` | Nguồn duy nhất của thông tin NPC: tên, bộ đồ, vai, lời nói chuyện, cửa hàng, nhiệm vụ NPC giao (chuỗi người mới, việc ngày). |
| `map/<id>/<id>.json`, mục `npc` | Chỗ đứng: `id`, `x`, `y`, `huong`, `viec`. Không ghi tên hay bộ đồ ở đây. |
| `nhan-vat/anh/rig.json`, mục `tuDo` | Danh mục đồ mặc được (id tóc, áo, quần, dép, nón) để chọn bộ đồ. |
| `vat-pham/du-lieu.json`, mục `do` | Món nào chưa phát hành (`phatHanh: false`) thì người chơi và người câu giả không mặc; NPC vẫn mặc. |

## `du-lieu.json`

```json
{
  "anh-tuan": {
    "ten": "Anh Tuấn",
    "tp": {"toc": "toc-ngan", "ao": "ao-ba-lo-soc", "quan": "quan-dui-kaki", "dep": "dep-lao-do", "non": "mu-tai-beo"},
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
- `tp`: bộ đồ theo ô `toc`, `ao`, `quan`, `dep`, `non` (id món trong `rig.json` mục `tuDo`; `non` có thể `null` là không đội).
- `vai`: nhãn nhỏ dưới tên trên đầu và trên hộp nói chuyện, ví dụ "Chợ cá".
- `noi`: các câu nói chuyện (tiếng Việt, vui, không em dash; chữ in đậm dùng `<b>`). Câu đầu đổi theo ngày, mỗi NPC lệch một chút; nút "Nói tiếp" sang câu kế.
- `cho` (tuỳ chọn): NPC bán hàng, hộp nói chuyện có nút "Xem hàng".
  - `tieuDe`: tiêu đề hộp cửa hàng; `xung`: cách NPC xưng ("Bà", "Ông", "anh") trong chữ "Giỏ trống, chưa có gì bán cho Bà".
  - `nhom`: các thẻ NPC bán, theo thứ tự hiện (thẻ đầu mở trước): `ban` (thu mua cá trong giỏ), `moi` (mồi), `can` (cần và skin có giá), `do` (trang phục có giá).
  - `chiBan` (tuỳ chọn): trong một nhóm chỉ bán các id này (id trong `vat-pham/du-lieu.json`); không có thì bán mọi món có giá của nhóm.
  - `loi`: lời NPC nói ở đầu từng thẻ, đủ một câu cho mỗi nhóm trong `nhom`.
- Ông Ba, Bà Năm bán đủ 4 nhóm như trước; Phố Cầu Son mỗi NPC một tiệm: anh Tuấn (cần, mồi trừ bánh mì), cô Mai (trang phục), cô Ba (mồi bánh mì), bà Sáu (thu mua cá).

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
- `dieuKien`: `su` là sự kiện đếm, `so` là số cần (mặc định 1), `dem` là cách cộng (mặc định 1 mỗi sự kiện; `xu`: cộng số xu; `so`: cộng số món), còn lại là bộ lọc:
  - `cauDuoc` (câu được): `hiem` (danh sách bậc), `hiemTu` (từ bậc này trở lên), `khongRac`, `nuoc` (loại nước của chỗ phao, ví dụ `["muong", "ruong"]`), `map`, `kyLuc`, `lanDau`;
  - `buoc` (đổi bước câu): `buoc` (`keo` là giật trúng);
  - `ban` (bán ở chợ): `npc`, `dem: "xu"` hoặc `"so"`; `muaMoi`: `npc`, `dem: "so"`; `moMan` (mở màn GUI): `man` (ví dụ `so-ca`);
  - `noiChuyen`: chỉ dùng cho bước người mới, xong bằng nút `nut` trong hộp nói chuyện với `npc`.
- `dich` (bước người mới, mũi tên chỉ đường): `{"npc": id}`, `{"hud": "so-ca"}` (nút HUD có `data-mo` đó), hoặc `{"nuoc": true, "map": id, "diem": [x, y]}` (điểm câu theo toạ độ của map; đã đứng gần nước thì chỉ nút câu).
- `loi` (tuỳ chọn): lời NPC trong hộp nói chuyện khi đang làm bước có `dich.npc` là NPC đó; `xong` (tuỳ chọn): lời NPC khi xong bước (bóng nói trên đầu NPC và bảng tin), nên chỉ sang bước kế.
- `thuong`: `xu`, `kn` (kinh nghiệm), `can` (id cần, vào túi và cầm luôn), `moi` (`{ id: số }`), `vatLieu` (`{ id: số }`).
  Bỏ qua hướng dẫn thì vẫn nhận `can`, `moi` của các bước còn lại, bỏ `xu`, `kn`.

### Thêm việc mới cho NPC (trao đổi đồ...)

Mỗi việc là một khoá riêng cạnh `cho` (như `nhiemVu`, sau này `doiDo`), NPC nào không có việc đó thì không có khoá, không ghi khoá rỗng.
Hộp nói chuyện hiện một nút cho mỗi việc NPC có, theo bảng `VIEC_NPC` trong `game/gui-man.js` (hiện chỉ có `cho` với nút "Xem hàng"; `nhiemVu` không cần nút vì việc ngày nhận ở bảng Việc, bước người mới thay lời và nút của hộp nói chuyện).
Thêm việc: chốt định dạng của khoá mới, thêm một dòng vào `VIEC_NPC` (khoá, nút) và một màn mới trong `MAN` mà nút đó mở; các NPC cũ không phải sửa.

## Thêm NPC mới

1. Thêm một mục vào `npc` của JSON map (ví dụ `map/ben-ong-ba/ben-ong-ba.json`): `{ "id": "co-sau", "x": 640, "y": 560, "huong": "xuong", "viec": "..." }`; toạ độ theo đơn vị của map (map v2 là ô, gốc trên trái, `x, y` là điểm chân).
2. Thêm mục cùng `id` vào `du-lieu.json` với `ten`, `tp` (chọn id món trong `rig.json`), `vai`, `noi`, thêm `cho` nếu NPC bán hàng.
3. Tải lại trang (Ctrl+F5): không cần ảnh mới, không cần chạy script.
4. NPC cần món đồ riêng chưa có: thêm món vào `nhan-vat/cong-cu/nhan_vat_manh.py` (xem `nhan-vat/README.md`), chạy lại script dựng nhân vật, rồi đặt `{ "phatHanh": false, "lyDo": "..." }` cho món đó trong `vat-pham/du-lieu.json` mục `do` để người chơi không mặc được.

## Luật riêng

- Mọi món đồ NPC mặc phải nằm trong `rig.json`; không đưa ảnh NPC vẽ sẵn vào repo.
- Đồ có bản quyền (đồ người nhện) không dùng cho NPC phát hành.
- Người câu giả không phải NPC: họ sinh lúc chạy (`game/choi.js`), có tên, tóc, bộ đồ ngẫu nhiên và chỉ mặc đồ đã phát hành.

## Chỗ còn yếu

- `viec` trong JSON map (`rot-che`, `va-luoi`, `danh-co`, `chan-trau`) hiện chưa có tư thế tương ứng trong rig, nên NPC đứng yên.
- JSON map cũ `map/ao-lang/ao-lang.json` (đóng băng) vẫn còn `ten`, `tp` trong mục `npc`; game luôn lấy dữ liệu ở `du-lieu.json` trước, bản trong JSON map cũ chỉ là dự phòng.
- 9 NPC Phố Cầu Son có trong game (đã thử nói chuyện từng người và mở cửa hàng của anh Tuấn, cô Mai, cô Ba, bà Sáu); `viec` của họ (`pha-ca-phe`, `thu-can`, `treo-ao`, `choi-meo`, `lau-xe`, `rao-banh-mi`, `can-ca`, `duong-sinh`, `dung-cho-xe`) chưa có tư thế nên đứng yên.
- Bé Na (bạn đồng hành) và chị Hai (xe) tạm chỉ nói chuyện: chờ `vat-pham/du-lieu.json` có giá cho bạn đồng hành, xe và game có cơ chế sở hữu, hành vi của chúng rồi mới thêm `cho` với nhóm mới.
- Chú Bảy chưa bán đồ uống, ông Tư và bác tài chỉ nói chuyện; bác tài chưa nối với cổng bến xe khách lên Đồi Thông.
- Bà Sáu chưa có "đặc sản theo ngày" (phác thảo Phố Cầu Son mục 5): giá thu mua như Ông Ba, Bà Năm (cá Chép gấp đôi theo tin loa phường).
- Chú Tư Lưới chưa bán gì; bảng ở `tai-lieu/thiet-ke/thiet-ke-game.md` mục 1.1 ghi chú Tư bán giun, chưa thêm vì Ông Ba đã bán mồi ở cùng map (chú Tư giao việc ngày "Dọn rác dưới nước", "Sắm mồi").
