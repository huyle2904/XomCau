// Quán nước chú Bảy (game/README.md, mục Quán nước, đơn bà Sáu, sổ cá có thưởng): NPC có khoá `quanNuoc` (npc/du-lieu.json)
// bán đồ uống `doUong` của vat-pham/du-lieu.json. Mỗi ly một tác dụng (`hieuUng`, một khoá mỗi ly) kéo dài `phut` phút chơi:
//   cho        nhân thời gian chờ cá cắn (0,8: cắn nhanh hơn 20%; choi.js heSoCho)
//   cuon       nhân tốc độ cuộn dây của cần (luat-cau.js chiSoCan `cuon`; choi.js canDung)
//   muCm       nhân số mũ cỡ cá (cau-ca.js layCa: cm = min + (max - min) x u^muCm; nhỏ hơn 1 thì cá to hơn)
//   hiemTroLen nhân trọng số bậc Hiếm trở lên (luat-cau.js chonLoai, như nết ẩn của cần; choi.js canDung)
//   kn         nhân kinh nghiệm mỗi con câu được (gui-man.js khiCauDuoc, móc heSoKn)
// Không cộng dồn cùng loại: ly đang uống thì không gọi lại được tới khi hết; các ly khác nhau dùng cùng lúc được.
// "Phút chơi": chỉ đếm khi đã vào game và tab đang mở (S.doUong { id: giây còn lại }, lưu cùng tiến trình nên F5 vẫn còn).
// Khu máy chủ quyết kinh tế: gọi ly qua goi_nuoc, hết hạn theo giờ thật của máy chủ (ảnh kinh tế trả giây còn lại).
// HUD: hàng chip dưới khung việc (trên trái), mỗi ly đang uống một chip icon pixel + đồng hồ m:ss, rê chuột xem tác dụng.
import { anhIcon } from './du-lieu.js';

const mmss = (giay) => `${Math.floor(giay / 60)}:${String(Math.floor(giay % 60)).padStart(2, '0')}`;

// chữ tác dụng của một ly, tính từ hieuUng (một nguồn số)
export function chuTacDung(hu) {
  const [k, v] = Object.entries(hu)[0];
  const pt = (x) => Math.round(Math.abs(x) * 100);
  return {
    cho: `Cá cắn nhanh hơn ${pt(1 - v)}%`,
    cuon: `Cuộn dây nhanh hơn ${pt(v - 1)}%`,
    muCm: 'Cá cắn câu to hơn chút',
    hiemTroLen: `Dễ gặp cá Hiếm trở lên hơn ${pt(v - 1)}%`,
    kn: `Thêm ${pt(v - 1)}% kinh nghiệm mỗi con`,
  }[k] || '';
}

export function taoQuanNuoc({ G, S, NPC, VP, chuHud, luuNgay, khopPixel, amThanh, daVao, mayChu = () => false }) {
  const DS = VP.doUong || [];
  const theoId = new Map(DS.map((d) => [d.id, d]));
  const so = (n) => n.toLocaleString('vi-VN');
  const ic = (ten, co = 40) => anhIcon(ten, co);
  if (!S.doUong || typeof S.doUong !== 'object') S.doUong = {};
  // bỏ ly không còn trong dữ liệu (bản lưu cũ)
  for (const id of Object.keys(S.doUong)) if (!theoId.has(id) || !(S.doUong[id] > 0)) delete S.doUong[id];

  // hệ số đang có của một loại tác dụng (nhân các ly đang uống có khoá đó; không có thì 1)
  const heSo = (loai) => Object.keys(S.doUong).reduce((k, id) => k * (theoId.get(id)?.hieuUng[loai] ?? 1), 1);

  // ---------- màn quán nước ----------
  function ve({ npc }) {
    const q = NPC[npc].quanNuoc;
    const hang = DS.map((d) => {
      const con = S.doUong[d.id];
      const nut = con
        ? `<span class="chip bat">Đang uống · ${mmss(con)}</span>`
        : `<button class="chip" data-lam="quan-nuoc-goi" data-id="${d.id}" data-npc="${npc}" ${S.xu < d.gia ? 'disabled' : ''}>Gọi · ${so(d.gia)} xu</button>`;
      return `<div class="dong-hang dong-uong ${con ? 'bat' : ''}"><span class="khung-nho">${ic(d.icon)}</span>
        <span><b>${d.ten}</b><small>${chuTacDung(d.hieuUng)} · ${d.phut} phút chơi</small><small class="nhat">${d.moTa}</small></span><span></span>${nut}</div>`;
    }).join('');
    return G.hop({
      lop: 'quan-nuoc', rong: 720, tieuDe: q.tieuDe, icon: 'uong-ca-phe-sua-da',
      phu: `<span class="loi-chu">${q.loi}</span>`,
      than: `<div class="danh-sach">${hang}</div>`,
      chan: `<span class="phu">Đang có <b>${so(S.xu)} xu</b> · tác dụng chỉ tính lúc đang chơi</span><div class="day-phai"><button class="nut-phu" data-lam="noi-npc-lai" data-npc="${npc}">Quay lại</button><button class="nut-phu" data-dong>Đóng</button></div>`,
    });
  }
  function goi(id, npc) {
    const d = theoId.get(id);
    if (!d || S.doUong[id]) return;
    if (S.xu < d.gia) return chuHud('Không đủ xu rồi!');
    S.xu -= d.gia;
    S.doUong = { ...S.doUong, [id]: d.phut * 60 };
    G.gui('goi_nuoc', { p_npc: npc, p_id: id }); // máy chủ ghi hết hạn theo giờ thật, từ chối thì ảnh trả về bỏ ly
    amThanh.phat('duoc');
    chuHud(`${NPC[npc].quanNuoc.camOn} <b>${d.ten}</b>: ${chuTacDung(d.hieuUng).toLowerCase()} trong ${d.phut} phút`);
    G.capNhatHud();
    veChip();
    luuNgay();
    G.mo('quan-nuoc', { npc });
  }
  G.themMan('quan-nuoc', 'Quán nước', ve, {
    'quan-nuoc-mo': (el) => G.mo('quan-nuoc', { npc: el.dataset.npc }),
    'quan-nuoc-goi': (el) => goi(el.dataset.id, el.dataset.npc),
    'noi-npc-lai': (el) => G.mo('npc', { npc: el.dataset.npc }),
  });
  G.themViecNpc('quanNuoc', (id) => `<button class="nut-chinh" data-lam="quan-nuoc-mo" data-npc="${id}">${ic('uong-ca-phe-sua-da', 24)}${NPC[id].quanNuoc.nut}</button>`);

  // ---------- chip HUD và đồng hồ phút chơi ----------
  const hang = document.querySelector('#hang-do-uong');
  function veChip() {
    if (!hang) return;
    const ds = Object.entries(S.doUong).filter(([id]) => theoId.has(id));
    const khoa = ds.map(([id]) => id).join(',');
    if (hang._khoa !== khoa) {
      hang._khoa = khoa;
      hang.innerHTML = ds.map(([id]) => {
        const d = theoId.get(id);
        return `<span class="chip chip-uong" data-id="${id}" data-chu-thich="<b>${d.ten}</b>: ${chuTacDung(d.hieuUng)}">${ic(d.icon, 24)}<span class="gio"></span></span>`;
      }).join('');
      khopPixel(hang);
    }
    hang.hidden = !ds.length || !daVao();
    for (const el of hang.querySelectorAll('.chip-uong')) {
      const chu = mmss(S.doUong[el.dataset.id] || 0);
      const g = el.querySelector('.gio');
      if (g.textContent !== chu) g.textContent = chu;
    }
  }
  let tTruoc = performance.now();
  setInterval(() => {
    const now = performance.now();
    // máy chủ quyết (kinh-te.js): hết hạn theo giờ thật, đếm cả lúc ẩn tab; không thì phút chơi, tab ngủ lâu không tính
    const may = mayChu();
    const dt = may ? (now - tTruoc) / 1000 : Math.min(5, (now - tTruoc) / 1000);
    tTruoc = now;
    if (!may && (!daVao() || document.hidden)) return veChip();
    let doi = false;
    for (const id of Object.keys(S.doUong)) {
      S.doUong[id] -= dt;
      if (S.doUong[id] <= 0) {
        delete S.doUong[id];
        doi = true;
        G.themTin('heThong', `Hết tác dụng <b>${theoId.get(id)?.ten || id}</b>. Ghé quán nước chú Bảy gọi ly mới nha.`);
      }
    }
    if (doi) luuNgay();
    veChip();
  }, 1000);
  veChip();

  return {
    heSo,
    // chỉ số cần (luat-cau.js chiSoCan) sau tác dụng đồ uống: cuộn nhanh hơn, dễ gặp cá Hiếm
    apCan: (c) => ({ ...c, cuon: c.cuon * heSo('cuon'), hiemTroLen: c.hiemTroLen * heSo('hiemTroLen') }),
    // kiểm tra tự động: { id: giây còn lại }
    dangUong: () => ({ ...S.doUong }),
  };
}
