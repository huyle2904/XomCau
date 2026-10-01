# Báo cáo: nhân vật khung hình, nón lá, cá trong cảnh (bản mới)

Ghi chú sau: bản 640x360 trong báo cáo này đã cất vào `ban-moi/luu-640x360/` và không còn dùng.
Công cụ xuất bản này (`ve_nhan_vat.py`, `than.py`, `dau.py`, `ca.py`) đã xoá để không ghi đè bộ mới.
Bộ nhân vật tạm ở lưới 960x540 xuất bằng `cong-cu/nhan-vat/xuat_tam.py`, ảnh duyệt `xem/nv-tam.png`.

Terminal "Vẽ sinh vật" làm nhân vật nam, nữ, Ông Ba, nón lá và 12 con cá, rác trong cảnh cho `ban-moi/`, theo `ban-moi/README.md` mục 1, 2, 4.
Chạy lại toàn bộ: `python ban-moi/cong-cu/nhan-vat/ve_nhan_vat.py` (ghi lại `asset/nhan-vat/`, `asset/ca/`, `du-lieu/nhan-vat.json`, `du-lieu/ca.json`, `xem/nv-*`).
Không sửa file nào ngoài phần được giao; chưa commit, chưa push.

## 1. Ảnh duyệt

- `xem/nv-tat-ca.png`: 15 khung x 3 hướng của nam, nữ, Ông Ba (x3 nearest, nền cỏ), 8 kiểu phối đồ có và không đội nón, 12 cá trong cảnh.
- `xem/nv-chay.webp`: nam đi rồi câu (quăng, chờ, giật, kéo, giơ cá) ở 4 hướng xuống, trái, phải (lật trái), lên, x3.
- `xem/nv-mat-so.png`: bản cũ (ảnh chụp trang 19) cạnh bản mới cùng cỡ: người x1 với x5 (38 ô = 190 px), đầu x2 với x10.
- Đã chạy thử trong trình duyệt ở `http://127.0.0.1:8765/ban-moi/`: bộ chạy đọc đúng dữ liệu mới, nhân vật đi, quăng cần, dây câu nối từ `ngonCan`, 5 NPC trên map hiện đúng đồ; không lỗi JS, mọi ảnh tải được.

## 2. Model và lời nhắc

- Model: GPT Image 2 (`generate_image` của omp), theo đề xuất ở `06-thiet-ke/bao-cao-thu-pixel.md`.
- Ảnh gốc giữ trong `cong-cu/nhan-vat/nguon/`: `dau-nam.webp`, `dau-nu.webp`, `non-la.webp`, `ca-canh.webp`.
- Đầu (một ảnh 3 đầu: trước, trái, sau), tham chiếu `02-asset-goc/sheet-nhan-vat-4-huong.webp`:
  "A sprite sheet of three chibi boy HEADS only ... Very low-resolution pixel art: each head is exactly 24 blocks wide and 22 blocks tall, each block a uniform 20 x 20 screen-pixel square of one flat color ... messy short spiky dark charcoal-brown hair made of a few big clumps with 3 flat tones ... two vertical oval dark brown eyes, each 2 blocks wide and 3 blocks tall with one light highlight block, pink cheeks 2 blocks wide, a tiny smile 2 blocks wide ... Closed dark brown outline #3F2E2B one block wide around each head silhouette only; inner details use darker tones, not outlines. No gradients, no anti-aliasing, no dithering ... Plain flat pure white background."
- Đầu nữ: cùng lời nhắc, tóc đuôi ngựa buộc dây đỏ, tóc mai hai bên.
- Nón lá: 3 nón (trước, trái, sau) khoảng 36x16 khối, tham chiếu `02-asset-goc/sheet-non.webp`.
- Cá: một sheet 4x3 đúng thứ tự 12 con, khoảng 20 khối ngang mỗi con, viền #2A1A14, tham chiếu là lưới x1 hiện có của 12 con ghép thành một ảnh.
- Thân không vẽ bằng AI: 45 khung phải khớp nhau từng ô (cổ, vai, chân, cần câu) nên vẽ bằng code trên lưới (`than.py`), theo tỉ lệ thân của ảnh chuẩn.
- Đầu Ông Ba không dùng ảnh AI riêng (ảnh AI ông lão ra tóc bù xù, mặt nhỏ): dùng hình đầu nam nhuộm bạc, thêm râu và lông mày vẽ trên lưới, giống cách bản cũ làm.

## 3. Bắt lưới

- `perfect_pixel.get_perfect_pixel(sample_method='majority')`.
- Đầu: AI vẽ khoảng 34 ô ngang dù xin 24, nên ép `grid_size` cho đầu cao 21 ô (nữ 22 ô); sau khi dựng viền, đầu cao 23-24 ô, rộng 23-28 ô.
- Nón: ép rộng 34 ô, lấy hình nhìn trước cho cả 3 hướng (nón chóp nhìn ngang và nhìn sau giống nhau; hình nghiêng AI vẽ bị lệch trục).
- Cá: AI vẽ khoảng 40 ô ngang, khối đều; bắt lưới tự dò, bóc viền tối AI ở mép, ánh xạ bảng màu chung, rồi thu về 14-24 ô bằng lấy màu nhiều nhất trong từng khối.
- Xoá nền: loang từ mép trên ô gần trắng, bỏ mảng rời nhỏ, alpha chỉ 0 hoặc 255.

## 4. Sửa tay trên lưới (code)

Đầu (`dau.py`):

- Phân loại từng ô (da, tóc, dây buộc, ô tối), dựng lại viền ngoài kín 1 ô `#3F2E2B`.
- Tóc 3 tông (`#69675D` sáng, `#362824` giữa, `#2A1A14` tối) theo độ sáng ảnh AI lọc trung vị 3x3; ô sáng lẻ bỏ; hàng tóc ngay trên mặt là tông tối làm bóng.
- Khung mặt cố định 12 hàng trên cằm (hơn nửa đầu): hướng xuống rộng bằng đầu trừ 6 ô, hướng trái 11 ô từ mép trước, góc dưới bo 1 ô.
- Tóc mái chỉ giữ ở 3 hàng trên của khung mặt và phải nối liền với tóc phía trên (không chấm tóc lẻ trên trán); ô tóc lẻ kẹp giữa da thành da.
- Mặt vẽ thẳng: mắt bầu dục 2x3 ô `#382517` có 1 ô sáng `#FFFFFF` ở góc trên phía ngoài (đối xứng), má hồng 2 ô `#F586BA`, miệng 2 ô `#AD2E21` (hướng trái: 1 mắt, 1 ô miệng ở mép trước).
- Ông Ba: tóc bạc 3 tông (`#F6F2E8`, `#D7D5D4`, `#A1A09B`), lông mày bạc 3 ô trên mỗi mắt, râu ôm hàm 2 hàng và chòm râu dê 2 hàng dưới cằm.
- Bản `dau-*-non.png` (khi đội nón): bỏ tóc nhô trên đáy vành mà nằm ngoài hình nón, để chỉ còn tóc dưới vành (đuôi ngựa của nữ không chọc ra cạnh chóp nón).

Thân (`than.py`), khung 48x56 ô, neo (24, 54):

- Đầu đặt tại điểm cổ `dau` (24, 38) của từng khung; cằm ở hàng 37, đầu từ hàng 16, đế dép hàng 52: người cao 38 ô.
- Các mảng (cổ, áo, quần, cẳng chân, dép, tay) là khối chữ nhật hoặc nét dày 2 ô đặt theo tư thế; mỗi nhóm có vòng viền 1 ô bọc ngoài, vẽ đè nhóm sau, nên tay trước thân và gấu quần trên cẳng chân có nét ngăn.
- Tông: sáng ở hàng trên và mép trái, tối ở mép phải và mép dưới; dép tô thẳng (quai sáng, đế tối).
- Đi 4 khung: nhấc chân trái, nhún lên 1 ô, nhấc chân phải, nhún lên 1 ô (điểm `dau` lên 1 ô theo); tay đung đưa 1 ô; hướng trái hai chân sải chéo 1:1.
- Cần câu 1 ô: 3 ô cán `#3F2E2B`, thân `#804F2B`, ngọn `#C68236`; mọi đoạn dốc theo tỉ lệ nguyên (2:1, 1:2, 1:4, ngang, dọc) để không có bậc thang lạ; hướng lên cần vẽ sau lưng.
- Tay cầm cần gập khuỷu (tay trên buông thẳng, cẳng tay nét 2 ô tới bàn tay 2x2); giơ cá: hai tay giơ chéo ra hai bên đầu, `tayCa` trên đỉnh đầu.

Cá (`ca.py`): ô lẻ khác hết các ô kề lấy màu kề nhiều nhất; mắt là ô tối nhất ở 40% phía đầu, tô `#2A1A14`; viền ngoài kín 1 ô `#2A1A14`.

## 5. Dữ liệu

`du-lieu/nhan-vat.json` theo README mục 4, thêm vài trường (bộ chạy hiện tại bỏ qua được):

- `o` [48, 56], `neo` [24, 54]; `huong.<hướng>.<tư thế>` có `fps` và `khung` (c, r, dau, ngonCan, tayCa); đủ 3 hướng x 7 tư thế, số khung đúng yêu cầu (dung 2, di 4, quang 3, cho 2, can 1, keo 2, gioCa 1).
- `dau.nam|nu|ong-ba`: ô 40x32, neo (20, 30) trùng điểm cổ; thêm `fileCoNon` là bản tóc cắt theo nón.
- `non.non-la`: ô 40x24, neo (20, 30): đáy vành cao hơn điểm cổ 12 ô.
- `doiMau.vung`: 7 vùng `daCo`, `ao`, `tayTren`, `tayDuoi`, `quan`, `ongDuoi`, `dep`; màu khoá có R = 250, G theo vùng (10, 20, ..., 70), B = 200 + tông (từ `#FA0AC8` tới `#FA46CA`), không trùng bảng màu.
- `doiMau.mon`: mỗi món có `o` (ô đồ: `da`, `ao`, `quan`, `dep`), `ten` và màu cho mọi vùng nó tô; món đầu `da` cho vùng không che (để `monMacDinh` của bộ chạy ra màu da).
  Có 8 món tối thiểu: `ao-ba-lo-trang`, `ao-ba-lo-xanh`, `ao-ba-ba-nau` (tô cả tay), `quan-dui-xanh`, `quan-dui-do`, `quan-dai-den` (tô cả cẳng chân), `dep-lao-xanh`, `dep-lao-do`.
- `npc`: `ong-ba` (áo bà ba nâu, quần dài đen, nón lá) và 4 NPC đã có trên map (`chu-tu-luoi`, `cu-tam`, `cu-chin`, `be-bin`); `mau` ghi từng vùng nên bộ chạy hiện tại vẽ đúng không cần sửa.

`du-lieu/ca.json`: 12 mục (10 con map `ben-ong-ba` trong `sinh-vat-moi.js` cùng dép tổ ong, lon móp), neo ở giữa ảnh; tên, cm, độ hiếm, giá lấy theo thứ tự `sinh-vat-moi.js`, `rig.json` cũ, `LOAI` cũ; rác không có cỡ ghi cm [0, 0]; `nuoc` dùng các tên `song`, `ao`, `muong`, `ruong`, `sau`.

Mọi màu (trừ màu khoá) nằm trong `asset/bang-mau.json`; không nối thêm màu.

## 6. Việc cho terminal Lập trình

- Mặc một món phải đặt `mau[v] = món` cho mọi vùng `v` món đó có (gom theo trường `o`); hiện `doiDo` chỉ đặt `ao`, `quan`, `dep` nên áo bà ba chưa phủ tay và quần dài chưa phủ cẳng chân khi người chơi tự đổi đồ (NPC đã đúng).
- Khi nhân vật đội nón, dùng `dau.<loại>.fileCoNon` thay `file`.

## 7. Chỗ còn yếu

- Tóc lấy từ ảnh AI ép lưới nên hình khối còn hơi bù xù, mảng sáng to nhỏ không đều; nếu cần đẹp hơn nữa thì phải vẽ tay tóc từng hướng.
- Mặt hướng trái là khối vuông (mái tóc cắt ngang), chưa có mũi, cằm nhô như chibi Stardew.
- Mặt nữ hướng xuống rộng nên hai mắt hơi xa nhau.
- Thân vẽ bằng khối nên áo, quần chưa có nếp; áo bà ba chưa có khuy, cổ áo.
- Tư thế đi hướng xuống, lên chỉ nhấc chân 1 ô và đung đưa tay 1 ô, chưa có khung bước dài.
- Tay giơ cá phần lớn khuất sau đầu (đầu vẽ đè thân), chỉ thấy bàn tay hai bên.
- Cá trong cảnh ở 14-24 ô chỉ còn đọc được dáng và màu chính; mắt 1 ô, hoa văn (vảy, sọc) gần như mất.
- Chưa có khung cho các việc của NPC (`rot-che`, `va-luoi`, `danh-co`, `chan-trau`); NPC đứng yên bằng tư thế đứng.
