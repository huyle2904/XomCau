// Tải dữ liệu bản mới: ưu tiên file thật trong ban-moi/du-lieu (và asset/map/vat.json), thiếu thì dùng dữ liệu tạm
// trong ban-moi/src/tam (sinh bằng src/tam/tao-du-lieu-tam.py). Đường dẫn ảnh trong JSON tương đối với ban-moi/.
// `?tam=1` ép dùng toàn bộ dữ liệu tạm; `?tam=map,nhanVat,ca` ép từng phần (để thử khi file thật đang dở).
import { Rectangle, Texture } from '../../src/vendor/pixi-8.21.0.min.js';

export const GOC = new URL('../', import.meta.url).href; // .../ban-moi/

const thamSoTam = new URLSearchParams(location.search).get('tam');
const epTam = (phan) => thamSoTam != null && (thamSoTam === '' || thamSoTam === '1' || thamSoTam.split(',').includes(phan));

async function docJson(duong) {
  const r = await fetch(GOC + duong, { cache: 'no-cache' });
  if (!r.ok) return null;
  return r.json();
}

// Đọc file thật, không có (hoặc bị ép tạm) thì file tạm. Trả về { du: dữ liệu, tam: true nếu là dữ liệu tạm }.
export async function docUuTien(that, tam, phan) {
  const a = epTam(phan) ? null : await docJson(that).catch(() => null);
  if (a) return { du: a, tam: false };
  const b = await docJson(tam);
  if (!b) throw new Error(`Thiếu dữ liệu: ${that} và ${tam}`);
  return { du: b, tam: true };
}

export async function taiDuLieu() {
  const [map, nhanVat, ca] = await Promise.all([
    docUuTien('du-lieu/ben-ong-ba.json', 'src/tam/du-lieu/ben-ong-ba.json', 'map'),
    docUuTien('du-lieu/nhan-vat.json', 'src/tam/du-lieu/nhan-vat.json', 'nhanVat'),
    docUuTien('du-lieu/ca.json', 'src/tam/du-lieu/ca.json', 'ca'),
  ]);
  // thư viện vật đi cùng map: map thật dùng asset/map/vat.json, map tạm dùng bản tạm
  const vat = map.tam ? await docJson('src/tam/asset/map/vat.json') : await docUuTien('asset/map/vat.json', 'src/tam/asset/map/vat.json', 'map').then((v) => v.du);
  return { map: map.du, nhanVat: nhanVat.du, ca: ca.du, vat: vat || {}, tam: { map: map.tam, nhanVat: nhanVat.tam, ca: ca.tam } };
}

// ---- ảnh ----
const nhoAnh = new Map();
export function taiAnh(duong) {
  if (!nhoAnh.has(duong)) {
    nhoAnh.set(duong, new Promise((ok, loi) => {
      const a = new Image();
      a.onload = () => ok(a);
      a.onerror = () => loi(new Error(`Không tải được ảnh ${duong}`));
      a.src = GOC + duong;
    }));
  }
  return nhoAnh.get(duong);
}

// Texture lấy mẫu nearest từ ảnh hoặc canvas.
export function texTu(nguon) {
  const t = Texture.from(nguon);
  t.source.scaleMode = 'nearest';
  return t;
}

const nhoTex = new Map();
export async function texFile(duong) {
  if (!nhoTex.has(duong)) nhoTex.set(duong, taiAnh(duong).then(texTu));
  return nhoTex.get(duong);
}

export const texCat = (goc, [x, y, w, h]) => new Texture({ source: goc.source, frame: new Rectangle(x, y, w, h) });
