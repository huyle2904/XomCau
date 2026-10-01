// Cảnh map của game Xóm Câu (choi.html) trên PixiJS: map rộng cắt mảnh, vật xếp theo y và mờ khi đi sau, NPC, va chạm
// đa giác, tìm đường A*, camera bám kẹp mép, cổng chuyển map, gợn nước, khoảng cách tới nước, lớp gỡ lỗi. Tách từ trang
// chạy thử map (22, giữ nguyên); HUD và câu cá gắn thêm qua các móc trong `tuyChon`.
//
// Vẽ kiểu "sharp bilinear" để pixel nghệ thuật luôn đều khối ở mọi DPR và mọi góc nhìn:
// thế giới vẽ nearest vào một RenderTexture với hệ số chẵn q px cho mỗi px thế giới (cảnh 2 px thế giới = khối q*2,
// nhân vật 1,5 px thế giới = khối q*1,5, đều là số nguyên), camera làm tròn theo lưới của RenderTexture, rồi
// RenderTexture được co về màn hình (px thiết bị) bằng lọc tuyến tính, hệ số co trong (0,5; 1].
import { Application, Assets, Container, Graphics, Rectangle, RenderTexture, Sprite, Texture, TextureSource } from '../vendor/pixi-8.21.0.min.js';
import * as RigMod from '../man-hinh/rig-nhan-vat.js';
import {
  buocTruot, diemGanNhat, dienTichDaGiac, doPhong, giaoHop, heSoVe, hopBaoDaGiac, hopTuXYWH, huongTheo, kep, kepCamera,
  khoangCachVien, taoLuoi, taoVaCham, timDuongTho, trongDaGiac, trongHop,
} from './hinh-hoc.js';

export const GAN_NUOC = 50; // chân cách mép nước không quá chừng này px thì câu được

export const LUOI_CANH = 2; // px thế giới mỗi pixel nghệ thuật của cảnh (nền bake, vật)
const MAU_CO = 0x77c947;
const RT_TOI_DA = 4096; // cạnh dài nhất của RenderTexture (giới hạn an toàn của GPU điện thoại)
const PHIM = { ArrowUp: 'len', KeyW: 'len', ArrowDown: 'xuong', KeyS: 'xuong', ArrowLeft: 'trai', KeyA: 'trai', ArrowRight: 'phai', KeyD: 'phai' };
const BUOC = { len: [0, -1], xuong: [0, 1], trai: [-1, 0], phai: [1, 0] };
export const PHIM_DI = new Set(Object.keys(PHIM));
const BO_TAM = { toc: 'toc-ngan', ao: 'ao-ba-lo-trang', quan: 'quan-dui-xanh', dep: 'dep-lao-xanh', non: 'non-la' };

const tron2 = (v) => Math.round(v / LUOI_CANH) * LUOI_CANH; // về lưới nghệ thuật của cảnh

// tuyChon:
//   san: phần tử chứa canvas; lopNhan: phần tử chứa nhãn HTML (tên NPC, bảng); phu: lớp tối khi chuyển map
//   duLieu: url thư mục map (có atlas vat/atlas.json và <id>.json); rig: url rig.json
//   goc: góc nhìn % (100 = thấy ít nhất 1672x941 thế giới); rng: hàm ngẫu nhiên; chayTay: không tự chạy ticker
//   heSoNhan(): chia toạ độ CSS khi đặt nhãn (lớp nhãn bị CSS zoom); taoNhanNpc(n): phần tử nhãn của NPC
//   coDieuKhien(): false thì bỏ qua phím và bấm (đang mở hộp thoại)
//   khiThongBao(chu), khiDi() (người chơi bắt đầu đi, đổi chỗ hoặc chuyển map), khiDoiMap(M)
//   khiBamNuoc(x, y), khiBamNpc(n): bấm vào mặt nước / NPC (trả về true nếu đã xử lý)
//   themNguoi(M, def): danh sách người thêm vào map { id, ten, x, y, huong, tp, ... } (đứng yên, có hộp chặn)
//   capNhatNguoi(n, dt): tự cập nhật một người (trả về true), không thì cảnh gọi n.nv.capNhat(dt)
//   khiCapNhat(dt): sau logic, trước khi đặt camera; khiVeXong(): sau khi vẽ
export async function taoCanh(tuyChon) {
  const o = tuyChon;
  // cảnh là pixel art: mọi texture lấy mẫu nearest (đặt trước khi tải bất kỳ ảnh nào)
  TextureSource.defaultOptions.scaleMode = 'nearest';
  // giải mã ảnh trên luồng chính: trình duyệt giả lập điện thoại treo worker blob của Pixi, không có worker thì vẫn nhanh
  Assets.setPreferences({ preferWorkers: false });
  const { NhanVat, taiRig } = RigMod;
  const TOC_DO = RigMod.TOC_DO;
  const GOC = new URL(o.duLieu, location.href).href.replace(/\/?$/, '/');
  const rng = o.rng || Math.random;
  const ngauNhien = (a, b) => a + rng() * (b - a);
  const ghiLoi = o.ghiLoi || ((m) => console.error('[canh]', m));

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
        return await taiRig(o.rig);
      } catch (e) {
        if (i >= 5) throw e;
        ghiLoi(`rig lỗi, thử lại ${i + 1}/6: ${e?.message || e}`);
        await new Promise((x) => setTimeout(x, 1000));
      }
    }
  }
  const [rig, atlas] = await Promise.all([taiRigLai(), layJson(`${GOC}vat/atlas.json`)]);
  // nét vẽ bằng code của rig (cần câu) dày đúng 1 pixel nghệ thuật của nhân vật
  if (RigMod.TUY_CHON) RigMod.TUY_CHON.netVe = rig.pixel || 1;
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
    const di = (x) => {
      if (!x || typeof x !== 'object') return;
      for (const [k, v] of Object.entries(x)) {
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
  const dpr = () => window.devicePixelRatio || 1;
  const app = new Application();
  await app.init({
    width: window.innerWidth, height: window.innerHeight, resolution: dpr(), autoDensity: true,
    background: '#77C947', antialias: false, roundPixels: true,
  });
  o.san.appendChild(app.canvas);
  if (o.chayTay) app.ticker.stop();

  // thế giới vẽ vào rt (nearest, hệ số chẵn), rt hiện ra màn bằng sprite lọc tuyến tính.
  // Đổi cỡ thì tạo rt mới. rt phải được vẽ vào (làm đích) trước lần đầu sprite lấy mẫu, nếu không Pixi 8.21 tạo hai
  // texture GPU khác nhau cho cùng rt và sprite chỉ thấy texture rỗng.
  const rtTrong = new Container();
  const taoRt = (w, h) => {
    const t = RenderTexture.create({ width: w, height: h, scaleMode: 'linear', antialias: false, resolution: 1 });
    app.renderer.render({ container: rtTrong, target: t, clear: true });
    return t;
  };
  let rt = taoRt(16, 16);
  const anhCanh = new Sprite(rt);
  app.stage.addChild(anhCanh);
  const theGioi = new Container(); // mang camera (scale + position), không nằm trong stage
  const lopNen = new Container();
  const gopNuoc = new Graphics(); // gợn nước + sóng loang
  const gonSong = new Graphics();
  const lopY = new Container(); // xếp theo y
  lopY.sortableChildren = true;
  const lopGoLoi = new Container();
  lopGoLoi.visible = false;
  const diemChanGoLoi = new Graphics();
  theGioi.addChild(lopNen, gopNuoc, gonSong, lopY, lopGoLoi, diemChanGoLoi);

  // Bóng dưới chân của rig là elip vẽ mịn; trong game thay bằng elip pixel trên lưới nghệ thuật của rig (rig.pixel px).
  const texBong = (() => {
    const p = rig.pixel || 1;
    const rx = Math.round(15 / p);
    const ry = Math.max(1, Math.round(4.5 / p));
    const c = document.createElement('canvas');
    c.width = rx * 2;
    c.height = ry * 2;
    const g = c.getContext('2d');
    g.fillStyle = 'rgba(40, 52, 30, 0.28)';
    for (let y = 0; y < ry * 2; y++) {
      for (let x = 0; x < rx * 2; x++) {
        const u = (x + 0.5 - rx) / rx;
        const v = (y + 0.5 - ry) / ry;
        if (u * u + v * v <= 1) g.fillRect(x, y, 1, 1);
      }
    }
    const t = Texture.from(c);
    t.source.scaleMode = 'nearest';
    return t;
  })();
  function taoNhanVat(tp) {
    const n = new NhanVat(rig, tp);
    n.removeChildAt(0).destroy();
    const bong = new Sprite(texBong);
    bong.anchor.set(0.5);
    bong.scale.set(rig.pixel || 1);
    bong.position.set(0, -1);
    n.addChildAt(bong, 0);
    return n;
  }

  const nv = taoNhanVat(o.trangPhuc || rig.macDinh.nam);
  const vongDem = new Graphics();
  vongDem.zIndex = 1e7;
  lopY.addChild(nv, vongDem);

  // ---------- trạng thái ----------
  const T = {
    M: null, // map đang chạy
    camX: 0, camY: 0, zoom: 1, q: 2, rongKhung: 1, caoKhung: 1,
    goc: o.goc || 100,
    duong: [], sauKhiToi: null,
    songs: [],
    dem: { id: null, t: 0 },
    chuyen: null, // { pha: 'toi'|'tai'|'sang', t, cong }
    goLoi: false,
    tThuc: 0, fpsMuot: 60, khungDem: 0, tBatDauMap: 0,
  };
  const phimGiu = [];

  // ---------- dựng / huỷ map ----------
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
    for (const k of Object.keys(BO_TAM)) {
      if (!(k in tp)) continue;
      r[k] = !tp[k] ? null : bo[k][tp[k]] ? tp[k] : bo[k][BO_TAM[k]] ? BO_TAM[k] : null;
    }
    return r;
  }

  function taoNhanMacDinh(n) {
    const el = document.createElement('div');
    el.className = 'nhan-npc vien-chu';
    el.textContent = n.ten || n.id;
    return el;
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

    const themNguoi = (n, laNpc) => {
      const nguoi = taoNhanVat(tenTrangPhuc(n.tp || {}));
      nguoi.position.set(n.x, n.y);
      nguoi.datHuong(n.huong || 'xuong');
      nguoi.zIndex = n.y;
      lopY.addChild(nguoi);
      const nhan = (o.taoNhanNpc || taoNhanMacDinh)({ ...n, laNpc });
      nhan.hidden = true;
      o.lopNhan.appendChild(nhan);
      const q = { ...n, laNpc, nv: nguoi, nhan };
      M.npcs.push(q);
      M.hopVat.push([n.x - 14, n.y - 12, n.x + 14, n.y]);
      return q;
    };
    for (const n of def.npc || []) themNguoi(n, true);
    for (const v of M.bangs) {
      const nhan = document.createElement('div');
      nhan.className = 'nhan-bang';
      nhan.textContent = v.nhan;
      nhan.hidden = true;
      o.lopNhan.appendChild(nhan);
      v.nhanEl = nhan;
    }

    // chỗ câu cần va chạm để biết điểm đứng được: dựng va chạm tạm (chưa có người thêm) rồi dựng lại
    const nuocDef = def.nuoc || [];
    M.nuoc = nuocDef.map((n) => {
      const b = hopBaoDaGiac(n.poly);
      return { ...n, b, dt: dienTichDaGiac(n.poly), dtHop: (b[2] - b[0]) * (b[3] - b[1]) };
    });
    const dungChoCau = (vaCham) => (def.choCau || []).map((c) => {
      const b = hopBaoDaGiac(c.poly);
      const mau_ = [];
      let sx = 0, sy = 0, sn = 0;
      for (let y = b[1]; y <= b[3]; y += 8) {
        for (let x = b[0]; x <= b[2]; x += 8) {
          if (!trongDaGiac(x, y, c.poly)) continue;
          sx += x; sy += y; sn++;
          if (vaCham.chanDiDuoc(x, y)) mau_.push({ x, y });
        }
      }
      const tam = sn ? { x: sx / sn, y: sy / sn } : { x: (b[0] + b[2]) / 2, y: (b[1] + b[3]) / 2 };
      let tamDuoc = null;
      for (const p of mau_) if (!tamDuoc || Math.hypot(p.x - tam.x, p.y - tam.y) < Math.hypot(tamDuoc.x - tam.x, tamDuoc.y - tam.y)) tamDuoc = p;
      return { ...c, mau: mau_, tam: tamDuoc || tam, tamHinh: tam };
    });
    // người thêm (người câu giả) cần va chạm và chỗ câu của map: dựng tạm khi chưa có họ rồi dựng lại
    M.vaCham = taoVaCham({ diDuoc: def.diDuoc, chan: def.chan, hop: M.hopVat });
    M.choCau = dungChoCau(M.vaCham);
    for (const n of o.themNguoi?.(M, def) || []) themNguoi(n, false);
    M.vaCham = taoVaCham({ diDuoc: def.diDuoc, chan: def.chan, hop: M.hopVat });
    M.luoi = taoLuoi(M.vaCham.chanDiDuoc, rong, cao);
    M.choCau = dungChoCau(M.vaCham);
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
    M.huy = true;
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

  // Mặt nước thật theo màu nền bake (lưới 4 px): đa giác nước trùm cả lá sen, đá bờ; phao không rơi lên đó.
  // 1 = rơi được (nước xanh, bùn), 0 = lá, cỏ (xanh lá trội) hoặc đá sáng. Dựng nền sau khi vào map, chưa xong thì bỏ qua.
  const O_MAT = 4;
  function dungMatNuoc(M) {
    const w = Math.ceil(M.rong / O_MAT), h = Math.ceil(M.cao / O_MAT);
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    const g = c.getContext('2d', { willReadFrequently: true });
    g.imageSmoothingEnabled = false;
    const nuocTrongManh = (d) => M.nuoc.some((n) => giaoHop(n.b, hopTuXYWH(d.x, d.y, d.w, d.h)));
    return Promise.all((M.def.nen || []).filter(nuocTrongManh).map((d) => new Promise((xong) => {
      const anh = new Image();
      anh.onload = () => {
        g.drawImage(anh, d.x / O_MAT, d.y / O_MAT, d.w / O_MAT, d.h / O_MAT);
        xong();
      };
      anh.onerror = () => xong();
      anh.src = `${GOC}${d.file}`;
    }))).then(() => {
      const px = g.getImageData(0, 0, w, h).data;
      const mat = new Uint8Array(w * h);
      for (let i = 0; i < w * h; i++) {
        const r = px[i * 4], gg = px[i * 4 + 1], b = px[i * 4 + 2];
        const la = gg > b + 10 && gg > r + 10;
        const da = r > 150 && gg > 150 && b > 130 && Math.abs(r - b) < 70 && b < 235;
        mat[i] = la || da ? 0 : 1;
      }
      M.matNuoc = { w, mat };
    });
  }
  // Đặt map mới làm map hiện tại. `vao` = chỗ xuất hiện; `congNghi` = id cổng nghỉ (vừa bước ra khỏi cổng đó).
  async function napMap(id, vao, congNghi) {
    const def = await layMap(id);
    const cu = T.M;
    const M = dungMap(def);
    T.M = M;
    if (cu) huyMap(cu, new Set(M.tiles.map((m) => m.url)));
    T.duong = [];
    T.sauKhiToi = null;
    T.dem = { id: null, t: 0 };
    T.songs.length = 0;
    T.tBatDauMap = performance.now();
    T.khungDem = 0;
    const sp = vao || def.spawn || { x: def.kichThuoc.w / 2, y: def.kichThuoc.h / 2 };
    datViTri(sp.x, sp.y, sp.huong || 'xuong');
    if (congNghi && M.cong.some((c) => c.id === congNghi)) M.nghi[congNghi] = { ra: 0 };
    if (T.goLoi) dungGoLoi();
    o.khiDoiMap?.(M);
    dungMatNuoc(M).catch((e) => ghiLoi(`mặt nước ${id}: ${e?.message || e}`));
    // đợi mảnh nền trong khung đầu tiên
    capNhatManh(M, 0, def.taiNguyen?.baoTruoc ?? 400);
    await Promise.all(M.tiles.filter((m) => m.hua).map((m) => m.hua));
    capNhatManh(M, 0, def.taiNguyen?.baoTruoc ?? 400);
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
    let z = doPhong(T.goc / 100, T.rongKhung, T.caoKhung, M.rong, M.cao);
    let q = heSoVe(z * dpr());
    // rt không vượt RT_TOI_DA: thu hẹp góc nhìn nếu cần
    const zMin = (Math.max(T.rongKhung, T.caoKhung) * q) / (RT_TOI_DA - 4);
    if (z < zMin) {
      z = zMin;
      q = heSoVe(z * dpr());
    }
    T.zoom = z;
    T.q = q;
    const c = kepCamera(nv.x, nv.y - 40, z, T.rongKhung, T.caoKhung, M.rong, M.cao);
    T.camX = c.x;
    T.camY = c.y;
    const k = kh();
    const ox = Math.floor(k.trai * q) / q;
    const oy = Math.floor(k.tren * q) / q;
    theGioi.scale.set(q);
    theGioi.position.set(-Math.round(ox * q), -Math.round(oy * q));
    const w = Math.ceil((T.rongKhung / z) * q) + 2;
    const h = Math.ceil((T.caoKhung / z) * q) + 2;
    if (rt.width !== w || rt.height !== h) {
      const cu = rt;
      rt = taoRt(w, h);
      anhCanh.texture = rt;
      cu.destroy(true);
    }
    anhCanh.scale.set(z / q);
    anhCanh.position.set((ox - k.trai) * z, (oy - k.tren) * z);
  }

  // ---------- đi lại ----------
  const chanDiDuoc = (x, y) => T.M.vaCham.chanDiDuoc(x, y);
  function datViTri(x, y, huong) {
    const M = T.M;
    let px = x, py = y;
    if (!M.vaCham.chanDiDuoc(x, y)) {
      const c = M.luoi.gan(x, y);
      if (c) {
        const t = M.luoi.tam(c.c, c.r);
        px = t.x;
        py = t.y;
      }
    }
    nv.position.set(px, py);
    nv.zIndex = py;
    if (huong) nv.datHuong(huong);
    T.duong = [];
    T.sauKhiToi = null;
    o.khiDi?.();
    nv.batDau('dung');
    if (T.rongKhung > 1) datCamera();
  }

  function diToiDiem(x, y, xong = null) {
    const d = timDuongTho(T.M.luoi, chanDiDuoc, nv.x, nv.y, x, y);
    if (!d) {
      o.khiThongBao?.('Không đi tới được chỗ đó');
      return false;
    }
    o.khiDi?.();
    T.duong = d;
    T.sauKhiToi = xong;
    if (!d.length && xong) {
      T.sauKhiToi = null;
      xong();
    }
    return true;
  }

  // ---------- nước ----------
  // id vùng nước tại (x, y) của map M (mặt nước không có lối đi, cầu, bến đè lên, không phải lá sen, đá bờ), không thì null
  const laNuocCua = (M) => (x, y) => {
    if (M.vaCham.trongVungDiDuoc(x, y)) return null;
    const n = M.nuoc.find((q) => trongHop(x, y, q.b) && trongDaGiac(x, y, q.poly));
    if (!n) return null;
    const m = M.matNuoc;
    if (m && !m.mat[Math.floor(y / O_MAT) * m.w + Math.floor(x / O_MAT)]) return null;
    return n.id;
  };
  const trenNuoc = (x, y) => !!laNuocCua(T.M)(x, y);
  // khoảng cách từ (x, y) tới mép nước gần nhất của map đang chạy (0 nếu đang ở trên nước)
  function khoangCachNuoc(x, y) {
    const M = T.M;
    let m = Infinity;
    for (const n of M.nuoc) {
      const ngoai = Math.max(n.b[0] - x, 0, x - n.b[2], n.b[1] - y, y - n.b[3]); // không lớn hơn khoảng cách thật tới hộp bao
      if (ngoai > m) continue;
      if (trongDaGiac(x, y, n.poly)) return 0;
      m = Math.min(m, khoangCachVien(x, y, n.poly));
    }
    return m;
  }
  const ganNuoc = (x = nv.x, y = nv.y) => khoangCachNuoc(x, y) <= GAN_NUOC;
  // chỗ đứng câu gần (x, y) nhất: đi được và cách mép nước không quá GAN_NUOC
  const diemDungCau = (x, y) => diemGanNhat(x, y, (px, py) => chanDiDuoc(px, py) && khoangCachNuoc(px, py) <= GAN_NUOC - 4, 520, 12, (px, py) => Math.hypot(px - x, py - y));

  function npcTai(x, y) {
    for (const n of T.M.npcs) if (x > n.x - 22 && x < n.x + 22 && y > n.y - 112 && y < n.y + 6) return n;
    return null;
  }

  // Bấm chạm tại toạ độ thế giới: NPC, mặt nước (móc của trang), không thì đi tới.
  function diToi(x, y) {
    if (T.chuyen || !T.M) return;
    const n = npcTai(x, y);
    if (n && o.khiBamNpc?.(n)) return;
    if (trenNuoc(x, y) && o.khiBamNuoc?.(x, y)) return;
    diToiDiem(x, y);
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
      if (T.duong.length || T.sauKhiToi) {
        T.duong = [];
        T.sauKhiToi = null;
      }
      if (dx || dy) {
        o.khiDi?.();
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
        if (M.congDong !== cg.id) o.khiThongBao?.(cg.nhan || 'Chưa mở');
        dongTrong = cg.id;
        continue;
      }
      if (cg.trangThai !== 'mo' || !trong) continue;
      dangTrong = cg;
      if (T.dem.id !== cg.id) T.dem = { id: cg.id, t: 0 };
      T.dem.t += h;
      if (T.dem.t >= (cg.chamGiay ?? 0.35)) {
        batDauChuyen(cg.den[0]);
        return;
      }
      break;
    }
    if (!dangTrong) T.dem = { id: null, t: 0 };
    M.congDong = dongTrong;
  }

  // Chuyển map có màn tối: `den` = { map, cong } (cổng đích) hoặc { map, vao } (chỗ đứng cho sẵn).
  function batDauChuyen(den) {
    T.chuyen = { pha: 'toi', t: 0, den };
    T.dem = { id: null, t: 0 };
    T.duong = [];
    T.sauKhiToi = null;
    o.khiDi?.();
    nv.batDau('dung');
  }

  function capNhatChuyen(h) {
    const c = T.chuyen;
    const phu = o.phu;
    c.t += h;
    if (c.pha === 'toi') {
      if (phu) phu.style.opacity = Math.min(1, c.t / 0.25);
      if (c.t >= 0.25) {
        c.pha = 'tai';
        const den = c.den;
        layMap(den.map)
          .then(async (dich) => {
            const cd = den.cong ? (dich.cong || []).find((x) => x.id === den.cong) : null;
            await napMap(den.map, den.vao || cd?.spawn || dich.spawn, cd?.id);
          })
          .catch((e) => ghiLoi(`chuyển map: ${e?.message || e}`))
          .finally(() => {
            c.pha = 'sang';
            c.t = 0;
          });
      }
    } else if (c.pha === 'sang') {
      if (phu) phu.style.opacity = Math.max(0, 1 - c.t / 0.25);
      if (c.t >= 0.25) {
        if (phu) phu.style.opacity = 0;
        T.chuyen = null;
      }
    }
  }

  // ---------- vẽ pixel bằng code (gợn nước, sóng loang, dây câu) đúng lưới nghệ thuật ----------
  // Vòng elip rỗng: các ô lưới `o` px nằm trên đường elip.
  function veVongPixel(g, cx, cy, rx, ry, o_, mau, alpha) {
    const daCo = new Set();
    const n = Math.max(12, Math.ceil((2 * Math.PI * Math.max(rx, ry)) / o_ * 1.5));
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2;
      const x = Math.round((cx + Math.cos(a) * rx) / o_);
      const y = Math.round((cy + Math.sin(a) * ry) / o_);
      const k = x * 65536 + y;
      if (daCo.has(k)) continue;
      daCo.add(k);
      g.rect(x * o_, y * o_, o_, o_);
    }
    if (daCo.size) g.fill({ color: mau, alpha });
  }
  // Đường cong bậc hai thành chuỗi ô lưới `o` px (nét liền 1 ô).
  function veCongPixel(g, a, b, c, o_, mau, alpha) {
    const dai = Math.hypot(b.x - a.x, b.y - a.y) + Math.hypot(c.x - b.x, c.y - b.y);
    const n = Math.max(2, Math.ceil(dai / (o_ * 0.5)));
    const daCo = new Set();
    for (let i = 0; i <= n; i++) {
      const t = i / n;
      const u = 1 - t;
      const x = Math.floor((u * u * a.x + 2 * u * t * b.x + t * t * c.x) / o_);
      const y = Math.floor((u * u * a.y + 2 * u * t * b.y + t * t * c.y) / o_);
      const k = x * 65536 + y;
      if (daCo.has(k)) continue;
      daCo.add(k);
      g.rect(x * o_, y * o_, o_, o_);
    }
    g.fill({ color: mau, alpha });
  }

  // ---------- gợn nước và sóng loang ----------
  const SO_GON = 40;
  const gon = Array.from({ length: SO_GON }, () => ({ on: false, x: 0, y: 0, dai: 10, t: 0, tong: 2 }));
  let gonMap = null; // gợn thuộc map nào, đổi map thì xoá gợn cũ
  const gonNuoc = (x, y, lon = 1) => T.songs.push({ x, y, t: 0, lon });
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
    for (let lan = 0; lan < 2 && dang < cho && M.nuoc.length; lan++) {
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
    // gợn: gạch trắng ngắn dày 1 pixel nghệ thuật, nở theo bước 1 pixel
    for (const s of gon) {
      if (!s.on) continue;
      const kk = s.t / s.tong;
      const nay = Math.min(1, kk * 3.5); // nở nhanh rồi mờ
      const nua = tron2((s.dai * (0.35 + 0.65 * nay)) / 2);
      if (nua <= 0) continue;
      g.rect(tron2(s.x) - nua, tron2(s.y), nua * 2, LUOI_CANH).fill({ color: 0xffffff, alpha: 0.85 * Math.sin(Math.PI * kk) });
    }
    // sóng loang của phao: vòng elip pixel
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
      veVongPixel(gonSong, s.x, s.y + 2, r, r * 0.42, LUOI_CANH, 0xffffff, 0.7 * (1 - kk));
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
    if (T.goLoi) dungGoLoi();
    else for (const c of lopGoLoi.removeChildren()) c.destroy();
    return T.goLoi;
  }

  // ---------- nhãn HTML (tên NPC, bảng) theo toạ độ thế giới ----------
  // toạ độ CSS (px trên màn) của một điểm thế giới
  function raManHinh(x, y) {
    const k = kh();
    return { x: (x - k.trai) * T.zoom, y: (y - k.tren) * T.zoom };
  }
  function datNhan(el, x, y) {
    const s = raManHinh(x, y);
    const hs = o.heSoNhan?.() || 1;
    el.style.transform = `translate(${s.x / hs}px, ${s.y / hs}px) translate(-50%, -100%)`;
  }
  // gọi sau khi vẽ để biến đổi của rig mới nhất
  function veNhan() {
    const M = T.M;
    if (!M) return;
    const k = kh();
    for (const n of M.npcs) {
      const thay = n.nv.visible && !n.anNhan && n.x > k.trai - 60 && n.x < k.phai + 60 && n.y > k.tren - 60 && n.y < k.duoi + 200;
      if (n.nhan.hidden === thay) n.nhan.hidden = !thay;
      if (thay) {
        const d = n.nv.dinhDau(lopY);
        datNhan(n.nhan, d.x, d.y - 4);
      }
    }
    for (const v of M.bangs) {
      const gan = Math.hypot(nv.x - v.x, nv.y - v.y) < 140;
      if (v.nhanEl.hidden === gan) v.nhanEl.hidden = !gan;
      if (gan) datNhan(v.nhanEl, v.x, v.ban[1] - 4);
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
    if (o.coDieuKhien && !o.coDieuKhien()) phimGiu.length = 0;
    const n = Math.max(1, Math.ceil(dt / TIEN_BUOC));
    for (let i = 0; i < n; i++) logic(dt / n);
    if (T.M !== M) return; // vừa đổi map giữa chừng
    o.khiCapNhat?.(dt);
    nv.zIndex = nv.y;
    if (!o.tuCapNhatNv) nv.capNhat(dt);
    const k0 = kh();
    for (const q of M.npcs) {
      const thay = q.x > k0.trai - 150 && q.x < k0.phai + 150 && q.y > k0.tren - 150 && q.y < k0.duoi + 300;
      q.nv.visible = thay;
      if (o.capNhatNguoi?.(q, dt, thay)) continue;
      if (thay) q.nv.capNhat(dt);
    }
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
    if (T.goLoi) {
      diemChanGoLoi.clear();
      diemChanGoLoi.circle(nv.x, nv.y, 3).fill(0xffffff);
      for (const [dx, dy] of [[0, 0], [-11, 0], [11, 0], [0, -5], [0, 5]]) {
        diemChanGoLoi.circle(nv.x + dx, nv.y + dy, 2).fill(M.vaCham.diem(nv.x + dx, nv.y + dy) ? 0x00c800 : 0xff0000);
      }
    }
  }

  // vẽ thế giới vào rt (ticker của app vẽ stage ra canvas sau đó)
  function veTheGioi() {
    if (!T.M) return;
    app.renderer.render({ container: theGioi, target: rt, clear: true, clearColor: [0x77 / 255, 0xc9 / 255, 0x47 / 255, 1] });
  }
  function ve() {
    veTheGioi();
    app.renderer.render(app.stage);
  }

  // ---------- nhập liệu ----------
  function phim(code, xuong) {
    if (!PHIM[code]) return;
    if (xuong) {
      if (!phimGiu.includes(code)) phimGiu.push(code);
    } else {
      const i = phimGiu.indexOf(code);
      if (i >= 0) phimGiu.splice(i, 1);
    }
  }
  window.addEventListener('blur', () => { phimGiu.length = 0; });
  app.canvas.addEventListener('click', (e) => {
    if (!T.M || (o.coDieuKhien && !o.coDieuKhien())) return;
    const r = app.canvas.getBoundingClientRect();
    const k = kh();
    diToi(k.trai + (e.clientX - r.left) / T.zoom, k.tren + (e.clientY - r.top) / T.zoom);
  });
  app.canvas.addEventListener('contextmenu', (e) => e.preventDefault());

  // đổi cỡ cửa sổ hoặc DPR (phóng trình duyệt, kéo sang màn khác): đổi cỡ canvas và độ phân giải
  function doiCo() {
    app.renderer.resize(window.innerWidth, window.innerHeight, dpr());
    if (T.M) datCamera();
  }
  window.addEventListener('resize', doiCo);
  const theoDpr = () => matchMedia(`(resolution: ${dpr()}dppx)`).addEventListener('change', () => { doiCo(); theoDpr(); }, { once: true });
  theoDpr();

  function datGocNhin(pt) {
    T.goc = kep(Math.round(pt), 50, 300);
    if (T.M) datCamera();
  }

  if (!o.chayTay) {
    app.ticker.add((tk) => {
      capNhat(Math.min(tk.deltaMS / 1000, 0.1));
      veTheGioi();
    });
    app.ticker.add(() => {
      veNhan();
      o.khiVeXong?.();
    }, undefined, -50);
  }

  return {
    app, rig, atlas, T, nv, lopY, theGioi, layMap, napMap, kh, datCamera, raManHinh, datNhan, veNhan,
    capNhat, ve, veTheGioi, phim, diToi, diToiDiem, datViTri, datGocNhin, goLoi, batDauChuyen,
    laNuocCua, trenNuoc, khoangCachNuoc, ganNuoc, diemDungCau, npcTai, gonNuoc, veVongPixel, veCongPixel, chanDiDuoc,
    timDuong: (ax, ay, bx, by) => timDuongTho(T.M.luoi, chanDiDuoc, ax, ay, bx, by) || [],
    dungYen: () => !T.duong.length && !phimGiu.some((c) => PHIM[c]),
    dangDiPhim: () => phimGiu.some((c) => PHIM[c]),
    thongKe() {
      const M = T.M;
      const dangCo = M.tiles.filter((m) => m.tex);
      const gpuNen = dangCo.reduce((s, m) => s + m.tex.source.pixelWidth * m.tex.source.pixelHeight * 4, 0);
      const gpuVe = rt.source.pixelWidth * rt.source.pixelHeight * 4 + app.canvas.width * app.canvas.height * 4;
      const byte = gpuNen + gpuAtlas + gpuRig + gpuVe;
      const giay = Math.max(0.001, (T.tThuc - T.tBatDauMap) / 1000);
      return {
        mangNen: dangCo.length, manhTong: M.tiles.length, atlasTrang: trangAtlas.length,
        gpuUocByte: byte, gpuUocMB: Math.round((byte / 1048576) * 10) / 10, gpuVeMB: Math.round((gpuVe / 1048576) * 10) / 10,
        rt: { w: rt.width, h: rt.height, q: T.q }, canvas: { w: app.canvas.width, h: app.canvas.height },
        soVatHien: M.vats.filter((v) => v.sp.visible).length, soVatTong: M.vats.length,
        soSpriteHien: M.vats.filter((v) => v.sp.visible).length + M.tiles.filter((m) => m.sp.visible).length + 1 + M.npcs.filter((n) => n.nv.visible).length,
        fpsTb: Math.round((T.khungDem / giay) * 10) / 10,
      };
    },
  };
}
