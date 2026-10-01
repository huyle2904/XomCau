"""Mẫu duyệt lưới 960x540: 1 nhân vật nam hướng xuống đứng, 1 Cá Rô Đồng trong cảnh.

Chạy: python ban-moi/cong-cu/nhan-vat/mau/lam_mau.py -> ban-moi/xem/nv-mau.png
- Người: GPT Image 2 vẽ cả người trong MỘT ảnh (`mau/nguoi-nam.webp`, đầu nháp `nguon/dau-nam.webp` làm tham chiếu
  mặt và tóc, nhân vật bản cũ làm tham chiếu tỉ lệ chibi); bắt lưới cả người một lần, ép cao 57 ô
  (lưới tự dò của perfect_pixel bắt nhầm nửa chu kỳ); chỉ xoá nền, đóng viền, rồi lật đối xứng phần thân dưới cằm.
- Cá: GPT Image 2 `mau/ca-ro-dong.webp` (AI vẽ 41 ô dù xin 28); bản chính ép lưới 32 ô cộng viền, kèm bản lưới tự dò để so.
Giữ nguyên tông màu của ảnh AI (chưa ánh xạ bảng màu); chỉ đổi viền ngoài về #3F2E2B (cá #2A1A14) và nâng ô quá tối.
"""
import contextlib
import io
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from perfect_pixel import get_perfect_pixel
from scipy import ndimage

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(DIR))
from chung import GOC, cat_sat, do_sang, hex2rgb, nen_trang, phong, tim_vat, vien_ngoai  # noqa: E402

REPO = os.path.dirname(GOC)
VIEN = hex2rgb('#3F2E2B')
VIEN_CA = hex2rgb('#2A1A14')
SAN_TOI = 40  # ô tối hơn mức này (độ sáng) nâng về màu viền, không để đen tuyền
CAO_NGUOI = 57  # ô, theo README mục 1
HANG_THAN = 32  # hàng đầu tiên của thân (dưới cằm) trên hình đã bắt lưới


def bat_luoi(rgb, hop, dem=24, grid=None):
    x0, y0, x1, y1 = hop
    c = rgb[max(0, y0 - dem):y1 + dem, max(0, x0 - dem):x1 + dem]
    with contextlib.redirect_stdout(io.StringIO()):
        w, h, out = get_perfect_pixel(c, sample_method='majority', grid_size=grid)
    out = out[..., :3].astype(np.uint8)
    gan_trang = (255 - out.astype(int)).max(2) <= 40
    lab, _ = ndimage.label(gan_trang)
    mep = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    nen = np.isin(lab, list(mep))
    a = np.dstack([out, np.where(nen, 0, 255).astype(np.uint8)])
    a[nen] = 0
    lab, n = ndimage.label(a[..., 3] > 0)
    sz = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    a[lab != np.argmax(sz) + 1] = 0
    return cat_sat(a), c.shape[1] / w


def ep_cao(rgb, hop, so_o):
    x0, y0, x1, y1 = hop
    p = (y1 - y0) / so_o
    return bat_luoi(rgb, hop, grid=(round((x1 - x0 + 48) / p), round((y1 - y0 + 48) / p)))


def lam_vien(a, mau_vien, nguong=95):
    """Viền ngoài kín 1 ô: ô mép tối thành màu viền; ô mép sáng (viền AI hở) thì thêm 1 ô viền bọc ngoài."""
    a = np.pad(a, ((1, 1), (1, 1), (0, 0)))
    mask = a[..., 3] > 0
    mep = vien_ngoai(mask)
    L = np.array([[do_sang(c) for c in hang] for hang in a[..., :3]])
    a[mep & (L < nguong)] = (*mau_vien, 255)
    ho = mep & (L >= nguong)
    p = np.pad(ho, 1)
    ke = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    a[ke & ~mask] = (*mau_vien, 255)
    toi = (a[..., 3] > 0) & (L < SAN_TOI)
    a[toi] = (*mau_vien, 255)
    return cat_sat(a)


def tam(mask, hang):
    return np.mean([(np.where(mask[y])[0].min() + np.where(mask[y])[0].max()) / 2 for y in hang])


def nguoi_nam():
    """Bắt lưới cả người; thân dưới cằm lật đối xứng nửa trái sang phải quanh trục giữa thân
    (hai tay, hai chân, dép bằng nhau); kiểm tâm đầu trùng tâm thân."""
    rgb = nen_trang(os.path.join(DIR, 'nguoi-nam.webp'))
    a, o = ep_cao(rgb, tim_vat(rgb)[0], CAO_NGUOI)
    a = lam_vien(a, VIEN)
    h, w = a.shape[:2]
    mask = a[..., 3] > 0
    truc = tam(mask, range(HANG_THAN + 3, HANG_THAN + 11))
    tam_dau = tam(mask, range(HANG_THAN - 12, HANG_THAN - 3))
    assert abs(truc - tam_dau) <= 1, (truc, tam_dau)
    k = int(round(2 * truc))  # x' = k - x
    out = np.zeros((h, max(w, k + 1), 4), np.uint8)
    out[:, :w] = a
    for y in range(HANG_THAN, h):
        for x in range(0, int(np.floor(truc)) + 1):
            if 0 <= k - x < out.shape[1]:
                out[y, k - x] = a[y, x]
    return cat_sat(out), o, truc, tam_dau


def ca_ro():
    rgb = nen_trang(os.path.join(DIR, 'ca-ro-dong.webp'))
    x0, y0, x1, y1 = hop = tim_vat(rgb)[0]
    goc, o_goc = bat_luoi(rgb, hop)
    p = (x1 - x0) / 32
    ep, o = bat_luoi(rgb, hop, grid=(round((x1 - x0 + 48) / p), round((y1 - y0 + 48) / p)))
    return lam_vien(ep, VIEN_CA), o, lam_vien(goc, VIEN_CA), o_goc


def font(co, dam=False):
    return ImageFont.truetype('C:/Windows/Fonts/' + ('segoeuib.ttf' if dam else 'segoeui.ttf'), co)


def main():
    GIAY = (0xF6, 0xE7, 0xC8, 255)
    CHU = (0x2A, 0x1A, 0x14, 255)
    NHAT = (0x6B, 0x54, 0x43, 255)
    CO = (0x77, 0xC9, 0x47, 255)
    NUOC = (0x3C, 0xBB, 0xF0, 255)
    nguoi, o_nguoi, truc, tam_dau = nguoi_nam()
    ca, o_ca, ca_goc, o_ca_goc = ca_ro()
    nh, nw = nguoi.shape[:2]
    cao_dau = HANG_THAN
    print('người', nw, 'x', nh, 'ô, lưới', round(o_nguoi, 1), 'px; đầu cao', cao_dau, 'ô =',
          round(100 * cao_dau / nh), '%; tâm đầu', tam_dau, 'tâm thân', truc, ';',
          len({tuple(c) for c in nguoi[nguoi[..., 3] > 0][:, :3]}), 'màu')
    print('cá', ca.shape[1], 'x', ca.shape[0], 'ô; lưới tự dò', ca_goc.shape[1], 'x', ca_goc.shape[0], 'ô')

    cu = Image.open(os.path.join(REPO, '04-man-hinh', '19-nhan-vat-nam-nu-tu-do.png')).convert('RGBA')
    cu_nv = cu.crop((232, 54, 436, 320))  # rig cũ, ảnh chụp x2: người cao khoảng 200 px (100 px thế giới cũ)
    ca_cu = Image.open(os.path.join(REPO, '03-asset-xu-ly', 'nhan-vat', 'manh', 'ca', 'ca-ro-dong.png')).convert('RGBA')
    nhap = Image.open(os.path.join(DIR, 'dau-nam-truoc.png')).convert('RGBA')
    truoc = Image.open(os.path.join(GOC, 'xem', 'nv-mau-1.png')).convert('RGBA')
    truoc_x = {2: truoc.crop((24, 182, 106, 302)), 4: truoc.crop((24, 438, 188, 678))}  # người 54 ô của mẫu 1
    CAO_TRUOC = 54

    img = Image.new('RGBA', (2800, 1800), GIAY)
    d = ImageDraw.Draw(img)
    d.text((24, 16), f'Mẫu 2, lưới 960x540: nam hướng xuống đứng ({nw}x{nh} ô, đầu {cao_dau} ô = '
                     f'{round(100 * cao_dau / nh)}% chiều cao), Cá Rô Đồng {ca.shape[1]} ô', font=font(30, True), fill=CHU)
    d.text((24, 60), 'Đầu và thân AI vẽ cùng một ảnh, bắt lưới một lần. Mẫu phóng nearest x2 (cỡ trong game ở 1080p) và x4; '
                     'mẫu 1, bản cũ, ảnh nháp, cá cũ co giãn cho cùng cỡ trên màn (chỉ để so).', font=font(20), fill=NHAT)

    def o_mau(anh, k, nen, dem=3):
        b = Image.new('RGBA', (anh.shape[1] + 2 * dem, anh.shape[0] + 2 * dem), nen)
        b.alpha_composite(Image.fromarray(anh), (dem, dem))
        return phong(b, k)

    def co_gian(im, f):
        return im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS)

    def nen(im, mau, dem=6):
        b = Image.new('RGBA', (im.width + 2 * dem, im.height + 2 * dem), mau)
        b.alpha_composite(im, (dem, dem))
        return b

    y = 110
    for k in (2, 4):
        f = nh * k / 100  # 1 px thế giới cũ -> px màn, để người cũ cao bằng người mới
        d.text((24, y), f'Phóng x{k}' + (' (cỡ trong game)' if k == 2 else ' (soi kỹ)'), font=font(24, True), fill=CHU)
        y += 40
        o = [(f'Mẫu 2 x{k} ({nh} ô)', o_mau(nguoi, k, CO)),
             (f'Mẫu 1 trước ({CAO_TRUOC} ô), cùng cỡ', co_gian(truoc_x[k], nh / CAO_TRUOC)),
             ('Bản cũ (rig), cùng cỡ', co_gian(cu_nv, f / 2))]
        if k == 4:
            o.append(('Ảnh nháp đầu A, đầu cùng cỡ', co_gian(nhap, cao_dau * 4 / (nhap.height - 60))))
        o += [(f'Cá mới x{k} ({ca.shape[1]} ô)', o_mau(ca, k, NUOC)),
              (f'Cá lưới tự dò x{k} ({ca_goc.shape[1]} ô)', o_mau(ca_goc, k, NUOC)),
              ('Cá bản cũ trong cảnh, cùng cỡ', nen(co_gian(ca_cu, f), NUOC))]
        x = 24
        cao = 0
        for nhan, anh in o:
            d.text((x, y), nhan, font=font(20, True), fill=NHAT)
            img.alpha_composite(anh, (x, y + 32))
            x += max(anh.width, int(font(20, True).getlength(nhan))) + 40
            cao = max(cao, anh.height)
        y += 32 + cao + 40
    ys, xs = np.where(np.array(img)[..., :3].astype(int).sum(2) != sum(GIAY[:3]))
    img = img.crop((0, 0, xs.max() + 24, ys.max() + 24))
    img.convert('RGB').save(os.path.join(GOC, 'xem', 'nv-mau.png'))


if __name__ == '__main__':
    main()
