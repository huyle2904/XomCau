// TV trong nhà riêng (tai-lieu/thiet-ke/thiet-ke-game.md mục 7.3, nha.js): phát video YouTube bằng IFrame Player API chính thức.
// Khung video là lớp HTML nằm trên canvas cảnh, dưới GUI (như nhãn tên), đặt đúng mặt màn tivi (`manHinh` [x, y, w, h] px ảnh của
// món nội thất, lật theo món) theo camera mỗi khung. Script API chỉ nạp khi vào nhà lần đầu. Mọi người cùng xem một chỗ: video phát
// từ `batDau` (ms giờ chung, su-kien.js bayGio), vị trí = (bây giờ - batDau) chia lấy dư độ dài video (hết thì quay lại đầu), lệch
// quá 3 giây thì tua lại. Trình duyệt chặn tự phát (iPhone, chưa chạm trang) thì hiện "Chạm để phát": khung nhận chạm của chính
// trình phát YouTube. Video không cho nhúng, bị xoá, sai mã thì báo và tắt (chủ nhà tắt luôn TV cho khách: móc khiLoi).
const CO = [356, 200]; // px CSS khung trình phát thật (YouTube cần khung đủ lớn), thu nhỏ vừa mặt tivi bằng transform
const AM = { tat: 0, nho: 35, vua: 65, to: 100 }; // âm lượng theo cài đặt Nhạc của game

export function taoTv({ canh, bayGio, amLuong, bao, khiLoi }) {
  const vo = document.createElement('div');
  vo.className = 'tv-nha';
  vo.hidden = true;
  vo.innerHTML = '<div class="tv-khung"><div class="tv-yt"></div></div><div class="tv-cham vien-chu" hidden>Chạm để phát</div>';
  document.getElementById('san').after(vo); // trên canvas cảnh, dưới #gui (hộp thoại, HUD che lên TV)
  const khung = vo.querySelector('.tv-khung');
  const cham = vo.querySelector('.tv-cham');

  let api = null;
  function taiApi() {
    api ||= new Promise((xong, loi) => {
      if (window.YT?.Player) return xong(window.YT);
      const truoc = window.onYouTubeIframeAPIReady;
      window.onYouTubeIframeAPIReady = () => {
        truoc?.();
        xong(window.YT);
      };
      const s = document.createElement('script');
      s.src = 'https://www.youtube.com/iframe_api';
      s.async = true;
      s.onerror = () => {
        api = null;
        loi(new Error('không tải được YouTube'));
      };
      document.head.appendChild(s);
    });
    return api;
  }

  let tivi = null; // { manHinh: [x, y, w, h] px trong ảnh đang vẽ, q: vật trên cảnh, tv: { video, batDau } | null } (nha.js tiviDangDat)
  let pl = null; // YT.Player
  let dangVideo = null; // { video, batDau } đang phát
  let sanSang = false;
  let henCham = 0;
  let tKiem = 0;
  const mongDoi = () => {
    const giay = Math.max(0, (bayGio() - dangVideo.batDau) / 1000);
    const dai = pl?.getDuration?.() || 0;
    return dai > 1 ? giay % dai : giay;
  };
  function datAm() {
    if (!pl || !sanSang) return;
    const v = amLuong();
    if (v <= 0) pl.mute();
    else {
      pl.unMute();
      pl.setVolume(v);
    }
  }
  function choPhat() {
    clearTimeout(henCham);
    cham.hidden = true;
    vo.classList.remove('can-cham');
    // 1,5 giây sau mà chưa chạy (trình duyệt chặn tự phát có tiếng): mời chạm vào khung
    henCham = setTimeout(() => {
      const st = pl?.getPlayerState?.();
      if (pl && st !== 1 && st !== 3) {
        cham.hidden = false;
        vo.classList.add('can-cham');
      }
    }, 1500);
  }
  function batDau() {
    if (!pl || !sanSang || !dangVideo) return;
    pl.loadVideoById({ videoId: dangVideo.video, startSeconds: mongDoi() });
    datAm();
    choPhat();
  }
  const LOI = { 2: 'Mã video không đúng.', 5: 'Trình duyệt không phát được video này.', 100: 'Video đã bị xoá hoặc để riêng tư.', 101: 'Video này không cho phát ngoài YouTube.', 150: 'Video này không cho phát ngoài YouTube.' };
  async function phat(t) {
    dangVideo = t;
    vo.hidden = false;
    if (pl) return batDau();
    let YT;
    try {
      YT = await taiApi();
    } catch {
      bao('Chưa tải được YouTube, kiểm tra mạng rồi thử lại nha.');
      return;
    }
    if (pl || dangVideo !== t) return pl && batDau();
    const noi = document.createElement('div');
    khung.querySelector('.tv-yt').replaceChildren(noi);
    sanSang = false;
    pl = new YT.Player(noi, {
      width: CO[0], height: CO[1],
      playerVars: { autoplay: 1, controls: 0, disablekb: 1, fs: 0, iv_load_policy: 3, modestbranding: 1, playsinline: 1, rel: 0, origin: location.origin },
      events: {
        onReady: () => {
          sanSang = true;
          batDau();
        },
        onStateChange: (e) => {
          if (e.data === 1 || e.data === 3) {
            clearTimeout(henCham);
            cham.hidden = true;
            vo.classList.remove('can-cham');
            datAm();
          }
          // hết video: quay lại đúng chỗ theo giờ chung (vòng lặp)
          if (e.data === 0 && dangVideo) pl.seekTo(mongDoi(), true);
        },
        onError: (e) => {
          bao(`TV: ${LOI[e.data] || 'Không phát được video này.'} Chọn video khác nha.`);
          tat();
          khiLoi();
        },
      },
    });
  }
  function tat() {
    clearTimeout(henCham);
    dangVideo = null;
    sanSang = false;
    pl?.destroy?.();
    pl = null;
    khung.querySelector('.tv-yt').replaceChildren();
    cham.hidden = true;
    vo.classList.remove('can-cham');
    vo.hidden = true;
  }

  return {
    // vào nhà: nạp sẵn script API (lần đầu)
    vaoNha: () => taiApi().catch(() => {}),
    // tivi đang đặt và video của nhà (null: không có tivi hoặc tắt TV)
    datTivi(t) {
      tivi = t;
      const v = t?.tv || null;
      if (!v) return tat();
      if (dangVideo?.video === v.video && dangVideo.batDau === v.batDau) return;
      phat(v);
    },
    tat() {
      tivi = null;
      tat();
    },
    datAm,
    // mỗi khung sau khi vẽ (choi.js veHtml): đặt khung lên mặt tivi theo camera; tivi đang được dời (ẩn) hay ngoài màn thì ẩn
    capNhat() {
      if (!dangVideo || !tivi) return;
      const { manHinh, q } = tivi;
      const sp = q.sp;
      if (sp.destroyed || !sp.visible) {
        vo.style.visibility = 'hidden';
        return;
      }
      const w = sp.texture.width;
      const lat = sp.scale.x < 0;
      const trai = lat ? sp.position.x - w : sp.position.x;
      const [mx, my, mw, mh] = manHinh;
      const a = canh.raManHinh(trai + (lat ? w - mx - mw : mx), sp.position.y + my);
      const z = canh.T.zoom;
      const W = mw * z, H = mh * z;
      const s = Math.min(W / CO[0], H / CO[1]);
      vo.style.visibility = a.x + W < 0 || a.y + H < 0 || a.x > window.innerWidth || a.y > window.innerHeight ? 'hidden' : '';
      vo.style.transform = `translate(${a.x}px, ${a.y}px)`;
      vo.style.width = `${W}px`;
      vo.style.height = `${H}px`;
      khung.style.transform = `translate(${(W - CO[0] * s) / 2}px, ${(H - CO[1] * s) / 2}px) scale(${s})`;
      // khung video nằm trên canvas: người chơi đứng trước tivi (vẽ sau) thì khoét hộp thân người khỏi khung để thân không bị
      // video đè lên (phần khoét lộ mặt tivi tối của ảnh, như bị người che)
      const nv = canh.nv;
      let khoet = '';
      if (nv.visible && nv.zIndex > sp.zIndex) {
        const lb = nv.getLocalBounds();
        const ax = nv.x + lb.minX * nv.scale.x, bx = nv.x + lb.maxX * nv.scale.x; // scale.x âm khi lật
        const p = canh.raManHinh(Math.min(ax, bx), nv.y + lb.minY * nv.scale.y);
        const q = canh.raManHinh(Math.max(ax, bx), nv.y);
        const x1 = Math.max(0, p.x - a.x), y1 = Math.max(0, p.y - a.y), x2 = Math.min(W, q.x - a.x), y2 = Math.min(H, q.y - a.y);
        if (x1 < x2 && y1 < y2) khoet = `polygon(evenodd, 0 0, ${W}px 0, ${W}px ${H}px, 0 ${H}px, 0 0, ${x1}px ${y1}px, ${x1}px ${y2}px, ${x2}px ${y2}px, ${x2}px ${y1}px, ${x1}px ${y1}px)`;
      }
      if (vo.style.clipPath !== khoet) vo.style.clipPath = khoet;
      // lệch giờ chung quá 3 giây (tab ẩn, mạng chậm): tua lại, mỗi 5 giây xét một lần
      const now = performance.now();
      if (sanSang && now - tKiem > 5000 && pl?.getPlayerState?.() === 1) {
        tKiem = now;
        const d = Math.abs(pl.getCurrentTime() - mongDoi());
        if (d > 3) pl.seekTo(mongDoi(), true);
      }
    },
    trangThai: () => ({ video: dangVideo?.video || null, sanSang, tt: pl?.getPlayerState?.() ?? null, gio: pl?.getCurrentTime?.() ?? null, mongDoi: dangVideo && pl ? mongDoi() : null, canCham: !cham.hidden }),
  };
}
export const amTv = (nhac) => AM[nhac] ?? AM.vua;
