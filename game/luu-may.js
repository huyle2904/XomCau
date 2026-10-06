// Lưu tiến trình lên máy chủ (choi-chung/README.md, mục Lưu đám mây và giữ tài khoản).
// Bản lưu của người chơi (đúng nội dung bản lưu localStorage, gui-man.js xuatS) ghi vào bảng ban_luu của Supabase (RLS: chỉ chủ
// đọc, ghi; supabase/migrations/20261002200000_luu_tien_trinh.sql). Máy vẫn lưu localStorage như cũ mỗi 2 giây (choi.js
// luuNgay); bản trên máy chủ ghi thưa: lúc mở game (bản cũ chỉ ở máy thì đẩy lên lần đầu), khi đổi map, khi giỏ vơi (bán cá,
// thả vào bể), mỗi luuMay.moiPhut phút nếu có đổi, khi tab ẩn, khi đóng tab (fetch keepalive); ngoại tuyến thì để lần sau.
//
// Ghi có số phiên bản (ghi_ban_luu): máy nhớ phiên bản và nội dung bản đã đồng bộ lần trước (gốc, localStorage KHOA_MAY); máy
// chủ đã có phiên bản khác (máy khác vừa ghi) thì máy gộp ba chiều (bản máy, bản máy chủ, gốc) rồi ghi lại. Luật gộp (gop):
//   - xu, giây câu: cộng phần đổi của cả hai bên so với gốc (máy + máy chủ - gốc), nên tiêu và kiếm ở hai máy đều giữ;
//   - số đếm (mồi, vật liệu, số con từng loài, bộ đếm danh hiệu): như xu, từng khoá;
//   - giỏ cá, cá trong bể: đếm từng con theo nội dung; con mới câu ở bên nào cũng giữ, con đã bán (hoặc đem ra) ở bên nào thì bỏ;
//   - tập (loài đã mở, đồ, cần, skin, map đã tới, danh hiệu đã có, mồi đã mở): hợp lại;
//   - kỷ lục cm, cấp cần, sức chứa giỏ, bậc bể, việc đã biết: lấy số lớn hơn; đột biến đã gặp: hợp lại;
//   - cấp và kinh nghiệm: lấy bên cấp cao hơn (bằng cấp thì kinh nghiệm cao hơn); người mới: bên đi xa hơn;
//   - việc hôm nay: ngày mới hơn, cùng ngày thì từng việc lấy tiến độ cao hơn, đã nhận thì giữ đã nhận;
//   - thi câu: số lần thắng, top 3 cộng như xu;
//   - nhà riêng: cấp cao hơn, nội thất, TV, quyền vào nhà theo bản mới; kho nội thất hợp (từng món lấy số lớn hơn);
//   - mọi khoá còn lại (tên, đồ đang mặc, cần đang dùng, cài đặt, map, chỗ đứng...): theo bản đổi sau cùng (giờ đổi trên máy).
// Gắn tài khoản ở máy khác (tai-khoan.js) mà máy này đã có tiến trình riêng: gộp với gốc là bản người mới (cộng cả hai tiến
// trình), các khoá "theo bản mới" lấy theo tài khoản; máy chưa có tiến trình thì lấy nguyên bản của tài khoản.
import { coPhienLuu, KHOA_PHIEN, KHOA_TAI_KHOAN, layMayChu, layPhien, nghePhien } from './may-chu.js';
import { DUONG } from './du-lieu.js';

export const KHOA_MAY = 'xom-cau:choi:may'; // { nguoi, phienBan, goc, lucMay, maCho, datLai }

// ---------- luật gộp ----------
const CONG = new Set(['xu', 'giayCau']);
const DEM = new Set(['soMoi', 'vatLieu', 'soCon', 'demDanhHieu']);
const LON = new Set(['kyLuc', 'capCan', 'daBiet']);
const LON1 = new Set(['gioToiDa']);
const RIENG = new Set(['cap', 'kn', 'knMax', 'gio', 'beCa', 'dotBien', 'soCaNhan', 'nguoiMoi', 'viecNgay', 'donHang', 'thiCau', 'thuCung', 'nha', 'khoNoiThat']);
const so = (v) => (Number.isFinite(v) ? v : 0);
const cong3 = (a, b, g) => Math.max(0, so(a) + so(b) - so(g));
const obj = (v) => (v && typeof v === 'object' && !Array.isArray(v) ? v : {});
function dem3(a, b, g) {
  const r = {};
  for (const k of new Set([...Object.keys(obj(a)), ...Object.keys(obj(b))])) r[k] = cong3(obj(a)[k], obj(b)[k], obj(g)[k]);
  return r;
}
function lonNhat(a, b) {
  const r = { ...obj(a) };
  for (const [k, v] of Object.entries(obj(b))) r[k] = Math.max(so(r[k]), so(v));
  return r;
}
// danh sách món (giỏ cá, cá trong bể): mỗi nội dung giữ (bên máy + bên máy chủ - gốc) con, giữ thứ tự bên máy rồi tới con mới bên kia
function nhieu3(a = [], b = [], g = []) {
  const dem = (ds) => {
    const m = new Map();
    for (const x of Array.isArray(ds) ? ds : []) m.set(JSON.stringify(x), (m.get(JSON.stringify(x)) || 0) + 1);
    return m;
  };
  const ma = dem(a), mb = dem(b), mg = dem(g);
  const con = new Map([...new Set([...ma.keys(), ...mb.keys()])].map((k) => [k, Math.max(0, (ma.get(k) || 0) + (mb.get(k) || 0) - (mg.get(k) || 0))]));
  const ra = [];
  for (const x of [...(Array.isArray(a) ? a : []), ...(Array.isArray(b) ? b : [])]) {
    const k = JSON.stringify(x);
    if (con.get(k) > 0) {
      ra.push(x);
      con.set(k, con.get(k) - 1);
    }
  }
  return ra;
}
const hop = (a, b) => [...new Set([...(Array.isArray(a) ? a : []), ...(Array.isArray(b) ? b : [])])];

// a: bản trên máy, b: bản trên máy chủ, g: gốc chung (bản đồng bộ lần trước; chưa có thì bản người mới), tap: các khoá là tập.
// uuTien 'may-chu': các khoá "theo bản mới" lấy theo máy chủ (vừa đăng nhập tài khoản); không thì theo lucA, lucB (giờ đổi).
export function gop(a, b, g, { tap, uuTien = 'moi', lucA = 0, lucB = 0 }) {
  g = obj(g);
  const moi = uuTien === 'may-chu' ? b : lucA >= lucB ? a : b;
  const r = {};
  for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) {
    const x = a[k], y = b[k];
    if (!(k in b)) r[k] = x;
    else if (!(k in a)) r[k] = y;
    else if (tap.has(k)) r[k] = hop(x, y);
    else if (CONG.has(k)) r[k] = cong3(x, y, g[k]);
    else if (DEM.has(k)) r[k] = dem3(x, y, g[k]);
    else if (LON.has(k)) r[k] = lonNhat(x, y);
    else if (LON1.has(k)) r[k] = Math.max(so(x), so(y));
    else if (!RIENG.has(k)) r[k] = moi[k];
  }
  const cao = (so(a.cap) - so(b.cap) || so(a.kn) - so(b.kn)) >= 0 ? a : b;
  Object.assign(r, { cap: cao.cap, kn: cao.kn, knMax: cao.knMax });
  r.gio = nhieu3(a.gio, b.gio, g.gio);
  r.beCa = { ...obj(moi.beCa), bac: Math.max(so(obj(a.beCa).bac), so(obj(b.beCa).bac)), ca: nhieu3(obj(a.beCa).ca, obj(b.beCa).ca, obj(g.beCa).ca) };
  // đột biến đã gặp { loài: [kiểu] }, mốc thưởng sổ cá đã nhận { map: [mốc] }: hợp từng khoá (đã nhận ở đâu thì không nhận lại)
  for (const kh of ['dotBien', 'soCaNhan']) {
    r[kh] = {};
    for (const k of new Set([...Object.keys(obj(a[kh])), ...Object.keys(obj(b[kh]))])) r[kh][k] = hop(obj(a[kh])[k], obj(b[kh])[k]);
  }
  const xa = (n) => [so(obj(n).buoc), so(obj(n).dem)];
  const [pa, pb] = [xa(a.nguoiMoi), xa(b.nguoiMoi)];
  r.nguoiMoi = (pa[0] - pb[0] || pa[1] - pb[1]) >= 0 ? a.nguoiMoi : b.nguoiMoi;
  // chuỗi phụ khe nứt như người mới (bước xa hơn); màn mở đầu đã xem ở bên nào thì giữ (mo-dau.js)
  if ('kheNut' in a || 'kheNut' in b) {
    const [ka, kb] = [xa(a.kheNut), xa(b.kheNut)];
    r.kheNut = (ka[0] - kb[0] || ka[1] - kb[1]) >= 0 ? a.kheNut ?? b.kheNut : b.kheNut;
  }
  if ('buoiDau' in a || 'buoiDau' in b) {
    const [da, db] = [xa(a.buoiDau), xa(b.buoiDau)];
    r.buoiDau = (da[0] - db[0] || da[1] - db[1]) >= 0 ? a.buoiDau ?? b.buoiDau : b.buoiDau;
  }
  if ('moDau' in a || 'moDau' in b) r.moDau = a.moDau || b.moDau || '';
  const va = obj(a.viecNgay), vb = obj(b.viecNgay);
  if ((va.ngay || '') !== (vb.ngay || '')) r.viecNgay = (va.ngay || '') > (vb.ngay || '') ? va : vb;
  else {
    const theoId = new Map((vb.ds || []).map((v) => [v.id, v]));
    r.viecNgay = { ...va, ds: (va.ds || []).map((v) => { const w = theoId.get(v.id); return w ? { ...v, dem: Math.max(so(v.dem), so(w.dem)), nhan: !!(v.nhan || w.nhan) } : v; }) };
  }
  // đơn bà Sáu hôm nay (don-hang.js): ngày mới hơn; cùng ngày thì đơn đã giao ở bên nào cũng là đã giao
  const da = obj(a.donHang), db = obj(b.donHang);
  if ((da.ngay || '') !== (db.ngay || '')) r.donHang = (da.ngay || '') > (db.ngay || '') ? da : db;
  else {
    const theoId = new Map((db.ds || []).map((v) => [v.id, v]));
    r.donHang = { ...da, du: !!(da.du || db.du), ds: (da.ds || []).map((v) => ({ ...v, giao: !!(v.giao || theoId.get(v.id)?.giao) })) };
  }
  const ta = obj(a.thiCau), tb = obj(b.thiCau), tg = obj(g.thiCau);
  r.thiCau = { ...ta, thang: cong3(ta.thang, tb.thang, tg.thang), top3: cong3(ta.top3, tb.top3, tg.top3), daNhan: Math.max(so(ta.daNhan), so(tb.daNhan)) };
  // thú cưng (thu-cung.js): con đã mua ở bên nào cũng giữ, tên bên mới phủ bên kia, giây no lớn hơn, hạt như đồ đếm; con đang
  // dẫn, bộ đếm cá, đồng hồ nết theo bản mới
  const tca = obj(a.thuCung), tcb = obj(b.thuCung), tcm = obj(moi.thuCung);
  const tenCo = (t) => Object.fromEntries(Object.entries(obj(t)).filter(([, v]) => typeof v === 'string' && v));
  r.thuCung = { ...tcm, co: hop(tca.co, tcb.co), ten: { ...tenCo((moi === a ? tcb : tca).ten), ...tenCo(tcm.ten) }, no: lonNhat(tca.no, tcb.no), doAn: cong3(tca.doAn, tcb.doAn, obj(g.thuCung).doAn) };
  // nhà riêng (nha.js): có nhà ở bên nào cũng giữ, cấp cao hơn; nội thất, TV, quyền theo bản mới (bên mới chưa có nhà thì bên kia);
  // kho nội thất hợp từng món (lấy số lớn hơn: món vừa mua ở một máy không mất)
  const na = a.nha && typeof a.nha === 'object' ? a.nha : null, nb = b.nha && typeof b.nha === 'object' ? b.nha : null;
  const nm = (moi === a ? na : nb) || na || nb;
  r.nha = nm ? { ...nm, cap: Math.max(so(na?.cap), so(nb?.cap)) } : null;
  r.khoNoiThat = lonNhat(a.khoNoiThat, b.khoNoiThat);
  for (const k of RIENG) if (!(k in a) && !(k in b)) delete r[k];
  return r;
}

// ---------- đồng bộ ----------
// D: choi-chung/du-lieu.json; G: gui-man.js (xuatS, napS, capNhatHud); S: trạng thái người chơi (đang là người mới khi tạo, để
// biết khoá nào là tập và bản người mới); khoaLuu: khoá localStorage của bản lưu; tat: tắt chơi chung (?mang=0).
export async function taoLuuMay({ G, S, khoaLuu, tat = false }) {
  const D = await fetch(DUONG.choiChung, { cache: 'no-cache' }).then((r) => (r.ok ? r.json() : Promise.reject(new Error(`${r.status} choi-chung`))));
  const CF = D.luuMay;
  const tap = new Set(Object.keys(S).filter((k) => S[k] instanceof Set));
  // khoá kinh tế máy chủ giữ (kinh-te.js boKhoa): không gửi lên ban_luu khi máy chủ đã quyết mọi khu
  let boKhoa = () => [];
  const xuat = () => {
    const du = G.xuatS();
    for (const k of boKhoa()) delete du[k];
    return du;
  };
  // ảnh chụp bản lưu (sao sâu): xuatS trả mảng, đối tượng dùng chung với S, giữ làm gốc thì món thêm sau vào S cũng lọt vào gốc
  const chup = () => JSON.parse(JSON.stringify(xuat()));
  const macDinh = chup(); // bản người mới (S vừa datNguoiMoi)
  const ngu = (ms) => new Promise((ok) => setTimeout(ok, ms));
  const docMeta = () => {
    try {
      return JSON.parse(localStorage.getItem(KHOA_MAY) || 'null') || {};
    } catch {
      return {};
    }
  };
  let meta = docMeta();
  const boMa = (du) => {
    if (!du) return du;
    const { _ma, ...r } = du;
    return r;
  };
  let gocJson = meta.goc ? JSON.stringify(meta.goc) : '';
  function ghiMeta() {
    gocJson = meta.goc ? JSON.stringify(meta.goc) : '';
    try {
      localStorage.setItem(KHOA_MAY, JSON.stringify(meta));
    } catch (e) {
      console.info('[xomCau lưu mây] không ghi được meta:', e?.message || e);
    }
  }
  let sb = null;
  let uid = null;
  let maTruyCap = null;
  let khoa = false; // tab khác vừa đổi người dùng: tab này thôi lưu, tải lại
  let khoaTruoc = false; // khoá trước lúc bắt đầu đổi tài khoản, đăng xuất (huỷ giữa chừng thì trả lại)
  let trangThai = tat ? 'tat' : 'chua'; // 'chua' | 'xong' | 'ngoai-tuyen' | 'tat'
  let lucXong = null;
  let baoLucDau = null; // 'lay' (lấy bản trên máy chủ) | 'gop' (gộp) | null
  let goiLuu = () => {};
  let apDungLuu = null;
  const coTienTrinh = (du) => !!du && ((du.daMo?.length || 0) > 0 || (du.gio?.length || 0) > 0 || so(du.xu) !== so(macDinh.xu) || so(du.cap) > 1);
  async function ketNoi() {
    if (sb) return sb;
    sb = await layMayChu(D);
    nghePhien((s) => {
      maTruyCap = s?.access_token || null;
      if (uid && s?.user.id !== uid) khoa = true;
    });
    return sb;
  }

  // Lúc mở game, trước khi nạp bản lưu (choi.js): có phiên đăng nhập thì đọc bản trên máy chủ và quyết định dùng bản nào. Người
  // mới chưa có phiên thì không gọi gì (không tạo người dùng ẩn danh chỉ vì mở trang). Quá choLucDauGiay giây (mạng chậm, mất
  // mạng) thì dùng bản trên máy, đồng bộ sau; lần đọc chậm đó không được ghi gì nữa.
  async function lucDau(luu) {
    if (tat || !coPhienLuu()) return luu;
    let huy = false;
    try {
      return await Promise.race([
        dongBoDau(luu, () => huy),
        ngu(CF.choLucDauGiay * 1000).then(() => { huy = true; throw new Error('quá giờ chờ'); }),
      ]);
    } catch (e) {
      console.info('[xomCau lưu mây] chưa đồng bộ lúc mở:', e?.message || e);
      trangThai = 'ngoai-tuyen';
      return luu;
    }
  }
  async function dongBoDau(luu, daHuy) {
    await ketNoi();
    const phien = await layPhien(D);
    if (!phien || daHuy()) return luu;
    uid = phien.user.id;
    maTruyCap = phien.access_token;
    const { data, error } = await sb.from('ban_luu').select('du, phien_ban, luc_may').maybeSingle();
    if (error) throw error;
    if (daHuy()) return luu;
    const kq = quyetDinh(luu, data);
    if (kq !== luu) localStorage.setItem(khoaLuu, JSON.stringify(kq));
    trangThai = 'xong';
    return kq;
  }
  // bản nào dùng khi mở game (data: bản trên máy chủ hoặc null); ghi meta
  function quyetDinh(luu, data) {
    const cungNguoi = meta.nguoi === uid;
    const du = data && boMa(data.du);
    let kq = luu;
    if (!data) meta = { nguoi: uid, phienBan: 0, goc: null, lucMay: meta.lucMay || Date.now() };
    else if (cungNguoi && meta.datLai) meta = { nguoi: uid, phienBan: data.phien_ban, goc: null, lucMay: Date.now() }; // chơi lại từ đầu: bản mới đè lên
    else if (cungNguoi && meta.maCho && data.du?._ma === meta.maCho) meta = { ...meta, phienBan: data.phien_ban, goc: du, maCho: null }; // lần ghi lúc đóng tab đã tới
    else if (!cungNguoi) {
      if (!coTienTrinh(luu)) {
        kq = du;
        baoLucDau = 'lay';
      } else {
        kq = gop(luu, du, macDinh, { tap, uuTien: 'may-chu' });
        baoLucDau = 'gop';
      }
      meta = { nguoi: uid, phienBan: data.phien_ban, goc: du, lucMay: Date.now() };
    } else if (!luu) {
      kq = du; // mất bản trên máy mà còn phiên: lấy lại bản trên máy chủ
      meta = { ...meta, phienBan: data.phien_ban, goc: du };
    } else if (data.phien_ban !== meta.phienBan) {
      if (JSON.stringify(luu) === gocJson || JSON.stringify(luu) === JSON.stringify(du)) kq = du;
      else {
        kq = gop(luu, du, meta.goc || macDinh, { tap, lucA: meta.lucMay || 0, lucB: Date.parse(data.luc_may) || 0 });
        baoLucDau = 'gop';
      }
      meta = { ...meta, phienBan: data.phien_ban, goc: du };
    }
    ghiMeta();
    return kq;
  }

  // ---------- đẩy lên trong lúc chơi ----------
  let jsonTruoc = '';
  let daDay = { t: -1e9, map: S.map, gioCao: S.gio?.length || 0 }; // t âm: bản trên máy khác bản trên máy chủ lúc mở thì đẩy ngay
  let dangDay = false;
  async function day(lyDo = '') {
    if (tat || khoa || dangDay) return false;
    if (!sb && !coPhienLuu()) return false; // chưa có phiên (người mới chưa vào map): mang.js tạo phiên khi vào game
    dangDay = true;
    try {
      await ketNoi();
      // mất mạng, phiên tài khoản hết hạn (may-chu.js phienHetHan): chỉ lưu trên máy, lần sau thử lại
      const phien = await layPhien(D);
      if (!phien) return false;
      if (uid && phien.user.id !== uid) return false;
      uid = phien.user.id;
      maTruyCap = phien.access_token;
      if (meta.nguoi !== uid) meta = { nguoi: uid, phienBan: 0, goc: null, lucMay: meta.lucMay || Date.now() };
      goiLuu();
      let du = chup();
      for (let lan = 0; lan < 3; lan++) {
        const ma = crypto.randomUUID();
        meta.maCho = ma;
        ghiMeta();
        const { data, error } = await sb.rpc('ghi_ban_luu', { p_du: { ...du, _ma: ma }, p_phien_ban: meta.phienBan || 0, p_luc_may: new Date(meta.lucMay || Date.now()).toISOString() });
        if (error) {
          if (!/qua nhanh/.test(error.message || '')) trangThai = 'ngoai-tuyen';
          console.info(`[xomCau lưu mây] chưa ghi (${lyDo}):`, error.message);
          return false;
        }
        const k = data[0];
        if (k.ok) {
          meta = { ...meta, nguoi: uid, phienBan: k.phien_ban, goc: du, maCho: null, datLai: false };
          ghiMeta();
          daDay = { t: performance.now(), map: du.map, gioCao: du.gio?.length || 0 };
          trangThai = 'xong';
          lucXong = new Date();
          return true;
        }
        if (k.du?._ma && k.du._ma === meta.maCho) {
          // lần ghi trước đã tới máy chủ nhưng mất trả lời: coi là gốc, ghi tiếp bản hiện tại
          meta = { ...meta, phienBan: k.phien_ban, goc: boMa(k.du) };
        } else {
          // máy khác vừa ghi: gộp ba chiều rồi ghi lại
          const g = gop(du, boMa(k.du), meta.goc || macDinh, { tap, lucA: meta.lucMay || Date.now(), lucB: Date.parse(k.luc_may) || 0 });
          apDungLuu?.(g);
          meta = { ...meta, phienBan: k.phien_ban, goc: boMa(k.du) };
          du = chup();
        }
        ghiMeta();
        await ngu(5200); // máy chủ chặn ghi dồn dưới 5 giây
      }
      return false;
    } catch (e) {
      trangThai = 'ngoai-tuyen';
      console.info(`[xomCau lưu mây] chưa ghi (${lyDo}):`, e?.message || e);
      return false;
    } finally {
      dangDay = false;
    }
  }
  // mỗi kiemGiay giây: đổi map, giỏ vơi (bán cá, thả vào bể), đã luuMay.moiPhut phút, hoặc chưa từng đồng bộ thì đẩy
  function nhip() {
    if (tat || khoa || dangDay || (!sb && !coPhienLuu())) return;
    const du = xuat();
    const json = JSON.stringify(du);
    if (json !== jsonTruoc) {
      if (jsonTruoc) meta.lucMay = Date.now(); // lần nhịp đầu chỉ ghi nhận, không tính là vừa đổi
      jsonTruoc = json;
    }
    const gio = du.gio?.length || 0;
    const vo = gio < daDay.gioCao;
    daDay.gioCao = Math.max(daDay.gioCao, gio);
    if (json === gocJson && meta.phienBan && meta.nguoi === uid) return;
    const t = performance.now();
    if (t - daDay.t < CF.cachGiay * 1000 && meta.phienBan) return;
    if (!meta.phienBan || du.map !== daDay.map || vo || t - daDay.t >= CF.moiPhut * 60000) day(!meta.phienBan ? 'lan-dau' : du.map !== daDay.map ? 'doi-map' : vo ? 'gio-voi' : 'dinh-ky');
  }
  // đóng tab: fetch keepalive (giới hạn 64 KB cả yêu cầu), không chờ trả lời; lần mở sau nhận ra bằng mã _ma
  function dayKhiDong() {
    if (tat || khoa || !maTruyCap || !uid || meta.nguoi !== uid) return;
    goiLuu();
    const du = xuat();
    if (JSON.stringify(du) === gocJson && meta.phienBan) return;
    const ma = crypto.randomUUID();
    const than = JSON.stringify({ p_du: { ...du, _ma: ma }, p_phien_ban: meta.phienBan || 0, p_luc_may: new Date(meta.lucMay || Date.now()).toISOString() });
    if (than.length > 60000) return;
    meta.maCho = ma;
    ghiMeta();
    fetch(`${D.mayChu.url}/rest/v1/rpc/ghi_ban_luu`, {
      method: 'POST', keepalive: true, body: than,
      headers: { apikey: D.mayChu.khoa, Authorization: `Bearer ${maTruyCap}`, 'Content-Type': 'application/json' },
    }).catch(() => {});
  }

  return {
    duLieu: D, // choi-chung/du-lieu.json đã đọc (tai-khoan.js dùng cho đăng nhập trước khi chơi chung khởi tạo xong)
    lucDau,
    // vào game (choi.js vaoGame): o.luuNgay ghi bản trên máy; o.apDung(du) nạp bản đã gộp khi đang chơi
    batDau(o) {
      goiLuu = o.luuNgay;
      apDungLuu = o.apDung;
      if (o.boKhoa) boKhoa = o.boKhoa;
      if (tat) return;
      setInterval(nhip, CF.kiemGiay * 1000);
      document.addEventListener('visibilitychange', () => { if (document.hidden) day('tab-an'); });
      window.addEventListener('pagehide', dayKhiDong);
      window.addEventListener('online', () => day('co-mang'));
      // tab khác vừa đăng nhập tài khoản khác (tai-khoan.js): tab này thôi lưu (không đè bản đã gộp) rồi tải lại; tab khác đăng
      // xuất, chơi lại từ đầu (xoá bản lưu, meta): thôi ghi ngay, không thì bản cũ trong bộ nhớ ghi lại vào máy, lượt khách mới nhận
      // tiến trình của tài khoản
      window.addEventListener('storage', (e) => {
        if ((e.key === khoaLuu || e.key === KHOA_MAY) && e.newValue === null) {
          khoa = true;
          setTimeout(() => location.reload(), 300);
          return;
        }
        if (e.key !== KHOA_MAY && e.key !== KHOA_PHIEN && e.key !== KHOA_TAI_KHOAN) return;
        const m = docMeta();
        if (uid && m.nguoi && m.nguoi !== uid) {
          khoa = true;
          setTimeout(() => location.reload(), 300);
        }
      });
      setTimeout(nhip, 1500);
    },
    day,
    // choi.js luuNgay: false khi tab này thôi lưu
    choLuu: () => !khoa,
    // Chơi lại từ đầu: xoá bản trên máy chủ; chưa xoá được (mất mạng) thì lần mở sau bản mới đè lên. Từ đây trang này thôi
    // ghi (kể cả lúc đóng tab), không thì bản cũ còn trong bộ nhớ lại được đẩy lên.
    async xoa() {
      khoa = true;
      meta = { nguoi: meta.nguoi, phienBan: meta.phienBan, datLai: true };
      ghiMeta();
      try {
        await ketNoi();
        const phien = await layPhien(D);
        if (!phien) return;
        const { error } = await sb.from('ban_luu').delete().eq('nguoi', phien.user.id);
        if (!error) {
          meta = { nguoi: phien.user.id, phienBan: 0 };
          ghiMeta();
        }
      } catch {
        // để lần sau (datLai)
      }
    },
    // vừa đăng nhập tài khoản (tai-khoan.js): gộp bản trên máy vào tài khoản, ghi máy và máy chủ; trả 'lay' | 'gop'
    async sauDangNhap() {
      await ketNoi();
      const phien = await layPhien(D);
      if (!phien) throw new Error('Chưa đăng nhập');
      uid = phien.user.id;
      maTruyCap = phien.access_token;
      goiLuu();
      const luu = JSON.parse(localStorage.getItem(khoaLuu) || 'null');
      const { data, error } = await sb.from('ban_luu').select('du, phien_ban, luc_may').maybeSingle();
      if (error) throw error;
      const kq = quyetDinh(luu, data);
      khoa = true; // từ đây tab này không ghi bản cũ nữa (sắp tải lại)
      localStorage.setItem(khoaLuu, JSON.stringify(kq));
      if (kq && JSON.stringify(kq) !== gocJson) {
        const ma = crypto.randomUUID();
        const { data: d2 } = await sb.rpc('ghi_ban_luu', { p_du: { ...kq, _ma: ma }, p_phien_ban: meta.phienBan || 0, p_luc_may: new Date().toISOString() });
        if (d2?.[0]?.ok) meta = { ...meta, phienBan: d2[0].phien_ban, goc: kq, maCho: null };
        ghiMeta();
      }
      return data ? (baoLucDau || 'lay') : 'day';
    },
    // Khoá ghi trong lúc đổi tài khoản; giữ ảnh chụp khách để sauDangNhap gộp đúng một lần. Huỷ (đăng nhập sai) thì trả lại khoá
    // như trước (tab đang khoá vì lý do khác thì vẫn khoá).
    async truocDoiTaiKhoan() {
      while (dangDay) await ngu(100);
      goiLuu();
      khoaTruoc = khoa;
      khoa = true;
    },
    huyDoiTaiKhoan() { khoa = khoaTruoc; },
    async truocDangXuat() {
      while (dangDay) await ngu(100);
      khoaTruoc = khoa;
      // Không bỏ dữ liệu mới khi offline: chỉ cho đăng xuất sau khi lưu được.
      if (JSON.stringify(chup()) !== gocJson || !meta.phienBan) {
        if (!await day('dang-xuat')) {
          await ngu(5200);
          if (!await day('dang-xuat')) throw Object.assign(new Error('chua-luu'), { code: 'chua-luu' });
        }
      }
      khoa = true;
    },
    xoaBanTrenMay() {
      khoa = true;
      localStorage.removeItem(khoaLuu);
      localStorage.removeItem(KHOA_MAY);
    },
    // chữ báo lúc vào game về lần đồng bộ lúc mở (một lần)
    baoLucDau() {
      const b = baoLucDau;
      baoLucDau = null;
      return b;
    },
    trangThai: () => ({ trangThai, lucXong, phienBan: meta.phienBan || 0 }),
  };
}
