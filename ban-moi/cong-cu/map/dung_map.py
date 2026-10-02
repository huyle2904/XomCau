"""Dựng map Bến Ông Ba ở lưới 960x540 (1 ô = 1 pixel nghệ thuật, người cao khoảng 57 ô, map 1504x864 ô).

Bố cục là map 640x360 cũ nhân 1,5, chỉnh lại quanh quán nước và cây gạo cho vừa cỡ vật mới.
Lượt làm thoáng (cho 20-30 người): bớt cây và đồ nhỏ, giảm chi tiết nền một nửa, sân rộng trước quán, lối chính không vật chặn.
Cách vẽ theo khung mẫu đã duyệt (xem/map-mau-x2.png): nền vẽ thẳng trên lưới bằng code, bến đá 4 bậc, cỏ có bụi, hoa, đốm.

Đầu ra:
- asset/map/nen-<cột>-<hàng>.png: nền cắt mảnh tối đa 512 ô.
- du-lieu/ben-ong-ba.json: theo ban-moi/README.md mục 4.
- xem/map-toan-canh.png (x1), xem/map-goc-x2.png (khung 960x540 quanh quán nước, x2), xem/map-va-cham.png (soi dữ liệu, x1).
Chạy sau dung_vat.py: python dung_map.py
"""
import json
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from chung import ASSET, DU_LIEU, XEM, M

W, H = 1504, 864
O = 16
HAT = 20261001  # hạt ngẫu nhiên cố định

# nhãn nền
CO, DAT, SONG, MUONG, RUONG, VUNG, DA, TRE, VAN, VUON, BUI = range(11)
DI_DUOC = (CO, DAT, DA, TRE, VAN)


def mau(h):
    return M(h)


# ---------------------------------------------------------------- hình dạng (ô)
def bo_song(x):
    """Mép bờ bắc của sông (y nhỏ nhất của nước) tại cột x."""
    return 630 + round(4.5 * math.sin(x / 34.5) + 3 * math.sin(x / 14.55 + 1))


def bo_xa(x):
    return 834 + round(3 * math.sin(x / 25.5))


DUONG = [  # (các điểm, rộng); lối chính chạy qua sân, cách mặt quán một dải 50 ô để ghế, chõng không lấn lối
    ([(1520, 388), (1350, 391), (1200, 402), (1080, 440), (960, 476), (860, 484), (760, 472), (660, 440), (560, 385), (450, 345)], 96),
    ([(804, 480), (804, 612)], 86),    # xuống bến đá
    ([(240, 360), (240, 600)], 84),    # xuống chòi lưới
    ([(1180, 400), (1180, 612)], 84),  # xuống cầu tre
]
SAN = [  # sân đất hình elip (tâm x, tâm y, bán kính x, bán kính y)
    (306, 339, 183, 45),   # sân phơi trước nhà Ông Ba
    (880, 410, 200, 42),   # dải ngồi ngay trước quán nước (ghế đẩu, chõng)
    (860, 520, 250, 95),   # sân rộng trước quán và quanh spawn, để trống cho người đứng, đi lại
    (258, 560, 117, 45),   # sân chòi lưới
]
BEN_DA = (705, 603, 903, 672)
CAU_TRE = [(1154, 606, 1206, 750), (1130, 750, 1230, 786)]  # thân rộng 52 ô, đầu chữ T 100 ô
VAN_O = [(422, 618, 472, 699), (1322, 618, 1372, 699)]       # ván xuống xuồng rộng 50 ô
XUONG = [(447, 687), (1347, 687)]  # (x giữa, y đỉnh khung) của 2 xuồng neo
RUONG_O = [(x0, y0, x1, y1) for x0, x1 in ((1080, 1156), (1168, 1244), (1256, 1332), (1344, 1420))
           for y0, y1 in ((138, 205), (217, 285))]
MUONG_O = (1060, 297, 1420, 321)
VUON_O = (520, 150, 640, 245)
VUNG_O = (1356, 480, 1437, 519)  # vũng trâu (elip)
CONG = (1440, 345, 1504, 440)  # khe cổng cao 95 ô (lối chính rộng ít nhất 90 ô tới tận cổng)
GIOI_HAN = dict(tren=141, trai=78, phai=1431)  # vùng đi được nằm trong lũy tre, bụi tre hai bên
SAN_QUAN = (860, 500, 250, 115)  # vùng đo sân trống trước quán nước và quanh spawn (elip)
KHUNG_GOC = (330, 180)  # khung 960x540 quanh quán nước cho ảnh duyệt
# Mật độ chi tiết nền (túm cỏ mỗi ô 16x16, xác suất cụm hoa, số ô cỏ cho một đốm, xác suất bụi cỏ, số ô cỏ cho một hoa lẻ,
# số ô đất cho một hạt sỏi, số gạch gợn trên sông, số đốm bèo trên mương, khoảng cách hai khóm cỏ lau ven sông)
# Lượt làm thoáng giảm khoảng một nửa (bản trước: tum=(2, 6), cum_hoa=0.7, dom=260, bui_co=0.2, hoa_le=420, soi=30, gon_song=600,
# beo=110, co_lau=(13, 24)); giữ 3 tông cỏ và vệt lá như cũ.
CHI_TIET = dict(tum=(1, 4), cum_hoa=0.35, dom=470, bui_co=0.12, hoa_le=620, soi=80, gon_song=320, beo=60, co_lau=(26, 46))


def lam_mo(h, w, buoc, hat):
    r = np.random.default_rng(hat).random((h // buoc + 3, w // buoc + 3)).astype(np.float32)
    im = Image.fromarray(r).resize(((w // buoc + 3) * buoc, (h // buoc + 3) * buoc), Image.BICUBIC)
    a = np.array(im)[:h, :w]
    return (a - a.min()) / (a.max() - a.min() + 1e-9)


def hinh_ben():
    """Hình bến đá: y -> (x trái, x phải, loại, số bậc, hàng trong bậc). Sân 16 hàng, rồi 4 bậc mỗi bậc 10 hàng, rộng thêm 6 ô mỗi bên."""
    x0, y0, x1, y1 = BEN_DA
    out = {}
    for k in range(16):
        out[y0 + k] = (x0 + 24, x1 - 24, "san", 0, k)
    for b in range(4):
        for ky in range(10):
            out[y0 + 16 + b * 10 + ky] = (x0 + 24 - 6 * (b + 1), x1 - 24 + 6 * (b + 1), "bac", b, ky)
    return out


def ve_nhan():
    lab = np.full((H, W), CO, np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    yb = np.array([bo_song(x) for x in range(W)])
    yf = np.array([bo_xa(x) for x in range(W)])
    lab[(yy >= yb[None, :]) & (yy < yf[None, :])] = SONG
    lab[yy >= yf[None, :]] = BUI
    # lối đất, sân: khoảng cách có dấu cộng nhiễu cho mép mềm
    m = np.zeros((H, W), np.uint8)
    for ds, r in DUONG:
        cv2.polylines(m, [np.array(ds, np.int32)], False, 255, r, lineType=cv2.LINE_8)
        for x, y in ds:
            cv2.circle(m, (x, y), r // 2, 255, -1)
    for cx, cy, rx, ry in SAN:
        cv2.ellipse(m, (cx, cy), (rx, ry), 0, 0, 360, 255, -1)
    d_in = cv2.distanceTransform((m > 0).astype(np.uint8), cv2.DIST_L2, 5)
    d_out = cv2.distanceTransform((m == 0).astype(np.uint8), cv2.DIST_L2, 5)
    sd = d_in - d_out
    n = lam_mo(H, W, 9, HAT + 1)
    dat = (sd + (n - 0.5) * 7) > 0
    lab[dat & (lab == CO)] = DAT
    for x0, y0, x1, y1 in RUONG_O:
        lab[y0:y1 + 1, x0:x1 + 1] = RUONG
    # bờ ruộng: lối đất mòn giữa bờ cỏ
    for xc in (1162, 1250, 1338):
        lab[138:286, xc - 1:xc + 2] = DAT
    lab[210:213, 1080:1421] = DAT
    x0, y0, x1, y1 = MUONG_O
    lab[y0:y1 + 1, x0:x1 + 1] = MUONG
    x0, y0, x1, y1 = VUON_O
    lab[y0:y1 + 1, x0:x1 + 1] = VUON
    vm = np.zeros((H, W), np.uint8)
    x0, y0, x1, y1 = VUNG_O
    cv2.ellipse(vm, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 1, -1)
    lab[vm > 0] = VUNG
    hb = hinh_ben()
    for y, (xa, xb, *_r) in hb.items():
        lab[y, xa:xb + 1] = DA
    for x0, y0, x1, y1 in CAU_TRE:
        lab[y0:y1 + 1, x0:x1 + 1] = TRE
    for x0, y0, x1, y1 in VAN_O:
        lab[y0:y1 + 1, x0:x1 + 1] = VAN
    # làm sạch pixel lẻ ở mép cỏ - đất
    for _ in range(2):
        cd = (lab == CO) | (lab == DAT)
        p = np.pad(lab == DAT, 1)
        dem = sum(np.roll(np.roll(p, dy, 0), dx, 1)[1:-1, 1:-1].astype(int) for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        lab[cd & (dem >= 6)] = DAT
        lab[cd & (dem <= 3)] = CO
    return lab


def mat_na_sau(lab):
    """Nước sâu: phần sông cách bờ bắc (và cầu, bến) quá 72 ô; bờ xa coi như nước để vùng sâu chạm bờ xa, không thành đảo."""
    nuoc = np.isin(lab, (SONG, BUI)).astype(np.uint8)
    dist = cv2.distanceTransform(nuoc, cv2.DIST_L2, 5)
    sau = ((lab == SONG) & (dist > 72)).astype(np.uint8)
    sau = cv2.morphologyEx(sau, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    return sau > 0


# ---------------------------------------------------------------- vẽ nền
class Nen:
    def __init__(s, lab):
        s.lab = lab
        s.rgb = np.zeros((H, W, 3), np.uint8)
        s.rng = np.random.default_rng(HAT)
        s.dem = {}  # đếm chi tiết nền đã vẽ, để báo cáo

    def dem_them(s, ten, k=1):
        s.dem[ten] = s.dem.get(ten, 0) + k

    def la(s, y, x, *nhan):
        return 0 <= y < H and 0 <= x < W and s.lab[y, x] in nhan

    def dat(s, x, y, h, *chi_tren):
        if 0 <= y < H and 0 <= x < W and (not chi_tren or s.lab[y, x] in chi_tren):
            s.rgb[y, x] = mau(h)

    def co(s):
        n1 = lam_mo(H, W, 40, HAT + 2)
        n2 = lam_mo(H, W, 13, HAT + 3)
        g = s.lab == CO
        s.rgb[g] = mau("#77C947")
        s.rgb[g & (n1 > 0.82)] = mau("#81D327")
        s.rgb[g & (n1 < 0.2)] = mau("#60BC29")
        yy, xx = np.mgrid[0:H, 0:W]
        ria = (yy < 140) | (xx < 80) | ((xx > 1432) & ~((yy > CONG[1]) & (yy < CONG[3])))
        s.rgb[g & ria] = mau("#60BC29")
        s.rgb[g & ria & (n2 > 0.62)] = mau("#49A836")
        # vệt lá cỏ 2 ô (sẫm dưới, sáng trên)
        r = s.rng.random((H, W))
        vet = g & (r < 0.03)
        vet[0] = False
        ys, xs = np.where(vet)
        for y, x in zip(ys, xs):
            if s.lab[y - 1, x] == CO:
                toi = tuple(s.rgb[y, x]) == tuple(mau("#60BC29"))
                s.rgb[y, x] = mau("#49A836" if toi else "#60BC29")
                s.rgb[y - 1, x] = mau("#77C947" if toi else "#98D83E")
        # túm cỏ, cụm hoa theo ô 16x16
        tum = [
            [(1, 0, "#98D83E"), (0, 1, "#49A836"), (2, 1, "#49A836"), (1, 1, "#60BC29")],
            [(0, 0, "#98D83E"), (0, 1, "#49A836")],
            [(0, 0, "#49A836"), (2, 0, "#49A836"), (1, 1, "#49A836"), (1, 0, "#98D83E")],
            [(1, 0, "#ACE223"), (0, 1, "#60BC29"), (1, 1, "#49A836"), (2, 1, "#60BC29"), (3, 0, "#98D83E"), (3, 1, "#49A836")],
        ]
        for ty in range(0, H, O):
            for tx in range(0, W, O):
                for _ in range(s.rng.integers(*CHI_TIET["tum"])):
                    x, y = tx + s.rng.integers(0, O - 3), ty + s.rng.integers(0, O - 2)
                    if s.lab[min(y + 1, H - 1), x] != CO:
                        continue
                    for dx, dy, h in tum[s.rng.integers(0, len(tum))]:
                        s.dat(x + dx, y + dy, h, CO)
                    s.dem_them("túm cỏ")
                if n2[min(ty + 8, H - 1), min(tx + 8, W - 1)] > 0.66 and s.rng.random() < CHI_TIET["cum_hoa"]:
                    x, y = tx + s.rng.integers(1, O - 2), ty + s.rng.integers(1, O - 2)
                    canh, tam = [("#F6F2E8", "#F7E82A"), ("#F586BA", "#F9D78A"), ("#F7E82A", "#E7AC1F")][s.rng.integers(0, 3)]
                    if all(s.la(y + dy, x + dx, CO) for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]):
                        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                            s.dat(x + dx, y + dy, canh)
                        s.dat(x, y, tam)
                        s.dat(x, y + 2, "#49A836", CO)
                        s.dem_them("cụm hoa")
        r = np.random.default_rng(HAT + 101)
        # đốm sáng, đốm tối 3-5 ô
        for _ in range(int(g.sum() / CHI_TIET["dom"])):
            y, x = int(r.integers(1, H - 3)), int(r.integers(1, W - 3))
            if not g[y, x]:
                continue
            s.dem_them("đốm sáng tối")
            sang = r.random() < 0.5
            for dy, dx in [(0, 0), (0, 1), (1, 0), (1, 1), (0, 2)][: int(r.integers(3, 6))]:
                s.dat(x + dx, y + dy, "#81D327" if sang else "#60BC29", CO)
        # bụi cỏ nhỏ: khóm lá tròn, chân sẫm, ngọn sáng, có khi có hoa
        for ty in range(0, H, 16):
            for tx in range(0, W, 16):
                if r.random() > CHI_TIET["bui_co"]:
                    continue
                cx, cy = tx + int(r.integers(3, 13)), ty + int(r.integers(4, 13))
                rr = int(r.integers(3, 6))
                o_dat = [(cx + dx, cy + dy) for dy in range(-rr, 2) for dx in range(-rr, rr + 1)
                         if dx * dx / (rr * rr) + dy * dy / (rr * rr * 0.6) <= 1]
                if not all(0 <= x < W and 0 <= y < H and s.lab[y, x] == CO for x, y in o_dat):
                    continue
                s.dem_them("bụi cỏ nhỏ")
                for x, y in o_dat:
                    d = y - cy
                    h = "#309533" if d >= 0 else ("#49A836" if d >= -rr // 2 else "#60BC29")
                    if (x + y) % 3 == 0 and d < -1:
                        h = "#98D83E"
                    s.dat(x, y, h)
                for x, y in o_dat:
                    if (x, y + 1) not in o_dat:
                        s.dat(x, y + 1, "#247920", CO)
                if r.random() < 0.35:
                    hx, hy = cx + int(r.integers(-rr + 1, rr)), cy - int(r.integers(1, rr))
                    s.dat(hx, hy, ["#F6F2E8", "#F586BA", "#F7E82A"][int(r.integers(0, 3))])
        # hoa lẻ 1 ô
        for _ in range(int(g.sum() / CHI_TIET["hoa_le"])):
            y, x = int(r.integers(1, H - 2)), int(r.integers(1, W - 2))
            if s.lab[y, x] == CO and s.lab[y + 1, x] == CO:
                s.dem_them("hoa lẻ")
                s.dat(x, y, ["#F6F2E8", "#F586BA", "#F7E82A", "#B2E7F7"][int(r.integers(0, 4))])
                s.dat(x, y + 1, "#49A836")

    def dat_loi(s):
        n = lam_mo(H, W, 6, HAT + 4)
        d = s.lab == DAT
        s.rgb[d] = mau("#E5A14D")
        s.rgb[d & (n > 0.74)] = mau("#F1B274")
        for _ in range(int(d.sum() / CHI_TIET["soi"])):
            y, x = s.rng.integers(1, H - 1), s.rng.integers(1, W - 2)
            if s.lab[y, x] == DAT and s.lab[y, x + 1] == DAT:
                s.dem_them("sỏi")
                k = s.rng.integers(0, 4)
                if k == 0:
                    s.dat(x, y, "#C68236")
                elif k == 1:
                    s.dat(x, y, "#B49871")
                    s.dat(x + 1, y, "#B49871")
                    s.dat(x, y - 1, "#F9D78A", DAT)
                elif k == 2:
                    s.dat(x, y, "#F9D78A")
                else:
                    s.dat(x, y, "#C68236")
                    s.dat(x + 1, y, "#F1B274", DAT)
        p = np.pad(s.lab, 1, constant_values=255)
        sat_co = np.zeros_like(d)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sat_co |= p[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] == CO
        s.rgb[d & sat_co] = mau("#C68236")
        ys, xs = np.where(d & sat_co)
        for i in s.rng.choice(len(ys), len(ys) // 9, replace=False):
            y, x = ys[i], xs[i]
            s.dat(x, y, "#60BC29")
            s.dat(x, y - 1, "#98D83E", DAT, CO)
        # chiếu phơi thóc trên sân trước nhà
        for x0, y0 in ((150, 316), (250, 342), (350, 318)):
            for y in range(y0, y0 + 27):
                for x in range(x0, x0 + 66):
                    bien = y in (y0, y0 + 26) or x in (x0, x0 + 65)
                    s.dat(x, y, "#C68236" if bien else ("#E7AC1F" if (y - y0) % 3 == 0 else "#F0C254"))
            for x in range(x0 + 5, x0 + 60, 9):
                s.dat(x, y0 + 13, "#F9D78A")
                s.dat(x + 1, y0 + 13, "#F9D78A")

    def nuoc(s, sau):
        nuoc = np.isin(s.lab, (SONG, MUONG, RUONG, VUNG))
        dist = cv2.distanceTransform(nuoc.astype(np.uint8), cv2.DIST_L2, 5)
        for nhan in (SONG, MUONG):
            w = s.lab == nhan
            s.rgb[w] = mau("#3CBBF0")
            s.rgb[w & (dist <= 4)] = mau("#5DC7FD")
        s.rgb[sau] = mau("#0EA7EA")
        # mép vùng sâu: 1 ô sáng hơn cho thấy ranh nước sâu
        p = np.pad(sau, 1)
        mep = (~sau) & (s.lab == SONG) & (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])
        s.rgb[mep] = mau("#21BDFB")
        # ruộng lúa: hàng lúa non dày (ngọn sáng, gốc sẫm), giữa các hàng lộ một dải nước nông có ánh sáng
        mau_hang = ["#98D83E", "#98D83E", "#81D327", "#60BC29", "#309533", "#3CBBF0"]
        for x0, y0, x1, y1 in RUONG_O:
            for y in range(y0, y1 + 1):
                k = (y - y0) % 6
                lech = ((y - y0) // 6) % 2 * 2
                for x in range(x0, x1 + 1):
                    c = (x - x0 + lech) % 5
                    h = mau_hang[k]
                    if k == 0 and c == 2:
                        h = "#ACE223"  # ngọn lúa
                    elif k == 0 and c in (0, 4):
                        h = "#81D327"
                    elif k in (2, 3) and c == 0:
                        h = "#49A836"  # kẽ giữa hai khóm
                    elif k == 4 and c != 2:
                        h = "#3299C7"  # chân khóm chìm trong nước
                    elif k == 5 and s.rng.random() < 0.12:
                        h = "#B2E7F7"
                    s.rgb[y, x] = mau(h)
        v = s.lab == VUNG
        s.rgb[v] = mau("#B49871")
        s.rgb[v & (dist <= 2)] = mau("#CBB799")
        # gạch gợn trắng ngắn tĩnh trên sông
        for _ in range(CHI_TIET["gon_song"]):
            y, x = int(s.rng.integers(bo_song(0) + 10, H - 30)), int(s.rng.integers(4, W - 10))
            dai = int(s.rng.integers(4, 8))
            if all(s.la(y, x + i, SONG) for i in range(dai)) and dist[y, x] > 8:
                s.dem_them("gạch gợn sông")
                for i in range(dai):
                    s.dat(x + i, y, "#B2E7F7" if i in (0, dai - 1) else "#F6F2E8")
        # bèo trên mương
        for _ in range(CHI_TIET["beo"]):
            s.dem_them("đốm bèo")
            y, x = int(s.rng.integers(MUONG_O[1] + 6, MUONG_O[3])), int(s.rng.integers(MUONG_O[0], MUONG_O[2] - 3))
            for dx in range(int(s.rng.integers(2, 4))):
                s.dat(x + dx, y, "#49A836" if dx else "#98D83E", MUONG)
        s.bo(nuoc)

    def bo(s, nuoc):
        """Mặt đứng bờ đất phía trên mặt nước (nhìn chéo), mép cạnh, bóng; mép cỏ sẫm."""
        dat_cao = ~nuoc & ~np.isin(s.lab, (BUI,))
        khong = np.isin(s.lab, (DA, TRE, VAN))
        for y in range(H):
            for x in range(W):
                if not nuoc[y, x]:
                    continue
                vung = s.lab[y, x] == VUNG
                if y >= 1 and dat_cao[y - 1, x] and not khong[y - 1, x]:
                    s.rgb[y, x] = mau("#A66E3C")
                elif y >= 2 and dat_cao[y - 2, x] and not khong[y - 2, x]:
                    s.rgb[y, x] = mau("#804F2B")
                elif y >= 3 and dat_cao[y - 3, x] and not khong[y - 3, x]:
                    s.rgb[y, x] = mau("#804F2B" if vung else "#098CD1")
                elif (x >= 1 and dat_cao[y, x - 1]) or (x < W - 1 and dat_cao[y, x + 1]):
                    s.rgb[y, x] = mau("#804F2B" if vung else "#3299C7")
                elif y < H - 1 and not nuoc[y + 1, x]:
                    s.rgb[y, x] = mau("#804F2B" if vung else "#B2E7F7")
        for y in range(H - 1):
            for x in range(W):
                if nuoc[y + 1, x] and s.lab[y, x] == CO:
                    s.rgb[y, x] = mau("#49A836")
                elif nuoc[y + 1, x] and s.lab[y, x] == DAT:
                    s.rgb[y, x] = mau("#C68236")
                elif y >= 1 and nuoc[y - 1, x] and s.lab[y, x] in (CO, BUI):
                    s.rgb[y, x] = mau("#A66E3C")

    def ben_da(s):
        """Bến đá: sân đá trên, 4 bậc mỗi bậc rộng thêm ra hai bên, mép bậc bắt sáng, mặt đứng tối dần,
        mạch đá, rêu ở bậc dưới, bậc cuối ngập nước."""
        r = np.random.default_rng(HAT + 131)
        tong = {}
        hb = hinh_ben()
        for y, (xa, xb, loai, b, ky) in hb.items():
            for x in range(xa, xb + 1):
                trong = x - xa
                if loai == "san":
                    hang, kk = ky // 8, ky % 8
                    lech = 12 if hang else 0
                    cot, kx = (trong + lech) // 24, (trong + lech) % 24
                    khoi = ("s", hang, cot)
                    tong.setdefault(khoi, ["#EADBBD", "#D7D5D4", "#EADBBD", "#CBB799"][int(r.integers(0, 4))])
                    h = tong[khoi]
                    if kk == 0:
                        h = "#F6F2E8"
                    elif kk == 7 or kx == 0:
                        h = "#A1A09B"
                else:
                    cot, kx = (trong + b * 9) // 20, (trong + b * 9) % 20
                    khoi = ("b", b, cot)
                    tong.setdefault(khoi, ["#EADBBD", "#D7D5D4", "#EADBBD", "#CBB799"][int(r.integers(0, 4))])
                    if ky == 0:
                        h = "#F6F2E8"
                    elif ky < 4:
                        h = tong[khoi]
                        if ky == 1 and kx % 7 == 3:
                            h = "#F6F2E8"
                    elif ky == 4:
                        h = "#CBB799"
                    elif ky < 7:
                        h = "#B49871"
                    elif ky < 9:
                        h = "#878378"
                    else:
                        h = "#69675D"
                    if ky >= 4 and kx == 0:
                        h = "#69675D"
                    if b >= 1 and ky >= 4 and r.random() < 0.12 + 0.14 * b:
                        h = "#5E8727" if r.random() < 0.6 else "#49A836"
                    if b == 3 and ky >= 7:
                        h = "#3299C7" if ky < 9 else "#098CD1"
                if x in (xa, xb):
                    h = "#3F2E2B"
                s.rgb[y, x] = mau(h)
            s.dat(xb + 1, y + 2, "#098CD1", SONG)
            s.dat(xb + 2, y + 2, "#098CD1", SONG)
        y_cuoi = max(hb)
        xa, xb = hb[y_cuoi][:2]
        for x in range(xa, xb + 1):
            s.dat(x, y_cuoi + 1, "#B2E7F7", SONG)
            if x % 6 == 0:
                s.dat(x, y_cuoi + 2, "#F6F2E8", SONG)

    def cau_tre(s):
        (ax0, ay0, ax1, ay1), (bx0, by0, bx1, by1) = CAU_TRE
        tre = ["#C68236", "#F0BE59", "#F9D78A", "#E5A14D"]
        for y in range(ay0, ay1 + 1):
            for x in range(ax0, ax1 + 1):
                h = tre[(x - ax0) % 4]
                if (y - ay0) % 16 == 7 and (x - ax0) % 4 != 0:
                    h = "#C68236"
                if (y - ay0) % 32 in (20, 21):
                    h = "#804F2B"
                s.rgb[y, x] = mau(h)
        for y in range(by0, by1 + 1):
            for x in range(bx0, bx1 + 1):
                h = tre[(y - by0) % 4]
                if (x - bx0) % 16 == 7 and (y - by0) % 4 != 0:
                    h = "#C68236"
                if (x - bx0) % 30 in (14, 15):
                    h = "#804F2B"
                s.rgb[y, x] = mau(h)
        for y in range(ay0, by0):
            s.dat(ax0 - 1, y, "#3F2E2B", SONG)
            s.dat(ax1 + 1, y, "#3F2E2B", SONG)
            for k in (2, 3, 4):
                s.dat(ax1 + k, y + 3, "#098CD1", SONG)
        for x in range(bx0 - 1, bx1 + 2):
            s.dat(x, by0 - 1, "#3F2E2B", SONG)
            s.dat(x, by1 + 1, "#A66E3C", SONG)
            s.dat(x, by1 + 2, "#A66E3C", SONG)
            s.dat(x, by1 + 3, "#804F2B", SONG)
            s.dat(x, by1 + 4, "#3F2E2B", SONG)
            s.dat(x + 3, by1 + 5, "#098CD1", SONG)
        for y in range(by0 - 1, by1 + 5):
            s.dat(bx0 - 1, y, "#3F2E2B", SONG)
            s.dat(bx1 + 1, y, "#3F2E2B", SONG)
            for k in (2, 3, 4):
                s.dat(bx1 + k, y + 3, "#098CD1", SONG)
        coc = [(ax0 - 4, y) for y in range(ay0 + 30, by0 - 8, 34)] + [(ax1 + 2, y) for y in range(ay0 + 30, by0 - 8, 34)]
        coc += [(x, by1 + 5) for x in range(bx0 + 6, bx1 - 3, 28)]
        for cx, cy in coc:
            for y in range(cy, cy + 10):
                for x in range(cx, cx + 3):
                    s.dat(x, y, "#804F2B" if x == cx else "#603820", SONG)
            s.dat(cx - 1, cy + 10, "#B2E7F7", SONG)
            s.dat(cx + 3, cy + 10, "#B2E7F7", SONG)

    def van(s):
        for x0, y0, x1, y1 in VAN_O:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    k = (x - x0) % 7
                    h = "#804F2B" if k == 0 else ("#C68236" if k == 1 else "#A66E3C")
                    if (y - y0) % 24 == 4 and k == 3:
                        h = "#603820"
                    if x in (x0, x1):
                        h = "#3F2E2B"
                    s.rgb[y, x] = mau(h)
            for y in range(y0 + 10, y1 + 1):
                for k in (1, 2, 3):
                    s.dat(x1 + k, y, "#098CD1", SONG)

    def vuon(s):
        x0, y0, x1, y1 = VUON_O
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                k = (y - y0) % 12
                h = "#A66E3C" if k == 0 else ("#804F2B" if k < 6 else "#603820")
                s.rgb[y, x] = mau(h)
        for y in range(y0 + 2, y1 - 3, 12):
            for x in range(x0 + 3, x1 - 3, 7):
                for dx, dy, h in [(1, -1, "#98D83E"), (2, -1, "#ACE223"), (0, 0, "#49A836"), (1, 0, "#98D83E"), (2, 0, "#98D83E"),
                                  (3, 0, "#49A836"), (1, 1, "#25986D"), (2, 1, "#49A836"), (0, 1, "#309533"), (3, 1, "#309533"),
                                  (1, 2, "#25986D"), (2, 2, "#25986D")]:
                    s.dat(x + dx, y + dy, h)
        for x in range(x0 - 1, x1 + 2):
            for yy in (y0 - 1, y1 + 1):
                s.dat(x, yy, "#C68236")
                s.dat(x, yy - 1, "#F0BE59" if x % 8 else "#3F2E2B")
        for y in range(y0 - 1, y1 + 2):
            for xx in (x0 - 1, x1 + 1):
                s.dat(xx, y, "#C68236" if y % 8 else "#3F2E2B")

    def bui_bo_xa(s):
        b = s.lab == BUI
        s.rgb[b] = mau("#49A836")
        r = np.random.default_rng(HAT + 9)
        x = -8
        while x < W + 12:
            rr = int(r.integers(10, 16))
            cy = 852 + int(r.integers(-3, 4))
            for y in range(cy - rr - 1, min(H, cy + rr + 2)):
                for xx in range(x - rr - 1, x + rr + 2):
                    if not (0 <= xx < W and 0 <= y < H) or s.lab[y, xx] != BUI:
                        continue
                    d2 = (xx - x) ** 2 + (y - cy) ** 2
                    if d2 <= rr * rr:
                        h = "#247920"
                        if (xx - x) + (y - cy) < -rr * 0.6:
                            h = "#309533"
                        if d2 > (rr - 1) ** 2:
                            h = "#17773E"
                        s.rgb[y, xx] = mau(h)
            if r.random() < 0.35:
                for k in range(3):
                    px, py = x + int(r.integers(-6, 7)), cy - rr - int(r.integers(0, 5))
                    s.dat(px, py, "#CBB799", BUI)
                    s.dat(px, py - 1, "#F6F2E8", BUI)
            x += int(r.integers(15, 22))

    def co_lau(s, x0, x1):
        r = np.random.default_rng(HAT + 11)
        x = x0
        while x < x1:
            yb = bo_song(x) - 2
            s.dem_them("khóm cỏ lau nền")
            for _ in range(int(r.integers(3, 6))):
                cx = x + int(r.integers(-4, 5))
                cao = int(r.integers(10, 19))
                for k in range(cao):
                    s.dat(cx, yb - k, "#5E8727" if k < cao // 2 else "#98D83E", CO, DAT)
                s.dat(cx, yb - cao, "#CBB799")
                s.dat(cx + 1, yb - cao, "#CBB799")
                s.dat(cx, yb - cao - 1, "#F6F2E8")
                s.dat(cx + 1, yb - cao + 1, "#B49871")
            x += int(r.integers(*CHI_TIET["co_lau"]))

    def bong(s, x, y, rx, ry):
        """Bóng đổ của vật: elip tối một bậc màu nền (không trong mờ)."""
        toi = {"#77C947": "#60BC29", "#81D327": "#60BC29", "#60BC29": "#49A836", "#98D83E": "#60BC29", "#49A836": "#309533",
               "#ACE223": "#81D327", "#E5A14D": "#C68236", "#F1B274": "#E5A14D", "#C68236": "#A66E3C", "#F9D78A": "#F1B274",
               "#B49871": "#878378", "#F6F2E8": "#D7D5D4", "#F7E82A": "#E7AC1F", "#F586BA": "#F14E95", "#F0C254": "#E7AC1F",
               "#E7AC1F": "#C68236", "#309533": "#247920", "#247920": "#17773E"}
        tra = {tuple(mau(k)): mau(v) for k, v in toi.items()}
        for yy in range(y - ry, y + ry + 1):
            for xx in range(x - rx, x + rx + 1):
                if 0 <= yy < H and 0 <= xx < W and ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 <= 1 and s.lab[yy, xx] in (CO, DAT):
                    t = tra.get(tuple(s.rgb[yy, xx]))
                    if t is not None:
                        s.rgb[yy, xx] = t


# ---------------------------------------------------------------- đặt vật
def bo_tri(vat_lib):
    """Đặt vật. Lượt làm thoáng: cây, tre dồn ra rìa và sau nhà, đồ nhỏ gom thành cụm quanh quán và sân nhà Ông Ba."""
    v = []

    def dv(id_, x, y, lat=False):
        v.append({"id": id_, "x": int(x), "y": int(y), "lat": bool(lat)})

    # lũy tre mép trên: một hàng thưa, thêm vài bụi hàng sau ở sau nhà Ông Ba và sau quán; bụi tre hai bên
    r = np.random.default_rng(HAT + 41)
    x = -10
    while x < W + 40:
        dv(f"bui-tre-{int(r.integers(1, 6))}", x, 116 + int(r.integers(-5, 6)), r.random() < 0.5)
        x += int(r.integers(96, 126))
    for x in (180, 420, 700, 1010):
        dv(f"bui-tre-{[1, 2, 3, 5][int(r.integers(0, 4))]}", x, 142 + int(r.integers(-3, 4)), r.random() < 0.5)
    for x_neo, ds_y in ((30, (230, 350, 470, 590)), (1474, (220, 300, 500, 600))):
        for y in ds_y:
            dv(f"bui-tre-{[1, 2, 3, 5][int(r.integers(0, 4))]}", x_neo + int(r.integers(-6, 7)), y + int(r.integers(-8, 9)), r.random() < 0.5)
    # nhà Ông Ba, sân phơi: cụm đồ của nhà (giếng, lu, rào ngắn, đống rơm, chuồng gà)
    dv("nha-la", 294, 294)
    ok = vat_lib["nha-la"].get("ongKhoi")
    if ok:
        dv("khoi-bep", 294 + ok[0], 295)
    dv("chuong-ga", 372, 424)
    dv("gieng", 118, 400)
    dv("lu-nuoc", 172, 348)
    dv("chuoi", 100, 296)
    dv("rao-tre-ngan", 196, 432)
    dv("dong-rom", 484, 294)
    dv("cay-mit", 676, 300)
    dv("bui-hoa-trang", 165, 458)
    # quán nước Ông Ba: cụm ghế đẩu, chõng, kẻng trong dải ngồi trước quán, ngoài lối chính
    dv("quan-nuoc", 880, 380)
    dv("keng", 1044, 388)
    dv("ghe-dau", 788, 412)
    dv("ghe-dau-2", 826, 418)
    dv("chong-tre", 934, 414)
    dv("bang-go", 1012, 552)  # bảng 1 bên sân, cạnh spawn
    # cây gạo bên bến, chiếu cờ dưới gốc
    dv("cay-gao", 600, 600)
    dv("hoa-gao-roi", 470, 606)
    dv("hoa-gao-roi", 690, 600)
    dv("chieu-co", 488, 620)
    dv("cho-vang", 636, 628)
    # chòi vá lưới
    dv("choi-luoi", 279, 540)
    dv("gian-luoi", 152, 560)
    # bến đá, cầu tre, xuồng
    dv("bang-go", 926, 606)  # bảng 2 ở bến
    dv("co-phuon", 699, 606)
    for x, y in XUONG:
        dv("xuong", x, y + vat_lib["xuong"]["neo"][1])
    dv("coc-go", 410, 632)
    dv("coc-go", 1384, 632)
    # lối ra: một bụi hoa ở lối xuống cầu tre, chuối và bụi xanh sát rìa phải, bảng, cổng
    dv("bui-hoa-giay", 1072, 560)
    dv("chuoi", 1396, 584)
    dv("bui-xanh", 1430, 470, True)
    dv("bang-go-doi", 1384, 454)  # bảng 3 trên lối ra
    dv("bang-go", 1418, 340)      # bảng chỉ đường "Ao Làng"
    dv("tru-cong-tre", 1445, 344)
    dv("tru-cong-tre-2", 1445, 448)
    # dừa, cỏ lau ven sông ở hai rìa
    dv("cay-dua", 100, 626)
    dv("cay-dua", 1428, 628, True)
    dv("co-lau", 372, 624)
    dv("co-lau", 1294, 626)
    # gợn nước động
    r = np.random.default_rng(HAT + 21)
    tranh = [(320, 580, 640, 720), (700, 910, 640, 690), (820, 1140, 640, 870), (1120, 1250, 600, 800), (1220, 1470, 640, 720)]
    dat_ = 0
    while dat_ < 30:
        x, y = int(r.integers(20, 1480)), int(r.integers(652, 822))
        if any(a <= x <= b and c <= y <= d for a, b, c, d in tranh):
            continue
        dv(["gon-nuoc-a", "gon-nuoc-b", "gon-nuoc-c"][dat_ % 3], x, y)
        dat_ += 1
    for x in (1100, 1250, 1380):
        dv("gon-nuoc-c", x, 312)
    return v


# hình phẳng dán thẳng vào nền: (id, x, y, lật)
DAN = [
    ("sen", 190, 700, False), ("sen-nho", 615, 696, False), ("sen", 1470, 700, True),
    ("luc-binh", 918, 812, False), ("luc-binh", 110, 816, False), ("beo", 520, 790, False), ("da-cum", 1020, 612, False),
]

NPC = [
    {"id": "ong-ba", "x": 880, "y": 398, "huong": "xuong", "viec": "rot-che"},
    {"id": "chu-tu-luoi", "x": 279, "y": 566, "huong": "xuong", "viec": "va-luoi"},
    {"id": "cu-tam", "x": 440, "y": 616, "huong": "phai", "viec": "danh-co"},
    {"id": "cu-chin", "x": 536, "y": 616, "huong": "trai", "viec": "danh-co"},
    {"id": "be-bin", "x": 1317, "y": 462, "huong": "phai", "viec": "chan-trau"},
]

CON_VAT = [
    {"loai": "do-ngang", "duong": [[975, 800], [975, 852]], "tocDo": 5},
    *[{"loai": "vit", "duong": [[120 + 18 * i, 760 + 4 * (i % 2)], [570 + 18 * i, 778 + 4 * (i % 2)], [960 + 18 * i, 770 + 4 * (i % 2)],
                                 [570 + 18 * i, 790 + 4 * (i % 2)]], "tocDo": 9} for i in range(4)],
    {"loai": "trau", "duong": [[1395, 474], [1428, 528], [1365, 543], [1395, 474]], "tocDo": 3},
    {"loai": "ga", "duong": [[180, 393], [330, 405], [390, 362], [225, 377]], "tocDo": 8},
    {"loai": "ga-con", "duong": [[204, 399], [354, 411], [408, 369], [249, 383]], "tocDo": 8},
    {"loai": "ga-con", "duong": [[216, 408], [366, 420], [420, 378], [261, 392]], "tocDo": 8},
    {"loai": "co", "duong": [[1110, 190], [1130, 184], [1118, 176]], "tocDo": 2},
    {"loai": "co", "duong": [[1380, 270], [1395, 262], [1405, 276]], "tocDo": 2},
    {"loai": "chuon-chuon", "duong": [[1080, 303], [1230, 294], [1380, 306], [1410, 294], [1230, 309]], "tocDo": 21},
    {"loai": "chuon-chuon", "duong": [[165, 606], [345, 594], [285, 612]], "tocDo": 18},
]


# ---------------------------------------------------------------- dữ liệu va chạm, nước
def da_giac(mask, eps=1.0):
    cs, hi = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    out = []
    if hi is None:
        return out
    hi = hi[0]
    for i, c in enumerate(cs):
        if hi[i][3] != -1:
            continue
        ngoai = cv2.approxPolyDP(c, eps, True)[:, 0, :].tolist()
        lo = []
        j = hi[i][2]
        while j != -1:
            if cv2.contourArea(cs[j]) >= 4:
                lo.append(cv2.approxPolyDP(cs[j], eps, True)[:, 0, :].tolist())
            j = hi[j][0]
        if cv2.contourArea(c) >= 16:
            out.append({"ngoai": ngoai, "lo": lo})
    return out


def du_lieu_va_cham(lab, vat_lib, sau):
    yy, xx = np.mgrid[0:H, 0:W]
    di = np.isin(lab, DI_DUOC)
    g = GIOI_HAN
    di &= (yy >= g["tren"]) & (xx >= g["trai"]) & ((xx <= g["phai"]) | ((yy >= CONG[1]) & (yy <= CONG[3])))
    f = vat_lib["xuong"]["khung"][0]
    for x, y in XUONG:  # sàn xuồng
        di[y + 10:y + f[3] - 12, x - f[2] // 2 + 22:x + f[2] // 2 - 22] = True
    di_duoc = da_giac(di)
    nuoc = []
    song = lab == SONG
    for m, loai in ((song & ~sau, "song"), (sau, "sau"), (lab == MUONG, "muong"), (lab == RUONG, "ruong"), (lab == VUNG, "vung")):
        for p in da_giac(m):
            if p["lo"]:
                raise ValueError(f"vùng nước {loai} có lỗ, định dạng nuoc không chứa lỗ")
            nuoc.append({"poly": p["ngoai"], "loai": loai})
    cam = [p["ngoai"] for p in da_giac(lab == VUNG)]
    return di_duoc, nuoc, cam


# ---------------------------------------------------------------- đo sức chứa
CACH_NGUOI = 46  # ô: hai người đứng câu kề nhau
TAM_CAU = 30     # ô: chân cách mép nước không quá chừng này là câu được (README mục 5)


def san_xuong(vat_lib):
    """Mặt nạ sàn 2 xuồng neo (đi lên được, nằm trên nước)."""
    m = np.zeros((H, W), bool)
    f = vat_lib["xuong"]["khung"][0]
    for x, y in XUONG:
        m[y + 10:y + f[3] - 12, x - f[2] // 2 + 22:x + f[2] // 2 - 22] = True
    return m


def mat_na_di(lab, vat_lib, vat, npc):
    """Ô đứng được thật: vùng đi được trừ hộp chặn của vật và chỗ NPC đứng (hộp 28x12 quanh chân)."""
    yy, xx = np.mgrid[0:H, 0:W]
    di = np.isin(lab, DI_DUOC)
    g = GIOI_HAN
    di &= (yy >= g["tren"]) & (xx >= g["trai"]) & ((xx <= g["phai"]) | ((yy >= CONG[1]) & (yy <= CONG[3])))
    di |= san_xuong(vat_lib)
    for o in vat:
        c = vat_lib[o["id"]]["chan"]
        if c:
            x0, y0, x1, y1 = c
            if o.get("lat"):
                x0, x1 = -x1, -x0
            di[max(0, o["y"] + y0):max(0, o["y"] + y1 + 1), max(0, o["x"] + x0):max(0, o["x"] + x1 + 1)] = False
    for n in npc:
        di[max(0, n["y"] - 12):n["y"] + 1, max(0, n["x"] - 14):n["x"] + 15] = False
    return di


def do_suc_chua(lab, di, sau, xuong):
    """Số đo cho 20-30 người: bờ câu được theo đoạn, chỗ đứng câu cách nhau CACH_NGUOI, ô câu được, sân trống, bề rộng lối chính.
    Bờ câu tính bằng số ô đứng được kề nước (4 hướng); sàn xuồng coi như đất."""
    nuoc_cau = {"song": (lab == SONG) & ~sau & ~xuong, "sau": sau & ~xuong, "muong": lab == MUONG, "ruong": lab == RUONG}
    tat_ca = np.zeros_like(di)
    for m in nuoc_cau.values():
        tat_ca |= m
    p = np.pad(tat_ca, 1)
    ke_nuoc = di & (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])
    # chia bờ theo mặt đứng: bến đá, cầu tre, ván và sàn xuồng, bờ đất cỏ; nước mương, ruộng tính riêng
    ps = np.pad(nuoc_cau["song"] | nuoc_cau["sau"], 1)
    ke_song = ke_nuoc & (ps[:-2, 1:-1] | ps[2:, 1:-1] | ps[1:-1, :-2] | ps[1:-1, 2:])
    doan = {
        "bờ sông (đất, cỏ)": ke_song & np.isin(lab, (CO, DAT)),
        "bến đá": ke_song & (lab == DA),
        "cầu tre": ke_song & (lab == TRE),
        "ván, xuồng": ke_song & (np.isin(lab, (VAN,)) | xuong),
        "mương": ke_nuoc & ~ke_song & np.isin(lab, DI_DUOC) & _gan(lab == MUONG),
        "ruộng": ke_nuoc & ~ke_song & _gan(lab == RUONG) & ~_gan(lab == MUONG),
    }
    dist = cv2.distanceTransform((~tat_ca).astype(np.uint8), cv2.DIST_L2, 5)
    cau_duoc = di & (dist <= TAM_CAU)
    # chỗ đứng câu: tham lam theo thứ tự quét, mỗi chỗ cách mọi chỗ khác ít nhất CACH_NGUOI
    ys, xs = np.where(ke_nuoc)
    cho = []
    luoi = {}
    for y, x in sorted(zip(ys.tolist(), xs.tolist()), key=lambda t: (t[1], t[0])):
        k = (x // CACH_NGUOI, y // CACH_NGUOI)
        if any(math.hypot(x - a, y - b) < CACH_NGUOI for dx in (-1, 0, 1) for dy in (-1, 0, 1) for a, b in luoi.get((k[0] + dx, k[1] + dy), [])):
            continue
        luoi.setdefault(k, []).append((x, y))
        cho.append((x, y))
    # bề rộng lối chính: đường tròn lớn nhất đặt được tại từng điểm trên tim lối, từ sân quán tới cổng phải
    trong = cv2.distanceTransform(di.astype(np.uint8), cv2.DIST_L2, 5)
    tim = DUONG[0][0]
    hep, cho_hep = 1e9, None
    for (ax, ay), (bx, by) in zip(tim, tim[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 4))
        for i in range(n + 1):
            x, y = int(ax + (bx - ax) * i / n), int(ay + (by - ay) * i / n)
            if 450 <= x < CONG[0] and trong[y, x] < hep:
                hep, cho_hep = float(trong[y, x]), (x, y)
    return dict(
        doan={k: int(v.sum()) for k, v in doan.items()},
        bo_cau=int(ke_nuoc.sum()),
        cho_cau=len(cho),
        o_cau_duoc=int(cau_duoc.sum()),
        lop_chinh=round(2 * hep),
        cho_hep=cho_hep,
        di=int(di.sum()),
    )


def _gan(m):
    p = np.pad(m, 1)
    return p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]


def san_trong(lab, di, elip):
    """Trong một vùng elip (tâm x, tâm y, bán kính x, bán kính y): số ô đứng được và số ô sân đất trống (đứng được, nền đất)."""
    cx, cy, rx, ry = elip
    yy, xx = np.mgrid[0:H, 0:W]
    trong = di & (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1)
    return int(trong.sum()), int((trong & (lab == DAT)).sum())


# ---------------------------------------------------------------- ảnh duyệt
def ghep_canh(nen, vat, vat_lib, atlas, khung_so=0):
    im = Image.fromarray(nen).convert("RGBA")
    ds = [(o["y"], o["id"], o["x"], o.get("lat", False)) for o in vat]
    for cv_ in CON_VAT:
        ds.append((cv_["duong"][0][1], cv_["loai"], cv_["duong"][0][0], False))
    for y, id_, x, lat in sorted(ds, key=lambda t: t[0]):
        v = vat_lib[id_]
        fx, fy, fw, fh = v["khung"][khung_so % len(v["khung"])]
        sp = atlas.crop((fx, fy, fx + fw, fy + fh))
        nx, ny = v["neo"]
        if lat:
            sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
            nx = fw - 1 - nx
        X, Y = int(x - nx), int(y - ny)
        cx, cy = max(0, -X), max(0, -Y)
        if cx or cy:
            sp = sp.crop((cx, cy, fw, fh))
        im.alpha_composite(sp, (X + cx, Y + cy))
    return im


def dan_phang(n, vat_lib, atlas):
    for id_, x, y, lat in DAN:
        v = vat_lib[id_]
        fx, fy, fw, fh = v["khung"][0]
        sp = np.array(atlas.crop((fx, fy, fx + fw, fy + fh)))
        nx, ny = v["neo"]
        if lat:
            sp = sp[:, ::-1]
            nx = fw - 1 - nx
        x0, y0 = x - nx, y - ny
        ys, xs = np.where(sp[..., 3] > 0)
        ok = (ys + y0 >= 0) & (ys + y0 < H) & (xs + x0 >= 0) & (xs + x0 < W)
        n.rgb[ys[ok] + y0, xs[ok] + x0] = sp[ys[ok], xs[ok], :3]


def main():
    vat_lib = json.loads((ASSET / "vat.json").read_text(encoding="utf-8"))
    atlas = Image.open(ASSET / "vat.png").convert("RGBA")
    lab = ve_nhan()
    sau = mat_na_sau(lab)
    n = Nen(lab)
    n.co()
    n.dat_loi()
    n.vuon()
    n.nuoc(sau)
    n.bui_bo_xa()
    n.co_lau(90, 375)
    n.co_lau(495, 660)
    n.ben_da()
    n.cau_tre()
    n.van()
    dan_phang(n, vat_lib, atlas)
    vat = bo_tri(vat_lib)
    for o in vat:
        v = vat_lib[o["id"]]
        if v["chan"] and o["id"] != "cay-gao":
            x0, _, x1, _ = v["chan"]
            rx = max(6, (x1 - x0) // 2 + 6)
            n.bong(o["x"] + 3, o["y"] - 2, rx, max(3, rx // 4))
    n.bong(624, 596, 150, 30)  # bóng tán cây gạo
    nen = n.rgb
    ASSET.mkdir(parents=True, exist_ok=True)
    for f in ASSET.glob("nen-*.png"):
        f.unlink()
    manh = []
    for r, y0 in enumerate(range(0, H, 512)):
        for c, x0 in enumerate(range(0, W, 512)):
            w, h = min(512, W - x0), min(512, H - y0)
            ten = f"nen-{c}-{r}.png"
            Image.fromarray(nen[y0:y0 + h, x0:x0 + w]).save(ASSET / ten, optimize=True)
            manh.append({"file": f"asset/map/{ten}", "x": x0, "y": y0, "w": w, "h": h})
    di_duoc, nuoc, cam = du_lieu_va_cham(lab, vat_lib, sau)
    data = {
        "id": "ben-ong-ba", "ten": "Bến Ông Ba", "o": O,
        "kichThuoc": {"w": W, "h": H},
        "spawn": {"x": 860, "y": 560, "huong": "xuong"},
        "nen": manh,
        "vat": vat,
        "diDuoc": di_duoc,
        "nuoc": nuoc,
        "camCau": cam,
        "npc": NPC,
        "conVat": CON_VAT,
        "cong": [{"id": "phai", "vung": [CONG[0] + 16, CONG[1], CONG[2] - CONG[0] - 16, CONG[3] - CONG[1]],
                  "den": {"map": "ao-lang", "cong": "trai"}, "nhan": "Ao Làng", "spawn": {"x": 1400, "y": 390, "huong": "trai"}}],
    }
    DU_LIEU.mkdir(parents=True, exist_ok=True)
    (DU_LIEU / "ben-ong-ba.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # ảnh duyệt
    XEM.mkdir(parents=True, exist_ok=True)
    canh = ghep_canh(nen, vat, vat_lib, atlas)
    canh.save(XEM / "map-toan-canh.png", optimize=True)
    x0, y0 = KHUNG_GOC
    canh.crop((x0, y0, x0 + 960, y0 + 540)).resize((1920, 1080), Image.NEAREST).save(XEM / "map-goc-x2.png", optimize=True)
    soi = canh.copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    mau_nuoc = {"song": (40, 120, 255, 110), "sau": (20, 30, 160, 140), "muong": (0, 230, 230, 130), "ruong": (120, 255, 60, 130), "vung": (160, 90, 30, 160)}
    for p in di_duoc:
        d.polygon([tuple(q) for q in p["ngoai"]], fill=(255, 240, 120, 90), outline=(255, 200, 0, 255))
        for lo in p["lo"]:
            d.polygon([tuple(q) for q in lo], fill=(0, 0, 0, 0), outline=(255, 120, 0, 255))
    for w_ in nuoc:
        d.polygon([tuple(q) for q in w_["poly"]], fill=mau_nuoc[w_["loai"]])
    for o in vat:
        c = vat_lib[o["id"]]["chan"]
        if c:
            d.rectangle([o["x"] + c[0], o["y"] + c[1], o["x"] + c[2], o["y"] + c[3]], outline=(255, 0, 0, 255))
    for c in data["cong"]:
        x, y, w, h = c["vung"]
        d.rectangle([x, y, x + w, y + h], outline=(200, 0, 255, 255), width=2)
    soi.alpha_composite(ov)
    soi.save(XEM / "map-va-cham.png", optimize=True)
    so_dinh = sum(len(p["ngoai"]) + sum(len(l) for l in p["lo"]) for p in di_duoc)
    print("nền", len(manh), "mảnh; vật", len(vat), "; diDuoc", len(di_duoc), "vùng", so_dinh, "đỉnh; nước", len(nuoc), "đa giác")
    print("số màu nền", len(np.unique(nen.reshape(-1, 3), axis=0)))
    print("chi tiết nền:", ", ".join(f"{k} {v}" for k, v in n.dem.items()))
    di = mat_na_di(lab, vat_lib, vat, NPC)
    sc = do_suc_chua(lab, di, sau, san_xuong(vat_lib))
    print("sức chứa: bờ câu", sc["bo_cau"], "ô", sc["doan"], "; chỗ câu cách", CACH_NGUOI, "ô:", sc["cho_cau"],
          "; ô câu được", sc["o_cau_duoc"], "; lối chính rộng tối thiểu", sc["lop_chinh"], "ô tại", sc["cho_hep"], "; ô đứng được", sc["di"])
    print("quanh quán và spawn (ô đứng được, ô sân đất trống):", san_trong(lab, di, SAN_QUAN))


if __name__ == "__main__":
    main()
