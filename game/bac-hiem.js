// Bậc độ hiếm: luật của game (tên, điểm bảng vàng, kinh nghiệm khi câu được, tỉ lệ ra cá), không phải dữ liệu từng loài.
// Độ hiếm của từng loài ghi ở sinh-vat/du-lieu.json (trường `hiem`, một trong các khoá dưới đây).
// Màu từng bậc là biến CSS --r-<bậc> ở game/tokens.css.

import { tHiem } from './i18n.js';

export const HIEM = {
  rac: tHiem('rac', 'Rác'),
  thuong: tHiem('thuong', 'Thường'),
  kha: tHiem('kha', 'Khá'),
  hiem: tHiem('hiem', 'Hiếm'),
  quy: tHiem('quy', 'Quý'),
  'huyen-thoai': tHiem('huyen-thoai', 'Huyền Thoại'),
  'than-thoai': tHiem('than-thoai', 'Thần Thoại'),
};

export const DIEM_HIEM = { rac: 1, thuong: 5, kha: 15, hiem: 50, quy: 150, 'huyen-thoai': 500, 'than-thoai': 1500 }; // điểm bảng vàng mỗi con
export const KN_HIEM = { rac: 4, thuong: 10, kha: 20, hiem: 45, quy: 90, 'huyen-thoai': 200, 'than-thoai': 400 }; // kinh nghiệm mỗi con
// trọng số chọn bậc cá (cá Hiếm trở lên hiếm dần theo cấp số nhân); rác không ở đây: tỉ lệ rác theo mồi (`rac` trong
// vat-pham/du-lieu.json), cách chọn ở luat-cau.js chonLoai
export const TRONG_SO = { thuong: 55, kha: 22, hiem: 7, quy: 1.6, 'huyen-thoai': 0.35, 'than-thoai': 0.08 };
