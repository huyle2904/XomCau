"""Đột biến bằng code: 1 sprite gốc -> nhiều biến thể, không cần vẽ thêm.

Trong game thật phần này là shader WebGL chạy lúc vẽ; ở đây làm bằng Python
để xuất ảnh demo. Nguyên tắc giống hệt: giữ viền, đổi dải màu theo độ sáng,
thêm quầng sáng quanh hình.

Chạy: python sinh-vat/cong-cu/dot_bien.py [id ...]   (mặc định ca-ro-dong ca-chep)
Vào sinh-vat/anh/x1/<id>.png, ra sinh-vat/anh/dot-bien/<id>--<biến thể>.png (7 biến thể, kể cả "goc").
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import SINH_VAT  # noqa: E402
from xu_ly_sprite import OUTLINE  # noqa: E402

RAMPS = {
    "vay-vang": [(92, 52, 12), (176, 112, 20), (240, 184, 40), (255, 236, 140)],
    "bach-tang": [(170, 120, 130), (228, 190, 196), (250, 232, 236), (255, 255, 255)],
    "nhiem-xa": [(20, 60, 20), (60, 150, 40), (140, 230, 60), (220, 255, 150)],
    "pha-le": [(40, 90, 150), (90, 170, 220), (170, 230, 250), (255, 255, 255)],
    "do-tet": [(110, 16, 20), (200, 36, 36), (240, 120, 40), (255, 220, 90)],
}
GLOWS = {
    "phat-sang": (255, 236, 150),
    "nhiem-xa": (150, 255, 90),
    "pha-le": (170, 240, 255),
}


def _ramp(lum: np.ndarray, stops: list[tuple[int, int, int]]) -> np.ndarray:
    stops_arr = np.array(stops, dtype=np.float32)
    pos = np.clip(lum, 0, 1) * (len(stops) - 1)
    i0 = np.floor(pos).astype(int).clip(0, len(stops) - 2)
    t = (pos - i0)[..., None]
    return (stops_arr[i0] * (1 - t) + stops_arr[i0 + 1] * t).round().astype(np.uint8)


def recolor(sprite: Image.Image, ramp: str) -> Image.Image:
    a = np.array(sprite.convert("RGBA"))
    solid = a[..., 3] == 255
    outline = solid & np.all(a[..., :3] == OUTLINE, axis=-1)
    body = solid & ~outline
    rgb = a[..., :3].astype(np.float32) / 255
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    lo, hi = np.percentile(lum[body], [3, 97])
    lum = (lum - lo) / max(hi - lo, 1e-3)
    out = a.copy()
    out[body, :3] = _ramp(lum, RAMPS[ramp])[body]
    return Image.fromarray(out, "RGBA")


def glow(sprite: Image.Image, color: tuple[int, int, int], radius: int = 3) -> Image.Image:
    a = np.array(sprite.convert("RGBA"))
    a = np.pad(a, ((radius, radius), (radius, radius), (0, 0)))
    solid = a[..., 3] == 255
    layer = np.zeros_like(a)
    grown = solid.copy()
    for step in range(1, radius + 1):
        nxt = ndimage.binary_dilation(grown, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]])
        ring = nxt & ~grown
        layer[ring, :3] = color
        layer[ring, 3] = int(200 * (1 - (step - 1) / radius))
        grown = nxt
    base = Image.fromarray(layer, "RGBA")
    base.alpha_composite(Image.fromarray(a, "RGBA"))
    return base


def sparkle(sprite: Image.Image, seed: int = 7, count: int = 6) -> Image.Image:
    a = np.array(sprite.convert("RGBA"))
    ys, xs = np.nonzero(a[..., 3] == 255)
    rng = np.random.default_rng(seed)
    for k in rng.choice(len(ys), size=min(count, len(ys)), replace=False):
        a[ys[k], xs[k], :3] = (255, 255, 255)
    return Image.fromarray(a, "RGBA")


def all_variants(sprite: Image.Image) -> dict[str, Image.Image]:
    return {
        "goc": sprite,
        "vay-vang": recolor(sprite, "vay-vang"),
        "bach-tang": recolor(sprite, "bach-tang"),
        "phat-sang": glow(sprite, GLOWS["phat-sang"]),
        "nhiem-xa": glow(recolor(sprite, "nhiem-xa"), GLOWS["nhiem-xa"]),
        "pha-le": glow(sparkle(recolor(sprite, "pha-le")), GLOWS["pha-le"], radius=2),
        "do-tet": recolor(sprite, "do-tet"),
    }


if __name__ == "__main__":
    ra = SINH_VAT / "anh/dot-bien"
    ra.mkdir(parents=True, exist_ok=True)
    for ten in sys.argv[1:] or ["ca-ro-dong", "ca-chep"]:
        for bien_the, anh in all_variants(Image.open(SINH_VAT / "anh/x1" / f"{ten}.png").convert("RGBA")).items():
            anh.save(ra / f"{ten}--{bien_the}.png")
