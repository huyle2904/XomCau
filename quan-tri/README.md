# Quản trị

Trang quản trị gọn ở `/quan-tri/` cùng tên miền với game (`http://127.0.0.1:8765/quan-tri/` khi chạy thử), `noindex`.
Máy tính là chính, điện thoại xem được (dưới 900 px thì một cột).

## Có gì ở đâu

| File | Việc |
| --- | --- |
| `index.html` | Khung trang, các thẻ, form. |
| `quan-tri.js` | Đăng nhập, gọi RPC `qt_*`, `tk_*`, vẽ bảng và biểu đồ SVG (không thư viện ngoài). |
| `quan-tri.css` | Kiểu dáng: font, màu của `game/tokens.css`, nền giấy, khung viền nâu than. |

Dữ liệu đọc thêm: `choi-chung/du-lieu.json` (máy chủ), `game/du-lieu.js` (`taiDuLieu`: NPC, vật phẩm, sinh vật; `TEN_MAP`), `nhan-vat/du-lieu.json` (tên đồ), `game/bac-hiem.js` (tên bậc).

## Đăng nhập và quyền

- Đăng nhập bằng tài khoản game (tên + mật khẩu) qua Edge Function `tai-khoan` như game; phiên giữ ở `sessionStorage` khoá `xom-cau:quan-tri`, không đụng phiên game ở `localStorage`.
- Sau đăng nhập gọi `la_quan_tri()`; không phải admin thì báo "Không có quyền" và đăng xuất.
- Quyền nằm ở bảng `rieng.quan_tri` (không REST công khai).
  Cấp: `python choi-chung/cong-cu/them_quan_tri.py <ten-tai-khoan> [ghi chú]`; thu: `--xoa <ten>`; xem: `--ds` (chạy bằng quyền DB qua Management API, token CLI ngoài repo).
- Mọi RPC `qt_*`, `tk_*` là security definer, gọi `rieng.kiem_qt()` đầu tiên, lỗi `khong-co-quyen` nếu không phải admin; `anon` không có quyền gọi.
- Mỗi thao tác đổi dữ liệu ghi `rieng.nhat_ky_quan_tri` (ai, việc, chi tiết, lúc), xem ở thẻ Nhật ký.

## Các thẻ

1. Người chơi: tìm theo tên tài khoản, tên hiển thị hoặc UID (`qt_nguoi_choi`, 100 dòng, mới lưu trước); bấm một dòng xem tóm tắt bản lưu (`qt_chi_tiet`): xu, cấp, thời gian câu, giỏ, sổ cá, cần, mồi, vật liệu, đồ, xe, thú cưng, nhà, khoá, số quà đã nhận. Chỉ đọc.
2. Xử lý (người đang chọn ở thẻ 1): khoá 1/3/7/30 ngày hoặc tới khi mở (`qt_khoa`, `qt_mo_khoa`, bảng `rieng.khoa`); đổi tên hiển thị (`qt_doi_ten`); xoá mọi chat/loa của người đó hoặc từng tin trong bảng tin gần đây (`qt_tin`, `qt_xoa_tin`).
3. Tặng quà: xu, mồi, vật liệu, đồ cho người đang chọn hoặc mọi người, lời nhắn, hạn nhận (`qt_tang_qua`, `qt_ds_qua` có số người đã nhận).
4. Loa: loa toàn server (`qt_loa`), chọn môi trường `that` (game thật) hoặc `thu` (localhost).
5. Sự kiện: công tắc trong bảng `cau_hinh`: Nước xoáy ở một map trong N phút, nhân xu bán cá x1,5/2/3 trong N phút, thông báo bảo trì trong N giờ; Tắt là xoá khoá (`qt_dat_cau_hinh`).
6. Lỗi: lỗi JS gom theo dấu (tin + dòng đầu stack) trong 1/7/30 ngày: số lần, số người, phiên bản, điện thoại/máy tính, map, lần cuối (`qt_loi`); bấm xem 20 lần gần nhất kèm stack, thiết bị (`qt_loi_chi_tiet`).
7. Thống kê, 7 hoặc 30 ngày, giờ Việt Nam (`tk_*`):
   người chơi mỗi ngày, người mới, đăng ký, mỗi tuần, đang online (sự kiện `phien`/`vao_game` trong 6 phút);
   giữ chân ngày 1 và ngày 7 theo ngày đăng ký tài khoản;
   thời gian chơi trung bình mỗi người mỗi ngày;
   phễu người mới theo bước `nm-*` (thứ tự theo `nhiemVu` loại `nguoiMoi` trong `npc/du-lieu.json`);
   map đông nhất (người, lượt câu);
   xu kiếm (bán) và tiêu (mua) mỗi ngày, tiêu theo màn đang mở, top 10 nhiều xu từ `ban_luu`;
   lượt câu theo bậc, Huyền Thoại/Thần Thoại gần đây;
   tải xong và FPS trung vị theo điện thoại/máy tính, số lỗi mỗi ngày.
8. Kinh tế (kinh tế máy chủ, `qt_kt_bat_thuong(khu, giờ)`, chọn khu `thu`/`that`, 1 giờ, 24 giờ, 7 ngày):
   xu tăng nhiều nhất (`kt_nhat_ky` trừ `nhap`, theo lệnh, xu đang có);
   cá Quý trở lên mỗi giờ (`kt_ve` được, giờ nhiều nhất);
   vé bỏ, huỷ khi cá tốt (Hiếm trở lên, dấu hiệu chọn lại loài; `kt_ve` chỉ giữ 1 ngày);
   từ chối theo lý do và người bị từ chối nhiều nhất;
   nhập bản lưu cũ (`kt_nguoi.nhap`: xu, cấp, giỏ, loài gốc so với đã nhập).
9. Nhật ký: 100 thao tác admin gần nhất.

Cách game nhận quà, công tắc, khoá: `choi-chung/README.md` mục Vận hành và quản trị.

## Kiểm đã làm (2026-10-05)

Tài khoản thử `thu_qt_5141` (người chơi) và `thu_qt_5141a` (admin, cấp bằng `them_quan_tri.py`), đã xoá sau khi thử:
thấy người chơi và bản lưu; khoá thì đăng nhập, làm mới trả `bi-khoa` kèm lý do, chat bị từ chối ("Tài khoản đang bị khoá chat"), game báo khoá; mở khoá; đổi tên (game đổi `S.ten` qua quà `doiTen`); xoá tin theo id;
quà 500 xu + 3 giun + 1 áo vào game một lần, gọi lại và đăng nhập máy khác nhận rỗng; loa admin hiện "Loa xóm: ..." viền vàng;
Nước xoáy hiện chip "Nước xoáy" và `troiDoi.trangThai()` có lượt xoáy đang chạy ở Bến Cây Gạo (chưa soi hình vòng xoáy trên nước), giá bán cho NPC x2, thông báo bảo trì; lỗi `?thuLoi=1` có trong thẻ Lỗi; thống kê đủ 8 thẻ.
RLS: tài khoản thường gọi `qt_*`, `tk_*` bị `khong-co-quyen`; `anon` không đọc được `loi_js`, `su_kien_choi`, không thấy `rieng.quan_tri`.

## Chỗ còn yếu

- Xoá tin chỉ xoá bản lưu trên máy chủ; tin đã phát tới máy đang mở không thu lại được.
- Đổi tên: người đang chơi có thể ghi lại tên cũ vào hồ sơ công khai trước khi game nhận quà `doiTen` (tối đa 5 phút).
- Khoá chặn đăng nhập, làm mới, chat, loa; người bị khoá vẫn chơi một mình bằng bản trên máy, JWT đã cấp còn hiệu lực tối đa 10 phút.
- Quà "mọi người" nhận được cả khách mới tạo trong hạn quà.
- Thống kê dựa vào sự kiện máy tự gửi (có thể bị sửa), `mua` là xu giảm khi đang mở màn nào (gộp hai máy làm xu giảm cũng tính).
- Chưa phân trang danh sách người chơi (100 dòng), chưa xem báo cáo (`bao_cao`) trên trang.
