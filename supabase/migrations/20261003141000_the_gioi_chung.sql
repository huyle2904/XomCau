-- Một thế giới: mọi người cùng map dùng cùng kênh, không số phòng, không sức chứa hay chia shard.
-- Các migration cũ giữ lịch sử; migration này cắt hẳn hợp đồng phòng.
drop function public.vao_phong(text,text,text,integer,boolean,integer,integer,integer,real);
drop function public.ds_phong(text,text);
alter function public.roi_phong(text) rename to roi_map;
alter function public.nguoi_cung_phong(text) rename to nguoi_cung_map;

create function public.vao_map(p_phien text,p_khu text,p_map text)
returns integer language plpgsql security definer set search_path='' as $ham$
declare u uuid := auth.uid();
begin
  if u is null then raise exception 'can dang nhap' using errcode='28000'; end if;
  if p_phien is null or p_phien !~ '^[a-z0-9]{8,40}$' or p_khu is null or p_khu not in ('that','thu') or p_map is null or p_map !~ '^[a-z0-9-]{2,40}$' then
    raise exception 'map khong hop le' using errcode='22023';
  end if;
  perform pg_advisory_xact_lock(hashtext('xom-cau:map:' || p_khu || ':' || p_map));
  delete from public.cho_ngoi where het_han<now();
  delete from public.cho_ngoi c where c.nguoi=u and c.phien=p_phien;
  delete from public.cho_ngoi c where c.nguoi=u and c.phien in (select phien from public.cho_ngoi where nguoi=u order by vao_luc desc offset 3);
  insert into public.cho_ngoi(nguoi,phien,khu,map,het_han) values(u,p_phien,p_khu,p_map,now()+interval '150 seconds');
  return (select count(*)::integer from public.cho_ngoi where khu=p_khu and map=p_map and het_han>now());
end;
$ham$;
revoke all on function public.vao_map(text,text,text) from public,anon;
grant execute on function public.vao_map(text,text,text) to authenticated;

-- Chỉ bỏ các cột/so sánh số phòng trong thân hàm đã triển khai.
-- Giữ nguyên toàn bộ logic bạn bè và kiểm duyệt hiện tại.
do $migration$
declare nom text; corps text;
begin
  foreach nom in array array['nguoi_cung_map','bao_nguoi','gui_ket_ban','quan_he','chan_nguoi','kiem_tin_chat','kiem_bao_cao','bo_chan_phien','kiem_loa_xom','phat_loa_xom'] loop
    select pg_get_functiondef(p.oid) into strict corps from pg_proc p join pg_namespace n on n.oid=p.pronamespace where n.nspname='public' and p.proname=nom;
    corps := replace(corps,'public.nguoi_cung_phong(', 'public.nguoi_cung_map(');
    corps := replace(corps,' and m.so = c.so','');
    corps := replace(corps,', x.so','');
    corps := replace(corps,$txt$ || ':' || c.so$txt$,'');
    corps := replace(corps,E'  new.so := c.so;\n','');
    corps := replace(corps,$txt$, 'so', new.so$txt$,'');
    execute corps;
  end loop;
end;
$migration$;

drop function public.ds_ban(text);
create function public.ds_ban(p_khu text)
returns table(ma uuid,ten text,tp jsonb,cap integer,dang_choi boolean,map text,phien text,luc timestamptz)
language sql stable security definer set search_path='' as $ham$
  select b.ban,coalesce(h.ten,'Bạn câu'),coalesce(h.tp,'{}'::jsonb),coalesce(h.cap,1),c.phien is not null,c.map,c.phien,coalesce(h.luc,b.luc)
  from public.ban_be b left join public.ho_so_cong_khai h on h.nguoi=b.ban
  left join lateral (select x.phien,x.map from public.cho_ngoi x where x.nguoi=b.ban and x.khu=p_khu and x.het_han>now() order by x.vao_luc desc limit 1) c on true
  where b.nguoi=auth.uid();
$ham$;
revoke all on function public.ds_ban(text) from public,anon;
grant execute on function public.ds_ban(text) to authenticated;

create or replace function public.co_cho_trong_kenh(p_kenh text)
returns boolean language sql stable security definer set search_path='' as $ham$
  select exists(select 1 from public.cho_ngoi c where c.nguoi=auth.uid() and c.het_han>now() and p_kenh='map:' || c.khu || ':' || c.map);
$ham$;
drop policy "nguoi co cho nhan tin may chu" on realtime.messages;
create policy "nguoi co cho nhan tin may chu" on realtime.messages for select to authenticated using (
  extension='broadcast' and (select realtime.topic()) like 'mc:%'
  and (select public.co_cho_trong_kenh('map:' || substr((select realtime.topic()),4)))
);
drop policy "nguoi co cho nhan tin phong" on realtime.messages;
drop policy "nguoi co cho gui tin phong" on realtime.messages;
create policy "nguoi trong map nhan tin" on realtime.messages for select to authenticated using (
  extension in ('broadcast','presence') and (select public.co_cho_trong_kenh((select realtime.topic())))
);
create policy "nguoi trong map gui tin" on realtime.messages for insert to authenticated with check (
  extension in ('broadcast','presence') and (select public.co_cho_trong_kenh((select realtime.topic())))
);
drop index public.cho_ngoi_phong;
alter table public.cho_ngoi drop column so;
alter table public.loa_xom drop column so;
create index cho_ngoi_map on public.cho_ngoi(khu,map);
-- Chat cũ giữ lịch sử; tin mới chỉ dùng '<khu>:<map>'.
comment on column public.tin_chat.kenh is '<khu>:<map>, đặt bởi trigger từ chỗ đang đứng';
