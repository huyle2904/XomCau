# Gương mặt cho nhân vật và NPC

Trạng thái: thiết kế, chờ người dùng duyệt; chưa làm vào game.
Ảnh mẫu để duyệt (ngoài repo): `C:/Users/Administrator/AppData/Local/Temp/guong-mat/mau-guong-mat.png` (18 mặt trên đầu nhân vật chuẩn, hướng xuống, 3x và 1x cỡ game) và `mau-npc.png` (6 NPC tiêu biểu với mặt đề xuất, so với mặt đang có).
Ảnh mẫu là ảnh GPT Image 2 theo đúng nét ảnh gốc `nhan-vat/nguon/goc/`, chưa cắt mảnh; sheet và từng mặt đã tách nằm cùng thư mục (`nguon/`).

## 1. Vấn đề

Rig chỉ có một lớp `mat` chung: mọi nhân vật, NPC, người câu giả đều mang nét mặt của ảnh gốc (mắt bầu dục, má hồng, miệng cười nhỏ).
Ông Ba 70 tuổi, Bé Bin 8 tuổi, Anh Bảnh giang hồ và nhân vật nữ đều cùng một mặt, chỉ khác tóc và đồ.
Hiện lớp `mat` trộn hai thứ: danh tính (nét mặt gốc) và biểu cảm (`binh-thuong`, `vui`, `ngac-nhien`, `chop-mat`).

## 2. Cấu trúc: gương mặt tách khỏi biểu cảm

- Gương mặt (danh tính): hình mắt, lông mày, mũi (nếu có), miệng lúc bình thường, má hồng, nếp nhăn, râu, sẹo, nốt ruồi, tàn nhang, tông da.
  Mỗi gương mặt một id, người chơi chọn hoặc NPC được gán, không đổi khi chơi.
- Biểu cảm (trạng thái): `binh-thuong`, `vui` (giơ cá), `ngac-nhien` (cá cắn, bị giật điện), `chop-mat` (tự động); sau này có thể thêm `buon` (sổng cá).
  Biểu cảm do code chọn theo tư thế như hiện nay (`rig-nhan-vat.js` `batDau`, `capNhat`), dùng chung cho mọi gương mặt.
- Mỗi gương mặt có đủ bộ biểu cảm, nhưng chỉ vẽ bằng AI một bộ `binh-thuong`; các biểu cảm khác do code dựng từ bộ đó (mục 5).
- Kính đen, khẩu trang, băng đô là món ô `non` hoặc ô phụ kiện sau này, không nằm trong gương mặt.
- Râu dài của Ông Ba hiện nằm trong tóc `toc-ong-ba`; khi làm gương mặt thì râu thuộc mặt (`cu-ong` có chòm râu ngắn), `toc-ong-ba` chỉ còn tóc.
  Cần người dùng chốt: giữ râu dài (vẽ `cu-ong-rau-dai` riêng) hay dùng chòm râu ngắn như ảnh mẫu.

## 3. Lưu trong `nhan-vat/anh/rig.json`

Giữ nguyên mọi khoá hiện có, chỉ nâng `mat` lên một cấp theo gương mặt:

```json
"guongMat": [
  {"id": "tuoi", "ten": "Tươi", "nhom": "nam-tre"},
  {"id": "xinh", "ten": "Xinh", "nhom": "nu-tre"}
],
"macDinh": {
  "nam": {"toc": "toc-ngan", "ao": "...", "mat": "tuoi"},
  "nu":  {"toc": "toc-duoi-ngua", "ao": "...", "mat": "xinh"}
},
"huong": {
  "xuong": {
    "mat": {
      "tuoi": {
        "binh-thuong": {"anh": "mat/tuoi-xuong-binh-thuong.png", "x": -16.36, "y": -68.83},
        "vui": {"anh": "mat/tuoi-xuong-vui.png", "x": -16.36, "y": -68.83},
        "ngac-nhien": {"anh": "...", "x": -16.36, "y": -70.13},
        "chop-mat": {"anh": "...", "x": -16.36, "y": -68.83}
      },
      "cu-ong": { "binh-thuong": {}, "vui": {}, "ngac-nhien": {}, "chop-mat": {} }
    }
  },
  "xuong-trai": { "mat": { "tuoi": {}, "cu-ong": {} } },
  "trai":       { "mat": { "tuoi": {}, "cu-ong": {} } },
  "len-trai":   { "mat": {} },
  "len":        { "mat": {} }
}
```

- File mảnh: `anh/mat/<guongMat>-<hướng>-<biểu cảm>.png`, khung gốc, cùng cách neo như mảnh `mat` hiện nay (toạ độ px thế giới từ chân, xem `nhan-vat/README.md`).
- Hướng `len`, `len-trai` không có mặt (như hiện nay); 3 hướng bên phải lật từ hướng trái lúc chạy.
- `guongMat` là danh mục để Tủ đồ và màn chào liệt kê, sinh tự động từ bảng `GUONG_MAT` trong `nhan_vat_manh.py` như `tuDo`.
- Giá và trạng thái phát hành: `vat-pham/du-lieu.json` thêm mục `"mat": { "bac-trai": {"gia": 400}, "cu-ong": {"gia": 600}, ... }`; mặt không có trong mục này là miễn phí; mặt chỉ cho NPC thêm `{"phatHanh": false, "lyDo": "..."}` như đồ NPC.

Code game:

- `rig-nhan-vat.js`: thêm `this.guongMat` (mặc định theo `macDinh[gioi].mat`), `datGuongMat(id)`; `#doiMat` tra `b.h.mat[this.guongMat][k]`, không có thì `b.h.mat[this.guongMat]['binh-thuong']`.
- `gui-man.js` `S`: thêm `guongMat` (lưu cùng bản lưu), `matCo` (tập mặt đã mua, mặt miễn phí luôn có).
- Màn chào: dưới hai nút Nam/Nữ thêm một hàng 6 mặt miễn phí (ảnh đầu từ `canvasNv(tp, 'dau')`), bấm đổi ngay trên ảnh nhân vật; đổi Nam/Nữ thì về mặt mặc định của giới đó.
- Tủ đồ: tab `Mặt` hiện tại (đang chọn biểu cảm) đổi thành lưới gương mặt (đã có, hoặc giá và nút mua như đồ), hàng chip biểu cảm (`Tự động`, `Bình thường`, `Vui`, `Ngạc nhiên`) giữ nguyên ở dưới để xem thử.
- Chợ: Shop Cô Mai (Phố Cầu Son) bán mặt có giá cùng tab với đồ; Ông Ba không bán mặt.
- NPC: `npc/du-lieu.json` và `npc/npc-dong.json` thêm `"mat": "<id>"` cạnh `tp`; không có thì `tuoi`.
  Ảnh duyệt `npc/xem/npc-trang-phuc.png` ghép đúng mặt.
- Người câu giả (`choi.js` `doNguoi`): bốc ngẫu nhiên mặt trong `guongMat` có `phatHanh !== false`, trọng số: mặt trẻ 3, trung niên 2, già 1, trẻ con 1, giang hồ 1, hài 1 (cho bến đông người trẻ, lác đác người già, trẻ con).
- Chơi nhiều người: `guongMat` gửi cùng `trangPhuc` trong gói trạng thái người chơi.

## 4. Danh mục 18 gương mặt

Mọi mặt mặc được cho cả nam lẫn nữ (như đồ); cột "giới" chỉ là gợi ý mặc định.
Hình mắt là cột bắt buộc: mỗi gương mặt một hình mắt riêng, không mặt nào dùng lại mắt của mặt khác (người dùng yêu cầu sau khi thấy bản mẫu đầu lặp mắt bầu dục).

| # | id | Tên | Nhóm | Hình mắt | Lông mày, miệng, nét riêng | Dùng cho | Giá |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `tuoi` | Tươi | nam trẻ | bầu dục cao, không chấm sáng (mắt ảnh gốc) | lông mày cong nhẹ, miệng cười nhỏ, má hồng | mặc định nam; Anh Kiệt, Bác tài xe khách Đồi | miễn phí |
| 2 | `lanh` | Lanh | nam trẻ | bán nguyệt: mí trên phẳng, đáy tròn, 1 chấm sáng | một bên lông mày nhướn, cười nhếch rộng hở răng, má hồng | người chơi; Anh Tuấn | miễn phí |
| 3 | `hien` | Hiền | nam trẻ | tròn to, tròng lớn, 2 chấm sáng | lông mày thấp mềm, miệng nhỏ khép, má hồng to | người chơi; Chú Bảy | miễn phí |
| 4 | `xinh` | Xinh | nữ trẻ | hạnh nhân to hơi xếch, tròng nâu sáng có vòng, 3 sợi mi đuôi mắt | lông mày mảnh cong, miệng cười nhỏ, má hồng đậm | mặc định nữ; Cô Mai | miễn phí |
| 5 | `diu` | Dịu | nữ trẻ | cụp đuôi (đuôi mắt hạ), mí trên dày, tròng nhỏ, mi ngắn | lông mày mảnh thẳng, miệng nhỏ, nốt ruồi dưới mắt trái | người chơi; Chị Hai, Cô Hoa | miễn phí |
| 6 | `tinh-nghich` | Tinh nghịch | nữ trẻ | to, tròng có sao bốn cánh | lông mày hơi xếch, cười toe hở răng nhỏ, tàn nhang | người chơi; Chị Thảo | miễn phí |
| 7 | `bac-trai` | Bác trai | trung niên nam | thoi hẹp, mí trên dày tối, tròng nhỏ | lông mày rậm thẳng, ria mép mỏng, hai nếp cười cạnh miệng, không má hồng | Chú Tư Lưới, Chú Ba, Bác tài xe khách Phố, Thầy Lộc (hoặc `toet`) | 400 xu |
| 8 | `di` | Dì | trung niên nữ | hạnh nhân vừa, có nếp mí trên, mi ngắn | lông mày mảnh vòng cung, môi hồng đậm, nếp cười mờ | Bà Năm, Cô Ba, Bà Sáu (hoặc `cu-ba`) | 400 xu |
| 9 | `cu-ong` | Cụ ông | người già nam | híp thành hai vệt cong cười | lông mày bạc rậm, hai vạch nhăn trán, chân chim, chòm râu cằm bạc ngắn | Ông Ba, Cụ Tám, Cụ Chín, Ông Tư | 600 xu |
| 10 | `cu-ba` | Cụ bà | người già nữ | tròn nhỏ, mí trên sụp che nửa | lông mày bạc mảnh, nhăn trán, chân chim, miệng móm cười hiền, má hồng nhạt | Bà Sáu | 600 xu |
| 11 | `nhoc` | Nhóc | trẻ con | tròn to nhất bộ, tròng đen lớn, 2 chấm sáng to | lông mày ngắn, cười toe sún một răng, má hồng tròn to | Bé Bin | 500 xu |
| 12 | `be-gai` | Bé gái | trẻ con | giọt nước (đáy rộng), tròng bóng có vệt sáng lưỡi liềm, mi dài | má hồng to, miệng chúm nhỏ | Bé Na | 500 xu |
| 13 | `ngau` | Ngầu | giang hồ | dẹt như khe, mí trên phẳng, nửa nhắm, đồng tử nhỏ | lông mày xếch đậm, miệng ngang nhếch một góc, không má hồng | Anh Bảnh | 700 xu |
| 14 | `du` | Dữ | giang hồ | tam giác nhỏ nhọn đuôi, đồng tử nhỏ, không chấm sáng | lông mày xếch rậm, sẹo ngắn cắt lông mày trái, miệng mím, râu lún phún cằm | Anh Lê Phú, Tư Chích | 800 xu |
| 15 | `lao-luyen` | Lão luyện | giang hồ trung niên | hẹp, có quầng và nếp dưới mắt | ria mép rậm, lông mày rậm, nếp cau giữa mày, miệng ngang | Bác Huấn, Ba Chọi | 700 xu |
| 16 | `nghiem` | Nghiêm | công vụ | bầu dục đứng nhỏ hơn gốc, mí trên thẳng | lông mày thẳng gọn, miệng ngang, không má hồng | Công an xã 1 và 2, Bác Lâm | 500 xu |
| 17 | `ngo` | Ngố | hài | một mắt tròn to, một mắt nhỏ, đồng tử nhìn hai hướng | lông mày lệch cao thấp, cười méo hở răng, má hồng | Chú Trường | 600 xu |
| 18 | `toet` | Toét | hài | nhắm tít thành hai vòng cung dày ^ ^ | cười toang hở răng, má hồng to | Anh Lâm Dẻ, Thầy Lộc | 600 xu |

Gợi ý giá: 6 mặt trẻ miễn phí để chọn ở màn chào; 12 mặt còn lại bán ở Shop Cô Mai, giá ngang một món đồ (400 tới 800 xu), không mặt nào chỉ riêng NPC.
Cần người dùng chốt: bán hay miễn phí hết; số mặt (18 hay rút còn 14 bằng cách bỏ `lao-luyen`, `nghiem`, `di`, `cu-ba` và ghép NPC sang mặt gần nhất); mặt mặc định nam `tuoi`, nữ `xinh`.

Tông da: 3 tông, chọn riêng khỏi gương mặt (`S.da`: `sang`, `thuong`, `ngam`), áp lên mảnh thân, đầu, tay, chân bằng đổi màu vùng da lúc dựng (ba bộ mảnh thân) để NPC như Chú Tư Lưới, Tư Chích, Bé Bin da ngăm; làm ở bước sau, không chặn gương mặt.

## 5. Quy tắc vẽ

- Nét mềm đúng ảnh gốc `nhan-vat/nguon/goc/`: viền `#3F2E2B` dày bằng nét viền gốc, mảng màu phẳng 2-3 tông, không gradient, không đen tuyền; vẽ ở độ phân giải khung gốc 350x395 (đầu rộng khoảng 210 px), khử răng cưa, không vẽ nhỏ rồi phóng.
- Màu: mắt và lông mày `#5C3222` (`MAU_MAT`), miệng `#763820`, lưỡi `#E27868`, răng và chấm sáng `#FFFAF0`, má hồng như gốc, tóc bạc và râu bạc `#D9D6D2` sáng `#F2F0EC` tối `#A9A5A3`, sẹo hồng đậm hơn da một tông, râu lún phún là chấm nâu than thưa.
- Da: `#F7A95C` chuẩn; tông sáng `#FBC07E`, tông ngăm `#D98A47`, bóng tối hơn một tông; gương mặt không chứa da (lớp trong suốt), nên một bộ mặt dùng cho cả 3 tông da.
- Mỗi mặt một hình mắt (mục 4); mắt hai bên đối xứng trừ `ngo`; không vẽ nháy mắt, lè lưỡi hay nét chỉ là biểu cảm vào gương mặt.
- 5 hướng vẽ của rig: `xuong`, `xuong-trai`, `trai` có mặt; `len-trai`, `len` không có (chỉ tai, tóc).
  Hướng `trai` chỉ thấy một mắt, lông mày, nửa miệng; râu, ria, sẹo phải có ở cả 3 hướng và khớp nhau khi quay.
- Nếp nhăn, chân chim, tàn nhang: nét mảnh một tông đậm hơn da, không quá 3 vạch mỗi vùng để ở 1x cỡ game (đầu 64 px) còn đọc được nét già mà không thành đốm bẩn.
- Biểu cảm dùng chung: code thay mắt và miệng theo bộ, giữ lông mày, má, nếp nhăn, râu, sẹo của gương mặt.
  Mỗi gương mặt khai `kieuMat` để code vẽ đúng cỡ: hộp mắt (tâm, bán trục), hộp miệng, mắt lúc bình thường là mở hay nhắm.
  - `vui`: mắt cười ^ cỡ hộp mắt, miệng mở có lưỡi; mặt vốn nhắm (`cu-ong`, `toet`) giữ mắt, chỉ đổi miệng.
  - `ngac-nhien`: mắt gốc kéo cao 1,2 lần như hiện nay; mặt vốn nhắm hoặc khe hẹp thì vẽ mắt tròn mở cỡ hộp mắt; lông mày nhướn 5 px; miệng tròn.
  - `chop-mat`: vạch ngang bo tròn cỡ hộp mắt; mặt vốn nhắm thì trùng `binh-thuong` (không chớp).
- Tỉ lệ: mắt không cao quá 1/4 chiều cao đầu, miệng không rộng quá 1/3 bề rộng mặt; kiểm tra ở 1x cỡ game bằng ảnh duyệt `xem/guong-mat.png` (18 mặt x 3 hướng x 4 biểu cảm, cỡ game và phóng to).

## 6. Cách sản xuất

1. Sheet AI (GPT Image 2, `openai-codex/gpt-image-2`), theo mẫu `nhan-vat/nguon/sheet-non.webp` nhưng cho mặt: mỗi hàng một gương mặt, 3 cột hướng (`xuong`, `xuong-trai`, `trai`), vẽ cả đầu với tóc ngắn gốc để AI giữ nét, nền trong suốt, 3 hàng mỗi sheet (1024x1536), đầu cao khoảng 350 px.
   Tham chiếu bắt buộc: `nguon/goc/nam-xuong.png`, `nam-xuong-trai.png`, `nam-trai.png` và sheet mặt đã duyệt để giữ cùng cỡ.
   Mô tả mỗi mặt lấy nguyên cột "Hình mắt" và "Lông mày, miệng, nét riêng" ở mục 4, kèm câu "mỗi đầu một hình mắt khác nhau, không nháy mắt".
   Lưu: `nhan-vat/nguon/sheet-guong-mat-<1..6>.webp`.
2. Cắt mảnh: mục mới trong `nhan-vat/cong-cu/nhan_vat_manh.py`:
   - bảng `GUONG_MAT = {id: (tên, nhóm, sheet, hàng, kieuMat)}`;
   - `cat_guong_mat(sheet, hang, huong)`: tách ô theo cực tiểu hình chiếu alpha (3 cột x 3 hàng), co ô về cỡ đầu nền bằng cách khớp hộp vùng da mặt của ô với hộp vùng da của `goc/nam-<huong>.png` (`phan_lop`), dời theo tâm vùng da;
   - lớp mặt = pixel trong vùng đầu (mặt nạ đầu nền nở 12 px, trừ mặt nạ tóc `mat_na_toc` của ô) mà không phải da theo `phan_lop`, nở 1 px, giữ alpha mềm; nhờ vậy râu dưới cằm, nếp nhăn trán, sẹo cũng vào lớp;
   - đầu nền vẫn vá da như `tach_mat` hiện nay (bỏ nét gốc), gương mặt `tuoi` lấy từ ảnh gốc như bây giờ;
   - biểu cảm: tổng quát `mat_mem` thành `bieu_cam(lop, kieuMat, huong, kieu)` theo mục 5;
   - hướng chéo: nếu sheet có cột `xuong-trai` thì dùng thẳng; thiếu thì uốn từ `xuong` bằng bản đồ đầu hiện có (`nhan-vat/README.md` mục cách dựng mảnh);
   - xuất `anh/mat/<id>-<huong>-<bieu cam>.png`, ghi `rig.json` theo mục 3, dựng `xem/guong-mat.png`, `npc/xem/npc-trang-phuc.png` ghép mặt NPC.
3. Game: `rig-nhan-vat.js`, `gui-man.js` (màn chào, Tủ đồ, chợ), `choi.js` (người câu giả, lưu, gói mạng), `npc/du-lieu.json`, `npc/npc-dong.json` thêm `mat`; `vat-pham/du-lieu.json` mục `mat`.
4. Kiểm tra: trang `xem/16-nhan-vat-ghep-manh.html` thêm ô chọn gương mặt; soi 3 hướng x 7 tư thế x 4 biểu cảm, không hở khớp mặt với tóc và nón; chạy game ở 1568x712, 1920x970, 844x390 DPR 3.

Ước lượng: 6 sheet, mỗi sheet trung bình 1,5 lần gọi (nháy mắt, lặp mắt, lệch ô) là khoảng 10 lần gọi, mỗi lần 1 tới 2 phút, cộng vài lần sửa đơn lẻ: 20 tới 30 phút sinh ảnh.
Mẫu lần này: 7 lần gọi cho 2 sheet hướng xuống (2 lần vẽ lại vì mắt lặp và nháy mắt), 8 lần cho 6 NPC, mỗi lần 1 tới 1,5 phút.
Script cắt và biểu cảm 1 ngày, code game và GUI 1 ngày, kiểm tra và sửa nét 0,5 ngày.

## 7. Điểm cần người dùng quyết

- Số mặt: 18 như mẫu, hay rút còn 14.
- Bán hay miễn phí: 6 mặt trẻ miễn phí và 12 mặt bán ở Shop Cô Mai (400 tới 800 xu), hay miễn phí hết.
- Mặt mặc định: nam `tuoi`, nữ `xinh`.
- Râu Ông Ba: chòm râu ngắn trong mặt `cu-ong` (bỏ râu dài khỏi `toc-ong-ba`) hay giữ râu dài.
- Tông da 3 mức làm cùng đợt hay để sau.
