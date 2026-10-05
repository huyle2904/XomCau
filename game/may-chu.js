// Một client dữ liệu/Realtime dùng JWT hiện tại; GoTrue riêng chỉ quản lý phiên khách.
// Tài khoản tên đăng nhập do Edge Function xác thực, không có email giả hay mật khẩu lưu trên máy.
// Phiên tài khoản hết hạn hoặc bị thu hồi: giữ nguyên bản lưu trên máy, KHÔNG tạo khách mới (khách mới sẽ nhận tiến trình của tài
// khoản rồi lúc đăng nhập lại bị cộng hai lần), chỉ báo cần đăng nhập lại (phienHetHan, ngheHetHan).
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
let hetHan = false; // máy chủ báo phiên tài khoản không còn (hết 30 ngày, đăng xuất ở nơi khác, bị thu hồi) hoặc tài khoản bị khoá
let khoaTk = null; // { lyDo, denLuc } khi làm mới bị trả bi-khoa (trang quản trị khoá)
const nghe = new Set();
const ngheHH = new Set();
const loiHetHan = () => Object.assign(new Error('phien-het-han'), { code: 'phien-het-han', canDangNhap: true });
function phat(s) {
  if (client && s?.access_token) client.realtime.setAuth(s.access_token);
  for (const f of nghe) f(s);
}
export function nghePhien(f) { nghe.add(f); return () => nghe.delete(f); }
export function ngheHetHan(f) { ngheHH.add(f); return () => ngheHH.delete(f); }
// { id, ten, khoa } của tài khoản có phiên đã hết hạn (khoa: bị khoá) trên máy này, hoặc null
export const phienHetHan = () => (phien && hetHan ? { id: phien.user.id, ten: phien.user.app_metadata?.ten_dang_nhap || '', khoa: khoaTk } : null);
async function goi(viec, than = {}, bearer = '') {
  const r = await fetch(`${D.mayChu.url}/functions/v1/tai-khoan`, {
    method: 'POST', headers: { apikey: D.mayChu.khoa, 'Content-Type': 'application/json', ...(bearer && { Authorization: `Bearer ${bearer}` }) },
    body: JSON.stringify({ viec, ...than }),
  });
  const du = await r.json().catch(() => ({})); // cổng trả trang lỗi không phải JSON (503, 504)
  if (!r.ok) throw Object.assign(new Error(du.loi || 'may-chu-ban'), { code: du.loi || 'may-chu-ban', lyDo: du.lyDo, denLuc: du.denLuc });
  return du;
}
function giu(s) {
  phien = s;
  hetHan = false;
  khoaTk = null;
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
  if (hetHan) throw loiHetHan(); // đã biết phiên hết hạn: không hỏi máy chủ lại tới khi đăng nhập
  if (phien.expires_at * 1000 > Date.now() + 60000) return phien;
  dangMoi ||= goi('lam-moi', { phien: phien.refresh_token }).then(giu).catch((e) => {
    if (e.code === 'phien-het-han' || e.code === 'bi-khoa') {
      hetHan = true;
      khoaTk = e.code === 'bi-khoa' ? { lyDo: e.lyDo || '', denLuc: e.denLuc || null } : null;
      for (const f of ngheHH) f(phienHetHan());
      throw loiHetHan();
    }
    throw e; // mất mạng, máy chủ bận: lần sau thử lại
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
  // phiên đã hết hạn hay bị thu hồi thì máy chủ không còn gì để xoá: vẫn đăng xuất trên máy này
  if (phien && !hetHan) await goi('dang-xuat', { phien: phien.refresh_token }).catch((e) => { if (e.code !== 'phien-het-han') throw e; });
  truocXoa?.(); // xoá bản máy trước sự kiện đổi phiên ở tab khác, không nhân bản tài khoản thành khách
  await khach.auth.signOut({ scope: 'local' });
  giu(null);
}
window.addEventListener('storage', (e) => {
  if (e.key !== KHOA_TAI_KHOAN) return;
  const cu = phien?.user.id;
  phien = doc();
  hetHan = false;
  phat(phien);
  if (cu !== phien?.user.id) location.reload();
});
