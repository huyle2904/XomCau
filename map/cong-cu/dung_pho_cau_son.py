"""Dựng map Phố Cầu Son ở lưới 960x540 (1 ô = 1 pixel nhân vật, người cao khoảng 57 ô), map 1792x1024 ô theo phác thảo
map/phac-thao/pho-cau-son.json (bố cục đã duyệt; dãy phố và hồ dịch xuống 16 ô để chung cư 4 tầng vừa mép trên).

Khu: dãy phố cửa hàng mép trên (trạm xe buýt, 5 nhà ống, chung cư cũ có vườn nhỏ, showroom xe), phố đi bộ lát gạch chạy ngang,
Hồ Son có lối dạo lát đá, đảo tháp và Cầu Son (trái giữa), quảng trường có sân đá tròn và đài phun nước (phải giữa), bến xe khách
(mép phải, cổng sang Đồi Thông), đường ven sông có lan can bờ kè, quầy Cá Phố, bến tàu buýt sông, Cầu Phố thép có rào "đang sửa",
sông tới mép dưới map.

Nền vẽ thẳng trên lưới bằng code: gạch lát đỏ cam 14x7 so le có dải gạch xếp dọc ở mép vùng gạch, nắp cống, vệt bóng tán cây,
bậc thềm 2 bậc (phố xuống quảng trường, quảng trường xuống đường ven sông), vỉa hè và lối dạo lát đá, gờ đá, sân bến xe trải nhựa
có vạch đậu xe, kè đá quanh hồ, bồn đài và bờ sông (gờ đá trên bờ, mặt đứng lớp đá, đường nước), Cầu Phố thép, cầu ván và sàn
bến tàu nổi; Cầu Son là hình AI dán vào nền, mặt cầu đi được theo độ vồng.
Vật dùng lại lấy từ thư viện chung (thu_vien.py, map/thu-vien/); vật riêng (Cầu Son, tháp cổ, showroom xe, quầy cá) bắt lưới ở đây.
Phần vẽ nền chung (cỏ, bóng, đa giác, ghép cảnh, cắt mảnh) ở nen_chung.py.

Đầu ra (trong map/pho-cau-son/):
- vat.png, vat.json: atlas vật riêng cộng vật thư viện.
- nen/nen-<cột>-<hàng>.png: nền cắt mảnh tối đa 512 ô.
- pho-cau-son.json: theo map/README.md mục 6 (nước 5 loại, conVat có thể có chuKy, dung: mục 14).
- xem/map-toan-canh.png (x1), xem/map-goc-x2.png (khung 960x540 quanh Cầu Son, x2), xem/map-va-cham.png (soi dữ liệu, x1).
Chạy sau thu_vien.py: python dung_pho_cau_son.py [thư mục ngoài repo để ghi thêm ảnh khung có nhân vật làm thước]
"""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from chung import PHO_CAU_SON
from nen_chung import CO, DAT, O, NenGoc, cat_manh, da_giac, dan_phang, gan4, ghep_canh, lam_mo, mau
from thu_vien import LAN_CAN_BUOC, dung_atlas, ghi_atlas, gop_atlas

W, H = 1792, 1024
HAT = 20261102

# nhãn nền (CO, DAT chung mọi map)
GACH, DA_LAT, HO, DAI_PHUN, SONG, VANH, CAU, LE, THEM, CAU_THEP, VAN, NHUA = range(2, 14)
DI_DUOC = (CO, DAT, GACH, DA_LAT, CAU, LE, THEM, CAU_THEP, VAN, NHUA)
BO_KE = (CO, GACH, DA_LAT, LE, THEM, VANH)  # đất có kè đá khi giáp nước

CHI_TIET = dict(tum=(1, 4), cum_hoa=0.35, dom=470, bui_co=0.12, hoa_le=620, soi=80, gon_ho=140, gon_song=260)

# ---------------------------------------------------------------- bố cục (ô)
PHO = (0, 266, W, 398)              # phố đi bộ: vỉa hè đá 266-284, gờ 284-289, gạch 289-398 (rộng 132 ô), chạy ngang cả map
VIA_HE = (0, 266, W, 284)
NHA_Y = 268                         # chân dãy nhà mặt phố
QUANG_TRUONG = (860, 410, W, 830)   # sân gạch quảng trường
VEN_SONG = (0, 830, W, 902)         # đường ven sông lát gạch, lan can ở mép dưới
SONG_Y = 902                        # mặt sông tới mép dưới map
SONG_SAU_Y = 965                    # nước sâu xa bờ từ đây
BEN_XE = (1515, 440, W, 800)        # sân bến xe khách trải nhựa
LE_DA = [(0, 284, W, 289), (0, 398, 860, 403), (860, 410, 865, 830), (0, 830, 865, 835)]  # gờ đá ranh các khu
BAC_THEM = [(860, 398, W, 410), (865, 830, W, 842)]  # bậc thềm: phố xuống quảng trường, quảng trường xuống ven sông
DAO_CO = [(1400, 440, 1480, 510, 14), (875, 565, 955, 655, 14)]  # đảo cỏ trồng cây trong quảng trường (bo góc)
SAN_DA = (1180, 590, 215, 150)      # sân đá tròn quanh đài phun (elip)
DAI = (1180, 580, 64, 46)           # mặt nước đài phun (elip); thành bồn rộng 8 ô
HO_ELIP = (460, 600, 330, 160)      # Hồ Son
LOI_DAO = (460, 600, 395, 222)      # lối dạo lát đá vòng quanh hồ (elip ngoài)
DAO = (562, 600, 70, 48)            # đảo tháp cổ
CAU_SON_X = (628, 816)              # Cầu Son đỏ: từ mép đảo sang lối dạo, vẽ vào nền
CAU_SON_DAY = 622                   # y mép dưới hình cầu
CAU_PHO = (1240, 1360)              # Cầu Phố thép: x mép ngoài hai giàn; mặt cầu đi được ở giữa hai giàn
CAU_PHO_DAU = 888                   # y đầu cầu trên đường ven sông
GIAN = 12                           # bề rộng giàn thép mỗi bên
RAO_Y = 1012                        # chân rào "đang sửa" chắn mặt cầu (sau này mở sang Bãi Biển)
CAU_VAN = (458, 886, 510, 922)      # cầu ván xuống bến tàu, rộng 53 ô
PONTON = (250, 922, 520, 966)       # sàn bến tàu buýt sông nổi
LAN_CAN_Y = 900                     # chân lan can bờ kè
LAN_CAN_DOAN = [(-26, 454), (512, 1232), (1368, 1800)]  # (cột đầu, cột cuối) mỗi đoạn lan can, hở ở cầu ván và Cầu Phố
CONG_TRAI = (0, 289, 40, 398)       # cổng xe buýt về Bến Ông Ba (mép trái phố đi bộ)
CONG_PHAI = (1752, 500, W, 650)     # cổng xe khách lên Đồi Thông (mép phải bến xe)
GIOI_HAN = dict(tren=270, trai=40, phai=1752)  # vùng đi được: dưới chân dãy nhà, trong hàng cây hai mép
SPAWN = (1060, 560)
KHUNG_CAU_SON = (220, 290)          # góc trên trái khung 960x540 quanh Cầu Son cho ảnh x2
SAN_TRONG = (1180, 600, 330, 210)   # vùng đo sân trống quanh quảng trường và spawn (elip)

# vật riêng của Phố Cầu Son (id, ảnh nguồn, chỉ số, k, fps, neo, chan, mo, canh): như thu_vien.VAT_AI
VAT_RIENG = [
    ("cau-son", "cau-son-thap", [0], 1, 0, "day", None, False, "giua"),      # vẽ vào nền, không đặt như vật
    ("thap-co", "cau-son-thap", [1], 1, 0, "day", [-40, -26, 40, 8], True, "giua"),  # chặn tới mép nam đảo
    ("showroom-xe", "showroom", [0], 4.4, 0, "day", [-150, -14, 150, 0], True, "giua"),
    ("quay-ca", "quay-pho", [0], 4.7, 0, "day", [-56, -18, 56, 0], True, "giua"),
]
VAT_THU_VIEN = [
    "lieu-ru", "lieu-ru-2", "cay-sau", "cay-bang", "nha-ong-ca-phe", "nha-ong-do-cau", "nha-ong-thoi-trang", "nha-ong-thu-cung",
    "nha-ong-cua-cuon", "chung-cu", "dai-phun", "nuoc-phun", "den-pho", "den-pho-doi", "ghe-da", "bon-hoa-vuong",
    "bon-hoa-tron", "thung-rac", "ban-ghe-nhua", "bang-thi-cau", "rao-dang-sua", "xe-may-do", "xe-may-xanh", "xe-dap",
    "xich-lo", "xe-banh-mi", "xe-dien-mini", "xe-khach", "tram-xe-buyt", "bien-xe-buyt", "mai-cho", "mai-ben-tau",
    "tau-buyt-song", "thuyen-vit", "bo-cau", "meo-ngu", "sen", "sen-nho", "luc-binh", "bui-hoa-giay", "bui-xanh",
    "bui-hoa-trang", "gon-nuoc-a", "gon-nuoc-b", "gon-nuoc-c", "chuon-chuon", "lan-can", "cot-lan-can", "tru-cau",
]
CAY = ("lieu-ru", "lieu-ru-2", "cay-sau", "cay-bang")
NHA = ("nha-ong", "chung-cu", "showroom-xe", "tram-xe-buyt", "mai-cho", "mai-ben-tau", "quay-ca")  # không đổ bóng elip


def elip(cx, cy, rx, ry):
    yy, xx = np.mgrid[0:H, 0:W]
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1


def hcn(x0, y0, x1, y1):
    m = np.zeros((H, W), bool)
    m[max(0, y0):y1, max(0, x0):x1] = True
    return m


def bo_goc(x0, y0, x1, y1, r):
    """Hình chữ nhật bo góc bán kính r."""
    m = np.zeros((H, W), np.uint8)
    cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 1, -1)
    cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 1, -1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        cv2.circle(m, (cx, cy), r, 1, -1)
    return m > 0


def no(m, r):
    return cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) > 0


def ve_nhan():
    lab = np.full((H, W), CO, np.uint8)
    lab[hcn(*PHO)] = GACH
    lab[hcn(*QUANG_TRUONG)] = GACH
    lab[hcn(*VEN_SONG)] = GACH
    lab[hcn(*BEN_XE)] = NHUA
    lab[no(lab == NHUA, 5) & (lab == GACH)] = LE
    for t in DAO_CO:
        m = bo_goc(*t)
        lab[no(m, 5) & ~m] = LE
        lab[m] = CO
    lab[elip(*SAN_DA)] = DA_LAT
    cx, cy, rx, ry = DAI
    lab[elip(cx, cy, rx + 8, ry + 8)] = VANH
    lab[elip(*DAI)] = DAI_PHUN
    lab[elip(*LOI_DAO) & (lab == CO) & ~hcn(0, 0, W, PHO[3])] = DA_LAT
    lab[hcn(*VIA_HE)] = DA_LAT
    for r in LE_DA:
        lab[hcn(*r)] = LE
    for r in BAC_THEM:
        lab[hcn(*r)] = THEM
    lab[elip(*HO_ELIP)] = HO
    lab[elip(*DAO)] = CO
    lab[SONG_Y:, :] = SONG
    lab[CAU_PHO_DAU:, CAU_PHO[0]:CAU_PHO[1] + 1] = CAU_THEP
    x0, y0, x1, y1 = CAU_VAN
    lab[y0:y1, x0:x1 + 1] = VAN
    x0, y0, x1, y1 = PONTON
    lab[y0:y1 + 1, x0:x1 + 1] = VAN
    return lab


def mat_na_quanh_dao(lab):
    """Nước quanh đảo (loại quanh-dao, cá riêng của đảo tháp và Cầu Son): nước hồ cách bờ đảo hoặc mặt Cầu Son không quá 40 ô."""
    gan = (elip(*DAO) | (lab == CAU)).astype(np.uint8)
    d = cv2.distanceTransform(1 - gan, cv2.DIST_L2, 5)
    return (lab == HO) & (d <= 40)


def mat_na_song_sau(lab):
    """Nước sông sâu (song-sau): dải xa bờ từ SONG_SAU_Y và nước quanh Cầu Phố, bến tàu (cách cầu, sàn khoảng 30-50 ô theo
    nhiễu thấp tần để mép vùng sâu lượn như nước thật)."""
    yy = np.mgrid[0:H, 0:W][0]
    gan = np.isin(lab, (CAU_THEP, VAN)) & (yy >= SONG_Y)
    d = cv2.distanceTransform((~gan).astype(np.uint8), cv2.DIST_L2, 5)
    nguong = 30 + 20 * lam_mo(H, W, 24, HAT + 61)
    sau = (lab == SONG) & ((yy >= SONG_SAU_Y) | (d <= nguong)) & (yy >= SONG_Y + 16)
    return cv2.morphologyEx(sau.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)) > 0


# ---------------------------------------------------------------- vẽ nền
BONG_PHO = {"#D9774E": "#C4623D", "#EE9A6A": "#D9774E", "#C4623D": "#A84F33", "#EADBBD": "#CBB799", "#D7D5D4": "#A1A09B",
            "#CBB799": "#B49871", "#A1A09B": "#878378", "#B49871": "#878378", "#878378": "#69675D", "#69675D": "#44473A"}
TREN_BONG = (CO, DAT, GACH, DA_LAT, LE, THEM, NHUA)


class Nen(NenGoc):
    def __init__(s, lab):
        super().__init__(lab, HAT, CHI_TIET)

    def co(s):
        yy, xx = np.mgrid[0:H, 0:W]
        super().co((yy < 60) | (xx < 40) | ((xx > W - 40) & (yy < PHO[1])))

    def gach(s):
        """Gạch lát đỏ cam: gạch 14x7 so le, mạch vữa sẫm, mép trên gạch bắt sáng, mảng gạch sẫm loang, viên mòn sáng;
        dải 8 ô sát mép vùng gạch (giáp gờ, bậc, cỏ, đá lát, nhựa) là gạch xếp dọc sẫm hơn làm viền."""
        r = np.random.default_rng(HAT + 7)
        m = s.lab == GACH
        ys, xs = np.where(m)
        hang = ys // 7
        lech = (hang % 2) * 7
        cot = (xs + lech) // 14
        vet = lam_mo(H // 7 + 2, W // 14 + 3, 6, HAT + 10)  # mảng gạch sẫm loang nhẹ để mặt phố không phẳng một màu
        tone = np.random.default_rng(HAT + 8).random((H // 7 + 2, W // 14 + 3)) < 0.1 + 0.3 * vet
        sam = tone[hang, cot]
        ky, kx = ys % 7, (xs + lech) % 14
        out = np.empty((len(ys), 3), np.uint8)
        out[:] = mau("#D9774E")
        out[sam] = mau("#C4623D")
        out[(ky == 0) & ~sam & (kx < 12)] = mau("#EE9A6A")
        out[(ky == 6) | (kx == 13)] = mau("#A84F33")
        s.rgb[ys, xs] = out
        for _ in range(int(m.sum() / 2600)):
            y, x = int(r.integers(0, H)), int(r.integers(0, W))
            if m[y, x]:
                y0, x0 = y - y % 7, x - (x + ((y // 7) % 2) * 7) % 14
                for yy in range(y0 + 1, y0 + 5):
                    for xx in range(x0 + 2, x0 + 11):
                        s.dat(xx, yy, "#EE9A6A", GACH)
                s.dem_them("gạch mòn")
        # dải viền: khoảng cách tới ranh (mép map, nước, cầu không tính là ranh)
        ranh = np.isin(s.lab, (LE, THEM, CO, DA_LAT, NHUA, VANH))
        d = cv2.distanceTransform(np.pad(~ranh, 1, mode="edge").astype(np.uint8), cv2.DIST_L2, 3)[1:-1, 1:-1]
        dai = m & (d <= 8)
        gy, gx = np.gradient(d)
        ngang = np.abs(gy) >= np.abs(gx)  # ranh nằm ngang: gạch dọc xếp theo x; ranh đứng: theo y
        ys, xs = np.where(dai)
        t = np.where(ngang[ys, xs], xs, ys)
        out = np.empty((len(ys), 3), np.uint8)
        out[:] = mau("#C4623D")
        out[t % 6 == 1] = mau("#D9774E")
        out[t % 6 == 0] = mau("#A84F33")
        out[d[ys, xs] > 7] = mau("#A84F33")
        s.rgb[ys, xs] = out
        s.dem_them("ô gạch viền", len(ys))

    def da_lat(s):
        """Lối dạo, sân tròn, vỉa hè lát đá: phiến đá 18x11 so le 4 tông, mạch xám, mép trên bắt sáng; viền sân tròn đá sẫm."""
        m = s.lab == DA_LAT
        ys, xs = np.where(m)
        hang = ys // 11
        lech = (hang % 2) * 9
        cot = (xs + lech) // 18
        bang = np.array([mau(h) for h in ("#EADBBD", "#D7D5D4", "#EADBBD", "#CBB799")])
        chon = (np.random.default_rng(HAT + 9).random((H // 11 + 2, W // 18 + 3)) * 4).astype(int)
        out = bang[chon[hang, cot]].copy()
        ky, kx = ys % 11, (xs + lech) % 18
        out[(ky == 0) & (kx < 16)] = mau("#F6F2E8")
        out[ky == 10] = mau("#B49871")
        out[kx == 17] = mau("#A1A09B")
        s.rgb[ys, xs] = out
        san = elip(*SAN_DA)
        vien_san = san & ~elip(SAN_DA[0], SAN_DA[1], SAN_DA[2] - 6, SAN_DA[3] - 6)
        s.rgb[vien_san & m] = mau("#CBB799")
        s.rgb[vien_san & m & ((np.mgrid[0:H, 0:W][1] // 7) % 2 == 0) & gan4(~san)] = mau("#A1A09B")

    def le(s):
        """Gờ đá 5 ô (mép vỉa hè, ranh các khu, viền đảo cỏ và sân bến xe): khối 12 ô hai tông, mép trên, trái sáng, mép dưới,
        phải sẫm."""
        m = s.lab == LE
        ys, xs = np.where(m)
        out = np.empty((len(ys), 3), np.uint8)
        out[:] = mau("#D7D5D4")
        out[(xs // 12 + ys // 12) % 2 == 0] = mau("#EADBBD")
        s.rgb[ys, xs] = out
        p = np.pad(m, 1)
        s.rgb[m & ~p[:-2, 1:-1]] = mau("#F6F2E8")
        s.rgb[m & ~p[1:-1, :-2]] = mau("#F6F2E8")
        s.rgb[m & ~p[2:, 1:-1]] = mau("#A1A09B")
        s.rgb[m & ~p[1:-1, 2:]] = mau("#A1A09B")

    def them(s):
        """Bậc thềm 2 bậc xuống phía nam (12 ô): mép bậc sáng, mặt bậc đá có mạch, cổ bậc sẫm, chân bậc là vệt bóng."""
        mau_hang = ["#F6F2E8", "#EADBBD", "#EADBBD", "#D7D5D4", "#B49871", "#878378",
                    "#F6F2E8", "#EADBBD", "#D7D5D4", "#B49871", "#878378", "#69675D"]
        for x0, y0, x1, y1 in BAC_THEM:
            for k in range(y1 - y0):
                y = y0 + k
                for x in range(x0, x1):
                    if s.lab[y, x] != THEM:
                        continue
                    h = mau_hang[min(k, 11)]
                    if k in (1, 2, 7, 8) and (x + (k // 6) * 9) % 18 == 0:
                        h = "#CBB799"
                    s.rgb[y, x] = mau(h)

    def nhua(s):
        """Sân bến xe trải nhựa: xám 2 tông lấm tấm, vạch trắng ô đậu xe khách, vạch lối vào."""
        m = s.lab == NHUA
        r = np.random.default_rng(HAT + 31).random((H, W))
        s.rgb[m] = mau("#878378")
        s.rgb[m & (r < 0.05)] = mau("#69675D")
        s.rgb[m & (r > 0.97)] = mau("#A1A09B")
        for y in (664, 665, 708, 709):
            for x in range(BEN_XE[0] + 10, W - 6):
                s.dat(x, y, "#F6F2E8", NHUA)
        for x in range(BEN_XE[0] + 10, W - 6, 64):
            for y in range(664, 710):
                s.dat(x, y, "#F6F2E8", NHUA)
                s.dat(x + 1, y, "#F6F2E8", NHUA)
        for y in range(470, 640, 22):  # vạch đứt lối đi xuống cổng
            for k in range(12):
                s.dat(1700, y + k, "#F6F2E8", NHUA)
                s.dat(1701, y + k, "#F6F2E8", NHUA)

    def dao(s):
        """Đảo tháp: viền đá rêu quanh đảo cỏ."""
        d = elip(*DAO)
        vien = d & ~elip(DAO[0], DAO[1], DAO[2] - 5, DAO[3] - 4)
        ys, xs = np.where(vien)
        out = np.empty((len(ys), 3), np.uint8)
        out[:] = mau("#A1A09B")
        out[(xs // 6 + ys // 3) % 3 == 0] = mau("#CBB799")
        out[(xs // 6 + ys // 3) % 5 == 0] = mau("#5E8727")
        s.rgb[ys, xs] = out

    def ke(s, nuoc, cao, go=0, reu=0.0, bo_go=None):
        """Kè đá quanh mặt nước `nuoc`. Trên bờ: gờ đá `go` ô (khối 10x6 xám trắng hai tông, mạch xám, khe sẫm giáp nền lát,
        mép sát nước sáng). Dưới bờ phía bắc: mặt đứng `cao` ô (bóng dưới gờ, lớp đá 4 ô sáng, xám, mạch sẫm, mạch đứng so le,
        chân ướt sẫm, rêu ở lớp dưới với tỉ lệ `reu`), đường nước xanh sẫm 2 ô. Mép trái, phải: 1 ô đá xám; mép nam: bóng
        xanh sẫm 1 ô dưới gờ. `bo_go`: ô bờ được lát gờ."""
        bo = np.isin(s.lab, BO_KE)
        if go:
            dist = cv2.distanceTransform((~nuoc).astype(np.uint8), cv2.DIST_L2, 5)
            g = (dist > 0) & (dist <= go) & bo & (bo_go if bo_go is not None else True)
            ys, xs = np.where(g)
            out = np.empty((len(ys), 3), np.uint8)
            out[:] = mau("#D7D5D4")
            out[(xs // 10 + ys // 6) % 2 == 0] = mau("#F6F2E8")
            out[xs % 10 == 0] = mau("#A1A09B")
            s.rgb[ys, xs] = out
            s.rgb[g & (dist > go - 1)] = mau("#878378")
            s.rgb[g & (dist <= 1.5)] = mau("#F6F2E8")
        k = np.zeros((H, W), np.int32)
        ok = np.zeros((H, W), bool)
        for y in range(1, H):
            moi = nuoc[y] & ~nuoc[y - 1]
            k[y] = np.where(nuoc[y], k[y - 1] + 1, 0)
            ok[y] = np.where(moi, bo[y - 1], ok[y - 1] & nuoc[y])
        mat = nuoc & ok & (k >= 1) & (k <= cao)
        ys, xs = np.where(mat)
        r = k[ys, xs] - 1
        rr = r % 4
        lop = r // 4
        out = np.empty((len(ys), 3), np.uint8)
        out[:] = mau("#878378")
        out[rr == 1] = mau("#A1A09B")
        out[rr == 0] = mau("#69675D")
        out[((xs + lop * 6) % 12 == 0) & (rr != 0)] = mau("#69675D")
        if reu:
            rng = np.random.default_rng(HAT + 41)
            day = lop == (cao - 1) // 4
            out[day & (rng.random(len(ys)) < reu)] = mau("#5E8727")
        out[r == 0] = mau("#44473A")
        out[r == cao - 1] = mau("#44473A")
        s.rgb[ys, xs] = out
        s.rgb[nuoc & ok & (k > cao) & (k <= cao + 2)] = mau("#098CD1")
        p = np.pad(bo, 1)
        s.rgb[nuoc & ~mat & (p[1:-1, :-2] | p[1:-1, 2:])] = mau("#A1A09B")
        s.rgb[nuoc & ~mat & p[2:, 1:-1]] = mau("#098CD1")

    def nuoc(s, sau):
        nuoc_all = np.isin(s.lab, (HO, DAI_PHUN, SONG))
        dist = cv2.distanceTransform(nuoc_all.astype(np.uint8), cv2.DIST_L2, 5)
        s.rgb[nuoc_all] = mau("#3CBBF0")
        s.rgb[nuoc_all & (dist <= 4)] = mau("#5DC7FD")
        s.rgb[sau] = mau("#0EA7EA")
        s.rgb[(s.lab == SONG) & ~sau & gan4(sau)] = mau("#21BDFB")
        s.gon_trang(HO, CHI_TIET["gon_ho"], 440, 760, 8, dist, "gạch gợn hồ")
        s.gon_trang(SONG, CHI_TIET["gon_song"], SONG_Y + 18, H - 4, 8, dist, "gạch gợn sông")
        # thành bồn đài phun: đá xám, mặt đứng phía nam cao hơn
        v = s.lab == VANH
        ys, xs = np.where(v)
        out = np.empty((len(ys), 3), np.uint8)
        out[:] = mau("#D7D5D4")
        out[(xs // 8) % 2 == 0] = mau("#EADBBD")
        s.rgb[ys, xs] = out
        s.rgb[v & gan4(~v & ~(s.lab == DAI_PHUN))] = mau("#A1A09B")
        cx, cy, rx, ry = DAI
        mat_nam = v & (np.mgrid[0:H, 0:W][0] > cy + ry * 0.55) & ~elip(cx, cy - 4, rx + 8, ry + 8)
        s.rgb[mat_nam] = mau("#A1A09B")
        # kè: hồ (gờ 6 ô, mặt đứng 8 ô; đảo có viền đá rêu riêng), bồn đài (mặt đứng 3 ô), bờ sông (gờ 6 ô, mặt đứng 12 ô, rêu)
        s.ke(s.lab == HO, 8, go=6, bo_go=~elip(DAO[0], DAO[1], DAO[2] + 2, DAO[3] + 2))
        s.ke(s.lab == DAI_PHUN, 3)
        s.ke(s.lab == SONG, 12, go=6, reu=0.14)

    def cau_pho(s):
        """Cầu Phố thép nhìn từ trên: mặt đường nhựa có vạch giữa đứt, hai lề đá, hai giàn thép xanh (dầm ngoài, dầm trong,
        thanh chéo, cột đứng mỗi 20 ô), khe co giãn ở đầu cầu, trụ cầu đá nhô hai bên, bóng cầu trên nước phía đông."""
        x0, x1 = CAU_PHO
        y0 = CAU_PHO_DAU
        rng = np.random.default_rng(HAT + 51)
        le_rong = 12
        for y in range(y0, H):
            for x in range(x0, x1 + 1):
                c = x - x0
                cp = x1 - x  # cột tính từ mép phải (giàn phải đối xứng)
                g = min(c, cp)
                if g < GIAN:
                    d = (y - y0) % 20
                    if g == 0:
                        h = "#3F2E2B"
                    elif g in (1, 10):
                        h = "#25986D"
                    elif g in (2, 9):
                        h = "#17773E"
                    elif g == 11:
                        h = "#3F2E2B"
                    elif d == 0:
                        h = "#17773E"
                    elif g == 3 + d * 6 // 20 or g == 8 - d * 6 // 20:
                        h = "#25986D"
                    else:
                        h = "#0E5A2F"
                    if g in (1, 2, 9, 10) and d == 10:
                        h = "#A1A09B"  # đinh tán
                elif g < GIAN + le_rong:
                    k = g - GIAN
                    h = "#D7D5D4" if ((y - y0) // 8) % 2 == 0 else "#EADBBD"
                    if (y - y0) % 8 == 0:
                        h = "#A1A09B"
                    if k == 0:
                        h = "#F6F2E8"
                    elif k == le_rong - 1:
                        h = "#A1A09B"
                else:
                    h = "#69675D" if rng.random() > 0.06 else "#878378"
                    if c in (60, 61) and (y - y0) % 18 < 10:
                        h = "#F6F2E8"
                    if g == GIAN + le_rong + 2:
                        h = "#D7D5D4"
                if y - y0 < 2 and g >= GIAN:
                    h = "#44473A" if y == y0 else "#A1A09B"
                s.rgb[y, x] = mau(h)
        for y in range(SONG_Y + 4, H):
            for k in (1, 2, 3):
                s.dat(x1 + k, y, "#098CD1", SONG)
        for yt in (936, 996):  # trụ cầu nhô hai bên
            for xa, xb in ((x0 - 8, x0 - 1), (x1 + 1, x1 + 8)):
                for y in range(yt, yt + 10):
                    for x in range(xa, xb + 1):
                        k = y - yt
                        h = "#D7D5D4" if k < 2 else ("#A1A09B" if k < 7 else "#878378")
                        if x in (xa, xb) or k == 9:
                            h = "#3F2E2B"
                        s.dat(x, y, h, SONG)
                for x in range(xa, xb + 1):
                    s.dat(x, yt + 10, "#B2E7F7", SONG)

    def ben_tau(s):
        """Cầu ván (ván ngang, hai thanh viền) và sàn bến tàu nổi (ván dọc, mép trước sẫm, phao thùng xanh dưới mép nam)."""
        x0, y0, x1, y1 = CAU_VAN
        for y in range(y0, y1):
            for x in range(x0, x1 + 1):
                k = (y - y0) % 5
                h = "#804F2B" if k == 4 else ("#C68236" if k == 0 else "#A66E3C")
                if ((y - y0) // 5) % 3 == 1 and k in (1, 2):
                    h = "#C68236"
                if x in (x0, x1):
                    h = "#3F2E2B"
                elif x in (x0 + 1, x1 - 1):
                    h = "#603820"
                s.rgb[y, x] = mau(h)
        for y in range(SONG_Y, y1):
            for k in (1, 2, 3):
                s.dat(x1 + k, y + 2, "#098CD1", SONG)
        x0, y0, x1, y1 = PONTON
        rng = np.random.default_rng(HAT + 53)
        mau_van = {}
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if s.lab[y, x] != VAN:
                    continue
                k = (x - x0) % 7
                tam = (x - x0) // 7
                mau_van.setdefault(tam, "#A66E3C" if rng.random() < 0.7 else "#C68236")
                h = "#804F2B" if k == 0 else ("#C68236" if k == 1 else mau_van[tam])
                if (y - y0) % 40 == 20 and k == 3:
                    h = "#603820"
                if y >= y1 - 3:
                    h = "#804F2B" if y < y1 else "#603820"
                if x in (x0, x1) or y == y0:
                    h = "#3F2E2B"
                s.rgb[y, x] = mau(h)
        for x in range(x0 + 4, x1 - 12, 22):  # phao thùng
            for y in range(y1 + 1, y1 + 7):
                for xx in range(x, x + 14):
                    k = y - y1 - 1
                    h = "#098CD1" if k == 0 else ("#0770B1" if k < 5 else "#135378")
                    if xx in (x, x + 13):
                        h = "#3F2E2B"
                    elif xx == x + 3 and k < 4:
                        h = "#3299C7"
                    s.dat(xx, y, h, SONG)
            for xx in range(x - 1, x + 15):
                s.dat(xx, y1 + 7, "#B2E7F7", SONG)
        for y in range(y0 + 4, y1 + 8):
            for k in (1, 2, 3):
                s.dat(x1 + k, y, "#098CD1", SONG)

    def nap_cong(s, ds):
        """Nắp cống gang tròn 13x9 trên gạch: vành sẫm, mặt xám có lưới, mép trên trái bắt sáng."""
        for cx, cy in ds:
            for dy in range(-4, 5):
                for dx in range(-6, 7):
                    v = (dx / 6.5) ** 2 + (dy / 4.5) ** 2
                    if v > 1:
                        continue
                    h = "#69675D" if v > 0.6 else ("#878378" if (dx + 6) % 3 and (dy + 4) % 3 else "#69675D")
                    if v > 0.6 and dy < 0 and dx < 0:
                        h = "#A1A09B"
                    s.dat(cx + dx, cy + dy, h, GACH, NHUA, DA_LAT)
            s.dem_them("nắp cống")

    def bong_tan(s, x, y, rx, ry):
        """Vệt bóng tán cây lốm đốm: elip tối một bậc màu nền, có lỗ nắng theo nhiễu."""
        n = lam_mo(2 * ry + 1, 2 * rx + 1, 5, HAT + x * 7 + y)
        bang = dict(s.BONG, **BONG_PHO)
        tra = {tuple(mau(k)): mau(v) for k, v in bang.items()}
        for yy in range(y - ry, y + ry + 1):
            for xx in range(x - rx, x + rx + 1):
                if not (0 <= yy < H and 0 <= xx < W) or s.lab[yy, xx] not in TREN_BONG:
                    continue
                v = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2
                if v <= 1 and n[yy - y + ry, xx - x + rx] > 0.3 + 0.25 * v:
                    t = tra.get(tuple(s.rgb[yy, xx]))
                    if t is not None:
                        s.rgb[yy, xx] = t


def cau_son(at_cau):
    """Toạ độ dán hình Cầu Son vào nền và mặt nạ mặt cầu đi được (dải gỗ giữa hai hàng lan can, theo độ vồng)."""
    h, w = at_cau.shape[:2]
    x0 = (CAU_SON_X[0] + CAU_SON_X[1]) // 2 - w // 2
    y0 = CAU_SON_DAY - h + 1
    go = np.zeros((h, w), bool)
    for c in ("#C68236", "#F7A95C", "#804F2B"):
        go |= (at_cau[..., :3] == mau(c)).all(-1) & (at_cau[..., 3] > 0)
    di = np.zeros((H, W), bool)
    for x in range(w):
        ys = np.where(go[:, x])[0]
        if len(ys):
            di[y0 + max(0, ys.min() - 4):y0 + ys.max() + 5, x0 + x] = True
    di = cv2.morphologyEx(di.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
    return x0, y0, di


# ---------------------------------------------------------------- đặt vật
DAY_NHA = [("nha-ong-ca-phe", 245), ("nha-ong-do-cau", 433), ("nha-ong-thoi-trang", 622), ("nha-ong-thu-cung", 815),
           ("nha-ong-cua-cuon", 988), ("chung-cu", 1202), ("showroom-xe", 1545)]  # (id, x chân giữa); 5 nhà ống sát vách
NAP_CONG = [(300, 362), (905, 352), (1385, 372), (1010, 520), (1460, 640), (965, 780), (610, 872), (1460, 868), (1640, 760)]


def doan_lan_can(dv):
    """Lan can bờ kè theo từng đoạn: nhịp xích cách nhau LAN_CAN_BUOC ô (cột đầu, cột cuối đúng lưới nhịp), cột đứng riêng
    ở hai đầu đoạn nằm trong map."""
    for a, b in LAN_CAN_DOAN:
        cot = list(range(a, b + 1, LAN_CAN_BUOC))
        assert cot[-1] == b, (a, b)
        for p in cot[:-1]:
            dv("lan-can", p + 21, LAN_CAN_Y)
        for p in (cot[0], cot[-1]):
            if 0 <= p < W:
                dv("cot-lan-can", p, LAN_CAN_Y)


def bo_tri():
    """Đặt vật. Thoáng như Bến Ông Ba: cây dồn ra rìa (sau dãy nhà, mép trái, quanh hồ, hai đầu đường ven sông), đồ nhỏ gom cụm
    trước cửa hàng, quanh đài phun, bến xe, bến tàu; phố đi bộ, quảng trường, đường ven sông để trống cho 20-30 người."""
    v = []

    def dv(id_, x, y, lat=False):
        v.append({"id": id_, "x": int(x), "y": int(y), "lat": bool(lat)})

    # hàng cây sau dãy nhà (tán ló trên mái), cây sau trạm xe buýt, vườn nhỏ hai bên chung cư, cây mép phải phố
    for id_, x, y, lat in [("cay-bang", 90, 100, False), ("cay-bang", 300, 96, True), ("cay-bang", 520, 102, False),
                           ("cay-bang", 740, 98, True), ("cay-bang", 960, 100, False), ("cay-bang", 1460, 96, False),
                           ("cay-bang", 1640, 92, True),
                           ("cay-bang", 1765, 120, True), ("cay-bang", 40, 206, False), ("cay-bang", 1350, 196, True),
                           ("cay-bang", 1750, 236, False)]:
        dv(id_, x, y, lat)
    dv("bui-xanh", 1085, 262)
    dv("bui-hoa-giay", 1336, 258)
    dv("bui-hoa-trang", 1374, 264)
    dv("bui-xanh", 1762, 264, True)
    # dãy nhà mặt phố, trạm xe buýt
    for id_, x in DAY_NHA:
        dv(id_, x, NHA_Y)
    dv("tram-xe-buyt", 66, NHA_Y)
    dv("bien-xe-buyt", 133, NHA_Y + 4)
    # trước cửa hàng: bàn ghế cà phê, mèo của tiệm thú cưng, bồn hoa ở khe chung cư, xe trưng bày trước showroom
    dv("ban-ghe-nhua", 192, 306)
    dv("ban-ghe-nhua", 300, 306, True)
    dv("meo-ngu", 858, 296)
    dv("bon-hoa-vuong", 1084, 288)
    dv("xe-may-do", 1428, 304)
    dv("xe-may-xanh", 1492, 304)
    dv("xe-dap", 1556, 304)
    dv("xe-dien-mini", 1652, 306)
    # cuối phố bên phải (mép map, không phải cổng): cây sấu, bồn hoa
    dv("cay-sau", 1772, 352)
    dv("bon-hoa-vuong", 1770, 396)
    # đèn phố trên gờ mép dưới phố (phố đi bộ giữ thông 90 ô giữa đèn và đồ trước cửa hàng)
    for x in (150, 450, 750, 1050, 1350, 1700):
        dv("den-pho-doi", x, 401)
    # Hồ Son: liễu, bàng quanh hồ và mép trái, ghế đá có mèo, đèn, bụi hoa, tháp cổ
    for id_, x, y, lat in [("lieu-ru", 826, 500, False), ("lieu-ru-2", 742, 440, True), ("lieu-ru-2", 150, 456, False),
                           ("lieu-ru", 52, 640, False), ("cay-bang", 130, 792, False), ("lieu-ru", 330, 828, True),
                           ("lieu-ru-2", 640, 826, False), ("cay-bang", 16, 484, True), ("lieu-ru", 22, 898, False)]:
        dv(id_, x, y, lat)
    dv("bui-hoa-giay", 820, 430)
    dv("bui-hoa-trang", 846, 590)
    dv("bui-xanh", 24, 720)
    dv("bui-xanh", 20, 524, True)
    dv("bui-hoa-giay", 22, 774)
    dv("bui-hoa-trang", 236, 818)
    dv("ghe-da", 660, 420)
    dv("meo-ngu", 700, 426)
    dv("ghe-da", 560, 800)
    for x, y in ((380, 414), (90, 600), (820, 680), (470, 818)):
        dv("den-pho", x, y)
    dv("thap-co", 562, 640)
    # quảng trường: bảng thi câu, đài phun, ghế, thùng rác, đèn, bồn hoa, cây trên đảo cỏ và ô gạch gốc, xe bánh mì, quầy cá
    dv("bang-thi-cau", 905, 478)
    dv("dai-phun", 1180, 600)
    dv("nuoc-phun", 1180, 601)
    dv("ghe-da", 1180, 470)
    dv("thung-rac", 1222, 470)
    dv("ghe-da", 1104, 730)
    dv("ghe-da", 1256, 730)
    dv("den-pho", 1006, 600)
    dv("den-pho", 1354, 600)
    dv("bon-hoa-tron", 960, 470)
    dv("bon-hoa-tron", 1330, 772)
    dv("cay-sau", 1290, 432)
    dv("cay-bang", 1440, 500)
    dv("cay-bang", 915, 646, True)
    dv("xe-banh-mi", 1052, 690)
    dv("quay-ca", 1000, 826)
    dv("thung-rac", 1074, 800)
    dv("den-pho-doi", 1460, 790)
    # bến xe khách: mái chờ, xe khách đậu quay về cổng, đèn, thùng rác
    dv("mai-cho", 1690, 486)
    dv("thung-rac", 1600, 486)
    dv("xe-khach", 1655, 700, True)
    dv("den-pho", 1530, 470)
    dv("ghe-da", 1560, 486)
    dv("cay-sau", 1774, 772, True)
    dv("cay-sau", 1778, 452)
    dv("xe-may-xanh", 1560, 790, True)
    dv("xe-may-do", 1610, 792)
    # đường ven sông: lan can bờ kè, trụ đầu Cầu Phố, rào đang sửa, bến tàu, ghế nhìn sông, đèn, xích lô đậu, cây hai đầu
    doan_lan_can(dv)
    dv("tru-cau", 1246, LAN_CAN_Y)
    dv("tru-cau", 1354, LAN_CAN_Y)
    dv("rao-dang-sua", 1300, RAO_Y)
    dv("mai-ben-tau", 320, 950)
    for x in (190, 780, 1580):
        dv("ghe-da", x, 864)
    for x in (130, 650, 1010, 1500, 1700):
        dv("den-pho", x, 892)
    dv("xich-lo", 560, 868)
    dv("cay-bang", 1772, 872, True)
    # gợn nước động: hồ, đài, sông
    r = np.random.default_rng(HAT + 21)
    ho = elip(*HO_ELIP) & ~elip(DAO[0], DAO[1], DAO[2] + 20, DAO[3] + 16)
    n = 0
    while n < 12:
        x, y = int(r.integers(140, 780)), int(r.integers(456, 750))
        if ho[y, x] and not (600 <= x <= 830 and 570 <= y <= 630):
            dv(["gon-nuoc-a", "gon-nuoc-b", "gon-nuoc-c"][n % 3], x, y)
            n += 1
    for x, y in ((1150, 568), (1214, 586)):
        dv("gon-nuoc-c", x, y)
    n = 0
    while n < 22:
        x, y = int(r.integers(10, W - 10)), int(r.integers(SONG_Y + 22, H - 4))
        if not (200 <= x <= 600 and y < 1000) and not (1200 <= x <= 1400):
            dv(["gon-nuoc-a", "gon-nuoc-b", "gon-nuoc-c"][n % 3], x, y)
            n += 1
    return v


# hình phẳng dán thẳng vào nền: (id, x, y, lật)
DAN = [("sen", 300, 520, False), ("sen-nho", 530, 482, False), ("sen-nho", 690, 690, True), ("sen-nho", 330, 700, False),
       ("luc-binh", 110, 990, False), ("luc-binh", 860, 1010, True), ("luc-binh", 1620, 975, False)]

NPC = [
    {"id": "chu-bay", "x": 245, "y": 300, "huong": "xuong", "viec": "pha-ca-phe"},
    {"id": "anh-tuan", "x": 433, "y": 300, "huong": "xuong", "viec": "thu-can"},
    {"id": "co-mai", "x": 622, "y": 300, "huong": "xuong", "viec": "treo-ao"},
    {"id": "be-na", "x": 815, "y": 300, "huong": "xuong", "viec": "choi-meo"},
    {"id": "chi-hai", "x": 1596, "y": 308, "huong": "phai", "viec": "lau-xe"},
    {"id": "co-ba", "x": 1012, "y": 698, "huong": "phai", "viec": "rao-banh-mi"},
    {"id": "ba-sau", "x": 1074, "y": 832, "huong": "trai", "viec": "can-ca"},
    {"id": "ong-tu", "x": 250, "y": 440, "huong": "xuong", "viec": "duong-sinh"},
    {"id": "bac-tai-xe-khach", "x": 1742, "y": 716, "huong": "trai", "viec": "dung-cho-xe"},
]

# tàu buýt sông: chạy một lượt từ ngoài mép phải vào cập bến tàu, đậu 30 giây rồi chạy ra mép trái; mỗi 10 phút một chuyến
TAU_BEN = [410, 1022]
CON_VAT = [
    {"loai": "thuyen-vit", "duong": [[700, 548], [740, 520], [660, 500]], "tocDo": 4},
    {"loai": "thuyen-vit", "duong": [[300, 690], [220, 650], [360, 640]], "tocDo": 4},
    *[{"loai": "bo-cau", "duong": [[1230 + 22 * i, 676 + 6 * (i % 2)], [1262 + 22 * i, 680 + 6 * (i % 2)]], "tocDo": 6} for i in range(4)],
    {"loai": "chuon-chuon", "duong": [[650, 470], [760, 460], [720, 480]], "tocDo": 18},
    {"loai": "chuon-chuon", "duong": [[200, 520], [320, 500], [260, 540]], "tocDo": 18},
    {"loai": "tau-buyt-song", "duong": [[W + 200, TAU_BEN[1]], TAU_BEN, [-200, TAU_BEN[1]]], "tocDo": 40, "dung": [[1, 30]], "chuKy": 600},
]


# ---------------------------------------------------------------- dữ liệu va chạm, nước
def mat_na_gioi_han(lab):
    """Vùng đi được theo nhãn, trong giới hạn mép map (hàng cây hai mép, chân dãy nhà, rào trên Cầu Phố)."""
    yy, xx = np.mgrid[0:H, 0:W]
    di = np.isin(lab, DI_DUOC)
    di &= yy >= GIOI_HAN["tren"]
    di &= (xx >= GIOI_HAN["trai"]) | (yy < PHO[3])
    di &= (xx <= GIOI_HAN["phai"]) | ((yy >= CONG_PHAI[1]) & (yy < CONG_PHAI[3]))
    di &= ~((lab == CAU_THEP) & (yy > RAO_Y))
    return di


def vung_nuoc(lab):
    """Mặt nạ từng loại nước (khớp tai-lieu/thiet-ke/thiet-ke-game.md mục 1.2)."""
    qd = mat_na_quanh_dao(lab)
    sau = mat_na_song_sau(lab)
    return {"ho": (lab == HO) & ~qd, "quanh-dao": qd, "dai-phun": lab == DAI_PHUN, "song": (lab == SONG) & ~sau, "song-sau": sau}


def du_lieu_va_cham(lab):
    di_duoc = da_giac(mat_na_gioi_han(lab))
    nuoc = []
    for loai, m in vung_nuoc(lab).items():
        for p in da_giac(m):
            if p["lo"]:
                raise ValueError(f"vùng nước {loai} có lỗ, định dạng nuoc không chứa lỗ")
            nuoc.append({"poly": p["ngoai"], "loai": loai})
    # chân đài phun giữa bồn: phao không rơi vào
    cam = [[[1180 + round(19 * math.cos(a)), 597 + round(9 * math.sin(a))] for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)]]
    return di_duoc, nuoc, cam


# ---------------------------------------------------------------- đo sức chứa
CACH_NGUOI = 46  # ô: hai người đứng câu kề nhau
TAM_CAU = 30     # ô: chân cách mép nước không quá chừng này là câu được
BO = 12          # ô: chỗ đứng cách nước không quá chừng này tính là bờ câu (sau gờ, lan can)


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
        if any(math.hypot(x - a, y - b) < CACH_NGUOI for dx in (-1, 0, 1) for dy in (-1, 0, 1) for a, b in luoi.get((k[0] + dx, k[1] + dy), [])):
            continue
        luoi.setdefault(k, []).append((x, y))
        cho.append((x, y))
    return cho


def do_suc_chua(lab, di):
    """Số đo cho 20-30 người: bờ câu theo kiểu chỗ câu, chỗ đứng câu cách nhau CACH_NGUOI, ô câu được, bề rộng lối chính."""
    vn = vung_nuoc(lab)
    tat_ca = np.zeros_like(di)
    for m in vn.values():
        tat_ca |= m
    dist = cv2.distanceTransform((~tat_ca).astype(np.uint8), cv2.DIST_L2, 5)
    bo = di & (dist <= BO)
    dao = elip(DAO[0], DAO[1], DAO[2] + 2, DAO[3] + 2)
    d_dai = cv2.distanceTransform((~vn["dai-phun"]).astype(np.uint8), cv2.DIST_L2, 5)
    doan = {
        "bờ hồ": bo & np.isin(lab, (DA_LAT, CO, GACH, LE)) & ~dao & (np.mgrid[0:H, 0:W][0] < VEN_SONG[1]) & (d_dai > BO),
        "đảo tháp": bo & dao & (lab == CO),
        "Cầu Son": bo & (lab == CAU),
        "đài phun": bo & (d_dai <= BO),
        "bờ kè sông": bo & (np.mgrid[0:H, 0:W][0] >= VEN_SONG[1]) & ~np.isin(lab, (CAU_THEP, VAN)),
        "Cầu Phố, bến tàu": bo & np.isin(lab, (CAU_THEP, VAN)),
    }
    cho = {k: len(cho_dung(m)) for k, m in doan.items()}
    trong = cv2.distanceTransform(np.pad(di, 1, mode="edge").astype(np.uint8), cv2.DIST_L2, 5)[1:-1, 1:-1]
    lop = {}
    for ten, (x0, x1, y0, y1) in (("phố đi bộ", (0, 1700, 270, 420)), ("quảng trường tới cổng phải", (1300, W, 400, 800))):
        rong = trong[y0:y1, x0:x1].max(0)  # đường tròn lớn nhất đặt được trong từng cột của lối
        i = int(rong.argmin())
        lop[ten] = (round(2 * float(rong[i])), (x0 + i, y0 + int(trong[y0:y1, x0 + i].argmax())))
    so_vung, _ = cv2.connectedComponents(di.astype(np.uint8), connectivity=4)
    return dict(
        doan={k: int(m.sum()) for k, m in doan.items()},
        cho=cho,
        o_cau_duoc=int((di & (dist <= TAM_CAU)).sum()),
        lop=lop,
        di=int(di.sum()),
        so_vung=so_vung - 1,
    )


def san_trong(di, el):
    """Trong một vùng elip: số ô đứng được (không vướng vật, NPC)."""
    cx, cy, rx, ry = el
    yy, xx = np.mgrid[0:H, 0:W]
    return int((di & (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1)).sum())


# ---------------------------------------------------------------- ảnh
def nguoi_thuoc(cao):
    """Nhân vật mềm làm thước (AGENTS.md mục 3: diễn viên vẽ mịn, không thu về lưới): ảnh gốc nhan-vat/nguon/goc/nam-xuong.png
    thu mịn cho cao `cao` px (57 ô map ở x1, 114 px ở x2)."""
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


def anh_va_cham(canh, di_duoc, nuoc, vat, vat_lib, cong):
    soi = canh.copy()
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    mau_nuoc = {"ho": (40, 120, 255, 110), "quanh-dao": (255, 60, 200, 130), "dai-phun": (0, 230, 230, 140),
                "song": (40, 200, 120, 120), "song-sau": (20, 30, 160, 140)}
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
    for c in cong:
        x, y, w, h = c["vung"]
        d.rectangle([x, y, x + w, y + h], outline=(200, 0, 255, 255), width=2)
    d.ellipse([SPAWN[0] - 7, SPAWN[1] - 7, SPAWN[0] + 7, SPAWN[1] + 7], outline=(255, 0, 0, 255), width=3)
    soi.alpha_composite(ov)
    return soi


def main(tam=None):
    # atlas: vật riêng + vật thư viện
    _, bang_rieng, muc_rieng = dung_atlas(VAT_RIENG, {}, giu=PHO_CAU_SON)
    at, bang = gop_atlas(muc_rieng, bang_rieng, VAT_THU_VIEN)
    ghi_atlas(PHO_CAU_SON, at, bang)
    atlas = Image.fromarray(at)
    # nền
    lab = ve_nhan()
    fx, fy, fw, fh = bang["cau-son"]["khung"][0]
    sp = at[fy:fy + fh, fx:fx + fw]
    x0, y0, mat_cau = cau_son(sp)
    sau = mat_na_song_sau(lab)
    n = Nen(lab)
    n.co()
    n.gach()
    n.da_lat()
    n.le()
    n.them()
    n.nhua()
    n.nuoc(sau)
    lab[mat_cau] = CAU  # mặt Cầu Son: vẽ sau nước (dưới cầu vẫn là nước), từ đây đi được và không phải nước
    n.dao()
    n.cau_pho()
    n.ben_tau()
    n.nap_cong(NAP_CONG)
    dan_phang(n.rgb, DAN, bang, atlas)
    ys, xs = np.where(sp[..., 3] > 0)
    n.rgb[ys + y0, xs + x0] = sp[ys, xs, :3]
    # bóng đổ vật đứng (trừ nhà), vệt bóng tán cây
    vat = bo_tri()
    for o in vat:
        c = bang[o["id"]]["chan"]
        if c and not o["id"].startswith(NHA) and o["id"] not in CAY:
            rx = max(6, (c[2] - c[0]) // 2 + 6)
            n.bong(o["x"] + 3, o["y"] - 2, rx, max(3, rx // 4), tren=TREN_BONG, them=BONG_PHO)
    for o in vat:
        if o["id"] in CAY and o["y"] > NHA_Y:
            rx = bang[o["id"]]["khung"][0][2] * 2 // 5
            n.bong_tan(o["x"] + 8, o["y"] - 3, rx, max(6, rx // 3))
            n.dem_them("vệt bóng tán")
    nen = n.rgb
    manh = cat_manh(nen, PHO_CAU_SON / "nen")
    di_duoc, nuoc, cam = du_lieu_va_cham(lab)
    cong = [
        {"id": "trai", "vung": [CONG_TRAI[0], CONG_TRAI[1], CONG_TRAI[2] - CONG_TRAI[0], CONG_TRAI[3] - CONG_TRAI[1]],
         "den": {"map": "ben-ong-ba", "cong": "phai"}, "nhan": "Xe buýt", "spawn": {"x": 80, "y": 340, "huong": "phai"}},
        {"id": "phai", "vung": [CONG_PHAI[0], CONG_PHAI[1], CONG_PHAI[2] - CONG_PHAI[0], CONG_PHAI[3] - CONG_PHAI[1]],
         "den": {"map": "doi-thong-thac-bac", "cong": "trai"}, "nhan": "Xe khách", "spawn": {"x": 1700, "y": 575, "huong": "trai"}},
    ]
    data = {
        "id": "pho-cau-son", "ten": "Phố Cầu Son", "o": O,
        "kichThuoc": {"w": W, "h": H},
        "spawn": {"x": SPAWN[0], "y": SPAWN[1], "huong": "xuong"},
        "nen": manh,
        "vat": vat,
        "diDuoc": di_duoc,
        "nuoc": nuoc,
        "camCau": cam,
        "npc": NPC,
        "conVat": CON_VAT,
        "cong": cong,
    }
    (PHO_CAU_SON / "pho-cau-son.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # ảnh duyệt: tàu buýt sông vẽ ở chỗ cập bến
    xem = PHO_CAU_SON / "xem"
    xem.mkdir(parents=True, exist_ok=True)
    for f in xem.glob("*.png"):
        f.unlink()
    con_xem = [dict(c, duong=[c["duong"][c["dung"][0][0]]]) if "dung" in c else c for c in CON_VAT]
    canh = ghep_canh(nen, vat, bang, atlas, con_xem)
    canh.save(xem / "map-toan-canh.png", optimize=True)
    kx, ky = KHUNG_CAU_SON
    khung = canh.crop((kx, ky, kx + 960, ky + 540))
    khung.resize((1920, 1080), Image.NEAREST).save(xem / "map-goc-x2.png", optimize=True)
    anh_va_cham(canh, di_duoc, nuoc, vat, bang, cong).save(xem / "map-va-cham.png", optimize=True)
    if tam:
        tam.mkdir(parents=True, exist_ok=True)
        nguoi = [(905, 470), (700, 600), (1060, 560), (560, 680)]
        dat_nguoi(khung.copy(), 1, nguoi, kx, ky).save(tam / "pho-cau-son-x1.png", optimize=True)
        dat_nguoi(khung.resize((1920, 1080), Image.NEAREST), 2, nguoi, kx, ky).save(tam / "pho-cau-son-x2.png", optimize=True)
        for ten, (ax, ay) in (("pho", (560, 120)), ("quang-truong", (830, 330)), ("ven-song", (700, 484)), ("ben-xe", (832, 330))):
            k2 = canh.crop((ax, ay, ax + 960, ay + 540))
            dat_nguoi(k2.resize((1920, 1080), Image.NEAREST), 2, [(ax + 480, ay + 300)], ax, ay).save(tam / f"pho-cau-son-{ten}-x2.png", optimize=True)
    so_dinh = sum(len(p["ngoai"]) + sum(len(l) for l in p["lo"]) for p in di_duoc)
    print("atlas", at.shape[1], "x", at.shape[0], "vật", len(bang), "; nền", len(manh), "mảnh; vật đặt", len(vat),
          "; diDuoc", len(di_duoc), "vùng", so_dinh, "đỉnh; nước", len(nuoc), "đa giác", sorted({w_["loai"] for w_ in nuoc}))
    print("số màu nền", len(np.unique(nen.reshape(-1, 3), axis=0)))
    nhom = {}
    for o in vat:
        k = "cây" if o["id"] in CAY else ("gợn nước" if o["id"].startswith("gon-nuoc") else
                                          ("nhà" if o["id"].startswith(NHA) else ("lan can" if "lan-can" in o["id"] else "đồ phố, xe")))
        nhom[k] = nhom.get(k, 0) + 1
    print("vật theo nhóm:", nhom, "; hình phẳng dán nền", len(DAN))
    print("chi tiết nền:", ", ".join(f"{k} {v}" for k, v in n.dem.items()))
    di = mat_na_di(lab, bang, vat, NPC)
    sc = do_suc_chua(lab, di)
    print("bờ câu (ô đứng được cách nước không quá", BO, "ô):", sum(sc["doan"].values()), sc["doan"])
    print("chỗ câu cách", CACH_NGUOI, "ô:", sum(sc["cho"].values()), sc["cho"], "; ô câu được", sc["o_cau_duoc"])
    print("lối chính rộng tối thiểu:", "; ".join(f"{k} {v[0]} ô tại {v[1]}" for k, v in sc["lop"].items()),
          "; ô đứng được", sc["di"], "; số vùng đi được rời nhau", sc["so_vung"])
    print("quảng trường quanh đài phun và spawn: ô đứng được", san_trong(di, SAN_TRONG))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
