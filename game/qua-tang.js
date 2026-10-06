// Quà, công tắc sự kiện và thông báo khoá từ trang quản trị (quan-tri/README.md): lúc vào game và mỗi `vanHanh.quaPhut` phút đọc
// bảng cau_hinh (nuoc_xoay, nhan_xu_ban, bao_tri) và gọi nhan_qua() (máy chủ ghi qua_da_nhan nên mỗi quà chỉ nhận một lần dù
// nhiều máy). Quà cộng vào S rồi lưu ngay. Kinh tế máy chủ bật (kt.bat): gọi nhan_qua(p_khu), máy chủ cộng xu, mồi, vật liệu, đồ
// vào kinh tế của khu, máy chỉ báo (ảnh trả về mang số mới); đổi tên vẫn ở máy.
import { TEN_GAME } from './du-lieu.js';
import { layMayChu, layPhien } from './may-chu.js';
import { datXoayQt } from './troi-doi.js';

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const soNguyen = (v, max) => Math.max(0, Math.min(max, Math.floor(Number(v) || 0)));
const gio = (ms) => new Date(ms).toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });

export function taoQuaTang({ D, G, S, VP, luuNgay, thongBao, kt = null }) {
  let sb = null;
  let heSo = { so: 1, den: 0 };
  let daBaoTri = '';
  let daBaoKhoa = false;
  let hen = 0;
  G.ketHeSoBanQt(() => (Date.now() < heSo.den ? heSo.so : 1));

  // chỉ nhận id có trong dữ liệu game; số kẹp để bản lưu không phình
  function locSo(o, ds) {
    const r = {};
    for (const [id, n] of Object.entries(o || {})) if (ds.some((x) => x.id === id) && soNguyen(n, 9999)) r[id] = soNguyen(n, 9999);
    return r;
  }
  // mayChu: máy chủ đã cộng, chỉ dựng chữ báo
  function apQua(q, mayChu = false) {
    const n = q.noi_dung || {};
    const chu = [];
    const th = { xu: soNguyen(n.xu, 1e6), moi: locSo(n.moi, VP.moi), vatLieu: locSo(n.vatLieu, VP.vatLieu) };
    if (th.xu || Object.keys(th.moi).length || Object.keys(th.vatLieu).length) chu.push(mayChu ? G.chuThuong(th) : G.nhanThuong(th));
    const doMoi = (Array.isArray(n.do) ? n.do : []).filter((id) => VP.do[id] && VP.do[id].phatHanh !== false && (mayChu || !S.doCo.has(id))); // đồ riêng NPC không tặng
    if (!mayChu) for (const id of doMoi) S.doCo.add(id);
    if (doMoi.length) chu.push(`+${doMoi.length} món đồ mới trong Tủ đồ`);
    if (typeof n.doiTen === 'string' && n.doiTen.trim()) {
      S.ten = n.doiTen.trim().slice(0, 16);
      chu.push(`tên hiển thị mới: <b>${esc(S.ten)}</b>`);
    }
    const loi = q.loi_nhan ? ` "${esc(q.loi_nhan)}"` : '';
    thongBao(`<b>Quà từ ${TEN_GAME}</b>:${loi} ${chu.join(' · ')}`);
    G.themTin('heThong', `<b>Quà từ ${TEN_GAME}</b>:${loi} ${chu.join(' · ')}`);
  }

  function apCauHinh(ds) {
    const ch = Object.fromEntries((ds || []).map((r) => [r.khoa, r.gia_tri || {}]));
    const bay = Date.now();
    const x = ch.nuoc_xoay;
    const den = Date.parse(x?.den);
    datXoayQt(x?.map && den > bay ? { map: x.map, batDau: Date.parse(x.tu) || bay, ketThuc: den } : null);
    const h = ch.nhan_xu_ban;
    const denH = Date.parse(h?.den);
    const so = Math.min(5, Math.max(1, Number(h?.he_so) || 1));
    const moiHeSo = so > 1 && denH > bay ? { so, den: denH } : { so: 1, den: 0 };
    if (moiHeSo.so > 1 && (moiHeSo.so !== heSo.so || moiHeSo.den !== heSo.den)) {
      const chu = `Sự kiện: bán cá được <b>x${String(so).replace('.', ',')} xu</b> tới ${gio(denH)}!`;
      thongBao(chu);
      G.themTin('heThong', chu);
    }
    heSo = moiHeSo;
    const b = ch.bao_tri;
    const tin = b?.tin && (!b.den || Date.parse(b.den) > bay) ? String(b.tin).slice(0, 200) : '';
    if (tin && tin !== daBaoTri) {
      thongBao(`<b>Bảo trì</b>: ${esc(tin)}`);
      G.themTin('heThong', `<b>Bảo trì</b>: ${esc(tin)}`);
    }
    daBaoTri = tin;
  }

  async function lan() {
    try {
      sb ||= await layMayChu(D);
      const { data } = await sb.from('cau_hinh').select('khoa, gia_tri');
      if (data) apCauHinh(data);
      let phien = null;
      try { phien = await layPhien(D); } catch { /* phiên hết hạn */ }
      if (!phien) return;
      const mayChu = !!kt?.bat;
      const kq = mayChu ? await kt.lenh('nhan_qua', { p_khu: kt.khu }, { baoLoi: false }) : (await sb.rpc('nhan_qua')).data;
      if (!kq || kq.ok === false) return;
      for (const q of kq.qua || []) apQua(q, mayChu);
      if (kq.qua?.length) { G.capNhatHud(); luuNgay(); }
      if (kq.khoa && !daBaoKhoa) {
        daBaoKhoa = true;
        const den = kq.khoa.den_luc ? ` tới ${new Date(kq.khoa.den_luc).toLocaleString('vi-VN')}` : '';
        thongBao(`Tài khoản đang bị khoá chat${den}${kq.khoa.ly_do ? `. Lý do: ${esc(kq.khoa.ly_do)}` : ''}.`);
      }
    } catch { /* mất mạng: lần sau thử lại */ }
  }

  return {
    batDau() {
      if (hen) return;
      lan();
      hen = setInterval(lan, D.vanHanh.quaPhut * 60000);
    },
    lan,
  };
}
