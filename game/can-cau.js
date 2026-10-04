// Cần câu vẽ mịn (không pixel): thân thon dần từ cán tới ngọn, tay cầm, khoen dây, máy quay, màu và chi tiết theo từng loại cần
// và skin (vat-pham/du-lieu.json: can-tre, can-may, can-nam-cham, can-khuong-tu-nha, skin-can-neon, skin-can-xuong-kraken).
// Hình vẽ theo đơn vị rig (px trên nền 1672): gốc ở nắm tay, trục +x dọc cần về phía ngọn, cán thò ra sau nắm tay DUOI_CAN.
// Mô tả bằng các lệnh kiểu Pixi GraphicsContext (moveTo, poly, circle, fill, stroke...) nên vẽ được hai nơi, đều khử răng cưa:
//   - lớp mịn của game (canh.js): Canvas2D ở độ phân giải thiết bị; layBanVeCan(...).ve(g2) phát lại các lệnh đã ghi (Path2D);
//   - trang thử nhân vật (rig.js không có lớp mịn): layContextCan(...) là GraphicsContext gắn vào nút `can` của tay.
//   veCanLen(ctx, kieu, { cong, chieu, mat, px })
//   cong 0..1: độ cong ngọn khi kéo; chieu +1 hoặc -1: cong về phía +y hay -y của khung cần;
//   mat +1 hoặc -1: máy quay và khoen nằm về phía +y hay -y của khung cần (phía dưới màn hình theo trọng lực);
//   px: độ dài của 1 px màn hình theo đơn vị rig, để nét viền luôn khoảng 1 px.
import { GraphicsContext } from './vendor/pixi-8.21.0.min.js';

// Ghi các lệnh vẽ (cùng tên và ngữ nghĩa với Pixi GraphicsContext: fill và stroke liền sau nhau dùng chung một đường) thành
// Path2D để phát lại ở Canvas2D. Dùng chung cho cần câu (can-cau.js) và phao (cau-ca.js).
const css = (mau, alpha = 1) => {
  const n = typeof mau === 'number' ? mau : parseInt(String(mau).replace('#', ''), 16);
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${alpha})`;
};
export class Ghi {
  constructor() {
    this.ops = [];
    this.p = new Path2D();
    this.moi = false; // đã có hình mới từ lần fill hoặc stroke trước
  }

  #hinh() {
    if (!this.moi) {
      this.p = new Path2D();
      this.moi = true;
    }
    return this.p;
  }

  moveTo(x, y) { this.#hinh().moveTo(x, y); return this; }
  lineTo(x, y) { this.#hinh().lineTo(x, y); return this; }
  quadraticCurveTo(a, b, x, y) { this.#hinh().quadraticCurveTo(a, b, x, y); return this; }
  bezierCurveTo(a, b, c, d, x, y) { this.#hinh().bezierCurveTo(a, b, c, d, x, y); return this; }
  arc(x, y, r, a0, a1, nguoc = false) { this.#hinh().arc(x, y, r, a0, a1, nguoc); return this; }
  closePath() { this.#hinh().closePath(); return this; }
  poly(ds, dong = true) {
    const p = this.#hinh();
    p.moveTo(ds[0], ds[1]);
    for (let i = 2; i < ds.length; i += 2) p.lineTo(ds[i], ds[i + 1]);
    if (dong) p.closePath();
    return this;
  }

  circle(x, y, r) { const p = this.#hinh(); p.moveTo(x + r, y); p.arc(x, y, r, 0, 2 * Math.PI); return this; }
  ellipse(x, y, rx, ry) { const p = this.#hinh(); p.moveTo(x + rx, y); p.ellipse(x, y, rx, ry, 0, 0, 2 * Math.PI); return this; }
  roundRect(x, y, w, h, r) { this.#hinh().roundRect(x, y, w, h, r); return this; }
  fill({ color, alpha = 1 }) {
    this.ops.push({ p: this.p, f: css(color, alpha) });
    this.moi = false;
    return this;
  }

  stroke({ color, width = 1, alpha = 1, cap = 'butt', join = 'miter' }) {
    this.ops.push({ p: this.p, s: css(color, alpha), w: width, cap, join });
    this.moi = false;
    return this;
  }

  // phát lại lên Canvas2D `g` (toạ độ theo biến đổi đang đặt trên g)
  ve(g) {
    for (const o of this.ops) {
      if (o.f) {
        g.fillStyle = o.f;
        g.fill(o.p);
      } else {
        g.strokeStyle = o.s;
        g.lineWidth = o.w;
        g.lineCap = o.cap;
        g.lineJoin = o.join;
        g.stroke(o.p);
      }
    }
  }

  destroy() { this.ops.length = 0; }
}

export const DAI_CAN = 84; // chiều dài cần câu (đơn vị rig)
export const DUOI_CAN = 7; // phần cán thò ra sau nắm tay

// Đủ cho mọi cần và skin hiện có; id lạ thì rơi về cần tre.
export const KIEU_CAN = {
  'can-tre': {},
  'can-may': {},
  'can-nam-cham': {},
  'can-khuong-tu-nha': {},
  'skin-can-neon': {},
  'skin-can-xuong-kraken': {},
  'chich-dien': {}, // cần chích điện của NPC động Tư Chích (npc-dong.js), không bán
};
export const kieuCanHopLe = (id) => (id && KIEU_CAN[id] ? id : 'can-tre');
// skin đang mặc thì thay hình cần; không thì theo cần đang cầm
export const kieuCanTu = (canId, skinId) => kieuCanHopLe(skinId || canId);

const SO_DOAN = 30;
const NET = '#33210f';

// Trục cần: điểm P(s) và pháp tuyến n(s), s 0 (cán) tới 1 (ngọn); ngọn cong đều theo s bình phương.
function truc(cong, chieu) {
  const lech = cong * 13 * chieu;
  const diem = (s) => ({ x: -DUOI_CAN + s * DAI_CAN, y: lech * s * s });
  const huong = (s) => {
    const a = diem(Math.max(0, s - 1e-3));
    const b = diem(Math.min(1, s + 1e-3));
    const dx = b.x - a.x;
    const dy = b.y - a.y;
    const d = Math.hypot(dx, dy) || 1;
    return { tx: dx / d, ty: dy / d, nx: -dy / d, ny: dx / d };
  };
  return { diem, huong, lech };
}

// Bán kính thân: cán phình nhẹ, hết cán thì thon dần tới ngọn.
const DAY_THAN = 1.3; // cần đủ dày để thấy rõ chi tiết ở màn điện thoại
function banKinh(s) {
  if (s < 0.2) return (2.7 - 0.2 * (s / 0.2)) * DAY_THAN;
  if (s < 0.3) return (2.5 - 0.35 * ((s - 0.2) / 0.1)) * DAY_THAN;
  const u = (s - 0.3) / 0.7;
  return (2.15 - 1.3 * u ** 0.85) * DAY_THAN;
}

const diemTrenThan = (T, s, k) => {
  const p = T.diem(s);
  const h = T.huong(s);
  return { x: p.x + h.nx * k, y: p.y + h.ny * k, h };
};

// dải thân từ s0 tới s1 (bán kính nhân heSo, lệch bù le theo pháp tuyến)
function daiThan(T, s0, s1, heSo = 1, le = 0) {
  const tren = [];
  const duoi = [];
  const n = Math.max(2, Math.ceil(SO_DOAN * (s1 - s0)));
  for (let i = 0; i <= n; i++) {
    const s = s0 + ((s1 - s0) * i) / n;
    const r = banKinh(s) * heSo;
    const a = diemTrenThan(T, s, r + le);
    const b = diemTrenThan(T, s, -r + le);
    tren.push(a.x, a.y);
    duoi.unshift(b.x, b.y);
  }
  return [...tren, ...duoi];
}

function duongDoc(T, s0, s1, k, so = 12) {
  const ds = [];
  for (let i = 0; i <= so; i++) {
    const s = s0 + ((s1 - s0) * i) / so;
    const r = banKinh(s);
    const p = diemTrenThan(T, s, r * k);
    ds.push(p.x, p.y);
  }
  return ds;
}

const lamDuong = (ctx, ds, mau, w, alpha = 1) => {
  ctx.moveTo(ds[0], ds[1]);
  for (let i = 2; i < ds.length; i += 2) ctx.lineTo(ds[i], ds[i + 1]);
  ctx.stroke({ color: mau, width: w, alpha, cap: 'round', join: 'round' });
};

// vòng quấn ngang thân tại s (độ dài d theo trục)
function vongNgang(ctx, T, s, d, mau, px, vien = null) {
  const r = banKinh(s) + 0.18;
  const a = diemTrenThan(T, s - d / 2 / DAI_CAN, r);
  const b = diemTrenThan(T, s - d / 2 / DAI_CAN, -r);
  const c = diemTrenThan(T, s + d / 2 / DAI_CAN, -r);
  const e = diemTrenThan(T, s + d / 2 / DAI_CAN, r);
  ctx.poly([a.x, a.y, e.x, e.y, c.x, c.y, b.x, b.y]).fill({ color: mau });
  if (vien) ctx.poly([a.x, a.y, e.x, e.y, c.x, c.y, b.x, b.y]).stroke({ color: vien, width: px * 0.7, join: 'round' });
}

// khoen dẫn dây: vòng nhỏ nhô khỏi mặt dưới thân qua một chân ngắn
function khoen(ctx, T, s, mat, mau, px, ban = 1.6) {
  const r = banKinh(s);
  const goc = diemTrenThan(T, s, mat * r);
  const x = goc.x + goc.h.nx * mat * (1.4 + ban * 0.4);
  const y = goc.y + goc.h.ny * mat * (1.4 + ban * 0.4);
  ctx.moveTo(goc.x, goc.y).lineTo(x - goc.h.nx * mat * ban * 0.2, y - goc.h.ny * mat * ban * 0.2).stroke({ color: mau, width: px * 0.9, cap: 'round' });
  ctx.circle(x + goc.h.nx * mat * ban * 0.15, y + goc.h.ny * mat * ban * 0.15, ban).stroke({ color: mau, width: Math.max(px * 0.95, 0.55), cap: 'round' });
}

// Máy quay cạnh cán tại s về phía mat. loai: 'dung' (máy đứng, ống chỉ tròn) hoặc 'co-dien' (máy tròn vàng).
function mayQuay(ctx, T, s, mat, px, c) {
  const r = banKinh(s);
  const g = diemTrenThan(T, s, mat * r);
  const { nx, ny, tx, ty } = g.h;
  const pn = (a, b) => ({ x: g.x + nx * mat * a + tx * b, y: g.y + ny * mat * a + ty * b });
  // chân máy: thanh nhỏ nối vào thân
  const c1 = pn(0, -1.4);
  const c2 = pn(2.3, 0.2);
  ctx.moveTo(c1.x, c1.y).lineTo(c2.x, c2.y).stroke({ color: c.vien, width: 2.1 + px, cap: 'round' });
  ctx.moveTo(c1.x, c1.y).lineTo(c2.x, c2.y).stroke({ color: c.chan, width: 1.5, cap: 'round' });
  // thân máy
  const t = pn(c.r + 2.2, 0.4);
  ctx.circle(t.x, t.y, c.r + 0.15).fill({ color: c.vien });
  ctx.circle(t.x, t.y, c.r - px * 0.4).fill({ color: c.than });
  if (c.loai === 'dung') {
    // ống chỉ: vành bạc, rãnh tối, nắp tròn
    ctx.circle(t.x, t.y, c.r * 0.74).fill({ color: c.vanh });
    ctx.circle(t.x, t.y, c.r * 0.5).fill({ color: c.long });
    ctx.circle(t.x - tx * c.r * 0.12, t.y - ty * c.r * 0.12, c.r * 0.22).fill({ color: c.vanh });
    // cần gạt dây
    const u = { x: t.x + nx * mat * c.r * 0.9 + tx * c.r * 0.8, y: t.y + ny * mat * c.r * 0.9 + ty * c.r * 0.8 };
    const v = { x: t.x - tx * c.r * 0.55, y: t.y - ty * c.r * 0.55 };
    ctx.moveTo(v.x, v.y).quadraticCurveTo(u.x, u.y, t.x + tx * c.r * 1.05, t.y + ty * c.r * 1.05).stroke({ color: c.vanh, width: px * 0.9, cap: 'round' });
  } else {
    // máy tròn kiểu cũ: 3 nan hoa quanh trục
    for (let i = 0; i < 3; i++) {
      const a = (i * 2 * Math.PI) / 3 + 0.5;
      ctx.moveTo(t.x, t.y).lineTo(t.x + Math.cos(a) * c.r * 0.82, t.y + Math.sin(a) * c.r * 0.82).stroke({ color: c.vanh, width: px * 1.0, cap: 'round' });
    }
    ctx.circle(t.x, t.y, c.r * 0.28).fill({ color: c.vanh });
  }
  // tay quay: cánh tay ra phía sau, núm tròn ở đầu
  const dau = { x: t.x - tx * (c.r + 1.2) + nx * mat * c.r * 0.35, y: t.y - ty * (c.r + 1.2) + ny * mat * c.r * 0.35 };
  ctx.moveTo(t.x, t.y).lineTo(dau.x, dau.y).stroke({ color: c.vien, width: 1.7 + px * 0.6, cap: 'round' });
  ctx.moveTo(t.x, t.y).lineTo(dau.x, dau.y).stroke({ color: c.tay, width: 0.95, cap: 'round' });
  ctx.circle(dau.x, dau.y, 1.15).fill({ color: c.num }).stroke({ color: c.vien, width: px * 0.7 });
}

// ---------- từng loại ----------
const DAC_TA = {
  'can-tre': {
    chinh: '#c28d4d', toi: '#8a5a2a', sang: '#e8c27f', cuoi: '#d9b772',
    veTrang(ctx, T, px) {
      // đốt tre: vòng sẫm và gờ nhô nhẹ
      for (const s of [0.34, 0.52, 0.68, 0.82]) {
        const r = banKinh(s);
        const a = diemTrenThan(T, s, r + 0.25);
        const b = diemTrenThan(T, s, -r - 0.25);
        ctx.moveTo(a.x, a.y).lineTo(b.x, b.y).stroke({ color: '#6e4521', width: px * 1.2, cap: 'round' });
      }
      // dây quấn cán: các nét chéo màu kem
      for (let i = 0; i < 6; i++) {
        const s = 0.015 + i * 0.027;
        const a = diemTrenThan(T, s, banKinh(s) + 0.1);
        const b = diemTrenThan(T, s + 0.016, -banKinh(s) - 0.1);
        ctx.moveTo(a.x, a.y).lineTo(b.x, b.y).stroke({ color: '#f1e0b0', width: px * 1.4, cap: 'round' });
      }
    },
    khoen: { mau: '#6e4521', cac: [0.44, 0.62, 0.8], dau: '#6e4521' },
  },
  'can-may': {
    chinh: '#31343d', toi: '#1c1e25', sang: '#6a6f7c', cuoi: '#3a3d47',
    veTrang(ctx, T, px) {
      for (const [s, d] of [[0.31, 2.2], [0.35, 1.0], [0.58, 2.0]]) vongNgang(ctx, T, s, d, '#d9342b', px);
      vongNgang(ctx, T, 0.015, 2.6, '#d9342b', px);
      // tay cầm xốp: vạch ngang
      for (let i = 0; i < 5; i++) {
        const s = 0.05 + i * 0.03;
        const a = diemTrenThan(T, s, banKinh(s) + 0.1);
        const b = diemTrenThan(T, s, -banKinh(s) - 0.1);
        ctx.moveTo(a.x, a.y).lineTo(b.x, b.y).stroke({ color: '#4a4e5a', width: px * 0.9, cap: 'round' });
      }
    },
    khoen: { mau: '#c9ced8', cac: [0.38, 0.52, 0.66, 0.8, 0.92], dau: '#c9ced8' },
    may: { s: 0.17, loai: 'dung', r: 6.4, than: '#3b3f4a', vien: '#14161b', vanh: '#c9ced8', long: '#242730', chan: '#8a8f9c', tay: '#aeb3bf', num: '#d9342b' },
  },
  'can-nam-cham': {
    chinh: '#7a4f2d', toi: '#4d2f18', sang: '#b5824a', cuoi: '#8a5a33',
    veTrang(ctx, T, px) {
      for (const s of [0.32, 0.5, 0.7]) vongNgang(ctx, T, s, 2.4, '#d99a35', px);
      vongNgang(ctx, T, 0.02, 2.4, '#d99a35', px);
      // nam châm gắn ở ngọn: móng ngựa đỏ, hai đầu bạc, bụng tròn hướng về phía trước
      const tip = T.diem(1);
      const h = T.huong(1);
      const P = (u, v) => ({ x: tip.x + h.tx * u + h.nx * v, y: tip.y + h.ty * u + h.ny * v });
      const a0 = P(0.2, -2.3);
      const a1 = P(0.2, 2.3);
      const c0 = P(9, -2.5);
      const c1 = P(9, 2.5);
      const uon = () => ctx.moveTo(a0.x, a0.y).bezierCurveTo(c0.x, c0.y, c1.x, c1.y, a1.x, a1.y);
      uon().stroke({ color: NET, width: 3.6 + px * 1.2, cap: 'butt', join: 'round' });
      uon().stroke({ color: '#d6352b', width: 2.4, cap: 'butt', join: 'round' });
      for (const v of [-2.3, 2.3]) ctx.moveTo(P(0.2, v).x, P(0.2, v).y).lineTo(P(2.1, v).x, P(2.1, v).y).stroke({ color: '#d4d8de', width: 2.4, cap: 'butt' });
    },
    khoen: { mau: '#d99a35', cac: [0.42, 0.58, 0.74, 0.88], dau: '#d99a35' },
    may: { s: 0.17, loai: 'co-dien', r: 6.2, than: '#e2a826', vien: '#4a2f12', vanh: '#fff0b0', long: '#7a4f12', chan: '#b98414', tay: '#d9a030', num: '#5a3510' },
  },
  'can-khuong-tu-nha': {
    chinh: '#4f3322', toi: '#2e1c11', sang: '#8b6445', cuoi: '#5c3d28',
    veTrang(ctx, T, px) {
      // vòng ngọc bích quấn thân, mũ vàng ở ngọn
      for (const s of [0.24, 0.44, 0.64]) {
        vongNgang(ctx, T, s, 3.2, '#3fb28b', px, '#176b50');
        const c = diemTrenThan(T, s, 0);
        ctx.circle(c.x - c.h.tx * 0.5, c.y - c.h.ty * 0.5, 0.9).fill({ color: '#b8f2dc', alpha: 0.8 });
      }
      vongNgang(ctx, T, 0.97, 4.2, '#e8b73a', px, '#7a5410');
      vongNgang(ctx, T, 0.06, 2.2, '#e8b73a', px, '#7a5410');
      // thân vân gỗ
      lamDuong(ctx, duongDoc(T, 0.3, 0.95, 0.35), '#6a4630', px * 0.8, 0.8);
      // tua đỏ treo ở đuôi cán: nút vàng và dải tua xoè ra phía sau
      const g = T.diem(0);
      const h = T.huong(0);
      const o = { x: g.x - h.tx * 1.2, y: g.y - h.ty * 1.2 };
      ctx.circle(o.x, o.y, 1.7).fill({ color: '#e8b73a' }).stroke({ color: '#7a5410', width: px * 0.7 });
      for (let i = -2; i <= 2; i++) {
        const a = Math.atan2(h.ty, h.tx) + Math.PI + i * 0.2;
        const x1 = o.x + Math.cos(a) * 9.5;
        const y1 = o.y + Math.sin(a) * 9.5;
        ctx.moveTo(o.x, o.y).lineTo(x1, y1).stroke({ color: '#c92a2a', width: 1.15, cap: 'round' });
      }
    },
    khoen: { mau: '#e8b73a', cac: [0.34, 0.54, 0.74, 0.9], dau: '#e8b73a' },
  },
  'skin-can-neon': {
    chinh: '#1a1722', toi: '#0d0b12', sang: '#4a4360', cuoi: '#221e2e',
    veTrang(ctx, T, px) {
      // viền neon hồng và xanh dọc thân kèm quầng sáng đặc (không mờ lan)
      const hong = duongDoc(T, 0.32, 0.99, 0.5);
      const xanh = duongDoc(T, 0.32, 0.99, -0.5);
      lamDuong(ctx, hong, '#ff4fb0', 2.0, 0.3);
      lamDuong(ctx, xanh, '#3cdcff', 2.0, 0.3);
      lamDuong(ctx, hong, '#ff8ccc', px * 1.0);
      lamDuong(ctx, xanh, '#9aeeff', px * 1.0);
      for (const [s, m] of [[0.05, '#ff4fb0'], [0.3, '#3cdcff'], [0.62, '#ff4fb0']]) vongNgang(ctx, T, s, 1.8, m, px);
      const t = T.diem(1);
      ctx.circle(t.x, t.y, 2.5).fill({ color: '#ff4fb0', alpha: 0.35 });
      ctx.circle(t.x, t.y, 1.35).fill({ color: '#ffd1ea' });
    },
    khoen: { mau: '#3cdcff', cac: [0.42, 0.56, 0.7, 0.84], dau: '#3cdcff' },
    may: { s: 0.17, loai: 'dung', r: 6.4, than: '#5b34b8', vien: '#150d33', vanh: '#3cdcff', long: '#241254', chan: '#7a5ae0', tay: '#9a7aff', num: '#ff4fb0' },
  },
  'skin-can-xuong-kraken': {
    chinh: '#3f2c5e', toi: '#241635', sang: '#7a5aa6', cuoi: '#4a3470',
    veTrang(ctx, T, px) {
      // cán xương trắng: hai đầu khớp ở đuôi, khía ngang
      for (const s of [0.05, 0.1, 0.16]) vongNgang(ctx, T, s, 1.2, '#f4ead0', px);
      const g = T.diem(0);
      const h = T.huong(0);
      for (const k of [-1.5, 1.5]) {
        const cx = g.x - h.tx * 1.0 + h.nx * k;
        const cy = g.y - h.ty * 1.0 + h.ny * k;
        ctx.circle(cx, cy, 2.1).fill({ color: '#efe3c8' }).stroke({ color: '#7a6a4a', width: px * 0.8 });
      }
      // xúc tu hồng quấn dọc thân tới ngọn, nổi giác hút
      const ds = [];
      const giac = [];
      const n = 40;
      for (let i = 0; i <= n; i++) {
        const s = 0.26 + (0.72 * i) / n;
        const r = banKinh(s);
        const lac = Math.sin(i * 0.62) * (r + 0.7);
        const p = diemTrenThan(T, s, lac);
        ds.push(p.x, p.y);
        if (i % 3 === 0) giac.push(p.x, p.y);
      }
      lamDuong(ctx, ds, '#7a1f58', 2.6);
      lamDuong(ctx, ds, '#e65aa0', 1.7);
      for (let i = 0; i < giac.length; i += 2) ctx.circle(giac[i], giac[i + 1], 0.45).fill({ color: '#ffc9e3' });
      // móng xương ở ngọn
      const t = T.diem(1);
      const th = T.huong(1);
      ctx.moveTo(t.x, t.y).quadraticCurveTo(t.x + th.tx * 4.5 + th.nx * 0.5, t.y + th.ty * 4.5 + th.ny * 0.5, t.x + th.tx * 3.2 + th.nx * 4, t.y + th.ty * 3.2 + th.ny * 4).stroke({ color: '#7a6a4a', width: 2.2 + px * 0.6, cap: 'round' });
      ctx.moveTo(t.x, t.y).quadraticCurveTo(t.x + th.tx * 4.5 + th.nx * 0.5, t.y + th.ty * 4.5 + th.ny * 0.5, t.x + th.tx * 3.2 + th.nx * 4, t.y + th.ty * 3.2 + th.ny * 4).stroke({ color: '#f4ead0', width: 1.3, cap: 'round' });
    },
    khoen: { mau: '#efe3c8', cac: [0.4, 0.56, 0.72, 0.88], dau: '#efe3c8' },
  },
  'chich-dien': {
    chinh: '#9aa2ab', toi: '#5e656e', sang: '#d3d8de', cuoi: '#a7aeb6',
    veTrang(ctx, T, px) {
      // sào nhôm: tay cầm cao su đen, hai dây điện đỏ đen chạy dọc thân buộc bằng băng keo, vòng đồng ở ngọn
      for (let i = 0; i < 5; i++) {
        const s = 0.04 + i * 0.035;
        const a = diemTrenThan(T, s, banKinh(s) + 0.1);
        const b = diemTrenThan(T, s, -banKinh(s) - 0.1);
        ctx.moveTo(a.x, a.y).lineTo(b.x, b.y).stroke({ color: '#3a3536', width: px * 0.9, cap: 'round' });
      }
      lamDuong(ctx, duongDoc(T, 0.2, 0.93, 0.95), '#c92a2a', 0.9);
      lamDuong(ctx, duongDoc(T, 0.2, 0.93, -0.95), '#2b2426', 0.9);
      for (const s of [0.36, 0.56, 0.76]) vongNgang(ctx, T, s, 1.6, '#3a3536', px);
      const t = T.diem(1);
      const h = T.huong(1);
      const c = { x: t.x + h.tx * 2.6, y: t.y + h.ty * 2.6 };
      ctx.circle(c.x, c.y, 2.6).stroke({ color: '#5a3510', width: 1.5 + px * 0.6 });
      ctx.circle(c.x, c.y, 2.6).stroke({ color: '#e0a040', width: 1.0 });
    },
    khoen: { mau: '#5e656e', cac: [], dau: '#5e656e' },
  },
};

// cán: màu riêng cho từng loại (đoạn đầu thân)
const CAN_CAN = {
  'can-tre': '#a97437',
  'can-may': '#17181d',
  'can-nam-cham': '#352316',
  'can-khuong-tu-nha': '#2a190f',
  'skin-can-neon': '#0d0b12',
  'skin-can-xuong-kraken': '#efe3c8',
  'chich-dien': '#2b2426',
};

export function veCanLen(ctx, kieu, { cong = 0, chieu = 1, mat = 1, px = 1 } = {}) {
  const k = DAC_TA[kieuCanHopLe(kieu)];
  const id = kieuCanHopLe(kieu);
  const T = truc(cong, chieu);
  const vien = Math.max(px * 1.05, 0.5);

  // máy quay nằm sau thân (vẽ trước) để thân đè lên chân máy
  if (k.may) mayQuay(ctx, T, k.may.s, mat, px, k.may);

  // thân và cán
  const dai = daiThan(T, 0, 1);
  ctx.poly(dai).fill({ color: k.chinh }).stroke({ color: NET, width: vien, join: 'round', cap: 'round' });
  // cán (đoạn đầu) màu riêng
  ctx.poly(daiThan(T, 0, 0.25, 0.97)).fill({ color: CAN_CAN[id] });
  // tô khối trụ: sáng ở mép trên, tối ở mép dưới
  lamDuong(ctx, duongDoc(T, 0.02, 0.99, 0.5), k.sang, Math.max(px * 1.2, 0.5), 0.55);
  lamDuong(ctx, duongDoc(T, 0.02, 0.99, -0.55), k.toi, Math.max(px * 1.3, 0.55), 0.55);
  k.veTrang(ctx, T, px);
  // viền cán và thân vẽ lại lên trên các chi tiết cho mép gọn
  ctx.poly(dai).stroke({ color: NET, width: vien, join: 'round', cap: 'round' });

  // khoen dẫn dây
  const kh = k.khoen;
  for (const s of kh.cac) khoen(ctx, T, s, mat, kh.mau, px);
  // khoen ngọn
  const t = T.diem(1);
  ctx.circle(t.x + T.huong(1).tx * 0.9, t.y + T.huong(1).ty * 0.9, 1.05).stroke({ color: kh.dau, width: Math.max(px * 1.0, 0.55) });
}

// Bản đã dựng dùng chung cho mọi người cầm cùng kiểu: một bản cho mỗi (kiểu, độ cong, chiều cong, phía máy quay). Đổi px (đổi cỡ
// màn) thì dựng lại. Hai kho riêng: GraphicsContext của Pixi (trang thử nhân vật) và Ghi cho Canvas2D (lớp mịn của game).
function khoCan(tao) {
  const nho = new Map();
  let pxNho = 0;
  return (kieu, cong, chieu, mat, px) => {
    if (Math.abs(px - pxNho) > pxNho * 0.02) {
      for (const c of nho.values()) c.destroy();
      nho.clear();
      pxNho = px;
    }
    const kc = Math.round(cong * 20) / 20;
    const khoa = `${kieuCanHopLe(kieu)}|${kc}|${chieu >= 0 ? 1 : -1}|${mat >= 0 ? 1 : -1}`;
    let c = nho.get(khoa);
    if (!c) {
      c = tao();
      veCanLen(c, kieu, { cong: kc, chieu, mat, px: pxNho });
      nho.set(khoa, c);
    }
    return c;
  };
}
export const layContextCan = khoCan(() => new GraphicsContext());
export const layBanVeCan = khoCan(() => new Ghi());
