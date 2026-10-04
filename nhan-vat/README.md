# Nhân vật

Nhân vật người chơi, NPC và người câu giả có hai đường vẽ, game tự chọn theo bộ đồ đang mặc (`game/rig-nhan-vat.js`):

- Pixel B (người dùng chốt sau bản thử A, B): khung pixel vẽ sẵn 5 hướng x 14 khung, 2 px sprite mỗi ô map, người cao khoảng 114 px sprite, mỗi ô đồ một lớp cùng neo. Người chơi, người thật khác, người câu giả luôn vẽ pixel: ô đang mặc món chưa có bản pixel tạm vẽ món pixel cùng ô (`thayPixel`), bản lưu giữ nguyên, Tủ đồ ghi "Chưa có bản pixel" dưới món đó. NPC, NPC động vẽ pixel khi mọi món có bản pixel.
- Rig ghép mảnh mềm (cũ, đang chuyển dần sang pixel): một thân chung, tóc, áo, quần, dép, nón là lớp gắn vào xương, lọc tuyến tính có mipmap. NPC, NPC động có món chưa có bản pixel thì cả người vẽ đường này; ảnh GUI (Tủ đồ, avatar) của bộ có món chưa có pixel cũng vẽ đường này.

## Nhân vật pixel B

### Có gì ở đâu

| Đường | Nội dung |
| --- | --- |
| `nguon/pixel/nam-<n>-<khung>-<khung>.webp` | 7 sheet GPT Image 2 của nam mặc bộ mặc định, mỗi sheet 2 hàng (khung) x 5 cột (xuong, xuong-trai, trai, len-trai, len): dung, di1-di4, quang1-quang3, cho, can, keo1-keo2, gioCa, ngoi (ngồi xe, không vẽ xe). Ảnh tham chiếu: `nam-1-dung-di1.webp` cho các sheet sau, nó lấy ảnh nam 5 hướng người dùng đã duyệt. |
| `nguon/pixel/nu-dung.webp` | Nữ đứng 5 hướng, tóc đuôi ngựa, không nón: nguồn tóc nữ và mặt nữ (có mi). |
| `nguon/pixel/nu-non-la-5-huong.webp`, `luffy-5-huong.webp` | Ảnh người dùng đã duyệt (nữ đội nón lá, Luffy): nguồn nón lá và mũ rơm Luffy 5 hướng. |
| `nguon/pixel/toc-xoan-mai-bang.webp`, `non-tai-beo-rom.webp`, `non-bao-hiem-khan-dong.webp`, `non-ong-sao-nam-moi.webp`, `khan-ran-doan-ngo.webp` | Sheet GPT Image 2 (PB2) của tóc, đồ đội đầu: người đứng bộ mặc định 5 hướng, mỗi hàng một món (danh sách ở `NGUON_DAU`); tham chiếu `nam-1-dung-di1.webp` và ảnh món mềm cắt từ `xem/do-ban.png`. |
| `cong-cu/dung_pixel.py` | Lệnh dựng: bắt lưới, ép bảng, tách đầu và thân, tách lớp, vẽ đồ bằng code, biểu cảm, atlas, `rig-pixel.json`, ảnh duyệt. |
| `cong-cu/pixel_luoi.py` | Bắt lưới ảnh AI về lưới sprite (cỡ khối số thực chung cho sheet, dò pha từng hình), ép bảng màu, alpha cứng. |
| `cong-cu/mau-them-pixel.json` | 7 màu nối sau bảng map cho nhân vật (tóc, quần xanh than, da tối, má) và các màu cấm ánh xạ (trắng tinh, viền GUI, mái rơm). |
| `anh/pixel/<ô>-<món>.png`, `than.png`, `dau-troc.png`, `mat-nam.png`, `mat-nu.png` | Atlas mỗi món một ảnh (thêm món không đổi ảnh món cũ). |
| `anh/pixel/rig-pixel.json` | Định dạng ở mục sau. |
| `xem/pixel-b.png` | Ảnh duyệt: 4 bộ (mặc định nam, nữ nón lá, Luffy, người nhện) x 5 hướng đứng và khung đi, quăng, kéo, giơ cá, ngồi xe; hàng cuối 4 biểu cảm nam, nữ; phóng 3 lần nearest. |
| `xem/pixel-b-dau.png` | Mỗi tóc, nón, khăn một hàng: 5 hướng đứng tóc ngắn rồi 5 hướng tóc đuôi ngựa (tóc: nam, nữ cùng bộ đồ); phóng 2 lần. |
| `xem/pixel-b-do.png` | Mỗi áo, quần, dép một hàng: 5 hướng đứng, khung đi, chờ, kéo, giơ cá, ngồi (hướng xuống), đi, quăng (trái), đi xuống-trái, chờ lên-trái; phóng 2 lần. |

### Cách dựng

- Bắt lưới: cỡ khối k = 403 / 114 px ảnh mỗi px sprite cho mọi sheet nam (người đứng cao 403 px; bề rộng khối tóc giống nhau ở mọi sheet nên cùng cỡ), 540 / 114 cho sheet 2135x736; dò pha lưới từng hình; mỗi khối lấy màu đa số ở lõi khối sau khi ánh xạ Lab về bảng người (viền, nâu than, tóc 2 tông, da 4 tông, má, trắng 3 tông, xanh than 3 tông); bỏ pixel lẻ; lọc đa số 3x3 trong các tông da để da không lốm đốm.
- Đầu dùng chung theo hướng: đầu của khung đứng (các hàng trên `CAT`, hàng cằm) là đầu tham chiếu; mỗi khung khác dò độ dời đầu (khớp lớp màu đầu tham chiếu), bỏ vùng đầu của khung đó rồi đặt đầu tham chiếu theo độ dời, nên đầu không méo, không giật giữa các khung.
  Nắm tay vẽ trước mặt (quăng, kéo) giữ lại thành lớp vẽ sau đầu (`TAY_TRUOC`: hộp theo toạ độ khung đã bắt lưới, khoá `<hướng>/<khung>/t` trong atlas).
- Tách lớp bộ mặc định theo màu trên mỗi khung: ba lỗ (trắng), quần đùi (xanh than, thành phần ở thân), dép (xanh than, thành phần ở đáy khung), mỗi lớp kèm viền kề; thân trần là khung đó với ba lỗ, dép tô màu da gần nhất, quần thành da và quần lót trắng ở mép trên.
- Đầu: tóc là tóc (2 tông) và viền dính tóc; đầu trọc giữ vùng mặt, tai, sọ (khối đầu bóc gai tóc, co lại) tô da 2 tông, viền ngoài; mặt là mảnh nét mặt (mày, mắt, má, miệng cùng da quanh) trong hộp nét mặt, chỉ ở 3 hướng nhìn thấy mặt.
- Nữ: khớp thân khung đứng nữ vào khung đứng nam, lấy tóc (nối với khối tóc trên đầu, dây buộc đổi đỏ) và mặt nữ; thân dùng chung với nam (luật chỉ khác kiểu tóc). Tóc khai `mat: "nu"` nên game vẽ mặt nữ.
- Nón từ ảnh duyệt (nón lá, mũ rơm Luffy): khớp bóng thân và da mặt dưới vào khung đứng nam, nón là vùng chạm mép trên ảnh (không tóc, không viền) cộng mặt dưới vành và viền kề. Mỗi tóc có bản cắt theo từng nón (`<hướng>@<nón>`): bỏ tóc cao hơn mép trên nón ở cùng cột.
- Đồ đội đầu PB2 (`NON_KHAC`, vẽ trên chính cậu bé mặc định): khớp khung đứng vào khung đứng nam rồi lấy phần khác đầu nam (so 3x3), khối lớn nhất, lấp lỗ, cắt trên mắt; bỏ ô màu tóc (tóc lòi dưới vành là tóc nam), trừ khăn ca rô `NON_GIU_TOC` dùng đúng màu tóc. Sheet khác cỡ (`k` None trong `NGUON_DAU`) đo cỡ khối theo khoảng mép trên áo ba lỗ tới chân.
- Tóc PB2 (`toc-xoan` nam, `toc-mai-bang` nữ): khớp thân, màu tóc là các màu nhiều nhất ở đỉnh đầu, giữ khối nối với đỉnh (`toc_ngoai`).
- Đồ vẽ bằng code trên mặt nạ vùng của từng khung (đều giữa các khung, theo đúng dáng khung AI):
  - `ao-luffy`: ba lỗ cộng tay áo (da tay trên cách vai không quá 7 px theo đường đi trong tay), đỏ 3 tông theo độ sáng cũ, viền cổ tay áo; hướng nhìn từ trước mở vạt lộ ngực, nẹp tối, cúc vàng.
  - `quan-luffy`: quần đùi cộng 5 px chân dưới, jean 3 tông, gấu lật trắng 2 hàng và viền.
  - `dep-rom-vang`: vùng dép đổi sang rơm vàng 3 tông.
  - Đồ bán PB2 (hàm ở mục "đồ bán vẽ code" của `dung_pixel.py`, đổi màu 3 tông theo độ sáng cũ bằng `doi_tong`): ba lỗ xanh, ba lỗ sọc (sọc theo toạ độ neo), đùi đỏ, đùi kaki, dép lào đỏ là đổi màu lớp mặc định; áo thun in cá, áo phông Tết (tay ngắn 5 px, cổ màu, hình in dán trên ngực), sơ mi ca rô (ca rô theo toạ độ neo, nẹp khuy, cổ bẻ), áo khoác gió (tay dài tới cổ tay, thân dưới xanh than, dải trắng, cổ đứng, khoá kéo), váy hoa (che quần, vạt váy nối 4 px xuống chân, hoa nhí), áo dài đỏ và áo dài Tết (che quần, quần trắng, tay dài viền kim tuyến, cổ đứng, tà trước hẹp từ eo xuống gần mắt cá, Tết thêm hoa mai), quần jean dài (tới mắt cá, chỉ vàng gấu), short kaki (gấu xắn, nắp túi hộp), dép tổ ong và giày thể thao (dép cộng bàn chân, đế xám, lỗ tổ ong hoặc sọc đỏ), khăn rằn quàng cổ (ô nón vẽ trên thân theo khung, `than: true`).
  - `do-nguoi-nhen` (che quần, dép): thân, tay, bàn tay đỏ, lưới chéo nâu đậm theo toạ độ neo (không trôi giữa khung), quần và chân xanh than, ủng đỏ, nhện nhỏ trước ngực.
  - `mu-nguoi-nhen` (che tóc, mặt, `anDau`: không vẽ đầu trọc dưới): elip vừa đầu trọc cộng cằm, đỏ 3 tông, tia và vòng lưới từ giữa hai mắt, hai mắt trắng viền dày ở đúng chỗ mắt của lớp mặt.
- Biểu cảm sửa trên lưới từ mặt bình thường (`bieu_cam`): chớp mắt (mắt thành vạch), vui (mắt cong, miệng mở có lưỡi), ngạc nhiên (mắt cao thêm 1 px, miệng tròn).
- Điểm nắm tay cầm cần (`_TAY`) và điểm ngồi xe (`NGOI`) đo tay trên ảnh ghép có lưới neo; đổi sheet thì đo lại.

### Định dạng `anh/pixel/rig-pixel.json`

- Toạ độ là px sprite, gốc ở neo chân (giữa bàn chân khung đứng cộng độ dời đầu, đáy khung), y hướng xuống; `tiLe`: ô map mỗi px sprite (0,5).
- `huong`: 5 hướng vẽ; `tuThe`: tên khung theo tư thế (`di`: 4 khung một chu kỳ hai bước, `quang`: vung, quăng, vươn theo đoạn của `THOI_QUANG`, `keo`: 2 khung đổi theo lực).
- `dau[huong][khung]`: góc trái trên của đầu so với neo; lớp đầu (đầu trọc, mặt, tóc, nón) có toạ độ so với góc đó.
- `tay[huong][khung]`: nắm tay cầm cần (khung có cần); `ngoi[huong]`: điểm mông chạm yên của khung `ngoi`; `dinhDau[huong]`: đỉnh đầu trọc (so với góc đầu).
- `than`, `dau-troc`, `mat-nam`, `mat-nu`, `do[ô][món]`: `{ anh, khung }`, `khung[khoá] = [x, y, w, h, ox, oy]` (ô trong atlas, góc so với neo hoặc góc đầu); khoá lớp thân `<hướng>/<khung>` (và `/t` phần vẽ sau đầu), lớp đầu `<hướng>` (tóc thêm `<hướng>@<nón>`), mặt `<hướng>/<biểu cảm>`.
- Món có thể có `che` (ô bị che), `anDau`, `dinh[huong]` (tóc, nón: đỉnh so với góc đầu), `mat` (tóc: `nam` hoặc `nu`).
- `tuDo`: món chỉ có bản pixel (game nối vào tủ đồ của `rig.json`); `thayMem`: món mềm thay cho món chỉ có bản pixel khi người đó phải vẽ đường mềm; `thayPixel`: món pixel thay theo ô (tóc theo giới của người chơi nếu biết, không thì theo kiểu tóc; nón bỏ trống).

### Món đã có bản pixel

Tóc `toc-ngan`, `toc-duoi-ngua`, `toc-xoan`, `toc-mai-bang`; áo `ao-ba-lo-trang`, `ao-ba-lo-xanh`, `ao-ba-lo-soc`, `ao-thun-ca`, `ao-phong-tet`, `ao-so-mi-caro`, `ao-khoac-gio`, `vay-hoa`, `ao-dai-do`, `ao-dai-tet`, `ao-luffy`, `do-nguoi-nhen`; quần `quan-dui-xanh`, `quan-dui-do`, `quan-dui-kaki`, `quan-jean`, `quan-short-kaki`, `quan-luffy`; dép `dep-lao-xanh`, `dep-lao-do`, `dep-to-ong`, `giay-the-thao`, `dep-rom-vang`; nón `non-la`, `mu-tai-beo`, `khan-dong-do`, `mu-rom`, `non-bao-hiem`, `non-ong-sao`, `non-nam-moi`, `khan-ran-doan-ngo`, `khan-ran-co`, `mu-rom-luffy`, `mu-nguoi-nhen`.
Mọi món người chơi mặc được (bán, đồ lễ, đồ người mới) đã có bản pixel; còn lại là đồ riêng NPC (phase 4).

### Dựng lại

- `python nhan-vat/cong-cu/dung_pixel.py`: xoá rồi tạo lại `anh/pixel/`, ghi `xem/pixel-b.png`, `pixel-b-dau.png`, `pixel-b-do.png` (khoảng 30 giây; lần đầu sau khi đổi sheet bắt lưới khoảng 2 phút, kết quả đệm ở `%TEMP%/xomcau-pixel-dem.pkl`). Đường ảnh atlas trong `rig-pixel.json` có `?v=<băm nội dung>` để trình duyệt không dùng atlas cũ với toạ độ khung mới.
- Thêm món: đồ dáng thường vẽ code thì thêm hàm vào mục đồ vẽ code của `dung_pixel.py` và một dòng vào `LK`; tóc, đồ đội đầu từ sheet AI 5 hướng (người đứng bộ mặc định, tham chiếu `nam-1-dung-di1.webp` và ảnh món mềm) thì thêm vào `NGUON_DAU` (đồ vẽ trên cậu bé mặc định thêm vào `NON_KHAC`, tóc mới thêm vào `MAT_TOC`); món che quần vào `CHE`; tên món chỉ có bản pixel vào `TEN_MOI`, món mềm thay vào `THAY_MEM`, giá vào `vat-pham/du-lieu.json`.

### Chỗ còn yếu

- Một bộ khung AI cho mọi đồ: đồ vẽ code theo dáng khung (tay áo, gấu quần), không có tà áo, váy bay theo chân; khung đi hướng xuống bước ngắn (dáng AI).
- Nắm tay trước mặt lấy theo hộp tay đặt (`TAY_TRUOC`), nên đổi sheet phải đặt lại; mép hộp có thể kéo theo 1-2 px mặt cũ của khung.
- Mặt nam ở góc chéo và nghiêng là nét AI bắt lưới (miệng mảnh); biểu cảm chớp mắt để lại mảng da phẳng chỗ mắt.
- Mũ người nhện vẽ bằng code (GPT Image từ chối vẽ người nhện): tròn hơn đầu thường, lưới tia và vòng.
- Đồ PB2 vẽ code theo dáng khung bộ mặc định: áo dài, váy không bay theo chân khi đi (tà là hộp cứng theo eo), tay áo dài theo đường đi trong da tay nên khung tay vung lộ cổ tay ngắn; khăn rằn quàng cổ chỉ là vòng và một đầu rủ, không vắt qua vai như bản mềm.
- Nón PB2 tách từ cậu bé mặc định: tóc dưới vành là tóc người mặc (tóc ngắn, đuôi ngựa đã cắt theo mép trên nón), nón ông sao và nón giấy hẹp hơn đầu nên tóc lòi hai bên; mũ tai bèo, mũ rơm sáng tối hơi khác bản mềm.
- Ở s lẻ (3) mỗi px sprite 1,5 px thiết bị nên khối không đều; s = 1 (Xa trên màn nhỏ) lọc tuyến tính nên nhân vật mềm hơn cảnh.
- NPC mặc đồ chưa có pixel vẽ mềm cạnh người pixel; người chơi mặc đồ chưa có pixel thì trên cảnh chỉ thấy bộ thay (ba lỗ, quần đùi, dép lào, tóc ngắn hoặc đuôi ngựa, không nón) dù GUI vẫn vẽ món thật; xe, thú, cá giơ tay còn mềm (phase sau).
- Ảnh GUI của bộ đồ pixel phóng nearest khi mỗi px sprite ra từ 2 px thiết bị hoặc số nguyên, còn lại co mịn.

## Rig ghép mảnh mềm

Rig mềm (`AGENTS.md` mục 3, 4 trước pixel B): mảnh giữ đúng nét, màu, alpha của ảnh gốc `nguon/goc/*.png`, không thu về lưới, không ép bảng màu.
Game vẽ rig bằng `game/rig-nhan-vat.js` (PixiJS), đọc `nhan-vat/anh/rig.json`, lọc tuyến tính có mipmap.

### Có gì ở đâu (rig mềm)

| Đường | Nội dung |
| --- | --- |
| `anh/rig.json` | Rig: xương, thứ tự vẽ, đồ theo ô và theo xương, mặt, danh mục tủ đồ, bộ đồ mặc định, sinh vật trong cảnh. |
| `anh/than/<hướng>-<xương>.png` | Thân nền: đầu trọc, thân trần mặc quần lót, chân trần. |
| `anh/do/<ô>/<món>-<hướng>-<xương>.png` | Tóc, áo, quần, dép, nón theo từng xương. |
| `anh/mat/<hướng>-<biểu cảm>.png` | Lớp mặt: bình thường, vui, ngạc nhiên, chớp mắt (hướng lên không có mặt). |
| `anh/xem-nam.png`, `anh/xem-nu.png` | Ảnh chọn nhân vật (hướng xuống, gấp 2 cỡ thế giới), ghép đúng luật của rig. |
| `nguon/goc/<giới>-<hướng>.png` | Khung gốc 350x395, neo chân giữa đáy; 5 hướng vẽ thật: xuong, xuong-trai, trai, len-trai, len. Ảnh chuẩn nhân vật; hai hướng chéo được chuẩn hoá lúc nạp. |
| `nguon/sheet-nhan-vat-4-huong.webp` | Sheet AI 2 hàng (nam, nữ) x 4 cột (xuống, trái, phải, lên), nguồn của `nguon/goc/`. |
| `nguon/sheet-non.webp`, `nguon/sheet-khan-dong.webp` | Nón lá, mũ tai bèo, khăn đóng; mỗi hàng 3 cột (xuống, trái, lên). |
| `nguon/sheet-mu-luoi-trai.webp` | Mũ lưỡi trai rêu (anh Tuấn), xanh (bác tài xe khách); 2 hàng x 3 cột (xuống, trái, lên), GPT Image 2 theo `sheet-non.webp` và ảnh gốc nhân vật. |
| `nguon/sheet-mu-rom-bao-hiem.webp`, `nguon/sheet-mu-len-rong-vanh.webp`, `nguon/sheet-mu-cao-boi-kiem-lam.webp` | Mũ rơm, nón bảo hiểm (bán); mũ len, nón rộng vành, mũ cao bồi, mũ kiểm lâm (NPC Đồi Thông); mỗi sheet 2 hàng x 3 cột (xuống, trái, lên), GPT Image 2 theo cùng ảnh tham chiếu. |
| `nguon/sheet-non-le.webp`, `nguon/sheet-khan-ran-dau.webp` | Đồ lễ Ông Ba bán theo dịp: nón ông sao (Trung Thu), nón giấy năm mới (Tết Dương Lịch) 2 hàng x 3 cột; khăn rằn quấn đầu (Đoan Ngọ) 1 hàng x 3 cột; GPT Image 2 theo `sheet-mu-rom-bao-hiem.webp`, `sheet-khan-dong.webp` và ảnh gốc nhân vật. |
| `nguon/sheet-mu-cong-an-bao-ho.webp` | Mũ công an xã (Công an xã), mũ bảo hộ (Thầy Lộc); 2 hàng x 3 cột (xuống, trái, lên), GPT Image 2 theo `sheet-mu-rom-bao-hiem.webp`, `sheet-non-le.webp` và ảnh gốc nhân vật. |
| `cong-cu/nhan_vat_manh.py` | Lệnh dựng mảnh, mặt, đồ, rig.json, ảnh chọn nhân vật, ảnh duyệt chuẩn, ảnh duyệt đồ bán, ảnh duyệt trang phục NPC (`npc/xem/npc-trang-phuc.png`). |
| `xem/16-nhan-vat-ghep-manh.html` | Trang thử: đi 8 hướng (giữ hai phím là đi chéo), xoay 8 hướng, câu, đổi đồ, đổi biểu cảm, soi x1 đến x3. |
| `xem/nhan-vat-chuan.png` | Ảnh duyệt chuẩn: 6 bộ đồ x 8 hướng đúng cỡ trong game (2 px mỗi ô map), và nam, nữ 8 hướng phóng to (1 px ảnh mảnh = 1 px). |
| `xem/do-ban.png` | Ảnh duyệt đồ bán: mọi món có giá trong `vat-pham/du-lieu.json` mục `do`, mỗi món tên, giá, 8 hướng cỡ trong game trên nam mặc định, nam hướng xuống và nữ hướng xuống-trái phóng to. |

### Định dạng `anh/rig.json`

- `"mem": true`: rig diễn viên mềm.
- `"tiLeAnh"`: px thế giới cho mỗi px ảnh mảnh (0,25974; người nam hướng xuống cao 385 px ảnh = 100 px thế giới, khoảng 57 ô map). Rig vẽ sprite mảnh co đúng chừng đó lần.
- Toạ độ (góc mảnh, khớp, bàn tay, đỉnh đầu, `tocHien`) là px thế giới từ điểm neo chân, y hướng xuống, làm tròn 4 chữ số; 3 hướng bên phải (len-phai, phai, xuong-phai) là bản lật ngang của các hướng trái tương ứng lúc chạy (JS đặt scale.x = -1).
- `huong` có đúng 5 khoá: `xuong`, `xuong-trai`, `trai`, `len-trai`, `len`.
- `huong.<hướng>.xuong`: xương `than`, `dau`, `tayA`, `tayB`, `chanA`, `chanB` (riêng hướng trái: `tayGan`, `tayXa`, `chanGan`, `chanXa`, thêm `thanSau` cho tà áo sau), mỗi xương có ảnh nền, khớp, x, y.
- `huong.<hướng>.thuTu` và `tayCam`: thứ tự vẽ xương và tay cầm cần câu; hướng xuong-trai có `thuTu` `[chanA, chanB, tayA, than, tayB, dau]` và `tayCam` `tayB`; hướng len-trai có `thuTu` `[chanA, chanB, tayB, than, tayA, dau]` và `tayCam` `tayA`.
- `tuDo` là danh mục tủ đồ theo ô (toc, ao, quan, dep, non), `macDinh` là bộ đồ mặc định nam, nữ.
- `ca.<id>`: sinh vật trong cảnh (giơ trên đầu khi câu được, NPC câu), mọi sinh vật trong `sinh-vat/du-lieu.json`: `anh` là tên file `<id>.png` trong `sinh-vat/anh/canh/` (diễn viên mềm, dựng bởi `sinh-vat/cong-cu/xuat_the.py`), `ten`, `cm` (rác là `[0, 0]`), `rong` (rộng trong cảnh, px thế giới, `dung.rongCanh`). Game co ảnh về đúng `rong`.

### Dựng lại rig mềm

- `python nhan-vat/cong-cu/nhan_vat_manh.py`: xoá rồi tạo lại `nhan-vat/anh/`, ghi lại `xem/nhan-vat-chuan.png`, `xem/do-ban.png` và `npc/xem/npc-trang-phuc.png` (khoảng 2 phút).
- Lúc chạy, các trang đọc rig có thể lỗi tải vài giây; chạy xong tải lại trang.
- Khung gốc chỉ phải dựng lại khi đổi sheet AI: `python cong-cu-chung/nhan_vat_4_huong.py nhan-vat/nguon/sheet-nhan-vat-4-huong.webp nhan-vat/nguon`.
- Ảnh sinh vật trong cảnh không dựng ở đây: `python sinh-vat/cong-cu/xuat_the.py` (xem `sinh-vat/README.md`).

### Cách dựng mảnh

- Tách mảnh, khớp nối, vá chỗ khuất: cổ kéo dài dưới đầu, đầu đùi kéo dài dưới quần, hướng nghiêng vẽ lại lưng áo và quần dưới cánh tay, hướng chéo dựng lại sườn áo và quần dưới cánh tay gần (tránh bị khoét rỗng khi vung tay), viền chung 4 px giữa hai mảnh để xoay không hở khớp.
- Hướng chéo dựng từ ảnh gốc `nam-xuong-trai.png` và `nam-len-trai.png`: chuẩn hoá lúc nạp (alpha nhị phân tại ngưỡng 128, cân bằng độ sáng vùng tối và quần xanh về `nam-xuong.png` để khi quay hướng không bị giật màu).
- Thân nền, mặt, tóc ngắn và đổi màu mặc định của áo ba lỗ, quần đùi, dép lào ở hướng chéo được dựng trực tiếp từ ảnh gốc chéo.
- Mọi món đồ vẽ code, tóc và nón khác ở hướng chéo được tạo bằng cách uốn mẫu ngược song tuyến tính (silhouette-to-silhouette inverse map) từ hướng chuẩn tương ứng (hướng xuống cho xuống-trái, hướng lên cho lên-trái).
- Bản đồ uốn chia theo từng xương: trục y nội suy tuyến tính từng đoạn qua các mốc đo (đầu: đỉnh sọ và cắt cổ; thân: cắt cổ, ranh áo quần, đáy quần), trục x từng hàng nội suy giữa mép trái, đường trục và mép phải của dáng xương, làm mịn theo hàng và ngoại suy tuyến tính ra ngoài dáng để mang theo tà váy, tạp dề, vành nón.
- Đầu dùng bản đồ ngang độc lập hàng từ sọ trọc: nét mặt (mái tóc, mắt, râu) dịch theo tâm mặt góc 3/4, chóp nón và đỉnh tóc giữ theo trục sọ.
- Mảnh sau khi uốn được chạy qua dải viền ngoài (`lam_manh`) để mép viền nâu đồng nhất với các hướng chuẩn.
- Nón giữ alpha mềm của mép khi co về cỡ đầu.

### Thêm món đồ mềm

- Đổi màu vải của đồ gốc: thêm một dòng vào `AO`, `QUAN` hoặc `DEP` (tên, màu vải; `None` giữ màu gốc; 2 màu là sọc ngang).
- Nón mới: vẽ sheet 3 cột (xuống, trái, lên) như `sheet-non.webp` vào `nguon/`, thêm dòng vào `NON` (sheet, ô theo hướng, hệ số rộng so với tóc, đáy vành theo hướng) và `SO_HANG_SHEET_NON`.
- Tóc từ sprite gốc: `TOC` (tên, lấy từ sprite nam hay nữ).
- Đồ vẽ bằng code (áo dài, đồ người nhện, mũ người nhện, áo bà ba, quần dài, tóc Ông Ba, đồ NPC, đồ bán vẽ bằng code): thêm dòng vào `DO_VE` (tên, ô, các ô bị che, xương ẩn nền) và một hàm trả về ảnh, mặt nạ và hàm họa tiết cho từng xương vào `HAM_DO_VE`; biến thể màu của hàm có sẵn dùng `partial` (áo dài xanh ngọc, áo bà ba tím, quần tây xám, quần jean, áo khoác các màu).
- Tóc vẽ bằng code: dựa trên tóc đuôi ngựa vào `TOC_VE` (dời theo `LECH_NU`), dựa trên tóc ngắn nam vào `TOC_VE_NAM` (tóc xoăn, tóc mái bằng vẽ mịn bằng `ve_min`, ô mặt khoét bằng `cat_mai`).
- Hàm dùng chung cho áo mới: `ao_co_ban` (thân áo, cổ, bo gấu, tay ngắn hoặc dài, lớp vẽ thêm như hình in, túi, máy ảnh), `ao_khoac` (áo khoác dài tay: cổ đứng hoặc ve, vạt mở lộ áo trong hoặc khoá kéo, phối màu thân dưới, túi), `ao_so_mi_tui` (sơ mi dài tay cổ bẻ, hai túi nắp nhọn, cầu vai, phù hiệu); giày, dép kín mũi `giay_mau` (lỗ tổ ong, sọc, gót màu).
- Món ô nón không đội trên đầu (khăn rằn quàng cổ): không có mảnh `dau`, vẽ trên xương thân, không cắt tóc; `dinh` lấy tóc cao nhất để bóng nói không đè tóc; GUI cắt ảnh món đó ở thân (`vungDo` trong `game/gui-man.js`).
- Đồ riêng NPC: thêm `{ "phatHanh": false, "lyDo": "..." }` cho món trong `vat-pham/du-lieu.json` mục `do`, không thì người chơi mặc miễn phí và người câu giả mặc luôn.
- `tuDo` sinh tự động từ các bảng trên; muốn đổi bộ đồ mặc định thì sửa `MAC_DINH`.

### Đồ riêng NPC Phố Cầu Son

Mỗi NPC một bộ đọc ra nghề ngay từ xa; ảnh duyệt `npc/xem/npc-trang-phuc.png` (mọi NPC trong `npc/du-lieu.json`, dựng cùng lệnh).
Đồ riêng NPC Đồi Thông ở mục sau.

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

- Mọi món đúng 3 hướng và chạy theo 7 tư thế của rig (vẽ thẳng lên dáng mảnh thân, tay, chân, đầu nền), mặc được cho cả nam lẫn nữ; tóc mới vẽ từ tóc đuôi ngựa nên mọi nón cắt đúng.
- Áo thường (`than_ao_thuong`): vùng áo gốc thêm phần quần trên gấu và cổ áo bao lỗ cổ; tay áo ngắn hay dài (`tay_ao`); tạp dề, váy, nơ tràn ra ngoài dáng thân dùng `phu_vai`.
- Mũ lưỡi trai: hệ số rộng, đáy vành, dời ngang theo hướng (`MU_LUOI_TRAI_*`), khe quai cài sau mũ lấp màu tóc.

### Đồ bán cho người chơi

Giá ở `vat-pham/du-lieu.json` mục `do`; Shop cô Mai (Phố Cầu Son) bán mọi món có giá, Ông Ba (Bến Ông Ba) chỉ bán đồ quê (`chiBan.do` trong `npc/du-lieu.json`).
Món có `le` (id lễ trong `choi-chung/du-lieu.json`) là đồ lễ: chỉ hiện ở chợ trong dịp đó (`duocBan` của `game/gui-man.js`), mua rồi thì mặc quanh năm.
Ảnh duyệt `xem/do-ban.png`; NPC mặc được đồ bán (chị Thảo để tóc mái bằng), người câu giả mặc ngẫu nhiên mọi món phát hành.
Tủ đồ: món chưa có hiện chú thích người bán (`nguoiBanDo` trong `game/gui-man.js`): có người bán ngay map đang đứng thì chỉ ghi người đó ("Mua của Ông Ba ngay ở Bến Ông Ba"), không thì liệt kê người bán kèm tên map; chỉ tính NPC đứng ở map đang mở (đọc từ JSON các map).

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

Mỗi NPC động một bộ theo phong cách riêng (`npc/npc-dong.json`); ảnh duyệt `npc/xem/npc-trang-phuc.png` (cùng các NPC tĩnh).

| NPC | Bộ | Món mới |
| --- | --- | --- |
| Anh Lê Phú (dân chơi bờ sông) | đầu trọc, ba lỗ đen than, dây chuyền vàng to bản, quần jean, dép lào xanh | `dau-troc`, `ao-ba-lo-den-xich` |
| Bác Huấn (thầy đạo lý) | tóc ngắn, sơ mi hoa đỏ Hawaii cộc tay, quần tây xám, giày da đen | `ao-so-mi-hoa-do` |
| Anh Lâm Dẻ (diễn viên hài) | tóc xoăn, sơ mi hoa vàng Hawaii cộc tay, quần jean, giày thể thao | `ao-so-mi-hoa-vang` |
| Tư Chích (chích điện cá) | tóc ngắn, áo thun kaki rêu đeo bình ắc quy trên lưng, quần đùi xanh, mũ tai bèo | `ao-binh-chich` |
| Thầy Lộc (thợ hồ dạy câu) | tóc ngắn, áo thun xám thợ hồ cộc tay, quần dài đen, dép tổ ong, mũ bảo hộ | `ao-thun-xam`, `mu-bao-ho` |
| Công an xã (công an 1 & 2) | đồng phục công an xã xanh ô liu dài tay (cầu vai, hai túi nắp), quần cùng họ màu có ly, giày da đen, mũ công an xã | `ao-cong-an`, `quan-cong-an`, `mu-cong-an` |

- Mọi món đúng 5 hướng vẽ rig và 8 hướng game, mặc được cho cả nam lẫn nữ; chạy theo 7 tư thế của rig.
- Mũ công an xã và mũ bảo hộ: cắt từ `sheet-mu-cong-an-bao-ho.webp`, hệ số rộng, đáy vành và dời ngang theo hướng (`NON`).
- Bình ắc quy của Tư Chích: hướng xuống thấy hai quai đen qua vai; hướng lên thấy bình xám đậm, hai cọc đỏ đen và dây điện đỏ cuộn; hướng nghiêng bình nằm sau lưng.
- Dây chuyền vàng của Anh Lê Phú: vẽ mịn bằng code với các mắt xích vàng to bản, rủ trước ngực ở hướng xuống, cong sau gáy ở hướng lên.
- Đầu trọc của Anh Lê Phú: da đầu tròn trơn sạch phủ kín các lỗi của đầu nền ở cả 5 hướng, viền nâu đậm dày như viền gốc, có bóng 2-3 tông và vệt sáng nhỏ trên đỉnh.

### Luật riêng rig mềm

- Giữ nét, màu, alpha của ảnh gốc; không thu về lưới, không ép bảng màu, không đen tuyền (vùng tối nâng về nâu than).
- Mặt bình thường là nét mặt ảnh gốc; biểu cảm khác, họa tiết vẽ ở độ phân giải khung gốc, khử răng cưa, nét dày cỡ nét viền gốc.
- Mỗi mảnh giữ thêm viền chung 4 px ở khung gốc để xoay không hở khớp.

### Chỗ còn yếu của rig mềm

- Chỗ cắt mảnh (vai, cổ tay áo, mép tà) có viền nâu 5 px, ảnh gốc không có nét đó; khi tay xoay vẫn thấy mép cắt.
- Hoa văn chữ thập trên tà áo dài thành hình thoi nhỏ (nét nối tâm các ô kề chéo); khuy áo bà ba cùng bề dày với nẹp.
- Mắt ngạc nhiên là mắt gốc kéo cao, không vẽ mới; hướng nghiêng không có miệng gốc nên mặt bình thường hướng trái không có miệng (như ảnh gốc).
- Lúc giơ cá hướng trái có lỗ 2 px thế giới ở tay xa, chỉ thoáng qua.
- Người nhện thấp hơn người thường (mũ trùm ôm sát đầu).
- NPC chưa có tư thế riêng (rót chè, vá lưới, đánh cờ, chăn trâu, pha cà phê, tập dưỡng sinh); chỉ có 7 tư thế: dung, di, quang, cho, can, keo, gioCa.
- Đồ NPC Phố Cầu Son: khăn vắt vai của chú Bảy hướng nghiêng là hai mảng (trước ngực trên mảnh thân, trùm đầu vai trên mảnh tay gần) nên khi vung tay mảng vai đi theo tay; tạp dề hướng nghiêng chỉ là mép yếm và dây eo.
  Tà áo dài xanh ngọc và váy yếm vẽ trên mảnh thân nên không đung đưa theo chân khi đi; váy yếm che quần nên ống chân lộ dưới váy là chân trần.
  Búi tóc hướng xuống khuất sau đầu (chỉ thấy tóc gọn); trâm hướng nghiêng chĩa ra sau gáy.
  Mũ lưỡi trai hướng trái lưỡi chìa ra trước khá xa (dáng sheet AI), che nửa trán.
- Đồ bán và đồ Đồi Thông: váy hoa, vạt áo khoác, tạp dề vẽ trên mảnh thân nên không đung đưa khi đi; khăn rằn quàng cổ chiếm ô nón (rig chưa có ô phụ kiện) nên không đội nón cùng lúc.
  Tóc xoăn và tóc mái bằng vẽ mịn bằng code (khối tròn, dải bóng, nét sợi), không phải nét AI như tóc gốc; tóc mái bằng là một khối bo tròn, hướng nghiêng không có lọn mái lòa xoà.
  Máy ảnh của chị Thảo vẽ trên mảnh thân, hướng lên chỉ thấy dây vắt sau gáy; phù hiệu áo kiểm lâm chỉ ở hướng xuống và bị râu che nếu NPC để râu.
- Đồ lễ: `duocBan` chỉ lọc ở chợ; người câu giả chọn đồ từ mọi món phát hành nên có thể đội nón ông sao, mặc áo dài Tết ngoài dịp lễ; chú thích "Mua của Ông Ba" trong Tủ đồ không ghi dịp bán.
  Nón ông sao, nón giấy năm mới cao nên đụng trần khung nới (`LE_TREN` 110 px): sao phải vẽ nhỏ, nón giấy chỉ 0,64 bề rộng đầu; muốn nón cao hơn phải nới `LE_TREN` (ảnh hưởng mọi mảnh đầu).
- Đồ uốn ở hai hướng chéo (xuống-trái, lên-trái) được ánh xạ từ hướng chuẩn (xuống, lên) nên các chi tiết phẳng theo góc nhìn chuẩn, chưa có độ xoay 3 chiều thật của hoa văn.
- Chưa có ảnh gốc nhân vật nữ góc chéo nên tóc đuôi ngựa và tóc búi ở hướng chéo được uốn từ tóc nữ của hướng chuẩn, vị trí đuôi tóc chưa có độ bay riêng theo góc nhìn 3/4.
- Hướng lên-trái không có nét mặt nên râu của Ông Ba chỉ thấy ở các hướng nhìn từ trước và nhìn nghiêng (xuống, xuống-trái, trái).
- Họa tiết in trên áo (hoa mai, con cá cam) khi uốn theo thân chéo hơi dẹt ngang theo tỉ lệ dáng thân.
- Trang thử `xem/` vẽ canvas theo lưới pixel của nền (ít nhất độ phân giải thiết bị) rồi để trình duyệt co về khung, nên nhân vật hơi mềm hơn trong game một chút.
