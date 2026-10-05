// Cá Bống Của Tấm gọi bằng câu (tai-lieu/thiet-ke/khe-nut.md mục 3.2): số liệu `goi` của loài trong sinh-vat/du-lieu.json.
// - Gõ chat có câu `goi.cau` (không dấu cũng nhận) khi chân cách miệng giếng (nước `goi.nuoc` của map `goi.map`, nằm trong hình
//   vật giếng, ngoài lúc gọi là camCau) không quá `goi.banKinh` ô: mở `goi.giay` giây câu giếng riêng người này
//   (canh.moNuocCam), nước giếng sủi bọt pixel, chữ bay "Bống ơi!". Mỗi người một lần mỗi `goi.hoiPhut` phút (localStorage, giờ chung).
// - Lên cá (choi.js chonCa, locLoai): phao trong giếng lúc đang gọi thì mỗi lần câu có `goi.tiLe` ra bống, lúc Trời đổi của map
//   nhân `troiDoi.gap` (troi-doi.js troiDoiMap); mỗi lần gọi ra nhiều nhất một con; trượt thì giếng chỉ có rác của map.
// - Đổi map hay hết giờ thì giếng đóng lại; phao đang ở giếng vẫn câu nốt.
import { Graphics } from './vendor/pixi-8.21.0.min.js';
import { troiDoiMap } from './troi-doi.js';

const KHOA_HOI = 'xom-cau:goi-bong'; // ms giờ chung lần gọi được gần nhất
const MAU_BOT = [0xf6f2e8, 0xbfe9fb, 0x7fd0f0]; // bọt trắng lụa, xanh nước nhạt (bảng màu chung)
const mmss = (ms) => {
  const s = Math.max(0, Math.ceil(ms / 1000));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
};
export const boDauCau = (s) => String(s ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[đĐ]/g, 'd').toLowerCase()
  .replace(/[^a-z0-9]+/g, ' ').trim();

export function taoGoiBong({ G, canh, bayGio, chuBay, thongBao, amThanh, rng = Math.random }) {
  const L = G.LOAI.find((l) => l.goi);
  if (!L) return null;
  const C = L.goi;
  const cauGoi = boDauCau(C.cau);
  let dang = null; // { M, het, daRa, mieng, g, bot: [], tBot, tAm }

  // hộp miệng giếng (ô) của map đang chạy; null nếu map không có nước giếng
  function miengCua(M) {
    if (!M?.o || M.id !== C.map) return null;
    const ds = (M.def.nuoc || []).filter((n) => n.loai === C.nuoc);
    if (!ds.length) return null;
    const xs = ds.flatMap((n) => n.poly.map((p) => p[0])), ys = ds.flatMap((n) => n.poly.map((p) => p[1]));
    const m = { x0: Math.min(...xs), y0: Math.min(...ys), x1: Math.max(...xs), y1: Math.max(...ys), z: ds[0].z ?? null };
    const cx = (m.x0 + m.x1) / 2, cy = (m.y0 + m.y1) / 2;
    // "quanh giếng": đo tới hình vật chứa miệng giếng (vật nhỏ nhất có hình phủ tâm miệng), không có thì tới miệng
    const dt = (q) => (q.anh[2] - q.anh[0]) * (q.anh[3] - q.anh[1]);
    const v = (M.vats || []).filter((q) => q.anh && q.anh[0] <= cx && cx <= q.anh[2] && q.anh[1] <= cy && cy <= q.anh[3]).sort((a, b) => dt(a) - dt(b))[0];
    return { ...m, cx, cy, hop: v ? v.anh : [m.x0, m.y0, m.x1, m.y1] };
  }
  const cachGieng = ({ hop: [x0, y0, x1, y1] }, x, y) => Math.hypot(Math.max(x0 - x, 0, x - x1), Math.max(y0 - y, 0, y - y1));
  const docHoi = () => {
    try { return Number(localStorage.getItem(KHOA_HOI)) || 0; } catch { return 0; }
  };
  const ghiHoi = (t) => {
    try { localStorage.setItem(KHOA_HOI, String(t)); } catch { /* không lưu được thì chỉ giữ trong phiên */ }
  };
  let hoiPhien = 0;
  const conHoi = (now) => Math.max(docHoi(), hoiPhien) + C.hoiPhut * 60000 - now;

  function mo(M, m, now) {
    const g = new Graphics();
    g.zIndex = (m.z ?? m.y1) + 0.5; // trên thân giếng (nước nằm trong hình vật), dưới người đứng trước giếng
    canh.lopY.addChild(g);
    dang = { M, het: now + C.giay * 1000, daRa: false, mieng: m, g, bot: [], tBot: 0, tAm: 0 };
    hoiPhien = now;
    ghiHoi(now);
    canh.moNuocCam(C.nuoc);
    chuBay(m.cx, m.y0 - 6, '<b>Bống ơi!</b>');
    thongBao(`Nước giếng sủi bọt! Thả câu xuống giếng trong <b>${C.giay} giây</b> nha.`);
    amThanh?.phat('tin');
  }
  function dong(baoHet) {
    if (!dang) return;
    dang.g.destroy();
    if (canh.T.M === dang.M) canh.moNuocCam(null);
    dang = null;
    if (baoHet) thongBao('Nước giếng lặng rồi, bống lặn mất tiêu.');
  }

  // chat của người chơi (choi-chung.js chat, sau khi gửi được)
  function khiChat(chu) {
    if (!boDauCau(chu).includes(cauGoi)) return false;
    const M = canh.T.M;
    const m = miengCua(M);
    if (!m || cachGieng(m, canh.nv.x, canh.nv.y) > C.banKinh) {
      thongBao('Phải đứng cạnh giếng nhà Ông Ba (Bến Cây Gạo) gọi thì bống mới nghe.');
      return false;
    }
    if (dang) {
      thongBao('Bống đang nghe rồi, thả câu xuống giếng đi!');
      return false;
    }
    const now = bayGio();
    const con = conHoi(now);
    if (con > 0) {
      thongBao(`Bống mới ngoi lên rồi, chờ <b>${mmss(con)}</b> nữa gọi lại nha.`);
      return false;
    }
    mo(M, m, now);
    return true;
  }

  // chọn loài (choi.js chonCa): ds là loài của map; trả ds đã lọc cho phao ở nước giếng
  function locLoai(mapId, nuocId, ds) {
    if (mapId !== C.map || nuocId !== C.nuoc) return ds;
    const khong = ds.filter((l) => l.id !== L.id);
    if (!dang || dang.daRa) return khong;
    const now = bayGio();
    const td = troiDoiMap(mapId, now);
    const troi = !!td && now >= td.batDau && now < td.ketThuc;
    if (rng() >= C.tiLe * (troi ? L.troiDoi?.gap ?? 1 : 1)) return khong;
    dang.daRa = true;
    return ds.filter((l) => l.id === L.id);
  }

  // bọt pixel trên miệng giếng: chấm 1-2 ô nổi lên rồi vỡ thành 4 chấm chéo, màu đặc, toạ độ ô nguyên
  function veBot(dt) {
    const { g, mieng: m, bot } = dang;
    dang.tBot += dt;
    while (dang.tBot > 0.07) {
      dang.tBot -= 0.07;
      const a = rng() * Math.PI * 2, r = Math.sqrt(rng());
      bot.push({
        x: Math.round(m.cx + Math.cos(a) * r * ((m.x1 - m.x0) / 2 - 2)), y: Math.round(m.cy + Math.sin(a) * r * ((m.y1 - m.y0) / 2 - 1)),
        t: 0, song: 0.45 + rng() * 0.5, co: rng() < 0.3 ? 2 : 1, mau: MAU_BOT[Math.floor(rng() * MAU_BOT.length)],
      });
    }
    g.clear();
    for (let i = bot.length - 1; i >= 0; i--) {
      const b = bot[i];
      b.t += dt;
      if (b.t >= b.song) {
        bot.splice(i, 1);
        continue;
      }
      const len = Math.floor((b.t / b.song) * 3);
      if (b.t < b.song * 0.75) g.rect(b.x, b.y - len, b.co, b.co).fill(b.mau);
      else for (const [dx, dy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) g.rect(b.x + dx, b.y - len + dy, 1, 1).fill(MAU_BOT[0]);
    }
    dang.tAm -= dt;
    if (dang.tAm <= 0) {
      dang.tAm = 0.5 + rng() * 0.6;
      amThanh?.phat('ria');
    }
  }
  canh.themVeNuoc((g, dt) => {
    if (!dang) return;
    if (canh.T.M !== dang.M) return dong(false);
    if (bayGio() >= dang.het) return dong(true);
    if (!dang.g.parent) canh.lopY.addChild(dang.g);
    veBot(dt);
  });

  return {
    khiChat,
    locLoai,
    // kiểm tra tự động: { het, conGiay, daRa } | null, giây còn chờ gọi lại; xoaHoi() bỏ thời gian chờ
    trangThai: () => (dang ? { conGiay: Math.ceil((dang.het - bayGio()) / 1000), daRa: dang.daRa, mieng: dang.mieng } : null),
    conHoiGiay: () => Math.max(0, Math.ceil(conHoi(bayGio()) / 1000)),
    xoaHoi: () => { hoiPhien = 0; ghiHoi(0); },
  };
}
