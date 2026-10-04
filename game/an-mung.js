// Ăn mừng sinh vật khe nứt và cảnh khe nứt của màn mở đầu (tai-lieu/thiet-ke/khe-nut.md mục 4.5, 6.3). Mọi hình là ô đặc
// đúng lưới map (toạ độ ô, alpha cứng theo bậc, không blur): vòng gợn ngọc quanh phao ngọc, cột ngọc 3 giây ở chỗ câu được
// (mình và người khác cùng map: choi-chung.js gọi cotNgoc khi diễn cá của người đó), sao ngọc vàng kim nổ quanh cá giơ trên đầu,
// chớp trắng 2 khung; màn mở đầu: khe ánh ngọc loé dưới nước (khe), bóng lớn lướt dưới nước (bongLon).
// Vẽ trên lớp nước (canh.themVeNuoc: dưới người, trên mặt nước) và một lớp trên cùng của thế giới (sao, chớp).
import { Graphics } from './vendor/pixi-8.21.0.min.js';

const NGOC = [0x86e3d8, 0x3fcdc4, 0x22aeb0, 0x138a93];
const KIM = 0xf0c254;
const TRANG = 0xf6f2e8;
const VIEN = 0x2a1a14;
// alpha theo bậc (không mờ mượt): 1 -> 0 thành 4 nấc
const nac = (u) => Math.ceil(Math.max(0, Math.min(1, u)) * 4) / 4;

export function taoAnMung({ canh, cauCa }) {
  const tren = new Graphics();
  canh.theGioi.addChildAt(tren, canh.theGioi.getChildIndex(canh.lopY) + 1);
  const cot = []; // { x, y, t }
  const sao = []; // { x, y, vx, vy, t, T, mau, co }
  const khe = []; // { ds: [[x, y]], t, T }
  const bong = []; // { tu, den, t, T }
  let chop = 0; // số khung chớp còn lại
  let tGon = 0;
  let mapCu = null;

  // khe nứt răng cưa: đường gấp khúc ngang quanh (x, y), mỗi đoạn 4 ô lệch lên xuống 1-2 ô, vài nhánh ngắn; giữ cố định trong lượt hiện
  function taoKhe(x, y) {
    const ds = [];
    let cy = 0;
    for (let i = -40; i <= 40; i++) {
      if (i % 4 === 0) cy = Math.max(-5, Math.min(5, cy + (Math.random() < 0.5 ? -1 : 1) * (1 + (Math.random() < 0.4))));
      ds.push([Math.round(x) + i, Math.round(y) + cy]);
      if (i % 13 === 0 && i) for (let k = 1; k <= 5; k++) ds.push([Math.round(x) + i + k, Math.round(y) + cy + (i > 0 ? k : -k)]);
    }
    return ds;
  }

  canh.themVeNuoc((g, dt) => {
    const M = canh.T.M;
    if (M !== mapCu) {
      mapCu = M;
      cot.length = sao.length = khe.length = bong.length = 0;
    }
    // vòng gợn ngọc quanh phao lúc sinh vật khe nứt cắn, kéo
    const p = cauCa.phao;
    if (p.ngoc && p.visible) {
      tGon += dt;
      for (let i = 0; i < 2; i++) {
        const k = (tGon * 0.7 + i * 0.5) % 1;
        const r = 5 + 16 * k;
        canh.veVongPixel(g, Math.round(p.x), Math.round(p.y) + 1, r, r * 0.42, 1, i ? KIM : NGOC[3], nac(1 - k));
      }
    } else tGon = 0;
    // khe ánh ngọc dưới nước: lõi sáng, viền ngọc sẫm, nhấp nháy theo bậc rồi tắt
    for (let i = khe.length - 1; i >= 0; i--) {
      const k = khe[i];
      k.t += dt;
      if (k.t >= k.T) { khe.splice(i, 1); continue; }
      const len = Math.min(1, k.t / 0.4);
      const a = nac(k.t < k.T - 0.6 ? 0.75 + 0.25 * Math.sin(k.t * 9) : (k.T - k.t) / 0.6 * 0.75);
      const n = Math.ceil(k.ds.length * len);
      const giua = k.ds.length >> 1;
      for (let j = 0; j < k.ds.length; j++) {
        if (Math.abs(j - giua) > n / 2) continue;
        const [x, y] = k.ds[j];
        g.rect(x, y - 3, 1, 7).fill({ color: NGOC[3], alpha: 0.5 * a });
        g.rect(x, y - 1, 1, 3).fill({ color: NGOC[1], alpha: a });
        g.rect(x, y, 1, 1).fill({ color: Math.abs(j - giua) < 12 ? TRANG : NGOC[0], alpha: a });
      }
    }
    // bóng lớn màu nước sâu lướt qua: elip dẹt + đuôi, alpha thấp cố định
    for (let i = bong.length - 1; i >= 0; i--) {
      const b = bong[i];
      b.t += dt;
      if (b.t >= b.T) { bong.splice(i, 1); continue; }
      const u = b.t / b.T;
      const x = Math.round(b.tu[0] + (b.den[0] - b.tu[0]) * u);
      const y = Math.round(b.tu[1] + (b.den[1] - b.tu[1]) * u + Math.sin(b.t * 2) * 2);
      const huong = b.den[0] >= b.tu[0] ? 1 : -1;
      for (let yy = -8; yy <= 8; yy++) {
        const w = Math.round(46 * Math.sqrt(1 - (yy / 8.5) ** 2));
        g.rect(x - w, y + yy, 2 * w, 1).fill({ color: NGOC[3], alpha: 0.45 });
      }
      for (let k = 0; k < 16; k++) g.rect(x - huong * (46 + k), y - Math.ceil(k / 2), 1, 1 + 2 * Math.ceil(k / 2)).fill({ color: NGOC[3], alpha: 0.45 });
    }
    // cột ngọc: vươn lên 0,4 giây, giữ, mờ theo bậc ở 0,8 giây cuối
    for (let i = cot.length - 1; i >= 0; i--) {
      const c = cot[i];
      c.t += dt;
      if (c.t >= 3) { cot.splice(i, 1); continue; }
      const cao = Math.round(110 * Math.min(1, c.t / 0.4));
      const a = nac(c.t > 2.2 ? (3 - c.t) / 0.8 : 1);
      const x = Math.round(c.x), y = Math.round(c.y);
      g.rect(x - 11, y - cao, 22, cao).fill({ color: NGOC[2], alpha: 0.45 * a });
      g.rect(x - 6, y - cao, 12, cao).fill({ color: NGOC[1], alpha: 0.7 * a });
      g.rect(x - 2, y - cao, 4, cao).fill({ color: TRANG, alpha: a });
      canh.veVongPixel(g, x, y, 18, 7, 1, NGOC[0], a);
      canh.veVongPixel(g, x, y, 28, 11, 1, NGOC[1], nac(a * 0.75));
      // hạt sáng chạy lên dọc cột
      for (let k = 0; k < 6; k++) {
        const yy = y - ((c.t * 80 + k * 19) % Math.max(1, cao));
        g.rect(x + (k % 2 ? 8 : -9), Math.round(yy), 2, 3).fill({ color: KIM, alpha: a });
      }
    }
    veTren(dt);
  });

  // lớp trên cùng: sao nổ (hình chữ thập 5 ô, giữa vàng kim, cánh ngọc) và chớp trắng
  function veTren(dt) {
    tren.clear();
    for (let i = sao.length - 1; i >= 0; i--) {
      const s = sao[i];
      s.t += dt;
      if (s.t >= s.T) { sao.splice(i, 1); continue; }
      s.x += s.vx * dt;
      s.y += s.vy * dt;
      s.vy += 18 * dt;
      const x = Math.round(s.x), y = Math.round(s.y);
      const a = nac(s.t > s.T - 0.5 ? (s.T - s.t) / 0.5 : 1);
      const c = s.co;
      // chữ thập dày 2 ô, viền nâu than 1 ô (đọc rõ trên nền sáng), tâm vàng kim
      tren.rect(x - c - 1, y - 1, 2 * c + 4, 4).fill({ color: VIEN, alpha: a });
      tren.rect(x - 1, y - c - 1, 4, 2 * c + 4).fill({ color: VIEN, alpha: a });
      tren.rect(x - c, y, 2 * c + 2, 2).fill({ color: s.mau, alpha: a });
      tren.rect(x, y - c, 2, 2 * c + 2).fill({ color: s.mau, alpha: a });
      tren.rect(x, y, 2, 2).fill({ color: KIM, alpha: a });
    }
    if (chop > 0) {
      chop -= 1;
      const k = canh.kh();
      tren.rect(k.trai, k.tren, k.phai - k.trai, k.duoi - k.tren).fill({ color: TRANG, alpha: 0.6 });
    }
  }

  return {
    // cột ngọc 3 giây ở (x, y) toạ độ ô (chỗ phao, chỗ câu)
    cotNgoc(x, y) { cot.push({ x, y, t: 0 }); },
    // con khe nứt lên tay người chơi: chớp trắng 2 khung, sao nổ quanh (x, y) (trên đầu) trong 3 giây
    duoc(x, y) {
      chop = 2;
      for (let i = 0; i < 20; i++) {
        const a = (i / 20) * Math.PI * 2;
        const v = 28 + Math.random() * 34;
        sao.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 16, t: Math.random() * 0.2, T: 2.4 + Math.random() * 0.6, mau: i % 3 ? NGOC[i % 2] : KIM, co: i % 4 ? 3 : 5 });
      }
    },
    khe(x, y, giay = 2.4) { khe.push({ ds: taoKhe(x, y), t: 0, T: giay }); },
    bongLon(tu, den, giay = 3) { bong.push({ tu, den, t: 0, T: giay }); },
    trangThai: () => ({ cot: cot.length, sao: sao.length, khe: khe.length, bong: bong.length, phaoNgoc: !!cauCa.phao.ngoc }),
  };
}
