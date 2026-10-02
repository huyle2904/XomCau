"""Dựng map Phố Cầu Son ở lưới 960x540 (1 ô = 1 pixel nhân vật, người cao khoảng 57 ô), map 1792x1024 ô theo phác thảo
map/phac-thao/pho-cau-son.json.

Bước 1 (đang ở đây): nền toàn map theo bố cục phác thảo, vật đặt trong một khung mẫu 960x540 quanh Cầu Son, đảo tháp, góc
hồ có liễu, phố đi bộ 3 mặt tiền và mép quảng trường có đài phun nước; xuất ảnh duyệt khung mẫu. Chưa ghi JSON map.
Bước 2: đặt vật toàn map, đa giác đi được, nước (ho, quanh-dao, dai-phun, song, song-sau), NPC, cổng, đo sức chứa, JSON.

Vật dùng lại lấy từ thư viện chung (thu_vien.py, map/thu-vien/); vật riêng (Cầu Son, tháp cổ) bắt lưới ở đây; atlas gộp ghi vào
map/pho-cau-son/vat.png, vat.json. Phần vẽ nền chung (cỏ, đất, bờ, bóng, đa giác, ghép cảnh) ở nen_chung.py.
Chạy sau thu_vien.py: python dung_pho_cau_son.py
"""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from chung import PHO_CAU_SON
from nen_chung import CO, DAT, NenGoc, gan4, ghep_canh, dan_phang, lam_mo, mau
from thu_vien import dung_atlas, ghi_atlas, gop_atlas

W, H = 1792, 1024
HAT = 20261102

# nhãn nền (CO, DAT chung mọi map)
GACH, DA_LAT, HO, DAI_PHUN, SONG, VANH, CAU, LE = range(2, 10)
DI_DUOC = (CO, DAT, GACH, DA_LAT, CAU, LE)

CHI_TIET = dict(tum=(1, 4), cum_hoa=0.35, dom=470, bui_co=0.12, hoa_le=620, soi=80, gon_ho=140, gon_song=260)

# ---------------------------------------------------------------- bố cục (ô, theo phác thảo)
PHO = (0, 250, W, 382)              # phố đi bộ lát gạch, rộng 132 ô, chạy ngang cả map
QUANG_TRUONG = (860, 380, W, 840)   # sân gạch quảng trường và quanh bến xe
SAN_DA = (1180, 590, 215, 150)      # sân đá tròn quanh đài phun (elip)
DAI = (1180, 580, 64, 46)           # mặt nước đài phun (elip); thành bồn rộng 8 ô
HO_ELIP = (460, 600, 330, 160)      # Hồ Son
LOI_DAO = (460, 600, 395, 222)      # lối dạo lát đá vòng quanh hồ (elip ngoài)
DAO = (562, 600, 70, 48)            # đảo tháp cổ
CAU_SON_X = (628, 816)              # Cầu Son đỏ: từ mép đảo sang lối dạo, vẽ vào nền
CAU_SON_DAY = 622                   # y mép dưới hình cầu
VEN_SONG = (0, 830, W, 902)         # đường ven sông lát gạch
SONG_Y = 902                        # mặt sông tới mép dưới map
# nhà ống mặt tiền: (id vật, x chân giữa); chân nhà ở y NHA_Y, mép trên phố
NHA_Y = 252
DAY_NHA = [("nha-ong-thoi-trang", 610), ("nha-ong-thu-cung", 803), ("nha-ong-cua-cuon", 976)]  # sát vách nhau
VIA_HE = (0, 250, W, 268)           # vỉa hè lát đá trước mặt tiền
LE_PHO = [(0, 268, W, 273), (860, 382, W, 388)]  # gờ đá: mép vỉa hè, ranh phố đi bộ với quảng trường
KHUNG_MAU = (480, 110)              # góc trên trái khung mẫu 960x540

# vật riêng của Phố Cầu Son (id, ảnh nguồn, chỉ số, k, fps, neo, chan, mo, canh)
VAT_RIENG = [
    ("cau-son", "cau-son-thap", [0], 1, 0, "day", None, False, "giua"),      # vẽ vào nền, không đặt như vật
    ("thap-co", "cau-son-thap", [1], 1, 0, "day", [-40, -26, 40, 0], True, "giua"),
]
VAT_THU_VIEN = ["lieu-ru", "lieu-ru-2", "cay-sau", "nha-ong-thoi-trang", "nha-ong-thu-cung", "nha-ong-cua-cuon", "dai-phun",
                "nuoc-phun", "den-pho", "den-pho-doi", "ghe-da", "bon-hoa-vuong", "bon-hoa-tron", "thung-rac", "thuyen-vit",
                "bo-cau", "meo-ngu", "sen", "sen-nho", "bui-hoa-giay", "bui-xanh", "bui-hoa-trang", "gon-nuoc-a", "gon-nuoc-b",
                "gon-nuoc-c", "chuon-chuon"]


def elip(cx, cy, rx, ry):
    yy, xx = np.mgrid[0:H, 0:W]
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1


def hcn(x0, y0, x1, y1):
    m = np.zeros((H, W), bool)
    m[max(0, y0):y1, max(0, x0):x1] = True
    return m


def ve_nhan():
    lab = np.full((H, W), CO, np.uint8)
    lab[hcn(*PHO)] = GACH
    lab[hcn(*QUANG_TRUONG)] = GACH
    lab[elip(*SAN_DA)] = DA_LAT
    cx, cy, rx, ry = DAI
    lab[elip(cx, cy, rx + 8, ry + 8)] = VANH
    lab[elip(*DAI)] = DAI_PHUN
    lab[elip(*LOI_DAO) & (lab == CO)] = DA_LAT
    lab[hcn(*VIA_HE)] = DA_LAT
    for r in LE_PHO:
        lab[hcn(*r)] = LE
    lab[elip(*HO_ELIP)] = HO
    lab[elip(*DAO)] = CO
    lab[hcn(*VEN_SONG)] = GACH
    lab[SONG_Y:, :] = SONG
    return lab


def mat_na_quanh_dao(lab):
    """Nước quanh đảo (loại quanh-dao, cá riêng của đảo tháp và Cầu Son): nước hồ cách bờ đảo hoặc mặt Cầu Son không quá 40 ô."""
    gan = (elip(*DAO) | (lab == CAU)).astype(np.uint8)
    d = cv2.distanceTransform(1 - gan, cv2.DIST_L2, 5)
    return (lab == HO) & (d <= 40)


class Nen(NenGoc):
    def __init__(s, lab):
        super().__init__(lab, HAT, CHI_TIET)

    def co(s):
        yy, xx = np.mgrid[0:H, 0:W]
        super().co((yy < 40) | (xx < 60))

    def gach(s):
        """Gạch lát đỏ cam phố đi bộ: gạch 14x7 so le, mạch vữa sẫm, mép trên gạch bắt sáng, vài viên sẫm, vài viên mòn."""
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
        mau_o = np.where(sam, 1, 0)
        out = np.empty((len(ys), 3), np.uint8)
        out[:] = mau("#D9774E")
        out[sam] = mau("#C4623D")
        out[(ky == 0) & ~sam & (kx < 12)] = mau("#EE9A6A")
        out[(ky == 6) | (kx == 13)] = mau("#A84F33")
        s.rgb[ys, xs] = out
        del mau_o
        # viên gạch mòn sáng lẻ
        for _ in range(int(m.sum() / 2600)):
            y, x = int(r.integers(0, H)), int(r.integers(0, W))
            if m[y, x]:
                y0, x0 = y - y % 7, x - (x + ((y // 7) % 2) * 7) % 14
                for yy in range(y0 + 1, y0 + 5):
                    for xx in range(x0 + 2, x0 + 11):
                        s.dat(xx, yy, "#EE9A6A", GACH)
                s.dem_them("gạch mòn")

    def da_lat(s):
        """Lối dạo, sân tròn lát đá: phiên đá 18x11 so le 4 tông, mạch xám, mép trên bắt sáng."""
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
        # viền sân tròn: một vòng đá sẫm 6 ô
        san = elip(*SAN_DA)
        vien_san = san & ~elip(SAN_DA[0], SAN_DA[1], SAN_DA[2] - 6, SAN_DA[3] - 6)
        s.rgb[vien_san & m] = mau("#CBB799")
        s.rgb[vien_san & m & ((np.mgrid[0:H, 0:W][1] // 7) % 2 == 0) & gan4(~san)] = mau("#A1A09B")

    def le(s):
        """Gờ đá 5-6 ô: mép vỉa hè, ranh phố đi bộ với quảng trường (khối 12 ô, mép trên sáng, chân sẫm)."""
        m = s.lab == LE
        ys, xs = np.where(m)
        out = np.empty((len(ys), 3), np.uint8)
        out[:] = mau("#D7D5D4")
        out[(xs // 12) % 2 == 0] = mau("#EADBBD")
        s.rgb[ys, xs] = out
        tren = m & ~np.roll(m, 1, 0)
        duoi = m & ~np.roll(m, -1, 0)
        s.rgb[tren] = mau("#F6F2E8")
        s.rgb[duoi] = mau("#A1A09B")
        s.rgb[m & (np.mgrid[0:H, 0:W][1] % 12 == 0) & ~tren] = mau("#A1A09B")

    def bo_da(s, nuoc, sau_bo):
        """Mép hồ, bồn đài, bờ kè lát đá: gờ đá 5 ô trên lối dạo sát nước (khối 10 ô, mạch xám, mép trên sáng),
        mặt đứng đá 3 ô phía trên mặt nước, bóng xanh sẫm 1 ô; hai bên trái phải một ô viền xám."""
        dist = cv2.distanceTransform((~nuoc).astype(np.uint8), cv2.DIST_L2, 5)
        go = (dist > 0) & (dist <= 5) & np.isin(s.lab, sau_bo)
        ys, xs = np.where(go)
        out = np.empty((len(ys), 3), np.uint8)
        out[:] = mau("#D7D5D4")
        out[(xs // 10 + ys // 5) % 2 == 0] = mau("#EADBBD")
        out[xs % 10 == 0] = mau("#A1A09B")
        s.rgb[ys, xs] = out
        s.rgb[go & (dist > 4.5)] = mau("#F6F2E8")
        for y in range(1, H):
            for x in range(W):
                if not nuoc[y, x]:
                    continue
                if not nuoc[y - 1, x]:
                    s.rgb[y, x] = mau("#A1A09B")
                elif y >= 2 and not nuoc[y - 2, x]:
                    s.rgb[y, x] = mau("#878378")
                elif y >= 3 and not nuoc[y - 3, x]:
                    s.rgb[y, x] = mau("#69675D")
                elif y >= 4 and not nuoc[y - 4, x]:
                    s.rgb[y, x] = mau("#098CD1")
                elif (x >= 1 and not nuoc[y, x - 1]) or (x < W - 1 and not nuoc[y, x + 1]):
                    s.rgb[y, x] = mau("#A1A09B")
                elif y < H - 1 and not nuoc[y + 1, x]:
                    s.rgb[y, x] = mau("#B2E7F7")

    def nuoc(s):
        nuoc_all = np.isin(s.lab, (HO, DAI_PHUN, SONG))
        dist = cv2.distanceTransform(nuoc_all.astype(np.uint8), cv2.DIST_L2, 5)
        s.rgb[nuoc_all] = mau("#3CBBF0")
        s.rgb[nuoc_all & (dist <= 4)] = mau("#5DC7FD")
        # sông: dải sâu xa bờ (song-sau), ranh sáng 1 ô
        sau = (s.lab == SONG) & (np.mgrid[0:H, 0:W][0] >= 965)
        s.rgb[sau] = mau("#0EA7EA")
        s.rgb[(s.lab == SONG) & ~sau & gan4(sau)] = mau("#21BDFB")
        s.gon_trang(HO, CHI_TIET["gon_ho"], 440, 760, 8, dist, "gạch gợn hồ")
        s.gon_trang(SONG, CHI_TIET["gon_song"], SONG_Y + 8, H - 4, 8, dist, "gạch gợn sông")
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
        s.bo_da(nuoc_all, (DA_LAT, GACH, CO, VANH))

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


def bo_tri():
    """Vật trong khung mẫu (bước 1). Thoáng như Bến Ông Ba: cây dồn ra rìa, đồ nhỏ gom cụm, lối chính để trống."""
    v = []

    def dv(id_, x, y, lat=False):
        v.append({"id": id_, "x": int(x), "y": int(y), "lat": bool(lat)})

    for id_, x in DAY_NHA:
        dv(id_, x, NHA_Y)
    # ô trống phía sau phố (chỗ chung cư cũ ở bước 2): vài cây sấu
    dv("cay-sau", 1150, 246)
    dv("bui-xanh", 1222, 250)
    dv("cay-sau", 1300, 244, True)
    # bồn hoa trước khe nhà, đèn phố mép dưới phố
    dv("bon-hoa-vuong", 520, 268)
    dv("bon-hoa-vuong", 1062, 268)
    dv("den-pho-doi", 700, 386)
    dv("den-pho-doi", 1090, 386)
    # góc hồ: liễu ven hồ, bụi hoa, ghế đá có mèo nằm cạnh
    dv("lieu-ru", 826, 500)
    dv("lieu-ru-2", 742, 440, True)
    dv("bui-hoa-giay", 820, 430)
    dv("bui-hoa-trang", 846, 590)
    dv("ghe-da", 660, 418)
    dv("meo-ngu", 700, 424)
    dv("thap-co", 562, 640)
    # quảng trường: đài phun, 2 ghế, thùng rác, 2 đèn, bồn hoa tròn, cây sấu
    dv("dai-phun", 1180, 600)
    dv("nuoc-phun", 1180, 601)
    dv("ghe-da", 1180, 470)
    dv("thung-rac", 1222, 470)
    dv("den-pho", 1006, 600)
    dv("den-pho", 1354, 600)
    dv("bon-hoa-tron", 960, 470)
    dv("bon-hoa-tron", 1400, 470)
    dv("cay-sau", 1290, 430)
    # gợn nước động
    r = np.random.default_rng(HAT + 21)
    ho = elip(*HO_ELIP) & ~elip(DAO[0], DAO[1], DAO[2] + 20, DAO[3] + 16)
    n = 0
    while n < 12:
        x, y = int(r.integers(140, 780)), int(r.integers(450, 750))
        if ho[y, x] and not (600 <= x <= 830 and 570 <= y <= 630):
            dv(["gon-nuoc-a", "gon-nuoc-b", "gon-nuoc-c"][n % 3], x, y)
            n += 1
    for x, y in ((1150, 568), (1214, 586)):
        dv("gon-nuoc-c", x, y)
    return v


DAN = [("sen", 300, 520, False), ("sen-nho", 530, 482, False), ("sen-nho", 690, 690, True), ("sen-nho", 330, 700, False)]

CON_VAT = [
    {"loai": "thuyen-vit", "duong": [[700, 548], [740, 520], [660, 500]], "tocDo": 4},
    {"loai": "thuyen-vit", "duong": [[300, 690], [220, 650], [360, 640]], "tocDo": 4},
    *[{"loai": "bo-cau", "duong": [[1230 + 20 * i, 636 + 5 * (i % 2)], [1260 + 20 * i, 640 + 5 * (i % 2)]], "tocDo": 6} for i in range(3)],
    {"loai": "chuon-chuon", "duong": [[650, 470], [760, 460], [720, 480]], "tocDo": 18},
]


def nguoi_thuoc(cao):
    """Nhân vật mềm làm thước (AGENTS.md mục 3: diễn viên vẽ mịn, không thu về lưới): ảnh gốc nhan-vat/nguon/goc/nam-xuong.png
    thu mịn cho cao `cao` px (57 ô map ở x1, 114 px ở x2)."""
    goc = Path(__file__).resolve().parents[2] / "nhan-vat" / "nguon" / "goc" / "nam-xuong.png"
    im = Image.open(goc).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    return im.resize((round(im.width * cao / im.height), cao), Image.LANCZOS)


def dat_nguoi(anh, k, x, y, kx, ky):
    """Đặt nhân vật thước (chân giữa tại ô (x, y) của map) lên ảnh khung phóng xk."""
    n = nguoi_thuoc(57 * k)
    anh.alpha_composite(n, ((x - kx) * k - n.width // 2, (y - ky) * k - n.height))
    return anh


def main(tam=None):
    # atlas: vật riêng + vật thư viện
    at_rieng, bang_rieng, muc_rieng = dung_atlas(VAT_RIENG, {}, giu=PHO_CAU_SON)
    at, bang = gop_atlas(muc_rieng, bang_rieng, VAT_THU_VIEN)
    ghi_atlas(PHO_CAU_SON, at, bang)
    atlas = Image.fromarray(at)
    # nền
    lab = ve_nhan()
    n = Nen(lab)
    n.co()
    n.dat_loi()
    n.gach()
    n.da_lat()
    n.le()
    n.dao()
    n.nuoc()
    dan_phang(n.rgb, DAN, bang, atlas)
    # Cầu Son vẽ vào nền
    fx, fy, fw, fh = bang["cau-son"]["khung"][0]
    sp = at[fy:fy + fh, fx:fx + fw]
    x0, y0, mat_cau = cau_son(sp)
    ys, xs = np.where(sp[..., 3] > 0)
    n.rgb[ys + y0, xs + x0] = sp[ys, xs, :3]
    lab[mat_cau] = CAU
    # bóng đổ vật đứng
    vat = bo_tri()
    for o in vat:
        c = bang[o["id"]]["chan"]
        if c and not o["id"].startswith("nha-ong"):
            rx = max(6, (c[2] - c[0]) // 2 + 6)
            n.bong(o["x"] + 3, o["y"] - 2, rx, max(3, rx // 4), tren=(CO, DAT, GACH, DA_LAT),
                   them={"#D9774E": "#C4623D", "#EE9A6A": "#D9774E", "#C4623D": "#A84F33", "#EADBBD": "#CBB799",
                         "#D7D5D4": "#A1A09B", "#CBB799": "#B49871"})
    nen = n.rgb
    # ảnh duyệt khung mẫu
    canh = ghep_canh(nen, vat, bang, atlas, CON_VAT)
    kx, ky = KHUNG_MAU
    khung = canh.crop((kx, ky, kx + 960, ky + 540))
    x1 = dat_nguoi(khung.copy(), 1, 905, 470, kx, ky)
    x2 = dat_nguoi(khung.resize((1920, 1080), Image.NEAREST), 2, 905, 470, kx, ky)
    (PHO_CAU_SON / "xem").mkdir(parents=True, exist_ok=True)
    khung.save(PHO_CAU_SON / "xem" / "mau-khung.png", optimize=True)
    if tam:
        tam.mkdir(parents=True, exist_ok=True)
        x1.save(tam / "pho-cau-son-mau-x1.png", optimize=True)
        x2.save(tam / "pho-cau-son-mau-x2.png", optimize=True)
    so_mau = len(np.unique(np.array(khung.convert("RGB")).reshape(-1, 3), axis=0))
    print("atlas", at.shape[1], "x", at.shape[0], "vật", len(bang), "; vật đặt trong khung", len(vat), "; màu trong khung", so_mau)
    print("chi tiết nền:", ", ".join(f"{k} {v}" for k, v in n.dem.items()))
    # số đo nhanh trong khung: ô đi được, lối chính (phố đi bộ) hẹp nhất sau khi trừ hộp chặn vật
    di = np.isin(lab, DI_DUOC)
    for o in vat:
        c = bang[o["id"]]["chan"]
        if c:
            a0, b0, a1, b1 = c
            if o["lat"]:
                a0, a1 = -a1, -a0
            di[max(0, o["y"] + b0):o["y"] + b1 + 1, max(0, o["x"] + a0):o["x"] + a1 + 1] = False
    cot = [int(di[PHO[1]:PHO[3] + 30, x].sum()) for x in range(kx, kx + 960)]
    print("phố đi bộ trong khung: bề cao đi được hẹp nhất", min(cot), "ô")
    nuoc = np.isin(lab, (HO, DAI_PHUN))
    dist = cv2.distanceTransform((~nuoc).astype(np.uint8), cv2.DIST_L2, 5)
    print("ô câu được trong khung (đi được, cách nước hồ, đài không quá 30 ô):", int((di & (dist <= 30))[ky:ky + 540, kx:kx + 960].sum()))
    print("nước quanh đảo:", int(mat_na_quanh_dao(lab).sum()), "ô")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
