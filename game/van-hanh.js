// Báo lỗi tự động và thống kê chơi (choi-chung/README.md mục Vận hành): gom rồi gửi qua RPC ghi_loi, ghi_su_kien.
// Chỉ gửi sau batVanHanh (choi.js gọi khi có lưu mây, tức không ?mang=0). Không gửi chat, mật khẩu, tên.
// Số liệu nhịp ở `vanHanh` của choi-chung/du-lieu.json.
import { layPhien, nghePhien } from './may-chu.js';
import { laDienThoai } from './gui-co.js';
import { buocHienTai, ngheSu } from './nhiem-vu.js';

const PHIEN = (crypto.randomUUID?.() || `${Math.random()}${Date.now()}`).replace(/[^a-z0-9]/g, '').slice(0, 32);
let D = null;
let CF = null;
let S = null;
let G = null;
let layMap = () => null;
let tok = null; // access token gần nhất (gửi keepalive lúc rời trang không chờ được layPhien)
const loi = new Map(); // dấu -> { tin, stack, map, dem }
const daGuiLoi = new Set();
let henLoi = 0;
const sk = []; // { loai, map, so, du, luc }
let phienBan = null;

const mapNay = () => { try { return layMap() || null; } catch { return null; } };
export const thietBi = () => ({
  loai: laDienThoai() ? 'dien-thoai' : 'may-tinh', w: innerWidth, h: innerHeight, dpr: Math.round(devicePixelRatio * 1000) / 1000,
  ua: navigator.userAgent.replace(/\s*\([^)]*\)\s*/g, ' ').replace(/(AppleWebKit|KHTML|like Gecko|Mozilla)\S*/g, '').replace(/\s+/g, ' ').trim().slice(0, 120),
});

async function rpc(ten, than, keepalive = false) {
  if (!keepalive) {
    try { tok = (await layPhien(D))?.access_token || null; } catch { /* phiên hết hạn: gửi như khách */ }
  }
  const r = await fetch(`${D.mayChu.url}/rest/v1/rpc/${ten}`, {
    method: 'POST', keepalive,
    headers: { apikey: D.mayChu.khoa, 'Content-Type': 'application/json', ...(tok && { Authorization: `Bearer ${tok}` }) },
    body: JSON.stringify(than),
  });
  if (!r.ok) throw new Error(`${ten} ${r.status}`);
}

// ---------- lỗi ----------
// Phiên bản game: ETag/Last-Modified của choi.js (Vercel đổi khi nội dung đổi), đọc một lần lúc gửi lỗi đầu tiên.
async function layPhienBan() {
  if (phienBan !== null) return phienBan;
  try {
    const r = await fetch(new URL('./choi.js', import.meta.url), { method: 'HEAD', cache: 'no-cache' });
    phienBan = (r.headers.get('etag') || r.headers.get('last-modified') || '').replace(/[^\w:. -]/g, '').slice(0, 40);
  } catch { phienBan = ''; }
  return phienBan;
}
export function baoLoi(tin, stack = null) {
  tin = String(tin ?? '');
  if (!stack && tin.includes('\n')) [tin, stack] = [tin.slice(0, tin.indexOf('\n')), tin.slice(tin.indexOf('\n') + 1)];
  tin = tin.trim().slice(0, 500);
  if (!tin) return;
  stack = stack ? String(stack).slice(0, 2048) : null;
  const dau = `${tin}|${(stack || '').split('\n')[0]}`;
  const c = loi.get(dau);
  if (c) c.dem++;
  else {
    if (!daGuiLoi.has(dau) && daGuiLoi.size + loi.size >= (CF?.loiToiDaPhien ?? 20)) return;
    loi.set(dau, { tin, stack, map: mapNay(), dem: 1 });
  }
  if (D && !henLoi) henLoi = setTimeout(guiLoi, CF.loiGomGiay * 1000);
}
async function guiLoi(keepalive = false) {
  clearTimeout(henLoi);
  henLoi = 0;
  if (!D || !loi.size) return;
  const lo = [...loi.entries()];
  loi.clear();
  for (const [dau] of lo) daGuiLoi.add(dau);
  try {
    await rpc('ghi_loi', { p_phien: PHIEN, p_phien_ban: keepalive ? phienBan || '' : await layPhienBan(), p_thiet_bi: thietBi(), p_lo: lo.map(([, v]) => v) }, keepalive);
  } catch { /* mạng lỗi: bỏ, không chặn game */ }
}

// ---------- thống kê ----------
// loai: vao_game, dang_ky, nguoi_moi_buoc, phien, cau_duoc, ban, mua, doi_map, tai_xong, fps; so: số chính; du: object nhỏ
export function ghiSuKien(loai, { so = null, du = null, map } = {}) {
  sk.push({ loai, map: map === undefined ? mapNay() : map, so, du, luc: Date.now() });
  if (sk.length > 300) sk.splice(0, sk.length - 300);
}
async function guiSuKien(keepalive = false) {
  if (!D || !sk.length) return;
  if (!keepalive) {
    try { tok = (await layPhien(D))?.access_token || null; } catch { tok = null; }
  }
  if (!tok) return; // chưa có phiên (khách chưa nối): giữ lại lần sau
  const lo = sk.splice(0, 100);
  const bay = Date.now();
  try {
    await rpc('ghi_su_kien', { p_lo: lo.map(({ luc, ...e }) => ({ ...e, t: Math.min(600000, bay - luc) })) }, keepalive);
  } catch {
    if (!keepalive) sk.unshift(...lo.filter((e) => bay - e.luc < 540000)); // gửi lại lần sau nếu còn trong 9 phút
  }
}
let daVao = false;
let tFps = { dem: 0, giay: 0, t: 0 };
// vào game (choi.js vaoGame): sự kiện vao_game rồi bắt đầu nhịp phiên, fps, theo dõi map, bước người mới, xu tiêu
export function daVaoGame() {
  if (daVao) return;
  daVao = true;
  const tb = thietBi();
  ghiSuKien('vao_game', { du: { may: tb.loai, w: tb.w, h: tb.h, dpr: tb.dpr } });
  let map = mapNay();
  let xu = S?.xu ?? 0;
  let buoc = buocHienTai()?.v.id || null;
  setInterval(() => {
    if (!S) return;
    const m = mapNay();
    if (m && m !== map) { ghiSuKien('doi_map', { du: { tu: map } }); map = m; }
    if (S.xu < xu) ghiSuKien('mua', { so: xu - S.xu, du: { loai: G?.dangMo() || 'khac' } });
    xu = S.xu;
    const b = buocHienTai()?.v.id || null;
    if (b !== buoc) { if (buoc) ghiSuKien('nguoi_moi_buoc', { du: { buoc } }); buoc = b; }
  }, 2000);
  const khung = (t) => {
    if (document.visibilityState === 'visible') {
      if (tFps.t) { tFps.dem++; tFps.giay += Math.min(0.25, (t - tFps.t) / 1000); }
      tFps.t = t;
    }
    requestAnimationFrame(khung);
  };
  requestAnimationFrame(khung);
  document.addEventListener('visibilitychange', () => { tFps.t = 0; });
  setInterval(() => {
    const giay = tFps.giay;
    if (giay >= 30) {
      ghiSuKien('phien', { so: Math.round(giay / 6) / 10 });
      ghiSuKien('fps', { so: Math.round((tFps.dem / giay) * 10) / 10, du: { may: thietBi().loai } });
    }
    tFps = { dem: 0, giay: 0, t: tFps.t };
  }, (CF?.phienPhut ?? 5) * 60000);
}
let daTai = false;
export function xongTai() {
  if (daTai) return;
  daTai = true;
  ghiSuKien('tai_xong', { so: Math.round(performance.now()), du: { may: thietBi().loai } });
}

// ---------- bật ----------
export function batVanHanh(o) {
  ({ D, S, G } = o);
  layMap = o.layMap;
  CF = D.vanHanh;
  let nguoi = null;
  layPhien(D).then((s) => { tok = s?.access_token || null; nguoi = s ? { id: s.user.id, an: !!s.user.is_anonymous } : null; }, () => {});
  nghePhien((s) => {
    tok = s?.access_token || null;
    const moi = s ? { id: s.user.id, an: !!s.user.is_anonymous } : null;
    if (nguoi?.an && moi && !moi.an && moi.id === nguoi.id) ghiSuKien('dang_ky'); // cùng UID khách thành tài khoản
    nguoi = moi;
  });
  ngheSu((loai, du) => {
    if (loai === 'cauDuoc') ghiSuKien('cau_duoc', { du: { loai: du.id, bac: du.hiem }, map: du.map ?? mapNay() });
    else if (loai === 'ban' && du.xu) ghiSuKien('ban', { so: du.xu, du: { mon: du.so || 1 } });
  });
  if (loi.size) henLoi = setTimeout(guiLoi, CF.loiGomGiay * 1000);
  setInterval(() => guiSuKien(), CF.skLoGiay * 1000);
  const roi = () => { guiLoi(true); guiSuKien(true); };
  addEventListener('pagehide', roi);
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') roi(); });
  if (new URLSearchParams(location.search).get('thuLoi') === '1') setTimeout(() => { throw new Error('Lỗi thử báo lỗi tự động (?thuLoi=1)'); }, 3000);
}
