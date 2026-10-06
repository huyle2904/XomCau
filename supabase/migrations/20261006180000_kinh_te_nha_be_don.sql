-- Kinh tế máy chủ (tai-lieu/thiet-ke/kinh-te-may-chu.md): nhà, nội thất, bể cá, đơn bà Sáu.
-- du.nha = { cap } | null, du.noiThatCo = { id: số món đã mua } (kho = đã mua - đang bày, máy tự tính), du.beCa.bac, cá trong bể là
-- kt_ca cho 'be', du.donHang = { ngay, ds: [{ id, heSo, giao }], du } do máy chủ bốc.
-- Bày nội thất vẫn do máy ghi bảng nhà; kiem_nha chặn bày quá số đã mua, sai cấp nhà ở khu đã bật (xem ghi_nha).
-- Cần 20261006160000_kinh_te_viec.sql (rieng.kt_hom_nay, rieng.kt_thuong). Chạy lại được.

-- ---------- nhà ----------
-- Mua nhà cấp thấp nhất ở NPC bán nhóm 'nha' (cô Út). Trả { ok, s, xu }.
create or replace function public.mua_nha(p_khu text, p_npc text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  n jsonb := (select e from jsonb_array_elements(rieng.kt_dl('vp.nha')) e order by (e ->> 'cap')::integer limit 1);
  gia bigint := rieng.kt_so(n -> 'gia')::bigint;
begin
  if n is null then return rieng.kt_tra(r, 'muaNha', 'mon-sai'); end if;
  if not rieng.kt_mang(rieng.kt_cho(p_npc) -> 'nhom') ? 'nha' then return rieng.kt_tra(r, 'muaNha', 'npc-khong-ban', jsonb_build_object('npc', p_npc)); end if;
  if jsonb_typeof(r.du -> 'nha') = 'object' then return rieng.kt_tra(r, 'muaNha', 'da-co'); end if;
  if r.xu < gia then return rieng.kt_tra(r, 'muaNha', 'thieu-xu'); end if;
  r.xu := r.xu - gia;
  r.du := r.du || jsonb_build_object('nha', jsonb_build_object('cap', (n ->> 'cap')::integer), 'noiThatCo', rieng.kt_doi(r.du -> 'noiThatCo'));
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'muaNha', true, -gia, jsonb_build_object('npc', p_npc, 'cap', (n ->> 'cap')::integer));
  return rieng.kt_tra(r, 'muaNha', null, jsonb_build_object('xu', gia));
end;
$ham$;

-- Nâng nhà lên cấp kế. Trả { ok, s, xu, cap }.
create or replace function public.nang_nha(p_khu text, p_npc text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  cap integer := rieng.kt_so(r.du -> 'nha' -> 'cap', 0)::integer;
  n jsonb;
  gia bigint;
begin
  if not rieng.kt_mang(rieng.kt_cho(p_npc) -> 'nhom') ? 'nha' then return rieng.kt_tra(r, 'nangNha', 'npc-khong-ban', jsonb_build_object('npc', p_npc)); end if;
  if jsonb_typeof(r.du -> 'nha') is distinct from 'object' then return rieng.kt_tra(r, 'nangNha', 'chua-co-nha'); end if;
  n := (select e from jsonb_array_elements(rieng.kt_dl('vp.nha')) e where (e ->> 'cap')::integer = cap + 1);
  if n is null then return rieng.kt_tra(r, 'nangNha', 'toi-da'); end if;
  gia := rieng.kt_so(n -> 'gia')::bigint;
  if r.xu < gia then return rieng.kt_tra(r, 'nangNha', 'thieu-xu'); end if;
  r.xu := r.xu - gia;
  r.du := r.du || jsonb_build_object('nha', rieng.kt_doi(r.du -> 'nha') || jsonb_build_object('cap', cap + 1));
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'nangNha', true, -gia, jsonb_build_object('npc', p_npc, 'cap', cap + 1));
  return rieng.kt_tra(r, 'nangNha', null, jsonb_build_object('xu', gia, 'cap', cap + 1));
end;
$ham$;

-- Mua một món nội thất p_id (cất kho). Trả { ok, s, xu }.
create or replace function public.mua_noi_that(p_khu text, p_npc text, p_id text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  m jsonb := rieng.kt_mon('noiThat', p_id);
  gia bigint := rieng.kt_so(m -> 'gia')::bigint;
begin
  if m is null or gia <= 0 then return rieng.kt_tra(r, 'muaNoiThat', 'mon-sai', jsonb_build_object('id', p_id)); end if;
  if not rieng.kt_mang(rieng.kt_cho(p_npc) -> 'nhom') ? 'noiThat' then return rieng.kt_tra(r, 'muaNoiThat', 'npc-khong-ban', jsonb_build_object('npc', p_npc)); end if;
  if jsonb_typeof(r.du -> 'nha') is distinct from 'object' then return rieng.kt_tra(r, 'muaNoiThat', 'chua-co-nha'); end if;
  if rieng.kt_so(m -> 'capNha', 1) > rieng.kt_so(r.du -> 'nha' -> 'cap') then return rieng.kt_tra(r, 'muaNoiThat', 'nha-thap'); end if;
  if rieng.kt_so(r.du -> 'noiThatCo' -> p_id) >= rieng.kt_so(rieng.kt_dl('kinhTe') -> 'nhap' -> 'soToiDa', 999) then
    return rieng.kt_tra(r, 'muaNoiThat', 'toi-da');
  end if;
  if r.xu < gia then return rieng.kt_tra(r, 'muaNoiThat', 'thieu-xu'); end if;
  r.xu := r.xu - gia;
  r.du := rieng.kt_cong(r.du, 'noiThatCo', p_id, 1);
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'muaNoiThat', true, -gia, jsonb_build_object('npc', p_npc, 'id', p_id));
  return rieng.kt_tra(r, 'muaNoiThat', null, jsonb_build_object('xu', gia));
end;
$ham$;

-- Máy ở chế độ máy chủ ghi bảng nhà qua đây (không ghi thẳng): báo kiem_nha khu của lần ghi.
create or replace function public.ghi_nha(p_khu text, p_cap integer, p_noi_that jsonb, p_tv jsonb, p_quyen text)
returns void language plpgsql volatile security definer set search_path = '' as $ham$
begin
  if auth.uid() is null then raise exception 'can dang nhap' using errcode = '28000'; end if;
  if p_khu is null or p_khu not in ('thu', 'that') then raise exception 'nha khong hop le' using errcode = '22023'; end if;
  perform set_config('xom_cau.nha_khu', p_khu, true);
  insert into public.nha (uid, cap, noi_that, tv, quyen) values (auth.uid(), p_cap, coalesce(p_noi_that, '[]'), p_tv, coalesce(p_quyen, 'ban-be'))
  on conflict (uid) do update set cap = excluded.cap, noi_that = excluded.noi_that, tv = excluded.tv, quyen = excluded.quyen;
end;
$ham$;

-- Kiểm dòng nhà (bản 20261004120000_nha.sql) thêm kinh tế máy chủ. Bảng nhà không có cột khu (một nhà mỗi tài khoản), nên khu
-- để so là: khu ghi_nha báo nếu khu đó đã bật; không thì 'that' nếu 'that' đã bật; không thì không kiểm (bản main ở khu that ghi
-- thẳng bảng, kinh tế ở máy). Có khu để so thì chủ phải có dòng kt_nguoi ở khu đó, cấp nhà đúng du.nha.cap, mỗi món bày không quá
-- du.noiThatCo.
create or replace function public.kiem_nha()
returns trigger
language plpgsql
security definer
set search_path = ''
as $ham$
declare
  m jsonb;
  bay_gio double precision := extract(epoch from now()) * 1000;
  k text := nullif(current_setting('xom_cau.nha_khu', true), '');
  d jsonb;
  thua text;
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
  if k is null or not rieng.kt_bat(k) then k := case when rieng.kt_bat('that') then 'that' end; end if;
  if k is not null then
    select x.du into d from public.kt_nguoi x where x.nguoi = new.uid and x.khu = k;
    if not found or jsonb_typeof(d -> 'nha') is distinct from 'object' then raise exception 'nha chua mua' using errcode = '42501'; end if;
    if rieng.kt_so(d -> 'nha' -> 'cap')::integer <> new.cap then raise exception 'nha sai cap' using errcode = '42501'; end if;
    select y.id into thua from (select v ->> 'id' id, count(*) n from jsonb_array_elements(new.noi_that) v group by 1) y
      where y.n > rieng.kt_so(d -> 'noiThatCo' -> y.id) limit 1;
    if thua is not null then raise exception 'noi that chua mua: %', thua using errcode = '42501'; end if;
  end if;
  return new;
end;
$ham$;

-- ---------- bể cá ----------
-- Thả con p_id từ giỏ vào bể: không rác, có ảnh trong cảnh, bể chưa đầy theo bậc (vp.beCa.bac[].sucChua).
create or replace function public.tha_be(p_khu text, p_id uuid) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  c public.kt_ca;
  l jsonb;
  bac jsonb := rieng.kt_mang(rieng.kt_dl('vp.beCa') -> 'bac');
  suc integer;
begin
  select * into c from public.kt_ca x where x.id = p_id and x.nguoi = r.nguoi and x.khu = r.khu and x.cho = 'gio' for update;
  if not found then return rieng.kt_tra(r, 'thaBe', 'ca-khong-co', jsonb_build_object('id', p_id)); end if;
  l := rieng.kt_dl('loai') -> c.loai;
  if l is null or l ->> 'hiem' = 'rac' or not coalesce((l ->> 'anh')::boolean, false) then return rieng.kt_tra(r, 'thaBe', 'ca-khong-tha-be'); end if;
  suc := rieng.kt_so(bac -> least(rieng.kt_so(r.du -> 'beCa' -> 'bac')::integer, jsonb_array_length(bac) - 1) -> 'sucChua')::integer;
  if (select count(*) from public.kt_ca x where x.nguoi = r.nguoi and x.khu = r.khu and x.cho = 'be') >= suc then
    return rieng.kt_tra(r, 'thaBe', 'be-day');
  end if;
  update public.kt_ca x set cho = 'be' where x.id = c.id;
  perform rieng.kt_nk(r.nguoi, r.khu, 'thaBe', true, 0, jsonb_build_object('id', c.id, 'loai', c.loai, 'cm', c.cm));
  return rieng.kt_tra(r, 'thaBe', null);
end;
$ham$;

-- Đem con p_id từ bể ra giỏ (giỏ chưa đầy).
create or replace function public.ra_gio(p_khu text, p_id uuid) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  c public.kt_ca;
begin
  select * into c from public.kt_ca x where x.id = p_id and x.nguoi = r.nguoi and x.khu = r.khu and x.cho = 'be' for update;
  if not found then return rieng.kt_tra(r, 'raGio', 'ca-khong-co', jsonb_build_object('id', p_id)); end if;
  if (select count(*) from public.kt_ca x where x.nguoi = r.nguoi and x.khu = r.khu and x.cho = 'gio') >= rieng.kt_so(r.du -> 'gioToiDa', 30) then
    return rieng.kt_tra(r, 'raGio', 'gio-day');
  end if;
  update public.kt_ca x set cho = 'gio' where x.id = c.id;
  perform rieng.kt_nk(r.nguoi, r.khu, 'raGio', true, 0, jsonb_build_object('id', c.id, 'loai', c.loai, 'cm', c.cm));
  return rieng.kt_tra(r, 'raGio', null);
end;
$ham$;

-- Nâng bể lên bậc kế (giá vp.beCa.bac[bậc mới].xu). Trả { ok, s, xu }.
create or replace function public.nang_be(p_khu text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  bac integer := rieng.kt_so(r.du -> 'beCa' -> 'bac')::integer;
  ke jsonb := rieng.kt_mang(rieng.kt_dl('vp.beCa') -> 'bac') -> (bac + 1);
  gia bigint := rieng.kt_so(ke -> 'xu')::bigint;
begin
  if ke is null then return rieng.kt_tra(r, 'nangBe', 'toi-da'); end if;
  if r.xu < gia then return rieng.kt_tra(r, 'nangBe', 'thieu-xu'); end if;
  r.xu := r.xu - gia;
  r.du := r.du || jsonb_build_object('beCa', rieng.kt_doi(r.du -> 'beCa') || jsonb_build_object('bac', bac + 1));
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'nangBe', true, -gia, jsonb_build_object('bac', bac + 1));
  return rieng.kt_tra(r, 'nangBe', null, jsonb_build_object('xu', gia));
end;
$ham$;

-- ---------- đơn bà Sáu ----------
-- Đơn hôm nay (ngày việc rieng.kt_hom_nay); chưa có thì bốc như don-hang.js bocDon: loài của map đang mở (kinhTe.mapMo) đã tới
-- (du.mapDaDen) hoặc đang đứng (cho_ngoi), có ảnh, không chỉ ra trong sự kiện, bậc có trong datHang.bac (bốc theo trọng số, không
-- trùng), số con trong soCon, hệ số trong heSoGia bước 0,5. Trả { ok, s, don }.
create or replace function public.don_hom_nay(p_khu text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  ngay text := rieng.kt_hom_nay();
  d jsonb := rieng.kt_doi(r.du -> 'donHang');
  dh jsonb := (select n.value -> 'datHang' from jsonb_each(rieng.kt_dl('npc')) n where n.value ? 'datHang' limit 1);
  maps text[];
  ung jsonb[]; w double precision[];
  ds jsonb := '[]';
  so integer; buoc integer; i integer; j integer;
begin
  if d ->> 'ngay' = ngay or dh is null then return rieng.kt_tra(r, 'donHomNay', null, jsonb_build_object('don', d)); end if;
  maps := array(select x from jsonb_array_elements_text(rieng.kt_mang(rieng.kt_dl('kinhTe') -> 'mapMo')) x
    where rieng.kt_mang(r.du -> 'mapDaDen') ? x
      or exists (select 1 from public.cho_ngoi c where c.nguoi = r.nguoi and c.khu = r.khu and c.map = x and c.het_han > now()));
  ung := array(select l.value || jsonb_build_object('id', l.key) from jsonb_each(rieng.kt_dl('loai')) l
    where l.value ->> 'map' = any (maps) and rieng.kt_so(dh -> 'bac' -> (l.value ->> 'hiem')) > 0
      and coalesce((l.value ->> 'anh')::boolean, false) and not coalesce((l.value -> 'suKien' ->> 'chi')::boolean, false)
    order by l.key);
  so := rieng.kt_so(dh -> 'soCon' -> 0)::integer + floor(random() * (rieng.kt_so(dh -> 'soCon' -> 1) - rieng.kt_so(dh -> 'soCon' -> 0) + 1))::integer;
  buoc := rieng.kt_tron((rieng.kt_so(dh -> 'heSoGia' -> 1) - rieng.kt_so(dh -> 'heSoGia' -> 0)) / 0.5)::integer;
  for i in 1 .. so loop
    exit when coalesce(cardinality(ung), 0) = 0;
    w := array(select rieng.kt_so(dh -> 'bac' -> (e ->> 'hiem')) from unnest(ung) with ordinality u(e, n) order by n);
    j := rieng.kt_boc(w);
    ds := ds || jsonb_build_array(jsonb_build_object('id', ung[j] ->> 'id',
      'heSo', rieng.kt_so(dh -> 'heSoGia' -> 0) + 0.5 * floor(random() * (buoc + 1)), 'giao', false));
    ung := ung[1:j - 1] || ung[j + 1:];
  end loop;
  d := jsonb_build_object('ngay', ngay, 'ds', ds, 'du', false);
  r.du := r.du || jsonb_build_object('donHang', d);
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'donHomNay', true, 0, d);
  return rieng.kt_tra(r, 'donHomNay', null, jsonb_build_object('don', d));
end;
$ham$;

-- Giao con p_ca (trong giỏ) cho món thứ p_vi_tri (từ 0) của đơn hôm nay: trả giá chợ (không chợ phiên, không hệ số quản trị) nhân
-- heSo, tròn 5 xu (don-hang.js giaGiao); giao đủ đơn lần đầu thì thêm datHang.thuongDu. Trả { ok, s, xu, du }.
create or replace function public.giao_don(p_khu text, p_npc text, p_vi_tri integer, p_ca uuid) returns jsonb
language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  dh jsonb := rieng.kt_dl('npc') -> p_npc -> 'datHang';
  d jsonb := rieng.kt_doi(r.du -> 'donHang');
  mon jsonb;
  c public.kt_ca;
  xu bigint;
  xu0 bigint;
  du boolean := false;
begin
  if dh is null then return rieng.kt_tra(r, 'giaoDon', 'npc-khong-dat', jsonb_build_object('npc', p_npc)); end if;
  if d ->> 'ngay' is distinct from rieng.kt_hom_nay() then return rieng.kt_tra(r, 'giaoDon', 'don-cu'); end if;
  mon := case when p_vi_tri >= 0 then rieng.kt_mang(d -> 'ds') -> p_vi_tri end;
  if mon is null then return rieng.kt_tra(r, 'giaoDon', 'don-sai', jsonb_build_object('viTri', p_vi_tri)); end if;
  if coalesce((mon ->> 'giao')::boolean, false) then return rieng.kt_tra(r, 'giaoDon', 'da-giao', jsonb_build_object('viTri', p_vi_tri)); end if;
  select * into c from public.kt_ca x where x.id = p_ca and x.nguoi = r.nguoi and x.khu = r.khu and x.cho = 'gio' for update;
  if not found then return rieng.kt_tra(r, 'giaoDon', 'ca-khong-co', jsonb_build_object('id', p_ca)); end if;
  if c.loai <> mon ->> 'id' then return rieng.kt_tra(r, 'giaoDon', 'ca-sai', jsonb_build_object('can', mon ->> 'id', 'co', c.loai)); end if;
  xu := rieng.kt_tron(rieng.kt_gia_ban(c.loai, c.cm, null) * rieng.kt_so(mon -> 'heSo', 1) / 5) * 5;
  delete from public.kt_ca x where x.id = c.id;
  xu0 := r.xu;
  r.xu := r.xu + xu;
  d := jsonb_set(d, array['ds', p_vi_tri::text, 'giao'], 'true');
  if not coalesce((d ->> 'du')::boolean, false) and not exists (select 1 from jsonb_array_elements(d -> 'ds') e where not coalesce((e ->> 'giao')::boolean, false)) then
    du := true;
    d := d || '{"du": true}';
    r := rieng.kt_thuong(r, dh -> 'thuongDu');
  end if;
  r.du := r.du || jsonb_build_object('donHang', d);
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'giaoDon', true, r.xu - xu0, jsonb_build_object('npc', p_npc, 'viTri', p_vi_tri, 'loai', c.loai, 'cm', c.cm,
    'xu', xu, 'du', du));
  return rieng.kt_tra(r, 'giaoDon', null, jsonb_build_object('xu', xu, 'du', du));
end;
$ham$;

-- ---------- quyền ----------
do $$
declare f text;
begin
  foreach f in array array['mua_nha(text,text)', 'nang_nha(text,text)', 'mua_noi_that(text,text,text)',
    'ghi_nha(text,integer,jsonb,jsonb,text)', 'tha_be(text,uuid)', 'ra_gio(text,uuid)', 'nang_be(text)', 'don_hom_nay(text)',
    'giao_don(text,text,integer,uuid)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end;
$$;
