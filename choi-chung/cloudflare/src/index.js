// Worker xom-cau-realtime: mở WebSocket vào Durable Object của kênh (choi-chung/README.md mục "Đường truyền Cloudflare").
// /ws?khu=thu|that&kenh=map:<map>|nha:<uid>|loa&phien=<phiên>&token=<JWT Supabase>
//   kiểm Origin, JWT ES256 qua JWKS công khai (sub = uid), rồi co_cho_kenh bằng chính JWT (chỗ còn hạn của đúng phiên trong
//   đúng kênh) trước khi chuyển vào DO; từ chối thì vẫn nhận WebSocket rồi đóng với mã 44xx để client biết lý do.
// POST /loa?khu=: chỉ trigger phat_loa_xom (pg_net, khoá LOA_KHOA) gọi; DO loa phát cho mọi người của khu.
import D from '../../du-lieu.json';
import { KenhChoi, LoaXom } from './kenh.js';

export { KenhChoi, LoaXom };

const KHU = new Set(['thu', 'that']);
const RE_KENH = /^(map:(?!nha-)[a-z0-9-]{2,40}|nha:[0-9a-f-]{36}|loa)$/;
const RE_PHIEN = /^[a-z0-9]{8,40}$/;
const RE_UID = /^[0-9a-f-]{36}$/;
const NGUON = new Set(D.thoiGianThuc.nguon);
const nguonDuoc = (o) => !!o && (NGUON.has(o) || /^http:\/\/(127\.0\.0\.1|localhost)(:\d{1,5})?$/.test(o));

// ---------- JWT ES256 (JWKS cache 10 phút; kid lạ thì nạp lại, tối đa 30 giây một lần) ----------
const b64 = (s) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/') + '='.repeat((4 - (s.length % 4)) % 4)), (c) => c.charCodeAt(0));
let jwks = new Map();
let jwksLuc = 0;
let jwksDang = null;
async function napJwks() {
  const r = await fetch(`${D.mayChu.url}/auth/v1/.well-known/jwks.json`, { cf: { cacheTtl: 600 } });
  if (!r.ok) throw new Error(`jwks ${r.status}`);
  const moi = new Map();
  for (const k of (await r.json()).keys || []) {
    if (k.kty !== 'EC' || k.crv !== 'P-256' || !k.kid) continue;
    moi.set(k.kid, await crypto.subtle.importKey('jwk', { kty: k.kty, crv: k.crv, x: k.x, y: k.y }, { name: 'ECDSA', namedCurve: 'P-256' }, false, ['verify']));
  }
  jwks = moi;
  jwksLuc = Date.now();
}
async function khoaKy(kid) {
  const now = Date.now();
  if (now - jwksLuc > 600000 || (!jwks.has(kid) && now - jwksLuc > 30000)) {
    jwksDang ??= napJwks().finally(() => { jwksDang = null; });
    await jwksDang.catch(() => {});
  }
  return jwks.get(kid);
}
// uid nếu token hợp lệ (ES256, chưa hết hạn, role authenticated), không thì null
async function kiemJwt(tok) {
  const p = (tok || '').split('.');
  if (p.length !== 3) return null;
  try {
    const dau = JSON.parse(new TextDecoder().decode(b64(p[0])));
    const than = JSON.parse(new TextDecoder().decode(b64(p[1])));
    if (dau.alg !== 'ES256') return null;
    const k = await khoaKy(dau.kid);
    if (!k) return null;
    const dung = await crypto.subtle.verify({ name: 'ECDSA', hash: 'SHA-256' }, k, b64(p[2]), new TextEncoder().encode(`${p[0]}.${p[1]}`));
    const now = Date.now() / 1000;
    if (!dung || !(than.exp > now - 5) || than.role !== 'authenticated' || !RE_UID.test(than.sub || '')) return null;
    if (than.iss && than.iss !== `${D.mayChu.url}/auth/v1`) return null;
    return than.sub;
  } catch {
    return null;
  }
}

// Nhận WebSocket rồi đóng ngay với mã lý do (trình duyệt không đọc được mã HTTP của lần nâng cấp bị từ chối).
function tuChoi(ma, ly) {
  const [c, s] = Object.values(new WebSocketPair());
  s.accept();
  s.close(ma, ly);
  return new Response(null, { status: 101, webSocket: c });
}

async function coCho(tok, phien, kenh) {
  const r = await fetch(`${D.mayChu.url}/rest/v1/rpc/co_cho_kenh`, {
    method: 'POST',
    headers: { apikey: D.mayChu.khoa, Authorization: `Bearer ${tok}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ p_phien: phien, p_kenh: kenh }),
  });
  if (r.status === 401) return 'token';
  if (!r.ok) return 'loi';
  return (await r.json()) === true ? 'co' : 'khong';
}

async function vaoKenh(req, env, url) {
  if (req.headers.get('Upgrade') !== 'websocket') return new Response('can websocket', { status: 426 });
  if (!nguonDuoc(req.headers.get('Origin'))) return new Response('nguon', { status: 403 });
  const q = url.searchParams;
  const khu = q.get('khu');
  const kenh = q.get('kenh') || '';
  const phien = q.get('phien') || '';
  if (!KHU.has(khu) || !RE_KENH.test(kenh) || (kenh !== 'loa' && !RE_PHIEN.test(phien))) return tuChoi(4400, 'sai');
  const tok = q.get('token');
  const uid = await kiemJwt(tok);
  if (!uid) return tuChoi(4401, 'token');
  if (kenh !== 'loa') {
    const kq = await coCho(tok, phien, `${kenh.slice(0, 3)}:${khu}:${kenh.slice(4)}`).catch(() => 'loi');
    if (kq === 'token') return tuChoi(4401, 'token');
    if (kq === 'loi') return tuChoi(4503, 'may-chu');
    if (kq === 'khong') return tuChoi(4403, 'khong-cho');
  }
  const ns = kenh === 'loa' ? env.LOA : env.KENH;
  const stub = ns.get(ns.idFromName(`${khu}:${kenh}`), { locationHint: 'apac' });
  const h = new Headers(req.headers);
  h.set('x-uid', uid);
  h.set('x-phien', phien);
  h.set('x-kenh', kenh);
  return stub.fetch(new Request(req.url, { headers: h }));
}

async function phatLoa(req, env, url) {
  const khoa = env.LOA_KHOA ? new TextEncoder().encode(`Bearer ${env.LOA_KHOA}`) : null;
  const gui = new TextEncoder().encode(req.headers.get('Authorization') || '');
  if (!khoa || gui.length !== khoa.length || !crypto.subtle.timingSafeEqual(gui, khoa)) return new Response('khoa', { status: 401 });
  const khu = url.searchParams.get('khu');
  if (!KHU.has(khu)) return new Response('khu', { status: 400 });
  const than = await req.text();
  if (than.length > D.thoiGianThuc.tinToiDa) return new Response('dai', { status: 413 });
  try {
    if (typeof JSON.parse(than) !== 'object') throw 0;
  } catch {
    return new Response('json', { status: 400 });
  }
  const stub = env.LOA.get(env.LOA.idFromName(`${khu}:loa`), { locationHint: 'apac' });
  return stub.fetch('https://loa/phat', { method: 'POST', body: than });
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === '/ws') return vaoKenh(req, env, url);
    if (url.pathname === '/loa' && req.method === 'POST') return phatLoa(req, env, url);
    if (url.pathname === '/') return new Response('xom-cau-realtime\n');
    return new Response('khong co', { status: 404 });
  },
};
