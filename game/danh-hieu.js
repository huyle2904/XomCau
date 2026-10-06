// DANH HIỆU (thành tựu) của Xóm Câu: điều kiện, tiến độ, đạt thì báo và thưởng, người chơi chọn danh hiệu hiện dưới tên. Module
// chỉ giữ luật và trạng thái, không đụng DOM: gui-man.js vẽ thẻ danh hiệu trong Hồ sơ (thanh tiến độ, thưởng, nút Đeo) và báo
// khi đạt (chữ giữa màn, bảng tin, tiếng).
// Dữ liệu: khoá `danhHieu` trong vat-pham/du-lieu.json (định dạng ở vat-pham/README.md). Mỗi danh hiệu có `loai`:
//   'vao'      vào xóm câu lần đầu;
//   'moLoai'   mở (câu được ít nhất một con) hết các loài khớp bộ lọc: map, nuoc (loại nước), hiem (mảng bậc), loaiCa (mảng
//              id loài); không ghi hiem thì không tính rác; chỉ đếm loài của map đang mở;
//   'denMap'   đi tới mọi map đang mở;
//   'soCon'    câu được tổng `so` con khớp bộ lọc hiem, loaiCa (mọi lần câu, kể cả đã bán);
//   'xu'       có `so` xu trong túi cùng lúc;
//   'thiCau'   thắng `so` vòng Thi câu Hồ Son (S.thiCau.thang, su-kien.js);
//   'dem'      bộ đếm riêng S.demDanhHieu[dem] đủ `so`: 'suKien' (câu được trong lúc map đang có sự kiện), 'cungBan' (câu được
//              khi trong phòng có người chơi thật khác); game báo bằng demCau({ suKien, cungBan }) mỗi lần câu được.
// `an: true`: chưa đạt thì giấu tiến độ (???). `thuong`: { xu, kn, moi: { id: số }, vatLieu: { id: số } } như thưởng nhiệm vụ.
// Trạng thái nằm trong S của gui-man.js nên lưu cùng tiến trình: S.danhHieuCo (Set id đã đạt, đạt rồi giữ mãi kể cả khi điều
// kiện không còn, ví dụ tiêu bớt xu), S.demDanhHieu ({ suKien, cungBan }), S.danhHieu (tên danh hiệu đang đeo, hiện trên HUD,
// trên đầu và gửi cho người cùng phòng).
import { taiDuLieu } from './du-lieu.js';

const { vatPham: VP } = await taiDuLieu();
export const DS = VP.danhHieu || [];

let S = null;
let LOAI = [];
let VUNG_MO = [];
let thuong = () => ''; // (thuong) cộng thưởng vào S, trả chữ tóm tắt
let bao = () => {}; // (d, tom): vừa đạt danh hiệu d, tom là chữ tóm tắt thưởng
let dangChay = false; // chỉ xét sau khi vào game (màn chào chưa tính)
let dangXet = false;
// Kinh tế máy chủ (kinh-te.js bật): máy chủ tự xét và thưởng trong mỗi lệnh (kt_luu); máy chỉ báo danh hiệu mới thấy trong ảnh.
let kt = () => null;
let tom = () => '';
let biet = null; // id đã có lúc có ảnh máy chủ đầu tiên (không báo lại)

// o: { S, loai: bảng loài, vungMo: map đang mở, thuong, bao, kt: () => kinh tế máy chủ, tom: (thuong) => chữ tóm tắt }
export function ket(o) {
  ({ S, thuong, bao } = o);
  LOAI = o.loai;
  VUNG_MO = o.vungMo;
  if (o.kt) kt = o.kt;
  if (o.tom) tom = o.tom;
}

const coMap = (id) => VUNG_MO.some((v) => v.id === id);
const coNuoc = (l, nuoc) => !nuoc || (Array.isArray(l.nuoc) ? l.nuoc.includes(nuoc) : l.nuoc === nuoc);
// loài khớp bộ lọc của danh hiệu d; chiMapMo: chỉ loài của map đang mở (mở loài), còn đếm số con thì tính cả cá của map tạm gác
// trong bản lưu cũ
function loaiKhop(d, chiMapMo) {
  return LOAI.filter((l) => (!chiMapMo || coMap(l.vung))
    && (!d.map || l.vung === d.map)
    && coNuoc(l, d.nuoc)
    && (d.hiem ? d.hiem.includes(l.hiem) : l.hiem !== 'rac')
    && (!d.loaiCa || d.loaiCa.includes(l.id)));
}

// tiến độ: { dem, so } (so 1 với điều kiện có hoặc không)
export function tienDo(d) {
  switch (d.loai) {
    case 'vao':
      return { dem: 1, so: 1 };
    case 'moLoai': {
      // sinh vật khe nứt (nhiều con chỉ ra lúc trời đổi, gọi bống) không bắt buộc cho danh hiệu mở hết loài
      const ds = loaiKhop(d, true).filter((l) => l.nhom !== 'khe-nut');
      return { dem: ds.filter((l) => S.daMo.has(l.id)).length, so: ds.length };
    }
    case 'denMap':
      return { dem: VUNG_MO.filter((v) => S.mapDaDen.has(v.id)).length, so: VUNG_MO.length };
    case 'soCon': {
      const ds = new Set(loaiKhop(d, false).map((l) => l.id));
      return { dem: Object.entries(S.soCon).reduce((s, [id, n]) => s + (ds.has(id) ? n : 0), 0), so: d.so };
    }
    case 'xu':
      return { dem: S.xu, so: d.so };
    case 'thiCau':
      return { dem: S.thiCau?.thang || 0, so: d.so || 1 };
    case 'dem':
      return { dem: S.demDanhHieu?.[d.dem] || 0, so: d.so || 1 };
    default:
      return { dem: 0, so: 1 };
  }
}
export const daCo = (d) => S.danhHieuCo.has(d.id);
const datDuoc = (d) => {
  const t = tienDo(d);
  return t.so > 0 && t.dem >= t.so;
};

// Xét mọi danh hiệu chưa có: đạt thì ghi, cộng thưởng, báo (mỗi danh hiệu một lần). Gọi sau mỗi thay đổi trạng thái (gui-man
// capNhatHud); không chạy trước khi vào game.
export function xet() {
  if (!dangChay || dangXet) return;
  const k = kt();
  if (k?.bat) {
    if (!k.sanSang) return;
    if (!biet) biet = new Set(S.danhHieuCo);
    for (const d of DS) {
      if (!daCo(d) || biet.has(d.id)) continue;
      biet.add(d.id);
      bao(d, d.thuong ? tom(d.thuong) : '');
    }
    return;
  }
  dangXet = true;
  try {
    for (const d of DS) {
      if (daCo(d) || !datDuoc(d)) continue;
      S.danhHieuCo.add(d.id);
      bao(d, d.thuong ? thuong(d.thuong) : '');
    }
  } finally {
    dangXet = false;
  }
}

// Vào game: bản lưu cũ đang đeo một danh hiệu thì coi như đã có (không thưởng lại), rồi xét lần đầu.
export function batDau() {
  const dang = DS.find((d) => d.ten === S.danhHieu);
  if (dang) S.danhHieuCo.add(dang.id);
  dangChay = true;
  xet();
}

// mỗi lần câu được: { suKien: map đang có sự kiện, cungBan: trong phòng có người chơi thật khác }
export function demCau({ suKien = false, cungBan = false } = {}) {
  if (suKien) S.demDanhHieu.suKien = (S.demDanhHieu.suKien || 0) + 1;
  if (cungBan) S.demDanhHieu.cungBan = (S.demDanhHieu.cungBan || 0) + 1;
}

// đeo danh hiệu đã có (tên hiện dưới tên người chơi); trả true nếu đổi được
export function deo(id) {
  const d = DS.find((x) => x.id === id);
  if (!d || !daCo(d)) return false;
  S.danhHieu = d.ten;
  return true;
}
