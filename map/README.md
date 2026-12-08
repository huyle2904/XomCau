# Map

Thư mục này chứa mọi thứ của map: dữ liệu, ảnh nền, thư viện vật, script dựng, ảnh duyệt và phác thảo.
Kiểu vẽ đã đổi (`AGENTS.md` mục 0, 3, 7): map mới vẽ mềm nét, vật chính diện, không yếu tố quốc gia; mẫu là Bãi Biển (mục 17). Map pixel v2 (Bến Cây Gạo, Phố Cầu Son, Đồi Thông Thác Bạc, mục 3-16) chỉ còn là bản đang chạy, không làm tiếp. Game (`game/`) đọc map theo định dạng ở mục 6.
Luật hình ảnh chung ở `AGENTS.md` mục 7; file này là chi tiết.

## 1. Cây thư mục

```text
map/
  README.md
  ben-ong-ba/              map v2 Bến Cây Gạo (dựng lại bằng cong-cu/)
    ben-ong-ba.json        dữ liệu map
    vat.png, vat.json      atlas vật của map (vật riêng cộng vật lấy từ thu-vien/) và bảng kê
    nen/nen-<cột>-<hàng>.png   nền cắt mảnh tối đa 512x512 ô
    xem/                   ảnh duyệt: map-toan-canh.png (x1), map-goc-x2.png (khung 960x540 quanh quán nước, x2), map-va-cham.png (soi dữ liệu)
  pho-cau-son/             map v2 Phố Cầu Son 1659x948 ô: du-lieu.json (bố cục), nguon/ (ảnh pixel, mảnh AI bắt lưới, ảnh mềm đã duyệt làm mốc), pho-cau-son.json, vat.png, vat.json, nen/, nen-mem/ (bản mềm thử, mục 14.7), xem/ (mục 14)
  doi-thong-thac-bac/      map v2 Đồi Thông Thác Bạc (mục 15), cùng cấu trúc: doi-thong-thac-bac.json, vat.png, vat.json, nen/, xem/ (map-goc-x2.png là khung quanh thác)
  nha-cap-1/, nha-cap-2/, nha-cap-3/   3 map nhà riêng (mục 16): nha-cap-<n>.json, vat.json rỗng, nen/, xem/ (nha-mau-x2.png là bày thử nội thất)
  thu-vien/                thư viện vật dùng chung mọi map (mục 14.1): vat.png, vat.json
  thu-vien-mem/            thư viện vật mềm nét dùng chung mọi map mới (mục 17): du-lieu.json (cỡ, neo, hộp chặn, bóng), nguon/ (ảnh GPT từng vật, lời nhắc), vat-mem.webp, vat.json, xem/thu-vien-mem.png
  bai-bien/                Bãi Biển mềm nét 2400x1400 ô (mục 17): du-lieu.json (nguồn), nguon/ (vân, decal, vật riêng GPT, lời nhắc), bai-bien.json, vat.json, vat-rieng.webp, nen/, nuoc/, xem/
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
- `pho-cau-son`: ảnh phố mềm đã được người dùng duyệt qua bản đi thử, vẽ lại thành pixel thật 1659x948 ô (1 ô = 1 px, bảng màu chung) giữ đúng bố cục bằng `ve_pho_pixel.py`; dữ liệu tương tác dựng bằng `dung_pho_cau_son.py` (mục 14); cổng trái về Bến Cây Gạo, cổng phải "Xe khách" lên Đồi Thông Thác Bạc.
- `ao-lang`, `bo-song`: map cũ tạm (đơn vị px thế giới bản cũ, người cao 100 px, nền webp), đóng băng, không dựng lại; đã ẩn khỏi game (bỏ khỏi `DUONG.maps` của `game/du-lieu.js`, không còn cổng nào dẫn tới), dữ liệu giữ để làm lại.
- `vat-cu`: thư viện vật của 2 map cũ; script dựng map cũ đã xoá (còn trong git ở mốc `truoc-chuan-hoa`).
- `doi-thong-thac-bac`: map v2 thứ ba, 1280x1536 ô (map dọc), đã dựng đủ (mục 15) và có trong game (`game/README.md` mục "Đồi Thông Thác Bạc trong game"); cổng phải về Phố Cầu Son.
- Ao Làng, Bờ Sông tạm gác.

## 3. Dựng lại map v2

- Cần Python 3.12 có `numpy`, `Pillow`, `opencv-python`, `perfect-pixel` (`unfake` tuỳ chọn).
- Lệnh (khoảng 1 phút, ghi đè đầu ra; thư viện dựng trước vì atlas của từng map lấy vật từ đó):

```sh
cd map/cong-cu
python thu_vien.py
python dung_vat.py
python dung_map.py
python ve_pho_pixel.py              # ảnh pixel Phố Cầu Son (mục 14.2): chạy sau thu_vien.py khi đổi mảnh, mảnh xoá hoặc cây nền
python dung_pho_cau_son.py [thư mục ngoài repo để ghi thêm ảnh khung có nhân vật làm thước]
python dung_doi_thong.py [thư mục ngoài repo để ghi thêm ảnh khung có nhân vật làm thước]
python dung_nha.py                  # 3 map nhà riêng (mục 16); ảnh bày thử cần vat-pham/anh/noi-that/ đã dựng
```

- `thu_vien.py`: dựng thư viện vật chung `thu-vien/vat.png`, `vat.json` (mục 14.1); chứa luôn các hàm vẽ trên lưới (ảnh, viền, xếp atlas, khung thở) và vật vẽ code dùng chung.
- `dung_vat.py`: atlas Bến Cây Gạo = vật riêng (cây gạo, quán nước, nhà lá; khói bếp, hoa gạo rơi vẽ code) cộng vật thư viện theo id, ghi `ben-ong-ba/vat.png` và `vat.json`.
- `dung_map.py`: vẽ nền trên lưới bằng code, đặt vật, tính vùng đi được và nước, ghi `ben-ong-ba/nen/`, `ben-ong-ba.json` và 3 ảnh trong `ben-ong-ba/xem/`; in số chi tiết nền và số đo sức chứa (mục 9).
- `ve_pho_pixel.py`: vẽ ảnh pixel `pho-cau-son/nguon/pho-cau-son-pixel.png` (mục 14.2): ghép 16 mảnh GPT Image 2 đã bắt lưới trong `pho-cau-son/nguon/pixel/`, thay vùng vật giống Bến Dừa bằng mảnh xoá `nguon/va/`, đổi màu dãy nhà, vẽ cây sau dãy nhà từ thư viện, vẽ lại gạch lát và mặt nước bằng code; lệnh `vao`/`bat` (vẽ lại một mảnh) và `vao-xoa`/`bat-xoa` (mảnh xoá).
- `dung_pho_cau_son.py`: đóng gói ảnh pixel phố theo `pho-cau-son/du-lieu.json`: cắt nền, atlas gồm lớp che (tháp, xe) và vật thư viện `vatThuVien` (cây, đèn, ghế), đa giác tương tác, 3 ảnh duyệt; chạy sau `thu_vien.py`, không bắt lưới lại (mục 14).
- `dung_doi_thong.py`: atlas, nền, JSON, 3 ảnh duyệt của Đồi Thông Thác Bạc; in số đo sức chứa (mục 15.3).
- `nen_chung.py`: phần chung của script dựng map (cỏ, lối đất, bờ nước, gạch gợn, bóng đổ, đa giác, ghép cảnh duyệt, dán hình phẳng, cắt mảnh nền); Bến Cây Gạo và Đồi Thông kế thừa `NenGoc`; Phố Cầu Son chỉ dùng hàm cắt mảnh và xuất đa giác.
- Mỗi lần tách hay chuyển phần chung, Bến Cây Gạo dựng lại vẫn y nguyên từng pixel (đã so cả 6 mảnh nền, 3 ảnh duyệt, từng vật trong atlas; JSON chỉ khác cổng phải khi đổi đích sang Phố Cầu Son).
- `tach_vat.py` chạy riêng để soi vật trong một ảnh nguồn: `python tach_vat.py <thư mục tạm ngoài repo> <tên nguồn>[@k] ...` (k nguyên: bắt ở cỡ ô gấp k; k có dấu chấm, ví dụ `@4.4`: bắt lưới đều mỗi ô 4,4 px).
- Bắt lưới (`perfect_pixel`, lấy màu đa số) có k-means dùng bộ ngẫu nhiên chung của OpenCV: `dung_atlas` (thu_vien.py) đặt hạt cố định trước mỗi vật và giữ nguyên pixel vật đã có trong atlas cũ (cùng nguồn), nên dựng lại không đổi vật cũ.
  Atlas thư viện là nguồn pixel của vật chung; xoá nó thì vật cũ của Bến Cây Gạo bắt lưới lại có thể lệch vài pixel so với bản đang dùng.
- `don_tuong.py` chạy riêng để dọn vật bắt lưới đều bị lấm tấm (tường chung cư, showroom; thân xe khách, tàu buýt sông chéo 3/4): bắt lưới vật từ ảnh nguồn như `thu_vien.py` rồi sửa trên lưới (bỏ ô lẻ, lấp đốm lạ trong mảng tường, sơn lại mảng tường phẳng 2-3 tông: nền, trụ sáng, bóng 3 ô dưới gờ và ban công; gờ kem sáng trên tối dưới; chung cư thêm gờ ngang suốt mặt tiền thành dải đá kem 3 tông có bóng 2 ô dưới gờ), ghi `nguon/<tên>-sach.webp` 1 ô = 1 px.
  `thu_vien.py` bắt lưới lại các ảnh `-sach` ở ô 1,0 px nên giữ nguyên từng pixel; cửa sổ, cây, chậu, biển không đổi vì màu không thuộc bộ màu tường.
  Đổi luật dọn rồi chạy lại `don_tuong.py` thì `nguon` trong bảng kê không đổi, nên phải bỏ mục đó khỏi `thu-vien/vat.json` trước khi dựng, không thì `dung_atlas` giữ pixel cũ; chỉ làm vậy với vật chưa map nào khác dùng.
  Phố Cầu Son mới không lấy các vật này, không chạy `don_tuong.py`.
- `chung.py` lấy đường dẫn từ `cong-cu-chung/duong_dan.py`; bảng màu đọc ở `cong-cu/bang-mau.json`.
- Bố cục (toạ độ lối, sân, bến, cầu, vật, NPC, con vật, cổng) và mật độ chi tiết nền (`CHI_TIET`) khai báo trong script Bến Cây Gạo và Đồi Thông; bảng vật chung ở `thu_vien.py`, vật riêng ở `dung_vat.py`, `dung_doi_thong.py`; bố cục phố đã duyệt chỉ ở `pho-cau-son/du-lieu.json`.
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

- Vẽ thẳng trên lưới bằng code: cỏ 3 tông có vệt lá, túm cỏ, cụm hoa, đốm sáng tối, bụi cỏ nhỏ, hoa lẻ; lối đất mép cong, viền tối 1 ô, sỏi; bến đá bậc; ruộng lúa nước (thửa méo bờ cong nhẹ, góc bo, mỗi thửa một độ lúa: hàng khóm lúa 3 tông, dải nước giữa hàng, gạch gợn trắng); mương uốn có mảng bèo tấm bám mép, bèo cái, bọt nước xả dưới ống cống; sông có mặt đứng bờ đất và gạch gợn trắng; vùng nước sâu tô đúng bằng mặt nạ `sau` (`song-sau`) của JSON.
- Chi tiết sân làng (Bến Cây Gạo): vết bánh xe bò 2 rãnh, cọng rơm, hạt thóc, lá rụng, đốm nước nhỏ giọt dưới lưới; đều nằm phẳng trên nền, không chặn lối.
- Phố Cầu Son: toàn cảnh ảnh đã duyệt được vẽ lại thành pixel giữ đúng bố cục, thêm dữ liệu va chạm, loại nước, NPC, cổng, lớp che diễn viên cắt từ ảnh và vật thư viện (mục 14.2).
- Hình phẳng (lá sen, lục bình, bèo, cụm đá) của các map dựng bằng code là hình AI dán thẳng vào nền; bóng đổ của vật là elip tối một bậc màu nền (không trong mờ).
- Ảnh cảnh AI liền một tấm thường dùng làm ảnh không khí; riêng Phố Cầu Son dùng đúng bố cục ảnh hoàn chỉnh được người dùng duyệt (vẽ lại pixel từng mảnh, mục 14.2) và đóng gói đa giác tương tác, không vẽ lại theo phác thảo cũ.

## 6. Định dạng dữ liệu

Mọi toạ độ tính bằng ô, gốc trên trái, y hướng xuống.
Đường file trong JSON tương đối với thư mục chứa file JSON đó.

`ben-ong-ba/ben-ong-ba.json`:

```json
{
  "id": "ben-ong-ba", "ten": "Bến Cây Gạo", "o": 16,
  "kichThuoc": { "w": 1504, "h": 864 },
  "spawn": { "x": 860, "y": 560, "huong": "xuong" },
  "nen": [{ "file": "nen/nen-0-0.png", "x": 0, "y": 0, "w": 512, "h": 512 }],
  "vat": [{ "id": "cay-gao", "x": 600, "y": 600, "lat": false }],
  "diDuoc": [{ "ngoai": [[0, 0]], "lo": [[[0, 0]]] }],
  "nuoc": [{ "poly": [[0, 0]], "loai": "song" }],
  "camCau": [[[0, 0]]],
  "npc": [{ "id": "ong-ba", "x": 858, "y": 432, "huong": "xuong", "viec": "rot-che" }],
  "conVat": [{ "loai": "vit", "duong": [[0, 0]], "tocDo": 9 }],
  "cong": [{ "id": "phai", "vung": [1456, 345, 48, 95], "den": { "map": "pho-cau-son", "cong": "trai" }, "nhan": "Phố Cầu Son", "spawn": { "x": 1400, "y": 390, "huong": "trai" } }]
}
```

- `vat[].x, y` là điểm chân (neo) của vật; vẽ xếp theo y.
- `diDuoc`: các vùng đi được (đa giác ngoài trừ các lỗ); đá, cầu tre, ván, sàn xuồng neo đều đi được.
- `nuoc[].loai` là kiểu nước, quyết định nhóm cá (`sinh-vat/du-lieu.json` trường `nuoc`): Bến Cây Gạo `song`, `sau`, `muong`, `ruong`, `vung`; Phố Cầu Son `ho`, `quanh-dao`, `dai-phun`, `song`, `song-sau` (mục 14.3); Đồi Thông Thác Bạc `vuc-thac`, `suoi`, `ho-thong`, `be-ca` (mục 15.2); đa giác nước không có lỗ.
- `camCau` (tuỳ chọn): chỗ nước không cho câu (vũng trâu, giếng, chân đài phun).
- `npc`: chỉ vị trí, hướng, việc; mọi thông tin khác của NPC ở `npc/du-lieu.json`; game đặt NPC bằng nhân vật rig.
- `conVat`: con vật và thuyền đi theo đường gấp khúc lặp (điểm cuối nối về điểm đầu) với tốc độ ô/giây; ảnh lấy trong `vat.json`, hình vẽ quay trái, đi sang phải thì lật.
  Tuỳ chọn: `dung: [[chỉ số điểm, giây]]` dừng ở điểm đó; `chuKy: giây` thì đường là đường hở chạy một lượt từ điểm đầu tới điểm cuối (thường ở ngoài mép map) rồi ẩn tới hết chu kỳ, lượt chạy tính theo đồng hồ chung (`Date.now()`) để mọi người chơi thấy cùng lúc (tàu buýt sông cập bến 10 phút một lần).
- `cong`: vùng chạm `[x, y, w, h]`, map và cổng đích, chữ bảng, chỗ xuất hiện trong map này khi từ map đích sang; map đích chưa có trong game (chưa có trong `DUONG.maps`) thì game coi là cổng `dong-tam`: bước vào thì báo "Sắp mở", không chuyển map (hiện không còn cổng nào như vậy).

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
  Ngoại lệ: ảnh pixel Phố Cầu Son là ảnh nền liền một tấm, không phải vật thư viện, nên ánh xạ vào cả 67 màu (`ve_pho_pixel.py`); nâu đen viền GUI `#2A1A14` đổi thành nâu than `#362824`.
- Mọi màu nền và vật phải nằm trong bảng (Bến Cây Gạo: nền 55 màu, vật 56 màu; Phố Cầu Son: ảnh pixel 66 màu, không nối thêm màu); thiếu màu thì chỉ nối thêm ở cuối và ghi lý do vào file này.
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

Bến Cây Gạo hiện tại (sau lượt làm thoáng 2, theo chỗ người dùng khoanh, rồi lượt làm đẹp ruộng, mương, sân):

- Lượt 2 bỏ vườn rau, lu nước, 3 chiếu phơi thóc, rào tre ngắn, chòi vá lưới, 2 bảng gỗ giữa sân (chỗ đó thành cỏ, đất như nền quanh); bỏ dải bờ cỏ, bụi xanh dưới cùng, sông chạy tới mép dưới map.
- Lượt làm đẹp thêm lại có chừng mực: sân nhà 1 nong ớt (dán nền) và 1 bó củi sát tường; sân giàn lưới 1 thúng chai úp và 1 cuộn dây phao (dán nền); đầu mương 1 gàu sòng, 2 ống cống nhỏ; còn lại là chi tiết nền phẳng.
- Đặt 105 vật (lượt 2: 99, lượt 1: 100, ban đầu 155): cây cối 38, đồ nhỏ 13, gợn nước động 38, cộng nhà, quán, con vật; hình phẳng dán nền 10.
- Chi tiết nền: túm cỏ 5279, cụm hoa 216, đốm sáng tối 681, bụi cỏ nhỏ 276, hoa lẻ 521, sỏi 488; ruộng 31 hàng lúa, 24 gạch gợn, 5 vệt trời trên thửa mạ; mương 19 mảng bèo, 5 khóm bèo cái; sân 476 ô vết bánh xe, 22 cọng rơm, 26 hạt thóc, 28 lá rụng, 9 đốm nước nhỏ giọt.
- Sân đất trống quanh quán và spawn 85899 ô (elip 500x230 ô quanh (860, 500)), không đổi; ô đứng được cả map 618557.
- Bờ câu được 4806 ô (bờ sông đất cỏ 987, bến đá 270, cầu tre 458, ván và sàn xuồng 1012, mương 727, ruộng 1352); xếp được 78 chỗ cách nhau 46 ô; ô câu được (cách nước không quá 30 ô) 112578.
- Trước lượt làm đẹp: bờ câu 4796 ô (mương 821, ruộng 1248), 77 chỗ, ô câu được 106877; thửa bo cong ít mép hơn thửa chữ nhật nên thửa trái chia đôi bằng một bờ con để bờ câu không giảm; mương bắt đầu từ x 1066 để chừa lối 25 ô giữa quán và đầu mương (thử đầu mương bo tròn ở x 1054 thì lối còn 13 ô, vừa khít hộp chân 13 ô, game tìm đường phải vòng sau quán).
- Lối chính hẹp nhất 90 ô; khe cổng phải 95 ô; cả vùng đi được trừ hộp chặn là một vùng liền (kể cả mọi bờ ruộng, bờ con giữa thửa trái, dải bờ giữa ruộng và mương); đã thử trong game tìm đường tới bờ con, 2 bờ giữa, bờ trên, dải bờ qua 2 ống cống, bờ nam mương đều tới trong 1-3 giây.

## 10. Không vẽ người trong map

- Người dùng: ngoài NPC thì không có hình người nào vẽ sẵn trong map (nhìn rất giả); con vật thì được.
- Không vẽ người trên đò, xuồng, trong nhà, kể cả bóng người; đò ngang Bến Cây Gạo là đò trống (`nguon/do-trong.webp`, sửa từ `thuyen-3.webp` bỏ người chèo và 2 khách).
- NPC do game đặt bằng nhân vật rig theo mục `npc`; con vật (trâu, gà, vịt, chó, cò, chuồn chuồn) vẽ trong thư viện vật.

## 11. Bến Cây Gạo v2: các khu và nguồn vật

- Bố cục lấy từ phác thảo `phac-thao/ben-ong-ba.png`: nhà lá Ông Ba có khói bếp, sân phơi thoáng (chỉ nong ớt, bó củi, vết xe bò), giếng, chuồng gà (trên trái); quán nước lá và cây gạo hoa đỏ có chiếu cờ, chó ngủ (giữa); bến đá 4 bậc (giữa dưới); ruộng lúa nước có cò, mương, trâu ở vũng (phải); giàn phơi lưới (trái); sông, cầu tre chữ T, 2 xuồng neo có ván, đò ngang trôi (dưới); cổng tre mép phải sang Phố Cầu Son.
- Ruộng: 4 thửa lúa nước lệch nhau (khoảng 128x46, 128x60, 122x128, 76x110 ô), mỗi thửa là đa giác 4 góc có điểm giữa cạnh lệch vài ô (bờ cong nhẹ), góc bo bán kính 9 ô; ngăn bằng bờ cỏ rộng 16-30 ô (bờ trên sát lũy tre, bờ con chéo nhẹ chia đôi thửa trái, 2 bờ giữa, dải bờ dưới); mỗi thửa một độ lúa: lúa dày sẫm (trên trái), lúa đang lên (dưới trái, phải), mạ mới cấy so le lộ nhiều nước (giữa).
- Mương uốn nhẹ (tim lượn 2 sóng sin, rộng 18-23 ô) từ x 1066, đầu trái bo tròn có gàu sòng dựng bờ nam treo gàu trên mặt nước, đầu phải chạy khuất dưới bụi tre; thửa dưới trái và thửa phải xả nước xuống mương qua ống cống nhỏ dưới dải bờ (không còn khe nước cắt bờ); lên bờ ruộng từ bãi cỏ giữa quán và ruộng, qua lối 25 ô giữa quán và đầu mương hoặc vòng sau quán; mỗi thửa là một đa giác `ruong` không lỗ, đứng chỗ nào trên bờ cũng câu được.
- Mép map chặn bằng cảnh: lũy tre thưa mép trên, bụi tre hai bên; mép dưới là mặt sông chạy tới tận mép map (nước tự chặn, không có bờ xa).
- NPC: Ông Ba trước quầy quán, chú Tư Lưới đứng vá cạnh giàn lưới, cụ Tám và cụ Chín ở chiếu cờ, bé Bin cạnh vũng trâu.
- Con vật: đò ngang trống trôi dọc sông qua lại giữa xuồng neo trái và cầu tre, đàn 4 vịt, trâu quanh vũng, gà và 2 gà con trên sân phơi, 2 cò trong ruộng (thửa dưới trái, thửa phải), 2 chuồn chuồn.
- Sân nhà Ông Ba: vết bánh xe bò từ lối chính vào tận đống rơm, rơm vương quanh đống rơm, thóc rải trước chuồng gà, lá mít, lá chuối khô rụng, nong ớt phơi giữa sân trái, bó củi dựa chân tường dưới bếp; sân giàn lưới: đốm nước nhỏ giọt dưới lưới, cuộn dây phao dưới chân giàn, thúng chai úp cạnh lối xuống sông.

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
| `san-lang.webp` | thúng chai úp, nong ớt, bó củi, cuộn dây phao, gàu sòng, ống cống nhỏ (vật thứ 2, đòn gánh treo thúng, không dùng); nền trắng đã đổi trong suốt để chỗ trắng kín giữa chân gàu sòng không thành vật | 33-62 rộng |
| code | gà, gà con, vịt, chiếu cờ, gợn nước, khói, hoa gạo rơi, cờ phướn, chuồn chuồn | 9-51 rộng |

Atlas Bến Cây Gạo có 55 vật: 5 vật riêng (cây gạo, quán nước, nhà lá, khói bếp, hoa gạo rơi) và 50 vật thư viện; mọi vật còn lại trong bảng trên đã chuyển vào `thu-vien/` giữ đúng pixel (mục 14.1), kể cả 4 vật không còn đặt ở Bến Cây Gạo (giỏ lờ, tảng đá, bụi dâm bụt, rào tre dài); 6 vật của `san-lang.webp` vẽ thẳng vào thư viện.

## 12. Phác thảo và câu hỏi chờ người dùng

- `phac-thao/` có sơ đồ, ảnh không khí và ghi chú cho Bến Cây Gạo, Ao Làng, Bờ Sông v2 (đơn vị px thế giới bản cũ), cùng `tong-quan.png` nối 3 map; theo `AGENTS.md`, layout phải được duyệt trước khi dựng map thật.
- Đã chốt sau phác thảo: bố cục và cách vẽ map v2 được chọn; đò ngang để trống, chỉ trang trí; không có chỗ câu cố định (mục 7, số chỗ câu và "kiểu chỗ câu" trong phác thảo thay bằng luật câu gần nước); mỗi map thoáng cho 20-30 người (mục 9); không vẽ người (mục 10).
- Câu hỏi còn chờ (mục 9 của từng file `phac-thao/<id>.md`):
  - Bến Cây Gạo: sự kiện "Đò cập bến" 10 phút một lần có vừa không.
  - Ao Làng: thủy đình múa rối nước làm cảnh biểu tượng; đình làng chỉ trang trí hay vào được; "Giờ rối nước" 30 phút một lần; chợ cá ở góc trên phải; cỡ 3000x1800 px.
  - Bờ Sông: cầu khỉ ở lối chính kèm lối vòng qua cầu ván; chu kỳ nước lớn, nước ròng; ghe chợ nổi bán mồi thật hay trang trí; vùng nước sâu đầu bến cho Cá Hô có đủ rộng; cỡ 3200x1700 px.

- Map mới (đơn vị ô, Ao Làng và Bờ Sông tạm gác):
  - `pho-cau-son`: dùng ảnh phố mới được người dùng duyệt trong bản đi thử; `pho-cau-son/du-lieu.json` là nguồn bố cục hiện tại, phác thảo cũ không còn là nguồn dựng phố.
  - `doi-thong-thac-bac`: Đồi Thông Thác Bạc, map dọc cao nguyên; phác thảo và khung mẫu bước 1 đã duyệt (main duyệt thay người dùng), đã dựng đủ (mục 15); câu hỏi ở mục 10 của file `.md` vẫn mở cho người dùng.
  - `bai-bien`: phác thảo map 4 đã đổi theo hình người dùng ngày 2026-10-03: đất và bãi cát ở trái, biển ở phải, kè đá rộng 140 ô vươn về đông tới sân hải đăng; phía bắc kè có ghềnh/rạn cạn, phía nam có vịnh thúng.
    Nguồn là `phac-thao/bai-bien.json`, ảnh duyệt bố cục `phac-thao/bai-bien.png`, thiết kế `phac-thao/bai-bien.md`.
    Dựng lại sơ đồ bằng `python map/cong-cu/ve_phac_thao.py bai-bien`; chưa dựng map thật hoặc nạp vào game trước khi người dùng duyệt.

## 13. Chỗ còn yếu

- Cỡ vật do AI quyết, không chỉnh bằng co giãn: quán nước 320x215 to hơn mục tiêu 240x189 khoảng 1/3 bề ngang; cây gạo 379x251 rộng hơn mục tiêu 303x256 (để nổi bật vì là cảnh biểu tượng); đò 280 ô, xuồng 228 ô hơi dài.
- Đồ nhỏ lấy ảnh AI cũ (ghế đẩu 33x26, kẻng 48x43) hơi to so với người 57 ô; cây dừa 82x75 thấp hơn mong muốn; chuồng gà hơi to.
- Bãi cỏ giữa quán và ruộng vẫn rộng, chỉ có gàu sòng ở đầu mương làm điểm nhấn.
- Ruộng: hàng lúa vẫn thẳng ngang đều (đúng ruộng cấy) nhưng thửa mạ mới cấy lộ nhiều nước nhìn hơi thưa; bờ con giữa thửa trái rộng 16-20 ô nên người đứng trên đó chồng hình lên hai thửa; cò đi trong thửa dưới trái có lúc che người đứng bờ con.
- Đồ sân làng mới bắt lưới đều từ một ảnh GPT Image 2 (`san-lang.webp`, ô 8-12 px): chân tre gàu sòng mảnh 2 ô; thúng chai 50x32 hơi to so với giàn lưới.
- Vết bánh xe phần đầu khuất dưới tán cây gạo nên chỉ thấy đoạn trước đống rơm; thóc, lá rụng, đốm nước nhỏ 1-3 ô nên chỉ rõ khi phóng x2.
- Lũy tre mép trên chỉ còn một hàng nên lộ dải cỏ sẫm giữa các bụi (vùng đi được vẫn dừng ở y 141).
- Số bờ câu của ván và sàn xuồng (1012 ô) tính cả viền sàn xuồng; đứng thật trên xuồng chỉ vài người, bờ đất liền là 3852 ô.
- Mảng nước sâu dùng `#0EA7EA`, khác nước nông vừa phải; muốn rõ hơn thì đổi tông sẫm hơn trong bảng.
- Ao Làng, Bờ Sông còn là map cũ khác lưới và khác cách vẽ; từ khi Bến Cây Gạo nối sang Phố Cầu Son thì không còn cổng nào dẫn tới.

## 14. Thư viện vật chung và Phố Cầu Son

### 14.1 Thư viện vật chung (`thu-vien/`)

- Theo `AGENTS.md` mục 7: vật dùng lại được vẽ một lần vào `thu-vien/vat.png`, `vat.json` (cùng định dạng `vat.json` mục 6); vật riêng một map để trong script map đó.
- Script map lấy vật thư viện theo id (`gop_atlas` trong `thu_vien.py`) rồi gộp với vật riêng thành atlas của map (`<id>/vat.png`, `vat.json`), nên game vẫn đọc một `vat.json` mỗi map; trường `nguon` ghi "thư viện: ...".
- Bảng vật ở đầu `thu_vien.py`: `VAT_AI` (ảnh AI, có `k`), `VAT_THO` (ảnh AI một khung thêm khung thở), `VAT_CODE` (vẽ code), `CAM_MAU` (màu cấm theo vật).
- Vật của Bến Cây Gạo đã chuyển hết vào đây (chép đúng pixel từ atlas cũ một lần, giữ `nguon` cũ; từ đó `thu_vien.py` giữ pixel đó khi dựng lại); Bến Cây Gạo dựng lại y nguyên từng pixel (mục 3).
- Hiện có 143 vật (cuối bảng `VAT_AI`: cổng gỗ Xóm Nhà `cong-xom-nha` 139x95 từ `cong-xom-nha.webp`, ô 9,78 px, mái ngói đỏ, bảng treo trống, không hộp chặn, đặt ở Bến Cây Gạo mục 16.3):
  - Cây, bụi: bằng lăng tím 2 cỡ, sấu Hà Nội tán 3 tầng 2 cỡ, bàng tán tầng 3 kiểu, cây mít (quả trên thân), chuối, dừa, 5 bụi tre, bụi hoa giấy, bụi xanh, bụi hoa trắng, bụi dâm bụt, cỏ lau.
    Không còn liễu rủ và cây tán tròn có quả: giống Bến Dừa (`tai-lieu/tham-khao/ben-dua/so-sanh-khac-biet.md`).
  - Nhà phố: 5 nhà ống mặt tiền (cà phê, đồ câu, thời trang, thú cưng, cửa cuốn; biển trống, chữ do GUI), chung cư cũ 4 tầng 2 bản (`chung-cu` bản đầu tường lấm tấm giữ nguyên, không map nào đặt nữa; `chung-cu-2` đã dọn tường phẳng, gờ ngang thành dải đá kem 3 tông).
    Tường vàng, mái ngói đỏ đã đổi bằng code (`DOI_MAU_VAT`): tường xanh ngọc, hồng, kem; mái ngói âm dương nâu hoặc xám.
  - Đồ phố: thân đài phun nước, tia nước phun (code), cột đèn gang sơn son 1 bóng (`den-pho` 15x72), 2 bóng (`den-pho-doi` 37x96) và ghế gỗ nan xanh ngọc khung gang (`ghe-nan` 52x29, `ghe-nan-2` 40x29) vẽ code, bồn hoa vuông, tròn, thùng rác, bàn ghế nhựa, cọc đá, bảng thi câu có loa, rào "đang sửa", lan can bờ kè và cột lan can (code), trụ đá đầu cầu (code).
  - Xe đậu và bến (cảnh pixel quay trái, không phải xe mềm của game): xe máy vàng (`xe-may-vang`, Cub đỏ cũ đổi màu), xanh, xe đạp nâu đỏ, xe điện mini, xích lô, xe bánh mì (nhìn ngang), xe khách và tàu buýt sông mỗi thứ 2 bản (`xe-khach` nhìn ngang dùng ở Đồi Thông); trạm xe buýt, biển xe buýt, mái chờ bến xe, mái bến tàu.
  - Làng: đống rơm, chuồng gà, giàn lưới, 2 trụ cổng tre, giếng, rào tre, tảng đá, cụm đá, giỏ lờ, xuồng, đò ngang trống, 2 ghế đẩu, chõng tre, 2 bảng gỗ, kẻng, cọc gỗ, chiếu cờ, cờ phướn (code); đồ sân làng, ruộng (vẽ lượt làm đẹp Bến Cây Gạo): thúng chai úp, nong ớt và cuộn dây phao (dán phẳng vào nền), bó củi, gàu sòng, ống cống nhỏ.
  - Nước, con vật: lá sen, lá sen nhỏ, lục bình, bèo, gợn nước 3 kiểu (code), trâu, chó vàng, cò, gà, gà con, vịt (code), thuyền đạp vịt, bồ câu, mèo ngủ, chuồn chuồn (code).
  - Cao nguyên (vẽ cho Đồi Thông): thông ba lá lớn 2 kiểu, thông nhỏ 2 kiểu, dương xỉ, dã quỳ, cỏ hoa dại, cẩm tú cầu, bụi tròn hoa trắng, đá rêu lớn, đá rêu, đá chồng, đá cuội 2 cỡ, 2 đá kê phẳng (dán vào nền, mặt đá đi được), rào gỗ ngang, rào gỗ dọc và cột rào (code).
  - Cắm trại, trang trại: lều cam, lều vải be, lều tròn xanh, bếp lửa trại (vòng đá, củi), lửa trại 3 khung và khói lửa trại 4 khung (code), ghế gốc cây, ghế khúc gỗ, ghế xếp, cột đèn lồng, máng nước, cuộn rơm, thuyền gỗ; con vật ngựa (đứng, cúi gặm cỏ), sóc (ngồi, chạy), bướm vàng, bướm xanh (code).
  - Trang trí lễ (`le-hoi.webp`, GPT Image 2 tham chiếu `ben-ong-ba/xem/map-toan-canh.png`, bắt ở đúng ô AI vẽ khoảng 5 px): chậu mai vàng 75x84, chậu quất 63x75, cặp câu đối đỏ 62x74, đèn ông sao trên cột 65x68, đèn kéo quân 45x71; không nằm trong bố cục map nào: game đọc thẳng `thu-vien/vat.json`, `vat.png` (`DUONG.thuVien`) và đặt theo `leHoi.ds[].vat` của `choi-chung/du-lieu.json` khi tới dịp, quanh chỗ xuất hiện, không chặn lối chính (`game/README.md` mục 6, Lễ theo lịch Việt); đổi `chan` của các vật này thì chạy lại `thu_vien.py` là game thấy, không cần dựng lại map.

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
| `nha-doi-thong.webp` | rào gỗ 111x30 (thư viện), trạm kiểm lâm (vật riêng Đồi Thông); nhà gỗ và nhà kính bản đầu trong ảnh này không dùng nữa | 4,6-5,5 px |
| `cam-trai.webp` | lều cam 58x52, lều be 57x52, lều tròn 60x51, bếp lửa trại 46x33, ghế gốc cây 19x19, ghế khúc gỗ 43x19, ghế xếp 23x27, cột đèn lồng 23x48 | 6,0-12 px |
| `ngua-soc.webp` | ngựa 90x76 (2 khung, căn đáy phải), máng nước 45x33, cuộn rơm 38x36, sóc 32x19 (2 khung), thuyền gỗ 109x46 | 4,7-10 px |
| `nha-doi-thong-2.webp` | nhà gỗ Cô Hoa mái ván gỗ, nhà kính nhìn thẳng, trạm cắm trại, chòi bè cá (vật riêng Đồi Thông, mục 15.1) | 3,2-6,5 px |
| code | rào gỗ dọc 9x70 (nhịp 40 ô, cột chép theo cột của rào ngang), cột rào 9x30, lửa trại 18x22, khói lửa trại 28x62, bướm 9x7 | |
| `cay-bang-2.webp` | cây bàng tán tầng 2 kiểu: thấp tán rộng 186x107, cao 148x137 | 6,6 và 5,2 px |
| `cay-pho-2.webp` | bằng lăng tím 101x86, 62x69; sấu 3 tầng 78x84, 62x69; bàng tầng nhỏ (`cay-bang`) 89x71; cây mít quả trên thân 82x75; nền trắng kẹt trong tán thành trong suốt (`DOI_MAU_VAT`) | dò lưới (~6 px) |
| code | cột đèn sơn son 15x72, 37x96; ghế nan xanh ngọc 52x29, 40x29 | |
| `xe-khach-tau-2.webp` | xe khách 269x84 và tàu buýt sông 289x69 vẽ chéo 3/4 (thấy mái), bắt lưới rồi dọn bằng `don_tuong.py` thành `xe-khach-sach.webp`, `tau-buyt-song-sach.webp` | 5,2 và 5,0 px, rồi 1,0 px |
| `chung-cu-sach.webp`, `showroom-sach.webp` | chung cư cũ 200x273 (`chung-cu-2`), showroom xe 312x216 (vật riêng Phố Cầu Son) đã dọn tường bằng `don_tuong.py` từ `chung-cu.webp`, `showroom.webp` | 1,0 px |
| `san-lang.webp` | thúng chai 50x32, nong ớt 40x24, bó củi 33x20 (ô 8 px); cuộn dây phao 40x21, gàu sòng 40x50 (ô 10 px); ống cống nhỏ 42x18 (ô 12 px); vật thứ 2 (đòn gánh treo 2 thúng) không dùng | 8-12 px |

- `thong.webp`, `cay-cao-nguyen.webp` là ảnh AI đã giãn các vật ra theo hàng ngang (giữ nguyên pixel) để bắt lưới tách đúng từng vật (hai vật dính nhau thì gộp thành một hộp).

### 14.2 Phố Cầu Son: ảnh pixel từ ảnh được duyệt và bố cục tương tác

- Ảnh người dùng duyệt qua bản đi thử là `pho-cau-son/nguon/pho-cau-son-duyet.webp`, 1659x948 px: ảnh GPT mềm (chống răng cưa, hơn 600.000 màu, mỗi điểm vẽ khoảng 1,4 px), đặt thẳng vào game thì nhìn mờ cạnh Bến Cây Gạo và Đồi Thông; ảnh này giữ trong `nguon/` làm mốc bố cục.
- Game dùng ảnh pixel `pho-cau-son/nguon/pho-cau-son-pixel.png` (trường `anh` của `du-lieu.json`): cùng cỡ 1659x948, 1 ô = 1 px, alpha cứng, 66 màu của bảng chung, giữ đúng chỗ và cỡ mọi công trình, cây, hồ, đường, NPC, cổng như ảnh duyệt (người dùng chỉ đòi sửa đồ hoạ).
- Cách vẽ (`cong-cu/ve_pho_pixel.py`): 16 mảnh 512x341 ô chồng mép 130-139 ô; mỗi mảnh phóng x3 nearest đưa GPT Image 2 (`generate_image` của omp) vẽ lại thành pixel, kèm 2 ảnh tham chiếu cùng tỉ lệ (sông Bến Cây Gạo; sân làng Bến Cây Gạo có thêm nhà ống cà phê của thư viện).
  Meowa không dùng được (máy chưa cấu hình `MEOWART_API_KEY`); pixel hoá thẳng ảnh mềm bằng code đã thử, nước và gạch loang lổ, không có gợn, nên bỏ.
- Ảnh AI bắt lưới đều 3 px mỗi ô (mỗi ô lấy màu đa số sau khi ánh xạ Lab về bảng chung), bỏ ô lẻ, lưu `nguon/pixel/o-<hàng>-<cột>.png` (ảnh màu chỉ số); 16 mảnh ghép bằng đường nối ít khác màu nhất trong phần chồng mép (quy hoạch động, tránh 12 ô sát mép mảnh), soi x2 không thấy đường nối.
- AI tô gạch lát và nước mỗi mảnh một tông, gạch loang lổ, mép sông có vệt tím, nên hai thứ này vẽ lại bằng code trên cả ảnh; vùng gạch, nước, đá lát vòng hồ, vòng đài và bóng đổ trên gạch lấy từ ảnh mềm, vật trên đó (đèn, ghế, cây, sen, thuyền) giữ nguyên hình AI.
  - Gạch: xếp so le, viên 10x5 ô cộng mạch 1 ô như gạch ảnh mềm; mặt `#D9774E`, 22% viên sẫm `#C4623D`, 22% viên có vệt sáng `#EE9A6A` ở đầu viên, mạch `#C4623D`; tông trung bình gần màu gạch ảnh mềm (208, 106, 68).
  - Viền gạch dựng 7 ô sát vòng đá hồ và vòng đài như ảnh mềm (viên sẫm, mạch `#A84F33` vuông góc mép đá mỗi 5 ô); bóng đổ (chỗ ảnh mềm tối hơn gạch quanh đó) tối một bậc mỗi tông.
  - Nước: hồ và bồn đài `#21BDFB`, sông `#0EA7EA` (đúng màu ảnh mềm); dải tối 2 ô dưới bờ, đảo, cầu, sàn bến và 1 ô hai bên; vệt sáng `#B2E7F7` 1 ô ở mép dưới; 385 gạch gợn trắng 4-7 ô cách bờ hơn 4 ô.
- Kiểm vị trí (in mỗi lần ghép): so từng khối 128x128 ô với ảnh mềm sau khi làm mờ (so hình khối, không so hoa văn vì AI vẽ lại gạch, đá theo nhịp riêng), khối lệch nhất mỗi mảnh 0,3-1,2 ô.
  Mép hồ ngoài lệch ảnh mềm trung vị 1 ô, p90 2,2 ô; mép trên sông trung vị 1 ô, p90 2 ô; bồn đài p90 3 ô; chỗ lệch hơn 4 ô là sen, thuyền vịt, sàn bến sát bờ, không phải bờ.
- Vẽ lại một mảnh: `python ve_pho_pixel.py vao <thư mục tạm ngoài repo>` ghi ảnh vào, 2 ảnh tham chiếu và lời nhắc; đưa vào GPT Image 2 cỡ 1536x1024, lưu kết quả thành `o-<hàng>-<cột>.png`; `python ve_pho_pixel.py bat <thư mục> <hàng>-<cột>`; rồi `python ve_pho_pixel.py` và `python dung_pho_cau_son.py`.
- Bỏ nét giống Bến Dừa (`tai-lieu/tham-khao/ben-dua/so-sanh-khac-biet.md`): liễu, cây tán tròn có quả, cột đèn xanh rêu chụp lồng, ghế nan kem bị xoá khỏi ảnh; dãy nhà đổi nhịp màu; cây, đèn, ghế mới là vật thư viện.
  - Mảnh xoá: `python ve_pho_pixel.py vao-xoa <thư mục tạm>` ghi 16 ảnh vào (ảnh pixel chưa xoá, x3) và lời nhắc `LOI_NHAC_XOA`; GPT Image 2 vẽ lại mảnh, xoá cây, đèn, ghế, nối nền; `python ve_pho_pixel.py bat-xoa <thư mục>` bắt lưới 3 px vào `nguon/va/`.
  - Khi ghép, chỉ lấy ô của mảnh xoá trong hộp `HOP_XOA` của mảnh và ở chỗ khác ảnh pixel (Lab trung bình 5x5 trên 14), nới 2 ô; mặt nước giữ nguyên; gạch, nước chỗ đó vẽ lại bằng code.
  - Đổi màu bằng code (`DOI_TUONG`, `DOI_MAI`, `XE_DO`): quán gốm và chung cư tường hồng đất, tiệm áo xanh ngọc; mái quán gốm, tiệm thú cưng, showroom thành ngói âm dương nâu có rêu, nhà cửa cuốn ngói xám; dải biển showroom xanh ngọc; 2 Cub đỏ thành vàng.
  - Cây sau dãy nhà (`CAY_NEN`, 12 cây sấu, bàng tầng, bằng lăng của thư viện) vẽ vào nền, chỉ lên ô cỏ liền mép trên map nên nhà, chậu che gốc.
- Một pixel ảnh = một ô map; cảnh dùng lọc nearest và hệ số phóng nguyên của game.
- Nền được cắt thành 8 mảnh tối đa 512x512 ô; ghép chúng phải đúng toàn bộ pixel của ảnh pixel.
- `pho-cau-son/du-lieu.json` là nguồn duy nhất của ảnh, vị trí, vùng tương tác và lớp che; JSON runtime do script dựng ra, không sửa tay.
- Các toạ độ đo trên ảnh xem 1568x896, chuyển sang ô thật bằng `x * 1659/1568`, `y * 948/896`, làm tròn một lần.
- Cách đi đảo tháp, mặt Cầu Son, sàn bến tàu và Cầu Phố theo bản đi thử đã duyệt; chân tháp, hồ, bồn đài, xe khách, ghế, bồn cây, xe đậu, thùng rác, chân đèn và hàng cây mép map có vùng chặn riêng.
- Rào Cầu Phố chặn từ y 828 trong hệ ảnh xem; không được đi tiếp xuống sông qua rào.
- Atlas `vat.png`: 3 lớp che cắt từ ảnh theo đa giác `lopTruoc` (tháp, xe bánh mì, xe khách) và 7 hình thư viện cho 47 vật `vatThuVien` (5 bằng lăng quanh hồ, 2 cây trong bồn, 6 cây mép map, 22 cột đèn, 12 ghế); tất cả vẽ theo y, cây và đèn mờ khi người đứng sau.
  Vật thư viện có `chan` null trong atlas: hộp chặn vẫn là mục `chan` của `du-lieu.json` (đèn, ghế, gốc cây), nên vùng đi được không đổi.
- Lớp nền giữ nguyên nên lớp che không làm thủng nền khi mờ.
- `xem/map-toan-canh.png` là ảnh pixel x1 cộng vật; `map-goc-x2.png` là khung 960x540 ô thật quanh Cầu Son phóng x2 nearest; `map-va-cham.png` là ảnh soi vùng đi, nước, chỗ cấm phao, NPC, cổng và spawn.

### 14.3 Phố Cầu Son: dữ liệu vùng câu và số đo

- `ho`: mặt Hồ Son ngoài vùng quanh đảo; `quanh-dao`: mặt hồ trong 40 ô ảnh xem tính từ đảo tháp hoặc mặt Cầu Son.
- `dai-phun`: bồn nước đài phun; không thả phao vào chân đài ở giữa.
- `song`: sông từ y 791 trong hệ ảnh xem, gần bờ; `song-sau`: từ y 847 và quanh sàn bến tàu, Cầu Phố.
- Đảo, mặt cầu và sàn bến không là nước; script tách các đa giác có lỗ thành mảnh không lỗ, không lấp đảo thành nước.
- `camCau` chặn phao ở chân đài, sen, thuyền vịt, tàu buýt sông trong ảnh.
- Tên loại nước giữ nguyên hợp đồng cá trong `sinh-vat/du-lieu.json`, không chuyển cá hoặc sửa kinh tế.
- Script in số ô đi được, số ô đứng cách nước không quá 30 ô, số vùng đi liền và diện tích 5 loại nước từ mặt nạ hiện tại.
- Build cuối: 658412 ô đi được, 111023 ô đứng cách nước không quá 30 ô, một vùng đi liền; 8 mảnh nền, 50 vật (10 hình), 10 NPC; số đi được y nguyên trước và sau khi thay cây, đèn, ghế.
- Ảnh pixel 66 màu bảng chung, alpha 255; atlas alpha chỉ 0 hoặc 255.
- Không dùng lại số sức chứa hoặc kết quả kiểm tra của bản phố 1792x1024 đã bỏ.

### 14.4 Phố Cầu Son: hợp đồng dữ liệu cho game

- Các URL runtime giữ nguyên: `map/pho-cau-son/pho-cau-son.json`, `vat.json`, `vat.png`, `nen/`; không cần nhánh loader riêng.
- JSON runtime có `phienBan: "pho-duyet-1659-948"` để phân biệt bản lưu toạ độ phố cũ với bản mới.
- Spawn trong hệ ảnh xem (805,537), hướng trái; game phải chuyển bản lưu phố cũ về spawn khi đổi phiên bản, giữ tiến trình người chơi.
- Cổng `trai`: vùng [4,251,32,46], chữ "Xe buýt", đích `ben-ong-ba/phai`, spawn (83,276) hướng phải.
- Cổng `phai`: vùng [1535,472,29,60], chữ "Xe khách", đích `doi-thong-thac-bac/phai`, spawn (1482,502) hướng trái.
- Mọi vị trí trong hai dòng cổng trên là hệ ảnh xem, JSON runtime đã chuyển sang ô thật.
- NPC giữ 9 id và việc cũ, chuyển tới đúng chỗ trên ảnh mới; tên, trang phục, lời thoại, cửa hàng vẫn lấy từ `npc/du-lieu.json`.
- Chú Bảy (248,281), anh Tuấn (465,281), cô Mai (630,281), bé Na (764,282), chị Hai (1380,288) đứng trước cửa hàng; cô Ba (953,608) đứng cạnh xe bánh mì; bà Sáu (848,749) thu mua cá trên bờ sông; ông Tư (305,367) ở lối dạo; bác tài (1498,646) ở cạnh xe khách.
- Ảnh mới không có quầy cá cũ nên không đặt lại sprite quầy; tương tác thu mua của bà Sáu vẫn là cửa hàng thật của NPC.
- Thuyền vịt, tàu buýt sông, đài phun giữ nguyên hình trong ảnh được duyệt; `conVat` rỗng để tránh chồng hai bản hình hoặc trả lại phong cảnh cũ.

### 14.5 Phố Cầu Son: kiểm tra tích hợp và giới hạn

- Đợt cutover phân công main chạy build cuối và smoke browser chung, không chạy build hoặc browser song song giữa các worker.
- Khi kiểm tra, đi từ spawn ra phố cửa hàng, vòng hồ, qua Cầu Son lên đảo, tới đài, bến tàu, Cầu Phố và hai cổng; ghế, bồn cây, xe khách, chân tháp, mặt nước và rào phải chặn đúng hình.
- Thử cả 5 loại nước; phao không vào sen, thuyền, chân đài, đảo hoặc mặt cầu; thử lời thoại và cửa hàng của cả 9 NPC.
- Bảng bản đồ, overview/minimap và camera phải đọc kích thước/ảnh mới; thử desktop 1920x970 DPR 1.25 và điện thoại ngang 844x390 DPR 3, không dải đen.
- Vật còn bake trong nền (thùng rác, chậu hoa, xe máy, mái chờ, cây sau dãy nhà) thấp hoặc không có chỗ đứng phía sau nên không có lớp Y riêng.
- Đã rà (đợt KT, 1536x776 DPR 1,25 và 844x390 DPR 3): 9 NPC bấm được và nói chuyện, mở cửa hàng; hai cổng hai chiều (Bến Cây Gạo tới (88, 292), Đồi Thông tới (1568, 531)); lên đảo qua Cầu Son, ra bến tàu (446, 868) và Cầu Phố tới rào (1196, 861), không qua rào; chân tháp, giữa đài, xe khách không đi vào được; 5 loại nước ra đúng nhóm cá; 31 lớp che mờ khi đứng sau; nền ghép lại trùng ảnh nguồn, alpha 255; bản đồ nhỏ vẽ từ nền mới.
- Thuyền vịt và tàu trong ảnh là tĩnh, không còn lịch tàu 10 phút của bản phố cũ; chưa có hiệu ứng bay của bồ câu, cây đung đưa hoặc sự kiện thi câu.
- Đã rà sau đợt bỏ nét Bến Dừa (`?map=pho-cau-son&mang=0`, 1536x776 DPR 1,25 và 844x390 DPR 3): cây bằng lăng, cột đèn mờ còn 0,5 khi đứng sau, NPC cô Út có mặt, không lỗi JS.

### 14.6 Phố Cầu Son: chỗ còn yếu

- AI vẽ theo độ chi tiết của ảnh mềm (mỗi điểm vẽ khoảng 1,4 ô) nên nét mảnh dày 1 hoặc 2 ô không đều; mặt nhựa bãi xe, hàng hoá trong tiệm, thân xe khách nhìn gần hơi lấm tấm; đá lát, cỏ, ngói, mặt nhựa vẫn là hình AI, không vẽ lại bằng code như gạch và nước.
- Đa giác nước của `du-lieu.json` (elip đo tay trên ảnh xem) lệch mép nước của chính ảnh duyệt khoảng p90 8 ô ở bờ hồ; ảnh pixel lệch đa giác ngang ảnh mềm, chưa sửa vì không đổi bố cục.
- Mảnh xoá do AI nối nền: nhìn gần vài chỗ đá lát vòng hồ, cỏ dưới chỗ liễu cũ lệch nhịp viên đá một chút; xe khách có vài chấm xanh đỏ AI để lại ở thân dưới.
- Gợn nước là gạch trắng tĩnh vẽ vào nền, chưa có gợn động như Bến Cây Gạo.

### 14.7 Phố Cầu Son: bản mềm thử (`nen-mem/`)

- Đây là bản thử chưa chốt: nền dùng thẳng ảnh mềm đã duyệt `nguon/pho-cau-son-duyet.webp` thay cho nền pixel, để người dùng so hai kiểu.
- `pho-cau-son/nen-mem/` do `cong-cu/dung_pho_mem.py` dựng, không sửa tay; lệnh: `python map/cong-cu/dung_pho_mem.py` (khoảng 3 phút).
- Ảnh mềm phóng x2 bằng Lanczos (2 px ảnh mỗi ô), cắt 8 mảnh `nen-<cột>-<hàng>.webp` tối đa 1024x1024 px (512x512 ô), webp không mất; script tự kiểm mảnh ghép lại đúng từng px ảnh x2.
- Ở bản mềm, các vật pixel `vat` của `pho-cau-son.json` bị ẩn vì ảnh mềm đã có cây, đèn, xe của riêng nó (liễu thay bằng lăng, đèn xanh thay đèn son).
- Lớp che cắt từ chính ảnh mềm x2 vào atlas `che.webp` (RGBA, cách nhau 2 px trong suốt): tháp, xe bánh mì, xe khách, 22 cột đèn, 7 liễu, 6 cây tán tròn, nhà chờ xe buýt, mái che bãi xe, nhà bến tàu, cặp xe máy trong bãi.
- Mỗi vật tách bằng GrabCut trong hộp tay, gieo thêm hộp chắc chắn (thân cây, cột đèn, bánh xe) và hộp nền; cây bỏ mảng cỏ trơn và khe nền ở dải dưới tán; điểm hai vật cùng nhận thuộc vật có neo lớn hơn.
- Mép mặt nạ mềm vào trong 1-2 px, không lấn ra nền nên không có quầng màu đất.
- `mem.json`: `{"tiLe": 2, "nen": [{file, x, y, w, h}], "che": [{id, file, khung, x, y, w, h, neo, mo}]}`; `x, y, w, h, neo` tính bằng ô, `khung` là px trong atlas, đường dẫn tính từ `nen-mem/`; người có chân y nhỏ hơn `neo` đứng sau vật.
- Script ghi đè tại chỗ qua file tạm, `mem.json` thay cuối cùng, nên game đang chạy không gặp thư mục rỗng.
- Ảnh soi `<TEMP>/xomcau-mem/che-pho.png`: ảnh mềm x1, mỗi lớp che tô màu nửa trong, vạch neo đỏ; ảnh này để ngoài repo.
- Chỗ còn yếu: chân vài liễu (`cay-liu-4`, `cay-liu-5`, `cay-liu-trai-2`) còn dính ít cỏ hoặc gạch tối giữa các cành sát gốc; ghế, thùng rác, chậu hoa, rào sông, cột Cầu Phố, xe máy và ô tô phố trên không có lớp che vì thấp hoặc không có chỗ đứng phía sau.


## 15. Đồi Thông Thác Bạc

### 15.1 Bố cục và cách vẽ

- Map dọc 1280x1536 ô theo `phac-thao/doi-thong-thac-bac.json`; script `cong-cu/dung_doi_thong.py`, chạy sau `thu_vien.py`: `python dung_doi_thong.py [thư mục ngoài repo]` (khoảng 20 giây).
- Mép trên: vách đá hai tầng chặn mép, rừng thông trên đỉnh đồi và trên gờ giữa vách; Thác Bạc đổ hai bậc xuống vực xanh ngọc, bờ đá phẳng lát quanh vực, khung check-in trái tim ở mép đông bờ vực.
- Phải trên: nhà kính, nhà gỗ Cô Hoa, vườn dâu 4 luống rào gỗ kín 4 mặt (cổng ở góc trái mặt trước), bồn hoa cẩm tú cầu, dã quỳ trước vườn; trạm xe khách ở cổng phải (biển xe, xe khách đậu dưới đường, nửa ngoài mép map).
- Giữa: suối đá rộng 84 ô từ vực xuống hồ, 5 phiến đá kê qua suối, cầu treo nối đường chính sang khu cắm trại; đường đất đỏ bazan: lối chính từ trạm xe khách tới cầu treo, nhánh lên vực, sang trạm kiểm lâm, xuống hồ.
- Trái: trạm kiểm lâm, trạm cắm trại, sân đất cắm trại có 3 lều, bếp lửa trại (lửa, khói), ghế quanh lửa, cột đèn lồng.
- Phải giữa: bãi ngựa rào gỗ kín (cổng ở rào trái nhìn ra đường xuống hồ), 2 ngựa, máng nước, cuộn rơm.
- Dưới: hồ thông tới mép dưới map, lau sậy ven bờ, lá sen, cầu gỗ chữ T có cọc và đèn lồng, bè cá có chòi và 2 lồng lưới, thuyền gỗ neo cạnh cầu gỗ; rừng thông hai mép trái phải từ chân vách tới bờ hồ.
- Khung mẫu 960x540 góc (150, 50) (`KHUNG_MAU`, ảnh `xem/map-goc-x2.png`): thác, vực, bờ đá, đá kê, rừng thông hai bên, khung check-in, nhà kính, nhà Cô Hoa, vườn dâu; lệch khỏi khung `man` (160, 170) của phác thảo để thấy trọn thác.
- Vách đá: khối đá lớn cỡ 100x56 ô không đều (Voronoi dẹt theo hướng lớp đá xiên), mỗi khối một bộ ba tông xám hoặc xám ấm, mép trên và trái sáng, mặt chéo dưới phải tối, ranh khối nâu than; trong khối có khe nứt mảnh thưa và lớp đá xiên đứt quãng, khe nứt rủ xuống, rêu và túm cỏ bám theo mảng trên mặt khối.
  Mép cỏ đỉnh vách và gờ cỏ giữa (12-18 ô) có viền tối, dây leo rủ; đá cạnh thác ướt sẫm; chân vách có rêu, bóng 4 ô và đá lở (cụm hòn đá vẽ nền, thêm đá rêu, đá chồng ở vài chỗ).
- Thác Bạc: rộng 124 ô ở đỉnh vách, xoè 12 ô mỗi bên tới chân, mép lượn ±3 ô; dải tông dọc rộng 1-5 ô (trắng lụa, xanh nhạt, xanh ngọc nhạt, xanh), mỗi cột một hai vệt dài ngắn khác nhau trôi xuống 4 ô mỗi khung; môi nước sáng ở đỉnh vách, dải bọt dày mỏng không đều ở gờ giữa.
  Vật động (vẽ code theo hình vùng thác): `thac-bac` 151x196 (4 khung, 8 khung/giây, khung 0 vẽ cả vào nền), `bot-thac` 182x36 (3 khung: dải bọt trắng dày sát chân thác, vệt bọt loang, hạt nước bắn), `suong-thac` 310x126 (4 khung: 30 đám sương bốc lên, dạt ra hai bên chân thác).
- Vực: elip 380x170 ô, vùng sâu và lõi sâu lệch về chân thác, ven bờ sáng, gạch gợn trắng ngắn; bờ đá phẳng quanh vực là phiến đá Voronoi 4 tông, khe xám có rêu; mép nước phía bắc có mặt đứng đá 5 ô.
- Suối: giữa dòng sẫm, gợn trắng, 4 bậc thác nhỏ, đá cuội bờ suối nằm nửa trên bờ nửa dưới nước; 5 phiến đá kê dán phẳng chồng mép nhau hơn 10 ô.
  Mặt đá là nhãn đi được, cộng khe giữa hai phiến kề (đóng hình 11x11) và nới 4 ô trên dưới, để dải đá đủ dày cho hộp chân ±6 x ±3 ô của game: bản đầu 4 phiến rời có khe nên hộp chân không qua được, game dẫn đi vòng qua cầu treo.
- Cầu treo (vẽ code): mặt cầu ván 210x28 ô đi được, bóng cầu trên nước, dây lan can sau võng 6 ô, cột gỗ, mố đá; lan can trước là vật `lan-can-cau-treo` 220x25 neo ở hàng ngay dưới mặt cầu, nên người đứng trên cầu vẽ trước lan can.
- Cầu gỗ chữ T và bè cá (vẽ code): ván theo hướng đi, mép trước sẫm, bóng ván trên nước, cọc gỗ mỗi 26 ô; bè có 2 lồng lưới (nước, lưới ô 6) và phao thùng xanh.
- Đường đất đỏ bazan: đỏ gạch hai tông, sỏi trắng xám, hạt đất sẫm, viền sẫm sát cỏ (dùng lại 4 màu gạch, mục 8); sân cắm trại, bãi ngựa là đất cam như lối làng.
  Đường vẽ theo đường gấp khúc làm cong mềm (Chaikin 4 lượt, `lam_muot`); lối chính rộng 92 ô, nhánh phụ hẹp hơn: qua cầu treo sang khu cắm trại 80, lên vực 64, từ khu cắm trại lên trạm kiểm lâm 64, xuống hồ 76, vào vườn Cô Hoa 60, hai lối ra đá kê 54.
- Vườn dâu: 4 luống đất đỏ đắp cao, hàng cây dâu có quả, hoa; bồn hoa có bờ đá viên.
- Vật riêng: nhà gỗ Cô Hoa 192x121 (mái ván gỗ), nhà kính 132x82 (nhìn thẳng như các nhà khác), trạm cắm trại 145x86, chòi bè 67x52 từ `nha-doi-thong-2.webp`; trạm kiểm lâm 146x82 từ `nha-doi-thong.webp`; khung check-in 78x85 từ `khung-checkin.webp` (neo ở mép sau sàn gỗ, cách đỉnh 64 ô: người đứng trên sàn vẽ trước vòng tim).
- Rào gỗ quanh vườn và bãi ngựa: `rao-go` (dài 111 ô, hai đoạn cách 100 ô thì chung cột) ở mặt sau và mặt trước, `rao-go-doc` (nhịp 40 ô) hai bên ở cột góc, cổng là chỗ bỏ một đoạn rào trước (vườn) hoặc thay một nhịp rào dọc bằng `coc-rao-go` (bãi ngựa).
- Con vật (`conVat`): 2 ngựa trong bãi, sóc dưới rừng thông chân vách phải, 2 bướm vàng (bồn hoa, ven đường lên vực), 2 bướm xanh (cẩm tú cầu quanh khung check-in, cạnh khu cắm trại), 3 chuồn chuồn (vực, suối, hồ); khói lửa trại là vật động đặt trên bếp lửa.

### 15.2 Hợp đồng dữ liệu cho game

- Dữ liệu `map/doi-thong-thac-bac/doi-thong-thac-bac.json` (định dạng mục 6, không có `camCau`), atlas `vat.json` và `vat.png` cùng thư mục (55 vật: 10 vật riêng, 45 vật thư viện), nền 9 mảnh `nen/nen-<cột>-<hàng>.png`; spawn (1180, 690) hướng trái.
- Đã ghép vào game (`game/README.md` mục "Đồi Thông Thác Bạc trong game"): `DUONG.maps`, thẻ Bản đồ, cá theo 4 loại nước, 6 NPC, sự kiện Cá hồi vượt thác, vật động; đã thử xe khách hai chiều, đi nhanh, câu ở cả 4 loại nước, đi và câu trên đá kê, cầu treo.
- Loại nước (`nuoc[].loai`, khớp trường `nuoc` của sinh vật trong `sinh-vat/du-lieu.json`, hàm `vung_nuoc`):
  - `vuc-thac`: mặt nước vực dưới chân thác (Cá Hồi Vân, Cá Tầm, Thần Thác Bạc chỉ khi có sự kiện cá hồi vượt thác; cùng Cá Bống Suối, Cá Mương, Bình Nước Quân Dụng Móp để vực có cá Thường và rác).
  - `suoi`: suối đá từ vực xuống hồ, 3 đa giác vì đá kê và cầu treo cắt dòng (Cá Bống Suối, Cua Đá, Cá Mương, Bình Nước Quân Dụng Móp).
  - `ho-thong`: hồ thông, trừ quanh bè (Cá Trắm Đen, Cá Chình Hoa, Cá Mương, Dép Tông Lạc Trại).
  - `be-ca`: nước hồ cách sàn bè cá không quá 40 ô, gồm 2 lồng lưới (Cá Tầm, Cá Trắm Đen, Cá Chình Hoa, Cá Mương, Dép Tông Lạc Trại).
- Thác và vách không phải nước câu, không đi được; vùng đi được bắt đầu dưới chân vách 2 ô; đá kê, cầu treo, cầu gỗ chữ T, sàn bè đi được.
- NPC (`npc[].id`, việc): `chi-thao` (812, 340) `chup-anh`, `bac-lam` (240, 520) `doi-rac`, `co-hoa` (915, 600) `ban-moi-dau`, `anh-kiet` (130, 825) `ban-do-cam-trai`, `chu-ba` (1030, 978) `cho-thue-ngua`, `bac-tai-xe-khach-doi` (1180, 612) `dung-cho-xe`; cả 6 đã có trong `npc/du-lieu.json`.
  Bác tài đứng cách vùng cổng xe khách (x từ 1236) đủ xa để chỗ người chơi đứng chéo trước mặt bác (28 ô sang phải, `game/choi.js` `diToiNpc`) không rơi vào cổng; bác thu mua cá nên phím H ở đồi đi tới bác.
- Cổng: `phai` (vùng [1236, 600, 44, 100], chữ "Xe khách") sang `pho-cau-son` cổng `phai`, xuất hiện ở (1180, 660) hướng trái; cổng phải của Phố Cầu Son trỏ `doi-thong-thac-bac` cổng `phai` (JSON và `dung_pho_cau_son.py`).
- Vật động nhiều khung (`thac-bac`, `bot-thac`, `suong-thac`, `lua-trai`, `khoi-lua-trai`, `ngua`, `soc`, `buom-vang`, `buom-xanh`) dùng `fps` như vật động sẵn có, không cần trường mới.

### 15.3 Số đo sức chứa (in ra mỗi lần dựng)

- Đặt 212 vật: cây 51, nhà và xe 6, rào 23, đồ nhỏ, đá, hoa 103, gợn nước động 29; 13 hình phẳng dán nền (5 đá kê, 7 lá sen, khung 0 của thác); nền 61 màu (đủ trong bảng).
- Bờ câu (ô đứng được cách nước không quá 12 ô) 60747 ô: bờ vực 8300, bờ suối và đá kê 19615, cầu treo 2456, bờ hồ 14075, cầu gỗ chữ T 9247, bè cá 7054.
- Chỗ đứng câu cách nhau 46 ô: 107 (bờ vực 16, suối và đá kê 33, cầu treo 4, bờ hồ 27, cầu gỗ chữ T 16, bè cá 11), đủ cho 20-30 người; ô câu được (cách nước không quá 30 ô) 134571.
- Lối hẹp nhất (đường tròn lớn nhất đặt được, sau khi trừ hộp chặn vật và chỗ NPC): đường chính từ cổng xe khách tới cầu treo 95 ô (ở khe cổng phải cao 100 ô), đường xuống hồ 104 ô, đường lên vực 106 ô; cầu treo rộng 28 ô và dải đá kê (lối phụ sang khu cắm trại) đều đi qua được trong game.
- Ô đứng được 923934; vùng đi được là một vùng liền (còn 2 túi 22 ô và 1 ô kẹt sau đá chân vách, không ảnh hưởng).

### 15.4 Chỗ còn yếu

- Vách đá đã thành khối lớn không đều nhưng ranh khối vẫn là nét Voronoi thẳng, nhìn gần hơi giống đá lát lớn; gờ giữa vẫn là dải cỏ liền.
- Thác rộng, vệt nước dọc vẫn khá đều về hướng; sương là đám chấm trắng nhỏ (alpha cứng), không mờ dần; vực có vòng sâu nông rõ vì 3 tông xanh ngọc không chuyển dần (không dither).
- Sân đất cắm trại rộng và trống; lau sậy chỉ một kiểu (`co-lau` của Bến Cây Gạo).
- Xe khách vẽ nhìn ngang (vật thư viện của Phố Cầu Son) và đậu nửa ngoài mép map; nhà kính AI vẽ cửa mở hơi phối cảnh bên trong.
- Khói lửa trại là chuỗi đám tròn như khói bếp Bến Cây Gạo; bướm 9x7 rất nhỏ.
- Cá hồi nhảy trên thác là ảnh cá trong cảnh mềm do `game/su-kien.js` dựng (`caNhay` của sự kiện), không có khung vẽ pixel riêng trong `vat.json`.

## 16. Nhà riêng

Thiết kế ở `tai-lieu/thiet-ke/thiet-ke-game.md` mục 7; nội thất ở `vat-pham/README.md` mục Nội thất.

### 16.1 Ba map nhà

- `cong-cu/dung_nha.py` dựng cả 3 nhà (vài giây): mỗi nhà một phòng nhìn chéo từ trên xuống, tường sau thấy mặt trước, gờ đầu tường hai bên và tường trước, cửa ra ở giữa tường trước có hai má cửa, ngạch gỗ và một dải sân ngoài cửa.
- Nền vẽ thẳng trên lưới bằng code, màu trong bảng chung; cửa sổ, cầu thang là ảnh GPT Image 2 `cong-cu/nguon/nha-cua-so.webp` (tham chiếu Bến Cây Gạo và vật thư viện) bắt lưới đều rồi dán vào nền.
- Vệt nắng qua mỗi cửa sổ là hình bình hành sáng một bậc trên sàn; chân tường và hai bên sàn tối một bậc.

| Nhà | Cỡ (ô) | Tường sau | Sàn | Cửa sổ |
| --- | --- | --- | --- | --- |
| `nha-cap-1` nhà lá | 480x320 | phên tre đan, cột tre, xà gỗ, rèm lá mái, cao 96 | ván gỗ so le có vân, đinh | 2 cửa song tre nhìn ra vườn chuối |
| `nha-cap-2` nhà gạch | 640x400 | vôi vàng, phào kem, chân tường sơn đậm nẹp gỗ, cao 104 | gạch bông 28 ô xen kẽ viên hoa đỏ gạch và viên trơn kem | 2 cửa chớp xanh mở, chấn song |
| `nha-cap-3` nhà lầu | 800x480 | sơn kem sọc nhạt, ốp gỗ pa-nô, cao 120 | gỗ ghép ô cờ 18 ô | 2 cửa vòm kính rèm trắng; cầu thang gỗ góc phải (cấm đặt, không đi) |

### 16.2 Định dạng

- `nha-cap-<n>.json` theo mục 6: `vat`, `nuoc`, `npc`, `conVat` rỗng; `vat.json` là `{}` (nội thất do game đặt từ `vat-pham/du-lieu.json` khoá `noiThat`).
- Vùng đi được: sàn cách gờ bên 8 ô, cách chân tường 2 ô, cộng lối cửa tới mép dưới; spawn ngay trong cửa, hướng `len`.
- Cổng `cua` ở lối cửa, `den: {map: "ben-ong-ba", cong: "xom-nha"}`, chữ "Bến Cây Gạo".
- Khoá thêm `nha`: `cap`; `san` `[x, y, w, h]` vùng sàn đặt đồ; `tuongTreo` các vùng tường sau treo được đồ nhóm `tranh` (trừ cửa sổ, cầu thang); `camDat` vùng cấm đặt đồ (trước cửa ra, cầu thang).
- Map có khoá `nha` không theo luật phóng ở mục 1: game chọn s lớn nhất cho cả nhà nằm trọn trong màn, camera đứng yên, ngoài nhà là nền nâu than `#362824` (`game/README.md` mục 3, Camera).
- Ảnh duyệt mỗi nhà: `xem/map-toan-canh.png` (x1), `xem/map-va-cham.png` (vàng đi được, xanh sàn, xanh lá vùng treo, đỏ cấm đặt, tím cổng, chấm đỏ spawn), `xem/nha-mau-x2.png` (bày thử nội thất theo bảng `BAY` của script và người làm thước 57 ô, x2).

### 16.3 Cổng Xóm Nhà ở Bến Cây Gạo

- Vật thư viện `cong-xom-nha` đặt ở mép lũy tre trên, giữa đống rơm và cây mít (neo (556, 143), `CONG_NHA` của `dung_map.py`); lối đất 60 ô từ lối chính lên cổng và qua cổng vào lũy tre; bỏ bụi tre hàng trên trong 100 ô quanh cổng.
- Lối giữa hai cột cổng đi được thêm 40 ô lên trên mép vùng đi được (y 141) để chạm cổng; lối chính vẫn rộng 90 ô, bờ câu không đổi.
- Cổng `xom-nha`: vùng [530, 103, 52, 26], `den: {map: "nha", cong: "cua"}` (game chọn `nha-cap-<cấp>` của người chơi), chữ "Xóm Nhà", xuất hiện ở (556, 179) hướng `xuong`; `bang` [532, 89, 50, 10] là mặt bảng trống của vật để game viết chữ nhãn lên (chữ vector, không vẽ vào ảnh).

### 16.4 Chỗ còn yếu

- Tường hai bên chỉ là gờ phẳng, không thấy mặt trong; người đứng sát gờ bên thì nửa thân chồng lên gờ.
- Gỗ ghép nhà lầu và gạch bông vẫn khá dày hoa văn khi phòng trống; cầu thang nhà lầu chỉ là cảnh, chưa lên lầu được.
- Cửa sổ chưa có hoạt ảnh (lá rung, mây trôi); vệt nắng cố định một hướng.

## 17. Bãi Biển mềm nét (`bai-bien/`, `thu-vien-mem/`)

Map đầu tiên theo kiểu vẽ mới của `AGENTS.md` (mục 3, 7: mềm nét k=2, vật chính diện, không yếu tố quốc gia, đường chính từ 150 ô thành vòng, mảnh 512 px nạp theo camera), cách dựng theo `tai-lieu/tham-khao/map-ve-mem/bao-cao.md` mục 5; `map-toan-canh.png` và `thu-vien-mem/xem/thu-vien-mem.png` là ảnh chuẩn map, vật map (`AGENTS.md` mục 2).
Khung thử 960x540 ô được người dùng duyệt (êm, đẹp, gần đạt) ngày 2026-10-06 rồi dựng cả map; bản khung thử đã bỏ (còn trong git, commit `e1e8b1b`).
Người dùng chốt thêm: vật vẽ chung chung, không mang nét Việt Nam hay quốc gia nào (lời nhắc cố định có "Generic, no specific country or culture"); map rộng khoảng 2400x1400 ô, đường chính 150 ô cong mềm thành vòng cho xe, vật gom cụm, thoáng.

### 17.1 Cách dựng

```sh
python map/cong-cu/thu_vien_mem.py    # thư viện vật mềm (khoảng 20 giây)
python map/cong-cu/dung_bai_bien.py   # nền, nước động, JSON map (khoảng 6 phút, cần khoảng 4 GB RAM)
```

- Bố cục giữ tinh thần phác thảo `phac-thao/bai-bien.json` nhưng nới rộng: đất trái (rừng mép trái trộn phi lao, bàng biển, dừa; dải cây mép trên, dưới), đường vòng 150 ô cong mềm (Catmull-Rom) quanh sân cỏ trống, xóm hai nhà và trạm đổi rác, quán hải sản; quảng trường tròn bán kính 175 ô ở mép đông vòng, đường nhánh 150 ô ra kè; bãi cát rộng khoảng 350 ô; biển phải.
- Kè đá 140 ô từ bãi cát (x 1220) ra sân hải đăng bo góc (x 1850-2200); ghềnh đá phía bắc gốc kè có rạn san hô, bến gỗ phía nam có đường nhánh 150 ô; cổng Cầu Phố ở mép trên (x 280-420) sang Phố Cầu Son (chưa có cổng chiều về, chưa mở trong game thật).
- `bai-bien/du-lieu.json` là nguồn duy nhất: đa giác bờ (`bo`), cỏ (`co`), rừng (`cay`), đường (`duong`: điểm, rộng, `vong` là vòng kín), `quangTruong`, nước sâu (`sau`), khối có mặt đứng (`khoi`: kè, ghềnh, bến: hình, cao mặt đứng, dốc gốc, đoạn cát phủ gốc, phần đi được), loại nước theo vùng (`nuocVung`, còn lại `nuocMacDinh`), rạn san hô, cổng, vật riêng, vật đặt tay (`vat`), vật rải (`rai`: Poisson trong vùng, cách đường 30 ô, cách vật đặt tay 50 ô), số decal; vùng đi được, nước, mảnh nền đều sinh từ đây nên hình và va chạm luôn khớp.
- Script báo vật nào có hộp chặn nằm trên đường (`! ... chặn đường`).
- Độ phân giải k=2 (2 px ảnh mỗi ô): nền 4800x2800 px, cắt 60 mảnh 512 px (256 ô), webp chất lượng 92; ở s=2 (máy tính 1080p, laptop 125%) mỗi px ảnh trùng một px thiết bị, điện thoại 844x390 DPR 3 phóng 1,32 lần.
- Vân lặp: 10 ảnh GPT Image 2 (`nguon/van-*.webp`: cát khô, cát ướt, cỏ, đá lát mặt kè, đá hộc mặt đứng, mặt ghềnh, đá cuội đường, ván gỗ, nước nông, nước sâu; lời nhắc ở `nguon/loi-nhac-dot-*.json`), lấy phần giữa (ảnh GPT hay loang mép), kéo trung bình Lab về màu đích (`VAN` đầu script); vân ngẫu nhiên làm liền mép bằng trộn với chính nó dời nửa cạnh từng trục, vân có khối (đá, gỗ, đường) ghép bằng đường cắt chi phí nhỏ nhất (image quilting) nên không có bóng ma; cộng biến đổi tần số thấp 4-6%.
- Mép: mặt nạ từ đa giác, khoảng cách có dấu cộng nhiễu rồi cắt ngưỡng hẹp (khử răng cưa 1-2 px): bờ cát, mép cỏ có viền sẫm và bóng mảnh, nền rừng sẫm, đường có viền sẫm và bóng mảnh, quảng trường có hai vòng đá sẫm; dải cát ướt có vệt nước lên cao nhất; nước nông sang sâu theo khoảng cách bờ và vùng `sau` (làm mềm 70 ô), cát đáy sát bờ, dải nước sáng và viền bọt mảnh tĩnh.
- Khối (`khoi`): mặt trên (vân `tren`), mặt đứng phía nam (vân `mat`, tối dần xuống chân, rêu; bến gỗ có cột cọc sáng), viền nâu `#3F2E2B`, nét gờ, bóng khối đổ xuống phải dưới; gốc khối trên bãi dốc dần từ 0 và vùi trong cát (cát phủ mép gợn, có bóng mảnh, đi được) nên không thành mảng chữ nhật gắt.
- Decal: tờ 16 món (`decal-bai-bien.webp`) và tờ 12 món rạn san hô (`decal-ran-san-ho.webp`) cắt theo lưới; rải Poisson trên cát khô, cát ướt, cỏ, rêu trên mặt đá; san hô nhuộm nửa màu nước, nhoè 0,6 px, trong 60% để trông chìm; dấu chân vẽ code.
- Bóng vật bake vào nền, đổ gần thẳng xuống dưới: cây chiếu bóng hình (lệch phải 0,3 phần, chiếu ở lưới mịn 4 lần), nhà, quầy, ghế vẽ chính diện có dải bóng bo góc ngay dưới chân (`duoi`), vật nổi và vật thấp tự nhiên bóng elip; gộp lấy lớn nhất (không chồng đen), nhân màu ấm; vật trên sân in bóng lên mặt đá.
- Nước tính cả ô dưới mặt đứng của khối, nên đứng mép kè, sân, bến vẫn trong 30 ô câu được.
- Ra: `bai-bien.json` (định dạng mục 6, thêm `mem: {k}`, `nuocMem`, `taiNguyen.baoTruoc`), `vat.json` (vật thư viện trỏ `../thu-vien-mem/vat-mem.webp`), `vat-rieng.webp` (hải đăng, quán hải sản), `nen/`, `nuoc/`, `xem/map-toan-canh.png` (1 px mỗi ô); ảnh soi ngoài repo `<TEMP>/xomcau-bien/va-cham.png` (xanh lá đi được, viền nước màu theo loại, khung tím cổng), `nen-k2.png`.

### 17.2 Thư viện vật mềm (`thu-vien-mem/`)

- Mỗi vật một ảnh GPT Image 2 riêng, sinh to (1024-1536 px), tham chiếu ảnh nền gốc, Luffy mềm và ảnh khung thử đã duyệt, khối lời nhắc cố định (viền nâu đậm đều, 2-3 tông, sáng trên trái, góc nhìn cao 3/4, không bóng, không nền đất, nền phẳng, "Generic, no specific country or culture"); lời nhắc lưu ở `nguon/loi-nhac-dot-*.json`.
- Vật nhân tạo (nhà, cổng, quán, quầy, chòi, ghế, bàn, biển báo, giàn, xe đẩy, thùng) vẽ chính diện theo người dùng chốt: khối lời nhắc thêm nguyên văn "front-facing orthographic top-down 3/4 view like classic 2D Pokemon / RPG Maker towns: facade faces the camera straight on, all horizontal edges perfectly horizontal, vertical edges perfectly vertical, roof seen from slightly above, NO isometric, NO diagonal angle, NO perspective" (`nguon/loi-nhac-dot-6.json`); cây, đá, bụi, đụn cát, tetrapod, thuyền, phao giữ như cũ.
- Hậu kỳ chung (`thu_vien_mem.py`, `mem_chung.py`): tách nền theo khoảng cách màu tới nền đo ở mép ảnh và gỡ màu nền khỏi điểm mép (ảnh đã trong suốt thì giữ alpha), bỏ cụm rời dưới 2% cụm lớn nhất và điểm mờ không sát vật, cắt sát; thu nhỏ trên ảnh nhân alpha: lọc diện tích về 2 lần cỡ đích rồi Lanczos về cỡ đích, làm nét nhẹ chỉ phần màu trong vật; dọn alpha (vụn dưới 6% bỏ, mép 1 px giữ), kéo nét mép về màu viền chung, điểm rất tối về nâu than; đệm 2 px trong suốt trong atlas.
- Viền hải đăng răng cưa ở khung thử: ảnh GPT vẽ viền bậc thang 2-3 px (kiểu pixel phóng to) mà hải đăng chỉ thu 0,44 lần nên bậc còn thấy, cộng bước làm nét cũ làm nét cả kênh alpha (mép cứng lại); đã sinh lại hải đăng to kín khung (thu 0,27), bỏ làm nét alpha, thu nhỏ hai bước như trên.
- Kiểm tự động mỗi lần dựng (in ra từng vật): tỉ lệ thu (`thu`, trên 0,35 thì cảnh báo sinh lại to hơn), số cụm đặc (phải 1), điểm vụn mờ lẻ (phải 0), quầng màu nền ở mép (dưới 0,08), độ mềm mép (điểm alpha lưng chừng trên mỗi điểm biên, dưới 0,4 là răng cưa; cạnh ngang, dọc thẳng của vật chính diện tự nhiên có ít điểm lưng chừng).
- `du-lieu.json`: `cao` hoặc `rong` (ô), `chan` (hộp hoặc mảng hộp chặn, ô tính từ neo), `mo`, `neoDay`, `noi` (nổi: bập bềnh, có vòng gợn), `bong`; neo x là giữa phần đặc ở 6% đáy hình.
- `vat.json` theo mục 6 thêm `k: 2`; `neo`, `chan` tính bằng ô; game co sprite 1/k, lọc tuyến tính.
- 32 vật chung: dừa, phi lao, bàng biển, thuyền chèo, thuyền buồm, phao nổi, thuyền úp, giàn phơi lưới, chòi lá, ghế bố, rổ cá, phao cứu sinh, ghềnh nhỏ, hai nhà bãi biển, trạm đổi rác, chòi cứu hộ, quầy mồi, cổng Cầu Phố, bụi muống biển, dứa dại, tetrapod, ghế đá, cột đèn, biển báo, xe đẩy, đụn cát, cụm đá lớn, chòi nghỉ, thùng gỗ, hộp đồ câu, cọc buộc thuyền; vật riêng của Bãi Biển: hải đăng 84x198 ô, quán hải sản 162x118 ô. Ghe mắt thuyền và thúng chai của khung thử đã thay bằng thuyền chung.
- Tờ duyệt `thu-vien-mem/xem/thu-vien-mem.png`: mọi vật trên cát cạnh Luffy 57 ô, chữ thập đỏ là neo.

### 17.3 Trong game

- `?mem=1&map=bai-bien` (`game/README.md` mục 1); chưa có cá biển nên mượn cá sông của Phố Cầu Son; cổng Cầu Phố sang Phố mềm.
- Mảnh nền (512 px) và mảnh bọt (256 px) nạp dần theo camera như map cũ (`canh.js` `manhNap`, `capNhatManh`, `taiNguyen.baoTruoc` 128 ô), ra khỏi vùng 3 giây thì bỏ khỏi bộ nhớ; chỉ vân lấp lánh và atlas vật nạp khi vào map.
- Nước động là Sprite và TilingSprite rẻ (`dungNuocMem`): hai lớp lấp lánh lặp trượt ngược chiều, chỉ trong đa giác nước (mặt nạ stencil); dải bọt bờ thở 4,6 giây, trượt ra vào 4 ô, hai bản lệch pha; bọt chân khối một lớp thở 3,2 giây; vòng gợn quanh vật nổi; vật `noi` bập bềnh 0,9 ô.
- Kiểm bằng trình duyệt ẩn (CDP `Emulation.setDeviceMetricsOverride`): mua siêu xe (hộp va chạm lớn nhất, 66 ô ngang) rồi lái bằng phím mũi tên qua 30 điểm: hết đường vòng (2713 ô, 20 điểm cách nhau 140 ô), ra quảng trường, hết kè, quanh sân hải đăng, về bến gỗ, không kẹt (lần kiểm sau khi vẽ lại vật chính diện); đi bộ 4 hướng; câu được ở mép bãi, mép kè (bắc và nam), mép sân, mép bến; cổng Cầu Phố chuyển sang Phố mềm; không lỗi JS, không request 4xx.
- Bộ nhớ GPU mảnh nạp dần (nền và bọt đang giữ, đứng yên 5 giây): 1920x970 DPR 1 32,5 MB (58 mảnh), 1568x712 DPR 1,25 22 MB, 844x390 DPR 3 cảm ứng 26,8 MB; cộng atlas vật 5,5 + 0,5 MB, vân lấp lánh 1 MB, rig Luffy mềm 17,5 MB. Cả map nếu nạp hết là 51 MB nền.
- Máy chủ thử ở máy làm game phải nhận nhiều kết nối một lúc (mảnh nạp dần gửi hàng chục request): `python -m http.server` hàng đợi 5 kết nối làm vài mảnh "Failed to fetch" (game tự tải lại); dùng `ThreadingHTTPServer` với `request_queue_size` 256 thì hết.
- FPS (`requestAnimationFrame` 5 giây đứng yên, 5 người câu giả, trình duyệt ẩn): 1920x970 143, 1568x712 115, 844x390 DPR 3 84.
- Ảnh duyệt `bai-bien/xem/`: `map-toan-canh.png`, `game-1920x970.png`, `game-1568x712.png`, `game-dt-844x390.png`, `soi-200-hai-dang.png` (hải đăng phóng 200% từ ảnh 1920, viền mềm không bậc thang).

### 17.4 Chỗ còn yếu

- Đá lát, đá hộc ghép bằng đường cắt vẫn có vài viên bị cắt dở ở đường ghép; mặt bắc khối chỉ có nét viền mảnh.
- Chưa có cá biển, NPC, con vật (hải âu, dã tràng), cờ phất, đèn hải đăng quay; Phố Cầu Son chưa có cổng về Bãi Biển.
- Bọt sóng là ảnh bake thở và trượt, chưa uốn theo bờ bằng MeshRope; chưa đo trên điện thoại thật.

## 18. Làng Cối Xay Nước: map 1 khởi đầu (`lang-coi-xay/`)

Map đầu tiên của thế giới mới (`AGENTS.md` mục 0, 7): xóm nhỏ trên đồng cỏ, suối chảy từ hồ đập qua cối xay nước rồi đổ vào ao tròn; dạy chơi, nước nông và yên.
Phác thảo đã duyệt: `phac-thao/lang-coi-xay.png`, `.md`, `.json` (8 loại nước, khoảng 80 chỗ câu).
Bản LANG2 (người dùng chê bản đầu nặng, lộn xộn) làm lại cối xay, cầu, thác, cỡ nhà và cách đặt vật; bố cục giữ theo phác thảo.

### 18.1 Cách dựng

```sh
python map/cong-cu/thu_vien_mem.py           # thư viện vật mềm (vật làng có cờ khopBien)
python map/cong-cu/dung_lang.py lang-coi-xay  # nền, nước động, JSON map (khoảng 1,5 phút)
```

- `dung_lang.py` dựng map đất liền mềm nét từ `<id>/du-lieu.json`: nền cỏ, lớp đất, sân đá, ruộng (`lop`), rừng mép (`cay`), đường cong 150 ô thành vòng, có vết bánh xe và sỏi (`duong`, `vet`), thu hẹp đường về bề ngang mặt cầu (`duongCat`), mặt nước theo hình (ao, hồ, suối, lạch: `nuoc`), chỗ sâu, bờ đất ẩm, nét bờ mảnh, decal (hoa, đá bờ, lau, lá súng), thác bậc đá vẽ vào nền (`thac`: hàng đá cuội cắt ngang dòng, nước sáng sau bậc), khối có mặt đứng (bến câu ao: `khoi`), lối đi thêm qua nước (`diThem`: mặt cầu), bóng vật, dải bọt (`bot`: chân đập), vật rải (`rai`, không che vật đặt tay); hàm chung với Bãi Biển ở `cong-cu/map_mem.py`.
- `du-lieu.json` cùng toạ độ ô với phác thảo (`phacThao`); script tự đối chiếu: IoU mặt nước, IoU đường, độ lệch tâm từng vật mốc (`doiChieu`), ra `xem/chong-phac-thao.png` (viền phác thảo chồng lên map) và `<TEMP>/xomcau-lang/lang-coi-xay-do-lech.json`.
- Lần dựng hiện tại: IoU nước 0,807, IoU đường 0,888 (suối đoạn cối xay dời đông và thẳng xuống cho khớp dòng nước ở đáy ảnh cối xay, đường hẹp lại ở hai đầu cầu, vũng dưới cầu rộng ra cho hai trụ cầu đứng trong nước); lệch tâm (ô): cối xay (-50, 11), cầu (-19, -8), quảng trường, giếng, bảng tin, chuồng gà, chòi nghỉ dưới 12, quầy mồi (2, -84) để không chắn đường vòng, nhà ông thợ câu (-70, -14) để không chắn đường nhánh.
- Cối xay: một ảnh trọn (`coi-xay-tron`: nhà đá gỗ, bánh xe gắn hông, máng đổ nước xuống bánh xe, đoạn suối có bờ đá chảy ra ở đáy hình), rộng 300 ô; nước ở 12% dưới cùng ảnh mờ dần (`tanNuocDay`) để tan vào suối vẽ trên nền cùng bề rộng.
  Bánh xe không quay: ảnh vẽ bánh xe nhìn nghiêng có bề dày cánh, xoay phẳng cả hình thì lắc và méo (đã thử tách lớp bằng ảnh sửa xoá bánh xe); muốn quay phải có ảnh mặt bánh xe nhìn thẳng hoặc vài khung xoay vẽ sẵn.
- Cầu gỗ: ảnh riêng chính diện (`cau-go-lon`, 330 ô, mố đá hai đầu, hai trụ gỗ), neo ở lan can sau (`neoDay` 120) để người đi trên mặt cầu vẽ trước cầu; mặt cầu đi được (`diThem`), đứng mép cầu câu được vũng dưới cầu.
- Cỡ nhà theo người cao 57 ô (`cao` trong `thu-vien-mem/du-lieu.json`, hộp chặn `"chan": "tu-dong"` theo đáy hình): nhà nhỏ 118-125 ô (`nha-go-1`, `nha-go-3`), nhà vừa 150-165 ô (`nha-go-2`, `nha-tho-cau`), nhà dài 140 ô rộng 360 ô (`nha-dai`), nhà to 210-225 ô (`nha-hai-tang`, `nha-kho`).
- Cụm vật: hàng nhà phía bắc đường vòng quay mặt ra đường (nhà dài, nhà hai tầng, nhà vừa); quảng trường cây cổ thụ với giếng, bảng tin, quầy mồi, ghế, đèn; hai nhà nhỏ trong vòng đường; nông trại tây nam (nhà kho, đống rơm, luống rau, rào, chuồng gà, xe cút kít); cối xay và hồ đập; chòi nghỉ, nhà nhỏ, vườn táo đông bắc; ruộng, đống rơm, bụi hoa đông nam; rừng mép rải thưa (58 cây, cách 115 ô, trộn sồi, thông, bạch dương, táo).
- Đồng tông Bãi Biển: mọi lời nhắc ảnh làng kèm tờ thư viện vật và ảnh toàn cảnh Bãi Biển, vật cùng loại của Bãi Biển, khối lời nhắc của Bãi Biển (`nguon/loi-nhac-lang.json`, `thu-vien-mem/nguon/loi-nhac-lang.json`); vật làng (`khopBien`) được kéo độ sáng và độ đậm màu về mốc đo trên các vật Bãi Biển (`mem_chung.khop_thong_ke`, cùng một phép biến đổi cho cả bộ, giữ sắc).
- Ra: `lang-coi-xay.json`, `vat.json`, `vat-rieng.webp`, `nen/` (60 mảnh 512 px, nạp theo camera), `nuoc/`, `xem/map-toan-canh.png`, `xem/canh-phac-thao.png` (phác thảo trên, map dưới cùng tỉ lệ).

### 18.2 Trong game

- `?mem=1&map=lang-coi-xay` (`DUONG.mapThuMem`); chưa có cá làng nên mượn cá sông Bến Cây Gạo; cổng đông "Đường lớn" sang Thị Trấn Bên Sông chưa có map nên báo "Sắp mở".
- Loại nước (`nuoc[].loai`): `ao`, `ao-sen`, `suoi`, `ho-dap`, `coi-xay`, `vung-cau`, `thac`, `lach`.
- Kiểm bằng trình duyệt ẩn: siêu xe lái bằng phím qua 33 điểm (hết đường vòng, qua cầu ra cổng đông và về) không kẹt; câu đủ vòng ở bến ao; đứng mép thấy đúng loại nước ở cả 8 loại, đứng mép cầu câu được vũng dưới cầu; không lỗi JS, không request 4xx.
- Bộ nhớ GPU mảnh nền đang giữ: 1568x712 25,0 MB, 844x390 DPR 3 15,3 MB; atlas thư viện 2048x3420 px.
- Ảnh duyệt `lang-coi-xay/xem/`: `map-toan-canh.png`, `canh-phac-thao.png`, `chong-phac-thao.png`, `soi-coi-xay.png`, `soi-cau.png`, `soi-thac.png`, `so-co-nha.png`, `game-1920x970.png`, `game-1568x712.png`, `game-dt-844x390.png`.

### 18.3 Chỗ còn yếu

- Bánh xe nước đứng yên (xem 18.1); thác bậc đá chỉ là hàng đá và nước sáng, chưa có bọt động.
- Chưa có cá làng, NPC, con vật (vịt, gà, ếch, bướm).
