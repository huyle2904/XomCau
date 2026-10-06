// Sự kiện theo map (choi-chung/README.md, mục Sự kiện): lịch theo giờ thật chung cho mọi người, hiệu ứng lên cá, chip đếm ngược
// trên HUD, loa phường, Thi câu Hồ Son (bảng 3 người dẫn đầu cả phòng qua kênh phòng, chốt và trao thưởng).
//
// Lịch: sự kiện `suKien` của choi-chung/du-lieu.json bắt đầu ở mọi mốc lechPhut + k x chuKyPhut tính từ 1970 (giờ UTC và giờ Việt
// Nam lệch nguyên giờ nên mốc phút như nhau), kéo dài keoDaiGiay. Mọi máy dùng giờ máy chủ Supabase (hàm gio_may_chu, đo 3 lần
// lấy lần nhanh nhất, bù nửa thời gian đi về), nên đồng hồ máy lệch vẫn cùng lịch; không nối được thì dùng giờ máy.
// Hiệu ứng lên cá: trường `suKien` của loài (sinh-vat/du-lieu.json): `gap` ra gấp N lần, `nhanh` cắn nhanh gấp N lần, `chi`
// chỉ ra trong sự kiện; sự kiện có `vung` thì chỉ khi điểm phao nằm trong một hộp của vùng.
// ?suKien=<id>[:giây] (thử): sự kiện đó lặp mỗi (giây + 30) giây, dài `giây` (mặc định keoDaiGiay), mọi tab cùng tham số cùng lịch.
import { Sprite } from './vendor/pixi-8.21.0.min.js';
import { DUONG } from './du-lieu.js';
import { XUNG_NGUOI, TEN_RIENG } from './ten-nguoi-gia.js';

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const kg = (g) => `${(g / 1000).toFixed(2).replace('.', ',')} kg`;
const mmss = (ms) => {
  const s = Math.max(0, Math.ceil(ms / 1000));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
};

export function taoSuKien(g) {
  const { D, G, S, canh, query } = g;
  const DS = D.suKien || [];
  const theoId = new Map(DS.map((s) => [s.id, s]));
  const $ = (s) => document.querySelector(s);

  // ---------- giờ chung ----------
  let lech = 0; // ms: giờ máy chủ - giờ máy
  let dongBo = 'chua';
  async function dongBoGio() {
    let tot = null;
    for (let i = 0; i < 3; i++) {
      try {
        const t0 = performance.now();
        const r = await fetch(`${D.mayChu.url}/rest/v1/rpc/gio_may_chu`, { method: 'POST', cache: 'no-store', headers: { apikey: D.mayChu.khoa, 'Content-Type': 'application/json' }, body: '{}' });
        if (!r.ok) throw new Error(r.status);
        const ms = Number(await r.json());
        const rtt = performance.now() - t0;
        if (!tot || rtt < tot.rtt) tot = { rtt, lech: ms + rtt / 2 - Date.now() };
      } catch {
        // mất mạng: giữ giờ máy, thử lại sau
      }
    }
    if (tot) {
      lech = tot.lech;
      dongBo = 'xong';
    } else dongBo = 'loi';
    setTimeout(dongBoGio, tot ? 600000 : 60000);
  }
  dongBoGio();
  const bayGio = () => Date.now() + lech;

  // ---------- lịch ----------
  const ep = /^([a-z0-9-]+)(?::(\d+))?$/.exec(query.get('suKien') || '');
  function lich(sk) {
    if (ep && ep[1] === sk.id) {
      const keo = (Number(ep[2]) || sk.keoDaiGiay) * 1000;
      return { chuKy: keo + 30000, keoDai: keo, lech: 0, baoTruoc: 15000 };
    }
    return { chuKy: sk.chuKyPhut * 60000, keoDai: sk.keoDaiGiay * 1000, lech: sk.lechPhut * 60000, baoTruoc: (sk.baoTruocGiay ?? 60) * 1000 };
  }
  // { dang, batDau, ketThuc }: đang diễn ra thì lượt hiện tại, không thì lượt kế tiếp
  function trangThai(sk, t = bayGio()) {
    const L = lich(sk);
    const batDau = Math.floor((t - L.lech) / L.chuKy) * L.chuKy + L.lech;
    if (t < batDau + L.keoDai) return { dang: true, batDau, ketThuc: batDau + L.keoDai };
    return { dang: false, batDau: batDau + L.chuKy, ketThuc: batDau + L.chuKy + L.keoDai };
  }
  const suKienMap = (mapId) => DS.find((s) => s.map === mapId) || null;

  // ---------- hiệu ứng lên cá (choi.js chonCa, cau-ca.js heSoCho) ----------
  const trongVung = (sk, p) => !sk.vung || !p || sk.vung.some((v) => p.x >= v.hop[0] && p.x <= v.hop[2] && p.y >= v.hop[1] && p.y <= v.hop[3]);
  function hieuUng(l, mapId, phao) {
    const s = l.suKien;
    if (!s) return null;
    const sk = theoId.get(s.id);
    const co = !!sk && sk.map === mapId && trangThai(sk).dang && trongVung(sk, phao);
    if (!co) return s.chi && !l.troiRa ? false : null; // troiRa: loài ra nhờ trời đổi (troi-doi.js) dù ngoài giờ sự kiện
    return { heSo: s.gap ?? 1, nhanh: s.nhanh ?? 1 };
  }
  // bỏ loài `chi` ngoài sự kiện, gắn heSo (luat-cau.js chonLoai) cho loài được sự kiện nhân
  function locLoai(mapId, ds, phao) {
    const ra = [];
    for (const l of ds) {
      const h = hieuUng(l, mapId, phao);
      if (h === false) continue;
      ra.push(h && h.heSo !== 1 ? { ...l, heSo: (l.heSo ?? 1) * h.heSo } : l);
    }
    return ra;
  }
  function heSoCho(id, phao) {
    const l = G.loai(id);
    const h = l && canh.T.M ? hieuUng(l, canh.T.M.id, phao) : null;
    return h && h.nhanh > 1 ? 1 / h.nhanh : 1;
  }

  // ---------- chip đếm ngược (cạnh chip phòng), loa, hiệu ứng trên cảnh ----------
  const chip = $('#chip-su-kien');
  chip?.addEventListener('click', () => {
    const sk = suKienMap(canh.T.M?.id);
    if (!sk) return;
    const tt = trangThai(sk);
    g.thongBao(`<b>${sk.ten}</b> · ${sk.moTa}. ${tt.dang ? `Còn <b>${mmss(tt.ketThuc - bayGio())}</b>.` : `Bắt đầu sau <b>${mmss(tt.batDau - bayGio())}</b>.`}`);
  });
  const daBao = new Set(); // `${id}:${batDau}:truoc|bat`
  let tGon = 0;
  function nhip() {
    const M = canh.T.M;
    const sk = M && !canh.T.chuyen ? suKienMap(M.id) : null;
    if (chip) {
      chip.hidden = !sk || !g.daVao();
      // ẩn (đang chuyển map, map không có sự kiện) thì xoá chữ cũ để lúc hiện lại không thấy sự kiện của map trước
      if (chip.hidden && chip._chu) {
        chip._chu = '';
        chip.textContent = '';
      }
      if (!chip.hidden) {
        const tt = trangThai(sk);
        chip.classList.toggle('bat', tt.dang);
        const chu = `<span class="ten">${sk.ten}</span><span class="nhat"> · ${tt.dang ? `còn ${mmss(tt.ketThuc - bayGio())}` : `${mmss(tt.batDau - bayGio())} nữa`}</span>`;
        if (chip._chu !== chu) {
          chip._chu = chu;
          chip.innerHTML = chu;
        }
        chip.dataset.chuThich = `${sk.ten}: ${sk.moTa}`;
      }
    }
    if (!sk || !g.daVao()) return thiNhip(null);
    const tt = trangThai(sk);
    const L = lich(sk);
    const now = bayGio();
    if (!tt.dang && tt.batDau - now <= L.baoTruoc && !daBao.has(`${sk.id}:${tt.batDau}:truoc`)) {
      daBao.add(`${sk.id}:${tt.batDau}:truoc`);
      G.themTin('heThong', sk.loa.baoTruoc);
    }
    if (tt.dang && !daBao.has(`${sk.id}:${tt.batDau}:bat`)) {
      daBao.add(`${sk.id}:${tt.batDau}:bat`);
      if (now - tt.batDau < 10000) {
        G.docLoa(sk.loa.batDau, { map: sk.map });
        g.amThanh?.phat('tin');
        const v = sk.vat && M.vats.find((x) => x.id === sk.vat);
        if (v && sk.tieng) g.chuBay(v.x, v.y - 60 * canh.tl(), `<b>${sk.tieng}</b>`, '');
      } else G.themTin('heThong', `Đang có <b>${sk.ten}</b>, còn ${mmss(tt.ketThuc - now)}: ${sk.moTa}.`);
    }
    // cá kéo về: gợn nước lăn tăn trong vùng sự kiện
    if (tt.dang && sk.vung && now - tGon > 700) {
      tGon = now;
      const v = sk.vung[Math.floor(Math.random() * sk.vung.length)];
      for (let i = 0; i < 6; i++) {
        const x = v.hop[0] + Math.random() * (v.hop[2] - v.hop[0]);
        const y = v.hop[1] + Math.random() * (v.hop[3] - v.hop[1]);
        if (canh.trenNuoc(x, y)) {
          canh.gonNuoc(x, y, 0.6);
          break;
        }
      }
    }
    thiNhip(sk.thi ? sk : null, tt);
  }

  // ---------- Thi câu (sự kiện có `thi`) ----------
  // Người câu giả chốt lúc mở vòng (chỉ khi đang ở map thi); người thật vào giữa vòng vẫn được tính. Không xoá hạng đã hiện.
  // Điểm presence vẫn nhận trong chotGiay; thưởng chỉ cộng cho người chơi theo hạng trên cùng bảng.
  // Kinh tế máy chủ (khu đã bật): xong_cau ghi điểm từ con cá có thật, bảng đọc bang_thi_cau (người câu giả do máy chủ sinh),
  // thưởng qua nhan_thuong_thi (máy chủ xếp hạng, trả một lần); điểm presence và người câu giả trên máy không tính.
  const bang = $('#bang-thi-cau');
  const vong = { sk: null, id: null, duThi: new Set(), diem: new Map(), ketQua: null, hetHien: 0, chot: false, mc: null, tai: 0 };
  const mayChu = () => !!g.kinhTe?.bat;
  let moBangThi = false;
  bang?.setAttribute('role', 'button');
  if (bang) bang.tabIndex = 0;
  const doiBangThi = () => { moBangThi = !moBangThi; };
  bang?.addEventListener('click', doiBangThi);
  bang?.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); doiBangThi(); } });
  const canNang = (sk, cm) => Math.round(sk.thi.canNang.a * cm ** sk.thi.canNang.b);
  const tenCaThi = (sk) => sk.thi.loai.map((id) => (G.loai(id)?.ten || id).toLowerCase()).join(', ');
  const toiDa = (sk) => Math.max(...sk.thi.loai.map((id) => canNang(sk, G.loai(id)?.cm?.[1] || 0)));
  function ghiDiem(khoa, ten, gr, cm, t, la) {
    if (vong.chot || !(khoa.startsWith('that:') || vong.duThi.has(khoa))) return false;
    const cu = vong.diem.get(khoa);
    if (cu && cu.g >= gr) return false;
    vong.diem.set(khoa, { ten, g: gr, cm, t, ...la });
    return true;
  }
  function xep() {
    if (mayChu()) return vong.mc || [];
    return [...vong.diem.values()].sort((a, b) => b.g - a.g || a.t - b.t);
  }
  // tên người câu giả của máy chủ: băm vòng và số thứ tự (37 nguyên tố cùng nhau với 10 x 20 tên) nên mọi máy cùng một tên
  function tenGia(i) {
    const k = (Math.floor(vong.id / 1000) * 7 + i * 37) % (XUNG_NGUOI.length * TEN_RIENG.length);
    return `${XUNG_NGUOI[k % XUNG_NGUOI.length]} ${TEN_RIENG[Math.floor(k / XUNG_NGUOI.length)]}`;
  }
  const tuMayChu = (ds) => ds.map((d) => ({ ten: d.gia != null ? tenGia(d.gia) : d.ten, g: d.g, cm: d.cm, t: d.t, toi: !!d.toi, gia: d.gia != null }));
  // đọc bảng máy chủ của vòng đang xem; sauLenh: chờ lệnh đang xếp (xong_cau vừa gửi) ghi xong rồi mới đọc
  async function taiBang(sauLenh = false) {
    const sk = vong.sk;
    const id = vong.id;
    if (!sk || id === null || vong.chot) return;
    vong.tai = bayGio();
    if (sauLenh) await g.kinhTe.xongHang();
    const kq = await g.kinhTe.doc('bang_thi_cau', { p_khu: g.kinhTe.khu, p_map: sk.map, p_vong: id });
    if (!kq?.ok || kq.vong !== id || vong.id !== id || vong.chot) return;
    vong.mc = tuMayChu(kq.ds || []);
  }
  function thiNhip(sk, tt) {
    if (!bang) return;
    const now = bayGio();
    if (sk && tt.dang && (vong.sk !== sk || vong.id !== tt.batDau)) {
      const M = canh.T.M;
      const duThi = new Set(['toi', ...(M?.id === sk.map ? M.npcs.filter((n) => n.gia).map((n) => `gia:${n.id}`) : [])]);
      Object.assign(vong, { sk, id: tt.batDau, duThi, diem: new Map(), ketQua: null, chot: false, mc: null, tai: 0 });
      moBangThi = false;
    }
    if (vong.sk && !vong.chot && vong.id !== null && now >= vong.id + lich(vong.sk).keoDai + vong.sk.thi.chotGiay * 1000) chot();
    // Giữ bảng trong mấy giây chốt điểm (hết giờ tới lúc có Kết quả) để bảng không chớp tắt.
    const choChot = !!sk && !tt.dang && !vong.chot && vong.id !== null;
    const hien = sk && vong.sk === sk && (tt.dang || choChot || (vong.ketQua && now < vong.hetHien));
    bang.hidden = !hien;
    if (!hien) return;
    if (mayChu() && !vong.chot && now - vong.tai > 4000) taiBang();
    const ds = vong.ketQua || xep();
    const toi = ds.findIndex((d) => d.toi);
    const tapTrung = $('#gui')?.classList.contains('tap-trung');
    const gon = !!tapTrung || (toi < 0 && !moBangThi);
    bang.classList.toggle('thu-gon', gon);
    bang.setAttribute('aria-expanded', String(!gon));
    bang.setAttribute('aria-label', `${sk.ten}: ${gon ? 'mở' : 'thu'} bảng xếp hạng`);
    const dong = ds.slice(0, 3).map((d, i) => `<li class="h${i + 1} ${d.toi ? 'toi' : ''}"><span class="hang">${i + 1}</span><span class="ten">${esc(d.ten)}</span><span class="kg">${kg(d.g)}</span></li>`).join('');
    const [lopDuoi, duoi] = toi >= 3 ? ['toi', `Bạn: hạng ${toi + 1} · ${kg(ds[toi].g)}`] : toi < 0 ? ['goi-y-thi', vong.ketQua ? 'Vòng này bạn chưa có cá thi' : sk.thi.goiY] : [];
    const html = `<div class="dau"><img class="px" src="${DUONG.icon}cup-24.png" data-icon="cup" data-co="24" alt=""><b>${sk.ten}</b><span class="gio">${vong.ketQua ? 'Kết quả' : choChot ? 'Đang chốt' : mmss(tt.ketThuc - now)}</span></div>
      ${dong ? `<ol>${dong}</ol>` : `<p class="trong">Chưa ai câu được ${tenCaThi(sk)}</p>`}${duoi ? `<p class="${lopDuoi}">${duoi}</p>` : ''}`;
    if (bang._html !== html) {
      bang._html = html;
      bang.innerHTML = html;
      g.khopPixel(bang);
    }
  }
  function baoKetQua(sk, ds) {
    if (!ds.length) G.themTin('heThong', `<b>${sk.ten}</b> kết thúc, vòng này chưa ai câu được ${tenCaThi(sk)}.`);
    else G.docLoa(`Kết quả <b>${sk.ten}</b>: ${ds.slice(0, 3).map((d, i) => `${i + 1}. <b>${esc(d.ten)}</b> ${kg(d.g)}`).join(' · ')}`, { map: sk.map });
  }
  function chot() {
    const sk = vong.sk;
    vong.chot = true;
    vong.ketQua = xep();
    vong.hetHien = bayGio() + sk.thi.hienKetQuaGiay * 1000;
    if (mayChu()) return chotMayChu(sk);
    const ds = vong.ketQua;
    baoKetQua(sk, ds);
    const hang = ds.findIndex((d) => d.toi);
    const th = sk.thi.thuong[hang];
    if (hang < 0 || !th || S.thiCau?.daNhan === vong.id) return;
    S.thiCau = { thang: 0, top3: 0, ...S.thiCau, daNhan: vong.id };
    S.thiCau.top3 += 1;
    S.xu += th.xu;
    if (hang === 0) S.thiCau.thang += 1; // danh hiệu theo số lần thắng: danh-hieu.js (loai 'thiCau')
    g.chuHud(`Hạng ${hang + 1} ${sk.ten}: <b>+${th.xu} xu</b>`);
    G.capNhatHud();
    g.amThanh?.phat('duocHiem', { hiem: 'quy' });
    g.luuNgay();
  }
  // máy chủ xếp hạng: có cá thi thì nhận thưởng (trả kèm bảng cuối), không thì chỉ đọc bảng cuối. Đồng hồ lệch làm máy chủ
  // báo chua-chot thì thử lại.
  async function chotMayChu(sk, lan = 0) {
    const id = vong.id;
    const tham = { p_khu: g.kinhTe.khu, p_map: sk.map, p_vong: id };
    const coToi = vong.ketQua.some((d) => d.toi);
    const kq = coToi ? await g.kinhTe.lenh('nhan_thuong_thi', tham, { baoLoi: false }) : await g.kinhTe.doc('bang_thi_cau', tham);
    if (vong.id !== id) return;
    if (kq?.loi === 'chua-chot' && lan < 3) return void setTimeout(() => chotMayChu(sk, lan + 1), 1500);
    const cuoi = coToi ? kq?.bang : kq;
    if (cuoi?.vong === id && Array.isArray(cuoi.ds)) vong.ketQua = tuMayChu(cuoi.ds);
    baoKetQua(sk, vong.ketQua);
    if (!kq?.ok || !coToi || !(kq.xu > 0)) return;
    g.chuHud(`Hạng ${kq.hang} ${sk.ten}: <b>+${kq.xu} xu</b>`);
    g.amThanh?.phat('duocHiem', { hiem: 'quy' });
  }
  // cá thi hợp lệ: đúng map, đúng loài, đúng loại nước, đang trong vòng
  const caThi = (id, cm, nuoc) => {
    const sk = vong.sk;
    if (!sk || !cm || !canh.T.M || canh.T.M.id !== sk.map || !sk.thi.loai.includes(id)) return null;
    if (sk.thi.nuoc && !sk.thi.nuoc.includes(nuoc)) return null;
    const tt = trangThai(sk);
    return tt.dang && tt.batDau === vong.id ? sk : null;
  };
  // người chơi câu được cá (choi.js khiDuoc; nuoc: loại nước chỗ phao)
  function khiToiDuoc(id, cm, nuoc) {
    const sk = caThi(id, cm, nuoc);
    if (!sk) return;
    if (mayChu()) {
      // xong_cau ghi điểm; đọc lại bảng, báo người cùng map tải lại
      const v = vong.id;
      taiBang(true).then(() => {
        const d = vong.id === v && vong.mc?.find((x) => x.toi);
        if (!d || d.cm !== cm) return;
        g.chuHud(`Cá thi: <b>${kg(d.g)}</b> (${cm} cm)`);
        g.guiSuKien?.({ k: 'tc', v });
      });
      return;
    }
    const gr = canNang(sk, cm);
    const t = Math.round(bayGio());
    if (ghiDiem('toi', S.ten, gr, cm, t, { toi: true })) {
      g.guiSuKien?.({ k: 'tc', v: vong.id, g: gr, cm, t });
      g.chuHud(`Cá thi: <b>${kg(gr)}</b> (${cm} cm)`);
    }
  }
  // người câu giả câu được cá (choi.js khiNguoiDuoc; n.nuoc: loại nước chỗ phao của người đó); máy chủ có người câu giả riêng
  function khiNguoiGiaDuoc(n, id, cm) {
    if (mayChu()) return;
    const sk = caThi(id, cm, n.nuoc);
    if (sk) ghiDiem(`gia:${n.id}`, n.ten, canNang(sk, cm), cm, bayGio(), { gia: true });
  }
  // điểm người khác (tin `sk` hoặc presence `tc` = [vòng, g, cm, lúc]); kiểm vòng và trần cân nặng của loài thi. Lúc câu (giờ
  // chung) do máy người đó gửi, nên bằng cân nặng thì mọi máy xếp ai câu trước đứng trên như nhau. Máy chủ giữ điểm: tin chỉ
  // là lời nhắc tải lại bảng.
  function nhanDiem(id, ten, tc) {
    const sk = vong.sk;
    if (!sk || !tc) return;
    const [v, gr, cm, t] = Array.isArray(tc) ? tc : [tc.v, tc.g, tc.cm, tc.t];
    if (mayChu()) {
      if (v === vong.id && !vong.chot && bayGio() - vong.tai > 1500) taiBang();
      return;
    }
    if (v !== vong.id || !Number.isFinite(gr) || gr <= 0 || gr > toiDa(sk) * 1.01) return;
    const luc = Number.isFinite(t) && t >= v && t <= v + lich(sk).keoDai ? t : bayGio();
    ghiDiem(`that:${id}`, ten, Math.round(gr), Math.round(cm) || 0, luc, { that: true });
  }
  const tcToi = () => {
    if (mayChu()) return null;
    const d = vong.diem.get('toi');
    return d && vong.id && !vong.chot ? [vong.id, d.g, d.cm, d.t] : null;
  };

  // ---------- cá nhảy trên thác (sự kiện có `caNhay`: Cá hồi vượt thác ở Đồi Thông Thác Bạc) ----------
  // Trong giờ sự kiện, `caNhay.so` con `caNhay.loai` (ảnh cá trong cảnh, diễn viên mềm lọc mịn như cá giơ tay) lần lượt bật lên
  // từ chân vật `vat` của sự kiện (Thác Bạc) theo đường parabol, đầu theo hướng bay, rồi rơi lại; gợn nước lúc lên và lúc rơi.
  // Mọi cỡ, chỗ tính theo khung và neo của vật nên dựng lại thác không phải sửa code. Ngoài giờ, đang chuyển hay ở map khác thì
  // ẩn (mỗi khung chỉ một phép so), rời map thì huỷ sprite.
  let caNhay = { M: null, ds: [] };
  function boCaNhay() {
    for (const c of caNhay.ds) c.sp.destroy();
    caNhay = { M: null, ds: [] };
  }
  function batNhay(c, v) {
    const [nx] = v.d.neo;
    const [, , w, h] = v.d.khung[0];
    const trai = v.x - nx + w * 0.07, phai = v.x - nx + w * 0.93;
    c.x0 = v.x + (Math.random() - 0.5) * w * 0.66;
    c.y0 = v.y + h * (0.07 + Math.random() * 0.07);
    const huong = c.x0 < v.x - w * 0.06 ? 1 : c.x0 > v.x + w * 0.06 ? -1 : Math.random() < 0.5 ? -1 : 1;
    c.x1 = Math.max(trai, Math.min(phai, c.x0 + huong * w * (0.13 + Math.random() * 0.2)));
    c.h = h * (0.2 + Math.random() * 0.15); // một hai thân cá, sát chân thác nên dải loa trên cùng màn không che
    c.T = 0.75 + Math.random() * 0.3;
    c.t = 0;
    c.nhay = true;
    c.sp.visible = true;
    if (canh.trenNuoc(c.x0, c.y0)) canh.gonNuoc(c.x0, c.y0, 0.5);
  }
  function capNhatCaNhay(dt) {
    const M = canh.T.M;
    if (caNhay.M && caNhay.M !== M) boCaNhay();
    const sk = M && !canh.T.chuyen && g.daVao() ? suKienMap(M.id) : null;
    const cn = sk?.caNhay;
    if (!cn || !trangThai(sk).dang) {
      for (const c of caNhay.ds) if (c.sp.visible) c.sp.visible = false;
      return;
    }
    const v = M.vats.find((x) => x.id === sk.vat);
    if (!v || !canh.rig.ca[cn.loai]) return;
    if (!caNhay.ds.length) {
      const tex = canh.rig.anhCa(cn.loai);
      const k = (canh.rig.ca[cn.loai].rong * canh.tl()) / tex.width;
      caNhay.M = M;
      for (let i = 0; i < cn.so; i++) {
        const sp = new Sprite(tex);
        sp.anchor.set(0.5);
        sp.zIndex = v.y + 30; // trên mặt thác và dải bọt, dưới sương chân thác
        sp.visible = false;
        canh.lopY.addChild(sp);
        caNhay.ds.push({ sp, k, nhay: false, cho: 0.4 + i * 0.9 + Math.random() * 0.6, t: 0, T: 1, x0: 0, y0: 0, x1: 0, h: 0 });
      }
    }
    for (const c of caNhay.ds) {
      if (!c.nhay) {
        c.cho -= dt;
        if (c.cho <= 0) batNhay(c, v);
        continue;
      }
      c.t += dt;
      const p = Math.min(1, c.t / c.T);
      // diễn viên mềm: không làm tròn về ô
      c.sp.position.set(c.x0 + (c.x1 - c.x0) * p, c.y0 - 4 * c.h * p * (1 - p));
      const vx = (c.x1 - c.x0) / c.T;
      const vy = (-4 * c.h * (1 - 2 * p)) / c.T;
      const phai = vx >= 0;
      // ảnh cá quay đầu sang phải: bay sang trái thì xoay nửa vòng và lật dọc để bụng vẫn ở dưới
      c.sp.scale.set(c.k, phai ? c.k : -c.k);
      c.sp.rotation = Math.atan2(vy, phai ? Math.max(0.1, vx) : Math.min(-0.1, vx));
      if (p >= 1) {
        c.nhay = false;
        c.sp.visible = false;
        c.cho = 1.2 + Math.random() * 2.2;
        if (canh.trenNuoc(c.x1, c.y0)) canh.gonNuoc(c.x1, c.y0, 0.7);
      }
    }
  }
  canh.app.ticker.add((tk) => capNhatCaNhay(Math.min(tk.deltaMS / 1000, 0.1)));

  setInterval(nhip, 500);
  return {
    bayGio,
    trangThai: (id, t) => (theoId.has(id) ? { ...trangThai(theoId.get(id), t), lech: Math.round(lech), dongBo } : null),
    locLoai,
    heSoCho,
    khiToiDuoc,
    khiNguoiGiaDuoc,
    nhanDiem,
    tcToi,
    // kiểm tra tự động
    bangThi: () => ({ vong: vong.id, ketQua: vong.ketQua, ds: xep() }),
    caNhay: () => caNhay.ds.map((c) => ({ hien: c.sp.visible, x: c.sp.x, y: c.sp.y, xoay: c.sp.rotation })),
  };
}
