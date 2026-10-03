-- Lưu tiến trình lên máy chủ (choi-chung/README.md, mục Lưu đám mây và giữ tài khoản).
--
-- ban_luu: mỗi người dùng (auth.uid(), ẩn danh hay đã gắn email) một bản lưu, cùng nội dung bản lưu localStorage của game
-- (gui-man.js xuatS). Chỉ chủ đọc, ghi (RLS). Ghi qua ghi_ban_luu có số phiên bản: máy gửi phiên bản nó đang dựa vào, khác
-- phiên bản trên máy chủ (máy khác vừa ghi) thì không ghi mà trả bản trên máy chủ để máy gộp (game/luu-may.js) rồi ghi lại.
-- Một người ghi cách nhau ít nhất 5 giây; bản lưu tối đa 256 KB.

create table public.ban_luu (
  nguoi uuid primary key default auth.uid() references auth.users (id) on delete cascade,
  du jsonb not null check (jsonb_typeof(du) = 'object' and pg_column_size(du) <= 262144),
  phien_ban integer not null default 1,
  luc_may timestamptz, -- lúc bản lưu đổi trên máy gửi (luật gộp: phần "lấy theo bản mới hơn")
  luc timestamptz not null default now() -- lúc máy chủ nhận
);
alter table public.ban_luu enable row level security;
revoke all on table public.ban_luu from anon, authenticated;
grant select, delete on table public.ban_luu to authenticated;
grant insert (du, luc_may), update (du, luc_may) on table public.ban_luu to authenticated;
create policy "chi doc ban luu cua minh" on public.ban_luu for select to authenticated using (nguoi = (select auth.uid()));
create policy "chi them ban luu cua minh" on public.ban_luu for insert to authenticated with check (nguoi = (select auth.uid()));
create policy "chi sua ban luu cua minh" on public.ban_luu for update to authenticated
  using (nguoi = (select auth.uid())) with check (nguoi = (select auth.uid()));
create policy "chi xoa ban luu cua minh" on public.ban_luu for delete to authenticated using (nguoi = (select auth.uid()));

-- Mọi lần ghi (qua hàm hay gọi thẳng API) đều qua trigger: máy chủ đặt người, giờ nhận, tăng phiên bản; chặn ghi dồn.
create or replace function public.kiem_ban_luu()
returns trigger
language plpgsql
set search_path = ''
as $ham$
begin
  new.nguoi := auth.uid();
  new.luc := now();
  if tg_op = 'INSERT' then
    new.phien_ban := 1;
  else
    if old.luc > now() - interval '5 seconds' then
      raise exception 'luu qua nhanh' using errcode = '54000';
    end if;
    new.phien_ban := old.phien_ban + 1;
  end if;
  return new;
end;
$ham$;
create trigger kiem_ban_luu before insert or update on public.ban_luu
  for each row execute function public.kiem_ban_luu();

-- Ghi bản lưu nếu máy chủ vẫn ở đúng phiên bản máy gửi đang dựa vào (p_phien_ban; null hoặc 0 là máy chưa từng đồng bộ).
-- Trả: ok = true và phiên bản mới; hoặc ok = false kèm bản trên máy chủ (du, phien_ban, luc_may) để máy gộp rồi ghi lại.
-- Chạy bằng quyền người gọi nên RLS áp dụng (chỉ ghi được bản của mình).
create or replace function public.ghi_ban_luu(p_du jsonb, p_phien_ban integer, p_luc_may timestamptz)
returns table (ok boolean, phien_ban integer, du jsonb, luc_may timestamptz)
language plpgsql
security invoker
set search_path = ''
as $ham$
declare
  v uuid := auth.uid();
  v_moi integer;
  hien record;
begin
  if v is null then
    raise exception 'chua dang nhap' using errcode = '42501';
  end if;
  if coalesce(p_phien_ban, 0) = 0 then
    insert into public.ban_luu as b (du, luc_may) values (p_du, p_luc_may)
    on conflict (nguoi) do nothing
    returning b.phien_ban into v_moi;
  else
    update public.ban_luu b set du = p_du, luc_may = p_luc_may
    where b.nguoi = v and b.phien_ban = p_phien_ban
    returning b.phien_ban into v_moi;
  end if;
  if v_moi is not null then
    return query select true, v_moi, null::jsonb, null::timestamptz;
    return;
  end if;
  -- xung đột (máy khác vừa ghi) hoặc máy dựa vào bản đã bị xoá
  select b.phien_ban, b.du, b.luc_may into hien from public.ban_luu b where b.nguoi = v;
  if not found then
    insert into public.ban_luu as b (du, luc_may) values (p_du, p_luc_may) returning b.phien_ban into v_moi;
    return query select true, v_moi, null::jsonb, null::timestamptz;
    return;
  end if;
  return query select false, hien.phien_ban, hien.du, hien.luc_may;
end;
$ham$;
revoke all on function public.ghi_ban_luu(jsonb, integer, timestamptz) from public, anon;
grant execute on function public.ghi_ban_luu(jsonb, integer, timestamptz) to authenticated;
