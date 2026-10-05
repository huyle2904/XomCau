"""Dựng ảnh màn tải, màn chào (#dang-tai trong index.html, game/man-tai.js) và logo "Khe Nứt Thủy Cung".

- nen.png: ảnh nền màn vào game (gui/nguon/nen-man-vao.png, GPT Image 2, pixel khoảng 3,27 px) bắt về lưới 512x288 ô (16:9),
  mỗi ô lấy màu đa số ở lõi khối (nhan-vat/cong-cu/pixel_luoi.py), bảng màu riêng của ảnh tối đa 256 màu, lưu PNG bảng màu.
- logo.png: logo (gui/nguon/logo-khe-nut-thuy-cung.png, nền trắng hoặc trong) tách nền theo vùng liên thông từ mép ảnh
  (chữ trắng, bọt nước bên trong không bị ăn), bắt lưới khối LOGO_K px, alpha cứng, bỏ pixel lẻ, cắt sát.
- Ghi số đo vào mục "manTai" của gui/du-lieu.json (giữ nguyên các mục khác).

Chạy: python gui/cong-cu/dung_man_tai.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import GOC, GUI, NHAN_VAT  # noqa: E402

sys.path.insert(0, str(NHAN_VAT / "cong-cu"))
import pixel_luoi as pl  # noqa: E402

NGUON_NEN = GUI / "nguon" / "nen-man-vao.png"
NGUON_LOGO = GUI / "nguon" / "logo-khe-nut-thuy-cung.png"
RA = GUI / "anh" / "man-tai"
DU_LIEU = GUI / "du-lieu.json"

NEN_O = (512, 288)  # lưới nền (16:9)
LOGO_K = 6.6  # cỡ khối pixel của ảnh logo GPT (đo bằng phổ cạnh: 6,5-7 px)

VIEN = (0x3F, 0x2E, 0x2B)


def tach_nen_trang(duong: Path, nguong: int = 232) -> np.ndarray:
    """RGBA alpha cứng: bỏ vùng trắng (hoặc đã trong) liên thông với mép ảnh; trắng nằm trong hình giữ nguyên."""
    a = np.array(Image.open(duong).convert("RGBA"))
    trong = (a[..., 3] < 128) | (a[..., :3].min(2) >= nguong)
    nhan, _ = ndimage.label(trong)
    mep = np.unique(np.concatenate([nhan[0], nhan[-1], nhan[:, 0], nhan[:, -1]]))
    nen = np.isin(nhan, mep[mep > 0])
    a[..., 3] = np.where(nen, 0, 255)
    a[nen, :3] = 255
    return a


def bang_anh(rgb: np.ndarray, so_mau: int) -> pl.Bang:
    """Bảng màu riêng của một ảnh (median cut + k-means) theo kiểu pl.Bang để dùng lại lay_mau."""
    mau = Image.fromarray(rgb.reshape(1, -1, 3)).quantize(so_mau, method=Image.Quantize.MEDIANCUT, kmeans=3)
    p = np.array(mau.getpalette()[: 3 * so_mau], np.uint8).reshape(-1, 3)
    p = np.unique(p[np.unique(np.array(mau))], axis=0)
    b = pl.Bang.__new__(pl.Bang)
    b.rgb = p
    b.hex = [f"#{r:02X}{g:02X}{bb:02X}" for r, g, bb in p]
    b.lab = pl.lab(p).astype(np.float32)
    b.cam = []
    return b


def luu_bang(idx: np.ndarray, bang: pl.Bang, duong: Path) -> None:
    """Lưu lưới chỉ số màu (-1 trong suốt) thành PNG bảng màu, chỉ số 0 là trong suốt nếu có."""
    trong = bool((idx < 0).any())
    p = Image.fromarray((idx + 1 if trong else idx).astype(np.uint8), "P")
    mau = ([(0, 0, 0)] if trong else []) + [tuple(int(v) for v in c) for c in bang.rgb]
    p.putpalette([v for c in mau for v in c])
    p.save(duong, optimize=True, **({"transparency": 0} if trong else {}))


def dung_nen() -> tuple[int, int]:
    anh = np.array(Image.open(NGUON_NEN).convert("RGB"))
    k = anh.shape[1] / NEN_O[0]
    rgba = np.dstack([anh, np.full(anh.shape[:2], 255, np.uint8)])
    bang = bang_anh(anh[::2, ::2], 256)
    ox, oy = pl.do_pha(rgba, k)
    idx = pl.lay_mau(rgba, k, ox, oy, bang)
    # pha lệch làm thiếu một hàng hoặc cột ở mép: lặp mép cho đủ lưới 16:9
    h, w = NEN_O[1], NEN_O[0]
    idx = np.pad(idx, ((0, max(0, h - idx.shape[0])), (0, max(0, w - idx.shape[1]))), mode="edge")[:h, :w]
    luu_bang(idx, bang, RA / "nen.png")
    return w, h


def bat_hinh_trong(rgba: np.ndarray, k: float, so_mau: int) -> tuple[np.ndarray, pl.Bang]:
    """Hình trên nền trong (alpha cứng) -> lưới chỉ số màu khối k px, bảng màu riêng so_mau màu, bỏ pixel lẻ, cắt sát."""
    ys, xs = np.nonzero(rgba[..., 3])
    le = 8
    c = np.zeros((ys.max() - ys.min() + 1 + 2 * le, xs.max() - xs.min() + 1 + 2 * le, 4), np.uint8)
    c[le:-le, le:-le] = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    bang = bang_anh(c[c[..., 3] > 0][:, :3][None], so_mau)
    ox, oy = pl.do_pha(c, k)
    idx = pl.lay_mau(c, k, ox, oy, bang)
    i_vien = int(((bang.rgb.astype(int) - VIEN) ** 2).sum(1).argmin())
    idx = pl.bo_le(idx, i_vien)
    ys, xs = np.nonzero(idx >= 0)
    return idx[ys.min():ys.max() + 1, xs.min():xs.max() + 1], bang


def dung_logo() -> tuple[int, int]:
    idx, bang = bat_hinh_trong(tach_nen_trang(NGUON_LOGO), LOGO_K, 64)
    luu_bang(idx, bang, RA / "logo.png")
    return idx.shape[1], idx.shape[0]


def main() -> None:
    RA.mkdir(parents=True, exist_ok=True)
    nw, nh = dung_nen()
    lw, lh = dung_logo()
    du = json.loads(DU_LIEU.read_text(encoding="utf-8")) if DU_LIEU.exists() else {}
    tuong = lambda p: p.relative_to(GOC).as_posix()  # noqa: E731
    du["manTai"] = {
        "nen": {"file": tuong(RA / "nen.png"), "w": nw, "h": nh},
        "logo": {"file": tuong(RA / "logo.png"), "w": lw, "h": lh},
    }
    DU_LIEU.write_text(json.dumps(du, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for f in ("nen.png", "logo.png"):
        print(f, Image.open(RA / f).size, (RA / f).stat().st_size, "byte")


if __name__ == "__main__":
    main()
