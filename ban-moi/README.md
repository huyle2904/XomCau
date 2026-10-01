# Bản mới (thử hướng hình ảnh mới, chạy song song bản cũ)

Thư mục này dựng thử hướng hình ảnh mới để người dùng chơi so với bản hiện tại (`choi.html`) rồi mới chọn.
Mọi thứ của bản mới nằm trong `ban-moi/`; không sửa, không xoá file nào ngoài thư mục này.
Chỉ được đọc (không sửa) file ngoài: ảnh chuẩn trong `02-asset-goc/`, ảnh GUI trong `03-asset-xu-ly/gui/` và `03-asset-xu-ly/x1/`, `src/vendor/`, `src/man-hinh/gui-pixel.css`, `src/man-hinh/tokens.css`, `src/man-hinh/chu-pixel.js`, phác thảo `06-thiet-ke/phac-thao-map/v2/`.
Trong thư mục này, các điểm dưới đây thay cho luật tương ứng ở `AGENTS.md` (rig ghép mảnh, `PIXEL = 1.5`, cách thu nhỏ `pixelize`); các luật khác của `AGENTS.md` vẫn giữ (chủ đề làng quê Việt, không đen tuyền, viền nâu, màu ấm, GUI mục 7, không em dash).

Mở chơi: `http://127.0.0.1:8765/ban-moi/`.

## 1. Lưới pixel chung

- Cả game một lưới: 1 ô = 1 pixel nghệ thuật; cảnh, nhân vật, cá, phao, dây câu cùng cỡ ô.
- Khung gốc 960x540 ô (người dùng đổi từ 640x360 vì nhân vật 38 ô mất nét: muốn giữ đúng đầu nhân vật AI vẽ rộng 33-35 ô); trên màn phóng nguyên lần `s = max(1, round(min(rộng px thiết bị / 960, cao px thiết bị / 540)), ceil(max(rộng px thiết bị / rộng map, cao px thiết bị / cao map)))` (x2 ở 1080p): làm tròn chứ không lấy sàn để cửa sổ cỡ vừa (ví dụ 1568x712 ở màn 125%) vẫn x2, và không bao giờ thấy hết map kèm dải nền thừa; màn lệch tỉ lệ thì thấy thêm hoặc bớt một chút map, không dải đen.
- Không xoay, không co giãn lẻ bất kỳ hình nào; chỉ được lật ngang (hướng phải = lật hướng trái); toạ độ vẽ và camera làm tròn về ô nguyên.
- Đổi đơn vị từ bản cũ: 1 ô bằng khoảng 1,74 px thế giới cũ (1672 px cũ = 960 ô); người cao khoảng 57 ô, đầu khoảng 30 ô; ô nền 16x16; lối đi chính rộng ít nhất 80 ô (cầu tre, bến, ván ít nhất 50 ô để trông như thật); tốc độ đi 126 ô/giây.

## 2. Cách vẽ (thay `pixelize`)

- AI (GPT Image 2 hoặc Gemini 3 Pro Image qua `generate_image` của omp) vẽ thẳng pixel art khối vuông đều, nêu rõ số ô; không vẽ ảnh mịn rồi thu nhỏ.
- Bắt đúng lưới bằng `perfect_pixel.get_perfect_pixel` hoặc `unfake` (đã cài vào Python 3.12), xoá nền, alpha cứng.
- Ánh xạ vào bảng màu chung `asset/bang-mau.json` (59 màu: 15 màu bắt buộc đầu tiên, rồi màu lấy từ ảnh không khí map v2 và nền chuẩn); thiếu màu thì chỉ nối thêm ở cuối và ghi lý do trong báo cáo.
- Sửa nét mảnh, mắt, viền trực tiếp trên lưới ô bằng code (nét liền 1 ô), không vẽ ở cỡ lớn rồi thu nhỏ.
- Viền ngoài kín 1 ô: nhân vật và vật `#3F2E2B`; cá trong cảnh `#2A1A14`.

## 3. Ai sửa gì

| Phần | Terminal | Thư mục |
| --- | --- | --- |
| Map Bến Ông Ba v2 (nền ô, vật, con vật, dữ liệu va chạm) | Vẽ map | `asset/map/`, `du-lieu/ben-ong-ba.json`, `cong-cu/map/` |
| Nhân vật khung hình, NPC, cá trong cảnh | Vẽ sinh vật | `asset/nhan-vat/`, `asset/ca/`, `du-lieu/nhan-vat.json`, `du-lieu/ca.json`, `cong-cu/nhan-vat/` |
| Bộ chạy game (vẽ, camera, đi, câu, HUD) | Lập trình | `index.html`, `src/` |
| File này, bảng màu | Main | `README.md`, `asset/bang-mau.*` |

Ảnh duyệt, ảnh soi đặt trong `xem/` (mỗi terminal đặt tên bắt đầu bằng phần của mình).

## 4. Định dạng dữ liệu (hợp đồng giữa các phần)

Mọi toạ độ tính bằng ô, gốc trên trái, y hướng xuống; đường dẫn ảnh tương đối với `ban-moi/`.

### `du-lieu/ben-ong-ba.json`

```json
{
  "id": "ben-ong-ba", "ten": "Bến Ông Ba", "o": 16,
  "kichThuoc": { "w": 1504, "h": 864 },
  "spawn": { "x": 0, "y": 0, "huong": "xuong" },
  "nen": [{ "file": "asset/map/nen-0-0.png", "x": 0, "y": 0, "w": 512, "h": 512 }],
  "vat": [{ "id": "cay-gao", "x": 0, "y": 0, "lat": false }],
  "diDuoc": [{ "ngoai": [[0, 0]], "lo": [[[0, 0]]] }],
  "nuoc": [{ "poly": [[0, 0]], "loai": "song" }],
  "camCau": [[[0, 0]]],
  "npc": [{ "id": "ong-ba", "x": 0, "y": 0, "huong": "xuong", "viec": "rot-che" }],
  "conVat": [{ "loai": "vit", "duong": [[0, 0]], "tocDo": 6 }]
}
```

- `vat[].x, y` là điểm chân (neo) của vật; vẽ xếp theo y.
- Thư viện vật `asset/map/vat.json`: `{ "<id>": { "file": "...", "khung": [[x, y, w, h]], "fps": 0, "neo": [x, y], "chan": [x0, y0, x1, y1] | null, "mo": true } }`; `khung` nhiều phần tử là hoạt ảnh lặp; `chan` là hộp chặn tính từ neo; `mo` là mờ khi người đi sau.
- Con vật, gợn nước, khói dùng cùng cách khai báo khung như vật.
- `nuoc[].loai` là kiểu nước (ví dụ `song`, `ao`, `muong`, `ruong`, `sau`), quyết định nhóm cá; `camCau` (tuỳ chọn) là chỗ nước không cho câu (giếng, vũng nhỏ).
- Không có chỗ câu cố định: xem mục 5.

### `du-lieu/nhan-vat.json`

```json
{
  "o": [72, 84], "neo": [36, 82],
  "than": { "file": "asset/nhan-vat/than.png" },
  "huong": {
    "xuong": {
      "dung": { "fps": 2, "khung": [{ "c": 0, "r": 0, "dau": [16, 20], "ngonCan": null, "tayCa": null }] }
    }
  },
  "dau": { "nam": { "file": "asset/nhan-vat/dau-nam.png", "o": [32, 32], "neo": [16, 28], "huong": { "xuong": [0, 0], "trai": [1, 0], "len": [2, 0] } } },
  "doiMau": {
    "vung": { "daCo": ["#..."], "ao": ["#...", "#...", "#..."], "tayTren": ["#..."], "tayDuoi": ["#..."], "quan": ["#...", "#..."], "ongDuoi": ["#..."], "dep": ["#...", "#..."] },
    "mon": {
      "da": { "o": "da", "daCo": ["#..."], "tayTren": ["#..."], "tayDuoi": ["#..."], "ongDuoi": ["#..."] },
      "ao-ba-ba-nau": { "o": "ao", "ao": ["#...", "#...", "#..."], "tayTren": ["#..."], "tayDuoi": ["#..."] }
    }
  },
  "non": { "non-la": { "file": "asset/nhan-vat/non-la.png", "o": [40, 24], "neo": [20, 20], "huong": { "xuong": [0, 0], "trai": [1, 0], "len": [2, 0] } } },
  "npc": { "ong-ba": { "dau": "ong-ba", "mau": { "ao": "ao-ba-ba-nau", "tayTren": "ao-ba-ba-nau", "tayDuoi": "ao-ba-ba-nau", "quan": "quan-dai-den", "ongDuoi": "quan-dai-den" } } }
}
```

- Hướng: `xuong`, `trai`, `len`; `phai` là lật `trai`.
- Tư thế: `dung`, `di`, `quang`, `cho`, `can`, `keo`, `gioCa`.
- Thân vẽ từng khung (không xoay mảnh); đầu (tóc nam, nữ, NPC) là lớp riêng theo hướng, đặt tại điểm `dau` của từng khung; nón đặt theo neo của đầu.
- `ngonCan`: ngọn cần câu trong khung (bộ chạy vẽ dây từ đây); `tayCa`: chỗ giơ cá.
- Đổi đồ bằng thay đúng các màu khoá của 7 vùng trong `doiMau.vung` (mỗi vùng 2-3 màu khoá nằm ngoài bảng màu).
- Mỗi món có trường `o` (ô đồ: `ao`, `quan`, `dep`, `da`) và màu cho mọi vùng nó tô; món `da` tô màu da cho các vùng hở, nên vùng nào không món nào che thì ra da (ví dụ áo ba lỗ để `tayTren`, `tayDuoi` màu da; áo bà ba tô cả hai).
- Đầu khoảng 36x34 ô (giữ nguyên cỡ ảnh AI đã duyệt, không thu nhỏ), nón theo cỡ đầu; cỡ thật ghi trong JSON; neo của đầu đặt đúng điểm `dau` (cổ) của khung thân.
- Bản chơi được đầu tiên ở lưới 960x540 (người dùng duyệt nhân vật A: đầu và thân AI vẽ cùng một ảnh, 40x55 ô, chưa gom màu) dùng các biến thể sau, bộ chạy phải đọc được:
  - `"dauLienThan": true`: khung thân đã có đầu, không vẽ lớp đầu; mỗi khung vẫn có điểm `dau` để đặt nón.
  - `doiMau` có thể vắng: không đổi màu, tủ đồ chỉ còn món không cần đổi màu.
  - Hướng hoặc tư thế thiếu thì dùng hướng `xuong`, tư thế `dung`.
  - `npc.<id>` có thể có bộ khung riêng: `{ "file": "...", "o": [w, h], "neo": [x, y], "dauLienThan": true, "huong": { ... } }` cùng cấu trúc như nhân vật chính.
- Bản 640x360 cũ (bị chê) cất ở `luu-640x360/`, không dùng.

### `du-lieu/ca.json`

```json
{ "ca-ro-dong": { "file": "asset/ca/ca-ro-dong.png", "neo": [10, 6], "ten": "Cá Rô Đồng", "cm": [8, 22], "map": "ben-ong-ba", "nuoc": ["muong", "ao"], "hiem": "thuong", "gia": 40 } }
```

- Cá trong cảnh rộng khoảng 21-36 ô; thẻ cá trong GUI dùng ảnh x1 có sẵn ở `03-asset-xu-ly/x1/<id>.png`.

## 5. Câu cá: đứng gần nước là câu được

- Người dùng muốn (nguyên văn): "chỉ cần đứng gần chỗ nào có nước là có thể câu được cá, chứ không cố định đứng vào ô vuông gần mép nước mới câu cá được".
- Câu được khi chân nhân vật cách mép nước gần nhất không quá 30 ô (khoảng 50 px bản cũ) và đang đứng trên chỗ đi được; không có đa giác chỗ câu.
- Hướng quăng: hướng đang quay nếu phía trước có nước trong tầm; không thì quay về phía nước gần nhất.
- Phao rơi trên nước, cách chân 36-96 ô theo hướng quăng, lệch ngang nhẹ; điểm rơi không phải nước (bờ, lá sen, vật, `camCau`) thì lùi dần về điểm nước gần nhất trong tầm.
- Bấm hoặc chạm lên mặt nước khi đang ở xa: đi tới điểm đi được gần nhất cách mép nước không quá 30 ô rồi quăng về phía điểm bấm.
- Cá ra theo `nuoc[].loai` của điểm phao rơi (`ca.json` có trường `nuoc` liệt kê các kiểu nước con đó sống).
- Ở xa nước thì nút câu mờ và hiện gợi ý "Lại gần nước để câu".
