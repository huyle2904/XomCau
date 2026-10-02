// Lớp mạng chơi nhiều người (choi-chung/README.md): đường truyền là Supabase Realtime, mỗi phòng một kênh private
// 'phong:<khu>:<map>:<so>' (người chơi gửi, nhận) và một kênh máy chủ 'mc:<khu>:<map>:<so>' (chỉ nhận: chat, tin bạn bè do
// Postgres phát); người chơi đăng nhập ẩn danh (phiên lưu localStorage) và giữ một chỗ trong bảng cho_ngoi
// (supabase/migrations): hàm vao_phong xếp phòng theo luật thiết kế mục 5, RLS chỉ cho người có chỗ vào kênh.
//
// File này chỉ lo đường truyền và giao thức (tin gì, khi nào gửi, giới hạn tốc độ); vẽ người khác, chat, biểu cảm ở
// choi-chung.js. Đổi sang đường truyền khác (ví dụ Cloudflare Durable Objects) thì chỉ sửa file này.
//
// Giao thức (mọi tin có `i` = phiên người gửi, toạ độ là đơn vị của map, làm tròn):
//   presence (track khi vào phòng và khi hồ sơ đổi, tối đa 1 lần mỗi hoSoCachGiay): tên, danh hiệu, cấp, bộ đồ, cần,
//            cá đẹp nhất, chỗ đứng gần nhất (x, y, hướng) để người vào sau thấy đúng chỗ;
//   tt       trạng thái công khai mới nhất (đích đi tới, hướng, bước câu, điểm phao, con cá vừa câu và số thứ tự);
//            chỉ gửi khi đổi, gộp nhiều lần đổi thành một tin, theo ngân sách tin của phòng;
//   bc       biểu cảm (id), có thể kèm người được vẫy tay.
// Chat không đi kênh phòng: chèn vào bảng tin_chat (trigger kiểm chỗ ngồi, giới hạn tốc độ ở máy chủ) rồi Postgres phát tin
// `chat` { i, t } vào kênh máy chủ, nên `i` là phiên thật của người gửi và client sửa code cũng không xả chat được.
// Kênh máy chủ còn có tin `kb` { toi, loai } (lời mời kết bạn, thành bạn) cho đúng một phiên (ban-be.js).
//
// Ngân sách: mỗi tin gửi trong phòng N người tốn N sự kiện của Supabase (1 gửi + N - 1 nhận), nên mỗi người được gửi
// suKienMoiPhutMotPhong / N² tin mỗi phút (kẹp trong guiToiThieuMoiPhut..guiToiDaMoiPhut), dồn tối đa donToiDa tin.
// Chat, biểu cảm và trạng thái gấp (vừa câu được cá) được nợ tới donToiDa tin; trạng thái thường chờ tới lượt.

const MOI_PHIEN = () => Array.from(crypto.getRandomValues(new Uint8Array(8)), (b) => (b % 36).toString(36)).join('') + Date.now().toString(36).slice(-4);

export function taoMang({ duLieu, khu, nghe = {}, ghi = () => {} }) {
  const D = duLieu;
  const NS = D.nganSach;
  const phien = MOI_PHIEN(); // khoá presence và chỗ ngồi của tab này
  let sb = null;
  let kenh = null;
  let kenhMc = null; // kênh máy chủ của phòng đang ở
  let phong = null; // { map, so }
  let muon = null; // phòng đang muốn ở: { map, so } (giữ khi rớt mạng để vào lại đúng phòng)
  let ketNoi = 'tat'; // 'tat' | 'dang-noi' | 'truc-tuyen' | 'ngoai-tuyen'
  let lanThu = 0;
  let henThu = 0;
  const nguoi = new Map(); // phiên -> hồ sơ (presence) của người khác trong phòng
  const ttCho = new Map(); // phiên -> tt tới trước presence
  let hoSo = null;
  let hoSoDaGui = '';
  let tHoSo = -1e9;
  let tt = null;
  let ttDaGui = '';
  let ttGap = false;
  let token = NS.donToiDa;
  let tNhip = performance.now();
  const thongKe = { gui: { tt: 0, chat: 0, bc: 0, hoSo: 0 }, nhan: { tt: 0, chat: 0, bc: 0, kb: 0 }, batDau: performance.now() };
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
  const tenKenh = (p) => `phong:${khu}:${p.map}:${p.so}`;
  const soNguoi = () => (kenh && ketNoi === 'truc-tuyen' ? nguoi.size + 1 : 0);
  const tocDo = () => {
    const n = Math.max(1, nguoi.size + 1);
    return Math.max(NS.guiToiThieuMoiPhut, Math.min(NS.guiToiDaMoiPhut, NS.suKienMoiPhutMotPhong / (n * n)));
  };

  // ---------- đăng nhập ẩn danh (một lần mỗi trình duyệt; phiên tự làm mới) ----------
  let maTruyCap = null; // access token hiện tại (nhả chỗ bằng fetch keepalive khi đóng tab)
  async function dangNhap() {
    if (!sb) {
      const { createClient } = await import('./vendor/supabase-js-2.117.2.min.js');
      sb = createClient(D.mayChu.url, D.mayChu.khoa, {
        auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: false, storageKey: 'xom-cau:phien-mang' },
        realtime: { worker: true },
      });
      sb.auth.onAuthStateChange((_, s) => { maTruyCap = s?.access_token || null; });
    }
    const { data } = await sb.auth.getSession();
    if (data.session) {
      maTruyCap = data.session.access_token;
      return;
    }
    const { data: d2, error } = await sb.auth.signInAnonymously();
    if (error) throw error;
    maTruyCap = d2.session?.access_token || null;
  }

  // ---------- presence: danh sách người trong phòng ----------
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

  // ---------- kênh phòng ----------
  async function dongKenh() {
    const k = kenh;
    const mc = kenhMc;
    kenh = null;
    kenhMc = null;
    xoaNguoi();
    if (k) await sb.removeChannel(k).catch(() => {});
    if (mc) await sb.removeChannel(mc).catch(() => {});
  }
  // kênh máy chủ: chat (Postgres phát sau khi kiểm), tin bạn bè cho phiên này; vào song song, không chặn việc vào phòng
  function moKenhMc(p) {
    const mc = sb.channel(`mc:${khu}:${p.map}:${p.so}`, { config: { private: true } });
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
    const { data, error } = await sb.rpc('vao_phong', {
      p_phien: phien, p_khu: khu, p_map: p.map, p_muon: p.muon ?? null, p_ban: !!p.ban, p_cu: p.cu ?? null,
      p_suc_chua: D.phong.sucChua, p_cho_mem: D.phong.choMem, p_trong_toi_thieu: D.phong.trongToiThieu,
    });
    if (error) throw error;
    return { so: data[0].so, soCho: data[0].so_nguoi };
  }

  // Vào phòng của map: muon (link mời, chọn trong Bản đồ; ban = link mời của bạn được dùng chỗ mềm), cu (số phòng ở map
  // trước). Trả về { map, so, muon } hoặc null nếu không nối được (game chơi một mình, tự thử lại sau). Các lần vào, rời
  // chạy lần lượt (hàng đợi); lần cũ bị lần mới thay thì bỏ dở.
  let maVao = 0;
  let hang = Promise.resolve();
  const xepHang = (viec) => {
    const lam = hang.then(viec);
    hang = lam.catch(() => {});
    return lam;
  };
  const hetGio = (ms, chu) => new Promise((_, loi) => setTimeout(() => loi(new Error(chu)), ms));
  function vaoPhong(p) {
    const ma = ++maVao;
    muon = { map: p.map, so: p.muon ?? null, ban: !!p.ban, cu: p.cu ?? null };
    clearTimeout(henThu);
    datKetNoi('dang-noi');
    return xepHang(async () => {
      if (ma !== maVao) return null;
      try {
        await Promise.race([dangNhap(), hetGio(10000, 'đăng nhập quá 10 giây')]);
        await dongKenh();
        const cho = await datCho(p);
        if (ma !== maVao) return null;
        phong = { map: p.map, so: cho.so };
        muon = { map: p.map, so: cho.so, ban: false, cu: null };
        await Promise.race([moKenh(phong), hetGio(10000, 'vào kênh quá 10 giây')]);
        return ma === maVao ? { ...phong, muon: p.muon ?? null } : null;
      } catch (e) {
        if (ma !== maVao) return null;
        ghi(`mạng: chưa vào được phòng (${e?.message || e})`);
        datKetNoi('ngoai-tuyen', 'loi');
        phong = null;
        await dongKenh();
        henNoiLai();
        return null;
      }
    });
  }

  // nối lại với độ chờ tăng dần (5, 10, 20, 40, 60 giây); vào lại đúng phòng đang muốn
  function henNoiLai(cho = null) {
    clearTimeout(henThu);
    if (!muon) return;
    const giay = cho ?? Math.min(60000, 5000 * 2 ** Math.min(lanThu, 4));
    lanThu++;
    henThu = setTimeout(async () => {
      if (!muon || document.hidden) return;
      const p = muon;
      const kq = await vaoPhong({ map: p.map, muon: p.so, ban: true });
      if (kq) phat('daNoiLai', kq);
    }, giay);
  }

  function roiPhong() {
    ++maVao;
    muon = null;
    clearTimeout(henThu);
    if (ketNoi !== 'tat') datKetNoi('dang-noi');
    return xepHang(async () => {
      const p = phong;
      phong = null;
      await dongKenh();
      if (p && sb) await sb.rpc('roi_phong', { p_phien: phien }).then(() => {}, () => {});
    });
  }

  async function dsPhong(map) {
    if (!sb) return null;
    const { data, error } = await sb.rpc('ds_phong', { p_khu: khu, p_map: map });
    return error ? null : data.map((r) => ({ so: r.so, soNguoi: r.so_nguoi }));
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

  // nhịp gửi: nạp token theo tốc độ của phòng, gửi trạng thái đang chờ, track hồ sơ đang chờ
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

  // giữ chỗ; chỗ mất (hết hạn khi rớt mạng lâu) thì xếp lại vào đúng phòng
  setInterval(async () => {
    if (!phong || !sb || ketNoi !== 'truc-tuyen') return;
    const { data, error } = await sb.rpc('giu_cho', { p_phien: phien });
    if (!error && data === false) henNoiLai(0);
  }, D.phong.giuChoGiay * 1000);

  // tab ẩn quá roiKhiAnPhut thì nhả chỗ (không giữ chỗ cho người bỏ máy); hiện lại thì vào lại phòng cũ
  let henAn = 0;
  let canVaoLai = null;
  document.addEventListener('visibilitychange', () => {
    clearTimeout(henAn);
    if (document.hidden) {
      henAn = setTimeout(() => {
        if (!phong) return;
        canVaoLai = { ...phong };
        roiPhong();
        datKetNoi('ngoai-tuyen', 'vang');
      }, D.phong.roiKhiAnPhut * 60000);
    } else if (canVaoLai) {
      const p = canVaoLai;
      canVaoLai = null;
      vaoPhong({ map: p.map, muon: p.so, ban: true }).then((kq) => kq && phat('daNoiLai', kq));
    } else if (muon && ketNoi === 'ngoai-tuyen') henNoiLai(0);
  });
  window.addEventListener('online', () => muon && ketNoi !== 'truc-tuyen' && henNoiLai(0));
  // đóng tab: nhả chỗ ngay (fetch keepalive vì trang đang đóng), người khác thấy rời phòng nhờ presence
  window.addEventListener('pagehide', () => {
    if (!phong || !sb || !maTruyCap) return;
    fetch(`${D.mayChu.url}/rest/v1/rpc/roi_phong`, {
      method: 'POST', keepalive: true,
      headers: { apikey: D.mayChu.khoa, Authorization: `Bearer ${maTruyCap}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ p_phien: phien }),
    }).catch(() => {});
  });

  return {
    phien,
    vaoPhong,
    roiPhong,
    dsPhong,
    get ketNoi() { return ketNoi; },
    get phong() { return phong; },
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
    // tin sự kiện cho cả phòng (gấp: được nợ ngân sách như chat); { ok, mang }
    guiSuKien(m) {
      if (ketNoi === 'truc-tuyen' && token <= -NS.donToiDa) return { ok: false, ly: 'dong' };
      if (gui('sk', m)) {
        token -= 1;
        thongKe.gui.sk = (thongKe.gui.sk || 0) + 1;
        return { ok: true, mang: true };
      }
      return { ok: true, mang: false };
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
      if (!kenh || !phong || ketNoi !== 'truc-tuyen') return { ok: true, mang: false };
      token -= 1;
      thongKe.gui.chat++;
      sb.from('tin_chat').insert({ phien, ten: hoSo?.ten || null, t: chu }).then(({ error }) => {
        if (!error) return;
        const m = error.message || '';
        ghi(`mạng: chat bị từ chối (${m})`);
        phat('chatLoi', /qua nhanh/.test(m) ? 'cham' : /trung/.test(m) ? 'trung' : 'loi');
      }, () => phat('chatLoi', 'loi'));
      return { ok: true, mang: true };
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
