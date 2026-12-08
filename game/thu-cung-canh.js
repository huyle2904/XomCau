// Diễn viên thú cưng pixel B (vat-pham/README.md mục Thú cưng): dùng chung cho thú của mình, của người câu giả và người chơi thật.
// Chủ là một NhanVat của cảnh (x, y, huong, trangThai, visible, alpha, destroyed); toạ độ theo đơn vị map (ô trên map lưới ô).
// Đi theo: thú bước lại đúng vệt chân của chủ (chỗ chủ đã đứng được nên không lội nước, không xuyên vật), cách sau một quãng,
// tốc độ bám theo phần vệt còn dư nên đi đều, không đi rồi đứng. Chủ dừng: thú ra ngồi cạnh (bên không quay ra nước, không đè
// người khác, đường thẳng tới đó đi được); chủ câu thì ngồi canh, nghỉ lâu thì nằm, thỉnh thoảng xin ăn, chủ giơ cá thì nhảy.
// Tên thú là nhãn HTML kiểu tên người (nhỏ hơn một bậc), đặt sau camera mỗi khung.
// Hình: atlas mỗi loài (vat-pham/cong-cu/dung_thu_cung.py), 2 px sprite mỗi ô, lọc nearest (loc-pixel.js), 5 hướng vẽ (hướng có
// 'phai' lật hướng 'trai'), neo làm tròn về nửa ô như người pixel.
import { Assets, Container, Rectangle, Sprite, Texture } from './vendor/pixi-8.21.0.min.js';
import { PX_O } from './hinh-hoc-o.js';
import { huongTheo8, huongVe, laPhai } from './hinh-hoc.js';
import { dangKyPixel } from './loc-pixel.js';

const DANG_CAU = new Set(['nap', 'quang', 'cho', 'can', 'keo']);
const TOC_TOI_DA = 175; // ô/giây khi bám vệt (người đi 126); chủ cưỡi xe thì nhân hệ số tốc độ của xe (tocDo trong khoá xe)
const TOC_RA_CANH = 80; // ô/giây khi ra chỗ ngồi cạnh
const CACH = 24; // ô: quãng vệt giữa thú và chân chủ lúc đi
const BAM = 6; // 1/giây: tốc độ = phần vệt dư x BAM
const CANH = [[26, 6], [22, -8], [0, 22]]; // ô: chỗ ngồi cạnh (dx theo bên đã chọn), ưu tiên ngang vai
const XA_NGUOI = 16; // ô: chỗ ngồi không sát chân người khác hay thú khác
const DICH_CHUYEN = 180; // ô: chủ nhảy xa hơn chừng này một khung (cổng, xe buýt, đặt lại chỗ) thì thú hiện lại cạnh chủ
const GAN_TEN = 160; // px thế giới cũ (nhân tl): tên thú của người khác chỉ hiện khi gần mình, như tên người câu giả
const BUOC_CHAN = 7; // ô mỗi nhịp bước: đổi khung đi theo quãng đã đi, không theo giờ
const NHIN_TRUOC = 8; // ô: hướng đi lấy theo điểm vệt cách chừng này (vệt chủ dày 2 ô nên hướng từng đoạn chớp qua lại)
const O_PX = 0.5; // ô mỗi px sprite

export async function taoThuCungCanh({ canh, VP, lopNhan, hienTen = () => true }) {
  const dsPet = new Map(VP.banDongHanh.map((p) => [p.id, p]));
  const tocXe = new Map((VP.xe || []).map((x) => [x.id, x.tocDo])); // chủ đang cưỡi xe (NhanVat.xe của xe-ve.js): thú chạy theo kịp
  const mem = !!canh.rigMem;
  let oPx = O_PX;
  const tex = {};
  if (mem) {
    const meta = await (await fetch(new URL('../vat-pham/anh/thu-cung-mem/thu-cung-mem.json', import.meta.url).href, { cache: 'no-cache' })).json();
    oPx = 1 / (meta.pxMoiO || 4);
    const urls = [...dsPet.keys()].map((id) => new URL(`../${meta.loai[id].anh}`, import.meta.url).href);
    const atlas = await Assets.load(urls);
    for (const p of dsPet.values()) {
      const m = meta.loai[p.id];
      const src = atlas[new URL(`../${m.anh}`, import.meta.url).href].source;
      src.scaleMode = 'linear';
      src.autoGenerateMipmaps = true;
      tex[p.id] = {};
      for (const [tt, hs] of Object.entries(m.khung)) {
        tex[p.id][tt] = {};
        for (const [h, k] of Object.entries(hs)) tex[p.id][tt][h] = { t: new Texture({ source: src, frame: new Rectangle(k[0], k[1], k[2], k[3]) }), k };
      }
    }
  } else {
    const url = (file) => new URL(`../vat-pham/${file}`, import.meta.url).href;
    for (const p of dsPet.values()) if (!p.anh) throw new Error(`Chưa dựng ảnh thú cưng ${p.id}: chạy vat-pham/cong-cu/dung_thu_cung.py`);
    const atlas = await Assets.load([...dsPet.values()].map((p) => url(p.anh)));
    for (const p of dsPet.values()) {
      const src = atlas[url(p.anh)].source;
      dangKyPixel(src);
      tex[p.id] = {};
      for (const [tt, hs] of Object.entries(p.khung)) {
        tex[p.id][tt] = {};
        for (const [h, k] of Object.entries(hs)) tex[p.id][tt][h] = { t: new Texture({ source: src, frame: new Rectangle(k[0], k[1], k[2], k[3]) }), k };
      }
    }
  }
  const actors = new Map();
  const u = () => PX_O * canh.tl(); // đơn vị map mỗi ô

  function bo(key) {
    const q = actors.get(key);
    if (!q) return;
    q.root.destroy({ children: true });
    q.nhan.remove();
    actors.delete(key);
  }
  function dat(key, pet, nv) {
    if (!pet || !dsPet.has(pet.id) || !nv || nv.destroyed) return bo(key);
    let q = actors.get(key);
    if (q && q.id !== pet.id) {
      bo(key);
      q = null;
    }
    if (!q) {
      const root = new Container();
      const bong = new Sprite(canh.texBong);
      bong.anchor.set(0.5);
      bong.blendMode = 'multiply';
      const sprite = new Sprite();
      root.addChild(bong, sprite);
      canh.lopY.addChild(root);
      const nhan = document.createElement('div');
      nhan.className = 'ten-nv thu';
      nhan.hidden = true;
      lopNhan.appendChild(nhan);
      q = {
        id: pet.id, key, nv, root, bong, sprite, nhan, x: nv.x, y: nv.y, px: nv.x, py: nv.y, map: null,
        vet: [], v: 0, buoc: 0, che: 'theo', cho: null, dung: null, idle: 0, time: 0, vui: 0, viec: null, h: nv.huong || 'xuong',
        truoc: '', khung: '', di: false,
      };
      actors.set(key, q);
      // cỡ bóng theo bề ngang lúc ngồi hướng xuống (1 lần mỗi con)
      q.rongBong = (tex[pet.id].ngoi.xuong.k[2]) * oPx * 0.85;
    }
    q.nv = nv;
    const ten = String(pet.ten || '').slice(0, 16);
    if (q.nhan.textContent !== ten) q.nhan.textContent = ten;
  }

  // Đường thẳng (ax, ay) -> (bx, by) đi được với hộp chân của người (rộng hơn thú), kiểm mỗi 2 ô. boQua: bỏ đoạn đầu trong chừng
  // đó (chân người câu giả đứng yên tự chặn ô dưới chân mình, xem canh.js chanThem).
  function thang(ax, ay, bx, by, boQua = 0) {
    const l = Math.hypot(bx - ax, by - ay);
    const n = Math.ceil(l / (2 * u()));
    for (let i = 1; i <= n; i++) {
      if ((l * i) / n < boQua) continue;
      if (!canh.chanDiDuoc(ax + ((bx - ax) * i) / n, ay + ((by - ay) * i) / n)) return false;
    }
    return true;
  }
  // Chỗ ngồi cạnh chủ: bên không quay ra nước (chủ quay trái thì ngồi bên phải); quay lên, xuống thì giữ bên thú đang ở.
  function choCanh(q) {
    const n = q.nv;
    const M = canh.T.M;
    const h = n.huong || 'xuong';
    const ben = h.includes('trai') ? 1 : h.includes('phai') ? -1 : q.x >= n.x ? 1 : -1;
    const k = u();
    const thu = [];
    for (const [dx, dy] of CANH) for (const s of dx ? [ben, -ben] : [1]) thu.push({ x: n.x + dx * s * k, y: n.y + dy * k });
    const xa = (p) => M.npcs.every((o) => o.an || o.nv === n || Math.hypot(o.nv.x - p.x, o.nv.y - p.y) >= XA_NGUOI * k)
      && Math.hypot(canh.nv.x - p.x, canh.nv.y - p.y) >= (canh.nv === n ? 0 : XA_NGUOI * k)
      && [...actors.values()].every((o) => o === q || o.che !== 'canh' || !o.cho || Math.hypot(o.cho.x - p.x, o.cho.y - p.y) >= XA_NGUOI * k * 0.8);
    return thu.find((p) => canh.chanDiDuoc(p.x, p.y) && thang(n.x, n.y, p.x, p.y, 8 * k) && xa(p)) || null;
  }
  // Đặt thú cạnh chủ ngay (mới dẫn, đổi map, qua cổng, chủ hiện lại sau khi khuất), vệt bắt đầu từ chân chủ. Không có chỗ trống
  // cạnh chủ thì chưa hiện (không đặt đè lên chân chủ), khung sau thử lại.
  function datLai(q) {
    const n = q.nv;
    const p = choCanh(q);
    if (!p) return false;
    Object.assign(q, { x: p.x, y: p.y, px: n.x, py: n.y, vet: [], v: 0, viec: null, che: 'canh', cho: p, dung: { x: n.x, y: n.y }, map: canh.T.M });
    return true;
  }
  // Đi quãng d dọc vệt (các điểm q.vet nối tới chân chủ), bỏ điểm đã qua; trả hướng đi (8 hướng, nhìn tới điểm vệt cách NHIN_TRUOC
  // ô hoặc chân chủ) hoặc null nếu không đi.
  function diDocVet(q, d) {
    let di = false;
    while (d > 0 && q.vet.length) {
      const p = q.vet[0];
      const dx = p.x - q.x, dy = p.y - q.y;
      const l = Math.hypot(dx, dy);
      if (l < 1e-6) {
        q.vet.shift();
        continue;
      }
      di = true;
      if (l <= d) {
        q.x = p.x;
        q.y = p.y;
        q.vet.shift();
        d -= l;
      } else {
        q.x += (dx / l) * d;
        q.y += (dy / l) * d;
        d = 0;
      }
    }
    if (!di) return null;
    const xa = NHIN_TRUOC * u();
    const t = q.vet.find((p) => Math.hypot(p.x - q.x, p.y - q.y) >= xa) || q.nv;
    return Math.hypot(t.x - q.x, t.y - q.y) > 1e-6 ? huongTheo8(t.x - q.x, t.y - q.y) : null;
  }
  const dai = (q) => {
    let s = 0, a = q;
    for (const p of q.vet) {
      s += Math.hypot(p.x - a.x, p.y - a.y);
      a = p;
    }
    return s + Math.hypot(q.nv.x - a.x, q.nv.y - a.y);
  };

  function lamViec(key) {
    const q = actors.get(key);
    if (!q) return;
    const k = u();
    let nuoc = null;
    if (dsPet.get(q.id).net.rac) {
      // vịt: lạch bạch qua bờ, bơi tới ô nước câu được gần nhất (cách không quá 70 ô), vào sâu thêm 6 ô rồi lặn
      const g = canh.T.M?.nuocO?.ganNhat(q.x, q.y);
      const l = g ? Math.hypot(g.x - q.x, g.y - q.y) : Infinity;
      if (l > 70 * k) return;
      const sau = l > 0 ? 6 * k / l : 0;
      nuoc = { x: g.x + (g.x - q.x) * sau, y: g.y + (g.y - q.y) * sau };
      if (!canh.trenNuoc(nuoc.x, nuoc.y)) nuoc = g;
    }
    q.viec = { con: 2.4, nuoc };
  }

  function datKhung(q, tuThe, h, k) {
    const hg = huongVe(h);
    const lat = laPhai(h);
    const khoa = `${tuThe}-${hg}-${lat}-${k}`;
    if (q.khung === khoa) return;
    q.khung = khoa;
    const { t, k: [, , w, hh, ox, oy] } = tex[q.id][tuThe][hg];
    q.sprite.texture = t;
    q.sprite.anchor.set(-ox / w, -oy / hh);
    q.sprite.scale.set(oPx * k * (lat ? -1 : 1), oPx * k);
    q.cao = hh * oPx * k;
    q.bong.width = q.rongBong * k;
    q.bong.height = (q.rongBong * k) / 3;
  }

  function capNhat(dt) {
    const M = canh.T.M;
    if (!M || !(dt > 0)) return;
    dt = Math.min(dt, 0.1);
    const k = u();
    for (const [key, q] of actors) {
      const n = q.nv;
      if (n.destroyed) {
        bo(key);
        continue;
      }
      q.root.visible = n.visible !== false && !canh.T.chuyen;
      if (!q.root.visible) {
        q.map = null; // chủ khuất (ngoài màn, đang chuyển map): hiện lại thì đặt cạnh chủ
        continue;
      }
      if ((q.map !== M || Math.hypot(n.x - q.px, n.y - q.py) > DICH_CHUYEN * k) && !datLai(q)) {
        q.root.visible = false;
        continue;
      }
      const diChuyen = Math.hypot(n.x - q.px, n.y - q.py) > 0.05 * k;
      q.px = n.x;
      q.py = n.y;
      q.idle = diChuyen ? 0 : q.idle + dt;
      q.time += dt;
      q.vui = Math.max(0, q.vui - dt);
      if (n.trangThai === 'gioCa' && q.truoc !== 'gioCa') q.vui = 1.4;
      q.truoc = n.trangThai;

      // vệt chân: thêm điểm khi chủ đi; rời chỗ ngồi cạnh thì quay về chỗ chủ vừa đứng rồi theo vệt
      if (diChuyen) {
        if (q.che === 'canh') {
          q.che = 'theo';
          q.vet = q.dung ? [q.dung] : [];
          q.cho = null;
        }
        const cuoi = q.vet[q.vet.length - 1];
        if (!cuoi || Math.hypot(n.x - cuoi.x, n.y - cuoi.y) > 2 * k) q.vet.push({ x: n.x, y: n.y });
        if (q.vet.length > 400) q.vet.splice(0, q.vet.length - 400);
      }
      let huong = null;
      const truocX = q.x, truocY = q.y;
      if (!q.vui && !q.viec) {
        if (q.che === 'theo') {
          const L = dai(q);
          const muon = Math.min(TOC_TOI_DA * k * (tocXe.get(n.xe?.id) ?? 1), Math.max(0, (L - CACH * k) * BAM));
          q.v += (muon - q.v) * Math.min(1, dt * 10);
          huong = diDocVet(q, Math.min(q.v * dt, Math.max(0, L - CACH * k)));
          // chủ đứng yên và thú đã tới gần: ra ngồi cạnh (hoặc ngồi luôn sau lưng chủ nếu không có chỗ)
          if (!diChuyen && q.idle > 0.35 && L < (CACH + 8) * k) {
            q.che = 'canh';
            q.dung = { x: n.x, y: n.y };
            q.cho = choCanh(q);
            q.v = 0;
            q.vet = [];
          }
        } else if (q.cho) {
          // đang ngồi cạnh: chủ xoay mặt ra nước phía thú đang ngồi thì đổi bên
          if (q.huongChu !== n.huong && Math.hypot(q.x - q.cho.x, q.y - q.cho.y) < k) q.cho = choCanh(q) || q.cho;
          const dx = q.cho.x - q.x, dy = q.cho.y - q.y;
          const l = Math.hypot(dx, dy);
          if (l > 0.5 * k) {
            const d = Math.min(l, TOC_RA_CANH * k * dt);
            q.x += (dx / l) * d;
            q.y += (dy / l) * d;
            huong = huongTheo8(dx, dy);
          }
        }
      }
      q.huongChu = n.huong;
      const buoc = Math.hypot(q.x - truocX, q.y - truocY);
      q.buoc += buoc;
      const tocDo = buoc / dt;
      q.di = tocDo > 20 * k ? true : tocDo < 6 * k ? false : q.di; // trễ giữa hai ngưỡng để không chớp giữa đi và ngồi
      if (huong) q.h = huong;
      else if (!q.di) q.h = n.huong || q.h;

      const cau = DANG_CAU.has(n.trangThai);
      let tuThe = q.vui > 0 ? 'vui' : q.di ? `di-${Math.floor(q.buoc / (BUOC_CHAN * k)) % 2}` : cau ? 'ngoi' : q.idle > 12 ? 'nam'
        : q.idle > 5 && Math.floor(q.time) % 18 < 2 ? 'xin' : 'ngoi';
      let x = q.x, y = q.y, alpha = 1;
      let nhac = q.vui > 0 ? -Math.abs(Math.sin(q.vui * Math.PI * 2)) * 6 * k : 0;
      if (q.viec) {
        q.viec.con -= dt;
        const t = Math.max(0, Math.min(1, 1 - q.viec.con / 2.4));
        if (q.viec.nuoc) {
          // vịt: bơi ra, lặn (gần như mất hẳn), bơi về
          const ra = Math.min(1, t * 4, (1 - t) * 4);
          x += (q.viec.nuoc.x - q.x) * ra;
          y += (q.viec.nuoc.y - q.y) * ra;
          q.h = huongTheo8(q.viec.nuoc.x - q.x, q.viec.nuoc.y - q.y);
          tuThe = 'nam';
          alpha = t > 0.35 && t < 0.65 ? 0.12 : 1;
          nhac = ra * 4 * k;
        } else {
          // chó cào đất (hai khung đi nhanh tại chỗ), gà cúi mổ (nằm, xin xen nhau)
          tuThe = dsPet.get(q.id).net.moi ? `di-${Math.floor(q.time * 10) % 2}` : Math.floor(q.time * 5) % 2 ? 'nam' : 'xin';
          nhac = Math.sin(q.time * 20) * k;
        }
        if (q.viec.con <= 0) q.viec = null;
      }
      datKhung(q, tuThe, q.h, k);
      if (mem) {
        // bản mềm: di chuyển mượt theo toạ độ thực + nhún nhẹ khi bước
        const buocNhun = q.di ? -Math.abs(Math.sin(q.buoc / (BUOC_CHAN * k) * Math.PI)) * 2.2 * k : 0;
        q.sprite.position.set(0, nhac + buocNhun);
      } else {
        // neo, nhấc theo lưới nửa ô (1 px sprite); bóng mềm giữ vị trí thật
        const nua = O_PX * k;
        const rx = Math.round(x / nua) * nua, ry = Math.round(y / nua) * nua;
        q.sprite.position.set(rx - x, ry - y + Math.round(nhac / nua) * nua);
      }
      q.sprite.alpha = alpha;
      q.bong.visible = alpha > 0.5 && !(q.viec?.nuoc);
      q.root.alpha = n.alpha ?? 1;
      q.root.position.set(x, y);
      q.root.zIndex = y;
      q.ve = { x, y: y + Math.min(0, nhac) - q.cao - 2 * k, an: alpha <= 0.5 };
    }
  }

  // Nhãn tên: sau khi cảnh đặt camera (ticker ưu tiên -50 của canh, thêm sau nên chạy sau). Chủ đã bị gỡ (người câu giả của map
  // cũ lúc đổi map) thì gỡ luôn thú: lỗi trong ticker làm đứng cả game.
  function veTen() {
    const k = canh.tl();
    for (const q of actors.values()) {
      if (q.nv.destroyed) {
        bo(q.key);
        continue;
      }
      const gan = q.key === 'toi' || Math.hypot(q.nv.x - canh.nv.x, q.nv.y - canh.nv.y) < GAN_TEN * k;
      const hien = !!q.ve && q.root.visible && !q.ve.an && hienTen() && gan && !!q.nhan.textContent && (q.nv.alpha ?? 1) > 0.5;
      if (q.nhan.hidden === hien) q.nhan.hidden = !hien;
      if (hien) canh.datNhan(q.nhan, q.ve.x, q.ve.y);
    }
  }
  canh.app.ticker.add(veTen, undefined, -50);

  const vui = (key) => {
    const q = actors.get(key);
    if (q) q.vui = 1.4;
  };
  const huy = () => {
    for (const key of [...actors.keys()]) bo(key);
  };
  return { dat, bo, capNhat, vui, lamViec, huy };
}
