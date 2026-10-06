// Durable Object mỗi kênh '<khu>:map:<map>' / '<khu>:nha:<uid>' (KenhChoi) và '<khu>:loa' (LoaXom), WebSocket Hibernation.
// Trạng thái người (phiên, uid, hồ sơ, tt mới nhất) nằm trong attachment của socket nên còn sau khi DO ngủ; nhịp tin từng socket
// chỉ trong bộ nhớ (DO đang nhận tin thì không ngủ). Phát ngay trong webSocketMessage, không vòng tick; alarm chỉ quét socket câm.
// Client -> DO: { t, d } với t = hs (hồ sơ/presence) | tt | bc | sk | nha; ping '{"t":"p"}' do runtime tự trả '{"t":"po"}'.
// DO -> client: { t: 'chao', i, ds: [[i, hs, tt]] } lúc vào; { t, i, d } tin của người i (hs lần đầu là người vào); { t: 'ra', i };
// loa: { t: 'loa', d }. tt có `o` (chỗ đứng thật) thì qua kiểm tốc độ (diDuoc), không qua thì bỏ và tính vi phạm.
import { DurableObject } from 'cloudflare:workers';
import D from '../../du-lieu.json';
import VP from '../../../vat-pham/du-lieu.json';
import { TOC_DO_O } from '../../../game/hinh-hoc-o.js';

const T = D.thoiGianThuc;
const CD = T.chongDichChuyen;
const TOC_XE = new Map((VP.xe || []).map((x) => [x.id, x.tocDo])); // id xe -> lần tốc độ đi bộ
const PING = '{"t":"p"}';
const PONG = '{"t":"po"}';

// Kiểu từng trường được nhận (s chuỗi ≤ 64, n số hữu hạn, o object, a mảng, z null, b boolean); trường lạ hay sai kiểu bị bỏ.
const KIEU = {
  hs: { ten: 's', dh: 's', cap: 'n', tp: 'o', mat: 's', can: 'soz', ca: 'az', x: 'n', y: 'n', h: 's', v: 'n', tc: 'az', be: 'az', bs: 'nz', thu: 'oz', xe: 'sz' },
  tt: { x: 'n', y: 'n', h: 's', b: 's', p: 'az', c: 'sz', cm: 'nz', n: 'n', o: 'a' },
  bc: { e: 's', toi: 'sz' },
  sk: { k: 's', v: 'snz', g: 'nz', cm: 'nz', t: 'nz' },
  nha: { k: 's' },
};
const hopKieu = (v, k) => {
  if (v === null) return k.includes('z');
  if (typeof v === 'string') return k.includes('s') && v.length <= 64;
  if (typeof v === 'number') return k.includes('n') && Number.isFinite(v);
  if (typeof v === 'boolean') return k.includes('b');
  if (Array.isArray(v)) return k.includes('a');
  return typeof v === 'object' && k.includes('o');
};
function loc(loai, d) {
  const kieu = KIEU[loai];
  if (!d || typeof d !== 'object' || Array.isArray(d)) return null;
  const ra = {};
  for (const [ten, k] of Object.entries(kieu)) if (ten in d && hopKieu(d[ten], k)) ra[ten] = d[ten];
  return ra;
}

class KenhCoBan extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair(PING, PONG));
    this.nhip = new WeakMap(); // ws -> { [loai]: [token, lúc], vp: [điểm, lúc] }
  }
  mo() {
    return this.ctx.getWebSockets().filter((ws) => ws.readyState === 1);
  }
  async henQuet() {
    if ((await this.ctx.storage.getAlarm()) == null) await this.ctx.storage.setAlarm(Date.now() + T.quetGiay * 1000);
  }
  // Socket không ping quá imLangGiay (mất mạng không báo đóng): đóng và báo rời.
  async alarm() {
    const now = Date.now();
    for (const ws of this.mo()) {
      const a = ws.deserializeAttachment() || {};
      const ping = this.ctx.getWebSocketAutoResponseTimestamp(ws)?.getTime() || 0;
      if (now - Math.max(ping, a.vl || 0) > T.imLangGiay * 1000) this.dong(ws, 4408, 'im-lang');
    }
    if (this.mo().length) await this.ctx.storage.setAlarm(now + T.quetGiay * 1000);
  }
  // Nhịp tin: token bucket mỗi loại [tin/giây, dồn]; true là được gửi.
  cho(ws, loai) {
    const [toc, don] = T.gioiHan[loai];
    const n = this.nhip.get(ws) || {};
    this.nhip.set(ws, n);
    const now = Date.now();
    const [tk, luc] = n[loai] || [don, now];
    const moi = Math.min(don, tk + ((now - luc) / 1000) * toc);
    if (moi < 1) {
      n[loai] = [moi, now];
      return false;
    }
    n[loai] = [moi - 1, now];
    return true;
  }
  // Điểm vi phạm giảm dần theo xaTin.giay; quá xaTin.diem thì đóng socket (xả tin).
  viPham(ws, diem = 1) {
    const n = this.nhip.get(ws) || {};
    this.nhip.set(ws, n);
    const now = Date.now();
    const [d, luc] = n.vp || [0, now];
    const moi = d * Math.exp(-(now - luc) / (T.xaTin.giay * 1000)) + diem;
    n.vp = [moi, now];
    if (moi > T.xaTin.diem) this.dong(ws, 4429, 'xa-tin');
  }
  dong(ws, ma, ly) {
    try { ws.close(ma, ly); } catch {}
    this.roi(ws);
  }
  roi() {}
  async webSocketClose(ws) {
    try { ws.close(1000, 'bye'); } catch {}
    this.roi(ws);
  }
  async webSocketError(ws) {
    this.roi(ws);
  }
}

export class KenhChoi extends KenhCoBan {
  constructor(ctx, env) {
    super(ctx, env);
    this.ds = new Map(); // phiên -> socket đang dùng
    for (const ws of this.mo()) {
      const a = ws.deserializeAttachment();
      if (a?.i && (!this.ds.has(a.i) || this.ds.get(a.i).deserializeAttachment().vl < a.vl)) this.ds.set(a.i, ws);
    }
  }
  phat(tu, chu) {
    for (const ws of this.ds.values()) {
      if (ws === tu) continue;
      try { ws.send(chu); } catch {}
    }
  }
  async fetch(req) {
    const i = req.headers.get('x-phien');
    const u = req.headers.get('x-uid');
    const kenh = req.headers.get('x-kenh');
    const cu = this.ds.get(i);
    const b = cu?.deserializeAttachment();
    const [c, s] = Object.values(new WebSocketPair());
    if (b && b.u !== u) { // phiên của uid khác: không cướp chỗ
      s.accept();
      s.close(4409, 'phien');
      return new Response(null, { status: 101, webSocket: c });
    }
    this.ctx.acceptWebSocket(s);
    // cùng phiên nối lại (mạng chập chờn): giữ hồ sơ, tt cũ để người khác không thấy rời rồi vào lại; giữ cả mốc kiểm tốc độ
    // `vt` để nối lại không thành lối dịch chuyển (lúc rớt mạng vẫn được dồn quãng đi)
    s.serializeAttachment({ i, u, chu: kenh.startsWith('nha:') && kenh.slice(4) === u, vl: Date.now(), hs: b?.hs || null, tt: b?.tt || null, vt: b?.vt || null });
    this.ds.set(i, s);
    if (cu) try { cu.close(4000, 'thay'); } catch {}
    const ds = [];
    for (const [pi, ws] of this.ds) {
      if (pi === i) continue;
      const a = ws.deserializeAttachment();
      if (a?.hs) ds.push([pi, a.hs, a.tt]);
    }
    s.send(JSON.stringify({ t: 'chao', i, ds }));
    await this.henQuet();
    return new Response(null, { status: 101, webSocket: c });
  }
  async webSocketMessage(ws, tin) {
    if (typeof tin !== 'string' || tin.length > T.tinToiDa) return this.viPham(ws, T.xaTin.quaCo);
    const a = ws.deserializeAttachment();
    if (!a || this.ds.get(a.i) !== ws) return;
    let m;
    try { m = JSON.parse(tin); } catch { return this.viPham(ws); }
    const loai = m?.t;
    if (!Object.hasOwn(KIEU, loai) || (loai === 'nha' && !a.chu)) return this.viPham(ws);
    if (!this.cho(ws, loai)) return this.viPham(ws);
    const d = loc(loai, m.d);
    if (!d) return this.viPham(ws);
    if (loai === 'tt' && !this.diDuoc(a, d)) return this.viPham(ws);
    if (loai === 'hs' || loai === 'tt') {
      a[loai] = d;
      ws.serializeAttachment(a);
    }
    this.phat(ws, JSON.stringify({ t: loai, i: a.i, d }));
  }
  // Kiểm tốc độ theo `o` (chỗ đứng thật lúc gửi, x/y của tt là đích nên không đo được): quãng thẳng từ chỗ đã nhận trước tốn
  // d / (TOC_DO_O x tốc độ xe x heSo) giây trên đồng hồ tv (GCRA), dồn tối đa donGiay khi đứng hay đi thưa tin, cho vượt
  // treGiay (trễ mạng); nên đi liền tin cũng không cộng dồn phần bù trễ. Tốc độ xe lấy hồ sơ hiện tại và lúc nhận tin trước
  // (vừa xuống xe). Tin đầu của phiên trong kênh hoặc chỗ mới cách người khác trong kênh không quá canNguoi (Tới chỗ bạn)
  // thì nhận và đặt lại mốc. Không có `o` (client cũ) thì cho qua, trừ khi batBuoc. a.vt = { x, y, tv, k }.
  diDuoc(a, d) {
    const o = d.o;
    if (o === undefined) return !CD.batBuoc;
    if (o.length !== 2 || !o.every(Number.isFinite)) return false;
    const now = Date.now() / 1000;
    const k = TOC_XE.get(a.hs?.xe) ?? 1;
    const vt = a.vt;
    if (vt) {
      const v = TOC_DO_O * Math.max(k, vt.k) * CD.heSo;
      const tv = Math.max(vt.tv, now - CD.donGiay) + Math.hypot(o[0] - vt.x, o[1] - vt.y) / v;
      if (tv <= now + CD.treGiay) {
        a.vt = { x: o[0], y: o[1], tv, k };
        return true;
      }
      if (!this.ganNguoi(a.i, o)) return false;
    }
    a.vt = { x: o[0], y: o[1], tv: now, k };
    return true;
  }
  // o cách người khác trong kênh (chỗ thật, đích tt, chỗ trong hồ sơ) không quá canNguoi ô
  ganNguoi(i, o) {
    for (const [pi, ws] of this.ds) {
      if (pi === i) continue;
      const b = ws.deserializeAttachment();
      for (const p of [b?.vt, b?.tt, b?.hs]) {
        if (p && Number.isFinite(p.x) && Number.isFinite(p.y) && Math.hypot(p.x - o[0], p.y - o[1]) <= CD.canNguoi) return true;
      }
    }
    return false;
  }
  roi(ws) {
    const a = ws.deserializeAttachment();
    if (!a?.i || this.ds.get(a.i) !== ws) return;
    this.ds.delete(a.i);
    this.phat(null, JSON.stringify({ t: 'ra', i: a.i }));
  }
}

// Loa toàn xóm của một khu: chỉ phát tin trigger phat_loa_xom gửi qua Worker; client không gửi gì ngoài ping.
export class LoaXom extends KenhCoBan {
  async fetch(req) {
    if (req.method === 'POST') {
      const chu = JSON.stringify({ t: 'loa', d: JSON.parse(await req.text()) });
      for (const ws of this.mo()) try { ws.send(chu); } catch {}
      return new Response(null, { status: 204 });
    }
    const [c, s] = Object.values(new WebSocketPair());
    this.ctx.acceptWebSocket(s);
    s.serializeAttachment({ u: req.headers.get('x-uid'), vl: Date.now() });
    s.send('{"t":"chao","ds":[]}'); // client bắt đầu ping khi nhận chao
    await this.henQuet();
    return new Response(null, { status: 101, webSocket: c });
  }
  async webSocketMessage(ws) {
    this.viPham(ws, T.xaTin.quaCo);
  }
}
