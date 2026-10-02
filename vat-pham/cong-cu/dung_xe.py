"""Phương tiện (diễn viên mềm, AGENTS.md mục 3, 6) và màn chuyển map: MẪU bước 1 để người dùng duyệt.

Chạy: python vat-pham/cong-cu/dung_xe.py

Vào (ảnh GPT Image 2; tham chiếu nhan-vat/nguon/goc/nam-xuong.png, nam-trai.png cho nét, viền, màu và
map/ben-ong-ba/xem/map-toan-canh.png cho góc nhìn 3/4):
- vat-pham/nguon/xe-may-mem.webp: xe máy tay ga, 5 hướng trên một hàng (xuống, xuống trái, trái, lên trái, lên).
- vat-pham/nguon/xe-dap-vf3-mem.webp: xe đạp mini có giỏ và xe điện mini dáng VF 3 (không logo), hướng xuống trái.
- vat-pham/nguon/xe-buyt-mem.webp: xe buýt nhìn ngang quay phải, bánh tròn rời để quay bằng code.
- vat-pham/nguon/nen-duong.webp: dải cảnh quê và phố xa (lớp xa màn chuyển map, cảnh nên giữ pixel).

Xe mềm: giữ độ phân giải gốc ảnh AI (khoảng 6-7 px ảnh mỗi ô map, như ảnh gốc nhân vật), không thu về lưới,
không ép bảng màu. Xoá nền trắng: nền là vùng gần trắng nối ra mép ảnh (và lỗ trắng tinh lớn kín bên trong, như lòng
bánh xe đạp); dải mép 3 px quanh nền tách màu viền ra khỏi trắng (pixel = a * viền + (1 - a) * trắng), nên mép
mềm sạch, không viền trắng.
Cỡ: mỗi xe một `tiLeAnh` (px thế giới mỗi px ảnh) chọn để xe khớp người cao 57 ô (1 ô = 1672/960 px thế giới):
xe máy dài 80 ô (đo ở hướng trái), xe đạp dài 70 ô, VF 3 cao 78 ô, xe buýt cao 100 ô; mọi hướng của một xe
cùng `tiLeAnh` vì AI vẽ cùng tỉ lệ trên một ảnh.
Neo đất: giữa điểm đáy thấp nhất nửa trái và nửa phải hình (hai bánh); điểm ngồi: đỉnh giữa mảng màu yên
(xe máy nâu, xe đạp kem), hướng nhìn thẳng và VF 3 thì ước. Hướng phải là lật hướng trái.

Ra:
- vat-pham/anh/xe/<id>/<hướng>.png và khoá "xe" ở cuối vat-pham/du-lieu.json (chỉ thay khoá này).
- gui/anh/chuyen-map/xe-buyt.png (thân, bánh vẽ sẵn), xe-buyt-banh.png (một bánh tròn rời để quay bằng code),
  xe-buyt-khung.png (4 khung bánh quay 18 độ một khung và nhún, dùng khi không quay bằng code),
  nen-xa.png, nen-gan.png (pixel), chuyen-map.json.
- Ảnh duyệt ngoài repo: %TEMP%/xom-so-gui/xe-mem-mau.png (cỡ thật trong game ở s = 2) và xe-mem-mau-x2.png (s = 4).
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "map" / "cong-cu"))
sys.path.insert(0, str(GOC / "cong-cu-chung"))
from chung import M, ve_bang  # noqa: E402

NGUON = GOC / "vat-pham" / "nguon"
ANH_XE = GOC / "vat-pham" / "anh" / "xe"
CHUYEN = GOC / "gui" / "anh" / "chuyen-map"
TAM = Path(os.environ.get("TEMP", "C:/Users/Administrator/AppData/Local/Temp")) / "xom-so-gui"
VIEN = np.array([0x3F, 0x2E, 0x2B], float)
O_THE = 1672 / 960  # px thế giới mỗi ô map

HUONG_AI = ["xuong", "xuong-trai", "trai", "len-trai", "len"]
LAT = {"xuong-phai": "xuong-trai", "phai": "trai", "len-phai": "len-trai"}
# nguồn: (ảnh, thứ tự vật trái sang phải, hướng); co: (hướng đo, "dai" hoặc "cao", số ô)
XE = {
    "xe-may": {"ten": "Xe máy", "nguon": [("xe-may-mem", i, h) for i, h in enumerate(HUONG_AI)], "co": ("trai", "dai", 80)},
    "xe-dap": {"ten": "Xe đạp mini", "nguon": [("xe-dap-vf3-mem", 0, "xuong-trai")], "co": ("xuong-trai", "dai", 70)},
    "vf3": {"ten": "VinFast VF 3", "nguon": [("xe-dap-vf3-mem", 1, "xuong-trai")], "co": ("xuong-trai", "cao", 78)},
}
MAU_YEN = {"xe-may": lambda r, g, b: 60 < r < 130 and g < 85 and b < 70 and r > g + 20,  # yên nâu
           "xe-dap": lambda r, g, b: r > 225 and g > 205 and 150 < b < 215}  # yên kem
BUS_CAO = 100  # ô
CAT_NEN_XA = (16, 277)  # đoạn lặp nền xa trên lưới 364 ô của nen-duong.webp (chốt cố định, xem nen_xa)


# ---------- tách nền mềm ----------

def nen_trang(p: Path) -> np.ndarray:
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    return np.array(bg.convert("RGB")).astype(float)


def tach_nen(rgb: np.ndarray) -> np.ndarray:
    """RGB trên nền trắng -> RGBA mép mềm sạch."""
    gan_trang = rgb.min(-1) > 232
    lab, _ = ndimage.label(gan_trang)
    mep = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    nen = np.isin(lab, list(mep))
    # lỗ trắng tinh lớn kín bên trong (lòng bánh xe đạp, khoảng giữa nan)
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
    mep_mo = dai & (a < 0.98)
    out[mep_mo, :3] = VIEN  # màu thật của mép là viền, phần sáng là trắng nền đã tách
    out[..., 3] = np.round(a * 255).astype(np.uint8)
    return out


def cac_vat(a: np.ndarray, gop: int = 12, min_px: int = 4000) -> list[np.ndarray]:
    m = a[..., 3] > 40
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=gop))
    ra = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        mm = (lab[sl] == i + 1) & m[sl]
        if mm.sum() < min_px:
            continue
        c = a[sl].copy()
        c[~(lab[sl] == i + 1)] = 0
        ra.append((sl[1].start, cat_sat(c)))
    return [c for _, c in sorted(ra, key=lambda t: t[0])]


def cat_sat(a: np.ndarray) -> np.ndarray:
    ys, xs = np.where(a[..., 3] > 0)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


# ---------- neo, điểm ngồi ----------

def neo_dat(a: np.ndarray) -> list[int]:
    duc = a[..., 3] > 128
    w = a.shape[1]
    day = np.array([np.where(duc[:, x])[0].max() if duc[:, x].any() else -1 for x in range(w)])
    diem = []
    for c0, c1 in ((0, w // 2), (w // 2, w)):
        d = day[c0:c1]
        cot = np.where(d >= d.max() - 1)[0] + c0
        diem.append((cot.mean(), d.max()))
    (x1, y1), (x2, y2) = diem
    return [int(round((x1 + x2) / 2)), int(round((y1 + y2) / 2))]


def diem_ngoi(id_: str, a: np.ndarray, huong: str) -> list[int]:
    h, w = a.shape[:2]
    if id_ in MAU_YEN and huong != "xuong":
        f = MAU_YEN[id_]
        r, g, b = (a[..., i].astype(int) for i in range(3))
        m = (a[..., 3] > 200) & np.vectorize(f)(r, g, b)
        m[int(h * 0.65):] = False
        lab, n = ndimage.label(m)
        if n:
            sz = ndimage.sum(m, lab, range(1, n + 1))
            if sz.max() >= 200:
                ys, xs = np.where(lab == np.argmax(sz) + 1)
                return [int(round(xs.mean())), int(ys.min())]
    return [w // 2, int(round(h * 0.4))]  # ước: yên khuất (nhìn thẳng) hoặc ghế lái VF 3


def luu(a: np.ndarray, p: Path) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a.astype(np.uint8), "RGBA").save(p)


def the(p: list[int], ti_le: float) -> list[float]:
    return [round(p[0] * ti_le, 1), round(p[1] * ti_le, 1)]


# ---------- xe ----------

def dung_xe() -> tuple[dict, dict]:
    shutil.rmtree(ANH_XE, ignore_errors=True)
    vat = {}
    du, anh = {}, {}
    for id_, x in XE.items():
        hinh = {}
        for ten, i, h in x["nguon"]:
            if ten not in vat:
                vat[ten] = cac_vat(tach_nen(nen_trang(NGUON / f"{ten}.webp")))
            hinh[h] = vat[ten][i]
        h_do, kieu, so_o = x["co"]
        a = hinh[h_do]
        ti_le = so_o * O_THE / (a.shape[1] if kieu == "dai" else a.shape[0])
        huong = {}
        for h, a in hinh.items():
            luu(a, ANH_XE / id_ / f"{h}.png")
            anh[(id_, h)] = (a, ti_le)
            neo, ngoi = neo_dat(a), diem_ngoi(id_, a, h)
            huong[h] = {"file": f"vat-pham/anh/xe/{id_}/{h}.png", "anh": [a.shape[1], a.shape[0]],
                        "o": [round(a.shape[1] * ti_le / O_THE), round(a.shape[0] * ti_le / O_THE)],
                        "neo": neo, "ngoi": ngoi, "neoThe": the(neo, ti_le), "ngoiThe": the(ngoi, ti_le)}
        du[id_] = {"id": id_, "ten": x["ten"], "mem": True, "tiLeAnh": round(ti_le, 5),
                   "lat": {p: t for p, t in LAT.items() if t in hinh}, "huong": huong}
    return du, anh


def ghi_du_lieu(du: dict) -> None:
    """Thêm hoặc thay khoá "xe" ở cuối vat-pham/du-lieu.json (mỗi hướng một dòng), giữ nguyên chữ của các khoá khác."""
    p = GOC / "vat-pham" / "du-lieu.json"
    s = p.read_text(encoding="utf-8")
    i = s.find(',\n  "xe": ')
    if i >= 0:
        s = s[:i] + "\n}\n"
    dong = []
    for x in du.values():
        huong = ",\n".join(f'      "{h}": {json.dumps(v, ensure_ascii=False)}' for h, v in x["huong"].items())
        dau = {k: v for k, v in x.items() if k != "huong"}
        dong.append("    " + json.dumps(dau, ensure_ascii=False)[:-1] + ', "huong": {\n' + huong + "\n    }}")
    s = s.rstrip().rstrip("}").rstrip() + ',\n  "xe": [\n' + ",\n".join(dong) + "\n  ]\n}\n"
    d = json.loads(s)
    assert list(d)[-1] == "xe" and len(d["xe"]) == len(du)
    p.write_text(s, encoding="utf-8")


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


# ---------- ảnh duyệt ----------

def thu(im: Image.Image, f: float) -> Image.Image:
    """Thu mịn ảnh mềm (Lanczos trên màu nhân alpha để mép không viền sáng)."""
    a = np.array(im).astype(float) / 255
    pre = np.dstack([a[..., :3] * a[..., 3:], a[..., 3:]])
    size = (max(1, round(im.width * f)), max(1, round(im.height * f)))
    ch = [np.array(Image.fromarray((pre[..., i] * 255).astype(np.uint8)).resize(size, Image.LANCZOS)) / 255
          for i in range(4)]
    al = np.clip(ch[3], 1e-6, 1)
    rgb = np.dstack([np.clip(ch[i] / al, 0, 1) for i in range(3)])
    return Image.fromarray((np.dstack([rgb, ch[3]]) * 255).round().astype(np.uint8))


def xem(anh: dict, bus: dict, xa: dict, gan: dict, s: int, ten: str) -> None:
    """Cỡ như trong game: 1 ô = s px thiết bị; ảnh mềm thu mịn, cảnh pixel phóng nearest s lần."""
    map_anh = Image.open(GOC / "map" / "ben-ong-ba" / "xem" / "map-toan-canh.png").convert("RGBA")
    nv = Image.open(GOC / "nhan-vat" / "nguon" / "goc" / "nam-xuong.png").convert("RGBA")
    nv = nv.crop(nv.getbbox())
    nv = thu(nv, 57 * s / nv.height)
    px = s / O_THE  # px thiết bị mỗi px thế giới
    hang = [("xe-may", h) for h in HUONG_AI] + [("xe-may", "phai"), ("xe-dap", "xuong-trai"), ("vf3", "xuong-trai")]
    cot = []
    for id_, h in hang:
        a, tl = anh[(id_, LAT.get(h, h))]
        im = thu(Image.fromarray(a), tl * px)
        if h in LAT:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        cot.append((id_, h, im))
    PAD = 8 * s
    W = sum(nv.width + im.width + 3 * PAD for _, _, im in cot) + PAD
    H1 = max(max(im.height for _, _, im in cot), nv.height) + 2 * PAD + 14 * s
    o = map_anh.crop((880, 440, 1000, 470))
    o = o.resize((o.width * s, o.height * s), Image.NEAREST)
    hang1 = Image.new("RGBA", (W, H1))
    for x in range(0, W, o.width):
        for y in range(0, H1, o.height):
            hang1.alpha_composite(o, (x, y))
    d = ImageDraw.Draw(hang1)
    f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 7 * s)
    x = PAD
    for id_, h, im in cot:
        day = H1 - PAD
        hang1.alpha_composite(nv, (x, day - nv.height))
        x += nv.width + PAD
        hang1.alpha_composite(im, (x, day - im.height))
        o_ = round(im.width / s), round(im.height / s)
        d.text((x, 4 * s), f"{id_} {h} {o_[0]}x{o_[1]} ô", font=f, fill=(42, 26, 20))
        x += im.width + 2 * PAD
    # màn chuyển map: lớp xa, lớp gần (pixel, phóng s), xe buýt mềm khung 1
    xa_im = Image.open(GOC / xa["file"])
    gan_im = Image.open(GOC / gan["file"])
    xa_im = xa_im.resize((xa_im.width * s, xa_im.height * s), Image.NEAREST)
    gan_im = gan_im.resize((gan_im.width * s, gan_im.height * s), Image.NEAREST)
    bus_im = thu(Image.open(GOC / bus["than"]["file"]), bus["tiLeAnh"] * px)
    Wb = max(W, bus_im.width + 40 * s)
    hang2 = Image.new("RGBA", (Wb, xa_im.height + gan_im.height))
    for x in range(0, Wb, xa_im.width):
        hang2.alpha_composite(xa_im, (x, 0))
    for x in range(0, Wb, gan_im.width):
        hang2.alpha_composite(gan_im, (x, xa_im.height))
    neo_y = round(bus["neo"][1] * bus["tiLeAnh"] * px)
    hang2.alpha_composite(bus_im, (20 * s, xa_im.height + gan["matDuong"] * s - neo_y))
    out = Image.new("RGBA", (max(W, Wb), H1 + 10 * s + hang2.height), (246, 231, 200, 255))
    out.alpha_composite(hang1, (0, 0))
    out.alpha_composite(hang2, (0, H1 + 10 * s))
    out.convert("RGB").save(TAM / ten)


def main() -> None:
    TAM.mkdir(parents=True, exist_ok=True)
    du, anh = dung_xe()
    ghi_du_lieu(du)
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
    xem(anh, bus, xa, gan, 2, "xe-mem-mau.png")
    xem(anh, bus, xa, gan, 4, "xe-mem-mau-x2.png")
    for id_, x in du.items():
        print(id_, "tiLeAnh", x["tiLeAnh"], {h: (v["anh"], v["o"]) for h, v in x["huong"].items()})
    print("xe buýt", bus["o"], "ô, ảnh", bus["than"]["anh"], "bánh r", bus["banh"]["banKinh"], bus["banh"]["tam"])


if __name__ == "__main__":
    main()
