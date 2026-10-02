// Nhân vật ghép mảnh (cut-out rig) dựng từ nhan-vat/anh/rig.json do nhan-vat/cong-cu/nhan_vat_manh.py xuất ra.
// Mỗi mảnh là một "xương" xoay quanh khớp của nó. Game chỉ có một thân: nam và nữ khác nhau ở kiểu tóc.
// Tóc, áo, quần, dép, nón, mặt là lớp gắn vào xương (tóc, nón, mặt vào đầu; áo, quần vào thân; dép vào
// chân; cần câu vào tay) nên tự chạy theo mọi động tác và món nào cũng mặc được cho cả nam lẫn nữ.
// Một món có thể phủ nhiều xương (áo dài có tay áo, ống quần; đồ liền có cả giày), có mảnh "thanSau" vẽ
// sau hai chân (tà sau áo dài), che ô khác (`che`: đồ liền che quần và dép, mũ trùm che tóc và mặt) và ẩn
// ảnh nền của xương (`anNen`: mũ trùm thay luôn cái đầu).
// Toạ độ: gốc tại neo chân, đơn vị px trên nền 1672px, y hướng xuống. Hướng phải = lật hướng trái.
// rig.json có trường "pixel" (px thế giới cho mỗi pixel nghệ thuật) thì ảnh mảnh ở cỡ nghệ thuật: sprite mảnh phóng
// đúng chừng đó lần, texture nearest. Không có trường thì mảnh đã ở cỡ thế giới (scale 1).
// `luoiO` (game, map lưới ô): mọi dịch chuyển (nhấp thở, nảy khi đi, nhấc chân) làm tròn về pixel nghệ thuật và đứng
// yên không lắc tay, cần bằng góc lẻ, để cảnh phóng nguyên lần không có hàng pixel nhảy; xoay chân tay lúc đi, quăng,
// kéo vẫn giữ.
import { Assets, Container, Graphics, Point, Sprite } from './vendor/pixi-8.21.0.min.js';
import { DAI_CAN, DUOI_CAN, layBanVeCan, layContextCan } from './can-cau.js';

// Tuỳ chọn: độ dài 1 px màn hình theo đơn vị rig, để nét viền cần câu (vẽ mịn bằng code, can-cau.js) dày khoảng 1 px. Mặc định 1.
export const TUY_CHON = { netVe: 1 };

// Tốc độ đi của mọi nhân vật (px thế giới mỗi giây), dùng chung cho game và các trang xem.
export const TOC_DO = 220;
// Nhịp bước tỉ lệ với tốc độ để chân không trượt: mỗi chu kỳ hai bước đi được DAI_CHU_KY px (đo ở bản 135 px/giây, 1,7 chu kỳ/giây).
const DAI_CHU_KY = 135 / 1.7;
const NHIP_DI = TOC_DO / DAI_CHU_KY; // chu kỳ mỗi giây

const DO = Math.PI / 180;
const HUONG_GOC = { xuong: 'xuong', len: 'len', trai: 'trai', phai: 'trai' };
export const O_DO = ['toc', 'ao', 'quan', 'dep', 'non']; // các ô trang phục
const THU_TU_LOP = ['quan', 'ao', 'dep', 'mat', 'toc', 'non']; // thứ tự vẽ các lớp trên cùng một xương

// Góc tay cầm cần và góc cần (độ, trong khung của hướng gốc; 0 = sang phải, 90 = xuống).
// nghi: cầm chờ; vung: vung ra sau lúc quăng; tha: điểm cuối cú quăng.
const TU_THE_CAN = {
  xuong: { tay: { nghi: -18, vung: -150, tha: -34 }, can: { nghi: 62, vung: -78, tha: 74 } },
  trai: { tay: { nghi: 38, vung: -140, tha: 62 }, can: { nghi: -148, vung: -48, tha: -168 } },
  len: { tay: { nghi: -14, vung: -32, tha: -22 }, can: { nghi: -76, vung: 58, tha: -86 } },
};
const THOI_QUANG = { vung: 0.3, tha: 0.14, ve: 0.3 }; // giây từng đoạn cú quăng

export const MOC_THA_PHAO = THOI_QUANG.vung + THOI_QUANG.tha * 0.7; // lúc phao rời ngọn cần

// `gocCa`: thư mục ảnh cá trong cảnh (sinh-vat/anh/canh/); lấy tên file cuối của `rig.ca[id].anh`, nên chạy được cả khi
// trường còn dạng "ca/<id>.png". Không truyền thì ảnh cá nằm theo đường của trường `anh` tính từ thư mục rig.json.
// Mảnh nhân vật: rig.anh(đường trong rig.json); cá trong cảnh: rig.anhCa(id).
export async function taiRig(url, gocCa = null) {
  // rig.json đổi mỗi lần xuất lại nhân vật (đổi cả trường "pixel"): luôn hỏi lại máy chủ, không dùng bản đệm kiểu đoán
  const rig = await (await fetch(url, { cache: 'no-cache' })).json();
  const goc = new URL('.', new URL(url, location.href));
  const gocCaUrl = gocCa ? new URL(gocCa.replace(/\/?$/, '/'), location.href) : null;
  const urlCa = (c) => (gocCaUrl ? new URL(c.anh.split('/').pop(), gocCaUrl) : new URL(c.anh, goc)).href;
  const ds = new Set();
  for (const h of Object.values(rig.huong)) {
    for (const p of Object.values(h.xuong)) ds.add(p.anh);
    for (const p of Object.values(h.mat)) ds.add(p.anh);
    for (const o of O_DO) for (const mon of Object.values(h.do[o])) for (const p of manhCua(mon)) ds.add(p[1].anh);
  }
  const manh = [...ds];
  const urlManh = (p) => new URL(p, goc).href;
  const dsUrl = [...manh.map(urlManh), ...Object.values(rig.ca).map(urlCa)];
  const tex = await Assets.load(dsUrl);
  rig.anh = (p) => tex[urlManh(p)];
  rig.anhCa = (id) => tex[urlCa(rig.ca[id])];
  if (rig.pixel) for (const p of manh) rig.anh(p).source.scaleMode = 'nearest';
  return rig;
}

// Các mảnh ảnh của một món đồ theo xương: [[tên xương, {anh, x, y}], ...] (bỏ khoá phụ như dinh, tocHien).
function manhCua(mon) {
  return Object.entries(mon).filter(([, p]) => p && p.anh);
}

const DIEM_0 = new Point(0, 0);
const DIEM_X = new Point(1, 0);
const DIEM_Y = new Point(0, 1);
const DIEM_A = new Point();
const DIEM_B = new Point();
const em = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
const tron = (a, b, t) => a + (b - a) * t;

function tuTheRong() {
  return {
    than: { dx: 0, dy: 0, xoay: 0 },
    dau: { dx: 0, dy: 0, xoay: 0 },
    tayCam: 0,
    tayKia: 0,
    chan1: { xoay: 0, dy: 0 },
    chan2: { xoay: 0, dy: 0 },
    can: null, // góc cần (độ) hoặc null khi cất cần
    cong: 0, // độ cong cần 0..1 khi kéo
  };
}

export class NhanVat extends Container {
  constructor(rig, trangPhuc) {
    super();
    this.rig = rig;
    const bong = new Graphics().ellipse(0, -1, 15, 4.5).fill({ color: 0x28341e, alpha: 0.28 });
    this.lat = new Container();
    this.addChild(bong, this.lat);
    this.bo = {};
    for (const hg of ['xuong', 'trai', 'len']) this.bo[hg] = this.#dung(hg);
    this.huong = 'xuong';
    this.trangPhuc = Object.fromEntries(O_DO.map((o) => [o, null]));
    this.matChon = null; // biểu cảm chọn tay; null = tự theo hành động
    this.matTuDong = 'binh-thuong';
    this.matDangHien = null;
    this.trangThai = 'dung';
    this.tTrangThai = 0;
    this.tDi = 0;
    this.tChop = 2.5;
    this.dangKeo = false;
    this.luoiO = false;
    // cần câu vẽ mịn (can-cau.js): kieuCan là id cần hoặc skin; lopMin (do canh.js đặt) là khung vẽ của lớp mịn Canvas2D độ phân
    // giải thiết bị: có thì cần vẽ ở đó (veCanMin) còn trong cảnh chỉ giữ nút `can` làm gốc toạ độ; không có (trang thử nhân
    // vật) thì vẽ ngay trong cảnh bằng GraphicsContext
    this.kieuCan = 'can-tre';
    this.lopMin = null;
    this.ngonMin = null; // ngọn cần trong toạ độ thế giới, theo đúng chỗ đã vẽ ở lớp mịn
    this.canMa = null; // ma trận rig sang thế giới của cần (tinhCanMin)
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
    // lớp sau chân: cùng biến đổi với nhom (thân) nhưng vẽ trước hai chân
    const sauChan = new Container();
    sauChan.pivot.set(hong.x, hong.y);
    sauChan.position.set(hong.x, hong.y);
    // ô đồ nào có mảnh trên xương nào (mặt luôn ở đầu)
    const oTren = { dau: new Set(['mat']) };
    for (const o of O_DO) for (const mon of Object.values(h.do[o])) for (const [ten] of manhCua(mon)) (oTren[ten] ||= new Set()).add(o);
    const xuong = {};
    const tao = (ten, p = h.xuong[ten]) => {
      const b = new Container();
      b.position.set(p.khop[0], p.khop[1]);
      b.khopGoc = { x: p.khop[0], y: p.khop[1] };
      if (p.anh) {
        b.nen = new Sprite(anh(p.anh));
        b.nen.scale.set(this.rig.pixel || 1);
        b.nen.position.set(p.x - p.khop[0], p.y - p.khop[1]);
        b.addChild(b.nen);
      }
      b.lop = {};
      for (const o of THU_TU_LOP) {
        if (!oTren[ten]?.has(o)) continue;
        const s = new Sprite();
        s.scale.set(this.rig.pixel || 1);
        s.visible = false;
        b.addChild(s);
        b.lop[o] = s;
      }
      xuong[ten] = b;
      return b;
    };
    goc.addChild(sauChan);
    if (oTren.thanSau) sauChan.addChild(tao('thanSau', { khop: h.xuong.than.khop }));
    for (const ten of h.thuTu) if (ten.startsWith('chan')) goc.addChild(tao(ten));
    goc.addChild(nhom);
    for (const ten of h.thuTu) if (!ten.startsWith('chan')) nhom.addChild(tao(ten));
    // mặt nạ cắt tóc khi đội nón: chỉ hiện phần tóc dưới mép vành
    const catToc = new Graphics();
    catToc.visible = false;
    xuong.dau.addChild(catToc);
    const tay = xuong[h.tayCam];
    const diemTay = new Container();
    diemTay.position.set(h.banTay[0] - tay.khopGoc.x, h.banTay[1] - tay.khopGoc.y);
    tay.addChild(diemTay);
    const can = new Graphics();
    diemTay.addChild(can);
    const ten = hg === 'trai'
      ? { tayCam: 'tayGan', tayKia: 'tayXa', chan1: 'chanGan', chan2: 'chanXa' }
      : { tayCam: 'tayB', tayKia: 'tayA', chan1: 'chanA', chan2: 'chanB' };
    return { h, goc, nhom, sauChan, hong, xuong, kd: xuong.dau.khopGoc, catToc, can, ten, che: new Map() };
  }

  get #b() {
    return this.bo[HUONG_GOC[this.huong]];
  }

  #hienHuong() {
    this.lat.removeChildren();
    this.lat.addChild(this.#b.goc);
    this.lat.scale.x = this.huong === 'phai' ? -1 : 1;
    this.matDangHien = null;
    this.#doiMat();
  }

  datHuong(huong) {
    if (huong === this.huong) return;
    this.huong = huong;
    this.#hienHuong();
  }

  datMat(kieu) {
    this.matChon = kieu;
    this.#doiMat();
  }

  // Mặc cả bộ hoặc một phần bộ ({ô: id}); id null = bỏ (chỉ dùng cho nón).
  datTrangPhuc(tp) {
    for (const o of O_DO) if (o in tp) this.trangPhuc[o] = tp[o] || null;
    this.#veDo();
  }

  datDo(o, id) {
    this.datTrangPhuc({ [o]: id });
  }

  // Ô đang bị món khác che -> id món che (vd. mặc đồ người nhện thì quần, dép không hiện).
  get oBiChe() {
    return this.#b.che;
  }

  // Dựng lại lớp đồ trên mọi xương của cả 3 hướng để xoay người không lệch đồ. Ô bị che thì tắt lớp nhưng
  // vẫn nhớ món đang chọn, cởi món che ra là hiện lại.
  #veDo() {
    for (const b of Object.values(this.bo)) {
      const mon = Object.fromEntries(O_DO.map((o) => [o, this.trangPhuc[o] && b.h.do[o][this.trangPhuc[o]]]));
      const anNen = new Set();
      b.che.clear();
      for (const o of O_DO) {
        for (const c of mon[o]?.che || []) b.che.set(c, this.trangPhuc[o]);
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
      this.#catToc(b);
    }
    this.matDangHien = null;
    this.#doiMat();
  }

  #catToc(b) {
    const toc = b.xuong.dau.lop.toc;
    if (!toc) return;
    const non = this.trangPhuc.non && b.h.do.non[this.trangPhuc.non];
    if (non?.tocHien && toc.visible) {
      b.catToc.clear().poly(non.tocHien.flatMap(([x, y]) => [x - b.kd.x, y - b.kd.y])).fill({ color: 0xffffff });
      b.catToc.visible = true;
      toc.mask = b.catToc;
    } else {
      toc.mask = null;
      b.catToc.visible = false;
    }
  }

  #doiMat(tam) {
    const b = this.#b;
    const k = tam || this.matChon || this.matTuDong;
    if (k === this.matDangHien) return;
    this.matDangHien = k;
    const s = b.xuong.dau.lop.mat;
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
    this.matTuDong = { can: 'ngac-nhien', gioCa: 'vui' }[trangThai] || 'binh-thuong';
    this.#doiMat();
  }

  // Ngọn cần trong hệ toạ độ của `trong`; null khi đang cất cần.
  ngonCan(trong) {
    const can = this.#b.can;
    if (!can.visible || !can.ngon) return null;
    return trong.toLocal(can.toGlobal(can.ngon));
  }

  // Đỉnh đầu (đỉnh nón hoặc đỉnh tóc nếu có) trong hệ toạ độ của `trong`, để đặt bong bóng thoại.
  dinhDau(trong) {
    const b = this.#b;
    const non = this.trangPhuc.non && b.h.do.non[this.trangPhuc.non];
    const toc = !b.che.has('toc') && this.trangPhuc.toc && b.h.do.toc[this.trangPhuc.toc];
    const y = Math.min(b.h.dinhDau[1], non ? non.dinh : toc ? toc.dinh : Infinity);
    return trong.toLocal(b.xuong.dau.toGlobal({ x: b.h.dinhDau[0] - b.kd.x, y: y - b.kd.y }));
  }

  capNhat(dt, keoVe) {
    this.tTrangThai += dt;
    const t = this.tTrangThai;
    const hg = HUONG_GOC[this.huong];
    const tt = tuTheRong();
    const tho = this.luoiO ? 0 : Math.sin((performance.now() / 1000) * Math.PI * 0.9);
    const tc = TU_THE_CAN[hg];
    if (this.trangThai === 'di') {
      this.tDi += dt;
      const ph = this.tDi * Math.PI * 2 * NHIP_DI;
      const s = Math.sin(ph);
      tt.than.dy = -1.1 * Math.abs(Math.cos(ph));
      tt.dau.dy = -0.2 * Math.abs(Math.cos(ph));
      if (hg === 'trai') {
        tt.chan1.xoay = 24 * s;
        tt.chan2.xoay = -24 * s;
        tt.tayCam = -20 * s;
        tt.tayKia = 20 * s;
      } else {
        tt.than.dx = 0.45 * s;
        tt.chan1.dy = -2.2 * Math.max(0, s);
        tt.chan2.dy = -2.2 * Math.max(0, -s);
        tt.chan1.xoay = -3 * Math.max(0, s);
        tt.chan2.xoay = 3 * Math.max(0, -s);
        tt.tayCam = 7 * s;
        tt.tayKia = 7 * s;
      }
    } else {
      this.tDi = 0;
      tt.than.dy = 0.5 * tho;
      tt.dau.dy = 0.25 * tho;
      tt.tayCam = 1.2 * tho;
      tt.tayKia = -1.2 * tho;
    }
    if (this.trangThai === 'quang') {
      const { vung, tha, ve } = THOI_QUANG;
      const a = em(t / vung), c = em((t - vung) / tha), d = em((t - vung - tha) / ve);
      const doan = (x, y, z) => (t < vung ? tron(x, y, a) : t < vung + tha ? tron(y, z, c) : tron(z, x, d));
      tt.tayCam = doan(tc.tay.nghi, tc.tay.vung, tc.tay.tha);
      tt.can = doan(tc.can.nghi, tc.can.vung, tc.can.tha);
      if (hg === 'trai') tt.than.xoay = t < vung ? 4 * a : 4 - 9 * c + 5 * d;
    } else if (this.trangThai === 'cho' || this.trangThai === 'can') {
      tt.tayCam = tc.tay.nghi + 1.2 * tho;
      tt.can = tc.can.nghi + 1.5 * tho;
      if (this.trangThai === 'can') {
        const giat = Math.sin(t * 38) * 2.5;
        tt.tayCam += giat;
        tt.can += giat;
        tt.dau.dy -= 1.2;
      }
    } else if (this.trangThai === 'keo') {
      const giat = this.dangKeo ? Math.sin(t * 30) * 3.5 : Math.sin(t * 8) * 1.5;
      tt.tayCam = tc.tay.nghi - (this.dangKeo ? 10 : 4) + giat;
      tt.can = tc.can.nghi + (hg === 'xuong' ? -10 : hg === 'len' ? 8 : 12) + giat;
      tt.cong = this.dangKeo ? 1 : 0.45;
      if (hg === 'trai') tt.than.xoay = this.dangKeo ? 6 : 3;
    } else if (this.trangThai === 'gioCa') {
      tt.than.dy += t < 0.5 ? -3.2 * Math.abs(Math.sin(t * Math.PI * 2)) : 0;
      // đầu chibi rất to: giơ tay lên cao ở hướng nghiêng sẽ bị đầu che hoặc che mặt,
      // nên hướng nghiêng đưa tay ra trước bụng; hướng thẳng giang tay ra hai bên đầu.
      if (hg === 'trai') {
        tt.tayCam = 62;
        tt.tayKia = 48;
      } else {
        tt.tayCam = -118;
        tt.tayKia = 118;
      }
    }
    if (this.luoiO) this.#theoLuoi(tt);
    // chớp mắt khi mặt đang bình thường
    this.tChop -= dt;
    let tam = null;
    if (this.tChop < 0) {
      tam = 'chop-mat';
      if (this.tChop < -0.12) this.tChop = 2.2 + Math.random() * 2.8;
    }
    if (this.matChon || this.matTuDong !== 'binh-thuong') tam = null;
    this.#doiMat(tam);
    this.#apDung(tt, hg, keoVe);
  }

  #apDung(tt, hg, keoVe) {
    const b = this.#b;
    const x = b.xuong;
    b.nhom.position.set(b.hong.x + tt.than.dx, b.hong.y + tt.than.dy);
    b.nhom.rotation = tt.than.xoay * DO;
    b.sauChan.position.copyFrom(b.nhom.position);
    b.sauChan.rotation = b.nhom.rotation;
    x.dau.position.set(x.dau.khopGoc.x + tt.dau.dx, x.dau.khopGoc.y + tt.dau.dy);
    x.dau.rotation = tt.dau.xoay * DO;
    x[b.ten.tayCam].rotation = tt.tayCam * DO;
    x[b.ten.tayKia].rotation = tt.tayKia * DO;
    const c1 = x[b.ten.chan1];
    const c2 = x[b.ten.chan2];
    c1.rotation = tt.chan1.xoay * DO;
    c1.y = c1.khopGoc.y + tt.chan1.dy;
    c2.rotation = tt.chan2.xoay * DO;
    c2.y = c2.khopGoc.y + tt.chan2.dy;
    // hướng nghiêng: chân xa lệch lên trước một chút khi đứng, giống sprite gốc
    if (hg === 'trai') c2.x = c2.khopGoc.x - (this.trangThai === 'di' ? 0 : this.luoiO ? this.#veLuoi(2.6) : 2.6);
    const can = b.can;
    can.visible = tt.can !== null;
    if (can.visible) {
      // góc cần đặt trong khung của hướng: bù phần xoay của tay và thân
      can.rotation = tt.can * DO - x[b.ten.tayCam].rotation - b.nhom.rotation;
      this.#veCan(can, tt.cong, keoVe);
    }
  }

  #veLuoi(v) {
    const p = this.rig.pixel || 1;
    return Math.round(v / p) * p;
  }

  // Làm tròn dịch chuyển về pixel nghệ thuật (xem `luoiO` ở đầu file); đứng yên thì nhấp thở 1 pixel mỗi nhịp.
  #theoLuoi(tt) {
    const p = this.rig.pixel || 1;
    if (this.trangThai === 'dung') tt.than.dy = Math.sin((performance.now() / 1000) * Math.PI * 0.9) > 0.6 ? p : 0;
    tt.than.dx = this.#veLuoi(tt.than.dx);
    tt.than.dy = this.#veLuoi(tt.than.dy);
    tt.dau.dx = this.#veLuoi(tt.dau.dx);
    tt.dau.dy = this.#veLuoi(tt.dau.dy);
    tt.chan1.dy = this.#veLuoi(tt.chan1.dy);
    tt.chan2.dy = this.#veLuoi(tt.chan2.dy);
  }

  // Thông số cần: khi kéo, ngọn cong về phía phao. Hình vẽ ở can-cau.js (một context dùng chung cho mỗi kiểu cần).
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
    // máy quay và khoen về phía dưới màn hình
    const mat = g.toGlobal({ x: 0, y: 1 }).y >= g.toGlobal({ x: 0, y: 0 }).y ? 1 : -1;
    const ctx = layContextCan(this.kieuCan, cong, chieu, mat, TUY_CHON.netVe);
    if (g.context !== ctx) g.context = ctx;
  }

  // Cần ở lớp mịn `MIN` (canh.js: Canvas2D `g`, k px bitmap mỗi đơn vị thế giới, ox và oy: gốc thế giới, netVe: đơn vị rig mỗi px
  // bitmap): lấy khung toạ độ của nút `can` trong `trong` (lớp y của cảnh). Gọi mỗi khung SAU khi vị trí người đã làm tròn (bàn
  // tay vừa vẽ). Đặt ngonMin (cho dây câu) và canMa (ma trận rig sang thế giới); trả về false nếu không có cần để vẽ.
  tinhCanMin(trong) {
    const can = this.#b.can;
    if (!this.visible || this.destroyed || !can.visible || !can.ngon || !this.canThongSo) {
      this.ngonMin = null;
      this.canMa = null;
      return false;
    }
    const p0 = trong.toLocal(can.toGlobal(DIEM_0, DIEM_A), undefined, DIEM_B);
    const tx = p0.x;
    const ty = p0.y;
    // toLocal trả về chính DIEM_B mỗi lần: đọc ngay trước lần gọi kế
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

  // Phát lại hình cần dùng chung (can-cau.js) với ma trận của tinhCanMin; `MIN.netVe` giữ nét viền khoảng 1 px bitmap.
  veCanMin(MIN) {
    if (!this.canMa) return;
    const [a, b, c, d, tx, ty] = this.canMa;
    const { cong, chieu } = this.canThongSo;
    const hinh = layBanVeCan(this.kieuCan, cong, chieu, d >= 0 ? 1 : -1, MIN.netVe);
    const k = MIN.k;
    MIN.g.setTransform(k * a, k * b, k * c, k * d, MIN.ox + k * tx, MIN.oy + k * ty);
    hinh.ve(MIN.g);
  }
}
