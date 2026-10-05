// Chỉ máy chủ đọc SUPABASE_SERVICE_ROLE_KEY và XOMCAU_SIGNING_JWK từ secret Edge.
import { createClient, type SupabaseClient } from 'supabase';
import { importJWK, SignJWT } from 'jose';

const headers = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'authorization, apikey, content-type, x-client-info', 'Access-Control-Allow-Methods': 'POST, OPTIONS', 'Content-Type': 'application/json', 'Cache-Control': 'no-store' };
const reply = (status: number, body: object) => new Response(JSON.stringify(body), { status, headers });
const hash = async (s: string) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))].map(v => v.toString(16).padStart(2, '0')).join('');
const env = (name: string) => {
  const v = Deno.env.get(name);
  if (!v) throw new Error(`thiếu secret ${name}`);
  return v;
};
let sb: SupabaseClient | null = null;
let signer: { jwk: { kid: string }, key: CryptoKey | Uint8Array } | null = null;
async function machine() {
  sb ||= createClient(env('SUPABASE_URL'), env('SUPABASE_SERVICE_ROLE_KEY'), { auth: { persistSession: false, autoRefreshToken: false } });
  if (!signer) {
    // Secret giữ nguyên JWK đã nhập vào project; WebCrypto chỉ nhận khoá riêng với key_ops sign.
    const { key_ops: _bo, use: _dung, ...jwk } = JSON.parse(env('XOMCAU_SIGNING_JWK'));
    signer = { jwk, key: await importJWK({ ...jwk, key_ops: ['sign'] }, 'ES256') };
  }
  return { sb, signer, url: env('SUPABASE_URL') };
}

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response(null, { headers });
  if (req.method !== 'POST') return reply(405, { loi: 'khong-hop-le' });
  let m;
  try {
    m = await machine();
  } catch (e) {
    console.error('tai-khoan: cấu hình', (e as Error).message);
    return reply(503, { loi: 'may-chu-ban', buoc: 'cau-hinh' });
  }
  try {
    const raw = await req.text();
    if (raw.length > 2048) return reply(400, { loi: 'khong-hop-le' });
    const body = JSON.parse(raw);
    const viec = body.viec;
    if (!['dang-ky', 'dang-nhap', 'lam-moi', 'dang-xuat'].includes(viec)) return reply(400, { loi: 'khong-hop-le' });
    const ten = typeof body.ten === 'string' ? body.ten.trim().toLowerCase() : '';
    const password = typeof body.matKhau === 'string' ? body.matKhau : '';
    let uid: string | null = null;
    if (viec === 'dang-ky') {
      const bearer = req.headers.get('authorization')?.replace(/^Bearer\s+/i, '') || '';
      const { data, error } = await m.sb.auth.getUser(bearer);
      if (error || !data.user || !data.user.is_anonymous) return reply(401, { loi: 'can-phien-khach' });
      uid = data.user.id;
    }
    let token: string;
    if (viec === 'dang-ky' || viec === 'dang-nhap') {
      token = [...crypto.getRandomValues(new Uint8Array(32))].map(v => v.toString(16).padStart(2, '0')).join('');
    } else {
      if (typeof body.phien !== 'string' || !/^[a-f0-9]{64}$/.test(body.phien)) return reply(401, { loi: 'phien-het-han' });
      token = body.phien;
    }
    // IP do gateway đặt, không nhận khoá giới hạn từ JSON của trình duyệt.
    const ip = req.headers.get('cf-connecting-ip') || req.headers.get('x-forwarded-for')?.split(',')[0].trim() || 'unknown';
    const { data, error } = await m.sb.rpc('tai_khoan_xu_ly', {
      p_viec: viec, p_nguoi: uid, p_ten: ten, p_mat_khau: password,
      p_bam: await hash(token), p_ip: await hash(ip),
    });
    if (error) {
      console.error('tai-khoan: rpc', error.code, error.message);
      return reply(503, { loi: 'may-chu-ban', buoc: 'rpc', ma: error.code });
    }
    if (data.loi === 'bi-khoa') return reply(403, { loi: 'bi-khoa', lyDo: data.ly_do || '', denLuc: data.den_luc || null });
    if (data.loi) return reply(data.loi === 'qua-nhanh' ? 429 : data.loi === 'dang-nhap-sai' || data.loi === 'phien-het-han' ? 401 : 400, { loi: data.loi });
    if (viec === 'dang-xuat') return reply(200, { ok: true });
    const now = Math.floor(Date.now() / 1000);
    const access = await new SignJWT({ role: 'authenticated', session_id: data.phien, is_anonymous: false, app_metadata: { ten_dang_nhap: data.ten } })
      .setProtectedHeader({ alg: 'ES256', kid: m.signer.jwk.kid, typ: 'JWT' })
      .setSubject(data.nguoi).setAudience('authenticated').setIssuer(`${m.url}/auth/v1`).setIssuedAt(now).setExpirationTime(now + 600).sign(m.signer.key);
    return reply(200, { access_token: access, refresh_token: token, expires_at: now + 600, user: { id: data.nguoi, is_anonymous: false, app_metadata: { ten_dang_nhap: data.ten } } });
  } catch (e) {
    console.error('tai-khoan: xử lý', (e as Error).message);
    return reply(400, { loi: 'khong-hop-le' });
  }
});
