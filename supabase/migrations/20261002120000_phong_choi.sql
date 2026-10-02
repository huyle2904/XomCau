-- Phòng chơi nhiều người (game/mang.js, choi-chung/README.md): chỗ ngồi, chọn phòng, quyền vào kênh Realtime.
--
-- Mỗi tab đang chơi giữ một chỗ (cho_ngoi) trong một phòng của một map; tab gọi giu_cho mỗi 45 giây, chỗ không được giữ
-- thì hết hạn sau 150 giây. Kênh Realtime của phòng là 'phong:<khu>:<map>:<so>' (private); RLS trên realtime.messages chỉ
-- cho người đang có chỗ trong đúng phòng đó vào kênh, nhận và gửi (broadcast, presence). Không ai đọc, ghi thẳng bảng
-- cho_ngoi: mọi việc đi qua các hàm security definer dưới đây.
--
-- khu: 'that' là game thật (xom-cau.vercel.app), 'thu' là máy làm game (127.0.0.1, localhost) để người thử không lẫn
-- vào phòng của người chơi thật.

create table public.cho_ngoi (
  nguoi uuid not null default auth.uid() references auth.users (id) on delete cascade,
  phien text not null check (phien ~ '^[a-z0-9]{8,40}$'),
  khu text not null check (khu in ('that', 'thu')),
  map text not null check (map ~ '^[a-z0-9-]{2,40}$'),
  so integer not null check (so between 1 and 999),
  vao_luc timestamptz not null default now(),
  het_han timestamptz not null,
  primary key (nguoi, phien)
);
create index cho_ngoi_phong on public.cho_ngoi (khu, map, so);
alter table public.cho_ngoi enable row level security;
revoke all on table public.cho_ngoi from anon, authenticated;

-- Xếp phòng theo luật tai-lieu/thiet-ke/thiet-ke-game.md mục 5, trong khoá của map (hai người cùng vào không vượt sức chứa):
--   1. p_muon (phòng trong link mời hoặc chọn trong Bản đồ) nếu còn chỗ; p_ban = true (link mời của bạn) được thêm chỗ mềm;
--   2. p_cu (số phòng ở map trước) nếu còn chỗ;
--   3. phòng đông nhất còn ít nhất p_trong_toi_thieu chỗ trống;
--   4. mở phòng mới: số nhỏ nhất chưa có ai.
-- Sức chứa, chỗ mềm, tỉ lệ trống do game truyền (choi-chung/du-lieu.json); ở đây chỉ kẹp trong khoảng an toàn.
-- Trả về số phòng đã xếp và số chỗ đang có trong phòng đó (tính cả mình).
create or replace function public.vao_phong(
  p_phien text,
  p_khu text,
  p_map text,
  p_muon integer default null,
  p_ban boolean default false,
  p_cu integer default null,
  p_suc_chua integer default 25,
  p_cho_mem integer default 3,
  p_trong_toi_thieu real default 0.25
)
returns table (so integer, so_nguoi integer)
language plpgsql
security definer
set search_path = ''
as $ham$
#variable_conflict use_column
declare
  v_nguoi uuid := auth.uid();
  v_suc integer := least(greatest(coalesce(p_suc_chua, 25), 1), 50);
  v_mem integer := least(greatest(coalesce(p_cho_mem, 0), 0), 10);
  v_trong real := least(greatest(coalesce(p_trong_toi_thieu, 0.25), 0), 0.9);
  -- phòng muốn vào nhận tới v_tran_muon người (link mời của bạn được thêm chỗ mềm); IF của plpgsql cắt điều kiện ở THEN
  -- đầu tiên nên không đặt CASE trong điều kiện
  v_tran_muon integer := v_suc + (case when coalesce(p_ban, false) then v_mem else 0 end);
  v_so integer;
begin
  if v_nguoi is null then
    raise exception 'can dang nhap' using errcode = '28000';
  end if;
  if p_phien is null or p_phien !~ '^[a-z0-9]{8,40}$' or p_khu not in ('that', 'thu') or p_map !~ '^[a-z0-9-]{2,40}$' then
    raise exception 'phong khong hop le' using errcode = '22023';
  end if;
  perform pg_advisory_xact_lock(hashtext('xom-cau:phong:' || p_khu || ':' || p_map));
  delete from public.cho_ngoi c where c.het_han < now();
  delete from public.cho_ngoi c where c.nguoi = v_nguoi and c.phien = p_phien;
  -- mỗi người tối đa 4 chỗ (4 tab cùng mở); thừa thì nhả chỗ cũ nhất
  delete from public.cho_ngoi c
  where c.nguoi = v_nguoi
    and c.phien in (select c2.phien from public.cho_ngoi c2 where c2.nguoi = v_nguoi order by c2.vao_luc desc offset 3);

  if p_muon between 1 and 999
    and (select count(*) from public.cho_ngoi c where c.khu = p_khu and c.map = p_map and c.so = p_muon) < v_tran_muon then
    v_so := p_muon;
  elsif p_cu between 1 and 999
    and (select count(*) from public.cho_ngoi c where c.khu = p_khu and c.map = p_map and c.so = p_cu) < v_suc then
    v_so := p_cu;
  else
    select d.so into v_so
    from (
      select c.so, count(*) as n from public.cho_ngoi c where c.khu = p_khu and c.map = p_map group by c.so
    ) d
    where d.n <= v_suc - ceil(v_suc * v_trong)
    order by d.n desc, d.so
    limit 1;
    if v_so is null then
      select min(s.so) into v_so
      from generate_series(1, 999) as s(so)
      where not exists (select 1 from public.cho_ngoi c where c.khu = p_khu and c.map = p_map and c.so = s.so);
    end if;
  end if;

  insert into public.cho_ngoi (nguoi, phien, khu, map, so, het_han)
  values (v_nguoi, p_phien, p_khu, p_map, v_so, now() + interval '150 seconds');
  return query
    select v_so, (select count(*)::integer from public.cho_ngoi c where c.khu = p_khu and c.map = p_map and c.so = v_so);
end;
$ham$;

-- Giữ chỗ thêm 150 giây; trả về false nếu chỗ đã hết hạn hoặc không có (game xếp lại vào đúng phòng đang ở).
create or replace function public.giu_cho(p_phien text)
returns boolean
language sql
security definer
set search_path = ''
as $ham$
  with g as (
    update public.cho_ngoi c set het_han = now() + interval '150 seconds'
    where c.nguoi = auth.uid() and c.phien = p_phien and c.het_han > now()
    returning 1
  )
  select exists (select 1 from g);
$ham$;

-- Nhả chỗ (rời phòng, đổi map, đóng tab).
create or replace function public.roi_phong(p_phien text)
returns void
language sql
security definer
set search_path = ''
as $ham$
  delete from public.cho_ngoi c where c.nguoi = auth.uid() and c.phien = p_phien;
$ham$;

-- Các phòng đang có người của một map và số chỗ đang giữ (Bản đồ: đổi phòng).
create or replace function public.ds_phong(p_khu text, p_map text)
returns table (so integer, so_nguoi integer)
language sql
stable
security definer
set search_path = ''
as $ham$
  select c.so, count(*)::integer
  from public.cho_ngoi c
  where c.khu = p_khu and c.map = p_map and c.het_han > now()
  group by c.so
  order by c.so;
$ham$;

-- Người đang gọi có chỗ trong phòng của kênh này không (dùng trong RLS của realtime.messages).
create or replace function public.co_cho_trong_kenh(p_kenh text)
returns boolean
language sql
stable
security definer
set search_path = ''
as $ham$
  select exists (
    select 1 from public.cho_ngoi c
    where c.nguoi = auth.uid() and c.het_han > now() and p_kenh = 'phong:' || c.khu || ':' || c.map || ':' || c.so
  );
$ham$;

revoke all on function public.vao_phong(text, text, text, integer, boolean, integer, integer, integer, real) from public, anon;
revoke all on function public.giu_cho(text) from public, anon;
revoke all on function public.roi_phong(text) from public, anon;
revoke all on function public.ds_phong(text, text) from public, anon;
revoke all on function public.co_cho_trong_kenh(text) from public, anon;
grant execute on function public.vao_phong(text, text, text, integer, boolean, integer, integer, integer, real) to authenticated;
grant execute on function public.giu_cho(text) to authenticated;
grant execute on function public.roi_phong(text) to authenticated;
grant execute on function public.ds_phong(text, text) to authenticated;
grant execute on function public.co_cho_trong_kenh(text) to authenticated;

-- Kênh phòng (private): chỉ người có chỗ trong đúng phòng được vào, nhận và gửi broadcast, presence.
-- Realtime kiểm lúc vào kênh và khi client gửi token mới, không kiểm từng tin (giới hạn tốc độ nằm ở game/mang.js).
create policy "nguoi co cho nhan tin phong"
on realtime.messages
for select
to authenticated
using (
  realtime.messages.extension in ('broadcast', 'presence')
  and (select public.co_cho_trong_kenh((select realtime.topic())))
);

create policy "nguoi co cho gui tin phong"
on realtime.messages
for insert
to authenticated
with check (
  realtime.messages.extension in ('broadcast', 'presence')
  and (select public.co_cho_trong_kenh((select realtime.topic())))
);
