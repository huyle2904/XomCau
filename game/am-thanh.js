// Âm thanh tổng hợp cho Xóm Câu: không dùng file âm thanh nào, mọi tiếng đều dựng bằng WebAudio
// (dao động, một bộ đệm nhiễu hồng dùng chung, bộ lọc, bao hình). Ba bus: nhạc, môi trường, tiếng động
// -> master -> nén nhẹ (chống vỡ) -> loa. Nhạc nền sinh tự động trên thang ngũ cung (hơi Bắc Do Re Fa Sol La, hoặc
// Do Re Mi Sol La), câu 2 đến 4 ô nhịp, nghỉ vài giây giữa các câu; tiếng đàn tranh gảy, sáo trúc, đàn bầu luyến.
// Môi trường theo map: nước chảy, chim, gió, ếch, tiếng phố xa. Chỉ bật sau cử chỉ đầu tiên của người chơi
// (chính sách tự phát của trình duyệt); tab ẩn thì tạm dừng toàn bộ. Lên lịch bằng setTimeout nhìn trước ngắn,
// nút đã phát xong tự ngắt kết nối để nhẹ CPU trên điện thoại.
//
// API: amThanh.phat(ten, tuyChon), datMap(id), datTroi(kieu), datCaiDat({ nhac, tiengDong }), moKhoa(), trangThai(), doThu(ten, tuyChon).

const AC = globalThis.AudioContext || globalThis.webkitAudioContext;
const OAC = globalThis.OfflineAudioContext || globalThis.webkitOfflineAudioContext;

const MUC_AM = { tat: 0, nho: 0.35, vua: 0.65, to: 1 };
const GIOI_HAN_MS = { keo: 70, cangDay: 120, ria: 80, bam: 40 }; // chặn spam theo tên
const MO_DAN = 2; // giây hoà trộn khi đổi map / bật bus
const NHIN_TRUOC = 0.6; // giây lên lịch trước thời điểm hiện tại
const NHIP_LICH_MS = 220;
const MUC_NHAC = 0.5; // nhạc nhỏ hơn tiếng động

// ---------- Tiện ích ----------
const kep = (x, a, b) => Math.min(b, Math.max(a, x));
const giua = (a, b, nn = Math.random) => a + (b - a) * nn();
const chon = (mang, nn = Math.random) => mang[Math.floor(nn() * mang.length)];

// Ngẫu nhiên có hạt giống (mulberry32) cho nhạc nền
function taoNgauNhien(hat) {
  let a = hat >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function hatGiong(chuoi) {
  let h = 2166136261;
  for (let i = 0; i < chuoi.length; i++) h = Math.imul(h ^ chuoi.charCodeAt(i), 16777619);
  return (h ^ Date.now()) >>> 0;
}

// Trượt tham số không gây tách tiếng
function truot(param, giaTri, t, dai) {
  param.cancelScheduledValues(t);
  param.setValueAtTime(param.value, t);
  param.linearRampToValueAtTime(giaTri, t + dai);
}

// Nhiễu hồng 3 giây dùng chung (lọc Paul Kellet), chuẩn hoá đỉnh 0.9
function taoNhieu(ctx) {
  const n = Math.floor(ctx.sampleRate * 3);
  const buf = ctx.createBuffer(1, n, ctx.sampleRate);
  const d = buf.getChannelData(0);
  let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0, dinh = 0;
  for (let i = 0; i < n; i++) {
    const w = Math.random() * 2 - 1;
    b0 = 0.99886 * b0 + w * 0.0555179;
    b1 = 0.99332 * b1 + w * 0.0750759;
    b2 = 0.969 * b2 + w * 0.153852;
    b3 = 0.8665 * b3 + w * 0.3104856;
    b4 = 0.55 * b4 + w * 0.5329522;
    b5 = -0.7616 * b5 - w * 0.016898;
    const p = b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362;
    b6 = w * 0.115926;
    d[i] = p;
    if (Math.abs(p) > dinh) dinh = Math.abs(p);
  }
  const k = 0.9 / (dinh || 1);
  for (let i = 0; i < n; i++) d[i] *= k;
  return buf;
}

// Đồ thị chung: bus -> master -> nén -> loa
function taoDoThi(ctx) {
  const nen = ctx.createDynamicsCompressor();
  nen.threshold.value = -10;
  nen.knee.value = 12;
  nen.ratio.value = 5;
  nen.attack.value = 0.008;
  nen.release.value = 0.25;
  const master = ctx.createGain();
  master.gain.value = 0.9;
  master.connect(nen);
  nen.connect(ctx.destination);
  const bus = () => { const a = ctx.createGain(); a.gain.value = 1; a.connect(master); return a; };
  return { ctx, on: taoNhieu(ctx), master, nen, busNhac: bus(), busMoiTruong: bus(), busSfx: bus() };
}

// Nhóm nút: gom mọi nút của một tiếng (hoặc một lớp sống lâu) để dọn dẹp gọn.
// xong(): nhóm phát một lần, tự ngắt khi nguồn cuối cùng kết thúc. dung(t): nhóm sống lâu, dừng rồi ngắt.
function taoNhom(g) {
  const ctx = g.ctx;
  const nut = [];
  const nguon = [];
  let cuoi = null, tCuoi = -1, lauDai = null;
  const ghi = (n) => { nut.push(n); return n; };
  const don = () => { for (const n of nut) { try { n.disconnect(); } catch (e) { /* đã ngắt */ } } nut.length = 0; };
  const nguonMoi = (s, t0, t1) => {
    s.start(t0);
    if (t1 != null) { s.stop(t1); if (t1 > tCuoi) { tCuoi = t1; cuoi = s; } } else if (!lauDai) lauDai = s;
    nguon.push(s);
    return ghi(s);
  };
  const nh = {
    ctx, g,
    dao(loai, tan, t0, t1) {
      const o = ctx.createOscillator();
      o.type = loai;
      o.frequency.value = tan;
      return nguonMoi(o, t0, t1);
    },
    on(t0, t1) {
      const s = ctx.createBufferSource();
      s.buffer = g.on;
      s.loop = true;
      s.start(t0, Math.random() * (g.on.duration - 0.2));
      if (t1 != null) { s.stop(t1); if (t1 > tCuoi) { tCuoi = t1; cuoi = s; } } else if (!lauDai) lauDai = s;
      nguon.push(s);
      return ghi(s);
    },
    loc(loai, tan, q = 1) {
      const f = ctx.createBiquadFilter();
      f.type = loai;
      f.frequency.value = tan;
      f.Q.value = q;
      return ghi(f);
    },
    am(muc) { const a = ctx.createGain(); a.gain.value = muc; return ghi(a); },
    // Bao hình: lên tuyến tính `len` giây tới `dinh`, giữ `giu` giây, tắt theo hàm mũ trong `giam` giây
    bao(t0, len, giam, dinh, giu = 0) {
      const a = ctx.createGain();
      const p = a.gain;
      const d = Math.max(dinh, 0.0002);
      p.setValueAtTime(0.0001, t0);
      p.linearRampToValueAtTime(d, t0 + len);
      if (giu > 0) p.setValueAtTime(d, t0 + len + giu);
      p.exponentialRampToValueAtTime(0.0001, t0 + len + giu + giam);
      return ghi(a);
    },
    pan(x) {
      if (!ctx.createStereoPanner) return nh.am(1);
      const p = ctx.createStereoPanner();
      p.pan.value = x;
      return ghi(p);
    },
    // LFO sin -> gain biên độ -> tham số
    lfo(tan, bienDo, param, t0 = 0, t1) {
      const o = nh.dao('sine', tan, t0, t1);
      const d = nh.am(bienDo);
      o.connect(d);
      d.connect(param);
      return d;
    },
    noi(...ds) { for (let i = 0; i + 1 < ds.length; i++) ds[i].connect(ds[i + 1]); return ds[ds.length - 1]; },
    xong() { if (cuoi) cuoi.onended = don; else don(); },
    dung(t) {
      for (const s of nguon) { try { s.stop(t); } catch (e) { /* chưa start hoặc đã stop */ } }
      if (lauDai) lauDai.onended = don;
      else setTimeout(don, Math.max(0, (t - ctx.currentTime) * 1000 + 200));
    },
  };
  return nh;
}

// ---------- Nhạc cụ ----------
// Gảy kiểu đàn tranh: hai dao động lệch nhẹ + bồi âm sáng lúc gảy, lọc thấp tối dần, tắt theo hàm mũ
function gay(nh, dich, tan, t0, giam, muc) {
  const t1 = t0 + giam + 0.05;
  const o1 = nh.dao('triangle', tan, t0, t1);
  const o2 = nh.dao('sine', tan * 1.004, t0, t1);
  const o3 = nh.dao('sine', tan * 3.01, t0, t0 + giam * 0.4);
  const tron = nh.am(1);
  nh.noi(o1, nh.am(0.7), tron);
  nh.noi(o2, nh.am(0.45), tron);
  nh.noi(o3, nh.bao(t0, 0.002, giam * 0.3, 0.16), tron);
  const f = nh.loc('lowpass', tan * 6, 0.8);
  f.frequency.setValueAtTime(Math.min(tan * 7, 9000), t0);
  f.frequency.exponentialRampToValueAtTime(Math.max(tan * 1.6, 200), t0 + giam * 0.7);
  nh.noi(tron, f, nh.bao(t0, 0.004, giam, muc), dich);
  return t1;
}

// Sáo trúc: sin + chút tam giác, lên chậm, rung nhẹ sau 0.3 giây, hơi thở là nhiễu lọc dải hẹp quanh nốt
function sao(nh, dich, tan, t0, dai, muc) {
  const t1 = t0 + dai + 0.25;
  const o1 = nh.dao('sine', tan, t0, t1);
  const o2 = nh.dao('triangle', tan, t0, t1);
  const rung = nh.lfo(5.2, 0, o1.frequency, t0, t1);
  rung.gain.setValueAtTime(0, t0);
  rung.gain.linearRampToValueAtTime(tan * 0.012, t0 + 0.4);
  rung.connect(o2.frequency);
  const tron = nh.am(1);
  o1.connect(tron);
  nh.noi(o2, nh.loc('lowpass', tan * 2.5, 0.7), nh.am(0.25), tron);
  const hoi = nh.on(t0, t1);
  nh.noi(hoi, nh.loc('bandpass', tan, 14), nh.am(0.5), tron);
  nh.noi(hoi, nh.loc('bandpass', 2600, 0.6), nh.am(0.025), tron);
  nh.noi(tron, nh.bao(t0, 0.08, 0.2, muc, Math.max(dai - 0.08, 0.02)), dich);
  return t1;
}

// Đàn bầu: sin luyến từ dưới lên nốt, rung chậm, bồi âm 2 nhỏ
function bau(nh, dich, tan, t0, giam, muc) {
  const t1 = t0 + giam + 0.05;
  const o1 = nh.dao('sine', tan, t0, t1);
  o1.frequency.setValueAtTime(tan * 0.9, t0);
  o1.frequency.exponentialRampToValueAtTime(tan, t0 + 0.28);
  const rung = nh.lfo(4.6, 0, o1.frequency, t0, t1);
  rung.gain.setValueAtTime(0, t0 + 0.25);
  rung.gain.linearRampToValueAtTime(tan * 0.02, t0 + 0.7);
  const o2 = nh.dao('sine', tan * 2, t0, t1);
  o2.frequency.setValueAtTime(tan * 1.8, t0);
  o2.frequency.exponentialRampToValueAtTime(tan * 2, t0 + 0.28);
  const tron = nh.am(1);
  o1.connect(tron);
  nh.noi(o2, nh.am(0.2), tron);
  nh.noi(tron, nh.loc('lowpass', tan * 4, 0.7), nh.bao(t0, 0.012, giam, muc), dich);
  return t1;
}

// Nền trầm êm: gốc + quãng năm, lên chậm, giữ, tắt chậm
function nenTram(nh, dich, tan, t0, giu, muc) {
  const t1 = t0 + 1.2 + giu + 1.8;
  const o1 = nh.dao('sine', tan, t0, t1);
  const o2 = nh.dao('sine', tan * 1.5, t0, t1);
  const tron = nh.am(1);
  o1.connect(tron);
  nh.noi(o2, nh.am(0.35), tron);
  nh.noi(tron, nh.loc('lowpass', 420, 0.7), nh.bao(t0, 1.2, 1.6, muc, giu), dich);
  return t1;
}

// "Ting" chuông nhỏ: cơ bản + bồi âm lệch kiểu chuông
function ting(nh, dich, tan, t0, giam, muc) {
  const t1 = t0 + giam + 0.05;
  const o1 = nh.dao('sine', tan, t0, t1);
  const o2 = nh.dao('sine', tan * 2.76, t0, t0 + giam * 0.5);
  const tron = nh.am(1);
  o1.connect(tron);
  nh.noi(o2, nh.bao(t0, 0.002, giam * 0.35, 0.3), tron);
  nh.noi(tron, nh.bao(t0, 0.003, giam, muc), dich);
  return t1;
}

// Tiếng loa phường nhỏ: sin + tam giác qua lọc dải trung
function tiengLoa(nh, dich, tan, t0, giam, muc) {
  const t1 = t0 + giam + 0.05;
  const o1 = nh.dao('sine', tan, t0, t1);
  const o2 = nh.dao('triangle', tan, t0, t1);
  const tron = nh.am(1);
  o1.connect(tron);
  nh.noi(o2, nh.am(0.3), tron);
  nh.noi(tron, nh.loc('bandpass', 2000, 0.7), nh.bao(t0, 0.012, giam, muc), dich);
  return t1;
}

// Toé nước: nhiễu lọc dải, tần số rơi dần
function tiengToe(nh, dich, t0, muc, dai = 0.3) {
  const n = nh.on(t0, t0 + dai + 0.05);
  const f = nh.loc('bandpass', 1500, 1);
  f.frequency.setValueAtTime(1900, t0);
  f.frequency.exponentialRampToValueAtTime(550, t0 + dai);
  nh.noi(n, f, nh.bao(t0, 0.015, dai, muc), dich);
  return t0 + dai + 0.05;
}

// ---------- Tiếng động (SFX) ----------
// Mỗi hàm: (nh, dich, t0, tc) -> thời điểm kết thúc. tc.am: nhân âm lượng; tc.muc: cường độ; tc.hiem: bậc hiếm.
const SFX = {
  // Vung cần: nhiễu lọc dải quét cao -> thấp
  quang(nh, dich, t0, tc) {
    const v = vAm(tc);
    const n = nh.on(t0, t0 + 0.4);
    const f = nh.loc('bandpass', 2600, 1.3);
    f.frequency.setValueAtTime(3200, t0);
    f.frequency.exponentialRampToValueAtTime(360, t0 + 0.32);
    nh.noi(n, f, nh.bao(t0, 0.04, 0.3, 2.2 * v), dich);
    return t0 + 0.4;
  },
  // Phao rơi xuống nước: "bụp" sin rơi cao độ + bọt nhỏ
  phaoRoi(nh, dich, t0, tc) {
    const v = vAm(tc);
    const o = nh.dao('sine', 620, t0, t0 + 0.35);
    o.frequency.exponentialRampToValueAtTime(170, t0 + 0.13);
    nh.noi(o, nh.bao(t0, 0.008, 0.28, 0.5 * v), dich);
    const o2 = nh.dao('sine', 140, t0 + 0.05, t0 + 0.45);
    o2.frequency.setValueAtTime(140, t0 + 0.05);
    o2.frequency.exponentialRampToValueAtTime(85, t0 + 0.38);
    nh.noi(o2, nh.bao(t0 + 0.05, 0.03, 0.33, 0.3 * v), dich);
    const n = nh.on(t0, t0 + 0.2);
    nh.noi(n, nh.loc('bandpass', 2400, 1.2), nh.bao(t0, 0.01, 0.16, 0.5 * v), dich);
    return t0 + 0.45;
  },
  // Cá rỉa: tích nhỏ trên mặt nước
  ria(nh, dich, t0, tc) {
    const v = vAm(tc);
    const o = nh.dao('sine', 1500, t0, t0 + 0.13);
    o.frequency.exponentialRampToValueAtTime(900, t0 + 0.09);
    nh.noi(o, nh.bao(t0, 0.004, 0.11, 0.4 * v), dich);
    const n = nh.on(t0, t0 + 0.05);
    nh.noi(n, nh.loc('highpass', 3000, 0.8), nh.bao(t0, 0.003, 0.04, 0.3 * v), dich);
    return t0 + 0.13;
  },
  // Cá cắn: toé nước + "ting" sáng báo động
  can(nh, dich, t0, tc) {
    const v = vAm(tc);
    tiengToe(nh, dich, t0, 1.0 * v, 0.28);
    return ting(nh, dich, 1760, t0 + 0.03, 0.5, 0.32 * v);
  },
  // Sinh vật khe nứt cắn (mo-dau.js / an-mung.js): chuông đồng trầm ngân, thêm "ting" ngọc cao
  chuongNgoc(nh, dich, t0, tc) {
    const v = vAm(tc);
    ting(nh, dich, 392, t0, 1.8, 0.3 * v);
    ting(nh, dich, 587.33, t0 + 0.02, 1.4, 0.16 * v);
    return ting(nh, dich, 2349.32, t0 + 0.18, 0.9, 0.12 * v);
  },
  // Quay máy: một tích cơ khí, cao hơn khi quay nhanh
  keo(nh, dich, t0, tc) {
    const v = vAm(tc);
    const muc = kep(tc.muc ?? 0.5, 0, 1);
    const o = nh.dao('square', 700 * (1 + 0.6 * muc), t0, t0 + 0.05);
    nh.noi(o, nh.loc('bandpass', 1800 + 1400 * muc, 2), nh.bao(t0, 0.002, 0.045, 0.7 * v), dich);
    const n = nh.on(t0, t0 + 0.03);
    nh.noi(n, nh.loc('highpass', 2500, 0.7), nh.bao(t0, 0.002, 0.025, 0.5 * v), dich);
    return t0 + 0.06;
  },
  // Dây căng: tiếng rít/kẽo kẹt, to và cao hơn theo muc
  cangDay(nh, dich, t0, tc) {
    const v = vAm(tc);
    const muc = kep(tc.muc ?? 0.5, 0, 1);
    const tan = 160 + 260 * muc;
    const o = nh.dao('sawtooth', tan, t0, t0 + 0.3);
    o.frequency.setValueAtTime(tan * 0.95, t0);
    o.frequency.linearRampToValueAtTime(tan * 1.06, t0 + 0.25);
    nh.lfo(26 + 22 * muc, tan * 0.05, o.frequency, t0, t0 + 0.3);
    nh.noi(o, nh.loc('bandpass', 900 + 1700 * muc, 6), nh.bao(t0, 0.03, 0.22, (0.7 + 1.0 * muc) * v), dich);
    const n = nh.on(t0, t0 + 0.25);
    nh.noi(n, nh.loc('bandpass', 2600, 2), nh.bao(t0, 0.02, 0.2, (0.15 + 0.3 * muc) * v), dich);
    return t0 + 0.3;
  },
  // Đứt dây: cạch sắc + tiếng dây bật rơi cao độ
  dutDay(nh, dich, t0, tc) {
    const v = vAm(tc);
    const n = nh.on(t0, t0 + 0.03);
    nh.noi(n, nh.loc('highpass', 2000, 0.7), nh.bao(t0, 0.001, 0.02, 1.2 * v), dich);
    const o = nh.dao('triangle', 900, t0 + 0.01, t0 + 0.5);
    o.frequency.setValueAtTime(900, t0 + 0.01);
    o.frequency.exponentialRampToValueAtTime(180, t0 + 0.36);
    nh.noi(o, nh.loc('lowpass', 2500, 0.8), nh.bao(t0 + 0.01, 0.003, 0.42, 0.45 * v), dich);
    const o2 = nh.dao('sine', 1300, t0 + 0.01, t0 + 0.25);
    o2.frequency.setValueAtTime(1300, t0 + 0.01);
    o2.frequency.exponentialRampToValueAtTime(220, t0 + 0.2);
    nh.noi(o2, nh.bao(t0 + 0.01, 0.003, 0.2, 0.2 * v), dich);
    return t0 + 0.5;
  },
  // Cá sổng: toé nước + hai nốt "ôi" đi xuống
  song(nh, dich, t0, tc) {
    const v = vAm(tc);
    tiengToe(nh, dich, t0, 0.9 * v, 0.35);
    const loc = nh.loc('lowpass', 1800, 0.7);
    loc.connect(dich);
    const o1 = nh.dao('triangle', 392, t0 + 0.12, t0 + 0.45);
    o1.frequency.setValueAtTime(392, t0 + 0.12);
    o1.frequency.exponentialRampToValueAtTime(360, t0 + 0.42);
    nh.noi(o1, nh.bao(t0 + 0.12, 0.02, 0.28, 0.3 * v), loc);
    const o2 = nh.dao('triangle', 311, t0 + 0.42, t0 + 0.95);
    o2.frequency.setValueAtTime(311, t0 + 0.42);
    o2.frequency.exponentialRampToValueAtTime(255, t0 + 0.85);
    nh.noi(o2, nh.bao(t0 + 0.42, 0.02, 0.48, 0.3 * v), loc);
    return t0 + 0.95;
  },
  // Được cá: 4 nốt gảy vui (Đô Rê Sol Đô) + trầm
  duoc(nh, dich, t0, tc) {
    const v = vAm(tc);
    gay(nh, dich, 261.63, t0, 1.0, 0.16 * v);
    const not = [523.25, 587.33, 783.99, 1046.5];
    let t1 = t0;
    not.forEach((f, i) => { t1 = gay(nh, dich, f, t0 + i * 0.14, 0.75, 0.24 * v); });
    return t1;
  },
  // Được cá hiếm: rải ngũ cung lên cao + chuông lấp lánh, dài và dày hơn theo bậc hiếm
  duocHiem(nh, dich, t0, tc) {
    const v = vAm(tc);
    const bac = { hiem: 0, quy: 1, 'huyen-thoai': 2, 'than-thoai': 3 }[tc.hiem] ?? 0;
    const thang = [523.25, 587.33, 698.46, 783.99, 880, 1046.5, 1174.66, 1396.91, 1567.98, 1760, 2093, 2349.32];
    const so = 6 + bac * 2;
    const buoc = 0.11 - bac * 0.01;
    gay(nh, dich, 261.63, t0, 1.4, 0.14 * v);
    for (let i = 0; i < so; i++) gay(nh, dich, thang[i], t0 + i * buoc, 0.8 + bac * 0.1, 0.2 * v);
    const tC = t0 + so * buoc;
    let t1 = ting(nh, dich, 2093, tC, 1.2 + 0.3 * bac, 0.2 * v);
    if (bac >= 1) t1 = ting(nh, dich, 3135.96, tC + 0.1, 1.0 + 0.3 * bac, 0.12 * v);
    if (bac >= 2) t1 = ting(nh, dich, 1567.98, tC + 0.2, 1.4 + 0.3 * bac, 0.14 * v);
    if (bac >= 3) t1 = ting(nh, dich, 2637.02, tC + 0.32, 1.9, 0.12 * v);
    // lấp lánh: nhiễu cao có tremolo
    const dai = 0.6 + 0.35 * bac;
    const n = nh.on(tC, tC + dai + 0.1);
    const run = nh.am(0.5);
    nh.lfo(12, 0.5, run.gain, tC, tC + dai + 0.1);
    nh.noi(n, nh.loc('highpass', 7000, 0.7), run, nh.bao(tC, 0.05, dai, (0.4 + 0.15 * bac) * v), dich);
    return Math.max(t1, tC + dai + 0.1);
  },
  // Bấm nút: cạch gỗ mềm
  bam(nh, dich, t0, tc) {
    const v = vAm(tc);
    const o = nh.dao('sine', 640, t0, t0 + 0.06);
    o.frequency.exponentialRampToValueAtTime(300, t0 + 0.035);
    nh.noi(o, nh.bao(t0, 0.002, 0.05, 0.45 * v), dich);
    const n = nh.on(t0, t0 + 0.02);
    nh.noi(n, nh.loc('bandpass', 1600, 1.5), nh.bao(t0, 0.002, 0.012, 0.9 * v), dich);
    return t0 + 0.06;
  },
  // Mở thẻ: vút lên lấp lánh rồi "ting"
  moThe(nh, dich, t0, tc) {
    const v = vAm(tc);
    const n = nh.on(t0, t0 + 0.42);
    const f = nh.loc('bandpass', 800, 1.2);
    f.frequency.setValueAtTime(500, t0);
    f.frequency.exponentialRampToValueAtTime(4500, t0 + 0.32);
    nh.noi(n, f, nh.bao(t0, 0.06, 0.3, 0.9 * v, 0.05), dich);
    const o = nh.dao('sine', 500, t0, t0 + 0.4);
    o.frequency.exponentialRampToValueAtTime(1500, t0 + 0.3);
    nh.noi(o, nh.bao(t0, 0.05, 0.3, 0.12 * v), dich);
    return ting(nh, dich, 1567.98, t0 + 0.3, 0.55, 0.24 * v);
  },
  // Thông báo: hai nốt loa nhỏ
  tin(nh, dich, t0, tc) {
    const v = vAm(tc);
    tiengLoa(nh, dich, 880, t0, 0.22, 0.3 * v);
    return tiengLoa(nh, dich, 1174.66, t0 + 0.17, 0.45, 0.3 * v);
  },
  // Chích điện (NPC động Tư Chích, npc-dong.js): rè điện ù ù rồi tách tách
  chichDien(nh, dich, t0, tc) {
    const v = vAm(tc);
    const o = nh.dao('sawtooth', 110, t0, t0 + 0.8);
    nh.lfo(31, 40, o.frequency, t0, t0 + 0.8);
    nh.noi(o, nh.loc('bandpass', 1400, 2), nh.bao(t0, 0.01, 0.7, 0.9 * v), dich);
    for (let i = 0; i < 6; i++) {
      const t = t0 + 0.05 + i * 0.12 + (i % 2) * 0.03;
      const n = nh.on(t, t + 0.03);
      nh.noi(n, nh.loc('highpass', 3200, 0.7), nh.bao(t, 0.001, 0.025, 0.8 * v), dich);
    }
    return t0 + 0.85;
  },
  // Nhảy xuống nước (NPC động Ba Chọi, npc-dong.js): "ùm" trầm rồi toé lớn
  nhayNuoc(nh, dich, t0, tc) {
    const v = vAm(tc);
    const o = nh.dao('sine', 180, t0, t0 + 0.5);
    o.frequency.exponentialRampToValueAtTime(55, t0 + 0.4);
    nh.noi(o, nh.bao(t0, 0.01, 0.42, 0.9 * v), dich);
    tiengToe(nh, dich, t0 + 0.02, 1.6 * v, 0.7);
    return tiengToe(nh, dich, t0 + 0.25, 0.8 * v, 0.5);
  },
  // Sấm xa (Giông, troi-doi.js): sau chớp `tre` giây; ì ầm trầm lăn dài, đầu có tiếng rắc nghẹt vì ở xa
  samXa(nh, dich, t0, tc) {
    const v = vAm(tc);
    const t = t0 + (tc.tre ?? 0);
    const n = nh.on(t, t + 4.2);
    const f = nh.loc('lowpass', 220, 0.8);
    f.frequency.setValueAtTime(220, t);
    f.frequency.exponentialRampToValueAtTime(70, t + 3.8);
    const run = nh.am(0.7);
    nh.lfo(giua(5, 8), 0.3, run.gain, t, t + 4.2);
    nh.noi(n, f, run, nh.bao(t, 0.35, 3.2, 0.9 * v, 0.3), dich);
    const c = nh.on(t, t + 0.6);
    nh.noi(c, nh.loc('bandpass', 700, 0.9), nh.bao(t, 0.02, 0.45, 0.22 * v), dich);
    return t + 4.2;
  },
};
function vAm(tc) { return kep(tc.am ?? 1, 0, 1); }

// ---------- Môi trường ----------
// Cấu hình từng map: nuoc (nước chảy), song (sóng), gio, thanhPho (lớp liên tục); roc (róc rách), chim, ech (sự kiện)
const MOI_TRUONG = {
  'ben-ong-ba': {
    nuoc: { muc: 0.2, tan: 650, q: 0.8 },
    roc: { khoang: [2, 6], muc: 0.07 },
    chim: { khoang: [2.5, 7], so: [2, 5], cao: [2400, 4800], dai: [0.06, 0.12], muc: 0.08 },
    gio: { muc: 0.05 },
  },
  'ao-lang': {
    nuoc: { muc: 0.13, tan: 480, q: 0.9, cham: true },
    roc: { khoang: [3, 8], muc: 0.05 },
    chim: { khoang: [3, 8], so: [2, 4], cao: [2200, 4600], dai: [0.06, 0.13], muc: 0.07 },
    ech: { khoang: [8, 20], muc: 0.12 },
  },
  'bo-song': {
    nuoc: { muc: 0.22, tan: 600, q: 0.6 },
    song: { muc: 0.16 },
    roc: { khoang: [2, 5], muc: 0.06 },
    gio: { muc: 0.1 },
    chim: { khoang: [7, 15], so: [1, 3], cao: [2400, 4500], dai: [0.07, 0.13], muc: 0.06 },
  },
  'pho-cau-son': {
    nuoc: { muc: 0.11, tan: 850, q: 1 },
    roc: { khoang: [4, 9], muc: 0.04 },
    chim: { khoang: [2, 5], so: [3, 7], cao: [2800, 4200], dai: [0.035, 0.06], muc: 0.07, se: true },
    thanhPho: { muc: 0.06 },
  },
  // thác ầm ở xa (dải rộng, to hơn suối), gió reo qua rừng thông, chim rừng thưa và cao
  'doi-thong-thac-bac': {
    nuoc: { muc: 0.24, tan: 900, q: 0.45 },
    roc: { khoang: [2, 5], muc: 0.06 },
    gio: { muc: 0.09 },
    chim: { khoang: [4, 10], so: [2, 4], cao: [3000, 5200], dai: [0.05, 0.1], muc: 0.06 },
  },
  macDinh: {
    nuoc: { muc: 0.15, tan: 600, q: 0.8 },
    roc: { khoang: [3, 7], muc: 0.05 },
    chim: { khoang: [3, 8], so: [2, 4], cao: [2400, 4600], dai: [0.06, 0.12], muc: 0.07 },
  },
};

// Nước chảy: nhiễu qua lọc dải 300 đến 1500 Hz, LFO chậm lên biên độ và tần số lọc
function lopNuoc(nh, dich, c, t0) {
  const n = nh.on(t0);
  const f = nh.loc('bandpass', c.tan, c.q);
  const a = nh.am(c.muc);
  const k = c.cham ? 0.6 : 1;
  nh.lfo(0.07 * k, c.muc * 0.4, a.gain, t0);
  nh.lfo(0.113 * k, c.tan * 0.35, f.frequency, t0);
  nh.lfo(0.031 * k, c.muc * 0.25, a.gain, t0);
  nh.noi(n, f, a, dich);
}
// Sóng lớn: nhiễu lọc thấp dâng rút chậm + chút xì cao
function lopSong(nh, dich, c, t0) {
  const n = nh.on(t0);
  const a = nh.am(c.muc);
  nh.lfo(0.09, c.muc * 0.8, a.gain, t0);
  nh.noi(n, nh.loc('lowpass', 500, 0.6), a, dich);
  const a2 = nh.am(c.muc * 0.4);
  nh.lfo(0.09, c.muc * 0.35, a2.gain, t0);
  nh.noi(n, nh.loc('bandpass', 1300, 0.8), a2, dich);
}
// Gió nhẹ: nhiễu lọc thấp, dâng rất chậm
function lopGio(nh, dich, c, t0) {
  const n = nh.on(t0);
  const f = nh.loc('lowpass', 320, 0.5);
  const a = nh.am(c.muc);
  nh.lfo(0.045, c.muc * 0.7, a.gain, t0);
  nh.lfo(0.03, 140, f.frequency, t0);
  nh.noi(n, f, a, dich);
}
// Phố xa: ù trầm rất nhỏ
function lopThanhPho(nh, dich, c, t0) {
  const n = nh.on(t0);
  nh.noi(n, nh.loc('lowpass', 140, 0.7), nh.am(c.muc), dich);
  const o = nh.dao('sine', 58, t0);
  nh.noi(o, nh.am(c.muc * 0.25), dich);
}
// Róc rách: 1 đến 3 "bụp" nhỏ, trầm
function suKienRoc(g, dich, t, c) {
  const nh = taoNhom(g);
  const so = 1 + Math.floor(Math.random() * 3);
  let tt = t;
  for (let i = 0; i < so; i++) {
    const tan = giua(220, 340);
    const o = nh.dao('sine', tan, tt, tt + 0.16);
    o.frequency.setValueAtTime(tan, tt);
    o.frequency.exponentialRampToValueAtTime(tan * 0.5, tt + 0.12);
    nh.noi(o, nh.loc('lowpass', 700, 0.7), nh.bao(tt, 0.01, 0.13, c.muc * giua(0.6, 1)), dich);
    tt += giua(0.12, 0.3);
  }
  nh.xong();
  return tt + giua(c.khoang[0], c.khoang[1]);
}
// Một tiếng chim: sin quét nhanh lên rồi xuống
function tiengChim(nh, dich, t0, tan, dai, muc, se) {
  const o = nh.dao('sine', tan, t0, t0 + dai + 0.02);
  o.frequency.setValueAtTime(tan, t0);
  if (se) {
    o.frequency.exponentialRampToValueAtTime(tan * 1.25, t0 + dai * 0.5);
    o.frequency.exponentialRampToValueAtTime(tan * 0.9, t0 + dai);
  } else {
    o.frequency.exponentialRampToValueAtTime(tan * giua(1.2, 1.6), t0 + dai * 0.4);
    o.frequency.exponentialRampToValueAtTime(tan * giua(0.7, 0.95), t0 + dai);
  }
  nh.noi(o, nh.bao(t0, dai * 0.25, dai * 0.5, muc, dai * 0.25), dich);
}
// Nhóm chim: vài tiếng liền nhau, lệch trái phải ngẫu nhiên
function suKienChim(g, dich, t, c) {
  const nh = taoNhom(g);
  const pan = nh.pan(giua(-0.8, 0.8));
  pan.connect(dich);
  const so = Math.round(giua(c.so[0], c.so[1]));
  const tanGoc = giua(c.cao[0], c.cao[1]);
  let tt = t;
  for (let i = 0; i < so; i++) {
    const dai = giua(c.dai[0], c.dai[1]);
    tiengChim(nh, pan, tt, c.se ? tanGoc * giua(0.95, 1.05) : tanGoc * giua(0.85, 1.15), dai, c.muc, c.se);
    tt += dai + giua(0.04, c.se ? 0.1 : 0.18);
  }
  nh.xong();
  return tt + giua(c.khoang[0], c.khoang[1]);
}
// Ếch: 2 đến 4 tiếng ộp trầm, răng cưa lọc thấp có điều biên
function suKienEch(g, dich, t, c) {
  const nh = taoNhom(g);
  const pan = nh.pan(giua(-0.6, 0.6));
  pan.connect(dich);
  const so = 2 + Math.floor(Math.random() * 3);
  const tan = giua(120, 240);
  let tt = t;
  for (let i = 0; i < so; i++) {
    const o = nh.dao('sawtooth', tan, tt, tt + 0.35);
    const run = nh.am(0.5);
    nh.lfo(giua(20, 30), 0.5, run.gain, tt, tt + 0.35);
    nh.noi(o, nh.loc('lowpass', 480, 2), run, nh.bao(tt, 0.03, 0.12, c.muc, 0.15), pan);
    tt += giua(0.32, 0.5);
  }
  nh.xong();
  return tt + giua(c.khoang[0], c.khoang[1]);
}

// Lặp sự kiện: ham(t) phát tại t và trả về thời điểm lần sau (null để dừng)
function lapLai(bo, t, ham) {
  bo.hangDoi.push({ t, ham: () => { const tt = ham(t); if (tt != null) lapLai(bo, tt, ham); } });
}
// Chạy mọi sự kiện có t < t1 (sự kiện mới sinh ra trong cùng cửa sổ cũng được chạy)
function chayHangDoi(bo, t1) {
  for (let vong = 0; vong < 8; vong++) {
    const sap = bo.hangDoi.filter((e) => e.t < t1);
    if (!sap.length) break;
    bo.hangDoi = bo.hangDoi.filter((e) => e.t >= t1);
    for (const e of sap) e.ham();
  }
}

// Bộ môi trường cho một map: nut (gain đầu ra, bắt đầu 0), lenLich(t1), dung(t)
function taoBoMoiTruong(g, dich, id, t0) {
  const c = MOI_TRUONG[id] || MOI_TRUONG.macDinh;
  const nh = taoNhom(g);
  const nut = nh.am(0);
  nut.connect(dich);
  const bo = { id, nut, muc: 1, hangDoi: [], lenLich(t1) { chayHangDoi(bo, t1); }, dung(t) { nh.dung(t); } };
  if (c.nuoc) lopNuoc(nh, nut, c.nuoc, t0);
  if (c.song) lopSong(nh, nut, c.song, t0);
  if (c.gio) lopGio(nh, nut, c.gio, t0);
  if (c.thanhPho) lopThanhPho(nh, nut, c.thanhPho, t0);
  if (c.roc) lapLai(bo, t0 + giua(1, 3), (t) => suKienRoc(g, nut, t, c.roc));
  if (c.chim) lapLai(bo, t0 + giua(0.5, 2.5), (t) => suKienChim(g, nut, t, c.chim));
  if (c.ech) lapLai(bo, t0 + giua(3, 8), (t) => suKienEch(g, nut, t, c.ech));
  return bo;
}

// ---------- Trời đổi (troi-doi.js) ----------
// Mưa: nhiễu hồng lọc dải cao (hạt lộp độp) + dải trầm (mưa trên mặt nước), lên xuống nhẹ
function lopMua(nh, dich, muc, t0) {
  const n = nh.on(t0);
  const a = nh.am(muc);
  nh.lfo(0.13, muc * 0.15, a.gain, t0);
  nh.noi(n, nh.loc('highpass', 1200, 0.5), nh.loc('lowpass', 6500, 0.4), a, dich);
  const n2 = nh.on(t0);
  nh.noi(n2, nh.loc('bandpass', 450, 0.6), nh.am(muc * 0.5), dich);
}
// Nước xoáy: nhiễu lọc thấp cộng hưởng, tần số lọc đưa qua lại chậm như nước cuộn
function lopXoay(nh, dich, muc, t0) {
  const n = nh.on(t0);
  const f = nh.loc('lowpass', 260, 2.5);
  const a = nh.am(muc);
  nh.lfo(0.22, 120, f.frequency, t0);
  nh.lfo(0.17, muc * 0.5, a.gain, t0);
  nh.noi(n, f, a, dich);
}
// Nước nhỏ giọt: "tách" sin ngắn rơi tần số, lệch trái phải
function suKienGiot(g, dich, t, c) {
  const nh = taoNhom(g);
  const tan = giua(1400, 2600);
  const o = nh.dao('sine', tan, t, t + 0.09);
  o.frequency.setValueAtTime(tan, t);
  o.frequency.exponentialRampToValueAtTime(tan * 0.6, t + 0.07);
  nh.noi(o, nh.bao(t, 0.003, 0.07, c.muc * giua(0.5, 1)), nh.pan(giua(-0.7, 0.7)), dich);
  nh.xong();
  return t + giua(c.khoang[0], c.khoang[1]);
}
const TROI_AM = {
  sam: { gio: 0.08 },
  mua: { mua: 0.13, giot: { khoang: [0.12, 0.5], muc: 0.05 } },
  xoay: { xoay: 0.16, gio: 0.04 },
  suong: { gio: 0.05 },
  giong: { mua: 0.22, giot: { khoang: [0.08, 0.3], muc: 0.06 }, xoay: 0.12, gio: 0.1 },
};
// Bộ tiếng trời đổi (bus môi trường, chồng lên bộ của map): id là kiểu
function taoBoTroi(g, dich, id, t0) {
  const c = TROI_AM[id] || {};
  const nh = taoNhom(g);
  const nut = nh.am(0);
  nut.connect(dich);
  const bo = { id, nut, muc: 1, hangDoi: [], lenLich(t1) { chayHangDoi(bo, t1); }, dung(t) { nh.dung(t); } };
  if (c.mua) lopMua(nh, nut, c.mua, t0);
  if (c.xoay) lopXoay(nh, nut, c.xoay, t0);
  if (c.gio) lopGio(nh, nut, { muc: c.gio }, t0);
  if (c.giot) lapLai(bo, t0 + giua(0.2, 0.8), (t) => suKienGiot(g, nut, t, c.giot));
  return bo;
}

// ---------- Nhạc nền sinh tự động ----------
// nửa cung từ gốc; tram: ngũ cung oán (Do Mib Fa Sol Sib), nhạc chuyển sang lúc trời đổi
const THANG = { bac: [0, 2, 5, 7, 9], xuan: [0, 2, 4, 7, 9], tram: [0, 3, 5, 7, 10] };
// goc: tần số gốc; bpm; thang; nghi: khoảng nghỉ giữa câu (giây); cao: số bậc dùng được; vui: nhiều nốt ngắn hơn
const NHAC = {
  'ben-ong-ba': { goc: 261.63, bpm: 72, thang: 'bac', nghi: [3, 6], cao: 9 },
  'ao-lang': { goc: 261.63, bpm: 66, thang: 'bac', nghi: [4, 7.5], cao: 9 },
  'bo-song': { goc: 196, bpm: 60, thang: 'bac', nghi: [5, 9], cao: 12, rong: true },
  'pho-cau-son': { goc: 293.66, bpm: 76, thang: 'xuan', nghi: [2.5, 5], cao: 9, vui: true },
  'doi-thong-thac-bac': { goc: 220, bpm: 62, thang: 'bac', nghi: [4, 7.5], cao: 11, rong: true },
  macDinh: { goc: 261.63, bpm: 68, thang: 'bac', nghi: [3.5, 6.5], cao: 9 },
};
const BAC_ON_DINH = [0, 3, 5, 8, 10, 13]; // gốc và sol ở các quãng tám
function tanBac(c, b) {
  const thang = THANG[c.thang];
  return c.goc * Math.pow(2, Math.floor(b / 5) + thang[b % 5] / 12);
}

// Sinh một câu nhạc 2 đến 4 ô nhịp 4/4: giai điệu đi bậc, kết trên bậc ổn định; trầm ở đầu ô; nền êm.
// Mọi nốt được đẩy vào hàng đợi và chỉ dựng nút khi tới gần thời điểm phát.
function sinhCau(g, dich, bo, tt) {
  const { c, nn } = tt;
  const nhip = 60 / c.bpm;
  const soO = 2 + Math.floor(nn() * 3);
  const tong = soO * 4;
  const r0 = nn();
  const kieu = r0 < 0.55 ? 'tranh' : r0 < 0.85 ? 'sao' : 'bau';
  const t0 = tt.tTiep;
  const doDai = kieu === 'bau' ? [2, 2, 3, 4] : c.vui ? [0.5, 0.5, 1, 1, 1, 1.5, 2] : [0.5, 1, 1, 1, 1.5, 2];
  let b = tt.bac, p = 0;
  const not = [];
  while (p < tong - 2) {
    const r = nn();
    let buoc = r < 0.12 ? 0 : r < 0.78 ? 1 : 2;
    if (nn() < 0.5 + (b - c.cao / 2) * 0.09) buoc = -buoc; // kéo về giữa tầm
    b = kep(b + buoc, 0, c.cao);
    if (nn() < 0.1) { p += 1; continue; } // nghỉ ngắn trong câu
    let dai = chon(doDai, nn);
    if (p + dai > tong - 2) dai = tong - 2 - p;
    if (dai <= 0) break;
    not.push({ p, dai, b });
    p += dai;
  }
  let ket = 0;
  for (const k of BAC_ON_DINH) if (k <= c.cao && Math.abs(k - b) < Math.abs(ket - b)) ket = k;
  not.push({ p: tong - 2, dai: 2, b: ket });
  tt.bac = ket;
  const muc = kieu === 'tranh' ? 0.2 : kieu === 'sao' ? 0.15 : 0.18;
  for (const n of not) {
    const t = t0 + n.p * nhip;
    const f = tanBac(c, n.b);
    const dai = n.dai * nhip;
    const rai = kieu === 'tranh' && n.b > 0 && nn() < 0.18; // nốt hoa mỹ trước nốt chính
    bo.hangDoi.push({ t: rai ? t - 0.08 : t, ham: () => {
      const nh = taoNhom(g);
      if (kieu === 'tranh') {
        if (rai) gay(nh, dich, tanBac(c, n.b - 1), t - 0.08, 0.3, muc * 0.6);
        gay(nh, dich, f, t, Math.min(dai * 1.4, 2.2), muc);
      } else if (kieu === 'sao') sao(nh, dich, f, t, dai * 0.9, muc);
      else bau(nh, dich, f, t, dai * 1.2, muc);
      nh.xong();
    } });
  }
  for (let o = 0; o < soO; o++) {
    if (o > 0 && nn() < 0.35) continue;
    const t = t0 + o * 4 * nhip;
    const f = (c.goc / 2) * (o % 2 ? 1.5 : 1);
    bo.hangDoi.push({ t, ham: () => { const nh = taoNhom(g); gay(nh, dich, f, t, 2.4, 0.13); nh.xong(); } });
  }
  if (nn() < 0.7) {
    const giu = tong * nhip - 1.2;
    bo.hangDoi.push({ t: t0, ham: () => { const nh = taoNhom(g); nenTram(nh, dich, c.goc / 2, t0, giu, 0.05); nh.xong(); } });
  }
  tt.tTiep = t0 + tong * nhip + giua(c.nghi[0], c.nghi[1], nn);
}

// Bộ nhạc cho một map: nut (gain đầu ra, bắt đầu 0), lenLich(t1), dung(t). id `<map>:tram`: trời đổi, hạ một quãng bốn, ngũ cung
// oán, chậm và thưa hơn
function taoBoNhac(g, dich, id, t0) {
  const [m, tram] = id.split(':');
  const c0 = NHAC[m] || NHAC.macDinh;
  const c = tram ? { ...c0, goc: c0.goc * 0.75, thang: 'tram', bpm: Math.round(c0.bpm * 0.85), nghi: [c0.nghi[0] + 1.5, c0.nghi[1] + 2.5], vui: false } : c0;
  const nh = taoNhom(g);
  const nut = nh.am(0);
  nut.connect(dich);
  const tt = { c, nn: taoNgauNhien(hatGiong(id)), bac: 5, tTiep: t0 };
  const bo = {
    id, nut, muc: MUC_NHAC, hangDoi: [],
    lenLich(t1) { while (tt.tTiep < t1) sinhCau(g, nut, bo, tt); chayHangDoi(bo, t1); },
    dung(t) { nh.dung(t); },
  };
  return bo;
}

// ---------- Trạng thái sống ----------
let ctx = null, g = null, phanTich = null;
let daMoKhoa = false;
let map = 'ben-ong-ba';
let troi = null; // kiểu trời đổi đang có (datTroi) hoặc null
const caiDat = { nhac: 'vua', tiengDong: 'vua' };
let an = typeof document !== 'undefined' ? !!document.hidden : false;
const bo = { nhac: null, moiTruong: null, troi: null }; // bộ đang phát
const cacBo = []; // mọi bộ cần lên lịch
let hen = 0;
const lanCuoi = {};

function batLich() {
  if (hen || !ctx) return;
  chayLich();
}
function chayLich() {
  hen = 0;
  if (!ctx || ctx.state !== 'running' || !cacBo.length) return;
  const t1 = ctx.currentTime + NHIN_TRUOC;
  for (const b of cacBo) b.lenLich(t1);
  hen = setTimeout(chayLich, NHIP_LICH_MS);
}
function dungLich() {
  clearTimeout(hen);
  hen = 0;
}

// Thay bộ đang phát của một bus bằng bộ mới (hoà trộn MO_DAN giây); moi = null để tắt hẳn
function thayBo(loai, moi) {
  const t = ctx.currentTime;
  const cu = bo[loai];
  if (cu) {
    truot(cu.nut.gain, 0, t, MO_DAN);
    cu.dung(t + MO_DAN + 0.3);
    const i = cacBo.indexOf(cu);
    if (i >= 0) cacBo.splice(i, 1);
  }
  bo[loai] = moi;
  if (moi) {
    moi.nut.gain.setValueAtTime(0, t);
    moi.nut.gain.linearRampToValueAtTime(moi.muc, t + MO_DAN);
    cacBo.push(moi);
    batLich();
  }
}
// Bật (hoặc đổi map) bộ của một bus theo cài đặt hiện tại
function capNhatBo(loai) {
  if (!ctx || !daMoKhoa) return;
  const tat = caiDat[loai === 'nhac' ? 'nhac' : 'tiengDong'] === 'tat';
  if (tat) { if (bo[loai]) thayBo(loai, null); return; }
  const id = loai === 'nhac' ? (troi ? `${map}:tram` : map) : loai === 'troi' ? troi : map;
  if (!id) { if (bo[loai]) thayBo(loai, null); return; }
  if (bo[loai] && bo[loai].id === id) return;
  const t = ctx.currentTime;
  const dich = loai === 'nhac' ? g.busNhac : g.busMoiTruong;
  thayBo(loai, loai === 'nhac' ? taoBoNhac(g, dich, id, t + 1) : loai === 'troi' ? taoBoTroi(g, dich, id, t) : taoBoMoiTruong(g, dich, id, t));
}
function apDungCaiDat() {
  if (!ctx) return;
  const t = ctx.currentTime;
  truot(g.busNhac.gain, MUC_AM[caiDat.nhac], t, 0.3);
  truot(g.busMoiTruong.gain, MUC_AM[caiDat.tiengDong], t, 0.3);
  truot(g.busSfx.gain, MUC_AM[caiDat.tiengDong], t, 0.3);
  capNhatBo('nhac');
  capNhatBo('moiTruong');
  capNhatBo('troi');
}

// Mức RMS tức thời ở đầu ra master (0..1), để kiểm tra
function docMuc() {
  if (!phanTich) return 0;
  const d = new Float32Array(phanTich.fftSize);
  phanTich.getFloatTimeDomainData(d);
  let s = 0;
  for (let i = 0; i < d.length; i++) s += d[i] * d[i];
  return Math.sqrt(s / d.length);
}

const CU_CHI = ['pointerdown', 'keydown', 'touchend'];
function khiCuChi() { moKhoa(); }
function goCuChi() {
  if (typeof window === 'undefined') return;
  for (const s of CU_CHI) window.removeEventListener(s, khiCuChi, true);
}
function sauMoKhoa() {
  if (daMoKhoa || !ctx || ctx.state !== 'running') return;
  daMoKhoa = true;
  goCuChi();
  apDungCaiDat();
  batLich();
}

// ---------- API ----------
function moKhoa() {
  if (!AC) return;
  if (!ctx) {
    try {
      ctx = new AC({ latencyHint: 'interactive' });
    } catch (e) {
      ctx = null;
      return;
    }
    g = taoDoThi(ctx);
    phanTich = ctx.createAnalyser();
    phanTich.fftSize = 1024;
    g.nen.connect(phanTich);
  }
  if (ctx.state === 'running') sauMoKhoa();
  else if (ctx.state !== 'closed' && !an) ctx.resume().then(sauMoKhoa).catch(() => {});
}

function phat(ten, tuyChon = {}) {
  const ham = SFX[ten];
  if (!ham || !daMoKhoa || !ctx || ctx.state !== 'running' || caiDat.tiengDong === 'tat') return;
  const gioiHan = GIOI_HAN_MS[ten];
  if (gioiHan) {
    const bayGio = performance.now();
    if (bayGio - (lanCuoi[ten] || 0) < gioiHan) return;
    lanCuoi[ten] = bayGio;
  }
  const nh = taoNhom(g);
  try {
    ham(nh, g.busSfx, ctx.currentTime + 0.005, tuyChon || {});
    nh.xong();
  } catch (e) {
    console.warn('amThanh.phat', ten, e);
  }
}

function datMap(id) {
  map = id || 'macDinh';
  capNhatBo('nhac');
  capNhatBo('moiTruong');
}
// Trời đổi (troi-doi.js): kiểu đang có ('sam', 'mua', 'xoay', 'suong', 'giong') hoặc null; nhạc chuyển giọng trầm, thêm lớp tiếng trời
function datTroi(kieu) {
  troi = kieu || null;
  capNhatBo('nhac');
  capNhatBo('troi');
}

function datCaiDat(cd = {}) {
  if (cd.nhac in MUC_AM) caiDat.nhac = cd.nhac;
  if (cd.tiengDong in MUC_AM) caiDat.tiengDong = cd.tiengDong;
  apDungCaiDat();
}

function trangThai() {
  return { ctx: ctx ? ctx.state : 'none', moKhoa: daMoKhoa, map, troi, nhac: caiDat.nhac, tiengDong: caiDat.tiengDong, an, muc: docMuc() };
}

// Dựng một tiếng (hoặc 'nhac' / 'moiTruong:<map>' / 'troi:<kiểu>') vào OfflineAudioContext, trả { giay, dinh, rms }
async function doThu(ten, tuyChon = {}) {
  if (!OAC) throw new Error('Không có OfflineAudioContext');
  const sr = 44100;
  const mt = ten.startsWith('moiTruong:') ? ten.slice('moiTruong:'.length) : null;
  const tr = ten.startsWith('troi:') ? ten.slice('troi:'.length) : null;
  const dai = ten === 'nhac' || mt || tr ? 8 : 5;
  const octx = new OAC(2, Math.ceil(dai * sr), sr);
  const go = taoDoThi(octx);
  let giay = dai;
  if (ten === 'nhac') {
    const b = taoBoNhac(go, go.busNhac, tuyChon.map || map, 0.2);
    b.nut.gain.value = b.muc;
    b.lenLich(dai);
  } else if (mt || tr) {
    const b = mt ? taoBoMoiTruong(go, go.busMoiTruong, mt, 0) : taoBoTroi(go, go.busMoiTruong, tr, 0);
    b.nut.gain.value = 1;
    b.lenLich(dai);
  } else {
    const ham = SFX[ten];
    if (!ham) throw new Error('Không có tiếng: ' + ten);
    const nh = taoNhom(go);
    giay = Math.min(ham(nh, go.busSfx, 0.02, tuyChon) + 0.1, dai);
    nh.xong();
  }
  const buf = await octx.startRendering();
  const n = Math.min(buf.length, Math.ceil(giay * sr));
  let dinh = 0, tong = 0;
  for (let k = 0; k < buf.numberOfChannels; k++) {
    const d = buf.getChannelData(k);
    for (let i = 0; i < n; i++) { const x = Math.abs(d[i]); if (x > dinh) dinh = x; tong += x * x; }
  }
  const rms = Math.sqrt(tong / (n * buf.numberOfChannels));
  return { giay: Math.round(giay * 1000) / 1000, dinh: Math.round(dinh * 1000) / 1000, rms: Math.round(rms * 10000) / 10000 };
}

export const amThanh = { phat, datMap, datTroi, datCaiDat, moKhoa, trangThai, doThu };

// ---------- Gắn vào trình duyệt ----------
if (typeof window !== 'undefined') {
  for (const s of CU_CHI) window.addEventListener(s, khiCuChi, true);
}
if (typeof document !== 'undefined') {
  document.addEventListener('visibilitychange', () => {
    an = !!document.hidden;
    if (!ctx) return;
    if (an) {
      dungLich();
      ctx.suspend().catch(() => {});
    } else if (daMoKhoa && ctx.state !== 'closed') {
      ctx.resume().then(batLich).catch(() => {});
    }
  });
}
