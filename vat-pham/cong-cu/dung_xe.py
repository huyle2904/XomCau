"""Phương tiện (diễn viên mềm, AGENTS.md mục 3, 6) và màn chuyển map.

Chạy: python vat-pham/cong-cu/dung_xe.py

Vào (GPT Image 2, nền trong suốt; tham chiếu nhan-vat/nguon/goc/nam-xuong.png, nam-trai.png cho nét, viền, màu và
ảnh xe đã duyệt ở bước trước cho dáng xe):
- vat-pham/nguon/xe-may-mem.webp, xe-dap-mem.webp, vf3-mem.webp: mỗi xe 5 hướng trên một hàng, cùng một camera hơi
  từ trên xuống: xuống, xuống trái, trái, lên trái, lên.
- vat-pham/nguon/xe-may-xuong-mem.webp: hướng xuống của xe máy vẽ lại riêng (bản trên sheet cho thấy yên cao hơn
  tay lái, lệch góc nhìn so với các hướng khác).
- vat-pham/nguon/xe-buyt-mem.webp, nen-duong.webp: xe buýt và cảnh xa của màn chuyển map.

Xe mềm: giữ độ phân giải ảnh AI (khoảng 6-9 px ảnh mỗi ô map), không thu về lưới, không ép bảng màu. Alpha của
ảnh AI được làm sạch (dưới 10 thành 0, trên 248 thành 255); sau cùng quầng mờ (alpha dưới 16) bỏ đi và pixel mờ sáng
sát nền lấy màu nét viền nâu (mep_toi), nên không có viền sáng.

Đo, không ước (số đo tay ghi ở XE, theo toạ độ ảnh từng hướng khi vừa tách ra khỏi sheet):
- cham: hoành độ gần đúng của điểm chạm đất từng bánh nhìn thấy; script tìm đáy bóng thật quanh đó.
- k (độ nghiêng camera, px dọc trên mỗi px sâu): ở hai hướng chéo, hai điểm chạm cách nhau dx, dy và
  cos b = dx / chiều dài cơ sở (đo ở hướng trái), k = dy / (chiều dài cơ sở * sin b); lấy trung bình hai hướng chéo.
- neo (tâm xe trên mặt đất): giữa hai điểm chạm; hướng nhìn thẳng (xuống, lên) thì từ điểm chạm của bánh gần lùi
  lên nửa chiều dài cơ sở * k; VF 3 lùi thêm nửa vệt bánh (đo ở hướng xuống) về phía bên xa.
- tay (tâm tay nắm), ngoi (chỗ đặt hông người lái; VF 3: đỉnh lưng ghế lái nhìn qua kính): đo tay trên ảnh phóng có
  lưới. Yên khuất sau đầu xe ở hướng xuống thì tính từ yên đo ở hướng trái: cao yên + độ lùi của yên * k.
- Cỡ từng hướng: cao tay lái và cao yên (từ neo, đã trừ độ cao do chiều sâu * k) phải bằng hướng trái; hệ số mỗi
  hướng là trung bình nhân hai tỉ số, ảnh hướng đó được phóng hoặc thu mịn theo hệ số này, nên cả xe dùng một
  tiLeAnh. Hướng trái đặt cỡ cả xe: xe máy dài 80 ô, xe đạp cao 56 ô, VF 3 cao 75 ô (giữ cỡ đã duyệt ở bước 1).
  VF 3 chỉ có một số đo (lưng ghế) nên giữ cỡ sheet (chinhCo False), chỉ in tỉ số.
- Bánh quay: mỗi bánh nhìn thấy mặt ghi vành (elip của vùng quay) và trục (moay-ơ, AI hay vẽ lệch tâm vành). Điểm
  trong vùng có toạ độ (rho, t): điểm = trục + rho * (vành(t) - trục), nên nan và lỗ luôn nối trục với vành dù trục
  lệch. Khung i quay i * chu kỳ / 4 ngược chiều kim đồng hồ (xe đi sang trái); pixel thân xe đè lên bánh (càng, ống
  xả, bàn đạp, theo màu thân, nét viền tối dính thân và các hình con nhộng che) giữ nguyên.
  Bánh mâm (xe máy, VF 3): lấy mẫu chính ảnh mâm ở t + góc quay, chỗ khuất lấy ở góc lệch bội số chu kỳ lỗ.
  Bánh nan (xe đạp): nan AI không đều nên vẽ lại nan bằng code (màu trung vị nan gốc) trong vùng từ moay-ơ tới mép
  trong vòng lốp kem đo theo từng góc. Hướng xuống, lên: bánh nhìn thẳng, không có khung quay.

Ra:
- vat-pham/anh/xe/<id>/<hướng>.png (ảnh tĩnh = khung 0) và <hướng>-khung.png (4 khung bánh quay cạnh nhau) cho
  hướng có bánh quay; khoá "xe" ở cuối vat-pham/du-lieu.json (chỉ thay khoá này).
- gui/anh/chuyen-map/: xe-buyt.png, xe-buyt-banh.png, xe-buyt-khung.png, nen-xa.png, nen-gan.png, chuyen-map.json.
- Ảnh duyệt: vat-pham/xem/xe-8-huong.png (trên: 3 xe x 8 hướng cạnh người mềm ở s = 2 và 4 khung bánh quay; dưới: bản
  phóng s = 4 có dấu neo xanh, điểm ngồi đỏ).
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from scipy.ndimage import map_coordinates

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import GOC, GUI, MAP, NHAN_VAT, VAT_PHAM  # noqa: E402

sys.path.insert(0, str(MAP / "cong-cu"))
from chung import M, ve_bang  # noqa: E402

NGUON = VAT_PHAM / "nguon"
ANH_XE = VAT_PHAM / "anh" / "xe"
XEM = VAT_PHAM / "xem"
CHUYEN = GUI / "anh" / "chuyen-map"
VIEN = np.array([0x3F, 0x2E, 0x2B], float)
O_THE = 1672 / 960  # px thế giới mỗi ô map

HUONG_AI = ["xuong", "xuong-trai", "trai", "len-trai", "len"]
LAT = {"xuong-phai": "xuong-trai", "phai": "trai", "len-phai": "len-trai"}
HUONG_8 = ["xuong", "xuong-trai", "trai", "len-trai", "len", "len-phai", "phai", "xuong-phai"]
SO_VAT = {"xe-may-mem.webp": 5, "xe-may-xuong-mem.webp": 1, "xe-dap-mem.webp": 5, "vf3-mem.webp": 5}
SO_KHUNG = 4
BUS_CAO = 100  # ô
CAT_NEN_XA = (16, 277)  # đoạn lặp nen-xa trên lưới 364 ô của nen-duong.webp (chốt cố định, xem nen_xa)


def banh(vong, truc=None, che=()):
    """vong: (cx, cy, u, v, R) elip vùng quay: điểm(t) = (cx + u cos t, cy + v cos t + R sin t); truc: moay-ơ;
    che: các hình con nhộng ((x1, y1), (x2, y2), bán kính) của thân xe đè lên bánh."""
    return {"vong": vong, "truc": truc or vong[:2], "che": list(che)}


def nan_dap(cx, cy, Rb, s, t, truc=None, che=()):
    """Bánh xe đạp: vùng quay tới giữa vòng lốp kem (Rb, s = u / R, t = v / R đo bằng khớp elip vòng kem)."""
    return banh((cx, cy, s * Rb, t * Rb, Rb), truc, che)


def mam(cx, cy, R, s=1.0, t=0.0, r=0.55):
    """Bánh mâm (xe máy, VF 3): R là nửa dây cung dọc của lốp qua tâm; vùng quay tới r * R (trong mép mâm)."""
    return banh((cx, cy, s * R * r, t * R * r, R * r))


XE = {
    "xe-may": {
        "ten": "Xe máy", "co": ("dai", 80), "chuKy": 30,  # 12 lỗ mâm
        "nguon": {"xuong": ("xe-may-xuong-mem.webp", 0, 0.3432), "xuong-trai": ("xe-may-mem.webp", 1, 1.0),
                  "trai": ("xe-may-mem.webp", 2, 1.0), "len-trai": ("xe-may-mem.webp", 3, 1.0),
                  "len": ("xe-may-mem.webp", 4, 1.0)},
        "cham": {"xuong": [151], "xuong-trai": [68, 325], "trai": [77, 440], "len-trai": [94, 280], "len": [150]},
        "tay": {"xuong": [(35, 108), (265, 108)], "xuong-trai": [(45, 108), (238, 132)], "trai": [(210, 118)],
                "len-trai": [(62, 150), (245, 92)], "len": [(42, 107), (262, 107)]},
        "ngoi": {"xuong": None, "xuong-trai": (255, 175), "trai": (315, 180), "len-trai": (205, 215), "len": (150, 195)},
        "banh": {
            "trai": [banh((78.1, 368.0, 40, 0, 40), che=[((78, 367), (104, 305), 11)]),
                     banh((444.0, 371.0, 36, 0, 36), che=[((360, 365), (428, 368), 27), ((432, 300), (440, 345), 10)])],
            "xuong-trai": [banh((93.0, 380.0, 31, -3.6, 36), truc=(100, 377), che=[((100, 378), (112, 312), 12)])],
        },
    },
    "xe-dap": {
        "ten": "Xe đạp mini", "co": ("cao", 56), "chuKy": 36,  # 20 nan đan chéo: hình lặp sau 2 nan
        # nan vẽ lại bằng code: từ vòng moay-ơ (rTruc) ra tới vòng lốp kem, đan chéo lệch 15 độ, lõi dày 2.4 px
        "nan": {"so": 20, "rTruc": 0.2, "lech": 15, "day": 2.4},
        "nguon": {h: ("xe-dap-mem.webp", i, 1.0) for i, h in enumerate(HUONG_AI)},
        "cham": {"xuong": [133], "xuong-trai": [78, 318], "trai": [108, 494], "len-trai": [85, 298], "len": [138]},
        "tay": {"xuong": [(30, 18), (250, 27)], "xuong-trai": [(80, 15), (290, 68)], "trai": [(215, 48)],
                "len-trai": [(50, 65), (222, 18)], "len": [(35, 28), (250, 22)]},
        "ngoi": {"xuong": None, "xuong-trai": (295, 135), "trai": (400, 116), "len-trai": (240, 140), "len": (141, 130)},
        "banh": {
            "trai": [nan_dap(108.7, 316.2, 87.2, 0.937, 0.003), nan_dap(495.9, 313.9, 89.6, 0.907, -0.009)],
            "xuong-trai": [nan_dap(94.5, 339.6, 83.1, 0.719, -0.156, truc=(103, 341)),
                           nan_dap(336.7, 310.6, 79.7, 0.504, -0.273, truc=(342, 312),
                                   che=[((262, 388), (312, 388), 13), ((276, 330), (283, 383), 10)])],
            "len-trai": [nan_dap(78.6, 309.9, 83.4, 0.652, 0.038, truc=(75, 310)),
                         nan_dap(283.2, 336.8, 85.0, 0.534, 0.130, truc=(278, 340))],
        },
    },
    "vf3": {
        "ten": "VinFast VF 3", "co": ("cao", 75), "chuKy": 45,  # 8 lỗ mâm
        # chỉ có một số đo (lưng ghế lái nhìn qua kính, mờ ở hướng lên trái): ghi tỉ số nhưng giữ cỡ của sheet
        "chinhCo": False,
        "nguon": {h: ("vf3-mem.webp", i, 1.0) for i, h in enumerate(HUONG_AI)},
        "cham": {"xuong": [46, 307], "xuong-trai": [250, 405], "trai": [92, 431], "len-trai": [172, 38], "len": [38, 274]},
        "tay": {},
        "ngoi": {"xuong": (226, 85), "xuong-trai": (240, 92), "trai": (294, 87), "len-trai": (262, 72), "len": (94, 85)},
        "banh": {
            "trai": [mam(92.1, 290.1, 63.9), mam(430.9, 290.2, 63.8)],
            "xuong-trai": [mam(258.8, 312.0, 56.6, 0.461, -0.242), mam(418.3, 257.5, 53.8, 0.475, -0.250)],
            "len-trai": [mam(156.4, 297.9, 60.9, 0.481, 0.167), mam(24.4, 248.3, 51.7, 0.406, 0.209)],
        },
    },
}


# ---------- ảnh mềm ----------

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


def sach_alpha(a: np.ndarray, lo: int = 10, hi: int = 248) -> np.ndarray:
    """Alpha ảnh AI nền trong suốt: nhiễu dưới lo thành 0, thân (250-254) thành 255."""
    a = a.copy()
    al = np.clip((a[..., 3].astype(float) - lo) / (hi - lo), 0, 1)
    a[..., 3] = np.round(al * 255).astype(np.uint8)
    a[a[..., 3] == 0, :3] = 0
    return a


def mep_toi(a: np.ndarray, tru: np.ndarray | None = None) -> np.ndarray:
    """Quầng mờ sáng của ảnh AI (alpha dưới 16) thành trong suốt; pixel mờ cạnh nền trong suốt (tối đa 2 px) mà sáng
    hơn nét viền thì lấy màu nét viền: mép mọi diễn viên là nét nâu, nên không còn viền sáng do ảnh AI hay do phóng
    Lanczos. tru: vùng bánh quay (nan vẽ lại có mép riêng), bỏ qua. Không cắt lại khung ảnh, toạ độ đo giữ nguyên."""
    a = a.copy()
    a[a[..., 3] < 16] = 0
    al = a[..., 3]
    tru = np.zeros(al.shape, bool) if tru is None else tru
    gan_nen = ndimage.binary_dilation((al == 0) & ~tru, iterations=2)
    lum = a[..., :3].astype(float) @ [0.299, 0.587, 0.114]
    sua = gan_nen & ~tru & (al > 0) & (al < 160) & (lum > VIEN @ [0.299, 0.587, 0.114] + 40)
    a[sua, :3] = VIEN.astype(np.uint8)
    return a


def cat_sat(a: np.ndarray) -> np.ndarray:
    ys, xs = np.where(a[..., 3] > 0)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def tach_cot(a: np.ndarray, n: int) -> list[np.ndarray]:
    """n vật xếp một hàng, cách nhau bằng dải cột trống; bỏ đốm rời nhỏ quanh mỗi vật."""
    cot = (a[..., 3] > 128).any(0)
    lab, _ = ndimage.label(cot)
    sl = [(s[0].start, s[0].stop) for s in ndimage.find_objects(lab)]
    while len(sl) > n:
        khe = [sl[i + 1][0] - sl[i][1] for i in range(len(sl) - 1)]
        i = int(np.argmin(khe))
        sl[i] = (sl[i][0], sl[i + 1][1])
        del sl[i + 1]
    ra = []
    for x0, x1 in sl:
        c = a[:, x0:x1].copy()
        lab2, k2 = ndimage.label(ndimage.binary_dilation(c[..., 3] > 40, iterations=3))
        sz = ndimage.sum(np.ones_like(lab2), lab2, range(1, k2 + 1))
        c[~np.isin(lab2, [i + 1 for i, s in enumerate(sz) if s >= 0.02 * sz.max()])] = 0
        ra.append(cat_sat(c))
    return ra


def doi_co(a: np.ndarray, f: float) -> np.ndarray:
    """Phóng/thu mịn ảnh mềm: Lanczos trên màu nhân alpha để mép không viền sáng."""
    if abs(f - 1) < 1e-6:
        return a
    pm = a.astype(float) / 255
    pm[..., :3] *= pm[..., 3:]
    size = (max(1, round(a.shape[1] * f)), max(1, round(a.shape[0] * f)))
    ch = [np.array(Image.fromarray(np.round(pm[..., i] * 255).astype(np.uint8)).resize(size, Image.LANCZOS)) / 255
          for i in range(4)]
    al = np.clip(ch[3], 0, 1)
    rgb = np.dstack([np.clip(ch[i] / np.maximum(al, 1e-6), 0, 1) for i in range(3)])
    out = np.round(np.dstack([rgb, al]) * 255).astype(np.uint8)
    out[out[..., 3] == 0, :3] = 0
    return out


def thu(im: Image.Image, f: float) -> Image.Image:
    return Image.fromarray(doi_co(np.array(im.convert("RGBA")), f))


def luu(a: np.ndarray, p: Path) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a.astype(np.uint8), "RGBA").save(p)


# ---------- đo ----------

def day_bong(a: np.ndarray) -> np.ndarray:
    duc = a[..., 3] > 128
    return np.array([np.where(duc[:, x])[0].max() if duc[:, x].any() else -1 for x in range(a.shape[1])])


def diem_cham(a: np.ndarray, x0: float, rong: int = 40) -> tuple[float, float]:
    """Điểm chạm đất của bánh quanh cột x0: hàng thấp nhất của bóng, giữa các cột chạm hàng đó (lệch tối đa 1.5 px)."""
    yb = day_bong(a).astype(float)
    lo, hi = max(0, int(x0 - rong)), min(len(yb), int(x0 + rong))
    seg = yb[lo:hi]
    cot = np.where(seg >= seg.max() - 1.5)[0] + lo
    return float(cot.mean()), float(seg.max())


def kieu_nhin(h: str) -> int:
    """+1: đầu xe hướng về người xem, -1: đuôi xe hướng về người xem, 0: nhìn ngang."""
    return {"xuong": 1, "xuong-trai": 1, "trai": 0, "len-trai": -1, "len": -1}[h]


def do_xe(id_: str, x: dict, hinh: dict) -> dict:
    """Điểm chạm, k, neo, ngồi, hệ số cỡ mỗi hướng (theo toạ độ ảnh tách từ sheet, trước khi đổi cỡ)."""
    cham = {h: sorted(diem_cham(hinh[h], c) for c in x["cham"][h]) for h in HUONG_AI}
    (xa, ya), (xb, yb) = cham["trai"]
    co_so = xb - xa
    cheo = {}
    for h in ("xuong-trai", "len-trai"):
        (x1, y1), (x2, y2) = cham[h]
        cb = abs(x2 - x1) / co_so
        sb = np.sqrt(max(1 - cb * cb, 1e-6))
        cheo[h] = (cb, sb, abs(y2 - y1) / (co_so * sb))
    k = float(np.mean([v[2] for v in cheo.values()]))
    xe_hoi = not x["tay"]
    vet = (cham["xuong"][1][0] - cham["xuong"][0][0]) if xe_hoi else 0.0

    def neo(h):
        c = cham[h]
        if h in ("xuong", "len"):
            cx, cy = np.mean([p[0] for p in c]), np.mean([p[1] for p in c])
            return [cx, cy - co_so / 2 * k]
        (x1, y1), (x2, y2) = c
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if not xe_hoi:
            return [mx, my]
        if h == "trai":
            return [mx, my - vet / 2 * k]
        cb, sb, _ = cheo[h]
        return [mx - vet / 2 * sb if h == "xuong-trai" else mx + vet / 2 * sb, my - vet / 2 * k * cb]

    neo_h = {h: neo(h) for h in HUONG_AI}
    sb_h = {"xuong": 1.0, "len": 1.0, "trai": 0.0, **{h: v[1] for h, v in cheo.items()}}
    # cao (px, từ neo) và độ lùi về sau (px, dọc trục) của tay lái và yên ở hướng trái
    nx, ny = neo_h["trai"]
    goc = {}
    if x["tay"]:
        tay = x["tay"]["trai"]
        goc["tay"] = (ny - np.mean([p[1] for p in tay]), np.mean([p[0] for p in tay]) - nx)
    goc["yen"] = (ny - x["ngoi"]["trai"][1], x["ngoi"]["trai"][0] - nx)

    def cao_kv(ten, h):  # cao biểu kiến mong đợi ở hướng h (px của hướng trái)
        z, lui = goc[ten]
        return z + kieu_nhin(h) * lui * k * sb_h[h]

    he_so, ty = {}, {}
    for h in HUONG_AI:
        nyh = neo_h[h][1]
        r = {}
        if x["tay"]:
            r["tay"] = cao_kv("tay", h) / (nyh - np.mean([p[1] for p in x["tay"][h]]))
        if x["ngoi"][h] is not None:
            r["yen"] = cao_kv("yen", h) / (nyh - x["ngoi"][h][1])
        ty[h] = r
        he_so[h] = float(np.exp(np.mean(np.log(list(r.values()))))) if x.get("chinhCo", True) else 1.0
    ngoi = {}
    for h in HUONG_AI:
        if x["ngoi"][h] is not None:
            ngoi[h] = list(x["ngoi"][h])
        else:  # yên khuất sau đầu xe: tính từ yên ở hướng trái
            ngoi[h] = [neo_h[h][0], neo_h[h][1] - cao_kv("yen", h) / he_so[h]]
    return {"cham": cham, "k": k, "coSo": co_so, "vet": vet, "neo": neo_h, "ngoi": ngoi, "heSo": he_so, "tiSo": ty}


# ---------- bánh quay ----------

def mau_than(id_: str, a: np.ndarray) -> np.ndarray:
    """Pixel thân xe (không phải bánh) theo màu: xe đạp khung xanh bạc hà, giỏ, phản quang; xe máy dè đỏ."""
    f = a[..., :3].astype(np.float32) / 255
    mx, mn = f.max(-1), f.min(-1)
    s = (mx - mn) / np.maximum(mx, 1e-6)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
    if id_ == "xe-dap":
        return ((hue > 70) & (hue < 175) & (s > 0.12) & (mx > 0.35)) | ((hue > 10) & (hue < 50) & (s > 0.45) & (mx > 0.45))
    if id_ == "xe-may":
        return ((hue < 20) | (hue > 340)) & (s > 0.45) & (mx > 0.45)
    return np.zeros(a.shape[:2], bool)


def toa_do_banh(b: dict, shape) -> tuple:
    """Pixel trong vùng quay: (ys, xs, rho, t) với điểm = trục + rho * (vành(t) - trục)."""
    cx, cy, u, v, R = b["vong"]
    hx, hy = b["truc"]
    T = np.linspace(0, 2 * np.pi, 4096, endpoint=False)
    ex, ey = cx + u * np.cos(T) - hx, cy + v * np.cos(T) + R * np.sin(T) - hy
    al = np.unwrap(np.arctan2(ey, ex))
    if al[-1] < al[0]:
        raise ValueError("vành phải đi theo chiều kim đồng hồ quanh trục")
    al_m, T_m = np.append(al, al[0] + 2 * np.pi), np.append(T, 2 * np.pi)
    x0, x1 = int(np.floor(cx - abs(u) - abs(hx - cx) - 2)), int(np.ceil(cx + abs(u) + abs(hx - cx) + 2))
    y0 = int(np.floor(cy - np.hypot(v, R) - abs(hy - cy) - 2))
    y1 = int(np.ceil(cy + np.hypot(v, R) + abs(hy - cy) + 2))
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, shape[1] - 1), min(y1, shape[0] - 1)
    ys, xs = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    dx, dy = xs - hx, ys - hy
    ap = (np.arctan2(dy, dx) - al[0]) % (2 * np.pi) + al[0]
    t = np.interp(ap, al_m, T_m)
    rho = np.hypot(dx, dy) / np.hypot(cx + u * np.cos(t) - hx, cy + v * np.cos(t) + R * np.sin(t) - hy)
    m = rho <= 1
    return ys[m], xs[m], rho[m], t[m]


def che_con_nhong(shape, che) -> np.ndarray:
    ys, xs = np.mgrid[:shape[0], :shape[1]]
    m = np.zeros(shape[:2], bool)
    for (x1, y1), (x2, y2), r in che:
        d = np.array([x2 - x1, y2 - y1], float)
        tt = np.clip(((xs - x1) * d[0] + (ys - y1) * d[1]) / max(d @ d, 1e-6), 0, 1)
        m |= np.hypot(xs - x1 - tt * d[0], ys - y1 - tt * d[1]) <= r
    return m


def ve_nan(b: dict, ys, xs, phi: float, nan: dict, mau: np.ndarray) -> np.ndarray:
    """RGBA (0-1) của các pixel (ys, xs): nan thẳng từ vòng moay-ơ tới giữa vòng lốp kem, đan chéo (nan chẵn lệch
    +lech, nan lẻ lệch -lech độ ở đầu moay-ơ), lõi màu nan gốc, mép tối hơn, quay phi."""
    cx, cy, u, v, R = b["vong"]
    hx, hy = b["truc"]

    def diem(ts, rr):
        return np.array([hx + rr * (cx + u * np.cos(ts) - hx), hy + rr * (cy + v * np.cos(ts) + R * np.sin(ts) - hy)])

    buoc = 2 * np.pi / nan["so"]
    kc = np.full(len(ys), np.inf)
    for j in range(nan["so"]):
        tj = j * buoc + phi
        p1 = diem(tj + np.radians(nan["lech"]) * (1 if j % 2 == 0 else -1), nan["rTruc"])
        d = diem(tj, 1.0) - p1
        tt = np.clip(((xs - p1[0]) * d[0] + (ys - p1[1]) * d[1]) / (d @ d), 0, 1)
        kc = np.minimum(kc, np.hypot(xs - p1[0] - tt * d[0], ys - p1[1] - tt * d[1]))
    loi = np.clip(nan["day"] / 2 + 0.5 - kc, 0, 1)[:, None]
    mep = np.clip(nan["day"] / 2 + 1.2 - kc, 0, 1)[:, None]
    rgb = loi * mau + (1 - loi) * mep * mau * 0.62
    al = np.maximum(loi, mep)
    return np.hstack([rgb / np.maximum(al, 1e-6), al])


def khung_quay(id_: str, a: np.ndarray, banhs: list, chu_ky: float, nan: dict | None = None) -> list[np.ndarray]:
    """SO_KHUNG khung, khung i quay i * chu_ky / SO_KHUNG độ ngược chiều kim đồng hồ. Bánh mâm: xoay chính ảnh
    mâm; bánh nan (nan khác None): vẽ lại nan bằng code theo màu nan gốc, giữ moay-ơ và vành của ảnh."""
    if not banhs:
        return [a]
    than = mau_than(id_, a)
    chuan_bi = []
    for b in banhs:
        ys, xs, rho, t = toa_do_banh(b, a.shape)
        # thân đè lên bánh: màu thân, hình con nhộng che, cộng nét viền tối dính với thân (tới 6 px), để viền nâu
        # của càng, ống xả đi theo thân, không quay theo bánh; bánh mâm nới thêm 2 px (mép càng crôm)
        loi = than | che_con_nhong(a.shape, b["che"])
        f = a.astype(float)
        toi = (a[..., 3] > 128) & (0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2] < 85)
        khong_banh = ndimage.binary_dilation(loi, iterations=1 if nan else 2) | \
            (toi & ndimage.binary_dilation(loi, iterations=4 if nan else 6))
        la_banh = np.zeros(a.shape[:2], bool)
        la_banh[ys, xs] = True
        la_banh &= ~khong_banh
        # lấy mẫu song tuyến chỉ trên pixel bánh (trọng số 0 ở thân) để màu thân không loang vào nan
        w = la_banh.astype(float)
        pm = a.astype(float) / 255
        pm[..., :3] *= pm[..., 3:]
        pm *= w[..., None]
        quay = ~khong_banh[ys, xs]
        mau_nan = None
        if nan is not None:
            # vùng nan: từ vòng moay-ơ ra tới mép trong vòng lốp kem đo theo từng góc (lùi 2.5 px để giữ nét viền
            # trong của vòng); trong vùng này thay mọi pixel không phải thân bằng nan vẽ lại
            cx, cy, u, v, R = b["vong"]
            hx, hy = b["truc"]
            px = a[..., :3].astype(float) / 255
            mx, mn = px.max(-1), px.min(-1)
            hue = np.degrees(np.arctan2(np.sqrt(3) * (px[..., 1] - px[..., 2]), 2 * px[..., 0] - px[..., 1] - px[..., 2])) % 360
            kem = (a[..., 3] > 200) & (hue > 20) & (hue < 60) & ((mx - mn) / np.maximum(mx, 1e-6) > 0.06) & (mx > 0.7)
            TT = np.linspace(0, 2 * np.pi, 720, endpoint=False)
            RR = np.linspace(0.55, 1.0, 120)
            ex, ey = cx + u * np.cos(TT) - hx, cy + v * np.cos(TT) + R * np.sin(TT) - hy
            qx = np.clip(np.round(hx + RR[:, None] * ex), 0, a.shape[1] - 1).astype(int)
            qy = np.clip(np.round(hy + RR[:, None] * ey), 0, a.shape[0] - 1).astype(int)
            k_ = kem[qy, qx]
            dau = np.argmax(k_ | khong_banh[qy, qx], 0)  # gặp thân trước vòng kem: góc bị che, bỏ
            r_in = np.where(k_[dau, np.arange(len(TT))], RR[dau], np.nan)
            ok = ~np.isnan(r_in)  # góc bị thân che: nội suy vòng tròn từ hai bên
            r_in = np.interp(TT, np.concatenate([TT[ok] - 2 * np.pi, TT[ok], TT[ok] + 2 * np.pi]), np.tile(r_in[ok], 3))
            r_in = ndimage.minimum_filter1d(ndimage.median_filter(r_in, 15, mode="wrap"), 7, mode="wrap")  # mép mượt
            r_lim = np.interp(t, TT, r_in, period=2 * np.pi) - 3.5 / np.interp(t, TT, np.hypot(ex, ey), period=2 * np.pi)
            quay = quay & (rho >= nan["rTruc"]) & (rho < r_lim)
            p = a[ys, xs].astype(float) / 255
            lum = p[:, :3] @ [0.299, 0.587, 0.114]
            chon = quay & (p[:, 3] > 0.8) & (p[:, :3].max(1) - p[:, :3].min(1) < 0.08) & (lum > 0.45) & (lum < 0.8)
            mau_nan = np.median(p[chon, :3], 0)  # màu nan: trung vị pixel xám đục của nan gốc
        chuan_bi.append((b, ys, xs, rho, t, la_banh, quay, np.dstack([pm, w]), mau_nan))
    ra = []
    for i in range(SO_KHUNG):
        out = a.copy()
        phi = np.radians(chu_ky * i / SO_KHUNG)
        for b, ys, xs, rho, t, la_banh, quay, pmw, mau_nan in chuan_bi:
            cx, cy, u, v, R = b["vong"]
            hx, hy = b["truc"]
            if mau_nan is not None:
                out[ys[quay], xs[quay]] = np.round(ve_nan(b, ys[quay], xs[quay], phi, nan, mau_nan) * 255).astype(np.uint8)
                continue

            def diem(ts, rr):
                return hx + rr * (cx + u * np.cos(ts) - hx), hy + rr * (cy + v * np.cos(ts) + R * np.sin(ts) - hy)

            nguon = np.full(len(ys), np.nan)
            for kk in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6):  # chỗ khuất: lấy ở góc lệch bội số chu kỳ
                ts = t + phi + kk * np.radians(chu_ky)
                qx, qy = diem(ts, rho)
                xi = np.clip(np.round(qx).astype(int), 0, a.shape[1] - 1)
                yi = np.clip(np.round(qy).astype(int), 0, a.shape[0] - 1)
                ok = np.isnan(nguon) & la_banh[yi, xi]
                nguon[ok] = ts[ok]
            co = ~np.isnan(nguon) & quay
            qx, qy = diem(nguon[co], rho[co])
            mau = np.stack([map_coordinates(pmw[..., c], [qy, qx], order=1, mode="nearest") for c in range(5)], -1)
            mau = mau[:, :4] / np.maximum(mau[:, 4:], 1e-6)
            al = np.clip(mau[:, 3:], 0, 1)
            rgb = np.clip(mau[:, :3] / np.maximum(al, 1e-6), 0, 1)
            out[ys[co], xs[co]] = np.round(np.hstack([rgb, al]) * 255).astype(np.uint8)
        out[out[..., 3] == 0, :3] = 0
        ra.append(out)
    return ra


# ---------- xe ----------

def doc_hinh(x: dict) -> dict:
    cache, hinh = {}, {}
    for h, (ten, i, f) in x["nguon"].items():
        if ten not in cache:
            cache[ten] = tach_cot(sach_alpha(np.array(Image.open(NGUON / ten).convert("RGBA"))), SO_VAT[ten])
        hinh[h] = cat_sat(doi_co(cache[ten][i], f))
    return hinh


def nhan(p, f: float) -> list[float]:
    return [round(float(p[0]) * f, 1), round(float(p[1]) * f, 1)]


def dung_xe() -> tuple[dict, dict, dict]:
    for p in ANH_XE.glob("*/*.png"):
        p.unlink()
    du, anh, do_dac = {}, {}, {}
    for id_, x in XE.items():
        hinh = doc_hinh(x)
        d = do_xe(id_, x, hinh)
        kieu, so_o = x["co"]
        trai = hinh["trai"]
        ti_le = so_o * O_THE / (trai.shape[1] if kieu == "dai" else trai.shape[0])
        nhun = round(O_THE / ti_le)  # 1 ô
        huong = {}
        for h in HUONG_AI:
            f = 1.0 if h == "trai" else d["heSo"][h]
            a = doi_co(hinh[h], f)
            banhs = [{"vong": tuple(np.array(b["vong"]) * f), "truc": tuple(np.array(b["truc"]) * f),
                      "che": [((p1[0] * f, p1[1] * f), (p2[0] * f, p2[1] * f), r * f) for p1, p2, r in b["che"]]}
                     for b in x["banh"].get(h, [])]
            vung_banh = np.zeros(a.shape[:2], bool)
            for b in banhs:
                ys, xs, _, _ = toa_do_banh(b, a.shape)
                vung_banh[ys, xs] = True
            khung = [mep_toi(k, vung_banh) for k in khung_quay(id_, a, banhs, x["chuKy"], x.get("nan"))]
            luu(khung[0], ANH_XE / id_ / f"{h}.png")
            neo, ngoi = nhan(d["neo"][h], f), nhan(d["ngoi"][h], f)
            goi = round(min(b["truc"][1] for b in banhs)) if banhs else round(neo[1] - 0.35 * a.shape[0])
            v = {"file": f"vat-pham/anh/xe/{id_}/{h}.png", "anh": [a.shape[1], a.shape[0]],
                 "o": [round(a.shape[1] * ti_le / O_THE), round(a.shape[0] * ti_le / O_THE)],
                 "neo": neo, "ngoi": ngoi, "goi": goi}
            if len(khung) > 1:
                sheet = np.concatenate(khung, axis=1)
                luu(sheet, ANH_XE / id_ / f"{h}-khung.png")
                v["khung"] = f"vat-pham/anh/xe/{id_}/{h}-khung.png"
            huong[h] = v
            anh[(id_, h)] = (khung, ti_le, neo, ngoi)
        # bánh lăn theo bán kính lốp: từ moay-ơ tới điểm chạm đất ở hướng trái (px ảnh)
        r_lop = np.mean([d["cham"]["trai"][0][1] - b["truc"][1] for b in x["banh"]["trai"]])
        buoc = r_lop * ti_le * np.radians(x["chuKy"] / SO_KHUNG)
        du[id_] = {"id": id_, "ten": x["ten"], "mem": True, "tiLeAnh": round(ti_le, 5), "nhun": nhun,
                   "soKhung": SO_KHUNG, "buocKhung": round(float(buoc), 2),
                   "lat": dict(LAT), "huong": huong}
        do_dac[id_] = d
    return du, anh, do_dac


def ghi_du_lieu(du: dict) -> None:
    """Thêm hoặc thay khoá "xe" ở cuối vat-pham/du-lieu.json (mỗi hướng một dòng), giữ nguyên chữ của các khoá khác."""
    p = VAT_PHAM / "du-lieu.json"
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

NGUOI = {"xuong": "nam-xuong", "trai": "nam-trai", "len": "nam-len"}


def nguoi(h: str, s: int) -> Image.Image:
    goc = "xuong" if h.startswith("xuong") else ("len" if h.startswith("len") else "trai")
    im = Image.open(NHAN_VAT / "nguon" / "goc" / f"{NGUOI[goc]}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    im = thu(im, 57 * s / im.height)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if h.endswith("phai") else im


def anh_huong(anh: dict, id_: str, h: str, s: int, khung: int = 0) -> tuple[Image.Image, tuple, tuple]:
    """Ảnh xe ở cỡ trong game (1 ô = s px) và neo, ngồi theo px của ảnh đó."""
    goc = LAT.get(h, h)
    k, tl, neo, ngoi = anh[(id_, goc)]
    f = tl * s / O_THE
    im = thu(Image.fromarray(k[khung]), f)
    neo, ngoi = (neo[0] * f, neo[1] * f), (ngoi[0] * f, ngoi[1] * f)
    if h in LAT:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
        neo, ngoi = (im.width - neo[0], neo[1]), (im.width - ngoi[0], ngoi[1])
    return im, neo, ngoi


def khoi(anh: dict, du: dict, s: int, dau: bool, nen: Image.Image, font) -> Image.Image:
    """3 hàng xe x 8 cột hướng, mỗi ô: người mềm đứng cạnh xe, chân người và neo xe cùng một hàng."""
    PAD = 6 * s
    luoi = {id_: [(h, *anh_huong(anh, id_, h, s), nguoi(h, s)) for h in HUONG_8] for id_ in XE}
    rong = [max(o[c][4].width + o[c][1].width + 3 * PAD for o in luoi.values()) for c in range(len(HUONG_8))]
    W = sum(rong) + PAD
    hang = []
    for id_, o in luoi.items():
        cao = max(max(neo[1] for _, _, neo, _, _ in o), max(n.height for *_, n in o)) + PAD
        duoi = max(im.height - neo[1] for _, im, neo, _, _ in o)
        Hh = round(cao + duoi) + PAD + 10 * s
        c = Image.new("RGBA", (W, Hh))
        for x in range(0, W, nen.width):
            for y in range(0, Hh, nen.height):
                c.alpha_composite(nen, (x, y))
        d = ImageDraw.Draw(c)
        nen_y = 10 * s + cao
        x0 = PAD
        for (h, im, neo, ngoi, n), rc in zip(o, rong):
            c.alpha_composite(n, (x0, round(nen_y - n.height)))
            x = x0 + n.width + PAD
            c.alpha_composite(im, (x, round(nen_y - neo[1])))
            v = du[id_]["huong"][LAT.get(h, h)]
            d.text((x0, 2 * s), f"{id_} {h} {v['o'][0]}x{v['o'][1]} ô", font=font, fill=(42, 26, 20))
            if dau:  # neo xanh, điểm ngồi đỏ
                for (px, py), mau in ((neo, (30, 90, 230)), (ngoi, (230, 40, 40))):
                    X, Y = x + px, nen_y - neo[1] + py
                    for mau_ve, day in (((255, 255, 255), s + 2), (mau, s)):
                        d.ellipse([(X - 3 * s, Y - 3 * s), (X + 3 * s, Y + 3 * s)], outline=mau_ve, width=day)
                        d.line([(X - 6 * s, Y), (X + 6 * s, Y)], fill=mau_ve, width=day)
                        d.line([(X, Y - 6 * s), (X, Y + 6 * s)], fill=mau_ve, width=day)
            x0 += rc
        hang.append(c)
    out = Image.new("RGBA", (W, sum(c.height for c in hang)), (246, 231, 200, 255))
    y = 0
    for c in hang:
        out.alpha_composite(c, (0, y))
        y += c.height
    return out


def xem(anh: dict, du: dict) -> Path:
    """Trên: bảng s = 2 (cỡ thật trong game) và 4 khung bánh quay (nửa dưới xe, s = 4); dưới: bảng s = 4 có dấu."""
    map_anh = Image.open(MAP / "ben-ong-ba" / "xem" / "map-toan-canh.png").convert("RGBA")
    o = map_anh.crop((880, 440, 1000, 470))
    bang = {}
    for s in (2, 4):
        nen = o.resize((o.width * s, o.height * s), Image.NEAREST)
        bang[s] = khoi(anh, du, s, s == 4, nen, ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 6 * s))
    s = 4
    font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 6 * s)
    dong = []
    for id_ in XE:
        for h in ("trai", "xuong-trai", "len-trai"):
            if "khung" not in du[id_]["huong"][h]:
                continue
            ims = [anh_huong(anh, id_, h, s, i)[0] for i in range(SO_KHUNG)]
            ims = [i.crop((0, round(i.height * 0.45), i.width, i.height)) for i in ims]
            c = Image.new("RGBA", (sum(i.width for i in ims) + 4 * s * (len(ims) + 1), ims[0].height + 14 * s),
                          (238, 238, 238, 255))
            ImageDraw.Draw(c).text((4 * s, 2 * s), f"{id_} {h}: khung 0-{SO_KHUNG - 1}, bánh quay", font=font,
                                   fill=(42, 26, 20))
            x = 4 * s
            for i in ims:
                c.alpha_composite(i, (x, 12 * s))
                x += i.width + 4 * s
            dong.append(c)
    khung = Image.new("RGBA", (max(c.width for c in dong), sum(c.height for c in dong) + 4 * len(dong)), (246, 231, 200, 255))
    y = 0
    for c in dong:
        khung.alpha_composite(c, (0, y))
        y += c.height + 4
    GAP = 24
    tren_h = max(bang[2].height, khung.height)
    W = max(bang[2].width + GAP + khung.width, bang[4].width)
    out = Image.new("RGBA", (W, tren_h + GAP + bang[4].height), (246, 231, 200, 255))
    out.alpha_composite(bang[2], (0, 0))
    out.alpha_composite(khung, (bang[2].width + GAP, 0))
    out.alpha_composite(bang[4], (0, tren_h + GAP))
    XEM.mkdir(parents=True, exist_ok=True)
    p = XEM / "xe-8-huong.png"
    out.convert("RGB").save(p, optimize=True)
    return p


def main() -> None:
    du, anh, do_dac = dung_xe()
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
    p = xem(anh, du)
    for id_, x in du.items():
        d = do_dac[id_]
        print(f"{id_}: tiLeAnh {x['tiLeAnh']}, k {d['k']:.3f}, nhun {x['nhun']} px, buocKhung {x['buocKhung']} px thế giới")
        for h, v in x["huong"].items():
            ty = " ".join(f"{t} {r:.3f}" for t, r in d["tiSo"][h].items())
            print(f"  {h:11s} {v['o'][0]:3d}x{v['o'][1]:3d} ô  heSo {d['heSo'][h]:.3f} ({ty})  neo {v['neo']}  ngoi {v['ngoi']}"
                  f"  khung {'co' if 'khung' in v else 'khong'}")
    print("xe buýt", bus["o"], "ô; ảnh duyệt", p.relative_to(GOC))


if __name__ == "__main__":
    main()
