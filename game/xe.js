// Xe của người chơi (khoá `xe` của vat-pham/du-lieu.json, game/README.md mục Xe): mua ở showroom chị Hai, chọn xe đang dùng,
// lên xuống xe; xe đang cưỡi chạy nhanh hơn đi bộ `tocDo` lần và va chạm theo hộp thân xe `hop` (canh.js datXe).
// Trạng thái S.xe = { co: id đã mua, dang: id đang chọn, cuoi: đang cưỡi } phải có trong datNguoiMoi trước napS; cưỡi giữ qua
// đổi map (cổng, xe buýt) và tải lại trang. Không DOM: GUI ở xe-gui.js, hình ở xe-ve.js.
import { DUONG } from './du-lieu.js';
import { XeVe, taiXe } from './xe-ve.js';

// thông số va chạm, tốc độ của một xe cho canh.datXe (hopNho: hộp nhỏ nhất theo từng trục, dùng cho lưới tìm đường)
export const thongSoXe = (du) => ({
  id: du.id, toc: du.tocDo, hop: du.hop,
  hopNho: [Math.min(...Object.values(du.hop).map((h) => h[0])), Math.min(...Object.values(du.hop).map((h) => h[1]))],
});

// Gắn hình xe `id` (null: xuống xe) cho một diễn viên NhanVat: tải ảnh một lần, bỏ kết quả nếu trong lúc tải đã đổi xe khác.
// Trả về Promise xong khi hình đã gắn. Dùng chung cho người chơi và người chơi thật khác (choi-chung.js).
export async function ganXe(nv, du) {
  nv.xeMuon = du?.id || null;
  if (!du) {
    const cu = nv.xe;
    nv.datXe(null);
    cu?.huy();
    return;
  }
  if (nv.xe?.id === du.id) return;
  const mau = await taiXe(du, DUONG.goc);
  if (nv.destroyed || nv.xeMuon !== du.id) return;
  const cu = nv.xe;
  nv.datXe(new XeVe(mau));
  cu?.huy();
}

// gui: G.gui của gui-man.js (null khi máy tự tính); khu máy chủ quyết thì mua xe tính trước rồi gửi mua_xe.
export function taoXe({ S, VP, canh, nv, bao, doi, dangCau, gui = () => null }) {
  const ds = new Map(VP.xe.map((x) => [x.id, x]));
  let cu = null;
  function trangThai() {
    const t = (S.xe ||= { co: [], dang: '', cuoi: false });
    if (t === cu) return t;
    cu = t;
    t.co = [...new Set((Array.isArray(t.co) ? t.co : []).filter((id) => ds.has(id)))];
    t.dang = t.co.includes(t.dang) ? t.dang : t.co[0] || '';
    t.cuoi = !!t.cuoi && !!t.dang;
    return t;
  }
  const co = (id) => trangThai().co.includes(id);
  const dangCuoi = () => trangThai().cuoi;
  const dangChon = () => ds.get(trangThai().dang) || null;

  // Hình và luật đi theo S: cưỡi thì gắn xe lên nhân vật rồi mới đổi tốc độ, va chạm (không lướt nhanh khi chưa thấy xe).
  let lan = 0;
  async function apDung() {
    const t = trangThai();
    const du = t.cuoi ? ds.get(t.dang) : null;
    const so = ++lan;
    if (!du) canh.datXe(null);
    try {
      await ganXe(nv, du);
    } catch (e) {
      if (so !== lan) return;
      t.cuoi = false;
      canh.datXe(null);
      bao('Chưa tải được hình xe, thử lại sau nha.');
      doi();
      throw e;
    }
    if (so === lan && du) canh.datXe(thongSoXe(du));
  }

  function mua(id, npc) {
    const du = ds.get(id);
    const t = trangThai();
    if (!du || co(id)) return false;
    if (S.xu < du.gia) {
      bao(`Chưa đủ xu: cần ${du.gia.toLocaleString('vi-VN')} xu.`);
      return false;
    }
    S.xu -= du.gia;
    t.co.push(id);
    t.dang = id;
    gui('mua_xe', { p_npc: npc, p_id: id });
    bao(`Đã mua <b>${du.ten}</b>! ${window.matchMedia('(pointer: coarse)').matches ? 'Chạm <b>nút xe</b> trên màn' : 'Bấm <b>X</b> hoặc nút xe'} để lên xe.`);
    doi();
    return true;
  }

  function chon(id) {
    const t = trangThai();
    if (!co(id) || t.dang === id) return;
    t.dang = id;
    if (t.cuoi) apDung().catch(() => {});
    doi();
  }

  // Lên xe: chỉ trên map lưới ô, không đang câu, không đang chuyển map; xe phải đứng vừa chỗ (hộp nhỏ nhất của xe): chỗ đang đứng
  // chật (sát quầy, sát người) thì dắt bộ ra chỗ vừa xe gần nhất rồi lên; không có chỗ nào gần thì báo.
  function len(daDat = false) {
    const t = trangThai();
    const du = dangChon();
    if (!du) {
      bao(`Chưa có xe. Ghé <b>chị Hai</b> ở showroom xe Phố Cầu Son nha!`);
      return false;
    }
    if (t.cuoi) return true;
    if (canh.T.chuyen || !canh.T.M) return false;
    if (dangCau()) {
      bao('Cất cần rồi mới lên xe được.');
      return false;
    }
    if (!canh.T.M.o) {
      bao('Chỗ này chưa chạy xe được.');
      return false;
    }
    const so = thongSoXe(du);
    if (!canh.xeVua(nv.x, nv.y, so)) {
      const p = !daDat && canh.choXe(nv.x, nv.y, so);
      if (!p || !canh.diToiDiem(p.x, p.y, () => len(true))) {
        bao('Chỗ này chật quá, ra chỗ rộng hơn rồi lên xe nha.');
        return false;
      }
      bao(`Dắt ${du.ten.toLowerCase()} ra chỗ rộng...`);
      return false;
    }
    t.cuoi = true;
    apDung().catch(() => {});
    doi();
    return true;
  }

  function xuong() {
    const t = trangThai();
    if (!t.cuoi) return;
    t.cuoi = false;
    apDung().catch(() => {});
    doi();
  }

  const doiCuoi = () => (dangCuoi() ? xuong() : len());
  // xe đang cưỡi cho presence (choi-chung.js): id hoặc null
  const hoSo = () => (dangCuoi() ? trangThai().dang : null);
  // bản lưu đang cưỡi: gắn lại xe sau khi nạp
  if (dangCuoi()) apDung().catch(() => {});
  return { ds: [...ds.values()], co, dangCuoi, dangChon, mua, chon, len, xuong, doiCuoi, hoSo };
}
