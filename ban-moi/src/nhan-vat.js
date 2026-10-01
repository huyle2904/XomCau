// Nhân vật khung hình (README mục 4, du-lieu/nhan-vat.json): thân vẽ từng khung theo hướng x tư thế; đầu và nón là lớp
// riêng đặt tại điểm `dau` của khung (bỏ lớp đầu khi `dauLienThan`); đổi đồ bằng thay màu khoá (texture đổi màu làm sẵn,
// nhớ theo bộ đồ; không có `doiMau` thì không đổi màu). Hướng, tư thế thiếu thì lấy của hướng `xuong`, rồi tư thế `dung`.
// Không xoay, không co giãn: hướng phải là lật hướng trái (scale.x = -1); lấy khung `xuong` thay thì không lật.
import { Container, Sprite } from '../../src/vendor/pixi-8.21.0.min.js';
import { taiAnh, texCat, texFile, texTu } from './du-lieu.js';
import { TOC_DO } from './luat.js';

export const TU_THE = ['dung', 'di', 'quang', 'cho', 'can', 'keo', 'gioCa'];

const hex = (h) => {
  const s = h.replace('#', '');
  return (parseInt(s.slice(0, 2), 16) << 16) | (parseInt(s.slice(2, 4), 16) << 8) | parseInt(s.slice(4, 6), 16);
};

// def: nhân vật chính, hoặc bộ khung riêng của một NPC ({ file, o, neo, dauLienThan, huong }).
// cha: bộ của nhân vật chính (NPC có bộ riêng mượn thư viện đầu, nón của nó).
export async function taoBoNhanVat(def, cha = null) {
  const anhThan = await taiAnh(def.than?.file || def.file);
  const [ow, oh] = def.o;
  // thư viện đầu, nón: object { id: {...} }; ở bộ khung riêng của NPC, `non`, `dau` là id (chuỗi) chọn từ thư viện chung
  const thuVien = (x) => (x && typeof x === 'object' ? Object.entries(x) : []);
  const dau = cha ? { ...cha.dau } : {};
  for (const [id, d] of thuVien(def.dau)) dau[id] = { d, tex: await texFile(d.file) };
  const non = cha ? { ...cha.non } : {};
  for (const [id, d] of thuVien(def.non)) non[id] = { d, tex: await texFile(d.file) };
  const coDau = !def.dauLienThan && Object.keys(dau).length > 0;

  // doiMau.vung: vùng -> màu khoá; doiMau.mon: món -> { o: ô đồ (da, ao, quan, dep), <vùng>: màu mới, ... }.
  // Một món tô mọi vùng nó khai báo (áo dài tay tô cả tayTren, tayDuoi). Món không có `o` thì ô đồ là vùng đầu tiên nó tô.
  const vung = def.doiMau?.vung || {};
  const mon = def.doiMau?.mon || {};
  const oCua = (m) => mon[m]?.o || Object.keys(mon[m] || {}).find((k) => vung[k]) || null;
  const cacO = [...new Set(Object.keys(mon).map(oCua).filter(Boolean))].sort((a, b) => (a === 'da' ? -1 : b === 'da' ? 1 : 0));
  const monMacDinh = {};
  for (const o of cacO) monMacDinh[o] = Object.keys(mon).find((m) => oCua(m) === o);
  const monTheoO = (o) => Object.keys(mon).filter((m) => oCua(m) === o);

  // mau: { <ô đồ>: id món } (người chơi, npc), hoặc { <vùng>: [màu...] } tô thẳng một vùng (npc)
  function bangDoi(mau) {
    const chon = { ...monMacDinh };
    for (const [k, v] of Object.entries(mau)) if (typeof v === 'string' && mon[v]) chon[oCua(v) || k] = v;
    const doi = new Map();
    const to = (v, moi) => (vung[v] || []).forEach((k, i) => {
      if (moi?.[i]) doi.set(hex(k), hex(moi[i]));
    });
    // ô da trước, các ô đồ sau đè lên (tay áo dài phủ màu da)
    for (const o of [...cacO, ...Object.keys(chon).filter((o) => !cacO.includes(o))]) {
      const m = mon[chon[o]];
      if (m) for (const v of Object.keys(vung)) if (Array.isArray(m[v])) to(v, m[v]);
    }
    for (const [k, v] of Object.entries(mau)) if (Array.isArray(v)) to(k, v);
    for (const [k, v] of doi) if (k === v) doi.delete(k);
    return doi;
  }

  // hộp có màu của từng khung (toạ độ trong khung), để biết đỉnh đầu và thân thật
  const nhoHop = new Map();
  let anhDoc = null;
  function hopKhung(c, r) {
    const k = `${c},${r}`;
    if (nhoHop.has(k)) return nhoHop.get(k);
    if (!anhDoc) {
      const cv = document.createElement('canvas');
      cv.width = anhThan.width;
      cv.height = anhThan.height;
      const g = cv.getContext('2d', { willReadFrequently: true });
      g.drawImage(anhThan, 0, 0);
      anhDoc = g.getImageData(0, 0, cv.width, cv.height);
    }
    let x0 = ow, y0 = oh, x1 = -1, y1 = -1;
    for (let y = 0; y < oh; y++) {
      for (let x = 0; x < ow; x++) {
        if (!anhDoc.data[((r * oh + y) * anhDoc.width + c * ow + x) * 4 + 3]) continue;
        if (x < x0) x0 = x;
        if (x > x1) x1 = x;
        if (y < y0) y0 = y;
        if (y > y1) y1 = y;
      }
    }
    const hop = x1 < 0 ? [0, 0, ow, oh] : [x0, y0, x1 + 1, y1 + 1];
    nhoHop.set(k, hop);
    return hop;
  }

  // texture thân (đã đổi màu nếu có doiMau), nhớ theo bảng thay màu
  const nho = new Map();
  function texThan(mau = {}) {
    const doi = bangDoi(mau);
    const bo = [...doi].map(([k, v]) => `${k}>${v}`).sort().join('|');
    if (nho.has(bo)) return nho.get(bo);
    let nguon = anhThan;
    if (doi.size) {
      const c = document.createElement('canvas');
      c.width = anhThan.width;
      c.height = anhThan.height;
      const g = c.getContext('2d', { willReadFrequently: true });
      g.drawImage(anhThan, 0, 0);
      const anh = g.getImageData(0, 0, c.width, c.height);
      const p = anh.data;
      for (let i = 0; i < p.length; i += 4) {
        if (!p[i + 3]) continue;
        const m = doi.get((p[i] << 16) | (p[i + 1] << 8) | p[i + 2]);
        if (m === undefined) continue;
        p[i] = m >> 16;
        p[i + 1] = (m >> 8) & 255;
        p[i + 2] = m & 255;
      }
      g.putImageData(anh, 0, 0);
      nguon = c;
    }
    const goc = texTu(nguon);
    const khung = new Map();
    const lay = (cc, r) => {
      const k = `${cc},${r}`;
      if (!khung.has(k)) khung.set(k, texCat(goc, [cc * ow, r * oh, ow, oh]));
      return khung.get(k);
    };
    nho.set(bo, lay);
    return lay;
  }

  const nhoLop = new Map();
  const texLop = (bang, id, huong) => {
    const x = bang[id];
    if (!x) return null;
    const k = `${id}|${huong}`;
    if (!nhoLop.has(k)) {
      const o = x.d.o;
      const [c, r] = x.d.huong[huong] || x.d.huong.xuong || [0, 0];
      nhoLop.set(k, texCat(x.tex, [c * o[0], r * o[1], o[0], o[1]]));
    }
    return nhoLop.get(k);
  };

  // Bảng khung cho (hướng, tư thế): đúng hướng; thiếu tư thế thì tư thế đó của hướng xuong; rồi dung.
  // Trả về { bang, lat, huong } (lat: có lật ngang không; huong: hướng của khung thật dùng, cho lớp đầu, nón).
  function chonBang(huong, tuThe, viec) {
    const H = def.huong || {};
    const hv = huong === 'phai' ? 'trai' : huong;
    const lat = huong === 'phai';
    const cua = H[hv];
    if (cua?.[tuThe]) return { bang: cua[tuThe], lat, huong: hv };
    if (tuThe === 'dung' && viec && cua?.[viec]) return { bang: cua[viec], lat, huong: hv };
    if (H.xuong?.[tuThe]) return { bang: H.xuong[tuThe], lat: false, huong: 'xuong' };
    if (tuThe === 'dung' && viec && H.xuong?.[viec]) return { bang: H.xuong[viec], lat: false, huong: 'xuong' };
    if (cua?.dung) return { bang: cua.dung, lat, huong: hv };
    const xuong = H.xuong || Object.values(H)[0];
    return { bang: xuong.dung || Object.values(xuong)[0], lat: false, huong: 'xuong' };
  }

  return { def, ow, oh, dau, non, coDau, mon, vung, cacO, monMacDinh, monTheoO, coDoiMau: cacO.length > 0, texThan, texLop, hopKhung, chonBang };
}

export class NhanVat {
  constructor(bo, { dau = 'nam', non = null, mau = {}, viec = null } = {}) {
    this.bo = bo;
    this.c = new Container();
    this.than = new Sprite();
    this.dau = new Sprite();
    this.non = new Sprite();
    this.ca = new Sprite();
    this.ca.visible = false;
    this.c.addChild(this.than, this.dau, this.non, this.ca);
    this.x = 0;
    this.y = 0;
    this.huong = 'xuong';
    this.tuThe = 'dung';
    this.viec = viec;
    this.t = 0;
    this.quangDuong = 0;
    this.datDo({ dau, non, mau });
  }

  datDo({ dau, non, mau }) {
    this.kieuDau = this.bo.coDau ? (this.bo.dau[dau] ? dau : Object.keys(this.bo.dau)[0]) : null;
    this.kieuNon = non && this.bo.non[non] ? non : null;
    this.mau = { ...mau };
    this.layKhung = this.bo.texThan(this.mau);
    this.ve();
  }

  datHuong(h) { this.huong = h; }
  batDau(tt) {
    if (this.tuThe === tt && tt !== 'quang') return;
    this.tuThe = tt;
    this.t = 0;
  }

  chon() { return this.bo.chonBang(this.huong, this.tuThe, this.viec); }
  chiSo(b = this.chon().bang) {
    const n = b.khung.length;
    const fps = b.fps || 1;
    // đi: khung bước theo quãng đường (đi chậm thì bước chậm)
    if (this.tuThe === 'di') return Math.floor(this.quangDuong / (TOC_DO / fps)) % n;
    if (this.tuThe === 'quang' || this.tuThe === 'can') return Math.min(n - 1, Math.floor(this.t * fps));
    return Math.floor(this.t * fps) % n;
  }
  // xong hoạt ảnh quăng (đã tới khung cuối; bảng thiếu khung quăng thì sau 0,3 giây)
  xongQuang() {
    const { bang } = this.chon();
    if (!bang.khung.some((k) => k.ngonCan) && this.tuThe === 'quang') return this.t >= 0.3;
    return this.t * (bang.fps || 1) >= bang.khung.length - 1;
  }
  khung() {
    const { bang } = this.chon();
    return bang.khung[this.chiSo(bang)];
  }
  get lat() { return this.chon().lat; }

  capNhat(dt, diDuoc = 0) {
    this.t += dt;
    if (diDuoc) this.quangDuong += diDuoc;
    this.ve();
  }

  ve() {
    const ch = this.chon();
    const k = ch.bang.khung[this.chiSo(ch.bang)];
    const [nx, ny] = this.bo.def.neo;
    this.than.texture = this.layKhung(k.c, k.r);
    this.than.position.set(-nx, -ny);
    const hl = ch.huong;
    const dx = (k.dau?.[0] ?? nx) - nx;
    const dy = (k.dau?.[1] ?? 0) - ny;
    const d = this.kieuDau && this.bo.dau[this.kieuDau];
    const td = d && this.bo.texLop(this.bo.dau, this.kieuDau, hl);
    if (td) {
      this.dau.texture = td;
      this.dau.position.set(dx - d.d.neo[0], dy - d.d.neo[1]);
    }
    this.dau.visible = !!td;
    const n = this.kieuNon && this.bo.non[this.kieuNon];
    if (n && k.dau) {
      this.non.texture = this.bo.texLop(this.bo.non, this.kieuNon, hl);
      this.non.position.set(dx - n.d.neo[0], dy - n.d.neo[1]);
    }
    this.non.visible = !!(n && k.dau);
    if (this.ca.visible && this.caNeo) {
      if (k.tayCa) this.ca.position.set(k.tayCa[0] - nx - this.caNeo[0], k.tayCa[1] - ny - this.caNeo[1]);
      else {
        // không có tayCa: giơ cá ngay trên đỉnh đầu
        const top = this.dinhKhung(k);
        this.ca.position.set(-Math.round(this.ca.texture.width / 2), top - ny - this.ca.texture.height - 1);
      }
    }
    this.c.scale.x = ch.lat ? -1 : 1;
    this.c.position.set(Math.round(this.x), Math.round(this.y));
    this.c.zIndex = Math.round(this.y);
  }

  // đỉnh hình (trong khung): đầu riêng thì đỉnh lớp đầu, đầu liền thân thì hàng có màu cao nhất của khung
  dinhKhung(k = this.khung()) {
    const d = this.kieuDau && this.bo.dau[this.kieuDau];
    const tren = this.bo.hopKhung(k.c, k.r)[1];
    if (!d || !k.dau) return tren;
    return Math.min(tren, k.dau[1] - d.d.neo[1]);
  }

  // điểm trong khung -> toạ độ thế giới (ô nguyên), tính cả lật
  diemThe([px, py]) {
    const [nx, ny] = this.bo.def.neo;
    const lat = this.lat ? -1 : 1;
    return { x: Math.round(this.x) + lat * (px - nx), y: Math.round(this.y) + py - ny };
  }
  ngonCan() {
    const k = this.khung();
    return k.ngonCan ? this.diemThe(k.ngonCan) : null;
  }
  // đỉnh đầu (thế giới)
  dinhDau() {
    return { x: Math.round(this.x), y: Math.round(this.y) + this.dinhKhung() - this.bo.def.neo[1] };
  }
  tayCa() {
    const k = this.khung();
    if (k.tayCa) return this.diemThe(k.tayCa);
    const d = this.dinhDau();
    return { x: d.x, y: d.y - 1 - (this.caNeo ? this.ca.texture.height - this.caNeo[1] : 0) };
  }
  // cầm cá (tex, neo) ở tayCa, null = bỏ
  camCa(tex, neo) {
    this.ca.visible = !!tex;
    if (tex) {
      this.ca.texture = tex;
      this.caNeo = neo;
    }
    this.ve();
  }
  // hộp hình thân (thế giới, theo ô có màu của khung): xét mờ vật phía trước, chỗ cầm cần tạm
  hop() {
    const k = this.khung();
    const [x0, y0, x1, y1] = this.bo.hopKhung(k.c, k.r);
    const [nx, ny] = this.bo.def.neo;
    const X = Math.round(this.x), Y = Math.round(this.y);
    const tren = Y + this.dinhKhung(k) - ny;
    return this.lat ? [X - (x1 - nx), tren, X - (x0 - nx), Y + y1 - ny] : [X + x0 - nx, tren, X + x1 - nx, Y + y1 - ny];
  }
}
