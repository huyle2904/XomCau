-- Tài khoản tên đăng nhập, không email: chỉ Edge Function (service_role) gọi hàm này.
create schema if not exists rieng;
revoke all on schema rieng from public, anon, authenticated;
create extension if not exists pgcrypto with schema extensions;
create table rieng.tai_khoan (
  nguoi uuid primary key references auth.users(id) on delete cascade,
  ten text unique not null check (ten ~ '^[a-z0-9_]{3,24}$'),
  mat_khau text not null,
  luc timestamptz not null default now()
);
create table rieng.phien_tai_khoan (
  ma uuid primary key default gen_random_uuid(),
  nguoi uuid not null references rieng.tai_khoan(nguoi) on delete cascade,
  bam text unique not null,
  het_han timestamptz not null default now() + interval '30 days'
);
create table rieng.nhip_dang_nhap (
  khoa text primary key,
  bat_dau timestamptz not null,
  dem integer not null
);
create table rieng.cau_hinh_auth (ma boolean primary key default true, bam_gia text not null);
insert into rieng.cau_hinh_auth values (true, extensions.crypt(gen_random_uuid()::text, extensions.gen_salt('bf',12)));
revoke all on all tables in schema rieng from public, anon, authenticated;

create function public.tai_khoan_xu_ly(p_viec text, p_nguoi uuid, p_ten text, p_mat_khau text, p_bam text, p_ip text)
returns jsonb language plpgsql security definer set search_path = '' as $ham$
declare
  u uuid;
  ten text;
  bam text;
  sid uuid;
  k text;
  n integer;
  tran integer;
  dung boolean;
begin
  if p_viec not in ('dang-ky','dang-nhap','lam-moi','dang-xuat') or p_ip !~ '^[a-f0-9]{64}$' then
    return jsonb_build_object('loi','khong-hop-le');
  end if;
  -- Khoá IP do gateway gửi, không nhận IP từ thân yêu cầu của trình duyệt.
  for k in select unnest(array['ip:' || p_ip, 'ten:' || encode(extensions.digest(coalesce(p_ten,''), 'sha256'),'hex')]) loop
    if p_viec in ('lam-moi','dang-xuat') and k like 'ten:%' then continue; end if;
    tran := case when p_viec in ('lam-moi','dang-xuat') then 200 when k like 'ip:%' then 30 else 10 end;
    insert into rieng.nhip_dang_nhap values (k, now(), 1)
    on conflict (khoa) do update set
      dem = case when rieng.nhip_dang_nhap.bat_dau < now() - interval '15 minutes' then 1 else rieng.nhip_dang_nhap.dem + 1 end,
      bat_dau = case when rieng.nhip_dang_nhap.bat_dau < now() - interval '15 minutes' then now() else rieng.nhip_dang_nhap.bat_dau end
    returning dem into n;
    if n > tran then return jsonb_build_object('loi','qua-nhanh'); end if;
  end loop;
  if p_bam is null or p_bam !~ '^[a-f0-9]{64}$' then return jsonb_build_object('loi','khong-hop-le'); end if;
  if p_viec in ('dang-ky','dang-nhap') then
    if p_ten is null or p_ten !~ '^[a-z0-9_]{3,24}$' or p_mat_khau is null or char_length(p_mat_khau) < 8 or octet_length(p_mat_khau) > 72 then
      return jsonb_build_object('loi',case when p_viec='dang-nhap' then 'dang-nhap-sai' else 'khong-hop-le' end);
    end if;
    if p_viec = 'dang-ky' then
      if p_nguoi is null or not exists(select 1 from auth.users where id=p_nguoi) then return jsonb_build_object('loi','can-phien-khach'); end if;
      begin
        insert into rieng.tai_khoan values (p_nguoi,p_ten,extensions.crypt(p_mat_khau,extensions.gen_salt('bf',12)),now());
      exception when unique_violation then return jsonb_build_object('loi','khong-dang-ky-duoc'); end;
      -- Cùng UID: mọi bản lưu, bạn bè, chặn giữ nguyên; cron không xoá tài khoản đã đăng ký.
      update auth.users set is_anonymous=false, raw_app_meta_data=coalesce(raw_app_meta_data,'{}') || jsonb_build_object('ten_dang_nhap',p_ten) where id=p_nguoi;
      u := p_nguoi; ten := p_ten;
    else
      select t.nguoi,t.ten,t.mat_khau into u,ten,bam from rieng.tai_khoan t where t.ten=p_ten;
      if bam is null then select bam_gia into bam from rieng.cau_hinh_auth where ma; end if;
      dung := extensions.crypt(p_mat_khau,bam)=bam;
      if u is null or not dung then return jsonb_build_object('loi','dang-nhap-sai'); end if;
    end if;
    insert into rieng.phien_tai_khoan(nguoi,bam) values(u,p_bam) returning ma into sid;
  else
    select s.nguoi,t.ten,s.ma into u,ten,sid from rieng.phien_tai_khoan s join rieng.tai_khoan t on t.nguoi=s.nguoi
      where s.bam=p_bam and s.het_han>now();
    if u is null then return jsonb_build_object('loi','phien-het-han'); end if;
    if p_viec='dang-xuat' then delete from rieng.phien_tai_khoan where ma=sid; return jsonb_build_object('ok',true); end if;
  end if;
  return jsonb_build_object('nguoi',u,'ten',ten,'phien',sid);
end;
$ham$;
revoke all on function public.tai_khoan_xu_ly(text,uuid,text,text,text,text) from public,anon,authenticated;
grant execute on function public.tai_khoan_xu_ly(text,uuid,text,text,text,text) to service_role;
select cron.schedule('xom-cau-don-phien-tai-khoan','47 20 * * *', $viec$
  delete from rieng.phien_tai_khoan where het_han < now();
  delete from rieng.nhip_dang_nhap where bat_dau < now() - interval '1 day';
$viec$);
