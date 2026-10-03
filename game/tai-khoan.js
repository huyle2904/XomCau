// Chơi khách luôn được; đăng ký tên và mật khẩu trong Cài đặt, giữ nguyên UID và tiến trình khách.
import { layPhien, dangKy, dangNhap, dangXuat, nghePhien } from './may-chu.js';
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const BAO = 'xom-cau:bao-tai-khoan';
const LOI = {
  'dang-nhap-sai': 'Tên đăng nhập hoặc mật khẩu chưa đúng.',
  'khong-dang-ky-duoc': 'Chưa đăng ký được tên này. Chọn tên khác hoặc đăng nhập tài khoản đã có.',
  'qua-nhanh': 'Thử quá nhiều lần rồi, chờ 15 phút nha.',
  'khong-hop-le': 'Tên gồm 3-24 chữ không dấu, số hoặc dấu gạch dưới; mật khẩu từ 8 ký tự, tối đa 72 byte.',
  'phien-het-han': 'Phiên đã hết hạn. Đăng nhập lại nha.',
  'can-phien-khach': 'Chưa nối được tài khoản khách. Có mạng rồi thử lại nha.',
  'may-chu-ban': 'Máy chủ đang bận, thử lại sau nha.',
};
export function taoTaiKhoan({ D, G, luuMay, thongBao, daVao }) {
  const TK = D.taiKhoan;
  let nguoi = null;
  let tuChao = false;
  let tham = {};
  let dangLam = false;
  const daGiu = () => nguoi && !nguoi.anDanh;
  const mo = t => G.mo('tai-khoan', t);
  async function capNhat() {
    const s = await layPhien(D);
    nguoi = s ? { id: s.user.id, tenDangNhap: s.user.app_metadata?.ten_dang_nhap || '', anDanh: !!s.user.is_anonymous } : null;
    return nguoi;
  }
  function ve(t) {
    tham = t;
    tuChao = !!t.tuChao;
    const vao = t.che === 'dang-nhap';
    const loi = t.loi ? `<p class="loi" role="alert">${esc(t.loi)}</p>` : '';
    let than;
    if (!luuMay) than = '<p class="giai-thich">Đang ngoại tuyến: vẫn chơi khách và lưu trên máy này.</p>';
    else if (daGiu()) {
      than = `<p class="giai-thich">Đã đăng nhập <b>${esc(nguoi.tenDangNhap)}</b>. Tiến trình, bạn bè và bể cá theo tài khoản này trên mọi máy.</p>
        <div class="hang-chip"><button class="chip bat" data-lam="tk-luu-ngay">Lưu ngay</button><button class="chip" data-lam="tk-dang-xuat">Đăng xuất</button></div>${loi}
        <p class="giai-thich">Đăng xuất bắt đầu một lượt khách mới trên máy này. Tiến trình tài khoản vẫn ở máy chủ.</p>`;
    } else {
      than = `<p class="giai-thich">${vao ? 'Đăng nhập để chơi tiếp tài khoản của bạn. Tiến trình khách trên máy này được gộp vào tài khoản.' : 'Cứ chơi khách trước. Đăng ký để giữ tiến trình, cá, xu và bạn bè khi đổi máy. Không cần email.'}</p>
        <label>Tên đăng nhập<input class="o-nhap" id="tk-ten" autocomplete="username" autocapitalize="none" spellcheck="false" maxlength="${TK.tenDaiNhat}" value="${esc(t.ten || '')}" placeholder="Ví dụ: ut_mit"></label>
        <label>Mật khẩu<input class="o-nhap" id="tk-mat-khau" type="password" autocomplete="${vao ? 'current-password' : 'new-password'}" placeholder="Từ ${TK.matKhauNganNhat} ký tự"></label>
        ${vao ? '' : '<label>Nhập lại mật khẩu<input class="o-nhap" id="tk-nhap-lai" type="password" autocomplete="new-password" placeholder="Gõ lại mật khẩu"></label>'}
        ${loi}<div class="hang-chip"><button class="nut-chinh" data-lam="tk-gui">${vao ? 'Đăng nhập' : 'Đăng ký và giữ tiến trình'}</button><button class="chip" data-lam="tk-che" data-che="${vao ? 'dang-ky' : 'dang-nhap'}">${vao ? 'Chưa có? Đăng ký' : 'Đã có tài khoản? Đăng nhập'}</button></div>`;
    }
    return G.hop({ lop: 'tai-khoan', rong: 640, tieuDe: 'Tài khoản', icon: 'ho-so', phu: daGiu() ? 'Tiến trình được giữ trên máy chủ' : 'Chơi khách không cần đăng ký', than,
      chan: '<span class="phu">Không gửi mật khẩu cho ai. Chưa hỗ trợ lấy lại mật khẩu: nhớ giữ mật khẩu của mình nha.</span>' });
  }
  async function gui(t) {
    if (dangLam) return;
    const ten = document.querySelector('#tk-ten')?.value.trim().toLowerCase() || '';
    const matKhau = document.querySelector('#tk-mat-khau')?.value || '';
    const vao = t.che === 'dang-nhap';
    if (!/^[a-z0-9_]+$/.test(ten) || ten.length < TK.tenNganNhat || ten.length > TK.tenDaiNhat || [...matKhau].length < TK.matKhauNganNhat || new TextEncoder().encode(matKhau).length > TK.matKhauByteToiDa) return mo({ ...t, ten, loi: LOI['khong-hop-le'] });
    if (!vao && matKhau !== document.querySelector('#tk-nhap-lai')?.value) return mo({ ...t, ten, loi: 'Hai lần nhập mật khẩu chưa giống nhau.' });
    dangLam = true;
    document.querySelectorAll('.tai-khoan button').forEach(b => { b.disabled = true; });
    let doi = false;
    try {
      if (vao) {
        await luuMay.truocDoiTaiKhoan();
        await dangNhap(D, ten, matKhau);
        doi = true;
        await luuMay.sauDangNhap();
        sessionStorage.setItem(BAO, `Đã đăng nhập <b>${esc(ten)}</b>, chơi tiếp thôi!`);
        location.reload();
      } else {
        await dangKy(D, ten, matKhau);
        await capNhat();
        await luuMay.day('dang-ky');
        thongBao(`Đã giữ tiến trình với tài khoản <b>${esc(ten)}</b>.`);
        mo({});
      }
    } catch (e) {
      if (vao && !doi) luuMay.huyDoiTaiKhoan();
      if (doi) { location.reload(); return; } // bản khách còn trên máy, lần mở sau gộp nếu mạng rớt đúng lúc
      mo({ ...t, ten, loi: LOI[e.code] || 'Chưa nối được máy chủ, thử lại sau nha.' });
    } finally { dangLam = false; document.querySelectorAll('.tai-khoan button').forEach(b => { b.disabled = false; }); }
  }
  G.themMan('tai-khoan', 'Tài khoản', ve, {
    'tk-gui': (_, t) => gui(t),
    'tk-che': (el, t) => mo({ ...t, che: el.dataset.che, loi: '' }),
    'tk-luu-ngay': async () => thongBao(await luuMay.day('tay') ? 'Đã lưu lên máy chủ.' : 'Chưa lưu được, có mạng game tự lưu lại.'),
    'tk-dang-xuat': async () => {
      if (dangLam) return;
      dangLam = true;
      try {
        await luuMay.truocDangXuat();
        await dangXuat(D, () => luuMay.xoaBanTrenMay());
        location.reload();
      } catch (e) { luuMay.huyDoiTaiKhoan(); mo({ loi: LOI[e.code] || e.message }); }
      finally { dangLam = false; }
    },
  });
  nghePhien(() => capNhat().catch(() => {}));
  capNhat().catch(() => {});
  setTimeout(() => {
    const b = sessionStorage.getItem(BAO);
    if (b) { sessionStorage.removeItem(BAO); thongBao(b); }
    else { const k = luuMay?.baoLucDau(); if (k) thongBao(k === 'gop' ? 'Đã gộp tiến trình khách với tài khoản.' : 'Đã lấy tiến trình của tài khoản.'); }
  }, 2500);
  return {
    nguoi: () => nguoi, capNhat,
    dongCaiDat: () => luuMay ? `<div class="dong-cd"><b>Tài khoản<small>${daGiu() ? esc(nguoi.tenDangNhap) : 'Đang chơi khách, chưa cần đăng ký'}</small></b><div class="hang-chip"><button class="chip bat" data-mo="tai-khoan">${daGiu() ? 'Xem tài khoản' : 'Đăng ký / Đăng nhập'}</button></div></div>` : '',
    nutChao: () => luuMay && !daGiu() ? '<button class="chip" data-mo="tai-khoan" data-tham=\'{"che":"dang-nhap","tuChao":true}\'>Đăng nhập</button>' : '',
    khiDoiMan(ten) {
      if (ten === null && tuChao && !daVao()) { tuChao = false; setTimeout(() => G.mo('chao')); }
      if (ten === 'chao') tuChao = false;
      if (ten === 'cai-dat' || ten === 'tai-khoan') {
        const cu = JSON.stringify(nguoi);
        capNhat().then(() => { if (JSON.stringify(nguoi) !== cu && G.dangMo() === ten) G.mo(ten, ten === 'tai-khoan' ? tham : {}); }, () => {});
      }
    },
  };
}
