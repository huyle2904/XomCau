// Cần đi nổi cho màn chạm (README mục Phím, chạm). Chạm chỗ trống nửa trái dưới màn: đế hiện tại chỗ chạm, kéo núm để đi
// 8 hướng, độ lệch quá nửa bán kính là đủ tốc độ; nhấc tay thì dừng, ẩn. Không có luồng đi riêng: canh.datCan(nguon) và
// canh.js diChuyen đọc nguon() mỗi bước như phím WASD. Chạm nhanh không kéo vẫn là bấm cảnh (click của canh.js).
// Hình: de-can.png, num-can.png (gui_kit.py, gấp đôi số pixel nên 1 px ảnh = 1 px thiết kế); vị trí làm tròn px thiết kế.
import { heSoGui } from './gui-co.js';

const TAM_DE = 58; // tâm đế trong ảnh 116x120
const TAM_NUM = 24; // tâm núm trong ảnh 48x52
const R_KEO = 34; // núm đi xa nhất (px thiết kế): núm đè một phần vành, không lòi khỏi đế
const CHET = 0.12; // lệch dưới 12% bán kính: đứng yên
const KEO_CSS = 8; // kéo quá 8 px CSS, hoặc giữ quá GIU_MS, thì không còn là chạm để bấm cảnh
const GIU_MS = 300;

// canvas: canvas cảnh; el: #can-di (con <i> là núm); duoc(): cho dùng cần lúc này không (màn chạm, không hộp thoại, không
// trang trí); khoa(): đang câu không cho đi (lấy đà, kéo): đã khoá thì khoá tới khi nhấc tay; khiDi(): lần đầu kéo đi.
export function taoCanDi({ canvas, el, duoc, khoa, khiDi }) {
  const num = el.querySelector('i');
  let id = null, x0 = 0, y0 = 0, t0 = 0, keo = false, daKhoa = false, vec = null, chanBam = false;

  function tha() {
    if (id !== null && canvas.hasPointerCapture?.(id)) canvas.releasePointerCapture(id);
    id = null;
    vec = null;
    el.hidden = true;
  }
  function datNum(ox, oy) {
    num.style.transform = `translate(${TAM_DE - TAM_NUM + ox}px, ${TAM_DE - TAM_NUM + oy}px)`;
  }

  canvas.addEventListener('pointerdown', (e) => {
    chanBam = false;
    if (id !== null || e.pointerType === 'mouse' || !duoc()) return;
    if (e.clientX > window.innerWidth / 2 || e.clientY < window.innerHeight * 0.4) return;
    const k = heSoGui();
    id = e.pointerId;
    x0 = Math.round(e.clientX / k);
    y0 = Math.round(e.clientY / k);
    t0 = performance.now();
    keo = false;
    daKhoa = false;
    vec = null;
    // đế không lòi khỏi mép màn: chạm sát mép thì đế dời vào, núm vẫn tính lệch từ chỗ chạm
    const bx = Math.min(Math.max(x0, TAM_DE), Math.floor(window.innerWidth / k) - TAM_DE);
    const by = Math.min(Math.max(y0, TAM_DE), Math.floor(window.innerHeight / k) - (120 - TAM_DE));
    el.style.transform = `translate(${bx - TAM_DE}px, ${by - TAM_DE}px)`;
    datNum(0, 0);
    el.hidden = false;
    canvas.setPointerCapture(id);
  });
  canvas.addEventListener('pointermove', (e) => {
    if (e.pointerId !== id) return;
    const k = heSoGui();
    let ox = Math.round(e.clientX / k) - x0, oy = Math.round(e.clientY / k) - y0;
    if (!keo && Math.hypot(ox, oy) * k > KEO_CSS) {
      keo = true;
      khiDi?.();
    }
    const d = Math.hypot(ox, oy);
    if (d > R_KEO) {
      ox = Math.round((ox / d) * R_KEO);
      oy = Math.round((oy / d) * R_KEO);
    }
    datNum(ox, oy);
    const m = Math.min(d, R_KEO) / R_KEO;
    const g = (Math.round(Math.atan2(oy, ox) / (Math.PI / 4)) * Math.PI) / 4; // bắt về 8 hướng như WASD (huongTheo8)
    // Hướng trục phải là 0 thật: cos(pi/2) rất nhỏ nhưng truthy làm va chạm trả bước đứng yên.
    vec = m < CHET ? null : { x: Math.round(Math.cos(g)), y: Math.round(Math.sin(g)), manh: Math.min(1, m / 0.5) };
  });
  const len = (e) => {
    if (e.pointerId !== id) return;
    chanBam = keo || performance.now() - t0 > GIU_MS;
    tha();
  };
  canvas.addEventListener('pointerup', len);
  canvas.addEventListener('pointercancel', len);
  // đã kéo cần thì click theo sau không được thành "đi tới chỗ chạm"; capture trên window nên chạy trước canh.js
  window.addEventListener('click', (e) => {
    if (chanBam && e.target === canvas) e.stopImmediatePropagation();
    chanBam = false;
  }, true);
  window.addEventListener('blur', tha);

  // nguồn cho canh.datCan: { x, y } hướng 8 phía (canh chuẩn hoá), manh 0..1 hệ số tốc độ; null là không đi
  function nguon() {
    if (id === null) return null;
    if (!duoc()) {
      tha();
      return null;
    }
    if (khoa()) daKhoa = true;
    return daKhoa ? null : vec;
  }
  return { nguon, tha };
}
