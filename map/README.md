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
    vat.png, vat.json      atlas vật của map (vật riêng và vật dùng chung) và bảng kê
    nen/nen-<cột>-<hàng>.png   nền cắt mảnh tối đa 512x512 ô
    xem/                   ảnh duyệt: map-toan-canh.png (x1), map-goc-x2.png (khung 960x540 quanh quán nước, x2), map-va-cham.png (soi dữ liệu)
  pho-cau-son/             map v2 Phố Cầu Son, đang dựng (mục 14): vat.png, vat.json; xem/mau-khung.png (khung mẫu 960x540)
  thu-vien/                thư viện vật dùng chung mọi map (mục 14): vat.png, vat.json
  ao-lang/, bo-song/       map cũ tạm, đóng băng: <id>.json, nen/<id>-<cột>-<hàng>.webp
  vat-cu/                  thư viện vật của map cũ: atlas.json, atlas-0.webp
  cong-cu/                 script dựng map v2 (mục 3); ve_phac_thao.py vẽ sơ đồ phác thảo
    bang-mau.json, bang-mau.png   bảng màu map (63 màu, mục 8) và ảnh xem bảng màu (59 màu gốc)
    nguon/                 ảnh AI nguồn của vật v2
  phac-thao/               phác thảo layout: <id>.png (sơ đồ), <id>-khong-khi.png, <id>.md, tong-quan.png; map mới có thêm <id>.json (nguồn của sơ đồ)
```

## 2. Map nào là gì

- `ben-ong-ba`: map v2, 1504x864 ô, dựng lại được bằng 2 lệnh ở mục 3; ảnh `ben-ong-ba/xem/map-toan-canh.png` là map chuẩn của mọi map sau.
- `ao-lang`, `bo-song`: map cũ tạm (đơn vị px thế giới bản cũ, người cao 100 px, nền webp), giữ để game còn đi được qua 3 map; đóng băng, không dựng lại, không sửa nội dung trừ khi game cần.
- `vat-cu`: thư viện vật của 2 map cũ; script dựng map cũ đã xoá (còn trong git ở mốc `truoc-chuan-hoa`).
- `pho-cau-son`: map v2 thứ hai, đang ở bước 1 (một khung mẫu 960x540 chờ người dùng duyệt), xem mục 14.
- Bước sau: Phố Cầu Son bước 2 (dựng đủ map), rồi Đồi Thông Thác Bạc; Ao Làng, Bờ Sông tạm gác (ẩn khỏi game khi Phố Cầu Son vào game).

## 3. Dựng lại map v2

- Cần Python 3.12 có `numpy`, `Pillow`, `opencv-python`, `perfect-pixel` (`unfake` tuỳ chọn).
- Lệnh (khoảng 40 giây, ghi đè đầu ra):

```sh
cd map/cong-cu
python dung_vat.py
python dung_map.py
```

- `dung_vat.py`: tách từng vật trong `nguon/*.webp`, bắt lưới, ánh xạ bảng màu, vẽ thêm hình nhỏ và hoạt ảnh bằng code, ghi `ben-ong-ba/vat.png` và `vat.json`.
- `dung_map.py`: vẽ nền trên lưới bằng code, đặt vật, tính vùng đi được và nước, ghi `ben-ong-ba/nen/`, `ben-ong-ba.json` và 3 ảnh trong `ben-ong-ba/xem/`; in số chi tiết nền và số đo sức chứa (mục 9).
- `nen_chung.py`: phần chung của script dựng map (cỏ, lối đất, bờ nước, gạch gợn, bóng đổ, đa giác, ghép cảnh duyệt, dán hình phẳng, cắt mảnh nền); script từng map kế thừa `NenGoc` và chỉ giữ phần riêng (bến, cầu, ruộng, gạch phố...).
  Tách ra khi bắt đầu Phố Cầu Son; Bến Ông Ba dựng lại sau khi tách vẫn y nguyên từng pixel (đã so cả 6 mảnh nền, JSON và 3 ảnh duyệt).
- `thu_vien.py`: dựng thư viện vật chung `thu-vien/vat.png`, `vat.json` (mục 14); `dung_pho_cau_son.py`: dựng Phố Cầu Son (bước 1: khung mẫu).
  Lệnh: `python thu_vien.py` rồi `python dung_pho_cau_son.py [thư mục ảnh duyệt ngoài repo]`.
- `tach_vat.py` chạy riêng để soi vật trong một ảnh nguồn: `python tach_vat.py <thư mục tạm ngoài repo> <tên nguồn>[@k] ...` (k=2 là bắt ở cỡ ô gấp đôi).
- Bắt lưới (`perfect_pixel`, lấy màu đa số) có k-means dùng bộ ngẫu nhiên chung của OpenCV, nên kết quả phụ thuộc thứ tự các vật dựng trong một lần chạy.
  `dung_vat.py` vẫn ra đúng pixel cũ vì chạy cùng thứ tự; `thu_vien.py` đặt hạt cố định trước mỗi vật và giữ nguyên pixel vật đã có trong atlas (cùng nguồn), nên dựng lại không đổi vật cũ.
- `chung.py` lấy đường dẫn từ `cong-cu-chung/duong_dan.py`; bảng màu đọc ở `cong-cu/bang-mau.json`.
- Bố cục (toạ độ lối, sân, bến, cầu, vật, NPC, con vật, cổng) và mật độ chi tiết nền (`CHI_TIET`) khai báo đầu và giữa script từng map; bảng vật (nguồn, chỉ số, neo, hộp chặn, mờ) khai báo đầu `dung_vat.py` (Bến Ông Ba), `thu_vien.py` (dùng chung) và script map (vật riêng).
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

- Ảnh nguồn sinh bằng GPT Image 2 (`generate_image` của omp; Gemini 3 Pro Image làm dự phòng khi cần lưới đều), luôn kèm ảnh chuẩn `tai-lieu/anh-chuan/nen-avatar-style-goc.webp` và ảnh không khí `phac-thao/<id>-khong-khi.png` làm tham chiếu; lưu ở `cong-cu/nguon/`.
- Lời nhắc nêu số ô và cỡ khối ("canvas W x H blocks, each block 16 x 16 px"), khối vuông đều, viền nâu đậm `#3F2E2B` 1 ô, mỗi mảng 2-3 tông, nền trong suốt, không chữ, không bóng dưới chân, nhiều vật một ảnh thì xếp rời nhau.
- AI không vẽ đúng số ô: bắt lưới riêng từng vật bằng `perfect_pixel.get_perfect_pixel` ở đúng ô gốc AI vẽ (`tach_vat.py`), cắt sát vật trước khi dò.
- `perfect_pixel` đôi khi dò nửa hoặc gấp đôi chu kỳ: đối chiếu cỡ dò với cỡ mục tiêu, lệch quá 25% thì truyền `grid_size` tính từ bề rộng vật chia số ô mục tiêu; đồ nhỏ AI vẽ quá to thì bắt ở cỡ ô gấp đôi.
- Không phóng to, không co giãn hình đã bắt lưới: cỡ cuối do ảnh AI quyết, muốn cỡ khác thì sinh lại ảnh.
- Xoá nền, alpha cứng (0 hoặc 255), ánh xạ từng ô về màu gần nhất (Lab) trong bảng màu map, viền ngoài kín 1 ô `#3F2E2B`; AI hay vẽ viền gần đen tuyền, bước ánh xạ đưa về nâu nên không được bỏ.
- Hình nhỏ cần đúng cỡ (gà 18 ô, gà con 9 ô, vịt) và hoạt ảnh (gợn nước, khói bếp, hoa gạo rơi, cờ phướn, chuồn chuồn, chiếu cờ) vẽ thẳng trên lưới bằng code; nét mảnh sửa trên lưới, nét liền 1 ô.
- Mỗi mục trong `vat.json` ghi trường `nguon` (ảnh nguồn và số thứ tự vật).

Nền:

- Vẽ thẳng trên lưới bằng code: cỏ 3 tông có vệt lá, túm cỏ, cụm hoa, đốm sáng tối, bụi cỏ nhỏ, hoa lẻ; lối đất mép cong, viền tối 1 ô, sỏi; bến đá bậc; ruộng lúa nước (thửa bo góc, hàng khóm lúa 3 tông, dải nước giữa hàng, gạch gợn trắng); sông có mặt đứng bờ đất và gạch gợn trắng; vùng nước sâu tô đúng bằng mặt nạ `sau` của JSON.
- Hình phẳng (lá sen, lục bình, bèo, cụm đá) là hình AI dán thẳng vào nền; bóng đổ của vật là elip tối một bậc màu nền (không trong mờ).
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
  "cong": [{ "id": "phai", "vung": [1456, 345, 48, 95], "den": { "map": "ao-lang", "cong": "trai" }, "nhan": "Ao Làng", "spawn": { "x": 1400, "y": 390, "huong": "trai" } }]
}
```

- `vat[].x, y` là điểm chân (neo) của vật; vẽ xếp theo y.
- `diDuoc`: các vùng đi được (đa giác ngoài trừ các lỗ); đá, cầu tre, ván, sàn xuồng neo đều đi được.
- `nuoc[].loai` là kiểu nước (`song`, `sau`, `muong`, `ruong`, `vung`; map khác có thể thêm `ao`), quyết định nhóm cá; đa giác nước không có lỗ.
- `camCau` (tuỳ chọn): chỗ nước không cho câu (vũng trâu, giếng).
- `npc`: chỉ vị trí, hướng, việc; mọi thông tin khác của NPC ở `npc/du-lieu.json`; game đặt NPC bằng nhân vật rig.
- `conVat`: con vật và đò đi theo đường gấp khúc lặp với tốc độ ô/giây; ảnh lấy trong `vat.json`.
- `cong`: vùng chạm `[x, y, w, h]`, map và cổng đích, chữ bảng, chỗ xuất hiện khi từ map đích sang.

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

- `cong-cu/bang-mau.json`: 63 màu, 15 màu đầu là màu bắt buộc theo `AGENTS.md`, sau đó là màu lấy từ 3 ảnh không khí map v2 và nền chuẩn; `bang-mau.png` là ảnh xem 59 màu gốc.
- Màu 60-63 nối thêm cho Phố Cầu Son: gạch lát đỏ cam của phố đi bộ và quảng trường (`#D9774E` gạch, `#C4623D` gạch sẫm, `#A84F33` mạch vữa, `#EE9A6A` gạch bắt sáng); bảng gốc không có đỏ cam đủ ấm cho gạch (gần nhất là cam đất `#E5A14D` trùng màu lối đất làng).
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

- Bố cục lấy từ phác thảo `phac-thao/ben-ong-ba.png`: nhà lá Ông Ba có khói bếp, sân phơi để trống, giếng, chuồng gà (trên trái); quán nước lá và cây gạo hoa đỏ có chiếu cờ, chó ngủ (giữa); bến đá 4 bậc (giữa dưới); ruộng lúa nước có cò, mương, trâu ở vũng (phải); giàn phơi lưới (trái); sông, cầu tre chữ T, 2 xuồng neo có ván, đò ngang trôi (dưới); cổng tre mép phải sang Ao Làng.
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

Thư viện có 53 vật (lượt làm thoáng 2 bỏ lu nước, rào tre ngắn, chòi vá lưới); vài vật không còn đặt ở Bến Ông Ba (giỏ lờ, tảng đá, bụi dâm bụt, rào tre dài) được giữ cho Ao Làng, Bờ Sông.

## 12. Phác thảo và câu hỏi chờ người dùng

- `phac-thao/` có sơ đồ, ảnh không khí và ghi chú cho Bến Ông Ba, Ao Làng, Bờ Sông v2 (đơn vị px thế giới bản cũ), cùng `tong-quan.png` nối 3 map; theo `AGENTS.md`, layout phải được duyệt trước khi dựng map thật.
- Đã chốt sau phác thảo: bố cục và cách vẽ map v2 được chọn; đò ngang để trống, chỉ trang trí; không có chỗ câu cố định (mục 7, số chỗ câu và "kiểu chỗ câu" trong phác thảo thay bằng luật câu gần nước); mỗi map thoáng cho 20-30 người (mục 9); không vẽ người (mục 10).
- Câu hỏi còn chờ (mục 9 của từng file `phac-thao/<id>.md`):
  - Bến Ông Ba: sự kiện "Đò cập bến" 10 phút một lần có vừa không.
  - Ao Làng: thủy đình múa rối nước làm cảnh biểu tượng; đình làng chỉ trang trí hay vào được; "Giờ rối nước" 30 phút một lần; chợ cá ở góc trên phải; cỡ 3000x1800 px.
  - Bờ Sông: cầu khỉ ở lối chính kèm lối vòng qua cầu ván; chu kỳ nước lớn, nước ròng; ghe chợ nổi bán mồi thật hay trang trí; vùng nước sâu đầu bến cho Cá Hô có đủ rộng; cỡ 3200x1700 px.

- Map mới đang chờ duyệt phác thảo (đơn vị ô, Ao Làng và Bờ Sông tạm gác):
  - `pho-cau-son`: Phố Cầu Son, phố hồ có dãy cửa hàng của NPC bán đồ (cần, đồ mặc, thú cưng, xe), Hồ Son có Cầu Son và đảo tháp, quảng trường đài phun nước, bờ kè sông, Cầu Phố.
  - `doi-thong-thac-bac`: Đồi Thông Thác Bạc, map dọc cao nguyên: thác và vực, suối đá có đá kê và cầu treo, khu cắm trại, vườn dâu, bãi ngựa, hồ thông có cầu gỗ và bè cá.
  - Câu hỏi chờ ở mục 10 của từng file `.md`.

## 13. Chỗ còn yếu

- Cỡ vật do AI quyết, không chỉnh bằng co giãn: quán nước 320x215 to hơn mục tiêu 240x189 khoảng 1/3 bề ngang; cây gạo 379x251 rộng hơn mục tiêu 303x256 (để nổi bật vì là cảnh biểu tượng); đò 280 ô, xuồng 228 ô hơi dài.
- Đồ nhỏ lấy ảnh AI cũ (ghế đẩu 33x26, kẻng 48x43) hơi to so với người 57 ô; cây dừa 82x75 thấp hơn mong muốn; cây mít và chuồng gà hơi to.
- Sau lượt làm thoáng 2, sân phơi trước nhà và sân giàn lưới khá trống; bãi cỏ giữa quán và ruộng rộng, chưa có điểm nhấn.
- Thửa ruộng vẫn là khối bo góc khá đều, chưa có mép cong tự nhiên như ruộng thật; mương ruộng thẳng.
- Lũy tre mép trên chỉ còn một hàng nên lộ dải cỏ sẫm giữa các bụi (vùng đi được vẫn dừng ở y 141).
- Số bờ câu của ván và sàn xuồng (1012 ô) tính cả viền sàn xuồng; đứng thật trên xuồng chỉ vài người, bờ đất liền là 3784 ô.
- Mảng nước sâu dùng `#0EA7EA`, khác nước nông vừa phải; muốn rõ hơn thì đổi tông sẫm hơn trong bảng.
- Ao Làng, Bờ Sông còn là map cũ khác lưới và khác cách vẽ; đi từ Bến Ông Ba sang sẽ thấy lệch phong cách cho tới khi dựng v2.

## 14. Thư viện vật chung và Phố Cầu Son

### 14.1 Thư viện vật chung (`thu-vien/`)

- Theo `AGENTS.md` mục 7: vật dùng lại được (cây, bụi, hoa, ghế, đèn, rào, con vật, gợn nước...) vẽ một lần vào `thu-vien/vat.png`, `vat.json` (cùng định dạng `vat.json` mục 6); vật riêng một map để trong script map đó.
- Script map lấy vật thư viện theo id (`gop_atlas` trong `thu_vien.py`) rồi gộp với vật riêng thành atlas của map (`<id>/vat.png`, `vat.json`), nên game vẫn đọc một `vat.json` mỗi map; trường `nguon` ghi "thư viện: ...".
- Vật đã có ở Bến Ông Ba thì chép đúng pixel từ `ben-ong-ba/vat.png` (`VAT_TU_BEN_ONG_BA`), không bắt lưới lại.
- Hiện có 28 vật: liễu rủ 2 kiểu, cây sấu (có ô gạch gốc), 3 nhà ống mặt tiền (thời trang, thú cưng, cửa cuốn; biển trống, chữ do GUI), thân đài phun nước, tia nước phun (code, 4 khung), đèn phố đơn và đôi, ghế đá, bồn hoa vuông, bồn hoa tròn, thùng rác, bàn ghế nhựa, cọc đá, thuyền đạp vịt (2 khung), bồ câu (2 khung), mèo ngủ (2 khung), gợn nước 3 kiểu, chuồn chuồn (code); chép từ Bến Ông Ba: lá sen, lá sen nhỏ, bụi hoa giấy, bụi xanh, bụi hoa trắng.
- Bước 2: chuyển nốt vật dùng lại được của Bến Ông Ba (tre, chuối, dừa, bụi, đá, rào, gà, vịt, trâu, cò, chó...) vào thư viện bằng cách chép pixel như trên, rồi `dung_map.py` lấy từ thư viện; Bến Ông Ba phải dựng lại y nguyên từng pixel (so nền, JSON, ảnh duyệt như lần tách `nen_chung.py`).

### 14.2 Phố Cầu Son: bước 1 (khung mẫu, chờ duyệt)

- Map 1792x1024 ô theo `phac-thao/pho-cau-son.json`; `dung_pho_cau_son.py` đã vẽ nền cả map (phố đi bộ, vỉa hè, quảng trường, sân đá tròn, đài phun, Hồ Son có lối dạo lát đá, đảo tháp, đường ven sông, sông) nhưng mới đặt vật trong một khung mẫu 960x540 (góc trên trái (480, 110)).
- Khung mẫu có: Cầu Son đỏ (vẽ vào nền, mặt cầu đi được theo độ vồng), đảo tháp cổ, phần đông Hồ Son có lá sen, thuyền đạp vịt, liễu ven hồ, ghế đá có mèo nằm cạnh, phố đi bộ với 3 mặt tiền sát vách (thời trang, thú cưng, cửa cuốn sắp khai trương), đèn phố, bồn hoa, sân đá tròn với đài phun nước, ghế, thùng rác, bồ câu.
- Nền vẽ bằng code: gạch lát đỏ cam 14x7 so le có mảng gạch sẫm loang và viên mòn, vỉa hè và lối dạo lát đá 18x11, gờ đá ranh phố, gờ đá quanh hồ và bồn đài (mặt đứng đá 3 ô, bóng xanh sẫm), viền đá rêu quanh đảo.
- Ảnh khung mẫu: `pho-cau-son/xem/mau-khung.png` (x1); ảnh duyệt có nhân vật làm thước (x1, x2) ghi ra thư mục truyền vào lệnh.
  Nhân vật thước là diễn viên mềm (`AGENTS.md` mục 3): ảnh gốc `nhan-vat/nguon/goc/nam-xuong.png` thu mịn cho cao 57 px ở x1, 114 px ở x2, đặt sau khi phóng khung (map vẫn phóng nearest).
- Số đo trong khung: phố đi bộ đi được hẹp nhất 146 ô (sau khi trừ hộp chặn vật); khoảng 33000 ô câu được quanh hồ và đài phun.
- Chưa ghi `pho-cau-son.json`, chưa cắt mảnh nền (bước 2).

### 14.3 Hợp đồng dữ liệu cho bước 2

- Loại nước (`nuoc[].loai`, khớp `tai-lieu/thiet-ke/thiet-ke-game.md` mục 1.2): `ho` (Hồ Son), `quanh-dao` (nước hồ cách bờ đảo tháp không quá 40 ô, cộng nước dưới và sát Cầu Son), `dai-phun` (bồn đài phun nước), `song` (sông phố gần bờ kè), `song-sau` (dải sông xa bờ, quanh Cầu Phố và bến tàu).
- NPC (`npc[].id`, chỉ vị trí, hướng, việc; thông tin khác ở `npc/du-lieu.json`): `chu-bay` (cà phê vỉa hè), `anh-tuan` (tiệm đồ câu), `co-mai` (shop thời trang), `be-na` (tiệm thú cưng), `chi-hai` (showroom xe), `co-ba` (xe bánh mì quanh quảng trường), `ba-sau` (quầy Cá Phố), `ong-tu` (lối dạo bên hồ), `bac-tai-xe-khach` (bến xe khách).
- Cổng: mép trái `trai`, chữ "Xe buýt", sang `ben-ong-ba` (cổng phải của Bến Ông Ba đổi đích từ `ao-lang` sang `pho-cau-son`); mép phải `phai`, chữ "Xe khách", sang `doi-thong-thac-bac` (map chưa có, game giữ cổng ở trạng thái chưa mở); Cầu Phố ở mép dưới chặn rào "đang sửa", không phải cổng.
- Còn lại theo định dạng mục 6 (`nen`, `vat`, `diDuoc`, `nuoc`, `camCau`, `conVat`, `spawn`).

### 14.4 Việc còn lại của bước 2

- Sinh và bắt lưới: 2 nhà ống còn thiếu (cà phê vỉa hè, tiệm đồ câu), chung cư cũ (lần sinh thử ra tầng thấp hơn nhà ống, đã bỏ), showroom xe, xe máy, xe đạp trưng bày, xe khách, mái chờ, xích lô đậu, lan can bờ kè, Cầu Phố thép, rào "đang sửa", bến tàu buýt sông, tàu buýt sông, ki-ốt cá, xe bánh mì, bảng thi câu, cây bàng, bồn cây.
- Đặt vật cả map theo phác thảo (cây dồn ra rìa, mép trên chặn bằng dãy nhà, mép dưới bằng sông), đa giác đi được, nước theo 5 loại trên, NPC, con vật, cổng; đo sức chứa như Bến Ông Ba (mục 9); ghi JSON, cắt mảnh nền, 3 ảnh duyệt.
- Chuyển vật Bến Ông Ba vào thư viện (mục 14.1).
