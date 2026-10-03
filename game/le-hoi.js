// Lễ theo lịch Việt Nam và chợ phiên: dùng chung ngày làng từ lich-le.js, lịch và nội dung chỉ đọc trong JSON.
import { heSoChu, phienCho, taoLichLe } from './lich-le.js';
import * as NV from './nhiem-vu.js';

// khiDoiNgay(le): gọi khi ngày lễ đổi lúc đang chơi (choi.js đặt lại trang trí lễ trên map)
export function taoLeHoi({ D, G, S, NPC, query, bayGio, daVao, khopPixel, luuNgay, khiDoiNgay = null }) {
  const lich = taoLichLe(D.leHoi, { bayGio, ngayThu: query.get('ngay') || null });
  const phien = (npc) => phienCho(lich, NPC[npc]?.choPhien);
  const locLoai = (ds) => ds.filter((l) => !l.le || lich.dangLe(l.le.id || l.le, l.le.dip))
    .map((l) => l.le?.heSo ? { ...l, heSo: (l.heSo ?? 1) * l.le.heSo } : l);
  const heSoBan = (l, npc) => {
    const p = phien(npc);
    return p?.loai.includes(l.id) ? p.heSo : 1;
  };
  const noiNpc = (npc) => NPC[npc]?.noiLe?.[lich.le()?.id] || null;
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const chip = document.createElement('button');
  chip.className = 'chip chip-le';
  chip.hidden = true;
  chip.addEventListener('click', () => G.mo('le-hoi'));
  document.querySelector('.dong-cho-o').appendChild(chip);
  const dsPhien = () => Object.keys(NPC).map((npc) => ({ npc, p: phien(npc) })).filter((x) => x.p);
  G.themMan('le-hoi', 'Ngày hội của xóm', () => {
    const le = lich.le();
    return G.hop({
      lop: 'le-hoi', rong: 680, tieuDe: le?.ten || 'Chợ phiên cuối tuần', icon: 'loa-phuong',
      phu: `Ngày làng: ${lich.ngay()} · đổi lúc ${D.leHoi.gioDoi} giờ Việt Nam`,
      than: `${le ? `<div class="hop chi-tiet"><h3>${esc(le.ten)}</h3><p class="meme">${esc(le.moTa)}</p><p>${esc(le.loa)}</p></div>` : ''}
        ${dsPhien().map(({ npc, p }) => `<div class="hop chi-tiet"><h3>${esc(NPC[npc].ten)}: chợ phiên</h3><p>${esc(p.ten)} được giá x${heSoChu(p.heSo)}.</p><p class="meme">${p.loai.map((id) => esc(G.loai(id).ten)).join(' · ')}</p></div>`).join('') || (!le ? '<p class="meme">Hôm nay xóm nghỉ chợ phiên, giá thu mua như ngày thường.</p>' : '')}`,
      chan: '<button class="nut-chinh" data-mo="viec">Xem việc và nhận quà</button><button class="nut-phu" data-mo="cho">Ra chợ</button>',
    });
  });
  const ngayViec = () => query.get('ngay') || NV.homNay(bayGio());
  if (NV.datLich({ ngay: ngayViec, dangLe: lich.dangLe })) { G.capNhatHud(); luuNgay(); }
  let khoaCu = null;
  let ngayCu = lich.ngay();
  function capNhat() {
    if (!daVao()) return;
    const le = lich.le();
    const ph = dsPhien();
    const khoa = `${lich.ngay()}:${ngayViec()}:${S.map}`;
    chip.hidden = !le && !ph.length;
    chip.classList.toggle('bat', !!le);
    const chu = le?.ten || (ph.length ? 'Chợ phiên cuối tuần' : '');
    if (chip.textContent !== chu) {
      chip.textContent = chu;
      khopPixel(chip);
    }
    if (khoa === khoaCu) return;
    khoaCu = khoa;
    if (lich.ngay() !== ngayCu) {
      ngayCu = lich.ngay();
      khiDoiNgay?.(le);
    }
    if (NV.kiemNgay()) { G.capNhatHud(); luuNgay(); }
    if (le) G.docLoa(esc(le.loa), { map: 'chung' });
    for (const { npc, p } of ph) {
      G.docLoa(`${esc(NPC[npc].ten)} mở chợ phiên: <b>${esc(p.ten)}</b> giá x${heSoChu(p.heSo)}, bà con đem cá tới nha!`, { map: 'chung' });
    }
  }
  setInterval(capNhat, 1000);
  return { lich, phien, locLoai, heSoBan, noiNpc, capNhat };
}
