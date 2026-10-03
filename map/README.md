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
  pho-cau-son/             ảnh phố đã duyệt 1659x948 ô: du-lieu.json (bố cục), nguon/ (ảnh gốc), pho-cau-son.json, vat.png, vat.json, nen/, xem/ (mục 14)
  doi-thong-thac-bac/      map v2 Đồi Thông Thác Bạc (mục 15), cùng cấu trúc: doi-thong-thac-bac.json, vat.png, vat.json, nen/, xem/ (map-goc-x2.png là khung quanh thác)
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
- `pho-cau-son`: ảnh phố mới đã được người dùng duyệt qua bản đi thử, 1659x948 ô, giữ nguyên pixel ảnh gốc; dữ liệu tương tác dựng bằng `dung_pho_cau_son.py` (mục 14); cổng trái về Bến Ông Ba, cổng phải "Xe khách" lên Đồi Thông Thác Bạc.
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
python dung_pho_cau_son.py [thư mục ngoài repo để ghi thêm ảnh khung có nhân vật làm thước]
python dung_doi_thong.py [thư mục ngoài repo để ghi thêm ảnh khung có nhân vật làm thước]
```

- `thu_vien.py`: dựng thư viện vật chung `thu-vien/vat.png`, `vat.json` (mục 14.1); chứa luôn các hàm vẽ trên lưới (ảnh, viền, xếp atlas, khung thở) và vật vẽ code dùng chung.
- `dung_vat.py`: atlas Bến Ông Ba = vật riêng (cây gạo, quán nước, nhà lá; khói bếp, hoa gạo rơi vẽ code) cộng vật thư viện theo id, ghi `ben-ong-ba/vat.png` và `vat.json`.
- `dung_map.py`: vẽ nền trên lưới bằng code, đặt vật, tính vùng đi được và nước, ghi `ben-ong-ba/nen/`, `ben-ong-ba.json` và 3 ảnh trong `ben-ong-ba/xem/`; in số chi tiết nền và số đo sức chứa (mục 9).
- `dung_pho_cau_son.py`: đóng gói ảnh phố đã duyệt từ `pho-cau-son/nguon/`, bố cục từ `pho-cau-son/du-lieu.json`; cắt nền, dựng atlas lớp che và đa giác tương tác, ghi 3 ảnh duyệt; không phụ thuộc `thu_vien.py`, không bắt lưới hoặc ép bảng màu lại (mục 14).
- `dung_doi_thong.py`: atlas, nền, JSON, 3 ảnh duyệt của Đồi Thông Thác Bạc; in số đo sức chứa (mục 15.3).
- `nen_chung.py`: phần chung của script dựng map (cỏ, lối đất, bờ nước, gạch gợn, bóng đổ, đa giác, ghép cảnh duyệt, dán hình phẳng, cắt mảnh nền); Bến Ông Ba và Đồi Thông kế thừa `NenGoc`; Phố Cầu Son chỉ dùng hàm cắt mảnh và xuất đa giác.
- Mỗi lần tách hay chuyển phần chung, Bến Ông Ba dựng lại vẫn y nguyên từng pixel (đã so cả 6 mảnh nền, 3 ảnh duyệt, từng vật trong atlas; JSON chỉ khác cổng phải khi đổi đích sang Phố Cầu Son).
- `tach_vat.py` chạy riêng để soi vật trong một ảnh nguồn: `python tach_vat.py <thư mục tạm ngoài repo> <tên nguồn>[@k] ...` (k nguyên: bắt ở cỡ ô gấp k; k có dấu chấm, ví dụ `@4.4`: bắt lưới đều mỗi ô 4,4 px).
- Bắt lưới (`perfect_pixel`, lấy màu đa số) có k-means dùng bộ ngẫu nhiên chung của OpenCV: `dung_atlas` (thu_vien.py) đặt hạt cố định trước mỗi vật và giữ nguyên pixel vật đã có trong atlas cũ (cùng nguồn), nên dựng lại không đổi vật cũ.
  Atlas thư viện là nguồn pixel của vật chung; xoá nó thì vật cũ của Bến Ông Ba bắt lưới lại có thể lệch vài pixel so với bản đang dùng.
- `don_tuong.py` chạy riêng để dọn vật bắt lưới đều bị lấm tấm (tường chung cư, showroom; thân xe khách, tàu buýt sông chéo 3/4): bắt lưới vật từ ảnh nguồn như `thu_vien.py` rồi sửa trên lưới (bỏ ô lẻ, lấp đốm lạ trong mảng tường, sơn lại mảng tường phẳng 2-3 tông: nền, trụ sáng, bóng 3 ô dưới gờ và ban công; gờ kem sáng trên tối dưới; chung cư thêm gờ ngang suốt mặt tiền thành dải đá kem 3 tông có bóng 2 ô dưới gờ), ghi `nguon/<tên>-sach.webp` 1 ô = 1 px.
  `thu_vien.py` bắt lưới lại các ảnh `-sach` ở ô 1,0 px nên giữ nguyên từng pixel; cửa sổ, cây, chậu, biển không đổi vì màu không thuộc bộ màu tường.
  Đổi luật dọn rồi chạy lại `don_tuong.py` thì `nguon` trong bảng kê không đổi, nên phải bỏ mục đó khỏi `thu-vien/vat.json` trước khi dựng, không thì `dung_atlas` giữ pixel cũ; chỉ làm vậy với vật chưa map nào khác dùng.
  Phố Cầu Son mới không lấy các vật này, không chạy `don_tuong.py`.
- `chung.py` lấy đường dẫn từ `cong-cu-chung/duong_dan.py`; bảng màu đọc ở `cong-cu/bang-mau.json`.
- Bố cục (toạ độ lối, sân, bến, cầu, vật, NPC, con vật, cổng) và mật độ chi tiết nền (`CHI_TIET`) khai báo trong script Bến Ông Ba và Đồi Thông; bảng vật chung ở `thu_vien.py`, vật riêng ở `dung_vat.py`, `dung_doi_thong.py`; bố cục phố đã duyệt chỉ ở `pho-cau-son/du-lieu.json`.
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
- Chi tiết sân làng (Bến Ông Ba): vết bánh xe bò 2 rãnh, cọng rơm, hạt thóc, lá rụng, đốm nước nhỏ giọt dưới lưới; đều nằm phẳng trên nền, không chặn lối.
- Phố Cầu Son: toàn cảnh ảnh đã duyệt được giữ nguyên, thêm dữ liệu va chạm, loại nước, NPC, cổng và lớp che diễn viên từ chính ảnh đó (mục 14.2).
- Hình phẳng (lá sen, lục bình, bèo, cụm đá) của các map dựng bằng code là hình AI dán thẳng vào nền; bóng đổ của vật là elip tối một bậc màu nền (không trong mờ).
- Ảnh cảnh AI liền một tấm thường dùng làm ảnh không khí; riêng Phố Cầu Son dùng đúng ảnh hoàn chỉnh được người dùng duyệt và đóng gói đa giác tương tác, không vẽ lại theo phác thảo cũ.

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
- `nuoc[].loai` là kiểu nước, quyết định nhóm cá (`sinh-vat/du-lieu.json` trường `nuoc`): Bến Ông Ba `song`, `sau`, `muong`, `ruong`, `vung`; Phố Cầu Son `ho`, `quanh-dao`, `dai-phun`, `song`, `song-sau` (mục 14.3); Đồi Thông Thác Bạc `vuc-thac`, `suoi`, `ho-thong`, `be-ca` (mục 15.2); đa giác nước không có lỗ.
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

Bến Ông Ba hiện tại (sau lượt làm thoáng 2, theo chỗ người dùng khoanh, rồi lượt làm đẹp ruộng, mương, sân):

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
- Không vẽ người trên đò, xuồng, trong nhà, kể cả bóng người; đò ngang Bến Ông Ba là đò trống (`nguon/do-trong.webp`, sửa từ `thuyen-3.webp` bỏ người chèo và 2 khách).
- NPC do game đặt bằng nhân vật rig theo mục `npc`; con vật (trâu, gà, vịt, chó, cò, chuồn chuồn) vẽ trong thư viện vật.

## 11. Bến Ông Ba v2: các khu và nguồn vật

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

Atlas Bến Ông Ba có 55 vật: 5 vật riêng (cây gạo, quán nước, nhà lá, khói bếp, hoa gạo rơi) và 50 vật thư viện; mọi vật còn lại trong bảng trên đã chuyển vào `thu-vien/` giữ đúng pixel (mục 14.1), kể cả 4 vật không còn đặt ở Bến Ông Ba (giỏ lờ, tảng đá, bụi dâm bụt, rào tre dài); 6 vật của `san-lang.webp` vẽ thẳng vào thư viện.

## 12. Phác thảo và câu hỏi chờ người dùng

- `phac-thao/` có sơ đồ, ảnh không khí và ghi chú cho Bến Ông Ba, Ao Làng, Bờ Sông v2 (đơn vị px thế giới bản cũ), cùng `tong-quan.png` nối 3 map; theo `AGENTS.md`, layout phải được duyệt trước khi dựng map thật.
- Đã chốt sau phác thảo: bố cục và cách vẽ map v2 được chọn; đò ngang để trống, chỉ trang trí; không có chỗ câu cố định (mục 7, số chỗ câu và "kiểu chỗ câu" trong phác thảo thay bằng luật câu gần nước); mỗi map thoáng cho 20-30 người (mục 9); không vẽ người (mục 10).
- Câu hỏi còn chờ (mục 9 của từng file `phac-thao/<id>.md`):
  - Bến Ông Ba: sự kiện "Đò cập bến" 10 phút một lần có vừa không.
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
- Đồ nhỏ lấy ảnh AI cũ (ghế đẩu 33x26, kẻng 48x43) hơi to so với người 57 ô; cây dừa 82x75 thấp hơn mong muốn; cây mít và chuồng gà hơi to.
- Bãi cỏ giữa quán và ruộng vẫn rộng, chỉ có gàu sòng ở đầu mương làm điểm nhấn.
- Ruộng: hàng lúa vẫn thẳng ngang đều (đúng ruộng cấy) nhưng thửa mạ mới cấy lộ nhiều nước nhìn hơi thưa; bờ con giữa thửa trái rộng 16-20 ô nên người đứng trên đó chồng hình lên hai thửa; cò đi trong thửa dưới trái có lúc che người đứng bờ con.
- Đồ sân làng mới bắt lưới đều từ một ảnh GPT Image 2 (`san-lang.webp`, ô 8-12 px): chân tre gàu sòng mảnh 2 ô; thúng chai 50x32 hơi to so với giàn lưới.
- Vết bánh xe phần đầu khuất dưới tán cây gạo nên chỉ thấy đoạn trước đống rơm; thóc, lá rụng, đốm nước nhỏ 1-3 ô nên chỉ rõ khi phóng x2.
- Lũy tre mép trên chỉ còn một hàng nên lộ dải cỏ sẫm giữa các bụi (vùng đi được vẫn dừng ở y 141).
- Số bờ câu của ván và sàn xuồng (1012 ô) tính cả viền sàn xuồng; đứng thật trên xuồng chỉ vài người, bờ đất liền là 3852 ô.
- Mảng nước sâu dùng `#0EA7EA`, khác nước nông vừa phải; muốn rõ hơn thì đổi tông sẫm hơn trong bảng.
- Ao Làng, Bờ Sông còn là map cũ khác lưới và khác cách vẽ; từ khi Bến Ông Ba nối sang Phố Cầu Son thì không còn cổng nào dẫn tới.

## 14. Thư viện vật chung và Phố Cầu Son

### 14.1 Thư viện vật chung (`thu-vien/`)

- Theo `AGENTS.md` mục 7: vật dùng lại được vẽ một lần vào `thu-vien/vat.png`, `vat.json` (cùng định dạng `vat.json` mục 6); vật riêng một map để trong script map đó.
- Script map lấy vật thư viện theo id (`gop_atlas` trong `thu_vien.py`) rồi gộp với vật riêng thành atlas của map (`<id>/vat.png`, `vat.json`), nên game vẫn đọc một `vat.json` mỗi map; trường `nguon` ghi "thư viện: ...".
- Bảng vật ở đầu `thu_vien.py`: `VAT_AI` (ảnh AI, có `k`), `VAT_THO` (ảnh AI một khung thêm khung thở), `VAT_CODE` (vẽ code), `CAM_MAU` (màu cấm theo vật).
- Vật của Bến Ông Ba đã chuyển hết vào đây (chép đúng pixel từ atlas cũ một lần, giữ `nguon` cũ; từ đó `thu_vien.py` giữ pixel đó khi dựng lại); Bến Ông Ba dựng lại y nguyên từng pixel (mục 3).
- Hiện có 135 vật:
  - Cây, bụi: liễu rủ 2 kiểu, cây sấu (có ô gạch gốc), cây bàng 3 kiểu (không ô gốc), cây mít, chuối, dừa, 5 bụi tre, bụi hoa giấy, bụi xanh, bụi hoa trắng, bụi dâm bụt, cỏ lau.
  - Nhà phố: 5 nhà ống mặt tiền (cà phê, đồ câu, thời trang, thú cưng, cửa cuốn; biển trống, chữ do GUI), chung cư cũ 4 tầng 2 bản (`chung-cu` bản đầu tường lấm tấm giữ nguyên, không map nào đặt nữa; `chung-cu-2` đã dọn tường phẳng, gờ ngang thành dải đá kem 3 tông).
  - Đồ phố: thân đài phun nước, tia nước phun (code), đèn phố đơn, đôi, ghế đá, bồn hoa vuông, tròn, thùng rác, bàn ghế nhựa, cọc đá, bảng thi câu có loa, rào "đang sửa", lan can bờ kè và cột lan can (code), trụ đá đầu cầu (code).
  - Xe đậu và bến (cảnh pixel quay trái, không phải xe mềm của game): xe máy đỏ, xanh, xe đạp, xe điện mini, xích lô, xe bánh mì (nhìn ngang), xe khách và tàu buýt sông mỗi thứ 2 bản (`xe-khach` nhìn ngang dùng ở Đồi Thông); trạm xe buýt, biển xe buýt, mái chờ bến xe, mái bến tàu.
  - Làng: đống rơm, chuồng gà, giàn lưới, 2 trụ cổng tre, giếng, rào tre, tảng đá, cụm đá, giỏ lờ, xuồng, đò ngang trống, 2 ghế đẩu, chõng tre, 2 bảng gỗ, kẻng, cọc gỗ, chiếu cờ, cờ phướn (code); đồ sân làng, ruộng (vẽ lượt làm đẹp Bến Ông Ba): thúng chai úp, nong ớt và cuộn dây phao (dán phẳng vào nền), bó củi, gàu sòng, ống cống nhỏ.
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
| `xe-khach-tau-2.webp` | xe khách 269x84 và tàu buýt sông 289x69 vẽ chéo 3/4 (thấy mái), bắt lưới rồi dọn bằng `don_tuong.py` thành `xe-khach-sach.webp`, `tau-buyt-song-sach.webp` | 5,2 và 5,0 px, rồi 1,0 px |
| `chung-cu-sach.webp`, `showroom-sach.webp` | chung cư cũ 200x273 (`chung-cu-2`), showroom xe 312x216 (vật riêng Phố Cầu Son) đã dọn tường bằng `don_tuong.py` từ `chung-cu.webp`, `showroom.webp` | 1,0 px |
| `san-lang.webp` | thúng chai 50x32, nong ớt 40x24, bó củi 33x20 (ô 8 px); cuộn dây phao 40x21, gàu sòng 40x50 (ô 10 px); ống cống nhỏ 42x18 (ô 12 px); vật thứ 2 (đòn gánh treo 2 thúng) không dùng | 8-12 px |

- `thong.webp`, `cay-cao-nguyen.webp` là ảnh AI đã giãn các vật ra theo hàng ngang (giữ nguyên pixel) để bắt lưới tách đúng từng vật (hai vật dính nhau thì gộp thành một hộp).

### 14.2 Phố Cầu Son: ảnh được duyệt và bố cục tương tác

- Ảnh gốc được người dùng duyệt là `pho-cau-son/nguon/pho-cau-son-duyet.webp`, 1659x948 px.
- Giữ nguyên ảnh, không vẽ lại, không thu nhỏ, không ép bảng màu, không bắt lưới thêm lần nữa.
- Một pixel ảnh thật = một ô map; cảnh dùng lọc nearest và hệ số phóng nguyên của game.
- Nền được cắt thành 8 mảnh tối đa 512x512 ô; ghép chúng phải đúng toàn bộ pixel của ảnh gốc.
- `pho-cau-son/du-lieu.json` là nguồn duy nhất của ảnh, vị trí, vùng tương tác và lớp che; JSON runtime do script dựng ra, không sửa tay.
- Các toạ độ đo trên ảnh xem 1568x896, chuyển sang ô thật bằng `x * 1659/1568`, `y * 948/896`, làm tròn một lần.
- Cách đi đảo tháp, mặt Cầu Son, sàn bến tàu và Cầu Phố theo bản đi thử đã duyệt; chân tháp, hồ, bồn đài, xe khách, ghế, bồn cây, xe đậu, thùng rác, chân đèn và hàng cây mép map có vùng chặn riêng.
- Rào Cầu Phố chặn từ y 828 trong hệ ảnh xem; không được đi tiếp xuống sông qua rào.
- Atlas `vat.png` chỉ chứa lớp che từ chính ảnh gốc (tháp, xe bánh mì, liễu, cây trong bồn); vẽ theo y và mờ khi đứng sau bằng cơ chế sẵn có của game.
- Lớp nền giữ nguyên nên lớp che không làm thủng nền khi mờ; không đặt lại vật, xe, thuyền hoặc đài của bộ phố cũ lên ảnh đã duyệt.
- `xem/map-toan-canh.png` là ảnh overview mới dùng cho bảng bản đồ; `map-goc-x2.png` là khung 960x540 ô thật quanh Cầu Son phóng x2 nearest; `map-va-cham.png` là ảnh soi vùng đi, nước, chỗ cấm phao, NPC, cổng và spawn.

### 14.3 Phố Cầu Son: dữ liệu vùng câu và số đo

- `ho`: mặt Hồ Son ngoài vùng quanh đảo; `quanh-dao`: mặt hồ trong 40 ô ảnh xem tính từ đảo tháp hoặc mặt Cầu Son.
- `dai-phun`: bồn nước đài phun; không thả phao vào chân đài ở giữa.
- `song`: sông từ y 791 trong hệ ảnh xem, gần bờ; `song-sau`: từ y 847 và quanh sàn bến tàu, Cầu Phố.
- Đảo, mặt cầu và sàn bến không là nước; script tách các đa giác có lỗ thành mảnh không lỗ, không lấp đảo thành nước.
- `camCau` chặn phao ở chân đài, sen, thuyền vịt, tàu buýt sông trong ảnh gốc.
- Tên loại nước giữ nguyên hợp đồng cá trong `sinh-vat/du-lieu.json`, không chuyển cá hoặc sửa kinh tế.
- Script in số ô đi được, số ô đứng cách nước không quá 30 ô, số vùng đi liền và diện tích 5 loại nước từ mặt nạ hiện tại.
- Build cuối của đợt cutover: 658412 ô đi được, 111023 ô đứng cách nước không quá 30 ô, một vùng đi liền; 8 mảnh nền, 8 lớp che, 9 NPC.
- Đã ghép lại 8 mảnh PNG và so từng pixel RGB với ảnh nguồn đã duyệt: trùng hoàn toàn; overview cũng trùng hoàn toàn với ảnh nguồn sau giải mã.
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
- Lớp che cắt theo đa giác của ảnh gốc; vật còn bake trong nền không tự động có hoạt ảnh hoặc lớp Y riêng.
- Thuyền vịt và tàu trong ảnh là tĩnh, không còn lịch tàu 10 phút của bản phố cũ; không khẳng định đã có hiệu ứng bay của bồ câu, liễu đung đưa hoặc sự kiện thi câu.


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
- NPC (`npc[].id`, việc): `chi-thao` (812, 340) `chup-anh`, `bac-lam` (240, 520) `doi-rac`, `co-hoa` (915, 600) `ban-moi-dau`, `anh-kiet` (130, 825) `ban-do-cam-trai`, `chu-ba` (1030, 978) `cho-thue-ngua`, `bac-tai-xe-khach-doi` (1210, 612) `dung-cho-xe`; cả 6 đã có trong `npc/du-lieu.json`.
- Cổng: `phai` (vùng [1236, 600, 44, 100], chữ "Xe khách") sang `pho-cau-son` cổng `phai`, xuất hiện ở (1180, 660) hướng trái; cổng phải của Phố Cầu Son trỏ `doi-thong-thac-bac` cổng `phai` (JSON và `dung_pho_cau_son.py`).
- Vật động nhiều khung (`thac-bac`, `bot-thac`, `suong-thac`, `lua-trai`, `khoi-lua-trai`, `ngua`, `soc`, `buom-vang`, `buom-xanh`) dùng `fps` như vật động sẵn có, không cần trường mới.

### 15.3 Số đo sức chứa (in ra mỗi lần dựng)

- Đặt 212 vật: cây 51, nhà và xe 6, rào 23, đồ nhỏ, đá, hoa 103, gợn nước động 29; 13 hình phẳng dán nền (5 đá kê, 7 lá sen, khung 0 của thác); nền 61 màu (đủ trong bảng).
- Bờ câu (ô đứng được cách nước không quá 12 ô) 60747 ô: bờ vực 8300, bờ suối và đá kê 19615, cầu treo 2456, bờ hồ 14075, cầu gỗ chữ T 9247, bè cá 7054.
- Chỗ đứng câu cách nhau 46 ô: 107 (bờ vực 16, suối và đá kê 33, cầu treo 4, bờ hồ 27, cầu gỗ chữ T 16, bè cá 11), đủ cho 20-30 người; ô câu được (cách nước không quá 30 ô) 134571.
- Lối hẹp nhất (đường tròn lớn nhất đặt được, sau khi trừ hộp chặn vật và chỗ NPC): đường chính từ cổng xe khách tới cầu treo 90 ô (ở khe cổng phải cao 100 ô), đường xuống hồ 104 ô, đường lên vực 106 ô; cầu treo rộng 28 ô và dải đá kê (lối phụ sang khu cắm trại) đều đi qua được trong game.
- Ô đứng được 923876; vùng đi được là một vùng liền (còn 2 túi 22 ô và 1 ô kẹt sau đá chân vách, không ảnh hưởng).

### 15.4 Chỗ còn yếu

- Vách đá đã thành khối lớn không đều nhưng ranh khối vẫn là nét Voronoi thẳng, nhìn gần hơi giống đá lát lớn; gờ giữa vẫn là dải cỏ liền.
- Thác rộng, vệt nước dọc vẫn khá đều về hướng; sương là đám chấm trắng nhỏ (alpha cứng), không mờ dần; vực có vòng sâu nông rõ vì 3 tông xanh ngọc không chuyển dần (không dither).
- Sân đất cắm trại rộng và trống; lau sậy chỉ một kiểu (`co-lau` của Bến Ông Ba).
- Xe khách vẽ nhìn ngang (vật thư viện của Phố Cầu Son) và đậu nửa ngoài mép map; nhà kính AI vẽ cửa mở hơi phối cảnh bên trong.
- Khói lửa trại là chuỗi đám tròn như khói bếp Bến Ông Ba; bướm 9x7 rất nhỏ.
- Chưa có hiệu ứng sự kiện cá hồi vượt thác (cá nhảy trên thác) trong dữ liệu và trong game.
