// Kênh thời gian thực qua Worker Cloudflare (choi-chung/cloudflare, choi-chung/README.md mục "Đường truyền Cloudflare"):
// WebSocket thuần, ping đều để DO biết còn sống, rớt mạng tự nối lại theo T.noiLaiGiay (có nhiễu) rồi mới báo lên mang.js.
// Hợp đồng chung với kênh Supabase trong mang.js: nguoi() -> [phiên, hồ sơ]; track(hs); send(loai, d) -> bool; dong();
// su = { mo, dut, loi(lyDo), dongBo, tin(loai, m) }. Máy chủ đóng dấu phiên `i` vào mọi tin; client không gửi `i`.
// Mã đóng của Worker: 4401 token (lấy token mới rồi thử lại), 4403 hết chỗ / 4409 phiên lạ / 4400 sai tham số (mang.js xếp lại
// chỗ), 4429 xả tin, 4408 im lặng quá lâu, 4000 phiên này vừa mở socket khác.
export function moKenhCf({ T, url, khu, kenh, phien = '', layToken, boCuoc = true, su, ghi = () => {} }) {
  let ws = null;
  let dong = false;
  let daMo = false;
  let lan = 0;
  let hen = 0;
  let ping = 0;
  const nguoi = new Map(); // phiên -> hồ sơ

  async function noi() {
    if (dong) return;
    let tok = null;
    try { tok = await layToken(); } catch { tok = null; }
    if (dong) return;
    if (!tok) return thuLai('token');
    const s = new WebSocket(`${url}/ws?khu=${khu}&kenh=${encodeURIComponent(kenh)}&phien=${phien}&token=${encodeURIComponent(tok)}`);
    ws = s;
    s.onmessage = (e) => s === ws && nhan(e.data);
    s.onclose = (e) => {
      if (s !== ws) return;
      ghi(`mạng: socket ${kenh} đóng ${e.code}${e.reason ? ` ${e.reason}` : ''}`);
      dut(e.code);
    };
  }
  function nhan(chu) {
    let m;
    try { m = JSON.parse(chu); } catch { return; }
    if (!m || m.t === 'po') return;
    if (m.t === 'chao') {
      lan = 0;
      daMo = true;
      nguoi.clear();
      const ds = Array.isArray(m.ds) ? m.ds : [];
      for (const [i, hs] of ds) if (typeof i === 'string' && hs) nguoi.set(i, hs);
      clearInterval(ping);
      ping = setInterval(() => ws?.readyState === 1 && ws.send('{"t":"p"}'), T.pingGiay * 1000);
      su.mo();
      su.dongBo();
      for (const [i, , tt] of ds) if (tt) su.tin('tt', { ...tt, i });
      return;
    }
    if (m.t === 'loa') return su.tin('loa', m.d);
    if (typeof m.i !== 'string') return;
    if (m.t === 'ra') {
      if (nguoi.delete(m.i)) su.dongBo();
      return;
    }
    if (m.t === 'hs') {
      nguoi.set(m.i, m.d);
      su.dongBo();
      return;
    }
    su.tin(m.t, { ...m.d, i: m.i });
  }
  function thoi(ly) {
    dong = true;
    nguoi.clear();
    su.loi(ly);
  }
  function dut(ma) {
    clearInterval(ping);
    ws = null;
    if (dong) return;
    if (ma === 4000) return thoi('thay');
    if (ma === 4403 || ma === 4409 || ma === 4400) return thoi('cho');
    if (ma === 4429) return thoi('xa');
    thuLai(ma === 4401 ? 'token' : 'mang');
  }
  function thuLai(ly) {
    if (daMo) su.dut();
    const ds = T.noiLaiGiay;
    if (boCuoc && lan >= ds.length) return thoi(ly);
    const giay = ds[Math.min(lan, ds.length - 1)] * (0.8 + Math.random() * 0.4);
    lan++;
    clearTimeout(hen);
    hen = setTimeout(noi, giay * 1000);
  }
  noi();
  return {
    nguoi: () => nguoi,
    track: (hs) => ws?.readyState === 1 && (ws.send(JSON.stringify({ t: 'hs', d: hs })), true),
    send(loai, d) {
      if (ws?.readyState !== 1) return false;
      ws.send(JSON.stringify({ t: loai, d }));
      return true;
    },
    async dong() {
      dong = true;
      clearTimeout(hen);
      clearInterval(ping);
      const s = ws;
      ws = null;
      nguoi.clear();
      try { s?.close(1000, 'roi'); } catch {}
    },
  };
}
