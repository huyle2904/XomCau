// Câu nói nhanh (choi-chung/README.md, mục Chat và biểu cảm): nút ô gỗ cạnh nút biểu cảm mở bảng câu ngắn kiểu Việt
// (`cauNhanh` của choi-chung/du-lieu.json); bấm một câu là gửi y như gõ chat (cùng lọc, cùng giới hạn tốc độ, bóng nói, bảng
// tin), nên không có loại tin mới. Máy tính: phím Q mở, tắt bảng; đang mở thì phím 1 tới 9, 0 chọn câu; Esc đóng.
// chat(chu): choi-chung.js chat; khopPixel(el): đặt icon pixel nguyên lần.
export function taoNoiNhanh({ D, chat, khopPixel }) {
  const $ = (s) => document.querySelector(s);
  const nut = $('#nut-noi-nhanh');
  const bang = $('#bang-noi-nhanh');
  const ds = D.cauNhanh.slice(0, 10);
  const phimCua = (i) => String((i + 1) % 10);
  const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
  bang.innerHTML = ds.map((c, i) => `<button class="o-noi-nhanh" data-noi="${i}"><span class="phim">${phimCua(i)}</span>${esc(c)}</button>`).join('');
  nut.hidden = false;

  const mo = (bat) => {
    bang.hidden = !bat;
    if (bat) {
      $('#bang-bieu-cam')?.setAttribute('hidden', '');
      khopPixel(bang);
    }
  };
  const noi = (i) => {
    mo(false);
    if (ds[i]) chat(ds[i]);
  };
  nut.addEventListener('click', () => mo(bang.hidden));
  bang.addEventListener('click', (e) => {
    const b = e.target.closest('[data-noi]');
    if (b) noi(Number(b.dataset.noi));
  });
  document.addEventListener('pointerdown', (e) => {
    if (!bang.hidden && !e.target.closest('#bang-noi-nhanh, #nut-noi-nhanh')) mo(false);
  });

  return {
    // phím máy tính (choi.js, trước phím biểu cảm): trả true nếu đã dùng phím
    phim(e) {
      if (e.code === 'KeyQ' && !e.repeat) {
        mo(bang.hidden);
        return true;
      }
      if (bang.hidden) return false;
      if (e.key === 'Escape') {
        mo(false);
        return true;
      }
      const m = /^Digit(\d)$/.exec(e.code);
      if (m && !e.repeat) {
        noi((Number(m[1]) + 9) % 10);
        return true;
      }
      return false;
    },
    dangMo: () => !bang.hidden,
  };
}
