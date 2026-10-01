"""Mẫu đi bộ hướng xuống: 4 khung dựng bằng code từ chính các ô của bản A (lam_mau.nguoi_nam), không vẽ lại.

Chạy: python ban-moi/cong-cu/nhan-vat/mau/lam_di.py -> ban-moi/xem/nv-mau-di.png, ban-moi/xem/nv-mau-di.webp

Nhịp đi (kiểu Stardew, Avatar), mọi khung cùng cỡ, cùng neo chân (đáy ảnh):
1. bước chân trái nhân vật (bên phải màn hình) nhấc 2 ô; cẳng tay phải nhân vật (bên trái màn) đưa ra trước (xuống 1 ô),
   cẳng tay kia lùi (lên 1 ô);
2. đứng giữa: thân, đầu hạ 1 ô (chân giữ nguyên, ống quần che bớt 1 hàng đùi);
3. đối xứng khung 1;
4. như khung 2.
Chân, cẳng tay tách theo vùng ô của bản A rồi dời nguyên khối; quần vẽ lại đè lên đùi chân nhấc;
chỗ hở ở khuỷu khi cẳng tay hạ lấp bằng hàng ô ngay trên; mép mới lộ ra được đóng viền #3F2E2B.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIR)
import lam_mau  # noqa: E402
from lam_mau import GOC, VIEN, font, phong  # noqa: E402

# Vùng ô của bản A (40x55): hàng, cột tính trên ảnh nguoi_nam()
HANG_QUAN = (43, 46)  # quần đùi
HANG_CHAN = (47, 54)  # đùi dưới quần, cẳng chân, dép
COT_CHAN = {'trai_man': (10, 18), 'phai_man': (20, 29)}  # chân bên trái / phải màn hình (kể cả viền)
HANG_CANG_TAY = (38, 44)  # cẳng tay và bàn tay
COT_TAY = {'trai_man': (6, 12), 'phai_man': (26, 32)}
GIAY = (0xF6, 0xE7, 0xC8, 255)
CHU = (0x2A, 0x1A, 0x14, 255)
NHAT = (0x6B, 0x54, 0x43, 255)
CO = (0x77, 0xC9, 0x47, 255)


def khoi(a, h0, h1, c0, c1):
    """Mask ô đục trong khối hàng h0..h1, cột c0..c1."""
    m = np.zeros(a.shape[:2], bool)
    m[h0:h1 + 1, c0:c1 + 1] = a[h0:h1 + 1, c0:c1 + 1, 3] > 0
    return m


def doi(a, mask, dy):
    """Trả ảnh chỉ chứa phần mask đã dời dy hàng."""
    out = np.zeros_like(a)
    ys, xs = np.where(mask)
    ok = (ys + dy >= 0) & (ys + dy < a.shape[0])
    out[ys[ok] + dy, xs[ok]] = a[ys[ok], xs[ok]]
    return out


def de(nen, lop):
    m = lop[..., 3] > 0
    nen[m] = lop[m]


def dong_vien(a, goc):
    """Ô trống kề (4 hướng) ô đục không phải viền -> viền; chỉ ở chỗ bản gốc không có viền đó (mép mới lộ)."""
    duc = a[..., 3] > 0
    la_vien = duc & np.all(a[..., :3] == VIEN, axis=2)
    than = duc & ~la_vien
    p = np.pad(than, 1)
    ke = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    moi = ke & ~duc
    a[moi] = (*VIEN, 255)
    return a


def cang_tay(a, ben, dy):
    """Dời cẳng tay + bàn tay bên `ben` đi dy hàng. Hạ: lấp hàng hở ở khuỷu bằng hàng ngay trên. Nâng: bỏ phần thừa."""
    c0, c1 = COT_TAY[ben]
    h0, h1 = HANG_CANG_TAY
    m = khoi(a, h0, h1, c0, c1)
    out = a.copy()
    out[m] = 0
    if dy > 0:
        for k in range(dy):
            hang = np.zeros(a.shape[:2], bool)
            hang[h0 + k, c0:c1 + 1] = a[h0 - 1, c0:c1 + 1, 3] > 0
            out[h0 + k, c0:c1 + 1][hang[h0 + k, c0:c1 + 1]] = a[h0 - 1, c0:c1 + 1][hang[h0 + k, c0:c1 + 1]]
    de(out, doi(a, m, dy))
    return out


def khung_buoc(A, chan_nhac, tay_truoc):
    """Khung bước: chân `chan_nhac` (trai_man/phai_man) nhấc 2 ô, tay `tay_truoc` hạ 1 ô, tay kia nâng 1 ô."""
    a = A.copy()
    tay_sau = 'phai_man' if tay_truoc == 'trai_man' else 'trai_man'
    a = cang_tay(a, tay_truoc, 1)
    a = cang_tay(a, tay_sau, -1)
    c0, c1 = COT_CHAN[chan_nhac]
    m = khoi(A, *HANG_CHAN, c0, c1)
    a[m] = 0
    de(a, doi(A, m, -2))
    # quần đè lên đùi chân nhấc
    quan = khoi(A, *HANG_QUAN, 0, A.shape[1] - 1)
    de(a, doi(A, quan, 0))
    return dong_vien(a, A)


def khung_giua(A):
    """Đứng giữa: mọi thứ trên chân hạ 1 ô, chân đứng yên (quần che 1 hàng đùi)."""
    a = np.zeros_like(A)
    tren = np.zeros(A.shape[:2], bool)
    tren[:HANG_CHAN[0]] = A[:HANG_CHAN[0], :, 3] > 0
    chan = A[..., 3] > 0
    chan[:HANG_CHAN[0]] = False
    de(a, doi(A, chan, 0))
    de(a, doi(A, tren, 1))
    return dong_vien(a, A)


def bon_khung(A):
    # chân trái nhân vật = bên phải màn hình khi nhìn xuống
    return [khung_buoc(A, 'phai_man', 'trai_man'), khung_giua(A),
            khung_buoc(A, 'trai_man', 'phai_man'), khung_giua(A)]


def o_nen(a, k, nen=CO, dem=3):
    b = Image.new('RGBA', (a.shape[1] + 2 * dem, a.shape[0] + 2 * dem), nen)
    b.alpha_composite(Image.fromarray(a), (dem, dem))
    return phong(b, k)


def main():
    A = lam_mau.nguoi_nam()[0]
    K = bon_khung(A)
    mau_A = {tuple(c) for c in A[A[..., 3] > 0][:, :3]}
    for i, k in enumerate(K):
        mau = {tuple(c) for c in k[k[..., 3] > 0][:, :3]}
        assert mau <= mau_A | {VIEN}, ('khung', i + 1, 'có màu lạ', len(mau - mau_A))
        assert k.shape == A.shape
    xem = os.path.join(GOC, 'xem')

    # ảnh tĩnh: bản A đứng + 4 khung, x4
    nhan = ['Bản A đứng', 'Khung 1: bước chân trái', 'Khung 2: đứng giữa, hạ 1 ô', 'Khung 3: bước chân phải',
            'Khung 4: đứng giữa, hạ 1 ô']
    o = [o_nen(x, 4) for x in [A] + K]
    f = font(20, True)
    cot = max(max(x.width for x in o), max(int(f.getlength(n)) for n in nhan)) + 30
    img = Image.new('RGBA', (24 + cot * 5, 140 + o[0].height + 30), GIAY)
    d = ImageDraw.Draw(img)
    d.text((24, 16), f'Mẫu đi bộ hướng xuống: 4 khung dựng từ ô của bản A ({A.shape[1]}x{A.shape[0]} ô), phóng x4 nearest',
           font=font(28, True), fill=CHU)
    d.text((24, 58), 'Chân, cẳng tay dời nguyên khối theo ô; đầu, mặt giữ nguyên, chỉ nhún 1 ô; mọi khung cùng cỡ, cùng neo chân, '
                     'chỉ dùng màu của bản A.', font=font(20), fill=NHAT)
    for i, (n, x) in enumerate(zip(nhan, o)):
        d.text((24 + i * cot, 100), n, font=f, fill=NHAT)
        img.alpha_composite(x, (24 + i * cot, 136))
    img.convert('RGB').save(os.path.join(xem, 'nv-mau-di.png'))

    # hoạt ảnh 8 khung/giây: (a) đi tại chỗ x4, (b) đi ngang khung map mẫu x2, 126 ô/giây
    map_anh = Image.open(os.path.join(xem, 'map-mau-x2.png')).convert('RGBA').crop((20, 130, 1940, 1210))
    W = map_anh.width
    tai_cho = o_nen(A, 4).size
    H = 40 + max(map_anh.height, tai_cho[1])
    canh = []
    fps = 8
    for i in range(16):
        fr = Image.new('RGBA', (W, H), GIAY)
        dd = ImageDraw.Draw(fr)
        dd.text((24, 8), '(a) Đi tại chỗ, x4, 8 khung/giây', font=font(24, True), fill=CHU)
        fr.alpha_composite(o_nen(K[i % 4], 4), ((W - tai_cho[0]) // 2, 40))
        canh.append(fr)
    # đi ngang: mỗi khung dời 15 hoặc 16 ô (trung bình 15,75 ô = 126 ô/giây ở 8 khung/giây)
    y_chan = 245  # hàng ô của chân trên lối đất (khung map 960x540 ô)
    x = -A.shape[1]
    tich = 0.0
    i = 0
    while x < W // 2:
        fr = Image.new('RGBA', (W, H), GIAY)
        dd = ImageDraw.Draw(fr)
        dd.text((24, 8), '(b) Đi ngang khung map mẫu 960x540 ô, x2, 126 ô/giây', font=font(24, True), fill=CHU)
        nen = map_anh.copy()
        nen.alpha_composite(phong(Image.fromarray(K[i % 4]), 2), (x * 2, (y_chan - A.shape[0]) * 2))
        fr.alpha_composite(nen, (0, 40))
        canh.append(fr)
        tich += 126 / fps
        buoc = int(tich)
        tich -= buoc
        x += buoc
        i += 1
    canh[0].save(os.path.join(xem, 'nv-mau-di.webp'), save_all=True, append_images=canh[1:],
                 duration=1000 // fps, loop=0, quality=90, method=4)
    print('4 khung', A.shape[1], 'x', A.shape[0], 'ô;', len(canh), 'khung hoạt ảnh')


if __name__ == '__main__':
    main()
