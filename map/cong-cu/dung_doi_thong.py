"""Dựng map Đồi Thông Thác Bạc ở lưới 960x540 (1 ô = 1 pixel nhân vật, người cao khoảng 57 ô), map dọc 1280x1536 ô theo
phác thảo map/phac-thao/doi-thong-thac-bac.json (bố cục đã duyệt).

Khu: vách đá hai tầng chặn mép trên (rừng thông trên đỉnh và trên gờ giữa), Thác Bạc đổ hai bậc xuống vực xanh ngọc có bờ đá
phẳng lát quanh, suối đá chảy từ vực xuống hồ thông (đá kê qua suối, cầu treo), đường đất đỏ bazan, khung check-in trái tim, nhà
kính, nhà gỗ Cô Hoa và vườn dâu (phải trên), trạm kiểm lâm (trái), khu cắm trại, bãi ngựa, hồ thông có cầu gỗ và bè cá (dưới),
trạm xe khách ở mép phải (cổng về Phố Cầu Son).

Nền vẽ thẳng trên lưới bằng code: vách đá cột đá ba tông có mạch ngang so le, rêu, dây leo, gờ cỏ giữa và mép cỏ trên đỉnh;
thác vệt nước dọc (khung động dịch 4 ô mỗi khung), bọt chân thác; nước xanh ngọc (vực sâu dần vào giữa, suối, hồ); bờ đá phẳng lát
phiến (Voronoi), mặt đứng đá ở mép nước phía bắc; đá bờ suối; đường đất đỏ hai tông có sỏi; luống dâu có cây, quả, hoa.
Vật dùng lại lấy từ thư viện chung (thu_vien.py, map/thu-vien/); vật riêng (nhà gỗ Cô Hoa, nhà kính, trạm kiểm lâm, khung check-in)
bắt lưới ở đây; thác và bọt chân thác là vật động vẽ bằng code theo hình vùng thác.

Bước 1 (đang làm): khung mẫu 960x540 quanh cảnh biểu tượng (KHUNG_MAU) đã đủ vật; nhãn nền của cả map đã theo phác thảo, phần
ngoài khung mẫu (cầu treo, khu cắm trại, bãi ngựa, hồ thông, cầu gỗ, bè cá, trạm xe khách) chưa đặt vật và chưa vẽ chi tiết riêng.
Chạy sau thu_vien.py: python dung_doi_thong.py <thư mục ngoài repo>
  ghi <thư mục>/doi-thong-mau-x1.png, -x2.png (khung mẫu có nhân vật mềm làm thước), doi-thong-toan-canh.png (x1, soi bố cục);
  chưa ghi đầu ra vào map/doi-thong-thac-bac/ (bước 2: vat.png, vat.json, nen/, doi-thong-thac-bac.json, xem/).
"""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from chung import DOI_THONG
from nen_chung import CO, DAT, NenGoc, da_giac, dan_phang, gan4, ghep_canh, lam_mo, mau
from thu_vien import dung_atlas, gop_atlas

W, H = 1280, 1536
HAT = 20261103

# nhãn nền (CO, DAT chung mọi map)
DAT_DO, VACH, THAC, VUC, DA_PHANG, SUOI, DA_KE, HO, VAN, LUONG, CAU_TREO, BON = range(2, 14)
DI_DUOC = (CO, DAT, DAT_DO, DA_PHANG, DA_KE, VAN, CAU_TREO)
NUOC = (VUC, SUOI, HO)

CHI_TIET = dict(tum=(1, 4), cum_hoa=0.3, dom=470, bui_co=0.1, hoa_le=520, soi=70, gon_vuc=70, gon_suoi=110, gon_ho=320)

# ---------------------------------------------------------------- bố cục (ô), theo phác thảo
VACH_TREN = 40                      # mép trên mặt vách (trên nữa là đỉnh đồi có rừng thông)
VACH_DAY = [(0, 250), (120, 262), (250, 236), (400, 250), (470, 212), (760, 212), (820, 248), (960, 232), (1120, 262),
            (1280, 250)]           # chân vách
THAC_TREN = (548, 672)              # mép trái, phải của thác ở đỉnh vách; xoè ra 12 ô mỗi bên tới chân
THAC_XOE = 12
THAC_GAI = [(570, 172, 6, 24), (652, 80, 4, 13)]  # gờ đá chẻ dòng thác (elip cx, cy, rx, ry): tách dải nước nhỏ bên cạnh
SUOI_DINH = (572, 648)              # suối trên đỉnh đồi chảy vào thác (mép map)
VUC_EL = (610, 312, 190, 85)        # mặt nước vực
VUC_SAU = (610, 282, 122, 46)       # vực sâu: lệch về chân thác
VUC_LOI = (610, 262, 74, 22)        # lõi sâu nhất ngay dưới bọt chân thác
VANH_EL = (610, 318, 255, 125)      # bờ đá phẳng lát quanh vực
SUOI_DUONG = [(610, 385), (565, 470), (485, 560), (440, 660), (465, 760), (545, 850), (600, 940), (625, 1060), (630, 1120)]
SUOI_RONG = 84
BAC_SUOI = (446, 636, 826, 994)     # hàng các bậc thác nhỏ trên suối (bậc đầu ở chỗ suối ra khỏi bờ đá vực)
DA_KE_DS = [("da-ke", 445, 563), ("da-ke-2", 471, 566), ("da-ke", 497, 571), ("da-ke-2", 523, 575)]  # (id, x, y chân)
DUONG_DO = [  # (các điểm, bề rộng): lối chính rộng 92 từ trạm xe khách, nhánh lên vực, sang trạm kiểm lâm, cắm trại, hồ
    ([(1280, 650), (1100, 655), (900, 690), (760, 700), (560, 705)], 92),
    ([(360, 705), (270, 770), (230, 860)], 92),
    ([(760, 700), (730, 560), (760, 450)], 80),
    ([(230, 860), (200, 700), (220, 560), (290, 460), (380, 400)], 80),
    ([(760, 700), (800, 880), (850, 1080)], 90),
    ([(900, 690), (960, 600)], 80),
    ([(220, 580), (400, 568)], 70),
    ([(560, 580), (720, 575)], 70),
]
CAU_TREO_R = (356, 692, 566, 720)   # mặt cầu treo đi được (cầu vẽ code, võng 3 ô ở giữa)
HO_EL = (640, 1420, 660, 350)
HO_SAU = (640, 1480, 430, 200)
CAU_GO = [(830, 1083, 880, 1300), (770, 1300, 940, 1342)]  # cầu gỗ chữ T: lối dọc, đầu ngang
BE_CA = [(300, 1109, 330, 1290), (240, 1290, 400, 1372)]  # lối ván ra bè, sàn bè
LONG_BE = [(318, 1300, 392, 1330), (318, 1340, 392, 1364)]  # hai lồng lưới nuôi cá trên bè (nước)
SAN_TRAI = (230, 930, 155, 85)      # sân đất khu cắm trại
BAI_NGUA = (931, 792, 1122, 940)    # sân đất bãi ngựa trong rào (rào: RAO_NGUA)
# rào gỗ: rao-go dài 111 ô, cột đầu cách neo -50 và +49,5 ô; hai đoạn cách 100 ô thì chung cột; rào dọc ở cột góc
RAO_NGUA = dict(x0=927, x1=1126, y0=786, ngang=(977, 1077))
RAO_VUON = dict(x0=891, x1=1190, y0=444, ngang=(941, 1041, 1141), cong=1)  # cổng vườn: bỏ đoạn rào trước đầu tiên
BON_HOA = (1004, 576, 1196, 602)    # bồn hoa trạm xe khách (trước vườn dâu)
VUON = (890, 440, 1200, 555)        # vườn dâu: luống 14 ô (mặt 10, mép đứng 4), lối 10 ô
LUONG_Y = (452, 476, 500, 524)
LUONG_X = (904, 1186)
CONG_PHAI = (1236, 600, W, 700)     # trạm xe khách: cổng về Phố Cầu Son
GIOI_HAN = dict(trai=40, phai=1240)  # hàng cây hai mép (ngoài cổng)
SPAWN = (1180, 690)
KHUNG_MAU = (150, 50)               # góc trên trái khung mẫu 960x540 (bước 1)

# vật riêng (id, ảnh nguồn, chỉ số, k, fps, neo, chan, mo, canh): như thu_vien.VAT_AI
VAT_RIENG = [
    ("nha-co-hoa", "nha-doi-thong", [0], 3.5, 0, "day", [-94, -16, 94, 0], True, "giua"),
    ("nha-kinh", "nha-doi-thong", [1], 5.0, 0, "day", [-56, -14, 56, 0], True, "giua"),
    ("tram-kiem-lam", "nha-doi-thong", [2], 4.6, 0, "day", [-70, -14, 70, 0], True, "giua"),
    # neo ở mép sau sàn gỗ (chân hai cột tim): người đứng trên sàn vẽ trước khung, đứng sau thì khung mờ
    ("khung-checkin", "khung-checkin", [0], 2, 0, 64, None, True, "giua"),
]
VAT_THU_VIEN = [
    "thong-lon", "thong-lon-2", "thong-nho", "thong-nho-2", "duong-xi", "da-quy", "co-hoa-dai", "cam-tu-cau",
    "bui-tron-trang", "da-reu-lon", "da-reu", "da-chong", "da-cuoi", "da-cuoi-nho", "da-ke", "da-ke-2", "rao-go",
    "gon-nuoc-a", "gon-nuoc-b", "gon-nuoc-c", "chuon-chuon",
]
CAY = ("thong-lon", "thong-lon-2", "thong-nho", "thong-nho-2")
NHA = ("nha-co-hoa", "nha-kinh", "tram-kiem-lam")


# ---------------------------------------------------------------- hình
def elip(cx, cy, rx, ry):
    yy, xx = np.mgrid[0:H, 0:W]
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1


def hcn(x0, y0, x1, y1):
    m = np.zeros((H, W), bool)
    m[max(0, y0):y1, max(0, x0):x1] = True
    return m


def duong(pts, rong):
    """Dải dọc đường gấp khúc, bề rộng `rong`, đầu tròn."""
    a = np.zeros((H, W), np.uint8)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        cv2.line(a, (x0, y0), (x1, y1), 1, thickness=rong)
    return a > 0


def meo(m, bien, hat, buoc=9):
    """Làm mép mặt nạ lượn tự nhiên: dời biên vào ra tới `bien` ô theo nhiễu thấp tần."""
    m8 = m.astype(np.uint8)
    sd = cv2.distanceTransform(m8, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m8, cv2.DIST_L2, 5)
    return sd + (lam_mo(H, W, buoc, hat) - 0.5) * 2 * bien > 0


def nhieu1(n, buoc, hat):
    """Nhiễu một chiều 0..1 dài n, mắt lưới `buoc`."""
    r = np.random.default_rng(hat).random(n // buoc + 2)
    return np.interp(np.arange(n) / buoc, np.arange(len(r)), r)


X = np.arange(W)
Y_DAY = np.rint(np.interp(X, *zip(*VACH_DAY)) + (nhieu1(W, 11, HAT + 1) - 0.5) * 8).astype(int)  # chân vách lượn
Y_GO = np.rint(VACH_TREN + 0.42 * (Y_DAY - VACH_TREN) + (nhieu1(W, 23, HAT + 2) - 0.5) * 14).astype(int)  # gờ giữa vách
DAY_GO = Y_GO + np.rint(12 + nhieu1(W, 13, HAT + 3) * 6).astype(int)  # mép trước gờ (dưới là vách tầng dưới)


def thac_x(y):
    """Mép trái, phải của thác ở hàng y (xoè dần từ đỉnh vách tới chân)."""
    t = min(1.0, max(0.0, (y - VACH_TREN) / 190))
    return round(THAC_TREN[0] - THAC_XOE * t), round(THAC_TREN[1] + THAC_XOE * t)


def mat_na_vuc():
    return meo(elip(*VUC_EL), 4, HAT + 11, 7)


def ve_nhan():
    lab = np.full((H, W), CO, np.uint8)
    for pts, r in DUONG_DO:
        lab[meo(duong(pts, r), 3, HAT + 21, 6)] = DAT_DO
    lab[meo(elip(*SAN_TRAI), 5, HAT + 22)] = DAT
    lab[hcn(*BAI_NGUA)] = DAT
    lab[hcn(*VUON)] = DAT_DO
    for y0 in LUONG_Y:
        lab[y0:y0 + 14, LUONG_X[0]:LUONG_X[1]] = LUONG
    lab[meo(elip(*VANH_EL), 7, HAT + 23)] = DA_PHANG
    vuc = mat_na_vuc()
    suoi = meo(duong(SUOI_DUONG, SUOI_RONG), 5, HAT + 24, 8)
    lab[suoi] = SUOI
    lab[vuc] = VUC
    lab[meo(elip(*HO_EL), 6, HAT + 25, 14)] = HO
    yy, xx = np.mgrid[0:H, 0:W]
    lab[(yy >= VACH_TREN) & (yy < Y_DAY[None, :])] = VACH
    for y in range(0, H):
        if y < VACH_TREN:
            lab[y, SUOI_DINH[0]:SUOI_DINH[1]] = THAC
            continue
        x0, x1 = thac_x(y)
        hang = lab[y, x0:x1]
        if not ((hang == VACH) | (hang == DA_PHANG)).any():
            break
        lab[y, x0:x1][(hang == VACH) | (hang == DA_PHANG)] = THAC
    x0, y0, x1, y1 = CAU_TREO_R
    lab[y0:y1, x0:x1] = CAU_TREO
    for x0, y0, x1, y1 in CAU_GO + BE_CA:
        lab[y0:y1, x0:x1] = VAN
    return lab


# ---------------------------------------------------------------- vẽ nền
BONG_DOI = {"#C4623D": "#A84F33", "#D9774E": "#C4623D", "#EE9A6A": "#D9774E", "#A84F33": "#804F2B",
            "#EADBBD": "#CBB799", "#D7D5D4": "#A1A09B", "#CBB799": "#B49871", "#A1A09B": "#878378", "#F6F2E8": "#D7D5D4",
            "#878378": "#69675D", "#B49871": "#878378"}
TREN_BONG = (CO, DAT, DAT_DO, DA_PHANG)
DA_TONG = ("#EADBBD", "#D7D5D4", "#D7D5D4", "#CBB799")  # phiến đá phẳng
SAU_HON = {"#EADBBD": "#D7D5D4", "#D7D5D4": "#A1A09B", "#A1A09B": "#878378", "#878378": "#69675D", "#69675D": "#44473A",
           "#CBB799": "#B49871", "#B49871": "#878378"}  # đá ướt cạnh thác
BO_DA_VACH = [("#EADBBD", "#D7D5D4", "#A1A09B"), ("#D7D5D4", "#A1A09B", "#878378"), ("#A1A09B", "#878378", "#69675D"),
              ("#CBB799", "#B49871", "#878378")]  # bộ ba tông (sáng, giữa, tối) của khối đá vách
GOC_LOP = -0.3  # rad: hướng lớp đá xiên trên vách (lên dần sang phải)


class Nen(NenGoc):
    def __init__(s, lab):
        super().__init__(lab, HAT, CHI_TIET)
        s.yy, s.xx = np.mgrid[0:H, 0:W]

    def tra(s, m, bang):
        """Đổi màu các ô mặt nạ m theo bảng sáng -> tối."""
        t = {tuple(mau(k)): mau(v) for k, v in bang.items()}
        for y, x in zip(*np.where(m)):
            v = t.get(tuple(s.rgb[y, x]))
            if v is not None:
                s.rgb[y, x] = v

    def co(s):
        super().co((s.yy < VACH_TREN) | (s.xx < 40) | (s.xx > W - 40))

    def dat_do(s):
        """Đất đỏ bazan: nền đỏ gạch, mảng sáng loang, sỏi trắng xám, hạt đất sẫm; viền sẫm 1 ô sát cỏ, túm cỏ lấn ra mép."""
        m = s.lab == DAT_DO
        n = lam_mo(H, W, 5, HAT + 31)
        s.rgb[m] = mau("#C4623D")
        s.rgb[m & (n > 0.78)] = mau("#D9774E")
        r = np.random.default_rng(HAT + 32)
        for _ in range(int(m.sum() / CHI_TIET["soi"])):
            y, x = int(r.integers(1, H - 2)), int(r.integers(1, W - 2))
            if not (m[y, x] and m[y, x + 1] and m[y + 1, x]):
                continue
            s.dem_them("sỏi đất đỏ")
            k = int(r.integers(0, 5))
            if k == 0:
                s.dat(x, y, "#EADBBD")
                s.dat(x + 1, y, "#D7D5D4")
                s.dat(x, y + 1, "#A84F33", DAT_DO)
                s.dat(x + 1, y + 1, "#A84F33", DAT_DO)
            elif k == 1:
                s.dat(x, y, "#D7D5D4")
                s.dat(x, y + 1, "#A84F33", DAT_DO)
            elif k == 2:
                s.dat(x, y, "#EE9A6A")
            else:
                s.dat(x, y, "#A84F33")
        sat_co = m & gan4(s.lab == CO)
        s.rgb[sat_co] = mau("#A84F33")
        ys, xs = np.where(sat_co)
        for i in r.choice(len(ys), len(ys) // 8, replace=False):
            s.dat(xs[i], ys[i], "#60BC29")
            s.dat(xs[i], ys[i] - 1, "#98D83E", DAT_DO, CO)

    def luong(s):
        """Luống dâu đất đỏ đắp cao: mặt luống sẫm hơn lối đi, mép trên sáng; hàng cây dâu 9x8 ô (lá ba tông, viền lá tối,
        quả đỏ có chấm sáng, hoa trắng nhụy vàng); mép đứng sẫm dần, chân luống bóng trên lối."""
        r = np.random.default_rng(HAT + 41)
        cay = ["...LL....", "..LGGL.L.", ".LGGgGLG.", "LGgGGgGGL", "GGgGgGGgG", ".gGgGgGg.", "..ggdgg..", "...ddd..."]
        bang = {"L": "#77C947", "G": "#49A836", "g": "#309533", "d": "#247920"}
        for y0 in LUONG_Y:
            for k, h in enumerate(["#C4623D"] + ["#A84F33"] * 9 + ["#804F2B", "#804F2B", "#603820", "#603820"]):
                for x in range(LUONG_X[0], LUONG_X[1]):
                    s.dat(x, y0 + k, h, LUONG)
            for x in range(LUONG_X[0], LUONG_X[1]):
                s.dat(x, y0 + 14, "#A84F33", DAT_DO)
            for x0 in range(LUONG_X[0] + 2, LUONG_X[1] - 9, 11):
                lat = r.random() < 0.5
                for dy, hang in enumerate(cay):
                    for dx, c in enumerate(hang[::-1] if lat else hang):
                        if c != ".":
                            s.dat(x0 + dx, y0 + 1 + dy, bang[c], LUONG)
                for _ in range(int(r.integers(2, 4))):
                    qx, qy = x0 + int(r.integers(1, 7)), y0 + 4 + int(r.integers(0, 3))
                    s.dat(qx, qy, "#E63A22", LUONG)
                    s.dat(qx + 1, qy, "#E63A22", LUONG)
                    s.dat(qx, qy + 1, "#AD2E21", LUONG)
                    s.dat(qx + 1, qy + 1, "#AD2E21", LUONG)
                    s.dat(qx, qy, "#F66335", LUONG)
                if r.random() < 0.5:
                    hx, hy = x0 + int(r.integers(2, 7)), y0 + 2 + int(r.integers(0, 2))
                    for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                        s.dat(hx + dx, hy + dy, "#F6F2E8", LUONG)
                    s.dat(hx, hy, "#F7E82A", LUONG)
                s.dem_them("cây dâu")

    def da_phang(s):
        """Bờ đá phẳng quanh vực: phiến đá Voronoi (dẹt theo góc nhìn) bốn tông, khe xám có rêu, mép trên phiến bắt sáng,
        mép dưới sẫm; viền ngoài khe sẫm, cỏ sát mép phía nam tối một bậc."""
        m = s.lab == DA_PHANG
        S = 15
        ys, xs = np.where(m)
        r = np.random.default_rng(HAT + 51)
        ny, nx = H // S + 2, W // S + 2
        sy = np.arange(ny)[:, None] * S + r.uniform(2, S - 2, (ny, nx))
        sx = np.arange(nx)[None, :] * S + r.uniform(2, S - 2, (ny, nx))
        gy, gx = ys // S, xs // S
        d1 = np.full(len(ys), 1e9)
        d2 = np.full(len(ys), 1e9)
        id1 = np.zeros(len(ys), int)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                cy, cx = np.clip(gy + dy, 0, ny - 1), np.clip(gx + dx, 0, nx - 1)
                d = np.sqrt(((ys - sy[cy, cx]) * 1.5) ** 2 + (xs - sx[cy, cx]) ** 2)
                moi = d < d1
                d2 = np.where(moi, d1, np.minimum(d2, d))
                id1 = np.where(moi, cy * nx + cx, id1)
                d1 = np.where(moi, d, d1)
        khe = np.zeros((H, W), bool)
        khe[ys, xs] = (d2 - d1) < 1.6
        tong = (r.random(ny * nx) * len(DA_TONG)).astype(int)
        bang = np.array([mau(h) for h in DA_TONG])
        s.rgb[ys, xs] = bang[tong[id1]]
        phien = m & ~khe
        tren_khe = np.zeros_like(khe)
        tren_khe[1:] = khe[:-1]
        duoi_khe = np.zeros_like(khe)
        duoi_khe[:-1] = khe[1:]
        s.rgb[phien & tren_khe] = mau("#F6F2E8")
        s.tra(phien & duoi_khe, {"#EADBBD": "#CBB799", "#D7D5D4": "#A1A09B", "#CBB799": "#B49871"})
        nr = lam_mo(H, W, 5, HAT + 52)
        s.rgb[khe] = mau("#A1A09B")
        s.rgb[khe & (nr > 0.62)] = mau("#5E8727")
        hat_ = r.random((H, W)) < 0.012
        s.rgb[phien & hat_ & ~tren_khe] = mau("#CBB799")
        ngoai = m & gan4(~m & ~np.isin(s.lab, (VUC, SUOI, THAC, VACH)))
        s.rgb[ngoai] = mau("#878378")
        nam = np.zeros_like(m)
        nam[1:] = m[:-1]
        s.tra(nam & ~m & np.isin(s.lab, (CO, DAT_DO)), s.BONG | BONG_DOI)
        s.dem_them("phiến đá", len(np.unique(id1)))

    def nuoc(s):
        """Nước xanh ngọc: vực sâu dần vào lõi dưới chân thác, suối sẫm giữa dòng, hồ; ven bờ sáng; gạch gợn trắng ngắn;
        bậc thác nhỏ trên suối (dải bọt ngang dòng, mép trên sẫm)."""
        nuoc = np.isin(s.lab, NUOC)
        dist = cv2.distanceTransform(nuoc.astype(np.uint8), cv2.DIST_L2, 5)
        s.rgb[nuoc] = mau("#3FCDC4")
        vuc = s.lab == VUC
        s.rgb[vuc & meo(elip(*VUC_SAU), 8, HAT + 61, 7)] = mau("#22AEB0")
        s.rgb[vuc & meo(elip(*VUC_LOI), 6, HAT + 62, 6)] = mau("#138A93")
        suoi = s.lab == SUOI
        s.rgb[suoi & (dist > 15)] = mau("#22AEB0")
        ho = s.lab == HO
        s.rgb[ho & meo(elip(*HO_SAU), 8, HAT + 63, 16)] = mau("#22AEB0")
        s.rgb[nuoc & (dist <= 3)] = mau("#86E3D8")
        s.gon_trang(VUC, CHI_TIET["gon_vuc"], 250, 395, 6, dist, "gạch gợn vực")
        s.gon_trang(SUOI, CHI_TIET["gon_suoi"], 390, 1080, 6, dist, "gạch gợn suối")
        s.gon_trang(HO, CHI_TIET["gon_ho"], 1090, H - 4, 8, dist, "gạch gợn hồ")
        for yc in BAC_SUOI:
            for x in np.where(suoi[yc])[0]:
                if dist[yc, x] <= 2:
                    continue
                s.dat(x, yc - 2, "#22AEB0", SUOI)
                s.dat(x, yc - 1, "#138A93", SUOI)
                s.dat(x, yc, "#F6F2E8", SUOI)
                s.dat(x, yc + 1, "#F6F2E8", SUOI)
                s.dat(x, yc + 2, "#F6F2E8" if x % 3 else "#B2E7F7", SUOI)
                s.dat(x, yc + 3, "#B2E7F7" if x % 4 else "#F6F2E8", SUOI)
                if x % 5 < 3:
                    s.dat(x, yc + 4, "#86E3D8", SUOI)
                if x % 7 < 2:
                    s.dat(x, yc + 5, "#86E3D8", SUOI)
            s.dem_them("bậc thác suối")

    def gon_trang(s, nhan, so, y0, y1, xa_bo, dist, ten):
        """Gạch gợn trắng ngắn tĩnh (đầu cuối xanh ngọc nhạt) trên ô nhãn `nhan`, cách bờ hơn `xa_bo` ô."""
        for _ in range(so * 60):
            if s.dem.get(ten, 0) >= so:
                break
            y, x = int(s.rng.integers(y0, y1)), int(s.rng.integers(4, s.W - 10))
            dai = int(s.rng.integers(4, 8))
            if all(s.la(y, x + i, nhan) for i in range(dai)) and dist[y, x] > xa_bo and dist[y, x + dai - 1] > xa_bo:
                s.dem_them(ten)
                for i in range(dai):
                    s.dat(x + i, y, "#86E3D8" if i in (0, dai - 1) else "#F6F2E8")

    def mat_dung(s, nuoc, hang, tren, cach=9):
        """Mặt đứng bờ trên ô nước ngay dưới bờ phía bắc (ô `tren`): hàng màu `hang` từ mép bờ xuống, mạch đứng so le mỗi
        `cach` ô ở các hàng giữa; hai hàng nước dưới chân sẫm. Mép trái, phải: 1 ô đá; mép nam: vệt sáng 1 ô."""
        cao = len(hang)
        k = np.zeros((H, W), np.int32)
        ok = np.zeros((H, W), bool)
        for y in range(1, H):
            moi = nuoc[y] & ~nuoc[y - 1]
            k[y] = np.where(nuoc[y], k[y - 1] + 1, 0)
            ok[y] = np.where(moi, tren[y - 1], ok[y - 1] & nuoc[y])
        for i, h in enumerate(hang):
            s.rgb[nuoc & ok & (k == i + 1)] = mau(h)
        lop = nuoc & ok & (k >= 2) & (k <= cao - 1)
        s.rgb[lop & ((s.xx + (k // 3) * 4) % cach == 0)] = mau("#69675D")
        s.rgb[nuoc & ok & (k > cao) & (k <= cao + 2)] = mau("#22AEB0")
        p = np.pad(tren, 1)
        mat = nuoc & ok & (k >= 1) & (k <= cao)
        s.rgb[nuoc & ~mat & (p[1:-1, :-2] | p[1:-1, 2:])] = mau("#A1A09B")
        s.rgb[nuoc & ~mat & p[2:, 1:-1]] = mau("#86E3D8")

    def bo(s):
        """Bờ vực, suối: mặt đứng đá 5 ô dưới bờ đá, cỏ, đất; hồ: mặt đứng đất 3 ô dưới bờ cỏ."""
        bo_da = np.isin(s.lab, (DA_PHANG, CO, DAT_DO, DAT, DA_KE))
        s.mat_dung(np.isin(s.lab, (VUC, SUOI)), ["#D7D5D4", "#A1A09B", "#878378", "#69675D", "#44473A"], bo_da)
        s.mat_dung(s.lab == HO, ["#A66E3C", "#804F2B", "#603820"], np.isin(s.lab, (CO, DAT_DO, DAT)), cach=7)
        # cỏ sát mép nước phía bắc tối một bậc (mép bờ), đất đỏ sát nước sẫm
        nuoc = np.isin(s.lab, NUOC)
        duoi = np.zeros_like(nuoc)
        duoi[:-1] = nuoc[1:]
        s.rgb[duoi & (s.lab == CO)] = mau("#49A836")
        s.rgb[duoi & (s.lab == DAT_DO)] = mau("#A84F33")

    def hon_da(s, x, y, rx, ry, chi_tren=()):
        """Hòn đá tròn dẹt xám ba tông (trên sáng, dưới tối, góc trái trên bắt sáng), viền nâu đậm; chỉ vẽ trên ô nhãn
        `chi_tren` nếu có."""
        o = [(dx, dy) for dy in range(-ry, ry + 1) for dx in range(-rx, rx + 1) if (dx / rx) ** 2 + (dy / ry) ** 2 <= 1]
        os_ = set(o)
        for dx, dy in o:
            h = "#A1A09B"
            if dy < -ry // 3:
                h = "#D7D5D4"
            elif dy > ry // 3:
                h = "#878378"
            if dx < -rx // 2 and dy < 0:
                h = "#EADBBD"
            if any((dx + a, dy + b) not in os_ for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                h = "#3F2E2B"
            s.dat(x + dx, y + dy, h, *chi_tren)

    def da_bo_suoi(s):
        """Đá cuội bờ suối nằm nửa trên bờ nửa dưới nước, vòng nước sáng quanh chân."""
        suoi = s.lab == SUOI
        bien = suoi & gan4(~np.isin(s.lab, NUOC))
        ys, xs = np.where(bien)
        r = np.random.default_rng(HAT + 71)
        thu = r.permutation(len(ys))
        dat = []
        for i in thu:
            y, x = int(ys[i]), int(xs[i])
            if y < 400 or any((x - a) ** 2 + (y - b) ** 2 < 15 ** 2 for a, b in dat):
                continue
            if any(abs(x - kx) < 22 and abs(y - ky) < 14 for _, kx, ky in DA_KE_DS) or (s.lab[y, max(0, x - 30):x + 30] == CAU_TREO).any():
                continue
            dat.append((x, y))
            if r.random() < 0.35:
                continue
            rx = int(r.integers(4, 9))
            ry = max(3, rx * 2 // 3)
            s.hon_da(x, y, rx, ry)
            for dx in range(-rx + 1, rx):
                s.dat(x + dx, y + ry + 1, "#86E3D8", SUOI)
            s.dem_them("đá bờ suối")

    def da_lo(s):
        """Đá lở dưới chân vách: cụm 1-3 hòn đá nhỏ nằm trên nền (cỏ, bờ đá, đất) sát chân vách, cách nhau 10-24 ô."""
        r = np.random.default_rng(HAT + 75)
        x = int(r.integers(4, 14))
        while x < W - 6:
            for _ in range(int(r.integers(1, 4))):
                xx = x + int(r.integers(-6, 7))
                if not 3 < xx < W - 4:
                    continue
                yy = int(Y_DAY[xx]) + int(r.integers(0, 8))
                if yy >= H or s.lab[yy, xx] not in (CO, DA_PHANG, DAT_DO):
                    continue
                rx = int(r.integers(2, 6))
                s.hon_da(xx, yy, rx, max(2, rx * 2 // 3), (CO, DA_PHANG, DAT_DO, VACH))
                s.dem_them("đá lở chân vách")
            x += int(r.integers(10, 25))

    def vach(s):
        """Vách đá hai tầng tự nhiên: khối đá lớn không đều (Voronoi dẹt theo hướng lớp đá xiên), mỗi khối một bộ ba tông,
        mép trên và trái bắt sáng, mặt chéo dưới phải tối, khe giữa các khối nâu than; lớp đá xiên đứt quãng, khe nứt rủ xuống,
        rêu và túm cỏ bám theo mảng trên mặt khối; mép cỏ đỉnh vách và gờ cỏ giữa, dây leo; đá cạnh thác ướt sẫm; chân vách
        rêu, sẫm, bóng trên nền và đá lở."""
        r = np.random.default_rng(HAT + 81)
        m = s.lab == VACH
        tl, tx = THAC_TREN[0] - THAC_XOE - 30, THAC_TREN[1] + THAC_XOE + 30
        nr = lam_mo(H, W, 6, HAT + 82)
        nm = lam_mo(H, W, 11, HAT + 84)
        ys, xs = np.where(m)
        c, sn = math.cos(GOC_LOP), math.sin(GOC_LOP)
        SX, SY = 42, 26
        ny, nx = H // SY + 2, W // SX + 3
        sy = np.arange(ny)[:, None] * SY + r.uniform(3, SY - 3, (ny, nx))
        sx = (np.arange(nx)[None, :] - 1) * SX + r.uniform(4, SX - 4, (ny, nx)) + (np.arange(ny)[:, None] % 2) * SX / 2
        gy, gx = ys // SY, xs // SX + 1
        d1 = np.full(len(ys), 1e9)
        d2 = np.full(len(ys), 1e9)
        id1 = np.zeros(len(ys), int)
        u1 = np.zeros(len(ys))
        v1 = np.zeros(len(ys))
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                cy, cx = np.clip(gy + dy, 0, ny - 1), np.clip(gx + dx, 0, nx - 1)
                ex, ey = xs - sx[cy, cx], ys - sy[cy, cx]
                u, v = ex * c + ey * sn, -ex * sn + ey * c
                d = np.sqrt((u / 1.45) ** 2 + v ** 2)
                moi = d < d1
                d2 = np.where(moi, d1, np.minimum(d2, d))
                id1 = np.where(moi, cy * nx + cx, id1)
                u1, v1 = np.where(moi, u, u1), np.where(moi, v, v1)
                d1 = np.where(moi, d, d1)
        tang = (ys >= DAY_GO[xs]).astype(int)
        idk = id1 * 2 + tang  # khối không vắt qua gờ giữa
        idm = np.full((H, W), -1)
        idm[ys, xs] = idk

        def lech(dy, dx):
            p = np.pad(idm, 4, constant_values=-1)
            return p[4 + dy:4 + dy + H, 4 + dx:4 + dx + W][ys, xs]

        tren = (lech(-1, 0) != idk) | (lech(-2, 0) != idk) | (lech(-3, 0) != idk)
        tren6 = tren | (lech(-5, 0) != idk) | (lech(-7, 0) != idk)
        trai = (lech(0, -1) != idk) | (lech(0, -2) != idk)
        duoi = (lech(1, 0) != idk) | (lech(2, 0) != idk)
        phai = (lech(0, 1) != idk) | (lech(0, 2) != idk) | (lech(0, 3) != idk)
        nk = ny * nx * 2
        bo = np.array([[mau(h) for h in t] for t in BO_DA_VACH])
        bo_uot = np.array([[mau(SAU_HON.get(h, h)) for h in t] for t in BO_DA_VACH])
        chon = r.choice(len(BO_DA_VACH), nk, p=[0.2, 0.5, 0.18, 0.12])
        lech_mat = r.uniform(-5, 7, nk)
        uot = (xs > tl) & (xs < tx)
        bang = np.where(uot[:, None, None], bo_uot[chon[idk]], bo[chon[idk]])  # (n, 3 tông, rgb)
        mat = (v1 + 0.45 * u1) > lech_mat[idk]  # mặt chéo dưới phải
        tong = np.where(mat, 2, 1)
        g = (-xs * sn + ys * c + (idk % 7)) % 9
        lop = (g < 1) & ~tren & (nr[ys, xs] > 0.35)  # lớp đá xiên đứt quãng
        tong = np.where(lop, np.minimum(tong + 1, 2), tong)
        tong = np.where(r.random(len(ys)) < 0.015, 2, tong)
        tong = np.where(duoi | phai, 2, tong)
        tong = np.where(tren | trai, 0, tong)
        out = bang[np.arange(len(ys)), tong]
        khe = (d2 - d1) < 1.5
        out[khe] = mau("#44473A")
        out[(duoi | phai) & mat & ~khe & (lech(1, 1) != idk)] = mau("#69675D")
        # rêu, cỏ bám theo mảng trên mặt khối
        reu = ~khe & tren6 & (nm[ys, xs] > 0.64) & ~uot | (~khe & tren6 & uot & (nm[ys, xs] > 0.5))
        out[reu] = np.where((nr[ys, xs] > 0.5)[:, None], mau("#49A836"), mau("#5E8727"))[reu]
        out[reu & tren & (lech(-1, 0) != idk)] = mau("#77C947")
        s.rgb[ys, xs] = out
        s.dem_them("khối đá vách", len(np.unique(idk)))
        # khe nứt rủ xuống từ mặt trên khối, mép phải bắt sáng
        dau = np.where(tren & ~khe & ~reu)[0]
        for i in r.choice(dau, 70, replace=False):
            x, y = int(xs[i]), int(ys[i])
            for k in range(int(r.integers(8, 26))):
                if not (0 <= y < H and 0 <= x < W - 1 and m[y, x]):
                    break
                s.rgb[y, x] = mau("#44473A")
                if m[y, x + 1]:
                    s.rgb[y, x + 1] = mau("#D7D5D4")
                y += 1
                if k % 3 == 2:
                    x += int(r.integers(-1, 2))
            s.dem_them("khe nứt")
        # túm cỏ nhỏ trên mặt khối
        tum = ["..L..", ".GLG.", "GgGgG", ".ggg."]
        for i in r.choice(np.where(tren & ~khe & (nm[ys, xs] > 0.5))[0], 40, replace=False):
            x, y = int(xs[i]) - 2, int(ys[i]) - 2
            for dy, hang in enumerate(tum):
                for dx, ch in enumerate(hang):
                    if ch != ".":
                        s.dat(x + dx, y + dy, {"L": "#77C947", "G": "#49A836", "g": "#309533"}[ch], VACH)
            s.dem_them("túm cỏ vách")
        # rêu ở chân vách
        day = (s.yy > Y_DAY[None, :] - 12)
        reu = m & day & (nr > 0.6)
        s.rgb[reu] = mau("#5E8727")
        s.rgb[reu & (nr > 0.8)] = mau("#49A836")
        # mép cỏ đỉnh vách: lượn 0-4 ô xuống mặt vách, viền tối
        lip = np.rint(nhieu1(W, 7, HAT + 83) * 4).astype(int)
        for xx in range(W):
            for yy in range(VACH_TREN, VACH_TREN + lip[xx]):
                if m[yy, xx]:
                    s.rgb[yy, xx] = mau("#60BC29")
            for k, h in enumerate(("#309533", "#247920", "#44473A")):
                yy = VACH_TREN + lip[xx] + k
                if m[yy, xx]:
                    s.rgb[yy, xx] = mau(h)
        # gờ cỏ giữa vách
        for xx in range(W):
            for yy in range(Y_GO[xx], DAY_GO[xx]):
                if not m[yy, xx]:
                    continue
                k, n = yy - Y_GO[xx], DAY_GO[xx] - Y_GO[xx]
                h = "#49A836" if nr[yy, xx] > 0.45 else "#60BC29"
                if k == 0:
                    h = "#247920"
                elif k == n - 2:
                    h = "#98D83E"
                elif k == n - 1:
                    h = "#309533"
                s.rgb[yy, xx] = mau(h)
            yy = DAY_GO[xx]
            if m[yy, xx]:
                s.rgb[yy, xx] = mau("#44473A")
        # dây leo rủ từ mép cỏ đỉnh vách và gờ giữa
        for goc in (VACH_TREN + lip + 2, DAY_GO):
            xx = int(r.integers(4, 30))
            while xx < W - 4:
                if not (tl + 10 < xx < tx - 10):
                    dai = int(r.integers(8, 34))
                    for k in range(dai):
                        yy = int(goc[xx]) + 1 + k
                        if not m[yy, xx]:
                            break
                        s.rgb[yy, xx] = mau("#309533")
                        if k % 3 == 1:
                            s.dat(xx + (1 if (k // 3) % 2 else -1), yy, "#49A836" if k % 2 else "#77C947", VACH)
                    s.dem_them("dây leo")
                xx += int(r.integers(14, 46))
        # chân vách sẫm, bóng vách 4 ô trên nền dưới chân
        for xx in range(W):
            for k, h in ((1, "#69675D"), (2, "#44473A")):
                yy = Y_DAY[xx] - k
                if m[yy, xx]:
                    s.rgb[yy, xx] = mau(h)
        bong = (s.yy >= Y_DAY[None, :]) & (s.yy < Y_DAY[None, :] + 4) & np.isin(s.lab, TREN_BONG)
        s.tra(bong, s.BONG | BONG_DOI)
        s.da_lo()
        # đá cạnh thác: 1 ô nâu than sát nước thác, 2 ô ướt sẫm
        thac = s.lab == THAC
        k1 = m & gan4(thac)
        k2 = m & gan4(k1) & ~k1
        s.tra(k2, SAU_HON)
        s.rgb[k1] = mau("#44473A")

    def van(s):
        """Mặt ván gỗ: cầu treo ván ngang, cầu gỗ hồ và sàn bè ván dọc; ván 6 ô (mạch tối, mép sáng), viền nâu đậm."""
        for nhan, t in ((CAU_TREO, s.yy), (VAN, s.xx)):
            m = s.lab == nhan
            s.rgb[m] = mau("#A66E3C")
            s.rgb[m & (t % 6 == 1)] = mau("#C68236")
            s.rgb[m & (t % 6 == 0)] = mau("#804F2B")
            s.rgb[m & gan4(~m)] = mau("#3F2E2B")

    def suoi_dinh(s):
        """Suối trên đỉnh đồi chảy vào thác (mép trên map): nước xanh ngọc, bờ cỏ sẫm, gợn trắng."""
        for y in range(VACH_TREN):
            for x in range(SUOI_DINH[0], SUOI_DINH[1]):
                rel = min(x - SUOI_DINH[0], SUOI_DINH[1] - 1 - x)
                h = "#3FCDC4" if rel > 2 else ("#86E3D8" if rel > 0 else "#3F2E2B")
                if rel > 10 and (y * 7 + x * 3) % 37 < 3:
                    h = "#F6F2E8"
                s.rgb[y, x] = mau(h)


# ---------------------------------------------------------------- thác, bọt chân thác (vật động vẽ code)
TONG_THAC = ["#F6F2E8", "#B2E7F7", "#86E3D8", "#5DC7FD"]
VET_THAC = {"#F6F2E8": "#B2E7F7", "#B2E7F7": "#F6F2E8", "#86E3D8": "#B2E7F7", "#5DC7FD": "#86E3D8"}
CHU_KY = 16  # vệt nước lặp mỗi 16 ô, 4 khung dịch 4 ô


def hop_thac(lab):
    ys, xs = np.where((lab == THAC) & (np.mgrid[0:H, 0:W][0] >= VACH_TREN))
    return ys.min(), ys.max(), xs.min(), xs.max()


def thac_anh(lab, pha):
    """Khung `pha` (0..3) của thác trên hộp bao phần thác dưới đỉnh vách: mỗi cột một tông (dải 2-5 ô), vệt sáng tối dài 5-10
    ô trôi xuống 4 ô mỗi khung; mép thác xanh ngọc; môi nước bắt sáng ở đỉnh vách; dải bọt ở gờ giữa."""
    y0, y1, x0, x1 = hop_thac(lab)
    sub = (lab == THAC)[y0:y1 + 1, x0:x1 + 1]
    h, w = sub.shape
    r = np.random.default_rng(HAT + 91)
    tong, dai, lech = [], [], []
    while len(tong) < w:
        t = TONG_THAC[int(r.choice(4, p=[0.42, 0.3, 0.18, 0.1]))]
        for _ in range(int(r.integers(2, 6))):
            tong.append(t)
            dai.append(int(r.integers(5, 11)))
            lech.append(int(r.integers(0, CHU_KY)))
    a = np.zeros((h, w, 4), np.uint8)
    for x in range(w):
        for y in range(h):
            if not sub[y, x]:
                continue
            c = tong[x]
            if (y - 4 * pha + lech[x]) % CHU_KY < dai[x] // 2:
                c = VET_THAC[c]
            a[y, x, :3] = mau(c)
            a[y, x, 3] = 255
    # mép thác: 1 ô xanh ngọc, 1 ô xanh ngọc nhạt
    ben = np.pad(sub, 1)
    mep1 = sub & ~(ben[1:-1, :-2] & ben[1:-1, 2:])
    mep2 = sub & ~mep1 & ~(np.pad(sub & ~mep1, 1)[1:-1, :-2] & np.pad(sub & ~mep1, 1)[1:-1, 2:])
    a[mep1, :3] = mau("#3FCDC4")
    a[mep2, :3] = mau("#86E3D8")
    # môi nước ở đỉnh vách và dải bọt ở gờ giữa (theo cột)
    for x in range(w):
        X_ = x + x0
        for k, c in enumerate(("#86E3D8", "#F6F2E8", "#F6F2E8", "#B2E7F7")):
            y = VACH_TREN - y0 + k
            if 0 <= y < h and sub[y, x] and not mep1[y, x]:
                a[y, x, :3] = mau(c)
        g = DAY_GO[X_] - y0
        for k in range(-2, 4):
            y = g + k
            if 0 <= y < h and sub[y, x] and not mep1[y, x]:
                c = "#F6F2E8" if k < 2 else ("#B2E7F7" if (x + pha) % 3 else "#F6F2E8")
                a[y, x, :3] = mau(c)
    return a


def bot_anh(lab, pha):
    """Khung `pha` (0..2) bọt chân thác: cụm bọt tròn trắng (đáy xanh nhạt) và hạt sương, trên nước vực sát chân thác."""
    y0, y1, x0, x1 = hop_thac(lab)
    by0, by1, bx0, bx1 = y1 - 8, y1 + 22, x0 - 14, x1 + 14
    ok = np.isin(lab[by0:by1, bx0:bx1], (VUC, THAC))
    h, w = ok.shape
    a = np.zeros((h, w, 4), np.uint8)
    r = np.random.default_rng(HAT + 101 + pha)
    for _ in range(26):
        cx = int(r.integers(8, w - 8))
        cy = int(r.integers(4, 14))
        rr = int(r.integers(3, 8))
        for dy in range(-rr, rr + 1):
            for dx in range(-rr, rr + 1):
                if dx * dx + dy * dy * 1.8 > rr * rr:
                    continue
                y, x = cy + dy, cx + dx
                if 0 <= y < h and 0 <= x < w and ok[y, x]:
                    c = "#F6F2E8" if dy < rr / 3 else "#B2E7F7"
                    a[y, x, :3] = mau(c)
                    a[y, x, 3] = 255
    for _ in range(40):
        y, x = int(r.integers(10, h)), int(r.integers(0, w))
        if ok[y, x] and a[y, x, 3] == 0:
            a[y, x, :3] = mau("#F6F2E8")
            a[y, x, 3] = 255
    return a


def vat_code(lab):
    """Vật động vẽ code của map: thác (4 khung, 8 khung/giây), bọt chân thác (3 khung)."""
    return {
        "thac-bac": ([thac_anh(lab, p) for p in range(4)], 8, "day", None, False),
        "bot-thac": ([bot_anh(lab, p) for p in range(3)], 4, "day", None, False),
    }


def cho_thac(lab, bang):
    """Chỗ đặt vật thác và bọt (giữa đáy hộp bao) cho khớp đúng ô vùng thác."""
    y0, y1, x0, x1 = hop_thac(lab)
    fw = bang["thac-bac"]["khung"][0][2]
    bw = bang["bot-thac"]["khung"][0][2]
    return (x0 + fw // 2, y1), (x0 - 14 + bw // 2, y1 + 21)


# ---------------------------------------------------------------- đặt vật
def bo_tri(lab, bang):
    """Đặt vật. Thông dồn ra rìa: trên đỉnh vách, trên gờ giữa vách, chân vách hai bên vực, sau nhà Cô Hoa; bờ đá quanh vực,
    đường đất đỏ để trống cho người đứng câu, đi lại; đồ nhỏ gom cụm: dương xỉ chân vách, cẩm tú cầu quanh khung check-in và
    nhà, dã quỳ ven đường, đá rêu ở hai đầu bờ vực và bờ suối."""
    v = []

    def dv(id_, x, y, lat=False):
        v.append({"id": id_, "x": int(x), "y": int(y), "lat": bool(lat)})

    # thác, bọt chân thác
    (tx, ty), (bx, by) = cho_thac(lab, bang)
    dv("thac-bac", tx, ty)
    dv("bot-thac", bx, by)
    # rừng thông trên đỉnh đồi (gốc trên mép vách)
    for x, y, id_, lat in [(40, 34, "thong-lon", False), (150, 30, "thong-lon-2", True), (262, 36, "thong-lon", True),
                           (372, 32, "thong-lon-2", False), (470, 36, "thong-nho", False), (760, 36, "thong-nho-2", True),
                           (850, 30, "thong-lon", False), (960, 34, "thong-lon-2", True), (1075, 30, "thong-lon", True),
                           (1180, 36, "thong-lon-2", False), (1262, 34, "thong-nho", True)]:
        dv(id_, x, y, lat)
    # thông trên gờ giữa vách
    for x, id_, lat in [(96, "thong-nho", False), (210, "thong-nho-2", True), (318, "thong-nho", True), (432, "thong-nho-2", False),
                        (785, "thong-nho", False), (900, "thong-nho-2", True), (1030, "thong-nho", True), (1150, "thong-nho-2", False)]:
        dv(id_, x, DAY_GO[x] - 2, lat)
    for x, id_, lat in [(160, "duong-xi", False), (372, "duong-xi", True), (520, "duong-xi", False), (705, "duong-xi", True),
                        (845, "duong-xi", False), (968, "duong-xi", True), (1225, "duong-xi", False)]:
        dv(id_, x, DAY_GO[x] - 1, lat)
    # rừng thông chân vách hai bên vực
    for id_, x, y, lat in [("thong-lon", 178, 318, False), ("thong-lon-2", 262, 284, True), ("thong-nho-2", 346, 262, False),
                           ("thong-nho", 205, 400, True), ("thong-lon-2", 1000, 262, True), ("thong-lon", 1082, 278, False),
                           ("thong-nho", 1172, 292, True)]:
        dv(id_, x, y, lat)
    # chân vách: dương xỉ hai bên thác, đá rêu
    dv("duong-xi", 472, 236)
    dv("duong-xi", 752, 236, True)
    dv("co-hoa-dai", 503, 226)
    dv("duong-xi", 120, 280, True)
    dv("da-reu", 418, 262)
    dv("da-chong", 800, 258, True)
    # bờ vực: đá rêu ở hai đầu, cụm đá cuội
    dv("da-reu-lon", 372, 330)
    dv("da-cuoi", 846, 362, True)
    # khung check-in trái tim (mép đông bờ vực), cẩm tú cầu hai bên
    dv("khung-checkin", 862, 290)
    dv("cam-tu-cau", 812, 296)
    dv("cam-tu-cau", 912, 300, True)
    dv("bui-tron-trang", 935, 290)
    # nhà kính, nhà gỗ Cô Hoa, vườn dâu có rào gỗ (cổng vườn ở góc trái dưới, nhìn ra nhánh đường đất đỏ)
    dv("nha-kinh", 940, 400)
    dv("nha-co-hoa", 1106, 412)
    dv("cam-tu-cau", 1010, 418)
    dv("cam-tu-cau", 1200, 420, True)
    dv("da-quy", 870, 410)
    for x in (946, 1056, 1146):
        dv("rao-go", x, VUON[1] + 4)
    for x in (1056, 1146):
        dv("rao-go", x, VUON[3] + 6)
    dv("cam-tu-cau", 1214, 470)
    dv("da-quy", 1212, 540, True)
    dv("da-quy", 880, 560)
    # bờ suối: đá rêu, dương xỉ, cỏ hoa
    dv("da-reu", 538, 452, True)
    dv("duong-xi", 652, 448, True)
    dv("co-hoa-dai", 600, 492)
    dv("da-cuoi-nho", 594, 512)
    dv("da-reu", 418, 508)
    dv("co-hoa-dai", 412, 540, True)
    dv("da-chong", 560, 540)
    dv("duong-xi", 392, 612, True)
    # ven đường đất đỏ: dã quỳ, cỏ hoa, bụi
    dv("da-quy", 300, 410)
    dv("da-quy", 330, 432, True)
    dv("co-hoa-dai", 182, 470)
    dv("da-quy", 690, 470)
    dv("da-quy", 812, 520, True)
    dv("bui-tron-trang", 820, 552)
    dv("da-quy", 640, 548, True)
    dv("co-hoa-dai", 285, 620)
    # trạm kiểm lâm (mép trái, ngoài khung mẫu phần lớn)
    dv("tram-kiem-lam", 122, 505)
    # gợn nước động: vực, suối
    for i, (x, y) in enumerate([(470, 300), (560, 352), (700, 340), (752, 300), (640, 378), (520, 270)]):
        dv(["gon-nuoc-a", "gon-nuoc-b", "gon-nuoc-c"][i % 3], x, y)
    for i, (x, y) in enumerate([(580, 440), (515, 520), (460, 620), (452, 700)]):
        dv(["gon-nuoc-a", "gon-nuoc-b", "gon-nuoc-c"][i % 3], x, y)
    return v


NPC = [
    {"id": "chi-thao", "x": 790, "y": 335, "huong": "phai", "viec": "chup-anh"},
    {"id": "bac-lam", "x": 240, "y": 520, "huong": "xuong", "viec": "doi-rac"},
    {"id": "co-hoa", "x": 915, "y": 600, "huong": "xuong", "viec": "ban-moi-dau"},
    {"id": "anh-kiet", "x": 130, "y": 825, "huong": "phai", "viec": "ban-do-cam-trai"},
    {"id": "chu-ba", "x": 1080, "y": 960, "huong": "xuong", "viec": "cho-thue-ngua"},
    {"id": "bac-tai-xe-khach-doi", "x": 1240, "y": 565, "huong": "trai", "viec": "dung-cho-xe"},
]
CON_VAT = [
    {"loai": "chuon-chuon", "duong": [[520, 360], [640, 350], [700, 380], [580, 390]], "tocDo": 18},
    {"loai": "chuon-chuon", "duong": [[470, 600], [520, 640], [430, 680]], "tocDo": 18},
]
CONG = [
    {"id": "phai", "vung": [CONG_PHAI[0], CONG_PHAI[1], CONG_PHAI[2] - CONG_PHAI[0], CONG_PHAI[3] - CONG_PHAI[1]],
     "den": {"map": "pho-cau-son", "cong": "phai"}, "nhan": "Xe khách", "spawn": {"x": 1180, "y": 660, "huong": "trai"}},
]


# ---------------------------------------------------------------- dữ liệu va chạm, nước
def mat_na_gioi_han(lab):
    """Vùng đi được theo nhãn, dưới chân vách, trong hàng cây hai mép (mép phải mở ở cổng xe khách)."""
    yy, xx = np.mgrid[0:H, 0:W]
    di = np.isin(lab, DI_DUOC)
    di &= yy >= Y_DAY[None, :] + 2
    di &= xx >= GIOI_HAN["trai"]
    di &= (xx <= GIOI_HAN["phai"]) | ((yy >= CONG_PHAI[1]) & (yy < CONG_PHAI[3]))
    return di


def vung_nuoc(lab):
    """Mặt nạ từng loại nước (khớp trường `nuoc` của sinh vật trong sinh-vat/du-lieu.json): vuc-thac, suoi, ho-thong, be-ca
    (nước hồ cách sàn bè không quá 40 ô)."""
    be = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in BE_CA[1:]:
        be[y0:y1, x0:x1] = True
    d = cv2.distanceTransform((~be).astype(np.uint8), cv2.DIST_L2, 5)
    be_ca = (lab == HO) & (d <= 40)
    return {"vuc-thac": lab == VUC, "suoi": lab == SUOI, "ho-thong": (lab == HO) & ~be_ca, "be-ca": be_ca}


def du_lieu_va_cham(lab):
    di_duoc = da_giac(mat_na_gioi_han(lab))
    nuoc = []
    for loai, m in vung_nuoc(lab).items():
        for p in da_giac(m):
            if p["lo"]:
                raise ValueError(f"vùng nước {loai} có lỗ, định dạng nuoc không chứa lỗ")
            nuoc.append({"poly": p["ngoai"], "loai": loai})
    return di_duoc, nuoc


# ---------------------------------------------------------------- ảnh
def nguoi_thuoc(cao):
    """Nhân vật mềm làm thước (AGENTS.md mục 3): ảnh gốc nhan-vat/nguon/goc/nam-xuong.png thu mịn cho cao `cao` px."""
    goc = Path(__file__).resolve().parents[2] / "nhan-vat" / "nguon" / "goc" / "nam-xuong.png"
    im = Image.open(goc).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    return im.resize((round(im.width * cao / im.height), cao), Image.LANCZOS)


def dat_nguoi(anh, k, ds, kx, ky):
    """Đặt nhân vật thước (chân giữa tại các ô (x, y) của map) lên ảnh khung phóng xk có góc trên trái (kx, ky)."""
    n = nguoi_thuoc(57 * k)
    for x, y in ds:
        anh.alpha_composite(n, ((x - kx) * k - n.width // 2, (y - ky) * k - n.height))
    return anh


def main(tam):
    lab = ve_nhan()
    _, bang_rieng, muc_rieng = dung_atlas(VAT_RIENG, vat_code(lab), giu=DOI_THONG)
    at, bang = gop_atlas(muc_rieng, bang_rieng, VAT_THU_VIEN)
    atlas = Image.fromarray(at)
    n = Nen(lab)
    n.co()
    n.dat_loi()
    n.dat_do()
    n.luong()
    n.da_phang()
    n.nuoc()
    n.bo()
    n.da_bo_suoi()
    dan_phang(n.rgb, [(i, x, y, False) for i, x, y in DA_KE_DS], bang, atlas)
    for id_, x, y in DA_KE_DS:  # mặt đá kê đi được
        fx, fy, fw, fh = bang[id_]["khung"][0]
        nx, ny = bang[id_]["neo"]
        ys, xs = np.where(at[fy:fy + fh, fx:fx + fw, 3] > 0)
        lab[ys + y - ny, xs + x - nx] = DA_KE
    n.vach()
    n.suoi_dinh()
    n.van()
    vat = bo_tri(lab, bang)
    for id_ in ("thac-bac",):  # thác vẽ vào nền ở khung 0 (vật động phủ đúng ô thác)
        o = next(o for o in vat if o["id"] == id_)
        dan_phang(n.rgb, [(id_, o["x"], o["y"], False)], bang, atlas)
    for o in vat:
        c = bang[o["id"]]["chan"]
        if not c or o["id"] in NHA or o["id"] == "rao-go":
            continue
        rx = max(6, (c[2] - c[0]) // 2 + (8 if o["id"] in CAY else 4))
        n.bong(o["x"] + 2, o["y"] - 2, rx, max(3, rx // 3), tren=TREN_BONG, them=BONG_DOI)
    nen = n.rgb
    di_duoc, nuoc = du_lieu_va_cham(lab)
    canh = ghep_canh(nen, vat, bang, atlas, CON_VAT)
    tam.mkdir(parents=True, exist_ok=True)
    canh.save(tam / "doi-thong-toan-canh.png", optimize=True)
    kx, ky = KHUNG_MAU
    khung = canh.crop((kx, ky, kx + 960, ky + 540))
    nguoi = [(790, 338), (862, 298), (485, 566), (742, 500), (430, 336), (660, 424), (300, 520)]
    dat_nguoi(khung.copy(), 1, nguoi, kx, ky).save(tam / "doi-thong-mau-x1.png", optimize=True)
    dat_nguoi(khung.resize((1920, 1080), Image.NEAREST), 2, nguoi, kx, ky).save(tam / "doi-thong-mau-x2.png", optimize=True)
    print("atlas", at.shape[1], "x", at.shape[0], "vật", len(bang), "; vật đặt", len(vat), "; diDuoc", len(di_duoc), "vùng; nước",
          len(nuoc), "đa giác", sorted({w_["loai"] for w_ in nuoc}))
    print("số màu nền", len(np.unique(nen.reshape(-1, 3), axis=0)))
    print("chi tiết nền:", ", ".join(f"{k} {v}" for k, v in n.dem.items()))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("cần thư mục ngoài repo để ghi ảnh khung mẫu (bước 1 chưa ghi đầu ra vào map/doi-thong-thac-bac/)")
    main(Path(sys.argv[1]))
