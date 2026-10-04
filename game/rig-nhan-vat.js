// Nhân vật ghép mảnh (cut-out rig) dựng từ nhan-vat/anh/rig.json do nhan-vat/cong-cu/nhan_vat_manh.py xuất ra.
// Mỗi mảnh là một "xương" xoay quanh khớp của nó. Game chỉ có một thân: nam và nữ khác nhau ở kiểu tóc.
// Tóc, áo, quần, dép, nón, mặt là lớp gắn vào xương (tóc, nón, mặt vào đầu; áo, quần vào thân; dép vào
// chân; cần câu vào tay) nên tự chạy theo mọi động tác và món nào cũng mặc được cho cả nam lẫn nữ.
// Một món có thể phủ nhiều xương (áo dài có tay áo, ống quần; đồ liền có cả giày), có mảnh "thanSau" vẽ
// sau hai chân (tà sau áo dài), che ô khác (`che`: đồ liền che quần và dép, mũ trùm che tóc và mặt) và ẩn
// ảnh nền của xương (`anNen`: mũ trùm thay luôn cái đầu).
// Toạ độ: gốc tại neo chân, đơn vị px trên nền 1672px, y hướng xuống.
// 8 hướng (HUONG_8): xuong, xuong-trai, trai, len-trai, len có mảnh riêng trong rig.json; xuong-phai, phai, len-phai là lật
// ngang hướng trái tương ứng. Hướng nghiêng (trai) có xương tayGan/tayXa, chanGan/chanXa; các hướng còn lại tayA/tayB,
// chanA/chanB (tay cầm cần theo `tayCam` của rig.json).
// Diễn viên mềm: mảnh ở độ phân giải ảnh gốc, rig.json có "tiLeAnh" (px thế giới cho mỗi px ảnh, khoảng 0,26) nên sprite
// mảnh co đúng chừng đó lần; texture mảnh và ảnh cá trong cảnh lọc tuyến tính có mipmap (thu nhỏ vài lần không lấp lánh).
import { Assets, Container, Graphics, Point, Sprite } from './vendor/pixi-8.21.0.min.js';
import { DAI_CAN, DUOI_CAN, layBanVeCan, layContextCan } from './can-cau.js';
import { HUONG_8, huongTheo8, huongVe, laLen, laPhai, laTrai } from './hinh-hoc.js';

export { HUONG_8, huongTheo8, laLen, laTrai };

// Tạm thời: mảnh hướng chéo đang uốn từ xuong/len nên vỡ hình (tóc nữ, nón, mặt); vẽ hướng chéo bằng mảnh hướng ngang
// cho tới khi có rig pixel vẽ thật 5 hướng. Hướng logic vẫn 8 (đi, mạng, xe giữ nguyên).
export const huongVeNv = (h) => huongVe(h).replace(/^(xuong|len)-trai$/, 'trai');

// Tuỳ chọn: độ dài 1 px màn hình theo đơn vị rig, để nét viền cần câu (vẽ mịn bằng code, can-cau.js) dày khoảng 1 px. Mặc định 1.
export const TUY_CHON = { netVe: 1 };

// Tốc độ đi của mọi nhân vật (px thế giới mỗi giây), dùng chung cho game và các trang xem.
export const TOC_DO = 220;
// Nhịp bước: mỗi chu kỳ hai bước ứng với DAI_CHU_KY px đường đi (đo ở bản 135 px/giây, 1,7 chu kỳ/giây), nhân NHIP_CHAM: người
// dùng duyệt dáng đi 8 hướng với nhịp chậm 0,75 lần (bước dài, đỡ líu ríu) mà tốc độ đi giữ nguyên.
const DAI_CHU_KY = 135 / 1.7;
const NHIP_CHAM = 0.75;
const NHIP_DI = (TOC_DO / DAI_CHU_KY) * NHIP_CHAM; // chu kỳ mỗi giây
const CHU_KY_DAP = 190; // px thế giới xe đi được mỗi vòng đạp (xe đạp) và mỗi nhịp nhún của xe
const XE_NHAY = 60; // px thế giới: một khung đi xa hơn thế là dịch chuyển (đổi map, tới chỗ bạn), không lăn bánh

const DO = Math.PI / 180;
export const O_DO = ['toc', 'ao', 'quan', 'dep', 'non']; // các ô trang phục
const THU_TU_LOP = ['quan', 'ao', 'dep', 'mat', 'toc', 'non']; // thứ tự vẽ các lớp trên cùng một xương

// Góc tay cầm cần và góc cần (độ, trong khung của hướng vẽ; 0 = sang phải, 90 = xuống).
// nghi: cầm chờ; vung: vung ra sau lúc quăng; tha: điểm cuối cú quăng; keo: cần nhấc thêm khi kéo cá.
const TU_THE_CAN = {
  xuong: { tay: { nghi: -18, vung: -150, tha: -34 }, can: { nghi: 62, vung: -78, tha: 74 }, keo: -10 },
  'xuong-trai': { tay: { nghi: 8, vung: -150, tha: -18 }, can: { nghi: 104, vung: -66, tha: 114 }, keo: 10 },
  trai: { tay: { nghi: 38, vung: -140, tha: 62 }, can: { nghi: -148, vung: -48, tha: -168 }, keo: 12 },
  'len-trai': { tay: { nghi: 14, vung: -40, tha: 22 }, can: { nghi: -112, vung: 72, tha: -122 }, keo: 10 },
  len: { tay: { nghi: -14, vung: -32, tha: -22 }, can: { nghi: -76, vung: 58, tha: -86 }, keo: 8 },
};
export const THOI_QUANG = { vung: 0.3, tha: 0.14, ve: 0.3 }; // giây từng đoạn cú quăng; tư thế `nap` (lấy đà) giữ ở cuối đoạn vung

export const MOC_THA_PHAO = THOI_QUANG.vung + THOI_QUANG.tha * 0.7; // lúc phao rời ngọn cần

// `gocCa`: thư mục ảnh cá trong cảnh (sinh-vat/anh/canh/); lấy tên file cuối của `rig.ca[id].anh`. Không truyền thì ảnh cá
// nằm theo đường của trường `anh` tính từ thư mục rig.json.
// Mảnh nhân vật: rig.anh(đường trong rig.json); cá trong cảnh: rig.anhCa(id), rộng rig.ca[id].rong px thế giới.
export async function taiRig(url, gocCa = null) {
  // rig.json đổi mỗi lần xuất lại nhân vật: luôn hỏi lại máy chủ, không dùng bản đệm kiểu đoán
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
  for (const t of Object.values(tex)) {
    t.source.scaleMode = 'linear';
    t.source.autoGenerateMipmaps = true; // mipmap tạo khi đưa lên GPU lần đầu
  }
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
    for (const hg of Object.keys(rig.huong)) this.bo[hg] = this.#dung(hg);
    this.huong = 'xuong';
    this.xe = null; // xe đang cưỡi (xe-ve.js), null khi đi bộ
    this.viTruoc = null; // vị trí khung trước, để tính quãng đường lăn bánh
    this.tXe = 0; // pha đạp, nhún khi cưỡi (theo quãng đường)
    this.trangPhuc = Object.fromEntries(O_DO.map((o) => [o, null]));
    this.matChon = null; // biểu cảm chọn tay; null = tự theo hành động
    this.matTuDong = 'binh-thuong';
    this.matDangHien = null;
    this.trangThai = 'dung';
    this.tTrangThai = 0;
    this.tDi = 0;
    this.tChop = 2.5;
    this.dangKeo = false;
    this.cangDay = null; // lực căng dây 0..1+ khi người chơi đang kéo (cau-ca.js), null: theo dangKeo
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
    const nghieng = hg === 'trai';
    const ten = nghieng
      ? { tayCam: h.tayCam, tayKia: 'tayXa', chan1: 'chanGan', chan2: 'chanXa' }
      : { tayCam: h.tayCam, tayKia: h.tayCam === 'tayB' ? 'tayA' : 'tayB', chan1: 'chanA', chan2: 'chanB' };
    // bàn tay (khung của xương tay) của hai tay: tay cầm cần lấy banTay; tay kia lấy đối xứng qua giữa thân (để vươn tới tay lái)
    const banTay = { [ten.tayCam]: { x: h.banTay[0] - tay.khopGoc.x, y: h.banTay[1] - tay.khopGoc.y } };
    banTay[ten.tayKia] = nghieng ? banTay[ten.tayCam] : { x: -banTay[ten.tayCam].x, y: banTay[ten.tayCam].y };
    return { h, goc, nhom, sauChan, hong, xuong, kd: xuong.dau.khopGoc, catToc, can, ten, banTay, che: new Map() };
  }

  get #b() {
    return this.bo[huongVeNv(this.huong)];
  }

  #hienHuong() {
    this.lat.removeChildren();
    this.lat.addChild(this.#b.goc);
    this.lat.scale.x = laPhai(this.huong) ? -1 : 1;
    if (this.xe) {
      this.xe.datHuong(this.huong);
      this.children[0].width = 2 * this.xe.bong.rx;
      this.children[0].height = 2 * this.xe.bong.ry;
    }
    this.matDangHien = null;
    this.#doiMat();
  }

  datHuong(huong) {
    if (huong === this.huong) return;
    this.huong = huong;
    this.#hienHuong();
  }

  // Cưỡi xe: `xe` là diễn viên xe của xe-ve.js (lớp `sau`: bánh, khung; lớp `truoc`: phần xe vẽ đè lên người lái), null là xuống
  // xe. Người lái ngồi với hông (khớp thân) ở điểm `ngoi` của xe, hai tay vươn tới tay lái; xe ẩn người (anNguoi) thì không vẽ
  // người lái. Bóng dưới chân (con đầu tiên, canh.js thay bằng bóng mềm) giãn theo cỡ xe từng hướng rồi trả lại khi xuống.
  datXe(xe) {
    if (xe === this.xe) return;
    const bong = this.children[0];
    if (this.xe) this.removeChild(this.xe.sau, this.xe.truoc);
    else if (xe) this.bongGoc = { w: bong.width, h: bong.height };
    this.xe = xe;
    this.viTruoc = null;
    this.tXe = 0;
    this.lat.visible = !xe?.anNguoi;
    this.lat.position.set(0, 0);
    if (xe) {
      this.addChildAt(xe.sau, this.getChildIndex(this.lat));
      this.addChildAt(xe.truoc, this.getChildIndex(this.lat) + 1);
      this.#hienHuong();
    } else {
      bong.width = this.bongGoc.w;
      bong.height = this.bongGoc.h;
    }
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

  // Đỉnh đầu (đỉnh nón hoặc đỉnh tóc nếu có) trong hệ toạ độ của `trong`, để đặt bong bóng thoại; xe ẩn người lái thì lấy nóc xe.
  dinhDau(trong) {
    if (this.xe?.anNguoi) return trong.toLocal(this.toGlobal(this.xe.dinh));
    const b = this.#b;
    const non = this.trangPhuc.non && b.h.do.non[this.trangPhuc.non];
    const toc = !b.che.has('toc') && this.trangPhuc.toc && b.h.do.toc[this.trangPhuc.toc];
    const y = Math.min(b.h.dinhDau[1], non ? non.dinh : toc ? toc.dinh : Infinity);
    return trong.toLocal(b.xuong.dau.toGlobal({ x: b.h.dinhDau[0] - b.kd.x, y: y - b.kd.y }));
  }

  capNhat(dt, keoVe) {
    this.tTrangThai += dt;
    const t = this.tTrangThai;
    const hg = huongVeNv(this.huong);
    const tt = tuTheRong();
    const tho = Math.sin((performance.now() / 1000) * Math.PI * 0.9);
    const tc = TU_THE_CAN[hg];
    // tay cầm cần ở bên trái ảnh (hướng len-trai): động tác giang tay hai bên đổi dấu
    const giang = this.#b.ten.tayCam === 'tayA' ? -1 : 1;
    if (this.xe) {
      this.#tuTheXe(tt, hg);
    } else if (this.trangThai === 'di') {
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
    if (this.xe) {
      // cưỡi xe: không câu, không giơ cá (game cho xuống xe trước khi câu)
    } else if (this.trangThai === 'quang' || this.trangThai === 'nap') {
      const { vung, tha, ve } = THOI_QUANG;
      // nap: vung cần ra sau rồi giữ ở đó (run nhẹ) tới khi người chơi thả nút; quang chạy tiếp từ cuối đoạn vung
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
        tt.dau.dy -= 1.2;
      }
    } else if (this.trangThai === 'keo') {
      // cangDay (lực căng / sức chịu của cần, do cau-ca.js đặt khi người chơi kéo): cần cong và tay run theo lực căng;
      // không có (người câu giả) thì theo dangKeo như cũ
      const cang = this.cangDay ?? (this.dangKeo ? 0.7 : 0.15);
      const run = 1 + 2.2 * Math.max(0, cang - 0.7);
      const giat = this.dangKeo ? Math.sin(t * 30) * 3.5 * run : Math.sin(t * 8) * 1.5 * run;
      tt.tayCam = tc.tay.nghi - (this.dangKeo ? 10 : 4) + giat;
      tt.can = tc.can.nghi + tc.keo + giat;
      tt.cong = Math.min(1.2, 0.3 + cang);
      if (hg === 'trai') tt.than.xoay = this.dangKeo ? 6 : 3;
    } else if (this.trangThai === 'gioCa') {
      tt.than.dy += t < 0.5 ? -3.2 * Math.abs(Math.sin(t * Math.PI * 2)) : 0;
      // đầu chibi rất to: giơ tay lên cao ở hướng nghiêng sẽ bị đầu che hoặc che mặt,
      // nên hướng nghiêng đưa tay ra trước bụng; hướng thẳng giang tay ra hai bên đầu.
      if (hg === 'trai') {
        tt.tayCam = 62;
        tt.tayKia = 48;
      } else {
        tt.tayCam = -118 * giang;
        tt.tayKia = 118 * giang;
      }
    }
    // bị giật điện (npc-dong.js đặt giatDien = số giây còn run): chồng lên mọi tư thế, cả người run ngang, nảy lên, hai tay giật,
    // đầu lắc, mặt ngạc nhiên
    if (this.giatDien > 0) {
      this.giatDien = Math.max(0, this.giatDien - dt);
      const g = (performance.now() / 1000) * 70;
      tt.than.dx += 2.2 * Math.sin(g);
      tt.than.dy -= 1.6 * Math.abs(Math.sin(g * 0.71));
      tt.dau.dx += 1.2 * Math.sin(g * 1.3 + 1);
      tt.dau.xoay += 5 * Math.sin(g * 0.9);
      tt.tayCam += 18 * Math.sin(g * 1.1);
      tt.tayKia -= 18 * Math.sin(g * 0.8 + 2);
    }
    // chớp mắt khi mặt đang bình thường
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
  }

  // Tư thế ngồi xe: hông ở điểm ngồi của xe (nhún theo xe), thân chồm theo hướng đi (hướng nghiêng và chéo), chân co lên yên
  // (xe đạp đạp theo quãng đường), hai tay vươn tới tay lái. Đặt luôn vị trí lớp người lái `lat`.
  #tuTheXe(tt, hg) {
    const xe = this.xe;
    const b = this.#b;
    const s = Math.abs(this.scale.x) || 1;
    let quang = 0;
    if (this.viTruoc) quang = Math.hypot(this.x - this.viTruoc.x, this.y - this.viTruoc.y) / s;
    else this.viTruoc = { x: 0, y: 0 };
    if (quang > XE_NHAY) quang = 0; // dịch chuyển (đổi map, tới chỗ bạn) thì không lăn bánh
    this.viTruoc.x = this.x;
    this.viTruoc.y = this.y;
    this.tXe = (this.tXe + quang / CHU_KY_DAP) % 1;
    xe.capNhat(quang, this.tXe);
    if (xe.anNguoi) return;
    const sx = this.lat.scale.x;
    this.lat.position.set(xe.ngoi.x - b.hong.x * sx, xe.ngoi.y - b.hong.y);
    const thang = hg === 'xuong' || hg === 'len';
    const dap = xe.dap && this.trangThai === 'di' ? Math.sin(this.tXe * Math.PI * 2) : 0;
    tt.than.xoay = thang ? 0 : -xe.chom;
    if (thang) {
      tt.chan1.xoay = 9;
      tt.chan2.xoay = -9;
      tt.chan1.dy = -2 - 2 * Math.max(0, dap);
      tt.chan2.dy = -2 - 2 * Math.max(0, -dap);
    } else {
      tt.chan1.xoay = 46 + 9 * dap;
      tt.chan2.xoay = 46 - 9 * dap;
    }
    if (!xe.tay) return;
    // tay lái sang hệ toạ độ của nhóm thân (đã chồm), rồi xoay mỗi tay cho bàn tay hướng về đó
    const tx = (xe.tay.x - this.lat.x) * sx - (b.hong.x + tt.than.dx);
    const ty = xe.tay.y - this.lat.y - (b.hong.y + tt.than.dy);
    const a = -tt.than.xoay * DO;
    const px = b.hong.x + tx * Math.cos(a) - ty * Math.sin(a);
    const py = b.hong.y + tx * Math.sin(a) + ty * Math.cos(a);
    for (const k of ['tayCam', 'tayKia']) {
      const ten = b.ten[k];
      const k0 = b.xuong[ten].khopGoc;
      const v = b.banTay[ten];
      const goc = Math.atan2(py - k0.y, px - k0.x) - Math.atan2(v.y, v.x);
      tt[k] = Math.max(-100, Math.min(100, (Math.atan2(Math.sin(goc), Math.cos(goc)) / DO)));
    }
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
    if (hg === 'trai') c2.x = c2.khopGoc.x - (this.trangThai === 'di' || this.xe ? 0 : 2.6);
    const can = b.can;
    can.visible = tt.can !== null;
    if (can.visible) {
      // góc cần đặt trong khung của hướng: bù phần xoay của tay và thân
      can.rotation = tt.can * DO - x[b.ten.tayCam].rotation - b.nhom.rotation;
      this.#veCan(can, tt.cong, keoVe);
    }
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
