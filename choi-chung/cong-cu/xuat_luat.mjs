// In ra JSON hằng số luật câu (game/luat-cau.js, game/bac-hiem.js) và lịch Trời đổi (game/troi-doi.js luotTroiDoi) cho
// dong_bo_kinh_te.py; máy chủ dùng đúng số và lịch của game, không chép tay. Chạy: node xuat_luat.mjs <ngày lùi> <ngày tới>
import fs from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';

const GOC = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const nap = (p) => import(pathToFileURL(path.join(GOC, p)).href);
const { BAC_CA, HIEM_HON, KEO, MU_CM, QUANG, RAC_HIEM, TAY_KHONG } = await nap('game/luat-cau.js');
const { DIEM_HIEM, KN_HIEM, TRONG_SO } = await nap('game/bac-hiem.js');
const { luotTroiDoi } = await nap('game/troi-doi.js');
const D = JSON.parse(fs.readFileSync(path.join(GOC, 'choi-chung/du-lieu.json'), 'utf8'));
const { DUONG } = await nap('game/du-lieu.js'); // map đang mở: DUONG.maps (nguồn duy nhất), máy chủ dùng làm kinhTe.mapMo

// như su-kien.js trangThai (không có ?suKien)
const trangThaiSk = (sk, t) => {
  const chuKy = sk.chuKyPhut * 60000, keo = sk.keoDaiGiay * 1000, lech = sk.lechPhut * 60000;
  const bd = Math.floor((t - lech) / chuKy) * chuKy + lech;
  return t < bd + keo ? { batDau: bd, ketThuc: bd + keo } : { batDau: bd + chuKy, ketThuc: bd + chuKy + keo };
};
const [lui = 1, toi = 730] = process.argv.slice(2).map(Number);
const O = D.troiDoi.oPhut * 60000;
const k0 = Math.floor((Date.now() - lui * 86400000) / O), k1 = Math.floor((Date.now() + toi * 86400000) / O);
const troiDoi = [];
for (const map of D.troiDoi.map) {
  for (let k = k0; k <= k1; k++) {
    const td = luotTroiDoi(D, map, k, trangThaiSk);
    if (td) troiDoi.push([map, td.baoTruoc, td.batDau, td.ketThuc, td.kieu]);
  }
}
process.stdout.write(JSON.stringify({
  hang: { BAC_CA, HIEM_HON, KEO_CAP_THEM: KEO.capThem, MU_CM, QUANG_HIEM_HON: QUANG.hiemHon, RAC_HIEM, TAY_KHONG_RAC: TAY_KHONG.rac, DIEM_HIEM, KN_HIEM, TRONG_SO },
  troiDoi, tu: k0 * O, den: (k1 + 1) * O, mapMo: Object.keys(DUONG.maps),
}));
