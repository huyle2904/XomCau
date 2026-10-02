# NPC

Người trong map không phải người chơi.
Bến Ông Ba: Ông Ba, Chú Tư Lưới, Cụ Tám, Cụ Chín, Bé Bin; Ao Làng (map cũ): Bà Năm.
Phố Cầu Son (map đang dựng, id cố định để JSON map dùng): `chu-bay`, `anh-tuan`, `co-mai`, `be-na`, `chi-hai`, `co-ba`, `ba-sau`, `ong-tu`, `bac-tai-xe-khach`.
NPC không có ảnh riêng: game vẽ NPC bằng rig nhân vật (`nhan-vat/anh/rig.json`, bộ vẽ `game/rig-nhan-vat.js`) mặc bộ đồ khai ở đây.
Luật hình ảnh chung ở `AGENTS.md`.

## Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `du-lieu.json` | Nguồn duy nhất của thông tin NPC: tên, bộ đồ, vai, lời nói chuyện, cửa hàng. |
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
`canh.js` ghi đè `ten`, `tp` của JSON map bằng dữ liệu ở đây; `choi.js` lấy `vai`, cho mọi NPC có trong file bấm được (nhân vật đi tới rồi mở hộp nói chuyện) và chọn NPC cho nút Chợ (phím H): NPC trong map thu mua cá (`ban`), hoặc bán đúng thẻ cần mở; `gui-man.js` vẽ hộp nói chuyện (`veNpc`) và cửa hàng (`veCho`).

### Thêm việc mới cho NPC (nhiệm vụ, trao đổi đồ)

Mỗi việc là một khoá riêng cạnh `cho` (ví dụ sau này `nhiemVu`, `doiDo`), NPC nào không có việc đó thì không có khoá, không ghi khoá rỗng.
Hộp nói chuyện hiện một nút cho mỗi việc NPC có, theo bảng `VIEC_NPC` trong `game/gui-man.js` (hiện chỉ có `cho` với nút "Xem hàng").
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
- 9 NPC Phố Cầu Son đã có dữ liệu nhưng chưa có trong game tới khi map Phố Cầu Son vào game.
- Bé Na (bạn đồng hành) và chị Hai (xe) tạm chỉ nói chuyện: chờ `vat-pham/du-lieu.json` có giá cho bạn đồng hành, xe và game có cơ chế sở hữu, hành vi của chúng rồi mới thêm `cho` với nhóm mới.
- Chú Bảy chưa bán đồ uống, ông Tư và bác tài chỉ nói chuyện; bác tài chưa nối với cổng bến xe khách lên Đồi Thông.
- Bà Sáu chưa có "đặc sản theo ngày" (phác thảo Phố Cầu Son mục 5): giá thu mua như Ông Ba, Bà Năm (cá Chép gấp đôi theo tin loa phường).
- Chú Tư Lưới chỉ nói chuyện; bảng ở `tai-lieu/thiet-ke/thiet-ke-game.md` mục 1.1 ghi chú Tư bán giun, chưa thêm vì Ông Ba đã bán mồi ở cùng map.
