"""Bộ nhân vật tạm cho bản chơi đầu tiên ở lưới 960x540 (README mục 4, biến thể `dauLienThan`).

Chạy: python ban-moi/cong-cu/nhan-vat/xuat_tam.py
Ra: asset/nhan-vat/than.png, asset/nhan-vat/ong-ba.png, asset/ca/*.png, du-lieu/nhan-vat.json, du-lieu/ca.json,
xem/nv-tam.png.

- Nhân vật A (mau/lam_mau.nguoi_nam, 40x55 ô, giữ nguyên màu AI) đặt trong khung 72x84 ô, neo chân (36, 82).
- Hướng xuống, 15 khung dựng bằng code từ ô của A: dung 2, di 4 (mau/lam_di), quang 3, cho 2, can 1, keo 2, gioCa 1.
  Cẳng tay dời nguyên khối (giơ lên khi quăng, giật, giơ cá); cần câu nét 1 ô màu tre sáng, viền #3F2E2B;
  cần giơ cao vẽ sau thân (khuất sau đầu), cần chĩa ra trước vẽ trước thân.
- Hướng trái, lên chưa vẽ: bộ chạy dùng hướng xuống.
- NPC: Ông Ba 1 khung (GPT Image 2 `mau/ong-ba.webp`, A làm tham chiếu), bắt lưới như A; các NPC khác trên map dùng tạm bộ khung Ông Ba.
- Cá: Cá Rô Đồng bản mẫu 34 ô (mau/lam_mau.ca_ro); các con khác lấy nguyên ảnh cỡ cũ trong luu-640x360/asset/ca/.
"""
import json
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIR, 'mau'))
import lam_di  # noqa: E402
import lam_mau  # noqa: E402
from chung import GOC, dat_vao, hex2rgb, luu, nen_trang, phong, tim_vat  # noqa: E402
from lam_mau import VIEN, font  # noqa: E402

O = (72, 84)
NEO = (36, 82)
TRUC_A = 19  # cột giữa thân của A (trục lật đối xứng)
X0, Y0 = NEO[0] - TRUC_A, NEO[1] - 55  # góc trên trái của A trong khung
DAU = (NEO[0], Y0 + lam_mau.HANG_THAN)  # điểm cổ (dưới cằm)
TRE = [hex2rgb('#F0C254'), hex2rgb('#C68236')]  # thân cần tre sáng, cán
NPC_ID = ['ong-ba', 'chu-tu-luoi', 'cu-tam', 'cu-chin', 'be-bin']  # NPC trên map Bến Ông Ba
REPO = os.path.dirname(GOC)


def dat_khung(a, x=X0, y=Y0):
    k = np.zeros((O[1], O[0], 4), np.uint8)
    dat_vao(k, a, x, y)
    return k


def duong(p, q):
    (x0, y0), (x1, y1) = p, q
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    e = dx + dy
    out = []
    while True:
        out.append((x0, y0))
        if (x0, y0) == (x1, y1):
            return out
        e2 = 2 * e
        if e2 >= dy:
            e += dy
            x0 += sx
        if e2 <= dx:
            e += dx
            y0 += sy


def can_cau(k, diem, sau_than):
    """Cần câu nét 1 ô qua các điểm (mỗi đoạn dốc tỉ lệ nguyên), viền #3F2E2B ở ô trống quanh nét.
    sau_than: vẽ dưới lớp người (phần khuất sau đầu, thân không hiện)."""
    o = []
    for p, q in zip(diem, diem[1:]):
        seg = duong(p, q)
        o += seg if not o else seg[1:]
    # nối liền 4 hướng: bước chéo thêm 1 ô ở góc để nét không đứt thành chấm khi bọc viền
    lien = [o[0]]
    for (x, y) in o[1:]:
        px, py = lien[-1]
        if x != px and y != py:
            lien.append((x, py))
        lien.append((x, y))
    o = [(x, y) for x, y in lien if 0 <= x < O[0] and 0 <= y < O[1]]
    nguoi = k.copy()
    lop = np.zeros_like(k)
    s = set(o)
    for (x, y) in s:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xx, yy = x + dx, y + dy
            if (xx, yy) not in s and 0 <= xx < O[0] and 0 <= yy < O[1]:
                lop[yy, xx] = (*VIEN, 255)
    for i, (x, y) in enumerate(o):
        lop[y, x] = (*(TRE[1] if i < 3 else TRE[0]), 255)
    out = k.copy()
    if sau_than:
        out = lop.copy()
        m = nguoi[..., 3] > 0
        out[m] = nguoi[m]
    else:
        m = lop[..., 3] > 0
        vien_tren_nguoi = m & (nguoi[..., 3] > 0) & np.all(lop[..., :3] == VIEN, axis=2)
        m &= ~vien_tren_nguoi
        out[m] = lop[m]
    return out, list(diem[-1])


def tay(A, ben, dy):
    return lam_di.dong_vien(lam_di.cang_tay(A, ben, dy), A)


def khung_xuong(A):
    """Danh sách (tư thế, ảnh khung, dữ liệu khung) hướng xuống."""
    giua = lam_di.khung_giua(A)
    dau = list(DAU)
    dau_nhun = [DAU[0], DAU[1] + 1]
    ds = []

    def them(tt, a, d=dau, ngon=None, ca=None):
        ds.append((tt, a, {'dau': d, 'ngonCan': ngon, 'tayCa': ca}))

    them('dung', dat_khung(A))
    them('dung', dat_khung(giua), dau_nhun)
    for i, a in enumerate(lam_di.bon_khung(A)):
        them('di', dat_khung(a), dau_nhun if i % 2 else dau)
    # quăng: giơ cần lên cao rồi vung ra trước
    tay_gio = tay(A, 'phai_man', -4)
    k, n = can_cau(dat_khung(tay_gio), [(50, 62), (64, 34)], True)
    them('quang', k, ngon=n)
    k, n = can_cau(dat_khung(tay_gio), [(50, 63), (70, 43)], True)
    them('quang', k, ngon=n)
    k, n = can_cau(dat_khung(A), [(48, 70), (68, 80)], False)
    them('quang', k, ngon=n)
    # chờ: cần chĩa ra trước, khung 2 nhún 1 ô
    k, n = can_cau(dat_khung(A), [(48, 70), (68, 80)], False)
    them('cho', k, ngon=n)
    k, n = can_cau(dat_khung(giua), [(48, 71), (68, 81)], False)
    them('cho', k, dau_nhun, ngon=n)
    # giật: cẳng tay giơ 3 ô, cần dựng đứng
    k, n = can_cau(dat_khung(tay(A, 'phai_man', -3)), [(50, 63), (62, 27)], True)
    them('can', k, ngon=n)
    # kéo: cần cong xuống nước; khung 2 tay kia quay cuộn (cẳng tay trái màn nâng 1 ô), ngọn rung 1 ô
    k, n = can_cau(dat_khung(A), [(48, 70), (60, 74), (66, 80), (67, 82)], False)
    them('keo', k, ngon=n)
    k, n = can_cau(dat_khung(tay(A, 'trai_man', -1)), [(48, 70), (60, 74), (65, 79), (67, 83)], False)
    them('keo', k, ngon=n)
    # giơ cá: hai cẳng tay giơ 2 ô, cá đặt trên đầu
    a = tay(tay(A, 'trai_man', -2), 'phai_man', -2)
    them('gioCa', dat_khung(a), ca=[NEO[0], Y0 - 5])
    return ds


def ong_ba():
    rgb = nen_trang(os.path.join(DIR, 'mau', 'ong-ba.webp'))
    a, _ = lam_mau.ep_cao(rgb, tim_vat(rgb)[0], 55)
    a = lam_mau.lam_vien(a, VIEN)
    h, w = a.shape[:2]
    duc = a[..., 3] > 0
    truc = lam_mau.tam(duc, range(h - 12, h - 2))  # giữa hai chân
    return dat_khung(a, int(round(NEO[0] - truc)), NEO[1] - h), a


def main():
    out_nv = os.path.join(GOC, 'asset', 'nhan-vat')
    out_ca = os.path.join(GOC, 'asset', 'ca')
    for d in (out_nv, out_ca):
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            os.remove(os.path.join(d, f))

    A = lam_mau.nguoi_nam()[0]
    assert A.shape[:2] == (55, 40)
    ds = khung_xuong(A)
    sheet = np.zeros((O[1], O[0] * len(ds), 4), np.uint8)
    xuong = {}
    FPS = {'dung': 2, 'di': 8, 'quang': 6, 'cho': 2, 'can': 1, 'keo': 6, 'gioCa': 1}
    mau_A = {tuple(c) for c in A[A[..., 3] > 0][:, :3]}
    for c, (tt, a, kh) in enumerate(ds):
        mau = {tuple(x) for x in a[a[..., 3] > 0][:, :3]}
        assert mau <= mau_A | {VIEN} | set(TRE), (tt, c)
        sheet[:, c * O[0]:(c + 1) * O[0]] = a
        xuong.setdefault(tt, {'fps': FPS[tt], 'khung': []})['khung'].append({'c': c, 'r': 0, **kh})
    luu(sheet, os.path.join(out_nv, 'than.png'))

    ob_khung, ob = ong_ba()
    luu(ob_khung, os.path.join(out_nv, 'ong-ba.png'))
    bo_ong_ba = {'file': 'asset/nhan-vat/ong-ba.png', 'o': list(O), 'neo': list(NEO), 'dauLienThan': True,
                 'huong': {'xuong': {'dung': {'fps': 1, 'khung': [
                     {'c': 0, 'r': 0, 'dau': list(DAU), 'ngonCan': None, 'tayCa': None}]}}}}
    nv = {'o': list(O), 'neo': list(NEO), 'dauLienThan': True,
          'than': {'file': 'asset/nhan-vat/than.png'},
          'huong': {'xuong': xuong},
          'npc': {i: bo_ong_ba for i in NPC_ID}}
    with open(os.path.join(GOC, 'du-lieu', 'nhan-vat.json'), 'w', encoding='utf8') as f:
        json.dump(nv, f, ensure_ascii=False, indent=1)

    # cá
    ca_ro = lam_mau.ca_ro()[0]
    luu(ca_ro, os.path.join(out_ca, 'ca-ro-dong.png'))
    luu_dir = os.path.join(GOC, 'luu-640x360')
    ca_cu = json.load(open(os.path.join(luu_dir, 'du-lieu', 'ca.json'), encoding='utf8'))
    ca = {'ca-ro-dong': {'file': 'asset/ca/ca-ro-dong.png', 'neo': [ca_ro.shape[1] // 2, ca_ro.shape[0] // 2],
                         'ten': 'Cá Rô Đồng', 'cm': [8, 22], 'map': 'ben-ong-ba', 'nuoc': ['muong', 'ao'],
                         'hiem': 'thuong', 'gia': 40}}
    for k, v in ca_cu.items():
        shutil.copy(os.path.join(luu_dir, 'asset', 'ca', f'{k}.png'), os.path.join(out_ca, f'{k}.png'))
        ca[k] = {**v, 'file': f'asset/ca/{k}.png'}
    with open(os.path.join(GOC, 'du-lieu', 'ca.json'), 'w', encoding='utf8') as f:
        json.dump(ca, f, ensure_ascii=False, indent=1)

    xem(ds, ob_khung, ca)
    print('khung', len(ds), 'x', O, '; Ông Ba', ob.shape[1], 'x', ob.shape[0], 'ô; cá', len(ca))


TEN_TT = {'dung': 'đứng', 'di': 'đi', 'quang': 'quăng', 'cho': 'chờ', 'can': 'giật', 'keo': 'kéo', 'gioCa': 'giơ cá'}


def xem(ds, ob_khung, ca):
    GIAY = (0xF6, 0xE7, 0xC8, 255)
    CHU = (0x2A, 0x1A, 0x14, 255)
    NHAT = (0x6B, 0x54, 0x43, 255)
    CO = (0x77, 0xC9, 0x47, 255)
    ca_ro = np.array(Image.open(os.path.join(GOC, ca['ca-ro-dong']['file'])).convert('RGBA'))
    nhan = []
    dem = {}
    for tt, a, kh in ds:
        dem[tt] = dem.get(tt, 0) + 1
        nhan.append((f'{TEN_TT[tt]} {dem[tt]}', a, kh))
    nhan.append(('Ông Ba (NPC)', ob_khung, {'tayCa': None}))

    def o(a, kh, k):
        b = Image.new('RGBA', (O[0], O[1]), CO)
        b.alpha_composite(Image.fromarray(a))
        if kh.get('tayCa'):
            x, y = kh['tayCa']
            c = Image.fromarray(ca_ro)
            b.alpha_composite(c, (x - c.width // 2, y - c.height // 2))
        return phong(b, k)

    rows = []
    for k, cot in ((2, 8), (4, 8)):
        rows.append((k, cot))
    W = 24 + 8 * (O[0] * 4 + 16)
    H = 110
    for k, cot in rows:
        H += 50 + ((len(nhan) + cot - 1) // cot) * (O[1] * k + 40)
    img = Image.new('RGBA', (W, H), GIAY)
    d = ImageDraw.Draw(img)
    d.text((24, 16), f'Bộ nhân vật tạm (lưới 960x540): hướng xuống, khung {O[0]}x{O[1]} ô, neo chân {NEO}, '
                     f'người A 40x55 ô giữ nguyên màu AI', font=font(28, True), fill=CHU)
    d.text((24, 60), 'Cần câu vẽ bằng code (nét 1 ô tre sáng, viền #3F2E2B); giơ cá: cá đặt ở điểm tayCa trên đầu. '
                     'Hướng trái, lên chưa vẽ (bộ chạy dùng hướng xuống).', font=font(20), fill=NHAT)
    y = 110
    for k, cot in rows:
        d.text((24, y), f'Phóng x{k} nearest', font=font(24, True), fill=CHU)
        y += 50
        for i, (n, a, kh) in enumerate(nhan):
            x = 24 + (i % cot) * (O[0] * k + 16)
            yy = y + (i // cot) * (O[1] * k + 40)
            d.text((x, yy), n, font=font(20, True), fill=NHAT)
            img.alpha_composite(o(a, kh, k), (x, yy + 30))
        y += ((len(nhan) + cot - 1) // cot) * (O[1] * k + 40)
    ys, xs = np.where(np.array(img)[..., :3].astype(int).sum(2) != sum(GIAY[:3]))
    img.crop((0, 0, xs.max() + 24, ys.max() + 24)).convert('RGB').save(os.path.join(GOC, 'xem', 'nv-tam.png'))


if __name__ == '__main__':
    main()
