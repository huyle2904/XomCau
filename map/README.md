# Map

Thư mục này chứa mọi thứ của map: dữ liệu, ảnh nền, thư viện vật, script dựng, ảnh duyệt và phác thảo.
Map v2 vẽ pixel ở lưới 960x540 là hướng người dùng đã chọn; game (`game/`) đọc map theo định dạng ở mục 6.
Luật hình ảnh chung ở `AGENTS.md` mục 7; file này là chi tiết.

## 1. Cây thư mục

```text
map/
  README.md
  ben-ong-ba/              map v2 Bến Ông Ba (dựng lại bằng cong-cu/)
    ben-ong-ba.json        dữ liệu map
    vat.png, vat.json      atlas vật của map (vật riêng cộng vật lấy từ thu-vien/) và bảng kê
    nen/nen-<cột>-<hàng>.png   nền cắt mảnh tối đa 512x512 ô
    xem/                   ảnh duyệt: map-toan-canh.png (x1), map-goc-x2.png (khung 960x540 quanh quán nước, x2), map-va-cham.png (soi dữ liệu)
  pho-cau-son/             map v2 Phố Cầu Son (mục 14), cùng cấu trúc: pho-cau-son.json, vat.png, vat.json, nen/, xem/ (map-goc-x2.png là khung quanh Cầu Son)
  thu-vien/                thư viện vật dùng chung mọi map (mục 14.1): vat.png, vat.json
  ao-lang/, bo-song/       map cũ tạm, đóng băng: <id>.json, nen/<id>-<cột>-<hàng>.webp
  vat-cu/                  thư viện vật của map cũ: atlas.json, atlas-0.webp
  cong-cu/                 script dựng map v2 (mục 3); ve_phac_thao.py vẽ sơ đồ phác thảo
    bang-mau.json, bang-mau.png   bảng màu map (67 màu, mục 8) và ảnh xem bảng màu (59 màu gốc)
    nguon/                 ảnh AI nguồn của vật v2
  phac-thao/               phác thảo layout: <id>.png (sơ đồ), <id>-khong-khi.png, <id>.md, tong-quan.png; map mới có thêm <id>.json (nguồn của sơ đồ)
```

## 2. Map nào là gì

- `ben-ong-ba`: map v2, 1504x864 ô, dựng lại được bằng các lệnh ở mục 3; ảnh `ben-ong-ba/xem/map-toan-canh.png` là map chuẩn của mọi map sau.
  Cổng phải (cổng tre) sang Phố Cầu Son, chữ bảng "Phố Cầu Son".
- `pho-cau-son`: map v2 thứ hai, 1792x1024 ô, đã dựng đủ và có trong game (mục 14, `game/README.md` mục "Phố Cầu Son trong game"); cổng trái về Bến Ông Ba, cổng phải lên Đồi Thông Thác Bạc (chưa có map, game báo "Sắp mở").
- `ao-lang`, `bo-song`: map cũ tạm (đơn vị px thế giới bản cũ, người cao 100 px, nền webp), đóng băng, không dựng lại; đã ẩn khỏi game (bỏ khỏi `DUONG.maps` của `game/du-lieu.js`, không còn cổng nào dẫn tới), dữ liệu giữ để làm lại.
- `vat-cu`: thư viện vật của 2 map cũ; script dựng map cũ đã xoá (còn trong git ở mốc `truoc-chuan-hoa`).
- `doi-thong-thac-bac`: map v2 thứ ba, 1280x1536 ô (map dọc), đang dựng: bước 1 xong một khung mẫu 960x540 quanh thác để duyệt nét, chưa có thư mục đầu ra, chưa vào game (mục 15).
- Ao Làng, Bờ Sông tạm gác.

## 3. Dựng lại map v2

- Cần Python 3.12 có `numpy`, `Pillow`, `opencv-python`, `perfect-pixel` (`unfake` tuỳ chọn).
- Lệnh (khoảng 1 phút, ghi đè đầu ra; thư viện dựng trước vì atlas của từng map lấy vật từ đó):

```sh
cd map/cong-cu
python thu_vien.py
python dung_vat.py
python dung_map.py
python dung_pho_cau_son.py [thư mục ngoài repo để ghi thêm ảnh khung có nhân vật làm thước]
python dung_doi_thong.py <thư mục ngoài repo>   # bước 1: chỉ ghi ảnh khung mẫu ra thư mục đó
```

- `thu_vien.py`: dựng thư viện vật chung `thu-vien/vat.png`, `vat.json` (mục 14.1); chứa luôn các hàm vẽ trên lưới (ảnh, viền, xếp atlas, khung thở) và vật vẽ code dùng chung.
- `dung_vat.py`: atlas Bến Ông Ba = vật riêng (cây gạo, quán nước, nhà lá; khói bếp, hoa gạo rơi vẽ code) cộng vật thư viện theo id, ghi `ben-ong-ba/vat.png` và `vat.json`.
- `dung_map.py`: vẽ nền trên lưới bằng code, đặt vật, tính vùng đi được và nước, ghi `ben-ong-ba/nen/`, `ben-ong-ba.json` và 3 ảnh trong `ben-ong-ba/xem/`; in số chi tiết nền và số đo sức chứa (mục 9).
- `dung_pho_cau_son.py`: atlas, nền, JSON, 3 ảnh duyệt của Phố Cầu Son; in số đo sức chứa (mục 14.3).
- `dung_doi_thong.py`: Đồi Thông Thác Bạc (mục 15); bước 1 vẽ nền cả map theo nhãn phác thảo, đặt vật trong khung mẫu, ghi ảnh khung mẫu x1, x2 và ảnh cả map ra thư mục ngoài repo, chưa ghi gì vào `map/doi-thong-thac-bac/`.
- `nen_chung.py`: phần chung của script dựng map (cỏ, lối đất, bờ nước, gạch gợn, bóng đổ, đa giác, ghép cảnh duyệt, dán hình phẳng, cắt mảnh nền); script từng map kế thừa `NenGoc` và chỉ giữ phần riêng (bến, cầu, ruộng, gạch phố, kè...).
- Mỗi lần tách hay chuyển phần chung, Bến Ông Ba dựng lại vẫn y nguyên từng pixel (đã so cả 6 mảnh nền, 3 ảnh duyệt, từng vật trong atlas; JSON chỉ khác cổng phải khi đổi đích sang Phố Cầu Son).
- `tach_vat.py` chạy riêng để soi vật trong một ảnh nguồn: `python tach_vat.py <thư mục tạm ngoài repo> <tên nguồn>[@k] ...` (k nguyên: bắt ở cỡ ô gấp k; k có dấu chấm, ví dụ `@4.4`: bắt lưới đều mỗi ô 4,4 px).
- Bắt lưới (`perfect_pixel`, lấy màu đa số) có k-means dùng bộ ngẫu nhiên chung của OpenCV: `dung_atlas` (thu_vien.py) đặt hạt cố định trước mỗi vật và giữ nguyên pixel vật đã có trong atlas cũ (cùng nguồn), nên dựng lại không đổi vật cũ.
  Atlas thư viện là nguồn pixel của vật chung; xoá nó thì vật cũ của Bến Ông Ba bắt lưới lại có thể lệch vài pixel so với bản đang dùng.
- `chung.py` lấy đường dẫn từ `cong-cu-chung/duong_dan.py`; bảng màu đọc ở `cong-cu/bang-mau.json`.
- Bố cục (toạ độ lối, sân, bến, cầu, vật, NPC, con vật, cổng) và mật độ chi tiết nền (`CHI_TIET`) khai báo đầu và giữa script từng map; bảng vật (nguồn, chỉ số, k, neo, hộp chặn, mờ) khai báo đầu `thu_vien.py` (dùng chung) và script map (vật riêng: `dung_vat.py` cho Bến Ông Ba, `dung_pho_cau_son.py`, `dung_doi_thong.py`).
- `ve_phac_thao.py <id> ...`: vẽ sơ đồ phác thảo `phac-thao/<id>.png` từ `phac-thao/<id>.json` (đơn vị ô; định dạng ghi ở đầu script): khối màu có nhãn, vùng câu dọc mép nước, NPC, con vật, cổng, spawn, khung một màn, cột chú giải.

## 4. Lưới pixel

- Cả cảnh một lưới: 1 ô = 1 pixel nghệ thuật; nền, vật, nhân vật, cá, phao, dây câu cùng cỡ ô.
- Khung gốc một màn 960x540 ô; 1 ô bằng khoảng 1,74 px thế giới cũ (1672 px cũ = 960 ô); người cao khoảng 57 ô, đầu khoảng 30 ô.
- Trên màn phóng nguyên lần `s = max(1, round(min(rộng px thiết bị / 960, cao px thiết bị / 540)), ceil(max(rộng px thiết bị / rộng map, cao px thiết bị / cao map)))` (x2 ở 1080p): làm tròn chứ không lấy sàn để cửa sổ cỡ vừa vẫn x2, và không bao giờ thấy hết map kèm dải nền thừa; màn lệch tỉ lệ thì thấy thêm hoặc bớt một chút map, không dải đen.
- Không xoay, không co giãn lẻ bất kỳ hình nào; chỉ được lật ngang; toạ độ vẽ và camera làm tròn về ô nguyên.
- Ô nền 16x16; lối chính rộng ít nhất 90 ô; cầu tre, bến, ván rộng ít nhất 50 ô; tốc độ đi 126 ô/giây.
- Mảnh nền tối đa 512x512 ô.

## 5. Cách vẽ

Vật:

- Ảnh nguồn sinh bằng GPT Image 2 (`generate_image` của omp; Gemini 3 Pro Image làm dự phòng khi cần lưới đều), luôn kèm ảnh chuẩn (`ben-ong-ba/xem/map-toan-canh.png` hoặc `tai-lieu/anh-chuan/nen-avatar-style-goc.webp`) và ảnh không khí `phac-thao/<id>-khong-khi.png` làm tham chiếu, nhà phố kèm thêm một nhà ống đã có; lưu ở `cong-cu/nguon/`.
- Lời nhắc nêu số ô và cỡ khối ("canvas W x H blocks, each block 16 x 16 px"), khối vuông đều, viền nâu đậm `#3F2E2B` 1 ô, mỗi mảng 2-3 tông, nền trong suốt, không chữ, không bóng dưới chân, nhiều vật một ảnh thì xếp rời nhau.
- AI không vẽ đúng số ô: bắt lưới riêng từng vật bằng `perfect_pixel.get_perfect_pixel` ở đúng ô gốc AI vẽ (`tach_vat.py`), cắt sát vật trước khi dò.
- `perfect_pixel` đôi khi dò nửa hoặc gấp đôi chu kỳ: đối chiếu cỡ dò với cỡ mục tiêu, lệch quá 25% thì truyền `grid_size` tính từ bề rộng vật chia số ô mục tiêu; đồ nhỏ AI vẽ quá to thì bắt ở cỡ ô gấp đôi (`k` nguyên).
- Ảnh GPT Image 2 lần Phố Cầu Son bước 2 vẽ mịn, không có lưới rõ: `perfect_pixel` dò sai chu kỳ hoặc bám cạnh làm ô to nhỏ không đều (hình méo, ví dụ showroom ra 269x245 thay vì 312x216).
  Khi đó bắt lưới đều (`k` số thực, `tach_vat.bat_luoi_deu`): mỗi ô k px ảnh nguồn, chọn k = bề rộng vật chia số ô mục tiêu, mỗi ô lấy màu đa số; cỡ cuối vẫn theo ảnh AI, chỉ chọn cỡ ô lấy mẫu.
- Không phóng to, không co giãn hình đã bắt lưới: cỡ cuối do ảnh AI và cỡ ô lấy mẫu quyết, muốn cỡ khác thì sinh lại ảnh hoặc chọn lại cỡ ô.
- Xoá nền, alpha cứng (0 hoặc 255), ánh xạ từng ô về màu gần nhất (Lab) trong bảng màu map, viền ngoài kín 1 ô `#3F2E2B`; AI hay vẽ viền gần đen tuyền, bước ánh xạ đưa về nâu nên không được bỏ.
  Bảng thiếu xanh dương đậm vừa: Lab kéo mái hiên xanh dương của nhà cà phê về tím, nên vật đó cấm 2 màu tím (`CAM_MAU` trong `thu_vien.py`, ghi vào `nguon`).
- Hình nhỏ cần đúng cỡ (gà 18 ô, gà con 9 ô, vịt), đồ lặp đúng nhịp (lan can bờ kè, trụ đầu cầu) và hoạt ảnh (gợn nước, khói bếp, hoa gạo rơi, cờ phướn, chuồn chuồn, chiếu cờ, tia nước phun) vẽ thẳng trên lưới bằng code; nét mảnh sửa trên lưới, nét liền 1 ô.
- Mỗi mục trong `vat.json` ghi trường `nguon` (ảnh nguồn và số thứ tự vật).

Nền:

- Vẽ thẳng trên lưới bằng code: cỏ 3 tông có vệt lá, túm cỏ, cụm hoa, đốm sáng tối, bụi cỏ nhỏ, hoa lẻ; lối đất mép cong, viền tối 1 ô, sỏi; bến đá bậc; ruộng lúa nước (thửa bo góc, hàng khóm lúa 3 tông, dải nước giữa hàng, gạch gợn trắng); sông có mặt đứng bờ đất và gạch gợn trắng; vùng nước sâu tô đúng bằng mặt nạ `sau` (`song-sau`) của JSON.
- Phố (Phố Cầu Son): gạch lát, đá lát, gờ đá, bậc thềm, sân nhựa, kè đá, cầu thép, cầu ván, sàn bến nổi, nắp cống (mục 14.2).
- Hình phẳng (lá sen, lục bình, bèo, cụm đá, Cầu Son) là hình AI dán thẳng vào nền; bóng đổ của vật là elip tối một bậc màu nền (không trong mờ), cây trên sân phố thêm vệt bóng tán lốm đốm cùng cách.
- Ảnh cảnh AI liền một tấm chỉ dùng làm ảnh không khí: không có lớp vật, đa giác nước hay vùng đi được.

## 6. Định dạng dữ liệu

Mọi toạ độ tính bằng ô, gốc trên trái, y hướng xuống.
Đường file trong JSON tương đối với thư mục chứa file JSON đó.

`ben-ong-ba/ben-ong-ba.json`:

```json
{
  "id": "ben-ong-ba", "ten": "Bến Ông Ba", "o": 16,
  "kichThuoc": { "w": 1504, "h": 864 },
  "spawn": { "x": 860, "y": 560, "huong": "xuong" },
  "nen": [{ "file": "nen/nen-0-0.png", "x": 0, "y": 0, "w": 512, "h": 512 }],
  "vat": [{ "id": "cay-gao", "x": 600, "y": 600, "lat": false }],
  "diDuoc": [{ "ngoai": [[0, 0]], "lo": [[[0, 0]]] }],
  "nuoc": [{ "poly": [[0, 0]], "loai": "song" }],
  "camCau": [[[0, 0]]],
  "npc": [{ "id": "ong-ba", "x": 880, "y": 398, "huong": "xuong", "viec": "rot-che" }],
  "conVat": [{ "loai": "vit", "duong": [[0, 0]], "tocDo": 9 }],
  "cong": [{ "id": "phai", "vung": [1456, 345, 48, 95], "den": { "map": "pho-cau-son", "cong": "trai" }, "nhan": "Phố Cầu Son", "spawn": { "x": 1400, "y": 390, "huong": "trai" } }]
}
```

- `vat[].x, y` là điểm chân (neo) của vật; vẽ xếp theo y.
- `diDuoc`: các vùng đi được (đa giác ngoài trừ các lỗ); đá, cầu tre, ván, sàn xuồng neo đều đi được.
- `nuoc[].loai` là kiểu nước, quyết định nhóm cá (`sinh-vat/du-lieu.json` trường `nuoc`): Bến Ông Ba `song`, `sau`, `muong`, `ruong`, `vung`; Phố Cầu Son `ho`, `quanh-dao`, `dai-phun`, `song`, `song-sau` (mục 14.3); đa giác nước không có lỗ.
- `camCau` (tuỳ chọn): chỗ nước không cho câu (vũng trâu, giếng, chân đài phun).
- `npc`: chỉ vị trí, hướng, việc; mọi thông tin khác của NPC ở `npc/du-lieu.json`; game đặt NPC bằng nhân vật rig.
- `conVat`: con vật và thuyền đi theo đường gấp khúc lặp (điểm cuối nối về điểm đầu) với tốc độ ô/giây; ảnh lấy trong `vat.json`, hình vẽ quay trái, đi sang phải thì lật.
  Tuỳ chọn: `dung: [[chỉ số điểm, giây]]` dừng ở điểm đó; `chuKy: giây` thì đường là đường hở chạy một lượt từ điểm đầu tới điểm cuối (thường ở ngoài mép map) rồi ẩn tới hết chu kỳ, lượt chạy tính theo đồng hồ chung (`Date.now()`) để mọi người chơi thấy cùng lúc (tàu buýt sông cập bến 10 phút một lần).
- `cong`: vùng chạm `[x, y, w, h]`, map và cổng đích, chữ bảng, chỗ xuất hiện trong map này khi từ map đích sang; map đích chưa có trong game (`doi-thong-thac-bac`) thì game coi là cổng `dong-tam`: bước vào thì báo "Sắp mở", không chuyển map.

`ben-ong-ba/vat.json`:

```json
{ "cay-gao": { "file": "vat.png", "khung": [[0, 0, 379, 251]], "fps": 0, "neo": [189, 250], "chan": [-22, -12, 22, 0], "mo": true, "nguon": "nguon/gao-lon.webp vật [0]" } }
```

- `khung` nhiều phần tử là hoạt ảnh lặp với `fps`; `neo` là điểm chân trong khung (vật đi lên được như xuồng có neo cách đỉnh khung để người đứng trên được vẽ sau); `chan` là hộp chặn tính từ neo hoặc `null`; `mo` là mờ khi người đi sau.
- `nha-la` có thêm `ongKhoi` (ống khói so với neo); khói bếp đặt neo dưới hình đúng bằng khoảng từ ống khói tới chân nhà để vẽ sau nhà mà nằm đúng ống khói.
- Con vật, gợn nước, khói dùng cùng cách khai báo như vật.

Map cũ (`ao-lang/ao-lang.json`, `bo-song/bo-song.json`) theo định dạng cũ (px thế giới bản cũ: `nen`, `vat`, `bang`, `diDuoc`, `chan`, `nuoc`, `choCau`, `npc`, `cong`...); `nen[].file` tương đối với thư mục của map, vật lấy từ `vat-cu/atlas.json` (`trang[].anh` tương đối với `vat-cu/`).

## 7. Câu cá: đứng gần nước là câu được

- Người dùng muốn (nguyên văn): "chỉ cần đứng gần chỗ nào có nước là có thể câu được cá, chứ không cố định đứng vào ô vuông gần mép nước mới câu cá được".
- Câu được khi chân nhân vật cách mép nước gần nhất không quá 30 ô và đang đứng trên chỗ đi được; không có đa giác chỗ câu (số chỗ câu trong phác thảo chỉ là ước lượng sức chứa).
- Hướng quăng: hướng đang quay nếu phía trước có nước trong tầm; không thì quay về phía nước gần nhất.
- Phao rơi trên nước, cách chân 36-96 ô theo hướng quăng, lệch ngang nhẹ; điểm rơi không phải nước (bờ, lá sen, vật, `camCau`) thì lùi dần về điểm nước gần nhất trong tầm.
- Bấm hoặc chạm lên mặt nước khi đang ở xa: đi tới điểm đi được gần nhất cách mép nước không quá 30 ô rồi quăng về phía điểm bấm.
- Cá ra theo `nuoc[].loai` của điểm phao rơi (`sinh-vat/du-lieu.json` trường `nuoc`).
- Ở xa nước thì nút câu mờ và hiện gợi ý "Lại gần nước để câu".

## 8. Bảng màu map

- `cong-cu/bang-mau.json`: 67 màu, 15 màu đầu là màu bắt buộc theo `AGENTS.md`, sau đó là màu lấy từ 3 ảnh không khí map v2 và nền chuẩn; `bang-mau.png` là ảnh xem 59 màu gốc.
- Màu 60-63 nối thêm cho Phố Cầu Son: gạch lát đỏ cam của phố đi bộ và quảng trường (`#D9774E` gạch, `#C4623D` gạch sẫm, `#A84F33` mạch vữa, `#EE9A6A` gạch bắt sáng); bảng gốc không có đỏ cam đủ ấm cho gạch (gần nhất là cam đất `#E5A14D` trùng màu lối đất làng).
  Đồi Thông dùng lại 4 màu này cho đường đất đỏ bazan và luống dâu.
- Màu 64-67 nối thêm cho Đồi Thông Thác Bạc: nước xanh ngọc của vực thác, suối đá, hồ thông (`#86E3D8` xanh ngọc nhạt, `#3FCDC4` xanh ngọc, `#22AEB0` xanh ngọc sẫm, `#138A93` xanh ngọc sâu); bảng gốc chỉ có nước xanh da trời, xanh ngọc gần nhất là xanh lá cầu thép `#25986D`.
- Ảnh AI của vật chỉ ánh xạ vào 59 màu gốc (`SO_MAU_ANH` trong `chung.py`), để màu nối thêm không làm đổi pixel vật cũ khi dựng lại; màu nối thêm chỉ dùng cho nền vẽ bằng code.
- Mọi màu nền và vật phải nằm trong bảng (Bến Ông Ba: nền 55 màu, vật 56 màu); thiếu màu thì chỉ nối thêm ở cuối và ghi lý do vào file này.
- Bảng thiếu tím sáng và hồng tím: vật tím (hoa, sinh vật) sẽ ngả đỏ, cần nối thêm màu nếu có.

## 9. Map thoáng cho 20-30 người

Người dùng: "hơi nhiều chi tiết", "giảm lại chứ không xóa bỏ hoàn toàn", "quá nhiều cây cối ... mở server khoảng 5-10 người vào chơi là ngộp"; mỗi map phải thoáng cho 20-30 người cùng đi lại và đứng câu.

- Cây, bụi, tre dồn ra rìa và sau nhà; trong vùng người hay đi và đứng câu chỉ để vài cây làm điểm nhấn.
- Đồ nhỏ (ghế đẩu, lu, kẻng, chõng, cọc...) gom thành cụm có ý nghĩa (quanh quán, sân nhà), không rải khắp nơi, không nằm trên lối chính.
- Chi tiết nền vừa phải (mật độ `CHI_TIET` trong `dung_map.py`); giữ 3 tông cỏ và nét vẽ.
- Sân đất trống quanh chỗ tụ người (quán, spawn) đủ khoảng 10 người đứng và đi qua lại không vướng vật.
- Bờ câu được (chỗ đi được kề nước) dài ít nhất khoảng 1400 ô, chia nhiều đoạn, đủ 30 người đứng cách nhau khoảng 46 ô.
- Lối chính rộng ít nhất 90 ô (đo sau khi trừ hộp chặn của vật), liền mạch tới các cổng.
- Được nới cỡ map nếu cần; mảnh nền vẫn tối đa 512x512 ô.
- Kiểm bằng số `dung_map.py` in ra mỗi lần dựng.

Bến Ông Ba hiện tại (sau lượt làm thoáng 2, theo chỗ người dùng khoanh):

- Lượt 2 bỏ vườn rau, lu nước, 3 chiếu phơi thóc, rào tre ngắn, chòi vá lưới, 2 bảng gỗ giữa sân (chỗ đó thành cỏ, đất như nền quanh); bỏ dải bờ cỏ, bụi xanh dưới cùng, sông chạy tới mép dưới map.
- Đặt 99 vật (lượt 1: 100, ban đầu 155): cây cối 38, đồ nhỏ 8, gợn nước động 37, hình phẳng dán nền 8.
- Chi tiết nền: túm cỏ 5203, cụm hoa 235, đốm sáng tối 672, bụi cỏ nhỏ 293, hoa lẻ 520, sỏi 488; ruộng 34 hàng lúa, 17 gạch gợn.
- Sân đất trống quanh quán và spawn 85899 ô (elip 500x230 ô quanh (860, 500)).
- Bờ câu được 4796 ô (bờ sông đất cỏ 987, bến đá 270, cầu tre 458, ván và sàn xuồng 1012, mương 821, ruộng 1248); xếp được 77 chỗ cách nhau 46 ô; ô câu được (cách nước không quá 30 ô) 106877.
- Trước lượt 2: bờ câu 5495 ô (mương 772, ruộng 1996 vì 8 thửa nhỏ nhiều mép), 79 chỗ, ô câu được 99901; ruộng mới ít mép hơn nhưng bờ rộng 25 ô nên cả bờ đều câu được.
- Lối chính hẹp nhất 90 ô; khe cổng phải 95 ô; cả vùng đi được trừ hộp chặn là một vùng liền (kể cả mọi bờ ruộng).

## 10. Không vẽ người trong map

- Người dùng: ngoài NPC thì không có hình người nào vẽ sẵn trong map (nhìn rất giả); con vật thì được.
- Không vẽ người trên đò, xuồng, trong nhà, kể cả bóng người; đò ngang Bến Ông Ba là đò trống (`nguon/do-trong.webp`, sửa từ `thuyen-3.webp` bỏ người chèo và 2 khách).
- NPC do game đặt bằng nhân vật rig theo mục `npc`; con vật (trâu, gà, vịt, chó, cò, chuồn chuồn) vẽ trong thư viện vật.

## 11. Bến Ông Ba v2: các khu và nguồn vật

- Bố cục lấy từ phác thảo `phac-thao/ben-ong-ba.png`: nhà lá Ông Ba có khói bếp, sân phơi để trống, giếng, chuồng gà (trên trái); quán nước lá và cây gạo hoa đỏ có chiếu cờ, chó ngủ (giữa); bến đá 4 bậc (giữa dưới); ruộng lúa nước có cò, mương, trâu ở vũng (phải); giàn phơi lưới (trái); sông, cầu tre chữ T, 2 xuồng neo có ván, đò ngang trôi (dưới); cổng tre mép phải sang Phố Cầu Son.
- Ruộng: 3 thửa lúa nước bo góc (khoảng 114x122, 110x124, 82x122 ô), ngăn bằng bờ cỏ rộng 25 ô (bờ trên sát lũy tre, 2 bờ giữa, bờ dưới); 2 khe nước nối thửa trái, thửa phải xuống mương chạy liền dưới ruộng; lên bờ ruộng từ bãi cỏ giữa quán và ruộng; mỗi thửa là một đa giác `ruong` không lỗ, đứng chỗ nào trên bờ cũng câu được.
- Mép map chặn bằng cảnh: lũy tre thưa mép trên, bụi tre hai bên; mép dưới là mặt sông chạy tới tận mép map (nước tự chặn, không có bờ xa).
- NPC: Ông Ba trước quầy quán, chú Tư Lưới đứng vá cạnh giàn lưới, cụ Tám và cụ Chín ở chiếu cờ, bé Bin cạnh vũng trâu.
- Con vật: đò ngang trống trôi dọc sông qua lại giữa xuồng neo trái và cầu tre, đàn 4 vịt, trâu quanh vũng, gà và 2 gà con trên sân phơi, 2 cò trong ruộng, 2 chuồn chuồn.

| Ảnh nguồn (`cong-cu/nguon/`) | Vật | Cỡ (ô) |
| --- | --- | --- |
| `gao-lon.webp` | cây gạo | 379x251 |
| `quan-lon.webp` | quán nước | 320x215 |
| `nha-la.webp` | nhà lá Ông Ba | 297x138 |
| `do-trong.webp` | đò ngang trống | 280x100 |
| `thuyen-3.webp` | xuồng (chỉ lấy vật thứ 2, vật thứ nhất là đò có người, không dùng) | 228x54 |
| `tre.webp` | 5 kiểu bụi tre | 87-176 rộng |
| `vuon.webp` | cây mít, chuối, đống rơm, chuồng gà | 65-129 rộng |
| `choi-dua.webp` | cây dừa, giàn lưới, 2 trụ cổng, giếng (chòi vá lưới đã bỏ) | 18-82 rộng |
| `rao-sen.webp` | rào tre dài, lá sen có hoa, lục bình, bèo (rào tre ngắn đã bỏ) | 86-200 rộng |
| `trang-tri-2.webp` | 4 loại bụi, cỏ lau, tảng đá, giỏ lờ, lá sen nhỏ, cụm đá, chó, cò | 43-91 rộng |
| `trau.webp` | trâu 2 khung | 92x50 |
| `do-vat-2.webp` | 2 ghế đẩu, chõng tre, 2 bảng gỗ, kẻng, cọc gỗ (lu nước đã bỏ) | 21-136 rộng |
| code | gà, gà con, vịt, chiếu cờ, gợn nước, khói, hoa gạo rơi, cờ phướn, chuồn chuồn | 9-51 rộng |

Atlas Bến Ông Ba có 49 vật: 5 vật riêng (cây gạo, quán nước, nhà lá, khói bếp, hoa gạo rơi) và 44 vật thư viện; mọi vật còn lại trong bảng trên đã chuyển vào `thu-vien/` giữ đúng pixel (mục 14.1), kể cả 4 vật không còn đặt ở Bến Ông Ba (giỏ lờ, tảng đá, bụi dâm bụt, rào tre dài).

## 12. Phác thảo và câu hỏi chờ người dùng

- `phac-thao/` có sơ đồ, ảnh không khí và ghi chú cho Bến Ông Ba, Ao Làng, Bờ Sông v2 (đơn vị px thế giới bản cũ), cùng `tong-quan.png` nối 3 map; theo `AGENTS.md`, layout phải được duyệt trước khi dựng map thật.
- Đã chốt sau phác thảo: bố cục và cách vẽ map v2 được chọn; đò ngang để trống, chỉ trang trí; không có chỗ câu cố định (mục 7, số chỗ câu và "kiểu chỗ câu" trong phác thảo thay bằng luật câu gần nước); mỗi map thoáng cho 20-30 người (mục 9); không vẽ người (mục 10).
- Câu hỏi còn chờ (mục 9 của từng file `phac-thao/<id>.md`):
  - Bến Ông Ba: sự kiện "Đò cập bến" 10 phút một lần có vừa không.
  - Ao Làng: thủy đình múa rối nước làm cảnh biểu tượng; đình làng chỉ trang trí hay vào được; "Giờ rối nước" 30 phút một lần; chợ cá ở góc trên phải; cỡ 3000x1800 px.
  - Bờ Sông: cầu khỉ ở lối chính kèm lối vòng qua cầu ván; chu kỳ nước lớn, nước ròng; ghe chợ nổi bán mồi thật hay trang trí; vùng nước sâu đầu bến cho Cá Hô có đủ rộng; cỡ 3200x1700 px.

- Map mới (đơn vị ô, Ao Làng và Bờ Sông tạm gác):
  - `pho-cau-son`: Phố Cầu Son; phác thảo và khung mẫu bước 1 đã duyệt (main duyệt thay người dùng theo luật khi người dùng vắng), đã dựng đủ (mục 14); câu hỏi ở mục 10 của `phac-thao/pho-cau-son.md` vẫn mở cho người dùng.
  - `doi-thong-thac-bac`: Đồi Thông Thác Bạc, map dọc cao nguyên: thác và vực, suối đá có đá kê và cầu treo, khu cắm trại, vườn dâu, bãi ngựa, hồ thông có cầu gỗ và bè cá; chờ duyệt phác thảo (câu hỏi ở mục 10 của file `.md`).

## 13. Chỗ còn yếu

- Cỡ vật do AI quyết, không chỉnh bằng co giãn: quán nước 320x215 to hơn mục tiêu 240x189 khoảng 1/3 bề ngang; cây gạo 379x251 rộng hơn mục tiêu 303x256 (để nổi bật vì là cảnh biểu tượng); đò 280 ô, xuồng 228 ô hơi dài.
- Đồ nhỏ lấy ảnh AI cũ (ghế đẩu 33x26, kẻng 48x43) hơi to so với người 57 ô; cây dừa 82x75 thấp hơn mong muốn; cây mít và chuồng gà hơi to.
- Sau lượt làm thoáng 2, sân phơi trước nhà và sân giàn lưới khá trống; bãi cỏ giữa quán và ruộng rộng, chưa có điểm nhấn.
- Thửa ruộng vẫn là khối bo góc khá đều, chưa có mép cong tự nhiên như ruộng thật; mương ruộng thẳng.
- Lũy tre mép trên chỉ còn một hàng nên lộ dải cỏ sẫm giữa các bụi (vùng đi được vẫn dừng ở y 141).
- Số bờ câu của ván và sàn xuồng (1012 ô) tính cả viền sàn xuồng; đứng thật trên xuồng chỉ vài người, bờ đất liền là 3784 ô.
- Mảng nước sâu dùng `#0EA7EA`, khác nước nông vừa phải; muốn rõ hơn thì đổi tông sẫm hơn trong bảng.
- Ao Làng, Bờ Sông còn là map cũ khác lưới và khác cách vẽ; từ khi Bến Ông Ba nối sang Phố Cầu Son thì không còn cổng nào dẫn tới.

## 14. Thư viện vật chung và Phố Cầu Son

### 14.1 Thư viện vật chung (`thu-vien/`)

- Theo `AGENTS.md` mục 7: vật dùng lại được vẽ một lần vào `thu-vien/vat.png`, `vat.json` (cùng định dạng `vat.json` mục 6); vật riêng một map để trong script map đó.
- Script map lấy vật thư viện theo id (`gop_atlas` trong `thu_vien.py`) rồi gộp với vật riêng thành atlas của map (`<id>/vat.png`, `vat.json`), nên game vẫn đọc một `vat.json` mỗi map; trường `nguon` ghi "thư viện: ...".
- Bảng vật ở đầu `thu_vien.py`: `VAT_AI` (ảnh AI, có `k`), `VAT_THO` (ảnh AI một khung thêm khung thở), `VAT_CODE` (vẽ code), `CAM_MAU` (màu cấm theo vật).
- Vật của Bến Ông Ba đã chuyển hết vào đây (chép đúng pixel từ atlas cũ một lần, giữ `nguon` cũ; từ đó `thu_vien.py` giữ pixel đó khi dựng lại); Bến Ông Ba dựng lại y nguyên từng pixel (mục 3).
- Hiện có 105 vật:
  - Cây, bụi: liễu rủ 2 kiểu, cây sấu (có ô gạch gốc, chỉ đặt trên sân lát), cây bàng (không ô gốc, đặt trên cỏ hoặc sau nhà), cây mít, chuối, dừa, 5 bụi tre, bụi hoa giấy, bụi xanh, bụi hoa trắng, bụi dâm bụt, cỏ lau.
  - Nhà phố: 5 nhà ống mặt tiền (cà phê, đồ câu, thời trang, thú cưng, cửa cuốn; biển trống, chữ do GUI), chung cư cũ 4 tầng.
  - Đồ phố: thân đài phun nước, tia nước phun (code), đèn phố đơn, đôi, ghế đá, bồn hoa vuông, tròn, thùng rác, bàn ghế nhựa, cọc đá, bảng thi câu có loa, rào "đang sửa", lan can bờ kè và cột lan can (code), trụ đá đầu cầu (code).
  - Xe đậu và bến (cảnh pixel quay trái, không phải xe mềm của game): xe máy đỏ, xanh, xe đạp, xe điện mini, xích lô, xe bánh mì, xe khách, tàu buýt sông; trạm xe buýt, biển xe buýt, mái chờ bến xe, mái bến tàu.
  - Làng: đống rơm, chuồng gà, giàn lưới, 2 trụ cổng tre, giếng, rào tre, tảng đá, cụm đá, giỏ lờ, xuồng, đò ngang trống, 2 ghế đẩu, chõng tre, 2 bảng gỗ, kẻng, cọc gỗ, chiếu cờ, cờ phướn (code).
  - Nước, con vật: lá sen, lá sen nhỏ, lục bình, bèo, gợn nước 3 kiểu (code), trâu, chó vàng, cò, gà, gà con, vịt (code), thuyền đạp vịt, bồ câu, mèo ngủ, chuồn chuồn (code).
  - Cao nguyên (vẽ cho Đồi Thông): thông ba lá lớn 2 kiểu, thông nhỏ 2 kiểu, dương xỉ, dã quỳ, cỏ hoa dại, cẩm tú cầu, bụi tròn hoa trắng, đá rêu lớn, đá rêu, đá chồng, đá cuội 2 cỡ, 2 đá kê phẳng (dán vào nền, mặt đá đi được), rào gỗ.

| Ảnh nguồn mới (`cong-cu/nguon/`) | Vật | Cỡ (ô), cỡ ô lấy mẫu |
| --- | --- | --- |
| `nha-ca-phe.webp`, `nha-do-cau.webp` | nhà ống cà phê vỉa hè, tiệm đồ câu | 197x200 (bỏ 2 màu tím), 179x201; dò lưới |
| `chung-cu.webp` | chung cư cũ 4 tầng (tầng cao khoảng 55 ô như nhà ống) | 200x273; 4,4 px |
| `showroom.webp` | showroom xe (vật riêng Phố Cầu Son) | 312x216; 4,4 px |
| `xe-pho.webp` | xe máy đỏ, xanh 59x40, xe đạp 60x35, xích lô 70x46, xe bánh mì 60x54, xe điện mini 93x59 | 5,3-8,9 px |
| `ben-xe.webp` | xe khách 269x78, trạm xe buýt 116x66, biển xe buýt 18x60, mái chờ 159x69 | 4,9-5,8 px |
| `tau-song.webp` | tàu buýt sông 288x59, mái bến tàu 113x64 | 5,8-5,9 px |
| `quay-pho.webp` | quầy cá (vật riêng) 121x103, cây bàng 160x115, bảng thi câu 83x71, rào "đang sửa" 122x64 | 4,4-6,2 px |
| code | lan can 51x24 (nhịp 48 ô), cột lan can 8x24, trụ đầu cầu 16x42 | |
| `thong.webp` | thông lớn 76x147, 77x145, thông nhỏ 52x76, 58x68 (bỏ 2 màu tím) | dò lưới |
| `cay-cao-nguyen.webp` | dương xỉ 37x38, dã quỳ 35x45, cỏ hoa dại 36x39, cẩm tú cầu 36x37, bụi tròn hoa trắng 32x30 (bỏ 2 màu tím, trừ cẩm tú cầu) | ô x2 |
| `da-suoi.webp` | đá rêu lớn 59x44, đá rêu 51x36, đá chồng 49x38, đá cuội 60x33 (dò lưới) và 29x17 (ô x2), đá kê 32x16, 25x13 (ô x2) | |
| `nha-doi-thong.webp` | rào gỗ 111x30 (thư viện); nhà gỗ Cô Hoa, nhà kính, trạm kiểm lâm (vật riêng Đồi Thông, mục 15.1) | 5,5 px |

- `thong.webp`, `cay-cao-nguyen.webp` là ảnh AI đã giãn các vật ra theo hàng ngang (giữ nguyên pixel) để bắt lưới tách đúng từng vật (hai vật dính nhau thì gộp thành một hộp).

### 14.2 Phố Cầu Son: bố cục và cách vẽ

- Map 1792x1024 ô theo `phac-thao/pho-cau-son.json`; dãy phố và phố đi bộ dịch xuống 16 ô so với phác thảo để chung cư 4 tầng (273 ô) chỉ khuất đỉnh bồn nước ở mép trên.
- Mép trên: trạm xe buýt và biển (x 8-142), 5 nhà ống sát vách (cà phê, đồ câu, thời trang, thú cưng, cửa cuốn; x 147-1066), vườn nhỏ, chung cư cũ (x 1102-1301), vườn nhỏ có cây bàng và bụi hoa, showroom xe (x 1391-1698) có xe máy đỏ, xanh, xe đạp, xe điện mini trưng bày trước cửa; hàng bàng sau dãy nhà ló tán trên mái; chân nhà ở y 268.
- Phố đi bộ y 266-398 chạy ngang cả map: vỉa hè đá, gờ, gạch; bàn ghế nhựa trước quán cà phê, mèo trước tiệm thú cưng, đèn đôi trên gờ mép dưới; cổng trái ở đầu phố.
- Hồ Son (trái giữa): lối dạo lát đá vòng quanh, đảo tháp cổ, Cầu Son, sen, liễu và bàng quanh hồ và mép trái, ghế đá có mèo, đèn.
- Quảng trường (x 860-1792, y 398-842): bậc thềm xuống từ phố, sân đá tròn có đài phun, 4 ghế đá, 2 đảo cỏ có cây bàng, cây sấu, bảng thi câu (905, 478), xe bánh mì cô Ba, quầy Cá Phố (1000, 826), bậc thềm xuống đường ven sông.
- Bến xe khách (x 1515-1792, y 440-800): sân nhựa có vạch đậu, mái chờ, ghế, xe khách đậu quay về cổng phải, 2 xe máy; cổng phải ở mép phải y 500-650.
- Đường ven sông (y 830-902): lan can bờ kè 3 đoạn (hở ở cầu ván bến tàu và Cầu Phố), ghế nhìn sông, đèn, xích lô đậu; bến tàu buýt sông: cầu ván (x 458-510) xuống sàn nổi (x 250-520, y 922-966) có mái bến; Cầu Phố thép (x 1240-1360, từ y 888 ra mép dưới) có 2 trụ đá đầu cầu, rào "đang sửa" ở y 1012.
- Sông từ y 902 tới mép dưới, nước sâu từ y 965 và quanh cầu, bến (mép vùng sâu lượn theo nhiễu); lục bình trôi ven sông.
- Nền vẽ bằng code: gạch lát đỏ cam 14x7 so le (mảng sẫm loang, viên mòn), dải gạch xếp dọc sẫm 8 ô ở mép mọi vùng gạch, 9 nắp cống gang, vệt bóng tán lốm đốm dưới cây; bậc thềm 12 ô (2 bậc); vỉa hè, lối dạo, sân tròn lát đá 18x11; gờ đá 5 ô; sân nhựa lấm tấm; kè đá (mục dưới); Cầu Phố (mặt nhựa vạch giữa đứt, 2 lề đá, 2 giàn thép xanh có thanh chéo, đinh tán, khe co giãn, trụ cầu nhô hai bên, bóng trên nước); cầu ván ngang, sàn nổi ván dọc có phao thùng xanh.
- Kè đá: hồ có gờ đá 6 ô trên bờ (khối xám trắng, khe sẫm giáp nền lát, mép sát nước sáng) và mặt đứng 8 ô dưới bờ phía bắc (bóng dưới gờ, lớp đá có mạch so le, chân ướt sẫm), đường nước xanh sẫm; bờ nam có bóng sẫm dưới gờ; bồn đài phun mặt đứng 3 ô; bờ sông gờ 6 ô, mặt đứng 12 ô có rêu.
- Đã sửa theo nhận xét duyệt khung mẫu: mảng gạch lớn thêm dải viền, nắp cống, bóng tán, bậc thềm, đảo cỏ (vẫn thoáng); bãi cỏ trên phải có cây sấu trên cỏ thay bằng chung cư cũ và vườn nhỏ; mép hồ thành kè đá rõ.
- Mép map chặn bằng cảnh: trên là dãy nhà (đi được từ y 270); trái là hàng bàng, liễu, bụi (dưới phố đi được từ x 40); phải là cây sấu cuối phố, cây sấu, mái chờ, xe khách, cây bàng (đi được tới x 1752 trừ khe cổng); dưới là sông; mặt Cầu Phố chặn bằng rào.
- NPC: chú Bảy (245, 300) pha cà phê, anh Tuấn (433, 300) thử cần, cô Mai (622, 300) treo áo, bé Na (815, 300) chơi với mèo, chị Hai (1596, 308) lau xe giữa xe đạp và xe điện, cô Ba (1012, 698) rao bánh mì cạnh xe bánh mì, bà Sáu (1074, 832) cân cá cạnh quầy, ông Tư (250, 440) tập dưỡng sinh trên lối dạo, bác tài (1742, 716) đứng cạnh cửa xe khách.
- Con vật: 2 thuyền đạp vịt trên hồ, 4 bồ câu trên sân đài phun, 2 chuồn chuồn trên hồ, tàu buýt sông 10 phút một chuyến (vào từ mép phải, cập bến tàu 30 giây, ra mép trái); mèo ngủ là vật có 2 khung.
- Ảnh duyệt `pho-cau-son/xem/`: `map-toan-canh.png` (x1, tàu vẽ ở chỗ cập bến), `map-goc-x2.png` (khung 960x540 góc (220, 290) quanh Cầu Son, x2), `map-va-cham.png` (vùng đi được, 5 loại nước, hộp chặn, NPC, cổng, spawn); lệnh có thư mục ngoài repo thì ghi thêm khung x1, x2 có nhân vật làm thước (diễn viên mềm thu mịn từ `nhan-vat/nguon/goc/nam-xuong.png`, `AGENTS.md` mục 3).

### 14.3 Phố Cầu Son: số đo sức chứa (in ra mỗi lần dựng)

- Đặt 178 vật: cây 27, nhà 11, đồ phố và xe 66, lan can 38, gợn nước động 36; 7 hình phẳng dán nền (sen, lục bình).
- Chi tiết nền: túm cỏ 4648, cụm hoa 196, đốm sáng tối 446, bụi cỏ nhỏ 301, hoa lẻ 298, gạch mòn 52, nắp cống 9, vệt bóng tán 16, gạch gợn hồ 36, gạch gợn sông 221; nền 60 màu (đủ trong bảng).
- Bờ câu (ô đứng được cách nước không quá 12 ô, vì có gờ, lan can nên không đo kề nước như Bến Ông Ba): 46189 ô (bờ hồ 19278, đảo tháp 3014, Cầu Son 3364, đài phun 1664, bờ kè sông 9153, Cầu Phố và bến tàu 9716).
- Chỗ đứng câu cách nhau 46 ô: 107 (bờ hồ 35, đảo tháp 6, Cầu Son 4, đài phun 8, bờ kè sông 36, Cầu Phố và bến tàu 18); ô câu được (cách nước không quá 30 ô) 126986.
- Lối chính (đường tròn lớn nhất đặt được trong từng cột của lối, sau khi trừ hộp chặn vật, chỗ NPC): phố đi bộ hẹp nhất 92 ô (giữa xe trưng bày, chị Hai và đèn trước showroom); quảng trường tới cổng phải hẹp nhất 148 ô (khe cổng 150 ô).
- Quảng trường quanh đài phun và spawn (elip 330x210 quanh (1180, 600)): 200465 ô đứng được; cả vùng đi được trừ hộp chặn, NPC là một vùng liền (910796 ô).

### 14.4 Phố Cầu Son: hợp đồng dữ liệu cho game

- Dữ liệu `map/pho-cau-son/pho-cau-son.json`, atlas `map/pho-cau-son/vat.json` (ảnh `vat.png` cùng thư mục), nền 8 mảnh `nen/nen-<cột>-<hàng>.png`; spawn (1060, 560) hướng xuống.
- Loại nước (`nuoc[].loai`, khớp `tai-lieu/thiet-ke/thiet-ke-game.md` mục 1.2): `ho` (Hồ Son), `quanh-dao` (nước hồ cách bờ đảo tháp không quá 40 ô, cộng nước dưới và sát Cầu Son), `dai-phun` (bồn đài phun nước), `song` (sông phố gần bờ kè), `song-sau` (dải sông xa bờ, quanh Cầu Phố và bến tàu); `camCau` là chân đài phun giữa bồn.
- NPC (`npc[].id`, chỉ vị trí, hướng, việc; thông tin khác ở `npc/du-lieu.json`): `chu-bay` `pha-ca-phe`, `anh-tuan` `thu-can`, `co-mai` `treo-ao`, `be-na` `choi-meo`, `chi-hai` `lau-xe`, `co-ba` `rao-banh-mi`, `ba-sau` `can-ca`, `ong-tu` `duong-sinh`, `bac-tai-xe-khach` `dung-cho-xe`.
- Cổng: `trai` (vùng [0, 289, 40, 109], chữ "Xe buýt") sang `ben-ong-ba` cổng `phai`, xuất hiện ở (80, 340) hướng phải; `phai` (vùng [1752, 500, 40, 150], chữ "Xe khách") sang `doi-thong-thac-bac` cổng `trai` (map chưa có, game báo "Sắp mở"), xuất hiện ở (1700, 575) hướng trái.
- Cổng phải Bến Ông Ba đổi đích sang `pho-cau-son` cổng `trai`, chữ "Phố Cầu Son"; game đã ghép (`DUONG.maps`, `VUNG`, cá, NPC, `conVat` có `dung`, `chuKy`), đã thử hai chiều.
- `conVat` của tàu buýt sông dùng 2 trường mới `dung` và `chuKy` (mục 6): `{"loai": "tau-buyt-song", "duong": [[1992, 1022], [410, 1022], [-200, 1022]], "tocDo": 40, "dung": [[1, 30]], "chuKy": 600}`.
- Hiệu ứng chưa có trong dữ liệu và chưa có trong game: bồ câu bay lên khi người đi gần, cá chép quẫy mặt hồ, liễu đung đưa, loa bảng thi câu báo vòng thi.

### 14.5 Phố Cầu Son: chỗ còn yếu

- Ảnh GPT Image 2 lần này vẽ mịn, bắt lưới đều nên tường chung cư, showroom, xe khách lấm tấm hơn nhà ống bước 1; nét viền một số chỗ đứt.
- Xe đậu, xe khách, tàu buýt sông vẽ nhìn ngang chứ không chéo 3/4 như nhà; xe khách 269 ô dài nhỏ hơn thật nhiều (người 57 ô) để vừa bến.
- Cây bàng có lá đỏ to trông như hoa; hàng bàng sau dãy nhà chỉ một kiểu (lật xen kẽ).
- Dải gạch viền đổi hướng gạch ở chỗ mép cong (sân tròn, góc đảo cỏ) nên hơi lộn xộn; vệt bóng tán khá nhạt.
- Cầu Phố vẽ mặt cầu ngang mặt đường, không nâng cao; giàn thép là dải phẳng nhìn từ trên.
- Sân bến xe trải nhựa rộng, còn trống; chung cư khuất đỉnh bồn nước ở mép trên map.
- Bờ câu bờ kè sông tính cả các ô sau lan can (đứng sau lan can quăng qua); phao rơi cách chân ít nhất 36 ô nên đã thử trong game không rơi trúng mặt đứng kè (8-12 ô nước đầu tiên dưới bờ bắc).

## 15. Đồi Thông Thác Bạc

### 15.1 Bước 1: khung mẫu quanh thác

- Map dọc 1280x1536 ô theo `phac-thao/doi-thong-thac-bac.json`; script `cong-cu/dung_doi_thong.py`.
- Nhãn nền cả map đã theo phác thảo (vách, thác, vực, bờ đá phẳng, suối, đường đất đỏ, vườn dâu, sân cắm trại, bãi ngựa, hồ, cầu treo, cầu gỗ hồ, bè cá); vật mới đặt trong khung mẫu và quanh nó.
- Khung mẫu 960x540 góc (150, 50) (`KHUNG_MAU`): vách đá, Thác Bạc, vực xanh ngọc, bờ đá phẳng, đầu suối đá có đá kê, rừng thông hai bên, khung check-in trái tim, đường đất đỏ, nhà kính, nhà gỗ Cô Hoa, vườn dâu.
  Khung này lệch khỏi khung `man` (160, 170) của phác thảo để thấy trọn thác từ đỉnh vách tới đá kê.
- Lệnh: `python dung_doi_thong.py <thư mục ngoài repo>` ghi `doi-thong-mau-x1.png`, `doi-thong-mau-x2.png` (khung mẫu có nhân vật mềm làm thước ở chỗ chị Thảo, trong khung check-in, trên đá kê, trên đường, ở bờ vực) và `doi-thong-toan-canh.png` (x1 cả map, soi bố cục).
- Vách đá hai tầng: mặt trên từ y 40 tới gờ cỏ giữa (dày 12-18 ô, có thông nhỏ và dương xỉ), mặt dưới tới chân vách theo đa giác phác thảo.
  Mỗi tầng xếp cột đá rộng 18-46 ô cách nhau khe nâu than, mỗi cột chồng khối cao 16-34 ô (mạch ngang so le), mỗi khối một bộ ba tông xám hoặc xám ấm, mặt trên và mép trái sáng, góc bo, 3 phần 10 số khối có rêu trên mặt.
  Mép cỏ đỉnh vách và gờ giữa có viền tối, dây leo rủ; đá cạnh thác ướt sẫm một bậc; chân vách có rêu và bóng 4 ô trên nền.
- Thác Bạc: rộng 124 ô ở đỉnh vách, xoè 12 ô mỗi bên tới chân; mỗi cột nước một tông (trắng lụa, xanh nhạt, xanh ngọc nhạt, xanh) và vệt dài 5-10 ô trôi xuống 4 ô mỗi khung (vật `thac-bac` 4 khung, 8 khung/giây, khung 0 vẽ cả vào nền); môi nước sáng ở đỉnh vách, dải bọt ở gờ giữa; bọt chân thác là vật `bot-thac` 3 khung.
  Trên đỉnh đồi có đoạn suối chảy vào thác (mép trên map).
- Vực: mặt nước elip 380x170 ô, vùng sâu và lõi sâu lệch về chân thác, ven bờ sáng, gạch gợn trắng ngắn.
- Bờ đá phẳng quanh vực: phiến đá Voronoi dẹt theo góc nhìn (4 tông), khe xám có rêu, mép trên phiến bắt sáng; mép nước phía bắc có mặt đứng đá 5 ô.
- Suối đá rộng 84 ô từ vực xuống hồ: giữa dòng sẫm, gợn trắng, 4 bậc thác nhỏ (bậc đầu ở chỗ suối ra khỏi bờ đá vực), đá cuội bờ suối vẽ nền nằm nửa trên bờ nửa dưới nước.
- Đá kê: 4 phiến (`da-ke`, `da-ke-2`) dán phẳng chồng mép nhau, mặt đá là nhãn đi được nối hai bờ suối.
- Đường đất đỏ bazan: đỏ gạch hai tông, sỏi trắng xám, hạt đất sẫm, viền sẫm sát cỏ.
- Vườn dâu: 4 luống đất đỏ đắp cao (mặt luống sẫm hơn lối, mép đứng 4 ô), hàng cây dâu có quả, hoa; rào gỗ mặt sau và mặt trước, cổng vườn ở góc trái dưới nhìn ra nhánh đường.
- Vật riêng: nhà gỗ Cô Hoa 195x127 (3,5 px), nhà kính 118x83 (5 px), trạm kiểm lâm 146x82 (4,6 px) từ `nha-doi-thong.webp`; khung check-in 78x85 (ô x2) từ `khung-checkin.webp`.
  Neo khung check-in ở mép sau sàn gỗ (cách đỉnh 64 ô): người đứng trên sàn vẽ trước vòng tim, đứng sau thì khung mờ.
- Số đo khi dựng bước 1 (vùng đi được trừ hộp chặn vật, chỗ câu cách nhau 46 ô trong dải 12 ô sát nước): bờ vực 16 chỗ (phác thảo ước khoảng 10), cả suối 35, hồ 45, quanh bè 10; khung mẫu có 47% số ô đứng được; nền 44 màu.

### 15.2 Hợp đồng dữ liệu cho game

- Bước 2 ghi theo mục 6: `doi-thong-thac-bac/doi-thong-thac-bac.json`, `vat.png`, `vat.json`, `nen/`, `xem/`; spawn (1180, 690).
- Loại nước (`nuoc[].loai`, khớp trường `nuoc` của sinh vật trong `sinh-vat/du-lieu.json`, hàm `vung_nuoc`):
  - `vuc-thac`: mặt nước vực dưới chân thác (Cá Hồi Vân, Cá Tầm, Thần Thác Bạc; sự kiện cá hồi vượt thác).
  - `suoi`: suối đá từ vực xuống hồ (Cá Bống Suối, Cua Đá, Cá Mương, Bình Nước Quân Dụng Móp).
  - `ho-thong`: hồ thông, trừ quanh bè (Cá Trắm Đen, Cá Chình Hoa, Dép Tông Lạc Trại).
  - `be-ca`: nước hồ cách sàn bè cá không quá 40 ô (Cá Tầm, Cá Trắm Đen, Cá Chình Hoa, Dép Tông Lạc Trại).
- Thác và vách không phải nước câu, không đi được; vùng đi được bắt đầu dưới chân vách 2 ô.
- NPC (`npc[].id`, việc): `chi-thao` (790, 335) `chup-anh`, `bac-lam` (240, 520) `doi-rac`, `co-hoa` (915, 600) `ban-moi-dau`, `anh-kiet` (130, 825) `ban-do-cam-trai`, `chu-ba` (1080, 960) `cho-thue-ngua`, `bac-tai-xe-khach-doi` (1240, 565) `dung-cho-xe`; `npc/du-lieu.json` chưa có 6 NPC này.
- Cổng: `phai` (vùng [1236, 600, 44, 100], chữ "Xe khách") sang `pho-cau-son` cổng `phai`, xuất hiện ở (1180, 660) hướng trái.
  Phố Cầu Son hiện ghi đích `doi-thong-thac-bac` cổng `trai` (mục 14.4): khi ghép phải đổi thành `phai`.
- `conVat` bước 1: 2 chuồn chuồn (vực, suối).

### 15.3 Việc còn lại (bước 2)

- Vật và chi tiết phần ngoài khung mẫu: cầu treo (hình riêng thay mặt ván phẳng), trạm cắm trại, lều, lửa trại, ghế khúc gỗ, bãi ngựa có rào, hồ thông (lau sậy, cầu gỗ hồ và bè cá hình riêng, thuyền gỗ neo), trạm xe khách và xe khách ở cổng phải, rừng thông hai mép trái phải, bồn hoa [1060, 575, 1220, 615], tảng đá lở chân vách.
- Con vật mới: ngựa, sóc trên thông, bướm, khói lửa trại.
- Ghi đầu ra vào `map/doi-thong-thac-bac/` (JSON, nền cắt mảnh, atlas, 3 ảnh `xem/`), ảnh va chạm, số đo sức chứa cả map; thông tin 6 NPC ở `npc/du-lieu.json`; ghép vào game và đổi cổng Phố Cầu Son.
- Hiệu ứng sự kiện cá hồi vượt thác (cá nhảy trên thác).

### 15.4 Chỗ còn yếu

- Vách xếp khối khá đều nên nhìn hơi giống tường đá xây; gờ giữa là dải cỏ phẳng.
- Thác rộng, vệt nước dọc đều, chưa có sương bay; vực có vòng sâu nông rõ vì 3 tông xanh ngọc không chuyển dần (không dither).
- Nhà kính AI vẽ phối cảnh thấy hông nhà, lệch góc 3/4 thẳng của nhà khác; nhà Cô Hoa AI vẽ mái ngói đỏ thay vì mái tôn.
- Rào gỗ chỉ có đoạn mặt trước, hai bên vườn dâu để hở; thông nhỏ trên gờ chỉ 2 kiểu lật xen kẽ.
