-- Bạn bè, chặn, báo cáo và chat qua máy chủ (choi-chung/README.md, mục Bạn bè, mục An toàn).
--
-- Danh tính là người dùng ẩn danh của Supabase Auth (auth.uid()); người trong phòng chỉ biết nhau qua phiên (khoá presence),
-- nên mọi việc với người khác (kết bạn, chặn, báo cáo) gửi phiên lên, máy chủ tra người dùng qua bảng cho_ngoi (chỉ người đang
-- ngồi cùng phòng), không lộ id người lạ cho client.
--
-- ho_so_cong_khai: tên, bộ đồ, cấp của mỗi người để hiện trong danh sách bạn (người đó tự ghi bằng dat_ho_so).
-- loi_ket_ban, ban_be: lời mời (bên kia đồng ý mới thành bạn, hai dòng mỗi cặp bạn); chan: người mình đã chặn.
-- tin_chat: mọi câu chat đi qua bảng này: trigger kiểm chỗ ngồi, giới hạn tốc độ, rồi realtime.send phát vào kênh máy chủ
-- 'mc:<khu>:<map>:<so>' của phòng (client chỉ được nhận ở kênh này, không gửi được), nên người gửi là thật và không xả được.
-- bao_cao: chỉ ghi (RLS không có quyền đọc); trigger tìm người bị báo từ phiên và chụp 10 câu chat gần nhất của phòng.
-- Mọi bảng ghi qua hàm hoặc trigger security definer; client chỉ đọc dòng của mình (bạn, lời mời, chặn).

-- ---------- tiện ích ----------
create or replace function public.sach_ten(p text)
returns text
language sql
immutable
set search_path = ''
as $ham$
  select coalesce(nullif(left(btrim(regexp_replace(coalesce(p, ''), '[[:cntrl:]<>]', '', 'g')), 24), ''), 'Bạn câu');
$ham$;

-- Người dùng đang ngồi ở phiên p_phien, chỉ khi người gọi cũng đang ngồi cùng phòng đó (không tra được người ở phòng khác).
create or replace function public.nguoi_cung_phong(p_phien text)
returns uuid
language sql
stable
security definer
set search_path = ''
as $ham$
  select c.nguoi
  from public.cho_ngoi c
  where c.phien = p_phien and c.het_han > now() and c.nguoi <> auth.uid()
    and exists (
      select 1 from public.cho_ngoi m
      where m.nguoi = auth.uid() and m.het_han > now() and m.khu = c.khu and m.map = c.map and m.so = c.so
    )
  limit 1;
$ham$;

-- Báo cho một người (mọi tab đang ngồi) qua kênh máy chủ của phòng họ: tin `su` kèm `toi` = phiên của tab đó.
create or replace function public.bao_nguoi(p_nguoi uuid, p_su text, p_them jsonb)
returns void
language plpgsql
security definer
set search_path = ''
as $ham$
declare
  c record;
begin
  for c in select x.phien, x.khu, x.map, x.so from public.cho_ngoi x where x.nguoi = p_nguoi and x.het_han > now() loop
    perform realtime.send(jsonb_build_object('toi', c.phien) || coalesce(p_them, '{}'::jsonb), p_su, 'mc:' || c.khu || ':' || c.map || ':' || c.so, true);
  end loop;
end;
$ham$;

revoke all on function public.nguoi_cung_phong(text) from public, anon, authenticated;
revoke all on function public.bao_nguoi(uuid, text, jsonb) from public, anon, authenticated;

-- ---------- hồ sơ công khai ----------
create table public.ho_so_cong_khai (
  nguoi uuid primary key default auth.uid() references auth.users (id) on delete cascade,
  ten text not null,
  tp jsonb not null default '{}'::jsonb,
  cap integer not null default 1,
  luc timestamptz not null default now()
);
alter table public.ho_so_cong_khai enable row level security;
revoke all on table public.ho_so_cong_khai from anon, authenticated;

create or replace function public.dat_ho_so(p_ten text, p_tp jsonb, p_cap integer)
returns void
language plpgsql
security definer
set search_path = ''
as $ham$
declare
  v uuid := auth.uid();
begin
  if v is null then
    raise exception 'chua dang nhap' using errcode = '42501';
  end if;
  if p_tp is null or jsonb_typeof(p_tp) <> 'object' or octet_length(p_tp::text) > 600 then
    p_tp := '{}'::jsonb;
  end if;
  insert into public.ho_so_cong_khai (nguoi, ten, tp, cap, luc)
  values (v, public.sach_ten(p_ten), p_tp, greatest(1, least(999, coalesce(p_cap, 1))), now())
  on conflict (nguoi) do update set ten = excluded.ten, tp = excluded.tp, cap = excluded.cap, luc = excluded.luc;
end;
$ham$;

-- ---------- bạn bè ----------
create table public.loi_ket_ban (
  tu uuid not null references auth.users (id) on delete cascade,
  toi uuid not null references auth.users (id) on delete cascade,
  luc timestamptz not null default now(),
  tu_choi_luc timestamptz, -- bên kia từ chối: giữ 1 ngày để không gửi lại dồn
  primary key (tu, toi),
  check (tu <> toi)
);
create index loi_ket_ban_toi on public.loi_ket_ban (toi);
alter table public.loi_ket_ban enable row level security;
revoke all on table public.loi_ket_ban from anon, authenticated;
grant select on table public.loi_ket_ban to authenticated;
create policy "doc loi moi cua minh" on public.loi_ket_ban for select to authenticated
  using (tu = (select auth.uid()) or toi = (select auth.uid()));

create table public.ban_be (
  nguoi uuid not null references auth.users (id) on delete cascade,
  ban uuid not null references auth.users (id) on delete cascade,
  luc timestamptz not null default now(),
  primary key (nguoi, ban),
  check (nguoi <> ban)
);
alter table public.ban_be enable row level security;
revoke all on table public.ban_be from anon, authenticated;
grant select on table public.ban_be to authenticated;
create policy "doc ban cua minh" on public.ban_be for select to authenticated using (nguoi = (select auth.uid()));

create table public.chan (
  nguoi uuid not null references auth.users (id) on delete cascade,
  bi_chan uuid not null references auth.users (id) on delete cascade,
  ten text not null,
  luc timestamptz not null default now(),
  primary key (nguoi, bi_chan),
  check (nguoi <> bi_chan)
);
alter table public.chan enable row level security;
revoke all on table public.chan from anon, authenticated;
grant select on table public.chan to authenticated;
create policy "doc danh sach chan cua minh" on public.chan for select to authenticated using (nguoi = (select auth.uid()));

-- a và b thành bạn (hai dòng), xoá lời mời hai chiều, báo cho b
create or replace function public.thanh_ban(a uuid, b uuid)
returns void
language plpgsql
security definer
set search_path = ''
as $ham$
begin
  insert into public.ban_be (nguoi, ban) values (a, b), (b, a) on conflict do nothing;
  delete from public.loi_ket_ban l where (l.tu = a and l.toi = b) or (l.tu = b and l.toi = a);
  perform public.bao_nguoi(b, 'kb', jsonb_build_object('loai', 'ban'));
end;
$ham$;
revoke all on function public.thanh_ban(uuid, uuid) from public, anon, authenticated;

-- Gửi lời mời kết bạn tới người cùng phòng (theo phiên). Trả: 'da-gui', 'thanh-ban' (người kia đã mời mình trước),
-- 'da-la-ban', 'dang-chan' (mình đang chặn người đó), 'qua-nhieu-ban', 'qua-nhieu-loi-moi', 'khong-thay'.
-- Người kia đã chặn mình hoặc vừa từ chối: trả 'da-gui' nhưng không tạo lời mời (người bị chặn không được biết).
create or replace function public.gui_ket_ban(p_phien text)
returns text
language plpgsql
security definer
set search_path = ''
as $ham$
declare
  v uuid := auth.uid();
  b uuid;
begin
  if v is null then
    raise exception 'chua dang nhap' using errcode = '42501';
  end if;
  b := public.nguoi_cung_phong(p_phien);
  if b is null then
    return 'khong-thay';
  end if;
  if exists (select 1 from public.ban_be x where x.nguoi = v and x.ban = b) then
    return 'da-la-ban';
  end if;
  if exists (select 1 from public.chan x where x.nguoi = v and x.bi_chan = b) then
    return 'dang-chan';
  end if;
  if exists (select 1 from public.chan x where x.nguoi = b and x.bi_chan = v) then
    return 'da-gui';
  end if;
  if exists (select 1 from public.loi_ket_ban l where l.tu = b and l.toi = v and l.tu_choi_luc is null) then
    if (select count(*) from public.ban_be x where x.nguoi = v) >= 100 or (select count(*) from public.ban_be x where x.nguoi = b) >= 100 then
      return 'qua-nhieu-ban';
    end if;
    perform public.thanh_ban(v, b);
    return 'thanh-ban';
  end if;
  if exists (select 1 from public.loi_ket_ban l where l.tu = v and l.toi = b) then
    return 'da-gui';
  end if;
  if (select count(*) from public.ban_be x where x.nguoi = v) >= 100 then
    return 'qua-nhieu-ban';
  end if;
  if (select count(*) from public.loi_ket_ban l where l.tu = v and l.tu_choi_luc is null) >= 20 then
    return 'qua-nhieu-loi-moi';
  end if;
  insert into public.loi_ket_ban (tu, toi) values (v, b);
  perform public.bao_nguoi(b, 'kb', jsonb_build_object('loai', 'moi'));
  return 'da-gui';
end;
$ham$;

-- Trả lời lời mời của người p_ma: 'thanh-ban', 'tu-choi', 'het' (không còn lời mời), 'qua-nhieu-ban'.
create or replace function public.tra_loi_ket_ban(p_ma uuid, p_dong_y boolean)
returns text
language plpgsql
security definer
set search_path = ''
as $ham$
declare
  v uuid := auth.uid();
begin
  if v is null then
    raise exception 'chua dang nhap' using errcode = '42501';
  end if;
  if not exists (select 1 from public.loi_ket_ban l where l.tu = p_ma and l.toi = v and l.tu_choi_luc is null) then
    return 'het';
  end if;
  if not p_dong_y then
    update public.loi_ket_ban l set tu_choi_luc = now() where l.tu = p_ma and l.toi = v;
    return 'tu-choi';
  end if;
  if (select count(*) from public.ban_be x where x.nguoi = v) >= 100 or (select count(*) from public.ban_be x where x.nguoi = p_ma) >= 100 then
    return 'qua-nhieu-ban';
  end if;
  perform public.thanh_ban(v, p_ma);
  return 'thanh-ban';
end;
$ham$;

create or replace function public.huy_ban(p_ma uuid)
returns void
language sql
security definer
set search_path = ''
as $ham$
  delete from public.ban_be x where (x.nguoi = auth.uid() and x.ban = p_ma) or (x.nguoi = p_ma and x.ban = auth.uid());
$ham$;

-- Bạn của mình: đang chơi (có chỗ còn hạn ở khu p_khu) thì kèm map, số phòng, phiên (để biết bạn nào đang cùng phòng).
create or replace function public.ds_ban(p_khu text)
returns table (ma uuid, ten text, tp jsonb, cap integer, dang_choi boolean, map text, so integer, phien text, luc timestamptz)
language sql
stable
security definer
set search_path = ''
as $ham$
  select b.ban, coalesce(h.ten, 'Bạn câu'), coalesce(h.tp, '{}'::jsonb), coalesce(h.cap, 1),
    c.phien is not null, c.map, c.so, c.phien, coalesce(h.luc, b.luc)
  from public.ban_be b
  left join public.ho_so_cong_khai h on h.nguoi = b.ban
  left join lateral (
    select x.phien, x.map, x.so from public.cho_ngoi x
    where x.nguoi = b.ban and x.khu = p_khu and x.het_han > now()
    order by x.vao_luc desc limit 1
  ) c on true
  where b.nguoi = auth.uid()
  order by (c.phien is not null) desc, coalesce(h.luc, b.luc) desc;
$ham$;

-- Lời mời còn chờ: den = true là người khác mời mình, false là mình mời đang chờ người kia.
create or replace function public.ds_loi_moi()
returns table (ma uuid, ten text, tp jsonb, cap integer, luc timestamptz, den boolean)
language sql
stable
security definer
set search_path = ''
as $ham$
  select case when l.toi = auth.uid() then l.tu else l.toi end,
    coalesce(h.ten, 'Bạn câu'), coalesce(h.tp, '{}'::jsonb), coalesce(h.cap, 1), l.luc, l.toi = auth.uid()
  from public.loi_ket_ban l
  left join public.ho_so_cong_khai h on h.nguoi = case when l.toi = auth.uid() then l.tu else l.toi end
  where (l.toi = auth.uid() or l.tu = auth.uid()) and l.tu_choi_luc is null
  order by l.luc desc
  limit 50;
$ham$;

-- Quan hệ của mình với những người đang cùng phòng (theo phiên, tối đa 50): bạn, đang chặn, họ mời mình, mình mời họ.
create or replace function public.quan_he(p_phien text[])
returns table (phien text, ban boolean, chan boolean, moi_den boolean, moi_di boolean)
language sql
stable
security definer
set search_path = ''
as $ham$
  with ho as (
    select c.phien, c.nguoi
    from public.cho_ngoi c
    where c.phien = any (p_phien[1:50]) and c.het_han > now() and c.nguoi <> auth.uid()
      and exists (
        select 1 from public.cho_ngoi m
        where m.nguoi = auth.uid() and m.het_han > now() and m.khu = c.khu and m.map = c.map and m.so = c.so
      )
  )
  select ho.phien,
    exists (select 1 from public.ban_be b where b.nguoi = auth.uid() and b.ban = ho.nguoi),
    exists (select 1 from public.chan x where x.nguoi = auth.uid() and x.bi_chan = ho.nguoi),
    exists (select 1 from public.loi_ket_ban l where l.tu = ho.nguoi and l.toi = auth.uid() and l.tu_choi_luc is null),
    exists (select 1 from public.loi_ket_ban l where l.tu = auth.uid() and l.toi = ho.nguoi)
  from ho;
$ham$;

-- ---------- chặn ----------
-- Chặn người cùng phòng (hoặc người vừa chat bằng phiên đó); bỏ luôn tình bạn và lời mời hai chiều. Tối đa 200 người.
create or replace function public.chan_nguoi(p_phien text, p_ten text)
returns boolean
language plpgsql
security definer
set search_path = ''
as $ham$
declare
  v uuid := auth.uid();
  b uuid;
begin
  if v is null then
    raise exception 'chua dang nhap' using errcode = '42501';
  end if;
  b := public.nguoi_cung_phong(p_phien);
  if b is null then
    select t.nguoi into b from public.tin_chat t where t.phien = p_phien and t.nguoi <> v order by t.id desc limit 1;
  end if;
  if b is null then
    return false;
  end if;
  if not exists (select 1 from public.chan x where x.nguoi = v and x.bi_chan = b)
    and (select count(*) from public.chan x where x.nguoi = v) >= 200 then
    raise exception 'chan qua nhieu' using errcode = '54000';
  end if;
  insert into public.chan (nguoi, bi_chan, ten)
  values (v, b, public.sach_ten(coalesce((select h.ten from public.ho_so_cong_khai h where h.nguoi = b), p_ten)))
  on conflict (nguoi, bi_chan) do update set luc = now();
  delete from public.ban_be x where (x.nguoi = v and x.ban = b) or (x.nguoi = b and x.ban = v);
  delete from public.loi_ket_ban l where (l.tu = v and l.toi = b) or (l.tu = b and l.toi = v);
  return true;
end;
$ham$;

create or replace function public.bo_chan(p_ma uuid)
returns void
language sql
security definer
set search_path = ''
as $ham$
  delete from public.chan x where x.nguoi = auth.uid() and x.bi_chan = p_ma;
$ham$;

create or replace function public.ds_chan()
returns table (ma uuid, ten text, luc timestamptz)
language sql
stable
security definer
set search_path = ''
as $ham$
  select x.bi_chan, x.ten, x.luc from public.chan x where x.nguoi = auth.uid() order by x.luc desc;
$ham$;

-- ---------- chat qua máy chủ ----------
create table public.tin_chat (
  id bigint generated always as identity primary key,
  nguoi uuid not null default auth.uid() references auth.users (id) on delete cascade,
  phien text not null,
  kenh text not null default '', -- '<khu>:<map>:<so>', trigger đặt theo chỗ ngồi của phiên
  ten text,
  t text not null,
  luc timestamptz not null default now()
);
create index tin_chat_nguoi on public.tin_chat (nguoi, luc desc);
create index tin_chat_kenh on public.tin_chat (kenh, id desc);
create index tin_chat_phien on public.tin_chat (phien, id desc);
alter table public.tin_chat enable row level security;
revoke all on table public.tin_chat from anon, authenticated;
grant insert (phien, ten, t) on table public.tin_chat to authenticated;
create policy "chi gui chat cua minh" on public.tin_chat for insert to authenticated
  with check (nguoi = (select auth.uid()));

-- Giới hạn ở máy chủ: một câu 1 tới 80 ký tự, cách câu trước ít nhất 1,5 giây, tối đa 4 câu mỗi 10 giây và 20 câu mỗi phút,
-- không lặp đúng câu trong 30 giây; phiên phải đang có chỗ (kênh lấy từ chỗ ngồi, client không chọn được phòng).
create or replace function public.kiem_tin_chat()
returns trigger
language plpgsql
security definer
set search_path = ''
as $ham$
declare
  c record;
  v_cuoi timestamptz;
  v_10 integer;
  v_60 integer;
begin
  new.nguoi := auth.uid();
  if new.nguoi is null then
    raise exception 'chua dang nhap' using errcode = '42501';
  end if;
  select x.khu, x.map, x.so into c from public.cho_ngoi x where x.nguoi = new.nguoi and x.phien = new.phien and x.het_han > now();
  if not found then
    raise exception 'khong co cho' using errcode = '42501';
  end if;
  new.kenh := c.khu || ':' || c.map || ':' || c.so;
  new.luc := now();
  new.t := btrim(regexp_replace(coalesce(new.t, ''), '[[:cntrl:]]', ' ', 'g'));
  if char_length(new.t) < 1 or char_length(new.t) > 80 then
    raise exception 'chat khong hop le' using errcode = '22023';
  end if;
  new.ten := public.sach_ten(coalesce((select h.ten from public.ho_so_cong_khai h where h.nguoi = new.nguoi), new.ten));
  select max(t.luc), count(*) filter (where t.luc > now() - interval '10 seconds'), count(*)
    into v_cuoi, v_10, v_60
    from public.tin_chat t where t.nguoi = new.nguoi and t.luc > now() - interval '60 seconds';
  if v_cuoi > now() - interval '1500 milliseconds' or v_10 >= 4 or v_60 >= 20 then
    raise exception 'chat qua nhanh' using errcode = '54000';
  end if;
  if exists (select 1 from public.tin_chat t where t.nguoi = new.nguoi and t.t = new.t and t.luc > now() - interval '30 seconds') then
    raise exception 'chat trung' using errcode = '54000';
  end if;
  return new;
end;
$ham$;
create trigger kiem_tin_chat before insert on public.tin_chat
  for each row execute function public.kiem_tin_chat();

create or replace function public.phat_tin_chat()
returns trigger
language plpgsql
security definer
set search_path = ''
as $ham$
begin
  perform realtime.send(jsonb_build_object('i', new.phien, 't', new.t), 'chat', 'mc:' || new.kenh, true);
  return null;
end;
$ham$;
create trigger phat_tin_chat after insert on public.tin_chat
  for each row execute function public.phat_tin_chat();

-- Kênh máy chủ 'mc:<khu>:<map>:<so>': người có chỗ trong phòng được nhận; không có policy gửi nên client không gửi được
-- (policy gửi của kênh phòng chỉ khớp tên 'phong:...').
create policy "nguoi co cho nhan tin may chu"
on realtime.messages
for select
to authenticated
using (
  realtime.messages.extension = 'broadcast'
  and (select realtime.topic()) like 'mc:%'
  and (select public.co_cho_trong_kenh('phong:' || substr((select realtime.topic()), 4)))
);

-- ---------- báo cáo ----------
create table public.bao_cao (
  id bigint generated always as identity primary key,
  nguoi_bao uuid not null default auth.uid() references auth.users (id) on delete cascade,
  phien text not null, -- phiên người bị báo (client gửi)
  bi_bao uuid references auth.users (id) on delete set null, -- trigger tra từ phiên
  ten_bi_bao text,
  ly_do text not null check (ly_do ~ '^[a-z-]{2,24}$'),
  ghi_chu text check (char_length(ghi_chu) <= 200),
  kenh text,
  tin jsonb not null default '[]'::jsonb, -- 10 câu chat gần nhất của phòng (15 phút), đánh dấu câu của người bị báo
  trang_thai text not null default 'moi',
  luc timestamptz not null default now()
);
create index bao_cao_nguoi_bao on public.bao_cao (nguoi_bao, luc desc);
create index bao_cao_bi_bao on public.bao_cao (bi_bao, luc desc);
alter table public.bao_cao enable row level security;
revoke all on table public.bao_cao from anon, authenticated;
grant insert (phien, ly_do, ghi_chu, ten_bi_bao) on table public.bao_cao to authenticated;
-- chỉ ghi: không có policy đọc, sửa, xoá cho người chơi (người kiểm duyệt đọc bằng quyền quản trị)
create policy "chi gui bao cao cua minh" on public.bao_cao for insert to authenticated
  with check (nguoi_bao = (select auth.uid()));

-- Mỗi người tối đa 5 báo cáo mỗi giờ, một người bị báo một lần mỗi 10 phút.
create or replace function public.kiem_bao_cao()
returns trigger
language plpgsql
security definer
set search_path = ''
as $ham$
declare
  v uuid := auth.uid();
  c record;
begin
  if v is null then
    raise exception 'chua dang nhap' using errcode = '42501';
  end if;
  new.nguoi_bao := v;
  new.luc := now();
  new.trang_thai := 'moi';
  new.ghi_chu := nullif(left(btrim(regexp_replace(coalesce(new.ghi_chu, ''), '[[:cntrl:]]', ' ', 'g')), 200), '');
  select x.nguoi, x.khu, x.map, x.so into c from public.cho_ngoi x where x.phien = new.phien and x.nguoi <> v order by x.het_han desc limit 1;
  if found then
    new.bi_bao := c.nguoi;
    new.kenh := c.khu || ':' || c.map || ':' || c.so;
  else
    select t.nguoi, t.kenh into new.bi_bao, new.kenh from public.tin_chat t where t.phien = new.phien and t.nguoi <> v order by t.id desc limit 1;
  end if;
  if new.bi_bao is null then
    raise exception 'khong thay nguoi' using errcode = '22023';
  end if;
  if (select count(*) from public.bao_cao b where b.nguoi_bao = v and b.luc > now() - interval '1 hour') >= 5 then
    raise exception 'bao cao qua nhieu' using errcode = '54000';
  end if;
  if exists (select 1 from public.bao_cao b where b.nguoi_bao = v and b.bi_bao = new.bi_bao and b.luc > now() - interval '10 minutes') then
    raise exception 'da bao cao' using errcode = '54000';
  end if;
  new.ten_bi_bao := public.sach_ten(coalesce((select h.ten from public.ho_so_cong_khai h where h.nguoi = new.bi_bao), new.ten_bi_bao));
  new.tin := coalesce((
    select jsonb_agg(jsonb_build_object('ten', g.ten, 't', g.t, 'luc', g.luc, 'bi_bao', g.nguoi = new.bi_bao) order by g.id)
    from (
      select t.id, t.ten, t.t, t.luc, t.nguoi from public.tin_chat t
      where t.kenh = new.kenh and t.luc > now() - interval '15 minutes'
      order by t.id desc limit 10
    ) g
  ), '[]'::jsonb);
  return new;
end;
$ham$;
create trigger kiem_bao_cao before insert on public.bao_cao
  for each row execute function public.kiem_bao_cao();

-- ---------- quyền gọi hàm ----------
revoke all on function public.dat_ho_so(text, jsonb, integer) from public, anon;
revoke all on function public.gui_ket_ban(text) from public, anon;
revoke all on function public.tra_loi_ket_ban(uuid, boolean) from public, anon;
revoke all on function public.huy_ban(uuid) from public, anon;
revoke all on function public.ds_ban(text) from public, anon;
revoke all on function public.ds_loi_moi() from public, anon;
revoke all on function public.quan_he(text[]) from public, anon;
revoke all on function public.chan_nguoi(text, text) from public, anon;
revoke all on function public.bo_chan(uuid) from public, anon;
revoke all on function public.ds_chan() from public, anon;
grant execute on function public.dat_ho_so(text, jsonb, integer) to authenticated;
grant execute on function public.gui_ket_ban(text) to authenticated;
grant execute on function public.tra_loi_ket_ban(uuid, boolean) to authenticated;
grant execute on function public.huy_ban(uuid) to authenticated;
grant execute on function public.ds_ban(text) to authenticated;
grant execute on function public.ds_loi_moi() to authenticated;
grant execute on function public.quan_he(text[]) to authenticated;
grant execute on function public.chan_nguoi(text, text) to authenticated;
grant execute on function public.bo_chan(uuid) to authenticated;
grant execute on function public.ds_chan() to authenticated;

-- Dọn mỗi ngày 03:27 giờ Việt Nam (20:27 UTC): chat quá 30 ngày (câu nằm trong báo cáo đã được chụp vào bao_cao.tin),
-- lời mời bị từ chối quá 1 ngày, lời mời chờ quá 30 ngày.
select cron.schedule('xom-cau-don-chat-loi-moi', '27 20 * * *', $ham$
  delete from public.tin_chat where luc < now() - interval '30 days';
  delete from public.loi_ket_ban where tu_choi_luc < now() - interval '1 day' or luc < now() - interval '30 days';
$ham$);
