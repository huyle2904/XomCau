-- Dọn định kỳ cho chơi nhiều người (pg_cron, có ở gói Free), mỗi ngày 03:17 giờ Việt Nam (20:17 UTC):
--   - chỗ ngồi đã hết hạn hơn 1 giờ (vao_phong cũng tự dọn chỗ hết hạn của map đang vào);
--   - người dùng ẩn danh không dùng quá 30 ngày: tạo trước 30 ngày, không đăng nhập và không làm mới phiên trong 30 ngày.
--     Người đó vào lại thì game tự đăng nhập ẩn danh mới (chưa có dữ liệu nào gắn với tài khoản ẩn danh).
create extension if not exists pg_cron with schema pg_catalog;
grant usage on schema cron to postgres;

create or replace function public.don_dep_choi_chung()
returns void
language sql
security definer
set search_path = ''
as $ham$
  delete from public.cho_ngoi c where c.het_han < now() - interval '1 hour';
  delete from auth.users u
  where u.is_anonymous
    and u.created_at < now() - interval '30 days'
    and coalesce(u.last_sign_in_at, u.created_at) < now() - interval '30 days'
    and not exists (
      select 1 from auth.refresh_tokens r where r.user_id = u.id::text and r.updated_at > now() - interval '30 days'
    );
$ham$;
revoke all on function public.don_dep_choi_chung() from public, anon, authenticated;

select cron.schedule('xom-cau-don-dep', '17 20 * * *', 'select public.don_dep_choi_chung()');
