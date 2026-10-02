// Lọc chat và tên người chơi khác (choi-chung/README.md, mục Chat): chạy ở máy gửi (báo ngay) và máy nhận (không tin máy
// gửi). Dữ liệu là `tuCam` của choi-chung/du-lieu.json:
//   coDau    từ, cụm từ tục đúng chính tả: so trên bản còn dấu (chữ thường, NFC);
//   khongDau viết tắt và cụm mà bỏ dấu không trùng từ thường: so trên bản bỏ dấu (đ thành d, chữ số giống chữ thành chữ);
//   chanTu   từ rủ ra ngoài (zalo, inbox...): cả tin không gửi được, như link và số điện thoại.
// So theo từ nguyên vẹn (hoặc cụm từ liền nhau), không so chuỗi con, để "lon bia", "chim cu", "cá đù" không bị che.
// Chữ cái đứng lẻ liền nhau (đ.ị.t, l ồ n) được ghép lại trước khi so; chữ lặp (lồnnn) được gộp.

const boDau = (s) => s.normalize('NFD').replace(/\p{M}/gu, '').replace(/đ/g, 'd').normalize('NFC');
const gopLap = (s) => s.replace(/(.)\1+/gu, '$1');
const GIONG_CHU = { 0: 'o', 1: 'i', 3: 'e', 4: 'a', 5: 's', 7: 't', '@': 'a', $: 's' };
const doiGiong = (s) => s.replace(/[0134578@$]/g, (c) => GIONG_CHU[c] ?? c);
const LINK = /(https?:\/\/|www\.|\b[a-z0-9-]{2,}\.(com|vn|net|org|io|me|ly|gg|xyz|info|link|app|site|online|shop)\b)/i;
const SO_DIEN_THOAI = /(?:\d[\s.\-_]*){9,}/;

// Từ trong câu: chuỗi chữ, số (và @, $ hay dùng thay chữ), kèm vị trí để che đúng chỗ.
function tachTu(chu) {
  const ds = [];
  for (const m of chu.matchAll(/[\p{L}\p{N}@$]+/gu)) {
    const a = m[0].toLowerCase();
    ds.push({ dau: m.index, cuoi: m.index + m[0].length, a, b: doiGiong(boDau(a)) });
  }
  // chữ cái lẻ liền nhau (đ.ị.t, l ồ n): thêm một từ ghép phủ cả dãy
  const ghep = [];
  for (let i = 0; i < ds.length;) {
    let j = i;
    while (j < ds.length && [...ds[j].a].length === 1) j++;
    if (j - i >= 2) {
      const a = ds.slice(i, j).map((t) => t.a).join('');
      ghep.push({ dau: ds[i].dau, cuoi: ds[j - 1].cuoi, a, b: doiGiong(boDau(a)) });
    }
    i = Math.max(j, i + 1);
  }
  return { ds, ghep };
}

export function taoLocChat(tuCam = {}) {
  const tach = (cum, chuan) => cum.map((c) => chuan(c.normalize('NFC').toLowerCase()).split(/\s+/).filter(Boolean)).filter((x) => x.length);
  const coDau = tach(tuCam.coDau || [], (s) => s);
  // mục trong danh sách giữ nguyên (không gộp chữ lặp: "cmm" gộp thành "cm" sẽ che nhầm "32 cm"); từ trong câu thì so cả
  // bản gốc lẫn bản đã gộp chữ lặp ("lồnnn", "vlll")
  const khongDau = tach(tuCam.khongDau || [], (s) => doiGiong(boDau(s)));
  const chanTu = new Set((tuCam.chanTu || []).map((s) => boDau(s.toLowerCase())));
  const khop = (ds, i, cum, truong) => cum.every((w, k) => {
    const t = ds[i + k];
    if (!t) return false;
    return truong === 'a' ? t.a === w || gopLap(t.a) === w : t.b === w || gopLap(t.b) === w;
  });

  // { chu: câu đã che, che: số chỗ bị che, chan: null | 'link' | 'so' | 'ngoai' }
  function loc(vao, dai = 80) {
    const chu = String(vao ?? '').normalize('NFKC').replace(/\s+/g, ' ').trim().slice(0, dai);
    if (LINK.test(chu)) return { chu, che: 0, chan: 'link' };
    if (SO_DIEN_THOAI.test(chu)) return { chu, che: 0, chan: 'so' };
    const { ds, ghep } = tachTu(chu);
    if (ds.some((t) => chanTu.has(boDau(t.a))) || chanTu.has(boDau(chu.toLowerCase().replace(/\s+/g, '')))) return { chu, che: 0, chan: 'ngoai' };
    const cheDoan = [];
    for (let i = 0; i < ds.length; i++) {
      for (const cum of coDau) if (khop(ds, i, cum, 'a')) cheDoan.push([ds[i].dau, ds[i + cum.length - 1].cuoi]);
      for (const cum of khongDau) if (khop(ds, i, cum, 'b')) cheDoan.push([ds[i].dau, ds[i + cum.length - 1].cuoi]);
    }
    for (const t of ghep) {
      if (coDau.some((c) => c.length === 1 && (t.a === c[0] || gopLap(t.a) === c[0])) || khongDau.some((c) => c.length === 1 && (t.b === c[0] || gopLap(t.b) === c[0]))) cheDoan.push([t.dau, t.cuoi]);
    }
    if (!cheDoan.length) return { chu, che: 0, chan: null };
    // gộp các đoạn chồng nhau (một từ khớp cả hai danh sách, từ nằm trong cụm) rồi che từ phải sang trái để vị trí (đơn vị
    // UTF-16 của matchAll) không lệch
    cheDoan.sort((x, y) => x[0] - y[0]);
    const gop = [];
    for (const [a, b] of cheDoan) {
      const cuoi = gop[gop.length - 1];
      if (cuoi && a <= cuoi[1]) cuoi[1] = Math.max(cuoi[1], b);
      else gop.push([a, b]);
    }
    let ra = chu;
    for (let i = gop.length - 1; i >= 0; i--) {
      const [a, b] = gop[i];
      ra = ra.slice(0, a) + '*'.repeat(Math.max(3, [...ra.slice(a, b)].length)) + ra.slice(b);
    }
    return { chu: ra, che: gop.length, chan: null };
  }
  return { loc };
}
