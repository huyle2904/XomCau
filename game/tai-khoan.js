// Cổng vào (màn chào, gui-man.js veChao): người mới chưa có tiến trình thấy trang Đăng nhập (Đăng ký, Chơi ngay) trước khi tạo
// nhân vật; đăng nhập thì tải lại trang để mọi module dựng lại theo bản lưu của tài khoản (có nhân vật thì vào thẳng map).
// Chơi khách vẫn đăng ký sau được trong Cài đặt, giữ nguyên UID và tiến trình khách.
// Phiên tài khoản hết hạn, bị thu hồi (may-chu.js phienHetHan): báo một lần, màn Tài khoản chỉ còn ô đăng nhập lại (điền sẵn tên),
// game vẫn chơi và lưu trên máy, đăng nhập lại thì gộp lên máy chủ.
import { layPhien, dangKy, dangNhap, dangXuat, nghePhien, ngheHetHan, phienHetHan } from './may-chu.js';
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
  'chua-luu': 'Chưa lưu được tiến trình lên máy chủ, có mạng lại rồi đăng xuất nha.',
};
// tài khoản bị khoá ở trang quản trị: { lyDo, denLuc } từ Edge Function
const chuKhoa = (k) => `Tài khoản đang bị khoá${k?.denLuc ? ` tới ${new Date(k.denLuc).toLocaleString('vi-VN')}` : ''}${k?.lyDo ? `. Lý do: ${k.lyDo}` : ''}.`;
const chuLoi = (e, mac) => (e?.code === 'bi-khoa' ? chuKhoa(e) : LOI[e?.code] || mac);
export function taoTaiKhoan({ D, G, luuMay, thongBao, daVao }) {
  const TK = D.taiKhoan;
  let nguoi = null;
  let tham = {};
  let dangLam = false;
  const daGiu = () => !!nguoi && !nguoi.anDanh && !nguoi.hetHan;
  const mo = t => G.mo('tai-khoan', t);
  async function capNhat() {
    try {
      const s = await layPhien(D);
      nguoi = s ? { id: s.user.id, tenDangNhap: s.user.app_metadata?.ten_dang_nhap || '', anDanh: !!s.user.is_anonymous } : null;
    } catch (e) {
      const h = e?.code === 'phien-het-han' && phienHetHan();
      if (!h) throw e;
      nguoi = { id: h.id, tenDangNhap: h.ten, anDanh: false, hetHan: true };
    }
    return nguoi;
  }
  let daBaoHetHan = false;
  function baoHetHan() {
    if (daBaoHetHan || !phienHetHan()) return;
    daBaoHetHan = true;
    const k = phienHetHan().khoa;
    thongBao(k ? `${esc(chuKhoa(k))} Tiến trình trên máy này vẫn được giữ.` : 'Phiên đăng nhập đã hết hạn. Vào <b>Cài đặt</b>, <b>Tài khoản</b> để đăng nhập lại; tiến trình trên máy này vẫn được giữ.');
  }
  function ve(t) {
    tham = t;
    const hh = !!nguoi?.hetHan;
    const vao = hh || t.che === 'dang-nhap';
    const loi = t.loi ? `<p class="loi" role="alert">${esc(t.loi)}</p>` : '';
    let than;
    if (!luuMay) than = '<p class="giai-thich">Đang ngoại tuyến: vẫn chơi khách và lưu trên máy này.</p>';
    else if (daGiu()) {
      than = `<p class="giai-thich">Đã đăng nhập <b>${esc(nguoi.tenDangNhap)}</b>. Tiến trình, bạn bè và bể cá theo tài khoản này trên mọi máy.</p>
        <div class="hang-chip"><button class="chip bat" data-lam="tk-luu-ngay">Lưu ngay</button><button class="chip" data-lam="tk-dang-xuat">Đăng xuất</button></div>${loi}
        <p class="giai-thich">Đăng xuất bắt đầu một lượt khách mới trên máy này. Tiến trình tài khoản vẫn ở máy chủ.</p>`;
    } else {
      than = `<p class="giai-thich">${hh ? `Phiên đăng nhập của <b>${esc(nguoi.tenDangNhap)}</b> đã hết hạn. Đăng nhập lại để lưu lên máy chủ; tiến trình trên máy này vẫn được giữ.` : vao ? 'Đăng nhập để chơi tiếp tài khoản của bạn. Tiến trình khách trên máy này được gộp vào tài khoản.' : 'Cứ chơi khách trước. Đăng ký để giữ tiến trình, cá, xu và bạn bè khi đổi máy. Không cần email.'}</p>
        <label>Tên đăng nhập<input class="o-nhap" id="tk-ten" autocomplete="username" autocapitalize="none" spellcheck="false" maxlength="${TK.tenDaiNhat}" value="${esc(t.ten || (hh ? nguoi.tenDangNhap : ''))}" placeholder="Ví dụ: ut_mit"></label>
        <label>Mật khẩu<input class="o-nhap" id="tk-mat-khau" type="password" autocomplete="${vao ? 'current-password' : 'new-password'}" placeholder="Từ ${TK.matKhauNganNhat} ký tự"></label>
        ${vao ? '' : '<label>Nhập lại mật khẩu<input class="o-nhap" id="tk-nhap-lai" type="password" autocomplete="new-password" placeholder="Gõ lại mật khẩu"></label>'}
        ${loi}<div class="hang-chip"><button class="nut-chinh" data-lam="tk-gui">${vao ? 'Đăng nhập' : 'Đăng ký và giữ tiến trình'}</button>${hh ? '' : `<button class="chip" data-lam="tk-che" data-che="${vao ? 'dang-ky' : 'dang-nhap'}">${vao ? 'Chưa có? Đăng ký' : 'Đã có tài khoản? Đăng nhập'}</button>`}</div>`;
    }
    return G.hop({ lop: 'tai-khoan', rong: 640, tieuDe: 'Tài khoản', icon: 'ho-so', phu: hh ? 'Cần đăng nhập lại' : daGiu() ? 'Tiến trình được giữ trên máy chủ' : 'Chơi khách không cần đăng ký', than,
      chan: '<span class="phu">Không gửi mật khẩu cho ai. Chưa hỗ trợ lấy lại mật khẩu: nhớ giữ mật khẩu của mình nha.</span>' });
  }
  // lỗi nhập (chưa gọi máy chủ) hoặc null
  function kiemNhap(ten, matKhau, nhapLai) {
    if (!/^[a-z0-9_]+$/.test(ten) || ten.length < TK.tenNganNhat || ten.length > TK.tenDaiNhat || [...matKhau].length < TK.matKhauNganNhat || new TextEncoder().encode(matKhau).length > TK.matKhauByteToiDa) return LOI['khong-hop-le'];
    if (nhapLai !== null && matKhau !== nhapLai) return 'Hai lần nhập mật khẩu chưa giống nhau.';
    return null;
  }
  const docO = () => ({
    ten: document.querySelector('#tk-ten')?.value.trim().toLowerCase() || '',
    matKhau: document.querySelector('#tk-mat-khau')?.value || '',
    nhapLai: document.querySelector('#tk-nhap-lai')?.value ?? null,
  });
  // đăng nhập rồi tải lại trang (bản trên máy gộp vào tài khoản); sai thì trả khoá lưu và ném lỗi
  async function dangNhapRoiTai(ten, matKhau) {
    let doi = false;
    try {
      await luuMay.truocDoiTaiKhoan();
      await dangNhap(D, ten, matKhau);
      doi = true;
      await luuMay.sauDangNhap();
      sessionStorage.setItem(BAO, `Đã đăng nhập <b>${esc(ten)}</b>, chơi tiếp thôi!`);
    } catch (e) {
      if (!doi) {
        luuMay.huyDoiTaiKhoan();
        throw e;
      }
      // bản khách còn trên máy, lần mở sau gộp nếu mạng rớt đúng lúc
    }
    location.reload();
  }
  const khoaNut = (chon, khoa) => document.querySelectorAll(chon).forEach((b) => { b.disabled = khoa; });
  async function gui(t) {
    if (dangLam) return;
    const vao = !!nguoi?.hetHan || t.che === 'dang-nhap';
    const { ten, matKhau, nhapLai } = docO();
    const loi = kiemNhap(ten, matKhau, vao ? null : nhapLai);
    if (loi) return mo({ ...t, ten, loi });
    dangLam = true;
    khoaNut('.tai-khoan button', true);
    try {
      if (vao) await dangNhapRoiTai(ten, matKhau);
      else {
        await dangKy(D, ten, matKhau);
        await capNhat();
        await luuMay.day('dang-ky');
        thongBao(`Đã giữ tiến trình với tài khoản <b>${esc(ten)}</b>.`);
        mo({});
      }
    } catch (e) {
      mo({ ...t, ten, loi: chuLoi(e, 'Chưa nối được máy chủ, thử lại sau nha.') });
    } finally { dangLam = false; khoaNut('.tai-khoan button', false); }
  }

  // ---------- cổng vào trên màn chào: t.buoc 'dang-nhap' | 'dang-ky' | 'nhan-vat' ----------
  const coCong = () => !!luuMay && !daGiu();
  const moCong = (t) => G.mo('chao', t);
  function veCong(t) {
    if (t.buoc === 'nhan-vat') {
      if (daGiu()) return { chan: `<p class="ghi-chu">Đã đăng nhập <b>${esc(nguoi.tenDangNhap)}</b>. Chọn nhân vật là vào xóm nha.</p>` };
      return { chan: `<p class="ghi-chu">Chơi khách: muốn giữ tiến trình khi đổi máy thì đăng ký sau trong <b>Cài đặt</b>.</p>${coCong() ? '<button class="chip" data-lam="cong-che" data-buoc="dang-nhap">Quay lại đăng nhập</button>' : ''}` };
    }
    if (!coCong()) return null;
    const dk = t.buoc === 'dang-ky';
    const hh = !!nguoi?.hetHan;
    const loi = t.loi ? `<p class="loi" role="alert">${esc(t.loi)}</p>` : '';
    const form = `<div class="cot-form">
        <label>Tên đăng nhập<input class="o-nhap" id="tk-ten" autocomplete="username" autocapitalize="none" spellcheck="false" maxlength="${TK.tenDaiNhat}" value="${esc(t.ten ?? (hh ? nguoi.tenDangNhap : ''))}" placeholder="Ví dụ: ut_mit"></label>
        <label>Mật khẩu<input class="o-nhap" id="tk-mat-khau" type="password" autocomplete="${dk ? 'new-password' : 'current-password'}" placeholder="Từ ${TK.matKhauNganNhat} ký tự"></label>
        ${dk ? '<label>Nhập lại mật khẩu<input class="o-nhap" id="tk-nhap-lai" type="password" autocomplete="new-password" placeholder="Gõ lại mật khẩu"></label>' : ''}
        ${loi}<button class="${dk ? 'nut-chinh' : 'nut-phu'}" data-lam="cong-gui" data-chinh>${dk ? 'Đăng ký' : 'Đăng nhập'}</button>
      </div>`;
    const ben = dk
      ? `<div class="cot-phu"><p>Tên gồm chữ không dấu, số hoặc dấu gạch dưới, từ ${TK.tenNganNhat} ký tự. Không cần email.</p>
        <button class="nut-phu" data-lam="cong-che" data-buoc="dang-nhap">Quay lại</button></div>`
      : `<div class="cot-phu choi-ngay"><p>Vào xóm câu một mẻ nha!</p><button class="nut-chinh" data-lam="cong-choi-ngay">Chơi ngay</button>
        <p>Chơi khách, đăng ký giữ tiến trình sau cũng được.</p>${hh ? `<p>Phiên của <b>${esc(nguoi.tenDangNhap)}</b> đã hết hạn, đăng nhập lại nha.</p>` : '<button class="chip" data-lam="cong-che" data-buoc="dang-ky">Đăng ký tài khoản</button>'}</div>`;
    return { tieuDe: dk ? 'Đăng ký' : 'Vào xóm câu', than: form + ben };
  }
  async function guiCong(t) {
    if (dangLam) return;
    const dk = t.buoc === 'dang-ky';
    const { ten, matKhau, nhapLai } = docO();
    const loi = kiemNhap(ten, matKhau, dk ? nhapLai : null);
    if (loi) return moCong({ ...t, ten, loi });
    dangLam = true;
    khoaNut('.the-chao button', true);
    try {
      if (!dk) return await dangNhapRoiTai(ten, matKhau);
      // đăng ký: phiên khách mới thành tài khoản; bản lưu đẩy lên khi đã có nhân vật (luu-may.js nhịp đầu sau khi vào game)
      await dangKy(D, ten, matKhau);
      await capNhat();
      moCong({ buoc: 'nhan-vat' });
    } catch (e) {
      moCong({ ...t, ten, loi: chuLoi(e, 'Chưa nối được máy chủ, thử lại sau nha.') });
    } finally { dangLam = false; khoaNut('.the-chao button', false); }
  }
  G.themMan('tai-khoan', 'Tài khoản', ve, {
    'tk-gui': (_, t) => gui(t),
    'tk-che': (el, t) => mo({ ...t, che: el.dataset.che, loi: '' }),
    'cong-gui': (_, t) => guiCong(t),
    'cong-che': (el, t) => moCong({ buoc: el.dataset.buoc, ten: docO().ten || t.ten }),
    'cong-choi-ngay': () => moCong({ buoc: 'nhan-vat' }),
    'tk-luu-ngay': async () => thongBao(await luuMay.day('tay') ? 'Đã lưu lên máy chủ.' : 'Chưa lưu được, có mạng game tự lưu lại.'),
    'tk-dang-xuat': async () => {
      if (dangLam) return;
      dangLam = true;
      try {
        await luuMay.truocDangXuat();
        await dangXuat(D, () => luuMay.xoaBanTrenMay());
        location.reload();
      } catch (e) { luuMay.huyDoiTaiKhoan(); mo({ loi: LOI[e.code] || 'Chưa đăng xuất được, thử lại sau nha.' }); }
      finally { dangLam = false; }
    },
  });
  nghePhien(() => capNhat().catch(() => {}));
  ngheHetHan(() => { capNhat().catch(() => {}); if (daVao()) baoHetHan(); });
  capNhat().catch(() => {});
  setTimeout(() => {
    const b = sessionStorage.getItem(BAO);
    if (b) { sessionStorage.removeItem(BAO); thongBao(b); }
    else if (phienHetHan()) baoHetHan();
    else { const k = luuMay?.baoLucDau(); if (k) thongBao(k === 'gop' ? 'Đã gộp tiến trình khách với tài khoản.' : 'Đã lấy tiến trình của tài khoản.'); }
  }, 2500);
  return {
    nguoi: () => nguoi, capNhat, veCong,
    // trang đăng nhập có nghĩa khi có máy chủ và chưa đăng nhập tài khoản (khách, hết hạn)
    coCong,
    dongCaiDat: () => luuMay ? `<div class="dong-cd"><b>Tài khoản<small>${nguoi?.hetHan ? `${esc(nguoi.tenDangNhap)}: phiên đã hết hạn` : daGiu() ? esc(nguoi.tenDangNhap) : 'Đang chơi khách, chưa cần đăng ký'}</small></b><div class="hang-chip"><button class="chip bat" data-mo="tai-khoan">${nguoi?.hetHan ? 'Đăng nhập lại' : daGiu() ? 'Xem tài khoản' : 'Đăng ký / Đăng nhập'}</button></div></div>` : '',
    khiDoiMan(ten) {
      if (ten === 'cai-dat' || ten === 'tai-khoan') {
        const cu = JSON.stringify(nguoi);
        capNhat().then(() => { if (JSON.stringify(nguoi) !== cu && G.dangMo() === ten) G.mo(ten, ten === 'tai-khoan' ? tham : {}); }, () => {});
      }
    },
  };
}
