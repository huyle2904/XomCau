-- Kênh người chơi, nhà, loa chạy trên Cloudflare Durable Objects (choi-chung/cloudflare). Supabase giữ chỗ ngồi, chat, bạn bè.
-- co_cho_kenh: Worker gọi bằng chính JWT người vào, một lần lúc mở WebSocket; đúng luật RLS co_cho_trong_kenh nhưng buộc cả
-- phiên (Worker đóng dấu `i` từ đây, client không tự khai phiên của người khác).
create function public.co_cho_kenh(p_phien text, p_kenh text)
returns boolean
language sql
stable
security definer
set search_path = ''
as $ham$
  select exists(
    select 1 from public.cho_ngoi c
    where c.nguoi = auth.uid() and c.phien = p_phien and c.het_han > now()
      and (p_kenh = 'map:' || c.khu || ':' || c.map or (c.map like 'nha-%' and p_kenh = 'nha:' || c.khu || ':' || substr(c.map, 5)))
  );
$ham$;
revoke all on function public.co_cho_kenh(text, text) from public, anon;
grant execute on function public.co_cho_kenh(text, text) to authenticated;

-- Loa toàn xóm: trigger vẫn kiểm như cũ; phát vào Supabase Realtime (đường ?rt=sb) và thêm POST sang Worker (đường Cloudflare)
-- bằng pg_net sau commit. URL và khoá ở Vault ('rt_url', 'rt_loa_khoa', đặt bằng choi-chung/cong-cu/dat_khoa_rt.py); thiếu
-- thì chỉ phát Supabase. Lỗi pg_net không làm hỏng lần chèn loa.
create extension if not exists pg_net with schema extensions;
create or replace function public.phat_loa_xom()
returns trigger language plpgsql security definer set search_path = '' as $ham$
declare
  v jsonb;
  u text;
  k text;
begin
  v := case when new.qt then jsonb_build_object('qt', true, 't', new.tin)
    else jsonb_build_object('i', new.phien, 'ten', new.ten, 'loai', new.loai, 'cm', new.cm, 'map', new.map) end;
  perform realtime.send(v, 'loa', 'loa:' || new.khu, true);
  begin
    select s.decrypted_secret into u from vault.decrypted_secrets s where s.name = 'rt_url';
    select s.decrypted_secret into k from vault.decrypted_secrets s where s.name = 'rt_loa_khoa';
    if u is not null and k is not null then
      perform net.http_post(
        url := u || '/loa?khu=' || new.khu,
        body := v,
        headers := jsonb_build_object('Content-Type', 'application/json', 'Authorization', 'Bearer ' || k),
        timeout_milliseconds := 5000);
    end if;
  exception when others then
    raise warning 'phat_loa_xom: pg_net %', sqlerrm;
  end;
  return null;
end;
$ham$;
