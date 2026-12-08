// Cảnh map của game Xóm Câu (index.html) trên PixiJS: nền cắt mảnh, vật xếp theo y và mờ khi đi sau, NPC, va chạm,
// tìm đường A*, camera bám kẹp mép, cổng chuyển map, gợn nước, khoảng cách tới nước, lớp gỡ lỗi; HUD và câu cá gắn thêm
// qua các móc trong `tuyChon`. Hai kiểu map:
// - Map lưới ô (Bến Cây Gạo v2, map/ben-ong-ba/): 1 ô = 1 pixel nghệ thuật của map, phóng đúng s px thiết bị mỗi ô (s nguyên);
//   canvas ở độ phân giải thiết bị để diễn viên mềm (nhân vật, NPC, cá giơ tay) lọc mịn (datCameraO); va chạm, nước,
//   khoảng cách tính trên lưới ô.
// - Map cũ (Ao Làng, Bờ Sông, map/<id>/): toạ độ px thế giới, va chạm đa giác, vẽ kiểu "sharp bilinear" để pixel nghệ
//   thuật luôn đều khối ở mọi DPR và mọi góc nhìn: thế giới vẽ vào một RenderTexture với hệ số chẵn q px cho mỗi px thế
//   giới (cảnh nearest, diễn viên mềm lọc tuyến tính), camera làm tròn theo lưới của RenderTexture, rồi RenderTexture được
//   co về màn hình (px thiết bị) bằng lọc tuyến tính, hệ số co trong (0,5; 1].
import { Application, Assets, Container, Graphics, Rectangle, RenderTexture, Sprite, Texture, TextureSource, TilingSprite } from './vendor/pixi-8.21.0.min.js';
import * as RigMod from './rig-nhan-vat.js';
import { NhanVatMem, taiRigMem } from './rig-mem.js';
import {
  buocTruot, diemGanNhat, dienTichDaGiac, doPhong, giaoHop, heSoVe, hopBaoDaGiac, hopTuXYWH, huongTheo8, kep, kepCamera,
  khoangCachVien, laLen, taoLuoi, taoVaCham, timDuongTho, trongDaGiac, trongHop,
} from './hinh-hoc.js';
import * as HO from './hinh-hoc-o.js';
import { locTheoCo } from './loc-pixel.js';

export const GAN_NUOC = 50; // chân cách mép nước không quá chừng này px thì câu được

export const LUOI_CANH = 2; // px thế giới mỗi pixel nghệ thuật của cảnh (nền bake, vật)
const MAU_CO = 0x77c947;
const MAU_NGOAI_NHA = 0x362824; // nền ngoài căn nhà khi khung nhìn rộng hơn map nhà (nâu than, không đen tuyền)
const RT_TOI_DA = 4096; // cạnh dài nhất của RenderTexture (giới hạn an toàn của GPU điện thoại)
const PHIM = { ArrowUp: 'len', KeyW: 'len', ArrowDown: 'xuong', KeyS: 'xuong', ArrowLeft: 'trai', KeyA: 'trai', ArrowRight: 'phai', KeyD: 'phai' };
const BUOC = { len: [0, -1], xuong: [0, 1], trai: [-1, 0], phai: [1, 0] };
export const PHIM_DI = new Set(Object.keys(PHIM));

const tron2 = (v) => Math.round(v / LUOI_CANH) * LUOI_CANH; // về lưới nghệ thuật của cảnh
const PT_GOC = [100, 120]; // cấp góc nhìn (Xa, Vừa) -> % của góc nhìn chuẩn trên map cũ

// tuyChon:
//   san: phần tử chứa canvas; lopNhan: phần tử chứa nhãn HTML (tên NPC, bảng); phu: lớp phủ màn xe buýt khi chuyển map
//   maps: { <id map>: { json, vat?, moTa? } }: url JSON của từng map (đường ảnh trong JSON tính từ thư mục chứa JSON);
//     có `vat` (url vat.json, ảnh vật cùng thư mục) là map lưới ô, không có là map cũ
//   vatCu: url map/vat-cu/atlas.json (thư viện vật của map cũ, ảnh cùng thư mục)
//   rig: url nhan-vat/anh/rig.json; gocCa: url thư mục ảnh cá trong cảnh (sinh-vat/anh/canh/); thanThu: bộ thân thử của người
//   chơi (`meowa`, ?than=meowa), null là bộ chuẩn
//   goc: cấp góc nhìn 0-1 (Xa, Vừa): map lưới ô thì s - 1, s (s nguyên px thiết bị mỗi ô),
//   map cũ thì 100, 120 % của góc nhìn chuẩn (thấy ít nhất 1672x941 thế giới); rng: hàm ngẫu nhiên; chayTay: không tự chạy ticker
//   hoSoNpc(id): { ten, tp, ... } của NPC (npc/du-lieu.json), ghi đè ten, tp trong JSON map; NPC vẽ bằng rig của game
//   tenMap(id): tên map để báo cổng sang map chưa có trong `maps` ("Sắp mở")
//   heSoNhan(): chia toạ độ CSS khi đặt nhãn (lớp nhãn bị CSS zoom); taoNhanNpc(n): phần tử nhãn của NPC
//   coDieuKhien(): false thì bỏ qua phím và bấm (đang mở hộp thoại)
//   khiThongBao(chu), khiDi() (người chơi bắt đầu đi, đổi chỗ hoặc chuyển map), khiDoiMap(M)
//   khiDung(): người chơi vừa dừng chân sau khi tự đi (thả phím, tới chỗ bấm; không gọi khi đi tới để làm việc như câu, nói chuyện)
//   khiChuyen(pha, den): 'bat' lúc bắt đầu chuyển map (dựng màn xe buýt cho map den.map), 'xong' khi màn đã sáng lại
//   khiBamNuoc(x, y), khiBamNpc(n): bấm vào mặt nước / NPC (trả về true nếu đã xử lý)
//   themNguoi(M, def): danh sách người thêm vào map { id, ten, x, y, huong, tp, ... } (đứng câu có hộp chặn; di: true là người đi lại)
//   npcThem(M, def): NPC thêm vào map lưới ô ngoài `npc` của JSON map ({ id, x, y, huong, viec }, hồ sơ lấy từ hoSoNpc)
//   thuVien: url vat.json của thư viện vật chung (map/thu-vien/), chỉ cần khi dùng datTrangTri (trang trí lễ)
//   capNhatNguoi(n, dt, thay): tự cập nhật một người (trả về true), không thì cảnh gọi n.nv.capNhat(dt)
//   khiCapNhat(dt): sau logic, trước khi đặt camera; khiVeXong(): sau khi vẽ
//   mapAo: Set id map ảo ở `den` của cổng (vd 'nha': nhà riêng của mình, nha.js), không phải "Sắp mở", không tải ngầm;
//   giaiDich(den, cong): đích thật { map, ... } của cổng tới map ảo, hoặc null nếu chưa vào được (đã tự báo; đứng nghỉ tới khi ra)
//   khiBam(x, y): bấm cảnh (toạ độ thế giới) trước mọi việc khác, trả true nếu đã xử lý (đặt nội thất khi trang trí nhà)
export async function taoCanh(tuyChon) {
  const o = tuyChon;
  // cảnh là pixel art: mọi texture lấy mẫu nearest (đặt trước khi tải bất kỳ ảnh nào)
  TextureSource.defaultOptions.scaleMode = 'nearest';
  // giải mã ảnh trên luồng chính: trình duyệt giả lập điện thoại treo worker blob của Pixi, không có worker thì vẫn nhanh
  Assets.setPreferences({ preferWorkers: false });
  const { NhanVat, taiRig } = RigMod;
  const TOC_DO = RigMod.TOC_DO;
  const gocCua = (url) => new URL('.', new URL(url, location.href)).href; // thư mục chứa file (có / cuối)
  const rng = o.rng || Math.random;
  const ngauNhien = (a, b) => a + rng() * (b - a);
  const ghiLoi = o.ghiLoi || ((m) => console.error('[canh]', m));

  // ---------- tải dữ liệu ----------
  const layJson = async (url, opt) => {
    const r = await fetch(url, opt);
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
        return await taiRig(o.rig, o.gocCa, o.thanThu);
      } catch (e) {
        if (i >= 5) throw e;
        ghiLoi(`rig lỗi, thử lại ${i + 1}/6: ${e?.message || e}`);
        await new Promise((x) => setTimeout(x, 1000));
      }
    }
  }
  // thư viện vật của map cũ: chỉ tải khi `maps` còn map cũ (Ao Làng, Bờ Sông đang ẩn thì không tải)
  const coMapCu = Object.values(o.maps).some((m) => !m.vat);
  const [rig, atlas, rigMem] = await Promise.all([taiRigLai(), coMapCu ? layJson(o.vatCu) : { trang: [], vat: {} }, o.rigMem ? taiRigMem(o.rigMem) : null]);
  const gocVatCu = gocCua(o.vatCu);
  const trangAtlas = await Promise.all(atlas.trang.map((t) => taiTex(new URL(t.anh, gocVatCu).href)));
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
  // bộ nhớ GPU của rig: ảnh cá trong cảnh và mọi atlas nhân vật pixel, tính một lần
  const gpuRig = [...new Set([...Object.keys(rig.ca).map((id) => rig.anhCa(id).source), ...RigMod.nguonPixel(rig)])]
    .reduce((s, x) => s + x.pixelWidth * x.pixelHeight * 4, 0);
  const gpuAtlas = trangAtlas.reduce((s, t) => s + t.source.pixelWidth * t.source.pixelHeight * 4, 0);
  const boNhoMap = new Map();
  const layMap = (id) => {
    if (!boNhoMap.has(id)) {
      const cau = o.maps[id];
      if (!cau) throw new Error(`Không có map "${id}"`);
      const p = cau.vat ? docMapO(id) : layJson(cau.json).then((d) => ((d.goc = gocCua(cau.json)), d));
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

  // ---------- lớp mịn ----------
  // Cần câu, dây, phao, vòng đếm cổng không pixel: vẽ mịn, khử răng cưa bằng Canvas2D trên một canvas riêng nằm trên canvas
  // pixel, ở độ phân giải thiết bị nhưng tối đa DPR_MIN_TOI_DA (canvas cỡ px thiết bị phủ cả màn làm chậm máy yếu).
  // Canvas pixel (Pixi) giữ nguyên: map lưới ô vẽ ở cỡ ô rồi CSS phóng nguyên lần, map cũ vẽ vào rt.
  // MIN là khung vẽ chung: g (Canvas2D), k (px bitmap mỗi đơn vị thế giới), ox và oy (px bitmap của gốc thế giới), netVe (đơn vị
  // rig mỗi px bitmap), pd (px bitmap mỗi px thiết bị), r (px bitmap mỗi px CSS).
  const DPR_MIN_TOI_DA = 2;
  const lopMinEl = document.createElement('canvas');
  lopMinEl.className = 'lop-min';
  lopMinEl.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none';
  o.san.appendChild(lopMinEl);
  const g2 = lopMinEl.getContext('2d');
  const MIN = { g: g2, k: 1, ox: 0, oy: 0, netVe: 1, pd: 1, r: 1, w: 0, h: 0 };
  function doiCoMin() {
    const d = window.devicePixelRatio || 1;
    const r = Math.min(d, DPR_MIN_TOI_DA);
    const w = window.innerWidth;
    const h = window.innerHeight;
    if (r === MIN.r && w === MIN.w && h === MIN.h && lopMinEl.width) return;
    Object.assign(MIN, { r, w, h, pd: r / d });
    lopMinEl.width = Math.round(w * r);
    lopMinEl.height = Math.round(h * r);
    lopMinEl.style.width = `${w}px`;
    lopMinEl.style.height = `${h}px`;
  }
  doiCoMin();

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
  const vienDat = new Graphics(); // viền hộp chân của món đang đặt (trang trí nhà riêng: datBongDat)
  const lopPhu = new Graphics(); // lớp phủ trên mọi thứ trong cảnh (trời đổi: sầm, mưa, sương, chớp), móc themVePhu
  theGioi.addChild(lopNen, gopNuoc, gonSong, lopY, lopPhu, vienDat, lopGoLoi, diemChanGoLoi);

  // Bóng 2 lớp dưới chân diễn viên (người chơi, NPC, người câu giả):
  // - Khi rigMem bật: lớp 1 là bóng tiếp xúc đậm (contact AO) sát hai bàn chân + lớp 2 là bóng đổ nghiêng xuống dưới-phải
  //   cùng chiều nắng của hải đăng, cây dừa trên map Bãi Biển (blend multiply, sắc nâu than ấm, không đen tuyền).
  // - Bản pixel cũ giữ elip mềm gọn.
  const BONG = { rx: 27, ry: 8.5, y: 0.5, mau: '84, 60, 50', dung: [[0, 0.95], [0.5, 0.88], [0.78, 0.45], [1, 0]] };
  const texBong = (() => {
    const w = 256;
    const h = Math.round((w * BONG.ry) / BONG.rx);
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    const g = c.getContext('2d');
    g.setTransform(1, 0, 0, h / w, 0, 0);
    const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2);
    for (const [p, a] of BONG.dung) gr.addColorStop(p, `rgba(${BONG.mau}, ${a})`);
    g.fillStyle = gr;
    g.fillRect(0, 0, w, w);
    const t = Texture.from(c);
    t.source.scaleMode = 'linear';
    return t;
  })();
  // Bóng 2 lớp hòa nhập ánh nắng map vẽ mềm (contact shadow + directional cast shadow nghiêng sang phải-dưới ~18 độ)
  const BONG_MEM = { w: 120, h: 42, ax: 0.27, ay: 0.52, y: 1.5 };
  const texBongMem = (() => {
    const cw = 320, ch = 112;
    const c = document.createElement('canvas');
    c.width = cw;
    c.height = ch;
    const g = c.getContext('2d');
    const cx = cw * BONG_MEM.ax;
    const cy = ch * BONG_MEM.ay;
    // Lớp 1: bóng đổ nghiêng mềm xuống dưới-phải (trùng góc nắng bản đồ Bãi Biển)
    g.save();
    g.translate(cx + 58, cy + 8);
    g.rotate(0.16);
    g.scale(1, 0.36);
    const gCast = g.createRadialGradient(0, 0, 8, 0, 0, 128);
    gCast.addColorStop(0, 'rgba(68, 52, 46, 0.34)');
    gCast.addColorStop(0.55, 'rgba(68, 52, 46, 0.20)');
    gCast.addColorStop(1, 'rgba(68, 52, 46, 0)');
    g.fillStyle = gCast;
    g.beginPath();
    g.arc(0, 0, 128, 0, Math.PI * 2);
    g.fill();
    g.restore();
    // Lớp 2: bóng tiếp xúc đậm sát đế dép (ambient occlusion giúp nhân vật bám chặt nền cát/đá)
    g.save();
    g.translate(cx, cy);
    g.scale(1, 0.34);
    const gAo = g.createRadialGradient(0, 0, 4, 0, 0, 66);
    gAo.addColorStop(0, 'rgba(54, 38, 32, 0.68)');
    gAo.addColorStop(0.55, 'rgba(60, 44, 36, 0.48)');
    gAo.addColorStop(0.85, 'rgba(68, 50, 42, 0.16)');
    gAo.addColorStop(1, 'rgba(68, 50, 42, 0)');
    g.fillStyle = gAo;
    g.beginPath();
    g.arc(0, 0, 66, 0, Math.PI * 2);
    g.fill();
    g.restore();
    const t = Texture.from(c);
    t.source.scaleMode = 'linear';
    return t;
  })();
  // bản thử mềm (o.rigMem, ?mem=1): mọi người vẽ bằng rig mềm (rig-mem.js), cùng API
  function taoNhanVat(tp, px = rig.pixel) {
    const n = rigMem ? new NhanVatMem(rigMem, tp) : new NhanVat(rig, tp, px);
    n.lopMin = MIN;
    n.removeChildAt(0).destroy();
    const bong = new Sprite(rigMem ? texBongMem : texBong);
    if (rigMem) {
      bong.anchor.set(BONG_MEM.ax, BONG_MEM.ay);
      bong.width = BONG_MEM.w;
      bong.height = BONG_MEM.h;
      bong.position.set(0, BONG_MEM.y);
    } else {
      bong.anchor.set(0.5);
      bong.width = BONG.rx * 2;
      bong.height = BONG.ry * 2;
      bong.position.set(0, BONG.y);
    }
    bong.blendMode = 'multiply';
    n.addChildAt(bong, 0);
    return n;
  }

  const nv = taoNhanVat(o.trangPhuc || rig.macDinh.nam, rig.pixelThu || rig.pixel);
  lopY.addChild(nv);

  // ---------- trạng thái ----------
  const T = {
    M: null, // map đang chạy
    camX: 0, camY: 0, zoom: 1, q: 2, rongKhung: 1, caoKhung: 1,
    che: { phai: 0, duoi: 0 }, // px CSS GUI che mép phải, dưới (bảng trang trí nhà): camera map nhà né ra (datVungChe)
    cap: kep(o.goc ?? 1, 0, 1), goc: PT_GOC[kep(o.goc ?? 1, 0, 1)], goTuDo: false, // cấp góc nhìn 0-1; map cũ theo % `goc`
    cheDoO: false, s: 1, vw: 0, vh: 0, trai: 0, tren: 0, dprO: 0, // map lưới ô: s px thiết bị mỗi ô, cỡ khung nhìn (ô), góc trên trái camera (ô)
    duong: [], sauKhiToi: null, xe: null, // xe: thông số xe đang cưỡi (datXe), null khi đi bộ
    songs: [],
    veNuocThem: new Set(), // móc vẽ thêm trên mặt nước map lưới ô (themVeNuoc)
    vePhuThem: new Set(), // móc vẽ lớp phủ trên cảnh map lưới ô (themVePhu)
    phuMin: null, // màu CSS phủ lên phần đã vẽ của lớp mịn (datPhuMin), cùng màu lớp phủ pixel để cần, dây, phao sầm theo cảnh
    dem: { id: null, t: 0 },
    chuyen: null, // { pha: 'toi'|'tai'|'sang', t, cong }
    goLoi: false,
    tThuc: 0, fpsMuot: 60, khungDem: 0, tBatDauMap: 0,
  };
  const phimGiu = [];
  let nguonCan = null; // cần đi màn chạm (can-di.js): () => { x, y, manh } hoặc null
  let nhipDi = 1; // hệ số tốc độ bước vừa đi (cần đi lệch ít thì < 1): nhịp chân theo đó
  const diTay = () => phimGiu.some((c) => PHIM[c]) || !!nguonCan?.();

  // ---------- dựng / huỷ map ----------
  function boTexManh(m) {
    if (!m.tex) return;
    m.sp.visible = false;
    m.sp.texture = Texture.EMPTY;
    m.tex = null;
    huyTex(m.url);
  }

  function taoNhanMacDinh(n) {
    const el = document.createElement('div');
    el.className = 'nhan-npc vien-chu';
    el.textContent = n.ten || n.id;
    return el;
  }

  function dungMap(def) {
    if (def.o) return dungMapO(def);
    const rong = def.kichThuoc.w;
    const cao = def.kichThuoc.h;
    const M = { id: def.id, def, o: false, tl: 1, f: { buocTruot, timDuong: timDuongTho }, rong, cao, tiles: [], vats: [], npcs: [], bangs: [], hopVat: [], nghi: {}, cong: def.cong || [], daBao: new Set(), nuoc: [], choCau: [] };
    const mau = new Graphics().rect(0, 0, rong, cao).fill(MAU_CO);
    lopNen.addChild(mau);
    M.nenMau = mau;
    for (const d of def.nen || []) {
      const sp = new Sprite(Texture.EMPTY);
      sp.position.set(d.x, d.y);
      sp.visible = false;
      lopNen.addChild(sp);
      M.tiles.push({ d, sp, tex: null, dangTai: false, tAn: 0, url: new URL(d.file, def.goc).href, hop: hopTuXYWH(d.x, d.y, d.w, d.h) });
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
      const nguoi = taoNhanVat(n.tp || {});
      nguoi.kieuCan = n.kieuCan || 'can-tre';
      nguoi.position.set(n.x, n.y);
      nguoi.datHuong(n.huong || 'xuong');
      nguoi.zIndex = n.y;
      lopY.addChild(nguoi);
      const nhan = (o.taoNhanNpc || taoNhanMacDinh)({ ...n, laNpc });
      nhan.hidden = true;
      o.lopNhan.appendChild(nhan);
      const q = { ...n, laNpc, nv: nguoi, nhan };
      M.npcs.push(q);
      if (!n.that) M.hopVat.push((q.hop = [n.x - 14, n.y - 12, n.x + 14, n.y])); // người chơi thật đi lại, không chặn
      return q;
    };
    M.themNguoi = themNguoi;
    // ẩn hoặc hiện lại một người thêm (bớt người câu giả khi có người chơi thật): người ẩn không vẽ, không chặn đường
    M.datAn = (q, an) => {
      q.an = an;
      const bo = new Set(M.npcs.filter((n) => n.an && n.hop).map((n) => n.hop));
      M.vaCham = taoVaCham({ diDuoc: def.diDuoc, chan: def.chan, hop: M.hopVat.filter((h) => !bo.has(h)) });
      M.luoi = taoLuoi(M.vaCham.chanDiDuoc, rong, cao);
    };
    for (const n of def.npc || []) {
      const hs = o.hoSoNpc?.(n.id); // npc/du-lieu.json ghi đè tên, bộ đồ trong JSON map
      themNguoi(hs ? { ...n, ten: hs.ten, tp: hs.tp } : n, true);
    }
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

  // ---------- map lưới ô (Bến Cây Gạo v2, map/ben-ong-ba/) ----------
  // Dữ liệu đọc lại mỗi lần tải trang (no-cache); toạ độ tính bằng ô (1 ô = 1 pixel nghệ thuật = 1 pixel nhân vật):
  // nền mảnh, vật xếp theo y, con vật đi theo đường, vùng đi được, nước theo loại và khoảng cách tới nước bằng raster ô.
  // Đường ảnh `nen[].file` tính từ thư mục chứa JSON map, `file` trong vat.json tính từ thư mục chứa vat.json.
  async function docMapO(id) {
    const cfg = o.maps[id];
    const [def, thuVien] = await Promise.all([layJson(cfg.json, { cache: 'no-cache' }), layJson(cfg.vat, { cache: 'no-cache' })]);
    def.o = true;
    def.goc = gocCua(cfg.json);
    const gocVat = gocCua(cfg.vat);
    // cổng của map lưới ô: vung là [x, y, w, h], den là một đích; đổi về dạng của map cũ (vung {x, y, w, h}, den danh sách).
    // Map đích chưa có trong game (chưa dựng): cổng 'dong-tam', bước vào thì báo "Sắp mở" (baoDong).
    def.cong = (def.cong || []).map((c) => {
      const v = c.vung;
      const den = Array.isArray(c.den) ? c.den : c.den ? [c.den] : [];
      const chuaCo = den.length && !o.maps[den[0].map] && !o.mapAo?.has(den[0].map);
      return {
        chamGiay: 0.35, trangThai: 'mo', ...c, vung: Array.isArray(v) ? { x: v[0], y: v[1], w: v[2], h: v[3] } : v, den,
        ...(chuaCo && { trangThai: 'dong-tam', baoDong: `<b>${c.nhan || 'Cổng'}</b> đi ${o.tenMap?.(den[0].map) || den[0].map}: <b>Sắp mở</b>, chờ loa báo nha.` }),
      };
    });
    // bản thử mềm: nền là ảnh mềm (cfg.mem: mem.json của nen-mem/, mảnh nền + lớp che cắt từ ảnh mềm), lọc tuyến tính có mipmap
    const mem = o.rigMem && cfg.mem ? await layJson(cfg.mem, { cache: 'no-cache' }).catch(() => null) : null;
    if (mem) {
      const g = gocCua(cfg.mem);
      def.nen = mem.nen.map((d) => ({ ...d, file: new URL(d.file, g).href }));
      def._che = mem.che.map((c) => ({ ...c, file: new URL(c.file, g).href }));
    }
    const urlChe = [...new Set((def._che || []).map((c) => c.file))];
    const dsFile = [...new Set(Object.values(thuVien).map((d) => d.file))];
    // map mềm nét (def.mem: map/bai-bien) lớn: mảnh nền và mảnh bọt sóng nạp dần theo camera (capNhatManh, như map cũ), chỉ nạp
    // trước vân lấp lánh; các map lưới ô khác nạp đủ mảnh nền khi dựng
    const lazy = !!def.mem;
    const urlNen = lazy ? [] : (def.nen || []).map((d) => new URL(d.file, def.goc).href);
    const urlVat = dsFile.map((f) => new URL(f, gocVat).href);
    const nm = def.nuocMem;
    const urlNuoc = nm ? [new URL(nm.lapLanh.file, def.goc).href] : [];
    const [nen, texChe, texNuoc, ...bangAnh] = await Promise.all([Promise.all(urlNen.map(taiTex)), Promise.all(urlChe.map(taiTex)), Promise.all(urlNuoc.map(taiTex)), ...urlVat.map(taiTex)]);
    if (mem) {
      for (const t of [...nen, ...texChe]) {
        t.source.scaleMode = 'linear';
        t.source.autoGenerateMipmaps = true;
      }
      const nguonChe = new Map(urlChe.map((u, i) => [u, texChe[i].source]));
      for (const c of def._che) c.tex = new Texture({ source: nguonChe.get(c.file), frame: new Rectangle(...c.khung) });
    }
    const bang = new Map(dsFile.map((f, i) => [f, bangAnh[i]]));
    // vật mềm nét k px ảnh mỗi ô (vat.json `k`): lọc tuyến tính, không mipmap (góc nhìn cố định, ảnh hiện gần 1:1 px thiết bị)
    for (const d of Object.values(thuVien)) if (d.k > 1) bang.get(d.file).source.scaleMode = 'linear';
    if (nm) {
      texNuoc[0].source.scaleMode = 'linear';
      texNuoc[0].source.addressMode = 'repeat';
      def._nuocMem = { lap: texNuoc[0] };
    }
    const nho = new Map();
    def._tex = { nen };
    def._urls = [...urlNen, ...urlChe, ...urlNuoc, ...urlVat]; // ảnh của map, bỏ khỏi bộ nhớ khi rời map (boAnhMap); mảnh nạp dần tự bỏ
    def._vat = (vid) => {
      if (!nho.has(vid)) {
        const d = thuVien[vid];
        if (!d) ghiLoi(`map ${id}: thiếu vật "${vid}" trong vat.json`);
        nho.set(vid, d ? { d, khung: d.khung.map(([x, y, w, h]) => new Texture({ source: bang.get(d.file).source, frame: new Rectangle(x, y, w, h) })) } : null);
      }
      return nho.get(vid);
    };
    return def;
  }
  // sprite có neo, lật ngang quanh neo; toạ độ ô nguyên. Vật mềm nét (`k` trong vat.json): ảnh k px mỗi ô, neo vẫn tính bằng ô
  function datSpriteO(sp, d, x, y, lat) {
    const [nx, ny] = d.neo;
    const k = d.k || 1;
    sp.scale.set((lat ? -1 : 1) / k, 1 / k);
    sp.position.set(Math.round(x) + (lat ? nx : -nx), Math.round(y) - ny);
    sp.zIndex = Math.round(y);
  }
  // hộp chặn (có thể nhiều hộp) và hộp ảnh của một vật đặt tại v
  function hopVatO({ d }, v) {
    const [nx, ny] = d.neo;
    const k = d.k || 1;
    const kw = d.khung[0][2] / k, kh = d.khung[0][3] / k;
    const x0 = Math.round(v.x) - (v.lat ? kw - nx : nx);
    const hop = ([a, b, c, e]) => (v.lat ? [v.x - c, v.y + b, v.x - a, v.y + e] : [v.x + a, v.y + b, v.x + c, v.y + e]);
    const chan = !d.chan ? [] : Array.isArray(d.chan[0]) ? d.chan.map(hop) : [hop(d.chan)];
    return { chan, anh: [x0, v.y - ny, x0 + kw, v.y - ny + kh] };
  }
  // lưới ô tĩnh của map (không đổi theo người): tính một lần, dựng lại map thì dùng lại
  function rasO(def) {
    if (def._ras) return def._ras;
    const W = def.kichThuoc.w, H = def.kichThuoc.h;
    const vungDi = new Uint8Array(W * H);
    for (const v of def.diDuoc || []) {
      HO.toDaGiac(vungDi, W, H, v.ngoai, 1);
      for (const lo of v.lo || []) HO.toDaGiac(vungDi, W, H, lo, 0);
    }
    const chanVat = new Uint8Array(W * H);
    const anhVat = [];
    for (const v of def.vat || []) {
      const kv = def._vat(v.id);
      if (!kv) continue;
      const g = hopVatO(kv, v);
      for (const h of g.chan) HO.toHop(chanVat, W, H, h, 1);
      anhVat.push({ v, anh: g.anh });
    }
    const nuocR = new Uint8Array(W * H);
    (def.nuoc || []).forEach((n, i) => HO.toDaGiac(nuocR, W, H, n.poly, i + 1));
    const camR = new Uint8Array(W * H);
    for (const p of def.camCau || []) HO.toDaGiac(camR, W, H, p, 1);
    const chiSo = (x, y) => {
      const c = Math.floor(x), r = Math.floor(y);
      return c >= 0 && r >= 0 && c < W && r < H ? r * W + c : -1;
    };
    // nước bị hình vật nổi trên nước che (đò, xuồng, lá sen: neo nằm trên nước) vẫn tính là gần nước, nhưng phao không rơi vào
    const cheR = new Uint8Array(W * H);
    for (const { v, anh } of anhVat) if (nuocR[Math.floor(v.y) * W + Math.floor(v.x)]) HO.toHop(cheR, W, H, anh, 1);
    // mo: loại nước camCau được mở riêng cho người chơi này (gọi bống: 'gieng' nằm trong hình vật giếng nên bỏ qua hộp chặn)
    const taoNuoc = (mo) => {
      const cauR = new Uint8Array(W * H);
      for (let i = 0; i < cauR.length; i++) {
        cauR[i] = nuocR[i] && !vungDi[i] && !camR[i] && !chanVat[i] ? 1 : 0;
        if (mo && nuocR[i] && def.nuoc[nuocR[i] - 1].loai === mo) cauR[i] = 1;
      }
      const kc = HO.truongKhoangCach(cauR, W, H);
      return {
        cau: (x, y) => { const i = chiSo(x, y); return i >= 0 && cauR[i] === 1 && !cheR[i]; },
        trenNuoc: (x, y) => { const i = chiSo(x, y); return i >= 0 && nuocR[i] > 0; },
        loai: (x, y) => { const i = chiSo(x, y); return i >= 0 && nuocR[i] ? def.nuoc[nuocR[i] - 1].loai : null; },
        // thứ tự vẽ phao trên nước này (nuoc[].z: nước nằm trong hình vật, như miệng giếng); null = theo y của phao
        z: (x, y) => { const i = chiSo(x, y); return i >= 0 && nuocR[i] ? def.nuoc[nuocR[i] - 1].z ?? null : null; },
        khoangCach: (x, y) => { const i = chiSo(x, y); return i >= 0 ? kc.d[i] : Infinity; },
        // ô nước câu được gần nhất; ô bị hình vật nổi che (đò, xuồng) thì lấy ô nước không bị che gần đó (vòng 16 ô)
        ganNhat: (x, y) => {
          const i = chiSo(x, y);
          const g = i >= 0 ? kc.gan[i] : -1;
          if (g < 0) return null;
          let gx = g % W, gy = Math.floor(g / W);
          if (cheR[g]) {
            let tot = null, td = Infinity;
            for (let dy = -16; dy <= 16; dy++) {
              for (let dx = -16; dx <= 16; dx++) {
                const j = chiSo(gx + dx, gy + dy);
                if (j >= 0 && cauR[j] === 1 && !cheR[j] && dx * dx + dy * dy < td) { td = dx * dx + dy * dy; tot = [gx + dx, gy + dy]; }
              }
            }
            if (tot) [gx, gy] = tot;
          }
          return { x: gx + 0.5, y: gy + 0.5 };
        },
      };
    };
    const diDuoc = vungDi.slice();
    for (let i = 0; i < diDuoc.length; i++) if (chanVat[i]) diDuoc[i] = 0;
    const nuoc = taoNuoc(null);
    const nuocMo = new Map(); // loại -> bản nước có loại đó mở (tính khi cần lần đầu)
    const nuocTheo = (mo) => {
      if (!mo) return nuoc;
      if (!nuocMo.has(mo)) nuocMo.set(mo, taoNuoc(mo));
      return nuocMo.get(mo);
    };
    def._ras = { vungDi, diDuoc, co: HO.taoVaCham(diDuoc, W, H).co, nuoc, nuocTheo, chiSo };
    return def._ras;
  }

  // Mảnh ảnh nạp dần theo camera (capNhatManh): sprite rỗng tới khi vào vùng khung nhìn + baoTruoc thì tải, ra ngoài 3 giây thì bỏ
  function manhNap(M, d, cha) {
    const sp = new Sprite(Texture.EMPTY);
    sp.position.set(d.x, d.y);
    sp.visible = false;
    cha.addChild(sp);
    const m = { d, sp, tex: null, dangTai: false, tAn: 0, url: new URL(d.file, M.def.goc).href, hop: hopTuXYWH(d.x, d.y, d.w, d.h) };
    M.tiles.push(m);
    return m;
  }

  // Nước động rẻ của map mềm nét (def.nuocMem, map/cong-cu/dung_bai_bien.py), nằm trên nền, dưới vật và người:
  // - lấp lánh: hai lớp vân lặp trượt ngược chiều, sáng tối so le, chỉ trong đa giác nước (mặt nạ stencil);
  // - bọt: mảnh dải bọt bake sẵn (bờ cát, chân khối) nạp dần theo camera, thở theo nhịp `chuKy` giây, dải bờ trượt ra vào theo
  //   `dich` ô, cặp lệch pha;
  // - gợn: vòng elip nở dần quanh thuyền, phao, ghềnh ([x, y, cỡ]).
  let texVongGon = null;
  function dungNuocMem(def, M) {
    const nm = def.nuocMem;
    const t = def._nuocMem;
    const W = def.kichThuoc.w, H = def.kichThuoc.h;
    const lop = new Container();
    const lapLop = new Container();
    const mask = new Graphics();
    for (const n of def.nuoc || []) mask.poly(n.poly.flat()).fill(0xffffff);
    lapLop.addChild(mask);
    lapLop.mask = mask;
    const lap = [0, 1].map((i) => {
      const s = new TilingSprite({ texture: t.lap, width: W, height: H });
      s.tileScale.set((nm.lapLanh.co / t.lap.width) * (i ? 1.37 : 1));
      s.tilePosition.set(i * 173, i * 91);
      lapLop.addChild(s);
      return s;
    });
    lop.addChild(lapLop);
    const bot = nm.bot.map((b) => ({ b, s: manhNap(M, b, lop).sp }));
    if (!texVongGon) {
      const c = document.createElement('canvas');
      c.width = 256;
      c.height = 96;
      const g = c.getContext('2d');
      g.strokeStyle = 'rgba(246, 242, 232, 1)';
      g.lineWidth = 7;
      g.lineCap = 'round';
      g.beginPath();
      g.ellipse(128, 48, 118, 38, 0, Math.PI * 0.08, Math.PI * 0.92); // nửa trước vòng: phần sau bị thân vật che
      g.stroke();
      texVongGon = Texture.from(c);
      texVongGon.source.scaleMode = 'linear';
    }
    const gon = (nm.gon || []).flatMap(([x, y, co]) => [0, 0.5].map((lech) => {
      const s = new Sprite(texVongGon);
      s.anchor.set(0.5);
      s.position.set(x, y);
      lop.addChild(s);
      return { s, co, lech, pha: Math.random() };
    }));
    lopNen.addChild(lop);
    const capNhat = (tg, dt) => {
      const [vx, vy] = nm.lapLanh.toc;
      for (let i = 0; i < 2; i++) {
        const s = lap[i];
        s.tilePosition.x += (i ? -vx * 0.7 : vx) * dt;
        s.tilePosition.y += (i ? vy * 1.3 : -vy) * dt;
        s.alpha = nm.lapLanh.alpha * (0.55 + 0.45 * Math.sin(tg * (i ? 1.1 : 0.8) + i * 2));
      }
      for (const { b, s } of bot) {
        const u = 0.5 + 0.5 * Math.sin((tg / b.chuKy + b.pha) * Math.PI * 2);
        s.alpha = 0.25 + 0.75 * u;
        s.position.set(b.x + b.dich[0] * u, b.y + b.dich[1] * u);
      }
      for (const q of gon) {
        const u = (tg / 2.6 + q.lech + q.pha) % 1;
        const r = (22 + 26 * u) * q.co; // nửa trục ngang, ô
        q.s.width = r * 2;
        q.s.height = r * 0.82;
        q.s.alpha = 0.7 * Math.sin(Math.PI * u);
      }
    };
    return { lop, capNhat };
  }

  function dungMapO(def) {
    const W = def.kichThuoc.w, H = def.kichThuoc.h;
    const tl = 1 / HO.PX_O; // ô map trên mỗi px thế giới của rig
    const ras = rasO(def);
    const M = {
      id: def.id, def, o: true, tl, rong: W, cao: H, tiles: [], vats: [], conVat: [], dongHo: [], npcs: [], bangs: [], hopVat: [], nghi: {},
      cong: def.cong || [], daBao: new Set(), nuoc: [], choCau: [], tg: 0, nuocO: ras.nuoc, f: { buocTruot: HO.buocTruot, timDuong: HO.timDuong },
    };
    const mau = new Graphics().rect(0, 0, W, H).fill(MAU_CO);
    lopNen.addChild(mau);
    M.nenMau = mau;
    (def.nen || []).forEach((d, i) => {
      if (def.mem) return manhNap(M, d, lopNen); // map mềm nét: nạp dần theo camera
      const sp = new Sprite(def._tex.nen[i]);
      sp.position.set(d.x, d.y);
      sp.width = d.w;
      sp.height = d.h;
      lopNen.addChild(sp);
      M.tiles.push({ d, sp, tex: null });
    });
    if (def._nuocMem) M.nuocMem = dungNuocMem(def, M);
    for (const v of def.vat || []) {
      const kv = def._vat(v.id);
      if (!kv) continue;
      const g = hopVatO(kv, v);
      M.hopVat.push(...g.chan);
      if (def._che) continue; // bản thử mềm: ảnh mềm đã vẽ sẵn vật, chỉ giữ hộp chặn
      const sp = new Sprite(kv.khung[0]);
      datSpriteO(sp, kv.d, v.x, v.y, v.lat);
      lopY.addChild(sp);
      // noi: vật nổi trên nước (thuyền, thúng) bập bềnh lên xuống quanh chỗ đặt (y0); xoay (vat.json, độ mỗi giây): bánh xe
      // nước quay quanh tâm hình, vẫn xếp theo y của neo
      if (kv.d.xoay) {
        const k = kv.d.k || 1;
        sp.anchor.set(0.5);
        sp.position.set(Math.round(v.x) - kv.d.neo[0] + kv.d.khung[0][2] / k / 2, Math.round(v.y) - kv.d.neo[1] + kv.d.khung[0][3] / k / 2);
      }
      const q = { id: v.id, x: v.x, y: v.y, sp, d: kv.d, khung: kv.khung, mo: !!kv.d.mo, anh: g.anh, pha: Math.random() * 10, ...(v.noi && { noi: true, y0: sp.y }), ...(kv.d.xoay && { xoay: (kv.d.xoay * Math.PI) / 180 }) };
      M.vats.push(q);
      if (kv.khung.length > 1 && kv.d.fps) M.dongHo.push(q);
    }
    // lớp che cắt từ ảnh mềm: người có chân trên đường `neo` thì đứng sau (mờ như vật cao, xoá cần ở lớp mịn)
    for (const c of def._che || []) {
      const sp = new Sprite(c.tex);
      sp.position.set(c.x, c.y);
      sp.width = c.w;
      sp.height = c.h;
      sp.zIndex = c.neo;
      lopY.addChild(sp);
      M.vats.push({ id: c.id, x: c.x + c.w / 2, y: c.neo, sp, d: { fps: 0 }, khung: [c.tex], mo: c.mo !== false, anh: [c.x, c.y, c.x + c.w, c.y + c.h], pha: 0 });
    }
    // Con vật, thuyền: đường gấp khúc chạy theo thời gian (giây), mỗi đoạn đi hết l / tocDo giây; `dung: [[i, giây]]` dừng ở
    // điểm i (quay theo hướng vừa đi). Không có `chuKy`: đường khép kín (điểm cuối nối về điểm đầu), lặp mãi, mỗi con lệch pha
    // ngẫu nhiên. Có `chuKy` (giây): đường hở chạy một lượt từ điểm đầu tới điểm cuối rồi ẩn tới hết chu kỳ; lượt chạy tính theo
    // đồng hồ chung (Date.now) để mọi người chơi thấy cùng lúc (tàu buýt sông cập bến 10 phút một chuyến, map/README.md mục 6).
    for (const cv of def.conVat || []) {
      const kv = def._vat(cv.loai);
      if (!kv || !cv.duong?.length) continue;
      const n = cv.duong.length;
      const kin = !cv.chuKy;
      const toc = cv.tocDo || 6;
      const dung = new Map(cv.dung || []);
      const doan = [];
      let tong = 0;
      let phai = kin ? cv.duong[0][0] > cv.duong[n - 1][0] : (cv.duong[1]?.[0] ?? 0) > cv.duong[0][0]; // hướng vừa đi tới điểm 0
      for (let i = 0; i < (kin ? n : n - 1); i++) {
        const a = cv.duong[i], b = cv.duong[(i + 1) % n];
        if (dung.get(i) > 0) {
          doan.push({ a, b: a, tu: tong, dai: dung.get(i), phai });
          tong += dung.get(i);
        }
        phai = b[0] > a[0];
        const dai = Math.hypot(b[0] - a[0], b[1] - a[1]) / toc;
        if (dai > 0) {
          doan.push({ a, b, tu: tong, dai, phai });
          tong += dai;
        }
      }
      if (!(tong > 0)) continue;
      const sp = new Sprite(kv.khung[0]);
      lopY.addChild(sp);
      M.conVat.push({ cv, d: kv.d, sp, khung: kv.khung, doan, tong, lech: Math.random() * tong, pha: Math.random() * 10 });
    }

    // va chạm: vùng đi được trừ hộp chặn của vật (đã co theo hộp chân); NPC và người thêm chặn đúng bằng hộp chân
    const vc = HO.vaChamTu(ras.diDuoc.slice(), ras.co.slice(), W, H);
    M.vaCham = {
      diem: vc.diem,
      chanDiDuoc: vc.chanDiDuoc,
      chanThem: vc.chanThem,
      trongVungDiDuoc: (x, y) => { const i = ras.chiSo(x, y); return i >= 0 && ras.vungDi[i] === 1; },
    };
    M.luoi = HO.taoLuoi(vc.chanDiDuoc, W, H);
    const hopChan = (n) => [n.x - HO.CHAN_X, n.y - HO.CHAN_Y, n.x + HO.CHAN_X, n.y + HO.CHAN_Y];
    const themNguoiO = (n, laNpc) => {
      const nguoi = taoNhanVat(n.tp || {});
      nguoi.kieuCan = n.kieuCan || 'can-tre';
      nguoi.scale.set(tl);
      nguoi.position.set(n.x, n.y);
      nguoi.datHuong(n.huong || 'xuong');
      nguoi.zIndex = n.y;
      lopY.addChild(nguoi);
      const nhan = (o.taoNhanNpc || taoNhanMacDinh)({ ...n, laNpc });
      nhan.hidden = true;
      o.lopNhan.appendChild(nhan);
      const q = { ...n, laNpc, nv: nguoi, nhan };
      M.npcs.push(q);
      return q;
    };
    M.themNguoi = themNguoiO;
    // Dựng lại va chạm từ lưới gốc rồi chặn lại NPC, người đứng câu còn hiện và trang trí lễ (người ẩn không vẽ, không chặn đường)
    M.dungLaiVaCham = () => {
      const moi = HO.vaChamTu(ras.diDuoc.slice(), ras.co.slice(), W, H);
      for (const n of M.npcs) if (n.laNpc || (!n.di && !n.that && !n.an)) moi.chanThem(hopChan(n));
      for (const q of M.trangTri || []) for (const h of q.chan) moi.chanThem(h);
      for (const q of M.vatDat || []) for (const h of q.chan) moi.chanThem(h);
      Object.assign(M.vaCham, { diem: moi.diem, chanDiDuoc: moi.chanDiDuoc, chanThem: moi.chanThem });
      M.luoi = HO.taoLuoi(moi.chanDiDuoc, W, H);
    };
    // ẩn hoặc hiện lại một người thêm (bớt người câu giả khi có người chơi thật)
    M.datAn = (q, an) => {
      q.an = an;
      M.dungLaiVaCham();
    };
    // NPC của map, cộng NPC game gọi thêm (o.npcThem: ?npcThu của choi.js, thử NPC của map chưa vào game)
    for (const n of [...(def.npc || []), ...(o.npcThem?.(M, def) || [])]) {
      const hs = o.hoSoNpc?.(n.id) || {};
      themNguoiO({ ...n, ten: hs.ten || n.id, tp: hs.tp }, true);
      vc.chanThem(hopChan(n));
    }
    for (const n of o.themNguoi?.(M, def) || []) {
      themNguoiO(n, false);
      if (!n.di) vc.chanThem(hopChan(n)); // người đứng câu chặn chỗ; người đi lại thì không
    }
    M.luoi.xoaNho();
    return M;
  }

  // ---------- trang trí lễ (choi-chung/du-lieu.json leHoi.ds[].vat): vật thư viện đặt quanh chỗ xuất hiện của map lưới ô ----------
  // Atlas thư viện tải một lần, giữ qua các map (không nằm trong def._urls nên không bị boAnhMap bỏ).
  let thuVienLe = null;
  async function docThuVien() {
    if (!thuVienLe) {
      thuVienLe = (async () => {
        const bang = await layJson(o.thuVien, { cache: 'no-cache' });
        const goc = gocCua(o.thuVien);
        const tex = new Map();
        for (const f of new Set(Object.values(bang).map((d) => d.file))) tex.set(f, await taiTex(new URL(f, goc).href));
        return (vid) => {
          const d = bang[vid];
          if (!d) ghiLoi(`thư viện vật: thiếu "${vid}"`);
          return d ? { d, khung: d.khung.map(([x, y, w, h]) => new Texture({ source: tex.get(d.file).source, frame: new Rectangle(x, y, w, h) })) } : null;
        };
      })().catch((e) => { thuVienLe = null; throw e; });
    }
    return thuVienLe;
  }
  // Chỗ đặt: cách spawn 40-220 ô (quét lưới 6 ô, gần spawn trước), hộp chặn nằm trọn trên đất đi được, hình không đè lên nước,
  // cổng; cách mép nước câu được từ 45 ô (không chiếm bến, chỗ đứng câu); hình không che thân NPC, chân cách NPC từ 40 ô (NPC vẫn
  // thấy rõ, đi tới nói chuyện được); nép trước hoặc bên một vật cao của map (nhà, quán, cây: `mo` trong vat.json, hộp chặn cách
  // nhau không quá 16 ô) như đồ Tết bày trước hiên, không đứng giữa sân; sau khi đặt vẫn còn lối rộng từ 90 ô cả ngang lẫn dọc
  // qua chỗ đó (không chặn lối chính). Quét theo thứ tự cố định nên mọi máy đặt cùng chỗ; không có chỗ hợp thì bỏ vật đó.
  const DAT_GAN = 40, DAT_XA = 220, LOI_CHINH = 90, CACH_CONG = 50, CACH_NHAU = 36, CACH_NUOC = 45, CACH_NPC = 40, NEP = 16, DAI_LOI = 320, BUOC_QUET = 6;
  function choTrangTri(M, kv, daDat) {
    const sp = M.def.spawn || { x: M.rong / 2, y: M.cao / 2 };
    const [, , kw, kh] = kv.d.khung[0];
    const dai = (x, y, dx, dy) => { // số ô đi được liên tiếp từ (x, y) theo hướng (dx, dy), tối đa DAI_LOI
      let n = 0;
      while (n < DAI_LOI && M.vaCham.diem(x + dx * (n + 1), y + dy * (n + 1))) n++;
      return n;
    };
    const giao = (a, b) => a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3];
    const no = ([x0, y0, x1, y1], d) => [x0 - d, y0 - d, x1 + d, y1 + d];
    const vatCao = M.vats.filter((q) => q.mo && !q.le).flatMap((q) => hopVatO({ d: q.d }, q).chan);
    // vùng con vật đi trên đất (ngựa trong bãi, trâu, gà, sóc, cò; bỏ côn trùng bay nhỏ hơn 12 ô): hộp đường đi cộng hình con vật
    const vungThu = (M.conVat || []).filter((c) => c.d.khung[0][3] >= 12).map((c) => {
      const xs = c.cv.duong.map((p) => p[0]), ys = c.cv.duong.map((p) => p[1]);
      const [, , w, h] = c.d.khung[0];
      return no([Math.min(...xs) - w / 2, Math.min(...ys) - h, Math.max(...xs) + w / 2, Math.max(...ys)], 8);
    });
    const ungVien = [];
    for (let y = sp.y - DAT_XA; y <= sp.y + DAT_XA; y += BUOC_QUET) {
      for (let x = sp.x - DAT_XA; x <= sp.x + DAT_XA; x += BUOC_QUET) {
        const d = Math.hypot(x - sp.x, y - sp.y);
        if (d >= DAT_GAN && d <= DAT_XA) ungVien.push([Math.round(x), Math.round(y), d]);
      }
    }
    ungVien.sort((a, b) => a[2] - b[2] || a[1] - b[1] || a[0] - b[0]);
    // lượt 1: nép trước vật cao có hộp chặn; lượt 2 (map không có vật cao gần spawn, như Phố Cầu Son chỉ có lớp che): nép cạnh bất kỳ
    // thứ gì chặn đường (tường, bồn cây, mép sân) trong NEP ô bên trái, phải hay phía trên
    for (const luot of [1, 2]) for (const [x, y] of ungVien) {
      const v = { x, y, lat: false };
      const g = hopVatO(kv, v);
      const chan = g.chan.length ? g.chan : [[x - kw / 2, y - 2, x + kw / 2, y]];
      const [ax, ay, bx, by] = g.anh;
      if (ax < 2 || ay < 2 || bx > M.rong - 2 || by > M.cao - 2) continue;
      let duoc = true;
      for (const [x0, y0, x1, y1] of chan) {
        for (let yy = Math.floor(y0); yy <= Math.ceil(y1) && duoc; yy++) for (let xx = Math.floor(x0); xx <= Math.ceil(x1); xx++) if (!M.vaCham.diem(xx, yy)) { duoc = false; break; }
      }
      if (!duoc) continue;
      if ([[ax, ay], [bx, ay], [ax, by], [bx, by], [(ax + bx) / 2, by]].some(([px, py]) => M.nuocO.trenNuoc(px, py))) continue;
      if (M.nuocO.khoangCach(x, y) < CACH_NUOC) continue;
      if (daDat.some((q) => giao([q.anh[0] - CACH_NHAU, q.anh[1], q.anh[2] + CACH_NHAU, q.anh[3]], g.anh))) continue; // hình đè vật map thì được (xếp theo y)
      if (M.cong.some((c) => Math.hypot(Math.max(c.vung.x - x, 0, x - c.vung.x - c.vung.w), Math.max(c.vung.y - y, 0, y - c.vung.y - c.vung.h)) < CACH_CONG)) continue;
      if (M.npcs.some((n) => n.laNpc && (Math.hypot(n.x - x, n.y - y) < CACH_NPC || giao([n.x - 22, n.y - 64, n.x + 22, n.y + 8], g.anh)))) continue;
      if (vungThu.some((h) => giao(h, g.anh))) continue;
      const [c0, c2, c1, c3] = chan[0];
      const cy = Math.floor(c3) - 1, cx = Math.floor((c0 + c1) / 2);
      const trai = dai(c0, cy, -1, 0), phai = dai(c1, cy, 1, 0), tren = dai(cx, c2, 0, -1), duoi = dai(cx, c3, 0, 1);
      if (trai + phai < LOI_CHINH || tren + duoi < LOI_CHINH) continue;
      if (luot === 1 ? !vatCao.some((h) => giao(no(h, NEP), chan[0]) && y >= h[3]) : Math.min(trai, phai, tren) > NEP) continue; // lượt 1: đứng trước (thấp hơn chân) vật cao, không bị tán che
      return v;
    }
    return null;
  }
  // đặt (hoặc đặt lại) trang trí lễ theo danh sách id vật thư viện trên map đang chạy; [] là dọn hết
  async function datTrangTri(ids) {
    const M = T.M;
    if (!M?.o || !o.thuVien) return;
    const khoa = ids.join(',');
    if (M.khoaTrangTri === khoa) return;
    const lay = ids.length ? await docThuVien() : null;
    if (T.M !== M) return; // đã sang map khác trong lúc tải
    for (const q of M.trangTri || []) {
      M.vats.splice(M.vats.indexOf(q), 1);
      q.sp.destroy();
    }
    M.trangTri = [];
    M.khoaTrangTri = khoa;
    for (const id of ids) {
      const kv = lay(id);
      if (!kv) continue;
      const v = choTrangTri(M, kv, M.trangTri);
      if (!v) continue;
      const sp = new Sprite(kv.khung[0]);
      datSpriteO(sp, kv.d, v.x, v.y, v.lat);
      lopY.addChild(sp);
      const g = hopVatO(kv, v);
      const q = { id, x: v.x, y: v.y, sp, d: kv.d, khung: kv.khung, mo: !!kv.d.mo, anh: g.anh, chan: g.chan, pha: 0, le: true };
      M.vats.push(q);
      M.trangTri.push(q);
    }
    M.dungLaiVaCham();
    M.luoi.xoaNho?.();
  }

  // ---------- vật đặt theo toạ độ cho sẵn (nội thất nhà riêng, nha.js) ----------
  // ds: [{ khoa, url, neo: [nx, ny] (thiếu thì giữa đáy ảnh), chan: [[x0, y0, x1, y1]] (ô quanh neo, chưa lật) hoặc null, x, y, lat,
  // nen, mo, z }]: ảnh một khung (pixel, 1 px ảnh = 1 ô) đặt neo tại (x, y), xếp theo y (hoặc z cho sẵn) như vật map, mờ khi đi
  // sau, chặn đường như vật map; `nen` (thảm, chiếu) nằm dưới mọi vật và người, không mờ. Đặt lại cả danh sách mỗi lần gọi ([] là
  // dọn hết); ảnh bỏ khỏi bộ nhớ khi rời map (boAnhMap).
  // Trả các vật đã đặt [{ khoa, sp, anh, chan }].
  async function datVatDat(ds) {
    const M = T.M;
    if (!M?.o) return [];
    const tex = await Promise.all(ds.map((v) => taiTex(v.url).catch(() => null)));
    if (T.M !== M) return [];
    for (const q of M.vatDat || []) {
      if (!q.nen) M.vats.splice(M.vats.indexOf(q), 1);
      q.sp.destroy();
    }
    M.vatDat = [];
    ds.forEach((v, i) => {
      if (!tex[i]) return;
      (M.urlDat ||= new Set()).add(v.url);
      const d = { neo: v.neo || [Math.round(tex[i].width / 2), tex[i].height], khung: [[0, 0, tex[i].width, tex[i].height]], chan: v.chan };
      const sp = new Sprite(tex[i]);
      datSpriteO(sp, d, v.x, v.y, v.lat);
      if (v.nen) sp.zIndex = -1e6 + Math.round(v.y);
      else if (Number.isFinite(v.z)) sp.zIndex = Math.round(v.z); // đồ để trên đồ khác (đèn trên giường) vẽ trên đồ đó
      lopY.addChild(sp);
      const g = hopVatO({ d }, v);
      const q = { id: v.khoa, khoa: v.khoa, x: v.x, y: v.y, sp, d, anh: g.anh, chan: g.chan, mo: !!v.mo, nen: !!v.nen, pha: 0 };
      if (!v.nen) M.vats.push(q);
      M.vatDat.push(q);
    });
    M.dungLaiVaCham();
    M.luoi.xoaNho?.();
    return M.vatDat;
  }
  // Bóng món đang đặt khi trang trí: b = { url, neo (thiếu thì giữa đáy ảnh), x, y, lat, nen, z, hop: [[x0, y0, x1, y1]] (ô thế
  // giới), ok } hoặc null (bỏ). Ảnh mờ một nửa xếp theo y như món thật, viền hộp chân nét 1 ô: xanh lá là đặt được, đỏ là không.
  let bongDat = null;
  let lanBong = 0;
  async function datBongDat(b) {
    const lan = ++lanBong;
    if (!b || !T.M?.o) {
      bongDat?.destroy();
      bongDat = null;
      vienDat.clear();
      return;
    }
    const tex = await taiTex(b.url).catch(() => null);
    if (lan !== lanBong || !tex || !T.M) return;
    if (!bongDat || bongDat.destroyed) {
      bongDat = new Sprite(tex);
      lopY.addChild(bongDat);
    }
    bongDat.texture = tex;
    bongDat.alpha = 0.6;
    datSpriteO(bongDat, { neo: b.neo || [Math.round(tex.width / 2), tex.height] }, b.x, b.y, b.lat);
    bongDat.zIndex = (b.nen ? -1e6 + Math.round(b.y) : Number.isFinite(b.z) ? Math.round(b.z) : Math.round(b.y)) + 1;
    vienDat.clear();
    for (const [x0, y0, x1, y1] of b.hop) {
      const [a, c, e, f] = [Math.round(x0), Math.round(y0), Math.round(x1), Math.round(y1)];
      vienDat.rect(a, c, e - a, 1).rect(a, f - 1, e - a, 1).rect(a, c, 1, f - c).rect(e - 1, c, 1, f - c);
    }
    vienDat.fill({ color: b.ok ? 0x77c947 : 0xd94935 });
  }

  function capNhatO(M, dt) {
    M.tg += dt;
    for (const v of M.dongHo) v.sp.texture = v.khung[Math.floor((M.tg + v.pha) * v.d.fps) % v.khung.length];
    for (const v of M.vats) {
      if (v.noi) v.sp.y = v.y0 + Math.sin(M.tg * 1.7 + v.pha) * 0.9;
      if (v.xoay) v.sp.rotation += v.xoay * dt;
    }
    if (M.nuocMem) M.nuocMem.capNhat(M.tg, dt);
    // Mờ vật khi người đứng sau (chân người cao hơn neo vật, thân người chồng lên hình vật): vật cao (`mo` trong vat.json: nhà,
    // quán, cây) mờ khi chồng bất kỳ phần nào; vật khác (chõng tre, ghế, kẻng, bụi) mờ khi che từ một phần ba thân người trở lên,
    // nên đứng sau chõng trước quán Ông Ba vẫn thấy người. Độ mờ chuyển dần như map cũ (lớp mịn xoá cần theo alpha đang hiện).
    const u = M.tl;
    const than = [nv.x - 14 * u, nv.y - 110 * u, nv.x + 14 * u, nv.y];
    const he = 1 - Math.exp(-10 * dt);
    for (const v of M.vats) {
      const a = v.anh;
      let muc = 1;
      if (nv.y < v.y && than[0] < a[2] && than[2] > a[0] && than[1] < a[3] && than[3] > a[1]) {
        if (v.mo || Math.min(than[3], a[3]) - Math.max(than[1], a[1]) >= (than[3] - than[1]) / 3) muc = 0.5;
      }
      if (v.sp.alpha === muc) continue;
      v.sp.alpha += (muc - v.sp.alpha) * he;
      if (Math.abs(muc - v.sp.alpha) < 0.01) v.sp.alpha = muc;
    }
    const bayGio = Date.now() / 1000;
    for (const c of M.conVat) {
      const t = c.cv.chuKy ? bayGio % c.cv.chuKy : (M.tg + c.lech) % c.tong;
      const hien = t < c.tong;
      if (c.sp.visible !== hien) c.sp.visible = hien;
      if (!hien) continue;
      const d = c.doan.find((x) => t >= x.tu && t < x.tu + x.dai) || c.doan[c.doan.length - 1];
      const u = Math.min(1, (t - d.tu) / d.dai);
      c.sp.texture = c.khung[c.d.fps ? Math.floor((M.tg + c.pha) * c.d.fps) % c.khung.length : 0];
      // hình vẽ quay trái; đi sang phải thì lật
      datSpriteO(c.sp, c.d, d.a[0] + (d.b[0] - d.a[0]) * u, d.a[1] + (d.b[1] - d.a[1]) * u, d.phai);
    }
  }

  // gợn nước khi phao rơi, cá cắn: 4 khung vòng elip nở dần (gạch trắng ngắn rồi xanh nhạt), mỗi nét 1 ô, màu đặc
  function veGonO(dt) {
    const g = gonSong;
    g.clear();
    for (let i = T.songs.length - 1; i >= 0; i--) {
      const s = T.songs[i];
      s.t += dt;
      const f = Math.floor(s.t / 0.14);
      if (f >= 4) {
        T.songs.splice(i, 1);
        continue;
      }
      const rx = 3 + f * 3, ry = 2 + Math.round(f * 1.5);
      const cx = Math.round(s.x), cy = Math.round(s.y);
      const co = new Set();
      for (let a = 0; a < 128; a++) {
        const t = (a / 128) * Math.PI * 2;
        if (Math.abs(Math.sin(t)) > 0.75 && f > 1) continue;
        const x = Math.round(cx + rx * Math.cos(t)), y = Math.round(cy + ry * Math.sin(t));
        if (co.has(x * 65536 + y)) continue;
        co.add(x * 65536 + y);
        g.rect(x, y, 1, 1);
      }
      g.fill({ color: f < 2 ? 0xf6f2e8 : 0xb2e7f7 });
    }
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
    M.nuocMem?.lop.destroy({ children: true });
    for (const v of M.vats) {
      v.sp.destroy();
      v.nhanEl?.remove();
    }
    for (const q of M.vatDat || []) if (!q.sp.destroyed) q.sp.destroy();
    if (bongDat) datBongDat(null);
    for (const n of M.npcs) {
      n.nv.destroy({ children: true });
      n.nhan.remove();
    }
    for (const c of M.conVat || []) c.sp.destroy();
    M.huy = true;
  }

  // Tải mảnh nền giao khung nhìn mở rộng; hủy mảnh đã ra ngoài quá 3 giây.
  function capNhatManh(M, dt, bao) {
    if (M.o && !M.def.mem) return; // map lưới ô nạp đủ mảnh nền khi dựng; map mềm nét nạp dần (toạ độ ô)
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
            if (M.def.mem) t.source.scaleMode = 'linear';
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
      anh.src = `${M.def.goc}${d.file}`;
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
    datCheDo(!!M.o);
    nv.scale.set(M.tl);
    if (cu) huyMap(cu, new Set(M.tiles.map((m) => m.url)));
    T.duong = [];
    T.sauKhiToi = null;
    T.dem = { id: null, t: 0 };
    T.songs.length = 0;
    T.tBatDauMap = performance.now();
    T.khungDem = 0;
    let sp = vao || def.spawn || { x: def.kichThuoc.w / 2, y: def.kichThuoc.h / 2 };
    // chỗ đứng lưu từ bản cũ (toạ độ khác lưới) hoặc từ map đã đổi: không đứng được trên map lưới ô thì về spawn
    if (M.o && def.spawn && !M.vaCham.chanDiDuoc(sp.x, sp.y)) sp = def.spawn;
    datViTri(sp.x, sp.y, sp.huong || 'xuong');
    if (congNghi && M.cong.some((c) => c.id === congNghi)) M.nghi[congNghi] = { ra: 0 };
    if (T.goLoi) dungGoLoi();
    o.khiDoiMap?.(M);
    if (!M.o) dungMatNuoc(M).catch((e) => ghiLoi(`mặt nước ${id}: ${e?.message || e}`));
    // đợi mảnh nền trong khung đầu tiên
    capNhatManh(M, 0, def.taiNguyen?.baoTruoc ?? 400);
    await Promise.all(M.tiles.filter((m) => m.hua).map((m) => m.hua));
    capNhatManh(M, 0, def.taiNguyen?.baoTruoc ?? 400);
    return M;
  }

  // ---------- camera ----------
  // Map cũ: góc nhìn % kiểu "sharp bilinear" (rt). Map lưới ô: góc nhìn cố định mọi thiết bị (tinhS): 1 ô = sF px thiết bị; vẽ ở
  // s nguyên = ceil(sF) rồi trình duyệt co canvas về đúng màn (lọc mịn) khi sF lẻ, sF gần nguyên thì vẽ thẳng s = sF (nét nhất).
  // Khung nhìn không lớn hơn map (trừ map nhà: hiện trọn nhà, ngoài nhà nền MAU_NGOAI_NHA). theGioi phóng s lần: map,
  // vật, gợn nước nearest phóng nguyên lần, diễn viên mềm lọc mịn có mipmap; camera làm tròn về px canvas (1/s ô).
  let coThietBi = null; // cỡ px thiết bị đo bằng ResizeObserver (chính xác hơn innerWidth x DPR)
  function kichThuocThietBi() {
    const d = dpr();
    const cw = window.innerWidth * d, ch = window.innerHeight * d;
    // cỡ đo chỉ dùng khi khớp innerWidth x DPR (lệch do làm tròn); trình duyệt giả lập DPR có thể báo sai
    const hop = (a, b) => a && Math.abs(a - b) <= 2;
    return { w: hop(coThietBi?.w, cw) ? coThietBi.w : Math.round(cw), h: hop(coThietBi?.h, ch) ? coThietBi.h : Math.round(ch) };
  }
  // Góc nhìn cố định (người dùng chốt theo 1960x888 px thiết bị thấy 980x445 ô): khung 960x540 ô phủ kín màn,
  // sF = max(W / 960, H / 540, W / rộng map, H / cao map); sF cách số nguyên gần nhất dưới 6% thì lấy số nguyên đó (không co).
  // Map nhà (def.nha): s nguyên lớn nhất mà cả nhà nằm trọn trong khung; ngoài nhà là nền MAU_NGOAI_NHA.
  // GUI che mép (bảng trang trí) không đổi s, chỉ dời camera (datCameraO) để đặt đồ không bị nhảy cỡ.
  function tinhS(M, dev) {
    if (M.def.nha) {
      const s = Math.max(1, Math.floor(Math.min(dev.w / M.rong, dev.h / M.cao) + 1e-9));
      return { s, sF: s };
    }
    const sMin = Math.max(dev.w / M.rong, dev.h / M.cao);
    let sF = Math.max(dev.w / HO.KHUNG_O.w, dev.h / HO.KHUNG_O.h, sMin);
    const n = Math.round(sF);
    if (n >= 1 && n >= sMin - 1e-9 && Math.abs(sF - n) / sF < 0.06) sF = n;
    return { s: Math.max(1, Math.ceil(sF - 1e-9)), sF };
  }
  // đổi giữa map cũ (stage chứa ảnh rt) và map lưới ô (stage chứa thẳng theGioi, phóng s lần)
  function datCheDo(laO) {
    if (T.cheDoO === laO) return;
    T.cheDoO = laO;
    app.stage.removeChildren();
    app.stage.addChild(laO ? theGioi : anhCanh);
    app.canvas.style.imageRendering = laO ? 'pixelated' : '';
    T.vw = 0;
    T.vh = 0;
    T.dprO = 0;
    if (!laO) app.renderer.resize(window.innerWidth, window.innerHeight, dpr()); // Pixi đặt lại cỡ CSS của canvas
  }
  function tinhKhung() {
    T.rongKhung = app.screen.width;
    T.caoKhung = app.screen.height;
  }
  function kh() {
    if (T.M?.o) return { trai: T.trai, phai: T.trai + T.vw, tren: T.tren, duoi: T.tren + T.vh };
    const nuaR = T.rongKhung / T.zoom / 2;
    const nuaC = T.caoKhung / T.zoom / 2;
    return { trai: T.camX - nuaR, phai: T.camX + nuaR, tren: T.camY - nuaC, duoi: T.camY + nuaC };
  }
  // Bản thử mềm: canvas đúng px thiết bị, theGioi phóng sF lẻ (không phóng nguyên lần), ảnh lọc tuyến tính; camera không làm tròn
  // (trượt mượt từng phần px), vẫn kẹp trong map. Góc nhìn như map lưới ô (tinhS: khung 960x540 ô phủ kín màn).
  function datCameraMem(M, d, dev) {
    const { sF } = tinhS(M, dev);
    const vw = dev.w / sF, vh = dev.h / sF;
    if (vw !== T.vw || vh !== T.vh || sF !== T.sF || d !== T.dprO) {
      Object.assign(T, { s: sF, sF, vw, vh, dprO: d });
      app.renderer.resize(dev.w, dev.h, 1);
      app.canvas.style.width = `${dev.w / d}px`;
      app.canvas.style.height = `${dev.h / d}px`;
      app.canvas.style.imageRendering = 'auto';
      locTheoCo(sF / 2);
    }
    T.zoom = sF / d;
    T.q = sF;
    T.rongKhung = dev.w / d;
    T.caoKhung = dev.h / d;
    let fx = nv.x, fy = nv.y - 40 * M.tl;
    const cd = T.camDi;
    if (cd) {
      const den = cd.den || { x: fx, y: fy };
      const u = cd.T > 0 ? Math.min(1, cd.t / cd.T) : 1;
      const e = u * u * (3 - 2 * u);
      fx = cd.tu.x + (den.x - cd.tu.x) * e;
      fy = cd.tu.y + (den.y - cd.tu.y) * e;
      if (!cd.den && u >= 1) T.camDi = null;
    }
    T.trai = kep(fx - vw / 2, 0, Math.max(0, M.rong - vw));
    T.tren = kep(fy - vh / 2, 0, Math.max(0, M.cao - vh));
    T.camX = T.trai + vw / 2;
    T.camY = T.tren + vh / 2;
    theGioi.scale.set(sF);
    theGioi.position.set(-T.trai * sF, -T.tren * sF);
  }
  function datCameraO() {
    const M = T.M;
    const d = dpr();
    const dev = kichThuocThietBi();
    if (rigMem && !M.def.nha) return datCameraMem(M, d, dev);
    const { s, sF } = tinhS(M, dev);
    const vw = Math.ceil(dev.w / sF - 1e-9), vh = Math.ceil(dev.h / sF - 1e-9);
    if (vw !== T.vw || vh !== T.vh || s !== T.s || sF !== T.sF || d !== T.dprO) {
      Object.assign(T, { s, sF, vw, vh, dprO: d });
      app.renderer.resize(vw * s, vh * s, 1);
      app.canvas.style.width = `${(vw * sF) / d}px`;
      app.canvas.style.height = `${(vh * sF) / d}px`;
      app.canvas.style.imageRendering = s === sF ? 'pixelated' : 'auto'; // co lẻ: lọc mịn, không răng cưa
      RigMod.locPixel(rig, s * (rig.pixel?.tiLe || 1)); // nhân vật pixel: nearest khi mỗi px sprite >= 1 px canvas
      locTheoCo(s / 2); // xe, thú cưng pixel B: 2 px sprite mỗi ô
    }
    T.zoom = sF / d; // px CSS mỗi ô
    T.q = s;
    T.rongKhung = (vw * sF) / d;
    T.caoKhung = (vh * sF) / d;
    // camera nhắm giữa thân người, kẹp trong map. Map nhà: camera đứng yên, nhà đặt trong vùng thấy (khung trừ GUI che mép phải,
    // dưới, T.che px CSS): ngang giữa; dọc dồn 3/4 chỗ thừa lên trên cho HUD trên, nhà cao hơn vùng thấy thì tràn đều hai đầu
    if (M.def.nha) {
      const dat = (vung, map, k) => Math.round((map - vung) * (vung >= map ? k : 0.5));
      T.trai = dat((dev.w - T.che.phai * d) / s, M.rong, 0.5);
      T.tren = dat((dev.h - T.che.duoi * d) / s, M.cao, 0.75);
    } else {
      // đích camera tạm (datDichCamera, màn mở đầu): trượt về điểm khác người chơi, toạ độ làm tròn ô nguyên
      let fx = nv.x, fy = nv.y - 40 * M.tl, ra = (v) => Math.round(v * s) / s;
      const cd = T.camDi;
      if (cd) {
        const den = cd.den || { x: fx, y: fy };
        const u = cd.T > 0 ? Math.min(1, cd.t / cd.T) : 1;
        const e = u * u * (3 - 2 * u);
        fx = cd.tu.x + (den.x - cd.tu.x) * e;
        fy = cd.tu.y + (den.y - cd.tu.y) * e;
        ra = Math.round;
        if (!cd.den && u >= 1) T.camDi = null;
      }
      T.trai = kep(ra(fx - vw / 2), 0, Math.max(0, M.rong - vw));
      T.tren = kep(ra(fy - vh / 2), 0, Math.max(0, M.cao - vh));
    }
    T.camX = T.trai + vw / 2;
    T.camY = T.tren + vh / 2;
    theGioi.scale.set(s);
    theGioi.position.set(-T.trai * s, -T.tren * s);
  }
  function datCamera() {
    const nen = T.M.def.nha ? MAU_NGOAI_NHA : MAU_CO;
    if (T.mauNen !== nen) app.renderer.background.color = T.mauNen = nen;
    if (T.M.o) return datCameraO();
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
    if (T.M.o || T.rongKhung > 1) datCamera();
  }

  // ---------- xe ----------
  // T.xe khi đang cưỡi (xe.js đặt qua datXe): { id, toc: hệ số tốc độ, hop: { ngang, cheo, doc: [rx, ry] }, hopNho: [rx, ry] } (ô);
  // null khi đi bộ. Map lưới ô: thân xe chiếm hộp ±rx x ±ry ô quanh neo theo hướng nhìn (ngang: trai, phai; doc: xuong, len; cheo:
  // bốn hướng chéo); hộp kiểm bằng lưới đã co theo hộp chân (điểm chân đứng được là cả hộp ±CHAN_X x ±CHAN_Y trống), lấy mẫu dày
  // đủ phủ kín hộp xe, nên NPC, người đứng câu, trang trí lễ chặn xe như chặn chân. Map cũ: va chạm như đi bộ.
  function datXe(xe) {
    T.xe = xe;
    T.duong = [];
    T.sauKhiToi = null;
  }
  const loaiHop = (h) => (h === 'trai' || h === 'phai' ? 'ngang' : h === 'xuong' || h === 'len' ? 'doc' : 'cheo');
  function hopDiDuoc(x, y, [rx, ry]) {
    const kt = T.M.vaCham.chanDiDuoc;
    const bx = Math.max(0, rx - HO.CHAN_X), by = Math.max(0, ry - HO.CHAN_Y);
    const nx = Math.ceil(bx / HO.CHAN_X), ny = Math.ceil(by / HO.CHAN_Y);
    for (let i = 0; i <= nx; i++) {
      const px = nx ? x - bx + (2 * bx * i) / nx : x;
      for (let j = 0; j <= ny; j++) if (!kt(px, ny ? y - by + (2 * by * j) / ny : y)) return false;
    }
    return true;
  }
  const coHopXe = (xe = T.xe) => !!(xe?.hop && T.M?.o);
  // xe `xe` (mặc định xe đang cưỡi) đứng được ở (x, y): hộp nhỏ nhất của xe vừa chỗ; đi bộ: chân đứng được
  const xeVua = (x, y, xe = T.xe) => (coHopXe(xe) ? hopDiDuoc(x, y, xe.hopNho) : T.M.vaCham.chanDiDuoc(x, y));
  // Một bước (dx, dy) của người chơi, trả [x, y] hoặc null (kẹt). Đi bộ: hộp chân, trượt dọc tường. Cưỡi xe: thân xe theo hướng
  // đang nhìn; không được thì hộp nhỏ nhất của xe (lách qua chỗ hẹp, vừa quay đầu sát vật); đang kẹt cả hộp nhỏ (vừa qua cổng,
  // xe chuyển map ra sát vật) thì như chân người để lái ra.
  function buoc(dx, dy) {
    const M = T.M;
    if (!coHopXe()) return M.f.buocTruot(M.vaCham.chanDiDuoc, nv.x, nv.y, dx, dy);
    for (const hop of [T.xe.hop[loaiHop(nv.huong)], T.xe.hopNho]) {
      if (!hopDiDuoc(nv.x, nv.y, hop)) continue;
      const b = M.f.buocTruot((x, y) => hopDiDuoc(x, y, hop), nv.x, nv.y, dx, dy);
      if (b) return b;
    }
    return hopDiDuoc(nv.x, nv.y, T.xe.hopNho) ? null : M.f.buocTruot(M.vaCham.chanDiDuoc, nv.x, nv.y, dx, dy);
  }
  // lưới tìm đường của xe `xe` (dựng theo hộp nhỏ nhất của xe, dựng lại khi va chạm map đổi hay đổi xe) và hàm va chạm của nó
  function luoiXe(xe) {
    const M = T.M;
    if (M.luoiXe?.cua !== M.luoi || M.luoiXe.id !== xe.id) {
      const hop = xe.hopNho;
      const kt = (x, y) => hopDiDuoc(x, y, hop);
      M.luoiXe = { cua: M.luoi, id: xe.id, kt, luoi: HO.taoLuoi(kt, M.rong, M.cao) };
    }
    return M.luoiXe;
  }
  // lưới tìm đường và hàm va chạm của người chơi: đi bộ hay cưỡi xe
  function luoiDi() {
    if (!coHopXe()) return [T.M.luoi, chanDiDuoc];
    const l = luoiXe(T.xe);
    return [l.luoi, l.kt];
  }
  // chỗ gần (x, y) nhất mà xe `xe` đứng vừa (tâm ô lưới A* của xe, trong khoảng 240 ô), null nếu không có
  function choXe(x, y, xe) {
    if (!coHopXe(xe)) return null;
    const { luoi } = luoiXe(xe);
    const c = luoi.gan(x, y, 40);
    return c && luoi.tam(c.c, c.r);
  }

  function diToiDiem(x, y, xong = null) {
    const [luoi, kt] = luoiDi();
    const d = T.M.f.timDuong(luoi, kt, nv.x, nv.y, x, y);
    if (!d) {
      o.khiThongBao?.(coHopXe() ? 'Xe không vào tới chỗ đó được' : 'Không đi tới được chỗ đó');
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
  // Map cũ: đa giác nước trừ lối đi, cầu, lá sen, đá bờ. Map lưới ô: raster ô (nước câu được, khoảng cách tới nước).
  // id vùng nước tại (x, y) của map M (mặt nước không có lối đi, cầu, bến đè lên, không phải lá sen, đá bờ), không thì null;
  // map lưới ô: loại nước (song, ao, muong, ruong, sau) của ô nước câu được
  const laNuocCua = (M) => (x, y) => {
    if (M.o) return M.nuocO.cau(x, y) ? M.nuocO.loai(x, y) : null;
    if (M.vaCham.trongVungDiDuoc(x, y)) return null;
    const n = M.nuoc.find((q) => trongHop(x, y, q.b) && trongDaGiac(x, y, q.poly));
    if (!n) return null;
    const m = M.matNuoc;
    if (m && !m.mat[Math.floor(y / O_MAT) * m.w + Math.floor(x / O_MAT)]) return null;
    return n.id;
  };
  // điểm bấm có phải mặt nước (không tính cầu, bến đi được đè lên nước)
  const trenNuoc = (x, y) => (T.M.o ? T.M.nuocO.trenNuoc(x, y) && !T.M.vaCham.chanDiDuoc(x, y) : !!laNuocCua(T.M)(x, y));
  // khoảng cách từ (x, y) tới mép nước gần nhất của map đang chạy (0 nếu đang ở trên nước)
  function khoangCachNuoc(x, y) {
    const M = T.M;
    if (M.o) return M.nuocO.khoangCach(x, y);
    let m = Infinity;
    for (const n of M.nuoc) {
      const ngoai = Math.max(n.b[0] - x, 0, x - n.b[2], n.b[1] - y, y - n.b[3]); // không lớn hơn khoảng cách thật tới hộp bao
      if (ngoai > m) continue;
      if (trongDaGiac(x, y, n.poly)) return 0;
      m = Math.min(m, khoangCachVien(x, y, n.poly));
    }
    return m;
  }
  // map lưới ô: chân cách mép nước câu được không quá 30 ô (50 px cũ) và đang đứng trên chỗ đi được
  const ganNuoc = (x = nv.x, y = nv.y) => (T.M.o ? khoangCachNuoc(x, y) <= HO.TAM_CAU && T.M.vaCham.chanDiDuoc(x, y) : khoangCachNuoc(x, y) <= GAN_NUOC);
  // chỗ đứng câu gần (x, y) nhất: đi được và cách mép nước không quá GAN_NUOC (map lưới ô: 30 ô, chừa 3 ô); tranh: chỗ đó khít
  // với người chơi thật khác thì lấy chỗ trống câu được gần nhất (choTrong)
  function diemDungCau(x, y, tranh = false) {
    const M = T.M;
    let p;
    if (M.o) {
      const c = M.luoi.gan(x, y, 60, (cc, rr) => {
        const q = M.luoi.tam(cc, rr);
        return M.nuocO.khoangCach(q.x, q.y) <= HO.TAM_CAU - 3;
      });
      p = c && M.luoi.tam(c.c, c.r);
    } else p = diemGanNhat(x, y, (px, py) => chanDiDuoc(px, py) && khoangCachNuoc(px, py) <= GAN_NUOC - 4, 520, 12, (px, py) => Math.hypot(px - x, py - y));
    return p && tranh && khitNguoiThat(p.x, p.y) ? choTrong(p.x, p.y, true) || p : p;
  }

  // ---------- không đứng khít người chơi thật ----------
  // Người chơi thật khác (choi-chung.js) không chặn đường, nên hai người tới cùng một chỗ thì hình chồng khít, nhãn đè nhau.
  // Chân cách chỗ đứng của một người thật (n.dich: chỗ họ đang đi tới hoặc đứng) dưới KHIT là khít; chỗ trống cách mọi người đang
  // đứng (người thật, NPC, người đứng câu; không tính người câu giả đi lại) từ CACH_NGUOI trở lên, tức đứng cạnh nhau vai sát vai.
  const KHIT = 34; // px thế giới cũ (nhân T.M.tl), khoảng nửa thân người
  const CACH_NGUOI = 56; // px thế giới cũ
  const choNguoi = (n) => (n.that ? n.dich || n.nv : n.nv); // dich của người câu giả là chỗ phao, không phải chỗ đứng
  const dangDung = (n) => !n.an && !n.roi && !n.di;
  function khitNguoiThat(x = nv.x, y = nv.y) {
    const r = KHIT * T.M.tl;
    return T.M.npcs.some((n) => n.that && dangDung(n) && Math.hypot(choNguoi(n).x - x, choNguoi(n).y - y) < r);
  }
  // chỗ trống gần (x, y) nhất, đi được; ưu tiên bước ngang (dọc bờ) hơn lên xuống; cau: chỉ lấy chỗ còn câu được; không có thì null
  function choTrong(x, y, cau = false) {
    const M = T.M;
    const r = CACH_NGUOI * M.tl;
    const xaNuoc = M.o ? HO.TAM_CAU - 3 : GAN_NUOC - 4;
    const trong = (px, py) => !M.npcs.some((n) => dangDung(n) && Math.hypot(choNguoi(n).x - px, choNguoi(n).y - py) < r);
    const dat = (px, py) => chanDiDuoc(px, py) && (!cau || khoangCachNuoc(px, py) <= xaNuoc) && trong(px, py);
    return diemGanNhat(x, y, dat, 3 * r, 6 * M.tl, (px, py) => Math.hypot(px - x, (py - y) * 2));
  }

  function npcTai(x, y) {
    const u = T.M.tl;
    for (const n of T.M.npcs) if (!n.an && x > n.x - 22 * u && x < n.x + 22 * u && y > n.y - 112 * u && y < n.y + 6 * u) return n;
    return null;
  }

  // Bấm chạm tại toạ độ thế giới: móc khiBam (đặt nội thất), NPC, mặt nước (móc của trang), không thì đi tới.
  function diToi(x, y) {
    if (T.chuyen || !T.M) return;
    if (o.khiBam?.(x, y)) return;
    const n = npcTai(x, y);
    if (n && o.khiBamNpc?.(n)) return;
    if (trenNuoc(x, y) && o.khiBamNuoc?.(x, y)) return;
    diToiDiem(x, y);
  }

  // Đẩy thẳng vào mép vật (bụi hoa, giếng, góc chuồng): dò hai bên trong tầm 0,25 giây đi, bên gần có lối trống thông
  // phía trước thì bước ngang về đó; tường dài không có lối thì vẫn đứng (không trôi dọc tường).
  let benLach = 1;
  function lach(ux, uy, s) {
    const tam = (T.M.o ? HO.TOC_DO_O : TOC_DO) * 0.25, g = Math.max(1, s);
    const tim = (dau) => {
      for (let k = g; k <= tam; k += g) {
        const x = nv.x - uy * dau * k, y = nv.y + ux * dau * k;
        if (!xeVua(x, y)) return Infinity;
        if (xeVua(x + ux * g * 2, y + uy * g * 2)) return k;
      }
      return Infinity;
    };
    const a = tim(benLach), c = tim(-benLach);
    if (a === Infinity && c === Infinity) return null;
    if (c < a) benLach = -benLach;
    return buoc(-uy * benLach * s, ux * benLach * s);
  }
  let macCan = 0, henBaoCan = 0;
  function diChuyen(h) {
    const M = T.M;
    henBaoCan = Math.max(0, henBaoCan - h);
    const toc = (M.o ? HO.TOC_DO_O : TOC_DO) * (T.xe?.toc ?? 1); // 126 ô/giây = 220 px/giây của map cũ; xe nhân hệ số tốc độ
    const co = phimGiu.filter((c) => PHIM[c]);
    nhipDi = 1;
    // cần đi (can-di.js) chỉ dùng khi không giữ phím đi; manh: hệ số tốc độ theo độ lệch núm
    const can = co.length ? null : nguonCan?.();
    if (co.length || can) {
      let dx = 0, dy = 0, manh = 1;
      for (const c of new Set(co.map((k) => PHIM[k]))) {
        dx += BUOC[c][0];
        dy += BUOC[c][1];
      }
      if (can) ({ x: dx, y: dy, manh } = can);
      nhipDi = manh;
      if (T.duong.length || T.sauKhiToi) {
        T.duong = [];
        T.sauKhiToi = null;
      }
      if (dx || dy) {
        o.khiDi?.();
        const d = Math.hypot(dx, dy);
        nv.datHuong(huongTheo8(dx, dy));
        const ux = dx / d, uy = dy / d, s = toc * manh * h;
        const b = buoc(ux * s, uy * s) || lach(ux, uy, s);
        if (!b) {
          macCan += h;
          // lời nhắc chỉ cho cần điều khiển (bàn phím không "kéo chéo"); đứng sát mép nước là tới chỗ câu rồi, không phải vướng
          if (can && macCan >= 0.25 && !henBaoCan && !ganNuoc()) {
            o.khiThongBao?.('Vướng vật cản rồi! Lùi một chút, kéo chéo để lách nha.');
            henBaoCan = 2.5;
          }
        } else macCan = 0;
        if (b) nv.position.set(b[0], b[1]);
        nv.batDau(b ? 'di' : 'dung');
        return;
      }
    }
    macCan = 0;
    if (T.duong.length) {
      let conLai = toc * h;
      while (conLai > 1e-6 && T.duong.length) {
        const q = T.duong[0];
        const dx = q.x - nv.x, dy = q.y - nv.y;
        const d = Math.hypot(dx, dy);
        if (d <= conLai) {
          nv.position.set(q.x, q.y);
          conLai -= d;
          T.duong.shift();
        } else {
          nv.datHuong(huongTheo8(dx, dy));
          const b = buoc((dx / d) * conLai, (dy / d) * conLai);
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
        else o.khiDung?.();
      }
      return;
    }
    if (nv.trangThai === 'di') {
      nv.batDau('dung');
      o.khiDung?.();
    }
  }

  // ---------- cổng ----------
  function capNhatCong(h) {
    const M = T.M;
    const bao = (M.def.taiNguyen?.baoTruoc ?? 400) * M.tl;
    let dangTrong = null;
    let dongTrong = null;
    for (const cg of M.cong) {
      const v = cg.vung;
      const hop = hopTuXYWH(v.x, v.y, v.w, v.h);
      const trong = trongHop(nv.x, nv.y, hop);
      const gan = Math.hypot(Math.max(hop[0] - nv.x, 0, nv.x - hop[2]), Math.max(hop[1] - nv.y, 0, nv.y - hop[3])) <= bao;
      // tải ngầm map đích khi tới gần cổng; điện thoại thì không (giữ một map trong bộ nhớ, map đích nạp lúc màn xe buýt)
      if (TAI_NGAM && gan && cg.trangThai === 'mo' && cg.den?.[0] && o.maps[cg.den[0].map] && !M.daBao.has(cg.id)) {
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
        if (M.congDong !== cg.id) o.khiThongBao?.(cg.baoDong || cg.nhan || 'Chưa mở');
        dongTrong = cg.id;
        continue;
      }
      if (cg.trangThai !== 'mo' || !trong) continue;
      dangTrong = cg;
      if (T.dem.id !== cg.id) T.dem = { id: cg.id, t: 0 };
      T.dem.t += h;
      if (T.dem.t >= (cg.chamGiay ?? 0.35)) {
        const den = o.mapAo?.has(cg.den[0].map) ? o.giaiDich?.(cg.den[0], cg) : cg.den[0];
        if (den) {
          batDauChuyen(den);
          return;
        }
        M.nghi[cg.id] = { ra: 0 }; // chưa vào được (đã báo): đứng nghỉ tới khi bước ra khỏi cổng
        T.dem = { id: null, t: 0 };
        return;
      }
      break;
    }
    if (!dangTrong) T.dem = { id: null, t: 0 };
    M.congDong = dongTrong;
  }

  // Chuyển map có màn xe buýt (cổng, đi nhanh, nạp map lúc vào game). Lớp phủ o.phu hiện dần (o.khiChuyen('bat', den) dựng
  // nội dung), giữ ít nhất THOI_XE giây và tới khi map đích nạp xong, rồi sáng dần (o.khiChuyen('xong')). Lúc phủ kín: bỏ
  // map cũ khỏi bộ nhớ (sprite, ảnh nền, ảnh vật) rồi mới nạp map đích, nên không giữ hai map cùng lúc.
  // `den` = { map, cong } (cổng đích) | { map, vao } (chỗ đứng cho sẵn) | { map, nhanh: true } (đi nhanh: `diemDenNhanh`).
  // `tuDau`: lần nạp đầu, màn đã phủ kín ngay (không mờ dần). Trả về Promise xong khi map đích đã nạp (chưa cần sáng lại).
  const THOI_MO = 0.3; // giây mờ dần, sáng dần
  const THOI_XE = 1.5; // giây tối thiểu màn xe buýt phủ kín
  const TAI_NGAM = !window.matchMedia?.('(pointer: coarse)').matches; // máy tính tải ngầm map đích khi tới gần cổng
  function batDauChuyen(den, tuDau = false) {
    let xongTai;
    const hua = new Promise((x) => { xongTai = x; });
    T.chuyen = { pha: tuDau ? 'tai' : 'toi', t: 0, den, daTai: false, batTai: false, xongTai, tuDau };
    T.dem = { id: null, t: 0 };
    T.duong = [];
    T.sauKhiToi = null;
    phimGiu.length = 0;
    o.khiDi?.();
    nv.batDau('dung');
    o.khiChuyen?.('bat', den);
    if (o.phu) o.phu.style.opacity = tuDau ? 1 : 0;
    return hua;
  }

  // bỏ ảnh của map lưới ô khỏi bộ nhớ (ảnh nền, ảnh vật) và khỏi bộ nhớ đệm map; lần sau tới lại thì tải lại
  function boAnhMap(M) {
    if (!M.o) return;
    for (const url of M.def._urls || []) huyTex(url);
    for (const url of M.urlDat || []) huyTex(url);
    boNhoMap.delete(M.id);
  }

  async function taiMapDich(c) {
    const den = c.den;
    const cu = T.M;
    const viTriCu = cu && { x: nv.x, y: nv.y, huong: nv.huong };
    T.M = null;
    if (cu) {
      huyMap(cu);
      boAnhMap(cu);
    }
    try {
      const dich = await layMap(den.map);
      const cd = den.cong ? (dich.cong || []).find((x) => x.id === den.cong) : null;
      const vao = den.vao || (den.nhanh && dich.diemDenNhanh) || cd?.spawn || dich.spawn;
      await napMap(den.map, vao, cd?.id);
    } catch (e) {
      // không nạp được map đích: về lại map cũ (hoặc Bến Cây Gạo) để không kẹt màn xe buýt
      ghiLoi(`chuyển map ${den.map}: ${e?.message || e}`);
      await napMap(cu?.id || 'ben-ong-ba', viTriCu, null).catch((e2) => ghiLoi(`nạp lại map: ${e2?.message || e2}`));
    }
  }

  function capNhatChuyen(h) {
    const c = T.chuyen;
    const phu = o.phu;
    c.t += h;
    if (c.pha === 'toi') {
      if (phu) phu.style.opacity = Math.min(1, c.t / THOI_MO);
      if (c.t >= THOI_MO) {
        c.pha = 'tai';
        c.t = 0;
      }
    } else if (c.pha === 'tai') {
      if (!c.batTai) {
        c.batTai = true;
        taiMapDich(c).finally(() => {
          c.daTai = true;
          c.xongTai();
        });
      }
      if (c.daTai && (c.tuDau || c.t >= THOI_XE)) { // lần nạp đầu (F5, vào game): nạp xong là vào, không giữ màn xe
        c.pha = 'sang';
        c.t = 0;
      }
    } else if (c.pha === 'sang') {
      if (phu) phu.style.opacity = Math.max(0, 1 - c.t / THOI_MO);
      if (c.t >= THOI_MO) {
        if (phu) phu.style.opacity = 0;
        T.chuyen = null;
        o.khiChuyen?.('xong', c.den);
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
    if (M.o) {
      gopNuoc.clear();
      for (const f of T.veNuocThem) f(gopNuoc, dt); // gợn thêm của module khác (con-nuoc.js, npc-dong.js): vẽ ô đặc đúng lưới map, toạ độ ô
      veGonO(dt);
      return;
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
  // Nhãn nằm trên lớp riêng (will-change: transform): dịch lẻ px thiết bị làm trình duyệt nội suy chữ thành mờ, nên vị trí làm
  // tròn về px thiết bị (kích thước nhãn đo lại khi đổi chữ, zoom hoặc DPR). (sx, sy): px CSS trên màn, neo giữa-đáy.
  function datNhanMan(el, sx, sy) {
    const hs = o.heSoNhan?.() || 1;
    const dpr = window.devicePixelRatio || 1;
    let c = el._dn;
    if (!c || c.hs !== hs || c.dpr !== dpr || c.chu !== el.textContent) {
      const r = el.getBoundingClientRect();
      if (!r.width) return;
      c = el._dn = { hs, dpr, chu: el.textContent, w: r.width * dpr, h: r.height * dpr };
    }
    c.x = Math.round(sx * dpr - c.w / 2); // góc trên trái theo px thiết bị (choi.js dùng để nhãn không chồng nhau)
    c.y = Math.round(sy * dpr - c.h);
    el.style.transform = `translate(${c.x / (hs * dpr)}px, ${c.y / (hs * dpr)}px)`;
  }
  function datNhan(el, x, y) {
    const s = raManHinh(x, y);
    datNhanMan(el, s.x, s.y);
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
        datNhan(n.nhan, d.x, d.y - 4 * M.tl);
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
    if (T.chuyen) return; // đang chuyển map: đứng yên, không qua cổng
    diChuyen(h);
    capNhatCong(h);
  }

  // vòng đếm khi đứng trước cổng: vẽ mịn ở lớp mịn (nền mờ và cung vàng tiến theo thời gian đứng)
  function veVongDem() {
    if (!T.dem.id || T.chuyen) return;
    const cg = T.M.cong.find((c) => c.id === T.dem.id);
    const p = Math.min(1, T.dem.t / (cg?.chamGiay ?? 0.35));
    const u = T.M.tl;
    const cx = MIN.ox + MIN.k * nv.x;
    const cy = MIN.oy + MIN.k * (nv.y - 52 * u);
    const r = MIN.k * 26 * u;
    g2.setTransform(1, 0, 0, 1, 0, 0);
    g2.lineCap = 'round';
    g2.lineWidth = Math.max(1, 7 * u) * MIN.k;
    g2.strokeStyle = 'rgba(42, 26, 20, 0.35)';
    g2.beginPath();
    g2.arc(cx, cy, r, 0, 2 * Math.PI);
    g2.stroke();
    if (p > 0.001) {
      g2.lineWidth = Math.max(1, 4 * u) * MIN.k;
      g2.strokeStyle = '#f8c24a';
      g2.beginPath();
      g2.arc(cx, cy, r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * p);
      g2.stroke();
    }
  }

  function capNhat(dt) {
    if (T.chuyen) capNhatChuyen(Math.min(dt, 0.1)); // chạy cả khi đã bỏ map cũ mà map đích chưa nạp xong (T.M rỗng)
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
    const u = M.tl; // ô map mỗi px thế giới của map cũ (1 trên map cũ)
    const k0 = kh();
    for (const q of M.npcs) {
      const thay = !q.an && q.x > k0.trai - 150 * u && q.x < k0.phai + 150 * u && q.y > k0.tren - 150 * u && q.y < k0.duoi + 300 * u;
      q.nv.visible = thay;
      if (q.an) continue;
      if (o.capNhatNguoi?.(q, dt, thay)) continue;
      if (thay) q.nv.capNhat(dt);
    }
    if (T.camDi) T.camDi.t += dt;
    datCamera();
    if (M.o) {
      capNhatO(M, dt);
      if (M.def.mem) capNhatManh(M, dt, M.def.taiNguyen?.baoTruoc ?? 400);
    } else {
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
    }
    veNuoc(dt);
    lopPhu.clear();
    if (M.o) for (const f of T.vePhuThem) f(lopPhu, dt);
    else T.phuMin = null;
    if (T.goLoi) {
      diemChanGoLoi.clear();
      const chan = M.o ? [[0, 0], [-HO.CHAN_X, 0], [HO.CHAN_X, 0], [0, -HO.CHAN_Y], [0, HO.CHAN_Y]] : [[0, 0], [-11, 0], [11, 0], [0, -5], [0, 5]];
      diemChanGoLoi.circle(nv.x, nv.y, 3 * u).fill(0xffffff);
      for (const [dx, dy] of chan) {
        diemChanGoLoi.circle(nv.x + dx, nv.y + dy, Math.max(1, 2 * u)).fill(M.vaCham.diem(nv.x + dx, nv.y + dy) ? 0x00c800 : 0xff0000);
      }
    }
  }

  // vẽ thế giới vào rt (ticker của app vẽ stage ra canvas sau đó); map lưới ô vẽ thẳng theGioi ở stage
  function veTheGioi() {
    if (!T.M || T.M.o) return;
    app.renderer.render({ container: theGioi, target: rt, clear: true, clearColor: [0x77 / 255, 0xc9 / 255, 0x47 / 255, 1] });
  }
  // Lớp mịn, vẽ lại cả lớp mỗi khung theo thứ tự y từ sau ra trước (như thuật toán hoạ sĩ) để vật ở trước vẫn che cần, dây, phao:
  // việc "vẽ" của cần (mỗi người cầm cần), dây và phao (khiVeMin) xen kẽ với việc "xoá": vật có y lớn hơn thì xoá phần mình phủ
  // khỏi những gì đã vẽ (destination-out với hình vật, theo độ trong suốt đang hiện). Người đứng trước không che cần của người
  // đứng sau (chỉ vật).
  function capNhatLopMin() {
    doiCoMin();
    g2.setTransform(1, 0, 0, 1, 0, 0);
    g2.clearRect(0, 0, lopMinEl.width, lopMinEl.height);
    const M = T.M;
    if (!M || T.chuyen) return;
    const k = kh();
    MIN.k = T.zoom * MIN.r;
    MIN.ox = -k.trai * MIN.k;
    MIN.oy = -k.tren * MIN.k;
    MIN.netVe = 1 / (MIN.k * M.tl);
    const ds = [];
    const u = M.tl;
    const nguoi = [nv, ...M.npcs.map((q) => q.nv)];
    for (const d of nguoi) {
      if (d.destroyed || !d.tinhCanMin(lopY)) continue;
      const g = d.ngonMin;
      // quay lên: cần sau thân và tay (thân xoá cần, z nhỏ hơn y người); còn lại cần trước thân, nắm tay xoá phần cần nó nắm
      const sau = laLen(d.huong);
      ds.push({
        z: d.y + (sau ? -0.25 : 0.25) * u,
        hop: [Math.min(d.x, g.x) - 8 * u, Math.min(d.y, g.y) - 8 * u - 40 * u, Math.max(d.x, g.x) + 8 * u, Math.max(d.y, g.y) + 8 * u],
        ve: sau ? () => d.veCanMin(MIN) : () => { d.veCanMin(MIN); d.xoaMin(MIN, lopY, d.vongTay()); },
      });
    }
    o.khiVeMin?.(MIN, ds);
    if (ds.length) {
      // vật, người chỉ là việc xoá khi có thứ đã vẽ (z nhỏ hơn) chồng lên hộp của nó
      const coVe = (z, hop) => ds.some((q) => !q.xoa && q.z < z && giaoHop(q.hop, hop));
      for (const v of M.vats) {
        if (v.sp.visible === false || v.sp.destroyed) continue;
        const hop = v.anh || v.ban;
        if (coVe(v.sp.zIndex, hop)) ds.push({ z: v.sp.zIndex, hop, xoa: () => xoaVatMin(v) });
      }
      for (const d of nguoi) {
        if (d.destroyed || !d.visible) continue;
        const hop = [d.x - 34 * u, d.y - 120 * u, d.x + 34 * u, d.y + 4 * u];
        if (coVe(d.y, hop)) ds.push({ z: d.y, hop, xoa: () => d.xoaMin(MIN, lopY) });
      }
      ds.sort((a, b) => a.z - b.z || (a.xoa ? 1 : 0) - (b.xoa ? 1 : 0));
      for (const q of ds) (q.xoa || q.ve)();
    }
    if (T.phuMin) {
      g2.setTransform(1, 0, 0, 1, 0, 0);
      g2.globalCompositeOperation = 'source-atop';
      g2.fillStyle = T.phuMin;
      g2.fillRect(0, 0, lopMinEl.width, lopMinEl.height);
      g2.globalCompositeOperation = 'source-over';
    }
    veVongDem();
  }
  function xoaVatMin(v) {
    const sp = v.sp;
    const tex = sp.texture;
    const src = tex?.source?.resource;
    if (!src || !src.width) return;
    sp.updateLocalTransform();
    const m = sp.localTransform;
    const k = MIN.k;
    const f = tex.frame;
    g2.setTransform(k * m.a, k * m.b, k * m.c, k * m.d, MIN.ox + k * m.tx, MIN.oy + k * m.ty);
    g2.globalCompositeOperation = 'destination-out';
    g2.globalAlpha = sp.alpha;
    g2.imageSmoothingEnabled = false;
    g2.drawImage(src, f.x, f.y, f.width, f.height, -sp.anchor.x * f.width, -sp.anchor.y * f.height, f.width, f.height);
    g2.globalCompositeOperation = 'source-over';
    g2.globalAlpha = 1;
  }
  function ve() {
    veTheGioi();
    capNhatLopMin();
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
  // toạ độ thế giới (ô trên map lưới ô) của một điểm trên màn (px CSS của sự kiện chuột, chạm)
  function raTheGioi(cx, cy) {
    const r = app.canvas.getBoundingClientRect();
    const k = kh();
    return { x: k.trai + (cx - r.left) / T.zoom, y: k.tren + (cy - r.top) / T.zoom };
  }
  app.canvas.addEventListener('click', (e) => {
    if (!T.M || (o.coDieuKhien && !o.coDieuKhien())) return;
    const p = raTheGioi(e.clientX, e.clientY);
    if (T.M.o) diToi(Math.floor(p.x), Math.floor(p.y));
    else diToi(p.x, p.y);
  });
  app.canvas.addEventListener('contextmenu', (e) => e.preventDefault());

  // đổi cỡ cửa sổ hoặc DPR (phóng trình duyệt, kéo sang màn khác): đổi cỡ canvas và độ phân giải
  function doiCo() {
    if (T.M?.o) {
      datCamera(); // map lưới ô: datCamera đặt cỡ canvas theo lưới ô
      return;
    }
    app.renderer.resize(window.innerWidth, window.innerHeight, dpr());
    if (T.M) datCamera();
  }
  window.addEventListener('resize', doiCo);
  try {
    new ResizeObserver(([e]) => {
      const b = e.devicePixelContentBoxSize?.[0];
      coThietBi = b ? { w: b.inlineSize, h: b.blockSize } : null;
      doiCo();
    }).observe(document.documentElement, { box: 'device-pixel-content-box' });
  } catch {
    // trình duyệt không có device-pixel-content-box: dùng innerWidth x DPR
  }
  const theoDpr = () => matchMedia(`(resolution: ${dpr()}dppx)`).addEventListener('change', () => { doiCo(); theoDpr(); }, { once: true });
  theoDpr();

  // góc nhìn cố định Xa (cap luôn 0; giữ hàm cho map cũ và cài đặt cũ)
  function datGocNhin() {
    T.cap = 0;
    if (!T.goTuDo) T.goc = PT_GOC[T.cap];
    if (T.M) datCamera();
  }
  // Đích camera tạm (map lưới ô, không zoom): p = { x, y } toạ độ ô là tâm khung muốn nhìn, null là về bám người chơi;
  // trượt mượt trong `giay` giây từ chỗ đang nhìn
  function datDichCamera(p, giay = 1) {
    if (!T.M?.o) return;
    if (!p && !T.camDi) return;
    T.camDi = { tu: { x: T.camX, y: T.camY }, den: p ? { x: p.x, y: p.y } : null, t: 0, T: giay };
  }
  // px CSS GUI che mép phải, dưới của khung (bảng trang trí); chỉ map nhà dùng
  function datVungChe({ phai = 0, duoi = 0 } = {}) {
    T.che = { phai, duoi };
    if (T.M) datCamera();
  }
  // ?dev=1: góc nhìn % tự do (chỉ có tác dụng trên map cũ)
  function datGocTuDo(pt) {
    T.goc = kep(Math.round(pt), 50, 300);
    T.goTuDo = true;
    if (T.M) datCamera();
  }

  if (!o.chayTay) {
    app.ticker.add((tk) => {
      capNhat(Math.min(tk.deltaMS / 1000, 0.1));
      veTheGioi();
    });
    app.ticker.add(capNhatLopMin, undefined, -24.5);
    app.ticker.add(() => {
      veNhan();
      o.khiVeXong?.();
    }, undefined, -50);
  }

  // ---------- người chơi thật khác (choi-chung.js): thêm, bỏ lúc map đang chạy; không chặn đường ----------
  function themNguoiThat(n) {
    return T.M?.themNguoi ? T.M.themNguoi({ ...n, that: true }, false) : null;
  }
  function boNguoi(q) {
    const M = T.M;
    const i = M ? M.npcs.indexOf(q) : -1;
    if (i < 0) return;
    M.npcs.splice(i, 1);
    q.nv.destroy({ children: true });
    q.nhan.remove();
  }

  return {
    app, rig, rigMem, atlas, T, nv, lopY, theGioi, min: MIN, layMap, napMap, kh, datCamera, raManHinh, datNhan, datNhanMan, veNhan,
    capNhat, ve, veTheGioi, phim, diToi, diToiDiem, datViTri, datGocNhin, datGocTuDo, goLoi, batDauChuyen,
    laNuocCua, trenNuoc, khoangCachNuoc, ganNuoc, diemDungCau, khitNguoiThat, choTrong, npcTai, gonNuoc, veVongPixel, veCongPixel, chanDiDuoc,
    themNguoiThat, boNguoi, datTrangTri, texBong, // texBong: bóng mềm dưới chân diễn viên mềm (thú cưng dùng chung)
    datVatDat, datBongDat, datVungChe, raTheGioi, taiTex, huyTex, // nội thất nhà riêng (nha.js, nha-gui.js); taiTex, huyTex: ảnh cảnh có chờ lần huỷ trước
    tl: () => T.M?.tl ?? 1, // ô map (hoặc px thế giới) mỗi px thế giới của map cũ: 1 trên map cũ, 1 / HO.PX_O trên map lưới ô
    // móc vẽ thêm trên mặt nước map lưới ô mỗi khung (nhiều module cùng gắn): f(g, dt), g là Graphics lớp gợn (toạ độ ô, đã xoá đầu khung)
    themVeNuoc: (f) => { T.veNuocThem.add(f); },
    // móc vẽ lớp phủ trên cảnh map lưới ô mỗi khung (trên người, vật): f(g, dt), g là Graphics đã xoá đầu khung, toạ độ ô
    themVePhu: (f) => { T.vePhuThem.add(f); },
    datPhuMin: (mau) => { T.phuMin = mau || null; }, // 'rgba(...)' hoặc null
    // mở riêng cho người chơi này một loại nước camCau của map lưới ô đang chạy (gọi bống: 'gieng'); null đóng lại. Đổi map thì về bản thường.
    moNuocCam: (loai) => { if (T.M?.o) T.M.nuocO = rasO(T.M.def).nuocTheo(loai); },
    datDichCamera,
    laMapO: (id) => !!o.maps[id]?.vat, // id này là map lưới ô (v2)
    timDuong: (ax, ay, bx, by) => T.M.f.timDuong(T.M.luoi, chanDiDuoc, ax, ay, bx, by) || [],
    // đường cho xe `xe` (thongSoXe của xe.js) theo lưới hộp xe, như người chơi cưỡi xe; NPC động chạy xe (npc-dong.js) dùng
    timDuongXe: (ax, ay, bx, by, xe) => {
      if (!coHopXe(xe)) return null;
      const l = luoiXe(xe);
      return T.M.f.timDuong(l.luoi, l.kt, ax, ay, bx, by);
    },
    datXe, xeVua, choXe, // cưỡi xe (xe.js): tốc độ, hộp va chạm; xeVua(x, y, xe) xe đứng vừa chỗ không; choXe(x, y, xe) chỗ vừa gần nhất
    dungYen: () => !T.duong.length && !diTay(),
    dangDiPhim: () => diTay(), // phím đi hoặc cần đi
    datCan: (f) => { nguonCan = f; }, // nguồn cần đi màn chạm (can-di.js), đọc mỗi bước như phím
    nhipDi: () => nhipDi,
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
