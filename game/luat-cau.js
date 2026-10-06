// Luật câu cá (hàm thuần, không DOM, không Pixi): chỉ số cần, tác dụng mồi, chọn loài theo bậc, thước lực quăng, thời gian
// chờ, cửa sổ giật và trận kéo (lực căng dây, cá giãy, đứt dây, sổng). Số riêng của từng loài (`keo` trong
// sinh-vat/du-lieu.json), từng cần (`chiSo`, `hieuUng`) và từng mồi (`rac`, `hiem`, `cho` trong vat-pham/du-lieu.json) nằm ở
// dữ liệu; file này chỉ giữ luật chung của vòng câu. Bảng số và lý do chọn: game/README.md, mục "Vòng câu".
import { TRONG_SO } from './bac-hiem.js';

// Bậc cá (không kể rác) từ thấp tới cao; `hiemHon` dùng cho "Hiếm trở lên".
const BAC_CA = ['thuong', 'kha', 'hiem', 'quy', 'huyen-thoai', 'than-thoai'];
const tuBac = (bac, moc) => BAC_CA.indexOf(bac) >= BAC_CA.indexOf(moc);

// Quăng: giữ nút để lấy đà, thước lực chạy lên rồi xuống (chu kỳ `chuKy` giây); thả trước `nhanh` giây là quăng lực vừa
// (`lucNhanh`); thả khi lực từ `dep` trở lên là "quăng đẹp": cá cắn sớm hơn (`cho`) và cá Khá trở lên dễ ra hơn (`hiemHon`).
export const QUANG = { chuKy: 1.4, nhanh: 0.18, lucNhanh: 0.55, dep: 0.86, cho: 0.75, hiemHon: 1.25 };

// Chờ: phao nổi `goc` giây (ngẫu nhiên trong khoảng) rồi cá cắn; giật sớm thì cá sợ, chờ lại thêm `soThem` giây; mỗi lần
// rỉa phao nhấp `ria` giây. Chờ 3-7,5 giây (bản cũ 1,8-4,2) để có lúc đọc phao, rỉa giả trước khi cắn thật (báo cáo
// tai-lieu/tham-khao/game-cau-ca/bao-cao.md mục 0.3), mà một vòng vẫn khoảng 10-15 giây.
export const CHO = { goc: [3, 7.5], soThem: 1.2, ria: 0.22 };

// Không có mồi (tay không): chỉ ra rác (`rac`) và bậc cá thấp nhất ở chỗ phao (thường là Thường), xem chonLoai.
export const TAY_KHONG = { rac: 0.4 };
// Rác hiếm (rác có `hiemHon`, như Heo Đất, Điện Thoại Cục Gạch Vàng): mỗi con ra đúng phần này số lần câu ở chỗ nó có, bất
// kể mồi và số loài rác khác (Cần Nam Châm nhân `racHiem`); loài `hiemHon` không phải rác thì nặng HIEM_HON lần con cùng bậc.
export const RAC_HIEM = 0.02;
export const HIEM_HON = 0.15;
// Cỡ cá: cm = min + (max - min) x u^MU_CM (cá nhỏ ra nhiều hơn cá to); con nước, đồ uống đổi số mũ (cau-ca.js moc.muCm).
export const MU_CM = 1.8;
// Bậc cá (không kể rác) từ thấp tới cao, cho máy chủ (choi-chung/cong-cu/dong_bo_kinh_te.py).
export { BAC_CA };

// Trận kéo. Lực tính theo đơn vị của "Độ bền" cần (Cần Tre chịu 80):
//   giữ nút: lực căng tiến về (lực cá + cuonLuc); thả: tiến về lực cá x tha; lên chậm (tauLen giây), xuống nhanh (tauXuong).
//   căng vượt sức chịu của cần quá dutCho giây: đứt dây; căng dưới chung (phần sức chịu) quá chungToi giây: cá sổng.
//   giữ thì tiến độ tăng (tốc độ cuộn của cần / sức bền cá), lúc cá giãy chỉ tăng cuonKhiGiay; thả lúc cá giãy thì cá kéo
//   ra keoRa x (lực giãy / sức chịu) mỗi giây. Cá báo trước bao giây rồi mới giãy (cá lì báo ngắn hơn); cá mệt dần: lực
//   giảm met x tiến độ. Mỗi cấp nâng cần (+2, +3...) thêm capThem sức chịu.
export const KEO = {
  cuonLuc: 30, tha: 0.25, tauLen: 0.35, tauXuong: 0.22, dutCho: 0.2, chung: 0.15, chungToi: 1.6, nguy: 0.85,
  keoRa: 0.05, cuonKhiGiay: 0.3, bao: 0.45, met: 0.25, cangDau: 0.45, tienDau: 0.12, giayDau: [0.6, 1.2], capThem: 0.05,
};

// Chỉ số cần dùng trong vòng câu, tính từ `chiSo` (cùng số GUI hiện ở màn Cần câu) và `hieuUng` (nết ẩn) của cần:
//   Độ bền b: sức chịu lực căng b (đơn vị lực), cộng capThem mỗi cấp nâng;
//   Sức kéo s: tốc độ cuộn 0,6 + s / 100 (Cần Tre 42: 1,02);
//   Tầm quăng q: quăng xa tối đa (0,5 + q / 200) phần tầm quăng của map;
//   Độ nhạy n: cửa sổ giật nhân 0,7 + n / 200.
export function chiSoCan(can, capCan = 1) {
  const so = (ten) => {
    const d = can.chiSo.find(([t]) => t === ten);
    if (!d) throw new Error(`Cần ${can.id} thiếu chỉ số "${ten}" (vat-pham/du-lieu.json)`);
    return d[1];
  };
  const hu = can.hieuUng || {};
  return {
    id: can.id,
    chiuLuc: so('Độ bền') * (1 + KEO.capThem * Math.max(0, capCan - 1)),
    cuon: (0.6 + so('Sức kéo') / 100) * (hu.cuon || 1),
    xa: 0.5 + so('Tầm quăng') / 200,
    nhay: 0.7 + so('Độ nhạy') / 200,
    hiemTroLen: hu.hiemTroLen || 1,
    racHiem: hu.racHiem || 1,
    tuCan: !!hu.tuCan,
  };
}

// Lực quăng theo thời gian giữ nút: tam giác 0 -> 1 -> 0 lặp lại.
export function lucNap(t) {
  const x = (t / QUANG.chuKy) % 1;
  return x < 0.5 ? x * 2 : 2 - x * 2;
}
// Thả nút sau t giây giữ: { luc, dep }.
export function thaQuang(t) {
  if (t < QUANG.nhanh) return { luc: QUANG.lucNhanh, dep: false };
  const luc = lucNap(t);
  return { luc, dep: luc >= QUANG.dep };
}

// Loài có thể ra ở chỗ phao trong một map (loaiMap: mọi loài của map): con khai `nuoc` chỉ ra ở các loại nước đó, con không khai
// (không kén nước) ra mọi nơi; chỗ đó không con nào thì lùi về rác của map (đồ trôi thì nước nào cũng có), rồi mọi con của map.
// Map không có loài nào thì trả về mảng rỗng (chonLoai trả null, vòng câu báo chỗ này chưa có cá).
export function loaiTaiCho(loaiMap, nuocId) {
  const ds = loaiMap.filter((l) => !l.nuoc || l.nuoc.includes(nuocId));
  if (ds.length) return ds;
  const rac = loaiMap.filter((l) => l.hiem === 'rac');
  return rac.length ? rac : loaiMap;
}

// Giờ đã đổi từ đồng hồ chung sang múi giờ game; khoảng gioCau gồm đầu, không gồm cuối.
export function locLoaiGio(ds, gio) {
  return ds.filter((l) => !l.gioCau || l.gioCau.some(([a, b]) => gio >= a && gio < b));
}

// Chọn loài ở chỗ phao. ds: các loài có thể ra ở đó (loaiTaiCho; mỗi loài có `hiem`, tuỳ chọn `nuoc`, `hiemHon`); moi: mồi
// đang dùng (null = tay không); can: kết quả chiSoCan; dep: quăng đẹp. Trả id loài, ds rỗng thì null; không bao giờ ném lỗi.
// Rác thường ra đúng tỉ lệ `rac` của mồi (không phụ thuộc số loài rác), mỗi con rác hiếm thêm RAC_HIEM; phần còn lại chọn bậc
// cá theo TRONG_SO (bac-hiem.js) nhân tác dụng mồi, cần, quăng đẹp; bậc không có loài ở chỗ đó dồn phần của nó về bậc thấp nhất
// có loài, nên tỉ lệ cá Hiếm trở lên không phình ra ở chỗ ít loài. Rồi chọn loài trong bậc: loài kén nước này (có `nuoc`) gấp
// 4, loài `hiemHon` HIEM_HON. Tay không: chỉ bậc cá thấp nhất ở chỗ đó (thường là Thường), rác thường TAY_KHONG.rac.
// Loài có `hiem` lạ (không phải rác, không thuộc BAC_CA) chỉ ra khi chỗ đó không còn con nào khác.
// Sự kiện (su-kien.js): loài có `heSo` ra gấp heSo lần: trọng số trong bậc nhân heSo, phần của bậc nhân hệ số trung bình
// (theo trọng số) của các loài trong bậc, nên xác suất của chính loài đó gấp heSo mà các bậc khác không đổi tỉ lệ với nhau.
export function chonLoai(ds, { moi = null, can = {}, dep = false, rng = Math.random } = {}) {
  if (!ds?.length) return null;
  const rac = ds.filter((l) => l.hiem === 'rac');
  const caDu = ds.filter((l) => BAC_CA.includes(l.hiem));
  if (!rac.length && !caDu.length) return ds[Math.floor(rng() * ds.length) % ds.length].id;
  const thap = BAC_CA.find((b) => caDu.some((l) => l.hiem === b));
  const ca = moi ? caDu : caDu.filter((l) => l.hiem === thap);
  const tong = (ls, f) => ls.reduce((s, l) => s + f(l), 0);
  const trongSoGoc = (l) => (l.nuoc ? 4 : 1) * (l.hiemHon && l.hiem !== 'rac' ? HIEM_HON : 1);
  const trongSoLoai = (l) => trongSoGoc(l) * (l.heSo ?? 1);
  // rác: rác thường chung tỉ lệ của mồi (nhân hệ số sự kiện trung bình), mỗi con rác hiếm RAC_HIEM
  const racThuong = rac.filter((l) => !l.hiemHon);
  const pThuong = racThuong.length ? (moi ? moi.rac ?? 0 : TAY_KHONG.rac) * (tong(racThuong, trongSoLoai) / tong(racThuong, trongSoGoc)) : 0;
  const pHiem = (l) => RAC_HIEM * (can.racHiem ?? 1) * (l.heSo ?? 1);
  const wRac = (l) => (l.hiemHon ? pHiem(l) : (pThuong * trongSoLoai(l)) / tong(racThuong, trongSoLoai));
  const pRac = !ca.length ? 1 : tong(rac, wRac);
  if (rac.length && rng() < pRac) return boc(rac, wRac, rng).id;
  const coBac = new Set(ca.map((l) => l.hiem));
  const tsBac = (b) => TRONG_SO[b] * (moi?.hiem?.[b] ?? 1) * (tuBac(b, 'hiem') ? can.hiemTroLen ?? 1 : 1) * (dep && tuBac(b, 'kha') ? QUANG.hiemHon : 1);
  const ts = Object.fromEntries([...coBac].map((b) => [b, tsBac(b)]));
  for (const b of BAC_CA) if (!coBac.has(b)) ts[thap] += tsBac(b);
  for (const x of coBac) {
    const trong = ca.filter((l) => l.hiem === x);
    ts[x] *= tong(trong, trongSoLoai) / tong(trong, trongSoGoc);
  }
  const b = boc([...coBac], (x) => ts[x], rng);
  return boc(ca.filter((l) => l.hiem === b), trongSoLoai, rng).id;
}
function boc(ds, trongSo, rng) {
  const ts = ds.map(trongSo);
  let r = rng() * ts.reduce((s, v) => s + v, 0);
  for (let i = 0; i < ds.length; i++) if ((r -= ts[i]) < 0) return ds[i];
  return ds[ds.length - 1];
}

// Thời gian phao nổi trước khi cá cắn (giây): mồi xịn và quăng đẹp làm cá tới sớm; `them`: cộng thêm (cá vừa bị giật sợ).
export function thoiGianCho(moi, dep, rng = Math.random, them = 0) {
  const [a, b] = CHO.goc;
  return (a + rng() * (b - a)) * (moi?.cho ?? 1) * (dep ? QUANG.cho : 1) + them;
}
// Các lúc phao nhấp (cá rỉa) trong thời gian chờ: 0 tới `keo.ria` lần.
export function lucRia(keo, cho, rng = Math.random) {
  const n = Math.floor(rng() * ((keo.ria ?? 1) + 1));
  const ra = [];
  for (let i = 0; i < n; i++) ra.push(0.6 + rng() * Math.max(0.1, cho - 1.1));
  return ra.sort((a, b) => a - b);
}
// Cửa sổ giật (giây) sau khi phao chìm hẳn.
export const cuaSoGiat = (keo, can) => keo.cuaSo * can.nhay;

// Trận kéo một con: keo = trường `keo` của loài, can = chiSoCan. capNhat(dt, giu) trả về null khi đang kéo, hoặc 'len'
// (cá lên), 'dut' (đứt dây), 'song' (cá sổng). Trạng thái để vẽ: cang (lực căng / sức chịu), tien (0..1), pha ('nghi', 'bao',
// 'giay'), huong (+1/-1: phía cá lao khi giãy), nguy (căng từ KEO.nguy), chung (0..1: phần thời gian chùng đã qua).
export function taoTranKeo(keo, can, rng = Math.random) {
  const L = can.chiuLuc;
  const coGiay = keo.giay > 0 && keo.nhip > 0;
  const bat = keo.bat ?? 0;
  const tBao = KEO.bao * (1 - 0.5 * bat);
  const henMoi = () => keo.nhip * (1 + (rng() * 2 - 1) * (0.25 + 0.35 * bat));
  const [g0, g1] = KEO.giayDau;
  const T = {
    luc: KEO.cangDau * L, cang: KEO.cangDau, tien: KEO.tienDau, pha: 'nghi', hen: g0 + rng() * (g1 - g0), con: 0,
    huong: rng() < 0.5 ? -1 : 1, quaLuc: 0, tChung: 0, chung: 0, nguy: false, ketQua: null, t: 0,
    capNhat(dt, giu) {
      if (T.ketQua) return T.ketQua;
      T.t += dt;
      // nhịp giãy: nghỉ -> báo -> giãy (dai giây; cá lì có khi giãy kép, đổi phía) -> nghỉ
      if (coGiay) {
        if (T.pha === 'giay') {
          T.con -= dt;
          if (T.con <= 0) {
            if (rng() < bat * 0.35) {
              T.pha = 'bao';
              T.hen = 0.25;
              T.huong = -T.huong;
            } else {
              T.pha = 'nghi';
              T.hen = henMoi();
            }
          }
        } else {
          T.hen -= dt;
          if (T.pha === 'nghi' && T.hen <= tBao) T.pha = 'bao';
          if (T.hen <= 0) {
            T.pha = 'giay';
            T.con = keo.dai;
            if (rng() < 0.5 + 0.4 * bat) T.huong = -T.huong;
          }
        }
      }
      const giay = T.pha === 'giay';
      const lucCa = (giay ? keo.giay : keo.luc) * (1 - KEO.met * T.tien);
      const dich = giu ? lucCa + KEO.cuonLuc : lucCa * KEO.tha;
      const tau = dich > T.luc ? KEO.tauLen : KEO.tauXuong;
      T.luc += (dich - T.luc) * (1 - Math.exp(-dt / tau));
      T.cang = T.luc / L;
      T.nguy = T.cang >= KEO.nguy;
      if (giu) T.tien += (can.cuon / keo.ben) * (giay ? KEO.cuonKhiGiay : 1) * dt;
      else if (giay) T.tien -= KEO.keoRa * (keo.giay / L) * dt;
      T.tien = Math.max(0, Math.min(1, T.tien));
      T.quaLuc = T.cang >= 1 ? T.quaLuc + dt : 0;
      T.tChung = T.cang < KEO.chung ? T.tChung + dt : 0;
      T.chung = Math.min(1, T.tChung / KEO.chungToi);
      if (T.tien >= 1) T.ketQua = 'len';
      else if (T.quaLuc >= KEO.dutCho) T.ketQua = 'dut';
      else if (T.tChung >= KEO.chungToi) T.ketQua = 'song';
      return T.ketQua;
    },
  };
  return T;
}
