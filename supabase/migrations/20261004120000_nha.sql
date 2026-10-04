-- Nhà riêng (tai-lieu/thiet-ke/thiet-ke-game.md mục 7, game/nha.js): bảng `nha` (mọi người đọc, chủ ghi), kênh nhà
-- 'nha:<khu>:<uid chủ>' cùng cơ chế chỗ ngồi/presence/chat như kênh map, tối đa 8 người; quyền vào nhà (bạn bè, mọi người,
-- khoá), lời mời qua nhà, đuổi khách khi chủ đổi quyền.
-- Chỗ ngồi trong nhà là `cho_ngoi.map = 'nha-<uid chủ>'` (36 ký tự uuid + 4 = 40, vừa ràng buộc cột): chat, tin bạn bè, báo cáo
-- dùng nguyên kênh máy chủ 'mc:<khu>:nha-<uid>'; chỉ vao_nha mới xếp được chỗ này (vao_map từ chối mọi map 'nha-...').

-- ---------- bảng nhà ----------
create table public.nha (
  uid uuid primary key default auth.uid() references auth.users (id) on delete cascade,
  cap integer not null default 1 check (cap between 1 and 3),
  noi_that jsonb not null default '[]'::jsonb check (jsonb_typeof(noi_that) = 'array' and jsonb_array_length(noi_that) <= 200 and octet_length(noi_that::text) <= 32768),
  tv jsonb check (tv is null or (jsonb_typeof(tv) = 'object' and octet_length(tv::text) <= 200)),
  quyen text not null default 'ban-be' check (quyen in ('ban-be', 'moi-nguoi', 'khoa')),
  cap_nhat timestamptz not null default now()
);
alter table public.nha enable row level security;
revoke all on table public.nha from anon, authenticated;
grant select, insert, update, delete on table public.nha to authenticated;
create policy "moi nguoi doc nha" on public.nha for select to authenticated using (true);
create policy "chu them nha" on public.nha for insert to authenticated with check (uid = (select auth.uid()));
create policy "chu sua nha" on public.nha for update to authenticated using (uid = (select auth.uid())) with check (uid = (select auth.uid()));
create policy "chu xoa nha" on public.nha for delete to authenticated using (uid = (select auth.uid()));

-- Kiểm dòng nhà: món nội thất { id, x, y, lat }, TV { video: id YouTube 11 ký tự, batDau: ms giờ chung }; video mới mà batDau
-- lệch giờ máy chủ quá 10 phút thì lấy giờ máy chủ (khách tính chỗ phát từ batDau).
create function public.kiem_nha()
returns trigger
language plpgsql
security definer
set search_path = ''
as $ham$
declare
  m jsonb;
  bay_gio double precision := extract(epoch from now()) * 1000;
begin
  new.cap_nhat := now();
  for m in select value from jsonb_array_elements(new.noi_that) loop
    if jsonb_typeof(m) <> 'object' or coalesce(m->>'id', '') !~ '^[a-z0-9-]{1,40}$' or jsonb_typeof(m->'x') is distinct from 'number' or jsonb_typeof(m->'y') is distinct from 'number' then
      raise exception 'noi that khong hop le' using errcode = '22023';
    end if;
  end loop;
  if new.tv is not null and new.tv <> '{}'::jsonb then
    if coalesce(new.tv->>'video', '') !~ '^[A-Za-z0-9_-]{11}$' or jsonb_typeof(new.tv->'batDau') is distinct from 'number' then
      raise exception 'tv khong hop le' using errcode = '22023';
    end if;
    if (tg_op = 'INSERT' or old.tv is null or old.tv->>'video' is distinct from new.tv->>'video' or old.tv->'batDau' is distinct from new.tv->'batDau')
      and abs((new.tv->>'batDau')::double precision - bay_gio) > 600000 then
      new.tv := jsonb_build_object('video', new.tv->>'video', 'batDau', round(bay_gio));
    end if;
  end if;
  return new;
end;
$ham$;
create trigger kiem_nha before insert or update on public.nha for each row execute function public.kiem_nha();

-- ---------- lời mời qua nhà ----------
-- Chủ mời bạn: lời mời sống 10 phút, cho người được mời vào nhà dù quyền là Bạn bè hay Khoá. Bảng chỉ hàm máy chủ đọc, ghi.
create table public.moi_nha (
  chu uuid not null references auth.users (id) on delete cascade,
  khach uuid not null references auth.users (id) on delete cascade,
  het_han timestamptz not null,
  primary key (chu, khach),
  check (chu <> khach)
);
alter table public.moi_nha enable row level security;
revoke all on table public.moi_nha from anon, authenticated;

-- Người u có được vào nhà của p_chu không: chủ luôn được; không thì nhà phải có, chủ không chặn u, và (đang có lời mời, hoặc
-- quyền Mọi người, hoặc quyền Bạn bè mà u là bạn của chủ).
create function public.duoc_vao_nha(p_chu uuid, u uuid)
returns boolean
language sql
stable
security definer
set search_path = ''
as $ham$
  select u = p_chu or exists (
    select 1 from public.nha n
    where n.uid = p_chu
      and not exists (select 1 from public.chan c where c.nguoi = p_chu and c.bi_chan = u)
      and (
        exists (select 1 from public.moi_nha l where l.chu = p_chu and l.khach = u and l.het_han > now())
        or n.quyen = 'moi-nguoi'
        or (n.quyen = 'ban-be' and exists (select 1 from public.ban_be b where b.nguoi = p_chu and b.ban = u))
      )
  );
$ham$;
revoke all on function public.duoc_vao_nha(uuid, uuid) from public, anon, authenticated;

-- Vào nhà của p_chu: như vao_map nhưng kiểm quyền và tối đa 8 người (chủ luôn vào được). Lỗi: 'nha khoa' (không được vào),
-- 'nha day' (đủ 8 người), 'nha khong hop le'. Trả số chỗ đang có trong nhà (tính cả mình).
create function public.vao_nha(p_phien text, p_khu text, p_chu uuid)
returns integer
language plpgsql
security definer
set search_path = ''
as $ham$
declare
  u uuid := auth.uid();
  m text;
begin
  if u is null then raise exception 'can dang nhap' using errcode = '28000'; end if;
  if p_phien is null or p_phien !~ '^[a-z0-9]{8,40}$' or p_khu is null or p_khu not in ('that', 'thu') or p_chu is null then
    raise exception 'nha khong hop le' using errcode = '22023';
  end if;
  if not public.duoc_vao_nha(p_chu, u) then raise exception 'nha khoa' using errcode = '42501'; end if;
  m := 'nha-' || p_chu::text;
  perform pg_advisory_xact_lock(hashtext('xom-cau:map:' || p_khu || ':' || m));
  delete from public.cho_ngoi where het_han < now();
  delete from public.cho_ngoi c where c.nguoi = u and c.phien = p_phien;
  delete from public.cho_ngoi c where c.nguoi = u and c.phien in (select phien from public.cho_ngoi where nguoi = u order by vao_luc desc offset 3);
  if u <> p_chu and (select count(*) from public.cho_ngoi c where c.khu = p_khu and c.map = m and c.het_han > now()) >= 8 then
    raise exception 'nha day' using errcode = '53400';
  end if;
  insert into public.cho_ngoi (nguoi, phien, khu, map, het_han) values (u, p_phien, p_khu, m, now() + interval '150 seconds');
  return (select count(*)::integer from public.cho_ngoi where khu = p_khu and map = m and het_han > now());
end;
$ham$;
revoke all on function public.vao_nha(text, text, uuid) from public, anon;
grant execute on function public.vao_nha(text, text, uuid) to authenticated;

-- Map chung không được nhận chỗ trong nhà ('nha-...'): chỉ vao_nha xếp chỗ đó (kiểm quyền, sức chứa).
create or replace function public.vao_map(p_phien text, p_khu text, p_map text)
returns integer
language plpgsql
security definer
set search_path = ''
as $ham$
declare u uuid := auth.uid();
begin
  if u is null then raise exception 'can dang nhap' using errcode = '28000'; end if;
  if p_phien is null or p_phien !~ '^[a-z0-9]{8,40}$' or p_khu is null or p_khu not in ('that', 'thu') or p_map is null or p_map !~ '^[a-z0-9-]{2,40}$' or p_map like 'nha-%' then
    raise exception 'map khong hop le' using errcode = '22023';
  end if;
  perform pg_advisory_xact_lock(hashtext('xom-cau:map:' || p_khu || ':' || p_map));
  delete from public.cho_ngoi where het_han < now();
  delete from public.cho_ngoi c where c.nguoi = u and c.phien = p_phien;
  delete from public.cho_ngoi c where c.nguoi = u and c.phien in (select phien from public.cho_ngoi where nguoi = u order by vao_luc desc offset 3);
  insert into public.cho_ngoi (nguoi, phien, khu, map, het_han) values (u, p_phien, p_khu, p_map, now() + interval '150 seconds');
  return (select count(*)::integer from public.cho_ngoi where khu = p_khu and map = p_map and het_han > now());
end;
$ham$;

-- Kênh người chơi: 'map:<khu>:<map>' như cũ; chỗ trong nhà ('nha-<uid>') vào được kênh 'nha:<khu>:<uid>'. Kênh máy chủ
-- 'mc:<khu>:nha-<uid>' vẫn kiểm qua dạng 'map:' (policy "nguoi co cho nhan tin may chu" giữ nguyên).
create or replace function public.co_cho_trong_kenh(p_kenh text)
returns boolean
language sql
stable
security definer
set search_path = ''
as $ham$
  select exists(
    select 1 from public.cho_ngoi c
    where c.nguoi = auth.uid() and c.het_han > now()
      and (p_kenh = 'map:' || c.khu || ':' || c.map or (c.map like 'nha-%' and p_kenh = 'nha:' || c.khu || ':' || substr(c.map, 5)))
  );
$ham$;

-- Mời bạn p_ban qua nhà mình: phải là bạn, mình đang ở trong nhà mình, bạn đang chơi; cùng một người tối đa một lần mỗi 30
-- giây. Trả 'da-moi', 'khong-phai-ban', 'chua-o-nha', 'vang', 'cham'. Người kia đã chặn mình: trả 'da-moi' nhưng không báo.
-- Tin 'kb' loai 'moi-nha' (chu: uid chủ, ten) tới mọi tab của bạn qua kênh máy chủ của chỗ bạn đang đứng.
create function public.moi_qua_nha(p_ban uuid)
returns text
language plpgsql
security definer
set search_path = ''
as $ham$
declare
  u uuid := auth.uid();
  t timestamptz;
begin
  if u is null then raise exception 'can dang nhap' using errcode = '28000'; end if;
  if not exists (select 1 from public.ban_be b where b.nguoi = u and b.ban = p_ban) then return 'khong-phai-ban'; end if;
  if not exists (select 1 from public.cho_ngoi c where c.nguoi = u and c.map = 'nha-' || u::text and c.het_han > now()) then return 'chua-o-nha'; end if;
  if not exists (select 1 from public.cho_ngoi c where c.nguoi = p_ban and c.het_han > now()) then return 'vang'; end if;
  delete from public.moi_nha l where l.chu = u and l.het_han < now();
  select l.het_han into t from public.moi_nha l where l.chu = u and l.khach = p_ban;
  if t is not null and t > now() + interval '570 seconds' then return 'cham'; end if;
  insert into public.moi_nha (chu, khach, het_han) values (u, p_ban, now() + interval '10 minutes')
    on conflict (chu, khach) do update set het_han = excluded.het_han;
  if not exists (select 1 from public.chan c where c.nguoi = p_ban and c.bi_chan = u) then
    perform public.bao_nguoi(p_ban, 'kb', jsonb_build_object('loai', 'moi-nha', 'chu', u, 'ten', coalesce((select h.ten from public.ho_so_cong_khai h where h.nguoi = u), 'Bạn câu')));
  end if;
  return 'da-moi';
end;
$ham$;
revoke all on function public.moi_qua_nha(uuid) from public, anon;
grant execute on function public.moi_qua_nha(uuid) to authenticated;

-- Chủ đổi quyền (hoặc xoá nhà): khách không còn được vào thì mất chỗ; giu_cho của họ trả false, game đưa họ ra Bến Ông Ba.
create function public.duoi_khach_nha()
returns trigger
language plpgsql
security definer
set search_path = ''
as $ham$
declare
  chu uuid := coalesce(new.uid, old.uid);
begin
  delete from public.cho_ngoi c
  where c.map = 'nha-' || chu::text and c.nguoi <> chu and (tg_op = 'DELETE' or not public.duoc_vao_nha(chu, c.nguoi));
  return null;
end;
$ham$;
create trigger duoi_khach_nha after update of quyen or delete on public.nha for each row execute function public.duoi_khach_nha();
