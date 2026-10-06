// Durable Object mỗi kênh '<khu>:map:<map>' / '<khu>:nha:<uid>' (KenhChoi) và '<khu>:loa' (LoaXom), WebSocket Hibernation.
// Trạng thái người (phiên, uid, hồ sơ, tt mới nhất) nằm trong attachment của socket nên còn sau khi DO ngủ; nhịp tin từng socket
// chỉ trong bộ nhớ (DO đang nhận tin thì không ngủ). Phát ngay trong webSocketMessage, không vòng tick; alarm chỉ quét socket câm.
// Client -> DO: { t, d } với t = hs (hồ sơ/presence) | tt | bc | sk | nha; ping '{"t":"p"}' do runtime tự trả '{"t":"po"}'.
// DO -> client: { t: 'chao', i, ds: [[i, hs, tt]] } lúc vào; { t, i, d } tin của người i (hs lần đầu là người vào); { t: 'ra', i };
// loa: { t: 'loa', d }.
import { DurableObject } from 'cloudflare:workers';
import D from '../../du-lieu.json';

const T = D.thoiGianThuc;
const PING = '{"t":"p"}';
const PONG = '{"t":"po"}';

// Kiểu từng trường được nhận (s chuỗi ≤ 64, n số hữu hạn, o object, a mảng, z null, b boolean); trường lạ hay sai kiểu bị bỏ.
const KIEU = {
  hs: { ten: 's', dh: 's', cap: 'n', tp: 'o', mat: 's', can: 'soz', ca: 'az', x: 'n', y: 'n', h: 's', v: 'n', tc: 'az', be: 'az', bs: 'nz', thu: 'oz', xe: 'sz' },
  tt: { x: 'n', y: 'n', h: 's', b: 's', p: 'az', c: 'sz', cm: 'nz', n: 'n' },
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
    // cùng phiên nối lại (mạng chập chờn): giữ hồ sơ, tt cũ để người khác không thấy rời rồi vào lại
    s.serializeAttachment({ i, u, chu: kenh.startsWith('nha:') && kenh.slice(4) === u, vl: Date.now(), hs: b?.hs || null, tt: b?.tt || null });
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
    if (loai === 'hs' || loai === 'tt') {
      a[loai] = d;
      ws.serializeAttachment(a);
    }
    this.phat(ws, JSON.stringify({ t: loai, i: a.i, d }));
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
