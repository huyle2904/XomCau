// TRANG CHẠY THỬ MAP Xóm Câu: đi bộ trên map rộng, va chạm đa giác, A* lưới 16 px, camera cover kẹp mép,
// vật cao mờ khi đi sau, cổng chuyển map, quăng phao ở chỗ câu, lớp gỡ lỗi. API tự động hoá: window.xomMap.
// Phần 1 là hàm thuần (không đụng DOM/Pixi, thử được bằng bun); phần 2 là trang.

// ====================== PHẦN 1: HÀM THUẦN ======================

export const TOC_DO = 135; // px/giây
export const O_LUOI = 16; // cỡ ô lưới tìm đường
export const KHUNG_GOC = { rong: 1672, cao: 941 }; // mặc định 100% thấy ít nhất cỡ này của thế giới
export const kep = (v, a, b) => Math.max(a, Math.min(b, v));

// Điểm trong đa giác (quy tắc chẵn lẻ), poly = [[x, y], ...].
export function trongDaGiac(x, y, poly) {
  let trong = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i];
    const [xj, yj] = poly[j];
    if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) trong = !trong;
  }
  return trong;
}

// Vùng = đa giác `ngoai` trừ các đa giác `lo`.
export function trongVung(x, y, vung) {
  if (!trongDaGiac(x, y, vung.ngoai)) return false;
  for (const lo of vung.lo || []) if (trongDaGiac(x, y, lo)) return false;
  return true;
}

export const trongHop = (x, y, h) => x >= h[0] && x < h[2] && y >= h[1] && y < h[3]; // h = [x0, y0, x1, y1]
export const hopTuXYWH = (x, y, w, h) => [x, y, x + w, y + h];
export const giaoHop = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];

export function hopBaoDaGiac(poly) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const [x, y] of poly) {
    if (x < x0) x0 = x;
    if (x > x1) x1 = x;
    if (y < y0) y0 = y;
    if (y > y1) y1 = y;
  }
  return [x0, y0, x1 + 1e-6, y1 + 1e-6];
}

export function dienTichDaGiac(poly) {
  let s = 0;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) s += (poly[j][0] + poly[i][0]) * (poly[j][1] - poly[i][1]);
  return Math.abs(s) / 2;
}

// Bộ va chạm: diDuoc (hợp các vùng) trừ chan (đa giác hoặc hộp) trừ hộp chặn vật/NPC.
// `diem` kiểm một điểm; `chanDiDuoc` kiểm 5 điểm quanh chân (tâm, ±11 ngang, ±5 dọc).
export function taoVaCham({ diDuoc = [], chan = [], hop = [] }) {
  const vung = diDuoc.map((v) => ({ v, b: hopBaoDaGiac(v.ngoai) }));
  const cam = chan.map((c) => (c.hop ? { h: hopTuXYWH(...c.hop) } : { p: c.poly, b: hopBaoDaGiac(c.poly) }));
  const trongVungDiDuoc = (x, y) => vung.some((r) => trongHop(x, y, r.b) && trongVung(x, y, r.v));
  const diem = (x, y) => {
    if (!trongVungDiDuoc(x, y)) return false;
    for (const c of cam) if (c.h ? trongHop(x, y, c.h) : trongHop(x, y, c.b) && trongDaGiac(x, y, c.p)) return false;
    for (const h of hop) if (trongHop(x, y, h)) return false;
    return true;
  };
  const chanDiDuoc = (x, y) => diem(x, y) && diem(x - 11, y) && diem(x + 11, y) && diem(x, y - 5) && diem(x, y + 5);
  return { diem, chanDiDuoc, trongVungDiDuoc };
}

// Lưới thô: ô đi được khi chân đứng ở tâm ô đi được (nhớ kết quả).
export function taoLuoi(chanDiDuoc, rong, cao, o = O_LUOI) {
  const cot = Math.ceil(rong / o);
  const hang = Math.ceil(cao / o);
  const nho = new Uint8Array(cot * hang);
  const duoc = (c, r) => {
    if (c < 0 || r < 0 || c >= cot || r >= hang) return false;
    const i = r * cot + c;
    if (!nho[i]) nho[i] = chanDiDuoc(c * o + o / 2, r * o + o / 2) ? 1 : 2;
    return nho[i] === 1;
  };
  // ô đi được gần nhất theo vòng (Chebyshev), trong cùng vòng lấy ô sát điểm nhất
  const gan = (x, y, banMax = 24) => {
    const c0 = Math.floor(x / o);
    const r0 = Math.floor(y / o);
    for (let ban = 0; ban <= banMax; ban++) {
      let tot = null;
      let td = Infinity;
      for (let dr = -ban; dr <= ban; dr++) {
        for (let dc = -ban; dc <= ban; dc++) {
          if (Math.max(Math.abs(dc), Math.abs(dr)) !== ban || !duoc(c0 + dc, r0 + dr)) continue;
          const d = Math.hypot((c0 + dc) * o + o / 2 - x, (r0 + dr) * o + o / 2 - y);
          if (d < td) { td = d; tot = { c: c0 + dc, r: r0 + dr }; }
        }
      }
      if (tot) return tot;
    }
    return null;
  };
  const tam = (c, r) => ({ x: c * o + o / 2, y: r * o + o / 2 });
  return { o, cot, hang, duoc, gan, tam };
}

// Đi thẳng từ a tới b không chạm vật: lấy mẫu mỗi 4 px.
export function tamNhin(chanDiDuoc, ax, ay, bx, by) {
  const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) / 4));
  for (let i = 1; i <= n; i++) if (!chanDiDuoc(ax + ((bx - ax) * i) / n, ay + ((by - ay) * i) / n)) return false;
  return true;
}

// Đống nhị phân nhỏ cho A* (khoá lấy từ mảng f).
class Dong {
  constructor(f) { this.f = f; this.a = []; }
  get dai() { return this.a.length; }
  day(i) {
    const a = this.a, f = this.f;
    let k = a.push(i) - 1;
    while (k > 0) {
      const p = (k - 1) >> 1;
      if (f[a[p]] <= f[i]) break;
      a[k] = a[p];
      k = p;
    }
    a[k] = i;
  }
  lay() {
    const a = this.a, f = this.f;
    const dau = a[0];
    const cuoi = a.pop();
    if (a.length) {
      let k = 0;
      for (;;) {
        let c = 2 * k + 1;
        if (c >= a.length) break;
        if (c + 1 < a.length && f[a[c + 1]] < f[a[c]]) c++;
        if (f[a[c]] >= f[cuoi]) break;
        a[k] = a[c];
        k = c;
      }
      a[k] = cuoi;
    }
    return dau;
  }
}

const CAN = Math.SQRT2;
const LANG_GIENG = [[1, 0, 1], [-1, 0, 1], [0, 1, 1], [0, -1, 1], [1, 1, CAN], [-1, 1, CAN], [1, -1, CAN], [-1, -1, CAN]];

// Đường đi: null = không tới được; [] = đã ở sẵn đó; ngược lại danh sách điểm {x, y} đã làm thẳng.
export function timDuongTho(luoi, chanDiDuoc, ax, ay, bx, by) {
  const { o, cot, hang, duoc } = luoi;
  const dich = luoi.gan(bx, by);
  if (!dich) return null;
  let bat = { c: Math.floor(ax / o), r: Math.floor(ay / o) };
  if (!duoc(bat.c, bat.r)) bat = luoi.gan(ax, ay);
  if (!bat) return null;
  // điểm cuối: đúng chỗ bấm nếu đi được, không thì tâm ô
  const tamDich = luoi.tam(dich.c, dich.r);
  const diemDich = (truoc) => (chanDiDuoc(bx, by) && tamNhin(chanDiDuoc, truoc.x, truoc.y, bx, by) ? { x: bx, y: by } : tamDich);

  const n = cot * hang;
  const g = new Float32Array(n).fill(Infinity);
  const f = new Float32Array(n);
  const cha = new Int32Array(n).fill(-1);
  const dong = new Uint8Array(n);
  const hDich = (c, r) => {
    const dx = Math.abs(c - dich.c), dy = Math.abs(r - dich.r);
    return Math.max(dx, dy) + (CAN - 1) * Math.min(dx, dy);
  };
  const i0 = bat.r * cot + bat.c;
  const iD = dich.r * cot + dich.c;
  g[i0] = 0;
  f[i0] = hDich(bat.c, bat.r);
  const hang_ = new Dong(f);
  hang_.day(i0);
  while (hang_.dai) {
    const i = hang_.lay();
    if (dong[i]) continue;
    dong[i] = 1;
    if (i === iD) break;
    const c = i % cot, r = (i - c) / cot;
    for (const [dc, dr, gia] of LANG_GIENG) {
      const c2 = c + dc, r2 = r + dr;
      if (!duoc(c2, r2)) continue;
      if (dc && dr && !(duoc(c + dc, r) && duoc(c, r + dr))) continue; // không cắt góc
      const j = r2 * cot + c2;
      const gj = g[i] + gia;
      if (dong[j] || gj >= g[j]) continue;
      g[j] = gj;
      f[j] = gj + hDich(c2, r2);
      cha[j] = i;
      hang_.day(j);
    }
  }
  if (iD !== i0 && cha[iD] < 0) return null;
  const nut = [];
  for (let i = iD; i >= 0; i = cha[i]) {
    nut.push(luoi.tam(i % cot, (i - (i % cot)) / cot));
    if (i === i0) break;
  }
  nut.reverse();
  return lamThang(chanDiDuoc, { x: ax, y: ay }, nut, diemDich);
}

// Làm thẳng: từ chỗ đang đứng nhảy tới nút xa nhất còn nhìn thấy; điểm cuối thay bằng đúng chỗ bấm nếu được.
export function lamThang(chanDiDuoc, tu, nut, diemDich) {
  const ra = [];
  let cur = tu;
  let i = 0;
  while (i < nut.length) {
    let j = nut.length - 1;
    while (j > i && !tamNhin(chanDiDuoc, cur.x, cur.y, nut[j].x, nut[j].y)) j--;
    ra.push(nut[j]);
    cur = nut[j];
    i = j + 1;
  }
  const truoc = ra.length > 1 ? ra[ra.length - 2] : tu;
  ra[ra.length - 1] = diemDich(truoc);
  // đã đứng sát điểm cuối thì không cần đi
  if (ra.length === 1 && Math.hypot(ra[0].x - tu.x, ra[0].y - tu.y) < 0.5) return [];
  return ra;
}

// Một bước đi có trượt dọc tường: thử (dx,dy), rồi chỉ dx, rồi chỉ dy. null = kẹt hẳn.
export function buocTruot(chanDiDuoc, x, y, dx, dy) {
  if (chanDiDuoc(x + dx, y + dy)) return [x + dx, y + dy];
  if (dx && chanDiDuoc(x + dx, y)) return [x + dx, y];
  if (dy && chanDiDuoc(x, y + dy)) return [x, y + dy];
  return null;
}

export const huongTheo = (dx, dy) => (Math.abs(dx) > Math.abs(dy) ? (dx < 0 ? 'trai' : 'phai') : dy < 0 ? 'len' : 'xuong');

// ---- camera ----
export const heSoCoSo = (rongKhung, caoKhung) => Math.max(rongKhung / KHUNG_GOC.rong, caoKhung / KHUNG_GOC.cao);
export const doPhong = (nguoiDung, rongKhung, caoKhung, rongMap, caoMap) =>
  Math.max(nguoiDung * heSoCoSo(rongKhung, caoKhung), rongKhung / rongMap, caoKhung / caoMap);
// Tâm camera kẹp trong map; bản đồ hẹp hơn khung thì giữ giữa.
export function kepCamera(x, y, zoom, rongKhung, caoKhung, rongMap, caoMap) {
  const nuaR = rongKhung / zoom / 2;
  const nuaC = caoKhung / zoom / 2;
  return {
    x: nuaR * 2 >= rongMap ? rongMap / 2 : kep(x, nuaR, rongMap - nuaR),
    y: nuaC * 2 >= caoMap ? caoMap / 2 : kep(y, nuaC, caoMap - nuaC),
  };
}

// ---- quăng phao ----
const HUONG_VEC = { xuong: [0, 1], len: [0, -1], trai: [-1, 0], phai: [1, 0] };
// Điểm rơi: dọc `huong` từ chân 110-170 px, lệch ngang ±30; không trúng nước thì bớt dần tới 60 px. `ngam` = điểm bấm (tuỳ chọn).
export function diemRoiPhao(chan, huong, nuoc, rng, ngam = null) {
  const [hx, hy] = HUONG_VEC[huong];
  const [px, py] = [-hy, hx];
  let lech = (rng() * 2 - 1) * 30;
  let xa = 110 + rng() * 60;
  if (ngam) {
    const dx = ngam.x - chan.x, dy = ngam.y - chan.y;
    const doc = dx * hx + dy * hy;
    lech = kep(dx * px + dy * py, -30, 30);
    if (doc > 0) xa = kep(doc, 110, 170);
  }
  const trongNuoc = (x, y) => nuoc.some((n) => trongDaGiac(x, y, n.poly));
  for (const l of [lech, 0]) {
    for (let d = xa; d >= 60 - 1e-9; d -= 10) {
      const x = chan.x + hx * d + px * l;
      const y = chan.y + hy * d + py * l;
      if (trongNuoc(x, y)) return { x, y };
    }
  }
  return null;
}

export function taoNgauNhien(hat) {
  let a = hat >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ====================== PHẦN 2: TRANG ======================

const laTrinhDuyet = typeof document !== 'undefined';
const logLoi = [];
const ghiLoi = (m) => {
  logLoi.push(String(m));
  console.error('[xomMap]', m);
};
// API đặt ngay khi module chạy; hàm thật gắn vào sau khi dựng xong (trước đó là hàm rỗng)
const xomMap = { logLoi, san: null };

if (laTrinhDuyet) {
  window.xomMap = xomMap;
  window.addEventListener('error', (e) => {
    if (e.target && e.target !== window && e.target.tagName) ghiLoi(`tải lỗi: ${e.target.src || e.target.href}`);
    else ghiLoi(`${e.message} (${e.filename}:${e.lineno})`);
  }, true);
  window.addEventListener('unhandledrejection', (e) => ghiLoi(`promise: ${e.reason?.stack || e.reason}`));
  xomMap.san = khoiDong().catch((e) => {
    ghiLoi(`khởi động: ${e?.stack || e}`);
    throw e;
  });
}

async function khoiDong() {
  const { Application, Assets, Container, Graphics, Rectangle, Sprite, Texture, TextureSource } = await import('../vendor/pixi-8.21.0.min.js');
  // cảnh là pixel khối 2x2 px thế giới: mọi texture lấy mẫu nearest, không làm mịn (đặt trước khi tải bất kỳ ảnh nào)
  TextureSource.defaultOptions.scaleMode = 'nearest';
  const { MOC_THA_PHAO, NhanVat, taiRig } = await import('./rig-nhan-vat.js');

  // ---------- tham số ----------
  const query = new URLSearchParams(location.search);
  const CHAY_TAY = query.get('tay') === '1';
  const GOC = new URL(query.get('du-lieu') || '../../03-asset-xu-ly/map/', location.href).href.replace(/\/?$/, '/');
  const RIG = new URL('../../03-asset-xu-ly/nhan-vat/manh/rig.json', location.href).href;
  const KHOA_GOC_NHIN = 'xom-cau:map-goc-nhin';
  const BO_TAM = { toc: 'toc-ngan', ao: 'ao-ba-lo-trang', quan: 'quan-dui-xanh', dep: 'dep-lao-xanh', non: 'non-la' };
  const MAU_CO = 0x77c947;
  const $ = (s) => document.querySelector(s);
  const rng = taoNgauNhien(CHAY_TAY ? Number(query.get('seed') || 1) : (Math.random() * 2 ** 32) >>> 0);
  const ngauNhien = (a, b) => a + rng() * (b - a);

  // ---------- tải dữ liệu ----------
  const layJson = async (url) => {
    const r = await fetch(url);
    if (!r.ok) {
      ghiLoi(`${r.status} ${url}`);
      throw new Error(`${r.status} ${url}`);
    }
    return r.json();
  };
  // Assets.unload chạy bất đồng bộ và huỷ texture trong cache: tải lại cùng url phải đợi lần huỷ trước xong,
  // nếu không Assets.load trả về texture sắp bị huỷ (đi qua cổng rồi quay lại ngay).
  const dangHuy = new Map();
  const huyTex = (url) => {
    const p = Assets.unload(url).catch(() => {}).finally(() => {
      if (dangHuy.get(url) === p) dangHuy.delete(url);
    });
    dangHuy.set(url, p);
    return p;
  };
  const taiTex = async (url) => {
    await dangHuy.get(url);
    return Assets.load(url).catch((e) => {
      ghiLoi(`ảnh lỗi ${url}: ${e?.message || e}`);
      throw e;
    });
  };
  async function taiRigLai() {
    for (let i = 0; ; i++) {
      try {
        return await taiRig(RIG);
      } catch (e) {
        if (i >= 5) throw e;
        ghiLoi(`rig lỗi, thử lại ${i + 1}/6: ${e?.message || e}`);
        await new Promise((x) => setTimeout(x, 1000));
      }
    }
  }
  const [rig, atlas] = await Promise.all([taiRigLai(), layJson(`${GOC}vat/atlas.json`)]);
  const trangAtlas = await Promise.all(atlas.trang.map((t) => taiTex(`${GOC}vat/${t.anh}`)));
  const texVat = new Map();
  const layTexVat = (id) => {
    let t = texVat.get(id);
    if (!t) {
      const a = atlas.vat[id];
      t = new Texture({ source: trangAtlas[a.trang].source, frame: new Rectangle(a.khung.x, a.khung.y, a.khung.w, a.khung.h) });
      texVat.set(id, t);
    }
    return t;
  };
  // bộ nhớ GPU của rig: gom mọi ảnh được nhắc tới trong rig.json, tính một lần
  const gpuRig = (() => {
    const nguon = new Set();
    const di = (o) => {
      if (!o || typeof o !== 'object') return;
      for (const [k, v] of Object.entries(o)) {
        if (k === 'anh' && typeof v === 'string') {
          const s = rig.anh(v)?.source;
          if (s) nguon.add(s);
        } else di(v);
      }
    };
    di(rig);
    return [...nguon].reduce((s, x) => s + x.pixelWidth * x.pixelHeight * 4, 0);
  })();
  const gpuAtlas = trangAtlas.reduce((s, t) => s + t.source.pixelWidth * t.source.pixelHeight * 4, 0);
  const boNhoMap = new Map();
  const layMap = (id) => {
    if (!boNhoMap.has(id)) {
      const p = layJson(`${GOC}${id}.json`);
      p.catch(() => boNhoMap.delete(id));
      boNhoMap.set(id, p);
    }
    return boNhoMap.get(id);
  };

  // ---------- dựng cảnh ----------
  const app = new Application();
  await app.init({ resizeTo: window, background: '#77C947', antialias: false, roundPixels: true, resolution: Math.min(window.devicePixelRatio || 1, 2), autoDensity: true });
  $('#san').appendChild(app.canvas);
  if (CHAY_TAY) app.ticker.stop();

  const theGioi = new Container(); // mang camera (scale + position)
  const lopNen = new Container();
  const gopNuoc = new Graphics(); // gợn nước + sóng phao
  const gonSong = new Graphics();
  const lopY = new Container(); // xếp theo y
  lopY.sortableChildren = true;
  const lopGoLoi = new Container();
  lopGoLoi.visible = false;
  const diemChanGoLoi = new Graphics();
  theGioi.addChild(lopNen, gopNuoc, gonSong, lopY, lopGoLoi, diemChanGoLoi);
  app.stage.addChild(theGioi);

  const nv = new NhanVat(rig, rig.macDinh.nam);
  const phao = new Graphics();
  const day = new Graphics();
  const vongDem = new Graphics();
  phao.visible = false;
  vongDem.zIndex = 1e7;
  lopY.addChild(nv, phao, day, vongDem);
  veHinhPhao(phao);

  // ---------- trạng thái ----------
  const T = {
    M: null, // map đang chạy
    camX: 0, camY: 0, zoom: 1, rongKhung: 1, caoKhung: 1,
    goc: 100,
    duong: [], sauKhiToi: null,
    cau: { buoc: 'khong', t: 0, dich: null, bay: null, phaoGoc: null },
    songs: [],
    dem: { id: null, t: 0 },
    chuyen: null, // { pha: 'toi'|'tai'|'sang', t, cong }
    goLoi: false,
    thongBao: { t: 0 },
    tThuc: 0, fpsMuot: 60, khungDem: 0, tBatDauMap: 0,
  };
  const phimGiu = [];
  const PHIM = { ArrowUp: 'len', KeyW: 'len', ArrowDown: 'xuong', KeyS: 'xuong', ArrowLeft: 'trai', KeyA: 'trai', ArrowRight: 'phai', KeyD: 'phai' };
  const BUOC = { len: [0, -1], xuong: [0, 1], trai: [-1, 0], phai: [1, 0] };
  const doGoc = Number(localStorage.getItem(KHOA_GOC_NHIN));
  if (doGoc >= 75 && doGoc <= 200) T.goc = doGoc;

  // ---------- dựng / huỷ map ----------
  const manhThuHuy = [];
  function boTexManh(m) {
    if (!m.tex) return;
    m.sp.visible = false;
    m.sp.texture = Texture.EMPTY;
    m.tex = null;
    huyTex(m.url);
  }

  function tenTrangPhuc(tp) {
    const r = {};
    const bo = rig.huong.xuong.do;
    for (const o of Object.keys(BO_TAM)) {
      if (!(o in tp)) continue;
      r[o] = !tp[o] ? null : bo[o][tp[o]] ? tp[o] : bo[o][BO_TAM[o]] ? BO_TAM[o] : null;
    }
    return r;
  }

  function dungMap(def) {
    const rong = def.kichThuoc.w;
    const cao = def.kichThuoc.h;
    const M = { id: def.id, def, rong, cao, tiles: [], vats: [], npcs: [], bangs: [], hopVat: [], nghi: {}, cong: def.cong || [], daBao: new Set(), nuoc: [], choCau: [] };
    const mau = new Graphics().rect(0, 0, rong, cao).fill(MAU_CO);
    lopNen.addChild(mau);
    M.nenMau = mau;
    for (const d of def.nen || []) {
      const sp = new Sprite(Texture.EMPTY);
      sp.position.set(d.x, d.y);
      sp.visible = false;
      lopNen.addChild(sp);
      M.tiles.push({ d, sp, tex: null, dangTai: false, tAn: 0, url: `${GOC}${d.file}`, hop: hopTuXYWH(d.x, d.y, d.w, d.h) });
    }
    // vật + bảng: cùng một lớp
    const them = (id, x, y, lat, nhan) => {
      const a = atlas.vat[id];
      if (!a) {
        ghiLoi(`map ${def.id}: thiếu vật "${id}" trong atlas`);
        return;
      }
      const sp = new Sprite(layTexVat(id));
      sp.anchor.set(a.neo.x / a.khung.w, a.neo.y / a.khung.h);
      sp.position.set(x, y);
      if (lat) sp.scale.x = -1;
      sp.zIndex = y;
      lopY.addChild(sp);
      const x0 = lat ? x - (a.khung.w - a.neo.x) : x - a.neo.x;
      const tuongDoi = (r) => (lat ? hopTuXYWH(x - (r.x + r.w), y + r.y, r.w, r.h) : hopTuXYWH(x + r.x, y + r.y, r.w, r.h));
      const chans = (Array.isArray(a.chan) ? a.chan : a.chan ? [a.chan] : []).map(tuongDoi); // hộp đơn, mảng hộp hoặc null
      const v = { id, nhan, x, y, sp, a, ban: [x0, y - a.neo.y, x0 + a.khung.w, y - a.neo.y + a.khung.h], chans, mo: !!a.mo, alpha: 1 };
      v.vungMo = a.mo ? (a.vungMo ? tuongDoi(a.vungMo) : v.ban) : null;
      M.hopVat.push(...chans);
      M.vats.push(v);
      if (nhan) M.bangs.push(v);
    };
    for (const v of def.vat || []) them(v.id, v.x, v.y, !!v.lat);
    for (const b of def.bang || []) them(b.vat, b.x, b.y, !!b.lat, b.id);

    for (const n of def.npc || []) {
      const nguoi = new NhanVat(rig, tenTrangPhuc(n.tp || {}));
      nguoi.position.set(n.x, n.y);
      nguoi.datHuong(n.huong || 'xuong');
      nguoi.zIndex = n.y;
      lopY.addChild(nguoi);
      const nhan = document.createElement('div');
      nhan.className = 'nhan-npc vien-chu';
      nhan.textContent = n.ten || n.id;
      nhan.hidden = true;
      $('#nhan').appendChild(nhan);
      M.npcs.push({ id: n.id, x: n.x, y: n.y, nv: nguoi, nhan });
      M.hopVat.push([n.x - 14, n.y - 12, n.x + 14, n.y]);
    }
    for (const v of M.bangs) {
      const nhan = document.createElement('div');
      nhan.className = 'nhan-bang';
      nhan.textContent = v.nhan;
      nhan.hidden = true;
      $('#nhan').appendChild(nhan);
      v.nhanEl = nhan;
    }

    M.vaCham = taoVaCham({ diDuoc: def.diDuoc, chan: def.chan, hop: M.hopVat });
    M.luoi = taoLuoi(M.vaCham.chanDiDuoc, rong, cao);
    M.nuoc = (def.nuoc || []).map((n) => {
      const b = hopBaoDaGiac(n.poly);
      return { ...n, b, dt: dienTichDaGiac(n.poly), dtHop: (b[2] - b[0]) * (b[3] - b[1]) };
    });
    // chỗ đứng câu: các điểm đi được trong đa giác (lưới 8 px) để tìm chỗ gần điểm bấm
    M.choCau = (def.choCau || []).map((c) => {
      const b = hopBaoDaGiac(c.poly);
      const mau_ = [];
      let sx = 0, sy = 0, sn = 0;
      for (let y = b[1]; y <= b[3]; y += 8) {
        for (let x = b[0]; x <= b[2]; x += 8) {
          if (!trongDaGiac(x, y, c.poly)) continue;
          sx += x; sy += y; sn++;
          if (M.vaCham.chanDiDuoc(x, y)) mau_.push({ x, y });
        }
      }
      const tam = sn ? { x: sx / sn, y: sy / sn } : { x: (b[0] + b[2]) / 2, y: (b[1] + b[3]) / 2 };
      // điểm đi được gần tâm nhất làm "tâm đến được"
      let tamDuoc = null;
      for (const p of mau_) if (!tamDuoc || Math.hypot(p.x - tam.x, p.y - tam.y) < Math.hypot(tamDuoc.x - tam.x, tamDuoc.y - tam.y)) tamDuoc = p;
      return { ...c, mau: mau_, tam: tamDuoc || tam };
    });
    return M;
  }

  // `giu`: url mảnh nền map mới cũng dùng (nạp lại cùng map) -> chỉ bỏ sprite, không huỷ texture trong cache.
  function huyMap(M, giu = new Set()) {
    for (const m of M.tiles) {
      m.huy = true;
      if (giu.has(m.url)) m.tex = null;
      else boTexManh(m);
      m.sp.destroy();
    }
    M.nenMau.destroy();
    for (const v of M.vats) {
      v.sp.destroy();
      v.nhanEl?.remove();
    }
    for (const n of M.npcs) {
      n.nv.destroy({ children: true });
      n.nhan.remove();
    }
  }

  // Tải mảnh nền giao khung nhìn mở rộng; hủy mảnh đã ra ngoài quá 3 giây.
  function capNhatManh(M, dt, bao) {
    const k = kh();
    const mo = [k.trai - bao, k.tren - bao, k.phai + bao, k.duoi + bao];
    for (const m of M.tiles) {
      if (giaoHop(m.hop, mo)) {
        m.tAn = 0;
        if (!m.tex && !m.dangTai) {
          m.dangTai = true;
          m.hua = taiTex(m.url).then((t) => {
            m.dangTai = false;
            if (m.huy) {
              if (!T.M?.tiles.some((x) => x.url === m.url)) huyTex(m.url);
              return;
            }
            m.tex = t;
            m.sp.texture = t;
            m.sp.width = m.d.w;
            m.sp.height = m.d.h;
          }, () => { m.dangTai = false; m.loi = true; });
        }
      } else if (m.tex) {
        m.sp.visible = false;
        m.tAn += dt;
        if (m.tAn > 3) boTexManh(m);
        continue;
      }
      m.sp.visible = !!m.tex && giaoHop(m.hop, [k.trai, k.tren, k.phai, k.duoi]);
    }
  }

  // Đặt map mới làm map hiện tại (đã tải JSON). `vao` = chỗ xuất hiện; `congNghi` = id cổng nghỉ.
  async function napMap(id, vao, congNghi) {
    const def = await layMap(id);
    const cu = T.M;
    const M = dungMap(def);
    T.M = M;
    if (cu) huyMap(cu, new Set(M.tiles.map((m) => m.url)));
    T.duong = [];
    T.sauKhiToi = null;
    huyCau();
    T.dem = { id: null, t: 0 };
    T.songs.length = 0;
    T.tBatDauMap = performance.now();
    T.khungDem = 0;
    const sp = vao || def.spawn || { x: def.kichThuoc.w / 2, y: def.kichThuoc.h / 2 };
    datViTri(sp.x, sp.y, sp.huong || 'xuong');
    if (congNghi && M.cong.some((c) => c.id === congNghi)) M.nghi[congNghi] = { ra: 0 };
    $('#ten-map').textContent = def.ten || def.id;
    $('#bang-dang-lam').hidden = def.trangThai !== 'pending';
    if (T.goLoi) dungGoLoi();
    // đợi mảnh nền trong khung đầu tiên
    capNhatManh(M, 0, def.taiNguyen?.baoTruoc ?? 400);
    await Promise.all(M.tiles.filter((m) => m.hua).map((m) => m.hua));
    capNhatManh(M, 0, def.taiNguyen?.baoTruoc ?? 400);
    const url = new URL(location.href);
    url.searchParams.set('map', id);
    history.replaceState(null, '', url);
    return M;
  }

  // ---------- camera ----------
  function tinhKhung() {
    T.rongKhung = app.screen.width;
    T.caoKhung = app.screen.height;
  }
  function kh() {
    const nuaR = T.rongKhung / T.zoom / 2;
    const nuaC = T.caoKhung / T.zoom / 2;
    return { trai: T.camX - nuaR, phai: T.camX + nuaR, tren: T.camY - nuaC, duoi: T.camY + nuaC };
  }
  function datCamera() {
    tinhKhung();
    const M = T.M;
    T.zoom = doPhong(T.goc / 100, T.rongKhung, T.caoKhung, M.rong, M.cao);
    const c = kepCamera(nv.x, nv.y - 40, T.zoom, T.rongKhung, T.caoKhung, M.rong, M.cao);
    T.camX = c.x;
    T.camY = c.y;
    theGioi.scale.set(T.zoom);
    theGioi.position.set(Math.round(T.rongKhung / 2 - T.camX * T.zoom), Math.round(T.caoKhung / 2 - T.camY * T.zoom));
  }

  // ---------- đi lại ----------
  const chanDiDuoc = (x, y) => T.M.vaCham.chanDiDuoc(x, y);
  function datViTri(x, y, huong) {
    const M = T.M;
    let px = x, py = y;
    if (!M.vaCham.chanDiDuoc(x, y)) {
      const o = M.luoi.gan(x, y);
      if (o) {
        const t = M.luoi.tam(o.c, o.r);
        px = t.x;
        py = t.y;
      }
    }
    nv.position.set(px, py);
    nv.zIndex = py;
    if (huong) nv.datHuong(huong);
    T.duong = [];
    T.sauKhiToi = null;
    huyCau();
    nv.batDau('dung');
    if (T.rongKhung > 1) datCamera();
  }

  function timDuong(ax, ay, bx, by) {
    return timDuongTho(T.M.luoi, chanDiDuoc, ax, ay, bx, by) || [];
  }

  function diToiDiem(x, y, xong = null) {
    const d = timDuongTho(T.M.luoi, chanDiDuoc, nv.x, nv.y, x, y);
    if (!d) {
      thongBao('Không đi tới được chỗ đó');
      return false;
    }
    T.duong = d;
    T.sauKhiToi = xong;
    if (!d.length && xong) {
      T.sauKhiToi = null;
      xong();
    }
    return true;
  }

  // Bấm chạm tại toạ độ thế giới: mặt nước thì ra chỗ câu gần nhất rồi quăng, không thì đi tới.
  function diToi(x, y) {
    if (T.chuyen || !T.M) return;
    huyCau();
    const M = T.M;
    const tren_nuoc = M.nuoc.some((n) => trongDaGiac(x, y, n.poly)) && !M.vaCham.trongVungDiDuoc(x, y);
    if (!tren_nuoc) {
      diToiDiem(x, y);
      return;
    }
    let tot = null;
    for (const c of M.choCau) {
      for (const p of c.mau) {
        const d = Math.hypot(p.x - x, p.y - y);
        if (!tot || d < tot.d) tot = { p, c, d };
      }
    }
    if (!tot) {
      thongBao('Không có chỗ câu ở gần');
      return;
    }
    diToiDiem(tot.p.x, tot.p.y, () => quang({ x, y }));
  }

  function diChuyen(h) {
    const M = T.M;
    const co = phimGiu.filter((c) => PHIM[c]);
    if (co.length) {
      let dx = 0, dy = 0;
      for (const c of new Set(co.map((k) => PHIM[k]))) {
        dx += BUOC[c][0];
        dy += BUOC[c][1];
      }
      if (T.cau.buoc !== 'khong') huyCau();
      T.duong = [];
      T.sauKhiToi = null;
      if (dx || dy) {
        const d = Math.hypot(dx, dy);
        // quay mặt theo phím bấm sau cùng (còn đóng góp vào hướng đi)
        for (let i = co.length - 1; i >= 0; i--) {
          const hg = PHIM[co[i]];
          if ((BUOC[hg][0] && Math.sign(dx) === BUOC[hg][0]) || (BUOC[hg][1] && Math.sign(dy) === BUOC[hg][1])) {
            nv.datHuong(hg);
            break;
          }
        }
        const b = buocTruot(M.vaCham.chanDiDuoc, nv.x, nv.y, (dx / d) * TOC_DO * h, (dy / d) * TOC_DO * h);
        if (b) nv.position.set(b[0], b[1]);
        nv.batDau(b ? 'di' : 'dung');
        return;
      }
    }
    if (T.duong.length) {
      let conLai = TOC_DO * h;
      while (conLai > 1e-6 && T.duong.length) {
        const q = T.duong[0];
        const dx = q.x - nv.x, dy = q.y - nv.y;
        const d = Math.hypot(dx, dy);
        if (d <= conLai) {
          nv.position.set(q.x, q.y);
          conLai -= d;
          T.duong.shift();
        } else {
          nv.datHuong(huongTheo(dx, dy));
          const b = buocTruot(M.vaCham.chanDiDuoc, nv.x, nv.y, (dx / d) * conLai, (dy / d) * conLai);
          if (!b) {
            T.duong = []; // kẹt
            T.sauKhiToi = null;
            break;
          }
          nv.position.set(b[0], b[1]);
          conLai = 0;
        }
      }
      if (T.duong.length) nv.batDau('di');
      else {
        nv.batDau('dung');
        const lam = T.sauKhiToi;
        T.sauKhiToi = null;
        if (lam) lam();
      }
      return;
    }
    if (nv.trangThai === 'di') nv.batDau('dung');
  }

  // ---------- cổng ----------
  function capNhatCong(h) {
    const M = T.M;
    const bao = M.def.taiNguyen?.baoTruoc ?? 400;
    let dangTrong = null;
    let dongTrong = null;
    for (const cg of M.cong) {
      const v = cg.vung;
      const hop = hopTuXYWH(v.x, v.y, v.w, v.h);
      const trong = trongHop(nv.x, nv.y, hop);
      const gan = Math.hypot(Math.max(hop[0] - nv.x, 0, nv.x - hop[2]), Math.max(hop[1] - nv.y, 0, nv.y - hop[3])) <= bao;
      if (gan && cg.trangThai === 'mo' && cg.den?.[0] && !M.daBao.has(cg.id)) {
        M.daBao.add(cg.id);
        layMap(cg.den[0].map).catch(() => {});
      }
      const nghi = M.nghi[cg.id];
      if (nghi) {
        if (trong) nghi.ra = 0;
        else if ((nghi.ra += h) >= 0.5) delete M.nghi[cg.id];
        continue;
      }
      if (trong && cg.trangThai === 'dong-tam') {
        // cổng chưa mở (vd. bến đò sang Ven Biển): báo một lần mỗi lần bước vào, không đếm giờ
        if (M.congDong !== cg.id) thongBao(cg.nhan || 'Chưa mở');
        dongTrong = cg.id;
        continue;
      }
      if (cg.trangThai !== 'mo' || !trong) continue;
      dangTrong = cg;
      if (T.dem.id !== cg.id) T.dem = { id: cg.id, t: 0 };
      T.dem.t += h;
      if (T.dem.t >= (cg.chamGiay ?? 0.35)) {
        batDauChuyen(cg);
        return;
      }
      break;
    }
    if (!dangTrong) T.dem = { id: null, t: 0 };
    M.congDong = dongTrong;
  }

  function batDauChuyen(cg) {
    T.chuyen = { pha: 'toi', t: 0, cong: cg };
    T.dem = { id: null, t: 0 };
    T.duong = [];
    T.sauKhiToi = null;
    huyCau();
    nv.batDau('dung');
  }

  function capNhatChuyen(h) {
    const c = T.chuyen;
    const phu = $('#phu');
    c.t += h;
    if (c.pha === 'toi') {
      phu.style.opacity = Math.min(1, c.t / 0.25);
      if (c.t >= 0.25) {
        c.pha = 'tai';
        const den = c.cong.den[0];
        layMap(den.map)
          .then(async (dich) => {
            const cd = (dich.cong || []).find((x) => x.id === den.cong);
            await napMap(den.map, cd?.spawn || dich.spawn, cd?.id);
          })
          .catch((e) => ghiLoi(`chuyển map: ${e?.message || e}`))
          .finally(() => {
            c.pha = 'sang';
            c.t = 0;
          });
      }
    } else if (c.pha === 'sang') {
      phu.style.opacity = Math.max(0, 1 - c.t / 0.25);
      if (c.t >= 0.25) {
        phu.style.opacity = 0;
        T.chuyen = null;
      }
    }
  }

  // ---------- quăng phao ----------
  function choCauDangDung() {
    return T.M.choCau.find((c) => trongDaGiac(nv.x, nv.y, c.poly)) || null;
  }
  function quang(ngam = null) {
    const c = choCauDangDung();
    if (!c) {
      thongBao('Đứng ở chỗ câu (cầu ao, bến) mới quăng được');
      return;
    }
    nv.datHuong(c.huong || 'xuong');
    const dich = diemRoiPhao({ x: nv.x, y: nv.y }, c.huong || 'xuong', T.M.def.nuoc || [], rng, ngam);
    if (!dich) {
      thongBao('Không có nước để quăng');
      return;
    }
    Object.assign(T.cau, { buoc: 'quang', t: 0, dich, bay: null, phaoGoc: null });
    nv.batDau('quang');
  }
  function huyCau() {
    const c = T.cau;
    if (c.buoc === 'khong') return;
    c.buoc = 'khong';
    c.bay = null;
    phao.visible = false;
    day.clear();
    if (nv.trangThai === 'quang' || nv.trangThai === 'cho') nv.batDau('dung');
  }
  function cau() {
    if (!T.M || T.chuyen) return;
    if (T.cau.buoc !== 'khong') {
      huyCau();
      return;
    }
    T.duong = [];
    T.sauKhiToi = null;
    quang();
  }
  const gonNuoc = (x, y, lon = 1) => T.songs.push({ x, y, t: 0, lon });

  function capNhatCau(dt) {
    const c = T.cau;
    if (c.buoc === 'khong') return;
    c.t += dt;
    if (c.buoc === 'quang') {
      if (!c.bay && c.t >= MOC_THA_PHAO) {
        c.bay = { tu: nv.ngonCan(lopY) || { x: nv.x, y: nv.y - 80 }, t: 0 };
        phao.visible = true;
      }
      if (c.bay) {
        c.bay.t += dt;
        const k = Math.min(1, c.bay.t / 0.5);
        phao.position.set(c.bay.tu.x + (c.dich.x - c.bay.tu.x) * k, c.bay.tu.y + (c.dich.y - c.bay.tu.y) * k - 70 * Math.sin(Math.PI * k));
        phao.zIndex = 1e6;
        if (k >= 1) {
          gonNuoc(c.dich.x, c.dich.y, 1.4);
          Object.assign(c, { buoc: 'cho', t: 0, phaoGoc: { ...c.dich } });
          nv.batDau('cho');
        }
      }
    } else if (c.buoc === 'cho') {
      phao.position.set(c.phaoGoc.x, c.phaoGoc.y + 0.8 * Math.sin(c.t * 2.2));
      phao.zIndex = c.phaoGoc.y;
    }
    veDay();
  }
  function veDay() {
    day.clear();
    const c = T.cau;
    if (!phao.visible) return;
    const ngon = nv.ngonCan(lopY);
    if (!ngon) return;
    const cuoi = { x: phao.x, y: phao.y - 3 };
    const giua = { x: (ngon.x + cuoi.x) / 2, y: (ngon.y + cuoi.y) / 2 + (c.buoc === 'cho' ? 16 : 10) };
    day.moveTo(ngon.x, ngon.y).quadraticCurveTo(giua.x, giua.y, cuoi.x, cuoi.y).stroke({ color: 0xfbf6e8, width: 1, alpha: 0.9 });
    day.zIndex = nv.huong === 'len' ? nv.y - 0.5 : nv.y + 0.5;
  }
  function veHinhPhao(g) {
    g.clear();
    g.circle(0, 0, 4.4).fill({ color: 0xffffff }).stroke({ color: 0x5e3f28, width: 1 });
    g.moveTo(-4.4, 0).arc(0, 0, 4.4, Math.PI, 0).closePath().fill({ color: 0xe8483c });
    g.circle(0, 0, 4.4).stroke({ color: 0x5e3f28, width: 1 });
    g.rect(-0.6, -8, 1.2, 4).fill({ color: 0x5e3f28 });
    g.circle(-1.6, -1.8, 1).fill({ color: 0xffffff, alpha: 0.85 });
  }

  // ---------- gợn nước và sóng phao ----------
  const SO_GON = 40;
  const gon = Array.from({ length: SO_GON }, () => ({ on: false, x: 0, y: 0, dai: 10, t: 0, tong: 2 }));
  let gonMap = null; // gợn thuộc map nào, đổi map thì xoá gợn cũ
  function veNuoc(dt) {
    const M = T.M;
    if (M !== gonMap) {
      gonMap = M;
      for (const s of gon) s.on = false;
      T.songs.length = 0;
    }
    const g = gopNuoc;
    g.clear();
    const k = kh();
    const khungHop = [k.trai, k.tren, k.phai, k.duoi];
    // số gợn theo diện tích nước đang trong khung
    let dtKhung = 0;
    for (const n of M.nuoc) {
      const x0 = Math.max(n.b[0], khungHop[0]), x1 = Math.min(n.b[2], khungHop[2]);
      const y0 = Math.max(n.b[1], khungHop[1]), y1 = Math.min(n.b[3], khungHop[3]);
      if (x1 > x0 && y1 > y0) dtKhung += (x1 - x0) * (y1 - y0) * (n.dt / n.dtHop);
    }
    const cho = Math.min(SO_GON, Math.round(dtKhung / 9000));
    let dang = 0;
    for (const s of gon) {
      if (!s.on) continue;
      s.t += dt;
      if (s.t >= s.tong) s.on = false;
      else dang++;
    }
    for (let lan = 0; lan < 2 && dang < cho; lan++) {
      const s = gon.find((q) => !q.on);
      if (!s) break;
      const n = M.nuoc[Math.floor(rng() * M.nuoc.length)];
      for (let thu = 0; thu < 6; thu++) {
        const x = ngauNhien(Math.max(n.b[0], khungHop[0]), Math.min(n.b[2], khungHop[2]));
        const y = ngauNhien(Math.max(n.b[1], khungHop[1]), Math.min(n.b[3], khungHop[3]));
        if (trongDaGiac(x, y, n.poly) && !M.vaCham.trongVungDiDuoc(x, y)) {
          Object.assign(s, { on: true, x, y, dai: ngauNhien(8, 14), t: 0, tong: ngauNhien(1.6, 2.6) });
          dang++;
          break;
        }
      }
    }
    for (const s of gon) {
      if (!s.on) continue;
      const kk = s.t / s.tong;
      const nay = Math.min(1, kk * 3.5); // nở nhanh rồi mờ
      const nua = (s.dai * (0.35 + 0.65 * nay)) / 2;
      g.moveTo(s.x - nua, s.y).lineTo(s.x + nua, s.y).stroke({ color: 0xffffff, width: 2, alpha: 0.85 * Math.sin(Math.PI * kk) });
    }
    // sóng loang của phao
    gonSong.clear();
    for (let i = T.songs.length - 1; i >= 0; i--) {
      const s = T.songs[i];
      s.t += dt;
      const kk = s.t / 0.9;
      if (kk >= 1) {
        T.songs.splice(i, 1);
        continue;
      }
      const r = (5 + 20 * kk) * s.lon;
      gonSong.ellipse(s.x, s.y + 2, r, r * 0.42).stroke({ color: 0xffffff, width: 1.2, alpha: 0.7 * (1 - kk) });
    }
  }

  // ---------- lớp gỡ lỗi ----------
  function dungGoLoi() {
    for (const c of lopGoLoi.removeChildren()) c.destroy();
    const M = T.M;
    const them = (g) => lopGoLoi.addChild(g);
    for (const v of M.def.diDuoc || []) {
      const g = new Graphics().poly(v.ngoai.flat()).fill({ color: 0x3fbf3f, alpha: 0.25 });
      for (const lo of v.lo || []) g.poly(lo.flat()).cut();
      them(g);
    }
    const chan = new Graphics();
    for (const c of M.def.chan || []) {
      if (c.hop) chan.rect(...c.hop);
      else chan.poly(c.poly.flat());
      chan.fill({ color: 0xe02828, alpha: 0.35 });
    }
    them(chan);
    const hv = new Graphics();
    for (const h of M.hopVat) hv.rect(h[0], h[1], h[2] - h[0], h[3] - h[1]).fill({ color: 0xa00000, alpha: 0.5 });
    them(hv);
    const nuoc = new Graphics();
    for (const n of M.def.nuoc || []) nuoc.poly(n.poly.flat()).fill({ color: 0x2a7ae0, alpha: 0.35 });
    them(nuoc);
    const cc = new Graphics();
    for (const c of M.def.choCau || []) cc.poly(c.poly.flat()).fill({ color: 0xf2c418, alpha: 0.5 });
    them(cc);
    const cg = new Graphics();
    for (const c of M.cong) cg.rect(c.vung.x, c.vung.y, c.vung.w, c.vung.h).fill({ color: 0x9b3fd8, alpha: 0.45 });
    them(cg);
  }
  function goLoi(bat) {
    T.goLoi = bat === undefined ? !T.goLoi : !!bat;
    lopGoLoi.visible = T.goLoi;
    diemChanGoLoi.visible = T.goLoi;
    $('#chu-giai').hidden = !T.goLoi;
    $('#nut-go-loi').classList.toggle('bat', T.goLoi);
    $('#fps').hidden = !(T.goLoi || query.get('fps') === '1');
    if (T.goLoi) dungGoLoi();
    else for (const c of lopGoLoi.removeChildren()) c.destroy();
  }

  // ---------- HUD ----------
  const el = { toa: $('#toa-do'), cau: $('#nut-cau'), fps: $('#fps'), tb: $('#thong-bao'), soGoc: $('#so-goc'), thanh: $('#thanh-goc') };
  const cacheHud = {};
  const datChu = (k, e, v) => {
    if (cacheHud[k] !== v) {
      cacheHud[k] = v;
      e.textContent = v;
    }
  };
  function thongBao(chu) {
    el.tb.textContent = chu;
    el.tb.hidden = false;
    T.thongBao.t = 2.2;
  }
  function datGocNhin(pt) {
    T.goc = kep(Math.round(pt / 5) * 5, 75, 200);
    el.thanh.value = T.goc;
    el.soGoc.textContent = `${T.goc}%`;
    try { localStorage.setItem(KHOA_GOC_NHIN, T.goc); } catch { /* không lưu được thì thôi */ }
    if (T.M) datCamera();
  }
  el.thanh.addEventListener('input', () => datGocNhin(Number(el.thanh.value)));
  el.thanh.addEventListener('change', () => el.thanh.blur());
  el.cau.addEventListener('mousedown', (e) => e.preventDefault());
  el.cau.addEventListener('click', () => cau());
  $('#nut-go-loi').addEventListener('mousedown', (e) => e.preventDefault());
  $('#nut-go-loi').addEventListener('click', () => goLoi());

  function capNhatHud(dt) {
    const M = T.M;
    datChu('toa', el.toa, `x ${Math.round(nv.x)} · y ${Math.round(nv.y)}`);
    const dung = !!choCauDangDung();
    const hien = !T.chuyen && (dung || T.cau.buoc !== 'khong');
    if (el.cau.hidden === hien) el.cau.hidden = !hien;
    const cat = T.cau.buoc !== 'khong';
    datChu('nut', el.cau, cat ? 'Cất cần' : 'Quăng');
    el.cau.classList.toggle('cat', cat);
    if (!el.fps.hidden) datChu('fps', el.fps, `${Math.round(T.fpsMuot)} fps · ${M.vats.filter((v) => v.sp.visible).length}/${M.vats.length} vật`);
    if (T.thongBao.t > 0 && (T.thongBao.t -= dt) <= 0) el.tb.hidden = true;
  }

  // nhãn HTML (tên NPC, bảng) theo toạ độ thế giới; gọi sau khi vẽ để biến đổi của rig mới nhất
  function veNhan() {
    const M = T.M;
    if (!M) return;
    const k = kh();
    const ra = (x, y) => `translate(${(x - k.trai) * T.zoom}px, ${(y - k.tren) * T.zoom}px) translate(-50%, -100%)`;
    for (const n of M.npcs) {
      const thay = n.nv.visible && n.x > k.trai - 60 && n.x < k.phai + 60 && n.y > k.tren - 60 && n.y < k.duoi + 200;
      n.nhan.hidden = !thay;
      if (thay) {
        const d = n.nv.dinhDau(lopY);
        n.nhan.style.transform = ra(d.x, d.y - 4);
      }
    }
    for (const v of M.bangs) {
      const gan = Math.hypot(nv.x - v.x, nv.y - v.y) < 140;
      v.nhanEl.hidden = !gan;
      if (gan) v.nhanEl.style.transform = ra(v.x, v.ban[1] - 4);
    }
  }

  // ---------- vòng cập nhật ----------
  const TIEN_BUOC = 0.05;
  function logic(h) {
    if (T.chuyen) {
      capNhatChuyen(h);
      return;
    }
    diChuyen(h);
    capNhatCong(h);
  }

  function veVongDem() {
    vongDem.clear();
    if (!T.dem.id || T.chuyen) return;
    const cg = T.M.cong.find((c) => c.id === T.dem.id);
    const p = Math.min(1, T.dem.t / (cg?.chamGiay ?? 0.35));
    const cx = nv.x, cy = nv.y - 52, r = 26;
    vongDem.circle(cx, cy, r).stroke({ color: 0x2a1a14, width: 7, alpha: 0.35 });
    if (p > 0.001) vongDem.moveTo(cx, cy - r).arc(cx, cy, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * p).stroke({ color: 0xf8c24a, width: 4, cap: 'round' });
  }

  function capNhat(dt) {
    const M = T.M;
    if (!M) return;
    const thuc = performance.now();
    if (T.tThuc) {
      const d = thuc - T.tThuc;
      if (d > 0 && d < 1000) T.fpsMuot = T.fpsMuot * 0.9 + (1000 / d) * 0.1;
    }
    T.tThuc = thuc;
    T.khungDem++;
    const n = Math.max(1, Math.ceil(dt / TIEN_BUOC));
    for (let i = 0; i < n; i++) logic(dt / n);
    if (T.M !== M) return; // vừa đổi map giữa chừng
    // hình ảnh một lần cho cả dt
    nv.capNhat(dt, phao.visible ? phao.position : undefined);
    nv.zIndex = nv.y;
    for (const q of M.npcs) {
      const k = kh();
      const thay = q.x > k.trai - 150 && q.x < k.phai + 150 && q.y > k.tren - 150 && q.y < k.duoi + 300;
      q.nv.visible = thay;
      if (thay) q.nv.capNhat(dt);
    }
    capNhatCau(dt);
    datCamera();
    const k = kh();
    // cull vật, mờ vật cao khi đi ra sau
    const than = [nv.x - 14, nv.y - 110, nv.x + 14, nv.y];
    const ban = [k.trai - 40, k.tren - 40, k.phai + 40, k.duoi + 40];
    const he = 1 - Math.exp(-8 * dt);
    for (const v of M.vats) {
      const thay = giaoHop(v.ban, ban);
      v.sp.visible = thay;
      if (!v.mo) continue;
      const mucTieu = nv.y < v.y && giaoHop(than, v.vungMo) ? 0.45 : 1;
      v.alpha += (mucTieu - v.alpha) * he;
      if (Math.abs(mucTieu - v.alpha) < 0.004) v.alpha = mucTieu;
      if (thay) v.sp.alpha = v.alpha;
    }
    capNhatManh(M, dt, M.def.taiNguyen?.baoTruoc ?? 400);
    veNuoc(dt);
    veVongDem();
    capNhatHud(dt);
    if (T.goLoi) {
      diemChanGoLoi.clear();
      diemChanGoLoi.circle(nv.x, nv.y, 3).fill(0xffffff);
      for (const [dx, dy] of [[0, 0], [-11, 0], [11, 0], [0, -5], [0, 5]]) {
        diemChanGoLoi.circle(nv.x + dx, nv.y + dy, 2).fill(M.vaCham.diem(nv.x + dx, nv.y + dy) ? 0x00c800 : 0xff0000);
      }
    }
  }

  function ve() {
    app.renderer.render(app.stage);
  }

  // ---------- nhập liệu ----------
  function phim(code, xuong) {
    if (xuong) {
      if (code === 'Space') {
        if (!phimGiu.includes(code)) cau();
      } else if (code === 'KeyG') {
        if (!phimGiu.includes(code)) goLoi();
      }
      if (!phimGiu.includes(code)) phimGiu.push(code);
    } else {
      const i = phimGiu.indexOf(code);
      if (i >= 0) phimGiu.splice(i, 1);
    }
  }
  const PHIM_GAME = new Set([...Object.keys(PHIM), 'Space', 'KeyG']);
  window.addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey || !PHIM_GAME.has(e.code)) return;
    e.preventDefault();
    phim(e.code, true);
  });
  window.addEventListener('keyup', (e) => {
    if (PHIM_GAME.has(e.code)) phim(e.code, false);
  });
  window.addEventListener('blur', () => { phimGiu.length = 0; });
  app.canvas.addEventListener('click', (e) => {
    if (!T.M) return;
    const r = app.canvas.getBoundingClientRect();
    const k = kh();
    diToi(k.trai + (e.clientX - r.left) / T.zoom, k.tren + (e.clientY - r.top) / T.zoom);
  });

  // ---------- API ----------
  const camTrangThai = () => {
    const k = kh();
    return { x: T.camX, y: T.camY, zoom: T.zoom, rong: T.rongKhung, cao: T.caoKhung, ...k };
  };
  Object.assign(xomMap, {
    step(dt) {
      capNhat(dt);
      ve();
      veNhan();
    },
    phim,
    diToi,
    datViTri: (x, y, huong) => {
      datViTri(x, y, huong);
    },
    datGocNhin,
    goLoi,
    cau,
    // ẩn nhân vật người chơi (để ghép ảnh toàn map từ nhiều khung camera mà không lặp nhân vật)
    anNhanVat: (an = true) => { nv.visible = !an; },
    chuyenMap: async (id) => {
      if (T.chuyen) await new Promise((r) => { const t = setInterval(() => !T.chuyen && (clearInterval(t), r()), 20); });
      T.chuyen = { pha: 'tai', t: 0, cong: null };
      try {
        const def = await layMap(id);
        await napMap(id, def.spawn, null);
      } finally {
        T.chuyen = null;
        $('#phu').style.opacity = 0;
      }
    },
    trangThai() {
      const M = T.M;
      const doMo = {};
      for (const v of M.vats) if (v.mo) doMo[v.id] = Math.min(doMo[v.id] ?? 1, v.alpha);
      const cg = T.dem.id ? M.cong.find((c) => c.id === T.dem.id) : null;
      return {
        map: M.id, x: nv.x, y: nv.y, huong: nv.huong, dong: nv.trangThai,
        camera: camTrangThai(),
        cau: { buoc: T.cau.buoc, phao: phao.visible ? { x: phao.x, y: phao.y } : null },
        cong: { dangDem: !!T.dem.id, tien: cg ? Math.min(1, T.dem.t / (cg.chamGiay ?? 0.35)) : 0, id: T.dem.id },
        dangChuyen: !!T.chuyen,
        doMoVat: doMo,
        fps: Math.round(T.fpsMuot),
      };
    },
    thongKe() {
      const M = T.M;
      const dangCo = M.tiles.filter((m) => m.tex);
      const gpuNen = dangCo.reduce((s, m) => s + m.tex.source.pixelWidth * m.tex.source.pixelHeight * 4, 0);
      const byte = gpuNen + gpuAtlas + gpuRig;
      const giay = Math.max(0.001, (T.tThuc - T.tBatDauMap) / 1000);
      return {
        mangNen: dangCo.length, manhTong: M.tiles.length, atlasTrang: trangAtlas.length,
        gpuUocByte: byte, gpuUocMB: Math.round((byte / 1048576) * 10) / 10,
        soVatHien: M.vats.filter((v) => v.sp.visible).length, soVatTong: M.vats.length,
        soSpriteHien: M.vats.filter((v) => v.sp.visible).length + M.tiles.filter((m) => m.sp.visible).length + 1 + M.npcs.filter((n) => n.nv.visible).length,
        fpsTb: Math.round((T.khungDem / giay) * 10) / 10,
      };
    },
    diDuocTai: (x, y) => chanDiDuoc(x, y),
    timDuong,
    danhSachDich() {
      const M = T.M;
      const gan = (x, y) => {
        if (chanDiDuoc(x, y)) return { x, y };
        const o = M.luoi.gan(x, y);
        return o ? M.luoi.tam(o.c, o.r) : { x, y };
      };
      return {
        spawn: { ...(M.def.spawn || {}) },
        npc: M.npcs.map((n) => ({ id: n.id, x: n.x, y: n.y })),
        bang: M.bangs.map((b) => ({ id: b.nhan, x: b.x, y: b.y })),
        choCau: M.choCau.map((c) => ({ id: c.id, tam: { x: c.tam.x, y: c.tam.y } })),
        cong: M.cong.map((c) => ({ id: c.id, tam: gan(c.vung.x + c.vung.w / 2, c.vung.y + c.vung.h / 2) })),
      };
    },
  });

  // ---------- chạy ----------
  datGocNhin(T.goc);
  const dau = await layMap(query.get('map') || 'ben-ong-ba');
  tinhKhung();
  await napMap(dau.id, dau.spawn, null);
  if (query.get('fps') === '1') $('#fps').hidden = false;
  if (!CHAY_TAY) {
    app.ticker.add((tk) => capNhat(Math.min(tk.deltaMS / 1000, 0.1)));
    app.ticker.add(veNhan, undefined, -50);
  }
  capNhat(0);
  ve();
  veNhan();
  return true;
}
