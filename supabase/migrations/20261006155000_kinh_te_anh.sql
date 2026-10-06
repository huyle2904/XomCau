-- Kinh tế máy chủ: ảnh kinh tế đổi thuCung.no (hết no lúc ms, như doUong) thành giây còn lại như S.thuCung.no.
create or replace function rieng.kt_anh(r public.kt_nguoi) returns jsonb language plpgsql stable security definer set search_path = '' as $ham$
declare
  khoa jsonb := rieng.kt_mang(rieng.kt_dl('kinhTe') -> 'khoa');
  s jsonb := jsonb_build_object('xu', r.xu, 'cap', r.cap, 'kn', r.kn, 'knMax', r.kn_max);
  k text;
  -- { id: hết hạn ms } -> { id: giây còn lại }, bỏ món đã hết
  giay_con constant text := 'select coalesce(jsonb_object_agg(u.key, ceil((rieng.kt_so(u.value) - rieng.kt_ms()) / 1000.0)), ''{}'') from jsonb_each(rieng.kt_doi($1)) u where rieng.kt_so(u.value) > rieng.kt_ms()';
  v jsonb;
begin
  for k in select jsonb_array_elements_text(khoa) loop
    if k in ('xu', 'cap', 'kn', 'knMax') then continue; end if;
    if k = 'gio' then
      s := s || jsonb_build_object('gio', coalesce((select jsonb_agg(jsonb_build_object('k', c.id, 'id', c.loai, 'cm', c.cm,
        'luc', to_char(c.luc at time zone 'Asia/Ho_Chi_Minh', 'HH24:MI')) order by c.luc desc, c.id)
        from public.kt_ca c where c.nguoi = r.nguoi and c.khu = r.khu and c.cho = 'gio'), '[]'));
    elsif k = 'beCa' then
      s := s || jsonb_build_object('beCa', jsonb_build_object('bac', rieng.kt_so(r.du -> 'beCa' -> 'bac'),
        'ca', coalesce((select jsonb_agg(jsonb_build_object('k', c.id, 'id', c.loai, 'cm', c.cm,
          'luc', floor(extract(epoch from c.luc) * 1000)) order by c.luc, c.id)
          from public.kt_ca c where c.nguoi = r.nguoi and c.khu = r.khu and c.cho = 'be'), '[]')));
    elsif k = 'doUong' then
      execute giay_con into v using r.du -> 'doUong';
      s := s || jsonb_build_object('doUong', v);
    elsif k = 'thuCung' and r.du ? 'thuCung' then
      execute giay_con into v using r.du -> 'thuCung' -> 'no';
      s := s || jsonb_build_object('thuCung', rieng.kt_doi(r.du -> 'thuCung') || jsonb_build_object('no', v));
    elsif r.du ? k then
      s := s || jsonb_build_object(k, r.du -> k);
    end if;
  end loop;
  return s;
end;
$ham$;
revoke all on function rieng.kt_anh(public.kt_nguoi) from public, anon, authenticated;
