// GUI của game Xóm Câu (index.html): dữ liệu dùng trong màn (loài, cần, mồi, trạng thái người chơi) + vẽ hộp thoại, tủ đồ,
// chọn mồi, bảng tin, loa phường, bảng Việc (nhiệm vụ), danh hiệu, thẻ khoe. Sinh vật, vật phẩm, NPC đọc từ JSON (du-lieu.js);
// luật game (bậc độ hiếm, điểm) ở đây và bac-hiem.js; luật nhiệm vụ ở nhiem-vu.js, danh hiệu ở danh-hieu.js; thẻ khoe vẽ ở
// the-share.js.
// Game nối vào bằng ket({ rig, nv, goi }); móc trong `goi`: khopPixel, chuHud, vaoGame, apCaiDat, moCho, diMap, choiLai,
// khiDoi, banDoNho, gocNhin, cong (trang đăng nhập, đăng ký trên màn chào: tai-khoan.js veCong), loiMoi (link mời lúc mở game),
// linkMoi (link vào map đang đứng), khiDoiMan,
// heSoKn (nhân kinh nghiệm mỗi con câu được: đồ uống rau má, quan-nuoc.js).
import { amThanh } from './am-thanh.js';
import { DIEM_HIEM, HIEM, KN_HIEM } from './bac-hiem.js';
import { KEO } from './luat-cau.js';
import { DUONG, TEN_GAME, TEN_MAP, anhIcon, taiDuLieu, taiNpcMap } from './du-lieu.js';
import { heSoGui } from './gui-co.js';
import { anhPixel } from './rig-nhan-vat.js';
import { anhMem } from './rig-mem.js';
import * as NV from './nhiem-vu.js';
import * as DH from './danh-hieu.js';
import { dungThe } from './the-share.js';
import { DEMO, DEMO_POOLS, IS_EN, LANG, fmtNum, setLang, tCa, tCan, tChiSo, tDo, tMapDesc, tMat, tMoi, tThu, tVatLieu, tXe, tr } from './i18n.js';

const { npc: NPC, vatPham: VP, sinhVat: SV } = await taiDuLieu();
const ICON = DUONG.icon;

const BAC = Object.keys(HIEM);

// ---------- loài ----------
// Bảng loài lấy từ sinh-vat/du-lieu.json; ở chế độ DEMO ánh xạ đúng 32 loài tiêu biểu sang 2 map mềm (bai-bien, lang-coi-xay).
const DEMO_VUNG_MAP = {};
if (DEMO) for (const [m, ds] of Object.entries(DEMO_POOLS)) for (const id of ds) DEMO_VUNG_MAP[id] = m;
export const LOAI = Object.entries(SV).map(([id, s]) => ({
  id,
  ...s,
  ten: tCa(id, 'ten', s.ten),
  noi: tCa(id, 'noi', s.noi),
  hanhVi: tCa(id, 'hanhVi', s.hanhVi),
  meme: tCa(id, 'meme', s.meme),
  goiY: tCa(id, 'goiY', s.goiY),
  vung: DEMO_VUNG_MAP[id] || s.map,
  cm: s.cm?.[1] ? s.cm : undefined,
}));
export const loai = (id) => LOAI.find((l) => l.id === id);

// ảnh thẻ nét: sinh vật ở sinh-vat/anh/the, vật phẩm (cần, skin, bạn đồng hành, xe) ở vat-pham/anh/the, bóng mục chưa mở ở the-bong
// (dựng bằng sinh-vat/cong-cu/xuat_the.py, cạnh dài tới 384 px); vẽ mịn, CSS `.anh-the` thu vừa khung, giữ tỉ lệ, căn giữa
const ID_VAT_PHAM = new Set([...VP.can, ...VP.skin, ...VP.banDongHanh, ...VP.xe].map((x) => x.id));
const anhThe = (id, { chuaMo = false, lop = '' } = {}) => {
  const d = ID_VAT_PHAM.has(id) ? DUONG.vatPham : DUONG.sinhVat;
  return `<img class="anh-the ${lop}" src="${chuaMo ? d.theBong : d.the}${id}.webp" alt="" decoding="async">`;
};

const DOT_BIEN_TEN = [['goc', tr('Original', 'Gốc')], ['vay-vang', tr('Gold Scale', 'Vảy Vàng')], ['do-tet', tr('Crimson', 'Đỏ Tết')], ['phat-sang', tr('Radiant', 'Phát Sáng')], ['bach-tang', tr('Albino', 'Bạch Tạng')], ['nhiem-xa', tr('Neon', 'Nhiễm Xạ')], ['pha-le', tr('Crystal', 'Pha Lê')]];
const CO_DOT_BIEN = ['ca-ro-dong', 'ca-chep']; // loài đã có đột biến; ảnh đột biến là ảnh thẻ tô lại bằng lớp `.db-<đột biến>` (gui-man.css)

// vật phẩm: cần, skin, mồi, vật liệu từ vat-pham/du-lieu.json
export const CAN = VP.can.map((c) => ({
  ...c,
  ten: tCan(c.id, 'ten', c.ten),
  hop: tCan(c.id, 'hop', c.hop),
  net: tCan(c.id, 'net', c.net),
  netKhoa: tCan(c.id, 'netKhoa', c.netKhoa),
  nguon: tCan(c.id, 'nguon', c.nguon),
  ...(DEMO ? { capMo: 0, gia: c.gia || (c.id === 'can-khuong-tu-nha' ? 25000 : 0) } : {}),
}));
export const SKIN = VP.skin.map((s) => ({
  ...s,
  ten: tCan(s.id, 'ten', s.ten),
  ghiChu: tCan(s.id, 'ghiChu', s.ghiChu),
  nguon: tCan(s.id, 'nguon', s.nguon),
  ...(DEMO ? { capMo: 0, gia: s.gia || 8000 } : {}),
}));
const MOI = VP.moi.map((m) => ({ ...m, ten: tMoi(m.id, 'ten', m.ten), ghiChu: tMoi(m.id, 'ghiChu', m.ghiChu), ...(DEMO ? { capMo: 0 } : {}) }));
const VAT_LIEU = VP.vatLieu.map((v) => ({ ...v, ten: tVatLieu(v.id, 'ten', v.ten), ghiChu: tVatLieu(v.id, 'ghiChu', v.ghiChu) }));
// Kỷ vật chưa có chỗ dùng (Nâng ngọc, skin, phao, đồ nhà, Cần Khương Tử Nha): bán vẫn cộng S.vatLieu, ẩn mọi chỗ hiện; bật: true
const HIEN_KY_VAT = false;
const KY_VAT = new Set(LOAI.map((l) => l.kyVat).filter(Boolean));

// Map của game: chế độ DEMO hiển thị 2 map 2D mềm (Bãi Biển & Làng Cối Xay Nước).
export const VUNG = DEMO
  ? [
      { id: 'bai-bien', ten: TEN_MAP['bai-bien'], cap: 1, mo: tMapDesc('bai-bien', 'Bãi biển nắng ấm cát vàng, rạn san hô, cầu cảng gỗ và nhiều loài sinh vật khe nứt.'), dacSan: 'bach-tuoc-con', anh: `${DUONG.goc}map/bai-bien/xem/map-toan-canh.png` },
      { id: 'lang-coi-xay', ten: TEN_MAP['lang-coi-xay'], cap: 1, mo: tMapDesc('lang-coi-xay', 'Làng cối xay nước ven suối, thác đá, vườn táo và nhiều loài cá nước ngọt quý hiếm.'), dacSan: 'ca-koi', anh: `${DUONG.goc}map/lang-coi-xay/xem/map-toan-canh.png` },
    ]
  : [
      { id: 'ben-ong-ba', ten: TEN_MAP['ben-ong-ba'], cap: 1, mo: 'Xóm ven sông của Ông Ba: bến đá, cầu tre, mương và ruộng lúa, cá đồng hiền cho người mới tập câu.', dacSan: 'ca-lia-thia' },
      { id: 'pho-cau-son', ten: TEN_MAP['pho-cau-son'], cap: 1, mo: 'Phố hồ của xóm: dãy cửa hàng của NPC, Hồ Son có Cầu Son và đảo tháp, đài phun nước, bờ kè sông, Cầu Phố.', dacSan: 'ca-koi' },
      { id: 'doi-thong-thac-bac', ten: TEN_MAP['doi-thong-thac-bac'], cap: 5, canHop: 'can-may', mo: 'Cao nguyên thông reo: Thác Bạc đổ xuống vực xanh ngọc, suối đá có đá kê và cầu treo, hồ thông có cầu gỗ và bè cá, cá nước lạnh khoẻ và hiếm.', dacSan: 'ca-hoi-van' },
    ];
// Map đang mở: sổ cá, hồ sơ, danh hiệu chỉ đếm loài của các map này (loài của map tạm gác, chưa dựng vẫn có trong LOAI để cá
// trong giỏ của bản lưu cũ còn bán được).
export const VUNG_MO = VUNG.filter((v) => !v.sapMo);
// Loài lễ hội (`map: 'le-hoi'`, trường `le` của sinh-vat/du-lieu.json) ra ở mọi map trong dịp lễ; sổ cá có tab riêng và đếm vào tổng.
export const VUNG_LE = { id: 'le-hoi', ten: tr('Festival', 'Lễ hội') };
export const LOAI_MO = LOAI.filter((l) => VUNG_MO.some((v) => v.id === l.vung) || (!DEMO && l.vung === VUNG_LE.id));
const soDaMo = () => LOAI_MO.filter((l) => S.daMo.has(l.id)).length;

// Tin loa phường cố định theo map (`map`: id map, 'chung' là mọi map). Tin giá Cá Chép chỉ đọc ở map có Cá Chép (giaBan nhân
// đôi giá Cá Chép ở mọi chợ). Tin mới trong lúc chơi (cá Huyền Thoại trở lên, việc mới trong ngày) thêm bằng docLoa.
const TIN_CO_DINH = [
  { map: 'ben-ong-ba', html: 'Alo alo! Ông Ba mới đào giun sau vườn, ai thiếu mồi ghé quán nước nha.' },
  { map: 'ben-ong-ba', html: 'Nghe nói mương cạnh ruộng có <b>Cá Lia Thia Võ Sĩ</b>, con nào cũng đòi đá nhau.' },
  { map: 'ben-ong-ba', html: 'Ai làm rơi chiếc <b>dép tổ ong</b> ở bến đá thì lên quán nước Ông Ba nhận nha.' },
  { map: 'ben-ong-ba', html: 'Rác vớt dưới sông Ông Ba cũng mua, bà con đừng vứt bậy xuống nước.' },
  { map: loai('ca-chep')?.vung, html: 'Alo alo! Chợ thu <b>Cá Chép</b> giá gấp đôi, bà con tranh thủ!', hieuLuc: 'Cá Chép giá x2 · cả ngày', dang: true },
  { map: 'pho-cau-son', html: 'Cô Ba mới ra lò mẻ <b>bánh mì nhúng sữa</b>, cá ở Hồ Son mê tít. Xe cô Ba đậu ở quảng trường nha.' },
  { map: 'pho-cau-son', html: 'Nghe đồn quanh đảo tháp có <b>Cá Koi Đại Gia</b> đeo vàng đầy mình, ra Cầu Son mà rình.' },
  { map: 'pho-cau-son', html: 'Ai thả đồng xu xuống đài phun thì ước nhỏ thôi nha, kẻo cá vàng nghe hết.' },
  { map: 'pho-cau-son', html: 'Cầu Phố đang sửa, bà con đừng trèo rào. Xe khách lên <b>Đồi Thông Thác Bạc</b> chạy rồi, ra bến xe mép phải phố mà lên.' },
  { map: 'doi-thong-thac-bac', html: 'Nước Thác Bạc mát lạnh, <b>Cá Hồi Vân</b> về vực thác rồi. Cá ở đây khoẻ lắm, có <b>Cần Máy</b> hẵng ra vực thử sức nha.' },
  { map: 'doi-thong-thac-bac', html: 'Nghe đồn giữa hồ thông có <b>Cá Tầm</b> to cỡ chiếc xuồng, ra cầu gỗ chữ T hay bè cá mà rình.' },
  { map: 'doi-thong-thac-bac', html: 'Suối đá có đá kê và cầu treo, đứng ngay trên đó mà câu <b>Cá Bống Suối</b>, <b>Cua Đá</b>.' },
  { map: 'doi-thong-thac-bac', html: 'Rừng thông sạch lắm, ai câu được <b>bình nước móp</b>, <b>dép tông</b> thì đừng vứt lại rừng nha bà con.' },
  { map: 'chung', html: '<b>Sáu_SàiGòn</b> bị điện giật bất tỉnh 10 giây vì có người chích cá kế bên! Bà con câu cần thôi nha.', khoe: { chip: 'Choáng 10 giây' } },
];
const TIN_MOI = []; // tin đọc trong lúc chơi, mới nhất trước: { luc, html, map, khoe }
const gioPhut = () => new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });

const demRac = () => Object.entries(S.soCon).reduce((s, [id, n]) => s + (loai(id)?.hiem === 'rac' ? n : 0), 0);
const BANG_VANG = [
  ['Hải_CầnThủ', 12840, 'Cá Hô Khổng Lồ 142 cm'], ['LongXuyên_Fisher', 11200, 'Cá Chép 58 cm'], ['Bé_Na', 9760, 'Cá Rô Phi Công 31 cm'],
  ['Sáu_SàiGòn', 8905, 'Cá Lăng Đuôi Đỏ 77 cm'], ['Út_Mít', 8310, 'Cá Tra 81 cm'], ['Na_CàMau', 7450, 'Điện Thoại Cục Gạch Vàng'],
  ['Tí_Lớp5', 6120, 'Cá Chép 49 cm'],
];

// Tủ đồ: món chưa có thì khoá, mua ở Chợ. Giá và phát hành từng món ở vat-pham/du-lieu.json (`do`): món `phatHanh: false`
// (đồ người nhện có bản quyền, đồ riêng NPC Ông Ba) không đưa vào tủ đồ và chợ.
// Giá theo thang tiền câu cá (cá Thường 10-60 xu, Khá 120-220 xu): vài chuyến câu là mua được một món.
const giaDo = (id) => VP.do[id]?.gia || 0;
const phatHanh = (id) => VP.do[id]?.phatHanh !== false;
// Người bán món đồ (chú thích món chưa có trong Tủ đồ): NPC có thẻ trang phục bán món đó (`chiBan.do` nếu có) và đứng ở một map
// đang mở. Có người bán ngay map đang đứng thì chỉ ghi người đó, không thì kèm tên map. NPC theo map đọc từ JSON các map trước
// khi dựng GUI (không chỉ nhầm Bà Năm ở Ao Làng đang ẩn); đọc lỗi thì chú thích chỉ ghi giá.
const NPC_MAP = await taiNpcMap().catch((e) => {
  console.error(`NPC theo map: ${e?.message || e}`);
  return {};
});
function nguoiBanDo(id) {
  const ds = Object.entries(NPC).filter(([k, n]) => n.cho?.nhom.includes('do') && duocBan(n.cho, 'do', id) && NPC_MAP[k]);
  const day = ds.filter(([k]) => NPC_MAP[k] === S.map);
  if (day.length) return `Mua của ${day.map(([, n]) => `<b>${n.ten}</b>`).join(' hoặc ')} ngay ở ${TEN_MAP[S.map]}`;
  return ds.length ? `Mua của ${ds.map(([k, n]) => `<b>${n.ten}</b> (${TEN_MAP[NPC_MAP[k]]})`).join(' hoặc ')}` : 'Mua ở chợ';
}
const TEN_O = { toc: tr('Hair', 'Tóc'), ao: tr('Tops', 'Áo'), quan: tr('Bottoms', 'Quần'), dep: tr('Shoes', 'Dép'), non: tr('Hats', 'Nón'), mat: tr('Face', 'Mặt') };
const MAT = [
  ['', tMat('', 'Tự động')],
  ['binh-thuong', tMat('binh-thuong', 'Bình thường')],
  ['vui', tMat('vui', 'Vui')],
  ['tap-trung', tMat('tap-trung', 'Tập trung')],
  ['ngac-nhien', tMat('ngac-nhien', 'Ngạc nhiên')],
  ['keo', tMat('keo', 'Gắng sức')],
  ['buon', tMat('buon', 'Buồn')],
];

// Trạng thái người chơi: game gọi datNguoiMoi() rồi napS(bản lưu) trước khi dùng.
export const S = {};

const TAP_HOP = ['doCo', 'daMo', 'moiMo', 'canCo', 'skinCo', 'mapDaDen', 'danhHieuCo'];
// Người chơi mới: túi gần trống; đồ mặc, cần đang chọn, mồi đang chọn lấy từ `nguoiMoi` trong vat-pham/du-lieu.json. Cần Tre và
// giun do Ông Ba tặng ở bước đầu của chuỗi người mới (npc/du-lieu.json, nhiem-vu.js), nên canCo và soMoi lúc đầu rỗng.
// daBiet: các việc người chơi đã làm được (gợi ý dưới trái tự tắt, choi.js); nguoiMoi, viecNgay: nhiệm vụ (nhiem-vu.js).
// thiCau: Thi câu Hồ Son (su-kien.js): số lần thắng, số lần vào top 3, vòng đã nhận thưởng.
// danhHieuCo, demDanhHieu: danh hiệu đã đạt và bộ đếm riêng của danh hiệu (danh-hieu.js); danhHieu: tên danh hiệu đang đeo.
// soCaNhan: mốc thưởng sổ cá đã nhận { map: ['5', 'het'] }; doUong: đồ uống đang có tác dụng { id: giây chơi còn lại }
// (quan-nuoc.js); donHang: đơn bà Sáu hôm nay { ngay, ds: [{ id, heSo, giao }], du } (don-hang.js).
// nha: nhà riêng null | { cap, noiThat: [{ id, x, y, lat }], tv: { video, batDau } | null, quyen }; khoNoiThat: { id: số món } (nha.js).
const NM = VP.nguoiMoi;
export function datNguoiMoi(gocNhinMacDinh) {
  Object.assign(S, {
    ten: '', gioi: 'nam', cap: 1, kn: 0, knMax: 100, xu: 200, danhHieu: tr('Novice Fisher', 'Tay Câu Mới'), trangPhuc: null, mat: '',
    doCo: new Set(NM.do),
    moi: NM.moi, soMoi: Object.fromEntries(MOI.map((m) => [m.id, 0])),
    gio: [], gioToiDa: 30, daMo: new Set(), moiMo: new Set(), kyLuc: {}, soCon: {}, dotBien: {},
    can: NM.can, capCan: {}, skin: '', canCo: new Set(), skinCo: new Set(),
    vatLieu: Object.fromEntries(VAT_LIEU.map((v) => [v.id, 0])),
    caiDat: { nhac: 'vua', tiengDong: 'vua', gocNhin: gocNhinMacDinh ?? 1, hienTen: true, hienChat: true, chatMap: true, loiMoi: 'ban-be' },
    map: 'ben-ong-ba', mapDaDen: new Set(), viTri: null, giayCau: 0,
    daBiet: {}, nguoiMoi: { buoc: 0, dem: 0 }, viecNgay: { ngay: '', ds: [] }, thiCau: { thang: 0, top3: 0, daNhan: 0 },
    buoiDau: { buoc: 0, dem: 0 },
    kheNut: { buoc: 0, dem: 0 }, moDau: '', // chuỗi phụ khe nứt (nhiem-vu.js); màn mở đầu đã xem: 'xong' | 'bo-qua' | 'cu' (mo-dau.js)
    danhHieuCo: new Set(), demDanhHieu: { suKien: 0, cungBan: 0 }, beCa: { bac: 0, ca: [] },
    soCaNhan: {}, doUong: {}, donHang: { ngay: '', ds: [], du: false },
    thuCung: { co: [], dang: '', ten: {}, no: {}, demCa: 0, tim: 0, doAn: 0 }, // thú cưng (thu-cung.js): id đã mua, đang dẫn, tên, giây no, đếm cá, đồng hồ nết, phần hạt
    xe: { co: [], dang: '', cuoi: false }, // xe (xe.js): id đã mua, xe đang dùng, đang cưỡi
    nha: null, khoNoiThat: {},
  });
}
// Lưu và nạp: Set thành mảng; khoá lạ bỏ qua, khoá thiếu giữ giá trị người mới.
export function xuatS() {
  const r = {};
  for (const [k, v] of Object.entries(S)) r[k] = v instanceof Set ? [...v] : v;
  return r;
}
// id loài đã đổi (bản lưu cũ): đổi mọi chuỗi id và khoá theo id ở mọi chỗ trong bản lưu (giỏ, bể, sổ cá, kỷ lục, đơn...);
// trùng khoá thì gộp: kyLuc lấy lớn, số khác cộng, mảng hợp. Chạy mỗi lần nạp, bản đã đổi thì không còn gì để đổi.
const ID_LOAI_CU = { 'kraken-con': 'bach-tuoc-con' };
function doiIdLoaiCu(v, khoa = '') {
  if (typeof v === 'string') return ID_LOAI_CU[v] ?? v;
  if (Array.isArray(v)) return v.map((x) => doiIdLoaiCu(x, khoa));
  if (!v || typeof v !== 'object') return v;
  const r = {};
  for (const [k, x] of Object.entries(v)) {
    const nk = ID_LOAI_CU[k] ?? k;
    const y = doiIdLoaiCu(x, k);
    const c = r[nk];
    if (!(nk in r)) r[nk] = y;
    else if (typeof c === 'number' && typeof y === 'number') r[nk] = khoa === 'kyLuc' ? Math.max(c, y) : c + y;
    else if (Array.isArray(c) && Array.isArray(y)) r[nk] = [...new Set([...c, ...y])];
  }
  return r;
}
export function napS(du) {
  for (const [k, v] of Object.entries(doiIdLoaiCu(du || {}))) {
    if (!(k in S)) continue;
    if (TAP_HOP.includes(k)) S[k] = new Set(Array.isArray(v) ? v : []);
    else if (v && typeof v === 'object' && !Array.isArray(v) && S[k] && typeof S[k] === 'object' && !Array.isArray(S[k])) S[k] = { ...S[k], ...v };
    else S[k] = v;
  }
  // bản lưu cũ: capCan là một số chung (nâng cấp cũ chỉ có Cần Tre) -> cấp riêng của cần người mới
  if (!S.capCan || typeof S.capCan !== 'object') S.capCan = S.capCan > 1 ? { [NM.can]: S.capCan } : {};
  // bản lưu cũ: "Chat trong phòng" -> "Chat trong map" (một thế giới, không còn phòng)
  if ('chatPhong' in S.caiDat) {
    S.caiDat.chatMap = S.caiDat.chatPhong !== false;
    delete S.caiDat.chatPhong;
  }
  // bản lưu trước khi có gương mặt: mặt theo giới
  if (S.trangPhuc && !S.trangPhuc.mat) S.trangPhuc = { ...S.trangPhuc, mat: S.gioi === 'nu' ? 'nu' : 'nam' };
}

// ---------- tiện ích ----------
const $ = (s, r = document) => r.querySelector(s);
const so = fmtNum;
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const mau = (h) => `--mau: var(--r-${h})`;
const nhanHiem = (h) => `<span class="nhan-hiem" style="${mau(h)}">${HIEM[h]}</span>`;
// icon GUI (du-lieu.js anhIcon): cỡ 24 đi kèm chữ, 40 cho nút, dòng, tiêu đề, 64 cho ô lớn; icon pixel (gui/anh/icon-px) hiện
// x1, khopPixel (choi.js) chọn ảnh 24, 40 hay 64 và hệ số nguyên gần cỡ đó nhất theo px thiết bị; icon trong ICON_MIN là bản mịn.
const ic = anhIcon;
// tiêu đề ruy băng đỏ đè lên cây tre trên của hộp thoại
const ruy = (tieuDe, icon = '') => `<h2 class="ruy">${icon ? ic(icon, 40) : ''}<span class="tx-ruy">${tieuDe}</span></h2>`;
// sang: id thẻ cần bấm theo bước người mới (sáng lên, lớp goi-bam)
const tabs = (ds, dang, sang = null) => ds.map(([id, ten]) => `<button class="chip ${id === dang ? 'bat' : ''} ${id === sang ? 'goi-bam' : ''}" data-tab="${id}">${ten}</button>`).join('');
const thamSoJson = (o) => JSON.stringify(o).replace(/"/g, '&quot;');

let leHoi = null;
export function ketLeHoi(le) { leHoi = le; }
let heSoBanQt = () => 1; // sự kiện nhân xu bán của trang quản trị (qua-tang.js), chỉ khi bán thật cho NPC
export function ketHeSoBanQt(f) { heSoBanQt = f; }

export function giaBan(c, npc = null) {
  const l = loai(c.id);
  let g = l.gia;
  if (l.cm && c.cm) g = Math.round((l.gia * (0.7 + (0.6 * (c.cm - l.cm[0])) / (l.cm[1] - l.cm[0]))) / 5) * 5;
  if (c.id === 'ca-chep') g *= 2; // giá Cá Chép thường của mọi chợ
  return Math.round(g * (leHoi?.heSoBan(l, npc) ?? 1) * (npc ? heSoBanQt() : 1));
}
// Kỷ vật khi bán sinh vật khe nứt (tai-lieu/thiet-ke/khe-nut.md mục 5.1): `kyVat` của loài nhóm 'khe-nut', Quý 1, Huyền Thoại 2,
// Thần Thoại 3; thả bể không có (bán từ bể ra thì vẫn có vì bán từ giỏ). Lưu ở S.vatLieu như vảy cá.
const SO_KY_VAT = { quy: 1, 'huyen-thoai': 2, 'than-thoai': 3 };
export function kyVatBan(id) {
  const l = loai(id);
  if (l?.nhom !== 'khe-nut' || !l.kyVat) return null;
  const v = VAT_LIEU.find((x) => x.id === l.kyVat);
  return { id: l.kyVat, so: SO_KY_VAT[l.hiem] || 1, ten: v?.ten || l.kyVat, icon: v?.icon || null };
}
const kyVatHien = (id) => (HIEN_KY_VAT ? kyVatBan(id) : null);
// cộng kỷ vật của các món vừa bán; trả { vatLieu, soKhe } cho dòng thưởng và việc ('ban' soKhe)
function congKyVat(ds) {
  const vatLieu = {};
  let soKhe = 0;
  for (const c of ds) {
    const k = kyVatBan(c.id);
    if (!k) continue;
    soKhe += 1;
    vatLieu[k.id] = (vatLieu[k.id] || 0) + k.so;
  }
  for (const [id, n] of Object.entries(vatLieu)) S.vatLieu[id] = (S.vatLieu[id] || 0) + n;
  return { vatLieu, soKhe };
}

export function hop({ lop = '', rong, tieuDe, icon = '', phu = '', tab = '', than, chan = '' }) {
  return `<section class="hop-thoai ${lop}" style="width:${rong}px" role="dialog" aria-label="${tieuDe}">
    <button class="nut-dong" data-dong aria-label="Đóng">×</button>
    ${ruy(tieuDe, icon)}
    ${phu || tab ? `<header class="dau-hop">${phu ? `<span class="phu">${phu}</span>` : ''}${tab ? `<div class="hang-tab">${tab}</div>` : ''}</header>` : ''}
    <div class="than-hop">${than}</div>
    ${chan ? `<footer class="chan-hop">${chan}</footer>` : ''}
  </section>`;
}

// khung ảnh to theo độ hiếm; sinh vật khe nứt thêm viền ngọc (mở rồi mới thấy)
function khungHiem(id, hiem, chuaMo = false) {
  return chuaMo
    ? `<div class="khung-hiem chua-mo">${anhThe(id, { chuaMo: true })}</div>`
    : `<div class="khung-hiem ${loai(id)?.nhom === 'khe-nut' ? 'khe-nut' : ''}" style="${mau(hiem)}"><div class="tia"></div>${anhThe(id)}</div>`;
}

const SAO = [[62, 92], [298, 70], [276, 214], [44, 214], [318, 150], [120, 60]];
const homNay = () => { const d = new Date(); return `${String(d.getDate()).padStart(2, '0')}/${String(d.getMonth() + 1).padStart(2, '0')}`; };
export function theCa(id, cm, nguoi = S.ten) {
  const l = loai(id);
  return `<div class="the-ca" style="${mau(l.hiem)}">
    <div class="tia"></div>
    <div class="dau"><div class="logo-nho">${TEN_GAME}</div><div class="nhan"><span class="tien-to">${tr('CATCH CARD · ', 'THẺ CÁ · ')}</span>${HIEM[l.hiem].toUpperCase()}</div></div>
    <img class="ca" src="${DUONG.sinhVat.the}${id}.webp" alt="">
    ${SAO.map(([x, y]) => `<i class="sao" style="left:${x}px;top:${y}px"></i>`).join('')}
    <div class="khoi">
      <div class="ten">${l.ten}</div>
      <div class="dong"><span>${HIEM[l.hiem].toUpperCase()}</span><span class="toi">${cm ? `${cm} cm` : tr('quirky relic', 'rác xịn')}</span><span class="toi">${l.noi.split(',')[0]}</span></div>
      <div class="meme">${l.meme}</div>
      <div class="chan"><span>${tr('Angler', 'Người câu')}: <b>${nguoi}</b> · ${homNay()}</span><span>${tr('Playable 2D Web Demo', 'Chơi ngay trên trình duyệt')}</span></div>
    </div>
  </div>`;
}

// ---------- ảnh nhân vật pixel (anhPixel của rig-nhan-vat.js: 1 px = 1 px sprite, 2 px mỗi ô) ----------
// Vùng cắt theo ô map (gốc ở chân) và k mặc định (px GUI mỗi ô) khi hiện; phóng nearest khi mỗi px sprite ra số nguyên px thiết bị
// hoặc ít nhất 2 px (lệch không thấy), còn lại co mịn. Canvas ra có data-min, _pxMin là px thiết bị mỗi px GUI lúc vẽ, khopPixel
// (choi.js) gọi _veLai khi số này đổi.
// mat: khuôn mặt (cằm, râu tới tóc mái) cho ô chọn gương mặt
const VUNG_CAT = { toan: [-44, -86, 44, 8, 2], dau: [-27, -79, 27, -25, 1], mat: [-13, -50, 13, -24, 2], ao: [-17, -40, 17, -6, 2], quan: [-17, -30, 17, 4, 2], dep: [-17, -24, 17, 10, 2] };
// Vùng cắt riêng cho nhân vật 2D mềm (cao ~58 ô tính cả nón): đóng khung vừa đẹp, không cắt ngang mắt ở thẻ Áo/Quần/Dép.
const VUNG_CAT_MEM = {
  toan: [-32, -66, 32, 6, 2.55],
  dau: [-22, -62, 22, -18, 1.55],
  mat: [-14, -46, 14, -22, 2.45],
  ao: [-19, -34, 19, 2, 1.8],
  quan: [-16, -24, 16, 4, 2.2],
  dep: [-14, -18, 14, 4, 2.45],
};
let R = null; // { rig, nv, goi }

export function anhXem(tp, { huong = 'xuong', mat = 'binh-thuong', cat = 'toan', vao = null } = {}) {
  const mem = !!R.rigMem;
  const [x0, y0, x1, y1, kMacDinh] = (mem ? VUNG_CAT_MEM : VUNG_CAT)[cat];
  const ra = vao || document.createElement('canvas');
  const kHien = Number(ra.dataset.kHien) || kMacDinh; // data-k-hien: cỡ hiện khác mặc định của vùng cắt
  const pxGui = heSoGui() * (window.devicePixelRatio || 1); // px thiết bị mỗi px GUI
  const ss = mem ? Math.max(2, pxGui) : pxGui; // bản mềm luôn dựng >= 2x rồi để GPU thu mượt, tránh răng cưa Canvas2D
  const pxO = mem ? Math.min(6, Math.max(3, kHien * ss)) : 2;
  const pxa = mem ? anhMem(R.rigMem, tp, huong, mat, pxO) : anhPixel(R.rig, tp, huong, mat);
  ra.width = Math.max(1, Math.round((x1 - x0) * kHien * ss));
  ra.height = Math.max(1, Math.round((y1 - y0) * kHien * ss));
  const o2 = ra.getContext('2d');
  const moiPx = ra.width / ((x1 - x0) * pxO);
  o2.imageSmoothingEnabled = mem ? true : !(moiPx >= 2 || Math.abs(moiPx - Math.round(moiPx)) < 0.01);
  o2.imageSmoothingQuality = 'high';
  if (pxa.lat) {
    o2.translate(ra.width, 0);
    o2.scale(-1, 1);
  }
  const sx = pxa.lat ? pxa.cv.width - (pxa.ax + x1 * pxO) : pxa.ax + x0 * pxO;
  o2.drawImage(pxa.cv, sx, pxa.ay + y0 * pxO, (x1 - x0) * pxO, (y1 - y0) * pxO, 0, 0, ra.width, ra.height);
  ra.dataset.min = '1';
  ra.style.width = `${(x1 - x0) * kHien}px`;
  ra.style.height = `${(y1 - y0) * kHien}px`;
  ra._pxMin = pxGui;
  ra._veLai = () => anhXem(tp, { huong, mat, cat, vao: ra });
  return ra;
}

// Người chơi cho cảnh mẫu của thẻ loa (người câu bị giật mình): khung đứng hướng xuống-trái, mặt ngạc nhiên.
function anhNvThe() {
  if (R.rigMem) {
    const p = anhMem(R.rigMem, S.trangPhuc, 'xuong-trai', 'ngac-nhien', 4);
    const cv = document.createElement('canvas');
    cv.width = 176;
    cv.height = 280;
    const g = cv.getContext('2d');
    g.imageSmoothingEnabled = true;
    g.imageSmoothingQuality = 'high';
    g.drawImage(p.cv, p.ax - 88, p.ay - 272, 176, 280, 0, 0, 176, 280);
    return cv;
  }
  const p = anhPixel(R.rig, S.trangPhuc, 'xuong-trai', 'ngac-nhien');
  const cv = document.createElement('canvas');
  cv.width = 88;
  cv.height = 140;
  cv.getContext('2d').drawImage(p.cv, p.ax - 44, p.ay - 136, 88, 140, 0, 0, 88, 140);
  return cv;
}

// canvas có data-tp trong một khối HTML vừa chèn: vẽ nhân vật vào
function veNhanVat(goc) {
  for (const c of goc.querySelectorAll('canvas[data-tp]')) {
    anhXem(JSON.parse(c.dataset.tp), { cat: c.dataset.cat || 'toan', huong: c.dataset.huong || 'xuong', mat: c.dataset.mat || 'binh-thuong', vao: c });
  }
}
const canvasNv = (tp, cat = 'toan', them = '') => `<canvas data-tp="${thamSoJson(tp)}" data-cat="${cat}" ${them}></canvas>`;
// vùng cắt ảnh một món đồ: tóc, nón ở đầu; món ô nón không có mảnh đầu (khăn rằn quàng cổ, vẽ trên thân) cắt ở thân
const vungDo = (o, id) => {
  if (o === 'toc') return 'dau';
  if (o !== 'non') return o;
  return R.rig.pixel.do.non[id]?.than ? 'ao' : 'dau';
};
// gương mặt đang mang: chọn riêng, không thì mặt theo tóc (bản lưu cũ)
const matCua = (tp) => tp.mat || R.rig.pixel.do.toc[tp.toc]?.mat || 'nam';

// ---------- trạng thái mở ----------
const lop = $('#lop-hop-thoai');
const bangBen = $('#bang-ben');
const bangMoi = $('#bang-moi');
let dangMoTen = null;
let tham = {};

export function ket(r) {
  R = r;
  if (!S.trangPhuc) S.trangPhuc = { ...r.nv.trangPhuc };
  DH.ket({ S, loai: LOAI, vungMo: VUNG_MO, thuong: nhanThuong, bao: baoDanhHieu });
  lop.addEventListener('click', bamTrongHop);
  // màn chào: Enter trong ô nhập bấm nút chính (Đăng nhập, Đăng ký, Vào xóm câu)
  lop.addEventListener('keydown', (e) => {
    if (e.key !== 'Enter' || e.isComposing || !e.target.matches('.the-chao input')) return;
    e.preventDefault();
    lop.querySelector('.the-chao [data-chinh]')?.click();
  });
  bangBen.addEventListener('click', bamTrongBen);
  bangMoi.addEventListener('click', bamTrongMoi);
  ketHudDienThoai();
  capNhatHud();
}

// HUD điện thoại (CSS ở choi.css, #gui.dien-thoai): nút Túi bật bảng 8 nút, nút chat mở ô chat (điện thoại không có phím
// Enter), gợi ý tự ẩn sau vài giây mỗi lần đổi chữ.
function ketHudDienThoai() {
  const gui = $('#gui');
  const nutTui = $('#nut-tui');
  const datTui = (mo) => {
    gui.classList.toggle('mo-tui', mo);
    nutTui.setAttribute('aria-expanded', String(mo));
  };
  nutTui.addEventListener('click', () => datTui(!gui.classList.contains('mo-tui')));
  $('.luoi-menu').addEventListener('click', (e) => {
    if (e.target.closest('[data-mo]')) datTui(false);
  });
  document.addEventListener('pointerdown', (e) => {
    if (gui.classList.contains('mo-tui') && !e.target.closest('#nut-tui, .luoi-menu')) datTui(false);
  });
  $('#nut-chat').addEventListener('click', () => {
    const o = $('#o-chat');
    o.hidden = !o.hidden;
    if (!o.hidden) $('#chat-vao').focus();
  });
  const goiY = $('#goi-y');
  let hen = 0;
  new MutationObserver(() => {
    goiY.classList.remove('tat');
    clearTimeout(hen);
    hen = setTimeout(() => goiY.classList.add('tat'), 6000);
  }).observe(goiY, { childList: true, characterData: true, subtree: true });
}

export const dangMo = () => dangMoTen;
export const dangMoBen = () => !bangBen.hidden;

export function mo(ten, t = {}) {
  if (ten === 'tu-do') return moTuDo(t);
  if (ten === 'moi') return batTatMoi();
  // game: chợ phải ra tận NPC bán hàng (Ông Ba, anh Tuấn, bà Sáu...) mới mở; móc moCho đi tới rồi gọi lại với taiCho
  if (ten === 'cho' && !t.taiCho) return R.goi.moCho(t);
  const ve = MAN[ten];
  if (!ve) return;
  bangMoi.hidden = true;
  const lanDau = dangMoTen !== ten;
  dangMoTen = ten;
  tham = t;
  lop.hidden = false;
  lop.classList.toggle('chao', ten === 'chao');
  lop.innerHTML = ve(t);
  if (!lanDau) for (const el of lop.querySelectorAll('.hop-thoai, .ket-qua, .man-chao')) el.style.animation = 'none';
  veNhanVat(lop);
  veBanDoNho(lop);
  if (ten === 'khoe') veTheKhoe();
  R.goi.khopPixel(lop);
  R.goi.khiDoiMan?.(ten);
  if (lanDau && ten === 'ket-qua') amThanh.phat('moThe');
  if (lanDau) NV.su('moMan', { man: ten });
}

export function dong() {
  if (dangMoTen === 'chao') return;
  lop.hidden = true;
  lop.innerHTML = '';
  dangMoTen = null;
  tham = {};
  R.goi.khiDoiMan?.(null);
}

// rời màn chào (bấm Vào xóm câu, hoặc thanh Xem nhanh nhảy sang màn khác)
export function roiChao() {
  if (dangMoTen !== 'chao') return;
  dangMoTen = null;
  lop.hidden = true;
  lop.innerHTML = '';
}

export function dongBen() {
  bangBen.hidden = true;
  bangBen.innerHTML = '';
  bangMoi.hidden = true;
  R.goi.khiDoiMan?.(dangMoTen);
}

const veLai = () => mo(dangMoTen, tham);

// ---------- HUD ----------
export function capNhatHud() {
  $('#ten-toi').textContent = S.ten;
  $('#danh-hieu-toi').textContent = S.danhHieu;
  const soXu = $('#so-xu');
  soXu.textContent = so(S.xu);
  soXu.classList.toggle('dai', S.xu >= 1_000_000); // từ 7 chữ số (1.000.000) thu chữ một nấc cho vừa ô
  $('#so-moi-hud').textContent = S.soMoi[S.moi];
  $('#so-moi-nut').textContent = S.soMoi[S.moi];
  const moi = MOI.find((m) => m.id === S.moi);
  for (const id of ['#icon-moi-hud', '#icon-moi-nut']) {
    const el = $(id);
    if (el.dataset.icon === moi.icon) continue;
    el.dataset.icon = moi.icon;
    R.goi.khopPixel(el);
  }
  $('#dem-gio').textContent = S.gio.length ? S.gio.length : '';
  $('#moi-so-ca').hidden = !S.moiMo.size && !coThuongSoCa(); // loài mới chưa xem hoặc mốc sổ cá chờ nhận
  $('#so-cap').textContent = S.cap;
  const kn = $('.the-nguoi-choi .dong-kn');
  if (kn) {
    kn.querySelector('.thanh i').style.width = `${Math.round((S.kn / S.knMax) * 100)}%`;
    kn.querySelector('small').textContent = `${S.kn}/${S.knMax}`;
  }
  veAnhDaiDien();
  capNhatViec();
  if (!DEMO) DH.xet(); // danh hiệu: xét sau mỗi thay đổi trạng thái (chỉ chạy sau khi vào game)
  R.goi.khiDoi?.();
}

// Khung theo dõi việc (trên trái, dưới chip map; bấm mở bảng Việc) và chấm đỏ trên nút Việc: bước đang làm của chuỗi người
// mới, hoặc việc hôm nay đầu tiên chưa xong; xong và nhận hết thưởng thì ẩn khung.
export function capNhatViec() {
  const el = $('#bang-viec');
  if (DEMO) {
    $('#cham-viec').hidden = true;
    $('#cham-tui').hidden = !S.moiMo.size;
    el.hidden = true;
    return;
  }
  const b = NV.buocHienTai();
  const ds = NV.viecHomNay();
  const choNhan = NV.soChoNhan();
  $('#cham-viec').hidden = !choNhan;
  $('#cham-tui').hidden = !S.moiMo.size && !choNhan;
  let html = '';
  const icViec = ic('viec', $('#gui').classList.contains('dien-thoai') ? 24 : 40); // điện thoại: khung một dòng, icon nhỏ
  if (b) {
    html = `${icViec}<span class="tt"><small>${NPC[b.v.npc]?.ten || ''} nhờ · ${b.chiSo + 1}/${b.tong}</small><b>${b.v.ten}</b></span>${b.so > 1 ? `<span class="so">${b.dem}/${b.so}</span>` : ''}`;
  } else if (NV.buocBuoiDau()) {
    const x = NV.buocBuoiDau();
    html = `${icViec}<span class="tt"><small>Mục tiêu tiếp · quà chắc tay</small><b>${x.v.ten}</b></span><span class="so">${x.dem}/${x.so}</span>`;
  } else if (ds.some((x) => !x.nhan)) {
    const x = ds.find((d) => !d.xong) || ds.find((d) => !d.nhan);
    const xong = ds.filter((d) => d.xong).length;
    html = `${icViec}<span class="tt"><small>Việc hôm nay · ${xong}/${ds.length}</small><b>${choNhan ? 'Có thưởng chờ nhận!' : x.v.ten}</b></span>${!choNhan && x.so > 1 ? `<span class="so">${x.dem}/${x.so}</span>` : ''}${choNhan ? '<span class="cham-do">!</span>' : ''}`;
  } else {
    const k = NV.buocKheNut();
    if (k) html = `${icViec}<span class="tt"><small>Chuyện khe nứt · ${k.chiSo + 1}/${k.tong}</small><b>${k.v.ten}</b></span>${k.so > 1 ? `<span class="so">${k.dem}/${k.so}</span>` : ''}`;
  }
  el.hidden = !html;
  if (html && el._html !== html) {
    el._html = html;
    el.innerHTML = html;
    R.goi.khopPixel(el);
  }
}

// Chữ tóm tắt một gói thưởng { xu, kn, can, moi: { id: số }, vatLieu: { id: số } }: "+20 xu · +10 giun" (xem trước, không cộng).
export function chuThuong(th = {}) {
  return [
    th.can ? CAN.find((c) => c.id === th.can)?.ten || th.can : '',
    ...Object.entries(th.moi || {}).map(([id, n]) => `+${n} ${(MOI.find((m) => m.id === id)?.ten || id).toLowerCase()}`),
    ...Object.entries(th.vatLieu || {}).map(([id, n]) => `+${n} ${(VAT_LIEU.find((v) => v.id === id)?.ten || id).toLowerCase()}`),
    th.xu ? `+${so(th.xu)} xu` : '',
    th.kn ? `+${th.kn} kinh nghiệm` : '',
  ].filter(Boolean).join(' · ');
}
// Cộng thưởng (nhiệm vụ, sổ cá, đơn hàng); trả chữ tóm tắt (chuThuong; cần đã có thì không ghi).
export function nhanThuong(th = {}) {
  const chu = chuThuong({ ...th, can: th.can && !S.canCo.has(th.can) ? th.can : null });
  if (th.can && !S.canCo.has(th.can)) {
    S.canCo.add(th.can);
    S.can = th.can;
  }
  for (const [id, n] of Object.entries(th.moi || {})) {
    S.soMoi[id] = (S.soMoi[id] || 0) + n;
    if (!S.soMoi[S.moi]) S.moi = id;
  }
  for (const [id, n] of Object.entries(th.vatLieu || {})) S.vatLieu[id] = (S.vatLieu[id] || 0) + n;
  if (th.xu) S.xu += th.xu;
  if (th.kn && congKn(th.kn)) setTimeout(() => R.goi.chuHud(`Lên <b>Cấp ${S.cap}</b> rồi!`), 900);
  capNhatHud();
  return chu;
}
// cộng kinh nghiệm; đủ thanh thì lên cấp, thanh sau dài hơn; trả true nếu lên cấp
function congKn(n) {
  S.kn += n;
  let lenCap = false;
  while (S.kn >= S.knMax) {
    S.kn -= S.knMax;
    S.cap += 1;
    S.knMax = Math.round((S.knMax * 1.3) / 10) * 10;
    lenCap = true;
  }
  return lenCap;
}

// ---------- bảng tin (dưới trái) ----------
// Một hàm cho mọi tin, có loại: 'toi' (việc của mình), 'nguoiThat' (người chơi thật: chat, cá câu được), 'nguoiGia' (người
// câu giả), 'heThong' (hướng dẫn, nhiệm vụ). tuyChon.hiem: độ hiếm của cá trong tin; tin cá của người câu giả chỉ hiện khi từ
// Hiếm trở lên (không có hiem thì bỏ), tin cá của người thật từ Khá trở lên, chat (không có hiem) luôn hiện. Tối đa 3 dòng (HUD
// gọn 2), mờ sau 5 giây, tự xoá sau 9 giây. Trả true nếu tin được hiện.
const NGUONG_TIN = { nguoiGia: 'hiem', nguoiThat: 'kha' };
export function themTin(loai, html, { hiem } = {}) {
  if (loai === 'nguoiGia' && !hiem) return false;
  if (hiem && NGUONG_TIN[loai] && BAC.indexOf(hiem) < BAC.indexOf(NGUONG_TIN[loai])) return false;
  const bang = $('#bang-tin');
  const p = document.createElement('p');
  p.className = `tin-${loai}`;
  p.innerHTML = html;
  if (bang.lastElementChild?.innerHTML === p.innerHTML) return false;
  bang.appendChild(p);
  while (bang.children.length > ($('#gui').classList.contains('gon') ? 2 : 3)) bang.firstChild.remove();
  const lau = loai === 'heThong' ? 1.6 : 1; // lời hướng dẫn, nhiệm vụ cần đọc kỹ hơn: ở lâu hơn
  setTimeout(() => p.classList.add('cu'), 5000 * lau);
  setTimeout(() => p.remove(), 9000 * lau);
  return true;
}

// ---------- loa phường (giữa trên) ----------
// Loa giữ tin mới nhất của map đang đứng (hoặc tin toàn xóm) cho tới khi có tin thay thế; bấm dải loa mở lịch sử.
// Tin cố định đọc một lần mỗi phiên, lịch sử xếp theo thứ tự thực sự được phát.
const daDoc = new Set(); // chỉ số TIN_CO_DINH đã đọc trong phiên
const lucDoc = new Map(); // chỉ số TIN_CO_DINH -> giờ đọc
let chuaDoc = 0;
let thuTuLoa = 0;
const cuaMap = (t) => t.map === 'chung' || t.map === S.map;
// tin của map đang đứng cho màn Loa phường: tin mới trước, rồi tin cố định đã đọc
export function tinLoa() {
  const coDinh = TIN_CO_DINH.map((t, i) => ({ ...t, luc: lucDoc.get(i) })).filter((t, i) => cuaMap(t) && daDoc.has(i));
  return [...TIN_MOI.filter(cuaMap), ...coDinh].sort((a, b) => b.thuTu - a.thuTu);
}
// kieu: 'toan-xom' hoặc 'than-thoai'; tin Thần Thoại giữ viền vàng, không có thời hạn tự thu.
function hienLoa(t, tinMoi = true) {
  const bang = $('#loa-bang');
  bang._tin = t;
  bang.innerHTML = `<img class="px" src="${ICON}loa-phuong-40.png" data-icon="loa-phuong" data-co="40" alt=""><span><span class="ten">${t.kieu ? 'LOA TOÀN XÓM' : 'LOA PHƯỜNG'} · ${t.luc}</span><br><span class="tin">${t.html}</span></span>${t.hieuLuc ? `<span class="choang">${t.hieuLuc}</span>` : ''}`;
  bang.classList.toggle('toan-xom', !!t.kieu);
  bang.classList.toggle('than-thoai', t.kieu === 'than-thoai');
  bang.hidden = false;
  R.goi.khopPixel(bang);
  if (tinMoi) {
    chuaDoc += 1;
    amThanh.phat('tin');
  }
  capNhatLoa();
}
// số tin chưa đọc: trên nút loa và trên dải loa (dải loa hiện thì nút loa ẩn, gui-man.css)
function capNhatLoa() {
  const chu = chuaDoc ? String(Math.min(chuaDoc, 9)) : '';
  $('#so-loa').textContent = chu;
  const bang = $('#loa-bang');
  let dem = bang.querySelector('.cham-do');
  if (!dem) {
    dem = document.createElement('span');
    dem.className = 'cham-do';
    bang.appendChild(dem);
  }
  dem.textContent = chu;
}
// đọc một tin mới (trên loa và trong màn Loa phường của map `map`, mặc định map đang đứng; 'chung' là mọi map); khoe: tin khoe
// được thành thẻ ({ ca: id loài } là tin câu được cá, { chip } là chữ trên góc cảnh của thẻ); kieu: xem hienLoa
export function docLoa(html, { map = S.map, khoe = null, kieu = null } = {}) {
  if (DEMO) return;
  const t = { luc: gioPhut(), html, map, khoe, kieu, thuTu: ++thuTuLoa };
  TIN_MOI.unshift(t);
  if (TIN_MOI.length > 12) TIN_MOI.length = 12;
  if (cuaMap(t)) hienLoa(t);
}
// đọc tin cố định kế tiếp chưa đọc của map đang đứng (vào game, tới map, định kỳ); trả false nếu đã đọc hết
export function docTinMap() {
  if (DEMO) return false;
  let j = TIN_CO_DINH.findIndex((t, x) => !daDoc.has(x) && t.map === S.map);
  if (j < 0) j = TIN_CO_DINH.findIndex((t, x) => !daDoc.has(x) && t.map === 'chung');
  if (j < 0) return false;
  daDoc.add(j);
  lucDoc.set(j, gioPhut());
  TIN_CO_DINH[j].thuTu = ++thuTuLoa;
  hienLoa({ ...TIN_CO_DINH[j], luc: lucDoc.get(j) });
  return true;
}
// Đổi map: thay tin cũ bằng tin của map mới; quay lại map đã đọc hết thì giữ tin phát gần nhất của map đó.
export function loaDoiMap() {
  if (DEMO) return;
  const bang = $('#loa-bang');
  if (bang._tin && cuaMap(bang._tin)) return;
  if (docTinMap()) return;
  const tin = tinLoa()[0];
  if (tin) hienLoa(tin, false);
}
// ảnh đại diện trên thẻ người chơi (đầu nhân vật); vẽ lại khi cỡ GUI đổi (khopPixel gọi _veLai)
function veAnhDaiDien() {
  const anh = anhXem(S.trangPhuc, { cat: 'dau' });
  const img = $('#anh-dai-dien');
  img.src = anh.toDataURL();
  img.dataset.min = '1';
  Object.assign(img.style, { width: anh.style.width, height: anh.style.height });
  img._pxMin = anh._pxMin;
  img._veLai = veAnhDaiDien;
  R.goi.khopPixel(img.parentElement);
}

// ---------- màn chào: cổng vào 3 bước ----------
// t.buoc: 'dang-nhap' | 'dang-ky' (khung từ móc cong, tai-khoan.js) | 'nhan-vat' (chọn Nam/Nữ, tên rồi vào). Không có máy chủ
// (?mang=0) thì cong trả null và màn chào chỉ còn bước nhân vật.
function veChao(t = {}) {
  const cong = R.goi.cong?.(t) || null;
  const nhanVat = t.buoc === 'nhan-vat' || !cong?.than;
  const toanMan = document.fullscreenEnabled && !document.fullscreenElement ? '<button class="chip nut-toan-man" data-lam="toan-cuc">Toàn màn hình</button>' : '';
  const logo = `<img class="logo-anh" src="${DUONG.goc}gui/anh/man-tai/logo.png" data-k="1.6" data-k-gon="0.7" alt="${TEN_GAME}">`;
  // khung thấp: hộp tạo nhân vật cao gần kín màn nên logo vào cột trái của hộp (choi.css .logo-trong)
  const than = nhanVat
    ? `${ruy('Tạo nhân vật')}${loiMoiChao()}<div class="logo logo-trong">${logo}</div><p class="ban-thu-trong">Bản thử nghiệm: tiến trình có thể bị đặt lại khi game cập nhật.</p>
      <label class="nhan-o" for="ten-vao">Tên nhân vật</label>
      <input class="o-nhap" id="ten-vao" maxlength="16" value="${esc(S.ten)}" placeholder="vd: thuthu01" autocomplete="off">
      <div class="chon-nv">
        <div class="hai-nv">
          ${['nam', 'nu'].map((g) => `<button class="nv-chon ${S.gioi === g ? 'bat' : ''}" data-lam="gioi" data-gioi="${g}">${canvasNv(S.gioi === g ? S.trangPhuc : R.rig.macDinh[g])}<span>${g === 'nam' ? 'Nam' : 'Nữ'}</span></button>`).join('')}
        </div>
        <div class="hang-mat">${R.rig.guongMat.map((m) => `<button class="o-mat ${matCua(S.trangPhuc) === m.id ? 'bat' : ''}" data-lam="guong" data-guong="${m.id}" data-chu-thich="${m.ten}">${canvasNv({ ...S.trangPhuc, mat: m.id }, 'mat')}</button>`).join('')}</div>
      </div>
      <button class="nut-chinh" data-lam="vao" data-chinh>Vào xóm câu</button>
      <div class="chan-chao">${cong?.chan || ''}</div>`
    : `${ruy(cong.tieuDe)}${loiMoiChao()}${cong.than}`;
  return `<div class="man-chao">${toanMan}
    <div class="logo">${logo}</div>
    <div class="logo-phu">câu cá chill, đôi khi dính... <b>Thủy Cung</b></div>
    <section class="hop-thoai the-chao ${nhanVat ? 'nhan-vat' : 'cong'}">${than}</section>
    <p class="ban-thu vien-chu">Bản thử nghiệm: tiến trình có thể bị đặt lại khi game cập nhật.</p>
  </div>`;
}

// ---------- kết quả câu ----------
// Sinh vật khe nứt (nhom 'khe-nut', tai-lieu/thiet-ke/khe-nut.md mục 4.5): tiêu đề là ruy băng ngọc viền vàng kim "SINH VẬT KHE NỨT!"
// kèm tên, bậc; dưới thẻ là ô ngọc ghi kỷ vật sẽ được thêm khi bán.
function veKetQua({ id, cm, lanDau, kyLuc }) {
  const l = loai(id);
  const ruyBang = [lanDau ? `<span>${tr('First Discovery · +1 Fish Dex', 'Lần đầu câu được · +1 Sổ cá')}</span>` : '', kyLuc ? `<span class="do">${tr('New Record!', 'Kỷ lục mới!')}</span>` : ''].join('');
  const kv = kyVatBan(id);
  const khe = l.nhom === 'khe-nut';
  return `<div class="ket-qua ${khe ? 'khe-nut' : ''}">
    ${khe
    ? `<div class="tieu-de-lon ruy-ngoc"><span class="tx-ruy-ngoc">${tr('RIFT CREATURE!', 'SINH VẬT KHE NỨT!')}</span><small>${l.ten} · ${HIEM[l.hiem]}</small></div>`
    : `<div class="tieu-de-lon"><span class="tx-lon">${l.hiem === 'rac' ? tr('Quirky Relic!', 'Ơ, rác xịn!') : BAC.indexOf(l.hiem) >= BAC.indexOf('hiem') ? tr('Rare Catch!', 'Cá xịn dính rồi!') : tr('Nice Catch!', 'Dính rồi!')}</span></div>`}
    ${ruyBang ? `<div class="ruy-bang">${ruyBang}</div>` : ''}
    ${kv && HIEN_KY_VAT ? `<div class="dong-ky-vat">${kv.icon ? ic(kv.icon) : ''}${tr('Selling grants', 'Bán sẽ được thêm')} <b>${kv.so} ${esc(kv.ten)}</b></div>` : ''}
    ${theCa(id, cm)}
    <div class="hang-nut">
      ${DEMO ? '' : `<button class="nut-phu" data-lam="khoe" data-id="${id}" data-cm="${cm || ''}">${tr('Share', 'Khoe')}</button>`}
      <button class="nut-chinh" data-dong>${tr('Keep in Basket', 'Cất vào giỏ')}</button>
    </div>
  </div>`;
}

// ---------- giỏ cá ----------
function oCa(c, i, chon) {
  const l = loai(c.id);
  return `<button class="o-vat ${i === chon ? 'bat' : ''}" style="${mau(l.hiem)}" data-chon="${i}">
    <span class="cham"></span><span class="anh">${anhThe(c.id)}</span>
    <span class="chu"><b>${l.ten}</b><small>${c.cm ? `${c.cm} cm` : tr('relic', 'rác')} · ${so(giaBan(c))} ${tr('coins', 'xu')}</small></span>
  </button>`;
}

function chiTietCa(c, i) {
  if (!c) return `<div class="hop chi-tiet"><p class="meme">${tr('Your basket is empty. Walk to the water and cast your line!', 'Giỏ trống trơn. Ra bờ nước câu vài con đi!')}</p></div>`;
  const l = loai(c.id);
  const gia = giaBan(c);
  return `<div class="hop chi-tiet">
    ${khungHiem(c.id, l.hiem)}
    <h3>${l.ten}</h3>
    <div class="hang-chip">${nhanHiem(l.hiem)}<span class="chip-thong-tin">${c.cm ? `${c.cm} cm` : tr('relic', 'rác')}</span><span class="chip-thong-tin">${tr('caught at', 'câu lúc')} ${c.luc}</span></div>
    <dl class="dong-tt"><dt>${tr('Sell Value', 'Giá bán')}</dt><dd><b>${so(gia)} ${tr('coins', 'xu')}</b>${c.id === 'ca-chep' ? tr(' · 2x bonus!', ' · chợ đang trả gấp đôi') : ''}</dd><dt>${tr('Best Record', 'Kỷ lục của bạn')}</dt><dd>${S.kyLuc[c.id] ? `${S.kyLuc[c.id]} cm` : tr('none yet', 'chưa có')}</dd></dl>
    <p class="meme">${l.meme}</p>
    <div class="hang-nut">${DEMO ? `<button class="nut-chinh" data-lam="ban-nhanh" data-i="${i}">${tr('Sell', 'Bán ngay')} · ${so(gia)} ${tr('coins', 'xu')}</button>` : `<button class="nut-chinh" data-mo="cho">Ra chợ bán · ${so(gia)} xu</button><button class="nut-phu" data-lam="khoe" data-id="${c.id}" data-cm="${c.cm || ''}">Khoe</button>`}</div>
    <div class="hang-nut"><button class="nut-phu" data-lam="tha">${tr('Release · +1 Scale', 'Thả về nước · +1 vảy')}</button>${!DEMO && l.hiem !== 'rac' ? `<button class="nut-phu" data-lam="be-tha" data-i="${i}" data-tu="gio">Thả vào bể</button>` : ''}</div>
  </div>`;
}

function hangMoi(m, nutPhai) {
  const khoa = m.capMo && S.cap < m.capMo;
  return `<div class="dong-hang ${S.moi === m.id ? 'bat' : ''}">
    <span class="khung-nho">${ic(m.icon, 40)}</span>
    <span><b>${m.ten}</b> <span class="nhat">×${S.soMoi[m.id]}</span><small>${m.ghiChu}${khoa ? ` · ${tr(`Unlocks at Lv.${m.capMo}`, `mở ở Cấp ${m.capMo}`)}` : ''}</small></span>
    <span class="gia">${so(m.gia)} ${tr('coins', 'xu')}</span>
    ${nutPhai(m, khoa)}
  </div>`;
}

function veGio({ tab = 'ca', chon = 0 }) {
  let than;
  const tongBan = S.gio.reduce((s, c) => s + giaBan(c), 0);
  if (tab === 'ca') {
    const trong = Math.max(0, 15 - S.gio.length);
    than = `<div class="luoi-o">${S.gio.map((c, i) => oCa(c, i, chon)).join('')}${`<span class="o-trong">${tr('empty', 'còn chỗ')}</span>`.repeat(trong)}</div>${chiTietCa(S.gio[chon], chon)}`;
  } else if (tab === 'moi') {
    than = `<div class="danh-sach">${MOI.filter(coMoi).map((m) => hangMoi(m, (x, khoa) => (S.moi === x.id ? `<span class="chip bat">${tr('Equipped', 'Đang dùng')}</span>` : `<button class="chip ${khoa || !S.soMoi[x.id] ? 'khoa' : ''}" data-lam="dung-moi" data-moi="${x.id}" ${khoa || !S.soMoi[x.id] ? 'disabled' : ''}>${tr('Use', 'Dùng')}</button>`))).join('')}</div>
      <div class="hop chi-tiet"><h3>${tr('Bait Guide', 'Mồi nào cá nấy')}</h3><p class="meme">${tr('Different baits attract different rarities. Live Shrimp, Milk Bread, and Sweet Strawberry boost your odds for Rare, Epic, and Rift legends!', 'Mỗi loại mồi hợp nhóm cá khác nhau. Tép sống, Bánh mì và Mồi dâu tăng cơ hội gặp cá Hiếm, Quý và sinh vật khe nứt!')}</p>${DEMO ? '' : `<button class="nut-chinh" data-mo="cho" data-tham="${thamSoJson({ tab: 'moi' })}">Ra chợ mua mồi</button>`}</div>`;
  } else {
    than = `<div class="danh-sach">${VAT_LIEU.filter((v) => HIEN_KY_VAT || !KY_VAT.has(v.id)).map((v) => `<div class="dong-hang"><span class="khung-nho">${ic(v.icon, 40)}</span><span><b>${v.ten}</b> <span class="nhat">×${S.vatLieu[v.id] || 0}</span><small>${v.ghiChu}</small></span><span></span><span></span></div>`).join('')}</div>
      <div class="hop chi-tiet"><h3>${tr('Materials', 'Vật liệu')}</h3><p class="meme">${tr('Use Fish Scales to upgrade your rods in the Rods panel. Releasing fish from your basket awards +1 Fish Scale each.', 'Dùng để nâng cấp cần ở mục Cần câu. Thả cá về nước là cách nhanh nhất để có vảy cá.')}</p><button class="nut-phu" data-mo="can-cau">${tr('Open Rods', 'Mở Cần câu')}</button></div>`;
  }
  return hop({
    lop: 'gio-ca', rong: 960, tieuDe: tr('Basket', 'Giỏ cá'), icon: 'gio-ca',
    phu: `<b>${S.gio.length}</b>/${S.gioToiDa} ${tr('caught · sell or release to make room', 'con · bán hoặc thả bớt khi đầy')}`,
    tab: tabs([['ca', `${tr('Catches', 'Cá và rác')} <span class="nhat">${S.gio.length}</span>`], ['moi', tr('Bait', 'Mồi')], ['vat-lieu', tr('Materials', 'Vật liệu')]], tab),
    than: `<div style="display:contents">${than}</div>`,
    chan: DEMO
      ? `<span class="phu">${tr('Sell catches right here for coins to unlock new rods & skins!', 'Bán cá ngay tại đây để kiếm xu mua cần và skin mới!')}</span>
         <div class="day-phai"><button class="nut-chinh" data-lam="ban-het-nhanh" ${S.gio.length ? '' : 'disabled'}>${tr('Sell All', 'Bán hết')} · ${so(tongBan)} ${tr('coins', 'xu')}</button></div>`
      : `<span class="phu">Cá <b>Hiếm</b> trở lên nên giữ lại để khoe. Cá Chép đang được giá!</span>
         <div class="day-phai"><button class="nut-phu" data-mo="be-ca">Bể cá</button><button class="nut-phu" data-mo="cho">Ra chợ cá</button></div>`,
  });
}

// ---------- cần câu ----------
// cần không bán, chưa có: nơi có (dữ liệu `nguon`, hoặc NPC tặng trong chuỗi người mới)
const nguonCan = (x) => {
  const v = NV.CHUOI.find((b) => b.thuong?.can === x.id);
  return x.nguon || (v ? `${NPC[v.npc].ten} tặng người mới` : '');
};
// Nâng cần: mỗi cần một cấp riêng (S.capCan[id], chưa nâng là +1), mỗi cấp thêm KEO.capThem Độ bền (luat-cau.js). Bước kế lấy
// từ `nangCap` của cần (vat-pham/du-lieu.json): xu và vảy cá nhân cấp hiện tại, tỉ lệ thành `thanh`, hỏng thì chỉ mất vảy cá;
// cần không có `nangCap` thì không nâng, tới `toiDa` thì dừng.
export const capCanCua = (id) => S.capCan[id] || 1;
const phanTramCap = () => Math.round(KEO.capThem * 100);
function buocNangCan(m) {
  const n = capCanCua(m.id);
  const nc = m.nangCap;
  return nc && n < nc.toiDa ? { len: n + 1, xu: nc.xu * n, vay: nc.vayCa * n, thanh: nc.thanh } : null;
}
function dongNangCan(m) {
  if (!m.nangCap) return '';
  const b = buocNangCan(m);
  const dang = phanTramCap() * (capCanCua(m.id) - 1);
  if (!b) return `<div class="nang-cap"><b>${tr(`Max Upgraded +${capCanCua(m.id)}`, `Đã nâng tối đa +${capCanCua(m.id)}`)}</b><small>${tr(`Durability +${dang}%`, `Độ bền đã thêm ${dang}%`)}</small></div>`;
  return `<div class="nang-cap"><b>${tr(`Upgrade to +${b.len}`, `Nâng lên +${b.len}`)}</b><small>${so(b.xu)} ${tr('coins', 'xu')} · ${b.vay} ${tr('scales', 'vảy cá')} · ${tr(`+${phanTramCap()}% Durability`, `Độ bền thêm ${phanTramCap()}%`)}${dang ? ` (${tr('now', 'đang')} +${dang}%)` : ''} · ${Math.round(b.thanh * 100)}% ${tr('chance, coins refunded on fail', 'tỉ lệ thành, hỏng chỉ mất vảy cá')}</small><button class="nut-chinh" data-lam="nang-cap">${tr('Upgrade', 'Nâng cấp')}</button></div>`;
}
// chỉ số hiện ở màn Cần câu: Độ bền của cần đã có tính cả phần nâng cấp (cùng công thức chiSoCan của luat-cau.js), thanh tối đa 100%;
// chữ "x/100" của dữ liệu chỉ giữ mẫu số khi số chưa vượt 100 (Cần Máy nâng cấp ra 105, 114 thì chỉ ghi số)
function chiSoHien(m, co) {
  const cap = co ? capCanCua(m.id) : 1;
  const k = 1 + KEO.capThem * Math.max(0, cap - 1);
  return m.chiSo.map(([ten, v, chu]) => {
    if (ten !== 'Độ bền' || k === 1 || !/^\d+/.test(chu)) return [ten, v, chu];
    const vMoi = Math.round(v * k);
    const chuMoi = chu.replace(/^(\d+)(\/\d+)?/, (x, so, mau) => `${Math.round(Number(so) * k)}${mau && Math.round(Number(so) * k) <= Number(mau.slice(1)) ? mau : ''}`);
    return [ten, Math.min(100, vMoi), chuMoi];
  });
}
function veCan({ tab = 'can', chon = null }) {
  const ds = tab === 'can' ? CAN : SKIN;
  const id = chon || (tab === 'can' ? S.can : S.skin || SKIN[0].id);
  const m = ds.find((x) => x.id === id);
  const co = tab === 'can' ? S.canCo.has(id) : S.skinCo.has(id);
  const dang = co && (tab === 'can' ? S.can === id : S.skin === id);
  const khoaCap = m.capMo && S.cap < m.capMo;
  let hanhDong;
  if (dang) hanhDong = `<span class="chip bat">${tr('Equipped', 'Đang dùng')}</span>`;
  else if (co) hanhDong = `<button class="nut-chinh" data-lam="dung-can" data-id="${id}">${tab === 'can' ? tr('Equip Rod', 'Dùng cần này') : tr('Equip Skin', 'Dùng skin này')}</button>`;
  else if (m.gia) hanhDong = `<button class="nut-chinh" data-lam="mua-can" data-id="${id}" ${khoaCap || S.xu < m.gia ? 'disabled' : ''}>${tr('Buy', 'Mua')} · ${so(m.gia)} ${tr('coins', 'xu')}</button>${khoaCap ? `<small class="nhat">${tr(`Requires Lv.${m.capMo}`, `Cấp ${m.capMo} mới mua được`)}</small>` : ''}`;
  else hanhDong = `<span class="chip-thong-tin">${nguonCan(m)}</span>`;
  const trai = `<div class="hop trung-bay">
    <div class="khung-can">${anhThe(id, { chuaMo: !co && !m.gia })}</div>
    <h3>${m.ten}${tab === 'can' && co ? ` +${capCanCua(id)}` : ''} ${nhanHiem(m.hiem)}</h3>
    <div class="hang-chip">${tab === 'can' ? `<span class="chip-thong-tin">${tr('Best for:', 'Hợp:')} ${m.hop}</span>` : `<span class="chip-thong-tin">${m.ghiChu}</span>`}${hanhDong}</div>
    ${tab === 'can' ? `<div class="chi-so">${chiSoHien(m, co).map(([ten, v, chu]) => `<span>${tChiSo(ten)}</span><span class="thanh"><i style="width:${v}%"></i></span><b>${chu}</b>`).join('')}</div>
    <div class="net-an"><span><b>${tr('Passive:', 'Nết ẩn:')}</b> ${co ? m.net : tr('??? (buy to reveal)', '??? (mua về mới biết)')}</span>${m.netKhoa ? `<span class="khoa">${m.netKhoa}</span>` : ''}</div>` : ''}
    ${tab === 'can' && dang ? dongNangCan(m) : ''}
  </div>`;
  const o = (x) => {
    const coX = tab === 'can' ? S.canCo.has(x.id) : S.skinCo.has(x.id);
    const dangX = coX && (tab === 'can' ? S.can === x.id : S.skin === x.id);
    const chuaMo = !coX && !x.gia;
    return `<button class="o-vat ${x.id === id ? 'bat' : ''} ${chuaMo ? 'chua-mo' : ''}" style="${mau(x.hiem)}" data-chon="${x.id}">
      <span class="cham"></span><span class="anh">${anhThe(x.id, { chuaMo })}</span>
      <span class="chu"><b>${x.ten}</b><small>${dangX ? tr('Equipped', 'Đang dùng') : coX ? tr('Owned', 'Đã có') : x.gia ? `${so(x.gia)} ${tr('coins', 'xu')}` : nguonCan(x)}</small></span>
    </button>`;
  };
  return hop({
    lop: 'can-cau', rong: 980, tieuDe: tr('Fishing Rods', 'Cần câu'), icon: 'can-cau',
    phu: tab === 'can' ? (S.canCo.has(S.can) ? `${tr('Equipped:', 'Đang dùng')} <b>${CAN.find((c) => c.id === S.can).ten} +${capCanCua(S.can)}</b>` : `${tr('No rod yet:', 'Chưa có cần:')} <b>${nguonCan(CAN.find((c) => c.id === S.can))}</b>`) : tr('Rod skins change appearance without altering stats', 'Skin chỉ đổi dáng cần, không đổi chỉ số'),
    tab: tabs([['can', tr('Rods', 'Cần câu')], ['skin', tr('Rod Skins', 'Skin cần')]], tab),
    than: `${trai}<div><div class="nhom-tieu-de">${tab === 'can' ? tr('Rod Collection', 'Cần trong túi') : tr('Skins', 'Skin')} <small>${tab === 'can' ? `${S.canCo.size}/${CAN.length} ${tr('rods', 'cần')}` : `${S.skinCo.size}/${SKIN.length} ${tr('skins', 'skin')}`}</small></div><div class="luoi-o">${ds.map(o).join('')}</div>
      <div class="hop meo-can"><div class="nhom-tieu-de">${tr('Upgrade Materials', 'Vật liệu nâng cấp')} <small>${tr('in basket', 'trong giỏ')}</small></div><div class="hang-chip">${VAT_LIEU.slice(0, 2).map((v) => `<span class="chip-thong-tin">${ic(v.icon)}${v.ten} ×${S.vatLieu[v.id] || 0}</span>`).join('')}</div>
      <p class="meme">${tab === 'can' ? tr('Tip: Higher Durability prevents snapped lines, higher Pull reels faster, and higher Sensitivity gives a wider hook window. Upgrade rods with Fish Scales!', 'Mẹo: Độ bền cao thì khó đứt dây, Sức kéo cao thì cuộn nhanh, Độ nhạy cao thì có thêm chút thời gian giật. Nâng cấp cần bằng vảy cá!') : tr('Skins can be swapped on any rod anytime for free.', 'Skin mặc lên cần nào cũng được, đổi lúc nào cũng được, không tốn gì.')}</p></div></div>`,
  });
}

// ---------- sổ cá ----------
// Nhóm sinh vật đọc từ dữ liệu; rác không có nhóm nên không có chip.
const CHIP_NHOM = { that: `<span class="chip-thong-tin">${tr('Real Species', 'Loài thật')}</span>`, 'khe-nut': `<span class="chip-thong-tin ngoc">${tr('Rift Creature', 'Sinh vật khe nứt')}</span>` };
function veSoCa({ tab, chon = null }) {
  const vungSo = DEMO ? VUNG_MO : [...VUNG_MO, VUNG_LE];
  if (!vungSo.some((v) => v.id === tab)) tab = VUNG_MO.some((v) => v.id === S.map) ? S.map : VUNG_MO[0].id; // chỉ map đang mở
  const ds = LOAI.filter((l) => l.vung === tab);
  const id = chon && ds.some((l) => l.id === chon) ? chon : ds[0].id;
  const l = loai(id);
  const mo = S.daMo.has(id);
  const tongDb = CO_DOT_BIEN.length * DOT_BIEN_TEN.length;
  const coDb = CO_DOT_BIEN.reduce((s, x) => s + (S.dotBien[x]?.length || 0), 0);
  const o = (x) => {
    const moX = S.daMo.has(x.id);
    return `<button class="o-vat ${x.id === id ? 'bat' : ''} ${moX ? '' : 'chua-mo'} ${moX && x.nhom === 'khe-nut' ? 'khe-nut' : ''}" style="${mau(x.hiem)}" data-chon="${x.id}" ${moX ? '' : `data-chu-thich="<b>${tr('Undiscovered.', 'Chưa mở.')}</b> ${x.goiY || tr('Keep fishing in this zone!', 'Câu thêm ở khu này nha.')}"`}>
      ${moX ? '<span class="cham"></span>' : ''}${S.moiMo.has(x.id) ? `<span class="cham-do">${tr('New', 'Mới')}</span>` : ''}
      <span class="anh">${anhThe(x.id, { chuaMo: !moX })}</span>
      <span class="chu"><b>${moX ? x.ten : '???'}</b><small>${moX ? `${HIEM[x.hiem]}${S.kyLuc[x.id] ? ` · ${S.kyLuc[x.id]} cm` : ''}` : tr('undiscovered', 'chưa câu được')}</small></span>
    </button>`;
  };
  const dotBien = CO_DOT_BIEN.includes(id)
    ? DOT_BIEN_TEN.map(([k, ten]) => {
      const co = mo && S.dotBien[id]?.includes(k);
      return `<span class="o-db ${co ? 'co' : ''}" ${co ? '' : `data-chu-thich="${tr(`Haven't found <b>${ten}</b> yet. Mutations appear randomly while fishing.`, `Chưa gặp <b>${ten}</b>. Đột biến hiện ngẫu nhiên khi câu.`)}"`}><span>${anhThe(id, { chuaMo: !co, lop: co ? `db-${k}` : '' })}</span><small>${co ? ten : '???'}</small></span>`;
    }).join('')
    : DOT_BIEN_TEN.map(([k, ten], i) => `<span class="o-db ${mo && i === 0 ? 'co' : ''}"><span>${anhThe(id, { chuaMo: !(mo && i === 0) })}</span><small>${mo && i === 0 ? tr('Original', 'Gốc') : '???'}</small></span>`).join('');
  const chiTiet = mo
    ? `<div class="hop chi-tiet">
        ${khungHiem(id, l.hiem)}
        <h3>${l.ten}</h3>
        <div class="hang-chip">${nhanHiem(l.hiem)}${CHIP_NHOM[l.nhom] || ''}${l.cm ? `<span class="chip-thong-tin">${l.cm[0]}-${l.cm[1]} cm</span>` : ''}<span class="chip-thong-tin">${l.noi}</span></div>
        <dl class="dong-tt"><dt>${tr('Personal Record', 'Kỷ lục của bạn')}</dt><dd><b>${S.kyLuc[id] ? `${S.kyLuc[id]} cm` : tr('relic (no length)', 'rác thì không đo')}</b></dd><dt>${tr('Caught', 'Đã câu')}</dt><dd>${S.soCon[id] || 1} ${(S.soCon[id] || 1) === 1 ? tr('time', 'lần') : tr('times', 'lần')}</dd><dt>${tr('Behavior', 'Khi câu')}</dt><dd>${l.hanhVi}</dd></dl>
        <p class="meme">"${l.meme}"</p>
        <div class="nhom-tieu-de">${tr('Mutations', 'Đột biến')} <small>${CO_DOT_BIEN.includes(id) ? `${S.dotBien[id]?.length || 0}/7` : '1/7'}</small></div>
        <div class="hang-dot-bien" style="grid-template-columns:repeat(4,1fr)">${dotBien}</div>
        ${DEMO ? '' : `<button class="nut-phu" data-lam="khoe" data-id="${id}" data-cm="${S.kyLuc[id] || ''}">Khoe thẻ cá</button>`}
      </div>`
    : `<div class="hop chi-tiet">
        ${khungHiem(id, l.hiem, true)}
        <h3>???</h3>
        <div class="hang-chip"><span class="chip-thong-tin">${tr('Rarity: ???', 'Độ hiếm: ???')}</span><span class="chip-thong-tin">${vungSo.find((v) => v.id === tab).ten}</span></div>
        <p class="meme">${tr('Hint:', 'Gợi ý:')} ${l.goiY || tr('Keep fishing in this area!', 'câu thêm ở khu này nha.')}</p>
      </div>`;
  const coNhan = (v) => !DEMO && mocSoCa(v).some((m) => m.dat && !m.daNhan);
  const mocs = DEMO ? [] : mocSoCa(tab);
  const tenDh = (x) => DH.DS.find((d) => d.id === x)?.ten;
  // quà từng mốc: icon pixel + số (xu, mồi, vật liệu), kinh nghiệm bằng chữ; đủ câu chữ ở chú thích khi rê chuột
  const qua = (th) => [
    th.xu ? `<span class="qua">${ic('xu')}${so(th.xu)}</span>` : '',
    ...Object.entries(th.moi || {}).map(([x, n]) => `<span class="qua">${ic(MOI.find((m) => m.id === x)?.icon || 'moi-giun')}${n}</span>`),
    ...Object.entries(th.vatLieu || {}).map(([x, n]) => `<span class="qua">${ic(VAT_LIEU.find((v) => v.id === x)?.icon || 'vay-ca')}${n}</span>`),
    th.kn ? `<span class="qua"><small>KN</small>${th.kn}</span>` : '',
  ].join('');
  const dai = mocs.length ? `<div class="moc-so-ca">${mocs.map((m) => `<div class="moc hop ${m.dat && !m.daNhan ? 'cho-nhan' : ''} ${m.daNhan ? 'xong' : ''}" data-chu-thich="${chuThuong(m.thuong)}${tenDh(m.danhHieu) ? ` · kèm danh hiệu <b>${tenDh(m.danhHieu)}</b>` : ''}">
      <span class="dau"><b>${m.so === 'het' ? `Đủ ${m.can} loài` : `${m.can} loài`}</b>${m.daNhan ? '<span class="nhat">Đã nhận</span>' : m.dat ? '' : `<span class="so-dem">${m.dem}/${m.can}</span>`}</span>
      <span class="hang-qua">${qua(m.thuong)}</span>${tenDh(m.danhHieu) ? `<small class="dh">Danh hiệu ${tenDh(m.danhHieu)}</small>` : ''}
      ${m.dat && !m.daNhan ? `<button class="chip bat" data-lam="nhan-so-ca" data-map="${tab}" data-moc="${m.khoa}">Nhận quà</button>` : ''}
    </div>`).join('')}</div>` : '';
  return hop({
    lop: 'so-ca', rong: 1120, tieuDe: tr('Fish Dex', 'Sổ cá'), icon: 'so-ca',
    phu: `<span class="tien-do"><span><b>${soDaMo()}</b>/${LOAI_MO.length} ${tr('species', 'loài')}${DEMO ? '' : ` · <b>${coDb}</b>/${tongDb} đột biến`}</span><span class="thanh xanh"><i style="width:${Math.round((soDaMo() / Math.max(1, LOAI_MO.length)) * 100)}%"></i></span></span>`,
    tab: tabs(vungSo.map((v) => [v.id, `${v.ten} <span class="nhat">${daMoVung(v.id)}/${tongVung(v.id)}</span>${coNhan(v.id) ? '<span class="cham-do">!</span>' : ''}`]), tab),
    than: `<div class="cot-so-ca">${dai}<div class="luoi-o">${ds.map(o).join('')}</div></div>${chiTiet}`,
    chan: `<span class="phu">${tr('Every cast tells a new story. Try different baits and visit both maps to discover rare Rift creatures!', 'Mỗi chuyến câu, một chuyện mới. Thử đổi mồi và ghé cả 2 bản đồ để khám phá sinh vật khe nứt!')}</span>`,
  });
}
// Thưởng sổ cá (`thuongSoCa` của vat-pham/du-lieu.json): mỗi map một dãy mốc số loài đã mở (`so`; 'het' là đủ hết loài của map),
// mỗi mốc nhận một lần ở Sổ cá (S.soCaNhan). `danhHieu` của mốc chỉ ghi kèm tên một danh hiệu đã có trong `danhHieu` mà đủ mốc
// là đủ điều kiện (danh-hieu.js tự trao lúc đạt), không trao lại.
const TSC = VP.thuongSoCa || {};
const daMoVung = (v) => LOAI.filter((x) => x.vung === v && S.daMo.has(x.id)).length;
const tongVung = (v) => LOAI.filter((x) => x.vung === v).length;
function mocSoCa(map) {
  const dem = daMoVung(map);
  const tong = tongVung(map);
  return (TSC[map] || []).map((m) => {
    const can = m.so === 'het' ? tong : Math.min(m.so, tong);
    return { ...m, khoa: String(m.so), can, dem, dat: dem >= can, daNhan: !!S.soCaNhan[map]?.includes(String(m.so)) };
  });
}
// còn mốc sổ cá đủ mà chưa nhận ở một map đang mở (chấm đỏ trên nút Sổ cá)
export const coThuongSoCa = () => !DEMO && VUNG_MO.some((v) => mocSoCa(v.id).some((m) => m.dat && !m.daNhan));
function nhanSoCa(map, khoa) {
  const m = mocSoCa(map).find((x) => x.khoa === khoa);
  if (!m || !m.dat || m.daNhan) return;
  S.soCaNhan = { ...S.soCaNhan, [map]: [...(S.soCaNhan[map] || []), khoa] };
  const tom = nhanThuong(m.thuong);
  amThanh.phat('duoc');
  R.goi.chuHud(`Quà sổ cá ${VUNG.find((v) => v.id === map)?.ten || ''}: ${tom}`);
  R.goi.khiDoi?.();
}

// ---------- NPC: nói chuyện và cửa hàng (npc/du-lieu.json) ----------
// Cửa hàng của NPC có `cho`: { tieuDe, xung, nhom, chiBan?, loi }. `nhom` là các thẻ NPC bán, theo thứ tự hiện: `ban` (thu
// mua cá trong giỏ), `moi`, `can` (cần và skin), `do` (trang phục). `chiBan` (tuỳ chọn): trong một nhóm chỉ bán các id này.
// `nhom` thêm từ module khác (themNhomCho): `nha`, `noiThat` của cô Út (nha-gui.js).
export const NHOM_CHO = { ban: 'Bán cá', moi: 'Mồi câu', can: 'Cần câu', do: 'Trang phục' };
// Thẻ hàng của module khác: ve({ npc, ...tham }) trả { than, chan } đặt trong khung chợ (lời NPC theo `loi[nhom]` của NPC);
// nút trong thẻ dùng data-lam đăng ký qua themMan.
const NHOM_THEM = {};
export function themNhomCho(nhom, ten, ve) {
  NHOM_CHO[nhom] = ten;
  NHOM_THEM[nhom] = ve;
}
const nguoiBan = (id) => {
  const n = NPC[id]?.cho ? NPC[id] : NPC['ba-nam'];
  return { ...n.cho, ten: n.ten, tp: n.tp };
};
// NPC có bán nhóm này không (móc moCho của game tìm NPC trong map theo thẻ cần mở)
export const npcBan = (id, nhom = null) => !!NPC[id]?.cho && (!nhom || NPC[id].cho.nhom.includes(nhom));
// Mồi `rieng` (mồi dâu của cô Hoa) chỉ NPC ghi nó trong `chiBan` mới bán; chưa có trong túi thì không hiện ở chỗ chọn mồi.
const duocBan = (ban, nhom, id) => (!VP.do[id]?.le || leHoi?.lich.dangLe(VP.do[id].le))
  && (ban.chiBan?.[nhom] ? ban.chiBan[nhom].includes(id) : !(nhom === 'moi' && MOI.find((m) => m.id === id)?.rieng));
const coMoi = (m) => !m.rieng || S.soMoi[m.id] > 0 || S.moi === m.id;

// Hộp nói chuyện: tên, vai, một câu (câu đầu đổi theo ngày, "Nói tiếp" sang câu kế), và một nút cho mỗi việc NPC có
// (khoá trong dữ liệu: VIEC_NPC dưới đây, hoặc module khác thêm bằng themViecNpc). Bước người mới đang làm
// với NPC này (nhiem-vu.js loiNpc) thay câu nói bằng lời của bước, kèm nút xong bước nếu là bước nói chuyện.
// buocVoi(su, npc): bước người mới đang làm là sự kiện `su` với NPC này (nút cần bấm sáng lên, lớp goi-bam)
const buocVoi = (su, npc) => {
  const dk = NV.buocHienTai()?.v.dieuKien;
  return !!dk && dk.su === su && (!dk.npc || dk.npc === npc);
};
// Việc của NPC (khoá trong npc/du-lieu.json): `cho` cửa hàng; `doiRac` đổi rác lấy quà, `checkIn` chụp ảnh check-in (viec-npc.js
// đăng ký nút data-lam qua themMan). Module khác thêm việc bằng themViecNpc(khoá, nut(id), loi(id)): nút trong hộp nói chuyện của
// NPC có khoá đó; loi (tuỳ chọn) trả câu NPC nói khi mở hộp (null thì nói câu thường), như bà Sáu nhắc đơn hàng (don-hang.js).
const VIEC_NPC = [
  ['cho', (id) => `<button class="nut-chinh ${buocVoi('ban', id) || buocVoi('muaMoi', id) ? 'goi-bam' : ''}" data-lam="xem-hang" data-npc="${id}">${ic('cho')}Xem hàng</button>`],
  ['doiRac', (id) => `<button class="nut-chinh" data-lam="doi-rac-mo" data-npc="${id}">${ic('gio-ca')}Đổi rác lấy quà</button>`],
  ['checkIn', (id) => `<button class="nut-chinh" data-lam="check-in" data-npc="${id}">${ic('khoe')}${NPC[id].checkIn.nut}</button>`],
];
const LOI_VIEC_NPC = [];
export function themViecNpc(khoa, nut, loi = null) {
  VIEC_NPC.push([khoa, nut]);
  if (loi) LOI_VIEC_NPC.push([khoa, loi]);
}
const soNgay = () => Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 86400000);
const bamChu = (s) => [...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7);
// câu đang nói: cho sẵn, không thì câu của hôm nay (lệch theo id để các NPC không cùng nói câu thứ mấy)
const cauNpc = (id, cau) => cau ?? (soNgay() + bamChu(id)) % Math.max(1, NPC[id].noi?.length || 0);
function veNpc({ npc, cau = null }) {
  const n = NPC[npc];
  const noi = n.noi || [];
  const hd = cau === null ? NV.loiNpc(npc) : null;
  const loiViec = cau === null && !hd ? leHoi?.noiNpc(npc) || LOI_VIEC_NPC.filter(([khoa]) => n[khoa]).map(([, f]) => f(npc)).find(Boolean) : null;
  const nut = hd?.nut ? `<button class="nut-chinh goi-bam" data-lam="xong-buoc" data-npc="${npc}">${hd.nut}</button>` : VIEC_NPC.filter(([khoa]) => n[khoa]).map(([, ve]) => ve(npc)).join('');
  const loi = (hd ? hd.loi : loiViec || noi[cauNpc(npc, cau)] || '...').replaceAll('{nutXe}', window.matchMedia('(pointer: coarse)').matches ? 'nút xe trên màn hình (Lên xe, Xuống xe)' : 'phím X');
  return hop({
    lop: 'noi-npc', rong: 640, tieuDe: n.ten, icon: 'chat',
    phu: n.vai ? `<span class="chip-thong-tin">${n.vai}</span>` : '',
    than: `<div class="loi-ba">${canvasNv(n.tp, 'dau', 'data-k-hien="2"')}<p class="bong-noi">${loi}</p></div>`,
    chan: `<div class="day-phai">${noi.length > 1 && !hd?.nut ? '<button class="nut-phu" data-lam="noi-tiep">Nói tiếp</button>' : ''}${nut}${hd?.nut ? '' : '<button class="nut-phu" data-dong>Tạm biệt</button>'}</div>`,
  });
}

function veCho({ npc = 'ba-nam', ...t }) {
  const ban = nguoiBan(npc);
  const tab = ban.nhom.includes(t.tab) ? t.tab : ban.nhom[0];
  const phien = leHoi?.phien(npc);
  const loi = phien && tab === 'ban' ? `${ban.loi[tab]} Chợ phiên: <b>${esc(phien.ten)}</b> được giá x${String(phien.heSo).replace('.', ',')}.` : ban.loi[tab];
  const baNam = ban;
  let than;
  if (NHOM_THEM[tab]) {
    const r = NHOM_THEM[tab]({ npc, ...t });
    return khungCho(tab, loi, baNam, r.than, r.chan, npc);
  }
  if (tab === 'ban') {
    const tong = S.gio.reduce((s, c) => s + giaBan(c, npc), 0);
    than = `<div class="danh-sach hai-cot">${S.gio.map((c, i) => {
      const l = loai(c.id);
      const g = giaBan(c, npc);
      const heSoPhien = leHoi?.heSoBan(l, npc) ?? 1;
      return `<div class="dong-hang" style="${mau(l.hiem)}"><span class="khung-nho">${anhThe(c.id)}</span>
        <span><b>${l.ten}</b>${c.id === 'ca-chep' ? '<span class="tag-do">x2 giá</span>' : ''}${heSoPhien > 1 ? `<span class="tag-do">Phiên x${String(heSoPhien).replace('.', ',')}</span>` : ''}${kyVatHien(c.id) ? `<span class="tag-do tag-ngoc">+${kyVatHien(c.id).so} ${esc(kyVatHien(c.id).ten)}</span>` : ''}<small>${c.cm ? `${c.cm} cm` : 'rác'} · ${HIEM[l.hiem]}</small></span>
        <span class="gia">${g !== giaBan(c) ? `<s>${so(giaBan(c))}</s>` : ''}${so(g)} xu</span>
        <button class="chip" data-lam="ban-cho" data-i="${i}">Bán</button></div>`;
    }).join('') || `<p class="meme">Giỏ trống, chưa có gì bán cho ${ban.xung}.</p>`}</div>`;
    const soKv = S.gio.reduce((s, c) => s + (kyVatHien(c.id)?.so || 0), 0);
    return khungCho(tab, loi, baNam, than, `<span class="phu">Giỏ có <b>${S.gio.length}</b> món · bán hết được <b>${so(tong)} xu</b>${soKv ? ` và <b>${soKv} kỷ vật</b>` : ''}</span><div class="day-phai"><button class="nut-chinh ${buocVoi('ban', npc) && S.gio.length ? 'goi-bam' : ''}" data-lam="ban-het" ${S.gio.length ? '' : 'disabled'}>Bán hết · ${so(tong)} xu</button></div>`, npc);
  }
  if (tab === 'moi') {
    const sang = buocVoi('muaMoi', npc) ? MOI.find((m) => duocBan(ban, 'moi', m.id) && !(m.capMo && S.cap < m.capMo))?.id : null;
    than = `<div class="danh-sach">${MOI.filter((m) => duocBan(ban, 'moi', m.id)).map((m) => hangMoi(m, (x, khoa) => `<span class="hang-chip"><button class="chip ${x.id === sang ? 'goi-bam' : ''}" data-lam="mua-moi" data-moi="${x.id}" data-so="10" ${khoa ? 'disabled' : ''}>Mua 10</button><button class="chip" data-lam="mua-moi" data-moi="${x.id}" data-so="50" ${khoa ? 'disabled' : ''}>Mua 50</button></span>`)).join('')}</div>`;
    return khungCho(tab, loi, baNam, than, '<span class="phu">Mua 50 được bớt 10%. Mồi không bao giờ hư.</span>', npc);
  }
  if (tab === 'can') {
    const ds = [...CAN.filter((c) => c.gia), ...SKIN.filter((s) => s.gia)].filter((x) => duocBan(ban, 'can', x.id));
    than = `<div class="luoi-o">${ds.map((x) => {
      const co = S.canCo.has(x.id) || S.skinCo.has(x.id);
      const khoa = x.capMo && S.cap < x.capMo;
      return `<div class="o-vat" style="${mau(x.hiem)}"><span class="cham"></span><span class="anh">${anhThe(x.id)}</span>
        <span class="chu"><b>${x.ten}</b><small>${HIEM[x.hiem]}${khoa ? ` · Cấp ${x.capMo}` : ''}</small>
        ${co ? '<span class="chip bat">Đã có</span>' : `<button class="chip ${khoa ? 'khoa' : ''}" data-lam="mua-can" data-id="${x.id}" ${khoa ? `disabled data-chu-thich="Cần đạt <b>Cấp ${x.capMo}</b>"` : ''}>${so(x.gia)} xu</button>`}</span></div>`;
    }).join('')}</div>`;
    return khungCho(tab, loi, baNam, than, '<span class="phu">Cần Khương Tử Nha không bán, nghe nói rơi từ chúa vùng.</span>', npc);
  }
  const doBan = Object.keys(VP.do).filter((id) => giaDo(id) && duocBan(ban, 'do', id));
  than = `<div class="luoi-o">${doBan.map((id) => {
    const o = ['toc', 'ao', 'quan', 'dep', 'non'].find((x) => R.rig.tuDo[x].some((m) => m.id === id));
    const ten = R.rig.tuDo[o].find((m) => m.id === id).ten;
    const co = S.doCo.has(id);
    return `<div class="o-vat"><span class="anh">${canvasNv({ ...S.trangPhuc, [o]: id }, vungDo(o, id), $('#gui').classList.contains('dien-thoai') ? `data-k-hien="${VUNG_CAT[vungDo(o, id)][4] * 2 / 3}"` : '')}</span>
      <span class="chu"><b>${ten}</b><small>${TEN_O[o]}</small>${co ? '<span class="chip bat">Đã có</span>' : `<button class="chip" data-lam="mua-do" data-id="${id}">${so(giaDo(id))} xu</button>`}</span></div>`;
  }).join('')}</div>`;
  return khungCho(tab, loi, baNam, than, '<span class="phu">Đồ mua rồi mặc được cho cả nam lẫn nữ, vào <b>Tủ đồ</b> để thay.</span><div class="day-phai"><button class="nut-phu" data-mo="tu-do">Mở tủ đồ</button></div>', npc);
}

function khungCho(tab, loi, ban, than, chan, npc) {
  return hop({
    lop: 'cho', rong: 1000, tieuDe: ban.tieuDe, icon: 'cho',
    phu: `Bạn có <b>${so(S.xu)} xu</b>`,
    tab: tabs(ban.nhom.map((nhom) => [nhom, NHOM_CHO[nhom]]), tab, buocVoi('muaMoi', npc) && tab !== 'moi' ? 'moi' : buocVoi('ban', npc) && tab !== 'ban' ? 'ban' : null),
    than: `<div class="loi-ba">${canvasNv(ban.tp, 'dau', $('#gui').classList.contains('dien-thoai') ? 'data-k-hien="0.6666666666666666"' : '')}<p class="bong-noi">${loi}</p></div>${than}`,
    chan,
  });
}

// ---------- bản đồ: các map của VUNG, map đang đứng có bản đồ nhỏ và chấm vị trí; map chưa dựng hiện "Sắp mở" ----------
function veBanDo() {
  const the = VUNG.map((v) => {
    const dang = v.id === S.map;
    const daDen = DEMO || S.mapDaDen.has(v.id);
    const soLoai = LOAI.filter((l) => l.vung === v.id).length;
    const daMo = LOAI.filter((l) => l.vung === v.id && S.daMo.has(l.id)).length;
    let duoi;
    if (v.sapMo) duoi = `<span class="chip-thong-tin">${tr('Coming Soon', 'Sắp mở')}</span>`;
    else if (dang) duoi = `<span class="chip bat">${tr('You are here', 'Bạn đang ở đây')}</span>`;
    else if (daDen) duoi = `<button class="nut-chinh" data-lam="di-vung" data-map="${v.id}">${tr('Travel Now', 'Đi nhanh tới')}</button>`;
    else duoi = `<span class="chip-thong-tin">${tr('Walk through gate to unlock', 'Chưa tới: đi bộ qua cổng')}</span>`;
    const canh = v.anh
      ? `<img class="map-preview" src="${v.anh}" alt="${v.ten}">`
      : (v.sapMo ? ic('ban-do', 64) : dang || daDen ? `<canvas class="px ban-do-nho" data-ban-do="${v.id}"></canvas>` : anhThe(v.dacSan, { chuaMo: true }));
    const nhan = v.sapMo || dang || daDen ? '' : tr('Locked', 'Chưa tới');
    return `<article class="the-vung ${dang ? 'dang-o' : ''} ${v.sapMo ? 'khoa' : ''}">
      <div class="canh">${canh}${nhan ? `<span class="bi-an chip-thong-tin">${nhan}</span>` : ''}</div>
      <div class="tt">
        <h3>${v.ten}</h3>
        ${v.sapMo ? '' : `<div class="hang-chip"><span class="chip-thong-tin">${tr('Fish Dex', 'Sổ cá')} ${daMo}/${soLoai}</span>${v.cap > 1 ? `<span class="chip-thong-tin">${tr(`Suggested Lv.${v.cap}`, `Gợi ý Cấp ${v.cap}`)}</span>` : ''}${v.canHop ? `<span class="chip-thong-tin">${tr('Best:', 'Hợp')} ${CAN.find((c) => c.id === v.canHop)?.ten || v.canHop}</span>` : ''}</div>`}
        <p>${v.mo}</p>
        ${duoi}
      </div>
    </article>`;
  }).join('');
  const dangO = VUNG.find((v) => v.id === S.map);
  return hop({
    lop: 'ban-do', rong: 920, tieuDe: tr('World Map', 'Bản đồ'), icon: 'ban-do',
    phu: `${tr('Currently at', 'Đang ở')} <b>${dangO?.ten || TEN_MAP[S.map] || S.map}</b> · ${tr('Lv.', 'Cấp ')}<b>${S.cap}</b>${!DEMO && S.nha ? '<button class="chip" data-lam="di-nha-toi">Nhà của tôi</button>' : ''}`,
    than: the,
    chan: DEMO
      ? `<span class="phu">${tr('Hop freely between Sunny Beach and Watermill Village! Each map features its own scenery and 16 unique catches.', 'Di chuyển tự do giữa Bãi Biển và Làng Cối Xay Nước! Mỗi bản đồ có khung cảnh và 16 loài riêng.')}</span>`
      : '<span class="phu">Bến Cây Gạo đi xe buýt lên Phố Cầu Son (cổng tre mép phải Bến Cây Gạo, trạm xe buýt mép trái phố); Đồi Thông Thác Bạc đi xe khách ở bến xe mép phải phố. Map đã tới thì đi nhanh được. Trên bản đồ nhỏ: ô vàng to là bạn, ô đỏ là NPC, ô nâu là cổng.</span>',
  });
}

// vẽ bản đồ nhỏ vào các canvas data-ban-do (móc banDoNho của choi.js tự vẽ)
function veBanDoNho(goc) {
  for (const c of goc.querySelectorAll('canvas[data-ban-do]')) R.goi.banDoNho(c.dataset.banDo, c);
}

// ---------- loa phường ----------
// mở màn là đọc hết: tin cố định của map coi như đã đọc (loa không đọc lại), số tin chưa đọc về 0
function veLoa() {
  TIN_CO_DINH.forEach((t, i) => {
    if (!cuaMap(t) || daDoc.has(i)) return;
    daDoc.add(i);
    lucDoc.set(i, gioPhut());
  });
  chuaDoc = 0;
  capNhatLoa();
  const ds = tinLoa().map((t) => `<article class="tin-loa ${t.dang ? 'dang' : ''}">
    <span class="luc">${t.luc}</span><p>${t.html}</p>
    ${t.hieuLuc ? `<span class="hieu-luc">${t.dang ? 'Đang có hiệu lực: ' : ''}${t.hieuLuc}</span>` : ''}
    ${t.khoe ? `<button class="chip" data-lam="khoe-loa" data-tham="${thamSoJson({ html: t.html, luc: t.luc, khoe: t.khoe })}">Khoe</button>` : ''}
  </article>`).join('');
  return `<section class="hop-thoai loa-phuong" style="width:740px" role="dialog" aria-label="Loa phường">
    <button class="nut-dong" data-dong aria-label="Đóng">×</button>
    ${ruy('Loa phường', 'loa-phuong')}
    <div class="dau-loa"><span class="ten tx-ruy">Tin trong xóm</span><span class="gio">${gioPhut()} · ${homNay()}<br>${VUNG.find((v) => v.id === S.map)?.ten || TEN_MAP[S.map] || ''}</span></div>
    <div class="danh-sach">${ds}</div>
    <footer class="chan-hop"><span class="phu">Tin mới đọc trên loa là cả xóm nghe. Tin nào vui thì <b>khoe</b> thành thẻ.</span></footer>
  </section>`;
}

// ---------- hồ sơ ----------
// (DIEM_HIEM: điểm bảng vàng mỗi bậc, ở bac-hiem.js)
function thongKe() {
  const tong = Object.values(S.soCon).reduce((s, n) => s + n, 0);
  const diem = Object.entries(S.soCon).reduce((s, [id, n]) => s + n * (DIEM_HIEM[loai(id)?.hiem] || 0), 0);
  let toNhat = null;
  for (const [id, cm] of Object.entries(S.kyLuc)) if (!toNhat || cm > toNhat.cm) toNhat = { id, cm };
  const hang = BANG_VANG.filter(([, d]) => d > diem).length + 1;
  return { tong, diem, toNhat, hang, rac: demRac(), phut: Math.floor((S.giayCau || 0) / 60) };
}
function veHoSo({ tab = 'ho-so' }) {
  if (DEMO) tab = 'ho-so';
  const tk = thongKe();
  const toNhat = tk.toNhat ? `${loai(tk.toNhat.id).ten} ${tk.toNhat.cm} cm` : tr('none yet', 'chưa có');
  const trai = `<div class="hop trai">
    <div class="xem-nv">${canvasNv(S.trangPhuc, 'toan', 'data-mat="vui"')}</div>
    <div class="dong-ten"><b class="tx-tieu-de">${S.ten}</b><span class="chip-thong-tin">${ic('sao')} ${tr(`Lv.${S.cap}`, `Cấp ${S.cap}`)}</span></div>
    <div class="dong-kn"><span class="thanh"><i style="width:${Math.round((S.kn / S.knMax) * 100)}%"></i></span><small class="nhat">${S.kn}/${S.knMax}</small></div>
    <span class="hang-chip"><span class="chip-thong-tin">${tr('Title:', 'Danh hiệu:')} ${S.danhHieu}</span>${DEMO ? '' : `<span class="chip-thong-tin">Hạng tuần #${tk.hang} · ${so(tk.diem)} điểm</span>`}</span>
  </div>`;
  let phai;
  if (tab === 'ho-so') {
    phai = `<div style="display:grid;gap:12px;align-content:start">
      <div class="o-so">
        <div><small>${tr('Total Caught', 'Đã câu')}</small><b>${so(tk.tong)} <span>${tr('catches', 'con')}</span></b></div>
        <div><small>${tr('Fish Dex', 'Sổ cá')}</small><b>${soDaMo()} <span>/ ${LOAI_MO.length} ${tr('species', 'loài')}</span></b></div>
        <div><small>${tr('Biggest Catch', 'Con to nhất')}</small><b>${tk.toNhat ? `${tk.toNhat.cm} cm <span>${loai(tk.toNhat.id).ten}</span>` : `<span>${tr('none yet', 'chưa có')}</span>`}</b></div>
        <div><small>${tr('Relics Found', 'Rác nhặt được')}</small><b>${so(tk.rac)} <span>${tr('items', 'món')}</span></b></div>
        <div><small>${tr('Time Fishing', 'Thời gian ngồi câu')}</small><b>${so(tk.phut)} <span>${tr('min', 'phút')}</span></b></div>
        <div><small>${tr('Score', 'Điểm câu')}</small><b>${so(tk.diem)} <span>${tr('pts', 'điểm')}</span></b></div>
      </div>
      <div class="nhom-tieu-de">${tr('Pets', 'Thú cưng')}</div>
      ${(S.thuCung?.co || []).map((id) => VP.banDongHanh.find((b) => b.id === id)).filter(Boolean).map((b) => {
        const bTen = tThu(b.id, 'ten', b.ten);
        const bMoTa = tThu(b.id, 'moTa', b.moTa);
        return `<div class="hop ban-dong-hanh"><span class="khung-nho">${anhThe(b.id)}</span><span><b>${esc(S.thuCung.ten[b.id] || bTen)}</b><small>${S.thuCung.ten[b.id] ? `${bTen} · ` : ''}${bMoTa}</small></span>${S.thuCung.dang === b.id ? `<span class="chip bat">${tr('Active', 'Đang đi cùng')}</span>` : ''}</div>`;
      }).join('')
        || `<p class="meme">${tr('No pets yet.', `Chưa có bé nào đi cùng. Tiệm thú cưng của <b>${NPC['be-na']?.ten || 'Bé Na'}</b> ở Phố Cầu Son có mèo, chó, vịt, gà con.`)}</p>`}
      <div class="day-phai"><button class="chip" data-mo="thu-cung">${tr('Manage Pets', 'Thú cưng')}</button></div>
      <div class="nhom-tieu-de">${tr('Vehicles', 'Xe')}</div>
      ${(S.xe?.co || []).map((id) => VP.xe.find((x) => x.id === id)).filter(Boolean).map((x) => `<div class="hop ban-dong-hanh"><span class="khung-nho">${anhThe(x.id)}</span><span><b>${esc(tXe(x.id, 'ten', x.ten))}</b><small>${esc(tXe(x.id, 'moTa', x.moTa))}</small></span>${S.xe.dang === x.id ? `<span class="chip bat">${tr('Selected', 'Đang dùng')}</span>` : ''}</div>`).join('')
        || `<p class="meme">${tr('No vehicles yet.', `Chưa có xe. Showroom của <b>${NPC['chi-hai']?.ten || 'Chị Hai'}</b> ở Phố Cầu Son có xe đạp mini, xe máy, xe điện mini.`)}</p>`}
      <div class="day-phai"><button class="chip" data-mo="xe">${tr('Manage Vehicles', 'Xe')}</button></div>
    </div>`;
  } else if (tab === 'danh-hieu') {
    phai = `<div class="luoi-danh-hieu">${DH.DS.map(theDanhHieu).join('')}</div>`;
  } else if (tab === 'ca-to') {
    // bảng cá to nhất hôm nay của từng map, đọc từ máy chủ (ca-to.js veBang điền vào khung này khi màn mở)
    phai = '<div class="ca-to-hom-nay" data-ca-to></div>';
  } else {
    const ds = [...BANG_VANG.map(([ten, diem, ca]) => ({ ten, diem, ca })), { ten: `${S.ten} (bạn)`, diem: tk.diem, ca: toNhat, toi: true }].sort((a, b) => b.diem - a.diem);
    phai = `<div class="bang-vang">${ds.map((d, i) => `<div class="dong-hang ${d.toi ? 'bat' : ''}"><span class="hang ${i < 3 ? `h${i + 1}` : ''}">${i + 1}</span><span><b>${d.ten}</b><small>Con to nhất: ${d.ca}</small></span><span class="gia">${so(d.diem)} điểm</span></div>`).join('')}</div>`;
  }
  return hop({
    lop: 'ho-so', rong: 960, tieuDe: tr('Angler Profile', 'Hồ sơ'), icon: 'ho-so',
    phu: DEMO ? '' : (tab === 'bang-vang' ? `${ic('cup')} Bảng vàng cả xóm · tuần này` : tab === 'ca-to' ? `${ic('cup')} Con to nhất của mỗi người hôm nay, theo map` : tab === 'danh-hieu' ? `Đã có <b>${DH.DS.filter(DH.daCo).length}</b>/${DH.DS.length} danh hiệu · bấm danh hiệu đã có để đeo dưới tên` : ''),
    tab: DEMO ? '' : tabs([['ho-so', 'Hồ sơ'], ['danh-hieu', 'Danh hiệu'], ['bang-vang', 'Bảng vàng'], ['ca-to', 'Cá to hôm nay']], tab),
    than: `${trai}${phai}`,
  });
}

// Thẻ danh hiệu trong Hồ sơ: đã có thì bấm để đeo (khung vàng là đang đeo); chưa có thì thanh tiến độ và thưởng khi đạt.
function theDanhHieu(d) {
  const co = DH.daCo(d);
  const dang = co && d.ten === S.danhHieu;
  const t = DH.tienDo(d);
  const soDh = (n) => (d.loai === 'xu' ? so(n) : n);
  const phan = d.an ? 0 : Math.min(100, Math.round((t.dem / Math.max(1, t.so)) * 100));
  const tien = `<span class="tien-viec"><span class="thanh xanh"><i style="width:${phan}%"></i></span><small>${d.an ? '???' : `${soDh(Math.min(t.dem, t.so))}/${soDh(t.so)}`}</small></span>`;
  return `<button class="danh-hieu ${dang ? 'bat' : ''} ${co ? 'co' : 'khoa'}" ${co ? `data-lam="deo" data-id="${d.id}"` : `data-chu-thich="Chưa có. ${d.dk}"`}>
    <span class="dau"><b>${d.ten}</b>${dang ? '<span class="chip bat">Đang đeo</span>' : co ? '<span class="chip">Đeo</span>' : ''}</span>
    <small>${d.dk}</small>
    ${co ? '' : `<span class="duoi">${tien}<span class="thuong">${chipThuong(d.thuong)}</span></span>`}</button>`;
}
// vừa đạt danh hiệu (danh-hieu.js xet): chữ giữa màn kèm thưởng, bảng tin chỉ chỗ đeo, tiếng như được cá Quý
function baoDanhHieu(d, tom) {
  if (DEMO) return;
  R.goi.chuHud(`Danh hiệu mới: <b>${d.ten}</b>${tom ? ` · ${tom}` : ''}`);
  themTin('heThong', `Đạt danh hiệu <b>${d.ten}</b>! Mở <b>Hồ sơ</b>, thẻ <b>Danh hiệu</b> để đeo dưới tên.`);
  amThanh.phat('duocHiem', { hiem: 'quy' });
}

// ---------- cài đặt ----------
function hangChon(khoa, ds) {
  return `<div class="hang-chip">${ds.map(([v, ten]) => `<button class="chip ${String(S.caiDat[khoa]) === String(v) ? 'bat' : ''}" data-lam="cai-dat" data-khoa="${khoa}" data-v="${v}">${ten}</button>`).join('')}</div>`;
}
function veCaiDat() {
  const muc = [['tat', tr('Off', 'Tắt')], ['nho', tr('Low', 'Nhỏ')], ['vua', tr('Med', 'Vừa')], ['to', tr('High', 'To')]];
  const bat = [[true, tr('On', 'Bật')], [false, tr('Off', 'Tắt')]];
  const phim = DEMO
    ? [[tr('Move', 'Đi'), 'WASD / Arrows'], [tr('Cast / Hook / Reel', 'Câu, giật, kéo'), 'Space'], [tr('Basket', 'Giỏ cá'), 'B'], [tr('Rods', 'Cần câu'), 'R'], [tr('Wardrobe', 'Tủ đồ'), 'T'], [tr('Fish Dex', 'Sổ cá'), 'F'], [tr('World Map', 'Bản đồ'), 'M'], [tr('Ride Vehicle', 'Lên / xuống xe'), 'X'], [tr('Profile', 'Hồ sơ'), 'P'], [tr('Close / Settings', 'Đóng, cài đặt'), 'Esc']]
    : [['Đi', 'WASD / mũi tên'], ['Câu, giật, kéo', 'Space'], ['Giỏ cá', 'B'], ['Cần câu', 'R'], ['Tủ đồ', 'T'], ['Sổ cá', 'F'], ['Chợ cá', 'H'], ['Bản đồ', 'M'], ['Việc', 'N'], ['Loa phường', 'L'], ['Hồ sơ', 'P'], ['Chat', 'Enter'], ['Đóng, cài đặt', 'Esc']];
  const cham = window.matchMedia('(pointer: coarse)').matches; // màn chạm không có phím: bỏ bảng phím tắt
  return hop({
    lop: 'cai-dat', rong: 660, tieuDe: tr('Settings', 'Cài đặt'), icon: 'cai-dat',
    than: `
      <div class="dong-cd"><b>${tr('Language', 'Ngôn ngữ')}<small>${tr('Switches UI instantly', 'Đổi ngôn ngữ giao diện')}</small></b><div class="hang-chip"><button class="chip ${IS_EN ? 'bat' : ''}" data-lam="doi-lang" data-lang="en">English</button><button class="chip ${!IS_EN ? 'bat' : ''}" data-lam="doi-lang" data-lang="vi">Tiếng Việt</button></div></div>
      <div class="dong-cd"><b>${tr('Background Music', 'Nhạc nền')}</b>${hangChon('nhac', muc)}</div>
      <div class="dong-cd"><b>${tr('Sound Effects', 'Tiếng động')}<small>${tr('water, bobber, catches', 'tiếng nước, phao, cá cắn')}</small></b>${hangChon('tiengDong', muc)}</div>
      <div class="dong-cd"><b>${tr('Player Nametags', 'Tên người chơi')}</b>${hangChon('hienTen', bat)}</div>
      ${DEMO ? '' : `
      <div class="dong-cd"><b>Lời chat trên đầu</b>${hangChon('hienChat', bat)}</div>
      <div class="dong-cd"><b>Chat trong map<small>tắt thì không thấy, không gửi chat</small></b>${hangChon('chatMap', bat)}</div>
      <div class="dong-cd"><b>Ai được rủ câu chung</b>${hangChon('loiMoi', [['moi-nguoi', 'Mọi người'], ['ban-be', 'Bạn bè'], ['khong', 'Không ai']])}</div>
      ${R.goi.dongTaiKhoan?.() || ''}`}
      ${cham ? '' : `<div class="dong-cd" style="align-items:start"><b>${tr('Controls', 'Phím tắt')}</b><div class="hop bang-phim">${phim.map(([a, b]) => `<span>${a} <span class="phim">${b}</span></span>`).join('')}</div></div>`}`,
    chan: `<span class="phu">${tr('Angler:', 'Tên:')} <b>${S.ten}</b> · ${tr('progress saved locally in your browser', `tiến trình lưu trên máy này${R.goi.dongTaiKhoan?.() ? ' và trên máy chủ' : ''}`)}</span><div class="day-phai"><button class="nut-phu" data-lam="choi-lai">${tr('Reset Demo', 'Chơi lại từ đầu')}</button></div>`,
  });
}

// ---------- khoe: thẻ share 1080 x 1350 có dòng mời và mã QR vào map đang câu (mọi người cùng map thấy nhau) ----------
// Thẻ vẽ bằng the-share.js (cùng hàm với mẫu gui/the-share/), link mời của choi-chung.js (móc linkMoi). Ảnh dựng sẵn khi mở
// màn để nút Gửi gọi navigator.share ngay trong lần bấm (trình duyệt điện thoại chỉ cho chia sẻ ngay sau thao tác người dùng).
// Điện thoại (màn chạm, có Web Share nhận tệp): gửi ảnh kèm link qua bảng chia sẻ; máy tính: tải ảnh và chép link.
const coGuiThe = () => window.matchMedia('(pointer: coarse)').matches && typeof navigator.canShare === 'function';
let theKhoe = null; // thẻ của màn Khoe đang mở: { khoa, blob, tep, link, chu }
function moiKhoe() {
  const m = R.goi.linkMoi();
  const tenMap = TEN_MAP[m.map] || m.map;
  return {
    link: m.link,
    dong: `<b>${esc(S.ten)}</b> rủ bạn câu ở ${tenMap.replace(/ /g, '&nbsp;')}`, // tên map không ngắt dòng
    phu: 'Quét mã là vào câu cùng, không cần tải app',
    chu: `${S.ten} rủ bạn câu cá ở ${tenMap} trên ${TEN_GAME}: ${m.link}`,
  };
}
// cá của thẻ: cá vừa bấm Khoe, không có thì con mới câu trong giỏ, rồi con kỷ lục to nhất
function caKhoe(t) {
  if (t.id && loai(t.id)) return { id: t.id, cm: t.cm };
  if (S.gio[0]) return { id: S.gio[0].id, cm: S.gio[0].cm };
  const [id, cm] = Object.entries(S.kyLuc).sort((a, b) => b[1] - a[1])[0] || ['ca-long-tong', null];
  return { id, cm };
}
// tin của thẻ loa: tin vừa bấm Khoe, không có thì tin khoe được mới nhất của map, rồi tin cố định khoe được
function tinKhoe(t) {
  if (t.tin) return t.tin;
  const x = TIN_MOI.find((m) => m.khoe && cuaMap(m)) || { ...TIN_CO_DINH.find((m) => m.khoe), luc: gioPhut() };
  return { html: x.html, luc: x.luc, khoe: x.khoe };
}
function veKhoe(t) {
  const tab = t.tab === 'loa' || (t.tab === 'check-in' && t.checkIn) ? t.tab : 'ca';
  const moi = moiKhoe();
  return hop({
    lop: 'khoe', rong: 760, tieuDe: 'Khoe cho cả xóm', icon: 'khoe',
    tab: tabs([...(t.checkIn ? [['check-in', 'Ảnh check-in']] : []), ['ca', 'Thẻ cá'], ['loa', 'Tin loa phường']], tab),
    than: `<canvas class="xem-the" data-the-khoe role="img" aria-label="Thẻ khoe"></canvas><div class="ben-phai">
      ${tab === 'check-in' ? `<p class="loi-chup"><b>${t.checkIn.npcTen}:</b> ${t.checkIn.loi}</p>` : ''}
      <p>Thẻ <b>1080 x 1350</b> có mã QR mời bạn vào đúng map bạn đang câu. Đăng Facebook, Zalo, TikTok đều nét, bạn bè quét mã hoặc bấm link là vào câu cùng trên trình duyệt.</p>
      <button class="nut-chinh" data-lam="gui-the" disabled>${coGuiThe() ? 'Gửi thẻ cho bạn' : 'Tải ảnh thẻ'}</button>
      <div class="o-link"><input value="${esc(moi.link)}" readonly aria-label="Link mời"><button class="chip" data-lam="chep-link">Chép link</button></div>
      <button class="nut-phu" data-dong>Để sau</button>
    </div>`,
  });
}
// dựng thẻ của màn Khoe vừa mở (mo gọi): vẽ vào canvas xem trước, giữ ảnh PNG cho nút Gửi
async function veTheKhoe() {
  const cv = lop.querySelector('[data-the-khoe]');
  if (!cv) return;
  const khoa = {};
  theKhoe = { khoa };
  const moi = moiKhoe();
  let loaiThe;
  let du;
  let tep;
  if (tham.tab === 'check-in' && tham.checkIn) {
    loaiThe = 'checkin';
    du = { anh: tham.checkIn.anh, ten: S.ten, map: TEN_MAP[S.map] || '', ngay: new Date().toLocaleDateString('vi-VN'), chuThich: tham.checkIn.chuThich, moi };
    tep = `xom-cau-check-in-${S.map}.png`;
  } else if (tham.tab === 'loa') {
    const tin = tinKhoe(tham);
    const ca = tin.khoe?.ca && loai(tin.khoe.ca);
    loaiThe = 'loa';
    du = { html: tin.html, luc: tin.luc, ngay: homNay(), map: TEN_MAP[S.map] || '', chip: tin.khoe?.chip || (ca ? HIEM[ca.hiem] : ''), canh: ca ? { ca: ca.id } : { nv: anhNvThe() }, moi };
    tep = 'xom-cau-loa-phuong.png';
  } else {
    const c = caKhoe(tham);
    const l = loai(c.id);
    loaiThe = 'ca';
    du = { anhCa: l.id, ten: l.ten, hiem: l.hiem, nhanHiem: HIEM[l.hiem], cm: l.cm ? c.cm : null, noi: (l.noi || '').split(',')[0], meme: String(l.meme || '').replace(/<[^>]+>/g, ''), ngay: homNay(), moi };
    tep = `xom-cau-${l.id}.png`;
  }
  try {
    const { cv: the, blob } = await dungThe(loaiThe, du);
    if (theKhoe?.khoa !== khoa || !cv.isConnected) return;
    cv.width = the.width;
    cv.height = the.height;
    cv.getContext('2d').drawImage(the, 0, 0);
    theKhoe = { khoa, blob, tep, link: moi.link, chu: moi.chu };
    const nut = lop.querySelector('[data-lam="gui-the"]');
    if (nut) nut.disabled = false;
  } catch (e) {
    console.error('[xomCau] dựng thẻ khoe', e);
    R.goi.chuHud('Chưa dựng được thẻ, mở lại thử nha');
  }
}
async function guiThe() {
  const t = theKhoe;
  if (!t?.blob) return;
  const tep = new File([t.blob], t.tep, { type: 'image/png' });
  if (coGuiThe() && navigator.canShare({ files: [tep] })) {
    try {
      await navigator.share({ files: [tep], title: TEN_GAME, text: t.chu });
      return;
    } catch (e) {
      if (e.name === 'AbortError') return; // người chơi đóng bảng chia sẻ
      // trình duyệt từ chối chia sẻ tệp: tải ảnh như máy tính
    }
  }
  const a = document.createElement('a');
  a.href = URL.createObjectURL(t.blob);
  a.download = t.tep;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 10000);
  const chep = await navigator.clipboard?.writeText(t.link).then(() => true, () => false);
  R.goi.chuHud(chep ? 'Đã tải ảnh thẻ, link mời đã chép' : 'Đã tải ảnh thẻ');
}

// màn chào mở từ link mời: "<tên> mời bạn câu ở <map>" (tên đã lọc ở choi-chung.js)
function loiMoiChao() {
  const m = R.goi.loiMoi?.();
  if (!m) return '';
  const noi = `<b>${TEN_MAP[m.map] || m.map}</b>`;
  return `<p class="loi-moi">${ic('khoe')}<span>${m.ten ? `<b>${esc(m.ten)}</b> mời bạn câu ở ${noi}` : `Bạn được rủ câu ở ${noi}`}</span></p>`;
}

// ---------- xác nhận ----------
function veXacNhan({ tieuDe, noiDung, nut, lam, du = '' }) {
  return `<section class="hop-thoai xac-nhan" role="dialog" aria-label="${tieuDe}">
    ${ruy(tieuDe)}<p>${noiDung}</p>
    <div class="hang-nut"><button class="nut-phu" data-quay-lai>${tr('Cancel', 'Thôi')}</button><button class="nut-chinh" data-lam="${lam}" data-du="${du}">${nut}</button></div>
  </section>`;
}

// ---------- việc: chuỗi người mới với Ông Ba và việc hôm nay (luật ở nhiem-vu.js) ----------
const chipThuong = (th = {}) => [
  th.can ? `<span class="chip-thong-tin">${ic('can-cau')}${CAN.find((c) => c.id === th.can)?.ten || th.can}</span>` : '',
  ...Object.entries(th.moi || {}).map(([id, n]) => `<span class="chip-thong-tin">${ic(MOI.find((m) => m.id === id)?.icon || 'moi-giun')}+${n}</span>`),
  th.xu ? `<span class="chip-thong-tin">${ic('xu')}+${so(th.xu)}</span>` : '',
  th.kn ? `<span class="chip-thong-tin">${ic('sao')}+${th.kn} KN</span>` : '',
  ...Object.entries(th.vatLieu || {}).map(([id, n]) => `<span class="chip-thong-tin">${ic(id)}+${n}</span>`),
].join('');
const thanhViec = (dem, so_) => `<span class="tien-viec"><span class="thanh xanh"><i style="width:${Math.round((dem / so_) * 100)}%"></i></span><small>${dem}/${so_}</small></span>`;
const conLaiNgay = () => {
  const p = Math.max(1, Math.ceil(NV.conLaiToiDoi() / 60000));
  return `${Math.floor(p / 60)} giờ ${p % 60} phút`;
};
function mucTieuDau() {
  if (NV.dangHuongDan()) return '';
  for (const x of NM.mucTieu || []) {
    if ((x.nhom === 'can' ? S.canCo : S.doCo).has(x.id)) continue;
    const m = x.nhom === 'can' ? CAN.find((c) => c.id === x.id) : Object.values(R.rig.tuDo).flat().find((d) => d.id === x.id);
    const gia = x.nhom === 'can' ? m?.gia : VP.do[x.id]?.gia;
    if (!m || !gia) continue;
    return `<div class="dong-viec bat"><span class="tt"><small>Mục tiêu tiếp: sắm đồ</small><b>${esc(m.ten)} · ${so(gia)} xu</b><small>${S.xu >= gia ? 'Đủ xu rồi! Ghé chợ lựa nha.' : `Còn ${so(gia - S.xu)} xu nữa`}</small>${thanhViec(Math.min(S.xu, gia), gia)}</span><button class="nut-phu" data-mo="cho" data-tham="${thamSoJson({ tab: x.nhom === 'can' ? 'can' : 'do' })}">Ra chợ</button></div>`;
  }
  return '';
}
function veViec({ tab = null }) {
  const b = NV.buocHienTai();
  const t = b && tab !== 'ngay' ? 'nguoi-moi' : 'ngay';
  let than;
  let phu;
  let chan;
  if (t === 'nguoi-moi') {
    const ong = NPC[b.v.npc];
    than = `<div class="loi-ba">${canvasNv(ong.tp, 'dau')}<p class="bong-noi">${b.v.moTa}</p></div>
      <div class="danh-sach">${NV.CHUOI.map((v, i) => {
        const xong = i < b.chiSo;
        const dang = i === b.chiSo;
        return `<div class="dong-viec ${xong ? 'xong' : ''} ${dang ? 'bat' : ''}">
          <span class="so-buoc">${i + 1}</span>
          <span class="tt"><b>${v.ten}</b><small>${v.moTa}</small>${dang && b.so > 1 ? thanhViec(b.dem, b.so) : ''}</span>
          <span class="thuong">${xong ? '<span class="chip bat">Xong</span>' : chipThuong(v.thuong)}</span></div>`;
      }).join('')}</div>`;
    phu = `${ong.ten} dẫn người mới · bước <b>${b.chiSo + 1}</b>/${b.tong}`;
    chan = '<span class="phu">Xong từng bước là có quà. Biết chơi rồi thì bỏ qua, vẫn nhận cần và mồi.</span><div class="day-phai"><button class="nut-phu" data-lam="bo-qua">Bỏ qua hướng dẫn</button></div>';
  } else {
    const ds = NV.viecHomNay();
    than = ds.length
      ? `<div class="danh-sach">${ds.map((x) => {
        const n = NPC[x.v.npc];
        const nut = x.nhan ? '<span class="chip bat">Đã nhận</span>' : x.xong ? `<button class="nut-chinh goi-bam" data-lam="nhan-viec" data-id="${x.id}">Nhận</button>` : '';
        return `<div class="dong-viec ${x.nhan ? 'xong' : ''} ${x.xong && !x.nhan ? 'bat' : ''}">
          <span class="anh-npc">${canvasNv(n.tp, 'dau')}</span>
          <span class="tt"><b>${x.v.ten}</b><small>${n.ten}: ${x.v.moTa}</small>${x.nhan ? '' : thanhViec(x.dem, x.so)}</span>
          <span class="thuong">${chipThuong(x.v.thuong)}${nut}</span></div>`;
      }).join('')}</div>`
      : `<p class="meme">Xong phần người mới với ${NPC[NV.CHUOI[0]?.npc]?.ten || 'Ông Ba'} là mỗi ngày có 3 việc nhỏ nha.</p>`;
    // chuỗi phụ "Chuyện khe nứt" (nhiem-vu.js buocKheNut): một dòng trên đầu bảng, xong bước tự cộng thưởng
    const k = NV.buocKheNut();
    if (k) {
      const n = NPC[k.v.npc];
      than = `<div class="danh-sach"><div class="dong-viec chuoi-khe">
        <span class="anh-npc">${canvasNv(n.tp, 'dau')}</span>
        <span class="tt"><small>Chuyện khe nứt · bước ${k.chiSo + 1}/${k.tong}</small><b>${k.v.ten}</b><small>${n.ten}: ${k.v.moTa}</small>${thanhViec(k.dem, k.so)}</span>
        <span class="thuong">${chipThuong(k.v.thuong)}</span></div></div>${than}`;
    }
    const dau = NV.buocBuoiDau();
    if (dau) than = `<div class="danh-sach"><div class="dong-viec bat"><span class="tt"><small>Buổi câu đầu · ${dau.chiSo + 1}/${dau.tong} · thưởng tự nhận</small><b>${dau.v.ten}</b><small>${dau.v.moTa}</small>${thanhViec(dau.dem, dau.so)}</span><span class="thuong">${chipThuong(dau.v.thuong)}</span></div></div>${than}`;
    than = `<div class="danh-sach">${mucTieuDau()}</div>${than}`;
    phu = `Đổi việc lúc 5 giờ sáng · còn <b>${conLaiNgay()}</b>`;
    chan = `<span class="phu">Mỗi ngày 3 việc nhỏ trong xóm${ds.some((x) => x.v.loai === 'le') ? ', dịp lễ thêm việc lễ tới hết ngày lễ (0 giờ)' : ''}, làm xong bấm <b>Nhận</b> để lấy thưởng.</span>`;
  }
  return hop({
    lop: 'viec', rong: 780, tieuDe: 'Việc trong xóm', icon: 'viec', phu, than, chan,
    tab: b ? tabs([['nguoi-moi', 'Người mới'], ['ngay', 'Việc hôm nay']], t) : '',
  });
}

const MAN = { chao: veChao, 'ket-qua': veKetQua, 'gio-ca': veGio, 'can-cau': veCan, 'so-ca': veSoCa, cho: veCho, npc: veNpc, 'ban-do': veBanDo, 'loa-phuong': veLoa, 'ho-so': veHoSo, 'cai-dat': veCaiDat, khoe: veKhoe, 'xac-nhan': veXacNhan, 'nhiem-vu': veViec };
export const TEN_MAN = { chao: 'Màn chào', 'gio-ca': 'Giỏ cá', 'can-cau': 'Cần câu', 'tu-do': 'Tủ đồ', 'so-ca': 'Sổ cá', cho: 'Chợ cá', npc: 'Nói chuyện', 'ban-do': 'Bản đồ', 'loa-phuong': 'Loa phường', 'ho-so': 'Hồ sơ', 'cai-dat': 'Cài đặt', khoe: 'Khoe', 'xac-nhan': 'Xác nhận', moi: 'Chọn mồi', 'nhiem-vu': 'Việc' };
// màn của module khác (be-ca.js): ve(tham) trả HTML; viec { tên data-lam: (nút, tham) => ... } chạy khi bấm nút data-lam đó
const VIEC_THEM = {};
export function themMan(ten, tieuDe, ve, viec = {}) {
  MAN[ten] = ve;
  TEN_MAN[ten] = tieuDe;
  Object.assign(VIEC_THEM, viec);
}
// nút data-lam của module khác không kèm màn riêng (mo-dau.js: "Nghe chuyện khe nứt" trong hộp nói chuyện của Ông Ba)
export function themViecLam(viec) {
  Object.assign(VIEC_THEM, viec);
}

// ---------- bấm trong hộp thoại ----------
let quayLai = null; // hộp thoại xác nhận: bấm "Thôi" thì về màn trước

export function xacNhan(t) {
  quayLai = { ten: dangMoTen, tham };
  mo('xac-nhan', t);
}

function bamTrongHop(e) {
  const el = e.target.closest('button, [data-chon]');
  if (e.target === lop || e.target.classList.contains('ket-qua') || e.target.classList.contains('man-chao')) {
    if (dangMoTen !== 'chao') dong();
    return;
  }
  if (!el || el.disabled) return;
  if (el.hasAttribute('data-dong')) return dong();
  if (el.hasAttribute('data-quay-lai')) {
    const q = quayLai;
    quayLai = null;
    return q ? mo(q.ten, q.tham) : dong();
  }
  if (el.dataset.mo) {
    const t = el.dataset.tham ? JSON.parse(el.dataset.tham) : {};
    if (el.dataset.mo === 'tu-do') dong();
    return mo(el.dataset.mo, t);
  }
  if (el.dataset.tab) return mo(dangMoTen, { ...tham, tab: el.dataset.tab, chon: null });
  if (el.dataset.chon !== undefined && !el.dataset.lam) {
    const v = /^\d+$/.test(el.dataset.chon) ? Number(el.dataset.chon) : el.dataset.chon;
    return mo(dangMoTen, { ...tham, chon: v });
  }
  lam(el.dataset.lam, el);
}

function lam(viec, el) {
  const d = el.dataset;
  const g = R.goi;
  switch (viec) {
    case 'gioi':
    case 'guong': {
      if (viec === 'gioi') {
        S.gioi = d.gioi;
        S.trangPhuc = { ...R.rig.macDinh[d.gioi] };
      } else S.trangPhuc = { ...S.trangPhuc, mat: d.guong };
      R.nv.datTrangPhuc(S.trangPhuc);
      capNhatHud();
      return veLaiChao();
    }
    case 'vao': {
      const ten = $('#ten-vao').value.trim();
      S.ten = ten ? ten.slice(0, 16) : S.ten || `Khach_${Math.floor(1000 + Math.random() * 9000)}`;
      capNhatHud();
      return g.vaoGame();
    }
    case 'toan-cuc':
      return document.documentElement.requestFullscreen?.();
    case 'khoe':
      return mo('khoe', { tab: 'ca', id: d.id, cm: d.cm ? Number(d.cm) : null });
    case 'khoe-loa':
      return mo('khoe', { tab: 'loa', tin: JSON.parse(d.tham) });
    case 'doi-lang':
      return setLang(d.lang);
    case 'ban-nhanh': {
      const idx = Number(d.i);
      const c = S.gio.splice(idx, 1)[0];
      if (!c) return veLai();
      const xu = giaBan(c);
      S.xu += xu;
      capNhatHud();
      g.chuHud(tr(`Sold ${loai(c.id).ten} · +${so(xu)} coins`, `Đã bán ${loai(c.id).ten} · +${so(xu)} xu`));
      return mo('gio-ca', { tab: 'ca', chon: Math.min(idx, Math.max(0, S.gio.length - 1)) });
    }
    case 'ban-het-nhanh': {
      if (!S.gio.length) return veLai();
      const soMon = S.gio.length;
      const xu = S.gio.reduce((s, c) => s + giaBan(c), 0);
      S.xu += xu;
      S.gio = [];
      capNhatHud();
      g.chuHud(tr(`Sold ${soMon} catches · +${so(xu)} coins`, `Đã bán ${soMon} món · +${so(xu)} xu`));
      return mo('gio-ca', { tab: 'ca', chon: 0 });
    }
    case 'tha': {
      S.gio.splice(tham.chon || 0, 1);
      S.vatLieu['vay-ca'] = (S.vatLieu['vay-ca'] || 0) + 1;
      capNhatHud();
      g.chuHud(tr('Released · +1 Fish Scale', 'Thả rồi · +1 vảy cá'));
      return mo('gio-ca', { tab: 'ca', chon: Math.min(tham.chon || 0, Math.max(0, S.gio.length - 1)) });
    }
    case 'ban-cho': {
      const c = S.gio.splice(Number(d.i), 1)[0];
      const xu = giaBan(c, tham.npc);
      S.xu += xu;
      const kv = congKyVat([c]);
      capNhatHud();
      if (kv.soKhe && HIEN_KY_VAT) g.chuHud(`Bán ${loai(c.id).ten} · +${so(xu)} xu · ${chuThuong({ vatLieu: kv.vatLieu })}`);
      NV.su('ban', { npc: tham.npc, so: 1, xu, soKhe: kv.soKhe });
      return veLai();
    }
    case 'ban-het': {
      const tien = S.gio.reduce((s, c) => s + giaBan(c, tham.npc), 0);
      const nguoi = nguoiBan(tham.npc).ten;
      const kv = Object.values(S.gio.reduce((m, c) => { const k = kyVatHien(c.id); if (k) m[k.id] = { ...k, so: (m[k.id]?.so || 0) + k.so }; return m; }, {}));
      const coXin = S.gio.some((c) => BAC.indexOf(loai(c.id)?.hiem) >= BAC.indexOf('hiem'));
      return xacNhan({ tieuDe: `Bán hết ${S.gio.length} món trong giỏ?`, noiDung: `${nguoi} trả <b>${so(tien)} xu</b>${kv.length ? `, thêm <b>${kv.map((k) => `${k.so} ${esc(k.ten)}`).join(', ')}</b>` : ''}.${coXin ? ' Cá Hiếm bán rồi là hết khoe đó nha.' : ''}`, nut: 'Bán hết', lam: 'chot-ban-het' });
    }
    case 'chot-ban-het': {
      const xu = S.gio.reduce((s, c) => s + giaBan(c, quayLai?.tham.npc), 0);
      const soMon = S.gio.length;
      S.xu += xu;
      const kv = congKyVat(S.gio);
      S.gio = [];
      capNhatHud();
      const q = quayLai;
      quayLai = null;
      if (kv.soKhe && HIEN_KY_VAT) g.chuHud(`Bán hết · +${so(xu)} xu · ${chuThuong({ vatLieu: kv.vatLieu })}`);
      if (soMon) NV.su('ban', { npc: q?.tham.npc, so: soMon, xu, soKhe: kv.soKhe });
      return mo('cho', { ...(q?.tham || {}), tab: 'ban' });
    }
    case 'dung-moi':
      S.moi = d.moi;
      capNhatHud();
      return veLai();
    case 'mua-moi': {
      const m = MOI.find((x) => x.id === d.moi);
      const n = Number(d.so);
      const tien = Math.round(m.gia * n * (n >= 50 ? 0.9 : 1));
      if (S.xu < tien) return g.chuHud('Không đủ xu rồi!');
      S.xu -= tien;
      S.soMoi[m.id] += n;
      capNhatHud();
      g.chuHud(`+${n} ${m.ten.toLowerCase()}`);
      NV.su('muaMoi', { npc: tham.npc, moi: m.id, so: n });
      return veLai();
    }
    case 'dung-can':
      S.can = tham.tab === 'skin' ? S.can : d.id;
      if (tham.tab === 'skin') S.skin = d.id;
      return veLai();
    case 'mua-can': {
      const m = [...CAN, ...SKIN].find((x) => x.id === d.id);
      if (S.xu < m.gia) return g.chuHud(tr('Not enough coins!', 'Không đủ xu rồi!'));
      S.xu -= m.gia;
      if (CAN.includes(m)) {
        S.canCo.add(m.id);
        if (DEMO) S.can = m.id;
      } else {
        S.skinCo.add(m.id);
        if (DEMO) S.skin = m.id;
      }
      capNhatHud();
      g.chuHud(tr(`Purchased ${m.ten}!`, `Mua ${m.ten}!`));
      return veLai();
    }
    case 'mua-do':
      if (!duocBan(nguoiBan(tham.npc), 'do', d.id)) return g.chuHud('Món này chỉ bán đúng dịp lễ, ghé lại sau nha!');
      if (S.xu < giaDo(d.id)) return g.chuHud(tr('Not enough coins!', 'Không đủ xu rồi!'));
      S.xu -= giaDo(d.id);
      S.doCo.add(d.id);
      capNhatHud();
      g.chuHud(tr('Added to Wardrobe!', 'Đồ mới đã vào tủ!'));
      return veLai();
    case 'nang-cap': {
      const m = CAN.find((c) => c.id === S.can);
      const b = buocNangCan(m);
      if (!b) return veLai();
      return xacNhan({
        tieuDe: tr(`Upgrade ${m.ten} to +${b.len}?`, `Nâng ${m.ten} lên +${b.len}?`),
        noiDung: tr(
          `Costs <b>${so(b.xu)} coins</b> and <b>${b.vay} Fish Scales</b> for +${phanTramCap()}% Durability. Success chance: ${Math.round(b.thanh * 100)}% (on fail, coins are kept and only scales are used).`,
          `Tốn <b>${so(b.xu)} xu</b> và <b>${b.vay} vảy cá</b>, Độ bền thêm ${phanTramCap()}%. Tỉ lệ thành ${Math.round(b.thanh * 100)}%, hỏng thì chỉ mất vảy cá, giữ xu, cần không bị gì.`,
        ),
        nut: tr('Upgrade Now', 'Nâng luôn'),
        lam: 'chot-nang-cap',
      });
    }
    case 'chot-nang-cap': {
      const m = CAN.find((c) => c.id === S.can);
      const b = buocNangCan(m);
      if (!b) {
        quayLai = null;
        return mo('can-cau', { tab: 'can' });
      }
      if (S.xu < b.xu) return g.chuHud(tr('Not enough coins!', 'Không đủ xu rồi!'));
      if ((S.vatLieu['vay-ca'] || 0) < b.vay) return g.chuHud(tr(`Need ${b.vay} Fish Scales!`, `Chưa đủ ${b.vay} vảy cá!`));
      quayLai = null;
      S.vatLieu['vay-ca'] -= b.vay;
      const thanh = Math.random() < b.thanh;
      if (thanh) {
        S.xu -= b.xu;
        S.capCan[m.id] = b.len;
      }
      capNhatHud();
      g.chuHud(thanh ? `${m.ten} +${b.len}!` : tr('Upgrade failed (coins kept). Try again!', 'Hỏng rồi, mất vảy cá. Thử lại nha!'));
      return mo('can-cau', { tab: 'can' });
    }
    case 'noi-tiep':
      return mo('npc', { ...tham, cau: (cauNpc(tham.npc, tham.cau) + 1) % NPC[tham.npc].noi.length });
    case 'xem-hang':
      return mo('cho', { taiCho: true, npc: d.npc });
    case 'xong-buoc':
      NV.nhanBuoc(d.npc);
      return dong();
    case 'nhan-viec': {
      const tom = NV.nhan(d.id);
      if (tom) {
        amThanh.phat('duoc');
        g.chuHud(`Nhận thưởng: ${tom}`);
      }
      capNhatHud();
      return veLai();
    }
    case 'bo-qua': {
      const v = NV.CHUOI.find((b) => b.thuong?.can);
      return xacNhan({ tieuDe: 'Bỏ qua hướng dẫn?', noiDung: `Vẫn nhận ${v ? `<b>${CAN.find((c) => c.id === v.thuong.can)?.ten}</b> và ` : ''}mồi của ${NPC[NV.CHUOI[0].npc].ten}, bỏ phần thưởng xu của các bước còn lại.`, nut: 'Bỏ qua', lam: 'chot-bo-qua' });
    }
    case 'chot-bo-qua': {
      quayLai = null;
      const tom = NV.boQua();
      capNhatHud();
      if (tom) g.chuHud(tom);
      return mo('nhiem-vu', { tab: 'ngay' });
    }
    case 'di-nha-toi':
      dong();
      return g.veNha?.();
    case 'di-vung':
      dong();
      return g.diMap(d.map);
    case 'deo':
      if (!DH.deo(d.id)) return;
      capNhatHud();
      g.chuHud(`Đeo danh hiệu <b>${S.danhHieu}</b>`);
      return veLai();
    case 'cai-dat': {
      const v = d.v === 'true' ? true : d.v === 'false' ? false : /^\d+$/.test(d.v) ? Number(d.v) : d.v;
      S.caiDat[d.khoa] = v;
      g.apCaiDat(S.caiDat);
      return veLai();
    }
    case 'choi-lai':
      return xacNhan({
        tieuDe: tr('Reset demo progress?', 'Chơi lại từ đầu?'),
        noiDung: tr(
          'This clears your catches, Fish Dex, and saved outfit on this browser and restarts with fresh demo gear.',
          `Xoá hết xu, giỏ cá, sổ cá, đồ đã mua và chỗ đang đứng trên máy này${R.goi.dongTaiKhoan?.() ? ' và bản lưu trên máy chủ' : ''}. <b>Không lấy lại được.</b>`,
        ),
        nut: tr('Reset & Restart', 'Xoá, chơi lại'),
        lam: 'chot-choi-lai',
      });
    case 'chot-choi-lai':
      quayLai = null;
      return g.choiLai();
    case 'gui-the':
      return guiThe();
    case 'nhan-so-ca':
      nhanSoCa(d.map, d.moc);
      return veLai();
    case 'chep-link':
      navigator.clipboard?.writeText(el.previousElementSibling.value).catch(() => {});
      return g.chuHud('Đã chép link');
    default:
      return VIEC_THEM[viec]?.(el, tham);
  }
}

function veLaiChao() {
  const v = $('#ten-vao').value;
  mo('chao', tham);
  $('#ten-vao').value = v;
}

// ---------- tủ đồ (bảng bên, rộng cố định 360 px) ----------
let tuDo = { o: 'ao', huong: 'xuong' };

function moTuDo(t = {}) {
  if (dangMoTen) dong();
  bangMoi.hidden = true;
  tuDo = { ...tuDo, ...t };
  veTuDo();
  R.goi.khiDoiMan?.('tu-do');
}

function veTuDo() {
  const { o, huong } = tuDo;
  const tp = S.trangPhuc;
  const nho = $('#gui').classList.contains('dien-thoai');
  const coO = (cat) => nho ? `data-k-hien="${VUNG_CAT[cat][4] * 2 / 3}"` : '';
  const boi = R.nv.oBiChe.get(o);
  const tenMon = (id) => {
    const raw = Object.values(R.rig.tuDo).flat().find((m) => m.id === id)?.ten;
    return tDo(id, raw);
  };
  let luoi;
  if (o === 'mat') {
    const dang = matCua(tp);
    luoi = R.rig.guongMat.map((m) => `<button class="o-do ${dang === m.id ? 'bat' : ''}" data-guong="${m.id}">${canvasNv({ ...tp, mat: m.id }, 'mat', `${coO('mat')} data-mat="${S.mat || 'binh-thuong'}"`)}<b>${tMat(m.id, m.ten)}</b></button>`).join('')
      + `<div class="hang-bieu-cam"><span>${tr('Expression', 'Biểu cảm')}</span>${MAT.map(([id, ten]) => `<button class="chip ${S.mat === id ? 'bat' : ''}" data-mat="${id}">${ten}</button>`).join('')}</div>`;
  } else {
    const ds = R.rig.tuDo[o].filter((m) => phatHanh(m.id) && (!R.rigMem || R.rigMem.huong.xuong.do[o]?.[m.id]));
    luoi = (o === 'non' ? `<button class="o-do khong ${tp.non ? '' : 'bat'}" data-do="">${tr('None', 'Không đội')}</button>` : '')
      + ds.map((m) => {
        const co = DEMO || S.doCo.has(m.id);
        return `<button class="o-do ${tp[o] === m.id ? 'bat' : ''} ${co ? '' : 'khoa'}" data-do="${m.id}" ${co ? '' : `data-chu-thich="Chưa có. ${nguoiBanDo(m.id)}: ${so(giaDo(m.id))} xu"`}>
          ${canvasNv({ ...tp, [o]: m.id }, vungDo(o, m.id), coO(vungDo(o, m.id)))}<b>${tDo(m.id, m.ten)}</b></button>`;
      }).join('');
  }
  const dangMac = ['ao', 'non'].map((x) => tp[x] && tenMon(tp[x])).filter(Boolean).join(' · ') || tr('Casual Outfit', 'Đồ ở nhà');
  bangBen.hidden = false;
  bangBen.innerHTML = `
    <div class="dau-bang"><b>${ic('tu-do', 40)}<span class="tx-tieu-de">${tr('Wardrobe', 'Tủ đồ')}</span></b><span class="hang-chip"><button class="chip" data-mo="thu-cung">${tr('Pets', 'Thú cưng')}</button>${DEMO ? `<button class="chip" data-mo="xe">${tr('Rides', 'Xe')}</button>` : `<button class="chip" data-mo="cho" data-tham="${thamSoJson({ tab: 'do' })}">Mua thêm</button>`}<button class="chip vuong dong" data-dong-ben aria-label="${tr('Close', 'Đóng')}">×</button></span></div>
    <div class="xem-nv">${canvasNv(tp, 'toan', `${coO('toan')} data-huong="${huong}" data-mat="${S.mat || 'binh-thuong'}"`)}
      <div class="ten-bo">${tr('Wearing', 'Đang mặc')}<small>${dangMac}</small></div>
      <div class="xoay">${[['xuong', '↓'], ['xuong-trai', '↙'], ['trai', '←'], ['len-trai', '↖'], ['len', '↑'], ['len-phai', '↗'], ['phai', '→'], ['xuong-phai', '↘']].map(([h, k]) => `<button class="chip vuong ${h === huong ? 'bat' : ''}" data-huong="${h}" data-chu-thich="${tr('Rotate', 'Xoay xem')}">${k}</button>`).join('')}</div>
    </div>
    <div class="hang-o-do">${Object.entries(TEN_O).map(([k, ten]) => `<button class="chip ${k === o ? 'bat' : ''}" data-o="${k}">${ten}</button>`).join('')}</div>
    <div class="danh-sach-do ${boi ? 'bi-che' : ''}" ${boi ? `data-chu-thich="${tr(`Covered by <b>${tenMon(boi)}</b>`, `Đang bị <b>${tenMon(boi)}</b> che`)}"` : ''}><div class="luoi-do">${luoi}</div></div>
    ${boi ? `<p class="bi-che-note">${tr(`${TEN_O[o]} is currently covered by <b>${tenMon(boi)}</b>.`, `${TEN_O[o]} đang bị <b>${tenMon(boi)}</b> che, cởi món đó ra là hiện lại.`)}</p>` : ''}`;
  veNhanVat(bangBen);
  R.goi.khopPixel(bangBen);
}

function bamTrongBen(e) {
  const el = e.target.closest('button');
  if (!el || el.disabled) return;
  if (el.hasAttribute('data-dong-ben')) return dongBen();
  if (el.dataset.mo) {
    dongBen();
    return mo(el.dataset.mo, el.dataset.tham ? JSON.parse(el.dataset.tham) : {});
  }
  if (el.dataset.o) tuDo.o = el.dataset.o;
  else if (el.dataset.huong) tuDo.huong = el.dataset.huong;
  else if (el.dataset.mat !== undefined) {
    S.mat = el.dataset.mat;
    R.nv.datMat(S.mat || null);
  } else if (el.dataset.do !== undefined || el.dataset.guong) {
    if (el.classList.contains('khoa')) return;
    S.trangPhuc = el.dataset.guong ? { ...S.trangPhuc, mat: el.dataset.guong } : { ...S.trangPhuc, [tuDo.o]: el.dataset.do || null };
    R.nv.datTrangPhuc(S.trangPhuc);
    capNhatHud();
  } else return;
  veTuDo();
}

// ---------- chọn mồi (bảng nhỏ trên nút Mồi) ----------
function batTatMoi() {
  if (!bangMoi.hidden) {
    bangMoi.hidden = true;
    return;
  }
  veMoi();
  bangMoi.hidden = false;
}

function veMoi() {
  bangMoi.innerHTML = `<div class="dau-bang"><b>${ic('moi-giun', 40)}<span class="tx-tieu-de">${tr('Select Bait', 'Chọn mồi')}</span></b></div>
    ${MOI.filter(coMoi).map((m) => {
      const khoa = (m.capMo && S.cap < m.capMo) || !S.soMoi[m.id];
      return `<button class="dong-moi ${S.moi === m.id ? 'bat' : ''} ${khoa ? 'khoa' : ''}" data-moi="${m.id}" ${khoa ? `data-chu-thich="${m.capMo && S.cap < m.capMo ? tr(`Requires Lv.${m.capMo}`, `Cấp ${m.capMo} mới dùng được`) : tr('Out of bait', 'Hết mồi, mua ở Chợ cá')}"` : ''}>${ic(m.icon, 40)}<b>${m.ten}</b><span class="so">×${S.soMoi[m.id]}</span><small>${m.ghiChu}</small></button>`;
    }).join('')}
    ${DEMO ? '' : `<button class="chip" data-mo="cho" data-tham="${thamSoJson({ tab: 'moi' })}">Mua thêm ở Chợ cá</button>`}`;
  R.goi.khopPixel(bangMoi);
}

function bamTrongMoi(e) {
  const el = e.target.closest('button');
  if (!el) return;
  if (el.dataset.mo) {
    bangMoi.hidden = true;
    return mo(el.dataset.mo, JSON.parse(el.dataset.tham));
  }
  if (el.classList.contains('khoa')) return;
  S.moi = el.dataset.moi;
  capNhatHud();
  veMoi();
}

// ---------- khi câu được (gọi từ cảnh) ----------
export function khiCauDuoc(id, cm) {
  const l = loai(id);
  const lanDau = !S.daMo.has(id);
  const kyLuc = !!(cm && l.cm && (S.kyLuc[id] || 0) < cm && !lanDau);
  S.daMo.add(id);
  if (lanDau) S.moiMo.add(id);
  if (!S.dotBien[id]?.length) S.dotBien[id] = ['goc'];
  if (cm && l.cm && (S.kyLuc[id] || 0) < cm) S.kyLuc[id] = cm;
  S.soCon[id] = (S.soCon[id] || 0) + 1;
  S.gio.unshift({ id, cm, luc: new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' }) });
  if (S.soMoi[S.moi] > 0) S.soMoi[S.moi] -= 1;
  const lenCap = congKn(Math.round((KN_HIEM[l.hiem] || 10) * (R.goi.heSoKn?.() ?? 1))); // kinh nghiệm theo độ hiếm (rau má nhân thêm)
  capNhatHud();
  const xin = BAC.indexOf(l.hiem) >= BAC.indexOf('hiem');
  return { l, lanDau, kyLuc, lenCap, moKetQua: lanDau || kyLuc || xin };
}

export function baoCa(id, cm) {
  const l = loai(id);
  const el = $('#bao-ca');
  el.hidden = false;
  el.className = 'bao-ca bang-giay';
  el.style.cssText = mau(l.hiem);
  el.innerHTML = `<span class="khung-anh">${anhThe(id)}</span><b>${l.ten}</b><small>${cm ? `${cm} cm` : tr('relic', 'rác')} · ${tr('added to basket', 'đã vào giỏ')}</small>${nhanHiem(l.hiem)}`;
  clearTimeout(baoCa.hen);
  baoCa.hen = setTimeout(() => {
    el.hidden = true;
  }, 3200);
}

export { mau as mauHiem };
