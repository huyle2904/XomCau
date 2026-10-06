-- Kinh tế do máy chủ quyết (tai-lieu/thiet-ke/kinh-te-may-chu.md): ví, giỏ cá, sổ cá, đồ của người chơi nằm ở máy chủ; mọi ghi
-- qua hàm security definer. Bật theo khu bằng cau_hinh 'kinh_te_may_chu' { khu: [...] }; khu chưa bật thì hàm trả kt-tat và game
-- chạy như cũ. Số liệu (loài, mồi, cần, đồ, NPC, sự kiện, lịch Trời đổi) do choi-chung/cong-cu/dong_bo_kinh_te.py ghi vào
-- kt_du_lieu, kt_troi_doi từ các du-lieu.json; luật chọn loài viết lại từ game/luat-cau.js (so phân bố: thu_kinh_te.mjs).

alter table public.cau_hinh drop constraint if exists cau_hinh_khoa_check;
alter table public.cau_hinh add constraint cau_hinh_khoa_check
  check (khoa in ('nuoc_xoay', 'nhan_xu_ban', 'bao_tri', 'kinh_te_may_chu'));
insert into public.cau_hinh (khoa, gia_tri) values ('kinh_te_may_chu', '{"khu": ["thu"]}') on conflict (khoa) do nothing;

-- ---------- bảng ----------
create table public.kt_du_lieu (
  khoa text primary key,
  du jsonb not null,
  luc timestamptz not null default now()
);
create table public.kt_troi_doi (
  map text not null,
  bao_truoc bigint not null,
  bat_dau bigint not null,
  ket_thuc bigint not null,
  kieu text not null,
  primary key (map, bat_dau)
);
create table public.kt_nguoi (
  nguoi uuid not null references auth.users (id) on delete cascade,
  khu text not null check (khu in ('thu', 'that')),
  xu bigint not null default 0 check (xu >= 0),
  cap integer not null default 1 check (cap >= 1),
  kn integer not null default 0 check (kn >= 0),
  kn_max integer not null default 100 check (kn_max > 0),
  du jsonb not null default '{}' check (jsonb_typeof(du) = 'object'),
  nhap jsonb, -- { goc, da_nhap, qt } lúc nhập bản lưu cũ
  tao timestamptz not null default now(),
  cap_nhat timestamptz not null default now(),
  primary key (nguoi, khu)
);
create table public.kt_ca (
  id uuid primary key, -- id vé câu ra con cá (nhập bản cũ: id mới)
  nguoi uuid not null,
  khu text not null,
  loai text not null,
  cm integer,
  cho text not null check (cho in ('gio', 'be')),
  luc timestamptz not null default now(),
  foreign key (nguoi, khu) references public.kt_nguoi (nguoi, khu) on delete cascade
);
create index kt_ca_nguoi on public.kt_ca (nguoi, khu, cho, luc desc);
create table public.kt_ve (
  id uuid primary key default gen_random_uuid(),
  nguoi uuid not null references auth.users (id) on delete cascade,
  khu text not null,
  map text not null,
  nuoc text not null,
  loai text not null,
  hiem text not null,
  cm integer,
  moi text, -- mồi dùng lúc phát vé (null: tay không)
  ngu_canh jsonb not null default '{}',
  bat_dau timestamptz not null default clock_timestamp(),
  xong timestamptz,
  kq text check (kq in ('duoc', 'dut', 'song', 'huy', 'huy-keo', 'bo', 'som', 'het-han', 'gio-day'))
);
create index kt_ve_nguoi on public.kt_ve (nguoi, bat_dau desc);
create table public.kt_nhat_ky (
  id bigint generated always as identity primary key,
  nguoi uuid not null,
  khu text not null,
  luc timestamptz not null default now(),
  lenh text not null,
  ok boolean not null,
  xu bigint not null default 0, -- xu đổi (+ nhận, - tiêu)
  du jsonb
);
create index kt_nhat_ky_nguoi on public.kt_nhat_ky (nguoi, khu, luc desc);
create index kt_nhat_ky_luc on public.kt_nhat_ky (luc desc);

alter table public.kt_du_lieu enable row level security;
alter table public.kt_troi_doi enable row level security;
alter table public.kt_nguoi enable row level security;
alter table public.kt_ca enable row level security;
alter table public.kt_ve enable row level security;
alter table public.kt_nhat_ky enable row level security;
revoke all on table public.kt_du_lieu, public.kt_troi_doi, public.kt_nguoi, public.kt_ca, public.kt_ve, public.kt_nhat_ky
  from public, anon, authenticated;
grant select on table public.kt_nguoi, public.kt_ca to authenticated;
create policy "chi doc kinh te cua minh" on public.kt_nguoi for select to authenticated using (nguoi = (select auth.uid()));
create policy "chi doc ca cua minh" on public.kt_ca for select to authenticated using (nguoi = (select auth.uid()));

-- Dọn: vé quá 1 ngày, nhật ký quá 120 ngày.
select cron.schedule('xom-cau-kt-don', '20 18 * * *',
  $$delete from public.kt_ve where bat_dau < now() - interval '1 day'; delete from public.kt_nhat_ky where luc < now() - interval '120 days'$$);

-- ---------- tiện ích ----------
create function rieng.kt_dl(p_khoa text) returns jsonb language sql stable security definer set search_path = '' as $ham$
  select d.du from public.kt_du_lieu d where d.khoa = p_khoa;
$ham$;
create function rieng.kt_bat(p_khu text) returns boolean language sql stable security definer set search_path = '' as $ham$
  select coalesce((select c.gia_tri -> 'khu' ? p_khu from public.cau_hinh c where c.khoa = 'kinh_te_may_chu'), false);
$ham$;
create function rieng.kt_ms() returns bigint language sql stable set search_path = '' as $ham$
  select floor(extract(epoch from now()) * 1000)::bigint;
$ham$;
-- như Math.round của JS cho số dương
create function rieng.kt_tron(x double precision) returns bigint language sql immutable set search_path = '' as $ham$
  select floor(x + 0.5)::bigint;
$ham$;
create function rieng.kt_so(v jsonb, mac_dinh double precision default 0) returns double precision language sql immutable set search_path = '' as $ham$
  select case when jsonb_typeof(v) = 'number' then v::text::double precision else mac_dinh end;
$ham$;
create function rieng.kt_mang(v jsonb) returns jsonb language sql immutable set search_path = '' as $ham$
  select case when jsonb_typeof(v) = 'array' then v else '[]'::jsonb end;
$ham$;
create function rieng.kt_doi(v jsonb) returns jsonb language sql immutable set search_path = '' as $ham$
  select case when jsonb_typeof(v) = 'object' then v else '{}'::jsonb end;
$ham$;
-- du[khoa][id] = gia
create function rieng.kt_dat(p_du jsonb, p_khoa text, p_id text, p_gia jsonb) returns jsonb language sql immutable set search_path = '' as $ham$
  select p_du || jsonb_build_object(p_khoa, rieng.kt_doi(p_du -> p_khoa) || jsonb_build_object(p_id, p_gia));
$ham$;
-- cộng vào bộ đếm du[khoa][id]
create function rieng.kt_cong(p_du jsonb, p_khoa text, p_id text, p_n bigint) returns jsonb language sql immutable set search_path = '' as $ham$
  select rieng.kt_dat(p_du, p_khoa, p_id, to_jsonb(greatest(0, rieng.kt_so(p_du -> p_khoa -> p_id)::bigint + p_n)));
$ham$;
-- thêm id vào tập du[khoa]
create function rieng.kt_them(p_du jsonb, p_khoa text, p_id text) returns jsonb language sql immutable set search_path = '' as $ham$
  select case when rieng.kt_mang(p_du -> p_khoa) ? p_id then p_du
    else p_du || jsonb_build_object(p_khoa, rieng.kt_mang(p_du -> p_khoa) || to_jsonb(p_id)) end;
$ham$;
create function rieng.kt_nk(p_nguoi uuid, p_khu text, p_lenh text, p_ok boolean, p_xu bigint, p_du jsonb)
returns void language sql security definer set search_path = '' as $ham$
  insert into public.kt_nhat_ky (nguoi, khu, lenh, ok, xu, du) values (p_nguoi, p_khu, p_lenh, p_ok, coalesce(p_xu, 0), p_du);
$ham$;
-- món trong một danh sách của vat-pham (vp.<khoa> là mảng { id, ... })
create function rieng.kt_mon(p_khoa text, p_id text) returns jsonb language sql stable security definer set search_path = '' as $ham$
  select e from jsonb_array_elements(rieng.kt_dl('vp.' || p_khoa)) e where e ->> 'id' = p_id limit 1;
$ham$;
-- hệ số đồ uống đang có hạn (du.doUong: { id: hết hạn ms }) của một loại tác dụng, như quan-nuoc.js heSo
create function rieng.kt_he_so_uong(p_du jsonb, p_loai text) returns double precision language sql stable security definer set search_path = '' as $ham$
  select coalesce(exp(sum(ln(rieng.kt_so(d -> 'hieuUng' -> p_loai, 1)))), 1)
  from jsonb_each(rieng.kt_doi(p_du -> 'doUong')) u
  join jsonb_array_elements(rieng.kt_dl('vp.doUong')) d on d ->> 'id' = u.key
  where rieng.kt_so(u.value) > rieng.kt_ms() and rieng.kt_so(d -> 'hieuUng' -> p_loai, 1) > 0;
$ham$;

-- ---------- lịch: lễ, sự kiện, con nước, trời đổi ----------
-- ngày làng (lich-le.js ngay): giờ VN trừ gioDoi
create function rieng.kt_ngay_lang() returns text language sql stable security definer set search_path = '' as $ham$
  select to_char(to_timestamp((rieng.kt_ms() + (rieng.kt_so(l -> 'muiGio') - rieng.kt_so(l -> 'gioDoi')) * 3600000) / 1000.0) at time zone 'UTC', 'YYYY-MM-DD')
  from (select rieng.kt_dl('leHoi') l) x;
$ham$;
create function rieng.kt_le_hom_nay() returns jsonb language sql stable security definer set search_path = '' as $ham$
  select e from jsonb_array_elements(rieng.kt_dl('leHoi') -> 'ds') e, jsonb_array_elements(e -> 'lich') k
  where rieng.kt_ngay_lang() between k ->> 0 and k ->> 1 limit 1;
$ham$;
create function rieng.kt_dang_le(p_id text, p_dip text) returns boolean language sql stable security definer set search_path = '' as $ham$
  select coalesce(l ->> 'id' = p_id and (p_dip is null or rieng.kt_mang(l -> 'dip' -> p_dip) ? rieng.kt_ngay_lang()), false)
  from (select rieng.kt_le_hom_nay() l) x;
$ham$;
-- sự kiện đang diễn ra lúc t (su-kien.js trangThai)
create function rieng.kt_sk_dang(p_sk jsonb, p_t bigint) returns boolean language sql immutable set search_path = '' as $ham$
  select p_t < floor((p_t - lech) / chu_ky) * chu_ky + lech + keo
  from (select rieng.kt_so(p_sk -> 'chuKyPhut') * 60000 chu_ky, rieng.kt_so(p_sk -> 'lechPhut') * 60000 lech,
    rieng.kt_so(p_sk -> 'keoDaiGiay') * 1000 keo) x;
$ham$;
-- con nước lúc t ('lon' | 'rong'), con-nuoc.js trangThai
create function rieng.kt_pha_nuoc(p_t bigint) returns text language sql stable security definer set search_path = '' as $ham$
  select case when (((p_t - lech) % chu_ky) + chu_ky) % chu_ky < lon then 'lon' else 'rong' end
  from (select (rieng.kt_so(c -> 'chuKyPhut') * 60000)::bigint chu_ky, (rieng.kt_so(c -> 'nuocLonPhut') * 60000)::bigint lon,
    (rieng.kt_so(c -> 'lechPhut') * 60000)::bigint lech from (select rieng.kt_dl('conNuoc') c) y) x;
$ham$;
-- kiểu trời đổi đang diễn ra ở map lúc t (troi-doi.js troiDoiMap: nước xoáy quản trị trước, rồi lịch kt_troi_doi), null nếu trời thường
create function rieng.kt_troi_dang(p_map text, p_t bigint) returns text language plpgsql stable security definer set search_path = '' as $ham$
declare
  q jsonb := (select c.gia_tri from public.cau_hinh c where c.khoa = 'nuoc_xoay');
  td jsonb := rieng.kt_dl('troiDoi');
  bd bigint; kt bigint;
begin
  if q ->> 'map' = p_map and q ->> 'den' is not null then
    kt := floor(extract(epoch from (q ->> 'den')::timestamptz) * 1000);
    bd := coalesce(floor(extract(epoch from (q ->> 'tu')::timestamptz) * 1000), p_t);
    if kt > p_t and p_t >= bd - rieng.kt_so(td -> 'baoTruocGiay') * 1000 and p_t < kt + rieng.kt_so(td -> 'sangLaiGiay') * 1000 then
      if p_t >= bd and p_t < kt then
        return (select k.key from jsonb_each(td -> 'kieu') k where (k.value ->> 'xoay')::boolean limit 1);
      end if;
      return null;
    end if;
  end if;
  return (select t.kieu from public.kt_troi_doi t where t.map = p_map and t.bat_dau <= p_t and t.ket_thuc > p_t limit 1);
end;
$ham$;

-- ---------- chọn loài (luat-cau.js chonLoai) ----------
-- bốc một phần tử theo trọng số; trả chỉ số 1..n
create function rieng.kt_boc(p_w double precision[]) returns integer language plpgsql volatile set search_path = '' as $ham$
declare
  r double precision := 0;
  i integer;
begin
  for i in 1 .. coalesce(array_length(p_w, 1), 0) loop r := r + greatest(coalesce(p_w[i], 0), 0); end loop;
  r := random() * r;
  for i in 1 .. coalesce(array_length(p_w, 1), 0) loop
    r := r - greatest(coalesce(p_w[i], 0), 0);
    if r < 0 then return i; end if;
  end loop;
  return array_length(p_w, 1);
end;
$ham$;
-- ds: mảng { id, hiem, nuoc, hiemHon, heSo }; moi: dữ liệu mồi hoặc null; can: { hiemTroLen, racHiem }; dep: quăng đẹp
create function rieng.kt_chon_loai(p_ds jsonb, p_moi jsonb, p_can jsonb, p_dep boolean) returns text
language plpgsql volatile security definer set search_path = '' as $ham$
declare
  h jsonb := rieng.kt_dl('hang');
  bac text[] := array(select jsonb_array_elements_text(h -> 'BAC_CA'));
  rac jsonb[]; ca jsonb[]; cadu jsonb[]; rac_th jsonb[]; trong jsonb[];
  thap text; b text; l jsonb;
  co_bac text[];
  ts double precision[]; w double precision[];
  p_thuong double precision := 0; p_rac double precision; tong_l double precision; tong_g double precision;
  i integer;
begin
  if p_ds is null or jsonb_array_length(p_ds) = 0 then return null; end if;
  rac := array(select e from jsonb_array_elements(p_ds) e where e ->> 'hiem' = 'rac');
  cadu := array(select e from jsonb_array_elements(p_ds) e where e ->> 'hiem' = any (bac));
  if cardinality(rac) = 0 and cardinality(cadu) = 0 then
    return p_ds -> (floor(random() * jsonb_array_length(p_ds)))::integer ->> 'id';
  end if;
  thap := (select x from unnest(bac) with ordinality u(x, n) where exists (select 1 from unnest(cadu) c where c ->> 'hiem' = x) order by n limit 1);
  ca := case when p_moi is not null then cadu else array(select c from unnest(cadu) c where c ->> 'hiem' = thap) end;
  -- trọng số: gốc = (kén nước 4) x (hiemHon không phải rác HIEM_HON); loài = gốc x heSo
  rac_th := array(select c from unnest(rac) c where not coalesce((c ->> 'hiemHon')::boolean, false));
  if cardinality(rac_th) > 0 then
    select sum(rieng.kt_w(c, true)), sum(rieng.kt_w(c, false)) into tong_l, tong_g from unnest(rac_th) c;
    p_thuong := (case when p_moi is not null then rieng.kt_so(p_moi -> 'rac') else rieng.kt_so(h -> 'TAY_KHONG_RAC') end)
      * coalesce(tong_l / nullif(tong_g, 0), 0);
  end if;
  w := array(select case when coalesce((c ->> 'hiemHon')::boolean, false)
      then rieng.kt_so(h -> 'RAC_HIEM') * rieng.kt_so(p_can -> 'racHiem', 1) * rieng.kt_so(c -> 'heSo', 1)
      else coalesce(p_thuong * rieng.kt_w(c, true) / nullif(tong_l, 0), 0) end
    from unnest(rac) with ordinality u(c, n) order by n);
  p_rac := case when cardinality(ca) = 0 then 1 else coalesce((select sum(x) from unnest(w) x), 0) end;
  if cardinality(rac) > 0 and random() < p_rac then
    return rac[rieng.kt_boc(w)] ->> 'id';
  end if;
  co_bac := array(select x from unnest(bac) with ordinality u(x, n) where exists (select 1 from unnest(ca) c where c ->> 'hiem' = x) order by n);
  ts := array(select rieng.kt_ts_bac(x, p_moi, p_can, p_dep) from unnest(co_bac) with ordinality u(x, n) order by n);
  for i in 1 .. cardinality(bac) loop
    b := bac[i];
    if not b = any (co_bac) then ts[array_position(co_bac, thap)] := ts[array_position(co_bac, thap)] + rieng.kt_ts_bac(b, p_moi, p_can, p_dep); end if;
  end loop;
  for i in 1 .. cardinality(co_bac) loop
    select sum(rieng.kt_w(c, true)), sum(rieng.kt_w(c, false)) into tong_l, tong_g from unnest(ca) c where c ->> 'hiem' = co_bac[i];
    ts[i] := ts[i] * coalesce(tong_l / nullif(tong_g, 0), 0);
  end loop;
  b := co_bac[rieng.kt_boc(ts)];
  trong := array(select c from unnest(ca) with ordinality u(c, n) where c ->> 'hiem' = b order by n);
  w := array(select rieng.kt_w(c, true) from unnest(trong) with ordinality u(c, n) order by n);
  return trong[rieng.kt_boc(w)] ->> 'id';
end;
$ham$;
-- trọng số một loài trong bậc: loai = true thì nhân heSo (trongSoLoai), không thì trongSoGoc
create function rieng.kt_w(l jsonb, loai boolean) returns double precision language sql stable security definer set search_path = '' as $ham$
  select (case when jsonb_typeof(l -> 'nuoc') = 'array' then 4 else 1 end)
    * (case when coalesce((l ->> 'hiemHon')::boolean, false) and l ->> 'hiem' <> 'rac' then rieng.kt_so(rieng.kt_dl('hang') -> 'HIEM_HON') else 1 end)
    * (case when loai then rieng.kt_so(l -> 'heSo', 1) else 1 end);
$ham$;
-- trọng số bậc: TRONG_SO x mồi x (Hiếm trở lên: hiemTroLen của cần) x (quăng đẹp, Khá trở lên: QUANG.hiemHon)
create function rieng.kt_ts_bac(b text, p_moi jsonb, p_can jsonb, p_dep boolean) returns double precision language sql stable security definer set search_path = '' as $ham$
  select rieng.kt_so(h -> 'TRONG_SO' -> b) * rieng.kt_so(p_moi -> 'hiem' -> b, 1)
    * (case when array_position(bac, b) >= array_position(bac, 'hiem') then rieng.kt_so(p_can -> 'hiemTroLen', 1) else 1 end)
    * (case when p_dep and array_position(bac, b) >= array_position(bac, 'kha') then rieng.kt_so(h -> 'QUANG_HIEM_HON') else 1 end)
  from (select rieng.kt_dl('hang') h) x, lateral (select array(select jsonb_array_elements_text(x.h -> 'BAC_CA')) bac) y;
$ham$;

-- ---------- ảnh kinh tế, tạo dòng, nhập bản lưu cũ ----------
-- Ảnh gửi máy: các khoá kinhTe.khoa của choi-chung/du-lieu.json (khoá của S); gio, beCa.ca dựng từ kt_ca; doUong đổi hết hạn ms
-- thành giây còn lại như S.doUong.
create function rieng.kt_anh(r public.kt_nguoi) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
declare
  khoa jsonb := rieng.kt_mang(rieng.kt_dl('kinhTe') -> 'khoa');
  s jsonb := jsonb_build_object('xu', r.xu, 'cap', r.cap, 'kn', r.kn, 'knMax', r.kn_max);
  k text;
begin
  for k in select jsonb_array_elements_text(khoa) loop
    if k in ('xu', 'cap', 'kn', 'knMax') then continue; end if;
    if k = 'gio' then
      s := s || jsonb_build_object('gio', coalesce((select jsonb_agg(jsonb_build_object('k', c.id, 'id', c.loai, 'cm', c.cm,
        'luc', to_char(c.luc at time zone 'Asia/Ho_Chi_Minh', 'HH24:MI')) order by c.luc desc, c.id)
        from public.kt_ca c where c.nguoi = r.nguoi and c.khu = r.khu and c.cho = 'gio'), '[]'));
    elsif k = 'beCa' then
      s := s || jsonb_build_object('beCa', jsonb_build_object('bac', rieng.kt_so(r.du -> 'beCa' -> 'bac'),
        'ca', coalesce((select jsonb_agg(jsonb_build_object('k', c.id, 'id', c.loai, 'cm', c.cm,
          'luc', floor(extract(epoch from c.luc) * 1000)) order by c.luc, c.id)
          from public.kt_ca c where c.nguoi = r.nguoi and c.khu = r.khu and c.cho = 'be'), '[]')));
    elsif k = 'doUong' then
      s := s || jsonb_build_object('doUong', coalesce((select jsonb_object_agg(u.key, ceil((rieng.kt_so(u.value) - rieng.kt_ms()) / 1000.0))
        from jsonb_each(rieng.kt_doi(r.du -> 'doUong')) u where rieng.kt_so(u.value) > rieng.kt_ms()), '{}'));
    elsif r.du ? k then
      s := s || jsonb_build_object(k, r.du -> k);
    end if;
  end loop;
  return s;
end;
$ham$;

-- Kinh nghiệm: như gui-man.js congKn (thanh sau dài gấp 1,3, tròn chục).
create function rieng.kt_cong_kn(r public.kt_nguoi, n bigint) returns public.kt_nguoi language plpgsql immutable set search_path = '' as $ham$
begin
  r.kn := r.kn + greatest(n, 0);
  while r.kn >= r.kn_max loop
    r.kn := r.kn - r.kn_max;
    r.cap := r.cap + 1;
    r.kn_max := rieng.kt_tron(r.kn_max * 1.3 / 10) * 10;
  end loop;
  return r;
end;
$ham$;

-- Bản lưu cũ (ban_luu.du, khoá của S) -> phần kinh tế đã kẹp trần (thiết kế mục 7). p_qt: quản trị, không trần xu.
-- Trả { xu, cap, kn, knMax, du, gio: [{ id, cm }], be: [{ id, cm }] }.
create function rieng.kt_nhap(g jsonb, p_qt boolean) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
declare
  L jsonb := rieng.kt_dl('loai');
  cfg jsonb := rieng.kt_dl('kinhTe') -> 'nhap';
  nm jsonb := rieng.kt_dl('vp.nguoiMoi');
  vp_do jsonb := rieng.kt_dl('vp.do');
  so_max double precision := rieng.kt_so(cfg -> 'soToiDa', 999);
  gio_cau double precision := greatest(rieng.kt_so(g -> 'giayCau'), 0);
  du jsonb := '{}';
  cap integer; kn integer; kn_max integer := 100; i integer;
  xu bigint;
  gio_max integer := 30;
  be_bac integer;
  be_max integer;
  nha_cap integer;
  ma jsonb := '[]';
begin
  g := rieng.kt_doi(g);
  xu := greatest(0, rieng.kt_so(g -> 'xu', 200))::bigint;
  if not p_qt then
    xu := least(xu, (rieng.kt_so(cfg -> 'xuGoc') + rieng.kt_so(cfg -> 'xuMoiGio') * gio_cau / 3600)::bigint, rieng.kt_so(cfg -> 'xuToiDa')::bigint);
  end if;
  cap := greatest(1, least(100, rieng.kt_so(g -> 'cap', 1)::integer));
  if not p_qt then cap := least(cap, 1 + floor(gio_cau / 60 * rieng.kt_so(cfg -> 'capMoiPhut'))::integer); end if;
  for i in 2 .. cap loop kn_max := rieng.kt_tron(kn_max * 1.3 / 10) * 10; end loop;
  kn := greatest(0, least(kn_max - 1, rieng.kt_so(g -> 'kn')::integer));
  -- bộ đếm theo id có trong dữ liệu
  du := du || jsonb_build_object('soMoi', coalesce((select jsonb_object_agg(m ->> 'id', least(so_max, greatest(0, floor(rieng.kt_so(g -> 'soMoi' -> (m ->> 'id')))))::bigint)
      from jsonb_array_elements(rieng.kt_dl('vp.moi')) m), '{}'),
    'vatLieu', coalesce((select jsonb_object_agg(m ->> 'id', least(so_max, greatest(0, floor(rieng.kt_so(g -> 'vatLieu' -> (m ->> 'id')))))::bigint)
      from jsonb_array_elements(rieng.kt_dl('vp.vatLieu')) m), '{}'));
  du := du || jsonb_build_object(
    'canCo', coalesce((select jsonb_agg(distinct x) from jsonb_array_elements_text(rieng.kt_mang(g -> 'canCo')) x where rieng.kt_mon('can', x) is not null), '[]'),
    'skinCo', coalesce((select jsonb_agg(distinct x) from jsonb_array_elements_text(rieng.kt_mang(g -> 'skinCo')) x where rieng.kt_mon('skin', x) is not null), '[]'),
    'doCo', coalesce((select jsonb_agg(distinct x) from (select jsonb_array_elements_text(rieng.kt_mang(g -> 'doCo')) x
      union select jsonb_array_elements_text(nm -> 'do')) y where vp_do ? x and (vp_do -> x ->> 'phatHanh' is distinct from 'false' or nm -> 'do' ? x)), '[]'),
    'daMo', coalesce((select jsonb_agg(distinct x) from jsonb_array_elements_text(rieng.kt_mang(g -> 'daMo')) x where L ? x), '[]'),
    'moiMo', coalesce((select jsonb_agg(distinct x) from jsonb_array_elements_text(rieng.kt_mang(g -> 'moiMo')) x where L ? x), '[]'),
    'mapDaDen', coalesce((select jsonb_agg(distinct x) from jsonb_array_elements_text(rieng.kt_mang(g -> 'mapDaDen')) x
      where rieng.kt_dl('nuocMap') ? x), '[]'),
    'danhHieuCo', coalesce((select jsonb_agg(distinct x) from jsonb_array_elements_text(rieng.kt_mang(g -> 'danhHieuCo')) x
      where exists (select 1 from jsonb_array_elements(rieng.kt_dl('vp.danhHieu')) d where d ->> 'id' = x)), '[]'),
    'gioToiDa', gio_max);
  du := du || jsonb_build_object(
    'capCan', coalesce((select jsonb_object_agg(c.key, least(greatest(1, rieng.kt_so(c.value, 1)), rieng.kt_so(rieng.kt_mon('can', c.key) -> 'nangCap' -> 'toiDa', 1))::integer)
      from jsonb_each(rieng.kt_doi(g -> 'capCan')) c where du -> 'canCo' ? c.key), '{}'),
    'kyLuc', coalesce((select jsonb_object_agg(c.key, least(greatest(rieng.kt_so(c.value), rieng.kt_so(L -> c.key -> 'cm' -> 0)), rieng.kt_so(L -> c.key -> 'cm' -> 1))::integer)
      from jsonb_each(rieng.kt_doi(g -> 'kyLuc')) c where jsonb_typeof(L -> c.key -> 'cm') = 'array' and du -> 'daMo' ? c.key), '{}'),
    'soCon', coalesce((select jsonb_object_agg(c.key, least(100000, greatest(0, floor(rieng.kt_so(c.value))))::bigint)
      from jsonb_each(rieng.kt_doi(g -> 'soCon')) c where L ? c.key), '{}'),
    'dotBien', coalesce((select jsonb_object_agg(x, '["goc"]'::jsonb) from jsonb_array_elements_text(du -> 'daMo') x), '{}'),
    'demDanhHieu', jsonb_build_object('suKien', least(100000, greatest(0, floor(rieng.kt_so(g -> 'demDanhHieu' -> 'suKien'))))::bigint,
      'cungBan', least(100000, greatest(0, floor(rieng.kt_so(g -> 'demDanhHieu' -> 'cungBan'))))::bigint),
    'thiCau', jsonb_build_object('thang', least(1000, greatest(0, floor(rieng.kt_so(g -> 'thiCau' -> 'thang'))))::bigint,
      'top3', least(1000, greatest(0, floor(rieng.kt_so(g -> 'thiCau' -> 'top3'))))::bigint, 'daNhan', coalesce(g -> 'thiCau' -> 'daNhan', '0')),
    'soCaNhan', coalesce((select jsonb_object_agg(c.key, rieng.kt_mang(c.value)) from jsonb_each(rieng.kt_doi(g -> 'soCaNhan')) c
      where rieng.kt_dl('vp.thuongSoCa') ? c.key), '{}'),
    'nguoiMoi', jsonb_build_object('buoc', greatest(0, rieng.kt_so(g -> 'nguoiMoi' -> 'buoc'))::integer, 'dem', greatest(0, rieng.kt_so(g -> 'nguoiMoi' -> 'dem'))::integer),
    'buoiDau', jsonb_build_object('buoc', greatest(0, rieng.kt_so(g -> 'buoiDau' -> 'buoc'))::integer, 'dem', greatest(0, rieng.kt_so(g -> 'buoiDau' -> 'dem'))::integer),
    'kheNut', jsonb_build_object('buoc', greatest(0, rieng.kt_so(g -> 'kheNut' -> 'buoc'))::integer, 'dem', greatest(0, rieng.kt_so(g -> 'kheNut' -> 'dem'))::integer),
    'doUong', '{}'::jsonb, 'donHang', jsonb_build_object('ngay', '', 'ds', '[]'::jsonb, 'du', false),
    'viecNgay', jsonb_build_object('ngay', '', 'ds', '[]'::jsonb),
    'thuCung', jsonb_build_object(
      'co', coalesce((select jsonb_agg(distinct x) from jsonb_array_elements_text(rieng.kt_mang(g -> 'thuCung' -> 'co')) x where rieng.kt_mon('banDongHanh', x) is not null), '[]'),
      'doAn', least(so_max, greatest(0, floor(rieng.kt_so(g -> 'thuCung' -> 'doAn'))))::bigint, 'no', '{}'::jsonb),
    'xe', jsonb_build_object('co', coalesce((select jsonb_agg(distinct x) from jsonb_array_elements_text(rieng.kt_mang(g -> 'xe' -> 'co')) x where rieng.kt_mon('xe', x) is not null), '[]')));
  -- nhà: cấp có trong dữ liệu; nội thất đã có = trong kho + đang bày
  nha_cap := (select (n ->> 'cap')::integer from jsonb_array_elements(rieng.kt_dl('vp.nha')) n where (n ->> 'cap')::integer = rieng.kt_so(g -> 'nha' -> 'cap', -1)::integer);
  du := du || jsonb_build_object('nha', case when nha_cap is null then 'null'::jsonb else jsonb_build_object('cap', nha_cap) end,
    'noiThatCo', case when nha_cap is null then '{}'::jsonb else coalesce((select jsonb_object_agg(id, least(so_max, n)::bigint) from (
      select id, sum(n) n from (
        select k.key id, floor(rieng.kt_so(k.value)) n from jsonb_each(rieng.kt_doi(g -> 'khoNoiThat')) k
        union all select m ->> 'id', 1 from jsonb_array_elements(rieng.kt_mang(g -> 'nha' -> 'noiThat')) m) z
      where rieng.kt_mon('noiThat', id) is not null group by id having sum(n) > 0) y), '{}') end);
  -- bể cá
  be_bac := least(greatest(0, rieng.kt_so(g -> 'beCa' -> 'bac')::integer), jsonb_array_length(rieng.kt_mang(rieng.kt_dl('vp.beCa') -> 'bac')) - 1);
  be_max := coalesce(rieng.kt_so(rieng.kt_dl('vp.beCa') -> 'bac' -> be_bac -> 'sucChua')::integer, 0);
  du := du || jsonb_build_object('beCa', jsonb_build_object('bac', greatest(be_bac, 0)));
  return jsonb_build_object('xu', xu, 'cap', cap, 'kn', kn, 'knMax', kn_max, 'du', du,
    'gio', coalesce((select jsonb_agg(jsonb_build_object('id', c ->> 'id', 'cm', case when jsonb_typeof(L -> (c ->> 'id') -> 'cm') = 'array'
        then least(greatest(rieng.kt_so(c -> 'cm'), rieng.kt_so(L -> (c ->> 'id') -> 'cm' -> 0)), rieng.kt_so(L -> (c ->> 'id') -> 'cm' -> 1))::integer end))
      from (select c from jsonb_array_elements(rieng.kt_mang(g -> 'gio')) with ordinality u(c, n) where L ? (c ->> 'id') order by n limit gio_max) y), '[]'),
    'be', coalesce((select jsonb_agg(jsonb_build_object('id', c ->> 'id', 'cm', least(greatest(rieng.kt_so(c -> 'cm'), rieng.kt_so(L -> (c ->> 'id') -> 'cm' -> 0)), rieng.kt_so(L -> (c ->> 'id') -> 'cm' -> 1))::integer))
      from (select c from jsonb_array_elements(rieng.kt_mang(g -> 'beCa' -> 'ca')) with ordinality u(c, n)
        where jsonb_typeof(L -> (c ->> 'id') -> 'cm') = 'array' order by n limit be_max) y), '[]'));
end;
$ham$;

-- Dòng kinh tế của người đang gọi ở khu, khoá để ghi; chưa có thì nhập bản lưu cũ một lần. Kiểm khu đã bật, nhịp lệnh.
create function rieng.kt_lay(p_khu text) returns public.kt_nguoi language plpgsql volatile security definer set search_path = '' as $ham$
declare
  u uuid := auth.uid();
  r public.kt_nguoi;
  n jsonb; goc jsonb; qt boolean;
  c jsonb;
begin
  if u is null then raise exception 'chua-dang-nhap' using errcode = '28000'; end if;
  if p_khu is null or not rieng.kt_bat(p_khu) then raise exception 'kt-tat' using errcode = '42501'; end if;
  select * into r from public.kt_nguoi k where k.nguoi = u and k.khu = p_khu for update;
  if found then
    if (select count(*) from public.kt_nhat_ky x where x.nguoi = u and x.khu = p_khu and x.luc > now() - interval '10 seconds')
      >= rieng.kt_so(rieng.kt_dl('kinhTe') -> 'lenhMoi10Giay', 40) then
      raise exception 'cham' using errcode = '54000';
    end if;
    return r;
  end if;
  goc := (select b.du from public.ban_luu b where b.nguoi = u);
  qt := exists (select 1 from rieng.quan_tri q where q.uid = u);
  n := rieng.kt_nhap(coalesce(goc, '{}'), qt);
  insert into public.kt_nguoi (nguoi, khu, xu, cap, kn, kn_max, du, nhap)
  values (u, p_khu, (n ->> 'xu')::bigint, (n ->> 'cap')::integer, (n ->> 'kn')::integer, (n ->> 'knMax')::integer, n -> 'du',
    case when goc is null then null else jsonb_build_object('goc', goc, 'da_nhap', n, 'qt', qt) end)
  on conflict (nguoi, khu) do nothing;
  for c in select jsonb_array_elements(n -> 'gio') loop
    insert into public.kt_ca (id, nguoi, khu, loai, cm, cho, luc) values (gen_random_uuid(), u, p_khu, c ->> 'id', (c ->> 'cm')::integer, 'gio', clock_timestamp());
  end loop;
  for c in select jsonb_array_elements(n -> 'be') loop
    insert into public.kt_ca (id, nguoi, khu, loai, cm, cho, luc) values (gen_random_uuid(), u, p_khu, c ->> 'id', (c ->> 'cm')::integer, 'be', clock_timestamp());
  end loop;
  perform rieng.kt_nk(u, p_khu, 'nhap', true, (n ->> 'xu')::bigint, jsonb_build_object('co_ban_cu', goc is not null, 'xu_cu', goc -> 'xu', 'qt', qt));
  select * into r from public.kt_nguoi k where k.nguoi = u and k.khu = p_khu for update;
  return r;
end;
$ham$;
-- Ghi dòng đã đổi (mọi lệnh đi qua đây trước khi trả).
create function rieng.kt_luu(r public.kt_nguoi) returns public.kt_nguoi language plpgsql volatile security definer set search_path = '' as $ham$
begin
  update public.kt_nguoi k set xu = r.xu, cap = r.cap, kn = r.kn, kn_max = r.kn_max, du = r.du, cap_nhat = now()
  where k.nguoi = r.nguoi and k.khu = r.khu;
  return r;
end;
$ham$;
-- Kết quả trả máy: { ok, loi?, s: ảnh kinh tế } || them. Từ chối thì ghi nhật ký.
create function rieng.kt_tra(r public.kt_nguoi, p_lenh text, p_loi text, p_them jsonb default '{}') returns jsonb
language plpgsql volatile security definer set search_path = '' as $ham$
begin
  if p_loi is not null then
    perform rieng.kt_nk(r.nguoi, r.khu, p_lenh, false, 0, jsonb_build_object('loi', p_loi) || coalesce(p_them, '{}'));
    return jsonb_build_object('ok', false, 'loi', p_loi, 's', rieng.kt_anh(r));
  end if;
  return jsonb_build_object('ok', true, 's', rieng.kt_anh(r)) || coalesce(p_them, '{}');
end;
$ham$;

-- ---------- vào game ----------
-- Khu chưa bật: { bat: false } (game chạy như cũ). Bật: { bat: true, s, nhap } (nhap: vừa nhập bản lưu cũ lần này).
create function public.kt_vao(p_khu text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi;
  moi boolean;
begin
  if auth.uid() is null or not rieng.kt_bat(p_khu) then return jsonb_build_object('bat', false); end if;
  moi := not exists (select 1 from public.kt_nguoi k where k.nguoi = auth.uid() and k.khu = p_khu);
  r := rieng.kt_lay(p_khu);
  return jsonb_build_object('bat', true, 'nhap', moi and r.nhap is not null, 's', rieng.kt_anh(r), 'gio', rieng.kt_ms());
end;
$ham$;

-- ---------- câu cá ----------
-- Gieo loài ở chỗ phao như choi.js chonCa (thứ tự lọc giữ đúng): loài của map có ảnh (+ loài lễ), giếng gọi bống, lễ, trời đổi,
-- sự kiện, loại nước (loaiTaiCho), con nước, giờ câu, mồi kén loài, rồi kt_chon_loai. r.du có thể đổi (gọi bống).
create function rieng.kt_gieo(inout r public.kt_nguoi, p_map text, p_nuoc text, p_dep boolean, p_phao jsonb, p_nc jsonb,
  p_moi jsonb, p_can jsonb, out loai text, out troi text) language plpgsql volatile security definer set search_path = '' as $ham$
declare
  L jsonb := rieng.kt_dl('loai');
  td_cfg jsonb := rieng.kt_dl('troiDoi');
  cn jsonb := rieng.kt_dl('conNuoc');
  t bigint := rieng.kt_ms();
  ds jsonb; bong jsonb; bong_id text; gb jsonb; K jsonb;
  trong_xoay boolean; gap_nuoc_lon double precision := 1; pha text; co_song boolean; gio double precision;
  ra boolean;
begin
  ds := coalesce((select jsonb_agg(ll.value || jsonb_build_object('id', ll.key)) from jsonb_each(L) ll
    where (ll.value ->> 'map' = p_map or ll.value ->> 'map' = 'le-hoi') and coalesce((ll.value ->> 'anh')::boolean, false)), '[]');
  -- giếng gọi bống (goi-bong.js): lần gọi bắt đầu ở lần quăng đầu tiên xuống giếng khi máy báo đang gọi, mỗi hoiPhut phút một lần
  select ll.key, ll.value into bong_id, bong from jsonb_each(L) ll where ll.value ? 'goi' limit 1;
  if bong is not null and p_map = bong -> 'goi' ->> 'map' and p_nuoc = bong -> 'goi' ->> 'nuoc' then
    gb := rieng.kt_doi(r.du -> 'goiBong');
    if coalesce((p_nc ->> 'goi')::boolean, false) and t >= rieng.kt_so(gb -> 'luc') + rieng.kt_so(bong -> 'goi' -> 'giay') * 1000
      and t >= rieng.kt_so(gb -> 'luc') + rieng.kt_so(bong -> 'goi' -> 'hoiPhut') * 60000 then
      gb := jsonb_build_object('luc', t, 'daRa', false);
    end if;
    ra := false;
    if t < rieng.kt_so(gb -> 'luc') + rieng.kt_so(bong -> 'goi' -> 'giay') * 1000 and not coalesce((gb ->> 'daRa')::boolean, false) then
      ra := random() < rieng.kt_so(bong -> 'goi' -> 'tiLe') * (case when rieng.kt_troi_dang(p_map, t) is not null then rieng.kt_so(bong -> 'troiDoi' -> 'gap', 1) else 1 end);
      if ra then gb := gb || '{"daRa": true}'; end if;
    end if;
    r.du := r.du || jsonb_build_object('goiBong', gb);
    ds := case when ra then coalesce((select jsonb_agg(e) from jsonb_array_elements(ds) e where e ->> 'id' = bong_id), '[]')
      else coalesce((select jsonb_agg(e) from jsonb_array_elements(ds) e where e ->> 'id' <> bong_id), '[]') end;
  end if;
  -- lễ (le-hoi.js locLoai)
  ds := coalesce((select jsonb_agg(case when jsonb_typeof(e -> 'le' -> 'heSo') = 'number'
      then e || jsonb_build_object('heSo', rieng.kt_so(e -> 'heSo', 1) * rieng.kt_so(e -> 'le' -> 'heSo')) else e end)
    from jsonb_array_elements(ds) e
    where e -> 'le' is null or rieng.kt_dang_le(coalesce(e -> 'le' ->> 'id', e ->> 'le'), e -> 'le' ->> 'dip')), '[]');
  -- trời đổi (troi-doi.js locLoaiTroi)
  troi := rieng.kt_troi_dang(p_map, t);
  K := td_cfg -> 'kieu' -> troi;
  trong_xoay := K is not null and coalesce((K ->> 'xoay')::boolean, false) and coalesce((p_nc ->> 'xoay')::boolean, false);
  co_song := rieng.kt_mang(cn -> 'song' -> p_map) ? p_nuoc;
  pha := rieng.kt_pha_nuoc(t);
  if trong_xoay and co_song and pha = 'lon' then gap_nuoc_lon := rieng.kt_so(td_cfg -> 'xoay' -> 'nuocLonGap', 1); end if;
  ds := coalesce((select jsonb_agg(x) from (
    select case
      when not coalesce(e -> 'troiDoi' is not null or e ->> 'nhom' = 'khe-nut' or e ->> 'hiem' in ('huyen-thoai', 'than-thoai'), false) then e
      when not hop then (case when (chi or e ->> 'hiem' = 'than-thoai') and not coalesce((e -> 'suKien' ->> 'chi')::boolean, false) then null else e end)
      else e || jsonb_build_object('troiRa', true, 'heSo', rieng.kt_so(e -> 'heSo', 1)
        * rieng.kt_so(e -> 'troiDoi' -> 'gap', 1)
        * coalesce(case when trong_xoay then rieng.kt_so(K -> 'trongXoay' -> (e ->> 'hiem'), null) end, rieng.kt_so(K -> 'bac' -> (e ->> 'hiem'), 1))
        * (case when e ->> 'hiem' = 'than-thoai' then gap_nuoc_lon else 1 end))
      end x
    from (select e,
        coalesce(e ->> 'troiDoi' = 'chi' or coalesce((e -> 'troiDoi' ->> 'chi')::boolean, false), false) chi,
        coalesce(K is not null
          and (coalesce(e -> 'troiDoi' -> 'kieu', e -> 'kieu') is null or rieng.kt_mang(coalesce(e -> 'troiDoi' -> 'kieu', e -> 'kieu')) ? troi)
          and (e ->> 'hiem' <> 'than-thoai' or K ->> 'thanThoai' = 'moiCho' or (K ->> 'thanThoai' = 'trongXoay' and trong_xoay)), false) hop
      from jsonb_array_elements(ds) e) y) z where x is not null), '[]');
  -- sự kiện theo map (su-kien.js hieuUng): ngoài giờ hoặc phao ngoài vùng thì bỏ loài `chi` (trừ loài ra nhờ trời đổi)
  ds := coalesce((select jsonb_agg(x) from (
    select case
      when e -> 'suKien' is null then e
      when not co then (case when coalesce((e -> 'suKien' ->> 'chi')::boolean, false) and not coalesce((e ->> 'troiRa')::boolean, false) then null else e end)
      when rieng.kt_so(e -> 'suKien' -> 'gap', 1) <> 1 then e || jsonb_build_object('heSo', rieng.kt_so(e -> 'heSo', 1) * rieng.kt_so(e -> 'suKien' -> 'gap', 1))
      else e end x
    from (select e, coalesce((select sk ->> 'map' = p_map and rieng.kt_sk_dang(sk, t)
          and (sk -> 'vung' is null or p_phao is null or exists (select 1 from jsonb_array_elements(sk -> 'vung') v
            where rieng.kt_so(p_phao -> 'x') between rieng.kt_so(v -> 'hop' -> 0) and rieng.kt_so(v -> 'hop' -> 2)
              and rieng.kt_so(p_phao -> 'y') between rieng.kt_so(v -> 'hop' -> 1) and rieng.kt_so(v -> 'hop' -> 3)))
        from jsonb_array_elements(rieng.kt_dl('suKien')) sk where sk ->> 'id' = e -> 'suKien' ->> 'id'), false) co
      from jsonb_array_elements(ds) e) y) z where x is not null), '[]');
  -- loại nước (luat-cau.js loaiTaiCho)
  if exists (select 1 from jsonb_array_elements(ds) e where coalesce(jsonb_typeof(e -> 'nuoc'), '') <> 'array' or e -> 'nuoc' ? p_nuoc) then
    ds := (select jsonb_agg(e) from jsonb_array_elements(ds) e where coalesce(jsonb_typeof(e -> 'nuoc'), '') <> 'array' or e -> 'nuoc' ? p_nuoc);
  elsif exists (select 1 from jsonb_array_elements(ds) e where e ->> 'hiem' = 'rac') then
    ds := (select jsonb_agg(e) from jsonb_array_elements(ds) e where e ->> 'hiem' = 'rac');
  end if;
  -- con nước (con-nuoc.js locLoai)
  if co_song then
    ds := coalesce((select jsonb_agg(case when hs = 1 then e else e || jsonb_build_object('heSo', rieng.kt_so(e -> 'heSo', 1) * hs) end)
      from (select e, case when e ->> 'hiem' = 'rac' then rieng.kt_so(cn -> 'pha' -> pha -> 'rac', 1) else rieng.kt_so(cn -> 'pha' -> pha -> 'bac' -> (e ->> 'hiem'), 1) end hs
        from jsonb_array_elements(ds) e where e ->> 'conNuoc' is null or e ->> 'conNuoc' = pha) y), '[]');
  end if;
  -- giờ câu (luat-cau.js locLoaiGio), giờ game = giờ chung + muiGio
  gio := mod((t / 3600000.0 + rieng.kt_so(td_cfg -> 'muiGio'))::numeric, 24)::double precision;
  ds := coalesce((select jsonb_agg(e) from jsonb_array_elements(ds) e where coalesce(jsonb_typeof(e -> 'gioCau'), '') <> 'array'
    or exists (select 1 from jsonb_array_elements(e -> 'gioCau') kg where gio >= rieng.kt_so(kg -> 0) and gio < rieng.kt_so(kg -> 1))), '[]');
  -- mồi kén loài
  if jsonb_typeof(p_moi -> 'loai') = 'object' then
    ds := (select jsonb_agg(case when p_moi -> 'loai' ? (e ->> 'id')
      then e || jsonb_build_object('heSo', rieng.kt_so(e -> 'heSo', 1) * rieng.kt_so(p_moi -> 'loai' -> (e ->> 'id'), 1)) else e end)
      from jsonb_array_elements(ds) e);
  end if;
  loai := rieng.kt_chon_loai(coalesce(ds, '[]'), p_moi, p_can, p_dep);
end;
$ham$;

-- Phao vừa rơi: kiểm, gieo loài, cỡ, phát vé. p_nc: { can, moi, goi, xoay, tap, cungBan, ep } (can, moi: đang chọn; goi: đang gọi
-- bống; xoay: phao trong vòng xoáy; tap: cá tập của bước người mới; ep: quản trị ép loài để thử).
-- Trả { ok, ve, loai, cm } hoặc { ok: false, loi }.
create function public.bat_dau_cau(p_khu text, p_map text, p_nuoc text, p_dep boolean, p_phao jsonb, p_nc jsonb)
returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi;
  cfg jsonb := rieng.kt_dl('kinhTe');
  dsl jsonb := rieng.kt_dl('loai');
  can jsonb; moi jsonb; cs jsonb; g record; l jsonb; tap jsonb;
  v_loai text; troi text; cm integer; mu double precision; cap_can integer;
  ve uuid;
  so_ve integer; cuoi timestamptz;
begin
  r := rieng.kt_lay(p_khu);
  p_nc := rieng.kt_doi(p_nc);
  select count(*), max(v.bat_dau) into so_ve, cuoi from public.kt_ve v where v.nguoi = r.nguoi and v.bat_dau > now() - interval '60 seconds';
  if so_ve >= rieng.kt_so(cfg -> 'veMoiPhut', 10) or cuoi > now() - make_interval(secs => rieng.kt_so(cfg -> 'veCachGiay', 2)) then
    return rieng.kt_tra(r, 'cau', 'cham');
  end if;
  if not exists (select 1 from public.cho_ngoi c where c.nguoi = r.nguoi and c.khu = p_khu and c.map = p_map and c.het_han > now()) then
    return rieng.kt_tra(r, 'cau', 'khong-o-map', jsonb_build_object('map', p_map));
  end if;
  if not rieng.kt_mang(rieng.kt_dl('nuocMap') -> p_map) ? p_nuoc then
    return rieng.kt_tra(r, 'cau', 'nuoc-sai', jsonb_build_object('map', p_map, 'nuoc', p_nuoc));
  end if;
  can := rieng.kt_mon('can', p_nc ->> 'can');
  if can is null or not rieng.kt_mang(r.du -> 'canCo') ? (p_nc ->> 'can') then return rieng.kt_tra(r, 'cau', 'chua-co-can'); end if;
  if (select count(*) from public.kt_ca c where c.nguoi = r.nguoi and c.khu = r.khu and c.cho = 'gio') >= rieng.kt_so(r.du -> 'gioToiDa', 30) then
    return rieng.kt_tra(r, 'cau', 'gio-day');
  end if;
  -- vé cũ chưa xong thì bỏ
  update public.kt_ve v set xong = now(), kq = 'bo' where v.nguoi = r.nguoi and v.xong is null;
  moi := case when rieng.kt_so(r.du -> 'soMoi' -> (p_nc ->> 'moi')) > 0 then rieng.kt_mon('moi', p_nc ->> 'moi') end;
  cap_can := rieng.kt_so(r.du -> 'capCan' -> (can ->> 'id'), 1)::integer;
  cs := jsonb_build_object('hiemTroLen', rieng.kt_so(can -> 'hieuUng' -> 'hiemTroLen', 1) * rieng.kt_he_so_uong(r.du, 'hiemTroLen'),
    'racHiem', rieng.kt_so(can -> 'hieuUng' -> 'racHiem', 1));
  if coalesce((p_nc ->> 'tap')::boolean, false) and not coalesce((r.du ->> 'daTap')::boolean, false) then
    select q -> 'caTap' into tap from jsonb_each(rieng.kt_dl('npc')) n, jsonb_array_elements(rieng.kt_mang(n.value -> 'nhiemVu')) q
      where q ? 'caTap' limit 1;
    v_loai := tap ->> 'loai';
    r.du := r.du || '{"daTap": true}';
  elsif p_nc ? 'ep' and dsl ? (p_nc ->> 'ep') and exists (select 1 from rieng.quan_tri q where q.uid = r.nguoi) then
    v_loai := p_nc ->> 'ep';
  else
    select x.r, x.loai, x.troi into g from rieng.kt_gieo(r, p_map, p_nuoc, coalesce(p_dep, false), p_phao, p_nc, moi, cs) x;
    r := g.r; v_loai := g.loai; troi := g.troi;
  end if;
  if v_loai is null or not dsl ? v_loai then return rieng.kt_tra(rieng.kt_luu(r), 'cau', 'khong-co-ca'); end if;
  l := dsl -> v_loai;
  if jsonb_typeof(l -> 'cm') = 'array' and rieng.kt_so(l -> 'cm' -> 1) > 0 then
    mu := (case when rieng.kt_mang(rieng.kt_dl('conNuoc') -> 'song' -> p_map) ? p_nuoc
        then rieng.kt_so(rieng.kt_dl('conNuoc') -> 'pha' -> rieng.kt_pha_nuoc(rieng.kt_ms()) -> 'muCm', 1.8)
        else rieng.kt_so(rieng.kt_dl('hang') -> 'MU_CM', 1.8) end) * rieng.kt_he_so_uong(r.du, 'muCm');
    cm := rieng.kt_tron(rieng.kt_so(l -> 'cm' -> 0) + (rieng.kt_so(l -> 'cm' -> 1) - rieng.kt_so(l -> 'cm' -> 0)) * power(random(), mu));
  end if;
  insert into public.kt_ve (nguoi, khu, map, nuoc, loai, hiem, cm, moi, ngu_canh)
  values (r.nguoi, r.khu, p_map, p_nuoc, v_loai, l ->> 'hiem', cm, moi ->> 'id',
    p_nc || jsonb_build_object('dep', coalesce(p_dep, false), 'phao', p_phao, 'troi', troi, 'capCan', cap_can))
  returning kt_ve.id into ve;
  r := rieng.kt_luu(r);
  return jsonb_build_object('ok', true, 've', ve, 'loai', v_loai, 'cm', cm);
end;
$ham$;

-- Kết thúc vé: p_kq 'duoc' (cá lên), 'dut', 'song', 'huy-keo' (huỷ lúc đang kéo: mất mồi), 'huy' (huỷ trước khi cắn).
-- Trả { ok, s, loai, cm, lanDau, kyLuc, lenCap } hoặc { ok: false, loi, s }.
create function public.xong_cau(p_ve uuid, p_kq text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  v public.kt_ve;
  r public.kt_nguoi;
  cfg jsonb := rieng.kt_dl('kinhTe');
  l jsonb;
  giay double precision;
  lan_dau boolean := false; ky_luc boolean := false; len_cap boolean := false;
  cap0 integer;
  su_kien boolean;
begin
  select * into v from public.kt_ve x where x.id = p_ve and x.nguoi = auth.uid() for update;
  if not found then raise exception 've-sai' using errcode = '22023'; end if;
  r := rieng.kt_lay(v.khu);
  if p_kq is null or p_kq not in ('duoc', 'dut', 'song', 'huy', 'huy-keo') then return rieng.kt_tra(r, 'cau', 'kq-sai'); end if;
  if v.xong is not null then return rieng.kt_tra(r, 'cau', 've-da-dung', jsonb_build_object('ve', v.id, 'kq', v.kq)); end if;
  giay := extract(epoch from clock_timestamp() - v.bat_dau);
  if giay > rieng.kt_so(cfg -> 'veHetGiay', 180) then
    update public.kt_ve x set xong = now(), kq = 'het-han' where x.id = v.id;
    return rieng.kt_tra(r, 'cau', 've-het-han', jsonb_build_object('ve', v.id));
  end if;
  l := rieng.kt_dl('loai') -> v.loai;
  if p_kq = 'duoc' then
    if giay < rieng.kt_so(cfg -> 'toiThieuGiay' -> v.hiem, 1) then
      update public.kt_ve x set xong = now(), kq = 'som' where x.id = v.id;
      return rieng.kt_tra(r, 'cau', 'som', jsonb_build_object('ve', v.id, 'loai', v.loai, 'hiem', v.hiem, 'giay', round(giay::numeric, 2)));
    end if;
    if (select count(*) from public.kt_ca c where c.nguoi = r.nguoi and c.khu = r.khu and c.cho = 'gio') >= rieng.kt_so(r.du -> 'gioToiDa', 30) then
      update public.kt_ve x set xong = now(), kq = 'gio-day' where x.id = v.id;
      return rieng.kt_tra(r, 'cau', 'gio-day', jsonb_build_object('ve', v.id));
    end if;
    lan_dau := not rieng.kt_mang(r.du -> 'daMo') ? v.loai;
    ky_luc := v.cm is not null and not lan_dau and rieng.kt_so(r.du -> 'kyLuc' -> v.loai) < v.cm;
    insert into public.kt_ca (id, nguoi, khu, loai, cm, cho) values (v.id, r.nguoi, r.khu, v.loai, v.cm, 'gio');
    r.du := rieng.kt_them(r.du, 'daMo', v.loai);
    if lan_dau then r.du := rieng.kt_them(r.du, 'moiMo', v.loai); end if;
    if jsonb_array_length(rieng.kt_mang(r.du -> 'dotBien' -> v.loai)) = 0 then r.du := rieng.kt_dat(r.du, 'dotBien', v.loai, '["goc"]'); end if;
    if v.cm is not null and rieng.kt_so(r.du -> 'kyLuc' -> v.loai) < v.cm then r.du := rieng.kt_dat(r.du, 'kyLuc', v.loai, to_jsonb(v.cm)); end if;
    r.du := rieng.kt_cong(r.du, 'soCon', v.loai, 1);
    if v.moi is not null then r.du := rieng.kt_cong(r.du, 'soMoi', v.moi, -1); end if;
    -- bộ đếm danh hiệu (danh-hieu.js demCau): câu trong giờ sự kiện của map, câu cùng bạn (máy báo)
    su_kien := exists (select 1 from jsonb_array_elements(rieng.kt_dl('suKien')) sk where sk ->> 'map' = v.map and rieng.kt_sk_dang(sk, rieng.kt_ms()));
    if su_kien then r.du := rieng.kt_cong(r.du, 'demDanhHieu', 'suKien', 1); end if;
    if coalesce((v.ngu_canh ->> 'cungBan')::boolean, false) then r.du := rieng.kt_cong(r.du, 'demDanhHieu', 'cungBan', 1); end if;
    cap0 := r.cap;
    r := rieng.kt_cong_kn(r, rieng.kt_tron(rieng.kt_so(rieng.kt_dl('hang') -> 'KN_HIEM' -> v.hiem, 10) * rieng.kt_he_so_uong(r.du, 'kn')));
    len_cap := r.cap > cap0;
  elsif p_kq in ('dut', 'song', 'huy-keo') and v.moi is not null then
    r.du := rieng.kt_cong(r.du, 'soMoi', v.moi, -1);
  end if;
  update public.kt_ve x set xong = now(), kq = p_kq where x.id = v.id;
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'cau', true, 0, jsonb_build_object('kq', p_kq, 'loai', v.loai, 'hiem', v.hiem, 'cm', v.cm,
    'map', v.map, 'nuoc', v.nuoc, 'nhom', l ->> 'nhom', 'giay', round(giay::numeric, 2), 'lanDau', lan_dau, 'kyLuc', ky_luc,
    'troiDoi', v.ngu_canh ->> 'troi' is not null, 'suKien', su_kien));
  return rieng.kt_tra(r, 'cau', null, jsonb_build_object('loai', v.loai, 'cm', v.cm, 'lanDau', lan_dau, 'kyLuc', ky_luc, 'lenCap', len_cap));
end;
$ham$;

-- ---------- bán, thả ----------
-- Giá bán một con (gui-man.js giaBan): giá loài theo cm, Cá Chép x2, chợ phiên của NPC, sự kiện nhân xu của quản trị (chỉ khi bán
-- cho NPC).
create function rieng.kt_gia_ban(p_loai text, p_cm integer, p_npc text) returns bigint language plpgsql stable security definer set search_path = '' as $ham$
declare
  l jsonb := rieng.kt_dl('loai') -> p_loai;
  n jsonb := rieng.kt_dl('npc') -> p_npc;
  g double precision;
  ph jsonb; le jsonb := rieng.kt_dl('leHoi');
  ngay text := rieng.kt_ngay_lang();
  thu integer; tuan integer;
  qt jsonb := (select c.gia_tri from public.cau_hinh c where c.khoa = 'nhan_xu_ban');
  he double precision := 1;
begin
  g := rieng.kt_so(l -> 'gia');
  if jsonb_typeof(l -> 'cm') = 'array' and rieng.kt_so(l -> 'cm' -> 1) > 0 and p_cm is not null then
    g := rieng.kt_tron(rieng.kt_so(l -> 'gia') * (0.7 + (0.6 * (p_cm - rieng.kt_so(l -> 'cm' -> 0))) / (rieng.kt_so(l -> 'cm' -> 1) - rieng.kt_so(l -> 'cm' -> 0))) / 5) * 5;
  end if;
  if p_loai = 'ca-chep' then g := g * 2; end if;
  -- chợ phiên (lich-le.js phienCho): đúng thứ, nhóm theo tuần
  ph := n -> 'choPhien';
  if ph is not null then
    thu := extract(dow from ngay::date)::integer;
    if rieng.kt_mang(ph -> 'thu') @> to_jsonb(thu) then
      tuan := floor((extract(epoch from (ngay || 'T00:00:00Z')::timestamptz) / 86400 + 3) / 7)::integer;
      if rieng.kt_mang(ph -> 'nhom' -> (((tuan % jsonb_array_length(ph -> 'nhom')) + jsonb_array_length(ph -> 'nhom')) % jsonb_array_length(ph -> 'nhom')) -> 'loai') ? p_loai then
        he := rieng.kt_so(ph -> 'heSo', 1);
      end if;
    end if;
  end if;
  if p_npc is not null and qt is not null and (qt ->> 'den')::timestamptz > now() then
    he := he * least(5, greatest(1, rieng.kt_so(qt -> 'he_so', 1)));
  end if;
  return rieng.kt_tron(g * he);
end;
$ham$;
-- NPC bán/mua nhóm này (gui-man.js nguoiBan: NPC không có chợ thì là chợ Bà Năm)
create function rieng.kt_cho(p_npc text) returns jsonb language sql stable security definer set search_path = '' as $ham$
  select coalesce(rieng.kt_dl('npc') -> p_npc -> 'cho', rieng.kt_dl('npc') -> 'ba-nam' -> 'cho');
$ham$;

-- Bán các con p_ids trong giỏ cho NPC p_npc. Trả { ok, s, xu, soKhe, vatLieu }.
create function public.ban_ca(p_khu text, p_npc text, p_ids uuid[]) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  c record;
  tong bigint := 0; so_khe integer := 0; n integer := 0;
  kv jsonb := '{}'; l jsonb; k integer;
  ds jsonb := '[]';
begin
  if p_ids is null or cardinality(p_ids) = 0 or cardinality(p_ids) > 100 then return rieng.kt_tra(r, 'ban', 'ds-sai'); end if;
  if not rieng.kt_mang(rieng.kt_cho(p_npc) -> 'nhom') ? 'ban' then return rieng.kt_tra(r, 'ban', 'npc-khong-mua', jsonb_build_object('npc', p_npc)); end if;
  if (select count(*) from public.kt_ca x where x.id = any (p_ids) and x.nguoi = r.nguoi and x.khu = r.khu and x.cho = 'gio') <> cardinality(array(select distinct unnest(p_ids))) then
    return rieng.kt_tra(r, 'ban', 'ca-khong-co');
  end if;
  for c in select * from public.kt_ca x where x.id = any (p_ids) and x.nguoi = r.nguoi and x.khu = r.khu and x.cho = 'gio' for update loop
    tong := tong + rieng.kt_gia_ban(c.loai, c.cm, p_npc);
    n := n + 1;
    ds := ds || jsonb_build_array(jsonb_build_array(c.loai, c.cm));
    l := rieng.kt_dl('loai') -> c.loai;
    -- kỷ vật sinh vật khe nứt (gui-man.js kyVatBan)
    if l ->> 'nhom' = 'khe-nut' and l ->> 'kyVat' is not null then
      so_khe := so_khe + 1;
      k := case l ->> 'hiem' when 'quy' then 1 when 'huyen-thoai' then 2 when 'than-thoai' then 3 else 1 end;
      kv := kv || jsonb_build_object(l ->> 'kyVat', rieng.kt_so(kv -> (l ->> 'kyVat')) + k);
      r.du := rieng.kt_cong(r.du, 'vatLieu', l ->> 'kyVat', k);
    end if;
  end loop;
  delete from public.kt_ca x where x.id = any (p_ids) and x.nguoi = r.nguoi and x.khu = r.khu and x.cho = 'gio';
  r.xu := r.xu + tong;
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'ban', true, tong, jsonb_build_object('npc', p_npc, 'so', n, 'soKhe', so_khe, 'ca', ds));
  return rieng.kt_tra(r, 'ban', null, jsonb_build_object('xu', tong, 'soKhe', so_khe, 'vatLieu', kv));
end;
$ham$;

-- Thả các con p_ids trong giỏ: mỗi con +1 vảy cá.
create function public.tha_ca(p_khu text, p_ids uuid[]) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  n integer;
begin
  if p_ids is null or cardinality(p_ids) = 0 or cardinality(p_ids) > 100 then return rieng.kt_tra(r, 'tha', 'ds-sai'); end if;
  delete from public.kt_ca x where x.id = any (p_ids) and x.nguoi = r.nguoi and x.khu = r.khu and x.cho = 'gio';
  get diagnostics n = row_count;
  if n <> cardinality(array(select distinct unnest(p_ids))) then raise exception 'ca-khong-co' using errcode = '22023'; end if;
  r.du := rieng.kt_cong(r.du, 'vatLieu', 'vay-ca', n);
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'tha', true, 0, jsonb_build_object('so', n));
  return rieng.kt_tra(r, 'tha', null);
end;
$ham$;

-- ---------- mua ----------
-- Món NPC này bán được không (gui-man.js duocBan): đồ lễ chỉ đúng dịp; chiBan của nhóm thì chỉ món trong đó; mồi riêng chỉ ai ghi.
create function rieng.kt_duoc_ban(p_cho jsonb, p_nhom text, p_id text) returns boolean language sql stable security definer set search_path = '' as $ham$
  select rieng.kt_mang(p_cho -> 'nhom') ? p_nhom
    and (rieng.kt_dl('vp.do') -> p_id ->> 'le' is null or rieng.kt_dang_le(rieng.kt_dl('vp.do') -> p_id ->> 'le', null))
    and case when p_cho -> 'chiBan' -> p_nhom is not null then rieng.kt_mang(p_cho -> 'chiBan' -> p_nhom) ? p_id
      else not (p_nhom = 'moi' and coalesce((rieng.kt_mon('moi', p_id) ->> 'rieng')::boolean, false)) end;
$ham$;

-- Mua p_so mồi p_moi của NPC (từ 50 trở lên bớt 10%). Trả { ok, s, xu }.
create function public.mua_moi(p_khu text, p_npc text, p_moi text, p_so integer) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  m jsonb := rieng.kt_mon('moi', p_moi);
  tien bigint;
begin
  if m is null or p_so is null or p_so < 1 or p_so > 999 then return rieng.kt_tra(r, 'muaMoi', 'mon-sai'); end if;
  if not rieng.kt_duoc_ban(rieng.kt_cho(p_npc), 'moi', p_moi) then return rieng.kt_tra(r, 'muaMoi', 'npc-khong-ban', jsonb_build_object('npc', p_npc, 'moi', p_moi)); end if;
  if rieng.kt_so(m -> 'capMo', 1) > r.cap then return rieng.kt_tra(r, 'muaMoi', 'chua-du-cap'); end if;
  tien := rieng.kt_tron(rieng.kt_so(m -> 'gia') * p_so * (case when p_so >= 50 then 0.9 else 1 end));
  if r.xu < tien then return rieng.kt_tra(r, 'muaMoi', 'thieu-xu', jsonb_build_object('can', tien)); end if;
  r.xu := r.xu - tien;
  r.du := rieng.kt_cong(r.du, 'soMoi', p_moi, p_so);
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'muaMoi', true, -tien, jsonb_build_object('npc', p_npc, 'moi', p_moi, 'so', p_so));
  return rieng.kt_tra(r, 'muaMoi', null, jsonb_build_object('xu', tien));
end;
$ham$;

-- Mua cần hoặc skin cần p_id. Trả { ok, s, xu }.
create function public.mua_can(p_khu text, p_npc text, p_id text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  m jsonb := rieng.kt_mon('can', p_id);
  tap text := 'canCo';
begin
  if m is null then m := rieng.kt_mon('skin', p_id); tap := 'skinCo'; end if;
  if m is null or rieng.kt_so(m -> 'gia') <= 0 then return rieng.kt_tra(r, 'muaCan', 'mon-sai', jsonb_build_object('id', p_id)); end if;
  if not rieng.kt_mang(rieng.kt_cho(p_npc) -> 'nhom') ? 'can' then return rieng.kt_tra(r, 'muaCan', 'npc-khong-ban'); end if;
  if rieng.kt_mang(r.du -> tap) ? p_id then return rieng.kt_tra(r, 'muaCan', 'da-co'); end if;
  if rieng.kt_so(m -> 'capMo', 1) > r.cap then return rieng.kt_tra(r, 'muaCan', 'chua-du-cap'); end if;
  if r.xu < rieng.kt_so(m -> 'gia') then return rieng.kt_tra(r, 'muaCan', 'thieu-xu'); end if;
  r.xu := r.xu - rieng.kt_so(m -> 'gia')::bigint;
  r.du := rieng.kt_them(r.du, tap, p_id);
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'muaCan', true, -rieng.kt_so(m -> 'gia')::bigint, jsonb_build_object('npc', p_npc, 'id', p_id));
  return rieng.kt_tra(r, 'muaCan', null, jsonb_build_object('xu', rieng.kt_so(m -> 'gia')::bigint));
end;
$ham$;

-- Mua đồ mặc p_id (đồ phát hành, có giá, NPC bán món đó). Trả { ok, s, xu }.
create function public.mua_do(p_khu text, p_npc text, p_id text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  m jsonb := rieng.kt_dl('vp.do') -> p_id;
  gia bigint := rieng.kt_so(m -> 'gia')::bigint;
begin
  if m is null or gia <= 0 or m ->> 'phatHanh' = 'false' then return rieng.kt_tra(r, 'muaDo', 'mon-sai', jsonb_build_object('id', p_id)); end if;
  if not rieng.kt_duoc_ban(rieng.kt_cho(p_npc), 'do', p_id) then return rieng.kt_tra(r, 'muaDo', 'npc-khong-ban', jsonb_build_object('npc', p_npc, 'id', p_id)); end if;
  if rieng.kt_mang(r.du -> 'doCo') ? p_id then return rieng.kt_tra(r, 'muaDo', 'da-co'); end if;
  if r.xu < gia then return rieng.kt_tra(r, 'muaDo', 'thieu-xu'); end if;
  r.xu := r.xu - gia;
  r.du := rieng.kt_them(r.du, 'doCo', p_id);
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'muaDo', true, -gia, jsonb_build_object('npc', p_npc, 'id', p_id));
  return rieng.kt_tra(r, 'muaDo', null, jsonb_build_object('xu', gia));
end;
$ham$;

-- Nâng cần p_can một cấp (gui-man.js buocNangCan): luôn mất vảy cá, thành (máy chủ gieo theo `thanh`) thì mất xu và lên cấp.
-- Trả { ok, s, thanh, len }.
create function public.nang_can(p_khu text, p_can text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  m jsonb := rieng.kt_mon('can', p_can);
  n integer; xu bigint; vay bigint; thanh boolean;
begin
  if m is null or not rieng.kt_mang(r.du -> 'canCo') ? p_can or m -> 'nangCap' is null then return rieng.kt_tra(r, 'nangCan', 'mon-sai'); end if;
  n := rieng.kt_so(r.du -> 'capCan' -> p_can, 1)::integer;
  if n >= rieng.kt_so(m -> 'nangCap' -> 'toiDa', 1) then return rieng.kt_tra(r, 'nangCan', 'toi-da'); end if;
  xu := (rieng.kt_so(m -> 'nangCap' -> 'xu') * n)::bigint;
  vay := (rieng.kt_so(m -> 'nangCap' -> 'vayCa') * n)::bigint;
  if r.xu < xu then return rieng.kt_tra(r, 'nangCan', 'thieu-xu'); end if;
  if rieng.kt_so(r.du -> 'vatLieu' -> 'vay-ca') < vay then return rieng.kt_tra(r, 'nangCan', 'thieu-vay'); end if;
  r.du := rieng.kt_cong(r.du, 'vatLieu', 'vay-ca', -vay);
  thanh := random() < rieng.kt_so(m -> 'nangCap' -> 'thanh');
  if thanh then
    r.xu := r.xu - xu;
    r.du := rieng.kt_dat(r.du, 'capCan', p_can, to_jsonb(n + 1));
  end if;
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'nangCan', true, case when thanh then -xu else 0 end, jsonb_build_object('can', p_can, 'thanh', thanh, 'len', n + 1, 'vay', vay));
  return rieng.kt_tra(r, 'nangCan', null, jsonb_build_object('thanh', thanh, 'len', n + 1));
end;
$ham$;

-- ---------- quyền ----------
revoke all on all functions in schema rieng from public, anon, authenticated;
do $$
declare f text;
begin
  foreach f in array array['kt_vao(text)', 'bat_dau_cau(text,text,text,boolean,jsonb,jsonb)', 'xong_cau(uuid,text)',
    'ban_ca(text,text,uuid[])', 'tha_ca(text,uuid[])', 'mua_moi(text,text,text,integer)', 'mua_can(text,text,text)',
    'mua_do(text,text,text)', 'nang_can(text,text)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end;
$$;
