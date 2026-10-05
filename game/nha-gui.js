// GUI nhà riêng (nha.js, game/README.md mục 6 "Nhà riêng"), khung pixel bản cũ sẵn có (gui-man.js hop, chip, .o-vat, .dong-hang,
// .bang-ben), không thêm kiểu khung mới:
// - Cửa hàng cô Út: hai thẻ trong khung chợ (G.themNhomCho) `nha` (mua nhà cấp 1, nâng cấp lần lượt) và `noiThat` (đồ theo cấp nhà).
// - Nút trong nhà mình (thay nút câu, mồi, xe; lớp #gui.trong-nha): Trang trí, Nhà (màn `nha`: quyền vào nhà, TV, mời bạn).
// - Trang trí: bảng bên (kho nội thất), chọn món trong kho hoặc bấm món trong nhà để dời; bóng món theo chuột (máy tính) hoặc
//   theo chỗ chạm (điện thoại: chạm lần nữa đúng chỗ hoặc nút Đặt), viền xanh là đặt được, đỏ kèm lý do; Lật, Cất kho, Thôi.
import { DUONG } from './du-lieu.js';
import { BUOC_DAT, QUYEN, hinhMon, hopChan, lopMon } from './nha.js';

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const so = (n) => n.toLocaleString('vi-VN');
const ic = (ten, co = 24) => `<img class="px" src="${DUONG.icon}${ten}-${co}.png" data-icon="${ten}" data-co="${co}" alt="">`;
const anh = (id) => `<img class="anh-the" src="${DUONG.vatPham.the}${id}.webp" alt="" decoding="async">`;
export const TEN_QUYEN = { 'ban-be': 'Bạn bè', 'moi-nguoi': 'Mọi người', khoa: 'Khoá cửa' };
const TEN_NHOM = { giuong: 'Giường', ban: 'Bàn', ghe: 'Ghế', tu: 'Tủ, kệ', 'dien-tu': 'Đồ điện', 'trang-tri': 'Trang trí', tham: 'Thảm, chiếu', tranh: 'Treo tường' };
const MO_QUYEN = { 'ban-be': 'Chỉ bạn bè vào được (người bạn mời luôn vào được).', 'moi-nguoi': 'Ai cũng vào chơi được.', khoa: 'Không ai vào được, trừ người bạn vừa mời.' };

export function taoNhaGui({ G, S, nha, canh, khopPixel, chuHud }) {
  const $ = (s) => document.querySelector(s);
  const gui = $('#gui');
  const cham = () => window.matchMedia('(pointer: coarse)').matches;

  // ---------- cửa hàng cô Út ----------
  function veTheNha() {
    const co = S.nha?.cap || 0;
    const dong = nha.CAP.map((n) => {
      const soMon = [...nha.MON.values()].filter((m) => m.capNha <= n.cap).length;
      let nut;
      if (n.cap <= co) nut = n.cap === co ? '<button class="chip bat" data-lam="nha-ve">Dẫn tới nhà</button>' : '<span class="chip bat">Đã qua</span>';
      else if (n.cap === co + 1) nut = `<button class="chip" data-lam="${co ? 'nha-nang' : 'nha-mua'}" ${S.xu < n.gia ? 'disabled' : ''}>${co ? 'Nâng cấp' : 'Mua'} · ${so(n.gia)} xu</button>`;
      else nut = `<span class="chip-thong-tin">Lên cấp ${n.cap - 1} trước</span>`;
      return `<div class="dong-hang ${n.cap === co ? 'bat' : ''}"><span class="khung-nho">${ic('nha', 40)}</span>
        <span><b>${esc(n.ten)}</b><small>Cấp ${n.cap} · đặt được ${soMon} món nội thất</small></span><span></span>${nut}</div>`;
    }).join('');
    return {
      than: `<div class="danh-sach">${dong}</div>`,
      chan: `<span class="phu">${co ? 'Vào cổng <b>Xóm Nhà</b> ở Bến Cây Gạo để về nhà. Nâng cấp giữ nguyên đồ, món không vừa chỗ thì về kho.' : 'Mỗi người một nhà. Mua rồi vào cổng <b>Xóm Nhà</b> ở Bến Cây Gạo để về nhà.'}</span>`,
    };
  }
  function veTheNoiThat() {
    const co = S.nha?.cap || 0;
    const ds = [...nha.MON.values()].sort((a, b) => a.capNha - b.capNha || a.gia - b.gia);
    const o = ds.map((m) => {
      const khoa = m.capNha > co;
      const coSo = nha.soMon(m.id);
      const nut = !co ? '<span class="chip-thong-tin">Mua nhà trước</span>'
        : khoa ? `<span class="chip-thong-tin">Nhà cấp ${m.capNha}</span>`
          : `<button class="chip" data-lam="nt-mua" data-id="${m.id}" ${S.xu < m.gia ? 'disabled' : ''}>${so(m.gia)} xu</button>`;
      return `<div class="o-vat ${khoa ? 'chua-mo' : ''}"><span class="anh">${anh(m.id)}</span>
        <span class="chu"><b>${esc(m.ten)}</b><small>${TEN_NHOM[m.nhom] || ''}${coSo ? ` · có ${coSo}` : ''}</small>${nut}</span></div>`;
    }).join('');
    return {
      than: `<div class="luoi-o">${o}</div>`,
      chan: '<span class="phu">Đồ mua về nằm trong kho. Về nhà bấm <b>Trang trí</b> để đặt, dời, lật.</span>',
    };
  }
  G.themNhomCho('nha', 'Nhà', veTheNha);
  G.themNhomCho('noiThat', 'Nội thất', veTheNoiThat);

  // ---------- màn Nhà (trong nhà mình: quyền vào nhà, TV, mời bạn) ----------
  function veManNha(t = {}) {
    const n = S.nha;
    if (!n) {
      return G.hop({
        lop: 'nha', rong: 600, tieuDe: 'Nhà riêng', icon: 'nha',
        than: '<p class="meme">Bạn chưa có nhà. Ghé <b>cô Út Nội Thất</b> ở Phố Cầu Son mua nhà lá 15.000 xu nha!</p>',
        chan: '<div class="day-phai"><button class="nut-phu" data-dong>Đóng</button></div>',
      });
    }
    const c = nha.capNha(n.cap);
    const trong = nha.dangO()?.laChu;
    const tivi = trong && nha.tiviDangDat();
    const tv = !trong ? '<p class="meme">Về nhà rồi mới mở TV được.</p>'
      : !tivi ? '<p class="meme">Chưa có tivi. Mua ở <b>cô Út</b> rồi đặt trong nhà, xong dán link YouTube vào đây.</p>'
        : `<div class="o-link"><input id="tv-link" value="${n.tv ? `https://youtu.be/${n.tv.video}` : ''}" placeholder="Dán link YouTube" aria-label="Link YouTube" autocomplete="off"><button class="chip bat" data-lam="nha-tv">Phát</button>${n.tv ? '<button class="chip" data-lam="nha-tv-tat">Tắt</button>' : ''}</div>
          ${t.loiTv ? `<p class="loi-tv">${esc(t.loiTv)}</p>` : ''}<p class="meme">Khách trong nhà xem cùng lúc với bạn.</p>`;
    return G.hop({
      lop: 'nha', rong: 640, tieuDe: 'Nhà của bạn', icon: 'nha',
      phu: `<span class="chip-thong-tin">${esc(c.ten)} · cấp ${c.cap}</span>`,
      than: `${t.tv ? '' : `<div class="muc-nha"><div class="nhom-tieu-de">Ai được vào nhà</div>
          <div class="hang-chip">${QUYEN.map((q) => `<button class="chip ${n.quyen === q ? 'bat' : ''}" data-lam="nha-quyen" data-q="${q}">${TEN_QUYEN[q]}</button>`).join('')}</div>
          <p class="meme">${MO_QUYEN[n.quyen]} Tối đa 8 người trong nhà.</p></div>`}
        <div class="muc-nha"><div class="nhom-tieu-de">${ic('tv')}TV YouTube</div>${tv}</div>`,
      chan: `<span class="phu">Mời bạn: mở <b>Bạn bè</b>, bấm <b>Mời qua nhà</b> cạnh bạn đang chơi.</span><div class="day-phai"><button class="nut-phu" data-mo="ban-be">Bạn bè</button>${trong ? '<button class="nut-chinh" data-lam="nha-trang-tri">Trang trí</button>' : ''}</div>`,
    });
  }
  const veLaiCho = (tham) => G.mo('cho', { ...tham, taiCho: true });
  G.themMan('nha', 'Nhà của bạn', veManNha, {
    'nha-ve': () => { if (!S.nha || canh.T.chuyen) return; G.dong(); canh.batDauChuyen(nha.denNhaToi()); },
    'nha-mua': (el, tham) => { nha.muaNha(); veLaiCho(tham); },
    'nha-nang': (el, tham) => { nha.nangCap(); if (G.dangMo() === 'cho') veLaiCho(tham); },
    'nt-mua': (el, tham) => { nha.muaMon(el.dataset.id); veLaiCho(tham); },
    'nha-quyen': (el) => { nha.datQuyen(el.dataset.q); G.mo('nha'); },
    'nha-tv': () => {
      const ly = nha.datVideo($('#tv-link')?.value);
      if (ly) return G.mo('nha', { tv: true, loiTv: ly });
      G.dong();
      chuHud('Đang mở TV...');
    },
    'nha-tv-tat': () => { nha.tatVideo(); G.mo('nha'); },
    'nha-trang-tri': () => { G.dong(); batTrangTri(); },
  });

  // ---------- nút trong nhà (thay nút câu, mồi, xe) ----------
  const nutTrangTri = document.createElement('button');
  nutTrangTri.className = 'nut-cau nut-trang-tri';
  nutTrangTri.id = 'nut-trang-tri';
  nutTrangTri.dataset.chuThich = 'Trang trí nhà';
  nutTrangTri.textContent = 'Trang trí';
  nutTrangTri.hidden = true;
  const nutNha = document.createElement('button');
  nutNha.className = 'nut-tron-phu nut-nha';
  nutNha.id = 'nut-nha';
  nutNha.dataset.chuThich = 'Nhà của bạn, TV';
  nutNha.setAttribute('aria-label', 'Nhà của bạn');
  nutNha.innerHTML = ic('nha', 40);
  nutNha.hidden = true;
  $('#nut').after(nutTrangTri, nutNha);
  khopPixel(nutNha);
  nutTrangTri.addEventListener('click', () => { if (!G.dangMo()) (td.bat ? tatTrangTri() : ganTv() ? G.mo('nha', { tv: true }) : batTrangTri()); });
  nutNha.addEventListener('click', () => { if (!G.dangMo()) G.mo('nha'); });
  function datHud() {
    const n = nha.dangO();
    gui.classList.toggle('trong-nha', !!n);
    nutTrangTri.hidden = !n?.laChu;
    nutNha.hidden = !n?.laChu;
    nutTrangTri.classList.toggle('bat', td.bat);
    if (td.bat && !n?.laChu) tatTrangTri();
  }
  function ganTv() {
    if (td.bat || G.dangMo() || canh.T.chuyen || !nha.dangO()?.laChu) return false;
    const t = nha.tiviDangDat();
    if (!t) return false;
    const v = nha.dangO().noiThat[t.q.khoa], m = nha.MON.get(v.id);
    const x = Math.max(v.x - canh.nv.x, 0, canh.nv.x - v.x - m.kich[0]);
    const y = Math.max(v.y - canh.nv.y, 0, canh.nv.y - v.y - m.kich[1]);
    return Math.hypot(x, y) < 70;
  }
  function capNhat() {
    const tv = ganTv();
    const ten = tv ? 'Bật TV' : 'Trang trí';
    if (nutTrangTri.textContent !== ten) nutTrangTri.textContent = ten;
    nutTrangTri.classList.toggle('tv', tv);
    nutTrangTri.dataset.chuThich = tv ? 'Mở TV YouTube' : 'Trang trí nhà';
  }

  // ---------- trang trí ----------
  const td = { bat: false, chon: null }; // chon: { id, tu: 'kho' | chỉ số món đang dời, x, y, lat, daDat (đã có chỗ), ly }
  const bang = document.createElement('div');
  bang.className = 'bang-ben bang-trang-tri';
  bang.id = 'bang-trang-tri';
  bang.hidden = true;
  $('#bang-ben').after(bang);
  const kiem = (c) => nha.kiemCho(canh.T.M, S.nha.noiThat, nha.MON.get(c.id), c.x, c.y, { boQua: c.tu === 'kho' ? -1 : c.tu });
  // góc trên trái hộp chân khi tâm hộp chân ở điểm (px, py), bám lưới đặt
  function diemDat(id, px, py) {
    const [w, h] = nha.MON.get(id).kich;
    return { x: Math.round((px - w / 2) / BUOC_DAT) * BUOC_DAT, y: Math.round((py - h / 2) / BUOC_DAT) * BUOC_DAT };
  }
  function veBong() {
    const c = td.chon;
    if (!c?.daDat) return canh.datBongDat(null);
    const m = nha.MON.get(c.id);
    const hm = hinhMon(m, c.lat);
    const h = hopChan(m, c.x, c.y);
    canh.datBongDat({ url: hm.url, neo: hm.neo, x: c.x, y: h[3], lat: hm.lat, nen: lopMon(m) === 'nen', z: nha.zMon({ id: c.id, x: c.x, y: c.y }), hop: [h], ok: !c.ly });
  }
  function anMon(i, an) {
    const q = nha.vatDat(i);
    if (q && !q.sp.destroyed) q.sp.visible = !an;
  }
  // camera map nhà né bảng: bảng bên che mép phải, thanh gọn (đang cầm món) che mép dưới. Chỉ đo khi đổi kiểu bảng (hoặc đổi cỡ
  // màn, bảng trượt vào xong): chữ gợi ý đổi dòng làm thanh cao thấp, đo lại thì cảnh dịch dưới ngón tay giữa hai lần chạm
  let kieuChe = '';
  function datChe(doLai) {
    const kieu = bang.hidden ? '' : bang.classList.contains('gon') ? 'duoi' : 'phai';
    if (kieu === kieuChe && doLai !== true) return;
    kieuChe = kieu;
    if (!kieu) return canh.datVungChe();
    const r = bang.getBoundingClientRect();
    canh.datVungChe(kieu === 'duoi' ? { duoi: Math.max(0, innerHeight - r.top) } : { phai: Math.max(0, innerWidth - r.left) });
  }
  window.addEventListener('resize', () => { if (td.bat) datChe(true); });
  bang.addEventListener('animationend', (e) => { if (e.target === bang) datChe(true); }); // bảng trượt vào xong mới đúng chỗ
  function veBang() {
    gui.classList.toggle('dang-cam-mon', td.bat && !!td.chon); // điện thoại: ẩn HUD trên cho thấy tường khi cầm món (nha.css)
    if (!td.bat) {
      bang.hidden = true;
      bang.innerHTML = '';
      datChe();
      return;
    }
    const kho = Object.entries(S.khoNoiThat).filter(([id, n]) => n > 0 && nha.MON.has(id));
    const tong = kho.reduce((s, [, n]) => s + n, 0);
    const c = td.chon;
    const m = c && nha.MON.get(c.id);
    const goiY = !c ? '' : c.ly ? nha.LY[c.ly] : c.daDat ? (cham() ? 'Đặt được: chạm lần nữa hoặc bấm Đặt' : 'Đặt được: bấm để đặt') : cham() ? 'Bảng kho đóng, phòng dời lên cho dễ thấy. Chạm sàn đang thấy để chọn chỗ.' : 'Rê chuột lên sàn rồi bấm để đặt';
    const dangChon = c ? `<div class="dong-hang bat dong-chon"><span class="khung-nho">${anh(c.id)}</span>
        <span><b>${esc(m.ten)}</b><small class="${c.ly ? 'loi' : ''}">${goiY}</small></span></div>
        <div class="hang-chip">${cham() ? `<button class="chip bat" data-tt="dat" ${c.ly || !c.daDat ? 'disabled' : ''}>Đặt</button>` : ''}${m.xoay ? '<button class="chip" data-tt="lat">Lật</button>' : ''}${c.tu !== 'kho' ? '<button class="chip" data-tt="cat">Cất kho</button>' : ''}<button class="chip" data-tt="thoi">Thôi</button></div>`
      : `<p class="meme">${kho.length ? 'Chọn món trong kho để đặt. ' : ''}Bấm món trong nhà để dời, lật hay cất vào kho.</p>`;
    bang.innerHTML = `<div class="dau-bang"><b>${ic('trang-tri', 40)}<span class="tx-tieu-de">Trang trí</span></b><span class="hang-chip"><button class="chip vuong dong" data-tt="dong" aria-label="Đóng">×</button></span></div>
      <div class="chon-tt">${dangChon}</div>
      <div class="nhom-tieu-de">Kho nội thất <small>${tong} món</small></div>
      <div class="danh-sach-do">${kho.length ? `<div class="luoi-o">${kho.map(([id, n]) => `<button class="o-vat ${c?.tu === 'kho' && c.id === id ? 'bat' : ''}" data-tt="chon" data-id="${id}"><span class="anh">${anh(id)}</span><span class="chu"><b>${esc(nha.MON.get(id).ten)}</b><small>×${n}</small></span></button>`).join('')}</div>` : '<p class="meme">Kho trống. Ghé <b>cô Út</b> ở Phố Cầu Son sắm thêm đồ nha.</p>'}</div>`;
    bang.classList.toggle('gon', !!c);
    bang.hidden = false;
    khopPixel(bang);
    datChe();
  }
  function batTrangTri() {
    if (!nha.dangO()?.laChu) return;
    if (G.dangMoBen()) G.dongBen();
    td.bat = true;
    td.chon = null;
    veBang();
    datHud();
  }
  function boChon() {
    const c = td.chon;
    if (c && c.tu !== 'kho') anMon(c.tu, false);
    td.chon = null;
    canh.datBongDat(null);
  }
  function tatTrangTri() {
    boChon();
    td.bat = false;
    veBang();
    datHud();
  }
  function chonKho(id) {
    boChon();
    td.chon = { id, tu: 'kho', x: 0, y: 0, lat: false, daDat: false, ly: '' };
    // máy tính: bóng hiện ngay cạnh người, theo chuột sau đó; điện thoại: chờ chạm sàn
    if (!cham()) datCho(canh.nv.x, canh.nv.y - 30);
    veBang();
  }
  function chonMon(i) {
    boChon();
    const v = S.nha.noiThat[i];
    td.chon = { id: v.id, tu: i, x: v.x, y: v.y, lat: v.lat, daDat: true, ly: '' };
    anMon(i, true);
    td.chon.ly = kiem(td.chon);
    veBong();
    veBang();
  }
  // dời bóng tới tâm (px, py); trả true nếu chỗ đổi
  function datCho(px, py) {
    const c = td.chon;
    const p = diemDat(c.id, px, py);
    const doi = !c.daDat || p.x !== c.x || p.y !== c.y;
    Object.assign(c, p, { daDat: true });
    c.ly = kiem(c);
    veBong();
    return doi;
  }
  function datXuong() {
    const c = td.chon;
    if (!c?.daDat) return;
    const ly = nha.datMon(c.id, c.tu, c.x, c.y, c.lat);
    if (ly) {
      c.ly = ly;
      veBong();
      return veBang();
    }
    chuHud(`Đã đặt <b>${esc(nha.MON.get(c.id).ten)}</b>`);
    const con = c.tu === 'kho' && S.khoNoiThat[c.id] > 0;
    td.chon = null;
    canh.datBongDat(null);
    if (con) chonKho(c.id); // còn món cùng loại trong kho: chọn tiếp để đặt nhanh
    else veBang();
  }
  // bấm cảnh lúc trang trí (canh khiBam): đang chọn thì đặt (máy tính) hoặc dời bóng (chạm; chạm lần nữa đúng chỗ là đặt);
  // chưa chọn mà bấm trúng món trong nhà thì nhấc món đó lên; bấm chỗ trống thì đi như thường
  function khiBam(x, y) {
    if (!td.bat && nha.dangO()?.laChu) {
      const i = nha.monTai(x, y);
      const v = nha.dangO().noiThat[i];
      if (nha.MON.get(v?.id)?.manHinh) { G.mo('nha', { tv: true }); return true; }
    }
    if (!td.bat || !nha.dangO()?.laChu) return false;
    const c = td.chon;
    if (c) {
      const doi = datCho(x, y);
      if (!c.ly && (!cham() || !doi)) datXuong();
      else veBang();
      return true;
    }
    const i = nha.monTai(x, y);
    if (i < 0) return false;
    chonMon(i);
    return true;
  }
  canh.app.canvas.addEventListener('pointermove', (e) => {
    if (!td.bat || !td.chon || e.pointerType !== 'mouse' || G.dangMo()) return;
    const p = canh.raTheGioi(e.clientX, e.clientY);
    const truoc = td.chon.ly;
    if (datCho(p.x, p.y) || truoc !== td.chon.ly) veBang();
  });
  bang.addEventListener('click', (e) => {
    const b = e.target.closest('[data-tt]');
    if (!b || b.disabled) return;
    const viec = b.dataset.tt;
    if (viec === 'dong') return tatTrangTri();
    if (viec === 'chon') return chonKho(b.dataset.id);
    if (viec === 'thoi') {
      boChon();
      return veBang();
    }
    if (viec === 'dat') return datXuong();
    if (viec === 'lat' && td.chon) {
      td.chon.lat = !td.chon.lat;
      if (td.chon.daDat) {
        td.chon.ly = kiem(td.chon);
        veBong();
      }
      return veBang();
    }
    if (viec === 'cat' && td.chon && td.chon.tu !== 'kho') {
      const i = td.chon.tu;
      td.chon = null;
      canh.datBongDat(null);
      nha.catMon(i);
      chuHud('Đã cất vào kho');
      veBang();
    }
  });
  nha.nghe(() => {
    datHud();
    if (td.bat) veBang();
    if (G.dangMo() === 'nha' && document.activeElement?.id !== 'tv-link') G.mo('nha');
  });
  datHud();

  return {
    khiBam,
    capNhat,
    dangTrangTri: () => td.bat,
    // Esc: đóng bảng trang trí (trả true nếu đã dùng phím)
    phim(e) {
      if (e.key !== 'Escape' || !td.bat) return false;
      if (td.chon) {
        boChon();
        veBang();
      } else tatTrangTri();
      return true;
    },
  };
}
