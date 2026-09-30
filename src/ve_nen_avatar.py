"""Vẽ nền phòng câu Ao Làng theo phong cách game Avatar (TeaMobi) bằng code.

Giữ nguyên bố cục của nền đơn giản (ve_nen_don_gian.py) để toạ độ nhân vật trong
10-ao-lang-phong-cau.html vẫn khớp: hồ giữa, lối lát đá bao quanh, 4 ngả đường,
cổng làng phía trên, cây, chòi bán mồi, giếng, hàng bụi phía dưới.

Chất Avatar: màu ban ngày tươi sáng, vật thể có viền tối 1px theo màu chất liệu,
tô 3 tông với nắng chiếu từ góc trên trái, lát đá vuông xám vát cạnh có cỏ mọc kẽ,
cây tán xù nhiều cụm như bông cải, bụi tròn xếp hàng, nước xanh nhạt có vệt sáng ngang.
Vẽ ở 480x270 (1 pixel game = 1 pixel ảnh), phóng to bằng số nguyên khi hiển thị.
"""
from __future__ import annotations

import random

import numpy as np
from PIL import Image

W, H = 480, 270
YY, XX = np.mgrid[0:H, 0:W]

C = {
    # trời, mây
    "troi1": (100, 184, 244), "troi2": (126, 200, 248), "troi3": (154, 214, 251), "troi4": (184, 228, 253),
    "may": (255, 255, 255), "may2": (228, 242, 253), "may3": (196, 224, 247),
    # rừng xa: nhạt và ngả lam cho có chiều sâu
    "xa_vien": (72, 144, 110), "xa_toi": (98, 168, 118), "xa": (122, 190, 128), "xa_sang": (156, 212, 146),
    # cỏ
    "co": (100, 194, 64), "co_sang": (122, 208, 78), "co_dam": (78, 168, 52), "co_toi": (60, 144, 44),
    "co_bong": (76, 160, 52),
    # hoa
    "hoa_trang": (255, 255, 240), "hoa_vang": (255, 220, 64), "hoa_hong": (255, 140, 180), "nhuy": (255, 196, 44),
    # đá lát
    "da": (212, 216, 222), "da2": (202, 207, 214), "da3": (222, 224, 226), "da_sang": (240, 242, 244),
    "da_toi": (182, 188, 198), "ron": (150, 158, 172), "da_vien": (118, 128, 144),
    # bờ hồ
    "bo": (234, 234, 228), "bo_sang": (250, 250, 246), "bo_toi": (200, 202, 198), "bo_ron": (172, 176, 178),
    "bo_vien": (110, 120, 134),
    "vach": (122, 152, 170), "vach_toi": (92, 122, 146),
    # nước
    "nuoc_sau": (72, 160, 220), "nuoc": (102, 190, 238), "nuoc_sang": (140, 212, 247), "nuoc_sang2": (196, 238, 253),
    "nuoc_ven": (164, 226, 250), "ca_bong": (82, 170, 226),
    # lá sen, hoa sen
    "sen_vien": (34, 102, 48), "sen_toi": (60, 146, 56), "sen": (92, 186, 72), "sen_sang": (146, 216, 100),
    "hoa_sen_vien": (176, 52, 104), "hoa_sen2": (238, 104, 158), "hoa_sen": (255, 160, 200), "hoa_sen_sang": (255, 222, 236),
    # tán cây, thân cây
    "tan_vien": (30, 94, 44), "tan_toi": (62, 148, 54), "tan": (92, 180, 62), "tan_sang": (136, 208, 78),
    "tan_sang2": (192, 234, 110),
    "than_vien": (76, 42, 22), "than_toi": (116, 70, 38), "than": (156, 102, 56), "than_sang": (192, 136, 82),
    # gỗ
    "go_vien": (90, 52, 26), "go_toi": (158, 102, 54), "go": (198, 142, 80), "go_sang": (230, 182, 118),
    # rơm
    "rom_vien": (136, 92, 34), "rom_toi": (204, 150, 60), "rom": (234, 188, 92), "rom_sang": (250, 220, 142),
    # ngói đỏ, mái xanh
    "ngoi_vien": (116, 34, 28), "ngoi_toi": (182, 58, 44), "ngoi": (226, 92, 64), "ngoi_sang": (248, 138, 98),
    "xanh_vien": (28, 60, 118), "xanh_toi": (50, 100, 178), "xanh": (76, 140, 222), "xanh_sang": (126, 184, 246),
    # tường, kính
    "tuong": (252, 246, 228), "tuong_toi": (228, 212, 184), "tuong_vien": (146, 114, 84),
    "kinh": (132, 206, 248), "kinh_sang": (222, 246, 255),
    # ghế nhựa đỏ
    "do_vien": (108, 20, 26), "do_toi": (178, 32, 36), "do": (234, 60, 54), "do_sang": (255, 122, 104),
    # biển cổng
    "bien": (178, 44, 38), "bien_sang": (214, 70, 56), "bien_vien": (94, 22, 20), "chu": (255, 220, 88),
    # cá trên biển hiệu
    "ca": (58, 150, 230), "mat_ca": (24, 40, 80),
}

# Màu khi nằm trong bóng râm (giữ được hoa văn cỏ, gạch bên dưới).
BONG = {
    C["co"]: C["co_bong"], C["co_sang"]: C["co"], C["co_dam"]: C["co_toi"], C["co_bong"]: C["co_toi"],
    C["da"]: C["da_toi"], C["da2"]: C["da_toi"], C["da3"]: C["da_toi"], C["da_sang"]: C["da"],
    C["da_toi"]: C["ron"], C["ron"]: C["da_vien"],
}


def bang(*ten):
    return tuple(C[t] if t else None for t in ten)


TAN = bang("tan_vien", "tan_toi", "tan", "tan_sang", "tan_sang2")


# ---------- hình cơ bản: mặt nạ bool cỡ H x W ----------

def cn(x0, y0, x1, y1):
    """Hình chữ nhật, toạ độ tính cả biên."""
    return (XX >= x0) & (XX <= x1) & (YY >= y0) & (YY <= y1)


def cn_bo(x0, y0, x1, y1, r):
    """Hình chữ nhật bo góc bán kính r."""
    dx = np.clip(np.maximum(x0 + r - XX, XX - (x1 - r)), 0, None)
    dy = np.clip(np.maximum(y0 + r - YY, YY - (y1 - r)), 0, None)
    return cn(x0, y0, x1, y1) & (dx * dx + dy * dy <= r * r + r * 0.5)


def tron(cx, cy, r):
    return (XX - cx) ** 2 + (YY - cy) ** 2 <= r * r + r


def elip(cx, cy, rx, ry):
    return ((XX - cx) / (rx + 0.5)) ** 2 + ((YY - cy) / (ry + 0.5)) ** 2 <= 1.0


def theo_hang(y0, y1, bien):
    """Hình dựng theo từng hàng: bien(y) trả về (x trái, x phải)."""
    m = np.zeros((H, W), bool)
    for y in range(max(y0, 0), min(y1, H - 1) + 1):
        a, b = bien(y)
        a, b = max(int(round(a)), 0), min(int(round(b)), W - 1)
        if a <= b:
            m[y, a:b + 1] = True
    return m


def dich(m, dx, dy, nen=False):
    """Dời mặt nạ theo (dx, dy); phần bị hở điền giá trị nen."""
    out = np.full_like(m, nen)
    out[max(dy, 0):H + min(dy, 0), max(dx, 0):W + min(dx, 0)] = \
        m[max(-dy, 0):H + min(-dy, 0), max(-dx, 0):W + min(-dx, 0)]
    return out


def no(m):
    return m | dich(m, 1, 0) | dich(m, -1, 0) | dich(m, 0, 1) | dich(m, 0, -1)


def mon(m):
    return m & dich(m, 1, 0, True) & dich(m, -1, 0, True) & dich(m, 0, 1, True) & dich(m, 0, -1, True)


def vien(m):
    """Viền 1px nằm trong hình (mép khung ảnh không tính là viền)."""
    return m & ~mon(m)


def mep(m, dx, dy):
    """Điểm của hình mà điểm kề theo hướng (dx, dy) nằm ngoài hình."""
    return m & ~dich(m, -dx, -dy, True)


def dong(m, r):
    """Phép đóng bằng đĩa bán kính r: bo tròn các góc lõm, như chỗ ngả đường nối vào lối đi."""
    dia = [(dx, dy) for dy in range(-r, r + 1) for dx in range(-r, r + 1) if dx * dx + dy * dy <= r * r]
    g = np.zeros_like(m)
    for dx, dy in dia:
        g |= dich(m, dx, dy)
    out = np.ones_like(m)
    for dx, dy in dia:
        out &= dich(g, dx, dy, True)
    return out


def nhieu(buoc, seed):
    """Nhiễu mượt 0..1 (value noise nội suy smoothstep) để làm mảng cỏ sáng."""
    g = np.random.default_rng(seed).random((H // buoc + 2, W // buoc + 2))
    fx, fy = XX / buoc, YY / buoc
    x0, y0 = fx.astype(int), fy.astype(int)
    tx, ty = fx - x0, fy - y0
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    tren = g[y0, x0] * (1 - tx) + g[y0, x0 + 1] * tx
    duoi = g[y0 + 1, x0] * (1 - tx) + g[y0 + 1, x0 + 1] * tx
    return tren * (1 - ty) + duoi * ty


# Hình học cố định của cảnh (giữ đúng toạ độ nền đơn giản).
LOI = dong(cn_bo(70, 68, 410, 228, 12) | cn(0, 138, 69, 160) | cn(411, 138, W - 1, 160)
           | cn(222, 229, 258, H - 1) | cn(222, 41, 258, 67), 3)
HO = cn_bo(86, 82, 394, 214, 10)
LONG_HO = cn_bo(92, 88, 388, 208, 6)
NUOC = LONG_HO & (YY >= 93)
DAT_CO = (YY >= 52) & ~LOI & ~HO


class Tranh:
    def __init__(self):
        self.a = np.zeros((H, W, 3), np.uint8)

    def to(self, m, mau):
        self.a[m] = mau

    def cham(self, pts, mau):
        for x, y in pts:
            if 0 <= x < W and 0 <= y < H:
                self.a[y, x] = mau

    def mau_ve(self, x, y, hang, bang_mau):
        """Vẽ sprite nhỏ từ các chuỗi ký tự; '.' là trong suốt. Trả về mặt nạ đã vẽ."""
        m = np.zeros((H, W), bool)
        for j, dong_chu in enumerate(hang):
            for i, ch in enumerate(dong_chu):
                if ch != "." and 0 <= x + i < W and 0 <= y + j < H:
                    self.a[y + j, x + i] = bang_mau[ch]
                    m[y + j, x + i] = True
        return m

    def bong(self, m):
        """Phủ bóng râm lên mặt đất (cỏ, đá) mà vẫn giữ hoa văn."""
        for y, x in zip(*np.nonzero(m)):
            c = tuple(int(v) for v in self.a[y, x])
            self.a[y, x] = BONG.get(c, tuple(int(v * 0.84) for v in c))

    def anh(self) -> Image.Image:
        return Image.fromarray(self.a, "RGB")


def to_cum(T, x, y, r, P, trong=None):
    """Một cụm tròn tô 3 tông kiểu Avatar. P = (viền, tối, nền, sáng, sáng nhất hoặc None)."""
    l = tron(x, y, r)
    if trong is not None:
        l &= trong
    T.to(l, P[2])
    T.to(l & ~tron(x - r * 0.28, y - r * 0.34, r * 0.92), P[1])
    T.to(l & tron(x - r * 0.3, y - r * 0.38, r * 0.5), P[3])
    if P[4] is not None:
        T.to(l & tron(x - r * 0.4, y - r * 0.5, r * 0.2), P[4])
    return l


# ---------- cảnh ----------

def ve_may(T, x, y, w):
    """Mây bông: đáy phẳng, 3 cụm tròn, phần đáy ngả xanh nhạt."""
    m = cn_bo(x, y - 5, x + w, y, 2)
    m |= tron(x + w * 0.24, y - 5, w * 0.15) | tron(x + w * 0.5, y - 7, w * 0.21) | tron(x + w * 0.76, y - 5, w * 0.14)
    m &= YY <= y
    T.to(m, C["may"])
    T.to(m & (YY >= y - 2), C["may2"])
    T.to(mep(m, 0, 1) | (mep(m, 1, 0) & (YY >= y - 4)), C["may3"])


def ve_troi(T):
    dai = [(0, "troi1"), (9, "troi2"), (18, "troi3"), (27, "troi4")]
    for i, (y0, ten) in enumerate(dai):
        y1 = dai[i + 1][0] - 1 if i + 1 < len(dai) else 56
        T.to(cn(0, y0, W - 1, y1), C[ten])
        if i:
            T.to((YY == y0) & (XX % 2 == 0), C[dai[i - 1][1]])
    for x, y, w in ((24, 17, 46), (148, 13, 50), (318, 19, 36), (398, 12, 50)):
        ve_may(T, x, y, w)


def ve_rung_xa(T):
    """Dải cây xa sau làng: một hàng cụm tròn nhạt màu."""
    rng = random.Random(5)
    P = bang("xa_vien", "xa_toi", "xa", "xa_sang", None)
    rung = cn(0, 38, W - 1, 56)
    T.to(rung, C["xa_toi"])
    x = -6
    while x < W + 10:
        rung |= to_cum(T, x, 35 + rng.randint(-3, 2), rng.randint(8, 11), P)
        x += rng.randint(12, 17)
    T.to(vien(rung) & (YY < 44), P[0])


def ve_nha(T, cx, day, mai):
    """Nhà nhỏ phía xa: tường kem, cửa sổ kính, mái ngói đỏ hoặc mái xanh."""
    P = bang(f"{mai}_vien", f"{mai}_toi", mai, f"{mai}_sang")
    x0, x1, yt = cx - 11, cx + 11, day - 11
    if mai == "ngoi":  # ống khói
        ong = cn(x1 - 7, yt - 13, x1 - 4, yt - 4)
        T.to(ong, C["da_toi"])
        T.to(cn(x1 - 7, yt - 13, x1 - 4, yt - 12), C["da_sang"])
        T.to(vien(ong), C["da_vien"])
    tuong = cn(x0, yt, x1, day)
    T.to(tuong, C["tuong"])
    T.to(cn(x1 - 2, yt, x1, day) | cn(x0, yt, x1, yt + 1), C["tuong_toi"])
    T.to(vien(tuong), C["tuong_vien"])
    cua = cn(cx - 2, day - 6, cx + 2, day)
    T.to(cua, C["go_toi"])
    T.to(vien(cua), C["go_vien"])
    for wx in (x0 + 3, x1 - 7):
        cs = cn(wx, yt + 3, wx + 4, yt + 7)
        T.to(cs, C["kinh"])
        T.to(vien(cs), C["tuong_vien"])
        T.cham([(wx + 1, yt + 4), (wx + 2, yt + 4), (wx + 1, yt + 5)], C["kinh_sang"])
    mai_m = theo_hang(yt - 9, yt + 1, lambda y: (x0 - 3 + (yt + 1 - y) * 0.75, x1 + 3 - (yt + 1 - y) * 0.75))
    T.to(mai_m, P[2])
    T.to(mai_m & (YY <= yt - 7), P[3])
    for y in range(yt - 5, yt + 1, 3):
        T.to(mai_m & (YY == y), P[1])
    T.to(mai_m & (YY == yt + 1), P[1])
    T.to(vien(mai_m), P[0])


def ve_co(T):
    """Nền cỏ: mảng sáng mượt, búi cỏ chữ V, hoa nhỏ."""
    co = YY >= 52
    T.to(co, C["co"])
    n = nhieu(18, 11) * 0.7 + nhieu(7, 12) * 0.3
    T.to(co & (n > 0.6), C["co_sang"])
    T.to(co & (n > 0.56) & (n <= 0.6) & ((XX + YY) % 2 == 0), C["co_sang"])
    rng = random.Random(21)
    for ty in range(52, H, 9):
        for tx in range(-4, W, 10):
            x, y = tx + rng.randint(0, 8), ty + rng.randint(0, 6)
            k = rng.random()
            if k < 0.42:
                T.cham([(x, y), (x + 2, y), (x + 1, y + 1)], C["co_dam"])
            elif k < 0.58:
                T.cham([(x, y), (x + 2, y - 1), (x + 4, y), (x + 1, y + 1), (x + 2, y), (x + 2, y + 1), (x + 3, y + 1)],
                       C["co_dam"])
                T.cham([(x + 2, y - 1)], C["co_sang"])
            elif k < 0.61:
                ve_hoa_nho(T, x, y, rng.choice(("hoa_trang", "hoa_vang", "hoa_hong")))


def ve_hoa_nho(T, x, y, mau):
    T.cham([(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], C[mau])
    T.cham([(x, y)], C["nhuy"] if mau != "hoa_vang" else C["hoa_trang"])


def ve_hang_bui_sau(T):
    """Hàng bụi thấp chạy ngang chân làng, chừa chỗ cho cổng."""
    rng = random.Random(9)
    bui = np.zeros((H, W), bool)
    for x0, x1 in ((-4, 206), (274, W + 4)):
        x = x0
        while x <= x1:
            bui |= to_cum(T, x, 51 + rng.randint(-1, 1), rng.choice((4, 5, 5, 6)), TAN)
            x += rng.randint(6, 9)
    T.to(vien(bui) & (YY < 54), TAN[0])
    T.bong(dich(bui, 1, 2) & ~bui & DAT_CO)


def ve_loi_da(T):
    """Lối đi lát đá vuông xám vát cạnh (sáng trên trái, tối dưới phải), cỏ mọc ở kẽ."""
    ox, oy, tw, th = 6, 68, 12, 7
    u, v = (XX - ox) % tw, (YY - oy) % th
    i, j = (XX - ox) // tw, (YY - oy) // th
    h = ((i * 73856093) ^ (j * 19349663)) & 0xFFFF
    tex = np.empty((H, W, 3), np.uint8)
    tex[:] = C["da"]
    tex[h % 7 == 0] = C["da2"]
    tex[h % 11 == 3] = C["da3"]
    tex[v == 1] = C["da_sang"]
    tex[(u == 1) & (v > 0)] = C["da_sang"]
    tex[v == th - 1] = C["da_toi"]
    tex[(u == tw - 1) & (v > 1)] = C["da_toi"]
    tex[(u == 0) | (v == 0)] = C["ron"]
    T.a[LOI] = tex[LOI]
    T.to(vien(LOI), C["da_vien"])
    rng = random.Random(33)
    trong = mon(mon(LOI)) & ~no(no(HO))
    for y in range(oy - 28, H, th):
        for x in range(ox, W, tw):
            if 0 <= x < W and 0 <= y < H and trong[y, x] and rng.random() < 0.1:
                T.cham([(x - 1, y - 1), (x + 1, y - 1), (x, y)], C["co_dam"])
                T.cham([(x, y - 1)], C["co"])
    # cỏ lấn mép lối đi
    ys, xs = np.nonzero(vien(LOI) & (YY > 52))
    for k in rng.sample(range(len(xs)), len(xs) // 14):
        x, y = int(xs[k]), int(ys[k])
        T.cham([(x - 1, y), (x + 1, y), (x, y + 1)], C["co_dam"])
        T.cham([(x, y)], C["co"])


def ve_ho(T):
    """Hồ: thành đá khối vát cạnh, vách trong phía xa, nước có vệt sáng, sen, bóng cá."""
    bo = HO & ~LONG_HO
    T.to(bo, C["bo"])
    tren, duoi = bo & (YY < 88), bo & (YY > 208)
    trai, phai = bo & (XX < 92) & ~tren & ~duoi, bo & (XX > 388) & ~tren & ~duoi
    T.to(tren & (YY == 83), C["bo_sang"])
    T.to(trai & (XX == 87), C["bo_sang"])
    T.to(phai & (XX == 389), C["bo_sang"])
    T.to(duoi & (YY == 209), C["bo_sang"])
    T.to(tren & (YY == 87), C["bo_toi"])
    T.to(trai & (XX == 91), C["bo_toi"])
    T.to(phai & (XX == 393), C["bo_toi"])
    T.to(duoi & (YY >= 212), C["bo_toi"])  # mặt đứng của thành phía gần
    for x in range(97, 385, 11):
        for m in (tren, duoi):
            T.to(m & (XX == x - 1), C["bo_toi"])
            T.to(m & (XX == x), C["bo_ron"])
            T.to(m & (XX == x + 1) & (YY < 212), C["bo_sang"])
    for y in range(92, 206, 10):
        for m in (trai, phai):
            T.to(m & (YY == y - 1), C["bo_toi"])
            T.to(m & (YY == y), C["bo_ron"])
            T.to(m & (YY == y + 1), C["bo_sang"])
    T.to(vien(HO) | (bo & no(LONG_HO)), C["bo_vien"])

    vach = LONG_HO & (YY <= 92)
    T.to(vach, C["vach"])
    T.to(vach & ((YY == 88) | (YY == 92)), C["vach_toi"])
    for x in range(102, 385, 11):
        T.to(vach & (XX == x), C["vach_toi"])

    T.to(NUOC, C["nuoc"])
    T.to(NUOC & ((YY <= 95) | (XX <= 93) | ((YY == 96) & (XX % 2 == 0))), C["nuoc_sau"])
    T.to(mep(NUOC, 0, 1) | mep(NUOC, 1, 0), C["nuoc_ven"])

    la_sen = [(104, 104, 5, 3, 1), (117, 100, 4, 3, -1), (110, 115, 5, 3, 1), (124, 110, 4, 2, 1),
              (372, 190, 5, 3, -1), (360, 198, 5, 3, 1), (377, 201, 4, 3, -1), (349, 203, 4, 2, 1)]
    che = np.zeros((H, W), bool)
    for cx, cy, rx, ry, _ in la_sen:
        che |= elip(cx, cy, rx + 3, ry + 3)

    rng = random.Random(7)
    for y in range(101, 205, 6):
        x = 97 + rng.randint(0, 20)
        while x < 380:
            n = rng.choice((3, 4, 5, 6, 8))
            if all(NUOC[y, x + k] and not che[y, x + k] for k in range(-1, n + 1)):
                T.to(cn(x, y, x + n - 1, y), C["nuoc_sang"])
                if n >= 5:
                    T.cham([(x + n // 2, y)], C["nuoc_sang2"])
            x += n + rng.randint(16, 40)
    for x, y in ((182, 128), (300, 150), (242, 176), (338, 116)):
        T.cham([(x, y - 2), (x, y - 1), (x - 2, y), (x - 1, y), (x + 1, y), (x + 2, y), (x, y + 1), (x, y + 2)],
               C["nuoc_sang2"])
        T.cham([(x, y)], C["may"])

    for x, y, huong in ((166, 142, 1), (290, 111, -1), (262, 190, 1)):
        ca = ("X..XXX...", ".XXXXXXX.", "X..XXX...") if huong > 0 else ("...XXX..X", ".XXXXXXX.", "...XXX..X")
        T.mau_ve(x, y, ca, {"X": C["ca_bong"]})

    for cx, cy, rx, ry, khe in la_sen:
        ve_la_sen(T, cx, cy, rx, ry, khe)
    for x, y in ((114, 93), (362, 182)):
        ve_hoa_sen(T, x, y)


def ve_la_sen(T, cx, cy, rx, ry, khe):
    la = elip(cx, cy, rx, ry)
    la &= ~(((XX - cx) * khe > 0) & (np.abs(YY - cy) <= (XX - cx) * khe * 0.4 - 0.4))
    T.to(elip(cx + 1, cy + 1, rx, ry) & NUOC & ~la, C["nuoc_sau"])
    T.to(la, C["sen"])
    T.to(la & ~elip(cx - 1, cy - 1, rx, ry), C["sen_toi"])
    T.to(la & elip(cx - rx * 0.35, cy - ry * 0.45, rx * 0.45, ry * 0.4), C["sen_sang"])
    T.to(vien(la), C["sen_vien"])


HOA_SEN = (
    "...a...",
    ".b.a.b.",
    ".baaab.",
    "cbayabc",
    ".cbbbc.",
)


def ve_hoa_sen(T, x, y):
    m = T.mau_ve(x, y, HOA_SEN, {"a": C["hoa_sen_sang"], "b": C["hoa_sen"], "c": C["hoa_sen2"], "y": C["nhuy"]})
    T.to(no(m) & ~m, C["hoa_sen_vien"])
    T.mau_ve(x, y, HOA_SEN, {"a": C["hoa_sen_sang"], "b": C["hoa_sen"], "c": C["hoa_sen2"], "y": C["nhuy"]})


def ve_cay(T, cx, day, r, seed):
    """Cây tán xù kiểu Avatar: nhiều cụm tròn chồng từ sau ra trước, viền xanh đậm."""
    rng = random.Random(seed)
    T.bong(elip(cx + 3, day + 1, r + 3, max(3, r // 5)) & ~HO)
    y_tan = day - 12
    than = cn(cx - 2, y_tan - 6, cx + 2, day) | cn(cx - 3, day - 1, cx + 3, day)
    T.to(than, C["than"])
    T.to(than & (XX == cx - 1), C["than_sang"])
    T.to(than & (XX >= cx + 1), C["than_toi"])
    T.to(than & (YY <= y_tan + 2), C["than_toi"])
    T.to(vien(than), C["than_vien"])
    cy = y_tan - r
    cum = ((-0.55, -0.4, 0.55), (0.5, -0.42, 0.55), (0.0, -0.62, 0.58),
           (-0.78, 0.1, 0.48), (0.8, 0.08, 0.48), (0.02, -0.05, 0.66),
           (-0.45, 0.48, 0.52), (0.46, 0.46, 0.52), (0.0, 0.6, 0.46))
    tan = np.zeros((H, W), bool)
    for dx, dy, rr in cum:
        tan |= to_cum(T, cx + dx * r + rng.uniform(-0.5, 0.5), cy + dy * r + rng.uniform(-0.5, 0.5), rr * r, TAN)
    trong = mon(tan)
    for _ in range(int(r * 1.8)):
        x, y = rng.randint(cx - r, cx + r), rng.randint(cy - r, cy + r)
        if trong[y, x - 1] and trong[y, x + 1] and trong[y + 1, x]:
            mau = tuple(int(v) for v in T.a[y, x])
            if mau == C["tan"]:
                T.cham([(x - 1, y), (x + 1, y), (x, y + 1)], C["tan_toi"])
            elif mau == C["tan_sang"]:
                T.cham([(x - 1, y), (x + 1, y), (x, y + 1)], C["tan"])
    T.to(vien(tan), TAN[0])


def ve_hang_bui(T, x0, x1, y, seed):
    """Hàng bụi tròn phía trước, mỗi bụi một viền riêng để thấy rõ từng cụm, điểm hoa."""
    rng = random.Random(seed)
    x = x0 + 7
    while x <= x1 - 6:
        r = rng.choice((7, 7, 8))
        l = to_cum(T, x, y + r, r, TAN)
        T.to(vien(l), TAN[0])
        if rng.random() < 0.75:
            ve_hoa_nho(T, x + rng.randint(-3, 2), y + r + rng.randint(-2, 3),
                       rng.choice(("hoa_hong", "hoa_trang", "hoa_vang")))
        x += rng.randint(10, 12)


def ve_ghe_dai(T, x, y):
    """Ghế gỗ dài nhìn chính diện (x, y là góc trên trái lưng ghế)."""
    T.bong(elip(x + 14, y + 16, 14, 2) & DAT_CO)
    for cx in (x + 2, x + 21):
        tru = cn(cx, y - 1, cx + 1, y + 11)
        T.to(tru, C["go_toi"])
        T.to(vien(no(tru)) & ~tru, C["go_vien"])
    for yy in (y, y + 4):
        thanh = cn(x, yy, x + 24, yy + 3)
        T.to(thanh, C["go"])
        T.to(cn(x, yy + 1, x + 24, yy + 1), C["go_sang"])
        T.to(vien(thanh), C["go_vien"])
    for cx in (x + 1, x + 22):
        chan = cn(cx, y + 12, cx + 2, y + 16)
        T.to(chan, C["go_toi"])
        T.to(vien(chan), C["go_vien"])
    mat = cn(x - 1, y + 9, x + 25, y + 13)
    T.to(mat, C["go"])
    T.to(cn(x - 1, y + 10, x + 25, y + 10), C["go_sang"])
    T.to(cn(x - 1, y + 12, x + 25, y + 12), C["go_toi"])
    T.to(vien(mat), C["go_vien"])


GHE_DO = (
    ".oooooo.",
    "osssssro",
    "orrrrrro",
    "oddddddo",
    ".od..do.",
    ".od..do.",
    ".oo..oo.",
)


def ve_ghe_do(T, x, y):
    """Ghế nhựa đỏ, chỗ ngồi câu."""
    T.bong(elip(x + 4, y + 6, 4, 1) & ~HO)
    T.mau_ve(x, y, GHE_DO, {"o": C["do_vien"], "s": C["do_sang"], "r": C["do"], "d": C["do_toi"]})


CA_BIEN = (
    "..bbb..b",
    ".bbbbbbb",
    "bebbbbb.",
    ".bbbbbbb",
    "..bbb..b",
)


def ve_bien_chi_duong(T, x, y):
    """Biển gỗ vẽ con cá, 2 chân cắm cỏ."""
    T.bong(elip(x + 12, y + 22, 11, 2) & ~HO)
    for cx in (x + 3, x + 16):
        chan = cn(cx, y + 10, cx + 2, y + 21)
        T.to(chan, C["go_toi"])
        T.to(vien(chan), C["go_vien"])
        T.cham([(cx - 1, y + 21), (cx + 3, y + 21), (cx + 1, y + 20)], C["co_dam"])
    bien = cn_bo(x, y, x + 21, y + 12, 1)
    T.to(bien, C["go_sang"])
    T.to(cn(x, y + 10, x + 21, y + 11), C["go"])
    T.to(vien(bien), C["go_vien"])
    T.mau_ve(x + 7, y + 3, CA_BIEN, {"b": C["ca"], "e": C["mat_ca"]})
    T.to(cn(x + 5, y + 9, x + 16, y + 9) & (XX % 3 != 0), C["ca"])


def ve_choi(T):
    """Chòi gỗ bán mồi, mái rơm, cửa sổ, biển cá, cần câu dựng bên hông."""
    x0, x1, yb = 422, 470, 120
    T.bong(elip(448, yb + 1, 30, 3) & ~HO)
    tuong = cn(x0, 99, x1, yb)
    T.to(tuong, C["go"])
    for y in range(102, yb, 4):
        T.to(cn(x0, y, x1, y), C["go_toi"])
        T.to(cn(x0, y + 1, x1, y + 1), C["go_sang"])
    T.to(cn(x0, 99, x1, 101), C["go_toi"])
    for cx in (x0, x1 - 3):
        cot = cn(cx, 99, cx + 3, yb)
        T.to(cot, C["than"])
        T.to(cn(cx, 99, cx, yb), C["than_sang"])
        T.to(vien(cot), C["go_vien"])
    cua = cn(441, 105, 452, yb)
    T.to(cua, C["go_toi"])
    for x in (444, 447, 450):
        T.to(cn(x, 106, x, yb), C["than_toi"])
    T.to(vien(cua), C["go_vien"])
    T.cham([(449, 113)], C["hoa_vang"])
    cs = cn(427, 104, 437, 112)
    T.to(cs, C["kinh"])
    T.to(cn(432, 104, 432, 112) | cn(427, 108, 437, 108), C["go_sang"])
    T.to(vien(cs), C["go_vien"])
    T.cham([(429, 106), (430, 106), (429, 107)], C["kinh_sang"])
    bien = cn(456, 104, 467, 112)
    T.to(bien, C["tuong"])
    T.to(vien(bien), C["go_vien"])
    T.mau_ve(458, 106, CA_BIEN, {"b": C["ca"], "e": C["mat_ca"]})
    T.to(tuong & mep(tuong, 0, 1), C["go_vien"])
    T.to(vien(tuong), C["go_vien"])

    mai = theo_hang(81, 99, lambda y: (428 - (y - 81) * 0.78, 464 + (y - 81) * 0.78))
    T.to(mai, C["rom"])
    T.to(mai & (YY <= 88) & (XX < 446), C["rom_sang"])
    for y in (86, 91, 96):
        song = mai & ((YY == y) & (XX % 4 != 0) | (YY == y + 1) & (XX % 4 == 0))
        T.to(song, C["rom_toi"])
    for x in range(418, 478, 4):
        T.to(mai & (XX == x + ((YY - 81) // 5) % 2) & ((YY % 5) == 2), C["rom_toi"])
    T.to(mai & (YY >= 98), C["rom_toi"])
    T.to(mai & (YY <= 82), C["rom_toi"])
    T.to(vien(mai), C["rom_vien"])
    for cx, lech in ((416, -4), (419, -2)):
        for k in range(24):
            T.cham([(cx + (lech * k) // 24, yb - k)], C["go_vien"])
        T.cham([(cx + lech, yb - 24), (cx + lech, yb - 23)], C["do"])


def ve_gieng(T, cx, day):
    """Giếng đá: thân xây gạch, miệng tròn, 2 cột gỗ, mái ngói, gàu treo."""
    T.bong(elip(cx + 3, day + 1, 18, 4) & ~HO)
    than = cn(cx - 15, day - 14, cx + 15, day - 2) | elip(cx, day - 2, 15, 3)
    T.to(than, C["da"])
    for y in range(day - 10, day + 1, 4):
        T.to(than & (YY == y), C["ron"])
        lech = 0 if (y // 4) % 2 else 3
        for x in range(cx - 15 + lech, cx + 16, 6):
            T.to(than & (XX == x) & (YY > y) & (YY < y + 4), C["ron"])
    T.to(than & (XX <= cx - 13), C["da_sang"])
    T.to(than & (XX >= cx + 10), C["da_toi"])
    T.to(vien(than), C["da_vien"])
    mieng = elip(cx, day - 15, 16, 5)
    T.to(mieng, C["bo"])
    T.to(mieng & (YY >= day - 13), C["bo_toi"])
    T.to(vien(mieng), C["da_vien"])
    long_gieng = elip(cx, day - 16, 11, 3)
    T.to(long_gieng, C["nuoc_sau"])
    T.to(long_gieng & (YY <= day - 18), C["vach_toi"])
    T.to(vien(long_gieng), C["da_vien"])
    T.cham([(cx + 3, day - 16), (cx + 4, day - 16), (cx + 5, day - 15)], C["nuoc_sang"])
    for x in (cx - 15, cx + 13):
        cot = cn(x, day - 44, x + 2, day - 14)
        T.to(cot, C["go"])
        T.to(cn(x, day - 44, x, day - 14), C["go_sang"])
        T.to(vien(cot), C["go_vien"])
    tru = cn(cx - 13, day - 36, cx + 13, day - 34)
    T.to(tru, C["go_toi"])
    T.to(vien(tru), C["go_vien"])
    T.to(cn(cx, day - 33, cx, day - 26), C["go_vien"])
    gau = cn(cx - 3, day - 26, cx + 3, day - 21)
    T.to(gau, C["go"])
    T.to(cn(cx - 3, day - 24, cx + 3, day - 24), C["da_toi"])
    T.to(vien(gau), C["go_vien"])
    mai = theo_hang(day - 52, day - 42, lambda y: (cx - 12 - (y - day + 52) * 0.8, cx + 12 + (y - day + 52) * 0.8))
    T.to(mai, C["ngoi"])
    T.to(mai & (YY <= day - 49), C["ngoi_sang"])
    for x in range(cx - 21, cx + 22, 3):
        T.to(mai & (XX == x) & (YY > day - 50), C["ngoi_toi"])
    T.to(mai & (YY >= day - 43), C["ngoi_toi"])
    T.to(vien(mai), C["ngoi_vien"])


CHU = {
    "H": ("X..X", "X..X", "XXXX", "X..X", "X..X"),
    "O": (".XX.", "X..X", "X..X", "X..X", ".XX."),
    "C": (".XXX", "X...", "X...", "X...", ".XXX"),
    "A": (".XX.", "X..X", "XXXX", "X..X", "X..X"),
    "U": ("X..X", "X..X", "X..X", "X..X", ".XX."),
}


def ve_chu_ho_cau(T, x, y, mau):
    """Chữ "HỒ CÂU" 4x5 có dấu; y là hàng trên cùng của chữ hoa."""
    b = {"X": mau}
    for ch, dx in (("H", 0), ("O", 5), ("C", 13), ("A", 18), ("U", 23)):
        T.mau_ve(x + dx, y, CHU[ch], b)
    for dx in (5, 18):
        T.mau_ve(x + dx, y - 3, (".XX.", "X..X"), b)
    T.mau_ve(x + 9, y - 5, ("X.", ".X"), b)


def ve_cong(T):
    """Cổng làng: 2 cột kem, mái ngói đỏ cong 2 đầu, biển đỏ chữ vàng HỒ CÂU."""
    for x0 in (213, 260):
        cot = cn(x0, 26, x0 + 7, 53)
        T.to(cot, C["tuong"])
        T.to(cn(x0 + 5, 26, x0 + 7, 53), C["tuong_toi"])
        T.to(cn(x0 + 1, 26, x0 + 1, 53), C["bo_sang"])
        T.to(vien(cot), C["tuong_vien"])
        chan = cn(x0 - 1, 50, x0 + 8, 54)
        T.to(chan, C["da_toi"])
        T.to(cn(x0 - 1, 50, x0 + 8, 50), C["da"])
        T.to(vien(chan), C["da_vien"])
    xa_ngang = cn(212, 24, 268, 27)
    T.to(xa_ngang, C["go"])
    T.to(cn(212, 25, 268, 25), C["go_sang"])
    T.to(vien(xa_ngang), C["go_vien"])
    mai = theo_hang(14, 23, lambda y: (212 - (y - 14) * 0.85, 268 + (y - 14) * 0.85))
    mai |= cn(202, 19, 203, 22) | cn(277, 19, 278, 22)
    T.to(mai, C["ngoi"])
    T.to(mai & (YY <= 16), C["ngoi_sang"])
    for x in range(206, 276, 3):
        T.to(mai & (XX == x) & (YY >= 17) & (YY <= 21), C["ngoi_toi"])
    T.to(mai & (YY >= 22), C["ngoi_toi"])
    T.to(vien(mai), C["ngoi_vien"])
    noc = cn(214, 11, 266, 13) | cn(209, 8, 212, 12) | cn(268, 8, 271, 12)
    T.to(noc, C["ngoi_toi"])
    T.to(cn(214, 11, 266, 11) | cn(209, 8, 212, 8) | cn(268, 8, 271, 8), C["ngoi_sang"])
    T.to(vien(noc), C["ngoi_vien"])
    ngoc = tron(240, 8, 2)
    T.to(ngoc, C["chu"])
    T.to(vien(ngoc), C["rom_vien"])
    bien = cn(222, 28, 258, 40)
    for x in (228, 252):
        T.to(cn(x, 26, x, 27), C["go_vien"])
    T.to(bien, C["bien"])
    T.to(cn(223, 29, 257, 29), C["bien_sang"])
    T.to(vien(bien), C["bien_vien"])
    ve_chu_ho_cau(T, 227, 34, C["chu"])


SOI = (
    ".ooo.",
    "osslo",
    "olllt",
    ".ooo.",
)


def ve_soi(T, x, y):
    T.mau_ve(x, y, SOI, {"o": C["bo_vien"], "s": C["bo_sang"], "l": C["bo"], "t": C["bo_toi"]})


def ve_nen() -> Image.Image:
    T = Tranh()
    ve_troi(T)
    ve_rung_xa(T)
    for cx, mai in ((58, "ngoi"), (116, "xanh"), (340, "ngoi"), (402, "xanh")):
        ve_nha(T, cx, 47, mai)
    ve_co(T)
    ve_hang_bui_sau(T)
    ve_loi_da(T)
    ve_cong(T)
    ve_ho(T)
    for x, y in ((190, 60), (296, 62), (60, 226), (420, 226), (12, 124), (464, 170), (100, 240), (360, 242)):
        ve_soi(T, x, y)
    ve_ghe_dai(T, 148, 50)
    ve_ghe_dai(T, 308, 50)
    ve_cay(T, 34, 104, 17, 1)
    ve_choi(T)
    ve_ghe_do(T, 75, 113)
    ve_ghe_do(T, 75, 175)
    ve_ghe_do(T, 397, 171)
    ve_cay(T, 30, 190, 14, 2)
    ve_cay(T, 458, 206, 14, 3)
    ve_bien_chi_duong(T, 262, 230)
    ve_gieng(T, 44, 246)
    ve_hang_bui(T, 70, 214, 255, 4)
    ve_hang_bui(T, 266, 470, 255, 5)
    return T.anh()


if __name__ == "__main__":
    import sys
    from pathlib import Path

    out = ve_nen()
    base = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.save(base / "nen-avatar-ao-lang.png")
    out.resize((W * 4, H * 4), Image.Resampling.NEAREST).save(base / "nen-avatar-ao-lang-x4.png")
