"""Bố cục 3 map đầu của Xóm Câu (bản đơn giản, theo phác thảo ở 06-thiet-ke/phac-thao-map/).

Mỗi hàm map_*() trả về một dict khai báo, src/map_xom.py dùng nó để ghép nền và xuất JSON:
  W, H                  cỡ map, px thế giới (người cao 100 px)
  lop                   lớp chất liệu phẳng vẽ theo thứ tự: {chat, hinh, nhieu, toi_mep, ven}
  nuoc_ve               mặt nước vẽ vào nền: {hinh, bo_dat, da_vien, vien_poly, bo_qua, sau, pha_bun}
  go                    đa giác gỗ đi được (cầu, bến) vẽ vào nền
  la_sen                hình trang trí trên nước (id, x, y, lat)
  vat, bang, npc        vật đứng, bảng, NPC (toạ độ chân)
  diDuoc, nuoc, choCau, cong, spawn, diemDenNhanh, cau, ten, moTa   dữ liệu JSON (kế hoạch 3 map mục 4.4)
Hình (hinh) là list các dict: {"poly": [...]}, {"duong": [...], "rong": r, "lac": 1}, {"elip": (cx, cy, rx, ry)},
{"hcn": (x0, y0, x1, y1), "bo": r}.
"""
from __future__ import annotations

import math

import numpy as np

TP_ONG_BA = dict(toc="toc-ong-ba", ao="ao-ba-ba-nau", quan="quan-dai-den", dep="dep-lao-xanh", non="non-la")
TP_BA_NAM = dict(toc="toc-duoi-ngua", ao="ao-dai-do", quan="quan-dui-xanh", dep="dep-lao-xanh", non="non-la")


# ---------------------------------------------------------------------------------------------
# Công cụ
# ---------------------------------------------------------------------------------------------
def chan(v: float) -> int:
    """Toạ độ đặt vật làm tròn về số chẵn (cùng lưới khối 2x2 của nền)."""
    return int(round(v / 2)) * 2


def V(id_: str, x: float, y: float, lat: bool = False) -> dict:
    return dict(id=id_, x=chan(x), y=chan(y), lat=bool(lat))


def rr_poly(x0, y0, x1, y1, r, n=6):
    """Đa giác của hình chữ nhật bo góc bán kính r (mỗi góc n đoạn), theo chiều kim đồng hồ."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def dai_duong(pts, nua):
    """Đa giác bao một đường gấp khúc với nửa bề rộng `nua` (pháp tuyến trung bình ở mỗi đỉnh)."""
    p = np.asarray(pts, float)
    trai, phai = [], []
    for i in range(len(p)):
        a, b = p[max(i - 1, 0)], p[min(i + 1, len(p) - 1)]
        t = (b - a) / (np.hypot(*(b - a)) or 1)
        n = np.array([-t[1], t[0]])
        trai.append(tuple(p[i] + n * nua))
        phai.append(tuple(p[i] - n * nua))
    return trai + phai[::-1]


def gioi_han(pts):
    return [[int(round(x)), int(round(y))] for x, y in pts]


def hang_vat(ids, x0, x1, y, buoc, rng, lech=8, bo_qua=()):
    """Một hàng vật dọc trục x (tường cảnh vật), bỏ các khoảng x trong bo_qua."""
    ra, x, i = [], float(x0), 0
    while x <= x1:
        if not any(a <= x <= b for a, b in bo_qua):
            ra.append(V(ids[i % len(ids)], x, y + rng.uniform(-lech, lech), bool(rng.integers(0, 2))))
            i += 1
        x += buoc * rng.uniform(0.9, 1.1)
    return ra


def cot_vat(ids, x, y0, y1, buoc, rng, lech=10, bo_qua=()):
    """Một cột vật dọc trục y (tường cảnh vật hai bên), bỏ các khoảng y trong bo_qua."""
    ra, y, i = [], float(y0), 0
    while y <= y1:
        if not any(a <= y <= b for a, b in bo_qua):
            ra.append(V(ids[i % len(ids)], x + rng.uniform(-lech, lech), y, bool(rng.integers(0, 2))))
            i += 1
        y += buoc * rng.uniform(0.9, 1.1)
    return ra


def o_cau(ds):
    """Chỗ đứng câu: (x, y, hướng) -> đa giác vuông 32 px quanh điểm, đánh số từ 1."""
    return [dict(id=f"cho-{i}", poly=gioi_han([(x - 16, y - 16), (x + 16, y - 16), (x + 16, y + 16), (x - 16, y + 16)]), huong=h)
            for i, (x, y, h) in enumerate(ds, 1)]


def cong(id_, vung, nhan, den, spawn, loai="duong", trang_thai="mo"):
    return dict(id=id_, loai=loai, kichHoat="cham" if loai == "duong" else "bam",
                vung=dict(x=vung[0], y=vung[1], w=vung[2] - vung[0], h=vung[3] - vung[1]),
                nhan=nhan, den=den, spawn=spawn, chamGiay=0.35, dieuKien=[], mem=None, trangThai=trang_thai)


TUONG_TREN = ["bui-tre-1", "bui-tre-2", "cay-chuoi-1", "bui-tre-1", "bui-tre-2", "cay-chuoi-2"]
TUONG_BEN = ["bui-tre-2", "cay-chuoi-2", "bui-tre-1", "cay-chuoi-1"]


# ---------------------------------------------------------------------------------------------
# Bến Ông Ba 4200x2100: map tân thủ, hồ lớn có cầu gỗ chữ T, 30 chỗ câu
# ---------------------------------------------------------------------------------------------
def map_ben_ong_ba() -> dict:
    W, H = 4200, 2100
    rng = np.random.default_rng(101)
    ho = (1700, 1150, 3500, 1860)
    cau_go = [(2540, 1140), (2660, 1140), (2660, 1700), (2780, 1700), (2780, 1790), (2420, 1790), (2420, 1700), (2540, 1700)]
    muong = [(0, 1955), (1200, 1985), (2400, 1960), (3600, 1990), (W, 1965), (W, H), (0, H)]
    vat = [
        V("nha-la-ong-ba", 706, 660), V("choi-rom", 1100, 600), V("bo-rom", 376, 700), V("lu-nuoc", 1010, 700),
        V("ghe-bang-go", 1900, 1030), V("ghe-bang-go", 2250, 1030), V("ghe-bang-go", 3000, 1030), V("ghe-bang-go", 3350, 1030),
        V("cay-bang", 2050, 660), V("cay-xoai", 3050, 640), V("cay-dua", 3350, 640), V("cay-dua", 1500, 1260, True),
        V("cay-dua", 3650, 1240), V("cay-chuoi-2", 3700, 1700), V("cay-chuoi-1", 520, 1300), V("cay-chuoi-2", 1150, 1340, True),
        V("cay-bang", 800, 1640, True),
        V("bui-hoa-trang", 1500, 640), V("bui-hoa-hong", 1700, 700), V("bui-xanh", 2400, 680), V("bui-hoa-trang", 2800, 720, True),
        V("bui-hoa-hong", 3800, 680), V("bui-xanh", 1250, 1620), V("bui-hoa-trang", 600, 1800), V("bui-hoa-hong", 3600, 1860),
        V("cay-lau", 3530, 1320), V("cay-lau", 1690, 1520, True), V("xuong-ba-la", 2880, 1500),
        V("coc-go", 2416, 1792), V("coc-go", 2784, 1792, True),
        V("tru-cong-tre", 3950, 806), V("tru-cong-tre", 3950, 1006, True),
    ]
    vat += hang_vat(TUONG_TREN, 60, 4140, 280, 170, rng)
    vat += cot_vat(TUONG_BEN, 140, 430, 1880, 150, rng)
    vat += cot_vat(TUONG_BEN, 4070, 430, 1880, 150, rng, bo_qua=[(760, 1060)])
    vat += hang_vat(["hang-rao-tre-1", "hang-rao-tre-2"], 330, 3870, 1932, 100, rng, lech=2)
    vat += [V("bui-tre-1", 140, 1950), V("bui-tre-2", 4070, 1950, True)]
    cho = [(x, 1100, "xuong") for x in range(1960, 2441, 80)]
    cho += [(x, 1100, "xuong") for x in range(2760, 3241, 80)]
    cho += [(2560, y, "trai") for y in range(1260, 1661, 80)]
    cho += [(2640, y, "phai") for y in range(1260, 1661, 80)]
    cho += [(x, 1770, "xuong") for x in (2460, 2540, 2660, 2740)]
    assert len(cho) == 30
    ho_poly = rr_poly(*ho, 160)
    return dict(
        id="ben-ong-ba", ten="Bến Ông Ba", moTa="Góc vườn nhà Ông Ba ở đầu xóm, có hồ lớn và cầu gỗ cho người mới tập câu.",
        W=W, H=H, hat=11,
        lop=[
            dict(chat="dat", ven=True, nhieu=4.5, toi_mep=0.17, hinh=[
                {"duong": [(520, 780), (900, 840), (1300, 900), (2000, 905), (2600, 900), (3300, 895), (3950, 900), (W, 900)], "rong": 160},
                {"elip": (705, 770, 375, 110)}, {"elip": (1300, 900, 150, 140)},
                {"duong": [(2600, 900), (2600, 1060)], "rong": 150},
                {"duong": [(1300, 900), (1300, 760), (1100, 650)], "rong": 110}]),
            dict(chat="da-lat", nhieu=1.5, toi_mep=0.22, hinh=[{"hcn": (1700, 1040, 3500, 1150), "bo": 30}]),
            dict(chat="cat", nhieu=3.0, toi_mep=0.08, hinh=[{"poly": [(1440, 1230), (1720, 1170), (1760, 1720), (1480, 1680), (1400, 1450)]}]),
        ],
        nuoc_ve=[
            dict(hinh=[{"hcn": ho, "bo": 160}], bo_dat=18, da_vien=True, vien_poly=ho_poly, bo_qua=[(2520, 1100, 2680, 1200)],
                 sau=[{"hcn": (1950, 1380, 3250, 1720), "bo": 120}]),
            dict(hinh=[{"poly": muong}], bo_dat=20),
        ],
        go=[cau_go],
        la_sen=[("la-sen-lon", 1850, 1760, 0), ("sen-hong", 1930, 1730, 1), ("la-sen-nho", 1820, 1250, 0),
                ("la-sen-lon", 3330, 1300, 1), ("la-sen-nho", 3390, 1262, 0), ("sen-hong", 3300, 1780, 0)],
        vat=vat,
        bang=[dict(id="bang-1", vat="bang-go-huong-dan", x=1460, y=806), dict(id="bang-2", vat="bang-go-huong-dan", x=2486, y=1010),
              dict(id="bang-3", vat="bang-go-huong-dan", x=3600, y=806), dict(id="bang-chi-duong", vat="bang-chi-duong-go", x=3870, y=800)],
        npc=[dict(id="ong-ba", ten="Ông Ba", tp=TP_ONG_BA, x=706, y=716, huong="xuong")],
        diDuoc=[dict(ngoai=gioi_han([(240, 330), (3960, 330), (3960, 820), (W, 820), (W, 990), (3960, 990), (3960, 1900), (240, 1900)]),
                     lo=[gioi_han(rr_poly(ho[0] - 8, ho[1] - 8, ho[2] + 8, ho[3] + 8, 168))]),
                dict(ngoai=gioi_han(cau_go), lo=[])],
        nuoc=[dict(id="ho", poly=gioi_han(ho_poly), vungCau="ben-ong-ba-ho"), dict(id="muong", poly=gioi_han(muong), vungCau="ben-ong-ba-muong")],
        choCau=o_cau(cho),
        cong=[cong("phai", (4080, 820, W, 980), "Ao Làng", [dict(map="ao-lang", cong="trai")], dict(x=3990, y=900, huong="trai"))],
        spawn=dict(x=1300, y=900, huong="xuong"), diemDenNhanh=dict(x=1300, y=900, huong="xuong"),
        cau=dict(tagNuoc=["ho"], canKhuyenNghi=dict(canId="can-tre", cap=1), ghiChu="Hợp Cần Tre, cá nhỏ và rác."),
    )


# ---------------------------------------------------------------------------------------------
# Ao Làng 3600x2400: map làng, ao lớn có lối đá vòng, chợ cá Bà Năm, 40 chỗ câu
# ---------------------------------------------------------------------------------------------
def map_ao_lang() -> dict:
    W, H = 3600, 2400
    rng = np.random.default_rng(202)
    ao = (1050, 1140, 2550, 1940)
    ao_poly = rr_poly(*ao, 150)
    vat = [
        V("nha-ngoi-do", 520, 760), V("nha-ngoi-do", 1040, 760, True), V("nha-ngoi-do", 2560, 760), V("nha-ngoi-do", 3080, 760, True),
        V("cong-lang-ngoi", 1800, 800), V("cot-loa-phuong", 2260, 800), V("choi-rom", 3150, 1180), V("gieng-lang", 550, 2110),
        V("bo-rom", 3360, 1160), V("lu-nuoc", 2960, 1170), V("lo-dan", 3300, 1400), V("xo-go", 3000, 1420),
        V("ghe-bang-go", 1250, 1010), V("ghe-bang-go", 2350, 1010), V("ghe-bang-go", 1450, 2096), V("ghe-bang-go", 2150, 2096),
        V("ghe-nhua-do", 930, 1100), V("ghe-nhua-do", 2670, 1100), V("ghe-nhua-do", 930, 2000), V("ghe-nhua-do", 2670, 1700),
        V("cay-bang", 500, 1560), V("cay-xoai", 700, 1170), V("cay-xoai", 2960, 2000, True), V("cay-bang", 3250, 2130, True),
        V("cay-chuoi-1", 760, 1830), V("cay-lau", 2560, 1960), V("cay-lau", 1030, 1960, True),
        V("bui-hoa-trang", 820, 1060), V("bui-hoa-hong", 2790, 1060), V("bui-xanh", 800, 2160), V("bui-hoa-trang", 2800, 2170),
        V("bui-hoa-hong", 1440, 740), V("bui-xanh", 2000, 560), V("bui-hoa-trang", 1600, 560), V("bui-hoa-hong", 3300, 1760),
    ]
    vat += hang_vat(TUONG_TREN, 60, 3540, 280, 170, rng)
    vat += cot_vat(TUONG_BEN, 140, 430, 2300, 150, rng, bo_qua=[(760, 1060)])
    vat += cot_vat(TUONG_BEN, 3510, 430, 2300, 150, rng, bo_qua=[(1430, 1740)])
    vat += hang_vat(["hang-rao-tre-1", "hang-rao-tre-2"], 330, 3270, 2290, 100, rng, lech=2)
    cho = [(x, 1100, "xuong") for x in range(1360, 2241, 80)]
    cho += [(2590, y, "trai") for y in range(1260, 1821, 80)]
    cho += [(x, 1980, "len") for x in range(2240, 1359, -80)]
    cho += [(1010, y, "phai") for y in range(1820, 1259, -80)]
    assert len(cho) == 40
    cho_cau = o_cau(cho)
    cho_cau.append(dict(id="gieng", poly=gioi_han([(534, 2144), (566, 2144), (566, 2176), (534, 2176)]), huong="len"))
    return dict(
        id="ao-lang", ten="Ao Làng", moTa="Ao lớn giữa làng, lối đá vòng quanh, chợ cá Bà Năm ở bờ đông.",
        W=W, H=H, hat=22,
        lop=[
            dict(chat="dat", ven=True, nhieu=4.5, toi_mep=0.17, hinh=[
                {"duong": [(0, 900), (2900, 900), (3300, 1250), (3300, 1580), (W, 1580)], "rong": 160},
                {"elip": (3180, 1300, 300, 180)}, {"duong": [(2710, 1300), (2950, 1300)], "rong": 140}]),
            dict(chat="da-lat", nhieu=1.5, toi_mep=0.22, hinh=[
                {"hcn": (890, 980, 2710, 2100), "bo": 220}, {"duong": [(1800, 800), (1800, 990)], "rong": 180, "lac": 0},
                {"duong": [(890, 1950), (560, 2120)], "rong": 150, "lac": 0}, {"elip": (550, 2120, 140, 90)}]),
        ],
        nuoc_ve=[dict(hinh=[{"hcn": ao, "bo": 150}], bo_dat=16, da_vien=True, vien_poly=ao_poly, bo_qua=[],
                      sau=[{"hcn": (1350, 1360, 2250, 1720), "bo": 110}])],
        go=[],
        la_sen=[("la-sen-lon", 1150, 1260, 0), ("la-sen-nho", 1210, 1232, 1), ("la-sen-lon", 1180, 1830, 1), ("sen-hong", 1240, 1860, 0),
                ("sen-hong", 2400, 1250, 1), ("la-sen-nho", 2440, 1290, 0)],
        vat=vat,
        bang=[dict(id="bang-ben-ong-ba", vat="bang-chi-duong-go", x=330, y=812), dict(id="bang-bo-song", vat="bang-chi-duong-go", x=3420, y=1490),
              dict(id="bang-cho-ca", vat="bang-mai-rom", x=3000, y=812)],
        npc=[dict(id="ba-nam", ten="Bà Năm", tp=TP_BA_NAM, x=3150, y=1250, huong="xuong")],
        diDuoc=[dict(ngoai=gioi_han([(240, 330), (3400, 330), (3400, 1500), (W, 1500), (W, 1660), (3400, 1660), (3400, 2250), (240, 2250),
                                     (240, 990), (0, 990), (0, 820), (240, 820)]),
                     lo=[gioi_han(rr_poly(ao[0] - 8, ao[1] - 8, ao[2] + 8, ao[3] + 8, 158))])],
        nuoc=[dict(id="hang-cua", poly=gioi_han([(2330, 1740), (2550, 1740), (2550, 1790), (2506, 1896), (2400, 1940), (2330, 1940)]), vungCau="ao-lang-bo-da"),
              dict(id="ao", poly=gioi_han(ao_poly), vungCau="ao-lang"),
              dict(id="gieng", poly=gioi_han([(500, 1990), (600, 1990), (600, 2080), (500, 2080)]), vungCau="ao-lang-gieng")],
        choCau=cho_cau,
        cong=[cong("trai", (0, 820, 120, 980), "Bến Ông Ba", [dict(map="ben-ong-ba", cong="phai")], dict(x=200, y=900, huong="phai")),
              cong("phai", (W - 120, 1500, W, 1660), "Bờ Sông", [dict(map="bo-song", cong="trai")], dict(x=3400, y=1580, huong="trai"))],
        spawn=dict(x=200, y=900, huong="phai"), diemDenNhanh=dict(x=2860, y=1300, huong="trai"),
        cau=dict(tagNuoc=["ao", "bo-da", "gieng"], canKhuyenNghi=dict(canId="can-tre", cap=2), ghiChu="Cần Tre câu được cá thường, cá đặc biệt cần nâng cần."),
    )


# ---------------------------------------------------------------------------------------------
# Bờ Sông 3600x2000: sông chiếm phần dưới, rạch có cầu khỉ, bến gỗ ra nước sâu, bãi bùn, 40 chỗ câu
# ---------------------------------------------------------------------------------------------
def bo(x: float) -> float:
    """Mép nước sông theo x (cong tự nhiên)."""
    return 1180 + 35 * math.sin(x / 380 + 0.5) + 18 * math.sin(x / 150)


def sau_bun(x: float) -> float:
    """Bãi bùn lấn ra sông: dày nhất ở giữa (khoảng 130 px), thon về hai đầu, mép lượn."""
    t = min(max((x - 2700) / 540, 0), 1)
    return 10 + 120 * math.sin(math.pi * t) ** 0.6 + 14 * math.sin(x / 45)


def map_bo_song() -> dict:
    W, H = 3600, 2000
    rng = np.random.default_rng(303)
    xs = list(range(0, W + 1, 20))
    song = [(x, bo(x)) for x in xs] + [(W, H), (0, H)]
    rach = [(680, -60), (700, 250), (760, 520), (820, 760), (880, 1000), (900, 1240)]  # chảy từ ngoài mép trên vào
    ben_go = [(1740, 1080), (1860, 1080), (1860, 1700), (1960, 1700), (1960, 1790), (1640, 1790), (1640, 1700), (1740, 1700)]
    ben_do = [(3350, 1080), (W, 1080), (W, 1200), (3350, 1200)]
    cau_khi = [(720, 680), (900, 680), (900, 760), (720, 760)]
    bun_nuoc = [(x, bo(x)) for x in range(2700, 3241, 20)] + [(x, bo(x) + sau_bun(x)) for x in range(3240, 2699, -20)]
    vat = [
        V("nha-san", 1500, 620), V("choi-rom", 2600, 612),
        V("dua-nuoc", 1100, 560), V("cay-ban", 2100, 580), V("cay-xoai", 3000, 580), V("cay-ban", 560, 1080),
        V("dua-nuoc", 1000, 1040, True), V("cay-ban", 2620, 1080, True), V("dua-nuoc", 3120, 1000), V("cay-chuoi-1", 400, 600),
        V("bui-xanh", 1950, 620), V("bui-hoa-trang", 2300, 640), V("bui-xanh", 3150, 640, True), V("bui-hoa-hong", 1200, 960),
        V("xuong-ba-la", 2080, 1360), V("luc-binh", 2300, 1600), V("luc-binh", 2900, 1560, True), V("luc-binh", 600, 1700),
        V("luc-binh", 1300, 1820, True), V("coc-go", 1636, 1792), V("coc-go", 1964, 1792, True), V("coc-go-doi", 3350, 1206),
        V("cay-lau", 990, 1196), V("cay-lau", 3290, 1190, True), V("lo-dan", 2560, 1120),
    ]
    vat += hang_vat(TUONG_TREN, 60, 3540, 280, 170, rng, bo_qua=[(600, 940)])
    vat += cot_vat(TUONG_BEN, 140, 430, 600, 150, rng) + cot_vat(TUONG_BEN, 140, 880, 1040, 150, rng)
    vat += cot_vat(TUONG_BEN, 3540, 430, 600, 150, rng) + [V("bui-tre-2", 3540, 880, True)]
    cho = [(x, bo(x) - 40, "xuong") for x in range(300, 541, 80)]
    cho += [(x, bo(x) - 40, "xuong") for x in range(1060, 1621, 80)]
    cho += [(1760, y, "trai") for y in range(1250, 1651, 80)]
    cho += [(1840, y, "phai") for y in range(1250, 1651, 80)]
    cho += [(x, 1780, "xuong") for x in (1680, 1760, 1840, 1920)]
    cho += [(x, bo(x) - 40, "xuong") for x in range(2120, 2521, 80)]
    cho += [(x, bo(x) - 40, "xuong") for x in range(2760, 3161, 80)]
    assert len(cho) == 40
    cho = [(chan(x), chan(y), h) for x, y, h in cho]
    bo_dat = [(x, bo(x) - 12) for x in range(3480, 239, -40)] + [(240, bo(240) - 12)]
    dat_bo = [(x, bo(x) - 140) for x in xs] + [(W, H), (0, H)]
    cat = [[(x, bo(x) - 110) for x in range(a, b + 1, 20)] + [(x, bo(x) + 10) for x in range(b, a - 1, -20)]
           for a, b in ((250, 650), (1050, 1550), (2050, 2550))]
    bun = [(x, bo(x) - 120) for x in range(2700, 3241, 20)] + [(x, bo(x) + 10) for x in range(3240, 2699, -20)]
    return dict(
        id="bo-song", ten="Bờ Sông", moTa="Bờ sông miền Tây: bến gỗ ra nước sâu có Cá Hô, bãi bùn có lươn.",
        W=W, H=H, hat=33,
        lop=[
            dict(chat="dat", ven=True, nhieu=4.5, toi_mep=0.17, hinh=[
                {"poly": dat_bo}, {"duong": [(0, 720), (3350, 720), (3420, 1080)], "rong": 160},
                {"duong": [(1800, 720), (1800, 1080)], "rong": 150}, {"duong": [(2650, 720), (2900, 1000)], "rong": 140}]),
            dict(chat="cat", nhieu=3.0, toi_mep=0.08, hinh=[{"poly": p} for p in cat]),
            dict(chat="bun", nhieu=3.0, toi_mep=0.12, hinh=[{"poly": bun}]),
        ],
        nuoc_ve=[
            dict(hinh=[{"poly": song}], bo_dat=18, sau=[{"poly": [(x, bo(x) + 330) for x in xs] + [(W, H), (0, H)]}]),
            dict(hinh=[{"duong": rach, "rong": 120, "lac": 0.3}], bo_dat=14),
            dict(hinh=[{"poly": bun_nuoc}], bo_dat=0, pha_bun=0.55),
        ],
        go=[ben_go, ben_do, cau_khi],
        la_sen=[],
        vat=vat,
        bang=[dict(id="bang-ao-lang", vat="bang-chi-duong-go", x=330, y=632), dict(id="bang-ben-go", vat="bang-go-huong-dan", x=1690, y=1064),
              dict(id="bang-ben-do", vat="bang-chi-duong-mui-ten", x=3300, y=1060)],
        npc=[],
        diDuoc=[dict(ngoai=gioi_han([(240, 330), (3480, 330), (3480, bo(3480) - 12)] + bo_dat + [(240, 800), (0, 800), (0, 640), (240, 640)]),
                     lo=[gioi_han(dai_duong(rach, 68))]),
                dict(ngoai=gioi_han(cau_khi), lo=[]), dict(ngoai=gioi_han(ben_go), lo=[]), dict(ngoai=gioi_han(ben_do), lo=[])],
        nuoc=[dict(id="nuoc-sau", poly=gioi_han(rr_poly(1520, 1660, 2080, 1960, 40)), vungCau="bo-song-nuoc-sau"),
              dict(id="bai-bun", poly=gioi_han(bun_nuoc), vungCau="bo-song-bai-bun"),
              dict(id="song", poly=gioi_han([(x, bo(x)) for x in range(0, W + 1, 40)] + [(W, H), (0, H)]), vungCau="bo-song"),
              dict(id="rach", poly=gioi_han(dai_duong(rach, 60)), vungCau="bo-song")],
        choCau=o_cau(cho),
        cong=[cong("trai", (0, 640, 120, 800), "Ao Làng", [dict(map="ao-lang", cong="phai")], dict(x=200, y=720, huong="phai")),
              cong("ben-do", (W - 140, 1060, W, 1220), "Đò chưa chạy", [dict(map="ven-bien", cong="ben-do")],
                   dict(x=3420, y=1140, huong="trai"), loai="ben", trang_thai="dong-tam")],
        spawn=dict(x=200, y=720, huong="phai"), diemDenNhanh=dict(x=1800, y=1000, huong="xuong"),
        cau=dict(tagNuoc=["song", "nuoc-sau", "bai-bun"], canKhuyenNghi=dict(canId="can-may", cap=1), ghiChu="Hợp Cần Máy; Cần Tre quá yếu với cá Khá trở lên."),
    )


CAC_MAP = [map_ben_ong_ba, map_ao_lang, map_bo_song]
