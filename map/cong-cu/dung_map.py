"""Dựng map Bến Ông Ba ở lưới 960x540 (1 ô = 1 pixel nghệ thuật, người cao khoảng 57 ô, map 1504x864 ô).

Bố cục là map 640x360 cũ nhân 1,5, chỉnh lại quanh quán nước và cây gạo cho vừa cỡ vật mới.
Lượt làm thoáng (cho 20-30 người): bớt cây và đồ nhỏ, giảm chi tiết nền một nửa, sân rộng trước quán, lối chính không vật chặn.
Lượt làm thoáng 2 (người dùng khoanh): bỏ vườn rau, lu nước, chiếu phơi thóc, rào tre ngắn, chòi vá lưới, 2 bảng gỗ giữa sân;
bỏ bờ cỏ dưới cùng (sông chạy tới mép dưới map); ruộng làm lại thành 3 thửa lúa nước bo góc, ngăn bằng bờ cỏ đứng câu được.
Nền vẽ thẳng trên lưới bằng code: bến đá 4 bậc, cỏ có bụi, hoa, đốm.

Đầu ra (trong map/ben-ong-ba/):
- nen/nen-<cột>-<hàng>.png: nền cắt mảnh tối đa 512 ô.
- ben-ong-ba.json: theo map/README.md (đường file tương đối với thư mục chứa JSON).
- xem/map-toan-canh.png (x1), xem/map-goc-x2.png (khung 960x540 quanh quán nước, x2), xem/map-va-cham.png (soi dữ liệu, x1).
Chạy sau dung_vat.py: python dung_map.py
"""
import json
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from chung import BEN_ONG_BA, NEN, XEM
from nen_chung import CO, DAT, O, NenGoc, cat_manh, da_giac, dan_phang, gan4, ghep_canh, lam_mo, mau

W, H = 1504, 864
HAT = 20261001  # hạt ngẫu nhiên cố định

# nhãn nền (CO, DAT chung mọi map, xem nen_chung.py)
SONG, MUONG, RUONG, VUNG, DA, TRE, VAN = range(2, 9)
DI_DUOC = (CO, DAT, DA, TRE, VAN)


# ---------------------------------------------------------------- hình dạng (ô)
def bo_song(x):
    """Mép bờ bắc của sông (y nhỏ nhất của nước) tại cột x."""
    return 630 + round(4.5 * math.sin(x / 34.5) + 3 * math.sin(x / 14.55 + 1))


DUONG = [  # (các điểm, rộng); lối chính chạy qua sân, cách mặt quán một dải 50 ô để ghế, chõng không lấn lối
    ([(1520, 388), (1350, 391), (1200, 402), (1080, 440), (960, 476), (860, 484), (760, 472), (660, 440), (560, 385), (450, 345)], 96),
    ([(804, 480), (804, 612)], 86),    # xuống bến đá
    ([(240, 360), (240, 600)], 84),    # xuống giàn lưới, bờ sông
    ([(1180, 400), (1180, 612)], 84),  # xuống cầu tre
]
SAN = [  # sân đất hình elip (tâm x, tâm y, bán kính x, bán kính y)
    (306, 339, 183, 45),   # sân phơi trước nhà Ông Ba
    (880, 410, 200, 42),   # dải ngồi ngay trước quán nước (ghế đẩu, chõng)
    (860, 520, 250, 95),   # sân rộng trước quán và quanh spawn, để trống cho người đứng, đi lại
    (205, 560, 95, 40),    # sân giàn lưới (chú Tư Lưới vá lưới)
]
BEN_DA = (705, 603, 903, 672)
CAU_TRE = [(1154, 606, 1206, 750), (1130, 750, 1230, 786)]  # thân rộng 52 ô, đầu chữ T 100 ô
VAN_O = [(422, 618, 472, 699), (1322, 618, 1372, 699)]       # ván xuống xuồng rộng 50 ô
XUONG = [(447, 687), (1347, 687)]  # (x giữa, y đỉnh khung) của 2 xuồng neo
# ruộng: 3 thửa lúa nước bo góc (x0, y0, x1, y1, bán kính góc), ngăn bằng bờ cỏ rộng 25 ô; bờ trên nằm sát lũy tre.
# Lên bờ ruộng từ bãi cỏ bên trái (giữa quán và ruộng), đi bờ trên rồi xuống các bờ giữa; mương chạy liền dưới ruộng.
RUONG_O = [(1066, 164, 1180, 286, 10), (1206, 160, 1316, 284, 10), (1342, 166, 1424, 288, 10)]
MUONG_O = (1048, 302, 1426, 324)
KHE_RUONG = [(1080, 285, 1097, 302), (1400, 287, 1417, 302)]  # khe nước từ thửa xuống mương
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


def mat_na_thua(x0, y0, x1, y1, r):
    """Mặt nạ một thửa ruộng: hình chữ nhật bo góc bán kính r."""
    m = np.zeros((H, W), np.uint8)
    cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 1, -1)
    cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 1, -1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        cv2.circle(m, (cx, cy), r, 1, -1)
    return m > 0


def ve_nhan():
    lab = np.full((H, W), CO, np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    yb = np.array([bo_song(x) for x in range(W)])
    lab[yy >= yb[None, :]] = SONG  # sông chạy tới mép dưới map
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
    for t in RUONG_O:
        lab[mat_na_thua(*t)] = RUONG
    x0, y0, x1, y1 = MUONG_O
    lab[y0:y1 + 1, x0:x1 + 1] = MUONG
    for x0, y0, x1, y1 in KHE_RUONG:
        lab[y0:y1 + 1, x0:x1 + 1] = MUONG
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
    """Nước sâu: phần sông cách bờ bắc (và cầu, bến) quá 72 ô; mép dưới map không tính là bờ nên vùng sâu chạy tới mép."""
    nuoc = (lab == SONG).astype(np.uint8)
    nuoc = np.vstack([nuoc, np.ones((80, W), np.uint8)])  # nối dài sông ra ngoài mép dưới để mép map không làm bờ
    dist = cv2.distanceTransform(nuoc, cv2.DIST_L2, 5)[:H]
    sau = ((lab == SONG) & (dist > 72)).astype(np.uint8)
    sau = cv2.morphologyEx(sau, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    return sau > 0


# ---------------------------------------------------------------- vẽ nền
class Nen(NenGoc):
    def __init__(s, lab):
        super().__init__(lab, HAT, CHI_TIET)

    def co(s):
        yy, xx = np.mgrid[0:H, 0:W]
        ria = (yy < 140) | (xx < 80) | ((xx > 1432) & ~((yy > CONG[1]) & (yy < CONG[3])))
        super().co(ria)

    def nuoc(s, sau):
        nuoc = np.isin(s.lab, (SONG, MUONG, RUONG, VUNG))
        dist = cv2.distanceTransform(nuoc.astype(np.uint8), cv2.DIST_L2, 5)
        for nhan in (SONG, MUONG):
            w = s.lab == nhan
            s.rgb[w] = mau("#3CBBF0")
            s.rgb[w & (dist <= (4 if nhan == SONG else 2))] = mau("#5DC7FD")
        s.rgb[sau] = mau("#0EA7EA")
        # mép vùng sâu: 1 ô sáng hơn cho thấy ranh nước sâu
        p = np.pad(sau, 1)
        mep = (~sau) & (s.lab == SONG) & (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])
        s.rgb[mep] = mau("#21BDFB")
        # ruộng lúa nước: hàng khóm lúa 3 tông thẳng đều (khóm sát nhau theo hàng), giữa hai hàng lộ dải nước xanh trong,
        # vài gạch gợn trắng ngắn trên dải nước
        khom = [".A..A..",
                "AABAABA",
                ".BBBBB.",
                "BBCBCBB",
                ".CCCCC.",
                "..E.E.."]
        bang_khom = {"A": "#98D83E", "B": "#60BC29", "C": "#309533", "E": "#3299C7"}
        buoc_x, buoc_y = 6, 10
        r = np.random.default_rng(HAT + 61)
        for t in RUONG_O:
            m = mat_na_thua(*t)
            dm = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
            s.rgb[m] = mau("#3CBBF0")
            x0, y0, x1, y1, _ = t
            hang_y = list(range(y0 + 5, y1 - 8, buoc_y))
            lech_y = (y1 - 8 - hang_y[-1]) // 2
            for ky in (y + lech_y for y in hang_y):
                s.dem_them("hàng lúa")
                for kx in range(x0 + 3, x1 - 8, buoc_x):
                    if not all(dm[ky + dy, kx + dx] > 2 for dy in (0, 5) for dx in (0, 6)):
                        continue
                    for dy, hang in enumerate(khom):
                        for dx, c in enumerate(hang):
                            if c != ".":
                                s.dat(kx + dx, ky + dy, bang_khom[c], RUONG)
            # gạch gợn trắng ngắn nằm trên dải nước giữa hai hàng
            for _ in range(6):
                y = int(r.choice(hang_y)) + lech_y + 7
                x = int(r.integers(x0 + 8, x1 - 14))
                if all(m[y, x + i] and dm[y, x + i] > 4 and tuple(s.rgb[y, x + i]) == tuple(mau("#3CBBF0")) for i in range(6)):
                    s.dem_them("gạch gợn ruộng")
                    for i in range(6):
                        s.dat(x + i, y, "#B2E7F7" if i in (0, 5) else "#F6F2E8")
        v = s.lab == VUNG
        s.rgb[v] = mau("#B49871")
        s.rgb[v & (dist <= 2)] = mau("#CBB799")
        # gạch gợn trắng ngắn tĩnh trên sông
        s.gon_trang(SONG, CHI_TIET["gon_song"], bo_song(0) + 10, H - 4, 8, dist, "gạch gợn sông")
        # bèo trên mương
        for _ in range(CHI_TIET["beo"]):
            s.dem_them("đốm bèo")
            y, x = int(s.rng.integers(MUONG_O[1] + 6, MUONG_O[3])), int(s.rng.integers(MUONG_O[0], MUONG_O[2] - 3))
            for dx in range(int(s.rng.integers(2, 4))):
                s.dat(x + dx, y, "#49A836" if dx else "#98D83E", MUONG)
        s.bo(nuoc, np.isin(s.lab, (DA, TRE, VAN)), s.lab == VUNG)
        # mép trái, phải của ruộng và mương: viền cỏ sẫm 1 ô cho bờ đọc rõ
        ruong = np.isin(s.lab, (RUONG, MUONG))
        p = np.pad(ruong, 1)
        ke_ngang = (p[1:-1, :-2] | p[1:-1, 2:]) & (s.lab == CO) & ~ruong
        s.rgb[ke_ngang] = mau("#309533")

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
    # nhà Ông Ba, sân phơi để trống: cụm đồ của nhà (giếng, đống rơm, chuồng gà)
    dv("nha-la", 294, 294)
    ok = vat_lib["nha-la"].get("ongKhoi")
    if ok:
        dv("khoi-bep", 294 + ok[0], 295)
    dv("chuong-ga", 372, 424)
    dv("gieng", 118, 400)
    dv("chuoi", 100, 296)
    dv("dong-rom", 484, 294)
    dv("cay-mit", 676, 300)
    dv("bui-hoa-trang", 165, 458)
    # quán nước Ông Ba: cụm ghế đẩu, chõng, kẻng trong dải ngồi trước quán, ngoài lối chính
    dv("quan-nuoc", 880, 380)
    dv("keng", 1044, 388)
    dv("ghe-dau", 788, 412)
    dv("ghe-dau-2", 826, 418)
    dv("chong-tre", 934, 414)
    # cây gạo bên bến, chiếu cờ dưới gốc
    dv("cay-gao", 600, 600)
    dv("hoa-gao-roi", 470, 606)
    dv("hoa-gao-roi", 690, 600)
    dv("chieu-co", 488, 620)
    dv("cho-vang", 636, 628)
    # giàn phơi lưới (chú Tư Lưới đứng vá cạnh giàn)
    dv("gian-luoi", 152, 560)
    # bến đá, cầu tre, xuồng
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
    dv("bang-go", 1418, 340)      # bảng chỉ đường "Phố Cầu Son" (chữ do GUI theo nhãn cổng)
    dv("tru-cong-tre", 1445, 344)
    dv("tru-cong-tre-2", 1445, 448)
    # dừa, cỏ lau ven sông ở hai rìa
    dv("cay-dua", 100, 626)
    dv("cay-dua", 1428, 628, True)
    dv("co-lau", 372, 624)
    dv("co-lau", 1294, 626)
    # gợn nước động
    r = np.random.default_rng(HAT + 21)
    tranh = [(320, 580, 640, 720), (700, 910, 640, 690), (1120, 1250, 600, 800), (1220, 1470, 640, 720)]
    dat_ = 0
    while dat_ < 34:
        x, y = int(r.integers(20, 1480)), int(r.integers(652, 856))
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
    ("luc-binh", 1300, 852, True), ("luc-binh", 110, 816, False), ("beo", 520, 790, False), ("da-cum", 1020, 612, False),
    ("beo", 1040, 846, True),
]

NPC = [
    {"id": "ong-ba", "x": 880, "y": 398, "huong": "xuong", "viec": "rot-che"},
    {"id": "chu-tu-luoi", "x": 205, "y": 566, "huong": "trai", "viec": "va-luoi"},
    {"id": "cu-tam", "x": 440, "y": 616, "huong": "phai", "viec": "danh-co"},
    {"id": "cu-chin", "x": 536, "y": 616, "huong": "trai", "viec": "danh-co"},
    {"id": "be-bin", "x": 1317, "y": 462, "huong": "phai", "viec": "chan-trau"},
]

CON_VAT = [
    # đò ngang trống trôi dọc sông (không còn bờ xa để cập), đi qua lại giữa xuồng neo bên trái và cầu tre
    {"loai": "do-ngang", "duong": [[620, 858], [960, 858]], "tocDo": 5},
    *[{"loai": "vit", "duong": [[220 + 18 * i, 772 + 4 * (i % 2)], [520 + 18 * i, 786 + 4 * (i % 2)],
                                 [370 + 18 * i, 800 + 4 * (i % 2)]], "tocDo": 9} for i in range(4)],
    {"loai": "trau", "duong": [[1395, 474], [1428, 528], [1365, 543], [1395, 474]], "tocDo": 3},
    {"loai": "ga", "duong": [[180, 393], [330, 405], [390, 362], [225, 377]], "tocDo": 8},
    {"loai": "ga-con", "duong": [[204, 399], [354, 411], [408, 369], [249, 383]], "tocDo": 8},
    {"loai": "ga-con", "duong": [[216, 408], [366, 420], [420, 378], [261, 392]], "tocDo": 8},
    {"loai": "co", "duong": [[1112, 236], [1130, 230], [1120, 222]], "tocDo": 2},
    {"loai": "co", "duong": [[1372, 262], [1388, 256], [1396, 268]], "tocDo": 2},
    {"loai": "chuon-chuon", "duong": [[1080, 303], [1230, 294], [1380, 306], [1410, 294], [1230, 309]], "tocDo": 21},
    {"loai": "chuon-chuon", "duong": [[165, 606], [345, 594], [285, 612]], "tocDo": 18},
]


# ---------------------------------------------------------------- dữ liệu va chạm, nước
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


_gan = gan4


def san_trong(lab, di, elip):
    """Trong một vùng elip (tâm x, tâm y, bán kính x, bán kính y): số ô đứng được và số ô sân đất trống (đứng được, nền đất)."""
    cx, cy, rx, ry = elip
    yy, xx = np.mgrid[0:H, 0:W]
    trong = di & (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1)
    return int(trong.sum()), int((trong & (lab == DAT)).sum())



def main():
    vat_lib = json.loads((BEN_ONG_BA / "vat.json").read_text(encoding="utf-8"))
    atlas = Image.open(BEN_ONG_BA / "vat.png").convert("RGBA")
    lab = ve_nhan()
    sau = mat_na_sau(lab)
    n = Nen(lab)
    n.co()
    n.dat_loi()
    n.nuoc(sau)
    n.co_lau(90, 375)
    n.co_lau(495, 660)
    n.ben_da()
    n.cau_tre()
    n.van()
    dan_phang(n.rgb, DAN, vat_lib, atlas)
    vat = bo_tri(vat_lib)
    for o in vat:
        v = vat_lib[o["id"]]
        if v["chan"] and o["id"] != "cay-gao":
            x0, _, x1, _ = v["chan"]
            rx = max(6, (x1 - x0) // 2 + 6)
            n.bong(o["x"] + 3, o["y"] - 2, rx, max(3, rx // 4))
    n.bong(624, 596, 150, 30)  # bóng tán cây gạo
    nen = n.rgb
    manh = cat_manh(nen, NEN)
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
                  "den": {"map": "pho-cau-son", "cong": "trai"}, "nhan": "Phố Cầu Son", "spawn": {"x": 1400, "y": 390, "huong": "trai"}}],
    }
    (BEN_ONG_BA / "ben-ong-ba.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # ảnh duyệt
    XEM.mkdir(parents=True, exist_ok=True)
    canh = ghep_canh(nen, vat, vat_lib, atlas, CON_VAT)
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
