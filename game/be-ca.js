// Bể cá trưng bày (game/README.md, mục "Bể cá và câu cùng bạn"): người chơi giữ cá từ giỏ (không bán) thả vào bể nhà mình, xem cá
// bơi, khoe với người khác trong phòng (danh sách cá đi theo presence của chơi chung, trường `be`, `bs`: choi-chung/README.md).
// Màn GUI pixel kiểu bản cũ (khung tre, khung gỗ dày quanh bể), đăng ký vào gui-man.js (themMan) nên mở, đóng, Esc như mọi màn.
// Trong bể: nền pixel vẽ bằng code ở độ phân giải nghệ thuật (nước ba dải, tia nắng, cát, sỏi, đá viền nâu than, rong đung đưa hai
// khung, đá sủi bọt) phóng nguyên lần đúng lưới pixel GUI (mỗi pixel nghệ thuật là 2 px thiết kế = n px thiết bị như khung,
// gui-co.js); cá là ảnh trong cảnh mềm (sinh-vat/anh/canh/, texture đã nạp của rig) vẽ mịn ở độ phân giải thiết bị, lật theo hướng
// bơi, nghiêng theo hướng lên xuống; cá to bơi chậm; cá Hiếm trở lên có lấp lánh pixel màu bậc (--r-* của tokens.css); bọt khí
// pixel. Bấm cá hiện tên, cm, bậc.
// Sức chứa và giá nâng: `beCa.bac` của vat-pham/du-lieu.json; trạng thái người chơi S.beCa { bac, ca: [{ k, id, cm, luc }] } (k: id
// con cá ở máy chủ). Kinh tế máy chủ: thả, đem ra, nâng gửi tha_be, ra_gio, nang_be; ảnh máy chủ trả về đè S.beCa.
import { HIEM } from './bac-hiem.js';
import { DUONG } from './du-lieu.js';
import { heSoGui, trangThaiCoGui } from './gui-co.js';

const LAP_LANH = ['hiem', 'quy', 'huyen-thoai', 'than-thoai'];
const GUI_TOI_DA = 16; // số cá gửi theo presence (sức chứa lớn nhất của dữ liệu)
const CA_NHO_NHAT = 18; // bề ngang nhỏ nhất của cá trong bể, pixel nghệ thuật (36 px thiết kế)
const VIEN = '#2a1a14';
// nền bể (màu đặc, mỗi mảng 2-3 tông, sáng phía trên): nước theo màu nước của map (#3CBBF0), cát theo lối đá, đá theo dải đá của
// gui/cong-cu/gui_kit.py, rong theo cỏ, vại sành theo ngói đỏ và gỗ
const NUOC = ['#bfeefe', '#7fd6f6', '#3cbbf0', '#2a9fd8'];
const TIA = ['#bfeefe', '#a5e3fa', '#5fcaf4', '#3fb2e6'];
const CAT = ['#f4e6c0', '#e8d3a0', '#d3b57a', '#b8975c'];
const SOI = [['#b7b0a2', '#8f8a80'], ['#d9cfbd', '#a99e88'], ['#8a6e57', '#6f5a48'], ['#9fb3a8', '#74887d']];
const DA = ['#e8e8ec', '#bebec4', '#8c8c94', '#5a5a60'];
const RONG = ['#9ad86a', '#77c947', '#4c9a3e', '#2f6d33'];
const SANH = ['#f2a46a', '#d9784a', '#a95a35', '#7a3e26'];
const MIENG = '#362824';

// ngẫu nhiên có hạt giống: nền bể giống nhau mỗi lần mở
function taoNgauNhien(hat) {
  let a = hat >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function taoCanvas(w, h) {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return c;
}

// Nền bể W x H pixel nghệ thuật: trả { nen, rong: [2 khung], day (y mặt cát theo x), sui: { x, y } (chỗ đá sủi bọt) }.
function veNen(W, H) {
  const rng = taoNgauNhien(20261002);
  const nen = taoCanvas(W, H);
  const g = nen.getContext('2d');
  const o = (x, y, mau) => {
    g.fillStyle = mau;
    g.fillRect(x, y, 1, 1);
  };
  const day = [];
  const dayY = Math.round(H * 0.8);
  for (let x = 0; x < W; x++) day.push(dayY + Math.round(Math.sin(x / 9) * 1.2 + Math.sin(x / 23 + 1) * 1.6));
  // nước: ba dải, ranh lượn sóng; vệt mặt nước trên cùng; tia nắng xiên nhạt dần
  const tia = [0.18, 0.47, 0.76].map((t) => Math.round(t * W));
  for (let x = 0; x < W; x++) {
    for (let y = 0; y < day[x]; y++) {
      const lech = Math.round(Math.sin(x / 7 + y / 30) * 1.2);
      const dai = y + lech < H * 0.28 ? 1 : y + lech < H * 0.56 ? 2 : 3;
      const trongTia = y < H * 0.62 && tia.some((t0) => {
        const u = x - t0 - y * 0.42;
        return u >= 0 && u < 7 - y * 0.06;
      });
      o(x, y, trongTia ? TIA[dai] : NUOC[dai]);
    }
    if ((x + Math.round(Math.sin(x / 5) * 2)) % 11 < 6) o(x, 0, NUOC[0]);
    if (x % 17 > 3 && x % 17 < 9) o(x, 1, NUOC[0]);
  }
  // cát: viền sáng trên cùng, hạt sẫm và sáng rải đều, tối dần xuống đáy
  for (let x = 0; x < W; x++) {
    for (let y = day[x]; y < H; y++) {
      const sau = (y - day[x]) / Math.max(1, H - day[x]);
      let m = y === day[x] ? CAT[0] : sau > 0.75 ? CAT[2] : CAT[1];
      const r = rng();
      if (y > day[x] && r < 0.06) m = CAT[3];
      else if (y > day[x] && r < 0.11) m = CAT[0];
      o(x, y, m);
    }
  }
  // sỏi: hạt 2x1, 3x2, mép dưới sẫm
  for (let i = 0; i < W / 7; i++) {
    const x = Math.floor(rng() * (W - 3));
    const y = day[x] + 2 + Math.floor(rng() * Math.max(1, H - day[x] - 3));
    const [sang, sam] = SOI[Math.floor(rng() * SOI.length)];
    const lon = rng() < 0.4;
    g.fillStyle = sang;
    g.fillRect(x, y, lon ? 3 : 2, 1);
    if (lon) g.fillRect(x, y + 1, 3, 1);
    o(x + (lon ? 1 : 0), y + (lon ? 1 : 0), sam);
  }
  // rong: ba bụi, mỗi bụi 3-4 lá dải mềm lượn sóng (hai khung đung đưa, ngọn lệch nhiều hơn gốc), mép lá nhấp nhô; vẽ viền nâu
  // than của mọi lá trước rồi mới tô lá để lá chồng nhau không có viền cắt ngang
  const bui = [[0.05, 0.62], [0.32, 0.5], [0.57, 0.4], [0.93, 0.66]].map(([t, cao], i) => ({ x: Math.round(t * W), cao, i }));
  const la = bui.flatMap((b) => [[-3, 1, 0], [0, 0.72, 1.9], [3, 0.85, 3.3], [6, 0.5, 4.6]].slice(0, b.i % 2 ? 3 : 4)
    .map(([dx, k, ph]) => ({ x: b.x + dx, goc: day[Math.min(W - 1, Math.max(0, b.x + dx))] + 1, dai: Math.round(H * b.cao * k * 0.8), ph: ph + b.i * 2.3 })));
  const rong = [0, 1].map((khung) => {
    const c = taoCanvas(W, H);
    const gr = c.getContext('2d');
    const hang = (x0, x1, y, mau) => {
      gr.fillStyle = mau;
      gr.fillRect(x0, y, x1 - x0 + 1, 1);
    };
    const dong = (l) => {
      const ds = [];
      for (let t = 0; t <= l.dai; t++) {
        const x = l.x + Math.round(Math.sin(t * 0.14 + l.ph + khung * 1.3) * 2.6 * (t / l.dai));
        const nua = t > l.dai - 3 ? 0 : Math.sin(t * 0.3 + l.ph * 3) > 0.2 ? 2 : 1; // lá phình thóp từng đoạn dài
        ds.push({ x, y: l.goc - t, nua });
      }
      return ds;
    };
    const ds = la.map(dong);
    for (const d of ds) {
      for (const p of d) hang(p.x - p.nua - 1, p.x + p.nua + 1, p.y, VIEN);
      const tip = d[d.length - 1];
      hang(tip.x, tip.x, tip.y - 1, VIEN);
    }
    // tô theo cột: mép trái tối, giữa vừa, mép phải sáng; đoạn gốc (40% dưới) tối hơn một tông
    for (const d of ds) {
      for (const p of d) {
        const goc = p.y > d[0].y - d.length * 0.4;
        const [toi, vua, sang] = goc ? [RONG[3], RONG[2], RONG[1]] : [RONG[2], RONG[1], RONG[0]];
        if (!p.nua) {
          hang(p.x, p.x, p.y, vua);
          continue;
        }
        hang(p.x - p.nua, p.x - p.nua, p.y, toi);
        hang(p.x - p.nua + 1, p.x + p.nua - 1, p.y, vua);
        hang(p.x + p.nua, p.x + p.nua, p.y, sang);
      }
    }
    return c;
  });
  // lớp trước rong: đá, vại sành nằm nghiêng (bọt khí lên từ miệng vại)
  const truoc = taoCanvas(W, H);
  const gt = truoc.getContext('2d');
  const t1 = (x, y, mau) => {
    gt.fillStyle = mau;
    gt.fillRect(x, y, 1, 1);
  };
  // khối elip viền nâu than, sáng trên trái, tối dưới phải; tong: 4 tông sáng tới tối
  const khoi = (cx, cy, rx, ry, tong) => {
    // trong elip (tâm ô, bán kính cộng nửa ô để mép tròn đều, không lòi một ô ở bốn đỉnh); viền: ô trong có ô kề bên ngoài
    const trong = (x, y) => (x / (rx + 0.5)) ** 2 + (y / (ry + 0.5)) ** 2 <= 1;
    for (let y = -ry; y <= ry; y++) {
      for (let x = -rx; x <= rx; x++) {
        if (!trong(x, y)) continue;
        const ngoai = !trong(x + 1, y) || !trong(x - 1, y) || !trong(x, y + 1) || !trong(x, y - 1);
        const s = -(x / rx) * 0.45 - (y / ry) * 0.9;
        t1(cx + x, cy + y, ngoai ? VIEN : s > 0.55 ? tong[0] : s > 0 ? tong[1] : s > -0.6 ? tong[2] : tong[3]);
      }
    }
  };
  // đá, vại theo cỡ bể (bể thấp trên điện thoại thì nhỏ lại, không chiếm hết đáy)
  const s = Math.max(0.75, Math.min(1, H / 160));
  const q = (v) => Math.max(2, Math.round(v * s));
  const da = (t, rx, ry) => {
    const cx = Math.round(W * t);
    khoi(cx, day[cx] + Math.round(q(ry) * 0.35), q(rx), q(ry), DA);
  };
  da(0.12, 13, 9);
  da(0.21, 7, 5);
  da(0.84, 15, 10);
  da(0.77, 6, 4);
  // vại sành nằm nghiêng: thân tròn, đai sẫm quanh thân, miệng tối bên phải có vành sáng
  const vx = Math.round(W * 0.68);
  const [rx, ry] = [q(11), q(7)];
  const vy = day[vx] - Math.round(ry * 0.6);
  khoi(vx, vy, rx, ry, SANH);
  gt.fillStyle = SANH[2];
  for (let y = 2 - ry; y <= ry - 2; y++) gt.fillRect(vx - q(4) + (Math.abs(y) > ry - 3 ? 1 : 0), vy + y, 1, 1);
  khoi(vx + rx, vy - 1, 3, ry - 2, [SANH[0], SANH[0], SANH[1], SANH[1]]);
  gt.fillStyle = MIENG;
  gt.fillRect(vx + rx, vy - ry + 3, 2, Math.max(1, 2 * ry - 7));
  gt.fillRect(vx + rx - 1, vy - ry + 4, 1, Math.max(1, 2 * ry - 9));
  const sui = { x: vx + rx + 2, y: vy - 3 };
  return { nen, rong, truoc, day, sui };
}

// G: gui-man.js; S: trạng thái người chơi; VP: vat-pham/du-lieu.json; rig: rig đã nạp (rig.ca[id].rong: rộng cá trong cảnh, px
// thế giới; rig.anhCa(id): texture); chuHud(html); luuNgay().
export function taoBeCa({ G, S, VP, rig, chuHud, luuNgay }) {
  const BAC = VP.beCa.bac;
  if (!Array.isArray(S.beCa?.ca)) S.beCa = { bac: 0, ca: [] }; // bản lưu hỏng
  const sucChua = (bac = S.beCa.bac) => BAC[Math.min(bac, BAC.length - 1)].sucChua;
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
  const so = (n) => n.toLocaleString('vi-VN');
  // cá thả bể được: có trong bảng loài, có ảnh trong cảnh, không phải rác
  const vaoDuoc = (c) => !!rig.ca[c?.id] && !!G.loai(c.id) && G.loai(c.id).hiem !== 'rac';

  // lệnh máy chủ bị từ chối: ảnh máy chủ đã đưa số về đúng, vẽ lại màn bể đang mở
  const baoLai = (hua) => hua?.then((kq) => { if (kq && !kq.ok && G.dangMo() === 'be-ca') G.mo('be-ca', {}); });

  // ---------- thả, đem ra, nâng ----------
  function tha(i, tuGio) {
    const c = S.gio[i];
    if (!vaoDuoc(c)) return chuHud('Rác không thả vào bể được');
    if (S.beCa.ca.length >= sucChua()) return chuHud('Bể đầy rồi! Nâng bể hoặc đem bớt cá ra giỏ.');
    S.gio.splice(i, 1);
    S.beCa.ca.push({ ...(c.k && { k: c.k }), id: c.id, cm: c.cm ?? null, luc: c.luc || '' });
    if (c.k) baoLai(G.gui('tha_be', { p_id: c.k })); // k: id con cá ở máy chủ (kinh-te.js)
    G.capNhatHud();
    luuNgay();
    chuHud(`Thả <b>${G.loai(c.id).ten}</b> vào bể`);
    if (tuGio) G.mo('gio-ca', { tab: 'ca', chon: Math.max(0, Math.min(i, S.gio.length - 1)) });
    else G.mo('be-ca', {});
  }
  function raGio(i) {
    const c = S.beCa.ca[i];
    if (!c) return;
    if (S.gio.length >= S.gioToiDa) return chuHud('Giỏ đầy rồi! Bán bớt cá rồi hãy đem ra.');
    S.beCa.ca.splice(i, 1);
    S.gio.unshift({ ...(c.k && { k: c.k }), id: c.id, cm: c.cm, luc: c.luc });
    if (c.k) baoLai(G.gui('ra_gio', { p_id: c.k }));
    G.capNhatHud();
    luuNgay();
    G.mo('be-ca', {});
  }
  function nangBe() {
    const ke = BAC[S.beCa.bac + 1];
    if (!ke) return;
    if (S.xu < ke.xu) return chuHud('Không đủ xu rồi!');
    S.xu -= ke.xu;
    S.beCa.bac += 1;
    baoLai(G.gui('nang_be', {}));
    G.capNhatHud();
    luuNgay();
    chuHud(`Bể rộng ra, chứa được <b>${ke.sucChua}</b> con`);
    G.mo('be-ca', {});
  }

  // ---------- màn bể ----------
  const anhThe = (id) => `<img class="anh-the" src="${DUONG.sinhVat.the}${id}.webp" alt="" decoding="async">`;
  const dong = (c, nut) => {
    const l = G.loai(c.id);
    return `<div class="dong-hang" style="--mau: var(--r-${l.hiem})"><span class="khung-nho">${anhThe(c.id)}</span>
      <span><b>${l.ten}</b><small>${c.cm ? `${c.cm} cm · ` : ''}${HIEM[l.hiem]}</small></span><span></span>${nut}</div>`;
  };
  let dangXem = null; // bể đang vẽ: { chu: 'toi' hoặc phiên người khác, ds: [{ id, cm }] }
  function ve(tham = {}) {
    const nguoi = tham.nguoi;
    const ca = nguoi ? nguoi.be.map(([id, cm]) => ({ id, cm })) : S.beCa.ca;
    const suc = nguoi ? nguoi.bs || ca.length : sucChua();
    dangXem = { chu: nguoi ? `ban:${nguoi.phien}` : 'toi', ds: ca.map((c) => ({ id: c.id, cm: c.cm })) };
    const be = `<div class="be-o"><div class="be-khung k-go"><div class="be-nuoc"><canvas class="be-canvas"></canvas><div class="nhan-be k-toi" hidden></div></div></div>
      <p class="goi-y-be">Bấm vào cá để xem tên và cỡ. Cá Hiếm trở lên bơi lấp lánh.</p></div>`;
    if (nguoi) {
      const ben = `<div class="ben-be">
        <div class="nhom-tieu-de">Trong bể <small>${ca.length}/${suc} con</small></div>
        <div class="danh-sach">${ca.length ? ca.map((c) => dong(c, '')).join('') : '<p class="meme">Bể còn trống trơn, chưa thả con cá nào.</p>'}</div>
      </div>`;
      return G.hop({
        lop: 'be-ca xem-ban', rong: 1000, tieuDe: `Bể cá của ${esc(nguoi.ten)}`, icon: 'gio-ca',
        phu: `<b>${ca.length}</b>/${suc} con trong bể`,
        than: `${be}${ben}`,
        chan: '<div class="day-phai"><button class="nut-phu" data-lam="be-chup">Chụp bể</button><button class="nut-chinh" data-dong>Đóng</button></div>',
      });
    }
    const day = ca.length >= suc;
    const gio = S.gio.map((c, i) => ({ c, i })).filter(({ c }) => vaoDuoc(c));
    const ke = BAC[S.beCa.bac + 1];
    const ben = `<div class="ben-be">
      <div class="nhom-tieu-de">Trong bể <small>${ca.length}/${suc} con</small></div>
      <div class="danh-sach">${ca.length ? ca.map((c, i) => dong(c, `<button class="chip" data-lam="be-ra-gio" data-i="${i}" ${S.gio.length >= S.gioToiDa ? 'disabled' : ''}>Ra giỏ</button>`)).join('') : '<p class="meme">Chưa có con nào. Thả cá từ giỏ vào nha.</p>'}</div>
      <div class="nhom-tieu-de">Trong giỏ <small>${day ? 'bể đầy rồi' : 'cá giữ lại, chưa bán'}</small></div>
      <div class="danh-sach">${gio.length ? gio.map(({ c, i }) => dong(c, `<button class="chip" data-lam="be-tha" data-i="${i}" ${day ? 'disabled' : ''}>Thả vào bể</button>`)).join('') : '<p class="meme">Giỏ chưa có cá (rác không thả bể được).</p>'}</div>
    </div>`;
    return G.hop({
      lop: 'be-ca', rong: 1000, tieuDe: 'Bể cá nhà mình', icon: 'gio-ca',
      phu: `<b>${ca.length}</b>/${suc} con · người cùng map bấm vào bạn là xem được bể này`,
      than: `${be}${ben}`,
      chan: `<span class="phu">${ke ? `Nâng bể chứa được <b>${ke.sucChua}</b> con` : 'Bể đã to nhất rồi'}</span>
        <div class="day-phai">${ke ? `<button class="nut-chinh" data-lam="be-nang" ${S.xu < ke.xu ? 'disabled' : ''}>Nâng bể · ${so(ke.xu)} xu</button>` : ''}<button class="nut-phu" data-lam="be-chup">Chụp bể</button><button class="nut-phu" data-mo="gio-ca">Giỏ cá</button></div>`,
    });
  }
  G.themMan('be-ca', 'Bể cá', ve, {
    'be-tha': (el) => tha(Number(el.dataset.i), el.dataset.tu === 'gio'),
    'be-ra-gio': (el) => raGio(Number(el.dataset.i)),
    'be-nang': () => {
      const ke = BAC[S.beCa.bac + 1];
      if (ke) G.xacNhan({ tieuDe: 'Nâng bể cá?', noiDung: `Tốn <b>${so(ke.xu)} xu</b>, bể chứa được <b>${ke.sucChua}</b> con (đang ${sucChua()}).`, nut: 'Nâng luôn', lam: 'be-chot-nang' });
    },
    'be-chot-nang': () => nangBe(),
    'be-chup': () => chup(),
  });

  // ---------- vẽ bể ----------
  // Một lần vẽ đang chạy: canvas, cỡ W x H pixel nghệ thuật, n px thiết bị mỗi pixel nghệ thuật, nền, cá, bọt, lấp lánh.
  let ban = null;
  // ảnh cá trong cảnh (sinh-vat/anh/canh/, đúng file của rig.ca[id].anh): cảnh đã nạp nên lấy từ bộ đệm trình duyệt
  const anhCa = new Map();
  const anhCua = (id) => {
    let a = anhCa.get(id);
    if (!a) {
      a = new Image();
      a.src = `${DUONG.anhCa}${rig.ca[id].anh.split('/').pop()}`;
      anhCa.set(id, a);
    }
    return a;
  };
  const mauBac = (h) => getComputedStyle(document.documentElement).getPropertyValue(`--r-${h}`).trim() || '#ffffff';
  function taoCa(c, B, giu) {
    const l = G.loai(c.id);
    const rong = rig.ca[c.id]?.rong || 40; // px thế giới, người cao 100
    const coT = l.cm && c.cm ? 0.85 + (0.3 * (c.cm - l.cm[0])) / Math.max(1, l.cm[1] - l.cm[0]) : 1;
    // pixel nghệ thuật; bể 300 x 170 thì cá 40 px thế giới khoảng 25; cá nhỏ (lòng tong, lia thia) không nhỏ hơn CA_NHO_NHAT để
    // vẫn thấy rõ trên bể thấp của điện thoại
    const w = Math.max(CA_NHO_NHAT, rong * 0.62 * coT * Math.min(B.W / 300, B.H / 170));
    const ca = giu || {
      x: B.W * (0.15 + Math.random() * 0.7), y: B.H * (0.2 + Math.random() * 0.45), vx: 0, vy: 0, tx: 0, ty: 0, hen: 0, huong: Math.random() < 0.5 ? -1 : 1,
      sang: Math.random(),
    };
    return Object.assign(ca, { id: c.id, cm: c.cm, l, w, anh: anhCua(c.id), toc: (20 * Math.sqrt(40 / rong)) * (0.75 + Math.random() * 0.35), lapLanh: LAP_LANH.includes(l.hiem), mau: mauBac(l.hiem) });
  }
  // Cỡ bể theo chỗ trống: W x H pixel nghệ thuật, mỗi pixel nghệ thuật 2 px thiết kế = n px thiết bị. Rộng: hết ô chứa (be-o);
  // cao: tỉ lệ bể (0,64) nhưng không quá phần còn trống của lớp hộp thoại (điện thoại thấp: bể thấp lại, hộp thoại không cuộn);
  // bể thấp thì hẹp lại theo (không dẹt quá 2,4 : 1), khung gỗ nằm giữa ô.
  function datCo(B) {
    const k = heSoGui();
    const n = trangThaiCoGui().n;
    const cao = (el) => el.getBoundingClientRect().height / k;
    const rong = Math.max(120, Math.floor((B.o.getBoundingClientRect().width / k - 32) / 2)); // 32: viền khung gỗ dày hai bên
    B.canvas.style.height = '0px';
    const lop = B.o.closest('.lop-hop-thoai');
    const cs = getComputedStyle(lop);
    const than = B.o.closest('.than-hop');
    const trong = cao(lop) - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom) - (cao(B.o.closest('.hop-thoai')) - cao(than)) - cao(B.o) - 8;
    const H = Math.max(60, Math.min(Math.round(rong * 0.64), Math.floor(trong / 2)));
    const W = Math.min(rong, Math.round(H * 2.4));
    B.canvas.style.height = `${(B.H ?? H) * 2}px`;
    if (B.W === W && B.H === H && B.n === n) return;
    Object.assign(B, { W, H, n });
    B.canvas.style.width = `${W * 2}px`;
    B.canvas.style.height = `${H * 2}px`;
    B.canvas.width = W * n;
    B.canvas.height = H * n;
    B.nen = veNen(W, H);
    B.ca = B.ds.map((c, i) => taoCa(c, B, B.ca?.[i]));
  }
  function batDau() {
    dung();
    const canvas = document.querySelector('.hop-thoai.be-ca .be-canvas');
    if (!canvas || !dangXem) return;
    const nuoc = canvas.parentElement;
    const B = { canvas, o: canvas.closest('.be-o'), nhan: nuoc.querySelector('.nhan-be'), chu: dangXem.chu, ds: dangXem.ds, ca: null, bot: [], sao: [], t: 0, tTruoc: performance.now(), chon: null };
    // vẽ lại cùng bể (thả thêm, đem ra, nâng): cá cũ giữ chỗ đang bơi, không nhảy chỗ
    const cu = ban?.chu === B.chu ? [...ban.ca] : [];
    datCo(B);
    B.ca = B.ds.map((c) => {
      const j = cu.findIndex((x) => x.id === c.id && x.cm === c.cm);
      return taoCa(c, B, j >= 0 ? cu.splice(j, 1)[0] : null);
    });
    canvas.addEventListener('pointerdown', (e) => bamCa(B, e));
    ban = B;
    B.raf = requestAnimationFrame(function buoc(t) {
      if (ban !== B || !canvas.isConnected) return;
      const dt = Math.max(0, Math.min(0.05, (t - B.tTruoc) / 1000)); // nhịp đầu của rAF có thể sớm hơn performance.now() lúc mở
      B.tTruoc = t;
      capNhat(B, dt);
      veKhung(B);
      B.raf = requestAnimationFrame(buoc);
    });
  }
  function dung() {
    if (ban) cancelAnimationFrame(ban.raf);
  }
  window.addEventListener('gui-doi-co', () => ban?.canvas.isConnected && datCo(ban));
  window.addEventListener('resize', () => ban?.canvas.isConnected && datCo(ban));

  function capNhat(B, dt) {
    B.t += dt;
    const { W, H } = B;
    const dayY = H * 0.8;
    for (const c of B.ca) {
      const h = c.w * 0.45;
      const x0 = c.w / 2 + 3, x1 = W - c.w / 2 - 3, y0 = h / 2 + 6, y1 = dayY - h / 2 - 2;
      c.hen -= dt;
      if (c.hen <= 0 || Math.hypot(c.tx - c.x, c.ty - c.y) < 4) {
        c.tx = x0 + Math.random() * Math.max(1, x1 - x0);
        c.ty = y0 + Math.random() * Math.max(1, y1 - y0);
        c.hen = 3 + Math.random() * 5;
      }
      const dx = c.tx - c.x, dy = c.ty - c.y;
      const d = Math.hypot(dx, dy) || 1;
      const muon = Math.min(c.toc, d * 1.5);
      const tron = Math.min(1, dt * 1.2);
      c.vx += ((dx / d) * muon - c.vx) * tron;
      c.vy += ((dy / d) * muon * 0.6 - c.vy) * tron;
      c.x = Math.max(x0, Math.min(x1, c.x + c.vx * dt));
      c.y = Math.max(y0, Math.min(y1, c.y + c.vy * dt));
      if (c.vx > 1.5) c.huong = 1;
      else if (c.vx < -1.5) c.huong = -1;
      // lấp lánh của cá Hiếm trở lên
      if (c.lapLanh && (c.sang -= dt) <= 0) {
        c.sang = 0.15 + Math.random() * 0.3;
        // quanh mép thân cá (giữa thân thì lẫn vào màu cá)
        const a = Math.random() * Math.PI * 2;
        B.sao.push({ x: c.x + Math.cos(a) * c.w * 0.45, y: c.y + Math.sin(a) * h * 0.6, t: 0, mau: c.mau });
      }
      if (Math.random() < dt * 0.15) B.bot.push({ x: c.x + c.huong * c.w * 0.45, y: c.y - h * 0.1, t: 0, lon: 0, lac: Math.random() * 6 });
    }
    // bọt khí từ đá sủi
    if (Math.random() < dt * 2.4) B.bot.push({ x: B.nen.sui.x + (Math.random() - 0.5) * 3, y: B.nen.sui.y - 3, t: 0, lon: Math.random() < 0.35 ? 2 : Math.random() < 0.5 ? 1 : 0, lac: Math.random() * 6 });
    for (const b of B.bot) {
      b.t += dt;
      b.y -= (10 + b.lon * 3) * dt;
    }
    B.bot = B.bot.filter((b) => b.y > 2);
    for (const s of B.sao) s.t += dt;
    B.sao = B.sao.filter((s) => s.t < 0.6);
  }

  function veKhung(B) {
    const g = B.canvas.getContext('2d');
    const { n, W, H } = B;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.imageSmoothingEnabled = false;
    g.drawImage(B.nen.nen, 0, 0, W * n, H * n);
    g.drawImage(B.nen.rong[Math.floor(B.t * 1.6) % 2], 0, 0, W * n, H * n);
    g.drawImage(B.nen.truoc, 0, 0, W * n, H * n);
    // cá: mịn, sau trước theo y
    g.imageSmoothingEnabled = true;
    g.imageSmoothingQuality = 'high';
    for (const c of [...B.ca].sort((a, b) => a.y - b.y)) {
      if (!c.anh.complete || !c.anh.naturalWidth) continue;
      const dw = c.w * n;
      const dh = (dw * c.anh.naturalHeight) / c.anh.naturalWidth;
      const nghieng = Math.max(-0.3, Math.min(0.3, Math.atan2(c.vy, Math.abs(c.vx) + 4) * 0.8)); // ngóc đầu khi bơi lên
      g.setTransform(c.huong, 0, 0, 1, c.x * n, (c.y + Math.sin(B.t * 3 + c.x) * 0.6) * n);
      g.rotate(nghieng);
      g.drawImage(c.anh, -dw / 2, -dh / 2, dw, dh);
    }
    g.setTransform(1, 0, 0, 1, 0, 0);
    // bọt khí và lấp lánh: đúng lưới pixel nghệ thuật
    const o = (x, y, mau) => {
      g.fillStyle = mau;
      g.fillRect(Math.round(x) * n, Math.round(y) * n, n, n);
    };
    for (const b of B.bot) {
      const x = Math.round(b.x + Math.sin(b.t * 4 + b.lac) * 1.2), y = Math.round(b.y);
      if (b.lon === 0) o(x, y, NUOC[0]);
      else {
        const r = b.lon;
        for (let a = 0; a < 8; a++) {
          const px = Math.round(Math.cos((a * Math.PI) / 4) * r), py = Math.round(Math.sin((a * Math.PI) / 4) * r);
          o(x + px, y + py, '#e8f8ff');
        }
        o(x - Math.ceil(r / 2), y - Math.ceil(r / 2), '#ffffff');
      }
    }
    // lấp lánh: sao bốn cánh lớn dần rồi tắt; tâm trắng, cánh vàng nhạt, đầu cánh màu bậc
    for (const s of B.sao) {
      const k = s.t < 0.12 ? 1 : s.t < 0.3 ? 2 : s.t < 0.45 ? 3 : 1;
      for (let i = 1; i <= k; i++) {
        const mau = i === 3 ? s.mau : '#fff4c2';
        o(s.x - i, s.y, mau);
        o(s.x + i, s.y, mau);
        o(s.x, s.y - i, mau);
        o(s.x, s.y + i, mau);
      }
      o(s.x, s.y, '#ffffff');
    }
    veNhan(B);
  }

  // bấm cá: nhãn tên, cm, bậc trên đầu con cá đó (theo cá 3 giây)
  function bamCa(B, e) {
    const r = B.canvas.getBoundingClientRect();
    const x = ((e.clientX - r.left) / r.width) * B.W, y = ((e.clientY - r.top) / r.height) * B.H;
    const trung = [...B.ca].sort((a, b) => b.y - a.y).find((c) => Math.abs(x - c.x) < c.w / 2 && Math.abs(y - c.y) < c.w * 0.3);
    B.chon = trung ? { c: trung, het: performance.now() + 3000 } : null;
    if (trung) {
      const l = trung.l;
      B.nhan.innerHTML = `<b>${l.ten}</b>${trung.cm ? ` · ${trung.cm} cm` : ''} <span class="nhan-hiem" style="--mau: var(--r-${l.hiem})">${HIEM[l.hiem]}</span>`;
    }
  }
  function veNhan(B) {
    const ch = B.chon;
    if (!ch || performance.now() > ch.het) {
      if (!B.nhan.hidden) B.nhan.hidden = true;
      B.chon = null;
      return;
    }
    B.nhan.hidden = false;
    const c = ch.c;
    // toạ độ thiết kế (2 px mỗi pixel nghệ thuật), làm tròn về pixel nghệ thuật; nhãn nằm trên đầu cá, không ra ngoài bể
    // (sát mặt nước thì xuống dưới bụng cá)
    const w = B.nhan.offsetWidth, h = B.nhan.offsetHeight;
    const x = Math.min(Math.max(Math.round(c.x) * 2, w / 2), B.W * 2 - w / 2);
    const tren = Math.round(c.y - c.w * 0.28) * 2;
    const y = tren - h >= 0 ? tren - h : Math.round(c.y + c.w * 0.28) * 2;
    const chan = (v) => Math.round(v / 2) * 2; // đúng lưới pixel nghệ thuật của khung
    B.nhan.style.transform = `translate(${chan(x - w / 2)}px, ${chan(y)}px)`;
  }

  // Chụp bể: tải ảnh PNG đúng như đang thấy (độ phân giải thiết bị)
  function chup() {
    const c = ban?.canvas;
    if (!c?.isConnected) return chuHud('Mở bể rồi chụp nha');
    c.toBlob((b) => {
      if (!b) return chuHud('Chưa chụp được, thử lại nha');
      const a = document.createElement('a');
      a.href = URL.createObjectURL(b);
      a.download = 'be-ca-xom-cau.png';
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 2000);
      chuHud('Đã tải ảnh bể cá');
    }, 'image/png');
  }

  return {
    // gui-man.js báo đổi màn (choi.js khiDoiMan): màn bể thì bắt đầu vẽ, màn khác thì dừng
    khiDoiMan: (ten) => (ten === 'be-ca' ? batDau() : dung()),
    // presence của chơi chung: tối đa GUI_TOI_DA [id, cm] và sức chứa
    hoSo: () => ({ be: S.beCa.ca.slice(0, GUI_TOI_DA).map((c) => [c.id, c.cm ?? null]), bs: sucChua() }),
    // lọc hồ sơ bể của người khác (presence): chỉ id có trong bảng loài, không rác, cm là số
    locHoSo: (be, bs) => ({
      be: (Array.isArray(be) ? be : []).slice(0, GUI_TOI_DA).filter((x) => Array.isArray(x) && vaoDuoc({ id: x[0] })).map(([id, cm]) => [id, Number.isFinite(cm) ? Math.round(cm) : null]),
      bs: Number.isFinite(bs) ? Math.max(0, Math.min(99, Math.round(bs))) : 0,
    }),
    // mở bể của người khác: { ten, be, bs } (đã lọc)
    xem: (nguoi) => G.mo('be-ca', { nguoi }),
    sucChua,
    // kiểm tra tự động: cá đang bơi trong bể đang mở, toạ độ px CSS trên màn
    caDangBoi: () => {
      if (!ban?.canvas.isConnected) return [];
      const r = ban.canvas.getBoundingClientRect();
      return ban.ca.map((c) => ({ id: c.id, cm: c.cm, w: (c.w / ban.W) * r.width, x: r.left + (c.x / ban.W) * r.width, y: r.top + (c.y / ban.H) * r.height, huong: c.huong, vx: c.vx }));
    },
  };
}
