// Cỡ GUI theo thiết bị: nơi DUY NHẤT quyết định cỡ lớp #gui (và #chu-thich).
// GUI là chữ, khung mịn (không pixel) nên hệ số k không cần nguyên lần; mọi cỡ trong CSS tính bằng px thiết kế, #gui
// được zoom k lần và rộng, cao đúng khung nhìn chia k.
//
// Hai kiểu bố cục:
// - Máy tính (#gui không có lớp `dien-thoai`): khung thiết kế khoảng 1600x860 thì k = 1; k kẹp 0,9 - 1,3 để chữ
//   không quá nhỏ ở laptop thấp (chữ phụ 12 px thiết kế còn 10,8 px CSS), không quá to ở màn lớn. HUD đủ 8 nút.
// - Điện thoại (cạnh ngắn dưới 500 px CSS, hoặc màn chạm cạnh ngắn dưới 600): GUI thiết kế theo px CSS của điện
//   thoại ngang (cao 375 - 430), k = cao / 400 kẹp 0,92 - 1,08 nên chữ nhỏ nhất (12 px thiết kế) còn khoảng 11 - 13 px
//   CSS, nút chạm nhỏ nhất (44 px thiết kế) khoảng 40 - 47 px CSS. CSS gom HUD theo lớp `dien-thoai`.
// Lớp `gon`: khung thiết kế thấp hoặc hẹp (mọi điện thoại, laptop nhỏ); hộp thoại cuộn bên trong, HUD gọn.
// Biến CSS trên #gui: --k (hệ số). gui.css đổi vùng an toàn --an-trai, --an-phai, --an-tren, --an-duoi (px CSS, game
// đặt trên :root, mặc định 0) ra px thiết kế --at, --ap, --atr, --ad bằng cách chia --k.
//
// Dùng: import { datCoGui, heSoGui } from './gui-co.js'; gọi datCoGui() một lần lúc khởi động. Mỗi lần đổi cỡ
// (xoay máy, đổi cửa sổ, đổi DPR, thanh trình duyệt ẩn hiện) module tự tính lại, rồi phát sự kiện `gui-doi-co` trên
// window (detail: { k, dienThoai, gon, w, h, dpr }) để game đặt lại những gì phụ thuộc cỡ (ảnh pixel nguyên lần...).
// Toạ độ màn hình (px CSS) đổi sang toạ độ trong #gui: chia heSoGui().

const coGui = { k: 1, dienThoai: false, gon: false, w: 0, h: 0, dpr: 1 };
let daNoi = false;

const kep = (v, a, b) => Math.min(b, Math.max(a, v));

export function laDienThoai(w = window.innerWidth, h = window.innerHeight) {
  const ngan = Math.min(w, h);
  const cham = matchMedia('(pointer: coarse)').matches;
  return ngan < 500 || (cham && ngan < 600);
}

function tinh() {
  const gui = document.getElementById('gui');
  if (!gui) return;
  const w = window.innerWidth;
  const h = window.innerHeight;
  const dpr = window.devicePixelRatio || 1;
  const dienThoai = laDienThoai(w, h);
  const k = Math.round((dienThoai ? kep(h / 400, 0.92, 1.08) : kep(Math.min(w / 1600, h / 860), 0.9, 1.3)) * 1e4) / 1e4;
  const gon = dienThoai || h / k < 800 || w / k < 1300;
  gui.style.zoom = k;
  gui.style.width = `${w / k}px`;
  gui.style.height = `${h / k}px`;
  gui.style.setProperty('--k', String(k));
  gui.classList.toggle('dien-thoai', dienThoai);
  gui.classList.toggle('gon', gon);
  const chuThich = document.getElementById('chu-thich');
  if (chuThich) chuThich.style.zoom = k;
  const doi = k !== coGui.k || dienThoai !== coGui.dienThoai || gon !== coGui.gon || w !== coGui.w || h !== coGui.h || dpr !== coGui.dpr;
  Object.assign(coGui, { k, dienThoai, gon, w, h, dpr });
  if (doi) window.dispatchEvent(new CustomEvent('gui-doi-co', { detail: { ...coGui } }));
}

function theoDpr() {
  matchMedia(`(resolution: ${window.devicePixelRatio || 1}dppx)`).addEventListener('change', () => { tinh(); theoDpr(); }, { once: true });
}

// Tính và đặt cỡ #gui ngay, rồi tự theo dõi đổi cỡ. Gọi nhiều lần cũng chỉ gắn theo dõi một lần.
export function datCoGui() {
  tinh();
  if (daNoi) return { ...coGui };
  daNoi = true;
  window.addEventListener('resize', tinh);
  window.addEventListener('orientationchange', () => setTimeout(tinh, 50));
  window.visualViewport?.addEventListener('resize', tinh);
  theoDpr();
  return { ...coGui };
}

// Hệ số zoom hiện tại của #gui: 1 px thiết kế = heSoGui() px CSS.
export const heSoGui = () => coGui.k;
// Ảnh chụp trạng thái cỡ hiện tại.
export const trangThaiCoGui = () => ({ ...coGui });
