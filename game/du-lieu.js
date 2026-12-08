// Đường chạy và dữ liệu JSON của game: mỗi loại dữ liệu có đúng một nguồn.
//   npc/du-lieu.json       NPC: tên, bộ đồ, vai, chợ, lời thoại (npc/README.md)
//   npc/nguoi-cau.json     người câu đặt sẵn mỗi map: tên kiểu tài khoản thật, danh hiệu, bộ đồ, chỗ đứng gần (npc/README.md)
//   vat-pham/du-lieu.json  cần, skin, mồi, vật liệu, giá và phát hành đồ mặc, bạn đồng hành (vat-pham/README.md)
//   sinh-vat/du-lieu.json  mọi sinh vật: tên, độ hiếm, map, nước, cm, giá, hành vi, câu meme (sinh-vat/README.md)
//   gui/du-lieu.json       mẹo (màn tải, màn xe buýt), số đo ảnh màn tải (gui/README.md)
// Đường tính từ file này (game/) nên trang ở thư mục nào cũng đúng.
import { tMap, tr } from './i18n.js';

const url = (tuGame) => new URL(tuGame, import.meta.url).href;

// tên map (id trùng thư mục trong map/); dùng cho Bản đồ, Sổ cá, màn xe buýt, thông báo cổng và trang xem sinh vật. Ao Làng, Bờ
// Sông là map cũ tạm gác (không có trong `DUONG.maps`, dữ liệu giữ trong map/ để làm lại).
// tên game người chơi thấy (thẻ share, lời mời, quà); id, khoá lưu, tên miền vẫn là xom-cau
export const TEN_GAME = tr('Aqua Rift', 'Khe Nứt Thủy Cung');

export const TEN_MAP = {
  'ben-ong-ba': tMap('ben-ong-ba', 'Bến Cây Gạo'),
  'pho-cau-son': tMap('pho-cau-son', 'Phố Cầu Son'),
  'doi-thong-thac-bac': tMap('doi-thong-thac-bac', 'Đồi Thông Thác Bạc'),
  'ao-lang': tMap('ao-lang', 'Ao Làng'),
  'bo-song': tMap('bo-song', 'Bờ Sông'),
  nha: tMap('nha', 'Nhà riêng'),
  'lang-coi-xay': tMap('lang-coi-xay', 'Làng Cối Xay Nước'),
  'thi-tran-ben-song': tMap('thi-tran-ben-song', 'Thị Trấn Bên Sông'),
  'bai-bien': tMap('bai-bien', 'Bãi Biển'),
};

export const DUONG = {
  icon: url('../gui/anh/icon-px/'), // icon GUI pixel <tên>-24|40|64.png (gui/cong-cu/lam_icon_px.py)
  iconMin: url('../gui/anh/icon/'), // icon GUI mịn <tên>.webp 160 px (gui/cong-cu/lam_icon.py), chỉ các tên trong ICON_MIN
  goc: url('../'), // gốc repo: đường ảnh trong JSON ghi từ gốc repo (như gui/anh/chuyen-map/chuyen-map.json) tính từ đây
  chuyenMap: url('../gui/anh/chuyen-map/chuyen-map.json'), // màn xe buýt khi chuyển map (choi.js xeBuyt)
  gui: url('../gui/du-lieu.json'), // mẹo và ảnh màn tải (man-tai.js)
  choiChung: url('../choi-chung/du-lieu.json'), // chơi nhiều người: phòng, ngân sách tin, chat, biểu cảm (choi-chung/README.md)
  npcDong: url('../npc/npc-dong.json'), // NPC động: nhân vật mạng chế, chích điện, bị công an dí (npc/README.md mục NPC động)
  rig: url('../nhan-vat/anh/rig.json'), // cá trong cảnh (`ca`); nhân vật pixel B ở pixel/rig-pixel.json cạnh nó (nhan-vat/README.md)
  anhCa: url('../sinh-vat/anh/canh/'), // sinh vật giơ trên tay, diễn viên mềm (rig.json trường ca)
  rigMem: url('../nhan-vat/anh/mem/rig-mem.json'), // bản thử mềm ?mem=1: rig ghép mảnh 3 hướng (nhan-vat/cong-cu/dung_mem.py)
  // sinh vật trong GUI: ảnh thẻ nét `the` và bóng mục chưa mở `theBong` (sinh-vat/cong-cu/xuat_the.py)
  sinhVat: { the: url('../sinh-vat/anh/the/'), theBong: url('../sinh-vat/anh/the-bong/') },
  vatPham: { the: url('../vat-pham/anh/the/'), theBong: url('../vat-pham/anh/the-bong/') },
  // map có trong game: đường ảnh trong JSON tính từ thư mục chứa JSON; có `vat` là map lưới ô (v2), không có là map cũ (map/ao-lang,
  // map/bo-song đóng băng, đang ẩn: thêm lại một dòng `{ json }` là map cũ chạy lại được)
  maps: {
    'ben-ong-ba': { json: url('../map/ben-ong-ba/ben-ong-ba.json'), vat: url('../map/ben-ong-ba/vat.json') },
    // mem: nền mềm và lớp che của bản thử ?mem=1 (map/cong-cu/dung_pho_mem.py)
    'pho-cau-son': { json: url('../map/pho-cau-son/pho-cau-son.json'), vat: url('../map/pho-cau-son/vat.json'), mem: url('../map/pho-cau-son/nen-mem/mem.json') },
    'doi-thong-thac-bac': { json: url('../map/doi-thong-thac-bac/doi-thong-thac-bac.json'), vat: url('../map/doi-thong-thac-bac/vat.json') },
  },
  // map nhà riêng theo cấp (`nha[].map` của vat-pham/du-lieu.json, map lưới ô ở map/<id>/): không nằm trong `maps` (không ở Bản đồ,
  // không link mời, không đọc NPC); choi.js ghép vào map của cảnh
  mapNha: (id) => ({ json: url(`../map/${id}/${id}.json`), vat: url(`../map/${id}/vat.json`) }),
  // map thử chỉ mở trong ?mem=1 (choi.js MAP_THU): không ở Bản đồ, không link mời, không đọc NPC; `ca`: chưa có cá riêng (cá biển,
  // cá làng chọn sau) nên mượn cá của map:loại nước này (như ?caMap)
  mapThuMem: {
    'bai-bien': { json: url('../map/bai-bien/bai-bien.json'), vat: url('../map/bai-bien/vat.json'), ca: 'pho-cau-son:song' },
    'lang-coi-xay': { json: url('../map/lang-coi-xay/lang-coi-xay.json'), vat: url('../map/lang-coi-xay/vat.json'), ca: 'ben-ong-ba:song' },
  },
  vatCu: url('../map/vat-cu/atlas.json'), // thư viện vật của map cũ
  thuVien: url('../map/thu-vien/vat.json'), // thư viện vật chung (map/README.md mục 14.1): game lấy vật trang trí lễ từ đây
};

// Icon GUI: icon có tên ở đây hiện bản mịn (gui/anh/icon/<tên>.webp, thu mịn về đúng cỡ data-co, không pixelated) ở mọi chỗ trong
// game; icon khác là icon pixel (gui/anh/icon-px, choi.js khopPixel chọn cỡ ảnh và phóng nguyên lần). Nút HUD, nút điện thoại,
// chat, xe, mồi; cần câu và noi-npc trên nút câu là nền CSS (gui-pixel.css .nut-cau, gui-man.css #nut).
export const ICON_MIN = new Set([
  'gio-ca', 'can-cau', 'tu-do', 'so-ca', 'cho', 'ban-do', 'viec', 'cai-dat', 'thong-tin', 'chat', 'xe',
  'moi-giun', 'moi-tep', 'moi-cam', 'moi-banh-mi', 'moi-dau',
  'xu', 'ngoc-trai', 'loa-phuong', 'thung-da', 'cup', 'vay-ca', 'day-cuoc', 'phieu-giam-gia', 'ho-so', 'khoe', 'sao', 'thu', 'tui',
  'noi-npc', 'noi-nhanh',
  'bc-vay-tay', 'bc-cuoi', 'bc-tim', 'bc-wow', 'bc-buon', 'bc-khoe-ca',
  'num-ti-ha-ba', 'manh-mai-da', 'hat-gao-than', 'vay-bong-vang', 'vay-rong-chep', 'bot-thac-bac', 'rau-thuong-luong',
  'nha', 'trang-tri', 'tv',
  'troi-sam', 'troi-mua', 'troi-xoay', 'troi-suong', 'troi-giong',
  'uong-tra-da', 'uong-ca-phe-sua-da', 'uong-nuoc-mia', 'uong-rau-ma', 'uong-sinh-to-bo',
]);
export const srcIcon = (ten, co) => (ICON_MIN.has(ten) ? `${DUONG.iconMin}${ten}.webp` : `${DUONG.icon}${ten}-${co}.png`);
// <img> icon cỡ co px thiết kế (24 đi kèm chữ, 40 nút, dòng, tiêu đề, 64 ô lớn); khopPixel (choi.js) đặt lại cỡ theo thiết bị
export function anhIcon(ten, co = 24) {
  const min = ICON_MIN.has(ten);
  return `<img class="px${min ? ' min' : ''}" src="${srcIcon(ten, co)}"${min ? ` width="${co}" height="${co}"` : ''} data-icon="${ten}" data-co="${co}" alt="">`;
}

// JSON luôn hỏi lại máy chủ (không dùng bản đệm kiểu đoán) vì dữ liệu hay được xuất lại
async function docJson(tuGame) {
  const r = await fetch(url(tuGame), { cache: 'no-cache' });
  if (!r.ok) throw new Error(`${r.status} ${tuGame}`);
  return r.json();
}

let da = null;
// { npc, nguoiCau, vatPham, sinhVat }: đọc một lần, các nơi gọi dùng chung
export function taiDuLieu() {
  da ||= Promise.all([docJson('../npc/du-lieu.json'), docJson('../npc/nguoi-cau.json'), docJson('../vat-pham/du-lieu.json'), docJson('../sinh-vat/du-lieu.json')])
    .then(([npc, nguoiCau, vatPham, sinhVat]) => ({ npc, nguoiCau, vatPham, sinhVat }));
  return da;
}

let npcMap = null;
// id NPC -> id map đang mở; không tải ảnh map, chỉ đọc vị trí NPC từ JSON.
export function taiNpcMap() {
  npcMap ||= Promise.all(Object.entries(DUONG.maps).map(async ([id, m]) => {
    const r = await fetch(m.json, { cache: 'no-cache' });
    if (!r.ok) throw new Error(`${r.status}: ${m.json}`);
    const d = await r.json();
    return (d.npc || []).map((n) => [n.id, id]);
  })).then((ds) => Object.fromEntries(ds.flat()));
  return npcMap;
}
