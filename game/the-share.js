// THẺ KHOE (thẻ share) vẽ bằng Canvas2D: thẻ cá, thẻ tin loa phường và thẻ ảnh check-in (chị Thảo, viec-npc.js) kiểu bản mới
// (gui/the-share/, AGENTS.md mục 8), kèm dòng mời và mã QR dẫn vào đúng map người chơi đang câu (link mời
// ?map=<map>&moi=<tên>, choi-chung.js).
// Một nguồn vẽ cho cả game (ảnh 1080 x 1350 khi bấm Khoe) và hai trang mẫu gui/the-share/share-the-ca.html,
// share-loa-phuong.html. Toạ độ thiết kế 360 x 450 (như thẻ CSS cũ), vẽ ở hệ số k: k = 3 là ảnh 1080 x 1350.
// Mã QR (qr.js) vẽ theo px thật của canvas, mỗi ô QR là số nguyên px nên mép ô sắc, camera đọc được.
import { DUONG, TEN_GAME } from './du-lieu.js';
import { taoQR } from './qr.js';

const THE = { rong: 360, cao: 450 };
const VIEN = '#2a1a14';
// màu bậc và font lấy từ game/tokens.css (--r-<bậc>, --font-tieu-de, --font-chu ở :root), cả game lẫn trang mẫu đều nạp file đó
const token = (ten) => getComputedStyle(document.documentElement).getPropertyValue(ten).trim();
let FONT_TD = '';
let FONT_CHU = '';

const daTai = new Map();
function taiAnh(src) {
  if (!daTai.has(src)) {
    daTai.set(src, new Promise((xong, loi) => {
      const im = new Image();
      im.decoding = 'async';
      im.onload = () => xong(im);
      im.onerror = () => loi(new Error(`không tải được ảnh ${src}`));
      im.src = src;
    }));
  }
  return daTai.get(src);
}
// font của thẻ phải tải xong trước khi vẽ (canvas không tự chờ font web)
function taiFont() {
  FONT_TD = token('--font-tieu-de') || 'sans-serif';
  FONT_CHU = token('--font-chu') || 'sans-serif';
  return Promise.all([`800 25px ${FONT_TD}`, `600 13px ${FONT_CHU}`, `700 12px ${FONT_CHU}`, `800 12px ${FONT_CHU}`].map((f) => document.fonts.load(f).catch(() => null)));
}

// ---------- tiện ích vẽ ----------
function hexHsl(hex) {
  const n = parseInt(hex.slice(1), 16);
  const r = ((n >> 16) & 255) / 255, g = ((n >> 8) & 255) / 255, b = (n & 255) / 255;
  const max = Math.max(r, g, b), min = Math.min(r, g, b);
  const l = (max + min) / 2;
  let h = 0, s = 0;
  if (max !== min) {
    const d = max - min;
    s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
    h = max === r ? (g - b) / d + (g < b ? 6 : 0) : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
    h *= 60;
  }
  return [h, s * 100, l * 100];
}
// ba sắc của một bậc hiếm: giữa (màu bậc), đậm (viền nền) và sáng (tâm tia sáng), như thẻ mẫu
function sacHiem(hiem) {
  const mau = token(`--r-${hiem}`) || token('--r-thuong');
  const [h, s] = hexHsl(mau);
  return { mau, dam: `hsl(${h.toFixed(0)} ${(s * 0.72).toFixed(0)}% 26%)`, sang: `hsl(${h.toFixed(0)} ${Math.min(100, s + 25).toFixed(0)}% 92%)` };
}
function oTron(g, x, y, w, h, r) {
  g.beginPath();
  g.roundRect(x, y, w, h, r);
}
function chu(g, text, x, y, font, mau, { canh = 'left', gian = 0 } = {}) {
  g.font = font;
  g.fillStyle = mau;
  g.textAlign = canh;
  g.textBaseline = 'alphabetic';
  if ('letterSpacing' in g) g.letterSpacing = `${gian}px`;
  g.fillText(text, x, y);
  if ('letterSpacing' in g) g.letterSpacing = '0px';
}
function doRong(g, text, font, gian = 0) {
  g.font = font;
  if ('letterSpacing' in g) g.letterSpacing = `${gian}px`;
  const w = g.measureText(text).width;
  if ('letterSpacing' in g) g.letterSpacing = '0px';
  return w;
}
// chữ có đoạn đậm: html chỉ giữ <b>; trả các đoạn { t, dam }
function doanChu(html) {
  const giai = (s) => s.replace(/&nbsp;/g, '\u00a0').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&');
  const ra = [];
  const re = /<b>([\s\S]*?)<\/b>/gi;
  let i = 0;
  let m;
  const sach = (s) => giai(s.replace(/<[^>]+>/g, ''));
  while ((m = re.exec(html))) {
    if (m.index > i) ra.push({ t: sach(html.slice(i, m.index)), dam: false });
    ra.push({ t: sach(m[1]), dam: true });
    i = re.lastIndex;
  }
  if (i < html.length) ra.push({ t: sach(html.slice(i)), dam: false });
  return ra.filter((d) => d.t);
}
// Xuống dòng theo chữ: đoạn [{ t, dam }], font(dam) -> chuỗi font; trả các dòng [[{ t, dam, w }]] (tối đa toiDa dòng, dòng cuối có
// dấu ... nếu thiếu chỗ)
function xepDong(g, doan, rongToiDa, font, toiDa = 99) {
  const tu = [];
  for (const d of doan) for (const p of d.t.split(/([ \t\n]+)/)) if (p) tu.push({ t: p, dam: d.dam }); // không ngắt ở khoảng trắng cứng (&nbsp;)
  const dong = [[]];
  let w = 0;
  for (const x of tu) {
    const trang = /^[ \t\n]+$/.test(x.t);
    const wx = doRong(g, x.t, font(x.dam));
    if (!trang && w + wx > rongToiDa && dong[dong.length - 1].length) {
      if (dong.length >= toiDa) {
        const cuoi = dong[dong.length - 1];
        cuoi.push({ t: '...', dam: false, w: doRong(g, '...', font(false)) });
        return dong;
      }
      dong.push([]);
      w = 0;
    }
    if (trang && !dong[dong.length - 1].length) continue;
    dong[dong.length - 1].push({ ...x, w: wx });
    w += wx;
  }
  return dong;
}
function veDong(g, dong, x, y, cao, font, mau, mauDam) {
  dong.forEach((d, i) => {
    let xx = x;
    for (const p of d) {
      chu(g, p.t, xx, y + i * cao, font(p.dam), p.dam ? mauDam : mau);
      xx += p.w;
    }
  });
}
// Ô mã QR: nền trắng bo góc (lề trắng làm vùng yên của mã), mỗi ô QR là số nguyên px thật của canvas.
function veQR(g, k, link, x, y, co) {
  const q = taoQR(link);
  g.save();
  g.shadowColor = 'rgba(42, 26, 20, .45)';
  g.shadowOffsetY = 2;
  g.fillStyle = '#fffaf0';
  oTron(g, x, y, co, co, 7);
  g.fill();
  g.restore();
  g.save();
  g.setTransform(1, 0, 0, 1, 0, 0);
  const pxO = Math.max(1, Math.floor((co * k - 2 * 5 * k) / (q.n + 2))); // chừa lề trắng tối thiểu 1 ô QR trong ô 5 px
  const canhQR = pxO * q.n;
  const x0 = Math.round(x * k + (co * k - canhQR) / 2);
  const y0 = Math.round(y * k + (co * k - canhQR) / 2);
  g.fillStyle = VIEN;
  for (let r = 0; r < q.n; r++) for (let c = 0; c < q.n; c++) if (q.o[r * q.n + c]) g.fillRect(x0 + c * pxO, y0 + r * pxO, pxO, pxO);
  g.restore();
}
function datCo(cv, k) {
  cv.width = THE.rong * k;
  cv.height = THE.cao * k;
  const g = cv.getContext('2d');
  g.setTransform(k, 0, 0, k, 0, 0);
  g.imageSmoothingEnabled = true;
  g.imageSmoothingQuality = 'high';
  return g;
}

// ---------- thẻ cá ----------
// d: { anh: ảnh thẻ cá, ten, hiem (khoá bậc), nhanHiem (chữ bậc), cm, noi, meme, ngay, moi: { link, dong, phu } }
function veTheCa(cv, k, d) {
  const g = datCo(cv, k);
  const W = THE.rong, H = THE.cao;
  const s = sacHiem(d.hiem);
  // nền: tia sáng quanh tâm như thẻ mẫu
  const nen = g.createRadialGradient(W / 2, H * 0.38, 0, W / 2, H * 0.38, Math.hypot(W / 2, H * 0.62));
  nen.addColorStop(0, s.sang);
  nen.addColorStop(0.32, s.mau);
  nen.addColorStop(0.78, s.dam);
  g.fillStyle = nen;
  g.fillRect(0, 0, W, H);
  const tia = document.createElement('canvas');
  tia.width = 700 * k;
  tia.height = 700 * k;
  const gt = tia.getContext('2d');
  gt.setTransform(k, 0, 0, k, 0, 0);
  gt.fillStyle = '#fff';
  for (let a = 0; a < 360; a += 22) {
    gt.beginPath();
    gt.moveTo(350, 350);
    gt.arc(350, 350, 500, ((a - 90) * Math.PI) / 180, ((a + 8 - 90) * Math.PI) / 180);
    gt.closePath();
    gt.fill();
  }
  gt.globalCompositeOperation = 'destination-in';
  const mask = gt.createRadialGradient(350, 350, 0, 350, 350, 307);
  mask.addColorStop(0, 'rgba(0,0,0,1)');
  mask.addColorStop(1, 'rgba(0,0,0,0)');
  gt.fillStyle = mask;
  gt.fillRect(0, 0, 700, 700);
  g.save();
  g.globalAlpha = 0.28;
  g.drawImage(tia, W / 2 - 350, 160 - 350, 700, 700);
  g.restore();

  // khối chữ dưới: đo trước để biết chỗ cho ảnh cá
  const X = 16, RONG = W - 32, LE = 14, QR = 88;
  const trong = RONG - LE * 2;
  let coTen = 25;
  while (coTen > 17 && doRong(g, d.ten, `800 ${coTen}px ${FONT_TD}`) > trong) coTen--;
  const cotTrai = trong - QR - 10;
  const chip = [{ t: d.nhanHiem, nen: s.mau, mau: VIEN }, { t: d.cm ? `${d.cm} cm` : 'rác xịn' }, { t: d.noi }].filter((c) => c.t);
  const fChip = `800 12px ${FONT_CHU}`;
  const hangChip = [[]];
  let wHang = 0;
  for (const c of chip) {
    c.w = doRong(g, c.t, fChip) + 18;
    if (wHang + c.w > cotTrai && hangChip[hangChip.length - 1].length) {
      hangChip.push([]);
      wHang = 0;
    }
    hangChip[hangChip.length - 1].push(c);
    wHang += c.w + 6;
  }
  const fMeme = () => `italic 600 13px ${FONT_CHU}`;
  const dongMeme = xepDong(g, [{ t: d.meme || '', dam: false }], cotTrai, fMeme, 4);
  const caoTrai = hangChip.length * 24 + 4 + dongMeme.length * 18;
  const caoThan = Math.max(caoTrai, QR);
  const caoKhoi = 12 + coTen + 6 + caoThan + 9 + 1 + 8 + 16 + 15 + 9;
  const yKhoi = H - 16 - caoKhoi;

  // đầu thẻ: logo, nhãn bậc
  g.save();
  g.shadowColor = 'rgba(42, 26, 20, .9)';
  g.shadowBlur = 3;
  g.shadowOffsetY = 1;
  chu(g, TEN_GAME, 14, 12 + 16, `800 15px ${FONT_TD}`, '#fff6e0');
  g.restore();
  const nhan = `THẺ CÁ · ${d.nhanHiem.toUpperCase()}`;
  const wNhan = doRong(g, nhan, `800 12px ${FONT_TD}`, 1) + 20;
  g.fillStyle = VIEN;
  oTron(g, W - 14 - wNhan, 13, wNhan, 21, 11);
  g.fill();
  chu(g, nhan, W - 14 - wNhan + 10, 13 + 15, `800 12px ${FONT_TD}`, s.sang, { gian: 1 });

  // ảnh cá vừa vùng giữa đầu thẻ và khối chữ, sao lấp lánh
  if (d.anh) {
    const bx = 25, by = 58, bw = 310, bh = Math.max(110, yKhoi - 8 - by);
    const t = Math.min(bw / d.anh.naturalWidth, bh / d.anh.naturalHeight);
    const w = d.anh.naturalWidth * t, h = d.anh.naturalHeight * t;
    g.save();
    g.shadowColor = 'rgba(42, 26, 20, .35)';
    g.shadowOffsetY = 6;
    g.drawImage(d.anh, bx + (bw - w) / 2, by + (bh - h) / 2, w, h);
    g.restore();
  }
  for (const [x, y] of [[62, 92], [298, 70], [276, 214], [44, 214], [318, 150], [120, 60]]) {
    if (y + 6 > yKhoi) continue;
    g.fillStyle = 'rgba(255, 255, 255, .35)';
    g.beginPath();
    g.arc(x + 3.5, y + 3.5, 5.5, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = '#fff';
    g.beginPath();
    g.arc(x + 3.5, y + 3.5, 3.5, 0, Math.PI * 2);
    g.fill();
  }

  // khối chữ: tên, chip, câu meme, ô QR bên phải, dòng mời
  g.fillStyle = 'rgba(26, 16, 12, .86)';
  oTron(g, X, yKhoi, RONG, caoKhoi, 10);
  g.fill();
  g.lineWidth = 2;
  g.strokeStyle = VIEN;
  g.stroke();
  g.lineWidth = 1;
  g.strokeStyle = 'rgba(255, 220, 160, .25)';
  oTron(g, X + 1.5, yKhoi + 1.5, RONG - 3, caoKhoi - 3, 9);
  g.stroke();
  let y = yKhoi + 12;
  chu(g, d.ten, X + LE, y + coTen * 0.86, `800 ${coTen}px ${FONT_TD}`, '#fff');
  y += coTen + 6;
  const yThan = y;
  hangChip.forEach((hang, i) => {
    let xx = X + LE;
    for (const c of hang) {
      g.fillStyle = c.nen || 'rgba(255, 255, 255, .12)';
      oTron(g, xx, y + i * 24, c.w, 20, 10);
      g.fill();
      chu(g, c.t, xx + 9, y + i * 24 + 15, fChip, c.mau || '#fff6e0');
      xx += c.w + 6;
    }
  });
  y += hangChip.length * 24 + 4;
  veDong(g, dongMeme, X + LE, y + 13, 18, fMeme, '#f4e6c9', '#f4e6c9');
  if (d.moi?.link) veQR(g, k, d.moi.link, X + RONG - LE - QR, yThan, QR);
  y = yThan + caoThan + 9;
  g.save();
  g.setLineDash([4, 3]);
  g.strokeStyle = 'rgba(255, 230, 180, .3)';
  g.beginPath();
  g.moveTo(X + LE, y + 0.5);
  g.lineTo(X + RONG - LE, y + 0.5);
  g.stroke();
  g.restore();
  y += 9;
  veMoi(g, d, X + LE, y, trong, '#f8c24a', '#d8c6a4');
  return cv;
}
// dòng mời (vàng) và dòng phụ (nhạt) cùng ngày câu ở góc phải
function veMoi(g, d, x, y, rong, mauMoi, mauPhu) {
  const fMoi = (dam) => `${dam ? 900 : 700} 13px ${FONT_CHU}`;
  const dong = xepDong(g, doanChu(d.moi?.dong || 'Chơi ngay trên trình duyệt'), rong, fMoi, 1);
  veDong(g, dong, x, y + 12, 16, fMoi, mauMoi, '#fff6e0');
  const fPhu = `600 11px ${FONT_CHU}`;
  const ngay = d.ngay || '';
  const wNgay = ngay ? doRong(g, ngay, fPhu) + 8 : 0;
  const phu = xepDong(g, [{ t: d.moi?.phu || 'Chơi ngay trên trình duyệt, không cần tải app', dam: false }], rong - wNgay, () => fPhu, 1);
  veDong(g, phu, x, y + 29, 14, () => fPhu, mauPhu, mauPhu);
  if (ngay) chu(g, ngay, x + rong, y + 29, fPhu, mauPhu, { canh: 'right' });
}

// ---------- thẻ tin loa phường ----------
// d: { luc, ngay, map, html (tin, chỉ giữ <b>), anhLoa, canh: { nen, nv } (cảnh mẫu: người chơi pixel giật mình, nv là canvas) hoặc
// { nen, ca, hiem } (cá vừa câu), chip, moi: { link, dong, phu } }
function veTheLoa(cv, k, d) {
  const g = datCo(cv, k);
  const W = THE.rong, H = THE.cao;
  g.fillStyle = '#f3e1bb';
  g.fillRect(0, 0, W, H);
  g.fillStyle = 'rgba(107, 64, 40, .05)';
  for (let y = 0; y < H; y += 5) g.fillRect(0, y, W, 2);
  const sang = g.createRadialGradient(W * 0.2, H * 0.1, 0, W * 0.2, H * 0.1, Math.hypot(W * 0.8, H * 0.9) * 0.4);
  sang.addColorStop(0, 'rgba(255,255,255,.55)');
  sang.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = sang;
  g.fillRect(0, 0, W, H);
  g.strokeStyle = '#b3202c';
  g.lineWidth = 6;
  g.strokeRect(3, 3, W - 6, H - 6);
  g.lineWidth = 2;
  g.strokeRect(10, 10, W - 20, H - 20);

  const X = 22, RONG = W - 44;
  // đầu: dải đỏ LOA PHƯỜNG, giờ và map
  let y = 20;
  g.save();
  g.fillStyle = VIEN;
  oTron(g, X, y + 3, RONG, 46, 10);
  g.fill();
  g.fillStyle = '#b3202c';
  oTron(g, X, y, RONG, 46, 10);
  g.fill();
  g.lineWidth = 2;
  g.strokeStyle = VIEN;
  g.stroke();
  g.restore();
  if (d.anhLoa) g.drawImage(d.anhLoa, X + 6, y + 3, 40, 40);
  g.save();
  g.shadowColor = 'rgba(42, 26, 20, .6)';
  g.shadowBlur = 2;
  g.shadowOffsetY = 1;
  chu(g, 'LOA PHƯỜNG', X + 52, y + 31, `800 22px ${FONT_TD}`, '#ffe08a', { gian: 1 });
  g.restore();
  chu(g, `${d.luc || ''}${d.ngay ? ` · ${d.ngay}` : ''}`, X + RONG - 12, y + 20, `700 12px ${FONT_CHU}`, '#fff6e0', { canh: 'right' });
  chu(g, d.map || '', X + RONG - 12, y + 36, `700 12px ${FONT_CHU}`, '#fff6e0', { canh: 'right' });
  y += 46 + 3 + 10;

  // tin (đoạn đậm màu đỏ)
  const fTin = () => `800 18px ${FONT_TD}`;
  const dongTin = xepDong(g, doanChu(d.html || ''), RONG, fTin, 4);
  veDong(g, dongTin, X, y + 17, 22, fTin, VIEN, '#b3202c');
  y += dongTin.length * 22 + 10;

  // khối mời ở đáy (đo trước), cảnh lấp phần còn lại
  const QR = 84, caoMoi = QR + 16;
  const yMoi = H - 20 - caoMoi;
  const caoCanh = Math.max(96, yMoi - 10 - y);
  veCanhLoa(g, k, d, X, y, RONG, caoCanh);

  g.fillStyle = VIEN;
  oTron(g, X, yMoi, RONG, caoMoi, 10);
  g.fill();
  const xChu = X + 12, rongChu = RONG - 24 - QR - 10;
  chu(g, TEN_GAME, xChu, yMoi + 26, `800 17px ${FONT_TD}`, '#fff6e0');
  const fMoi = (dam) => `${dam ? 900 : 700} 12.5px ${FONT_CHU}`;
  const dong = xepDong(g, doanChu(d.moi?.dong || 'Chơi ngay trên trình duyệt'), rongChu, fMoi, 2);
  veDong(g, dong, xChu, yMoi + 46, 16, fMoi, '#f8c24a', '#fff6e0');
  const fPhu = () => `600 11px ${FONT_CHU}`;
  const phu = xepDong(g, [{ t: d.moi?.phu || 'Chơi ngay trên trình duyệt, không cần tải app', dam: false }], rongChu, fPhu, 2);
  veDong(g, phu, xChu, yMoi + 46 + dong.length * 16 + 4, 14, fPhu, '#d8c6a4', '#d8c6a4');
  if (d.moi?.link) veQR(g, k, d.moi.link, X + RONG - 8 - QR, yMoi + 8, QR);
  return cv;
}
// sét vẽ bằng đường gấp khúc (như SVG của thẻ mẫu)
function veSet(g, x, y, w, h, mau) {
  const p = [[6, 0], [1, 8], [4, 8], [2, 15], [9, 5], [6, 5], [8, 0]];
  g.save();
  g.translate(x, y);
  g.scale(w / 10, h / 15);
  g.beginPath();
  p.forEach(([a, b], i) => (i ? g.lineTo(a, b) : g.moveTo(a, b)));
  g.closePath();
  g.fillStyle = mau;
  g.fill();
  g.lineWidth = 0.8;
  g.lineJoin = 'round';
  g.strokeStyle = VIEN;
  g.stroke();
  g.restore();
}
function veCanhLoa(g, k, d, x, y, w, h) {
  const c = d.canh || {};
  g.save();
  g.fillStyle = VIEN;
  oTron(g, x, y + 3, w, h, 12);
  g.fill();
  oTron(g, x, y, w, h, 12);
  g.save();
  g.clip();
  if (c.nen) {
    g.imageSmoothingEnabled = false; // nền là ảnh pixel: phóng giữ khối
    g.drawImage(c.nen, x - 150 + (w - 316) / 2, y - 222 + (h - 206) / 2, 720, 1280);
    g.imageSmoothingEnabled = true;
  } else {
    g.fillStyle = '#7cc36a';
    g.fillRect(x, y, w, h);
  }
  const loe = g.createRadialGradient(x + w * 0.44, y + h * 0.46, 0, x + w * 0.44, y + h * 0.46, Math.max(w, h) * 0.52);
  loe.addColorStop(0, 'rgba(255,245,150,.6)');
  loe.addColorStop(1, 'rgba(255,240,120,0)');
  g.globalCompositeOperation = 'screen';
  g.fillStyle = loe;
  g.fillRect(x, y, w, h);
  g.globalCompositeOperation = 'source-over';
  if (c.ca) {
    const bw = w * 0.82, bh = h * 0.78;
    const t = Math.min(bw / c.ca.naturalWidth, bh / c.ca.naturalHeight);
    const iw = c.ca.naturalWidth * t, ih = c.ca.naturalHeight * t;
    g.save();
    g.shadowColor = 'rgba(42, 26, 20, .45)';
    g.shadowOffsetY = 5;
    g.drawImage(c.ca, x + (w - iw) / 2, y + (h - ih) / 2 - 6, iw, ih);
    g.restore();
  } else if (c.nv) {
    // người chơi pixel (canvas 1 px = 1 px sprite) phóng 4/3 px thẻ mỗi px sprite: đúng 4 px thật ở k = 3, không xoay cho khỏi răng cưa
    g.save();
    g.imageSmoothingEnabled = false;
    const nw = (c.nv.width * 4) / 3, nh = (c.nv.height * 4) / 3;
    g.drawImage(c.nv, x + Math.round(w * 0.44 - nw / 2), y + h - nh - 2, nw, nh);
    g.restore();
    veSet(g, x + 24, y + 32, 40, 60, '#ffe14d');
    veSet(g, x + 198, y + 24, 34, 52, '#ffe14d');
    veSet(g, x + 176, y + 112, 26, 40, '#fff6a8');
    veSet(g, x + 10, y + Math.min(124, h - 40), 22, 34, '#fff6a8');
  }
  g.restore();
  g.lineWidth = 3;
  g.strokeStyle = VIEN;
  oTron(g, x, y, w, h, 12);
  g.stroke();
  if (d.chip) {
    const f = `800 13px ${FONT_TD}`;
    const cw = doRong(g, d.chip, f) + 24;
    g.fillStyle = VIEN;
    oTron(g, x + w - 8 - cw, y + h - 8 - 24 + 2, cw, 24, 12);
    g.fill();
    g.fillStyle = '#fff6e0';
    oTron(g, x + w - 8 - cw, y + h - 8 - 24, cw, 24, 12);
    g.fill();
    g.lineWidth = 2;
    g.strokeStyle = VIEN;
    g.stroke();
    chu(g, d.chip, x + w - 8 - cw / 2, y + h - 8 - 7, f, '#b3202c', { canh: 'center' });
  }
  g.restore();
}

// ---------- thẻ ảnh check-in (chị Thảo chụp, npc/du-lieu.json `checkIn`) ----------
// d: { anh: canvas hoặc ảnh chụp cảnh quanh người chơi, ten, map, ngay, chuThich, moi: { link, dong, phu } }
// Ảnh dán kiểu ảnh lấy liền (khung trắng nghiêng, băng dính vàng), chữ chú thích dưới ảnh, khối mời có mã QR ở đáy.
function veTheCheckIn(cv, k, d) {
  const g = datCo(cv, k);
  const W = THE.rong, H = THE.cao;
  const nen = g.createLinearGradient(0, 0, 0, H);
  nen.addColorStop(0, '#cfe8e2');
  nen.addColorStop(0.55, '#eef0dc');
  nen.addColorStop(1, '#f6e7c8');
  g.fillStyle = nen;
  g.fillRect(0, 0, W, H);
  // hàng thông mờ phía sau ảnh
  g.fillStyle = 'rgba(46, 110, 84, .16)';
  for (const [x, h] of [[18, 120], [58, 160], [96, 110], [262, 150], [300, 125], [338, 165]]) {
    g.beginPath();
    g.moveTo(x, 300 - h);
    g.lineTo(x + 26, 300);
    g.lineTo(x - 26, 300);
    g.closePath();
    g.fill();
  }
  // đầu thẻ: logo và nhãn CHECK-IN
  chu(g, TEN_GAME, 16, 33, `800 16px ${FONT_TD}`, VIEN);
  const nhan = 'CHECK-IN';
  const wNhan = doRong(g, nhan, `800 12px ${FONT_TD}`, 1) + 20;
  g.fillStyle = VIEN;
  oTron(g, W - 16 - wNhan, 15, wNhan, 21, 11);
  g.fill();
  chu(g, nhan, W - 16 - wNhan + 10, 15 + 15, `800 12px ${FONT_TD}`, '#f8c24a', { gian: 1 });

  // ảnh lấy liền nghiêng nhẹ
  const QR = 84, caoMoi = QR + 16;
  const yMoi = H - 18 - caoMoi;
  const fw = 292, fh = Math.min(262, yMoi - 14 - 50), fx = (W - fw) / 2, fy = 48;
  g.save();
  g.translate(fx + fw / 2, fy + fh / 2);
  g.rotate((-2.2 * Math.PI) / 180);
  g.translate(-fw / 2, -fh / 2);
  g.shadowColor = 'rgba(42, 26, 20, .35)';
  g.shadowBlur = 8;
  g.shadowOffsetY = 4;
  g.fillStyle = '#fffdf6';
  g.fillRect(0, 0, fw, fh);
  g.shadowColor = 'transparent';
  const pw = fw - 20, ph = fh - 20 - 38;
  g.fillStyle = '#9fc7c0';
  g.fillRect(10, 10, pw, ph);
  if (d.anh) {
    const aw = d.anh.naturalWidth || d.anh.width, ah = d.anh.naturalHeight || d.anh.height;
    const t = Math.max(pw / aw, ph / ah); // phủ kín ô ảnh, cắt phần thừa
    const sw = pw / t, sh = ph / t;
    g.drawImage(d.anh, (aw - sw) / 2, (ah - sh) / 2, sw, sh, 10, 10, pw, ph);
  }
  g.strokeStyle = 'rgba(42, 26, 20, .25)';
  g.lineWidth = 1;
  g.strokeRect(10.5, 10.5, pw - 1, ph - 1);
  // chú thích viết dưới ảnh
  let coCT = 17;
  while (coCT > 12 && doRong(g, d.chuThich || '', `700 ${coCT}px ${FONT_TD}`) > pw) coCT--;
  chu(g, d.chuThich || '', fw / 2, ph + 10 + 26, `700 ${coCT}px ${FONT_TD}`, '#4a3326', { canh: 'center' });
  // băng dính vàng
  g.save();
  g.translate(fw / 2, 0);
  g.rotate((5 * Math.PI) / 180);
  g.fillStyle = 'rgba(248, 194, 74, .78)';
  g.fillRect(-38, -9, 76, 18);
  g.restore();
  g.restore();

  // khối dưới: ai check-in ở đâu, ngày, dòng mời và mã QR
  g.fillStyle = VIEN;
  oTron(g, 16, yMoi, W - 32, caoMoi, 10);
  g.fill();
  const xChu = 28, rongChu = W - 32 - 24 - QR - 10;
  const fTen = (dam) => `${dam ? 900 : 700} 14px ${FONT_CHU}`;
  const dongTen = xepDong(g, doanChu(`<b>${escChu(d.ten)}</b> check-in ở <b>${escChu(d.map).replace(/ /g, '&nbsp;')}</b>`), rongChu, fTen, 2);
  veDong(g, dongTen, xChu, yMoi + 22, 17, fTen, '#fff6e0', '#fff6e0');
  let y = yMoi + 22 + dongTen.length * 17;
  const fMoi = () => `700 12px ${FONT_CHU}`;
  const dong = xepDong(g, [{ t: d.moi?.phu || 'Quét mã là vào câu cùng, không cần tải app', dam: false }], rongChu, fMoi, 2);
  veDong(g, dong, xChu, y + 4, 15, fMoi, '#f8c24a', '#f8c24a');
  y += 4 + dong.length * 15;
  chu(g, d.ngay || '', xChu, Math.min(y + 4, yMoi + caoMoi - 10), `600 11px ${FONT_CHU}`, '#d8c6a4');
  if (d.moi?.link) veQR(g, k, d.moi.link, W - 16 - 8 - QR, yMoi + 8, QR);
  return cv;
}
// chữ người chơi đặt trong đoạn có <b>: thoát ký tự HTML để doanChu không hiểu nhầm thẻ
const escChu = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

// ---------- dựng ảnh thẻ ----------
// loai 'ca' | 'loa' | 'checkin'; du: dữ liệu như veTheCa, veTheLoa, veTheCheckIn nhưng ảnh cá là id (anhCa: id loài; canh.ca: id
// loài) để module tự tải; ảnh check-in là canvas chụp sẵn. Trả { cv, blob } ở hệ số k (mặc định 3: 1080 x 1350).
export async function dungThe(loai, du, k = 3) {
  await taiFont();
  const cv = document.createElement('canvas');
  if (loai === 'ca') {
    const anh = du.anhCa ? await taiAnh(`${DUONG.sinhVat.the}${du.anhCa}.webp`).catch(() => null) : null;
    veTheCa(cv, k, { ...du, anh });
  } else if (loai === 'checkin') {
    veTheCheckIn(cv, k, du);
  } else {
    const goc = `${DUONG.goc}gui/`;
    const [anhLoa, nen, ca] = await Promise.all([
      taiAnh(`${goc}anh/icon/loa-phuong.webp`).catch(() => null),
      taiAnh(`${goc}the-share/anh/nen-ben-song.png`).catch(() => null),
      du.canh?.ca ? taiAnh(`${DUONG.sinhVat.the}${du.canh.ca}.webp`).catch(() => null) : null,
    ]);
    veTheLoa(cv, k, { ...du, anhLoa, canh: { nen, nv: du.canh?.nv || null, ca } });
  }
  const blob = await new Promise((xong) => cv.toBlob(xong, 'image/png'));
  return { cv, blob };
}
