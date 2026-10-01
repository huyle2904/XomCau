// Vòng câu cá trên cảnh map (dùng logic câu của bản xem trước GUI, trang 21): quăng, chờ (phao nhấp khi cá rỉa),
// cá cắn "!", giật trong cửa sổ, giữ để kéo, cá bay lên đầu, khoe rồi vào giỏ. Có cả người câu giả đứng ở chỗ câu.
// Mọi thứ vẽ trong cảnh (phao, dây, cá) đi theo lưới nghệ thuật: phao là sprite pixel cùng lưới nhân vật,
// dây câu là chuỗi ô 1 pixel nghệ thuật.
import { Graphics, Sprite, Texture } from '../vendor/pixi-8.21.0.min.js';
import { MOC_THA_PHAO } from '../man-hinh/rig-nhan-vat.js';
import { TAM_QUANG, diemRoiPhao, huongRaNuoc, huongTheo, kep } from './hinh-hoc.js';

export const CUA_SO_GIAT = 1.1; // giây được phép giật sau khi cá cắn
const BUOC_CO_PHAO = ['quang', 'cho', 'can', 'keo'];

// Phao pixel 7x9 ô (lưới nhân vật): đỏ trên, trắng lụa dưới, viền nâu than, cần nhô trên đỉnh. Neo ở mặt nước (hàng 6).
const HINH_PHAO = [
  '...v...',
  '...v...',
  '..vvv..',
  '.vdddv.',
  'vdsddv.',
  'vdddddv',
  'vtttttv',
  '.vtttv.',
  '..vvv..',
];
const MAU_PHAO = { v: '#3f2e2b', d: '#e8483c', s: '#ffb0a0', t: '#f6f2e8' };

function taoTexPhao() {
  const c = document.createElement('canvas');
  c.width = HINH_PHAO[0].length;
  c.height = HINH_PHAO.length;
  const g = c.getContext('2d');
  HINH_PHAO.forEach((dong, y) => [...dong].forEach((k, x) => {
    if (!MAU_PHAO[k]) return;
    g.fillStyle = MAU_PHAO[k];
    g.fillRect(x, y, 1, 1);
  }));
  const t = Texture.from(c);
  t.source.scaleMode = 'nearest';
  return t;
}

// canh: đối tượng trả về từ taoCanh. moc:
//   chonCa(mapId, nuocId) -> id loài; texCa(id) -> { tex, ten, cm } (ảnh trong cảnh, cỡ cm)
//   lyDoKhongCau() -> chuỗi lý do (giỏ đầy...) hoặc null; khiDuoc(id, cm) -> kết quả (để mở màn kết quả)
//   moKetQua(kq), chuBay(x, y, html, lop) (toạ độ thế giới), thongBao(chu), khiNguoiDuoc(nguoi, id, cm)
// Câu ở bất kỳ đâu chân cách mép nước không quá GAN_NUOC px (canh.ganNuoc), không cần đứng đúng ô chỗ câu.
export function taoCauCa(canh, moc) {
  const { nv, lopY, rig } = canh;
  const P = rig.pixel || 1;
  const texPhao = taoTexPhao();
  const rng = Math.random;
  const ngauNhien = (a, b) => a + rng() * (b - a);

  const taoPhao = () => {
    const s = new Sprite(texPhao);
    s.anchor.set(3.5 / 7, 6 / 9);
    s.scale.set(P);
    s.visible = false;
    return s;
  };
  const phao = taoPhao();
  const day = new Graphics();
  const ca = new Sprite();
  ca.anchor.set(0.5);
  ca.visible = false;
  lopY.addChild(phao, day, ca);

  const cau = { buoc: 'khong', t: 0, dich: null, bay: null, cho: 0, rinh: [], tien: 0, dangGiu: false, ca: null, cm: null, tu: null, phaoGoc: null, phaoDich: null, kq: null, nuoc: null };

  const trongNuoc = (x, y) => canh.trenNuoc(x, y);

  // ---------- người chơi ----------
  // Bắt đầu câu. `ngam` = điểm bấm trên mặt nước (tuỳ chọn): đang gần nước và điểm bấm trong tầm thì quăng luôn về
  // phía đó, không thì đi tới chỗ đứng gần điểm bấm nhất (đi được, sát nước) rồi quăng.
  function batDauCau(ngam = null) {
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
    if (canh.ganNuoc() && Math.hypot(ngam.x - nv.x, ngam.y - nv.y) <= TAM_QUANG[1] + 40) {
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

  function quang(ngam) {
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
    day.clear();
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
    day.clear();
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
    if (cau.buoc === 'quang') {
      if (!cau.bay && cau.t >= MOC_THA_PHAO) {
        cau.bay = { tu: nv.ngonCan(lopY) || { x: nv.x, y: nv.y - 80 }, t: 0 };
        phao.visible = true;
      }
      if (cau.bay) {
        cau.bay.t += dt;
        const kk = Math.min(1, cau.bay.t / 0.5);
        phao.position.set(cau.bay.tu.x + (cau.dich.x - cau.bay.tu.x) * kk, cau.bay.tu.y + (cau.dich.y - cau.bay.tu.y) * kk - 70 * Math.sin(Math.PI * kk));
        phao.zIndex = 1e6;
        if (kk >= 1) {
          canh.gonNuoc(cau.dich.x, cau.dich.y, 1.4);
          Object.assign(cau, { buoc: 'cho', t: 0, cho: ngauNhien(1.8, 4.2), phaoGoc: { x: cau.dich.x, y: cau.dich.y } });
          cau.rinh = [ngauNhien(0.6, cau.cho - 0.5), ngauNhien(0.6, cau.cho - 0.5)].filter(() => rng() < 0.8);
          nv.batDau('cho');
        }
      }
    } else if (cau.buoc === 'cho') {
      let lun = 0.8 * Math.sin(cau.t * 2.2);
      for (const r of cau.rinh) {
        const d = cau.t - r;
        if (d > 0 && d < 0.2) lun += 2.2 * Math.sin((d / 0.2) * Math.PI);
        if (d > 0 && d < dt) canh.gonNuoc(cau.phaoGoc.x, cau.phaoGoc.y, 0.6);
      }
      phao.position.set(cau.phaoGoc.x, cau.phaoGoc.y + lun);
      if (cau.t >= cau.cho) {
        cau.buoc = 'can';
        cau.t = 0;
        nv.batDau('can');
        canh.gonNuoc(cau.phaoGoc.x, cau.phaoGoc.y, 1.2);
      }
    } else if (cau.buoc === 'can') {
      phao.position.set(cau.phaoGoc.x + Math.sin(cau.t * 40) * 0.8, cau.phaoGoc.y + 4.5);
      if ((cau.t * 4) % 1 < dt * 4) canh.gonNuoc(cau.phaoGoc.x, cau.phaoGoc.y, 0.8);
      if (cau.t > CUA_SO_GIAT) {
        const d = nv.dinhDau(lopY);
        moc.chuBay(d.x, d.y, 'Cá chạy mất rồi!', 'nhat');
        Object.assign(cau, { buoc: 'cho', t: 0, cho: ngauNhien(1.5, 3.5), rinh: [] });
        nv.batDau('cho');
      }
    } else if (cau.buoc === 'keo') {
      cau.tien += cau.dangGiu ? 0.5 * dt : -0.13 * dt;
      if (!cau.phaoDich || Math.hypot(phao.x - cau.phaoDich.x, phao.y - cau.phaoDich.y) < 2) {
        // phao kéo dần về phía bờ nhưng luôn nằm trên mặt nước
        const bo = { x: nv.x, y: nv.y - 30 };
        const keoVao = Math.min(0.55, cau.tien * 0.6);
        const goc = { x: cau.phaoGoc.x + (bo.x - cau.phaoGoc.x) * keoVao, y: cau.phaoGoc.y + (bo.y - cau.phaoGoc.y) * keoVao };
        const thu = [{ x: goc.x + ngauNhien(-20, 20), y: goc.y + ngauNhien(-14, 14) }, goc, { x: phao.x + ngauNhien(-8, 8), y: phao.y + ngauNhien(-6, 6) }];
        cau.phaoDich = thu.find((p) => trongNuoc(p.x, p.y)) || { x: phao.x, y: phao.y };
      }
      const dx = cau.phaoDich.x - phao.x;
      const dy = cau.phaoDich.y - phao.y;
      const d = Math.hypot(dx, dy) || 1;
      const b = Math.min(d, 55 * dt);
      phao.position.set(phao.x + (dx / d) * b, phao.y + (dy / d) * b);
      phao.zIndex = phao.y;
      if ((cau.t * 3) % 1 < dt * 3) canh.gonNuoc(phao.x, phao.y, 0.7);
      if (cau.tien >= 1) layCa();
      else if (cau.tien <= 0) {
        const dd = nv.dinhDau(lopY);
        moc.chuBay(dd.x, dd.y, 'Tuột mất rồi!', 'nhat');
        Object.assign(cau, { buoc: 'cho', t: 0, cho: ngauNhien(1.5, 3.5), rinh: [], phaoGoc: { x: phao.x, y: phao.y }, phaoDich: null });
        nv.batDau('cho');
      }
    } else if (cau.buoc === 'len') {
      const kk = Math.min(1, cau.t / 0.6);
      const tren = nv.dinhDau(lopY);
      const dich = { x: tren.x, y: tren.y - 24 };
      ca.position.set(cau.tu.x + (dich.x - cau.tu.x) * kk, cau.tu.y + (dich.y - cau.tu.y) * kk - 80 * Math.sin(Math.PI * kk));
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
      ca.position.set(tren.x, tren.y - 24 - 2 * Math.abs(Math.sin(cau.t * 5)));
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
    if (phao.visible && cau.buoc !== 'quang') phao.zIndex = phao.y;
  }

  // Dây câu từ ngọn cần tới phao: chuỗi ô 1 pixel nghệ thuật của nhân vật, võng xuống khi chờ.
  function veDay(g, nguoi, p, buoc) {
    g.clear();
    if (!BUOC_CO_PHAO.includes(buoc)) return;
    const ngon = nguoi.ngonCan(lopY);
    if (!ngon) return;
    const cuoi = p.visible ? { x: p.x, y: p.y - 4 * P } : ngon;
    const chung = buoc === 'keo' ? 0 : buoc === 'can' ? 4 : 16;
    const giua = { x: (ngon.x + cuoi.x) / 2, y: (ngon.y + cuoi.y) / 2 + chung };
    canh.veCongPixel(g, ngon, giua, cuoi, P, 0xfbf6e8, 0.9);
    g.zIndex = nguoi.huong === 'len' ? nguoi.y - 0.5 : nguoi.y + 0.5;
  }

  // ---------- người câu giả (logic của trang 21) ----------
  const phuKien = new Map(); // người -> { phao, day, ca }
  function ganNguoi(n) {
    const p = taoPhao();
    p.position.set(n.dich.x, n.dich.y);
    p.visible = true;
    const d = new Graphics();
    const c = new Sprite();
    c.anchor.set(0.5);
    c.visible = false;
    lopY.addChild(p, d, c);
    Object.assign(n, { phao: p, day: d, ca: c, buoc: 'cho', t: ngauNhien(0, 10), hen: ngauNhien(12, 50) });
    phuKien.set(n, { p, d, c });
    n.nv.batDau('cho');
  }
  // bỏ phụ kiện của người không còn trong map đang chạy
  function donMap(M) {
    for (const [n, pk] of phuKien) {
      if (M.npcs.includes(n)) continue;
      pk.p.destroy();
      pk.d.destroy();
      pk.c.destroy();
      phuKien.delete(n);
    }
  }

  function capNhatNguoi(n, dt, thay) {
    if (!n.gia) return false;
    if (!n.phao) ganNguoi(n);
    n.t += dt;
    if (n.buoc === 'cho') {
      n.phao.position.set(n.dich.x, n.dich.y + 0.8 * Math.sin(n.t * 2.2));
      if (n.t > n.hen) {
        Object.assign(n, { buoc: 'can', t: 0 });
        n.nv.batDau('can');
        if (thay) canh.gonNuoc(n.dich.x, n.dich.y, 1.1);
      }
    } else if (n.buoc === 'can') {
      n.phao.position.set(n.dich.x + Math.sin(n.t * 40) * 0.8, n.dich.y + 4.5);
      if (n.t > 0.55) {
        Object.assign(n, { buoc: 'keo', t: 0 });
        n.nv.batDau('keo');
        n.nv.dangKeo = true;
      }
    } else if (n.buoc === 'keo') {
      const kk = Math.min(1, n.t / 1.6);
      const bo = { x: n.nv.x, y: n.nv.y - 30 };
      const x = n.dich.x + (bo.x - n.dich.x) * kk * 0.5 + Math.sin(n.t * 9) * 3;
      const y = n.dich.y + (bo.y - n.dich.y) * kk * 0.5;
      if (trongNuoc(x, y)) n.phao.position.set(x, y);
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
          moc.chuBay(d.x, d.y - 40, `+1 <b>${c.ten}</b>${cm ? ` · ${cm} cm` : ''}`, cm ? '' : 'nhat');
        }
        moc.khiNguoiDuoc?.(n, id, cm);
      }
    } else if (n.buoc === 'gio') {
      const tren = n.nv.dinhDau(lopY);
      n.ca.position.set(tren.x, tren.y - 24 - 2 * Math.abs(Math.sin(n.t * 5)));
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
    n.phao.zIndex = n.phao.y;
    if (thay) {
      n.nv.capNhat(dt, n.phao.visible ? n.phao.position : undefined);
      veDay(n.day, n.nv, n.phao, n.buoc === 'gio' || n.buoc === 'quang' ? 'khong' : n.buoc);
    } else n.day.clear();
    return true;
  }

  // chỗ câu cho người câu giả: điểm đứng, hướng, điểm rơi phao cố định (laNuoc = canh.laNuocCua(map đang dựng))
  function datNguoiGia(c, laNuoc, rngMap) {
    const huong = c.huong || 'xuong';
    const dung = c.tam;
    const dich = diemRoiPhao(dung, huong, laNuoc, rngMap);
    return dich ? { x: dung.x, y: dung.y, huong, dich: { x: dich.x, y: dich.y }, nuoc: dich.nuoc } : null;
  }

  // gọi mỗi khung từ canh (khiCapNhat): cập nhật người chơi rồi rig của người chơi
  function capNhat(dt) {
    if (cau.buoc !== 'khong') capNhatNguoiChoi(dt);
    nv.capNhat(dt, phao.visible ? phao.position : undefined);
    veDay(day, nv, phao, cau.buoc);
  }

  return {
    cau, phao, nhanNut, thaNut, huyCau, batDauCau, capNhat, capNhatNguoi, datNguoiGia, donMap,
    tienKeo: () => kep(cau.tien, 0, 1),
    dangCau: () => cau.buoc !== 'khong',
    viTriPhao: () => (phao.visible ? { x: phao.x, y: phao.y } : null),
  };
}
