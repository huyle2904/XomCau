"""Dựng map Bến Cây Gạo ở lưới 960x540 (1 ô = 1 pixel nghệ thuật, người cao khoảng 57 ô, map 1504x864 ô).

Bố cục là map 640x360 cũ nhân 1,5, chỉnh lại quanh quán nước và cây gạo cho vừa cỡ vật mới.
Lượt làm thoáng (cho 20-30 người): bớt cây và đồ nhỏ, giảm chi tiết nền một nửa, sân rộng trước quán, lối chính không vật chặn.
Lượt làm thoáng 2 (người dùng khoanh): bỏ vườn rau, lu nước, chiếu phơi thóc, rào tre ngắn, chòi vá lưới, 2 bảng gỗ giữa sân;
bỏ bờ cỏ dưới cùng (sông chạy tới mép dưới map); ruộng làm lại thành thửa lúa nước, ngăn bằng bờ cỏ đứng câu được.
Lượt làm đẹp: 4 thửa lệch nhau bờ cong nhẹ, mỗi thửa một độ lúa; mương uốn có bèo, 2 ống cống nhỏ, gàu sòng; sân nhà Ông Ba
và sân giàn lưới thêm vết bánh xe, rơm vương, thóc, lá rụng, giọt nước lưới, bó củi, nong ớt, thúng chai, cuộn dây phao.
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


# cổng gỗ Xóm Nhà (lối vào nhà riêng, tai-lieu/thiet-ke/thiet-ke-game.md mục 7.1): chân cổng ở mép trên vùng đi được, giữa
# đống rơm và cây mít, lối đất 60 ô từ lối chính lên cổng rồi qua cổng vào lũy tre; lối giữa hai cột cổng đi được tới vùng chạm.
CONG_NHA = (556, 143)          # neo (giữa chân) của vật cong-xom-nha
LOI_NHA = 26                   # nửa bề rộng lối đi qua giữa hai cột cổng (khe giữa hai cột 59 ô)
BANG_NHA = (-24, -54, 50, 10)  # mặt bảng trống so với neo (đo trên vật cong-xom-nha 139x95): chữ "Xóm Nhà" do game vẽ
DUONG = [  # (các điểm, rộng); lối chính chạy qua sân, cách mặt quán một dải 50 ô để ghế, chõng không lấn lối
    ([(1520, 388), (1350, 391), (1200, 402), (1080, 440), (960, 476), (860, 484), (760, 472), (660, 440), (560, 385), (450, 345)], 96),
    ([(804, 480), (804, 612)], 86),    # xuống bến đá
    ([(240, 360), (240, 600)], 84),    # xuống giàn lưới, bờ sông
    ([(1180, 400), (1180, 612)], 84),  # xuống cầu tre
    ([(CONG_NHA[0], 392), (CONG_NHA[0], 0)], 60),  # lên cổng Xóm Nhà, qua cổng vào lũy tre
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
# ruộng: 4 thửa lúa nước lệch nhau (đa giác điểm điều khiển, làm tròn Chaikin nên bờ cong nhẹ, góc bo mềm), ngăn bằng bờ cỏ
# rộng 16-30 ô; bờ trên nằm sát lũy tre; thửa trái chia đôi bằng một bờ con chéo nhẹ. Mỗi thửa một độ lúa: lúa dày sẫm,
# lúa đang lên, mạ mới cấy (lộ nhiều nước). Lên bờ ruộng từ bãi cỏ bên trái (giữa quán và ruộng), đi bờ trên rồi xuống các
# bờ giữa; mương uốn nhẹ chạy liền dưới ruộng, nước thửa trái dưới, thửa phải xuống mương qua ống cống nhỏ dưới bờ (bờ dưới
# liền, không còn khe nước cắt bờ).
RUONG_O = [
    ([(1060, 172), (1122, 165), (1184, 168), (1187, 190), (1182, 210), (1120, 213), (1058, 207), (1056, 190)], "day"),
    ([(1058, 234), (1122, 229), (1184, 232), (1187, 258), (1178, 284), (1120, 290), (1062, 282), (1057, 258)], "lua"),
    ([(1206, 164), (1266, 158), (1324, 166), (1327, 226), (1320, 284), (1262, 288), (1208, 282), (1203, 224)], "ma"),
    ([(1348, 180), (1386, 174), (1420, 184), (1418, 232), (1414, 280), (1384, 286), (1350, 278), (1345, 230)], "lua"),
]
VUNG_O = (1356, 480, 1437, 519)  # vũng trâu (elip)
CONG = (1440, 345, 1504, 440)  # khe cổng cao 95 ô (lối chính rộng ít nhất 90 ô tới tận cổng)
GIOI_HAN = dict(tren=141, trai=78, phai=1431)  # vùng đi được nằm trong lũy tre, bụi tre hai bên
MUONG_X = (1066, W + 20)  # mương: đầu trái bo tròn (chừa lối 25 ô giữa quán và đầu mương lên bờ ruộng), đầu phải khuất dưới bụi tre
CONG_RUONG = [1146, 1398]  # x ống cống nhỏ: thửa dưới trái, thửa phải xả xuống mương
VET_BANH = [(600, 400), (548, 380), (506, 362), (482, 340), (476, 316)]  # tim vết bánh xe bò từ lối chính tới đống rơm
SAN_QUAN = (860, 500, 250, 115)  # vùng đo sân trống trước quán nước và quanh spawn (elip)
KHUNG_GOC = (330, 180)  # khung 960x540 quanh quán nước cho ảnh duyệt
# Mật độ chi tiết nền (túm cỏ mỗi ô 16x16, xác suất cụm hoa, số ô cỏ cho một đốm, xác suất bụi cỏ, số ô cỏ cho một hoa lẻ,
# số ô đất cho một hạt sỏi, số gạch gợn trên sông, số mảng bèo bám mép mương, khoảng cách hai khóm cỏ lau ven sông)
# Lượt làm thoáng giảm khoảng một nửa (bản trước: tum=(2, 6), cum_hoa=0.7, dom=260, bui_co=0.2, hoa_le=420, soi=30, gon_song=600,
# co_lau=(13, 24)); giữ 3 tông cỏ và vệt lá như cũ. Lượt làm đẹp đổi 60 đốm bèo lẻ thành mảng bèo bám mép.
CHI_TIET = dict(tum=(1, 4), cum_hoa=0.35, dom=470, bui_co=0.12, hoa_le=620, soi=80, gon_song=320, beo=18, co_lau=(26, 46))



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


def chaikin(ds, lan=1):
    """Cắt góc Chaikin `lan` lần trên đa giác kín: chỗ gãy giữa cạnh thành đường cong nhẹ."""
    p = np.array(ds, float)
    for _ in range(lan):
        q = np.roll(p, -1, 0)
        p = np.stack([0.75 * p + 0.25 * q, 0.25 * p + 0.75 * q], 1).reshape(-1, 2)
    return np.round(p).astype(np.int32)


def mat_na_thua(ds, bo=9):
    """Mặt nạ một thửa ruộng: đa giác 4 góc có điểm giữa cạnh lệch ra vào vài ô (bờ cong nhẹ, thửa méo như ruộng thật),
    góc lồi bo tròn bán kính `bo` bằng phép mở hình thái."""
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [chaikin(ds)], 1)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * bo + 1, 2 * bo + 1))
    return cv2.morphologyEx(m, cv2.MORPH_OPEN, k) > 0


def muong_y(x):
    """Tim mương (y) và nửa bề rộng tại cột x: uốn nhẹ, hẹp rộng dần; về phía phải nhích lên cho xa cổng."""
    t = x - MUONG_X[0]
    y = 316 + 3.5 * math.sin(t / 52) + 1.5 * math.sin(t / 21 + 1) - max(0, x - 1330) / 30
    return y, 10 + 1.5 * math.sin(x / 37)


def mat_na_muong():
    m = np.zeros((H, W), np.uint8)
    for x in range(MUONG_X[0], MUONG_X[1]):
        y, r = muong_y(x)
        cv2.circle(m, (x, round(y)), round(r), 1, -1)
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
    for ds, _ in RUONG_O:
        lab[mat_na_thua(ds)] = RUONG
    lab[mat_na_muong() & (lab != RUONG)] = MUONG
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
        # ruộng lúa nước: hàng khóm lúa 3 tông thẳng đều theo hàng, giữa hai hàng lộ dải nước xanh trong, vài gạch gợn trắng
        # ngắn trên dải nước; mỗi thửa một độ lúa (khóm, bước ngang, bước dọc, số gạch gợn): lúa đang lên, mạ mới cấy so le
        # (khóm nhỏ, lộ nhiều nước có vệt trời sáng, lác đác chỗ mạ chết chưa dặm), lúa dày sẫm gần kín nước
        khom = {
            "lua": ([".A..A..", "AABAABA", ".BBBBB.", "BBCBCBB", ".CCCCC.", "..E.E.."], 6, 10, 6),
            "ma": ([".A.A.", "ABABA", ".BCB.", "..E.."], 9, 10, 10),
            "day": (["..A.A..", ".AABAA.", "AABBBAA", "BACBCAB", "BCCCCCB", ".CDCDC.", "..E.E.."], 6, 9, 3),
        }
        bang_khom = {"A": "#98D83E", "B": "#60BC29", "C": "#309533", "D": "#247920", "E": "#3299C7"}
        r = np.random.default_rng(HAT + 61)
        nuoc_ruong = tuple(mau("#3CBBF0"))
        for ds, loai in RUONG_O:
            m = mat_na_thua(ds)
            dm = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
            s.rgb[m] = mau("#3CBBF0")
            hinh, buoc_x, buoc_y, so_gon = khom[loai]
            kh, kw = len(hinh), len(hinh[0])
            ys, xs = np.where(m)
            x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
            hang_y = list(range(y0 + 5, y1 - kh - 1, buoc_y))
            lech_y = (y1 - kh - 2 - hang_y[-1]) // 2
            hang_y = [y + lech_y for y in hang_y]
            for i, ky in enumerate(hang_y):
                s.dem_them("hàng lúa")
                lech_x = buoc_x // 2 if loai == "ma" and i % 2 else 0
                for kx in range(x0 + 3 + lech_x, x1 - kw, buoc_x):
                    if not all(dm[ky + dy, kx + dx] > 2 for dy in (0, kh - 1) for dx in (0, kw - 1)):
                        continue
                    if loai == "ma" and r.random() < 0.05:
                        continue
                    for dy, hang in enumerate(hinh):
                        for dx, c in enumerate(hang):
                            if c != ".":
                                s.dat(kx + dx, ky + dy, bang_khom[c], RUONG)
            # gạch gợn trắng ngắn (mạ mới cấy thêm vệt trời sáng dài) nằm trên dải nước giữa hai hàng
            for k in range(so_gon + (8 if loai == "ma" else 0)):
                vet_troi = k >= so_gon
                dai = int(r.integers(8, 15)) if vet_troi else 6
                y = int(r.choice(hang_y)) + kh + (buoc_y - kh) // 2
                x = int(r.integers(x0 + 8, x1 - dai - 8))
                if all(m[y, x + i] and dm[y, x + i] > 4 and tuple(s.rgb[y, x + i]) == nuoc_ruong for i in range(dai)):
                    s.dem_them("vệt trời ruộng mạ" if vet_troi else "gạch gợn ruộng")
                    for i in range(dai):
                        s.dat(x + i, y, "#5DC7FD" if vet_troi else ("#B2E7F7" if i in (0, 5) else "#F6F2E8"))
        v = s.lab == VUNG
        s.rgb[v] = mau("#B49871")
        s.rgb[v & (dist <= 2)] = mau("#CBB799")
        # gạch gợn trắng ngắn tĩnh trên sông
        s.gon_trang(SONG, CHI_TIET["gon_song"], bo_song(0) + 10, H - 4, 8, dist, "gạch gợn sông")
        s.bo(nuoc, np.isin(s.lab, (DA, TRE, VAN)), s.lab == VUNG)
        # mép trái, phải của ruộng và mương: viền cỏ sẫm 1 ô cho bờ đọc rõ
        ruong = np.isin(s.lab, (RUONG, MUONG))
        p = np.pad(ruong, 1)
        ke_ngang = (p[1:-1, :-2] | p[1:-1, 2:]) & (s.lab == CO) & ~ruong
        s.rgb[ke_ngang] = mau("#309533")
        s.muong()

    def muong(s):
        """Mương: bèo tấm bám mép thành từng mảng đốm xanh (dồn ở đầu mương và chỗ uốn), vài khóm bèo cái; nước xả ở miệng
        ống cống nhỏ (bọt trắng hình quạt). Vẽ sau mặt đứng bờ, chỉ lên ô còn màu mặt nước."""
        mat = {tuple(mau("#3CBBF0")), tuple(mau("#5DC7FD"))}
        r = np.random.default_rng(HAT + 67)

        def diem(x, y, h):
            if 0 <= y < H and 0 <= x < W and s.lab[y, x] == MUONG and tuple(s.rgb[y, x]) in mat:
                s.rgb[y, x] = mau(h)

        def mang(cx, cy, rx, ry):
            s.dem_them("mảng bèo")
            for y in range(cy - ry, cy + ry + 1):
                for x in range(cx - rx, cx + rx + 1):
                    d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                    if d <= 1 and r.random() < 0.75 - 0.4 * d:
                        diem(x, y, ["#98D83E", "#98D83E", "#60BC29", "#ACE223"][int(r.integers(0, 4))])

        x0 = MUONG_X[0]
        y, _ = muong_y(x0 + 10)
        mang(x0 + 10, round(y), 12, 7)  # đầu mương nước đứng: bèo dày
        for _ in range(CHI_TIET["beo"]):
            x = int(r.integers(x0 + 24, 1440))
            y, hw = muong_y(x)
            ben = 1 if r.random() < 0.5 else -1
            mang(x, round(y + ben * (hw - 3)), int(r.integers(4, 10)), int(r.integers(2, 4)))
        for _ in range(5):  # bèo cái: hoa thị lá 3 tông
            x = int(r.integers(x0 + 20, 1420))
            y, _ = muong_y(x)
            y = round(y) + int(r.integers(-3, 4))
            s.dem_them("khóm bèo cái")
            for dx, dy, h in ((0, -1, "#ACE223"), (-1, 0, "#98D83E"), (1, 0, "#98D83E"), (0, 0, "#60BC29"), (0, 1, "#309533"),
                              (-2, 0, "#60BC29"), (2, 0, "#60BC29"), (-1, 1, "#309533"), (1, 1, "#309533")):
                diem(x + dx, y + dy, h)
        for x in CONG_RUONG:  # nước xả ở miệng ống cống: quạt bọt trắng dưới miệng ống
            y, hw = muong_y(x)
            y0 = round(y - hw) + 3
            for k in range(6):
                for dx in range(-2 - k // 2, 3 + k // 2):
                    if abs(dx) == 2 + k // 2 or (k + dx) % 3 == 0:
                        diem(x + dx, y0 + k, "#F6F2E8" if k < 3 else "#B2E7F7")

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

    def san_lang(s):
        """Chi tiết nền sân nhà Ông Ba và sân giàn lưới (vừa phải, đều nằm phẳng, không chặn lối): vết bánh xe bò chở rơm từ lối
        chính vào tận đống rơm, rơm vương, thóc rải cho gà, lá mít, lá chuối khô rụng, nước nhỏ giọt dưới giàn lưới."""
        r = np.random.default_rng(HAT + 171)
        # vết bánh xe: 2 rãnh cách nhau 10 ô theo đường Catmull-Rom qua VET_BANH; rãnh sẫm 2 ô, mép dưới bắt sáng; đứt quãng
        # theo nhiễu, nhạt dần ở cuối (chỗ xe dừng dỡ rơm trước đống rơm)
        n = lam_mo(H, W, 5, HAT + 172)
        p = np.array(VET_BANH, float)
        diem = []
        for i in range(len(p) - 1):
            p0, p1, p2, p3 = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
            for t in np.linspace(0, 1, 80, endpoint=False):
                diem.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                   + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
        ranh = set()
        for i, (x, y) in enumerate(diem):
            tx, ty = diem[min(i + 1, len(diem) - 1)] - diem[max(i - 1, 0)]
            dai = math.hypot(tx, ty) or 1
            for ben in (-5, 5):
                px, py = round(x - ty / dai * ben), round(y + tx / dai * ben)
                if n[py, px] > 0.22 + 0.5 * max(0, i / len(diem) - 0.88):
                    ranh |= {(q, py) for q in (px, px + 1) if s.la(py, q, DAT)}
        for px, py in ranh:
            s.rgb[py, px] = mau("#C68236")
        for px, py in ranh:
            if (px, py + 1) not in ranh:
                s.dat(px, py + 1, "#F1B274", DAT)
        s.dem_them("ô vết bánh xe", len(ranh))

        def nhanh(x, y, ds, chi=(CO, DAT)):
            for dx, dy, h in ds:
                s.dat(x + dx, y + dy, h, *chi)

        def trong_elip(cx, cy, rx, ry):
            while True:
                x, y = r.uniform(-1, 1), r.uniform(-1, 1)
                if x * x + y * y <= 1:
                    return round(cx + x * rx), round(cy + y * ry)

        # rơm vương quanh chân đống rơm và rơi dọc vết xe: cọng 3-5 ô vàng rơm, đầu sáng
        CONG_ROM = [[(0, 0), (1, 0), (2, 0), (3, 0)], [(0, 0), (1, 1), (2, 1), (3, 2)], [(0, 1), (1, 1), (2, 0), (3, 0)],
                    [(0, 0), (1, 0), (2, 1)]]
        for k in range(22):
            x, y = trong_elip(486, 304, 48, 12) if k < 16 else tuple(round(v) for v in diem[int(r.integers(0, len(diem) // 2))])
            hinh = CONG_ROM[int(r.integers(0, len(CONG_ROM)))]
            nhanh(x, y, [(dx, dy, "#F9D78A" if j == len(hinh) - 1 else "#F0BE59") for j, (dx, dy) in enumerate(hinh)])
            s.dem_them("cọng rơm")
        # thóc rải cho gà trước chuồng gà, chỗ đàn gà đi
        for _ in range(26):
            x, y = trong_elip(292, 390, 54, 10)
            s.dat(x, y, "#F9D78A" if r.random() < 0.6 else "#F0C254", CO, DAT)
            s.dem_them("hạt thóc")
        # lá rụng: lá mít vàng, nâu, xanh dưới tán mít; lá chuối khô dưới bụi chuối; vài lá bay ra sân
        LA = [[(0, 0, 0), (1, 0, 0), (1, 1, 1)], [(0, 0, 0), (1, 1, 0), (1, 0, 1)], [(0, 0, 0), (1, 0, 0), (2, 0, 1)],
              [(0, 0, 0), (0, 1, 1), (1, 1, 0)]]
        MAU_LA = [("#F0C254", "#E7AC1F"), ("#C68236", "#A66E3C"), ("#98D83E", "#60BC29"), ("#F1B274", "#C68236")]
        for cx, cy, rx, ry, so, mau_ in ((676, 318, 72, 22, 16, (0, 1, 2)), (106, 314, 34, 12, 6, (1, 3)),
                                         (306, 345, 170, 36, 6, (0, 1, 3))):
            for _ in range(so):
                x, y = trong_elip(cx, cy, rx, ry)
                c = MAU_LA[mau_[int(r.integers(0, len(mau_)))]]
                nhanh(x, y, [(dx, dy, c[k]) for dx, dy, k in LA[int(r.integers(0, len(LA)))]])
                s.dem_them("lá rụng")
        # nước nhỏ giọt dưới lưới đang phơi: đốm đất ướt sẫm 1-3 ô (sẫm hơn bóng giàn nên vẫn thấy trong bóng)
        for _ in range(9):
            x, y = trong_elip(152, 566, 20, 5)
            for dx, dy in [(0, 0), (1, 0), (0, 1)][: int(r.integers(1, 4))]:
                s.dat(x + dx, y + dy, "#A66E3C", DAT)
            s.dem_them("giọt nước lưới")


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
        id_, y_, lat_ = f"bui-tre-{int(r.integers(1, 6))}", 116 + int(r.integers(-5, 6)), r.random() < 0.5
        if abs(x - CONG_NHA[0]) >= 100:  # chừa chỗ cổng Xóm Nhà và lối vào xóm sau cổng
            dv(id_, x, y_, lat_)
        x += int(r.integers(96, 126))
    dv("cong-xom-nha", *CONG_NHA)
    for x in (180, 420, 700, 1010):
        dv(f"bui-tre-{[1, 2, 3, 5][int(r.integers(0, 4))]}", x, 142 + int(r.integers(-3, 4)), r.random() < 0.5)
    for x_neo, ds_y in ((30, (230, 350, 470, 590)), (1474, (220, 300, 500, 600))):
        for y in ds_y:
            dv(f"bui-tre-{[1, 2, 3, 5][int(r.integers(0, 4))]}", x_neo + int(r.integers(-6, 7)), y + int(r.integers(-8, 9)), r.random() < 0.5)
    # nhà Ông Ba, sân phơi thoáng: cụm đồ của nhà (giếng, đống rơm, chuồng gà, bó củi; nong ớt dán nền ở DAN)
    dv("nha-la", 294, 294)
    ok = vat_lib["nha-la"].get("ongKhoi")
    if ok:
        dv("khoi-bep", 294 + ok[0], 295)
    dv("chuong-ga", 372, 424)
    dv("gieng", *GIENG)
    dv("chuoi", 100, 296)
    dv("dong-rom", 484, 294)
    dv("cay-mit", 676, 300)
    dv("bui-hoa-trang", 165, 458)
    dv("bo-cui", 374, 304)  # bó củi dựa chân tường, dưới bếp (ngoài lối chính)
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
    dv("thung-chai", 336, 580)  # thúng chai úp phơi cạnh lối xuống sông
    # ruộng, mương: gàu sòng dựng bờ nam đầu mương, gàu treo trên mặt nước; ống cống nhỏ xả nước thửa trái, thửa phải
    y, hw = muong_y(1094)
    dv("gau-song", 1094, round(y + hw) + 6)
    for x in CONG_RUONG:
        y, hw = muong_y(x)
        dv("cong-nho", x, round(y - hw) + 3)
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
    for x in (1180, 1300) + tuple(CONG_RUONG):  # gợn trên mương (dưới miệng 2 ống cống là nước xả)
        y, hw = muong_y(x)
        dv("gon-nuoc-c", x, round(y - hw) + (10 if x in CONG_RUONG else round(hw) + 2))
    return v


# hình phẳng dán thẳng vào nền: (id, x, y, lật)
DAN = [
    ("sen", 190, 700, False), ("sen-nho", 615, 696, False), ("sen", 1470, 700, True),
    ("luc-binh", 1300, 852, True), ("luc-binh", 110, 816, False), ("beo", 520, 790, False), ("da-cum", 1020, 612, False),
    ("beo", 1040, 846, True), ("nong-ot", 198, 352, False), ("phao-luoi", 166, 600, False),
]

NPC = [
    # trước góc trái chõng tre (chõng y 414 vẽ sau người đứng sau nó, từng che mặt Ông Ba), giữa ghế đẩu và chõng
    {"id": "ong-ba", "x": 858, "y": 432, "huong": "xuong", "viec": "rot-che"},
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
    {"loai": "co", "duong": [[1104, 262], [1124, 256], [1114, 248]], "tocDo": 2},
    {"loai": "co", "duong": [[1372, 262], [1388, 256], [1396, 268]], "tocDo": 2},
    {"loai": "chuon-chuon", "duong": [[1080, 303], [1230, 294], [1380, 306], [1410, 294], [1230, 309]], "tocDo": 21},
    {"loai": "chuon-chuon", "duong": [[165, 606], [345, 594], [285, 612]], "tocDo": 18},
]


# giếng nhà Ông Ba (neo vật) và miệng giếng: nước `gieng` (Cá Bống Của Tấm, sinh-vat/du-lieu.json `goi`) nằm trong hình vật giếng,
# luôn là camCau (game mở riêng cho người gọi bống); không đi được; z: phao trên nước này vẽ sau thân giếng
GIENG = (118, 400)
MIENG_GIENG = (0, -22.5, 12, 4)  # tâm lệch so với neo, bán trục ngang, dọc (ô), khớp mặt nước trong ảnh giếng


def mieng_gieng():
    yy, xx = np.mgrid[0:H, 0:W]
    dx, dy, rx, ry = MIENG_GIENG
    return ((xx + 0.5 - GIENG[0] - dx) / rx) ** 2 + ((yy + 0.5 - GIENG[1] - dy) / ry) ** 2 <= 1


# ---------------------------------------------------------------- dữ liệu va chạm, nước
def du_lieu_va_cham(lab, vat_lib, sau):
    yy, xx = np.mgrid[0:H, 0:W]
    di = np.isin(lab, DI_DUOC)
    g = GIOI_HAN
    di &= (yy >= g["tren"]) & (xx >= g["trai"]) & ((xx <= g["phai"]) | ((yy >= CONG[1]) & (yy <= CONG[3])))
    di |= (yy >= CONG_NHA[1] - 40) & (yy < g["tren"]) & (abs(xx - CONG_NHA[0]) <= LOI_NHA) & np.isin(lab, DI_DUOC)
    gieng = mieng_gieng()
    di &= ~gieng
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
    gieng_poly = [p["ngoai"] for p in da_giac(gieng)]
    nuoc += [{"poly": p, "loai": "gieng", "z": GIENG[1] + 1} for p in gieng_poly]
    cam = [p["ngoai"] for p in da_giac(lab == VUNG)] + gieng_poly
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
    di |= (yy >= CONG_NHA[1] - 40) & (yy < g["tren"]) & (abs(xx - CONG_NHA[0]) <= LOI_NHA) & np.isin(lab, DI_DUOC)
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
    n.san_lang()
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
        "id": "ben-ong-ba", "ten": "Bến Cây Gạo", "o": O,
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
                  "den": {"map": "pho-cau-son", "cong": "trai"}, "nhan": "Phố Cầu Son", "spawn": {"x": 1400, "y": 390, "huong": "trai"}},
                 # cổng Xóm Nhà: đích "nha" là nhà riêng của người chơi (game chọn map nha-cap-<cấp>), `bang` là mặt bảng trống
                 # của vật cong-xom-nha (toạ độ ô map) để game viết chữ nhãn lên
                 {"id": "xom-nha", "vung": [CONG_NHA[0] - LOI_NHA, CONG_NHA[1] - 40, 2 * LOI_NHA, 26],
                  "den": {"map": "nha", "cong": "cua"}, "nhan": "Xóm Nhà",
                  "spawn": {"x": CONG_NHA[0], "y": CONG_NHA[1] + 36, "huong": "xuong"},
                  "bang": [CONG_NHA[0] + BANG_NHA[0], CONG_NHA[1] + BANG_NHA[1], BANG_NHA[2], BANG_NHA[3]]}],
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
    mau_nuoc = {"song": (40, 120, 255, 110), "sau": (20, 30, 160, 140), "muong": (0, 230, 230, 130), "ruong": (120, 255, 60, 130), "vung": (160, 90, 30, 160),
                "gieng": (255, 60, 200, 170)}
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
