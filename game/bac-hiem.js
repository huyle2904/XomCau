// Bậc độ hiếm: luật của game (tên, điểm bảng vàng, kinh nghiệm khi câu được, tỉ lệ ra cá), không phải dữ liệu từng loài.
// Độ hiếm của từng loài ghi ở sinh-vat/du-lieu.json (trường `hiem`, một trong các khoá dưới đây).
// Màu từng bậc là biến CSS --r-<bậc> ở game/tokens.css.

export const HIEM = { rac: 'Rác', thuong: 'Thường', kha: 'Khá', hiem: 'Hiếm', quy: 'Quý', 'huyen-thoai': 'Huyền Thoại', 'than-thoai': 'Thần Thoại' };

export const DIEM_HIEM = { rac: 1, thuong: 5, kha: 15, hiem: 50, quy: 150, 'huyen-thoai': 500, 'than-thoai': 1500 }; // điểm bảng vàng mỗi con
export const KN_HIEM = { rac: 4, thuong: 10, kha: 20, hiem: 45, quy: 90, 'huyen-thoai': 200, 'than-thoai': 400 }; // kinh nghiệm mỗi con
// trọng số ra cá theo bậc (cá Hiếm trở lên hiếm dần theo cấp số nhân)
export const TRONG_SO = { rac: 14, thuong: 55, kha: 22, hiem: 7, quy: 1.6, 'huyen-thoai': 0.35, 'than-thoai': 0.08 };
