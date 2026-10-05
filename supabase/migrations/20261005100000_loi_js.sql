-- Báo lỗi JS tự động (choi-chung/README.md mục Báo lỗi, sao lưu, quản trị): game/van-hanh.js gửi gộp qua ghi_loi.
-- Mỗi (dấu lỗi, người/phiên) một dòng; trùng trong 1 giờ thì cộng dem. Chỉ admin đọc (qt_loi, migration quan_tri).
create table public.loi_js (
  id bigint generated always as identity primary key,
  luc timestamptz not null default now(),
  cuoi timestamptz not null default now(),
  uid uuid,
  phien text not null,
  phien_ban text,
  dau text not null,
  tin text not null,
  stack text,
  map text,
  thiet_bi jsonb,
  dem integer not null default 1
);
create index loi_js_dau on public.loi_js (dau, cuoi desc);
create index loi_js_phien on public.loi_js (phien);
create index loi_js_cuoi on public.loi_js (cuoi);
alter table public.loi_js enable row level security;
revoke all on table public.loi_js from public, anon, authenticated;

-- p_lo: [{ tin, stack, map, dem }]; p_thiet_bi: { loai, w, h, dpr, ua }. Trần: 20 dấu lỗi mỗi phiên, 60 dòng mới mỗi uid mỗi giờ,
-- 3000 dòng mới mỗi giờ toàn bảng (khách chưa phiên gửi được nên cần trần chung).
create function public.ghi_loi(p_phien text, p_phien_ban text, p_thiet_bi jsonb, p_lo jsonb)
returns integer language plpgsql security definer set search_path = '' as $ham$
declare
  u uuid := auth.uid();
  x jsonb;
  v_tin text;
  v_stack text;
  v_dau text;
  v_tb jsonb;
  v_dem integer;
  v_id bigint;
  v_moi integer := 0;
begin
  if p_phien is null or p_phien !~ '^[a-z0-9]{8,40}$' or jsonb_typeof(p_lo) <> 'array' then return 0; end if;
  v_tb := jsonb_strip_nulls(jsonb_build_object(
    'loai', case when p_thiet_bi->>'loai' in ('dien-thoai','may-tinh') then p_thiet_bi->>'loai' end,
    'w', case when p_thiet_bi->>'w' ~ '^\d{1,5}$' then (p_thiet_bi->>'w')::int end,
    'h', case when p_thiet_bi->>'h' ~ '^\d{1,5}$' then (p_thiet_bi->>'h')::int end,
    'dpr', case when p_thiet_bi->>'dpr' ~ '^\d{1,2}(\.\d{1,3})?$' then (p_thiet_bi->>'dpr')::numeric end,
    'ua', left(p_thiet_bi->>'ua', 120)));
  for x in select * from jsonb_array_elements(p_lo) limit 20 loop
    v_tin := left(btrim(coalesce(x->>'tin','')), 500);
    if v_tin = '' then continue; end if;
    v_stack := nullif(left(x->>'stack', 2048), '');
    v_dau := md5(v_tin || '|' || coalesce(split_part(v_stack, E'\n', 1), ''));
    v_dem := case when x->>'dem' ~ '^\d{1,3}$' then greatest(1, least((x->>'dem')::int, 50)) else 1 end;
    update public.loi_js l set dem = l.dem + v_dem, cuoi = now()
      where l.dau = v_dau and l.phien = p_phien and l.cuoi > now() - interval '1 hour'
      returning l.id into v_id;
    if v_id is not null then v_id := null; continue; end if;
    if (select count(*) from public.loi_js l where l.phien = p_phien) >= 20 then continue; end if;
    if u is not null and (select count(*) from public.loi_js l where l.uid = u and l.luc > now() - interval '1 hour') >= 60 then continue; end if;
    if (select count(*) from public.loi_js l where l.luc > now() - interval '1 hour') >= 3000 then return v_moi; end if;
    insert into public.loi_js (uid, phien, phien_ban, dau, tin, stack, map, thiet_bi, dem)
    values (u, p_phien, left(p_phien_ban, 40), v_dau, v_tin, v_stack,
      case when x->>'map' ~ '^[a-z0-9-]{2,60}$' then x->>'map' end, v_tb, v_dem);
    v_moi := v_moi + 1;
  end loop;
  return v_moi;
end;
$ham$;
revoke all on function public.ghi_loi(text,text,jsonb,jsonb) from public;
grant execute on function public.ghi_loi(text,text,jsonb,jsonb) to anon, authenticated;

select cron.schedule('xom-cau-don-loi-js', '57 20 * * *', $viec$
  delete from public.loi_js where cuoi < now() - interval '60 days';
$viec$);
