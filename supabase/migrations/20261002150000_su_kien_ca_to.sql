-- Sự kiện theo map và bảng "cá to nhất hôm nay" (choi-chung/README.md, mục Sự kiện, mục Cá to nhất hôm nay).
--
-- gio_may_chu(): giờ máy chủ (ms từ 1970) để mọi máy tính cùng một lịch sự kiện dù đồng hồ máy lệch.
-- loai_ca: cỡ cm hợp lệ của từng loài (đồng bộ từ sinh-vat/du-lieu.json bằng choi-chung/cong-cu/dong_bo_loai_ca.py).
-- ca_to_nhat: mỗi người một dòng mỗi map mỗi ngày (giờ Việt Nam) giữ con cá to nhất; ai cũng đọc, chỉ ghi dòng của mình
-- (RLS), trigger kiểm loài đúng map, cỡ trong khoảng của loài, chỉ tăng, không ghi dồn dưới 3 giây.

create or replace function public.gio_may_chu()
returns double precision
language sql
volatile
set search_path = ''
as $ham$
  select extract(epoch from clock_timestamp()) * 1000;
$ham$;
grant execute on function public.gio_may_chu() to anon, authenticated;

create or replace function public.ngay_vn()
returns date
language sql
stable
set search_path = ''
as $ham$
  select (now() at time zone 'Asia/Ho_Chi_Minh')::date;
$ham$;
grant execute on function public.ngay_vn() to anon, authenticated;

create table public.loai_ca (
  id text primary key check (id ~ '^[a-z0-9-]{2,60}$'),
  map text not null,
  cm_min integer not null check (cm_min >= 0),
  cm_max integer not null check (cm_max >= cm_min)
);
alter table public.loai_ca enable row level security;
revoke all on table public.loai_ca from anon, authenticated;
grant select on table public.loai_ca to anon, authenticated;
create policy "ai cung doc loai ca" on public.loai_ca for select to anon, authenticated using (true);

create table public.ca_to_nhat (
  ngay date not null default public.ngay_vn(),
  map text not null,
  nguoi uuid not null default auth.uid() references auth.users (id) on delete cascade,
  ten text not null,
  loai text not null references public.loai_ca (id) on delete cascade,
  cm integer not null,
  luc timestamptz not null default now(),
  primary key (ngay, map, nguoi)
);
create index ca_to_nhat_bang on public.ca_to_nhat (ngay, map, cm desc);
create index ca_to_nhat_nguoi on public.ca_to_nhat (nguoi, luc desc);
alter table public.ca_to_nhat enable row level security;
revoke all on table public.ca_to_nhat from anon, authenticated;
grant select on table public.ca_to_nhat to anon, authenticated;
-- được ghi cả cột nguoi để RLS (không phải quyền cột) là thứ chặn ghi hộ người khác
grant insert (map, ten, loai, cm, nguoi), update (ten, loai, cm) on table public.ca_to_nhat to authenticated;
create policy "ai cung doc ca to" on public.ca_to_nhat for select to anon, authenticated using (true);
create policy "chi ghi ky luc cua minh" on public.ca_to_nhat for insert to authenticated
  with check (nguoi = (select auth.uid()));
create policy "chi sua ky luc cua minh" on public.ca_to_nhat for update to authenticated
  using (nguoi = (select auth.uid())) with check (nguoi = (select auth.uid()));

-- Mọi lần ghi (qua hàm ghi_ca_to hay gọi thẳng API) đều qua trigger này.
create or replace function public.kiem_ca_to()
returns trigger
language plpgsql
set search_path = ''
as $ham$
declare
  v_loai public.loai_ca;
begin
  new.ngay := public.ngay_vn();
  new.luc := now();
  new.ten := left(btrim(regexp_replace(coalesce(new.ten, ''), '[[:cntrl:]<>]', '', 'g')), 24);
  if new.ten = '' then
    new.ten := 'Bạn câu';
  end if;
  select * into v_loai from public.loai_ca l where l.id = new.loai;
  if v_loai.id is null or v_loai.map <> new.map or new.cm < v_loai.cm_min or new.cm > v_loai.cm_max then
    raise exception 'ca khong hop le' using errcode = '22023';
  end if;
  if tg_op = 'UPDATE' and new.cm < old.cm then
    raise exception 'ky luc chi tang' using errcode = '22023';
  end if;
  if exists (select 1 from public.ca_to_nhat c where c.nguoi = new.nguoi and c.luc > now() - interval '3 seconds') then
    raise exception 'ghi qua nhanh' using errcode = '54000';
  end if;
  return new;
end;
$ham$;
create trigger kiem_ca_to before insert or update on public.ca_to_nhat
  for each row execute function public.kiem_ca_to();

-- Ghi con cá vừa câu nếu to hơn kỷ lục hôm nay của mình ở map đó; trả về true nếu đã ghi. Chạy bằng quyền người gọi nên RLS
-- áp dụng (chỉ ghi được dòng của mình).
create or replace function public.ghi_ca_to(p_map text, p_loai text, p_cm integer, p_ten text)
returns boolean
language plpgsql
security invoker
set search_path = ''
as $ham$
begin
  insert into public.ca_to_nhat as c (map, loai, cm, ten)
  values (p_map, p_loai, p_cm, p_ten)
  on conflict (ngay, map, nguoi) do update
    set loai = excluded.loai, cm = excluded.cm, ten = excluded.ten
    where excluded.cm > c.cm;
  return found;
end;
$ham$;
revoke all on function public.ghi_ca_to(text, text, integer, text) from public, anon;
grant execute on function public.ghi_ca_to(text, text, integer, text) to authenticated;

-- Bảng hôm nay (giờ Việt Nam) của một map: cá to nhất trước, bằng nhau thì ai câu trước đứng trên.
create or replace function public.ca_to_hom_nay(p_map text, p_so integer default 10)
returns table (ten text, loai text, cm integer, luc timestamptz, la_toi boolean)
language sql
stable
security invoker
set search_path = ''
as $ham$
  select c.ten, c.loai, c.cm, c.luc, c.nguoi = auth.uid()
  from public.ca_to_nhat c
  where c.ngay = public.ngay_vn() and c.map = p_map
  order by c.cm desc, c.luc
  limit least(greatest(coalesce(p_so, 10), 1), 20);
$ham$;
grant execute on function public.ca_to_hom_nay(text, integer) to anon, authenticated;

-- Ngày mới (00:05 giờ Việt Nam, 17:05 UTC): xoá bảng của các ngày trước.
select cron.schedule('xom-cau-ca-to-ngay-moi', '5 17 * * *', 'delete from public.ca_to_nhat where ngay < public.ngay_vn()');
