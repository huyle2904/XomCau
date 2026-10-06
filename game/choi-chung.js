// Chơi chung theo map: một thế giới, không số phòng hay chia shard.
// Người chơi thật là diễn viên mềm, đi theo đích qua mạng, câu, giơ cá, chat, biểu cảm.
// RLS kiểm thành viên map, bớt người câu giả khi có người thật.
// Mất mạng hoặc Supabase lỗi thì chơi một mình như cũ (chip "Ngoại tuyến"), lớp mạng tự nối lại.
import { Sprite } from './vendor/pixi-8.21.0.min.js';
import { taoMang } from './mang.js';
import { taoLocChat } from './loc-chat.js';
import { DUONG } from './du-lieu.js';
import { HIEM } from './bac-hiem.js';
import { huongTheo8, laHuong, laTrai } from './hinh-hoc.js';
import { TOC_DO_O } from './hinh-hoc-o.js';
import { MOC_THA_PHAO, O_TP, TOC_DO } from './rig-nhan-vat.js';
import { kieuCanHopLe, kieuCanTu } from './can-cau.js';
import { ganXe } from './xe.js';

const BAC = Object.keys(HIEM);
const BUOC_CAU = new Set(['quang', 'cho', 'can', 'keo', 'len', 'khoe', 'dut', 'song']);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const soNguyen = (v, a, b, md) => (Number.isFinite(Number(v)) ? Math.max(a, Math.min(b, Math.round(Number(v)))) : md);

// Link mời chỉ chọn map, không phòng: ?map=<id>&moi=<tên người mời>. Link cũ ?phong=<map>[-<số>] vẫn mở được map đó (bỏ số).
const locTenMoi = (s) => String(s ?? '').normalize('NFC').replace(/[^\p{L}\p{M}\p{N} _.-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 16) || null;
export function docLinkMoi(query, coMap) {
  const cu = query.get('phong') || '';
  const map = query.get('map') || (coMap(cu) ? cu : cu.replace(/-\d{1,3}$/, ''));
  return coMap(map) ? { map, ten: locTenMoi(query.get('moi')) } : null;
}
// Link đến map chung của người mời.
export function taoLinkMoi({ map, ten = '' }) {
  const q = new URLSearchParams({ map });
  const t = locTenMoi(ten);
  if (t) q.set('moi', t);
  return `${location.origin}${location.pathname}?${q}`;
}

// Khu dữ liệu: máy làm game (localhost) là 'thu' trừ khi ?khu=that; bản online luôn 'that'. Tách môi trường, không chia phòng.
export const layKhu = (query) => (['127.0.0.1', 'localhost', ''].includes(location.hostname) ? (query.get('khu') === 'that' ? 'that' : 'thu') : 'that');

export async function taoChoiChung(g) {
  const { canh, cauCa, G, S, nv, query } = g;
  const D = await fetch(DUONG.choiChung, { cache: 'no-cache' }).then((r) => (r.ok ? r.json() : Promise.reject(new Error(`${r.status} choi-chung`))));
  const khu = layKhu(query);
  const tat = query.get('mang') === '0';
  const loc = taoLocChat(D.tuCam);
  const BC = new Map(D.bieuCam.map((b) => [b.id, b]));
  const $ = (s) => document.querySelector(s);
  const k = () => g.heSo();
  let moi = g.linkMoi; // link dùng một lần khi vào map được mời
  if (moi?.ten) {
    const r = loc.loc(moi.ten, 16);
    moi.ten = r.chan ? null : r.chu; // tên người mời có từ cấm thì che, có link, số điện thoại thì bỏ (choi.js đọc cùng đối tượng)
  }
  let timBan = null; // { ten, het }: người mời có trong map thì đứng cạnh
  let daVao = false;
  let suKien = null; // su-kien.js (ketSuKien): điểm thi câu trong presence và tin `sk`
  let banBe = null; // bạn bè/chặn/tắt chat map
  let nha = null; // nhà riêng (nha.js ketChoiChung): tin kênh nhà, bị từ chối vào nhà
  let daBaoNgoaiTuyen = false;

  const mang = tat ? null : taoMang({
    duLieu: D,
    khu,
    ghi: (m) => console.info('[xomCau mạng]', m),
    nghe: {
      doiKetNoi: (st, lyDo) => {
        datChip();
        if (st === 'ngoai-tuyen' && lyDo !== 'vang' && lyDo !== 'nha' && daVao && !daBaoNgoaiTuyen) {
          daBaoNgoaiTuyen = true;
          g.thongBao('Mất kết nối, bạn đang câu một mình. Có mạng lại là tự vào map chung.');
        }
        if (st === 'truc-tuyen') daBaoNgoaiTuyen = false;
      },
      doiSoNguoi: () => {
        datChip();
        datNguoiGia();
      },
      nguoiVao: (id, hs) => themNguoi(id, hs),
      nguoiDoi: (id, hs) => doiHoSo(id, hs),
      nguoiRa: (id) => boNguoi(id),
      trangThai: (id, t) => apTrangThai(id, t),
      chat: (id, chu) => nhanChat(id, chu),
      chatLoi: (ly) => g.thongBao(LY_CHAT[ly] || LY_CHAT.loi),
      bieuCam: (id, e, toi) => nhanBieuCam(id, e, toi),
      banBe: (m) => banBe?.nhanTin(m),
      daNoiLai: () => datChip(),
      suKien: (id, m) => m.k === 'tc' && suKien?.nhanDiem(id, ds.get(id)?.hs.ten || sach(mang.hoSoCua(id)).ten, m),
      nha: (id, m) => nha?.nhanTin(id, m),
      nhaTuChoi: (map, ly) => nha?.biTuChoi(map, ly),
    },
  });

  // ---------- người chơi khác: hồ sơ (presence) đã lọc ----------
  const ds = new Map(); // phiên -> q (người trong M.npcs của map đang chạy)
  function sach(hs) {
    const ten = loc.loc(String(hs?.ten || ''), 24).chu || 'Bạn câu';
    const dh = loc.loc(String(hs?.dh || ''), 30).chu;
    const tp = {};
    if (hs?.tp && typeof hs.tp === 'object') for (const o of O_TP) if (o in hs.tp) tp[o] = typeof hs.tp[o] === 'string' ? hs.tp[o] : null;
    const ca = Array.isArray(hs?.ca) && G.loai(hs.ca[0]) ? [hs.ca[0], soNguyen(hs.ca[1], 0, 999, null)] : null;
    // be, bs: bể cá (be-ca.js locHoSo: tối đa 16 [id, cm] loài có thật, sức chứa)
    return { ten, dh, cap: soNguyen(hs?.cap, 1, 999, 1), tp, mat: typeof hs?.mat === 'string' ? hs.mat : '', can: kieuCanHopLe(hs?.can), ca, x: Number(hs?.x), y: Number(hs?.y), h: laHuong(hs?.h) ? hs.h : 'xuong', ...g.beCa.locHoSo(hs?.be, hs?.bs), thu: locThu(hs?.thu), xe: XE.has(hs?.xe) ? hs.xe : null };
  }
  // thú cưng đang dẫn của người đó (thu-cung.js hoSo): id phải có trong banDongHanh, tên lọc như tên người (16 ký tự); sai thì không thú
  const ID_THU = new Set((g.thuCung?.ds || []).map((p) => p.id));
  function locThu(t) {
    if (!t || typeof t !== 'object' || !ID_THU.has(t.id)) return null;
    const r = loc.loc(String(t.ten || ''), 16);
    return { id: t.id, ten: r.chan ? '' : r.chu };
  }
  // xe đang cưỡi của người đó (xe.js hoSo): id phải có trong khoá xe của vat-pham/du-lieu.json, sai thì đi bộ
  const XE = new Map((g.xe?.ds || []).map((x) => [x.id, x]));
  const datXeNguoi = (q) => ganXe(q.nv, XE.get(q.hs.xe) || null).catch((e) => console.warn('[xomCau] hình xe người khác:', e?.message || e));
  const tocDo = (q) => (canh.T.M?.o ? TOC_DO_O : TOC_DO) * (XE.get(q.hs.xe)?.tocDo ?? 1);
  function choDung(x, y) {
    const M = canh.T.M;
    if (Number.isFinite(x) && Number.isFinite(y) && x >= 0 && y >= 0 && x < M.rong && y < M.cao) return { x, y };
    const sp = M.def.spawn || { x: M.rong / 2, y: M.cao / 2 };
    return { x: sp.x, y: sp.y };
  }

  // id map chung của map đang chạy: map thường là id map; nhà riêng (nha.js đặt M.kenh) là 'nha-<uid chủ>', biết sau đăng nhập
  const idMang = (M) => (M?.kenh ? M.idMang || null : M?.id);
  function themNguoi(id, hsGoc) {
    if (!canh.T.M || ds.has(id) || mang?.map !== idMang(canh.T.M)) return;
    const hs = sach(hsGoc);
    const p = choDung(hs.x, hs.y);
    const q = canh.themNguoiThat({ id: `that-${id}`, ten: esc(hs.ten), danhHieu: esc(hs.dh), tp: hs.tp, kieuCan: hs.can, x: p.x, y: p.y, huong: hs.h });
    if (!q) return;
    const ca = new Sprite();
    ca.anchor.set(0.5);
    ca.visible = false;
    canh.lopY.addChild(ca);
    Object.assign(q, {
      phien: id, hs, mo: 0, roi: false, duong: [], dich: { x: p.x, y: p.y }, huongDung: hs.h,
      phao: { x: 0, y: 0, visible: false, chim: 0, mo: 1, get position() { return this; } },
      caSp: ca, cau: { b: 'khong', t: 0, p: null, bay: null, n: null }, caDien: null, tt: null,
    });
    q.nv.alpha = 0;
    ds.set(id, q);
    g.thuCungCanh?.dat(`that-${id}`, hs.thu, q.nv);
    if (hs.xe) datXeNguoi(q);
    suKien?.nhanDiem(id, hs.ten, hsGoc?.tc);
    datNguoiGia();
    queueMicrotask(denCanhBan); // sau cả lượt đồng bộ presence: biết hết người đang đứng quanh người mời
  }
  // Người mời còn trong map trong 20 giây đầu thì ra đứng cạnh.
  // người đó ở chỗ đi được chưa có ai đứng, quay mặt vào nhau; tên so sau khi lọc như link (locTenMoi) để khớp cả khi tên có ký tự
  // bị lọc.
  function denCanhBan() {
    if (!timBan || !canh.T.M) return;
    if (performance.now() > timBan.het) {
      timBan = null;
      return;
    }
    const q = [...ds.values()].find((x) => !x.roi && locTenMoi(x.hs.ten) === timBan.ten);
    if (!q) return;
    timBan = null;
    const b = 80 * canh.tl(); // khoảng một thân người
    const p = q.dich;
    const cho = [[b, 0], [-b, 0], [b, b * 0.5], [-b, b * 0.5], [0, b * 0.6], [2 * b, 0], [-2 * b, 0], [0, -b * 0.6]]
      .map(([dx, dy]) => ({ x: p.x + dx, y: p.y + dy }))
      .filter((c) => canh.chanDiDuoc(c.x, c.y));
    // chỗ đứng: người thật đang đi thì lấy chỗ tới; `dich` của người câu giả là chỗ phao (cau-ca.js), không phải chỗ đứng
    const choDung = (n) => (n.that ? n.dich || n.nv : n.nv);
    const coNguoi = (c) => canh.T.M.npcs.some((n) => !n.an && n !== q && Math.hypot(choDung(n).x - c.x, choDung(n).y - c.y) < b * 0.6);
    const dung = cho.find((c) => !coNguoi(c)) || cho[0] || p;
    canh.datViTri(dung.x, dung.y, dung.x > p.x ? 'trai' : dung.x < p.x ? 'phai' : 'len');
    g.thongBao(`Tới cạnh <b>${esc(q.hs.ten)}</b> rồi, câu chung thôi!`);
  }
  function doiHoSo(id, hsGoc) {
    const q = ds.get(id);
    if (!q) return themNguoi(id, hsGoc);
    const hs = sach(hsGoc);
    suKien?.nhanDiem(id, hs.ten, hsGoc?.tc);
    const cu = q.hs;
    q.hs = hs;
    if (JSON.stringify(cu.tp) !== JSON.stringify(hs.tp)) q.nv.datTrangPhuc(hs.tp);
    q.nv.kieuCan = hs.can;
    if (cu.ten !== hs.ten || cu.dh !== hs.dh) {
      q.ten = esc(hs.ten);
      q.danhHieu = esc(hs.dh);
      q.nhan.innerHTML = g.taoTen(q.ten, q.danhHieu).innerHTML;
    }
    // chỗ đứng mới trong hồ sơ (người đó dừng ở chỗ khác) mà chưa nhận trạng thái nào thì đi tới đó
    if (!q.tt && Number.isFinite(hs.x)) diToi(q, choDung(hs.x, hs.y), hs.h);
    g.thuCungCanh?.dat(`that-${id}`, hs.thu, q.nv); // thú đổi hoặc để ở nhà (null thì gỡ)
    if (cu.xe !== hs.xe) datXeNguoi(q); // lên, xuống, đổi xe
  }
  const dangRoi = new Set(); // người rời map đang mờ dần
  function boNguoi(id) {
    const q = ds.get(id);
    if (!q) return;
    ds.delete(id);
    q.roi = true;
    g.thuCungCanh?.bo(`that-${id}`);
    dangRoi.add(q);
    if (theDangMo?.q === q) dongThe();
    datNguoiGia();
  }
  function xoaHet() {
    for (const q of [...ds.values(), ...dangRoi]) {
      q.caSp.destroy();
      canh.boNguoi(q);
      g.thuCungCanh?.bo(`that-${q.phien}`);
    }
    ds.clear();
    dangRoi.clear();
    for (const [ai, b] of bongBc) if (ai !== nv) { b.el.remove(); bongBc.delete(ai); }
    dongThe();
  }

  // ---------- đi lại phía nhận: tìm đường bằng A* của map, đi đúng tốc độ, chậm quá thì đi nhanh hơn để đuổi kịp ----------
  function diToi(q, p, huong) {
    q.dich = p;
    if (huong) q.huongDung = huong;
    const d = Math.hypot(p.x - q.nv.x, p.y - q.nv.y);
    if (d < 4 * canh.tl()) {
      q.duong = [];
      return;
    }
    // quá xa (mới vào lại, đổi chỗ ở map khác) thì đặt thẳng
    if (d > 900 * canh.tl()) {
      q.nv.position.set(p.x, p.y);
      q.duong = [];
      return;
    }
    const duong = canh.timDuong(q.nv.x, q.nv.y, p.x, p.y);
    // không tìm được đường (chỗ đó bị người câu giả của máy này chặn): đi thẳng, người khác chỉ là hình
    q.duong = duong.length ? duong : [{ x: p.x, y: p.y }];
  }
  function buocDi(q, dt) {
    if (!q.duong.length) return false;
    const con0 = q.duong.reduce((s, p, i) => s + Math.hypot(p.x - (i ? q.duong[i - 1].x : q.nv.x), p.y - (i ? q.duong[i - 1].y : q.nv.y)), 0);
    let con = tocDo(q) * dt * (con0 > tocDo(q) * 1.2 ? 1.5 : 1);
    while (con > 1e-6 && q.duong.length) {
      const p = q.duong[0];
      const dx = p.x - q.nv.x, dy = p.y - q.nv.y;
      const d = Math.hypot(dx, dy);
      if (d <= con) {
        q.nv.position.set(p.x, p.y);
        con -= d;
        q.duong.shift();
        continue;
      }
      q.nv.datHuong(huongTheo8(dx, dy));
      q.nv.position.set(q.nv.x + (dx / d) * con, q.nv.y + (dy / d) * con);
      con = 0;
    }
    return true;
  }

  // ---------- trạng thái nhận được: đích, bước câu, con cá vừa câu ----------
  function apTrangThai(id, t) {
    const q = ds.get(id);
    if (!q || !t) return;
    q.tt = t;
    const x = Number(t.x), y = Number(t.y);
    if (Number.isFinite(x) && Number.isFinite(y)) {
      const p = choDung(x, y);
      const h = laHuong(t.h) ? t.h : null;
      if (Math.hypot(p.x - q.dich.x, p.y - q.dich.y) > 0.5) diToi(q, p, h);
      else if (h) q.huongDung = h;
    }
    const b = BUOC_CAU.has(t.b) ? t.b : 'khong';
    const c = q.cau;
    const pMoi = Array.isArray(t.p) && Number.isFinite(Number(t.p[0])) ? { x: Number(t.p[0]), y: Number(t.p[1]) } : null;
    if (pMoi) c.p = pMoi;
    // cá mới (số thứ tự tăng): cá bay lên đầu rồi giơ khoe, chữ bay, bảng tin
    const n = soNguyen(t.n, 0, 1e9, 0);
    if (c.n === null) c.n = n; // lần đầu thấy người này: không diễn lại cá cũ
    else if (n > c.n && G.loai(t.c)) {
      c.n = n;
      dienCa(q, t.c, soNguyen(t.cm, 0, 999, null));
    }
    if (b === c.b) return;
    const truoc = c.b;
    c.b = b;
    c.t = 0;
    if (b === 'quang') c.bay = null;
    if (b === 'dut' || b === 'song') {
      q.phao.visible = false;
      if (q.nv.visible) chuTren(q, b === 'dut' ? 'Đứt dây!' : 'Cá sổng mất rồi!');
    }
    if (b === 'cho' && truoc !== 'quang' && c.p) {
      q.phao.visible = true;
      canh.gonNuoc(c.p.x, c.p.y, 1.2);
    }
    if (b === 'khong' || b === 'len' || b === 'khoe') q.phao.visible = false;
  }
  function chuTren(q, html) {
    const d = q.nv.dinhDau(canh.lopY);
    g.chuBay(d.x, d.y - 20 * canh.tl(), html, 'nhat');
  }
  function dienCa(q, id, cm) {
    const c = g.texCa(id);
    q.caSp.texture = c.tex;
    q.caSp.scale.set(laTrai(q.nv.huong) ? -c.k : c.k, c.k);
    q.caSp.rotation = 0;
    q.caSp.visible = true;
    const tu = q.cau.p || { x: q.nv.x, y: q.nv.y + 40 * canh.tl() };
    q.caDien = { t: 0, tu, id, cm, ten: c.ten };
    q.phao.visible = false;
    const l = G.loai(id);
    if (l.nhom === 'khe-nut') g.anMung?.cotNgoc(tu.x, tu.y); // sinh vật khe nứt: cột ngọc 3 giây ở chỗ người đó câu (an-mung.js)
    G.themTin('nguoiThat', `<b>${esc(q.hs.ten)}</b> vừa câu được ${g.tenCa(id, cm)}`, { hiem: l.hiem });
    if (['quy', 'huyen-thoai', 'than-thoai'].includes(l.hiem)) G.docLoa(`<b>${esc(q.hs.ten)}</b> vừa câu được <b>${l.ten}</b>${cm ? ` ${cm} cm` : ''} ở ${g.tenMap()}, cả xóm ra xem!`);
  }

  // diễn lại mỗi khung (canh gọi qua capNhatNguoi): hiện dần, đi, câu, giơ cá; trả true vì đã tự cập nhật rig
  function capNhatNguoi(q, dt, thay) {
    const u = canh.tl();
    q.mo = Math.max(0, Math.min(1, q.mo + (q.roi ? -dt : dt) / 0.4));
    q.nv.alpha = q.mo;
    const dangDi = buocDi(q, dt);
    const c = q.cau;
    c.t += dt;
    let tuThe = 'dung';
    if (dangDi) {
      tuThe = 'di';
      q.phao.visible = false;
    } else {
      q.nv.datHuong(q.huongDung);
      if (c.b === 'quang') {
        tuThe = 'quang';
        if (c.p && c.t >= MOC_THA_PHAO) {
          c.bay ||= { tu: q.nv.ngonMin || { x: q.nv.x, y: q.nv.y - 80 * u }, t: 0 };
          c.bay.t += dt;
          const kk = Math.min(1, c.bay.t / 0.5);
          q.phao.x = c.bay.tu.x + (c.p.x - c.bay.tu.x) * kk;
          q.phao.y = c.bay.tu.y + (c.p.y - c.bay.tu.y) * kk - 70 * u * Math.sin(Math.PI * kk);
          if (!q.phao.visible) q.phao.visible = true;
          if (kk >= 1 && !c.bay.roi) {
            c.bay.roi = true;
            if (thay) canh.gonNuoc(c.p.x, c.p.y, 1.4);
          }
        }
      } else if (c.b === 'cho' || c.b === 'can' || c.b === 'keo') {
        tuThe = c.b;
        if (c.p) {
          q.phao.visible = true;
          if (c.b === 'cho') {
            q.phao.x = c.p.x;
            q.phao.y = c.p.y + (canh.T.M.o ? 1 : 0.8) * Math.sin(c.t * 2.2);
          } else if (c.b === 'can') {
            q.phao.x = c.p.x + Math.sin(c.t * 40) * (canh.T.M.o ? 1 : 0.8);
            q.phao.y = c.p.y + (canh.T.M.o ? 3 : 4.5);
            if (thay && (c.t * 4) % 1 < dt * 4) canh.gonNuoc(c.p.x, c.p.y, 0.8);
          } else {
            // kéo: phao dần vào bờ (tối đa nửa đường), lắc ngang, luôn trên mặt nước
            const kk = Math.min(0.5, c.t / 6);
            const x = c.p.x + (q.nv.x - c.p.x) * kk + Math.sin(c.t * 9) * 3 * u;
            const y = c.p.y + (q.nv.y - 30 * u - c.p.y) * kk;
            if (canh.trenNuoc(x, y)) {
              q.phao.x = x;
              q.phao.y = y;
            }
            if (thay && (c.t * 3) % 1 < dt * 3) canh.gonNuoc(q.phao.x, q.phao.y, 0.7);
          }
        }
      } else if (c.b === 'dut' || c.b === 'song') tuThe = 'cho';
    }
    q.nv.dangKeo = c.b === 'keo' && !dangDi;
    // cá bay lên đầu (0,6 giây) rồi giơ khoe (1,8 giây)
    const cd = q.caDien;
    if (cd) {
      cd.t += dt;
      const tren = q.nv.dinhDau(canh.lopY);
      if (cd.t < 0.6) {
        const kk = cd.t / 0.6;
        const dich = { x: tren.x, y: tren.y - 24 * u };
        q.caSp.position.set(cd.tu.x + (dich.x - cd.tu.x) * kk, cd.tu.y + (dich.y - cd.tu.y) * kk - 80 * u * Math.sin(Math.PI * kk));
        q.caSp.rotation = (1 - kk) * 2.4 * Math.PI;
        q.caSp.zIndex = 1e6;
      } else {
        if (!cd.daBao) {
          cd.daBao = true;
          q.caSp.rotation = 0;
          if (thay) g.chuBay(tren.x, tren.y - 40 * u, `+1 <b>${cd.ten}</b>${cd.cm ? ` · ${cd.cm} cm` : ''}`, cd.cm ? '' : 'nhat');
        }
        q.caSp.position.set(tren.x, tren.y - 24 * u - 2 * u * Math.abs(Math.sin(cd.t * 5)));
        q.caSp.zIndex = q.nv.y + 1;
      }
      if (!dangDi) tuThe = 'gioCa';
      q.anNhan = true;
      // giơ cá ít nhất 2,4 giây, lâu hơn nếu người đó còn đang khoe (tối đa 8 giây); đi thì cất cá
      if ((cd.t > 2.4 && c.b !== 'len' && c.b !== 'khoe') || cd.t > 8 || dangDi) {
        q.caDien = null;
        q.caSp.visible = false;
        q.anNhan = false;
      }
    }
    q.caSp.alpha = q.mo;
    q.nv.batDau(tuThe);
    q.x = q.nv.x;
    q.y = q.nv.y;
    q.nv.zIndex = q.nv.y;
    if (thay) q.nv.capNhat(dt, q.phao.visible && c.b !== 'quang' ? (canh.T.M.o ? canh.lopY.toGlobal(q.phao) : q.phao) : undefined);
    return true;
  }

  // dây và phao của người khác ở lớp mịn (cùng hình với người chơi, cau-ca.js themDayPhao)
  function dsMin(MIN, dsVe) {
    for (const q of ds.values()) {
      if (!q.nv.visible || !q.phao.visible) continue;
      const b = q.cau.b;
      const vong = b === 'keo' ? 0 : b === 'can' ? 4 : b === 'song' ? 10 : b === 'dut' ? null : 16;
      q.phao.mo = q.mo;
      cauCa.themDayPhao(MIN, dsVe, q.nv, q.phao, vong);
    }
  }

  // ---------- mỗi người thật trong map thay một người giả xa nhất ----------
  function datNguoiGia() {
    const M = canh.T.M;
    if (!M?.datAn) return;
    const gia = M.npcs.filter((n) => n.gia);
    const soAn = Math.min(gia.length, ds.size);
    gia.sort((a, b) => Math.hypot(b.x - nv.x, b.y - nv.y) - Math.hypot(a.x - nv.x, a.y - nv.y));
    let doi = null;
    gia.forEach((n, i) => {
      let an = i < soAn;
      // người đứng câu hiện lại mà mình đang đứng đúng chỗ đó thì để ẩn (không chặn lên người mình)
      if (!an && n.an && !n.di && Math.abs(n.x - nv.x) < 25 * canh.tl() && Math.abs(n.y - nv.y) < 14 * canh.tl()) an = true;
      if (!!n.an !== an) {
        n.an = an;
        doi = n;
        if (an && n.ca) n.ca.visible = false;
        if (an && n.phao) n.phao.visible = false;
      }
    });
    if (doi) M.datAn(doi, doi.an);
    datSoNguoi();
  }
  function datSoNguoi() {
    const M = canh.T.M;
    if (!M) return;
    const el = $('#so-nguoi');
    if (el) el.textContent = `${M.npcs.filter((n) => (n.gia || n.that) && !n.an && !n.roi).length + 1} ${M.def?.nha ? 'người' : 'người câu'}`;
  }

  // ---------- trạng thái mạng (HUD) ----------
  const chip = $('#chip-mang');
  function datChip() {
    if (!chip) return;
    const st = mang ? mang.ketNoi : 'ngoai-tuyen';
    chip.hidden = !daVao;
    chip.classList.toggle('ngoai-tuyen', st === 'ngoai-tuyen');
    if (st === 'truc-tuyen' && mang.map) {
      chip.innerHTML = `Chơi chung<span class="nhat"> · ${mang.soNguoi()} người</span>`;
      chip.dataset.chuThich = `${g.tenMap()}: ${mang.soNguoi()} người, ai cùng map đều thấy nhau`;
    } else if (st === 'ngoai-tuyen') {
      chip.textContent = tat ? 'Chơi thử ngoại tuyến' : 'Ngoại tuyến';
      chip.dataset.chuThich = tat ? 'Chơi thử (?mang=0): xu, cá, đồ ở đây chỉ lưu riêng trên máy, không lên máy chủ, không tính vào tiến trình thật'
        : g.kinhTe?.()?.bat ? 'Mất mạng: vẫn đi lại được; câu, bán, mua chờ có mạng lại (xu, cá do máy chủ giữ)'
          : 'Chưa nối được máy chủ: vẫn câu một mình, có mạng lại là tự vào map chung';
    } else {
      chip.textContent = 'Đang nối...';
      chip.dataset.chuThich = 'Đang vào map chung';
    }
  }

  // ---------- vào map chung ----------
  async function vaoMapChung(M) {
    if (!mang || !daVao || !M) return;
    if (M.kenh && !M.idMang) M.idMang = await M.kenh();
    if (!idMang(M) || canh.T.M !== M) return;
    const m = moi && moi.map === M.id ? moi : null;
    moi = null;
    const kq = await mang.vaoMap({ map: idMang(M) });
    if (!kq || canh.T.M !== M) return;
    if (m) g.thongBao(`Đã vào <b>${g.tenMap()}</b> cùng mọi người!`);
    datChip();
    if (m?.ten) {
      timBan = { ten: locTenMoi(m.ten), het: performance.now() + 20000 };
      denCanhBan();
    }
  }

  // Mã QR thẻ share trỏ tới map đang đứng, không có số phòng.
  function linkMoi() {
    const map = canh.T.M?.nha ? 'ben-ong-ba' : canh.T.M?.id || S.map; // trong nhà riêng: mời ra Bến Cây Gạo (cổng Xóm Nhà)
    return { link: taoLinkMoi({ map, ten: S.ten }), map };
  }

  // ---------- chat ----------
  const LY_CHAT = {
    link: 'Không gửi link được nha.',
    so: 'Không gửi số điện thoại được nha.',
    ngoai: 'Rủ ra ngoài game thì không gửi được nha.',
    cham: 'Từ từ thôi, chờ chút rồi nói tiếp nha.',
    trung: 'Câu này vừa nói rồi đó.',
    dong: 'Map đang đông, chờ chút rồi nói tiếp nha.',
    loi: 'Câu vừa rồi chưa gửi được, thử lại sau nha.',
    tat: 'Chat trong map đang tắt. Bật lại trong <b>Cài đặt</b> nha.',
    khoa: 'Tài khoản đang bị khoá chat, chưa gửi được.',
  };
  function chat(vao) {
    g.khiChat?.(vao); // câu gọi bống cạnh giếng (goi-bong.js): nghe cả khi chat map tắt hay gửi không được
    if (S.caiDat.chatMap === false) return g.thongBao(LY_CHAT.tat);
    const r = loc.loc(vao, D.chat.dai);
    if (!r.chu) return;
    if (r.chan) return g.thongBao(LY_CHAT[r.chan]);
    r.chu = r.chu.replace(/(.)\1{4,}/gu, (m, c) => c.repeat(D.chat.lapKyTuToiDa));
    const kq = mang ? mang.guiChat(r.chu) : { ok: true };
    if (!kq.ok) return g.thongBao(LY_CHAT[kq.ly]);
    G.themTin('toi', `<b>${esc(S.ten)}:</b> ${esc(r.chu)}`);
    g.noi(nv, r.chu);
  }
  // Bỏ chat người bị chặn hoặc khi chat map đang tắt.
  function nhanChat(id, chu) {
    const q = ds.get(id);
    if (!q || banBe?.anTin(id)) return;
    const r = loc.loc(chu, D.chat.dai);
    if (!r.chu || r.chan) return;
    const chu_ = r.chu.replace(/(.)\1{4,}/gu, (m, c) => c.repeat(D.chat.lapKyTuToiDa));
    G.themTin('nguoiThat', `<b>${esc(q.hs.ten)}:</b> ${esc(chu_)}`);
    g.noi(q, chu_);
  }

  // ---------- biểu cảm: bảng 6 nút (phím 1-6), bóng pixel trên đầu ----------
  const bongBc = new Map(); // người (nv hoặc q) -> { el, het }
  const nutBc = $('#nut-bieu-cam');
  const bangBc = $('#bang-bieu-cam');
  if (bangBc) {
    bangBc.innerHTML = D.bieuCam.map((b, i) => `<button class="o-bieu-cam" data-bieu-cam="${b.id}" data-chu-thich="${b.ten} (phím ${i + 1})"><img class="px" src="${DUONG.icon}${b.icon}-40.png" data-icon="${b.icon}" data-co="40" alt=""><span class="ten">${b.ten}</span><span class="phim">${i + 1}</span></button>`).join('');
    g.khopPixel(bangBc);
    bangBc.addEventListener('click', (e) => {
      const b = e.target.closest('[data-bieu-cam]');
      if (!b) return;
      bangBc.hidden = true;
      bieuCam(b.dataset.bieuCam);
    });
  }
  nutBc?.addEventListener('click', () => {
    if (!bangBc) return;
    bangBc.hidden = !bangBc.hidden;
    if (!bangBc.hidden) g.khopPixel(bangBc);
  });
  document.addEventListener('pointerdown', (e) => {
    if (bangBc && !bangBc.hidden && !e.target.closest('#bang-bieu-cam, #nut-bieu-cam')) bangBc.hidden = true;
    if (theDangMo && !e.target.closest('#the-nguoi-khac')) dongThe();
  });
  const caDepNhat = () => {
    let tot = null;
    for (const [id, cm] of Object.entries(S.kyLuc || {})) {
      const l = G.loai(id);
      if (!l) continue;
      const diem = BAC.indexOf(l.hiem) * 1000 + (cm || 0);
      if (!tot || diem > tot.diem) tot = { id, cm, diem };
    }
    if (!tot) for (const id of S.daMo || []) {
      const l = G.loai(id);
      if (l && (!tot || BAC.indexOf(l.hiem) * 1000 > tot.diem)) tot = { id, cm: null, diem: BAC.indexOf(l.hiem) * 1000 };
    }
    return tot ? [tot.id, tot.cm] : null;
  };
  function hienBc(ai, e, ca) {
    const b = BC.get(e);
    if (!b) return;
    bongBc.get(ai)?.el.remove();
    const el = document.createElement('div');
    el.className = 'bong-bieu-cam';
    el.innerHTML = e === 'khoe-ca' && ca ? `<img class="anh-ca" src="${DUONG.sinhVat.the}${ca[0]}.webp" alt="">` : `<img class="px" src="${DUONG.icon}${b.icon}-40.png" data-icon="${b.icon}" data-co="40" alt="">`;
    g.lopCanh.appendChild(el);
    g.khopPixel(el);
    bongBc.set(ai, { el, het: performance.now() + D.bieuCamHienGiay * 1000 });
  }
  function bieuCam(e, toi = null) {
    if (!BC.has(e)) return;
    const kq = mang ? mang.guiBieuCam(e, toi) : { ok: true };
    if (!kq.ok) return g.thongBao(LY_CHAT[kq.ly]);
    hienBc(nv, e, caDepNhat());
  }
  function nhanBieuCam(id, e, toi) {
    const q = ds.get(id);
    if (!q || !BC.has(e) || banBe?.biChan(id)) return;
    hienBc(q, e, q.hs.ca);
    if (toi && toi === mang?.phien) g.thongBao(`<b>${esc(q.hs.ten)}</b> vẫy tay chào bạn!`);
  }

  // ---------- thẻ người khác (bấm vào người) ----------
  const theEl = $('#the-nguoi-khac');
  let theDangMo = null; // { q }
  function moThe(q) {
    if (!theEl) return;
    const hs = q.hs;
    const ca = hs.ca && G.loai(hs.ca[0]);
    let anh = '';
    try {
      anh = G.anhXem(hs.tp, { cat: 'dau' }).toDataURL();
    } catch { anh = ''; }
    theEl.innerHTML = `<button class="nut-dong" data-dong-the aria-label="Đóng">×</button>
      <div class="dau-the"><span class="o-anh">${anh ? `<img src="${anh}" alt="">` : ''}</span>
        <span class="tt"><b class="tx-ten">${esc(hs.ten)}</b>${hs.dh ? `<small>${esc(hs.dh)}</small>` : ''}<span class="chip-thong-tin">Cấp ${hs.cap}</span></span></div>
      ${ca ? `<div class="ca-dep" style="${G.mauHiem(ca.hiem)}"><span class="khung-anh"><img class="anh-the" src="${DUONG.sinhVat.the}${hs.ca[0]}.webp" alt=""></span><span><small>Cá đẹp nhất</small><b>${ca.ten}</b><small>${HIEM[ca.hiem]}${hs.ca[1] ? ` · ${hs.ca[1]} cm` : ''}</small></span></div>` : '<p class="ca-dep trong">Chưa khoe con cá nào.</p>'}
      <button class="nut-chinh" data-vay-tay><img class="px" src="${DUONG.icon}bc-vay-tay-40.png" data-icon="bc-vay-tay" data-co="24" alt="">Vẫy tay chào</button>
      <button class="nut-phu" data-xem-be>Xem bể cá <span class="nhat">· ${hs.be.length} con</span></button>
      ${banBe?.nutThe(q) || ''}`;
    theEl.hidden = false;
    g.khopPixel(theEl);
    theDangMo = { q };
    viTriThe();
  }
  function dongThe() {
    if (!theEl) return;
    theEl.hidden = true;
    theDangMo = null;
  }
  theEl?.addEventListener('click', (e) => {
    if (e.target.closest('[data-dong-the]')) return dongThe();
    if (theDangMo && banBe?.bamThe(e, theDangMo.q)) return; // kết bạn, chặn, báo cáo (ban-be.js)
    if (e.target.closest('[data-vay-tay]') && theDangMo) {
      bieuCam('vay-tay', theDangMo.q.phien);
      dongThe();
    }
    if (e.target.closest('[data-xem-be]') && theDangMo) {
      const { q } = theDangMo;
      dongThe();
      g.beCa.xem({ ten: q.hs.ten, phien: q.phien, be: q.hs.be, bs: q.hs.bs });
    }
  });
  function viTriThe() {
    if (!theDangMo || theEl.hidden) return;
    const q = theDangMo.q;
    if (q.nv.destroyed) return dongThe();
    const d = q.nv.dinhDau(canh.lopY);
    const s = canh.raManHinh(d.x, d.y);
    const kk = k();
    const w = theEl.offsetWidth, h = theEl.offsetHeight;
    const gw = g.gui.clientWidth, gh = g.gui.clientHeight;
    const x = Math.max(12, Math.min(gw - w - 12, s.x / kk - w / 2));
    const y = Math.max(12, Math.min(gh - h - 12, s.y / kk - h - 34));
    theEl.style.left = `${Math.round(x)}px`;
    theEl.style.top = `${Math.round(y)}px`;
  }

  // ---------- trạng thái công khai của mình (gửi qua mang.datTrangThai, ngân sách do mang.js lo) ----------
  const toi = { b: 'khong', p: null, c: null, cm: null, n: 0 };
  g.ngheCau?.((buoc, tt = {}) => {
    toi.b = BUOC_CAU.has(buoc) ? buoc : 'khong';
    if (buoc === 'quang') toi.p = cauCa.cau.dich ? [Math.round(cauCa.cau.dich.x), Math.round(cauCa.cau.dich.y)] : null;
    else if (buoc === 'cho' && !toi.p) {
      const p = cauCa.viTriPhao();
      toi.p = p ? [Math.round(p.x), Math.round(p.y)] : null;
    } else if (buoc === 'khong') toi.p = null;
    if (buoc === 'len' && tt.id) {
      toi.n++;
      toi.c = tt.id;
      toi.cm = tt.cm ?? null;
      mang?.datTrangThai(ttToi(), true);
    }
  });
  let truoc = { x: nv.x, y: nv.y };
  let tMau = 0; // giây từ lần lấy mẫu trước (lấy mẫu trạng thái mỗi 0,1 giây, không mỗi khung)
  let tDoiChieu = 0;
  let dungYen = 0;
  let viHoSo = null;
  function ttToi(dt = 0) {
    let x = nv.x, y = nv.y;
    const duong = canh.T.duong;
    if (duong.length) ({ x, y } = duong[duong.length - 1]);
    else if (canh.dangDiPhim() && dt > 0) {
      // đi bằng phím: gửi điểm đón trước theo vận tốc vừa đo (1 rồi 0,5 giây), người nhận đi tới đó nên không giật cục
      const vx = (nv.x - truoc.x) / dt, vy = (nv.y - truoc.y) / dt;
      for (const t of [1, 0.5]) {
        if (!canh.chanDiDuoc(nv.x + vx * t, nv.y + vy * t)) continue;
        x = nv.x + vx * t;
        y = nv.y + vy * t;
        break;
      }
    }
    // o: chỗ đứng thật lúc gửi (x, y là đích), DO đo tốc độ theo o; mang.js không gửi lại chỉ vì o đổi
    return { x: Math.round(x), y: Math.round(y), h: nv.huong, b: toi.b, p: BUOC_CAU.has(toi.b) ? toi.p : null, c: toi.c, cm: toi.cm, n: toi.n, o: [Math.round(nv.x), Math.round(nv.y)] };
  }
  function hoSoToi() {
    return {
      ten: S.ten, dh: S.danhHieu, cap: S.cap, tp: S.trangPhuc, mat: S.mat || '', can: kieuCanTu(S.can, S.skin), ca: caDepNhat(),
      x: viHoSo ? viHoSo.x : Math.round(nv.x), y: viHoSo ? viHoSo.y : Math.round(nv.y), h: viHoSo ? viHoSo.h : nv.huong, v: 1,
      tc: suKien?.tcToi() ?? null, ...g.beCa.hoSo(), thu: g.thuCung?.hoSo() ?? null, xe: g.xe?.hoSo() ?? null,
    };
  }

  // mỗi khung (khiCapNhat của canh): gỡ người đã mờ hết; mỗi 0,1 giây đưa trạng thái và hồ sơ cho mang.js (mang.js chỉ gửi
  // khi đổi và khi tới lượt), cập nhật chỗ đứng trong hồ sơ khi dừng ở chỗ mới; mỗi giây đối chiếu danh sách với presence
  function capNhat(dt) {
    const M = canh.T.M;
    if (!M) return;
    if (dangRoi.size) {
      for (const q of dangRoi) {
        if (q.mo > 0) continue;
        dangRoi.delete(q);
        q.caSp.destroy();
        bongBc.get(q)?.el.remove();
        bongBc.delete(q);
        canh.boNguoi(q);
        datSoNguoi();
      }
    }
    if (!mang || !daVao || canh.T.chuyen) return;
    tMau += dt;
    tDoiChieu += dt;
    if (tDoiChieu > 1) {
      tDoiChieu = 0;
      for (const [id, hs] of mang.dsNguoi()) if (!ds.has(id)) themNguoi(id, hs);
    }
    if (tMau < 0.1) return;
    mang.datTrangThai(ttToi(tMau), false, !canh.T.duong.length && canh.dangDiPhim());
    const dichuyen = Math.hypot(nv.x - truoc.x, nv.y - truoc.y) > 1e-3;
    truoc = { x: nv.x, y: nv.y };
    dungYen = dichuyen ? 0 : dungYen + tMau;
    tMau = 0;
    if (dungYen > 2 && (!viHoSo || Math.hypot(viHoSo.x - nv.x, viHoSo.y - nv.y) > 70 * canh.tl() || viHoSo.h !== nv.huong)) viHoSo = { x: Math.round(nv.x), y: Math.round(nv.y), h: nv.huong };
    mang.datHoSo(hoSoToi());
  }

  // HTML theo cảnh (sau khi vẽ): bóng biểu cảm cạnh đầu, thẻ người theo người
  function veHtml() {
    const now = performance.now();
    const kk = k();
    for (const [ai, b] of bongBc) {
      const r = ai === nv ? nv : ai.nv;
      if (now > b.het || !r || r.destroyed) {
        b.el.remove();
        bongBc.delete(ai);
        continue;
      }
      b.el.hidden = !r.visible;
      if (b.el.hidden) continue;
      const d = r.dinhDau(canh.lopY);
      const s = canh.raManHinh(d.x, d.y);
      canh.datNhanMan(b.el, s.x + 34 * kk, s.y + 30 * kk);
    }
    viTriThe();
  }

  // Tới chỗ bạn: cùng map thì đứng cạnh, khác map thì đi xe rồi nhập map chung.
  function denMap({ map, ten }) {
    if (!mang || !canh.T.M) return 'khong';
    if (map !== idMang(canh.T.M)) {
      moi = { map, ten };
      return 'xe';
    }
    timBan = { ten: locTenMoi(ten), het: performance.now() + 20000 };
    denCanhBan();
    return 'cung-map';
  }

  return {
    mang,
    // Sau màn chào: nối vào map chung đang đứng.
    batDau() {
      daVao = true;
      datChip();
      vaoMapChung(canh.T.M);
    },
    khiChuyen(pha) {
      if (pha !== 'bat') return;
      xoaHet();
      mang?.roiMap();
    },
    khiDoiMap(M) {
      xoaHet();
      viHoSo = null;
      toi.p = null;
      datNguoiGia();
      vaoMapChung(M);
    },
    capNhatNguoi,
    capNhat,
    dsMin,
    veHtml,
    chat,
    // bấm vào người: người chơi khác thì mở thẻ
    bamNguoi(n) {
      if (!n.that || n.roi) return false;
      moThe(n);
      return true;
    },
    // phím 1-6: biểu cảm; Esc: đóng thẻ, bảng biểu cảm (trả về true nếu đã dùng phím)
    phim(e) {
      if (e.key === 'Escape' && (theDangMo || (bangBc && !bangBc.hidden))) {
        dongThe();
        if (bangBc) bangBc.hidden = true;
        return true;
      }
      const i = Number(e.key) - 1;
      if (!e.repeat && i >= 0 && i < D.bieuCam.length && /^Digit[1-9]$/.test(e.code)) {
        bieuCam(D.bieuCam[i].id);
        return true;
      }
      return false;
    },
    linkMoi, // { link, map }: link vào map chung đang đứng
    datSoNguoi,
    soNguoiThat: () => ds.size,
    duLieu: D,
    daVao: () => daVao,
    ketSuKien: (s) => { suKien = s; },
    guiSuKien: (m) => mang?.guiSuKien(m),
    ketBanBe: (b) => { banBe = b; },
    ketNha: (n) => { nha = n; },
    guiNha: (m) => mang?.guiNha(m) ?? { ok: true, mang: false },
    // vào lại map chung đang đứng (nhà riêng vừa biết uid chủ, vừa đổi quyền)
    vaoLai: () => vaoMapChung(canh.T.M),
    denMap,
    huyDenMap: () => { moi = null; },
    // thẻ người đang mở (ban-be.js vẽ lại hàng nút sau khi kết bạn, chặn)
    theDangMo: () => theDangMo?.q || null,
    veLaiThe: () => theDangMo && moThe(theDangMo.q),
    dongThe,
    // Cài đặt chat map tắt: ẩn ô/nút chat, không gửi hay nhận.
    apCaiDat(cd) {
      g.gui?.classList.toggle('tat-chat', cd.chatMap === false);
      if (cd.chatMap === false) $('#o-chat')?.setAttribute('hidden', '');
    },
    // kiểm tra tự động
    nguoiThat: () => [...ds.values()].map((q) => ({ id: q.phien, ten: q.hs.ten, x: Math.round(q.nv.x), y: Math.round(q.nv.y), buoc: q.cau.b, ca: q.caDien?.id || null, an: !q.nv.visible })),
    bieuCam,
  };
}
