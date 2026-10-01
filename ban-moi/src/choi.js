// Xóm Câu bản mới: bộ chạy game (README mục 1, 5). Cả cảnh một lưới ô: canvas cỡ ô (vw x vh), CSS phóng đúng s px
// thiết bị mỗi ô (image-rendering: pixelated), s = max(1, floor(min(rộng thiết bị / KHUNG.w, cao thiết bị / KHUNG.h))), KHUNG ở luat.js.
// Mọi texture nearest, mọi toạ độ vẽ và camera là ô nguyên; không xoay, không co giãn lẻ, chỉ lật ngang.
import { Application, TextureSource } from '../../src/vendor/pixi-8.21.0.min.js';
import { TI_LE, khopChu, pixelHoa } from '../../src/man-hinh/chu-pixel.js';
import { taiDuLieu, texCat, texFile } from './du-lieu.js';
import { NhanVat, taoBoNhanVat } from './nhan-vat.js';
import { taoCanh } from './canh.js';
import { taoCauCa } from './cau-ca.js';
import { buocTruot, huongTheo, kep, timDuong } from './hinh-hoc.js';
import { KHUNG, TAM_CAU, TOC_DO } from './luat.js';

TextureSource.defaultOptions.scaleMode = 'nearest';
const $ = (s) => document.querySelector(s);
const DEV = new URLSearchParams(location.search).has('dev');
const KHOA_LUU = 'xom-cau-ban-moi';
const TEN_NUOC = { song: 'sông', ao: 'ao', muong: 'mương', ruong: 'ruộng', sau: 'nước sâu' };
const TEN_HIEM = { rac: 'Rác', thuong: 'Thường', kha: 'Khá', hiem: 'Hiếm', quy: 'Quý', 'huyen-thoai': 'Huyền Thoại', 'than-thoai': 'Thần Thoại' };
const CHAM = matchMedia('(pointer: coarse)').matches;

window.addEventListener('error', (e) => console.error('Lỗi:', e.message));

// ---------- dữ liệu ----------
const du = await taiDuLieu();
const bo = await taoBoNhanVat(du.nhanVat);
const canh = await taoCanh(du, bo);
const { M, W, H, nuoc, vc, luoi } = canh;

// ---------- lưu ----------
const S = { xu: 0, gio: [], gioi: 'nam', mau: {}, iDo: 0, x: null, y: null, huong: null };
try { Object.assign(S, JSON.parse(localStorage.getItem(KHOA_LUU) || '{}')); } catch { /* bỏ bản lưu hỏng */ }
// chỗ đứng chỉ hợp lệ với đúng map đã lưu (đổi lưới hoặc map thật thay map tạm thì về spawn)
const maMap = `${M.id}:${W}x${H}`;
const luu = () => {
  S.x = Math.round(nv.x);
  S.y = Math.round(nv.y);
  S.huong = nv.huong;
  S.map = maMap;
  localStorage.setItem(KHOA_LUU, JSON.stringify(S));
};

// ---------- người chơi ----------
const nv = new NhanVat(bo, { dau: bo.dau[S.gioi] ? S.gioi : 'nam', mau: S.mau });
{
  const coLuu = S.x != null && S.map === maMap && vc.chanDiDuoc(S.x, S.y);
  nv.x = coLuu ? S.x : M.spawn.x;
  nv.y = coLuu ? S.y : M.spawn.y;
  nv.datHuong(coLuu && S.huong ? S.huong : M.spawn.huong || 'xuong');
  if (!vc.chanDiDuoc(nv.x, nv.y)) {
    const g = luoi.gan(nv.x, nv.y, 60);
    if (g) Object.assign(nv, luoi.tam(g.c, g.r));
  }
  nv.ve();
  canh.lopY.addChild(nv.c);
}

// ---------- Pixi ----------
const canvas = $('#san');
const app = new Application();
await app.init({ canvas, width: KHUNG.w, height: KHUNG.h, resolution: 1, autoDensity: false, antialias: false, roundPixels: true, background: '#17773E' });
app.stage.addChild(canh.goc);
if (DEV) canh.veDev();

// ---------- lưới màn hình ----------
const gui = $('#gui');
const L = { s: 1, vw: KHUNG.w, vh: KHUNG.h, devW: 0, devH: 0, dpr: 1, g: 2, k: 1, camX: 0, camY: 0 };
let coThietBi = null; // cỡ px thiết bị đo bằng ResizeObserver (chính xác hơn innerWidth x DPR)

function khopPixel(goc) {
  for (const el of goc.querySelectorAll('img[data-k]')) {
    const dat = () => {
      const n = Math.max(1, Math.round(Number(el.dataset.k) * L.k * L.dpr));
      el.style.width = `${(el.naturalWidth * n) / (L.k * L.dpr)}px`;
      el.style.height = `${(el.naturalHeight * n) / (L.k * L.dpr)}px`;
    };
    if (el.complete && el.naturalWidth) dat();
    else el.addEventListener('load', dat, { once: true });
  }
}

function coGian() {
  const dpr = window.devicePixelRatio || 1;
  const cw = window.innerWidth, ch = window.innerHeight;
  // cỡ đo bằng ResizeObserver chỉ dùng khi khớp innerWidth x DPR (lệch do làm tròn); trình duyệt giả lập DPR có thể báo sai
  const hop = (a, b) => a && Math.abs(a - b) <= 2;
  const devW = hop(coThietBi?.w, cw * dpr) ? coThietBi.w : Math.round(cw * dpr);
  const devH = hop(coThietBi?.h, ch * dpr) ? coThietBi.h : Math.round(ch * dpr);
  // README mục 1: làm tròn (không lấy sàn) để cửa sổ cỡ vừa vẫn x2; và đủ lớn để khung nhìn không bao giờ rộng hơn map
  // (không còn dải nền quanh map). Map là của cảnh đang chạy (W, H), đổi map thì gọi lại coGian.
  const s = Math.max(1, Math.round(Math.min(devW / KHUNG.w, devH / KHUNG.h)), Math.ceil(Math.max(devW / W, devH / H)));
  const vw = Math.ceil(devW / s), vh = Math.ceil(devH / s);
  Object.assign(L, { s, vw, vh, devW, devH, dpr });
  app.renderer.resize(vw, vh);
  canvas.style.width = `${(vw * s) / dpr}px`;
  canvas.style.height = `${(vh * s) / dpr}px`;
  // GUI: g px thiết bị mỗi pixel nghệ thuật GUI (2 px thiết kế), k = zoom của #gui
  const g = Math.max(1, Math.round(2 * dpr * kep(ch / 800, 0.8, 1.6)));
  const k = g / (2 * dpr);
  Object.assign(L, { g, k });
  gui.style.zoom = k;
  gui.style.width = `${cw / k}px`;
  gui.style.height = `${ch / k}px`;
  gui.classList.toggle('thap', ch / k < 600);
  TI_LE.k = k;
  khopPixel(gui);
  khopChu(gui);
}
try {
  new ResizeObserver(([e]) => {
    const b = e.devicePixelContentBoxSize?.[0];
    coThietBi = b ? { w: b.inlineSize, h: b.blockSize } : null;
    coGian();
  }).observe(document.documentElement, { box: 'device-pixel-content-box' });
} catch {
  window.addEventListener('resize', coGian);
}
const theoDpr = () => matchMedia(`(resolution: ${window.devicePixelRatio || 1}dppx)`).addEventListener('change', () => { coGian(); theoDpr(); }, { once: true });
theoDpr();
coGian();

function camera() {
  // khung nhìn không lớn hơn map (xem coGian), nên camera luôn kẹp trong map
  const cx = kep(Math.round(nv.x - L.vw / 2), 0, Math.max(0, W - L.vw));
  // camera nhắm giữa thân người (nửa khung nhân vật trên chân)
  const cy = kep(Math.round(nv.y - bo.def.neo[1] / 2 - L.vh / 2), 0, Math.max(0, H - L.vh));
  L.camX = cx;
  L.camY = cy;
  canh.goc.position.set(-cx, -cy);
}
// ô thế giới -> px thiết kế của #gui
const raGui = (x, y) => ({ x: ((x - L.camX) * L.s) / L.dpr / L.k, y: ((y - L.camY) * L.s) / L.dpr / L.k });

// ---------- HUD ----------
const goiY = $('#goi-y');
let goiYTam = null;
function datGoiY(chu, giay = 2.5) { goiYTam = { chu, het: performance.now() + giay * 1000 }; }
const phim = (p) => `<span class="phim">${p}</span>`;

function chuBay(x, y, html, lop = '') {
  const p = raGui(x, y);
  const el = document.createElement('div');
  el.className = `chu-bay vien-chu ${lop}`;
  el.innerHTML = html;
  el.style.left = `${Math.round(p.x / 2) * 2}px`;
  el.style.top = `${Math.round(p.y / 2) * 2}px`;
  $('#lop-chu').append(el);
  setTimeout(() => el.remove(), 1700);
}

function capNhatHud() {
  $('#so-xu').textContent = String(S.xu);
  $('#dem-gio').textContent = S.gio.length ? String(S.gio.length) : '';
  $('#ten-gioi').textContent = S.gioi === 'nu' ? 'Nữ' : 'Nam';
}

const lopGiua = $('#lop-giua');
let dongLop = null;
function moLop(html, khiDong) {
  lopGiua.innerHTML = html;
  lopGiua.hidden = false;
  khopPixel(lopGiua);
  pixelHoa(lopGiua);
  dongLop = () => {
    lopGiua.hidden = true;
    lopGiua.innerHTML = '';
    dongLop = null;
    khiDong?.();
  };
  for (const b of lopGiua.querySelectorAll('[data-dong]')) b.addEventListener('click', () => dongLop?.());
  lopGiua.onclick = (e) => { if (e.target === lopGiua) dongLop?.(); };
}

const anhX1 = (id) => `../03-asset-xu-ly/x1/${id}.png`;
const doiAnhLoi = (goc) => {
  for (const img of goc.querySelectorAll('img[data-du-phong]')) {
    img.addEventListener('error', () => {
      img.src = new URL(img.dataset.duPhong, new URL('../', import.meta.url)).href;
    }, { once: true });
  }
};

function moKetQua(kq) {
  const c = du.ca[kq.id] || {};
  moLop(`
    <div class="the-kq k-go">
      <span class="ruy-bang"><img class="px" src="../03-asset-xu-ly/gui/icon/vay-ca-20.png" data-k="2" alt=""><span data-px="ruy">${kq.rac ? 'Vớt được rác!' : 'Câu được rồi!'}</span></span>
      <div class="k-giay" style="width: 100%; display: grid; gap: 8px; justify-items: center;">
        <div class="anh" style="--mau: var(--r-${c.hiem || 'thuong'})"><img class="px" src="${anhX1(kq.id)}" data-du-phong="${c.file || ''}" data-k="4" alt=""></div>
        <b data-px="tieu-de">${kq.ten}</b>
        <div class="so"><span class="nhan-hiem" style="--mau: var(--r-${c.hiem || 'thuong'})">${TEN_HIEM[c.hiem] || ''}</span>${kq.cm ? `<span><b>${kq.cm}</b> cm</span>` : ''}<span><img class="px" src="../03-asset-xu-ly/gui/icon/xu-12.png" data-k="2" alt=""> <b>${c.gia ?? 0}</b></span></div>
        <div class="meo">Câu ở ${TEN_NUOC[kq.loai] || kq.loai || 'nước'} · đã vào giỏ</div>
      </div>
      <div class="hang-nut"><button class="nut-chinh" data-dong>Cất vào giỏ</button></div>
    </div>`);
  doiAnhLoi(lopGiua);
}

function moGio() {
  const tong = S.gio.reduce((s, f) => s + (du.ca[f.id]?.gia ?? 0), 0);
  const ds = S.gio.map((f) => {
    const c = du.ca[f.id] || {};
    return `<div class="dong k-giay"><img class="px" src="${anhX1(f.id)}" data-du-phong="${c.file || ''}" data-k="1" alt=""><span>${c.ten || f.id}${f.cm ? ` · ${f.cm} cm` : ''}</span><span class="nhan-hiem" style="--mau: var(--r-${c.hiem || 'thuong'}); flex: none;">${TEN_HIEM[c.hiem] || ''}</span></div>`;
  }).join('');
  moLop(`
    <div class="bang-gio k-go">
      <span class="ruy-bang" style="justify-self: center;"><img class="px" src="../03-asset-xu-ly/gui/icon/gio-ca-20.png" data-k="2" alt=""><span data-px="ruy">Giỏ cá</span></span>
      <div class="ds">${ds || '<div class="trong k-giay">Giỏ còn trống. Ra mép nước câu đi!</div>'}</div>
      <div class="hang-nut">${S.gio.length ? `<button class="nut-chinh" id="ban-het">Bán hết: ${tong} xu</button>` : ''}<button class="nut-phu" data-dong>Đóng</button></div>
    </div>`);
  doiAnhLoi(lopGiua);
  $('#ban-het')?.addEventListener('click', () => {
    S.xu += tong;
    S.gio = [];
    luu();
    capNhatHud();
    dongLop?.();
    const d = nv.dinhDau();
    chuBay(d.x, d.y - 6, `+${tong} xu`);
  });
}

// Tủ đồ: không có doiMau thì không có món nào đổi được (ẩn nút); đầu liền thân hoặc thiếu đầu nữ thì ẩn nút nam, nữ.
const coDoiDo = bo.coDoiMau;
const coDoiGioi = bo.coDau && !!bo.dau.nam && !!bo.dau.nu;
$('#nut-do').hidden = !coDoiDo;
$('#nut-gioi').hidden = !coDoiGioi;
// đổi lần lượt áo, quần (theo ô đồ của nhan-vat.json), dép đổi cùng nhịp áo; ô da giữ món mặc định
function doiDo() {
  if (!coDoiDo) return;
  const ds = (o) => bo.monTheoO(o);
  const [ao, quan, dep] = [ds('ao'), ds('quan'), ds('dep')];
  S.iDo = (S.iDo + 1) % Math.max(1, ao.length * Math.max(1, quan.length));
  S.mau = {
    ...(ao.length && { ao: ao[S.iDo % ao.length] }),
    ...(quan.length && { quan: quan[Math.floor(S.iDo / Math.max(1, ao.length)) % quan.length] }),
    ...(dep.length && { dep: dep[S.iDo % dep.length] }),
  };
  nv.datDo({ dau: nv.kieuDau, non: null, mau: S.mau });
  luu();
}
function doiGioi() {
  if (!coDoiGioi) return;
  S.gioi = S.gioi === 'nu' ? 'nam' : 'nu';
  nv.datDo({ dau: S.gioi, non: null, mau: S.mau });
  capNhatHud();
  luu();
}
$('#nut-gio').addEventListener('click', moGio);
$('#nut-do').addEventListener('click', doiDo);
$('#nut-gioi').addEventListener('click', doiGioi);

// ---------- câu ----------
const texCaNho = new Map();
const cauCa = taoCauCa(canh, nv, du.ca, {
  texCa(id) {
    return texCaNho.get(id) || { tex: null, neo: [0, 0] };
  },
  khiDuoc(id, cm) {
    S.gio.push({ id, cm });
    luu();
    capNhatHud();
    const c = du.ca[id] || {};
    return { id, cm, ten: c.ten || id, rac: c.hiem === 'rac', loai: cauCa.cau.loai };
  },
  moKetQua,
  chuBay,
  goiY: datGoiY,
  diToi,
  viTriBo(x, y) {
    const o = luoi.gan(x, y, 60, (c, r) => {
      const p = luoi.tam(c, r);
      return nuoc.khoangCach(p.x, p.y) <= TAM_CAU - 3;
    });
    return o && luoi.tam(o.c, o.r);
  },
});
// ảnh cá trong cảnh: tải trước
await Promise.all(Object.entries(du.ca).map(async ([id, c]) => {
  try {
    const t = await texFile(c.file);
    texCaNho.set(id, { tex: texCat(t, [0, 0, t.width, t.height]), neo: c.neo || [t.width >> 1, t.height >> 1] });
  } catch (e) {
    console.warn(e.message);
  }
}));

// ---------- đi ----------
let duong = null;
let xongDuong = null;
let lanTimLai = 0;
function diToi(x, y, xong = null, timLai = false) {
  if (!timLai) lanTimLai = 0;
  const p = timDuong(luoi, vc.chanDiDuoc, nv.x, nv.y, x, y);
  if (!p) return false;
  duong = p;
  xongDuong = xong;
  if (!p.length) {
    duong = null;
    xongDuong = null;
    xong?.();
  }
  return true;
}

const phimGiu = new Set();
const PHIM_DI = { KeyW: [0, -1], ArrowUp: [0, -1], KeyS: [0, 1], ArrowDown: [0, 1], KeyA: [-1, 0], ArrowLeft: [-1, 0], KeyD: [1, 0], ArrowRight: [1, 0] };
window.addEventListener('keydown', (e) => {
  if (e.target.closest?.('input, textarea')) return;
  if (dongLop) {
    if (['Space', 'Enter', 'Escape'].includes(e.code) || (e.code === 'KeyB' && !lopGiua.querySelector('.the-kq'))) {
      e.preventDefault();
      if (!e.repeat) dongLop();
    }
    return;
  }
  if (PHIM_DI[e.code]) {
    phimGiu.add(e.code);
    e.preventDefault();
  } else if (e.code === 'Space') {
    e.preventDefault();
    if (!e.repeat) cauCa.nhanNut();
  } else if (e.code === 'Escape') cauCa.huyCau();
  else if (e.code === 'KeyB') moGio();
  else if (e.code === 'KeyT') doiDo();
  else if (e.code === 'KeyG') doiGioi();
});
window.addEventListener('keyup', (e) => {
  phimGiu.delete(e.code);
  if (e.code === 'Space') cauCa.thaNut();
});
window.addEventListener('blur', () => { phimGiu.clear(); cauCa.thaNut(); });

const nutCau = $('#nut-cau');
nutCau.addEventListener('pointerdown', (e) => {
  e.preventDefault();
  nutCau.setPointerCapture?.(e.pointerId);
  cauCa.nhanNut();
});
nutCau.addEventListener('pointerup', () => cauCa.thaNut());
nutCau.addEventListener('pointercancel', () => cauCa.thaNut());

canvas.addEventListener('pointerdown', (e) => {
  if (dongLop) return;
  e.preventDefault();
  const x = Math.floor((e.clientX * L.dpr) / L.s) + L.camX;
  const y = Math.floor((e.clientY * L.dpr) / L.s) + L.camY;
  const buoc = cauCa.cau.buoc;
  if (buoc === 'can' || buoc === 'keo') {
    canvas.setPointerCapture?.(e.pointerId);
    cauCa.nhanNut();
    return;
  }
  if (buoc !== 'khong') cauCa.huyCau();
  duong = null;
  if (nuoc.trenNuoc(x, y) && !vc.chanDiDuoc(x, y)) {
    cauCa.batDauCau({ x, y });
    return;
  }
  if (!diToi(x, y)) datGoiY('Không đi tới chỗ đó được');
});
canvas.addEventListener('pointerup', () => cauCa.thaNut());
canvas.addEventListener('pointercancel', () => cauCa.thaNut());
canvas.addEventListener('contextmenu', (e) => e.preventDefault());

function capNhatDi(dt) {
  let dx = 0, dy = 0;
  for (const k of phimGiu) {
    dx += PHIM_DI[k][0];
    dy += PHIM_DI[k][1];
  }
  let muc = null;
  if (dx || dy) {
    duong = null;
    xongDuong = null;
    if (cauCa.dangCau()) cauCa.huyCau();
    const l = Math.hypot(dx, dy);
    muc = { dx: dx / l, dy: dy / l, xa: Infinity };
  } else if (duong) {
    const p = duong[0];
    const ddx = p.x - nv.x, ddy = p.y - nv.y;
    const l = Math.hypot(ddx, ddy);
    if (l < 0.01) muc = { dx: 0, dy: 0, xa: 0 };
    else muc = { dx: ddx / l, dy: ddy / l, xa: l };
  }
  if (!muc) {
    if (nv.tuThe === 'di') nv.batDau('dung');
    return 0;
  }
  const b = Math.min(TOC_DO * dt, muc.xa);
  let di = 0;
  let tien = 0; // quãng tiến theo hướng muốn đi
  if (b > 0) {
    const r = buocTruot(vc.chanDiDuoc, nv.x, nv.y, muc.dx * b, muc.dy * b);
    if (r) {
      di = Math.hypot(r[0] - nv.x, r[1] - nv.y);
      tien = (r[0] - nv.x) * muc.dx + (r[1] - nv.y) * muc.dy;
      [nv.x, nv.y] = r;
    }
    if (muc.dx || muc.dy) nv.datHuong(huongTheo(muc.dx, muc.dy));
  }
  if (duong) {
    if (Math.hypot(duong[0].x - nv.x, duong[0].y - nv.y) < 0.5) {
      duong.shift();
      lanTimLai = 0;
      if (!duong.length) {
        duong = null;
        const f = xongDuong;
        xongDuong = null;
        nv.batDau('dung');
        f?.();
        return di;
      }
    } else if (b > 0 && tien < b * 0.3) {
      // kẹt (chỉ trượt dọc vật, không tiến): tìm lại đường từ chỗ đang đứng (tối đa 3 lần), không được thì bỏ
      const dich = duong[duong.length - 1];
      const f = xongDuong;
      duong = null;
      xongDuong = null;
      if (lanTimLai++ < 3) diToi(dich.x, dich.y, f, true);
    }
  }
  if (di) nv.batDau('di');
  else if (nv.tuThe === 'di') nv.batDau('dung');
  return di;
}

// ---------- vòng chính ----------
let fps = 60;
let henLuu = 0;
const devEl = $('#dev');
devEl.hidden = !DEV;

function capNhatNut() {
  const b = cauCa.cau.buoc;
  const gan = cauCa.ganNuoc();
  nutCau.className = `nut-cau ${b === 'quang' || b === 'cho' ? 'cho' : b === 'can' ? 'gap' : ['keo', 'len', 'khoe'].includes(b) ? 'keo' : !gan ? 'xa' : ''}`;
  const nhan = { khong: 'Câu', quang: 'Chờ', cho: 'Chờ', can: 'Giật!', keo: 'Kéo', len: 'Được!', khoe: 'Được!' }[b] || 'Câu';
  if (nutCau.textContent !== nhan) nutCau.textContent = nhan;
  const tk = $('#thanh-keo');
  tk.hidden = b !== 'keo';
  if (b === 'keo') tk.querySelector('i').style.width = `${Math.round(cauCa.tienKeo() * 82) * 2}px`;

  let chu;
  if (goiYTam && performance.now() < goiYTam.het) chu = `<span class="noi">${goiYTam.chu}</span>`;
  else if (b === 'cho' || b === 'quang') chu = 'Chờ cá cắn... phao chìm thì giật!';
  else if (b === 'can') chu = `<span class="noi">Cá cắn!</span> Bấm ${CHAM ? 'nút Giật' : phim('Space')} ngay`;
  else if (b === 'keo') chu = `Giữ ${CHAM ? 'nút Kéo' : phim('Space')} để kéo, thả ra thì cá vùng chạy`;
  else if (b === 'khong' && gan) {
    const g = nuoc.ganNhat(nv.x, nv.y);
    const loai = g && nuoc.loai(g.x, g.y);
    chu = `Gần ${TEN_NUOC[loai] || 'nước'} rồi: ${CHAM ? 'bấm nút Câu hoặc chạm lên nước' : `${phim('Space')} để quăng, hoặc bấm lên nước`}`;
  } else if (b === 'khong') {
    chu = `<span class="noi">Lại gần nước để câu.</span> ${CHAM ? 'Chạm để đi, chạm lên nước để ra bờ câu' : `${phim('W')}${phim('A')}${phim('S')}${phim('D')} hoặc bấm chuột để đi, bấm lên nước để ra bờ câu`}`;
  } else chu = '';
  if (goiY.dataset.chu !== chu) {
    goiY.dataset.chu = chu;
    goiY.innerHTML = chu;
  }
}

app.ticker.add((tk) => {
  const dt = Math.min(0.05, tk.deltaMS / 1000);
  fps = fps * 0.95 + (1000 / Math.max(1, tk.deltaMS)) * 0.05;
  const di = dongLop ? 0 : capNhatDi(dt);
  cauCa.capNhat(dt);
  nv.capNhat(dt, di);
  canh.capNhat(dt, nv);
  camera();
  capNhatNut();
  henLuu += dt;
  if (henLuu > 3) {
    henLuu = 0;
    luu();
  }
  if (DEV) {
    const d = nuoc.khoangCach(nv.x, nv.y);
    const g = nuoc.ganNhat(nv.x, nv.y);
    devEl.textContent = [
      `s ${L.s} · khung ${L.vw}x${L.vh} ô · thiết bị ${L.devW}x${L.devH} · DPR ${L.dpr}`,
      `GUI ${L.g} px/ô GUI · zoom ${L.k.toFixed(4)} · cam ${L.camX},${L.camY}`,
      `chân ${Math.round(nv.x)},${Math.round(nv.y)} · ${nv.huong} ${nv.tuThe} · nước ${d.toFixed(1)} ô (${(g && nuoc.loai(g.x, g.y)) || '-'})`,
      `câu: ${cauCa.cau.buoc} · ${Math.round(fps)} fps`,
      `dữ liệu: map ${du.tam.map ? 'tạm' : 'thật'} · nhân vật ${du.tam.nhanVat ? 'tạm' : 'thật'} · cá ${du.tam.ca ? 'tạm' : 'thật'}`,
    ].join('\n');
  }
});
window.addEventListener('beforeunload', luu);
document.addEventListener('visibilitychange', () => { if (document.hidden) luu(); });

capNhatHud();
camera();
$('#dang-tai').remove();
await pixelHoa(gui);
khopPixel(gui);

// móc cho script kiểm thử trong trình duyệt
window.xomCauMoi = {
  L, nv, canh, cauCa, du, S,
  dichChuyen(x, y, huong) {
    cauCa.huyCau();
    duong = null;
    nv.x = x;
    nv.y = y;
    if (huong) nv.datHuong(huong);
    nv.ve();
    camera();
  },
  diToi,
  trangThai: () => ({ buoc: cauCa.cau.buoc, x: nv.x, y: nv.y, huong: nv.huong, tuThe: nv.tuThe, gan: cauCa.ganNuoc(), nuoc: nuoc.khoangCach(nv.x, nv.y), xu: S.xu, gio: S.gio.length, dangMo: !!dongLop, s: L.s, vw: L.vw, vh: L.vh }),
  dongLop: () => dongLop?.(),
};
