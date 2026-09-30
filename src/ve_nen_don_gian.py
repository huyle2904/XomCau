"""Vẽ nền phòng câu Ao Làng bằng code: lát gạch, cỏ, ao, cây, giếng.

Phong cách đơn giản, màu phẳng, ít chi tiết, góc nhìn từ trên xuống hơi nghiêng
(thấy mặt trên của vật thể và một chút mặt trước), kiểu game mobile 2D cổ điển.
Vẽ ở 480x270 (1 pixel game = 1 pixel ảnh), phóng to bằng số nguyên khi hiển thị.
"""
from __future__ import annotations

from PIL import Image, ImageDraw

W, H = 480, 270

C = {
    "troi": (168, 220, 255), "troi2": (198, 236, 255), "may": (255, 255, 255), "may2": (226, 241, 251),
    "hang_cay": (88, 169, 95), "hang_cay2": (63, 143, 78),
    "tuong": (243, 228, 200), "tuong_vien": (185, 156, 120), "mai": (217, 118, 79), "mai_vien": (157, 74, 44),
    "co": (127, 203, 92), "co_dam": (107, 184, 76), "co_bong": (100, 172, 70), "hoa_vang": (255, 242, 122), "hoa_hong": (255, 159, 184),
    "gach": (231, 220, 194), "gach_ron": (205, 191, 157), "gach_sang": (244, 237, 219), "gach_vien": (179, 162, 124),
    "da": (220, 220, 210), "da_ron": (184, 184, 173), "da_sang": (242, 242, 234), "da_vien": (142, 142, 132), "da_mat": (170, 170, 160),
    "nuoc": (86, 196, 234), "nuoc_bong": (63, 176, 220), "song": (234, 250, 255), "song2": (154, 227, 246),
    "sen": (88, 184, 79), "sen_vien": (58, 138, 55), "hoa_sen": (255, 159, 199), "hoa_sen2": (255, 111, 168), "nhuy": (255, 224, 102),
    "tan": (79, 175, 82), "tan_toi": (59, 144, 68), "tan_sang": (126, 211, 106), "tan_vien": (47, 107, 51),
    "than": (138, 90, 53), "than_vien": (94, 59, 31),
    "go": (185, 134, 79), "go_toi": (148, 99, 56), "go_vien": (94, 59, 31),
    "rom": (227, 189, 98), "rom_toi": (199, 154, 60), "rom_vien": (155, 122, 50),
    "ghe_do": (226, 59, 59), "ghe_do2": (176, 36, 36),
}


def _rrect(d: ImageDraw.ImageDraw, box, r, fill=None, outline=None):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=1)


def ve_troi(img, d):
    d.rectangle([0, 0, W, 27], fill=C["troi"])
    d.rectangle([0, 28, W, 36], fill=C["troi2"])
    for x, y, w in [(36, 7, 36), (186, 4, 42), (360, 10, 30)]:
        d.rectangle([x, y + 4, x + w, y + 9], fill=C["may"])
        d.rectangle([x + 4, y + 1, x + int(w * 0.45), y + 4], fill=C["may"])
        d.rectangle([x + int(w * 0.5), y, x + int(w * 0.8), y + 4], fill=C["may"])
        d.rectangle([x + 1, y + 9, x + w - 1, y + 10], fill=C["may2"])


def ve_hang_cay_va_nha(img, d):
    for x in range(-6, W + 12, 13):
        d.ellipse([x, 30, x + 18, 50], fill=C["hang_cay"])
        d.ellipse([x + 2, 40, x + 16, 52], fill=C["hang_cay2"])
    for x in [48, 106, 330, 392]:
        d.rectangle([x, 39, x + 20, 48], fill=C["tuong"], outline=C["tuong_vien"])
        d.rectangle([x + 8, 42, x + 12, 48], fill=C["tuong_vien"])
        d.polygon([(x - 3, 39), (x + 23, 39), (x + 18, 32), (x + 2, 32)], fill=C["mai"], outline=C["mai_vien"])
    # cổng làng
    d.rectangle([218, 28, 225, 52], fill=C["tuong"], outline=C["tuong_vien"])
    d.rectangle([255, 28, 262, 52], fill=C["tuong"], outline=C["tuong_vien"])
    d.polygon([(212, 29), (268, 29), (262, 22), (218, 22)], fill=C["mai"], outline=C["mai_vien"])
    d.rectangle([226, 30, 254, 33], fill=C["go"], outline=C["go_vien"])


def ve_co(img, d):
    d.rectangle([0, 50, W, H], fill=C["co"])
    for ty in range(52, H, 11):
        for tx in range(0, W, 11):
            h = (tx * 73856093) ^ (ty * 19349663)
            h &= 0xFFFFFF
            x, y = tx + h % 8, ty + (h >> 4) % 8
            if h % 3 == 0:
                d.point([(x, y + 1), (x + 1, y), (x + 2, y + 1)], fill=C["co_dam"])
            elif h % 23 == 0:
                d.point([(x, y)], fill=C["hoa_vang"] if h % 2 else C["hoa_hong"])
                d.point([(x, y + 1)], fill=C["co_dam"])


def ve_loi_gach(img):
    mask = Image.new("L", (W, H), 0)
    m = ImageDraw.Draw(mask)
    m.rounded_rectangle([70, 68, 410, 228], radius=12, fill=255)
    for box in ([0, 138, 70, 160], [410, 138, W, 160], [222, 228, 258, H], [222, 50, 258, 68]):
        m.rectangle(box, fill=255)
    tex = Image.new("RGB", (W, H), C["gach"])
    t = ImageDraw.Draw(tex)
    for y in range(0, H, 7):
        t.line([(0, y), (W, y)], fill=C["gach_ron"])
        t.line([(0, y + 1), (W, y + 1)], fill=C["gach_sang"])
        off = 0 if (y // 7) % 2 == 0 else 6
        for x in range(off, W, 12):
            t.line([(x, y), (x, y + 6)], fill=C["gach_ron"])
    img.paste(tex, (0, 0), mask)
    # viền lối đi
    edge = mask.point(lambda v: 255 if v else 0)
    px = edge.load()
    out = img.load()
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if px[x, y] and (not px[x - 1, y] or not px[x + 1, y] or not px[x, y - 1] or not px[x, y + 1]):
                out[x, y] = C["gach_vien"]


def ve_ao(img, d):
    # thành ao nhìn từ trên: mặt đá, thấy mặt trong của bờ phía xa
    _rrect(d, [86, 82, 394, 214], 10, fill=C["da"], outline=C["da_vien"])
    for x in range(92, 390, 9):
        d.line([(x, 83), (x, 87)], fill=C["da_ron"])
        d.line([(x + 4, 209), (x + 4, 213)], fill=C["da_ron"])
    for y in range(90, 208, 9):
        d.line([(87, y), (91, y)], fill=C["da_ron"])
        d.line([(389, y), (393, y)], fill=C["da_ron"])
    d.line([(96, 83), (384, 83)], fill=C["da_sang"])
    _rrect(d, [92, 88, 388, 208], 6, fill=C["da_mat"], outline=C["da_vien"])
    _rrect(d, [92, 93, 388, 208], 6, fill=C["nuoc"], outline=C["da_vien"])
    d.rectangle([98, 94, 382, 96], fill=C["nuoc_bong"])
    for i, y in enumerate(range(104, 204, 9)):
        for x in range(102 + (i % 2) * 13, 378, 26):
            h = ((x * 2654435761) ^ (y * 40503)) & 0xFFFF
            if h % 5 > 1:
                continue
            x2 = x + h % 9
            d.point([(x2, y), (x2 + 1, y - 1), (x2 + 2, y - 1), (x2 + 3, y), (x2 + 4, y)], fill=C["song"])
            d.point([(x2 + 1, y + 1), (x2 + 2, y + 1)], fill=C["song2"])
    for x, y in [(182, 128), (300, 150), (242, 176)]:
        d.point([(x, y - 2), (x, y - 1), (x - 2, y), (x - 1, y), (x, y), (x + 1, y), (x + 2, y), (x, y + 1), (x, y + 2)], fill=C["song"])
    # lá sen và hoa sen ở 2 góc
    for cx, cy in [(106, 110), (119, 104), (114, 121), (372, 190), (360, 197), (375, 201)]:
        d.ellipse([cx - 5, cy - 3, cx + 5, cy + 3], fill=C["sen"], outline=C["sen_vien"])
        d.line([(cx, cy), (cx + 4, cy - 2)], fill=C["sen_vien"])
    for cx, cy in [(121, 112), (366, 188)]:
        d.polygon([(cx - 3, cy + 1), (cx, cy - 4), (cx + 3, cy + 1)], fill=C["hoa_sen"], outline=C["hoa_sen2"])
        d.point([(cx, cy - 1)], fill=C["nhuy"])


def ve_cay(d, cx, day, r):
    d.ellipse([cx - r, day - 3, cx + r, day + 3], fill=C["co_bong"])
    d.rectangle([cx - 2, day - 12, cx + 2, day], fill=C["than"], outline=C["than_vien"])
    top = day - 12 - 2 * r
    d.ellipse([cx - r, top, cx + r, day - 8], fill=C["tan"], outline=C["tan_vien"])
    d.ellipse([cx - r + 3, top + r, cx + r - 1, day - 9], fill=C["tan_toi"])
    d.ellipse([cx - r + 4, top + 3, cx + 2, top + r], fill=C["tan_sang"])
    d.ellipse([cx - r, top, cx + r, day - 8], outline=C["tan_vien"])


def ve_bui(d, x0, x1, y):
    for x in range(x0, x1, 12):
        d.ellipse([x, y, x + 16, y + 14], fill=C["tan"], outline=C["tan_vien"])
        d.ellipse([x + 3, y + 6, x + 15, y + 14], fill=C["tan_toi"])
        d.point([(x + 5, y + 4), (x + 11, y + 7)], fill=C["hoa_hong"] if (x // 12) % 2 else C["hoa_vang"])


def ve_gieng(d, cx, day):
    d.ellipse([cx - 18, day - 4, cx + 18, day + 4], fill=C["co_bong"])
    d.rectangle([cx - 15, day - 12, cx + 15, day], fill=C["da_mat"], outline=C["da_vien"])
    for x in range(cx - 12, cx + 15, 7):
        d.line([(x, day - 12), (x, day)], fill=C["da_ron"])
    d.ellipse([cx - 15, day - 18, cx + 15, day - 6], fill=C["da"], outline=C["da_vien"])
    d.ellipse([cx - 10, day - 16, cx + 10, day - 8], fill=C["nuoc_bong"], outline=C["da_vien"])
    d.rectangle([cx - 14, day - 36, cx - 12, day - 12], fill=C["go"], outline=C["go_vien"])
    d.rectangle([cx + 12, day - 36, cx + 14, day - 12], fill=C["go"], outline=C["go_vien"])
    d.polygon([(cx - 18, day - 34), (cx + 18, day - 34), (cx + 13, day - 42), (cx - 13, day - 42)], fill=C["rom"], outline=C["rom_vien"])
    d.line([(cx, day - 34), (cx, day - 20)], fill=C["go_vien"])
    d.rectangle([cx - 2, day - 20, cx + 2, day - 16], fill=C["go_toi"], outline=C["go_vien"])


def ve_choi(d, x, y):
    d.ellipse([x - 4, y + 36, x + 56, y + 44], fill=C["co_bong"])
    d.rectangle([x, y + 16, x + 52, y + 40], fill=C["go"], outline=C["go_vien"])
    for yy in range(y + 21, y + 40, 5):
        d.line([(x + 1, yy), (x + 51, yy)], fill=C["go_toi"])
    d.rectangle([x + 20, y + 26, x + 32, y + 40], fill=C["go_vien"])
    d.polygon([(x - 6, y + 17), (x + 58, y + 17), (x + 48, y), (x + 4, y)], fill=C["rom"], outline=C["rom_vien"])
    for xx in range(x, x + 54, 6):
        d.line([(xx, y + 4), (xx - 3, y + 16)], fill=C["rom_toi"])


def ve_ghe(d, x, y):
    d.rectangle([x, y, x + 6, y + 2], fill=C["ghe_do"], outline=C["ghe_do2"])
    d.line([(x, y + 3), (x, y + 6)], fill=C["ghe_do2"])
    d.line([(x + 6, y + 3), (x + 6, y + 6)], fill=C["ghe_do2"])


def ve_bang(d, x, y):
    d.rectangle([x + 8, y + 9, x + 10, y + 22], fill=C["than"], outline=C["than_vien"])
    d.rectangle([x, y, x + 18, y + 10], fill=C["rom"], outline=C["go_vien"])
    d.polygon([(x + 5, y + 5), (x + 9, y + 3), (x + 12, y + 5), (x + 9, y + 7)], fill=C["nuoc_bong"])
    d.polygon([(x + 12, y + 5), (x + 15, y + 3), (x + 15, y + 7)], fill=C["nuoc_bong"])


def ve_ghe_da(d, x, y):
    d.rectangle([x, y, x + 24, y + 4], fill=C["go"], outline=C["go_vien"])
    d.rectangle([x + 2, y + 5, x + 4, y + 9], fill=C["go_toi"], outline=C["go_vien"])
    d.rectangle([x + 20, y + 5, x + 22, y + 9], fill=C["go_toi"], outline=C["go_vien"])


def ve_nen() -> Image.Image:
    img = Image.new("RGB", (W, H), C["co"])
    d = ImageDraw.Draw(img)
    ve_troi(img, d)
    ve_co(img, d)
    ve_hang_cay_va_nha(img, d)
    ve_loi_gach(img)
    d = ImageDraw.Draw(img)
    ve_ao(img, d)
    ve_cay(d, 34, 104, 17)
    ve_choi(d, 420, 80)
    ve_cay(d, 458, 206, 14)
    ve_cay(d, 30, 190, 14)
    ve_gieng(d, 44, 246)
    ve_bui(d, 70, 214, 256)
    ve_bui(d, 266, 470, 256)
    ve_ghe_da(d, 148, 58)
    ve_ghe_da(d, 308, 58)
    ve_ghe(d, 76, 114)
    ve_ghe(d, 76, 176)
    ve_ghe(d, 398, 172)
    ve_bang(d, 262, 232)
    return img


if __name__ == "__main__":
    import sys
    out = ve_nen()
    base = sys.argv[1] if len(sys.argv) > 1 else "."
    out.save(f"{base}/nen-don-gian-ao-lang.png")
    out.resize((W * 4, H * 4), Image.Resampling.NEAREST).save(f"{base}/nen-don-gian-ao-lang-x4.png")
