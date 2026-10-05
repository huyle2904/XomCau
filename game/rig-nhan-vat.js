// Nhân vật pixel B (nhan-vat/anh/pixel/rig-pixel.json, dựng bằng nhan-vat/cong-cu/dung_pixel.py): khung vẽ sẵn 5 hướng (xuong,
// xuong-trai, trai, len-trai, len) x 14 khung tư thế, 2 px sprite mỗi ô map, lọc nearest, neo chân làm tròn về nửa ô. Hướng phải
// (xuong-phai, phai, len-phai) lật ngang hướng trái tương ứng. Mỗi ô đồ (toc, ao, quan, dep, non) và mặt (`mat`: gương mặt) một
// lớp cùng neo; mặc được cho cả nam lẫn nữ. Cần câu vẽ mịn bằng code (can-cau.js) ở nắm tay của khung.
// nhan-vat/anh/rig.json chỉ còn `ca`: sinh vật giơ tay (diễn viên mềm, ảnh sinh-vat/anh/canh/, lọc tuyến tính có mipmap).
// Toạ độ: gốc tại neo chân, đơn vị px thế giới cũ (1672 px một màn), y hướng xuống.
import { Assets, Container, Graphics, Point, Rectangle, Sprite, Texture } from './vendor/pixi-8.21.0.min.js';
import { DAI_CAN, DUOI_CAN, layBanVeCan, layContextCan } from './can-cau.js';
import { HUONG_8, huongTheo8, huongVe, laLen, laPhai, laTrai } from './hinh-hoc.js';
import { PX_O } from './hinh-hoc-o.js';

export { HUONG_8, huongTheo8, laLen, laTrai };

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
export const O_TP = [...O_DO, 'mat']; // khoá của một bộ đồ (trangPhuc): ô đồ và gương mặt

// Góc cần (độ, trong khung của hướng vẽ; 0 = sang phải, 90 = xuống). nghi: cầm chờ; vung: vung ra sau lúc quăng; tha: điểm cuối
// cú quăng; keo: cần nhấc thêm khi kéo cá.
const TU_THE_CAN = {
  xuong: { nghi: 62, vung: -78, tha: 74, keo: -10 },
  'xuong-trai': { nghi: 104, vung: -66, tha: 114, keo: 10 },
  trai: { nghi: -148, vung: -48, tha: -168, keo: 12 },
  'len-trai': { nghi: -112, vung: 72, tha: -122, keo: 10 },
  len: { nghi: -76, vung: 58, tha: -86, keo: 8 },
};
export const THOI_QUANG = { vung: 0.3, tha: 0.14, ve: 0.3 }; // giây từng đoạn cú quăng; tư thế `nap` (lấy đà) giữ ở cuối đoạn vung

export const MOC_THA_PHAO = THOI_QUANG.vung + THOI_QUANG.tha * 0.7; // lúc phao rời ngọn cần

// url: nhan-vat/anh/rig.json; gocCa: thư mục ảnh cá trong cảnh (sinh-vat/anh/canh/), lấy tên file cuối của `rig.ca[id].anh` (không
// truyền thì theo đường `anh` tính từ thư mục rig.json). Trả về rig: ca, anhCa(id) (texture, rộng rig.ca[id].rong px thế giới),
// pixel (rig-pixel.json đã nạp texture), tuDo, guongMat, macDinh (danh mục của nhan-vat/du-lieu.json), coMon(ô, id).
// thanThu: tên bộ thân thử (`meowa`: pixel/meowa/, chỉ người chơi, ?than=meowa) -> rig.pixelThu; null là không nạp.
export async function taiRig(url, gocCa = null, thanThu = null) {
  // rig.json, rig-pixel.json đổi mỗi lần dựng lại: luôn hỏi lại máy chủ
  const rig = await (await fetch(url, { cache: 'no-cache' })).json();
  const goc = new URL('.', new URL(url, location.href));
  const gocCaUrl = gocCa ? new URL(gocCa.replace(/\/?$/, '/'), location.href) : null;
  const urlCa = (c) => (gocCaUrl ? new URL(c.anh.split('/').pop(), gocCaUrl) : new URL(c.anh, goc)).href;
  const [tex, px, pxThu] = await Promise.all([
    Assets.load(Object.values(rig.ca).map(urlCa)),
    taiPixel(goc),
    thanThu === 'meowa' ? taiPixel(goc, 'pixel/meowa/') : null,
  ]);
  rig.anhCa = (id) => tex[urlCa(rig.ca[id])];
  for (const t of Object.values(tex)) {
    t.source.scaleMode = 'linear';
    t.source.autoGenerateMipmaps = true; // mipmap tạo khi đưa lên GPU lần đầu
  }
  rig.pixel = px;
  rig.pixelThu = pxThu;
  rig.tuDo = px.tuDo;
  rig.guongMat = px.guongMat;
  rig.macDinh = px.macDinh;
  rig.coMon = (o, id) => !!(o === 'mat' ? px.mat[id] : px.do[o]?.[id]);
  return rig;
}

// Mọi mục có atlas của rig pixel (thân, đầu trọc, mặt, đồ), cả bộ thân thử nếu có.
const mucPixel1 = (px) => [px.than, px['dau-troc'], ...Object.values(px.mat), ...O_DO.flatMap((o) => Object.values(px.do[o]))];
const mucPixel = (rig) => [rig.pixel, rig.pixelThu].filter(Boolean).flatMap(mucPixel1);

// rig-pixel.json và atlas từng món (thư mục `thuMuc` cạnh rig.json).
// Mỗi món: khung[khoá] = [x, y, w, h, ox, oy] (ô trong atlas, góc so với neo chân hoặc góc đầu) -> tex[khoá] = { t, x, y }.
async function taiPixel(goc, thuMuc = 'pixel/') {
  const px = await (await fetch(new URL(`${thuMuc}rig-pixel.json`, goc), { cache: 'no-cache' })).json();
  const g = new URL(thuMuc, goc);
  const muc = mucPixel1(px);
  const nguon = await Assets.load([...new Set(muc.map((m) => new URL(m.anh, g).href))]);
  for (const m of muc) {
    const s = nguon[new URL(m.anh, g).href].source;
    s.scaleMode = 'nearest';
    s.autoGenerateMipmaps = false;
    m.tex = {};
    for (const [k, [x, y, w, h, ox, oy]] of Object.entries(m.khung)) m.tex[k] = { t: new Texture({ source: s, frame: new Rectangle(x, y, w, h) }), x: ox, y: oy };
  }
  px.s = PX_O * px.tiLe; // đơn vị rig mỗi px sprite
  return px;
}

// Bộ đồ đem vẽ: id không có (bản lưu có món đã bỏ, dữ liệu mạng lạ) thì lấy món mặc định của ô (nón: không đội); mặt không có
// thì mặt theo tóc (bản lưu cũ chưa chọn mặt: nam, nữ theo kiểu tóc). Chỉ đổi lúc vẽ, bản lưu giữ nguyên.
function boVe(px, tp) {
  const ra = {};
  for (const o of O_DO) ra[o] = tp[o] && px.do[o][tp[o]] ? tp[o] : o === 'non' ? null : px.macDinh.nam[o];
  ra.mat = px.mat[tp.mat] ? tp.mat : px.do.toc[ra.toc].mat;
  return ra;
}

// Ô bị món khác che (vd. đồ người nhện che quần, dép; mũ trùm che tóc, mặt): Map ô -> id món che.
function oChe(px, tp) {
  const che = new Map();
  for (const o of O_DO) for (const c of (tp[o] && px.do[o][tp[o]].che) || []) che.set(c, tp[o]);
  return che;
}

// Các lớp của một khung pixel theo thứ tự vẽ, gọi dat(mục tex, gx, gy) (gx, gy: góc đầu hoặc 0, px sprite so với neo): thân, quần,
// áo, dép, đồ ô nón vẽ trên thân (khăn quàng cổ, `than`); đầu trọc, mặt, tóc (bản cắt theo nón nếu có), nón; cuối cùng phần thân
// vẽ trước đầu (nắm tay trước mặt, khoá "/t"). tp: bộ đồ đã qua boVe. Dùng chung cho game (NhanVat) và ảnh GUI (anhPixel).
const O_THAN = ['quan', 'ao', 'dep', 'non'];
function lopPixel(px, tp, che, hg, khung, mat, dat) {
  const k = `${hg}/${khung}`;
  const than = (i) => (i < 0 ? px.than : (!che.has(O_THAN[i]) && tp[O_THAN[i]] && px.do[O_THAN[i]][tp[O_THAN[i]]]) || null);
  for (let i = -1; i < O_THAN.length; i++) {
    const e = than(i)?.tex[k];
    if (e) dat(e, 0, 0);
  }
  const [gx, gy] = px.dau[hg][khung];
  if (!(tp.non && px.do.non[tp.non].anDau)) dat(px['dau-troc'].tex[hg], gx, gy); // mũ trùm kín (anDau) thay cả đầu
  const m = !che.has('mat') && px.mat[tp.mat].tex[`${hg}/${mat}`];
  if (m) dat(m, gx, gy);
  const toc = !che.has('toc') && px.do.toc[tp.toc];
  const t = toc && (toc.tex[`${hg}@${tp.non}`] || toc.tex[hg]);
  if (t) dat(t, gx, gy);
  const n = tp.non && px.do.non[tp.non].tex[hg];
  if (n) dat(n, gx, gy);
  for (let i = -1; i < O_THAN.length; i++) {
    const e = than(i)?.tex[`${k}/t`];
    if (e) dat(e, 0, 0);
  }
}

// Ảnh GUI của một bộ đồ (khung đứng): { cv (canvas 1 px = 1 px sprite), ax, ay (neo trong cv), lat }.
export function anhPixel(rig, tp, huong = 'xuong', mat = 'binh-thuong') {
  const px = rig.pixel;
  const bo = boVe(px, tp);
  const cv = document.createElement('canvas');
  cv.width = 200; // đủ vùng cắt "toan" của GUI (±88 x, -172..16 y px sprite quanh neo)
  cv.height = 200;
  const ax = 100, ay = 180;
  const g = cv.getContext('2d');
  lopPixel(px, bo, oChe(px, bo), huongVe(huong), 'dung', mat, (e, gx, gy) => {
    const f = e.t.frame;
    g.drawImage(e.t.source.resource, f.x, f.y, f.width, f.height, ax + gx + e.x, ay + gy + e.y, f.width, f.height);
  });
  return { cv, ax, ay, lat: laPhai(huong) };
}

// Lọc atlas pixel theo cỡ hiện: mỗi px sprite từ 1 px thiết bị trở lên thì nearest (sắc), nhỏ hơn (góc nhìn Xa ở s = 1: nửa px) thì
// tuyến tính để co đều thay vì rụng mất nửa số pixel. canh.js gọi khi đổi hệ số s.
export function locPixel(rig, pxThietBiMoiPx) {
  const kieu = pxThietBiMoiPx >= 1 - 1e-6 ? 'nearest' : 'linear';
  for (const m of mucPixel(rig)) {
    const s = Object.values(m.tex)[0]?.t.source;
    if (s && s.scaleMode !== kieu) s.scaleMode = kieu;
  }
}

// Texture nguồn của mọi atlas pixel (canh.js tính bộ nhớ GPU).
export const nguonPixel = (rig) => mucPixel(rig).map((m) => Object.values(m.tex)[0].t.source);

const DIEM_0 = new Point(0, 0);
const DIEM_X = new Point(1, 0);
const DIEM_Y = new Point(0, 1);
const DIEM_A = new Point();
const DIEM_B = new Point();
const em = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));
const tron = (a, b, t) => a + (b - a) * t;

export class NhanVat extends Container {
  // px: bộ khung pixel (mặc định rig.pixel; người chơi ?than=meowa dùng rig.pixelThu)
  constructor(rig, trangPhuc, px = rig.pixel) {
    super();
    this.rig = rig;
    this.px = px;
    const bong = new Graphics().ellipse(0, -1, 15, 4.5).fill({ color: 0x28341e, alpha: 0.28 });
    this.lat = new Container();
    this.addChild(bong, this.lat);
    this.huong = 'xuong';
    this.xe = null; // xe đang cưỡi (xe-ve.js), null khi đi bộ
    this.viTruoc = null; // vị trí khung trước, để tính quãng đường lăn bánh
    this.tXe = 0; // pha đạp, nhún khi cưỡi (theo quãng đường)
    this.trangPhuc = Object.fromEntries(O_TP.map((o) => [o, null]));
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
    // pxGoc (trong lat, đơn vị rig) chứa pxHinh (phóng px.s: 1 đơn vị = 1 px sprite, 14 sprite dùng lại) và nút cần pxCan;
    // tpVe: bộ đồ đem vẽ (boVe), pxChe: ô bị che
    this.tpVe = null;
    this.pxChe = new Map();
    this.pxKhung = 'dung';
    this.pxLech = [0, 0];
    this.pxGoc = new Container();
    this.pxHinh = new Container();
    this.pxHinh.scale.set(px.s);
    this.pxSp = Array.from({ length: 14 }, () => this.pxHinh.addChild(new Sprite()));
    this.pxCan = new Graphics();
    this.pxGoc.addChild(this.pxHinh, this.pxCan);
    this.lat.addChild(this.pxGoc);
    this.datTrangPhuc(trangPhuc || px.macDinh.nam);
    this.#hienHuong();
  }

  #hienHuong() {
    this.lat.scale.x = laPhai(this.huong) ? -1 : 1;
    if (this.xe) {
      this.xe.datHuong(this.huong);
      this.children[0].width = 2 * this.xe.bong.rx;
      this.children[0].height = 2 * this.xe.bong.ry;
    }
    // cần sau người khi quay lên (trang không có lớp mịn; trong game canh.js xếp cần ở lớp mịn)
    this.pxGoc.setChildIndex(this.pxCan, laLen(this.huong) ? 0 : 1);
    this.matDangHien = null;
    this.#doiMat();
  }

  datHuong(huong) {
    if (huong === this.huong) return;
    this.huong = huong;
    this.#hienHuong();
  }

  // Cưỡi xe: `xe` là diễn viên xe của xe-ve.js (lớp `sau`: bánh, khung; lớp `truoc`: phần xe vẽ đè lên người lái), null là xuống
  // xe. Người lái ngồi khung `ngoi`, điểm ngồi của khung vào điểm `ngoi` của xe; xe ẩn người (anNguoi) thì không vẽ người lái.
  // Bóng dưới chân (con đầu tiên, canh.js thay bằng bóng mềm) giãn theo cỡ xe từng hướng rồi trả lại khi xuống.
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

  // Mặc cả bộ hoặc một phần bộ ({ô: id}, ô gồm cả `mat`: gương mặt); id null = bỏ (nón: không đội; mặt: theo tóc).
  datTrangPhuc(tp) {
    for (const o of O_TP) if (o in tp) this.trangPhuc[o] = tp[o] || null;
    const px = this.px;
    this.tpVe = boVe(px, this.trangPhuc);
    this.pxChe = oChe(px, this.tpVe);
    this.matDangHien = null;
    this.#doiMat();
  }

  datDo(o, id) {
    this.datTrangPhuc({ [o]: id });
  }

  // Ô đang bị món khác che -> id món che (vd. mặc đồ người nhện thì quần, dép không hiện).
  get oBiChe() {
    return this.pxChe;
  }

  #doiMat(tam) {
    const k = tam || this.matChon || this.matTuDong;
    if (k === this.matDangHien) return;
    this.matDangHien = k;
    this.#vePx();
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
    const can = this.pxCan;
    if (!can.visible || !can.ngon) return null;
    return trong.toLocal(can.toGlobal(can.ngon));
  }

  // Đỉnh đầu (đỉnh nón hoặc đỉnh tóc nếu có) trong hệ toạ độ của `trong`, để đặt bong bóng thoại; xe ẩn người lái thì lấy nóc xe.
  dinhDau(trong) {
    if (this.xe?.anNguoi) return trong.toLocal(this.toGlobal(this.xe.dinh));
    const px = this.px;
    const hg = huongVe(this.huong);
    const tp = this.tpVe;
    const non = tp.non && px.do.non[tp.non];
    const toc = !this.pxChe.has('toc') && px.do.toc[tp.toc];
    const y = Math.min(px.dinhDau[hg], non?.dinh ? non.dinh[hg] : Infinity, toc ? toc.dinh[hg] : Infinity);
    return trong.toLocal(this.pxHinh.toGlobal({ x: this.pxLech[0], y: px.dau[hg][this.pxKhung][1] + y + this.pxLech[1] }));
  }

  // Mỗi khung: chọn khung pixel theo trạng thái, góc cần (TU_THE_CAN theo hướng vẽ: cầm chờ, cú quăng theo đoạn của THOI_QUANG,
  // giật khi cá cắn, nhấc và cong khi kéo theo lực căng), chớp mắt, mặt ngạc nhiên khi bị giật điện.
  capNhat(dt, keoVe) {
    this.tTrangThai += dt;
    const t = this.tTrangThai;
    const tt_ = this.trangThai;
    const hg = huongVe(this.huong);
    const tho = Math.sin((performance.now() / 1000) * Math.PI * 0.9);
    const tc = TU_THE_CAN[hg];
    let can = null;
    let cong = 0;
    if (this.xe) {
      this.#lanXe();
    } else {
      if (tt_ === 'di') this.tDi += dt;
      else this.tDi = 0;
      if (tt_ === 'quang' || tt_ === 'nap') {
        const { vung, tha, ve } = THOI_QUANG;
        // nap: vung cần ra sau rồi giữ ở đó (run nhẹ) tới khi người chơi thả nút; quang chạy tiếp từ cuối đoạn vung
        const tq = tt_ === 'nap' ? Math.min(t, vung) : t;
        const a = em(tq / vung), c = em((tq - vung) / tha), d = em((tq - vung - tha) / ve);
        const run = tt_ === 'nap' && t > vung ? Math.sin(t * 34) * 1.2 : 0;
        can = (tq < vung ? tron(tc.nghi, tc.vung, a) : tq < vung + tha ? tron(tc.vung, tc.tha, c) : tron(tc.tha, tc.nghi, d)) + run;
      } else if (tt_ === 'cho' || tt_ === 'can') {
        can = tc.nghi + 1.5 * tho + (tt_ === 'can' ? Math.sin(t * 38) * 2.5 : 0);
      } else if (tt_ === 'keo') {
        // cangDay (lực căng / sức chịu của cần, do cau-ca.js đặt khi người chơi kéo): cần cong và run theo lực căng;
        // không có (người câu giả) thì theo dangKeo
        const cang = this.cangDay ?? (this.dangKeo ? 0.7 : 0.15);
        const run = 1 + 2.2 * Math.max(0, cang - 0.7);
        can = tc.nghi + tc.keo + (this.dangKeo ? Math.sin(t * 30) * 3.5 * run : Math.sin(t * 8) * 1.5 * run);
        cong = Math.min(1.2, 0.3 + cang);
      }
    }
    // bị giật điện (npc-dong.js đặt giatDien = số giây còn run): cả người run ngang, nảy lên (#apDungPx), mặt ngạc nhiên
    if (this.giatDien > 0) this.giatDien = Math.max(0, this.giatDien - dt);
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
    this.#apDungPx(can, cong, hg, keoVe);
  }

  // Cưỡi xe: bánh lăn, nhún theo quãng đường đã đi.
  #lanXe() {
    const xe = this.xe;
    const s = Math.abs(this.scale.x) || 1;
    let quang = 0;
    if (this.viTruoc) quang = Math.hypot(this.x - this.viTruoc.x, this.y - this.viTruoc.y) / s;
    else this.viTruoc = { x: 0, y: 0 };
    if (quang > XE_NHAY) quang = 0; // dịch chuyển (đổi map, tới chỗ bạn) thì không lăn bánh
    this.viTruoc.x = this.x;
    this.viTruoc.y = this.y;
    this.tXe = (this.tXe + quang / CHU_KY_DAP) % 1;
    xe.capNhat(quang, this.tXe);
  }

  // Chọn khung theo trạng thái (đi theo nhịp bước, quăng theo đoạn của THOI_QUANG, kéo đổi 2 khung theo lực), dời cả hình khi giơ
  // cá (nảy) và bị giật điện (run), cần ở điểm nắm tay của khung. Neo chân làm tròn về nửa ô (1 px sprite) để pixel người trùng
  // lưới màn ở s chẵn.
  #apDungPx(gocCan, cong, hg, keoVe) {
    const px = this.px;
    const t = this.tTrangThai;
    const tt_ = this.trangThai;
    let khung = 'dung';
    if (this.xe) khung = 'ngoi';
    else if (tt_ === 'di') khung = px.tuThe.di[Math.floor(this.tDi * NHIP_DI * 4) % 4];
    else if (tt_ === 'nap') khung = 'quang1';
    else if (tt_ === 'quang') {
      const { vung, tha, ve } = THOI_QUANG;
      khung = t < vung ? 'quang1' : t < vung + tha ? 'quang2' : t < vung + tha + ve ? 'quang3' : 'cho';
    } else if (tt_ === 'cho' || tt_ === 'can' || tt_ === 'gioCa') khung = tt_;
    else if (tt_ === 'keo') khung = Math.floor(t / (this.dangKeo ? 0.16 : 0.45)) % 2 ? 'keo2' : 'keo1';
    let ox = 0, oy = 0;
    if (tt_ === 'gioCa' && t < 0.5 && !this.xe) oy = (-3.2 * Math.abs(Math.sin(t * Math.PI * 2))) / px.s;
    if (tt_ === 'can') oy -= Math.abs(Math.sin(t * 38)) > 0.7 ? 1 : 0;
    if (this.giatDien > 0) {
      const g = (performance.now() / 1000) * 70;
      ox += (2.2 * Math.sin(g)) / px.s;
      oy -= (1.6 * Math.abs(Math.sin(g * 0.71))) / px.s;
    }
    this.pxKhung = khung;
    this.pxLech[0] = Math.round(ox);
    this.pxLech[1] = Math.round(oy);
    this.#vePx();
    const can = this.pxCan;
    const tay = px.tay[hg]?.[khung];
    can.visible = gocCan !== null && !!tay;
    if (can.visible) {
      can.position.set((tay[0] + this.pxLech[0]) * px.s, (tay[1] + this.pxLech[1]) * px.s);
      can.rotation = gocCan * DO;
      this.#veCan(can, cong, keoVe);
    }
    // vị trí lat: ngồi xe thì điểm ngồi của khung vào điểm ngồi của xe; rồi làm tròn neo về nửa ô
    let bx = 0, by = 0;
    if (this.xe && !this.xe.anNguoi) {
      const n = px.ngoi[hg];
      bx = this.xe.ngoi.x - n[0] * px.s * this.lat.scale.x;
      by = this.xe.ngoi.y - n[1] * px.s;
    }
    const sc = Math.abs(this.scale.x) || 1;
    const nua = px.s * sc; // nửa ô theo đơn vị của cha
    const wx = this.x + bx * sc, wy = this.y + by * sc;
    this.lat.position.set(bx + (Math.round(wx / nua) * nua - wx) / sc, by + (Math.round(wy / nua) * nua - wy) / sc);
  }

  // Đặt texture, vị trí các sprite theo khung đang hiện (pxKhung, pxLech) và mặt đang hiện.
  #vePx() {
    let i = 0;
    const [lx, ly] = this.pxLech;
    lopPixel(this.px, this.tpVe, this.pxChe, huongVe(this.huong), this.pxKhung, this.matDangHien || 'binh-thuong', (e, gx, gy) => {
      const s = this.pxSp[i++];
      s.texture = e.t;
      s.position.set(lx + gx + e.x, ly + gy + e.y);
      s.visible = true;
    });
    for (; i < this.pxSp.length; i++) this.pxSp[i].visible = false;
  }

  // Vòng nắm tay cầm cần trong toạ độ của tinhCanMin (gốc cần, bán kính 4 px sprite): canh.js xoá cần trong vòng này bằng hình người
  // để nắm tay nằm trên cần (hướng xuống, ngang). null khi không cầm cần.
  vongTay() {
    if (!this.canMa) return null;
    const [a, b, , , tx, ty] = this.canMa;
    return { x: tx, y: ty, r: 4 * (PX_O / 2) * Math.hypot(a, b) };
  }

  // Xoá khỏi lớp mịn (canh.js capNhatLopMin, Canvas2D MIN.g) phần bị người này che: vẽ destination-out mọi sprite đang hiện của
  // người, theo biến đổi tới `trong` (lớp y của cảnh). vong: chỉ xoá trong vòng tròn đó (toạ độ `trong`).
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
    g.imageSmoothingEnabled = false;
    const ve = (sp) => {
      const tex = sp.texture;
      const src = tex?.source?.resource;
      if (!src || !src.width) return;
      // ma trận sprite -> trong, nhân dồn localTransform lên tới trong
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
      g.drawImage(src, f.x, f.y, f.width, f.height, -sp.anchor.x * f.width, -sp.anchor.y * f.height, f.width, f.height);
    };
    for (const sp of this.pxSp) if (sp.visible) ve(sp);
    g.restore();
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
    const can = this.pxCan;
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
