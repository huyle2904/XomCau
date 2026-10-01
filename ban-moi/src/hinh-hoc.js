// Hàm thuần của bản mới (không đụng DOM, Pixi): đa giác, lưới ô (raster) đi được và nước, trường khoảng cách tới
// nước câu được, lưới A* thô, điểm rơi phao. Mọi toạ độ tính bằng ô (1 ô = 1 pixel nghệ thuật).

import { CHAN_X, CHAN_Y, O_LUOI, QUANG_GAN, QUANG_XA } from './luat.js';

export const kep = (v, a, b) => Math.max(a, Math.min(b, v));
// chân chiếm hộp ±CHAN_X ô ngang, ±CHAN_Y ô dọc (luat.js): chân đứng được khi cả hộp nằm trên ô đi được

// Điểm trong đa giác (quy tắc chẵn lẻ), poly = [[x, y], ...].
export function trongDaGiac(x, y, poly) {
  let trong = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i];
    const [xj, yj] = poly[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) trong = !trong;
  }
  return trong;
}

// Tô đa giác vào lưới ô (ô có tâm nằm trong đa giác): ra[i] = gt.
export function toDaGiac(ra, W, H, poly, gt) {
  const cat = [];
  let y0 = Infinity, y1 = -Infinity;
  for (const [, y] of poly) {
    y0 = Math.min(y0, y);
    y1 = Math.max(y1, y);
  }
  for (let r = Math.max(0, Math.floor(y0)); r <= Math.min(H - 1, Math.ceil(y1)); r++) {
    const yc = r + 0.5;
    cat.length = 0;
    for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      const [xi, yi] = poly[i];
      const [xj, yj] = poly[j];
      if (yi > yc !== yj > yc) cat.push(((xj - xi) * (yc - yi)) / (yj - yi) + xi);
    }
    cat.sort((a, b) => a - b);
    for (let k = 0; k + 1 < cat.length; k += 2) {
      const a = Math.max(0, Math.ceil(cat[k] - 0.5));
      const b = Math.min(W - 1, Math.ceil(cat[k + 1] - 0.5) - 1);
      ra.fill(gt, r * W + a, r * W + b + 1);
    }
  }
}

export function toHop(ra, W, H, [x0, y0, x1, y1], gt) {
  const a = Math.max(0, Math.round(x0));
  const b = Math.min(W, Math.round(x1));
  for (let r = Math.max(0, Math.round(y0)); r < Math.min(H, Math.round(y1)); r++) if (b > a) ra.fill(gt, r * W + a, r * W + b);
}

// Trường khoảng cách (Euclid, quét 2 lượt kiểu 8SSEDT) tới ô hạt gần nhất; hat[i] != 0 là hạt.
// Trả về { d: Float32Array, gan: Int32Array (chỉ số ô hạt gần nhất, -1 = không có) }.
export function truongKhoangCach(hat, W, H) {
  const n = W * H;
  const gan = new Int32Array(n).fill(-1);
  const d = new Float32Array(n).fill(Infinity);
  for (let i = 0; i < n; i++) if (hat[i]) { gan[i] = i; d[i] = 0; }
  const thu = (i, x, y, j) => {
    const g = gan[j];
    if (g < 0) return;
    const gx = g % W, gy = (g - gx) / W;
    const dd = Math.hypot(gx - x, gy - y);
    if (dd < d[i]) { d[i] = dd; gan[i] = g; }
  };
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const i = y * W + x;
      if (y > 0) {
        thu(i, x, y, i - W);
        if (x > 0) thu(i, x, y, i - W - 1);
        if (x < W - 1) thu(i, x, y, i - W + 1);
      }
      if (x > 0) thu(i, x, y, i - 1);
    }
    for (let x = W - 2; x >= 0; x--) thu(y * W + x, x, y, y * W + x + 1);
  }
  for (let y = H - 1; y >= 0; y--) {
    for (let x = W - 1; x >= 0; x--) {
      const i = y * W + x;
      if (y < H - 1) {
        thu(i, x, y, i + W);
        if (x > 0) thu(i, x, y, i + W - 1);
        if (x < W - 1) thu(i, x, y, i + W + 1);
      }
      if (x < W - 1) thu(i, x, y, i + 1);
    }
    for (let x = 1; x < W; x++) thu(y * W + x, x, y, y * W + x - 1);
  }
  return { d, gan };
}

// Bộ va chạm trên lưới ô. diDuoc: Uint8Array W*H (1 = đi được).
// `chanDiDuoc` tra lưới đã co (erode) theo hộp chân: một lần tra thay cho cả hộp, và đi giữa hai điểm đứng được
// cách nhau 1 ô theo ngang hoặc dọc không bao giờ chạm vật (hộp ở giữa nằm trong hợp hai hộp đầu mút).
export function taoVaCham(diDuoc, W, H) {
  const ngang = new Uint8Array(W * H);
  for (let r = 0; r < H; r++) {
    for (let c = 0; c < W; c++) {
      let ok = 1;
      for (let d = -CHAN_X; d <= CHAN_X && ok; d++) {
        const x = c + d;
        ok = x >= 0 && x < W && diDuoc[r * W + x] === 1 ? 1 : 0;
      }
      ngang[r * W + c] = ok;
    }
  }
  const co = new Uint8Array(W * H);
  for (let r = 0; r < H; r++) {
    for (let c = 0; c < W; c++) {
      let ok = 1;
      for (let d = -CHAN_Y; d <= CHAN_Y && ok; d++) {
        const y = r + d;
        ok = y >= 0 && y < H && ngang[y * W + c] === 1 ? 1 : 0;
      }
      co[r * W + c] = ok;
    }
  }
  const tra = (R) => (x, y) => {
    const c = Math.floor(x), r = Math.floor(y);
    return c >= 0 && r >= 0 && c < W && r < H && R[r * W + c] === 1;
  };
  return { diem: tra(diDuoc), chanDiDuoc: tra(co), co };
}

// Lưới thô: ô đi được khi chân đứng ở tâm ô đi được (nhớ kết quả).
export function taoLuoi(chanDiDuoc, rong, cao, o = O_LUOI) {
  const cot = Math.ceil(rong / o);
  const hang = Math.ceil(cao / o);
  const nho = new Uint8Array(cot * hang);
  const tam = (c, r) => ({ x: c * o + o / 2, y: r * o + o / 2 });
  const duoc = (c, r) => {
    if (c < 0 || r < 0 || c >= cot || r >= hang) return false;
    const i = r * cot + c;
    if (!nho[i]) nho[i] = chanDiDuoc(c * o + o / 2, r * o + o / 2) ? 1 : 2;
    return nho[i] === 1;
  };
  // ô đi được gần nhất theo vòng (Chebyshev), trong cùng vòng lấy ô sát điểm nhất; loc(c, r) lọc thêm (tuỳ chọn)
  const gan = (x, y, banMax = 30, loc = null) => {
    const c0 = Math.floor(x / o), r0 = Math.floor(y / o);
    for (let ban = 0; ban <= banMax; ban++) {
      let tot = null, td = Infinity;
      for (let dr = -ban; dr <= ban; dr++) {
        for (let dc = -ban; dc <= ban; dc++) {
          if (Math.max(Math.abs(dc), Math.abs(dr)) !== ban || !duoc(c0 + dc, r0 + dr)) continue;
          if (loc && !loc(c0 + dc, r0 + dr)) continue;
          const p = tam(c0 + dc, r0 + dr);
          const d = Math.hypot(p.x - x, p.y - y);
          if (d < td) { td = d; tot = { c: c0 + dc, r: r0 + dr }; }
        }
      }
      if (tot) return tot;
    }
    return null;
  };
  return { o, cot, hang, duoc, gan, tam, xoaNho: () => nho.fill(0) };
}

// Đi thẳng từ a tới b không chạm vật: lấy mẫu mỗi 1/4 ô (không bỏ sót ô góc mà đường thẳng chỉ cắt qua).
export function tamNhin(chanDiDuoc, ax, ay, bx, by) {
  const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) * 4));
  for (let i = 1; i <= n; i++) if (!chanDiDuoc(ax + ((bx - ax) * i) / n, ay + ((by - ay) * i) / n)) return false;
  return true;
}

class Dong {
  constructor(f) { this.f = f; this.a = []; }
  get dai() { return this.a.length; }
  day(i) {
    const a = this.a, f = this.f;
    let k = a.push(i) - 1;
    while (k > 0) {
      const p = (k - 1) >> 1;
      if (f[a[p]] <= f[i]) break;
      a[k] = a[p];
      k = p;
    }
    a[k] = i;
  }
  lay() {
    const a = this.a, f = this.f;
    const dau = a[0];
    const cuoi = a.pop();
    if (a.length) {
      let k = 0;
      for (;;) {
        let c = 2 * k + 1;
        if (c >= a.length) break;
        if (c + 1 < a.length && f[a[c + 1]] < f[a[c]]) c++;
        if (f[a[c]] >= f[cuoi]) break;
        a[k] = a[c];
        k = c;
      }
      a[k] = cuoi;
    }
    return dau;
  }
}

const CAN2 = Math.SQRT2;
const LANG_GIENG = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, CAN2], [-1, 1, CAN2], [1, -1, CAN2], [-1, -1, CAN2]];

// Đường đi: null = không tới được; [] = đã ở sẵn đó; ngược lại danh sách điểm {x, y} đã làm thẳng.
export function timDuong(luoi, chanDiDuoc, ax, ay, bx, by) {
  const { o, cot, hang, duoc } = luoi;
  const dich = luoi.gan(bx, by);
  if (!dich) return null;
  let bat = { c: Math.floor(ax / o), r: Math.floor(ay / o) };
  if (!duoc(bat.c, bat.r)) bat = luoi.gan(ax, ay, 4);
  if (!bat) return null;
  const tamDich = luoi.tam(dich.c, dich.r);
  const diemDich = (truoc) => (chanDiDuoc(bx, by) && tamNhin(chanDiDuoc, truoc.x, truoc.y, bx, by) ? { x: bx, y: by } : tamDich);

  const n = cot * hang;
  const g = new Float32Array(n).fill(Infinity);
  const f = new Float32Array(n);
  const cha = new Int32Array(n).fill(-1);
  const dong = new Uint8Array(n);
  const h = (c, r) => {
    const dx = Math.abs(c - dich.c), dy = Math.abs(r - dich.r);
    return Math.max(dx, dy) + (CAN2 - 1) * Math.min(dx, dy);
  };
  const i0 = bat.r * cot + bat.c;
  const iD = dich.r * cot + dich.c;
  g[i0] = 0;
  f[i0] = h(bat.c, bat.r);
  const q = new Dong(f);
  q.day(i0);
  while (q.dai) {
    const i = q.lay();
    if (dong[i]) continue;
    dong[i] = 1;
    if (i === iD) break;
    const c = i % cot, r = (i - c) / cot;
    for (const [dc, dr, gia] of LANG_GIENG) {
      const c2 = c + dc, r2 = r + dr;
      if (!duoc(c2, r2)) continue;
      if (dc && dr && !(duoc(c + dc, r) && duoc(c, r + dr))) continue;
      const j = r2 * cot + c2;
      const gj = g[i] + gia;
      if (dong[j] || gj >= g[j]) continue;
      g[j] = gj;
      f[j] = gj + h(c2, r2);
      cha[j] = i;
      q.day(j);
    }
  }
  if (iD !== i0 && cha[iD] < 0) return null;
  const nut = [];
  for (let i = iD; i >= 0; i = cha[i]) {
    nut.push(luoi.tam(i % cot, (i - (i % cot)) / cot));
    if (i === i0) break;
  }
  nut.reverse();
  // làm thẳng: từ chỗ đang đứng nhảy tới nút xa nhất còn nhìn thấy
  const ra = [];
  let cur = { x: ax, y: ay };
  let i = 0;
  while (i < nut.length) {
    let j = nut.length - 1;
    while (j > i && !tamNhin(chanDiDuoc, cur.x, cur.y, nut[j].x, nut[j].y)) j--;
    ra.push(nut[j]);
    cur = nut[j];
    i = j + 1;
  }
  const truoc = ra.length > 1 ? ra[ra.length - 2] : { x: ax, y: ay };
  ra[ra.length - 1] = diemDich(truoc);
  if (ra.length === 1 && Math.hypot(ra[0].x - ax, ra[0].y - ay) < 0.5) return [];
  return ra;
}

// Một bước đi có trượt dọc tường: thử (dx,dy); rồi bước kèm làm tròn toạ độ kia về ô gần nhất (chân lệch lẻ sát mép
// ô, ví dụ y = 301,9996 cạnh hàng 302 trống, vẫn đi tiếp được); rồi chỉ dx, chỉ dy. null = kẹt hẳn.
export function buocTruot(chanDiDuoc, x, y, dx, dy) {
  if (chanDiDuoc(x + dx, y + dy)) return [x + dx, y + dy];
  if (Math.abs(dx) >= Math.abs(dy) && chanDiDuoc(x + dx, Math.round(y))) return [x + dx, Math.round(y)];
  if (Math.abs(dy) > Math.abs(dx) && chanDiDuoc(Math.round(x), y + dy)) return [Math.round(x), y + dy];
  if (dx && chanDiDuoc(x + dx, y)) return [x + dx, y];
  if (dy && chanDiDuoc(x, y + dy)) return [x, y + dy];
  return null;
}

export const huongTheo = (dx, dy) => (Math.abs(dx) > Math.abs(dy) ? (dx < 0 ? 'trai' : 'phai') : dy < 0 ? 'len' : 'xuong');
export const VEC_HUONG = { xuong: [0, 1], len: [0, -1], trai: [-1, 0], phai: [1, 0] };

// ---- quăng phao ----
// nuoc: { cau(x, y) -> bool (ô nước câu được), ganNhat(x, y) -> {x, y} | null }

// Phía trước (vec đơn vị) có nước câu được trong tầm quăng không.
export function coNuocPhiaTruoc(nuoc, chan, vx, vy) {
  const [px, py] = [-vy, vx];
  const l = Math.round(QUANG_GAN / 4);
  for (let d = Math.round(QUANG_GAN / 4); d <= QUANG_XA; d += 2) {
    for (const k of [0, -l, l]) if (nuoc.cau(chan.x + vx * d + px * k, chan.y + vy * d + py * k)) return true;
  }
  return false;
}

// Điểm rơi phao: cách chân QUANG_GAN-QUANG_XA ô theo vec (đơn vị), lệch ngang nhẹ; không trúng nước câu được thì lùi
// dần về phía người, rồi tới điểm nước gần nhất trong tầm. `xa` cố định khoảng cách (bấm lên nước), null = ngẫu nhiên.
// `le`: phao cần nước rộng ±le.x ô ngang và le.y ô phía trên điểm rơi để cả hình phao nằm trên nước.
export function diemRoiPhao(nuoc, chan, vx, vy, rng, xa = null, le = { x: 4, y: 6 }) {
  const [px, py] = [-vy, vx];
  const d0 = xa == null ? QUANG_GAN + rng() * (QUANG_XA - QUANG_GAN) : kep(xa, QUANG_GAN, QUANG_XA);
  const lech = (rng() * 2 - 1) * (xa == null ? QUANG_GAN * 0.4 : le.x);
  const duRong = (x, y) => nuoc.cau(x, y) && nuoc.cau(x - le.x, y) && nuoc.cau(x + le.x, y) && nuoc.cau(x, y - le.y);
  for (const l of [lech, 0]) {
    for (let d = d0; d >= QUANG_GAN / 3; d -= 2) {
      const x = Math.round(chan.x + vx * d + px * l), y = Math.round(chan.y + vy * d + py * l);
      if (duRong(x, y)) return { x, y };
    }
  }
  for (let d = d0; d <= QUANG_XA * 1.1; d += 2) {
    const x = Math.round(chan.x + vx * d), y = Math.round(chan.y + vy * d);
    if (nuoc.cau(x, y)) return { x, y };
  }
  const g = nuoc.ganNhat(chan.x + vx * d0, chan.y + vy * d0);
  if (g && Math.hypot(g.x - chan.x, g.y - chan.y) <= QUANG_XA * 1.1) return g;
  return null;
}

// Đường cong bậc 2 thành chuỗi ô liền (Bresenham giữa các điểm mẫu). Trả về mảng [x, y] nguyên, không trùng.
export function duongCongO(a, b, c) {
  const ra = [];
  const dai = Math.hypot(b.x - a.x, b.y - a.y) + Math.hypot(c.x - b.x, c.y - b.y);
  const n = Math.max(2, Math.ceil(dai / 3));
  let truoc = null;
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const u = 1 - t;
    const p = [Math.round(u * u * a.x + 2 * u * t * b.x + t * t * c.x), Math.round(u * u * a.y + 2 * u * t * b.y + t * t * c.y)];
    if (truoc) bresenham(truoc[0], truoc[1], p[0], p[1], ra);
    else ra.push(p);
    truoc = p;
  }
  return ra;
}

function bresenham(x0, y0, x1, y1, ra) {
  const dx = Math.abs(x1 - x0), dy = -Math.abs(y1 - y0);
  const sx = x0 < x1 ? 1 : -1, sy = y0 < y1 ? 1 : -1;
  let e = dx + dy;
  for (;;) {
    if (x0 === x1 && y0 === y1) return;
    const e2 = 2 * e;
    if (e2 >= dy) { e += dy; x0 += sx; }
    if (e2 <= dx) { e += dx; y0 += sy; }
    ra.push([x0, y0]);
  }
}

export function taoNgauNhien(hat) {
  let a = hat >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
