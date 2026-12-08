// Bản thử nhân vật mềm (?mem=1): rig ghép mảnh cũ (trước pixel B) rút còn 3 hướng vẽ (xuong, trai, len; phải lật trái, hướng chéo
// vẽ bằng hướng ngang), dựng bởi nhan-vat/cong-cu/dung_mem.py ra nhan-vat/anh/mem/ (rig-mem.json + atlas). Cùng API với NhanVat
// của rig-nhan-vat.js nên canh.js thay được cho mọi người (người chơi, NPC, người câu giả).
// Mỗi tay, chân một mảnh, xoay quanh khớp tròn ở vai, hông (đĩa chồng lấn nằm dưới mép thân, dựng sẵn trong mảnh); góc xoay giới
// hạn GOC_TAY, GOC_CHAN. Đồ là lớp gắn vào xương (như rig cũ): áo, quần lên thân và tay; dép lên chân; tóc, nón, mặt lên đầu;
// `anNen`: món thay hẳn ảnh nền của xương (bộ Luffy đã có da); `tocHien`: vùng tóc còn hiện khi đội nón.
// Mảnh lọc tuyến tính có mipmap; toạ độ: gốc tại neo chân, đơn vị px thế giới cũ (1672 px một màn), y hướng xuống.
import { Assets, Container, Graphics, Point, Rectangle, Sprite, Texture } from './vendor/pixi-8.21.0.min.js';
import { DAI_CAN, DUOI_CAN, layBanVeCan, layContextCan } from './can-cau.js';
import { huongVe, laPhai } from './hinh-hoc.js';
import { THOI_QUANG } from './rig-nhan-vat.js';

const O_DO = ['toc', 'ao', 'quan', 'dep', 'non'];
const THU_TU_LOP = ['quan', 'ao', 'dep', 'mat', 'toc', 'non']; // thứ tự vẽ các lớp trên cùng một xương
const DO = Math.PI / 180;
const NHIP_DI = (220 / (135 / 1.7)) * 0.75; // chu kỳ bước mỗi giây, như rig pixel
const GOC_TAY = 60; // độ: tay xoay tối đa (giơ cá được GOC_GIO)
const GOC_GIO = 80;
const GOC_CHAN = 26;

// 4 hướng vẽ: chéo xuống, chéo lên vẽ bằng hướng ngang
export const huongVeMem = (h) => (h === 'xuong' || h === 'len' ? h : 'trai');

// Góc tay cầm cần và góc cần (độ, trong khung của hướng vẽ; 0 = sang phải, 90 = xuống). Tay chỉ nhích ít, cần đi phần lớn cú quăng.
const TU_THE_CAN = {
  xuong: { tay: { nghi: -18, vung: -55, tha: -34 }, can: { nghi: 62, vung: -78, tha: 74 }, keo: -10 },
  trai: { tay: { nghi: 38, vung: -50, tha: 58 }, can: { nghi: -148, vung: -48, tha: -168 }, keo: 12 },
  len: { tay: { nghi: -6, vung: -22, tha: -10 }, can: { nghi: -76, vung: -32, tha: -86 }, keo: 8 },
};

// rig-mem.json + atlas; rig.anh(khoá) là texture của một mảnh; rig.anhNguon(khoá) trả { img, x, y, w, h } cho Canvas2D (GUI).
export async function taiRigMem(url) {
  const rig = await (await fetch(url, { cache: 'no-cache' })).json();
  const goc = new URL('.', new URL(url, location.href));
  const urls = rig.atlas.map((a) => new URL(a, goc).href);
  const nguon = await Assets.load(urls);
  const trang = urls.map((u) => nguon[u].source);
  for (const s of trang) {
    s.scaleMode = 'linear';
    s.autoGenerateMipmaps = true;
  }
  const tex = new Map();
  rig.anh = (k) => {
    let t = tex.get(k);
    if (!t) {
      const [i, x, y, w, h] = rig.khung[k];
      t = new Texture({ source: trang[i], frame: new Rectangle(x, y, w, h) });
      tex.set(k, t);
    }
    return t;
  };
  rig.nguon = trang;
  return rig;
}

// Vẽ nhân vật mềm (khung đứng) ra Canvas2D siêu nét cho GUI (thẻ người chơi, Tủ đồ, chân dung NPC, thẻ share).
// Trả { cv, ax, ay, lat, pxO }: đơn vị px canvas = `pxO` mỗi ô map (mặc định 4 px/ô -> người cao ~228 px, sắc nét ở DPR 3).
const O_RIG = 1672 / 960; // đơn vị rig mỗi ô map (~1.7417)
export function anhMem(rig, tp, huong = 'xuong', mat = 'binh-thuong', pxO = 4) {
  const hg = huongVeMem(huongVe(huong));
  const h = rig.huong[hg];
  const tl = rig.tiLeAnh;
  const sc = pxO / O_RIG; // px canvas mỗi đơn vị rig
  const W = Math.round(120 * pxO);
  const H = Math.round(118 * pxO);
  const ax = Math.round(W / 2);
  const ay = Math.round(H - 12 * pxO);
  const cv = document.createElement('canvas');
  cv.width = W;
  cv.height = H;
  const g = cv.getContext('2d');
  g.imageSmoothingEnabled = true;
  g.imageSmoothingQuality = 'high';
  const md = rig.macDinh.nam;
  const mon = {};
  for (const o of O_DO) {
    const id = tp?.[o];
    mon[o] = (id && h.do[o]?.[id]) || (o === 'non' ? null : h.do[o]?.[md[o]]);
  }
  const che = new Map();
  const anNen = new Set();
  for (const o of O_DO) for (const c of mon[o]?.che || []) che.set(c, tp?.[o]);
  for (const o of O_DO) if (!che.has(o)) for (const ten of mon[o]?.anNen || []) anNen.add(ten);

  const veManh = (p, clipPoly = null, dx = 0, dy = 0) => {
    const k = rig.khung[p.anh];
    if (!k) return;
    const src = rig.nguon[k[0]]?.resource;
    if (!src) return;
    g.save();
    if (clipPoly) {
      g.beginPath();
      clipPoly.forEach(([px, py], idx) => (idx ? g.lineTo(ax + (px + dx) * sc, ay + (py + dy) * sc) : g.moveTo(ax + (px + dx) * sc, ay + (py + dy) * sc)));
      g.closePath();
      g.clip();
    }
    g.drawImage(src, k[1], k[2], k[3], k[4], ax + (p.x + dx) * sc, ay + (p.y + dy) * sc, k[3] * tl * sc, k[4] * tl * sc);
    g.restore();
  };

  for (const ten of h.thuTu) {
    const p = h.xuong[ten];
    const ox = hg === 'trai' && ten === 'chanXa' ? -2.8 : 0;
    const oy = hg === 'trai' && ten === 'chanXa' ? -2.0 : 0;
    if (p.anh && !anNen.has(ten)) veManh(p, null, ox, oy);
    for (const o of THU_TU_LOP) {
      if (o === 'mat') {
        if (ten === 'dau' && !che.has('mat') && h.mat) {
          const m = h.mat[mat] || h.mat['binh-thuong'];
          if (m) veManh(m);
        }
        continue;
      }
      if (che.has(o) || !mon[o] || !mon[o][ten]) continue;
      const clip = o === 'toc' && mon.non?.tocHien && !che.has('toc') ? mon.non.tocHien : null;
      veManh(mon[o][ten], clip, ox, oy);
    }
  }
  return { cv, ax, ay, lat: laPhai(huong), pxO };
}

const manhCua = (mon) => Object.entries(mon).filter(([, p]) => p && p.anh);
const em = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
const tron = (a, b, t) => a + (b - a) * t;
const kep = (v, m) => Math.max(-m, Math.min(m, v));
const DIEM_0 = new Point(0, 0);
const DIEM_X = new Point(1, 0);
const DIEM_Y = new Point(0, 1);
const DIEM_A = new Point();
const DIEM_B = new Point();

function tuTheRong() {
  return { than: { dx: 0, dy: 0, xoay: 0, sx: 1, sy: 1 }, dau: { dx: 0, dy: 0, xoay: 0 }, tayCam: 0, tayKia: 0, chan1: { xoay: 0, dy: 0 }, chan2: { xoay: 0, dy: 0 }, can: null, cong: 0 };
}

export class NhanVatMem extends Container {
  constructor(rig, trangPhuc) {
    super();
    this.rig = rig;
    const bong = new Graphics().ellipse(0, -1, 15, 4.5).fill({ color: 0x28341e, alpha: 0.28 });
    this.lat = new Container();
    this.addChild(bong, this.lat);
    this.bo = {};
    for (const hg of Object.keys(rig.huong)) this.bo[hg] = this.#dung(hg);
    this.huong = 'xuong';
    this.xe = null;
    this.trangPhuc = Object.fromEntries(O_DO.map((o) => [o, null]));
    this.matChon = null;
    this.matTuDong = 'binh-thuong';
    this.matDangHien = null;
    this.trangThai = 'dung';
    this.tTrangThai = 0;
    this.tDi = 0;
    this.tChop = 2.5;
    this.dangKeo = false;
    this.cangDay = null;
    this.kieuCan = 'can-tre';
    this.lopMin = null;
    this.ngonMin = null;
    this.canMa = null;
    this.canThongSo = null;
    this.datTrangPhuc(trangPhuc || rig.macDinh.nam);
    this.#hienHuong();
  }

  #dung(hg) {
    const h = this.rig.huong[hg];
    const anh = this.rig.anh;
    const goc = new Container();
    const hong = { x: h.xuong.than.khop[0], y: h.xuong.than.khop[1] };
    const nhom = new Container();
    nhom.pivot.set(hong.x, hong.y);
    nhom.position.set(hong.x, hong.y);
    const oTren = { dau: new Set(['mat']) };
    for (const o of O_DO) for (const mon of Object.values(h.do[o])) for (const [ten] of manhCua(mon)) (oTren[ten] ||= new Set()).add(o);
    const xuong = {};
    const tao = (ten, p = h.xuong[ten]) => {
      const b = new Container();
      b.position.set(p.khop[0], p.khop[1]);
      b.khopGoc = { x: p.khop[0], y: p.khop[1] };
      if (p.anh) {
        b.nen = new Sprite(anh(p.anh));
        b.nen.scale.set(this.rig.tiLeAnh);
        b.nen.position.set(p.x - p.khop[0], p.y - p.khop[1]);
        b.addChild(b.nen);
      }
      b.lop = {};
      for (const o of THU_TU_LOP) {
        if (!oTren[ten]?.has(o)) continue;
        const s = new Sprite();
        s.scale.set(this.rig.tiLeAnh);
        s.visible = false;
        b.addChild(s);
        b.lop[o] = s;
      }
      xuong[ten] = b;
      return b;
    };
    for (const ten of h.thuTu) if (ten.startsWith('chan')) goc.addChild(tao(ten));
    goc.addChild(nhom);
    for (const ten of h.thuTu) if (!ten.startsWith('chan')) nhom.addChild(tao(ten));
    const catToc = new Graphics();
    catToc.visible = false;
    xuong.dau.addChild(catToc);
    const tay = xuong[h.tayCam];
    const diemTay = new Container();
    diemTay.position.set(h.banTay[0] - tay.khopGoc.x, h.banTay[1] - tay.khopGoc.y);
    tay.addChild(diemTay);
    const can = new Graphics();
    diemTay.addChild(can);
    const nghieng = hg === 'trai';
    const ten = nghieng
      ? { tayCam: h.tayCam, tayKia: 'tayXa', chan1: 'chanGan', chan2: 'chanXa' }
      : { tayCam: h.tayCam, tayKia: h.tayCam === 'tayB' ? 'tayA' : 'tayB', chan1: 'chanA', chan2: 'chanB' };
    return { h, goc, nhom, hong, xuong, kd: xuong.dau.khopGoc, catToc, can, ten, diemTay, che: new Map() };
  }

  get #b() {
    return this.bo[huongVeMem(huongVe(this.huong))];
  }

  #hienHuong() {
    this.lat.removeChildren();
    this.lat.addChild(this.#b.goc);
    this.lat.scale.x = laPhai(this.huong) ? -1 : 1;
    this.matDangHien = null;
    this.#doiMat();
  }

  datHuong(huong) {
    if (huong === this.huong) return;
    this.huong = huong;
    this.#hienHuong();
  }

  // Bản thử: cưỡi xe chỉ hiện xe (xe-ve.js), người đứng ở điểm ngồi; không có tư thế ngồi mềm.
  datXe(xe) {
    if (xe === this.xe) return;
    if (this.xe) this.removeChild(this.xe.sau, this.xe.truoc);
    this.xe = xe;
    this.lat.visible = !xe?.anNguoi;
    this.lat.position.set(0, 0);
    if (xe) {
      this.addChildAt(xe.sau, this.getChildIndex(this.lat));
      this.addChildAt(xe.truoc, this.getChildIndex(this.lat) + 1);
      xe.datHuong(this.huong);
    }
  }

  datMat(kieu) {
    this.matChon = kieu;
    this.#doiMat();
  }

  // Món không có bản mềm (bản lưu, đồ pixel mới) thì vẽ món mặc định của ô; nón không có thì không đội. Khoá `mat` bỏ qua.
  datTrangPhuc(tp) {
    for (const o of O_DO) if (o in tp) this.trangPhuc[o] = tp[o] || null;
    this.#veDo();
  }

  datDo(o, id) {
    this.datTrangPhuc({ [o]: id });
  }

  get oBiChe() {
    return this.#b.che;
  }

  #veDo() {
    const md = this.rig.macDinh.nam;
    for (const b of Object.values(this.bo)) {
      const mon = {};
      for (const o of O_DO) {
        const id = this.trangPhuc[o];
        mon[o] = (id && b.h.do[o][id]) || (o === 'non' ? null : b.h.do[o][md[o]]);
      }
      b.mon = mon;
      const anNen = new Set();
      b.che.clear();
      for (const o of O_DO) {
        for (const c of mon[o]?.che || []) b.che.set(c, this.trangPhuc[o]);
      }
      for (const o of O_DO) {
        if (b.che.has(o)) continue;
        for (const ten of mon[o]?.anNen || []) anNen.add(ten);
      }
      for (const [ten, x] of Object.entries(b.xuong)) {
        if (x.nen) x.nen.visible = !anNen.has(ten);
        for (const o of O_DO) {
          const s = x.lop[o];
          if (!s) continue;
          const p = !b.che.has(o) && mon[o] && mon[o][ten];
          s.visible = !!p;
          if (p) {
            s.texture = this.rig.anh(p.anh);
            s.position.set(p.x - x.khopGoc.x, p.y - x.khopGoc.y);
          }
        }
      }
      const toc = b.xuong.dau.lop.toc;
      if (toc && mon.non?.tocHien && toc.visible) {
        b.catToc.clear().poly(mon.non.tocHien.flatMap(([x, y]) => [x - b.kd.x, y - b.kd.y])).fill({ color: 0xffffff });
        b.catToc.visible = true;
        toc.mask = b.catToc;
      } else if (toc) {
        toc.mask = null;
        b.catToc.visible = false;
      }
    }
    this.matDangHien = null;
    this.#doiMat();
  }

  #doiMat(tam) {
    const b = this.#b;
    const k = tam || this.matChon || this.matTuDong;
    if (k === this.matDangHien) return;
    this.matDangHien = k;
    const s = b.xuong.dau.lop.mat;
    if (!s) return;
    const m = b.h.mat[k] || b.h.mat['binh-thuong'];
    s.visible = !!m && !b.che.has('mat');
    if (m) {
      s.texture = this.rig.anh(m.anh);
      s.position.set(m.x - b.kd.x, m.y - b.kd.y);
    }
  }

  batDau(trangThai) {
    if (trangThai === this.trangThai) return;
    this.trangThai = trangThai;
    this.tTrangThai = 0;
    this.matTuDong = { cho: 'tap-trung', can: 'ngac-nhien', keo: 'keo', gioCa: 'vui' }[trangThai] || 'binh-thuong';
    this.#doiMat();
  }

  ngonCan(trong) {
    const can = this.#b.can;
    if (!can.visible || !can.ngon) return null;
    return trong.toLocal(can.toGlobal(can.ngon));
  }

  dinhDau(trong) {
    if (this.xe?.anNguoi) return trong.toLocal(this.toGlobal(this.xe.dinh));
    const b = this.#b;
    const non = b.mon.non;
    const toc = !b.che.has('toc') && b.mon.toc;
    const y = Math.min(b.h.dinhDau[1], non?.dinh ?? Infinity, toc?.dinh ?? Infinity);
    return trong.toLocal(b.xuong.dau.toGlobal({ x: b.h.dinhDau[0] - b.kd.x, y: y - b.kd.y }));
  }

  capNhat(dt, keoVe) {
    this.tTrangThai += dt;
    const t = this.tTrangThai;
    const hg = huongVeMem(huongVe(this.huong));
    const tt = tuTheRong();
    const tho = Math.sin((performance.now() / 1000) * Math.PI * 0.9);
    const tc = TU_THE_CAN[hg];
    const b = this.#b;
    // tay cầm cần ở bên trái ảnh: động tác giang tay hai bên đổi dấu
    const giang = b.ten.tayCam === 'tayA' ? -1 : 1;
    if (this.trangThai === 'di' && !this.xe) {
      this.tDi += dt;
      const ph = this.tDi * Math.PI * 2 * NHIP_DI;
      const s = Math.sin(ph);
      const nhun = Math.abs(Math.cos(ph));
      tt.than.dy = -1.4 * nhun;
      tt.than.sy = 1 + 0.018 * (nhun - 0.5);
      tt.than.sx = 1 - 0.012 * (nhun - 0.5);
      tt.dau.dy = -0.35 * nhun;
      tt.dau.xoay = (hg === 'trai' ? 1.5 : 2.2) * s;
      if (hg === 'trai') {
        tt.chan1.xoay = 22 * s;
        tt.chan2.xoay = -22 * s;
        tt.tayCam = -20 * s;
        tt.tayKia = 20 * s;
      } else {
        tt.than.dx = 0.5 * s;
        tt.chan1.dy = -2.4 * Math.max(0, s);
        tt.chan2.dy = -2.4 * Math.max(0, -s);
        tt.chan1.xoay = -3.2 * Math.max(0, s);
        tt.chan2.xoay = 3.2 * Math.max(0, -s);
        tt.tayCam = 8 * s;
        tt.tayKia = 8 * s;
      }
    } else {
      this.tDi = 0;
      tt.than.dy = 0.55 * tho;
      tt.than.sy = 1 + 0.011 * tho;
      tt.than.sx = 1 - 0.007 * tho;
      tt.dau.dy = 0.3 * tho;
      tt.tayCam = 1.4 * tho;
      tt.tayKia = -1.4 * tho;
    }
    let gocTay = GOC_TAY;
    if (this.xe) {
      // tư thế ngồi xe: tay ôm gọn vào tay lái, chân gập tự nhiên theo xe
      if (hg === 'trai') {
        tt.tayCam = 48;
        tt.tayKia = 38;
        tt.chan1.xoay = 26;
        tt.chan2.xoay = 18;
      } else {
        tt.tayCam = 20 * giang;
        tt.tayKia = -20 * giang;
        tt.chan1.dy = -5;
        tt.chan2.dy = -5;
        tt.chan1.xoay = -6;
        tt.chan2.xoay = 6;
      }
    } else if (this.trangThai === 'quang' || this.trangThai === 'nap') {
      const { vung, tha, ve } = THOI_QUANG;
      const tq = this.trangThai === 'nap' ? Math.min(t, vung) : t;
      const a = em(tq / vung), c = em((tq - vung) / tha), d = em((tq - vung - tha) / ve);
      const doan = (x, y, z) => (tq < vung ? tron(x, y, a) : tq < vung + tha ? tron(y, z, c) : tron(z, x, d));
      const run = this.trangThai === 'nap' && t > vung ? Math.sin(t * 34) * 1.2 : 0;
      tt.tayCam = doan(tc.tay.nghi, tc.tay.vung, tc.tay.tha) + run;
      tt.can = doan(tc.can.nghi, tc.can.vung, tc.can.tha) + run;
      if (hg === 'trai') tt.than.xoay = tq < vung ? 4 * a : 4 - 9 * c + 5 * d;
    } else if (this.trangThai === 'cho' || this.trangThai === 'can') {
      tt.tayCam = tc.tay.nghi + 1.2 * tho;
      tt.can = tc.can.nghi + 1.5 * tho;
      if (this.trangThai === 'can') {
        const giat = Math.sin(t * 38) * 2.5;
        tt.tayCam += giat;
        tt.can += giat;
        tt.dau.dy -= 1.4;
        tt.than.sy = 1.03;
        tt.than.sx = 0.98;
      }
    } else if (this.trangThai === 'keo') {
      // cangDay (cau-ca.js): cần cong, tay run và đổi nét mặt gắng sức theo lực căng
      const cang = this.cangDay ?? (this.dangKeo ? 0.7 : 0.15);
      this.matTuDong = this.dangKeo || cang > 0.45 ? 'keo' : 'tap-trung';
      const run = 1 + 2.2 * Math.max(0, cang - 0.7);
      const giat = this.dangKeo ? Math.sin(t * 30) * 3.5 * run : Math.sin(t * 8) * 1.5 * run;
      tt.tayCam = tc.tay.nghi - (this.dangKeo ? 10 : 4) + giat;
      tt.can = tc.can.nghi + tc.keo + giat;
      tt.cong = Math.min(1.2, 0.3 + cang);
      if (hg === 'trai') tt.than.xoay = this.dangKeo ? 6 : 3;
      tt.dau.xoay = this.dangKeo ? (hg === 'trai' ? 3 : Math.sin(t * 24) * 2.5) : 0;
    } else if (this.trangThai === 'gioCa') {
      gocTay = GOC_GIO;
      const nhay = t < 0.5 ? Math.abs(Math.sin(t * Math.PI * 2)) : 0;
      tt.than.dy += -3.6 * nhay;
      tt.than.sy = 1 + 0.04 * nhay;
      tt.than.sx = 1 - 0.025 * nhay;
      if (hg === 'trai') {
        tt.tayCam = 72;
        tt.tayKia = 62;
      } else {
        tt.tayCam = -GOC_GIO * giang;
        tt.tayKia = GOC_GIO * giang;
      }
    }
    if (this.giatDien > 0) {
      this.giatDien = Math.max(0, this.giatDien - dt);
      const g = (performance.now() / 1000) * 70;
      tt.than.dx += 2.2 * Math.sin(g);
      tt.than.dy -= 1.6 * Math.abs(Math.sin(g * 0.71));
      tt.tayCam += 18 * Math.sin(g * 1.1);
      tt.tayKia -= 18 * Math.sin(g * 0.8 + 2);
    }
    tt.tayCam = kep(tt.tayCam, gocTay);
    tt.tayKia = kep(tt.tayKia, gocTay);
    tt.chan1.xoay = kep(tt.chan1.xoay, GOC_CHAN);
    tt.chan2.xoay = kep(tt.chan2.xoay, GOC_CHAN);
    this.tChop -= dt;
    let tam = null;
    if (this.tChop < 0) {
      tam = 'chop-mat';
      if (this.tChop < -0.12) this.tChop = 2.2 + Math.random() * 2.8;
    }
    if (this.matChon || this.matTuDong !== 'binh-thuong') tam = null;
    if (this.giatDien > 0) tam = 'ngac-nhien';
    this.#doiMat(tam);
    this.#apDung(tt, hg, keoVe);
    if (this.xe && !this.xe.anNguoi) this.lat.position.set(this.xe.ngoi.x, this.xe.ngoi.y - b.hong.y + (hg === 'trai' ? 3 : 6));
  }

  #apDung(tt, hg, keoVe) {
    const b = this.#b;
    const x = b.xuong;
    b.nhom.position.set(b.hong.x + tt.than.dx, b.hong.y + tt.than.dy);
    b.nhom.rotation = tt.than.xoay * DO;
    b.nhom.scale.set(tt.than.sx ?? 1, tt.than.sy ?? 1);
    x.dau.position.set(x.dau.khopGoc.x + tt.dau.dx, x.dau.khopGoc.y + tt.dau.dy);
    x.dau.rotation = tt.dau.xoay * DO;
    x[b.ten.tayCam].rotation = tt.tayCam * DO;
    x[b.ten.tayKia].rotation = tt.tayKia * DO;
    const c1 = x[b.ten.chan1];
    const c2 = x[b.ten.chan2];
    c1.rotation = tt.chan1.xoay * DO;
    c1.y = c1.khopGoc.y + tt.chan1.dy;
    c2.rotation = tt.chan2.xoay * DO;
    c2.y = c2.khopGoc.y + tt.chan2.dy + (hg === 'trai' && this.trangThai !== 'di' ? -2.0 : 0);
    if (hg === 'trai') c2.x = c2.khopGoc.x - (this.trangThai === 'di' ? 0.6 : 2.8);
    const can = b.can;
    can.visible = tt.can !== null;
    if (can.visible) {
      can.rotation = tt.can * DO - x[b.ten.tayCam].rotation - b.nhom.rotation;
      this.#veCan(can, tt.cong, keoVe);
    }
  }

  #veCan(g, cong, keoVe) {
    let chieu = 1;
    if (keoVe && cong > 0) chieu = g.toLocal(keoVe).y >= 0 ? 1 : -1;
    g.ngon = { x: -DUOI_CAN + DAI_CAN, y: cong * 13 * chieu };
    this.canThongSo = { cong, chieu };
    if (this.lopMin) {
      if (!g.trong) {
        g.clear();
        g.trong = true;
      }
      return;
    }
    g.trong = false;
    const mat = g.toGlobal({ x: 0, y: 1 }).y >= g.toGlobal({ x: 0, y: 0 }).y ? 1 : -1;
    const ctx = layContextCan(this.kieuCan, cong, chieu, mat, 1);
    if (g.context !== ctx) g.context = ctx;
  }

  tinhCanMin(trong) {
    const can = this.#b.can;
    if (!this.visible || this.destroyed || !can.visible || !can.ngon || !this.canThongSo || !this.lat.visible) {
      this.ngonMin = null;
      this.canMa = null;
      return false;
    }
    const p0 = trong.toLocal(can.toGlobal(DIEM_0, DIEM_A), undefined, DIEM_B);
    const tx = p0.x;
    const ty = p0.y;
    const px = trong.toLocal(can.toGlobal(DIEM_X, DIEM_A), undefined, DIEM_B);
    const a = px.x - tx;
    const b = px.y - ty;
    const py = trong.toLocal(can.toGlobal(DIEM_Y, DIEM_A), undefined, DIEM_B);
    const c = py.x - tx;
    const d = py.y - ty;
    this.canMa = [a, b, c, d, tx, ty];
    this.ngonMin = { x: a * can.ngon.x + c * can.ngon.y + tx, y: b * can.ngon.x + d * can.ngon.y + ty };
    return true;
  }

  veCanMin(MIN) {
    if (!this.canMa) return;
    const [a, b, c, d, tx, ty] = this.canMa;
    const { cong, chieu } = this.canThongSo;
    const hinh = layBanVeCan(this.kieuCan, cong, chieu, d >= 0 ? 1 : -1, MIN.netVe);
    const k = MIN.k;
    MIN.g.setTransform(k * a, k * b, k * c, k * d, MIN.ox + k * tx, MIN.oy + k * ty);
    hinh.ve(MIN.g);
  }

  // Vòng nắm tay cầm cần (toạ độ tinhCanMin, bán kính 4,5 đơn vị rig): canh.js xoá cần trong vòng này bằng hình người.
  vongTay() {
    if (!this.canMa) return null;
    const [a, b, , , tx, ty] = this.canMa;
    return { x: tx, y: ty, r: 4.5 * Math.hypot(a, b) };
  }

  // Xoá khỏi lớp mịn phần bị người này che: vẽ destination-out mọi sprite đang hiện (bỏ tóc đang bị mặt nạ nón).
  xoaMin(MIN, trong, vong = null) {
    if (!this.visible || this.destroyed || !this.lat.visible) return;
    const g = MIN.g;
    const k = MIN.k;
    g.save();
    if (vong) {
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.beginPath();
      g.arc(MIN.ox + k * vong.x, MIN.oy + k * vong.y, k * vong.r, 0, Math.PI * 2);
      g.clip();
    }
    g.globalCompositeOperation = 'destination-out';
    g.imageSmoothingEnabled = true;
    const ve = (sp) => {
      const tex = sp.texture;
      const src = tex?.source?.resource;
      if (!src || !src.width || sp.mask) return;
      let a = 1, b = 0, c = 0, d = 1, tx = 0, ty = 0, al = 1;
      for (let n = sp; n && n !== trong; n = n.parent) {
        if (!n.visible) return;
        n.updateLocalTransform();
        const L = n.localTransform;
        const a2 = L.a * a + L.c * b, b2 = L.b * a + L.d * b, c2 = L.a * c + L.c * d, d2 = L.b * c + L.d * d;
        const tx2 = L.a * tx + L.c * ty + L.tx, ty2 = L.b * tx + L.d * ty + L.ty;
        a = a2; b = b2; c = c2; d = d2; tx = tx2; ty = ty2;
        al *= n.alpha;
      }
      const f = tex.frame;
      g.setTransform(k * a, k * b, k * c, k * d, MIN.ox + k * tx, MIN.oy + k * ty);
      g.globalAlpha = al;
      g.drawImage(src, f.x, f.y, f.width, f.height, 0, 0, f.width, f.height);
    };
    const duyet = (n) => {
      if (!n.visible) return;
      if (n instanceof Sprite) ve(n);
      for (const c of n.children) duyet(c);
    };
    duyet(this.lat);
    g.restore();
  }
}
