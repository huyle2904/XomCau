// Một thế giới chung theo map: kênh người chơi '<map|nha>:<khu>:<id>' cho presence/trạng thái, kênh máy chủ
// 'mc:<khu>:<map>' (Supabase Realtime) chỉ nhận chat/tin bạn bè máy chủ phát. Không chia phòng hay sức chứa.
// Khách và tài khoản đều dùng JWT role authenticated; máy chủ kiểm chỗ trong map (cho_ngoi) lúc vào kênh.
//
// File này chỉ lo đường truyền và giao thức (tin gì, khi nào gửi, giới hạn tốc độ); vẽ người khác, chat, biểu cảm ở
// choi-chung.js. Hai đường truyền cùng hợp đồng kênh (kenh-cf.js): mặc định Cloudflare Durable Objects (WebSocket tới Worker
// thoiGianThuc.url, nhịp tt khi đổi tối đa ttCachMs, sửa vị trí khi đi mỗi viTriCachMs); `?rt=sb` quay về Supabase Realtime
// (Broadcast/Presence, ngân sách nganSach N² vì Supabase tính mỗi người nhận một sự kiện); `?rt=dev` ở localhost dùng wrangler dev.
//
// Giao thức: presence (hs) giữ hồ sơ/chỗ đứng, tt giữ ý định đi/câu mới nhất, bc biểu cảm, sk điểm thi.
// Chat đi qua tin_chat và trigger máy chủ phát vào mc:, không tin phiên do máy gửi tự nhận.
// Loa toàn xóm gửi loài/cỡ/map qua loa:<khu> (trigger phát; đường Cloudflare qua pg_net tới DO loa), không có số phòng.
// Nhà riêng (nha.js) là một "map" chung id 'nha-<uid chủ>': kênh người chơi 'nha:<khu>:<uid chủ>', vào bằng vao_nha (máy chủ kiểm
// quyền vào nhà, tối đa 8 người), tin `nha` (TV, quyền) trên kênh đó; chat, tin bạn bè vẫn qua 'mc:<khu>:nha-<uid>'.

import { dangNhapAnDanh, layMayChu, layPhien, nghePhien } from './may-chu.js';
import { moKenhCf } from './kenh-cf.js';

const MOI_PHIEN = () => Array.from(crypto.getRandomValues(new Uint8Array(8)), (b) => (b % 36).toString(36)).join('') + Date.now().toString(36).slice(-4);

export function taoMang({ duLieu, khu, nghe = {}, ghi = () => {} }) {
  const D = duLieu;
  const NS = D.nganSach;
  const T = D.thoiGianThuc;
  const rt = new URLSearchParams(location.search).get('rt');
  const duong = rt === 'sb' ? 'sb' : rt === 'cf' || rt === 'dev' ? 'cf' : T.duong;
  const urlCf = rt === 'dev' && /^(127\.0\.0\.1|localhost)$/.test(location.hostname) ? T.urlDev : T.url;
  const phien = MOI_PHIEN(); // khoá presence và chỗ ngồi của tab này
  let sb = null;
  let kenh = null;
  let kenhMc = null; // kênh máy chủ của map đang đứng
  let map = null; // id map đang đứng
  let muon = null; // { map }: giữ khi rớt mạng
  let ketNoi = 'tat'; // 'tat' | 'dang-noi' | 'truc-tuyen' | 'ngoai-tuyen'
  let lanThu = 0;
  let henThu = 0;
  const nguoi = new Map(); // phiên -> hồ sơ người khác trong map
  const ttCho = new Map(); // phiên -> tt tới trước presence
  let hoSo = null;
  let hoSoDaGui = '';
  let tHoSo = -1e9;
  let xeDaGui = null; // xe trong hồ sơ đã gửi: đường cf đổi xe thì gửi ngay (DO lấy tốc độ xe từ hồ sơ để kiểm tt)
  let tokenHs = T.gioiHan.hs[1]; // bản sao nhịp hs của DO, để gửi ngay lúc đổi xe không bị DO bỏ
  let tt = null;
  let ttDaGui = '';
  let ttGap = false;
  let ttTruoc = null; // tt đã gửi gần nhất (đường cf: đổi trạng thái hay chỉ đổi vị trí)
  let tTt = -1e9;
  let token = duong === 'sb' ? NS.donToiDa : T.gioiHan.tt[1];
  let tNhip = performance.now();
  const thongKe = { gui: { tt: 0, chat: 0, bc: 0, hoSo: 0, loa: 0 }, nhan: { tt: 0, chat: 0, bc: 0, kb: 0, loa: 0 }, batDau: performance.now() };
  let kenhLoa = null; // kênh loa toàn xóm của khu
  const chatGan = []; // [thời điểm, câu] các câu đã gửi gần đây
  let tBieuCam = -1e9;

  const phat = (ten, ...a) => {
    try {
      nghe[ten]?.(...a);
    } catch (e) {
      ghi(`mạng: lỗi khi xử lý ${ten}: ${e?.message || e}`);
    }
  };
  const datKetNoi = (moi, lyDo = '') => {
    if (ketNoi === moi) return;
    ketNoi = moi;
    phat('doiKetNoi', moi, lyDo);
  };
  const laNha = (id) => id.startsWith('nha-');
  const tenKenh = (p) => (laNha(p.map) ? `nha:${khu}:${p.map.slice(4)}` : `map:${khu}:${p.map}`);
  const soNguoi = () => (kenh && ketNoi === 'truc-tuyen' ? nguoi.size + 1 : 0);
  // tin/phút mỗi người: Supabase theo ngân sách N² của map; Cloudflare theo giới hạn tt của DO
  const tocDo = () => {
    if (duong === 'cf') return T.gioiHan.tt[0] * 60;
    const n = Math.max(1, nguoi.size + 1);
    return Math.max(NS.guiToiThieuMoiPhut, Math.min(NS.guiToiDaMoiPhut, NS.suKienMoiPhutMotMap / (n * n)));
  };
  // Supabase: chat/biểu cảm/sự kiện ăn chung ngân sách, nợ tối đa donToiDa; Cloudflare: mỗi loại tin có giới hạn riêng ở DO
  const hetNganSach = () => duong === 'sb' && ketNoi === 'truc-tuyen' && token <= -NS.donToiDa;
  const tieu = () => { if (duong === 'sb') token -= 1; };

  // ---------- đăng nhập ẩn danh (một lần mỗi trình duyệt; phiên tự làm mới; client dùng chung ở may-chu.js) ----------
  let maTruyCap = null; // access token hiện tại (nhả chỗ bằng fetch keepalive khi đóng tab)
  let nguoiId = null; // uid của người chơi (khách hoặc tài khoản): nhà của mình là 'nha-<uid>'
  async function dangNhap() {
    if (!sb) {
      sb = await layMayChu(D);
      nghePhien((s) => {
        maTruyCap = s?.access_token || null;
        nguoiId = s?.user?.id || nguoiId;
      });
    }
    const s = await dangNhapAnDanh(D);
    maTruyCap = s?.access_token || null;
    nguoiId = s?.user?.id || null;
  }

  // ---------- presence: danh sách người trong map (kênh.nguoi(): [phiên, hồ sơ]) ----------
  function dongBo() {
    if (!kenh) return;
    const con = new Set();
    for (const [id, hs] of kenh.nguoi()) {
      if (id === phien || !hs || typeof hs !== 'object') continue;
      con.add(id);
      const cu = nguoi.get(id);
      const json = JSON.stringify(hs);
      if (!cu) {
        nguoi.set(id, { hs, json });
        phat('nguoiVao', id, hs);
        const t = ttCho.get(id);
        if (t) {
          ttCho.delete(id);
          phat('trangThai', id, t);
        }
      } else if (cu.json !== json) {
        nguoi.set(id, { hs, json });
        phat('nguoiDoi', id, hs);
      }
    }
    for (const id of [...nguoi.keys()]) {
      if (con.has(id)) continue;
      nguoi.delete(id);
      phat('nguoiRa', id);
    }
    phat('doiSoNguoi', soNguoi());
  }
  function xoaNguoi() {
    for (const id of [...nguoi.keys()]) {
      nguoi.delete(id);
      phat('nguoiRa', id);
    }
    ttCho.clear();
    phat('doiSoNguoi', soNguoi());
  }

  // ---------- kênh ----------
  async function dongKenh() {
    const k = kenh;
    const mc = kenhMc;
    kenh = null;
    kenhMc = null;
    xoaNguoi();
    if (k) await k.dong();
    if (mc) await sb.removeChannel(mc).catch(() => {});
  }
  // Kênh máy chủ chỉ nhận (Supabase ở cả hai đường): chat đã kiểm và tin bạn bè cho phiên này.
  function moKenhMc(p) {
    const mc = sb.channel(`mc:${khu}:${p.map}`, { config: { private: true } });
    mc.on('broadcast', { event: 'chat' }, ({ payload: m }) => {
      if (mc !== kenhMc || !m?.i || m.i === phien || typeof m.t !== 'string') return;
      thongKe.nhan.chat++;
      phat('chat', m.i, m.t);
    });
    mc.on('broadcast', { event: 'kb' }, ({ payload: m }) => {
      if (mc !== kenhMc || m?.toi !== phien) return;
      thongKe.nhan.kb++;
      phat('banBe', m);
    });
    kenhMc = mc;
    mc.subscribe((st, err) => {
      if (mc === kenhMc && st !== 'SUBSCRIBED') ghi(`mạng: kênh máy chủ ${st}${err ? `: ${err.message}` : ''}`);
    });
  }
  const layToken = async () => (await layPhien(D))?.access_token || null;
  // Loa toàn xóm mở một lần, giữ khi đổi map. qt: loa admin { qt, t } (trang quản trị).
  function nhanLoa(m) {
    if (!m?.qt && (!m?.i || typeof m.loai !== 'string')) return;
    thongKe.nhan.loa++;
    phat('loa', m);
  }
  function moKenhLoa() {
    if (kenhLoa) return;
    if (duong === 'cf') {
      const kl = moKenhCf({
        T, url: urlCf, khu, kenh: 'loa', layToken, boCuoc: false, ghi,
        su: {
          mo() {}, dut() {}, dongBo() {},
          tin: (loai, m) => loai === 'loa' && nhanLoa(m),
          loi(ly) {
            ghi(`mạng: kênh loa đóng (${ly})`);
            if (kenhLoa === kl) kenhLoa = null; // vào map lần sau mở lại
          },
        },
      });
      kenhLoa = kl;
      return;
    }
    const kl = sb.channel(`loa:${khu}`, { config: { private: true } });
    kl.on('broadcast', { event: 'loa' }, ({ payload: m }) => nhanLoa(m));
    kenhLoa = kl;
    kl.subscribe((st, err) => {
      if (st !== 'SUBSCRIBED') ghi(`mạng: kênh loa ${st}${err ? `: ${err.message}` : ''}`);
    });
  }
  // Kênh người chơi trên Supabase Realtime (?rt=sb), cùng hợp đồng với moKenhCf; supabase-js tự vào lại khi rớt mạng.
  function moKenhSb(ten, su) {
    const k = sb.channel(ten, { config: { private: true, presence: { key: phien }, broadcast: { self: false, ack: false } } });
    k.on('presence', { event: 'sync' }, () => su.dongBo());
    for (const loai of ['tt', 'bc', 'sk', 'nha']) k.on('broadcast', { event: loai }, ({ payload }) => su.tin(loai, payload));
    k.subscribe((st, err) => {
      if (st === 'SUBSCRIBED') return su.mo();
      ghi(`mạng: kênh ${st}${err ? `: ${err.message}` : ''}`);
      if (/permission|unauthori/i.test(err?.message || '')) su.loi('cho');
      else su.dut();
    });
    return {
      nguoi: () => Object.entries(k.presenceState()).map(([id, ds]) => {
        const { presence_ref: _, ...hs } = ds?.[ds.length - 1] || {};
        return [id, ds?.length ? hs : null];
      }),
      track: (hs) => (k.track(hs).catch(() => {}), true),
      send: (loai, d) => (k.send({ type: 'broadcast', event: loai, payload: { ...d, i: phien } }).catch(() => {}), true),
      dong: () => sb.removeChannel(k).catch(() => {}),
    };
  }
  // Tin của người khác trong kênh; tt tới trước presence thì giữ chờ.
  function nhanTin(loai, m) {
    if (!m?.i || m.i === phien) return;
    if (loai === 'tt') {
      thongKe.nhan.tt++;
      if (nguoi.has(m.i)) phat('trangThai', m.i, m);
      else ttCho.set(m.i, m);
    } else if (loai === 'bc') {
      if (typeof m.e !== 'string') return;
      thongKe.nhan.bc++;
      phat('bieuCam', m.i, m.e, typeof m.toi === 'string' ? m.toi : null);
    } else if (loai === 'sk' || loai === 'nha') {
      // sk: điểm thi câu (su-kien.js) { k: 'tc', v (vòng), g (gam), cm, t (giờ chung) }; nha: { k: 'doi' } chủ vừa ghi bảng nhà
      if (typeof m.k !== 'string') return;
      thongKe.nhan[loai] = (thongKe.nhan[loai] || 0) + 1;
      phat(loai === 'sk' ? 'suKien' : 'nha', m.i, m);
    }
  }
  // Rớt tạm (đường truyền đang tự nối lại): giữ người khác giuNguoiGiay rồi mới coi là ngoại tuyến. Lỗi hẳn (hết chỗ, xả tin,
  // hết lượt nối lại): xếp lại chỗ rồi vào lại.
  function moKenh(p) {
    return new Promise((xong, loi) => {
      const ten = tenKenh(p);
      let daVao = false;
      let henDut = 0;
      let k = null;
      const la = () => k && kenh === k;
      const su = {
        mo() {
          if (!la()) return;
          clearTimeout(henDut);
          lanThu = 0;
          datKetNoi('truc-tuyen');
          hoSoDaGui = '';
          tHoSo = -1e9;
          tokenHs = T.gioiHan.hs[1];
          ttDaGui = '';
          ttTruoc = null;
          guiHoSo();
          dongBo();
          if (!daVao) {
            daVao = true;
            xong();
          }
        },
        dut() {
          if (!la()) return;
          if (ketNoi === 'truc-tuyen') datKetNoi('dang-noi');
          clearTimeout(henDut);
          henDut = setTimeout(() => {
            if (!la() || ketNoi === 'truc-tuyen') return;
            datKetNoi('ngoai-tuyen', 'mat-ket-noi');
            xoaNguoi();
          }, T.giuNguoiGiay * 1000);
        },
        loi(ly) {
          if (!la()) return;
          clearTimeout(henDut);
          ghi(`mạng: kênh ${ten} đóng (${ly})`);
          if (!daVao) {
            daVao = true;
            loi(new Error(`kenh ${ly}`));
            return;
          }
          datKetNoi('ngoai-tuyen', 'mat-ket-noi');
          xoaNguoi();
          henNoiLai(ly === 'cho' ? 1000 : null);
        },
        dongBo: () => la() && dongBo(),
        tin: (loai, m) => la() && nhanTin(loai, m),
      };
      k = duong === 'cf'
        ? moKenhCf({ T, url: urlCf, khu, kenh: ten.replace(`:${khu}:`, ':'), phien, layToken, su, ghi })
        : moKenhSb(ten, su);
      kenh = k;
      moKenhMc(p);
    });
  }

  async function datCho(p) {
    const { data, error } = laNha(p.map)
      ? await sb.rpc('vao_nha', { p_phien: phien, p_khu: khu, p_chu: p.map.slice(4) })
      : await sb.rpc('vao_map', { p_phien: phien, p_khu: khu, p_map: p.map });
    if (error) throw error;
    return data;
  }

  // Vào map: không xếp phòng hay chia shard. Lần vào/rời nối tiếp; bỏ lần cũ khi map đã đổi.
  let maVao = 0;
  let hang = Promise.resolve();
  const xepHang = (viec) => {
    const lam = hang.then(viec);
    hang = lam.catch(() => {});
    return lam;
  };
  const hetGio = (ms, chu) => new Promise((_, loi) => setTimeout(() => loi(new Error(chu)), ms));
  function vaoMap(p) {
    const ma = ++maVao;
    muon = { map: p.map };
    clearTimeout(henThu);
    datKetNoi('dang-noi');
    return xepHang(async () => {
      if (ma !== maVao) return null;
      try {
        await Promise.race([dangNhap(), hetGio(10000, 'đăng nhập quá 10 giây')]);
        moKenhLoa();
        await dongKenh();
        await datCho(p);
        if (ma !== maVao) return null;
        map = p.map;
        muon = { map: p.map };
        await Promise.race([moKenh({ map }), hetGio(10000, 'vào kênh quá 10 giây')]);
        return ma === maVao ? { map } : null;
      } catch (e) {
        if (ma !== maVao) return null;
        ghi(`mạng: chưa vào được map (${e?.message || e})`);
        map = null;
        await dongKenh();
        // nhà không cho vào (khoá, không phải bạn, đủ 8 người): không thử lại, nha.js đưa người chơi ra
        const nha = /nha (khoa|day|khong hop le)/.exec(e?.message || '');
        if (nha) {
          muon = null;
          datKetNoi('ngoai-tuyen', 'nha');
          phat('nhaTuChoi', p.map, nha[1] === 'day' ? 'day' : 'khoa');
          return null;
        }
        datKetNoi('ngoai-tuyen', 'loi');
        henNoiLai();
        return null;
      }
    });
  }

  // Nối lại với độ chờ tăng dần 5..60 giây, vào cùng map.
  function henNoiLai(cho = null) {
    clearTimeout(henThu);
    if (!muon) return;
    const giay = cho ?? Math.min(60000, 5000 * 2 ** Math.min(lanThu, 4));
    lanThu++;
    henThu = setTimeout(async () => {
      if (!muon || document.hidden) return;
      const p = muon;
      const kq = await vaoMap({ map: p.map });
      if (kq) phat('daNoiLai', kq);
    }, giay);
  }

  function roiMap() {
    ++maVao;
    muon = null;
    clearTimeout(henThu);
    if (ketNoi !== 'tat') datKetNoi('dang-noi');
    return xepHang(async () => {
      const p = map;
      map = null;
      await dongKenh();
      if (p && sb) await sb.rpc('roi_map', { p_phien: phien }).then(() => {}, () => {});
    });
  }


  // ---------- gửi ----------
  function gui(event, payload) {
    if (!kenh || ketNoi !== 'truc-tuyen') return false;
    return kenh.send(event, payload);
  }
  function guiHoSo() {
    if (!hoSo || !kenh || ketNoi !== 'truc-tuyen') return;
    const json = JSON.stringify(hoSo);
    if (json === hoSoDaGui) return;
    const now = performance.now();
    if (duong === 'cf' && tokenHs < 1) return;
    const doiXe = duong === 'cf' && (hoSo.xe ?? null) !== xeDaGui;
    if (now - tHoSo < NS.hoSoCachGiay * 1000 && !doiXe) return;
    if (!kenh.track(hoSo)) return;
    tHoSo = now;
    xeDaGui = hoSo.xe ?? null;
    tokenHs -= 1;
    hoSoDaGui = json;
    thongKe.gui.hoSo++;
  }
  // tt có đổi gì ngoài vị trí (hướng, bước câu, phao, cá) so với lần gửi trước
  const doiTrangThai = (a, b) => !b || a.h !== b.h || a.b !== b.b || a.c !== b.c || a.cm !== b.cm || a.n !== b.n || JSON.stringify(a.p) !== JSON.stringify(b.p);
  let diPhim = false; // đang đi bằng phím: tt chỉ là điểm đón trước, đổi liên tục

  // Nhịp gửi, chỉ trạng thái/hồ sơ mới nhất. Supabase: token bucket theo ngân sách map N². Cloudflare: token bucket bằng giới
  // hạn tt của DO; mỗi lần đổi cách ít nhất ttCachMs (vừa câu được cá thì gửi ngay); đi bằng phím chỉ đổi điểm đón thì viTriCachMs.
  setInterval(() => {
    const now = performance.now();
    const dt = (now - tNhip) / 1000;
    tNhip = now;
    if (duong === 'cf') token = Math.min(T.gioiHan.tt[1], token + T.gioiHan.tt[0] * dt);
    else token = Math.min(NS.donToiDa, token + (tocDo() / 60) * dt);
    tokenHs = Math.min(T.gioiHan.hs[1], tokenHs + T.gioiHan.hs[0] * dt);
    if (ketNoi !== 'truc-tuyen') return;
    guiHoSo();
    if (!tt) return;
    const json = JSON.stringify({ ...tt, o: undefined }); // chỉ đổi chỗ đứng thật (o) thì không gửi lại
    if (json === ttDaGui) return;
    if (duong === 'cf') {
      const cach = ttGap ? 0 : diPhim && !doiTrangThai(tt, ttTruoc) ? T.viTriCachMs : T.ttCachMs;
      if (token < 1 || now - tTt < cach) return;
    } else if (!(token >= 1 || (ttGap && token > -NS.donToiDa))) return;
    if (gui('tt', tt)) {
      token -= 1;
      tTt = now;
      ttTruoc = tt;
      ttDaGui = json;
      ttGap = false;
      thongKe.gui.tt++;
    }
  }, 120);

  // Giữ thành viên map; mất chỗ do rớt mạng lâu thì đăng ký lại.
  setInterval(async () => {
    if (!map || !sb || ketNoi !== 'truc-tuyen') return;
    const { data, error } = await sb.rpc('giu_cho', { p_phien: phien });
    if (!error && data === false) henNoiLai(0);
  }, D.theGioi.giuChoGiay * 1000);

  // Tab ẩn lâu nhả chỗ, hiện lại vào map cũ.
  let henAn = 0;
  let canVaoLai = null;
  document.addEventListener('visibilitychange', () => {
    clearTimeout(henAn);
    if (document.hidden) {
      henAn = setTimeout(() => {
        if (!map) return;
        canVaoLai = { map };
        roiMap();
        datKetNoi('ngoai-tuyen', 'vang');
      }, D.theGioi.roiKhiAnPhut * 60000);
    } else if (canVaoLai) {
      const p = canVaoLai;
      canVaoLai = null;
      vaoMap({ map: p.map }).then((kq) => kq && phat('daNoiLai', kq));
    } else if (muon && ketNoi === 'ngoai-tuyen') henNoiLai(0);
  });
  window.addEventListener('online', () => muon && ketNoi !== 'truc-tuyen' && henNoiLai(0));
  // Đóng tab nhả chỗ bằng keepalive, presence báo người rời map.
  window.addEventListener('pagehide', () => {
    if (!map || !sb || !maTruyCap) return;
    fetch(`${D.mayChu.url}/rest/v1/rpc/roi_map`, {
      method: 'POST', keepalive: true,
      headers: { apikey: D.mayChu.khoa, Authorization: `Bearer ${maTruyCap}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ p_phien: phien }),
    }).catch(() => {});
  });

  return {
    phien,
    khu,
    vaoMap,
    roiMap,
    get ketNoi() { return ketNoi; },
    get map() { return map; },
    soNguoi,
    hoSoCua: (id) => nguoi.get(id)?.hs || null,
    // [phiên, hồ sơ] của mọi người khác đang trong kênh (game đối chiếu với người đang vẽ)
    dsNguoi: () => [...nguoi].map(([id, v]) => [id, v.hs]),
    // gọi hàm Postgres (cá to nhất hôm nay, bạn bè, chặn): đăng nhập ẩn danh trước nếu chưa; { data, error }
    async rpc(ten, thamSo) {
      try {
        await Promise.race([dangNhap(), hetGio(10000, 'đăng nhập quá 10 giây')]);
        return await sb.rpc(ten, thamSo);
      } catch (e) {
        return { data: null, error: { message: e?.message || String(e) } };
      }
    },
    // chèn một dòng vào bảng chỉ ghi (báo cáo): không đọc lại (RLS không cho đọc); { error }
    async chen(bang, dong) {
      try {
        await Promise.race([dangNhap(), hetGio(10000, 'đăng nhập quá 10 giây')]);
        return await sb.from(bang).insert(dong);
      } catch (e) {
        return { error: { message: e?.message || String(e) } };
      }
    },
    // uid người chơi sau khi đăng nhập (khách hoặc tài khoản); null nếu chưa nối được máy chủ
    async layUid() {
      try {
        await Promise.race([dangNhap(), hetGio(10000, 'đăng nhập quá 10 giây')]);
        return nguoiId;
      } catch {
        return null;
      }
    },
    get uid() { return nguoiId; },
    // đọc bảng công khai (nhà riêng): loc { cột: giá trị | [giá trị] }; { data, error }
    async doc(bang, cot, loc = {}) {
      try {
        await Promise.race([dangNhap(), hetGio(10000, 'đăng nhập quá 10 giây')]);
        let q = sb.from(bang).select(cot);
        for (const [c, v] of Object.entries(loc)) q = Array.isArray(v) ? q.in(c, v) : q.eq(c, v);
        return await q;
      } catch (e) {
        return { data: null, error: { message: e?.message || String(e) } };
      }
    },
    // ghi đè dòng của mình (upsert theo khoá chính, RLS chỉ chủ ghi); { error }
    async ghiDe(bang, dong) {
      try {
        await Promise.race([dangNhap(), hetGio(10000, 'đăng nhập quá 10 giây')]);
        return await sb.from(bang).upsert(dong);
      } catch (e) {
        return { error: { message: e?.message || String(e) } };
      }
    },
    // xoá dòng của mình theo loc { cột: giá trị }; { error }
    async xoaDong(bang, loc) {
      try {
        await Promise.race([dangNhap(), hetGio(10000, 'đăng nhập quá 10 giây')]);
        let q = sb.from(bang).delete();
        for (const [c, v] of Object.entries(loc)) q = q.eq(c, v);
        return await q;
      } catch (e) {
        return { error: { message: e?.message || String(e) } };
      }
    },
    // Tin sự kiện trong map (gấp: Supabase được nợ ngân sách); { ok, mang }
    guiSuKien(m) {
      if (hetNganSach()) return { ok: false, ly: 'dong' };
      if (gui('sk', m)) {
        tieu();
        thongKe.gui.sk = (thongKe.gui.sk || 0) + 1;
        return { ok: true, mang: true };
      }
      return { ok: true, mang: false };
    },
    // Tin nhà riêng trên kênh nhà (TV, quyền: nha.js), gấp như tin sự kiện; { ok, mang }
    guiNha(m) {
      if (hetNganSach()) return { ok: false, ly: 'dong' };
      if (gui('nha', m)) {
        tieu();
        thongKe.gui.nha = (thongKe.gui.nha || 0) + 1;
        return { ok: true, mang: true };
      }
      return { ok: true, mang: false };
    },
    // giữ chỗ ngay (khách trong nhà nhận tin chủ đổi quyền): false là đã mất chỗ
    async conCho() {
      if (!map || !sb) return false;
      const { data, error } = await sb.rpc('giu_cho', { p_phien: phien });
      return !!error || data !== false;
    },
    // hồ sơ của mình (presence); đổi thì track lại khi tới lượt
    datHoSo(hs) { hoSo = hs; },
    // trạng thái công khai của mình; gap = true thì gửi ngay/được nợ ngân sách (vừa câu được cá); phim = đang đi bằng phím
    // (tt chỉ là điểm đón trước, gửi thưa hơn)
    datTrangThai(moi, gap = false, phim = false) {
      tt = moi;
      diPhim = phim;
      if (gap) ttGap = true;
    },
    // { ok, ly }: ly là lý do không gửi (để báo người chơi). Kiểm nhanh ở máy (phản hồi ngay), rồi chèn vào tin_chat; máy chủ
    // từ chối (quá nhanh, trùng, mất chỗ) thì báo qua nghe.chatLoi.
    guiChat(chu) {
      const now = performance.now();
      const C = D.chat;
      while (chatGan.length && now - chatGan[0][0] > Math.max(10, C.trungGiay) * 1000) chatGan.shift();
      if (chatGan.length && now - chatGan[chatGan.length - 1][0] < C.cachGiay * 1000) return { ok: false, ly: 'cham' };
      if (chatGan.filter(([t]) => now - t < 10000).length >= C.toiDaMuoiGiay) return { ok: false, ly: 'cham' };
      if (chatGan.some(([t, c]) => c === chu && now - t < C.trungGiay * 1000)) return { ok: false, ly: 'trung' };
      if (hetNganSach()) return { ok: false, ly: 'dong' };
      chatGan.push([now, chu]);
      if (!kenh || !map || ketNoi !== 'truc-tuyen') return { ok: true, mang: false };
      tieu();
      thongKe.gui.chat++;
      sb.from('tin_chat').insert({ phien, ten: hoSo?.ten || null, t: chu }).then(({ error }) => {
        if (!error) return;
        const m = error.message || '';
        ghi(`mạng: chat bị từ chối (${m})`);
        phat('chatLoi', /qua nhanh/.test(m) ? 'cham' : /trung/.test(m) ? 'trung' : /bi khoa/.test(m) ? 'khoa' : 'loi');
      }, () => phat('chatLoi', 'loi'));
      return { ok: true, mang: true };
    },
    // nghe thêm một loại tin từ module khác (loa-xom.js: 'loa'), cùng cách gọi như các móc truyền lúc tạo
    ngheThem(ten, f) { nghe[ten] = f; },
    // loa toàn xóm: con cá Huyền Thoại trở lên vừa câu được (loa-xom.js gọi ngay sau vòng câu thật); máy chủ kiểm và phát cho cả
    // khu. Trả false nếu đang không có phòng (không gửi được); máy chủ từ chối thì chỉ ghi lỗi.
    guiLoa(loai, cm) {
      if (!sb || !map || ketNoi !== 'truc-tuyen') return false;
      thongKe.gui.loa++;
      sb.from('loa_xom').insert({ phien, ten: hoSo?.ten || null, loai, cm }).then(({ error }) => {
        if (error) ghi(`mạng: loa toàn xóm bị từ chối (${error.message})`);
      }, (e) => ghi(`mạng: loa toàn xóm lỗi (${e?.message || e})`));
      return true;
    },
    guiBieuCam(e, toi = null) {
      const now = performance.now();
      if (now - tBieuCam < D.bieuCamCachGiay * 1000) return { ok: false, ly: 'cham' };
      if (hetNganSach()) return { ok: false, ly: 'dong' };
      tBieuCam = now;
      if (gui('bc', toi ? { e, toi } : { e })) {
        tieu();
        thongKe.gui.bc++;
        return { ok: true, mang: true };
      }
      return { ok: true, mang: false };
    },
    // số tin đã gửi, nhận và tốc độ hiện tại (kiểm tra, README)
    thongKe: () => {
      const phut = (performance.now() - thongKe.batDau) / 60000;
      const gui_ = Object.values(thongKe.gui).reduce((a, b) => a + b, 0);
      return { ...JSON.parse(JSON.stringify(thongKe)), duong, phut: Math.round(phut * 100) / 100, guiMoiPhut: Math.round((gui_ / Math.max(phut, 1e-6)) * 10) / 10, tocDoMoiPhut: Math.round(tocDo() * 10) / 10, token: Math.round(token * 100) / 100, soNguoi: soNguoi() };
    },
  };
}
