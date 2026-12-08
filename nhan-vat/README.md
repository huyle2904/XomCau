# Nhân vật

Nhân vật người chơi, NPC, NPC động và người câu giả đều là pixel B (người dùng chốt sau bản thử A, B; rig mảnh mềm cũ đã bỏ ở PB4, chỉ còn bản thử `?mem=1` ở mục Bản thử nhân vật mềm): khung pixel vẽ sẵn 5 hướng x 14 khung, 2 px sprite mỗi ô map, người cao khoảng 114 px sprite, mỗi ô đồ (tóc, áo, quần, dép, nón) và gương mặt một lớp cùng neo; game vẽ bằng `game/rig-nhan-vat.js`, ảnh GUI (thẻ người chơi, Tủ đồ, chân dung NPC, thẻ share) ghép từ cùng atlas.
Người chơi chọn gương mặt ở Tạo nhân vật và Tủ đồ (miễn phí): Tươi, Xinh, Cụ ông, Cụ bà, Giang hồ.

## Nhân vật pixel B

### Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `nguon/pixel/nam-<n>-<khung>-<khung>.webp` | 7 sheet GPT Image 2 của nam mặc bộ mặc định, mỗi sheet 2 hàng (khung) x 5 cột (xuong, xuong-trai, trai, len-trai, len): dung, di1-di4, quang1-quang3, cho, can, keo1-keo2, gioCa, ngoi (ngồi xe, không vẽ xe). Ảnh tham chiếu: `nam-1-dung-di1.webp` cho các sheet sau, nó lấy ảnh nam 5 hướng người dùng đã duyệt. |
| `nguon/pixel/nu-dung.webp` | Nữ đứng 5 hướng, tóc đuôi ngựa, không nón: nguồn tóc nữ và mặt nữ (có mi). |
| `nguon/pixel/nu-non-la-5-huong.webp`, `luffy-5-huong.webp` | Ảnh người dùng đã duyệt (nữ đội nón lá, Luffy): nguồn nón lá và mũ rơm Luffy 5 hướng. |
| `nguon/pixel/toc-xoan-mai-bang.webp`, `non-tai-beo-rom.webp`, `non-bao-hiem-khan-dong.webp`, `non-ong-sao-nam-moi.webp`, `khan-ran-doan-ngo.webp` | Sheet GPT Image 2 (PB2) của tóc, đồ đội đầu: người đứng bộ mặc định 5 hướng, mỗi hàng một món (danh sách ở `NGUON_DAU`); tham chiếu `nam-1-dung-di1.webp` và ảnh món mềm cũ. |
| `cong-cu/dung_pixel.py` | Lệnh dựng: bắt lưới, ép bảng, tách đầu và thân, tách lớp, vẽ đồ bằng code, biểu cảm, atlas, `rig-pixel.json`, ảnh duyệt. |
| `cong-cu/pixel_luoi.py` | Bắt lưới ảnh AI về lưới sprite (cỡ khối số thực chung cho sheet, dò pha từng hình), ép bảng màu, alpha cứng. |
| `cong-cu/pixel_them_ao_quan.py` | Plugin của `dung_pixel.py` (PB4): 22 áo, 5 quần riêng của NPC, NPC động vẽ code trên mặt nạ khung; 23 màu vải `MAU_CODE` nối cuối bảng và vào `cam` (sheet AI không bắt sang, nón PB2 giữ nguyên từng pixel). |
| `cong-cu/pixel_them_non_dep.py` | Plugin của `dung_pixel.py` (PB4): 8 nón, mũ riêng của NPC, NPC động từ sheet AI, 3 dép, giày riêng vẽ code trên mặt nạ chân. |
| `cong-cu/pixel_them_nguoi_nhen.py` | Plugin của `dung_pixel.py`: bộ người nhện `mu-nguoi-nhen`, `do-nguoi-nhen` vẽ code (GPT Image 2 chặn mọi sheet người nhện); 3 màu xanh `MAU_CODE`. |
| `cong-cu/pixel_them_mau_ai.py` | Plugin của `dung_pixel.py` (DOB, cách B): vẽ lại theo mẫu GPT Image 2 và đè bản cũ các áo `ao-kiem-lam`, `ao-dong-phuc-xanh`, `ao-so-mi-bo`, `vay-hoa`, `vay-yem-hong`, `ao-thun-tap-de`, `ao-gile-cau`, `ao-binh-chich`, `ao-dai-xanh-ngoc` và quần `quan-cong-an`, `quan-kiem-lam`, `quan-tay-xam`, `quan-tap-trang`, `quan-dai-den`, `quan-jean` (nạp sau `pixel_them_ao_quan.py` theo tên tệp). |
| `nguon/pixel/mau-dong-phuc.webp`, `mau-vay-tap-de.webp`, `mau-gile-binh-ao-dai.webp`, `mau-quan-dai.webp` | Sheet mẫu GPT Image 2 (DOB): cậu bé mặc định đứng 5 hướng, mỗi hàng một món (danh sách ở `SHEET` của `pixel_them_mau_ai.py`), nền đã xoá; tham chiếu hàng đứng của `nam-1-dung-di1.webp` (sheet đồng phục thêm `mau-gile-binh-ao-dai.webp` làm mẫu nét). `mau-quan-dai.webp` chỉ là nguồn tông quần (đã chép vào `QUAN`). |
| `nguon/pixel/npc-non-cong-an-bao-ho.webp`, `npc-non-cao-boi-kiem-lam.webp`, `npc-non-len-rong-vanh.webp`, `npc-non-luoi-trai.webp` | Sheet GPT Image 2 (PB4) của nón NPC: cậu bé mặc định đứng 5 hướng, mỗi hàng một món (danh sách ở `SHEET_NON` của `pixel_them_non_dep.py`); tham chiếu `nam-1-dung-di1.webp`, một sheet nón PB2 (bố cục) và sheet nón mềm cùng món trong `nguon/`. |
| `cong-cu/mau-them-pixel.json` | 7 màu nối sau bảng map cho nhân vật (tóc, quần xanh than, da tối, má) và các màu cấm ánh xạ (trắng tinh, viền GUI, mái rơm). |
| `anh/pixel/<ô>-<món>.png`, `than.png`, `dau-troc.png`, `mat-<gương mặt>.png` | Atlas mỗi món một ảnh (thêm món không đổi ảnh món cũ). |
| `anh/pixel/rig-pixel.json` | Định dạng ở mục sau. |
| `anh/rig.json` | Chỉ còn `ca`: sinh vật giơ tay trong cảnh (`ca.<id>`: `anh` là `<id>.png` trong `sinh-vat/anh/canh/`, `ten`, `cm`, `rong` px thế giới theo `dung.rongCanh`); ghi bằng `cong-cu/xuat_ca.py`. |
| `du-lieu.json` | Danh mục: món theo ô (`do`: id, tên, thứ tự tủ đồ), gương mặt (`guongMat`), bộ mặc định nam, nữ (`macDinh`). |
| `cong-cu/pixel_them_mat_toc.py` | Plugin: đầu trọc nền, gương mặt (Tươi, Xinh từ sheet dáng; Cụ ông, Cụ bà, Giang hồ từ sheet AI), tóc NPC `toc-ong-ba`, `toc-bui`, `toc-bui-bac`, `toc-no-hong`, `dau-troc`. |
| `nguon/pixel/mat-ong.webp`, `mat-ngau.webp` (4 hàng biểu cảm x 3 hướng), `mat-ba.webp` (4 x 5 hướng, chỉ dùng 3 cột mặt) | Sheet GPT Image 2 (PB4) gương mặt: tượng bán thân bộ mặc định; tham chiếu đầu pixel B 3 hoặc 5 hướng cắt từ `xem/pixel-b.png`, ảnh mẫu `tai-lieu/thiet-ke/guong-mat.md` và sheet mặt trước. |
| `nguon/pixel/toc-bui-bac.webp` | Sheet GPT Image 2 tóc búi bạc: cụ bà đứng bộ mặc định 1 hàng 5 hướng (tóc bạc chải mượt rẽ ngôi, búi tròn sau gáy cài trâm vàng); tham chiếu `nam-1-dung-di1.webp`, `mat-ba.webp`. |
| `cong-cu/xuat_ca.py` | Ghi `anh/rig.json` từ `sinh-vat/du-lieu.json`. |
| `nguon/goc/`, `nguon/sheet-nhan-vat-4-huong.webp` | Ảnh gốc nhân vật mềm cũ, chỉ còn làm thước người trong script dựng map, nội thất (`nguoi_thuoc`). |
| `xem/pixel-b.png` | Ảnh duyệt: 4 bộ (mặc định nam, nữ nón lá, Luffy, người nhện) x 5 hướng đứng và khung đi, quăng, kéo, giơ cá, ngồi xe; hàng cuối 4 biểu cảm nam, nữ; phóng 3 lần nearest. |
| `xem/pixel-b-dau.png` | Mỗi tóc, nón, khăn một hàng: 5 hướng đứng tóc ngắn rồi 5 hướng tóc đuôi ngựa (tóc: mặt mặc định của tóc); phóng 2 lần. |
| `xem/pixel-b-do.png` | Mỗi áo, quần, dép một hàng: 5 hướng đứng, khung đi, chờ, kéo, giơ cá, ngồi (hướng xuống), đi, quăng (trái), đi xuống-trái, chờ lên-trái; phóng 2 lần. |
| `xem/pixel-b-mat.png` | Mỗi gương mặt một hàng (tóc mặc định của mặt): 3 hướng có mặt x 4 biểu cảm, rồi đi, giơ cá; phóng 2 lần. |
| `xem/16-nhan-vat-ghep-manh.html` | Trang thử: đi 8 hướng, câu, đổi đồ, đổi biểu cảm, soi x1 đến x3 (nền `xem/nen-ao-lang-pixel-rong.webp`). |

### Cách dựng

- Bắt lưới: cỡ khối k = 403 / 114 px ảnh mỗi px sprite cho mọi sheet nam (người đứng cao 403 px; bề rộng khối tóc giống nhau ở mọi sheet nên cùng cỡ), 540 / 114 cho sheet 2135x736; dò pha lưới từng hình; mỗi khối lấy màu đa số ở lõi khối sau khi ánh xạ Lab về bảng người (viền, nâu than, tóc 2 tông, da 4 tông, má, trắng 3 tông, xanh than 3 tông); bỏ pixel lẻ; lọc đa số 3x3 trong các tông da để da không lốm đốm.
- Đầu dùng chung theo hướng: đầu của khung đứng (các hàng trên `CAT`, hàng cằm) là đầu tham chiếu; mỗi khung khác dò độ dời đầu (khớp lớp màu đầu tham chiếu), bỏ vùng đầu của khung đó rồi đặt đầu tham chiếu theo độ dời, nên đầu không méo, không giật giữa các khung.
  Nắm tay vẽ trước mặt (quăng, kéo) giữ lại thành lớp vẽ sau đầu (`TAY_TRUOC`: hộp theo toạ độ khung đã bắt lưới, khoá `<hướng>/<khung>/t` trong atlas).
- Tách lớp bộ mặc định theo màu trên mỗi khung: ba lỗ (trắng), quần đùi (xanh than, thành phần ở thân), dép (xanh than, thành phần ở đáy khung), mỗi lớp kèm viền kề; thân trần là khung đó với ba lỗ, dép tô màu da gần nhất, quần thành da và quần lót trắng ở mép trên.
- Đầu: tóc là tóc (2 tông) và viền dính tóc; đầu trọc giữ vùng mặt, tai, sọ (khối đầu bóc gai tóc, co lại) tô da 2 tông, viền ngoài; mặt là mảnh nét mặt (mày, mắt, má, miệng cùng da quanh) trong hộp nét mặt, chỉ ở 3 hướng nhìn thấy mặt.
- Nữ: khớp thân khung đứng nữ vào khung đứng nam, lấy tóc (nối với khối tóc trên đầu, dây buộc đổi đỏ) và mặt nữ; thân dùng chung với nam (luật chỉ khác kiểu tóc). Tóc khai `mat: "nu"` nên game vẽ mặt nữ.
- Nón từ ảnh duyệt (nón lá, mũ rơm Luffy): khớp bóng thân và da mặt dưới vào khung đứng nam, nón là vùng chạm mép trên ảnh (không tóc, không viền) cộng mặt dưới vành và viền kề; mặt dưới vành nâu sẫm (`NAU_DUOI`) đổi sang hai tông rơm tối nhất của nón (nâu sẫm ở chóp vành trông như tóc lòi). Mỗi tóc có bản cắt theo từng nón (`<hướng>@<nón>`, `cat_toc_non`): bỏ tóc cao hơn mép trên nón ở cùng cột; từ đáy nón trở lên tới 4 hàng dưới đáy, tóc chỉ được ra ngoài viền đầu trọc tối đa 2 cột (gai tóc không lòi hai bên vành, mũ bảo hiểm, khăn) trừ ô ngay dưới vành; dưới đó giữ nguyên (tóc dài buông, đuôi ngựa). Khe giữa chóp vành rủ thấp và má (nón lá nhìn trước) lấp bằng tông tối nhất ở đáy nón trong lớp tóc đó, chỉ ở ô ngoài đầu (`lap_duoi_vanh`), nên không hở nền.
- Đồ đội đầu PB2 (`NON_KHAC`, vẽ trên chính cậu bé mặc định): khớp khung đứng vào khung đứng nam rồi lấy phần khác đầu nam (so 3x3), khối lớn nhất, lấp lỗ, cắt trên mắt; bỏ ô màu tóc (tóc lòi dưới vành là tóc nam), trừ khăn ca rô `NON_GIU_TOC` dùng đúng màu tóc. Sheet khác cỡ (`k` None trong `NGUON_DAU`) đo cỡ khối theo khoảng mép trên áo ba lỗ tới chân.
- Tóc PB2 (`toc-xoan` nam, `toc-mai-bang` nữ): khớp thân, màu tóc là các màu nhiều nhất ở đỉnh đầu, giữ khối nối với đỉnh (`toc_ngoai`).
- Đồ vẽ bằng code trên mặt nạ vùng của từng khung (đều giữa các khung, theo đúng dáng khung AI):
  - `ao-luffy`: ba lỗ cộng tay áo (da tay trên cách vai không quá 7 px theo đường đi trong tay), đỏ 3 tông theo độ sáng cũ, viền cổ tay áo; hướng nhìn từ trước mở vạt lộ ngực, nẹp tối, cúc vàng.
  - `quan-luffy`: quần đùi cộng 5 px chân dưới, jean 3 tông, gấu lật trắng 2 hàng và viền.
  - `dep-rom-vang`: vùng dép đổi sang rơm vàng 3 tông.
  - Đồ bán PB2 (hàm ở mục "đồ bán vẽ code" của `dung_pixel.py`, đổi màu 3 tông theo độ sáng cũ bằng `doi_tong`): ba lỗ xanh, ba lỗ sọc (sọc theo toạ độ neo), đùi đỏ, đùi kaki, dép lào đỏ là đổi màu lớp mặc định; áo thun in cá, áo phông Tết (tay ngắn 5 px, cổ màu, hình in dán trên ngực), sơ mi ca rô (ca rô theo toạ độ neo, nẹp khuy, cổ bẻ), áo khoác gió (tay dài tới cổ tay, thân dưới xanh than, dải trắng, cổ đứng, khoá kéo), váy hoa (che quần, vạt váy nối 4 px xuống chân, hoa nhí), áo dài đỏ và áo dài Tết (che quần, quần trắng, tay dài viền kim tuyến, cổ đứng, tà trước hẹp từ eo xuống gần mắt cá, Tết thêm hoa mai), quần jean dài (tới mắt cá, chỉ vàng gấu), short kaki (gấu xắn, nắp túi hộp), dép tổ ong và giày thể thao (dép cộng bàn chân, đế xám, lỗ tổ ong hoặc sọc đỏ), khăn rằn quàng cổ (ô nón vẽ trên thân theo khung, `than: true`).
  - `do-nguoi-nhen` (`pixel_them_nguoi_nhen.py`, che quần, dép): vẽ trên lớp thân trần (có cả tay giơ cao mà khung chỉ còn nét viền), thân lấy tông từ ba lỗ, tay chân từ da.
    Đỏ: thân, vai, tay, găng, bốt (dép + 2 px ống chân, cổ bốt viền); xanh dương: sườn dưới nách (1-2 px sát mép thân), 2 ô mép ngoài tay áo dưới vai, quần, ống chân.
    Bỏ nét gấu quần đùi và quai dép (đồ liền không có); ô vải lọt ngoài viền của lớp thân trần thành viền.
    Lưới nâu than 1 px: thân toả 8 tia và 2 vòng từ logo, tay và bốt ô 4 px theo toạ độ neo; logo nhện 7x8 trước ngực (xuống, xuống-trái), nhện 11x11 ở lưng (lên, lên-trái), quanh logo để trống.
  - `mu-nguoi-nhen` (che tóc, mặt, `anDau`): dáng là khối da chính của đầu trọc (bỏ tai rời, chỏm), elip rộng bằng hàng rộng nhất với tâm ở 60% chiều cao (đỉnh tròn, không vượt khối tóc), cằm theo bao lồi.
    Đỏ 3 tông (vành tối lưỡi liềm dưới phải, đốm sáng trên trái); hướng có mặt: 12 tia (chừa 7 px giữa) và 4 vòng từ giữa hai mắt, hai mắt trắng hình giọt nhọn về sống mũi, viền 2 px, bóng hàng dưới; hướng sau: 14 tia và vòng toả từ đỉnh.
- Áo, quần riêng NPC (PB4, `pixel_them_ao_quan.py`, không sheet AI: đồ phải khớp đủ 70 khung, sheet AI chỉ cho dáng đứng): mỗi món là một hàm trên mặt nạ vùng của khung, màu 3 tông theo độ sáng cũ (`doi_tong`), hoạ tiết theo toạ độ neo.
  - Khối chung `ao()`: tay cộc 6 px hoặc dài tới cổ tay; cổ `tron` (lấp khoét ba lỗ nối với cổ, chừa lỗ cổ tròn, viền cổ một màu), `be` (lỗ chữ V, hai vạt cổ nhạt có mép viền), `dung` (dải cổ đứng quanh cổ); vạt phủ xuống quần từ hàng eo (hàng đầu tiên quần phủ quá 60% bề ngang) hoặc bỏ thùng có thắt lưng khoá vàng.
  - Trước khi vẽ, ba lỗ chỉ giữ khối từ 12 ô (bỏ đốm trắng AI vẽ trên chân, kẻo áo tô lên chân); ô màu lạ trong ống quần (bóng gối) gom vào quần dài.
  - Chi tiết: túi nắp có khuy, cầu vai khuy vàng (đỏ ở `ao-cong-an`), quân hiệu đỏ ở vạt cổ (`ao-cong-an`), phù hiệu vàng ngực và tay áo gần (`ao-kiem-lam`), nẹp khuy, khuy tàu (`ao-tap-trang`), nơ đỏ (`ao-so-mi-trang`), hoa Hawaii (`ao-so-mi-hoa-do`, `-vang`), dải răng cưa kem (`ao-len-tap-de`), dây chuyền vàng chữ U (`ao-ba-lo-den-xich`), máy ảnh đeo cổ (`ao-khoac-hong-may-anh`), hai quai và bình ắc quy sau lưng có cọc, dây đỏ (`ao-binh-chich`), khăn vắt vai (`ao-thun-tap-de`), gile mở giữa bốn túi (`ao-gile-cau`).
  - Áo khoác mở vạt (`ao-khoac-da-nau`, `ao-khoac-da-ngoai`): áo trong cổ tròn lộ thành chữ V hẹp dần còn dải 3 px, ve sáng hai bên; tạp dề yếm (chú Bảy) hoặc từ eo (cô Hoa) xoè dần, túi giữa, sau lưng dây chéo và nơ eo, không phủ bàn tay đặt trước bụng.
  - Áo bà ba (nâu, tím, nâu đỏ có khăn rằn của `khan-ran-co`): dài tay, cổ tròn, vạt phủ 5 hàng quần, xẻ tà hai bên, nẹp khuy, hai túi vạt.
  - `ao-dai-xanh-ngoc`, `vay-yem-hong`, `vay-hoa`, `ao-thun-tap-de`, đồng phục, gile, áo bình chích và các quần dài: bản ở `pixel_them_mau_ai.py` (mục sau) đè bản code ở đây.
- Đồ vẽ lại theo mẫu AI (DOB, `pixel_them_mau_ai.py`):
  - Bắt lưới sheet mẫu (cỡ khối theo chiều cao hình hướng xuống, cả bảng trừ màu cấm gốc của map), khớp đầu vào khung đứng nam (lề 14 px hai bên), ép về bảng của món; tông vải xếp lại theo độ sáng màu mẫu so với màu vải nhiều nhất (rất tối thành viền), mảng sáng, tối dưới 3 ô về tông giữa (giữ nét 1 px dài như mép túi, nẹp).
  - Thân áo mẫu (bỏ viền ngoài áo mẫu) dán lên từng khung theo mốc đỉnh ba lỗ, giữa ngực: ô thân chỉ nhận ô thân mẫu, ô tay áo chỉ nhận ô tay áo mẫu; ô không có mẫu giữ khối áo code (`ao()` của `pixel_them_ao_quan.py`).
  - Phần cứng dán nguyên theo mép dưới ba lỗ: tà áo dài (xanh ngọc, viền và thoi kim tuyến) nghiêng theo độ lệch hai bàn chân so với khung đứng (lệch tăng dần từ eo xuống gấu); vạt gile dưới eo; bình ắc quy (khối xám ít sắc cộng dây đỏ trên hông, khép và lấp lỗ, mặt tối bắt thành viền đổi xám than) theo đỉnh ba lỗ, hướng trước chỉ vẽ phần lòi ra ngoài thân, hướng sau phủ cả vai.
    Không đè tay (trừ bình hướng sau) và 5 hàng dưới cùng (bàn chân khi bước).
  - Váy (`vay-hoa`, `vay-yem-hong`): từ eo phủ kín bề ngang quần + 4 px ống, xoè 1 px mỗi 4 hàng theo dáng chân từng khung, sáng mép trái, tối mép phải; váy yếm thêm nếp xếp mỗi 5 cột theo neo, váy hoa rải hoa 3x3 trắng nhuỵ vàng theo neo.
  - Tạp dề chú Bảy: yếm, dây cổ, khăn xanh vắt vai, nơ sau lưng dán từ mẫu; vạt dưới eo vẽ code tới gối rộng bằng hông, xoè dần, nâu 3 tông, túi giữa 7x4 viền chỉ kem đứt.
  - Quần dài (`vung_quan`): quần đùi + da chân trừ bàn chân + mọi ô lạ nối với chúng (đốm trắng, nét tóc AI vẽ trên chân) + chấm viền lẻ và lỗ kín bên trong; tông theo bóng khung: mỗi nhóm màu (da, xanh than, trắng, tóc) lấy màu nhiều nhất làm tông giữa nên quần đùi và da chân cùng tông, lọc đa số 3x3 hai lần rồi mảng sáng, tối dưới 6 ô về giữa.
    Đây là sửa gốc của ống quần rỗ (đốm màu lá, da lấm tấm) ở mọi khung; quần tây, quần công an có đường ly tông tối, jean có chỉ vàng gấu.
- Nón, mũ NPC (PB4, `pixel_them_non_dep.py`): `mu-cong-an` (kê-pi xanh lá, vành đỏ, quân hiệu vàng), `mu-bao-ho` (mũ công trường vàng), `mu-cao-boi`, `mu-kiem-lam` (mũ mềm rêu, phù hiệu vàng), `mu-len` (len mù tạt, bo đỏ, quả bông), `non-rong-vanh` (rơm, dải xanh, nơ sau), `mu-luoi-trai-reu`, `mu-luoi-trai-xanh`.
  Tách như `NON_KHAC` (`tach_non_khac`, bỏ ô màu tóc) nhưng khung đầu tham chiếu nới 20 px mỗi bên (`LE_NGANG`) để vành mũ cao bồi, mũ kiểm lâm, nón rộng vành không bị cắt; cỡ khối đo theo thân (`k_theo_than`).
  Bắt lưới riêng (`bat_sheet_non`): cả bảng trừ màu cấm gốc trong bảng map, nên màu vải PB4 (cấm với sheet cũ) được dùng và mũ rêu, mũ công an giữ đúng xanh; đệm `%TEMP%/xomcau-pixel-dem-<sheet>.pkl`.
  Sau khi tách: ô màu tóc nằm kín trong nón (dải mũ cao bồi nâu sẫm) lấy lại từ bản tách giữ tóc (`lap_toc`); viền không sát vải nón (viền tóc lòi kéo theo thành tua dưới vành) bỏ, kẻ lại viền ngoài (`bo_vien_le`).
- Dép, giày NPC (PB4): `dep-lao-hong` là dép mặc định đổi hồng 3 tông; `giay-da-den`, `giay-vai-den` (`giay_kin`) là dép cộng bàn chân sát dép 3 px đổi đen than 3 tông, viền cổ giày, mỗi chiếc mỗi cột ô dưới cùng là đế (da: than tối; vải: kem `#EADBBD`), giày da có thêm ô trên cùng sáng (bóng da).
- Biểu cảm của mặt Tươi, Xinh sửa trên lưới từ mặt bình thường (`bieu_cam`): chớp mắt (mắt thành vạch), vui (mắt cong, miệng mở có lưỡi), ngạc nhiên (mắt cao thêm 1 px, miệng tròn). Trán của hai mặt này để trống (đầu nền hiện), vệt mép tóc sát mắt lấy màu đầu nền.
- Đầu trọc nền (`pixel_them_mat_toc.py`): mở hình bỏ chỏm, bỏ vệt mép tóc trên trán, lọc tông da; là đầu trọc thật của `dau-troc` (cộng vệt bóng).
- Gương mặt AI (`pixel_them_mat_toc.py`, sheet `nguon/pixel/mat-ong.webp`, `mat-ba.webp`, `mat-ngau.webp`): bắt lưới ở cỡ khối chỉnh theo khoảng cách hai mắt so với mặt Tươi; mỗi cột hướng dời theo tâm mắt (bỏ khối lông mày: khối tối có khối khác ngay dưới), các hàng biểu cảm dời theo bóng hình ô bình thường; lấy vùng trong sọ nền từ trên mày xuống cằm (viền nền giữ nguyên); râu cụ ông là khối xám bạc dưới miệng (cửa sổ hẹp giữa cằm, tới 12 hàng dưới cằm) nối lên cằm, viền 1 px; cụ ông thêm nếp nhăn 1 px bằng code (hai vạch trán, chân chim).
  Mặt cụ bà bỏ tóc bạc AI lọt vào vùng mặt (thái dương, sau tai), chỉ giữ mày (khối bạc nhỏ nằm trọn trong da): tóc AI ghép vào lớp mặt thành mảng phẳng có góc vuông, tam giác lạ.
- Tóc NPC (`pixel_them_mat_toc.py`): `toc-ong-ba` là tóc ngắn đổi bạc (sợi tối thành xám), cắt mái hói trán theo đường cong trên mắt; `toc-no-hong` là đuôi ngựa đổi dây buộc hồng cộng nơ hồng (đỉnh đầu hoặc chỗ buộc); `dau-troc` là vệt bóng trên đầu trọc nền.
- Búi `toc-bui` (`ve_bui`): khối tròn 13x11 px, 3 tông, vòng quấn 1 px, viền; trâm vàng ngắn cắm chéo từ trong búi lên phía sau, thò ngoài búi 2 px ở hướng nghiêng, chéo, nằm trọn trong búi ở hướng sau (không chọc ra đầu, mặt).
  `toc-bui` là tóc đuôi ngựa bỏ đuôi, lấp lỗ, cộng búi ở gáy (`BUI_TAM`, 4 hướng trừ xuống).
- `toc-bui-bac` tách từ sheet `toc-bui-bac.webp` (người dùng chốt vẽ AI; bản vẽ code trông như mũ tắm, bản cắt từ hàng đầu `mat-ba.webp` lệch sọ).
  Đầu AI nhỏ so với thân nên không khớp theo thân như tóc sheet khác: bắt ở cỡ khối `k_theo_than` x 0,93, dời khớp bóng đầu với đầu trọc nền (IoU); lấy ô bạc, trâm vàng và nét tối trong tóc, bỏ khối nhỏ (mày) và khối bắt đầu dưới cằm (áo trắng cùng màu bạc), lấp khe búi - tóc tông tối, sọ nền lòi ra tô tông giữa.
  Tông AI gần trắng phẳng nên hạ một bậc: sáng thành `#D7D5D4`, giữa thành xám bạc `#BDBBB8` (`MAU_CODE` của plugin, nối cuối bảng), tối giữ `#A1A09B`.
- Điểm nắm tay cầm cần (`_TAY`) và điểm ngồi xe (`NGOI`) đo tay trên ảnh ghép có lưới neo; đổi sheet thì đo lại.

### Định dạng `anh/pixel/rig-pixel.json`

- Toạ độ là px sprite, gốc ở neo chân (giữa bàn chân khung đứng cộng độ dời đầu, đáy khung), y hướng xuống; `tiLe`: ô map mỗi px sprite (0,5).
- `huong`: 5 hướng vẽ; `tuThe`: tên khung theo tư thế (`di`: 4 khung một chu kỳ hai bước, `quang`: vung, quăng, vươn theo đoạn của `THOI_QUANG`, `keo`: 2 khung đổi theo lực).
- `dau[huong][khung]`: góc trái trên của đầu so với neo; lớp đầu (đầu trọc, mặt, tóc, nón) có toạ độ so với góc đó.
- `tay[huong][khung]`: nắm tay cầm cần (khung có cần); `ngoi[huong]`: điểm mông chạm yên của khung `ngoi`; `dinhDau[huong]`: đỉnh đầu trọc (so với góc đầu).
- `than`, `dau-troc`, `mat[id]`, `do[ô][món]`: `{ anh, khung }`, `khung[khoá] = [x, y, w, h, ox, oy]` (ô trong atlas, góc so với neo hoặc góc đầu); khoá lớp thân `<hướng>/<khung>` (và `/t` phần vẽ sau đầu), lớp đầu `<hướng>` (tóc thêm `<hướng>@<nón>`), mặt `<hướng>/<biểu cảm>`.
- Món có thể có `che` (ô bị che), `anDau`, `dinh[huong]` (tóc, nón: đỉnh so với góc đầu), `mat` (tóc: id gương mặt mặc định khi bộ đồ không có `mat`), `than` (đồ ô nón vẽ trên thân).
- `tuDo` (món có bản pixel theo ô, tên, thứ tự), `guongMat`, `macDinh` (bộ mặc định nam, nữ, có `mat`): chép từ `du-lieu.json`.
- Bộ đồ trong game (`trangPhuc`, `tp` của NPC, presence) có khoá `toc`, `ao`, `quan`, `dep`, `non`, `mat`; bản lưu cũ không có `mat` thì lấy mặt theo giới (`napS` của `game/gui-man.js`).

### Món đã có bản pixel

Tóc `toc-ngan`, `toc-duoi-ngua`, `toc-xoan`, `toc-mai-bang`; áo `ao-ba-lo-trang`, `ao-ba-lo-xanh`, `ao-ba-lo-soc`, `ao-thun-ca`, `ao-phong-tet`, `ao-so-mi-caro`, `ao-khoac-gio`, `vay-hoa`, `ao-dai-do`, `ao-dai-tet`, `ao-luffy`, `do-nguoi-nhen`; quần `quan-dui-xanh`, `quan-dui-do`, `quan-dui-kaki`, `quan-jean`, `quan-short-kaki`, `quan-luffy`; dép `dep-lao-xanh`, `dep-lao-do`, `dep-to-ong`, `giay-the-thao`, `dep-rom-vang`; nón `non-la`, `mu-tai-beo`, `khan-dong-do`, `mu-rom`, `non-bao-hiem`, `non-ong-sao`, `non-nam-moi`, `khan-ran-doan-ngo`, `khan-ran-co`, `mu-rom-luffy`, `mu-nguoi-nhen`.
Mọi món người chơi mặc được (bán, đồ lễ, đồ người mới) đã có bản pixel.
Đồ riêng NPC (PB4): áo `ao-ba-ba-khan-ran`, `ao-ba-ba-nau`, `ao-ba-ba-tim`, `ao-ba-lo-den-xich`, `ao-binh-chich`, `ao-cong-an`, `ao-dai-xanh-ngoc`, `ao-dong-phuc-xanh`, `ao-gile-cau`, `ao-khoac-da-nau`, `ao-khoac-da-ngoai`, `ao-khoac-hong-may-anh`, `ao-kiem-lam`, `ao-len-tap-de`, `ao-so-mi-bo`, `ao-so-mi-hoa-do`, `ao-so-mi-hoa-vang`, `ao-so-mi-trang`, `ao-tap-trang`, `ao-thun-tap-de`, `ao-thun-xam`, `vay-yem-hong`; quần `quan-cong-an`, `quan-dai-den`, `quan-kiem-lam`, `quan-tap-trang`, `quan-tay-xam`.
Nón `mu-bao-ho`, `mu-cao-boi`, `mu-cong-an`, `mu-kiem-lam`, `mu-len`, `mu-luoi-trai-reu`, `mu-luoi-trai-xanh`, `non-rong-vanh`; dép `dep-lao-hong`, `giay-da-den`, `giay-vai-den`.

### Dựng lại

- `python nhan-vat/cong-cu/dung_pixel.py`: xoá rồi tạo lại `anh/pixel/`, ghi `xem/pixel-b.png`, `pixel-b-dau.png`, `pixel-b-do.png`, `pixel-b-mat.png` và `npc/xem/npc-trang-phuc.png` (khoảng 1 phút; lần đầu sau khi đổi sheet bắt lưới thêm vài phút, đệm ở `%TEMP%/xomcau-pixel-dem*.pkl`). Đường ảnh atlas trong `rig-pixel.json` có `?v=<băm nội dung>` để trình duyệt không dùng atlas cũ với toạ độ khung mới.
- `python nhan-vat/cong-cu/xuat_ca.py`: ghi `anh/rig.json` (mục `ca`) sau khi thêm, sửa sinh vật.
- Thêm món: tên vào `du-lieu.json` (ô, thứ tự tủ đồ), giá hoặc `phatHanh: false` vào `vat-pham/du-lieu.json`; hình: đồ dáng thường vẽ code trong một plugin `cong-cu/pixel_them_<tên>.py` (`them(ctx)`, giao diện ở docstring `Ctx` của `dung_pixel.py`: `ctx.khung`, `ctx.dau_lop`, `ctx.che`, `ctx.an_dau`, `ctx.mat_toc`, `ctx.sheet`; màu mới khai `MAU` hoặc `MAU_CODE`); tóc, đồ đội đầu từ sheet AI 5 hướng (người đứng bộ mặc định, tham chiếu `nam-1-dung-di1.webp`) thì vào `NGUON_DAU` hoặc plugin. Món trong danh mục mà chưa có bản pixel thì lệnh dựng in ra, game vẽ món mặc định của ô.
- Gương mặt mới: sheet GPT Image 2 `nguon/pixel/mat-<id>.webp` như `mat-ong.webp` (tượng bán thân bộ mặc định, 4 hàng biểu cảm x 3 cột hướng có mặt; tham chiếu đầu pixel B 3 hướng và sheet mặt đã có), thêm id vào `pixel_them_mat_toc.py` và `du-lieu.json` mục `guongMat`.

### Chỗ còn yếu

- Một bộ khung AI cho mọi đồ: đồ vẽ code theo dáng khung (tay áo, gấu quần), không có tà áo, váy bay theo chân; khung đi hướng xuống bước ngắn (dáng AI).
- Nắm tay trước mặt lấy theo hộp tay đặt (`TAY_TRUOC`), nên đổi sheet phải đặt lại; mép hộp có thể kéo theo 1-2 px mặt cũ của khung.
- Mặt nam ở góc chéo và nghiêng là nét AI bắt lưới (miệng mảnh); biểu cảm chớp mắt để lại mảng da phẳng chỗ mắt.
- Bộ người nhện vẽ code (GPT Image 2 chặn mọi lượt, kể cả mô tả chung): lưới là tia và vòng hình học, không có nét tay; mắt đặt theo mắt lớp mặt Tươi nên nằm thấp trên đầu chibi; khung `gioCa` tay giơ chỉ có nét viền (thân trần cũng vậy).
- Đồ PB2 vẽ code theo dáng khung bộ mặc định: áo dài, váy không bay theo chân khi đi (tà là hộp cứng theo eo), tay áo dài theo đường đi trong da tay nên khung tay vung lộ cổ tay ngắn; khăn rằn quàng cổ chỉ là vòng và một đầu rủ, không vắt qua vai như bản mềm.
- Nón PB2 tách từ cậu bé mặc định: tóc dưới vành là tóc người mặc (cắt theo mép trên nón và kẹp sát viền đầu); nón ông sao và nón giấy hẹp hơn đầu nên tóc hiện hai bên, ôm đầu; mũ tai bèo, mũ rơm sáng tối hơi khác bản mềm.
- Áo, quần NPC (PB4) vẽ code trên dáng khung bộ mặc định: vạt áo bà ba, tạp dề cô Hoa là hộp cứng theo eo, không bay theo chân; ở khung quăng, kéo (tay trước ngực) túi bị tay che.
- Đồ theo mẫu AI (DOB): thân áo mẫu dán theo mốc nên ở khung xoay người (quăng, kéo) túi, quai lệch thân 1-2 px; mẫu đồng phục còn vân vẽ tay nên mặt vải có vài vệt tông; tay áo dài vẫn theo đường đi trong da tay.
- Khung `xuong-trai/quang1`, `quang3`, `keo2` (cả `xuong`): AI vẽ ba lỗ thấp, ngực giữa cằm và ba lỗ là da liền với cánh tay giơ trước ngực, nên mọi áo (cũ và DOB) để hở ngực, tay áo không phủ cánh tay ở các khung này.
- Nón NPC (PB4) tách từ cậu bé mặc định như nón PB2: tóc dưới vành là tóc người mặc; mặt dưới vành nón rộng vành bắt sang tông da; khe dây cài mũ lưỡi trai hướng lên luôn màu tóc nâu đen (cả khi người đội đầu trọc, tóc bạc).
  Giày đen chỉ khác viền ở tông sáng nên ở cỡ thật đọc là khối tối, đường quai dép lào cũ còn thành nét trong giày.
- Đồ PB2 vẽ trên ba lỗ (`ao_tay`) còn tô cả đốm trắng AI vẽ lẻ trên chân (vd khung `xuong/di3`) thành màu áo; đồ PB4 đã lọc (`_sach` trong `pixel_them_ao_quan.py`).
- Ở s lẻ (3) mỗi px sprite 1,5 px thiết bị nên khối không đều; s = 1 (Xa trên màn nhỏ) lọc tuyến tính nên nhân vật mềm hơn cảnh.
- NPC chưa có tư thế riêng (rót chè, vá lưới, đánh cờ...): chỉ 8 tư thế chung; tạp dề, váy, tà áo là hộp cứng theo eo, không đung đưa khi đi; khăn rằn quàng cổ chiếm ô nón nên không đội nón cùng lúc.
- Gương mặt AI (Cụ ông, Cụ bà, Giang hồ) lấy vùng mặt trong sọ nền nên nét ở mép mặt (tóc mai, tai AI) có thể sót vài px xám; râu cụ ông trên áo ba lỗ trắng ít tách; hướng ngang râu là khối thẳng; biểu cảm đổi bằng ô AI riêng nên mỗi biểu cảm lệch nhau 1 px là có thể.
- Đồ lễ: người câu giả chọn đồ từ mọi món phát hành nên có thể đội nón ông sao, mặc áo dài Tết ngoài dịp lễ.
- Ảnh GUI của bộ đồ pixel phóng nearest khi mỗi px sprite ra từ 2 px thiết bị hoặc số nguyên, còn lại co mịn.

### Biến thể thử thân Meowa

Bản thử (chưa chốt), game bật bằng `?than=meowa`: chỉ người chơi dùng, người khác, ảnh GUI, bản lưu giữ bộ chuẩn.

- Nguồn `nguon/pixel/meowa/` (Meowa, 1 px ảnh = 1 px sprite, nền đã xoá): `dung-<hướng>.png` 5 hướng, `di-trai-1..4.png`, `di-xuong-trai-1..4.png`.
  Đứng: `character-multi-view-run` (pixel, 纵版, ràng buộc đứng nghiêm cùng cỡ) từ thân nam vẽ lại theo nhân vật game; `xuong` = front, `trai` = right (quay trái), `len` = back, `len-trai` = iso_back_left, `xuong-trai` = khung 5 của dáng đi xuống-trái (chân gần khép nhất).
  Đi: `animate-run` (pixel-engine-v1.1, standard, 8 khung, walk, không xoá nền, nền xám xoá bằng code) từ khung đứng trai và iso_front_left; lấy khung 2, 4, 6, 0 làm di1-4 (bước, qua, bước, qua như khung cũ).
- `dung_pixel.py` dựng bộ chuẩn rồi `dung(nap_meowa())` ghi `anh/pixel/meowa/` (cùng định dạng `rig-pixel.json`): khung Meowa thay khung cùng khoá, khung khác (đi 3 hướng kia, quăng, chờ, cắn, kéo, giơ cá, ngồi) giữ khung cũ.
- Khung Meowa (`than_meowa`): đầu nam tham chiếu (tóc, mặt, nón, đầu trọc như bộ chuẩn) đặt theo mốc áo ba lỗ (hàng trên cùng, giữa 6 hàng đầu của khối trắng lớn nhất); bỏ đầu Meowa trên hàng cằm của đầu đặt vào và khối tóc Meowa chạm mép cắt; cổ (cằm tới đỉnh áo) lấy của khung đứng nam để nét cằm, gáy liền đầu. Neo x theo giữa vùng dép khung đứng Meowa.
- Áo, quần, dép vẽ code (cả plugin) chạy trên mặt nạ vùng của khung Meowa nên bám dáng mới; mẫu đồ AI (`pixel_them_mau_ai.py`) khớp theo `ctx.than_ref` (thân khung đứng nam) rồi dán theo mốc.
- Chỗ lệch: hai hướng chéo Meowa vẽ thân to hơn (vai tới chân 57-59 px so với 48-51 px ở trước, sau, nghiêng), người đứng chéo cao 120-121 px so với 111-113 px; `len-trai` đứng là dáng bước chân (multi-view vẽ chéo luôn bước, hai lần chạy đều vậy).
  Ba hướng đi cũ (xuong, len-trai, len) đổi dáng giữa đứng (Meowa) và đi (cũ). Đầu cũ trên thân Meowa: chưa vẽ lại tóc, nón theo đầu Meowa.

## Bản thử nhân vật mềm (`?mem=1`, chưa chốt)

Bản thử để người dùng quyết có chuyển cả game sang kiểu mềm (không pixel) hay không; không có `?mem=1` thì game y như cũ.
Game mở ở Phố Cầu Son nền mềm (`map/README.md` mục 14.7), bản lưu riêng khoá `xom-cau:choi:mem`, lần đầu mặc bộ Luffy, bỏ hướng dẫn, có cần và 99 mồi.

- Rig: rig ghép mảnh cũ (trước pixel B, lấy thẳng từ git ở mốc `09b4d32^`) rút còn 3 hướng vẽ `xuong`, `trai`, `len`; phải lật trái, hướng chéo vẽ bằng hướng ngang (4 hướng nhìn).
- Mỗi tay, chân một mảnh, không khuỷu, không gối; 6 khớp xoay: 2 vai, 2 hông, cổ (đầu), hông thân (thân nghiêng khi quăng, kéo ở hướng trái).
- Chồng lấn ở khớp: tay, chân vẽ sau thân được thêm một đĩa đặc quanh khớp (bán kính nửa bề ngang chi, khoảng 3-4 ô, cắt ở đỉnh chi), màu lấy từ điểm không viền gần nhất của chi; lúc đứng đĩa khuất dưới mép thân, lúc xoay thì lấp khe nách, háng; ngoài ra mảnh cũ đã có viền chung 4 px ảnh (khoảng nửa ô) giữa các mảnh. Đã thử nới thêm dải 4 ô dọc chi trong dáng thân: tay giơ cao thì dải lộ thành vệt loang, nên bỏ.
- Góc xoay giới hạn trong `game/rig-mem.js`: tay 60 độ (giơ cá 95 độ), chân 26 độ; cú quăng phần lớn do cần xoay, tay chỉ nhích (hướng lên tay cầm cần chỉ xoay 6-16 độ để không hở nách).
- Đồ: lớp gắn vào xương như rig cũ; `anNen`: món thay hẳn ảnh nền của xương (bộ Luffy đã có da), `tocHien`: vùng tóc còn hiện khi đội nón.
- Bộ Luffy (`ao-luffy`, `quan-luffy`, `dep-rom-vang`, `mu-rom-luffy`, tóc `toc-ngan`): GPT Image 2 vẽ lại người mặc định 3 hướng (ảnh tham chiếu ghép từ mảnh cũ) mặc bộ Luffy (`nguon/mem/luffy-3-huong.webp`), rồi vẽ lại ảnh đó chỉ giữ mũ (`nguon/mem/luffy-non.webp`).
- Tách mảnh tự động: khớp tỉ lệ, dời ảnh vẽ lại vào người mặc định theo mặt nạ thân dưới cổ (IoU 0,94-0,98); mỗi điểm về xương phủ nó ở người mặc định (điểm ngoài về xương gần nhất); trong mỗi xương, vải jean xanh và gấu trắng là quần, còn lại là áo (thân, tay) hoặc dép (chân); chỗ khuất (dưới tay, sườn) lấp theo dáng mảnh nền bằng màu vải gần nhất rồi làm mịn; tay xa, chân xa hướng trái là bản tối 0,82 của tay, chân gần.
- Đồ có bản mềm: mặc định nam, nữ, bộ Luffy và các món NPC Phố, người câu giả (`DO_GIU` trong `cong-cu/dung_mem.py`); món khác vẽ món mặc định của ô.
- Dựng: `python nhan-vat/cong-cu/dung_mem.py` (khoảng 1,5 phút) ghi `anh/mem/rig-mem.json` + 2 trang atlas; `python nhan-vat/cong-cu/dung_mem.py tham-chieu` ghi ảnh tham chiếu đưa GPT Image 2.
- Soát: `nhan-vat/xem/mem.html?k=3` (hàng hướng, cột tư thế; `?bo=macdinh` cho bộ mặc định).
- Chỗ còn yếu: mặt chỉ có một gương mặt (không Cụ ông, Cụ bà, Giang hồ); không có tư thế ngồi xe mềm, xe, thú cưng vẫn pixel; hướng trái khi tay gần giơ cao vẫn thấy vệt lấp màu hơi loang ở sườn; tóc, áo của người vẽ lại khác chút so với mảnh cũ nên mép cổ, vai chỉ khớp ở mức nhìn cỡ thật.

## Bộ đồ NPC và đồ bán

Mỗi NPC một bộ đọc ra nghề ngay từ xa; ảnh duyệt mọi NPC, NPC động: `npc/xem/npc-trang-phuc.png` (dựng cùng `dung_pixel.py`).

### Đồ riêng NPC Phố Cầu Son

| NPC | Bộ | Món mới |
| --- | --- | --- |
| Chú Bảy (cà phê vỉa hè) | áo thun trắng, tạp dề nâu có túi, khăn xanh vắt vai, quần dài đen | `ao-thun-tap-de` |
| Anh Tuấn (tiệm đồ câu) | áo thun cam, gile câu cá rêu nhiều túi, quần đùi xanh, mũ lưỡi trai rêu | `ao-gile-cau`, `mu-luoi-trai-reu` |
| Cô Mai (shop thời trang) | áo dài xanh ngọc viền kim tuyến, tóc búi cài trâm | `ao-dai-xanh-ngoc`, `toc-bui` |
| Bé Na (tiệm thú cưng) | váy yếm hồng có túi trái tim, áo thun trắng, tóc kẹp nơ hồng, dép hồng | `vay-yem-hong`, `toc-no-hong`, `dep-lao-hong` |
| Chị Hai (showroom xe) | sơ mi trắng tay dài nơ cổ đỏ, thắt lưng, quần tây xám có ly, giày da đen | `ao-so-mi-trang`, `quan-tay-xam`, `giay-da-den` |
| Cô Ba (xe bánh mì) | áo bà ba tím, nón lá, quần dài đen | `ao-ba-ba-tim` |
| Bà Sáu (quầy cá) | áo bà ba nâu đỏ, khăn rằn ca rô quàng cổ, tóc búi bạc | `ao-ba-ba-khan-ran`, `toc-bui-bac` |
| Ông Tư (tập dưỡng sinh) | bộ đồ tập trắng lụa khuy tàu, giày vải đen đế kem, tóc bạc râu bạc | `ao-tap-trang`, `quan-tap-trang`, `giay-vai-den` |
| Bác tài xe khách | đồng phục xanh cổ bẻ, hai túi ngực, mũ lưỡi trai xanh, giày da đen | `ao-dong-phuc-xanh`, `mu-luoi-trai-xanh` |

- Tóc búi của cô Mai: tóc đuôi ngựa bỏ đuôi, búi tròn cài trâm sau gáy (vẽ code); tóc búi bạc của bà Sáu, bà Năm tách từ sheet GPT `toc-bui-bac.webp` (tóc chải mượt rẽ ngôi, búi tròn sau gáy, 5 hướng).

### Đồ bán cho người chơi

Giá ở `vat-pham/du-lieu.json` mục `do`; Shop cô Mai (Phố Cầu Son) bán mọi món có giá, Ông Ba (Bến Cây Gạo) chỉ bán đồ quê (`chiBan.do` trong `npc/du-lieu.json`).
Món có `le` (id lễ trong `choi-chung/du-lieu.json`) là đồ lễ: chỉ hiện ở chợ trong dịp đó (`duocBan` của `game/gui-man.js`), mua rồi thì mặc quanh năm.
Ảnh duyệt `xem/pixel-b-do.png`, `pixel-b-dau.png`; NPC mặc được đồ bán (chị Thảo để tóc mái bằng), người câu giả mặc ngẫu nhiên mọi món phát hành.
Tủ đồ: món chưa có hiện chú thích người bán (`nguoiBanDo` trong `game/gui-man.js`): có người bán ngay map đang đứng thì chỉ ghi người đó ("Mua của Ông Ba ngay ở Bến Cây Gạo"), không thì liệt kê người bán kèm tên map; chỉ tính NPC đứng ở map đang mở (đọc từ JSON các map).

| Món | Ô | Bộ | Ông Ba bán |
| --- | --- | --- | --- |
| `ao-thun-ca` | áo | áo thun xanh trời tay ngắn, cổ kem, in con cá cam trước ngực (hướng nghiêng cá nhỏ ở ngực) | |
| `ao-phong-tet` | áo | áo phông đỏ, cổ vàng, in cành mai vàng trước ngực, sau lưng một bông | |
| `ao-so-mi-caro` | áo | sơ mi ca rô đỏ xanh than tay ngắn, cổ bẻ, nẹp khuy, túi ngực | |
| `ao-khoac-gio` | áo | áo khoác gió dài tay, thân trên xanh ngọc, thân dưới xanh than, dải trắng ở ranh, cổ đứng trắng, khoá kéo | |
| `vay-hoa` | áo (che quần) | váy liền xanh nhạt tay ngắn, xoè tới trên gối, rải hoa nhí trắng nhuỵ vàng | |
| `quan-jean` | quần | quần dài jean xanh, đường may vàng | |
| `quan-short-kaki` | quần | quần short kaki tới trên gối, bo gấu xắn, nắp túi hộp | |
| `dep-to-ong` | dép | dép tổ ong trắng kín mũi, lỗ tổ ong xanh xám | có |
| `giay-the-thao` | dép | giày thể thao trắng, sọc và gót đỏ, đế xám | |
| `toc-xoan` | tóc | tóc xoăn nâu hạt dẻ, lọn tròn | |
| `toc-mai-bang` | tóc | tóc bob ngang cằm, mái cắt ngang, phủ tai | |
| `mu-rom` | nón | mũ rơm vàng dải xanh lá sẫm, code đổi dải đỏ của sheet AI và giữ sáng tối, tránh dáng mũ nhân vật có bản quyền | có |
| `non-bao-hiem` | nón | nón bảo hiểm nửa đầu xanh bạc hà, sọc trắng, kính chắn nâu (sheet AI) | |
| `khan-ran-co` | nón | khăn rằn đen kem bản lớn, ô ca rô 1,5 ô map, một đầu rủ trước ngực, đầu kia vắt trùm đầu vai (hướng xuống: vai bên trái ảnh) rồi rủ xuống lưng; đeo ở ô nón nên không đội nón cùng lúc | có |
| `ao-dai-tet` | áo (che quần) | áo dài Tết đỏ (`ao_dai` với `mai=True`): dáng, viền kim tuyến như áo dài đỏ, in cành mai vàng nhuỵ cam trên tà trước (hướng lên: tà sau, hướng nghiêng thêm một bông ở tà sau) thay chữ thập kim tuyến, một bông trước ngực; vị trí ở `MAI_TA` | có, dịp Tết (`le: "tet"`) |
| `non-ong-sao` | nón | mũ giấy Trung Thu: chụp đỏ viền vàng, hai tua vàng, ngôi sao giấy bóng đỏ khung vàng dựng trên chụp (sheet AI, sao vẽ nhỏ để cả nón cao không quá bề ngang: khung nới chỉ chừa 110 px trên đỉnh khung gốc) | có, dịp Trung Thu (`le: "trung-thu"`) |
| `khan-ran-doan-ngo` | nón | khăn rằn ca rô nâu than kem quấn đầu kiểu nông dân, đuôi khăn thắt bên tai (sheet AI 1 hàng, lỗ giữa lấp như khăn đóng) | có, dịp Đoan Ngọ (`le: "doan-ngo"`) |
| `non-nam-moi` | nón | nón giấy chóp sọc chéo đỏ, vàng, kem, chấm bi, quả bông vàng trên đỉnh, đai vàng dưới vành; nhỏ (0,64 bề rộng đầu) để chóp không vượt khung nới | có, dịp Tết Dương Lịch (`le: "tet-duong-lich"`) |

### Đồ riêng NPC Đồi Thông

| NPC | Bộ | Món mới |
| --- | --- | --- |
| Anh Kiệt (trạm cắm trại) | áo khoác dã ngoại cam mở vạt lộ áo thun xanh lá, hai túi ngực, short kaki, giày thể thao, mũ len vàng mù tạt bo đỏ có quả bông | `ao-khoac-da-ngoai`, `mu-len` |
| Cô Hoa (vườn dâu) | áo len đỏ đô hoa văn răng cưa kem, tạp dề làm vườn xanh rêu có túi, nón rộng vành rơm dải xanh, dép tổ ong | `ao-len-tap-de`, `non-rong-vanh` |
| Chú Ba (bãi ngựa) | sơ mi bò dài tay hai túi nắp, quần jean, giày da, mũ cao bồi nâu | `ao-so-mi-bo`, `mu-cao-boi` |
| Bác Lâm (kiểm lâm) | đồng phục kiểm lâm xanh rêu (cầu vai, hai túi, phù hiệu vàng), quần cùng màu, mũ kiểm lâm có huy hiệu | `ao-kiem-lam`, `quan-kiem-lam`, `mu-kiem-lam` |
| Chị Thảo (chụp ảnh check-in) | áo khoác hồng khoá kéo, máy ảnh đeo cổ, quần jean, giày thể thao, tóc mái bằng | `ao-khoac-hong-may-anh` |
| Bác tài xe khách Đồi | áo khoác da nâu ve to lộ áo trong xám, quần dài đen, giày da | `ao-khoac-da-nau` |

### Đồ riêng NPC động

Mỗi NPC động một bộ theo phong cách riêng (`npc/npc-dong.json`); ảnh duyệt `npc/xem/npc-trang-phuc.png` (cùng các NPC đứng).

| NPC | Bộ | Món mới |
| --- | --- | --- |
| Anh Lê Phú (dân chơi bờ sông) | đầu trọc, ba lỗ đen than, dây chuyền vàng to bản, quần jean, dép lào xanh | `dau-troc`, `ao-ba-lo-den-xich` |
| Bác Huấn (thầy đạo lý) | tóc ngắn, sơ mi hoa đỏ Hawaii cộc tay, quần tây xám, giày da đen | `ao-so-mi-hoa-do` |
| Anh Lâm Dẻ (diễn viên hài) | tóc xoăn, sơ mi hoa vàng Hawaii cộc tay, quần jean, giày thể thao | `ao-so-mi-hoa-vang` |
| Tư Chích (chích điện cá) | tóc ngắn, áo thun kaki rêu đeo bình ắc quy trên lưng, quần đùi xanh, mũ tai bèo | `ao-binh-chich` |
| Thầy Lộc (thợ hồ dạy câu) | tóc ngắn, áo thun xám thợ hồ cộc tay, quần dài đen, dép tổ ong, mũ bảo hộ | `ao-thun-xam`, `mu-bao-ho` |
| Công an xã (công an 1 & 2) | đồng phục công an xã xanh ô liu dài tay (cầu vai, hai túi nắp), quần cùng họ màu có ly, giày da đen, mũ công an xã | `ao-cong-an`, `quan-cong-an`, `mu-cong-an` |

- Gương mặt NPC (`mat` trong `tp`): Cụ ông cho Ông Ba, cụ Tám, cụ Chín, ông Tư, bác Lâm; Cụ bà cho bà Năm, bà Sáu; Giang hồ cho Anh Bảnh, Anh Lê Phú, Tư Chích, Ba Chọi, bác Huấn; còn lại Tươi, Xinh.
- Bình ắc quy của Tư Chích: hướng xuống thấy hai quai đen qua vai; hướng lên thấy bình xám đậm, hai cọc và dây đỏ; hướng nghiêng bình nằm sau lưng.

## Nhân vật 2D vẽ mềm (Hướng A — Đợt 1)

Chạy mặc định trên nhánh `feat/huong-a-dot-1` (tắt về pixel cũ bằng `?mem=0`). Không dùng Spine; dựng rig lắp mảnh tuyến tính có mipmap (`game/rig-mem.js`, `anh/mem/rig-mem.json`, `atlas-0.png`, `atlas-1.png`) với tỷ lệ chibi ~1,7 đầu, viền nâu đậm `#3F2E2B` đồng bộ Bãi Biển, LUT nắng ấm và bóng đất 2 lớp `multiply` (`game/canh.js`).

- **Nguồn vẽ mới (`nguon/mem/`)**: 3 sheet nhân vật 3 hướng (`nam-chuan-3-huong.jpg`, `nu-chuan-3-huong.jpg`, `ao-khoac-3-huong.jpg`), 1 sheet 6 biểu cảm có tròng mắt nâu vàng + chấm sáng (`bieu-cam-6.jpg`) và 1 sheet 4 nón tách rời 3 hướng (`non-4-mau.jpg`).
- **Pipeline xử lý mềm (`cong-cu-chung/xu_ly_mem.py`)**: tách nền sạch, khử quầng viền, xoá chấm vụn, làm mượt mép alpha, gia cố viền `#3F2E2B`, áp LUT nắng ấm, thu nhỏ premultiplied alpha và kiểm tra chất lượng mảnh tự động.
- **Lệnh dựng lại**:
  - Nhân vật mềm: `python nhan-vat/cong-cu/dung_mem.py` -> ghi `anh/mem/` (392 mảnh, 0 cảnh báo vụn) và ảnh duyệt `xem/soat-rig-mem.png`.
  - Thú cưng & xe mềm: `python vat-pham/cong-cu/dung_mem_vp.py` -> ghi `vat-pham/anh/thu-cung-mem/`, `vat-pham/anh/xe-mem/`, cập nhật 12 ảnh thẻ mượt và ảnh duyệt `vat-pham/xem/soat-thu-xe-mem.png`.
  - Icon GUI mềm: `python gui/cong-cu/lam_icon.py` -> ghi đủ 57 icon 160x160 `.webp` vào `gui/anh/icon/` và ảnh duyệt `gui/xem/xem-icon.png`.
  - Trang kiểm tra tư thế rig: `nhan-vat/xem/mem.html?k=2`.
