// Một client dữ liệu/Reatime dùng JWT hiện tại; GoTrue riêng chỉ quản lý phiên khách.
// Tài khoản tên đăng nhập do Edge Function xác thực, không có email giả hay mật khẩu lưu trên máy.
export const KHOA_PHIEN = 'xom-cau:phien-mang';
export const KHOA_TAI_KHOAN = 'xom-cau:tai-khoan';
const doc = () => { try { return JSON.parse(localStorage.getItem(KHOA_TAI_KHOAN) || 'null'); } catch { return null; } };
export const coPhienLuu = () => !!doc() || !!localStorage.getItem(KHOA_PHIEN);
let hua = null;
let khach = null;
let client = null;
let D = null;
let phien = doc();
let dangMoi = null;
const nghe = new Set();
function phat(s) {
  if (client && s?.access_token) client.realtime.setAuth(s.access_token);
  for (const f of nghe) f(s);
}
export function nghePhien(f) { nghe.add(f); return () => nghe.delete(f); }
async function goi(viec, than = {}, bearer = '') {
  const r = await fetch(`${D.mayChu.url}/functions/v1/tai-khoan`, {
    method: 'POST', headers: { apikey: D.mayChu.khoa, 'Content-Type': 'application/json', ...(bearer && { Authorization: `Bearer ${bearer}` }) },
    body: JSON.stringify({ viec, ...than }),
  });
  const du = await r.json();
  if (!r.ok) throw Object.assign(new Error(du.loi || 'may-chu-ban'), { code: du.loi || 'may-chu-ban' });
  return du;
}
function giu(s) {
  phien = s;
  if (s) localStorage.setItem(KHOA_TAI_KHOAN, JSON.stringify(s));
  else localStorage.removeItem(KHOA_TAI_KHOAN);
  phat(s);
  return s;
}
export function layMayChu(duLieu) {
  D ||= duLieu;
  hua ||= (async () => {
    const { createClient } = await import('./vendor/supabase-js-2.117.2.min.js');
    khach = createClient(D.mayChu.url, D.mayChu.khoa, {
      auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: false, storageKey: KHOA_PHIEN },
    });
    khach.auth.onAuthStateChange((_, s) => { if (!phien) phat(s); });
    client = createClient(D.mayChu.url, D.mayChu.khoa, {
      accessToken: async () => (await layPhien(D))?.access_token || null,
      realtime: { worker: true },
    });
    setInterval(() => { if (phien) layPhien(D).catch(() => {}); }, 30000);
    return client;
  })();
  return hua;
}
export async function layPhien(duLieu) {
  await layMayChu(duLieu);
  if (!phien) return (await khach.auth.getSession()).data.session;
  if (phien.expires_at * 1000 > Date.now() + 60000) return phien;
  dangMoi ||= goi('lam-moi', { phien: phien.refresh_token }).then(giu).catch((e) => {
    // Không rơi về khách khi phiên tài khoản lỗi: ngăn gắn nhầm bản lưu vào UID mới.
    if (e.code === 'phien-het-han') throw Object.assign(e, { canDangNhap: true });
    throw e;
  }).finally(() => { dangMoi = null; });
  return dangMoi;
}
export async function dangNhapAnDanh(duLieu) {
  const s = await layPhien(duLieu);
  if (s) return s;
  const { data, error } = await khach.auth.signInAnonymously();
  if (error) throw error;
  phat(data.session);
  return data.session;
}
export async function dangKy(duLieu, ten, matKhau) {
  const s = await dangNhapAnDanh(duLieu);
  const moi = await goi('dang-ky', { ten, matKhau }, s.access_token);
  if (moi.user.id !== s.user.id) throw new Error('UID đăng ký không khớp');
  giu(moi);
  // Phiên khách cũ không còn cần: tránh tab khác tiếp tục sử dụng quyền khách.
  await khach.auth.signOut({ scope: 'local' });
  return moi;
}
export async function dangNhap(duLieu, ten, matKhau) {
  await layMayChu(duLieu);
  return giu(await goi('dang-nhap', { ten, matKhau }));
}
export async function dangXuat(duLieu, truocXoa) {
  await layMayChu(duLieu);
  if (phien) await goi('dang-xuat', { phien: phien.refresh_token });
  truocXoa?.(); // xoá bản máy trước sự kiện đổi phiên ở tab khác, không nhân bản tài khoản thành khách
  await khach.auth.signOut({ scope: 'local' });
  giu(null);
}
window.addEventListener('storage', (e) => {
  if (e.key !== KHOA_TAI_KHOAN) return;
  const cu = phien?.user.id;
  phien = doc();
  phat(phien);
  if (cu !== phien?.user.id) location.reload();
});
