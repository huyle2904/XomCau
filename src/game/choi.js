// GAME XÓM CÂU (bản MVP): ghép cảnh 3 map (canh.js), vòng câu (cau-ca.js) và bộ GUI pixel (gui-xem-truoc-man.js)
// thành một trang chơi duy nhất (choi.html). Lưu tiến trình vào localStorage; ?dev=1 hiện công cụ gỡ lỗi.
// API kiểm tra tự động: window.xomCau.
import { Assets, Texture } from '../vendor/pixi-8.21.0.min.js';
import * as G from './gui-man.js';
import { TI_LE, khopChu, pixelHoa } from '../man-hinh/chu-pixel.js';
import { taoCanh } from './canh.js';
import { taoCauCa } from './cau-ca.js';
import { huongTheo, taoNgauNhien } from './hinh-hoc.js';

const query = new URLSearchParams(location.search);
const DEV = query.get('dev') === '1';
// ?nguoi=N: số người câu giả trên Bến Ông Ba (map lưới ô) để thử độ thoáng; không có thì vài người đứng câu như bản cũ
const NGUOI = Math.max(0, Math.min(80, Math.floor(Number(query.get('nguoi')) || 0)));
const KHOA_LUU = 'xom-cau:choi:v1';
const ASSET = new URL('../../03-asset-xu-ly/', import.meta.url).href;
const BAN_MOI = new URL('../../ban-moi/', import.meta.url).href; // map v2 (Bến Ông Ba) đọc thẳng từ đây, không sửa
const ICON = `${ASSET}gui/icon/`;
const $ = (s) => document.querySelector(s);
const chon1 = (ds) => ds[Math.floor(Math.random() * ds.length)];

// ---------- ghi lỗi (để kiểm tra: xomCau.logLoi) ----------
const logLoi = [];
const ghiLoi = (m) => {
  logLoi.push(String(m));
  console.error('[xomCau]', m);
};
window.addEventListener('error', (e) => {
  if (e.target && e.target !== window && e.target.tagName) ghiLoi(`tải lỗi: ${e.target.src || e.target.href}`);
  else ghiLoi(`${e.message} (${e.filename}:${e.lineno})`);
}, true);
window.addEventListener('unhandledrejection', (e) => ghiLoi(`promise: ${e.reason?.stack || e.reason}`));
const xomCau = { logLoi, san: null };
window.xomCau = xomCau;

// ---------- góc nhìn ----------
// Cấp góc nhìn (lưu số 0-3): map lưới ô thì s - 1, s, s + 1, s + 2 với s nguyên px thiết bị mỗi ô (canh.js, ban-moi/README
// mục 1); map cũ thì 100, 120, 150, 200 % của góc nhìn chuẩn. Điện thoại mặc định gần hơn (ke-hoach-3-map 4.6).
const GOC_NHIN = [[0, 'Xa'], [1, 'Vừa'], [2, 'Gần'], [3, 'Sát']];
const laDienThoai = Math.min(window.innerWidth, window.innerHeight) < 520;
const GOC_MAC_DINH = laDienThoai ? 2 : 1;

// ---------- trạng thái lưu ----------
const S = G.S;
let luu = null;
try {
  luu = JSON.parse(localStorage.getItem(KHOA_LUU) || 'null');
} catch {
  luu = null;
}
G.datNguoiMoi(GOC_MAC_DINH);
if (luu) G.napS(luu);
if (!GOC_NHIN.some(([v]) => v === S.caiDat.gocNhin)) S.caiDat.gocNhin = GOC_MAC_DINH;

// ---------- GUI: zoom nguyên lần theo px thiết bị ----------
// k = n / (2 * DPR): mỗi pixel nghệ thuật của GUI (2 px thiết kế) là n px thiết bị (n nguyên).
// n chọn để GUI cỡ vừa với khung: khung thiết kế khoảng 1600x860 thì n = 2 * DPR (k = 1).
const gui = $('#gui');
let k = 1;
function khopPixel(goc) {
  const dpr = window.devicePixelRatio || 1;
  const ds = goc.matches?.('[data-k]') ? [goc] : [];
  for (const el of [...ds, ...goc.querySelectorAll('img[data-k], canvas[data-k]')]) {
    const dat = () => {
      const n = Math.max(1, Math.round(Number(el.dataset.k) * k * dpr));
      const s = n / (k * dpr);
      const w = el.naturalWidth ?? el.width;
      const h = el.naturalHeight ?? el.height;
      el.style.width = `${w * s}px`;
      el.style.height = `${h * s}px`;
    };
    if (el.tagName === 'CANVAS' || (el.complete && el.naturalWidth)) dat();
    else el.addEventListener('load', dat, { once: true });
  }
}
function coGian() {
  const w = window.innerWidth;
  const h = window.innerHeight;
  const dpr = window.devicePixelRatio || 1;
  const s = Math.max(0.6, Math.min(w / 1600, h / 860));
  const n = Math.max(1, Math.round(2 * dpr * s));
  k = n / (2 * dpr);
  gui.style.zoom = k;
  gui.style.width = `${w / k}px`;
  gui.style.height = `${h / k}px`;
  // khung thiết kế thấp hoặc hẹp: HUD gọn một hàng, hộp thoại cuộn bên trong
  gui.classList.toggle('gon', h / k < 800 || w / k < 1300);
  TI_LE.k = k;
  khopPixel(gui);
  khopChu(gui);
}
coGian();
window.addEventListener('resize', coGian);
const theoDpr = () => matchMedia(`(resolution: ${window.devicePixelRatio || 1}dppx)`).addEventListener('change', () => { coGian(); theoDpr(); }, { once: true });
theoDpr();

// ---------- người câu giả ----------
const TEN_NGUOI = [
  ['Bé_Na', 'Mưa Là Cá Lên'], ['Sáu_SàiGòn', ''], ['Na_CàMau', 'Thánh Câu Rác'], ['Tí_Lớp5', ''], ['Út_Mít', 'Tay Câu Ao Làng'],
  ['Hải_CầnThủ', 'Khắc Tinh Cá Trê'], ['LongXuyên_Fisher', ''], ['Bống_BếnTre', 'Người Gọi Bống'], ['Tư_Lúa', ''], ['Hai_Mập', 'Dân Ba Bến'],
];
const BO_DO_NGUOI = [
  { toc: 'toc-duoi-ngua', ao: 'ao-ba-lo-soc', quan: 'quan-dui-do', dep: 'dep-lao-do', non: 'non-la' },
  { toc: 'toc-ngan', ao: 'ao-ba-lo-xanh', quan: 'quan-dui-kaki', dep: 'dep-lao-do', non: 'mu-tai-beo' },
  { toc: 'toc-duoi-ngua', ao: 'ao-ba-lo-trang', quan: 'quan-dui-xanh', dep: 'dep-lao-xanh', non: 'khan-dong-do' },
  { toc: 'toc-ngan', ao: 'ao-ba-lo-soc', quan: 'quan-dui-xanh', dep: 'dep-lao-xanh', non: null },
  { toc: 'toc-ngan', ao: 'ao-dai-do', quan: 'quan-dui-kaki', dep: 'dep-lao-do', non: 'non-la' },
  { toc: 'toc-duoi-ngua', ao: 'ao-ba-lo-xanh', quan: 'quan-dui-do', dep: 'dep-lao-xanh', non: null },
];
const LOI_CHAT = ['ai chỉ chỗ câu cá chép với', 'hôm nay cá ăn quá trời', 'trúng con trê trâu rồi!!', 'Bà Năm ơi mua cá hông', 'kèo giải 20h nha ae', 'mồi tép xài ngon ghê', 'câu nãy giờ toàn rác :(', 'ai qua Bờ Sông câu cá hô chưa'];
const NPC_CHO = { 'ba-nam': 'Chợ cá', 'ong-ba': 'Thu mua cá' };

// Chọn chỗ câu cho người câu giả: rải đều, tránh chỗ xuất hiện, cổng và NPC.
function chonNguoiGia(M, def) {
  const rng = taoNgauNhien((Math.random() * 2 ** 32) >>> 0);
  const tranh = [def.spawn, ...(def.cong || []).map((c) => c.spawn), ...(def.npc || [])].filter(Boolean);
  const ung = M.choCau.filter((c) => c.mau.length && tranh.every((p) => Math.hypot(p.x - c.tam.x, p.y - c.tam.y) > 260));
  const soNguoi = Math.min(5, Math.max(2, Math.floor(ung.length / 7)));
  const chon = [];
  for (let thu = 0; thu < 200 && chon.length < soNguoi && ung.length; thu++) {
    const c = ung[Math.floor(rng() * ung.length)];
    if (chon.some((x) => Math.hypot(x.tam.x - c.tam.x, x.tam.y - c.tam.y) < 360)) continue;
    chon.push(c);
  }
  const ten = [...TEN_NGUOI].sort(() => rng() - 0.5);
  const laNuoc = canh.laNuocCua(M);
  const ra = [];
  chon.forEach((c, i) => {
    const d = cauCa.datNguoiGia(c, laNuoc, rng);
    if (d) ra.push({ id: `nguoi-${i}`, ten: ten[i][0], danhHieu: ten[i][1], tp: BO_DO_NGUOI[i % BO_DO_NGUOI.length], ...d, gia: true });
  });
  return ra;
}

// ---------- người câu giả trên map lưới ô ----------
// Không tham số: NGUOI_MAC_DINH người đứng câu (như bản cũ). ?nguoi=N: khoảng một nửa đứng câu rải dọc bờ, cách nhau khoảng
// 46 ô (tối thiểu hạ dần nếu bờ không đủ chỗ), số còn lại đi lại giữa các điểm đến (sân, lối, quán). Mỗi người một rig,
// tóc, bộ đồ và tên riêng.
const NGUOI_MAC_DINH = 4;
const KHOANG_CACH_CAU = 46;
const DO_NGUOI = {
  toc: ['toc-ngan', 'toc-duoi-ngua'],
  ao: ['ao-ba-lo-trang', 'ao-ba-lo-xanh', 'ao-ba-lo-soc', 'ao-dai-do', 'ao-ba-ba-nau'],
  quan: ['quan-dui-xanh', 'quan-dui-do', 'quan-dui-kaki', 'quan-dai-den'],
  dep: ['dep-lao-xanh', 'dep-lao-do'],
  non: [null, 'non-la', 'mu-tai-beo', 'khan-dong-do'],
};
const HO_NGUOI = ['Bé', 'Sáu', 'Tư', 'Út', 'Hai', 'Bảy', 'Năm', 'Tám', 'Chín', 'Mười', 'Ba', 'Cu'];
const TEN_RIENG = ['Na', 'Mít', 'Bống', 'Tèo', 'Lúa', 'Mận', 'Ổi', 'Su', 'Heo', 'Ngố', 'Nhím', 'Vịt', 'Gấu', 'Cà', 'Bin', 'Sen', 'Tép', 'Đậu', 'Mơ', 'Khoai'];
const QUE_NGUOI = ['SàiGòn', 'CàMau', 'CầnThơ', 'BếnTre', 'LongXuyên', 'TràVinh', 'SaĐéc', 'CaoLãnh', 'MỹTho', 'VĩnhLong', 'Lớp5', 'Fisher'];
const DANH_HIEU = ['', '', '', 'Tay Câu Ao Làng', 'Khắc Tinh Cá Trê', 'Người Gọi Bống', 'Thánh Câu Rác', 'Dân Ba Bến', 'Mưa Là Cá Lên'];
// các vật là nơi người đi lại hay tới (đứng trước vật): quán, giếng, nhà, ghế, bảng, giàn lưới, chuồng
const DIEM_DEN = new Set(['quan-nuoc', 'gieng', 'nha-la', 'ghe-dau', 'ghe-dau-2', 'bang-go', 'bang-go-doi', 'choi-luoi', 'gian-luoi', 'chuong-ga', 'cay-gao', 'chieu-co']);

// n hồ sơ không trùng tên, không trùng bộ (tóc, áo, quần, dép, nón)
function taoHoSoNguoi(n, rng) {
  const chon = (ds) => ds[Math.floor(rng() * ds.length)];
  const daTen = new Set();
  const daBo = new Set();
  const ra = [];
  for (let i = 0; i < n; i++) {
    let ten;
    do ten = `${chon(HO_NGUOI)} ${chon(TEN_RIENG)}_${chon(QUE_NGUOI)}`; while (daTen.has(ten) && daTen.size < 2000);
    daTen.add(ten);
    let tp;
    do tp = Object.fromEntries(Object.entries(DO_NGUOI).map(([o, ds]) => [o, chon(ds)])); while (daBo.has(JSON.stringify(tp)) && daBo.size < 300);
    daBo.add(JSON.stringify(tp));
    ra.push({ ten, danhHieu: chon(DANH_HIEU), tp });
  }
  return ra;
}

// điểm đến của người đi lại: spawn, cổng, trước mặt NPC, trước các vật trong DIEM_DEN, vài chỗ đi được xa nước; mỗi điểm
// bám về tâm ô lưới tìm đường gần nhất đứng được
function diemDiLai(M, def, rng) {
  const ds = [];
  const them = (x, y) => {
    const c = M.luoi.gan(x, y, 12);
    if (!c) return;
    const p = M.luoi.tam(c.c, c.r);
    if (M.vaCham.chanDiDuoc(p.x, p.y)) ds.push({ x: Math.round(p.x), y: Math.round(p.y) });
  };
  if (def.spawn) them(def.spawn.x, def.spawn.y);
  for (const c of def.cong || []) if (c.spawn) them(c.spawn.x, c.spawn.y);
  for (const n of def.npc || []) them(n.x, n.y + 24);
  for (const v of def.vat || []) if (DIEM_DEN.has(v.id)) them(v.x, v.y + 14);
  for (let thu = 0; thu < 300 && ds.length < 40; thu++) {
    const x = Math.floor(rng() * M.rong), y = Math.floor(rng() * M.cao);
    if (M.nuocO.khoangCach(x, y) > 40) them(x, y);
  }
  return ds;
}

function chonNguoiGiaO(M, def) {
  const rng = taoNgauNhien((Math.random() * 2 ** 32) >>> 0);
  const tong = NGUOI > 0 ? NGUOI : NGUOI_MAC_DINH;
  const soCau = NGUOI > 0 ? Math.ceil(tong / 2) : tong;
  const soDi = tong - soCau;
  const tranh = [def.spawn, ...(def.cong || []).map((c) => c.spawn), ...(def.npc || [])].filter(Boolean);
  // chỗ đứng câu: đi được, cách mép nước 3-22 ô (câu được từ 30 ô), xa spawn, cổng, NPC
  const ung = [];
  for (let y = 6; y < M.cao; y += 6) {
    for (let x = 6; x < M.rong; x += 6) {
      const d = M.nuocO.khoangCach(x, y);
      if (d < 3 || d > 22 || !M.vaCham.chanDiDuoc(x, y)) continue;
      if (tranh.every((p) => Math.hypot(p.x - x, p.y - y) > 60)) ung.push({ x, y });
    }
  }
  ung.sort(() => rng() - 0.5);
  const chon = [];
  for (const kc of [KHOANG_CACH_CAU, 38, 30, 22, 14]) {
    for (const c of ung) {
      if (chon.length >= soCau) break;
      if (chon.some((p) => Math.hypot(p.x - c.x, p.y - c.y) < kc)) continue;
      const d = cauCa.datNguoiGiaO(M, c.x, c.y, rng);
      if (d) chon.push(d);
    }
    if (chon.length >= soCau) break;
  }
  const hoSo = taoHoSoNguoi(chon.length + soDi, rng);
  const ra = chon.map((d, i) => ({ id: `nguoi-${i}`, ...hoSo[i], ...d, gia: true }));
  const diem = soDi ? diemDiLai(M, def, rng) : [];
  for (let i = 0; i < soDi && diem.length; i++) {
    const p = diem[Math.floor(rng() * diem.length)];
    ra.push({ id: `nguoi-di-${i}`, ...hoSo[chon.length + i], x: p.x, y: p.y, huong: 'xuong', gia: true, di: true, diem });
  }
  return ra;
}

// NPC của map lưới ô (vị trí lấy từ mục npc của JSON v2): vẽ bằng rig của game, tên và bộ đồ theo vai
const NPC_O = {
  'ong-ba': { ten: 'Ông Ba', tp: { toc: 'toc-ong-ba', ao: 'ao-ba-ba-nau', quan: 'quan-dai-den', dep: 'dep-lao-xanh', non: 'non-la' } },
  'chu-tu-luoi': { ten: 'Chú Tư Lưới', tp: { toc: 'toc-ngan', ao: 'ao-ba-lo-soc', quan: 'quan-dui-kaki', dep: 'dep-lao-do', non: 'mu-tai-beo' } },
  'cu-tam': { ten: 'Cụ Tám', tp: { toc: 'toc-ong-ba', ao: 'ao-ba-ba-nau', quan: 'quan-dai-den', dep: 'dep-lao-xanh', non: null } },
  'cu-chin': { ten: 'Cụ Chín', tp: { toc: 'toc-ong-ba', ao: 'ao-ba-lo-trang', quan: 'quan-dai-den', dep: 'dep-lao-do', non: 'khan-dong-do' } },
  'be-bin': { ten: 'Bé Bin', tp: { toc: 'toc-ngan', ao: 'ao-ba-lo-xanh', quan: 'quan-dui-do', dep: 'dep-lao-do', non: 'non-la' } },
};

// ---------- nhãn tên trên đầu ----------
const lopNhan = $('#nhan-canh');
const lopCanh = $('#the-gioi');
function taoTen(ten, danhHieu, lop = '') {
  const el = document.createElement('div');
  el.className = `ten-nv ${lop}`;
  el.innerHTML = `<span class="chu-ten">${ten}</span>${lop === 'npc' ? '<span class="cham-npc">!</span>' : ''}${danhHieu ? `<small>${danhHieu}</small>` : ''}`;
  return el;
}

// ---------- cảnh ----------
let cauCa = null;
let sanSangHtml = false; // các phần tử HTML theo cảnh dựng ở cuối file; ticker chạy trước đó thì bỏ qua
let tChuyenNhanh = -1e9;
const canh = await taoCanh({
  san: $('#san'),
  lopNhan,
  phu: $('#phu'),
  duLieu: `${ASSET}map/`,
  rig: `${ASSET}nhan-vat/manh/rig.json`,
  mapO: { 'ben-ong-ba': { json: `${BAN_MOI}du-lieu/ben-ong-ba.json`, vat: `${BAN_MOI}asset/map/vat.json`, goc: BAN_MOI, moTa: 'Góc vườn nhà Ông Ba, hồ lớn và cầu gỗ cho người mới tập câu.' } },
  hoSoNpc: (id) => NPC_O[id],
  goc: S.caiDat.gocNhin,
  ghiLoi,
  heSoNhan: () => k,
  coDieuKhien: () => !G.dangMo() && document.activeElement?.id !== 'chat-vao',
  taoNhanNpc: (n) => (n.laNpc ? taoTen(n.ten || n.id, NPC_CHO[n.id] || '', 'npc') : taoTen(n.ten, n.danhHieu)),
  themNguoi: (M, def) => (M.o ? chonNguoiGiaO(M, def) : chonNguoiGia(M, def)),
  capNhatNguoi: (n, dt, thay) => cauCa.capNhatNguoi(n, dt, thay),
  tuCapNhatNv: true,
  khiCapNhat: (dt) => {
    cauCa.capNhat(dt);
    if (cauCa.dangCau()) S.giayCau = (S.giayCau || 0) + dt;
  },
  khiVeXong: () => sanSangHtml && veHtml(),
  khiThongBao: (chu) => thongBao(chu),
  khiDi: () => cauCa?.huyCau(),
  khiDoiMap: (M) => khiDoiMap(M),
  khiBamNuoc: (x, y) => {
    $('#bang-moi').hidden = true;
    cauCa.batDauCau({ x, y });
    return true;
  },
  khiBamNpc: (n) => {
    if (!n.laNpc || !NPC_CHO[n.id]) return false;
    diToiNpc(n, () => G.mo('cho', { taiCho: true, npc: n.id }));
    return true;
  },
});
const { nv, rig } = canh;
xomCau.canh = canh;

// ---------- cá: bảng loài theo map, ảnh trong cảnh ----------
G.napLoai(rig);
S.gio = S.gio.filter((c) => G.loai(c.id)); // bỏ món không còn trong bảng loài (bản lưu cũ)
// con thiếu ảnh trong cảnh (rig.json "ca") thì dùng sprite x1 của GUI, cùng cỡ (1 px x1 = 1 px thế giới)
const thieuAnhCanh = G.LOAI.filter((l) => !rig.ca[l.id]).map((l) => l.id);
const texX1 = {};
await Promise.all(thieuAnhCanh.map(async (id) => {
  texX1[id] = await Assets.load(`${ASSET}x1/${id}.png`).catch((e) => ghiLoi(`thiếu x1 ${id}: ${e?.message || e}`));
}));
// trọng số ra cá theo độ hiếm; con có `nuoc` chỉ ra ở vùng nước đó (và dễ ra hơn ở đó)
const TRONG_SO = { rac: 14, thuong: 55, kha: 22, hiem: 7, quy: 1.6, 'huyen-thoai': 0.35, 'than-thoai': 0.08 };
let epCaTiep = null;
function chonCa(mapId, nuocId, laNguoiGia = false) {
  if (!laNguoiGia && epCaTiep) {
    const id = epCaTiep;
    epCaTiep = null;
    return id;
  }
  const coMoi = laNguoiGia || S.soMoi[S.moi] > 0;
  const ds = G.LOAI.filter((l) => l.vung === mapId && (!l.nuoc || l.nuoc.includes(nuocId)) && (coMoi || ['rac', 'thuong'].includes(l.hiem)));
  const ts = ds.map((l) => TRONG_SO[l.hiem] * (l.hiemHon ? 0.15 : 1) * (l.nuoc ? 4 : 1));
  let r = Math.random() * ts.reduce((s, v) => s + v, 0);
  for (let i = 0; i < ds.length; i++) if ((r -= ts[i]) <= 0) return ds[i].id;
  return ds[ds.length - 1].id;
}
// Trên map lưới ô cá trong cảnh (bản mềm) thu về cỡ ô: vẽ co mịn rồi cắt alpha 0/255 để mép cá sắc, cùng lưới với cảnh
const nhoCaO = new Map();
function texCaLuoi(id, goc, tl) {
  const key = `${id}@${tl}`;
  if (!nhoCaO.has(key)) {
    const f = goc.frame;
    const w = Math.max(1, Math.round(f.width * tl)), h = Math.max(1, Math.round(f.height * tl));
    const cv = document.createElement('canvas');
    cv.width = w;
    cv.height = h;
    const g = cv.getContext('2d', { willReadFrequently: true });
    g.imageSmoothingEnabled = true;
    g.imageSmoothingQuality = 'high';
    g.drawImage(goc.source.resource, f.x, f.y, f.width, f.height, 0, 0, w, h);
    const anh = g.getImageData(0, 0, w, h);
    for (let i = 3; i < anh.data.length; i += 4) anh.data[i] = anh.data[i] >= 128 ? 255 : 0;
    g.putImageData(anh, 0, 0);
    const t = Texture.from(cv);
    t.source.scaleMode = 'nearest';
    nhoCaO.set(key, t);
  }
  return nhoCaO.get(key);
}
function texCa(id) {
  const l = G.loai(id);
  const c = rig.ca[id];
  const goc = c ? rig.anh(c.anh) : texX1[id];
  const tl = canh.tl();
  return { tex: tl === 1 ? goc : texCaLuoi(id, goc, tl), ten: l.ten, cm: l.cm, k: 1 };
}

// ---------- câu cá ----------
cauCa = taoCauCa(canh, {
  chonCa,
  texCa,
  lyDoKhongCau: () => (S.gio.length >= S.gioToiDa ? 'Giỏ đầy rồi! Ra chợ bán bớt nha.' : null),
  thongBao: (chu) => thongBao(chu),
  chuBay: (x, y, html, lop) => chuBay(x, y, html, lop),
  khiDuoc: (id, cm) => {
    const kq = G.khiCauDuoc(id, cm);
    if (!kq.moKetQua) G.baoCa(id, cm);
    themTin(`<b>Bạn</b> vừa câu được ${tenCa(id, cm)}${kq.kyLuc ? ' · <b>kỷ lục mới!</b>' : ''}`);
    if (kq.lenCap) setTimeout(() => chuHud(`Lên <b>Cấp ${S.cap}</b> rồi!`), 400);
    if (['quy', 'huyen-thoai', 'than-thoai'].includes(kq.l.hiem)) docLoa(`<b>${S.ten}</b> vừa câu được <b>${kq.l.ten}</b>${cm ? ` ${cm} cm` : ''} ở ${tenMap()}, cả xóm ra xem!`);
    luuNgay();
    return kq;
  },
  moKetQua: (kq) => {
    if (!G.dangMo()) G.mo('ket-qua', { id: kq.id, cm: kq.cm, lanDau: kq.lanDau, kyLuc: kq.kyLuc });
  },
  baoCa: (kq) => G.baoCa(kq.id, kq.cm),
  khiNguoiDuoc: (n, id, cm) => {
    themTin(`<b>${n.ten}</b> vừa câu được ${tenCa(id, cm)}`);
    const l = G.loai(id);
    if (['hiem', 'quy', 'huyen-thoai', 'than-thoai'].includes(l.hiem) && Math.random() < 0.6) docLoa(`<b>${n.ten}</b> vừa câu được <b>${l.ten}</b>${cm ? ` ${cm} cm` : ''} ở ${tenMap()}!`);
  },
});
xomCau.cauCa = cauCa;

// ---------- bảng tin, loa phường, chữ bay ----------
const bangTin = $('#bang-tin');
function themTin(html) {
  const p = document.createElement('p');
  p.innerHTML = html;
  if (bangTin.lastElementChild?.innerHTML === p.innerHTML) return;
  bangTin.appendChild(p);
  while (bangTin.children.length > (gui.classList.contains('gon') ? 2 : 3)) bangTin.firstChild.remove();
  setTimeout(() => p.classList.add('cu'), 9000);
  setTimeout(() => p.remove(), 30000);
}
const tenCa = (id, cm) => {
  const c = G.loai(id);
  return `<span class="ca" style="${G.mauHiem(c.hiem)}">${c.ten}</span>${cm ? ` ${cm} cm` : ''} (${G.HIEM[c.hiem]})`;
};
const gioPhut = () => new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });
const loaBang = $('#loa-bang');
function hienLoa(t) {
  loaBang.innerHTML = `<img class="px" src="${ICON}loa-phuong-20.png" data-k="2" alt=""><span><span class="ten">LOA PHƯỜNG · ${t.luc}</span><br><span class="tin">${t.html}</span></span>${t.hieuLuc ? `<span class="choang">${t.hieuLuc}</span>` : ''}`;
  loaBang.classList.remove('di');
  loaBang.hidden = false;
  khopPixel(loaBang);
  clearTimeout(hienLoa.hen);
  hienLoa.hen = setTimeout(() => {
    loaBang.classList.add('di');
    setTimeout(() => { loaBang.hidden = true; }, 360);
  }, 6500);
  themTin(`<span class="loa">Loa phường:</span> ${t.html}`);
}
function docLoa(html) {
  const t = { luc: gioPhut(), html };
  G.themTinLoa(t);
  hienLoa(t);
}
function datHieuUng() {
  const t = G.tinLoa().find((x) => x.dang);
  const chip = $('#hieu-ung');
  chip.hidden = !t;
  if (t) chip.innerHTML = 'Loa: <b>Cá Chép giá x2</b>';
}
for (const t of G.TIN) t.luc = gioPhut();

const tbEl = $('#thong-bao');
function thongBao(chu) {
  tbEl.innerHTML = chu;
  tbEl.hidden = false;
  clearTimeout(thongBao.hen);
  thongBao.hen = setTimeout(() => { tbEl.hidden = true; }, 2600);
}
// chữ bay trên cảnh (toạ độ thế giới)
function chuBay(x, y, html, lop = '') {
  const el = document.createElement('div');
  el.className = `chu-bay ${lop}`;
  el.innerHTML = html;
  const s = canh.raManHinh(x, y);
  el.style.left = `${Math.max(90, Math.min(gui.clientWidth - 90, s.x / k))}px`;
  el.style.top = `${s.y / k}px`;
  lopCanh.appendChild(el);
  el.addEventListener('animationend', () => el.remove());
}
// chữ báo trên nút câu (mua bán, lên cấp)
function chuHud(html) {
  const el = document.createElement('div');
  el.className = 'chu-bay';
  el.innerHTML = html;
  el.style.left = `${gui.clientWidth / 2}px`;
  el.style.top = G.dangMo() ? '90px' : `${gui.clientHeight * 0.3}px`;
  el.style.zIndex = 5;
  gui.appendChild(el);
  el.addEventListener('animationend', () => el.remove());
}

// lời nói trên đầu (người chơi và người câu giả)
const loiNoi = new Map(); // đối tượng -> phần tử
function noi(ai, chu) {
  if (!S.caiDat.hienChat) return;
  loiNoi.get(ai)?.remove();
  const el = document.createElement('div');
  el.className = 'loi-noi';
  el.textContent = chu;
  lopCanh.appendChild(el);
  loiNoi.set(ai, el);
  setTimeout(() => {
    el.remove();
    if (loiNoi.get(ai) === el) loiNoi.delete(ai);
  }, 4500);
}

// ---------- đi tới NPC, chợ, đổi map ----------
const tenMap = () => canh.T.M?.def.ten || '';
function diToiNpc(n, xong) {
  // đứng chéo trước mặt NPC (không che NPC và tên), quay mặt về NPC; số đo cũ (px) đổi sang đơn vị map
  const u = canh.tl();
  const thu = [[48, 24], [-48, 24], [0, 64], [64, 0], [-64, 0]].map(([dx, dy]) => ({ x: n.x + dx * u, y: n.y + dy * u }));
  const dich = thu.find((p) => canh.chanDiDuoc(p.x, p.y)) || thu[2];
  const toi = () => {
    nv.datHuong(huongTheo(n.x - nv.x, n.y - nv.y));
    xong();
  };
  if (Math.hypot(nv.x - dich.x, nv.y - dich.y) < 30 * u) toi();
  else canh.diToiDiem(dich.x, dich.y, toi);
}
function moCho(t = {}) {
  const n = canh.T.M?.npcs.find((x) => x.laNpc && NPC_CHO[x.id]);
  if (!n) {
    G.dong();
    thongBao('Chợ cá ở <b>Ao Làng</b> (Bà Năm) và <b>Bến Ông Ba</b> (Ông Ba). Mở Bản đồ để đi nhanh.');
    return;
  }
  if (G.dangMo()) G.dong();
  if (G.dangMoBen()) G.dongBen();
  if (Math.hypot(nv.x - n.x, nv.y - n.y) < 90 * canh.tl()) G.mo('cho', { ...t, taiCho: true, npc: n.id });
  else {
    thongBao(`Đang ra chỗ <b>${n.ten}</b>...`);
    diToiNpc(n, () => G.mo('cho', { ...t, taiCho: true, npc: n.id }));
  }
}
function diMap(id) {
  if (canh.T.chuyen) return;
  if (id === canh.T.M?.id) return;
  const con = 30 - (performance.now() - tChuyenNhanh) / 1000;
  if (con > 0) {
    thongBao(`Đi nhanh lại được sau <b>${Math.ceil(con)} giây</b>`);
    return;
  }
  tChuyenNhanh = performance.now();
  canh.layMap(id).then((d) => canh.batDauChuyen({ map: id, vao: d.diemDenNhanh || d.spawn }));
}
function khiDoiMap(M) {
  cauCa?.donMap(M);
  for (const [ai, el] of loiNoi) if (ai !== nv) { el.remove(); loiNoi.delete(ai); }
  S.map = M.id;
  S.mapDaDen.add(M.id);
  $('#ten-map').textContent = M.def.ten || M.id;
  $('#so-nguoi').textContent = `${M.npcs.filter((n) => n.gia).length + 1} người câu`;
  if (daVao) {
    thongBao(`<b>${M.def.ten}</b> · ${M.def.moTa || ''}`);
    luuNgay();
  }
}

// ---------- vẽ bản đồ nhỏ (màn Bản đồ) ----------
// Thu các mảnh nền bake về 1 px cho mỗi khoảng 30 px thế giới (mỗi px một màu đặc, hiện phóng x2 nearest),
// rồi chấm lên trên: chỗ câu, cổng, NPC và người chơi.
const MAU_BD = { cho: [248, 194, 74], cong: [148, 97, 63], npc: [214, 40, 57], toi: [248, 194, 74], vien: [42, 26, 20] };
const nenNho = new Map(); // id map -> Promise<ImageData>
function layNenNho(def, w, h, s) {
  if (!nenNho.has(def.id)) {
    nenNho.set(def.id, (async () => {
      const c = document.createElement('canvas');
      c.width = w;
      c.height = h;
      const g = c.getContext('2d');
      g.fillStyle = '#77c947';
      g.fillRect(0, 0, w, h);
      g.imageSmoothingQuality = 'high';
      await Promise.all((def.nen || []).map((d) => new Promise((xong) => {
        const anh = new Image();
        anh.onload = () => {
          g.drawImage(anh, d.x * s, d.y * s, d.w * s, d.h * s);
          xong();
        };
        anh.onerror = () => xong();
        anh.src = `${def.goc}${d.file}`;
      })));
      return g.getImageData(0, 0, w, h);
    })());
  }
  return nenNho.get(def.id);
}
async function banDoNho(id, cv) {
  const def = await canh.layMap(id);
  const W = def.kichThuoc.w, H = def.kichThuoc.h;
  const s = Math.min(140 / W, 76 / H);
  const w = Math.round(W * s), h = Math.round(H * s);
  const nen = await layNenNho(def, w, h, s);
  cv.width = w;
  cv.height = h;
  cv.dataset.k = '2';
  const g = cv.getContext('2d');
  const anh = new ImageData(new Uint8ClampedArray(nen.data), w, h);
  const to = (x, y, m) => {
    if (x < 0 || y < 0 || x >= w || y >= h) return;
    const i = (y * w + x) * 4;
    anh.data[i] = m[0]; anh.data[i + 1] = m[1]; anh.data[i + 2] = m[2]; anh.data[i + 3] = 255;
  };
  const cham = (X, Y, m, r = 1) => {
    const cx = Math.floor(X * s), cy = Math.floor(Y * s);
    for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) to(cx + dx, cy + dy, Math.abs(dx) === r || Math.abs(dy) === r ? MAU_BD.vien : m);
  };
  for (const c of def.choCau || []) {
    const [x0, y0] = c.poly[0];
    to(Math.floor(x0 * s), Math.floor(y0 * s), MAU_BD.cho);
  }
  for (const c of def.cong || []) cham(c.vung.x + c.vung.w / 2, c.vung.y + c.vung.h / 2, MAU_BD.cong);
  for (const n of def.npc || []) cham(n.x, n.y, MAU_BD.npc);
  if (id === canh.T.M?.id) cham(nv.x, nv.y, MAU_BD.toi, 2);
  g.putImageData(anh, 0, 0);
  khopPixel(cv);
}

// ---------- lưu ----------
let daVao = false;
let can_luu = false;
function luuNgay() {
  if (!daVao) return;
  S.map = canh.T.M?.id || S.map;
  if (canh.T.M && !canh.T.chuyen) S.viTri = { x: Math.round(nv.x), y: Math.round(nv.y), huong: nv.huong, ...(canh.T.M.o && { kieu: 'o' }) }; // kieu 'o': toạ độ ô của map lưới ô (bản lưu cũ không có)
  try {
    localStorage.setItem(KHOA_LUU, JSON.stringify(G.xuatS()));
  } catch (e) {
    ghiLoi(`lưu lỗi: ${e?.message || e}`);
  }
  can_luu = false;
}
setInterval(() => {
  if (!daVao) return;
  const v = S.viTri;
  if (can_luu || !v || Math.hypot(v.x - nv.x, v.y - nv.y) > 4 * canh.tl() || v.huong !== nv.huong) luuNgay();
}, 2000);
window.addEventListener('pagehide', luuNgay);
document.addEventListener('visibilitychange', () => document.hidden && luuNgay());

// ---------- nối GUI ----------
function apCaiDat(cd) {
  canh.datGocNhin(cd.gocNhin);
  if (!cd.hienChat) for (const el of loiNoi.values()) el.remove();
  can_luu = true;
}
function vaoGame() {
  gui.classList.remove('o-chao');
  G.roiChao();
  daVao = true;
  S.mapDaDen.add(canh.T.M.id);
  luuNgay();
  setTimeout(() => hienLoa(G.tinLoa()[0]), 1500);
  datHieuUng();
  themTin(`Chào <b>${S.ten}</b>! Đi ra cầu gỗ hoặc bờ hồ rồi bấm <b>Câu</b>.`);
}
G.ket({
  rig,
  nv,
  goi: {
    khopPixel,
    chuHud,
    apCaiDat,
    vaoGame,
    moCho,
    diMap,
    banDoNho,
    gocNhin: GOC_NHIN,
    thongTinChao: () => `${tenMap() || 'Bến Ông Ba'} · ${canh.T.M ? canh.T.M.npcs.filter((n) => n.gia).length + 1 : 1} người đang câu`,
    choiLai: () => {
      daVao = false;
      localStorage.removeItem(KHOA_LUU);
      location.reload();
    },
    khiDoi: () => { can_luu = true; },
    khiDoiMan: (ten) => {
      $('#chu-thich').hidden = true;
      if (ten === 'chao') gui.classList.add('o-chao');
    },
  },
});
// tủ đồ, mặt: mặc đúng bộ đã lưu
if (!S.trangPhuc) S.trangPhuc = { ...rig.macDinh[S.gioi] };
nv.datTrangPhuc(S.trangPhuc);
if (S.mat) nv.datMat(S.mat);
// màn chào đổi nam/nữ: lắng nghe để mặc lại đồ mặc định (gui-xem-truoc-man đặt S.trangPhuc)
G.capNhatHud();

// ---------- vào map ----------
const mapDau = luu && S.map ? S.map : 'ben-ong-ba';
// toạ độ lưu chỉ hợp với đúng hệ của map: map lưới ô cần kieu 'o' (bản lưu cũ có toạ độ px của Bến Ông Ba cũ thì về spawn)
const viLuu = luu && S.viTri && (canh.laMapO(mapDau) ? S.viTri.kieu === 'o' : !S.viTri.kieu) ? S.viTri : null;
await canh.napMap(mapDau, viLuu, null).catch(async (e) => {
  ghiLoi(`nạp map ${mapDau}: ${e?.message || e}`);
  await canh.napMap('ben-ong-ba', null, null);
});
$('#dang-tai').remove();
pixelHoa($('#hud'));
if (luu && S.ten) {
  vaoGame();
  thongBao(`Chào mừng quay lại, <b>${S.ten}</b>!`);
} else G.mo('chao');

// ---------- điều khiển ----------
const PHIM_MO = { KeyB: 'gio-ca', KeyR: 'can-cau', KeyT: 'tu-do', KeyF: 'so-ca', KeyH: 'cho', KeyM: 'ban-do', KeyL: 'loa-phuong', KeyP: 'ho-so' };
const PHIM_DI = new Set(['ArrowUp', 'KeyW', 'ArrowDown', 'KeyS', 'ArrowLeft', 'KeyA', 'ArrowRight', 'KeyD']);
const oChat = $('#o-chat');
function moChat() {
  oChat.hidden = false;
  $('#chat-vao').focus();
}
window.addEventListener('keydown', (e) => {
  if (e.target.matches('input')) {
    if (e.key === 'Escape') {
      e.target.blur();
      oChat.hidden = true;
    }
    return;
  }
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (G.dangMo()) {
    if (e.key === 'Escape' && G.dangMo() !== 'chao') G.dong();
    return;
  }
  if (e.key === 'Escape') {
    if (!$('#bang-moi').hidden) $('#bang-moi').hidden = true;
    else if (G.dangMoBen()) G.dongBen();
    else G.mo('cai-dat');
    return;
  }
  if (e.code === 'Enter') {
    moChat();
    e.preventDefault();
    return;
  }
  if (DEV && e.code === 'KeyG' && !e.repeat) {
    canh.goLoi();
    return;
  }
  if (e.code in PHIM_MO && !e.repeat) {
    if (e.code === 'KeyT' && G.dangMoBen()) G.dongBen();
    else G.mo(PHIM_MO[e.code]);
    return;
  }
  if (PHIM_DI.has(e.code)) {
    canh.phim(e.code, true);
    e.preventDefault();
  } else if (e.code === 'Space') {
    if (!e.repeat) cauCa.nhanNut();
    e.preventDefault();
  }
});
window.addEventListener('keyup', (e) => {
  if (PHIM_DI.has(e.code)) canh.phim(e.code, false);
  if (e.code === 'Space') cauCa.thaNut();
});
const nut = $('#nut');
nut.addEventListener('pointerdown', (e) => {
  e.preventDefault();
  if (G.dangMo()) return;
  nut.setPointerCapture(e.pointerId);
  $('#bang-moi').hidden = true;
  cauCa.nhanNut();
});
nut.addEventListener('pointerup', () => cauCa.thaNut());
nut.addEventListener('pointercancel', () => cauCa.thaNut());
$('#hud').addEventListener('click', (e) => {
  const b = e.target.closest('[data-mo]');
  if (!b || G.dangMo()) return;
  if (b.dataset.mo === 'tu-do' && G.dangMoBen()) return G.dongBen();
  G.mo(b.dataset.mo);
});
oChat.addEventListener('submit', (e) => {
  e.preventDefault();
  const v = $('#chat-vao').value.trim();
  $('#chat-vao').value = '';
  oChat.hidden = true;
  $('#chat-vao').blur();
  if (!v) return;
  themTin(`<b>${S.ten}:</b> ${v.replace(/</g, '&lt;')}`);
  noi(nv, v);
});
// chú thích khi rê chuột
const chuThich = $('#chu-thich');
document.addEventListener('pointerover', (e) => {
  const el = e.target.closest('[data-chu-thich]');
  if (!el || e.pointerType === 'touch') return;
  const r = el.getBoundingClientRect();
  chuThich.innerHTML = el.dataset.chuThich;
  chuThich.style.left = `${r.left + r.width / 2}px`;
  chuThich.style.top = `${r.top}px`;
  chuThich.hidden = false;
});
document.addEventListener('pointerout', (e) => {
  const el = e.target.closest('[data-chu-thich]');
  if (el && !el.contains(e.relatedTarget)) chuThich.hidden = true;
});
document.addEventListener('pointerdown', (e) => {
  if (!e.target.closest('#bang-moi, #nut-moi, .tui-tien')) $('#bang-moi').hidden = true;
});

// người câu giả nói chuyện, loa phường đọc tin
setInterval(() => {
  if (!daVao || document.hidden) return;
  const ds = canh.T.M?.npcs.filter((n) => n.gia && n.buoc === 'cho' && n.nv.visible) || [];
  if (ds.length) noi(chon1(ds), chon1(LOI_CHAT));
}, 15000);
setInterval(() => {
  if (!daVao || document.hidden) return;
  hienLoa(chon1(G.tinLoa().slice(1)));
}, 50000);

// ---------- HTML theo cảnh mỗi khung ----------
const bongBong = document.createElement('div');
bongBong.className = 'cham-than';
bongBong.textContent = '!';
bongBong.hidden = true;
const thanhKeo = document.createElement('div');
thanhKeo.className = 'thanh-keo';
thanhKeo.innerHTML = '<i></i>';
thanhKeo.hidden = true;
const theToi = taoTen(S.ten, S.danhHieu, 'toi');
lopCanh.append(theToi, bongBong, thanhKeo);
const goiY = $('#goi-y');
const NHAN_NUT = { khong: 'Câu', quang: 'Chờ...', cho: 'Chờ...', can: 'Giật!', keo: 'Giữ để kéo', len: 'Dính!', khoe: 'Dính!' };
const cham = window.matchMedia('(pointer: coarse)').matches;
const GOI_Y = {
  xaNuoc: cham
    ? '<b>Lại gần nước để câu</b> · <b>chạm đường</b> để đi, <b>chạm mặt nước</b> để tự ra mép nước · chạm <b>Bà Năm</b>, <b>Ông Ba</b> để bán cá'
    : '<b>Lại gần nước để câu</b> · <b>WASD</b> hoặc <b>bấm đường</b> để đi, <b>bấm mặt nước</b> để tự ra mép nước · bấm <b>Bà Năm</b>, <b>Ông Ba</b> để bán cá',
  khong: cham ? 'Gần nước rồi: chạm nút <b>Câu</b> hoặc chạm mặt nước để quăng cần' : 'Gần nước rồi: <b>Space</b>, nút tròn hoặc <b>bấm mặt nước</b> để quăng cần',
  quang: 'Phao đang bay...',
  cho: 'Phao nổi rồi, <b>chờ phao chìm hẳn</b> mới giật nha. Phao nhấp nhấp là cá đang rỉa mồi.',
  can: cham ? '<b>Cá cắn!</b> Chạm nút tròn để giật ngay!' : '<b>Cá cắn!</b> Bấm <b>Space</b> hoặc nút tròn để giật ngay!',
  keo: cham ? '<b>Giữ nút tròn</b> để kéo · buông ra thì cá kéo ngược lại' : '<b>Giữ Space</b> hoặc giữ nút tròn để kéo · buông ra thì cá kéo ngược lại',
  len: 'Dính rồi! Cá tự vào <b>giỏ</b>.',
  khoe: 'Dính rồi! Cá tự vào <b>giỏ</b>.',
};
const datChu = (el, html) => {
  if (el._html !== html) {
    el._html = html;
    el.innerHTML = html;
  }
};
function datCho(el, x, y) {
  el.style.transform = `translate(${x / k}px, ${y / k}px) translate(-50%, -100%)`;
}
function veHtml() {
  if (!canh.T.M) return;
  const buoc = cauCa.cau.buoc;
  const d = nv.dinhDau(canh.lopY);
  const tren = canh.raManHinh(d.x, d.y);
  bongBong.hidden = buoc !== 'can';
  if (!bongBong.hidden) datCho(bongBong, tren.x, tren.y - 6 * k);
  thanhKeo.hidden = buoc !== 'keo';
  if (!thanhKeo.hidden) {
    datCho(thanhKeo, tren.x, tren.y - 10 * k);
    thanhKeo.firstChild.style.width = `${Math.round(cauCa.tienKeo() * 100)}%`;
  }
  const nhan = NHAN_NUT[buoc];
  if (nut.textContent !== nhan) nut.textContent = nhan;
  nut.classList.toggle('gap', buoc === 'can');
  nut.classList.toggle('keo', buoc === 'keo');
  nut.classList.toggle('mo', ['quang', 'cho', 'len', 'khoe'].includes(buoc));
  const gan = canh.ganNuoc();
  nut.classList.toggle('xa-nuoc', buoc === 'khong' && !gan);
  datChu(goiY, buoc === 'khong' ? (gan ? GOI_Y.khong : GOI_Y.xaNuoc) : GOI_Y[buoc]);
  const hienTen = S.caiDat.hienTen && daVao;
  theToi.hidden = !hienTen || ['can', 'keo', 'len', 'khoe'].includes(buoc);
  if (!theToi.hidden) {
    datChu(theToi, `<span class="chu-ten">${S.ten}</span>${S.danhHieu ? `<small>${S.danhHieu}</small>` : ''}`);
    datCho(theToi, tren.x, tren.y - 4 * k);
  }
  if (!S.caiDat.hienTen) for (const n of canh.T.M.npcs) n.nhan.hidden = true;
  for (const [ai, el] of loiNoi) {
    if (ai === nv) {
      datCho(el, tren.x, tren.y - (theToi.hidden ? 12 : 42) * k);
      continue;
    }
    if (!ai.nv || ai.nv.destroyed || !ai.nv.visible) {
      el.hidden = true;
      continue;
    }
    el.hidden = false;
    const q = ai.nv.dinhDau(canh.lopY);
    const p = canh.raManHinh(q.x, q.y);
    datCho(el, p.x, p.y - (ai.danhHieu ? 42 : 30) * k);
  }
  if (DEV) veDev();
}

// ---------- công cụ gỡ lỗi (?dev=1): toạ độ, góc nhìn tự do, lớp gỡ lỗi (G), fps ----------
let dev = null;
function veDev() {
  if (!dev) {
    dev = document.createElement('div');
    dev.id = 'dev';
    dev.innerHTML = `<div id="dev-toa"></div>
      <label>Góc nhìn <span id="dev-so"></span><input id="dev-goc" type="range" min="75" max="300" step="5"></label>
      <button id="dev-g" type="button">G: lớp gỡ lỗi</button>`;
    document.body.appendChild(dev);
    const thanh = dev.querySelector('#dev-goc');
    thanh.value = canh.T.goc;
    thanh.addEventListener('input', () => canh.datGocTuDo(Number(thanh.value)));
    dev.querySelector('#dev-g').addEventListener('click', () => canh.goLoi());
  }
  const tk = canh.T;
  const o = tk.M.o;
  dev.querySelector('#dev-toa').textContent = o
    ? `${tk.M.id} · x ${Math.round(nv.x)} · y ${Math.round(nv.y)} · ${Math.round(tk.fpsMuot)} fps · s ${tk.s} · ${tk.vw}x${tk.vh} ô · ${tk.M.npcs.length} người`
    : `${tk.M.id} · x ${Math.round(nv.x)} · y ${Math.round(nv.y)} · ${Math.round(tk.fpsMuot)} fps · q ${tk.q} · zoom ${tk.zoom.toFixed(3)}`;
  dev.querySelector('#dev-so').textContent = o ? `(map lưới ô: s ${tk.s})` : `${tk.goc}%`;
  dev.querySelector('#dev-goc').disabled = o;
}

// ---------- API kiểm tra ----------
Object.assign(xomCau, {
  G, S, nv, k: () => k, thieuAnhCanh,
  epCa: (id) => { epCaTiep = id; },
  luuNgay,
  trangThai: () => ({
    map: canh.T.M?.id, x: nv.x, y: nv.y, huong: nv.huong, dong: nv.trangThai, cau: cauCa.cau.buoc, tien: cauCa.tienKeo(),
    dangChuyen: !!canh.T.chuyen, dangMo: G.dangMo(), xu: S.xu, gio: S.gio.length, daMo: S.daMo.size,
    zoom: canh.T.zoom, q: canh.T.q, gui: k, o: !!canh.T.M?.o, s: canh.T.s, vw: canh.T.vw, vh: canh.T.vh,
  }),
});
sanSangHtml = true;
xomCau.san = true;
