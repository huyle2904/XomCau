// Bạn bè và an toàn theo UID: khách đăng ký giữ nguyên UID, đổi máy đăng nhập vẫn giữ quan hệ.
// Kết bạn hai chiều, lời mời, chặn, báo cáo; người trong map gửi phiên lên để máy chủ tra UID.
// Tới chỗ bạn theo map chung (xe nếu khác map), không phòng hay sức chứa.
// Nhà riêng (nha.js): bạn đang ở nhà mình ('nha-<uid bạn>') thì "Tới nhà bạn" (quyền nhà cho phép), đang ở nhà mình thì "Mời qua
// nhà" (máy chủ moi_qua_nha gửi tin kb 'moi-nha' tới mọi tab của bạn, bên kia hiện hộp "Qua nhà").
import { DUONG } from './du-lieu.js';

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const O_TP = ['toc', 'ao', 'quan', 'dep', 'non', 'mat'];
// bộ đồ từ máy chủ (người khác tự ghi): chỉ giữ ô đồ và gương mặt, giá trị là chuỗi
const locTp = (tp) => Object.fromEntries(O_TP.filter((o) => typeof tp?.[o] === 'string').map((o) => [o, tp[o]]));
const icon = (ten, co = 24) => `<img class="px" src="${DUONG.icon}${ten}-${co}.png" data-icon="${ten}" data-co="${co}" alt="">`;

const KQ_KET_BAN = {
  'da-gui': (t) => `Đã gửi lời mời kết bạn tới <b>${t}</b>, chờ bạn ấy đồng ý nha.`,
  'thanh-ban': (t) => `<b>${t}</b> và bạn đã thành bạn bè!`,
  'da-la-ban': (t) => `<b>${t}</b> đã là bạn của bạn rồi.`,
  'dang-chan': (t) => `Bạn đang chặn <b>${t}</b>, bỏ chặn rồi mới kết bạn được.`,
  'qua-nhieu-ban': () => 'Danh sách bạn đã đủ 100 người rồi.',
  'qua-nhieu-loi-moi': () => 'Bạn đang chờ 20 lời mời rồi, đợi mọi người trả lời đã nha.',
  'khong-thay': (t) => `<b>${t}</b> vừa rời map mất rồi.`,
};
const LOI_BAO_CAO = [
  [/da bao cao/, 'Bạn vừa báo cáo người này rồi, người kiểm duyệt sẽ xem nha.'],
  [/qua nhieu/, 'Bạn đã gửi 5 báo cáo trong một giờ rồi, để lát nữa nha.'],
  [/khong thay/, 'Không tìm thấy người này nữa (đã rời map lâu), chưa báo cáo được.'],
];

export function taoBanBe({ choiChung, G, S, canh, diMap, thongBao, khopPixel, nha }) {
  const mang = choiChung.mang; // null khi tắt chơi chung (?mang=0)
  const D = choiChung.duLieu;
  const CF = D.banBe;
  const LY_DO = D.baoCao.lyDo;
  const $ = (s) => document.querySelector(s);
  const tenMap = (id) => (id?.startsWith('nha-') ? 'nhà riêng' : G.VUNG.find((v) => v.id === id)?.ten || id);
  const oNhaMinh = (f) => f.dangChoi && f.map === `nha-${f.ma}`; // bạn đang ở trong nhà của chính bạn ấy
  const quyenNha = new Map(); // uid bạn đang ở nhà -> quyền vào nhà (bảng nha)

  let ban = []; // { ma, ten, tp, cap, dangChoi, map, so, phien, luc }
  let loiMoi = []; // { ma, ten, tp, cap, luc, den }
  let chan = []; // { ma, ten, luc }
  let daTai = false;
  const quanHe = new Map(); // phiên người trong map -> quan hệ với mình
  const ngheDoi = new Set();
  const anhDau = new Map(); // bộ đồ (JSON) -> ảnh đầu nhân vật (data URL)
  function anh(tp) {
    const k = JSON.stringify(tp);
    if (!anhDau.has(k)) {
      try {
        anhDau.set(k, G.anhXem(tp, { cat: 'dau' }).toDataURL());
      } catch {
        anhDau.set(k, '');
      }
    }
    const u = anhDau.get(k);
    return u ? `<img src="${u}" alt="">` : '';
  }
  const luc = (t) => {
    const phut = Math.max(0, Math.round((Date.now() - new Date(t).getTime()) / 60000));
    if (phut < 1) return 'vừa xong';
    if (phut < 60) return `${phut} phút trước`;
    if (phut < 24 * 60) return `${Math.round(phut / 60)} giờ trước`;
    return `${Math.round(phut / 1440)} ngày trước`;
  };
  const trucTuyen = () => !!mang && mang.ketNoi === 'truc-tuyen';

  // ---------- tải danh sách (bạn, lời mời, chặn) ----------
  let dangTai = null;
  let taiLai = false;
  async function taiDs() {
    if (!mang) return false;
    if (dangTai) {
      taiLai = true;
      return dangTai;
    }
    dangTai = (async () => {
      const [a, b, c] = await Promise.all([mang.rpc('ds_ban', { p_khu: mang.khu }), mang.rpc('ds_loi_moi'), mang.rpc('ds_chan')]);
      if (a.error || b.error || c.error) return false;
      const dangChoiTruoc = new Set(ban.filter((f) => f.dangChoi).map((f) => f.ma));
      const banTruoc = new Set(ban.map((f) => f.ma));
      ban = a.data.map((r) => ({ ma: r.ma, ten: r.ten, tp: locTp(r.tp), cap: r.cap, dangChoi: r.dang_choi, map: r.map, phien: r.phien, luc: r.luc }));
      // quyền vào nhà của bạn đang ở nhà (Tới nhà bạn chỉ hiện khi cho phép)
      const oNha = ban.filter(oNhaMinh).map((f) => f.ma);
      quyenNha.clear();
      if (oNha.length) {
        const q = await mang.doc('nha', 'uid,quyen', { uid: oNha });
        for (const r of q.data || []) quyenNha.set(r.uid, r.quyen);
      }
      loiMoi = b.data.map((r) => ({ ma: r.ma, ten: r.ten, tp: locTp(r.tp), cap: r.cap, luc: r.luc, den: r.den }));
      chan = c.data.map((r) => ({ ma: r.ma, ten: r.ten, luc: r.luc }));
      if (daTai) {
        for (const f of ban) {
          if (!banTruoc.has(f.ma)) thongBao(`<b>${esc(f.ten)}</b> và bạn đã thành bạn bè!`);
          else if (f.dangChoi && !dangChoiTruoc.has(f.ma)) G.themTin('heThong', `Bạn <b>${esc(f.ten)}</b> vừa vào câu ở <b>${tenMap(f.map)}</b>.`);
        }
        // bạn mới hoặc vừa mất bạn (bị huỷ, bị chặn ở máy kia): hỏi lại quan hệ để thẻ người hiện đúng nút Kết bạn
        if (ban.length !== banTruoc.size || ban.some((f) => !banTruoc.has(f.ma))) taiQuanHe();
      }
      daTai = true;
      datChip();
      veLaiMan();
      for (const f of ngheDoi) f();
      return true;
    })().finally(() => {
      dangTai = null;
      if (taiLai) {
        taiLai = false;
        taiDs();
      }
    });
    return dangTai;
  }

  // Tải quan hệ khi người trong map đổi hoặc sau kết bạn/chặn.
  let dangQh = false;
  let laiQh = false;
  async function taiQuanHe() {
    if (!trucTuyen()) {
      quanHe.clear();
      return;
    }
    if (dangQh) {
      laiQh = true;
      return;
    }
    dangQh = true;
    try {
      const ids = choiChung.nguoiThat().map((n) => n.id);
      if (!ids.length) quanHe.clear();
      else {
        const { data, error } = await mang.rpc('quan_he', { p_phien: ids });
        if (!error) {
          quanHe.clear();
          for (const r of data) quanHe.set(r.phien, { ban: r.ban, chan: r.chan, moiDen: r.moi_den, moiDi: r.moi_di });
        }
      }
      choiChung.veLaiThe();
    } finally {
      dangQh = false;
      if (laiQh) {
        laiQh = false;
        taiQuanHe();
      }
    }
  }

  // ---------- nhịp hồ sơ và danh sách theo map ----------
  let khoaNguoi = '';
  let hoSoDaGhi = '';
  let tTai = -1e9;
  setInterval(() => {
    datChip();
    if (!trucTuyen() || !choiChung.daVao()) return;
    const khoa = `${mang.map}:${choiChung.nguoiThat().map((n) => n.id).sort().join(',')}`;
    if (khoa !== khoaNguoi) {
      khoaNguoi = khoa;
      taiQuanHe();
    }
    // tên, bộ đồ, cấp cho danh sách bạn của người khác
    const hs = JSON.stringify([S.ten, locTp(S.trangPhuc), S.cap]);
    if (hs !== hoSoDaGhi) {
      hoSoDaGhi = hs;
      mang.rpc('dat_ho_so', { p_ten: S.ten, p_tp: locTp(S.trangPhuc), p_cap: S.cap }).then(({ error }) => { if (error) hoSoDaGhi = ''; });
    }
    const now = performance.now();
    if (now - tTai > (G.dangMo() === 'ban-be' ? CF.taiLaiKhiMoGiay : CF.taiLaiGiay) * 1000) {
      tTai = now;
      taiDs();
    }
  }, 1000);

  // ---------- tin máy chủ cho phiên này ----------
  async function nhanTin(m) {
    if (m.loai === 'moi-nha') return moiQuaNha(m);
    await taiDs();
    taiQuanHe();
    if (m.loai === 'moi') {
      const f = loiMoi.find((x) => x.den);
      if (f) hoi(f);
    }
  }
  // bạn mời qua nhà: hộp hỏi "Qua nhà" / "Để sau" (cài đặt "Ai được rủ câu chung" là Không ai, hoặc đang chặn người mời, thì bỏ qua)
  function moiQuaNha(m) {
    if (!hoiEl || typeof m.chu !== 'string' || S.caiDat.loiMoi === 'khong' || chan.some((c) => c.ma === m.chu)) return;
    if (canh.T.M?.idMang === `nha-${m.chu}`) return; // đang ở nhà người mời rồi
    const f = ban.find((x) => x.ma === m.chu);
    const ten = f?.ten || (typeof m.ten === 'string' ? m.ten.slice(0, 24) : 'Bạn câu');
    hoiMa = null;
    hoiNha = { chu: m.chu, ten };
    hoiEl.innerHTML = `<span class="o-anh">${f ? anh(f.tp) : ''}</span><span class="tt"><b>${esc(ten)}</b><small>mời bạn qua nhà chơi</small></span>
      <button class="chip bat" data-hoi="qua-nha">Qua nhà</button><button class="chip" data-hoi="de-sau">Để sau</button>`;
    hoiEl.hidden = false;
    khopPixel(hoiEl);
    clearTimeout(henHoi);
    henHoi = setTimeout(() => { hoiEl.hidden = true; }, CF.hoiGiay * 1000);
  }

  // hộp hỏi khi có lời mời mới: Đồng ý, Để sau (lời mời vẫn chờ trong bảng Bạn bè)
  const hoiEl = $('#hoi-ket-ban');
  let hoiMa = null;
  let hoiNha = null; // { chu, ten }: lời mời qua nhà đang hỏi
  let henHoi = 0;
  function hoi(f) {
    if (!hoiEl) return;
    hoiMa = f.ma;
    hoiNha = null;
    hoiEl.innerHTML = `<span class="o-anh">${anh(f.tp)}</span><span class="tt"><b>${esc(f.ten)}</b><small>muốn kết bạn với bạn</small></span>
      <button class="chip bat" data-hoi="dong-y">Đồng ý</button><button class="chip" data-hoi="de-sau">Để sau</button>`;
    hoiEl.hidden = false;
    khopPixel(hoiEl);
    clearTimeout(henHoi);
    henHoi = setTimeout(() => { hoiEl.hidden = true; }, CF.hoiGiay * 1000);
  }
  hoiEl?.addEventListener('click', (e) => {
    const b = e.target.closest('[data-hoi]');
    if (!b) return;
    hoiEl.hidden = true;
    if (b.dataset.hoi === 'dong-y' && hoiMa) traLoi(hoiMa, true);
    if (b.dataset.hoi === 'qua-nha' && hoiNha) {
      G.dong();
      nha?.denNhaBan(hoiNha);
    }
  });

  async function traLoi(ma, dongY) {
    const f = loiMoi.find((x) => x.ma === ma);
    const { data, error } = await mang.rpc('tra_loi_ket_ban', { p_ma: ma, p_dong_y: dongY });
    if (error) return thongBao('Chưa trả lời được, thử lại sau nha.');
    if (data === 'tu-choi') thongBao(`Đã từ chối lời mời của <b>${esc(f?.ten || 'bạn ấy')}</b>.`);
    else if (data === 'het') thongBao('Lời mời này không còn nữa.');
    else if (data === 'qua-nhieu-ban') thongBao(KQ_KET_BAN['qua-nhieu-ban']());
    // thành bạn: taiDs báo "đã thành bạn bè"
    await taiDs();
    taiQuanHe();
  }

  // ---------- thẻ người (choi-chung.js moThe): hàng nút Kết bạn, Chặn, Báo cáo ----------
  function nutThe(q) {
    if (!trucTuyen()) return '';
    const r = quanHe.get(q.phien) || {};
    let kb;
    if (r.chan) kb = '<span class="chip-thong-tin">Đang chặn</span>';
    else if (r.ban) kb = `<span class="chip-thong-tin">${icon('bc-tim')}Bạn bè</span>`;
    else if (r.moiDen) kb = '<button class="chip bat" data-bb="ket-ban">Đồng ý kết bạn</button>';
    else if (r.moiDi) kb = '<button class="chip" disabled>Đã mời kết bạn</button>';
    else kb = '<button class="chip bat" data-bb="ket-ban">Kết bạn</button>';
    return `<div class="hang-nut-the">${kb}<button class="chip" data-bb="${r.chan ? 'bo-chan' : 'chan'}">${r.chan ? 'Bỏ chặn' : 'Chặn'}</button><button class="chip" data-bb="bao-cao">Báo cáo</button></div>`;
  }
  function bamThe(e, q) {
    const b = e.target.closest('[data-bb]');
    if (!b) return false;
    if (b.disabled) return true;
    const viec = b.dataset.bb;
    if (viec === 'ket-ban') ketBan(q);
    else if (viec === 'chan') chanNguoi(q);
    else if (viec === 'bo-chan') boChanPhien(q);
    else if (viec === 'bao-cao') {
      choiChung.dongThe();
      G.mo('bao-cao', { phien: q.phien, ten: q.hs.ten, ly: null, chan: true });
    }
    return true;
  }
  const doiQuanHe = (phien, moi) => {
    quanHe.set(phien, { ban: false, chan: false, moiDen: false, moiDi: false, ...quanHe.get(phien), ...moi });
    choiChung.veLaiThe();
  };
  async function ketBan(q) {
    const ten = esc(q.hs.ten);
    const { data, error } = await mang.rpc('gui_ket_ban', { p_phien: q.phien });
    if (error) return thongBao('Chưa gửi được lời mời, thử lại sau nha.');
    thongBao((KQ_KET_BAN[data] || KQ_KET_BAN['da-gui'])(ten));
    if (data === 'da-gui') doiQuanHe(q.phien, { moiDi: true });
    if (data === 'thanh-ban' || data === 'da-la-ban') doiQuanHe(q.phien, { ban: true, moiDen: false });
    await taiDs();
    taiQuanHe();
  }
  async function chanNguoi(q) {
    const { data, error } = await mang.rpc('chan_nguoi', { p_phien: q.phien, p_ten: q.hs.ten });
    if (error) return thongBao(/qua nhieu/.test(error.message) ? 'Danh sách chặn đã đủ 200 người rồi.' : 'Chưa chặn được, thử lại sau nha.');
    if (!data) return thongBao(`<b>${esc(q.hs.ten)}</b> vừa rời map mất rồi.`);
    doiQuanHe(q.phien, { chan: true, ban: false, moiDen: false, moiDi: false });
    thongBao(`Đã chặn <b>${esc(q.hs.ten)}</b>: bạn không thấy chat, bóng nói, biểu cảm của người này nữa. Bỏ chặn trong bảng <b>Bạn bè</b>.`);
    taiDs();
  }
  async function boChanPhien(q) {
    const { error } = await mang.rpc('bo_chan_phien', { p_phien: q.phien });
    if (error) return thongBao('Chưa bỏ chặn được, thử lại sau nha.');
    doiQuanHe(q.phien, { chan: false });
    thongBao(`Đã bỏ chặn <b>${esc(q.hs.ten)}</b>.`);
    taiDs();
  }

  // ---------- màn Báo cáo ----------
  function veBaoCao(t) {
    const ten = esc(t.ten);
    return G.hop({
      lop: 'bao-cao', rong: 600, tieuDe: 'Báo cáo', icon: 'loa-phuong',
      phu: `Báo cáo <b>${ten}</b> cho người kiểm duyệt`,
      than: `<p class="giai-thich">Chọn lý do. Máy chủ ghi kèm vài câu chat gần nhất trong map để người kiểm duyệt xem; <b>${ten}</b> không biết ai báo cáo.</p>
        <div class="hang-chip ly-do">${LY_DO.map((l) => `<button class="chip ${t.ly === l.id ? 'bat' : ''}" data-lam="bc-ly" data-ly="${l.id}">${l.ten}</button>`).join('')}</div>
        <button class="chon-chan ${t.chan ? 'bat' : ''}" data-lam="bc-chan"><span class="o-chon">${t.chan ? '✓' : ''}</span><span>Chặn luôn <b>${ten}</b> (không thấy chat, biểu cảm nữa)</span></button>`,
      chan: `<span class="phu">Chỉ người kiểm duyệt đọc được báo cáo.</span><div class="day-phai"><button class="nut-phu" data-dong>Thôi</button><button class="nut-chinh" data-lam="bc-gui" ${t.ly ? '' : 'disabled'}>Gửi báo cáo</button></div>`,
    });
  }
  async function guiBaoCao(t) {
    if (!t.ly || !mang) return;
    const { error } = await mang.chen('bao_cao', { phien: t.phien, ly_do: t.ly, ten_bi_bao: t.ten });
    if (error) {
      const loi = LOI_BAO_CAO.find(([m]) => m.test(error.message || ''));
      G.dong();
      return thongBao(loi ? loi[1] : 'Chưa gửi được báo cáo, thử lại sau nha.');
    }
    G.dong();
    if (t.chan) {
      const { data } = await mang.rpc('chan_nguoi', { p_phien: t.phien, p_ten: t.ten });
      if (data) doiQuanHe(t.phien, { chan: true, ban: false, moiDen: false, moiDi: false });
      thongBao(`Đã gửi báo cáo${data ? ` và chặn <b>${esc(t.ten)}</b>` : ''}. Cảm ơn bạn đã giúp xóm câu an toàn!`);
      taiDs();
    } else thongBao('Đã gửi báo cáo. Cảm ơn bạn đã giúp xóm câu an toàn!');
  }
  G.themMan('bao-cao', 'Báo cáo', veBaoCao, {
    'bc-ly': (el, t) => G.mo('bao-cao', { ...t, ly: el.dataset.ly }),
    'bc-chan': (el, t) => G.mo('bao-cao', { ...t, chan: !t.chan }),
    'bc-gui': (el, t) => guiBaoCao(t),
  });

  // ---------- màn Bạn bè ----------
  let thamBan = {};
  let daVe = '';
  const cungMap = (f) => f.dangChoi && f.map === mang?.map;
  function dongBan(f, huy) {
    const noi = !f.dangChoi ? `Vắng · ${luc(f.luc)}` : oNhaMinh(f) ? 'Đang ở nhà' : f.map?.startsWith('nha-') ? 'Đang chơi ở nhà bạn bè' : `Đang câu ở ${tenMap(f.map)}`;
    // đi nhanh (cả "Tới chỗ bạn") chỉ tới map đã tới, để giữ khám phá (thiết kế mục 2.3, mục 5)
    const chuaToi = f.dangChoi && !f.map?.startsWith('nha-') && !S.mapDaDen.has(f.map);
    let nut = !f.dangChoi ? '' : cungMap(f) ? '<span class="chip-thong-tin">Cùng chỗ</span>'
      : oNhaMinh(f) ? (quyenNha.get(f.ma) === 'khoa' ? '<span class="chip-thong-tin">Nhà khoá cửa</span>' : `<button class="nut-chinh nho" data-lam="bb-toi-nha" data-ma="${f.ma}">Tới nhà bạn</button>`)
        : f.map?.startsWith('nha-') ? ''
          : chuaToi ? `<span class="chip-thong-tin" data-chu-thich="Tự đi tới ${tenMap(f.map)} một lần (xe buýt ở bến) rồi mới đi nhanh được">Chưa tới map này</span>`
            : `<button class="nut-chinh nho" data-lam="bb-toi" data-ma="${f.ma}">Tới chỗ bạn</button>`;
    // đang ở nhà mình: mời bạn đang chơi (không cùng nhà) qua nhà
    if (f.dangChoi && !cungMap(f) && nha?.dangO()?.laChu) nut += `<button class="nut-chinh nho" data-lam="bb-moi-nha" data-ma="${f.ma}">Mời qua nhà</button>`;
    return `<div class="dong-hang ${f.dangChoi ? 'bat' : 'vang'}"><span class="khung-nho">${anh(f.tp)}</span>
      <span><b>${esc(f.ten)}</b><small>Cấp ${f.cap} · ${noi}</small></span><span class="hang-nut-bb">${nut}</span>
      <button class="chip ${huy ? 'xac-nhan' : ''}" data-lam="bb-huy" data-ma="${f.ma}">${huy ? 'Bấm lần nữa để huỷ' : 'Huỷ kết bạn'}</button></div>`;
  }
  function veBanBe(t) {
    thamBan = t;
    const tab = t.tab || 'ban';
    const den = loiMoi.filter((x) => x.den);
    const di = loiMoi.filter((x) => !x.den);
    const dangChoi = ban.filter((f) => f.dangChoi).length;
    const tabs = [['ban', `Bạn bè (${ban.length})`], ['loi-moi', `Lời mời${den.length ? ` (${den.length})` : ''}`], ['chan', `Đã chặn (${chan.length})`]]
      .map(([id, ten]) => `<button class="chip ${id === tab ? 'bat' : ''}" data-tab="${id}">${ten}</button>`).join('');
    let than;
    if (!mang) than = '<p class="trong">Đang tắt chơi chung, chưa xem được bạn bè.</p>';
    else if (!daTai) than = '<p class="trong">Đang tải danh sách bạn...</p>';
    else if (tab === 'loi-moi') {
      const dong = [
        ...den.map((f) => `<div class="dong-hang bat"><span class="khung-nho">${anh(f.tp)}</span><span><b>${esc(f.ten)}</b><small>Cấp ${f.cap} · mời bạn ${luc(f.luc)}</small></span>
          <button class="nut-chinh nho" data-lam="bb-dong-y" data-ma="${f.ma}">Đồng ý</button><button class="chip" data-lam="bb-tu-choi" data-ma="${f.ma}">Từ chối</button></div>`),
        ...di.map((f) => `<div class="dong-hang vang"><span class="khung-nho">${anh(f.tp)}</span><span><b>${esc(f.ten)}</b><small>Bạn đã mời ${luc(f.luc)} · chờ đồng ý</small></span></div>`),
      ];
      than = dong.length ? `<div class="ds-ban">${dong.join('')}</div>` : '<p class="trong">Chưa có lời mời nào.</p>';
    } else if (tab === 'chan') {
      than = chan.length
        ? `<div class="ds-ban">${chan.map((f) => `<div class="dong-hang vang"><span class="khung-nho trong"></span><span><b>${esc(f.ten)}</b><small>Chặn ${luc(f.luc)} · không thấy chat, biểu cảm của người này</small></span><button class="chip" data-lam="bb-bo-chan" data-ma="${f.ma}">Bỏ chặn</button></div>`).join('')}</div>`
        : '<p class="trong">Chưa chặn ai. Bấm vào người chơi khác rồi chọn <b>Chặn</b> nếu họ làm phiền bạn.</p>';
    } else {
      than = ban.length
        ? `<div class="ds-ban">${ban.map((f) => dongBan(f, t.huy === f.ma)).join('')}</div>`
        : '<p class="trong">Chưa có bạn nào. Bấm vào người chơi khác trong map rồi chọn <b>Kết bạn</b> nha.</p>';
    }
    return G.hop({
      lop: 'ban-be', rong: 780, tieuDe: 'Bạn bè', icon: 'bc-vay-tay',
      phu: mang && daTai ? `Đang chơi <b>${dangChoi}</b> · tổng <b>${ban.length}</b> bạn` : '',
      tab: tabs,
      than,
      chan: '<span class="phu">Bạn bè, người đã chặn lưu trên máy chủ theo người chơi. Chơi khách thì đăng ký trong <b>Cài đặt</b> để giữ khi đổi máy.</span>',
    });
  }
  // vẽ lại khi dữ liệu đổi (đang mở màn Bạn bè)
  function veLaiMan() {
    if (G.dangMo() !== 'ban-be') return;
    const khoa = JSON.stringify([ban, loiMoi, chan, mang?.map, [...quyenNha], !!nha?.dangO()?.laChu]);
    if (khoa === daVe) return;
    daVe = khoa;
    G.mo('ban-be', thamBan);
  }
  function toiChoBan(f) {
    if (!f?.dangChoi) return thongBao(`<b>${esc(f?.ten || 'Bạn ấy')}</b> đang vắng.`);
    if (!G.VUNG_MO.some((v) => v.id === f.map)) return thongBao(`<b>${esc(f.ten)}</b> đang ở map chưa mở.`);
    if (!S.mapDaDen.has(f.map)) return thongBao(`Bạn chưa tới <b>${tenMap(f.map)}</b>: tự đi một lần (xe buýt ở bến) rồi mới đi nhanh tới chỗ bạn được.`);
    if (canh.T.chuyen) return;
    G.dong();
    const kq = choiChung.denMap({ map: f.map, ten: f.ten });
    if (kq === 'xe') {
      diMap(f.map);
      if (!canh.T.chuyen) choiChung.huyDenMap(); // đang hồi đi nhanh: diMap đã báo còn bao lâu
      else thongBao(`Đang đi tới chỗ <b>${esc(f.ten)}</b> ở ${tenMap(f.map)}...`);
    }
  }
  G.themMan('ban-be', 'Bạn bè', veBanBe, {
    'bb-toi': (el) => toiChoBan(ban.find((f) => f.ma === el.dataset.ma)),
    'bb-toi-nha': (el) => {
      const f = ban.find((x) => x.ma === el.dataset.ma);
      if (!f) return;
      G.dong();
      nha?.denNhaBan({ chu: f.ma, ten: f.ten });
    },
    'bb-moi-nha': async (el) => {
      const f = ban.find((x) => x.ma === el.dataset.ma);
      const { data, error } = await mang.rpc('moi_qua_nha', { p_ban: el.dataset.ma });
      if (error) return thongBao('Chưa mời được, thử lại sau nha.');
      const ten = esc(f?.ten || 'bạn ấy');
      thongBao({
        'da-moi': `Đã mời <b>${ten}</b> qua nhà, chờ bạn ấy tới nha.`,
        vang: `<b>${ten}</b> vừa nghỉ chơi mất rồi.`,
        'chua-o-nha': 'Về nhà mình rồi mới mời bạn qua được.',
        cham: `Vừa mời <b>${ten}</b> rồi, chờ chút nha.`,
      }[data] || 'Chưa mời được, thử lại sau nha.');
    },
    'bb-huy': async (el, t) => {
      if (t.huy !== el.dataset.ma) return G.mo('ban-be', { ...t, huy: el.dataset.ma });
      const f = ban.find((x) => x.ma === el.dataset.ma);
      const { error } = await mang.rpc('huy_ban', { p_ma: el.dataset.ma });
      if (error) return thongBao('Chưa huỷ được, thử lại sau nha.');
      thongBao(`Đã huỷ kết bạn với <b>${esc(f?.ten || 'bạn ấy')}</b>.`);
      thamBan = { ...t, huy: null };
      await taiDs();
      taiQuanHe();
    },
    'bb-dong-y': (el) => traLoi(el.dataset.ma, true),
    'bb-tu-choi': (el) => traLoi(el.dataset.ma, false),
    'bb-bo-chan': async (el) => {
      const f = chan.find((x) => x.ma === el.dataset.ma);
      const { error } = await mang.rpc('bo_chan', { p_ma: el.dataset.ma });
      if (error) return thongBao('Chưa bỏ chặn được, thử lại sau nha.');
      thongBao(`Đã bỏ chặn <b>${esc(f?.ten || 'người này')}</b>.`);
      await taiDs();
      taiQuanHe();
    },
  });

  // ---------- chip Bạn bè ----------
  const chip = $('#chip-ban');
  let chipDaVe = '';
  function datChip() {
    if (!chip) return;
    chip.hidden = !mang || !choiChung.daVao();
    if (chip.hidden) return;
    const dangChoi = ban.filter((f) => f.dangChoi).length;
    const den = loiMoi.filter((x) => x.den).length;
    const html = `${icon('bc-vay-tay')}<span class="chu-dai">Bạn bè${dangChoi ? ' ·' : ''}</span>${dangChoi ? `<span class="nhat">${dangChoi}</span>` : ''}${den ? `<span class="cham-do">${den}</span>` : ''}`;
    if (html === chipDaVe) return;
    chipDaVe = html;
    chip.innerHTML = html;
    chip.dataset.chuThich = `Bạn bè: ${dangChoi} bạn đang chơi${den ? `, ${den} lời mời kết bạn` : ''}`;
    khopPixel(chip);
  }
  chip?.addEventListener('click', () => {
    G.mo('ban-be', { tab: loiMoi.some((x) => x.den) ? 'loi-moi' : 'ban' });
    taiDs();
  });

  // ---------- giao diện cho module khác (choi-chung.js, câu cùng bạn, rủ câu chung) ----------
  const api = {
    // Quan hệ của phiên người đang cùng map.
    laBan: (phien) => !!quanHe.get(phien)?.ban,
    biChan: (phien) => !!quanHe.get(phien)?.chan,
    anTin: (phien) => S.caiDat.chatMap === false || api.biChan(phien),
    // bạn bè: { ma, ten, tp, cap, dangChoi, map, phien, luc }
    ds: () => ban.map((f) => ({ ...f })),
    nghe: (f) => {
      ngheDoi.add(f);
      return () => ngheDoi.delete(f);
    },
    taiLai: taiDs,
    nhanTin,
    nutThe,
    bamThe,
  };
  choiChung.ketBanBe(api);
  choiChung.apCaiDat(S.caiDat);
  datChip();
  return api;
}
