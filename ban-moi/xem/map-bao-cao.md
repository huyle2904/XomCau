# Map Bến Ông Ba v2 ở lưới 960x540: báo cáo

Ảnh duyệt: `map-toan-canh.png` (cả map x1, 1504x864), `map-goc-x2.png` (khung 960x540 quanh quán nước, x2), `map-va-cham.png` (soi dữ liệu x1: vàng là đi được, xanh nhạt là `song`, xanh đậm là `sau`, xanh ngọc là `muong`, xanh lá là `ruong`, nâu là `vung`, đỏ là hộp chặn, tím là cổng).
Khung mẫu đã duyệt trước đó: `map-mau-x2.png`.

## 1. Cách dựng

- Chạy lại: trong `ban-moi/cong-cu/map/` chạy `python dung_vat.py` rồi `python dung_map.py` (khoảng 25 giây, ghi đè đầu ra).
- Map 1504x864 ô (bố cục map 640x360 cũ nhân 1,5); nền cắt 6 mảnh tối đa 512x512 ô.
- Người cao khoảng 57 ô; lối chính rộng 90 ô, các nhánh 84-86 ô; cầu tre rộng 52 ô, đầu chữ T 100 ô; bến đá 150-198 ô; ván xuống xuồng 50 ô.
- Bố cục giữ như bản cũ nhân 1,5, trừ vùng quanh quán nước: vật mới to hơn nên cây gạo dời xuống sát bến đá (đúng như ảnh không khí), chiếu cờ đặt ngay dưới gốc gạo bên bờ sông, chuồng gà sang mép sân phơi, vườn rau, đống rơm, cây mít xếp lại phía trên.
- Mép map chặn bằng cảnh: lũy tre hai hàng so le mép trên, bụi tre hai bên, sông và bụi rậm bờ bên kia mép dưới.

Nền (vẽ thẳng trên lưới bằng code, như khung mẫu):

- Cỏ 3 tông, vệt lá, túm cỏ theo ô 16x16, cụm hoa, đốm sáng tối 3-5 ô, bụi lá nhỏ chân sẫm ngọn sáng (có bụi có hoa), hoa lẻ.
- Lối đất mép cong, viền tối 1 ô, sỏi; sân phơi có 3 chiếu thóc.
- Bến đá: sân đá trên, 4 bậc mỗi bậc rộng thêm 6 ô mỗi bên, mép bậc bắt sáng, mặt đứng tối dần xuống chân, mạch đá, rêu dày dần ở bậc dưới, bậc cuối ngập nước.
- Ruộng: hàng lúa non dày (ngọn sáng, kẽ sẫm, chân chìm nước), giữa các hàng lộ dải nước nông có ánh sáng; bờ ruộng rộng 12 ô là cỏ có lối đất mòn ở giữa.
- Sông: nông sáng sát bờ, mặt đứng bờ đất, gạch gợn trắng; vùng sâu tô đúng bằng mặt nạ `sau` của JSON, có viền 1 ô sáng ở ranh.
- Mương có bèo, vũng trâu màu bùn; lá sen có hoa, lục bình, bèo tấm, cụm đá là hình AI dán thẳng vào nền.
- Bóng đổ của vật là elip tối một bậc màu nền.

Vật (`asset/map/vat.png` 2048x390 + `vat.json`, 56 mục; map đặt 155 vật):

- Ảnh AI bắt lưới riêng từng vật ở đúng ô gốc của AI (`tach_vat.py`, `perfect_pixel`), xoá nền, alpha cứng, ánh xạ bảng màu chung, viền ngoài 1 ô `#3F2E2B`; không phóng to, không co giãn hình đã bắt lưới.
- Hoạt ảnh vẽ code ở cỡ mới: gợn nước 3 kiểu lệch nhịp (12x3, 4 khung), khói bếp (26x54, 4 khung), hoa gạo rơi (32x56, 8 khung), cờ phướn (32x62, 3 khung), chuồn chuồn (15x9, 2 khung).
- Con vật: trâu 92x50 (2 khung AI, đứng và gặm cỏ); gà 18x15, gà con 9x8, vịt 22x12 vẽ thẳng trên lưới bằng code (AI vẽ gà to gấp đôi tỉ lệ dù đã ghi cỡ); vịt 2 khung cùng dáng, khung 2 chỉ cúi đầu 1 ô; chó ngủ và cò lấy hình AI, khung 2 là khung "thở" vẽ code (nửa trên nâng 1 ô).
- Đò ngang có người chèo và 2 khách có mặt rõ (mắt, má hồng).
- `nha-la` có thêm trường `ongKhoi` (vị trí ống khói so với neo); `neo` của khói bếp đặt dưới hình đúng bằng khoảng từ ống khói tới chân nhà, nên khói vẽ sau nhà mà nằm đúng ống khói.
- `neo` của xuồng cách đỉnh hình 14 ô để người đứng trên xuồng được vẽ sau xuồng.
- Mỗi mục có trường `nguon` ghi ảnh nguồn và số thứ tự vật.

Dữ liệu `du-lieu/ben-ong-ba.json` (README mục 4):

- `diDuoc`: một vùng liền (đất, cỏ, bến đá, cầu tre, ván, sàn 2 xuồng); lỗ là vườn rau, mương, ruộng, vũng; sau khi trừ hộp chặn của vật vẫn là một vùng liền.
- `nuoc`: `song` (gần bờ), `sau` (2 đa giác, giữa dòng trở ra, cách bờ bắc, cầu, bến quá 72 ô), `muong`, `ruong` (8 thửa), `vung`; không đa giác nào có lỗ.
- `camCau`: vũng trâu. Không có chỗ câu cố định.
- `spawn` (804, 560) trên lối xuống bến, quay xuống; `npc`: Ông Ba trước quầy quán, chú Tư Lưới ở chòi lưới, cụ Tám và cụ Chín hai bên chiếu cờ, bé Bin cạnh vũng trâu; kiểm bằng script: spawn, NPC, điểm xuất hiện ở cổng đều nằm trong vùng đi được và ngoài hộp chặn.
- `conVat`: đò ngang qua sông, đàn 4 vịt, trâu quanh vũng, gà và 2 gà con trên sân phơi, 2 cò trong ruộng, 2 chuồn chuồn; tốc độ nhân 1,5.
- `cong` (ngoài mẫu README): vùng chạm mép phải sang `ao-lang`.

## 2. Model cho từng vật

Mọi ảnh nguồn sinh bằng GPT Image 2 (`openai-codex/gpt-image-2` qua `generate_image`), có `02-asset-goc/nen-avatar-style-goc.webp` và ảnh không khí Bến Ông Ba v2 làm tham chiếu; lưu ở `cong-cu/map/nguon/`.

| Ảnh nguồn | Vật | Cỡ (ô) |
| --- | --- | --- |
| `gao-lon.webp` | cây gạo | 379x251 |
| `quan-lon.webp` | quán nước | 320x215 |
| `nha-la.webp` | nhà lá Ông Ba | 297x138 |
| `thuyen-3.webp` | đò ngang có người, xuồng | 298x116, 228x54 |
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

- Cỡ do AI quyết, không chỉnh được bằng co giãn: quán nước 320x215 to hơn mục tiêu 240x189 khoảng 1/3 bề ngang; cây gạo 379x251 rộng hơn mục tiêu 303x256 nhưng là cảnh biểu tượng nên để nổi bật; đò 298 ô và xuồng 228 ô dài hơn mức nhân 1,5 nhưng hợp với người trên đò.
- Đồ nhỏ lấy ảnh AI cũ ở ô gốc (ghế đẩu 33x26, kẻng 48x43, lu 36x41) vẫn hơi to so với người 57 ô.
- Cây dừa (82x75) thấp hơn mong muốn; cây mít và chuồng gà hơi to.
- Bố cục quanh quán nước lệch khỏi bản nhân 1,5 (cây gạo dời sát bến) vì vật mới to hơn; các khu khác giữ nguyên.
- Mảng nước sâu dùng `#0EA7EA`, khác nước nông vừa phải; nếu cần rõ hơn thì đổi sang tông sẫm hơn trong bảng.
- Chưa chạy trong bộ chạy của terminal Lập trình; mới kiểm định dạng JSON, file ảnh, cỡ mảnh nền, alpha, màu, điểm spawn và NPC bằng script.
