// Diễn viên thú cưng mềm: dùng chung cho người chơi, người giả và người thật.
// Chủ cung cấp nv có x/y/huong/trangThai/visible; mọi toạ độ theo cảnh, ảnh theo ô map.
import { Assets, Container, Sprite, Text } from './vendor/pixi-8.21.0.min.js';
import { PX_O } from './hinh-hoc-o.js';

const DANG_CAU = new Set(['nap', 'quang', 'cho', 'can', 'keo']);
const huongAnh = (h) => h.includes('len') ? 'len' : h.includes('xuong') ? 'xuong' : 'trai';
const diHuong = (x, y) => Math.abs(x) > Math.abs(y) ? (x < 0 ? 'trai' : 'phai') : (y < 0 ? 'len' : 'xuong');

export async function taoThuCungCanh({ canh, VP, hienTen = () => true }) {
  const dsPet = new Map(VP.banDongHanh.map((p) => [p.id, p]));
  const paths = [];
  const url = (file) => new URL(`../vat-pham/${file}`, import.meta.url).href;
  for (const p of dsPet.values()) {
    if (!p.anh) throw new Error(`Chưa dựng ảnh thú cưng ${p.id}: chạy dung_thu_cung.py`);
    for (const pose of Object.values(p.anh)) for (const frame of Object.values(pose)) paths.push(url(frame.file));
  }
  const tex = await Assets.load(paths);
  for (const texture of Object.values(tex)) {
    texture.source.scaleMode = 'linear';
    texture.source.autoGenerateMipmaps = true;
  }
  const actors = new Map();
  const unit = () => PX_O * canh.tl();
  function bo(key) {
    const q = actors.get(key);
    if (!q) return;
    q.root.destroy({ children: true });
    actors.delete(key);
  }
  function dat(key, pet, nv) {
    if (!pet || !dsPet.has(pet.id) || !nv || nv.destroyed) { bo(key); return; }
    let q = actors.get(key);
    if (q && q.id !== pet.id) { bo(key); q = null; }
    if (!q) {
      const root = new Container();
      const sprite = new Sprite();
      const label = new Text({ text: '', style: { fontFamily: 'Be Vietnam Pro', fontSize: 9, fill: '#F6F2E8', stroke: { color: '#3F2E2B', width: 2 }, fontWeight: '800' } });
      label.anchor.set(0.5, 1);
      root.addChild(sprite, label);
      canh.lopY.addChild(root);
      q = { id: pet.id, nv, root, sprite, label, x: nv.x, y: nv.y, px: nv.x, py: nv.y,
        time: 0, idle: 0, nav: 0, path: [], at: 0, happy: 0, work: null, frame: '', trail: [], h: nv.huong || 'xuong', map: null };
      actors.set(key, q);
    }
    q.nv = nv;
    q.label.text = String(pet.ten || '').slice(0, 16);
  }
  function lamViec(key) {
    const q = actors.get(key);
    if (!q) return;
    const u = unit();
    let water = null;
    if (dsPet.get(q.id).net.rac) {
      for (let radius = 4; radius <= 80 && !water; radius += 4) {
        for (let angle = 0; angle < 16; angle++) {
          const x = q.x + Math.cos(angle * Math.PI / 8) * radius * u;
          const y = q.y + Math.sin(angle * Math.PI / 8) * radius * u;
          if (!canh.trenNuoc(x, y)) continue;
          let reachable = true;
          for (let step = 1; step <= radius; step++) {
            const ax = q.x + (x - q.x) * step / radius, ay = q.y + (y - q.y) * step / radius;
            if (!canh.chanDiDuoc(ax, ay) && !canh.trenNuoc(ax, ay)) { reachable = false; break; }
          }
          if (reachable) { water = { x, y }; break; }
        }
      }
      if (!water) return;
    }
    q.work = { left: 2.4, water };
    q.path.length = 0; q.at = 0;
  }
  // Cả hộp chân của người đi được thì thú nhỏ cũng đi được; kiểm từng bước, không cắt qua bờ hay tường.
  function segment(ax, ay, bx, by) {
    const count = Math.ceil(Math.hypot(bx - ax, by - ay) / (2 * unit()));
    for (let i = 1; i <= count; i++) if (!canh.chanDiDuoc(ax + (bx - ax) * i / count, ay + (by - ay) * i / count)) return false;
    return true;
  }
  function diemCanh(nv, u) {
    for (const [dx, dy] of [[26, 8], [-26, 8], [0, 26], [26, -8], [-26, -8], [0, 0]]) {
      const x = nv.x + dx * u, y = nv.y + dy * u;
      if (canh.chanDiDuoc(x, y)) return { x, y };
    }
    return null;
  }
  function datKhung(q, pose, h, u) {
    const goc = huongAnh(h);
    const frame = dsPet.get(q.id).anh[pose][goc];
    const lat = h.includes('phai');
    const key = `${pose}-${goc}-${lat}-${u}`;
    if (q.frame === key) return;
    q.frame = key;
    q.sprite.texture = tex[url(frame.file)];
    q.sprite.anchor.set(frame.neo[0] / q.sprite.texture.width, frame.neo[1] / q.sprite.texture.height);
    q.sprite.scale.set(frame.oMoiPx * u * (lat ? -1 : 1), frame.oMoiPx * u);
    q.label.scale.set(u);
    q.label.y = -q.sprite.texture.height * frame.oMoiPx * u - 3 * u;
  }
  function capNhat(dt) {
    const M = canh.T.M;
    if (!M || !(dt > 0)) return;
    dt = Math.min(dt, 0.1);
    const u = unit();
    for (const [key, q] of actors) {
      const n = q.nv;
      if (n.destroyed) { bo(key); continue; }
      q.root.visible = n.visible !== false && !canh.T.chuyen;
      q.label.visible = hienTen();
      if (!q.root.visible) continue;
      if (q.map !== M || Math.hypot(n.x - q.px, n.y - q.py) > 180 * u) {
        q.map = M;
        const point = diemCanh(n, u);
        if (!point) { q.root.visible = false; continue; }
        q.x = point.x; q.y = point.y;
        q.trail.length = 0; q.path.length = 0; q.at = 0; q.nav = 0;
        q.work = null;
        q.px = n.x; q.py = n.y;
      }
      const moving = Math.hypot(n.x - q.px, n.y - q.py) > 0.1 * u;
      q.px = n.x; q.py = n.y;
      q.idle = moving ? 0 : q.idle + dt;
      q.time += dt;
      q.happy = Math.max(0, q.happy - dt);
      if (n.trangThai === 'gioCa' && q.previous !== 'gioCa') q.happy = 1.4;
      q.previous = n.trangThai;
      const last = q.trail[q.trail.length - 1];
      if (!last || Math.hypot(n.x - last.x, n.y - last.y) > 3 * u) {
        q.trail.push({ x: n.x, y: n.y });
        if (q.trail.length > 64) q.trail.shift();
      }
      let target;
      if (!moving && q.idle > 0.3) target = diemCanh(n, u);
      else {
        let length = 0;
        for (let i = q.trail.length - 1; i > 0; i--) {
          length += Math.hypot(q.trail[i].x - q.trail[i - 1].x, q.trail[i].y - q.trail[i - 1].y);
          if (length >= 28 * u) { target = q.trail[i - 1]; break; }
        }
      }
      q.nav -= dt;
      if (target && q.nav <= 0 && !q.happy && !q.work) {
        q.nav = 0.45;
        q.path = M.f.timDuong(M.luoi, M.vaCham.chanDiDuoc, q.x, q.y, target.x, target.y) || [];
        q.at = 0;
      }
      let walked = false;
      const point = q.path[q.at];
      if (point && !q.happy && !q.work) {
        const dx = point.x - q.x, dy = point.y - q.y;
        const distance = Math.hypot(dx, dy);
        const step = Math.min(distance, dt * 145 * u);
        if (distance < u) q.at++;
        else {
          const x = q.x + dx / distance * step, y = q.y + dy / distance * step;
          if (segment(q.x, q.y, x, y)) { q.x = x; q.y = y; q.h = diHuong(dx, dy); walked = true; }
          else { q.path.length = 0; q.at = 0; q.nav = 0; }
        }
      }
      const fishing = DANG_CAU.has(n.trangThai);
      let pose = q.happy > 0 ? 'vui' : walked ? `di-${Math.floor(q.time * 6) % 2}` : fishing ? 'ngoi' : q.idle > 12 ? 'nam' : q.idle > 5 && Math.floor(q.time) % 18 < 2 ? 'xin' : 'ngoi';
      if (!walked) q.h = n.huong || q.h;
      let x = q.x, y = q.y, alpha = 1;
      let lift = q.happy > 0 ? -Math.abs(Math.sin(q.happy * Math.PI * 2)) * 6 * u : 0;
      if (q.work) {
        q.work.left -= dt;
        const t = Math.max(0, Math.min(1, 1 - q.work.left / 2.4));
        if (q.work.water) {
          const travel = Math.min(1, t * 4, (1 - t) * 4);
          x += (q.work.water.x - q.x) * travel;
          y += (q.work.water.y - q.y) * travel;
          q.h = diHuong(q.work.water.x - q.x, q.work.water.y - q.y);
          pose = 'nam';
          alpha = t > 0.35 && t < 0.65 ? 0.12 : 1;
          lift = travel * 4 * u;
        } else {
          pose = dsPet.get(q.id).net.moi ? `di-${Math.floor(q.time * 10) % 2}` : Math.floor(q.time * 5) % 2 ? 'nam' : 'xin';
          lift = Math.sin(q.time * 20) * u;
        }
        if (q.work.left <= 0) q.work = null;
      }
      datKhung(q, pose, q.h, u);
      q.sprite.y = lift;
      q.sprite.alpha = alpha;
      q.label.visible = hienTen() && alpha > 0.5;
      q.root.position.set(x, y);
      q.root.zIndex = y;
    }
  }
  const vui = (key) => { const q = actors.get(key); if (q) q.happy = 1.4; };
  const huy = () => { for (const key of actors.keys()) bo(key); };
  return { dat, bo, capNhat, vui, lamViec, huy };
}
