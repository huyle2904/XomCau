// Loa cá Huyền Thoại trở lên cho mọi map qua kênh loa:<khu>.
// Cùng map đã đọc khi cá giơ lên, nên không đọc hai lần; máy chủ kiểm loài/cỡ và tốc độ gửi. Kinh tế máy chủ (khu đã bật):
// máy chủ đòi vé câu được đúng con đó, nên gửi sau khi xong_cau đã ghi.
import { TEN_MAP } from './du-lieu.js';

export const BAC_LOA_XOM = ['huyen-thoai', 'than-thoai'];
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

export function taoLoaXom({ mang, G, amThanh, kinhTe }) {
  // con cá vừa câu (đã vào giỏ) đủ bậc thì gửi; trả true nếu đã gửi
  function gui(id, cm) {
    const l = G.loai(id);
    if (!BAC_LOA_XOM.includes(l?.hiem) || !cm) return false;
    if (!kinhTe?.bat) return mang.guiLoa(id, cm);
    if (!mang.map || mang.ketNoi !== 'truc-tuyen') return false;
    kinhTe.xongHang().then(() => mang.guiLoa(id, cm));
    return true;
  }
  function nhan(m) {
    if (m.qt) { // loa toàn server của trang quản trị: không giới hạn nhịp, viền vàng như Thần Thoại
      const t = esc(String(m.t || '').slice(0, 160));
      if (!t) return;
      G.docLoa(`<b>Loa xóm:</b> ${t}`, { map: 'chung', kieu: 'than-thoai' });
      G.themTin('heThong', `<b>Loa xóm:</b> ${t}`);
      return;
    }
    if (m.i === mang.phien) return;
    if (mang.map === m.map) return; // đã đọc khi thấy cá giơ lên trong map này
    const l = G.loai(m.loai);
    if (!l || !BAC_LOA_XOM.includes(l.hiem)) return;
    const ten = esc(String(m.ten || 'Bạn câu').slice(0, 24));
    const cm = Number.isFinite(m.cm) ? ` ${Math.round(m.cm)} cm` : '';
    const noi = esc(TEN_MAP[m.map] || m.map);
    const than = l.hiem === 'than-thoai';
    G.docLoa(`<b>${ten}</b> vừa câu được <b>${l.ten}</b>${cm} ở ${noi}, cả xóm ra xem!`, { map: 'chung', khoe: { ca: m.loai }, kieu: than ? 'than-thoai' : 'toan-xom' });
    if (than) {
      G.themTin('heThong', `Cá <b>Thần Thoại</b> vừa lên ở ${noi}!`);
      amThanh.phat('duocHiem', { hiem: 'than-thoai' });
    }
  }
  mang.ngheThem('loa', nhan);
  return { gui, nhan };
}
