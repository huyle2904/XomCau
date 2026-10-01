# Bộ chạy game bản mới: báo cáo của terminal Lập trình (lưới 960x540)

Mở chơi: `http://127.0.0.1:8765/ban-moi/` (thêm `?dev=1` để hiện lớp gỡ lỗi, `?tam=1` để ép dùng dữ liệu tạm).
Bản cũ giữ nguyên ở `choi.html`; góc trên trái bản mới có nút "So với bản cũ".
Lần chạy cuối dùng toàn bộ dữ liệu thật: map Bến Ông Ba 1504x864 ô của Vẽ map, nhân vật A và cá của Vẽ sinh vật.

## 1. Lưới và luật (theo README mục 1, 5)

- Mọi hằng lưới, luật nằm ở một chỗ: `src/luat.js`.
  - Khung gốc `KHUNG` 960x540 ô.
  - Tốc độ đi `TOC_DO` 126 ô/giây.
  - Câu được khi chân cách nước không quá `TAM_CAU` 30 ô.
  - Phao rơi cách chân `QUANG_GAN`-`QUANG_XA` 36-96 ô.
  - Hộp chân va chạm ±6 ô ngang, ±3 ô dọc (bằng ±11, ±5 px bản cũ); ô lưới tìm đường 6 ô.
- Không còn số 640x360, 38 ô, 20 ô, 84 ô/giây trong bộ chạy; cỡ khung, neo, điểm đầu, nón, cá đều đọc từ JSON.
- Số đo hiệu ứng (cung bay phao 39 ô, cá 45 ô, phao nhấp 3 ô, chìm 5 ô, dây võng 15 ô) viết thẳng theo lưới mới ở đầu `src/cau-ca.js`.
- Phao 10x14 ô, bong bóng "!" 13x17 ô, gợn nước 4 khung vòng elip, đều vẽ lại ở cỡ mới.

## 2. Cách vẽ và cách tính s

- Pixi vẽ vào canvas cỡ ô (1 pixel canvas = 1 ô), CSS phóng đúng `s` px thiết bị mỗi ô, `image-rendering: pixelated`, đặt ở góc (0, 0).
- `s = max(1, round(min(Wd / 960, Hd / 540)), ceil(max(Wd / rộng map, Hd / cao map)))` (README mục 1, Wd, Hd là px thiết bị của khung trình duyệt); khung ô `ceil(Wd / s) x ceil(Hd / s)`; tính lại khi đổi cỡ cửa sổ, đổi DPR (và theo cỡ map của cảnh đang chạy).
  Làm tròn chứ không lấy sàn nên cửa sổ cỡ vừa vẫn x2; vế thứ ba bảo đảm khung nhìn không bao giờ rộng hơn map, nên không còn dải nền quanh map.
- Texture nearest, `roundPixels`, toạ độ vẽ và camera làm tròn ô; chỉ lật ngang bằng `scale.x = -1`.
- Camera nhắm giữa thân người (nửa chiều cao khung trên chân), luôn kẹp trong map (khung nhìn không lớn hơn map nên không còn nhánh đặt giữa).
- GUI dùng lớp có sẵn ở `gui-pixel.css`; `#gui` zoom sao cho 1 pixel nghệ thuật GUI là `g` px thiết bị nguyên (`g = round(2 x DPR x kẹp(cao CSS / 800, 0,8, 1,6))`), độc lập với `s` của cảnh.

Đo ngày 01/10 trên map thật 1504x864 ô; "camera ở góc" là toạ độ camera khi đứng sát góc phải dưới của map, bằng đúng `rộng map - khung` và `cao map - khung`, tức không có dải nền.

| Màn | DPR | px thiết bị | s | Khung ô | Camera ở góc | g (GUI) | Khối lệch (đi, kéo) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1920x970 | 1,25 | 2400x1213 | 2 | 1200x607 | 304, 257 | 3 | 0, 0 |
| 1568x712 | 1,25 | 1960x890 | 2 | 980x445 | 524, 419 | 2 | 0, 0 |
| 1366x657 | 1 | 1366x657 | 1 | 1366x657 | 138, 207 | 2 | 0, 0 |
| 1280x720 | 1,5 | 1920x1080 | 2 | 960x540 | 544, 324 | 3 | 0, 0 |
| 844x390 (iPhone 13 ngang) | 3 | 2532x1170 | 2 | 1266x585 | 238, 279 | 5 | 0, 0 |

- Cả 5 cỡ: 0 lỗi JS, 0 request hỏng của trang; đi, quăng, kéo, thẻ kết quả chạy bình thường ở bờ sông.
- Cỡ DPR 1,5 đo bằng Chrome riêng chạy `--force-device-scale-factor=1.5`, vì trình duyệt kiểm thử dùng chung luôn ép DPR 1,25 và ảnh chụp có hệ số phóng của CDP bị lấy mẫu lại (không dùng để đo khối).

## 3. Nhân vật (README mục 4)

- `dauLienThan`: không vẽ lớp đầu; đỉnh đầu, chỗ giơ cá, hộp thân để mờ vật lấy từ ô có màu thật của từng khung.
- Không có `doiMau`: không đổi màu, nút "Đổi đồ" ẩn; thiếu đầu nam, nữ riêng thì nút "Nam, Nữ" ẩn.
  Có `doiMau` thì vẫn chạy định dạng 7 vùng, món có trường `o` như trước.
- Chọn khung: đúng hướng và tư thế; tư thế thiếu ở hướng đó thì lấy tư thế đó của hướng `xuong`; rồi tư thế `dung`.
  Hướng phải là lật hướng trái; khi lấy khung `xuong` thay cho hướng thiếu thì không lật.
- `npc.<id>` có bộ khung riêng (`file`, `o`, `neo`, `dauLienThan`, `huong`) thì dựng bộ riêng, mượn thư viện nón của nhân vật chính (`non` là id); không có thì dùng thân chung với `dau`, `non`, `mau`.
- Khung không có `ngonCan` thì bộ chạy vẽ cần tạm 1 ô từ mép thân phía quay mặt; nhân vật A thật có `ngonCan` ở các tư thế câu nên không cần tới.
- Khung không có `tayCa` thì giơ cá ngay trên đỉnh đầu.
- Bước đi theo quãng đường: mỗi khung `di` ứng với `126 / fps` ô.

## 4. Câu cá (README mục 5)

- Nước câu được = nước trừ chỗ đi được (cầu, bến), trừ `camCau`, trừ hộp chặn vật; khoảng cách tới nước tính một lần khi vào map.
- Mới: nước nằm dưới hình vật có neo trên nước (đò, xuồng, lá sen) vẫn tính là gần nước nhưng phao không rơi vào, để phao không bị vật che.
- Bấm, chạm lên nước ở xa: đi ra chỗ đứng gần nhất cách nước không quá 27 ô cạnh điểm bấm rồi quăng về phía điểm bấm.
- Kiểu nước chưa con cá nào khai báo thì lấy cả nhóm cá của map.

## 5. Dữ liệu tạm

- `src/tam/tao-du-lieu-tam.py` sinh lại ở lưới mới: map 1512x864 ô (sông, ao, mương, 2 ruộng, giếng `camCau`, bến, cầu tre, đò), nhân vật 72x84 ô `dauLienThan`, không `doiMau`, hướng trái và lên chỉ có đứng, đi, NPC Ông Ba có bộ khung riêng, 14 cá 21-36 ô.
- Hình mô tả theo đơn vị cũ, vẽ thẳng ở lưới mới (nhân 1,5), viền 1 ô thêm sau, nên viền vẫn đúng 1 ô.
- Bộ chạy đọc file thật trong `du-lieu/` nếu có, thiếu file nào thì lấy file tạm đó; `?tam=1` ép toàn bộ tạm, `?tam=map,nhanVat,ca` ép từng phần.
- Chỗ đứng đã lưu chỉ dùng lại khi đúng map và đúng cỡ map (`S.map`); đổi map thì về `spawn`.

## 6. Kiểm tra đã chạy

- Chrome headless ở 5 cỡ của bảng mục 2 (844x390 DPR 3 giả lập iPhone 13 ngang, chạm).
- Dữ liệu tạm (`?tam=1`), nhân vật thật trên map tạm (`?tam=map`), toàn bộ dữ liệu thật: 0 lỗi JS, 0 request hỏng.
- Đi bằng tìm đường tới 12 điểm ngẫu nhiên trên map tạm và 12 điểm trên map thật: tới đủ.
- Câu trọn vòng (quăng, chờ, cắn, giật, kéo, giơ cá, thẻ) ở các chỗ bờ chọn tự động.
  - Map tạm: 12 chỗ, nước `song`, `ao`, `muong`, `ruong`, quay mặt ban đầu lần lượt lên, trái, phải, xuống.
  - Map thật: 9 chỗ, nước `song`, `muong`, `ruong`.
  - Vài chỗ bờ mương quăng sang ruộng sau mương: phao rơi 36-96 ô nên vượt qua mương hẹp, đúng luật mục 5.
- Soi khối ô trên ảnh chụp px thiết bị, vùng nhân vật đang đi và đang kéo, dữ liệu thật: 0 khối lệch ở cả 5 cỡ (mọi ô là khối s x s đều màu).
  Ảnh phóng nearest x6: `xem/may-soi-di-*.png`, `xem/may-soi-keo-*.png`; ảnh cả màn khi đứng sát góc map ở 1568x712: `xem/may-man-goc-1568x712-dpr1.25.png`.
- GUI: mọi `img.px` và chữ `data-px` hiện đúng bội số nguyên ở cả 3 màn; thẻ kết quả trên điện thoại ngang không bị cắt (`xem/may-the-ket-qua-844x390-dpr3.png`).

## 7. Chỗ còn thiếu, cần quyết

- Đã xử lý: viền nền quanh map ở 1568x712 (trước đây `s = 1`) nay hết, `s = 2` theo công thức mới của README.
- Map thật dùng id NPC `chu-tu-luoi`, `cu-chin` khớp `nhan-vat.json`; map tạm dùng `tu-luoi` nên NPC đó mặc thân nhân vật chính, chỉ ảnh hưởng chạy tạm.
- Chưa làm: cổng, chuyển map (`cong` của map), chợ, sổ cá, mồi, người câu giả, chat (ngoài phạm vi việc này).
