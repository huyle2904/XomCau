# Báo cáo thử vẽ pixel miễn phí: AI vẽ thẳng pixel rồi bắt lưới

Terminal "Vẽ sinh vật" thử cách vẽ mới trên 7 món để người dùng chọn có đổi quy trình hay không.
Ảnh so sánh: `04-man-hinh/25-thu-pixel.png`.
Ảnh gốc AI và bản đã bắt lưới: `02-asset-goc/thu-pixel/<món>/`.
Đây là ảnh thử, chưa đưa vào game, không sửa asset, script hay dữ liệu nào đang có.
Chưa commit, chưa push.

## 1. Tóm tắt

- Cách mới cho nét rõ hơn hẳn cách cũ ở sinh vật và vật map: vảy, vây, mắt, ngói, rơm đọc được từng ô, không còn mảng bệt.
- Cả hai model đều không vẽ đúng số ô đã nêu: GPT Image 2 thường vẽ mịn hơn (ô 11-17 px, sprite rộng 76-95 ô khi xin 48-60), Gemini 3 Pro Image vẽ lưới đều hơn và gần số ô hơn ở sinh vật, nhưng có lúc vẽ ô rất nhỏ (6 px, nhà 222 ô).
- Vì vậy bước bắt lưới phải có hai chế độ: dò lưới tự động khi khớp cỡ, ép `grid_size` theo cỡ mục tiêu khi lệch nhiều.
- Viền AI vẽ gần như đen tuyền (`#060505` đến `#191311`); ánh xạ vào bảng màu bản mới đưa viền về `#2A1A14` hoặc `#3F2E2B`, nên bước ánh xạ bảng màu là bắt buộc.
- Nhân vật cao 38 ô là chỗ yếu nhất: không model nào vẽ thẳng được ở cỡ này, bản ép lưới mất miệng, mắt còn nhưng thô; cần sửa mặt bằng code trên lưới.
- Model hợp vẽ khung nhân vật hơn: GPT Image 2 (giữ đúng tỉ lệ, kiểu tóc, nụ cười theo ảnh chuẩn ở cỡ 66-70 ô, ra WebP nền trong nên không có nhiễu JPEG như Gemini); Gemini làm dự phòng.
- Meowa: không có file `C:\Users\Administrator\.agents\skills\game-assets\.env` nên bỏ cột Meowa, không hỏi.

## 2. Lời nhắc đã dùng

Mọi lời nhắc gửi qua `generate_image` của omp, cùng một lời nhắc cho hai model, kèm 2 ảnh tham chiếu.
Khuôn chung (tiếng Anh, vì model hiểu tốt hơn):

- Chủ thể: "A single game sprite of ..., drawn directly as true pixel art on a grid of exactly W art pixels wide by about H art pixels tall. Every art pixel is one uniform, perfectly square solid block of identical size, aligned to a strict grid, like a pixel sprite upscaled with nearest neighbor."
- Hướng: sinh vật "Side view, head facing right"; vật map "Seen from the same high 3/4 top-down oblique camera as the reference background"; nhân vật "facing the viewer (front, walking-down direction)".
- Tham chiếu: "Image 1 is the current in-game sprite of this exact creature: keep ..." và "Image 2 is the style reference sheet / reference background of the game".
- Phong cách: "Closed thick dark brown outline color #2A1A14 (sinh vật) hoặc #3F2E2B (nhân vật, vật) one art pixel wide around every shape. Each color area shaded with 2-3 flat tones, lighter on top. About 16-24 colors total. No gradients, no anti-aliasing, no dithering, no blur, no soft edges. Plain flat pure white background. No text, no frame, no drop shadow."

Lượt 2 và lượt 3 nói rõ cỡ khối để model vẽ thô hơn:
"Low-resolution pixel art: the canvas is a grid of 64 x 64 big square blocks, each block exactly 16 x 16 screen pixels, one flat color per block. The fish occupies exactly 52 blocks wide ... do not add any detail smaller than one block."

Ảnh tham chiếu từng món:

| Món | Ảnh 1 | Ảnh 2 |
| --- | --- | --- |
| Cá Rô Đồng, Cá Trê Trâu, Kraken Con | `03-asset-xu-ly/x4/<id>.png` | `02-asset-goc/sheet-ca-rac.webp` |
| Chòi mái rơm, nhà mái ngói đỏ | khung `choi-rom`, `nha-ngoi-do` cắt từ `03-asset-xu-ly/map/vat/atlas-0.webp` | `02-asset-goc/nen-avatar-style-goc.webp` |
| Nhân vật nam | `02-asset-goc/sheet-nhan-vat-4-huong.webp` | `04-man-hinh/19-nhan-vat-nam-nu-tu-do.png` |
| Góc bến câu | `02-asset-goc/nen-avatar-style-goc.webp` | góc ao Bến Ông Ba ghép từ `03-asset-xu-ly/map/nen/` và vật |

## 3. Số lần sinh

| Món | GPT Image 2 | Gemini 3 Pro Image |
| --- | --- | --- |
| Cá Rô Đồng | 2 (`gpt-goc-1`, `-2`) | 1 |
| Cá Trê Trâu | 2 | 1 |
| Kraken Con | 2 | 1 |
| Chòi mái rơm | 2 (`-1` cỡ 100 ô, `-3` cỡ 75 ô) | 3 (`-1`, `-2` cỡ 100 ô, `-3` cỡ 75 ô) |
| Nhà mái ngói đỏ | 2 (`-1` cỡ 100 ô, `-3` cỡ 45 ô) | 2 (cỡ 100 ô); 2 lần cỡ 45 ô lỗi hết lượt |
| Nhân vật nam | 3 (`-1`, `-2` cỡ 67 ô, `-3` cỡ 38 ô) | 3 (`-1`, `-2` cỡ 67 ô, `-3` cỡ 38 ô) |
| Góc bến câu | 1 | 2 |

Lượt 3 vượt mức 2 lần mỗi model vì main đổi cỡ giữa chừng (lưới bản mới 640x360: nhân vật 38 ô, chòi 75 ô, nhà 45 ô).
Gemini báo "exhausted the resolved image chain" ở 2 lần sinh nhà cỡ 45 ô, nên bản Gemini của nhà là ảnh cỡ 100 ô (`gemini-goc-1`) ép về lưới 45 ô.

## 4. Bắt lưới

- Thử cả `perfect_pixel.get_perfect_pixel(sample_method='majority')` và `unfake.process_image` (`downscale_method='dominant'`, `max_colors=24`).
- Chọn `perfect_pixel` cho cả 14 bản: nó nhận cỡ ô lẻ (13,7 px, 24,4 px) như AI hay vẽ, còn `unfake` chỉ dò tỉ lệ nguyên nên lệch lưới dần và làm cá tối, khối hơn.
- `perfect_pixel` dò sai ở vài ảnh (lấy nửa chu kỳ hoặc gấp đôi): kraken GPT 95 ô thay vì khoảng 50, nhà GPT 49 ô trong khi ảnh vẽ khoảng 120 ô, cảnh Gemini 83 ô thay vì khoảng 250.
- Cắt sát vật (chừa 30 px) trước khi dò giúp `perfect_pixel` ổn hơn so với dò trên cả khung trắng.
- Khi lưới dò lệch nhiều so với cỡ mục tiêu: truyền `grid_size` tính từ bề rộng vật trên ảnh chia cho số ô mục tiêu.
- Xoá nền: loang từ mép trên các ô gần trắng (sai khác tối đa 40 mỗi kênh), giữ các mảng liền lớn (bỏ chấm rời dưới 3% mảng lớn nhất, như dòng chấm Gemini vẽ dưới chân nhân vật), alpha 0 hoặc 255.
- Chòi: thêm bước xoá mảng trắng kín (sai khác tối đa 22, từ 6 ô) vì nền lọt giữa cột và ghế không nối ra mép.

| Món | Model, ảnh gốc | Lưới dò tự động | Cách lấy | Cỡ ô trên ảnh | Cỡ cuối (ô) | Màu sau bắt lưới |
| --- | --- | --- | --- | --- | --- | --- |
| Cá Rô Đồng | GPT, goc-1 | 76x46 | ép 52 ô | 17,4 px | 56x31 | 894 |
| Cá Rô Đồng | Gemini, goc-1 | 42x26 | tự dò | 24,4 px | 42x24 | 441 |
| Cá Trê Trâu | GPT, goc-1 | 93x42 | ép 60 ô | 25,1 px | 59x28 | 840 |
| Cá Trê Trâu | Gemini, goc-1 | 66x35 | tự dò | 14,8 px | 62x31 | 892 |
| Kraken Con | GPT, goc-1 | 95x72 | ép 48 ô | 19,2 px | 51x37 | 824 |
| Kraken Con | Gemini, goc-1 | 46x40 | tự dò | 22,3 px | 46x37 | 760 |
| Chòi mái rơm | GPT, goc-3 | 115x87 | ép 75 ô | 16,6 px | 84x63 | 1796 |
| Chòi mái rơm | Gemini, goc-1 | 62x57 | tự dò | 15,0 px | 58x53 | 1212 |
| Nhà mái ngói đỏ | GPT, goc-3 | 56x33 | ép 45 ô | 27,3 px | 46x28 | 764 |
| Nhà mái ngói đỏ | Gemini, goc-1 | 222x124 | ép 45 ô | 30,6 px | 45x27 | 804 |
| Nhân vật nam | GPT, goc-3 | 57x94 | ép cao 38 ô | 29,9 px | 24x37 | 342 |
| Nhân vật nam | Gemini, goc-1 | 112x178 | ép cao 38 ô | 26,5 px | 22x37 | 341 |
| Góc bến câu | GPT, goc-1 | 266x178 | tự dò | 5,8 px | 266x178 | 19270 |
| Góc bến câu | Gemini, goc-2 | 177x115 | ép 240 ô | 5,0 px | 252x173 | 13141 |

Cỡ cuối lệch mục tiêu vài ô vì xoá nền cắt sát vật và `perfect_pixel` tinh chỉnh lại đường lưới.
Chòi Gemini giữ lưới tự dò 58 ô (dưới mục tiêu 75) vì chỉ bản này đúng góc nhìn chéo 3/4; bản Gemini cỡ 75 ô (`goc-3`) vẽ chính diện, ép về 75 ô thì gỗ lốm đốm.

## 5. Màu

Mỗi món có các file trong `02-asset-goc/thu-pixel/<món>/`:

- `<model>-goc-<n>.webp|jpg`: ảnh AI gốc (GPT ra WebP, phần lớn có nền trong; Gemini ra JPEG nền trắng).
- `<model>-luoi.png`: đã bắt lưới, xoá nền, chưa gom màu.
- `<model>-24mau.png`: gom tối đa 24 màu bằng `unfake.pixel.quantize_colors` (thuật toán Wu).
- `<model>-bang-chung.png` (chỉ sinh vật): ánh xạ vào `src/bang-mau-chung.npy` (105 màu) bằng `quantize_colors(..., fixed_palette)`.
- `<model>-bang-moi.png`: ánh xạ vào `ban-moi/asset/bang-mau.json` (59 màu).

| Món | Model | Bảng chung 105 màu | Bảng bản mới 59 màu | Màu tối nhất bản 24 màu |
| --- | --- | --- | --- | --- |
| Cá Rô Đồng | GPT | 39 | 20 | `#0A0805` |
| Cá Rô Đồng | Gemini | 26 | 15 | `#29170E` |
| Cá Trê Trâu | GPT | 36 | 21 | `#191311` |
| Cá Trê Trâu | Gemini | 35 | 21 | `#18110C` |
| Kraken Con | GPT | 30 | 26 | `#160A06` |
| Kraken Con | Gemini | 35 | 24 | `#060505` |
| Chòi mái rơm | GPT | - | 14 | `#4B2E22` |
| Chòi mái rơm | Gemini | - | 21 | `#391E11` |
| Nhà mái ngói đỏ | GPT | - | 19 | `#4C3126` |
| Nhà mái ngói đỏ | Gemini | - | 16 | `#503125` |
| Nhân vật nam | GPT | - | 17 | `#351A11` |
| Nhân vật nam | Gemini | - | 19 | `#140B0C` |
| Góc bến câu | GPT | - | 55 | `#1A3323` |
| Góc bến câu | Gemini | - | 44 | `#543E1D` |

- Gom 24 màu giữ gần đủ vẻ bản AI, nhưng viền sinh vật và nhân vật vẫn đen tuyền (tới 28% ô của kraken GPT tối hơn 30/255).
- Bảng chung 105 màu: sinh vật vẫn đẹp, vảy cá rô và mũ cá trê giữ được; kraken mất bớt sắc hồng tím, mắt vẫn rõ.
- Bảng bản mới 59 màu: viền về đúng `#2A1A14`, không còn đen; cá rô Gemini còn 15 màu nên hơi bệt, kraken ngả tím đỏ vì bảng thiếu tím sáng; chòi GPT còn 14 màu vẫn đọc rõ rơm và gỗ.
- Vật và nhân vật ánh xạ bảng bản mới thì viền ra `#2A1A14` (màu viền cá) thay vì `#3F2E2B`; cần thêm bước ép màu viền theo loại (mục 7).

## 6. Nhận xét từng nhóm

Sinh vật:

- GPT Image 2 vẽ đẹp hơn rõ (vảy cá rô, mắt vàng, kính và mũ cá trê, xúc tu kraken có tông sáng tối), nhưng vẽ mịn hơn số ô đã xin nên phải ép lưới; ép từ 76 về 56 ô vẫn sạch.
- Gemini vẽ lưới đều nhất (ô 22-25 px khớp gần đúng cỡ xin), nhưng thân cá lốm đốm nhiều màu và mắt nhỏ, gần giống bản hiện có.
- So bản hiện có (x1 qua `pixelize`): bản GPT nét và tươi hơn, viền dày đều, vây có tia; đứng cạnh nền chuẩn vẫn hợp.

Vật map:

- Chòi GPT cỡ 84 ô rõ rơm và khung gỗ nhưng góc nhìn gần chính diện, mái thấy ít mặt trên.
- Chòi Gemini đúng góc chéo 3/4 như nền chuẩn nhất, có rèm xanh và đèn lồng, nhưng chỉ 58 ô.
- Nhà ngói ở 45 ô: ngói chỉ còn hàng chấm, cửa và cửa sổ thô; bản hiện có 444 px thế giới rõ hơn nhiều.
  Ở lưới 640x360 bản mới, nhà 45 ô là đúng tỉ lệ, nên độ thô này là giới hạn của cỡ, không phải của cách vẽ.

Nhân vật:

- Ở cỡ 66-70 ô (lượt 2), GPT giữ đúng mặt chuẩn (mắt bầu dục, má hồng, cười), Gemini mất miệng.
- Ở cỡ 38 ô, GPT `goc-3` vẽ khoảng 57x94 ô dù xin 38 ô; ép về 37 ô còn mắt 2 ô, má, nhưng mất miệng và tóc hơi rối.
- Gemini `goc-3` vẽ nhỏ, lệch tỉ lệ và có dòng chấm lạ dưới chân; bản Gemini trong ảnh so lấy từ `goc-1` ép về 37 ô.
- Kết luận cho việc làm khung nhân vật bản mới: dùng GPT Image 2.
  GPT giữ dáng và mặt theo ảnh chuẩn ổn định hơn, ra PNG nền trong (đỡ nhiễu JPEG), nhưng vẫn phải sửa mặt trên lưới bằng code.

Cảnh:

- GPT vẽ cảnh tự do đẹp, đủ ao, cầu tre, lá sen, sen hồng, chòi, lối đá, gợn nước gạch trắng; lưới 266x178 sát mục tiêu 240x160.
- Gemini bám bố cục ảnh tham chiếu (bến hiện có) và thêm chòi, sen theo lời nhắc; lưới đều, ép về 252x173.
- Cả hai là ảnh liền một tấm, không có lớp vật riêng, đa giác nước hay chỗ đi được, nên chỉ dùng làm ảnh không khí hoặc nguồn cắt ô nền.

## 7. Đề xuất quy trình mới (để main sửa luật nếu người dùng duyệt)

1. Sinh ảnh: GPT Image 2 cho nhân vật, sinh vật, vật; Gemini 3 Pro Image làm bản thứ hai khi cần lưới đều.
   Lời nhắc theo mục 2, nêu số ô và cỡ khối ("canvas W x H blocks, each block 16 x 16 px"), kèm ảnh hiện có và ảnh chuẩn.
2. Cắt sát vật, chừa 30 px.
3. Bắt lưới: `get_perfect_pixel(crop, sample_method='majority')`.
   Nếu cỡ dò lệch quá 25% so với mục tiêu thì chạy lại với `grid_size = (round(rộng_crop / p), round(cao_crop / p))`, `p = bề rộng vật / số ô mục tiêu`.
4. Xoá nền: loang từ mép trên ô gần trắng (sai khác tối đa 40), bỏ mảng rời dưới 3% mảng lớn nhất, xoá mảng trắng kín từ 6 ô với vật có khoảng hở, alpha cứng.
5. Ánh xạ vào bảng màu chung bằng `quantize_colors(arr, n, fixed_palette)`: sinh vật GUI vào `src/bang-mau-chung.npy`, bản mới vào `ban-moi/asset/bang-mau.json`.
6. Ép viền: mọi ô viền ngoài (ô đặc kề ô trong suốt) và ô tối hơn 50/255 đưa về `#2A1A14` (cá, GUI) hoặc `#3F2E2B` (nhân vật, vật).
7. Sửa tay trên lưới bằng code: mắt, miệng, râu, hoa văn mảnh (nét liền 1 ô), như `SUA_X1` hiện nay.
8. Kiểm: alpha chỉ 0 hoặc 255, mọi màu trong bảng, không đen tuyền, cỡ đúng mục tiêu, xem x1 và x4 cạnh nền chuẩn.

## 8. Chỗ còn lo

- Giữ đúng một con giữa nhiều lần sinh: mỗi lần AI vẽ lại một con khác chút (số gai vây, vị trí mắt); làm nhiều hướng, nhiều khung cho nhân vật cần đưa khung đã duyệt làm ảnh tham chiếu và sửa tay cho khớp.
- Nhân vật từng khung (bản mới bỏ rig): 3 hướng x 7 tư thế x vài khung mỗi tư thế, AI không giữ được chân, tay đúng từng ô giữa các khung; nên vẽ khung gốc bằng AI rồi dựng khung phụ bằng code (dời ô, lật), đổi màu áo, quần bằng màu khoá như `doiMau` trong `ban-moi/README.md`.
- Mặt ở cỡ 38 ô chỉ còn vài ô: mắt, miệng phải vẽ thẳng trên lưới, không trông vào AI.
- Ép lưới khi AI vẽ mịn hơn mục tiêu thực chất là thu nhỏ bằng lấy mẫu đa số; sạch hơn thu BOX nhưng vẫn rơi nét 1 ô (râu cá trê, ngói nhà 45 ô).
- `perfect_pixel` đôi khi dò nửa hoặc gấp đôi chu kỳ; cần đối chiếu cỡ dò với cỡ mục tiêu mỗi lần, không tin mù.
- Gemini ra JPEG nên mép khối có nhiễu nén; lấy mẫu đa số che được phần lớn nhưng vẫn lọt vài ô lẻ màu.
- Gemini báo hết lượt sau 13 lần sinh thành công trong phiên; GPT không báo giới hạn trong lần thử này.
- Bảng màu bản mới thiếu tím sáng và hồng tím (kraken ngả đỏ); nếu bản mới có sinh vật tím cần nối thêm màu ở cuối bảng.
