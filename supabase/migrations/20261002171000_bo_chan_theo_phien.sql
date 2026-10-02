-- Bỏ chặn người đang cùng phòng ngay từ thẻ người (client chỉ biết phiên, không biết id người đó).
create or replace function public.bo_chan_phien(p_phien text)
returns boolean
language plpgsql
security definer
set search_path = ''
as $ham$
declare
  b uuid := public.nguoi_cung_phong(p_phien);
begin
  if b is null then
    return false;
  end if;
  delete from public.chan x where x.nguoi = auth.uid() and x.bi_chan = b;
  return found;
end;
$ham$;
revoke all on function public.bo_chan_phien(text) from public, anon;
grant execute on function public.bo_chan_phien(text) to authenticated;
