// Màn mở đầu "Chuyện khe nứt" (tai-lieu/thiet-ke/khe-nut.md mục 6): Ông Ba kể vì sao có sinh vật đặc biệt, rồi trao Cần Tre và
// giun (xong bước `nm-chao` của chuỗi người mới). Kịch bản, toạ độ camera, khe, bóng ở `keChuyen` của Ông Ba (npc/du-lieu.json).
// - Chạy một lần sau "Vào xóm câu" khi đang ở Bến Cây Gạo và bước người mới là `nm-chao` (S.moDau rỗng); vào bằng link mời tới map
//   khác thì chạy khi lần đầu bấm nói chuyện với Ông Ba (thayNoiChuyen). Bản lưu đã qua `nm-chao` thì ghi S.moDau = 'cu', không
//   chạy, loa đọc `loaCu` một lần. Nút `keChuyen.nut` trong hộp nói chuyện của Ông Ba xem lại (không quà, dừng trước câu trao quà).
// - Cảnh là map thật: HUD ẩn (#gui.mo-dau), dải gỗ pixel trên dưới, hộp thoại bảng gỗ có chân dung Ông Ba ghép từ rig, chữ chạy
//   30 ký tự mỗi giây; Tiếp (chạm hộp, Space, Enter) lần một hiện hết chữ, lần hai sang câu; Bỏ qua (Esc) vẫn nhận quà.
// - Camera trượt về đích tạm theo ô nguyên (canh.datDichCamera), khe ngọc và bóng dưới nước ở an-mung.js, xem trước Trời đổi
//   bằng xemTruocTroiDoi của troi-doi.js (chưa có module thì bỏ qua).
// S.moDau: '' | 'xong' | 'bo-qua' | 'cu' (gộp lưu mây: luu-may.js).
import { DUONG } from './du-lieu.js';

const CHU_GIAY = 30; // ký tự mỗi giây
const ID_ONG = 'ong-ba';

export function taoMoDau({ canh, nv, G, S, NV, NPC, anMung, khopPixel, chuHud, amThanh }) {
  const KC = NPC[ID_ONG]?.keChuyen;
  const gui = document.getElementById('gui');
  let lop = null; // phần tử #mo-dau khi đang chạy
  let phien = null; // { buoc, lai, chuDu, tChu, hen, ong }
  let docLoaCu = false;

  const laBuocChao = () => NV.buocHienTai()?.v.id === 'nm-chao';
  const coThe = () => !!KC && !S.moDau && laBuocChao();
  const ongBa = () => canh.T.M?.npcs.find((x) => x.laNpc && x.id === ID_ONG) || null;
  const dangChay = () => !!phien;

  // bản lưu cũ: đã qua bước chào thì coi như đã nghe (không ép xem), báo loa một lần
  function ket() {
    if (!S.moDau && !laBuocChao()) {
      S.moDau = 'cu';
      docLoaCu = true;
    }
  }

  function sauVaoGame() {
    if (docLoaCu && KC?.loaCu) {
      docLoaCu = false;
      setTimeout(() => G.docLoa(KC.loaCu, { map: 'chung' }), 6000);
    }
    if (coThe() && canh.T.M?.id === 'ben-ong-ba' && ongBa()) setTimeout(() => coThe() && !phien && batDau(false), 700);
  }

  // bấm Ông Ba lúc chưa nghe chuyện: kể chuyện thay hộp nói chuyện
  function thayNoiChuyen(id) {
    if (id !== ID_ONG || !coThe() || phien) return false;
    batDau(false);
    return true;
  }

  // ---------- dựng lớp ----------
  function dungLop() {
    lop = document.createElement('div');
    lop.id = 'mo-dau';
    lop.className = 'mo-dau';
    lop.innerHTML = `<div class="dai-go tren"></div><div class="dai-go duoi"></div>
      <div class="o-tranh k-go" hidden><img src="${DUONG.goc}gui/anh/mo-dau/o-tranh.png" alt=""></div>
      <section class="hop-ke k-go" role="dialog" aria-label="Ông Ba kể chuyện">
        <span class="chan-dung"><canvas data-k-hien="${gui.classList.contains('dien-thoai') ? 1 : 2}"></canvas></span>
        <span class="ten-ke nhan-ke">${NPC[ID_ONG].ten}</span>
        <p class="loi-ke"></p>
        <div class="nut-ke"><button class="nut-chinh" data-ke="tiep">Tiếp</button><button class="nut-phu" data-ke="bo-qua">Bỏ qua</button></div>
      </section>`;
    gui.appendChild(lop);
    const cv = lop.querySelector('.chan-dung canvas');
    G.anhXem(NPC[ID_ONG].tp, { cat: 'dau', vao: cv });
    khopPixel(lop);
    lop.addEventListener('click', (e) => {
      const b = e.target.closest('[data-ke]');
      if (b) return b.dataset.ke === 'bo-qua' ? boQua() : tiep();
      if (e.target.closest('.hop-ke')) tiep(); // chạm hộp = Tiếp
    });
    requestAnimationFrame(() => lop?.classList.add('vao'));
  }

  // ---------- chạy ----------
  function batDau(lai) {
    if (!KC || phien) return;
    G.dong?.();
    G.dongBen?.();
    gui.classList.add('mo-dau');
    dungLop();
    const ong = ongBa();
    phien = { buoc: -1, lai, chuDu: '', tChu: 0, hen: [], ong, ongCu: ong ? { x: ong.x, y: ong.y, huong: ong.nv.huong, tt: ong.nv.trangThai } : null, di: null };
    amThanh?.phat?.('tin');
    if (ong) laiGan();
    else sang(0);
    vong();
  }

  // bước 0: Ông Ba quay sang, đi 3 bước lại gần người chơi (chỉ dời hình và nhãn; va chạm map giữ nguyên, trả về lúc xong)
  function laiGan() {
    const q = phien.ong;
    const dx = nv.x - q.x, dy = nv.y - q.y;
    const d = Math.hypot(dx, dy) || 1;
    const buoc = Math.max(0, Math.min(48, d - 34)); // dừng cách người chơi một thân
    phien.di = { tu: { x: q.x, y: q.y }, den: { x: q.x + (dx / d) * buoc, y: q.y + (dy / d) * buoc }, t: 0, T: buoc / 50 + 0.35, xong: () => sang(0) };
    q.nv.datHuong(huongToi(dx, dy));
    nv.datHuong(huongToi(-dx, -dy));
    if (buoc > 1) q.nv.batDau('di');
  }
  function veVe() {
    const q = phien?.ong;
    const c = phien?.ongCu;
    if (!q || !c) return;
    q.x = c.x;
    q.y = c.y;
    q.nv.position.set(c.x, c.y);
    q.nv.datHuong(c.huong);
    q.nv.batDau(c.tt || 'dung');
  }
  function huongToi(dx, dy) {
    const a = Math.atan2(dy, dx);
    const i = Math.round(a / (Math.PI / 4));
    return ['phai', 'xuong-phai', 'xuong', 'xuong-trai', 'trai', 'len-trai', 'len', 'len-phai'][(i + 8) % 8];
  }

  function vong() {
    let truoc = performance.now();
    const buoc = (t) => {
      if (!phien) return;
      const dt = Math.min(0.1, (t - truoc) / 1000);
      truoc = t;
      const di = phien.di;
      if (di) {
        di.t += dt;
        const u = Math.min(1, di.t / di.T);
        const q = phien.ong;
        q.x = di.tu.x + (di.den.x - di.tu.x) * u;
        q.y = di.tu.y + (di.den.y - di.tu.y) * u;
        q.nv.position.set(q.x, q.y);
        if (u >= 1) {
          q.nv.batDau('dung');
          phien.di = null;
          di.xong();
        }
      }
      if (phien.chuDu) {
        phien.tChu += dt;
        const n = Math.floor(phien.tChu * CHU_GIAY);
        datChu(n);
      }
      requestAnimationFrame(buoc);
    };
    requestAnimationFrame(buoc);
  }

  // chữ chạy: hiện n ký tự đầu (không tính thẻ HTML) của câu đang nói
  function datChu(n) {
    const p = lop?.querySelector('.loi-ke');
    if (!p) return;
    const html = phien.chuDu;
    let dem = 0, i = 0;
    while (i < html.length && dem < n) {
      if (html[i] === '<') i = html.indexOf('>', i) + 1;
      else { i++; dem++; }
    }
    const xong = i >= html.length;
    if (p._n === i) return;
    p._n = i;
    p.innerHTML = html.slice(0, i) + (xong ? '' : '<span class="con-lai">' + html.slice(i).replace(/<[^>]+>/g, '') + '</span>');
    if (xong) phien.chuDu = '';
  }

  function sang(i) {
    const ds = KC.buoc.filter((b) => !(phien.lai && b.quaNguoiMoi));
    if (i >= ds.length) return ketThuc(phien.lai ? null : 'xong');
    phien.buoc = i;
    phien.ds = ds;
    const b = ds[i];
    for (const h of phien.hen) clearTimeout(h);
    phien.hen = [];
    datCanh(b.canh);
    phien.chuDu = b.loi;
    phien.tChu = 0;
    const p = lop.querySelector('.loi-ke');
    p._n = -1;
    datChu(0);
    const tiepEl = lop.querySelector('[data-ke="tiep"]');
    tiepEl.textContent = b.nut || 'Tiếp';
    lop.querySelector('[data-ke="bo-qua"]').hidden = !!b.quaNguoiMoi;
    lop.classList.toggle('cuoi', i === ds.length - 1);
  }

  function datCanh(kieu) {
    const C = KC.camera;
    const tranh = lop.querySelector('.o-tranh');
    tranh.hidden = kieu !== 'o-tranh';
    if (kieu === 'khe' || kieu === 'bong' || kieu === 'troi-doi') canh.datDichCamera({ x: C[0], y: C[1] }, 1.1);
    else canh.datDichCamera(null, 0.9);
    if (kieu === 'khe') {
      const [a, b] = KC.khe;
      phien.hen.push(setTimeout(() => { anMung?.khe(a[0], a[1], 6); amThanh?.phat?.('chuongNgoc'); }, 1100));
      phien.hen.push(setTimeout(() => anMung?.khe(b[0], b[1], 5), 1900));
    } else if (kieu === 'bong') {
      phien.hen.push(setTimeout(() => anMung?.bongLon(KC.bong[0], KC.bong[1], 5), 300));
    } else if (kieu === 'troi-doi') {
      const C2 = KC.camera;
      import('./troi-doi.js').then((m) => m.xemTruocTroiDoi?.('xoay', 6, { xoay: { x: C2[0], y: C2[1] + 70 } })).catch(() => {});
    }
  }

  function tiep() {
    if (!phien || phien.di) return;
    if (phien.chuDu) {
      phien.tChu = 1e6; // hiện hết chữ
      datChu(1e6);
      return;
    }
    const b = phien.ds[phien.buoc];
    if (b?.quaNguoiMoi) return ketThuc('xong');
    sang(phien.buoc + 1);
  }

  function boQua() {
    if (!phien) return;
    if (phien.lai) return ketThuc(null);
    ketThuc('bo-qua');
  }

  // xong ('xong'), bỏ qua ('bo-qua'), xem lại (null): trả camera, Ông Ba về chỗ, HUD hiện; lần đầu thì trao quà (xong nm-chao)
  function ketThuc(kq) {
    if (!phien) return;
    for (const h of phien.hen) clearTimeout(h);
    if (phien.di) phien.di = null;
    veVe();
    canh.datDichCamera(null, 0.6);
    const lai = phien.lai;
    phien = null;
    lop?.classList.remove('vao');
    const cu = lop;
    lop = null;
    setTimeout(() => cu?.remove(), 260);
    gui.classList.remove('mo-dau');
    if (lai) return;
    S.moDau = kq;
    if (laBuocChao()) NV.nhanBuoc(ID_ONG); // quà người mới (Cần Tre, 20 giun) như nút "Cảm ơn Ông" cũ
    if (kq === 'bo-qua' && KC.boQua) G.themTin('heThong', `<b>${NPC[ID_ONG].ten}:</b> ${KC.boQua}`);
    G.capNhatHud();
    G.capNhatViec();
  }

  // phím khi đang kể: Space, Enter là Tiếp, Esc là Bỏ qua; nuốt mọi phím khác (không mở bảng, không đi)
  window.addEventListener('keydown', (e) => {
    if (!phien) return;
    if (e.target.matches?.('input')) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    if (e.repeat) return;
    if (e.code === 'Space' || e.code === 'Enter' || e.code === 'NumpadEnter') tiep();
    else if (e.key === 'Escape') boQua();
  }, true);
  window.addEventListener('keyup', (e) => {
    if (phien && e.code === 'Space') e.stopImmediatePropagation();
  }, true);

  // nút xem lại trong hộp nói chuyện của NPC có `keChuyen` (Ông Ba)
  G.themViecNpc('keChuyen', (id) => `<button class="nut-phu" data-lam="ke-chuyen" data-npc="${id}">${NPC[id].keChuyen.nut}</button>`);
  G.themViecLam({ 'ke-chuyen': () => { G.dong(); batDau(true); } });

  return {
    ket, sauVaoGame, thayNoiChuyen, dangChay,
    xemLai: () => batDau(true),
    // kiểm tra tự động: bước đang kể (chỉ số trong kịch bản), chữ đã hiện hết chưa
    trangThai: () => (phien ? { buoc: phien.buoc, lai: phien.lai, dangChu: !!phien.chuDu, dangDi: !!phien.di } : null),
    tiep, boQua,
  };
}
