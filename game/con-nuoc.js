// Con nước (game/README.md, mục Con nước): sông Bến Cây Gạo và sông Phố Cầu Son có nước lớn, nước ròng thay nhau theo giờ máy
// chủ chung (su-kien.js bayGio), nên mọi người trong mọi phòng thấy cùng một con nước. Số liệu `conNuoc` của
// choi-chung/du-lieu.json: chu kỳ `chuKyPhut` bắt đầu ở mọi mốc lechPhut + k x chuKyPhut tính từ 1970, `nuocLonPhut` đầu chu kỳ
// là nước lớn, còn lại là nước ròng; `song`: loại nước có con nước của từng map; `pha.lon`, `pha.rong`: hệ số lên cá, chữ.
// - Chọn cá (choi.js chonCa, chỉ khi phao rơi vào loại nước có con nước): rác nhân `rac`, cá mỗi bậc nhân `bac[bậc]` (gắn heSo
//   như sự kiện, luat-cau.js chonLoai), nhân chung với hệ số sự kiện.
// - Cỡ cá (cau-ca.js layCa): cm = min + (max - min) x u^muCm (ngoài sông có con nước thì null, cau-ca.js dùng 1,8; nước lớn
//   nhỏ hơn nên cá to hơn, nước ròng lớn hơn nên cá nhỏ hơn).
// - Mặt nước (map lưới ô, canh.js themVeNuoc): gạch gợn trắng ngắn 1 ô trên sông, nhiều khi nước lớn, thưa khi nước ròng;
//   mỗi gạch dài ra rồi ngắn lại theo bước 1 ô, màu đặc (không mờ), đúng lưới map.
// - Chip "Nước lớn · 12:30" cạnh chip sự kiện (map có sông), bảng tin báo khi đổi con nước.
// ?conNuoc=<giây> (thử): mỗi con nước dài `giây`, nước lớn trước, mọi tab cùng tham số cùng lịch.
const mmss = (ms) => {
  const s = Math.max(0, Math.ceil(ms / 1000));
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
};

export function taoConNuoc({ D, G, canh, query, bayGio, daVao }) {
  const C = D.conNuoc;
  const ep = Number(query.get('conNuoc')) || 0;
  const L = ep > 0
    ? { chuKy: 2 * ep * 1000, lon: ep * 1000, lech: 0 }
    : { chuKy: C.chuKyPhut * 60000, lon: C.nuocLonPhut * 60000, lech: C.lechPhut * 60000 };
  // { pha: 'lon' | 'rong', doi: lúc đổi con nước kế tiếp (ms giờ chung), batDau: lúc con nước này bắt đầu }
  function trangThai(t = bayGio()) {
    const u = (((t - L.lech) % L.chuKy) + L.chuKy) % L.chuKy;
    const dau = t - u;
    return u < L.lon ? { pha: 'lon', batDau: dau, doi: dau + L.lon } : { pha: 'rong', batDau: dau + L.lon, doi: dau + L.chuKy };
  }
  const coSong = (mapId, nuocId) => !!C.song[mapId]?.includes(nuocId);

  // ---------- lên cá ---------- (pha: con nước muốn tính, mặc định con nước lúc này; mô phỏng truyền 'lon' hoặc 'rong')
  function locLoai(mapId, nuocId, ds, pha = trangThai().pha) {
    if (!coSong(mapId, nuocId)) return ds;
    const h = C.pha[pha];
    const ra = [];
    for (const l of ds) {
      if (l.conNuoc && l.conNuoc !== pha) continue;
      const k = l.hiem === 'rac' ? h.rac : h.bac[l.hiem] ?? 1;
      ra.push(k === 1 ? l : { ...l, heSo: (l.heSo ?? 1) * k });
    }
    return ra;
  }
  const muCm = (mapId, nuocId, pha = trangThai().pha) => (coSong(mapId, nuocId) ? C.pha[pha].muCm : null);

  // ---------- chip, bảng tin ----------
  const chip = document.querySelector('#chip-con-nuoc');
  let phaDaBao = null; // `${map}:${batDau}` của con nước đã báo trên bảng tin
  chip?.addEventListener('click', () => {
    const M = canh.T.M;
    if (!M || !C.song[M.id]) return;
    const tt = trangThai();
    const h = C.pha[tt.pha];
    const ke = C.pha[tt.pha === 'lon' ? 'rong' : 'lon'];
    G.themTin('heThong', `<b>${h.ten}</b> trên sông: ${h.moTa}. Còn <b>${mmss(tt.doi - bayGio())}</b> tới ${ke.ten.toLowerCase()}.`);
  });
  function nhip() {
    const M = canh.T.M;
    const co = !!(M && !canh.T.chuyen && daVao() && C.song[M.id]);
    if (chip) {
      chip.hidden = !co;
      if (!co && chip._chu) {
        chip._chu = '';
        chip.textContent = '';
      }
    }
    if (!co) return;
    const tt = trangThai();
    const h = C.pha[tt.pha];
    if (chip) {
      chip.classList.toggle('nuoc-lon', tt.pha === 'lon');
      const chu = `<span class="ten">${h.ten}</span><span class="nhat"> · ${mmss(tt.doi - bayGio())}</span>`;
      if (chip._chu !== chu) {
        chip._chu = chu;
        chip.innerHTML = chu;
      }
      chip.dataset.chuThich = `${h.ten}: ${h.moTa}`;
    }
    const khoa = `${M.id}:${tt.batDau}`;
    if (phaDaBao !== khoa) {
      // vào map giữa con nước thì chỉ ghi bảng tin; vừa đổi con nước (trong 10 giây) thì đọc loa kiểu bà con
      const moiDoi = bayGio() - tt.batDau < 10000 && phaDaBao !== null;
      phaDaBao = khoa;
      if (moiDoi) G.docLoa(h.bao, { map: M.id });
      else G.themTin('heThong', `Sông đang <b>${h.ten.toLowerCase()}</b>: ${h.moTa}.`);
    }
  }
  setInterval(nhip, 500);

  // ---------- gợn trên sông (map lưới ô) ----------
  // Ước lượng số ô sông trong khung nhìn bằng tỉ lệ điểm ngẫu nhiên rơi trúng sông (trung bình trượt), số gạch = mật độ x diện tích.
  const gon = [];
  let tiLe = 0;
  let mapGon = null;
  const trenSong = (M, x, y, loai) => M.nuocO.cau(x, y) && loai.includes(M.nuocO.loai(x, y));
  canh.themVeNuoc((g, dt) => {
    const M = canh.T.M;
    const loai = M && C.song[M.id];
    if (M !== mapGon) {
      mapGon = M;
      gon.length = 0;
      tiLe = 0;
    }
    if (!loai || canh.T.chuyen) return;
    const k = canh.kh();
    const rong = k.phai - k.trai, cao = k.duoi - k.tren;
    for (let i = 0; i < 6; i++) {
      const x = Math.floor(k.trai + Math.random() * rong), y = Math.floor(k.tren + Math.random() * cao);
      const trung = trenSong(M, x, y, loai);
      tiLe += ((trung ? 1 : 0) - tiLe) * 0.02;
      const can = Math.round((C.pha[trangThai().pha].gonMoiVanO * tiLe * rong * cao) / 10000);
      const dai = 3 + Math.floor(Math.random() * 5);
      if (trung && gon.length < can && trenSong(M, x + dai, y, loai) && trenSong(M, x + (dai >> 1), y, loai)) {
        gon.push({ x, y, dai, t: 0, tong: 1.2 + Math.random() * 1.2 });
      }
    }
    for (let i = gon.length - 1; i >= 0; i--) {
      const s = gon[i];
      s.t += dt;
      if (s.t >= s.tong) {
        gon.splice(i, 1);
        continue;
      }
      // dài ra rồi ngắn lại theo bước 1 ô (đối xứng quanh giữa gạch), nửa sau đổi sang xanh nhạt
      const u = s.t / s.tong;
      const d = Math.max(1, Math.round(s.dai * Math.min(1, 2.2 * Math.min(u, 1 - u) + 0.2)));
      g.rect(s.x + ((s.dai - d) >> 1), s.y, d, 1).fill({ color: u < 0.6 ? 0xf6f2e8 : 0xb2e7f7 });
    }
  });

  return { trangThai, locLoai, muCm, coSong };
}
