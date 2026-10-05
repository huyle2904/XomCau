// Hàm thuần của cảnh lưới ô (map v2) trong game Xóm Câu (không đụng DOM, Pixi): đa giác, lưới ô (raster) đi được và
// nước, trường khoảng cách tới nước câu được, lưới A* thô, điểm rơi phao. Hằng số lưới và luật chơi ở đầu file.
// Mọi toạ độ tính bằng ô (1 ô = 1 pixel nghệ thuật của map).

import { kep } from './hinh-hoc.js';

// Hằng số lưới và luật chơi theo map/README.md (mục 1, 5), ô = khoảng 1,74 px thế giới cũ.
export const KHUNG_O = { w: 960, h: 540 }; // khung gốc: s = max(1, round(min(W / 960, H / 540)), ceil(max(W / rộng map, H / cao map)))
export const PX_O = 1672 / 960; // px thế giới cũ (nền 1672 px, toạ độ của rig nhân vật) mỗi ô: map 1672 px thế giới = 960 ô
export const TOC_DO_O = 126; // ô/giây (bằng 220 px/giây bản cũ)
export const TAM_CAU = 30; // chân cách mép nước không quá 30 ô là câu được (50 px cũ)
export const QUANG_GAN = 36; // phao rơi cách chân 36-96 ô
export const QUANG_XA = 96;
// hộp chân dùng để va chạm: ±6 ô ngang, ±3 ô dọc (bằng ±11, ±5 px bản cũ)
export const CHAN_X = 6;
export const CHAN_Y = 3;
export const O_LUOI = 6; // cỡ ô lưới tìm đường A*
// chân đứng được khi cả hộp (±CHAN_X ô ngang, ±CHAN_Y ô dọc) nằm trên ô đi được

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

// Trường khoảng cách Euclid đúng tới ô hạt gần nhất (Felzenszwalb, Huttenlocher: lượt dọc rồi đường bao dưới parabol theo
// hàng, O(W*H); map 1504x864 khoảng 50 ms thay vì gần 2 giây của quét 8SSEDT dùng hypot); hat[i] != 0 là hạt.
// Trả về { d: Float32Array, gan: Int32Array (chỉ số ô hạt gần nhất, -1 = không có) }.
export function truongKhoangCach(hat, W, H) {
  const n = W * H;
  const VO = 1e20;
  // lượt dọc (đi theo hàng cho khỏi nhảy bộ nhớ): hàng của hạt gần nhất cùng cột (hang) và bình phương khoảng cách dọc (f)
  const hang = new Int32Array(n);
  const f = new Float64Array(n);
  const tren = new Int32Array(W).fill(-1);
  for (let y = 0, i = 0; y < H; y++) {
    for (let x = 0; x < W; x++, i++) {
      if (hat[i]) tren[x] = y;
      hang[i] = tren[x];
    }
  }
  const duoi = tren.fill(-1);
  for (let y = H - 1, i = n - 1; y >= 0; y--) {
    for (let x = W - 1; x >= 0; x--, i--) {
      if (hat[i]) duoi[x] = y;
      const h = duoi[x], t = hang[i];
      if (h >= 0 && (t < 0 || h - y < y - t)) hang[i] = h;
      f[i] = hang[i] < 0 ? VO : (y - hang[i]) * (y - hang[i]);
    }
  }
  // lượt ngang: mỗi hàng lấy đường bao dưới của các parabol (x - q)^2 + f[q]
  const d = new Float32Array(n).fill(Infinity);
  const gan = new Int32Array(n).fill(-1);
  const v = new Int32Array(W);
  const z = new Float64Array(W + 1);
  for (let y = 0, r = 0; y < H; y++, r += W) {
    let k = -1;
    for (let q = 0; q < W; q++) {
      const fq = f[r + q];
      if (fq >= VO) continue;
      if (k < 0) {
        k = 0; v[0] = q; z[0] = -Infinity; z[1] = Infinity;
        continue;
      }
      let s;
      for (;;) {
        const p = v[k];
        s = (fq + q * q - (f[r + p] + p * p)) / (2 * (q - p));
        if (s > z[k]) break;
        k--;
      }
      k++;
      v[k] = q; z[k] = s; z[k + 1] = Infinity;
    }
    if (k < 0) continue;
    for (let x = 0, j = 0; x < W; x++) {
      while (z[j + 1] < x) j++;
      const q = v[j], dx = x - q;
      d[r + x] = Math.sqrt(dx * dx + f[r + q]);
      gan[r + x] = hang[r + q] * W + q;
    }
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
  return vaChamTu(diDuoc, co, W, H);
}

// Bộ va chạm dựng từ lưới đi được và lưới đã co sẵn (sao chép từ bản dựng trước của cùng map, không co lại).
// `chanThem([x0, y0, x1, y1])` chặn thêm một hộp (NPC, người đứng câu): ô trong hộp không đi được, và mọi chân có
// hộp ±CHAN_X, ±CHAN_Y giao hộp này cũng bị chặn. Sửa trực tiếp hai lưới truyền vào.
export function vaChamTu(diDuoc, co, W, H) {
  const tra = (R) => (x, y) => {
    const c = Math.floor(x), r = Math.floor(y);
    return c >= 0 && r >= 0 && c < W && r < H && R[r * W + c] === 1;
  };
  const to = (R, c0, r0, c1, r1) => {
    const a = Math.max(0, c0), b = Math.min(W, c1);
    for (let r = Math.max(0, r0); r < Math.min(H, r1); r++) if (b > a) R.fill(0, r * W + a, r * W + b);
  };
  const chanThem = ([x0, y0, x1, y1]) => {
    const a = Math.round(x0), b = Math.round(x1), c = Math.round(y0), d = Math.round(y1);
    to(diDuoc, a, c, b, d);
    to(co, a - CHAN_X, c - CHAN_Y, b + CHAN_X, d + CHAN_Y);
  };
  return { diem: tra(diDuoc), chanDiDuoc: tra(co), co, chanThem };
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
  // chưa có chỗ đủ rộng: thử thêm các điểm lệch ngang xa hơn trước khi chịu một ô nước hẹp (phao không đè lên bờ)
  for (const l of [-10, 10, -20, 20, -30, 30]) {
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
  // ganNhat trả tâm ô (x + 0,5): lấy đúng ô nước đó (làm tròn sẽ nhảy sang ô kề, có thể không phải nước)
  if (g && Math.hypot(g.x - chan.x, g.y - chan.y) <= QUANG_XA * 1.1) return { x: Math.floor(g.x), y: Math.floor(g.y) };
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
