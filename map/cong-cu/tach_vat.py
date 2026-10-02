"""Tách từng vật trong ảnh nguồn AI, bắt lưới riêng từng vật, xoá nền, alpha cứng, ánh xạ bảng màu chung, viền ngoài 1 ô.

Dùng làm thư viện cho dung_vat.py; chạy trực tiếp để in danh sách vật tìm được trong mỗi ảnh nguồn (kèm ảnh soi).
"""
import contextlib
import io
import sys

import cv2
import numpy as np
from PIL import Image
from perfect_pixel import get_perfect_pixel

from chung import NGUON, M, ve_bang

VIEN = M("#3F2E2B")
TIM = np.array([255, 0, 255], dtype=np.uint8)


def mat_na_nen(im, nen_trang=False):
    """Mặt nạ phần đặc của ảnh nguồn RGBA."""
    a = im[..., 3]
    dac = a >= 160
    rgb = im[..., :3].astype(int)
    # nền tím còn sót
    dac &= ~((rgb[..., 0] > 200) & (rgb[..., 1] < 90) & (rgb[..., 2] > 200))
    if nen_trang:
        trang = (rgb.min(-1) > 238)
        n, lab = cv2.connectedComponents(trang.astype(np.uint8), connectivity=4)
        bien = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
        bien.discard(0)
        dac &= ~np.isin(lab, list(bien))
    return dac


def cac_vat(im, nen_trang=False, gop=6, dien_tich_min=400):
    """Hộp bao (x0, y0, x1, y1) của từng vật, sắp theo hàng rồi cột."""
    dac = mat_na_nen(im, nen_trang)
    k = np.ones((gop * 2 + 1, gop * 2 + 1), np.uint8)
    gopm = cv2.dilate(dac.astype(np.uint8), k)
    n, lab, st, _ = cv2.connectedComponentsWithStats(gopm, connectivity=8)
    hop = []
    for i in range(1, n):
        x, y, w, h, s = st[i]
        if (lab[y:y + h, x:x + w] == i).sum() and (dac[y:y + h, x:x + w] & (lab[y:y + h, x:x + w] == i)).sum() >= dien_tich_min:
            hop.append((x, y, x + w, y + h))
    hop.sort(key=lambda b: (round((b[1] + b[3]) / 2 / 120), b[0]))
    return hop, dac


def bat_luoi(im, dac, hop, le=6, co_o=None):
    """Bắt lưới một vật: trả về ảnh RGBA nhỏ (1 ô = 1 pixel), alpha cứng, đúng bảng màu, viền ngoài kín."""
    x0, y0, x1, y1 = hop
    H, W = dac.shape
    x0, y0, x1, y1 = max(0, x0 - le), max(0, y0 - le), min(W, x1 + le), min(H, y1 + le)
    rgb = im[y0:y1, x0:x1, :3].copy()
    m = dac[y0:y1, x0:x1]
    rgb[~m] = TIM
    kw = {}
    if co_o:
        kw["grid_size"] = (max(1, round((x1 - x0) / co_o)), max(1, round((y1 - y0) / co_o)))
    with contextlib.redirect_stdout(io.StringIO()):
        w, h, nho = get_perfect_pixel(rgb, sample_method="majority", fix_square=False, **kw)
    nho = np.asarray(nho, dtype=np.uint8)
    la_tim = (nho[..., 0] > 200) & (nho[..., 1] < 90) & (nho[..., 2] > 200)
    out = np.zeros(nho.shape[:2] + (4,), np.uint8)
    out[..., :3] = ve_bang(nho, cam=[1, 14])  # không dùng viền cá, không trắng tinh
    out[..., 3] = np.where(la_tim, 0, 255)
    return don_dep(out), (x1 - x0) / max(1, w), (y1 - y0) / max(1, h)


def don_dep(out):
    a = out[..., 3] > 0
    # bỏ pixel đặc lẻ loi (ít hơn 2 hàng xóm đặc theo 4 hướng)
    for _ in range(2):
        p = np.pad(a, 1)
        hx = p[:-2, 1:-1].astype(int) + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]
        a = a & (hx >= 2)
    # lấp lỗ 1 ô bên trong
    p = np.pad(a, 1)
    hx = p[:-2, 1:-1].astype(int) + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]
    lo = (~a) & (hx == 4)
    a = a | lo
    out[..., 3] = np.where(a, 255, 0)
    # viền ngoài kín 1 ô
    p = np.pad(a, 1)
    bien = a & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    out[bien, :3] = VIEN
    # cắt sát
    ys, xs = np.where(a)
    return out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def tai(ten):
    return np.array(Image.open(NGUON / f"{ten}.webp").convert("RGBA"))


def co_nen_trang(im):
    return bool((im[..., 3] >= 250).all())


def mot_vat(im, dac, hop, k=1):
    """Bắt lưới một vật; k=2 là bắt ở cỡ ô gấp đôi ô AI vẽ (cho đồ nhỏ AI vẽ quá to)."""
    o, px, py = bat_luoi(im, dac, hop)
    if k == 1:
        return o
    o2, _, _ = bat_luoi(im, dac, hop, co_o=(px + py) / 2 * k)
    return o2


if __name__ == "__main__":
    import os
    tam = sys.argv[1]
    for arg in sys.argv[2:]:
        ten, _, k = arg.partition("@")
        k = int(k or 1)
        im = tai(ten)
        hop, dac = cac_vat(im, nen_trang=co_nen_trang(im))
        for i, b in enumerate(hop):
            o = mot_vat(im, dac, b, k)
            print(ten, k, i, b, "->", o.shape[1], "x", o.shape[0])
            Image.fromarray(o).resize((o.shape[1] * 3, o.shape[0] * 3), Image.NEAREST).save(os.path.join(tam, f"v-{ten}-{k}-{i}.png"))
