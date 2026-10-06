// Kinh tế do máy chủ quyết (tai-lieu/thiet-ke/kinh-te-may-chu.md): khu đã bật (cau_hinh kinh_te_may_chu) thì xu, giỏ cá, sổ cá,
// đồ... nằm ở máy chủ; mỗi việc gọi một hàm Postgres (bat_dau_cau, xong_cau, ban_ca, mua_*...), hàm trả ảnh kinh tế `s` (các khoá
// của S) và máy chép đè. Máy vẫn tính trước việc chắc chắn để hiện ngay; máy chủ từ chối thì ảnh trả về đưa số về đúng.
// Lệnh xếp nối tiếp; ảnh chỉ chép khi không còn lệnh chờ (không nhấp nháy giữa các lệnh nối nhau). Mất mạng: lệnh trả null, báo
// một câu, không xếp hàng (vé câu chỉ máy chủ phát, lệnh tự khai lúc mất mạng không kiểm được).
// Khu chưa bật (bản main ở khu that) hoặc ?mang=0: bat = false, game tự tính như cũ.
import { layMayChu, layPhien, coPhienLuu, nghePhien } from './may-chu.js';

const KHOA_NHO = 'xom-cau:kt'; // { khu: bật lần trước } để lúc mở game mất mạng vẫn biết khu này do máy chủ quyết
// ?mang=0 (chơi thử ngoại tuyến): bản lưu riêng, chép từ bản thật lúc bắt đầu, không bao giờ lên máy chủ hay gộp vào bản thật
export const KHOA_NGOAI_TUYEN = 'xom-cau:choi:ngoai-tuyen';
const TAP = ['doCo', 'daMo', 'moiMo', 'canCo', 'skinCo', 'mapDaDen', 'danhHieuCo'];
const GOP_NONG = ['beCa', 'thuCung', 'xe', 'nha']; // máy chủ giữ một phần, phần còn lại (đang dẫn, bày nội thất...) ở máy
// việc (nhiem-vu.js): máy chủ giữ bước, việc đã nhận; tiến độ đếm ở máy nên module việc tự trộn (gop), chưa đăng ký thì bỏ qua
const RIENG = ['nguoiMoi', 'buoiDau', 'kheNut', 'viecNgay'];
const LOI = {
  'thieu-xu': 'Không đủ xu rồi!',
  'thieu-vay': 'Chưa đủ vảy cá!',
  'ca-khong-co': 'Con cá đó không còn trong giỏ.',
  'gio-day': 'Giỏ đầy rồi! Ra chợ bán bớt nha.',
  cham: 'Từ từ thôi, thao tác nhanh quá.',
  som: 'Con cá này lên nhanh bất thường, máy chủ không nhận.',
  've-da-dung': 'Lượt câu này đã tính rồi.',
  've-het-han': 'Lượt câu quá lâu, máy chủ không nhận.',
  'khong-o-map': 'Đang vào map trên máy chủ, chờ chút rồi câu lại nha.',
  'chua-co-can': 'Chưa có cần câu này.',
  'nuoc-sai': 'Chỗ nước này chưa câu được.',
  'khong-co-ca': 'Chỗ này chưa có cá nào.',
  'npc-khong-ban': 'Người này không bán món đó.',
  'npc-khong-mua': 'Người này không thu mua cá.',
  'chua-du-cap': 'Chưa đủ cấp để mua món này.',
  'da-co': 'Món này có rồi.',
  'toi-da': 'Đã nâng tối đa.',
  'kt-tat': 'Máy chủ chưa bật kinh tế cho khu này.',
  'dang-uong': 'Ly này đang uống, hết tác dụng mới gọi lại được.',
  'chua-co': 'Chưa có bé này.',
  'con-no': 'Bé còn no bụng.',
  'het-hat': 'Hết hạt rồi, ghé Bé Na mua thêm nha!',
  'chua-toi-gio': 'Bé chưa tìm thêm được gì, chờ chút nha.',
  'khong-doi-duoc': 'Chỉ đổi rác thường; đồ quý đem ra chợ bán.',
  'npc-khong-doi': 'Người này không đổi rác.',
  'chua-co-nha': 'Mua nhà trước rồi mới sắm đồ nha.',
  'nha-thap': 'Món này cần nhà cấp cao hơn.',
  'be-day': 'Bể đầy rồi! Nâng bể hoặc đem bớt cá ra giỏ.',
  'ca-khong-tha-be': 'Con này không thả vào bể được.',
  'don-cu': 'Đơn đã qua ngày, mở lại đơn hôm nay nha.',
  'don-sai': 'Đơn này không có món đó.',
  'da-giao': 'Món này giao rồi.',
  'ca-sai': 'Con cá này không đúng loài Bà đặt.',
  'npc-khong-dat': 'Người này không đặt hàng.',
  'khong-co-diem': 'Vòng thi này bạn chưa có cá thi.',
  'chua-chot': 'Vòng thi đang chốt điểm, chờ chút nha.',
  'da-nhan': 'Thưởng vòng thi này nhận rồi.',
  'nhan-roi': 'Phần thưởng này nhận rồi.',
  'chua-xong': 'Máy chủ chưa thấy đủ tiến độ, làm tiếp rồi nhận nha.',
  'sai-buoc': 'Bước việc đã đổi, mở lại bảng Việc nha.',
  'chua-xong-huong-dan': 'Xong hướng dẫn của Ông Ba trước nha.',
  'khong-phai-hom-nay': 'Việc này không phải việc hôm nay.',
  'het-le': 'Lễ đã qua, việc lễ không nhận được nữa.',
  'viec-sai': 'Không có việc này.',
  'moc-sai': 'Không có mốc sổ cá này.',
  'da-xong': 'Đã xong hướng dẫn rồi.',
};
export const chuLoi = (loi) => LOI[loi] || (loi ? `Máy chủ từ chối (${loi}).` : 'Mất mạng, chưa ghi được. Có mạng lại thử nha.');

// D: choi-chung/du-lieu.json; S, G: gui-man.js; khu: 'thu' | 'that'; tat: ?mang=0; thongBao(chu); khiAp(): sau mỗi lần chép ảnh
export function taoKinhTe({ D, S, G, khu, tat = false, thongBao = () => {}, khiAp = () => {} }) {
  let bat = false;
  let sanSang = false; // đã có ảnh của máy chủ trong phiên này
  let sb = null;
  let hang = Promise.resolve();
  let cho = 0; // số lệnh đang chờ
  let anhCuoi = null;
  let khuBat = [];
  let hien = false; // GUI đã nối (choi.js gọi batHien sau G.ket): trước đó chỉ ghi S
  const doDo = []; // ms của 50 lệnh gần nhất: [tên, ms]
  const gopRieng = {}; // khoá RIENG: hàm trộn của module việc
  try {
    bat = !tat && !!JSON.parse(localStorage.getItem(KHOA_NHO) || '{}')[khu];
  } catch { /* localStorage hỏng: coi như chưa bật */ }
  const nho = () => {
    try {
      const m = JSON.parse(localStorage.getItem(KHOA_NHO) || '{}');
      m[khu] = bat;
      localStorage.setItem(KHOA_NHO, JSON.stringify(m));
    } catch { /* không ghi được thì lần sau hỏi lại */ }
  };

  // Chép ảnh kinh tế vào S: tập thành Set; beCa, thuCung, xe, nha trộn nông (phần máy chủ giữ đè lên phần máy giữ).
  function ap(s) {
    if (!s) return;
    anhCuoi = s;
    for (const [k, v] of Object.entries(s)) {
      if (RIENG.includes(k)) {
        gopRieng[k]?.(v);
        continue;
      }
      if (TAP.includes(k)) S[k] = new Set(Array.isArray(v) ? v : []);
      else if (GOP_NONG.includes(k) && v && typeof v === 'object' && S[k] && typeof S[k] === 'object') S[k] = { ...S[k], ...v };
      else if (k === 'nha' && !v) S.nha = null;
      else S[k] = v;
    }
    sanSang = true;
    if (!hien) return;
    G.capNhatHud();
    khiAp(s);
  }

  async function goi(ten, thamSo) {
    sb ||= await layMayChu(D);
    const t0 = performance.now();
    const { data, error } = await sb.rpc(ten, thamSo);
    doDo.push([ten, Math.round(performance.now() - t0)]);
    if (doDo.length > 50) doDo.shift();
    if (error) {
      const loi = /kt-tat|cham|ve-sai|ca-khong-co/.exec(error.message || '')?.[0] || null;
      if (loi === 'kt-tat') {
        bat = false;
        nho();
      }
      return { ok: false, loi, mang: !loi };
    }
    return data;
  }

  // Lệnh kinh tế (tên hàm Postgres, tham số p_*). Trả kết quả của hàm, hoặc { ok: false, loi } (loi null: mất mạng). baoLoi:
  // báo chữ lỗi trên màn (mặc định có).
  function lenh(ten, thamSo, { baoLoi = true } = {}) {
    cho += 1;
    const p = hang.then(() => goi(ten, thamSo)).catch(() => ({ ok: false, loi: null, mang: true })).then((kq) => {
      cho -= 1;
      if (kq?.s && cho === 0) ap(kq.s);
      if (kq && kq.ok === false && baoLoi) thongBao(chuLoi(kq.loi));
      if (kq?.mang) sanSang = false;
      return kq;
    });
    hang = p;
    return p;
  }

  // Lúc mở game (có phiên) và mỗi lần mạng trở lại: hỏi máy chủ khu này đã bật chưa, lấy ảnh kinh tế.
  async function vao() {
    if (tat || !coPhienLuu()) return bat;
    try {
      if (!await layPhien(D)) return bat;
      const kq = await goi('kt_vao', { p_khu: khu });
      if (kq?.mang) return bat;
      bat = !!kq?.bat;
      khuBat = kq?.khuBat || [];
      nho();
      if (bat && kq.s && cho === 0) ap(kq.s);
      if (bat && kq.nhap) thongBao('Đã chuyển tiến trình cũ lên máy chủ. Từ giờ xu, cá, đồ do máy chủ giữ.');
    } catch (e) {
      console.info('[xomCau kinh tế] chưa hỏi được máy chủ:', e?.message || e);
    }
    return bat;
  }
  if (!tat) {
    window.addEventListener('online', () => { if (bat) vao(); });
    setInterval(() => { if (bat && !sanSang && navigator.onLine !== false) vao(); }, 15000);
    // người mới: phiên khách tạo lúc vào map chung (mang.js), lúc đó mới hỏi được máy chủ
    nghePhien((s) => { if (s && !sanSang) vao(); });
  }

  return {
    get bat() { return bat; },
    get sanSang() { return sanSang; },
    khu,
    vao,
    lenh,
    // đọc không xếp hàng, không chép ảnh (bảng thi câu); null khi lỗi
    doc: (ten, thamSo) => goi(ten, thamSo).catch(() => null),
    // chờ các lệnh đang xếp xong (loa toàn xóm gửi sau khi xong_cau đã ghi con cá)
    xongHang: () => hang.then(() => {}),
    // chép lại ảnh cuối (sau khi bản lưu gộp từ máy khác nạp đè S)
    apLai: () => anhCuoi && ap(anhCuoi),
    // khoá RIENG: f(giá trị của máy chủ) trộn vào S; đăng ký xong gọi apLai
    gop: (k, f) => { gopRieng[k] = f; },
    batHien: () => { hien = true; },
    // khoá kinh tế (ảnh cuối của máy chủ) bỏ khỏi ban_luu: chỉ khi cả khu that đã bật (ban_luu dùng chung mọi khu; bỏ sớm thì
    // bản main ở khu that thấy mất xu, cá của tài khoản vừa thử khu thu). Khoá trộn (GOP_NONG) giữ lại: trong đó có phần chỉ máy giữ.
    boKhoa: () => (bat && khuBat.includes('that') && anhCuoi ? Object.keys(anhCuoi).filter((k) => !GOP_NONG.includes(k) && !RIENG.includes(k)) : []),
    // kiểm tra tự động: thời gian các lệnh gần nhất
    thongKe: () => {
      const ms = doDo.map(([, m]) => m).sort((a, b) => a - b);
      return { so: ms.length, tb: ms.length ? Math.round(ms.reduce((a, b) => a + b, 0) / ms.length) : 0, p95: ms[Math.floor(ms.length * 0.95)] ?? 0, cuoi: doDo.slice(-10) };
    },
  };
}
