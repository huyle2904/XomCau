"""Dựng ảnh màn tải (#dang-tai trong index.html, game/man-tai.js).

- nen.png: cắt 960x540 ô quanh cây gạo và bến đá từ ảnh map chuẩn map/ben-ong-ba/xem/map-toan-canh.png (1 px = 1 ô),
  giữ nguyên pixel, lưu PNG bảng màu (ảnh map chỉ có vài chục màu nên không mất màu nào).
- phao.png: phao câu pixel vẽ bằng code (que vàng đỏ, thân đỏ trên trắng dưới, viền nâu đậm), chỉ phần nổi trên nước.
- gon.png: dải 4 khung vòng gợn quanh phao (3 vòng nở dần bằng gạch ngắn sáng màu nước, khung cuối trống).
- Ghi số đo vào mục "manTai" của gui/du-lieu.json (giữ nguyên các mục khác).

Màu lấy từ bảng màu của chính ảnh map nên phao, gợn cùng bảng với nền. Chạy: python gui/cong-cu/dung_man_tai.py
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import GOC, GUI, MAP  # noqa: E402

NGUON = MAP / "ben-ong-ba" / "xem" / "map-toan-canh.png"
RA = GUI / "anh" / "man-tai"
DU_LIEU = GUI / "du-lieu.json"

CAT = (250, 300, 960, 540)  # x, y, rộng, cao (ô của map Bến Cây Gạo)
PHAO_O = (750, 392)  # điểm mặt nước dưới phao, toạ độ trong ảnh nền: nước trống giữa bến đá và cầu tre

VIEN = (0x3F, 0x2E, 0x2B)
DO, DO_TOI, DO_SANG = (0xE6, 0x3A, 0x22), (0xAD, 0x2E, 0x21), (0xF6, 0x63, 0x35)
TRANG, TRANG_TOI = (0xF6, 0xF2, 0xE8), (0xCB, 0xB7, 0x99)
VANG = (0xF0, 0xC2, 0x54)
GON = (0xB2, 0xE7, 0xF7)


def dung_nen() -> tuple[int, int]:
    x, y, w, h = CAT
    anh = Image.open(NGUON).convert("RGB").crop((x, y, x + w, y + h))
    mau = sorted(c for _, c in anh.getcolors(1 << 16) or [])
    if not mau or len(mau) > 256:
        raise SystemExit(f"ảnh map có {len(mau) or 'quá nhiều'} màu, không lưu bảng màu nguyên vẹn được")
    # ánh xạ đúng từng màu sang chỉ số bảng màu (không lượng tử hoá, không đổi pixel nào)
    px = np.asarray(anh).astype(np.uint32)
    ma = (px[..., 0] << 16) | (px[..., 1] << 8) | px[..., 2]
    bang = np.array([(r << 16) | (g << 8) | b for r, g, b in mau], np.uint32)
    p = Image.fromarray(np.searchsorted(bang, ma).astype(np.uint8), "P")
    p.putpalette([v for c in mau for v in c])
    p.save(RA / "nen.png", optimize=True)
    if np.any(np.asarray(Image.open(RA / "nen.png").convert("RGB")) != np.asarray(anh)):
        raise SystemExit("nen.png lệch màu so với ảnh map")
    return w, h


def dung_phao() -> tuple[int, int, int]:
    """Trả (rộng, cao, hàng mặt nước)."""
    w, h, nuoc = 11, 13, 11
    mau = np.zeros((h, w, 4), np.uint8)
    than = np.zeros((h, w), bool)
    cx, cy, r = 5, 8.5, 3.6
    for yy in range(h):
        for xx in range(w):
            if yy < nuoc and (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                than[yy, xx] = True
    que = np.zeros((h, w), bool)
    que[1:5, cx] = True
    hinh = than | que
    # viền 8 hướng quanh hình, cắt ở mặt nước (phần dưới chìm)
    vien = np.zeros_like(hinh)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            vien |= np.roll(np.roll(hinh, dy, 0), dx, 1)
    vien &= ~hinh
    vien[nuoc + 1:, :] = False
    mau[vien] = (*VIEN, 255)
    for yy, xx in zip(*np.nonzero(que)):
        mau[yy, xx] = (*(DO if yy <= 2 else VANG), 255)
    cot = np.nonzero(than.any(0))[0]
    for yy, xx in zip(*np.nonzero(than)):
        tren = yy <= 7
        phai = xx >= cot.max() - 0 or (xx == cot.max() - 1 and yy >= 9)
        sang = xx <= cot.min() + 1 and yy in (6, 7) if tren else xx == cot.min() + 1 and yy == 8
        if tren:
            c = DO_TOI if phai else DO_SANG if sang else DO
        else:
            c = TRANG_TOI if phai else TRANG
        mau[yy, xx] = (*c, 255)
    Image.fromarray(mau, "RGBA").save(RA / "phao.png", optimize=True)
    return w, h, nuoc


def dung_gon() -> tuple[int, int, int]:
    """Dải khung gợn: trả (rộng một khung, cao, số khung)."""
    w, h, so = 31, 11, 4
    dai = np.zeros((h, w * so, 4), np.uint8)
    cx, cy = w // 2, h // 2
    for i in range(3):
        rx, ry = 6 + 4.5 * i, 2 + 1.5 * i
        cham = set()
        for k in range(720):
            a = 2 * math.pi * k / 720
            # gạch ngắn: bỏ bớt cung, vòng ngoài thưa hơn (như tan dần), không vẽ nửa sau phao (bị phao che)
            doan = (a / (2 * math.pi) * (10 + 2 * i)) % 1
            if doan > (0.62 - 0.12 * i):
                continue
            x = round(cx + rx * math.cos(a))
            y = round(cy + ry * math.sin(a))
            cham.add((x, y))
        for x, y in cham:
            if 0 <= x < w and 0 <= y < h:
                dai[y, i * w + x] = (*GON, 255)
    Image.fromarray(dai, "RGBA").save(RA / "gon.png", optimize=True)
    return w, h, so


def main() -> None:
    RA.mkdir(parents=True, exist_ok=True)
    nw, nh = dung_nen()
    pw, ph, nuoc = dung_phao()
    gw, gh, so = dung_gon()
    du = json.loads(DU_LIEU.read_text(encoding="utf-8")) if DU_LIEU.exists() else {}
    tuong = lambda p: p.relative_to(GOC).as_posix()  # noqa: E731
    du["manTai"] = {
        "nguon": {"map": "ben-ong-ba", "x": CAT[0], "y": CAT[1]},
        "nen": {"file": tuong(RA / "nen.png"), "w": nw, "h": nh},
        "phao": {"file": tuong(RA / "phao.png"), "w": pw, "h": ph, "x": PHAO_O[0] - pw // 2, "y": PHAO_O[1] - nuoc},
        "gon": {"file": tuong(RA / "gon.png"), "w": gw, "h": gh, "so": so, "x": PHAO_O[0] - gw // 2, "y": PHAO_O[1] - gh // 2},
    }
    DU_LIEU.write_text(json.dumps(du, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for f in ("nen.png", "phao.png", "gon.png"):
        print(f, (RA / f).stat().st_size, "byte")


if __name__ == "__main__":
    main()
