"""Dựng thư viện vật của map Bến Ông Ba ở lưới 960x540 (người cao khoảng 57 ô): map/ben-ong-ba/vat.png + vat.json.

Nguồn: ảnh AI pixel art (GPT Image 2) trong nguon/, bắt lưới riêng từng vật ở đúng ô gốc của AI bằng perfect_pixel, xoá nền,
alpha cứng, ánh xạ bảng màu chung, viền ngoài 1 ô #3F2E2B; không phóng to, không co giãn hình đã bắt lưới.
Hình nhỏ cần đúng cỡ (gà 18 ô, gà con 9 ô, vịt cùng dáng mọi khung) và hoạt ảnh nền (gợn nước, khói, hoa gạo rơi, cờ,
chuồn chuồn, chiếu cờ) vẽ thẳng trên lưới bằng code.
Chạy: python dung_vat.py
"""
import json

import numpy as np
from PIL import Image

from chung import BEN_ONG_BA, M
from tach_vat import cac_vat, co_nen_trang, mot_vat, tai

# (id, ảnh nguồn, chỉ số vật trong ảnh, fps, neo, chan, mo, canh)
# neo: "day" là giữa đáy; số nguyên là giữa, cách đỉnh khung chừng ấy ô (vật đi lên được như xuồng)
# canh: căn các khung hoạt ảnh theo đáy giữa ("giua") hoặc đáy phải ("phai": con vật quay trái giữ đuôi đứng yên)
VAT_AI = [
    ("cay-gao", "gao-lon", [0], 0, "day", [-22, -12, 22, 0], True, "giua"),
    ("quan-nuoc", "quan-lon", [0], 0, "day", [-150, -44, 150, 0], True, "giua"),
    ("nha-la", "nha-la", [0], 0, "day", [-140, -50, 140, 0], True, "giua"),
    ("cay-mit", "vuon", [0], 0, "day", [-12, -9, 12, 0], True, "giua"),
    ("chuoi", "vuon", [1], 0, "day", [-12, -8, 12, 0], True, "giua"),
    ("dong-rom", "vuon", [2], 0, "day", [-27, -15, 27, 0], True, "giua"),
    ("chuong-ga", "vuon", [3], 0, "day", [-40, -20, 40, 0], True, "giua"),
    ("bui-tre-1", "tre", [0], 0, "day", [-40, -14, 40, 0], True, "giua"),
    ("bui-tre-2", "tre", [1], 0, "day", [-42, -14, 42, 0], True, "giua"),
    ("bui-tre-3", "tre", [2], 0, "day", [-34, -12, 34, 0], True, "giua"),
    ("bui-tre-4", "tre", [3], 0, "day", [-70, -14, 70, 0], True, "giua"),
    ("bui-tre-5", "tre", [4], 0, "day", [-30, -12, 30, 0], True, "giua"),
    ("cay-dua", "choi-dua", [0], 0, "day", [-9, -7, 9, 0], True, "giua"),
    ("choi-luoi", "choi-dua", [1], 0, "day", [-46, -22, 46, 0], True, "giua"),
    ("gian-luoi", "choi-dua", [2], 0, "day", [-30, -7, 30, 0], False, "giua"),
    ("tru-cong-tre", "choi-dua", [3], 0, "day", [-8, -6, 8, 0], True, "giua"),
    ("tru-cong-tre-2", "choi-dua", [4], 0, "day", [-8, -6, 8, 0], True, "giua"),
    ("gieng", "choi-dua", [5], 0, "day", [-24, -16, 24, 0], True, "giua"),
    ("rao-tre", "rao-sen", [0], 0, "day", [-98, -6, 98, 0], False, "giua"),
    ("rao-tre-ngan", "rao-sen", [1], 0, "day", [-46, -6, 46, 0], False, "giua"),
    ("sen", "rao-sen", [3], 0, "day", None, False, "giua"),
    ("luc-binh", "rao-sen", [4], 0, "day", None, False, "giua"),
    ("beo", "rao-sen", [5], 0, "day", None, False, "giua"),
    ("bui-dam-but", "trang-tri-2", [0], 0, "day", [-40, -9, 40, 0], False, "giua"),
    ("bui-hoa-giay", "trang-tri-2", [1], 0, "day", [-32, -8, 32, 0], False, "giua"),
    ("bui-xanh", "trang-tri-2", [2], 0, "day", [-36, -8, 36, 0], False, "giua"),
    ("bui-hoa-trang", "trang-tri-2", [3], 0, "day", [-26, -7, 26, 0], False, "giua"),
    ("co-lau", "trang-tri-2", [4], 0, "day", None, False, "giua"),
    ("da-tang", "trang-tri-2", [5], 0, "day", [-36, -9, 36, 0], False, "giua"),
    ("gio-lo", "trang-tri-2", [6], 0, "day", [-32, -7, 32, 0], False, "giua"),
    ("sen-nho", "trang-tri-2", [7], 0, "day", None, False, "giua"),
    ("da-cum", "trang-tri-2", [8], 0, "day", None, False, "giua"),
    ("xuong", "thuyen-3", [1], 0, 14, None, False, "giua"),
    ("do-ngang", "do-trong", [0], 0, "day", None, False, "giua"),  # đò trống, không người (map không vẽ người)
    ("trau", "trau", [0, 1], 1, "day", None, False, "phai"),
    # đồ nhỏ: ảnh AI cũ ở ô gốc của AI (đúng cỡ lưới mới)
    ("lu-nuoc", "do-vat-2", [0], 0, "day", [-14, -8, 14, 0], False, "giua"),
    ("ghe-dau", "do-vat-2", [2], 0, "day", [-12, -6, 12, 0], False, "giua"),
    ("ghe-dau-2", "do-vat-2", [3], 0, "day", [-12, -6, 12, 0], False, "giua"),
    ("chong-tre", "do-vat-2", [4], 0, "day", [-60, -12, 60, 0], False, "giua"),
    ("bang-go", "do-vat-2", [6], 0, "day", [-6, -4, 6, 0], False, "giua"),
    ("bang-go-doi", "do-vat-2", [7], 0, "day", [-16, -4, 16, 0], False, "giua"),
    ("keng", "do-vat-2", [10], 0, "day", [-18, -4, 18, 0], False, "giua"),
    ("coc-go", "do-vat-2", [11], 0, "day", [-5, -3, 5, 0], False, "giua"),
]
# vật AI một khung, thêm khung "thở" bằng code (nâng nửa trên 1 ô)
VAT_THO = [
    ("cho-vang", "trang-tri-2", 9, 1, [-26, -7, 26, 0]),
    ("co", "trang-tri-2", 10, 1, None),
]


# ---------------------------------------------------------------- vẽ trên lưới
def anh(w, h):
    return np.zeros((h, w, 4), np.uint8)


def ve(a, x, y, mau):
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x, :3] = M(mau)
        a[y, x, 3] = 255


def hcn(a, x0, y0, x1, y1, mau):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            ve(a, x, y, mau)


def vien(a, mau="#3F2E2B"):
    """Thêm viền ngoài kín 1 ô (4 hướng), ảnh nở thêm 1 ô mỗi bên."""
    m = a[..., 3] > 0
    b = np.zeros((a.shape[0] + 2, a.shape[1] + 2, 4), np.uint8)
    b[1:-1, 1:-1] = a
    p = np.pad(m, 1)
    q = np.pad(p, 1)
    ngoai = ~p & (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:])
    b[ngoai, :3] = M(mau)
    b[ngoai, 3] = 255
    return b


def tu_chu(hang, bang):
    """Ảnh từ lưới chữ: mỗi ký tự một ô, '.' là trong suốt."""
    a = anh(max(len(r) for r in hang), len(hang))
    for y, r in enumerate(hang):
        for x, c in enumerate(r):
            if c != ".":
                ve(a, x, y, bang[c])
    return a


BANG_GA = {"R": "#E63A22", "H": "#C68236", "E": "#3F2E2B", "Y": "#F0C254", "D": "#804F2B", "B": "#C68236",
           "L": "#E5A14D", "W": "#A66E3C", "K": "#E7AC1F", "S": "#F1B274"}
GA = [
    ["...RR...........",
     "..RRRR......DD..",
     "..HHHHH....DDDD.",
     ".HEHHHH...DDBBD.",
     "YHHSHHHBBBBBBBD.",
     "YYRHHHBBBBBBBBD.",
     "..RHLLLBBBBBBBD.",
     "...LLLLLLBBBBB..",
     "...LLLLWWWWBBB..",
     "....LLWWWWWBB...",
     ".....BBBBBBB....",
     "......K...K.....",
     ".....KK..KK....."],
    ["............DD..",
     "...........DDDD.",
     "..........DDBBD.",
     "......BBBBBBBBD.",
     ".....BBBBBBBBBD.",
     "..RR.LLLBBBBBBD.",
     ".RRRRLLLLBBBBB..",
     ".HHHHLLLWWWWBB..",
     "HEHHHLLWWWWWB...",
     "YHHSHBBBBBBB....",
     "YYRHH.BBBB......",
     "......K...K.....",
     ".....KK..KK....."],
]
BANG_GA_CON = {"Y": "#F7E82A", "S": "#F0C254", "A": "#F66335", "E": "#3F2E2B", "K": "#E7AC1F"}
GA_CON = [
    [".YY....",
     "YEY....",
     "AYYYYY.",
     ".YYYYSY",
     ".SYYSS.",
     "..K.K.."],
    [".YY....",
     "YEY....",
     "AYYYYY.",
     ".YYYYSY",
     ".SYYSS.",
     "...KK.."],
]
BANG_VIT = {"W": "#F6F2E8", "G": "#D7D5D4", "A": "#F66335", "E": "#3F2E2B", "Y": "#F0C254"}
VIT_1 = ["..WWW...............",
         ".WWEWW..............",
         "AAWWWW..............",
         "..WWWW..........WW..",
         "...WWWW........WWW..",
         "...WWWWWWWWWWWWWWW..",
         "..WWWWWWWWWWGGWWWW..",
         "..WWWWWWWWGGGGWWWW..",
         "...WWWWWWWWWWWWWW...",
         "....GGGGGGGGGGGG...."]


def vit():
    """Hai khung vịt cùng dáng: khung 2 cúi đầu xuống 1 ô, thân giữ nguyên."""
    k1 = VIT_1
    k2 = ["......" + r[6:] if i == 0 else r for i, r in enumerate(k1)]
    k2 = [k2[0]] + [k1[i - 1][:6] + k1[i][6:] for i in range(1, len(k1))]
    return [vien(tu_chu(k1, BANG_VIT)), vien(tu_chu(k2, BANG_VIT))]


def chieu_co():
    a = anh(51, 33)
    for y in range(33):
        for x in range(51):
            h = "#E7AC1F" if y % 3 == 0 else "#F0BE59"
            if x % 9 == 4:
                h = "#E5A14D"
            if y in (0, 32) or x in (0, 50):
                h = "#C68236"
            if y in (1, 31) and 0 < x < 50:
                h = "#AD2E21"
            ve(a, x, y, h)
    hcn(a, 12, 5, 38, 27, "#F9D78A")
    for x in range(12, 39, 3):
        hcn(a, x, 5, x, 27, "#A66E3C")
    for y in range(5, 28, 3):
        hcn(a, 12, y, 38, y, "#A66E3C")
    hcn(a, 13, 15, 38, 16, "#B2E7F7")
    for x, y, m in [(14, 6, "#E63A22"), (23, 6, "#E63A22"), (32, 9, "#E63A22"), (20, 12, "#E63A22"),
                    (17, 21, "#44473A"), (29, 24, "#44473A"), (35, 18, "#44473A"), (14, 24, "#44473A")]:
        hcn(a, x, y, x + 2, y + 2, m)
        ve(a, x, y, "#F66335" if m == "#E63A22" else "#69675D")
        ve(a, x + 1, y + 1, "#F9D78A")
    return [vien(a)]


def gon_nuoc(lech):
    ds = []
    dai = [5, 8, 8, 5]
    for i in range(4):
        j = (i + lech) % 4
        a = anh(12, 3)
        n = dai[j]
        x0 = 6 - n // 2
        if j in (1, 2):
            hcn(a, x0, 1, x0 + n - 1, 1, "#F6F2E8")
            ve(a, x0, 1, "#B2E7F7")
            ve(a, x0 + n - 1, 1, "#B2E7F7")
            if j == 2:
                hcn(a, x0 + 1, 2, x0 + n - 2, 2, "#B2E7F7")
        else:
            hcn(a, x0, 1, x0 + n - 1, 1, "#B2E7F7")
        ds.append(a)
    return ds


def khoi_bep():
    ds = []
    for i in range(4):
        a = anh(24, 52)
        for k in range(4):
            y = int(46 - (k + i / 4) * 12)
            x = int(10 + 4 * np.sin((k + i / 4) * 1.6))
            r = 3 + k
            for yy in range(-r, r + 1):
                for xx in range(-r, r + 1):
                    if xx * xx + yy * yy <= r * r + 1:
                        ve(a, x + xx, y + yy, "#D7D5D4" if yy > r // 3 else "#F6F2E8")
        ds.append(vien(a, "#A1A09B"))
    return ds


def hoa_gao_roi():
    ds = []
    lo = [(14, 2), (11, 9), (15, 17), (11, 25), (14, 33), (12, 40), (13, 47), (13, 47)]
    for x, y in lo:
        a = anh(30, 54)
        hcn(a, x, y, x + 2, y + 2, "#E63A22")
        ve(a, x, y, "#F66335")
        ve(a, x + 2, y + 2, "#AD2E21")
        ve(a, x + 1, y + 1, "#F7E82A")
        ds.append(vien(a))
    return ds


def co_phuon():
    ds = []
    song = [[0, 0, 0, 0, 0, 0], [0, 1, 1, 0, -1, -1], [0, -1, -1, 0, 1, 1]]
    for sg in song:
        a = anh(30, 60)
        hcn(a, 3, 3, 3, 59, "#C68236")
        hcn(a, 4, 3, 4, 59, "#E5A14D")
        ve(a, 3, 3, "#F9D78A")
        for c in range(6):
            dai = 21 - c * 3
            for x in range(5, 5 + dai):
                dy = sg[c] if x > 5 + dai // 2 else 0
                for yy in range(3):
                    ve(a, x, 4 + c * 3 + yy + dy, "#E63A22" if yy < 2 else "#AD2E21")
            ve(a, 5 + dai - 1, 4 + c * 3 + sg[c], "#F0C254")
        ds.append(vien(a))
    return ds


def chuon_chuon():
    ds = []
    for i in range(2):
        a = anh(13, 7)
        hcn(a, 1, 3, 11, 3, "#0770B1")
        ve(a, 1, 3, "#098CD1")
        ve(a, 2, 3, "#3299C7")
        if i == 0:
            hcn(a, 4, 0, 5, 2, "#B2E7F7")
            hcn(a, 7, 0, 8, 2, "#B2E7F7")
        else:
            hcn(a, 4, 4, 5, 6, "#B2E7F7")
            hcn(a, 7, 4, 8, 6, "#B2E7F7")
        ds.append(vien(a))
    return ds


def tho(a):
    """Khung thở: nửa trên của hình nâng lên 1 ô."""
    h = a.shape[0]
    b = np.zeros((h + 1, a.shape[1], 4), np.uint8)
    cat = int(h * 0.55)
    b[0:cat] = a[0:cat]
    b[cat:] = a[cat - 1:]
    c = np.zeros_like(b)
    c[1:] = a
    return [c, b]


# id: (các khung, fps, neo, chan, mo)
VAT_CODE = {
    "chieu-co": (chieu_co(), 0, "day", None, False),
    "gon-nuoc-a": (gon_nuoc(0), 3, "day", None, False),
    "gon-nuoc-b": (gon_nuoc(1), 3, "day", None, False),
    "gon-nuoc-c": (gon_nuoc(2), 2, "day", None, False),
    "khoi-bep": (khoi_bep(), 3, "day", None, False),
    "hoa-gao-roi": (hoa_gao_roi(), 4, "day", None, False),
    "co-phuon": (co_phuon(), 3, "day", [-3, -3, 4, 0], False),
    "chuon-chuon": (chuon_chuon(), 8, "day", None, False),
    "ga": ([vien(tu_chu(k, BANG_GA)) for k in GA], 2, "day", None, False),
    "ga-con": ([vien(tu_chu(k, BANG_GA_CON)) for k in GA_CON], 4, "day", None, False),
    "vit": (vit(), 2, "day", None, False),
}


def dong_khung(ds, canh):
    """Đặt các khung hoạt ảnh vào cùng một cỡ, căn theo đáy giữa hoặc đáy phải."""
    W = max(a.shape[1] for a in ds)
    H = max(a.shape[0] for a in ds)
    out = []
    for a in ds:
        b = np.zeros((H, W, 4), np.uint8)
        h, w = a.shape[:2]
        x = (W - w) // 2 if canh == "giua" else W - w
        b[H - h:, x:x + w] = a
        out.append(b)
    return out


def xep_atlas(muc, rong=2048):
    """Xếp kệ theo chiều cao; trang tối đa 2048 ô."""
    o = sorted(muc, key=lambda m: -m[1][0].shape[0])
    x = y = cao_ke = 0
    vi_tri = {}
    for id_, ds in o:
        h, w = ds[0].shape[:2]
        tong = len(ds) * (w + 1)
        if x + tong > rong:
            x, y, cao_ke = 0, y + cao_ke + 1, 0
        vi_tri[id_] = [[x + i * (w + 1), y, w, h] for i in range(len(ds))]
        x += tong
        cao_ke = max(cao_ke, h)
    H = y + cao_ke
    assert H <= 2048, H
    at = np.zeros((H, rong, 4), np.uint8)
    for id_, ds in o:
        for (fx, fy, w, h), a in zip(vi_tri[id_], ds):
            at[fy:fy + h, fx:fx + w] = a
    return at, vi_tri


def ong_khoi(a):
    """Đỉnh ống khói (gạch đỏ hoặc đá xám ở 35% trên của hình nhà): (x, y) trong hình."""
    do = [tuple(M(h)) for h in ("#AD2E21", "#E63A22", "#D94935", "#878378", "#69675D", "#A1A09B")]
    h = a.shape[0]
    tren = a[: int(h * 0.35)]
    m = np.zeros(tren.shape[:2], bool)
    for c in do:
        m |= (tren[..., :3] == c).all(-1) & (tren[..., 3] > 0)
    ys, xs = np.where(m)
    if len(ys) == 0:
        return None
    return int(np.median(xs)), int(ys.min())


def main():
    cache = {}
    muc, meta = [], {}

    def nguon(ten):
        if ten not in cache:
            im = tai(ten)
            cache[ten] = (im,) + cac_vat(im, nen_trang=co_nen_trang(im))
        return cache[ten]

    for id_, ten, chi_so, fps, neo, chan, mo, canh in VAT_AI:
        im, hop, dac = nguon(ten)
        ds = dong_khung([mot_vat(im, dac, hop[i]) for i in chi_so], canh)
        muc.append((id_, ds))
        meta[id_] = (fps, neo, chan, mo, f"nguon/{ten}.webp vật {chi_so}")
    for id_, ten, i, fps, chan in VAT_THO:
        im, hop, dac = nguon(ten)
        ds = dong_khung(tho(mot_vat(im, dac, hop[i])), "giua")
        muc.append((id_, ds))
        meta[id_] = (fps, "day", chan, False, f"nguon/{ten}.webp vật [{i}], khung thở vẽ code")
    nha = dict(muc)["nha-la"][0]
    ok = ong_khoi(nha)
    for id_, (ds, fps, neo, chan, mo) in VAT_CODE.items():
        ds = dong_khung(ds, "giua")
        if id_ == "khoi-bep" and ok:
            # neo khói đặt dưới hình đúng bằng khoảng từ ống khói tới chân nhà: khói đứng ở chân nhà nên vẽ sau nhà
            neo = ds[0].shape[0] - 1 + (nha.shape[0] - 1 - ok[1])
        muc.append((id_, ds))
        meta[id_] = (fps, neo, chan, mo, "code")
    at, vi_tri = xep_atlas(muc)
    BEN_ONG_BA.mkdir(parents=True, exist_ok=True)
    Image.fromarray(at).save(BEN_ONG_BA / "vat.png", optimize=True)
    out = {}
    for id_, ds in muc:
        fps, neo, chan, mo, nguon_ = meta[id_]
        h, w = ds[0].shape[:2]
        n = [w // 2, h - 1] if neo == "day" else [w // 2, neo]
        out[id_] = {"file": "vat.png", "khung": vi_tri[id_], "fps": fps, "neo": n, "chan": chan, "mo": mo, "nguon": nguon_}
    if ok:
        out["nha-la"]["ongKhoi"] = [ok[0] - out["nha-la"]["neo"][0], ok[1] - out["nha-la"]["neo"][1]]
    (BEN_ONG_BA / "vat.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("vat.png", at.shape[1], "x", at.shape[0], "vật", len(out), "ống khói", ok)
    for id_, v in out.items():
        print(f"  {id_}: {v['khung'][0][2]}x{v['khung'][0][3]} x{len(v['khung'])}")


if __name__ == "__main__":
    main()
