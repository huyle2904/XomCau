-- Loa toàn xóm (choi-chung/README.md, mục Loa toàn xóm): câu được cá Huyền Thoại trở lên thì loa phường mọi phòng mọi map của
-- cùng khu đều đọc. Game chèn một dòng vào loa_xom ngay sau khi vòng câu thật vừa xong (game/loa-xom.js gọi từ khiDuoc của
-- game/choi.js); trigger kiểm phiên đang có chỗ (khu, map, phòng lấy từ chỗ ngồi, client không chọn được), loài đúng map và đủ
-- bậc, cỡ trong khoảng của loài, giới hạn tốc độ của người và của cả khu, rồi realtime.send phát tin `loa` vào kênh máy chủ
-- toàn khu 'loa:<khu>' (mọi người đã đăng nhập được nhận, không có policy gửi nên client không tự phát được).
-- loai_ca thêm cột hiem (bậc hiếm, choi-chung/cong-cu/dong_bo_loai_ca.py ghi từ sinh-vat/du-lieu.json).

alter table public.loai_ca add column if not exists hiem text;

create table public.loa_xom (
  id bigint generated always as identity primary key,
  nguoi uuid not null default auth.uid() references auth.users (id) on delete cascade,
  phien text not null,
  khu text not null default '', -- trigger đặt theo chỗ ngồi của phiên
  map text not null default '',
  so integer not null default 0,
  ten text,
  loai text not null,
  cm integer,
  luc timestamptz not null default now()
);
create index loa_xom_nguoi on public.loa_xom (nguoi, luc desc);
create index loa_xom_khu on public.loa_xom (khu, luc desc);
alter table public.loa_xom enable row level security;
revoke all on table public.loa_xom from anon, authenticated;
grant insert (phien, ten, loai, cm) on table public.loa_xom to authenticated;
create policy "chi gui loa cua minh" on public.loa_xom for insert to authenticated
  with check (nguoi = (select auth.uid()));

-- Mỗi người tối đa 1 loa mỗi 60 giây và 10 loa mỗi giờ; cả khu tối đa 6 loa mỗi phút (trần sự kiện Realtime: mỗi loa tới mọi
-- người đang mở game của khu).
create or replace function public.kiem_loa_xom()
returns trigger
language plpgsql
security definer
set search_path = ''
as $ham$
declare
  c record;
  v_loai public.loai_ca;
  v_cuoi timestamptz;
  v_gio integer;
  v_khu integer;
begin
  new.nguoi := auth.uid();
  if new.nguoi is null then
    raise exception 'chua dang nhap' using errcode = '42501';
  end if;
  select x.khu, x.map, x.so into c from public.cho_ngoi x where x.nguoi = new.nguoi and x.phien = new.phien and x.het_han > now();
  if not found then
    raise exception 'khong co cho' using errcode = '42501';
  end if;
  new.khu := c.khu;
  new.map := c.map;
  new.so := c.so;
  new.luc := now();
  select * into v_loai from public.loai_ca l where l.id = new.loai;
  if v_loai.id is null or v_loai.map <> new.map or coalesce(v_loai.hiem, '') not in ('huyen-thoai', 'than-thoai')
    or new.cm is null or new.cm < v_loai.cm_min or new.cm > v_loai.cm_max then
    raise exception 'ca khong hop le' using errcode = '22023';
  end if;
  new.ten := public.sach_ten(coalesce((select h.ten from public.ho_so_cong_khai h where h.nguoi = new.nguoi), new.ten));
  select max(t.luc), count(*) into v_cuoi, v_gio
    from public.loa_xom t where t.nguoi = new.nguoi and t.luc > now() - interval '1 hour';
  if v_cuoi > now() - interval '60 seconds' or v_gio >= 10 then
    raise exception 'loa qua nhanh' using errcode = '54000';
  end if;
  select count(*) into v_khu from public.loa_xom t where t.khu = new.khu and t.luc > now() - interval '60 seconds';
  if v_khu >= 6 then
    raise exception 'loa qua dong' using errcode = '54000';
  end if;
  return new;
end;
$ham$;
create trigger kiem_loa_xom before insert on public.loa_xom
  for each row execute function public.kiem_loa_xom();

create or replace function public.phat_loa_xom()
returns trigger
language plpgsql
security definer
set search_path = ''
as $ham$
begin
  perform realtime.send(
    jsonb_build_object('i', new.phien, 'ten', new.ten, 'loai', new.loai, 'cm', new.cm, 'map', new.map, 'so', new.so),
    'loa', 'loa:' || new.khu, true);
  return null;
end;
$ham$;
create trigger phat_loa_xom after insert on public.loa_xom
  for each row execute function public.phat_loa_xom();

-- Kênh máy chủ toàn khu 'loa:<khu>': ai đã đăng nhập (ẩn danh) cũng nhận được; không có policy gửi nên client không gửi được.
create policy "nguoi dang nhap nghe loa xom"
on realtime.messages
for select
to authenticated
using (
  realtime.messages.extension = 'broadcast'
  and (select realtime.topic()) like 'loa:%'
);

-- Dọn loa cũ hơn 7 ngày (chỉ dùng để đếm giới hạn tốc độ), mỗi ngày 03:37 giờ Việt Nam.
select cron.schedule('xom-cau-don-loa-xom', '37 20 * * *', $ham$
  delete from public.loa_xom where luc < now() - interval '7 days';
$ham$);
