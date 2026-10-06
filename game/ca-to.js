// Bảng "cá to nhất hôm nay" theo map (choi-chung/README.md, mục Cá to nhất hôm nay): mỗi người một dòng mỗi map mỗi ngày giờ
// Việt Nam trong bảng ca_to_nhat của Supabase (supabase/migrations); chỉ ghi khi con vừa câu to hơn kỷ lục hôm nay của mình ở
// map đó (máy chủ kiểm loài đúng map, cỡ trong khoảng của loài, chỉ tăng, không ghi dồn dưới 3 giây; RLS chỉ cho ghi dòng của
// mình, ai cũng đọc). Xem ở Hồ sơ, thẻ "Cá to hôm nay". Kinh tế máy chủ (khu đã bật): xong_cau ghi kỷ lục, máy không gọi ghi_ca_to.
import { DUONG } from './du-lieu.js';

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const ngayVn = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Ho_Chi_Minh' }).format(new Date());

export function taoCaTo({ mang, G, S, canh, kinhTe }) {
  const daGhi = new Map(); // `${ngày}:${map}` -> cm lớn nhất đã ghi hôm nay
  let mapXem = null;

  // con vừa câu (choi.js khiDuoc): to hơn kỷ lục hôm nay của mình ở map này thì ghi lên máy chủ
  async function khiDuoc(id, cm, mapId, lan = 0) {
    const l = G.loai(id);
    if (!mang || kinhTe?.bat || !cm || !l?.cm || l.vung !== mapId) return;
    const khoa = `${ngayVn()}:${mapId}`;
    if ((daGhi.get(khoa) ?? 0) >= cm) return;
    const { error } = await mang.rpc('ghi_ca_to', { p_map: mapId, p_loai: id, p_cm: cm, p_ten: S.ten });
    if (error) {
      // máy chủ chặn ghi dồn (dưới 3 giây): thử lại một lần
      if (/qua nhanh/.test(error.message || '') && lan < 1) setTimeout(() => khiDuoc(id, cm, mapId, lan + 1), 3500);
      return;
    }
    daGhi.set(khoa, Math.max(daGhi.get(khoa) ?? 0, cm));
  }

  // thẻ "Cá to hôm nay" của Hồ sơ (gui-man.js đặt khung [data-ca-to]): chọn map, 10 con to nhất hôm nay
  async function veBang() {
    const hop = document.querySelector('#lop-hop-thoai [data-ca-to]');
    if (!hop) return;
    const ds = G.VUNG_MO;
    if (!mapXem || !ds.some((v) => v.id === mapXem)) mapXem = ds.some((v) => v.id === canh.T.M?.id) ? canh.T.M.id : ds[0].id;
    const chon = `<div class="hang-chip">${ds.map((v) => `<button class="chip ${v.id === mapXem ? 'bat' : ''}" data-ca-to-map="${v.id}">${v.ten}</button>`).join('')}</div>`;
    hop.innerHTML = `${chon}<p class="nhat">Đang tải...</p>`;
    const kq = mang ? await mang.rpc('ca_to_hom_nay', { p_map: mapXem, p_so: 10 }) : { error: { message: 'tắt chơi chung' } };
    if (!hop.isConnected) return;
    if (kq.error) {
      hop.innerHTML = `${chon}<p class="nhat">Chưa nối được máy chủ, mở lại sau nha.</p>`;
      return;
    }
    const dong = kq.data.map((r, i) => {
      const l = G.loai(r.loai);
      return `<div class="dong-hang ${r.la_toi ? 'bat' : ''}"><span class="hang ${i < 3 ? `h${i + 1}` : ''}">${i + 1}</span>
        <span class="khung-nho" style="${G.mauHiem(l?.hiem || 'thuong')}"><img class="anh-the" src="${DUONG.sinhVat.the}${r.loai}.webp" alt=""></span>
        <span><b>${esc(r.ten)}${r.la_toi ? ' (bạn)' : ''}</b><small>${l?.ten || r.loai} · ${new Date(r.luc).toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit', timeZone: 'Asia/Ho_Chi_Minh' })}</small></span>
        <span class="gia">${r.cm} cm</span></div>`;
    }).join('');
    hop.innerHTML = `${chon}${dong ? `<div class="bang-vang">${dong}</div>` : '<p class="nhat">Hôm nay chưa ai câu được cá ở đây. Bạn mở hàng đi!</p>'}
      <p class="nhat">Tính theo ngày giờ Việt Nam, 0 giờ là bảng mới. Con to nhất của mỗi người ở mỗi map.</p>`;
  }
  document.querySelector('#lop-hop-thoai')?.addEventListener('click', (e) => {
    const b = e.target.closest('[data-ca-to-map]');
    if (!b) return;
    mapXem = b.dataset.caToMap;
    veBang();
  });

  return { khiDuoc, veBang };
}
