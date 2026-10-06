-- Kinh tế máy chủ: việc (nhiem-vu.js), danh hiệu (danh-hieu.js), mốc sổ cá, map đã đến, quà quản trị (tai-lieu/thiet-ke/kinh-te-may-chu.md).
-- Tiến độ việc đếm từ kt_nhat_ky (cau, ban, muaMoi) kể từ lúc bắt đầu bước hay ngày việc; việc chỉ có ở giao diện (noiChuyen,
-- moMan, dungKyVat) máy chủ tin máy nhưng mỗi thưởng một lần. Danh hiệu máy chủ tự xét trong kt_luu sau mỗi lệnh.
-- Trạng thái trong kt_nguoi.du: nguoiMoi, buoiDau, kheNut { buoc, tu: ms bắt đầu bước }; viecNgay { ngay, ds: [{ id, le? }] } (việc
-- đã nhận); soCaNhan { map: ['5', 'het'] }; danhHieuCo; mapDaDen.

-- ---------- ngày việc, thưởng ----------
-- Ngày việc 'YYYY-MM-DD' (nhiem-vu.js homNay): đổi lúc gioDoi giờ sáng giờ Việt Nam; số lấy từ kt_dl('viec').
create or replace function rieng.kt_hom_nay() returns text language sql stable security definer set search_path = '' as $ham$
  select to_char((now() at time zone 'UTC') + make_interval(hours => (rieng.kt_so(v -> 'gioVn') - rieng.kt_so(v -> 'gioDoi'))::integer), 'YYYY-MM-DD')
  from (select rieng.kt_dl('viec') v) x;
$ham$;
-- Lúc bắt đầu ngày việc hiện tại.
create or replace function rieng.kt_bat_dau_ngay() returns timestamptz language sql stable security definer set search_path = '' as $ham$
  select (rieng.kt_hom_nay() || ' 00:00:00+00')::timestamptz - make_interval(hours => (rieng.kt_so(v -> 'gioVn') - rieng.kt_so(v -> 'gioDoi'))::integer)
  from (select rieng.kt_dl('viec') v) x;
$ham$;
-- Lúc bắt đầu ngày làng hiện tại (kt_ngay_lang, việc lễ đổi lúc này).
create or replace function rieng.kt_bat_dau_ngay_lang() returns timestamptz language sql stable security definer set search_path = '' as $ham$
  select (rieng.kt_ngay_lang() || ' 00:00:00+00')::timestamptz - make_interval(hours => (rieng.kt_so(l -> 'muiGio') - rieng.kt_so(l -> 'gioDoi'))::integer)
  from (select rieng.kt_dl('leHoi') l) x;
$ham$;

-- Cộng gói thưởng như gui-man.js nhanThuong: { can, moi: { id: n }, vatLieu: { id: n }, xu, kn }; id không có trong dữ liệu thì bỏ.
-- Không ghi dòng, không ghi nhật ký: nơi gọi kt_luu, kt_nk.
create or replace function rieng.kt_thuong(r public.kt_nguoi, th jsonb) returns public.kt_nguoi
language plpgsql stable security definer set search_path = '' as $ham$
declare
  k record;
begin
  th := rieng.kt_doi(th);
  if th ->> 'can' is not null and rieng.kt_mon('can', th ->> 'can') is not null then r.du := rieng.kt_them(r.du, 'canCo', th ->> 'can'); end if;
  for k in select * from jsonb_each(rieng.kt_doi(th -> 'moi')) loop
    if rieng.kt_mon('moi', k.key) is not null then r.du := rieng.kt_cong(r.du, 'soMoi', k.key, greatest(0, rieng.kt_so(k.value))::bigint); end if;
  end loop;
  for k in select * from jsonb_each(rieng.kt_doi(th -> 'vatLieu')) loop
    if rieng.kt_mon('vatLieu', k.key) is not null then r.du := rieng.kt_cong(r.du, 'vatLieu', k.key, greatest(0, rieng.kt_so(k.value))::bigint); end if;
  end loop;
  r.xu := r.xu + greatest(0, rieng.kt_so(th -> 'xu'))::bigint;
  return rieng.kt_cong_kn(r, greatest(0, rieng.kt_so(th -> 'kn'))::bigint);
end;
$ham$;

-- ---------- danh hiệu, map đã đến (xét trong kt_luu) ----------
-- Loài khớp bộ lọc danh hiệu d (danh-hieu.js loaiKhop). p_mo: mảng map đang mở (chỉ loài của map đó) hoặc null.
create or replace function rieng.kt_loai_dh(d jsonb, p_id text, l jsonb, p_mo jsonb) returns boolean language sql immutable as $ham$
  select (p_mo is null or p_mo ? (l ->> 'map'))
    and (d ->> 'map' is null or l ->> 'map' = d ->> 'map')
    and (d ->> 'nuoc' is null or (case when jsonb_typeof(l -> 'nuoc') = 'array' then l -> 'nuoc' ? (d ->> 'nuoc') else l ->> 'nuoc' = d ->> 'nuoc' end))
    and (case when jsonb_typeof(d -> 'hiem') = 'array' then d -> 'hiem' ? (l ->> 'hiem') else l ->> 'hiem' is distinct from 'rac' end)
    and (jsonb_typeof(d -> 'loaiCa') is distinct from 'array' or d -> 'loaiCa' ? p_id);
$ham$;

-- Xét mọi danh hiệu chưa có (danh-hieu.js xet): đạt thì ghi, cộng thưởng, ghi nhật ký 'danhHieu'. Thêm map đang có chỗ ngồi
-- (cho_ngoi còn hạn) vào mapDaDen trước khi xét.
create or replace function rieng.kt_xet_danh_hieu(r public.kt_nguoi) returns public.kt_nguoi
language plpgsql volatile security definer set search_path = '' as $ham$
declare
  L jsonb := rieng.kt_dl('loai');
  mo jsonb := rieng.kt_mang(rieng.kt_dl('kinhTe') -> 'mapMo');
  nm jsonb := rieng.kt_dl('nuocMap');
  d jsonb; m text;
  dat boolean; so double precision;
  xu0 bigint;
begin
  for m in select distinct c.map from public.cho_ngoi c where c.nguoi = r.nguoi and c.khu = r.khu and c.het_han > now() loop
    if nm ? m then r.du := rieng.kt_them(r.du, 'mapDaDen', m); end if;
  end loop;
  for d in select e from jsonb_array_elements(rieng.kt_mang(rieng.kt_dl('vp.danhHieu'))) e loop
    if rieng.kt_mang(r.du -> 'danhHieuCo') ? (d ->> 'id') then continue; end if;
    so := rieng.kt_so(d -> 'so', 1);
    dat := case d ->> 'loai'
      when 'vao' then true
      -- sinh vật khe nứt không bắt buộc
      when 'moLoai' then (select count(*) > 0 and bool_and(rieng.kt_mang(r.du -> 'daMo') ? l.key) from jsonb_each(L) l
        where rieng.kt_loai_dh(d, l.key, l.value, mo) and l.value ->> 'nhom' is distinct from 'khe-nut')
      when 'denMap' then jsonb_array_length(mo) > 0 and rieng.kt_mang(r.du -> 'mapDaDen') @> mo
      when 'soCon' then coalesce((select sum(rieng.kt_so(r.du -> 'soCon' -> l.key)) from jsonb_each(L) l
        where rieng.kt_loai_dh(d, l.key, l.value, null)), 0) >= rieng.kt_so(d -> 'so', 1e18)
      when 'xu' then r.xu >= rieng.kt_so(d -> 'so', 1e18)
      when 'thiCau' then rieng.kt_so(r.du -> 'thiCau' -> 'thang') >= so
      when 'dem' then rieng.kt_so(r.du -> 'demDanhHieu' -> (d ->> 'dem')) >= so
      else false end;
    if not coalesce(dat, false) then continue; end if;
    r.du := rieng.kt_them(r.du, 'danhHieuCo', d ->> 'id');
    xu0 := r.xu;
    r := rieng.kt_thuong(r, d -> 'thuong');
    perform rieng.kt_nk(r.nguoi, r.khu, 'danhHieu', true, r.xu - xu0, jsonb_build_object('id', d ->> 'id', 'thuong', d -> 'thuong'));
  end loop;
  return r;
end;
$ham$;

-- Ghi dòng đã đổi (mọi lệnh đi qua đây trước khi trả); xét danh hiệu trước. Nơi gọi phải dùng dòng trả về (r := kt_luu(r)):
-- gọi lại với r cũ thì danh hiệu vừa đạt bị xét và thưởng lần nữa.
create or replace function rieng.kt_luu(r public.kt_nguoi) returns public.kt_nguoi language plpgsql volatile security definer set search_path = '' as $ham$
begin
  r := rieng.kt_xet_danh_hieu(r);
  update public.kt_nguoi k set xu = r.xu, cap = r.cap, kn = r.kn, kn_max = r.kn_max, du = r.du, cap_nhat = now()
  where k.nguoi = r.nguoi and k.khu = r.khu;
  return r;
end;
$ham$;

-- Vào map (vao_map, vao_nha... ghi cho_ngoi): ghi mapDaDen ngay để danh hiệu Dân Khắp Xóm không chờ lệnh kế.
create or replace function rieng.kt_den_map() returns trigger language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi;
begin
  if not rieng.kt_bat(new.khu) or not coalesce(rieng.kt_dl('nuocMap') ? new.map, false) then return null; end if;
  select * into r from public.kt_nguoi k where k.nguoi = new.nguoi and k.khu = new.khu for update;
  if not found or rieng.kt_mang(r.du -> 'mapDaDen') ? new.map then return null; end if;
  r.du := rieng.kt_them(r.du, 'mapDaDen', new.map);
  r := rieng.kt_luu(r);
  return null;
end;
$ham$;
drop trigger if exists kt_den_map on public.cho_ngoi;
create trigger kt_den_map after insert on public.cho_ngoi for each row execute function rieng.kt_den_map();

-- ---------- việc ----------
-- Bốc việc ngày (nhiem-vu.js bocViec): xáo kho việc 'ngay' bằng số giả ngẫu nhiên gieo theo ngày (FNV-1a, mulberry32 32 bit),
-- ưu tiên mỗi việc một NPC khác nhau. Trả mảng id.
create or replace function rieng.kt_imul(a bigint, b bigint) returns bigint language sql immutable as $ham$
  select ((a * (b & 65535)) + (((a * (b >> 16)) & 65535) << 16)) & 4294967295;
$ham$;
create or replace function rieng.kt_boc_viec(p_ngay text) returns text[] language plpgsql stable security definer set search_path = '' as $ham$
declare
  v jsonb := rieng.kt_dl('viec');
  so integer := rieng.kt_so(v -> 'soNgay', 3)::integer;
  h bigint := 2166136261;
  t bigint;
  i integer;
  kho jsonb[] := array(select e from jsonb_array_elements(v -> 'ds') with ordinality x(e, n) where e ->> 'loai' = 'ngay' order by n);
  ts double precision[] := '{}';
  xao jsonb[];
  chon text[] := '{}';
  npc text[] := '{}';
  e jsonb;
begin
  for i in 1 .. length(p_ngay) loop
    h := rieng.kt_imul(h # ascii(substr(p_ngay, i, 1)), 16777619);
  end loop;
  for i in 1 .. coalesce(cardinality(kho), 0) loop
    h := (h + 1831565813) & 4294967295;
    t := rieng.kt_imul(h # (h >> 15), h | 1);
    t := t # ((t + rieng.kt_imul(t # (t >> 7), t | 61)) & 4294967295);
    ts := ts || ((t # (t >> 14)) / 4294967296.0)::double precision;
  end loop;
  xao := array(select kho[n] from unnest(ts) with ordinality x(r, n) order by r, n);
  foreach e in array coalesce(xao, '{}') loop
    if cardinality(chon) < so and not (e ->> 'npc' = any (npc)) then chon := chon || (e ->> 'id'); npc := npc || (e ->> 'npc'); end if;
  end loop;
  foreach e in array coalesce(xao, '{}') loop
    if cardinality(chon) < so and not (e ->> 'id' = any (chon)) then chon := chon || (e ->> 'id'); end if;
  end loop;
  return chon;
end;
$ham$;

-- Tiến độ của điều kiện dk (nhiem-vu.js khop) đếm từ nhật ký thành công của người này kể từ p_tu: 'cauDuoc' (lệnh cau, kq duoc),
-- 'ban', 'muaMoi', 'buoc' keo (lượt câu có kéo: kq duoc, dut, song, huy-keo). Việc chỉ ở giao diện trả đủ số.
create or replace function rieng.kt_dem_viec(p_nguoi uuid, p_khu text, dk jsonb, p_tu timestamptz) returns bigint
language plpgsql stable security definer set search_path = '' as $ham$
declare
  su text := dk ->> 'su';
  bac jsonb := rieng.kt_dl('hang') -> 'BAC_CA';
  tu_bac integer;
begin
  if su in ('noiChuyen', 'moMan', 'dungKyVat') then return rieng.kt_so(dk -> 'so', 1)::bigint; end if;
  if su = 'buoc' then
    if dk ->> 'buoc' is distinct from 'keo' then return 0; end if;
    return (select count(*) from public.kt_nhat_ky x where x.nguoi = p_nguoi and x.khu = p_khu and x.luc >= p_tu and x.ok
      and x.lenh = 'cau' and x.du ->> 'kq' in ('duoc', 'dut', 'song', 'huy-keo'));
  end if;
  if su not in ('cauDuoc', 'ban', 'muaMoi') or dk ->> 'man' is not null or dk ->> 'buoc' is not null then return 0; end if;
  tu_bac := (select n from jsonb_array_elements_text(bac) with ordinality b(x, n) where x = dk ->> 'hiemTu');
  return coalesce((select sum(case when su = 'ban' and dk ->> 'nhom' is not null then rieng.kt_so(x.du -> 'soKhe')
      when dk ->> 'dem' = 'xu' then x.xu when dk ->> 'dem' = 'so' then rieng.kt_so(x.du -> 'so') else 1 end)
    from public.kt_nhat_ky x
    where x.nguoi = p_nguoi and x.khu = p_khu and x.luc >= p_tu and x.ok
      and x.lenh = case su when 'cauDuoc' then 'cau' else su end
      and (su <> 'cauDuoc' or x.du ->> 'kq' = 'duoc')
      and (dk ->> 'npc' is null or x.du ->> 'npc' = dk ->> 'npc')
      and (dk ->> 'map' is null or x.du ->> 'map' = dk ->> 'map')
      and (dk -> 'loaiCa' is null or coalesce(dk -> 'loaiCa' ? (x.du ->> 'loai'), false))
      and (dk -> 'nuoc' is null or coalesce(dk -> 'nuoc' ? (x.du ->> 'nuoc'), false))
      and (dk -> 'hiem' is null or coalesce(dk -> 'hiem' ? (x.du ->> 'hiem'), false))
      and (dk ->> 'hiemTu' is null or coalesce((select n from jsonb_array_elements_text(bac) with ordinality b(y, n) where y = x.du ->> 'hiem'), 0) >= coalesce(tu_bac, 1e9))
      and (not coalesce((dk ->> 'khongRac')::boolean, false) or x.du ->> 'hiem' is distinct from 'rac')
      and (not coalesce((dk ->> 'kyLuc')::boolean, false) or coalesce((x.du ->> 'kyLuc')::boolean, false))
      and (not coalesce((dk ->> 'lanDau')::boolean, false) or coalesce((x.du ->> 'lanDau')::boolean, false))
      and (not coalesce((dk ->> 'troiDoi')::boolean, false) or coalesce((x.du ->> 'troiDoi')::boolean, false))
      and (dk ->> 'nhom' is null or (case when su = 'ban' then rieng.kt_so(x.du -> 'soKhe') > 0 else x.du ->> 'nhom' = dk ->> 'nhom' end))), 0)::bigint;
end;
$ham$;

-- Các bước của một chuỗi ('nguoiMoi', 'buoiDau', 'kheNut') đúng thứ tự (kheNut bỏ bước `an`).
create or replace function rieng.kt_chuoi(p_loai text) returns jsonb[] language sql stable security definer set search_path = '' as $ham$
  select array(select e from jsonb_array_elements(rieng.kt_dl('viec') -> 'ds') with ordinality x(e, n)
    where e ->> 'loai' = p_loai and not coalesce((e ->> 'an')::boolean, false) order by n);
$ham$;

-- Xong chuỗi người mới: buổi đầu và khe nứt bắt đầu đếm từ lúc này (bước chưa có `tu`).
create or replace function rieng.kt_mo_chuoi_sau(du jsonb) returns jsonb language sql stable as $ham$
  select du || jsonb_build_object(
    'buoiDau', jsonb_build_object('buoc', 0) || rieng.kt_doi(du -> 'buoiDau') || case when du -> 'buoiDau' ? 'tu' then '{}'::jsonb else jsonb_build_object('tu', rieng.kt_ms()) end,
    'kheNut', jsonb_build_object('buoc', 0) || rieng.kt_doi(du -> 'kheNut') || case when du -> 'kheNut' ? 'tu' then '{}'::jsonb else jsonb_build_object('tu', rieng.kt_ms()) end);
$ham$;

-- Nhận thưởng một việc: p_loai 'nguoiMoi' | 'buoiDau' | 'kheNut' (bước đang làm của chuỗi, p_id phải đúng bước), 'ngay' (một trong
-- các việc hôm nay), 'le' (việc lễ đang diễn ra). Máy chủ đếm tiến độ từ nhật ký; đủ thì cộng thưởng (dữ liệu npc/du-lieu.json).
-- Trả { ok, s, dem, so, thuong } hoặc { ok: false, loi, s } (chua-xong thêm dem, so).
create or replace function public.nhan_viec(p_khu text, p_loai text, p_id text) returns jsonb
language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  v jsonb;
  ds jsonb[];
  st jsonb; vn jsonb;
  buoc integer;
  tu timestamptz;
  nl text; ngay text;
  dem bigint; so bigint;
  xu0 bigint;
begin
  select e into v from jsonb_array_elements(rieng.kt_dl('viec') -> 'ds') e where e ->> 'id' = p_id and e ->> 'loai' = p_loai limit 1;
  if v is null then return rieng.kt_tra(r, 'viec', 'viec-sai', jsonb_build_object('loai', p_loai, 'id', p_id)); end if;
  so := rieng.kt_so(v -> 'dieuKien' -> 'so', 1)::bigint;
  if p_loai in ('nguoiMoi', 'buoiDau', 'kheNut') then
    ds := rieng.kt_chuoi(p_loai);
    st := rieng.kt_doi(r.du -> p_loai);
    buoc := rieng.kt_so(st -> 'buoc')::integer;
    if buoc >= cardinality(ds) then return rieng.kt_tra(r, 'viec', 'nhan-roi', jsonb_build_object('id', p_id)); end if;
    if ds[buoc + 1] ->> 'id' <> p_id then return rieng.kt_tra(r, 'viec', 'sai-buoc', jsonb_build_object('id', p_id, 'buoc', buoc)); end if;
    if p_loai <> 'nguoiMoi' and rieng.kt_so(r.du -> 'nguoiMoi' -> 'buoc') < cardinality(rieng.kt_chuoi('nguoiMoi')) then
      return rieng.kt_tra(r, 'viec', 'chua-xong-huong-dan', jsonb_build_object('id', p_id));
    end if;
    tu := to_timestamp(rieng.kt_so(st -> 'tu') / 1000.0);
  elsif p_loai = 'ngay' then
    ngay := rieng.kt_hom_nay();
    if not p_id = any (rieng.kt_boc_viec(ngay)) then return rieng.kt_tra(r, 'viec', 'khong-phai-hom-nay', jsonb_build_object('id', p_id)); end if;
    tu := rieng.kt_bat_dau_ngay();
  elsif p_loai = 'le' then
    if not coalesce(rieng.kt_dang_le(v ->> 'le', v ->> 'dip'), false) then return rieng.kt_tra(r, 'viec', 'het-le', jsonb_build_object('id', p_id)); end if;
    tu := rieng.kt_bat_dau_ngay_lang();
  else
    return rieng.kt_tra(r, 'viec', 'viec-sai', jsonb_build_object('loai', p_loai, 'id', p_id));
  end if;
  if p_loai in ('ngay', 'le') then
    -- việc đã nhận hôm nay; sang ngày việc mới thì chỉ giữ việc lễ của ngày lễ đang có (nhiem-vu.js kiemNgay)
    ngay := rieng.kt_hom_nay();
    nl := rieng.kt_ngay_lang();
    vn := rieng.kt_doi(r.du -> 'viecNgay');
    if vn ->> 'ngay' is distinct from ngay then
      vn := jsonb_build_object('ngay', ngay, 'ds', coalesce((select jsonb_agg(e) from jsonb_array_elements(rieng.kt_mang(vn -> 'ds')) e where e ->> 'le' = nl), '[]'));
    end if;
    if exists (select 1 from jsonb_array_elements(rieng.kt_mang(vn -> 'ds')) e
      where e ->> 'id' = p_id and (p_loai = 'ngay' or e ->> 'le' = nl)) then
      return rieng.kt_tra(r, 'viec', 'nhan-roi', jsonb_build_object('id', p_id));
    end if;
  end if;
  dem := rieng.kt_dem_viec(r.nguoi, r.khu, v -> 'dieuKien', tu);
  -- kt_tra không trả phần thêm khi từ chối: nối dem, so để máy chỉnh tiến độ theo máy chủ
  if dem < so then return rieng.kt_tra(r, 'viec', 'chua-xong', jsonb_build_object('id', p_id, 'dem', dem, 'so', so)) || jsonb_build_object('dem', dem, 'so', so); end if;
  xu0 := r.xu;
  r := rieng.kt_thuong(r, v -> 'thuong');
  if p_loai in ('nguoiMoi', 'buoiDau', 'kheNut') then
    r.du := r.du || jsonb_build_object(p_loai, jsonb_build_object('buoc', buoc + 1, 'tu', rieng.kt_ms()));
    if p_loai = 'nguoiMoi' and buoc + 1 >= cardinality(ds) then r.du := rieng.kt_mo_chuoi_sau(r.du); end if;
  else
    r.du := r.du || jsonb_build_object('viecNgay', vn || jsonb_build_object('ds', rieng.kt_mang(vn -> 'ds')
      || case when p_loai = 'le' then jsonb_build_object('id', p_id, 'le', nl) else jsonb_build_object('id', p_id) end));
  end if;
  if v ->> 'danhHieuDem' is not null then r.du := rieng.kt_cong(r.du, 'demDanhHieu', v ->> 'danhHieuDem', 1); end if;
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'viec', true, r.xu - xu0, jsonb_build_object('loai', p_loai, 'id', p_id, 'dem', dem));
  return rieng.kt_tra(r, 'viec', null, jsonb_build_object('dem', dem, 'so', so, 'thuong', v -> 'thuong'));
end;
$ham$;

-- Bỏ qua chuỗi người mới (nhiem-vu.js boQua): nhận cần và mồi của các bước còn lại, bỏ xu và kinh nghiệm.
create or replace function public.bo_qua_huong_dan(p_khu text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  ds jsonb[] := rieng.kt_chuoi('nguoiMoi');
  buoc integer := rieng.kt_so(r.du -> 'nguoiMoi' -> 'buoc')::integer;
  th jsonb := '{"moi": {}}';
  i integer; k record;
begin
  if buoc >= cardinality(ds) then return rieng.kt_tra(r, 'boQua', 'da-xong'); end if;
  for i in buoc + 1 .. cardinality(ds) loop
    if ds[i] -> 'thuong' ->> 'can' is not null then th := th || jsonb_build_object('can', ds[i] -> 'thuong' ->> 'can'); end if;
    for k in select * from jsonb_each(rieng.kt_doi(ds[i] -> 'thuong' -> 'moi')) loop
      th := jsonb_set(th, array['moi', k.key], to_jsonb(rieng.kt_so(th -> 'moi' -> k.key) + rieng.kt_so(k.value)));
    end loop;
  end loop;
  r := rieng.kt_thuong(r, th);
  r.du := rieng.kt_mo_chuoi_sau(r.du || jsonb_build_object('nguoiMoi', jsonb_build_object('buoc', cardinality(ds), 'tu', rieng.kt_ms())));
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'boQua', true, 0, jsonb_build_object('tuBuoc', buoc, 'thuong', th));
  return rieng.kt_tra(r, 'boQua', null, jsonb_build_object('thuong', th));
end;
$ham$;

-- Nhận quà mốc sổ cá (gui-man.js nhanSoCa): mốc p_moc ('5', 'het') của vp.thuongSoCa[p_map], đủ số loài đã mở của map, mỗi mốc một lần.
create or replace function public.nhan_so_ca(p_khu text, p_map text, p_moc text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  m jsonb;
  tong integer; dem integer; can integer;
  xu0 bigint;
begin
  select e into m from jsonb_array_elements(rieng.kt_mang(rieng.kt_dl('vp.thuongSoCa') -> p_map)) e where e ->> 'so' = p_moc limit 1;
  if m is null then return rieng.kt_tra(r, 'soCa', 'moc-sai', jsonb_build_object('map', p_map, 'moc', p_moc)); end if;
  if rieng.kt_mang(r.du -> 'soCaNhan' -> p_map) ? p_moc then return rieng.kt_tra(r, 'soCa', 'nhan-roi', jsonb_build_object('map', p_map, 'moc', p_moc)); end if;
  select count(*), count(*) filter (where rieng.kt_mang(r.du -> 'daMo') ? l.key) into tong, dem
    from jsonb_each(rieng.kt_dl('loai')) l where l.value ->> 'map' = p_map;
  can := case when p_moc = 'het' then tong else least(rieng.kt_so(m -> 'so')::integer, tong) end;
  if dem < can then return rieng.kt_tra(r, 'soCa', 'chua-xong', jsonb_build_object('map', p_map, 'moc', p_moc, 'dem', dem, 'so', can)) || jsonb_build_object('dem', dem, 'so', can); end if;
  xu0 := r.xu;
  r := rieng.kt_thuong(r, m -> 'thuong');
  r.du := r.du || jsonb_build_object('soCaNhan', rieng.kt_doi(r.du -> 'soCaNhan')
    || jsonb_build_object(p_map, rieng.kt_mang(r.du -> 'soCaNhan' -> p_map) || to_jsonb(p_moc)));
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'soCa', true, r.xu - xu0, jsonb_build_object('map', p_map, 'moc', p_moc));
  return rieng.kt_tra(r, 'soCa', null, jsonb_build_object('thuong', m -> 'thuong'));
end;
$ham$;

-- ---------- quà quản trị ----------
-- Như nhan_qua() (quan_tri.sql) nhưng ở khu đã bật cộng xu, mồi, vật liệu, đồ thẳng vào kinh tế máy chủ (cùng trần qua-tang.js:
-- xu tới 1.000.000, mỗi món tới 9.999, đồ phát hành). Khu chưa bật: trả như nhan_qua(). Trả { ok, qua, khoa, s? }.
create or replace function public.nhan_qua(p_khu text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  u uuid := auth.uid();
  r public.kt_nguoi;
  v_qua jsonb; v_khoa jsonb;
  q jsonb; n jsonb; th jsonb; k record;
  xu0 bigint;
begin
  if u is null or not rieng.kt_bat(p_khu) then return public.nhan_qua() || '{"ok": true}'; end if;
  r := rieng.kt_lay(p_khu);
  with moi as (
    insert into rieng.qua_da_nhan (qua, uid)
    select x.id, u from rieng.qua_tang x
    where (x.uid = u or x.uid is null) and (x.het_han is null or x.het_han > now())
    on conflict do nothing
    returning qua
  )
  select coalesce(jsonb_agg(jsonb_build_object('id', x.id, 'noi_dung', x.noi_dung, 'loi_nhan', x.loi_nhan) order by x.id), '[]'::jsonb)
    into v_qua from moi join rieng.qua_tang x on x.id = moi.qua;
  select jsonb_build_object('ly_do', k2.ly_do, 'den_luc', k2.den_luc) into v_khoa
    from rieng.khoa k2 where k2.uid = u and (k2.den_luc is null or k2.den_luc > now());
  if jsonb_array_length(v_qua) = 0 then return jsonb_build_object('ok', true, 'qua', v_qua, 'khoa', v_khoa); end if;
  for q in select jsonb_array_elements(v_qua) loop
    n := rieng.kt_doi(q -> 'noi_dung');
    th := jsonb_build_object('xu', least(1000000, greatest(0, floor(rieng.kt_so(n -> 'xu')))), 'moi', '{}'::jsonb, 'vatLieu', '{}'::jsonb);
    for k in select * from jsonb_each(rieng.kt_doi(n -> 'moi')) loop
      th := jsonb_set(th, array['moi', k.key], to_jsonb(least(9999, greatest(0, floor(rieng.kt_so(k.value))))));
    end loop;
    for k in select * from jsonb_each(rieng.kt_doi(n -> 'vatLieu')) loop
      th := jsonb_set(th, array['vatLieu', k.key], to_jsonb(least(9999, greatest(0, floor(rieng.kt_so(k.value))))));
    end loop;
    xu0 := r.xu;
    r := rieng.kt_thuong(r, th);
    for k in select x.value #>> '{}' id from jsonb_array_elements(rieng.kt_mang(n -> 'do')) x loop
      if rieng.kt_dl('vp.do') ? k.id and rieng.kt_dl('vp.do') -> k.id ->> 'phatHanh' is distinct from 'false' then
        r.du := rieng.kt_them(r.du, 'doCo', k.id);
      end if;
    end loop;
    perform rieng.kt_nk(r.nguoi, r.khu, 'qua', true, r.xu - xu0, jsonb_build_object('qua', q -> 'id', 'noi_dung', n));
  end loop;
  r := rieng.kt_luu(r);
  return rieng.kt_tra(r, 'qua', null, jsonb_build_object('qua', v_qua, 'khoa', v_khoa));
end;
$ham$;

-- ---------- sửa dòng đã nhập ----------
-- Bản lưu cũ chưa có chuỗi người mới (nhiem-vu.js ket banLuuCu) là người chơi cũ: coi như xong hướng dẫn.
update public.kt_nguoi k set du = rieng.kt_mo_chuoi_sau(k.du || jsonb_build_object('nguoiMoi',
    jsonb_build_object('buoc', cardinality(rieng.kt_chuoi('nguoiMoi')), 'tu', rieng.kt_ms())))
where k.nhap -> 'goc' is not null and not (k.nhap -> 'goc' ? 'nguoiMoi')
  and rieng.kt_so(k.du -> 'nguoiMoi' -> 'buoc') < cardinality(rieng.kt_chuoi('nguoiMoi'));

-- ---------- quyền ----------
revoke all on all functions in schema rieng from public, anon, authenticated;
do $$
declare f text;
begin
  foreach f in array array['nhan_viec(text,text,text)', 'bo_qua_huong_dan(text)', 'nhan_so_ca(text,text,text)', 'nhan_qua(text)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end;
$$;
