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
// Nhân vật pixel B (nhan-vat/anh/pixel/rig-pixel.json, nhan-vat/cong-cu/dung_pixel.py): khung vẽ sẵn theo hướng x tư thế,
// 2 px sprite mỗi ô map, lọc nearest, vị trí vẽ làm tròn về nửa ô. Người mặc toàn món có bản pixel thì vẽ pixel (5 hướng vẽ
// thật), có món chưa có pixel thì cả người vẽ đường mềm cũ (món chỉ có pixel thì thay bằng món mềm `thayMem`).
import { Assets, Container, Graphics, Point, Rectangle, Sprite, Texture } from './vendor/pixi-8.21.0.min.js';
import { DAI_CAN, DUOI_CAN, layBanVeCan, layContextCan } from './can-cau.js';
import { HUONG_8, huongTheo8, huongVe, laLen, laPhai, laTrai } from './hinh-hoc.js';
import { PX_O } from './hinh-hoc-o.js';

export { HUONG_8, huongTheo8, laLen, laTrai };

// Đường mềm: mảnh hướng chéo uốn từ xuong/len nên vỡ hình (tóc nữ, nón, mặt); vẽ hướng chéo bằng mảnh hướng ngang.
// Đường pixel có 5 hướng vẽ thật nên không dùng hàm này.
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
  const [tex, pixel] = await Promise.all([Assets.load(dsUrl), taiPixel(goc)]);
  rig.anh = (p) => tex[urlManh(p)];
  rig.anhCa = (id) => tex[urlCa(rig.ca[id])];
  for (const t of Object.values(tex)) {
    t.source.scaleMode = 'linear';
    t.source.autoGenerateMipmaps = true; // mipmap tạo khi đưa lên GPU lần đầu
  }
  rig.pixel = pixel;
  // món chỉ có bản pixel (bộ Luffy) vào tủ đồ cùng các món mềm
  if (pixel) for (const o of O_DO) for (const m of pixel.tuDo[o] || []) if (!rig.tuDo[o].some((x) => x.id === m.id)) rig.tuDo[o].push(m);
  rig.coMon = (o, id) => !!(rig.huong.xuong.do[o]?.[id] || pixel?.do[o]?.[id]);
  return rig;
}

// rig-pixel.json và atlas từng món (cùng thư mục pixel/ cạnh rig.json); không có thì null (game chạy đường mềm).
// Mỗi món: khung[khoá] = [x, y, w, h, ox, oy] (ô trong atlas, góc so với neo chân hoặc góc đầu) -> tex[khoá] = { t, x, y }.
async function taiPixel(goc) {
  let px;
  try {
    const r = await fetch(new URL('pixel/rig-pixel.json', goc), { cache: 'no-cache' });
    if (!r.ok) return null;
    px = await r.json();
  } catch {
    return null;
  }
  const g = new URL('pixel/', goc);
  const muc = [px.than, px['dau-troc'], px['mat-nam'], px['mat-nu'], ...O_DO.flatMap((o) => Object.values(px.do[o]))];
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

// Bộ đồ có vẽ được bằng pixel không: mọi ô (trừ ô bị món pixel khác che, nón để trống được) có bản pixel. Trả về Map ô bị che -> id.
function chePixel(px, tp) {
  if (!px) return null;
  const che = new Map();
  for (const o of O_DO) for (const c of (tp[o] && px.do[o][tp[o]]?.che) || []) che.set(c, tp[o]);
  for (const o of O_DO) {
    if (che.has(o)) continue;
    if (!tp[o]) {
      if (o === 'non') continue;
      return null;
    }
    if (!px.do[o][tp[o]]) return null;
  }
  return che;
}

// Bộ đồ để vẽ pixel khi người đó luôn vẽ pixel: món chưa có bản pixel tạm thay bằng món pixel cùng ô (`thayPixel`; tóc theo giới
// nếu biết, không thì theo kiểu tóc; nón bỏ trống). Chỉ đổi lúc vẽ, bản lưu giữ nguyên.
function tpPixel(px, tp, gioi) {
  const ra = {};
  for (const o of O_DO) {
    const id = tp[o];
    const t = px.thayPixel[o];
    if (!id || px.do[o][id]) ra[o] = id || null;
    else if (o === 'toc') ra[o] = gioi ? (gioi === 'nu' ? 'toc-duoi-ngua' : 'toc-ngan') : t[id] || t['*'];
    else ra[o] = t;
  }
  if (!ra.toc) ra.toc = gioi === 'nu' ? 'toc-duoi-ngua' : 'toc-ngan';
  return ra;
}

// Các lớp của một khung pixel theo thứ tự vẽ, gọi dat(mục tex, gx, gy) (gx, gy: góc đầu hoặc 0, px sprite so với neo): thân, quần,
// áo, dép, đồ ô nón vẽ trên thân (khăn quàng cổ, `than`); đầu trọc, mặt, tóc (bản cắt theo nón nếu có), nón; cuối cùng phần thân
// vẽ trước đầu (nắm tay trước mặt, khoá "/t"). Dùng chung cho game (NhanVat) và ảnh GUI (anhPixel).
const O_THAN = ['quan', 'ao', 'dep', 'non'];
function lopPixel(px, tp, che, hg, khung, mat, dat) {
  const k = `${hg}/${khung}`;
  const than = (i) => (i < 0 ? px.than : (!che.has(O_THAN[i]) && tp[O_THAN[i]] && px.do[O_THAN[i]][tp[O_THAN[i]]]) || null);
  for (let i = -1; i < O_THAN.length; i++) {
    const e = than(i)?.tex[k];
    if (e) dat(e, 0, 0);
  }
  const [gx, gy] = px.dau[hg][khung];
  if (!(tp.non && px.do.non[tp.non]?.anDau)) dat(px['dau-troc'].tex[hg], gx, gy); // mũ trùm kín (anDau) thay cả đầu
  const toc = !che.has('toc') && tp.toc && px.do.toc[tp.toc];
  const m = !che.has('mat') && px[`mat-${toc?.mat || 'nam'}`]?.tex[`${hg}/${mat}`];
  if (m) dat(m, gx, gy);
  const t = toc && (toc.tex[`${hg}@${tp.non}`] || toc.tex[hg]);
  if (t) dat(t, gx, gy);
  const n = tp.non && px.do.non[tp.non]?.tex[hg];
  if (n) dat(n, gx, gy);
  for (let i = -1; i < O_THAN.length; i++) {
    const e = than(i)?.tex[`${k}/t`];
    if (e) dat(e, 0, 0);
  }
}

// Ảnh GUI của bộ đồ vẽ bằng pixel (khung đứng): { cv (canvas 1 px = 1 px sprite), ax, ay (neo trong cv), lat } hoặc null nếu bộ
// đồ chưa vẽ được bằng pixel.
export function anhPixel(rig, tp, huong = 'xuong', mat = 'binh-thuong') {
  const px = rig.pixel;
  const che = chePixel(px, tp);
  if (!che) return null;
  const hg = huongVe(huong);
  const cv = document.createElement('canvas');
  cv.width = 200; // đủ vùng cắt "toan" của GUI (±88 x, -172..16 y px sprite quanh neo)
  cv.height = 200;
  const ax = 100, ay = 180;
  const g = cv.getContext('2d');
  lopPixel(px, tp, che, hg, 'dung', mat, (e, gx, gy) => {
    const f = e.t.frame;
    g.drawImage(e.t.source.resource, f.x, f.y, f.width, f.height, ax + gx + e.x, ay + gy + e.y, f.width, f.height);
  });
  return { cv, ax, ay, lat: laPhai(huong) };
}

// Lọc atlas pixel theo cỡ hiện: mỗi px sprite từ 1 px thiết bị trở lên thì nearest (sắc), nhỏ hơn (góc nhìn Xa ở s = 1: nửa px) thì
// tuyến tính để co đều thay vì rụng mất nửa số pixel. canh.js gọi khi đổi hệ số s.
export function locPixel(rig, pxThietBiMoiPx) {
  const px = rig.pixel;
  if (!px) return;
  const kieu = pxThietBiMoiPx >= 1 - 1e-6 ? 'nearest' : 'linear';
  for (const m of [px.than, px['dau-troc'], px['mat-nam'], px['mat-nu'], ...O_DO.flatMap((o) => Object.values(px.do[o]))]) {
    const s = Object.values(m.tex)[0]?.t.source;
    if (s && s.scaleMode !== kieu) s.scaleMode = kieu;
  }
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
  // luonPixel: người chơi, người thật khác, người câu giả luôn vẽ pixel (món chưa có pixel tạm thay khi vẽ); NPC thì vẽ pixel chỉ khi
  // mọi món có bản pixel. gioi ('nam' | 'nu', đặt trước datTrangPhuc nếu biết): chọn tóc thay.
  constructor(rig, trangPhuc, { luonPixel = false, gioi = null } = {}) {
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
    // đường pixel: pxGoc (trong lat, đơn vị rig) chứa pxHinh (phóng px.s: 1 đơn vị = 1 px sprite, 14 sprite dùng lại) và nút cần
    // pxCan; pxChe: Map ô bị che khi đang vẽ pixel, null khi vẽ đường mềm; tpVe: bộ đồ đang vẽ pixel (đã thay món chưa có pixel)
    this.luonPixel = luonPixel && !!rig.pixel;
    this.gioi = gioi;
    this.pxChe = null;
    this.tpVe = null;
    this.pxKhung = 'dung';
    this.pxLech = [0, 0];
    if (rig.pixel) {
      this.pxGoc = new Container();
      this.pxHinh = new Container();
      this.pxHinh.scale.set(rig.pixel.s);
      this.pxSp = Array.from({ length: 14 }, () => this.pxHinh.addChild(new Sprite()));
      this.pxCan = new Graphics();
      this.pxGoc.addChild(this.pxHinh, this.pxCan);
    }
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
    this.lat.addChild(this.pxChe ? this.pxGoc : this.#b.goc);
    this.lat.scale.x = laPhai(this.huong) ? -1 : 1;
    if (this.xe) {
      this.xe.datHuong(this.huong);
      this.children[0].width = 2 * this.xe.bong.rx;
      this.children[0].height = 2 * this.xe.bong.ry;
    }
    if (this.pxChe) {
      // cần sau người khi quay lên (trang không có lớp mịn; trong game canh.js xếp cần ở lớp mịn)
      this.pxGoc.setChildIndex(this.pxCan, laLen(this.huong) ? 0 : 1);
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
    return this.pxChe || this.#b.che;
  }

  // id món mềm để vẽ ô o (món chỉ có bản pixel thì lấy món mềm thay thế)
  #idMem(b, o) {
    const id = this.trangPhuc[o];
    return id && (b.h.do[o][id] ? id : this.rig.pixel?.thayMem?.[id] || null);
  }

  // Dựng lại lớp đồ trên mọi xương của cả 3 hướng để xoay người không lệch đồ. Ô bị che thì tắt lớp nhưng
  // vẫn nhớ món đang chọn, cởi món che ra là hiện lại. Rồi chọn đường vẽ: pixel nếu mọi món có bản pixel.
  #veDo() {
    for (const b of Object.values(this.bo)) {
      const mon = Object.fromEntries(O_DO.map((o) => [o, this.#idMem(b, o) && b.h.do[o][this.#idMem(b, o)]]));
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
    const truoc = !!this.pxChe;
    const tpVe = this.luonPixel ? tpPixel(this.rig.pixel, this.trangPhuc, this.gioi) : this.trangPhuc;
    this.pxChe = chePixel(this.rig.pixel, tpVe);
    this.tpVe = tpVe;
    if (truoc !== !!this.pxChe && this.bo) this.#hienHuong();
    this.matDangHien = null;
    this.#doiMat();
  }

  #catToc(b) {
    const toc = b.xuong.dau.lop.toc;
    if (!toc) return;
    const non = this.#idMem(b, 'non') && b.h.do.non[this.#idMem(b, 'non')];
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
    const k = tam || this.matChon || this.matTuDong;
    if (k === this.matDangHien) return;
    this.matDangHien = k;
    if (this.pxChe) return this.#vePx();
    const b = this.#b;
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

  get #canNut() {
    return this.pxChe ? this.pxCan : this.#b.can;
  }

  // Ngọn cần trong hệ toạ độ của `trong`; null khi đang cất cần.
  ngonCan(trong) {
    const can = this.#canNut;
    if (!can.visible || !can.ngon) return null;
    return trong.toLocal(can.toGlobal(can.ngon));
  }

  // Đỉnh đầu (đỉnh nón hoặc đỉnh tóc nếu có) trong hệ toạ độ của `trong`, để đặt bong bóng thoại; xe ẩn người lái thì lấy nóc xe.
  dinhDau(trong) {
    if (this.xe?.anNguoi) return trong.toLocal(this.toGlobal(this.xe.dinh));
    if (this.pxChe) {
      const px = this.rig.pixel;
      const hg = huongVe(this.huong);
      const tp = this.tpVe;
      const non = tp.non && px.do.non[tp.non];
      const toc = !this.pxChe.has('toc') && tp.toc && px.do.toc[tp.toc];
      const y = Math.min(px.dinhDau[hg], non?.dinh ? non.dinh[hg] : Infinity, toc ? toc.dinh[hg] : Infinity);
      return trong.toLocal(this.pxHinh.toGlobal({ x: this.pxLech[0], y: px.dau[hg][this.pxKhung][1] + y + this.pxLech[1] }));
    }
    const b = this.#b;
    const non = this.#idMem(b, 'non') && b.h.do.non[this.#idMem(b, 'non')];
    const toc = !b.che.has('toc') && this.trangPhuc.toc && b.h.do.toc[this.trangPhuc.toc];
    const y = Math.min(b.h.dinhDau[1], non ? non.dinh : toc ? toc.dinh : Infinity);
    return trong.toLocal(b.xuong.dau.toGlobal({ x: b.h.dinhDau[0] - b.kd.x, y: y - b.kd.y }));
  }

  capNhat(dt, keoVe) {
    this.tTrangThai += dt;
    const t = this.tTrangThai;
    const hg = this.pxChe ? huongVe(this.huong) : huongVeNv(this.huong);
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
    if (this.pxChe) this.#apDungPx(tt, hg, keoVe);
    else this.#apDung(tt, hg, keoVe);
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
    if (xe.anNguoi || this.pxChe) return; // pixel: khung ngồi đặt ở #apDungPx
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

  // Đường pixel: chọn khung theo trạng thái (đi theo nhịp bước, quăng theo đoạn của THOI_QUANG, kéo đổi 2 khung theo lực), dời cả
  // hình khi giơ cá (nảy) và bị giật điện (run), cần ở điểm nắm tay của khung, góc cần như đường mềm (TU_THE_CAN theo hướng vẽ thật).
  // Neo chân làm tròn về nửa ô (1 px sprite) để pixel người trùng lưới màn ở s chẵn.
  #apDungPx(tt, hg, keoVe) {
    const px = this.rig.pixel;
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
    can.visible = tt.can !== null && !!tay;
    if (can.visible) {
      can.position.set((tay[0] + this.pxLech[0]) * px.s, (tay[1] + this.pxLech[1]) * px.s);
      can.rotation = tt.can * DO;
      this.#veCan(can, tt.cong, keoVe);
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

  // Đặt texture, vị trí các sprite theo khung pixel đang hiện (pxKhung, pxLech) và mặt đang hiện.
  #vePx() {
    if (!this.pxChe) return;
    let i = 0;
    const [lx, ly] = this.pxLech;
    lopPixel(this.rig.pixel, this.tpVe, this.pxChe, huongVe(this.huong), this.pxKhung, this.matDangHien || 'binh-thuong', (e, gx, gy) => {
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
  // người (pixel hay mềm), theo biến đổi tới `trong` (lớp y của cảnh). vong: chỉ xoá trong vòng tròn đó (toạ độ `trong`).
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
    g.imageSmoothingEnabled = !this.pxChe;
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
    if (this.pxChe) {
      for (const sp of this.pxSp) if (sp.visible) ve(sp);
    } else {
      const di = (n) => {
        for (const c of n.children) {
          if (!c.visible) continue;
          if (c instanceof Sprite) ve(c);
          else di(c);
        }
      };
      di(this.#b.goc);
    }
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
    const can = this.#canNut;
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
