// Diễn viên xe pixel B (khoá `xe` của vat-pham/du-lieu.json, atlas do vat-pham/cong-cu/dung_xe.py dựng): 2 px sprite mỗi ô map,
// lọc nearest (loc-pixel.js), 5 hướng vẽ, hướng có 'phai' lật ngang hướng 'trai'. Mỗi hướng: khung xe `sau` (vẽ sau người lái),
// lớp `truoc` (phần xe đè lên người lái: tay lái, đầu xe; xe đi lên thì đuôi xe) và mảnh bánh quay theo pha (mỗi bánh một mảnh
// cho lớp sau, một cho lớp trước) đè lên bánh tĩnh của khung. Khung atlas [x, y, w, h, ox, oy]: góc (ox, oy) so với neo xe, px sprite.
// Đơn vị như rig nhân vật (px thế giới, gốc ở neo xe trên mặt đất, y xuống): NhanVat.datXe(xe) gắn hai lớp `sau`, `truoc` quanh
// người lái và đọc `ngoi`, `tay`, `dinh`, `bong` của hướng đang nhìn. Neo xe làm tròn về nửa ô (1 px sprite) như neo người pixel,
// điểm ngồi là số nguyên px sprite nên người lái trùng lưới với xe.
import { Assets, Container, Rectangle, Sprite, Texture } from './vendor/pixi-8.21.0.min.js';
import { PX_O } from './hinh-hoc-o.js';
import { huongVe, laPhai } from './hinh-hoc.js';
import { dangKyPixel } from './loc-pixel.js';

const S = PX_O / 2; // px thế giới mỗi px sprite (2 px sprite mỗi ô)
const TAU = Math.PI * 2;

// Atlas của một xe, tải một lần cho mọi người cưỡi xe đó. Khi bật bản mềm (body.mem-ui), tự động tải atlas mềm từ
// vat-pham/anh/xe-mem/xe-mem.json (lọc tuyến tính có mipmap, mượt không bám lưới pixel).
const daTai = new Map();
let metaMem = null;
const layMetaMem = (goc) => (metaMem ||= fetch(new URL('vat-pham/anh/xe-mem/xe-mem.json', goc).href, { cache: 'no-cache' }).then((r) => (r.ok ? r.json() : null)).catch(() => null));

export function taiXe(du, goc) {
  const mem = typeof document !== 'undefined' && document.body?.classList.contains('mem-ui');
  const khoa = `${mem ? 'm:' : ''}${du.id}`;
  let p = daTai.get(khoa);
  if (!p) {
    p = (async () => {
      const mm = mem ? await layMetaMem(goc) : null;
      const xm = mm?.xe?.[du.id];
      if (xm) {
        const t = await Assets.load(new URL(xm.anh, goc).href);
        t.source.scaleMode = 'linear';
        t.source.autoGenerateMipmaps = true;
        const tex = new Map();
        const cat = (k) => {
          const kk = k.join();
          if (!tex.has(kk)) tex.set(kk, new Texture({ source: t.source, frame: new Rectangle(k[0], k[1], k[2], k[3]) }));
          return tex.get(kk);
        };
        const duMem = { ...du, anNguoi: xm.anNguoi, huong: xm.huong, mem: true, s: PX_O / (mm.pxMoiO || 4) };
        return { du: duMem, cat };
      }
      const t = await Assets.load(new URL(du.anh, goc).href);
      dangKyPixel(t.source);
      const tex = new Map();
      const cat = (k) => {
        const kk = k.join();
        if (!tex.has(kk)) tex.set(kk, new Texture({ source: t.source, frame: new Rectangle(k[0], k[1], k[2], k[3]) }));
        return tex.get(kk);
      };
      return { du: { ...du, mem: false, s: S }, cat };
    })();
    p.catch(() => daTai.delete(khoa)); // tải hỏng thì lần sau tải lại
    daTai.set(khoa, p);
  }
  return p;
}

const sprite = (t, k, cha) => {
  const s = new Sprite(t);
  s.position.set(k[4], k[5]);
  cha.addChild(s);
  return s;
};

export class XeVe {
  constructor({ du, cat }) {
    this.id = du.id;
    this.mem = !!du.mem;
    this.s = du.s || S;
    this.anNguoi = !!du.anNguoi;
    this.dap = !!du.nguoiLai?.dap; // đường mềm của người lái (NPC động mặc đồ chưa có pixel) đọc dap, chom
    this.chom = du.nguoiLai?.chom ?? 0;
    this.pha = du.pha || 8;
    this.sau = new Container();
    this.truoc = new Container();
    this.sau.scale.set(this.s);
    this.truoc.scale.set(this.s);
    this.bo = {};
    for (const [hg, d] of Object.entries(du.huong)) {
      const g = new Container();
      const gt = new Container();
      g.visible = gt.visible = false;
      sprite(cat(d.sau), d.sau, g);
      if (d.truoc) sprite(cat(d.truoc), d.truoc, gt);
      // mỗi bánh: sprite mảnh lớp sau (và lớp trước nếu bánh lấn vào lớp trước) đổi texture theo pha
      const banh = (d.banh || []).map((b) => ({
        r: b.r * this.s,
        lop: [[b.sau, g], [b.truoc, gt]].filter(([k]) => k).map(([k, cha]) => ({ k, sp: sprite(cat(k[0]), k[0], cha), tex: k.map(cat) })),
      }));
      this.sau.addChild(g);
      this.truoc.addChild(gt);
      const [w] = d.co;
      const rx = 0.42 * w * this.s;
      const thang = hg === 'xuong' || hg === 'len';
      this.bo[hg] = {
        g, gt, banh,
        ngoi: [d.ngoi[0] * this.s, d.ngoi[1] * this.s],
        tay: d.tay ? [d.tay[0] * this.s, d.tay[1] * this.s] : null,
        dinh: [(d.sau[4] + w / 2) * this.s, d.sau[5] * this.s],
        bong: { rx, ry: thang ? 0.34 * rx : Math.max(4.5, 0.17 * rx) },
      };
    }
    this.huong = null;
    this.quang = 0; // px thế giới đã lăn
    this.lech = { x: 0, y: 0 }; // dời neo về lưới nửa ô (đơn vị của người lái)
    this.ngoi = { x: 0, y: 0 };
    this.tay = null;
    this.dinh = { x: 0, y: 0 };
    this.bong = { rx: 0, ry: 0 };
  }

  get #b() {
    return this.bo[huongVe(this.huong)];
  }

  datHuong(huong) {
    if (huong === this.huong) return;
    if (this.huong) {
      this.#b.g.visible = false;
      this.#b.gt.visible = false;
    }
    this.huong = huong;
    const b = this.#b;
    b.g.visible = b.gt.visible = true;
    const sx = laPhai(huong) ? -this.s : this.s;
    this.sau.scale.x = this.truoc.scale.x = sx;
    this.bong = b.bong;
    this.#banh();
    this.#ap();
  }

  // bỏ hình xe (sau khi đã gỡ khỏi người lái); atlas dùng chung, không huỷ
  huy() {
    this.sau.destroy({ children: true });
    this.truoc.destroy({ children: true });
  }

  // quang: px thế giới vừa đi trong khung này. Gọi sau khi người lái đã đặt vị trí khung này (NhanVat.#tuTheXe).
  capNhat(quang) {
    this.quang = (this.quang + quang) % 1e6;
    this.#banh();
    this.#ap();
  }

  // pha bánh theo quãng đã lăn: lăn không trượt, pha tăng là quay ngược kim đồng hồ trên ảnh hướng trái
  #banh() {
    for (const w of this.#b.banh) {
      const i = Math.floor(((this.quang / w.r) / TAU) * this.pha) % this.pha;
      for (const l of w.lop) l.sp.texture = l.tex[i];
    }
  }

  // neo về lưới nửa ô của thế giới (như neo người pixel) và các điểm người lái theo hướng đang nhìn, có lật
  #ap() {
    const b = this.#b;
    const nv = this.sau.parent;
    if (this.mem) {
      // bản mềm: di chuyển mượt + nhún nhẹ khi xe lăn bánh
      this.lech.x = 0;
      this.lech.y = -Math.abs(Math.sin(this.quang * 0.045)) * 1.4;
    } else if (nv) {
      const sc = Math.abs(nv.scale.x) || 1;
      const nua = this.s * sc;
      this.lech.x = (Math.round(nv.x / nua) * nua - nv.x) / sc;
      this.lech.y = (Math.round(nv.y / nua) * nua - nv.y) / sc;
    }
    this.sau.position.set(this.lech.x, this.lech.y);
    this.truoc.position.set(this.lech.x, this.lech.y);
    const sx = laPhai(this.huong) ? -1 : 1;
    this.ngoi.x = b.ngoi[0] * sx + this.lech.x;
    this.ngoi.y = b.ngoi[1] + this.lech.y;
    this.tay = b.tay ? { x: b.tay[0] * sx + this.lech.x, y: b.tay[1] + this.lech.y } : null;
    this.dinh.x = b.dinh[0] * sx + this.lech.x;
    this.dinh.y = b.dinh[1] + this.lech.y;
  }
}
