"""Hàm dùng chung cho công cụ vẽ nhân vật, cá trong cảnh của bản mới.

Mọi ảnh làm trên lưới ô (1 ô = 1 pixel nghệ thuật), alpha cứng 0 hoặc 255.
"""
import os

import numpy as np
from PIL import Image
from scipy import ndimage

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))  # ban-moi/


def hex2rgb(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def do_sang(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def nen_trang(path):
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    return np.array(bg.convert('RGB'))


def tim_vat(rgb, nguong=40, min_px=3000, dong=6):
    """Hộp bao các vật trên nền trắng, xếp theo hàng rồi cột."""
    m = (255 - rgb.astype(int)).max(2) > nguong
    m = ndimage.binary_closing(m, iterations=dong)
    lab, n = ndimage.label(m)
    ob = ndimage.find_objects(lab)
    s = ndimage.sum(m, lab, range(1, n + 1))
    hop = [(o[1].start, o[0].start, o[1].stop, o[0].stop) for o, ss in zip(ob, s) if ss > min_px]
    if not hop:
        return []
    cao = np.median([h[3] - h[1] for h in hop])
    return sorted(hop, key=lambda h: (round(((h[1] + h[3]) / 2) / cao), h[0]))


def cat_sat(a):
    ys, xs = np.where(a[..., 3] > 0)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def vien_ngoai(mask):
    """Ô trong mask kề ô ngoài (4 hướng) hoặc kề mép ảnh."""
    p = np.pad(mask, 1)
    trong = p[1:-1, 1:-1] & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return mask & ~trong


def dat_vao(nen, anh, x, y):
    """Dán anh (RGBA, alpha cứng) lên nen tại (x, y), bỏ phần tràn."""
    h, w = anh.shape[:2]
    H, W = nen.shape[:2]
    for yy in range(h):
        for xx in range(w):
            if anh[yy, xx, 3] and 0 <= y + yy < H and 0 <= x + xx < W:
                nen[y + yy, x + xx] = anh[yy, xx]


def luu(a, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(a.astype(np.uint8), 'RGBA').save(path)


def phong(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)
