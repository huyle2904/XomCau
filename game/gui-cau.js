// GUI pixel của vòng câu, nằm trên cảnh (lớp #the-gioi, choi.js đặt chỗ mỗi khung bằng canh.datNhanMan):
//   - thước lực lúc lấy đà quăng: rãnh gỗ, vệt xanh chạy lên xuống, vạch vàng ở cuối là vùng quăng đẹp (vệt đổi vàng khi vào);
//   - bảng kéo lúc cá cắn câu: lời nhắc theo pha (cuộn, cá sắp giãy, cá giãy, sắp đứt, dây chùng), thanh lực căng dây có vùng
//     chùng (trái) và vùng nguy (phải, tới mép là đứt), thanh tiến độ cá lên.
// Khung, rãnh, vệt đầy là mảnh pixel bản cũ (gui/anh/khung: khung-go-mong, thanh, thanh-xanh, thanh-vang, thanh-do, gui-cau.css);
// độ dài vệt và mốc vùng làm tròn về pixel nghệ thuật (2 px thiết kế) nên mép luôn trùng lưới pixel của khung.
import { KEO, QUANG } from './luat-cau.js';
import { tr } from './i18n.js';

const O_THUOC = 40; // số pixel nghệ thuật trong rãnh thước lực
const O_THANH = 56; // trong rãnh lực căng và tiến độ
const VIEN_RANH = 12; // hai mép rãnh (thanh.png cắt 3, phóng x2)
const px = (o) => `${o * 2}px`;
const oCua = (x, o) => Math.max(0, Math.min(o, Math.round(x * o)));

function taoEl(lop, html) {
  const el = document.createElement('div');
  el.className = lop;
  el.innerHTML = html;
  el.hidden = true;
  return el;
}
function ranh(el, o) {
  el.style.width = `${o * 2 + VIEN_RANH}px`;
}
function datMau(i, mau) {
  if (i._mau !== mau) {
    i._mau = mau;
    i.className = mau;
  }
}

export function taoGuiCau(lop) {
  const thuoc = taoEl('thuoc-luc', '<span class="ranh"><b class="vung-dep"></b><i></i></span>');
  const bang = taoEl('bang-keo', `<b class="loi"></b><small class="ly-do"></small><span class="khung k-go-mong">
    <span class="dong"><small>${tr('Line', 'Dây')}</small><span class="ranh cang"><b class="vung-chung"></b><b class="vung-nguy"></b><i></i></span></span>
    <span class="dong"><small>${tr('Fish', 'Cá')}</small><span class="ranh tien"><i></i></span></span></span>`);
  lop.append(thuoc, bang);
  const tin = taoEl('tin-cau khung k-go-mong', '<b></b><small></small>');
  document.getElementById('hud').append(tin);
  const rThuoc = thuoc.querySelector('.ranh');
  ranh(rThuoc, O_THUOC);
  const dep = oCua(QUANG.dep, O_THUOC);
  Object.assign(thuoc.querySelector('.vung-dep').style, { left: px(dep), width: px(O_THUOC - dep) });
  const iThuoc = rThuoc.querySelector('i');
  for (const r of bang.querySelectorAll('.ranh')) ranh(r, O_THANH);
  bang.querySelector('.vung-chung').style.width = px(oCua(KEO.chung, O_THANH));
  const nguy = oCua(KEO.nguy, O_THANH);
  Object.assign(bang.querySelector('.vung-nguy').style, { left: px(nguy), width: px(O_THANH - nguy) });
  const iCang = bang.querySelector('.cang i');
  const iTien = bang.querySelector('.tien i');
  const loi = bang.querySelector('.loi');
  const lyDo = bang.querySelector('.ly-do');
  iTien.className = 'vang';

  return {
    thuoc,
    bang,
    veTin(buoc, tap) {
      const ds = {
        nap: [tr('Release on gold!', 'Thả ở vạch vàng'), tr('Charging', 'Lấy đà')],
        quang: [tr('Casting...', 'Chờ phao'), tr('Line flying', 'Đang quăng')],
        cho: [tr('Wait for bobber to sink', 'Chờ phao chìm'), tap ? tr('Friendly fish', 'Cá tập hiền') : tr('Nibbles: wait!', 'Phao nhấp: chưa giật')],
        can: [tr('Hook now!', 'Giật ngay!'), tap ? tr('Fish biting!', 'Cá tập cắn rồi') : tr('Bobber sunk!', 'Phao chìm rồi')],
      };
      const t = ds[buoc];
      tin.hidden = !t;
      if (!t) return;
      tin.querySelector('b').textContent = t[0];
      tin.querySelector('small').textContent = t[1];
    },
    // luc: 0..1 khi đang lấy đà, null thì ẩn
    veThuoc(luc) {
      thuoc.hidden = luc == null;
      if (thuoc.hidden) return;
      iThuoc.style.width = px(oCua(luc, O_THUOC));
      datMau(iThuoc, luc >= QUANG.dep ? 'vang' : 'xanh');
    },
    // T: trận kéo (luat-cau.js taoTranKeo) hoặc null; giu: đang giữ nút cuộn; ngoc: sinh vật khe nứt (khung ngọc viền vàng kim)
    veBang(T, giu, ngoc) {
      bang.hidden = !T;
      if (!T) return;
      if (bang.classList.contains('ngoc') !== !!ngoc) bang.classList.toggle('ngoc', !!ngoc);
      iCang.style.width = px(oCua(T.cang, O_THANH));
      datMau(iCang, T.cang >= 0.7 ? 'do' : T.cang < KEO.chung ? 'vang' : 'xanh');
      iTien.style.width = px(oCua(T.tien, O_THANH));
      // Một luật theo lực dây, không đổi lời chỉ vì cá giãy.
      const nha = T.cang >= 0.7 && T.chung <= 0.15;
      const chu = nha ? tr('Release!', 'Nhả tay') : tr('Hold tight!', 'Giữ chắc');
      const pha = nha ? 'nguy' : T.chung > 0.15 ? 'chung' : '';
      const ly = nha
        ? tr('High tension!', 'Dây căng')
        : T.chung > 0.15
          ? tr('Slack line', 'Dây chùng')
          : T.pha === 'giay'
            ? tr('Struggling · line safe', 'Cá giãy · dây còn xanh')
            : tr('Reeling in', 'Cuộn cá vào');
      if (loi.textContent !== chu) loi.textContent = chu;
      if (lyDo.textContent !== ly) lyDo.textContent = ly;
      bang.dataset.nha = String(nha);
      if (bang.dataset.pha !== pha) bang.dataset.pha = pha;
    },
  };
}
