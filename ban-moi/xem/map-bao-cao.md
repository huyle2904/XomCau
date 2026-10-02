# Map Bến Ông Ba v2 ở lưới 960x540: báo cáo

Ảnh duyệt: `map-toan-canh.png` (cả map x1, 1504x864), `map-goc-x2.png` (khung 960x540 quanh quán nước, x2), `map-va-cham.png` (soi dữ liệu x1: vàng là đi được, xanh nhạt là `song`, xanh đậm là `sau`, xanh ngọc là `muong`, xanh lá là `ruong`, nâu là `vung`, đỏ là hộp chặn, tím là cổng).
Khung mẫu đã duyệt trước đó: `map-mau-x2.png`.

## 1. Cách dựng

- Chạy lại: trong `ban-moi/cong-cu/map/` chạy `python dung_vat.py` rồi `python dung_map.py` (khoảng 40 giây, ghi đè đầu ra); `dung_map.py` in thêm số chi tiết nền và số đo sức chứa.
- Cần Python 3.12 có `opencv-python` và `perfect-pixel` (lượt làm thoáng phải cài lại vì máy đã mất hai gói này: `opencv-python` 5.0.0, `perfect-pixel` 0.1.4; chạy lại bản cũ với hai gói này ra đúng dữ liệu cũ).
- Map 1504x864 ô (bố cục map 640x360 cũ nhân 1,5); nền cắt 6 mảnh tối đa 512x512 ô.
- Người cao khoảng 57 ô; lối chính rộng 96 ô (đo được hẹp nhất 90 ô sau khi trừ vật), các nhánh 84-86 ô; khe cổng phải 95 ô; cầu tre rộng 52 ô, đầu chữ T 100 ô; bến đá 150-198 ô; ván xuống xuồng 50 ô.
- Bố cục giữ như bản cũ nhân 1,5, trừ vùng quanh quán nước: vật mới to hơn nên cây gạo dời xuống sát bến đá (đúng như ảnh không khí), chiếu cờ đặt ngay dưới gốc gạo bên bờ sông, chuồng gà sang mép sân phơi, vườn rau, đống rơm, cây mít xếp lại phía trên.
- Mép map chặn bằng cảnh: lũy tre một hàng thưa mép trên (thêm vài bụi hàng sau ở sau nhà Ông Ba và sau quán), bụi tre hai bên, sông và bụi rậm bờ bên kia mép dưới.

Nền (vẽ thẳng trên lưới bằng code, như khung mẫu):

- Cỏ 3 tông, vệt lá, túm cỏ theo ô 16x16, cụm hoa, đốm sáng tối 3-5 ô, bụi lá nhỏ chân sẫm ngọn sáng (có bụi có hoa), hoa lẻ.
- Lối đất mép cong, viền tối 1 ô, sỏi; sân phơi có 3 chiếu thóc.
- Bến đá: sân đá trên, 4 bậc mỗi bậc rộng thêm 6 ô mỗi bên, mép bậc bắt sáng, mặt đứng tối dần xuống chân, mạch đá, rêu dày dần ở bậc dưới, bậc cuối ngập nước.
- Ruộng: hàng lúa non dày (ngọn sáng, kẽ sẫm, chân chìm nước), giữa các hàng lộ dải nước nông có ánh sáng; bờ ruộng rộng 12 ô là cỏ có lối đất mòn ở giữa.
- Sông: nông sáng sát bờ, mặt đứng bờ đất, gạch gợn trắng; vùng sâu tô đúng bằng mặt nạ `sau` của JSON, có viền 1 ô sáng ở ranh.
- Mương có bèo, vũng trâu màu bùn; lá sen có hoa, lục bình, bèo tấm, cụm đá là hình AI dán thẳng vào nền.
- Bóng đổ của vật là elip tối một bậc màu nền.

Vật (`asset/map/vat.png` 2048x387 + `vat.json`, 56 mục; map đặt 100 vật sau lượt làm thoáng, xem mục 5):

- Ảnh AI bắt lưới riêng từng vật ở đúng ô gốc của AI (`tach_vat.py`, `perfect_pixel`), xoá nền, alpha cứng, ánh xạ bảng màu chung, viền ngoài 1 ô `#3F2E2B`; không phóng to, không co giãn hình đã bắt lưới.
- Hoạt ảnh vẽ code ở cỡ mới: gợn nước 3 kiểu lệch nhịp (12x3, 4 khung), khói bếp (26x54, 4 khung), hoa gạo rơi (32x56, 8 khung), cờ phướn (32x62, 3 khung), chuồn chuồn (15x9, 2 khung).
- Con vật: trâu 92x50 (2 khung AI, đứng và gặm cỏ); gà 18x15, gà con 9x8, vịt 22x12 vẽ thẳng trên lưới bằng code (AI vẽ gà to gấp đôi tỉ lệ dù đã ghi cỡ); vịt 2 khung cùng dáng, khung 2 chỉ cúi đầu 1 ô; chó ngủ và cò lấy hình AI, khung 2 là khung "thở" vẽ code (nửa trên nâng 1 ô).
- Đò ngang là đò trống (mái lá, thúng rau, mái chèo gác ở đuôi), không có người: map không vẽ hình người nào, NPC do bộ chạy đặt bằng nhân vật theo mục `npc`.
- `nha-la` có thêm trường `ongKhoi` (vị trí ống khói so với neo); `neo` của khói bếp đặt dưới hình đúng bằng khoảng từ ống khói tới chân nhà, nên khói vẽ sau nhà mà nằm đúng ống khói.
- `neo` của xuồng cách đỉnh hình 14 ô để người đứng trên xuồng được vẽ sau xuồng.
- Mỗi mục có trường `nguon` ghi ảnh nguồn và số thứ tự vật.

Dữ liệu `du-lieu/ben-ong-ba.json` (README mục 4):

- `diDuoc`: một vùng liền (đất, cỏ, bến đá, cầu tre, ván, sàn 2 xuồng); lỗ là vườn rau, mương, ruộng, vũng; sau khi trừ hộp chặn của vật vẫn là một vùng liền.
- `nuoc`: `song` (gần bờ), `sau` (2 đa giác, giữa dòng trở ra, cách bờ bắc, cầu, bến quá 72 ô), `muong`, `ruong` (8 thửa), `vung`; không đa giác nào có lỗ.
- `camCau`: vũng trâu. Không có chỗ câu cố định.
- `spawn` (860, 560) giữa sân trước quán, quay xuống; `npc`: Ông Ba trước quầy quán, chú Tư Lưới ở chòi lưới, cụ Tám và cụ Chín hai bên chiếu cờ, bé Bin cạnh vũng trâu; kiểm bằng script: spawn, NPC, điểm xuất hiện ở cổng đều nằm trong vùng đi được và ngoài hộp chặn.
- `conVat`: đò ngang qua sông, đàn 4 vịt, trâu quanh vũng, gà và 2 gà con trên sân phơi, 2 cò trong ruộng, 2 chuồn chuồn; tốc độ nhân 1,5.
- `cong` (ngoài mẫu README): vùng chạm mép phải sang `ao-lang`, id `phai`, nay cao 95 ô (trước 87 ô) cho vừa lối chính.

## 2. Model cho từng vật

Mọi ảnh nguồn sinh bằng GPT Image 2 (`openai-codex/gpt-image-2` qua `generate_image`), có `02-asset-goc/nen-avatar-style-goc.webp` và ảnh không khí Bến Ông Ba v2 làm tham chiếu; lưu ở `cong-cu/map/nguon/`.

| Ảnh nguồn | Vật | Cỡ (ô) |
| --- | --- | --- |
| `gao-lon.webp` | cây gạo | 379x251 |
| `quan-lon.webp` | quán nước | 320x215 |
| `nha-la.webp` | nhà lá Ông Ba | 297x138 |
| `thuyen-3.webp` | xuồng (đò có người trong ảnh này không còn dùng) | 228x54 |
| `do-trong.webp` | đò ngang trống: sửa từ `thuyen-3.webp` bằng GPT Image 2, bỏ người chèo và 2 khách | 280x100 |
| `tre.webp` | 5 kiểu bụi tre | 87-176 rộng, 87-156 cao |
| `vuon.webp` | cây mít, chuối, đống rơm, chuồng gà | 129x94, 120x120, 65x74, 97x85 |
| `choi-dua.webp` | cây dừa, chòi vá lưới, giàn lưới, 2 trụ cổng, giếng | 82x75, 104x81, 65x47, 18-20x60, 54x63 |
| `rao-sen.webp` | rào tre dài, ngắn, lá sen có hoa, lục bình, bèo | 200x44, 95x43, 144x67, 137x63, 86x37 |
| `trang-tri-2.webp` | 4 loại bụi, cỏ lau, tảng đá, giỏ lờ, lá sen nhỏ, cụm đá, chó, cò | 43-91 rộng |
| `trau.webp` | trâu 2 khung | 92x50 |
| `do-vat-2.webp` (ảnh cũ) | lu nước, 2 ghế đẩu, chõng tre, 2 bảng gỗ, kẻng, cọc gỗ | 21-136 rộng |
| code | gà, gà con, vịt, chiếu cờ, gợn nước, khói, hoa gạo rơi, cờ phướn, chuồn chuồn | xem mục 1 |

## 3. Màu

- Không nối thêm màu nào: nền dùng 55 màu, vật dùng 56 màu, tất cả nằm trong `asset/bang-mau.json` (kiểm bằng script); alpha vật chỉ 0 hoặc 255.

## 4. Chỗ còn yếu

- Cỡ do AI quyết, không chỉnh được bằng co giãn: quán nước 320x215 to hơn mục tiêu 240x189 khoảng 1/3 bề ngang; cây gạo 379x251 rộng hơn mục tiêu 303x256 nhưng là cảnh biểu tượng nên để nổi bật; đò 280 ô và xuồng 228 ô dài hơn mức nhân 1,5.
- Đồ nhỏ lấy ảnh AI cũ ở ô gốc (ghế đẩu 33x26, kẻng 48x43, lu 36x41) vẫn hơi to so với người 57 ô.
- Cây dừa (82x75) thấp hơn mong muốn; cây mít và chuồng gà hơi to.
- Bố cục quanh quán nước lệch khỏi bản nhân 1,5 (cây gạo dời sát bến) vì vật mới to hơn; các khu khác giữ nguyên.
- Mảng nước sâu dùng `#0EA7EA`, khác nước nông vừa phải; nếu cần rõ hơn thì đổi sang tông sẫm hơn trong bảng.
- Chưa chạy trong bộ chạy của terminal Lập trình; mới kiểm định dạng JSON, file ảnh, cỡ mảnh nền, alpha, màu, điểm spawn và NPC bằng script.

## 5. Lượt làm thoáng (cho 20-30 người cùng lúc)

Người dùng chê "hơi nhiều chi tiết", "quá nhiều cây cối", 5-10 người vào là ngộp; muốn giảm chứ không xoá hết, map thoáng cho 20-30 người, không có hình người vẽ sẵn.
Cỡ map giữ 1504x864 ô (6 mảnh nền tối đa 512x512 ô): bớt vật và dồn ra rìa đã đủ chỗ, không cần nới.

Bỏ hình người:

- Soát cả 56 vật trong `vat.json` và nền: chỉ có `do-ngang` có người (người chèo đội nón và 2 khách), nền vẽ bằng code không có người.
- Đò ngang vẽ lại thành đò trống: sửa ảnh `thuyen-3.webp` bằng GPT Image 2 (bỏ 3 người, giữ mái lá, thúng rau, mái chèo gác ở đuôi), lưu `nguon/do-trong.webp`, bắt lưới và ánh xạ bảng màu như các vật khác (280x100 ô, trước 298x116).
- Xuồng neo vốn trống, con vật (trâu, gà, vịt, chó, cò, chuồn chuồn) giữ nguyên; NPC vẫn do bộ chạy đặt theo mục `npc`.

Số vật đặt trên map, trước và sau:

| Nhóm | Trước | Sau |
| --- | --- | --- |
| Bụi tre (lũy tre mép trên, hai bên) | 48 | 27 |
| Cây (gạo, mít, dừa, chuối) | 9 | 6 |
| Bụi hoa, bụi xanh | 6 | 3 |
| Cỏ lau (vật) | 3 | 2 |
| Cộng cây cối | 66 | 38 (bớt 42%) |
| Đồ nhỏ (ghế đẩu, lu, kẻng, chõng, cọc, giỏ lờ, tảng đá, rào ngắn, cờ phướn) | 16 | 9 (bớt 44%) |
| Công trình, bảng, khói, hoa gạo rơi, chó | 20 | 20 |
| Gợn nước động | 53 | 33 |
| Hình phẳng dán vào nền (sen, lục bình, bèo, cụm đá) | 13 | 7 |
| Tổng vật đặt trên map | 155 | 100 |

- Cây, tre dồn ra rìa và sau nhà: lũy tre mép trên còn một hàng thưa cộng 4 bụi hàng sau (sau nhà Ông Ba, sau quán), mỗi bên còn 4 bụi tre; vườn chuối cạnh vũng trâu còn 1 cây sát rìa phải.
- Trong vùng hay đi và đứng câu chỉ còn cây gạo, cây mít sau quán, 2 cây dừa ở hai đầu bờ sông, 1 bụi hoa giấy ở lối xuống cầu tre.
- Đồ nhỏ gom thành 3 cụm: quán nước (2 ghế đẩu, chõng tre, kẻng, trong dải ngồi trước quán, ngoài lối chính), sân nhà Ông Ba (lu nước, rào ngắn, cùng giếng, đống rơm, chuồng gà), bến (cờ phướn, 2 cọc buộc xuồng); bỏ giỏ lờ, tảng đá, cọc lẻ, rào ngắn ở vũng trâu.
- Giữ nguyên các cảnh có hồn: cây gạo và hoa rơi, chiếu cờ, chó ngủ, quán nước lá, nhà lá có khói bếp, bến đá bậc, đò, cầu tre, 2 xuồng, ruộng lúa có cò, trâu ở vũng.

Chi tiết nền (số đã vẽ, in ra khi chạy `dung_map.py`; mật độ khai báo ở `CHI_TIET`):

| Chi tiết | Trước | Sau |
| --- | --- | --- |
| Túm cỏ | 9456 | 5013 |
| Cụm hoa | 442 | 228 |
| Đốm sáng tối | 1356 | 649 |
| Bụi cỏ nhỏ | 518 | 255 |
| Hoa lẻ | 885 | 481 |
| Sỏi trên lối đất | 919 | 510 |
| Gạch gợn trên sông | 508 | 284 |
| Đốm bèo trên mương | 110 | 60 |
| Khóm cỏ lau ven sông | 27 | 13 |

- Giữ 3 tông cỏ, vệt lá cỏ, viền lối đất và mặt đứng bờ như cũ.

Sức chứa (đo bằng `do_suc_chua` trong `dung_map.py`, trên ô đứng được thật: vùng đi được trừ hộp chặn của vật và chỗ NPC đứng):

- Lối chính lùi xuống, chạy qua giữa sân, cách mặt quán một dải 50 ô để ghế đẩu, chõng nằm ngoài lối; lối rộng 96 ô, đo hẹp nhất 90 ô suốt từ sân nhà Ông Ba qua quán tới cổng phải (trước: ghế đẩu chắn ngay trên tim lối trước quán).
- Sân đất trống rộng trước quán và quanh spawn: trong vùng elip 500x230 ô quanh (860, 500) có 85769 ô sân đất trống (trước 42462 ô) và 87511 ô đứng được, đủ khoảng 40 người nếu mỗi người chiếm 46x46 ô.
- Bờ nước câu được (ô đứng được kề nước): bờ sông đất cỏ 987, bến đá 270, cầu tre 458, ván và sàn 2 xuồng 1012, mương 772, cộng 3499 ô không kể ruộng; bờ ruộng thêm 1996 ô.
- Đặt người câu cách nhau 46 ô dọc các bờ đó được 79 chỗ; tổng ô câu được (đứng được, chân cách mép nước không quá 30 ô) là 99901 ô.
- Cả vùng đi được trừ hộp chặn vẫn là một vùng liền (597250 ô); spawn (860, 560), 5 NPC và điểm xuất hiện ở cổng đều đứng được.
- Bờ câu đã vượt mức 1400 ô từ trước nên cầu tre và bến đá giữ cỡ cũ; thêm chỗ đứng là nhờ dọn vật có hộp chặn ở bờ (tảng đá, giỏ lờ, cọc lẻ).

Chỗ còn lo:

- Lũy tre mép trên còn một hàng nên lộ dải cỏ sẫm phía trên giữa các bụi; vẫn chặn được vì vùng đi được dừng ở y 141.
- Số bờ câu của ván và xuồng (1012 ô) tính cả viền sàn xuồng, đứng thật trên xuồng chỉ vài người; bờ đất liền (bờ sông, bến đá, cầu tre, mương) là 2487 ô.
- Thư viện vẫn giữ 56 vật (giỏ lờ, tảng đá, bụi dâm bụt, rào tre dài... không còn đặt ở Bến Ông Ba) để dùng cho Ao Làng, Bờ Sông.
- Chưa chạy trong bộ chạy (theo yêu cầu không chụp trình duyệt); định dạng JSON giữ nguyên khoá, id `ben-ong-ba` và cổng `phai` sang `ao-lang`, chỉ đổi toạ độ spawn và vùng cổng cao thêm.
