// Màn tải (#dang-tai trong index.html): hiện từ lúc trang mở tới khi choi.js gọi xongManTai() (vào màn chào hoặc màn xe buýt).
// Nạp trước choi.js (module chạy theo thứ tự trong trang) nên bắt được mọi fetch của game.
// - Nền: ảnh pixel làng ven sông có khe nứt thủy cung (manTai của gui/du-lieu.json, gui/cong-cu/dung_man_tai.py), mỗi ô là
//   n px thiết bị nguyên, phủ kín màn, canh giữa (CSS vẽ trước bằng cover cho khỏi trống). xongManTai({ giuNen }) giữ lớp nền
//   này làm nền màn chào (đặt ngay dưới #gui), boNenChao() gỡ khi vào game.
// - Logo ảnh pixel: mỗi ô logo là số nguyên px thiết bị (khung thấp nhỏ hơn).
// - Chữ, thanh tải trong #noi-tai: zoom như #gui (gui-co.js), khung và chữ đúng kiểu GUI pixel.
// - Tiến độ thật: request fetch (JSON, ảnh Pixi, rig) đã xong, cộng tài nguyên khác (script, css, ảnh) khi xong
//   (PerformanceObserver), chia cho tổng: lớn hơn của số đã bắt đầu và tổng lần mở trước (localStorage KHOA_TONG; lần đầu
//   TONG_DAU) vì game tìm thêm việc dần nên số đã bắt đầu lúc đầu còn nhỏ; thanh chỉ tiến; 100% khi xongManTai().
import { DUONG } from './du-lieu.js';
import { datCoGui, trangThaiCoGui } from './gui-co.js';
import { DEMO, IS_EN, LOADING_TIPS_EN, MEM, tr } from './i18n.js';

if (MEM) document.body.classList.add('mem-ui');
if (DEMO) document.body.classList.add('demo-ui');
document.documentElement.lang = IS_EN ? 'en' : 'vi';
document.title = tr('Aqua Rift — 2D Cozy Fishing Game', 'Khe Nứt Thủy Cung');

const $ = (s) => document.querySelector(s);
const tai = $('#dang-tai');
const canh = $('#dang-tai .canh-tai');
const logo = $('#dang-tai .logo-anh');
const logoMem = $('#dang-tai .logo-mem');
const logoPhu = $('#dang-tai .logo-phu');
const chuDangTai = $('#chu-dang-tai');
const thanh = $('#dang-tai .thanh > i');
const soTai = $('#dang-tai .so-tai');
const meoEl = $('#dang-tai .meo-tai');

if (MEM && logoMem) {
  logo.hidden = true;
  logoMem.hidden = false;
  logoMem.textContent = tr('AQUA RIFT', 'KHE NỨT THỦY CUNG');
}
if (logoPhu) logoPhu.innerHTML = tr('Cozy 2D Fishing · Walk, Dress Up &amp; <b>Cast Your Line</b>', 'câu cá chill, đôi khi dính... <b>Thủy Cung</b>');
if (chuDangTai) chuDangTai.textContent = tr('Loading Sunny Beach...', 'Đang vào xóm câu...');
const xoayP = document.querySelector('#man-xoay p');
if (xoayP && IS_EN) xoayP.innerHTML = 'Rotate your device to <b>landscape</b> to play';

let tong = 0;
let xong = 0;
let daXong = false;
const fetchGoc = window.fetch;
function fetchDem(...a) {
  if (daXong) return fetchGoc.apply(this, a);
  tong++;
  return fetchGoc.apply(this, a).finally(() => { xong++; });
}
window.fetch = fetchDem;
const po = new PerformanceObserver((ds) => {
  for (const e of ds.getEntries()) if (e.initiatorType !== 'fetch') { tong++; xong++; }
});
po.observe({ type: 'resource', buffered: true });

datCoGui();
const KHOA_TONG = 'xom-cau:man-tai:tong';
const TONG_DAU = 300; // cỡ số tài nguyên của lần mở đầu (đo 2026-10-05: khoảng 250-300, phần lớn là ảnh cá trong cảnh, atlas nhân vật pixel)
const tongCu = Number(localStorage.getItem(KHOA_TONG)) || TONG_DAU;
let hien = 0;
function veTienDo() {
  hien = Math.max(hien, daXong ? 1 : Math.min(0.99, xong / Math.max(tong, tongCu, 1)));
  // bề rộng theo bội 4 px thiết kế (một khúc của ảnh thanh-vang) để mép thanh không cắt lẻ pixel; width tính ra px thiết kế
  // (chưa zoom), trừ viền 6 px hai bên
  const rong = parseFloat(getComputedStyle(thanh.parentElement).width) - 12;
  thanh.style.width = `${Math.round((hien * rong) / 4) * 4}px`;
  soTai.textContent = `${Math.round(hien * 100)}%`;
}
const henVe = setInterval(veTienDo, 120);
veTienDo();

const duLieu = fetchGoc(DUONG.gui, { cache: 'no-cache' }).then((r) => (r.ok ? r.json() : Promise.reject(new Error(r.status))));
// mẹo dùng chung với màn xe buýt (choi.js)
export const meoGui = duLieu.then((d) => d.meo || [], () => []);

let MT = null;
// px thiết kế mỗi ô logo (logo 215x113 ô): khung thấp (điện thoại) nhỏ lại cho còn thấy cảnh
const LOGO_K = { thuong: 2.5, gon: 1 };
function datLogo() {
  const { k, dpr, gon } = trangThaiCoGui();
  const m = Math.max(1, Math.round(LOGO_K[gon ? 'gon' : 'thuong'] * k * dpr));
  logo.style.width = `${(MT.logo.w * m) / (k * dpr)}px`;
  logo.style.height = `${(MT.logo.h * m) / (k * dpr)}px`;
  // canh giữa có thể lệch nửa px thiết bị: dời cho góc logo trùng lưới px thiết bị
  logo.style.translate = '';
  const b = logo.getBoundingClientRect();
  const lech = (v) => (Math.round(v * dpr) - v * dpr) / (k * dpr);
  logo.style.translate = `${lech(b.left)}px ${lech(b.top)}px`;
}
function datCanh() {
  if (!MT || !canh.isConnected) return;
  if (logo.isConnected) datLogo();
  const dpr = window.devicePixelRatio || 1;
  const W = window.innerWidth * dpr;
  const H = window.innerHeight * dpr;
  const n = Math.max(1, Math.ceil(Math.max(W / MT.nen.w, H / MT.nen.h)));
  const px = (v) => `${v / dpr}px`;
  const o = (v) => px(v * n);
  Object.assign(canh.style, {
    left: px(Math.round((W - MT.nen.w * n) / 2)), top: px(Math.round((H - MT.nen.h * n) / 2)),
    width: o(MT.nen.w), height: o(MT.nen.h), backgroundSize: `${o(MT.nen.w)} ${o(MT.nen.h)}`,
  });
}
let henMeo = 0;
duLieu.then((d) => {
  if (daXong) return;
  MT = d.manTai;
  if (!MEM) {
    const anh = (f) => `url(${new URL(f, DUONG.goc).href})`;
    canh.style.backgroundImage = anh(MT.nen.file);
    datCanh();
  }
  const meo = IS_EN ? LOADING_TIPS_EN : (d.meo || []);
  if (!meo.length) return;
  let i = Math.floor(Math.random() * meo.length);
  const doi = () => {
    meoEl.textContent = meo[i++ % meo.length];
    meoEl.hidden = false;
    meoEl.classList.remove('moi');
    void meoEl.offsetWidth; // chạy lại hiệu ứng hiện
    meoEl.classList.add('moi');
  };
  doi();
  henMeo = setInterval(doi, 4500);
}).catch((e) => console.info('[xomCau màn tải]', e?.message || e));
window.addEventListener('resize', datCanh);
window.addEventListener('gui-doi-co', datCanh);

// Gọi một lần khi game sẵn sàng hiện màn đầu: thanh đầy, mờ dần rồi gỡ khỏi trang, trả lại fetch gốc. giuNen: giữ cảnh nền
// làm nền màn chào (chuyển ra ngay trước #gui: trên canvas cảnh, dưới GUI) tới khi boNenChao().
export function xongManTai({ giuNen = false } = {}) {
  if (daXong) return;
  try { localStorage.setItem(KHOA_TONG, String(tong)); } catch { /* không lưu được thì lần sau dùng TONG_DAU */ }
  daXong = true;
  veTienDo();
  clearInterval(henVe);
  clearInterval(henMeo);
  po.disconnect();
  if (window.fetch === fetchDem) window.fetch = fetchGoc;
  if (giuNen) {
    canh.classList.add('nen-chao');
    document.getElementById('gui').before(canh);
  } else boNenChao();
  tai.classList.add('tat');
  setTimeout(() => tai.remove(), 320);
}

export function boNenChao() {
  window.removeEventListener('resize', datCanh);
  window.removeEventListener('gui-doi-co', datCanh);
  if (!canh.classList.contains('nen-chao')) return;
  canh.classList.add('tat');
  setTimeout(() => canh.remove(), 320);
}
