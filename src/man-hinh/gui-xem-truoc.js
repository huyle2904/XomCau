// BẢN XEM TRƯỚC GUI Xóm Câu: cảnh ao làng (lấy từ nhan-vat-ghep-manh.js) + bộ GUI mới đè lên.
// Số liệu là số mẫu (gui-xem-truoc-man.js). Duyệt xong sẽ làm lại cho game thật.
import { Application, Assets, Container, Graphics, Rectangle, Sprite, TextureStyle } from '../vendor/pixi-8.21.0.min.js';
import { MOC_THA_PHAO, NhanVat, taiRig } from './rig-nhan-vat.js';
import * as G from './gui-xem-truoc-man.js';
import { pixelHoa } from './chu-pixel.js';

const W = 1672;
const H = 941;
const NEN = '../../03-asset-xu-ly/nen/nen-ao-lang-pixel.webp'; // sinh bằng src/nen_pixel.py từ 02-asset-goc/nen-avatar-style-goc.webp
const RIG = '../../03-asset-xu-ly/nhan-vat/manh/rig.json';
const LOA = '../../03-asset-xu-ly/gui/icon/loa-phuong-20.png';

// Lối đá quanh ao, tính theo điểm chân nhân vật (đo trên nen-avatar-style-goc.webp), như trang chạy thử.
const BANG = {
  tren: { x0: 262, x1: 1416, y0: 252, y1: 280 },
  duoi: { x0: 262, x1: 1416, y0: 752, y1: 790 },
  trai: { x0: 258, x1: 298, y0: 252, y1: 790 },
  phai: { x0: 1382, x1: 1422, y0: 252, y1: 790 },
};
const VONG = [[278, 266], [1402, 266], [1402, 772], [278, 772]];
const NUOC = { x0: 345, x1: 1335, y0: 322, y1: 704 };
const MEP = { tren: 276, duoi: 760, trai: 292, phai: 1388 };
const HUONG_RA_NUOC = { tren: 'xuong', duoi: 'len', trai: 'phai', phai: 'trai' };
const TOC_DO = 135;
const TAM_XA = 260;
const CUA_SO_GIAT = 1.1;
const LA_SEN = [{ x: 410, y: 375, r: 68 }, { x: 1272, y: 670, r: 64 }];
const GHE = { trai: [421, 620], phai: [610] };
const GHE_TREN = 22;
const GHE_DUOI = 135;

const kep = (v, a, b) => Math.max(a, Math.min(b, v));
const ngauNhien = (a, b) => a + Math.random() * (b - a);
const chon1 = (ds) => ds[Math.floor(Math.random() * ds.length)];
const $ = (s) => document.querySelector(s);

// ---------- dựng cảnh ----------
// Hiện kiểu giữ hạt (pixel): mọi texture Pixi tải sau dòng này dùng nearest, app không antialias, làm tròn đỉnh vẽ về px nguyên.
TextureStyle.defaultOptions.scaleMode = 'nearest';
const app = new Application();
await app.init({ width: W, height: H, background: '#6fbf4e', antialias: false, roundPixels: true, resolution: 1 });
$('#san').appendChild(app.canvas);
const [texNen, rig] = await Promise.all([Assets.load(NEN), taiRig(RIG)]);

const theGioi = new Container();
theGioi.sortableChildren = true;
app.stage.addChild(theGioi);
const nen = new Sprite(texNen);
nen.eventMode = 'static';
theGioi.addChild(nen);
const gonSong = new Graphics();
gonSong.zIndex = 2;
const phao = new Graphics();
phao.zIndex = 3;
phao.visible = false;
const day = new Graphics();
const ca = new Sprite();
ca.anchor.set(0.5);
ca.zIndex = 20;
ca.visible = false;
const nv = new NhanVat(rig, rig.macDinh.nam);
nv.position.set(700, 268);
theGioi.addChild(gonSong, phao, day, nv, ca);
veHinhPhao(phao);

// ---------- người chơi khác và Bà Năm (cùng một thân rig, chỉ khác đồ) ----------
const LOI_CHAT = ['ai chỉ chỗ câu cá chép với', 'hôm nay cá ăn quá trời', 'trúng con trê trâu rồi!!', 'Bà Năm ơi mua cá hông', 'kèo giải 20h nha ae', 'mồi tép xài ngon ghê'];
const NGUOI = [
  { ten: 'Bé_Na', danhHieu: 'Mưa Là Cá Lên', tp: { toc: 'toc-duoi-ngua', ao: 'ao-ba-lo-soc', quan: 'quan-dui-do', dep: 'dep-lao-do', non: 'non-la' }, cho: { x: 560, y: 772 }, huong: 'len', dich: { x: 575, y: 596 } },
  { ten: 'Sáu_SàiGòn', danhHieu: '', tp: { toc: 'toc-ngan', ao: 'ao-ba-lo-xanh', quan: 'quan-dui-kaki', dep: 'dep-lao-do', non: 'mu-tai-beo' }, cho: { x: 1080, y: 268 }, huong: 'xuong', dich: { x: 1068, y: 446 } },
  { ten: 'Na_CàMau', danhHieu: 'Thánh Câu Rác', tp: { toc: 'toc-duoi-ngua', ao: 'ao-ba-lo-trang', quan: 'quan-dui-xanh', dep: 'dep-lao-xanh', non: 'khan-dong-do' }, cho: { x: 1402, y: 704 }, huong: 'trai', dich: { x: 1212, y: 596 } },
].map((n) => {
  const nguoi = new NhanVat(rig, n.tp);
  nguoi.position.set(n.cho.x, n.cho.y);
  nguoi.datHuong(n.huong);
  nguoi.batDau('cho');
  const p = new Graphics();
  veHinhPhao(p);
  p.zIndex = 3;
  p.position.set(n.dich.x, n.dich.y);
  const d = new Graphics();
  const cc = new Sprite();
  cc.anchor.set(0.5);
  cc.zIndex = 20;
  cc.visible = false;
  theGioi.addChild(nguoi, p, d, cc);
  return { ...n, nv: nguoi, phao: p, day: d, ca: cc, buoc: 'cho', t: 0, hen: ngauNhien(8, 40), the: taoTen(n.ten, n.danhHieu), loi: null };
});
const BA_NAM = { ten: 'Bà Năm', tp: { toc: 'toc-duoi-ngua', ao: 'ao-dai-do', quan: 'quan-dui-xanh', dep: 'dep-lao-xanh', non: 'non-la' }, cho: { x: 1545, y: 530 } };
const baNam = new NhanVat(rig, BA_NAM.tp);
baNam.position.set(BA_NAM.cho.x, BA_NAM.cho.y);
baNam.eventMode = 'static';
baNam.cursor = 'pointer';
baNam.hitArea = new Rectangle(-26, -118, 52, 120);
baNam.on('pointertap', (e) => {
  e.stopPropagation();
  if (!G.dangMo()) G.mo('cho');
});
theGioi.addChild(baNam);
const theBaNam = taoTen('Bà Năm', 'Chợ cá', 'npc');
const theToi = taoTen(G.S.ten, G.S.danhHieu, 'toi');

// ---------- GUI: zoom theo khung, lớp trong cảnh ----------
const khung = $('#khung');
const gui = $('#gui');
const lopCanh = $('#the-gioi');
let k = 1; // zoom của #gui
let tiMap = 1; // px nền -> px #gui

function khopPixel(goc) {
  // sprite pixel phóng nguyên lần: mỗi pixel gốc = số nguyên pixel màn hình (bù zoom và DPR)
  const dpr = window.devicePixelRatio || 1;
  for (const img of goc.querySelectorAll('img[data-k]')) {
    const dat = () => {
      const n = Math.max(1, Math.round(Number(img.dataset.k) * k * dpr));
      const s = n / (k * dpr);
      img.style.width = `${img.naturalWidth * s}px`;
      img.style.height = `${img.naturalHeight * s}px`;
    };
    if (img.complete && img.naturalWidth) dat();
    else img.addEventListener('load', dat, { once: true });
  }
}

function coGian() {
  const w = khung.clientWidth;
  const h = khung.clientHeight;
  const tiLe = w / W;
  k = kep(tiLe, 0.8, 1.5);
  tiMap = tiLe / k;
  gui.style.zoom = k;
  gui.style.width = `${w / k}px`;
  gui.style.height = `${h / k}px`;
  khopPixel(gui);
}
new ResizeObserver(coGian).observe(khung);
window.addEventListener('resize', coGian);
coGian();

function taoEl(tag, lop, html, cha = lopCanh) {
  const el = document.createElement(tag);
  el.className = lop;
  el.innerHTML = html;
  el.hidden = true;
  cha.appendChild(el);
  return el;
}
function taoTen(ten, danhHieu, lop = '') {
  const el = document.createElement('div');
  el.className = `ten-nv ${lop}`;
  el.innerHTML = `${ten}${lop === 'npc' ? '<span class="cham-npc">!</span>' : ''}${danhHieu ? `<small>${danhHieu}</small>` : ''}`;
  $('#the-gioi').appendChild(el);
  return el;
}
const raManHinh = (p) => {
  const g = theGioi.toGlobal(p);
  return { x: g.x * tiMap, y: g.y * tiMap };
};
function datCho(el, p) {
  el.style.left = `${p.x}px`;
  el.style.top = `${p.y}px`;
}
function chuBay(p, html, lop = '') {
  const el = document.createElement('div');
  el.className = `chu-bay ${lop}`;
  el.innerHTML = html;
  const s = raManHinh(p);
  el.style.left = `${kep(s.x, 90, gui.clientWidth - 90)}px`;
  el.style.top = `${s.y}px`;
  lopCanh.appendChild(el);
  el.addEventListener('animationend', () => el.remove());
}
function noi(nguoi, chu) {
  if (!G.S.caiDat.hienChat) return;
  if (nguoi.loi) nguoi.loi.remove();
  const el = document.createElement('div');
  el.className = 'loi-noi';
  el.textContent = chu;
  lopCanh.appendChild(el);
  nguoi.loi = el;
  setTimeout(() => {
    el.remove();
    if (nguoi.loi === el) nguoi.loi = null;
  }, 4500);
}
const bongBong = taoEl('div', 'cham-than', '!');
const thanhKeo = taoEl('div', 'thanh-keo', '<i></i>');
const nut = $('#nut');
const goiY = $('#goi-y');
const toi = { nv, the: theToi, loi: null };

// ---------- bảng tin, loa phường ----------
const bangTin = $('#bang-tin');
function themTin(html) {
  const p = document.createElement('p');
  p.innerHTML = html;
  if (bangTin.lastElementChild?.innerHTML === p.innerHTML) return; // tin lặp lại liền nhau thì bỏ
  bangTin.appendChild(p);
  while (bangTin.children.length > 3) bangTin.firstChild.remove();
  setTimeout(() => p.classList.add('cu'), 9000);
}
const tenCa = (id, cm) => {
  const c = G.LOAI.find((l) => l.id === id);
  return `<span class="ca" style="${G.mauHiem(c.hiem)}">${c.ten}</span>${cm ? ` ${cm} cm` : ''} (${G.HIEM[c.hiem]})`;
};
const loaBang = $('#loa-bang');
function hienLoa(t) {
  loaBang.innerHTML = `<img class="px" src="${LOA}" data-k="2" alt=""><span><span class="ten">LOA PHƯỜNG · ${t.luc}</span><br><span class="tin">${t.html}</span></span>${t.hieuLuc ? `<span class="choang">${t.hieuLuc}</span>` : ''}`;
  loaBang.classList.remove('di');
  loaBang.hidden = false;
  khopPixel(loaBang);
  clearTimeout(hienLoa.hen);
  hienLoa.hen = setTimeout(() => {
    loaBang.classList.add('di');
    setTimeout(() => {
      loaBang.hidden = true;
    }, 360);
  }, 6500);
  themTin(`<span class="loa">Loa phường:</span> ${t.html}`);
}
function datHieuUng() {
  const t = G.tinLoa().find((x) => x.dang);
  const chip = $('#hieu-ung');
  chip.hidden = !t;
  if (t) chip.innerHTML = `Loa: <b>Cá Chép giá x2</b> · tới 18:00`;
}

// chữ báo nhỏ trên nút câu (mua bán, thông báo của bản xem trước)
function chuHud(html) {
  const el = document.createElement('div');
  el.className = 'chu-bay';
  el.innerHTML = html;
  el.style.left = `${gui.clientWidth - 150}px`;
  el.style.top = `${gui.clientHeight - 150}px`;
  if (G.dangMo()) {
    el.style.left = `${gui.clientWidth / 2}px`;
    el.style.top = '70px';
    el.style.zIndex = 5;
    gui.appendChild(el);
  } else lopCanh.appendChild(el);
  el.addEventListener('animationend', () => el.remove());
}

// ---------- lối đi (như trang chạy thử) ----------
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
function timDuong(tu, den) {
  const a = chieuLenVong(tu);
  const b = chieuLenVong(den);
  const xuoi = (b.s - a.s + CHU_VI) % CHU_VI;
  const diem = [];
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
function huongTheo(dx, dy) {
  if (Math.abs(dx) > Math.abs(dy)) return dx < 0 ? 'trai' : 'phai';
  return dy < 0 ? 'len' : 'xuong';
}
function choDungCau(p) {
  const kc = { tren: p.y - NUOC.y0, duoi: NUOC.y1 - p.y, trai: p.x - NUOC.x0, phai: NUOC.x1 - p.x };
  const bo = Object.entries(kc).sort((u, v) => u[1] - v[1])[0][0];
  const dung = bo === 'tren' || bo === 'duoi'
    ? { x: kep(p.x, 300, 1380), y: MEP[bo] }
    : { x: MEP[bo], y: tranhGhe(bo, kep(p.y, 300, 745)) };
  return { bo, dung };
}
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
const PHIM_MO = { KeyB: 'gio-ca', KeyR: 'can-cau', KeyT: 'tu-do', KeyF: 'so-ca', KeyH: 'cho', KeyM: 'ban-do', KeyL: 'loa-phuong', KeyP: 'ho-so' };
const chanDieuKhien = () => !!G.dangMo();

nen.on('pointertap', (e) => {
  if (chanDieuKhien()) return;
  $('#bang-moi').hidden = true;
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
  if (e.target.matches('input')) {
    if (e.key === 'Escape') {
      e.target.blur();
      $('#o-chat').hidden = true;
    }
    return;
  }
  if (chanDieuKhien()) {
    if (e.key === 'Escape') G.dong();
    return;
  }
  if (e.key === 'Escape') {
    if (!$('#bang-moi').hidden) $('#bang-moi').hidden = true;
    else if (G.dangMoBen()) G.dongBen();
    else G.mo('cai-dat');
    return;
  }
  if (e.code === 'Enter') {
    moChat();
    e.preventDefault();
    return;
  }
  if (e.code in PHIM_MO && !e.repeat && !e.ctrlKey && !e.metaKey) {
    if (e.code === 'KeyT' && G.dangMoBen()) G.dongBen();
    else G.mo(PHIM_MO[e.code]);
    return;
  }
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
  if (chanDieuKhien()) return;
  nut.setPointerCapture(e.pointerId);
  nhanNut();
});
nut.addEventListener('pointerup', thaNut);
nut.addEventListener('pointercancel', thaNut);

// nút mở màn trong HUD
$('#hud').addEventListener('click', (e) => {
  const b = e.target.closest('[data-mo]');
  if (!b || chanDieuKhien()) return;
  if (b.dataset.mo === 'tu-do' && G.dangMoBen()) return G.dongBen();
  G.mo(b.dataset.mo);
});

// chat
const oChat = $('#o-chat');
function moChat() {
  oChat.hidden = false;
  $('#chat-vao').focus();
}
oChat.addEventListener('submit', (e) => {
  e.preventDefault();
  const v = $('#chat-vao').value.trim();
  $('#chat-vao').value = '';
  oChat.hidden = true;
  $('#chat-vao').blur();
  if (!v) return;
  themTin(`<b>${G.S.ten}:</b> ${v.replace(/</g, '&lt;')}`);
  noi(toi, v);
});

// ---------- câu cá (như trang chạy thử, thêm móc sang GUI) ----------
const cau = { buoc: 'khong', t: 0, dich: null, bay: null, cho: 0, rinh: [], tien: 0, dangGiu: false, ca: null, tu: null, phaoGoc: null, phaoDich: null, kq: null, giu: false };
const songs = [];

function gioiHanDich(dung, bo, p) {
  const dx = p.x - dung.x;
  const dy = p.y - dung.y;
  const d = Math.hypot(dx, dy) || 1;
  const kk = Math.min(1, TAM_XA / d);
  const q = { x: dung.x + dx * kk, y: dung.y + dy * kk };
  const le = 26;
  q.x = kep(q.x, NUOC.x0 + le, NUOC.x1 - le);
  q.y = kep(q.y, NUOC.y0 + le, NUOC.y1 - le);
  const toiThieu = { tren: dung.y + 90, duoi: dung.y - 110, trai: dung.x + 90, phai: dung.x - 90 };
  if (bo === 'tren') q.y = Math.max(q.y, toiThieu.tren);
  if (bo === 'duoi') q.y = Math.min(q.y, toiThieu.duoi);
  if (bo === 'trai') q.x = Math.max(q.x, toiThieu.trai);
  if (bo === 'phai') q.x = Math.min(q.x, toiThieu.phai);
  for (const la of LA_SEN) {
    const lx = q.x - la.x;
    const ly = q.y - la.y;
    const dd = Math.hypot(lx, ly);
    if (dd < la.r) {
      const kk2 = la.r / (dd || 1);
      q.x = kep(la.x + (dd ? lx : 1) * kk2, NUOC.x0 + le, NUOC.x1 - le);
      q.y = kep(la.y + (dd ? ly : 0) * kk2, NUOC.y0 + le, NUOC.y1 - le);
    }
  }
  return q;
}

function nhanNut() {
  cau.dangGiu = true;
  cau.giu = false; // tình huống ép từ "Xem nhanh" đứng yên cho tới khi người chơi bấm nút, bấm rồi thì chạy thật
  $('#bang-moi').hidden = true;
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
  cau.giu = false;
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
      const kk = Math.min(1, cau.bay.t / 0.5);
      const cao = 70 * Math.sin(Math.PI * kk);
      phao.position.set(cau.bay.tu.x + (cau.dich.x - cau.bay.tu.x) * kk, cau.bay.tu.y + (cau.dich.y - cau.bay.tu.y) * kk - cao);
      if (kk >= 1) {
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
    if (cau.t > CUA_SO_GIAT && !cau.giu) {
      chuBay(nv.dinhDau(theGioi), 'Cá chạy mất rồi!', 'nhat');
      Object.assign(cau, { buoc: 'cho', t: 0, cho: ngauNhien(1.5, 3.5), rinh: [] });
      nv.batDau('cho');
    }
  } else if (cau.buoc === 'keo') {
    if (!cau.giu) cau.tien += cau.dangGiu ? 0.5 * dt : -0.13 * dt;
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
    const kk = Math.min(1, cau.t / 0.6);
    const tren = nv.dinhDau(theGioi);
    const dich = { x: tren.x, y: tren.y - 24 };
    ca.position.set(cau.tu.x + (dich.x - cau.tu.x) * kk, cau.tu.y + (dich.y - cau.tu.y) * kk - 80 * Math.sin(Math.PI * kk));
    ca.rotation = (1 - kk) * 2.4 * Math.PI;
    if (kk >= 1) {
      cau.buoc = 'khoe';
      cau.t = 0;
      nv.batDau('gioCa');
      const c = cau.ca;
      const cm = c.cm[1] ? Math.round(c.cm[0] + (c.cm[1] - c.cm[0]) * Math.random() ** 1.8) : null;
      chuBay({ x: dich.x, y: dich.y - ca.height / 2 - 6 }, `+1 <b>${c.ten}</b> · ${cm ? `${cm} cm` : 'rác'}`, cm ? '' : 'nhat');
      cau.kq = { id: c.id, cm, ...G.khiCauDuoc(c.id, cm) };
      themTin(`<b>Bạn</b> vừa câu được ${tenCa(c.id, cm)}${cau.kq.kyLuc ? ' · <b>kỷ lục mới!</b>' : ''}`);
      if (!cau.kq.moKetQua) G.baoCa(c.id, cm);
    }
  } else if (cau.buoc === 'khoe') {
    const tren = nv.dinhDau(theGioi);
    ca.position.set(tren.x, tren.y - 24 - 2 * Math.abs(Math.sin(cau.t * 5)));
    ca.rotation = 0;
    if (cau.t > 1.8) {
      ca.visible = false;
      cau.buoc = 'khong';
      nv.batDau('dung');
      const kq = cau.kq;
      cau.kq = null;
      if (kq?.moKetQua && !G.dangMo()) G.mo('ket-qua', { id: kq.id, cm: kq.cm, lanDau: kq.lanDau, kyLuc: kq.kyLuc });
    }
  }
  phao.visible = ['quang', 'cho', 'can', 'keo'].includes(cau.buoc) && (cau.buoc !== 'quang' || !!cau.bay);
}

function layCa() {
  const ds = Object.entries(rig.ca).filter(([id]) => G.loai(id)).map(([id, c]) => ({ id, ...c })); // rig có thể có con chưa nối dữ liệu GUI (LOAI)
  const c = ds.find((x) => x.id === xemTruoc.caTiepTheo) || chon1(ds);
  xemTruoc.caTiepTheo = null;
  cau.ca = c;
  cau.tu = { x: phao.x, y: phao.y };
  cau.buoc = 'len';
  cau.t = 0;
  cau.giu = false;
  cau.phaoDich = null;
  thanhKeo.hidden = true;
  day.clear();
  gonNuoc(phao.x, phao.y, 1.6);
  ca.texture = rig.anh(c.anh);
  ca.scale.x = nv.huong === 'trai' ? -1 : 1;
  ca.visible = true;
  nv.batDau('gioCa');
}

function veDay(g, nguoi, p, buoc) {
  g.clear();
  if (!['quang', 'cho', 'can', 'keo'].includes(buoc)) return;
  const ngon = nguoi.ngonCan(theGioi);
  if (!ngon) return;
  const cuoi = p.visible ? { x: p.x, y: p.y - 3 } : ngon;
  const chung = buoc === 'keo' ? 0 : buoc === 'can' ? 4 : 16;
  const giua = { x: (ngon.x + cuoi.x) / 2, y: (ngon.y + cuoi.y) / 2 + chung };
  g.moveTo(ngon.x, ngon.y).quadraticCurveTo(giua.x, giua.y, cuoi.x, cuoi.y).stroke({ color: 0xfbf6e8, width: 1, alpha: 0.9 });
  g.zIndex = nguoi.huong === 'len' ? 4 : 12;
}
function veHinhPhao(g) {
  g.clear();
  g.circle(0, 0, 4.4).fill({ color: 0xffffff }).stroke({ color: 0x5e3f28, width: 1 });
  g.moveTo(-4.4, 0).arc(0, 0, 4.4, Math.PI, 0).closePath().fill({ color: 0xe8483c });
  g.circle(0, 0, 4.4).stroke({ color: 0x5e3f28, width: 1 });
  g.rect(-0.6, -8, 1.2, 4).fill({ color: 0x5e3f28 });
  g.circle(-1.6, -1.8, 1).fill({ color: 0xffffff, alpha: 0.85 });
}
function veSong(dt) {
  gonSong.clear();
  for (let i = songs.length - 1; i >= 0; i--) {
    const s = songs[i];
    s.t += dt;
    const kk = s.t / 0.9;
    if (kk >= 1) {
      songs.splice(i, 1);
      continue;
    }
    const r = (5 + 20 * kk) * s.lon;
    gonSong.ellipse(s.x, s.y + 2, r, r * 0.42).stroke({ color: 0xffffff, width: 1.2, alpha: 0.7 * (1 - kk) });
  }
}

// người chơi khác: chờ, cá cắn, kéo, giơ cá khoe, quăng lại
const CA_NPC = Object.entries(rig.ca).filter(([id]) => G.loai(id)).map(([id, c]) => ({ id, ...c }));
function capNhatNguoi(n, dt) {
  n.t += dt;
  if (n.buoc === 'cho') {
    n.phao.position.set(n.dich.x, n.dich.y + 0.8 * Math.sin(n.t * 2.2));
    if (n.t > n.hen) Object.assign(n, { buoc: 'can', t: 0 }), n.nv.batDau('can'), gonNuoc(n.dich.x, n.dich.y, 1.1);
  } else if (n.buoc === 'can') {
    n.phao.position.set(n.dich.x + Math.sin(n.t * 40) * 0.8, n.dich.y + 4.5);
    if (n.t > 0.55) Object.assign(n, { buoc: 'keo', t: 0 }), n.nv.batDau('keo'), (n.nv.dangKeo = true);
  } else if (n.buoc === 'keo') {
    const kk = Math.min(1, n.t / 1.6);
    const bo = { x: n.nv.x, y: n.nv.y - 30 };
    n.phao.position.set(n.dich.x + (bo.x - n.dich.x) * kk * 0.5 + Math.sin(n.t * 9) * 3, n.dich.y + (bo.y - n.dich.y) * kk * 0.5);
    if ((n.t * 3) % 1 < dt * 3) gonNuoc(n.phao.x, n.phao.y, 0.7);
    if (kk >= 1) {
      const c = chon1(CA_NPC);
      const cm = c.cm[1] ? Math.round(ngauNhien(c.cm[0], c.cm[1])) : null;
      n.ca.texture = rig.anh(c.anh);
      n.ca.scale.x = n.nv.huong === 'phai' ? 1 : n.nv.huong === 'trai' ? -1 : 1;
      n.ca.visible = true;
      n.phao.visible = false;
      n.nv.dangKeo = false;
      n.nv.batDau('gioCa');
      Object.assign(n, { buoc: 'gio', t: 0 });
      chuBay({ x: n.nv.dinhDau(theGioi).x, y: n.nv.dinhDau(theGioi).y - 40 }, `+1 <b>${c.ten}</b>${cm ? ` · ${cm} cm` : ''}`, cm ? '' : 'nhat');
      themTin(`<b>${n.ten}</b> vừa câu được ${tenCa(c.id, cm)}`);
    }
  } else if (n.buoc === 'gio') {
    const tren = n.nv.dinhDau(theGioi);
    n.ca.position.set(tren.x, tren.y - 24 - 2 * Math.abs(Math.sin(n.t * 5)));
    if (n.t > 1.8) Object.assign(n, { buoc: 'quang', t: 0 }), (n.ca.visible = false), n.nv.batDau('quang');
  } else if (n.buoc === 'quang') {
    if (n.t > 0.75) {
      Object.assign(n, { buoc: 'cho', t: 0, hen: ngauNhien(20, 45) });
      n.phao.visible = true;
      gonNuoc(n.dich.x, n.dich.y, 1.2);
      n.nv.batDau('cho');
    }
  }
  n.nv.capNhat(dt, n.phao.visible ? n.phao.getGlobalPosition() : null);
  veDay(n.day, n.nv, n.phao, n.buoc === 'gio' ? 'khong' : n.buoc === 'quang' ? 'khong' : n.buoc);
  n.nv.zIndex = 10 + n.nv.y / 1000;
}

// ---------- vòng lặp ----------
function diChuyen(dt) {
  if (phimGiu.length && !chanDieuKhien()) {
    const h = PHIM[phimGiu[phimGiu.length - 1]];
    huyCau();
    duong = [];
    sauKhiToi = null;
    nv.datHuong(h);
    const [bx, by] = BUOC[h];
    const tiep = { x: nv.x + bx * TOC_DO * dt, y: nv.y + by * TOC_DO * dt };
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
        nv.datHuong(huongTheo(dx, dy));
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

const NHAN_NUT = { khong: 'Câu', quang: 'Chờ...', cho: 'Chờ...', can: 'Giật!', keo: 'Giữ để kéo', len: 'Dính!', khoe: 'Dính!' };
const GOI_Y = {
  khong: '<b>Bấm lối đá</b> để đi · <b>bấm mặt ao</b> để ra đó câu · <b>Space</b> hoặc nút tròn để quăng cần · <b>Enter</b> để chat',
  quang: 'Phao đang bay...',
  cho: 'Phao nổi rồi, <b>chờ phao chìm hẳn</b> mới giật nha. Phao nhấp nhấp là cá đang rỉa mồi.',
  can: '<b>Cá cắn!</b> Bấm <b>Space</b> hoặc nút tròn để giật ngay!',
  keo: '<b>Giữ Space</b> hoặc giữ nút tròn để kéo · buông ra thì cá kéo ngược lại',
  len: 'Dính rồi! Cá tự vào <b>giỏ</b>.',
  khoe: 'Dính rồi! Cá tự vào <b>giỏ</b>.',
};
function capNhatHtml() {
  const tren = raManHinh(nv.dinhDau(theGioi));
  bongBong.hidden = cau.buoc !== 'can';
  datCho(bongBong, { x: tren.x, y: tren.y - 6 });
  thanhKeo.hidden = cau.buoc !== 'keo';
  datCho(thanhKeo, { x: tren.x, y: tren.y - 10 });
  thanhKeo.firstChild.style.width = `${Math.round(kep(cau.tien, 0, 1) * 100)}%`;
  const nhan = NHAN_NUT[cau.buoc];
  if (nut.textContent !== nhan) nut.textContent = nhan;
  nut.classList.toggle('gap', cau.buoc === 'can');
  nut.classList.toggle('keo', cau.buoc === 'keo');
  nut.classList.toggle('mo', ['quang', 'cho', 'len', 'khoe'].includes(cau.buoc));
  const gy = duong.length || phimGiu.length ? GOI_Y.khong : GOI_Y[cau.buoc];
  if (goiY.innerHTML !== gy) goiY.innerHTML = gy;
  // tên trên đầu: ẩn khi có bong bóng, thanh kéo hoặc cá trên đầu
  const hienTen = G.S.caiDat.hienTen;
  theToi.hidden = !hienTen || ['can', 'keo', 'len', 'khoe'].includes(cau.buoc);
  theToi.firstChild.textContent = G.S.ten;
  theToi.querySelector('small').textContent = G.S.danhHieu;
  datCho(theToi, { x: tren.x, y: tren.y - 4 });
  if (toi.loi) datCho(toi.loi, { x: tren.x, y: tren.y - (theToi.hidden ? 12 : 42) });
  for (const n of NGUOI) {
    const p = raManHinh(n.nv.dinhDau(theGioi));
    n.the.hidden = !hienTen || n.buoc === 'gio';
    datCho(n.the, { x: p.x, y: p.y - 4 });
    if (n.loi) datCho(n.loi, { x: p.x, y: p.y - (n.the.hidden ? 12 : n.danhHieu ? 42 : 30) });
  }
  const pb = raManHinh(baNam.dinhDau(theGioi));
  theBaNam.hidden = !hienTen;
  datCho(theBaNam, { x: pb.x, y: pb.y - 4 });
}

let phongTo = 1;
function camera() {
  theGioi.scale.set(phongTo);
  if (phongTo === 1) {
    theGioi.position.set(0, 0);
    return;
  }
  theGioi.position.set(kep(W / 2 - nv.x * phongTo, W - W * phongTo, 0), kep(H / 2 - (nv.y - 50) * phongTo, H - H * phongTo, 0));
}

app.ticker.add((tk) => {
  const dt = Math.min(0.05, tk.deltaMS / 1000);
  diChuyen(dt);
  capNhatCau(dt);
  nv.capNhat(dt, phao.visible ? phao.getGlobalPosition() : null);
  nv.zIndex = 10 + nv.y / 1000;
  veDay(day, nv, phao, cau.buoc);
  for (const n of NGUOI) capNhatNguoi(n, dt);
  baNam.capNhat(dt, null);
  baNam.zIndex = 10 + baNam.y / 1000;
  veSong(dt);
  camera();
  capNhatHtml();
});

// ---------- nối GUI ----------
function apCaiDat(cd) {
  phongTo = cd.gocNhin;
  for (const n of NGUOI) if (!cd.hienChat && n.loi) (n.loi.remove(), (n.loi = null));
}
let daVao = false;
function vaoGame() {
  gui.classList.remove('o-chao');
  G.roiChao();
  theToi.firstChild.textContent = G.S.ten;
  if (daVao) return;
  daVao = true;
  setTimeout(() => hienLoa(G.tinLoa()[0]), 1200);
  datHieuUng();
  themTin('<b>Sáu_SàiGòn:</b> ai chỉ chỗ câu cá chép với');
  setTimeout(() => noi(NGUOI[1], 'ai chỉ chỗ câu cá chép với'), 2500);
}
// tin loa và lời chat thỉnh thoảng
setInterval(() => {
  if (!daVao || document.hidden) return;
  const n = chon1(NGUOI);
  if (n.buoc === 'cho') noi(n, chon1(LOI_CHAT));
}, 17000);
setInterval(() => {
  if (!daVao || document.hidden) return;
  hienLoa(chon1(G.tinLoa().slice(1)));
}, 48000);

G.ket({
  rig, nv,
  goi: {
    khopPixel, chuHud, apCaiDat, vaoGame,
    khiDoiMan: (ten) => {
      $('#chu-thich').hidden = true;
      if (ten === 'chao') gui.classList.add('o-chao');
      if (ten) phimGiu.length = 0;
    },
  },
});
pixelHoa($('#hud'));

// ---------- chú thích khi rê chuột ----------
const chuThich = $('#chu-thich');
document.addEventListener('pointerover', (e) => {
  const el = e.target.closest('[data-chu-thich]');
  if (!el || e.pointerType === 'touch') return;
  const r = el.getBoundingClientRect();
  chuThich.innerHTML = el.dataset.chuThich;
  chuThich.style.left = `${r.left + r.width / 2}px`;
  chuThich.style.top = `${r.top}px`;
  chuThich.hidden = false;
});
document.addEventListener('pointerout', (e) => {
  const el = e.target.closest('[data-chu-thich]');
  if (el && !el.contains(e.relatedTarget)) chuThich.hidden = true;
});
document.addEventListener('pointerdown', (e) => {
  if (!e.target.closest('#bang-moi, #nut-moi, .tui-tien')) $('#bang-moi').hidden = true;
});

// ---------- thanh Xem nhanh (chỉ có ở bản xem trước) ----------
const xemNhanh = $('#xem-nhanh');
const MAN_XEM = ['chao', 'gio-ca', 'can-cau', 'tu-do', 'so-ca', 'cho', 'ban-do', 'loa-phuong', 'ho-so', 'cai-dat', 'khoe', 'moi'];
function epCau(buoc) {
  if (G.dangMo()) G.dong();
  if (G.dangMoBen()) G.dongBen();
  duong = [];
  const { bo, dung } = choDungCau(kepVaoNuocGan(nv.position));
  const ra = { tren: [0, 150], duoi: [0, -170], trai: [150, 0], phai: [-150, 0] }[bo];
  const dich = gioiHanDich(dung, bo, { x: dung.x + ra[0], y: dung.y + ra[1] });
  nv.position.set(dung.x, dung.y);
  nv.datHuong(HUONG_RA_NUOC[bo]);
  Object.assign(cau, { buoc, t: 0, dich, bay: null, phaoGoc: { ...dich }, phaoDich: null, tien: 0.55, giu: true, rinh: [] });
  phao.position.set(dich.x, dich.y);
  phao.visible = true;
  nv.batDau(buoc);
}
const VIEC_XEM = {
  'ket-qua-hiem': ['Kết quả: Hiếm, lần đầu', () => G.mo('ket-qua', { id: 'ca-ro-phi-cong', cm: 27, lanDau: true })],
  'ket-qua-thuong': ['Kết quả: kỷ lục', () => G.mo('ket-qua', { id: 'ca-loc', cm: 69, kyLuc: true })],
  'ket-qua-rac': ['Kết quả: rác', () => G.mo('ket-qua', { id: 'dep-to-ong', cm: null })],
  'bao-ca': ['Báo cá thường', () => G.baoCa('ca-ro-dong', 15)],
  'ca-can': ['Cá cắn!', () => epCau('can')],
  'dang-keo': ['Đang kéo', () => epCau('keo')],
  loa: ['Tin loa phường', () => hienLoa(G.tinLoa()[1])],
  'xac-nhan': ['Xác nhận', () => G.mo('xac-nhan', { tieuDe: 'Bán hết 6 con cá Thường?', noiDung: 'Được <b>250 xu</b>. Cá Khá trở lên và rác vẫn nằm trong giỏ.', nut: 'Bán luôn', lam: 'chot-ban-thuong' })],
  'an-gui': ['Ẩn/hiện HUD', () => gui.classList.toggle('an-gui')],
};
function moXem(ma) {
  const u = new URL(location.href);
  u.searchParams.set('man', ma);
  history.replaceState(null, '', u);
  if (ma === 'moi') {
    if (G.dangMo()) G.dong();
    if ($('#bang-moi').hidden) G.mo('moi');
  } else if (MAN_XEM.includes(ma)) {
    if (G.dangMo() && ma !== 'chao') G.dong();
    if (ma === 'tu-do' && G.dangMoBen()) return;
    G.mo(ma);
  } else VIEC_XEM[ma]?.[1]();
}
xemNhanh.innerHTML = `<button class="nut-mo-dev">Xem nhanh các màn (bản xem trước)</button>
  <span class="nhan-dev">Màn:</span>${MAN_XEM.map((m) => `<button data-xem="${m}">${G.TEN_MAN[m]}</button>`).join('')}
  <span class="nhan-dev">Tình huống:</span>${Object.entries(VIEC_XEM).map(([m, [ten]]) => `<button data-xem="${m}">${ten}</button>`).join('')}
  <button data-thu-gon>Thu gọn</button>`;
xemNhanh.addEventListener('click', (e) => {
  const b = e.target.closest('button');
  if (!b) return;
  if (b.classList.contains('nut-mo-dev')) return xemNhanh.classList.toggle('thu-gon');
  if (b.hasAttribute('data-thu-gon')) return xemNhanh.classList.add('thu-gon');
  if (G.dangMo() === 'chao' && b.dataset.xem !== 'chao') vaoGame();
  moXem(b.dataset.xem);
});

// ---------- vào ----------
const man = new URLSearchParams(location.search).get('man');
if (man && man !== 'chao') {
  vaoGame();
  moXem(man);
} else G.mo('chao');
// móc cho việc chụp ảnh, quay clip của bản xem trước (caTiepTheo: ép con cá câu được lần tới)
const xemTruoc = { G, cau, nv, NGUOI, epCau, moXem, hienLoa, coGian: () => ({ k, tiMap }), caTiepTheo: null };
window.__xemTruoc = xemTruoc;
