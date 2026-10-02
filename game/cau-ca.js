// Vòng câu cá trên cảnh map: quăng, chờ (phao nhấp khi cá rỉa),
// cá cắn "!", giật trong cửa sổ, giữ để kéo, cá bay lên đầu, khoe rồi vào giỏ. Có cả người câu giả đứng ở chỗ câu.
// Cá giơ lên là diễn viên mềm trong cảnh (lọc mịn, không làm tròn về ô). Phao và dây câu: vẽ mịn, khử răng cưa ở lớp mịn
// của canh.js (Canvas2D ở độ phân giải thiết bị, toạ độ thế giới không làm tròn; hàm veMin): phao tròn hai màu có chóp nhấp
// nhô mượt, dây là đường cong mảnh khoảng 1 đến 1,5 px thiết bị, nối từ ngọn cần (canh vẽ cần ở cùng lớp) tới chóp phao.
import { Sprite } from './vendor/pixi-8.21.0.min.js';
import { Ghi } from './can-cau.js';
import { MOC_THA_PHAO } from './rig-nhan-vat.js';
import { HUONG_VEC, TAM_QUANG, diemRoiPhao, huongRaNuoc, huongTheo, kep } from './hinh-hoc.js';
import * as HO from './hinh-hoc-o.js';

export const CUA_SO_GIAT = 1.1; // giây được phép giật sau khi cá cắn
const BUOC_CO_PHAO = ['quang', 'cho', 'can', 'keo'];

// Phao vẽ mịn, đơn vị "pixel nhân vật" (P() đơn vị thế giới): bóng tròn đỏ trên, trắng lụa dưới, que có chóp, viền nâu than; gốc
// toạ độ ở mặt nước. `px`: độ dài 1 px thiết bị theo đơn vị này, để nét viền luôn khoảng 1 px.
const R_PHAO = 3.2;
const TAM_PHAO = -0.8;
const CHOP_PHAO = TAM_PHAO - R_PHAO - 2.7; // đỉnh que phao, chỗ buộc dây
function veLenPhao(c, px) {
  const vien = Math.max(px * 1.05, 0.28);
  const NET = 0x3b2a22;
  c.ellipse(0.2, 1.7, R_PHAO * 1.3, R_PHAO * 0.4).fill({ color: 0x14424a, alpha: 0.3 });
  // que phao: thân trắng, đầu đỏ
  c.roundRect(-0.6, CHOP_PHAO, 1.2, 3.3, 0.5).fill({ color: 0xf6f2e8 }).stroke({ color: NET, width: vien, join: 'round' });
  c.roundRect(-0.6, CHOP_PHAO, 1.2, 1.5, 0.5).fill({ color: 0xe8483c });
  // bóng phao: trắng dưới, đỏ trên
  c.circle(0, TAM_PHAO, R_PHAO).fill({ color: 0xf6f2e8 });
  c.moveTo(-R_PHAO, TAM_PHAO).arc(0, TAM_PHAO, R_PHAO, Math.PI, 0).closePath().fill({ color: 0xe8483c });
  c.ellipse(-1.05, TAM_PHAO - 1.35, 0.95, 0.55).fill({ color: 0xffb0a0, alpha: 0.9 });
  c.moveTo(-R_PHAO + 0.15, TAM_PHAO).lineTo(R_PHAO - 0.15, TAM_PHAO).stroke({ color: NET, width: vien * 0.8, alpha: 0.55 });
  c.circle(0, TAM_PHAO, R_PHAO).stroke({ color: NET, width: vien, join: 'round' });
}
let banPhao = null;
let pxPhao = 0;
// hình phao dùng chung, dựng lại khi đổi cỡ màn (px bitmap mỗi đơn vị phao) để nét viền vẫn khoảng 1 px
function layBanPhao(px) {
  if (!banPhao || Math.abs(px - pxPhao) > pxPhao * 0.02) {
    banPhao?.destroy();
    pxPhao = px;
    banPhao = new Ghi();
    veLenPhao(banPhao, px);
  }
  return banPhao;
}
// Điểm phao: chỉ giữ trạng thái (x, y, visible); `position` trả về chính nó để dùng như một Point.
class DiemPhao {
  constructor() {
    this.x = 0;
    this.y = 0;
    this.visible = false;
    this.position = this;
  }

  set(x, y) {
    this.x = x;
    this.y = y;
  }
}

// canh: đối tượng trả về từ taoCanh. moc:
//   chonCa(mapId, nuocId) -> id loài; texCa(id) -> { tex, ten, cm } (ảnh trong cảnh, cỡ cm)
//   lyDoKhongCau() -> chuỗi lý do (giỏ đầy...) hoặc null; khiDuoc(id, cm) -> kết quả (để mở màn kết quả)
//   moKetQua(kq), chuBay(x, y, html, lop) (toạ độ thế giới), thongBao(chu), khiNguoiDuoc(nguoi, id, cm)
// Câu ở bất kỳ đâu chân cách mép nước không quá GAN_NUOC px thì câu được (canh.ganNuoc), không cần đứng đúng ô chỗ câu.
// Hai hệ đơn vị: map cũ (px thế giới, phao và dây cỡ 1 ô map = HO.PX_O px) và map lưới ô (ô, phao rơi theo luật
// map/README.md mục 5: cách chân 36-96 ô, nước câu được trong đa giác nuoc của map). Số đo của map cũ nhân `tl()` (ô mỗi
// px thế giới cũ, = 1 / HO.PX_O) khi chạy trên map lưới ô; toạ độ phao, cá, dây là ô nguyên.
export function taoCauCa(canh, moc) {
  const { nv, lopY } = canh;
  const laO = () => !!canh.T.M?.o;
  const tl = () => canh.T.M?.tl ?? 1;
  const P = () => HO.PX_O * tl(); // cỡ 1 ô map theo đơn vị của map (đơn vị của phao): HO.PX_O px trên map cũ, 1 ô trên map lưới ô
  const datPhao = (sp, x, y) => sp.position.set(x, y); // phao, lớp mịn: không làm tròn
  const datCa = (sp, x, y) => sp.position.set(x, y); // cá: diễn viên mềm, không làm tròn về ô
  // điểm cuối của dây câu kéo cần cong về phía phao: nhận toạ độ màn hình (toàn cục)
  const keoVe = (p) => (!p.visible ? undefined : laO() ? lopY.toGlobal(p.position) : p.position);
    const rng = Math.random;
  const ngauNhien = (a, b) => a + rng() * (b - a);
  const LE_PHAO_O = { x: 4, y: 6 }; // phao 7x9 ô, neo hàng 6: nước rộng ±4 ô ngang và 6 ô phía trên điểm rơi cho cả hình phao

  // phao ở lớp mịn (không phải sprite trong cảnh): chỉ giữ vị trí, hình vẽ ở veMin
  const taoPhao = () => new DiemPhao();
  const phao = taoPhao();
  const ca = new Sprite();
  ca.anchor.set(0.5);
  ca.visible = false;
  lopY.addChild(ca);

  const cau = { buoc: 'khong', t: 0, dich: null, bay: null, cho: 0, rinh: [], tien: 0, dangGiu: false, ca: null, cm: null, tu: null, phaoGoc: null, phaoDich: null, f: null, kq: null, nuoc: null };

  // chỗ phao đứng được: map cũ là mặt nước; map lưới ô là nước câu được ở điểm phao và cả hình phao
  const trongNuoc = (x, y) => {
    if (!laO()) return canh.trenNuoc(x, y);
    const nuoc = canh.T.M.nuocO;
    const px = Math.round(x), py = Math.round(y);
    return nuoc.cau(px, py) && nuoc.cau(px, py - LE_PHAO_O.y) && nuoc.cau(px - LE_PHAO_O.x, py) && nuoc.cau(px + LE_PHAO_O.x, py);
  };

  // ---------- người chơi ----------
  // Bắt đầu câu. `ngam` = điểm bấm trên mặt nước (tuỳ chọn): đang gần nước và điểm bấm trong tầm thì quăng luôn về
  // phía đó, không thì đi tới chỗ đứng gần điểm bấm nhất (đi được, sát nước) rồi quăng.
  function batDauCau(ngam = null) {
    // cá đã lên (đang bay lên đầu hoặc đang giơ khoe): bấm mặt nước lúc này không quăng lại, để cá vào giỏ và màn kết quả
    // (thẻ cá lần đầu, kỷ lục) vẫn hiện; quăng lại sẽ ghi đè bước câu làm mất thẻ, hoặc mất luôn cá nếu còn đang bay lên
    if (cau.buoc === 'len' || cau.buoc === 'khoe') return;
    const ly = moc.lyDoKhongCau?.();
    if (ly) {
      moc.thongBao(ly);
      return;
    }
    if (!ngam) {
      if (!canh.ganNuoc()) {
        moc.thongBao('Lại gần nước để câu');
        return;
      }
      quang(null);
      return;
    }
    if (canh.ganNuoc() && Math.hypot(ngam.x - nv.x, ngam.y - nv.y) <= (laO() ? HO.QUANG_XA * 1.25 : TAM_QUANG[1] + 40)) {
      quang(ngam);
      return;
    }
    const p = canh.diemDungCau(ngam.x, ngam.y);
    if (!p) {
      moc.thongBao('Không tới gần chỗ nước đó được');
      return;
    }
    canh.diToiDiem(p.x, p.y, () => quang(ngam));
  }

  // Map lưới ô: hướng quăng là hướng đang quay nếu phía trước có nước câu được trong tầm, không thì về phía nước gần nhất.
  function vecQuangO(ngam) {
    const nuoc = canh.T.M.nuocO;
    const chan = { x: nv.x, y: nv.y };
    if (ngam) {
      const dx = ngam.x - chan.x, dy = ngam.y - chan.y;
      const l = Math.hypot(dx, dy) || 1;
      return { vx: dx / l, vy: dy / l, xa: l };
    }
    const [hx, hy] = HUONG_VEC[nv.huong];
    if (HO.coNuocPhiaTruoc(nuoc, chan, hx, hy)) return { vx: hx, vy: hy, xa: null };
    const g = nuoc.ganNhat(chan.x, chan.y);
    if (!g) return null;
    const l = Math.hypot(g.x - chan.x, g.y - chan.y) || 1;
    return { vx: (g.x - chan.x) / l, vy: (g.y - chan.y) / l, xa: null };
  }
  function quang(ngam) {
    if (laO()) {
      const nuoc = canh.T.M.nuocO;
      const v = vecQuangO(ngam);
      const dich = v && HO.diemRoiPhao(nuoc, { x: nv.x, y: nv.y }, v.vx, v.vy, rng, v.xa, LE_PHAO_O);
      if (!dich) {
        moc.thongBao('Không có chỗ nước để quăng');
        return;
      }
      nv.datHuong(huongTheo(dich.x - nv.x, dich.y - nv.y));
      Object.assign(cau, { buoc: 'quang', t: 0, dich, bay: null, nuoc: nuoc.loai(dich.x, dich.y), phaoDich: null });
      nv.batDau('quang');
      return;
    }
    const laNuoc = canh.laNuocCua(canh.T.M);
    const chan = { x: nv.x, y: nv.y };
    const huong = ngam ? huongTheo(ngam.x - nv.x, ngam.y - nv.y) : huongRaNuoc(chan, nv.huong, laNuoc);
    nv.datHuong(huong);
    const dich = diemRoiPhao(chan, huong, laNuoc, rng, ngam);
    if (!dich) {
      moc.thongBao('Không có nước để quăng');
      return;
    }
    Object.assign(cau, { buoc: 'quang', t: 0, dich, bay: null, nuoc: dich.nuoc, phaoDich: null });
    nv.batDau('quang');
  }

  function nhanNut() {
    cau.dangGiu = true;
    if (cau.buoc === 'khong') batDauCau(null);
    else if (cau.buoc === 'can') {
      cau.buoc = 'keo';
      cau.t = 0;
      cau.tien = 0.18;
      cau.f = { x: phao.x, y: phao.y };
      nv.batDau('keo');
    }
  }
  const thaNut = () => { cau.dangGiu = false; };

  // xong phần đang dở (cá đang bay lên đầu thì vẫn vào giỏ) rồi cất cần
  function huyCau() {
    if (cau.buoc === 'khong') return;
    if (cau.buoc === 'len') vaoGio();
    const kq = cau.buoc === 'khoe' || cau.buoc === 'len' ? cau.kq : null;
    cau.buoc = 'khong';
    cau.kq = null;
    phao.visible = false;
    ca.visible = false;
    if (['quang', 'cho', 'can', 'keo', 'gioCa'].includes(nv.trangThai)) nv.batDau('dung');
    if (kq?.moKetQua) moc.baoCa?.(kq);
  }

  function vaoGio() {
    const c = cau.ca;
    cau.kq = { id: c.id, cm: cau.cm, ...moc.khiDuoc(c.id, cau.cm) };
    cau.buoc = 'khoe';
    cau.t = 0;
  }

  function layCa() {
    const id = moc.chonCa(canh.T.M.id, cau.nuoc);
    const c = moc.texCa(id);
    cau.ca = { id, ...c };
    cau.cm = c.cm ? Math.round(c.cm[0] + (c.cm[1] - c.cm[0]) * rng() ** 1.8) : null;
    cau.tu = { x: phao.x, y: phao.y };
    cau.buoc = 'len';
    cau.t = 0;
    cau.phaoDich = null;
    canh.gonNuoc(phao.x, phao.y, 1.6);
    ca.texture = c.tex;
    ca.scale.set(nv.huong === 'trai' ? -c.k : c.k, c.k);
    ca.rotation = 0;
    ca.visible = true;
    nv.batDau('gioCa');
  }

  function capNhatNguoiChoi(dt) {
    cau.t += dt;
    nv.dangKeo = cau.buoc === 'keo' && cau.dangGiu;
    const u = tl();
    if (cau.buoc === 'quang') {
      if (!cau.bay && cau.t >= MOC_THA_PHAO) {
        cau.bay = { tu: nv.ngonMin || nv.ngonCan(lopY) || { x: nv.x, y: nv.y - 80 * u }, t: 0 };
        phao.visible = true;
      }
      if (cau.bay) {
        cau.bay.t += dt;
        const kk = Math.min(1, cau.bay.t / 0.5);
        datPhao(phao, cau.bay.tu.x + (cau.dich.x - cau.bay.tu.x) * kk, cau.bay.tu.y + (cau.dich.y - cau.bay.tu.y) * kk - 70 * u * Math.sin(Math.PI * kk));
        if (kk >= 1) {
          canh.gonNuoc(cau.dich.x, cau.dich.y, 1.4);
          Object.assign(cau, { buoc: 'cho', t: 0, cho: ngauNhien(1.8, 4.2), phaoGoc: { x: cau.dich.x, y: cau.dich.y } });
          cau.rinh = [ngauNhien(0.6, cau.cho - 0.5), ngauNhien(0.6, cau.cho - 0.5)].filter(() => rng() < 0.8);
          nv.batDau('cho');
        }
      }
    } else if (cau.buoc === 'cho') {
      // phao nhấp nhô mượt (1 ô khi nổi, 3 ô khi cá rỉa)
      let lun = (laO() ? 1 : 0.8) * Math.sin(cau.t * 2.2);
      for (const rr of cau.rinh) {
        const d = cau.t - rr;
        if (d > 0 && d < 0.2) lun += (laO() ? 3 : 2.2) * Math.sin((d / 0.2) * Math.PI);
        if (d > 0 && d < dt) canh.gonNuoc(cau.phaoGoc.x, cau.phaoGoc.y, 0.6);
      }
      datPhao(phao, cau.phaoGoc.x, cau.phaoGoc.y + lun);
      if (cau.t >= cau.cho) {
        cau.buoc = 'can';
        cau.t = 0;
        nv.batDau('can');
        canh.gonNuoc(cau.phaoGoc.x, cau.phaoGoc.y, 1.2);
      }
    } else if (cau.buoc === 'can') {
      datPhao(phao, cau.phaoGoc.x + Math.sin(cau.t * 40) * (laO() ? 1 : 0.8), cau.phaoGoc.y + (laO() ? 3 : 4.5));
      if ((cau.t * 4) % 1 < dt * 4) canh.gonNuoc(cau.phaoGoc.x, cau.phaoGoc.y, 0.8);
      if (cau.t > CUA_SO_GIAT) {
        const d = nv.dinhDau(lopY);
        moc.chuBay(d.x, d.y, 'Cá chạy mất rồi!', 'nhat');
        Object.assign(cau, { buoc: 'cho', t: 0, cho: ngauNhien(1.5, 3.5), rinh: [] });
        nv.batDau('cho');
      }
    } else if (cau.buoc === 'keo') {
      cau.tien += cau.dangGiu ? 0.5 * dt : -0.13 * dt;
      // vị trí phao kéo lưu số lẻ (cau.f), phao vẽ ở ô nguyên: tiến theo giây đúng tốc độ, không bị làm tròn mỗi khung
      const f = cau.f || (cau.f = { x: phao.x, y: phao.y });
      if (!cau.phaoDich || Math.hypot(f.x - cau.phaoDich.x, f.y - cau.phaoDich.y) < 2 * u) {
        // phao kéo dần về phía bờ nhưng luôn nằm trên mặt nước
        const bo = { x: nv.x, y: nv.y - 30 * u };
        const keoVao = Math.min(0.55, cau.tien * 0.6);
        const goc = { x: cau.phaoGoc.x + (bo.x - cau.phaoGoc.x) * keoVao, y: cau.phaoGoc.y + (bo.y - cau.phaoGoc.y) * keoVao };
        const thu = [{ x: goc.x + ngauNhien(-20, 20) * u, y: goc.y + ngauNhien(-14, 14) * u }, goc, { x: f.x + ngauNhien(-8, 8) * u, y: f.y + ngauNhien(-6, 6) * u }];
        cau.phaoDich = thu.find((p) => trongNuoc(p.x, p.y)) || { x: f.x, y: f.y };
      }
      const dx = cau.phaoDich.x - f.x;
      const dy = cau.phaoDich.y - f.y;
      const d = Math.hypot(dx, dy) || 1;
      const b = Math.min(d, 55 * u * dt);
      f.x += (dx / d) * b;
      f.y += (dy / d) * b;
      datPhao(phao, f.x, f.y);
      if ((cau.t * 3) % 1 < dt * 3) canh.gonNuoc(phao.x, phao.y, 0.7);
      if (cau.tien >= 1) {
        cau.f = null;
        layCa();
      } else if (cau.tien <= 0) {
        const dd = nv.dinhDau(lopY);
        moc.chuBay(dd.x, dd.y, 'Tuột mất rồi!', 'nhat');
        Object.assign(cau, { buoc: 'cho', t: 0, cho: ngauNhien(1.5, 3.5), rinh: [], phaoGoc: { x: f.x, y: f.y }, phaoDich: null, f: null });
        nv.batDau('cho');
      }
    } else if (cau.buoc === 'len') {
      const kk = Math.min(1, cau.t / 0.6);
      const tren = nv.dinhDau(lopY);
      const dich = { x: tren.x, y: tren.y - 24 * u };
      datCa(ca, cau.tu.x + (dich.x - cau.tu.x) * kk, cau.tu.y + (dich.y - cau.tu.y) * kk - 80 * u * Math.sin(Math.PI * kk));
      ca.rotation = (1 - kk) * 2.4 * Math.PI;
      ca.zIndex = 1e6;
      if (kk >= 1) {
        ca.rotation = 0;
        vaoGio();
        const c = cau.ca;
        moc.chuBay(dich.x, dich.y - ca.height / 2 - 6, `+1 <b>${c.ten}</b> · ${cau.cm ? `${cau.cm} cm` : 'rác'}`, cau.cm ? '' : 'nhat');
      }
    } else if (cau.buoc === 'khoe') {
      const tren = nv.dinhDau(lopY);
      datCa(ca, tren.x, tren.y - 24 * u - 2 * u * Math.abs(Math.sin(cau.t * 5)));
      ca.zIndex = nv.y + 1;
      if (cau.t > 1.8) {
        ca.visible = false;
        cau.buoc = 'khong';
        nv.batDau('dung');
        const kq = cau.kq;
        cau.kq = null;
        if (kq?.moKetQua) moc.moKetQua(kq);
      }
    }
    phao.visible = BUOC_CO_PHAO.includes(cau.buoc) && (cau.buoc !== 'quang' || !!cau.bay);
  }

  // Dây câu từ ngọn cần (đúng chỗ đã vẽ ở lớp mịn: nguoi.ngonMin) tới chóp phao: đường cong mịn mảnh, võng xuống khi chờ.
  // Một nét tối rất nhạt dưới nét sáng để dây vẫn thấy trên nền cát sáng. MIN: khung vẽ của canh.js.
  function veDay(MIN, nguoi, p, buoc) {
    if (!BUOC_CO_PHAO.includes(buoc)) return;
    const ngon = nguoi.ngonMin;
    if (!ngon) return;
    const cuoi = p.visible ? { x: p.x, y: p.y + CHOP_PHAO * P() } : ngon;
    const chung = (buoc === 'keo' ? 0 : buoc === 'can' ? 4 : 16) * tl();
    const giua = { x: (ngon.x + cuoi.x) / 2, y: (ngon.y + cuoi.y) / 2 + chung };
    const g = MIN.g;
    const X = (x) => MIN.ox + MIN.k * x;
    const Y = (y) => MIN.oy + MIN.k * y;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.lineCap = 'round';
    g.beginPath();
    g.moveTo(X(ngon.x), Y(ngon.y));
    g.quadraticCurveTo(X(giua.x), Y(giua.y), X(cuoi.x), Y(cuoi.y));
    g.strokeStyle = 'rgba(42, 26, 20, 0.16)';
    g.lineWidth = 2.4 * MIN.pd;
    g.stroke();
    g.strokeStyle = 'rgba(250, 246, 236, 0.96)';
    g.lineWidth = 1.25 * MIN.pd;
    g.stroke();
  }

  function vePhao(MIN, p) {
    if (!p.visible) return;
    const k = MIN.k * P(); // px bitmap mỗi đơn vị phao
    MIN.g.setTransform(k, 0, 0, k, MIN.ox + MIN.k * p.x, MIN.oy + MIN.k * p.y);
    layBanPhao(1 / k).ve(MIN.g);
  }

  // ---------- người câu giả (đứng câu, đi lại) ----------
  const phuKien = new Map(); // người -> { p (phao), c (cá) }
  function ganNguoi(n) {
    const p = taoPhao();
    p.position.set(n.dich.x, n.dich.y);
    p.visible = true;
    const c = new Sprite();
    c.anchor.set(0.5);
    c.visible = false;
    lopY.addChild(c);
    Object.assign(n, { phao: p, ca: c, buoc: 'cho', t: ngauNhien(0, 10), hen: ngauNhien(12, 50) });
    phuKien.set(n, { p, c });
    n.nv.batDau('cho');
  }
  // bỏ phụ kiện của người không còn trong map đang chạy
  function donMap(M) {
    for (const [n, pk] of phuKien) {
      if (M.npcs.includes(n)) continue;
      pk.c.destroy();
      phuKien.delete(n);
    }
  }

  function capNhatNguoi(n, dt, thay) {
    if (!n.gia) return false;
    if (n.di) return capNhatDi(n, dt, thay);
    if (!n.phao) ganNguoi(n);
    const u = tl();
    n.t += dt;
    if (n.buoc === 'cho') {
      datPhao(n.phao, n.dich.x, n.dich.y + (laO() ? 1 : 0.8) * Math.sin(n.t * 2.2));
      if (n.t > n.hen) {
        Object.assign(n, { buoc: 'can', t: 0 });
        n.nv.batDau('can');
        if (thay) canh.gonNuoc(n.dich.x, n.dich.y, 1.1);
      }
    } else if (n.buoc === 'can') {
      datPhao(n.phao, n.dich.x + Math.sin(n.t * 40) * (laO() ? 1 : 0.8), n.dich.y + (laO() ? 3 : 4.5));
      if (n.t > 0.55) {
        Object.assign(n, { buoc: 'keo', t: 0 });
        n.nv.batDau('keo');
        n.nv.dangKeo = true;
      }
    } else if (n.buoc === 'keo') {
      const kk = Math.min(1, n.t / 1.6);
      const bo = { x: n.nv.x, y: n.nv.y - 30 * u };
      const x = n.dich.x + (bo.x - n.dich.x) * kk * 0.5 + Math.sin(n.t * 9) * 3 * u;
      const y = n.dich.y + (bo.y - n.dich.y) * kk * 0.5;
      if (trongNuoc(x, y)) datPhao(n.phao, x, y);
      if (thay && (n.t * 3) % 1 < dt * 3) canh.gonNuoc(n.phao.x, n.phao.y, 0.7);
      if (kk >= 1) {
        const id = moc.chonCa(canh.T.M.id, n.nuoc, true);
        const c = moc.texCa(id);
        const cm = c.cm ? Math.round(ngauNhien(c.cm[0], c.cm[1])) : null;
        n.ca.texture = c.tex;
        n.ca.scale.set(n.nv.huong === 'trai' ? -c.k : c.k, c.k);
        n.ca.visible = true;
        n.phao.visible = false;
        n.nv.dangKeo = false;
        n.nv.batDau('gioCa');
        n.anNhan = true;
        Object.assign(n, { buoc: 'gio', t: 0 });
        if (thay) {
          const d = n.nv.dinhDau(lopY);
          moc.chuBay(d.x, d.y - 40 * u, `+1 <b>${c.ten}</b>${cm ? ` · ${cm} cm` : ''}`, cm ? '' : 'nhat');
        }
        moc.khiNguoiDuoc?.(n, id, cm);
      }
    } else if (n.buoc === 'gio') {
      const tren = n.nv.dinhDau(lopY);
      datCa(n.ca, tren.x, tren.y - 24 * u - 2 * u * Math.abs(Math.sin(n.t * 5)));
      n.ca.zIndex = n.nv.y + 1;
      if (n.t > 1.8) {
        Object.assign(n, { buoc: 'quang', t: 0 });
        n.ca.visible = false;
        n.anNhan = false;
        n.nv.batDau('quang');
      }
    } else if (n.buoc === 'quang') {
      if (n.t > 0.75) {
        Object.assign(n, { buoc: 'cho', t: 0, hen: ngauNhien(20, 60) });
        n.phao.visible = true;
        if (thay) canh.gonNuoc(n.dich.x, n.dich.y, 1.2);
        n.nv.batDau('cho');
      }
    }
    // dây vẽ ở veMin (sau khi cần đã đặt ở lớp mịn)
    n.buocDay = n.buoc === 'gio' || n.buoc === 'quang' ? 'khong' : n.buoc;
    n.hienDay = !!thay;
    if (thay) n.nv.capNhat(dt, keoVe(n.phao));
    return true;
  }

  // Người đi lại (chỉ map lưới ô): chọn một điểm đến trong n.diem (sân, lối, quán do trang đặt), đi bằng A* với tốc độ như
  // người chơi, tới nơi thì đứng nghỉ một lúc rồi đi tiếp. Không chặn đường (chỉ người đứng câu mới chặn).
  function capNhatDi(n, dt, thay) {
    const M = canh.T.M;
    const ng = n.nv;
    const L = n.lo || (n.lo = { duong: [], nghi: ngauNhien(0.2, 5) });
    if (L.duong.length) {
      let con = HO.TOC_DO_O * dt;
      while (con > 1e-6 && L.duong.length) {
        const q = L.duong[0];
        const dx = q.x - ng.x, dy = q.y - ng.y;
        const d = Math.hypot(dx, dy);
        if (d <= con) {
          ng.position.set(q.x, q.y);
          con -= d;
          L.duong.shift();
          continue;
        }
        ng.datHuong(huongTheo(dx, dy));
        const b = HO.buocTruot(M.vaCham.chanDiDuoc, ng.x, ng.y, (dx / d) * con, (dy / d) * con);
        if (b) ng.position.set(b[0], b[1]);
        else L.duong = []; // kẹt: nghỉ rồi chọn điểm khác
        con = 0;
      }
      if (!L.duong.length) L.nghi = ngauNhien(1.5, 7);
    } else if ((L.nghi -= dt) <= 0 && n.diem?.length) {
      const p = n.diem[Math.floor(rng() * n.diem.length)];
      L.duong = M.f.timDuong(M.luoi, M.vaCham.chanDiDuoc, ng.x, ng.y, p.x, p.y) || [];
      if (!L.duong.length) L.nghi = ngauNhien(0.5, 2);
    }
    n.x = ng.x;
    n.y = ng.y;
    ng.zIndex = ng.y;
    ng.batDau(L.duong.length ? 'di' : 'dung');
    if (thay) ng.capNhat(dt);
    return true;
  }

  // chỗ câu cho người câu giả: điểm đứng, hướng, điểm rơi phao cố định (laNuoc = canh.laNuocCua(map đang dựng))
  function datNguoiGia(c, laNuoc, rngMap) {
    const huong = c.huong || 'xuong';
    const dung = c.tam;
    const dich = diemRoiPhao(dung, huong, laNuoc, rngMap);
    return dich ? { x: dung.x, y: dung.y, huong, dich: { x: dich.x, y: dich.y }, nuoc: dich.nuoc } : null;
  }

  // Chỗ câu cho người câu giả trên map lưới ô: đứng ở (x, y) (đi được, gần nước), quay về phía nước gần nhất, phao rơi cố định.
  function datNguoiGiaO(M, x, y, rngMap) {
    const g = M.nuocO.ganNhat(x, y);
    if (!g) return null;
    const huong = huongTheo(g.x - x, g.y - y);
    const [vx, vy] = HUONG_VEC[huong];
    const dich = HO.diemRoiPhao(M.nuocO, { x, y }, vx, vy, rngMap, null, LE_PHAO_O);
    return dich ? { x, y, huong, dich: { x: dich.x, y: dich.y }, nuoc: M.nuocO.loai(dich.x, dich.y) } : null;
  }

  // gọi mỗi khung từ canh (khiCapNhat): cập nhật người chơi rồi rig của người chơi
  function capNhat(dt) {
    if (cau.buoc !== 'khong') capNhatNguoiChoi(dt);
    nv.capNhat(dt, keoVe(phao));
  }

  // Lớp mịn: dây và phao của người chơi và người câu giả, trả về từng việc vẽ { z, hop, ve } để canh.js xếp theo y cùng cần câu và
  // vật trong cảnh (vật ở trước thì che dây, phao). z: dây = y của người, phao = y của phao; hop: hộp chứa (toạ độ thế giới).
  // Gọi mỗi khung từ canh (khiVeMin) SAU khi cần của mọi người đã đặt (cần cho biết ngọn cần, chỗ buộc dây).
  function dsMin(MIN, ds) {
    const them = (nguoi, p, buoc) => {
      if (!BUOC_CO_PHAO.includes(buoc)) return;
      const ngon = nguoi.ngonMin;
      if (!ngon) return;
      const px = P();
      const x0 = Math.min(ngon.x, p.visible ? p.x : ngon.x) - 6 * px;
      const x1 = Math.max(ngon.x, p.visible ? p.x : ngon.x) + 6 * px;
      const y0 = Math.min(ngon.y, p.visible ? p.y + CHOP_PHAO * px : ngon.y) - 4 * px;
      const y1 = Math.max(ngon.y, p.visible ? p.y + 4 * px : ngon.y) + 20 * tl();
      ds.push({ z: nguoi.y + (nguoi.huong === 'len' ? -0.5 : 0.5), hop: [x0, y0, x1, y1], ve: () => veDay(MIN, nguoi, p, buoc) });
      if (p.visible) ds.push({ z: p.y, hop: [p.x - 6 * px, p.y + CHOP_PHAO * px - 1, p.x + 6 * px, p.y + 4 * px], ve: () => vePhao(MIN, p) });
    };
    them(nv, phao, cau.buoc);
    for (const [n] of phuKien) {
      if (n.hienDay && n.phao && n.nv.visible) them(n.nv, n.phao, n.buocDay);
    }
  }

  return {
    cau, phao, nhanNut, thaNut, huyCau, batDauCau, capNhat, dsMin, capNhatNguoi, datNguoiGia, datNguoiGiaO, donMap,
    tienKeo: () => kep(cau.tien, 0, 1),
    dangCau: () => cau.buoc !== 'khong',
    viTriPhao: () => (phao.visible ? { x: phao.x, y: phao.y } : null),
  };
}
