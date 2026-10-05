-- Thống kê chơi (quan-tri/README.md thẻ Thống kê): game/van-hanh.js gửi lô sự kiện qua ghi_su_kien; tk_* gom bằng SQL cho admin.
-- Ngày tính theo giờ Việt Nam.
create table public.su_kien_choi (
  id bigint generated always as identity primary key,
  luc timestamptz not null default now(),
  uid uuid not null,
  loai text not null,
  map text,
  so numeric,
  du jsonb
);
create index su_kien_choi_luc on public.su_kien_choi (luc);
create index su_kien_choi_loai on public.su_kien_choi (loai, luc);
create index su_kien_choi_uid on public.su_kien_choi (uid, luc);
alter table public.su_kien_choi enable row level security;
revoke all on table public.su_kien_choi from public, anon, authenticated;
create table rieng.nhip_su_kien (uid uuid primary key, phut timestamptz not null, dem integer not null);
revoke all on table rieng.nhip_su_kien from public, anon, authenticated;

-- p_lo: [{ loai, map, so, du, t }], t = ms trước lúc gửi (0..600000). Trần 120 dòng mỗi phút mỗi uid, du tối đa 300 byte.
create function public.ghi_su_kien(p_lo jsonb) returns integer language plpgsql security definer set search_path = '' as $ham$
declare
  u uuid := auth.uid();
  x jsonb;
  n integer;
  v_moi integer := 0;
  v_du jsonb;
begin
  if u is null or jsonb_typeof(p_lo) <> 'array' then return 0; end if;
  insert into rieng.nhip_su_kien values (u, date_trunc('minute', now()), 0)
  on conflict (uid) do update set
    dem = case when rieng.nhip_su_kien.phut < date_trunc('minute', now()) then 0 else rieng.nhip_su_kien.dem end,
    phut = date_trunc('minute', now())
  returning dem into n;
  for x in select * from jsonb_array_elements(p_lo) limit 100 loop
    exit when n + v_moi >= 120;
    if x->>'loai' not in ('vao_game','dang_ky','nguoi_moi_buoc','phien','cau_duoc','ban','mua','doi_map','tai_xong','fps') then continue; end if;
    v_du := case when jsonb_typeof(x->'du') = 'object' and octet_length((x->'du')::text) <= 300 then x->'du' end;
    insert into public.su_kien_choi (luc, uid, loai, map, so, du) values (
      now() - make_interval(secs => case when x->>'t' ~ '^\d{1,6}$' then least((x->>'t')::int, 600000) / 1000.0 else 0 end),
      u, x->>'loai',
      case when x->>'map' ~ '^[a-z0-9-]{2,60}$' then x->>'map' end,
      case when jsonb_typeof(x->'so') = 'number' and abs((x->>'so')::numeric) < 1e9 then (x->>'so')::numeric end,
      v_du);
    v_moi := v_moi + 1;
  end loop;
  update rieng.nhip_su_kien set dem = dem + v_moi where uid = u;
  return v_moi;
end;
$ham$;
revoke all on function public.ghi_su_kien(jsonb) from public, anon;
grant execute on function public.ghi_su_kien(jsonb) to authenticated;

create function rieng.ngay_vn(t timestamptz) returns date language sql immutable as $ham$ select (t at time zone 'Asia/Ho_Chi_Minh')::date $ham$;
create function rieng.dau_ngay_vn(d date) returns timestamptz language sql immutable as $ham$ select d::timestamp at time zone 'Asia/Ho_Chi_Minh' $ham$;
revoke all on function rieng.ngay_vn(timestamptz), rieng.dau_ngay_vn(date) from public, anon, authenticated;

-- Người chơi mỗi ngày (DAU), người mới (ngày có sự kiện đầu tiên), đăng ký mới; mỗi tuần; đang online (phien/vao_game trong 6 phút).
create function public.tk_nguoi_choi(p_ngay integer default 7) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
declare
  d0 date := rieng.ngay_vn(now()) - (least(greatest(p_ngay, 1), 120) - 1);
  t0 timestamptz := rieng.dau_ngay_vn(d0);
begin
  perform rieng.kiem_qt();
  return jsonb_build_object(
    'ngay', (select jsonb_agg(jsonb_build_object('d', g.d,
        'dau', (select count(distinct s.uid) from public.su_kien_choi s where s.luc >= rieng.dau_ngay_vn(g.d) and s.luc < rieng.dau_ngay_vn(g.d + 1)),
        'moi', (select count(*) from (select s.uid from public.su_kien_choi s group by s.uid having rieng.ngay_vn(min(s.luc)) = g.d) m),
        'dang_ky', (select count(*) from rieng.tai_khoan t where t.luc >= rieng.dau_ngay_vn(g.d) and t.luc < rieng.dau_ngay_vn(g.d + 1)))
        order by g.d)
      from generate_series(d0::timestamp, rieng.ngay_vn(now())::timestamp, interval '1 day') as g0(x) cross join lateral (select g0.x::date as d) g),
    'tuan', (select coalesce(jsonb_agg(jsonb_build_object('tuan', w.tuan, 'n', w.n) order by w.tuan), '[]'::jsonb) from (
        select date_trunc('week', s.luc at time zone 'Asia/Ho_Chi_Minh')::date as tuan, count(distinct s.uid) as n
        from public.su_kien_choi s where s.luc >= t0 - interval '7 days' group by 1) w),
    'online', (select count(distinct s.uid) from public.su_kien_choi s where s.luc > now() - interval '6 minutes' and s.loai in ('phien', 'vao_game')),
    'tong_tai_khoan', (select count(*) from rieng.tai_khoan));
end;
$ham$;

-- Giữ chân theo ngày đăng ký tài khoản: tỉ lệ có sự kiện vào ngày +1 và +7 (null khi chưa tới ngày đó).
create function public.tk_giu_chan(p_ngay integer default 30) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
declare d0 date := rieng.ngay_vn(now()) - least(greatest(p_ngay, 1), 120);
begin
  perform rieng.kiem_qt();
  return (select coalesce(jsonb_agg(to_jsonb(r) order by r.d), '[]'::jsonb) from (
    select c.d, count(*) as so,
      case when c.d + 1 < rieng.ngay_vn(now()) + 1 then count(*) filter (where exists (select 1 from public.su_kien_choi s where s.uid = c.nguoi
        and s.luc >= rieng.dau_ngay_vn(c.d + 1) and s.luc < rieng.dau_ngay_vn(c.d + 2))) end as d1,
      case when c.d + 7 < rieng.ngay_vn(now()) + 1 then count(*) filter (where exists (select 1 from public.su_kien_choi s where s.uid = c.nguoi
        and s.luc >= rieng.dau_ngay_vn(c.d + 7) and s.luc < rieng.dau_ngay_vn(c.d + 8))) end as d7
    from (select t.nguoi, rieng.ngay_vn(t.luc) as d from rieng.tai_khoan t where t.luc >= rieng.dau_ngay_vn(d0)) c
    group by c.d) r);
end;
$ham$;

-- Thời gian chơi trung bình mỗi người mỗi ngày (phút, từ nhịp phien: so = phút đang mở tab trong mỗi 5 phút).
create function public.tk_thoi_gian(p_ngay integer default 7) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
declare t0 timestamptz := rieng.dau_ngay_vn(rieng.ngay_vn(now()) - (least(greatest(p_ngay, 1), 120) - 1));
begin
  perform rieng.kiem_qt();
  return (select coalesce(jsonb_agg(to_jsonb(r) order by r.d), '[]'::jsonb) from (
    select rieng.ngay_vn(s.luc) as d, round(sum(s.so) / nullif(count(distinct s.uid), 0), 1) as phut, count(distinct s.uid) as nguoi
    from public.su_kien_choi s where s.loai = 'phien' and s.luc >= t0 group by 1) r);
end;
$ham$;

-- Phễu người mới: số người vào lần đầu trong khoảng và số người qua từng bước nm-*.
create function public.tk_pheu(p_ngay integer default 7) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
declare t0 timestamptz := rieng.dau_ngay_vn(rieng.ngay_vn(now()) - (least(greatest(p_ngay, 1), 120) - 1));
begin
  perform rieng.kiem_qt();
  return jsonb_build_object(
    'moi', (select count(*) from (select s.uid from public.su_kien_choi s group by s.uid having min(s.luc) >= t0) m),
    'dang_ky', (select count(distinct s.uid) from public.su_kien_choi s where s.loai = 'dang_ky' and s.luc >= t0),
    'buoc', (select coalesce(jsonb_agg(to_jsonb(r) order by r.nguoi desc, r.buoc), '[]'::jsonb) from (
      select s.du->>'buoc' as buoc, count(distinct s.uid) as nguoi from public.su_kien_choi s
      where s.loai = 'nguoi_moi_buoc' and s.luc >= t0 and s.du->>'buoc' like 'nm-%' group by 1) r));
end;
$ham$;

-- Map: số người (có sự kiện ở map) và lượt câu.
create function public.tk_map(p_ngay integer default 7) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
declare t0 timestamptz := rieng.dau_ngay_vn(rieng.ngay_vn(now()) - (least(greatest(p_ngay, 1), 120) - 1));
begin
  perform rieng.kiem_qt();
  return (select coalesce(jsonb_agg(to_jsonb(r) order by r.nguoi desc), '[]'::jsonb) from (
    select s.map, count(distinct s.uid) as nguoi, count(*) filter (where s.loai = 'cau_duoc') as luot_cau
    from public.su_kien_choi s where s.luc >= t0 and s.map is not null group by 1) r);
end;
$ham$;

-- Kinh tế: xu kiếm (bán) và tiêu (mua) mỗi ngày, tiêu theo màn; top 10 nhiều xu từ ban_luu.
create function public.tk_kinh_te(p_ngay integer default 7) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
declare t0 timestamptz := rieng.dau_ngay_vn(rieng.ngay_vn(now()) - (least(greatest(p_ngay, 1), 120) - 1));
begin
  perform rieng.kiem_qt();
  return jsonb_build_object(
    'ngay', (select coalesce(jsonb_agg(to_jsonb(r) order by r.d), '[]'::jsonb) from (
      select rieng.ngay_vn(s.luc) as d, coalesce(sum(s.so) filter (where s.loai = 'ban'), 0) as kiem,
        coalesce(sum(s.so) filter (where s.loai = 'mua'), 0) as tieu
      from public.su_kien_choi s where s.loai in ('ban', 'mua') and s.luc >= t0 group by 1) r),
    'mua', (select coalesce(jsonb_agg(to_jsonb(r) order by r.xu desc), '[]'::jsonb) from (
      select coalesce(s.du->>'loai', 'khac') as loai, sum(s.so) as xu, count(*) as lan
      from public.su_kien_choi s where s.loai = 'mua' and s.luc >= t0 group by 1) r),
    'top', (select coalesce(jsonb_agg(to_jsonb(r) order by r.xu desc), '[]'::jsonb) from (
      select b.nguoi as uid, coalesce(t.ten, h.ten) as ten, (b.du->>'xu')::numeric as xu,
        case when b.du->>'cap' ~ '^\d{1,6}$' then (b.du->>'cap')::int end as cap, b.luc
      from public.ban_luu b left join rieng.tai_khoan t on t.nguoi = b.nguoi left join public.ho_so_cong_khai h on h.nguoi = b.nguoi
      where b.du->>'xu' ~ '^-?\d{1,15}(\.\d+)?$' order by (b.du->>'xu')::numeric desc limit 10) r));
end;
$ham$;

-- Câu cá: lượt theo bậc hiếm; Huyền Thoại, Thần Thoại gần đây.
create function public.tk_cau_ca(p_ngay integer default 7) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
declare t0 timestamptz := rieng.dau_ngay_vn(rieng.ngay_vn(now()) - (least(greatest(p_ngay, 1), 120) - 1));
begin
  perform rieng.kiem_qt();
  return jsonb_build_object(
    'bac', (select coalesce(jsonb_object_agg(r.bac, r.n), '{}'::jsonb) from (
      select coalesce(s.du->>'bac', '?') as bac, count(*) as n from public.su_kien_choi s where s.loai = 'cau_duoc' and s.luc >= t0 group by 1) r),
    'hiem', (select coalesce(jsonb_agg(to_jsonb(r) order by r.luc desc), '[]'::jsonb) from (
      select s.luc, s.du->>'bac' as bac, s.du->>'loai' as loai, s.map, coalesce(t.ten, h.ten) as ten
      from public.su_kien_choi s left join rieng.tai_khoan t on t.nguoi = s.uid left join public.ho_so_cong_khai h on h.nguoi = s.uid
      where s.loai = 'cau_duoc' and s.luc >= t0 and s.du->>'bac' in ('huyen-thoai', 'than-thoai') order by s.luc desc limit 30) r));
end;
$ham$;

-- Kỹ thuật: thời gian tải trung vị và FPS trung vị theo máy; số lỗi mỗi ngày.
create function public.tk_ky_thuat(p_ngay integer default 7) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
declare t0 timestamptz := rieng.dau_ngay_vn(rieng.ngay_vn(now()) - (least(greatest(p_ngay, 1), 120) - 1));
begin
  perform rieng.kiem_qt();
  return jsonb_build_object(
    'may', (select coalesce(jsonb_agg(to_jsonb(r) order by r.may), '[]'::jsonb) from (
      select coalesce(s.du->>'may', '?') as may,
        round(percentile_cont(0.5) within group (order by s.so) filter (where s.loai = 'tai_xong')) as tai_ms,
        round((percentile_cont(0.5) within group (order by s.so) filter (where s.loai = 'fps'))::numeric, 1) as fps,
        count(*) filter (where s.loai = 'tai_xong') as so_tai, count(*) filter (where s.loai = 'fps') as so_fps
      from public.su_kien_choi s where s.loai in ('tai_xong', 'fps') and s.luc >= t0 group by 1) r),
    'loi', (select coalesce(jsonb_agg(to_jsonb(r) order by r.d), '[]'::jsonb) from (
      select rieng.ngay_vn(l.cuoi) as d, sum(l.dem) as lan, count(distinct l.dau) as loai
      from public.loi_js l where l.cuoi >= t0 group by 1) r));
end;
$ham$;

do $q$
declare f text;
begin
  foreach f in array array['tk_nguoi_choi','tk_giu_chan','tk_thoi_gian','tk_pheu','tk_map','tk_kinh_te','tk_cau_ca','tk_ky_thuat'] loop
    execute format('revoke all on function public.%s(integer) from public, anon', f);
    execute format('grant execute on function public.%s(integer) to authenticated', f);
  end loop;
end;
$q$;

select cron.schedule('xom-cau-don-su-kien-choi', '7 21 * * *', $viec$
  delete from public.su_kien_choi where luc < now() - interval '120 days';
  delete from rieng.nhip_su_kien where phut < now() - interval '1 day';
$viec$);
