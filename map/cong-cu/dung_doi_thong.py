"""Dựng map Đồi Thông Thác Bạc ở lưới 960x540 (1 ô = 1 pixel nhân vật, người cao khoảng 57 ô), map dọc 1280x1536 ô theo
phác thảo map/phac-thao/doi-thong-thac-bac.json (bố cục đã duyệt).

Khu: vách đá hai tầng chặn mép trên (rừng thông trên đỉnh và trên gờ giữa), Thác Bạc đổ hai bậc xuống vực xanh ngọc có bờ đá
phẳng lát quanh, suối đá chảy từ vực xuống hồ thông (đá kê qua suối, cầu treo), đường đất đỏ bazan, khung check-in trái tim, nhà
kính, nhà gỗ Cô Hoa và vườn dâu (phải trên), trạm kiểm lâm (trái), khu cắm trại, bãi ngựa, hồ thông có cầu gỗ và bè cá (dưới),
trạm xe khách ở mép phải (cổng về Phố Cầu Son).

Nền vẽ thẳng trên lưới bằng code: vách đá khối lớn không đều theo lớp đá xiên (ba tông, khe nứt, rêu, túm cỏ, dây leo, gờ cỏ
giữa, đá lở chân vách); nước xanh ngọc (vực sâu dần về chân thác, suối có bậc thác nhỏ, hồ); bờ đá phẳng lát phiến (Voronoi),
mặt đứng đá ở mép nước phía bắc; đá bờ suối; đường đất đỏ hai tông có sỏi; luống dâu; bồn hoa; cầu treo, cầu gỗ chữ T, bè cá
có lồng lưới và phao.
Vật dùng lại lấy từ thư viện chung (thu_vien.py, map/thu-vien/); vật riêng (nhà gỗ Cô Hoa, nhà kính, trạm cắm trại, chòi bè,
trạm kiểm lâm, khung check-in) bắt lưới ở đây; thác, bọt và sương chân thác, lan can trước cầu treo vẽ bằng code theo hình map.

Đầu ra (trong map/doi-thong-thac-bac/): vat.png, vat.json; nen/nen-<cột>-<hàng>.png; doi-thong-thac-bac.json (map/README.md
mục 6, nước 4 loại: mục 15.2); xem/map-toan-canh.png (x1), xem/map-goc-x2.png (khung 960x540 KHUNG_MAU quanh thác, x2),
xem/map-va-cham.png (soi dữ liệu, x1).
Chạy sau thu_vien.py: python dung_doi_thong.py [thư mục ngoài repo để ghi thêm ảnh khung có nhân vật làm thước]
"""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from chung import DOI_THONG
from nen_chung import CO, DAT, O, NenGoc, cat_manh, da_giac, dan_phang, gan4, ghep_canh, lam_mo, mau
from thu_vien import RAO_DOC_CACH, dung_atlas, ghi_atlas, gop_atlas, vien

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
SUOI_DINH = (572, 648)              # suối trên đỉnh đồi chảy vào thác (mép map)
VUC_EL = (610, 312, 190, 85)        # mặt nước vực
VUC_SAU = (610, 282, 122, 46)       # vực sâu: lệch về chân thác
VUC_LOI = (610, 262, 74, 22)        # lõi sâu nhất ngay dưới bọt chân thác
VANH_EL = (610, 318, 255, 125)      # bờ đá phẳng lát quanh vực
SUOI_DUONG = [(610, 385), (565, 470), (485, 560), (440, 660), (465, 760), (545, 850), (600, 940), (625, 1060), (630, 1120)]
SUOI_RONG = 84
BAC_SUOI = (446, 636, 826, 994)     # hàng các bậc thác nhỏ trên suối (bậc đầu ở chỗ suối ra khỏi bờ đá vực)
# đá kê (id, x, y chân): 5 phiến chồng mép nhau hơn 10 ô để dải đá luôn chứa trọn hộp chân ±6x±3 ô của game (đi qua được)
DA_KE_DS = [("da-ke", 446, 570), ("da-ke-2", 468, 571), ("da-ke", 490, 572), ("da-ke-2", 512, 573), ("da-ke", 532, 574)]
DUONG_DO = [  # (các điểm, bề rộng): lối chính rộng 92 từ trạm xe khách tới cầu treo, nhánh phụ hẹp hơn; vẽ cong mềm (lam_muot)
    ([(1280, 650), (1100, 655), (900, 690), (760, 700), (560, 705)], 92),
    ([(360, 705), (270, 770), (230, 860)], 80),
    ([(760, 700), (730, 560), (760, 450)], 64),
    ([(230, 860), (200, 700), (220, 560), (290, 460), (380, 400)], 64),
    ([(760, 700), (800, 880), (850, 1080)], 76),
    ([(900, 690), (960, 600)], 60),
    ([(220, 580), (400, 568)], 54),
    ([(560, 580), (720, 575)], 54),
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
    ("nha-co-hoa", "nha-doi-thong-2", [0], 3.2, 0, "day", [-92, -16, 92, 0], True, "giua"),
    ("nha-kinh", "nha-doi-thong-2", [1], 4.6, 0, "day", [-64, -14, 64, 0], True, "giua"),
    ("tram-cam-trai", "nha-doi-thong-2", [2], 4.2, 0, "day", [-70, -14, 70, 0], True, "giua"),
    ("choi-be", "nha-doi-thong-2", [3], 6.5, 0, "day", [-30, -10, 30, 0], True, "giua"),
    ("tram-kiem-lam", "nha-doi-thong", [2], 4.6, 0, "day", [-70, -14, 70, 0], True, "giua"),
    # neo ở mép sau sàn gỗ (chân hai cột tim): người đứng trên sàn vẽ trước khung, đứng sau thì khung mờ
    ("khung-checkin", "khung-checkin", [0], 2, 0, 64, None, True, "giua"),
]
VAT_THU_VIEN = [
    "thong-lon", "thong-lon-2", "thong-nho", "thong-nho-2", "duong-xi", "da-quy", "co-hoa-dai", "cam-tu-cau",
    "bui-tron-trang", "da-reu-lon", "da-reu", "da-chong", "da-cuoi", "da-cuoi-nho", "da-ke", "da-ke-2", "rao-go",
    "rao-go-doc", "coc-rao-go", "leu-cam", "leu-be", "leu-tron", "bep-lua-trai", "lua-trai", "khoi-lua-trai",
    "ghe-goc-cay", "ghe-khuc-go", "ghe-xep", "cot-den-long", "ngua", "mang-nuoc", "cuon-rom", "soc",
    "thuyen-go", "buom-vang", "buom-xanh", "co-lau", "sen", "sen-nho", "xe-khach", "bien-xe-buyt",
    "gon-nuoc-a", "gon-nuoc-b", "gon-nuoc-c", "chuon-chuon",
]
CAY = ("thong-lon", "thong-lon-2", "thong-nho", "thong-nho-2")
NHA = ("nha-co-hoa", "nha-kinh", "tram-kiem-lam", "tram-cam-trai", "choi-be", "xe-khach")


# ---------------------------------------------------------------- hình
def elip(cx, cy, rx, ry):
    yy, xx = np.mgrid[0:H, 0:W]
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1


def hcn(x0, y0, x1, y1):
    m = np.zeros((H, W), bool)
    m[max(0, y0):y1, max(0, x0):x1] = True
    return m


def lam_muot(pts, lan=4):
    """Cắt góc đường gấp khúc (Chaikin `lan` lần), giữ hai đầu: đường đất cong mềm thay vì gãy khúc."""
    p = np.array(pts, float)
    for _ in range(lan):
        q = [p[0]]
        for a, b in zip(p[:-1], p[1:]):
            q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        q.append(p[-1])
        p = np.array(q)
    return [tuple(int(round(v)) for v in d) for d in p]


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


THAC_MEP = (nhieu1(H, 9, HAT + 5) - 0.5) * 6, (nhieu1(H, 7, HAT + 6) - 0.5) * 6  # mép thác lượn ±3 ô


def thac_x(y):
    """Mép trái, phải của thác ở hàng y (xoè dần từ đỉnh vách tới chân, mép lượn)."""
    t = min(1.0, max(0.0, (y - VACH_TREN) / 190))
    return (round(THAC_TREN[0] - THAC_XOE * t + THAC_MEP[0][y]), round(THAC_TREN[1] + THAC_XOE * t + THAC_MEP[1][y]))


def mat_na_vuc():
    return meo(elip(*VUC_EL), 4, HAT + 11, 7)


def ve_nhan():
    lab = np.full((H, W), CO, np.uint8)
    for pts, r in DUONG_DO:
        lab[meo(duong(lam_muot(pts), r), 3, HAT + 21, 6)] = DAT_DO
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
    lab[hcn(*BON_HOA)] = BON
    x0, y0, x1, y1 = CAU_TREO_R
    lab[y0:y1, x0:x1] = CAU_TREO
    for x0, y0, x1, y1 in CAU_GO + BE_CA:
        lab[y0:y1, x0:x1] = VAN
    for x0, y0, x1, y1 in LONG_BE:
        lab[y0:y1, x0:x1] = HO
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
        """Vách đá hai tầng tự nhiên: khối đá lớn cỡ 100x56 ô không đều (Voronoi dẹt theo hướng lớp đá xiên), mỗi khối một
        bộ ba tông, mép trên và trái bắt sáng, mặt chéo dưới phải tối, ranh khối nâu than; trong khối có khe nứt mảnh thưa
        (Voronoi nhỏ, 1/3 số ranh) và lớp đá xiên đứt quãng; khe nứt rủ xuống, rêu và túm cỏ bám theo mảng trên mặt khối; mép
        cỏ đỉnh vách và gờ cỏ giữa, dây leo; đá cạnh thác ướt sẫm; chân vách rêu, sẫm, bóng trên nền và đá lở."""
        r = np.random.default_rng(HAT + 81)
        m = s.lab == VACH
        tl, tx = THAC_TREN[0] - THAC_XOE - 30, THAC_TREN[1] + THAC_XOE + 30
        nr = lam_mo(H, W, 6, HAT + 82)
        nm = lam_mo(H, W, 11, HAT + 84)
        ys, xs = np.where(m)
        c, sn = math.cos(GOC_LOP), math.sin(GOC_LOP)

        def voronoi(SX, SY, keo, hat):
            rr = np.random.default_rng(hat)
            ny, nx = H // SY + 2, W // SX + 3
            sy = np.arange(ny)[:, None] * SY + rr.uniform(3, SY - 3, (ny, nx))
            sx = (np.arange(nx)[None, :] - 1) * SX + rr.uniform(4, SX - 4, (ny, nx)) + (np.arange(ny)[:, None] % 2) * SX / 2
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
                    d = np.sqrt((u / keo) ** 2 + v ** 2)
                    moi = d < d1
                    d2 = np.where(moi, d1, np.minimum(d2, d))
                    id1 = np.where(moi, cy * nx + cx, id1)
                    u1, v1 = np.where(moi, u, u1), np.where(moi, v, v1)
                    d1 = np.where(moi, d, d1)
            return id1, d2 - d1, u1, v1, ny * nx

        id1, ranh, u1, v1, nk = voronoi(96, 56, 1.5, HAT + 85)
        idn, ranh_nho, _, _, _ = voronoi(30, 20, 1.3, HAT + 86)
        tang = (ys >= DAY_GO[xs]).astype(int)
        idk = id1 * 2 + tang  # khối không vắt qua gờ giữa
        idm = np.full((H, W), -1)
        idm[ys, xs] = idk
        pad = np.pad(idm, 8, constant_values=-1)

        def lech(dy, dx):
            return pad[8 + dy:8 + dy + H, 8 + dx:8 + dx + W][ys, xs]

        tren = (lech(-1, 0) != idk) | (lech(-2, 0) != idk) | (lech(-3, 0) != idk)
        tren6 = tren | (lech(-5, 0) != idk) | (lech(-7, 0) != idk)
        trai = (lech(0, -1) != idk) | (lech(0, -2) != idk)
        duoi = (lech(1, 0) != idk) | (lech(2, 0) != idk)
        phai = (lech(0, 1) != idk) | (lech(0, 2) != idk) | (lech(0, 3) != idk)
        nk *= 2
        bo = np.array([[mau(h) for h in t] for t in BO_DA_VACH])
        bo_uot = np.array([[mau(SAU_HON.get(h, h)) for h in t] for t in BO_DA_VACH])
        chon = r.choice(len(BO_DA_VACH), nk, p=[0.2, 0.5, 0.18, 0.12])
        lech_mat = r.uniform(-8, 10, nk)
        uot = (xs > tl) & (xs < tx)
        bang = np.where(uot[:, None, None], bo_uot[chon[idk]], bo[chon[idk]])  # (n, 3 tông, rgb)
        mat = (v1 + 0.45 * u1) > lech_mat[idk]  # mặt chéo dưới phải
        tong = np.where(mat, 2, 1)
        g = (-xs * sn + ys * c + (idk % 7)) % 11
        lop = (g < 1) & ~tren & (nr[ys, xs] > 0.5)  # lớp đá xiên đứt quãng
        nut = (ranh_nho < 1.2) & ((idn * 7919) % 3 == 0) & ~tren  # khe nứt mảnh trong khối
        tong = np.where(lop | nut, np.minimum(tong + 1, 2), tong)
        tong = np.where(r.random(len(ys)) < 0.012, 2, tong)
        tong = np.where(duoi | phai, 2, tong)
        tong = np.where(tren | trai, 0, tong)
        out = bang[np.arange(len(ys)), tong]
        out[nut & (tong == 2) & mat] = mau("#69675D")
        khe = ranh < 1.5
        out[khe] = mau("#44473A")
        out[(duoi | phai) & mat & ~khe & (lech(1, 1) != idk)] = mau("#69675D")
        # rêu, cỏ bám theo mảng trên mặt khối
        reu = ~khe & tren6 & (nm[ys, xs] > 0.62) & ~uot | (~khe & tren6 & uot & (nm[ys, xs] > 0.5))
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

    def cau_treo(s):
        """Cầu treo vắt qua suối: mặt cầu ván gỗ (mạch dọc mỗi 7 ô, mép sáng, mặt bên 3 ô sẫm, viền nâu đậm), bóng cầu trên
        nước, dây lan can sau võng 6 ô có dây treo mỗi 12 ô, cột gỗ hai đầu, mố đá; lan can trước là vật riêng."""
        x0, y0, x1, y1 = CAU_TREO_R
        hd = y1 - y0
        for x in range(x0, x1):
            for k in range(0, 4):
                s.dat(x, y1 + k, "#138A93" if k < 2 else "#22AEB0", SUOI)
            k7 = (x - x0) % 7
            for y in range(y0, y1):
                rr = y - y0
                c = "#804F2B" if k7 == 0 else ("#C68236" if k7 == 1 else "#A66E3C")
                if rr == 1 and k7:
                    c = "#E5A14D"
                if rr >= hd - 4:
                    c = "#804F2B" if rr < hd - 2 else "#603820"
                if rr in (0, hd - 1) or x in (x0, x1 - 1):
                    c = "#3F2E2B"
                s.rgb[y, x] = mau(c)
        for x in range(x0 + 4, x1 - 4):  # dây lan can sau
            yd = y0 - 13 + cau_treo_vong(x)
            s.dat(x, yd, "#F0BE59")
            s.dat(x, yd + 1, "#C68236")
            if (x - x0) % 12 == 6:
                for y in range(yd + 2, y0):
                    s.dat(x, y, "#C68236")
        for xc in (x0 + 1, x1 - 6):  # cột sau
            for y in range(y0 - 20, y0 + 2):
                for dx in range(5):
                    c = "#3F2E2B" if dx in (0, 4) or y in (y0 - 20, y0 + 1) else ("#C68236" if dx == 1 else (
                        "#804F2B" if dx == 3 else "#A66E3C"))
                    s.dat(xc + dx, y, c)
        for xm in (x0 + 2, x1 - 3):  # mố đá hai đầu
            s.hon_da(xm - 4, y1 + 2, 6, 4)
            s.hon_da(xm + 5, y1 + 3, 5, 3)

    def van(s):
        """Cầu gỗ chữ T và bè cá: ván 6 ô theo hướng đi (lối dọc ván ngang, đầu ngang và sàn bè ván dọc), mạch tối, mép sáng,
        viền nâu đậm, mép trước 2 ô sẫm; bóng ván 2 ô trên nước phía nam và phía đông; cọc gỗ dưới mép nam mỗi 26 ô; lồng lưới
        trên bè (lưới ô 6 trắng xám, mép bắc bóng) và phao thùng xanh dưới mép nam bè."""
        m_all = s.lab == VAN
        for x0, y0, x1, y1 in CAU_GO + BE_CA:
            m = np.zeros_like(m_all)
            m[y0:y1, x0:x1] = True
            m &= m_all
            t = (s.yy - y0) if (x1 - x0) < (y1 - y0) else (s.xx - x0)
            s.rgb[m] = mau("#A66E3C")
            s.rgb[m & (t % 6 == 1)] = mau("#C68236")
            s.rgb[m & (t % 6 == 0)] = mau("#804F2B")
        ho = s.lab == HO
        duoi1 = np.zeros_like(m_all)
        duoi1[:-1] = ho[1:]
        duoi2 = np.zeros_like(m_all)
        duoi2[:-2] = ho[2:]
        s.rgb[m_all & duoi2 & ~duoi1] = mau("#804F2B")
        s.rgb[m_all & duoi1] = mau("#603820")
        s.rgb[m_all & gan4(~m_all) & ~duoi1] = mau("#3F2E2B")
        for k, c in ((1, "#138A93"), (2, "#22AEB0")):  # bóng ván trên nước
            sb = np.zeros_like(m_all)
            sb[k:] = m_all[:-k]
            s.rgb[sb & ho] = mau(c)
            se = np.zeros_like(m_all)
            se[:, k:] = m_all[:, :-k]
            s.rgb[se & ho & ~sb] = mau(c)
        ys, xs = np.where(m_all & duoi1)
        for y, x in zip(ys, xs):
            if x % 26 == 5:
                for k in range(1, 7):
                    for dx in range(4):
                        c = "#3F2E2B" if dx in (0, 3) or k == 6 else ("#804F2B" if dx == 1 else "#603820")
                        s.dat(x + dx, y + k, c, HO)
                s.dem_them("cọc gỗ")
        for x0, y0, x1, y1 in LONG_BE:
            for y in range(y0, y1):
                for x in range(x0, x1):
                    if y == y0:
                        s.rgb[y, x] = mau("#138A93")
                    elif (x - x0) % 6 == 3 or (y - y0) % 6 == 3:
                        s.rgb[y, x] = mau("#D7D5D4")
            s.dem_them("lồng lưới")
        x0, y0, x1, y1 = BE_CA[1]
        for x in range(x0 + 6, x1 - 14, 24):
            for y in range(y1, y1 + 6):
                for xx in range(x, x + 14):
                    k = y - y1
                    c = "#098CD1" if k == 0 else ("#0770B1" if k < 4 else "#135378")
                    if xx in (x, x + 13):
                        c = "#3F2E2B"
                    elif xx == x + 3 and k < 3:
                        c = "#3299C7"
                    s.dat(xx, y, c, HO)
            for xx in range(x - 1, x + 15):
                s.dat(xx, y1 + 6, "#86E3D8", HO)

    def bon_hoa(s):
        """Bồn hoa trạm xe khách: đất sẫm có hạt, bờ đá viên 8 ô hai tông (mép trên sáng, mạch xám), viền ngoài xám sẫm."""
        m = s.lab == BON
        nr = lam_mo(H, W, 3, HAT + 121)
        s.rgb[m] = mau("#804F2B")
        s.rgb[m & (nr > 0.6)] = mau("#603820")
        bo = m & ~(np.roll(m, 3, 0) & np.roll(m, -3, 0) & np.roll(m, 3, 1) & np.roll(m, -3, 1))
        ys, xs = np.where(bo)
        out = np.empty((len(ys), 3), np.uint8)
        out[:] = mau("#D7D5D4")
        out[((xs + ys) // 8) % 2 == 0] = mau("#EADBBD")
        out[(xs % 8 == 0)] = mau("#A1A09B")
        s.rgb[ys, xs] = out
        s.rgb[m & gan4(~m)] = mau("#878378")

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
    """Khung `pha` (0..3) của thác trên hộp bao phần thác dưới đỉnh vách: dải tông dọc rộng 1-5 ô (trắng lụa, xanh nhạt, xanh
    ngọc nhạt, xanh), mỗi cột một hai vệt dài ngắn khác nhau trôi xuống 4 ô mỗi khung (chu kỳ 16 ô); mép thác xanh ngọc;
    môi nước bắt sáng ở đỉnh vách; dải bọt dày mỏng không đều ở gờ giữa."""
    y0, y1, x0, x1 = hop_thac(lab)
    sub = (lab == THAC)[y0:y1 + 1, x0:x1 + 1]
    h, w = sub.shape
    r = np.random.default_rng(HAT + 91)
    tong, vet = [], []
    while len(tong) < w:
        t = TONG_THAC[int(r.choice(4, p=[0.42, 0.3, 0.18, 0.1]))]
        for _ in range(int(r.integers(1, 6))):
            tong.append(t)
            ds = [(int(r.integers(0, CHU_KY)), int(r.integers(2, 9)))]
            if r.random() < 0.6:
                ds.append((int(r.integers(0, CHU_KY)), int(r.integers(1, 4))))
            vet.append(ds)
    a = np.zeros((h, w, 4), np.uint8)
    for x in range(w):
        for y in range(h):
            if not sub[y, x]:
                continue
            c = tong[x]
            q = (y - 4 * pha) % CHU_KY
            if any((q + l) % CHU_KY < d for l, d in vet[x]):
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
        for k in range(-2, 3 + (x * 7 + pha) % 3):
            y = g + k
            if 0 <= y < h and sub[y, x] and not mep1[y, x]:
                c = "#F6F2E8" if k < 2 else ("#B2E7F7" if (x + pha) % 3 else "#F6F2E8")
                a[y, x, :3] = mau(c)
    return a


def hop_bot(lab):
    y0, y1, x0, x1 = hop_thac(lab)
    return y1 - 10, y1 + 26, x0 - 16, x1 + 16


def bot_anh(lab, pha):
    """Khung `pha` (0..2) bọt chân thác: dải bọt trắng dày sát chân thác (cụm tròn, đáy xanh nhạt), vệt bọt loang ra vực,
    hạt nước bắn; chỉ trên nước vực và chân thác."""
    by0, by1, bx0, bx1 = hop_bot(lab)
    ok = np.isin(lab[by0:by1, bx0:bx1], (VUC, THAC))
    h, w = ok.shape
    a = np.zeros((h, w, 4), np.uint8)
    r = np.random.default_rng(HAT + 101 + pha)

    def cham(x, y, c):
        if 0 <= y < h and 0 <= x < w and ok[y, x]:
            a[y, x, :3] = mau(c)
            a[y, x, 3] = 255

    for _ in range(46):
        cx = int(r.integers(10, w - 10))
        cy = int(r.integers(4, 18))
        rr = int(r.integers(3, 10))
        for dy in range(-rr, rr + 1):
            for dx in range(-rr, rr + 1):
                if dx * dx + dy * dy * 1.8 <= rr * rr:
                    cham(cx + dx, cy + dy, "#F6F2E8" if dy < rr / 3 else "#B2E7F7")
    for _ in range(14):  # vệt bọt loang
        x, y, dai = int(r.integers(0, w - 10)), int(r.integers(18, h - 2)), int(r.integers(4, 10))
        for i in range(dai):
            cham(x + i, y, "#F6F2E8" if 0 < i < dai - 1 else "#86E3D8")
    for _ in range(50):  # hạt nước bắn
        y, x = int(r.integers(0, h)), int(r.integers(0, w))
        if a[y, x, 3] == 0:
            cham(x, y, "#F6F2E8")
    return a


def hop_suong(lab):
    y0, y1, x0, x1 = hop_thac(lab)
    return y1 - 90, y1 + 36, x0 - 80, x1 + 80


def suong_anh(lab, pha):
    """Khung `pha` (0..3) sương bay quanh chân thác: 30 đám sương nhỏ (lõi trắng lụa, rìa xanh nhạt) bốc lên 4 ô mỗi khung,
    dạt ra hai bên; dày ở hai mép thác, thưa dần ra xa."""
    sy0, sy1, sx0, sx1 = hop_suong(lab)
    h, w = sy1 - sy0, sx1 - sx0
    a = np.zeros((h, w, 4), np.uint8)
    r = np.random.default_rng(HAT + 111)
    y0, y1, x0, x1 = hop_thac(lab)
    for _ in range(30):
        ben = 1 if r.random() < 0.5 else -1
        bx = (x0 - sx0 if ben < 0 else x1 - sx0) + ben * int(abs(r.normal(0, 26)))
        by = h - 30 - int(r.integers(0, 50))
        ph = int(r.integers(0, 4))
        k = (pha + ph) % 4
        x, y = bx + ben * k * 2, by - k * 4
        rr = int(r.integers(2, 5)) - (k == 3)
        for dy in range(-rr, rr + 1):
            for dx in range(-rr - 1, rr + 2):
                if dx * dx * 0.7 + dy * dy * 1.6 > rr * rr:
                    continue
                yy, xx = y + dy, x + dx
                if 0 <= yy < h and 0 <= xx < w:
                    rim = dx * dx * 0.7 + dy * dy * 1.6 > (rr - 1) ** 2
                    a[yy, xx, :3] = mau("#B2E7F7" if rim else "#F6F2E8")
                    a[yy, xx, 3] = 255
    return a


def cau_treo_vong(x):
    """Độ võng (ô) của dây lan can cầu treo ở cột x (mặt cầu phẳng theo vùng đi được)."""
    x0, _, x1, _ = CAU_TREO_R
    t = min(1.0, max(0.0, (x - x0) / (x1 - x0)))
    return round(6 * math.sin(math.pi * t))


def lan_can_treo():
    """Lan can trước của cầu treo: dây thừng võng 2 ô sáng tối, dây treo đứng mỗi 12 ô xuống mép trước mặt cầu, cột gỗ hai
    đầu cao 20 ô. Đáy hình (neo) là hàng ngay dưới mặt cầu: người đứng trên cầu vẽ trước lan can này, đứng dưới thì sau.
    Đặt ở cho_lan_can()."""
    x0, y0, x1, y1 = CAU_TREO_R
    w = x1 - x0 + 8
    nen = 22  # hàng của mép trước mặt cầu (y1 - 1)
    a = np.zeros((nen + 1, w, 4), np.uint8)

    def ve_(x, y, c):
        if 0 <= y <= nen and 0 <= x < w:
            a[y, x, :3] = mau(c)
            a[y, x, 3] = 255

    for x in range(4, w - 4):
        yd = nen - 13 + cau_treo_vong(x0 + x - 4)
        ve_(x, yd, "#F0BE59")
        ve_(x, yd + 1, "#C68236")
        if (x - 4) % 12 == 6:
            for y in range(yd + 2, nen):
                ve_(x, y, "#C68236")
    for xc in (2, w - 7):
        for y in range(nen - 20, nen + 1):
            for dx in range(5):
                c = "#3F2E2B" if dx in (0, 4) or y == nen else ("#C68236" if dx == 1 else ("#804F2B" if dx == 3 else "#A66E3C"))
                if y == nen - 20 and dx in (1, 2, 3):
                    c = "#E5A14D"
                ve_(xc + dx, y, c)
    return vien(a)


def cho_lan_can():
    """Điểm neo của lan can trước cầu treo trên map (giữa đáy hình viền = hàng y1, cột giữa cầu)."""
    x0, y0, x1, y1 = CAU_TREO_R
    return x0 - 5 + (x1 - x0 + 10) // 2, y1


def vat_code(lab):
    """Vật động vẽ code của map: thác (4 khung, 8 khung/giây), bọt chân thác (3 khung), sương (4 khung, 4 khung/giây),
    lan can trước cầu treo."""
    return {
        "thac-bac": ([thac_anh(lab, p) for p in range(4)], 8, "day", None, False),
        "bot-thac": ([bot_anh(lab, p) for p in range(3)], 4, "day", None, False),
        "suong-thac": ([suong_anh(lab, p) for p in range(4)], 4, "day", None, False),
        "lan-can-cau-treo": ([lan_can_treo()], 0, "day", None, False),
    }


def cho_thac(lab, bang):
    """Chỗ đặt vật thác, bọt, sương (giữa đáy hộp bao) cho khớp đúng ô vùng thác."""
    y0, y1, x0, x1 = hop_thac(lab)
    by0, by1, bx0, bx1 = hop_bot(lab)
    sy0, sy1, sx0, sx1 = hop_suong(lab)

    def giua(id_, x):
        return x + bang[id_]["khung"][0][2] // 2

    return {"thac-bac": (giua("thac-bac", x0), y1), "bot-thac": (giua("bot-thac", bx0), by1 - 1),
            "suong-thac": (giua("suong-thac", sx0), sy1 - 1)}


# ---------------------------------------------------------------- đặt vật
def bo_ho(lab, x):
    """Hàng y đầu tiên của nước hồ ở cột x."""
    return int(np.argmax(lab[:, x] == HO))


def rao_khung(dv, cfg, n_doc, bo_truoc=(), cong_doc=None):
    """Rào gỗ quanh một sân: rao-go mặt sau ở y0 và mặt trước ở y0 + n_doc nhịp (bỏ các đoạn trong `bo_truoc` làm cổng),
    rào dọc hai bên ở cột góc x0, x1 (nhịp RAO_DOC_CACH ô); `cong_doc`: (bên, nhịp) thay nhịp đó bằng cột đứng riêng làm cổng."""
    y1 = cfg["y0"] + n_doc * RAO_DOC_CACH
    for x in cfg["ngang"]:
        dv("rao-go", x, cfg["y0"])
        if x not in bo_truoc:
            dv("rao-go", x, y1)
    for ben, x in (("trai", cfg["x0"]), ("phai", cfg["x1"])):
        for k in range(1, n_doc + 1):
            dv("coc-rao-go" if cong_doc == (ben, k) else "rao-go-doc", x, cfg["y0"] + k * RAO_DOC_CACH)


def bo_tri(lab, bang):
    """Đặt vật. Thông dồn ra rìa: trên đỉnh vách, gờ giữa vách, chân vách hai bên vực, hai mép map, sau nhà; bờ đá quanh vực,
    đường đất đỏ, bờ hồ, cầu gỗ, sân cắm trại để trống cho người đứng câu, đi lại; đồ nhỏ gom cụm có nghĩa: dương xỉ chân
    vách, cẩm tú cầu quanh khung check-in và bồn hoa, dã quỳ ven đường, đá rêu bờ suối, ghế quanh lửa trại, máng và rơm trong
    bãi ngựa, đèn lồng ở trại và đầu cầu gỗ, lau sậy ven hồ."""
    v = []

    def dv(id_, x, y, lat=False):
        v.append({"id": id_, "x": int(x), "y": int(y), "lat": bool(lat)})

    # thác, bọt, sương
    for id_, (x, y) in cho_thac(lab, bang).items():
        dv(id_, x, y)
    # rừng thông trên đỉnh đồi (gốc trên mép vách)
    for x, y, id_, lat in [(40, 34, "thong-lon", False), (150, 30, "thong-lon-2", True), (262, 36, "thong-lon", True),
                           (372, 32, "thong-lon-2", False), (470, 36, "thong-nho", False), (760, 36, "thong-nho-2", True),
                           (850, 30, "thong-lon", False), (960, 34, "thong-lon-2", True), (1075, 30, "thong-lon", True),
                           (1180, 36, "thong-lon-2", False), (1262, 34, "thong-nho", True)]:
        dv(id_, x, y, lat)
    # thông, dương xỉ trên gờ giữa vách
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
    # chân vách: dương xỉ hai bên thác, đá rêu, đá lở
    dv("duong-xi", 472, 236)
    dv("duong-xi", 752, 236, True)
    dv("co-hoa-dai", 503, 226)
    dv("duong-xi", 120, 280, True)
    dv("da-reu", 418, 262)
    dv("da-chong", 800, 258, True)
    for id_, x, lat in [("da-chong", 72, False), ("da-reu", 304, True), ("da-cuoi", 1130, False), ("da-reu", 1214, True)]:
        dv(id_, x, Y_DAY[x] + 10, lat)
    # bờ vực: đá rêu ở hai đầu, cụm đá cuội
    dv("da-reu-lon", 372, 330)
    dv("da-cuoi", 846, 362, True)
    # khung check-in trái tim (mép đông bờ vực), cẩm tú cầu hai bên
    dv("khung-checkin", 862, 290)
    dv("cam-tu-cau", 812, 296)
    dv("cam-tu-cau", 912, 300, True)
    dv("bui-tron-trang", 935, 290)
    # nhà kính, nhà gỗ Cô Hoa, vườn dâu rào gỗ kín (cổng ở góc trái mặt trước, nhìn ra nhánh đường đất đỏ)
    dv("nha-kinh", 940, 400)
    dv("nha-co-hoa", 1106, 412)
    dv("cam-tu-cau", 1224, 420, True)
    dv("da-quy", 862, 410)
    rao_khung(dv, RAO_VUON, 3, bo_truoc=(RAO_VUON["ngang"][0],))
    dv("cam-tu-cau", 1216, 470)
    dv("da-quy", 1214, 540, True)
    dv("da-quy", 866, 552)
    # bồn hoa và trạm xe khách (xe khách đậu ở cổng phải, nửa ngoài mép map)
    for id_, x, lat in [("cam-tu-cau", 1028, False), ("da-quy", 1066, False), ("cam-tu-cau", 1104, True),
                        ("bui-tron-trang", 1138, False), ("cam-tu-cau", 1172, True)]:
        dv(id_, x, BON_HOA[3] - 3, lat)
    dv("bien-xe-buyt", 1228, 606)
    dv("xe-khach", 1262, 752)
    # bờ suối: đá rêu, dương xỉ, cỏ hoa
    for id_, x, y, lat in [("da-reu", 538, 452, True), ("duong-xi", 652, 448, True), ("co-hoa-dai", 600, 492, False),
                           ("da-cuoi-nho", 594, 512, False), ("da-reu", 418, 508, False), ("co-hoa-dai", 412, 540, True),
                           ("da-chong", 560, 540, False), ("duong-xi", 392, 612, True), ("da-reu", 424, 806, False),
                           ("duong-xi", 578, 806, True), ("da-chong", 504, 894, False), ("co-hoa-dai", 650, 912, True),
                           ("da-cuoi", 546, 1004, False), ("da-quy", 680, 1004, True)]:
        dv(id_, x, y, lat)
    # ven đường đất đỏ: dã quỳ, cỏ hoa, bụi
    for id_, x, y, lat in [("da-quy", 300, 410, False), ("da-quy", 330, 432, True), ("co-hoa-dai", 182, 470, False),
                           ("da-quy", 690, 470, False), ("da-quy", 812, 520, True), ("bui-tron-trang", 820, 552, False),
                           ("da-quy", 640, 548, True), ("co-hoa-dai", 285, 620, False), ("da-quy", 650, 642, False),
                           ("co-hoa-dai", 612, 656, True), ("bui-tron-trang", 884, 762, False), ("da-quy", 716, 884, True),
                           ("da-quy", 904, 1002, False), ("bui-tron-trang", 912, 1052, True)]:
        dv(id_, x, y, lat)
    # trạm kiểm lâm (mép trái)
    dv("tram-kiem-lam", 122, 505)
    dv("cot-den-long", 206, 500)
    # khu cắm trại: trạm cắm trại, 3 lều, bếp lửa trại có lửa và khói, ghế khúc gỗ, gốc cây, ghế xếp quanh lửa, cột đèn lồng
    dv("tram-cam-trai", 130, 805)
    dv("leu-cam", 136, 905)
    dv("leu-be", 212, 892, True)
    dv("leu-tron", 330, 915)
    dv("bep-lua-trai", 240, 980)
    dv("lua-trai", 240, 981)
    dv("khoi-lua-trai", 242, 944)
    for id_, x, y, lat in [("ghe-khuc-go", 240, 1012, False), ("ghe-goc-cay", 196, 988, False), ("ghe-goc-cay", 284, 990, False),
                           ("ghe-xep", 180, 955, False), ("ghe-xep", 300, 958, True)]:
        dv(id_, x, y, lat)
    dv("cot-den-long", 88, 952)
    dv("cot-den-long", 372, 962)
    # bãi ngựa: rào gỗ 4 mặt (cổng ở nhịp thứ 3 rào trái, nhìn ra đường xuống hồ), máng nước, cuộn rơm
    rao_khung(dv, RAO_NGUA, 4, cong_doc=("trai", 3))
    dv("mang-nuoc", 962, 832)
    dv("cuon-rom", 1096, 830)
    dv("cuon-rom", 1074, 846, True)
    # hồ thông: lau sậy ven bờ, chòi trên bè cá, thuyền gỗ neo cạnh cầu gỗ, đèn lồng đầu cầu
    for x in (118, 160, 205, 452, 500, 698, 1056, 1100, 1146, 1192):
        dv("co-lau", x, bo_ho(lab, x) + 10, x % 3 == 0)
    dv("choi-be", 274, 1342)
    dv("thuyen-go", 996, 1268)
    dv("cot-den-long", 776, 1338)
    dv("cot-den-long", 934, 1338)
    # rừng thông hai mép map và cây điểm giữa
    for id_, x, y, lat in [("thong-lon", 22, 300, False), ("thong-nho", 50, 372, True), ("thong-lon-2", 20, 412, False),
                           ("thong-lon", 24, 590, True), ("thong-nho-2", 62, 650, False), ("thong-lon-2", 22, 712, True),
                           ("thong-lon", 26, 872, False), ("thong-nho", 54, 946, True), ("thong-lon-2", 22, 1012, False),
                           ("thong-lon", 40, 1100, True), ("thong-nho-2", 20, 1190, False),
                           ("thong-lon", 1255, 342, True), ("thong-lon-2", 1262, 452, False), ("thong-nho", 1258, 548, True),
                           ("thong-lon", 1256, 842, False), ("thong-lon-2", 1196, 880, True), ("thong-nho-2", 1252, 930, False),
                           ("thong-lon", 1210, 1000, True), ("thong-nho", 1262, 1060, False), ("thong-lon-2", 1240, 1130, True),
                           ("thong-nho-2", 330, 652, True), ("thong-nho", 420, 992, False), ("thong-nho-2", 382, 1052, True),
                           ("thong-nho", 1000, 1040, False), ("thong-lon-2", 1160, 1090, False)]:
        dv(id_, x, y, lat)
    for id_, x, y, lat in [("da-reu", 482, 1062, False), ("co-hoa-dai", 524, 1040, True), ("cam-tu-cau", 1062, 1012, False),
                           ("cam-tu-cau", 1108, 1110, True), ("duong-xi", 1150, 1000, False), ("bui-tron-trang", 70, 520, False),
                           ("duong-xi", 96, 700, True)]:
        dv(id_, x, y, lat)
    # gợn nước động: vực, suối, hồ
    gon = ["gon-nuoc-a", "gon-nuoc-b", "gon-nuoc-c"]
    for i, (x, y) in enumerate([(470, 300), (560, 352), (700, 340), (752, 300), (640, 378), (520, 270), (580, 440),
                                (515, 520), (460, 620), (470, 780), (540, 862), (606, 960), (616, 1044)]):
        dv(gon[i % 3], x, y)
    r = np.random.default_rng(HAT + 131)
    d_van = cv2.distanceTransform((lab != VAN).astype(np.uint8), cv2.DIST_L2, 5)
    d_bo = cv2.distanceTransform((lab == HO).astype(np.uint8), cv2.DIST_L2, 5)
    n = 0
    while n < 16:
        x, y = int(r.integers(20, W - 20)), int(r.integers(1120, H - 6))
        if lab[y, x] == HO and d_bo[y, x] > 20 and d_van[y, x] > 30:
            dv(gon[n % 3], x, y)
            n += 1
    return v


# hình phẳng dán thẳng vào nền: (id, x, y, lật)
DAN = [("sen", 560, 1192, False), ("sen-nho", 690, 1234, True), ("sen-nho", 470, 1164, False), ("sen", 1120, 1400, True),
       ("sen-nho", 160, 1296, False), ("sen-nho", 1150, 1318, True), ("sen-nho", 640, 1420, False)]

NPC = [
    {"id": "chi-thao", "x": 812, "y": 340, "huong": "phai", "viec": "chup-anh"},
    {"id": "bac-lam", "x": 240, "y": 520, "huong": "xuong", "viec": "doi-rac"},
    {"id": "co-hoa", "x": 915, "y": 600, "huong": "xuong", "viec": "ban-moi-dau"},
    {"id": "anh-kiet", "x": 130, "y": 825, "huong": "phai", "viec": "ban-do-cam-trai"},
    {"id": "chu-ba", "x": 1030, "y": 978, "huong": "xuong", "viec": "cho-thue-ngua"},
    # bác tài lùi khỏi cổng xe khách (vùng x từ 1236): chỗ người chơi đứng chéo trước mặt bác (cách 28 ô sang phải, choi.js
    # diToiNpc) phải còn ngoài vùng cổng, không thì bấm bác hay phím H (bác thu mua cá) là bị xe chở về phố
    {"id": "bac-tai-xe-khach-doi", "x": 1180, "y": 612, "huong": "trai", "viec": "dung-cho-xe"},
]
CON_VAT = [
    {"loai": "ngua", "duong": [[1000, 862], [1070, 872], [1050, 912]], "tocDo": 5},
    {"loai": "ngua", "duong": [[1072, 838], [992, 846], [1030, 904]], "tocDo": 4},
    {"loai": "soc", "duong": [[1190, 300], [1235, 318], [1214, 340], [1182, 326]], "tocDo": 16},
    {"loai": "buom-vang", "duong": [[1040, 560], [1100, 540], [1160, 566], [1090, 590]], "tocDo": 14},
    {"loai": "buom-vang", "duong": [[300, 420], [360, 400], [340, 452]], "tocDo": 14},
    {"loai": "buom-xanh", "duong": [[820, 262], [880, 246], [930, 280], [860, 302]], "tocDo": 12},
    {"loai": "buom-xanh", "duong": [[240, 1060], [320, 1030], [300, 1090]], "tocDo": 12},
    {"loai": "chuon-chuon", "duong": [[520, 360], [640, 350], [700, 380], [580, 390]], "tocDo": 18},
    {"loai": "chuon-chuon", "duong": [[470, 600], [520, 640], [430, 680]], "tocDo": 18},
    {"loai": "chuon-chuon", "duong": [[600, 1180], [700, 1150], [760, 1200]], "tocDo": 18},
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
    (nước hồ cách sàn bè không quá 40 ô, gồm hai lồng lưới)."""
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


# ---------------------------------------------------------------- đo sức chứa
CACH_NGUOI = 46  # ô: hai người đứng câu kề nhau
TAM_CAU = 30     # ô: chân cách mép nước không quá chừng này là câu được
BO = 12          # ô: chỗ đứng cách nước không quá chừng này tính là bờ câu


def mat_na_di(lab, vat_lib, vat, npc):
    """Ô đứng được thật: vùng đi được trừ hộp chặn của vật và chỗ NPC đứng (hộp 28x12 quanh chân)."""
    di = mat_na_gioi_han(lab)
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


def cho_dung(m):
    """Chỗ đứng câu: tham lam theo thứ tự quét, mỗi chỗ cách mọi chỗ khác ít nhất CACH_NGUOI."""
    ys, xs = np.where(m)
    cho, luoi = [], {}
    for y, x in sorted(zip(ys.tolist(), xs.tolist()), key=lambda t: (t[1], t[0])):
        k = (x // CACH_NGUOI, y // CACH_NGUOI)
        if any(math.hypot(x - a, y - b) < CACH_NGUOI for dx in (-1, 0, 1) for dy in (-1, 0, 1)
               for a, b in luoi.get((k[0] + dx, k[1] + dy), [])):
            continue
        luoi.setdefault(k, []).append((x, y))
        cho.append((x, y))
    return cho


LOI = {  # lối cần đo bề rộng: (hướng lối, x0, x1, y0, y1) hộp quanh lối
    "đường chính từ cổng xe khách tới đầu cầu treo": ("ngang", 566, 1240, 560, 790),
    "đường xuống hồ": ("doc", 690, 960, 720, 1040),
    "đường lên vực": ("doc", 640, 860, 420, 690),
}


def do_suc_chua(lab, di):
    """Số đo cho 20-30 người: bờ câu theo từng chỗ câu, chỗ đứng câu cách nhau CACH_NGUOI, ô câu được, bề rộng lối."""
    vn = vung_nuoc(lab)
    tat_ca = np.zeros_like(di)
    for m in vn.values():
        tat_ca |= m
    dist = cv2.distanceTransform((~tat_ca).astype(np.uint8), cv2.DIST_L2, 5)
    bo = di & (dist <= BO)

    def gan(m):
        return cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5) <= BO

    van_ho = np.zeros_like(di)
    for x0, y0, x1, y1 in CAU_GO:
        van_ho[y0:y1, x0:x1] = True
    doan = {
        "bờ vực": bo & gan(vn["vuc-thac"]),
        "bờ suối, đá kê": bo & gan(vn["suoi"]) & ~gan(vn["vuc-thac"]) & (lab != CAU_TREO),
        "cầu treo": bo & (lab == CAU_TREO),
        "bờ hồ": bo & gan(vn["ho-thong"]) & (lab != VAN),
        "cầu gỗ chữ T": bo & van_ho,
        "bè cá": bo & gan(vn["be-ca"]) & (lab == VAN) & ~van_ho,
    }
    cho = {k: len(cho_dung(m)) for k, m in doan.items()}
    trong = cv2.distanceTransform(np.pad(di, 1, mode="edge").astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1]
    lop = {}
    for ten, (huong, x0, x1, y0, y1) in LOI.items():
        o = trong[y0:y1, x0:x1]
        rong = o.max(0) if huong == "ngang" else o.max(1)  # đường tròn lớn nhất đặt được trên từng cột (hàng) của lối
        i = int(rong.argmin())
        lop[ten] = round(2 * float(rong[i])), ((x0 + i, y0 + int(o[:, i].argmax())) if huong == "ngang"
                                             else (x0 + int(o[i].argmax()), y0 + i))
    n, _, st, _ = cv2.connectedComponentsWithStats(di.astype(np.uint8), connectivity=4)
    vung = sorted((int(a) for a in st[1:, cv2.CC_STAT_AREA]), reverse=True)
    return dict(doan={k: int(m.sum()) for k, m in doan.items()}, cho=cho, o_cau_duoc=int((di & (dist <= TAM_CAU)).sum()),
                lop=lop, di=int(di.sum()), vung=vung)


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


def anh_va_cham(canh, di_duoc, nuoc, vat, vat_lib):
    """Ảnh soi dữ liệu: vùng đi được (vàng, lỗ cam), 4 loại nước, hộp chặn vật (đỏ), NPC (tím), cổng, spawn."""
    soi = canh.copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    mau_nuoc = {"vuc-thac": (255, 60, 200, 130), "suoi": (40, 200, 120, 120), "ho-thong": (40, 120, 255, 110),
                "be-ca": (20, 30, 160, 150)}
    for p in di_duoc:
        d.polygon([tuple(q) for q in p["ngoai"]], fill=(255, 240, 120, 90), outline=(255, 200, 0, 255))
        for lo in p["lo"]:
            d.polygon([tuple(q) for q in lo], fill=(0, 0, 0, 0), outline=(255, 120, 0, 255))
    for w_ in nuoc:
        d.polygon([tuple(q) for q in w_["poly"]], fill=mau_nuoc[w_["loai"]])
    for o in vat:
        c = vat_lib[o["id"]]["chan"]
        if c:
            x0, x1 = (-c[2], -c[0]) if o["lat"] else (c[0], c[2])
            d.rectangle([o["x"] + x0, o["y"] + c[1], o["x"] + x1, o["y"] + c[3]], outline=(255, 0, 0, 255))
    for n in NPC:
        d.ellipse([n["x"] - 6, n["y"] - 6, n["x"] + 6, n["y"] + 6], fill=(150, 60, 220, 255))
    for c in CONG:
        x, y, w, h = c["vung"]
        d.rectangle([x, y, x + w, y + h], outline=(200, 0, 255, 255), width=2)
    d.ellipse([SPAWN[0] - 7, SPAWN[1] - 7, SPAWN[0] + 7, SPAWN[1] + 7], outline=(255, 0, 0, 255), width=3)
    soi.alpha_composite(ov)
    return soi


def main(tam=None):
    lab = ve_nhan()
    _, bang_rieng, muc_rieng = dung_atlas(VAT_RIENG, vat_code(lab), giu=DOI_THONG)
    at, bang = gop_atlas(muc_rieng, bang_rieng, VAT_THU_VIEN)
    ghi_atlas(DOI_THONG, at, bang)
    atlas = Image.fromarray(at)
    # nền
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
    # mặt đá kê đi được: các phiến cộng khe giữa hai phiến kề nhau (đóng hình 11x11), để dải đi qua suối liền và đủ dày cho
    # hộp chân của game ở mọi chỗ
    ke = np.zeros((H, W), np.uint8)
    for id_, x, y in DA_KE_DS:
        fx, fy, fw, fh = bang[id_]["khung"][0]
        nx, ny = bang[id_]["neo"]
        ys, xs = np.where(at[fy:fy + fh, fx:fx + fw, 3] > 0)
        ke[ys + y - ny, xs + x - nx] = 1
    ke = cv2.morphologyEx(ke, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    ke = cv2.dilate(ke, np.ones((9, 1), np.uint8)) > 0  # nới 4 ô trên dưới: chân đứng mép đá vẫn tính trên đá
    lab[ke & (lab == SUOI)] = DA_KE
    n.vach()
    n.suoi_dinh()
    n.cau_treo()
    n.van()
    n.bon_hoa()
    dan_phang(n.rgb, DAN, bang, atlas)
    vat = bo_tri(lab, bang)
    lx, ly = cho_lan_can()
    vat.append({"id": "lan-can-cau-treo", "x": lx, "y": ly, "lat": False})
    o = next(o for o in vat if o["id"] == "thac-bac")  # thác vẽ vào nền ở khung 0 (vật động phủ đúng ô thác)
    dan_phang(n.rgb, [("thac-bac", o["x"], o["y"], False)], bang, atlas)
    # bóng đổ vật đứng (trừ nhà, rào, xe)
    for o in vat:
        c = bang[o["id"]]["chan"]
        if not c or o["id"] in NHA or o["id"].startswith(("rao-go", "coc-rao")):
            continue
        rx = max(6, (c[2] - c[0]) // 2 + (8 if o["id"] in CAY else 4))
        n.bong(o["x"] + 2, o["y"] - 2, rx, max(3, rx // 3), tren=TREN_BONG, them=BONG_DOI)
    nen = n.rgb
    manh = cat_manh(nen, DOI_THONG / "nen")
    di_duoc, nuoc = du_lieu_va_cham(lab)
    data = {
        "id": "doi-thong-thac-bac", "ten": "Đồi Thông Thác Bạc", "o": O,
        "kichThuoc": {"w": W, "h": H},
        "spawn": {"x": SPAWN[0], "y": SPAWN[1], "huong": "trai"},
        "nen": manh,
        "vat": vat,
        "diDuoc": di_duoc,
        "nuoc": nuoc,
        "npc": NPC,
        "conVat": CON_VAT,
        "cong": CONG,
    }
    (DOI_THONG / "doi-thong-thac-bac.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")),
                                                       encoding="utf-8")
    # ảnh duyệt
    xem = DOI_THONG / "xem"
    xem.mkdir(parents=True, exist_ok=True)
    for f in xem.glob("*.png"):
        f.unlink()
    canh = ghep_canh(nen, vat, bang, atlas, CON_VAT)
    canh.save(xem / "map-toan-canh.png", optimize=True)
    kx, ky = KHUNG_MAU
    khung = canh.crop((kx, ky, kx + 960, ky + 540))
    khung.resize((1920, 1080), Image.NEAREST).save(xem / "map-goc-x2.png", optimize=True)
    anh_va_cham(canh, di_duoc, nuoc, vat, bang).save(xem / "map-va-cham.png", optimize=True)
    if tam:
        tam.mkdir(parents=True, exist_ok=True)
        nguoi = [(812, 342), (862, 298), (485, 566), (742, 500), (430, 336), (660, 424), (300, 520)]
        dat_nguoi(khung.copy(), 1, nguoi, kx, ky).save(tam / "doi-thong-mau-x1.png", optimize=True)
        dat_nguoi(khung.resize((1920, 1080), Image.NEAREST), 2, nguoi, kx, ky).save(tam / "doi-thong-mau-x2.png", optimize=True)
        for ten, (ax, ay), ng in (("cam-trai", (0, 640), [(130, 840), (240, 1035), (460, 704), (380, 900)]),
                                  ("bai-ngua", (320, 560), [(1030, 990), (1180, 660), (880, 720), (800, 880)]),
                                  ("ho", (160, 996), [(855, 1200), (320, 1250), (860, 1330), (600, 1090), (280, 1370)]),
                                  ("cong-phai", (320, 420), [(1210, 640), (960, 640), (700, 700), (466, 706), (920, 620)])):
            k2 = canh.crop((ax, ay, ax + 960, ay + 540))
            dat_nguoi(k2.resize((1920, 1080), Image.NEAREST), 2, ng, ax, ay).save(tam / f"doi-thong-{ten}-x2.png", optimize=True)
    so_dinh = sum(len(p["ngoai"]) + sum(len(lo) for lo in p["lo"]) for p in di_duoc)
    print("atlas", at.shape[1], "x", at.shape[0], "vật", len(bang), "; nền", len(manh), "mảnh; vật đặt", len(vat),
          "; diDuoc", len(di_duoc), "vùng", so_dinh, "đỉnh; nước", len(nuoc), "đa giác", sorted({w_["loai"] for w_ in nuoc}))
    print("số màu nền", len(np.unique(nen.reshape(-1, 3), axis=0)))
    nhom = {}
    for o in vat:
        k = "cây" if o["id"] in CAY else ("gợn nước" if o["id"].startswith("gon-nuoc") else (
            "nhà, xe" if o["id"] in NHA else ("rào" if o["id"].startswith(("rao-go", "coc-rao")) else "đồ nhỏ, đá, hoa")))
        nhom[k] = nhom.get(k, 0) + 1
    print("vật theo nhóm:", nhom, "; hình phẳng dán nền", len(DAN) + len(DA_KE_DS) + 1)
    print("chi tiết nền:", ", ".join(f"{k} {v}" for k, v in n.dem.items()))
    di = mat_na_di(lab, bang, vat, NPC)
    sc = do_suc_chua(lab, di)
    print("bờ câu (ô đứng được cách nước không quá", BO, "ô):", sum(sc["doan"].values()), sc["doan"])
    print("chỗ câu cách", CACH_NGUOI, "ô:", sum(sc["cho"].values()), sc["cho"], "; ô câu được", sc["o_cau_duoc"])
    print("lối rộng tối thiểu:", "; ".join(f"{k} {v[0]} ô tại {v[1]}" for k, v in sc["lop"].items()),
          "; ô đứng được", sc["di"], "; vùng đi được rời nhau (ô):", sc["vung"])


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
