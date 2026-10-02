# Supabase

Thư mục làm việc của Supabase CLI cho project `xom-cau` (ref `ydsochspzftcoofghezz`, Singapore).
Hiện chỉ phục vụ chơi nhiều người; chi tiết kiến trúc, giao thức, giới hạn: `choi-chung/README.md`.

| Đường | Việc |
| --- | --- |
| `migrations/20261002120000_phong_choi.sql` | Bảng chỗ ngồi `cho_ngoi`, hàm xếp phòng `vao_phong`, giữ chỗ `giu_cho`, rời `roi_phong`, danh sách phòng `ds_phong`, quyền vào kênh phòng (RLS trên `realtime.messages`). |
| `migrations/20261002130000_don_dep_choi_chung.sql` | Việc pg_cron dọn chỗ hết hạn và người dùng ẩn danh không dùng quá 30 ngày. |
| `.temp/` | Trạng thái máy của CLI (project đang liên kết), không vào git. |

- Liên kết một lần: `npx supabase@latest link --project-ref ydsochspzftcoofghezz`.
- Đẩy migration mới: `npx supabase@latest db push --linked`; mật khẩu CSDL đưa qua biến `SUPABASE_DB_PASSWORD`, đọc từ file ngoài repo, không ghi vào đâu trong repo.
- CLI tách câu SQL theo dấu chấm phẩy: thân hàm viết trong `$ham$ ... $ham$`; trong PL/pgSQL không đặt `CASE ... THEN` trong điều kiện `IF` (PL/pgSQL cắt điều kiện ở `THEN` đầu tiên).
- Cấu hình không nằm trong migration (đặt qua Management API, xem `choi-chung/README.md` mục Máy chủ): bật đăng nhập ẩn danh, giới hạn 100 người ẩn danh mới mỗi giờ mỗi IP, Realtime chỉ cho kênh private.
