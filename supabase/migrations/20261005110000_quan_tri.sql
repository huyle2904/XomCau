-- Trang quản trị (quan-tri/README.md): quyền admin, khoá tài khoản, đổi tên, xoá tin, quà, loa admin, công tắc sự kiện, xem lỗi.
-- Mọi RPC qt_* security definer, gọi rieng.kiem_qt() đầu tiên (lỗi 'khong-co-quyen'), ghi rieng.nhat_ky_quan_tri khi đổi dữ liệu.
create table rieng.quan_tri (
  uid uuid primary key references auth.users(id) on delete cascade,
  ghi_chu text,
  luc timestamptz not null default now()
);
create table rieng.khoa (
  uid uuid primary key references auth.users(id) on delete cascade,
  ly_do text,
  den_luc timestamptz, -- null: tới khi mở
  boi uuid,
  luc timestamptz not null default now()
);
create table rieng.nhat_ky_quan_tri (
  id bigint generated always as identity primary key,
  ai uuid,
  viec text not null,
  chi_tiet jsonb,
  luc timestamptz not null default now()
);
create table rieng.qua_tang (
  id bigint generated always as identity primary key,
  uid uuid references auth.users(id) on delete cascade, -- null: mọi người
  noi_dung jsonb not null,
  loi_nhan text,
  het_han timestamptz,
  boi uuid,
  luc timestamptz not null default now()
);
create table rieng.qua_da_nhan (
  qua bigint not null references rieng.qua_tang(id) on delete cascade,
  uid uuid not null references auth.users(id) on delete cascade,
  luc timestamptz not null default now(),
  primary key (qua, uid)
);
revoke all on all tables in schema rieng from public, anon, authenticated;

-- Công tắc game đọc lúc vào và mỗi 5 phút (game/qua-tang.js): nuoc_xoay { map, tu, den }, nhan_xu_ban { he_so, den }, bao_tri { tin, den }
create table public.cau_hinh (
  khoa text primary key check (khoa in ('nuoc_xoay', 'nhan_xu_ban', 'bao_tri')),
  gia_tri jsonb not null,
  boi uuid,
  luc timestamptz not null default now()
);
alter table public.cau_hinh enable row level security;
revoke all on table public.cau_hinh from public, anon, authenticated;
grant select on table public.cau_hinh to anon, authenticated;
create policy "ai cung doc cau hinh" on public.cau_hinh for select to anon, authenticated using (true);

create function public.la_quan_tri() returns boolean language sql stable security definer set search_path = '' as $ham$
  select exists (select 1 from rieng.quan_tri q where q.uid = auth.uid());
$ham$;
revoke all on function public.la_quan_tri() from public;
grant execute on function public.la_quan_tri() to anon, authenticated;

create function rieng.kiem_qt() returns void language plpgsql stable security definer set search_path = '' as $ham$
begin
  if not exists (select 1 from rieng.quan_tri q where q.uid = auth.uid()) then
    raise exception 'khong-co-quyen' using errcode = '42501';
  end if;
end;
$ham$;
create function rieng.ghi_nk(p_viec text, p_chi_tiet jsonb) returns void language sql security definer set search_path = '' as $ham$
  insert into rieng.nhat_ky_quan_tri (ai, viec, chi_tiet) values (auth.uid(), p_viec, p_chi_tiet);
$ham$;
create function rieng.bi_khoa(p_uid uuid) returns boolean language sql stable security definer set search_path = '' as $ham$
  select exists (select 1 from rieng.khoa k where k.uid = p_uid and (k.den_luc is null or k.den_luc > now()));
$ham$;
revoke all on all functions in schema rieng from public, anon, authenticated;

-- ---------- khoá: đăng nhập, làm mới trả bi-khoa; chat, loa bị từ chối ----------
create or replace function public.tai_khoan_xu_ly(p_viec text, p_nguoi uuid, p_ten text, p_mat_khau text, p_bam text, p_ip text)
returns jsonb language plpgsql security definer set search_path = '' as $ham$
declare
  u uuid;
  ten text;
  bam text;
  sid uuid;
  k text;
  n integer;
  tran integer;
  dung boolean;
  kh record;
begin
  if p_viec not in ('dang-ky','dang-nhap','lam-moi','dang-xuat') or p_ip !~ '^[a-f0-9]{64}$' then
    return jsonb_build_object('loi','khong-hop-le');
  end if;
  -- Khoá IP do gateway gửi, không nhận IP từ thân yêu cầu của trình duyệt.
  for k in select unnest(array[
    (case when p_viec in ('lam-moi','dang-xuat') then 'ipr:' else 'ip:' end) || p_ip,
    'ten:' || encode(extensions.digest(coalesce(p_ten,''), 'sha256'),'hex')
  ]) loop
    if p_viec in ('lam-moi','dang-xuat') and k like 'ten:%' then continue; end if;
    tran := case when p_viec in ('lam-moi','dang-xuat') then 200 when k like 'ip:%' then 30 else 10 end;
    insert into rieng.nhip_dang_nhap values (k, now(), 1)
    on conflict (khoa) do update set
      dem = case when rieng.nhip_dang_nhap.bat_dau < now() - interval '15 minutes' then 1 else rieng.nhip_dang_nhap.dem + 1 end,
      bat_dau = case when rieng.nhip_dang_nhap.bat_dau < now() - interval '15 minutes' then now() else rieng.nhip_dang_nhap.bat_dau end
    returning dem into n;
    if n > tran then return jsonb_build_object('loi','qua-nhanh'); end if;
  end loop;
  if p_bam is null or p_bam !~ '^[a-f0-9]{64}$' then return jsonb_build_object('loi','khong-hop-le'); end if;
  if p_viec in ('dang-ky','dang-nhap') then
    if p_ten is null or p_ten !~ '^[a-z0-9_]{3,24}$' or p_mat_khau is null or char_length(p_mat_khau) < 8 or octet_length(p_mat_khau) > 72 then
      return jsonb_build_object('loi',case when p_viec='dang-nhap' then 'dang-nhap-sai' else 'khong-hop-le' end);
    end if;
    if p_viec = 'dang-ky' then
      if p_nguoi is null or not exists(select 1 from auth.users where id=p_nguoi) then return jsonb_build_object('loi','can-phien-khach'); end if;
      begin
        insert into rieng.tai_khoan values (p_nguoi,p_ten,extensions.crypt(p_mat_khau,extensions.gen_salt('bf',12)),now());
      exception when unique_violation then return jsonb_build_object('loi','khong-dang-ky-duoc'); end;
      -- Cùng UID: mọi bản lưu, bạn bè, chặn giữ nguyên; cron không xoá tài khoản đã đăng ký.
      update auth.users set is_anonymous=false, raw_app_meta_data=coalesce(raw_app_meta_data,'{}') || jsonb_build_object('ten_dang_nhap',p_ten) where id=p_nguoi;
      u := p_nguoi; ten := p_ten;
    else
      select t.nguoi,t.ten,t.mat_khau into u,ten,bam from rieng.tai_khoan t where t.ten=p_ten;
      if bam is null then select bam_gia into bam from rieng.cau_hinh_auth where ma; end if;
      dung := extensions.crypt(p_mat_khau,bam)=bam;
      if u is null or not dung then return jsonb_build_object('loi','dang-nhap-sai'); end if;
    end if;
  else
    select s.nguoi,t.ten,s.ma into u,ten,sid from rieng.phien_tai_khoan s join rieng.tai_khoan t on t.nguoi=s.nguoi
      where s.bam=p_bam and s.het_han>now();
    if u is null then return jsonb_build_object('loi','phien-het-han'); end if;
    if p_viec='dang-xuat' then delete from rieng.phien_tai_khoan where ma=sid; return jsonb_build_object('ok',true); end if;
  end if;
  -- Khoá chỉ báo sau khi đúng mật khẩu/phiên: không lộ tên bị khoá cho người đoán.
  select x.ly_do, x.den_luc into kh from rieng.khoa x where x.uid = u and (x.den_luc is null or x.den_luc > now());
  if found then return jsonb_build_object('loi','bi-khoa','ly_do',kh.ly_do,'den_luc',kh.den_luc); end if;
  if sid is null then insert into rieng.phien_tai_khoan(nguoi,bam) values(u,p_bam) returning ma into sid; end if;
  return jsonb_build_object('nguoi',u,'ten',ten,'phien',sid);
end;
$ham$;
revoke all on function public.tai_khoan_xu_ly(text,uuid,text,text,text,text) from public,anon,authenticated;
grant execute on function public.tai_khoan_xu_ly(text,uuid,text,text,text,text) to service_role;

create or replace function public.kiem_tin_chat()
returns trigger language plpgsql security definer set search_path = '' as $ham$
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
  if rieng.bi_khoa(new.nguoi) then
    raise exception 'bi khoa' using errcode = '42501';
  end if;
  select x.khu, x.map into c from public.cho_ngoi x where x.nguoi = new.nguoi and x.phien = new.phien and x.het_han > now();
  if not found then
    raise exception 'khong co cho' using errcode = '42501';
  end if;
  new.kenh := c.khu || ':' || c.map;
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

-- ---------- loa: cờ qt cho loa toàn server của admin (client không có quyền ghi cột qt, tin) ----------
alter table public.loa_xom add column qt boolean not null default false, add column tin text;
create or replace function public.kiem_loa_xom()
returns trigger language plpgsql security definer set search_path = '' as $ham$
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
  new.luc := now();
  if new.qt then
    if not public.la_quan_tri() then raise exception 'khong-co-quyen' using errcode = '42501'; end if;
    return new; -- loa admin: không giới hạn nhịp, không cần chỗ ngồi
  end if;
  if rieng.bi_khoa(new.nguoi) then
    raise exception 'bi khoa' using errcode = '42501';
  end if;
  select x.khu, x.map into c from public.cho_ngoi x where x.nguoi = new.nguoi and x.phien = new.phien and x.het_han > now();
  if not found then
    raise exception 'khong co cho' using errcode = '42501';
  end if;
  new.khu := c.khu;
  new.map := c.map;
  select * into v_loai from public.loai_ca l where l.id = new.loai;
  if v_loai.id is null or v_loai.map <> new.map or coalesce(v_loai.hiem, '') not in ('huyen-thoai', 'than-thoai')
    or new.cm is null or new.cm < v_loai.cm_min or new.cm > v_loai.cm_max then
    raise exception 'ca khong hop le' using errcode = '22023';
  end if;
  new.ten := public.sach_ten(coalesce((select h.ten from public.ho_so_cong_khai h where h.nguoi = new.nguoi), new.ten));
  select max(t.luc), count(*) into v_cuoi, v_gio
    from public.loa_xom t where t.nguoi = new.nguoi and not t.qt and t.luc > now() - interval '1 hour';
  if v_cuoi > now() - interval '60 seconds' or v_gio >= 10 then
    raise exception 'loa qua nhanh' using errcode = '54000';
  end if;
  select count(*) into v_khu from public.loa_xom t where t.khu = new.khu and not t.qt and t.luc > now() - interval '60 seconds';
  if v_khu >= 6 then
    raise exception 'loa qua dong' using errcode = '54000';
  end if;
  return new;
end;
$ham$;
create or replace function public.phat_loa_xom()
returns trigger language plpgsql security definer set search_path = '' as $ham$
begin
  if new.qt then
    perform realtime.send(jsonb_build_object('qt', true, 't', new.tin), 'loa', 'loa:' || new.khu, true);
  else
    perform realtime.send(
      jsonb_build_object('i', new.phien, 'ten', new.ten, 'loai', new.loai, 'cm', new.cm, 'map', new.map),
      'loa', 'loa:' || new.khu, true);
  end if;
  return null;
end;
$ham$;

-- ---------- game: nhận quà ----------
create function public.nhan_qua() returns jsonb language plpgsql security definer set search_path = '' as $ham$
declare
  u uuid := auth.uid();
  v_qua jsonb;
  v_khoa jsonb;
begin
  if u is null then return jsonb_build_object('qua', '[]'::jsonb); end if;
  with moi as (
    insert into rieng.qua_da_nhan (qua, uid)
    select q.id, u from rieng.qua_tang q
    where (q.uid = u or q.uid is null) and (q.het_han is null or q.het_han > now())
    on conflict do nothing
    returning qua
  )
  select coalesce(jsonb_agg(jsonb_build_object('id', q.id, 'noi_dung', q.noi_dung, 'loi_nhan', q.loi_nhan) order by q.id), '[]'::jsonb)
    into v_qua from moi join rieng.qua_tang q on q.id = moi.qua;
  select jsonb_build_object('ly_do', k.ly_do, 'den_luc', k.den_luc) into v_khoa
    from rieng.khoa k where k.uid = u and (k.den_luc is null or k.den_luc > now());
  return jsonb_build_object('qua', v_qua, 'khoa', v_khoa);
end;
$ham$;
revoke all on function public.nhan_qua() from public, anon;
grant execute on function public.nhan_qua() to authenticated;

-- ---------- RPC admin ----------
create function public.qt_nguoi_choi(p_tim text default '') returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
declare v_tim text := btrim(coalesce(p_tim, ''));
begin
  perform rieng.kiem_qt();
  return (select coalesce(jsonb_agg(to_jsonb(r) order by r.cuoi_luu desc nulls last), '[]'::jsonb) from (
    select x.uid, t.ten as tai_khoan, h.ten, coalesce(t.luc, au.created_at) as tao, b.luc as cuoi_luu,
      case when b.du->>'cap' ~ '^\d{1,6}$' then (b.du->>'cap')::int end as cap,
      case when b.du->>'xu' ~ '^-?\d{1,15}(\.\d+)?$' then (b.du->>'xu')::numeric end as xu,
      case when jsonb_typeof(b.du->'daMo') = 'array' then jsonb_array_length(b.du->'daMo') end as so_loai,
      n.cap as nha, k.uid is not null as bi_khoa, k.ly_do, k.den_luc, coalesce(au.is_anonymous, false) as khach
    from rieng.tai_khoan t
    full join public.ban_luu b on b.nguoi = t.nguoi
    cross join lateral (select coalesce(t.nguoi, b.nguoi) as uid) x
    left join auth.users au on au.id = x.uid
    left join public.ho_so_cong_khai h on h.nguoi = x.uid
    left join public.nha n on n.uid = x.uid
    left join rieng.khoa k on k.uid = x.uid and (k.den_luc is null or k.den_luc > now())
    where v_tim = '' or t.ten ilike '%' || v_tim || '%' or h.ten ilike '%' || v_tim || '%' or x.uid::text = v_tim
    order by b.luc desc nulls last
    limit 100) r);
end;
$ham$;

create function public.qt_chi_tiet(p_uid uuid) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
begin
  perform rieng.kiem_qt();
  return jsonb_build_object(
    'uid', p_uid,
    'tai_khoan', (select t.ten from rieng.tai_khoan t where t.nguoi = p_uid),
    'tao', (select coalesce(t.luc, au.created_at) from auth.users au left join rieng.tai_khoan t on t.nguoi = au.id where au.id = p_uid),
    'ho_so', (select to_jsonb(h) - 'nguoi' from public.ho_so_cong_khai h where h.nguoi = p_uid),
    'ban_luu', (select jsonb_build_object('du', b.du, 'phien_ban', b.phien_ban, 'luc', b.luc) from public.ban_luu b where b.nguoi = p_uid),
    'nha', (select jsonb_build_object('cap', n.cap, 'so_mon', jsonb_array_length(coalesce(n.noi_that, '[]')), 'quyen', n.quyen) from public.nha n where n.uid = p_uid),
    'khoa', (select to_jsonb(k) - 'uid' from rieng.khoa k where k.uid = p_uid and (k.den_luc is null or k.den_luc > now())),
    'qua', (select count(*) from rieng.qua_da_nhan d where d.uid = p_uid));
end;
$ham$;

create function public.qt_khoa(p_uid uuid, p_ly_do text, p_den timestamptz default null) returns void language plpgsql security definer set search_path = '' as $ham$
begin
  perform rieng.kiem_qt();
  if p_uid is null or not exists (select 1 from auth.users where id = p_uid) then raise exception 'khong-co-nguoi' using errcode = '22023'; end if;
  insert into rieng.khoa (uid, ly_do, den_luc, boi) values (p_uid, left(p_ly_do, 200), p_den, auth.uid())
  on conflict (uid) do update set ly_do = excluded.ly_do, den_luc = excluded.den_luc, boi = excluded.boi, luc = now();
  perform rieng.ghi_nk('khoa', jsonb_build_object('uid', p_uid, 'ly_do', p_ly_do, 'den', p_den));
end;
$ham$;
create function public.qt_mo_khoa(p_uid uuid) returns void language plpgsql security definer set search_path = '' as $ham$
begin
  perform rieng.kiem_qt();
  delete from rieng.khoa where uid = p_uid;
  perform rieng.ghi_nk('mo-khoa', jsonb_build_object('uid', p_uid));
end;
$ham$;

-- Đổi tên hiển thị: sửa hồ sơ công khai ngay và gửi "quà" doiTen để game của người đó đổi S.ten (bản lưu do máy giữ).
create function public.qt_doi_ten(p_uid uuid, p_ten text) returns void language plpgsql security definer set search_path = '' as $ham$
declare v_ten text := left(btrim(regexp_replace(coalesce(p_ten, ''), '[[:cntrl:]]', ' ', 'g')), 16);
begin
  perform rieng.kiem_qt();
  if v_ten = '' then raise exception 'ten-khong-hop-le' using errcode = '22023'; end if;
  update public.ho_so_cong_khai set ten = v_ten where nguoi = p_uid;
  insert into rieng.qua_tang (uid, noi_dung, loi_nhan, boi) values (p_uid, jsonb_build_object('doiTen', v_ten), 'Tên hiển thị đã được đặt lại cho phù hợp.', auth.uid());
  perform rieng.ghi_nk('doi-ten', jsonb_build_object('uid', p_uid, 'ten', v_ten));
end;
$ham$;

create function public.qt_tin(p_uid uuid default null) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
begin
  perform rieng.kiem_qt();
  return jsonb_build_object(
    'chat', (select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'uid', t.nguoi, 'ten', t.ten, 't', t.t, 'kenh', t.kenh, 'luc', t.luc) order by t.id desc), '[]'::jsonb)
      from (select * from public.tin_chat x where p_uid is null or x.nguoi = p_uid order by x.id desc limit 100) t),
    'loa', (select coalesce(jsonb_agg(jsonb_build_object('id', l.id, 'uid', l.nguoi, 'ten', l.ten, 'loai', l.loai, 'cm', l.cm, 'map', l.map, 'qt', l.qt, 'tin', l.tin, 'luc', l.luc) order by l.id desc), '[]'::jsonb)
      from (select * from public.loa_xom x where p_uid is null or x.nguoi = p_uid order by x.id desc limit 50) l));
end;
$ham$;
-- Xoá tin đã lưu (chat/loa) theo id hoặc mọi tin của một người; tin đã phát tới máy đang mở không thu lại được.
create function public.qt_xoa_tin(p_loai text, p_id bigint default null, p_uid uuid default null) returns integer language plpgsql security definer set search_path = '' as $ham$
declare n integer;
begin
  perform rieng.kiem_qt();
  if (p_id is null) = (p_uid is null) or p_loai not in ('chat', 'loa') then raise exception 'khong-hop-le' using errcode = '22023'; end if;
  if p_loai = 'chat' then
    delete from public.tin_chat where (p_id is not null and id = p_id) or (p_uid is not null and nguoi = p_uid);
  else
    delete from public.loa_xom where (p_id is not null and id = p_id) or (p_uid is not null and nguoi = p_uid);
  end if;
  get diagnostics n = row_count;
  perform rieng.ghi_nk('xoa-tin', jsonb_build_object('loai', p_loai, 'id', p_id, 'uid', p_uid, 'so', n));
  return n;
end;
$ham$;

-- noi_dung: { xu, moi: { id: số }, vatLieu: { id: số }, do: [id] }; game lọc lại id theo dữ liệu game
create function public.qt_tang_qua(p_uid uuid, p_noi_dung jsonb, p_loi_nhan text, p_het_han timestamptz default null) returns bigint language plpgsql security definer set search_path = '' as $ham$
declare v_id bigint;
begin
  perform rieng.kiem_qt();
  if jsonb_typeof(p_noi_dung) <> 'object' or p_noi_dung = '{}'::jsonb
    or exists (select 1 from jsonb_object_keys(p_noi_dung) k where k not in ('xu', 'moi', 'vatLieu', 'do'))
    or (p_noi_dung ? 'xu' and not (p_noi_dung->>'xu' ~ '^\d{1,7}$' and (p_noi_dung->>'xu')::int <= 1000000))
    or exists (select 1 from jsonb_each(coalesce(p_noi_dung->'moi', '{}') || coalesce(p_noi_dung->'vatLieu', '{}')) e
               where e.key !~ '^[a-z0-9-]{2,40}$' or e.value::text !~ '^\d{1,4}$')
    or (p_noi_dung ? 'do' and (jsonb_typeof(p_noi_dung->'do') <> 'array' or jsonb_array_length(p_noi_dung->'do') > 50
        or exists (select 1 from jsonb_array_elements_text(p_noi_dung->'do') d where d !~ '^[a-z0-9-]{2,60}$'))) then
    raise exception 'qua-khong-hop-le' using errcode = '22023';
  end if;
  if p_uid is not null and not exists (select 1 from auth.users where id = p_uid) then raise exception 'khong-co-nguoi' using errcode = '22023'; end if;
  insert into rieng.qua_tang (uid, noi_dung, loi_nhan, het_han, boi) values (p_uid, p_noi_dung, left(p_loi_nhan, 200), p_het_han, auth.uid())
  returning id into v_id;
  perform rieng.ghi_nk('tang-qua', jsonb_build_object('id', v_id, 'uid', p_uid, 'noi_dung', p_noi_dung, 'loi_nhan', p_loi_nhan));
  return v_id;
end;
$ham$;
create function public.qt_ds_qua() returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
begin
  perform rieng.kiem_qt();
  return (select coalesce(jsonb_agg(r order by r.id desc), '[]'::jsonb) from (
    select q.id, q.uid, coalesce(t.ten, h.ten) as ten, q.noi_dung, q.loi_nhan, q.het_han, q.luc,
      (select count(*) from rieng.qua_da_nhan d where d.qua = q.id) as da_nhan
    from rieng.qua_tang q left join rieng.tai_khoan t on t.nguoi = q.uid left join public.ho_so_cong_khai h on h.nguoi = q.uid
    order by q.id desc limit 50) r);
end;
$ham$;

create function public.qt_loa(p_khu text, p_tin text) returns void language plpgsql security definer set search_path = '' as $ham$
declare v_tin text := left(btrim(regexp_replace(coalesce(p_tin, ''), '[[:cntrl:]]', ' ', 'g')), 160);
begin
  perform rieng.kiem_qt();
  if p_khu not in ('that', 'thu') or v_tin = '' then raise exception 'khong-hop-le' using errcode = '22023'; end if;
  insert into public.loa_xom (nguoi, phien, khu, map, ten, loai, qt, tin) values (auth.uid(), 'quan-tri', p_khu, '', 'Xóm Câu', 'quan-tri', true, v_tin);
  perform rieng.ghi_nk('loa', jsonb_build_object('khu', p_khu, 'tin', v_tin));
end;
$ham$;

create function public.qt_dat_cau_hinh(p_khoa text, p_gia_tri jsonb) returns void language plpgsql security definer set search_path = '' as $ham$
begin
  perform rieng.kiem_qt();
  if p_gia_tri is null then
    delete from public.cau_hinh where khoa = p_khoa;
  else
    if jsonb_typeof(p_gia_tri) <> 'object' or octet_length(p_gia_tri::text) > 1024 then raise exception 'khong-hop-le' using errcode = '22023'; end if;
    insert into public.cau_hinh (khoa, gia_tri, boi) values (p_khoa, p_gia_tri, auth.uid())
    on conflict (khoa) do update set gia_tri = excluded.gia_tri, boi = excluded.boi, luc = now();
  end if;
  perform rieng.ghi_nk('cau-hinh', jsonb_build_object('khoa', p_khoa, 'gia_tri', p_gia_tri));
end;
$ham$;

create function public.qt_loi(p_ngay integer default 7) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
begin
  perform rieng.kiem_qt();
  return (select coalesce(jsonb_agg(to_jsonb(r) order by r.cuoi desc), '[]'::jsonb) from (
    select l.dau, max(l.tin) as tin, sum(l.dem) as lan, count(distinct coalesce(l.uid::text, l.phien)) as nguoi,
      array_remove(array_agg(distinct l.phien_ban), null) as phien_ban,
      count(*) filter (where l.thiet_bi->>'loai' = 'dien-thoai') as dien_thoai,
      count(*) filter (where l.thiet_bi->>'loai' = 'may-tinh') as may_tinh,
      array_remove(array_agg(distinct l.map), null) as map, min(l.luc) as dau_tien, max(l.cuoi) as cuoi
    from public.loi_js l where l.cuoi > now() - make_interval(days => least(greatest(p_ngay, 1), 60))
    group by l.dau order by max(l.cuoi) desc limit 200) r);
end;
$ham$;
create function public.qt_loi_chi_tiet(p_dau text) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
begin
  perform rieng.kiem_qt();
  return (select coalesce(jsonb_agg(to_jsonb(r) order by r.cuoi desc), '[]'::jsonb) from (
    select l.luc, l.cuoi, l.uid, coalesce(t.ten, h.ten) as ten, l.phien_ban, l.tin, l.stack, l.map, l.thiet_bi, l.dem
    from public.loi_js l left join rieng.tai_khoan t on t.nguoi = l.uid left join public.ho_so_cong_khai h on h.nguoi = l.uid
    where l.dau = p_dau order by l.cuoi desc limit 20) r);
end;
$ham$;

create function public.qt_nhat_ky() returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
begin
  perform rieng.kiem_qt();
  return (select coalesce(jsonb_agg(to_jsonb(r) order by r.id desc), '[]'::jsonb) from (
    select n.id, n.viec, n.chi_tiet, n.luc, coalesce(t.ten, n.ai::text) as ai
    from rieng.nhat_ky_quan_tri n left join rieng.tai_khoan t on t.nguoi = n.ai order by n.id desc limit 100) r);
end;
$ham$;

do $q$
declare f text;
begin
  foreach f in array array['qt_nguoi_choi(text)','qt_chi_tiet(uuid)','qt_khoa(uuid,text,timestamptz)','qt_mo_khoa(uuid)','qt_doi_ten(uuid,text)',
    'qt_tin(uuid)','qt_xoa_tin(text,bigint,uuid)','qt_tang_qua(uuid,jsonb,text,timestamptz)','qt_ds_qua()','qt_loa(text,text)',
    'qt_dat_cau_hinh(text,jsonb)','qt_loi(integer)','qt_loi_chi_tiet(text)','qt_nhat_ky()'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end;
$q$;
