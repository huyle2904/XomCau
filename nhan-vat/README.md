# Nhân vật

Nhân vật người chơi và NPC là một rig ghép mảnh: một thân chung, mọi tóc, áo, quần, dép, nón là lớp riêng gắn vào xương.
Nhân vật là diễn viên mềm (`AGENTS.md` mục 3, 4): mảnh giữ đúng nét, màu, alpha của ảnh gốc `nguon/goc/*.png`, không thu về lưới, không ép bảng màu.
Người dùng chốt bộ mềm sau khi chơi thử: bộ pixel thu về lưới map (1 pixel nhân vật = 1 ô) bị mờ, răng cưa, lệch nét với ảnh gốc, đã bỏ.
Game vẽ rig bằng `game/rig-nhan-vat.js` (PixiJS), đọc `nhan-vat/anh/rig.json`, lọc tuyến tính có mipmap.

## Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `anh/rig.json` | Rig: xương, thứ tự vẽ, đồ theo ô và theo xương, mặt, danh mục tủ đồ, bộ đồ mặc định, sinh vật trong cảnh. |
| `anh/than/<hướng>-<xương>.png` | Thân nền: đầu trọc, thân trần mặc quần lót, chân trần. |
| `anh/do/<ô>/<món>-<hướng>-<xương>.png` | Tóc, áo, quần, dép, nón theo từng xương. |
| `anh/mat/<hướng>-<biểu cảm>.png` | Lớp mặt: bình thường, vui, ngạc nhiên, chớp mắt (hướng lên không có mặt). |
| `anh/xem-nam.png`, `anh/xem-nu.png` | Ảnh chọn nhân vật (hướng xuống, gấp 2 cỡ thế giới), ghép đúng luật của rig. |
| `nguon/goc/<giới>-<hướng>.png` | Khung gốc 350x395, neo chân giữa đáy, đã nâng vùng tối; thân, mặt, đồ mặc định lấy từ đây. Ảnh chuẩn nhân vật. |
| `nguon/sheet-nhan-vat-4-huong.webp` | Sheet AI 2 hàng (nam, nữ) x 4 cột (xuống, trái, phải, lên), nguồn của `nguon/goc/`. |
| `nguon/sheet-non.webp`, `nguon/sheet-khan-dong.webp` | Nón lá, mũ tai bèo, khăn đóng; mỗi hàng 3 cột (xuống, trái, lên). |
| `cong-cu/nhan_vat_manh.py` | Lệnh dựng mảnh, mặt, đồ, rig.json, ảnh chọn nhân vật, ảnh duyệt chuẩn. |
| `xem/16-nhan-vat-ghep-manh.html` | Trang thử: đi 4 hướng, câu, đổi đồ, đổi biểu cảm, soi x1 đến x3. |
| `xem/nhan-vat-chuan.png` | Ảnh duyệt chuẩn: 6 bộ đồ (nam, nữ, nón lá, áo dài và khăn đóng, mũ tai bèo, Ông Ba) x 4 hướng đúng cỡ trong game (2 px mỗi ô map), và nam, nữ 4 hướng phóng to (1 px ảnh mảnh = 1 px). |

## Định dạng `anh/rig.json`

- `"mem": true`: rig diễn viên mềm.
- `"tiLeAnh"`: px thế giới cho mỗi px ảnh mảnh (0,25974; người nam hướng xuống cao 385 px ảnh = 100 px thế giới, khoảng 57 ô map). Rig vẽ sprite mảnh co đúng chừng đó lần.
- Toạ độ (góc mảnh, khớp, bàn tay, đỉnh đầu, `tocHien`) là px thế giới từ điểm neo chân, y hướng xuống, làm tròn 4 chữ số; hướng phải là lật hướng trái lúc chạy.
- `huong.<hướng>.xuong`: xương `than`, `dau`, `tayA`, `tayB`, `chanA`, `chanB` (hướng trái: `tayGan`, `tayXa`, `chanGan`, `chanXa`, thêm `thanSau` cho tà áo sau), mỗi xương có ảnh nền, khớp, x, y.
- `huong.<hướng>.do.<ô>.<món>`: mảnh theo xương; `che` là các ô bị che khi mặc, `anNen` là xương bị ẩn ảnh nền, nón có `tocHien` (vùng tóc hiện dưới vành, đa giác bậc thang theo px khung gốc).
- `tuDo` là danh mục tủ đồ theo ô (toc, ao, quan, dep, non), `macDinh` là bộ đồ mặc định nam, nữ.
- `ca.<id>`: sinh vật trong cảnh (giơ trên đầu khi câu được, NPC câu), mọi sinh vật trong `sinh-vat/du-lieu.json`: `anh` là tên file `<id>.png` trong `sinh-vat/anh/canh/` (diễn viên mềm, dựng bởi `sinh-vat/cong-cu/xuat_the.py`), `ten`, `cm` (rác là `[0, 0]`), `rong` (rộng trong cảnh, px thế giới, `dung.rongCanh`). Game co ảnh về đúng `rong`.

## Dựng lại

- `python nhan-vat/cong-cu/nhan_vat_manh.py`: xoá rồi tạo lại `nhan-vat/anh/` và ghi lại `xem/nhan-vat-chuan.png` (khoảng 20 giây).
- Lúc chạy, các trang đọc rig có thể lỗi tải vài giây; chạy xong tải lại trang.
- Khung gốc chỉ phải dựng lại khi đổi sheet AI: `python cong-cu-chung/nhan_vat_4_huong.py nhan-vat/nguon/sheet-nhan-vat-4-huong.webp nhan-vat/nguon`.
- Ảnh sinh vật trong cảnh không dựng ở đây: `python sinh-vat/cong-cu/xuat_the.py` (xem `sinh-vat/README.md`).

## Cách dựng mảnh

- Tách mảnh, khớp nối, vá chỗ khuất (cổ dưới đầu, đầu đùi dưới quần, lưng dưới cánh tay ở hướng nghiêng) và viền chung 4 px giữa hai mảnh để xoay không hở khớp; chi tiết ở đầu `nhan_vat_manh.py`.
- Mép mảnh: dải 5 px (`VIEN_MANH`) sát mép ngoài, chỗ cắt qua màu sáng (tà áo dài, cổ tay áo, mũ trùm) chuyển dần về nâu `#3F2E2B` như nét viền gốc; chỗ đã tối (nét viền gốc) giữ nguyên; trừ chỗ nối liền mảnh khác (đầu nối cổ, quần nối dưới áo). Px trong suốt mang màu px đặc gần nhất nên lọc tuyến tính không lem viền sáng.
- Mặt: biểu cảm bình thường dán lại đúng mắt, lông mày, má, miệng gốc vào chỗ đã vá da trên đầu nền; vui (mắt cười, miệng mở có lưỡi), ngạc nhiên (lông mày nhướn, mắt gốc kéo cao thêm 1/5, miệng tròn), chớp mắt (vạch ngang bo tròn, giữ miệng gốc) vẽ mịn ở 4 lần độ phân giải khung gốc rồi thu về (`mat_mem`).
- Họa tiết (lưới nhện, hình nhện, mắt mặt nạ, viền kim tuyến, viền tà, khuy, đường may, ranh vải) vẽ bằng `HoaTiet`: lưới mịn 4 ô mỗi px khung gốc, mỗi nét nới thành nét tròn dày 4,5 px (`NET_HOA`, cỡ nét mảnh của ảnh gốc) rồi thu về theo tỉ lệ phủ nên khử răng cưa; cỡ hình (nhện 5x5, hoa chữ thập 3x3) và khoảng cách khuy đo bằng ô map (`O_MAP`).
- Nón giữ alpha mềm của mép khi co về cỡ đầu.

## Thêm món đồ

- Đổi màu vải của đồ gốc: thêm một dòng vào `AO`, `QUAN` hoặc `DEP` (tên, màu vải; `None` giữ màu gốc; 2 màu là sọc ngang).
- Nón mới: vẽ sheet 3 cột (xuống, trái, lên) như `sheet-non.webp` vào `nguon/`, thêm dòng vào `NON` (sheet, ô theo hướng, hệ số rộng so với tóc, đáy vành theo hướng) và `SO_HANG_SHEET_NON`.
- Tóc từ sprite gốc: `TOC` (tên, lấy từ sprite nam hay nữ).
- Đồ vẽ bằng code (áo dài đỏ, đồ người nhện, mũ người nhện, áo bà ba, quần dài, tóc Ông Ba): thêm dòng vào `DO_VE` (tên, ô, các ô bị che, xương ẩn nền) và một hàm trả về ảnh, mặt nạ và hàm họa tiết cho từng xương, rồi gọi trong `xu_ly`.
- `tuDo` sinh tự động từ các bảng trên; muốn đổi bộ đồ mặc định thì sửa `MAC_DINH`.

## Luật riêng

- Giữ nét, màu, alpha của ảnh gốc; không thu về lưới, không ép bảng màu, không đen tuyền (vùng tối nâng về nâu than).
- Mặt bình thường là nét mặt ảnh gốc; biểu cảm khác, họa tiết vẽ ở độ phân giải khung gốc, khử răng cưa, nét dày cỡ nét viền gốc.
- Mỗi mảnh giữ thêm viền chung 4 px ở khung gốc để xoay không hở khớp.

## Chỗ còn yếu

- Chỗ cắt mảnh (vai, cổ tay áo, mép tà) có viền nâu 5 px, ảnh gốc không có nét đó; khi tay xoay vẫn thấy mép cắt.
- Hoa văn chữ thập trên tà áo dài thành hình thoi nhỏ (nét nối tâm các ô kề chéo); khuy áo bà ba cùng bề dày với nẹp.
- Mắt ngạc nhiên là mắt gốc kéo cao, không vẽ mới; hướng nghiêng không có miệng gốc nên mặt bình thường hướng trái không có miệng (như ảnh gốc).
- Lúc giơ cá hướng trái có lỗ 2 px thế giới ở tay xa, chỉ thoáng qua.
- Người nhện thấp hơn người thường (mũ trùm ôm sát đầu).
- NPC chưa có tư thế riêng (rót chè, vá lưới, đánh cờ, chăn trâu); chỉ có 7 tư thế: dung, di, quang, cho, can, keo, gioCa.
- Trang thử `xem/` vẽ canvas theo lưới pixel của nền (ít nhất độ phân giải thiết bị) rồi để trình duyệt co về khung, nên nhân vật hơi mềm hơn trong game một chút.
