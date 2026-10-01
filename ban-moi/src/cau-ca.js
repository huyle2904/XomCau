// Vòng câu bản mới (README mục 5): đứng gần nước là câu được, tự quay về phía nước; quăng, chờ (phao nhấp khi cá rỉa),
// cá cắn (bong bóng "!"), giật trong cửa sổ, giữ để kéo, cá bay lên tay, giơ cá rồi mở thẻ kết quả.
// Phao, bong bóng là sprite pixel; dây câu vẽ từng ô (1 ô, màu sáng, có viền tối phía dưới), mọi toạ độ là ô nguyên.
// Khung nhân vật không có `ngonCan` (bản chơi đầu chỉ có đứng, đi) thì vẽ cần tạm bằng ô từ tay tới ngọn.
import { Graphics, Sprite } from '../../src/vendor/pixi-8.21.0.min.js';
import { texTu } from './du-lieu.js';
import { VEC_HUONG, coNuocPhiaTruoc, diemRoiPhao, duongCongO, huongTheo, kep } from './hinh-hoc.js';
import { QUANG_XA, TAM_CAU } from './luat.js';

export const CUA_SO_GIAT = 1.1; // giây được phép giật sau khi cá cắn
const BUOC_CO_PHAO = ['quang', 'cho', 'can', 'keo'];

// Phao 10x14 ô: đỏ trên, trắng lụa dưới, viền nâu than, cần nhô trên đỉnh; neo ở mặt nước (cột 5, hàng 9).
const HINH_PHAO = [
  '....vv....',
  '....vv....',
  '....vv....',
  '...vvvv...',
  '..vddddv..',
  '.vdssdddv.',
  'vdssdddddv',
  'vddddddddv',
  'vddddddddv',
  'vttttttttv',
  'vttttttttv',
  '.vttttttv.',
  '..vttttv..',
  '...vvvv...',
];
const NEO_PHAO = [5, 9];
const MAU_PHAO = { v: '#3F2E2B', d: '#E63A22', s: '#F6AEE9', t: '#F6F2E8' };
// Bong bóng "!" 13x17 ô, neo ở chóp đuôi (giữa đáy).
const HINH_CHAM = [
  '..vvvvvvvvv..',
  '.vtttttttttv.',
  'vtttttttttttv',
  'vttttdddttttv',
  'vttttdddttttv',
  'vttttdddttttv',
  'vttttdddttttv',
  'vtttttdtttttv',
  'vtttttttttttv',
  'vttttdddttttv',
  'vttttdddttttv',
  'vtttttttttttv',
  '.vtttttttttv.',
  '..vvvvvvvvv..',
  '.....vtv.....',
  '.....vtv.....',
  '......v......',
];
const MAU_CHAM = { v: '#3F2E2B', t: '#F6F2E8', d: '#E63A22' };
const MAU_CAN = 0xa66e3c;

function texHinh(hinh, mau) {
  const c = document.createElement('canvas');
  c.width = hinh[0].length;
  c.height = hinh.length;
  const g = c.getContext('2d');
  hinh.forEach((dong, y) => [...dong].forEach((k, x) => {
    if (!mau[k]) return;
    g.fillStyle = mau[k];
    g.fillRect(x, y, 1, 1);
  }));
  return texTu(c);
}

const TRONG_SO = { rac: 14, thuong: 60, kha: 20, hiem: 6, quy: 1.6, 'huyen-thoai': 0.35, 'than-thoai': 0.08 };
// Số đo hiệu ứng (ô lưới 960x540): cung bay phao, cá; phao nhấp, chìm; dây võng, giằng; phao trôi khi kéo
const CUNG_PHAO = 39, CUNG_CA = 45, NHAP = 3, CHIM = 5, VONG_CHO = 15, VONG_CAN = 5, VONG_THA = 6, GIANG = 9, TROI_KEO = 33;

// canh: từ taoCanh; nv: NhanVat người chơi; moc:
//   texCa(id) -> { tex, neo } | null; khiDuoc(id, cm) -> kết quả; moKetQua(kq); chuBay(x, y, chu, lop); goiY(chu)
//   diToi(x, y, xong) -> true nếu tìm được đường; viTriBo(x, y) -> điểm đứng gần nước gần điểm bấm (hoặc null)
export function taoCauCa(canh, nv, duCa, moc) {
  const { lopY, nuoc } = canh;
  const rng = Math.random;
  const ngauNhien = (a, b) => a + rng() * (b - a);
  const LE_PHAO = { x: NEO_PHAO[0], y: NEO_PHAO[1] };

  const phao = new Sprite(texHinh(HINH_PHAO, MAU_PHAO));
  phao.visible = false;
  const cham = new Sprite(texHinh(HINH_CHAM, MAU_CHAM));
  cham.visible = false;
  cham.zIndex = 1e7;
  const day = new Graphics();
  const ca = new Sprite();
  ca.visible = false;
  lopY.addChild(phao, day, ca, cham);

  const cau = { buoc: 'khong', t: 0, dich: null, bay: null, cho: 0, rinh: [], tien: 0, dangGiu: false, ca: null, cm: null, tu: null, goc: null, phaoDich: null, kq: null, loai: null, p: { x: 0, y: 0 } };

  const datPhao = (x, y) => {
    cau.p = { x: Math.round(x), y: Math.round(y) };
    phao.position.set(cau.p.x - NEO_PHAO[0], cau.p.y - NEO_PHAO[1]);
    phao.zIndex = cau.p.y;
  };
  const phaoTrenNuoc = (p) => nuoc.cau(p.x, p.y) && nuoc.cau(p.x, p.y - LE_PHAO.y) && nuoc.cau(p.x - LE_PHAO.x, p.y) && nuoc.cau(p.x + LE_PHAO.x, p.y);

  // ---------- chỗ đứng ----------
  const ganNuoc = (x = nv.x, y = nv.y) => nuoc.khoangCach(x, y) <= TAM_CAU && canh.vc.chanDiDuoc(x, y);

  // Hướng quăng: hướng đang quay nếu phía trước có nước trong tầm; không thì về phía nước gần nhất.
  function vecQuang(ngam) {
    const chan = { x: nv.x, y: nv.y };
    if (ngam) {
      const dx = ngam.x - chan.x, dy = ngam.y - chan.y;
      const l = Math.hypot(dx, dy) || 1;
      return { vx: dx / l, vy: dy / l, xa: l };
    }
    const [hx, hy] = VEC_HUONG[nv.huong];
    if (coNuocPhiaTruoc(nuoc, chan, hx, hy)) return { vx: hx, vy: hy, xa: null };
    const g = nuoc.ganNhat(chan.x, chan.y);
    if (!g) return null;
    const dx = g.x - chan.x, dy = g.y - chan.y;
    const l = Math.hypot(dx, dy) || 1;
    return { vx: dx / l, vy: dy / l, xa: null };
  }

  function chonCa(loai) {
    const cuaMap = Object.entries(duCa).filter(([, c]) => !c.map || c.map === canh.M.id);
    // kiểu nước chưa có con nào khai báo thì lấy cả nhóm cá của map
    const theoNuoc = cuaMap.filter(([, c]) => (c.nuoc || []).includes(loai));
    const ds = theoNuoc.length ? theoNuoc : cuaMap;
    const tong = ds.reduce((s, [, c]) => s + (TRONG_SO[c.hiem] ?? 10), 0);
    let k = rng() * tong;
    for (const [id, c] of ds) {
      k -= TRONG_SO[c.hiem] ?? 10;
      if (k <= 0) return id;
    }
    return ds.length ? ds[ds.length - 1][0] : Object.keys(duCa)[0];
  }

  // ---------- điều khiển ----------
  // ngam: điểm bấm lên nước (tuỳ chọn)
  function batDauCau(ngam = null) {
    if (cau.buoc !== 'khong') return;
    if (ngam && !(ganNuoc() && Math.hypot(ngam.x - nv.x, ngam.y - nv.y) <= QUANG_XA * 1.25)) {
      const bo = moc.viTriBo(ngam.x, ngam.y);
      if (!bo || !moc.diToi(bo.x, bo.y, () => quang(ngam))) moc.goiY('Không tới được bờ chỗ đó');
      return;
    }
    if (!ganNuoc()) {
      moc.goiY('Lại gần nước để câu');
      return;
    }
    quang(ngam);
  }

  function quang(ngam) {
    if (!ganNuoc()) {
      moc.goiY('Lại gần nước để câu');
      return;
    }
    const v = vecQuang(ngam);
    const dich = v && diemRoiPhao(nuoc, { x: nv.x, y: nv.y }, v.vx, v.vy, rng, v.xa, LE_PHAO);
    if (!dich) {
      moc.goiY('Không có chỗ nước để quăng');
      return;
    }
    nv.datHuong(huongTheo(dich.x - nv.x, dich.y - nv.y));
    Object.assign(cau, { buoc: 'quang', t: 0, dich, bay: null, loai: nuoc.loai(dich.x, dich.y), phaoDich: null });
    nv.batDau('quang');
  }

  function nhanNut() {
    cau.dangGiu = true;
    if (cau.buoc === 'khong') batDauCau(null);
    else if (cau.buoc === 'can') {
      Object.assign(cau, { buoc: 'keo', t: 0, tien: 0.2 });
      cham.visible = false;
      nv.batDau('keo');
    }
  }
  const thaNut = () => { cau.dangGiu = false; };

  // cất cần (đang giơ cá thì cá vẫn vào giỏ)
  function huyCau() {
    if (cau.buoc === 'khong') return;
    if (cau.buoc === 'len') vaoGio();
    const kq = cau.buoc === 'khoe' ? cau.kq : null;
    cau.buoc = 'khong';
    cau.kq = null;
    phao.visible = false;
    cham.visible = false;
    day.clear();
    ca.visible = false;
    nv.camCa(null);
    nv.batDau('dung');
    if (kq) moc.moKetQua(kq);
  }

  function vaoGio() {
    cau.kq = moc.khiDuoc(cau.ca.id, cau.cm);
    cau.buoc = 'khoe';
    cau.t = 0;
    ca.visible = false;
    nv.camCa(cau.ca.tex, cau.ca.neo);
  }

  function layCa() {
    const id = chonCa(cau.loai);
    const c = moc.texCa(id);
    const def = duCa[id];
    cau.ca = { id, ...c };
    cau.cm = def.cm ? Math.round(def.cm[0] + (def.cm[1] - def.cm[0]) * rng() ** 1.8) : null;
    cau.tu = { ...cau.p };
    Object.assign(cau, { buoc: 'len', t: 0, phaoDich: null });
    phao.visible = false;
    day.clear();
    canh.gonNuoc(cau.p.x, cau.p.y);
    ca.texture = c.tex;
    ca.visible = true;
    // cho nhân vật biết cỡ cá để tính chỗ giơ (chưa hiện)
    nv.ca.texture = c.tex;
    nv.caNeo = c.neo;
    nv.batDau('gioCa');
  }

  function veCham() {
    const d = nv.dinhDau();
    cham.position.set(d.x - (HINH_CHAM[0].length >> 1), d.y - HINH_CHAM.length - 2);
  }

  function capNhatBuoc(dt) {
    cau.t += dt;
    if (cau.buoc === 'quang') {
      if (!cau.bay && nv.xongQuang()) {
        cau.bay = { tu: ngonCan().ngon, t: 0 };
        phao.visible = true;
      }
      if (cau.bay) {
        cau.bay.t += dt;
        const k = Math.min(1, cau.bay.t / 0.45);
        const { tu } = cau.bay;
        datPhao(tu.x + (cau.dich.x - tu.x) * k, tu.y + (cau.dich.y - tu.y) * k - CUNG_PHAO * Math.sin(Math.PI * k));
        phao.zIndex = 1e6;
        if (k >= 1) {
          canh.gonNuoc(cau.dich.x, cau.dich.y);
          Object.assign(cau, { buoc: 'cho', t: 0, cho: ngauNhien(1.8, 4.2), goc: { ...cau.dich } });
          cau.rinh = [ngauNhien(0.6, cau.cho - 0.5), ngauNhien(0.6, cau.cho - 0.5)].filter(() => rng() < 0.8);
          nv.batDau('cho');
        }
      }
    } else if (cau.buoc === 'cho') {
      let lun = Math.sin(cau.t * 2.2) > 0.6 ? 1 : 0;
      for (const x of cau.rinh) {
        const d = cau.t - x;
        if (d > 0 && d < 0.2) lun = NHAP;
        if (d > 0 && d <= dt) canh.gonNuoc(cau.goc.x, cau.goc.y);
      }
      datPhao(cau.goc.x, cau.goc.y + lun);
      if (cau.t >= cau.cho) {
        Object.assign(cau, { buoc: 'can', t: 0 });
        nv.batDau('can');
        cham.visible = true;
        canh.gonNuoc(cau.goc.x, cau.goc.y);
      }
    } else if (cau.buoc === 'can') {
      datPhao(cau.goc.x + (Math.floor(cau.t * 20) % 2 ? 1 : -1), cau.goc.y + CHIM);
      if ((cau.t * 4) % 1 < dt * 4) canh.gonNuoc(cau.goc.x, cau.goc.y);
      if (cau.t > CUA_SO_GIAT) {
        cham.visible = false;
        const d = nv.dinhDau();
        moc.chuBay(d.x, d.y - 6, 'Cá chạy mất rồi!', 'nhat');
        Object.assign(cau, { buoc: 'cho', t: 0, cho: ngauNhien(1.5, 3.5), rinh: [] });
        nv.batDau('cho');
      }
    } else if (cau.buoc === 'keo') {
      cau.tien += cau.dangGiu ? 0.5 * dt : -0.13 * dt;
      // phao kéo dần về phía bờ, luôn nằm trên nước câu được
      if (!cau.phaoDich || Math.hypot(cau.p.x - cau.phaoDich.x, cau.p.y - cau.phaoDich.y) < 1.5) {
        const keoVao = Math.min(0.6, cau.tien * 0.65);
        const g = { x: cau.goc.x + (nv.x - cau.goc.x) * keoVao, y: cau.goc.y + (nv.y - 15 - cau.goc.y) * keoVao };
        const thu = [{ x: g.x + ngauNhien(-12, 12), y: g.y + ngauNhien(-8, 8) }, g, { x: cau.p.x + ngauNhien(-4, 4), y: cau.p.y + ngauNhien(-3, 3) }];
        cau.phaoDich = thu.map((p) => ({ x: Math.round(p.x), y: Math.round(p.y) })).find(phaoTrenNuoc) || { ...cau.p };
      }
      cau.f = cau.f || { ...cau.p };
      const dx = cau.phaoDich.x - cau.f.x, dy = cau.phaoDich.y - cau.f.y;
      const d = Math.hypot(dx, dy) || 1;
      const b = Math.min(d, TROI_KEO * dt);
      cau.f = { x: cau.f.x + (dx / d) * b, y: cau.f.y + (dy / d) * b };
      datPhao(cau.f.x, cau.f.y);
      if ((cau.t * 3) % 1 < dt * 3) canh.gonNuoc(cau.p.x, cau.p.y);
      if (cau.tien >= 1) {
        cau.f = null;
        layCa();
      } else if (cau.tien <= 0) {
        cau.f = null;
        const dd = nv.dinhDau();
        moc.chuBay(dd.x, dd.y - 6, 'Tuột mất rồi!', 'nhat');
        Object.assign(cau, { buoc: 'cho', t: 0, cho: ngauNhien(1.5, 3.5), rinh: [], goc: { ...cau.p }, phaoDich: null });
        nv.batDau('cho');
      }
    } else if (cau.buoc === 'len') {
      const k = Math.min(1, cau.t / 0.6);
      const dich = nv.tayCa();
      const [nx, ny] = cau.ca.neo;
      const x = cau.tu.x + (dich.x - cau.tu.x) * k, y = cau.tu.y + (dich.y - cau.tu.y) * k - CUNG_CA * Math.sin(Math.PI * k);
      ca.position.set(Math.round(x) - nx, Math.round(y) - ny);
      ca.zIndex = 1e6;
      if (k >= 1) {
        vaoGio();
        const c = cau.kq;
        const d = nv.dinhDau();
        moc.chuBay(d.x, d.y - cau.ca.tex.height - 6, `+1 <b>${c.ten}</b>${cau.cm ? ` · ${cau.cm} cm` : ''}`, cau.cm ? '' : 'nhat');
      }
    } else if (cau.buoc === 'khoe') {
      if (cau.t > 1.6) {
        nv.camCa(null);
        cau.buoc = 'khong';
        nv.batDau('dung');
        const kq = cau.kq;
        cau.kq = null;
        if (kq) moc.moKetQua(kq);
      }
    }
    phao.visible = BUOC_CO_PHAO.includes(cau.buoc) && (cau.buoc !== 'quang' || !!cau.bay);
    if (cham.visible) veCham();
  }

  // Ngọn cần: lấy `ngonCan` của khung; khung không có thì cần tạm từ tay (mép thân phía quay mặt) chĩa về hướng quăng.
  function ngonCan() {
    const ngon = nv.ngonCan();
    if (ngon) return { ngon, tay: null };
    const [x0, y0, x1, y1] = nv.hop();
    const cao = y1 - y0;
    const h = nv.huong;
    const tay = { x: h === 'trai' ? x0 + 2 : x1 - 3, y: Math.round(y0 + cao * 0.62) };
    let [vx, vy] = { trai: [-1, -0.8], phai: [1, -0.8], xuong: [0.6, 0.5], len: [0.3, -1] }[h];
    if (cau.buoc === 'quang' && !cau.bay) [vx, vy] = [-vx * 0.3, -1];
    else if (cau.buoc === 'keo') vy -= 0.5;
    else if (cau.buoc === 'can') vy += 0.25;
    const l = Math.hypot(vx, vy);
    const dai = Math.round(cao * 0.55);
    return { tay, ngon: { x: Math.round(tay.x + (vx / l) * dai), y: Math.round(tay.y + (vy / l) * dai) } };
  }

  // Dây câu từ ngọn cần tới phao: chuỗi ô liền 1 ô, võng xuống khi chờ, căng khi kéo.
  function veDay() {
    day.clear();
    if (!BUOC_CO_PHAO.includes(cau.buoc)) return;
    const { ngon, tay } = ngonCan();
    if (tay) {
      const o = duongCongO(tay, { x: (tay.x + ngon.x) / 2, y: (tay.y + ngon.y) / 2 }, ngon);
      for (const [x, y] of o) day.rect(x, y + 1, 1, 1);
      day.fill({ color: 0x3f2e2b });
      for (const [x, y] of o) day.rect(x, y, 1, 1);
      day.fill({ color: MAU_CAN });
    }
    const cuoi = phao.visible ? { x: cau.p.x, y: cau.p.y - NEO_PHAO[1] } : ngon;
    // võng xuống khi chờ; khi kéo dây căng nhưng cong theo cá giằng sang hai bên
    const vong = cau.buoc === 'keo' ? (cau.dangGiu ? 0 : VONG_THA) : cau.buoc === 'can' ? VONG_CAN : VONG_CHO;
    const giua = { x: (ngon.x + cuoi.x) / 2, y: (ngon.y + cuoi.y) / 2 + vong };
    if (cau.buoc === 'keo') {
      const dx = cuoi.x - ngon.x, dy = cuoi.y - ngon.y;
      const l = Math.hypot(dx, dy) || 1;
      const giang = GIANG * Math.sin(cau.t * 5);
      giua.x += (-dy / l) * giang;
      giua.y += (dx / l) * giang;
    }
    const o = duongCongO(ngon, giua, cuoi);
    const co = new Set(o.map(([x, y]) => x * 8192 + y));
    for (const [x, y] of o) if (!co.has(x * 8192 + y + 1)) day.rect(x, y + 1, 1, 1);
    day.fill({ color: 0x3f2e2b, alpha: 0.55 });
    for (const [x, y] of o) day.rect(x, y, 1, 1);
    day.fill({ color: 0xf6f2e8 });
    // dây ở trên không: quăng lên thì sau lưng người, còn lại vẽ trên mọi vật nằm giữa người và phao
    day.zIndex = nv.huong === 'len' ? Math.round(nv.y) - 1 : Math.max(Math.round(nv.y), cau.p.y) + 1;
  }

  function capNhat(dt) {
    if (cau.buoc !== 'khong') capNhatBuoc(dt);
    veDay();
  }

  return {
    cau, nhanNut, thaNut, huyCau, batDauCau, capNhat, ganNuoc,
    tienKeo: () => kep(cau.tien, 0, 1),
    dangCau: () => cau.buoc !== 'khong',
  };
}
