// GUI của game Xóm Câu (choi.html): dữ liệu (loài 3 map, cần, mồi, trạng thái người chơi) + vẽ hộp thoại, tủ đồ, chọn mồi.
// Tách từ bản xem trước src/man-hinh/gui-xem-truoc-man.js (trang 21 giữ nguyên, không sửa); cùng bộ lớp CSS và chữ pixel.
// Game nối vào bằng ket({ rig, nv, goi }); móc trong `goi`: khopPixel, chuHud, vaoGame, apCaiDat, moCho, diMap, choiLai,
// khiDoi, banDoNho, gocNhin, thongTinChao, khiDoiMan.
import { pixelHoa } from '../man-hinh/chu-pixel.js';
import { MAP as TEN_MAP, SINH_VAT } from '../man-hinh/sinh-vat-moi.js';

// đường dẫn tính từ file này nên trang ở thư mục nào cũng đúng
const ASSET = new URL('../../03-asset-xu-ly/', import.meta.url).href;
const X1 = `${ASSET}x1/`;
const BONG = `${ASSET}bong/`;
const DOT_BIEN = `${ASSET}dot-bien/`;
const ICON = `${ASSET}gui/icon/`;
const THE_LOA = new URL('../man-hinh/share-loa-phuong.html', import.meta.url).href;

export const HIEM = { rac: 'Rác', thuong: 'Thường', kha: 'Khá', hiem: 'Hiếm', quy: 'Quý', 'huyen-thoai': 'Huyền Thoại', 'than-thoai': 'Thần Thoại' };
const BAC = Object.keys(HIEM);

// ---------- loài ----------
// 12 con cũ, đã xếp lại về 3 map (vung = id map; nuoc = chỉ ra ở vùng nước có id đó trong JSON map).
const LOAI_CU = [
  { id: 'ca-ro-dong', ten: 'Cá Rô Đồng', hiem: 'thuong', cm: [8, 22], noi: 'Ao Làng', hanhVi: 'Rỉa mồi lắt nhắt rồi mới cắn thật', meme: 'Nhỏ mà có võ, cắn câu như bị ai đòi nợ.', gia: 40, vung: 'ao-lang' },
  { id: 'ca-loc', ten: 'Cá Lóc', hiem: 'kha', cm: [25, 70], noi: 'Bờ Sông', hanhVi: 'Giật mạnh một phát rồi lặn sâu', meme: 'Nướng trui thơm cả xóm, nhưng phải câu lên được đã.', gia: 180, vung: 'bo-song' },
  { id: 'ca-chep', ten: 'Cá Chép', hiem: 'kha', cm: [20, 60], noi: 'Ao Làng', hanhVi: 'Rỉa mồi nhiều lần, phao nhấp nháy liên tục', meme: 'Cuối năm đắt hàng nhất xóm, ông Táo đặt trước rồi.', gia: 150, vung: 'ao-lang' },
  { id: 'ca-tre-trau', ten: 'Cá Trê Trâu', hiem: 'hiem', cm: [20, 50], noi: 'Ao Làng', hanhVi: 'Giật mồi của người câu kế bên', meme: 'Chuyên giật mồi người khác rồi spam biểu cảm. Câu được nó là thắng một đứa trẻ trâu.', gia: 420, vung: 'ao-lang' },
  { id: 'ca-ro-phi-cong', ten: 'Cá Rô Phi Công', hiem: 'hiem', cm: [15, 35], noi: 'Ao Làng', hanhVi: 'Nhảy vọt khỏi mặt nước lúc bị kéo', meme: 'Đeo kính phi công, bay khỏi mặt nước 3 lần mới chịu lên bờ.', gia: 380, vung: 'ao-lang' },
  { id: 'cua-cang-may-xuc', ten: 'Cua Càng Máy Xúc', hiem: 'quy', cm: [10, 25], noi: 'Ao Làng', hanhVi: 'Kéo lâu quá là nó cắt dây', meme: 'Cua đột biến, càng to hơn cái xẻng, cắt dây cước như cắt bún.', gia: 1200, vung: 'ao-lang', goiY: 'Hay núp ở bờ đá, câu sát mép ao thử xem.' },
  { id: 'dep-to-ong', ten: 'Dép Tổ Ong Lẻ', hiem: 'rac', noi: 'Đáy Ao Làng', hanhVi: 'Nằm im, kéo nặng như cá thật', meme: 'Chiếc còn lại chắc đang ở nhà ai đó.', gia: 5, vung: 'ao-lang' },
  { id: 'lon-mop', ten: 'Lon Móp', hiem: 'rac', noi: 'Hồ Bến Ông Ba', hanhVi: 'Kéo lên kêu lọc xọc', meme: 'Bán ve chai 20 xu, còn hơn về tay không.', gia: 20, vung: 'ben-ong-ba' },
  { id: 'dien-thoai-vang', ten: 'Điện Thoại Cục Gạch Vàng', hiem: 'rac', noi: 'Đáy Ao Làng', hanhVi: 'Rung bần bật y như cá cắn', meme: 'Rác huyền thoại. Nghe nói vẫn còn 2 vạch pin.', gia: 800, vung: 'ao-lang', goiY: 'Nghe nói vẫn còn 2 vạch pin...', hiemHon: true },
  { id: 'con-luon-leo', ten: 'Con Lươn Lẹo', hiem: 'hiem', cm: [30, 80], noi: 'Bãi bùn Bờ Sông', hanhVi: 'Hay tuột lưỡi câu giữa chừng', meme: 'Hứa cắn câu rồi lại tuột, y chang người yêu cũ.', gia: 400, vung: 'bo-song', nuoc: ['bai-bun'], goiY: 'Sống ở chỗ bùn, không phải ở sông.' },
  { id: 'ca-bong-cua-tam', ten: 'Cá Bống Của Tấm', hiem: 'huyen-thoai', cm: [10, 18], noi: 'Giếng làng (Ao Làng)', hanhVi: 'Chỉ ngoi lên khi được gọi đúng câu', meme: 'Chỉ hiện khi có người gõ "bống bống bang bang" cạnh giếng làng.', gia: 9999, vung: 'ao-lang', nuoc: ['gieng'], goiY: 'Thả câu xuống giếng làng thử xem...' },
  { id: 'kraken-con', ten: 'Kraken Con Chưa Cai Sữa', hiem: 'quy', cm: [20, 40], noi: 'Nước sâu Bờ Sông', hanhVi: 'Hút sạch mồi trong thùng', meme: 'Hút sạch mồi trong thùng. Câu nhiều quá thì Kraken Mẹ lên đòi con.', gia: 1500, vung: 'bo-song', nuoc: ['nuoc-sau'], goiY: 'Ở chỗ nước sâu, có gì đó phát sáng.' },
];

// Bảng loài đầy đủ: 12 con cũ + 40 con mới trong sinh-vat-moi.js (độ hiếm, map, giá đề xuất, chưa duyệt; dùng tạm cho bản MVP).
// Tên và cỡ cm của con mới lấy từ rig.json (bản trong cảnh), thiếu thì lấy dòng ghi tạm trong sinh-vat-moi.js.
export const LOAI = [];
export function napLoai(rig) {
  if (LOAI.length) return LOAI;
  LOAI.push(...LOAI_CU);
  for (const s of SINH_VAT) {
    if (s.dot === 0 || LOAI.some((l) => l.id === s.id)) continue;
    const c = rig?.ca?.[s.id];
    const cm = c?.cm || s.cm;
    LOAI.push({
      id: s.id, ten: c?.ten || s.ten || s.id, hiem: s.hiem, cm: s.hiem === 'rac' || !cm?.[1] ? undefined : cm,
      noi: TEN_MAP[s.map], hanhVi: s.hanhVi, meme: s.meme, gia: s.gia, vung: s.map,
    });
  }
  return LOAI;
}
export const loai = (id) => LOAI.find((l) => l.id === id);

// bề rộng ảnh x1 (03-asset-xu-ly/x1) để chọn hệ số phóng trong khung chi tiết
const CO_X1 = {
  'ba-ba': 60, 'ba-khia': 42, 'banh-xe-dap': 38, 'bich-tra-da': 34, 'ca-bay-mau': 44, 'ca-bong-cua-tam': 50, 'ca-bong-tuong': 60, 'ca-chach-lau': 70,
  'ca-chep-hoa-rong': 62, 'ca-chep': 58, 'ca-cuong': 46, 'ca-dieu-hong': 52, 'ca-ho': 62, 'ca-huong': 50, 'ca-koi': 56, 'ca-lang': 58, 'ca-leo': 70,
  'ca-lia-thia': 48, 'ca-lim-kim': 64, 'ca-linh': 44, 'ca-loc': 62, 'ca-long-tong': 42, 'ca-me-vinh': 50, 'ca-noc': 42, 'ca-ro-dong': 42,
  'ca-ro-phi-cong': 54, 'ca-sac-ran': 48, 'ca-sau-hoa-ca': 62, 'ca-that-lat': 60, 'ca-thoi-loi': 44, 'ca-tra': 60, 'ca-tram-co': 58, 'ca-tre-trau': 62,
  'ca-vang-mat-loi': 44, 'cap-long': 34, 'con-luon-leo': 54, 'cua-cang-may-xuc': 62, 'dep-to-ong': 38, 'dien-thoai-vang': 24, 'ech-ca-si': 46,
  'heo-dat': 38, 'kraken-con': 46, 'lon-mop': 34, 'luc-binh': 38, 'non-bao-hiem': 36, 'non-la-thung': 34, 'nong-noc': 36, 'oc-buou-vang': 40,
  'rua-tai-do': 50, 'thuong-luong-con': 62, 'tom-cang-xanh': 58, 'trai-dua': 36,
};
const kTo = (id) => ((CO_X1[id] || 60) <= 40 ? 4 : 3); // phóng to trong khung chi tiết: vật nhỏ x4, cá x3

const DOT_BIEN_TEN = [['goc', 'Gốc'], ['vay-vang', 'Vảy Vàng'], ['do-tet', 'Đỏ Tết'], ['phat-sang', 'Phát Sáng'], ['bach-tang', 'Bạch Tạng'], ['nhiem-xa', 'Nhiễm Xạ'], ['pha-le', 'Pha Lê']];
const CO_DOT_BIEN = ['ca-ro-dong', 'ca-chep']; // loài đã có ảnh đột biến trong 03-asset-xu-ly/dot-bien

export const CAN = [
  { id: 'can-tre', ten: 'Cần Tre', hiem: 'thuong', hop: 'Ao, mương', chiSo: [['Sức kéo', 42, '42'], ['Độ bền', 80, '80/100'], ['Tầm quăng', 52, '26 m'], ['Độ nhạy', 70, '7/10']], net: 'Hút Lộc: +4% gặp cá Hiếm trở lên', netKhoa: '???: câu thêm 88 con để lộ' },
  { id: 'can-may', ten: 'Cần Máy', hiem: 'kha', hop: 'Sông, hồ', gia: 5000, chiSo: [['Sức kéo', 64, '64'], ['Độ bền', 90, '90/100'], ['Tầm quăng', 80, '40 m'], ['Độ nhạy', 60, '6/10']], net: 'Thu Dây Nhanh: kéo nhanh hơn 15%' },
  { id: 'can-nam-cham', ten: 'Cần Nam Châm', hiem: 'hiem', hop: 'Chuyên câu rác xịn', gia: 12000, capMo: 10, chiSo: [['Sức kéo', 50, '50'], ['Độ bền', 70, '70/100'], ['Tầm quăng', 44, '22 m'], ['Độ nhạy', 40, '4/10']], net: 'Hút Sắt: rác hiếm ra nhiều gấp 3' },
  { id: 'can-khuong-tu-nha', ten: 'Cần Khương Tử Nha', hiem: 'huyen-thoai', hop: 'Lưỡi thẳng, cá tự nguyện', nguon: 'Rơi từ chúa vùng', chiSo: [['Sức kéo', 99, '99'], ['Độ bền', 100, '∞'], ['Tầm quăng', 100, '50 m'], ['Độ nhạy', 100, '10/10']], net: 'Nguyện Giả Thượng Câu: cá tự cắn' },
];
export const SKIN = [
  { id: 'skin-can-neon', ten: 'Neon Sài Gòn', hiem: 'hiem', gia: 8000, ghiChu: 'Đồ trang trí, không đổi chỉ số' },
  { id: 'skin-can-xuong-kraken', ten: 'Xương Kraken', hiem: 'quy', nguon: 'Sự kiện Kraken Mẹ', ghiChu: 'Đồ sự kiện, không bán' },
];

const MOI = [
  { id: 'giun', ten: 'Giun đất', icon: 'moi-giun', ghiChu: 'Cá Thường, Khá hay ăn', gia: 5 },
  { id: 'cam', ten: 'Cám thơm', icon: 'moi-cam', ghiChu: 'Cá Khá cắn mạnh hơn', gia: 15 },
  { id: 'tep', ten: 'Tép sống', icon: 'moi-tep', ghiChu: 'Cá Hiếm hay đớp', gia: 40 },
  { id: 'banh-mi', ten: 'Bánh mì nhúng sữa', icon: 'moi-banh-mi', ghiChu: 'Mồi bí truyền của Ông Tư', gia: 120, capMo: 10 },
];
const VAT_LIEU = [
  { id: 'vay-ca', ten: 'Vảy cá', icon: 'vay-ca', ghiChu: 'Rơi ra khi thả cá về ao, dùng nâng cấp cần' },
  { id: 'day-cuoc', ten: 'Dây cước rối', icon: 'day-cuoc', ghiChu: 'Gỡ ra được dây mới, hoặc bán ve chai' },
  { id: 'phieu-giam-gia', ten: 'Phiếu giảm giá chợ', icon: 'phieu-giam-gia', ghiChu: 'Giảm 10% một món ở Chợ cá' },
];

// Ba map của bản MVP (id trùng JSON trong 03-asset-xu-ly/map). Cá của mỗi map lấy theo `vung` của LOAI.
export const VUNG = [
  { id: 'ben-ong-ba', ten: TEN_MAP['ben-ong-ba'], cap: 1, mo: 'Góc vườn nhà Ông Ba, hồ lớn và cầu gỗ cho người mới tập câu.', dacSan: 'ca-lia-thia' },
  { id: 'ao-lang', ten: TEN_MAP['ao-lang'], cap: 1, mo: 'Ao lớn giữa làng, lối đá vòng quanh, chợ cá Bà Năm ở bờ đông.', dacSan: 'ca-tre-trau' },
  { id: 'bo-song', ten: TEN_MAP['bo-song'], cap: 1, mo: 'Bờ sông miền Tây: bến gỗ ra nước sâu, bãi bùn có lươn.', dacSan: 'ca-ho' },
];

// Tin loa phường: trang gọi có thể thêm tin mới vào đầu (themTinLoa).
export const TIN = [
  { luc: '17:42', html: 'Alo alo! Chợ Bà Năm thu <b>Cá Chép</b> giá gấp đôi, bà con tranh thủ!', hieuLuc: 'Cá Chép giá x2 · cả ngày', dang: true },
  { luc: '17:30', html: '<b>Sáu_SàiGòn</b> bị điện giật bất tỉnh 10 giây vì có người chích cá kế bên!', hieuLuc: 'Choáng 10 giây', khoe: true },
  { luc: '17:05', html: 'Trời chuyển mát, cá <b>Hiếm</b> ở Ao Làng cắn câu nhiều hơn chút xíu.', hieuLuc: 'Cá Hiếm +10% · 30 phút' },
  { luc: '16:48', html: '<b>Bé_Na</b> vừa câu được <b>Cá Rô Phi Công</b> 31 cm, kỷ lục tuần của xóm!' },
  { luc: '16:20', html: 'Ai làm rơi chiếc <b>dép tổ ong</b> bên trái xuống ao thì lên nhận nha.' },
];
export function themTinLoa(t) {
  TIN.splice(1, 0, t); // tin 0 là tin đang có hiệu lực, giữ ở đầu
  if (TIN.length > 12) TIN.length = 12;
}

// Danh hiệu: điều kiện tính từ trạng thái người chơi (tien = tiến độ hiện ra khi chưa có).
const demRac = () => Object.entries(S.soCon).reduce((s, [id, n]) => s + (loai(id)?.hiem === 'rac' ? n : 0), 0);
const DANH_HIEU = [
  { ten: 'Tay Câu Mới', dk: 'Vào xóm câu lần đầu', co: () => true },
  { ten: 'Tay Câu Ao Làng', dk: 'Mở hết cá Thường, Khá ở Ao Làng', co: () => LOAI.filter((l) => l.vung === 'ao-lang' && ['thuong', 'kha'].includes(l.hiem)).every((l) => S.daMo.has(l.id)), tien: () => { const ds = LOAI.filter((l) => l.vung === 'ao-lang' && ['thuong', 'kha'].includes(l.hiem)); return `${ds.filter((l) => S.daMo.has(l.id)).length}/${ds.length}`; } },
  { ten: 'Dân Ba Bến', dk: 'Đi tới đủ cả 3 map', co: () => S.mapDaDen.size >= VUNG.length, tien: () => `${S.mapDaDen.size}/${VUNG.length}` },
  { ten: 'Thánh Câu Rác', dk: 'Câu được 50 món rác', co: () => demRac() >= 50, tien: () => `${demRac()}/50` },
  { ten: 'Khắc Tinh Cá Trê', dk: 'Câu 10 Cá Trê Trâu', co: () => (S.soCon['ca-tre-trau'] || 0) >= 10, tien: () => `${S.soCon['ca-tre-trau'] || 0}/10` },
  { ten: 'Đại Gia Xóm Câu', dk: 'Có 10.000 xu trong túi', co: () => S.xu >= 10000, tien: () => `${so(S.xu)}/10.000` },
  { ten: 'Người Gọi Bống', dk: 'Câu được Cá Bống Của Tấm', co: () => S.daMo.has('ca-bong-cua-tam'), tien: () => '???' },
];
const BANG_VANG = [
  ['Hải_CầnThủ', 12840, 'Cá Lóc 69 cm'], ['LongXuyên_Fisher', 11200, 'Cá Chép 58 cm'], ['Bé_Na', 9760, 'Cá Rô Phi Công 31 cm'],
  ['Sáu_SàiGòn', 8905, 'Cá Trê Trâu 47 cm'], ['Út_Mít', 8310, 'Cá Lóc 61 cm'], ['Na_CàMau', 7450, 'Điện Thoại Cục Gạch Vàng'],
  ['Tí_Lớp5', 6120, 'Cá Chép 49 cm'],
];

// Tủ đồ: món chưa có thì khoá, mua ở Chợ. Đồ người nhện chỉ để thử (luật: không phát hành nhân vật có bản quyền) nên không đưa vào.
// Đồ của NPC Ông Ba cũng chưa bán.
const KHONG_PHAT_HANH = new Set(['do-nguoi-nhen', 'mu-nguoi-nhen', 'toc-ong-ba', 'ao-ba-ba-nau', 'quan-dai-den']);
// giá theo thang tiền câu cá (cá Thường 10-60 xu, Khá 120-220 xu): vài chuyến câu là mua được một món
const GIA_DO = { 'ao-ba-lo-xanh': 150, 'ao-ba-lo-soc': 250, 'ao-dai-do': 1200, 'quan-dui-do': 120, 'quan-dui-kaki': 180, 'dep-lao-do': 80, 'non-la': 300, 'mu-tai-beo': 360, 'khan-dong-do': 600 };
const TEN_O = { toc: 'Tóc', ao: 'Áo', quan: 'Quần', dep: 'Dép', non: 'Nón', mat: 'Mặt' };
const MAT = [['', 'Tự động'], ['binh-thuong', 'Bình thường'], ['vui', 'Vui'], ['ngac-nhien', 'Ngạc nhiên']];

// Trạng thái người chơi: game gọi datNguoiMoi() rồi napS(bản lưu) trước khi dùng.
export const S = {};

const TAP_HOP = ['doCo', 'daMo', 'moiMo', 'canCo', 'skinCo', 'mapDaDen'];
// Người chơi mới: túi gần trống, đồ cơ bản, ít mồi giun.
export function datNguoiMoi(gocNhinMacDinh) {
  Object.assign(S, {
    ten: '', gioi: 'nam', cap: 1, kn: 0, knMax: 100, xu: 200, danhHieu: 'Tay Câu Mới', trangPhuc: null, mat: '',
    doCo: new Set(['toc-ngan', 'toc-duoi-ngua', 'ao-ba-lo-trang', 'quan-dui-xanh', 'dep-lao-xanh', 'non-la']),
    moi: 'giun', soMoi: { giun: 30, cam: 0, tep: 0, 'banh-mi': 0 },
    gio: [], gioToiDa: 30, daMo: new Set(), moiMo: new Set(), kyLuc: {}, soCon: {}, dotBien: {},
    can: 'can-tre', capCan: 1, skin: '', canCo: new Set(['can-tre']), skinCo: new Set(),
    vatLieu: { 'vay-ca': 0, 'day-cuoc': 0, 'phieu-giam-gia': 0 },
    caiDat: { nhac: 'vua', tiengDong: 'vua', gocNhin: gocNhinMacDinh ?? 1, hienTen: true, hienChat: true, loiMoi: 'ban-be' },
    phong: '', map: 'ben-ong-ba', mapDaDen: new Set(), viTri: null, giayCau: 0,
  });
}
// Lưu và nạp: Set thành mảng; khoá lạ bỏ qua, khoá thiếu giữ giá trị người mới.
export function xuatS() {
  const r = {};
  for (const [k, v] of Object.entries(S)) r[k] = v instanceof Set ? [...v] : v;
  return r;
}
export function napS(du) {
  for (const [k, v] of Object.entries(du || {})) {
    if (!(k in S)) continue;
    if (TAP_HOP.includes(k)) S[k] = new Set(Array.isArray(v) ? v : []);
    else if (v && typeof v === 'object' && !Array.isArray(v) && S[k] && typeof S[k] === 'object' && !Array.isArray(S[k])) S[k] = { ...S[k], ...v };
    else S[k] = v;
  }
}

// ---------- tiện ích ----------
const $ = (s, r = document) => r.querySelector(s);
const so = (n) => n.toLocaleString('vi-VN');
const mau = (h) => `--mau: var(--r-${h})`;
const nhanHiem = (h) => `<span class="nhan-hiem" style="${mau(h)}">${HIEM[h]}</span>`;
const px = (src, k, lop = '') => `<img class="px ${lop}" src="${src}" data-k="${k}" alt="">`;
const spr = (id, k = 1) => px(`${X1}${id}.png`, k);
const bong = (id, k = 1) => px(`${BONG}${id}.png`, k);
// icon GUI pixel: cỡ 12 đi kèm chữ, 20 cho nút và tiêu đề, 32 cho ô lớn; luôn phóng x2 như khung
const ic = (ten, co = 12, k = 2) => px(`${ICON}${ten}-${co}.png`, k);
// tiêu đề ruy băng đỏ (chữ pixel) đè lên cây tre trên của hộp thoại
const ruy = (tieuDe, icon = '') => `<h2 class="ruy">${icon ? ic(icon, 20) : ''}<span data-px="ruy">${tieuDe}</span></h2>`;
const tabs = (ds, dang) => ds.map(([id, ten]) => `<button class="chip ${id === dang ? 'bat' : ''}" data-tab="${id}">${ten}</button>`).join('');
const thamSoJson = (o) => JSON.stringify(o).replace(/"/g, '&quot;');

export function giaBan(c) {
  const l = loai(c.id);
  let g = l.gia;
  if (l.cm && c.cm) g = Math.round((l.gia * (0.7 + (0.6 * (c.cm - l.cm[0])) / (l.cm[1] - l.cm[0]))) / 5) * 5;
  return c.id === 'ca-chep' ? g * 2 : g; // tin loa phường: Chợ Bà Năm thu Cá Chép giá gấp đôi
}

function hop({ lop = '', rong, tieuDe, icon = '', phu = '', tab = '', than, chan = '' }) {
  return `<section class="hop-thoai ${lop}" style="width:${rong}px" role="dialog" aria-label="${tieuDe}">
    <button class="nut-dong" data-dong aria-label="Đóng">×</button>
    ${ruy(tieuDe, icon)}
    ${phu || tab ? `<header class="dau-hop">${phu ? `<span class="phu">${phu}</span>` : ''}${tab ? `<div class="hang-tab">${tab}</div>` : ''}</header>` : ''}
    <div class="than-hop">${than}</div>
    ${chan ? `<footer class="chan-hop">${chan}</footer>` : ''}
  </section>`;
}

function khungHiem(id, hiem, k, chuaMo = false) {
  return chuaMo
    ? `<div class="khung-hiem chua-mo">${bong(id, k)}</div>`
    : `<div class="khung-hiem" style="${mau(hiem)}"><div class="tia"></div>${spr(id, k)}</div>`;
}

const SAO = [[62, 92], [298, 70], [276, 214], [44, 214], [318, 150], [120, 60]];
const homNay = () => { const d = new Date(); return `${String(d.getDate()).padStart(2, '0')}/${String(d.getMonth() + 1).padStart(2, '0')}`; };
// game: chỉ bán được ở chợ (móc moCho), nút bán ở chỗ khác thành nút ra chợ
const banTaiCho = () => !!R?.goi.moCho;
export function theCa(id, cm, nguoi = S.ten) {
  const l = loai(id);
  return `<div class="the-ca" style="${mau(l.hiem)}">
    <div class="tia"></div>
    <div class="dau"><div class="logo-nho">Xóm Câu</div><div class="nhan">THẺ CÁ · ${HIEM[l.hiem].toUpperCase()}</div></div>
    ${px(`${X1}${id}.png`, 4, 'ca')}
    ${SAO.map(([x, y]) => `<i class="sao" style="left:${x}px;top:${y}px"></i>`).join('')}
    <div class="khoi">
      <div class="ten">${l.ten}</div>
      <div class="dong"><span>${HIEM[l.hiem].toUpperCase()}</span><span class="toi">${cm ? `${cm} cm` : 'rác xịn'}</span><span class="toi">${l.noi.split(',')[0]}</span></div>
      <div class="meme">${l.meme}</div>
      <div class="chan"><span>Người câu: <b>${nguoi}</b> · ${homNay()}</span><span>Chơi ngay trên trình duyệt</span></div>
    </div>
  </div>`;
}

// ---------- ảnh nhân vật ghép từ rig (như anh_xem trong src/nhan_vat_manh.py) ----------
// Ghép ở lưới nghệ thuật của rig (mảnh có cỡ nghệ thuật, toạ độ px thế giới chia rig.pixel ra số nguyên), không phóng:
// canvas ra có data-k (px GUI cho mỗi pixel nghệ thuật) để khopPixel phóng nguyên lần theo px thiết bị.
const THU_TU_LOP = ['quan', 'ao', 'dep', 'mat', 'toc', 'non'];
// vùng cắt theo pixel nghệ thuật (gốc ở chân) và data-k khi hiện
const VUNG_CAT = { toan: [-44, -86, 44, 8, 2], dau: [-27, -79, 27, -25, 1], ao: [-17, -40, 17, -6, 2], quan: [-17, -30, 17, 4, 2], dep: [-17, -24, 17, 10, 2] };
let R = null; // { rig, nv, goi }

export function anhXem(tp, { huong = 'xuong', mat = 'binh-thuong', cat = 'toan', vao = null } = {}) {
  const rig = R.rig;
  const P = rig.pixel || 1;
  const hg = huong === 'phai' ? 'trai' : huong;
  const h = rig.huong[hg];
  const [x0, y0, x1, y1] = VUNG_CAT[cat];
  const cv = document.createElement('canvas');
  cv.width = 100;
  cv.height = 110;
  const g = cv.getContext('2d');
  g.imageSmoothingEnabled = false; // nhân vật pixel: không làm mịn khi ghép mảnh
  const goc = [50, 96];
  const mon = {};
  for (const [o, id] of Object.entries(tp)) if (id && h.do[o]?.[id]) mon[o] = h.do[o][id];
  const che = new Set(Object.values(mon).flatMap((m) => m.che || []));
  const anNen = new Set(Object.values(mon).flatMap((m) => m.anNen || []));
  const dan = (p, catToc) => {
    g.save();
    if (catToc) {
      g.beginPath();
      catToc.forEach(([x, y], i) => (i ? g.lineTo(goc[0] + x / P, goc[1] + y / P) : g.moveTo(goc[0] + x / P, goc[1] + y / P)));
      g.closePath();
      g.clip();
    }
    g.drawImage(rig.anh(p.anh).source.resource, Math.round(goc[0] + p.x / P), Math.round(goc[1] + p.y / P));
    g.restore();
  };
  for (const ten of ['thanSau', ...h.thuTu]) {
    if (h.xuong[ten]?.anh && !anNen.has(ten)) dan(h.xuong[ten]);
    for (const o of THU_TU_LOP) {
      if (che.has(o)) continue;
      if (o === 'mat') {
        if (ten === 'dau' && h.mat?.[mat]) dan(h.mat[mat]);
      } else if (mon[o]?.[ten]) dan(mon[o][ten], o === 'toc' && mon.non ? mon.non.tocHien : null);
    }
  }
  const ra = vao || document.createElement('canvas');
  ra.width = x1 - x0;
  ra.height = y1 - y0;
  const o2 = ra.getContext('2d');
  o2.imageSmoothingEnabled = false;
  if (huong === 'phai') {
    o2.translate(ra.width, 0);
    o2.scale(-1, 1);
  }
  const sx = huong === 'phai' ? cv.width - (goc[0] + x1) : goc[0] + x0;
  o2.drawImage(cv, sx, goc[1] + y0, x1 - x0, y1 - y0, 0, 0, ra.width, ra.height);
  ra.dataset.k = String(VUNG_CAT[cat][4]);
  return ra;
}

// canvas có data-tp trong một khối HTML vừa chèn: vẽ nhân vật vào
function veNhanVat(goc) {
  for (const c of goc.querySelectorAll('canvas[data-tp]')) {
    anhXem(JSON.parse(c.dataset.tp), { cat: c.dataset.cat || 'toan', huong: c.dataset.huong || 'xuong', mat: c.dataset.mat || 'binh-thuong', vao: c });
  }
}
const canvasNv = (tp, cat = 'toan', them = '', kHien = VUNG_CAT[cat][4]) => `<canvas class="px" data-tp="${thamSoJson(tp)}" data-cat="${cat}" data-k="${kHien}" ${them}></canvas>`;

// ---------- trạng thái mở ----------
const lop = $('#lop-hop-thoai');
const bangBen = $('#bang-ben');
const bangMoi = $('#bang-moi');
let dangMoTen = null;
let tham = {};

export function ket(r) {
  R = r;
  napLoai(r.rig);
  if (!S.trangPhuc) S.trangPhuc = { ...r.nv.trangPhuc };
  lop.addEventListener('click', bamTrongHop);
  bangBen.addEventListener('click', bamTrongBen);
  bangMoi.addEventListener('click', bamTrongMoi);
  capNhatHud();
}

export const dangMo = () => dangMoTen;
export const dangMoBen = () => !bangBen.hidden;

export function mo(ten, t = {}) {
  if (ten === 'tu-do') return moTuDo(t);
  if (ten === 'moi') return batTatMoi();
  // game: chợ phải ra tận NPC (Bà Năm, Ông Ba) mới mở; móc moCho đi tới rồi gọi lại với taiCho
  if (ten === 'cho' && R.goi.moCho && !t.taiCho) return R.goi.moCho(t);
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
  R.goi.khopPixel(lop);
  pixelHoa(lop);
  R.goi.khiDoiMan?.(ten);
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
  $('#so-xu').textContent = so(S.xu);
  $('#so-moi-hud').textContent = S.soMoi[S.moi];
  $('#so-moi-nut').textContent = S.soMoi[S.moi];
  const moi = MOI.find((m) => m.id === S.moi);
  for (const id of ['#icon-moi-hud', '#icon-moi-nut']) $(id).src = `${ICON}${moi.icon}-20.png`;
  $('#dem-gio').textContent = S.gio.length ? S.gio.length : '';
  $('#moi-so-ca').hidden = !S.moiMo.size;
  const soCap = $('#so-cap');
  if (soCap && (soCap.dataset.chu ?? soCap.textContent.trim()) !== String(S.cap)) soCap.textContent = S.cap;
  const kn = $('.the-nguoi-choi .dong-kn');
  if (kn) {
    kn.querySelector('.thanh i').style.width = `${Math.round((S.kn / S.knMax) * 100)}%`;
    kn.querySelector('small').textContent = `${S.kn}/${S.knMax}`;
  }
  const anh = anhXem(S.trangPhuc, { cat: 'dau' });
  const img = $('#anh-dai-dien');
  img.dataset.k = anh.dataset.k;
  img.src = anh.toDataURL();
  R.goi.khopPixel(img.parentElement);
  R.goi.khiDoi?.();
}

// ---------- màn chào ----------
function veChao() {
  const kNv = document.querySelector('#gui.gon') ? 1 : 2; // khung thấp (điện thoại ngang): ảnh nhân vật x1
  return `<div class="man-chao">
    <div class="logo"><span data-px="logo">Xóm Câu</span></div>
    <div class="logo-phu">câu cá chill, <b>không đổi thưởng</b></div>
    <section class="hop-thoai the-chao">
      <label class="nhan-o" for="ten-vao">Tên của bạn</label>
      <input class="o-nhap" id="ten-vao" maxlength="16" value="${S.ten}" placeholder="vd: thuthu01" autocomplete="off">
      <div class="hai-nv">
        <button class="nv-chon ${S.gioi === 'nam' ? 'bat' : ''}" data-lam="gioi" data-gioi="nam">${canvasNv(R.rig.macDinh.nam, 'toan', '', kNv)}<span>Nam</span></button>
        <button class="nv-chon ${S.gioi === 'nu' ? 'bat' : ''}" data-lam="gioi" data-gioi="nu">${canvasNv(R.rig.macDinh.nu, 'toan', '', kNv)}<span>Nữ</span></button>
      </div>
      <p class="ghi-chu">Cùng một thân, chỉ khác kiểu tóc. Đồ nào cũng mặc được cho cả hai.</p>
      <button class="nut-chinh" data-lam="vao">Vào xóm câu</button>
      <div class="hang-chip">
        <button class="chip" data-lam="toan-man-hinh">Toàn màn hình</button>
        <span class="chip-thong-tin">${R.goi.thongTinChao?.() || 'Ao Làng · 52 người đang câu'}</span>
      </div>
    </section>
  </div>`;
}

// ---------- kết quả câu ----------
function veKetQua({ id, cm, lanDau, kyLuc }) {
  const l = loai(id);
  const gia = giaBan({ id, cm });
  const ruyBang = [lanDau ? '<span>Lần đầu câu được · +1 Sổ cá</span>' : '', kyLuc ? '<span class="do">Kỷ lục mới!</span>' : ''].join('');
  return `<div class="ket-qua">
    <div class="tieu-de-lon"><span data-px="lon">${l.hiem === 'rac' ? 'Ơ, rác xịn!' : BAC.indexOf(l.hiem) >= BAC.indexOf('hiem') ? 'Cá xịn dính rồi!' : 'Dính rồi!'}</span></div>
    ${ruyBang ? `<div class="ruy-bang">${ruyBang}</div>` : ''}
    ${theCa(id, cm)}
    <div class="hang-nut">
      <button class="nut-phu" data-lam="khoe" data-id="${id}" data-cm="${cm || ''}">Khoe</button>
      ${banTaiCho() ? '' : `<button class="nut-phu" data-lam="ban-vua-cau">Bán <small>${so(gia)} xu</small></button>`}
      <button class="nut-chinh" data-dong>Cất vào giỏ</button>
    </div>
  </div>`;
}

// ---------- giỏ cá ----------
function oCa(c, i, chon) {
  const l = loai(c.id);
  return `<button class="o-vat ${i === chon ? 'bat' : ''}" style="${mau(l.hiem)}" data-chon="${i}">
    <span class="cham"></span><span class="anh">${spr(c.id)}</span>
    <span class="chu"><b>${l.ten}</b><small>${c.cm ? `${c.cm} cm` : 'rác'} · ${so(giaBan(c))} xu</small></span>
  </button>`;
}

function chiTietCa(c) {
  if (!c) return `<div class="hop chi-tiet"><p class="meme">Giỏ trống trơn. Ra ao câu vài con đi!</p></div>`;
  const l = loai(c.id);
  const gia = giaBan(c);
  return `<div class="hop chi-tiet">
    ${khungHiem(c.id, l.hiem, kTo(c.id))}
    <h3>${l.ten}</h3>
    <div class="hang-chip">${nhanHiem(l.hiem)}<span class="chip-thong-tin">${c.cm ? `${c.cm} cm` : 'rác'}</span><span class="chip-thong-tin">câu lúc ${c.luc}</span></div>
    <dl class="dong-tt"><dt>Giá bán</dt><dd><b>${so(gia)} xu</b>${c.id === 'ca-chep' ? ' · chợ đang trả gấp đôi' : ''}</dd><dt>Kỷ lục của bạn</dt><dd>${S.kyLuc[c.id] ? `${S.kyLuc[c.id]} cm` : 'chưa có'}</dd></dl>
    <p class="meme">${l.meme}</p>
    <div class="hang-nut">${banTaiCho() ? `<button class="nut-chinh" data-mo="cho">Ra chợ bán · ${so(gia)} xu</button>` : `<button class="nut-chinh" data-lam="ban-mot">Bán · ${so(gia)} xu</button>`}<button class="nut-phu" data-lam="khoe" data-id="${c.id}" data-cm="${c.cm || ''}">Khoe</button></div>
    <button class="nut-phu" data-lam="tha">Thả về ao · +1 vảy cá</button>
  </div>`;
}

function hangMoi(m, nutPhai) {
  const khoa = m.capMo && S.cap < m.capMo;
  return `<div class="dong-hang ${S.moi === m.id ? 'bat' : ''}">
    <span class="khung-nho">${ic(m.icon, 20)}</span>
    <span><b>${m.ten}</b> <span class="nhat">×${S.soMoi[m.id]}</span><small>${m.ghiChu}${khoa ? ` · mở ở Cấp ${m.capMo}` : ''}</small></span>
    <span class="gia">${so(m.gia)} xu</span>
    ${nutPhai(m, khoa)}
  </div>`;
}

function veGio({ tab = 'ca', chon = 0 }) {
  const thuong = S.gio.filter((c) => loai(c.id).hiem === 'thuong');
  const tienThuong = thuong.reduce((s, c) => s + giaBan(c), 0);
  let than;
  if (tab === 'ca') {
    const trong = Math.max(0, 15 - S.gio.length);
    than = `<div class="luoi-o">${S.gio.map((c, i) => oCa(c, i, chon)).join('')}${'<span class="o-trong">còn chỗ</span>'.repeat(trong)}</div>${chiTietCa(S.gio[chon])}`;
  } else if (tab === 'moi') {
    than = `<div class="danh-sach">${MOI.map((m) => hangMoi(m, (x, khoa) => (S.moi === x.id ? '<span class="chip bat">Đang dùng</span>' : `<button class="chip ${khoa || !S.soMoi[x.id] ? 'khoa' : ''}" data-lam="dung-moi" data-moi="${x.id}" ${khoa || !S.soMoi[x.id] ? 'disabled' : ''}>Dùng</button>`))).join('')}</div>
      <div class="hop chi-tiet"><h3>Mồi nào cá nấy</h3><p class="meme">Mồi hết thì vẫn câu được bằng tay không, nhưng chỉ ra rác với cá Thường. Mua thêm mồi ở Chợ cá Bà Năm.</p><button class="nut-chinh" data-mo="cho" data-tham="${thamSoJson({ tab: 'moi' })}">Ra chợ mua mồi</button></div>`;
  } else {
    than = `<div class="danh-sach">${VAT_LIEU.map((v) => `<div class="dong-hang"><span class="khung-nho">${ic(v.icon, 20)}</span><span><b>${v.ten}</b> <span class="nhat">×${S.vatLieu[v.id] || 0}</span><small>${v.ghiChu}</small></span><span></span><span></span></div>`).join('')}</div>
      <div class="hop chi-tiet"><h3>Vật liệu</h3><p class="meme">Dùng để nâng cấp cần ở mục Cần câu. Thả cá về ao là cách nhanh nhất để có vảy cá.</p><button class="nut-phu" data-mo="can-cau">Mở Cần câu</button></div>`;
  }
  return hop({
    lop: 'gio-ca', rong: 960, tieuDe: 'Giỏ cá', icon: 'gio-ca',
    phu: `<b>${S.gio.length}</b>/${S.gioToiDa} con · đầy giỏ là phải bán bớt`,
    tab: tabs([['ca', `Cá và rác <span class="nhat">${S.gio.length}</span>`], ['moi', 'Mồi'], ['vat-lieu', 'Vật liệu']], tab),
    than: `<div style="display:contents">${than}</div>`,
    chan: `<span class="phu">Cá <b>Hiếm</b> trở lên nên giữ lại để khoe. Cá Chép đang được giá!</span>
      <div class="day-phai">${banTaiCho() ? '' : `<button class="nut-phu" data-lam="ban-thuong" ${thuong.length ? '' : 'disabled'}>Bán hết cá Thường · ${so(tienThuong)} xu</button>`}<button class="nut-phu" data-mo="cho">Ra chợ cá</button></div>`,
  });
}

// ---------- cần câu ----------
function veCan({ tab = 'can', chon = null }) {
  const ds = tab === 'can' ? CAN : SKIN;
  const id = chon || (tab === 'can' ? S.can : S.skin || SKIN[0].id);
  const m = ds.find((x) => x.id === id);
  const co = tab === 'can' ? S.canCo.has(id) : S.skinCo.has(id);
  const dang = tab === 'can' ? S.can === id : S.skin === id;
  const khoaCap = m.capMo && S.cap < m.capMo;
  let hanhDong;
  if (dang) hanhDong = '<span class="chip bat">Đang dùng</span>';
  else if (co) hanhDong = `<button class="nut-chinh" data-lam="dung-can" data-id="${id}">Dùng cần này</button>`;
  else if (m.gia) hanhDong = `<button class="nut-chinh" data-lam="mua-can" data-id="${id}" ${khoaCap || S.xu < m.gia ? 'disabled' : ''}>Mua · ${so(m.gia)} xu</button>${khoaCap ? `<small class="nhat">Cấp ${m.capMo} mới mua được</small>` : ''}`;
  else hanhDong = `<span class="chip-thong-tin">${m.nguon}</span>`;
  const trai = `<div class="hop trung-bay">
    <div class="khung-can">${co || m.gia ? spr(id, 3) : bong(id, 3)}</div>
    <h3>${m.ten}${tab === 'can' && dang ? ` +${S.capCan}` : ''} ${nhanHiem(m.hiem)}</h3>
    <div class="hang-chip">${tab === 'can' ? `<span class="chip-thong-tin">Hợp: ${m.hop}</span>` : `<span class="chip-thong-tin">${m.ghiChu}</span>`}${hanhDong}</div>
    ${tab === 'can' ? `<div class="chi-so">${m.chiSo.map(([ten, v, chu]) => `<span>${ten}</span><span class="thanh"><i style="width:${v}%"></i></span><b>${chu}</b>`).join('')}</div>
    <div class="net-an"><span><b>Nết ẩn:</b> ${co ? m.net : '??? (mua về mới biết)'}</span>${m.netKhoa ? `<span class="khoa">${m.netKhoa}</span>` : ''}</div>` : ''}
    ${tab === 'can' && dang ? `<div class="nang-cap"><b>Nâng lên +${S.capCan + 1}</b><small>2.400 xu · 12 vảy cá · tỉ lệ thành 85%, hỏng thì chỉ mất vật liệu</small><button class="nut-chinh" data-lam="nang-cap">Nâng cấp</button></div>` : ''}
  </div>`;
  const o = (x) => {
    const coX = tab === 'can' ? S.canCo.has(x.id) : S.skinCo.has(x.id);
    const dangX = tab === 'can' ? S.can === x.id : S.skin === x.id;
    const chuaMo = !coX && !x.gia;
    return `<button class="o-vat ${x.id === id ? 'bat' : ''} ${chuaMo ? 'chua-mo' : ''}" style="${mau(x.hiem)}" data-chon="${x.id}">
      <span class="cham"></span><span class="anh">${chuaMo ? bong(x.id) : spr(x.id)}</span>
      <span class="chu"><b>${x.ten}</b><small>${dangX ? 'Đang dùng' : coX ? 'Đã có' : x.gia ? `${so(x.gia)} xu` : x.nguon}</small></span>
    </button>`;
  };
  return hop({
    lop: 'can-cau', rong: 980, tieuDe: 'Cần câu', icon: 'can-cau',
    phu: tab === 'can' ? `Đang dùng <b>${CAN.find((c) => c.id === S.can).ten} +${S.capCan}</b>` : 'Skin chỉ đổi dáng cần, không đổi chỉ số',
    tab: tabs([['can', 'Cần câu'], ['skin', 'Skin cần']], tab),
    than: `${trai}<div><div class="nhom-tieu-de">${tab === 'can' ? 'Cần trong túi' : 'Skin'} <small>${tab === 'can' ? `${S.canCo.size}/${CAN.length} cần` : `${S.skinCo.size}/${SKIN.length} skin`}</small></div><div class="luoi-o">${ds.map(o).join('')}</div>
      <div class="hop meo-can"><div class="nhom-tieu-de">Vật liệu nâng cấp <small>trong giỏ</small></div><div class="hang-chip">${VAT_LIEU.slice(0, 2).map((v) => `<span class="chip-thong-tin">${ic(v.icon)}${v.ten} ×${S.vatLieu[v.id] || 0}</span>`).join('')}</div>
      <p class="meme">${tab === 'can' ? 'Mẹo: cần hợp vùng thì cá cắn nhanh hơn. Cần Máy kéo nổi cá Bờ Sông, Cần Nam Châm câu rác ra đồ xịn.' : 'Skin mặc lên cần nào cũng được, đổi lúc nào cũng được, không tốn gì.'}</p></div></div>`,
  });
}

// ---------- sổ cá ----------
function veSoCa({ tab = VUNG.some((v) => v.id === S.map) ? S.map : VUNG[0].id, chon = null }) {
  const ds = LOAI.filter((l) => l.vung === tab);
  const id = chon && ds.some((l) => l.id === chon) ? chon : ds[0].id;
  const l = loai(id);
  const mo = S.daMo.has(id);
  const tongDb = CO_DOT_BIEN.length * DOT_BIEN_TEN.length;
  const coDb = CO_DOT_BIEN.reduce((s, x) => s + (S.dotBien[x]?.length || 0), 0);
  const o = (x) => {
    const moX = S.daMo.has(x.id);
    return `<button class="o-vat ${x.id === id ? 'bat' : ''} ${moX ? '' : 'chua-mo'}" style="${mau(x.hiem)}" data-chon="${x.id}" ${moX ? '' : `data-chu-thich="<b>Chưa mở.</b> ${x.goiY || 'Câu thêm ở khu này nha.'}"`}>
      ${moX ? '<span class="cham"></span>' : ''}${S.moiMo.has(x.id) ? '<span class="cham-do">Mới</span>' : ''}
      <span class="anh">${moX ? spr(x.id) : bong(x.id)}</span>
      <span class="chu"><b>${moX ? x.ten : '???'}</b><small>${moX ? `${HIEM[x.hiem]}${S.kyLuc[x.id] ? ` · ${S.kyLuc[x.id]} cm` : ''}` : 'chưa câu được'}</small></span>
    </button>`;
  };
  const dotBien = CO_DOT_BIEN.includes(id)
    ? DOT_BIEN_TEN.map(([k, ten]) => {
      const co = mo && S.dotBien[id]?.includes(k);
      return `<span class="o-db ${co ? 'co' : ''}" ${co ? '' : `data-chu-thich="Chưa gặp <b>${ten}</b>. Đột biến hiện ngẫu nhiên khi câu."`}><span>${co ? px(`${DOT_BIEN}${id}--${k}.png`, 1) : bong(id)}</span><small>${co ? ten : '???'}</small></span>`;
    }).join('')
    : DOT_BIEN_TEN.map(([k, ten], i) => `<span class="o-db ${mo && i === 0 ? 'co' : ''}"><span>${mo && i === 0 ? spr(id) : bong(id)}</span><small>${mo && i === 0 ? 'Gốc' : '???'}</small></span>`).join('');
  const chiTiet = mo
    ? `<div class="hop chi-tiet">
        ${khungHiem(id, l.hiem, kTo(id))}
        <h3>${l.ten}</h3>
        <div class="hang-chip">${nhanHiem(l.hiem)}${l.cm ? `<span class="chip-thong-tin">${l.cm[0]}-${l.cm[1]} cm</span>` : ''}<span class="chip-thong-tin">${l.noi}</span></div>
        <dl class="dong-tt"><dt>Kỷ lục của bạn</dt><dd><b>${S.kyLuc[id] ? `${S.kyLuc[id]} cm` : 'rác thì không đo'}</b></dd><dt>Đã câu</dt><dd>${S.soCon[id] || 1} lần</dd><dt>Khi câu</dt><dd>${l.hanhVi}</dd></dl>
        <p class="meme">"${l.meme}"</p>
        <div class="nhom-tieu-de">Đột biến <small>${CO_DOT_BIEN.includes(id) ? `${S.dotBien[id]?.length || 0}/7` : '1/7'}</small></div>
        <div class="hang-dot-bien" style="grid-template-columns:repeat(4,1fr)">${dotBien}</div>
        <button class="nut-phu" data-lam="khoe" data-id="${id}" data-cm="${S.kyLuc[id] || ''}">Khoe thẻ cá</button>
      </div>`
    : `<div class="hop chi-tiet">
        ${khungHiem(id, l.hiem, kTo(id), true)}
        <h3>???</h3>
        <div class="hang-chip"><span class="chip-thong-tin">Độ hiếm: ???</span><span class="chip-thong-tin">${VUNG.find((v) => v.id === tab).ten}</span></div>
        <p class="meme">Gợi ý: ${l.goiY || 'câu thêm ở khu này nha.'}</p>
      </div>`;
  const daMoVung = (v) => LOAI.filter((x) => x.vung === v && S.daMo.has(x.id)).length;
  const tongVung = (v) => LOAI.filter((x) => x.vung === v).length;
  return hop({
    lop: 'so-ca', rong: 1120, tieuDe: 'Sổ cá', icon: 'so-ca',
    phu: `<span class="tien-do"><span><b>${S.daMo.size}</b>/${LOAI.length} loài · <b>${coDb}</b>/${tongDb} đột biến</span><span class="thanh xanh"><i style="width:${Math.round((S.daMo.size / LOAI.length) * 100)}%"></i></span></span>`,
    tab: tabs(VUNG.filter((v) => tongVung(v.id)).map((v) => [v.id, `${v.ten} <span class="nhat">${daMoVung(v.id)}/${tongVung(v.id)}</span>`]), tab),
    than: `<div class="luoi-o">${ds.map(o).join('')}</div>${chiTiet}`,
    chan: '<span class="phu">Mỗi chuyến câu, một chuyện mới. Còn nhiều bí mật dưới ao lắm!</span>',
  });
}

// ---------- chợ cá (Bà Năm ở Ao Làng, Ông Ba ở Bến Ông Ba) ----------
const NGUOI_BAN = {
  'ba-nam': {
    tieuDe: 'Chợ cá Bà Năm', xung: 'Bà', tp: { toc: 'toc-duoi-ngua', ao: 'ao-dai-do', quan: 'quan-dui-xanh', dep: 'dep-lao-xanh', non: 'non-la' },
    loi: {
      ban: 'Cá Chép hôm nay Bà mua <b>giá gấp đôi</b> nha con, bán sớm kẻo hết giá!',
      moi: 'Giun mới đào sáng nay, tép thì phải đặt trước. Mua nhiều Bà bớt cho.',
      can: 'Cần tốt thì kéo cá to, mà phải đủ cấp mới cầm nổi nghe con.',
      do: 'Đồ mới về, mặc vô đi câu cho cá nó mê!',
    },
  },
  'ong-ba': {
    tieuDe: 'Ông Ba thu mua', xung: 'Ông', tp: { toc: 'toc-ong-ba', ao: 'ao-ba-ba-nau', quan: 'quan-dai-den', dep: 'dep-lao-xanh', non: 'non-la' },
    loi: {
      ban: 'Câu được gì cứ đưa Ông, Ông trả <b>đúng giá chợ</b>, cá Chép cũng gấp đôi luôn.',
      moi: 'Giun Ông đào sau vườn đó, mập lắm. Câu ở hồ nhà Ông là giun là đủ.',
      can: 'Cần tre là đủ tập rồi. Ra Bờ Sông câu cá to thì sắm Cần Máy.',
      do: 'Ông có gửi bán ít đồ của Bà Năm, con lựa đi.',
    },
  },
};

function veCho({ tab = 'ban', npc = 'ba-nam' }) {
  const ban = NGUOI_BAN[npc] || NGUOI_BAN['ba-nam'];
  const loi = ban.loi[tab];
  const baNam = ban;
  let than;
  if (tab === 'ban') {
    const tong = S.gio.reduce((s, c) => s + giaBan(c), 0);
    than = `<div class="danh-sach hai-cot">${S.gio.map((c, i) => {
      const l = loai(c.id);
      const g = giaBan(c);
      return `<div class="dong-hang" style="${mau(l.hiem)}"><span class="khung-nho">${spr(c.id)}</span>
        <span><b>${l.ten}</b>${c.id === 'ca-chep' ? '<span class="tag-do">x2 giá</span>' : ''}<small>${c.cm ? `${c.cm} cm` : 'rác'} · ${HIEM[l.hiem]}</small></span>
        <span class="gia">${c.id === 'ca-chep' ? `<s>${so(g / 2)}</s>` : ''}${so(g)} xu</span>
        <button class="chip" data-lam="ban-cho" data-i="${i}">Bán</button></div>`;
    }).join('') || `<p class="meme">Giỏ trống, chưa có gì bán cho ${ban.xung}.</p>`}</div>`;
    return khungCho(tab, loi, baNam, than, `<span class="phu">Giỏ có <b>${S.gio.length}</b> món · bán hết được <b>${so(tong)} xu</b></span><div class="day-phai"><button class="nut-chinh" data-lam="ban-het" ${S.gio.length ? '' : 'disabled'}>Bán hết · ${so(tong)} xu</button></div>`);
  }
  if (tab === 'moi') {
    than = `<div class="danh-sach">${MOI.map((m) => hangMoi(m, (x, khoa) => `<span class="hang-chip"><button class="chip" data-lam="mua-moi" data-moi="${x.id}" data-so="10" ${khoa ? 'disabled' : ''}>Mua 10</button><button class="chip" data-lam="mua-moi" data-moi="${x.id}" data-so="50" ${khoa ? 'disabled' : ''}>Mua 50</button></span>`)).join('')}</div>`;
    return khungCho(tab, loi, baNam, than, '<span class="phu">Mua 50 được bớt 10%. Mồi không bao giờ hư.</span>');
  }
  if (tab === 'can') {
    const ds = [...CAN.filter((c) => c.gia), ...SKIN.filter((s) => s.gia)];
    than = `<div class="luoi-o">${ds.map((x) => {
      const co = S.canCo.has(x.id) || S.skinCo.has(x.id);
      const khoa = x.capMo && S.cap < x.capMo;
      return `<div class="o-vat" style="${mau(x.hiem)}"><span class="cham"></span><span class="anh">${spr(x.id)}</span>
        <span class="chu"><b>${x.ten}</b><small>${HIEM[x.hiem]}${khoa ? ` · Cấp ${x.capMo}` : ''}</small>
        ${co ? '<span class="chip bat">Đã có</span>' : `<button class="chip ${khoa ? 'khoa' : ''}" data-lam="mua-can" data-id="${x.id}" ${khoa ? `disabled data-chu-thich="Cần đạt <b>Cấp ${x.capMo}</b>"` : ''}>${so(x.gia)} xu</button>`}</span></div>`;
    }).join('')}</div>`;
    return khungCho(tab, loi, baNam, than, '<span class="phu">Cần Khương Tử Nha không bán, nghe nói rơi từ chúa vùng.</span>');
  }
  const doBan = Object.keys(GIA_DO);
  than = `<div class="luoi-o">${doBan.map((id) => {
    const o = ['ao', 'quan', 'dep', 'non'].find((x) => R.rig.tuDo[x].some((m) => m.id === id));
    const ten = R.rig.tuDo[o].find((m) => m.id === id).ten;
    const co = S.doCo.has(id);
    return `<div class="o-vat"><span class="anh">${canvasNv({ ...S.trangPhuc, [o]: id }, o === 'non' ? 'dau' : o)}</span>
      <span class="chu"><b>${ten}</b><small>${TEN_O[o]}</small>${co ? '<span class="chip bat">Đã có</span>' : `<button class="chip" data-lam="mua-do" data-id="${id}">${so(GIA_DO[id])} xu</button>`}</span></div>`;
  }).join('')}</div>`;
  return khungCho(tab, loi, baNam, than, '<span class="phu">Đồ mua rồi mặc được cho cả nam lẫn nữ, vào <b>Tủ đồ</b> để thay.</span><div class="day-phai"><button class="nut-phu" data-mo="tu-do">Mở tủ đồ</button></div>');
}

function khungCho(tab, loi, ban, than, chan) {
  return hop({
    lop: 'cho', rong: 1000, tieuDe: ban.tieuDe, icon: 'cho',
    phu: `Bạn có <b>${so(S.xu)} xu</b>`,
    tab: tabs([['ban', 'Bán cá'], ['moi', 'Mồi câu'], ['can', 'Cần câu'], ['do', 'Trang phục']], tab),
    than: `<div class="loi-ba">${canvasNv(ban.tp, 'dau')}<p class="bong-noi">${loi}</p></div>${than}`,
    chan,
  });
}

// ---------- bản đồ: 3 map, map đang đứng có bản đồ nhỏ và chấm vị trí ----------
function veBanDo() {
  const the = VUNG.map((v) => {
    const dang = v.id === S.map;
    const daDen = S.mapDaDen.has(v.id);
    const soLoai = LOAI.filter((l) => l.vung === v.id).length;
    const daMo = LOAI.filter((l) => l.vung === v.id && S.daMo.has(l.id)).length;
    let duoi;
    if (dang) duoi = '<span class="chip bat">Bạn đang ở đây</span>';
    else if (daDen && R.goi.diMap) duoi = `<button class="nut-phu" data-lam="di-vung" data-map="${v.id}">Đi nhanh tới</button>`;
    else duoi = `<span class="chip-thong-tin">${daDen ? 'Đã tới' : 'Chưa tới: đi bộ qua cổng'}</span>`;
    const canh = (dang || daDen) && R.goi.banDoNho ? `<canvas class="px ban-do-nho" data-ban-do="${v.id}"></canvas>` : bong(v.dacSan, 2);
    return `<article class="the-vung ${dang ? 'dang-o' : ''}">
      <div class="canh">${canh}${dang || daDen ? '' : '<span class="bi-an chip-thong-tin">Chưa tới</span>'}</div>
      <div class="tt">
        <h3>${v.ten}</h3>
        <div class="hang-chip"><span class="chip-thong-tin">Sổ cá ${daMo}/${soLoai}</span></div>
        <p>${v.mo}</p>
        ${duoi}
      </div>
    </article>`;
  }).join('');
  const dangO = VUNG.find((v) => v.id === S.map);
  return hop({
    lop: 'ban-do', rong: 1000, tieuDe: 'Bản đồ Xóm Câu', icon: 'ban-do',
    phu: `Đang ở <b>${dangO?.ten || S.phong}</b> · Cấp của bạn: <b>${S.cap}</b>`,
    than: the,
    chan: '<span class="phu">Bến Ông Ba nối Ao Làng, Ao Làng nối Bờ Sông qua cổng ở mép map; map đã tới thì đi nhanh được. Trên bản đồ nhỏ: ô vàng to là bạn, ô đỏ là NPC, ô nâu là cổng, chấm vàng là chỗ câu.</span>',
  });
}

// vẽ bản đồ nhỏ vào các canvas data-ban-do (móc banDoNho của trang gọi tự vẽ)
function veBanDoNho(goc) {
  for (const c of goc.querySelectorAll('canvas[data-ban-do]')) R.goi.banDoNho?.(c.dataset.banDo, c);
}

// ---------- loa phường ----------
function veLoa() {
  const ds = TIN.map((t) => `<article class="tin-loa ${t.dang ? 'dang' : ''}">
    <span class="luc">${t.luc}</span><p>${t.html}</p>
    ${t.hieuLuc ? `<span class="hieu-luc">${t.dang ? 'Đang có hiệu lực: ' : ''}${t.hieuLuc}</span>` : ''}
    ${t.khoe ? '<button class="chip" data-lam="khoe-loa">Khoe</button>' : ''}
  </article>`).join('');
  return `<section class="hop-thoai loa-phuong" style="width:740px" role="dialog" aria-label="Loa phường">
    <button class="nut-dong" data-dong aria-label="Đóng">×</button>
    ${ruy('Loa phường', 'loa-phuong')}
    <div class="dau-loa"><span class="ten" data-px="ruy">Tin trong xóm</span><span class="gio">${new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' })} · ${homNay()}<br>${VUNG.find((v) => v.id === S.map)?.ten || 'Ao Làng'}</span></div>
    <div class="danh-sach">${ds}</div>
    <footer class="chan-hop"><span class="phu">Tin mới đọc trên loa là cả xóm nghe. Tin nào vui thì <b>khoe</b> thành thẻ.</span></footer>
  </section>`;
}

// ---------- hồ sơ ----------
const DIEM_HIEM = { rac: 1, thuong: 5, kha: 15, hiem: 50, quy: 150, 'huyen-thoai': 500, 'than-thoai': 1500 };
function thongKe() {
  const tong = Object.values(S.soCon).reduce((s, n) => s + n, 0);
  const diem = Object.entries(S.soCon).reduce((s, [id, n]) => s + n * (DIEM_HIEM[loai(id)?.hiem] || 0), 0);
  let toNhat = null;
  for (const [id, cm] of Object.entries(S.kyLuc)) if (!toNhat || cm > toNhat.cm) toNhat = { id, cm };
  const hang = BANG_VANG.filter(([, d]) => d > diem).length + 1;
  return { tong, diem, toNhat, hang, rac: demRac(), phut: Math.floor((S.giayCau || 0) / 60) };
}
function veHoSo({ tab = 'ho-so' }) {
  const tk = thongKe();
  const toNhat = tk.toNhat ? `${loai(tk.toNhat.id).ten} ${tk.toNhat.cm} cm` : 'chưa có';
  const trai = `<div class="hop" style="padding:10px;display:grid;gap:10px;align-content:start">
    <div class="xem-nv">${canvasNv(S.trangPhuc, 'toan', 'data-mat="vui"')}</div>
    <div class="dong-ten" style="justify-content:space-between"><b data-px="tieu-de">${S.ten}</b><span class="chip-thong-tin">${ic('sao')} Cấp ${S.cap}</span></div>
    <div class="dong-kn"><span class="thanh"><i style="width:${Math.round((S.kn / S.knMax) * 100)}%"></i></span><small class="nhat">${S.kn}/${S.knMax}</small></div>
    <span class="hang-chip"><span class="chip-thong-tin">Danh hiệu: ${S.danhHieu}</span><span class="chip-thong-tin">Hạng tuần #${tk.hang} · ${so(tk.diem)} điểm</span></span>
  </div>`;
  let phai;
  if (tab === 'ho-so') {
    phai = `<div style="display:grid;gap:12px;align-content:start">
      <div class="o-so">
        <div><small>Đã câu</small><b>${so(tk.tong)} <span>con</span></b></div>
        <div><small>Sổ cá</small><b>${S.daMo.size} <span>/ ${LOAI.length} loài</span></b></div>
        <div><small>Con to nhất</small><b>${tk.toNhat ? `${tk.toNhat.cm} cm <span>${loai(tk.toNhat.id).ten}</span>` : '<span>chưa có</span>'}</b></div>
        <div><small>Rác nhặt được</small><b>${so(tk.rac)} <span>món</span></b></div>
        <div><small>Thời gian ngồi câu</small><b>${so(tk.phut)} <span>phút</span></b></div>
        <div><small>Bảng vàng tuần</small><b>#${tk.hang} <span>${so(tk.diem)} điểm</span></b></div>
      </div>
      <div class="nhom-tieu-de">Bạn đồng hành</div>
      <div class="hop ban-dong-hanh"><span class="khung-nho">${spr('meo-muop')}</span><span><b style="font:800 16px/1.1 var(--font-tieu-de)">Mèo Mướp Xin Cá</b><small class="nhat" style="display:block;margin-top:3px;font:600 12px/1.35 var(--font-chu)">Ngồi cạnh bạn lúc câu. Cứ 10 con thì xin 1 con, cho ăn thì nó kêu meo báo cá cắn sớm hơn.</small></span></div>
    </div>`;
  } else if (tab === 'danh-hieu') {
    phai = `<div class="luoi-danh-hieu">${DANH_HIEU.map((d) => {
      const co = d.co();
      return `<button class="danh-hieu ${d.ten === S.danhHieu ? 'bat' : ''} ${co ? '' : 'khoa'}" ${co ? `data-lam="deo" data-ten="${d.ten}"` : `data-chu-thich="Chưa có. ${d.dk}"`}><b>${d.ten}</b><small>${co ? (d.ten === S.danhHieu ? 'Đang đeo · ' : '') + d.dk : `${d.dk} · ${d.tien?.() || '???'}`}</small></button>`;
    }).join('')}</div>`;
  } else {
    const ds = [...BANG_VANG.map(([ten, diem, ca]) => ({ ten, diem, ca })), { ten: `${S.ten} (bạn)`, diem: tk.diem, ca: toNhat, toi: true }].sort((a, b) => b.diem - a.diem);
    phai = `<div class="bang-vang">${ds.map((d, i) => `<div class="dong-hang ${d.toi ? 'bat' : ''}"><span class="hang ${i < 3 ? `h${i + 1}` : ''}">${i + 1}</span><span><b>${d.ten}</b><small>Con to nhất: ${d.ca}</small></span><span class="gia">${so(d.diem)} điểm</span></div>`).join('')}</div>`;
  }
  return hop({
    lop: 'ho-so', rong: 960, tieuDe: 'Hồ sơ', icon: 'ho-so',
    phu: tab === 'bang-vang' ? `${ic('cup')} Bảng vàng Xóm Câu · tuần này` : '',
    tab: tabs([['ho-so', 'Hồ sơ'], ['danh-hieu', 'Danh hiệu'], ['bang-vang', 'Bảng vàng']], tab),
    than: `${trai}${phai}`,
  });
}

// ---------- cài đặt ----------
function hangChon(khoa, ds) {
  return `<div class="hang-chip">${ds.map(([v, ten]) => `<button class="chip ${String(S.caiDat[khoa]) === String(v) ? 'bat' : ''}" data-lam="cai-dat" data-khoa="${khoa}" data-v="${v}">${ten}</button>`).join('')}</div>`;
}
function veCaiDat() {
  const muc = [['tat', 'Tắt'], ['nho', 'Nhỏ'], ['vua', 'Vừa'], ['to', 'To']];
  const bat = [[true, 'Bật'], [false, 'Tắt']];
  const phim = [['Đi', 'WASD / mũi tên'], ['Câu, giật, kéo', 'Space'], ['Giỏ cá', 'B'], ['Cần câu', 'R'], ['Tủ đồ', 'T'], ['Sổ cá', 'F'], ['Chợ cá', 'H'], ['Bản đồ', 'M'], ['Loa phường', 'L'], ['Hồ sơ', 'P'], ['Chat', 'Enter'], ['Đóng, cài đặt', 'Esc']];
  return hop({
    lop: 'cai-dat', rong: 660, tieuDe: 'Cài đặt', icon: 'cai-dat',
    than: `
      <div class="dong-cd"><b>Nhạc nền</b>${hangChon('nhac', muc)}</div>
      <div class="dong-cd"><b>Tiếng động<small>tiếng nước, phao, loa</small></b>${hangChon('tiengDong', muc)}</div>
      <div class="dong-cd"><b>Góc nhìn<small>gần thì thấy rõ hơn, xa thì thấy rộng hơn</small></b>${hangChon('gocNhin', R.goi.gocNhin || [[1, 'Cả ao'], [2, 'Gần'], [3, 'Sát']])}</div>
      <div class="dong-cd"><b>Tên người chơi</b>${hangChon('hienTen', bat)}</div>
      <div class="dong-cd"><b>Lời chat trên đầu</b>${hangChon('hienChat', bat)}</div>
      <div class="dong-cd"><b>Ai được rủ câu chung</b>${hangChon('loiMoi', [['moi-nguoi', 'Mọi người'], ['ban-be', 'Bạn bè'], ['khong', 'Không ai']])}</div>
      <div class="dong-cd" style="align-items:start"><b>Phím tắt</b><div class="hop bang-phim">${phim.map(([a, b]) => `<span>${a} <span class="phim">${b}</span></span>`).join('')}</div></div>`,
    chan: R.goi.choiLai
      ? `<span class="phu">Tên: <b>${S.ten}</b> · tiến trình lưu trên máy này</span><div class="day-phai"><button class="nut-phu" data-lam="choi-lai">Chơi lại từ đầu</button></div>`
      : '',
  });
}

// ---------- khoe ----------
function veKhoe({ tab = 'ca', id = 'ca-tre-trau', cm = 31 }) {
  const trai = tab === 'ca' ? theCa(id, cm) : `<iframe src="${THE_LOA}" title="Thẻ tin loa phường"></iframe>`;
  return hop({
    lop: 'khoe', rong: 760, tieuDe: 'Khoe cho cả xóm', icon: 'khoe',
    tab: tabs([['ca', 'Thẻ cá'], ['loa', 'Tin loa phường']], tab),
    than: `${trai}<div class="ben-phai">
      <p>Thẻ xuất ra ảnh <b>1080 x 1350</b>, đăng Facebook, Zalo, TikTok đều nét. Bạn bè bấm vào là vào chơi luôn trên trình duyệt.</p>
      <button class="nut-chinh" data-lam="tai-anh">Tải ảnh thẻ</button>
      <div class="o-link"><input value="xomcau.vn/the/${tab === 'ca' ? id : 'loa-1742'}" readonly><button class="chip" data-lam="chep-link">Chép link</button></div>
      <button class="nut-phu" data-dong>Để sau</button>
    </div>`,
  });
}

// ---------- xác nhận ----------
function veXacNhan({ tieuDe, noiDung, nut, lam, du = '' }) {
  return `<section class="hop-thoai xac-nhan" role="dialog" aria-label="${tieuDe}">
    ${ruy(tieuDe)}<p>${noiDung}</p>
    <div class="hang-nut"><button class="nut-phu" data-quay-lai>Thôi</button><button class="nut-chinh" data-lam="${lam}" data-du="${du}">${nut}</button></div>
  </section>`;
}

const MAN = { chao: veChao, 'ket-qua': veKetQua, 'gio-ca': veGio, 'can-cau': veCan, 'so-ca': veSoCa, cho: veCho, 'ban-do': veBanDo, 'loa-phuong': veLoa, 'ho-so': veHoSo, 'cai-dat': veCaiDat, khoe: veKhoe, 'xac-nhan': veXacNhan };
export const TEN_MAN = { chao: 'Màn chào', 'gio-ca': 'Giỏ cá', 'can-cau': 'Cần câu', 'tu-do': 'Tủ đồ', 'so-ca': 'Sổ cá', cho: 'Chợ cá', 'ban-do': 'Bản đồ', 'loa-phuong': 'Loa phường', 'ho-so': 'Hồ sơ', 'cai-dat': 'Cài đặt', khoe: 'Khoe', 'xac-nhan': 'Xác nhận', moi: 'Chọn mồi' };

// ---------- bấm trong hộp thoại ----------
let quayLai = null; // hộp thoại xác nhận: bấm "Thôi" thì về màn trước

function xacNhan(t) {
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
    case 'gioi': {
      S.gioi = d.gioi;
      S.trangPhuc = { ...R.rig.macDinh[d.gioi] };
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
    case 'toan-man-hinh':
      return document.documentElement.requestFullscreen?.();
    case 'khoe':
      return mo('khoe', { tab: 'ca', id: d.id, cm: d.cm ? Number(d.cm) : null });
    case 'khoe-loa':
      return mo('khoe', { tab: 'loa' });
    case 'ban-vua-cau': {
      const c = S.gio.shift();
      S.xu += giaBan(c);
      capNhatHud();
      g.chuHud(`+${so(giaBan(c))} xu`);
      return dong();
    }
    case 'ban-mot': {
      const c = S.gio.splice(tham.chon || 0, 1)[0];
      S.xu += giaBan(c);
      capNhatHud();
      g.chuHud(`+${so(giaBan(c))} xu`);
      return mo('gio-ca', { tab: 'ca', chon: Math.min(tham.chon || 0, S.gio.length - 1) });
    }
    case 'tha': {
      S.gio.splice(tham.chon || 0, 1);
      S.vatLieu['vay-ca'] = (S.vatLieu['vay-ca'] || 0) + 1;
      capNhatHud();
      g.chuHud('Thả rồi · +1 vảy cá');
      return mo('gio-ca', { tab: 'ca', chon: Math.min(tham.chon || 0, S.gio.length - 1) });
    }
    case 'ban-thuong': {
      const thuong = S.gio.filter((c) => loai(c.id).hiem === 'thuong');
      const tien = thuong.reduce((s, c) => s + giaBan(c), 0);
      return xacNhan({ tieuDe: `Bán ${thuong.length} con cá Thường?`, noiDung: `Được <b>${so(tien)} xu</b>. Cá Khá trở lên và rác vẫn nằm trong giỏ.`, nut: 'Bán luôn', lam: 'chot-ban-thuong' });
    }
    case 'chot-ban-thuong': {
      const giu = S.gio.filter((c) => loai(c.id).hiem !== 'thuong');
      S.xu += S.gio.filter((c) => loai(c.id).hiem === 'thuong').reduce((s, c) => s + giaBan(c), 0);
      S.gio = giu;
      capNhatHud();
      quayLai = null;
      return mo('gio-ca', { tab: 'ca', chon: 0 });
    }
    case 'ban-cho': {
      const c = S.gio.splice(Number(d.i), 1)[0];
      S.xu += giaBan(c);
      capNhatHud();
      return veLai();
    }
    case 'ban-het': {
      const tien = S.gio.reduce((s, c) => s + giaBan(c), 0);
      const nguoi = tham.npc === 'ong-ba' ? 'Ông Ba' : 'Bà Năm';
      return xacNhan({ tieuDe: `Bán hết ${S.gio.length} món trong giỏ?`, noiDung: `${nguoi} trả <b>${so(tien)} xu</b>. Cá Hiếm bán rồi là hết khoe đó nha.`, nut: 'Bán hết', lam: 'chot-ban-het' });
    }
    case 'chot-ban-het': {
      S.xu += S.gio.reduce((s, c) => s + giaBan(c), 0);
      S.gio = [];
      capNhatHud();
      const q = quayLai;
      quayLai = null;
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
      return veLai();
    }
    case 'dung-can':
      S.can = tham.tab === 'skin' ? S.can : d.id;
      if (tham.tab === 'skin') S.skin = d.id;
      return veLai();
    case 'mua-can': {
      const m = [...CAN, ...SKIN].find((x) => x.id === d.id);
      if (S.xu < m.gia) return g.chuHud('Không đủ xu rồi!');
      S.xu -= m.gia;
      (CAN.includes(m) ? S.canCo : S.skinCo).add(m.id);
      capNhatHud();
      g.chuHud(`Mua ${m.ten}!`);
      return veLai();
    }
    case 'mua-do':
      if (S.xu < GIA_DO[d.id]) return g.chuHud('Không đủ xu rồi!');
      S.xu -= GIA_DO[d.id];
      S.doCo.add(d.id);
      capNhatHud();
      g.chuHud('Đồ mới đã vào tủ!');
      return veLai();
    case 'nang-cap':
      return xacNhan({ tieuDe: `Nâng Cần Tre lên +${S.capCan + 1}?`, noiDung: 'Tốn <b>2.400 xu</b> và <b>12 vảy cá</b>. Tỉ lệ thành 85%, hỏng thì chỉ mất vật liệu, cần không bị gì.', nut: 'Nâng luôn', lam: 'chot-nang-cap' });
    case 'chot-nang-cap':
      if (S.xu < 2400) return g.chuHud('Không đủ xu rồi!');
      if ((S.vatLieu['vay-ca'] || 0) < 12) return g.chuHud('Chưa đủ 12 vảy cá!');
      S.xu -= 2400;
      S.vatLieu['vay-ca'] -= 12;
      S.capCan += 1;
      capNhatHud();
      quayLai = null;
      g.chuHud(`Cần Tre +${S.capCan}!`);
      return mo('can-cau', { tab: 'can' });
    case 'di-vung':
      if (!g.diMap) return g.chuHud('Bản xem trước chưa đi nhanh được');
      dong();
      return g.diMap(d.map);
    case 'deo':
      S.danhHieu = d.ten;
      capNhatHud();
      return veLai();
    case 'cai-dat': {
      const v = d.v === 'true' ? true : d.v === 'false' ? false : /^\d+$/.test(d.v) ? Number(d.v) : d.v;
      S.caiDat[d.khoa] = v;
      g.apCaiDat(S.caiDat);
      return veLai();
    }
    case 'choi-lai':
      return xacNhan({ tieuDe: 'Chơi lại từ đầu?', noiDung: 'Xoá hết xu, giỏ cá, sổ cá, đồ đã mua và chỗ đang đứng trên máy này. <b>Không lấy lại được.</b>', nut: 'Xoá, chơi lại', lam: 'chot-choi-lai' });
    case 'chot-choi-lai':
      quayLai = null;
      return g.choiLai();
    case 'tai-anh':
      return g.chuHud('Sắp có: tải ảnh thẻ 1080x1350');
    case 'chep-link':
      navigator.clipboard?.writeText(el.previousElementSibling.value).catch(() => {});
      return g.chuHud('Đã chép link');
    default:
  }
}

function veLaiChao() {
  const v = $('#ten-vao').value;
  mo('chao');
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
  const boi = R.nv.oBiChe.get(o);
  const tenMon = (id) => Object.values(R.rig.tuDo).flat().find((m) => m.id === id)?.ten;
  let luoi;
  if (o === 'mat') {
    luoi = MAT.map(([id, ten]) => `<button class="o-do ${S.mat === id ? 'bat' : ''}" data-mat="${id}">${canvasNv(tp, 'dau', `data-mat="${id || 'binh-thuong'}"`)}<b>${ten}</b></button>`).join('');
  } else {
    const ds = R.rig.tuDo[o].filter((m) => !KHONG_PHAT_HANH.has(m.id));
    luoi = (o === 'non' ? `<button class="o-do khong ${tp.non ? '' : 'bat'}" data-do="">Không đội</button>` : '')
      + ds.map((m) => {
        const co = S.doCo.has(m.id);
        return `<button class="o-do ${tp[o] === m.id ? 'bat' : ''} ${co ? '' : 'khoa'}" data-do="${m.id}" ${co ? '' : `data-chu-thich="Chưa có. Mua ở <b>Chợ cá</b>: ${so(GIA_DO[m.id] || 0)} xu"`}>
          ${canvasNv({ ...tp, [o]: m.id }, ['toc', 'non'].includes(o) ? 'dau' : o)}<b>${m.ten}</b></button>`;
      }).join('');
  }
  const dangMac = ['ao', 'non'].map((x) => tp[x] && tenMon(tp[x])).filter(Boolean).join(' · ') || 'Đồ ở nhà';
  bangBen.hidden = false;
  bangBen.innerHTML = `
    <div class="dau-bang"><b>${ic('tu-do', 20)}<span data-px="tieu-de">Tủ đồ</span></b><span class="hang-chip"><button class="chip" data-mo="cho" data-tham="${thamSoJson({ tab: 'do' })}">Mua thêm</button><button class="chip vuong dong" data-dong-ben aria-label="Đóng">×</button></span></div>
    <div class="xem-nv">${canvasNv(tp, 'toan', `data-huong="${huong}" data-mat="${S.mat || 'binh-thuong'}"`)}
      <div class="ten-bo">Đang mặc<small>${dangMac}</small></div>
      <div class="xoay">${[['xuong', '↓'], ['trai', '←'], ['phai', '→'], ['len', '↑']].map(([h, k]) => `<button class="chip vuong ${h === huong ? 'bat' : ''}" data-huong="${h}" data-chu-thich="Xoay xem">${k}</button>`).join('')}</div>
    </div>
    <div class="hang-o-do">${Object.entries(TEN_O).map(([k, ten]) => `<button class="chip ${k === o ? 'bat' : ''}" data-o="${k}">${ten}</button>`).join('')}</div>
    <div class="${boi ? 'bi-che' : ''}" ${boi ? `data-chu-thich="Đang bị <b>${tenMon(boi)}</b> che"` : ''}><div class="luoi-do">${luoi}</div></div>
    ${boi ? `<p class="bi-che-note">${TEN_O[o]} đang bị <b>${tenMon(boi)}</b> che, cởi món đó ra là hiện lại.</p>` : ''}`;
  veNhanVat(bangBen);
  R.goi.khopPixel(bangBen);
  pixelHoa(bangBen);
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
  } else if (el.dataset.do !== undefined) {
    if (el.classList.contains('khoa')) return;
    S.trangPhuc = { ...S.trangPhuc, [tuDo.o]: el.dataset.do || null };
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
  bangMoi.innerHTML = `<div class="dau-bang"><b>${ic('moi-giun', 20)}<span data-px="tieu-de">Chọn mồi</span></b></div>
    ${MOI.map((m) => {
      const khoa = (m.capMo && S.cap < m.capMo) || !S.soMoi[m.id];
      return `<button class="dong-moi ${S.moi === m.id ? 'bat' : ''} ${khoa ? 'khoa' : ''}" data-moi="${m.id}" ${khoa ? `data-chu-thich="${m.capMo && S.cap < m.capMo ? `Cấp ${m.capMo} mới dùng được` : 'Hết mồi, mua ở Chợ cá'}"` : ''}>${ic(m.icon, 20)}<b>${m.ten}</b><span class="so">×${S.soMoi[m.id]}</span><small>${m.ghiChu}</small></button>`;
    }).join('')}
    <button class="chip" data-mo="cho" data-tham="${thamSoJson({ tab: 'moi' })}">Mua thêm ở Chợ cá</button>`;
  R.goi.khopPixel(bangMoi);
  pixelHoa(bangMoi);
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
const KN_HIEM = { rac: 4, thuong: 10, kha: 20, hiem: 45, quy: 90, 'huyen-thoai': 200, 'than-thoai': 400 };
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
  // kinh nghiệm theo độ hiếm; đủ thanh thì lên cấp, thanh sau dài hơn
  S.kn += KN_HIEM[l.hiem] || 10;
  let lenCap = false;
  while (S.kn >= S.knMax) {
    S.kn -= S.knMax;
    S.cap += 1;
    S.knMax = Math.round((S.knMax * 1.3) / 10) * 10;
    lenCap = true;
  }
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
  el.innerHTML = `<span class="khung-anh">${spr(id)}</span><b>${l.ten}</b><small>${cm ? `${cm} cm` : 'rác'} · đã vào giỏ</small>${nhanHiem(l.hiem)}`;
  R.goi.khopPixel(el);
  clearTimeout(baoCa.hen);
  baoCa.hen = setTimeout(() => {
    el.hidden = true;
  }, 3200);
}

export const tinLoa = () => TIN;
export { mau as mauHiem };
