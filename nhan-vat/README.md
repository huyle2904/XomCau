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
| `nguon/sheet-mu-luoi-trai.webp` | Mũ lưỡi trai rêu (anh Tuấn), xanh (bác tài xe khách); 2 hàng x 3 cột (xuống, trái, lên), GPT Image 2 theo `sheet-non.webp` và ảnh gốc nhân vật. |
| `nguon/sheet-mu-rom-bao-hiem.webp`, `nguon/sheet-mu-len-rong-vanh.webp`, `nguon/sheet-mu-cao-boi-kiem-lam.webp` | Mũ rơm, nón bảo hiểm (bán); mũ len, nón rộng vành, mũ cao bồi, mũ kiểm lâm (NPC Đồi Thông); mỗi sheet 2 hàng x 3 cột (xuống, trái, lên), GPT Image 2 theo cùng ảnh tham chiếu. |
| `cong-cu/nhan_vat_manh.py` | Lệnh dựng mảnh, mặt, đồ, rig.json, ảnh chọn nhân vật, ảnh duyệt chuẩn, ảnh duyệt đồ bán, ảnh duyệt trang phục NPC (`npc/xem/npc-trang-phuc.png`). |
| `xem/16-nhan-vat-ghep-manh.html` | Trang thử: đi 4 hướng, câu, đổi đồ, đổi biểu cảm, soi x1 đến x3. |
| `xem/nhan-vat-chuan.png` | Ảnh duyệt chuẩn: 6 bộ đồ (nam, nữ, nón lá, áo dài và khăn đóng, mũ tai bèo, Ông Ba) x 4 hướng đúng cỡ trong game (2 px mỗi ô map), và nam, nữ 4 hướng phóng to (1 px ảnh mảnh = 1 px). |
| `xem/do-ban.png` | Ảnh duyệt đồ bán: mọi món có giá trong `vat-pham/du-lieu.json` mục `do`, mỗi món tên, giá, 4 hướng cỡ trong game trên nam mặc định, nam hướng xuống và nữ hướng trái phóng to. |

## Định dạng `anh/rig.json`

- `"mem": true`: rig diễn viên mềm.
- `"tiLeAnh"`: px thế giới cho mỗi px ảnh mảnh (0,25974; người nam hướng xuống cao 385 px ảnh = 100 px thế giới, khoảng 57 ô map). Rig vẽ sprite mảnh co đúng chừng đó lần.
- Toạ độ (góc mảnh, khớp, bàn tay, đỉnh đầu, `tocHien`) là px thế giới từ điểm neo chân, y hướng xuống, làm tròn 4 chữ số; hướng phải là lật hướng trái lúc chạy.
- `huong.<hướng>.xuong`: xương `than`, `dau`, `tayA`, `tayB`, `chanA`, `chanB` (hướng trái: `tayGan`, `tayXa`, `chanGan`, `chanXa`, thêm `thanSau` cho tà áo sau), mỗi xương có ảnh nền, khớp, x, y.
- `huong.<hướng>.do.<ô>.<món>`: mảnh theo xương; `che` là các ô bị che khi mặc, `anNen` là xương bị ẩn ảnh nền, nón có `tocHien` (vùng tóc hiện dưới vành, đa giác bậc thang theo px khung gốc).
- `tuDo` là danh mục tủ đồ theo ô (toc, ao, quan, dep, non), `macDinh` là bộ đồ mặc định nam, nữ.
- `ca.<id>`: sinh vật trong cảnh (giơ trên đầu khi câu được, NPC câu), mọi sinh vật trong `sinh-vat/du-lieu.json`: `anh` là tên file `<id>.png` trong `sinh-vat/anh/canh/` (diễn viên mềm, dựng bởi `sinh-vat/cong-cu/xuat_the.py`), `ten`, `cm` (rác là `[0, 0]`), `rong` (rộng trong cảnh, px thế giới, `dung.rongCanh`). Game co ảnh về đúng `rong`.

## Dựng lại

- `python nhan-vat/cong-cu/nhan_vat_manh.py`: xoá rồi tạo lại `nhan-vat/anh/`, ghi lại `xem/nhan-vat-chuan.png`, `xem/do-ban.png` và `npc/xem/npc-trang-phuc.png` (khoảng 2 phút).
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
- Đồ vẽ bằng code (áo dài, đồ người nhện, mũ người nhện, áo bà ba, quần dài, tóc Ông Ba, đồ NPC, đồ bán vẽ bằng code): thêm dòng vào `DO_VE` (tên, ô, các ô bị che, xương ẩn nền) và một hàm trả về ảnh, mặt nạ và hàm họa tiết cho từng xương vào `HAM_DO_VE`; biến thể màu của hàm có sẵn dùng `partial` (áo dài xanh ngọc, áo bà ba tím, quần tây xám, quần jean, áo khoác các màu).
- Tóc vẽ bằng code: dựa trên tóc đuôi ngựa vào `TOC_VE` (dời theo `LECH_NU`), dựa trên tóc ngắn nam vào `TOC_VE_NAM` (tóc xoăn, tóc mái bằng vẽ mịn bằng `ve_min`, ô mặt khoét bằng `cat_mai`).
- Hàm dùng chung cho áo mới: `ao_co_ban` (thân áo, cổ, bo gấu, tay ngắn hoặc dài, lớp vẽ thêm như hình in, túi, máy ảnh), `ao_khoac` (áo khoác dài tay: cổ đứng hoặc ve, vạt mở lộ áo trong hoặc khoá kéo, phối màu thân dưới, túi), `ao_so_mi_tui` (sơ mi dài tay cổ bẻ, hai túi nắp nhọn, cầu vai, phù hiệu); giày, dép kín mũi `giay_mau` (lỗ tổ ong, sọc, gót màu).
- Món ô nón không đội trên đầu (khăn rằn quàng cổ): không có mảnh `dau`, vẽ trên xương thân, không cắt tóc; `dinh` lấy tóc cao nhất để bóng nói không đè tóc; GUI cắt ảnh món đó ở thân (`vungDo` trong `game/gui-man.js`).
- Đồ riêng NPC: thêm `{ "phatHanh": false, "lyDo": "..." }` cho món trong `vat-pham/du-lieu.json` mục `do`, không thì người chơi mặc miễn phí và người câu giả mặc luôn.
- `tuDo` sinh tự động từ các bảng trên; muốn đổi bộ đồ mặc định thì sửa `MAC_DINH`.

## Đồ riêng NPC Phố Cầu Son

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

## Đồ bán cho người chơi

Giá ở `vat-pham/du-lieu.json` mục `do`; Shop cô Mai (Phố Cầu Son) bán mọi món có giá, Ông Ba (Bến Ông Ba) chỉ bán đồ quê (`chiBan.do` trong `npc/du-lieu.json`).
Ảnh duyệt `xem/do-ban.png`; NPC mặc được đồ bán (chị Thảo để tóc mái bằng), người câu giả mặc ngẫu nhiên mọi món phát hành.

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
| `khan-ran-co` | nón | khăn rằn đen kem bản lớn, ô ca rô 1,5 ô map, một đầu rủ trước ngực và một đầu vắt qua vai xuống lưng; đeo ở ô nón nên không đội nón cùng lúc | có |

## Đồ riêng NPC Đồi Thông

| NPC | Bộ | Món mới |
| --- | --- | --- |
| Anh Kiệt (trạm cắm trại) | áo khoác dã ngoại cam mở vạt lộ áo thun xanh lá, hai túi ngực, short kaki, giày thể thao, mũ len vàng mù tạt bo đỏ có quả bông | `ao-khoac-da-ngoai`, `mu-len` |
| Cô Hoa (vườn dâu) | áo len đỏ đô hoa văn răng cưa kem, tạp dề làm vườn xanh rêu có túi, nón rộng vành rơm dải xanh, dép tổ ong | `ao-len-tap-de`, `non-rong-vanh` |
| Chú Ba (bãi ngựa) | sơ mi bò dài tay hai túi nắp, quần jean, giày da, mũ cao bồi nâu | `ao-so-mi-bo`, `mu-cao-boi` |
| Bác Lâm (kiểm lâm) | đồng phục kiểm lâm xanh rêu (cầu vai, hai túi, phù hiệu vàng), quần cùng màu, mũ kiểm lâm có huy hiệu | `ao-kiem-lam`, `quan-kiem-lam`, `mu-kiem-lam` |
| Chị Thảo (chụp ảnh check-in) | áo khoác hồng khoá kéo, máy ảnh đeo cổ, quần jean, giày thể thao, tóc mái bằng | `ao-khoac-hong-may-anh` |
| Bác tài xe khách Đồi | áo khoác da nâu ve to lộ áo trong xám, quần dài đen, giày da | `ao-khoac-da-nau` |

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
- NPC chưa có tư thế riêng (rót chè, vá lưới, đánh cờ, chăn trâu, pha cà phê, tập dưỡng sinh); chỉ có 7 tư thế: dung, di, quang, cho, can, keo, gioCa.
- Đồ NPC Phố Cầu Son: khăn vắt vai của chú Bảy hướng nghiêng là hai mảng (trước ngực trên mảnh thân, trùm đầu vai trên mảnh tay gần) nên khi vung tay mảng vai đi theo tay; tạp dề hướng nghiêng chỉ là mép yếm và dây eo.
  Tà áo dài xanh ngọc và váy yếm vẽ trên mảnh thân nên không đung đưa theo chân khi đi; váy yếm che quần nên ống chân lộ dưới váy là chân trần.
  Búi tóc hướng xuống khuất sau đầu (chỉ thấy tóc gọn); trâm hướng nghiêng chĩa ra sau gáy.
  Mũ lưỡi trai hướng trái lưỡi chìa ra trước khá xa (dáng sheet AI), che nửa trán.
- Đồ bán và đồ Đồi Thông: váy hoa, vạt áo khoác, tạp dề vẽ trên mảnh thân nên không đung đưa khi đi; khăn rằn quàng cổ chiếm ô nón (rig chưa có ô phụ kiện) nên không đội nón cùng lúc.
  Tóc xoăn và tóc mái bằng vẽ mịn bằng code (khối tròn, dải bóng, nét sợi), không phải nét AI như tóc gốc; tóc mái bằng là một khối bo tròn, hướng nghiêng không có lọn mái lòa xoà.
  Máy ảnh của chị Thảo vẽ trên mảnh thân, hướng lên chỉ thấy dây vắt sau gáy; phù hiệu áo kiểm lâm chỉ ở hướng xuống và bị râu che nếu NPC để râu.
- Trang thử `xem/` vẽ canvas theo lưới pixel của nền (ít nhất độ phân giải thiết bị) rồi để trình duyệt co về khung, nên nhân vật hơi mềm hơn trong game một chút.
