// VIỆC CỦA NPC ngoài cửa hàng (khoá trong npc/du-lieu.json, định dạng ở npc/README.md):
//   `doiRac`  đổi rác lấy quà (bác Lâm, trạm kiểm lâm Đồi Thông Thác Bạc): chọn rác thường trong giỏ, mỗi món bốc một món quà
//             theo trọng số `ts` của bảng `qua` (xu, mồi, đôi khi mồi hiếm); rác hiếm (`hiemHon`, như điện thoại vàng) đem ra chợ
//             bán, không đổi. Quà cộng bằng G.nhanThuong; khu máy chủ quyết thì máy chủ bốc và cộng (doi_rac).
//   `checkIn` chụp ảnh check-in (chị Thảo, khung trái tim bên vực thác): chụp vùng cảnh quanh người chơi (móc chupCanh của
//             choi.js) rồi mở màn Khoe ở thẻ "Ảnh check-in" (the-share.js vẽ thẻ 1080 x 1350 có mã QR mời).
// Màn "doi-rac" và các nút đăng ký vào gui-man.js bằng themMan; nút mở việc nằm trong hộp nói chuyện của NPC (VIEC_NPC).
// Chạy được ở mọi map: NPC nào có khoá thì có việc; ?npcThu=<id,id> (choi.js) gọi NPC đó tới cạnh chỗ xuất hiện để thử trước
// khi map của họ vào game.
import { HIEM } from './bac-hiem.js';
import { DUONG, anhIcon as ic } from './du-lieu.js';

export function taoViecNpc({ G, S, NPC, VP, chuHud, luuNgay, chupCanh, amThanh }) {
  const so = (n) => n.toLocaleString('vi-VN');
  const thamSo = (o) => JSON.stringify(o).replace(/"/g, '&quot;');
  const anhThe = (id) => `<img class="anh-the" src="${DUONG.sinhVat.the}${id}.webp" alt="" decoding="async">`;
  const dauNpc = (n) => `<canvas data-tp="${thamSo(n.tp)}" data-cat="dau"></canvas>`;
  const tenMoi = (id) => VP.moi.find((m) => m.id === id);

  // ---------- đổi rác ----------
  const chon = new Set(); // chỉ số món trong giỏ đang chọn
  const laRac = (c) => G.loai(c.id)?.hiem === 'rac';
  const doiDuoc = (c) => laRac(c) && !G.loai(c.id).hiemHon;
  // chữ một món quà: "6 xu", "3 giun đất"; icon của món
  const chuQua = (th) => [th.xu ? `${so(th.xu)} xu` : '', ...Object.entries(th.moi || {}).map(([id, n]) => `${n} ${(tenMoi(id)?.ten || id).toLowerCase()}`)].filter(Boolean).join(', ');
  const icQua = (th) => (th.xu ? 'xu' : tenMoi(Object.keys(th.moi || {})[0])?.icon || 'moi-giun');
  function bocQua(qua) {
    let r = Math.random() * qua.reduce((s, q) => s + q.ts, 0);
    for (const q of qua) if ((r -= q.ts) < 0) return q;
    return qua[qua.length - 1];
  }

  function veDoiRac({ npc, ketQua = null }) {
    const n = NPC[npc];
    const dr = n.doiRac;
    for (const i of [...chon]) if (!S.gio[i] || !doiDuoc(S.gio[i])) chon.delete(i);
    const ds = S.gio.map((c, i) => ({ c, i })).filter(({ c }) => laRac(c));
    const tongTs = dr.qua.reduce((s, q) => s + q.ts, 0);
    const hang = ds.map(({ c, i }) => {
      const l = G.loai(c.id);
      const nut = doiDuoc(c)
        ? `<button class="chip ${chon.has(i) ? 'bat' : ''}" data-lam="doi-rac-chon" data-i="${i}">${chon.has(i) ? 'Đã chọn' : 'Chọn'}</button>`
        : '<span class="chip-thong-tin">Đồ quý, ra chợ bán</span>';
      return `<div class="dong-hang ${chon.has(i) ? 'bat' : ''}" style="--mau: var(--r-${l.hiem})"><span class="khung-nho">${anhThe(c.id)}</span>
        <span><b>${l.ten}</b><small>${HIEM[l.hiem]}${l.hiemHon ? ' hiếm' : ''} · câu lúc ${c.luc}</small></span><span></span>${nut}</div>`;
    }).join('') || '<p class="meme">Giỏ chưa có rác nào. Câu được rác thì đem lại đây đổi quà nha.</p>';
    const bang = dr.qua.map((q) => `<div class="dong-qua ${q.hiem ? 'hiem' : ''}">${ic(icQua(q.thuong), 24)}<span>${chuQua(q.thuong)}</span><small>${Math.round((q.ts / tongTs) * 100) || '<1'}%</small></div>`).join('');
    const kq = ketQua ? `<p class="ket-qua-doi ${ketQua.hiem ? 'hiem' : ''}">Đổi <b>${ketQua.so}</b> món rác: ${ketQua.tom}${ketQua.hiem ? ' · <b>trúng mồi hiếm!</b>' : ''}</p>` : '';
    const coDoi = ds.filter(({ c }) => doiDuoc(c));
    return G.hop({
      lop: 'doi-rac', rong: 940, tieuDe: dr.tieuDe, icon: 'gio-ca',
      phu: `Giỏ có <b>${ds.length}</b> món rác · đang chọn <b>${chon.size}</b>`,
      than: `<div class="loi-ba">${dauNpc(n)}<p class="bong-noi">${dr.loi}</p></div>
        <div class="danh-sach">${hang}</div>
        <div class="hop chi-tiet"><h3>Quà mỗi món rác</h3>${bang}${kq}</div>`,
      chan: `<span class="phu">${dr.camOn}</span><div class="day-phai">
        <button class="nut-phu" data-lam="doi-rac-het" data-npc="${npc}" ${coDoi.length ? '' : 'disabled'}>Chọn hết</button>
        <button class="nut-chinh" data-lam="doi-rac-doi" data-npc="${npc}" ${chon.size ? '' : 'disabled'}>${chon.size ? `Đổi ${chon.size} món` : 'Đổi rác'}</button></div>`,
    });
  }

  // Khu máy chủ quyết: máy chủ bốc quà (doi_rac), chờ kết quả rồi mới báo; không thì bốc trên máy như cũ.
  function doi(npc) {
    const dr = NPC[npc]?.doiRac;
    const ds = [...chon].filter((i) => S.gio[i] && doiDuoc(S.gio[i])).sort((a, b) => b - a);
    if (!dr || !ds.length) return chuHud('Chọn rác trong giỏ trước nha');
    const hua = G.gui('doi_rac', { p_npc: npc, p_ids: ds.map((i) => S.gio[i].k).filter(Boolean) });
    for (const i of ds) S.gio.splice(i, 1);
    chon.clear();
    if (hua) {
      G.mo('doi-rac', { npc });
      hua.then((kq) => {
        if (!kq?.ok) return G.mo('doi-rac', { npc });
        for (const id of Object.keys(kq.moi || {})) if (!S.soMoi[S.moi]) S.moi = id;
        xong(npc, dr, kq.so, G.chuThuong({ xu: kq.xu, moi: kq.moi }), kq.hiem);
      });
      return;
    }
    const tong = { xu: 0, moi: {} };
    let hiem = false;
    for (let n = 0; n < ds.length; n++) {
      const q = bocQua(dr.qua);
      hiem ||= !!q.hiem;
      tong.xu += q.thuong.xu || 0;
      for (const [id, n] of Object.entries(q.thuong.moi || {})) tong.moi[id] = (tong.moi[id] || 0) + n;
    }
    xong(npc, dr, ds.length, G.nhanThuong(tong), hiem);
  }
  function xong(npc, dr, so, tom, hiem) {
    amThanh.phat(hiem ? 'duocHiem' : 'duoc', hiem ? { hiem: 'hiem' } : {});
    chuHud(`${dr.camOn} ${tom}`);
    luuNgay();
    G.mo('doi-rac', { npc, ketQua: { so, tom, hiem } });
  }

  G.themMan('doi-rac', 'Đổi rác', veDoiRac, {
    'doi-rac-mo': (el) => {
      chon.clear();
      G.mo('doi-rac', { npc: el.dataset.npc });
    },
    'doi-rac-chon': (el, tham) => {
      const i = Number(el.dataset.i);
      if (chon.has(i)) chon.delete(i);
      else chon.add(i);
      G.mo('doi-rac', { npc: tham.npc });
    },
    'doi-rac-het': (el, tham) => {
      S.gio.forEach((c, i) => doiDuoc(c) && chon.add(i));
      G.mo('doi-rac', { npc: tham.npc });
    },
    'doi-rac-doi': (el) => doi(el.dataset.npc),
    // ---------- check-in ----------
    'check-in': (el) => {
      const n = NPC[el.dataset.npc];
      const ci = n?.checkIn;
      const anh = ci && chupCanh();
      if (!anh) return chuHud('Máy ảnh chưa sẵn sàng, thử lại nha');
      amThanh.phat('moThe');
      const chuThich = ci.chuThich[Math.floor(Math.random() * ci.chuThich.length)] || '';
      G.mo('khoe', { tab: 'check-in', checkIn: { anh, chuThich, loi: ci.loi, npcTen: n.ten } });
    },
  });
}
