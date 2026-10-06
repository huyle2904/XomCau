// So luật chọn loài của máy chủ (rieng.kt_chon_loai, plpgsql) với game/luat-cau.js chonLoai trên cùng danh sách loài.
// Chạy: python choi-chung/cong-cu/thu_kinh_te.py (script Python gọi file này để lấy ngữ cảnh và phân bố phía JS).
// node thu_kinh_te.mjs ngu-canh -> in các ngữ cảnh { ten, ds, moi, can, dep }; node thu_kinh_te.mjs js <N> < ngữ cảnh -> phân bố JS.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const GOC = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const nap = (p) => import(pathToFileURL(path.join(GOC, p)).href);
const doc = (p) => JSON.parse(fs.readFileSync(path.join(GOC, p), 'utf8'));
const { chiSoCan, chonLoai, loaiTaiCho } = await nap('game/luat-cau.js');
const { locLoaiTroi } = await nap('game/troi-doi.js');

const [lenh, n = '20000'] = process.argv.slice(2);
if (lenh === 'ngu-canh') {
  const SV = doc('sinh-vat/du-lieu.json');
  const VP = doc('vat-pham/du-lieu.json');
  const D = doc('choi-chung/du-lieu.json');
  const LOAI = Object.entries(SV).map(([id, s]) => ({ id, ...s }));
  const gon = (l) => Object.fromEntries(Object.entries({ id: l.id, hiem: l.hiem, nuoc: l.nuoc, hiemHon: l.hiemHon, heSo: l.heSo }).filter(([, v]) => v != null && v !== false));
  const ra = [];
  const moi = (id) => VP.moi.find((m) => m.id === id) || null;
  const canTre = chiSoCan(VP.can[0]);
  const canNC = VP.can.find((c) => c.hieuUng?.racHiem) ? chiSoCan(VP.can.find((c) => c.hieuUng?.racHiem)) : canTre;
  const mapNuoc = { 'ben-ong-ba': ['song', 'muong', 'ruong', 'gieng'], 'pho-cau-son': ['ho', 'quanh-dao', 'song-sau'], 'doi-thong-thac-bac': ['vuc-thac', 'suoi', 'ho-thong'] };
  for (const [map, ds] of Object.entries(mapNuoc)) {
    for (const nuoc of ds) {
      const taiCho = loaiTaiCho(locLoaiTroi(LOAI.filter((l) => l.map === map && !l.goi && !l.le)), nuoc).map(gon);
      for (const [m, can, dep] of [[null, canTre, false], ['giun', canTre, false], ['tep', canTre, true], ['banh-mi', canNC, true]]) {
        ra.push({ ten: `${map}/${nuoc}/${m}/${dep ? 'dep' : 'thuong'}`, ds: taiCho, moi: moi(m), can: { hiemTroLen: can.hiemTroLen, racHiem: can.racHiem }, dep });
      }
    }
  }
  // trời đổi: kiểu đầu tiên có Thần Thoại theo mồi, heSo theo bậc
  const kieu = Object.entries(D.troiDoi.kieu).find(([, k]) => k.thanThoai === 'moiCho') || Object.entries(D.troiDoi.kieu)[0];
  const troi = loaiTaiCho(locLoaiTroi(LOAI.filter((l) => l.map === 'ben-ong-ba' && !l.goi && !l.le), { kieu: kieu[0], K: kieu[1] }), 'song').map(gon);
  ra.push({ ten: `troi-doi/${kieu[0]}/song/tep`, ds: troi, moi: moi('tep'), can: { hiemTroLen: canTre.hiemTroLen, racHiem: 1 }, dep: true });
  process.stdout.write(JSON.stringify(ra));
} else if (lenh === 'js') {
  const ngu = JSON.parse(fs.readFileSync(0, 'utf8'));
  const ra = {};
  for (const c of ngu) {
    const dem = {};
    for (let i = 0; i < Number(n); i++) {
      const id = chonLoai(c.ds, { moi: c.moi, can: c.can, dep: c.dep });
      dem[id] = (dem[id] || 0) + 1;
    }
    ra[c.ten] = dem;
  }
  process.stdout.write(JSON.stringify(ra));
}
