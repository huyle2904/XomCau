"""Thú cưng pixel B (AGENTS.md mục 3, 6; vat-pham/README.md mục Thú cưng).

Chạy: python vat-pham/cong-cu/dung_thu_cung.py

Vào: vat-pham/nguon/<id>-pixel.webp (khoá `hinh.nguon` của banDongHanh): GPT Image 2 vẽ pixel từ sheet mềm cũ xếp đúng cỡ
đích và mẫu pixel B đã duyệt; 6 hàng tư thế (TU_THE) x 5 cột hướng (xuong, xuong-trai, trai, len-trai, len), nền trong suốt.
Ra: vat-pham/anh/thu-cung/<id>.png (atlas), khoá banDongHanh[].anh, khung của du-lieu.json, ảnh thẻ anh/the/<id>.webp và
the-bong/<id>.webp (tư thế ngồi hướng xuống, phóng nguyên lần nearest), ảnh duyệt vat-pham/xem/thu-cung-pixel-b.png.

- Mỗi hình về ô lưới theo tâm (hàng = tâm dọc / cao ô, cột = tâm ngang / rộng ô), các mảnh rời trong cùng ô gộp một hình.
- Bắt lưới: cỡ khối k chung cho sheet = cao lúc ngồi hướng xuống / (2 x caoO); pha lưới dò từng hình; ánh xạ Lab về bảng
  chung (như xe, dung_xe.BangXe), alpha cứng, bỏ pixel lẻ, viền ngoài #3F2E2B.
- Neo: đáy khung, ngang là trung vị các cột có điểm ở 12% dưới cùng (giữa các chân, không theo đuôi).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import VAT_PHAM  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dung_xe import B, PL, Atlas, lam_sach, the  # noqa: E402

HUONG = ("xuong", "xuong-trai", "trai", "len-trai", "len")
TU_THE = ("di-0", "di-1", "ngoi", "nam", "xin", "vui")
XEM = VAT_PHAM / "xem" / "thu-cung-pixel-b.png"


def tach(a: np.ndarray, ten: str) -> dict[tuple[int, int], tuple]:
    """Hộp (x0, y0, x1, y1, mặt nạ) theo ô (hàng, cột) của lưới 6 x 5."""
    dac = (a[..., 3] > 0).astype(np.uint8)
    k, lab, st, ce = cv2.connectedComponentsWithStats(dac)
    H, W = dac.shape
    o = {}
    for i in range(1, k):
        if st[i, 4] < 40:
            continue
        r, c = int(ce[i, 1] // (H / 6)), int(ce[i, 0] // (W / 5))
        o.setdefault((r, c), []).append(i)
    if len(o) != 30:
        raise ValueError(f"{ten}: {len(o)} ô có hình, cần đúng 30 (6 tư thế x 5 hướng)")
    ra = {}
    for rc, ds in o.items():
        lon = max(st[i, 4] for i in ds)
        giu = np.isin(lab, [i for i in ds if st[i, 4] >= 0.02 * lon])
        ys, xs = np.where(giu)
        ra[rc] = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1, giu[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    return ra


def neo(idx: np.ndarray) -> tuple[int, int]:
    h = idx.shape[0]
    chan = np.nonzero(idx[round(h * 0.88):] >= 0)[1]
    return int(round(np.median(chan))) if chan.size else idx.shape[1] // 2, h


def main() -> None:
    p = VAT_PHAM / "du-lieu.json"
    text = p.read_text(encoding="utf-8")
    ds = json.loads(text)["banDongHanh"]
    s = 3
    font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 14)
    o_rong, o_cao = 56, 62
    review = Image.new("RGBA", (o_rong * 30 * s, (o_cao * s + 24) * len(ds)), "#77C947")
    draw = ImageDraw.Draw(review)
    (VAT_PHAM / "anh" / "thu-cung").mkdir(parents=True, exist_ok=True)
    for row, pet in enumerate(ds):
        pet["hinh"]["nguon"] = f"nguon/{pet['id']}-pixel.webp"
        a = PL.nap_sheet(VAT_PHAM / pet["hinh"]["nguon"])
        hop = tach(a, pet["id"])
        ngoi = hop[(TU_THE.index("ngoi"), 0)]
        k = (ngoi[3] - ngoi[1]) / (2 * pet["hinh"]["caoO"])
        at = Atlas(512)
        khung = {}
        y0 = row * (o_cao * s + 24)
        for r, tt in enumerate(TU_THE):
            khung[tt] = {}
            for c, h in enumerate(HUONG):
                idx = lam_sach(PL.bat_hinh(a, hop[(r, c)], k, B))
                nx, ny = neo(idx)
                rgba = B.ra_rgba(idx)
                khung[tt][h] = [*at.them(rgba), -nx, -ny]
                if (tt, h) == ("ngoi", "xuong"):
                    the(pet["id"], rgba)
                x = (r * 5 + c) * o_rong
                if c == 0:
                    draw.text((x * s + 4, y0 + 2), f"{pet['id']} {tt}", font=font, fill="#3F2E2B")
                draw.line((x * s, y0 + 24 + (o_cao - 4) * s, (x + o_rong - 2) * s, y0 + 24 + (o_cao - 4) * s), fill="#A66E3C", width=s)
                tile = Image.fromarray(rgba).resize((rgba.shape[1] * s, rgba.shape[0] * s), Image.NEAREST)
                review.paste(tile, ((x + o_rong // 2 - nx) * s, y0 + 24 + (o_cao - 4 - ny) * s), tile)
        at.luu(VAT_PHAM / "anh" / "thu-cung" / f"{pet['id']}.png")
        pet["anh"] = f"anh/thu-cung/{pet['id']}.png"
        pet["khung"] = khung
        print(pet["id"], "k", round(k, 3), {tt: khung[tt]["xuong"][2:4] for tt in TU_THE})
    # chỉ thay khoá banDongHanh, giữ nguyên chữ các khoá khác
    start = re.search(r'"banDongHanh"\s*:\s*', text).end()
    _, end = json.JSONDecoder().raw_decode(text[start:])
    block = "[\n" + ",\n".join("    " + json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in ds) + "\n  ]"
    p.write_text(text[:start] + block + text[start + end:], encoding="utf-8")
    review.convert("RGB").save(XEM)
    print(XEM)


if __name__ == "__main__":
    main()
