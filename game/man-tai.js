// Màn tải (#dang-tai trong index.html): hiện từ lúc trang mở tới khi choi.js gọi xongManTai() (vào màn chào hoặc màn xe buýt).
// Nạp trước choi.js (module chạy theo thứ tự trong trang) nên bắt được mọi fetch của game.
// - Nền: cảnh pixel cắt từ Bến Cây Gạo (manTai của gui/du-lieu.json, gui/cong-cu/dung_man_tai.py), mỗi ô là n px thiết bị
//   nguyên, phủ kín màn, canh giữa (CSS vẽ trước bằng cover cho khỏi trống); phao nhấp nhô và vòng gợn bằng CSS steps.
// - Chữ, thanh tải trong #noi-tai: zoom như #gui (gui-co.js), khung và chữ đúng kiểu GUI pixel.
// - Tiến độ thật: request fetch (JSON, ảnh Pixi, rig) đã xong, cộng tài nguyên khác (script, css, ảnh) khi xong
//   (PerformanceObserver), chia cho tổng: lớn hơn của số đã bắt đầu và tổng lần mở trước (localStorage KHOA_TONG; lần đầu
//   TONG_DAU) vì game tìm thêm việc dần nên số đã bắt đầu lúc đầu còn nhỏ; thanh chỉ tiến; 100% khi xongManTai().
import { DUONG } from './du-lieu.js';
import { datCoGui } from './gui-co.js';

const $ = (s) => document.querySelector(s);
const tai = $('#dang-tai');
const canh = $('#dang-tai .canh-tai');
const thanh = $('#dang-tai .thanh > i');
const soTai = $('#dang-tai .so-tai');
const meoEl = $('#dang-tai .meo-tai');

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
function datCanh() {
  if (!MT || !tai.isConnected) return;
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
  canh.style.setProperty('--s', o(1));
  for (const [el, d, so] of [[canh.querySelector('.gon-tai'), MT.gon, MT.gon.so], [canh.querySelector('.phao-tai'), MT.phao, 1]]) {
    Object.assign(el.style, { left: o(d.x), top: o(d.y), width: o(d.w), height: o(d.h), backgroundSize: `${o(d.w * so)} ${o(d.h)}` });
    el.style.setProperty('--dai', o(d.w * so));
  }
}
let henMeo = 0;
duLieu.then((d) => {
  if (daXong) return;
  MT = d.manTai;
  const anh = (f) => `url(${new URL(f, DUONG.goc).href})`;
  canh.style.backgroundImage = anh(MT.nen.file);
  canh.querySelector('.phao-tai').style.backgroundImage = anh(MT.phao.file);
  canh.querySelector('.gon-tai').style.backgroundImage = anh(MT.gon.file);
  datCanh();
  const meo = d.meo || [];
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

// Gọi một lần khi game sẵn sàng hiện màn đầu: thanh đầy, mờ dần rồi gỡ khỏi trang, trả lại fetch gốc.
export function xongManTai() {
  if (daXong) return;
  try { localStorage.setItem(KHOA_TONG, String(tong)); } catch { /* không lưu được thì lần sau dùng TONG_DAU */ }
  daXong = true;
  veTienDo();
  clearInterval(henVe);
  clearInterval(henMeo);
  po.disconnect();
  if (window.fetch === fetchDem) window.fetch = fetchGoc;
  window.removeEventListener('resize', datCanh);
  window.removeEventListener('gui-doi-co', datCanh);
  tai.classList.add('tat');
  setTimeout(() => tai.remove(), 320);
}
