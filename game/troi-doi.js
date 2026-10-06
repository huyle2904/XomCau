// Trời đổi (tai-lieu/thiet-ke/khe-nut.md mục 4, game/README.md mục Trời đổi): sầm, mưa rào, nước xoáy, sương, giông theo giờ chung
// (su-kien.js bayGio) như con-nuoc.js: mọi máy tính ra cùng lịch, không gửi gì qua mạng. Số liệu `troiDoi` của choi-chung/du-lieu.json.
// - Lịch: ngày chia ô `oPhut`; mỗi (map, ô) băm ra một lần: trong `khungGio` (giờ VN) xác suất `tiLeTrongKhung`, ngoài `tiLeNgoaiKhung`;
//   kiểu theo trọng số `kieu[].tiLe` (`theoMap` ghi đè); dài `keoDaiGiay`; cả [báo trước, kết thúc + sáng lại] nằm gọn trong ô và không
//   chồng sự kiện lớn (`suKienLon`, su-kien.js), không có chỗ thì bỏ ô.
// - Lên cá (choi.js chonCa, trước suKien.locLoai): loài `troiDoi: "chi"` chỉ ra lúc trời đổi (hợp `troiDoi.kieu` nếu có), Thần Thoại chỉ ra khi
//   kiểu cho (`thanThoai`: "trongXoay" phao trong vòng xoáy, "moiCho"); heSo = `troiDoi.gap` x `bac[bậc]` (trong vòng: `trongXoay`), Thần Thoại
//   trong vòng xoáy lúc nước lớn nhân `xoay.nuocLonGap`. Loài ra nhờ trời đổi gắn `troiRa` để su-kien.js không bỏ loài `suKien.chi`.
// - Hình (pixel, lưới ô, alpha cứng): lớp sầm `mauSam` (canh.themVePhu, cả lớp mịn qua canh.datPhuMin), mưa hạt 1x3 ô, gợn mưa và vòng
//   xoáy + ánh ngọc trên nước (canh.themVeNuoc), sương dải ngang, chớp 2 nhịp. 20 giây đầu dày dần, hết thì sáng lại `sangLaiGiay`.
// ?troiDoi=<kiểu>[:giây] (thử): kiểu đó lặp mỗi giây + 45 giây (báo trước 15 giây), mọi map, mọi tab cùng tham số cùng lịch.
const mmss = (ms) => {
  const s = Math.max(0, Math.ceil(ms / 1000));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
};
const soMau = (s) => parseInt(s.slice(1), 16);
const ELIP = 0.55; // vòng xoáy nhìn chéo 3/4: trục dọc bằng 0,55 trục ngang

// FNV-1a của chuỗi làm hạt mulberry32: cùng (map, mốc) thì mọi máy ra cùng dãy
function rngBam(chuoi) {
  let h = 2166136261;
  for (let i = 0; i < chuoi.length; i++) h = Math.imul(h ^ chuoi.charCodeAt(i), 16777619);
  let a = h >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

let API = null; // taoTroiDoi gắn; các hàm export đọc qua đây
// Nước xoáy ép từ trang quản trị (qua-tang.js, bảng cau_hinh khoá nuoc_xoay): { map, batDau, ketThuc } giờ chung, hoặc null
let xoayQt = null;
export const datXoayQt = (v) => { xoayQt = v; };
// null | { kieu, batDau, ketThuc, baoTruoc, xoay: { x, y, r } | null, map, id, dang }: lượt trời đổi của map lúc t (từ báo trước tới hết sáng lại)
export const troiDoiMap = (mapId, t) => API?.troiDoiMap(mapId, t) ?? null;
export function laTrongXoay(x, y, td) {
  const v = td?.xoay;
  return !!v && (x - v.x) ** 2 + ((y - v.y) / ELIP) ** 2 <= v.r ** 2;
}
// Xem trước hiệu ứng (màn mở đầu): chỉ hình và tiếng, không đổi tỉ lệ cá. tuyChon.xoay {x, y}: tâm vòng xoáy (mặc định nước gần giữa khung nhìn).
export const xemTruocTroiDoi = (kieu, giay, tuyChon) => API?.xemTruoc(kieu, giay, tuyChon) ?? false;

// Lọc loài theo trời đổi (hàm thuần; choi.js gọi thẳng khi chưa dựng taoTroiDoi, mạng chưa về). kieu, K: kiểu đang có (null = trời
// thường); trongXoay: phao trong vòng xoáy; gapNuocLon: nhân thêm cho Thần Thoại trong vòng lúc nước lớn. `troiDoi` của loài: "chi",
// { gap, kieu, chi }; `kieu` cạnh `troiDoi` cũng nhận. Loài ra nhờ trời đổi gắn `troiRa` (su-kien.js không bỏ loài suKien.chi).
const coTroi = (l) => l.troiDoi || l.nhom === 'khe-nut' || l.hiem === 'huyen-thoai' || l.hiem === 'than-thoai';
export function locLoaiTroi(ds, { kieu = null, K = null, trongXoay = false, gapNuocLon = 1 } = {}) {
  const ra = [];
  for (const l of ds) {
    if (!coTroi(l)) {
      ra.push(l);
      continue;
    }
    const tr = l.troiDoi;
    const chi = tr === 'chi' || !!tr?.chi;
    const dsKieu = tr?.kieu ?? l.kieu;
    const hop = K && (!dsKieu || dsKieu.includes(kieu))
      && (l.hiem !== 'than-thoai' || K.thanThoai === 'moiCho' || (K.thanThoai === 'trongXoay' && trongXoay));
    if (!hop) {
      // ngoài trời đổi (hoặc sai kiểu): loài "chi" và Thần Thoại không ra; loài có suKien.chi để su-kien.js quyết theo giờ sự kiện
      if ((chi || l.hiem === 'than-thoai') && !l.suKien?.chi) continue;
      ra.push(l);
      continue;
    }
    let k = (tr?.gap ?? 1) * ((trongXoay ? K.trongXoay?.[l.hiem] : null) ?? K.bac?.[l.hiem] ?? 1);
    if (l.hiem === 'than-thoai') k *= gapNuocLon;
    ra.push({ ...l, heSo: (l.heSo ?? 1) * k, troiRa: true });
  }
  return ra;
}

// Lượt trời đổi của ô thứ k (mỗi ô `oPhut` phút) của map, hàm thuần: cùng (map, ô) thì mọi máy ra cùng lượt. trangThaiSk(sk, t):
// lượt sự kiện lớn của sk ở t ({ batDau, ketThuc }, như su-kien.js trangThai); null thì không tránh sự kiện lớn. Máy chủ dùng lịch
// này qua choi-chung/cong-cu/dong_bo_kinh_te.py (bảng kt_troi_doi), không viết lại bằng SQL.
export function luotTroiDoi(D, mapId, k, trangThaiSk = null) {
  const TD = D.troiDoi;
  const O = TD.oPhut * 60000, BAO = TD.baoTruocGiay * 1000, SANG = TD.sangLaiGiay * 1000;
  if (!TD.map.includes(mapId)) return null;
  const chonKieu = (r) => {
    const ts = Object.entries(TD.kieu).map(([id, kk]) => [id, TD.theoMap?.[mapId]?.[id] ?? kk.tiLe ?? 0])
      .filter(([id, w]) => w > 0 && (!TD.kieu[id].xoay || TD.xoay.nuoc[mapId]));
    let x = r() * ts.reduce((s, [, w]) => s + w, 0);
    for (const [id, w] of ts) if ((x -= w) < 0) return id;
    return ts.at(-1)?.[0] ?? null;
  };
  // các lượt sự kiện lớn của map giao [a, b): [[đầu, cuối], ...]
  const luotLon = (a, b) => {
    const ra = [];
    for (const sk of D.suKien || []) {
      if (sk.map !== mapId || !TD.suKienLon.includes(sk.id) || !trangThaiSk) continue;
      for (let t = a, i = 0; i < 50; i++) {
        const tt = trangThaiSk(sk, t);
        if (!tt || tt.batDau >= b) break;
        ra.push([tt.batDau, tt.ketThuc]);
        t = tt.ketThuc;
      }
    }
    return ra;
  };
  const s = k * O;
  const r = rngBam(`${mapId}:${k}`);
  const gio = Math.floor((s / 3600000 + TD.muiGio) % 24);
  const trong = TD.khungGio.some(([a, b]) => gio >= a && gio < b);
  const kieu = r() < (trong ? TD.tiLeTrongKhung : TD.tiLeNgoaiKhung) ? chonKieu(r) : null;
  if (!kieu) return null;
  const [d0, d1] = TD.keoDaiGiay;
  const dai = Math.round(d0 + r() * (d1 - d0)) * 1000;
  const tu = s + BAO, den = s + O - dai - SANG;
  const lon = luotLon(s, s + O);
  const trung = (c) => lon.some(([a, b]) => c - BAO < b && c + dai + SANG > a);
  const ung = [tu + Math.floor((r() * (den - tu)) / 1000) * 1000, ...lon.flatMap(([a, b]) => [b + BAO, a - dai - SANG])];
  const batDau = ung.find((c) => c >= tu && c <= den && !trung(c));
  return batDau == null ? null : { kieu, baoTruoc: batDau - BAO, batDau, ketThuc: batDau + dai };
}

export function taoTroiDoi({ D, G, canh, query, bayGio, daVao, suKien, conNuoc, amThanh, khopPixel, duongIcon }) {
  const TD = D.troiDoi;
  const O = TD.oPhut * 60000;
  const BAO = TD.baoTruocGiay * 1000;
  const SANG = TD.sangLaiGiay * 1000;
  const CHUYEN = TD.chuyenGiay * 1000;
  const ep = /^([a-z]+)(?::(\d+))?$/.exec(query.get('troiDoi') || '');
  const epKieu = ep && TD.kieu[ep[1]] ? ep[1] : null;
  const epDai = epKieu ? (Number(ep[2]) || 240) * 1000 : 0;

  // ---------- lịch ----------
  const cache = new Map(); // `${map}:${ô}` -> lượt | null
  function luotO(mapId, k) {
    const khoa = `${mapId}:${k}`;
    if (cache.has(khoa)) return cache.get(khoa);
    if (cache.size > 200) cache.clear();
    let td = null;
    if (epKieu) {
      const dau = k * (epDai + 45000);
      td = { kieu: epKieu, baoTruoc: dau, batDau: dau + 15000, ketThuc: dau + 15000 + epDai };
    } else td = luotTroiDoi(D, mapId, k, suKien ? (sk, t) => suKien.trangThai(sk.id, t) : null);
    if (td) Object.assign(td, { map: mapId, id: `${mapId}:${td.batDau}`, xoay: null });
    cache.set(khoa, td);
    return td;
  }
  let tdQt = null;
  function troiDoiMap(mapId, t = bayGio()) {
    const q = xoayQt;
    if (q && q.map === mapId && t < q.ketThuc + SANG && t >= q.batDau - BAO) {
      const id = `${mapId}:qt:${q.batDau}:${q.ketThuc}`;
      if (tdQt?.id !== id) tdQt = { kieu: Object.keys(TD.kieu).find((k) => TD.kieu[k].xoay), map: mapId, id, baoTruoc: q.batDau - BAO, batDau: q.batDau, ketThuc: q.ketThuc, xoay: null };
      if (!tdQt.xoay) tdQt.xoay = viTriXoay(mapId, id);
      return { ...tdQt, dang: t >= q.batDau && t < q.ketThuc };
    }
    const k = Math.floor(t / (epKieu ? epDai + 45000 : O));
    const td = luotO(mapId, k);
    if (!td || t < td.baoTruoc || t >= td.ketThuc + SANG) return null;
    if (TD.kieu[td.kieu].xoay && !td.xoay) td.xoay = viTriXoay(mapId, td.id);
    return { ...td, dang: t >= td.batDau && t < td.ketThuc };
  }

  // ---------- chỗ vòng xoáy: nước câu được của loại cho phép, tâm và 4 điểm quanh là nước, bờ đi được trong tầm quăng ----------
  const xoayDaTinh = new Map();
  function viTriXoay(mapId, khoa) {
    const M = canh.T.M;
    if (!M?.o || M.id !== mapId) return null; // chỉ tính khi map đang dựng (lưới nước); mọi máy cùng map cùng kết quả
    if (xoayDaTinh.has(khoa)) return xoayDaTinh.get(khoa);
    const r = TD.xoay.r;
    const loai = TD.xoay.nuoc[mapId];
    const rng = rngBam(`xoay:${khoa}`);
    const nuoc = (x, y) => M.nuocO.cau(x, y) && (!loai || loai.includes(M.nuocO.loai(x, y)));
    const bo = (x, y) => {
      for (let a = 0; a < 16; a++) {
        const c = Math.cos((a * Math.PI) / 8), s = Math.sin((a * Math.PI) / 8);
        for (let d = r * 0.6; d <= 88; d += 4) if (canh.chanDiDuoc(x + c * d, y + s * d)) return true;
      }
      return false;
    };
    let v = null;
    for (let i = 0; i < 1500 && !v; i++) {
      const x = Math.floor(rng() * M.rong), y = Math.floor(rng() * M.cao);
      const h = r * 0.5;
      if (nuoc(x, y) && nuoc(x - h, y) && nuoc(x + h, y) && nuoc(x, y - h * ELIP) && nuoc(x, y + h * ELIP) && bo(x, y)) v = { x, y, r };
    }
    xoayDaTinh.set(khoa, v);
    return v;
  }

  // ---------- lên cá ----------
  const dangTroi = (mapId) => {
    const td = troiDoiMap(mapId);
    return td?.dang ? td : null;
  };
  function locLoai(mapId, nuocId, ds, phao) {
    const td = dangTroi(mapId);
    const K = td && TD.kieu[td.kieu];
    const trongXoay = !!(K && phao && laTrongXoay(phao.x, phao.y, td));
    const nuocLon = trongXoay && conNuoc?.coSong(mapId, nuocId) && conNuoc.trangThai().pha === 'lon';
    return locLoaiTroi(ds, { kieu: td?.kieu, K, trongXoay, gapNuocLon: nuocLon ? TD.xoay.nuocLonGap : 1 });
  }
  function heSoCho() {
    const M = canh.T.M;
    const td = M && dangTroi(M.id);
    const n = td && TD.kieu[td.kieu].nhanh;
    return n ? 1 / n : 1;
  }

  // ---------- xem trước (màn mở đầu) ----------
  let xem = null; // { kieu, batDau, ketThuc, xoay, chuyen, sang }
  function xemTruoc(kieu, giay = 4, tuyChon = {}) {
    const M = canh.T.M;
    if (!TD.kieu[kieu] || !M?.o) return false;
    const t = bayGio();
    let xoay = null;
    if (TD.kieu[kieu].xoay) {
      if (tuyChon.xoay) xoay = { x: Math.round(tuyChon.xoay.x), y: Math.round(tuyChon.xoay.y), r: TD.xoay.r };
      else {
        const g = M.nuocO.ganNhat(canh.T.camX, canh.T.camY);
        if (g) xoay = { x: Math.floor(g.x), y: Math.floor(g.y), r: TD.xoay.r };
      }
    }
    xem = { kieu, map: M.id, id: `xem:${t}`, baoTruoc: t, batDau: t, ketThuc: t + giay * 1000, xoay, chuyen: 800, sang: 800 };
    return true;
  }

  // lượt đang hiện trên cảnh (xem trước đè lượt thật) và độ mạnh 0..1
  function hien(t) {
    const M = canh.T.M;
    if (!M || canh.T.chuyen || M.def.nha) return null;
    if (xem && (xem.map !== M.id || t >= xem.ketThuc + xem.sang)) xem = null;
    const td = xem || troiDoiMap(M.id, t);
    if (!td || t < td.batDau) return null;
    const e = t < td.ketThuc ? Math.min(1, (t - td.batDau) / (td.chuyen ?? CHUYEN)) : Math.max(0, 1 - (t - td.ketThuc) / (td.sang ?? SANG));
    return e > 0 ? { td, K: TD.kieu[td.kieu], e } : null;
  }

  // ---------- chip, loa, sự kiện window ----------
  const chip = document.querySelector('#chip-troi-doi');
  chip?.addEventListener('click', () => {
    const M = canh.T.M;
    const td = M && troiDoiMap(M.id);
    if (!td) return;
    const K = TD.kieu[td.kieu];
    const t = bayGio();
    const con = td.dang ? `Còn <b>${mmss(td.ketThuc - t)}</b>.` : t < td.batDau ? `Bắt đầu sau <b>${mmss(td.batDau - t)}</b>.` : '';
    G.themTin('heThong', `<b>${K.ten}</b>: ${K.moTa}. ${con}`);
  });
  let phaCu = null; // `${map}:${id}:${pha}` đã phát
  function nhip() {
    const M = canh.T.M;
    const co = !!(M && !canh.T.chuyen && daVao());
    const t = bayGio();
    const td = co ? troiDoiMap(M.id, t) : null;
    const pha = !td ? null : t < td.batDau ? 'bao' : td.dang ? 'dang' : 'het';
    if (chip) {
      const thay = pha === 'bao' || pha === 'dang';
      chip.hidden = !thay;
      if (!thay && chip._chu) {
        chip._chu = '';
        chip.textContent = '';
      }
      if (thay) {
        const K = TD.kieu[td.kieu];
        chip.classList.toggle('bat', pha === 'dang');
        const chu = `<img class="px" src="${duongIcon}${K.icon}-24.png" data-icon="${K.icon}" data-co="24" alt=""><span class="ten">${K.ten}</span><span class="nhat"> · ${pha === 'dang' ? mmss(td.ketThuc - t) : `${mmss(td.batDau - t)} nữa`}</span>`;
        if (chip._chu !== chu) {
          const moi = !chip._chu || chip._chu.indexOf(K.icon) < 0;
          chip._chu = chu;
          chip.innerHTML = chu;
          if (moi) khopPixel?.(chip);
        }
        chip.dataset.chuThich = `${K.ten}: ${K.moTa}`;
      }
    }
    if (!co) return;
    const khoa = td ? `${M.id}:${td.id}:${pha}` : `${M.id}:-`;
    if (phaCu === khoa) return;
    const vuaDoi = phaCu !== null && phaCu.startsWith(`${M.id}:`); // cùng map, vừa đổi pha (không phải mới vào map)
    phaCu = khoa;
    window.dispatchEvent(new CustomEvent('troi-doi', { detail: td ? { ...td, pha } : null }));
    if (!td) return;
    const K = TD.kieu[td.kieu];
    if (pha === 'bao') G.docLoa(K.loa, { map: M.id });
    else if (pha === 'dang' && !vuaDoi) G.themTin('heThong', `Đang <b>${K.ten.toLowerCase()}</b>, còn ${mmss(td.ketThuc - t)}: ${K.moTa}.`);
    else if (pha === 'het' && vuaDoi) G.docLoa(TD.ketThuc, { map: M.id });
  }
  setInterval(nhip, 500);

  // ---------- hình ----------
  const MAU_SAM = soMau(TD.mauSam);
  const RGB_SAM = `${MAU_SAM >> 16},${(MAU_SAM >> 8) & 255},${MAU_SAM & 255}`;
  const MAU_HAT = soMau(TD.mua.mauHat);
  const MAU_SUONG = soMau(TD.suong.mau);
  const NGOC = TD.xoay.mauNgoc.map(soMau);
  const TRANG = 0xf6f2e8, XANH_NHAT = 0xb2e7f7;
  const hat = []; // { x, y (điểm chạm, ô), t, song }
  const gon = []; // gợn mưa { x, y, t }
  const dai = []; // dải sương { y (phần khung), cao, rong, toc, lech, hat }
  let mapVe = null;
  let chop = { tiep: 0, t: -1 };
  let amKieu = null;
  let taiHat = 1; // phần số hạt mưa được vẽ: máy không giữ nổi 50 khung/giây thì giảm dần (tối thiểu 0,35), mượt lại thì tăng dần
  const rng = Math.random;
  function datAm(kieu) {
    if (amKieu === kieu) return;
    amKieu = kieu;
    amThanh?.datTroi?.(kieu);
  }

  // ánh ngọc quanh vòng xoáy: tính một lần mỗi lượt cho mỗi ô nước trong hộp 1,5r khoảng cách tới tâm (theo elip) và sin, cos của
  // 3 lần, 5 lần góc; mỗi khung chỉ cộng nhân để ra mép lượn (sin(a + b) khai triển), tô dải đồng tâm 4 màu theo từng hàng
  let ngoc = null;
  function matNa(M, v, khoa) {
    if (ngoc?.khoa === khoa) return ngoc;
    const R = Math.ceil(v.r * 1.5), Ry = Math.ceil(R * ELIP);
    const w = 2 * R + 1, h = 2 * Ry + 1;
    const d0 = new Float32Array(w * h).fill(-1);
    const sc = new Float32Array(w * h * 4);
    for (let j = 0; j < h; j++) {
      for (let i = 0; i < w; i++) {
        if (!M.nuocO.trenNuoc(v.x - R + i, v.y - Ry + j)) continue;
        const dx = i - R, dy = (j - Ry) / ELIP, goc = Math.atan2(dy, dx), k = j * w + i;
        d0[k] = Math.hypot(dx, dy);
        sc.set([Math.sin(3 * goc), Math.cos(3 * goc), Math.sin(5 * goc), Math.cos(5 * goc)], k * 4);
      }
    }
    ngoc = { khoa, x0: v.x - R, y0: v.y - Ry, w, h, R, d0, sc, run: [[], [], [], []] };
    return ngoc;
  }
  function veXoay(g, M, v, khoa, e, t) {
    const m = matNa(M, v, khoa);
    const { d0, sc, run } = m;
    // dải: 0 sâu nhất ở tâm .. 3 nhạt ở mép; mép lượn theo góc, đổi chậm theo thời gian, làm tròn về ô
    const co0 = m.R * (0.35 + 0.65 * e);
    const r0 = 0.22 * co0, r1 = 0.45 * co0, r2 = 0.72 * co0, r3 = co0;
    const ca = Math.cos(t * 0.9), sa = Math.sin(t * 0.9), cb = Math.cos(t * 1.3), sb = Math.sin(t * 1.3);
    for (const r of run) r.length = 0;
    for (let j = 0; j < m.h; j++) {
      let mau = -1, dau = 0;
      for (let i = 0; i <= m.w; i++) {
        let c = -1;
        const k = j * m.w + i;
        if (i < m.w && d0[k] >= 0) {
          const q = k * 4;
          const d = d0[k] * (1 + 0.07 * (sc[q] * ca + sc[q + 1] * sa) + 0.05 * (sc[q + 2] * cb - sc[q + 3] * sb));
          c = d < r0 ? 0 : d < r1 ? 1 : d < r2 ? 2 : d < r3 ? 3 : -1;
        }
        if (c !== mau) {
          if (mau >= 0) run[mau].push(m.x0 + dau, m.y0 + j, i - dau);
          mau = c;
          dau = i;
        }
      }
    }
    // màu: tâm sâu #138A93 ra mép nhạt #86E3D8
    for (let b = 0; b < 4; b++) {
      const r = run[b];
      if (!r.length) continue;
      for (let i = 0; i < r.length; i += 3) g.rect(r[i], r[i + 1], r[i + 2], 1);
      g.fill({ color: NGOC[3 - b] });
    }
    // 3 nhánh xoắn bằng gạch trắng ngắn (mỗi 4 mẫu bỏ một làm khe), vòng trong xoắn nhiều hơn, cả xoáy quay quanh tâm
    const quay = -t * TD.xoay.vongQuay * Math.PI * 2;
    const co = 0.35 + 0.65 * e;
    for (let a = 0; a < 3; a++) {
      let i = 0;
      for (let u = 0.1; u <= 1.001; u += 0.025) {
        if (++i % 4 === 0) continue;
        const rr = v.r * u * co;
        const goc = quay + (a * Math.PI * 2) / 3 + (1 - u) * Math.PI * 2.2;
        const x = Math.round(v.x + rr * Math.cos(goc)), y = Math.round(v.y + rr * Math.sin(goc) * ELIP);
        const d = u < 0.35 ? 2 : 3;
        if (M.nuocO.trenNuoc(x, y)) g.rect(x - (d >> 1), y, d, 1);
      }
    }
    g.fill({ color: TRANG });
  }

  canh.themVeNuoc((g, dt) => {
    const t = bayGio();
    const h = hien(t);
    const M = canh.T.M;
    if (M !== mapVe) {
      mapVe = M;
      hat.length = 0;
      gon.length = 0;
      dai.length = 0;
    }
    if (!h) return;
    const k = canh.kh();
    // gợn mưa: chấm 1 ô rồi nở hai ô hai bên
    for (let i = gon.length - 1; i >= 0; i--) {
      const s = gon[i];
      s.t += dt;
      if (s.t >= TD.mua.gonGiay) {
        gon[i] = gon[gon.length - 1];
        gon.pop();
      }
    }
    for (const s of gon) if (s.t < TD.mua.gonGiay * 0.4) g.rect(s.x, s.y, 1, 1);
    g.fill({ color: TRANG });
    for (const s of gon) if (s.t >= TD.mua.gonGiay * 0.4) g.rect(s.x - 2, s.y, 1, 1).rect(s.x + 2, s.y, 1, 1);
    g.fill({ color: XANH_NHAT });
    const v = h.td.xoay;
    if (h.K.xoay && v && v.x + v.r * 1.6 > k.trai && v.x - v.r * 1.6 < k.phai && v.y + v.r > k.tren && v.y - v.r < k.duoi) {
      veXoay(g, M, v, h.td.id, h.e, t / 1000);
    }
  });

  canh.themVePhu((g, dt) => {
    const t = bayGio();
    const h = hien(t);
    datAm(h && h.td.ketThuc > t ? h.td.kieu : null);
    if (!h) {
      canh.datPhuMin(null);
      hat.length = 0;
      return;
    }
    const { K, e } = h;
    const k = canh.kh();
    const vw = k.phai - k.trai, vh = k.duoi - k.tren;
    const x0 = Math.floor(k.trai), y0 = Math.floor(k.tren);
    // lớp sầm: một hình chữ nhật màu đặc phủ khung nhìn
    const a = (K.sam || 0) * e;
    if (a > 0) g.rect(x0, y0, Math.ceil(vw) + 1, Math.ceil(vh) + 1).fill({ color: MAU_SAM, alpha: a });
    // sương: dải ngang trôi, mỗi hàng 2 ô một hình chữ nhật (không chồng nhau nên alpha đều)
    if (K.suong) {
      while (dai.length < K.suong) {
        const i = dai.length;
        dai.push({ y: (i + 0.5) / K.suong + (rng() - 0.5) * 0.06, cao: 2 * (18 + Math.floor(rng() * 12)), rong: 0.5 + rng() * 0.35, toc: TD.suong.tocDo[0] + rng() * (TD.suong.tocDo[1] - TD.suong.tocDo[0]), lech: rng() * 1000, hat: rng() * 100 });
      }
      for (const d of dai) {
        const w = Math.round(d.rong * vw);
        const chu = vw + w;
        const xd = x0 - w + Math.round((((t / 1000) * d.toc + d.lech) % chu + chu) % chu);
        const yd = y0 + Math.round(d.y * vh) - (d.cao >> 1);
        for (let j = 0; j < d.cao; j += 2) {
          const u = j / d.cao;
          const vao = Math.round((1 - Math.sin(Math.PI * (u + 0.04))) * w * 0.32 + 10 * Math.sin(d.hat + j * 0.45)) & ~3;
          const ra = Math.round((1 - Math.sin(Math.PI * (u + 0.04))) * w * 0.26 + 10 * Math.cos(d.hat + j * 0.35)) & ~3;
          if (w - vao - ra > 4) g.rect(xd + vao, yd + j, w - vao - ra, 2);
        }
        g.fill({ color: MAU_SUONG, alpha: TD.suong.alpha * e });
      }
    } else dai.length = 0;
    // mưa: hạt 1x3 ô rơi chéo; điểm chạm rải đều khung (kéo dài xuống một đoạn rơi để mép trên cũng dày), chạm nước thì gợn
    if (K.hat) {
      const toc = TD.mua.tocDo, lech = TD.mua.lech;
      const fps = canh.T.fpsMuot || 60;
      taiHat = fps < 50 ? Math.max(0.35, taiHat - dt * 0.5) : fps > 56 ? Math.min(1, taiHat + dt * 0.2) : taiHat;
      const can = Math.round(Math.min(K.toiDaHat, (K.hat * vw * vh) / 10000) * e * taiHat);
      while (hat.length < can) {
        const song = 0.25 + rng() * 0.35;
        hat.push({ x: k.trai + rng() * (vw + toc * lech * song), y: k.tren + rng() * (vh + toc * song), t: rng() * song, song });
      }
      if (hat.length > can) hat.length = can;
      for (const p of hat) {
        p.t += dt;
        if (p.t >= p.song) {
          const gx = Math.floor(p.x), gy = Math.floor(p.y);
          if (gy < k.duoi && gx >= k.trai && gx < k.phai && gon.length < 160 && canh.trenNuoc(gx, gy)) gon.push({ x: gx, y: gy, t: 0 });
          p.song = 0.25 + rng() * 0.35;
          p.x = k.trai + rng() * (vw + toc * lech * p.song);
          p.y = k.tren + rng() * (vh + toc * p.song);
          p.t = 0;
        }
        const con = p.song - p.t;
        const x = Math.floor(p.x - toc * lech * con), y = Math.floor(p.y - toc * con);
        if (x >= x0 - 1 && x <= k.phai && y >= y0 - 3 && y <= k.duoi) g.rect(x, y - 2, 1, 3);
      }
      g.fill({ color: MAU_HAT });
    } else hat.length = 0;
    // chớp: hai nhịp trắng alpha cứng (bật 0,06 giây, tắt 0,06, bật 0,06), sấm xa sau 1-3 giây
    let trang = false;
    if (K.chop && e >= 1) {
      const s = performance.now() / 1000;
      if (!chop.tiep) chop.tiep = s + 4 + rng() * 6;
      if (s >= chop.tiep) {
        chop = { tiep: s + K.chop[0] + rng() * (K.chop[1] - K.chop[0]), t: s };
        amThanh?.phat('samXa', { tre: 1 + rng() * 2 });
      }
      const u = s - chop.t;
      trang = u >= 0 && (u < 0.06 || (u >= 0.12 && u < 0.18));
      if (trang) g.rect(x0, y0, Math.ceil(vw) + 1, Math.ceil(vh) + 1).fill({ color: 0xffffff, alpha: 0.6 });
    } else chop.tiep = 0;
    canh.datPhuMin(trang ? 'rgba(255,255,255,0.6)' : a > 0 ? `rgba(${RGB_SAM},${a.toFixed(3)})` : null);
  });

  API = { troiDoiMap, xemTruoc };
  return {
    troiDoiMap, locLoai, heSoCho, xemTruoc, laTrongXoay,
    // kiểm tra tự động: lượt của map đang đứng, số hạt, gợn đang vẽ
    trangThai: () => (canh.T.M ? troiDoiMap(canh.T.M.id) : null),
    thongKe: () => ({ hat: hat.length, gon: gon.length, dai: dai.length, hien: hien(bayGio())?.td.kieu ?? null }),
    // lịch các lượt của map từ t trong `gio` giờ tới (thử lịch, đếm tỉ lệ)
    lich: (mapId, t = bayGio(), gio = 24) => {
      const ra = [];
      const ck = epKieu ? epDai + 45000 : O;
      for (let k = Math.floor(t / ck); k * ck < t + gio * 3600000; k++) {
        const td = luotO(mapId, k);
        if (td) ra.push({ kieu: td.kieu, batDau: td.batDau, ketThuc: td.ketThuc });
      }
      return ra;
    },
  };
}
