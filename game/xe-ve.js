// Diễn viên xe mềm (khoá `xe` của vat-pham/du-lieu.json, ảnh do vat-pham/cong-cu/dung_xe.py dựng): mỗi hướng vẽ có khung (thân xe
// đã khoét bánh), các bánh tròn lăn riêng (ảnh bánh tròn xoay trong một khớp co theo elip của bánh nên bánh nghiêng vẫn lăn đúng)
// và lớp trước (phần xe vẽ đè lên người lái: tay lái, đầu xe; xe đi lên thì đuôi xe). Hướng có 'phai' lật ngang hướng 'trai'.
// Đơn vị như rig nhân vật (px thế giới, gốc ở neo xe trên mặt đất, y xuống): NhanVat.datXe(xe) gắn hai lớp `sau`, `truoc` quanh
// người lái và đọc `ngoi`, `tay`, `dinh`, `bong` của hướng đang nhìn.
import { Assets, Container, Sprite } from './vendor/pixi-8.21.0.min.js';
import { PX_O } from './hinh-hoc-o.js';
import { huongVe, laPhai } from './hinh-hoc.js';

const NHUN = 0.18 * PX_O; // px thế giới: khung xe nhún khi chạy (bánh đứng yên trên đất)
const TAU = Math.PI * 2;

// Ảnh của một xe, tải một lần cho mọi người cưỡi xe đó. `du`: mục trong khoá `xe`; `goc`: url gốc repo (DUONG.goc).
const daTai = new Map();
export function taiXe(du, goc) {
  let p = daTai.get(du.id);
  if (!p) {
    p = (async () => {
      const ds = new Set();
      for (const d of Object.values(du.huong)) {
        ds.add(d.than);
        if (d.truoc) ds.add(d.truoc);
        for (const b of d.banh) ds.add(b.file);
      }
      const url = (f) => new URL(f, goc).href;
      const tex = await Assets.load([...ds].map(url));
      for (const t of Object.values(tex)) {
        t.source.scaleMode = 'linear';
        t.source.autoGenerateMipmaps = true;
      }
      return { du, anh: (f) => tex[url(f)] };
    })();
    p.catch(() => daTai.delete(du.id)); // tải hỏng thì lần sau tải lại
    daTai.set(du.id, p);
  }
  return p;
}

export class XeVe {
  constructor({ du, anh }) {
    this.id = du.id;
    this.anNguoi = !!du.anNguoi;
    this.dap = !!du.nguoiLai?.dap;
    this.chom = du.nguoiLai?.chom ?? 0;
    this.sau = new Container();
    this.truoc = new Container();
    this.bo = {};
    const ti = du.tiLeAnh;
    for (const [hg, d] of Object.entries(du.huong)) {
      const g = new Container();
      const gt = new Container();
      g.visible = gt.visible = false;
      const oy = -d.neo[1] * ti;
      const banh = d.banh.map((b) => {
        const t = anh(b.file);
        const khop = new Container();
        khop.position.set((b.tam[0] - d.neo[0]) * ti, (b.tam[1] - d.neo[1]) * ti);
        khop.scale.set((2 * b.banKinh[0] * ti) / t.width, (2 * b.banKinh[1] * ti) / t.height);
        const dia = new Sprite(t);
        dia.anchor.set(0.5);
        khop.addChild(dia);
        g.addChild(khop);
        return { dia, r: b.banKinh[1] * ti };
      });
      const lop = (f, cha) => {
        const s = new Sprite(anh(f));
        s.position.set(-d.neo[0] * ti, oy);
        s.scale.set(ti);
        cha.addChild(s);
        return s;
      };
      const than = lop(d.than, g);
      const truoc = d.truoc ? lop(d.truoc, gt) : null;
      this.sau.addChild(g);
      this.truoc.addChild(gt);
      const thang = hg === 'xuong' || hg === 'len';
      const rx = 0.42 * d.anh[0] * ti;
      this.bo[hg] = {
        g, gt, than, truoc, banh, oy,
        ngoi: [(d.ngoi[0] - d.neo[0]) * ti, (d.ngoi[1] - d.neo[1]) * ti],
        tay: d.tay ? [(d.tay[0] - d.neo[0]) * ti, (d.tay[1] - d.neo[1]) * ti] : null,
        dinh: { x: (d.anh[0] / 2 - d.neo[0]) * ti, y: oy },
        bong: { rx, ry: thang ? 0.34 * rx : Math.max(4.5, 0.17 * rx) },
      };
    }
    this.huong = null;
    this.quang = 0; // px thế giới đã lăn
    this.nhun = 0;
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
    this.sau.scale.x = this.truoc.scale.x = laPhai(huong) ? -1 : 1;
    this.bong = b.bong;
    this.#ap();
  }

  // bỏ hình xe (sau khi đã gỡ khỏi người lái); ảnh dùng chung, không huỷ
  huy() {
    this.sau.destroy({ children: true });
    this.truoc.destroy({ children: true });
  }

  // quang: px thế giới vừa đi trong khung này; pha: pha nhịp nhún 0..1 (theo quãng đường, NhanVat giữ)
  capNhat(quang, pha) {
    const b = this.#b;
    this.quang = (this.quang + quang) % 1e6;
    for (const w of b.banh) w.dia.rotation = -((this.quang / w.r) % TAU);
    this.nhun = quang > 0 ? -NHUN * Math.abs(Math.sin(pha * TAU)) : this.nhun * 0.8;
    this.#ap();
  }

  // toạ độ của khung và các điểm người lái theo hướng đang nhìn, có nhún và lật
  #ap() {
    const b = this.#b;
    const sx = laPhai(this.huong) ? -1 : 1;
    b.than.y = b.oy + this.nhun;
    if (b.truoc) b.truoc.y = b.than.y;
    this.ngoi.x = b.ngoi[0] * sx;
    this.ngoi.y = b.ngoi[1] + this.nhun;
    this.tay = b.tay ? { x: b.tay[0] * sx, y: b.tay[1] + this.nhun } : null;
    this.dinh.x = b.dinh.x * sx;
    this.dinh.y = b.dinh.y + this.nhun;
  }
}
