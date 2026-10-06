// Vòng câu cá trên cảnh map. Người chơi: giữ nút để lấy đà (thước lực chạy lên xuống), thả để quăng (thả trong vạch vàng là
// quăng đẹp); chờ: phao nhấp là cá rỉa (giật lúc này cá sợ bỏ đi, chờ lại), phao chìm hẳn là cá cắn, có cửa sổ giật ngắn (cá
// hiếm ngắn hơn), trễ thì cá chạy; kéo: giữ để cuộn, nhả khi cá giãy, căng quá sức cần thì đứt dây (mất cá, mất mồi), chùng lâu
// thì cá sổng; đủ tiến độ thì cá bay lên đầu, khoe rồi vào giỏ. Luật và số chung ở luat-cau.js; số riêng của loài (`keo`), cần,
// mồi ở du-lieu.json. Mỗi lần đổi bước gọi moc.khiDoiBuoc(buoc, thongTin) (quang, cho, can, keo, len, khoe, khong, dut, song)
// và phát tiếng qua am-thanh.js. Người câu giả (đứng câu, đi lại) chạy vòng giản lược, không có minigame.
// Cá giơ lên là diễn viên mềm trong cảnh (lọc mịn, không làm tròn về ô). Phao và dây câu: vẽ mịn, khử răng cưa ở lớp mịn
// của canh.js (Canvas2D ở độ phân giải thiết bị, toạ độ thế giới không làm tròn; hàm dsMin): phao tròn hai màu có chóp nhấp
// nhô mượt, chìm xuống khi cá rỉa, cắn; dây là đường cong mảnh khoảng 1 đến 1,5 px thiết bị từ ngọn cần tới chóp phao, võng
// khi chùng, ửng đỏ khi sắp đứt.
import { Graphics, Sprite } from './vendor/pixi-8.21.0.min.js';
import { amThanh } from './am-thanh.js';
import { Ghi } from './can-cau.js';
import { CHO, KEO, MU_CM, cuaSoGiat, lucNap, lucRia, taoTranKeo, thaQuang, thoiGianCho } from './luat-cau.js';
import { MOC_THA_PHAO, THOI_QUANG } from './rig-nhan-vat.js';
import { HUONG_VEC, TAM_QUANG, diemRoiPhao, huongRaNuoc, huongTheo8, laLen, laTrai } from './hinh-hoc.js';
import * as HO from './hinh-hoc-o.js';

const BUOC_CO_PHAO = ['quang', 'cho', 'can', 'keo', 'dut', 'song'];
const BUOC_CO_DAY = ['quang', 'cho', 'can', 'keo', 'song'];

// Phao vẽ mịn, đơn vị "pixel nhân vật" (P() đơn vị thế giới): bóng tròn đỏ trên, trắng lụa dưới, que có chóp, viền nâu than; gốc
// toạ độ ở mặt nước. `px`: độ dài 1 px thiết bị theo đơn vị này, để nét viền luôn khoảng 1 px.
const R_PHAO = 3.2;
const TAM_PHAO = -0.8;
const CHOP_PHAO = TAM_PHAO - R_PHAO - 2.7; // đỉnh que phao, chỗ buộc dây
// Phao chìm: dời xuống `chim` x CHIM_PHAO và cắt phần dưới DAY_PHAO (đáy bóng phao lúc nổi), nên chìm hẳn chỉ còn chóp que.
const DAY_PHAO = 3;
const CHIM_PHAO = 7;
// Màu phao: thường đỏ trên trắng lụa dưới; phao ngọc (sinh vật khe nứt cắn, tai-lieu/thiet-ke/khe-nut.md mục 4.5) ngọc trên, vàng
// kim tuyến dưới.
const MAU_PHAO = {
  thuong: { tren: 0xe8483c, duoi: 0xf6f2e8, sang: 0xffb0a0 },
  ngoc: { tren: 0x22aeb0, duoi: 0xf0c254, sang: 0x86e3d8 },
};
function veLenPhao(c, px, m = MAU_PHAO.thuong) {
  const vien = Math.max(px * 1.05, 0.28);
  const NET = 0x3b2a22;
  c.ellipse(0.2, 1.7, R_PHAO * 1.3, R_PHAO * 0.4).fill({ color: 0x14424a, alpha: 0.3 });
  // que phao: thân sáng, đầu màu trên
  c.roundRect(-0.6, CHOP_PHAO, 1.2, 3.3, 0.5).fill({ color: m.duoi }).stroke({ color: NET, width: vien, join: 'round' });
  c.roundRect(-0.6, CHOP_PHAO, 1.2, 1.5, 0.5).fill({ color: m.tren });
  // bóng phao: màu dưới, màu trên
  c.circle(0, TAM_PHAO, R_PHAO).fill({ color: m.duoi });
  c.moveTo(-R_PHAO, TAM_PHAO).arc(0, TAM_PHAO, R_PHAO, Math.PI, 0).closePath().fill({ color: m.tren });
  c.ellipse(-1.05, TAM_PHAO - 1.35, 0.95, 0.55).fill({ color: m.sang, alpha: 0.9 });
  c.moveTo(-R_PHAO + 0.15, TAM_PHAO).lineTo(R_PHAO - 0.15, TAM_PHAO).stroke({ color: NET, width: vien * 0.8, alpha: 0.55 });
  c.circle(0, TAM_PHAO, R_PHAO).stroke({ color: NET, width: vien, join: 'round' });
}
const banPhao = {};
const pxPhao = {};
// hình phao dùng chung (mỗi kiểu màu một bản), dựng lại khi đổi cỡ màn (px bitmap mỗi đơn vị phao) để nét viền vẫn khoảng 1 px
function layBanPhao(px, kieu = 'thuong') {
  if (!banPhao[kieu] || Math.abs(px - pxPhao[kieu]) > pxPhao[kieu] * 0.02) {
    banPhao[kieu]?.destroy();
    pxPhao[kieu] = px;
    banPhao[kieu] = new Ghi();
    veLenPhao(banPhao[kieu], px, MAU_PHAO[kieu]);
  }
  return banPhao[kieu];
}
// Điểm phao: chỉ giữ trạng thái (x, y, visible, chim 0..1, mo: độ đậm); `position` trả về chính nó để dùng như một Point.
class DiemPhao {
  constructor() {
    this.x = 0;
    this.y = 0;
    this.visible = false;
    this.chim = 0;
    this.mo = 1;
    this.ngoc = false; // phao ngọc: sinh vật khe nứt đang cắn, kéo
    this.position = this;
  }

  set(x, y) {
    this.x = x;
    this.y = y;
  }
}

// canh: đối tượng trả về từ taoCanh. moc:
//   chonCa(mapId, nuocId, { gia, dep, phao }) -> id loài (phao: điểm phao, cho sự kiện theo vùng); doKho(id) -> { hiem, keo }
//   heSoCho(id, phao) -> nhân thời gian chờ cá cắn (sự kiện làm cá cắn nhanh, su-kien.js; không có thì 1)
//   muCm(nuocId, mu) -> số mũ cỡ cá: cm = min + (max - min) x u^muCm, mu là số mũ thường (MU_CM 1,8, cá nhỏ nhiều hơn); con nước
//   (con-nuoc.js) đổi số mũ ở sông, đồ uống nước mía (quan-nuoc.js) nhân thêm
//   canDung() -> chỉ số cần đang dùng (luat-cau.js chiSoCan); moiDung() -> mồi đang dùng hoặc null (hết mồi)
//   texCa(id) -> { tex, ten, cm, k } (ảnh trong cảnh, cỡ cm); matMoi() (cá đã cắn câu mà đứt dây, sổng)
//   lyDoKhongCau() -> chuỗi lý do (giỏ đầy...) hoặc null; khiDuoc(id, cm, ve) -> kết quả (để mở màn kết quả)
//   mayChu() -> true khi kinh tế do máy chủ quyết (kinh-te.js): loài, cm lấy từ vé; xinVe({ map, nuoc, dep, phao }) -> Promise
//   { ve, loai, cm } | null (đã báo lỗi); xongVe(ve, kq): 'dut' | 'song' | 'huy-keo' | 'huy' (cá lên thì khiDuoc gửi 'duoc')
//   truocCau(): ngay trước khi bắt đầu một lượt câu (lấy đà, bấm mặt nước) khi đang không câu; choi.js cho xuống xe
//   laNgoc(id) -> true nếu loài là sinh vật khe nứt (phao ngọc, chuông đồng lúc cắn)
//   moKetQua(kq), baoCa(kq), chuBay(x, y, html, lop) (toạ độ thế giới), thongBao(chu), khiNguoiDuoc(nguoi, id, cm)
//   khiDoiBuoc(buoc, thongTin): mỗi lần người chơi đổi bước (hợp đồng tai-lieu/quy-trinh-agent/dot-cai-thien-1.md)
// Câu ở bất kỳ đâu chân cách mép nước không quá GAN_NUOC px thì câu được (canh.ganNuoc), không cần đứng đúng ô chỗ câu.
// Hai hệ đơn vị: map cũ (px thế giới, phao và dây cỡ 1 ô map = HO.PX_O px) và map lưới ô (ô, phao rơi theo luật
// map/README.md mục 5: cách chân 36-96 ô, nước câu được trong đa giác nuoc của map). Số đo của map cũ nhân `tl()` (ô mỗi
// px thế giới cũ, = 1 / HO.PX_O) khi chạy trên map lưới ô.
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
  const am = (ten, tc) => amThanh.phat(ten, tc);

  // phao ở lớp mịn (không phải sprite trong cảnh): chỉ giữ vị trí, hình vẽ ở dsMin
  const taoPhao = () => new DiemPhao();
  const phao = taoPhao();
  const ca = new Sprite();
  ca.anchor.set(0.5);
  ca.visible = false;
  lopY.addChild(ca);

  // Bóng cá dưới nước (map lưới ô): con đang tới phao hiện bóng một màu, dài theo cỡ con đó trong cảnh (cá to bóng to), bơi từ
  // xa lại gần phao trước lần rỉa đầu, nằm dưới phao lúc rỉa, cắn và kéo; rác không bơi nên không có bóng. Bóng là hình pixel
  // trên lưới ô map, độ đậm đều như bóng dưới chân, nằm trên mặt nước và dưới gợn nước (lớp ngay trước gonSong của canh.js).
  const bongCa = new Graphics();
  canh.theGioi.addChildAt(bongCa, canh.theGioi.getChildIndex(lopY) - 1);
  const MAU_BONG_CA = { color: 0x0c2c44, alpha: 0.32 };

  // buoc: khong, nap (đang lấy đà), quang, cho, can, keo, len, khoe, dut, song. loai: id con đang ở dưới phao (chọn khi phao
  // rơi), keo: độ khó của nó, can: chỉ số cần lúc quăng, tran: trận kéo (luat-cau.js), luc, dep: lực và quăng đẹp, bong: bóng
  // cá dưới nước.
  const cau = {
    buoc: 'khong', t: 0, dich: null, bay: null, cho: 0, rinh: [], dangGiu: false, ca: null, cm: null, tu: null, phaoGoc: null,
    phaoDich: null, f: null, kq: null, nuoc: null, luc: 0, dep: false, loai: null, hiem: null, keo: null, can: null, cuaSo: 0,
    tran: null, phaKeo: null, giatHut: 0, hen: 0, bong: null, ve: null, cmVe: null, soVe: 0, dangXin: false,
  };
  const veCa = () => (cau.loai ? { id: cau.loai, hiem: cau.hiem } : {});
  function datBongCa() {
    cau.bong = null;
    if (!laO() || cau.hiem === 'rac') return;
    const c = moc.texCa(cau.loai);
    const dai = Math.max(8, Math.round(c.tex.width * c.k * 0.6));
    const g = cau.phaoGoc;
    const a0 = rng() * Math.PI * 2;
    let tu = null;
    for (let i = 0; i < 8 && !tu; i++) {
      const a = a0 + (i * Math.PI) / 4;
      const p = { x: g.x + Math.cos(a) * (16 + dai * 0.6), y: g.y + Math.sin(a) * (10 + dai * 0.3) };
      if (trongNuoc(p.x, p.y)) tu = p;
    }
    cau.bong = { tu: tu || { x: g.x, y: g.y }, dai, x: g.x, y: g.y, huong: 1, toi: Math.max(0.8, (cau.rinh[0] ?? cau.cho) - 0.3) };
  }
  // thân elip (mỗi hàng một dải ô) và đuôi quạt sau thân, đầu quay theo `huong` (+1 phải, -1 trái)
  function veThanBong(cx, cy, dai, huong) {
    const rx = Math.max(3, Math.round(dai * 0.4)), ry = Math.max(1, Math.round(dai * 0.13));
    for (let y = -ry; y <= ry; y++) {
      const w = Math.round(rx * Math.sqrt(1 - (y / (ry + 0.5)) ** 2));
      bongCa.rect(cx - w, cy + y, 2 * w + 1, 1);
    }
    const duoi = Math.max(2, Math.round(dai * 0.18));
    for (let i = 1; i <= duoi; i++) {
      const h = Math.round((i / duoi) * ry * 1.1);
      bongCa.rect(cx - huong * (rx + i), cy - h, 1, 2 * h + 1);
    }
    bongCa.fill(MAU_BONG_CA);
  }
  function veBongCa() {
    bongCa.clear();
    const b = cau.bong;
    if (!b || !['cho', 'can', 'keo'].includes(cau.buoc)) return;
    let x = phao.x, y = phao.y;
    if (cau.buoc === 'cho') {
      const kk = Math.min(1, cau.t / b.toi);
      const e = kk * kk * (3 - 2 * kk);
      x = b.tu.x + (cau.phaoGoc.x - b.tu.x) * e;
      y = b.tu.y + (cau.phaoGoc.y - b.tu.y) * e + (1 - 0.7 * e) * Math.sin(cau.t * 2.6) * 3;
    }
    if (Math.abs(x - b.x) > 0.05) b.huong = x > b.x ? 1 : -1;
    b.x = x;
    b.y = y;
    // đầu cá ở chỗ phao, thân lùi nửa thân về phía sau; bóng nằm thấp hơn mặt nước một chút
    veThanBong(Math.round(x - b.huong * b.dai * 0.35), Math.round(y + 2), b.dai, b.huong);
  }
  function doiBuoc(buoc, thongTin = {}) {
    cau.buoc = buoc;
    cau.t = 0;
    moc.khiDoiBuoc?.(buoc, thongTin);
  }

  // chỗ phao đứng được: map cũ là mặt nước; map lưới ô là nước câu được ở điểm phao và cả hình phao
  const trongNuoc = (x, y) => {
    if (!laO()) return canh.trenNuoc(x, y);
    const nuoc = canh.T.M.nuocO;
    const px = Math.round(x), py = Math.round(y);
    return nuoc.cau(px, py) && nuoc.cau(px, py - LE_PHAO_O.y) && nuoc.cau(px - LE_PHAO_O.x, py) && nuoc.cau(px + LE_PHAO_O.x, py);
  };
  const dauNguoi = () => nv.dinhDau(lopY);
  const chuTrenDau = (html) => {
    const d = dauNguoi();
    moc.chuBay(d.x, d.y, html, 'nhat');
  };

  // ---------- người chơi ----------
  // Bấm mặt nước. `ngam` = điểm bấm: đang gần nước và điểm bấm trong tầm thì quăng luôn về phía đó (lực vừa, không thước),
  // không thì đi tới chỗ đứng gần điểm bấm nhất (đi được, sát nước) rồi quăng. Phao đang chìm (cá cắn) thì bấm nước là giật.
  function batDauCau(ngam = null) {
    // cá đã lên (đang bay lên đầu hoặc đang giơ khoe): bấm mặt nước lúc này không quăng lại, để cá vào giỏ và màn kết quả
    // (thẻ cá lần đầu, kỷ lục) vẫn hiện; quăng lại sẽ ghi đè bước câu làm mất thẻ, hoặc mất luôn cá nếu còn đang bay lên.
    // Đang lấy đà, đang kéo, vừa đứt dây hay sổng cũng bỏ qua (không bỏ con cá đang kéo vì một cú chạm nhầm).
    if (['len', 'khoe', 'nap', 'keo', 'dut', 'song'].includes(cau.buoc)) return;
    if (cau.buoc === 'khong') moc.truocCau?.(); // đang cưỡi xe thì xuống xe rồi câu
    if (cau.buoc === 'can') {
      giat();
      return;
    }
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
      quang(null, KHONG_NAP);
      return;
    }
    if (canh.ganNuoc() && Math.hypot(ngam.x - nv.x, ngam.y - nv.y) <= (laO() ? HO.QUANG_XA * 1.25 : TAM_QUANG[1] + 40)) {
      quang(ngam, KHONG_NAP);
      return;
    }
    const p = canh.diemDungCau(ngam.x, ngam.y, true); // chỗ đó có người thật đứng thì đứng cạnh họ, không khít
    if (!p) {
      moc.thongBao('Không tới gần chỗ nước đó được');
      return;
    }
    canh.diToiDiem(p.x, p.y, () => quang(ngam, KHONG_NAP));
  }
  const KHONG_NAP = { luc: 0.55, dep: false, tVung: 0 }; // quăng không qua thước lực (bấm mặt nước): lực vừa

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

  // Bắt đầu lấy đà: quay mặt về phía sẽ quăng, giữ cần ra sau; thước lực chạy tới khi thả nút (thaNut).
  function batDauNap() {
    moc.truocCau?.();
    const ly = moc.lyDoKhongCau?.();
    if (ly) {
      moc.thongBao(ly);
      return;
    }
    if (!canh.ganNuoc()) {
      moc.thongBao('Lại gần nước để câu');
      return;
    }
    if (laO()) {
      const v = vecQuangO(null);
      if (!v) {
        moc.thongBao('Không có chỗ nước để quăng');
        return;
      }
      nv.datHuong(huongTheo8(v.vx, v.vy));
    } else {
      nv.datHuong(huongRaNuoc({ x: nv.x, y: nv.y }, nv.huong, canh.laNuocCua(canh.T.M)));
    }
    cau.buoc = 'nap';
    cau.t = 0;
    nv.batDau('nap');
  }

  // Quăng. ngam: điểm bấm trên nước (hoặc null: theo hướng đang quay, xa theo lực); { luc, dep }: lực 0..1 và quăng đẹp;
  // tVung: phần cú vung đã làm lúc lấy đà (tư thế quăng chạy tiếp từ đó).
  function quang(ngam, { luc, dep, tVung }) {
    const can = moc.canDung();
    let dich;
    if (laO()) {
      const nuoc = canh.T.M.nuocO;
      const v = vecQuangO(ngam);
      const xa = v && (ngam ? v.xa : HO.QUANG_GAN + luc * (HO.QUANG_XA * can.xa - HO.QUANG_GAN));
      dich = v && HO.diemRoiPhao(nuoc, { x: nv.x, y: nv.y }, v.vx, v.vy, rng, xa, LE_PHAO_O);
      if (dich) Object.assign(dich, { nuoc: nuoc.loai(dich.x, dich.y), z: nuoc.z?.(dich.x, dich.y) ?? null });
    } else {
      const laNuoc = canh.laNuocCua(canh.T.M);
      const chan = { x: nv.x, y: nv.y };
      const huong = ngam ? huongTheo8(ngam.x - nv.x, ngam.y - nv.y) : huongRaNuoc(chan, nv.huong, laNuoc);
      const [hx, hy] = HUONG_VEC[huong];
      const xa = TAM_QUANG[0] + luc * (TAM_QUANG[1] * can.xa - TAM_QUANG[0]);
      dich = diemRoiPhao(chan, huong, laNuoc, rng, ngam || { x: chan.x + hx * xa, y: chan.y + hy * xa });
    }
    if (!dich) {
      moc.thongBao(laO() ? 'Không có chỗ nước để quăng' : 'Không có nước để quăng');
      // đang lấy đà thì cất cần; đang chờ mà bấm quăng sang chỗ không có nước thì giữ nguyên phao cũ
      if (cau.buoc === 'nap') ketThuc();
      return;
    }
    nv.datHuong(huongTheo8(dich.x - nv.x, dich.y - nv.y));
    Object.assign(cau, { dich, bay: null, nuoc: dich.nuoc, phaoDich: null, luc, dep, can, loai: null, hiem: null, tran: null });
    phao.chim = 0;
    phao.z = dich.z ?? null; // nước nằm trong hình vật (miệng giếng): phao vẽ sau thân vật
    phao.mo = 1;
    nv.batDau('quang');
    nv.tTrangThai = tVung;
    doiBuoc('quang', { luc, dep, ngam: !!ngam });
    cau.t = tVung;
    am('quang');
    if (dep) chuTrenDau('<b>Quăng đẹp!</b>');
  }

  // Phao vừa rơi hoặc cá vừa bỏ đi: chọn con kế tiếp dưới phao, thời gian chờ, các lần rỉa, cửa sổ giật. Map không có loài nào
  // (chonCa trả null) thì báo, cất cần và trả false để vòng câu không kẹt.
  // Chế độ máy chủ: phao rơi thì xin vé (máy chủ gieo loài, cm); trong lúc chờ vé phao nổi, chưa cắn (cau.cho vô cùng). Cá bỏ đi,
  // chậm tay, nước động thì dùng tiếp vé đó (cùng loài), chỉ tính lại thời gian chờ.
  function choCa(them = 0, moi = false) {
    phao.ngoc = false;
    if (moc.mayChu?.()) {
      if (!moi && cau.ve) return datCho(cau.loai, them);
      if (!moi && cau.dangXin) return true;
      dongVe('huy');
      const so = ++cau.soVe;
      Object.assign(cau, { loai: null, hiem: null, cho: Infinity, rinh: [], ve: null, cmVe: null, dangXin: true });
      moc.xinVe({ map: canh.T.M.id, nuoc: cau.nuoc, dep: cau.dep, phao: cau.phaoGoc }).then((r) => {
        if (so !== cau.soVe || cau.buoc !== 'cho') {
          if (r?.ve) moc.xongVe(r.ve, 'huy');
          return;
        }
        cau.dangXin = false;
        if (!r) return ketThuc({ lyDo: 'khongVe' });
        cau.ve = r.ve;
        cau.cmVe = r.cm;
        datCho(r.loai, them, cau.t);
      });
      return true;
    }
    const id = moc.chonCa(canh.T.M.id, cau.nuoc, { dep: cau.dep, phao: cau.phaoGoc });
    if (!id) {
      moc.thongBao('Chỗ này chưa có cá nào');
      ketThuc({ lyDo: 'khongCa' });
      return false;
    }
    return datCho(id, them);
  }
  // loài dưới phao đã biết: độ khó, thời gian chờ, các lần rỉa, cửa sổ giật. t0: giây của bước chờ lúc này (vé về giữa lúc chờ);
  // gọi trước doiBuoc('cho') thì 0 vì bước chờ tính lại từ 0.
  function datCho(id, them, t0 = 0) {
    cau.loai = id;
    const d = moc.doKho(id);
    cau.hiem = d.hiem;
    cau.keo = d.keo;
    const cho = thoiGianCho(moc.moiDung(), cau.dep, rng, them) * (moc.heSoCho?.(id, cau.phaoGoc) ?? 1);
    cau.cho = t0 + cho;
    cau.rinh = lucRia(cau.keo, cho, rng).map((t) => t0 + t);
    cau.cuaSo = cuaSoGiat(cau.keo, cau.can);
    datBongCa();
    return true;
  }
  // vé máy chủ của lượt đang dở: báo kết quả một lần rồi bỏ
  function dongVe(kq) {
    if (!cau.ve) return;
    moc.xongVe(cau.ve, kq);
    cau.ve = null;
  }

  function nhanNut() {
    cau.dangGiu = true;
    if (cau.buoc === 'khong') batDauNap();
    else if (cau.buoc === 'cho') giatSom();
    else if (cau.buoc === 'can') giat();
  }
  function thaNut() {
    cau.dangGiu = false;
    if (cau.buoc === 'nap') quang(null, { ...thaQuang(cau.t), tVung: Math.min(cau.t, THOI_QUANG.vung) });
  }

  // Giật khi phao chưa chìm hẳn: cá sợ bỏ đi, chờ con khác lâu hơn một chút.
  function giatSom() {
    chuTrenDau('Giật sớm quá, cá sợ chạy rồi!');
    canh.gonNuoc(cau.phaoGoc.x, cau.phaoGoc.y, 1);
    if (!choCa(CHO.soThem)) return;
    cau.giatHut = 0.3;
    phao.chim = 0;
    nv.batDau('keo');
    doiBuoc('cho', { lyDo: 'giatSom' });
  }

  // Giật trúng lúc phao chìm: móc được cá, vào trận kéo.
  function giat() {
    cau.tran = taoTranKeo(cau.keo, cau.can, rng);
    cau.f = { x: phao.x, y: phao.y };
    cau.phaoDich = null;
    cau.phaKeo = null;
    cau.hen = 0;
    phao.chim = 0;
    canh.gonNuoc(phao.x, phao.y, 1.4);
    nv.batDau('keo');
    doiBuoc('keo', veCa());
    am('keo', { muc: 1 });
  }

  // xong phần đang dở (cá đang bay lên đầu thì vẫn vào giỏ) rồi cất cần; cá đang kéo dở thì mất cá và mất mồi (giuMoi: không mất
  // mồi, như bị giật điện ở npc-dong.js: chỉ mất lượt câu đang dở)
  function huyCau({ giuMoi = false } = {}) {
    if (cau.buoc === 'khong') return;
    if (cau.buoc === 'len') vaoGio();
    if (cau.buoc === 'keo' && !giuMoi) {
      moc.matMoi?.();
      dongVe('huy-keo');
    }
    const kq = cau.buoc === 'khoe' ? cau.kq : null;
    cau.kq = null;
    ca.visible = false;
    ketThuc({ lyDo: 'huy' });
    if (kq?.moKetQua) moc.baoCa?.(kq);
  }
  // Nước động (npc-dong.js): phao đang chờ thì cá dưới phao bỏ chạy, chọn con khác và thời gian chờ mới (heSoCho lúc này đã tính
  // nước động). Trả true khi phao đang chờ.
  function caChay(chu) {
    if (cau.buoc !== 'cho') return false;
    chuTrenDau(chu);
    if (choCa()) doiBuoc('cho', { lyDo: 'caChay' });
    return true;
  }
  function ketThuc(thongTin = {}) {
    cau.soVe += 1; // vé đang xin dở (trả về sau) thì huỷ
    cau.dangXin = false;
    dongVe('huy');
    phao.visible = false;
    phao.chim = 0;
    phao.mo = 1;
    phao.ngoc = false;
    cau.tran = null;
    cau.bong = null;
    bongCa.clear();
    nv.cangDay = null;
    nv.dangKeo = false;
    if (['nap', 'quang', 'cho', 'can', 'keo', 'gioCa'].includes(nv.trangThai)) nv.batDau('dung');
    doiBuoc('khong', thongTin);
  }

  function vaoGio() {
    const c = cau.ca;
    cau.kq = { id: c.id, cm: cau.cm, ...moc.khiDuoc(c.id, cau.cm, cau.ve) };
    cau.ve = null;
    doiBuoc('khoe', { ...veCa(), cm: cau.cm, kq: cau.kq });
    if (['hiem', 'quy', 'huyen-thoai', 'than-thoai'].includes(cau.hiem)) am('duocHiem', { hiem: cau.hiem });
    else am('duoc');
  }

  function layCa() {
    const id = cau.loai;
    const c = moc.texCa(id);
    cau.ca = { id, ...c };
    cau.cm = cau.ve ? cau.cmVe : c.cm ? Math.round(c.cm[0] + (c.cm[1] - c.cm[0]) * rng() ** (moc.muCm?.(cau.nuoc, MU_CM) ?? MU_CM)) : null;
    cau.tu = { x: phao.x, y: phao.y };
    cau.phaoDich = null;
    cau.tran = null;
    nv.cangDay = null;
    nv.dangKeo = false;
    canh.gonNuoc(phao.x, phao.y, 1.6);
    ca.texture = c.tex;
    ca.scale.set(laTrai(nv.huong) ? -c.k : c.k, c.k);
    ca.rotation = 0;
    ca.visible = true;
    nv.batDau('gioCa');
    doiBuoc('len', { ...veCa(), cm: cau.cm });
  }

  function dutDay() {
    moc.matMoi?.();
    dongVe('dut');
    chuTrenDau('<b>Đứt dây!</b> Mất cá, mất mồi');
    canh.gonNuoc(phao.x, phao.y, 1.4);
    am('dutDay');
    cau.tu = { x: phao.x, y: phao.y };
    nv.cangDay = null;
    nv.dangKeo = false;
    nv.batDau('cho');
    doiBuoc('dut', veCa());
  }
  function song() {
    moc.matMoi?.();
    dongVe('song');
    chuTrenDau('Dây chùng, <b>cá sổng mất rồi!</b>');
    canh.gonNuoc(phao.x, phao.y, 1.6);
    am('song');
    cau.tu = { x: phao.x, y: phao.y };
    nv.cangDay = null;
    nv.dangKeo = false;
    nv.batDau('cho');
    doiBuoc('song', veCa());
  }

  // Phao lúc kéo: dần vào bờ theo tiến độ, lúc cá giãy lao ngang sang phía `huong` của trận kéo, luôn nằm trên mặt nước.
  function diPhaoKeo(dt, T) {
    const u = tl();
    const f = cau.f || (cau.f = { x: phao.x, y: phao.y });
    const bo = { x: nv.x, y: nv.y - 30 * u };
    const keoVao = Math.min(0.55, T.tien * 0.6);
    const goc = { x: cau.phaoGoc.x + (bo.x - cau.phaoGoc.x) * keoVao, y: cau.phaoGoc.y + (bo.y - cau.phaoGoc.y) * keoVao };
    const doiPha = cau.phaKeo !== T.pha;
    cau.phaKeo = T.pha;
    if (doiPha || !cau.phaoDich || Math.hypot(f.x - cau.phaoDich.x, f.y - cau.phaoDich.y) < 2 * u) {
      const vx = bo.x - goc.x, vy = bo.y - goc.y;
      const l = Math.hypot(vx, vy) || 1;
      const ngang = T.pha === 'giay' ? 18 * P() * T.huong : 0;
      const muc = { x: goc.x - (vy / l) * ngang, y: goc.y + (vx / l) * ngang };
      const thu = [
        { x: muc.x + ngauNhien(-8, 8) * u, y: muc.y + ngauNhien(-6, 6) * u }, muc,
        { x: goc.x + ngauNhien(-20, 20) * u, y: goc.y + ngauNhien(-14, 14) * u }, goc,
        { x: f.x + ngauNhien(-8, 8) * u, y: f.y + ngauNhien(-6, 6) * u },
      ];
      cau.phaoDich = thu.find((p) => trongNuoc(p.x, p.y)) || { x: f.x, y: f.y };
    }
    const dx = cau.phaoDich.x - f.x;
    const dy = cau.phaoDich.y - f.y;
    const d = Math.hypot(dx, dy) || 1;
    const b = Math.min(d, (T.pha === 'giay' ? 95 : 55) * u * dt);
    f.x += (dx / d) * b;
    f.y += (dy / d) * b;
    // cá sắp giãy: phao giật lắc nhẹ báo trước
    const lac = T.pha === 'bao' ? Math.sin(cau.t * 46) * 0.8 * P() : 0;
    datPhao(phao, f.x + lac, f.y);
    const nhip = T.pha === 'giay' ? 7 : T.pha === 'bao' ? 5 : 3;
    if ((cau.t * nhip) % 1 < dt * nhip) canh.gonNuoc(phao.x, phao.y, T.pha === 'giay' ? 1.1 : 0.7);
  }

  function capNhatNguoiChoi(dt) {
    cau.t += dt;
    nv.dangKeo = cau.buoc === 'keo' && cau.dangGiu;
    const u = tl();
    if (cau.buoc === 'nap') {
      // giữ quá lâu vẫn quăng được: thước lực cứ chạy lên xuống
    } else if (cau.buoc === 'quang') {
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
          cau.phaoGoc = { x: cau.dich.x, y: cau.dich.y };
          if (choCa(0, true)) {
            nv.batDau('cho');
            doiBuoc('cho', { lyDo: 'phaoRoi' });
            am('phaoRoi');
          }
        }
      }
    } else if (cau.buoc === 'cho') {
      if (cau.giatHut > 0 && (cau.giatHut -= dt) <= 0) nv.batDau('cho');
      // phao nhấp nhô mượt (1 ô); cá rỉa thì chìm nửa bóng trong chốc lát
      const lun = (laO() ? 1 : 0.8) * Math.sin(cau.t * 2.2);
      let chim = 0;
      for (const rr of cau.rinh) {
        const d = cau.t - rr;
        if (d > 0 && d < CHO.ria) chim = Math.max(chim, 0.45 * Math.sin((d / CHO.ria) * Math.PI));
        if (d > 0 && d < dt) {
          canh.gonNuoc(cau.phaoGoc.x, cau.phaoGoc.y, 0.6);
          am('ria');
        }
      }
      phao.chim = chim;
      datPhao(phao, cau.phaoGoc.x, cau.phaoGoc.y + lun);
      if (cau.t >= cau.cho) {
        nv.batDau('can');
        canh.gonNuoc(cau.phaoGoc.x, cau.phaoGoc.y, 1.2);
        doiBuoc('can', veCa());
        am('can', { hiem: cau.hiem });
        // sinh vật khe nứt cắn: phao ngọc tới hết lượt kéo, chuông đồng (vòng gợn ngọc vẽ ở an-mung.js)
        phao.ngoc = !!moc.laNgoc?.(cau.loai);
        if (phao.ngoc) am('chuongNgoc');
        if (cau.can.tuCan) giat(); // Cần Khương Tử Nha: cá tự cắn câu
      }
    } else if (cau.buoc === 'can') {
      // phao chìm hẳn, chỉ còn chóp que rung
      phao.chim = Math.min(1, cau.t / 0.12);
      datPhao(phao, cau.phaoGoc.x + Math.sin(cau.t * 40) * 0.5 * P(), cau.phaoGoc.y);
      if ((cau.t * 4) % 1 < dt * 4) canh.gonNuoc(cau.phaoGoc.x, cau.phaoGoc.y, 0.8);
      if (cau.t > cau.cuaSo) {
        chuTrenDau('Chậm tay, cá chạy mất rồi!');
        if (choCa()) {
          phao.chim = 0;
          nv.batDau('cho');
          doiBuoc('cho', { lyDo: 'tre' });
        }
      }
    } else if (cau.buoc === 'keo') {
      const T = cau.tran;
      const kq = T.capNhat(dt, cau.dangGiu);
      nv.cangDay = T.cang;
      diPhaoKeo(dt, T);
      // tiếng máy quay khi cuộn, tiếng dây rít khi căng gần đứt
      if (cau.dangGiu && (cau.hen -= dt) <= 0) {
        cau.hen = 0.09;
        am('keo', { muc: cau.can.cuon / 1.6 });
      }
      if (T.cang >= KEO.nguy - 0.1) am('cangDay', { muc: Math.min(1, (T.cang - KEO.nguy + 0.1) / 0.25) });
      if (kq === 'len') {
        cau.f = null;
        layCa();
      } else if (kq === 'dut') dutDay();
      else if (kq === 'song') song();
    } else if (cau.buoc === 'dut') {
      // dây đứt: phao trôi ra xa và mờ dần
      const kk = Math.min(1, cau.t / 1);
      const vx = cau.tu.x - nv.x, vy = cau.tu.y - nv.y;
      const l = Math.hypot(vx, vy) || 1;
      datPhao(phao, cau.tu.x + (vx / l) * 10 * P() * kk, cau.tu.y + (vy / l) * 10 * P() * kk + Math.sin(cau.t * 2.2));
      phao.mo = 1 - kk;
      if (cau.t >= 1.1) ketThuc(veCa());
    } else if (cau.buoc === 'song') {
      // cá sổng: phao nổi lên rồi được cuốn về ngọn cần
      const kk = Math.min(1, cau.t / 0.7);
      const ngon = nv.ngonMin || dauNguoi();
      datPhao(phao, cau.tu.x + (ngon.x - cau.tu.x) * kk * kk, cau.tu.y + (ngon.y - cau.tu.y) * kk * kk);
      phao.mo = kk < 0.8 ? 1 : (1 - kk) / 0.2;
      if (cau.t >= 0.75) ketThuc(veCa());
    } else if (cau.buoc === 'len') {
      const kk = Math.min(1, cau.t / 0.6);
      const tren = dauNguoi();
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
      const tren = dauNguoi();
      datCa(ca, tren.x, tren.y - 24 * u - 2 * u * Math.abs(Math.sin(cau.t * 5)));
      ca.zIndex = nv.y + 1;
      if (cau.t > 1.8) {
        ca.visible = false;
        const kq = cau.kq;
        cau.kq = null;
        ketThuc(veCa());
        if (kq?.moKetQua) moc.moKetQua(kq);
      }
    }
    phao.visible = BUOC_CO_PHAO.includes(cau.buoc) && (cau.buoc !== 'quang' || !!cau.bay);
    veBongCa();
  }

  // Dây câu từ ngọn cần (đúng chỗ đã vẽ ở lớp mịn: nguoi.ngonMin) tới chóp phao: đường cong mịn mảnh, võng `vong` đơn vị rig
  // (dây chùng thì võng nhiều), `do` 0..1: ửng đỏ khi sắp đứt. Một nét tối rất nhạt dưới nét sáng để dây vẫn thấy trên nền cát
  // sáng. MIN: khung vẽ của canh.js.
  function veDay(MIN, nguoi, p, vong, doDay = 0) {
    const ngon = nguoi.ngonMin;
    if (!ngon) return;
    const cuoi = p.visible ? { x: p.x, y: p.y + (CHOP_PHAO + (p.chim || 0) * CHIM_PHAO) * P() } : ngon;
    const giua = { x: (ngon.x + cuoi.x) / 2, y: (ngon.y + cuoi.y) / 2 + vong * tl() };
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
    g.strokeStyle = doDay > 0 ? `rgba(250, ${Math.round(246 - 120 * doDay)}, ${Math.round(236 - 150 * doDay)}, 0.96)` : 'rgba(250, 246, 236, 0.96)';
    g.lineWidth = 1.25 * MIN.pd;
    g.stroke();
  }

  function vePhao(MIN, p) {
    if (!p.visible) return;
    const k = MIN.k * P(); // px bitmap mỗi đơn vị phao
    const g = MIN.g;
    const chim = p.chim || 0;
    const rieng = chim > 0 || p.mo < 1;
    if (rieng) g.save();
    g.setTransform(k, 0, 0, k, MIN.ox + MIN.k * p.x, MIN.oy + MIN.k * p.y);
    if (chim > 0) {
      g.beginPath();
      g.rect(-3 * R_PHAO, CHOP_PHAO - 2, 6 * R_PHAO, DAY_PHAO - CHOP_PHAO + 2);
      g.clip();
      g.translate(0, chim * CHIM_PHAO);
    }
    if (p.mo < 1) g.globalAlpha = Math.max(0, p.mo);
    layBanPhao(1 / k, p.ngoc ? 'ngoc' : 'thuong').ve(g);
    if (rieng) g.restore();
  }

  // ---------- người câu giả (đứng câu, đi lại) ----------
  // Vòng giản lược: chờ, cá cắn, kéo 1,6 giây, giơ cá rồi quăng lại; thỉnh thoảng sổng cá (chữ bay khi đang thấy).
  const phuKien = new Map(); // người -> { p (phao), c (cá) }
  const SONG_NGUOI_GIA = 0.15;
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
  // Người câu giả đứng câu đang chờ, cắn, kéo thì thu cần, nghỉ `giay` giây rồi quăng lại (npc-dong.js: bị giật điện, nước động
  // làm cá chạy). Trả true khi có thu cần.
  function nghiNguoiGia(n, giay) {
    if (!n.phao || !['cho', 'can', 'keo'].includes(n.buoc)) return false;
    n.phao.visible = false;
    n.phao.chim = 0;
    n.nv.dangKeo = false;
    Object.assign(n, { buoc: 'gio', t: 1.8 - giay });
    n.nv.batDau('cho');
    return true;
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
      n.phao.chim = Math.min(1, n.t / 0.12);
      datPhao(n.phao, n.dich.x + Math.sin(n.t * 40) * 0.5 * P(), n.dich.y);
      if (n.t > 0.55) {
        n.phao.chim = 0;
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
      // sổng (hoặc map không có loài nào cho người giả): giơ tay không rồi quăng lại
      const id = kk >= 1 && rng() >= SONG_NGUOI_GIA ? moc.chonCa(canh.T.M.id, n.nuoc, { gia: true, phao: n.dich }) : null;
      if (kk >= 1 && !id) {
        n.nv.dangKeo = false;
        Object.assign(n, { buoc: 'gio', t: 1.2 });
        n.phao.visible = false;
        n.nv.batDau('cho');
        if (thay) {
          const d = n.nv.dinhDau(lopY);
          moc.chuBay(d.x, d.y - 10 * u, 'Sổng rồi!', 'nhat');
        }
      } else if (kk >= 1) {
        const c = moc.texCa(id);
        const cm = c.cm ? Math.round(ngauNhien(c.cm[0], c.cm[1])) : null;
        n.ca.texture = c.tex;
        n.ca.scale.set(laTrai(n.nv.huong) ? -c.k : c.k, c.k);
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
    // dây vẽ ở dsMin (sau khi cần đã đặt ở lớp mịn)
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
        ng.datHuong(huongTheo8(dx, dy));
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
    const huong = huongTheo8(g.x - x, g.y - y);
    const [vx, vy] = HUONG_VEC[huong];
    const dich = HO.diemRoiPhao(M.nuocO, { x, y }, vx, vy, rngMap, null, LE_PHAO_O);
    return dich ? { x, y, huong, dich: { x: dich.x, y: dich.y }, nuoc: M.nuocO.loai(dich.x, dich.y) } : null;
  }

  // gọi mỗi khung từ canh (khiCapNhat): cập nhật người chơi rồi rig của người chơi
  function capNhat(dt) {
    if (cau.buoc !== 'khong') capNhatNguoiChoi(dt);
    nv.capNhat(nv.trangThai === 'di' ? dt * canh.nhipDi() : dt, keoVe(phao)); // đi chậm bằng cần thì chân bước chậm theo
  }

  // Lớp mịn: dây và phao của người chơi và người câu giả, trả về từng việc vẽ { z, hop, ve } để canh.js xếp theo y cùng cần câu và
  // vật trong cảnh (vật ở trước thì che dây, phao). z: dây = y của người, phao = y của phao; hop: hộp chứa (toạ độ thế giới).
  // Gọi mỗi khung từ canh (khiVeMin) SAU khi cần của mọi người đã đặt (cần cho biết ngọn cần, chỗ buộc dây).
  // vong: độ võng dây (đơn vị rig, null = không có dây), doDay: 0..1 dây ửng đỏ.
  function themMin(MIN, ds, nguoi, p, vong, doDay = 0) {
    const ngon = nguoi.ngonMin;
    const px = P();
    if (vong != null && ngon) {
      const x0 = Math.min(ngon.x, p.visible ? p.x : ngon.x) - 6 * px;
      const x1 = Math.max(ngon.x, p.visible ? p.x : ngon.x) + 6 * px;
      const y0 = Math.min(ngon.y, p.visible ? p.y + CHOP_PHAO * px : ngon.y) - 4 * px;
      const y1 = Math.max(ngon.y, p.visible ? p.y + 4 * px : ngon.y) + Math.max(20, vong) * tl();
      ds.push({ z: nguoi.y + (laLen(nguoi.huong) ? -0.5 : 0.5), hop: [x0, y0, x1, y1], ve: () => veDay(MIN, nguoi, p, vong, doDay) });
    }
    if (p.visible) ds.push({ z: p.z ?? p.y, hop: [p.x - 6 * px, p.y + CHOP_PHAO * px - 1, p.x + 6 * px, p.y + 4 * px], ve: () => vePhao(MIN, p) });
  }
  function dsMin(MIN, ds) {
    const them = (nguoi, p, vong, doDay = 0) => themMin(MIN, ds, nguoi, p, vong, doDay);
    const b = cau.buoc;
    let vong = null, doDay = 0;
    if (b === 'keo' && cau.tran) {
      // dây võng khi chùng, thẳng khi căng; ửng đỏ từ ngưỡng nguy hiểm tới lúc đứt
      vong = 14 * Math.max(0, 1 - cau.tran.cang / 0.45);
      doDay = Math.max(0, Math.min(1, (cau.tran.cang - KEO.nguy) / (1 - KEO.nguy)));
    } else if (BUOC_CO_DAY.includes(b)) vong = b === 'can' ? 4 : b === 'song' ? 10 : 16;
    if (BUOC_CO_PHAO.includes(b)) them(nv, phao, vong, doDay);
    for (const [n] of phuKien) {
      if (n.hienDay && n.phao && n.nv.visible && BUOC_CO_PHAO.includes(n.buocDay)) them(n.nv, n.phao, n.buocDay === 'keo' ? 0 : n.buocDay === 'can' ? 4 : 16);
    }
  }

  return {
    cau, phao, nhanNut, thaNut, huyCau, caChay, batDauCau, capNhat, dsMin, capNhatNguoi, nghiNguoiGia, datNguoiGia, datNguoiGiaO, donMap,
    // dây và phao của người chơi khác trong phòng (choi-chung.js): p = { x, y, visible }, vong như trên
    themDayPhao: themMin,
    // trạng thái cho GUI vòng câu (gui-cau.js) và kiểm tra tự động: lực đang nạp, trận kéo đang chạy
    lucNap: () => (cau.buoc === 'nap' ? lucNap(cau.t) : null),
    tranKeo: () => (cau.buoc === 'keo' ? cau.tran : null),
    dangCau: () => cau.buoc !== 'khong',
    viTriPhao: () => (phao.visible ? { x: phao.x, y: phao.y } : null),
  };
}
