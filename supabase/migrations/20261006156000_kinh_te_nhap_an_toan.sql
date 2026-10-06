-- Kinh tế máy chủ: nhập bản lưu cũ an toàn hơn và chơi lại từ đầu.
-- - giayCau của bản lưu do máy tự khai: trần giờ câu khi nhập không quá 1/3 tuổi tài khoản (auth.users.created_at).
-- - Mỗi người mỗi khu chỉ nhập một lần (kt_da_nhap còn sau khi chơi lại): không sửa ban_luu rồi chơi lại để nhập lại.
-- - kt_choi_lai: xoá kinh tế của mình ở khu (về như người mới, không nhập lại).

create table if not exists public.kt_da_nhap (
  nguoi uuid not null references auth.users (id) on delete cascade,
  khu text not null,
  luc timestamptz not null default now(),
  primary key (nguoi, khu)
);
alter table public.kt_da_nhap enable row level security;
revoke all on table public.kt_da_nhap from public, anon, authenticated;
insert into public.kt_da_nhap (nguoi, khu) select k.nguoi, k.khu from public.kt_nguoi k on conflict do nothing;

create or replace function rieng.kt_lay(p_khu text) returns public.kt_nguoi language plpgsql volatile security definer set search_path = '' as $ham$
declare
  u uuid := auth.uid();
  r public.kt_nguoi;
  n jsonb; goc jsonb; vao jsonb; qt boolean;
  c jsonb;
  tuoi double precision;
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
  qt := exists (select 1 from rieng.quan_tri q where q.uid = u);
  -- đã nhập ở khu này (rồi chơi lại): người mới, không đọc ban_luu nữa
  if not exists (select 1 from public.kt_da_nhap d where d.nguoi = u and d.khu = p_khu) then
    goc := (select b.du from public.ban_luu b where b.nguoi = u);
  end if;
  tuoi := extract(epoch from now() - coalesce((select a.created_at from auth.users a where a.id = u), now()));
  vao := rieng.kt_doi(goc);
  if not qt then vao := vao || jsonb_build_object('giayCau', least(greatest(rieng.kt_so(vao -> 'giayCau'), 0), tuoi / 3)); end if;
  n := rieng.kt_nhap(vao, qt);
  insert into public.kt_nguoi (nguoi, khu, xu, cap, kn, kn_max, du, nhap)
  values (u, p_khu, (n ->> 'xu')::bigint, (n ->> 'cap')::integer, (n ->> 'kn')::integer, (n ->> 'knMax')::integer, n -> 'du',
    case when goc is null then null else jsonb_build_object('goc', goc, 'da_nhap', n, 'qt', qt, 'tuoi_gio', round((tuoi / 3600)::numeric, 1)) end)
  on conflict (nguoi, khu) do nothing;
  insert into public.kt_da_nhap (nguoi, khu) values (u, p_khu) on conflict do nothing;
  for c in select jsonb_array_elements(n -> 'gio') loop
    insert into public.kt_ca (id, nguoi, khu, loai, cm, cho, luc) values (gen_random_uuid(), u, p_khu, c ->> 'id', (c ->> 'cm')::integer, 'gio', clock_timestamp());
  end loop;
  for c in select jsonb_array_elements(n -> 'be') loop
    insert into public.kt_ca (id, nguoi, khu, loai, cm, cho, luc) values (gen_random_uuid(), u, p_khu, c ->> 'id', (c ->> 'cm')::integer, 'be', clock_timestamp());
  end loop;
  perform rieng.kt_nk(u, p_khu, 'nhap', true, (n ->> 'xu')::bigint,
    jsonb_build_object('co_ban_cu', goc is not null, 'xu_cu', goc -> 'xu', 'qt', qt, 'tuoi_gio', round((tuoi / 3600)::numeric, 1)));
  select * into r from public.kt_nguoi k where k.nguoi = u and k.khu = p_khu for update;
  return r;
end;
$ham$;
revoke all on function rieng.kt_lay(text) from public, anon, authenticated;

-- Chơi lại từ đầu (Cài đặt): xoá kinh tế của mình ở khu; lần vào sau là người mới (không nhập lại bản lưu cũ).
create or replace function public.kt_choi_lai(p_khu text) returns jsonb language plpgsql volatile security definer set search_path = '' as $ham$
declare
  u uuid := auth.uid();
  xu bigint;
begin
  if u is null or not rieng.kt_bat(p_khu) then return jsonb_build_object('ok', false, 'loi', 'kt-tat'); end if;
  delete from public.kt_nguoi k where k.nguoi = u and k.khu = p_khu returning k.xu into xu;
  delete from public.kt_ve v where v.nguoi = u and v.khu = p_khu;
  insert into public.kt_da_nhap (nguoi, khu) values (u, p_khu) on conflict do nothing;
  perform rieng.kt_nk(u, p_khu, 'choiLai', true, -coalesce(xu, 0), null);
  return jsonb_build_object('ok', true);
end;
$ham$;
revoke all on function public.kt_choi_lai(text) from public, anon;
grant execute on function public.kt_choi_lai(text) to authenticated;
