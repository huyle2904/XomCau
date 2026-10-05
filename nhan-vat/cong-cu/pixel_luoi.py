"""Bắt lưới ảnh pixel của GPT Image về lưới đích, ép bảng màu chung (map + màu nối thêm cho diễn viên), alpha cứng.

Dùng cho dung_pixel.py. Ảnh AI không có lưới đều (ảnh bị co lại sau khi vẽ), nên cỡ khối k là số thực chung cho cả
sheet (chiều cao người đứng / chiều cao đích), pha lưới dò riêng từng hình.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import MAP, NHAN_VAT  # noqa: E402

BANG_MAP = MAP / "cong-cu" / "bang-mau.json"
MAU_THEM = NHAN_VAT / "cong-cu" / "mau-them-pixel.json"


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lab(rgb):
    c = rgb.astype(np.float64) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    x = c @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]])
    x = x / np.array([0.95047, 1.0, 1.08883])
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


class Bang:
    """Bảng màu: 67 màu map rồi màu nối thêm (chỉ nối cuối để chỉ số cũ không đổi)."""

    def __init__(self):
        them = json.loads(MAU_THEM.read_text(encoding="utf-8"))["mau"]
        self.hex = [h.upper() for h in json.loads(BANG_MAP.read_text(encoding="utf-8"))["mau"]] + [h.upper() for h in them]
        self.rgb = np.array([hex_rgb(h) for h in self.hex], np.uint8)
        self.lab = lab(self.rgb).astype(np.float32)
        self.cam = [self.hex.index(h) for h in json.loads(MAU_THEM.read_text(encoding="utf-8"))["cam"] if h in self.hex]

    def i(self, h):
        return self.hex.index(h.upper())

    def chi_so(self, rgb):
        """Chỉ số màu gần nhất (Lab) cho mảng (..., 3), bỏ các màu cấm."""
        sh = rgb.shape[:-1]
        L = lab(rgb.reshape(-1, 3)).astype(np.float32)
        lb = self.lab.copy()
        lb[self.cam] = 1e6
        out = np.empty(len(L), np.int32)
        for s in range(0, len(L), 65536):
            out[s:s + 65536] = ((L[s:s + 65536, None] - lb[None]) ** 2).sum(-1).argmin(1)
        return out.reshape(sh)

    def ra_rgba(self, idx):
        out = np.zeros(idx.shape + (4,), np.uint8)
        m = idx >= 0
        out[m, :3] = self.rgb[idx[m]]
        out[m, 3] = 255
        return out


def nap_sheet(duong):
    """RGBA uint8, alpha cứng. Ảnh nền xanh (RGB) thì xoá nền theo màu; ảnh đã xoá nền thì cắt alpha ở 128."""
    im = Image.open(duong)
    a = np.array(im.convert("RGBA")).astype(np.int32)
    if a[..., 3].min() == 255:
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        a[..., 3] = np.where((g > r + 25) & (g > b + 25), 0, 255)
    else:
        a[..., 3] = np.where(a[..., 3] >= 128, 255, 0)
    return a.astype(np.uint8)


def cat_hinh(a, ncot, cao_min=150, dien_tich_min=1500):
    """Hộp từng hình: hàng theo chiếu dọc, cột chia đều ncot (hình chạm nhau vẫn tách đúng)."""
    H, W = a.shape[:2]
    dac = a[..., 3] > 0
    py = dac.sum(1) > 3
    hang, y = [], 0
    while y < H:
        if py[y]:
            y0 = y
            while y < H and py[y]:
                y += 1
            if y - y0 > cao_min:
                hang.append((y0, y))
        y += 1
    out = []
    for y0, y1 in hang:
        r = []
        for c in range(ncot):
            x0, x1 = W * c // ncot, W * (c + 1) // ncot
            n, nhan, tk, _ = cv2.connectedComponentsWithStats(dac[y0:y1, x0:x1].astype(np.uint8))
            giu = np.isin(nhan, [i for i in range(1, n) if tk[i, 4] > dien_tich_min])
            ys, xs = np.where(giu)
            r.append((x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1, giu[ys.min():ys.max() + 1, xs.min():xs.max() + 1]))
        out.append(r)
    return out


def _bien(n, k, o):
    return np.rint(o + np.arange(n + 1) * k).astype(int)


def do_pha(f, k):
    """Pha lưới (ox, oy) trong [0, k) cho tổng phương sai màu trong khối nhỏ nhất."""
    f = f.astype(np.float64)
    h, w = f.shape[:2]
    I = np.zeros((h + 1, w + 1, f.shape[2]))
    I2 = np.zeros_like(I)
    I[1:, 1:] = f.cumsum(0).cumsum(1)
    I2[1:, 1:] = (f ** 2).cumsum(0).cumsum(1)
    tot = None
    for oy in np.arange(0, k, 0.5):
        for ox in np.arange(0, k, 0.5):
            nx, ny = int((w - ox) // k), int((h - oy) // k)
            xs, ys = np.clip(_bien(nx, k, ox), 0, w), np.clip(_bien(ny, k, oy), 0, h)

            def tong(M):
                return M[ys[1:]][:, xs[1:]] - M[ys[:-1]][:, xs[1:]] - M[ys[1:]][:, xs[:-1]] + M[ys[:-1]][:, xs[:-1]]
            n = ((ys[1:] - ys[:-1])[:, None] * (xs[1:] - xs[:-1])[None, :])[..., None]
            s, s2 = tong(I), tong(I2)
            var = (s2 - s * s / np.maximum(n, 1)).sum() / max(1, n.sum())
            if tot is None or var < tot[0]:
                tot = (var, ox, oy)
    return tot[1], tot[2]


def lay_mau(rgba, k, ox, oy, bang, loi=0.2):
    """Mỗi khối: đặc nếu quá nửa đặc; màu là chỉ số đa số ở lõi khối. -1 là trong suốt."""
    h, w = rgba.shape[:2]
    nx, ny = int((w - ox) // k), int((h - oy) // k)
    xs, ys = _bien(nx, k, ox), _bien(ny, k, oy)
    bx = np.searchsorted(xs, np.arange(w), side="right") - 1
    by = np.searchsorted(ys, np.arange(h), side="right") - 1
    ok = (bx[None, :] >= 0) & (bx[None, :] < nx) & (by[:, None] >= 0) & (by[:, None] < ny)
    bid = np.where(ok, by[:, None].clip(0, ny - 1) * nx + bx[None, :].clip(0, nx - 1), -1)
    dac = rgba[..., 3] > 0
    c = k * loi
    lx = np.arange(w) - xs[bx.clip(0, nx)]
    rx = xs[(bx + 1).clip(0, nx)] - np.arange(w)
    ly = np.arange(h) - ys[by.clip(0, ny)]
    ry = ys[(by + 1).clip(0, ny)] - np.arange(h)
    loi_m = (lx[None, :] >= c) & (rx[None, :] > c) & (ly[:, None] >= c) & (ry[:, None] > c)
    nb = nx * ny
    dem = np.bincount(bid[ok], minlength=nb)
    dem_dac = np.bincount(bid[ok & dac], minlength=nb)
    idx = bang.chi_so(rgba[..., :3])
    NC = len(bang.hex)
    sel = ok & dac & loi_m
    hist = np.bincount(bid[sel] * NC + idx[sel], minlength=nb * NC).reshape(nb, NC)
    sel2 = ok & dac
    hist2 = np.bincount(bid[sel2] * NC + idx[sel2], minlength=nb * NC).reshape(nb, NC)
    hist = np.where(hist.sum(1, keepdims=True) > 0, hist, hist2)
    out = hist.argmax(1)
    out[dem_dac * 2 < np.maximum(dem, 1)] = -1
    return out.reshape(ny, nx).astype(np.int32)


def bat_hinh(a, hop, k, bang, le=8):
    """Một hình (hộp từ cat_hinh) -> lưới chỉ số màu, cắt sát."""
    x0, y0, x1, y1, giu = hop
    H, W = a.shape[:2]
    c = np.zeros((y1 - y0 + 2 * le, x1 - x0 + 2 * le, 4), np.uint8)
    sub = a[y0:y1, x0:x1].copy()
    sub[~giu] = 0
    c[le:le + y1 - y0, le:le + x1 - x0] = sub
    ox, oy = do_pha(c, k)
    idx = lay_mau(c, k, ox, oy, bang)
    ys, xs = np.where(idx >= 0)
    return idx[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def lang_gieng(m):
    p = np.pad(m, 1)
    return p[:-2, 1:-1].astype(np.int32) + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]


def vien_ngoai(idx, i_vien):
    """Viền ngoài kín 1 pixel: pixel đặc kề ô trống (4 hướng) thành màu viền."""
    a = idx >= 0
    p = np.pad(a, 1)
    bien = a & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    out = idx.copy()
    out[bien] = i_vien
    return out


def bo_le(idx, i_vien, lan=2):
    """Bỏ pixel đặc lẻ (ít hơn 2 hàng xóm), lấp lỗ 1 ô bằng màu viền."""
    a = idx >= 0
    for _ in range(lan):
        a = a & (lang_gieng(a) >= 2)
    out = np.where(a, idx, -1)
    lo = (~a) & (lang_gieng(a) == 4)
    out[lo] = i_vien
    return out


def phong(rgba, n):
    return Image.fromarray(rgba).resize((rgba.shape[1] * n, rgba.shape[0] * n), Image.NEAREST)
