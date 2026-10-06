// Trang quản trị (quan-tri/README.md): đăng nhập bằng tài khoản game qua Edge Function tai-khoan, rồi gọi RPC qt_*, tk_*.
// Phiên giữ trong sessionStorage riêng (không đụng phiên game ở localStorage). Mọi quyền kiểm ở máy chủ (rieng.kiem_qt).
import { TEN_MAP, taiDuLieu } from '../game/du-lieu.js';
import { HIEM } from '../game/bac-hiem.js';

const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const so = (n) => (n == null ? '' : Number(n).toLocaleString('vi-VN'));
const ngay = (t) => (t ? new Date(t).toLocaleDateString('vi-VN') : '');
const luc = (t) => (t ? new Date(t).toLocaleString('vi-VN', { dateStyle: 'short', timeStyle: 'short' }) : '');
const MAP_GAME = ['ben-ong-ba', 'pho-cau-son', 'doi-thong-thac-bac'];
const KHOA_PHIEN = 'xom-cau:quan-tri';
const CC = await fetch('../choi-chung/du-lieu.json', { cache: 'no-cache' }).then((r) => r.json());
const MC = CC.mayChu;
let phien = JSON.parse(sessionStorage.getItem(KHOA_PHIEN) || 'null');
let chon = null; // { uid, ten }
let DL = null; // { npc, vatPham, sinhVat, nhanVat }

// ---------- máy chủ ----------
async function tk(viec, than = {}) {
  const r = await fetch(`${MC.url}/functions/v1/tai-khoan`, { method: 'POST', headers: { apikey: MC.khoa, 'Content-Type': 'application/json' }, body: JSON.stringify({ viec, ...than }) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw Object.assign(new Error(j.loi || 'may-chu-ban'), { code: j.loi, lyDo: j.lyDo });
  return j;
}
function giu(p) {
  phien = p;
  if (p) sessionStorage.setItem(KHOA_PHIEN, JSON.stringify(p));
  else sessionStorage.removeItem(KHOA_PHIEN);
}
async function token() {
  if (!phien) throw new Error('chua-dang-nhap');
  if (phien.expires_at * 1000 < Date.now() + 60000) {
    const m = await tk('lam-moi', { phien: phien.refresh_token }).catch((e) => { giu(null); hienDangNhap(); throw e; });
    giu({ ...m, ten: phien.ten });
  }
  return phien.access_token;
}
async function rpc(ten, args = {}) {
  const r = await fetch(`${MC.url}/rest/v1/rpc/${ten}`, {
    method: 'POST', headers: { apikey: MC.khoa, Authorization: `Bearer ${await token()}`, 'Content-Type': 'application/json' }, body: JSON.stringify(args),
  });
  const j = await r.json().catch(() => null);
  if (!r.ok) throw new Error(j?.message === 'khong-co-quyen' ? 'Không có quyền' : j?.message || `Lỗi ${r.status}`);
  return j;
}
const baoKq = (el, chu, sai = false) => { el.textContent = chu; el.classList.toggle('sai', sai); };
async function lam(el, f, xong) {
  try { const kq = await f(); baoKq(el, typeof xong === 'function' ? xong(kq) : xong); } catch (e) { baoKq(el, e.message, true); }
}

// ---------- đăng nhập ----------
function hienDangNhap(loi = '') {
  $('#dang-nhap').hidden = false;
  $('#trang').hidden = true;
  $('#thoat').hidden = true;
  $('#ai').textContent = '';
  $('#dn-loi').textContent = loi;
}
async function vao() {
  if (!(await rpc('la_quan_tri'))) {
    await tk('dang-xuat', { phien: phien.refresh_token }).catch(() => {});
    giu(null);
    return hienDangNhap('Không có quyền: tài khoản này chưa được cấp quyền quản trị.');
  }
  $('#dang-nhap').hidden = true;
  $('#trang').hidden = false;
  $('#thoat').hidden = false;
  $('#ai').textContent = phien.ten;
  DL ||= await taiDuLieu().then(async (d) => ({ ...d, nhanVat: await fetch('../nhan-vat/du-lieu.json').then((r) => r.json()).catch(() => ({ do: {} })) }));
  dungQua();
  timNguoi();
}
$('#f-dang-nhap').addEventListener('submit', async (e) => {
  e.preventDefault();
  const ten = $('#dn-ten').value.trim().toLowerCase();
  try {
    const m = await tk('dang-nhap', { ten, matKhau: $('#dn-mk').value });
    giu({ ...m, ten });
    $('#dn-mk').value = '';
    await vao();
  } catch (err) {
    $('#dn-loi').textContent = err.code === 'dang-nhap-sai' ? 'Sai tên hoặc mật khẩu.' : err.code === 'qua-nhanh' ? 'Thử quá nhiều lần, chờ 15 phút.' : err.code === 'bi-khoa' ? `Tài khoản bị khoá: ${err.lyDo || ''}` : err.message;
  }
});
$('#thoat').addEventListener('click', async () => {
  if (phien) await tk('dang-xuat', { phien: phien.refresh_token }).catch(() => {});
  giu(null);
  hienDangNhap();
});

// ---------- thẻ ----------
const taiThe = { 'nguoi-choi': () => timNguoi(), 'xu-ly': () => taiTin(), qua: () => taiQua(), 'su-kien': () => taiCauHinh(), loi: () => taiLoi(), 'thong-ke': () => taiTk(), 'kinh-te': () => taiKt(), 'nhat-ky': () => taiNk() };
$('#tab').addEventListener('click', (e) => {
  const b = e.target.closest('button[data-tab]');
  if (!b) return;
  for (const x of $('#tab').children) x.classList.toggle('bat', x === b);
  for (const s of document.querySelectorAll('.phan')) s.hidden = s.id !== `t-${b.dataset.tab}`;
  taiThe[b.dataset.tab]?.();
});
function bang(el, cot, hang, onChon) {
  el.innerHTML = `<thead><tr>${cot.map((c) => `<th>${c}</th>`).join('')}</tr></thead><tbody>${hang.map((h, i) => `<tr data-i="${i}">${h.map((o) => `<td${typeof o === 'number' ? ' class="so"' : ''}>${typeof o === 'number' ? so(o) : o ?? ''}</td>`).join('')}</tr>`).join('') || `<tr><td colspan="${cot.length}" class="mo">Không có gì.</td></tr>`}</tbody>`;
  if (onChon) el.onclick = (e) => {
    const tr = e.target.closest('tbody tr[data-i]');
    if (!tr || e.target.closest('button')) return;
    for (const x of el.querySelectorAll('tr.chon')) x.classList.remove('chon');
    tr.classList.add('chon');
    onChon(Number(tr.dataset.i));
  };
}

// ---------- người chơi ----------
let dsNguoi = [];
async function timNguoi() {
  try { dsNguoi = await rpc('qt_nguoi_choi', { p_tim: $('#tim').value }); } catch (e) { $('#bang-nguoi').innerHTML = `<tr><td class="loi">${esc(e.message)}</td></tr>`; return; }
  bang($('#bang-nguoi'), ['Tên', 'Tạo', 'Lưu cuối', 'Cấp', 'Xu', 'Loài', 'Nhà', ''], dsNguoi.map((n) => [
    `<b>${esc(n.ten || '(chưa đặt)')}</b> ${n.tai_khoan ? `<span class="chip">${esc(n.tai_khoan)}</span>` : '<span class="chip khach">khách</span>'}`,
    ngay(n.tao), luc(n.cuoi_luu), n.cap, n.xu, n.so_loai, n.nha ? `Cấp ${n.nha}` : '', n.bi_khoa ? '<span class="chip do">khoá</span>' : '',
  ]), (i) => chonNguoi(dsNguoi[i]));
}
$('#f-tim').addEventListener('submit', (e) => { e.preventDefault(); timNguoi(); });
const tenLoai = (id) => DL.sinhVat[id]?.ten || id;
const tenDo = (id) => Object.values(DL.nhanVat.do || {}).flat().find((d) => d.id === id)?.ten || id;
const tenVp = (ds, id) => ds.find((x) => x.id === id)?.ten || id;
async function chonNguoi(n) {
  chon = { uid: n.uid, ten: n.ten || n.tai_khoan || n.uid.slice(0, 8) };
  $('#xl-nguoi').innerHTML = `<b>${esc(chon.ten)}</b> ${n.tai_khoan ? `(${esc(n.tai_khoan)})` : '(khách)'} ${n.bi_khoa ? `<span class="chip do">đang khoá${n.den_luc ? ` tới ${luc(n.den_luc)}` : ''}</span> ${esc(n.ly_do || '')}` : ''}`;
  $('#qua-nguoi').textContent = chon.ten;
  $('#xl-ten').value = n.ten || '';
  const el = $('#chi-tiet');
  el.innerHTML = '<p class="mo">Đang tải...</p>';
  let c;
  try { c = await rpc('qt_chi_tiet', { p_uid: n.uid }); } catch (e) { el.innerHTML = `<p class="loi">${esc(e.message)}</p>`; return; }
  const S = c.ban_luu?.du || {};
  const VP = DL.vatPham;
  const dong = (k, v) => (v === '' || v == null ? '' : `<dt>${k}</dt><dd>${v}</dd>`);
  const chips = (ds) => (ds.length ? `<span class="danh">${ds.map((x) => `<span class="chip">${esc(x)}</span>`).join('')}</span>` : '');
  const gio = Array.isArray(S.gio) ? S.gio : [];
  const soMoi = Object.entries(S.soMoi || {}).filter(([, v]) => v > 0).map(([id, v]) => `${tenVp(VP.moi, id)} ${v}`);
  const vatLieu = Object.entries(S.vatLieu || {}).filter(([, v]) => v > 0).map(([id, v]) => `${tenVp(VP.vatLieu, id)} ${v}`);
  el.innerHTML = `<h2>${esc(chon.ten)}</h2><dl class="tom">
    ${dong('UID', `<code>${esc(c.uid)}</code>`)}${dong('Tài khoản', esc(c.tai_khoan || 'khách'))}${dong('Tạo', luc(c.tao))}
    ${dong('Lưu cuối', c.ban_luu ? `${luc(c.ban_luu.luc)} (bản ${c.ban_luu.phien_ban})` : 'chưa có bản lưu')}
    ${dong('Khoá', c.khoa ? `<span class="chip do">đang khoá</span> ${esc(c.khoa.ly_do || '')} ${c.khoa.den_luc ? `tới ${luc(c.khoa.den_luc)}` : '(tới khi mở)'}` : 'không')}
    ${dong('Cấp', S.cap != null ? `${so(S.cap)} (${so(S.kn)}/${so(S.knMax)} KN)` : '')}${dong('Xu', so(S.xu))}${dong('Thời gian câu', S.giayCau ? `${(S.giayCau / 3600).toFixed(1).replace('.', ',')} giờ` : '')}
    ${dong('Đang ở', esc(TEN_MAP[S.map] || S.map || ''))}${dong('Danh hiệu', esc(S.danhHieu || ''))}
    ${dong('Người mới', S.nguoiMoi ? `bước ${S.nguoiMoi.buoc}` : '')}
    ${dong('Giỏ', `${gio.length}/${S.gioToiDa || '?'} ${chips(gio.slice(0, 40).map((x) => `${tenLoai(x.id)}${x.cm ? ` ${x.cm}cm` : ''}`))}`)}
    ${dong('Sổ cá', `${(S.daMo || []).length}/${Object.keys(DL.sinhVat).length} loài`)}
    ${dong('Cần', chips((S.canCo || []).map((id) => tenVp(VP.can, id))))}${dong('Mồi', chips(soMoi))}${dong('Vật liệu', chips(vatLieu))}
    ${dong('Đồ', `${(S.doCo || []).length} món ${chips((S.doCo || []).map(tenDo))}`)}
    ${dong('Xe', chips((S.xe?.co || []).map((id) => tenVp(VP.xe || [], id))))}
    ${dong('Thú cưng', chips((S.thuCung?.co || []).map((id) => tenVp(VP.banDongHanh || [], id))))}
    ${dong('Nhà', c.nha ? `Cấp ${c.nha.cap}, ${c.nha.so_mon} món, quyền ${esc(c.nha.quyen)}` : S.nha ? `Cấp ${S.nha.cap}` : 'chưa có')}
    ${dong('Quà đã nhận', so(c.qua))}
  </dl>`;
}

// ---------- xử lý ----------
const canChon = (el) => { if (!chon) { baoKq(el, 'Chọn người ở thẻ Người chơi trước.', true); return false; } return true; };
$('#xl-khoa').addEventListener('click', () => {
  const el = $('#xl-kq');
  if (!canChon(el)) return;
  const d = Number($('#xl-han').value);
  lam(el, () => rpc('qt_khoa', { p_uid: chon.uid, p_ly_do: $('#xl-ly-do').value.trim(), p_den: d ? new Date(Date.now() + d * 86400000).toISOString() : null }), `Đã khoá ${chon.ten}.`);
});
$('#xl-mo').addEventListener('click', () => { const el = $('#xl-kq'); if (canChon(el)) lam(el, () => rpc('qt_mo_khoa', { p_uid: chon.uid }), `Đã mở khoá ${chon.ten}.`); });
$('#xl-doi-ten').addEventListener('click', () => {
  const el = $('#xl-kq');
  if (canChon(el)) lam(el, () => rpc('qt_doi_ten', { p_uid: chon.uid, p_ten: $('#xl-ten').value }), 'Đã đổi tên (game của người đó đổi trong 5 phút).');
});
for (const [id, loai] of [['#xl-xoa-chat', 'chat'], ['#xl-xoa-loa', 'loa']]) {
  $(id).addEventListener('click', () => {
    const el = $('#xl-kq');
    if (!canChon(el) || !confirm(`Xoá mọi tin ${loai} của ${chon.ten}?`)) return;
    lam(el, () => rpc('qt_xoa_tin', { p_loai: loai, p_uid: chon.uid }), (n) => `Đã xoá ${n} tin.`).then(taiTin);
  });
}
async function taiTin() {
  let t;
  try { t = await rpc('qt_tin', { p_uid: $('#xl-cua-nguoi').checked && chon ? chon.uid : null }); } catch (e) { $('#bang-tin').innerHTML = `<tr><td class="loi">${esc(e.message)}</td></tr>`; return; }
  const ds = [...t.chat.map((x) => ({ ...x, loai: 'chat', noi: x.t, cho: x.kenh })), ...t.loa.map((x) => ({ ...x, loai: 'loa', noi: x.qt ? x.tin : `${tenLoai(x.loai)} ${x.cm || ''}cm`, cho: x.map }))]
    .sort((a, b) => (a.luc < b.luc ? 1 : -1));
  bang($('#bang-tin'), ['Lúc', 'Người', 'Loại', 'Nội dung', 'Ở', ''], ds.map((x) => [
    luc(x.luc), esc(x.ten || ''), x.loai === 'loa' ? (x.qt ? '<span class="chip xanh">loa admin</span>' : 'loa') : 'chat', esc(x.noi), esc(x.cho || ''),
    `<button class="nut nho do" data-xoa="${x.loai}:${x.id}">Xoá</button>`,
  ]));
}
$('#xl-tai-tin').addEventListener('click', taiTin);
$('#xl-cua-nguoi').addEventListener('change', taiTin);
$('#bang-tin').addEventListener('click', (e) => {
  const b = e.target.closest('button[data-xoa]');
  if (!b) return;
  const [loai, id] = b.dataset.xoa.split(':');
  lam($('#xl-kq'), () => rpc('qt_xoa_tin', { p_loai: loai, p_id: Number(id) }), 'Đã xoá tin.').then(taiTin);
});

// ---------- quà ----------
let doChon = [];
function dungQua() {
  const VP = DL.vatPham;
  const o = (ds, lop) => ds.map((x) => `<label>${esc(x.ten)} <input type="number" min="0" max="9999" value="0" data-${lop}="${x.id}"></label>`).join('');
  $('#qua-moi').innerHTML = o(VP.moi, 'moi');
  $('#qua-vat-lieu').innerHTML = o(VP.vatLieu, 'vl');
  $('#qua-do-chon').innerHTML = Object.keys(VP.do).filter((id) => VP.do[id].phatHanh !== false).map((id) => `<option value="${id}">${esc(tenDo(id))}</option>`).join('');
  $('#xoay-map').innerHTML = MAP_GAME.map((id) => `<option value="${id}">${esc(TEN_MAP[id])}</option>`).join('');
}
const veDo = () => { $('#qua-do').innerHTML = doChon.map((id) => `<span class="chip">${esc(tenDo(id))}</span>`).join(' ') || 'Chưa chọn đồ.'; };
$('#qua-do-them').addEventListener('click', () => { const id = $('#qua-do-chon').value; if (id && !doChon.includes(id)) doChon.push(id); veDo(); });
$('#f-qua').addEventListener('submit', (e) => {
  e.preventDefault();
  const el = $('#qua-kq');
  const tat = document.querySelector('input[name="qua-ai"]:checked').value === 'tat';
  if (!tat && !canChon(el)) return;
  const nd = {};
  const xu = Math.floor(Number($('#qua-xu').value) || 0);
  if (xu > 0) nd.xu = xu;
  const gom = (sel, k) => {
    const o = {};
    for (const i of document.querySelectorAll(sel)) if (Number(i.value) > 0) o[i.dataset[k]] = Math.floor(Number(i.value));
    return Object.keys(o).length ? o : null;
  };
  const moi = gom('[data-moi]', 'moi');
  const vl = gom('[data-vl]', 'vl');
  if (moi) nd.moi = moi;
  if (vl) nd.vatLieu = vl;
  if (doChon.length) nd.do = doChon;
  if (!Object.keys(nd).length) return baoKq(el, 'Quà trống.', true);
  const han = Number($('#qua-han').value);
  if (tat && !confirm('Gửi quà này cho MỌI người chơi?')) return;
  lam(el, () => rpc('qt_tang_qua', { p_uid: tat ? null : chon.uid, p_noi_dung: nd, p_loi_nhan: $('#qua-loi').value.trim(), p_het_han: han ? new Date(Date.now() + han * 86400000).toISOString() : null }),
    `Đã gửi quà cho ${tat ? 'mọi người' : chon.ten}; game nhận lúc vào hoặc trong 5 phút.`).then(() => { doChon = []; veDo(); taiQua(); });
});
const chuQua = (nd) => [nd.xu ? `${so(nd.xu)} xu` : '', ...Object.entries(nd.moi || {}).map(([id, n]) => `${n} ${tenVp(DL.vatPham.moi, id)}`),
  ...Object.entries(nd.vatLieu || {}).map(([id, n]) => `${n} ${tenVp(DL.vatPham.vatLieu, id)}`), ...(nd.do || []).map(tenDo), nd.doiTen ? `đổi tên: ${nd.doiTen}` : ''].filter(Boolean).join(', ');
async function taiQua() {
  try {
    const ds = await rpc('qt_ds_qua');
    bang($('#bang-qua'), ['Lúc', 'Cho', 'Quà', 'Lời nhắn', 'Đã nhận', 'Hết hạn'], ds.map((q) => [luc(q.luc), q.uid ? esc(q.ten || q.uid.slice(0, 8)) : '<b>mọi người</b>', esc(chuQua(q.noi_dung)), esc(q.loi_nhan || ''), q.da_nhan, luc(q.het_han)]));
  } catch (e) { $('#bang-qua').innerHTML = `<tr><td class="loi">${esc(e.message)}</td></tr>`; }
}

// ---------- loa ----------
$('#f-loa').addEventListener('submit', (e) => {
  e.preventDefault();
  lam($('#loa-kq'), () => rpc('qt_loa', { p_khu: $('#loa-khu').value, p_tin: $('#loa-tin').value }), 'Đã phát loa.').then(() => { if (!$('#loa-kq').classList.contains('sai')) $('#loa-tin').value = ''; });
});

// ---------- sự kiện ----------
async function taiCauHinh() {
  const r = await fetch(`${MC.url}/rest/v1/cau_hinh?select=khoa,gia_tri,luc`, { headers: { apikey: MC.khoa, Authorization: `Bearer ${await token()}` } });
  const ds = r.ok ? await r.json() : [];
  for (const k of ['nuoc_xoay', 'nhan_xu_ban', 'bao_tri']) {
    const g = ds.find((x) => x.khoa === k)?.gia_tri;
    const con = g?.den && Date.parse(g.den) > Date.now();
    const mo = !g ? 'Đang tắt.' : !con && g.den ? `Đã hết (${luc(g.den)}).`
      : k === 'nuoc_xoay' ? `Đang bật ở ${TEN_MAP[g.map] || g.map} tới ${luc(g.den)}.`
        : k === 'nhan_xu_ban' ? `Đang bật x${g.he_so} tới ${luc(g.den)}.` : `Đang hiện: "${g.tin}" tới ${luc(g.den)}.`;
    baoKq(document.querySelector(`[data-kq="${k}"]`), mo);
  }
}
const datCH = (k, v) => lam(document.querySelector(`[data-kq="${k}"]`), () => rpc('qt_dat_cau_hinh', { p_khoa: k, p_gia_tri: v }), 'Đã lưu.').then(taiCauHinh);
const den = (phut) => new Date(Date.now() + phut * 60000).toISOString();
$('#f-xoay').addEventListener('submit', (e) => { e.preventDefault(); datCH('nuoc_xoay', { map: $('#xoay-map').value, tu: new Date().toISOString(), den: den(Number($('#xoay-phut').value) || 30) }); });
$('#f-nhan').addEventListener('submit', (e) => { e.preventDefault(); datCH('nhan_xu_ban', { he_so: Number($('#nhan-so').value), den: den(Number($('#nhan-phut').value) || 60) }); });
$('#f-bao-tri').addEventListener('submit', (e) => { e.preventDefault(); if ($('#bt-tin').value.trim()) datCH('bao_tri', { tin: $('#bt-tin').value.trim(), den: den((Number($('#bt-gio').value) || 6) * 60) }); });
document.querySelectorAll('[data-tat]').forEach((b) => b.addEventListener('click', () => datCH(b.dataset.tat, null)));

// ---------- lỗi ----------
let dsLoi = [];
async function taiLoi() {
  try { dsLoi = await rpc('qt_loi', { p_ngay: Number($('#loi-ngay').value) }); } catch (e) { $('#bang-loi').innerHTML = `<tr><td class="loi">${esc(e.message)}</td></tr>`; return; }
  bang($('#bang-loi'), ['Lỗi', 'Lần', 'Người', 'Phiên bản', 'ĐT/MT', 'Map', 'Lần cuối'], dsLoi.map((l) => [
    esc(l.tin.slice(0, 140)), l.lan, l.nguoi, esc((l.phien_ban || []).slice(0, 3).join(', ')), `${l.dien_thoai}/${l.may_tinh}`, esc((l.map || []).map((m) => TEN_MAP[m] || m).join(', ')), luc(l.cuoi),
  ]), async (i) => {
    const el = $('#loi-chi-tiet');
    try {
      const ds = await rpc('qt_loi_chi_tiet', { p_dau: dsLoi[i].dau });
      el.innerHTML = `<h2>Chi tiết</h2><pre>${esc(dsLoi[i].tin)}</pre>${ds.map((r) => `<p><b>${luc(r.cuoi)}</b> · ${esc(r.ten || (r.uid ? r.uid.slice(0, 8) : 'chưa phiên'))} · ${r.dem} lần · ${esc(TEN_MAP[r.map] || r.map || '')} · ${esc(r.thiet_bi?.loai || '')} ${r.thiet_bi?.w || ''}x${r.thiet_bi?.h || ''} DPR ${r.thiet_bi?.dpr || ''} · ${esc(r.thiet_bi?.ua || '')} · bản ${esc(r.phien_ban || '')}</p>${r.stack ? `<pre>${esc(r.stack)}</pre>` : ''}`).join('')}`;
    } catch (e) { el.innerHTML = `<p class="loi">${esc(e.message)}</p>`; }
  });
}
$('#loi-tai').addEventListener('click', taiLoi);
$('#loi-ngay').addEventListener('change', taiLoi);

// ---------- nhật ký ----------
async function taiNk() {
  try {
    const ds = await rpc('qt_nhat_ky');
    bang($('#bang-nk'), ['Lúc', 'Ai', 'Việc', 'Chi tiết'], ds.map((n) => [luc(n.luc), esc(n.ai), esc(n.viec), `<code>${esc(JSON.stringify(n.chi_tiet))}</code>`]));
  } catch (e) { $('#bang-nk').innerHTML = `<tr><td class="loi">${esc(e.message)}</td></tr>`; }
}

// ---------- thống kê: biểu đồ SVG tự vẽ ----------
const MAU = { a: 'var(--nuoc)', b: 'var(--cam)', c: 'var(--vang)' };
// cột đứng: ds [{ nhan, gt: [số...] }], mau [màu từng chuỗi]
function cot(ds, mau = [MAU.a, MAU.b]) {
  if (!ds.length) return '<p class="mo">Chưa có số liệu.</p>';
  const W = 400, H = 150, T = 12, B = 20, L = 34;
  const max = Math.max(1, ...ds.flatMap((d) => d.gt.map((v) => Number(v) || 0)));
  const bw = (W - L) / ds.length;
  const k = ds[0].gt.length;
  const thanh = ds.map((d, i) => d.gt.map((v, j) => {
    const h = ((Number(v) || 0) / max) * (H - T - B);
    const w = Math.min(28, Math.max(2, (bw * 0.8) / k));
    const x = L + i * bw + (bw - w * k) / 2 + j * w;
    return `<rect x="${x.toFixed(1)}" y="${(H - B - h).toFixed(1)}" width="${(w - 1).toFixed(1)}" height="${h.toFixed(1)}" fill="${mau[j]}" stroke="var(--vien)" stroke-width="0.6"><title>${esc(d.nhan)}: ${so(v)}</title></rect>`;
  }).join('')).join('');
  const buoc = Math.ceil(ds.length / 10);
  const nhan = ds.map((d, i) => (i % buoc ? '' : `<text x="${(L + i * bw + bw / 2).toFixed(1)}" y="${H - 6}" text-anchor="middle">${esc(d.nhan)}</text>`)).join('');
  return `<svg class="bd" viewBox="0 0 ${W} ${H}"><line x1="${L}" y1="${H - B}" x2="${W}" y2="${H - B}" stroke="var(--vien)"/><text x="${L - 4}" y="${T + 4}" text-anchor="end">${so(Math.round(max))}</text><text x="${L - 4}" y="${H - B}" text-anchor="end">0</text>${thanh}${nhan}</svg>`;
}
// thanh ngang: ds [{ nhan, gt, mau?, phu? }]
function ngang(ds) {
  if (!ds.length) return '<p class="mo">Chưa có số liệu.</p>';
  const W = 400, R = 20, L = 120;
  const max = Math.max(1, ...ds.map((d) => Number(d.gt) || 0));
  const H = ds.length * R + 4;
  return `<svg class="bd" viewBox="0 0 ${W} ${H}">${ds.map((d, i) => {
    const w = ((Number(d.gt) || 0) / max) * (W - L - 110);
    return `<text x="${L - 6}" y="${i * R + 14}" text-anchor="end">${esc(d.nhan)}</text><rect x="${L}" y="${i * R + 3}" width="${Math.max(1, w).toFixed(1)}" height="${R - 6}" fill="${d.mau || MAU.a}" stroke="var(--vien)" stroke-width="0.6"/><text x="${(L + w + 5).toFixed(1)}" y="${i * R + 14}">${so(d.gt)}${d.phu ? ` · ${esc(d.phu)}` : ''}</text>`;
  }).join('')}</svg>`;
}
const giai = (ds) => `<div class="chu-giai">${ds.map(([t, m]) => `<span><i style="background:${m}"></i>${t}</span>`).join('')}</div>`;
const theTk = (tieuDe, than) => `<div class="the"><h2>${tieuDe}</h2>${than}</div>`;
const dm = (d) => { const [, m, n] = String(d).split('-'); return `${n}/${m}`; };
const pt = (a, b) => (a == null || !b ? '-' : `${Math.round((a / b) * 100)}%`);
// màn đang mở lúc xu giảm (van-hanh.js sự kiện mua)
const TEN_MAN = { cho: 'Chợ', khac: 'Khác', 'tu-do': 'Tủ đồ', 'can-cau': 'Cần câu', 'be-ca': 'Bể cá', nha: 'Nhà', xe: 'Xe', 'thu-cung': 'Thú cưng', 'quan-nuoc': 'Quán nước' };
// đủ mọi ngày trong khoảng (giờ VN), ngày không có số liệu là 0
const ngayVn = (t) => new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Ho_Chi_Minh' }).format(t);
const duNgay = (ds, n, f) => {
  const theo = new Map(ds.map((d) => [d.d, d]));
  return Array.from({ length: n }, (_, i) => ngayVn(Date.now() - (n - 1 - i) * 86400000)).map((d) => ({ nhan: dm(d), gt: f(theo.get(d) || {}) }));
};
async function taiTk() {
  const n = Number($('#tk-ngay').value);
  const el = $('#tk');
  el.innerHTML = '<p class="mo">Đang tải...</p>';
  let r;
  try {
    r = Object.fromEntries(await Promise.all(['tk_nguoi_choi', 'tk_giu_chan', 'tk_thoi_gian', 'tk_pheu', 'tk_map', 'tk_kinh_te', 'tk_cau_ca', 'tk_ky_thuat']
      .map(async (f) => [f.slice(3), await rpc(f, { p_ngay: f === 'tk_giu_chan' ? Math.max(n, 14) : n })])));
  } catch (e) { el.innerHTML = `<p class="loi">${esc(e.message)}</p>`; return; }
  const nc = r.nguoi_choi;
  const homNay = nc.ngay.at(-1) || {};
  const buocNm = Object.values(DL.npc).flatMap((x) => x.nhiemVu || []).filter((v) => v.loai === 'nguoiMoi');
  const pheu = new Map(r.pheu.buoc.map((b) => [b.buoc, b.nguoi]));
  const thuTu = [...buocNm.map((v) => v.id), ...r.pheu.buoc.map((b) => b.buoc).filter((id) => !buocNm.some((v) => v.id === id))];
  const may = (m) => (m === 'dien-thoai' ? 'Điện thoại' : m === 'may-tinh' ? 'Máy tính' : m);
  el.innerHTML = [
    theTk('Người chơi', `<div class="chi-so"><div><b>${so(nc.online)}</b><span>đang online</span></div><div><b>${so(homNay.dau)}</b><span>chơi hôm nay</span></div><div><b>${so(homNay.dang_ky)}</b><span>đăng ký hôm nay</span></div><div><b>${so(nc.tong_tai_khoan)}</b><span>tổng tài khoản</span></div></div>
      ${giai([['Người chơi (DAU)', MAU.a], ['Người mới', MAU.c], ['Đăng ký', MAU.b]])}${cot(nc.ngay.map((d) => ({ nhan: dm(d.d), gt: [d.dau, d.moi, d.dang_ky] })), [MAU.a, MAU.c, MAU.b])}
      <p class="mo">Mỗi tuần: ${nc.tuan.map((w) => `tuần ${dm(w.tuan)}: <b>${so(w.n)}</b>`).join(' · ') || 'chưa có'}</p>`),
    theTk('Giữ chân (theo ngày đăng ký)', `<table class="bang"><thead><tr><th>Ngày</th><th>Đăng ký</th><th>Quay lại ngày 1</th><th>Quay lại ngày 7</th></tr></thead><tbody>${r.giu_chan.map((g) => `<tr><td>${dm(g.d)}</td><td class="so">${g.so}</td><td class="so">${pt(g.d1, g.so)}</td><td class="so">${pt(g.d7, g.so)}</td></tr>`).join('') || '<tr><td colspan="4" class="mo">Chưa có đăng ký mới.</td></tr>'}</tbody></table>`),
    theTk('Thời gian chơi trung bình (phút/người/ngày)', cot(duNgay(r.thoi_gian, n, (d) => [d.phut || 0]), [MAU.a])),
    theTk('Phễu người mới', `<p class="mo">Vào lần đầu: <b>${so(r.pheu.moi)}</b> · đăng ký: <b>${so(r.pheu.dang_ky)}</b></p>${ngang(thuTu.filter((id) => pheu.has(id)).map((id) => ({ nhan: id, gt: pheu.get(id), phu: pt(pheu.get(id), r.pheu.moi) })))}`),
    theTk('Map đông nhất', ngang(r.map.map((m) => ({ nhan: TEN_MAP[m.map] || m.map, gt: m.nguoi, phu: `${so(m.luot_cau)} lượt câu` })))),
    theTk('Kinh tế (xu)', `${giai([['Kiếm (bán)', MAU.a], ['Tiêu (mua)', MAU.b]])}${cot(duNgay(r.kinh_te.ngay, n, (d) => [d.kiem || 0, d.tieu || 0]))}
      <h3>Tiêu theo chỗ</h3>${ngang(r.kinh_te.mua.map((m) => ({ nhan: TEN_MAN[m.loai] || m.loai, gt: m.xu, mau: MAU.b, phu: `${m.lan} lần` })))}
      <h3>Top 10 nhiều xu (soát gian lận)</h3><table class="bang"><tbody>${r.kinh_te.top.map((t) => `<tr><td>${esc(t.ten || t.uid.slice(0, 8))}</td><td class="so">${so(t.xu)} xu</td><td class="so">cấp ${t.cap ?? '?'}</td><td>${luc(t.luc)}</td></tr>`).join('')}</tbody></table>`),
    theTk('Câu cá', `${ngang(Object.keys(HIEM).filter((b) => r.cau_ca.bac[b]).map((b) => ({ nhan: HIEM[b], gt: r.cau_ca.bac[b], mau: `var(--r-${b})` })))}
      <h3>Huyền Thoại, Thần Thoại gần đây: ${r.cau_ca.hiem.length}</h3><p>${r.cau_ca.hiem.map((h) => `<span class="chip" style="background:var(--r-${h.bac})">${esc(tenLoai(h.loai))}</span> ${esc(h.ten || '')} ${luc(h.luc)}`).join('<br>') || '<span class="mo">Chưa có.</span>'}</p>`),
    theTk('Kỹ thuật', `<table class="bang"><thead><tr><th>Máy</th><th>Tải xong (trung vị)</th><th>FPS (trung vị)</th><th>Mẫu</th></tr></thead><tbody>${r.ky_thuat.may.map((m) => `<tr><td>${esc(may(m.may))}</td><td class="so">${m.tai_ms != null ? `${(m.tai_ms / 1000).toFixed(1)} giây` : '-'}</td><td class="so">${m.fps ?? '-'}</td><td class="so">${m.so_tai}/${m.so_fps}</td></tr>`).join('') || '<tr><td colspan="4" class="mo">Chưa có.</td></tr>'}</tbody></table>
      <h3>Lỗi mỗi ngày</h3>${cot(duNgay(r.ky_thuat.loi, n, (d) => [d.lan || 0]), ['var(--do)'])}`),
  ].join('');
}
$('#tk-tai').addEventListener('click', taiTk);
$('#tk-ngay').addEventListener('change', taiTk);

// ---------- kinh tế máy chủ: dấu hiệu bất thường (qt_kt_bat_thuong, kt_nhat_ky, kt_ve, kt_nguoi.nhap) ----------
const tenNguoi = (n) => `${esc(n.ten || '(chưa đặt)')}${n.tai_khoan ? ` <span class="chip">${esc(n.tai_khoan)}</span>` : ''} <small class="mo">${esc(String(n.nguoi).slice(0, 8))}</small>`;
const doiChu = (o) => esc(Object.entries(o || {}).map(([k, v]) => `${k} ${so(v)}`).join(', '));
const PHAN_KT = [
  ['xu', 'Xu tăng nhiều nhất', ['Người', 'Xu nhận', 'Xu tiêu', 'Lệnh', 'Theo lệnh', 'Xu đang có'], (n) => [tenNguoi(n), n.xu, n.tieu, n.lan, doiChu(n.theo_lenh), n.xu_con]],
  ['quy', 'Cá Quý trở lên mỗi giờ', ['Người', 'Quý+', 'Cá lên', 'Giờ có câu', 'Mỗi giờ', 'Nhiều nhất 1 giờ'], (n) => [tenNguoi(n), n.quy, n.duoc, n.gio, Number(n.moi_gio), n.toi_da_1_gio]],
  ['bo', 'Vé bỏ, huỷ khi cá tốt (Hiếm trở lên)', ['Người', 'Vé', 'Vé bỏ', 'Vé cá tốt', 'Bỏ, huỷ cá tốt', 'Tỉ lệ'], (n) => [tenNguoi(n), n.ve, n.bo, n.ve_tot, n.bo_tot, `${n.ti_le}%`]],
  ['tu_choi', 'Từ chối theo lý do', ['Lý do', 'Lệnh', 'Lần', 'Người', 'Lần cuối'], (n) => [esc(n.loi || '?'), esc(n.lenh), n.lan, n.nguoi, luc(n.cuoi)]],
  ['tu_choi_nguoi', 'Bị từ chối nhiều nhất', ['Người', 'Lần', 'Lý do'], (n) => [tenNguoi(n), n.lan, doiChu(n.loi)]],
  ['nhap', 'Nhập bản lưu cũ (gốc / đã nhập)', ['Người', 'Lúc', 'Xu gốc', 'Xu nhập', 'Giờ câu', 'Cấp', 'Giỏ', 'Loài'], (n) => [`${tenNguoi(n)}${n.qt ? ' <span class="chip">quản trị</span>' : ''}`, luc(n.tao), n.xu_goc, n.xu_nhap, (n.giay_cau / 3600).toFixed(1), `${n.cap_goc} / ${n.cap_nhap}`, `${n.gio_goc} / ${n.gio_nhap}`, `${n.loai_goc} / ${n.loai_nhap}`]],
];
async function taiKt() {
  const el = $('#kt');
  let d;
  try { d = await rpc('qt_kt_bat_thuong', { p_khu: $('#kt-khu').value, p_gio: Number($('#kt-gio').value) }); } catch (e) { el.innerHTML = `<p class="loi">${esc(e.message)}</p>`; return; }
  el.innerHTML = PHAN_KT.map(([k, tieuDe]) => `<div class="the cuon"><h2>${tieuDe}</h2><table class="bang" data-kt="${k}"></table></div>`).join('');
  for (const [k, , cot, f] of PHAN_KT) bang(el.querySelector(`[data-kt="${k}"]`), cot, (d[k] || []).map(f));
}
$('#kt-tai').addEventListener('click', taiKt);
$('#kt-khu').addEventListener('change', taiKt);
$('#kt-gio').addEventListener('change', taiKt);

if (phien) vao().catch((e) => hienDangNhap(e.message));
else hienDangNhap();
