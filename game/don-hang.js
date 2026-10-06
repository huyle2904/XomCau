// Đơn hàng mỗi ngày của bà Sáu (game/README.md, mục Quán nước, đơn bà Sáu, sổ cá có thưởng): NPC có khoá `datHang`
// (npc/du-lieu.json) mỗi ngày (đổi lúc 5 giờ sáng giờ Việt Nam như việc ngày, nhiem-vu.js homNay) đặt `soCon` (1 tới 2) con cá
// cụ thể ở các map đang mở mà người chơi đã tới; bậc bốc theo trọng số `bac`, loài có ảnh trong cảnh, không rác, không loài chỉ ra
// trong sự kiện. Mỗi con một hệ số giá trong `heSoGia` (2 tới 3, bước 0,5): giao con nào thì trả giá chợ của con đó (gui-man.js
// giaBan, theo cm) nhân hệ số; giao đủ đơn thì thêm `thuongDu` (vảy cá nâng cần, kinh nghiệm).
// Giao ở màn "Đơn hàng" (nút trong hộp nói chuyện với bà Sáu): mỗi con trong đơn lấy con giá cao nhất cùng loài trong giỏ.
// Lời bà Sáu khi mở hộp nhắc đơn (`loi.dat` lúc chưa giao con nào, `loi.con` còn thiếu, `loi.du` đã đủ); nhãn tên có "!" khi
// đơn hôm nay chưa đủ. Trạng thái: S.donHang { ngay, ds: [{ id, heSo, giao }], du }.
// Kinh tế máy chủ (mayChu()): máy chủ bốc đơn (don_hom_nay), giao gửi giao_don (máy chủ trả xu, thưởng đủ đơn một lần).
import { DUONG, anhIcon as ic } from './du-lieu.js';
import * as NV from './nhiem-vu.js';

export function taoDonHang({ G, S, NPC, chuHud, luuNgay, amThanh, coAnhCa, mayChu = () => false }) {
  const NPC_DAT = Object.keys(NPC).filter((id) => NPC[id].datHang);
  const so = (n) => n.toLocaleString('vi-VN');
  const anhThe = (id) => `<img class="anh-the" src="${DUONG.sinhVat.the}${id}.webp" alt="" decoding="async">`;

  // bốc đơn mới cho ngày `ngay` (ngẫu nhiên theo máy; mỗi người một đơn)
  function bocDon(dh) {
    const mapDen = G.VUNG_MO.map((v) => v.id).filter((m) => S.mapDaDen.has(m) || m === S.map);
    const ds = G.LOAI.filter((l) => mapDen.includes(l.vung) && dh.bac[l.hiem] && coAnhCa(l) && !l.suKien?.chi);
    const n = dh.soCon[0] + Math.floor(Math.random() * (dh.soCon[1] - dh.soCon[0] + 1));
    const chon = [];
    for (let i = 0; i < n && ds.length; i++) {
      const con = ds.filter((l) => !chon.some((c) => c.id === l.id));
      let r = Math.random() * con.reduce((s, l) => s + dh.bac[l.hiem], 0);
      const l = con.find((x) => (r -= dh.bac[x.hiem]) < 0) || con[con.length - 1];
      if (!l) break;
      const buoc = Math.round((dh.heSoGia[1] - dh.heSoGia[0]) / 0.5);
      chon.push({ id: l.id, heSo: dh.heSoGia[0] + 0.5 * Math.floor(Math.random() * (buoc + 1)), giao: false });
    }
    return chon;
  }
  // đơn hôm nay của NPC (một NPC đặt hàng: bà Sáu); qua ngày thì bốc lại. Kinh tế máy chủ: hỏi máy chủ (nhiều nhất 30 giây một
  // lần), trong lúc chờ trả đơn rỗng có cho: true.
  let hoiLuc = -1e9;
  function donHomNay() {
    const npc = NPC_DAT[0];
    if (!npc) return null;
    const ngay = NV.homNay();
    if (S.donHang?.ngay !== ngay && mayChu()) {
      if (performance.now() - hoiLuc > 30000) {
        hoiLuc = performance.now();
        G.gui('don_hom_nay', {})?.then((kq) => {
          if (!kq?.ok || !kq.don) return;
          S.donHang = kq.don;
          if (G.dangMo() === 'don-hang') G.mo('don-hang', {});
        });
      }
      return { npc, dh: NPC[npc].datHang, don: { ngay, ds: [], du: false }, cho: true };
    }
    if (S.donHang?.ngay !== ngay) {
      S.donHang = { ngay, ds: bocDon(NPC[npc].datHang), du: false };
      luuNgay();
    }
    return { npc, dh: NPC[npc].datHang, don: S.donHang };
  }
  const tenCa = (c) => `1 con <b>${G.loai(c.id).ten}</b> (${G.VUNG.find((v) => v.id === G.loai(c.id).vung)?.ten || ''})`;
  const giaGiao = (ca, c) => Math.round((G.giaBan(ca) * c.heSo) / 5) * 5;
  // con giá cao nhất cùng loài trong giỏ (chỉ số trong S.gio) hoặc -1
  const conTotNhat = (id) => S.gio.reduce((t, ca, i) => (ca.id === id && (t < 0 || G.giaBan(ca) > G.giaBan(S.gio[t])) ? i : t), -1);

  // ---------- màn đơn hàng ----------
  function ve() {
    const x = donHomNay();
    if (!x) return '';
    const { npc, dh, don } = x;
    const hang = don.ds.map((c, j) => {
      const l = G.loai(c.id);
      const i = conTotNhat(c.id);
      const nut = c.giao
        ? '<span class="chip bat">Đã giao</span>'
        : i >= 0
          ? `<button class="chip" data-lam="don-giao" data-j="${j}">Giao · ${so(giaGiao(S.gio[i], c))} xu</button>`
          : '<span class="nhat">Chưa có trong giỏ</span>';
      return `<div class="dong-hang ${c.giao ? 'bat' : ''}" style="--mau: var(--r-${l.hiem})"><span class="khung-nho">${anhThe(c.id)}</span>
        <span><b>${l.ten}</b><small>${G.VUNG.find((v) => v.id === l.vung)?.ten || ''} · trả gấp <b>${String(c.heSo).replace('.', ',')}</b> giá chợ</small></span><span></span>${nut}</div>`;
    }).join('') || `<p class="meme">${x.cho ? 'Bà đang lựa đơn, chờ chút nha con.' : 'Hôm nay Bà chưa cần gì, mai ghé lại nha con.'}</p>`;
    return G.hop({
      lop: 'don-hang', rong: 720, tieuDe: dh.tieuDe, icon: 'gio-ca',
      phu: `<span class="loi-chu">${don.du ? dh.loi.du : `Đủ đơn được thêm <b>${G.chuThuong(dh.thuongDu)}</b>. Đơn mới mỗi sáng 5 giờ.`}</span>`,
      than: `<div class="danh-sach">${hang}</div>`,
      chan: `<span class="phu">Giao con giá cao nhất cùng loài trong giỏ</span><div class="day-phai"><button class="nut-phu" data-lam="noi-npc-lai" data-npc="${npc}">Quay lại</button><button class="nut-phu" data-dong>Đóng</button></div>`,
    });
  }
  function giao(j) {
    const x = donHomNay();
    const c = x?.don.ds[j];
    if (!c || c.giao) return;
    const i = conTotNhat(c.id);
    if (i < 0) return chuHud('Trong giỏ chưa có con này');
    const ca = S.gio[i];
    const xu = giaGiao(ca, c);
    S.gio.splice(i, 1);
    // kinh tế máy chủ: k là id con cá ở máy chủ; từ chối thì ảnh máy chủ đưa số về, vẽ lại màn
    if (ca.k) G.gui('giao_don', { p_npc: x.npc, p_vi_tri: j, p_ca: ca.k })?.then((kq) => { if (kq && !kq.ok && G.dangMo() === 'don-hang') G.mo('don-hang', {}); });
    S.xu += xu;
    c.giao = true;
    let chu = x.dh.loi.giao.replace('{xu}', so(xu));
    if (x.don.ds.every((d) => d.giao) && !x.don.du) {
      x.don.du = true;
      chu += ` ${x.dh.loi.duDon.replace('{thuong}', G.nhanThuong(x.dh.thuongDu))}`;
    }
    S.donHang = { ...x.don };
    amThanh.phat('duoc');
    chuHud(chu);
    G.capNhatHud();
    luuNgay();
    G.mo('don-hang', {});
  }
  G.themMan('don-hang', 'Đơn hàng', ve, {
    'don-hang-mo': () => G.mo('don-hang', {}),
    'don-giao': (el) => giao(Number(el.dataset.j)),
    'noi-npc-lai': (el) => G.mo('npc', { npc: el.dataset.npc }),
  });
  // lời bà Sáu nhắc đơn khi mở hộp nói chuyện
  function loiNhac() {
    const x = donHomNay();
    if (!x || !x.don.ds.length) return null;
    const con = x.don.ds.filter((c) => !c.giao);
    if (!con.length) return x.dh.loi.du;
    const ds = con.map(tenCa).join(' và ');
    return (con.length === x.don.ds.length ? x.dh.loi.dat : x.dh.loi.con).replace('{ca}', ds);
  }
  G.themViecNpc('datHang', (id) => `<button class="nut-chinh" data-lam="don-hang-mo" data-npc="${id}">${ic('gio-ca')}${NPC[id].datHang.nut}</button>`, loiNhac);

  return {
    // nhãn tên NPC có "!" khi đơn hôm nay của NPC đó chưa đủ
    coViec: (npc) => !!NPC[npc]?.datHang && (() => {
      const x = donHomNay();
      return !!x && x.npc === npc && x.don.ds.length > 0 && !x.don.du;
    })(),
    // kiểm tra tự động
    don: () => donHomNay()?.don || null,
  };
}
