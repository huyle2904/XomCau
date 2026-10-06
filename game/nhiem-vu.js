// NHIỆM VỤ của Xóm Câu: chuỗi người mới với Ông Ba và 3 việc mỗi ngày. Module chỉ giữ luật và trạng thái, không đụng DOM:
// gui-man.js vẽ bảng Việc, khung theo dõi trên HUD, lời NPC; choi.js báo sự kiện và vẽ mũi tên chỉ đích.
// Dữ liệu: khoá `nhiemVu` của NPC giao việc trong npc/du-lieu.json (định dạng ở npc/README.md). Mỗi việc có `loai`:
//   'nguoiMoi'  chuỗi người mới, làm lần lượt theo thứ tự trong file;
//   'ngay'      kho việc ngày: mỗi ngày bốc 3 việc, đổi lúc 5 giờ sáng giờ Việt Nam (UTC+7) như ngày làng, không theo múi giờ
//               của máy; ai cũng ra cùng 3 việc trong một ngày.
//   'le'        việc lễ (`le`: id lễ trong choi-chung/du-lieu.json): thêm vào bảng trong ngày lễ, theo ngày lễ (đổi lúc 0 giờ
//               giờ Việt Nam, le-hoi.js) chứ không theo ngày việc (5 giờ): mỗi ngày lễ làm và nhận một lần.
//   'kheNut'    chuỗi phụ "Chuyện khe nứt" (tai-lieu/thiet-ke/khe-nut.md mục 6.4): mở sau chuỗi người mới, làm lần lượt, chạy
//               song song việc ngày, xong bước là tự cộng thưởng. Việc có `an: true` chưa mở (bỏ khỏi chuỗi); mở sau thì người
//               đã làm hết các bước trước làm tiếp bước mới vì buoc là chỉ số trong chuỗi đã lọc.
// Trạng thái nằm trong S của gui-man.js nên lưu cùng tiến trình:
//   S.nguoiMoi = { buoc, dem }   buoc: chỉ số bước đang làm (bằng số bước là xong hoặc đã bỏ qua), dem: tiến độ bước đó
//   S.kheNut = { buoc, dem }     như nguoiMoi, cho chuỗi phụ khe nứt
//   S.viecNgay = { ngay, ds }    ngay 'YYYY-MM-DD', ds: [{ id, dem, nhan, le? }] (nhan: đã nhận thưởng; le: ngày lễ của việc lễ)
// Sự kiện game báo bằng su(loai, du) (du là các trường dieuKien lọc được):
//   'cauDuoc' { id, hiem, nuoc, map, kyLuc, lanDau, troiDoi, nhom }   khi câu được (troiDoi: map đang Trời đổi; nhom: `nhom`
//             của loài, 'khe-nut' là sinh vật khe nứt)
//   'buoc'    { buoc }                                 khi đổi bước câu (moc.khiDoiBuoc của cau-ca.js)
//   'ban'     { npc, so, xu, soKhe }  'muaMoi' { npc, moi, so }  'moMan' { man }  'dungKyVat' {}
// dieuKien `nhom` với 'ban': đếm số sinh vật nhóm đó trong lần bán (soKhe); với 'cauDuoc': loài phải thuộc nhóm đó.
// Bước có dieuKien.su 'noiChuyen' xong bằng nút trong hộp nói chuyện của NPC đó (nhanBuoc), không đếm sự kiện.
import { HIEM } from './bac-hiem.js';
import { taiDuLieu } from './du-lieu.js';

const { npc: NPC } = await taiDuLieu();
const BAC = Object.keys(HIEM);
const SO_VIEC_NGAY = 3;

// mọi việc trong dữ liệu, kèm id NPC giao
const TAT_CA = Object.entries(NPC).flatMap(([npc, n]) => (n.nhiemVu || []).map((v) => ({ ...v, npc })));
export const CHUOI = TAT_CA.filter((v) => v.loai === 'nguoiMoi');
export const CHUOI_KN = TAT_CA.filter((v) => v.loai === 'kheNut' && !v.an);
export const CHUOI_DAU = TAT_CA.filter((v) => v.loai === 'buoiDau');
const KHO_NGAY = TAT_CA.filter((v) => v.loai === 'ngay');
const KHO_LE = TAT_CA.filter((v) => v.loai === 'le');
export const viec = (id) => TAT_CA.find((v) => v.id === id);
export const soCan = (v) => v.dieuKien.so || 1;

let S = null;
let bao = () => {}; // (kieu, du): 'tien', 'buoc' { v, tom }, 'xongChuoi', 'viecXong' { v }, 'ngayMoi'
let thuong = () => ''; // (thuong) cộng thưởng vào S, trả chữ tóm tắt ("+20 xu · +10 giun")
let ngayHienTai = () => homNay();
let dangLe = null;
let ngayLe = () => null; // ngày lễ 'YYYY-MM-DD' (le-hoi.js lich.ngay, đổi lúc 0 giờ)
const viecLe = () => dangLe ? KHO_LE.filter((v) => dangLe(v.le, v.dip)) : [];

// Kinh tế máy chủ (kinh-te.js, khu đã bật): máy vẫn cộng thưởng trước để hiện ngay rồi gửi nhan_viec; máy chủ đếm lại tiến độ từ
// nhật ký câu, bán, mua và giữ bước của chuỗi, việc ngày đã nhận. Ảnh trả về (khoá CHUOI_KHOA, viecNgay) trộn vào S: bước, đã
// nhận theo máy chủ; tiến độ dem giữ ở máy. Bước làm xong lúc máy chủ chưa bật (người mới chưa có phiên) thì gửi bù khi có ảnh.
let kt = null;
const CHUOI_KHOA = { nguoiMoi: CHUOI, buoiDau: CHUOI_DAU, kheNut: CHUOI_KN };
const svCuoi = {}; // giá trị máy chủ mới nhất của mỗi khoá
const tuChoi = new Set(); // id bước máy chủ đã từ chối: không gửi bù nữa, theo bước của máy chủ
const demSv = {}; // id: tiến độ máy chủ đếm được lúc từ chối
let choNhan = 0; // lệnh nhận đang chờ: chưa trộn kẻo bước lùi giữa chừng
let dangBu = false;

// Gửi lệnh (nhan_viec, bo_qua_huong_dan); null khi máy chủ chưa bật. id: bước hay việc, bị từ chối thì ghi lại.
function guiLenh(ten, thamSo, id = null) {
  if (!kt?.bat) return null;
  if (id) tuChoi.delete(id);
  choNhan += 1;
  // gửi sau lệnh của chính sự kiện (bán, mua gọi NV.su trước gui) để nhật ký máy chủ đã có lần bán, mua đó
  return new Promise((ok) => setTimeout(ok, 0)).then(() => kt.lenh(ten, { p_khu: kt.khu, ...thamSo })).then((kq) => {
    choNhan -= 1;
    if (id && kq?.ok === false && kq.loi) {
      tuChoi.add(id);
      if (typeof kq.dem === 'number') demSv[id] = kq.dem;
    }
    for (const k of [...Object.keys(CHUOI_KHOA), 'viecNgay']) if (kq?.s && k in kq.s) svCuoi[k] = kq.s[k];
    if (!kq?.mang && !choNhan) tronHet();
    return kq;
  });
}
const nhanSv = (loai, id) => guiLenh('nhan_viec', { p_loai: loai, p_id: id }, id);

function tronChuoi(k) {
  const v = svCuoi[k];
  if (!S || !v || choNhan || dangBu) return;
  const ds = CHUOI_KHOA[k];
  const sv = Math.max(0, Number(v.buoc) || 0);
  const s = S[k] || { buoc: 0, dem: 0 };
  if (s.buoc > sv && ds[sv] && !tuChoi.has(ds[sv].id)) {
    guiBu(k, sv, Math.min(s.buoc, ds.length));
    return;
  }
  if (s.buoc === sv) return;
  const id = ds[sv]?.id;
  S[k] = { buoc: sv, dem: id ? Math.min(demSv[id] || 0, soCan(ds[sv])) : 0 };
  delete demSv[id];
}
async function guiBu(k, tu, den) {
  dangBu = true;
  let mang = false;
  try {
    for (let i = tu; i < den; i++) {
      const kq = await nhanSv(k, CHUOI_KHOA[k][i].id);
      mang = !!kq?.mang || !kq;
      if (!kq?.ok) break;
    }
  } finally {
    dangBu = false;
  }
  if (!mang) tronHet();
}
// việc ngày: đã nhận theo máy chủ (việc lễ theo ngày lễ, việc thường theo ngày việc)
function tronNgay() {
  const v = svCuoi.viecNgay;
  if (!S || !v || choNhan) return;
  const ds = Array.isArray(v.ds) ? v.ds : [];
  for (const x of S.viecNgay.ds) {
    x.nhan = ds.some((e) => e.id === x.id && (x.le ? e.le === x.le : !e.le && v.ngay === S.viecNgay.ngay));
    if (!x.nhan && x.id in demSv) {
      x.dem = Math.min(x.dem, demSv[x.id]);
      delete demSv[x.id];
    }
  }
}
function tronHet() {
  for (const k of Object.keys(CHUOI_KHOA)) tronChuoi(k);
  tronNgay();
}

// Nối lịch sau khi dữ liệu thế giới về, giữ nguyên tiến độ việc cùng ngày và thêm việc lễ còn thiếu.
export function datLich(o) {
  ngayHienTai = o.ngay;
  dangLe = o.dangLe;
  ngayLe = o.ngayLe || (() => null);
  return kiemNgay();
}

// S: trạng thái người chơi; bao, thuong: móc của game. banLuuCu: bản lưu có từ trước khi có chuỗi người mới (đã có cần,
// đã câu) thì coi như xong chuỗi. kt: kinh tế máy chủ (kinh-te.js) hoặc null.
export function ket(o) {
  ({ S, bao, thuong } = o);
  if (o.banLuuCu) S.nguoiMoi = { buoc: CHUOI.length, dem: 0 };
  S.buoiDau ||= { buoc: 0, dem: 0 };
  kiemNgay();
  kt = o.kt || null;
  if (!kt) return;
  for (const k of [...Object.keys(CHUOI_KHOA), 'viecNgay']) {
    kt.gop(k, (v) => {
      svCuoi[k] = v;
      if (k === 'viecNgay') tronNgay();
      else tronChuoi(k);
    });
  }
  kt.apLai();
}

export const dangHuongDan = () => !!S && S.nguoiMoi.buoc < CHUOI.length;
// bước đang làm của chuỗi phụ khe nứt: { v, dem, so, chiSo, tong } hoặc null (chưa mở, đã xong)
export function buocKheNut() {
  if (!S || dangHuongDan() || !S.kheNut || S.kheNut.buoc >= CHUOI_KN.length) return null;
  const v = CHUOI_KN[S.kheNut.buoc];
  return { v, dem: S.kheNut.dem, so: soCan(v), chiSo: S.kheNut.buoc, tong: CHUOI_KN.length };
}
// bước đang làm của chuỗi người mới: { v, dem, so, chiSo, tong } hoặc null khi đã xong
export function buocHienTai() {
  if (!dangHuongDan()) return null;
  const v = CHUOI[S.nguoiMoi.buoc];
  return { v, dem: S.nguoiMoi.dem, so: soCan(v), chiSo: S.nguoiMoi.buoc, tong: CHUOI.length };
}

export function buocBuoiDau() {
  if (!S || dangHuongDan() || !S.buoiDau || S.buoiDau.buoc >= CHUOI_DAU.length) return null;
  const v = CHUOI_DAU[S.buoiDau.buoc];
  return { v, dem: S.buoiDau.dem, so: soCan(v), chiSo: S.buoiDau.buoc, tong: CHUOI_DAU.length };
}

// Ngày của việc ngày: đổi lúc GIO_DOI giờ sáng giờ Việt Nam (UTC+7). Đặt lại lúc 0 giờ thì người chơi khuya mất việc giữa
// chừng, còn 0 giờ UTC (kiểu Play Together) là 7 giờ sáng ở Việt Nam (tai-lieu/tham-khao/game-cau-ca/bao-cao.md mục 0.2).
const GIO_VN = 7;
const GIO_DOI = 5;
const hai = (n) => String(n).padStart(2, '0');
export function homNay(t = Date.now()) {
  const d = new Date(t + (GIO_VN - GIO_DOI) * 3600000);
  return `${d.getUTCFullYear()}-${hai(d.getUTCMonth() + 1)}-${hai(d.getUTCDate())}`;
}
// mili giây tới lần đổi việc kế tiếp
export function conLaiToiDoi(t = Date.now()) {
  const ngay = 86400000;
  const lech = (GIO_VN - GIO_DOI) * 3600000;
  return ngay - ((t + lech) % ngay);
}

// Bốc việc của một ngày: xáo kho việc bằng số giả ngẫu nhiên gieo theo ngày, ưu tiên mỗi việc một NPC giao khác nhau.
function bocViec(ngay) {
  let h = [...ngay].reduce((a, c) => Math.imul(a ^ c.charCodeAt(0), 16777619) >>> 0, 2166136261);
  const r = () => {
    h = (h + 0x6d2b79f5) >>> 0;
    let t = Math.imul(h ^ (h >>> 15), h | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const xao = KHO_NGAY.map((v) => [r(), v]).sort((a, b) => a[0] - b[0]).map(([, v]) => v);
  const chon = [];
  for (const v of xao) if (chon.length < SO_VIEC_NGAY && !chon.some((x) => x.npc === v.npc)) chon.push(v);
  for (const v of xao) if (chon.length < SO_VIEC_NGAY && !chon.includes(v)) chon.push(v);
  return chon.map((v) => ({ id: v.id, dem: 0, nhan: false }));
}

// Việc ngày tính từ lúc tạo nhân vật, kể cả vòng hướng dẫn; bảng mở sau buổi tập.
// Việc lễ gắn ngày lễ: qua 5 giờ sáng vẫn giữ việc lễ của ngày lễ đang có (không làm lại, không nhận hai lần); sang ngày lễ
// khác lúc 0 giờ thì việc lễ đó làm lại từ đầu.
export function kiemNgay() {
  if (!S) return false;
  const n = ngayHienTai();
  const nl = ngayLe();
  let doi = false;
  if (S.viecNgay.ngay !== n) {
    const coCu = !!S.viecNgay.ngay;
    const giuLe = S.viecNgay.ds.filter((x) => x.le && x.le === nl);
    S.viecNgay = { ngay: n, ds: [...bocViec(n), ...giuLe] };
    if (coCu) bao('ngayMoi');
    doi = true;
  }
  for (const v of viecLe()) {
    const i = S.viecNgay.ds.findIndex((x) => x.id === v.id);
    if (i >= 0 && S.viecNgay.ds[i].le === nl) continue;
    const moi = { id: v.id, dem: 0, nhan: false, le: nl };
    if (i >= 0) S.viecNgay.ds[i] = moi;
    else S.viecNgay.ds.push(moi);
    doi = true;
  }
  return doi;
}

// 3 việc hôm nay: [{ id, dem, nhan, v, so, xong }] (việc không còn trong dữ liệu thì bỏ)
export function viecHomNay() {
  if (!S || dangHuongDan()) return [];
  kiemNgay();
  return S.viecNgay.ds.map((x) => ({ ...x, v: viec(x.id) })).filter((x) => x.v && (x.v.loai !== 'le' || !dangLe || dangLe(x.v.le, x.v.dip))).map((x) => ({ ...x, so: soCan(x.v), xong: x.dem >= soCan(x.v) }));
}
export const soChoNhan = () => viecHomNay().filter((x) => x.xong && !x.nhan).length;

// số cộng thêm vào tiến độ nếu sự kiện khớp điều kiện (0 là không khớp)
function khop(dk, loai, du) {
  if (dk.su !== loai) return 0;
  for (const k of ['npc', 'man', 'buoc', 'map']) if (dk[k] && dk[k] !== du[k]) return 0;
  if (dk.loaiCa && !dk.loaiCa.includes(du.id)) return 0;
  if (dk.nuoc && !dk.nuoc.includes(du.nuoc)) return 0;
  if (dk.hiem && !dk.hiem.includes(du.hiem)) return 0;
  if (dk.hiemTu && BAC.indexOf(du.hiem) < BAC.indexOf(dk.hiemTu)) return 0;
  if (dk.khongRac && du.hiem === 'rac') return 0;
  if (dk.kyLuc && !du.kyLuc) return 0;
  if (dk.lanDau && !du.lanDau) return 0;
  if (dk.troiDoi && !du.troiDoi) return 0;
  if (dk.nhom && (loai === 'ban' ? !du.soKhe : dk.nhom !== du.nhom)) return 0;
  if (dk.nhom && loai === 'ban') return du.soKhe;
  if (dk.dem === 'xu') return du.xu || 0;
  if (dk.dem === 'so') return du.so || 0;
  return 1;
}

function xongBuoc() {
  const b = buocHienTai();
  const tom = thuong(b.v.thuong || {});
  S.nguoiMoi = { buoc: S.nguoiMoi.buoc + 1, dem: 0 };
  nhanSv('nguoiMoi', b.v.id);
  bao('buoc', { v: b.v, tom });
  if (!dangHuongDan()) {
    kiemNgay();
    bao('xongChuoi');
  }
}

const ngheSuDs = new Set();
export const ngheSu = (f) => ngheSuDs.add(f); // van-hanh.js: thống kê câu được, bán
export function su(loai, du = {}) {
  for (const f of ngheSuDs) f(loai, du);
  if (!S) return;
  kiemNgay();
  for (const x of S.viecNgay.ds) {
    const v = viec(x.id);
    if (!v || x.dem >= soCan(v) || (v.loai === 'le' && (!dangLe || !dangLe(v.le, v.dip)))) continue;
    const them = khop(v.dieuKien, loai, du);
    if (!them) continue;
    x.dem = Math.min(soCan(v), x.dem + them);
    bao(!dangHuongDan() && x.dem >= soCan(v) ? 'viecXong' : 'tien', { v });
  }
  const b = buocHienTai();
  if (b && b.v.dieuKien.su !== 'noiChuyen') {
    const them = khop(b.v.dieuKien, loai, du);
    if (them) {
      S.nguoiMoi.dem = Math.min(b.so, S.nguoiMoi.dem + them);
      if (S.nguoiMoi.dem >= b.so) xongBuoc();
      else bao('tien');
    }
    return;
  }
  if (dangHuongDan()) return;
  const dau = buocBuoiDau();
  if (dau) {
    const them = khop(dau.v.dieuKien, loai, du);
    if (them) {
      S.buoiDau.dem = Math.min(dau.so, S.buoiDau.dem + them);
      if (S.buoiDau.dem >= dau.so) {
        const tom = thuong(dau.v.thuong || {});
        S.buoiDau = { buoc: S.buoiDau.buoc + 1, dem: 0 };
        nhanSv('buoiDau', dau.v.id);
        bao('buoc', { v: dau.v, tom });
      } else bao('tien');
    }
  }
  const k = buocKheNut();
  if (k) {
    const them = khop(k.v.dieuKien, loai, du);
    if (them) {
      S.kheNut.dem = Math.min(k.so, S.kheNut.dem + them);
      if (S.kheNut.dem >= k.so) {
        const tom = thuong(k.v.thuong || {});
        S.kheNut = { buoc: S.kheNut.buoc + 1, dem: 0 };
        nhanSv('kheNut', k.v.id);
        bao('buoc', { v: k.v, tom });
      } else bao('tien');
    }
  }
}

// nút của bước nói chuyện trong hộp nói chuyện với NPC npc
export function nhanBuoc(npc) {
  const b = buocHienTai();
  if (b?.v.dieuKien.su === 'noiChuyen' && b.v.dieuKien.npc === npc) xongBuoc();
}

// Bỏ qua chuỗi người mới: vẫn nhận đồ của các bước còn lại (cần, mồi) để chơi được, bỏ xu và kinh nghiệm.
export function boQua() {
  if (!dangHuongDan()) return '';
  const con = CHUOI.slice(S.nguoiMoi.buoc);
  const gop = { moi: {} };
  for (const v of con) {
    if (v.thuong?.can) gop.can = v.thuong.can;
    for (const [id, n] of Object.entries(v.thuong?.moi || {})) gop.moi[id] = (gop.moi[id] || 0) + n;
  }
  S.nguoiMoi = { buoc: CHUOI.length, dem: 0 };
  guiLenh('bo_qua_huong_dan', {});
  const tom = thuong(gop);
  kiemNgay();
  return tom;
}

// nhận thưởng việc ngày đã xong; trả chữ tóm tắt thưởng hoặc null
export function nhan(id) {
  kiemNgay();
  const x = S.viecNgay.ds.find((d) => d.id === id);
  const v = viec(id);
  if (!x || !v || x.nhan || x.dem < soCan(v) || (v.loai === 'le' && (!dangLe || !dangLe(v.le, v.dip)))) return null;
  x.nhan = true;
  nhanSv(v.loai, id);
  if (v.danhHieuDem) S.demDanhHieu[v.danhHieuDem] = (S.demDanhHieu[v.danhHieuDem] || 0) + 1;
  return thuong(v.thuong || {});
}

// lời NPC cho bước đang làm (hộp nói chuyện): { loi, nut } (nut: nhãn nút xong bước nói chuyện, hoặc null) hoặc null
export function loiNpc(npc) {
  const b = buocHienTai();
  if (!b || b.v.dich?.npc !== npc || !b.v.loi) return null;
  return { loi: b.v.loi, nut: b.v.dieuKien.su === 'noiChuyen' ? b.v.nut || 'Cảm ơn' : null };
}
// NPC đang có việc cho người chơi (chấm "!" trên đầu)
export const coViecVoi = (npc) => buocHienTai()?.v.dich?.npc === npc;
// đích của bước đang làm (mũi tên chỉ đường): { npc } | { hud } | { nuoc, map, diem } hoặc null
export const dich = () => buocHienTai()?.v.dich || null;
