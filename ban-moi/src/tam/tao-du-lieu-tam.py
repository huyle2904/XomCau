"""Dữ liệu tạm cho bộ chạy bản mới (ô màu, hình khối), đúng định dạng ban-moi/README.md mục 4, lưới 960x540.

Bộ chạy ưu tiên dữ liệu thật trong ban-moi/du-lieu/; thiếu file nào thì lấy file tương ứng ở đây (`?tam=1` để ép dùng).
Chạy: python ban-moi/src/tam/tao-du-lieu-tam.py (ghi đè ban-moi/src/tam/du-lieu và ban-moi/src/tam/asset).
Đường dẫn ảnh trong JSON tương đối với ban-moi/.
Hình được mô tả theo đơn vị lưới 640x360 cũ (W0 x H0) rồi vẽ thẳng ở lưới mới qua lớp `Ve` (nhân K = 1,5);
viền 1 ô thêm sau khi vẽ ở lưới mới, nên nét viền vẫn đúng 1 ô.
Nhân vật tạm theo biến thể bản chơi đầu: `dauLienThan`, không `doiMau`, hướng trái và lên chỉ có đứng, đi; NPC Ông Ba có bộ khung riêng.
"""

import json
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

GOC = Path(__file__).resolve().parent
TIEN_TO = "src/tam/"  # tiền tố đường dẫn ảnh tính từ ban-moi/
VIEN = "#3F2E2B"
VIEN_CA = "#2A1A14"

K = 1.5  # lưới 960x540 so với 640x360
W0, H0 = 1008, 576  # cỡ map theo đơn vị cũ
W, H = round(W0 * K), round(H0 * K)


def sc(v):
    return int(round(v * K))


def sc_poly(poly):
    return [[sc(x), sc(y)] for x, y in poly]


class Ve:
    """ImageDraw nhận toạ độ đơn vị cũ, vẽ ở lưới mới: ô cũ (x, y) phủ các ô mới [floor(xK), ceil((x+1)K))."""

    def __init__(self, g):
        self.g = g

    @staticmethod
    def _hop(b):
        x0, y0, x1, y1 = b
        return [math.floor(x0 * K), math.floor(y0 * K), math.ceil((x1 + 1) * K) - 1, math.ceil((y1 + 1) * K) - 1]

    @staticmethod
    def _diem(p):
        return (round(p[0] * K + K / 2 - 0.5), round(p[1] * K + K / 2 - 0.5))

    def rectangle(self, b, **kw):
        self.g.rectangle(self._hop(b), **kw)

    def ellipse(self, b, **kw):
        self.g.ellipse(self._hop(b), **kw)

    def polygon(self, pts, **kw):
        self.g.polygon([self._diem(p) for p in pts], **kw)

    def line(self, pts, **kw):
        self.g.line([self._diem(p) for p in pts], **kw)

    def point(self, pts, **kw):
        for x, y in pts:
            self.g.rectangle(self._hop([x, y, x, y]), **kw)


def moi(w, h):
    """Ảnh trong suốt cỡ (w, h) đơn vị cũ ở lưới mới, kèm bút vẽ theo đơn vị cũ."""
    a = Image.new("RGBA", (math.ceil(w * K), math.ceil(h * K)), (0, 0, 0, 0))
    return a, Ve(ImageDraw.Draw(a))


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def ghi_json(duong, du_lieu):
    duong.parent.mkdir(parents=True, exist_ok=True)
    duong.write_text(json.dumps(du_lieu, ensure_ascii=False, indent=1), encoding="utf-8")


def vien_ngoai(anh, mau=VIEN):
    """Viền ngoài kín 1 ô (4 hướng) quanh mọi ô có màu."""
    a = np.array(anh)
    m = a[:, :, 3] > 0
    d = m.copy()
    d[1:, :] |= m[:-1, :]
    d[:-1, :] |= m[1:, :]
    d[:, 1:] |= m[:, :-1]
    d[:, :-1] |= m[:, 1:]
    a[d & ~m] = rgb(mau)
    return Image.fromarray(a)


# ---------------------------------------------------------------- map
def bo_song(x):
    return 424 + round(5 * math.sin(x / 37))


def da_giac_elip(cx, cy, rx, ry, n=24):
    return [[round(cx + rx * math.cos(2 * math.pi * i / n)), round(cy + ry * math.sin(2 * math.pi * i / n))] for i in range(n)]


def tao_map():
    rd = random.Random(7)
    song = [[x, bo_song(x)] for x in range(0, W0 + 1, 16)] + [[W0, 560], [0, 560]]
    muong = [[660, 196], [930, 196], [930, 210], [660, 210]]
    ruong1 = [[664, 96], [790, 96], [790, 186], [664, 186]]
    ruong2 = [[806, 96], [930, 96], [930, 186], [806, 186]]
    ao = da_giac_elip(380, 150, 44, 26)
    gieng = da_giac_elip(290, 205, 6, 4, 12)

    # vùng đi được: bờ trên 64, hai bên 24/984, mép dưới theo bờ sông, có bến đá bậc và cầu tre nhô ra sông
    ngoai = [[24, 64], [984, 64]]
    for x in range(984, 23, -8):
        y = bo_song(x)
        if 724 <= x <= 768:
            continue
        ngoai.append([x, y])
        if x == 776:
            ngoai += [[768, bo_song(768)], [768, 548], [724, 548], [724, bo_song(724)]]
    ngoai = [p for p in ngoai]
    # bến đá: bậc đá xuống nước 12 ô
    ngoai2 = []
    for p in ngoai:
        if 426 <= p[0] <= 580 and p[1] > 380:
            continue
        ngoai2.append(p)
        if p[0] == 584:
            ngoai2 += [[580, bo_song(580)], [580, 436], [426, 436], [426, bo_song(426)]]
    ngoai = ngoai2

    nuoc = [
        {"poly": song, "loai": "song"},
        {"poly": muong, "loai": "muong"},
        {"poly": ruong1, "loai": "ruong"},
        {"poly": ruong2, "loai": "ruong"},
        {"poly": ao, "loai": "ao"},
        {"poly": gieng, "loai": "ao"},
    ]

    # ---- nền ----
    nen = Image.new("RGBA", (W, H), rgb("#77C947"))
    g = Ve(ImageDraw.Draw(nen))
    for _ in range(2600):
        x, y = rd.randrange(W0), rd.randrange(H0)
        g.point([(x, y), (x + 1, y), (x, y - 1)], fill=rgb("#60BC29"))
    for _ in range(500):
        x, y = rd.randrange(W0), rd.randrange(H0)
        g.point([(x, y)], fill=rgb("#98D83E"))
    # lối đất chính, sân quán, lối ra bến, lối ven sông, lối lên ruộng
    dat, dat_toi = rgb("#F1B274"), rgb("#E5A14D")
    for x in range(30, 980):
        y0 = 344 + round(8 * math.sin(x / 90))
        g.rectangle([x, y0, x, y0 + 54], fill=dat)
        g.point([(x, y0), (x, y0 + 54)], fill=dat_toi)
    g.rectangle([440, 226, 680, 300], fill=dat)
    g.rectangle([470, 300, 540, 410], fill=dat)
    g.rectangle([100, 186, 290, 260], fill=dat)
    g.rectangle([620, 214, 660, 350], fill=dat)
    for x in range(30, 980):
        g.rectangle([x, 404, x, bo_song(x) - 4], fill=dat)
    for _ in range(700):
        x, y = rd.randrange(W0), rd.randrange(H0)
        if nen.getpixel((sc(x), sc(y))) == dat:
            g.point([(x, y)], fill=dat_toi)
    # nước
    mau_nuoc = {"song": "#3CBBF0", "muong": "#3299C7", "ruong": "#21BDFB", "ao": "#0EA7EA"}
    for n in nuoc:
        g.polygon([tuple(p) for p in n["poly"]], fill=rgb(mau_nuoc[n["loai"]]), outline=rgb("#49A836"))
    # sông: dải sâu giữa dòng, bờ bùn
    for x in range(W0):
        g.rectangle([x, 470 + round(4 * math.sin(x / 50)), x, 530], fill=rgb("#21BDFB"))
        g.point([(x, bo_song(x)), (x, bo_song(x) + 1)], fill=rgb("#B49871"))
    g.rectangle([0, 560, W0, H0], fill=rgb("#17773E"))
    for x in range(0, W0, 12):
        g.ellipse([x - 2, 556, x + 14, 576], fill=rgb("#25986D"), outline=rgb("#0D3920"))
    # lúa trên ruộng
    for r in (ruong1, ruong2):
        for y in range(r[0][1] + 4, r[2][1] - 2, 6):
            for x in range(r[0][0] + 4, r[1][0] - 2, 6):
                g.line([(x, y), (x, y - 3)], fill=rgb("#98D83E"))
                g.point([(x - 1, y - 2), (x + 1, y - 2)], fill=rgb("#5E8727"))
    # gợn nước
    for _ in range(260):
        x, y = rd.randrange(W0), rd.randrange(430, 556)
        g.line([(x, y), (x + rd.randrange(2, 5), y)], fill=rgb("#B2E7F7"))
    for _ in range(14):
        x, y = rd.randrange(345, 410), rd.randrange(136, 166)
        g.line([(x, y), (x + 3, y)], fill=rgb("#B2E7F7"))
    # bến đá bậc
    for i, y in enumerate(range(414, 437, 6)):
        g.rectangle([426, y, 580, y + 5], fill=rgb("#D7D5D4" if i % 2 == 0 else "#CBB799"), outline=rgb("#A1A09B"))
    # cầu tre
    g.rectangle([724, 404, 768, 548], fill=rgb("#A66E3C"), outline=rgb(VIEN))
    for y in range(408, 548, 5):
        g.line([(725, y), (767, y)], fill=rgb("#804F2B"))
    for y in range(420, 548, 32):
        g.rectangle([721, y, 723, y + 6], fill=rgb("#603820"))
        g.rectangle([769, y, 771, y + 6], fill=rgb("#603820"))
    # bờ cây chặn mép trên, hai bên
    g.rectangle([0, 0, W0, 60], fill=rgb("#17773E"))
    g.rectangle([0, 0, 22, H0], fill=rgb("#17773E"))
    g.rectangle([986, 0, W0, H0], fill=rgb("#17773E"))

    tiles = []
    thu = GOC / "asset" / "map"
    thu.mkdir(parents=True, exist_ok=True)
    for cy, y in enumerate(range(0, H, 512)):
        for cx, x in enumerate(range(0, W, 512)):
            w, h = min(512, W - x), min(512, H - y)
            ten = f"nen-{cx}-{cy}.png"
            nen.crop((x, y, x + w, y + h)).save(thu / ten)
            tiles.append({"file": TIEN_TO + "asset/map/" + ten, "x": x, "y": y, "w": w, "h": h})

    # ---- vật ----
    vat_def, sheet = tao_vat()
    sheet.save(thu / "vat.png")
    ghi_json(thu / "vat.json", vat_def)

    vat = [
        {"id": "nha-la", "x": 190, "y": 182, "lat": False},
        {"id": "khoi-bep", "x": 236, "y": 102, "lat": False},
        {"id": "quan-nuoc", "x": 548, "y": 218, "lat": False},
        {"id": "cay-gao", "x": 411, "y": 300, "lat": False},
        {"id": "gieng", "x": 290, "y": 212, "lat": False},
        {"id": "chong-tre", "x": 470, "y": 262, "lat": False},
        {"id": "cong-tre", "x": 966, "y": 330, "lat": False},
        {"id": "thuyen", "x": 640, "y": 500, "lat": False},
        {"id": "thuyen", "x": 160, "y": 492, "lat": True},
    ]
    for x in (500, 520, 580, 600):
        vat.append({"id": "ghe-dau", "x": x, "y": 246, "lat": False})
    for i, x in enumerate(range(40, 980, 56)):
        if 640 < x < 950:
            continue
        vat.append({"id": "bui-tre", "x": x, "y": 74 + (i % 2) * 4, "lat": i % 2 == 1})
    for y in range(110, 420, 60):
        vat.append({"id": "bui-tre", "x": 30, "y": y, "lat": False})
        vat.append({"id": "bui-tre", "x": 980, "y": y, "lat": True})
    for x, y in ((940, 230), (700, 250), (120, 300)):
        vat.append({"id": "cay-chuoi", "x": x, "y": y, "lat": x > 500})
    for x, y in ((300, 470), (520, 520), (860, 470), (380, 160), (720, 200)):
        vat.append({"id": "gon-nuoc", "x": x, "y": y, "lat": False})
    for v in vat:
        v["x"], v["y"] = sc(v["x"]), sc(v["y"])

    du_lieu = {
        "id": "ben-ong-ba", "ten": "Bến Ông Ba", "o": 16,
        "kichThuoc": {"w": W, "h": H},
        "spawn": {"x": sc(504), "y": sc(334), "huong": "xuong"},
        "nen": tiles,
        "vat": vat,
        "diDuoc": [{"ngoai": sc_poly(ngoai), "lo": [sc_poly(p) for p in (ruong1, ruong2, muong, ao)]}],
        "nuoc": [{"poly": sc_poly(n["poly"]), "loai": n["loai"]} for n in nuoc],
        "camCau": [sc_poly(gieng)],
        "npc": [
            {"id": "ong-ba", "x": sc(620), "y": sc(252), "huong": "xuong", "viec": "rot-che"},
            {"id": "tu-luoi", "x": sc(150), "y": sc(362), "huong": "phai", "viec": "va-luoi"},
            {"id": "cu-tam", "x": sc(368), "y": sc(346), "huong": "phai", "viec": "danh-co"},
            {"id": "be-bin", "x": sc(798), "y": sc(130), "huong": "xuong", "viec": "chan-trau"},
        ],
        "conVat": [
            {"loai": "vit", "duong": sc_poly([[80, 470], [420, 480], [700, 470], [900, 500], [700, 520], [300, 510]]), "tocDo": sc(6)},
            {"loai": "ga", "duong": sc_poly([[120, 220], [200, 236], [260, 220], [180, 204]]), "tocDo": sc(8)},
        ],
    }
    ghi_json(GOC / "du-lieu" / "ben-ong-ba.json", du_lieu)


def khoi(w, h, ve):
    a, g = moi(w, h)
    ve(g, w, h)
    return vien_ngoai(a)


def tao_vat():
    hinh = {}  # id -> (danh sách khung ảnh, neo, chan, mo, fps)

    def nha(g, w, h):
        g.rectangle([10, 40, w - 11, h - 2], fill=rgb("#EADBBD"))
        g.rectangle([10, h - 12, w - 11, h - 2], fill=rgb("#CBB799"))
        g.rectangle([64, 56, 86, h - 2], fill=rgb("#804F2B"))
        g.polygon([(1, 46), (30, 6), (w - 31, 6), (w - 2, 46)], fill=rgb("#F0BE59"))
        for x in range(8, w - 8, 6):
            g.line([(x, 44), (x + 4, 12)], fill=rgb("#E7AC1F"))
    hinh["nha-la"] = ([khoi(150, 90, nha)], [75, 89], [-72, -42, 72, 0], True, 0)

    def quan(g, w, h):
        g.rectangle([8, 30, w - 9, h - 2], fill=rgb("#A66E3C"))
        g.rectangle([14, 40, w - 15, 52], fill=rgb("#C68236"))
        g.polygon([(1, 34), (20, 4), (w - 21, 4), (w - 2, 34)], fill=rgb("#F0BE59"))
        g.ellipse([30, 30, 40, 38], fill=rgb("#F6F2E8"))
        g.rectangle([80, 26, 88, 40], fill=rgb("#F7E82A"))
    hinh["quan-nuoc"] = ([khoi(120, 70, quan)], [60, 69], [-58, -26, 58, 0], True, 0)

    def gao(g, w, h):
        g.rectangle([48, 90, 62, h - 1], fill=rgb("#804F2B"))
        g.rectangle([48, 90, 52, h - 1], fill=rgb("#A66E3C"))
        g.ellipse([2, 4, w - 3, 104], fill=rgb("#D94935"))
        g.ellipse([14, 10, w - 20, 70], fill=rgb("#E63A22"))
        rd = random.Random(3)
        for _ in range(60):
            x, y = rd.randrange(14, w - 14), rd.randrange(14, 96)
            g.point([(x, y), (x + 1, y)], fill=rgb("#F66335"))
        for _ in range(30):
            x, y = rd.randrange(14, w - 14), rd.randrange(40, 100)
            g.point([(x, y)], fill=rgb("#AD2E21"))
    hinh["cay-gao"] = ([khoi(110, 150, gao)], [55, 149], [-8, -5, 8, 0], True, 0)

    def tre(g, w, h):
        g.ellipse([2, 4, w - 3, h - 16], fill=rgb("#309533"))
        g.ellipse([10, 8, w - 18, h - 36], fill=rgb("#49A836"))
        for x in (24, 32, 40):
            g.line([(x, h - 1), (x, h - 24)], fill=rgb("#5E8727"))
    hinh["bui-tre"] = ([khoi(64, 80, tre)], [32, 79], [-26, -10, 26, 0], True, 0)

    def chuoi(g, w, h):
        g.rectangle([22, 30, 27, h - 1], fill=rgb("#5E8727"))
        g.polygon([(24, 32), (0, 20), (10, 6), (24, 26)], fill=rgb("#81D327"))
        g.polygon([(25, 32), (w - 1, 22), (w - 12, 4), (25, 24)], fill=rgb("#60BC29"))
        g.polygon([(24, 30), (18, 0), (30, 0)], fill=rgb("#98D83E"))
    hinh["cay-chuoi"] = ([khoi(50, 70, chuoi)], [25, 69], [-4, -3, 4, 0], True, 0)

    def gieng(g, w, h):
        g.rectangle([1, 2, w - 2, h - 2], fill=rgb("#D7D5D4"))
        g.rectangle([4, 4, w - 5, h - 7], fill=rgb("#135378"))
        g.rectangle([1, h - 5, w - 2, h - 2], fill=rgb("#A1A09B"))
    hinh["gieng"] = ([khoi(20, 16, gieng)], [10, 15], [-10, -13, 10, 0], False, 0)

    def chong(g, w, h):
        g.rectangle([1, 4, w - 2, 12], fill=rgb("#F0BE59"))
        g.rectangle([1, 12, w - 2, 14], fill=rgb("#C68236"))
        for x in (3, w - 5):
            g.rectangle([x, 14, x + 1, h - 1], fill=rgb("#804F2B"))
    hinh["chong-tre"] = ([khoi(40, 20, chong)], [20, 19], [-20, -8, 20, 0], False, 0)

    def ghe(g, w, h):
        g.rectangle([1, 2, w - 2, 4], fill=rgb("#E63A22"))
        g.rectangle([2, 5, 3, h - 1], fill=rgb("#AD2E21"))
        g.rectangle([w - 4, 5, w - 3, h - 1], fill=rgb("#AD2E21"))
    hinh["ghe-dau"] = ([khoi(10, 10, ghe)], [5, 9], [-4, -3, 4, 0], False, 0)

    def cong(g, w, h):
        g.rectangle([2, 14, 6, h - 1], fill=rgb("#A66E3C"))
        g.rectangle([w - 7, 14, w - 3, h - 1], fill=rgb("#A66E3C"))
        g.polygon([(0, 18), (8, 2), (w - 9, 2), (w - 1, 18)], fill=rgb("#F0BE59"))
        g.rectangle([10, 24, w - 11, 32], fill=rgb("#EADBBD"))
    hinh["cong-tre"] = ([khoi(40, 70, cong)], [20, 69], [-20, -4, -12, 0], True, 0)

    def thuyen(g, w, h):
        g.polygon([(0, 12), (w - 1, 12), (w - 12, h - 2), (12, h - 2)], fill=rgb("#804F2B"))
        g.rectangle([8, 12, w - 9, 15], fill=rgb("#A66E3C"))
        g.ellipse([30, 0, 70, 20], fill=rgb("#F0BE59"))
    hinh["thuyen"] = ([khoi(100, 30, thuyen)], [50, 29], [-48, -18, 48, 0], True, 0)

    khoi_k = []
    for i in range(3):
        a, g = moi(12, 24)
        for j, y in enumerate((18, 11, 4)):
            x = 3 + ((i + j) % 2) * 3
            g.ellipse([x, y - (i * 2) % 4, x + 5, y + 4 - (i * 2) % 4], fill=rgb("#D7D5D4" if j else "#A1A09B"))
        khoi_k.append(a)
    hinh["khoi-bep"] = (khoi_k, [6, 23], None, False, 4)

    gon = []
    for i in range(3):
        a, g = moi(14, 5)
        g.line([(2 - i // 2, 2), (5 + i, 2)], fill=rgb("#F6F2E8"))
        g.line([(8, 1 + (i % 2) * 2), (11 - (i % 2), 1 + (i % 2) * 2)], fill=rgb("#B2E7F7"))
        gon.append(a)
    hinh["gon-nuoc"] = (gon, [7, 4], None, False, 3)

    vit = []
    for i in range(2):
        a, g = moi(14, 11)
        g.ellipse([3, 4, 12, 9], fill=rgb("#F6F2E8"))
        g.ellipse([1, 1 + i, 5, 5 + i], fill=rgb("#F6F2E8"))
        g.point([(0, 3 + i)], fill=rgb("#F0C254"))
        g.point([(2, 2 + i)], fill=rgb(VIEN))
        vit.append(vien_ngoai(a))
    hinh["vit"] = (vit, [7, 10], None, False, 3)

    ga = []
    for i in range(2):
        a, g = moi(11, 11)
        g.ellipse([3, 3, 9, 8], fill=rgb("#C68236"))
        g.ellipse([1, 1, 4, 4], fill=rgb("#C68236"))
        g.point([(2, 0)], fill=rgb("#E63A22"))
        g.line([(5, 9), (5 - i, 10)], fill=rgb("#F0C254"))
        g.line([(7, 9), (7 + i, 10)], fill=rgb("#F0C254"))
        ga.append(vien_ngoai(a))
    hinh["ga"] = (ga, [6, 10], None, False, 6)

    # xếp vào 1 sheet theo hàng
    x = y = cao_hang = 0
    rong_sheet = 512
    dat = {}
    for id_, (khung, neo, chan, mo, fps) in hinh.items():
        ds = []
        for k in khung:
            if x + k.width > rong_sheet:
                x, y, cao_hang = 0, y + cao_hang + 1, 0
            ds.append((x, y, k))
            x += k.width + 1
            cao_hang = max(cao_hang, k.height)
        dat[id_] = (ds, neo, chan, mo, fps)
    sheet = Image.new("RGBA", (rong_sheet, y + cao_hang + 1), (0, 0, 0, 0))
    vat_def = {}
    for id_, (ds, neo, chan, mo, fps) in dat.items():
        for (px, py, k) in ds:
            sheet.paste(k, (px, py))
        vat_def[id_] = {
            "file": TIEN_TO + "asset/map/vat.png",
            "khung": [[px, py, k.width, k.height] for (px, py, k) in ds],
            "fps": fps, "neo": [sc(v) for v in neo], "chan": [sc(v) for v in chan] if chan else None, "mo": mo,
        }
    return vat_def, sheet


# ---------------------------------------------------------------- nhân vật
O_W, O_H = 48, 56  # đơn vị cũ; ở lưới mới là 72x84
NEO = [24, 54]
NEO_DAU = [16, 30]  # neo (cổ) của ảnh đầu 32x32 đơn vị cũ
HUONG = ["xuong", "trai", "len"]
TU_THE = {"dung": (2, 2), "di": (4, 8), "quang": (3, 8), "cho": (2, 2), "can": (2, 8), "keo": (2, 6), "gioCa": (2, 3)}
AO = ["#3CBBF0", "#0EA7EA", "#0770B1"]
QUAN = ["#69675D", "#44473A"]
DEP = ["#E5A14D", "#C68236"]
DA = "#F7A95C"
DA_TOI = "#F1B274"
CAN = "#A66E3C"


def ve_than(huong, tu_the, k, kieu_dau="nam", mau=None):
    """Một khung thân (đầu liền thân), ở lưới mới. mau: thay màu áo, quần (dict màu cũ -> mới) cho NPC."""
    a, g = moi(O_W, O_H)
    cx = 24
    buoc = [0, -1, 0, 1][k % 4] if tu_the == "di" else 0
    nhun = 1 if (tu_the == "dung" and k == 1) or (tu_the == "cho" and k == 1) else 0
    dau = [cx, 37 + nhun]
    ngon = None
    tay_ca = None

    # chân
    if huong == "trai":
        chan = [(cx - 2 + buoc * 2, 44, cx + 1 + buoc * 2), (cx - 1 - buoc * 2, 44, cx + 2 - buoc * 2)]
    else:
        chan = [(cx - 5, 44 - max(0, buoc), cx - 2), (cx + 2, 44 - max(0, -buoc), cx + 5)]
    for (x0, y0, x1) in chan:
        g.rectangle([x0, y0, x1, 51], fill=rgb(QUAN[0]))
        g.rectangle([x1, y0, x1, 51], fill=rgb(QUAN[1]))
        g.rectangle([x0, 52, x1, 53], fill=rgb(DEP[0]))
        g.rectangle([x0, 53, x1, 53], fill=rgb(DEP[1]))
    # thân áo
    y_ao = 34 + nhun
    g.rectangle([cx - 6, y_ao, cx + 6, 44], fill=rgb(AO[1]))
    g.rectangle([cx - 6, y_ao, cx + 6, y_ao + 2], fill=rgb(AO[0]))
    g.rectangle([cx - 6, 42, cx + 6, 44], fill=rgb(AO[2]))
    # tay và cần
    if tu_the == "gioCa":
        len_ = k % 2
        for x in (cx - 8, cx + 6):
            g.rectangle([x, 22 - len_, x + 2, y_ao + 3], fill=rgb(DA))
        tay_ca = [cx, 18 - len_]
    else:
        lac = buoc if tu_the == "di" else 0
        if huong != "trai":
            g.rectangle([cx - 9, y_ao + 1 + lac, cx - 7, y_ao + 8 + lac], fill=rgb(DA))
            g.rectangle([cx + 7, y_ao + 1 - lac, cx + 9, y_ao + 8 - lac], fill=rgb(DA))
        else:
            g.rectangle([cx - 1, y_ao + 2, cx + 1, y_ao + 9], fill=rgb(DA_TOI))
    if tu_the in ("quang", "cho", "can", "keo"):
        if huong == "xuong":
            tay = (cx + 8, y_ao + 7)
            ngon_ds = {"quang": [(cx + 14, 2), (cx + 22, 18), (cx + 22, 50)], "cho": [(cx + 22, 50)], "can": [(cx + 21, 53), (cx + 23, 52)], "keo": [(cx + 18, 30), (cx + 20, 26)]}
        elif huong == "trai":
            tay = (cx - 3, y_ao + 6)
            ngon_ds = {"quang": [(cx + 18, 4), (cx, 0), (cx - 23, 30)], "cho": [(cx - 23, 30)], "can": [(cx - 23, 36), (cx - 22, 34)], "keo": [(cx - 14, 14), (cx - 12, 12)]}
        else:
            tay = (cx + 8, y_ao + 4)
            ngon_ds = {"quang": [(cx + 10, 54), (cx + 20, 30), (cx + 16, 0)], "cho": [(cx + 16, 0)], "can": [(cx + 18, 4), (cx + 17, 3)], "keo": [(cx + 22, 18), (cx + 23, 16)]}
        ds = ngon_ds[tu_the]
        ngon = ds[min(k, len(ds) - 1)]
        g.line([tay, ngon], fill=rgb(CAN))
        g.rectangle([tay[0] - 1, tay[1] - 1, tay[0] + 1, tay[1] + 1], fill=rgb(DA))
        ngon = [ngon[0], ngon[1]]
    a = vien_ngoai(a)
    if mau:
        p = np.array(a)
        for cu, moi_ in mau.items():
            p[(p[:, :, :4] == rgb(cu)).all(axis=2)] = rgb(moi_)
        a = Image.fromarray(p)
    # đầu liền thân: dán đầu (đã có viền) tại điểm dau
    dau_anh = ve_dau(kieu_dau, huong)
    a.alpha_composite(dau_anh, (sc(dau[0]) - sc(NEO_DAU[0]), sc(dau[1]) - sc(NEO_DAU[1])))
    s = lambda p: [sc(p[0]), sc(p[1])] if p else None  # noqa: E731
    return a, s(dau), s(ngon), s(tay_ca)


def ve_dau(kieu, huong):
    a, g = moi(32, 32)
    toc = {"nam": ("#382517", "#603820"), "nu": ("#382517", "#603820"), "ong-ba": ("#D7D5D4", "#A1A09B")}[kieu]
    g.ellipse([6, 11, 26, 30], fill=rgb(DA))
    if huong == "len":
        g.ellipse([6, 9, 26, 30], fill=rgb(toc[0]))
        g.ellipse([9, 11, 23, 20], fill=rgb(toc[1]))
    else:
        g.ellipse([6, 8, 26, 20], fill=rgb(toc[0]))
        g.ellipse([10, 9, 20, 13], fill=rgb(toc[1]))
        if huong == "xuong":
            g.rectangle([11, 21, 11, 23], fill=rgb(VIEN))
            g.rectangle([20, 21, 20, 23], fill=rgb(VIEN))
            g.point([(9, 25), (22, 25)], fill=rgb("#F586BA"))
            g.line([(15, 26), (16, 26)], fill=rgb(VIEN))
        else:
            g.rectangle([18, 12, 26, 19], fill=(0, 0, 0, 0))
            g.ellipse([6, 8, 22, 19], fill=rgb(toc[0]))
            g.rectangle([9, 21, 9, 23], fill=rgb(VIEN))
            g.point([(8, 25)], fill=rgb("#F586BA"))
    if kieu == "nu":
        if huong != "trai":
            g.rectangle([5, 14, 7, 28], fill=rgb(toc[0]))
            g.rectangle([25, 14, 27, 28], fill=rgb(toc[0]))
        else:
            g.rectangle([20, 12, 26, 28], fill=rgb(toc[0]))
        if huong == "len":
            g.ellipse([12, 4, 20, 10], fill=rgb(toc[0]))
    if kieu == "ong-ba" and huong != "len":
        x0 = 10 if huong == "xuong" else 6
        g.polygon([(x0, 27), (x0 + 12, 27), (x0 + 6, 31)], fill=rgb("#F6F2E8"))
    return vien_ngoai(a)


def ve_non(huong):
    a, g = moi(40, 24)
    g.polygon([(2, 18), (20, 2), (37, 18)], fill=rgb("#F0BE59"))
    g.line([(4, 18), (36, 18)], fill=rgb("#E7AC1F"))
    g.line([(20, 3), (20, 17)], fill=rgb("#F9D78A"))
    return vien_ngoai(a)


def tao_nhan_vat():
    thu = GOC / "asset" / "nhan-vat"
    thu.mkdir(parents=True, exist_ok=True)
    for f in thu.glob("*.png"):
        f.unlink()
    ow, oh = sc(O_W), sc(O_H)
    # hướng xuống đủ 7 tư thế; trái, lên chỉ có đứng, đi (bộ chạy lấy tư thế thiếu của hướng xuống, không lật)
    bang = [(h, tt) for h in HUONG for tt in TU_THE if h == "xuong" or tt in ("dung", "di")]
    so_cot = max(n for n, _ in TU_THE.values())
    than = Image.new("RGBA", (ow * so_cot, oh * len(bang)), (0, 0, 0, 0))
    huong_def = {h: {} for h in HUONG}
    for r, (h, tt) in enumerate(bang):
        n, fps = TU_THE[tt]
        ds = []
        for c in range(n):
            a, dau, ngon, tay_ca = ve_than(h, tt, c)
            than.paste(a, (c * ow, r * oh))
            ds.append({"c": c, "r": r, "dau": dau, "ngonCan": ngon, "tayCa": tay_ca})
        huong_def[h][tt] = {"fps": fps, "khung": ds}
    than.save(thu / "than.png")

    # NPC Ông Ba: bộ khung riêng, chỉ có đứng hướng xuống, áo bà ba nâu, quần đen
    doi = dict(zip(AO, ["#C68236", "#A66E3C", "#804F2B"])) | dict(zip(QUAN, ["#44473A", "#382517"]))
    ong_ba = Image.new("RGBA", (ow * 2, oh), (0, 0, 0, 0))
    ds = []
    for c in range(2):
        a, dau, _, _ = ve_than("xuong", "dung", c, "ong-ba", doi)
        ong_ba.paste(a, (c * ow, 0))
        ds.append({"c": c, "r": 0, "dau": dau, "ngonCan": None, "tayCa": None})
    ong_ba.save(thu / "than-ong-ba.png")

    non = Image.new("RGBA", (sc(40) * 3, sc(24)), (0, 0, 0, 0))
    for i, h in enumerate(HUONG):
        non.paste(ve_non(h), (i * sc(40), 0))
    non.save(thu / "non-la.png")
    # nón: neo đặt đúng điểm dau (cổ) của khung, vành nón trên trán
    non_def = {"file": TIEN_TO + "asset/nhan-vat/non-la.png", "o": [sc(40), sc(24)], "neo": [sc(20), sc(30)], "huong": {"xuong": [0, 0], "trai": [1, 0], "len": [2, 0]}}

    du_lieu = {
        "o": [ow, oh], "neo": [sc(NEO[0]), sc(NEO[1])],
        "dauLienThan": True,
        "than": {"file": TIEN_TO + "asset/nhan-vat/than.png"},
        "huong": huong_def,
        "non": {"non-la": non_def},
        "npc": {
            "ong-ba": {"file": TIEN_TO + "asset/nhan-vat/than-ong-ba.png", "o": [ow, oh], "neo": [sc(NEO[0]), sc(NEO[1])], "dauLienThan": True,
                       "non": "non-la", "huong": {"xuong": {"dung": {"fps": 2, "khung": ds}}}},
        },
    }
    ghi_json(GOC / "du-lieu" / "nhan-vat.json", du_lieu)


# ---------------------------------------------------------------- cá
CA = [
    # id, tên, cm, nước, độ hiếm, giá, rộng, cao, màu thân, màu bụng, rác?
    ("ca-ro-dong", "Cá Rô Đồng", [8, 22], ["muong", "ao", "ruong", "song"], "thuong", 40, 16, 8, "#5E8727", "#C8E751", False),
    ("ca-bay-mau", "Cá Bảy Màu", [2, 5], ["ao", "muong"], "thuong", 30, 12, 6, "#F14E95", "#21BDFB", False),
    ("ca-long-tong", "Cá Lòng Tong", [4, 9], ["song"], "thuong", 30, 14, 5, "#A1A09B", "#F6F2E8", False),
    ("ca-lim-kim", "Cá Lìm Kìm", [10, 25], ["song", "sau"], "kha", 90, 22, 5, "#3299C7", "#B2E7F7", False),
    ("ca-me-vinh", "Cá Mè Vinh", [15, 35], ["song", "sau"], "kha", 110, 20, 10, "#D7D5D4", "#F0C254", False),
    ("ca-lia-thia", "Cá Lia Thia", [3, 7], ["ruong", "muong"], "hiem", 260, 14, 8, "#E63A22", "#0770B1", False),
    ("ca-loc", "Cá Lóc", [25, 70], ["ao", "ruong"], "kha", 150, 24, 8, "#44473A", "#CBB799", False),
    ("ca-tre-trau", "Cá Trê Trâu", [20, 45], ["ao", "muong"], "hiem", 280, 22, 8, "#382517", "#B49871", False),
    ("ca-chep", "Cá Chép", [20, 60], ["ao", "song", "sau"], "kha", 120, 20, 10, "#E7AC1F", "#F9D78A", False),
    ("oc-buou-vang", "Ốc Bươu Vàng", [3, 8], ["ruong"], "thuong", 20, 10, 9, "#E7AC1F", "#804F2B", False),
    ("ech-ca-si", "Ếch Ca Sĩ", [8, 15], ["ruong", "ao"], "quy", 600, 14, 10, "#49A836", "#C8E751", False),
    ("kraken-con", "Kraken Con Chưa Cai Sữa", [40, 90], ["song", "sau"], "huyen-thoai", 2000, 22, 14, "#B253D6", "#F6AEE9", False),
    ("dep-to-ong", "Dép Tổ Ong", None, ["song", "sau", "ao", "muong", "ruong"], "rac", 2, 14, 6, "#F6F2E8", "#D7D5D4", True),
    ("lon-mop", "Lon Móp", None, ["song", "sau", "ao", "muong", "ruong"], "rac", 2, 9, 12, "#D94935", "#D7D5D4", True),
]


def ve_ca(rong, cao, than, bung, rac):
    a, g = moi(rong + 2, cao + 2)
    if rac:
        g.rectangle([1, 1, rong, cao], fill=rgb(than))
        g.rectangle([1, cao // 2, rong, cao], fill=rgb(bung))
    else:
        g.ellipse([1, 1, rong - 3, cao], fill=rgb(than))
        g.ellipse([3, cao // 2 + 1, rong - 5, cao], fill=rgb(bung))
        g.polygon([(rong - 5, cao // 2 + 1), (rong, 1), (rong, cao)], fill=rgb(than))
        g.point([(4, cao // 2 - 1)], fill=rgb(VIEN_CA))
    return vien_ngoai(a, VIEN_CA)


def tao_ca():
    thu = GOC / "asset" / "ca"
    thu.mkdir(parents=True, exist_ok=True)
    du_lieu = {}
    for (id_, ten, cm, nuoc, hiem, gia, w, h, than, bung, rac) in CA:
        a = ve_ca(w, h, than, bung, rac)
        a.save(thu / f"{id_}.png")
        du_lieu[id_] = {"file": TIEN_TO + f"asset/ca/{id_}.png", "neo": [a.width // 2, a.height // 2], "ten": ten, "cm": cm,
                        "map": "ben-ong-ba", "nuoc": nuoc, "hiem": hiem, "gia": gia}
    ghi_json(GOC / "du-lieu" / "ca.json", du_lieu)


if __name__ == "__main__":
    tao_map()
    tao_nhan_vat()
    tao_ca()
    print("xong", GOC)
