// "Câu cùng bạn" (game/README.md, mục Bể cá và câu cùng bạn): đang câu hoặc đứng ở chỗ câu được mà có một người chơi thật trong
// phòng đứng gần thì hiện chip "Câu cùng bạn" (trên trái, cạnh chip sự kiện) và cá cắn nhanh hơn một chút. Người câu giả không
// tính (không có trong danh sách người thật của choi-chung.js). Tính tại máy, không gửi gì qua mạng: mỗi 0,5 giây và lúc phao
// chạm nước (cau-ca.js heSoCho) đo khoảng cách tới người thật đang hiện. Số liệu `cauCung` của choi-chung/du-lieu.json: `tamO`
// (bán kính, ô map), `cho` (nhân thời gian chờ cá cắn, 0,9 là nhanh hơn 10%).
import { PX_O } from './hinh-hoc-o.js';

export function taoCauCung({ D, canh, nv, nguoiThat, dangCau, daVao }) {
  const { tamO, cho } = D.cauCung;
  const phanTram = Math.round((1 - cho) * 100);
  const chip = document.querySelector('#chip-cau-cung');
  let ban = null; // tên người thật gần nhất (đang được tính)

  // người thật gần nhất trong bán kính, khi mình đang câu hoặc đứng chỗ câu được; null nếu không có
  function xet() {
    const M = canh.T.M;
    if (!M || canh.T.chuyen || !daVao() || !(dangCau() || canh.ganNuoc())) return (ban = null);
    let dMin = tamO * PX_O * canh.tl(); // map lưới ô: ô; map cũ: px thế giới
    let gan = null;
    for (const q of nguoiThat()) {
      // không xét q.an: người thật bị ẩn chỉ vì ra ngoài khung hình (điện thoại thấy ít ô hơn) vẫn là đứng gần
      const d = Math.hypot(q.x - nv.x, q.y - nv.y);
      if (d <= dMin) {
        dMin = d;
        gan = q.ten;
      }
    }
    return (ban = gan);
  }
  function veChip() {
    if (!chip) return;
    chip.hidden = !ban;
    if (!ban) return;
    const chu = `<span class="ten">Câu cùng bạn</span><span class="nhat"> · cắn nhanh ${phanTram}%</span>`;
    if (chip._chu !== chu) {
      chip._chu = chu;
      chip.innerHTML = chu;
    }
    chip.dataset.chuThich = `Câu cạnh ${ban}: cá cắn nhanh hơn ${phanTram}%`;
  }
  setInterval(() => {
    xet();
    veChip();
  }, 500);

  return {
    // nhân thời gian chờ cá cắn lúc phao chạm nước (choi.js heSoCho)
    heSo: () => {
      xet();
      veChip();
      return ban ? cho : 1;
    },
    ban: () => ban,
  };
}
