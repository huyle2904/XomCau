// Lịch lễ đọc ngày dương đã quy đổi từ lịch âm Việt Nam trong dữ liệu, không tính âm lịch trên máy người chơi.
// Ngày lễ đổi lúc nửa đêm Việt Nam; ngayThu chỉ đổi ngày kiểm tra, không đổi thời gian các sự kiện ngắn.
const NGAY_MS = 86400000;

export function taoLichLe(D, { bayGio = Date.now, ngayThu = null } = {}) {
  const lech = (D.muiGio - D.gioDoi) * 3600000;
  const ngay = (t = bayGio()) => ngayThu || new Date(t + lech).toISOString().slice(0, 10);
  const le = (n = ngay()) => D.ds.find((l) => l.lich.some(([dau, cuoi]) => n >= dau && n <= cuoi)) || null;
  const dangLe = (id, dip = null, n = ngay()) => {
    const l = le(n);
    return l?.id === id && (!dip || l.dip?.[dip]?.includes(n));
  };
  const thu = (n = ngay()) => new Date(`${n}T00:00:00Z`).getUTCDay();
  // Tuần bắt đầu thứ Hai; chia theo ngày UTC của khoá ngày làng, không theo múi giờ hệ điều hành.
  const tuan = (n = ngay()) => {
    const t = Date.parse(`${n}T00:00:00Z`) / NGAY_MS;
    return Math.floor((t + 3) / 7);
  };
  return { ngay, le, dangLe, thu, tuan };
}

// "1,5" kiểu Việt cho hệ số giá trên GUI và loa
export const heSoChu = (h) => String(h).replace('.', ',');

// Chợ phiên chọn nhóm bằng tuần, mọi người thấy cùng giá; không thay bảng giá thường của NPC khác.
export function phienCho(lich, cauHinh, n = lich.ngay()) {
  if (!cauHinh?.thu.includes(lich.thu(n))) return null;
  const nhom = cauHinh.nhom[(((lich.tuan(n) % cauHinh.nhom.length) + cauHinh.nhom.length) % cauHinh.nhom.length)];
  return { ...nhom, heSo: cauHinh.heSo, ngay: n };
}
