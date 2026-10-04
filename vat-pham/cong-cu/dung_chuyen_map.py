"""Màn chuyển map (xe buýt chạy qua cảnh trôi, game/choi.js): ảnh ở gui/anh/chuyen-map/.

Chạy: python vat-pham/cong-cu/dung_chuyen_map.py

Vào: vat-pham/nguon/xe-buyt-mem.webp (xe buýt, GPT Image 2 nền trắng), nen-duong.webp (dải cảnh xa).
Ra: gui/anh/chuyen-map/ xe-buyt.png, xe-buyt-banh.png, xe-buyt-khung.png, nen-xa.png, nen-gan.png, chuyen-map.json.
Xe buýt là diễn viên mềm của GUI (vẽ mịn ở độ phân giải thật); lớp xa, lớp gần là cảnh pixel 1 px = 1 ô.
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import GUI, MAP, VAT_PHAM  # noqa: E402

sys.path.insert(0, str(MAP / "cong-cu"))
from chung import M, ve_bang  # noqa: E402

NGUON = VAT_PHAM / "nguon"
CHUYEN = GUI / "anh" / "chuyen-map"
VIEN = np.array([0x3F, 0x2E, 0x2B], float)
O_THE = 1672 / 960  # px thế giới mỗi ô map
BUS_CAO = 100  # ô
CAT_NEN_XA = (16, 277)  # đoạn lặp nen-xa trên lưới 364 ô của nen-duong.webp (chốt cố định, xem nen_xa)


def nen_trang(p: Path) -> np.ndarray:
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    return np.array(bg.convert("RGB")).astype(float)


def tach_nen(rgb: np.ndarray) -> np.ndarray:
    """RGB trên nền trắng -> RGBA mép mềm sạch (ảnh xe buýt)."""
    gan_trang = rgb.min(-1) > 232
    lab, _ = ndimage.label(gan_trang)
    mep = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    nen = np.isin(lab, list(mep))
    trang_tinh = rgb.min(-1) > 248
    lab2, n2 = ndimage.label(trang_tinh & ~nen)
    if n2:
        sz = ndimage.sum(np.ones_like(lab2), lab2, range(1, n2 + 1))
        nen |= np.isin(lab2, [i + 1 for i, s in enumerate(sz) if s >= 150])
    a = np.where(nen, 0.0, 1.0)
    dai = ndimage.binary_dilation(nen, iterations=3) & ~nen
    tron = (765 - rgb.sum(-1)) / (765 - VIEN.sum())
    a[dai] = np.clip(tron[dai], 0, 1)
    out = np.zeros(rgb.shape[:2] + (4,), np.uint8)
    out[..., :3] = rgb
    out[dai & (a < 0.98), :3] = VIEN
    out[..., 3] = np.round(a * 255).astype(np.uint8)
    return out


def cat_sat(a: np.ndarray) -> np.ndarray:
    ys, xs = np.where(a[..., 3] > 0)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def luu(a: np.ndarray, p: Path) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a.astype(np.uint8), "RGBA").save(p)


# ---------- xe buýt mềm ----------

def banh_xe(a: np.ndarray) -> list[tuple[int, int, int]]:
    """Tâm (mâm xám) và bán kính (tới mép ngoài viền lốp, đo xuống tới nền) của hai bánh."""
    r, g, b = (a[..., i].astype(int) for i in range(3))
    L = 0.299 * r + 0.587 * g + 0.114 * b
    xam = (a[..., 3] > 250) & (abs(r - g) < 18) & (abs(g - b) < 18) & (L > 140)
    xam[: a.shape[0] * 2 // 3] = False
    lab, n = ndimage.label(xam)
    sz = ndimage.sum(xam, lab, range(1, n + 1))
    ra = []
    for k in np.argsort(-sz)[:2]:
        ys, xs = np.where(lab == k + 1)
        cx, cy = int(round(xs.mean())), int(round(ys.mean()))
        y = cy
        while y < a.shape[0] and a[y, cx, 3] > 20:
            y += 1
        ra.append((cx, cy, y - cy))
    return sorted(ra)


def xe_buyt() -> dict:
    a = cat_sat(tach_nen(nen_trang(NGUON / "xe-buyt-mem.webp")))
    h, w = a.shape[:2]
    ti_le = BUS_CAO * O_THE / h
    banh = banh_xe(a)
    luu(a, CHUYEN / "xe-buyt.png")
    cx, cy, rr = banh[0]
    yy, xx = np.mgrid[-rr:rr + 1, -rr:rr + 1]
    ap = np.pad(a, ((rr + 1, rr + 1), (rr + 1, rr + 1), (0, 0)))  # bánh có thể chạm đáy ảnh
    dia = ap[cy + 1:cy + 2 * rr + 2, cx + 1:cx + 2 * rr + 2].copy()
    ngoai = np.sqrt(xx ** 2 + yy ** 2) - rr
    dia[..., 3] = (dia[..., 3] * np.clip(0.5 - ngoai, 0, 1)).astype(np.uint8)  # cắt tròn mép mềm
    banh_im = Image.fromarray(dia)
    banh_im.save(CHUYEN / "xe-buyt-banh.png")
    # 4 khung: bánh quay 18 độ mỗi khung (mâm 5 bu lông lặp mỗi 72 độ), thân nhún 1 ô ở khung 2, 4
    nhun = max(1, round(O_THE / ti_le))
    khung = []
    for f in range(4):
        k = Image.new("RGBA", (w, h + nhun))
        k.alpha_composite(Image.fromarray(a), (0, nhun if f % 2 == 0 else 0))
        q = banh_im.rotate(-18 * f, resample=Image.BICUBIC)
        for bx, by, _ in banh:
            k.alpha_composite(q, (bx - rr, by + nhun - rr))  # bánh không nhún, đứng trên mặt đường
        khung.append(k)
    sheet = Image.new("RGBA", (w * 4, h + nhun))
    for i, k in enumerate(khung):
        sheet.alpha_composite(k, (i * w, 0))
    sheet.save(CHUYEN / "xe-buyt-khung.png")
    return {"mem": True, "tiLeAnh": round(ti_le, 5), "o": [round(w * ti_le / O_THE), BUS_CAO],
            "than": {"file": "gui/anh/chuyen-map/xe-buyt.png", "anh": [w, h]},
            "banh": {"file": "gui/anh/chuyen-map/xe-buyt-banh.png", "banKinh": rr,
                     "tam": [[bx, by] for bx, by, _ in banh], "quay": "theo chiều kim đồng hồ, góc = quãng đường / bán kính"},
            "khung": {"file": "gui/anh/chuyen-map/xe-buyt-khung.png", "co": [w, h + nhun], "so": 4, "fps": 10,
                      "ghiChu": "dùng khi không quay bánh bằng code; khung 2, 4 thân nhô lên nhun px ảnh"},
            "nhun": nhun, "neo": [w // 2, max(by + rr for _, by, rr in banh)],
            "ghiChu": "neo: đáy bánh giữa xe (px ảnh); vẽ thân rồi vẽ bánh xoay tại tâm; cỡ trên màn = px ảnh x tiLeAnh / (1672/960) x s"}


# ---------- nền chuyển map (cảnh: pixel) ----------

def nen_xa() -> dict:
    from perfect_pixel import get_perfect_pixel
    rgb = np.array(Image.open(NGUON / "nen-duong.webp").convert("RGB"))
    with contextlib.redirect_stdout(io.StringIO()):
        _, _, s = get_perfect_pixel(rgb, sample_method="majority", fix_square=False)
    s = ve_bang(np.asarray(s, np.uint8), cam=[1, 14])
    # cặp cột gần giống nhau nhất để lặp tròn; perfect_pixel lấy mẫu đa số hơi khác mỗi lần chạy nên chốt cố định
    a0, b0 = CAT_NEN_XA
    s = s[:, a0:b0]
    xam = (np.abs(s[..., 0].astype(int) - s[..., 2]) < 25).mean(1)
    day = int(np.argmax(xam > 0.8)) if (xam > 0.8).any() else s.shape[0]
    s = s[:day]  # bỏ dải đường AI, lớp gần vẽ đường riêng
    out = np.dstack([s, np.full(s.shape[:2], 255, np.uint8)])
    luu(out, CHUYEN / "nen-xa.png")
    return {"file": "gui/anh/chuyen-map/nen-xa.png", "w": out.shape[1], "h": out.shape[0], "lap": True,
            "tocDo": 30, "ghiChu": "pixel, 1 px = 1 ô; lớp xa (cảnh quê, phố xa thu nhỏ), trôi chậm"}


def nen_gan(w: int = 128) -> dict:
    """Lề cỏ 3 tông có túm cỏ, mép đường, đường nhựa có hạt, vạch giữa đứt; lặp tròn theo chu kỳ w."""
    co = [M("#98D83E"), M("#77C947"), M("#49A836")]
    nhua = [M("#878378"), M("#69675D"), M("#44473A")]
    trang = M("#F6F2E8")
    le = M("#CBB799")
    rng = np.random.default_rng(7)
    h_co, h_le, h_duong = 14, 3, 40
    H = h_co + h_le + h_duong
    a = np.zeros((H, w, 4), np.uint8)
    a[..., 3] = 255
    a[:h_co, :, :3] = co[1]
    a[:3, :, :3] = co[0]
    for x in range(0, w, 8):  # túm cỏ
        x0 = (x + rng.integers(0, 6)) % w
        for dx, hh in ((0, 3), (1, 5), (2, 3)):
            for y in range(hh):
                a[h_co - 1 - y, (x0 + dx) % w, :3] = co[2] if y < 2 else co[1]
    for x in rng.choice(w, 6, replace=False):  # hoa nhỏ
        a[4 + rng.integers(0, 5), x, :3] = trang
    a[h_co:h_co + h_le, :, :3] = le
    a[h_co + h_le - 1, :, :3] = nhua[2]
    y0 = h_co + h_le
    a[y0:, :, :3] = nhua[1]
    a[y0:y0 + 2, :, :3] = nhua[2]
    for _ in range(w * h_duong // 18):  # hạt đá
        x, y = rng.integers(0, w), rng.integers(y0 + 2, H)
        a[y, x, :3] = nhua[0] if rng.random() < 0.6 else nhua[2]
    vy = y0 + h_duong // 2 - 1
    for x in range(w):
        if (x // 16) % 2 == 0:
            a[vy:vy + 2, x, :3] = trang
    luu(a, CHUYEN / "nen-gan.png")
    return {"file": "gui/anh/chuyen-map/nen-gan.png", "w": w, "h": H, "lap": True, "tocDo": 120,
            "matDuong": y0 + h_duong // 2 + 8,
            "ghiChu": "pixel, 1 px = 1 ô; lớp gần (lề cỏ, đường), trôi nhanh; matDuong: hàng ô đặt đáy bánh xe buýt"}


def main() -> None:
    for f in CHUYEN.glob("xe-buyt*.png"):
        f.unlink()
    bus = xe_buyt()
    xa = nen_xa()
    gan = nen_gan()
    (CHUYEN / "chuyen-map.json").write_text(json.dumps(
        {"ghiChu": "Màn chuyển map. Lớp xa, lớp gần là cảnh pixel (1 px = 1 ô, phóng nguyên lần s), cuộn sang trái và"
                   " lặp, tocDo tính bằng ô/giây. Xe buýt là diễn viên mềm: vẽ thân ở độ phân giải thật (px ảnh x tiLeAnh"
                   " = px thế giới), đáy bánh (neo) đặt tại hàng matDuong của lớp gần; bánh quay bằng code từ"
                   " xe-buyt-banh.png tại các tâm, hoặc dùng 4 khung xe-buyt-khung.png.",
         "xeBuyt": bus, "nenXa": xa, "nenGan": gan}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"xe buýt {bus['o']} ô; nền xa {xa['w']}x{xa['h']}, nền gần {gan['w']}x{gan['h']}")


if __name__ == "__main__":
    main()
