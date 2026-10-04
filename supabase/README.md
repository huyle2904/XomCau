# Supabase

Thư mục làm việc của Supabase CLI cho project `xom-cau` (ref `ydsochspzftcoofghezz`, Singapore).
Phục vụ chơi nhiều người, sự kiện theo map, bảng cá to nhất hôm nay, bạn bè và an toàn (chặn, báo cáo, chat qua máy chủ), lưu tiến trình và giữ tài khoản; chi tiết kiến trúc, giao thức, giới hạn: `choi-chung/README.md`.

| Đường | Việc |
| --- | --- |
| `migrations/20261002120000_phong_choi.sql` | Bảng chỗ ngồi `cho_ngoi`, hàm xếp phòng `vao_phong`, giữ chỗ `giu_cho`, rời `roi_phong`, danh sách phòng `ds_phong`, quyền vào kênh phòng (RLS trên `realtime.messages`). |
| `migrations/20261002130000_don_dep_choi_chung.sql` | Việc pg_cron dọn chỗ hết hạn và người dùng ẩn danh không dùng quá 30 ngày. |
| `migrations/20261002150000_su_kien_ca_to.sql` | Giờ máy chủ `gio_may_chu` (lịch sự kiện chung), ngày Việt Nam `ngay_vn`, bảng loài `loai_ca`, bảng `ca_to_nhat` (RLS, trigger `kiem_ca_to`), hàm `ghi_ca_to`, `ca_to_hom_nay`, pg_cron xoá bảng ngày cũ lúc 0:05 giờ Việt Nam. |
| `migrations/20261002170000_ban_be_an_toan.sql` | Hồ sơ công khai `ho_so_cong_khai`, bạn bè `loi_ket_ban`, `ban_be`, chặn `chan`, chat `tin_chat` (trigger kiểm chỗ ngồi và giới hạn tốc độ, `realtime.send` vào kênh máy chủ `mc:`), báo cáo `bao_cao` (chỉ ghi, trigger chụp 10 câu chat gần nhất); các hàm bạn bè, chặn; policy nhận ở kênh máy chủ; pg_cron xoá chat quá 30 ngày. |
| `migrations/20261002171000_bo_chan_theo_phien.sql` | Hàm `bo_chan_phien`: bỏ chặn người đang cùng phòng từ thẻ người. |
| `migrations/20261002190000_loa_xom.sql` | Loa toàn xóm: bảng `loa_xom` (trigger `kiem_loa_xom` kiểm chỗ ngồi, loài, bậc, cỡ, giới hạn tốc độ; `phat_loa_xom` phát tin `loa` vào kênh `loa:<khu>`), cột `loai_ca.hiem`, policy nhận kênh `loa:%`, pg_cron xoá loa cũ. |
| `migrations/20261002200000_luu_tien_trinh.sql` | Bản lưu `ban_luu` (mỗi người dùng một dòng, RLS chỉ chủ đọc, ghi, xoá; trigger `kiem_ban_luu` đặt người, phiên bản, chặn ghi dưới 5 giây), hàm `ghi_ban_luu` (ghi khi đúng phiên bản, lệch thì trả bản trên máy chủ để máy gộp). |
| `migrations/20261003140000_tai_khoan_ten.sql` | Tên đăng nhập/bcrypt cost 12, phiên refresh băm SHA-256, giới hạn tốc độ nguyên tử; schema riêng, chỉ service_role gọi xác thực; đăng ký giữ UID khách. |
| `migrations/20261003141000_the_gioi_chung.sql` | Cắt phòng: xoá vao_phong/ds_phong/số phòng, vao_map/roi_map, quyền kênh map chung, chat/bạn bè/báo cáo theo map. |
| `migrations/20261004100000_tach_nhip_lam_moi.sql` | `tai_khoan_xu_ly`: làm mới, đăng xuất đếm ở khoá riêng `ipr:` (200 lần mỗi 15 phút mỗi IP), không ăn vào hạn mức 30 lần đăng ký, đăng nhập (`ip:`); phần còn lại giữ nguyên. |
| `migrations/20261004120000_nha.sql` | Nhà riêng: bảng `nha` (mọi người đọc, chủ ghi; trigger `kiem_nha`), `moi_nha` (lời mời 10 phút), `duoc_vao_nha`, `vao_nha` (quyền, tối đa 8 người), `moi_qua_nha`, trigger `duoi_khach_nha`; `vao_map` từ chối map `nha-...`, `co_cho_trong_kenh` nhận kênh `nha:<khu>:<uid>`. |
| `functions/tai-khoan/index.ts` | Đăng ký/đăng nhập/refresh/logout không email; JWT ES256 10 phút, refresh 30 ngày, secret Edge không vào repo. |
| `.temp/` | Trạng thái máy của CLI (project đang liên kết), không vào git. |

- Liên kết một lần: `npx supabase@latest link --project-ref ydsochspzftcoofghezz`.
- Đẩy migration mới: `npx supabase@latest db push --linked`; mật khẩu CSDL đưa qua biến `SUPABASE_DB_PASSWORD`, đọc từ file ngoài repo, không ghi vào đâu trong repo.
- CLI tách câu SQL theo dấu chấm phẩy: thân hàm viết trong `$ham$ ... $ham$`; trong PL/pgSQL không đặt `CASE ... THEN` trong điều kiện `IF` (PL/pgSQL cắt điều kiện ở `THEN` đầu tiên).
- Bảng `loai_ca` là bản chép của `sinh-vat/du-lieu.json` (id, map, cỡ cm): sửa loài thì chạy `python choi-chung/cong-cu/dong_bo_loai_ca.py` (token quản trị lấy từ biến `SUPABASE_ACCESS_TOKEN` hoặc Windows Credential Manager "Supabase CLI:supabase", không ghi vào repo).
- Cấu hình ngoài migration: Auth anonymous bật (100 khách mới/giờ/IP), Realtime private-only; đăng ký tên/mật khẩu không dùng email hay SMTP.
- Gói Free của Realtime: tối đa 100 sự kiện mỗi giây cả project (mỗi tin trong map N người tính N sự kiện), 200 kết nối, 2 triệu sự kiện mỗi tháng; 20 người cùng map chơi dồn chỉ cập nhật khoảng 10 lần mỗi người mỗi phút (`choi-chung/README.md`, mục Ngân sách tin); muốn mượt hơn phải lên gói Pro hoặc đổi đường truyền, không chia phòng.
- Function `tai-khoan`: `npx supabase@latest functions deploy tai-khoan --project-ref ydsochspzftcoofghezz --no-verify-jwt --use-api`; gateway không kiểm JWT vì login/refresh chưa có JWT, đăng ký tự kiểm khách qua Auth và hàm CSDL chỉ service_role được gọi.
- Secret `XOMCAU_SIGNING_JWK`: JWK ES256 riêng nhập vào project ở trạng thái standby, giữ khoá GoTrue đang dùng; chỉ đặt trong Management API/Dashboard, không chép secret vào repo, log hay lịch sử lệnh.
- Các migration 20261002 là lịch sử triển khai, không sửa lại; hợp đồng đang chạy là map chung và tên/mật khẩu trong `choi-chung/README.md`.
- Script quản trị dùng chung: `cong-cu-chung/supabase_quan_tri.py` (`sql`, `goi`; token Supabase CLI hoặc `SUPABASE_ACCESS_TOKEN`).
- Đọc báo cáo (người kiểm duyệt): SQL Editor trên dashboard, ví dụ `select luc, ten_bi_bao, ly_do, kenh, tin from public.bao_cao where trang_thai = 'moi' order by luc desc;`, xử lý xong thì `update public.bao_cao set trang_thai = 'da-xem' where id = ...`; khoá publishable không đọc được bảng này.
