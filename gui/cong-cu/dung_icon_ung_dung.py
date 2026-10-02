"""Dựng icon ứng dụng của Xóm Câu (game/ung-dung/icon-*.png) từ ảnh thẻ nét của cá chép và nền cỏ nước của game.

Chạy: python gui/cong-cu/dung_icon_ung_dung.py
Đầu ra: icon-180.png (apple-touch-icon), icon-192.png, icon-512.png, icon-512-maskable.png (vùng an toàn 80% ở giữa).
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import GAME, SINH_VAT  # noqa: E402

RA = GAME / "ung-dung"
CA = SINH_VAT / "anh" / "the" / "ca-chep.webp"
TROI = (191, 230, 255)
CO = (119, 201, 71)
CO_TOI = (86, 168, 58)
NUOC = (58, 170, 232)
NUOC_SANG = (120, 205, 245)
VIEN = (42, 26, 20)


def nen(co: int) -> Image.Image:
    """Nền vuông: trời, bãi cỏ, mặt nước có vài gợn; vẽ ở cỡ lớn rồi thu nhỏ cho mịn."""
    k = 4
    n = co * k
    im = Image.new("RGB", (n, n), TROI)
    d = ImageDraw.Draw(im)
    d.rectangle([0, int(n * 0.50), n, n], fill=CO)
    d.rectangle([0, int(n * 0.50), n, int(n * 0.53)], fill=CO_TOI)
    d.rectangle([0, int(n * 0.62), n, n], fill=NUOC)
    d.rectangle([0, int(n * 0.62), n, int(n * 0.64)], fill=NUOC_SANG)
    for fx, fy, fw in [(0.12, 0.72, 0.16), (0.60, 0.80, 0.22), (0.30, 0.90, 0.14), (0.78, 0.69, 0.12)]:
        d.rounded_rectangle([n * fx, n * fy, n * (fx + fw), n * fy + n * 0.018], radius=n * 0.009, fill=NUOC_SANG)
    return im.resize((co, co), Image.LANCZOS)


def dung(co: int, ti_le_ca: float) -> Image.Image:
    im = nen(co).convert("RGBA")
    ca = Image.open(CA).convert("RGBA")
    ca = ca.crop(ca.getbbox())
    rong = int(co * ti_le_ca)
    ca = ca.resize((rong, round(ca.height * rong / ca.width)), Image.LANCZOS)
    bong = Image.new("RGBA", ca.size, (0, 0, 0, 0))
    bong.paste((20, 60, 70, 90), mask=ca.split()[3])
    x = (co - ca.width) // 2
    y = int(co * 0.60) - ca.height // 2
    im.alpha_composite(bong, (x, y + max(2, co // 64)))
    im.alpha_composite(ca, (x, y))
    return im.convert("RGB")


def main() -> None:
    RA.mkdir(parents=True, exist_ok=True)
    dung(512, 0.62).save(RA / "icon-512.png", optimize=True)
    dung(192, 0.62).save(RA / "icon-192.png", optimize=True)
    dung(180, 0.62).save(RA / "icon-180.png", optimize=True)
    dung(512, 0.46).save(RA / "icon-512-maskable.png", optimize=True)
    for f in sorted(RA.glob("icon-*.png")):
        print(f.name, Image.open(f).size)


if __name__ == "__main__":
    main()
