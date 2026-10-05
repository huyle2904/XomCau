"""Ô tranh pixel của màn mở đầu (game/mo-dau.js, bước 2: vì sao đáy nước nứt khe).

Nguồn: gui/nguon/mo-dau-o-tranh.webp (GPT Image 2, tham chiếu tai-lieu/thiet-ke/khe-nut.md khung 4 và gui/xem/xem-bo-gui.png):
sông làng cắt ngang dưới mặt nước, ống nước thải, rác trôi, ghe hút cát, đáy sông nứt khe ánh ngọc.
Cách làm như icon pixel (gui/cong-cu/lam_icon_px.py): thu BOX về lưới RONG x CAO, ép bảng màu chung
(cong-cu-chung/bang-mau-chung.npy) cộng 4 màu ngọc của khe nứt (màu nối thêm cho Đồi Thông, map/README.md), bỏ màu gần đen tuyền,
dọn hạt lẻ (ô khác cả 4 ô kề và gần màu nhiều nhất trong 8 ô kề thì lấy màu đó). Ảnh đặc kín khung, không viền ngoài (khung gỗ do GUI).
Game hiện mỗi pixel 2 px thiết kế (máy tính) hoặc 1 px thiết kế (điện thoại), luôn nguyên lần px thiết bị.

Ra: gui/anh/mo-dau/o-tranh.png
Chạy: python gui/cong-cu/dung_o_tranh.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import GUI  # noqa: E402
from xu_ly_sprite import nearest_palette, tai_bang_mau  # noqa: E402

NGUON = GUI / "nguon" / "mo-dau-o-tranh.webp"
RA = GUI / "anh" / "mo-dau" / "o-tranh.png"
RONG, CAO = 192, 108
NGOC = [(134, 227, 216), (63, 205, 196), (34, 174, 176), (19, 138, 147)]
TOI_NHAT = 40  # độ sáng tối thiểu: màu tối hơn bỏ khỏi bảng, ô tối rơi về nâu than
DON_NGUONG = 60


def bang_mau() -> np.ndarray:
    p = tai_bang_mau().astype(np.float64)
    p = p[p.mean(axis=1) >= TOI_NHAT]
    return np.vstack([p, np.array(NGOC, np.float64)])


def don_hat(q: np.ndarray) -> np.ndarray:
    h, w = q.shape[:2]
    ra = q.copy()
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            c = q[y, x]
            ke4 = [q[y - 1, x], q[y + 1, x], q[y, x - 1], q[y, x + 1]]
            if any((k == c).all() for k in ke4):
                continue
            ke8 = [tuple(q[y + dy, x + dx]) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx]
            nhieu = max(set(ke8), key=ke8.count)
            if np.abs(np.array(nhieu, int) - c.astype(int)).sum() <= DON_NGUONG:
                ra[y, x] = nhieu
    return ra


def dung() -> None:
    im = Image.open(NGUON).convert("RGB")
    # cắt về đúng tỉ lệ RONG:CAO quanh tâm
    w, h = im.size
    if w / h > RONG / CAO:
        nw = round(h * RONG / CAO)
        im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = round(w * CAO / RONG)
        im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    nho = np.array(im.resize((RONG, CAO), Image.Resampling.BOX), np.float64)
    q = nearest_palette(nho, bang_mau()).astype(np.uint8)
    q = don_hat(q)
    RA.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(q, "RGB").save(RA, optimize=True)
    print(f"{RA}: {RONG}x{CAO}, {len(np.unique(q.reshape(-1, 3), axis=0))} màu")


if __name__ == "__main__":
    dung()
