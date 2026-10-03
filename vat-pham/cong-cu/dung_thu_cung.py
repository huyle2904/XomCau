"""Tách sheet thú cưng mềm 6 hàng x 3 hướng; giữ nét và độ phân giải ảnh gốc.

Chạy: python vat-pham/cong-cu/dung_thu_cung.py
Chỉ cập nhật thuộc tính anh của banDongHanh, không đụng xe hay phần dữ liệu khác.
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


def tach(im: Image.Image, hang: int, cot: int) -> Image.Image:
    w, h = im.size
    a = np.array(im.crop((round(cot * w / 3), round(hang * h / 6),
                          round((cot + 1) * w / 3), round((hang + 1) * h / 6))))
    # RGB rác trong vùng alpha 0 của nguồn không phải màu của sprite.
    a[a[..., 3] < 10] = 0
    a[..., 3][a[..., 3] >= 250] = 255
    labels, n = ndimage.label(a[..., 3] > 10)
    if not n:
        raise ValueError(f"Ô trống: hàng {hang}, cột {cot}")
    counts = np.bincount(labels.ravel())
    counts[0] = 0
    keep = labels == counts.argmax()
    # Giữ mép khử răng cưa quanh thành phần chính, bỏ bụi ngoài sprite.
    keep = ndimage.binary_dilation(keep, iterations=2)
    a[~keep] = 0
    out = Image.fromarray(a)
    return out.crop(out.getbbox())


def main() -> None:
    p = VAT_PHAM / "du-lieu.json"
    text = p.read_text(encoding="utf-8")
    ds = json.loads(text)["banDongHanh"]
    review = Image.new("RGBA", (2160, len(ds) * 220), "#77C947")
    draw = ImageDraw.Draw(review)
    for row, pet in enumerate(ds):
        source = Image.open(VAT_PHAM / pet["hinh"]["nguon"]).convert("RGBA")
        cells = [[tach(source, r, c) for c in range(3)] for r in range(6)]
        # Một hệ số cho mọi tư thế, để nằm không bị phóng to và nhảy không co lại.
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
                review.alpha_composite(preview, (x, row * 220 + 195 - preview.height))
        pet["anh"] = frames
        # Ảnh thẻ cũ mèo mướp vẫn giữ; ba loài mới lấy tư thế ngồi mềm.
        card = VAT_PHAM / "anh" / "the" / f"{pet['id']}.webp"
        if pet["id"] != "meo-muop":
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
    block = json.dumps(ds, ensure_ascii=False, indent=2)
    p.write_text(text[:start] + block + text[start + end:], encoding="utf-8")
    out = VAT_PHAM / "xem" / "thu-cung.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    review.convert("RGB").save(out)
    print(out)


if __name__ == "__main__":
    main()
