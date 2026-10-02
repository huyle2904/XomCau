"""Tách từng vật trong ảnh nguồn AI, bắt lưới riêng từng vật, xoá nền, alpha cứng, ánh xạ bảng màu chung, viền ngoài 1 ô.

Dùng làm thư viện cho thu_vien.py, dung_vat.py, dung_pho_cau_son.py; chạy trực tiếp để in danh sách vật tìm được trong mỗi
ảnh nguồn (kèm ảnh soi): python tach_vat.py <thư mục tạm> <tên nguồn>[@k] ... (k nguyên: ô gấp k; k có dấu chấm: ô k px).
"""
import contextlib
import io
import sys

import cv2
import numpy as np
from PIL import Image
from perfect_pixel import get_perfect_pixel
from perfect_pixel.perfect_pixel import sample_majority

from chung import BANG_HEX, NGUON, M, ve_bang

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


def _cat(im, dac, hop, le):
    """Cắt vật (thêm lề `le` px), tô nền ngoài vật bằng màu tím để bước sau nhận ra ô trong suốt."""
    x0, y0, x1, y1 = hop
    H, W = dac.shape
    x0, y0, x1, y1 = max(0, x0 - le), max(0, y0 - le), min(W, x1 + le), min(H, y1 + le)
    rgb = im[y0:y1, x0:x1, :3].copy()
    rgb[~dac[y0:y1, x0:x1]] = TIM
    return rgb


def _ra_o(nho, cam):
    """Ảnh đã lấy mẫu (1 ô = 1 pixel) -> RGBA đúng bảng màu, alpha cứng, viền ngoài kín.
    `cam`: mã hex các màu bảng không được dùng cho vật này (ngoài viền cá và trắng tinh)."""
    nho = np.asarray(nho, dtype=np.uint8)
    la_tim = (nho[..., 0] > 200) & (nho[..., 1] < 90) & (nho[..., 2] > 200)
    out = np.zeros(nho.shape[:2] + (4,), np.uint8)
    out[..., :3] = ve_bang(nho, cam=[1, 14] + [BANG_HEX.index(h.upper()) for h in cam or ()])  # không viền cá, không trắng tinh
    out[..., 3] = np.where(la_tim, 0, 255)
    return don_dep(out)


def bat_luoi(im, dac, hop, le=6, co_o=None, cam=None):
    """Bắt lưới một vật: trả về ảnh RGBA nhỏ (1 ô = 1 pixel), alpha cứng, đúng bảng màu, viền ngoài kín."""
    rgb = _cat(im, dac, hop, le)
    kw = {}
    if co_o:
        kw["grid_size"] = (max(1, round(rgb.shape[1] / co_o)), max(1, round(rgb.shape[0] / co_o)))
    with contextlib.redirect_stdout(io.StringIO()):
        w, h, nho = get_perfect_pixel(rgb, sample_method="majority", fix_square=False, **kw)
    return _ra_o(nho, cam), rgb.shape[1] / max(1, w), rgb.shape[0] / max(1, h)


def bat_luoi_deu(im, dac, hop, co_o, le=6, cam=None):
    """Bắt lưới đều cỡ ô `co_o` px ảnh nguồn (số thực), không dò lưới: cho ảnh AI vẽ mịn không có lưới rõ, khi perfect_pixel
    dò sai chu kỳ hoặc bám cạnh làm ô to nhỏ không đều (hình bị méo). Mỗi ô lấy màu đa số như bắt lưới thường."""
    rgb = _cat(im, dac, hop, le)
    h, w = rgb.shape[:2]
    nx, ny = max(1, round(w / co_o)), max(1, round(h / co_o))
    xs = np.rint(np.arange(nx + 1) * w / nx).astype(int)
    ys = np.rint(np.arange(ny + 1) * h / ny).astype(int)
    return _ra_o(sample_majority(rgb, xs, ys), cam)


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


def mot_vat(im, dac, hop, k=1, cam=None):
    """Bắt lưới một vật. `k` nguyên: bắt ở cỡ ô gấp k lần ô AI vẽ (k=2 cho đồ nhỏ AI vẽ quá to);
    `k` số thực: bắt lưới đều, mỗi ô k px ảnh nguồn (bat_luoi_deu). `cam`: màu bảng không dùng cho vật này."""
    if isinstance(k, float):
        return bat_luoi_deu(im, dac, hop, k, cam=cam)
    o, px, py = bat_luoi(im, dac, hop, cam=cam)
    if k == 1:
        return o
    o2, _, _ = bat_luoi(im, dac, hop, co_o=(px + py) / 2 * k, cam=cam)
    return o2


if __name__ == "__main__":
    import os
    tam = sys.argv[1]
    for arg in sys.argv[2:]:
        ten, _, k = arg.partition("@")
        k = float(k) if "." in k else int(k or 1)
        im = tai(ten)
        hop, dac = cac_vat(im, nen_trang=co_nen_trang(im))
        for i, b in enumerate(hop):
            o = mot_vat(im, dac, b, k)
            print(ten, k, i, b, "->", o.shape[1], "x", o.shape[0])
            Image.fromarray(o).resize((o.shape[1] * 3, o.shape[0] * 3), Image.NEAREST).save(os.path.join(tam, f"v-{ten}-{k}-{i}.png"))
