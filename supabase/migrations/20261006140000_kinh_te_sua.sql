-- Kinh tế máy chủ: tra lịch Trời đổi bằng lượt bắt đầu gần nhất (chỉ mục map, bat_dau) thay vì quét cả lịch của map.
create or replace function rieng.kt_troi_dang(p_map text, p_t bigint) returns text language plpgsql stable security definer set search_path = '' as $ham$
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
  return (select x.kieu from (select t.kieu, t.ket_thuc from public.kt_troi_doi t where t.map = p_map and t.bat_dau <= p_t
    order by t.bat_dau desc limit 1) x where x.ket_thuc > p_t);
end;
$ham$;
revoke all on function rieng.kt_troi_dang(text, bigint) from public, anon, authenticated;
