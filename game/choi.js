// GAME XÓM CÂU (bản MVP): ghép cảnh 3 map (canh.js), vòng câu (cau-ca.js) và bộ GUI pixel (gui-man.js)
// thành một trang chơi duy nhất (index.html). Lưu tiến trình vào localStorage; ?dev=1 hiện công cụ gỡ lỗi.
// Dữ liệu NPC, vật phẩm, sinh vật đọc từ JSON qua du-lieu.js. API kiểm tra tự động: window.xomCau.
import * as G from './gui-man.js';
import { HIEM, TRONG_SO } from './bac-hiem.js';
import { DUONG, TEN_MAP, taiDuLieu } from './du-lieu.js';
import { taoCanh } from './canh.js';
import { taoCauCa } from './cau-ca.js';
import { huongTheo, taoNgauNhien } from './hinh-hoc.js';
import { KHUNG_O, PX_O } from './hinh-hoc-o.js';
import { O_DO } from './rig-nhan-vat.js';
import { khoiDongKhungChay } from './ung-dung/khung-chay.js';
import { kieuCanTu } from './can-cau.js';
import { datCoGui, heSoGui } from './gui-co.js';

const { npc: NPC, vatPham: VP } = await taiDuLieu();

const query = new URLSearchParams(location.search);
const DEV = query.get('dev') === '1';
// ?nguoi=N: số người câu giả trên Bến Ông Ba (map lưới ô) để thử độ thoáng; không có thì vài người đứng câu như bản cũ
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
const LOI_CHAT = ['ai chỉ chỗ câu cá chép với', 'hôm nay cá ăn quá trời', 'trúng con trê trâu rồi!!', 'Bà Năm ơi mua cá hông', 'kèo giải 20h nha ae', 'mồi tép xài ngon ghê', 'câu nãy giờ toàn rác :(', 'ai qua Bờ Sông câu cá hô chưa'];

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
const DANH_HIEU = ['', '', '', 'Tay Câu Ao Làng', 'Khắc Tinh Cá Trê', 'Người Gọi Bống', 'Thánh Câu Rác', 'Dân Ba Bến', 'Mưa Là Cá Lên'];
// các vật là nơi người đi lại hay tới (đứng trước vật): quán, giếng, nhà, ghế, bảng, giàn lưới, chuồng
const DIEM_DEN = new Set(['quan-nuoc', 'gieng', 'nha-la', 'ghe-dau', 'ghe-dau-2', 'bang-go', 'bang-go-doi', 'gian-luoi', 'chuong-ga', 'cay-gao', 'chieu-co']);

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
    do ten = `${chon(HO_NGUOI)} ${chon(TEN_RIENG)}_${chon(QUE_NGUOI)}`; while (daTen.has(ten) && daTen.size < 2000);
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
  maps: DUONG.maps,
  vatCu: DUONG.vatCu,
  rig: DUONG.rig,
  gocCa: DUONG.anhCa,
  hoSoNpc: (id) => NPC[id],
  goc: S.caiDat.gocNhin,
  ghiLoi,
  heSoNhan: () => k,
  coDieuKhien: () => !dangXoayDoc && !G.dangMo() && document.activeElement?.id !== 'chat-vao',
  taoNhanNpc: (n) => (n.laNpc ? taoTen(n.ten || n.id, NPC[n.id]?.vai || '', 'npc') : taoTen(n.ten, n.danhHieu)),
  themNguoi: (M, def) => (M.o ? chonNguoiGiaO(M, def) : chonNguoiGia(M, def)),
  capNhatNguoi: (n, dt, thay) => cauCa.capNhatNguoi(n, dt, thay),
  tuCapNhatNv: true,
  khiCapNhat: (dt) => {
    nv.kieuCan = kieuCanTu(S.can, S.skin); // cần hoặc skin đang dùng quyết định hình cần trên tay
    cauCa.capNhat(dt);
    if (cauCa.dangCau()) S.giayCau = (S.giayCau || 0) + dt;
  },
  khiVeMin: (min, ds) => cauCa?.dsMin(min, ds), // dây, phao ở lớp mịn sau khi cần của mọi người đã đặt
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
    if (!n.laNpc || !NPC[n.id]) return false;
    diToiNpc(n, () => G.mo('npc', { npc: n.id }));
    return true;
  },
  khiChuyen: (pha, den) => xeBuyt(pha, den),
});
const { nv, rig } = canh;
xomCau.canh = canh;
tickerGame = canh.app.ticker;
if (dangXoayDoc) tickerGame.stop();

// ---------- cá: bảng loài theo map, ảnh trong cảnh ----------
S.gio = S.gio.filter((c) => G.loai(c.id)); // bỏ món không còn trong bảng loài (bản lưu cũ)
// trọng số ra cá theo độ hiếm (bac-hiem.js); con có `nuoc` chỉ ra ở loại nước đó (và dễ ra hơn ở đó)
let epCaTiep = null;
function chonCa(mapId, nuocId, laNguoiGia = false) {
  if (!laNguoiGia && epCaTiep) {
    const id = epCaTiep;
    epCaTiep = null;
    return id;
  }
  const coMoi = laNguoiGia || S.soMoi[S.moi] > 0;
  const theoMap = G.LOAI.filter((l) => l.vung === mapId && (coMoi || ['rac', 'thuong'].includes(l.hiem)));
  // loại nước không con nào khai thì lấy con không kén nước, rồi mới lấy mọi con của map
  let ds = theoMap.filter((l) => !l.nuoc || l.nuoc.includes(nuocId));
  if (!ds.length) ds = theoMap.filter((l) => !l.nuoc);
  if (!ds.length) ds = theoMap;
  const ts = ds.map((l) => TRONG_SO[l.hiem] * (l.hiemHon ? 0.15 : 1) * (l.nuoc ? 4 : 1));
  let r = Math.random() * ts.reduce((s, v) => s + v, 0);
  for (let i = 0; i < ds.length; i++) if ((r -= ts[i]) <= 0) return ds[i].id;
  return ds[ds.length - 1].id;
}
// Cá trong cảnh (diễn viên mềm, sinh-vat/anh/canh/): ảnh độ phân giải cao, co về đúng rộng `rig.ca[id].rong` px thế giới theo
// đơn vị của map (canh.tl()), lọc tuyến tính có mipmap (rig-nhan-vat.js taiRig).
function texCa(id) {
  const l = G.loai(id);
  const tex = rig.anhCa(id);
  return { tex, ten: l.ten, cm: l.cm, k: (rig.ca[id].rong * canh.tl()) / tex.width };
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
  return `<span class="ca" style="${G.mauHiem(c.hiem)}">${c.ten}</span>${cm ? ` ${cm} cm` : ''} (${HIEM[c.hiem]})`;
};
const gioPhut = () => new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });
const loaBang = $('#loa-bang');
function hienLoa(t) {
  loaBang.innerHTML = `<img class="px" src="${ICON}loa-phuong-40.png" data-icon="loa-phuong" data-co="40" alt=""><span><span class="ten">LOA PHƯỜNG · ${t.luc}</span><br><span class="tin">${t.html}</span></span>${t.hieuLuc ? `<span class="choang">${t.hieuLuc}</span>` : ''}`;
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
  $('#ten-map').textContent = M.def.ten || M.id;
  $('#so-nguoi').textContent = `${M.npcs.filter((n) => n.gia).length + 1} người câu`;
  if (daVao) {
    thongBao(`<b>${M.def.ten}</b> · ${M.def.moTa || G.VUNG.find((v) => v.id === M.id)?.mo || ''}`);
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
// màn chào đổi nam/nữ: lắng nghe để mặc lại đồ mặc định (gui-man.js đặt S.trangPhuc)
G.capNhatHud();

// ---------- vào map ----------
const mapDau = luu && S.map ? S.map : 'ben-ong-ba';
// toạ độ lưu chỉ hợp với đúng hệ của map: map lưới ô cần kieu 'o' (bản lưu cũ có toạ độ px của Bến Ông Ba cũ thì về spawn)
const viLuu = luu && S.viTri && (canh.laMapO(mapDau) ? S.viTri.kieu === 'o' : !S.viTri.kieu) ? S.viTri : null;
if (luu && S.ten) {
  // người chơi cũ: vào thẳng map đã lưu bằng màn xe buýt (thay màn đang tải)
  $('#dang-tai').remove();
  await canh.batDauChuyen(viLuu ? { map: mapDau, vao: viLuu } : { map: mapDau }, true);
  vaoGame();
  thongBao(`Chào mừng quay lại, <b>${S.ten}</b>!`);
} else {
  await canh.napMap(mapDau, viLuu, null).catch(async (e) => {
    ghiLoi(`nạp map ${mapDau}: ${e?.message || e}`);
    await canh.napMap('ben-ong-ba', null, null);
  });
  $('#dang-tai').remove();
  G.mo('chao');
}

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
document.addEventListener('pointerdown', (e) => {
  if (!e.target.closest('#bang-moi, #nut-moi, .tui-tien')) $('#bang-moi').hidden = true;
});

// người câu giả nói chuyện, loa phường đọc tin
setInterval(() => {
  if (!daVao || document.hidden || dangXoayDoc) return;
  const ds = canh.T.M?.npcs.filter((n) => n.gia && n.buoc === 'cho' && n.nv.visible) || [];
  if (ds.length) noi(chon1(ds), chon1(LOI_CHAT));
}, 15000);
setInterval(() => {
  if (!daVao || document.hidden || dangXoayDoc) return;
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
  canh.datNhanMan(el, x, y);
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
  G, S, nv, k: () => k,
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
