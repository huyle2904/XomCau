// Trang duyệt sinh vật: vẽ cả bảng lên một canvas PixiJS ở DPR 1 rồi xuất thẳng canvas ra PNG.
// Danh sách sinh vật đọc từ sinh-vat/du-lieu.json (cùng file game dùng). Ảnh lấy từ đúng file game dùng: sinh-vat/anh/x1,
// bong (bản GUI) và nhan-vat/anh/rig.json (bản mềm trong cảnh, giơ trên đầu nhân vật rig cao 100 px). Chạy lại
// python sinh-vat/cong-cu/xuat_sinh_vat.py và python nhan-vat/cong-cu/nhan_vat_manh.py rồi tải lại trang là thấy bản mới.
// Tham số URL: xem (bang | x1 | canh), nhom (số đợt trong DOT | tat-ca; mặc định đợt mới nhất), cu (1 = kèm con cũ),
// nen (co | da). Nút nhóm cho đợt chưa có trong HTML được thêm từ DOT.
import { Application, Assets, Container, Graphics, Rectangle, Sprite, Text, Texture } from '../../game/vendor/pixi-8.21.0.min.js';
import { NhanVat, taiRig } from '../../game/rig-nhan-vat.js';
import { HIEM } from '../../game/bac-hiem.js';
import { TEN_MAP, taiDuLieu } from '../../game/du-lieu.js';

const DOT = {
  0: 'Con cũ (để so)',
  1: 'Đợt 1: 10 con cho 3 map đầu',
  2: 'Đợt 2: 20 con ý tưởng mới',
  3: 'Đợt 3: 10 loài có thật',
  4: 'Đợt 4: 3 con Phố Cầu Son',
  5: 'Đợt 5: 10 con Đồi Thông Thác Bạc',
  6: 'Đợt 6: 6 con lễ hội',
  7: 'Đợt 7: 2 con khe nứt mới',
  8: 'Đợt 8: 19 sinh vật và 25 rác mới',
  9: 'Đợt 9: 12 loài có thật và 9 con khe nứt mở rộng lần 2',
};
const { sinhVat } = await taiDuLieu();
const SINH_VAT = Object.entries(sinhVat).map(([id, s]) => ({ id, ...s })); // dot 0 = con cũ có sẵn, chỉ để xếp cạnh mà so
const ANH = '../anh/'; // sinh-vat/anh/: x1, bong, canh
const PHIEN = Date.now(); // tránh ảnh cũ trong bộ nhớ đệm sau khi xuất lại
const MAU = { nen: 0xf0e6d2, giay: 0xf6e7c8, vien: 0x2a1a14, goDam: 0x6b4028, chuNhat: 0x6b5443, moi: 0xfff6dc };
const FONT_TD = "'Baloo 2', system-ui, sans-serif";
const FONT_CHU = "'Be Vietnam Pro', system-ui, sans-serif";
const CANH = { w: 170, h: 215 }; // ô cảnh: người cao 100 px giơ cá trên đầu
const KHUNG_NEN = { co: new Rectangle(60, 420, CANH.w, CANH.h), da: new Rectangle(742, 700, CANH.w, CANH.h) };

const q = new URLSearchParams(location.search);
const CAC_DOT = Object.keys(DOT).filter((k) => k !== '0');
const chon = {
  xem: ['bang', 'x1', 'canh'].includes(q.get('xem')) ? q.get('xem') : 'bang',
  nhom: [...CAC_DOT, 'tat-ca'].includes(q.get('nhom')) ? q.get('nhom') : CAC_DOT[CAC_DOT.length - 1],
  cu: q.get('cu') !== '0',
  nen: q.get('nen') === 'da' ? 'da' : 'co',
};

window.loi = [];
window.addEventListener('error', (e) => window.loi.push(String(e.message)));
window.addEventListener('unhandledrejection', (e) => window.loi.push(String(e.reason)));
const trangThai = document.getElementById('trang-thai');
for (const k of CAC_DOT) {
  if (document.querySelector(`[data-nhom="${k}"]`)) continue;
  const b = document.createElement('button');
  b.className = 'chip';
  b.dataset.nhom = k;
  b.textContent = `Đợt ${k} (${SINH_VAT.filter((s) => String(s.dot) === k).length})`;
  const dau = document.querySelector('[data-nhom]');
  dau.parentNode.insertBefore(b, dau);
}
document.querySelector('[data-nhom="tat-ca"]').textContent = `Tất cả (${SINH_VAT.filter((s) => s.dot).length})`;

const app = new Application();
await app.init({ width: 400, height: 200, background: MAU.nen, antialias: true, resolution: 1 });
document.getElementById('san').appendChild(app.canvas);
await Promise.race([
  Promise.all([document.fonts.load(`800 20px ${FONT_TD}`), document.fonts.load(`600 12px ${FONT_CHU}`), document.fonts.load(`700 12px ${FONT_CHU}`)]),
  new Promise((r) => setTimeout(r, 4000)),
]);
const [rig, texNen] = await Promise.all([taiRig(`../../nhan-vat/anh/rig.json?v=${PHIEN}`, `${ANH}canh/`), Assets.load('../../tai-lieu/anh-chuan/nen-avatar-style-goc.webp')]);

// x1 và bóng của mọi con trong danh sách; con chưa xuất thì để null và vẽ ô "chưa có"
async function taiNearest(url) {
  try {
    const t = await Assets.load(url);
    t.source.scaleMode = 'nearest';
    return t;
  } catch {
    return null;
  }
}
const anh = {};
await Promise.all(SINH_VAT.map(async (s) => {
  const [x1, bong] = await Promise.all([taiNearest(`${ANH}x1/${s.id}.png?v=${PHIEN}`), taiNearest(`${ANH}bong/${s.id}.png?v=${PHIEN}`)]);
  anh[s.id] = { x1, bong };
}));

// ---------- mảnh vẽ ----------
function chu(text, { co = 12, dam = 600, mau = MAU.vien, font = FONT_CHU, rong = 0, vien = 0 } = {}) {
  return new Text({
    text,
    style: {
      fontFamily: font, fontSize: co, fontWeight: String(dam), fill: mau, lineHeight: Math.round(co * 1.35),
      wordWrap: rong > 0, wordWrapWidth: rong, breakWords: true,
      ...(vien ? { stroke: { color: MAU.vien, width: vien, join: 'round' } } : {}),
    },
    resolution: 1,
  });
}

function dat(cha, con, x, y) {
  con.position.set(Math.round(x), Math.round(y));
  cha.addChild(con);
  return con;
}

function khung(w, h, mau = MAU.giay) {
  return new Graphics().roundRect(1, 1, w - 2, h - 2, 5).fill({ color: mau }).stroke({ width: 2, color: MAU.vien });
}

function nhanHiem(hiem) {
  const ten = HIEM[hiem];
  const mau = getComputedStyle(document.documentElement).getPropertyValue(`--r-${hiem}`).trim(); // màu bậc ở game/tokens.css
  const c = new Container();
  const t = chu(ten, { co: 11, dam: 700, font: FONT_TD });
  c.addChild(new Graphics().roundRect(0, 0, t.width + 14, 19, 9.5).fill({ color: mau }).stroke({ width: 2, color: MAU.vien }));
  dat(c, t, 7, 2);
  return c;
}

function trong(x, y, w, h) {
  const c = new Container();
  dat(c, chu('chưa có', { co: 11, mau: MAU.chuNhat }), x + w / 2 - 20, y + h / 2 - 8);
  return c;
}

// Sprite pixel phóng nguyên lần, căn giữa trong hộp w x h (gói trong Container để `dat` dời cả hộp mà không mất căn giữa)
function pixel(tex, k, w, h) {
  const c = new Container();
  const s = new Sprite(tex);
  s.scale.set(k);
  s.position.set(Math.round((w - tex.width * k) / 2), Math.round((h - tex.height * k) / 2));
  c.addChild(s);
  return c;
}

// Người cao 100 px giơ cá trên đầu, đúng như lúc câu được trong game; nền là một góc của nền chuẩn
function oCanh(id) {
  const c = new Container();
  c.addChild(new Sprite(new Texture({ source: texNen.source, frame: KHUNG_NEN[chon.nen] })));
  const mask = new Graphics().rect(0, 0, CANH.w, CANH.h).fill(0xffffff);
  c.addChild(mask);
  c.mask = mask;
  const nv = new NhanVat(rig, rig.macDinh.nam);
  nv.position.set(CANH.w / 2, CANH.h - 28);
  nv.datHuong('xuong');
  nv.batDau('gioCa');
  for (let t = 0; t < 0.7; t += 0.02) nv.capNhat(0.02);
  c.addChild(nv);
  const anhCa = rig.ca[id] ? rig.anhCa(id) : null;
  if (anhCa) {
    const s = new Sprite(anhCa);
    s.anchor.set(0.5, 1);
    s.scale.set(rig.ca[id].rong / anhCa.width); // ảnh mềm độ phân giải cao, co về đúng rộng trong cảnh (px thế giới)
    const dinh = nv.dinhDau(c);
    s.position.set(CANH.w / 2, dinh.y + 3);
    c.addChild(s);
  } else {
    dat(c, chu('chưa có bản mềm', { co: 11, dam: 700, mau: 0xffffff, vien: 3 }), 30, 10);
  }
  return c;
}

// tên và cm lấy từ sinh-vat/du-lieu.json (rác không có cm)
const tenCua = (s) => s.ten;
const cmCua = (s) => (s.cm?.[1] ? `${s.cm[0]}-${s.cm[1]} cm` : 'rác');

function danhSach() {
  const dot = chon.nhom === 'tat-ca' ? CAC_DOT.map(Number) : [Number(chon.nhom)];
  return SINH_VAT.filter((s) => dot.includes(s.dot) || (chon.cu && s.dot === 0));
}

function tieuDe(goc, w, ds, phu) {
  const nhom = chon.nhom === 'tat-ca' ? `Đợt ${CAC_DOT.join(', ')}` : `Đợt ${chon.nhom}`;
  dat(goc, chu(`Duyệt sinh vật · ${nhom}: ${ds.filter((s) => s.dot).length} con mới${chon.cu ? ', xếp cạnh con cũ' : ''}`, { co: 26, dam: 800, font: FONT_TD, mau: MAU.goDam }), 20, 12);
  const gio = new Date().toLocaleString('vi-VN');
  dat(goc, chu(`${phu} Xuất lúc ${gio}.`, { co: 12, mau: MAU.chuNhat, rong: w - 40 }), 20, 50);
}

// ---------- ba kiểu xem ----------
const BANG = { hang: 228, dau: 112, cot: [20, 262, 352, 632, 912, 1098], rong: 1420 };

function veBang(goc, ds) {
  const { hang, dau, cot, rong } = BANG;
  const cao = dau + ds.length * hang + 20;
  goc.addChild(new Graphics().rect(0, 0, rong, cao).fill({ color: MAU.nen }));
  tieuDe(goc, rong, ds, 'x1: pixelize với bảng màu chung, viền 1 px #2A1A14. x4: phóng NEAREST. Bóng: một màu #16262C cho mục chưa mở. Bản mềm: thu nhỏ khớp nền, giơ trên đầu người cao 100 px (cỡ thật, không phóng).');
  ['Tên, độ hiếm, map', 'x1 cỡ thật', 'x1 phóng x4 (GUI)', 'Bóng chưa mở x4', 'Trong cảnh (cỡ thật)', 'Hành vi, câu meme, giá'].forEach((t, i) => dat(goc, chu(t, { co: 13, dam: 800, font: FONT_TD, mau: MAU.goDam }), cot[i], dau - 22));
  ds.forEach((s, i) => {
    const y = dau + i * hang;
    if (s.dot) goc.addChild(new Graphics().rect(0, y, rong, hang).fill({ color: MAU.moi }));
    goc.addChild(new Graphics().rect(16, y, rong - 32, 2).fill({ color: 0xe8d2a6 }));
    const a = anh[s.id];
    dat(goc, chu(tenCua(s), { co: 19, dam: 800, font: FONT_TD, rong: 235 }), cot[0], y + 16);
    dat(goc, chu(`${s.id}\n${TEN_MAP[s.map] || s.noi} · ${cmCua(s)}`, { co: 11, mau: MAU.chuNhat }), cot[0], y + 46);
    const chip = dat(goc, nhanHiem(s.hiem), cot[0], y + 84);
    dat(goc, chu(s.dot ? `MỚI · đợt ${s.dot}` : 'cũ', { co: 11, dam: 700, font: FONT_TD, mau: s.dot ? 0xb4561a : MAU.chuNhat }), cot[0] + chip.width + 8, y + 86);
    // x1 cỡ thật
    if (a.x1) {
      dat(goc, pixel(a.x1, 1, 80, 120), cot[1], y + 54);
      dat(goc, chu(`${a.x1.width}x${a.x1.height} px`, { co: 11, mau: MAU.chuNhat }), cot[1] + 2, y + 114 + Math.ceil(a.x1.height / 2) + 6);
    } else goc.addChild(trong(cot[1], y + 54, 80, 120));
    // x4 và bóng trên khung giấy như sổ cá
    for (const [x, tex] of [[cot[2], a.x1], [cot[3], a.bong]]) {
      const o = dat(goc, new Container(), x, y + 22);
      o.addChild(khung(268, 184));
      o.addChild(tex ? pixel(tex, 4, 268, 184) : trong(0, 0, 268, 184));
    }
    dat(goc, oCanh(s.id), cot[4], y + 6);
    if (s.dot) {
      const gia = `${s.gia.toLocaleString('vi-VN')} xu`;
      dat(goc, chu(`Hành vi: ${s.hanhVi}`, { co: 12, rong: 300 }), cot[5], y + 22);
      dat(goc, chu(`“${s.meme}”`, { co: 12, dam: 700, mau: MAU.goDam, rong: 300 }), cot[5], y + 92);
      dat(goc, chu(`Giá đề xuất: ${gia}`, { co: 12, mau: MAU.chuNhat }), cot[5], y + 168);
    } else dat(goc, chu('Con có sẵn, chỉ để so phong cách.', { co: 12, mau: MAU.chuNhat, rong: 300 }), cot[5], y + 22);
  });
  return [rong, cao];
}

function veX1(goc, ds) {
  const cao1 = Math.max(...ds.map((s) => anh[s.id].x1?.height || 24)) + 10; // dải x1 vừa con cao nhất
  const cot = 8, o = { w: 168, h: cao1 * 3 + 44 }, dau = 92;
  const rong = 24 + cot * o.w, cao = dau + Math.ceil(ds.length / cot) * o.h + 16;
  goc.addChild(new Graphics().rect(0, 0, rong, cao).fill({ color: MAU.nen }));
  tieuDe(goc, rong, ds, 'Mỗi ô: x1 cỡ thật (trên) và phóng x2 (dưới), nền giấy như sổ cá. Con nào nhìn cỡ thật không đọc ra là gì thì phải sinh lại.');
  ds.forEach((s, i) => {
    const x = 12 + (i % cot) * o.w, y = dau + Math.floor(i / cot) * o.h;
    const c = dat(goc, new Container(), x, y);
    c.addChild(khung(o.w - 8, o.h - 10, s.dot ? MAU.moi : MAU.giay));
    const a = anh[s.id];
    if (a.x1) {
      dat(c, pixel(a.x1, 1, o.w - 8, cao1), 0, 4);
      dat(c, pixel(a.x1, 2, o.w - 8, cao1 * 2), 0, cao1 + 4);
    } else c.addChild(trong(0, 4, o.w - 8, cao1 * 3));
    const t = chu(tenCua(s), { co: 12, dam: 800, font: FONT_TD, rong: o.w - 20 });
    dat(c, t, Math.max(6, (o.w - 8 - t.width) / 2), o.h - 42);
  });
  return [rong, cao];
}

function veCanh(goc, ds) {
  const cot = 5, k = 2, dau = 92;
  const ow = CANH.w * k, oh = CANH.h * k;
  const rong = 24 + cot * (ow + 8), cao = dau + Math.ceil(ds.length / cot) * (oh + 8) + 16;
  goc.addChild(new Graphics().rect(0, 0, rong, cao).fill({ color: MAU.nen }));
  tieuDe(goc, rong, ds, 'Bản mềm trong cảnh, giơ trên đầu nhân vật rig cao 100 px, phóng x2. Cá thường rộng 40-60 px trên nền, con Quý trở lên to hơn cho đáng khoe.');
  ds.forEach((s, i) => {
    const x = 12 + (i % cot) * (ow + 8), y = dau + Math.floor(i / cot) * (oh + 8);
    const c = dat(goc, oCanh(s.id), x, y);
    c.scale.set(k);
    const w = rig.ca[s.id] ? ` · rộng ${rig.ca[s.id].rong} px` : '';
    dat(goc, chu(`${tenCua(s)}${s.dot ? '' : ' (cũ)'}${w}`, { co: 15, dam: 800, font: FONT_TD, mau: 0xfff6e0, vien: 4 }), x + 8, y + oh - 26);
  });
  return [rong, cao];
}

// ---------- dựng, điều khiển, xuất ----------
function ve() {
  window.ready = false;
  for (const c of app.stage.removeChildren()) c.destroy({ children: true });
  const ds = danhSach();
  const goc = new Container();
  const [w, h] = { bang: veBang, x1: veX1, canh: veCanh }[chon.xem](goc, ds);
  app.renderer.resize(w, h);
  app.stage.addChild(goc);
  app.render();
  const thieu = ds.filter((s) => !anh[s.id].x1 || !rig.ca[s.id]).map((s) => s.id);
  trangThai.textContent = `${ds.length} mục · canvas ${w}x${h} px (DPR 1)${thieu.length ? ` · chưa có: ${thieu.join(', ')}` : ''}`;
  for (const b of document.querySelectorAll('[data-nhom]')) b.classList.toggle('bat', b.dataset.nhom === chon.nhom);
  for (const b of document.querySelectorAll('[data-xem]')) b.classList.toggle('bat', b.dataset.xem === chon.xem);
  for (const b of document.querySelectorAll('[data-nen]')) b.classList.toggle('bat', b.dataset.nen === chon.nen);
  document.querySelector('[data-cu]').classList.toggle('bat', chon.cu);
  history.replaceState(null, '', `?xem=${chon.xem}&nhom=${chon.nhom}&cu=${chon.cu ? 1 : 0}&nen=${chon.nen}`);
  window.ready = true;
}

const khungXuat = () => ({ target: app.stage, frame: new Rectangle(0, 0, app.screen.width, app.screen.height), resolution: 1 });
window.xuatPng = () => app.renderer.extract.base64(khungXuat()); // cho script kiểm tra

document.getElementById('xuat').addEventListener('click', () => {
  app.renderer.extract.canvas(khungXuat()).toBlob((b) => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(b);
    a.download = `sinh-vat-${chon.xem}-${chon.nhom}${chon.cu ? '-so-cu' : ''}.png`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }, 'image/png');
});
for (const b of document.querySelectorAll('[data-nhom]')) b.addEventListener('click', () => { chon.nhom = b.dataset.nhom; ve(); });
for (const b of document.querySelectorAll('[data-xem]')) b.addEventListener('click', () => { chon.xem = b.dataset.xem; ve(); });
for (const b of document.querySelectorAll('[data-nen]')) b.addEventListener('click', () => { chon.nen = b.dataset.nen; ve(); });
document.querySelector('[data-cu]').addEventListener('click', () => { chon.cu = !chon.cu; ve(); });
ve();
