// GAME XÓM CÂU (bản MVP): ghép cảnh 3 map (canh.js), vòng câu (cau-ca.js) và bộ GUI pixel (gui-man.js)
// thành một trang chơi duy nhất (index.html). Lưu tiến trình vào localStorage; ?dev=1 hiện công cụ gỡ lỗi.
// Dữ liệu NPC, vật phẩm, sinh vật đọc từ JSON qua du-lieu.js. API kiểm tra tự động: window.xomCau.
import * as G from './gui-man.js';
import { HIEM } from './bac-hiem.js';
import { DUONG, ICON_MIN, TEN_MAP, srcIcon, taiDuLieu } from './du-lieu.js';
import { taoCanh } from './canh.js';
import { taoCauCa } from './cau-ca.js';
import { chiSoCan, chonLoai, loaiTaiCho, locLoaiGio } from './luat-cau.js';
import { taoGuiCau } from './gui-cau.js';
import { huongTheo8, laLen, taoNgauNhien } from './hinh-hoc.js';
import { KHUNG_O, PX_O } from './hinh-hoc-o.js';
import { O_DO } from './rig-nhan-vat.js';
import { khoiDongKhungChay } from './ung-dung/khung-chay.js';
import { kieuCanTu } from './can-cau.js';
import { datCoGui, heSoGui, laDienThoai } from './gui-co.js';
import { taoHudDt } from './hud-dt.js';
import { taoCanDi } from './can-di.js';
import { amThanh } from './am-thanh.js';
import * as NV from './nhiem-vu.js';
import * as DH from './danh-hieu.js';
import { docLinkMoi, taoChoiChung, taoLinkMoi } from './choi-chung.js';
import { taoSuKien } from './su-kien.js';
import { taoCaTo } from './ca-to.js';
import { taoBeCa } from './be-ca.js';
import { taoCauCung } from './cau-cung.js';
import { taoNoiNhanh } from './noi-nhanh.js';
import { taoConNuoc } from './con-nuoc.js';
import { locLoaiTroi, taoTroiDoi } from './troi-doi.js';
import { taoGoiBong } from './goi-bong.js';
import { taoAnMung } from './an-mung.js';
import { taoMoDau } from './mo-dau.js';
import { taoLoaXom } from './loa-xom.js';
import { taoQuanNuoc } from './quan-nuoc.js';
import { taoDonHang } from './don-hang.js';
import { taoBanBe } from './ban-be.js';
import { taoLuuMay } from './luu-may.js';
import { taoTaiKhoan } from './tai-khoan.js';
import { boNenChao, meoGui, xongManTai } from './man-tai.js';
import { taoViecNpc } from './viec-npc.js';
import { taoLeHoi } from './le-hoi.js';
import { taoThuCung } from './thu-cung.js';
import { taoThuCungCanh } from './thu-cung-canh.js';
import { taoThuCungGui } from './thu-cung-gui.js';
import { taoXe } from './xe.js';
import { taoXeGui } from './xe-gui.js';
import { taoNpcDong } from './npc-dong.js';
import { taoLocChat } from './loc-chat.js';
import { taoNha } from './nha.js';
import { taoNhaGui } from './nha-gui.js';
import { amTv, taoTv } from './tv.js';
import { baoLoi, batVanHanh, daVaoGame, xongTai } from './van-hanh.js';
import { taoQuaTang } from './qua-tang.js';
import { AMBIENT_NAMES_EN, DEMO, DEMO_POOLS, IS_EN, LOADING_TIPS_EN, MEM, setLang, tThu, tr } from './i18n.js';
import { Rectangle } from './vendor/pixi-8.21.0.min.js';

const { npc: NPC, nguoiCau: NGUOI_CAU, vatPham: VP } = await taiDuLieu();

const query = new URLSearchParams(location.search);
const DEV = query.get('dev') === '1';
// ?nguoi=N: số người câu giả trên map lưới ô (Bến Cây Gạo, Phố Cầu Son, Đồi Thông Thác Bạc) để thử độ thoáng; không có thì vài người
// đứng câu như bản cũ
const NGUOI = Math.max(0, Math.min(80, Math.floor(Number(query.get('nguoi')) || 0)));
// ?npcThu=<id,id>: gọi NPC trong npc/du-lieu.json tới đứng gần chỗ xuất hiện của map đang chạy, để thử việc của NPC ở map khác
// hay NPC chưa đặt vào map nào (vd bác Lâm đổi rác, cô Hoa bán mồi dâu, chị Thảo chụp ảnh check-in của Đồi Thông Thác Bạc)
const NPC_THU = (query.get('npcThu') || '').split(',').filter((id) => NPC[id]);
// ?caMap=<map>[:<loại nước>]: câu ở map nào cũng ra cá của map đó (và loại nước đó), để thử mồi, cá của map khác hay map chưa vào
// game (vd ?caMap=doi-thong-thac-bac:vuc-thac cho mồi dâu với cá hồi vân, cá tầm)
// Bản Hướng A (2D vẽ mềm): mặc định bật MEM = true và DEMO = true (EN, vào thẳng Bãi Biển); dùng ?mem=0 để chạy lại bản pixel cũ.
const MAP_QUERY = query.get('map') || '';
const MAP_YEU_CAU = MAP_QUERY || (MEM ? 'bai-bien' : '');
const CA_EP = /^([a-z0-9-]+)(?::([a-z0-9-]+))?$/.exec(query.get('caMap') || (!DEMO && MEM && DUONG.mapThuMem[MAP_YEU_CAU]?.ca) || '');
// ?nha=1: vào thẳng nhà riêng của mình (có nhà rồi) thay vì map đã lưu
const VAO_NHA = query.get('nha') === '1';
// ?than=meowa: chỉ để thử, người chơi dùng bộ thân Meowa (nhan-vat/anh/pixel/meowa/: đứng 5 hướng, đi trái, xuống-trái), người khác
// giữ bộ chuẩn; không đổi bản lưu
const THAN_THU = query.get('than') === 'meowa' ? 'meowa' : null;
if (MEM) document.body.classList.add('mem-ui');
if (DEMO) document.body.classList.add('demo-ui');
// map nhà riêng theo cấp (vat-pham/du-lieu.json `nha`): cảnh nạp được nhưng không ở Bản đồ, link mời (du-lieu.js mapNha)
const MAP_NHA = Object.fromEntries((VP.nha || []).map((n) => [n.map, DUONG.mapNha(n.map)]));
const KHOA_LUU = DEMO ? 'xom-cau:demo:v1' : MEM ? 'xom-cau:choi:mem' : 'xom-cau:choi:v1';
const ICON = DUONG.icon;
const $ = (s) => document.querySelector(s);
const chon1 = (ds) => ds[Math.floor(Math.random() * ds.length)];

// ---------- ghi lỗi (để kiểm tra: xomCau.logLoi) ----------
const logLoi = [];
const ghiLoi = (m, stack) => {
  logLoi.push(String(m));
  baoLoi(m, stack); // báo lỗi tự động (van-hanh.js), chỉ gửi khi có mạng
  console.error('[xomCau]', m);
};
window.addEventListener('error', (e) => {
  if (e.target && e.target !== window && e.target.tagName) ghiLoi(`tải lỗi: ${e.target.src || e.target.href}`);
  else ghiLoi(`${e.message} (${e.filename}:${e.lineno})`, e.error?.stack);
}, true);
window.addEventListener('unhandledrejection', (e) => ghiLoi(`promise: ${e.reason?.message || e.reason}`, e.reason?.stack));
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
// Góc nhìn cố định Xa (người dùng chốt: một góc duy nhất, thoáng). Map lưới ô: s nguyên xa nhất không lộ ngoài map
// (canh.js tinhS, map/README.md mục 1); nhà riêng thấy trọn phòng. Bản lưu cũ có gocNhin khác 0 tự về 0.
const GOC_NHIN = [[0, 'Xa']];
const GOC_MAC_DINH = 0;

// ---------- trạng thái lưu ----------
const S = G.S;
let luu = null;
try {
  luu = JSON.parse(localStorage.getItem(KHOA_LUU) || 'null');
} catch {
  luu = null;
}
G.datNguoiMoi(GOC_MAC_DINH);
// thú cưng (thu-cung.js, thu-cung-canh.js, thu-cung-gui.js): dựng sau khi nối GUI; khai sớm vì ticker của cảnh chạy trước đó
let thuCung = null;
let thuCungCanh = null;
// xe (xe.js, xe-gui.js): dựng cùng thú cưng; khai sớm vì vòng câu gọi truocCau
let xe = null;
// nhà riêng (nha.js, nha-gui.js, tv.js): dựng sau xe (vào nhà thì xuống xe); cảnh gọi móc giaiDich, khiBam trước đó
let nha = null;
let nhaGui = null;
let tv = null;
// lưu đám mây (luu-may.js): có phiên đăng nhập thì đọc bản trên máy chủ trước khi nạp; ở chế độ DEMO hoặc ?mang=0 chỉ lưu máy
const luuMay = (DEMO || query.get('mang') === '0') ? null : await taoLuuMay({ G, S, khoaLuu: KHOA_LUU }).catch((e) => {
  console.info('[xomCau lưu mây] tắt:', e?.message || e);
  return null;
});
if (luuMay) batVanHanh({ D: luuMay.duLieu, S, G, layMap: () => canh.T.M?.id || S.map });
if (luuMay) luu = await luuMay.lucDau(luu);
if (luu) G.napS(luu);
if (DEMO && luu) {
  if (S.ten === 'Sunny Angler' || S.ten === 'Tay Câu Bờ Biển') S.ten = tr('Sunny Angler', 'Tay Câu Bờ Biển');
  if (S.danhHieu === 'Novice Fisher' || S.danhHieu === 'Tay Câu Mới') S.danhHieu = tr('Novice Fisher', 'Tay Câu Mới');
}
if (MEM && !luu) {
  const macDinh = { toc: 'toc-ngan', ao: 'ao-luffy', quan: 'quan-luffy', dep: 'dep-rom-vang', non: 'mu-rom-luffy', mat: 'nam' };
  // Mở sẵn bộ trang phục mềm tiêu biểu, toàn bộ thú cưng mềm và xe mềm để thử ngay
  const doThu = [
    'toc-ngan', 'toc-duoi-ngua', 'toc-mai-bang', 'toc-xoan',
    'ao-luffy', 'ao-gile-cau', 'ao-ba-lo-trang', 'ao-ba-lo-xanh', 'ao-thun-ca', 'vay-hoa', 'vay-yem-hong', 'ao-khoac-gio', 'ao-khoac-da-ngoai',
    'quan-luffy', 'quan-dui-xanh', 'quan-short-kaki', 'quan-jean',
    'dep-rom-vang', 'dep-lao-xanh', 'dep-lao-hong', 'giay-the-thao',
    'mu-rom-luffy', 'mu-rom', 'mu-tai-beo', 'mu-luoi-trai-xanh', 'mu-luoi-trai-reu', 'mu-len',
  ];
  for (const id of doThu) S.doCo.add(id);
  S.thuCung.co = DEMO ? ['meo-muop', 'cho-vang', 'vit-con', 'ga-con'] : ['meo-muop', 'cho-vang'];
  S.thuCung.dang = 'meo-muop';
  S.thuCung.doAn = 20;
  S.xe.co = DEMO ? ['xe-dap', 'xe-cub', 'xe-may', 'xe-sh', 'vf3', 'sieu-xe'] : ['xe-dap', 'xe-may'];
  S.xe.dang = 'xe-may';
  S.vatLieu['vay-ca'] = 10;
  S.mapDaDen = new Set(['bai-bien', 'lang-coi-xay']);
  Object.assign(S, {
    ten: tr('Sunny Angler', 'Tay Câu Bờ Biển'),
    danhHieu: tr('Novice Fisher', 'Tay Câu Mới'),
    map: 'bai-bien',
    viTri: null,
    moDau: 'bo-qua',
    trangPhuc: macDinh,
    xu: 50000,
  });
}
// ?bo=nu hoặc ?bo=khoac: vào nhanh các phom nhân vật mềm tiêu biểu
if (MEM && query.get('bo') === 'nu') {
  Object.assign(S, { ten: tr('Beach Angler', 'Cô Gái Bãi Biển'), trangPhuc: { toc: 'toc-duoi-ngua', ao: 'vay-hoa', quan: 'quan-dui-xanh', dep: 'dep-lao-hong', non: null, mat: 'nu' } });
} else if (MEM && query.get('bo') === 'khoac') {
  Object.assign(S, { ten: tr('Breeze Angler', 'Thợ Câu Gió'), trangPhuc: { toc: 'toc-mai-bang', ao: 'ao-khoac-gio', quan: 'quan-short-kaki', dep: 'giay-the-thao', non: 'mu-luoi-trai-xanh', mat: 'nam' } });
}
if (MEM && !luu) {
  S.canCo.add(S.can);
  for (const k of Object.keys(S.soMoi)) S.soMoi[k] = 99;
  luu = {}; // như bản lưu cũ đã qua chuỗi người mới: vào thẳng map
}
// Map mềm mặc định là Bãi Biển (giữ map đã lưu khi người chơi đổi ngôn ngữ, hoặc tôn trọng ?map=...)
const MAP_THU = MEM ? (DUONG.mapThuMem[MAP_YEU_CAU] ? MAP_YEU_CAU : 'bai-bien') : null;
const MAP_MEM = MAP_QUERY && (DUONG.mapThuMem[MAP_QUERY] || DUONG.maps[MAP_QUERY])
  ? MAP_QUERY
  : (S.map && (DUONG.mapThuMem[S.map] || (!DEMO && DUONG.maps[S.map])) ? S.map : 'bai-bien');
if (MEM && S.map !== MAP_MEM) Object.assign(S, { map: MAP_MEM, viTri: null });
// ?xu=N chỉ khi chạy máy làm game (localhost): đặt xu để thử mua đồ, xe, nhà
if (/^(127\.0\.0\.1|localhost)$/.test(location.hostname) && query.has('xu')) S.xu = Math.max(0, Math.floor(Number(query.get('xu')) || 0));
// map của bản lưu không còn trong game (Ao Làng, Bờ Sông tạm gác): về spawn Bến Cây Gạo, xu, cá, đồ giữ nguyên; 'nha' là nhà riêng
if (!DUONG.maps[S.map] && S.map !== 'nha' && S.map !== MAP_THU) Object.assign(S, { map: 'ben-ong-ba', viTri: null });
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
// nút không chữ của điện thoại thu thêm zoom --z-nut (gui-co.js; cùng danh sách với choi.css mục ĐIỆN THOẠI)
const NUT_Z = '.nut-chat, .nut-bieu-cam, .nut-tui, .nut-tron-phu, .nut-cau';
function datIcon(el, dpr) {
  const ten = el.dataset.icon;
  // icon mịn (ICON_MIN của du-lieu.js): một ảnh 160 px thu mịn về đúng cỡ data-co, không chọn cỡ ảnh, không pixelated
  const min = ICON_MIN.has(ten);
  el.classList.toggle('min', min);
  if (min) {
    if (el.dataset.dang !== ten) {
      el.dataset.dang = ten;
      el.src = srcIcon(ten);
    }
    el.style.width = el.style.height = `${Number(el.dataset.co || 24)}px`;
    return;
  }
  const z = k * (el.closest(NUT_Z) ? Number(gui.style.getPropertyValue('--z-nut')) || 1 : 1); // zoom thật của icon
  const muc = Number(el.dataset.co || 24) * z * dpr; // cạnh mong muốn, px thiết bị
  let tot = null;
  for (const co of CO_ICON) {
    for (let m = 1; m <= 8; m++) {
      const lech = Math.abs(co * m - muc) / muc;
      // lệch gần bằng nhau (trong 2%) thì chọn ảnh nhiều pixel hơn cho nét
      if (!tot || lech < tot.lech - 0.02 || (lech <= tot.lech + 0.02 && co > tot.co)) tot = { co, m, lech };
    }
  }
  if (el.dataset.dang !== `${ten}-${tot.co}`) {
    el.dataset.dang = `${ten}-${tot.co}`;
    el.src = srcIcon(ten, tot.co);
  }
  const s = `${(tot.co * tot.m) / (z * dpr)}px`;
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
      // data-k-gon: hệ số riêng khi khung thấp (gui-co.js lớp gon), như logo màn chào
      const dk = Number((gui.classList.contains('gon') && el.dataset.kGon) || el.dataset.k);
      const n = Math.max(1, Math.round(dk * k * dpr));
      const s = n / (k * dpr);
      const w = el.naturalWidth ?? el.width;
      const h = el.naturalHeight ?? el.height;
      el.style.width = `${w * s}px`;
      el.style.height = `${h * s}px`;
      // logo canh giữa có thể lệch nửa px thiết bị: dời cho góc trùng lưới px thiết bị, đo sau hiệu ứng hiện của hộp chứa
      if (el.classList.contains('logo-anh')) {
        const an = document.getAnimations().filter((a) => a.effect?.target?.contains?.(el));
        Promise.all(an.map((a) => a.finished.catch(() => {}))).then(() => {
          el.style.translate = '';
          const b = el.getBoundingClientRect();
          const lech = (v) => (Math.round(v * dpr) - v * dpr) / (k * dpr);
          el.style.translate = `${lech(b.left)}px ${lech(b.top)}px`;
        });
      }
    };
    if (el.tagName === 'CANVAS' || (el.complete && el.naturalWidth)) dat();
    else el.addEventListener('load', dat, { once: true });
  }
}
khopPixel(gui);
taoHudDt({ khopPixel, laDienThoai }); // HUD điện thoại gọn: nút gom giao tiếp, 3 nút vuông, bảng Thông tin
function apNgonNguHud() {
  const tip = (sel, en, vi) => {
    const el = $(sel);
    if (el) el.dataset.chuThich = tr(en, vi);
  };
  const aria = (sel, en, vi) => {
    const el = $(sel);
    if (el) el.setAttribute('aria-label', tr(en, vi));
  };
  const labelMenu = (mo, en, vi, tipEn, tipVi) => {
    const btn = $(`.luoi-menu [data-mo="${mo}"]`);
    if (!btn) return;
    const t = btn.querySelector('.ten');
    if (t) t.textContent = tr(en, vi);
    btn.dataset.chuThich = tr(tipEn, tipVi);
  };
  tip('.the-nguoi-choi', 'Angler Profile (P)', 'Hồ sơ, danh hiệu, bảng vàng (P)');
  tip('.nhan-cap', 'Level', 'Cấp độ');
  tip('#chip-map', 'World Map — fast travel (M)', 'Bản đồ, đi nhanh tới map đã tới (M)');
  tip('.tui-tien > .tien:first-child', 'Coins', 'Xu');
  tip('.tui-tien [data-mo="moi"]', 'Active bait — click to switch', 'Mồi đang dùng, bấm để đổi');
  aria('#nut-tui', 'Menu', 'Túi');
  aria('#hang-nut-dt [data-mo="ban-do"]', 'World Map', 'Bản đồ');
  labelMenu('gio-ca', 'Basket', 'Giỏ cá', 'Catch Basket (B)', 'Giỏ cá (B)');
  labelMenu('can-cau', 'Rods', 'Cần câu', 'Rods & Skins (R)', 'Cần câu và skin (R)');
  labelMenu('tu-do', 'Wardrobe', 'Tủ đồ', 'Wardrobe, Pets & Rides (T)', 'Tủ đồ (T)');
  labelMenu('so-ca', 'Fish Dex', 'Sổ cá', 'Fish Dex (F)', 'Sổ cá (F)');
  labelMenu('cho', 'Market', 'Chợ cá', 'Fish Market (H)', 'Chợ cá: ra người thu mua cá trong map (H)');
  labelMenu('ban-do', 'Map', 'Bản đồ', 'World Map (M)', 'Bản đồ xóm (M)');
  labelMenu('nhiem-vu', 'Quests', 'Việc', 'Quests (N)', 'Việc trong xóm (N)');
  labelMenu('cai-dat', 'Settings', 'Cài đặt', 'Settings & Controls (Esc)', 'Cài đặt, góc nhìn (Esc)');
  aria('#nut-bieu-cam', 'Emotes', 'Biểu cảm');
  tip('#nut-bieu-cam', 'Emotes (keys 1–6)', 'Biểu cảm (phím 1 tới 6)');
  tip('#nut-moi', 'Select bait', 'Chọn mồi câu');
  aria('#nut-xe', 'Mount / dismount vehicle', 'Lên, xuống xe');
  const chatIn = $('#chat-vao');
  if (chatIn) chatIn.placeholder = tr('Say something...', 'Nói gì đó với cả xóm...');
  const chatBtn = $('#o-chat button[type="submit"]');
  if (chatBtn) chatBtn.textContent = tr('Send', 'Gửi');
  const nutLang = $('#chip-lang');
  if (nutLang) {
    nutLang.textContent = IS_EN ? 'EN ▸ VI' : 'VI ▸ EN';
    nutLang.dataset.chuThich = IS_EN ? 'Switch to Tiếng Việt' : 'Chuyển sang English';
    nutLang.addEventListener('click', () => setLang(IS_EN ? 'vi' : 'en'));
  }
  const nutLangDt = $('#chip-lang-dt');
  if (nutLangDt) {
    nutLangDt.textContent = IS_EN ? 'EN' : 'VI';
    nutLangDt.setAttribute('aria-label', IS_EN ? 'Switch to Tiếng Việt' : 'Chuyển sang English');
    nutLangDt.addEventListener('click', () => setLang(IS_EN ? 'vi' : 'en'));
  }
}
apNgonNguHud();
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
// Không tham số: người câu đặt sẵn của map (npc/nguoi-cau.json: tên kiểu tài khoản thật, danh hiệu, nhãn như người chơi thật) đứng
// câu; map không có danh sách thì NGUOI_MAC_DINH người tên dân xóm. ?nguoi=N: N người tên dân xóm, khoảng một nửa đứng câu rải dọc
// bờ, cách nhau khoảng 46 ô (tối thiểu hạ dần nếu bờ không đủ chỗ), số còn lại đi lại giữa các điểm đến (sân, lối, quán). Mỗi người
// một rig, tóc, bộ đồ và tên riêng.
const NGUOI_MAC_DINH = 4;
const KHOANG_CACH_CAU = 46;
// Bộ đồ người câu giả: mọi món của rig đã phát hành (vat-pham/du-lieu.json `do`: món `phatHanh: false` là đồ riêng của
// NPC, người giả không mặc), trừ món riêng của người câu đặt sẵn (bộ Luffy, người nhện ở bến đá; món mặc định vẫn bốc);
// nón có thể không đội; mặt: một nửa theo tóc (null), còn lại bốc đều các gương mặt.
const doDatSan = () => new Set(Object.values(NGUOI_CAU.map || {}).flat().flatMap((d) => Object.entries(d.tp || {}))
  .filter(([o, id]) => o !== 'mat' && !Object.values(rig.macDinh).some((m) => m[o] === id)).map(([, id]) => id));
const doNguoi = () => {
  if (canh.rigMem) {
    const doM = canh.rigMem.huong.xuong.do;
    return {
      toc: ['toc-ngan', 'toc-duoi-ngua', 'toc-mai-bang', 'toc-xoan'].filter((id) => doM.toc[id]),
      ao: ['ao-luffy', 'ao-gile-cau', 'ao-ba-lo-trang', 'ao-ba-lo-xanh', 'ao-thun-ca', 'vay-hoa', 'vay-yem-hong', 'ao-khoac-gio', 'ao-khoac-da-ngoai'].filter((id) => doM.ao[id]),
      quan: ['quan-luffy', 'quan-short-kaki', 'quan-jean', 'quan-dui-do'].filter((id) => doM.quan[id]),
      dep: ['dep-rom-vang', 'dep-lao-xanh', 'dep-lao-hong', 'giay-the-thao'].filter((id) => doM.dep[id]),
      non: [null, null, 'mu-rom-luffy', 'mu-rom', 'mu-tai-beo', 'mu-luoi-trai-xanh', 'mu-len'].filter((id) => !id || doM.non[id]),
      mat: [null],
    };
  }
  const rieng = doDatSan();
  return {
    ...Object.fromEntries(O_DO.map((o) => [o, [...(o === 'non' ? [null] : []), ...rig.tuDo[o].map((m) => m.id).filter((id) => VP.do[id]?.phatHanh !== false && !rieng.has(id))]])),
    mat: [...rig.guongMat.map(() => null), ...rig.guongMat.map((m) => m.id)],
  };
};
// Tên người câu giả kiểu dân xóm (xưng hô + tên gọi ở nhà), không hậu tố vùng miền, không danh hiệu, nhãn mờ như nhãn NPC
// (lớp `gia`): người chơi thật có tên tự đặt kèm danh hiệu nên không lẫn với người câu giả (tai-lieu/danh-gia/choi-thu-02.md).
const XUNG_NGUOI = ['Cô', 'Chú', 'Bác', 'Dì', 'Thím', 'Anh', 'Chị', 'Bé', 'Cậu', 'Mợ'];
const TEN_RIENG = ['Tư', 'Năm', 'Sáu', 'Bảy', 'Tám', 'Út', 'Hai', 'Mười', 'Lan', 'Hồng', 'Tèo', 'Mít', 'Na', 'Bống', 'Lúa', 'Sen', 'Đậu', 'Tí', 'Mận', 'Hên'];
// các vật là nơi người đi lại hay tới (đứng trước vật): quán, giếng, nhà, ghế, bảng, giàn lưới, chuồng (Bến Cây Gạo); cửa hàng,
// quầy cá, xe bánh mì, bảng thi câu, ghế đá, mái chờ, trạm xe buýt, bến tàu (Phố Cầu Son); khung check-in, nhà kính, nhà gỗ, trạm
// cắm trại, trạm kiểm lâm, ghế khúc gỗ bên lửa trại, biển xe khách (Đồi Thông Thác Bạc)
const DIEM_DEN = new Set(['quan-nuoc', 'gieng', 'nha-la', 'ghe-dau', 'ghe-dau-2', 'bang-go', 'bang-go-doi', 'gian-luoi', 'chuong-ga', 'cay-gao', 'chieu-co',
  'nha-ong-ca-phe', 'nha-ong-do-cau', 'nha-ong-thoi-trang', 'nha-ong-thu-cung', 'showroom-xe', 'quay-ca', 'xe-banh-mi', 'bang-thi-cau', 'ghe-da',
  'mai-cho', 'tram-xe-buyt', 'mai-ben-tau',
  'khung-checkin', 'nha-kinh', 'nha-co-hoa', 'tram-cam-trai', 'tram-kiem-lam', 'ghe-khuc-go', 'bien-xe-buyt']);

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
    if (IS_EN) {
      let thu = 0;
      do {
        ten = `${chon(AMBIENT_NAMES_EN)}${thu > AMBIENT_NAMES_EN.length ? ` ${i + 1}` : ''}`;
        thu++;
      } while (daTen.has(ten) && thu < 40);
    } else {
      do ten = `${chon(XUNG_NGUOI)} ${chon(TEN_RIENG)}`; while ((daTen.has(ten) || TEN_NPC.has(ten)) && daTen.size < XUNG_NGUOI.length * TEN_RIENG.length - TEN_NPC.size);
    }
    daTen.add(ten);
    let tp;
    do tp = Object.fromEntries(Object.entries(bo).map(([o, ds]) => [o, chon(ds)])); while (daBo.has(JSON.stringify(tp)) && daBo.size < tongBo);
    daBo.add(JSON.stringify(tp));
    ra.push({ ten, tp, kieuCan: chonCan(rng) });
  }
  return ra;
}
// hồ sơ người câu đặt sẵn: nhãn như người chơi thật (`nhuThat`); bộ đồ, cần thiếu thì lấy từ hồ sơ bốc ngẫu nhiên (không trùng bộ)
function hoSoDatSan(ds, rng) {
  const ngau = taoHoSoNguoi(ds.length, rng);
  return ds.map((d, i) => ({ ten: d.ten, danhHieu: d.danhHieu || '', nhuThat: true, tp: d.tp || ngau[i].tp, kieuCan: d.can || ngau[i].kieuCan }));
}

// Chỗ người câu giả không đứng câu, không lấy làm điểm đến: chỗ xuất hiện (spawn, cổng) và vùng hướng dẫn người mới (điểm và
// NPC đích của chuỗi Ông Ba ở map này, nhiem-vu.js), để người mới tới bến đá, quán nước không thấy một đám người đứng sẵn.
// Người câu đặt sẵn có `gan` được đứng trong vùng hướng dẫn (người dùng đặt ở bến đá), vẫn tránh chỗ xuất hiện.
const XA_CHO_XUAT_HIEN = 90; // ô
const XA_HUONG_DAN = 130; // ô: bến đá trước cây gạo rộng khoảng 200 ô, chừa thêm một thân người mỗi bên
const vungXuatHien = (def) => [def.spawn, ...(def.cong || []).map((c) => c.spawn)].filter(Boolean).map((p) => ({ x: p.x, y: p.y, r: XA_CHO_XUAT_HIEN }));
function vungHuongDan(M, def) {
  const ds = [];
  for (const v of NV.CHUOI) {
    const d = v.dich;
    if (d?.diem && (!d.map || d.map === M.id)) ds.push({ x: d.diem[0], y: d.diem[1], r: XA_HUONG_DAN });
    const n = d?.npc && (def.npc || []).find((x) => x.id === d.npc);
    if (n) ds.push({ x: n.x, y: n.y, r: XA_HUONG_DAN });
  }
  return ds;
}
const vungTranh = (M, def) => [...vungXuatHien(def), ...vungHuongDan(M, def)];
const trongVungTranh = (ds, x, y) => ds.some((p) => Math.hypot(p.x - x, p.y - y) < p.r);

// điểm đến của người đi lại: trước mặt NPC, trước các vật trong DIEM_DEN, vài chỗ đi được xa nước, trừ vùng tránh;
// mỗi điểm bám về tâm ô lưới tìm đường gần nhất đứng được
function diemDiLai(M, def, rng) {
  const ds = [];
  const tranh = vungTranh(M, def);
  const them = (x, y) => {
    const c = M.luoi.gan(x, y, 12);
    if (!c) return;
    const p = M.luoi.tam(c.c, c.r);
    if (M.vaCham.chanDiDuoc(p.x, p.y) && !trongVungTranh(tranh, p.x, p.y)) ds.push({ x: Math.round(p.x), y: Math.round(p.y) });
  };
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
  const datSan = NGUOI > 0 ? null : NGUOI_CAU.map?.[M.id];
  const tong = datSan ? datSan.length : NGUOI > 0 ? NGUOI : NGUOI_MAC_DINH;
  const soCau = NGUOI > 0 ? Math.ceil(tong / 2) : tong;
  const soDi = tong - soCau;
  const hoSo = datSan ? hoSoDatSan(datSan, rng) : taoHoSoNguoi(tong, rng);
  const gan = datSan ? datSan.map((d) => d.gan) : [];
  const npc = (def.npc || []).map((p) => ({ x: p.x, y: p.y, r: 60 }));
  const xuatHien = vungXuatHien(def);
  const huongDan = vungHuongDan(M, def);
  // hình người (ô quanh chân) đè hình vật map: đứng sau vật (vật vẽ đè lên người) hoặc trước vật thấp (chó nằm, chõng, ghế: người che
  // mất vật) thì bỏ; đứng trước vật cao (cây, nhà) thì được
  const deVat = (x, y) => M.vats.some(({ y: vy, anh: [a, b, c, d] }) => x - 17 < c && a < x + 17 && y - 58 < d && b < y && (y <= vy || d - b <= 64));
  // chỗ đứng câu: đi được, cách mép nước 3-22 ô (câu được từ 30 ô), xa NPC, chỗ xuất hiện, không đè vật; `ung` thêm ngoài vùng hướng
  // dẫn, `ungGan` (người có `gan`) được trong vùng hướng dẫn
  const ung = [], ungGan = [];
  for (let y = 6; y < M.cao; y += 6) {
    for (let x = 6; x < M.rong; x += 6) {
      const d = M.nuocO.khoangCach(x, y);
      if (d < 3 || d > 22 || !M.vaCham.chanDiDuoc(x, y)) continue;
      if (trongVungTranh(npc, x, y) || trongVungTranh(xuatHien, x, y) || deVat(x, y)) continue;
      ungGan.push({ x, y });
      if (!trongVungTranh(huongDan, x, y)) ung.push({ x, y });
    }
  }
  ung.sort(() => rng() - 0.5);
  const cho = new Array(soCau).fill(null);
  const xaCho = (c, kc) => cho.every((p) => !p || Math.hypot(p.x - c.x, p.y - c.y) >= kc);
  gan.slice(0, soCau).forEach((g, i) => {
    if (!g) return;
    const kcG = (c) => Math.hypot(c.x - g[0], c.y - g[1]);
    for (const c of [...ungGan].sort((a, b) => kcG(a) - kcG(b))) {
      if (!xaCho(c, KHOANG_CACH_CAU)) continue;
      if ((cho[i] = cauCa.datNguoiGiaO(M, c.x, c.y, rng))) break;
    }
  });
  const conTrong = () => cho.findIndex((d, i) => !d && !gan[i]);
  for (const kc of [KHOANG_CACH_CAU, 38, 30, 22, 14]) {
    for (const c of ung) {
      const i = conTrong();
      if (i < 0) break;
      if (xaCho(c, kc)) cho[i] = cauCa.datNguoiGiaO(M, c.x, c.y, rng);
    }
    if (conTrong() < 0) break;
  }
  const ra = cho.flatMap((d, i) => (d ? [{ id: `nguoi-${i}`, ...hoSo[i], ...d, gia: true }] : []));
  const diem = soDi ? diemDiLai(M, def, rng) : [];
  for (let i = 0; i < soDi && diem.length; i++) {
    const p = diem[Math.floor(rng() * diem.length)];
    ra.push({ id: `nguoi-di-${i}`, ...hoSo[soCau + i], x: p.x, y: p.y, huong: 'xuong', gia: true, di: true, diem });
  }
  return ra;
}

// NPC gọi thử (?npcThu): đứng thành hàng trên chỗ xuất hiện của map lưới ô, bám về ô đi được gần nhất; NPC đã có trong map bỏ qua
function npcThu(M, def) {
  const sp = def.spawn || { x: M.rong / 2, y: M.cao / 2 };
  const ra = [];
  NPC_THU.filter((id) => !(def.npc || []).some((n) => n.id === id)).forEach((id, i) => {
    const c = M.luoi.gan(sp.x - 120 + i * 90, sp.y - 80, 40);
    if (!c) return;
    const p = M.luoi.tam(c.c, c.r);
    ra.push({ id, x: Math.round(p.x), y: Math.round(p.y), huong: 'xuong', viec: 'thu' });
  });
  return ra;
}

// Ảnh check-in (viec-npc.js, chị Thảo): vùng cảnh 4:3 quanh người chơi (rộng tới 560 px CSS, người ở khoảng 70% chiều cao):
// canvas Pixi (cảnh pixel, người, bóng) vẽ lại ở 2,5 px mỗi px CSS cho ảnh trong thẻ 1080 x 1350 vẫn nét, chồng lớp mịn (cần, dây,
// phao); không có nhãn HTML. Toạ độ của stage là px của renderer (map lưới ô: px thiết bị), nên đổi từ px CSS. Trả canvas hoặc null.
function chupCanh() {
  if (!canh.T.M || canh.T.chuyen) return null;
  const W = window.innerWidth;
  const H = window.innerHeight;
  const w = Math.min(560, W);
  const h = Math.min(Math.round(w * 0.75), H);
  const s = canh.raManHinh(nv.x, nv.y);
  const x = Math.round(Math.max(0, Math.min(W - w, s.x - w / 2)));
  const y = Math.round(Math.max(0, Math.min(H - h, s.y - h * 0.72)));
  const HE = 2.5;
  const f = canh.app.canvas.width / canh.app.renderer.resolution / canh.app.canvas.getBoundingClientRect().width; // đơn vị stage mỗi px CSS
  try {
    const anh = canh.app.renderer.extract.canvas({ target: canh.app.stage, frame: new Rectangle(x * f, y * f, w * f, h * f), resolution: HE / f });
    const ra = document.createElement('canvas');
    ra.width = Math.round(w * HE);
    ra.height = Math.round(h * HE);
    const g = ra.getContext('2d');
    g.drawImage(anh, 0, 0, ra.width, ra.height);
    const min = $('#san .lop-min');
    const r = canh.min.r;
    if (min?.width) g.drawImage(min, x * r, y * r, w * r, h * r, 0, 0, ra.width, ra.height);
    return ra;
  } catch (e) {
    ghiLoi(`chụp cảnh: ${e?.message || e}`);
    return null;
  }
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
let taiKhoan = null; // tài khoản tên + mật khẩu (tai-khoan.js): dựng trước màn chào vì trang đăng nhập là bước đầu; không có khi ?mang=0
let conNuoc = null; // con nước trên sông (con-nuoc.js), dựng sau suKien (giờ chung)
let troiDoi = null; // trời đổi: sầm, mưa, xoáy, sương, giông theo giờ chung (troi-doi.js), dựng sau conNuoc
let moDau = null; // màn mở đầu chuyện khe nứt (mo-dau.js), dựng sau NV.ket
let anMung = null; // ăn mừng sinh vật khe nứt: phao ngọc, cột ngọc, sao (an-mung.js), dựng sau cauCa
let leHoi = null; // lễ theo lịch Việt và chợ phiên (le-hoi.js), dựng sau suKien (giờ chung); trang trí lễ đặt lại khi đổi map, đổi ngày
let npcDong = null; // NPC động: nhân vật mạng chế, chích điện, bị công an dí (npc-dong.js), dựng sau suKien (giờ chung)
let npcNoi = null; // NPC gần để Space, nút Nói nói chuyện (timNpcNoi, mỗi khung trong veHtml)
let goiBong = null; // gọi Cá Bống bằng câu chat cạnh giếng nhà Ông Ba (goi-bong.js)
let loaXom = null; // loa toàn xóm (loa-xom.js), dựng sau choiChung; cần mạng (không có khi ?mang=0)
let quanNuoc = null; // đồ uống quán chú Bảy (quan-nuoc.js): tác dụng lên vòng câu, dựng ngay sau khi nối GUI
let donHang = null; // đơn hàng mỗi ngày của bà Sáu (don-hang.js)
let sanSangHtml = false; // các phần tử HTML theo cảnh dựng ở cuối file; ticker chạy trước đó thì bỏ qua
let tChuyenNhanh = -1e9;
let canDi = null; // cần đi màn chạm, dựng ở phần điều khiển
// đang mở hộp thoại, gõ chat, cầm dọc, bị giật điện (npc-dong.js): bỏ qua phím đi, cần đi, bấm cảnh
function coDieuKhien() {
  return !dangXoayDoc && !G.dangMo() && document.activeElement?.id !== 'chat-vao' && !npcDong?.khoa() && !moDau?.dangChay();
}
const canh = await taoCanh({
  san: $('#san'),
  lopNhan,
  phu: $('#phu'),
  maps: { ...DUONG.maps, ...MAP_NHA, ...(MEM && DUONG.mapThuMem) },
  // cổng Xóm Nhà ở Bến Cây Gạo tới map ảo 'nha': nhà mình theo cấp (nha.js giaiDich), chưa có nhà thì báo
  mapAo: new Set(['nha']),
  giaiDich: (den) => nha?.giaiDich(den) ?? null,
  khiBam: (x, y) => nhaGui?.khiBam(x, y) ?? false, // trang trí nhà: bấm sàn là đặt đồ
  vatCu: DUONG.vatCu,
  thuVien: DUONG.thuVien, // atlas thư viện vật chung cho trang trí lễ (canh.datTrangTri)
  rig: DUONG.rig,
  gocCa: DUONG.anhCa,
  thanThu: THAN_THU,
  rigMem: MEM ? DUONG.rigMem : null,
  hoSoNpc: (id) => NPC[id],
  tenMap: (id) => TEN_MAP[id] || id,
  goc: S.caiDat.gocNhin,
  ghiLoi,
  heSoNhan: () => k,
  coDieuKhien,
  // người câu đặt sẵn (`nhuThat`) mang nhãn như người chơi thật; người câu giả tên dân xóm nhãn mờ `gia`
  taoNhanNpc: (n) => (n.laNpc ? taoTen(n.ten || n.id, '', 'npc') : n.dong ? taoTen(n.ten, n.vai, 'npc') : n.gia && !n.nhuThat ? taoTen(n.ten, '', 'gia') : taoTen(n.ten, n.danhHieu)),
  themNguoi: (M, def) => (MAP_NHA[M.id] ? [] : M.o ? chonNguoiGiaO(M, def) : chonNguoiGia(M, def)), // trong nhà không có người câu giả
  npcThem: (M, def) => npcThu(M, def),
  capNhatNguoi: (n, dt, thay) => (n.dong ? npcDong.capNhatNguoi(n, dt, thay) : n.that ? choiChung.capNhatNguoi(n, dt, thay) : cauCa.capNhatNguoi(n, dt, thay)),
  tuCapNhatNv: true,
  khiCapNhat: (dt) => {
    nv.kieuCan = kieuCanTu(S.can, S.skin); // cần hoặc skin đang dùng quyết định hình cần trên tay
    cauCa.capNhat(dt);
    choiChung?.capNhat(dt);
    if (cauCa.dangCau()) S.giayCau = (S.giayCau || 0) + dt;
    thuCungCanh?.capNhat(dt);
    npcDong?.capNhat(dt);
    // nết thú cưng chỉ chạy lúc đang chơi và tab đang hiện; loại nước là ô nước câu được gần chân nhất (map lưới ô)
    if (daVao && !document.hidden && canh.T.M && !canh.T.chuyen) {
      const M = canh.T.M;
      const g = M.o ? M.nuocO.ganNhat(nv.x, nv.y) : null;
      thuCung?.capNhat(dt, { ganNuoc: canh.ganNuoc(), map: M.id, loaiNuoc: g ? M.nuocO.loai(g.x, g.y) : null });
    }
  },
  khiVeMin: (min, ds) => {
    cauCa?.dsMin(min, ds); // dây, phao ở lớp mịn sau khi cần của mọi người đã đặt
    choiChung?.dsMin(min, ds);
    npcDong?.dsMin(min, ds); // tia điện
  },
  khiVeXong: () => sanSangHtml && veHtml(),
  khiThongBao: (chu) => thongBao(chu),
  khiDi: () => cauCa?.huyCau(),
  // dừng chân khít lên người chơi thật khác (tới cùng một chỗ): bước sang bên tới chỗ trống gần nhất, đang đứng câu được thì
  // chỗ mới vẫn câu được; người tới sau bước, người đứng trước đứng yên (máy ai nấy tự xét)
  khiDung: () => {
    if (cauCa.cau.buoc !== 'khong' || !canh.khitNguoiThat()) return;
    const p = canh.choTrong(nv.x, nv.y, canh.ganNuoc());
    if (p) canh.diToiDiem(p.x, p.y);
  },
  khiDoiMap: (M) => khiDoiMap(M),
  khiBamNuoc: (x, y) => {
    $('#bang-moi').hidden = true;
    cauCa.batDauCau({ x, y });
    return true;
  },
  khiBamNpc: (n) => {
    if (choiChung?.bamNguoi(n)) return true;
    if (!n.laNpc || !NPC[n.id]) return false;
    diToiNpc(n, () => moDau?.thayNoiChuyen(n.id) || G.mo('npc', { npc: n.id })); // chưa nghe chuyện khe nứt: Ông Ba kể (mo-dau.js)
    return true;
  },
  khiChuyen: (pha, den) => {
    if (pha === 'bat') canDi?.tha(); // qua cổng: nhả cần như phím đi (canh xoá phimGiu)
    xeBuyt(pha, den);
    choiChung?.khiChuyen(pha, den);
  },
});
const { nv, rig } = canh;
if (DEMO && canh.rigMem) {
  for (const o of O_DO) for (const id of Object.keys(canh.rigMem.huong.xuong.do[o] || {})) S.doCo.add(id);
}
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
// chỉ số cần đang dùng, cộng tác dụng đồ uống (cuộn nhanh, dễ gặp cá Hiếm: quan-nuoc.js)
const canDung = () => {
  const can = G.CAN.find((c) => c.id === S.can) || G.CAN[0];
  const c = chiSoCan(can, G.capCanCua(can.id));
  return quanNuoc ? quanNuoc.apCan(c) : c;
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
// Sự kiện theo map (su-kien.js): loài chỉ ra trong sự kiện bị bỏ ngoài lúc đó, loài được sự kiện nhân thì gắn heSo (chonLoai);
// trời đổi (troi-doi.js, trước sự kiện): loài "chi", Thần Thoại chỉ ra khi đúng kiểu, nhân heSo theo bậc, vòng xoáy theo điểm phao;
// con nước (con-nuoc.js) nhân thêm heSo theo bậc khi phao rơi vào sông có con nước.
const caTap = () => {
  const b = NV.buocHienTai();
  return b?.v.caTap && b.dem === 0 ? b.v.caTap : null;
};
function chonCa(mapId, nuocId, { gia = false, dep = false, phao = null } = {}) {
  if (!gia && caTap() && rig.ca[caTap().loai]) return caTap().loai;
  if (!gia && epCaTiep) {
    const id = epCaTiep;
    epCaTiep = null;
    if (G.loai(id) && rig.ca[id]) return id;
  }
  if (DEMO && !query.get('caMap') && DEMO_POOLS[mapId]) {
    const pool = G.LOAI.filter((l) => DEMO_POOLS[mapId].includes(l.id) && coAnhCa(l));
    const moi = gia ? VP.moi[0] : moiDung();
    const theoMoi = moi?.loai ? pool.map((l) => (moi.loai[l.id] ? { ...l, heSo: (l.heSo ?? 1) * moi.loai[l.id] } : l)) : pool;
    return chonLoai(theoMoi, gia ? { moi, can: CAN_NGUOI_GIA_CHI_SO } : { moi, can: canDung(), dep });
  }
  if (CA_EP) [mapId, nuocId] = [CA_EP[1], CA_EP[2] ?? nuocId];
  // loài lễ (map 'le-hoi', le-hoi.js locLoai) ra ở mọi map trong dịp; chưa có lịch (mạng chưa về) thì chưa ra
  const coAnhMap = G.LOAI.filter((l) => (l.vung === mapId || l.vung === G.VUNG_LE.id) && coAnhCa(l));
  // nước giếng lúc gọi bống (goi-bong.js): lần này ra bống hay chỉ rác của map; ngoài lúc gọi không có bống
  const coAnh = goiBong && !gia ? goiBong.locLoai(mapId, nuocId, coAnhMap) : coAnhMap.filter((l) => !l.goi);
  const theoLe = leHoi ? leHoi.locLoai(coAnh) : coAnh.filter((l) => !l.le);
  const theoTroi = troiDoi ? troiDoi.locLoai(mapId, nuocId, theoLe, phao) : locLoaiTroi(theoLe);
  const theoMap = suKien ? suKien.locLoai(mapId, theoTroi, phao) : theoTroi;
  const taiCho = loaiTaiCho(theoMap, nuocId);
  const theoNuoc = conNuoc ? conNuoc.locLoai(mapId, nuocId, taiCho) : taiCho;
  const gio = ((suKien?.bayGio() ?? Date.now()) / 3600000 + DC.troiDoi.muiGio) % 24;
  const theoGio = locLoaiGio(theoNuoc, gio);
  const moi = gia ? VP.moi[0] : moiDung();
  // mồi kén loài (`loai` của mồi: mồi dâu nhân cá hồi vân, cá tầm) gắn heSo cho loài đó như sự kiện (luat-cau.js chonLoai)
  const theoMoi = moi?.loai ? theoGio.map((l) => (moi.loai[l.id] ? { ...l, heSo: (l.heSo ?? 1) * moi.loai[l.id] } : l)) : theoGio;
  return chonLoai(theoMoi, gia ? { moi, can: CAN_NGUOI_GIA_CHI_SO } : { moi, can: canDung(), dep });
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
  doKho: (id) => caTap()?.loai === id ? { hiem: G.loai(id).hiem, keo: caTap().keo } : doKho(id),
  canDung,
  moiDung,
  texCa,
  heSoCho: (id, phao) => (suKien?.heSoCho(id, phao) ?? 1) * (cauCung?.heSo() ?? 1) * (quanNuoc?.heSo('cho') ?? 1) * (thuCung?.heSoCho() ?? 1) * (npcDong?.heSoCho(phao) ?? 1) * (troiDoi?.heSoCho() ?? 1),
  muCm: (nuocId, mu) => (conNuoc?.muCm(canh.T.M?.id, nuocId) ?? mu) * (quanNuoc?.heSo('muCm') ?? 1),
  lyDoKhongCau: () => {
    if (canh.T.M?.nha) return tr('Step outside to cast your line!', 'Trong nhà không câu cá được, ra sông câu nha.');
    if (!S.canCo.has(S.can)) return tr('No fishing rod equipped.', `Chưa có cần câu. Ra gặp <b>${NPC[NV.CHUOI.find((v) => v.thuong?.can)?.npc]?.ten || 'Ông Ba'}</b> nhận cần nha!`);
    return S.gio.length >= S.gioToiDa ? tr('Your basket is full! Open Basket (B) to sell or release fish.', 'Giỏ đầy rồi! Mở Giỏ cá (B) bán hoặc thả bớt nha.') : null;
  },
  truocCau: () => xe?.xuong(), // đang cưỡi xe: xuống xe rồi câu
  laNgoc: (id) => G.loai(id)?.nhom === 'khe-nut', // phao ngọc, chuông đồng lúc sinh vật khe nứt cắn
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
    thuCung?.khiCauDuoc(id, cm); // mèo xin cá nhỏ sau khi cá đã vào giỏ
    if (!kq.moKetQua) G.baoCa(id, cm);
    G.themTin('toi', tr(`<b>You</b> caught ${tenCa(id, cm)}${kq.kyLuc ? ' · <b>New Record!</b>' : ''}`, `<b>Bạn</b> vừa câu được ${tenCa(id, cm)}${kq.kyLuc ? ' · <b>kỷ lục mới!</b>' : ''}`), { hiem: kq.l.hiem });
    if (kq.lenCap) setTimeout(() => chuHud(tr(`Level Up! Now <b>Lv.${S.cap}</b>!`, `Lên <b>Cấp ${S.cap}</b> rồi!`)), 400);
    if (LOA_DOC.includes(kq.l.hiem)) {
      // loa toàn xóm (loa-xom.js): gửi cho mọi phòng mọi map; không gửi được (ngoại tuyến) thì chỉ là loa của map mình
      const toanXom = !!loaXom?.gui(id, cm);
      G.docLoa(`<b>${S.ten}</b> vừa câu được <b>${kq.l.ten}</b>${cm ? ` ${cm} cm` : ''} ở ${tenMap()}, cả xóm ra xem!`, { khoe: { ca: id }, kieu: toanXom ? (kq.l.hiem === 'than-thoai' ? 'than-thoai' : 'toan-xom') : null });
    }
    // sinh vật khe nứt: cột ngọc ở chỗ câu (người khác cùng map cũng thấy qua choi-chung.js), chớp, sao quanh cá trên đầu
    if (kq.l.nhom === 'khe-nut' && anMung) {
      const p = cauCa.cau.tu || cauCa.cau.phaoGoc;
      if (p) anMung.cotNgoc(p.x, p.y);
      const d = nv.dinhDau(canh.lopY);
      anMung.duoc(d.x, d.y - 18 * canh.tl());
    }
    NV.su('cauDuoc', { id, hiem: kq.l.hiem, nuoc: cauCa.cau.nuoc, map: canh.T.M?.id, kyLuc: kq.kyLuc, lanDau: kq.lanDau, troiDoi: dangTroiDoi(), nhom: kq.l.nhom || null });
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
    G.themTin('nguoiGia', tr(`<b>${n.ten}</b> caught ${tenCa(id, cm)}`, `<b>${n.ten}</b> vừa câu được ${tenCa(id, cm)}`), { hiem: l.hiem });
    if (LOA_DOC.includes(l.hiem)) G.docLoa(`<b>${n.ten}</b> vừa câu được <b>${l.ten}</b>${cm ? ` ${cm} cm` : ''} ở ${tenMap()}!`, { khoe: { ca: id } });
    suKien?.khiNguoiGiaDuoc(n, id, cm);
  },
});
xomCau.cauCa = cauCa;
anMung = taoAnMung({ canh, cauCa });
// map đang Trời đổi thật (đã qua báo trước, chưa hết; troi-doi.js) cho việc "câu lúc trời đổi"
const dangTroiDoi = () => !!troiDoi?.trangThai()?.dang;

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
// chữ báo giữa màn (mua bán, lên cấp, xong việc); đè lên chữ báo khác hay chữ bay trên cảnh (+1 cá) thì xếp xuống dưới chữ đó
function chuHud(html) {
  const el = document.createElement('div');
  el.className = 'chu-bay';
  el.innerHTML = html;
  let top = G.dangMo() ? 90 : gui.clientHeight * 0.3;
  el.style.left = `${gui.clientWidth / 2}px`;
  el.style.top = `${top}px`;
  el.style.zIndex = 5;
  const khac = [...gui.querySelectorAll(':scope > .chu-bay'), ...lopCanh.querySelectorAll('.chu-bay')];
  gui.appendChild(el);
  for (let lan = 0; lan < 4; lan++) {
    const a = el.getBoundingClientRect();
    const de = khac.map((o) => o.getBoundingClientRect()).find((b) => b.bottom > a.top && b.top < a.bottom && b.right > a.left && b.left < a.right);
    if (!de) break;
    top += (de.bottom - a.top) / k + 4;
    el.style.top = `${top}px`;
  }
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
const tenMap = () => (canh.T.M?.nha ? canh.T.M.ten : TEN_MAP[canh.T.M?.id]) || canh.T.M?.ten || canh.T.M?.def.ten || ''; // nhà riêng: "Nhà của bạn", "Nhà <tên chủ>" (nha.js)
function diToiNpc(n, xong) {
  // đứng chéo trước mặt NPC (không che NPC và tên), quay mặt về NPC; số đo cũ (px) đổi sang đơn vị map.
  // Chỗ đứng không được nằm trong vùng cổng (map lưới ô): NPC đứng cạnh cổng như bác tài xe khách thì ghé mở hàng xong bị chở đi ngay.
  const u = canh.tl();
  const thu = [[48, 24], [-48, 24], [0, 64], [64, 0], [-64, 0]].map(([dx, dy]) => ({ x: n.x + dx * u, y: n.y + dy * u }));
  const trongCong = (p) => (canh.T.M?.cong || []).some((c) => c.vung && p.x >= c.vung.x && p.x <= c.vung.x + c.vung.w && p.y >= c.vung.y && p.y <= c.vung.y + c.vung.h);
  const dich = thu.find((p) => canh.chanDiDuoc(p.x, p.y) && !trongCong(p)) || thu.find((p) => canh.chanDiDuoc(p.x, p.y)) || thu[2];
  const toi = () => {
    nv.datHuong(huongTheo8(n.x - nv.x, n.y - nv.y));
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
    thongBao('Map này chưa có ai bán hàng. Mở <b>Bản đồ</b> để đi nhanh tới Bến Cây Gạo.');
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
  if (!DEMO) {
    const con = 30 - (performance.now() - tChuyenNhanh) / 1000;
    if (con > 0) {
      thongBao(tr(`Fast travel ready in <b>${Math.ceil(con)}s</b>`, `Đi nhanh lại được sau <b>${Math.ceil(con)} giây</b>`));
      return;
    }
    tChuyenNhanh = performance.now();
  }
  canh.batDauChuyen({ map: id, nhanh: true });
}
function khiDoiMap(M) {
  nha?.khiDoiMap(M); // map nhà: gắn chủ, nội thất, kênh nhà (trước chơi chung)
  cauCa?.donMap(M);
  for (const [ai, el] of loiNoi) if (ai !== nv) { el.remove(); loiNoi.delete(ai); }
  S.map = M.nha ? 'nha' : M.id;
  G.loaDoiMap(); // dải loa đang đọc tin của map cũ thì thu ngay, không để tin Bến Cây Gạo hiện ở Phố
  if (!M.nha) S.mapDaDen.add(M.id);
  if (!DEMO) DH.xet(); // danh hiệu Dân Khắp Xóm
  $('#ten-map').textContent = tenMap() || M.id;
  const soNg = M.npcs.filter((n) => n.gia).length + 1;
  $('#so-nguoi').textContent = `${soNg} ${M.def?.nha ? tr('guests', 'người') : tr(soNg === 1 ? 'angler' : 'anglers', 'người câu')}`;
  datThuCungMap(M); // thú của mình và của người câu giả trên map mới (người thật do choiChung đặt khi vào map chung)
  choiChung?.khiDoiMap(M); // vào map chung mới, bớt người câu giả khi có người thật
  amThanh.datMap(M.id);
  datTrangTriLe(); // trang trí lễ của map mới (chưa có lịch thì chưa đặt)
  if (daVao) {
    const moTa = M.nha ? (M.nha.laChu ? 'Bấm <b>Trang trí</b> để bày đồ, <b>Nhà</b> để mở TV, mời bạn.' : 'Nhà bạn bè: chào chủ nhà một tiếng nha.') : G.VUNG.find((v) => v.id === M.id)?.mo || M.def.moTa || '';
    thongBao(`<b>${tenMap()}</b> · ${moTa}`);
    if (!DEMO) setTimeout(() => S.map === (M.nha ? 'nha' : M.id) && G.docTinMap(), 3000);
    G.capNhatViec();
    luuNgay();
  }
}
// Trang trí lễ: vật thư viện theo `vat` của lễ đang có, đặt quanh chỗ xuất hiện (canh.js datTrangTri); ngoài dịp và trong nhà riêng thì dọn
const datTrangTriLe = () => leHoi && canh.datTrangTri(canh.T.M?.nha ? [] : leHoi.lich.le()?.vat || []).catch((e) => ghiLoi(`trang trí lễ: ${e?.message || e}`));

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
let MEO_XE = []; // mẹo từ gui/du-lieu.json (man-tai.js đọc cho màn tải)
meoGui.then((m) => { MEO_XE = m; });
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
  const ten = den.ten || G.VUNG.find((v) => v.id === den.map)?.ten || TEN_MAP[den.map] || den.map;
  const ca = G.LOAI.filter((l) => l.vung === den.map && l.hiem !== 'rac' && S.daMo.has(l.id)).sort(() => Math.random() - 0.5).slice(0, 3);
  const tips = IS_EN ? LOADING_TIPS_EN : MEO_XE;
  const dong = ca.length && (Math.random() < 0.5 || !tips.length) ? `${tr('Catches here:', 'Cá ở đây:')} <b>${ca.map((l) => l.ten).join(', ')}</b>` : chon1(tips) || '';
  for (const bien of ['--d', '--w1', '--tv1', '--tv1b', '--tv2b']) phu.style.setProperty(bien, gui.style.getPropertyValue(bien));
  phu.innerHTML = `<div class="xe-chu tren" style="zoom:${k}"><p class="tx-lon">${tr(`Traveling to ${ten}...`, `Đang tới ${ten}...`)}</p></div>
    ${DEMO ? '' : canhXe()}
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
  if (!daVao || luuMay?.choLuu() === false) return; // tab khác vừa đổi tài khoản: không đè bản đã gộp
  const M = canh.T.M;
  S.map = M ? (M.nha ? 'nha' : M.id) : S.map;
  // kieu 'o': toạ độ ô của map lưới ô (bản lưu cũ không có); ban: phiên bản bố cục map (map vẽ lại thì toạ độ cũ về spawn); nhà bạn
  // bè không giữ chỗ đứng (tải lại trang thì về nhà mình hoặc Bến Cây Gạo)
  if (M && !canh.T.chuyen) S.viTri = M.nha && !M.nha.laChu ? null : { x: Math.round(nv.x), y: Math.round(nv.y), huong: nv.huong, ...(M.o && { kieu: 'o' }), ...(M.def.phienBan && { ban: M.def.phienBan }) };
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
  tv?.datAm(); // TV nhà riêng theo âm lượng nhạc
  choiChung?.apCaiDat(cd); // "Chat trong map" tắt: ẩn ô chat, bỏ chat người khác
  can_luu = true;
}
function vaoGame() {
  gui.classList.remove('o-chao');
  boNenChao();
  G.roiChao();
  daVao = true;
  daVaoGame(); // thống kê: vao_game, nhịp phiên, fps
  quaTang?.batDau(); // quà, công tắc sự kiện, thông báo khoá từ trang quản trị
  if (!canh.T.M.nha) S.mapDaDen.add(canh.T.M.id);
  if (!DEMO) DH.batDau(); // danh hiệu: bắt đầu xét (màn chào chưa tính)
  luuNgay();
  if (!DEMO) {
    setTimeout(() => G.docTinMap(), 1500);
    const b = NV.buocHienTai();
    if (b) G.themTin('heThong', `Chào <b>${S.ten}</b>! ${b.v.moTa}`);
    moDau?.sauVaoGame();
  }
  G.capNhatViec();
  choiChung?.batDau(); // nối mạng, vào map chung đang đứng
  // đẩy bản lưu lên máy chủ khi đổi map, bán cá, mỗi vài phút, khi tab ẩn; máy khác vừa ghi thì nạp bản đã gộp (giữ chỗ đứng)
  luuMay?.batDau({
    luuNgay,
    apDung(du) {
      const giu = { map: S.map, viTri: S.viTri };
      G.napS(du);
      Object.assign(S, giu);
      nha?.sauNap(); // đang ở nhà mình: dựng lại nội thất theo bản gộp
      G.capNhatHud();
      can_luu = true;
      thongBao('Đã gộp với tiến trình vừa lưu ở máy khác (cá, xu không mất).');
    },
  });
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
  rigMem: canh.rigMem,
  nv,
  goi: {
    khopPixel,
    chuHud,
    apCaiDat,
    vaoGame,
    moCho,
    diMap,
    veNha: () => { if (S.nha && !canh.T.chuyen) { G.dong(); canh.batDauChuyen(nha.denNhaToi()); } },
    banDoNho,
    gocNhin: GOC_NHIN,
    loiMoi: () => linkMoi, // màn chào: link mời lúc mở game { map, ten } hoặc null
    // thẻ khoe: link vào map đang đứng (chơi chung không dựng được thì tự tạo link map)
    linkMoi: () => choiChung?.linkMoi() || { link: taoLinkMoi({ map: canh.T.M?.nha ? 'ben-ong-ba' : canh.T.M?.id || S.map, ten: S.ten }), map: canh.T.M?.nha ? 'ben-ong-ba' : canh.T.M?.id || S.map },
    choiLai: async () => {
      daVao = false;
      await luuMay?.xoa(); // xoá cả bản trên máy chủ (mất mạng thì lần mở sau bản mới đè lên)
      localStorage.removeItem(KHOA_LUU);
      location.reload();
    },
    khiDoi: () => { can_luu = true; },
    heSoKn: () => quanNuoc?.heSo('kn') ?? 1, // rau má: thêm kinh nghiệm mỗi con
    khiDoiMan: (ten) => {
      $('#chu-thich').hidden = true;
      if (ten === 'chao') gui.classList.add('o-chao');
      if (ten === 'ho-so') caTo?.veBang();
      beCa?.khiDoiMan(ten);
      taiKhoan?.khiDoiMan(ten);
    },
    // tài khoản (tai-khoan.js): dòng trong Cài đặt; trang đăng nhập, đăng ký và chân bước nhân vật ở màn chào
    dongTaiKhoan: () => taiKhoan?.dongCaiDat() || '',
    cong: (t) => taiKhoan?.veCong(t) || null,
  },
});
// ket nhiệm vụ có thể báo ngayMoi ngay khi nạp bản lưu hôm trước; GUI phải có móc trước đó.
NV.ket({ S, bao: baoViec, thuong: G.nhanThuong, banLuuCu: !!luu && !('nguoiMoi' in luu) });
moDau = taoMoDau({ canh, nv, G, S, NV, NPC, anMung, khopPixel, chuHud, amThanh });
moDau.ket(); // bản lưu đã qua bước chào Ông Ba: không ép xem màn mở đầu
// tủ đồ, mặt: mặc đúng bộ đã lưu
if (!S.trangPhuc) S.trangPhuc = { ...rig.macDinh[S.gioi] };
nv.datTrangPhuc(S.trangPhuc);
if (S.mat) nv.datMat(S.mat);
// màn chào đổi nam/nữ: lắng nghe để mặc lại đồ mặc định (gui-man.js đặt S.trangPhuc)
G.capNhatHud();
beCa = taoBeCa({ G, S, VP, rig, chuHud, luuNgay });
taoViecNpc({ G, S, NPC, VP, chuHud, luuNgay, chupCanh, amThanh }); // đổi rác (bác Lâm), chụp ảnh check-in (chị Thảo)
quanNuoc = taoQuanNuoc({ G, S, NPC, VP, chuHud, luuNgay, khopPixel, amThanh, daVao: () => daVao }); // quán nước chú Bảy
donHang = taoDonHang({ G, S, NPC, chuHud, luuNgay, amThanh, coAnhCa: (l) => !!rig.ca[l.id] }); // đơn hàng bà Sáu
// ---------- thú cưng ----------
// Thú của mình chạy nết ở máy này (thu-cung.js); thú của người câu giả và người thật chỉ là diễn viên (thu-cung-canh.js).
// Tên thú lọc như tên người chơi (loc-chat.js, từ cấm của choi-chung/du-lieu.json).
const DC = await fetch(DUONG.choiChung, { cache: 'no-cache' }).then((r) => (r.ok ? r.json() : Promise.reject(new Error(r.status)))).catch((e) => {
  ghiLoi(`từ cấm: ${e?.message || e}`);
  return { tuCam: {} };
});
const npcBeNa = () => canh.T.M?.npcs.find((x) => x.laNpc && x.id === 'be-na') || null;
const ganBeNa = () => {
  const n = npcBeNa();
  return !!n && Math.hypot(nv.x - n.x, nv.y - n.y) < 90 * canh.tl();
};
thuCungCanh = await taoThuCungCanh({ canh, VP, lopNhan, hienTen: () => S.caiDat.hienTen }).catch((e) => {
  ghiLoi(`ảnh thú cưng: ${e?.message || e}`);
  return null;
});
thuCung = taoThuCung({
  S, VP, loai: G.loai,
  loaiRac: (map, loaiNuoc) => loaiTaiCho(G.LOAI.filter((l) => l.vung === map && l.hiem === 'rac'), loaiNuoc),
  bao: (chu) => chuHud(chu),
  doi: () => {
    G.capNhatHud();
    thuCungCanh?.dat('toi', thuCung.hoSo(), nv);
    luuNgay();
  },
  locTen: taoLocChat(DC.tuCam).loc,
  khiTimDuoc: () => thuCungCanh?.lamViec('toi'),
});
taoThuCungGui({
  G, S, VP, NPC, thuCung, ganBeNa,
  diBeNa: (xong) => {
    const n = npcBeNa();
    if (G.dangMo()) G.dong();
    if (G.dangMoBen()) G.dongBen();
    if (!n) {
      thongBao(`Tiệm thú cưng của <b>${NPC['be-na'].ten}</b> ở Phố Cầu Son. Mở <b>Bản đồ</b> để đi tới.`);
      return;
    }
    if (ganBeNa()) xong();
    else {
      thongBao(`Đang ra chỗ <b>${n.ten}</b>...`);
      diToiNpc(n, xong);
    }
  },
});
// Người câu giả: khoảng 1/6 người dẫn một thú ngẫu nhiên trong các loài đang bán (tên là tên loài rút gọn); không có nết
const TY_LE_THU_GIA = 1 / 6;
function datThuCungMap(M) {
  if (!thuCungCanh) return;
  thuCungCanh.huy();
  thuCungCanh.dat('toi', thuCung.hoSo(), nv);
  for (const n of M.npcs) {
    if (!n.gia || Math.random() >= TY_LE_THU_GIA) continue;
    const p = VP.banDongHanh[Math.floor(Math.random() * VP.banDongHanh.length)];
    thuCungCanh.dat(`gia-${n.id}`, { id: p.id, ten: tThu(p.id, 'ten', p.ten).split(' ').slice(0, 2).join(' ') }, n.nv);
  }
}
if (canh.T.M) datThuCungMap(canh.T.M);

// ---------- xe (xe.js, xe-ve.js, xe-gui.js) ----------
// Mua ở showroom chị Hai (Phố Cầu Son); phím X hoặc nút xe để lên, xuống; bắt đầu câu thì tự xuống xe (truocCau).
const npcChiHai = () => canh.T.M?.npcs.find((x) => x.laNpc && x.id === 'chi-hai') || null;
const ganChiHai = () => {
  const n = npcChiHai();
  return !!n && Math.hypot(nv.x - n.x, nv.y - n.y) < 90 * canh.tl();
};
const nutXe = $('#nut-xe');
function capNhatNutXe() {
  nutXe.hidden = !xe.dangChon();
  nutXe.classList.toggle('bat', xe.dangCuoi());
  nutXe.dataset.chuThich = xe.dangCuoi() ? tr('Dismount (X)', 'Xuống xe (X)') : tr('Ride Vehicle (X)', 'Lên xe (X)');
}
xe = taoXe({
  S, VP, canh, nv,
  bao: (chu) => chuHud(chu),
  dangCau: () => cauCa.cau.buoc !== 'khong',
  doi: () => {
    capNhatNutXe();
    G.capNhatHud();
    luuNgay();
  },
});
taoXeGui({
  G, S, NPC, xe, ganChiHai,
  diChiHai: (xong) => {
    const n = npcChiHai();
    if (G.dangMo()) G.dong();
    if (G.dangMoBen()) G.dongBen();
    if (!n) {
      thongBao(`Showroom xe của <b>${NPC['chi-hai'].ten}</b> ở Phố Cầu Son. Mở <b>Bản đồ</b> để đi tới.`);
      return;
    }
    if (ganChiHai()) xong();
    else {
      thongBao(`Đang ra chỗ <b>${n.ten}</b>...`);
      diToiNpc(n, xong);
    }
  },
});
capNhatNutXe();
// trong nhà riêng xe đỗ ngoài cửa: không lên xe (xuống thì được)
function doiXe() {
  if (G.dangMo() || npcDong?.khoa()) return;
  if (canh.T.M?.nha && !xe.dangCuoi()) return chuHud('Xe đỗ ngoài cửa, trong nhà đi bộ nha.');
  xe.doiCuoi();
}
nutXe.addEventListener('click', doiXe);

// ---------- nhà riêng (nha.js, nha-gui.js, tv.js) ----------
// Mua ở cô Út (Phố Cầu Son), vào qua cổng Xóm Nhà (Bến Cây Gạo); TV YouTube theo giờ chung; khách vào qua bảng Bạn bè.
const bayGioChung = () => suKien?.bayGio() ?? Date.now();
tv = taoTv({ canh, bayGio: bayGioChung, amLuong: () => amTv(S.caiDat.nhac), bao: (chu) => thongBao(chu), khiLoi: () => nha?.videoLoi() });
nha = taoNha({
  S, VP, canh, nv, xe, tv, bayGio: bayGioChung, ghiLoi,
  bao: (chu) => thongBao(chu),
  doi: () => {
    G.capNhatHud();
    luuNgay();
  },
});
nhaGui = taoNhaGui({ G, S, nha, canh, khopPixel, chuHud });
goiBong = taoGoiBong({ G, canh, bayGio: () => suKien?.bayGio() ?? Date.now(), chuBay, thongBao, amThanh });

// ---------- chơi nhiều người (choi-chung.js, mang.js): link mời ?map=<map>&moi=<tên> mở thẳng map đó, mọi người cùng map thấy nhau ----------
const linkMoi = docLinkMoi(query, (id) => !!DUONG.maps[id]);
let banBe = null;
let noiNhanh = null; // câu nói nhanh (noi-nhanh.js): cần dữ liệu và chat của chơi chung
// Dữ liệu mạng không nằm trên đường mở cảnh: request đứng chờ không được giữ màn tải.
// Nếu người chơi vào trước khi dữ liệu về, nối vào phòng của map hiện tại sau khi dựng xong.
async function khoiDongChoiChung() {
  choiChung = await taoChoiChung({
    canh, cauCa, G, S, nv, query, linkMoi, gui, lopCanh, khopPixel, taoTen, noi, chuBay, thongBao, texCa, tenCa, tenMap, beCa, thuCung, thuCungCanh, xe, anMung,
    heSo: () => k,
    ngheCau: (f) => ngheCau.add(f),
    khiChat: (chu) => goiBong?.khiChat(chu), // câu gọi bống cạnh giếng (goi-bong.js)
  });
  xomCau.choiChung = choiChung;
  if (DEMO) {
    if (daVao) choiChung.batDau();
    return;
  }
  // sự kiện theo map, bảng cá to nhất hôm nay, thưởng câu cùng bạn và giao tiếp
  suKien = taoSuKien({
    D: choiChung.duLieu, G, S, canh, query, thongBao, chuBay, chuHud, khopPixel, amThanh, luuNgay,
    daVao: () => daVao, guiSuKien: (m) => choiChung.guiSuKien(m),
  });
  choiChung.ketSuKien(suKien);
  caTo = taoCaTo({ mang: choiChung.mang, G, S, canh });
  cauCung = taoCauCung({
    D: choiChung.duLieu, canh, nv, nguoiThat: () => choiChung.nguoiThat(), dangCau: () => cauCa.cau.buoc !== 'khong', daVao: () => daVao,
  });
  banBe = taoBanBe({ choiChung, G, S, canh, diMap, thongBao, khopPixel, nha });
  nha.ketChoiChung(choiChung); // bảng nhà, kênh nhà, lời mời qua nhà
  noiNhanh = taoNoiNhanh({ D: choiChung.duLieu, chat: (c) => choiChung.chat(c), khopPixel });
  conNuoc = taoConNuoc({ D: choiChung.duLieu, G, canh, query, bayGio: suKien.bayGio, daVao: () => daVao });
  troiDoi = taoTroiDoi({ D: choiChung.duLieu, G, canh, query, bayGio: suKien.bayGio, daVao: () => daVao, suKien, conNuoc, amThanh, khopPixel, duongIcon: ICON });
  leHoi = taoLeHoi({ D: choiChung.duLieu, G, S, NPC, query, bayGio: suKien.bayGio, daVao: () => daVao, khopPixel, luuNgay, khiDoiNgay: datTrangTriLe });
  G.ketLeHoi(leHoi); // giá chợ phiên, đồ lễ, lời NPC ngày lễ
  datTrangTriLe();
  if (choiChung.mang) loaXom = taoLoaXom({ mang: choiChung.mang, G, amThanh });
  npcDong = await taoNpcDong({
    canh, nv, G, S, NV, VP, cauCa, xe, amThanh, query, bayGio: suKien.bayGio, daVao: () => daVao, noi, chuBay, tenMap,
    ngheCau: (f) => ngheCau.add(f),
  }).catch((e) => {
    ghiLoi(`NPC động: ${e?.message || e}`);
    return null;
  });
  Object.assign(xomCau, { suKien, caTo, cauCung, banBe, noiNhanh, conNuoc, troiDoi, loaXom, leHoi, npcDong });
  if (daVao) choiChung.batDau();
}
// tài khoản: chỉ cần lưu mây (không chờ chơi chung) để trang đăng nhập có ngay khi hết màn tải
if (luuMay) taiKhoan = taoTaiKhoan({ D: luuMay.duLieu, G, luuMay, thongBao, daVao: () => daVao });
const quaTang = luuMay ? taoQuaTang({ D: luuMay.duLieu, G, S, VP, luuNgay, thongBao }) : null;
Object.assign(xomCau, { beCa, luuMay, taiKhoan, quanNuoc, donHang, thuCung, thuCungCanh, xe, nha, tv, moDau, anMung, goiBong, quaTang });
khoiDongChoiChung().catch((e) => ghiLoi(`chơi chung: ${e?.message || e}`));

// ---------- vào map ----------
// nhà riêng: ?nha=1 hoặc bản lưu đang ở trong nhà ('nha') thì vào nhà mình (chưa có nhà thì Bến Cây Gạo); chỗ đứng trong nhà giữ nếu
// cùng map nhà (cùng cấp)
const vaoNhaDau = !linkMoi && !!S.nha && (VAO_NHA || (luu && S.map === 'nha'));
const mapDau = linkMoi?.map || (vaoNhaDau ? nha.capNha(S.nha.cap).map : luu && S.map && S.map !== 'nha' ? S.map : 'ben-ong-ba');
// toạ độ lưu chỉ hợp với đúng hệ của map: map lưới ô cần kieu 'o' (bản lưu cũ có toạ độ px của Bến Cây Gạo cũ thì về spawn);
// map có `phienBan` (Phố Cầu Son vẽ lại 1659x948) thì bản lưu phải cùng phiên bản, không thì về spawn để khỏi đứng trong nước
const phienBanDau = (await canh.layMap(mapDau).catch(() => null))?.phienBan;
const viLuu = luu && S.viTri && (mapDau === S.map || (vaoNhaDau && S.map === 'nha')) && (canh.laMapO(mapDau) ? S.viTri.kieu === 'o' : !S.viTri.kieu) && (!phienBanDau || S.viTri.ban === phienBanDau) ? S.viTri : null;
if (DEMO) {
  await canh.napMap(mapDau, viLuu, null);
  xongManTai();
  xongTai();
  vaoGame();
  thongBao(tr(
    `Welcome to <b>${tenMap()}</b>! Click the water to fish, press <b>T</b> for Wardrobe, or <b>M</b> for World Map.`,
    `Chào mừng tới <b>${tenMap()}</b>! Bấm mặt nước để câu cá, bấm <b>T</b> mở Tủ đồ, hoặc <b>M</b> mở Bản đồ.`,
  ));
} else if (luu && S.ten) {
  // người chơi cũ: vào thẳng map đã lưu bằng màn xe buýt (thay màn đang tải)
  xongManTai();
  xongTai();
  await canh.batDauChuyen(vaoNhaDau ? nha.denNhaToi(viLuu) : viLuu ? { map: mapDau, vao: viLuu } : { map: mapDau }, true);
  vaoGame();
  thongBao(linkMoi?.ten ? `<b>${linkMoi.ten}</b> mời bạn câu ở <b>${tenMap()}</b>, đang vào map chung...` : `Chào mừng quay lại, <b>${S.ten}</b>!`);
} else {
  await canh.napMap(mapDau, viLuu, null).catch(async (e) => {
    ghiLoi(`nạp map ${mapDau}: ${e?.message || e}`);
    await canh.napMap('ben-ong-ba', null, null);
  });
  // người mới: trang đăng nhập (chưa đăng nhập tài khoản) rồi tạo nhân vật; đã đăng nhập tài khoản mà chưa có nhân vật, hoặc
  // ?mang=0, thì vào thẳng bước tạo nhân vật
  await taiKhoan?.capNhat().catch(() => {});
  xongManTai({ giuNen: true });
  xongTai();
  G.mo('chao', { buoc: taiKhoan?.coCong() ? 'dang-nhap' : 'nhan-vat' });
}

// ---------- điều khiển ----------
const PHIM_MO = DEMO
  ? { KeyB: 'gio-ca', KeyR: 'can-cau', KeyT: 'tu-do', KeyF: 'so-ca', KeyM: 'ban-do', KeyP: 'ho-so' }
  : { KeyB: 'gio-ca', KeyR: 'can-cau', KeyT: 'tu-do', KeyF: 'so-ca', KeyH: 'cho', KeyM: 'ban-do', KeyN: 'nhiem-vu', KeyL: 'loa-phuong', KeyP: 'ho-so' };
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
  if (nhaGui?.phim(e)) return; // Esc: bỏ món đang chọn, đóng bảng trang trí
  if (noiNhanh?.phim(e)) return; // phím Q: bảng câu nói nhanh; đang mở thì 1-9, 0 chọn câu, Esc đóng
  if (choiChung?.phim(e)) return; // phím 1-6 biểu cảm; Esc đóng thẻ người, bảng biểu cảm
  if (e.key === 'Escape') {
    if (!$('#bang-moi').hidden) $('#bang-moi').hidden = true;
    else if (G.dangMoBen()) G.dongBen();
    else G.mo('cai-dat');
    return;
  }
  if (e.code === 'Enter' && !DEMO) {
    moChat();
    e.preventDefault();
    return;
  }
  if (DEV && e.code === 'KeyG' && !e.repeat) {
    canh.goLoi();
    return;
  }
  if (e.code === 'KeyX' && !e.repeat) {
    doiXe();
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
    if (!e.repeat && !npcDong?.khoa()) {
      if (npcNoi) noiVoiNpc(npcNoi);
      else cauCa.nhanNut();
    }
    e.preventDefault();
  }
});
window.addEventListener('keyup', (e) => {
  if (PHIM_DI.has(e.code)) canh.phim(e.code, false);
  if (e.code === 'Space') cauCa.thaNut();
});
// cần đi nổi màn chạm (can-di.js): cùng luồng đi với WASD (canh.datCan); đang lấy đà, kéo cá thì cần không đi
canDi = taoCanDi({
  canvas: canh.app.canvas,
  el: $('#can-di'),
  duoc: () => daVao && ($('#gui').classList.contains('dien-thoai') || matchMedia('(pointer: coarse)').matches) && coDieuKhien() && !nhaGui?.dangTrangTri(),
  khoa: () => cauCa.cau.buoc === 'nap' || cauCa.cau.buoc === 'keo',
  khiDi: () => hoc('di'),
});
canh.datCan(canDi.nguon);
const nut = $('#nut');
nut.addEventListener('pointerdown', (e) => {
  e.preventDefault();
  if (G.dangMo() || npcDong?.khoa()) return;
  if (npcNoi) return; // nút Nói: mở ở click (mở ngay pointerdown thì click theo sau rơi vào hộp vừa mở trên điện thoại)
  nut.setPointerCapture(e.pointerId);
  $('#bang-moi').hidden = true;
  cauCa.nhanNut();
});
nut.addEventListener('click', () => {
  if (npcNoi && !G.dangMo() && !npcDong?.khoa()) noiVoiNpc(npcNoi);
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
  // nút HUD trên (bảng 8 nút, thẻ người chơi, hàng chip) thì chú thích nằm dưới nút, không đè ô xu hay hàng trên
  const duoi = !!el.closest('.bang-menu, .the-nguoi-choi, .dong-cho-o');
  chuThich.innerHTML = el.dataset.chuThich;
  chuThich.classList.toggle('duoi', duoi);
  chuThich.style.left = `${(r.left + r.width / 2) / k}px`;
  chuThich.style.top = `${(duoi ? r.bottom : r.top) / k}px`;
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
const nhanCongNha = document.createElement('div');
nhanCongNha.className = 'ten-nv vien-chu';
nhanCongNha.hidden = true;
lopCanh.append(nhanCongNha);
const goiY = $('#goi-y');
const NHAN_NUT = {
  khong: tr('Fish', 'Câu'),
  nap: tr('Release!', 'Thả tay'),
  quang: tr('Casting...', 'Chờ...'),
  cho: tr('Waiting...', 'Chờ...'),
  can: tr('Hook!', 'Giật!'),
  keo: tr('Reel!', 'Cuộn'),
  len: tr('Caught!', 'Dính!'),
  khoe: tr('Caught!', 'Dính!'),
  dut: tr('Snapped', 'Đứt dây'),
  song: tr('Escaped', 'Sổng mất'),
};
const cham = window.matchMedia('(pointer: coarse)').matches;
// Gợi ý dưới trái: đúng thiết bị (chạm hay phím), không nhắc tên NPC hay kiểu nước của map nào. Mỗi gợi ý tắt hẳn khi người chơi
// đã làm được việc đó đủ số lần (S.daBiet, lưu: di khi tự đi, quang khi quăng, giat khi giật trúng, keo khi kéo cá lên), nên người
// chơi quen thì dòng gợi ý trống; đứt dây, sổng cá vẫn nhắc vì là lời rút kinh nghiệm.
const GOI_Y = {
  di: cham ? tr('<b>Drag joystick</b> on the left to walk · <b>tap water</b> to fish', '<b>Kéo cần</b> bên trái để đi') : tr('<b>WASD</b>, arrow keys, or <b>click ground</b> to walk · <b>click water</b> to fish', '<b>WASD</b>, phím mũi tên hoặc <b>bấm đường</b> để đi'),
  xaNuoc: cham ? tr('<b>Walk near the water</b> or <b>tap the water</b> to cast', '<b>Lại gần mép nước</b> để câu · <b>chạm mặt nước</b> để tự ra mép nước') : tr('<b>Walk near the water</b> to fish · or <b>click the water</b> to walk over & cast', '<b>Lại gần mép nước</b> để câu · <b>bấm mặt nước</b> để tự ra mép nước'),
  khong: cham ? tr('<b>Hold Fish</b> to charge cast, release on gold · or <b>tap water</b>', 'Gần nước rồi: <b>giữ nút Câu</b> lấy đà, thả để quăng · chạm mặt nước để quăng tới đó') : tr('Near water: <b>hold Space</b> (or Fish button) to cast · or <b>click water</b>', 'Gần nước rồi: <b>giữ Space</b> hoặc nút tròn lấy đà, thả để quăng · <b>bấm mặt nước</b> để quăng tới đó'),
  nap: tr('Release inside the <b>gold zone</b> for a Perfect Cast & better catch odds!', 'Thả tay khi vệt lực vào <b>vạch vàng</b>: quăng đẹp, cá cắn sớm, dễ ra cá xịn'),
  quang: tr('Casting line...', 'Phao đang bay...'),
  cho: tr('Small nibbles are teases — wait until the bobber <b>sinks completely</b>, then hook!', 'Phao nhấp là cá đang rỉa, <b>đừng giật</b>. Chờ phao <b>chìm hẳn</b> rồi giật!'),
  can: cham ? tr('<b>Bite!</b> Tap <b>Hook!</b> right now!', '<b>Cá cắn!</b> Chạm nút tròn để giật ngay!') : tr('<b>Bite!</b> Press <b>Space</b> or click <b>Hook!</b> right now!', '<b>Cá cắn!</b> Bấm <b>Space</b> hoặc nút tròn để giật ngay!'),
  keo: cham ? tr('<b>Hold</b> while line is green, <b>release</b> when line turns red!', '<b>Giữ chắc</b> khi dây xanh, <b>nhả tay</b> khi dây căng đỏ · cá giãy mà dây xanh vẫn giữ') : tr('<b>Hold Space</b> (or button) while line is green, <b>release</b> when tension turns red!', '<b>Giữ Space</b> hoặc nút tròn khi dây xanh, <b>nhả</b> khi dây căng đỏ · cá giãy mà dây xanh vẫn giữ'),
  len: tr('Caught! Added to your <b>Basket</b>.', 'Dính rồi! Cá tự vào <b>giỏ</b>.'),
  khoe: tr('Caught! Added to your <b>Basket</b>.', 'Dính rồi! Cá tự vào <b>giỏ</b>.'),
  dut: tr('Line snapped! Next time <b>release</b> when tension goes red.', 'Đứt dây, mất mồi rồi. Lần sau thấy dây đỏ thì <b>nhả tay</b> nha.'),
  song: tr('The fish escaped! Keep reeling so the line stays taut.', 'Cá sổng rồi. Đừng để <b>dây chùng</b> lâu quá.'),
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
  if (gui.classList.contains('dien-thoai') && ['nap', 'quang', 'cho', 'can', 'keo'].includes(buoc)) return '';
  if (buoc === 'khong') {
    if (!biet('di')) return GOI_Y.di;
    if (!S.canCo.has(S.can) || biet('quang') || canh.T.M?.nha) return ''; // chưa có cần: khung Việc và mũi tên dẫn đi nhận cần; trong nhà không câu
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
  const duoi = laLen(nv.huong);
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
// ---------- NPC gần: Space, nút Câu thành nút Nói ----------
// Chỉ lúc rảnh (không vòng câu, hộp thoại, chuyển map, trang trí, bị giật). Vào khi dưới GAN_NOI, chỉ bỏ khi quá GAN_NOI_RA nên
// đứng ở mép không nháy. NPC trước câu cá: đứng gần NPC cạnh nước thì vẫn câu bằng bấm, chạm mặt nước (khiBamNuoc).
const GAN_NOI = 70, GAN_NOI_RA = 84; // ô map, chân tới chân (quầy quán che trước Ông Ba nên phải tới khoảng 60 ô)
const noiDuoc = (n) => !!n.nv && !n.nv.destroyed && n.nv.visible && (n.laNpc ? !!NPC[n.id] : !!n.dong && !!npcDong?.noiDuoc(n));
new Image().src = `${DUONG.iconMin}noi-npc.webp`; // tải sẵn: đổi nút không nháy trống lần đầu
function timNpcNoi() {
  if (!daVao || cauCa.cau.buoc !== 'khong' || G.dangMo() || canh.T.chuyen || nhaGui?.dangTrangTri() || npcDong?.khoa()) return null;
  const kc = (n) => Math.hypot(n.x - nv.x, n.y - nv.y);
  if (npcNoi && canh.T.M.npcs.includes(npcNoi) && noiDuoc(npcNoi) && kc(npcNoi) < GAN_NOI_RA) return npcNoi;
  let tot = null, dTot = GAN_NOI;
  for (const n of canh.T.M.npcs) {
    const d = kc(n);
    if (d < dTot && noiDuoc(n)) [tot, dTot] = [n, d];
  }
  return tot;
}
function noiVoiNpc(n) {
  $('#bang-moi').hidden = true;
  nv.datHuong(huongTheo8(n.x - nv.x, n.y - nv.y));
  if (n.laNpc) moDau?.thayNoiChuyen(n.id) || G.mo('npc', { npc: n.id }); // như bấm NPC (khiBamNpc)
  else npcDong.noiVoi(n);
}
let nhamCu = null; // NPC đang mang dấu nhắc (.ten-nv.nham)
function goiYNoi(n, gan) {
  const cau = gan && S.canCo.has(S.can) ? ` · ${cham ? 'chạm' : 'bấm'} mặt nước để câu` : '';
  return (cham ? `Chạm <b>Nói</b> để nói chuyện với <b>${n.ten}</b>` : `<b>Space</b>: nói chuyện với <b>${n.ten}</b>`) + cau;
}
function veHtml() {
  if (!canh.T.M) return;
  const moBang = !!G.dangMo() || G.dangMoBen() || !!nhaGui?.dangTrangTri();
  gui.classList.toggle('tap-trung', moBang || NV.dangHuongDan());
  gui.classList.toggle('mo-bang', moBang); // loa chỉ thu khi có bảng trên điện thoại; lúc hướng dẫn vẫn đọc trọn tin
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
  guiCau.veTin(buoc, !!caTap());
  guiCau.veBang(tran, cauCa.cau.dangGiu, tran && G.loai(cauCa.cau.loai)?.nhom === 'khe-nut');
  if (tran) datBangKeo(guiCau.bang, tren);
  npcNoi = timNpcNoi();
  if (nhamCu !== npcNoi) {
    nhamCu?.nhan?.classList.remove('nham');
    npcNoi?.nhan?.classList.add('nham');
    nhamCu = npcNoi;
  }
  const nhan = npcNoi ? tr('Talk', 'Nói') : NHAN_NUT[buoc];
  if (nut.textContent !== nhan) nut.textContent = nhan;
  nut.classList.toggle('noi', !!npcNoi);
  nut.classList.toggle('gap', buoc === 'can');
  nut.classList.toggle('keo', buoc === 'keo' || buoc === 'nap');
  nut.classList.toggle('mo', ['quang', 'cho', 'len', 'khoe', 'dut', 'song'].includes(buoc));
  const gan = canh.ganNuoc();
  nut.classList.toggle('xa-nuoc', buoc === 'khong' && !gan && !npcNoi);
  // bước hướng dẫn chỉ vào nút HUD (Túi, Việc...): không nhắc "Nói" kẻo lời dưới chân cãi mũi tên
  const nhacNoi = npcNoi && !NV.buocHienTai()?.v.dich?.hud;
  datChu(goiY, nhacNoi ? goiYNoi(npcNoi, gan) : goiYHienTai(buoc, gan));
  const hienTen = S.caiDat.hienTen && daVao;
  theToi.hidden = !hienTen || ['nap', 'can', 'keo', 'len', 'khoe', 'dut', 'song'].includes(buoc);
  if (!theToi.hidden) {
    datChu(theToi, `<span class="chu-ten">${S.ten}</span>${S.danhHieu ? `<small>${S.danhHieu}</small>` : ''}`);
    datCho(theToi, tren.x, tren.y - 4 * k);
    // Nhãn nhường đồ nhỏ: chồng lên hình món (cùng hộp ảnh với chạm nội thất) thì mờ đi để thấy món, vẫn đọc được tên mình.
    const M = canh.T.M, r = theToi._dn, dpr = devicePixelRatio || 1;
    let chong = false;
    if (M.nha && r) for (let i = 0; i < M.nha.noiThat.length; i++) {
      const q = nha.vatDat(i);
      if (!q?.anh) continue;
      const a = canh.raManHinh(q.anh[0], q.anh[1]), b = canh.raManHinh(q.anh[2], q.anh[3]);
      if (r.x < b.x * dpr && r.x + r.w > a.x * dpr && r.y < b.y * dpr && r.y + r.h > a.y * dpr) { chong = true; break; }
    }
    if (theToi.classList.contains('nhuong') !== chong) theToi.classList.toggle('nhuong', chong);
  }
  if (!S.caiDat.hienTen) for (const n of canh.T.M.npcs) n.nhan.hidden = true;
  else veNhanNguoi();
  veMuiTen();
  for (const [ai, el] of loiNoi) {
    if (ai === nv) {
      // lời mình nói nằm ngay trên nhãn tên mình (nhãn có thể đã bị đẩy lên trên nhãn NPC)
      datCho(el, tren.x, theToi.hidden || !theToi._dn ? tren.y - 12 * k : theToi._dn.y / (window.devicePixelRatio || 1) - 2);
      continue;
    }
    // bóng nói NPC động (Thầy Huấn, Anh Bảnh...) chỉ ẩn khi đang mở bảng; lúc hướng dẫn vẫn hiện (người dùng 2026-10-06)
    if ((moBang && (ai.idDong || ai.gia)) || !ai.nv || ai.nv.destroyed || !ai.nv.visible) {
      el.hidden = true;
      continue;
    }
    el.hidden = false;
    const q = ai.nv.dinhDau(canh.lopY);
    const p = canh.raManHinh(q.x, q.y);
    datCho(el, p.x, p.y - (ai.danhHieu ? 42 : 30) * k);
    // đứng sát mình (NPC động ghé nói chuyện, người khác đứng cạnh) mà bóng nói đè lên tên mình thì đẩy bóng lên trên tên mình
    const a = el._dn, b = theToi._dn;
    if (!theToi.hidden && a?.x !== undefined && b?.x !== undefined && a.x < b.x + b.w && b.x < a.x + a.w && a.y + a.h > b.y && a.y < b.y + b.h) {
      datCho(el, p.x, (b.y - 2) / (window.devicePixelRatio || 1));
    }
  }
  choiChung?.veHtml(); // bóng biểu cảm, thẻ người khác
  tv?.capNhat(); // khung video YouTube theo mặt tivi trong nhà riêng
  nhaGui?.capNhat();
  const congNha = canh.T.M.cong.find((c) => c.den?.some((d) => d.map === 'nha'));
  nhanCongNha.hidden = !congNha || G.dangMo() || !!canh.T.chuyen;
  if (!nhanCongNha.hidden) {
    // Chữ ngay dưới mái cổng (nhìn thấy cả khi camera dừng mép trên), đè vào bảng gỗ trống của cổng.
    const c = congNha.vung, p = canh.raManHinh(c.x + c.w / 2, congNha.bang ? congNha.bang[1] + congNha.bang[3] : c.y - 6);
    nhanCongNha.textContent = congNha.nhan;
    const q = giuNhanCong(p.x, Math.max(p.y, 70 * k), nhanCongNha);
    datCho(nhanCongNha, q.x, q.y);
    // vừa ra cổng (chỗ xuất hiện ngay dưới bảng) thì chữ cổng đè tên mình: tên mình không bao giờ bị che, nên ẩn chữ cổng
    const a = nhanCongNha._dn, b = theToi._dn;
    if (!theToi.hidden && a?.x !== undefined && b?.x !== undefined && a.x < b.x + b.w && b.x < a.x + a.w && a.y + a.h > b.y && a.y < b.y + b.h) nhanCongNha.hidden = true;
  }
  if (DEV) veDev();
}
// Nhãn cổng bị kẹp vào mép màn (cổng ở ngoài khung nhìn) thì giữ trọn chữ trong màn, và hạ xuống dưới khối HUD góc trái trên
// (thẻ người chơi, hàng nút vuông) cho khỏi bị thẻ che mất nửa chữ. Khối HUD đo lại khi đổi cỡ màn.
let hudTrai = null;
addEventListener('resize', () => { hudTrai = null; });
function giuNhanCong(x, y, el) {
  const dpr = window.devicePixelRatio || 1;
  const w = (el._dn?.w || 0) / dpr, h = (el._dn?.h || 0) / dpr;
  x = Math.min(Math.max(x, w / 2 + 4), window.innerWidth - w / 2 - 4);
  hudTrai ||= [...document.querySelectorAll('#hud .the-nguoi-choi, #hud .nut-vuong')].map((e) => e.getBoundingClientRect()).filter((r) => r.width);
  for (const r of hudTrai) if (x + w / 2 > r.left && x - w / 2 < r.right && y > r.top && y - h < r.bottom) y = r.bottom + h + 4;
  // loa phường giữa trên: co giãn theo tin nên đo mỗi khung
  const l = $('#loa-bang')?.getBoundingClientRect();
  if (l?.width && x + w / 2 > l.left && x - w / 2 < l.right && y > l.top && y - h < l.bottom) y = l.bottom + h + 4;
  return { x, y };
}

// Nhãn tên trên đầu gọn, không chồng: NPC chỉ hiện tên ("!" khi NPC có việc cho mình ở chuỗi người mới, vai khi lại gần); người
// câu giả tên dân xóm chỉ hiện tên khi lại gần, người chơi thật (choi-chung.js) và người câu đặt sẵn (`nhuThat`) ở xa vẫn hiện. Tên mình không bao giờ bị ẩn (chỉ nhường chỗ
// cho thước lực, bảng kéo lúc câu): chồng lên nhãn NPC thì đẩy lên trên nhãn NPC; nhãn người khác chồng lên nhãn đã đặt (NPC,
// tên mình, rồi người gần trước) thì ẩn, kể cả người thật đứng chồng lên nhau ở chỗ xuất hiện. Vị trí nhãn lấy từ
// canh.datNhanMan (el._dn: x, y, w, h px thiết bị) vừa đặt trong khung này.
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
      datChu(n.nhan, `<span class="chu-ten">${n.ten}</span>${NV.coViecVoi(n.id) || donHang?.coViec(n.id) ? '<span class="cham-npc">!</span>' : ''}${vai ? `<small>${vai}</small>` : ''}`);
    } else if (!n.that && !n.nhuThat && !n.dong && d > GAN_TEN * u) {
      n.nhan.hidden = true;
      continue;
    }
    ds.push({ n, d });
  }
  ds.sort((a, b) => (b.n.laNpc - a.n.laNpc) || a.d - b.d);
  const chong = (a, b) => a.x < b.x + b.w + 2 && b.x < a.x + a.w + 2 && a.y < b.y + b.h + 2 && b.y < a.y + a.h + 2;
  const daDat = ds.filter(({ n }) => n.laNpc && n.nhan._dn?.x !== undefined).map(({ n }) => n.nhan._dn);
  // lúc câu: dấu "!" cá cắn, thước lực, bảng kéo trên đầu mình giữ chỗ, nhãn người khác chồng lên thì ẩn (không lẫn "!" của ai)
  for (const el of [bongBong, guiCau.thuoc, guiCau.bang]) if (!el.hidden && el._dn?.x !== undefined) daDat.push(el._dn);
  if (!theToi.hidden && theToi._dn?.x !== undefined) {
    const dpr = window.devicePixelRatio || 1;
    for (let lan = 0; lan < 4; lan++) {
      const c = theToi._dn;
      const npc = daDat.find((o) => chong(o, c));
      if (!npc) break;
      datCho(theToi, (c.x + c.w / 2) / dpr, (npc.y - 2) / dpr); // đáy nhãn mình sát trên đỉnh nhãn NPC
    }
    daDat.push(theToi._dn);
  }
  for (const { n } of ds) {
    const r = n.nhan._dn;
    if (n.laNpc || !r || r.x === undefined) continue;
    if (daDat.some((o) => chong(o, r))) {
      n.nhan.hidden = true;
      continue;
    }
    daDat.push(r);
  }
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
// Đích "ra nước câu" của bước hướng dẫn: điểm trong dữ liệu (bậc bến đá) có thể cách mép nước quá xa để câu, nên mũi tên chỉ
// vào chỗ đứng câu được gần điểm đó nhất (canh.diemDungCau: đi được, trong tầm câu); tính một lần mỗi map
const daCoChoCau = new Map();
function choDungCau(M, diem) {
  const khoa = `${M.id}:${diem}`;
  if (!daCoChoCau.has(khoa)) {
    const p = canh.diemDungCau(diem[0], diem[1]);
    daCoChoCau.set(khoa, p ? { x: p.x, y: p.y } : { x: diem[0], y: diem[1] });
  }
  return { ...daCoChoCau.get(khoa) };
}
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
    return choDungCau(M, d.diem);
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
  chonCa, // chọn loài như lúc phao rơi: chonCa(map, loại nước, { dep }) với mồi, cần đang dùng (thử tác dụng mồi, ?caMap)
  // vòng câu: f(buoc, thongTin) mỗi lần đổi bước (trả về hàm huỷ đăng ký); nhatKyCau: 40 lần đổi bước gần nhất
  ngheCau: (f) => {
    ngheCau.add(f);
    return () => ngheCau.delete(f);
  },
  nhatKyCau,
  luuNgay,
  trangThai: () => ({
    map: canh.T.M?.id, x: nv.x, y: nv.y, huong: nv.huong, dong: nv.trangThai, cau: cauCa.cau.buoc, xe: xe.hoSo(),
    tien: cauCa.tranKeo()?.tien ?? null, cang: cauCa.tranKeo()?.cang ?? null, pha: cauCa.tranKeo()?.pha ?? null, luc: cauCa.lucNap(),
    dangChuyen: !!canh.T.chuyen, dangMo: G.dangMo(), xu: S.xu, gio: S.gio.length, daMo: S.daMo.size,
    zoom: canh.T.zoom, q: canh.T.q, gui: k, o: !!canh.T.M?.o, s: canh.T.s, vw: canh.T.vw, vh: canh.T.vh,
  }),
});
sanSangHtml = true;
xomCau.san = true;
