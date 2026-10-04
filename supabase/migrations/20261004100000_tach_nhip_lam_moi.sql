-- Giới hạn tốc độ đăng nhập theo IP không được tính lần làm mới phiên, đăng xuất.
-- Bản 20261003140000 dùng chung khoá 'ip:<băm>' cho cả bốn việc: mỗi máy làm mới token khoảng 10 phút một lần cũng cộng vào trần
-- 30 lần đăng nhập, đăng ký mỗi 15 phút, nên nhiều người chung một IP (wifi nhà, trường, mạng 4G) bị báo "thử quá nhiều lần" dù
-- không nhập sai lần nào. Từ bản này: 'ip:' chỉ đếm đăng ký, đăng nhập (trần 30), 'ipr:' đếm làm mới, đăng xuất (trần 200).
-- Phần còn lại của hàm giữ nguyên.
create or replace function public.tai_khoan_xu_ly(p_viec text, p_nguoi uuid, p_ten text, p_mat_khau text, p_bam text, p_ip text)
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
  for k in select unnest(array[
    (case when p_viec in ('lam-moi','dang-xuat') then 'ipr:' else 'ip:' end) || p_ip,
    'ten:' || encode(extensions.digest(coalesce(p_ten,''), 'sha256'),'hex')
  ]) loop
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
