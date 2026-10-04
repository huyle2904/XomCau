// Hàm thuần của cảnh map trong game Xóm Câu (không đụng DOM, Pixi): đa giác, va chạm, lưới A*, camera, điểm rơi phao,
// khoảng cách tới nước, số ngẫu nhiên có hạt. Thử được bằng bun.

export const O_LUOI = 16; // cỡ ô lưới tìm đường
export const KHUNG_GOC = { rong: 1672, cao: 941 }; // góc nhìn 100% thấy ít nhất cỡ này của thế giới
export const kep = (v, a, b) => Math.max(a, Math.min(b, v));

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

// Vùng = đa giác `ngoai` trừ các đa giác `lo`.
export function trongVung(x, y, vung) {
  if (!trongDaGiac(x, y, vung.ngoai)) return false;
  for (const lo of vung.lo || []) if (trongDaGiac(x, y, lo)) return false;
  return true;
}

export const trongHop = (x, y, h) => x >= h[0] && x < h[2] && y >= h[1] && y < h[3]; // h = [x0, y0, x1, y1]
export const hopTuXYWH = (x, y, w, h) => [x, y, x + w, y + h];
export const giaoHop = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];

export function hopBaoDaGiac(poly) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const [x, y] of poly) {
    if (x < x0) x0 = x;
    if (x > x1) x1 = x;
    if (y < y0) y0 = y;
    if (y > y1) y1 = y;
  }
  return [x0, y0, x1 + 1e-6, y1 + 1e-6];
}

export function dienTichDaGiac(poly) {
  let s = 0;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) s += (poly[j][0] + poly[i][0]) * (poly[j][1] - poly[i][1]);
  return Math.abs(s) / 2;
}

// Bộ va chạm: diDuoc (hợp các vùng) trừ chan (đa giác hoặc hộp) trừ hộp chặn vật/NPC.
// `diem` kiểm một điểm; `chanDiDuoc` kiểm 5 điểm quanh chân (tâm, ±11 ngang, ±5 dọc).
export function taoVaCham({ diDuoc = [], chan = [], hop = [] }) {
  const vung = diDuoc.map((v) => ({ v, b: hopBaoDaGiac(v.ngoai) }));
  const cam = chan.map((c) => (c.hop ? { h: hopTuXYWH(...c.hop) } : { p: c.poly, b: hopBaoDaGiac(c.poly) }));
  const trongVungDiDuoc = (x, y) => vung.some((r) => trongHop(x, y, r.b) && trongVung(x, y, r.v));
  const diem = (x, y) => {
    if (!trongVungDiDuoc(x, y)) return false;
    for (const c of cam) if (c.h ? trongHop(x, y, c.h) : trongHop(x, y, c.b) && trongDaGiac(x, y, c.p)) return false;
    for (const h of hop) if (trongHop(x, y, h)) return false;
    return true;
  };
  const chanDiDuoc = (x, y) => diem(x, y) && diem(x - 11, y) && diem(x + 11, y) && diem(x, y - 5) && diem(x, y + 5);
  return { diem, chanDiDuoc, trongVungDiDuoc };
}

// Lưới thô: ô đi được khi chân đứng ở tâm ô đi được (nhớ kết quả).
export function taoLuoi(chanDiDuoc, rong, cao, o = O_LUOI) {
  const cot = Math.ceil(rong / o);
  const hang = Math.ceil(cao / o);
  const nho = new Uint8Array(cot * hang);
  const duoc = (c, r) => {
    if (c < 0 || r < 0 || c >= cot || r >= hang) return false;
    const i = r * cot + c;
    if (!nho[i]) nho[i] = chanDiDuoc(c * o + o / 2, r * o + o / 2) ? 1 : 2;
    return nho[i] === 1;
  };
  // ô đi được gần nhất theo vòng (Chebyshev), trong cùng vòng lấy ô sát điểm nhất
  const gan = (x, y, banMax = 24) => {
    const c0 = Math.floor(x / o);
    const r0 = Math.floor(y / o);
    for (let ban = 0; ban <= banMax; ban++) {
      let tot = null;
      let td = Infinity;
      for (let dr = -ban; dr <= ban; dr++) {
        for (let dc = -ban; dc <= ban; dc++) {
          if (Math.max(Math.abs(dc), Math.abs(dr)) !== ban || !duoc(c0 + dc, r0 + dr)) continue;
          const d = Math.hypot((c0 + dc) * o + o / 2 - x, (r0 + dr) * o + o / 2 - y);
          if (d < td) { td = d; tot = { c: c0 + dc, r: r0 + dr }; }
        }
      }
      if (tot) return tot;
    }
    return null;
  };
  const tam = (c, r) => ({ x: c * o + o / 2, y: r * o + o / 2 });
  return { o, cot, hang, duoc, gan, tam };
}

// Đi thẳng từ a tới b không chạm vật: lấy mẫu mỗi 4 px.
export function tamNhin(chanDiDuoc, ax, ay, bx, by) {
  const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) / 4));
  for (let i = 1; i <= n; i++) if (!chanDiDuoc(ax + ((bx - ax) * i) / n, ay + ((by - ay) * i) / n)) return false;
  return true;
}

// Đống nhị phân nhỏ cho A* (khoá lấy từ mảng f).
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

const CAN = Math.SQRT2;
const LANG_GIENG = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, CAN], [-1, 1, CAN], [1, -1, CAN], [-1, -1, CAN]];

// Đường đi: null = không tới được; [] = đã ở sẵn đó; ngược lại danh sách điểm {x, y} đã làm thẳng.
export function timDuongTho(luoi, chanDiDuoc, ax, ay, bx, by) {
  const { o, cot, hang, duoc } = luoi;
  const dich = luoi.gan(bx, by);
  if (!dich) return null;
  let bat = { c: Math.floor(ax / o), r: Math.floor(ay / o) };
  if (!duoc(bat.c, bat.r)) bat = luoi.gan(ax, ay);
  if (!bat) return null;
  // điểm cuối: đúng chỗ bấm nếu đi được, không thì tâm ô
  const tamDich = luoi.tam(dich.c, dich.r);
  const diemDich = (truoc) => (chanDiDuoc(bx, by) && tamNhin(chanDiDuoc, truoc.x, truoc.y, bx, by) ? { x: bx, y: by } : tamDich);

  const n = cot * hang;
  const g = new Float32Array(n).fill(Infinity);
  const f = new Float32Array(n);
  const cha = new Int32Array(n).fill(-1);
  const dong = new Uint8Array(n);
  const hDich = (c, r) => {
    const dx = Math.abs(c - dich.c), dy = Math.abs(r - dich.r);
    return Math.max(dx, dy) + (CAN - 1) * Math.min(dx, dy);
  };
  const i0 = bat.r * cot + bat.c;
  const iD = dich.r * cot + dich.c;
  g[i0] = 0;
  f[i0] = hDich(bat.c, bat.r);
  const hang_ = new Dong(f);
  hang_.day(i0);
  while (hang_.dai) {
    const i = hang_.lay();
    if (dong[i]) continue;
    dong[i] = 1;
    if (i === iD) break;
    const c = i % cot, r = (i - c) / cot;
    for (const [dc, dr, gia] of LANG_GIENG) {
      const c2 = c + dc, r2 = r + dr;
      if (!duoc(c2, r2)) continue;
      if (dc && dr && !(duoc(c + dc, r) && duoc(c, r + dr))) continue; // không cắt góc
      const j = r2 * cot + c2;
      const gj = g[i] + gia;
      if (dong[j] || gj >= g[j]) continue;
      g[j] = gj;
      f[j] = gj + hDich(c2, r2);
      cha[j] = i;
      hang_.day(j);
    }
  }
  if (iD !== i0 && cha[iD] < 0) return null;
  const nut = [];
  for (let i = iD; i >= 0; i = cha[i]) {
    nut.push(luoi.tam(i % cot, (i - (i % cot)) / cot));
    if (i === i0) break;
  }
  nut.reverse();
  return lamThang(chanDiDuoc, { x: ax, y: ay }, nut, diemDich);
}

// Làm thẳng: từ chỗ đang đứng nhảy tới nút xa nhất còn nhìn thấy; điểm cuối thay bằng đúng chỗ bấm nếu được.
export function lamThang(chanDiDuoc, tu, nut, diemDich) {
  const ra = [];
  let cur = tu;
  let i = 0;
  while (i < nut.length) {
    let j = nut.length - 1;
    while (j > i && !tamNhin(chanDiDuoc, cur.x, cur.y, nut[j].x, nut[j].y)) j--;
    ra.push(nut[j]);
    cur = nut[j];
    i = j + 1;
  }
  const truoc = ra.length > 1 ? ra[ra.length - 2] : tu;
  ra[ra.length - 1] = diemDich(truoc);
  // đã đứng sát điểm cuối thì không cần đi
  if (ra.length === 1 && Math.hypot(ra[0].x - tu.x, ra[0].y - tu.y) < 0.5) return [];
  return ra;
}

// Một bước đi có trượt dọc tường: thử (dx,dy), rồi chỉ dx, rồi chỉ dy. null = kẹt hẳn.
export function buocTruot(chanDiDuoc, x, y, dx, dy) {
  if (chanDiDuoc(x + dx, y + dy)) return [x + dx, y + dy];
  if (dx && chanDiDuoc(x + dx, y)) return [x + dx, y];
  if (dy && chanDiDuoc(x, y + dy)) return [x, y + dy];
  return null;
}

// ---- 8 hướng nhìn ----
// Hướng vẽ riêng: xuong, xuong-trai, trai, len-trai, len; ba hướng có 'phai' là lật ngang hướng 'trai' tương ứng.
export const HUONG_8 = ['xuong', 'xuong-trai', 'trai', 'len-trai', 'len', 'len-phai', 'phai', 'xuong-phai'];
const LA_BAN = ['phai', 'xuong-phai', 'xuong', 'xuong-trai', 'trai', 'len-trai', 'len', 'len-phai']; // theo góc atan2 (y xuống)
export const huongTheo8 = (dx, dy) => LA_BAN[(Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) + 8) % 8];
export const laTrai = (h) => h.includes('trai');
export const laPhai = (h) => h.includes('phai');
export const laLen = (h) => h.startsWith('len');
export const laHuong = (h) => HUONG_8.includes(h);
// hướng có ảnh vẽ (hướng phải lấy hướng trái rồi lật)
export const huongVe = (h) => h.replace('phai', 'trai');

// ---- camera ----
export const heSoCoSo = (rongKhung, caoKhung) => Math.max(rongKhung / KHUNG_GOC.rong, caoKhung / KHUNG_GOC.cao);
export const doPhong = (nguoiDung, rongKhung, caoKhung, rongMap, caoMap) =>
  Math.max(nguoiDung * heSoCoSo(rongKhung, caoKhung), rongKhung / rongMap, caoKhung / caoMap);
// Tâm camera kẹp trong map; bản đồ hẹp hơn khung thì giữ giữa.
export function kepCamera(x, y, zoom, rongKhung, caoKhung, rongMap, caoMap) {
  const nuaR = rongKhung / zoom / 2;
  const nuaC = caoKhung / zoom / 2;
  return {
    x: nuaR * 2 >= rongMap ? rongMap / 2 : kep(x, nuaR, rongMap - nuaR),
    y: nuaC * 2 >= caoMap ? caoMap / 2 : kep(y, nuaC, caoMap - nuaC),
  };
}

// Hệ số vẽ cảnh kiểu "sharp bilinear": số px của RenderTexture cho mỗi px thế giới. Lưới cảnh 2 px thế giới và lưới
// nhân vật 1,5 px thế giới chỉ cùng nguyên khi hệ số chẵn, nên lấy số chẵn nhỏ nhất không nhỏ hơn px thiết bị / px
// thế giới: mỗi pixel nghệ thuật là khối nguyên (4 và 3 px ở hệ số 2) rồi được co về màn bằng lọc tuyến tính (hệ số
// co trong (0,5; 1], mép mềm tối đa 1 px thiết bị).
export const heSoVe = (pxThietBiMoiPxTheGioi) => 2 * Math.max(1, Math.ceil(pxThietBiMoiPxTheGioi / 2 - 1e-9));

// ---- khoảng cách, tìm điểm gần ----
export function khoangCachDoan(px, py, ax, ay, bx, by) {
  const dx = bx - ax, dy = by - ay;
  const l2 = dx * dx + dy * dy;
  const t = l2 ? kep(((px - ax) * dx + (py - ay) * dy) / l2, 0, 1) : 0;
  return Math.hypot(px - (ax + dx * t), py - (ay + dy * t));
}
// khoảng cách từ điểm tới viền đa giác
export function khoangCachVien(x, y, poly) {
  let m = Infinity;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) m = Math.min(m, khoangCachDoan(x, y, poly[j][0], poly[j][1], poly[i][0], poly[i][1]));
  return m;
}
// Điểm gần (x, y) nhất thoả `dat(x, y)`: quét các vòng bán kính tăng dần `buoc` px tới `rMax`; trong một vòng lấy điểm
// có `uuTien` nhỏ nhất (mặc định: gần (x, y)). null nếu không có.
export function diemGanNhat(x, y, dat, rMax = 400, buoc = 8, uuTien = null) {
  if (dat(x, y)) return { x, y };
  for (let r = buoc; r <= rMax; r += buoc) {
    const n = Math.max(8, Math.ceil((2 * Math.PI * r) / buoc));
    let tot = null;
    let td = Infinity;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2;
      const px = x + Math.cos(a) * r, py = y + Math.sin(a) * r;
      if (!dat(px, py)) continue;
      const d = uuTien ? uuTien(px, py) : 0;
      if (d < td) { td = d; tot = { x: px, y: py }; }
    }
    if (tot) return tot;
  }
  return null;
}

// ---- quăng phao ----
const CHEO = Math.SQRT1_2;
export const HUONG_VEC = {
  xuong: [0, 1], len: [0, -1], trai: [-1, 0], phai: [1, 0],
  'xuong-trai': [-CHEO, CHEO], 'xuong-phai': [CHEO, CHEO], 'len-trai': [-CHEO, -CHEO], 'len-phai': [CHEO, -CHEO],
};
export const TAM_QUANG = [60, 170]; // phao rơi cách chân 60-170 px
// `laNuoc(x, y)`: id vùng nước (mặt nước không có lối đi đè lên) hoặc null.
// Hướng quăng: giữ hướng đang nhìn nếu phía trước có nước trong tầm quăng, không thì hướng khác có nước,
// không hướng nào có thì quay về phía điểm nước gần nhất.
export function huongRaNuoc(chan, huong, laNuoc) {
  const coNuoc = (h) => {
    const [hx, hy] = HUONG_VEC[h];
    for (let d = TAM_QUANG[0]; d <= TAM_QUANG[1]; d += 10) for (const l of [0, -24, 24]) if (laNuoc(chan.x + hx * d - hy * l, chan.y + hy * d + hx * l)) return true;
    return false;
  };
  if (coNuoc(huong)) return huong;
  const khac = HUONG_8.find((h) => h !== huong && coNuoc(h));
  if (khac) return khac;
  const p = diemGanNhat(chan.x, chan.y, (x, y) => !!laNuoc(x, y), 260, 10);
  return p ? huongTheo8(p.x - chan.x, p.y - chan.y) : huong;
}
// Điểm rơi: theo hướng quăng (hoặc về phía điểm bấm `ngam`), cách chân 60-170 px, lệch ngang ±30 khi không ngắm;
// điểm định rơi không phải nước thì rút ngắn dần, vẫn không được thì lùi về điểm nước gần điểm định rơi nhất.
// Trả về { x, y, nuoc } (nuoc = id vùng nước) hoặc null.
export function diemRoiPhao(chan, huong, laNuoc, rng, ngam = null) {
  let [hx, hy] = HUONG_VEC[huong];
  let lech = (rng() * 2 - 1) * 30;
  let xa = 110 + rng() * 60;
  if (ngam) {
    const d = Math.hypot(ngam.x - chan.x, ngam.y - chan.y);
    if (d > 1) {
      hx = (ngam.x - chan.x) / d;
      hy = (ngam.y - chan.y) / d;
      lech = 0;
      xa = kep(d, TAM_QUANG[0], TAM_QUANG[1]);
    }
  }
  const [px, py] = [-hy, hx];
  for (const l of [lech, 0]) {
    for (let d = xa; d >= TAM_QUANG[0] - 1e-9; d -= 10) {
      const x = chan.x + hx * d + px * l;
      const y = chan.y + hy * d + py * l;
      const id = laNuoc(x, y);
      if (id) return { x, y, nuoc: id };
    }
  }
  const muc = { x: chan.x + hx * xa + px * lech, y: chan.y + hy * xa + py * lech };
  const trongTam = (x, y) => {
    const d = Math.hypot(x - chan.x, y - chan.y);
    return d >= TAM_QUANG[0] * 0.66 && d <= TAM_QUANG[1] + 40 && !!laNuoc(x, y);
  };
  const p = diemGanNhat(muc.x, muc.y, trongTam, 200, 8, (x, y) => Math.hypot(x - muc.x, y - muc.y));
  return p ? { x: p.x, y: p.y, nuoc: laNuoc(p.x, p.y) } : null;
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
