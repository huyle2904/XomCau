# Báo cáo xuất lại nhân vật theo lưới map

Nhân vật bản cũ (rig ghép mảnh, `src/nhan_vat_manh.py`) được xuất lại theo đúng cỡ ô pixel của map bản mới, để người và map chung một lưới.
Chưa commit, chưa push.

## 1. Đã làm gì

- Đặt `PIXEL = 1672 / 960` trong `src/nhan_vat_manh.py` (để nguyên phân số), tức 1 pixel nghệ thuật = 1 ô map 960x540 = khoảng 1,7417 px thế giới.
- Chạy lại `python src/nhan_vat_manh.py`: `03-asset-xu-ly/nhan-vat/manh/` (mảnh, đồ, mặt, ảnh cá trong cảnh, `rig.json`, ảnh chọn nhân vật) và `src/bang-mau-nhan-vat.npy` xuất lại.
- `rig.json` trường `"pixel"` = 1.7416666666666667 (đúng 1672/960); `"tiLe"` = 0.25974.
- Toạ độ góc mảnh và khớp nối vẫn là bội số của PIXEL: cả 773 toạ độ trong `rig.json` (x, y, khớp, bàn tay, đỉnh đầu, vùng tóc hiện dưới nón) chia PIXEL đều ra số nguyên.
- Thu về lưới vẫn là thu thẳng từ khung gốc về lưới nghệ thuật rồi vẽ mặt, họa tiết trên lưới, không vẽ to rồi thu nhỏ.

## 2. Cỡ mới

Đo trên ảnh ghép đứng yên từ `rig.json` (mỗi ô = 1 pixel nghệ thuật = 1 ô map).

| Bộ | Xuống (cũ, mới) | Trái (cũ, mới) | Lên (cũ, mới) |
| --- | --- | --- | --- |
| Nam, ba lỗ trắng | 67, 57 | 67, 58 | 67, 57 |
| Nữ, ba lỗ trắng (đuôi ngựa) | 69, 60 | 67, 58 | 69, 59 |
| Ông Ba, áo bà ba nâu | 67, 57 | 67, 58 | 67, 57 |
| Nữ, áo dài đỏ, khăn đóng | 66, 57 | 68, 59 | 66, 57 |
| Nam, đồ người nhện, mũ trùm | 61, 52 | 61, 52 | 61, 52 |
| Nữ, nón lá | 75, 65 | 77, 66 | 75, 64 |
| Nam, mũ tai bèo | 72, 62 | 76, 65 | 72, 62 |

- Nam hướng xuống đứng: cao 57 ô, rộng 35 ô (cũ 67 x 41).
- Mặt hướng xuống: lông mày 3 ô, mắt 4x5 có điểm sáng, má 4 ô, miệng cười chữ U rộng 4 ô; hướng trái: mắt 3x5.
- Số màu: bảng màu nhân vật 230 màu (bản cũ cũng 230); 128 file mảnh, đồ, mặt dùng 217 màu, không màu nào ngoài bảng, alpha chỉ 0 hoặc 255.

## 3. Chỗ đã sửa tay

- Mặt hướng xuống: ở cỡ 57 ô mắt cao 5 ô, má rộng 4 ô nằm ngay hàng đáy mắt và đè kín hàng đó, mắt chỉ còn khối 4x4 bẹt (bản 67 ô má chỉ đè một phần, mắt vẫn thấy cao 5 ô).
  - Đổi thứ tự trong `ve_mat_nghe_thuat`: vẽ má trước, mắt đè lên.
  - Góc mắt bo tròn trả lại ô bên dưới (má) thay vì đục lỗ trong suốt.
  - Kết quả: mắt trọn bầu dục 4x5, má ôm góc dưới ngoài mắt (2 ô ở hàng đáy mắt, 2 ô hàng dưới), giống dáng bản 67 ô.
- Đã soát từng ô lớp mặt bốn kiểu (bình thường, vui, ngạc nhiên, chớp mắt) hướng xuống và hướng trái:
  - Hai mắt bằng nhau, đối xứng (cột 1-4 và 13-16 trên lớp mặt rộng 18 ô); lông mày đối xứng.
  - Miệng không mất ở kiểu nào: cười chữ U 4 ô, vui mở miệng có lưỡi, ngạc nhiên miệng tròn 2x3 và mắt cao thêm 1 ô, chớp mắt là vạch 4 ô.
  - Hướng trái: mắt 3x5 có điểm sáng; miệng chỉ vẽ ở kiểu vui, ngạc nhiên như bản cũ; hướng lên không có mặt.
- Các phần sau soát ở cỡ mới và không phải sửa:
  - Tóc nam, tóc đuôi ngựa nữ (dây buộc đỏ còn rõ), tóc bạc và râu bạc Ông Ba.
  - Nón lá, mũ tai bèo, khăn đóng đỏ (sọc kim tuyến), mũ người nhện (mắt mặt nạ viền 1 ô, lưới toả).
  - Họa tiết `HoaTiet`: lưới nhện trên áo, tay, chân là các đường dọc, ngang 1 ô liền; hình nhện 5x5 trên ngực giữ đúng dáng; áo dài có viền cổ chéo kim tuyến liền, hoa chữ thập 3x3, viền gấu và cổ tay kim tuyến liền; áo bà ba có nẹp áo 1 ô liền với 3 khuy cách 3 hàng (bản 67 ô có 4 khuy).

## 4. Tư thế, khớp, trang

- Kiểm tư thế bằng chính `rig-nhan-vat.js` trong Chromium không giao diện, đo bằng số (không lưu ảnh):
  - 7 bộ đồ (nam, nữ, Ông Ba, áo dài khăn đóng, người nhện, nón lá, mũ tai bèo) x 3 hướng x 7 tư thế (dung, di, quang, cho, can, keo, gioCa) x 8 thời điểm = 1176 khung mỗi bản.
  - Đếm lỗ trong suốt kín (không thông ra ngoài) nằm cách khớp xương không quá 6 px thế giới.
  - Bản 67 ô: 113 trong 147 tổ hợp bộ đồ, hướng, tư thế có lỗ như vậy.
  - Bản 57 ô: chỉ 1 tổ hợp (nữ hướng trái, giơ cá, lúc 0,25 giây): 2 px thế giới giữa hai nét viền tay xa, nhỏ hơn 1 ô, do lấy mẫu nearest khi xoay mảnh.
- Trang 16 (`src/man-hinh/16-nhan-vat-ghep-manh.html`) và `choi.html` tải `rig.json` mới (HTTP 200), không lỗi JS, không lỗi hay cảnh báo console, không yêu cầu nào lỗi; đo bằng số, không chụp trình duyệt.

## 5. Ảnh duyệt

- `04-man-hinh/26-nhan-vat-luoi-map.png` dựng bằng PIL từ `rig.json` bản cũ (sao lưu tạm, đã xoá) và bản mới.
- 5 hàng: nam ba lỗ, nữ ba lỗ, Ông Ba áo bà ba nâu, nữ áo dài đỏ khăn đóng, nam đồ người nhện.
- Mỗi hàng 3 hướng, đứng và đi; mỗi hình là cặp bản 67 ô cũ cạnh bản 57 ô mới, phóng x4 NEAREST, ghi chiều cao từng hình.
- Tư thế đi là đỉnh bước: xoay từng xương quanh khớp với đúng góc của `capNhat` trong `rig-nhan-vat.js` (hướng trái: chân 24 độ, tay 20 độ; hướng xuống, lên: chân nhấc 1 ô, tay 7 độ), xoay trên lưới nghệ thuật.
- Thêm một ô đặt 5 nhân vật mới lên một góc nền map thật (`ban-moi/asset/map/nen-1-0.png`, chỉ đọc) phóng x2, kèm một góc phóng x6: ô pixel của người và của cỏ, lối đất bằng nhau.

## 6. Chỗ còn lo

- Mặt ít ô hơn đúng như người dùng chọn: lông mày 3 ô (cũ 4), mắt hướng trái 3x5 (cũ 3x6), má ít ô hơn; hồn mặt giữ được nhưng khi phóng to sẽ thấy nét đơn giản hơn bản 67 ô.
- Áo bà ba còn 3 khuy (cũ 4) vì mảnh thân áo thấp đi 2 hàng (17 so với 19 ô); khuy trên cùng hướng xuống bị râu Ông Ba che như bản cũ.
- Khi game vẽ 1 pixel nhân vật = 1 ô map, góc xoay lẻ của tay chân lúc đi, quăng, kéo sẽ làm mép mảnh lởm chởm 1 ô; ảnh duyệt chỉ mô phỏng xoay trên lưới nghệ thuật, cần xem trong game khi Lập trình ghép xong.
- Lỗ 2 px thế giới ở tay xa khi giơ cá hướng trái (mục 4), nhỏ hơn 1 ô, chỉ thoáng qua.
- Người nhện cao 52 ô (mũ trùm ôm sát đầu), thấp hơn người thường 5 ô, như tỉ lệ bản cũ (61 so với 67).
- Bảng màu nhân vật lập lại mỗi lần chạy nên vài tông có thể lệch nhẹ so với bản 67 ô; muốn quay về bản cũ chỉ cần đặt lại `PIXEL = 1.5` và chạy lại script.
