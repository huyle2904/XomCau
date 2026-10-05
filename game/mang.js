// Một thế giới chung theo map: kênh private 'map:<khu>:<map>' cho presence/trạng thái,
// 'mc:<khu>:<map>' chỉ nhận chat/tin bạn bè máy chủ phát. Không chia phòng hay sức chứa.
// Khách và tài khoản đều dùng JWT role authenticated; RLS kiểm chỗ trong map.
//
// File này chỉ lo đường truyền và giao thức (tin gì, khi nào gửi, giới hạn tốc độ); vẽ người khác, chat, biểu cảm ở
// choi-chung.js. Đổi sang đường truyền khác (ví dụ Cloudflare Durable Objects) thì chỉ sửa file này.
//
// Giao thức: presence giữ hồ sơ/chỗ đứng, tt giữ ý định đi/câu mới nhất, bc biểu cảm, sk điểm thi.
// Chat đi qua tin_chat và trigger máy chủ phát vào mc:, không tin phiên do máy gửi tự nhận.
// Loa toàn xóm gửi loài/cỡ/map qua loa:<khu>, không có số phòng.
// Nhà riêng (nha.js) là một "map" chung id 'nha-<uid chủ>': kênh người chơi 'nha:<khu>:<uid chủ>', vào bằng vao_nha (máy chủ kiểm
// quyền vào nhà, tối đa 8 người), tin `nha` (TV, quyền) trên kênh đó; chat, tin bạn bè vẫn qua 'mc:<khu>:nha-<uid>'.
// Mỗi tin trong map N người tốn N sự kiện: suKienMoiPhutMotMap / N² tin/phút/người.
// Token bucket gộp trạng thái chờ, chat/biểu cảm/cá mới được nợ tối đa donToiDa.

import { dangNhapAnDanh, layMayChu, nghePhien } from './may-chu.js';

const MOI_PHIEN = () => Array.from(crypto.getRandomValues(new Uint8Array(8)), (b) => (b % 36).toString(36)).join('') + Date.now().toString(36).slice(-4);

export function taoMang({ duLieu, khu, nghe = {}, ghi = () => {} }) {
  const D = duLieu;
  const NS = D.nganSach;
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
  let tt = null;
  let ttDaGui = '';
  let ttGap = false;
  let token = NS.donToiDa;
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
  const tocDo = () => {
    const n = Math.max(1, nguoi.size + 1);
    return Math.max(NS.guiToiThieuMoiPhut, Math.min(NS.guiToiDaMoiPhut, NS.suKienMoiPhutMotMap / (n * n)));
  };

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

  // ---------- presence: danh sách người trong map ----------
  function dongBo() {
    if (!kenh) return;
    const st = kenh.presenceState();
    const con = new Set();
    for (const [id, ds] of Object.entries(st)) {
      if (id === phien || !ds?.length) continue;
      const { presence_ref: _, ...hs } = ds[ds.length - 1];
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

  // ---------- kênh map ----------
  async function dongKenh() {
    const k = kenh;
    const mc = kenhMc;
    kenh = null;
    kenhMc = null;
    xoaNguoi();
    if (k) await sb.removeChannel(k).catch(() => {});
    if (mc) await sb.removeChannel(mc).catch(() => {});
  }
  // Kênh máy chủ chỉ nhận: chat đã kiểm và tin bạn bè cho phiên này.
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
  // Loa toàn xóm mở một lần, giữ khi đổi map.
  function moKenhLoa() {
    if (kenhLoa) return;
    const kl = sb.channel(`loa:${khu}`, { config: { private: true } });
    kl.on('broadcast', { event: 'loa' }, ({ payload: m }) => {
      if (!m?.qt && (!m?.i || typeof m.loai !== 'string')) return; // qt: loa admin { qt, t } (trang quản trị)
      thongKe.nhan.loa++;
      phat('loa', m);
    });
    kenhLoa = kl;
    kl.subscribe((st, err) => {
      if (st !== 'SUBSCRIBED') ghi(`mạng: kênh loa ${st}${err ? `: ${err.message}` : ''}`);
    });
  }
  function moKenh(p) {
    return new Promise((xong, loi) => {
      const k = sb.channel(tenKenh(p), { config: { private: true, presence: { key: phien }, broadcast: { self: false, ack: false } } });
      k.on('presence', { event: 'sync' }, () => k === kenh && dongBo());
      k.on('broadcast', { event: 'tt' }, ({ payload: m }) => {
        if (k !== kenh || !m?.i || m.i === phien) return;
        thongKe.nhan.tt++;
        if (nguoi.has(m.i)) phat('trangThai', m.i, m);
        else ttCho.set(m.i, m);
      });
      k.on('broadcast', { event: 'bc' }, ({ payload: m }) => {
        if (k !== kenh || !m?.i || m.i === phien || typeof m.e !== 'string') return;
        thongKe.nhan.bc++;
        phat('bieuCam', m.i, m.e, typeof m.toi === 'string' ? m.toi : null);
      });
      // sự kiện theo map (su-kien.js): điểm thi câu { k: 'tc', v (vòng), g (gam), cm, t (lúc câu, giờ chung) }
      k.on('broadcast', { event: 'sk' }, ({ payload: m }) => {
        if (k !== kenh || !m?.i || m.i === phien || typeof m.k !== 'string') return;
        thongKe.nhan.sk = (thongKe.nhan.sk || 0) + 1;
        phat('suKien', m.i, m);
      });
      // nhà riêng (nha.js): { k: 'tv', video, batDau } chủ đổi video; { k: 'quyen', q } chủ đổi quyền vào nhà
      k.on('broadcast', { event: 'nha' }, ({ payload: m }) => {
        if (k !== kenh || !m?.i || m.i === phien || typeof m.k !== 'string') return;
        thongKe.nhan.nha = (thongKe.nhan.nha || 0) + 1;
        phat('nha', m.i, m);
      });
      kenh = k;
      moKenhMc(p);
      let daVao = false;
      k.subscribe((st, err) => {
        if (k !== kenh) return;
        if (st === 'SUBSCRIBED') {
          lanThu = 0;
          datKetNoi('truc-tuyen');
          hoSoDaGui = '';
          tHoSo = -1e9;
          ttDaGui = '';
          guiHoSo();
          dongBo();
          if (!daVao) {
            daVao = true;
            xong();
          }
          return;
        }
        // lỗi quyền (chỗ đã hết hạn) hoặc mạng: supabase-js tự vào lại khi có mạng; lỗi quyền thì xếp lại chỗ
        ghi(`mạng: kênh ${st}${err ? `: ${err.message}` : ''}`);
        if (ketNoi === 'truc-tuyen') {
          datKetNoi('ngoai-tuyen', 'mat-ket-noi');
          xoaNguoi();
        }
        if (/permission|unauthori/i.test(err?.message || '')) henNoiLai(1000);
        if (!daVao) {
          daVao = true;
          loi(err || new Error(st));
        }
      });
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
    kenh.send({ type: 'broadcast', event, payload: { ...payload, i: phien } }).catch(() => {});
    return true;
  }
  function guiHoSo() {
    if (!hoSo || !kenh || ketNoi !== 'truc-tuyen') return;
    const json = JSON.stringify(hoSo);
    if (json === hoSoDaGui) return;
    const now = performance.now();
    if (now - tHoSo < NS.hoSoCachGiay * 1000) return;
    tHoSo = now;
    hoSoDaGui = json;
    thongKe.gui.hoSo++;
    kenh.track(hoSo).catch(() => {});
  }

  // Nhịp gửi theo ngân sách map, chỉ trạng thái/hồ sơ mới nhất.
  setInterval(() => {
    const now = performance.now();
    token = Math.min(NS.donToiDa, token + (tocDo() / 60) * ((now - tNhip) / 1000));
    tNhip = now;
    if (ketNoi !== 'truc-tuyen') return;
    guiHoSo();
    if (!tt) return;
    const json = JSON.stringify(tt);
    if (json === ttDaGui) return;
    if (token >= 1 || (ttGap && token > -NS.donToiDa)) {
      if (gui('tt', tt)) {
        token -= 1;
        ttDaGui = json;
        ttGap = false;
        thongKe.gui.tt++;
      }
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
    // Tin sự kiện trong map (gấp: được nợ ngân sách); { ok, mang }
    guiSuKien(m) {
      if (ketNoi === 'truc-tuyen' && token <= -NS.donToiDa) return { ok: false, ly: 'dong' };
      if (gui('sk', m)) {
        token -= 1;
        thongKe.gui.sk = (thongKe.gui.sk || 0) + 1;
        return { ok: true, mang: true };
      }
      return { ok: true, mang: false };
    },
    // Tin nhà riêng trên kênh nhà (TV, quyền: nha.js), gấp như tin sự kiện; { ok, mang }
    guiNha(m) {
      if (ketNoi === 'truc-tuyen' && token <= -NS.donToiDa) return { ok: false, ly: 'dong' };
      if (gui('nha', m)) {
        token -= 1;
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
    // trạng thái công khai của mình; gap = true thì được nợ ngân sách (vừa câu được cá)
    datTrangThai(moi, gap = false) {
      tt = moi;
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
      if (ketNoi === 'truc-tuyen' && token <= -NS.donToiDa) return { ok: false, ly: 'dong' };
      chatGan.push([now, chu]);
      if (!kenh || !map || ketNoi !== 'truc-tuyen') return { ok: true, mang: false };
      token -= 1;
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
      if (ketNoi === 'truc-tuyen' && token <= -NS.donToiDa) return { ok: false, ly: 'dong' };
      tBieuCam = now;
      if (gui('bc', toi ? { e, toi } : { e })) {
        token -= 1;
        thongKe.gui.bc++;
        return { ok: true, mang: true };
      }
      return { ok: true, mang: false };
    },
    // số tin đã gửi, nhận và tốc độ hiện tại (kiểm tra, README)
    thongKe: () => {
      const phut = (performance.now() - thongKe.batDau) / 60000;
      const gui_ = Object.values(thongKe.gui).reduce((a, b) => a + b, 0);
      return { ...JSON.parse(JSON.stringify(thongKe)), phut: Math.round(phut * 100) / 100, guiMoiPhut: Math.round((gui_ / Math.max(phut, 1e-6)) * 10) / 10, tocDoMoiPhut: Math.round(tocDo() * 10) / 10, token: Math.round(token * 100) / 100, soNguoi: soNguoi() };
    },
  };
}
