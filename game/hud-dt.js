// HUD điện thoại gọn (chỉ #gui.dien-thoai; máy tính giữ HUD cũ, CSS ẩn phần này):
// - Nút gom giao tiếp (#nut-giao-tiep): bấm thì #nut-chat, #nut-bieu-cam, #nut-noi-nhanh bung thành hàng bên phải (lớp
//   #gui.mo-giao-tiep); chọn một nút hoặc chạm ra ngoài thì thu lại.
// - Hàng 3 nút vuông dưới thẻ người chơi (Bản đồ, Nhiệm vụ, Thông tin) thay hàng chip và khung việc (choi.css ẩn chúng).
//   Nhiệm vụ mang chấm đỏ theo #cham-viec; Thông tin nhấp nháy viền vàng (pixel, đổi cứng) khi map đang Nước xoáy.
// - Bảng Thông tin: mỗi chip đang hiện của .dong-cho-o (trừ chip map, chip mạng) và mỗi ly của #hang-do-uong là một dòng:
//   icon, chữ của chip (đếm ngược do module của chip cập nhật), một câu giải thích; bấm dòng là bấm chip gốc.
import { DUONG } from './du-lieu.js';

const $ = (s) => document.querySelector(s);
const ICON = 'gui/anh/icon-px/';

export function taoHudDt({ khopPixel, laDienThoai }) {
  const gui = $('#gui');
  const nutGt = $('#nut-giao-tiep');
  const nutTt = $('#nut-thong-tin');
  const bang = $('#bang-thong-tin');
  let D = null; // choi-chung/du-lieu.json (sự kiện, con nước, trời đổi): lấy câu giải thích
  fetch(DUONG.choiChung).then((r) => r.json()).then((d) => { D = d; }).catch(() => {});

  // ---------- gom Chat, Biểu cảm, Nói nhanh ----------
  const datGt = (mo) => {
    gui.classList.toggle('mo-giao-tiep', mo);
    nutGt.setAttribute('aria-expanded', String(mo));
  };
  nutGt.addEventListener('click', () => datGt(!gui.classList.contains('mo-giao-tiep')));
  for (const id of ['#nut-chat', '#nut-bieu-cam', '#nut-noi-nhanh']) $(id)?.addEventListener('click', () => datGt(false));

  // ---------- bảng Thông tin ----------
  const moTa = (chip) => {
    const map = window.xomCau?.canh?.T?.M?.id;
    if (chip.id === 'chip-su-kien') return D?.suKien?.find((s) => s.map === map)?.moTa;
    if (chip.id === 'chip-con-nuoc') {
      const ten = chip.querySelector('.ten')?.textContent;
      return Object.values(D?.conNuoc?.pha || {}).find((p) => p.ten === ten)?.moTa;
    }
    if (chip.id === 'chip-troi-doi') {
      const icon = chip.querySelector('img')?.dataset.icon;
      const k = Object.values(D?.troiDoi?.kieu || {}).find((x) => x.icon === icon);
      return k && `Sinh vật khe nứt hay lên. ${k.moTa}`;
    }
    if (chip.id === 'chip-ban') return 'Bạn bè đang chơi; bấm để mở danh sách bạn.';
    if (chip.classList.contains('chip-le')) return 'Ngày hội của xóm: bấm xem lễ, chợ phiên được giá.';
    if (chip.classList.contains('chip-uong')) return chip.dataset.chuThich?.replace(/<[^>]+>/g, '');
    return '';
  };
  const ICON_MAC_DINH = { 'chip-su-kien': 'sao', 'chip-con-nuoc': 'vay-ca', 'chip-ban': 'khoe', 'chip-cau-cung': 'chat' };
  const dsChip = () => [
    ...[...document.querySelectorAll('.dong-cho-o > .chip')].filter((c) => !c.hidden && c.id !== 'chip-map' && c.id !== 'chip-mang'),
    ...document.querySelectorAll('#hang-do-uong:not([hidden]) .chip-uong'),
  ];
  let chipDs = [];
  function veBang() {
    chipDs = dsChip();
    const dong = chipDs.map((c, i) => {
      const coIcon = c.querySelector('img.px');
      const icon = coIcon ? '' : `<img class="px" src="${ICON}${ICON_MAC_DINH[c.id] || (c.classList.contains('chip-le') ? 'cho' : 'loa-phuong')}-40.png" data-icon="${ICON_MAC_DINH[c.id] || (c.classList.contains('chip-le') ? 'cho' : 'loa-phuong')}" data-co="24" alt="">`;
      const chu = c.innerHTML.replace(/ data-k[^ >]*/g, '');
      const mt = moTa(c);
      return `<button class="dong-tt ${c.classList.contains('bat') ? 'bat' : ''}" data-i="${i}"><span class="dau">${icon}${chu}</span>${mt ? `<small>${mt}</small>` : ''}</button>`;
    });
    const html = dong.join('') || '<p class="meme">Map này đang yên ả, chưa có sự kiện gì.</p>';
    if (bang._html !== html) {
      bang._html = html;
      bang.innerHTML = `<b class="tieu-de">Đang có ở map</b>${html}`;
      khopPixel(bang);
    }
  }
  const datTt = (mo) => {
    bang.hidden = !mo;
    nutTt.setAttribute('aria-expanded', String(mo));
    nutTt.classList.toggle('bat', mo);
    if (mo) veBang();
  };
  nutTt.addEventListener('click', () => datTt(bang.hidden));
  bang.addEventListener('click', (e) => {
    const d = e.target.closest('.dong-tt');
    if (!d) return;
    chipDs[Number(d.dataset.i)]?.click();
    datTt(false);
  });
  document.addEventListener('pointerdown', (e) => {
    if (gui.classList.contains('mo-giao-tiep') && !e.target.closest('#nut-giao-tiep, #nut-chat, #nut-bieu-cam, #nut-noi-nhanh')) datGt(false);
    if (!bang.hidden && !e.target.closest('#bang-thong-tin, #nut-thong-tin')) datTt(false);
  });

  // ---------- nhịp: chấm đỏ Nhiệm vụ, nhấp nháy Thông tin lúc Nước xoáy, đếm ngược trong bảng ----------
  const chamViec = $('#cham-viec');
  const chamDt = $('#cham-viec-dt');
  setInterval(() => {
    if (!laDienThoai()) return;
    if (chamDt.hidden !== chamViec.hidden) chamDt.hidden = chamViec.hidden;
    const xoay = $('#chip-troi-doi');
    nutTt.classList.toggle('nhay', !!xoay && !xoay.hidden && xoay.classList.contains('bat'));
    if (!bang.hidden) veBang();
  }, 500);
}
