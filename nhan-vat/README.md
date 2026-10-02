# Nhân vật

Nhân vật người chơi và NPC là một rig ghép mảnh: một thân chung, mọi tóc, áo, quần, dép, nón là lớp riêng gắn vào xương.
Game vẽ rig bằng `game/rig-nhan-vat.js` (PixiJS), đọc `nhan-vat/anh/rig.json`.

## Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `anh/rig.json` | Rig: xương, thứ tự vẽ, đồ theo ô và theo xương, mặt, danh mục tủ đồ, bộ đồ mặc định, sinh vật trong cảnh. |
| `anh/than/<hướng>-<xương>.png` | Thân nền: đầu trọc, thân trần mặc quần lót, chân trần. |
| `anh/do/<ô>/<món>-<hướng>-<xương>.png` | Tóc, áo, quần, dép, nón theo từng xương. |
| `anh/mat/<hướng>-<biểu cảm>.png` | Lớp mặt: bình thường, vui, ngạc nhiên, chớp mắt (hướng lên không có mặt). |
| `anh/xem-nam.png`, `anh/xem-nu.png` | Ảnh chọn nhân vật, ghép đúng luật của rig. |
| `nguon/goc/<giới>-<hướng>.png` | Khung gốc 350x395, neo chân giữa đáy, đã nâng vùng tối; thân, mặt, đồ mặc định lấy từ đây. |
| `nguon/sheet-nhan-vat-4-huong.webp` | Sheet AI 2 hàng (nam, nữ) x 4 cột (xuống, trái, phải, lên), nguồn của `nguon/goc/`. |
| `nguon/sheet-non.webp`, `nguon/sheet-khan-dong.webp` | Nón lá, mũ tai bèo, khăn đóng; mỗi hàng 3 cột (xuống, trái, lên). |
| `cong-cu/nhan_vat_manh.py` | Lệnh dựng mảnh, mặt, đồ, rig.json, sinh vật trong cảnh. |
| `cong-cu/bang-mau-nhan-vat.npy` | Bảng màu nhân vật (ghi lại sau mỗi lần dựng, khoảng 230 màu). |
| `xem/16-nhan-vat-ghep-manh.html` | Trang thử: đi 4 hướng, câu, đổi đồ, đổi biểu cảm. |
| `xem/26-nhan-vat-luoi-map.png` | Ảnh duyệt chuẩn: nhân vật và trang phục trên lưới map. |

## Lưới pixel, rig

- `PIXEL = 1672 / 960` trong `nhan_vat_manh.py`: 1 pixel nghệ thuật = 1 ô của map 960x540 (khoảng 1,7417 px thế giới).
- Nam hướng xuống cao 57 ô, rộng 35 ô; nữ 60 ô (đuôi ngựa), mũ người nhện 52 ô, nón lá 65 ô.
- Ảnh mảnh ghi ở đúng cỡ nghệ thuật; `rig.json` có trường `"pixel"` để rig vẽ phóng đúng chừng đó lần (nearest).
- Toạ độ trong `rig.json` tính bằng px thế giới từ điểm neo chân, y hướng xuống; mọi góc mảnh và khớp nối là bội số của PIXEL.
- Hướng phải là lật hướng trái lúc chạy.
- `huong.<hướng>.xuong`: xương `than`, `dau`, `tayA`, `tayB`, `chanA`, `chanB` (hướng trái: `tayGan`, `tayXa`, `chanGan`, `chanXa`, thêm `thanSau` cho tà áo sau), mỗi xương có ảnh nền, khớp, x, y.
- `huong.<hướng>.do.<ô>.<món>`: mảnh theo xương; `che` là các ô bị che khi mặc, `anNen` là xương bị ẩn ảnh nền, nón có `tocHien` (vùng tóc hiện dưới vành).
- `tuDo` là danh mục tủ đồ theo ô (toc, ao, quan, dep, non), `macDinh` là bộ đồ mặc định nam, nữ.
- `ca.<id>`: sinh vật trong cảnh (giơ trên đầu khi câu được, NPC câu): `anh` là tên file `<id>.png` trong `sinh-vat/anh/canh/`, `ten`, `cm` (rác là `[0, 0]`), lấy từ `sinh-vat/du-lieu.json`.

## Dựng lại

- `python nhan-vat/cong-cu/nhan_vat_manh.py`: xoá rồi tạo lại `nhan-vat/anh/` và `sinh-vat/anh/canh/` (khoảng 40 giây).
- Lúc chạy, các trang đọc rig có thể lỗi tải vài giây; chạy xong tải lại trang.
- Khung gốc chỉ phải dựng lại khi đổi sheet AI: `python cong-cu-chung/nhan_vat_4_huong.py nhan-vat/nguon/sheet-nhan-vat-4-huong.webp nhan-vat/nguon`.
- Bảng màu nhân vật lập lại mỗi lần chạy (median cut trên mọi mảnh cộng màu neo), nên đổi một món có thể làm vài tông lệch nhẹ.

## Thêm món đồ

- Đổi màu vải của đồ gốc: thêm một dòng vào `AO`, `QUAN` hoặc `DEP` (tên, màu vải; `None` giữ màu gốc; 2 màu là sọc ngang).
- Nón mới: vẽ sheet 3 cột (xuống, trái, lên) như `sheet-non.webp` vào `nguon/`, thêm dòng vào `NON` (sheet, ô theo hướng, hệ số rộng so với tóc, đáy vành theo hướng) và `SO_HANG_SHEET_NON`.
- Tóc từ sprite gốc: `TOC` (tên, lấy từ sprite nam hay nữ).
- Đồ vẽ bằng code (áo dài đỏ, đồ người nhện, mũ người nhện, áo bà ba, quần dài, tóc Ông Ba): thêm dòng vào `DO_VE` (tên, ô, các ô bị che, xương ẩn nền) và một hàm trả về ảnh, mặt nạ và hàm họa tiết cho từng xương, rồi gọi trong `xu_ly`.
- Họa tiết mảnh (lưới nhện, viền kim tuyến, khuy, đường may) vẽ bằng `HoaTiet` trên lưới nghệ thuật sau khi thu mảnh về lưới, mỗi nét đúng 1 ô liền, không đè viền ngoài.
- `tuDo` sinh tự động từ các bảng trên; muốn đổi bộ đồ mặc định thì sửa `MAC_DINH`.

## Luật riêng

- Thu thẳng từ khung gốc về lưới nghệ thuật, mặt và họa tiết vẽ trên lưới; không vẽ to rồi thu nhỏ.
- Viền ngoài kín 1 ô `#3F2E2B`, alpha chỉ 0 hoặc 255, không đen tuyền (vùng tối nâng về nâu than).
- Mặt hướng xuống: lông mày 3 ô, mắt 4x5 có điểm sáng, má vẽ trước để mắt đè lên trọn dáng bầu dục, miệng cười chữ U rộng 4 ô.
- Mỗi mảnh giữ thêm viền chung 4 px ở khung gốc để xoay không hở khớp.

## Chỗ còn yếu

- Mặt ở 57 ô ít ô hơn bản 67 ô cũ: lông mày 3 ô, mắt nghiêng 3x5, má ít ô; áo bà ba còn 3 khuy.
- Tay chân xoay góc lẻ lúc đi, quăng, kéo có thể lởm chởm 1 ô khi game vẽ 1 pixel = 1 ô map.
- Lúc giơ cá hướng trái có lỗ 2 px thế giới ở tay xa, chỉ thoáng qua.
- Người nhện cao 52 ô (mũ trùm ôm sát đầu), thấp hơn người thường 5 ô.
- NPC chưa có tư thế riêng (rót chè, vá lưới, đánh cờ, chăn trâu); chỉ có 7 tư thế: dung, di, quang, cho, can, keo, gioCa.
