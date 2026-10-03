// Dùng khung/chip/dong-hang hiện có của GUI pixel, không tạo bộ giao diện thứ hai.
import { DUONG } from './du-lieu.js';

export function taoThuCungGui({ G, S, VP, NPC, thuCung, diBeNa, ganBeNa }) {
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const so = (n) => n.toLocaleString('vi-VN');
  const anh = (id) => `<img class="anh-the" src="${DUONG.vatPham.the}${id}.webp" alt="" decoding="async">`;
  const hien = () => thuCung.hoSo();
  function ve({ tab = 'be', taiCho = false } = {}) {
    const shop = taiCho && ganBeNa();
    const active = hien();
    const rows = thuCung.ds.filter((p) => shop || thuCung.co(p.id)).map((p) => {
      const co = thuCung.co(p.id);
      const dang = active?.id === p.id;
      const controls = co
        ? `<button class="chip ${dang ? 'bat' : ''}" data-lam="thu-chon" data-id="${p.id}">${dang ? 'Đang đi cùng' : 'Dẫn đi'}</button>
          <button class="chip" data-lam="thu-ten-mo" data-id="${p.id}">Đặt tên</button>
          <button class="chip" data-lam="thu-an" data-id="${p.id}" ${thuCung.no(p.id) ? 'disabled' : ''}>${thuCung.no(p.id) ? 'No bụng' : 'Cho ăn'}</button>`
        : `<button class="chip" data-lam="thu-mua" data-id="${p.id}" ${S.xu < p.gia ? 'disabled' : ''}>Đón về · ${so(p.gia)} xu</button>`;
      return `<div class="dong-hang"><span class="khung-nho">${anh(p.id)}</span><span><b>${esc(thuCung.ten(p.id))}</b><small>${p.moTa}</small><span class="day-phai">${controls}</span></span><span></span><span></span></div>`;
    }).join('');
    const food = VP.doAnThu;
    const than = tab === 'hat'
      ? `<div class="hop chi-tiet"><h3>${food.ten}</h3><p>Một phần no bụng ${food.giayNo / 60} phút chơi, giúp bé chăm chỉ hơn. Có ${S.thuCung.doAn} phần trong túi.</p>
        ${shop ? `<button class="nut-chinh" data-lam="thu-hat" data-so="1" ${S.xu < food.gia ? 'disabled' : ''}>Mua 1 phần · ${so(food.gia)} xu</button>
        <button class="nut-phu" data-lam="thu-hat" data-so="10" ${S.xu < food.gia * 10 ? 'disabled' : ''}>Mua 10 phần · ${so(food.gia * 10)} xu</button>` : '<button class="nut-chinh" data-lam="thu-cho">Ghé Bé Na mua hạt</button>'}</div>`
      : `<div class="danh-sach">${rows || '<p class="meme">Chưa có bé nào. Ghé Bé Na ở Phố Cầu Son đón một bạn về nha!</p>'}</div>`;
    return G.hop({ lop: 'thu-cung', rong: 760, tieuDe: shop ? `${NPC['be-na'].ten}: Tiệm thú cưng` : 'Thú cưng', icon: 'tui',
      tab: `<div class="day-tab"><button class="chip ${tab === 'be' ? 'bat' : ''}" data-lam="thu-tab" data-tab="be" data-shop="${shop}">Thú cưng</button>
        <button class="chip ${tab === 'hat' ? 'bat' : ''}" data-lam="thu-tab" data-tab="hat" data-shop="${shop}">Đồ ăn</button></div>`, than,
      chan: `<span class="phu">${so(S.xu)} xu · ${S.thuCung.doAn} phần hạt</span><div class="day-phai">${active ? '<button class="nut-phu" data-lam="thu-nha">Để ở nhà</button>' : ''}${!shop ? '<button class="nut-chinh" data-lam="thu-cho">Ghé Bé Na</button>' : ''}<button class="nut-phu" data-dong>Đóng</button></div>` });
  }
  function datTen({ id }) {
    if (!thuCung.co(id)) return '';
    return G.hop({ lop: 'thu-cung-ten', rong: 480, tieuDe: 'Đặt tên cho bé', icon: 'tui',
      than: `<div class="hop chi-tiet"><label for="thu-ten">Tên bé (tối đa 16 ký tự)</label><input id="thu-ten" type="text" maxlength="16" value="${esc(thuCung.ten(id))}" autocomplete="off"><small>Cùng bộ lọc tên người chơi, không số điện thoại hay đường link.</small></div>`,
      chan: `<div class="day-phai"><button class="nut-chinh" data-lam="thu-ten-luu" data-id="${id}">Lưu tên</button><button class="nut-phu" data-mo="thu-cung">Quay lại</button></div>` });
  }
  const refresh = (shop = false, tab = 'be') => G.mo('thu-cung', { taiCho: shop && ganBeNa(), tab });
  const moCho = () => diBeNa(() => refresh(true));
  G.themMan('thu-cung', 'Thú cưng', ve, {
    'thu-cho': moCho,
    'thu-tab': (el) => refresh(el.dataset.shop === 'true', el.dataset.tab),
    'thu-chon': (el) => { thuCung.chon(el.dataset.id); refresh(); },
    'thu-nha': () => { thuCung.chon(''); refresh(); },
    'thu-an': (el) => { thuCung.choAn(el.dataset.id); refresh(); },
    'thu-mua': (el) => { if (ganBeNa()) thuCung.mua(el.dataset.id); refresh(true); },
    'thu-hat': (el) => { if (ganBeNa()) thuCung.muaDoAn(Number(el.dataset.so)); refresh(true, 'hat'); },
    'thu-ten-mo': (el) => G.mo('thu-cung-ten', { id: el.dataset.id }),
  });
  G.themMan('thu-cung-ten', 'Đặt tên thú cưng', datTen, {
    'thu-ten-luu': (el) => {
      const input = document.querySelector('#thu-ten');
      if (input && thuCung.datTen(el.dataset.id, input.value)) refresh();
    },
  });
  G.themViecNpc('thuCung', (id) => `<button class="nut-chinh" data-lam="thu-cho">${esc(NPC[id].thuCung.nut)}</button>`);
  return { moCho };
}
