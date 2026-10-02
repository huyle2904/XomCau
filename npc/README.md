# NPC

Người trong map không phải người chơi: Ông Ba, Bà Năm, Chú Tư Lưới, Cụ Tám, Cụ Chín, Bé Bin.
NPC không có ảnh riêng: game vẽ NPC bằng rig nhân vật (`nhan-vat/anh/rig.json`, bộ vẽ `game/rig-nhan-vat.js`) mặc bộ đồ khai ở đây.
Luật hình ảnh chung ở `AGENTS.md`.

## Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `du-lieu.json` | Nguồn duy nhất của thông tin NPC: tên, bộ đồ, vai, chợ, lời thoại. |
| `map/<id>/<id>.json`, mục `npc` | Chỗ đứng: `id`, `x`, `y`, `huong`, `viec`. Không ghi tên hay bộ đồ ở đây. |
| `nhan-vat/anh/rig.json`, mục `tuDo` | Danh mục đồ mặc được (id tóc, áo, quần, dép, nón) để chọn bộ đồ. |
| `vat-pham/du-lieu.json`, mục `do` | Món nào chưa phát hành (`phatHanh: false`) thì người chơi và người câu giả không mặc; NPC vẫn mặc. |

## `du-lieu.json`

```json
{
  "ong-ba": {
    "ten": "Ông Ba",
    "tp": {"toc": "toc-ong-ba", "ao": "ao-ba-ba-nau", "quan": "quan-dai-den", "dep": "dep-lao-xanh", "non": "non-la"},
    "vai": "Thu mua cá",
    "cho": {
      "tieuDe": "Ông Ba thu mua", "xung": "Ông",
      "loi": { "ban": "...", "moi": "...", "can": "...", "do": "..." }
    }
  }
}
```

- Khoá là `id` của NPC, trùng `id` trong mục `npc` của JSON map.
- `ten`: tên hiện trên đầu và trong chợ.
- `tp`: bộ đồ theo ô `toc`, `ao`, `quan`, `dep`, `non` (id món trong `rig.json` mục `tuDo`; `non` có thể `null` là không đội).
- `vai` (tuỳ chọn): nhãn nhỏ dưới tên, ví dụ "Chợ cá".
- `cho` (tuỳ chọn): có mục này thì NPC là người bán, bấm vào là nhân vật tự đi tới rồi mở chợ.
  - `tieuDe`: tiêu đề hộp thoại chợ; `xung`: cách NPC xưng ("Bà", "Ông") trong chữ "Giỏ trống, chưa có gì bán cho Bà".
  - `loi`: lời NPC nói ở 4 thẻ của chợ: `ban` (bán cá), `moi` (mồi), `can` (cần), `do` (trang phục); chữ in đậm dùng thẻ `<b>`.
- NPC không có `cho` chỉ đứng và hiện tên (hiện nay: Chú Tư Lưới, Cụ Tám, Cụ Chín, Bé Bin).

Game đọc file này một lần lúc nạp trang (`game/du-lieu.js`, `taiDuLieu()`); `canh.js` ghi đè `ten`, `tp` của JSON map bằng dữ liệu ở đây; `gui-man.js` lấy chợ; `choi.js` lấy `vai` và quyết định NPC nào bấm được.

## Thêm NPC mới

1. Thêm một mục vào `npc` của JSON map (ví dụ `map/ben-ong-ba/ben-ong-ba.json`): `{ "id": "co-sau", "x": 640, "y": 560, "huong": "xuong", "viec": "..." }`; toạ độ theo đơn vị của map (map v2 là ô, gốc trên trái, `x, y` là điểm chân).
2. Thêm mục cùng `id` vào `du-lieu.json` với `ten`, `tp` (chọn id món trong `rig.json`), thêm `vai` hoặc `cho` nếu cần.
3. Tải lại trang (Ctrl+F5): không cần ảnh mới, không cần chạy script.
4. NPC cần món đồ riêng chưa có: thêm món vào `nhan-vat/cong-cu/nhan_vat_manh.py` (xem `nhan-vat/README.md`), chạy lại script dựng nhân vật, rồi đặt `{ "phatHanh": false, "lyDo": "..." }` cho món đó trong `vat-pham/du-lieu.json` mục `do` để người chơi không mặc được.

## Luật riêng

- Mọi món đồ NPC mặc phải nằm trong `rig.json`; không đưa ảnh NPC vẽ sẵn vào repo.
- Đồ có bản quyền (đồ người nhện) không dùng cho NPC phát hành.
- Người câu giả không phải NPC: họ sinh lúc chạy (`game/choi.js`), có tên, tóc, bộ đồ ngẫu nhiên và chỉ mặc đồ đã phát hành.

## Chỗ còn yếu

- `viec` trong JSON map (`rot-che`, `va-luoi`, `danh-co`, `chan-trau`) hiện chưa có tư thế tương ứng trong rig, nên NPC đứng yên.
- JSON map cũ `map/ao-lang/ao-lang.json` (đóng băng) vẫn còn `ten`, `tp` trong mục `npc`; game luôn lấy dữ liệu ở `du-lieu.json` trước, bản trong JSON map cũ chỉ là dự phòng.
- Chỉ Ông Ba (Bến Ông Ba) và Bà Năm (Ao Làng) có chợ; Bờ Sông chưa có NPC.
