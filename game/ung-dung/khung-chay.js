// Khung chạy trên điện thoại (cảm ứng): bắt xoay ngang, toàn màn hình, gợi ý cài lên Màn hình chính iPhone, chặn kéo trang,
// chụm phóng to, menu chạm giữ (chạm đúp phóng to đã tắt bằng touch-action: none ở khung-chay.css). Lớp phủ xoay ngang hiện bằng CSS thuần (khung-chay.css); module này thêm phần còn lại.
//
//   khoiDongKhungChay({ khiDoiHuong(laDoc) }) -> { dangDoc(), vaoToanMan(), coToanMan() }
//
// Toàn màn hình:
// - Android (Chrome và trình duyệt có Fullscreen API): lần chạm đầu tiên khi đang ngang gọi requestFullscreen({ navigationUI:
//   'hide' }) rồi screen.orientation.lock('landscape') nếu được; thoát toàn màn hình thì hiện nút nhỏ để vào lại.
// - iPhone (mọi trình duyệt iOS là WebKit, không cho trang tự ẩn thanh công cụ): game cài được như ứng dụng (manifest,
//   apple-mobile-web-app-capable ở index.html); chạy trong trình duyệt thì hiện một lần gợi ý Chia sẻ, Thêm vào Màn hình chính.
const KHOA_GOI_Y = 'xom-cau:goi-y-cai:v1';
const goc = document.documentElement;
const mqDoc = matchMedia('(orientation: portrait)');
const mqCamUng = matchMedia('(pointer: coarse)');

const coCamUng = () => mqCamUng.matches;
// cầm dọc trên thiết bị cảm ứng: máy tính (chuột) không bao giờ bị bắt xoay
const dangDoc = () => coCamUng() && mqDoc.matches;
const apiToanMan = () => goc.requestFullscreen || goc.webkitRequestFullscreen || null;
const dangToanMan = () => !!(document.fullscreenElement || document.webkitFullscreenElement);
const laIOS = () => /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
// đã mở từ biểu tượng ở Màn hình chính (hoặc ứng dụng cài từ Chrome): không còn thanh trình duyệt
const dangChayUngDung = () => navigator.standalone === true || ['fullscreen', 'standalone'].some((k) => matchMedia(`(display-mode: ${k})`).matches);

export function khoiDongKhungChay({ khiDoiHuong } = {}) {
  let daTungToanMan = false;
  let soLanThat = 0;
  let nut = null;

  // ---------- xoay ngang ----------
  let doc = null;
  function capNhatHuong() {
    const d = dangDoc();
    if (d === doc) return;
    doc = d;
    goc.dataset.doc = d ? '1' : '';
    khiDoiHuong?.(d);
  }
  mqDoc.addEventListener('change', capNhatHuong);
  mqCamUng.addEventListener('change', capNhatHuong);
  window.addEventListener('resize', capNhatHuong);
  window.addEventListener('orientationchange', capNhatHuong);
  capNhatHuong();

  // ---------- toàn màn hình (Android) ----------
  async function vaoToanMan() {
    const f = apiToanMan();
    if (!f || dangToanMan()) return dangToanMan();
    try {
      await f.call(goc, { navigationUI: 'hide' });
      daTungToanMan = true;
      try { await screen.orientation?.lock?.('landscape'); } catch { /* trình duyệt không cho khoá hướng: bỏ qua */ }
      return true;
    } catch {
      soLanThat++;
      if (soLanThat >= 2) capNhatNut();
      return false;
    }
  }
  function capNhatNut() {
    if (!apiToanMan() || !coCamUng() || dangChayUngDung()) return;
    if (!nut) {
      nut = document.createElement('button');
      nut.id = 'nut-toan-man';
      nut.type = 'button';
      nut.setAttribute('aria-label', 'Vào toàn màn hình');
      nut.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="#2a1a14" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>';
      nut.addEventListener('click', () => vaoToanMan());
      document.body.appendChild(nut);
    }
    nut.classList.toggle('hien', !dangToanMan() && !dangDoc() && (daTungToanMan || soLanThat >= 2));
  }
  const khiDoiToanMan = () => {
    if (dangToanMan()) daTungToanMan = true;
    capNhatNut();
  };
  document.addEventListener('fullscreenchange', khiDoiToanMan);
  document.addEventListener('webkitfullscreenchange', khiDoiToanMan);
  mqDoc.addEventListener('change', capNhatNut);

  // lần chạm đầu tiên khi đang ngang (pointerup mới tính là thao tác của người dùng với Fullscreen API)
  const thu = (e) => {
    if (!coCamUng() || dangDoc() || dangChayUngDung()) return;
    if (!apiToanMan()) {
      if (laIOS()) hienGoiYCai();
      document.removeEventListener('pointerup', thu, true);
      return;
    }
    if (dangToanMan()) {
      document.removeEventListener('pointerup', thu, true);
      return;
    }
    if (e.target.closest?.('#nut-toan-man')) return;
    vaoToanMan().then((ok) => {
      if (ok || soLanThat >= 2) document.removeEventListener('pointerup', thu, true);
    });
  };
  document.addEventListener('pointerup', thu, true);

  // ---------- gợi ý cài lên Màn hình chính (iPhone, một lần) ----------
  function hienGoiYCai() {
    if (!laIOS() || dangChayUngDung()) return;
    try {
      if (localStorage.getItem(KHOA_GOI_Y)) return;
      localStorage.setItem(KHOA_GOI_Y, '1');
    } catch { /* không lưu được thì vẫn hiện, lần sau hiện lại */ }
    const el = document.createElement('div');
    el.id = 'goi-y-cai';
    el.setAttribute('role', 'status');
    el.innerHTML = '<span>Bấm <b>Chia sẻ</b> rồi <b>Thêm vào Màn hình chính</b> để chơi toàn màn hình</span><button type="button" aria-label="Đóng">×</button>';
    const dong = () => el.remove();
    el.querySelector('button').addEventListener('click', dong);
    document.body.appendChild(el);
    setTimeout(() => el.classList.add('hien'), 900);
    setTimeout(dong, 16000);
  }

  // ---------- chặn kéo trang, chụm phóng to, chạm giữ ----------
  // iOS Safari bỏ qua user-scalable=no: chặn cử chỉ chụm; chạm hai ngón thì không để trình duyệt xử lý
  for (const ten of ['gesturestart', 'gesturechange', 'gestureend']) document.addEventListener(ten, (e) => e.preventDefault());
  document.addEventListener('touchmove', (e) => {
    if (e.touches.length > 1) e.preventDefault();
  }, { passive: false });
  document.addEventListener('contextmenu', (e) => {
    if (!e.target.closest?.('input, textarea')) e.preventDefault();
  });

  return { dangDoc, vaoToanMan, coToanMan: dangToanMan };
}
