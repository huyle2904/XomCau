// Nhà riêng (tai-lieu/thiet-ke/thiet-ke-game.md mục 7, game/README.md mục 6 "Nhà riêng"): mỗi người tối đa một nhà, mua và nâng
// cấp ở cô Út Nội Thất (Phố Cầu Son), vào nhà mình qua cổng Xóm Nhà ở Bến Cây Gạo (cổng `den: { map: 'nha' }`: map ảo, giaiDich giải
// ra map nhà theo cấp, `nha[].map` của vat-pham/du-lieu.json), ra về qua cổng `cua` của map nhà. Nội thất (`noiThat[]`) đặt như vật
// map có chặn, xếp theo y (canh.datVatDat). Trong nhà không câu cá, xe đỗ ngoài cửa (xuống xe khi vào).
// Trạng thái (datNguoiMoi trước napS): S.nha = null | { cap, noiThat: [{ id, x, y, lat }], tv: { video, batDau } | null, quyen },
// quyen 'ban-be' | 'moi-nguoi' | 'khoa'; S.khoNoiThat = { id: số món trong kho }.
// Chơi chung: dòng của mình trong bảng `nha` (mọi người đọc, chủ ghi: supabase/migrations/20261004120000_nha.sql) để khách dựng nội
// thất; nhà là map chung 'nha-<uid chủ>' (kênh 'nha:<khu>:<uid>', mang.js), tối đa 8 người, máy chủ kiểm quyền vào nhà. Chủ đổi
// nội thất, TV, quyền thì ghi bảng rồi gửi tin `nha` { k: 'doi' } trên kênh nhà: khách đọc lại bảng (chỉ tin bảng, không tin nội
// dung tin), quyền đổi thì hỏi máy chủ còn chỗ không (mất chỗ là bị mời ra).
// Không DOM: GUI (cửa hàng cô Út, trang trí, màn Nhà) ở nha-gui.js, TV YouTube ở tv.js.
import { DUONG } from './du-lieu.js';

export const QUYEN = ['ban-be', 'moi-nguoi', 'khoa'];
export const BUOC_DAT = 4; // ô: lưới đặt đồ (bấm, chạm bám về bội số này)
const CACH_CUA = 16; // ô: hộp chân đồ trên sàn cách vùng cổng cửa ít nhất chừng này (không chặn cửa)
const DOC_LAI_GIAY = 1.5; // khách đọc lại bảng nhà nhiều nhất mỗi chừng này giây (tin `doi` dồn dập)

// lớp của món: 'tuong' (nhom 'tranh': tranh, lịch, đồng hồ, gương, chỉ treo trong `nha.tuongTreo` của map nhà), 'nen' (nhom
// 'tham': thảm, chiếu, dưới mọi vật và người, đồ khác đặt chồng lên được), 'san' (còn lại: trong `nha.san`). Đồ sàn không chặn
// (`chan: false`: đèn dầu, đồ để bàn) đặt chồng lên đồ có chặn được (đứng trên giường, bàn) và vẽ trên đồ đó.
export const lopMon = (m) => (m.nhom === 'tranh' ? 'tuong' : m.nhom === 'tham' ? 'nen' : 'san');
// Hình học món (vat-pham/du-lieu.json noiThat, vat-pham/README.md): ảnh `co` [w, h] px (1 px ảnh = 1 ô), hộp chân `kich` [w, h] ô
// có góc trên trái ở `neo` [x, y] px trong ảnh; `anhLat` là ảnh lật sẵn (hộp chân đối xứng gương), món `xoay` không có anhLat thì lật
// ảnh thường; `manHinh` [x, y, w, h] tính từ neo (y âm là phía trên hộp chân) là mặt màn tivi. Toạ độ món (x, y) trong noiThat là góc
// trên trái hộp chân (ảnh vẽ ở (x - neo[0], y - neo[1])), xếp lớp theo y + kich[1]; lật không đổi chỗ hộp chân.
// hộp chân [x0, y0, x1, y1] (ô thế giới) của món m đặt tại (x, y)
export function hopChan(m, x, y) {
  return [x, y, x + m.kich[0], y + m.kich[1]];
}
const giao = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
const trongHop = (a, b) => a[0] >= b[0] && a[1] >= b[1] && a[2] <= b[2] && a[3] <= b[3];
const hopXYWH = ([x, y, w, h]) => [x, y, x + w, y + h];
const urlGoc = (f) => new URL(f, DUONG.goc).href;
export const urlMon = (m) => urlGoc(m.anh);
// Ảnh để vẽ món ở (x, y) trên cảnh (canh.datVatDat neo ở đáy trái hộp chân (x, y + kich[1])): { url, neo (điểm ảnh đặt ở đáy trái
// hộp chân), lat (lật ảnh quanh neo), chan (hộp chặn quanh neo, theo chiều lật của canh), manHinh (mặt tivi trong ảnh vẽ ra) }
export function hinhMon(m, lat = false) {
  const [w, h] = m.kich;
  const [nx, ny] = m.neo || [Math.floor((m.co[0] - w) / 2), m.co[1] - h];
  const mh = m.manHinh && [nx + m.manHinh[0], ny + m.manHinh[1], m.manHinh[2], m.manHinh[3]];
  if (lat && m.anhLat) {
    return { url: urlGoc(m.anhLat), neo: [m.co[0] - nx - w, ny + h], lat: false, chan: [0, -h, w, 0], manHinh: mh && [m.co[0] - mh[0] - mh[2], mh[1], mh[2], mh[3]] };
  }
  // lật bằng ảnh thường (scale -1 quanh neo): neo ở mép phải hộp chân trong ảnh để hộp chân vẫn nằm ở [x, x + w]
  if (lat) return { url: urlMon(m), neo: [nx + w, ny + h], lat: true, chan: [-w, -h, 0, 0], manHinh: mh };
  return { url: urlMon(m), neo: [nx, ny + h], lat: false, chan: [0, -h, w, 0], manHinh: mh };
}
const so = (n) => n.toLocaleString('vi-VN');
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const LY = {
  ngoai: 'Ra ngoài nhà rồi', san: 'Phải đặt trên sàn', tuong: 'Đồ này treo trên tường', cua: 'Đừng chặn cửa nha',
  de: 'Đè lên món khác rồi', nguoi: 'Có người đang đứng đó', cap: 'Cần nhà cấp cao hơn',
};

// gui(tên hàm, tham số): lệnh kinh tế máy chủ (gui-man.js gui), null khi máy tự tính; mayChu(): khu đang do máy chủ quyết kinh tế.
export function taoNha({ S, VP, canh, nv, xe, tv, bayGio, bao, doi, ghiLoi, gui = () => null, mayChu = () => false }) {
  const MON = new Map((VP.noiThat || []).map((m) => [m.id, m]));
  const CAP = [...(VP.nha || [])].sort((a, b) => a.cap - b.cap);
  const capNha = (c) => CAP.find((n) => n.cap === c) || null;
  const laMapNha = (id) => CAP.some((n) => n.map === id);
  let choiChung = null; // nối sau (ketChoiChung): mạng, kênh nhà
  let cho = null; // nhà sắp vào (đặt trước khi chuyển map, dùng ở khiDoiMap): { laChu, chu, ten, cap, noiThat, tv, quyen }
  let dangDat = []; // vật nội thất trên cảnh của nhà đang đứng (canh.datVatDat), khoa = chỉ số trong M.nha.noiThat
  const ngheDoi = new Set(); // GUI vẽ lại khi trạng thái nhà, cảnh nội thất đổi

  // ---------- trạng thái ----------
  const locMon = (ds) => (Array.isArray(ds) ? ds : [])
    .filter((v) => MON.has(v?.id) && Number.isFinite(Number(v.x)) && Number.isFinite(Number(v.y)))
    .map((v) => ({ id: v.id, x: Math.round(Number(v.x)), y: Math.round(Number(v.y)), lat: !!v.lat && !!MON.get(v.id).xoay }));
  const locTv = (t) => (t && typeof t.video === 'string' && /^[A-Za-z0-9_-]{11}$/.test(t.video) && Number.isFinite(Number(t.batDau)) ? { video: t.video, batDau: Number(t.batDau) } : null);
  function chuan() {
    const n = S.nha;
    S.nha = n && typeof n === 'object' && capNha(n.cap)
      ? { cap: n.cap, noiThat: locMon(n.noiThat), tv: locTv(n.tv), quyen: QUYEN.includes(n.quyen) ? n.quyen : 'ban-be' }
      : null;
    const k = S.khoNoiThat && typeof S.khoNoiThat === 'object' ? S.khoNoiThat : {};
    S.khoNoiThat = Object.fromEntries(Object.entries(k).filter(([id, v]) => MON.has(id) && Number(v) > 0).map(([id, v]) => [id, Math.floor(Number(v))]));
  }
  // Kinh tế máy chủ: máy chủ giữ S.nha.cap và S.noiThatCo { id: số món đã mua }; kho = đã mua - đang bày, món bày quá số đã mua
  // thì bỏ (bản lưu sửa tay). Trả true nếu nhà hay kho đổi.
  function theoMayChu() {
    if (!mayChu() || !S.noiThatCo) return false;
    const truoc = JSON.stringify([S.nha, S.khoNoiThat]);
    const co = S.noiThatCo;
    const bay = {};
    if (S.nha) S.nha.noiThat = S.nha.noiThat.filter((v) => (bay[v.id] = (bay[v.id] || 0) + 1) <= (co[v.id] || 0));
    S.khoNoiThat = Object.fromEntries(Object.entries(co).map(([id, n]) => [id, n - Math.min(n, bay[id] || 0)]).filter(([id, n]) => n > 0 && MON.has(id)));
    return JSON.stringify([S.nha, S.khoNoiThat]) !== truoc;
  }
  chuan();
  theoMayChu();
  // kinh-te.js vừa chép ảnh máy chủ (nhà, nội thất đã mua): dựng lại kho, ghi bảng nếu đổi; đang ở nhà mình mà nhà, kho đổi hay
  // cấp khác map đang đứng (máy chủ từ chối nâng cấp) thì dựng lại
  function apKinhTe() {
    chuan();
    const doiKho = theoMayChu();
    const M = canh.T.M;
    if (!doiKho && !(M?.nha?.laChu && M.nha.cap !== S.nha?.cap)) return;
    if (doiKho) daDoi();
    sauNap();
  }
  function daDoi({ luu = true, bang = true } = {}) {
    if (luu) doi();
    if (bang) ghiBang();
    for (const f of ngheDoi) f();
  }

  // ---------- mua, nâng cấp, mua đồ ----------
  function muaNha(npc) {
    if (S.nha || !CAP.length) return false;
    const n = CAP[0];
    if (S.xu < n.gia) {
      bao(`Chưa đủ xu: cần <b>${so(n.gia)} xu</b>.`);
      return false;
    }
    S.xu -= n.gia;
    S.nha = { cap: n.cap, noiThat: [], tv: null, quyen: 'ban-be' };
    const hua = gui('mua_nha', { p_npc: npc || null });
    bao(`Đã mua <b>${esc(n.ten)}</b>! Vào cổng <b>Xóm Nhà</b> ở Bến Cây Gạo để về nhà.`);
    daDoi({ bang: !hua });
    hua?.then((kq) => kq?.ok && ghiBang(true)); // bảng nhà kiểm theo nhà máy chủ đã ghi
    return true;
  }
  function nangCap(npc) {
    const n = S.nha && capNha(S.nha.cap + 1);
    if (!n) return false;
    if (S.xu < n.gia) {
      bao(`Chưa đủ xu: cần <b>${so(n.gia)} xu</b>.`);
      return false;
    }
    S.xu -= n.gia;
    S.nha.cap = n.cap;
    const hua = gui('nang_nha', { p_npc: npc || null });
    bao(`Nhà đã lên <b>${esc(n.ten)}</b>! Đồ đạc giữ nguyên, món nào không vừa chỗ thì về kho.`);
    daDoi({ bang: !hua });
    // đang ở trong nhà mình: dọn sang nhà mới ngay (kinh tế máy chủ: khi máy chủ nhận)
    const don = () => canh.T.M?.nha?.laChu && !canh.T.chuyen && S.nha?.cap === n.cap && canh.batDauChuyen(denNhaToi());
    if (hua) hua.then((kq) => kq?.ok && (ghiBang(true), don()));
    else don();
    return true;
  }
  function muaMon(id, npc) {
    const m = MON.get(id);
    if (!m) return false;
    if (!S.nha) {
      bao('Mua nhà trước rồi mới sắm đồ nha.');
      return false;
    }
    if (m.capNha > S.nha.cap) {
      bao(`<b>${esc(m.ten)}</b> cần nhà cấp ${m.capNha}.`);
      return false;
    }
    if (S.xu < m.gia) {
      bao(`Chưa đủ xu: cần <b>${so(m.gia)} xu</b>.`);
      return false;
    }
    S.xu -= m.gia;
    S.khoNoiThat[id] = (S.khoNoiThat[id] || 0) + 1;
    if (mayChu()) S.noiThatCo = { ...S.noiThatCo, [id]: (S.noiThatCo?.[id] || 0) + 1 };
    gui('mua_noi_that', { p_npc: npc || null, p_id: id });
    bao(`Đã mua <b>${esc(m.ten)}</b>, cất trong kho. Về nhà bấm <b>Trang trí</b> để đặt.`);
    daDoi({ bang: false });
    return true;
  }
  const soMon = (id) => (S.khoNoiThat[id] || 0) + (S.nha?.noiThat.filter((v) => v.id === id).length || 0);

  // ---------- vào, ra nhà ----------
  // đích chuyển map về nhà mình (cổng Xóm Nhà, tải lại trang, ?nha=1, vừa nâng cấp); vao: chỗ đứng đã lưu trong nhà
  function denNhaToi(vao = null) {
    cho = { laChu: true, chu: null, ten: '', cap: S.nha.cap, noiThat: S.nha.noiThat, tv: S.nha.tv, quyen: S.nha.quyen };
    return { map: capNha(S.nha.cap).map, ...(vao ? { vao } : { cong: 'cua' }), ten: 'nhà của bạn' };
  }
  // cổng tới map ảo 'nha' (canh.giaiDich): chưa có nhà thì báo, đứng nghỉ ở cổng
  function giaiDich(den) {
    if (den.map !== 'nha') return null;
    if (!S.nha) {
      bao('Bạn chưa có nhà. Ghé <b>cô Út</b> ở Phố Cầu Son mua nhà nha!');
      return null;
    }
    return denNhaToi();
  }
  // tới nhà bạn (bảng Bạn bè "Tới nhà bạn", nhận lời mời qua nhà): đọc bảng nhà, hỏi máy chủ có vào được không rồi mới đi xe
  async function denNhaBan({ chu, ten }) {
    const mang = choiChung?.mang;
    if (!mang) return bao('Đang tắt chơi chung, chưa qua nhà bạn được.');
    if (canh.T.chuyen) return;
    if (chu === mang.uid) {
      if (!S.nha) return bao('Bạn chưa có nhà.');
      if (!canh.T.M?.nha?.laChu) canh.batDauChuyen(denNhaToi());
      return;
    }
    if (canh.T.M?.idMang === `nha-${chu}`) return bao(`Bạn đang ở nhà <b>${esc(ten)}</b> rồi.`);
    const { data, error } = await mang.doc('nha', 'uid,cap,noi_that,tv,quyen', { uid: chu });
    if (error) return bao('Chưa qua nhà bạn được, thử lại sau nha.');
    const r = data?.[0];
    if (!r || !capNha(r.cap)) return bao(`<b>${esc(ten)}</b> chưa có nhà.`);
    const kq = await mang.rpc('vao_nha', { p_phien: mang.phien, p_khu: mang.khu, p_chu: chu });
    if (kq.error) return bao(/nha day/.test(kq.error.message) ? `Nhà <b>${esc(ten)}</b> đang đủ 8 người, chờ chút nha.` : `Nhà <b>${esc(ten)}</b> đang khoá cửa.`);
    if (canh.T.chuyen) return;
    cho = { laChu: false, chu, ten, cap: r.cap, noiThat: locMon(r.noi_that), tv: locTv(r.tv), quyen: r.quyen };
    canh.batDauChuyen({ map: capNha(r.cap).map, cong: 'cua', ten: `nhà ${ten}` });
  }
  const raVe = () => !canh.T.chuyen && canh.batDauChuyen({ map: 'ben-ong-ba', cong: 'xom-nha' });

  // map vừa nạp (choi.js khiDoiMap, trước chơi chung): map nhà thì gắn nhà (chủ, nội thất, kênh), không thì dọn
  function khiDoiMap(M) {
    tv.tat();
    dangDat = [];
    if (!laMapNha(M.id)) {
      cho = null;
      for (const f of ngheDoi) f();
      return;
    }
    // nạp thẳng map nhà không qua cổng (link lạ): coi như nhà mình nếu có, không thì ra Bến Cây Gạo
    const p = cho || (S.nha ? (denNhaToi(), cho) : null);
    cho = null;
    if (!p || capNha(p.cap)?.map !== M.id) {
      setTimeout(raVe, 0);
      return;
    }
    M.nha = p;
    M.ten = p.laChu ? 'Nhà của bạn' : `Nhà ${p.ten}`;
    M.mapLuu = p.laChu ? 'nha' : 'ben-ong-ba'; // tải lại trang trong nhà bạn thì về Bến Cây Gạo
    M.kenh = async () => {
      const u = p.chu || (await choiChung?.mang?.layUid());
      return u ? `nha-${u}` : null;
    };
    if (xe?.dangCuoi()) xe.xuong(); // xe đỗ ngoài cửa
    if (p.laChu) kiemLai(M);
    veNoiThat(M);
    tv.vaoNha();
    for (const f of ngheDoi) f();
  }

  // ---------- nội thất trên cảnh ----------
  // Vùng đặt của map nhà (khoá `nha` của JSON map nhà, map/README.md): `san` [x, y, w, h] sàn đặt đồ, `tuongTreo` [[x, y, w, h]] dải
  // tường treo tranh, `camDat` [[x, y, w, h]] chỗ cấm đặt (trước cửa). Map nhà không có `nha.san` thì sàn là vùng đi được gốc.
  function vungDat(M) {
    if (M.vungDat) return M.vungDat;
    const n = M.def.nha || {};
    const ds = (v) => (Array.isArray(v?.[0]) ? v : v ? [v] : []).map(hopXYWH);
    M.vungDat = { san: ds(n.san), tuong: ds(n.tuongTreo), cam: ds(n.camDat) };
    return M.vungDat;
  }
  // ô (x, y) trên sàn gốc của map nhà (vùng đi được, ngoài hộp chặn vật vẽ sẵn): khi map không có `nha.san`
  const trenSan = (M, x, y) => M.vaCham.trongVungDiDuoc(x, y) && !M.hopVat.some((h) => x >= h[0] && x < h[2] && y >= h[1] && y < h[3]);
  // Món m đặt ở (x, y) trên map nhà M được không, so với các món ds (bỏ qua chỉ số boQua: món đang dời). Trả '' nếu được, không thì
  // khoá lý do (LY). nguoi: kiểm cả người đang đứng (đặt lúc trang trí; kiểm lại lúc nạp thì không).
  // Đè nhau: đồ treo với đồ treo, thảm với thảm, đồ sàn có chặn với nhau, đồ sàn không chặn với nhau; đồ không chặn (đèn dầu) đứng
  // trên đồ có chặn (giường, bàn) được.
  function kiemCho(M, ds, m, x, y, { boQua = -1, nguoi = true } = {}) {
    const h = hopChan(m, x, y);
    const lop = lopMon(m);
    const V = vungDat(M);
    if (h[0] < 0 || h[1] < 0 || h[2] > M.rong || h[3] > M.cao) return 'ngoai';
    if (S.nha && M.nha?.laChu && m.capNha > S.nha.cap) return 'cap';
    if (lop === 'tuong') {
      if (!V.tuong.some((t) => trongHop(h, t))) return 'tuong';
    } else {
      if (V.san.length) {
        if (!V.san.some((t) => trongHop(h, t))) return 'san';
      } else {
        for (let yy = h[1]; yy < h[3]; yy += 2) for (let xx = h[0]; xx < h[2]; xx += 2) if (!trenSan(M, xx + 0.5, yy + 0.5)) return 'san';
        for (let yy = h[1]; yy < h[3]; yy += 2) if (!trenSan(M, h[2] - 0.5, yy + 0.5)) return 'san';
        for (let xx = h[0]; xx < h[2]; xx += 2) if (!trenSan(M, xx + 0.5, h[3] - 0.5)) return 'san';
      }
      if (M.hopVat.some((t) => giao(h, t))) return 'san';
      if (V.cam.some((t) => giao(h, t))) return 'cua';
      for (const c of M.cong) {
        const v = c.vung;
        if (giao(h, [v.x - CACH_CUA, v.y - CACH_CUA, v.x + v.w + CACH_CUA, v.y + v.h + CACH_CUA])) return 'cua';
      }
      if (nguoi && m.chan && lop === 'san') {
        const chan = (p) => [p.x - 8, p.y - 4, p.x + 8, p.y + 4];
        if (giao(h, chan(nv)) || M.npcs.some((n) => n.that && !n.roi && giao(h, chan(n.nv)))) return 'nguoi';
      }
    }
    for (let i = 0; i < ds.length; i++) {
      if (i === boQua) continue;
      const k = MON.get(ds[i].id);
      if (!k || lopMon(k) !== lop || (lop === 'san' && !k.chan !== !m.chan)) continue;
      if (giao(h, hopChan(k, ds[i].x, ds[i].y))) return 'de';
    }
    return '';
  }
  // nạp nhà mình (vừa nâng cấp, bản lưu gộp từ máy khác): món không còn đặt được thì về kho
  function kiemLai(M) {
    const giu = [];
    let ve = 0;
    for (const v of S.nha.noiThat) {
      if (kiemCho(M, giu, MON.get(v.id), v.x, v.y, { nguoi: false })) {
        S.khoNoiThat[v.id] = (S.khoNoiThat[v.id] || 0) + 1;
        ve++;
      } else giu.push(v);
    }
    if (!ve) return;
    S.nha.noiThat = giu;
    M.nha.noiThat = giu;
    bao(`${ve} món không vừa chỗ trong nhà này, đã cất vào kho.`);
    daDoi();
  }
  // vật cho canh.datVatDat của món v (thứ i): neo ở đáy trái hộp chân; đồ sàn không chặn đứng trên đồ có chặn thì vẽ trên đồ đó
  function vatCanh(M, v, i) {
    const m = MON.get(v.id);
    const lop = lopMon(m);
    const hm = hinhMon(m, v.lat);
    const h = hopChan(m, v.x, v.y);
    let z = h[3];
    if (lop === 'san' && !m.chan) {
      for (const w of M.nha.noiThat) {
        const k = MON.get(w.id);
        const hk = k && lopMon(k) === 'san' && k.chan && hopChan(k, w.x, w.y);
        if (hk && giao(h, hk)) z = Math.max(z, hk[3] + 1);
      }
    }
    return { khoa: i, url: hm.url, neo: hm.neo, chan: m.chan && lop === 'san' ? [hm.chan] : null, x: v.x, y: h[3], lat: hm.lat, nen: lop === 'nen', z };
  }
  // đặt lại cả nội thất của nhà đang đứng lên cảnh
  let lanVe = 0;
  async function veNoiThat(M = canh.T.M) {
    if (!M?.nha) return;
    const lan = ++lanVe;
    const kq = await canh.datVatDat(M.nha.noiThat.map((v, i) => vatCanh(M, v, i)));
    if (lan !== lanVe || canh.T.M !== M) return;
    dangDat = kq;
    tv.datTivi(tiviDangDat(M));
    for (const f of ngheDoi) f();
  }
  // tivi đầu tiên đã đặt (món có `manHinh`): { manHinh (px trong ảnh đang vẽ), q (vật trên cảnh), tv } cho tv.js, hoặc null
  function tiviDangDat(M = canh.T.M) {
    if (!M?.nha) return null;
    for (const q of dangDat) {
      const v = M.nha.noiThat[q.khoa];
      const m = MON.get(v?.id);
      if (m?.manHinh) return { manHinh: hinhMon(m, v.lat).manHinh, q, tv: M.nha.tv };
    }
    return null;
  }
  // món nội thất có hình chứa điểm (x, y), món trước (y lớn) được trước, thảm sau cùng: chỉ số trong noiThat hoặc -1
  function monTai(x, y) {
    let tot = null;
    for (const q of dangDat) {
      const a = q.anh;
      if (x < a[0] || x >= a[2] || y < a[1] || y >= a[3]) continue;
      const diem = (q.nen ? -1e7 : 0) + q.sp.zIndex;
      if (!tot || diem > tot.diem) tot = { diem, i: q.khoa };
    }
    return tot ? tot.i : -1;
  }
  const vatDat = (i) => dangDat.find((q) => q.khoa === i) || null;

  // ---------- đổi đồ trong nhà mình (trang trí) ----------
  // đặt món id (từ kho, tu = 'kho'; hay dời món thứ tu) ở (x, y, lat); trả '' nếu xong, không thì lý do
  function datMon(id, tu, x, y, lat) {
    const M = canh.T.M;
    const m = MON.get(id);
    if (!M?.nha?.laChu || !m) return 'ngoai';
    const ly = kiemCho(M, S.nha.noiThat, m, x, y, { boQua: tu === 'kho' ? -1 : tu });
    if (ly) return ly;
    const v = { id, x, y, lat: !!lat && !!m.xoay };
    if (tu === 'kho') {
      if (!(S.khoNoiThat[id] > 0)) return 'ngoai';
      S.khoNoiThat[id] -= 1;
      if (!S.khoNoiThat[id]) delete S.khoNoiThat[id];
      S.nha.noiThat.push(v);
    } else S.nha.noiThat[tu] = v;
    M.nha.noiThat = S.nha.noiThat;
    veNoiThat(M);
    daDoi();
    return '';
  }
  // cất món thứ i về kho
  function catMon(i) {
    const M = canh.T.M;
    const v = S.nha?.noiThat[i];
    if (!M?.nha?.laChu || !v) return;
    S.nha.noiThat.splice(i, 1);
    S.khoNoiThat[v.id] = (S.khoNoiThat[v.id] || 0) + 1;
    M.nha.noiThat = S.nha.noiThat;
    veNoiThat(M);
    daDoi();
  }

  // ---------- quyền vào nhà, TV ----------
  function datQuyen(q) {
    if (!S.nha || !QUYEN.includes(q) || S.nha.quyen === q) return;
    S.nha.quyen = q;
    if (canh.T.M?.nha?.laChu) canh.T.M.nha.quyen = q;
    daDoi();
  }
  // id video YouTube từ link (youtu.be, watch?v=, shorts, embed, live, m.youtube) hoặc id 11 ký tự; sai thì null
  function idVideo(s) {
    const t = String(s || '').trim();
    if (/^[A-Za-z0-9_-]{11}$/.test(t)) return t;
    try {
      const u = new URL(/^https?:\/\//i.test(t) ? t : `https://${t}`);
      if (!/(^|\.)youtube\.com$|(^|\.)youtu\.be$|(^|\.)youtube-nocookie\.com$/.test(u.hostname)) return null;
      const id = u.hostname.endsWith('youtu.be') ? u.pathname.slice(1) : u.searchParams.get('v') || /^\/(?:shorts|embed|live|v)\/([^/?#]+)/.exec(u.pathname)?.[1];
      return /^[A-Za-z0-9_-]{11}$/.test(id || '') ? id : null;
    } catch {
      return null;
    }
  }
  // chủ đặt video (link hoặc id); trả '' nếu xong, không thì lý do
  function datVideo(link) {
    const M = canh.T.M;
    if (!M?.nha?.laChu) return 'Chỉ chủ nhà mới đổi được kênh.';
    if (!tiviDangDat(M)) return 'Đặt một cái tivi trong nhà trước đã nha.';
    const video = idVideo(link);
    if (!video) return 'Link chưa đúng: dán link YouTube (youtube.com, youtu.be) hoặc mã video.';
    S.nha.tv = { video, batDau: Math.round(bayGio()) };
    M.nha.tv = S.nha.tv;
    tv.datTivi(tiviDangDat(M));
    daDoi();
    return '';
  }
  function tatVideo() {
    const M = canh.T.M;
    if (!S.nha?.tv) return;
    S.nha.tv = null;
    if (M?.nha?.laChu) {
      M.nha.tv = null;
      tv.datTivi(tiviDangDat(M));
    }
    daDoi();
  }
  // tv.js báo video không phát nhúng được: chủ tắt TV (khách khỏi gặp video hỏng), khách chỉ tắt ở máy mình
  function videoLoi() {
    if (canh.T.M?.nha?.laChu) tatVideo();
  }

  // ---------- mạng: bảng nhà, kênh nhà ----------
  let henGhi = 0;
  let dangGhi = false;
  let ghiLai = false;
  function ghiBang(nhanh = false) {
    if (!choiChung?.mang) return;
    clearTimeout(henGhi);
    henGhi = setTimeout(ghiNgay, nhanh ? 0 : 1200);
  }
  async function ghiNgay() {
    const mang = choiChung?.mang;
    if (!mang) return;
    if (dangGhi) {
      ghiLai = true;
      return;
    }
    dangGhi = true;
    try {
      const uid = await mang.layUid();
      if (!uid) return;
      const n = S.nha;
      // kinh tế máy chủ: ghi qua ghi_nha để kiem_nha so với nhà, nội thất đã mua ở khu này
      const { error } = !n
        ? await mang.xoaDong('nha', { uid })
        : mayChu()
          ? await mang.rpc('ghi_nha', { p_khu: mang.khu, p_cap: n.cap, p_noi_that: n.noiThat, p_tv: n.tv, p_quyen: n.quyen })
          : await mang.ghiDe('nha', { uid, cap: n.cap, noi_that: n.noiThat, tv: n.tv, quyen: n.quyen });
      if (error) {
        ghiLoi(`nhà: chưa ghi được bảng nhà (${error.message})`);
        return;
      }
      if (canh.T.M?.nha?.laChu) choiChung.guiNha({ k: 'doi' });
    } finally {
      dangGhi = false;
      if (ghiLai) {
        ghiLai = false;
        ghiNgay();
      }
    }
  }
  // khách: đọc lại bảng nhà đang đứng (tin `doi` của chủ), dựng lại nội thất, TV; quyền đổi thì hỏi máy chủ còn chỗ không
  let tDocLai = -1e9;
  let henDoc = 0;
  async function docLai() {
    const M = canh.T.M;
    const mang = choiChung?.mang;
    if (!M?.nha || M.nha.laChu || !mang) return;
    const cho_ = performance.now() - tDocLai;
    if (cho_ < DOC_LAI_GIAY * 1000) {
      clearTimeout(henDoc);
      henDoc = setTimeout(docLai, DOC_LAI_GIAY * 1000 - cho_);
      return;
    }
    tDocLai = performance.now();
    const { data, error } = await mang.doc('nha', 'uid,cap,noi_that,tv,quyen', { uid: M.nha.chu });
    if (error || canh.T.M !== M) return;
    const r = data?.[0];
    if (!r) {
      bao(`<b>${esc(M.nha.ten)}</b> vừa dọn nhà, bạn ra về nha.`);
      return raVe();
    }
    if (r.cap !== M.nha.cap) {
      bao(`Nhà <b>${esc(M.nha.ten)}</b> vừa nâng cấp, mời bạn ra ngoài rồi vào lại nha.`);
      return raVe();
    }
    const quyenDoi = r.quyen !== M.nha.quyen;
    Object.assign(M.nha, { noiThat: locMon(r.noi_that), tv: locTv(r.tv), quyen: r.quyen });
    veNoiThat(M);
    if (quyenDoi && !(await mang.conCho()) && canh.T.M === M) {
      bao(`<b>${esc(M.nha.ten)}</b> vừa khoá cửa, bạn ra về nha.`);
      raVe();
    }
  }
  function nhanTin(id, m) {
    if (m.k === 'doi') docLai();
  }
  // máy chủ không cho vào nhà đang đứng (bị đổi quyền, đủ người khi vào lại): ra Bến Cây Gạo
  function biTuChoi(map, ly) {
    const M = canh.T.M;
    if (!M?.nha || M.idMang !== map) return;
    bao(ly === 'day' ? 'Nhà đã đủ 8 người, bạn ra ngoài chờ chút nha.' : `Nhà <b>${esc(M.nha.ten)}</b> đang khoá cửa, bạn ra về nha.`);
    raVe();
  }
  function ketChoiChung(cc) {
    choiChung = cc;
    cc.ketNha({ nhanTin, biTuChoi });
    ghiBang(true); // đồng bộ bảng với bản lưu (đổi lúc ngoại tuyến, chơi lại từ đầu thì xoá dòng)
  }
  // bản lưu vừa gộp với máy khác (luu-may.js apDung): chuẩn lại, đang ở nhà mình thì dựng lại theo bản gộp
  function sauNap() {
    chuan();
    const M = canh.T.M;
    if (!M?.nha?.laChu) return;
    if (!S.nha) return raVe();
    if (capNha(S.nha.cap).map !== M.id) return canh.batDauChuyen(denNhaToi());
    Object.assign(M.nha, { cap: S.nha.cap, noiThat: S.nha.noiThat, tv: S.nha.tv, quyen: S.nha.quyen });
    kiemLai(M);
    veNoiThat(M);
  }

  return {
    MON, CAP, capNha, laMapNha, soMon, kiemCho, datMon, catMon, monTai, vatDat, LY,
    muaNha, nangCap, muaMon, denNhaToi, denNhaBan, giaiDich, khiDoiMap, raVe,
    datQuyen, datVideo, tatVideo, videoLoi, idVideo, tiviDangDat, ketChoiChung,
    zMon: (v) => vatCanh(canh.T.M, v, -1).z, // lớp vẽ của món v nếu đặt (đèn trên giường vẽ trên giường): bóng lúc trang trí
    sauNap,
    apKinhTe, // kinh-te.js khiAp
    // nhà đang đứng (M.nha) hoặc null; laChu: đang ở nhà mình
    dangO: () => canh.T.M?.nha || null,
    nghe: (f) => {
      ngheDoi.add(f);
      return () => ngheDoi.delete(f);
    },
  };
}
