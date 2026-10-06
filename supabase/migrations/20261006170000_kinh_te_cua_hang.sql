-- Kinh tế máy chủ: quán nước, thú cưng, xe, đổi rác (tai-lieu/thiet-ke/kinh-te-may-chu.md mục 3).
-- Giá, quà, nết thú đọc từ kt_du_lieu (vp.doUong, vp.banDongHanh, vp.doAnThu, vp.xe, npc, kinhTe.thuNhat).
-- du.doUong = { id: hết hạn ms }; du.thuCung = { co, doAn, no: { id: hết no ms }, nhat: ms lần nhặt đồ cuối }; du.xe = { co }.
-- kt_anh đổi doUong, thuCung.no ra giây còn lại cho máy (20261006155000_kinh_te_anh.sql).

-- NPC p_npc có việc p_viec (khoá trong npc/du-lieu.json: quanNuoc, thuCung, xe, doiRac)
create or replace function rieng.kt_npc_co(p_npc text, p_viec text) returns boolean language sql stable security definer set search_path = '' as $ham$
  select coalesce(rieng.kt_dl('npc') -> p_npc ? p_viec, false);
$ham$;

-- ---------- quán nước ----------
-- Gọi một ly p_id ở quán của p_npc (quan-nuoc.js goi): ly đang có hạn thì không gọi lại. Trả { ok, s, xu }.
create or replace function public.goi_nuoc(p_khu text, p_npc text, p_id text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  d jsonb := rieng.kt_mon('doUong', p_id);
  t bigint := rieng.kt_ms();
  gia bigint := rieng.kt_so(d -> 'gia')::bigint;
  u jsonb;
begin
  if d is null or gia <= 0 or rieng.kt_so(d -> 'phut') <= 0 then return rieng.kt_tra(r, 'goiNuoc', 'mon-sai', jsonb_build_object('id', p_id)); end if;
  if not rieng.kt_npc_co(p_npc, 'quanNuoc') then return rieng.kt_tra(r, 'goiNuoc', 'npc-khong-ban', jsonb_build_object('npc', p_npc)); end if;
  -- bỏ ly đã hết hạn
  u := coalesce((select jsonb_object_agg(x.key, x.value) from jsonb_each(rieng.kt_doi(r.du -> 'doUong')) x where rieng.kt_so(x.value) > t), '{}');
  if u ? p_id then return rieng.kt_tra(r, 'goiNuoc', 'dang-uong', jsonb_build_object('id', p_id)); end if;
  if r.xu < gia then return rieng.kt_tra(r, 'goiNuoc', 'thieu-xu'); end if;
  r.xu := r.xu - gia;
  r.du := r.du || jsonb_build_object('doUong', u || jsonb_build_object(p_id, t + (rieng.kt_so(d -> 'phut') * 60000)::bigint));
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'goiNuoc', true, -gia, jsonb_build_object('npc', p_npc, 'id', p_id));
  return rieng.kt_tra(r, 'goiNuoc', null, jsonb_build_object('xu', gia));
end;
$ham$;

-- ---------- thú cưng ----------
-- Đón thú p_id ở tiệm của p_npc (thu-cung.js mua). Thú biết nhặt đồ đầu tiên: mốc nhặt bắt đầu lúc mua. Trả { ok, s, xu }.
create or replace function public.mua_thu(p_khu text, p_npc text, p_id text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  p jsonb := rieng.kt_mon('banDongHanh', p_id);
  tc jsonb := rieng.kt_doi(r.du -> 'thuCung');
  gia bigint := rieng.kt_so(p -> 'gia')::bigint;
begin
  if p is null or gia <= 0 then return rieng.kt_tra(r, 'muaThu', 'mon-sai', jsonb_build_object('id', p_id)); end if;
  if not rieng.kt_npc_co(p_npc, 'thuCung') then return rieng.kt_tra(r, 'muaThu', 'npc-khong-ban', jsonb_build_object('npc', p_npc)); end if;
  if rieng.kt_mang(tc -> 'co') ? p_id then return rieng.kt_tra(r, 'muaThu', 'da-co'); end if;
  if r.xu < gia then return rieng.kt_tra(r, 'muaThu', 'thieu-xu'); end if;
  r.xu := r.xu - gia;
  tc := tc || jsonb_build_object('co', rieng.kt_mang(tc -> 'co') || to_jsonb(p_id));
  if tc -> 'nhat' is null and rieng.kt_so(p -> 'net' -> 'giay') > 0 then tc := tc || jsonb_build_object('nhat', rieng.kt_ms()); end if;
  r.du := r.du || jsonb_build_object('thuCung', tc);
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'muaThu', true, -gia, jsonb_build_object('npc', p_npc, 'id', p_id));
  return rieng.kt_tra(r, 'muaThu', null, jsonb_build_object('xu', gia));
end;
$ham$;

-- Mua p_so (1..99) phần hạt ở tiệm của p_npc (thu-cung.js muaDoAn). Trả { ok, s, xu }.
create or replace function public.mua_hat(p_khu text, p_npc text, p_so integer) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  f jsonb := rieng.kt_dl('vp.doAnThu');
  tc jsonb := rieng.kt_doi(r.du -> 'thuCung');
  tien bigint;
begin
  if p_so is null or p_so < 1 or p_so > 99 or rieng.kt_so(f -> 'gia') <= 0 then return rieng.kt_tra(r, 'muaHat', 'mon-sai'); end if;
  if not rieng.kt_npc_co(p_npc, 'thuCung') then return rieng.kt_tra(r, 'muaHat', 'npc-khong-ban', jsonb_build_object('npc', p_npc)); end if;
  tien := (rieng.kt_so(f -> 'gia') * p_so)::bigint;
  if r.xu < tien then return rieng.kt_tra(r, 'muaHat', 'thieu-xu', jsonb_build_object('can', tien)); end if;
  r.xu := r.xu - tien;
  r.du := r.du || jsonb_build_object('thuCung', tc || jsonb_build_object('doAn', rieng.kt_so(tc -> 'doAn')::bigint + p_so));
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'muaHat', true, -tien, jsonb_build_object('npc', p_npc, 'so', p_so));
  return rieng.kt_tra(r, 'muaHat', null, jsonb_build_object('xu', tien));
end;
$ham$;

-- Cho thú p_id ăn một phần hạt (thu-cung.js choAn): no tới giờ máy chủ + giayNo; đang no thì không cho ăn. Trả { ok, s }.
create or replace function public.cho_an(p_khu text, p_id text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  tc jsonb := rieng.kt_doi(r.du -> 'thuCung');
  t bigint := rieng.kt_ms();
  n jsonb;
begin
  if not rieng.kt_mang(tc -> 'co') ? p_id then return rieng.kt_tra(r, 'choAn', 'chua-co', jsonb_build_object('id', p_id)); end if;
  n := coalesce((select jsonb_object_agg(x.key, x.value) from jsonb_each(rieng.kt_doi(tc -> 'no')) x where rieng.kt_so(x.value) > t), '{}');
  if n ? p_id then return rieng.kt_tra(r, 'choAn', 'con-no'); end if;
  if rieng.kt_so(tc -> 'doAn') < 1 then return rieng.kt_tra(r, 'choAn', 'het-hat'); end if;
  tc := tc || jsonb_build_object('doAn', rieng.kt_so(tc -> 'doAn')::bigint - 1,
    'no', n || jsonb_build_object(p_id, t + (rieng.kt_so(rieng.kt_dl('vp.doAnThu') -> 'giayNo') * 1000)::bigint));
  r.du := r.du || jsonb_build_object('thuCung', tc);
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'choAn', true, 0, jsonb_build_object('id', p_id));
  return rieng.kt_tra(r, 'choAn', null);
end;
$ham$;

-- Thú p_id đang dẫn nhặt đồ (thu-cung.js capNhat): số lượt = thời gian thật từ lần nhặt cuối / net.giay, tối đa kinhTe.thuNhat.toiDa
-- (một mốc chung mọi thú: đổi thú không nhặt nhanh hơn). Mỗi lượt máy chủ gieo theo xacSuat (no: xacSuatNo): mồi net.moi, vật
-- liệu net.vatLieu, hoặc (net.rac) một rác thường của map p_map hợp loại nước p_nuoc vào giỏ (giỏ đầy thì thôi).
-- Trả { ok, s, ds: [{ moi | vatLieu | rac: id }] }; chưa tới giờ: loi chua-toi-gio, con (giây còn).
create or replace function public.thu_nhat(p_khu text, p_id text, p_map text, p_nuoc text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  p jsonb := rieng.kt_mon('banDongHanh', p_id);
  cfg jsonb := rieng.kt_doi(rieng.kt_dl('kinhTe') -> 'thuNhat');
  tc jsonb := rieng.kt_doi(r.du -> 'thuCung');
  t bigint := rieng.kt_ms();
  giay_ms bigint := (rieng.kt_so(p -> 'net' -> 'giay') * 1000)::bigint;
  nhat bigint;
  n integer; i integer;
  xs double precision;
  ds jsonb := '[]';
  rac text[];
  id text;
  k uuid;
begin
  if p is null or giay_ms <= 0 then return rieng.kt_tra(r, 'thuNhat', 'mon-sai', jsonb_build_object('id', p_id)); end if;
  if not rieng.kt_mang(tc -> 'co') ? p_id then return rieng.kt_tra(r, 'thuNhat', 'chua-co', jsonb_build_object('id', p_id)); end if;
  if coalesce((p -> 'net' ->> 'rac')::boolean, false) then
    if not exists (select 1 from public.cho_ngoi c where c.nguoi = r.nguoi and c.khu = r.khu and c.map = p_map and c.het_han > now()) then
      return rieng.kt_tra(r, 'thuNhat', 'khong-o-map', jsonb_build_object('map', p_map));
    end if;
    rac := array(select l.key from jsonb_each(rieng.kt_dl('loai')) l where l.value ->> 'map' = p_map and l.value ->> 'hiem' = 'rac'
      and not coalesce((l.value ->> 'hiemHon')::boolean, false));
    -- luat-cau.js loaiTaiCho: loài kén nước chỉ ở loại nước đó; không loài nào hợp thì mọi rác của map
    if exists (select 1 from unnest(rac) x where coalesce(jsonb_typeof(rieng.kt_dl('loai') -> x -> 'nuoc'), '') <> 'array' or rieng.kt_dl('loai') -> x -> 'nuoc' ? p_nuoc) then
      rac := array(select x from unnest(rac) x where coalesce(jsonb_typeof(rieng.kt_dl('loai') -> x -> 'nuoc'), '') <> 'array' or rieng.kt_dl('loai') -> x -> 'nuoc' ? p_nuoc);
    end if;
  end if;
  nhat := coalesce(rieng.kt_so(tc -> 'nhat', null)::bigint, floor(extract(epoch from r.tao) * 1000)::bigint);
  -- saiGiay: máy đếm giờ chơi, gửi lệnh trễ hơn mốc máy chủ ghi một chút
  n := least(rieng.kt_so(cfg -> 'toiDa', 3)::integer, floor((t - nhat + rieng.kt_so(cfg -> 'saiGiay', 3) * 1000) / giay_ms::double precision)::integer);
  if n < 1 then
    return rieng.kt_tra(r, 'thuNhat', 'chua-toi-gio', jsonb_build_object('id', p_id, 'con', ceil((nhat + giay_ms - t) / 1000.0)));
  end if;
  xs := case when rieng.kt_so(tc -> 'no' -> p_id) > t then rieng.kt_so(p -> 'net' -> 'xacSuatNo') else rieng.kt_so(p -> 'net' -> 'xacSuat') end;
  for i in 1 .. n loop
    if random() >= xs then continue; end if;
    if p -> 'net' ->> 'moi' is not null then
      r.du := rieng.kt_cong(r.du, 'soMoi', p -> 'net' ->> 'moi', 1);
      ds := ds || jsonb_build_array(jsonb_build_object('moi', p -> 'net' ->> 'moi'));
    elsif p -> 'net' ->> 'vatLieu' is not null then
      r.du := rieng.kt_cong(r.du, 'vatLieu', p -> 'net' ->> 'vatLieu', 1);
      ds := ds || jsonb_build_array(jsonb_build_object('vatLieu', p -> 'net' ->> 'vatLieu'));
    elsif cardinality(rac) > 0 and (select count(*) from public.kt_ca c where c.nguoi = r.nguoi and c.khu = r.khu and c.cho = 'gio')
        < rieng.kt_so(r.du -> 'gioToiDa', 30) then
      id := rac[1 + floor(random() * cardinality(rac))::integer];
      k := gen_random_uuid();
      insert into public.kt_ca (id, nguoi, khu, loai, cm, cho, luc) values (k, r.nguoi, r.khu, id, null, 'gio', clock_timestamp());
      ds := ds || jsonb_build_array(jsonb_build_object('rac', id, 'k', k));
    end if;
  end loop;
  r.du := r.du || jsonb_build_object('thuCung', rieng.kt_doi(r.du -> 'thuCung')
    || jsonb_build_object('nhat', case when n >= rieng.kt_so(cfg -> 'toiDa', 3) then t else least(t, nhat + n * giay_ms) end));
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'thuNhat', true, 0, jsonb_build_object('id', p_id, 'luot', n, 'ds', ds, 'map', p_map));
  return rieng.kt_tra(r, 'thuNhat', null, jsonb_build_object('luot', n, 'ds', ds));
end;
$ham$;

-- Mèo p_id xin con cá p_ca (thu-cung.js khiCauDuoc): chỉ cá Thường trong nửa nhỏ của khoảng cỡ loài, còn trong giỏ. Trả { ok, s }.
create or replace function public.thu_xin_ca(p_khu text, p_id text, p_ca uuid) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  p jsonb := rieng.kt_mon('banDongHanh', p_id);
  c public.kt_ca;
  l jsonb;
begin
  if p is null or rieng.kt_so(p -> 'net' -> 'xinMoi') <= 0 then return rieng.kt_tra(r, 'thuXinCa', 'mon-sai', jsonb_build_object('id', p_id)); end if;
  if not rieng.kt_mang(r.du -> 'thuCung' -> 'co') ? p_id then return rieng.kt_tra(r, 'thuXinCa', 'chua-co', jsonb_build_object('id', p_id)); end if;
  select * into c from public.kt_ca x where x.id = p_ca and x.nguoi = r.nguoi and x.khu = r.khu and x.cho = 'gio' for update;
  if not found then return rieng.kt_tra(r, 'thuXinCa', 'ca-khong-co'); end if;
  l := rieng.kt_dl('loai') -> c.loai;
  if l ->> 'hiem' <> 'thuong' or c.cm is null or jsonb_typeof(l -> 'cm') <> 'array'
    or c.cm > (rieng.kt_so(l -> 'cm' -> 0) + rieng.kt_so(l -> 'cm' -> 1)) / 2 then
    return rieng.kt_tra(r, 'thuXinCa', 'ca-sai', jsonb_build_object('loai', c.loai, 'cm', c.cm));
  end if;
  delete from public.kt_ca x where x.id = c.id;
  perform rieng.kt_nk(r.nguoi, r.khu, 'thuXinCa', true, 0, jsonb_build_object('id', p_id, 'loai', c.loai, 'cm', c.cm));
  return rieng.kt_tra(r, 'thuXinCa', null);
end;
$ham$;

-- ---------- xe ----------
-- Mua xe p_id ở showroom của p_npc (xe.js mua). Trả { ok, s, xu }.
create or replace function public.mua_xe(p_khu text, p_npc text, p_id text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  x jsonb := rieng.kt_mon('xe', p_id);
  xe jsonb := rieng.kt_doi(r.du -> 'xe');
  gia bigint := rieng.kt_so(x -> 'gia')::bigint;
begin
  if x is null or gia <= 0 then return rieng.kt_tra(r, 'muaXe', 'mon-sai', jsonb_build_object('id', p_id)); end if;
  if not rieng.kt_npc_co(p_npc, 'xe') then return rieng.kt_tra(r, 'muaXe', 'npc-khong-ban', jsonb_build_object('npc', p_npc)); end if;
  if rieng.kt_mang(xe -> 'co') ? p_id then return rieng.kt_tra(r, 'muaXe', 'da-co'); end if;
  if r.xu < gia then return rieng.kt_tra(r, 'muaXe', 'thieu-xu'); end if;
  r.xu := r.xu - gia;
  r.du := r.du || jsonb_build_object('xe', xe || jsonb_build_object('co', rieng.kt_mang(xe -> 'co') || to_jsonb(p_id)));
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'muaXe', true, -gia, jsonb_build_object('npc', p_npc, 'id', p_id));
  return rieng.kt_tra(r, 'muaXe', null, jsonb_build_object('xu', gia));
end;
$ham$;

-- ---------- đổi rác ----------
-- Đổi các con rác thường p_ids trong giỏ cho p_npc (viec-npc.js doi): mỗi món máy chủ bốc một quà theo trọng số `ts` của
-- npc.doiRac.qua. Trả { ok, s, so, xu, moi: { id: số }, hiem }.
create or replace function public.doi_rac(p_khu text, p_npc text, p_ids uuid[]) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  qua jsonb := rieng.kt_mang(rieng.kt_dl('npc') -> p_npc -> 'doiRac' -> 'qua');
  ts double precision[];
  L jsonb := rieng.kt_dl('loai');
  n integer;
  i integer;
  q jsonb; m record;
  xu bigint := 0; moi jsonb := '{}'; hiem boolean := false;
begin
  if p_ids is null or cardinality(p_ids) = 0 or cardinality(p_ids) > 100 then return rieng.kt_tra(r, 'doiRac', 'ds-sai'); end if;
  if jsonb_array_length(qua) = 0 then return rieng.kt_tra(r, 'doiRac', 'npc-khong-doi', jsonb_build_object('npc', p_npc)); end if;
  n := cardinality(array(select distinct unnest(p_ids)));
  if (select count(*) from public.kt_ca x where x.id = any (p_ids) and x.nguoi = r.nguoi and x.khu = r.khu and x.cho = 'gio') <> n then
    return rieng.kt_tra(r, 'doiRac', 'ca-khong-co');
  end if;
  if exists (select 1 from public.kt_ca x where x.id = any (p_ids) and x.nguoi = r.nguoi and x.khu = r.khu
      and (L -> x.loai ->> 'hiem' is distinct from 'rac' or coalesce((L -> x.loai ->> 'hiemHon')::boolean, false))) then
    return rieng.kt_tra(r, 'doiRac', 'khong-doi-duoc');
  end if;
  ts := array(select rieng.kt_so(e -> 'ts') from jsonb_array_elements(qua) with ordinality u(e, k) order by k);
  for i in 1 .. n loop
    q := qua -> (rieng.kt_boc(ts) - 1);
    hiem := hiem or coalesce((q ->> 'hiem')::boolean, false);
    xu := xu + rieng.kt_so(q -> 'thuong' -> 'xu')::bigint;
    for m in select e.key, rieng.kt_so(e.value)::bigint so from jsonb_each(rieng.kt_doi(q -> 'thuong' -> 'moi')) e loop
      moi := moi || jsonb_build_object(m.key, rieng.kt_so(moi -> m.key)::bigint + m.so);
    end loop;
  end loop;
  delete from public.kt_ca x where x.id = any (p_ids) and x.nguoi = r.nguoi and x.khu = r.khu and x.cho = 'gio';
  r.xu := r.xu + xu;
  for m in select e.key, rieng.kt_so(e.value)::bigint so from jsonb_each(moi) e loop
    r.du := rieng.kt_cong(r.du, 'soMoi', m.key, m.so);
  end loop;
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'doiRac', true, xu, jsonb_build_object('npc', p_npc, 'so', n, 'moi', moi, 'hiem', hiem));
  return rieng.kt_tra(r, 'doiRac', null, jsonb_build_object('so', n, 'xu', xu, 'moi', moi, 'hiem', hiem));
end;
$ham$;

-- ---------- quyền ----------
revoke all on function rieng.kt_npc_co(text, text) from public, anon, authenticated;
do $$
declare f text;
begin
  foreach f in array array['goi_nuoc(text,text,text)', 'mua_thu(text,text,text)', 'mua_hat(text,text,integer)', 'cho_an(text,text)',
    'thu_nhat(text,text,text,text)', 'thu_xin_ca(text,text,uuid)', 'mua_xe(text,text,text)', 'doi_rac(text,text,uuid[])'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end;
$$;
