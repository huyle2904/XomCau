// Luật thú cưng: sở hữu, đặt tên, cho ăn và nết riêng; không DOM/Pixi/mạng.
// S.thuCung phải có trong datNguoiMoi trước napS để bản lưu không bị bỏ khoá.
// gui: G.gui của gui-man.js (null khi máy tự tính). Khu máy chủ quyết: mua, hạt, cho ăn, mèo xin cá tính trước rồi gửi lệnh;
// nhặt đồ chờ máy chủ gieo (thu_nhat, lượt tính theo giờ thật từ lần nhặt cuối).
export function taoThuCung({ S, VP, loai, loaiRac, bao, doi, locTen, khiTimDuoc, ngauNhien = Math.random, gui = () => null }) {
  const ds = new Map(VP.banDongHanh.map((p) => [p.id, p]));
  const food = VP.doAnThu;
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const soDuong = (x) => Number.isFinite(x) && x > 0 ? x : 0;
  // tên bé: chỉ chữ, số, khoảng trắng và _ . - (như tên trong link mời), rồi qua bộ lọc chat (từ cấm, link, số điện thoại)
  const sachTen = (s) => String(s ?? '').normalize('NFC').replace(/[^\p{L}\p{M}\p{N} _.-]/gu, '').replace(/\s+/g, ' ').trim();
  let cu = null;
  function trangThai() {
    const t = S.thuCung ||= { co: [], dang: '', ten: {}, no: {}, demCa: 0, tim: 0, doAn: 0 };
    if (t === cu) return t;
    cu = t;
    t.co = [...new Set((Array.isArray(t.co) ? t.co : []).filter((id) => ds.has(id)))];
    t.ten = t.ten && typeof t.ten === 'object' && !Array.isArray(t.ten) ? t.ten : {};
    t.no = t.no && typeof t.no === 'object' && !Array.isArray(t.no) ? t.no : {};
    t.dang = t.co.includes(t.dang) ? t.dang : '';
    t.demCa = Math.floor(soDuong(t.demCa));
    t.tim = soDuong(t.tim);
    t.doAn = Math.floor(soDuong(t.doAn));
    for (const id of ds.keys()) {
      t.no[id] = Math.min(food.giayNo, soDuong(t.no[id]));
      const r = locTen(sachTen(t.ten[id]), 16);
      t.ten[id] = !r.chan && !r.che ? r.chu.trim() : '';
    }
    return t;
  }
  const co = (id) => trangThai().co.includes(id);
  const hienTai = () => ds.get(trangThai().dang) || null;
  // tên gọi: tên người chơi đặt, chưa đặt thì hai chữ đầu tên loài ("Mèo Mướp", "Chó Vàng"), vừa 16 ký tự trên nhãn và presence
  const tenRieng = (id) => trangThai().ten[id] || '';
  const ten = (id) => tenRieng(id) || (ds.get(id)?.ten || '').split(' ').slice(0, 2).join(' ');
  const no = (id = trangThai().dang) => (trangThai().no[id] || 0) > 0;
  function mua(id, npc) {
    const t = trangThai();
    const p = ds.get(id);
    if (!p || co(id)) return false;
    if (S.xu < p.gia) { bao('Không đủ xu đón bé về rồi!'); return false; }
    S.xu -= p.gia;
    t.co.push(id);
    t.dang = id;
    t.tim = 0;
    gui('mua_thu', { p_npc: npc, p_id: id });
    bao(`Đón <b>${esc(p.ten)}</b> về rồi!`);
    doi();
    return true;
  }
  function chon(id) {
    const t = trangThai();
    if (id && !co(id)) return false;
    t.dang = id;
    t.tim = 0;
    doi();
    return true;
  }
  function datTen(id, input) {
    const t = trangThai();
    if (!co(id)) return false;
    const sach = sachTen(input);
    const r = locTen(sach, 16);
    if (sach !== String(input ?? '').normalize('NFC').replace(/\s+/g, ' ').trim() || r.chan || r.che || !r.chu.trim()) {
      bao('Tên bé chỉ dùng chữ, số, khoảng trắng; không từ tục, số điện thoại hay link nha!');
      return false;
    }
    t.ten[id] = r.chu.trim();
    doi();
    return true;
  }
  function muaDoAn(so = 1, npc) {
    const t = trangThai();
    if (!Number.isInteger(so) || so < 1 || so > 99) return false;
    const gia = food.gia * so;
    if (S.xu < gia) { bao('Chưa đủ xu mua hạt rồi!'); return false; }
    S.xu -= gia;
    t.doAn += so;
    gui('mua_hat', { p_npc: npc, p_so: so });
    doi();
    return true;
  }
  function choAn(id = trangThai().dang) {
    const t = trangThai();
    if (!co(id) || no(id)) return false;
    if (t.doAn < 1) { bao('Hết hạt rồi, ghé Bé Na mua thêm nha!'); return false; }
    t.doAn--;
    t.no[id] = food.giayNo;
    gui('cho_an', { p_id: id });
    bao(`<b>${esc(ten(id))}</b> no bụng rồi!`);
    doi();
    return true;
  }
  const heSoCho = () => no() ? (hienTai()?.net.choNo || 1) : 1;
  // Gọi SAU khi cá được thêm vào giỏ. Chỉ lấy cá Thường trong nửa nhỏ của khoảng cỡ loài, không ăn cá hiếm/rác.
  function khiCauDuoc(id, cm) {
    const t = trangThai();
    const pet = hienTai();
    if (!pet?.net.xinMoi || !loai(id)?.cm || !cm) return null;
    t.demCa++;
    if (t.demCa < pet.net.xinMoi) return null;
    const index = S.gio.findIndex((c) => {
      const l = loai(c.id);
      return l?.hiem === 'thuong' && l.cm && c.cm > 0 && c.cm <= (l.cm[0] + l.cm[1]) / 2;
    });
    // Không có cá nhỏ thì giữ lượt xin, chờ con nhỏ tiếp theo; không xoá kỷ lục hay kinh nghiệm.
    if (index < 0) return null;
    const [ca] = S.gio.splice(index, 1);
    t.demCa -= pet.net.xinMoi;
    if (ca.k) gui('thu_xin_ca', { p_id: pet.id, p_ca: ca.k }, { baoLoi: false });
    bao(`<b>${esc(ten(pet.id))}</b> xin một ${esc(loai(ca.id).ten)} nhỏ. Meo, cảm ơn nha!`);
    doi();
    return ca;
  }
  // Chỉ gọi trong phút chơi đang hiện. ganNuoc và map do cảnh thật cung cấp.
  function capNhat(dt, { ganNuoc = false, map = S.map, loaiNuoc = null } = {}) {
    const t = trangThai();
    if (!(dt > 0) || !Number.isFinite(dt)) return;
    dt = Math.min(dt, 5);
    for (const id of t.co) if (t.no[id] > 0) t.no[id] = Math.max(0, t.no[id] - dt);
    const pet = hienTai();
    if (!pet?.net.giay || (pet.net.rac && !ganNuoc)) return;
    t.tim += dt;
    if (t.tim < pet.net.giay) return;
    t.tim -= pet.net.giay;
    // máy chủ quyết: chờ máy chủ gieo; vịt chỉ mò khi giỏ còn chỗ
    if (!(pet.net.rac && S.gio.length >= S.gioToiDa)) {
      const hua = gui('thu_nhat', { p_id: pet.id, p_map: map, p_nuoc: loaiNuoc }, { baoLoi: false });
      if (hua) {
        hua.then((kq) => {
          if (!kq?.ok) return;
          for (const x of kq.ds || []) baoTim(pet, x);
          if (kq.ds?.length) {
            khiTimDuoc(pet.id);
            doi();
          }
        });
        return;
      }
    }
    if (ngauNhien() >= (no() ? pet.net.xacSuatNo : pet.net.xacSuat)) return;
    if (pet.net.moi) {
      S.soMoi[pet.net.moi] = (S.soMoi[pet.net.moi] || 0) + 1;
      baoTim(pet, { moi: pet.net.moi });
    } else if (pet.net.vatLieu) {
      S.vatLieu[pet.net.vatLieu] = (S.vatLieu[pet.net.vatLieu] || 0) + 1;
      baoTim(pet, { vatLieu: pet.net.vatLieu });
    } else {
      if (S.gio.length >= S.gioToiDa) return;
      // rác hiếm (`hiemHon`: Heo Đất, Điện Thoại Cục Gạch Vàng) chỉ ra khi câu (luat-cau.js RAC_HIEM), vịt không mò ra
      const candidates = loaiRac(map, loaiNuoc).filter((l) => !l.hiemHon);
      if (!candidates.length) return;
      const ca = candidates[Math.floor(ngauNhien() * candidates.length)];
      S.gio.unshift({ id: ca.id, cm: null, luc: new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' }) });
      baoTim(pet, { rac: ca.id });
    }
    khiTimDuoc(pet.id);
    doi();
  }
  // báo món thú vừa tìm được: { moi } | { vatLieu } | { rac }
  function baoTim(pet, x) {
    if (x.moi) bao(`<b>${esc(ten(pet.id))}</b> đào được một giun đất!`);
    else if (x.vatLieu) bao(`<b>${esc(ten(pet.id))}</b> nhặt được một vảy cá!`);
    else if (x.rac) bao(`<b>${esc(ten(pet.id))}</b> mò được ${esc(loai(x.rac)?.ten || x.rac)}, đem bán ve chai nha!`);
  }
  const hoSo = () => {
    const t = trangThai();
    return t.dang ? { id: t.dang, ten: ten(t.dang) } : null;
  };
  return { ds: [...ds.values()], co, ten, tenRieng, no, hienTai, mua, chon, datTen, choAn, muaDoAn, capNhat, khiCauDuoc, heSoCho, hoSo };
}
