-- Kinh tế máy chủ: chọn loài nhanh hơn (hằng số đọc một lần mỗi lượt thay vì mỗi loài), kt_vao báo các khu đã bật.

drop function if exists rieng.kt_chon_loai(jsonb, jsonb, jsonb, boolean);
drop function if exists rieng.kt_w(jsonb, boolean);
drop function if exists rieng.kt_ts_bac(text, jsonb, jsonb, boolean);

-- trọng số một loài: gốc = (kén nước 4) x (hiemHon không phải rác: p_hh); loai = true thì nhân heSo
create function rieng.kt_w(l jsonb, loai boolean, p_hh double precision) returns double precision language sql immutable set search_path = '' as $ham$
  select (case when jsonb_typeof(l -> 'nuoc') = 'array' then 4 else 1 end)
    * (case when coalesce((l ->> 'hiemHon')::boolean, false) and l ->> 'hiem' <> 'rac' then p_hh else 1 end)
    * (case when loai then rieng.kt_so(l -> 'heSo', 1) else 1 end);
$ham$;
-- trọng số bậc: TRONG_SO x mồi x (Hiếm trở lên: hiemTroLen của cần) x (quăng đẹp, Khá trở lên: QUANG.hiemHon)
create function rieng.kt_ts_bac(b text, p_moi jsonb, p_can jsonb, p_dep boolean, h jsonb, bac text[]) returns double precision
language sql immutable set search_path = '' as $ham$
  select rieng.kt_so(h -> 'TRONG_SO' -> b) * rieng.kt_so(p_moi -> 'hiem' -> b, 1)
    * (case when array_position(bac, b) >= array_position(bac, 'hiem') then rieng.kt_so(p_can -> 'hiemTroLen', 1) else 1 end)
    * (case when p_dep and array_position(bac, b) >= array_position(bac, 'kha') then rieng.kt_so(h -> 'QUANG_HIEM_HON') else 1 end);
$ham$;

-- luat-cau.js chonLoai. ds: mảng { id, hiem, nuoc, hiemHon, heSo }; moi: dữ liệu mồi hoặc null; can: { hiemTroLen, racHiem }
create function rieng.kt_chon_loai(p_ds jsonb, p_moi jsonb, p_can jsonb, p_dep boolean) returns text
language plpgsql volatile security definer set search_path = '' as $ham$
declare
  h jsonb := rieng.kt_dl('hang');
  bac text[] := array(select jsonb_array_elements_text(h -> 'BAC_CA'));
  hh double precision := rieng.kt_so(h -> 'HIEM_HON');
  rac jsonb[]; ca jsonb[]; cadu jsonb[]; rac_th jsonb[]; trong jsonb[];
  thap text; b text;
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
  rac_th := array(select c from unnest(rac) c where not coalesce((c ->> 'hiemHon')::boolean, false));
  if cardinality(rac_th) > 0 then
    select sum(rieng.kt_w(c, true, hh)), sum(rieng.kt_w(c, false, hh)) into tong_l, tong_g from unnest(rac_th) c;
    p_thuong := (case when p_moi is not null then rieng.kt_so(p_moi -> 'rac') else rieng.kt_so(h -> 'TAY_KHONG_RAC') end)
      * coalesce(tong_l / nullif(tong_g, 0), 0);
  end if;
  w := array(select case when coalesce((c ->> 'hiemHon')::boolean, false)
      then rieng.kt_so(h -> 'RAC_HIEM') * rieng.kt_so(p_can -> 'racHiem', 1) * rieng.kt_so(c -> 'heSo', 1)
      else coalesce(p_thuong * rieng.kt_w(c, true, hh) / nullif(tong_l, 0), 0) end
    from unnest(rac) with ordinality u(c, n) order by n);
  p_rac := case when cardinality(ca) = 0 then 1 else coalesce((select sum(x) from unnest(w) x), 0) end;
  if cardinality(rac) > 0 and random() < p_rac then
    return rac[rieng.kt_boc(w)] ->> 'id';
  end if;
  co_bac := array(select x from unnest(bac) with ordinality u(x, n) where exists (select 1 from unnest(ca) c where c ->> 'hiem' = x) order by n);
  ts := array(select rieng.kt_ts_bac(x, p_moi, p_can, p_dep, h, bac) from unnest(co_bac) with ordinality u(x, n) order by n);
  for i in 1 .. cardinality(bac) loop
    b := bac[i];
    if not b = any (co_bac) then
      ts[array_position(co_bac, thap)] := ts[array_position(co_bac, thap)] + rieng.kt_ts_bac(b, p_moi, p_can, p_dep, h, bac);
    end if;
  end loop;
  for i in 1 .. cardinality(co_bac) loop
    select sum(rieng.kt_w(c, true, hh)), sum(rieng.kt_w(c, false, hh)) into tong_l, tong_g from unnest(ca) c where c ->> 'hiem' = co_bac[i];
    ts[i] := ts[i] * coalesce(tong_l / nullif(tong_g, 0), 0);
  end loop;
  b := co_bac[rieng.kt_boc(ts)];
  trong := array(select c from unnest(ca) with ordinality u(c, n) where c ->> 'hiem' = b order by n);
  w := array(select rieng.kt_w(c, true, hh) from unnest(trong) with ordinality u(c, n) order by n);
  return trong[rieng.kt_boc(w)] ->> 'id';
end;
$ham$;

-- Khu chưa bật: { bat: false }. Bật: { bat: true, s, nhap, khuBat } (khuBat: các khu đang bật; game chỉ bỏ phần kinh tế khỏi
-- ban_luu khi khu that đã bật, vì ban_luu dùng chung mọi khu).
create or replace function public.kt_vao(p_khu text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi;
  moi boolean;
begin
  if auth.uid() is null or not rieng.kt_bat(p_khu) then return jsonb_build_object('bat', false); end if;
  moi := not exists (select 1 from public.kt_nguoi k where k.nguoi = auth.uid() and k.khu = p_khu);
  r := rieng.kt_lay(p_khu);
  return jsonb_build_object('bat', true, 'nhap', moi and r.nhap is not null, 's', rieng.kt_anh(r), 'gio', rieng.kt_ms(),
    'khuBat', (select c.gia_tri -> 'khu' from public.cau_hinh c where c.khoa = 'kinh_te_may_chu'));
end;
$ham$;

revoke all on all functions in schema rieng from public, anon, authenticated;
