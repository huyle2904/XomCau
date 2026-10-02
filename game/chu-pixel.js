// Chữ pixel cho GUI Xóm Câu: vẽ chữ ở cỡ nhỏ lên canvas, bỏ khử răng cưa (ngưỡng alpha), thêm viền và bóng
// đúng 1 pixel nghệ thuật, rồi phóng nguyên lần bằng image-rendering: pixelated.
// Lý do: font pixel có sẵn gần như đều thiếu dấu tiếng Việt; cách này biến font tròn (Baloo 2, Nunito) thành
// chữ pixel mà vẫn đủ dấu.
// Dùng: <span data-px="ruy">Giỏ cá</span>, rồi gọi pixelHoa(gốc). Đổi chữ (textContent) thì tự vẽ lại.

const KIEU = {
  // font, cỡ gốc (px nghệ thuật), màu chữ, viền, bóng dưới, hệ số phóng.
  // Ngưỡng alpha 160 (không phải 128) cho nét mảnh đều, chữ nhỏ không bị dính: đã so 96/128/160 ở cỡ 12-14.
  ruy: { font: "800 {co}px 'Baloo 2'", co: 15, mau: '#ffe08a', vien: '#2a1a14', bong: '#5a0f18', k: 2 },
  'tieu-de': { font: "800 {co}px 'Baloo 2'", co: 14, mau: '#6b4028', vien: null, bong: '#e8d2a6', k: 2 },
  ten: { font: "900 {co}px 'Nunito'", co: 13, mau: '#fff6e0', vien: '#2a1a14', bong: '#2a1a14', k: 2 },
  'ten-vang': { font: "900 {co}px 'Nunito'", co: 13, mau: '#ffe08a', vien: '#2a1a14', bong: '#2a1a14', k: 2 },
  so: { font: "900 {co}px 'Nunito'", co: 11, mau: '#fff6e0', vien: '#2a1a14', bong: '#2a1a14', k: 2 },
  'so-vang': { font: "900 {co}px 'Nunito'", co: 11, mau: '#ffe08a', vien: '#2a1a14', bong: '#2a1a14', k: 2 },
  lon: { font: "800 {co}px 'Baloo 2'", co: 16, mau: '#ffffff', vien: '#2a1a14', bong: '#2a1a14', k: 3 },
  logo: { font: "800 {co}px 'Baloo 2'", co: 22, mau: '#f8c24a', vien: '#2a1a14', bong: '#2a1a14', k: 4 },
};

const NGUONG = 160;
const daVe = new WeakMap(); // el -> chữ đã vẽ
let sanSang = null;

export function choFont() {
  sanSang ||= Promise.all([...new Set(Object.values(KIEU).map((v) => v.font.replace('{co}', String(v.co))))]
    .map((f) => document.fonts.load(f, 'Xóm Câu ẦẴỖỮỰỶđ'))).then(() => document.fonts.ready);
  return sanSang;
}

function rgb(hex) {
  return [parseInt(hex.slice(1, 3), 16), parseInt(hex.slice(3, 5), 16), parseInt(hex.slice(5, 7), 16)];
}

export function veChu(el) {
  const chu = el.dataset.chu ?? el.textContent.trim();
  if (daVe.get(el) === chu && el.querySelector(':scope > canvas')) return;
  const kieu = { ...KIEU[el.dataset.px] || KIEU.ten };
  if (el.dataset.pxCo) kieu.co = Number(el.dataset.pxCo);
  const font = kieu.font.replace('{co}', String(kieu.co));
  const c = document.createElement('canvas');
  const g = c.getContext('2d');
  g.font = font;
  const do_ = g.measureText(chu || ' ');
  const tren = Math.ceil(do_.fontBoundingBoxAscent || kieu.co);
  const duoi = Math.ceil(do_.fontBoundingBoxDescent || kieu.co * 0.3);
  const le = 2;
  const w = Math.max(1, Math.ceil(do_.width) + 2 * le);
  const h = tren + duoi + 2 * le;
  c.width = w;
  c.height = h;
  g.font = font;
  g.fillStyle = '#fff';
  g.fillText(chu, le, le + tren);
  const goc = g.getImageData(0, 0, w, h).data;
  const dac = new Uint8Array(w * h);
  for (let i = 0; i < w * h; i++) dac[i] = goc[i * 4 + 3] >= NGUONG ? 1 : 0;
  const co = (x, y) => x >= 0 && y >= 0 && x < w && y < h && dac[y * w + x] === 1;
  const ra = g.createImageData(w, h);
  const to = (x, y, mau) => {
    const i = (y * w + x) * 4;
    ra.data[i] = mau[0]; ra.data[i + 1] = mau[1]; ra.data[i + 2] = mau[2]; ra.data[i + 3] = 255;
  };
  const mau = rgb(kieu.mau);
  const vien = kieu.vien && rgb(kieu.vien);
  const bong = kieu.bong && rgb(kieu.bong);
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      if (co(x, y)) to(x, y, mau);
      else if (vien && (co(x - 1, y) || co(x + 1, y) || co(x, y - 1) || co(x, y + 1) || co(x - 1, y - 1) || co(x + 1, y - 1) || co(x - 1, y + 1) || co(x + 1, y + 1))) to(x, y, vien);
      else if (bong && (vien ? co(x, y - 2) || co(x - 1, y - 2) || co(x + 1, y - 2) : co(x, y - 1))) to(x, y, bong);
    }
  }
  g.putImageData(ra, 0, 0);
  c.dataset.k = String(kieu.k);
  datCo(c);
  c.setAttribute('aria-hidden', 'true');
  el.setAttribute('aria-label', chu);
  daVe.set(el, chu);
  el.dataset.chu = chu;
  el.replaceChildren(c);
}

const quanSat = new MutationObserver((ds) => {
  for (const d of ds) {
    const el = d.target.nodeType === 1 ? d.target : d.target.parentElement;
    if (!el?.dataset?.px) continue;
    if (el.querySelector(':scope > canvas') && d.type === 'childList' && [...d.addedNodes].every((n) => n.nodeName === 'CANVAS')) continue;
    delete el.dataset.chu;
    veChu(el);
  }
});

// Tuỳ chọn cho trang zoom cả lớp GUI (game index.html): đặt TI_LE.k bằng hệ số zoom thì cỡ chữ được làm tròn để mỗi
// pixel chữ là số nguyên px thiết bị, n = round(k_chữ * TI_LE.k * DPR). Để null (mặc định) thì giữ cách cũ: k_chữ px CSS.
export const TI_LE = { k: null };
function datCo(c) {
  let s = Number(c.dataset.k);
  if (TI_LE.k) {
    const dpr = window.devicePixelRatio || 1;
    s = Math.max(1, Math.round(s * TI_LE.k * dpr)) / (TI_LE.k * dpr);
  }
  c.style.width = `${c.width * s}px`;
  c.style.height = `${c.height * s}px`;
}
// Đặt lại cỡ mọi chữ pixel đã vẽ (sau khi đổi zoom hoặc DPR).
export function khopChu(goc = document) {
  for (const c of goc.querySelectorAll('[data-px] > canvas[data-k]')) datCo(c);
}
export function pixelHoa(goc = document) {
  return choFont().then(() => {
    const ds = goc.matches?.('[data-px]') ? [goc] : [];
    for (const el of [...ds, ...goc.querySelectorAll('[data-px]')]) {
      veChu(el);
      quanSat.observe(el, { childList: true, characterData: true, subtree: true });
    }
  });
}
