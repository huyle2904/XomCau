// GAME XÓM CÂU (bản MVP): ghép cảnh 3 map (canh.js), vòng câu (cau-ca.js) và bộ GUI pixel (gui-man.js)
// thành một trang chơi duy nhất (index.html). Lưu tiến trình vào localStorage; ?dev=1 hiện công cụ gỡ lỗi.
// Dữ liệu NPC, vật phẩm, sinh vật đọc từ JSON qua du-lieu.js. API kiểm tra tự động: window.xomCau.
import * as G from './gui-man.js';
import { HIEM } from './bac-hiem.js';
import { DUONG, TEN_MAP, taiDuLieu } from './du-lieu.js';
import { taoCanh } from './canh.js';
import { taoCauCa } from './cau-ca.js';
import { chiSoCan, chonLoai, loaiTaiCho } from './luat-cau.js';
import { taoGuiCau } from './gui-cau.js';
import { huongTheo, taoNgauNhien } from './hinh-hoc.js';
import { KHUNG_O, PX_O } from './hinh-hoc-o.js';
import { O_DO } from './rig-nhan-vat.js';
import { khoiDongKhungChay } from './ung-dung/khung-chay.js';
import { kieuCanTu } from './can-cau.js';
import { datCoGui, heSoGui } from './gui-co.js';
import { amThanh } from './am-thanh.js';
import * as NV from './nhiem-vu.js';
import * as DH from './danh-hieu.js';
import { docLinkMoi, taoChoiChung, taoLinkMoi } from './choi-chung.js';
import { taoSuKien } from './su-kien.js';
import { taoCaTo } from './ca-to.js';
import { taoBeCa } from './be-ca.js';
import { taoCauCung } from './cau-cung.js';

const { npc: NPC, vatPham: VP } = await taiDuLieu();

const query = new URLSearchParams(location.search);
const DEV = query.get('dev') === '1';
// ?nguoi=N: số người câu giả trên map lưới ô (Bến Ông Ba, Phố Cầu Son) để thử độ thoáng; không có thì vài người đứng câu như bản cũ
const NGUOI = Math.max(0, Math.min(80, Math.floor(Number(query.get('nguoi')) || 0)));
const KHOA_LUU = 'xom-cau:choi:v1';
const ICON = DUONG.icon;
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
// ---------- khung chạy trên điện thoại: bắt xoay ngang (lớp phủ ở index.html), toàn màn hình, chặn cử chỉ ----------
// Cầm dọc thì lớp phủ phủ kín (CSS) và game dừng hẳn (ticker dừng, không nhận thao tác); xoay ngang thì chơi tiếp.
let dangXoayDoc = false;
let tickerGame = null;
khoiDongKhungChay({
  khiDoiHuong: (doc) => {
    dangXoayDoc = doc;
    if (tickerGame) (doc ? tickerGame.stop() : tickerGame.start());
  },
});
const xomCau = { logLoi, san: null };
window.xomCau = xomCau;

// ---------- góc nhìn ----------
// Cấp góc nhìn (lưu số 0-3): map lưới ô thì s - 1, s, s + 1, s + 2 với s nguyên px thiết bị mỗi ô (canh.js, map/README.md
// mục 1); map cũ thì 100, 120, 150, 200 % của góc nhìn chuẩn. Điện thoại mặc định gần hơn.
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
// map của bản lưu không còn trong game (Ao Làng, Bờ Sông tạm gác): về spawn Bến Ông Ba, xu, cá, đồ giữ nguyên
if (!DUONG.maps[S.map]) Object.assign(S, { map: 'ben-ong-ba', viTri: null });
if (!GOC_NHIN.some(([v]) => v === S.caiDat.gocNhin)) S.caiDat.gocNhin = GOC_MAC_DINH;

// ---------- GUI: cỡ do gui-co.js quyết định ----------
// datCoGui() đặt zoom (k = n / (2 x DPR), mỗi pixel nghệ thuật GUI là n px thiết bị), rộng, cao, viền chữ cứng của #gui
// (và zoom #chu-thich) theo thiết bị rồi tự theo dõi đổi cỡ. Ở đây đặt lại ảnh pixel nguyên lần (icon, nhân vật, bản đồ nhỏ
// trong GUI): mỗi <img|canvas data-k> hiện mỗi pixel ảnh bằng round(data-k x k x DPR) px thiết bị.
// Icon pixel (<img data-icon="tên" data-co="24|40|64">, gui/anh/icon-px) có sẵn 3 cỡ: chọn cỡ ảnh và hệ số nguyên m sao cho
// cỡ x m px thiết bị gần nhất với cỡ mong muốn (data-co px thiết kế). Khi mỗi pixel GUI là số lẻ px thiết bị (ví dụ
// 1920x970 DPR 1,25: 3 px), icon 40 phóng 1 hay 2 đều lệch 33%, nên lấy icon 64 x1 (lệch 7%).
const gui = $('#gui');
const chuThich = $('#chu-thich');
datCoGui();
let k = heSoGui();
const CO_ICON = [24, 40, 64];
function datIcon(el, dpr) {
  const muc = Number(el.dataset.co || 24) * k * dpr; // cạnh mong muốn, px thiết bị
  let tot = null;
  for (const co of CO_ICON) {
    for (let m = 1; m <= 8; m++) {
      const lech = Math.abs(co * m - muc) / muc;
      // lệch gần bằng nhau (trong 2%) thì chọn ảnh nhiều pixel hơn cho nét
      if (!tot || lech < tot.lech - 0.02 || (lech <= tot.lech + 0.02 && co > tot.co)) tot = { co, m, lech };
    }
  }
  if (el.dataset.dang !== `${el.dataset.icon}-${tot.co}`) {
    el.dataset.dang = `${el.dataset.icon}-${tot.co}`;
    el.src = `${ICON}${el.dataset.icon}-${tot.co}.png`;
  }
  const s = `${(tot.co * tot.m) / (k * dpr)}px`;
  el.style.width = s;
  el.style.height = s;
}
function khopPixel(goc) {
  const dpr = window.devicePixelRatio || 1;
  // ảnh nhân vật của bộ mềm (gui-man.js anhXem, data-min): vẽ ở đúng px thiết bị, chỉ vẽ lại khi cỡ GUI hoặc DPR đổi
  for (const el of [...(goc.matches?.('[data-min]') ? [goc] : []), ...goc.querySelectorAll('[data-min]')]) {
    if (el._pxMin !== heSoGui() * dpr) el._veLai?.();
  }
  const ds = goc.matches?.('[data-k], [data-icon]') ? [goc] : [];
  for (const el of [...ds, ...goc.querySelectorAll('img[data-k], canvas[data-k], img[data-icon]')]) {
    if (el.dataset.icon) {
      datIcon(el, dpr);
      continue;
    }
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
khopPixel(gui);
window.addEventListener('gui-doi-co', () => {
  k = heSoGui();
  khopPixel(gui);
});

// ---------- người câu giả ----------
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
  const hoSo = taoHoSoNguoi(chon.length, rng);
  const laNuoc = canh.laNuocCua(M);
  const ra = [];
  chon.forEach((c, i) => {
    const d = cauCa.datNguoiGia(c, laNuoc, rng);
    if (d) ra.push({ id: `nguoi-${i}`, ...hoSo[i], ...d, gia: true });
  });
  return ra;
}

// ---------- người câu giả trên map lưới ô ----------
// Không tham số: NGUOI_MAC_DINH người đứng câu (như bản cũ). ?nguoi=N: khoảng một nửa đứng câu rải dọc bờ, cách nhau khoảng
// 46 ô (tối thiểu hạ dần nếu bờ không đủ chỗ), số còn lại đi lại giữa các điểm đến (sân, lối, quán). Mỗi người một rig,
// tóc, bộ đồ và tên riêng.
const NGUOI_MAC_DINH = 4;
const KHOANG_CACH_CAU = 46;
// Bộ đồ người câu giả: mọi món của rig đã phát hành (vat-pham/du-lieu.json `do`: món `phatHanh: false` là đồ riêng của
// NPC hoặc có bản quyền, người giả không mặc); nón có thể không đội.
const doNguoi = () => Object.fromEntries(O_DO.map((o) => [o, [...(o === 'non' ? [null] : []), ...rig.tuDo[o].map((m) => m.id).filter((id) => VP.do[id]?.phatHanh !== false)]]));
const HO_NGUOI = ['Bé', 'Sáu', 'Tư', 'Út', 'Hai', 'Bảy', 'Năm', 'Tám', 'Chín', 'Mười', 'Ba', 'Cu'];
const TEN_RIENG = ['Na', 'Mít', 'Bống', 'Tèo', 'Lúa', 'Mận', 'Ổi', 'Su', 'Heo', 'Ngố', 'Nhím', 'Vịt', 'Gấu', 'Cà', 'Bin', 'Sen', 'Tép', 'Đậu', 'Mơ', 'Khoai'];
const QUE_NGUOI = ['SàiGòn', 'CàMau', 'CầnThơ', 'BếnTre', 'LongXuyên', 'TràVinh', 'SaĐéc', 'CaoLãnh', 'MỹTho', 'VĩnhLong', 'Lớp5', 'Fisher'];
const DANH_HIEU = ['', '', '', ...DH.DS.filter((d) => d.loai !== 'vao').map((d) => d.ten)]; // danh hiệu của người câu giả (vat-pham/du-lieu.json)
// các vật là nơi người đi lại hay tới (đứng trước vật): quán, giếng, nhà, ghế, bảng, giàn lưới, chuồng (Bến Ông Ba); cửa hàng,
// quầy cá, xe bánh mì, bảng thi câu, ghế đá, mái chờ, trạm xe buýt, bến tàu (Phố Cầu Son)
const DIEM_DEN = new Set(['quan-nuoc', 'gieng', 'nha-la', 'ghe-dau', 'ghe-dau-2', 'bang-go', 'bang-go-doi', 'gian-luoi', 'chuong-ga', 'cay-gao', 'chieu-co',
  'nha-ong-ca-phe', 'nha-ong-do-cau', 'nha-ong-thoi-trang', 'nha-ong-thu-cung', 'showroom-xe', 'quay-ca', 'xe-banh-mi', 'bang-thi-cau', 'ghe-da',
  'mai-cho', 'tram-xe-buyt', 'mai-ben-tau']);

// n hồ sơ không trùng tên, không trùng bộ (tóc, áo, quần, dép, nón); dùng cho người câu giả ở mọi map
// cần của người câu giả: phần lớn cần tre, thỉnh thoảng cần xịn hoặc skin cho đời
const CAN_NGUOI_GIA = [['can-tre', 60], ['can-may', 18], ['can-nam-cham', 8], ['skin-can-neon', 8], ['skin-can-xuong-kraken', 4], ['can-khuong-tu-nha', 2]];
function chonCan(rng) {
  let r = rng() * CAN_NGUOI_GIA.reduce((t, [, w]) => t + w, 0);
  for (const [id, w] of CAN_NGUOI_GIA) if ((r -= w) < 0) return id;
  return 'can-tre';
}
function taoHoSoNguoi(n, rng) {
  const chon = (ds) => ds[Math.floor(rng() * ds.length)];
  const bo = doNguoi();
  const tongBo = Object.values(bo).reduce((s, ds) => s * ds.length, 1);
  const daTen = new Set();
  const daBo = new Set();
  const ra = [];
  for (let i = 0; i < n; i++) {
    let ten;
    do ten = `${chon(HO_NGUOI)} ${chon(TEN_RIENG)}_${chon(QUE_NGUOI)}`; while ((daTen.has(ten) || TEN_NPC.has(ten.split('_')[0])) && daTen.size < 2000);
    daTen.add(ten);
    let tp;
    do tp = Object.fromEntries(Object.entries(bo).map(([o, ds]) => [o, chon(ds)])); while (daBo.has(JSON.stringify(tp)) && daBo.size < tongBo);
    daBo.add(JSON.stringify(tp));
    ra.push({ ten, danhHieu: chon(DANH_HIEU), tp, kieuCan: chonCan(rng) });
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

// ---------- nhãn tên trên đầu ----------
const lopNhan = $('#nhan-canh');
const lopCanh = $('#the-gioi');
// tên NPC dùng cho nhãn: người câu giả không trùng tên NPC (vd "Bé Bin_BếnTre" cạnh NPC Bé Bin)
const TEN_NPC = new Set(Object.values(NPC).map((n) => n.ten));
function taoTen(ten, danhHieu, lop = '') {
  const el = document.createElement('div');
  el.className = `ten-nv ${lop}`;
  el.innerHTML = `<span class="chu-ten">${ten}</span>${danhHieu ? `<small>${danhHieu}</small>` : ''}`;
  return el;
}

// ---------- cảnh ----------
let cauCa = null;
let choiChung = null; // chơi nhiều người (choi-chung.js), dựng sau cảnh và vòng câu
let suKien = null; // sự kiện theo map (su-kien.js), dựng sau choiChung
let caTo = null; // bảng cá to nhất hôm nay (ca-to.js)
let beCa = null; // bể cá trưng bày (be-ca.js), dựng ngay sau khi nối GUI
let cauCung = null; // "Câu cùng bạn" (cau-cung.js), dựng sau choiChung
let sanSangHtml = false; // các phần tử HTML theo cảnh dựng ở cuối file; ticker chạy trước đó thì bỏ qua
let tChuyenNhanh = -1e9;
const canh = await taoCanh({
  san: $('#san'),
  lopNhan,
  phu: $('#phu'),
  maps: DUONG.maps,
  vatCu: DUONG.vatCu,
  rig: DUONG.rig,
  gocCa: DUONG.anhCa,
  hoSoNpc: (id) => NPC[id],
  tenMap: (id) => TEN_MAP[id] || id,
  goc: S.caiDat.gocNhin,
  ghiLoi,
  heSoNhan: () => k,
  coDieuKhien: () => !dangXoayDoc && !G.dangMo() && document.activeElement?.id !== 'chat-vao',
  taoNhanNpc: (n) => (n.laNpc ? taoTen(n.ten || n.id, '', 'npc') : taoTen(n.ten, n.danhHieu)),
  themNguoi: (M, def) => (M.o ? chonNguoiGiaO(M, def) : chonNguoiGia(M, def)),
  capNhatNguoi: (n, dt, thay) => (n.that ? choiChung.capNhatNguoi(n, dt, thay) : cauCa.capNhatNguoi(n, dt, thay)),
  tuCapNhatNv: true,
  khiCapNhat: (dt) => {
    nv.kieuCan = kieuCanTu(S.can, S.skin); // cần hoặc skin đang dùng quyết định hình cần trên tay
    cauCa.capNhat(dt);
    choiChung?.capNhat(dt);
    if (cauCa.dangCau()) S.giayCau = (S.giayCau || 0) + dt;
  },
  khiVeMin: (min, ds) => {
    cauCa?.dsMin(min, ds); // dây, phao ở lớp mịn sau khi cần của mọi người đã đặt
    choiChung?.dsMin(min, ds);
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
    if (choiChung?.bamNguoi(n)) return true;
    if (!n.laNpc || !NPC[n.id]) return false;
    diToiNpc(n, () => G.mo('npc', { npc: n.id }));
    return true;
  },
  khiChuyen: (pha, den) => {
    xeBuyt(pha, den);
    choiChung?.khiChuyen(pha, den);
  },
});
const { nv, rig } = canh;
xomCau.canh = canh;
tickerGame = canh.app.ticker;
if (dangXoayDoc) tickerGame.stop();

// ---------- cá: bảng loài theo map, ảnh trong cảnh ----------
S.gio = S.gio.filter((c) => G.loai(c.id)); // bỏ món không còn trong bảng loài (bản lưu cũ)
// Loài ra ở chỗ phao: loài của map có ảnh trong cảnh (`ca` của rig.json; thiếu thì báo một lần trong console và chưa cho ra),
// lọc theo loại nước bằng luat-cau.js loaiTaiCho (chỗ không con nào thì lùi về rác của map, rồi mọi con của map), rồi chonLoai
// chọn theo bậc với mồi, cần đang dùng và quăng đẹp. Map không có loài nào thì null (cau-ca.js báo chỗ này chưa có cá).
// Người câu giả coi như dùng Cần Tre với mồi đầu bảng (giun).
let epCaTiep = null;
const canDung = () => {
  const can = G.CAN.find((c) => c.id === S.can) || G.CAN[0];
  return chiSoCan(can, G.capCanCua(can.id));
};
const moiDung = () => (S.soMoi[S.moi] > 0 ? VP.moi.find((m) => m.id === S.moi) : null);
const CAN_NGUOI_GIA_CHI_SO = chiSoCan(G.CAN[0]);
const daBaoThieuAnh = new Set();
function coAnhCa(l) {
  if (rig.ca[l.id]) return true;
  if (!daBaoThieuAnh.has(l.id)) {
    daBaoThieuAnh.add(l.id);
    console.warn(`[xomCau] ${l.id} chưa có ảnh trong cảnh (mục ca của rig.json), chưa cho ra khi câu`);
  }
  return false;
}
// Sự kiện theo map (su-kien.js): loài chỉ ra trong sự kiện bị bỏ ngoài lúc đó, loài được sự kiện nhân thì gắn heSo (chonLoai).
function chonCa(mapId, nuocId, { gia = false, dep = false, phao = null } = {}) {
  if (!gia && epCaTiep) {
    const id = epCaTiep;
    epCaTiep = null;
    if (G.loai(id) && rig.ca[id]) return id;
  }
  const coAnh = G.LOAI.filter((l) => l.vung === mapId && coAnhCa(l));
  const theoMap = suKien ? suKien.locLoai(mapId, coAnh, phao) : coAnh;
  return chonLoai(loaiTaiCho(theoMap, nuocId), gia ? { moi: VP.moi[0], can: CAN_NGUOI_GIA_CHI_SO } : { moi: moiDung(), can: canDung(), dep });
}
// Độ khó kéo của loài (`keo` trong sinh-vat/du-lieu.json); loài mới chưa khai thì mượn con đầu tiên cùng bậc có `keo`.
const daBaoThieuKeo = new Set();
function doKho(id) {
  const l = G.loai(id);
  if (l.keo) return { hiem: l.hiem, keo: l.keo };
  if (!daBaoThieuKeo.has(id)) {
    daBaoThieuKeo.add(id);
    console.warn(`[xomCau] ${id} chưa có "keo" trong sinh-vat/du-lieu.json, tạm mượn độ khó của loài cùng bậc`);
  }
  return { hiem: l.hiem, keo: (G.LOAI.find((x) => x.hiem === l.hiem && x.keo) || G.LOAI.find((x) => x.keo)).keo };
}
// Cá trong cảnh (diễn viên mềm, sinh-vat/anh/canh/): ảnh độ phân giải cao, co về đúng rộng `rig.ca[id].rong` px thế giới theo
// đơn vị của map (canh.tl()), lọc tuyến tính có mipmap (rig-nhan-vat.js taiRig).
function texCa(id) {
  const l = G.loai(id);
  const tex = rig.anhCa(id);
  return { tex, ten: l.ten, cm: l.cm, k: (rig.ca[id].rong * canh.tl()) / tex.width };
}

// ---------- câu cá ----------
// Móc đổi bước câu (hợp đồng tai-lieu/quy-trinh-agent/dot-cai-thien-1.md): việc khác đăng ký bằng xomCau.ngheCau(f), f(buoc,
// thongTin) chạy mỗi lần người chơi đổi bước; xomCau.nhatKyCau giữ 40 lần đổi bước gần nhất để kiểm tra tự động.
const ngheCau = new Set();
const nhatKyCau = [];
cauCa = taoCauCa(canh, {
  chonCa,
  doKho,
  canDung,
  moiDung,
  texCa,
  heSoCho: (id, phao) => (suKien?.heSoCho(id, phao) ?? 1) * (cauCung?.heSo() ?? 1),
  lyDoKhongCau: () => {
    if (!S.canCo.has(S.can)) return `Chưa có cần câu. Ra gặp <b>${NPC[NV.CHUOI.find((v) => v.thuong?.can)?.npc]?.ten || 'Ông Ba'}</b> nhận cần nha!`;
    return S.gio.length >= S.gioToiDa ? 'Giỏ đầy rồi! Ra chợ bán bớt nha.' : null;
  },
  matMoi: () => {
    if (S.soMoi[S.moi] > 0) S.soMoi[S.moi] -= 1;
    G.capNhatHud();
  },
  khiDoiBuoc: (buoc, thongTin) => {
    nhatKyCau.push({ buoc, ...thongTin, tGhi: performance.now() });
    if (nhatKyCau.length > 40) nhatKyCau.shift();
    for (const f of ngheCau) f(buoc, thongTin);
  },
  thongBao: (chu) => thongBao(chu),
  chuBay: (x, y, html, lop) => chuBay(x, y, html, lop),
  khiDuoc: (id, cm) => {
    DH.demCau({ suKien: dangSuKien(), cungBan: (choiChung?.soNguoiThat() || 0) > 0 }); // danh hiệu câu trong sự kiện, câu cùng bạn
    const kq = G.khiCauDuoc(id, cm);
    if (!kq.moKetQua) G.baoCa(id, cm);
    G.themTin('toi', `<b>Bạn</b> vừa câu được ${tenCa(id, cm)}${kq.kyLuc ? ' · <b>kỷ lục mới!</b>' : ''}`, { hiem: kq.l.hiem });
    if (kq.lenCap) setTimeout(() => chuHud(`Lên <b>Cấp ${S.cap}</b> rồi!`), 400);
    if (LOA_DOC.includes(kq.l.hiem)) G.docLoa(`<b>${S.ten}</b> vừa câu được <b>${kq.l.ten}</b>${cm ? ` ${cm} cm` : ''} ở ${tenMap()}, cả xóm ra xem!`, { khoe: { ca: id } });
    NV.su('cauDuoc', { id, hiem: kq.l.hiem, nuoc: cauCa.cau.nuoc, map: canh.T.M?.id, kyLuc: kq.kyLuc, lanDau: kq.lanDau });
    suKien?.khiToiDuoc(id, cm, cauCa.cau.nuoc); // thi câu
    caTo?.khiDuoc(id, cm, canh.T.M?.id); // bảng cá to nhất hôm nay
    luuNgay();
    return kq;
  },
  moKetQua: (kq) => {
    if (!G.dangMo()) G.mo('ket-qua', { id: kq.id, cm: kq.cm, lanDau: kq.lanDau, kyLuc: kq.kyLuc });
  },
  baoCa: (kq) => G.baoCa(kq.id, kq.cm),
  // người câu giả: bảng tin chỉ hiện cá từ Hiếm trở lên (G.themTin lọc), loa chỉ đọc cá Huyền Thoại trở lên
  khiNguoiDuoc: (n, id, cm) => {
    const l = G.loai(id);
    G.themTin('nguoiGia', `<b>${n.ten}</b> vừa câu được ${tenCa(id, cm)}`, { hiem: l.hiem });
    if (LOA_DOC.includes(l.hiem)) G.docLoa(`<b>${n.ten}</b> vừa câu được <b>${l.ten}</b>${cm ? ` ${cm} cm` : ''} ở ${tenMap()}!`, { khoe: { ca: id } });
    suKien?.khiNguoiGiaDuoc(n, id, cm);
  },
});
xomCau.cauCa = cauCa;

// ---------- bảng tin (G.themTin), loa phường (G.docLoa, G.docTinMap), chữ bay ----------
// Loa chỉ đọc cá Huyền Thoại trở lên: cá Quý ra khoảng mỗi 14 phút mỗi người, phòng 25 người là gần 2 con mỗi phút, đọc hết thì
// loa thành ồn (tai-lieu/tham-khao/game-cau-ca/bao-cao.md mục 0.3 và 8); cá Quý vẫn có chữ bay và bảng tin.
const LOA_DOC = ['huyen-thoai', 'than-thoai'];
// map đang đứng có sự kiện đang diễn ra (su-kien.js; lịch ở choi-chung/du-lieu.json `suKien`)
const dangSuKien = () => {
  const sk = choiChung?.duLieu.suKien?.find((s) => s.map === canh.T.M?.id);
  return !!(sk && suKien?.trangThai(sk.id)?.dang);
};
const tenCa = (id, cm) => {
  const c = G.loai(id);
  return `<span class="ca" style="${G.mauHiem(c.hiem)}">${c.ten}</span>${cm ? ` ${cm} cm` : ''} (${HIEM[c.hiem]})`;
};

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
// chữ báo giữa màn (mua bán, lên cấp, xong việc); chữ báo đến gần nhau thì xếp chồng xuống dưới để không đè chữ
function chuHud(html) {
  const el = document.createElement('div');
  el.className = 'chu-bay';
  el.innerHTML = html;
  const dangBay = gui.querySelectorAll(':scope > .chu-bay').length;
  el.style.left = `${gui.clientWidth / 2}px`;
  el.style.top = `${(G.dangMo() ? 90 : gui.clientHeight * 0.3) + dangBay * 30}px`;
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
// Nút Chợ (phím H) và nút "ra chợ" trong hộp thoại: ra NPC trong map bán thẻ cần mở (`t.tab`, mặc định thu mua cá `ban`;
// không ai thu mua thì NPC bán gì cũng được).
function moCho(t = {}) {
  const ds = canh.T.M?.npcs.filter((x) => x.laNpc && G.npcBan(x.id)) || [];
  const n = ds.find((x) => G.npcBan(x.id, t.tab || 'ban')) || ds[0];
  if (!n) {
    G.dong();
    thongBao('Map này chưa có ai bán hàng. Mở <b>Bản đồ</b> để đi nhanh tới Bến Ông Ba.');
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
  canh.batDauChuyen({ map: id, nhanh: true });
}
function khiDoiMap(M) {
  cauCa?.donMap(M);
  for (const [ai, el] of loiNoi) if (ai !== nv) { el.remove(); loiNoi.delete(ai); }
  S.map = M.id;
  S.mapDaDen.add(M.id);
  DH.xet(); // danh hiệu Dân Khắp Xóm
  $('#ten-map').textContent = M.def.ten || M.id;
  $('#so-nguoi').textContent = `${M.npcs.filter((n) => n.gia).length + 1} người câu`;
  choiChung?.khiDoiMap(M); // vào phòng của map mới, bớt người câu giả khi có người thật
  amThanh.datMap(M.id);
  if (daVao) {
    thongBao(`<b>${M.def.ten}</b> · ${M.def.moTa || G.VUNG.find((v) => v.id === M.id)?.mo || ''}`);
    setTimeout(() => S.map === M.id && G.docTinMap(), 3000); // loa đọc tin của map vừa tới (mỗi tin một lần mỗi phiên)
    G.capNhatViec();
    luuNgay();
  }
}

// ---------- màn xe buýt khi chuyển map (canh.js gọi khiChuyen) ----------
// Ảnh và số đo ở gui/anh/chuyen-map/chuyen-map.json. Nền là cảnh pixel: lớp xa trên lớp gần, cả hai lặp ngang và trôi sang
// trái (tocDo ô mỗi giây, mỗi bước đúng 1 pixel), phóng nguyên lần n px thiết bị mỗi ô, n như cỡ pixel thế giới ở góc nhìn
// Vừa (map/README.md mục 1), nhỏ lại nếu cảnh cao quá 60% màn hoặc xe rộng quá 95% màn. Xe buýt là diễn viên mềm (lọc
// mịn): thân ảnh độ phân giải cao (tiLeAnh px thế giới mỗi px ảnh) đứng giữa màn, nhún `nhun` px ảnh ở khung 2, 4 (fps của
// `khung`), hai bánh (ảnh bánh riêng) quay tại tâm theo chiều kim đồng hồ, góc = quãng đường lớp gần trôi / bán kính; đáy
// bánh (neo) trên hàng matDuong của lớp gần. Trên là trời, dưới là mặt đường (màu hàng trên cùng, dưới cùng của hai lớp).
// Chữ ở .xe-chu zoom theo cỡ GUI (như #chu-thich), chép biến viền chữ --tv* của #gui.
const phu = $('#phu');
const XE = await fetch(DUONG.chuyenMap).then((r) => (r.ok ? r.json() : Promise.reject(new Error(r.status)))).catch((e) => {
  ghiLoi(`màn xe buýt: ${e?.message || e}`);
  return null;
});
const anhXe = (f) => new URL(f, DUONG.goc).href;
if (XE) for (const f of [XE.nenXa.file, XE.nenGan.file, XE.xeBuyt.than.file, XE.xeBuyt.banh.file]) new Image().src = anhXe(f); // tải sẵn
const MEO_XE = [
  'Mẹo: phao nhấp nhấp là cá đang rỉa, chìm hẳn mới giật.',
  'Mẹo: mỗi loại nước có cá riêng, đứng câu chỗ khác là ra cá khác.',
  'Mẹo: giữ nút kéo vừa phải, buông ra là cá kéo ngược lại đó.',
  'Mẹo: hết mồi vẫn câu được, nhưng chỉ ra rác với cá Thường.',
  'Mẹo: bấm vào NPC để nói chuyện, ai bán hàng thì có nút Xem hàng.',
  'Mẹo: mỗi ngày xóm có 3 việc nhỏ, mở Việc để coi và nhận thưởng.',
  'Mẹo: map đã tới thì mở Bản đồ để đi nhanh, khỏi đi bộ.',
];
function canhXe() {
  if (!XE) return '';
  const { nenXa: xa, nenGan: gan, xeBuyt: xe } = XE;
  const dpr = window.devicePixelRatio || 1;
  const W = window.innerWidth * dpr, H = window.innerHeight * dpr;
  const cao = xa.h + gan.h;
  const n = Math.max(1, Math.min(Math.round(Math.min(W / KHUNG_O.w, H / KHUNG_O.h)), Math.floor((H * 0.6) / cao), Math.floor((W * 0.95) / xe.o[0])));
  const u = (v) => `${(v * n) / dpr}px`; // ô (pixel nghệ thuật của nền) sang px CSS
  const lop = (l, top) => `<div class="lop-xe" style="top:${u(top)};height:${u(l.h)};background-image:url(${anhXe(l.file)});background-size:${u(l.w)} ${u(l.h)};--dai:${u(l.w)};animation-duration:${l.w / l.tocDo}s;animation-timing-function:steps(${l.w})"></div>`;
  const a = (v) => (v * xe.tiLeAnh) / PX_O; // px ảnh xe sang ô
  const trai = W / 2 / n - a(xe.neo[0]); // ô, mép trái thân xe
  const tren = xa.h + gan.matDuong - a(xe.neo[1]);
  const r = a(xe.banh.banKinh);
  const vongGiay = (2 * Math.PI * r) / gan.tocDo; // giây mỗi vòng bánh: chu vi bánh / tốc độ mặt đường (ô)
  const banh = xe.banh.tam.map(([x, y]) => `<div class="banh-xe" style="left:${u(trai + a(x) - r)};top:${u(tren + a(y) - r)};width:${u(2 * r)};height:${u(2 * r)};background-image:url(${anhXe(xe.banh.file)});animation-duration:${vongGiay}s"></div>`).join('');
  return `<div class="canh-xe" style="height:${u(cao)}">${lop(xa, 0)}${lop(gan, xa.h)}
    <div class="than-xe" style="left:${u(trai)};top:${u(tren)};width:${u(a(xe.than.anh[0]))};height:${u(a(xe.than.anh[1]))};background-image:url(${anhXe(xe.than.file)});--nhun:${u(-a(xe.nhun))};animation-duration:${xe.khung.so / xe.khung.fps}s"></div>${banh}</div>`;
}
function xeBuyt(pha, den) {
  if (pha === 'xong') {
    phu.classList.remove('chay');
    phu.replaceChildren();
    return;
  }
  const ten = G.VUNG.find((v) => v.id === den.map)?.ten || TEN_MAP[den.map] || den.map;
  // vài loài của map đích người chơi đã mở trong sổ cá, chưa mở con nào thì một mẹo
  const ca = G.LOAI.filter((l) => l.vung === den.map && l.hiem !== 'rac' && S.daMo.has(l.id)).sort(() => Math.random() - 0.5).slice(0, 3);
  const dong = ca.length && Math.random() < 0.5 ? `Cá ở đây: <b>${ca.map((l) => l.ten).join(', ')}</b>` : chon1(MEO_XE);
  for (const bien of ['--d', '--w1', '--tv1', '--tv1b', '--tv2b']) phu.style.setProperty(bien, gui.style.getPropertyValue(bien));
  phu.innerHTML = `<div class="xe-chu tren" style="zoom:${k}"><p class="tx-lon">Đang tới ${ten}...</p></div>
    ${canhXe()}
    <div class="xe-chu duoi" style="zoom:${k}"><p class="meo-xe k-toi">${dong}</p></div>`;
  phu.classList.add('chay');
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
  amThanh.datCaiDat(cd);
  can_luu = true;
}
function vaoGame() {
  gui.classList.remove('o-chao');
  G.roiChao();
  daVao = true;
  S.mapDaDen.add(canh.T.M.id);
  DH.batDau(); // danh hiệu: bắt đầu xét (màn chào chưa tính)
  luuNgay();
  setTimeout(() => G.docTinMap(), 1500);
  const b = NV.buocHienTai();
  if (b) G.themTin('heThong', `Chào <b>${S.ten}</b>! ${b.v.moTa}`);
  G.capNhatViec();
  choiChung?.batDau(); // nối mạng, vào phòng của map đang đứng (link mời thì đúng phòng trong link)
}
// Nhiệm vụ (nhiem-vu.js): báo tiến độ lên khung theo dõi, xong bước người mới (thưởng, lời NPC trên đầu và ở bảng tin), xong
// việc ngày, ngày mới. Bản lưu có từ trước khi có chuỗi người mới (không có khoá nguoiMoi) thì coi như đã xong chuỗi.
function baoViec(kieu, du = {}) {
  G.capNhatViec();
  can_luu = true;
  if (kieu === 'buoc') {
    chuHud(`Xong: <b>${du.v.ten}</b>${du.tom ? ` · ${du.tom}` : ''}`);
    amThanh.phat('duoc');
    if (du.v.xong) {
      const n = canh.T.M?.npcs.find((x) => x.id === du.v.npc);
      if (n) noi(n, du.v.xong.replace(/<[^>]+>/g, ''));
      G.themTin('heThong', `<b>${NPC[du.v.npc]?.ten}:</b> ${du.v.xong}`);
    }
    luuNgay();
  } else if (kieu === 'viecXong') {
    G.themTin('heThong', `Xong việc <b>${du.v.ten}</b>! Mở <b>Việc</b> để nhận thưởng.`);
    amThanh.phat('tin');
  } else if (kieu === 'ngayMoi') {
    G.docLoa('Alo alo! Hôm nay xóm có <b>3 việc mới</b>, bà con mở <b>Việc</b> coi nha.', { map: 'chung' });
  }
}
amThanh.datCaiDat(S.caiDat);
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
    thongTinChao: () => `${tenMap() || 'Bến Ông Ba'} · ${canh.T.M ? canh.T.M.npcs.filter((n) => (n.gia || n.that) && !n.an).length + 1 : 1} người đang câu`,
    loiMoi: () => linkMoi, // màn chào: link mời lúc mở game { map, so, ten } hoặc null
    // thẻ khoe: link mời vào phòng đang ở (chơi chung không dựng được thì link chỉ map)
    linkMoi: () => choiChung?.linkMoi() || { link: taoLinkMoi({ map: canh.T.M?.id || S.map, ten: S.ten }), map: canh.T.M?.id || S.map, so: null },
    choiLai: () => {
      daVao = false;
      localStorage.removeItem(KHOA_LUU);
      location.reload();
    },
    khiDoi: () => { can_luu = true; },
    khiDoiMan: (ten) => {
      $('#chu-thich').hidden = true;
      if (ten === 'chao') gui.classList.add('o-chao');
      if (ten === 'ban-do') choiChung?.moBanDo();
      if (ten === 'ho-so') caTo?.veBang();
      beCa?.khiDoiMan(ten);
    },
  },
});
// ket nhiệm vụ có thể báo ngayMoi ngay khi nạp bản lưu hôm trước; GUI phải có móc trước đó.
NV.ket({ S, bao: baoViec, thuong: G.nhanThuong, banLuuCu: !!luu && !('nguoiMoi' in luu) });
// tủ đồ, mặt: mặc đúng bộ đã lưu
if (!S.trangPhuc) S.trangPhuc = { ...rig.macDinh[S.gioi] };
nv.datTrangPhuc(S.trangPhuc);
if (S.mat) nv.datMat(S.mat);
// màn chào đổi nam/nữ: lắng nghe để mặc lại đồ mặc định (gui-man.js đặt S.trangPhuc)
G.capNhatHud();
beCa = taoBeCa({ G, S, VP, rig, chuHud, luuNgay });

// ---------- chơi nhiều người (choi-chung.js, mang.js): link mời ?phong=<map>-<số> mở thẳng map đó ----------
const linkMoi = docLinkMoi(query, (id) => !!DUONG.maps[id]);
// Dữ liệu mạng không nằm trên đường mở cảnh: request đứng chờ không được giữ màn tải.
// Nếu người chơi vào trước khi dữ liệu về, nối vào phòng của map hiện tại sau khi dựng xong.
async function khoiDongChoiChung() {
  choiChung = await taoChoiChung({
    canh, cauCa, G, S, nv, query, linkMoi, gui, lopCanh, khopPixel, taoTen, noi, chuBay, thongBao, texCa, tenCa, tenMap, beCa,
    heSo: () => k,
    ngheCau: (f) => ngheCau.add(f),
  });
  xomCau.choiChung = choiChung;
  // sự kiện theo map, bảng cá to nhất hôm nay và thưởng câu cùng bạn
  suKien = taoSuKien({
    D: choiChung.duLieu, G, S, canh, query, thongBao, chuBay, chuHud, khopPixel, amThanh, luuNgay,
    daVao: () => daVao, soNguoiThat: () => choiChung.soNguoiThat(), guiSuKien: (m) => choiChung.guiSuKien(m),
  });
  choiChung.ketSuKien(suKien);
  caTo = taoCaTo({ mang: choiChung.mang, G, S, canh });
  cauCung = taoCauCung({
    D: choiChung.duLieu, canh, nv, nguoiThat: () => choiChung.nguoiThat(), dangCau: () => cauCa.cau.buoc !== 'khong', daVao: () => daVao,
  });
  Object.assign(xomCau, { suKien, caTo, cauCung });
  if (daVao) choiChung.batDau();
}
xomCau.beCa = beCa;
khoiDongChoiChung().catch((e) => ghiLoi(`chơi chung: ${e?.message || e}`));

// ---------- vào map ----------
const mapDau = linkMoi?.map || (luu && S.map ? S.map : 'ben-ong-ba');
// toạ độ lưu chỉ hợp với đúng hệ của map: map lưới ô cần kieu 'o' (bản lưu cũ có toạ độ px của Bến Ông Ba cũ thì về spawn)
const viLuu = luu && S.viTri && mapDau === S.map && (canh.laMapO(mapDau) ? S.viTri.kieu === 'o' : !S.viTri.kieu) ? S.viTri : null;
if (luu && S.ten) {
  // người chơi cũ: vào thẳng map đã lưu bằng màn xe buýt (thay màn đang tải)
  $('#dang-tai').remove();
  await canh.batDauChuyen(viLuu ? { map: mapDau, vao: viLuu } : { map: mapDau }, true);
  vaoGame();
  thongBao(linkMoi?.ten ? `<b>${linkMoi.ten}</b> mời bạn câu ở <b>${tenMap()}</b>, đang vào phòng...` : `Chào mừng quay lại, <b>${S.ten}</b>!`);
} else {
  await canh.napMap(mapDau, viLuu, null).catch(async (e) => {
    ghiLoi(`nạp map ${mapDau}: ${e?.message || e}`);
    await canh.napMap('ben-ong-ba', null, null);
  });
  $('#dang-tai').remove();
  G.mo('chao');
}

// ---------- điều khiển ----------
const PHIM_MO = { KeyB: 'gio-ca', KeyR: 'can-cau', KeyT: 'tu-do', KeyF: 'so-ca', KeyH: 'cho', KeyM: 'ban-do', KeyN: 'nhiem-vu', KeyL: 'loa-phuong', KeyP: 'ho-so' };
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
  if (choiChung?.phim(e)) return; // phím 1-6 biểu cảm; Esc đóng thẻ người, bảng biểu cảm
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
    if (!e.repeat) hoc('di');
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
  if (choiChung) choiChung.chat(v); // lọc, giới hạn tốc độ, gửi cả phòng, bóng nói, bảng tin
  else {
    G.themTin('toi', `<b>${S.ten}:</b> ${v.replace(/</g, '&lt;')}`);
    noi(nv, v);
  }
});
// chú thích khi rê chuột (zoom cùng hệ số k nên toạ độ chia k)
document.addEventListener('pointerover', (e) => {
  const el = e.target.closest('[data-chu-thich]');
  if (!el || e.pointerType === 'touch') return;
  const r = el.getBoundingClientRect();
  chuThich.innerHTML = el.dataset.chuThich;
  chuThich.style.left = `${(r.left + r.width / 2) / k}px`;
  chuThich.style.top = `${r.top / k}px`;
  chuThich.hidden = false;
});
document.addEventListener('pointerout', (e) => {
  const el = e.target.closest('[data-chu-thich]');
  if (el && !el.contains(e.relatedTarget)) chuThich.hidden = true;
});
// bấm, chạm lên cảnh là đã biết cách đi (gợi ý "bấm đường để đi" thôi hiện)
canh.app.canvas.addEventListener('click', () => {
  if (daVao && !G.dangMo()) hoc('di');
});
document.addEventListener('pointerdown', (e) => {
  if (!e.target.closest('#bang-moi, #nut-moi, .tui-tien')) $('#bang-moi').hidden = true;
  // tiếng bấm cho nút GUI (nút câu có tiếng riêng của vòng câu)
  const b = e.target.closest('#gui button');
  if (b && b.id !== 'nut' && !b.disabled) amThanh.phat('bam');
});

// người câu giả không bao giờ chat (chat là của người chơi thật, choi-chung.js); loa đọc tin mới của map khoảng 4 phút một lần
// nếu còn tin chưa đọc; qua 0 giờ thì đổi việc ngày (nhiem-vu.js kiemNgay báo 'ngayMoi')
setInterval(() => {
  if (!daVao || document.hidden || dangXoayDoc || G.dangMo()) return;
  G.docTinMap();
}, 240000);
setInterval(() => {
  if (daVao && NV.kiemNgay()) G.capNhatViec();
}, 30000);

// ---------- HTML theo cảnh mỗi khung ----------
const bongBong = document.createElement('div');
bongBong.className = 'cham-than';
bongBong.textContent = '!';
bongBong.hidden = true;
// thước lực lúc lấy đà và bảng kéo lúc cá cắn câu (gui-cau.js)
const guiCau = taoGuiCau(lopCanh);
const theToi = taoTen(S.ten, S.danhHieu, 'toi');
lopCanh.append(theToi, bongBong);
const goiY = $('#goi-y');
const NHAN_NUT = { khong: 'Câu', nap: 'Thả tay', quang: 'Chờ...', cho: 'Chờ...', can: 'Giật!', keo: 'Cuộn', len: 'Dính!', khoe: 'Dính!', dut: 'Đứt dây', song: 'Sổng mất' };
const cham = window.matchMedia('(pointer: coarse)').matches;
// Gợi ý dưới trái: đúng thiết bị (chạm hay phím), không nhắc tên NPC hay kiểu nước của map nào. Mỗi gợi ý tắt hẳn khi người chơi
// đã làm được việc đó đủ số lần (S.daBiet, lưu: di khi tự đi, quang khi quăng, giat khi giật trúng, keo khi kéo cá lên), nên người
// chơi quen thì dòng gợi ý trống; đứt dây, sổng cá vẫn nhắc vì là lời rút kinh nghiệm.
const GOI_Y = {
  di: cham ? '<b>Chạm đường</b> để đi tới đó' : '<b>WASD</b>, phím mũi tên hoặc <b>bấm đường</b> để đi',
  xaNuoc: cham ? '<b>Lại gần mép nước</b> để câu · <b>chạm mặt nước</b> để tự ra mép nước' : '<b>Lại gần mép nước</b> để câu · <b>bấm mặt nước</b> để tự ra mép nước',
  khong: cham ? 'Gần nước rồi: <b>giữ nút Câu</b> lấy đà, thả để quăng · chạm mặt nước để quăng tới đó' : 'Gần nước rồi: <b>giữ Space</b> hoặc nút tròn lấy đà, thả để quăng · <b>bấm mặt nước</b> để quăng tới đó',
  nap: 'Thả tay khi vệt lực vào <b>vạch vàng</b>: quăng đẹp, cá cắn sớm, dễ ra cá xịn',
  quang: 'Phao đang bay...',
  cho: 'Phao nhấp là cá đang rỉa, <b>đừng giật</b>. Chờ phao <b>chìm hẳn</b> rồi giật!',
  can: cham ? '<b>Cá cắn!</b> Chạm nút tròn để giật ngay!' : '<b>Cá cắn!</b> Bấm <b>Space</b> hoặc nút tròn để giật ngay!',
  keo: cham ? '<b>Giữ nút tròn</b> để cuộn, <b>nhả</b> khi cá giãy hay dây đỏ · nhả lâu dây chùng thì cá sổng' : '<b>Giữ Space</b> hoặc nút tròn để cuộn, <b>nhả</b> khi cá giãy hay dây đỏ · nhả lâu dây chùng thì cá sổng',
  len: 'Dính rồi! Cá tự vào <b>giỏ</b>.',
  khoe: 'Dính rồi! Cá tự vào <b>giỏ</b>.',
  dut: 'Đứt dây, mất mồi rồi. Lần sau thấy dây đỏ thì <b>nhả tay</b> nha.',
  song: 'Cá sổng rồi. Đừng để <b>dây chùng</b> lâu quá.',
};
const BIET = { di: 1, quang: 3, giat: 3, keo: 3 }; // số lần làm được thì thôi nhắc
const BUOC_BIET = { nap: 'quang', quang: 'quang', cho: 'giat', can: 'giat', keo: 'keo', len: 'keo', khoe: 'keo' };
const biet = (viec) => (S.daBiet[viec] || 0) >= BIET[viec];
const hoc = (viec) => { S.daBiet[viec] = (S.daBiet[viec] || 0) + 1; };
ngheCau.add((buoc) => {
  if (buoc === 'quang') hoc('quang');
  else if (buoc === 'keo') hoc('giat');
  else if (buoc === 'len') hoc('keo');
  if (buoc === 'keo') NV.su('buoc', { buoc });
});
function goiYHienTai(buoc, gan) {
  if (!daVao) return '';
  if (buoc === 'khong') {
    if (!biet('di')) return GOI_Y.di;
    if (!S.canCo.has(S.can) || biet('quang')) return ''; // chưa có cần: khung Việc và mũi tên dẫn đi nhận cần
    return gan ? GOI_Y.khong : GOI_Y.xaNuoc;
  }
  const viec = BUOC_BIET[buoc];
  return viec && biet(viec) ? '' : GOI_Y[buoc] || '';
}
const datChu = (el, html) => {
  if (el._html !== html) {
    el._html = html;
    el.innerHTML = html;
  }
};
function datCho(el, x, y) {
  canh.datNhanMan(el, x, y);
}
// Bảng kéo: trên đầu (lời nhắc trên khung); quay lên (phao, dây ở phía trên đầu) thì dưới chân (lời nhắc dưới khung), để không
// che mặt nước chỗ phao. Người đứng sát mép màn thì bảng lệch vào trong, chừa tai thỏ.
function datBangKeo(el, tren) {
  const duoi = nv.huong === 'len';
  el.classList.toggle('duoi', duoi);
  if (!el._dn) canh.datNhanMan(el, 0, 0);
  const dpr = window.devicePixelRatio || 1;
  const w = (el._dn?.w || 0) / dpr;
  const h = (el._dn?.h || 0) / dpr;
  const le = 56;
  const x = Math.max(le + w / 2, Math.min(window.innerWidth - le - w / 2, tren.x));
  const y = duoi ? canh.raManHinh(nv.x, nv.y).y + 8 * k + h : tren.y - 8 * k;
  datCho(el, x, y);
}
function veHtml() {
  if (!canh.T.M) return;
  const buoc = cauCa.cau.buoc;
  const d = nv.dinhDau(canh.lopY);
  const tren = canh.raManHinh(d.x, d.y);
  bongBong.hidden = buoc !== 'can';
  if (!bongBong.hidden) {
    // cá Hiếm trở lên: dấu "!" đổi màu theo bậc (gui-cau.css), báo trước con xịn để người chơi tập trung
    bongBong.dataset.hiem = cauCa.cau.hiem || '';
    datCho(bongBong, tren.x, tren.y - 6 * k);
  }
  // thước lực trên đầu lúc lấy đà; bảng kéo lúc cá cắn câu
  const lucQ = cauCa.lucNap();
  guiCau.veThuoc(lucQ);
  if (lucQ != null) datCho(guiCau.thuoc, tren.x, tren.y - 6 * k);
  const tran = cauCa.tranKeo();
  guiCau.veBang(tran, cauCa.cau.dangGiu);
  if (tran) datBangKeo(guiCau.bang, tren);
  const nhan = NHAN_NUT[buoc];
  if (nut.textContent !== nhan) nut.textContent = nhan;
  nut.classList.toggle('gap', buoc === 'can');
  nut.classList.toggle('keo', buoc === 'keo' || buoc === 'nap');
  nut.classList.toggle('mo', ['quang', 'cho', 'len', 'khoe', 'dut', 'song'].includes(buoc));
  const gan = canh.ganNuoc();
  nut.classList.toggle('xa-nuoc', buoc === 'khong' && !gan);
  datChu(goiY, goiYHienTai(buoc, gan));
  const hienTen = S.caiDat.hienTen && daVao;
  theToi.hidden = !hienTen || ['nap', 'can', 'keo', 'len', 'khoe', 'dut', 'song'].includes(buoc);
  if (!theToi.hidden) {
    datChu(theToi, `<span class="chu-ten">${S.ten}</span>${S.danhHieu ? `<small>${S.danhHieu}</small>` : ''}`);
    datCho(theToi, tren.x, tren.y - 4 * k);
  }
  if (!S.caiDat.hienTen) for (const n of canh.T.M.npcs) n.nhan.hidden = true;
  else veNhanNguoi();
  veMuiTen();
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
  choiChung?.veHtml(); // bóng biểu cảm, thẻ người khác
  if (DEV) veDev();
}

// Nhãn tên trên đầu gọn, không chồng: NPC chỉ hiện tên ("!" khi NPC có việc cho mình ở chuỗi người mới, vai khi lại gần); người
// câu giả chỉ hiện tên khi lại gần, người chơi thật (choi-chung.js) ở xa vẫn hiện; nhãn chồng lên nhãn đã đặt (NPC, tên mình, rồi
// người gần trước) thì ẩn, kể cả người thật đứng chồng lên nhau ở chỗ xuất hiện. Vị trí nhãn lấy từ canh.datNhanMan (el._dn: x, y,
// w, h px thiết bị) vừa đặt trong khung này.
const GAN_TEN = 160; // px thế giới cũ (nhân canh.tl()): người câu giả gần hơn thì hiện tên
const GAN_VAI = 110; // NPC gần hơn thì hiện vai
function veNhanNguoi() {
  const u = canh.tl();
  const ds = [];
  for (const n of canh.T.M.npcs) {
    if (n.nhan.hidden) continue;
    const d = Math.hypot(n.x - nv.x, n.y - nv.y);
    if (n.laNpc) {
      const vai = d < GAN_VAI * u ? NPC[n.id]?.vai : '';
      datChu(n.nhan, `<span class="chu-ten">${n.ten}</span>${NV.coViecVoi(n.id) ? '<span class="cham-npc">!</span>' : ''}${vai ? `<small>${vai}</small>` : ''}`);
    } else if (!n.that && d > GAN_TEN * u) {
      n.nhan.hidden = true;
      continue;
    }
    ds.push({ n, d });
  }
  ds.sort((a, b) => (b.n.laNpc - a.n.laNpc) || a.d - b.d);
  const chong = (a, b) => a.x < b.x + b.w + 2 && b.x < a.x + a.w + 2 && a.y < b.y + b.h + 2 && b.y < a.y + a.h + 2;
  const daDat = [];
  let xetToi = !theToi.hidden && !!theToi._dn;
  for (const { n } of ds) {
    const r = n.nhan._dn;
    if (!r || r.x === undefined) continue;
    // xong nhãn NPC thì tới tên mình: đứng sát NPC (đang nói chuyện, mua bán) thì ẩn tên mình cho nhãn NPC đọc được
    if (!n.laNpc && xetToi) {
      xetToi = false;
      if (daDat.some((o) => chong(o, theToi._dn))) theToi.hidden = true;
      else daDat.push(theToi._dn);
    }
    if (!n.laNpc && daDat.some((o) => chong(o, r))) {
      n.nhan.hidden = true;
      continue;
    }
    daDat.push(r);
  }
  if (xetToi && daDat.some((o) => chong(o, theToi._dn))) theToi.hidden = true;
}

// ---------- mũi tên chỉ đích (chuỗi người mới, nhiem-vu.js dich) ----------
// Ảnh pixel 8 hướng (gui/anh/khung/mui-ten-<hướng>.png, gui_kit.py), vẽ gấp đôi số pixel như nút tròn nên mỗi pixel ảnh là
// n = round(k x DPR) px thiết bị; vị trí làm tròn về px thiết bị nên không nhoè. Đích trong màn: chỉ xuống, nhấp nhô trên đầu
// đích; ngoài màn: nằm ở mép màn (chừa lề HUD) chỉ về phía đích; đích là nút HUD (sổ cá, nút câu, chip bản đồ khi đích ở map
// khác): nằm cạnh nút, chỉ vào nút. Đang mở hộp thoại, đang chuyển map hay đang câu (bước câu cá) thì ẩn.
const muiTen = $('#mui-ten');
const CO_MUI = { xuong: [30, 36], len: [30, 36], trai: [36, 30], phai: [36, 30], 'xuong-phai': [32, 32], 'xuong-trai': [32, 32], 'len-phai': [32, 32], 'len-trai': [32, 32] };
const HUONG_8 = ['phai', 'xuong-phai', 'xuong', 'xuong-trai', 'trai', 'len-trai', 'len', 'len-phai'];
const anhMui = (h) => `${DUONG.goc}gui/anh/khung/mui-ten-${h}.png`;
for (const h of HUONG_8) new Image().src = anhMui(h); // tải sẵn
function dichMuiTen() {
  const d = NV.dich();
  const M = canh.T.M;
  if (!d || !daVao || G.dangMo() || canh.T.chuyen || !M || cauCa.cau.buoc !== 'khong') return null;
  const hud = (el) => ({ el });
  if (d.hud) {
    const el = $(`.luoi-menu [data-mo="${d.hud}"]`);
    return hud(gui.classList.contains('dien-thoai') && !gui.classList.contains('mo-tui') ? $('#nut-tui') : el);
  }
  if (d.map && d.map !== M.id) return hud($('#chip-map'));
  if (d.npc) {
    const n = M.npcs.find((x) => x.id === d.npc);
    if (!n) return hud($('#chip-map'));
    const p = n.nv.dinhDau(canh.lopY);
    return { x: p.x, y: p.y - 14 * canh.tl(), chiDuoi: !n.nhan.hidden };
  }
  if (d.nuoc) {
    if (cauCa.cau.buoc !== 'khong') return null;
    if (canh.ganNuoc()) return hud(nut);
    return { x: d.diem[0], y: d.diem[1] };
  }
  return null;
}
// nút HUD đang được chỉ thì nhấp nháy viền (lớp goi-bam; nút icon thì ô gỗ của nút)
let nutSang = null;
function datSang(el) {
  const o = el?.querySelector(':scope > .o') || el;
  if (o === nutSang) return;
  nutSang?.classList.remove('goi-bam');
  o?.classList.add('goi-bam');
  nutSang = o;
}
function veMuiTen() {
  const dich = dichMuiTen();
  datSang(dich?.el && dich.el !== nut ? dich.el : null);
  if (!dich || (dich.el && !dich.el.getClientRects().length)) {
    muiTen.hidden = true;
    return;
  }
  const dpr = window.devicePixelRatio || 1;
  const n = Math.max(1, Math.round(k * dpr)); // px thiết bị mỗi pixel ảnh
  const W = window.innerWidth;
  const H = window.innerHeight;
  const nhun = (Math.round(Math.sin(performance.now() / 160) * 1.5 + 1.5) * n) / dpr; // nhấp nhô theo nguyên pixel ảnh
  let huong;
  let cx; // mũi nhọn, px CSS trên màn
  let cy;
  if (dich.el) {
    // nút HUD: nút ở dưới (nút câu) thì mũi tên nằm trên chỉ xuống; nút ở nửa phải (bảng nút, nút Túi) thì nằm bên trái cả bảng
    // chỉ sang phải, nửa trái (chip bản đồ) thì bên phải cả hàng chỉ sang trái, để không đè nút khác; nút đích nhấp nháy viền
    const r = dich.el.getBoundingClientRect();
    const nhom = dich.el.closest('.luoi-menu, .bang-menu, .dong-cho-o')?.getBoundingClientRect() || r;
    cy = r.top + r.height / 2;
    if (dich.el.id === 'nut-tui') {
      // nút Túi (điện thoại): bên trái là ô tiền, nên nằm dưới nút chỉ lên
      huong = 'len';
      cx = r.left + r.width / 2;
      cy = r.bottom + 2 + nhun;
    } else if (r.top > H * 0.6) {
      huong = 'xuong';
      cx = r.left + r.width / 2;
      cy = r.top - 2 - nhun;
    } else if (r.left + r.width / 2 > W / 2) {
      huong = 'phai';
      cx = nhom.left - 2 - nhun;
    } else {
      huong = 'trai';
      cx = nhom.right + 2 + nhun;
    }
  } else {
    const p = canh.raManHinh(dich.x, dich.y);
    if (p.x > 16 && p.x < W - 16 && p.y > 40 && p.y < H - 16) {
      huong = 'xuong';
      cx = p.x;
      cy = p.y - (dich.chiDuoi ? 34 * k : 6) - nhun; // chừa nhãn tên của NPC
    } else {
      // ngoài màn: mũi tên trong dải giữa mép màn (chừa HUD trên, dưới và tai thỏ hai bên), chỉ về phía đích
      const goc = getComputedStyle(document.documentElement);
      const le = { trai: 24 + (parseFloat(goc.getPropertyValue('--an-trai')) || 0), phai: W - 24 - (parseFloat(goc.getPropertyValue('--an-phai')) || 0), tren: H * 0.22, duoi: H * 0.74 };
      const kx = W / 2;
      const ky = H / 2;
      const dx = p.x - kx;
      const dy = p.y - ky;
      const s = Math.min(dx > 0 ? (le.phai - kx) / dx : dx < 0 ? (le.trai - kx) / dx : Infinity, dy > 0 ? (le.duoi - ky) / dy : dy < 0 ? (le.tren - ky) / dy : Infinity);
      const i = (Math.round(Math.atan2(dy, dx) / (Math.PI / 4)) + 8) % 8;
      huong = HUONG_8[i];
      cx = kx + dx * s + Math.cos((i * Math.PI) / 4) * nhun;
      cy = ky + dy * s + Math.sin((i * Math.PI) / 4) * nhun;
    }
  }
  const [w, h] = CO_MUI[huong];
  const ux = huong.includes('phai') ? 1 : huong.includes('trai') ? -1 : 0;
  const uy = huong.includes('xuong') ? 1 : huong.includes('len') ? -1 : 0;
  const x = Math.round(cx * dpr - (w * n * (1 + ux)) / 2); // góc trên trái, px thiết bị
  const y = Math.round(cy * dpr - (h * n * (1 + uy)) / 2);
  if (muiTen.dataset.huong !== huong) {
    muiTen.dataset.huong = huong;
    muiTen.src = anhMui(huong);
  }
  muiTen.style.width = `${(w * n) / (dpr * k)}px`;
  muiTen.style.height = `${(h * n) / (dpr * k)}px`;
  muiTen.style.transform = `translate(${x / (dpr * k)}px, ${y / (dpr * k)}px)`;
  muiTen.hidden = false;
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
  G, S, nv, NV, amThanh, k: () => k,
  epCa: (id) => { epCaTiep = id; },
  // vòng câu: f(buoc, thongTin) mỗi lần đổi bước (trả về hàm huỷ đăng ký); nhatKyCau: 40 lần đổi bước gần nhất
  ngheCau: (f) => {
    ngheCau.add(f);
    return () => ngheCau.delete(f);
  },
  nhatKyCau,
  luuNgay,
  trangThai: () => ({
    map: canh.T.M?.id, x: nv.x, y: nv.y, huong: nv.huong, dong: nv.trangThai, cau: cauCa.cau.buoc,
    tien: cauCa.tranKeo()?.tien ?? null, cang: cauCa.tranKeo()?.cang ?? null, pha: cauCa.tranKeo()?.pha ?? null, luc: cauCa.lucNap(),
    dangChuyen: !!canh.T.chuyen, dangMo: G.dangMo(), xu: S.xu, gio: S.gio.length, daMo: S.daMo.size,
    zoom: canh.T.zoom, q: canh.T.q, gui: k, o: !!canh.T.M?.o, s: canh.T.s, vw: canh.T.vw, vh: canh.T.vh,
  }),
});
sanSangHtml = true;
xomCau.san = true;
