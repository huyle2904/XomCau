// Trang thử nhân vật ghép mảnh trên nền ao làng: đi 8 hướng trên lối đá, câu cá, đổi nón, đổi biểu cảm.
import { Application, Assets, Container, Graphics, Sprite, TextureStyle, UPDATE_PRIORITY } from '../../game/vendor/pixi-8.21.0.min.js';
import { MOC_THA_PHAO, NhanVat, huongTheo8, laLen, laTrai, taiRig } from '../../game/rig-nhan-vat.js';
import * as RigMod from '../../game/rig-nhan-vat.js'; // TUY_CHON lấy qua namespace để bản rig cũ trong cache trình duyệt không làm hỏng trang

const W = 1672;
const H = 941;

// Nền là pixel art (1 pixel nghệ thuật = HS = 2 px thế giới), nhân vật và cá là diễn viên mềm (lọc tuyến tính có mipmap).
// Nền mở rộng: khung chính 1672x941 (toạ độ thế giới 0..W, 0..H) ở giữa, quanh nó là cảnh nối tiếp (toạ độ âm và vượt W, H).
// Ảnh nền nhan-vat/xem/nen-ao-lang-pixel-rong.webp dựng từ tai-lieu/anh-chuan/nen-avatar-style-goc.webp (không còn script dựng lại).
const NEN = 'nen-ao-lang-pixel-rong.webp';
const MAU_NGOAI = '#3a9a40'; // cỏ đậm: tô phần ngoài cùng nếu khung trình duyệt dài hơn cả nền mở rộng
const RIG = '../anh/rig.json';
const GOC_CA = '../../sinh-vat/anh/canh/'; // ảnh cá trong cảnh

// Lối đá quanh ao, tính theo điểm chân nhân vật (đo trên nen-avatar-style-goc.webp).
const BANG = {
  tren: { x0: 262, x1: 1416, y0: 252, y1: 280 },
  duoi: { x0: 262, x1: 1416, y0: 752, y1: 790 },
  trai: { x0: 258, x1: 298, y0: 252, y1: 790 },
  phai: { x0: 1382, x1: 1422, y0: 252, y1: 790 },
};
const VONG = [[278, 266], [1402, 266], [1402, 772], [278, 772]]; // đường giữa lối đá, theo chiều kim đồng hồ
const NUOC = { x0: 345, x1: 1335, y0: 322, y1: 704 }; // vùng thả phao
const MEP = { tren: 276, duoi: 760, trai: 292, phai: 1388 }; // đứng sát bờ để câu
const HUONG_RA_NUOC = { tren: 'xuong', duoi: 'len', trai: 'phai', phai: 'trai' };
const TOC_DO = RigMod.TOC_DO; // px/giây, dùng chung mọi trang (rig-nhan-vat.js)
const TAM_XA = 260; // px: quăng xa nhất
const CUA_SO_GIAT = 1.1; // giây để bấm giật khi cá cắn
const LA_SEN = [{ x: 410, y: 375, r: 68 }, { x: 1272, y: 670, r: 64 }]; // cụm lá sen vẽ sẵn trên nền: phao không rơi lên đó

const kep = (v, a, b) => Math.max(a, Math.min(b, v));
const ngauNhien = (a, b) => a + Math.random() * (b - a);

// ---------- dựng cảnh ----------
// Nền giữ hạt (pixel): texture nền nearest; mảnh nhân vật, cá do taiRig đặt lọc tuyến tính có mipmap. App không antialias.
TextureStyle.defaultOptions.scaleMode = 'nearest';
const [texNen, rig] = await Promise.all([Assets.load(NEN), taiRig(RIG, GOC_CA)]);

// Vẽ theo lưới pixel của nền: 1 pixel nghệ thuật = HS px thế giới. Khung chính SW x SH pixel nghệ thuật; canvas (cw x ch
// pixel nghệ thuật) x n, n = ceil(px thiết bị mỗi pixel nghệ thuật) nên canvas có ít nhất độ phân giải thiết bị: nền là
// khối n x n đều nhau, nhân vật mềm vẽ mịn ở độ phân giải đó; canvas được kéo về cỡ phủ kín khung trình duyệt (datCoKhung).
const HS = 2;
const SW = Math.round(W / HS);
const SH = Math.round(H / HS);
const chan = (v) => HS * Math.round(v / HS); // về lưới nghệ thuật của nền: bội số của HS px thế giới

const khung = document.getElementById('khung'); // phủ kín khung trình duyệt; lớp HTML (tiêu đề, tủ đồ, gợi ý, nút) bám mép khung này
const san = document.getElementById('san'); // chứa canvas phủ kín khung trình duyệt (dư tối đa 1 pixel nghệ thuật mỗi mép)
// Lề nối tiếp của nền mở rộng quanh khung chính (px thế giới).
const LE_X = (texNen.width - W) / 2;
const LE_Y = (texNen.height - H) / 2;
// "Sharp bilinear" kiểu contain theo KHUNG CHÍNH: s = px CSS cho mỗi pixel nghệ thuật sao cho khung chính vừa trọn trong khung trình duyệt,
// n = ceil(s * dpr) = số pixel canvas cho mỗi pixel nghệ thuật. Phần dư của khung trình duyệt hiện cảnh nối tiếp: canvas rộng thêm
// mx, my pixel nghệ thuật mỗi bên (số nguyên nên khung chính vẫn đúng lưới), hiện ở cỡ CSS cw*s x ch*s căn giữa, image-rendering auto.
function tinhKhung() {
  const dpr = window.devicePixelRatio || 1;
  const s = Math.min(window.innerWidth / SW, window.innerHeight / SH);
  const mx = Math.max(0, Math.ceil((window.innerWidth / s - SW) / 2 - 1e-6));
  const my = Math.max(0, Math.ceil((window.innerHeight / s - SH) / 2 - 1e-6));
  return { dpr, s, n: Math.max(1, Math.ceil(s * dpr - 1e-6)), mx, my, cw: SW + 2 * mx, ch: SH + 2 * my };
}
let { n, mx, my, cw, ch } = tinhKhung();
const app = new Application();
await app.init({ width: cw * n, height: ch * n, background: MAU_NGOAI, antialias: false, roundPixels: true, resolution: 1 });
san.appendChild(app.canvas);

// Đặt cỡ và vị trí canvas (căn giữa ở px thiết bị, độ lệch âm là phần dư bị cắt); đổi cỡ thì đổi cỡ canvas.
// Gọi lại khi đổi cỡ cửa sổ, xoay màn hình, thu phóng.
function datCoKhung() {
  const k = tinhKhung();
  const dpr = k.dpr;
  const rongTb = k.cw * k.s * dpr;
  const caoTb = k.ch * k.s * dpr;
  san.style.width = `${rongTb / dpr}px`;
  san.style.height = `${caoTb / dpr}px`;
  // lệch trong [khung - canvas, 0] (px thiết bị) để canvas luôn phủ kín, gần căn giữa nhất
  const lech = (khungTb, canvasTb) => kep(Math.round((khungTb - canvasTb) / 2), Math.min(0, khungTb - canvasTb), 0);
  san.style.left = `${lech(window.innerWidth * dpr, rongTb) / dpr}px`;
  san.style.top = `${lech(window.innerHeight * dpr, caoTb) / dpr}px`;
  khung.dataset.n = String(k.n);
  if (k.n !== n || k.cw !== cw || k.ch !== ch) app.renderer.resize(k.cw * k.n, k.ch * k.n);
  ({ n, mx, my, cw, ch } = k);
}
datCoKhung();
window.addEventListener('resize', datCoKhung);
window.addEventListener('orientationchange', datCoKhung);
window.visualViewport?.addEventListener('resize', datCoKhung);
// kéo cửa sổ sang màn hình khác DPR có thể không phát sự kiện resize: theo dõi riêng độ phân giải
function theoDpr() {
  matchMedia(`(resolution: ${window.devicePixelRatio}dppx)`).addEventListener('change', () => { datCoKhung(); theoDpr(); }, { once: true });
}
theoDpr();

const theGioi = new Container();
theGioi.sortableChildren = true;
app.stage.addChild(theGioi);
const nen = new Sprite(texNen);
nen.position.set(-LE_X, -LE_Y); // khung chính của nền nằm đúng toạ độ thế giới 0..W, 0..H
nen.eventMode = 'static';
theGioi.addChild(nen);
const gonSong = new Graphics();
gonSong.zIndex = 2;
const phao = new Graphics();
phao.zIndex = 3;
const day = new Graphics();
const ca = new Sprite();
ca.anchor.set(0.5);
ca.zIndex = 20;
ca.visible = false;
const nv = new NhanVat(rig, rig.macDinh.nam);
nv.zIndex = 10;
nv.position.set(700, 268);
theGioi.addChild(gonSong, phao, day, nv, ca);
veHinhPhao(phao);

// ---------- lớp chữ HTML (nét ở mọi độ phân giải) ----------
const phu = document.getElementById('phu');
const bongBong = taoEl('div', 'cham-than', '!');
const thanhKeo = taoEl('div', 'thanh-keo', '<i></i>');
const nut = document.getElementById('nut');
const dong = document.getElementById('trang-thai');

function taoEl(tag, lop, html) {
  const el = document.createElement(tag);
  el.className = lop;
  el.innerHTML = html;
  el.hidden = true;
  phu.appendChild(el);
  return el;
}

// Điểm thế giới ra toạ độ trong khung trình duyệt (cùng hệ với lớp #phu): cộng độ lệch cắt của canvas.
function raManHinh(p) {
  const g = theGioi.toGlobal(p);
  const r = app.canvas.getBoundingClientRect();
  const k = khung.getBoundingClientRect();
  return { x: r.left - k.left + (g.x * r.width) / app.screen.width, y: r.top - k.top + (g.y * r.height) / app.screen.height };
}

function datCho(el, x, y) {
  el.style.left = `${x}px`;
  el.style.top = `${y}px`;
}

function chuBay(p, html, lop = '') {
  const el = document.createElement('div');
  el.className = `chu-bay ${lop}`;
  el.innerHTML = html;
  const s = raManHinh(p);
  el.style.left = `${kep(s.x, 90, phu.clientWidth - 90)}px`;
  el.style.top = `${s.y}px`;
  phu.appendChild(el);
  el.addEventListener('animationend', () => el.remove());
}

// ---------- lối đi ----------
function trongBang(p) {
  return Object.entries(BANG).find(([, b]) => p.x >= b.x0 && p.x <= b.x1 && p.y >= b.y0 && p.y <= b.y1)?.[0] || null;
}

function kepVaoLoi(p) {
  let tot = null;
  for (const b of Object.values(BANG)) {
    const q = { x: kep(p.x, b.x0, b.x1), y: kep(p.y, b.y0, b.y1) };
    const d = Math.hypot(q.x - p.x, q.y - p.y);
    if (!tot || d < tot.d) tot = { ...q, d };
  }
  return { x: tot.x, y: tot.y };
}

const DAI_DOAN = VONG.map((a, i) => Math.hypot(VONG[(i + 1) % 4][0] - a[0], VONG[(i + 1) % 4][1] - a[1]));
const CHU_VI = DAI_DOAN.reduce((s, v) => s + v, 0);

function chieuLenVong(p) {
  let tot = null;
  let daDi = 0;
  for (let i = 0; i < 4; i++) {
    const [ax, ay] = VONG[i];
    const [bx, by] = VONG[(i + 1) % 4];
    const dx = bx - ax;
    const dy = by - ay;
    const t = kep(((p.x - ax) * dx + (p.y - ay) * dy) / (dx * dx + dy * dy), 0, 1);
    const q = { x: ax + dx * t, y: ay + dy * t };
    const d = Math.hypot(p.x - q.x, p.y - q.y);
    if (!tot || d < tot.d) tot = { doan: i, q, d, s: daDi + t * DAI_DOAN[i] };
    daDi += DAI_DOAN[i];
  }
  return tot;
}

// Đi vòng theo lối đá (không cắt ngang ao): ra đường giữa, theo các góc, rồi vào điểm đích.
function timDuong(tu, den) {
  const a = chieuLenVong(tu);
  const b = chieuLenVong(den);
  const xuoi = (b.s - a.s + CHU_VI) % CHU_VI;
  const diem = []; // mỗi dải lối đá là hình chữ nhật chứa cả góc, nên đi thẳng tới góc không lọt xuống ao
  let i = a.doan;
  if (xuoi <= CHU_VI - xuoi) {
    while (i !== b.doan) {
      i = (i + 1) % 4;
      diem.push({ x: VONG[i][0], y: VONG[i][1] });
    }
  } else {
    while (i !== b.doan) {
      diem.push({ x: VONG[i][0], y: VONG[i][1] });
      i = (i + 3) % 4;
    }
  }
  diem.push(den);
  return diem;
}

// Chỗ đứng câu gần nhất với một điểm trên mặt nước.
function choDungCau(p) {
  const kc = { tren: p.y - NUOC.y0, duoi: NUOC.y1 - p.y, trai: p.x - NUOC.x0, phai: NUOC.x1 - p.x };
  const bo = Object.entries(kc).sort((u, v) => u[1] - v[1])[0][0];
  const dung = bo === 'tren' || bo === 'duoi'
    ? { x: kep(p.x, 300, 1380), y: MEP[bo] }
    : { x: MEP[bo], y: tranhGhe(bo, kep(p.y, 300, 745)) };
  return { bo, dung };
}

// Ghế nhựa đỏ vẽ sẵn trên lối đá hai bên: đứng câu ngay trước ghế thì đầu (và nón) lẫn vào ghế, nên dịch ra.
const GHE = { trai: [421, 620], phai: [610] };
const GHE_TREN = 22; // px trên tâm ghế: chân đứng hẳn phía sau ghế
const GHE_DUOI = 135; // px dưới tâm ghế: người cao ~100px, thêm nón
function tranhGhe(bo, y) {
  for (const g of GHE[bo] || []) {
    const tren = g - GHE_TREN;
    const duoi = g + GHE_DUOI;
    if (y > tren && y < duoi) y = y - tren < duoi - y ? tren : duoi;
  }
  return kep(y, 300, 745);
}

// ---------- điều khiển ----------
let duong = [];
let sauKhiToi = null;
const phimGiu = [];
const PHIM = { ArrowUp: 'len', KeyW: 'len', ArrowDown: 'xuong', KeyS: 'xuong', ArrowLeft: 'trai', KeyA: 'trai', ArrowRight: 'phai', KeyD: 'phai' };
const BUOC = { len: [0, -1], xuong: [0, 1], trai: [-1, 0], phai: [1, 0] };

nen.on('pointertap', (e) => {
  if (dangChon()) return;
  const p = theGioi.toLocal(e.global);
  const trongNuoc = p.x > NUOC.x0 - 12 && p.x < NUOC.x1 + 12 && p.y > NUOC.y0 - 14 && p.y < NUOC.y1 + 14;
  huyCau();
  if (trongNuoc) {
    const { bo, dung } = choDungCau(p);
    const dich = gioiHanDich(dung, bo, p);
    diToi(dung, () => quang(bo, dich));
  } else {
    diToi(kepVaoLoi(p), null);
  }
});

function diToi(dich, xong) {
  duong = timDuong(nv.position, dich);
  sauKhiToi = xong;
}

window.addEventListener('keydown', (e) => {
  if (dangChon()) return;
  if (e.code in PHIM) {
    if (!phimGiu.includes(e.code)) phimGiu.push(e.code);
    e.preventDefault();
  } else if (e.code === 'Space' && !e.repeat) {
    nhanNut();
    e.preventDefault();
  }
});
window.addEventListener('keyup', (e) => {
  const i = phimGiu.indexOf(e.code);
  if (i >= 0) phimGiu.splice(i, 1);
  if (e.code === 'Space') thaNut();
});
nut.addEventListener('pointerdown', (e) => {
  e.preventDefault();
  if (dangChon()) return;
  nut.setPointerCapture(e.pointerId);
  nhanNut();
});
nut.addEventListener('pointerup', thaNut);
nut.addEventListener('pointercancel', thaNut);

// tủ đồ: mỗi ô một hàng, món nào cũng mặc được cho cả nam lẫn nữ; hàng bị món khác che thì mờ đi
const TEN_O = { toc: 'Tóc', ao: 'Áo', quan: 'Quần', dep: 'Dép', non: 'Nón' };
const TEN_MON = Object.fromEntries(Object.values(rig.tuDo).flat().map((m) => [m.id, m.ten]));
const tuDo = document.getElementById('tu-do');
for (const [o, ten] of Object.entries(TEN_O)) {
  const hang = document.createElement('div');
  hang.className = 'nhom';
  hang.dataset.hang = o;
  hang.innerHTML = `<span class="nhan">${ten}</span>`;
  for (const mon of (o === 'non' ? [{ id: '', ten: 'Không' }] : []).concat(rig.tuDo[o])) {
    const b = document.createElement('button');
    b.className = 'chip';
    b.dataset.o = o;
    b.dataset.id = mon.id;
    b.textContent = mon.ten;
    b.addEventListener('click', () => {
      nv.datDo(o, mon.id || null);
      danhDauTuDo();
    });
    hang.appendChild(b);
  }
  tuDo.appendChild(hang);
}
function danhDauTuDo() {
  for (const b of tuDo.querySelectorAll('[data-o]')) b.classList.toggle('bat', (nv.trangPhuc[b.dataset.o] || '') === b.dataset.id);
  for (const hang of document.querySelectorAll('[data-hang]')) {
    const boi = nv.oBiChe.get(hang.dataset.hang);
    hang.classList.toggle('bi-che', !!boi);
    hang.title = boi ? `Đang bị ${TEN_MON[boi]} che` : '';
  }
}
danhDauTuDo();

// chọn nhân vật lúc vào: nam và nữ cùng một thân, chỉ khác bộ đồ mặc định (kiểu tóc)
const chonNv = document.getElementById('chon-nv');
const dangChon = () => !chonNv.hidden;
for (const b of chonNv.querySelectorAll('[data-gioi]')) {
  b.addEventListener('click', () => {
    nv.datTrangPhuc(rig.macDinh[b.dataset.gioi]);
    danhDauTuDo();
    chonNv.hidden = true;
  });
}
document.getElementById('doi-nv').addEventListener('click', () => {
  huyCau();
  duong = [];
  chonNv.hidden = false;
});

for (const b of document.querySelectorAll('[data-mat]')) b.addEventListener('click', () => chon('mat', b, () => nv.datMat(b.dataset.mat || null)));
for (const b of document.querySelectorAll('[data-huong]')) b.addEventListener('click', () => { if (cau.buoc === 'khong' && !duong.length) nv.datHuong(b.dataset.huong); });
let phongTo = 1;
for (const b of document.querySelectorAll('[data-soi]')) b.addEventListener('click', () => chon('soi', b, () => { phongTo = Number(b.dataset.soi); }));

function chon(nhom, nutChon, lam) {
  for (const b of document.querySelectorAll(`[data-${nhom}]`)) b.classList.toggle('bat', b === nutChon);
  lam();
}

// ---------- câu cá ----------
const cau = { buoc: 'khong', t: 0, dich: null, bay: null, cho: 0, rinh: [], tien: 0, dangGiu: false, ca: null, tu: null, phaoGoc: null, phaoDich: null };
const songs = [];

function gioiHanDich(dung, bo, p) {
  const dx = p.x - dung.x;
  const dy = p.y - dung.y;
  const d = Math.hypot(dx, dy) || 1;
  const k = Math.min(1, TAM_XA / d);
  const q = { x: dung.x + dx * k, y: dung.y + dy * k };
  const le = 26;
  q.x = kep(q.x, NUOC.x0 + le, NUOC.x1 - le);
  q.y = kep(q.y, NUOC.y0 + le, NUOC.y1 - le);
  const toiThieu = { tren: dung.y + 90, duoi: dung.y - 110, trai: dung.x + 90, phai: dung.x - 90 };
  if (bo === 'tren') q.y = Math.max(q.y, toiThieu.tren);
  if (bo === 'duoi') q.y = Math.min(q.y, toiThieu.duoi);
  if (bo === 'trai') q.x = Math.max(q.x, toiThieu.trai);
  if (bo === 'phai') q.x = Math.min(q.x, toiThieu.phai);
  for (const la of LA_SEN) {
    const dx = q.x - la.x;
    const dy = q.y - la.y;
    const d = Math.hypot(dx, dy);
    if (d < la.r) {
      const k = la.r / (d || 1);
      q.x = kep(la.x + (d ? dx : 1) * k, NUOC.x0 + le, NUOC.x1 - le);
      q.y = kep(la.y + (d ? dy : 0) * k, NUOC.y0 + le, NUOC.y1 - le);
    }
  }
  return q;
}

function nhanNut() {
  cau.dangGiu = true;
  if (cau.buoc === 'khong') {
    const { bo, dung } = choDungCau(kepVaoNuocGan(nv.position));
    const ra = { tren: [0, 150], duoi: [0, -170], trai: [150, 0], phai: [-150, 0] }[bo];
    const dich = gioiHanDich(dung, bo, { x: dung.x + ra[0], y: dung.y + ra[1] });
    huyCau();
    diToi(dung, () => quang(bo, dich));
  } else if (cau.buoc === 'can') {
    cau.buoc = 'keo';
    cau.t = 0;
    cau.tien = 0.18;
    nv.batDau('keo');
  }
}

function thaNut() {
  cau.dangGiu = false;
}

function kepVaoNuocGan(p) {
  return { x: kep(p.x, NUOC.x0, NUOC.x1), y: kep(p.y, NUOC.y0, NUOC.y1) };
}

function quang(bo, dich) {
  nv.datHuong(HUONG_RA_NUOC[bo]);
  Object.assign(cau, { buoc: 'quang', t: 0, dich, bay: null });
  nv.batDau('quang');
}

function huyCau() {
  if (cau.buoc === 'khong') return;
  cau.buoc = 'khong';
  phao.visible = false;
  day.clear();
  ca.visible = false;
  bongBong.hidden = true;
  thanhKeo.hidden = true;
  nv.batDau('dung');
}

function gonNuoc(x, y, lon = 1) {
  songs.push({ x, y, t: 0, lon });
}

function capNhatCau(dt) {
  cau.t += dt;
  nv.dangKeo = cau.buoc === 'keo' && cau.dangGiu;
  if (cau.buoc === 'quang') {
    if (!cau.bay && cau.t >= MOC_THA_PHAO) {
      const ngon = nv.ngonCan(theGioi) || { x: nv.x, y: nv.y - 80 };
      cau.bay = { tu: ngon, t: 0 };
      phao.visible = true;
    }
    if (cau.bay) {
      cau.bay.t += dt;
      const k = Math.min(1, cau.bay.t / 0.5);
      const cao = 70 * Math.sin(Math.PI * k);
      phao.position.set(cau.bay.tu.x + (cau.dich.x - cau.bay.tu.x) * k, cau.bay.tu.y + (cau.dich.y - cau.bay.tu.y) * k - cao);
      if (k >= 1) {
        gonNuoc(cau.dich.x, cau.dich.y, 1.4);
        Object.assign(cau, { buoc: 'cho', t: 0, cho: ngauNhien(1.8, 4.2), phaoGoc: { ...cau.dich } });
        cau.rinh = [ngauNhien(0.6, cau.cho - 0.5), ngauNhien(0.6, cau.cho - 0.5)].filter(() => Math.random() < 0.8);
        nv.batDau('cho');
      }
    }
  } else if (cau.buoc === 'cho') {
    let lun = 0.8 * Math.sin(cau.t * 2.2);
    for (const r of cau.rinh) {
      const d = cau.t - r;
      if (d > 0 && d < 0.2) lun += 2.2 * Math.sin((d / 0.2) * Math.PI);
      if (d > 0 && d < dt) gonNuoc(cau.phaoGoc.x, cau.phaoGoc.y, 0.6);
    }
    phao.position.set(cau.phaoGoc.x, cau.phaoGoc.y + lun);
    if (cau.t >= cau.cho) {
      cau.buoc = 'can';
      cau.t = 0;
      nv.batDau('can');
      gonNuoc(cau.phaoGoc.x, cau.phaoGoc.y, 1.2);
    }
  } else if (cau.buoc === 'can') {
    phao.position.set(cau.phaoGoc.x + Math.sin(cau.t * 40) * 0.8, cau.phaoGoc.y + 4.5);
    if ((cau.t * 4) % 1 < dt * 4) gonNuoc(cau.phaoGoc.x, cau.phaoGoc.y, 0.8);
    if (cau.t > CUA_SO_GIAT) {
      chuBay(nv.dinhDau(theGioi), 'Cá chạy mất rồi!', 'nhat');
      Object.assign(cau, { buoc: 'cho', t: 0, cho: ngauNhien(1.5, 3.5), rinh: [] });
      nv.batDau('cho');
    }
  } else if (cau.buoc === 'keo') {
    cau.tien += cau.dangGiu ? 0.5 * dt : -0.13 * dt;
    if (!cau.phaoDich || Math.hypot(phao.x - cau.phaoDich.x, phao.y - cau.phaoDich.y) < 2) {
      const bo = { x: nv.x, y: nv.y - 30 };
      const keoVao = Math.min(0.55, cau.tien * 0.6);
      const goc = { x: cau.phaoGoc.x + (bo.x - cau.phaoGoc.x) * keoVao, y: cau.phaoGoc.y + (bo.y - cau.phaoGoc.y) * keoVao };
      cau.phaoDich = { x: kep(goc.x + ngauNhien(-20, 20), NUOC.x0 + 12, NUOC.x1 - 12), y: kep(goc.y + ngauNhien(-14, 14), NUOC.y0 + 12, NUOC.y1 - 12) };
    }
    const dx = cau.phaoDich.x - phao.x;
    const dy = cau.phaoDich.y - phao.y;
    const d = Math.hypot(dx, dy) || 1;
    const buoc = Math.min(d, 55 * dt);
    phao.position.set(phao.x + (dx / d) * buoc, phao.y + (dy / d) * buoc);
    if ((cau.t * 3) % 1 < dt * 3) gonNuoc(phao.x, phao.y, 0.7);
    if (cau.tien >= 1) layCa();
    else if (cau.tien <= 0) {
      chuBay(nv.dinhDau(theGioi), 'Tuột mất rồi!', 'nhat');
      Object.assign(cau, { buoc: 'cho', t: 0, cho: ngauNhien(1.5, 3.5), rinh: [], phaoGoc: { x: phao.x, y: phao.y }, phaoDich: null });
      nv.batDau('cho');
    }
  } else if (cau.buoc === 'len') {
    const k = Math.min(1, cau.t / 0.6);
    const tren = nv.dinhDau(theGioi);
    const toi = { x: tren.x, y: tren.y - 24 };
    ca.position.set(cau.tu.x + (toi.x - cau.tu.x) * k, cau.tu.y + (toi.y - cau.tu.y) * k - 80 * Math.sin(Math.PI * k));
    ca.rotation = (1 - k) * 2.4 * Math.PI;
    if (k >= 1) {
      cau.buoc = 'khoe';
      cau.t = 0;
      nv.batDau('gioCa');
      const c = cau.ca;
      const co = c.cm[1] ? `${Math.round(c.cm[0] + (c.cm[1] - c.cm[0]) * Math.random() ** 1.8)} cm` : 'rác';
      chuBay({ x: toi.x, y: toi.y - ca.height / 2 - 6 }, `+1 <b>${c.ten}</b> · ${co}`, c.cm[1] ? '' : 'nhat');
    }
  } else if (cau.buoc === 'khoe') {
    const tren = nv.dinhDau(theGioi);
    ca.position.set(tren.x, tren.y - 24 - 2 * Math.abs(Math.sin(cau.t * 5)));
    ca.rotation = 0;
    if (cau.t > 1.8) {
      ca.visible = false;
      cau.buoc = 'khong';
      nv.batDau('dung');
    }
  }
  phao.visible = ['quang', 'cho', 'can', 'keo'].includes(cau.buoc) && (cau.buoc !== 'quang' || !!cau.bay);
}

function layCa() {
  const id = Object.keys(rig.ca)[Math.floor(Math.random() * Object.keys(rig.ca).length)];
  const c = rig.ca[id];
  cau.ca = c;
  cau.tu = { x: phao.x, y: phao.y };
  cau.buoc = 'len';
  cau.t = 0;
  cau.phaoDich = null;
  thanhKeo.hidden = true;
  day.clear();
  gonNuoc(phao.x, phao.y, 1.6);
  ca.texture = rig.anhCa(id);
  const k = c.rong / ca.texture.width; // ảnh cá độ phân giải cao, co về đúng rộng trong cảnh (px thế giới)
  ca.scale.set(laTrai(nv.huong) ? -k : k, k);
  ca.visible = true;
  nv.batDau('gioCa');
}

function veDay() {
  day.clear();
  if (!['quang', 'cho', 'can', 'keo'].includes(cau.buoc)) return;
  const ngon = nv.ngonCan(theGioi);
  if (!ngon) return;
  const dau = { x: chan(ngon.x), y: chan(ngon.y) };
  const cuoi = phao.visible ? { x: chan(phao.x), y: chan(phao.y - 1.5 * HS) } : dau;
  const chung = cau.buoc === 'keo' ? 0 : cau.buoc === 'can' ? 4 : 16;
  const giua = { x: (dau.x + cuoi.x) / 2, y: (dau.y + cuoi.y) / 2 + chung };
  day.moveTo(dau.x, dau.y).quadraticCurveTo(giua.x, giua.y, cuoi.x, cuoi.y).stroke({ color: 0xfbf6e8, width: HS, alpha: 0.9 });
  day.zIndex = laLen(nv.huong) ? 4 : 12;
}

function veHinhPhao(g) {
  g.clear();
  // hình phao dựng theo pixel nghệ thuật (HS px thế giới), mép nằm đúng lưới: thân đường kính 4, cần nhô 1 x 2, vệt sáng 1 x 1
  g.circle(0, 0, 1.5 * HS).fill({ color: 0xffffff }).stroke({ color: 0x5e3f28, width: HS });
  g.moveTo(-1.5 * HS, 0).arc(0, 0, 1.5 * HS, Math.PI, 0).closePath().fill({ color: 0xe8483c });
  g.circle(0, 0, 1.5 * HS).stroke({ color: 0x5e3f28, width: HS });
  g.rect(-HS, -4 * HS, HS, 2 * HS).fill({ color: 0x5e3f28 });
  g.rect(-HS, -HS, HS, HS).fill({ color: 0xffffff, alpha: 0.85 });
}

function veSong(dt) {
  gonSong.clear();
  for (let i = songs.length - 1; i >= 0; i--) {
    const s = songs[i];
    s.t += dt;
    const k = s.t / 0.9;
    if (k >= 1) {
      songs.splice(i, 1);
      continue;
    }
    const r = (5 + 20 * k) * s.lon;
    gonSong.ellipse(chan(s.x), chan(s.y) + HS, r, r * 0.42).stroke({ color: 0xffffff, width: HS, alpha: 0.7 * (1 - k) });
  }
}

// ---------- vòng lặp ----------
function diChuyen(dt) {
  if (phimGiu.length) {
    let bx = 0, by = 0;
    for (const h of new Set(phimGiu.map((c) => PHIM[c]))) {
      bx += BUOC[h][0];
      by += BUOC[h][1];
    }
    huyCau();
    duong = [];
    sauKhiToi = null;
    const d = Math.hypot(bx, by);
    if (!d) return;
    nv.datHuong(huongTheo8(bx, by));
    const tiep = { x: nv.x + (bx / d) * TOC_DO * dt, y: nv.y + (by / d) * TOC_DO * dt };
    if (trongBang(tiep)) nv.position.set(tiep.x, tiep.y);
    nv.batDau('di');
    return;
  }
  if (duong.length) {
    let conLai = TOC_DO * dt;
    while (conLai > 0 && duong.length) {
      const q = duong[0];
      const dx = q.x - nv.x;
      const dy = q.y - nv.y;
      const d = Math.hypot(dx, dy);
      if (d <= conLai) {
        nv.position.set(q.x, q.y);
        conLai -= d;
        duong.shift();
      } else {
        nv.datHuong(huongTheo8(dx, dy));
        nv.position.set(nv.x + (dx / d) * conLai, nv.y + (dy / d) * conLai);
        conLai = 0;
      }
    }
    nv.batDau('di');
    if (!duong.length) {
      nv.batDau('dung');
      const lam = sauKhiToi;
      sauKhiToi = null;
      if (lam) lam();
    }
    return;
  }
  if (nv.trangThai === 'di') nv.batDau('dung');
}

function capNhatHtml() {
  const tren = raManHinh(nv.dinhDau(theGioi));
  bongBong.hidden = cau.buoc !== 'can';
  datCho(bongBong, tren.x, tren.y - 6);
  thanhKeo.hidden = cau.buoc !== 'keo';
  datCho(thanhKeo, tren.x, tren.y - 10);
  thanhKeo.firstChild.style.width = `${Math.round(kep(cau.tien, 0, 1) * 100)}%`;
  const nhan = { khong: 'Câu', quang: 'Chờ...', cho: 'Chờ...', can: 'Giật!', keo: 'Giữ để kéo', len: 'Dính!', khoe: 'Dính!' }[cau.buoc];
  if (nut.textContent !== nhan) nut.textContent = nhan;
  nut.classList.toggle('gap', cau.buoc === 'can');
  nut.classList.toggle('mo', ['quang', 'cho', 'len', 'khoe'].includes(cau.buoc));
  const viec = duong.length || phimGiu.length ? 'Đi' : { khong: 'Đứng', quang: 'Quăng cần', cho: 'Chờ cá', can: 'Cá cắn!', keo: 'Kéo cá', len: 'Dính cá', khoe: 'Giơ cá' }[cau.buoc];
  const text = `${viec} · hướng ${nv.huong.replace('xuong', 'xuống').replace('len', 'lên').replace('trai', 'trái').replace('phai', 'phải').replace('-', ' ')}`;
  if (dong.textContent !== text) dong.textContent = text;
}

function camera() {
  const s = (phongTo * n) / HS; // x1: mỗi pixel nghệ thuật của nền là khối n x n pixel canvas
  theGioi.scale.set(s);
  RigMod.TUY_CHON.netVe = 1 / s; // nét viền cần câu (vẽ bằng code) dày 1 px canvas
  if (phongTo === 1) {
    theGioi.position.set(mx * n, my * n); // khung chính bắt đầu sau mx, my pixel nghệ thuật cảnh nối tiếp
    return;
  }
  // soi gần: bám nhân vật, không lộ quá mép nền mở rộng (nền hẹp hơn canvas thì căn giữa khung chính)
  const theo = (canvas, giua, dau, cuoi) => (cuoi - dau) * s <= canvas ? Math.round(canvas / 2 - ((dau + cuoi) / 2) * s) : Math.round(kep(canvas / 2 - giua * s, canvas - cuoi * s, -dau * s));
  theGioi.position.set(theo(cw * n, chan(nv.x), -LE_X, W + LE_X), theo(ch * n, chan(nv.y) - 50, -LE_Y, H + LE_Y));
}

app.ticker.add((tk) => {
  const dt = Math.min(0.05, tk.deltaMS / 1000);
  diChuyen(dt);
  capNhatCau(dt);
  nv.capNhat(dt, phao.visible ? phao.getGlobalPosition() : null);
  veDay();
  veSong(dt);
  camera();
  capNhatHtml();
});

// Ngay trước khi vẽ: đưa phao về lưới chẵn của nền (phao vẽ theo pixel nghệ thuật); vẽ xong trả toạ độ thật để logic không
// bị trôi. Nhân vật, cá là diễn viên mềm nên không làm tròn.
const THEO_LUOI = [phao];
let toaDoThat = [];
app.ticker.add(() => {
  toaDoThat = THEO_LUOI.map((o) => [o.x, o.y]);
  for (const o of THEO_LUOI) o.position.set(chan(o.x), chan(o.y));
}, undefined, UPDATE_PRIORITY.LOW + 5);
app.ticker.add(() => {
  THEO_LUOI.forEach((o, i) => o.position.set(toaDoThat[i][0], toaDoThat[i][1]));
}, undefined, UPDATE_PRIORITY.UTILITY);
