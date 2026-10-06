# Kinh tế do máy chủ quyết

Mục tiêu (người dùng, 2026-10-06): trước khi mở công khai, xu, cá, đồ, điểm do máy chủ quyết.
Sửa JS, sửa bản lưu trên máy hay gọi RPC với số giả không ra xu, cá, đồ, điểm.
Trước đây mọi thứ máy tự khai: `S` của `game/gui-man.js` được lưu nguyên vào `ban_luu`, gộp ba chiều cộng xu hai bên.

## 1. Chọn nơi chạy luật

Luật chạy trong Postgres của Supabase: mỗi việc là một hàm `SECURITY DEFINER`, khoá dòng người chơi (`for update`) nên hai tab không tiêu trùng.
Lý do chọn Postgres thay Worker Cloudflare:
- Một chặng mạng (máy tới Supabase Singapore), không thêm chặng Worker tới Supabase.
- Đọc, kiểm, ghi trong cùng một giao dịch: không có cửa sổ đua giữa kiểm tiền và trừ tiền.
- Không tốn hạn mức 100.000 request mỗi ngày của Workers Free (mỗi lượt câu 2 lệnh, người chơi câu khoảng 5 lượt mỗi phút).
- Chạy như nhau với đường truyền Cloudflare và `?rt=sb`; trang quản trị đọc thẳng bằng SQL.
- Postgres 17 của project không có plv8, nên luật câu được viết lại bằng plpgsql.

Không chép tay số liệu hai nơi: `choi-chung/cong-cu/dong_bo_kinh_te.py` đọc `sinh-vat/du-lieu.json`, `vat-pham/du-lieu.json`, `npc/du-lieu.json`, `choi-chung/du-lieu.json` và hằng số của `game/luat-cau.js`, `game/bac-hiem.js` (chạy bằng node), rồi ghi vào bảng `kt_du_lieu` (jsonb).
Lịch Trời đổi (băm FNV, mulberry32, tránh sự kiện lớn) không viết lại bằng SQL: script chạy chính hàm JS `luotTroiDoi` của `game/troi-doi.js` và ghi sẵn lịch 2 năm vào `kt_troi_doi`.
Chỉ phần thuật toán chọn loài (`chonLoai`, lọc theo nước, giờ, lễ, sự kiện, con nước, trời đổi) có hai bản: JS cho máy diễn (người câu giả, ngoại tuyến), plpgsql cho máy chủ.
`python choi-chung/cong-cu/thu_kinh_te.py [N] [lọc]` so phân bố loài của hai bản trên cùng ngữ cảnh (độ lệch theo độ lệch chuẩn bốc mẫu) và gieo thử mọi map, mọi loại nước; chạy lại sau khi sửa một trong hai.
Đo 2026-10-06: 41 ngữ cảnh, N = 8.000 và N = 40.000 cho suối Đồi Thông, mọi loài lệch dưới 3 độ lệch chuẩn.
Dữ liệu đổi thì chạy lại `dong_bo_kinh_te.py`.

## 2. Bật theo khu

Cờ `cau_hinh` khoá `kinh_te_may_chu`: `{ "khu": ["thu"] }`.
Mọi hàm mới gọi `kt_bat(p_khu)` trước, khu chưa bật thì báo lỗi `kt-tat`.
Game hỏi `kt_vao(p_khu)` lúc vào: bật thì chạy chế độ máy chủ, không thì chạy như cũ (máy tự tính, gộp `ban_luu`).
Bản `main` đang chạy ở khu `that` không gọi hàm mới nào và `ghi_ban_luu` không đổi, nên không hỏng.
Bật cho khu `that` khi gộp: `update cau_hinh set gia_tri = '{"khu":["thu","that"]}' where khoa = 'kinh_te_may_chu'` ngay sau khi deploy bản gộp.
Sau khi `that` đã bật ổn định thì xoá đường "máy tự tính khi có mạng" (chỉ giữ cho ngoại tuyến) và cờ.

## 3. Mọi chỗ máy đang tự khai và hàm thay thế

| Việc | Chỗ trong game | Hàm máy chủ |
| --- | --- | --- |
| Vào game, nạp kinh tế | `luu-may.js`, `napS` | `kt_vao(khu)`: tạo dòng, nhập bản lưu cũ một lần, trả ảnh kinh tế |
| Chọn loài, cỡ cm | `choi.js` `chonCa`, `cau-ca.js` `layCa` | `bat_dau_cau(khu, map, nuoc, dep, phao, ngu_canh)` trả vé, loài, cm |
| Cá lên, đứt, sổng, mất mồi | `cau-ca.js` `vaoGio`, `dutDay`, `song`, `huyCau`; `gui-man.js` `khiCauDuoc` | `xong_cau(ve, kq)` |
| Bán cá (một con, cả giỏ) | `gui-man.js` `ban-cho`, `chot-ban-het` | `ban_ca(khu, npc, ids)` |
| Thả cá ra vảy cá | `gui-man.js` `tha` | `tha_ca(khu, ids)` |
| Mua mồi, cần, skin, đồ | `gui-man.js` `mua-moi`, `mua-can`, `mua-do` | `mua_moi`, `mua_can`, `mua_do` |
| Nâng cần (có tỉ lệ hỏng) | `gui-man.js` `chot-nang-cap` | `nang_can(khu, can)`, máy chủ gieo |
| Việc người mới, buổi đầu, khe nứt, việc ngày, việc lễ, bỏ qua hướng dẫn | `nhiem-vu.js` | `nhan_viec(khu, loai, id)`: đếm từ nhật ký câu, bán, mua của máy chủ; `bo_qua_huong_dan(khu)` |
| Danh hiệu có thưởng | `danh-hieu.js` `xet` | máy chủ tự xét sau mỗi lệnh |
| Mốc sổ cá | `gui-man.js` `nhanSoCa` | `nhan_so_ca(khu, map, khoa)` |
| Đơn bà Sáu | `don-hang.js` | `don_hom_nay`, `giao_don` (máy chủ bốc đơn) |
| Đổi rác | `viec-npc.js` | `doi_rac(khu, npc, ids)` (máy chủ gieo quà) |
| Quán nước | `quan-nuoc.js` | `goi_nuoc(khu, npc, id)` (hết hạn theo giờ máy chủ) |
| Thú cưng: mua, hạt, cho ăn, nhặt đồ, xin cá | `thu-cung.js` | `mua_thu`, `mua_hat`, `cho_an`, `thu_nhat`, `thu_xin_ca` |
| Xe | `xe.js` | `mua_xe` |
| Nhà, nâng nhà, nội thất | `nha.js` | `mua_nha`, `nang_nha`, `mua_noi_that`; bảng nhà ghi qua `ghi_nha(khu)`, trigger `kiem_nha` chặn bày món chưa mua, sai cấp nhà |
| Bể cá | `be-ca.js` | `tha_be`, `ra_gio`, `nang_be` |
| Thi câu | `su-kien.js` `ghiDiem`, `chot` | điểm ghi trong `xong_cau`; `bang_thi_cau`, `nhan_thuong_thi` |
| Cá to hôm nay | `ca-to.js` | ghi trong `xong_cau`, bỏ `ghi_ca_to` từ máy ở khu đã bật |
| Loa toàn xóm | `loa-xom.js` | trigger `kiem_loa_xom` đòi con cá có thật trong `kt_ca` ở khu đã bật |
| Quà quản trị | `qua-tang.js` | `nhan_qua(khu)` cộng thẳng vào kinh tế máy chủ ở khu đã bật |
| Cấp, kinh nghiệm | `gui-man.js` `congKn` | máy chủ cộng trong `xong_cau`, `nhan_viec` |
| `?xu=N` ở localhost | `choi.js` | chỉ còn ở chế độ ngoại tuyến |

Phần không quan trọng vẫn ở `ban_luu` như cũ: tên, giới, đồ đang mặc, gương mặt, mồi, cần, skin đang chọn, cài đặt, map, chỗ đứng, gợi ý đã biết, danh hiệu đang đeo, tên thú, xe đang dùng, bày nội thất, TV, quyền nhà.

## 4. Bảng

- `kt_nguoi (nguoi, khu, xu, cap, kn, kn_max, du jsonb, nhap jsonb, tao, cap_nhat)`: mỗi người mỗi khu một dòng; `du` giữ phần kinh tế còn lại theo đúng tên khoá của `S` (`soMoi`, `vatLieu`, `canCo`, `capCan`, `skinCo`, `doCo`, `daMo`, `moiMo`, `kyLuc`, `soCon`, `dotBien`, `gioToiDa`, `thiCau`, `danhHieuCo`, `demDanhHieu`, `beCa.bac`, `soCaNhan`, `doUong`, `donHang`, `thuCung`, `xe.co`, `nha.cap`, `noiThatCo`, việc, `mapDaDen`).
- `kt_ca (id, nguoi, khu, loai, cm, cho, luc)`: mỗi con cá một dòng, `cho` là `gio` hay `be`; `id` chính là id vé câu ra nó, nên máy và máy chủ gọi cùng tên một con.
- `kt_ve (id, nguoi, khu, map, nuoc, loai, hiem, cm, moi, bat_dau, xong, kq)`: vé câu, dùng một lần.
- `kt_nhat_ky (id, nguoi, khu, luc, lenh, xu, du)`: mọi lệnh thành công và mọi lần từ chối có lý do (để trang Quản trị soi).
- `kt_du_lieu (khoa, du)`, `kt_troi_doi (map, bao_truoc, bat_dau, ket_thuc, kieu)`: số liệu sinh từ repo.
- `kt_thi_cau (khu, map, vong, nguoi, ten, gam, cm, loai, luc, nhan, hang)`: điểm Thi câu từ cá máy chủ đã ghi; người câu giả của bảng sinh từ băm (khu, sự kiện, vòng) theo `thi.nguoiGia`, nên người chơi một mình không phải lúc nào cũng thắng.
- RLS: người chơi chỉ đọc dòng của mình ở `kt_nguoi`, `kt_ca`; không ai ghi thẳng; mọi ghi qua hàm.

Mỗi hàm trả `{ ok, loi, s }`: `s` là ảnh kinh tế (các khoá của `S` cộng `gio`, `beCa.ca` dựng từ `kt_ca`), máy chép đè vào `S`.

## 5. Luồng câu

```mermaid
sequenceDiagram
  participant M as Máy
  participant P as Postgres
  M->>P: bat_dau_cau(khu, map, nuoc, dep, phao, ngu_canh) lúc phao rơi
  P-->>M: vé, loài, hiem, keo, cm
  Note over M: chờ phao, rỉa, cắn, kéo như cũ (máy diễn)
  M->>P: xong_cau(vé, duoc | dut | song | huy)
  P-->>M: ảnh kinh tế, lanDau, kyLuc, lenCap
```

- Máy chủ kiểm: khu đã bật, có chỗ trong map đó (`cho_ngoi` còn hạn), có cần đang dùng, giỏ chưa đầy, `nuoc` là loại nước có trong map, giới hạn tốc độ (tối đa 10 vé mỗi phút, cách nhau ít nhất 2 giây).
- Máy chủ gieo loài và cm theo đúng luật `luat-cau.js`: bảng loài của map, bậc, mồi (còn mồi mới tính), cần và cấp cần, đồ uống đang có hạn, giờ game, lễ, sự kiện (vùng của phao), con nước, Trời đổi, Nước xoáy của quản trị, gọi bống.
- Ngữ cảnh máy tự khai mà máy chủ không tính lại được (điểm phao, trong vòng xoáy, quăng đẹp, đang gọi bống, cá tập) chỉ được nhận khi điều kiện đó đang có thật ở máy chủ: vòng xoáy chỉ khi map đang Trời đổi kiểu xoáy; gọi bống mỗi `goi.hoiPhut` phút một lần, một con mỗi lần; cá tập một lần mỗi người.
- `xong_cau`: vé của mình, chưa dùng, chưa quá 180 giây, thời gian từ lúc phát vé không ngắn hơn mức tối thiểu theo bậc (`kinhTe.toiThieuGiay`); được thì cá vào `kt_ca`, sổ cá, kỷ lục, số con, cấp, trừ mồi; đứt, sổng, huỷ lúc kéo thì trừ mồi.
- Vé mới mở khi vé cũ chưa xong thì vé cũ đóng `bo`; nhiều vé bỏ có cá tốt là dấu hiệu chọn lại loài, trang Quản trị hiện.

## 6. Máy diễn, máy chủ quyết

`game/kinh-te.js` xếp lệnh nối tiếp từng người, đo thời gian mỗi lệnh.
Việc chắc chắn (bán, mua, thả, nhận thưởng có số cố định): máy tính trước để hiện ngay, gửi lệnh, ảnh kinh tế trả về chép đè; máy chủ từ chối thì số quay về và báo lý do.
Việc có gieo (loài, cm, nâng cần, đổi rác, đơn, thú nhặt đồ): chờ máy chủ trả rồi mới hiện.
Ảnh kinh tế chỉ chép khi không còn lệnh nào đang chờ, nên không nhấp nháy giữa các lệnh nối nhau.

## 7. Chuyển dữ liệu cũ

Lần đầu `kt_vao` ở một khu: đọc `ban_luu.du` của người đó, nhập một lần với trần, ghi `nhap` (bản gốc và bản đã nhập) và một dòng nhật ký `nhap`.
Trần: xu tối đa 1.000 + 4.000 x giờ câu, không quá 200.000; giờ câu là `giayCau` của bản lưu nhưng không quá 1/3 tuổi tài khoản (`auth.users.created_at`), vì `giayCau` do máy tự khai; cấp tối đa 1 + 0,2 x phút câu; mồi, vật liệu tối đa 999 mỗi loại; cá trong giỏ tối đa sức chứa, chỉ loài có thật, cm kẹp trong khoảng của loài; đồ, cần, skin, xe, thú, nội thất chỉ id có trong dữ liệu; cấp cần không quá `toiDa`.
Mỗi người mỗi khu chỉ nhập một lần (`kt_da_nhap`, còn lại sau khi chơi lại): không sửa `ban_luu` rồi chơi lại để nhập lại.
Chơi lại từ đầu (`kt_choi_lai`) xoá kinh tế của mình ở khu, lần vào sau là người mới.
Tài khoản quản trị (`rieng.quan_tri`, như `admin2904`) nhập không trần.
Trang Quản trị xem bảng nhập.

## 8. Ngoại tuyến và mất mạng

Chọn cách an toàn: không xếp hàng lệnh khi mất mạng.
Câu ngoại tuyến không có vé hợp lệ (vé chỉ máy chủ phát), nên mọi lệnh xếp hàng đều là lời tự khai, không kiểm được.
- `?mang=0`, chưa có phiên, máy chủ không trả lời lúc vào: "Chơi thử ngoại tuyến", chip trên HUD ghi rõ, bản lưu riêng `xom-cau:choi:ngoai-tuyen` chép từ bản trên máy lúc bắt đầu, không bao giờ gửi lên máy chủ hay gộp vào bản thật.
- Đang chơi chế độ máy chủ mà mất mạng: đi lại, chat vẫn được; quăng câu, bán, mua báo "Mất mạng, chưa ghi được" và không đổi số; có mạng lại thì `kt_vao` nạp lại ảnh kinh tế.

## 9. Chống phụ

- Nhật ký `kt_nhat_ky`; `qt_kt_bat_thuong` (trang Quản trị, tab Kinh tế): xu tăng nhiều nhất 24 giờ, cá Quý trở lên mỗi giờ, tỉ lệ vé bỏ, số lần bị từ chối theo lý do, bảng nhập dữ liệu cũ.
- Worker DO bỏ tin `tt` đi nhanh hơn tốc độ cho phép hay dịch chuyển xa vô lý (trừ lúc vào kênh, cổng, đi nhanh, xe).

## 10. Rủi ro

- Thuật toán chọn loài có hai bản (JS, plpgsql): lệch là sai luật; `thu_kinh_te.py` so phân bố, chạy sau mỗi lần sửa.
- Ngữ cảnh tự khai (điểm phao trong vùng sự kiện, trong vòng xoáy, quăng đẹp, loại nước) chỉ kiểm hợp lệ, không kiểm vị trí thật: người sửa JS chọn được điều kiện tốt nhất đang có thật, không tạo ra cá ngoài luật.
- Thấy loài ngay lúc phao rơi: bỏ vé để chọn lại loài bị chặn bởi giới hạn tốc độ và hiện trên trang Quản trị, chưa phạt tự động.
- Đồ uống, thú no tính theo giờ máy chủ thay vì giây đang chơi.
- Lịch Trời đổi ghi sẵn 2 năm: hết lịch thì máy chủ coi như trời thường; `dong_bo_kinh_te.py` ghi lại.
- Độ trễ: mỗi lệnh một chặng tới Singapore; lệnh chắc chắn hiện ngay nhờ máy tính trước.
