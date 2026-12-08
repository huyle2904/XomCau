// Cỡ GUI theo thiết bị: nơi DUY NHẤT quyết định cỡ lớp #gui (và #chu-thich).
// GUI là pixel kiểu bản cũ (khung, nút, icon pixel phóng nguyên lần): mọi cỡ trong CSS tính bằng px thiết kế, 1 pixel nghệ
// thuật của GUI = 2 px thiết kế; #gui được zoom k = n / (2 x DPR) nên mỗi pixel nghệ thuật là n px thiết bị, n nguyên.
//
// Hai kiểu bố cục (cách chọn n):
// - Máy tính (#gui không có lớp `dien-thoai`): như bản GUI pixel cũ, khung thiết kế khoảng 1600x860 thì n = 2 x DPR
//   (k = 1); s = min(rộng / 1600, cao / 860) (không nhỏ hơn 0,6), n = round(2 x DPR x s).
// - Điện thoại (cạnh ngắn dưới 500 px CSS, hoặc màn chạm cạnh ngắn dưới 600): cỡ như bản GUI mịn của điện thoại
//   (k mong muốn = cao / 400, kẹp 0,92 - 1,08, nên chữ nhỏ nhất 12 px thiết kế còn khoảng 11 - 13 px CSS) rồi lấy n
//   nguyên gần nhất với 2 x DPR x k đó; CSS gom HUD theo lớp `dien-thoai`.
// Lớp `gon`: khung thiết kế thấp hoặc hẹp (mọi điện thoại, laptop nhỏ); hộp thoại cuộn bên trong, HUD gọn.
//
// Chữ: chữ vector vẽ đúng độ phân giải màn; "chút pixel" ở viền cứng và bóng đặc lệch xuống, mọi độ lệch là số nguyên
// px thiết bị, không blur. Module đặt trên #gui: --d (1 px thiết bị tính bằng px thiết kế), --w1 (bề dày viền nhỏ), và
// danh sách text-shadow --tv1 (viền mảnh), --tv1b (viền mảnh + bóng), --tv2b (viền gấp đôi + bóng, tiêu đề), --tv2r (như
// tv2b, bóng đỏ thẫm, ruy băng), --tv4b (viền gấp bốn, logo). Bề dày viền nhỏ: 1 px thiết bị khi n < 4, n / 2 khi n >= 4
// (điện thoại DPR 3) để cùng tỉ lệ với chữ.
// Biến khác trên #gui: --k (hệ số zoom). gui-pixel.css đổi vùng an toàn --an-* (px CSS, đặt ở ung-dung/khung-chay.css)
// ra px thiết kế --at, --ap, --atr, --ad bằng cách chia --k.
//
// Dùng: import { datCoGui, heSoGui } from './gui-co.js'; gọi datCoGui() một lần lúc khởi động. Mỗi lần đổi cỡ
// (xoay máy, đổi cửa sổ, đổi DPR, thanh trình duyệt ẩn hiện) module tự tính lại, rồi phát sự kiện `gui-doi-co` trên
// window (detail: { k, n, dienThoai, gon, w, h, dpr }) để game đặt lại ảnh pixel nguyên lần (khopPixel).
// Toạ độ màn hình (px CSS) đổi sang toạ độ trong #gui: chia heSoGui().

const coGui = { k: 1, n: 2, dienThoai: false, gon: false, w: 0, h: 0, dpr: 1 };
let daNoi = false;

const kep = (v, a, b) => Math.min(b, Math.max(a, v));

export function laDienThoai(w = window.innerWidth, h = window.innerHeight) {
  const ngan = Math.min(w, h);
  const cham = matchMedia('(pointer: coarse)').matches;
  return ngan < 500 || (cham && ngan < 600);
}

// viền cứng và bóng đặc của chữ (xem đầu file); d = 1 px thiết bị tính bằng px thiết kế
function datVienChu(gui, n, d) {
  const w = Math.max(1, Math.floor(n / 2));
  const px = (v) => `${+(v * d).toFixed(5)}px`;
  const bong = (t, mauBong = null) => {
    const ds = [];
    for (let dy = -t; dy <= t; dy++) for (let dx = -t; dx <= t; dx++) if (Math.max(Math.abs(dx), Math.abs(dy)) === t) ds.push(`${px(dx)} ${px(dy)} 0 var(--vien)`);
    if (mauBong) for (let dy = t + 1; dy <= 2 * t; dy++) for (let dx = -t; dx <= t; dx++) ds.push(`${px(dx)} ${px(dy)} 0 ${mauBong}`);
    return ds.join(', ');
  };
  const kieu = gui.style;
  kieu.setProperty('--d', px(1));
  kieu.setProperty('--w1', px(w));
  if (document.body?.classList.contains('mem-ui')) {
    kieu.setProperty('--tv1', '0 1px 0 var(--vien), 1px 0 0 var(--vien), -1px 0 0 var(--vien), 0 -1px 0 var(--vien)');
    kieu.setProperty('--tv1b', '0 1.5px 0 var(--vien), 1px 0 0 var(--vien), -1px 0 0 var(--vien), 0 -1px 0 var(--vien), 0 2.5px 4px rgba(42,26,20,0.32)');
    kieu.setProperty('--tv2b', '0 2px 0 var(--vien), 1.5px 0 0 var(--vien), -1.5px 0 0 var(--vien), 0 -1.5px 0 var(--vien), 0 3.5px 6px rgba(42,26,20,0.35)');
    kieu.setProperty('--tv2r', '0 2px 0 #6e1a12, 1.5px 0 0 #6e1a12, -1.5px 0 0 #6e1a12, 0 -1.5px 0 #6e1a12, 0 3.5px 6px rgba(42,26,20,0.35)');
    kieu.setProperty('--tv4b', '0 3px 0 var(--vien), 2px 0 0 var(--vien), -2px 0 0 var(--vien), 0 -2px 0 var(--vien), 0 5px 10px rgba(42,26,20,0.4)');
    return;
  }
  kieu.setProperty('--tv1', bong(w));
  kieu.setProperty('--tv1b', bong(w, 'var(--vien)'));
  kieu.setProperty('--tv2b', bong(2 * w, 'var(--vien)'));
  kieu.setProperty('--tv2r', bong(2 * w, '#5a0f18'));
  kieu.setProperty('--tv4b', bong(4 * w, 'var(--vien)'));
}

// zoom một lớp phủ kín màn theo cỡ GUI: #gui và lớp chữ của màn tải (#noi-tai, game/man-tai.js) dùng chung cỡ
function datLop(el, { k, n, dpr, w, h, dienThoai, gon }) {
  el.style.zoom = k;
  el.style.width = `${w / k}px`;
  el.style.height = `${h / k}px`;
  el.style.setProperty('--k', String(k));
  // điện thoại: nút không chữ (ô gỗ, nút câu, mồi) thu thêm `scale: --z-nut` = (n - 1) / n (choi.css): mỗi pixel nghệ thuật n - 1
  // px thiết bị (vẫn nguyên), HUD bớt che màn; icon trong đó khớp lại theo hệ số này (choi.js datIcon)
  el.style.setProperty('--z-nut', String(dienThoai && n >= 3 ? Math.ceil(((n - 1) / n) * 1e6) / 1e6 : 1));
  el.classList.toggle('dien-thoai', dienThoai);
  el.classList.toggle('gon', gon);
  datVienChu(el, n, 1 / (k * dpr));
}

function tinh() {
  const gui = document.getElementById('gui');
  if (!gui) return;
  const w = window.innerWidth;
  const h = window.innerHeight;
  const dpr = window.devicePixelRatio || 1;
  const dienThoai = laDienThoai(w, h);
  const kMuon = dienThoai ? kep(h / 400, 0.92, 1.08) : Math.max(0.6, Math.min(w / 1600, h / 860));
  const n = Math.max(1, Math.round(2 * dpr * kMuon));
  // làm tròn LÊN 6 chữ số: viền khung là floor(px thiết kế x k x DPR) px thiết bị, sai số float xuống dưới số nguyên làm mất 1 px viền
  const k = Math.ceil((n / (2 * dpr)) * 1e6) / 1e6;
  const gon = dienThoai || h / k < 800 || w / k < 1300;
  const co = { k, n, dpr, w, h, dienThoai, gon };
  datLop(gui, co);
  const tai = document.getElementById('noi-tai');
  if (tai) datLop(tai, co);
  // chú thích khi rê chuột nằm ngoài #gui nhưng zoom cùng hệ số để khung chú thích cũng đúng bội số nguyên
  const chuThich = document.getElementById('chu-thich');
  if (chuThich) chuThich.style.zoom = k;
  const doi = k !== coGui.k || n !== coGui.n || dienThoai !== coGui.dienThoai || gon !== coGui.gon || w !== coGui.w || h !== coGui.h || dpr !== coGui.dpr;
  Object.assign(coGui, co);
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
