-- Kinh tế máy chủ (tai-lieu/thiet-ke/kinh-te-may-chu.md): Thi câu Hồ Son, Cá to hôm nay, loa toàn xóm, thẻ Kinh tế của trang
-- Quản trị. Khu đã bật: xong_cau ghi điểm thi (kt_thi_cau) và kỷ lục cá to (ca_to_nhat); máy chỉ đọc bảng thi
-- (bang_thi_cau) và nhận thưởng (nhan_thuong_thi, máy chủ xếp hạng, trả một lần). Người câu giả của bảng thi do máy chủ sinh
-- theo băm của vòng nên ai xem cũng một bảng. Chạy lại được.

-- ---------- bảng ----------
-- Điểm thi: mỗi người mỗi vòng một dòng, giữ con nặng nhất. vong, luc: ms từ 1970 (giờ máy chủ).
create table if not exists public.kt_thi_cau (
  khu text not null,
  map text not null,
  vong bigint not null,
  nguoi uuid not null references auth.users (id) on delete cascade,
  ten text not null,
  gam bigint not null,
  cm integer not null,
  loai text not null,
  luc bigint not null,
  nhan timestamptz, -- lúc nhận thưởng
  hang integer,
  primary key (khu, map, vong, nguoi)
);
alter table public.kt_thi_cau enable row level security;
revoke all on table public.kt_thi_cau from public, anon, authenticated;

-- Lịch thử ở khu thu (như ?suKien=<id>:<giây> của su-kien.js): vòng dài `giay`, lặp mỗi giay + 30 giây, tới `het`. Chỉ ghi
-- bằng SQL (không ai trong game ghi được), nên người chơi không tự mở vòng thi được.
create table if not exists public.kt_thu_su_kien (
  khu text not null check (khu = 'thu'),
  su_kien text not null,
  giay integer not null check (giay between 30 and 3600),
  het timestamptz not null,
  primary key (khu, su_kien)
);
alter table public.kt_thu_su_kien enable row level security;
revoke all on table public.kt_thu_su_kien from public, anon, authenticated;

select cron.schedule('xom-cau-kt-thi-don', '25 18 * * *',
  $$delete from public.kt_thi_cau where vong < floor(extract(epoch from now()) * 1000)::bigint - 172800000$$);

-- ---------- tiện ích thi ----------
-- số trong [0, 1) từ chuỗi (md5), cho người câu giả
create or replace function rieng.kt_bam(p text) returns double precision language sql immutable set search_path = '' as $ham$
  select ('x' || substr(md5(p), 1, 8))::bit(32)::bigint / 4294967296.0;
$ham$;

-- lịch một sự kiện ở khu (su-kien.js lich): lịch thử của kt_thu_su_kien nếu còn hạn, không thì lịch thật
create or replace function rieng.kt_lich_thi(p_khu text, p_sk jsonb, out chu_ky bigint, out keo bigint, out lech bigint)
language sql stable security definer set search_path = '' as $ham$
  select coalesce(e.giay * 1000 + 30000, (rieng.kt_so(p_sk -> 'chuKyPhut') * 60000)::bigint),
    coalesce(e.giay * 1000, (rieng.kt_so(p_sk -> 'keoDaiGiay') * 1000)::bigint),
    case when e.giay is null then (rieng.kt_so(p_sk -> 'lechPhut') * 60000)::bigint else 0 end
  from (select 1) x
  left join public.kt_thu_su_kien e on e.khu = p_khu and e.su_kien = p_sk ->> 'id' and e.het > now();
$ham$;

-- sự kiện thi của map (sự kiện có `thi`)
create or replace function rieng.kt_sk_thi(p_map text) returns jsonb language sql stable security definer set search_path = '' as $ham$
  select e from jsonb_array_elements(rieng.kt_dl('suKien')) e where e ->> 'map' = p_map and e -> 'thi' is not null limit 1;
$ham$;

-- vòng (ms bắt đầu) gần nhất đã mở tới lúc p_t
create or replace function rieng.kt_vong_thi(p_khu text, p_sk jsonb, p_t bigint) returns bigint
language sql stable security definer set search_path = '' as $ham$
  select floor((p_t - l.lech)::numeric / l.chu_ky)::bigint * l.chu_ky + l.lech from rieng.kt_lich_thi(p_khu, p_sk) l;
$ham$;

-- tên công khai của người chơi
create or replace function rieng.kt_ten(p_nguoi uuid) returns text language sql stable security definer set search_path = '' as $ham$
  select public.sach_ten((select h.ten from public.ho_so_cong_khai h where h.nguoi = p_nguoi));
$ham$;

-- Người câu giả của một vòng: thi.nguoiGia.so người, mỗi người 0..caToiDa con cá thi, lúc và cm băm từ khu, map, vòng (cm như
-- cau-ca.js layCa: min + (max - min) x u^MU_CM). Trả con nặng nhất đã câu tới lúc p_den của mỗi người.
create or replace function rieng.kt_thi_gia(p_khu text, p_sk jsonb, p_vong bigint, p_keo bigint, p_den bigint)
returns table (gia integer, gam bigint, cm integer, luc bigint)
language sql stable security definer set search_path = '' as $ham$
  with cfg as (
    select greatest(0, rieng.kt_so(p_sk -> 'thi' -> 'nguoiGia' -> 'so'))::integer so_nguoi,
      greatest(0, rieng.kt_so(p_sk -> 'thi' -> 'nguoiGia' -> 'caToiDa'))::integer ca_toi_da,
      rieng.kt_so(rieng.kt_dl('hang') -> 'MU_CM', 1.8) mu,
      rieng.kt_mang(p_sk -> 'thi' -> 'loai') loai,
      rieng.kt_so(p_sk -> 'thi' -> 'canNang' -> 'a') a, rieng.kt_so(p_sk -> 'thi' -> 'canNang' -> 'b') b,
      concat_ws(':', p_khu, p_sk ->> 'id', p_vong) mam
  ), ca as (
    select i, j, c.a, c.b,
      p_vong + floor(rieng.kt_bam(c.mam || ':t:' || i || ':' || j) * p_keo)::bigint t,
      rieng.kt_dl('loai') -> (c.loai ->> floor(rieng.kt_bam(c.mam || ':l:' || i || ':' || j) * jsonb_array_length(c.loai))::integer) l,
      power(rieng.kt_bam(c.mam || ':c:' || i || ':' || j), c.mu) u
    from cfg c, generate_series(1, c.so_nguoi) i, generate_series(1, c.ca_toi_da) j
    where jsonb_array_length(c.loai) > 0
      and j <= floor(rieng.kt_bam(c.mam || ':so:' || i) * (c.ca_toi_da + 1))
  ), cm as (
    select i, t, rieng.kt_tron(rieng.kt_so(l -> 'cm' -> 0) + (rieng.kt_so(l -> 'cm' -> 1) - rieng.kt_so(l -> 'cm' -> 0)) * u)::integer cm, a, b
    from ca where jsonb_typeof(l -> 'cm') = 'array' and t <= p_den
  )
  select distinct on (i) (i - 1)::integer, rieng.kt_tron(a * power(cm, b)), cm, t from cm order by i, rieng.kt_tron(a * power(cm, b)) desc, t;
$ham$;

-- Bảng xếp một vòng tới lúc p_den: người thật (kt_thi_cau) và người câu giả; nặng hơn đứng trên, bằng thì ai câu trước.
create or replace function rieng.kt_xep_thi(p_khu text, p_sk jsonb, p_vong bigint, p_den bigint)
returns table (hang bigint, nguoi uuid, gia integer, ten text, gam bigint, cm integer, luc bigint)
language sql stable security definer set search_path = '' as $ham$
  select row_number() over (order by x.gam desc, x.luc, x.nguoi, x.gia), x.nguoi, x.gia, x.ten, x.gam, x.cm, x.luc
  from (
    select c.nguoi, null::integer gia, c.ten, c.gam, c.cm, c.luc from public.kt_thi_cau c
    where c.khu = p_khu and c.map = p_sk ->> 'map' and c.vong = p_vong and c.luc <= p_den
    union all
    select null, g.gia, null, g.gam, g.cm, g.luc from rieng.kt_lich_thi(p_khu, p_sk) l, rieng.kt_thi_gia(p_khu, p_sk, p_vong, l.keo, p_den) g
  ) x;
$ham$;

-- bảng cho máy: { vong, ketThuc, dang, ds: [{ hang, ten, g, cm, t, toi, gia }] } (gia: số thứ tự người câu giả, máy đặt tên)
create or replace function rieng.kt_bang_thi(p_khu text, p_sk jsonb, p_vong bigint, p_nguoi uuid) returns jsonb
language sql stable security definer set search_path = '' as $ham$
  select jsonb_build_object('vong', p_vong, 'ketThuc', p_vong + l.keo, 'dang', rieng.kt_ms() < p_vong + l.keo,
    'ds', coalesce((select jsonb_agg(jsonb_build_object('hang', x.hang, 'ten', x.ten, 'g', x.gam, 'cm', x.cm, 't', x.luc,
      'toi', x.nguoi is not distinct from p_nguoi and x.nguoi is not null, 'gia', x.gia) order by x.hang)
      from rieng.kt_xep_thi(p_khu, p_sk, p_vong, least(rieng.kt_ms(), p_vong + l.keo)) x where x.hang <= 100 or x.nguoi = p_nguoi), '[]'))
  from rieng.kt_lich_thi(p_khu, p_sk) l;
$ham$;

-- Gọi trong xong_cau khi cá lên: cá thi (đúng map, loài, nước) trong vòng đang mở thì ghi điểm, giữ con nặng nhất.
-- Trả { vong, g, cm, tot } (tot: con này thành điểm mới) hoặc null.
create or replace function rieng.kt_ghi_thi(p_nguoi uuid, p_khu text, v public.kt_ve) returns jsonb
language plpgsql volatile security definer set search_path = '' as $ham$
declare
  sk jsonb := rieng.kt_sk_thi(v.map);
  t bigint := rieng.kt_ms();
  vg bigint;
  v_gam bigint;
  tot boolean;
begin
  if sk is null or v.cm is null or not rieng.kt_mang(sk -> 'thi' -> 'loai') ? v.loai then return null; end if;
  if jsonb_typeof(sk -> 'thi' -> 'nuoc') = 'array' and not sk -> 'thi' -> 'nuoc' ? v.nuoc then return null; end if;
  vg := rieng.kt_vong_thi(p_khu, sk, t);
  if t >= vg + (select l.keo from rieng.kt_lich_thi(p_khu, sk) l) then return null; end if;
  v_gam := rieng.kt_tron(rieng.kt_so(sk -> 'thi' -> 'canNang' -> 'a') * power(v.cm, rieng.kt_so(sk -> 'thi' -> 'canNang' -> 'b')));
  insert into public.kt_thi_cau as c (khu, map, vong, nguoi, ten, gam, cm, loai, luc)
  values (p_khu, v.map, vg, p_nguoi, rieng.kt_ten(p_nguoi), v_gam, v.cm, v.loai, t)
  on conflict (khu, map, vong, nguoi) do update set ten = excluded.ten, gam = excluded.gam, cm = excluded.cm, loai = excluded.loai, luc = excluded.luc
    where excluded.gam > c.gam;
  tot := found;
  return jsonb_build_object('vong', vg, 'g', v_gam, 'cm', v.cm, 'tot', tot);
end;
$ham$;

-- Gọi trong xong_cau khi cá lên: Cá to hôm nay (ca-to.js khiDuoc) cho loài của map, cỡ trong khoảng loai_ca, chỉ tăng.
create or replace function rieng.kt_ghi_ca_to(p_nguoi uuid, v public.kt_ve) returns void
language plpgsql volatile security definer set search_path = '' as $ham$
begin
  if v.cm is null or not exists (select 1 from public.loai_ca c where c.id = v.loai and c.map = v.map and v.cm between c.cm_min and c.cm_max) then
    return;
  end if;
  insert into public.ca_to_nhat as c (map, nguoi, ten, loai, cm) values (v.map, p_nguoi, rieng.kt_ten(p_nguoi), v.loai, v.cm)
  on conflict (ngay, map, nguoi) do update set loai = excluded.loai, cm = excluded.cm, ten = excluded.ten where excluded.cm > c.cm;
end;
$ham$;

-- ---------- câu cá: bản 20261006120000 thêm ghi điểm thi và cá to ----------
create or replace function public.xong_cau(p_ve uuid, p_kq text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  v public.kt_ve;
  r public.kt_nguoi;
  cfg jsonb := rieng.kt_dl('kinhTe');
  l jsonb;
  giay double precision;
  lan_dau boolean := false; ky_luc boolean := false; len_cap boolean := false;
  cap0 integer;
  su_kien boolean;
  thi jsonb;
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
    -- Thi câu (su-kien.js) và Cá to hôm nay (ca-to.js): máy chủ ghi từ con cá có thật
    thi := rieng.kt_ghi_thi(r.nguoi, r.khu, v);
    perform rieng.kt_ghi_ca_to(r.nguoi, v);
  elsif p_kq in ('dut', 'song', 'huy-keo') and v.moi is not null then
    r.du := rieng.kt_cong(r.du, 'soMoi', v.moi, -1);
  end if;
  update public.kt_ve x set xong = now(), kq = p_kq where x.id = v.id;
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'cau', true, 0, jsonb_build_object('kq', p_kq, 'loai', v.loai, 'hiem', v.hiem, 'cm', v.cm,
    'map', v.map, 'nuoc', v.nuoc, 'nhom', l ->> 'nhom', 'giay', round(giay::numeric, 2), 'lanDau', lan_dau, 'kyLuc', ky_luc,
    'troiDoi', v.ngu_canh ->> 'troi' is not null, 'suKien', su_kien));
  return rieng.kt_tra(r, 'cau', null, jsonb_build_object('loai', v.loai, 'cm', v.cm, 'lanDau', lan_dau, 'kyLuc', ky_luc, 'lenCap', len_cap, 'thi', thi));
end;
$ham$;

-- ---------- Thi câu: đọc bảng, nhận thưởng ----------
-- Bảng thi của map p_map. p_vong: vòng máy đang xem (đúng lịch, đã mở); sai thì lấy vòng gần nhất. Chỉ đọc.
create or replace function public.bang_thi_cau(p_khu text, p_map text, p_vong bigint default null) returns jsonb
language plpgsql stable security definer set search_path = '' as $ham$
declare
  sk jsonb := rieng.kt_sk_thi(p_map);
  t bigint := rieng.kt_ms();
  l record;
  vg bigint;
begin
  if auth.uid() is null then raise exception 'chua-dang-nhap' using errcode = '28000'; end if;
  if p_khu is null or not rieng.kt_bat(p_khu) then raise exception 'kt-tat' using errcode = '42501'; end if;
  if sk is null then return jsonb_build_object('ok', false, 'loi', 'khong-co-thi'); end if;
  select * into l from rieng.kt_lich_thi(p_khu, sk);
  vg := case when p_vong is not null and p_vong <= t and ((p_vong - l.lech) % l.chu_ky) = 0 then p_vong else rieng.kt_vong_thi(p_khu, sk, t) end;
  return jsonb_build_object('ok', true) || rieng.kt_bang_thi(p_khu, sk, vg, auth.uid());
end;
$ham$;

-- Nhận thưởng một vòng đã xong: hạng do máy chủ xếp (người thật + người câu giả), thuong[hạng] cộng một lần; đếm thiCau
-- (top3, thang, daNhan) cho danh hiệu. Trả { ok, s, hang, xu, bang }.
create or replace function public.nhan_thuong_thi(p_khu text, p_map text, p_vong bigint) returns jsonb
language plpgsql volatile security definer set search_path = '' as $ham$
declare
  r public.kt_nguoi := rieng.kt_lay(p_khu);
  sk jsonb := rieng.kt_sk_thi(p_map);
  c public.kt_thi_cau;
  l record;
  h bigint;
  xu bigint;
  bang jsonb;
begin
  if sk is null then return rieng.kt_tra(r, 'thi', 'khong-co-thi', jsonb_build_object('map', p_map)); end if;
  select * into c from public.kt_thi_cau x where x.khu = r.khu and x.map = p_map and x.vong = p_vong and x.nguoi = r.nguoi for update;
  if not found then return rieng.kt_tra(r, 'thi', 'khong-co-diem', jsonb_build_object('map', p_map, 'vong', p_vong)); end if;
  select * into l from rieng.kt_lich_thi(r.khu, sk);
  -- 1 giây sau giờ kết thúc: xong_cau bắt đầu trước giờ đó đã ghi xong
  if rieng.kt_ms() < p_vong + l.keo + 1000 then return rieng.kt_tra(r, 'thi', 'chua-chot', jsonb_build_object('vong', p_vong)); end if;
  bang := rieng.kt_bang_thi(r.khu, sk, p_vong, r.nguoi);
  if c.nhan is not null then return rieng.kt_tra(r, 'thi', 'da-nhan', jsonb_build_object('vong', p_vong, 'hang', c.hang, 'bang', bang)); end if;
  select x.hang into h from rieng.kt_xep_thi(r.khu, sk, p_vong, p_vong + l.keo) x where x.nguoi = r.nguoi;
  xu := greatest(0, rieng.kt_so(sk -> 'thi' -> 'thuong' -> (h::integer - 1) -> 'xu'))::bigint;
  update public.kt_thi_cau x set nhan = now(), hang = h
  where x.khu = r.khu and x.map = p_map and x.vong = p_vong and x.nguoi = r.nguoi;
  r.du := rieng.kt_dat(r.du, 'thiCau', 'daNhan', to_jsonb(p_vong));
  if xu > 0 then
    r.xu := r.xu + xu;
    r.du := rieng.kt_cong(r.du, 'thiCau', 'top3', 1);
    if h = 1 then r.du := rieng.kt_cong(r.du, 'thiCau', 'thang', 1); end if;
  end if;
  r := rieng.kt_luu(r);
  perform rieng.kt_nk(r.nguoi, r.khu, 'thi', true, xu, jsonb_build_object('map', p_map, 'vong', p_vong, 'hang', h, 'gam', c.gam, 'cm', c.cm));
  return rieng.kt_tra(r, 'thi', null, jsonb_build_object('hang', h, 'xu', xu, 'bang', bang));
end;
$ham$;

-- ---------- Cá to hôm nay: khu đã bật chỉ xong_cau ghi ----------
-- Ghi thẳng từ máy (vai authenticated: ghi_ca_to, REST) bị chặn khi khu that đã bật hoặc người đó đang chơi ở khu đã bật
-- (bảng không có cột khu; bản main ở khu that vẫn ghi như cũ). xong_cau (security definer) bỏ qua giới hạn 3 giây.
create or replace function public.kiem_ca_to()
returns trigger
language plpgsql
set search_path = ''
as $ham$
declare
  v_loai public.loai_ca;
begin
  new.ngay := public.ngay_vn();
  new.luc := now();
  new.ten := left(btrim(regexp_replace(coalesce(new.ten, ''), '[[:cntrl:]<>]', '', 'g')), 24);
  if new.ten = '' then
    new.ten := 'Bạn câu';
  end if;
  select * into v_loai from public.loai_ca l where l.id = new.loai;
  if v_loai.id is null or v_loai.map <> new.map or new.cm < v_loai.cm_min or new.cm > v_loai.cm_max then
    raise exception 'ca khong hop le' using errcode = '22023';
  end if;
  if tg_op = 'UPDATE' and new.cm < old.cm then
    raise exception 'ky luc chi tang' using errcode = '22023';
  end if;
  if current_user = 'authenticated' then
    if exists (select 1 from public.cau_hinh c where c.khoa = 'kinh_te_may_chu' and (coalesce(c.gia_tri -> 'khu' ? 'that', false)
      or exists (select 1 from public.kt_nguoi k where k.nguoi = new.nguoi and c.gia_tri -> 'khu' ? k.khu))) then
      raise exception 'ca-to-may-chu' using errcode = '42501';
    end if;
    if exists (select 1 from public.ca_to_nhat c where c.nguoi = new.nguoi and c.luc > now() - interval '3 seconds') then
      raise exception 'ghi qua nhanh' using errcode = '54000';
    end if;
  end if;
  return new;
end;
$ham$;

-- ---------- Loa toàn xóm: bản 20261005110000 (đã đổi tên hàm ở 20261003141000) thêm kiểm cá có thật ở khu đã bật ----------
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
  -- kinh tế máy chủ: con cá phải là vé câu được của người này ở map này trong 10 phút, chưa loa lần nào
  if rieng.kt_bat(new.khu) and not exists (select 1 from public.kt_ve v where v.nguoi = new.nguoi and v.khu = new.khu
    and v.map = new.map and v.kq = 'duoc' and v.loai = new.loai and v.cm = new.cm and v.xong > now() - interval '10 minutes'
    and not exists (select 1 from public.loa_xom t where t.nguoi = new.nguoi and not t.qt and t.loai = v.loai and t.cm = v.cm and t.luc >= v.xong)) then
    raise exception 'ca khong co that' using errcode = '22023';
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

-- ---------- Quản trị: thẻ Kinh tế ----------
-- Dấu hiệu bất thường trong p_gio giờ ở khu p_khu: xu tăng nhiều nhất, cá Quý trở lên mỗi giờ, vé bỏ có cá tốt, từ chối theo
-- lý do, nhập bản lưu cũ (bản gốc so với đã nhập).
create or replace function public.qt_kt_bat_thuong(p_khu text, p_gio integer default 24) returns jsonb
language plpgsql stable security definer set search_path = '' as $ham$
declare
  tu timestamptz := now() - make_interval(hours => least(greatest(coalesce(p_gio, 24), 1), 720));
  b_tot text[] := array['hiem', 'quy', 'huyen-thoai', 'than-thoai'];
  b_quy text[] := array['quy', 'huyen-thoai', 'than-thoai'];
begin
  perform rieng.kiem_qt();
  return jsonb_build_object(
    'xu', (select coalesce(jsonb_agg(to_jsonb(z) order by z.xu desc), '[]') from (
      select y.nguoi, coalesce(h.ten, t.ten) ten, t.ten tai_khoan, sum(y.xu) xu, sum(y.tieu) tieu, sum(y.lan) lan,
        jsonb_object_agg(y.lenh, y.xu) filter (where y.xu > 0) theo_lenh, (select k.xu from public.kt_nguoi k where k.nguoi = y.nguoi and k.khu = p_khu) xu_con
      from (select n.nguoi, n.lenh, coalesce(sum(n.xu) filter (where n.xu > 0), 0) xu, coalesce(-sum(n.xu) filter (where n.xu < 0), 0) tieu, count(*) lan
        from public.kt_nhat_ky n where n.khu = p_khu and n.ok and n.luc > tu and n.lenh <> 'nhap' group by n.nguoi, n.lenh) y
      left join rieng.tai_khoan t on t.nguoi = y.nguoi left join public.ho_so_cong_khai h on h.nguoi = y.nguoi
      group by y.nguoi, h.ten, t.ten having sum(y.xu) > 0 order by sum(y.xu) desc limit 30) z),
    'quy', (select coalesce(jsonb_agg(to_jsonb(z) order by z.toi_da_1_gio desc, z.quy desc), '[]') from (
      select y.nguoi, coalesce(h.ten, t.ten) ten, t.ten tai_khoan, sum(y.quy) quy, sum(y.duoc) duoc, count(*) filter (where y.duoc > 0) gio,
        max(y.quy) toi_da_1_gio, round(sum(y.quy)::numeric / greatest(count(*) filter (where y.duoc > 0), 1), 1) moi_gio
      from (select v.nguoi, date_trunc('hour', v.xong) g, count(*) duoc, count(*) filter (where v.hiem = any (b_quy)) quy
        from public.kt_ve v where v.khu = p_khu and v.kq = 'duoc' and v.xong > tu group by 1, 2) y
      left join rieng.tai_khoan t on t.nguoi = y.nguoi left join public.ho_so_cong_khai h on h.nguoi = y.nguoi
      group by y.nguoi, h.ten, t.ten having sum(y.quy) > 0 order by max(y.quy) desc, sum(y.quy) desc limit 30) z),
    'bo', (select coalesce(jsonb_agg(to_jsonb(z) order by z.ti_le desc, z.bo_tot desc), '[]') from (
      select v.nguoi, coalesce(h.ten, t.ten) ten, t.ten tai_khoan, count(*) ve, count(*) filter (where v.kq = 'bo') bo,
        count(*) filter (where v.hiem = any (b_tot)) ve_tot, count(*) filter (where v.hiem = any (b_tot) and v.kq in ('bo', 'huy')) bo_tot,
        round(100.0 * count(*) filter (where v.hiem = any (b_tot) and v.kq in ('bo', 'huy')) / greatest(count(*) filter (where v.hiem = any (b_tot)), 1), 1) ti_le
      from public.kt_ve v left join rieng.tai_khoan t on t.nguoi = v.nguoi left join public.ho_so_cong_khai h on h.nguoi = v.nguoi
      where v.khu = p_khu and v.bat_dau > tu
      group by v.nguoi, h.ten, t.ten having count(*) filter (where v.kq = 'bo') > 0 order by 8 desc, 7 desc limit 30) z),
    'tu_choi', (select coalesce(jsonb_agg(to_jsonb(z) order by z.lan desc), '[]') from (
      select n.du ->> 'loi' loi, n.lenh, count(*) lan, count(distinct n.nguoi) nguoi, max(n.luc) cuoi
      from public.kt_nhat_ky n where n.khu = p_khu and not n.ok and n.luc > tu group by 1, 2 order by 3 desc limit 50) z),
    'tu_choi_nguoi', (select coalesce(jsonb_agg(to_jsonb(z) order by z.lan desc), '[]') from (
      select n.nguoi, coalesce(h.ten, t.ten) ten, t.ten tai_khoan, count(*) lan, jsonb_object_agg(n.loi, n.dem) loi
      from (select n.nguoi, coalesce(n.du ->> 'loi', '?') loi, count(*) dem from public.kt_nhat_ky n
        where n.khu = p_khu and not n.ok and n.luc > tu group by 1, 2) n
      left join rieng.tai_khoan t on t.nguoi = n.nguoi left join public.ho_so_cong_khai h on h.nguoi = n.nguoi
      group by n.nguoi, h.ten, t.ten order by sum(n.dem) desc limit 30) z),
    'nhap', (select coalesce(jsonb_agg(to_jsonb(z) order by z.tao desc), '[]') from (
      select k.nguoi, coalesce(h.ten, t.ten) ten, t.ten tai_khoan, k.tao, coalesce((k.nhap ->> 'qt')::boolean, false) qt,
        rieng.kt_so(k.nhap -> 'goc' -> 'xu') xu_goc, rieng.kt_so(k.nhap -> 'da_nhap' -> 'xu') xu_nhap,
        rieng.kt_so(k.nhap -> 'goc' -> 'giayCau') giay_cau,
        rieng.kt_so(k.nhap -> 'goc' -> 'cap') cap_goc, rieng.kt_so(k.nhap -> 'da_nhap' -> 'cap') cap_nhap,
        jsonb_array_length(rieng.kt_mang(k.nhap -> 'goc' -> 'gio')) gio_goc, jsonb_array_length(rieng.kt_mang(k.nhap -> 'da_nhap' -> 'gio')) gio_nhap,
        jsonb_array_length(rieng.kt_mang(k.nhap -> 'goc' -> 'daMo')) loai_goc, jsonb_array_length(rieng.kt_mang(k.nhap -> 'da_nhap' -> 'du' -> 'daMo')) loai_nhap
      from public.kt_nguoi k left join rieng.tai_khoan t on t.nguoi = k.nguoi left join public.ho_so_cong_khai h on h.nguoi = k.nguoi
      where k.khu = p_khu and k.nhap is not null and k.tao > tu order by k.tao desc limit 50) z));
end;
$ham$;

-- ---------- quyền ----------
revoke all on function rieng.kt_bam(text), rieng.kt_lich_thi(text, jsonb), rieng.kt_sk_thi(text), rieng.kt_vong_thi(text, jsonb, bigint),
  rieng.kt_ten(uuid), rieng.kt_thi_gia(text, jsonb, bigint, bigint, bigint), rieng.kt_xep_thi(text, jsonb, bigint, bigint),
  rieng.kt_bang_thi(text, jsonb, bigint, uuid), rieng.kt_ghi_thi(uuid, text, public.kt_ve), rieng.kt_ghi_ca_to(uuid, public.kt_ve)
  from public, anon, authenticated;
do $$
declare f text;
begin
  foreach f in array array['xong_cau(uuid,text)', 'bang_thi_cau(text,text,bigint)', 'nhan_thuong_thi(text,text,bigint)',
    'qt_kt_bat_thuong(text,integer)'] loop
    execute format('revoke all on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end;
$$;
