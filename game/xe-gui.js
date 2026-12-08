// Màn xe (game/README.md mục Xe): showroom chị Hai (đứng gần chị Hai mới mua được) và nhà xe của mình (chọn xe đang dùng, lên
// xuống xe), nút "Xem xe" trong hộp nói chuyện của NPC có khoá `xe` (npc/du-lieu.json). Dùng khung, chip, dòng hàng của GUI pixel
// sẵn có (gui-man.js hop, .dong-hang), không thêm kiểu mới.
import { DUONG } from './du-lieu.js';
import { DEMO, IS_EN, fmtNum, tXe, tr } from './i18n.js';

export function taoXeGui({ G, S, NPC, xe, ganChiHai, diChiHai }) {
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const so = fmtNum;
  const anh = (id) => `<img class="anh-the" src="${DUONG.vatPham.the}${id}.webp" alt="" decoding="async">`;
  const tenChu = NPC['chi-hai'].ten;
  let dangCho = false;

  function ve({ taiCho = false } = {}) {
    const shop = !DEMO && taiCho && ganChiHai();
    dangCho = shop;
    const dang = xe.dangChon()?.id;
    const hang = [...xe.ds].sort((a, b) => a.gia - b.gia).filter((x) => shop || xe.co(x.id)).map((x) => {
      const nut = !xe.co(x.id)
        ? `<button class="chip" data-lam="xe-mua" data-id="${x.id}" ${S.xu < x.gia ? 'disabled' : ''}>${tr('Buy', 'Mua')} · ${so(x.gia)} ${tr('coins', 'xu')}</button>`
        : dang === x.id ? `<span class="chip bat">${tr('Equipped', 'Đang dùng')}</span>` : `<button class="chip" data-lam="xe-chon" data-id="${x.id}">${tr('Select', 'Dùng xe này')}</button>`;
      const toc = IS_EN ? `${x.tocDo}x walk speed.` : `Nhanh gấp ${String(x.tocDo).replace('.', ',')} lần đi bộ.`;
      return `<div class="dong-hang ${dang === x.id ? 'bat' : ''}"><span class="khung-nho">${anh(x.id)}</span>
        <span><b>${esc(tXe(x.id, 'ten', x.ten))}</b><small>${esc(tXe(x.id, 'moTa', x.moTa))} ${toc}</small></span><span></span>${nut}</div>`;
    }).join('');
    const cuoi = xe.dangCuoi();
    const phimXe = window.matchMedia('(pointer: coarse)').matches ? tr('the ride button', 'nút xe trên màn hình') : tr('Key X', 'phím X');
    return G.hop({
      lop: 'xe', rong: 860, tieuDe: shop ? `${tenChu}: ${tr('Vehicle Showroom', 'Showroom xe')}` : tr('Vehicles', 'Xe của bạn'), icon: 'xe',
      than: `<div class="danh-sach">${hang || `<p class="meme">${tr('No vehicles yet.', `Chưa có xe nào. Ghé ${tenChu} ở showroom xe Phố Cầu Son chọn một chiếc nha!`)}</p>`}</div>`,
      chan: `<span class="phu">${so(S.xu)} ${tr('coins', 'xu')} · ${tr('Mount / Dismount', 'lên, xuống xe')}: ${phimXe}</span><div class="day-phai">${dang ? `<button class="nut-chinh" data-lam="xe-cuoi">${cuoi ? tr('Dismount', 'Xuống xe') : tr('Ride Now', 'Lên xe')}</button>` : ''}${shop || DEMO ? '' : `<button class="nut-phu" data-lam="xe-cho">Ghé ${tenChu}</button>`}<button class="nut-phu" data-dong>${tr('Close', 'Đóng')}</button></div>`,
    });
  }
  const veLai = () => G.mo('xe', { taiCho: dangCho && ganChiHai() });
  G.themMan('xe', 'Xe', ve, {
    'xe-cho': () => diChiHai(() => G.mo('xe', { taiCho: true })),
    'xe-mua': (el) => { if (ganChiHai()) xe.mua(el.dataset.id); veLai(); },
    'xe-chon': (el) => { xe.chon(el.dataset.id); veLai(); },
    'xe-cuoi': () => {
      G.dong();
      xe.doiCuoi();
    },
  });
  G.themViecNpc('xe', (id) => `<button class="nut-chinh" data-lam="xe-cho">${esc(NPC[id].xe.nut)}</button>`);
}
