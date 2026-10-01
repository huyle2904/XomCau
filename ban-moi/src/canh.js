// Cảnh map bản mới: nền cắt mảnh, vật xếp theo y (mờ khi người đi sau), hoạt ảnh khung theo fps, con vật đi theo
// đường, NPC; lưới ô đi được, nước, nước câu được và trường khoảng cách tới nước (README mục 4, 5).
import { Container, Sprite } from '../../src/vendor/pixi-8.21.0.min.js';
import { taoLuoi, taoVaCham, toDaGiac, toHop, truongKhoangCach } from './hinh-hoc.js';
import { texCat, texFile, texTu } from './du-lieu.js';
import { NhanVat, taoBoNhanVat } from './nhan-vat.js';
import { CHAN_X, CHAN_Y, TAM_CAU } from './luat.js';

const MAU_NUOC_DEV = { song: [40, 120, 255], ao: [0, 220, 255], muong: [120, 80, 255], ruong: [0, 255, 160], sau: [0, 40, 200] };

export async function taoCanh(du, bo) {
  const M = du.map;
  const W = M.kichThuoc.w, H = M.kichThuoc.h;
  const goc = new Container();
  const lopNen = new Container();
  const lopY = new Container({ sortableChildren: true });
  const lopDev = new Container();
  goc.addChild(lopNen, lopY, lopDev);

  // ---- nền ----
  for (const m of M.nen) {
    const sp = new Sprite(await texFile(m.file));
    sp.position.set(m.x, m.y);
    lopNen.addChild(sp);
  }

  // ---- vật ----
  const nhoVat = new Map();
  async function khungVat(id) {
    if (!nhoVat.has(id)) {
      const d = du.vat[id];
      if (!d) {
        console.warn('Thiếu vật trong vat.json:', id);
        nhoVat.set(id, null);
      } else {
        const t = await texFile(d.file);
        nhoVat.set(id, { d, khung: d.khung.map((k) => texCat(t, k)) });
      }
    }
    return nhoVat.get(id);
  }
  // sprite có neo, lật ngang quanh neo
  function datSprite(sp, d, x, y, lat) {
    const [nx, ny] = d.neo;
    sp.scale.x = lat ? -1 : 1;
    sp.position.set(Math.round(x) + (lat ? nx : -nx), Math.round(y) - ny);
    sp.zIndex = Math.round(y);
  }
  const hopChan = (d, x, y, lat) => {
    if (!d.chan) return null;
    const [a, b, c, e] = d.chan;
    return lat ? [x - c, y + b, x - a, y + e] : [x + a, y + b, x + c, y + e];
  };
  const vat = [];
  const dongHo = []; // vật có hoạt ảnh
  for (const v of M.vat) {
    const kv = await khungVat(v.id);
    if (!kv) continue;
    const sp = new Sprite(kv.khung[0]);
    datSprite(sp, kv.d, v.x, v.y, v.lat);
    lopY.addChild(sp);
    const [kw, kh] = [kv.d.khung[0][2], kv.d.khung[0][3]];
    const x0 = Math.round(v.x) - (v.lat ? kw - kv.d.neo[0] : kv.d.neo[0]);
    const o = { v, d: kv.d, sp, khung: kv.khung, chan: hopChan(kv.d, v.x, v.y, v.lat), hop: [x0, v.y - kv.d.neo[1], x0 + kw, v.y - kv.d.neo[1] + kh], pha: Math.random() * 10 };
    vat.push(o);
    if (kv.khung.length > 1 && kv.d.fps) dongHo.push(o);
  }

  // ---- con vật ----
  const conVat = [];
  for (const cv of M.conVat || []) {
    const kv = await khungVat(cv.loai);
    if (!kv || !cv.duong?.length) continue;
    const sp = new Sprite(kv.khung[0]);
    lopY.addChild(sp);
    const doan = [];
    let tong = 0;
    for (let i = 0; i < cv.duong.length; i++) {
      const a = cv.duong[i], b = cv.duong[(i + 1) % cv.duong.length];
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]);
      doan.push({ a, b, l, tu: tong });
      tong += l;
    }
    conVat.push({ cv, d: kv.d, sp, khung: kv.khung, doan, tong, s: Math.random() * tong, pha: Math.random() * 10 });
  }

  // ---- lưới ô ----
  const vungDi = new Uint8Array(W * H);
  for (const v of M.diDuoc) {
    toDaGiac(vungDi, W, H, v.ngoai, 1);
    for (const lo of v.lo || []) toDaGiac(vungDi, W, H, lo, 0);
  }
  const diDuoc = vungDi.slice();
  const chanR = new Uint8Array(W * H);
  for (const o of vat) if (o.chan) toHop(chanR, W, H, o.chan, 1);

  const nuocR = new Uint8Array(W * H);
  M.nuoc.forEach((n, i) => toDaGiac(nuocR, W, H, n.poly, i + 1));
  const camR = new Uint8Array(W * H);
  for (const p of M.camCau || []) toDaGiac(camR, W, H, p, 1);
  const cauR = new Uint8Array(W * H);
  for (let i = 0; i < cauR.length; i++) cauR[i] = nuocR[i] && !vungDi[i] && !camR[i] && !chanR[i] ? 1 : 0;
  const kc = truongKhoangCach(cauR, W, H);
  // nước bị hình vật nổi trên nước che (đò, xuồng, lá sen: neo nằm trên nước) vẫn tính là gần nước, nhưng phao không rơi vào
  const cheR = new Uint8Array(W * H);
  for (const o of vat) {
    const i = Math.floor(o.v.y) * W + Math.floor(o.v.x);
    if (nuocR[i]) toHop(cheR, W, H, o.hop, 1);
  }

  const chiSo = (x, y) => {
    const c = Math.floor(x), r = Math.floor(y);
    return c >= 0 && r >= 0 && c < W && r < H ? r * W + c : -1;
  };
  const nuoc = {
    cau: (x, y) => { const i = chiSo(x, y); return i >= 0 && cauR[i] === 1 && !cheR[i]; },
    trenNuoc: (x, y) => { const i = chiSo(x, y); return i >= 0 && nuocR[i] > 0; },
    loai: (x, y) => { const i = chiSo(x, y); return i >= 0 && nuocR[i] ? M.nuoc[nuocR[i] - 1].loai : null; },
    khoangCach: (x, y) => { const i = chiSo(x, y); return i >= 0 ? kc.d[i] : Infinity; },
    ganNhat: (x, y) => {
      const i = chiSo(x, y);
      const g = i >= 0 ? kc.gan[i] : -1;
      return g < 0 ? null : { x: (g % W) + 0.5, y: Math.floor(g / W) + 0.5 };
    },
  };

  // ---- NPC ----
  // npc.<id> trong nhan-vat.json: bộ khung riêng ({ file, o, neo, dauLienThan, huong }) hoặc { dau, non, mau } trên thân chung
  const npc = [];
  const boRieng = new Map();
  for (const n of M.npc || []) {
    const dn = bo.def.npc?.[n.id] || {};
    let boNpc = bo;
    if (dn.file && dn.huong) {
      if (!boRieng.has(n.id)) boRieng.set(n.id, await taoBoNhanVat(dn, bo));
      boNpc = boRieng.get(n.id);
    }
    const nv = new NhanVat(boNpc, { dau: dn.dau || n.id, non: dn.non, mau: dn.mau || {}, viec: n.viec });
    nv.x = n.x;
    nv.y = n.y;
    nv.datHuong(n.huong || 'xuong');
    nv.batDau('dung');
    nv.t = Math.random() * 5;
    nv.ve();
    lopY.addChild(nv.c);
    npc.push({ n, nv });
    // NPC chặn đúng bằng hộp chân của người
    toHop(chanR, W, H, [n.x - CHAN_X, n.y - CHAN_Y, n.x + CHAN_X, n.y + CHAN_Y], 1);
  }
  for (let i = 0; i < diDuoc.length; i++) if (chanR[i]) diDuoc[i] = 0;
  const vc = taoVaCham(diDuoc, W, H);
  const luoi = taoLuoi(vc.chanDiDuoc, W, H);

  // ---- gợn nước (hiệu ứng khi phao rơi, cá cắn): 4 khung vòng elip nở dần ----
  const texGon = [0, 1, 2, 3].map((k) => {
    const rx = 3 + k * 3, ry = 2 + Math.round(k * 1.5);
    const c = document.createElement('canvas');
    c.width = rx * 2 + 1;
    c.height = ry * 2 + 1;
    const g = c.getContext('2d');
    g.fillStyle = k < 2 ? '#F6F2E8' : '#B2E7F7';
    for (let a = 0; a < 128; a++) {
      const t = (a / 128) * Math.PI * 2;
      if (Math.abs(Math.sin(t)) > 0.75 && k > 1) continue;
      g.fillRect(Math.round(rx + rx * Math.cos(t)), Math.round(ry + ry * Math.sin(t)), 1, 1);
    }
    return texTu(c);
  });
  const gon = [];
  function gonNuoc(x, y) {
    const sp = new Sprite(texGon[0]);
    lopY.addChild(sp);
    gon.push({ sp, x: Math.round(x), y: Math.round(y), t: 0 });
  }

  // ---- lớp gỡ lỗi (?dev=1) ----
  function veDev() {
    const c = document.createElement('canvas');
    c.width = W;
    c.height = H;
    const g = c.getContext('2d');
    const anh = g.createImageData(W, H);
    const p = anh.data;
    for (let i = 0; i < W * H; i++) {
      let m = null, a = 0;
      if (nuocR[i]) {
        m = MAU_NUOC_DEV[M.nuoc[nuocR[i] - 1].loai] || [255, 255, 255];
        a = cauR[i] ? 90 : 40;
      }
      if (camR[i]) { m = [255, 0, 0]; a = 120; }
      if (diDuoc[i]) {
        const gan = kc.d[i] <= TAM_CAU;
        m = gan ? [255, 230, 0] : [0, 255, 0];
        a = gan ? 90 : 45;
      }
      if (chanR[i]) { m = [255, 40, 40]; a = 110; }
      if (m) { p[i * 4] = m[0]; p[i * 4 + 1] = m[1]; p[i * 4 + 2] = m[2]; p[i * 4 + 3] = a; }
    }
    // viền vùng đi được, nước
    for (let y = 1; y < H - 1; y++) {
      for (let x = 1; x < W - 1; x++) {
        const i = y * W + x;
        const vien = (R) => R[i] && (!R[i - 1] || !R[i + 1] || !R[i - W] || !R[i + W]);
        if (vien(vungDi)) { p[i * 4] = 0; p[i * 4 + 1] = 120; p[i * 4 + 2] = 0; p[i * 4 + 3] = 255; }
        else if (vien(nuocR)) { p[i * 4] = 0; p[i * 4 + 1] = 40; p[i * 4 + 2] = 160; p[i * 4 + 3] = 255; }
      }
    }
    g.putImageData(anh, 0, 0);
    lopDev.addChild(new Sprite(texTu(c)));
    lopDev.zIndex = 1e9;
  }

  // ---- mỗi khung ----
  let tg = 0;
  function capNhat(dt, nguoi) {
    tg += dt;
    for (const o of dongHo) o.sp.texture = o.khung[Math.floor((tg + o.pha) * o.d.fps) % o.khung.length];
    // mờ vật khi người đứng sau (chân người cao hơn neo vật, thân người chồng lên hình vật)
    const h = nguoi.hop();
    for (const o of vat) {
      if (!o.d.mo) continue;
      const sau = nguoi.y < o.v.y && h[0] < o.hop[2] && h[2] > o.hop[0] && h[1] < o.hop[3] && h[3] > o.hop[1];
      o.sp.alpha = sau ? 0.5 : 1;
    }
    for (const c of conVat) {
      c.s = (c.s + (c.cv.tocDo || 6) * dt) % c.tong;
      const d = c.doan.find((x) => c.s >= x.tu && c.s < x.tu + x.l) || c.doan[0];
      const k = d.l ? (c.s - d.tu) / d.l : 0;
      const x = d.a[0] + (d.b[0] - d.a[0]) * k, y = d.a[1] + (d.b[1] - d.a[1]) * k;
      c.sp.texture = c.khung[c.d.fps ? Math.floor((tg + c.pha) * c.d.fps) % c.khung.length : 0];
      // hình vẽ quay trái; đi sang phải thì lật
      datSprite(c.sp, c.d, x, y, d.b[0] > d.a[0]);
    }
    for (const n of npc) n.nv.capNhat(dt);
    for (let i = gon.length - 1; i >= 0; i--) {
      const r = gon[i];
      r.t += dt;
      const k = Math.floor(r.t / 0.14);
      if (k >= texGon.length) {
        r.sp.destroy();
        gon.splice(i, 1);
        continue;
      }
      const t = texGon[k];
      r.sp.texture = t;
      r.sp.position.set(r.x - (t.width >> 1), r.y - (t.height >> 1));
      r.sp.zIndex = r.y - 1;
    }
  }

  return { M, W, H, goc, lopY, lopDev, vc, luoi, nuoc, npc, vat, gonNuoc, veDev, capNhat };
}
