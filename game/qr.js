// Mã QR tự sinh (không gọi dịch vụ ngoài), dùng cho thẻ khoe (the-share.js): chế độ byte (UTF-8), mức sửa lỗi M (khoảng
// 15%), phiên bản 1 tới 10 (tới 213 byte, đủ cho link mời), chọn mặt nạ có điểm phạt thấp nhất theo chuẩn ISO/IEC 18004.
// Cách làm theo thư viện QR Code generator của Project Nayuki (MIT), rút gọn cho đúng một chế độ và một mức sửa lỗi.
// taoQR(chu) -> { n, o }: n là số ô mỗi cạnh, o là Uint8Array n x n (1 = ô tối, hàng trước), chưa có lề; vẽ thì chừa lề
// ít nhất 4 ô trắng (chuẩn), tối thiểu 2 ô vẫn đọc được bằng camera điện thoại.

const SUA_LOI = [10, 16, 26, 18, 24, 16, 18, 22, 22, 26]; // số mã sửa lỗi mỗi khối, mức M, phiên bản 1-10
const SO_KHOI = [1, 1, 1, 2, 2, 4, 4, 4, 5, 5]; // số khối, mức M
const MUC_M = 0; // bit của mức sửa lỗi M trong chuỗi định dạng

const bit = (x, i) => ((x >>> i) & 1) !== 0;

// số ô chứa mã (dữ liệu và sửa lỗi) của một phiên bản
function soOMa(v) {
  let r = (16 * v + 128) * v + 64;
  if (v >= 2) {
    const a = Math.floor(v / 7) + 2;
    r -= (25 * a - 10) * a - 55;
    if (v >= 7) r -= 36;
  }
  return r;
}
const soMaDuLieu = (v) => Math.floor(soOMa(v) / 8) - SUA_LOI[v - 1] * SO_KHOI[v - 1];

// Reed-Solomon trên GF(2^8), đa thức 0x11D
function nhan(x, y) {
  let z = 0;
  for (let i = 7; i >= 0; i--) {
    z = (z << 1) ^ ((z >>> 7) * 0x11d);
    z ^= ((y >>> i) & 1) * x;
  }
  return z;
}
function daThucSinh(bac) {
  const r = new Array(bac).fill(0);
  r[bac - 1] = 1;
  let goc = 1;
  for (let i = 0; i < bac; i++) {
    for (let j = 0; j < r.length; j++) {
      r[j] = nhan(r[j], goc);
      if (j + 1 < r.length) r[j] ^= r[j + 1];
    }
    goc = nhan(goc, 2);
  }
  return r;
}
function phanDu(duLieu, chia) {
  const r = chia.map(() => 0);
  for (const b of duLieu) {
    const f = b ^ r.shift();
    r.push(0);
    chia.forEach((c, i) => { r[i] ^= nhan(c, f); });
  }
  return r;
}

// tâm các ô căn chỉnh (alignment) theo hàng và cột
function viTriCanChinh(v, n) {
  if (v === 1) return [];
  const a = Math.floor(v / 7) + 2;
  const buoc = Math.ceil((v * 4 + 4) / (a * 2 - 2)) * 2;
  const r = [6];
  for (let p = n - 7; r.length < a; p -= buoc) r.splice(1, 0, p);
  return r;
}

const MAT_NA = [
  (x, y) => (x + y) % 2 === 0,
  (x, y) => y % 2 === 0,
  (x) => x % 3 === 0,
  (x, y) => (x + y) % 3 === 0,
  (x, y) => (Math.floor(x / 3) + Math.floor(y / 2)) % 2 === 0,
  (x, y) => ((x * y) % 2) + ((x * y) % 3) === 0,
  (x, y) => (((x * y) % 2) + ((x * y) % 3)) % 2 === 0,
  (x, y) => (((x + y) % 2) + ((x * y) % 3)) % 2 === 0,
];
const GIONG_DINH_VI = [1, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0]; // mẫu 1:1:3:1:1 kèm 4 ô trắng (luật N3)

// điểm phạt của ma trận (luật N1 tới N4 của chuẩn): càng thấp càng dễ đọc
function diemPhat(o, n) {
  let p = 0;
  const lay = (x, y) => o[y * n + x];
  for (let doc = 0; doc < 2; doc++) {
    for (let a = 0; a < n; a++) {
      let chay = 0;
      let mau = -1;
      for (let b = 0; b < n; b++) {
        const v = doc ? lay(a, b) : lay(b, a);
        if (v === mau) chay++;
        else {
          if (chay >= 5) p += chay - 2;
          mau = v;
          chay = 1;
        }
      }
      if (chay >= 5) p += chay - 2;
      for (let b = 0; b + 10 < n; b++) {
        let xuoi = true;
        let nguoc = true;
        for (let i = 0; i < 11; i++) {
          const v = doc ? lay(a, b + i) : lay(b + i, a);
          if (v !== GIONG_DINH_VI[i]) xuoi = false;
          if (v !== GIONG_DINH_VI[10 - i]) nguoc = false;
        }
        p += (xuoi ? 40 : 0) + (nguoc ? 40 : 0);
      }
    }
  }
  for (let y = 0; y + 1 < n; y++) {
    for (let x = 0; x + 1 < n; x++) {
      const v = lay(x, y);
      if (v === lay(x + 1, y) && v === lay(x, y + 1) && v === lay(x + 1, y + 1)) p += 3;
    }
  }
  let toi = 0;
  for (const v of o) toi += v;
  p += Math.floor(Math.abs(toi * 20 - n * n * 10) / (n * n)) * 10;
  return p;
}

export function taoQR(chu) {
  const bytes = [...new TextEncoder().encode(chu)];
  let v = 1;
  while (v <= 10 && 4 + (v < 10 ? 8 : 16) + bytes.length * 8 > soMaDuLieu(v) * 8) v++;
  if (v > 10) throw new Error('Chữ quá dài cho mã QR (tối đa 213 byte)');
  const n = v * 4 + 17;

  // chuỗi bit: chế độ byte 0100, số byte, dữ liệu, kết thúc, đệm 0xEC 0x11
  const bits = [];
  const them = (x, dai) => { for (let i = dai - 1; i >= 0; i--) bits.push((x >>> i) & 1); };
  them(4, 4);
  them(bytes.length, v < 10 ? 8 : 16);
  for (const b of bytes) them(b, 8);
  const sucChua = soMaDuLieu(v) * 8;
  them(0, Math.min(4, sucChua - bits.length));
  them(0, (8 - (bits.length % 8)) % 8);
  for (let dem = 0xec; bits.length < sucChua; dem ^= 0xec ^ 0x11) them(dem, 8);
  const duLieu = [];
  for (let i = 0; i < bits.length; i += 8) duLieu.push(bits.slice(i, i + 8).reduce((s, b) => (s << 1) | b, 0));

  // chia khối, thêm mã sửa lỗi, xen kẽ các khối
  const soKhoi = SO_KHOI[v - 1];
  const dai = SUA_LOI[v - 1];
  const tong = Math.floor(soOMa(v) / 8);
  const soKhoiNgan = soKhoi - (tong % soKhoi);
  const daiNgan = Math.floor(tong / soKhoi);
  const chia = daThucSinh(dai);
  const khoi = [];
  for (let i = 0, k = 0; i < soKhoi; i++) {
    const d = duLieu.slice(k, k + daiNgan - dai + (i < soKhoiNgan ? 0 : 1));
    k += d.length;
    const ecc = phanDu(d, chia);
    if (i < soKhoiNgan) d.push(0);
    khoi.push(d.concat(ecc));
  }
  const ma = [];
  for (let i = 0; i < khoi[0].length; i++) {
    khoi.forEach((b, j) => { if (i !== daiNgan - dai || j >= soKhoiNgan) ma.push(b[i]); });
  }

  // vùng chức năng: vạch đếm, ô định vị, ô căn chỉnh, chỗ chuỗi định dạng và phiên bản
  const goc = new Uint8Array(n * n);
  const chuc = new Uint8Array(n * n);
  const dat = (t, x, y, toi) => { t[y * n + x] = toi ? 1 : 0; chuc[y * n + x] = 1; };
  for (let i = 0; i < n; i++) {
    dat(goc, 6, i, i % 2 === 0);
    dat(goc, i, 6, i % 2 === 0);
  }
  for (const [cx, cy] of [[3, 3], [n - 4, 3], [3, n - 4]]) {
    for (let dy = -4; dy <= 4; dy++) {
      for (let dx = -4; dx <= 4; dx++) {
        const x = cx + dx;
        const y = cy + dy;
        if (x < 0 || y < 0 || x >= n || y >= n) continue;
        const d = Math.max(Math.abs(dx), Math.abs(dy));
        dat(goc, x, y, d !== 2 && d !== 4);
      }
    }
  }
  const cc = viTriCanChinh(v, n);
  cc.forEach((a, i) => cc.forEach((b, j) => {
    if ((i === 0 && j === 0) || (i === 0 && j === cc.length - 1) || (i === cc.length - 1 && j === 0)) return;
    for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) dat(goc, a + dx, b + dy, Math.max(Math.abs(dx), Math.abs(dy)) !== 1);
  }));
  const datDinhDang = (t, matNa) => {
    const d = (MUC_M << 3) | matNa;
    let r = d;
    for (let i = 0; i < 10; i++) r = (r << 1) ^ ((r >>> 9) * 0x537);
    const b = ((d << 10) | r) ^ 0x5412;
    for (let i = 0; i <= 5; i++) dat(t, 8, i, bit(b, i));
    dat(t, 8, 7, bit(b, 6));
    dat(t, 8, 8, bit(b, 7));
    dat(t, 7, 8, bit(b, 8));
    for (let i = 9; i < 15; i++) dat(t, 14 - i, 8, bit(b, i));
    for (let i = 0; i < 8; i++) dat(t, n - 1 - i, 8, bit(b, i));
    for (let i = 8; i < 15; i++) dat(t, 8, n - 15 + i, bit(b, i));
    dat(t, 8, n - 8, true);
  };
  datDinhDang(goc, 0); // giữ chỗ trước khi đặt dữ liệu
  if (v >= 7) {
    let r = v;
    for (let i = 0; i < 12; i++) r = (r << 1) ^ ((r >>> 11) * 0x1f25);
    const b = (v << 12) | r;
    for (let i = 0; i < 18; i++) {
      const a = n - 11 + (i % 3);
      const c = Math.floor(i / 3);
      dat(goc, a, c, bit(b, i));
      dat(goc, c, a, bit(b, i));
    }
  }

  // đặt dữ liệu theo đường dích dắc hai cột, từ góc dưới phải đi lên rồi đi xuống
  let i = 0;
  for (let phai = n - 1; phai >= 1; phai -= 2) {
    if (phai === 6) phai = 5;
    for (let doc = 0; doc < n; doc++) {
      for (let j = 0; j < 2; j++) {
        const x = phai - j;
        const y = ((phai + 1) & 2) === 0 ? n - 1 - doc : doc;
        if (!chuc[y * n + x] && i < ma.length * 8) {
          goc[y * n + x] = bit(ma[i >>> 3], 7 - (i & 7)) ? 1 : 0;
          i++;
        }
      }
    }
  }

  // thử 8 mặt nạ, giữ cái có điểm phạt thấp nhất
  let tot = null;
  for (let m = 0; m < 8; m++) {
    const t = goc.slice();
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (!chuc[y * n + x] && MAT_NA[m](x, y)) t[y * n + x] ^= 1;
    datDinhDang(t, m);
    const p = diemPhat(t, n);
    if (!tot || p < tot.p) tot = { p, o: t };
  }
  return { n, o: tot.o };
}
