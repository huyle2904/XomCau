// Màn thú cưng (vat-pham/README.md mục Thú cưng): tiệm Bé Na (đứng gần Bé Na mới mua được) và tủ thú của mình, tab Đồ ăn,
// màn đặt tên. Dùng khung, chip, dòng hàng của GUI pixel sẵn có (gui-man.js hop, .dong-hang, .o-nhap), không thêm kiểu mới.
import { DUONG } from './du-lieu.js';

export function taoThuCungGui({ G, S, VP, NPC, thuCung, diBeNa, ganBeNa }) {
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const so = (n) => n.toLocaleString('vi-VN');
  const anh = (id) => `<img class="anh-the" src="${DUONG.vatPham.the}${id}.webp" alt="" decoding="async">`;
  const AN = VP.doAnThu;
  let dangCho = false; // màn đang mở là tiệm (đứng gần Bé Na): mua, đặt tên, cho ăn xong vẫn ở tiệm
  let dangTab = 'be';

  function ve({ tab = 'be', taiCho = false } = {}) {
    const shop = taiCho && ganBeNa();
    dangCho = shop;
    dangTab = tab;
    const t = S.thuCung;
    const dang = thuCung.hoSo()?.id;
    let than;
    if (tab === 'hat') {
      const nut = shop
        ? `<span class="hang-chip"><button class="chip" data-lam="thu-hat" data-so="1" ${S.xu < AN.gia ? 'disabled' : ''}>Mua 1 · ${so(AN.gia)} xu</button><button class="chip" data-lam="thu-hat" data-so="10" ${S.xu < AN.gia * 10 ? 'disabled' : ''}>Mua 10 · ${so(AN.gia * 10)} xu</button></span>`
        : '<button class="chip" data-lam="thu-cho">Ghé Bé Na mua</button>';
      than = `<div class="danh-sach"><div class="dong-hang"><span class="khung-nho">×${t.doAn}</span>
        <span><b>${AN.ten}</b><small>Một phần no bụng ${AN.giayNo / 60} phút chơi, bé chăm việc hơn. Đang có ${t.doAn} phần.</small></span><span></span>${nut}</div></div>`;
    } else {
      const hang = thuCung.ds.filter((p) => shop || thuCung.co(p.id)).map((p) => {
        const co = thuCung.co(p.id);
        const rieng = thuCung.tenRieng(p.id);
        const nut = co
          ? `<span class="hang-chip">${dang === p.id ? '<span class="chip bat">Đang đi cùng</span>' : `<button class="chip" data-lam="thu-chon" data-id="${p.id}">Dẫn đi</button>`}
            <button class="chip" data-lam="thu-ten-mo" data-id="${p.id}">Đặt tên</button>
            <button class="chip" data-lam="thu-an" data-id="${p.id}" ${thuCung.no(p.id) ? 'disabled' : ''}>${thuCung.no(p.id) ? 'No bụng' : 'Cho ăn'}</button></span>`
          : `<button class="chip" data-lam="thu-mua" data-id="${p.id}" ${S.xu < p.gia ? 'disabled' : ''}>Đón về · ${so(p.gia)} xu</button>`;
        return `<div class="dong-hang ${dang === p.id ? 'bat' : ''}"><span class="khung-nho">${anh(p.id)}</span>
          <span><b>${esc(rieng || p.ten)}</b><small>${rieng ? `${p.ten} · ` : ''}${p.moTa}</small></span><span></span>${nut}</div>`;
      }).join('');
      than = `<div class="danh-sach">${hang || `<p class="meme">Chưa có bé nào. Ghé ${NPC['be-na'].ten} ở Phố Cầu Son đón một bạn về nha!</p>`}</div>`;
    }
    return G.hop({
      lop: 'thu-cung', rong: 860, tieuDe: shop ? `${NPC['be-na'].ten}: Tiệm thú cưng` : 'Thú cưng', icon: 'tui',
      tab: `<button class="chip ${tab === 'be' ? 'bat' : ''}" data-tab="be">Thú cưng</button><button class="chip ${tab === 'hat' ? 'bat' : ''}" data-tab="hat">Đồ ăn</button>`,
      than,
      chan: `<span class="phu">${so(S.xu)} xu · ${t.doAn} phần hạt</span><div class="day-phai">${dang ? '<button class="nut-phu" data-lam="thu-nha">Để ở nhà</button>' : ''}${shop ? '' : `<button class="nut-chinh" data-lam="thu-cho">Ghé ${NPC['be-na'].ten}</button>`}<button class="nut-phu" data-dong>Đóng</button></div>`,
    });
  }
  function veTen({ id }) {
    if (!thuCung.co(id)) return '';
    return G.hop({
      lop: 'thu-cung-ten', rong: 480, tieuDe: 'Đặt tên cho bé', icon: 'tui',
      than: `<div class="hop chi-tiet"><label class="nhan-o" for="thu-ten">Tên bé (tối đa 16 ký tự)</label>
        <input class="o-nhap" id="thu-ten" maxlength="16" value="${esc(thuCung.tenRieng(id))}" placeholder="${esc(thuCung.ten(id))}" autocomplete="off" data-id="${id}">
        <small class="nhat">Chỉ chữ và số; không từ tục, số điện thoại hay đường link.</small></div>`,
      chan: `<div class="day-phai"><button class="nut-chinh" data-lam="thu-ten-luu" data-id="${id}">Lưu tên</button><button class="nut-phu" data-lam="thu-ve">Quay lại</button></div>`,
    });
  }
  const veLai = (tab = dangTab) => G.mo('thu-cung', { taiCho: dangCho && ganBeNa(), tab });
  const luuTen = (id) => {
    const o = document.querySelector('#thu-ten');
    if (o && thuCung.datTen(id, o.value)) veLai('be');
  };
  G.themMan('thu-cung', 'Thú cưng', ve, {
    'thu-cho': () => diBeNa(() => G.mo('thu-cung', { taiCho: true, tab: dangTab })),
    'thu-chon': (el) => { thuCung.chon(el.dataset.id); veLai(); },
    'thu-nha': () => { thuCung.chon(''); veLai(); },
    'thu-an': (el) => { thuCung.choAn(el.dataset.id); veLai(); },
    'thu-mua': (el) => { if (ganBeNa()) thuCung.mua(el.dataset.id, 'be-na'); veLai(); },
    'thu-hat': (el) => { if (ganBeNa()) thuCung.muaDoAn(Number(el.dataset.so), 'be-na'); veLai(); },
    'thu-ten-mo': (el) => G.mo('thu-cung-ten', { id: el.dataset.id }),
  });
  G.themMan('thu-cung-ten', 'Đặt tên thú cưng', veTen, {
    'thu-ten-luu': (el) => luuTen(el.dataset.id),
    'thu-ve': () => veLai('be'),
  });
  // Enter trong ô tên là lưu (như bấm Lưu tên)
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter' || e.target?.id !== 'thu-ten') return;
    e.preventDefault();
    luuTen(e.target.dataset.id);
  });
  G.themViecNpc('thuCung', (id) => `<button class="nut-chinh" data-lam="thu-cho">${esc(NPC[id].thuCung.nut)}</button>`);
}
