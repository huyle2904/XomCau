"""Tách sheet thú cưng mềm 6 hàng (tư thế) x 3 cột (hướng); giữ nét, màu, alpha và độ phân giải ảnh gốc.

Chạy: python vat-pham/cong-cu/dung_thu_cung.py
Sheet AI không chia lưới đều (sprite hàng này lấn sang ô hàng kia), nên tách theo vùng liền (alpha) của cả sheet rồi xếp
hàng theo tâm dọc, cột theo tâm ngang; sheet phải ra đúng 18 vùng lớn. Chỉ ghi lại khoá banDongHanh của du-lieu.json.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import VAT_PHAM  # noqa: E402

HUONG = ("xuong", "trai", "len")
TU_THE = ("di-0", "di-1", "ngoi", "nam", "xin", "vui")


# Vùng liền: nới mask 2 px để chân, tai rời vài px vẫn chung một sprite; vùng nhỏ hơn 0,2% sheet là vết bẩn của AI.
NOI = 2
NHO_NHAT = 0.002


def tach_sheet(im: Image.Image, ten: str) -> list[list[Image.Image]]:
    a = np.array(im)
    # RGB rác trong vùng alpha thấp của nguồn không phải màu của sprite; thân (250-254) thành 255.
    a[a[..., 3] < 10] = 0
    a[..., 3][a[..., 3] >= 250] = 255
    m = a[..., 3] > 40
    nhan, _ = ndimage.label(ndimage.binary_dilation(m, iterations=NOI))
    vung = []
    for i, o in enumerate(ndimage.find_objects(nhan), 1):
        if o is None or (m[o] & (nhan[o] == i)).sum() < NHO_NHAT * m.size:
            continue
        cy = (o[0].start + o[0].stop) / 2
        cx = (o[1].start + o[1].stop) / 2
        vung.append((cy, cx, i, o))
    if len(vung) != 18:
        raise ValueError(f"{ten}: {len(vung)} vùng lớn, cần đúng 18 (6 tư thế x 3 hướng)")
    vung.sort()
    ra = []
    for r in range(6):
        hang = sorted(vung[r * 3:r * 3 + 3], key=lambda v: v[1])
        ra.append([])
        for _, _, i, o in hang:
            o2 = (slice(max(0, o[0].start - NOI), o[0].stop + NOI), slice(max(0, o[1].start - NOI), o[1].stop + NOI))
            c = a[o2].copy()
            c[nhan[o2] != i] = 0  # bỏ phần sprite bên cạnh lọt vào hộp
            anh = Image.fromarray(c)
            ra[-1].append(anh.crop(anh.getbbox()))
    return ra


def main() -> None:
    p = VAT_PHAM / "du-lieu.json"
    text = p.read_text(encoding="utf-8")
    ds = json.loads(text)["banDongHanh"]
    review = Image.new("RGBA", (2160, len(ds) * 220), "#77C947")
    draw = ImageDraw.Draw(review)
    for row, pet in enumerate(ds):
        source = Image.open(VAT_PHAM / pet["hinh"]["nguon"]).convert("RGBA")
        cells = tach_sheet(source, pet["id"])
        # Một hệ số cho mọi tư thế (cao lúc ngồi hướng xuống là caoO ô), để nằm không phóng to, nhảy không co lại.
        scale = pet["hinh"]["caoO"] / cells[2][0].height
        frames = {}
        root = VAT_PHAM / "anh" / "thu-cung" / pet["id"]
        root.mkdir(parents=True, exist_ok=True)
        for r, pose in enumerate(TU_THE):
            frames[pose] = {}
            for c, direction in enumerate(HUONG):
                image = cells[r][c]
                file = root / f"{pose}-{direction}.png"
                image.save(file)
                # Neo theo vùng chân dưới cùng, không theo hộp bao cả đuôi.
                alpha = np.array(image)[..., 3]
                feet = np.nonzero(alpha[round(image.height * 0.88):] > 128)[1]
                anchor_x = float(np.median(feet)) if feet.size else image.width / 2
                frames[pose][direction] = {"file": file.relative_to(VAT_PHAM).as_posix(),
                                          "neo": [anchor_x, image.height],
                                          "oMoiPx": scale}
                preview = image.resize((max(1, round(image.width * scale * 3)),
                                        max(1, round(image.height * scale * 3))), Image.Resampling.LANCZOS)
                x = (r * 3 + c) * 120
                if c == 0:
                    draw.text((x, row * 220 + 8), pose, fill="#3F2E2B")
                # đường đất (nâu) và neo (đỏ) để soi chân chạm đất
                draw.line((x, row * 220 + 195, x + 110, row * 220 + 195), fill="#A66E3C")
                review.alpha_composite(preview, (x + 55 - round(anchor_x * scale * 3), row * 220 + 195 - preview.height))
                draw.rectangle((x + 54, row * 220 + 194, x + 56, row * 220 + 196), fill="#D94935")
        pet["anh"] = frames
        # Ảnh thẻ (chợ, hồ sơ): tư thế ngồi hướng xuống của chính sheet mềm, để thẻ trông đúng con người chơi nhận.
        card = VAT_PHAM / "anh" / "the" / f"{pet['id']}.webp"
        card.parent.mkdir(parents=True, exist_ok=True)
        cells[2][0].save(card, lossless=True)
        shadow = np.array(cells[2][0])
        shadow[..., :3] = (22, 38, 44)
        out = VAT_PHAM / "anh" / "the-bong" / card.name
        out.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(shadow).save(out, lossless=True)
        print(pet["id"], source.size, "18 khung", "ô/px", round(scale, 5))
    # Giữ nguyên các khoá do worker khác sở hữu, kể cả cách xuống dòng.
    start = re.search(r'"banDongHanh"\s*:\s*', text).end()
    _, end = json.JSONDecoder().raw_decode(text[start:])
    block = "[\n" + ",\n".join("    " + json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in ds) + "\n  ]"
    p.write_text(text[:start] + block + text[start + end:], encoding="utf-8")
    out = VAT_PHAM / "xem" / "thu-cung.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    review.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    main()
