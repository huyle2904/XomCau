"""Dựng icon trang và icon ứng dụng của Khe Nứt Thủy Cung (game/ung-dung/icon-*.png) từ vòng nước nứt + phao của logo.

Nguồn: gui/nguon/icon-ung-dung.webp (GPT Image 2, tham chiếu logo, nền trắng, pixel khoảng ICON_K px). Tách nền trắng theo vùng
liên thông từ mép, bắt lưới như logo (dung_man_tai.bat_hinh_trong), đặt giữa nền kem vuông, phóng nearest rồi thu về cỡ icon.

Chạy: python gui/cong-cu/dung_icon_ung_dung.py
Đầu ra: icon-32.png (favicon), icon-180.png (apple-touch-icon), icon-192.png, icon-512.png, icon-512-maskable.png (vùng an toàn
80% ở giữa).
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import GAME, GUI  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dung_man_tai import bat_hinh_trong, tach_nen_trang  # noqa: E402

NGUON = GUI / "nguon" / "icon-ung-dung.webp"
RA = GAME / "ung-dung"
ICON_K = 10.2
NEN = (0xFF, 0xF6, 0xE0)  # kem giấy dó của GUI


def dung(idx: np.ndarray, rgb: np.ndarray, co: int, phu: float) -> Image.Image:
    """Hình chiếm `phu` cạnh icon, nền kem; ghép trên lưới ô rồi phóng nearest, thu về `co` px."""
    h, w = idx.shape
    canh = int(np.ceil(max(w, h) / phu))
    o = np.zeros((canh, canh, 3), np.uint8)
    o[:] = NEN
    y0, x0 = (canh - h) // 2, (canh - w) // 2
    m = idx >= 0
    o[y0:y0 + h, x0:x0 + w][m] = rgb[idx[m]]
    n = max(1, -(-co // canh))
    return Image.fromarray(o).resize((canh * n, canh * n), Image.NEAREST).resize((co, co), Image.LANCZOS)


def main() -> None:
    RA.mkdir(parents=True, exist_ok=True)
    idx, bang = bat_hinh_trong(tach_nen_trang(NGUON), ICON_K, 48)
    for ten, co, phu in [("icon-32", 32, 0.96), ("icon-180", 180, 0.88), ("icon-192", 192, 0.88), ("icon-512", 512, 0.88),
                         ("icon-512-maskable", 512, 0.72)]:
        dung(idx, bang.rgb, co, phu).save(RA / f"{ten}.png", optimize=True)
    print("lưới", idx.shape[::-1])
    for f in sorted(RA.glob("icon-*.png")):
        print(f.name, Image.open(f).size)


if __name__ == "__main__":
    main()
