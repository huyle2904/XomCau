"""Thư viện vật dùng chung mọi map (AGENTS.md mục 7): map/thu-vien/vat.png + vat.json.

Vật dùng lại được (cây, bụi, hoa, nhà phố, ghế, đèn, rào, xe, con vật, gợn nước...) vẽ một lần ở đây; vật riêng một map
(cây gạo, quán nước, nhà lá Ông Ba, Cầu Son, tháp cổ, showroom, quầy cá...) để trong script map đó. Script map lấy vật thư viện
bằng `gop_atlas(vật riêng, ids)` và ghi atlas của map (map/<id>/vat.png, vat.json), nên game vẫn đọc một vat.json mỗi map.

Cách dựng (map/README.md mục 5): ảnh AI pixel art trong nguon/, bắt lưới riêng từng vật, xoá nền, alpha cứng, ánh xạ 59 màu đầu
của bảng màu map, viền ngoài 1 ô #3F2E2B, không phóng to, không co giãn lẻ; hình nhỏ cần đúng cỡ và hoạt ảnh vẽ thẳng trên lưới
bằng code (phần "vẽ trên lưới" dưới đây, script map dùng chung).
`k` nguyên: đồ nhỏ AI vẽ to gấp k thì bắt lưới ở ô gấp k lần ô AI (mỗi ô lấy màu đa số); `k` số thực: ảnh AI vẽ mịn không có lưới
rõ thì bắt lưới đều, mỗi ô k px ảnh nguồn (chọn k để vật ra đúng cỡ mục tiêu, tach_vat.bat_luoi_deu).
Thư viện là nguồn pixel của vật: dựng lại giữ nguyên pixel vật đã có trong atlas (cùng nguồn), chỉ bắt lưới vật mới hoặc vật
đổi nguồn; vật của Bến Cây Gạo chuyển vào đây giữ đúng pixel cũ.
Chạy: python thu_vien.py
"""
import json
import math

import cv2
import numpy as np
from PIL import Image

from chung import M, THU_VIEN
from tach_vat import cac_vat, co_nen_trang, mot_vat, tai

HAT_LUOI = 20261102  # hạt cho k-means khi lấy màu đa số, đặt lại trước mỗi vật


# ---------------------------------------------------------------- vẽ trên lưới
def anh(w, h):
    return np.zeros((h, w, 4), np.uint8)


def ve(a, x, y, mau):
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x, :3] = M(mau)
        a[y, x, 3] = 255


def hcn(a, x0, y0, x1, y1, mau):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            ve(a, x, y, mau)


def vien(a, mau="#3F2E2B"):
    """Thêm viền ngoài kín 1 ô (4 hướng), ảnh nở thêm 1 ô mỗi bên."""
    m = a[..., 3] > 0
    b = np.zeros((a.shape[0] + 2, a.shape[1] + 2, 4), np.uint8)
    b[1:-1, 1:-1] = a
    p = np.pad(m, 1)
    q = np.pad(p, 1)
    ngoai = ~p & (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:])
    b[ngoai, :3] = M(mau)
    b[ngoai, 3] = 255
    return b


def tu_chu(hang, bang):
    """Ảnh từ lưới chữ: mỗi ký tự một ô, '.' là trong suốt."""
    a = anh(max(len(r) for r in hang), len(hang))
    for y, r in enumerate(hang):
        for x, c in enumerate(r):
            if c != ".":
                ve(a, x, y, bang[c])
    return a


def tho(a):
    """Khung thở: nửa trên của hình nâng lên 1 ô."""
    h = a.shape[0]
    b = np.zeros((h + 1, a.shape[1], 4), np.uint8)
    cat = int(h * 0.55)
    b[0:cat] = a[0:cat]
    b[cat:] = a[cat - 1:]
    c = np.zeros_like(b)
    c[1:] = a
    return [c, b]


def dong_khung(ds, canh):
    """Đặt các khung hoạt ảnh vào cùng một cỡ, căn theo đáy giữa hoặc đáy phải."""
    W = max(a.shape[1] for a in ds)
    H = max(a.shape[0] for a in ds)
    out = []
    for a in ds:
        b = np.zeros((H, W, 4), np.uint8)
        h, w = a.shape[:2]
        x = (W - w) // 2 if canh == "giua" else W - w
        b[H - h:, x:x + w] = a
        out.append(b)
    return out


def xep_atlas(muc, rong=2048):
    """Xếp kệ theo chiều cao; trang tối đa 2048 ô."""
    o = sorted(muc, key=lambda m: -m[1][0].shape[0])
    x = y = cao_ke = 0
    vi_tri = {}
    for id_, ds in o:
        h, w = ds[0].shape[:2]
        tong = len(ds) * (w + 1)
        if x + tong > rong:
            x, y, cao_ke = 0, y + cao_ke + 1, 0
        vi_tri[id_] = [[x + i * (w + 1), y, w, h] for i in range(len(ds))]
        x += tong
        cao_ke = max(cao_ke, h)
    H = y + cao_ke
    assert H <= 2048, H
    at = np.zeros((H, rong, 4), np.uint8)
    for id_, ds in o:
        for (fx, fy, w, h), a in zip(vi_tri[id_], ds):
            at[fy:fy + h, fx:fx + w] = a
    return at, vi_tri


# ---------------------------------------------------------------- vật vẽ bằng code
BANG_GA = {"R": "#E63A22", "H": "#C68236", "E": "#3F2E2B", "Y": "#F0C254", "D": "#804F2B", "B": "#C68236",
           "L": "#E5A14D", "W": "#A66E3C", "K": "#E7AC1F", "S": "#F1B274"}
GA = [
    ["...RR...........",
     "..RRRR......DD..",
     "..HHHHH....DDDD.",
     ".HEHHHH...DDBBD.",
     "YHHSHHHBBBBBBBD.",
     "YYRHHHBBBBBBBBD.",
     "..RHLLLBBBBBBBD.",
     "...LLLLLLBBBBB..",
     "...LLLLWWWWBBB..",
     "....LLWWWWWBB...",
     ".....BBBBBBB....",
     "......K...K.....",
     ".....KK..KK....."],
    ["............DD..",
     "...........DDDD.",
     "..........DDBBD.",
     "......BBBBBBBBD.",
     ".....BBBBBBBBBD.",
     "..RR.LLLBBBBBBD.",
     ".RRRRLLLLBBBBB..",
     ".HHHHLLLWWWWBB..",
     "HEHHHLLWWWWWB...",
     "YHHSHBBBBBBB....",
     "YYRHH.BBBB......",
     "......K...K.....",
     ".....KK..KK....."],
]
BANG_GA_CON = {"Y": "#F7E82A", "S": "#F0C254", "A": "#F66335", "E": "#3F2E2B", "K": "#E7AC1F"}
GA_CON = [
    [".YY....",
     "YEY....",
     "AYYYYY.",
     ".YYYYSY",
     ".SYYSS.",
     "..K.K.."],
    [".YY....",
     "YEY....",
     "AYYYYY.",
     ".YYYYSY",
     ".SYYSS.",
     "...KK.."],
]
BANG_VIT = {"W": "#F6F2E8", "G": "#D7D5D4", "A": "#F66335", "E": "#3F2E2B", "Y": "#F0C254"}
VIT_1 = ["..WWW...............",
         ".WWEWW..............",
         "AAWWWW..............",
         "..WWWW..........WW..",
         "...WWWW........WWW..",
         "...WWWWWWWWWWWWWWW..",
         "..WWWWWWWWWWGGWWWW..",
         "..WWWWWWWWGGGGWWWW..",
         "...WWWWWWWWWWWWWW...",
         "....GGGGGGGGGGGG...."]


def vit():
    """Hai khung vịt cùng dáng: khung 2 cúi đầu xuống 1 ô, thân giữ nguyên."""
    k1 = VIT_1
    k2 = ["......" + r[6:] if i == 0 else r for i, r in enumerate(k1)]
    k2 = [k2[0]] + [k1[i - 1][:6] + k1[i][6:] for i in range(1, len(k1))]
    return [vien(tu_chu(k1, BANG_VIT)), vien(tu_chu(k2, BANG_VIT))]


def chieu_co():
    a = anh(51, 33)
    for y in range(33):
        for x in range(51):
            h = "#E7AC1F" if y % 3 == 0 else "#F0BE59"
            if x % 9 == 4:
                h = "#E5A14D"
            if y in (0, 32) or x in (0, 50):
                h = "#C68236"
            if y in (1, 31) and 0 < x < 50:
                h = "#AD2E21"
            ve(a, x, y, h)
    hcn(a, 12, 5, 38, 27, "#F9D78A")
    for x in range(12, 39, 3):
        hcn(a, x, 5, x, 27, "#A66E3C")
    for y in range(5, 28, 3):
        hcn(a, 12, y, 38, y, "#A66E3C")
    hcn(a, 13, 15, 38, 16, "#B2E7F7")
    for x, y, m in [(14, 6, "#E63A22"), (23, 6, "#E63A22"), (32, 9, "#E63A22"), (20, 12, "#E63A22"),
                    (17, 21, "#44473A"), (29, 24, "#44473A"), (35, 18, "#44473A"), (14, 24, "#44473A")]:
        hcn(a, x, y, x + 2, y + 2, m)
        ve(a, x, y, "#F66335" if m == "#E63A22" else "#69675D")
        ve(a, x + 1, y + 1, "#F9D78A")
    return [vien(a)]


def gon_nuoc(lech):
    ds = []
    dai = [5, 8, 8, 5]
    for i in range(4):
        j = (i + lech) % 4
        a = anh(12, 3)
        n = dai[j]
        x0 = 6 - n // 2
        if j in (1, 2):
            hcn(a, x0, 1, x0 + n - 1, 1, "#F6F2E8")
            ve(a, x0, 1, "#B2E7F7")
            ve(a, x0 + n - 1, 1, "#B2E7F7")
            if j == 2:
                hcn(a, x0 + 1, 2, x0 + n - 2, 2, "#B2E7F7")
        else:
            hcn(a, x0, 1, x0 + n - 1, 1, "#B2E7F7")
        ds.append(a)
    return ds


def co_phuon():
    ds = []
    song = [[0, 0, 0, 0, 0, 0], [0, 1, 1, 0, -1, -1], [0, -1, -1, 0, 1, 1]]
    for sg in song:
        a = anh(30, 60)
        hcn(a, 3, 3, 3, 59, "#C68236")
        hcn(a, 4, 3, 4, 59, "#E5A14D")
        ve(a, 3, 3, "#F9D78A")
        for c in range(6):
            dai = 21 - c * 3
            for x in range(5, 5 + dai):
                dy = sg[c] if x > 5 + dai // 2 else 0
                for yy in range(3):
                    ve(a, x, 4 + c * 3 + yy + dy, "#E63A22" if yy < 2 else "#AD2E21")
            ve(a, 5 + dai - 1, 4 + c * 3 + sg[c], "#F0C254")
        ds.append(vien(a))
    return ds


def chuon_chuon():
    ds = []
    for i in range(2):
        a = anh(13, 7)
        hcn(a, 1, 3, 11, 3, "#0770B1")
        ve(a, 1, 3, "#098CD1")
        ve(a, 2, 3, "#3299C7")
        if i == 0:
            hcn(a, 4, 0, 5, 2, "#B2E7F7")
            hcn(a, 7, 0, 8, 2, "#B2E7F7")
        else:
            hcn(a, 4, 4, 5, 6, "#B2E7F7")
            hcn(a, 7, 4, 8, 6, "#B2E7F7")
        ds.append(vien(a))
    return ds


def nuoc_phun():
    """4 khung tia nước phun trên đỉnh đài (vẽ trên lưới, đặt chồng lên thân đài cùng neo)."""
    ds = []
    for i in range(4):
        a = anh(40, 34)
        for k, (dx, cao) in enumerate([(-12, 10), (-6, 14), (0, 18), (6, 14), (12, 10)]):
            pha = (i + k) % 4
            for j in range(0, cao, 2):
                y = 30 - j - (pha % 2)
                x = 20 + int(dx * j / max(1, cao))
                ve(a, x, y, "#F6F2E8" if (j // 2 + pha) % 3 == 0 else "#B2E7F7")
            ve(a, 20 + dx, 31 - (pha % 2), "#5DC7FD")
        hcn(a, 19, 2 + (i % 2), 21, 4 + (i % 2), "#F6F2E8")
        ds.append(a)
    return ds


LAN_CAN_BUOC = 48  # ô: khoảng cách hai cột lan can; đặt các đoạn "lan-can" cách nhau đúng chừng này thì xích nối liền


def _cot_lan_can(a, x0):
    """Cột đá lan can rộng 6 ô, cao 22 ô (mũ tròn sáng, thân 3 tông sáng trái tối phải, chân sẫm) ở cột x0..x0+5."""
    hcn(a, x0 + 1, 0, x0 + 4, 0, "#EADBBD")
    hcn(a, x0, 1, x0 + 5, 2, "#EADBBD")
    ve(a, x0 + 1, 1, "#F6F2E8")
    ve(a, x0 + 5, 2, "#CBB799")
    hcn(a, x0, 3, x0 + 5, 3, "#A1A09B")
    for y in range(4, 22):
        for k in range(6):
            h = "#F6F2E8" if k == 0 else ("#A1A09B" if k >= 4 else "#D7D5D4")
            if y >= 19:
                h = "#878378" if k < 4 else "#69675D"
            ve(a, x0 + k, y, h)


def lan_can():
    """Một nhịp lan can bờ kè: cột đá bên trái và xích sắt xanh võng tới cột sau (cách LAN_CAN_BUOC ô)."""
    a = anh(LAN_CAN_BUOC + 1, 22)
    _cot_lan_can(a, 1)
    x0, x1 = 7, LAN_CAN_BUOC
    for x in range(x0, x1 + 1):
        t = (x - x0) / (x1 - x0)
        y = 6 + round(6 * 4 * t * (1 - t))
        ve(a, x, y, "#25986D" if x % 3 == 0 else "#17773E")
        ve(a, x, y + 1, "#0E5A2F")
    return [vien(a)]


def cot_lan_can():
    """Cột đá đứng riêng ở đầu một đoạn lan can (cuối đoạn, cạnh lối xuống bến, đầu cầu)."""
    a = anh(6, 22)
    _cot_lan_can(a, 0)
    return [vien(a)]


def tru_cau():
    """Trụ đá đầu cầu cao 40 ô: quả cầu đá trên mũ, thân khối đá có mạch, chân sẫm."""
    a = anh(14, 40)
    hcn(a, 4, 0, 9, 5, "#EADBBD")
    hcn(a, 5, 0, 8, 0, "#F6F2E8")
    ve(a, 4, 1, "#F6F2E8")
    hcn(a, 8, 3, 9, 5, "#CBB799")
    hcn(a, 0, 6, 13, 9, "#D7D5D4")
    hcn(a, 0, 6, 13, 6, "#F6F2E8")
    hcn(a, 0, 9, 13, 9, "#A1A09B")
    for y in range(10, 34):
        for x in range(2, 12):
            h = "#F6F2E8" if x == 2 else ("#A1A09B" if x >= 10 else "#D7D5D4")
            if (y - 10) % 8 == 7:
                h = "#A1A09B"
            ve(a, x, y, h)
    hcn(a, 0, 34, 13, 37, "#A1A09B")
    hcn(a, 0, 34, 13, 34, "#D7D5D4")
    hcn(a, 0, 38, 13, 39, "#878378")
    return [vien(a)]


# đồ phố riêng Xóm Câu (không giống Bến Dừa, tai-lieu/tham-khao/ben-dua/so-sanh-khac-biet.md): cột đèn gang sơn son một hoặc hai bóng
# cầu trắng sữa, vòng đồng; ghế gỗ nan sơn xanh ngọc khung gang
SON = ("#F66335", "#D94935", "#AD2E21")       # sơn son: sáng, giữa, tối
DONG = ("#F0C254", "#E7AC1F", "#C68236")      # đồng thau
CAU = ("#FFFFFF", "#F6F2E8", "#EADBBD", "#CBB799")  # bóng cầu trắng sữa: điểm sáng, mặt, bóng, mép tối
XANH_NGOC = ("#86E3D8", "#3FCDC4", "#22AEB0", "#138A93")
GANG = ("#69675D", "#44473A", "#362824")


def _cau(a, cx, cy, r, ton):
    """Hình cầu tâm (cx, cy) bán kính r: tông theo khoảng cách tới điểm sáng trên trái."""
    for y in range(math.floor(cy - r) - 1, math.ceil(cy + r) + 2):
        for x in range(math.floor(cx - r) - 1, math.ceil(cx + r) + 2):
            if (x - cx) ** 2 + (y - cy) ** 2 <= (r + 0.3) ** 2:
                d = math.hypot(x - cx + r * 0.35, y - cy + r * 0.35) / r
                ve(a, x, y, ton[0] if d < 0.4 else ton[1] if d < 1.0 else ton[2] if d < 1.3 else ton[3])


def _than_son(a, x0, x1, y0, y1):
    """Thân trụ sơn son: cột trái sáng, cột phải tối."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            ve(a, x, y, SON[0] if x == x0 else SON[2] if x == x1 else SON[1])


def _vong_dong(a, cx, y, nua):
    for x in range(cx - nua, cx + nua + 1):
        ve(a, x, y, DONG[0] if x < cx else DONG[1] if x == cx else DONG[2])
        ve(a, x, y + 1, DONG[2] if x > cx - nua else DONG[1])


def _chan_den(a, cx, y0):
    """Chân đèn loe 4 bậc có rãnh dọc sẫm."""
    y = y0
    for nua, cao in ((2, 3), (3, 5), (4, 5), (5, 3)):
        for yy in range(y, y + cao):
            for x in range(cx - nua, cx + nua + 1):
                h = SON[0] if x == cx - nua else SON[2] if x >= cx + nua - 1 else SON[1]
                if nua >= 3 and (x - cx) % 2 == 0 and cx - nua < x < cx + nua - 1 and yy < y + cao - 1:
                    h = SON[2]
                ve(a, x, yy, h)
        y += cao
    hcn(a, cx - 5, y - 1, cx + 5, y - 1, SON[2])


def den_pho():
    """Cột đèn công viên 15x72: một bóng cầu trắng sữa trên cổ đồng, thân gang sơn son 2 vòng đồng, chân loe."""
    a = anh(13, 70)
    cx = 6
    _cau(a, cx, 6, 6, CAU)
    hcn(a, cx - 2, 13, cx + 2, 13, DONG[0])
    hcn(a, cx - 3, 14, cx + 3, 15, DONG[1])
    hcn(a, cx + 2, 15, cx + 3, 15, DONG[2])
    _than_son(a, cx - 1, cx + 1, 16, 53)
    _vong_dong(a, cx, 22, 2)
    _vong_dong(a, cx, 44, 2)
    _chan_den(a, cx, 54)
    return [vien(a)]


def _tay_cong(a, x0, y0, x1, y1):
    """Tay đèn cong lên từ thân (x0, y0) tới cổ bóng (x1, y1), dày 2 ô."""
    n = abs(x1 - x0)
    for i in range(n + 1):
        t = i / n
        x = round(x0 + (x1 - x0) * t)
        y = round(y0 + (y1 - y0) * (1 - (1 - t) ** 2))
        ve(a, x, y, SON[1])
        ve(a, x, y + 1, SON[2])


def den_pho_doi():
    """Cột đèn phố 37x96: hai tay cong mỗi bên một bóng cầu trắng sữa, núm đồng trên đỉnh, thân sơn son 3 vòng đồng."""
    a = anh(35, 94)
    cx = 17
    _cau(a, cx, 2, 2, (DONG[0], DONG[0], DONG[1], DONG[2]))
    hcn(a, cx - 2, 5, cx + 2, 6, DONG[1])
    hcn(a, cx - 2, 5, cx - 2, 6, DONG[0])
    _than_son(a, cx - 1, cx + 1, 7, 75)
    for gx in (5, 29):
        _cau(a, gx, 7, 5, CAU)
        hcn(a, gx - 2, 13, gx + 2, 13, DONG[0])
        hcn(a, gx - 2, 14, gx + 2, 14, DONG[1])
        ve(a, gx + 2, 14, DONG[2])
    _tay_cong(a, cx - 2, 24, 7, 15)
    _tay_cong(a, cx + 2, 24, 27, 15)
    for y in (22, 34, 58):
        _vong_dong(a, cx, y, 2)
    _chan_den(a, cx, 76)
    return [vien(a)]


def ghe_nan(w):
    """Ghế gỗ nan nhìn thẳng (rộng w+2, cao 29): tựa 2 nan, mặt ngồi 2 nan sơn xanh ngọc, khung gang hai đầu có tay vịn cuộn."""
    a = anh(w, 27)
    xl, xr = 2, w - 3
    for y0 in (1, 8):
        hcn(a, xl + 2, y0, xr - 2, y0, XANH_NGOC[0])
        hcn(a, xl + 2, y0 + 1, xr - 2, y0 + 2, XANH_NGOC[1])
        hcn(a, xl + 2, y0 + 3, xr - 2, y0 + 3, XANH_NGOC[2])
    hcn(a, xl, 15, xr, 15, XANH_NGOC[0])
    hcn(a, xl, 16, xr, 17, XANH_NGOC[1])
    hcn(a, xl, 18, xr, 18, XANH_NGOC[3])
    hcn(a, xl, 19, xr, 19, XANH_NGOC[0])
    hcn(a, xl, 20, xr, 20, XANH_NGOC[1])
    hcn(a, xl, 21, xr, 21, XANH_NGOC[2])
    hcn(a, xl, 22, xr, 22, XANH_NGOC[3])
    for x0, ra in ((xl, -1), (xr - 1, 1)):
        trong, ngoai = (x0 + 1, x0) if ra < 0 else (x0, x0 + 1)
        for y in list(range(0, 15)) + list(range(23, 27)):
            ve(a, ngoai, y, GANG[0] if ra < 0 else GANG[2])
            ve(a, trong, y, GANG[1])
        ve(a, ngoai + ra, 0, GANG[1])
        for k in (1, 2):
            ve(a, ngoai + ra * k, 11, GANG[0])
        ve(a, ngoai + 2 * ra, 12, GANG[1])
        ve(a, ngoai + 2 * ra, 13, GANG[1])
        ve(a, ngoai + ra, 13, GANG[2])
        ve(a, ngoai + ra, 26, GANG[1])
    return [vien(a)]


# cao nguyên (Đồi Thông): cột rào gỗ chép theo cột của rao-go (ảnh AI) để rào dọc khớp rào ngang
BANG_COC = {"a": "#3F2E2B", "b": "#E5A14D", "c": "#C68236", "d": "#F9D78A", "e": "#F1B274", "f": "#A66E3C", "g": "#804F2B",
            "h": "#603820"}
COC_DAU = ["..aaaaa..", ".abcccba.", "adebbbbea"]
COC_THAN = ["acffdfgha", "acfcfffga", "acfcfcgga", "acccfcgga", "afcfggfga", "afbchfgga", "accffcgga", "acccccfga",
            "accffffga", "acccffhga", "acfffffga", "acffgfhga"]
COC_CHAN = [".affggga.", "..aaaaa.."]
RAO_DOC_CACH = 40  # ô: khoảng cách hai cột rào dọc theo y


def coc_rao():
    """Cột rào gỗ đứng riêng 9x30 (góc rào, đầu đoạn rào dọc)."""
    hang = COC_DAU + [COC_THAN[i % len(COC_THAN)] for i in range(25)] + COC_CHAN
    return tu_chu(hang, BANG_COC)


def rao_go_doc():
    """Một nhịp rào gỗ chạy dọc (bắc nam) nhìn chéo: cột ở chân, thanh rào đi lên tới chân cột phía bắc cách RAO_DOC_CACH ô
    (hai thanh ngang chồng thành một thanh dọc, mép trái sáng, mạch gỗ mỗi 6 ô); đặt nối nhau theo y, cột đầu bắc là coc-rao-go."""
    a = anh(9, RAO_DOC_CACH + 30)
    for y in range(28, RAO_DOC_CACH + 25):
        for x, h in zip(range(2, 7), ("#3F2E2B", "#F1B274", "#C68236", "#A66E3C", "#3F2E2B")):
            ve(a, x, y, "#804F2B" if (y % 6 == 0 and 2 < x < 6) else h)
    coc = coc_rao()
    m = coc[..., 3] > 0
    a[RAO_DOC_CACH:][m] = coc[m]
    return [a]


def lua_trai():
    """3 khung lửa trại 16x20 (lưỡi lửa vàng lõi, cam, đỏ viền đỏ sẫm) đặt trên đống củi của bep-lua-trai."""
    ds = []
    for i in range(3):
        a = anh(16, 20)
        for k, (cx, cao, rr) in enumerate(((8, 17, 5), (4 + i % 2, 11 + i, 3), (12 - i % 2, 12 + (2 - i), 3))):
            for y in range(20 - cao, 20):
                t = (y - (20 - cao)) / cao  # 0 ở ngọn, 1 ở chân
                w = max(0, round(rr * min(1.0, t * 1.6)))
                lech = round(math.sin((y + i * 3) * 0.9) * (1 - t) * 1.5)
                for x in range(cx - w + lech, cx + w + 1 + lech):
                    d = abs(x - cx - lech) / max(1, w)
                    h = "#F7E82A" if (d < 0.45 and t > 0.35) else ("#F0BE59" if d < 0.75 else "#F66335")
                    if k == 0 or a[y, x, 3] == 0:
                        ve(a, x, y, h)
        ds.append(vien(a, "#AD2E21"))
    return ds


def khoi_lua_trai():
    """4 khung khói lửa trại 26x60: 4 cụm khói xám trắng bay lên lượn, cụm trên to dần."""
    ds = []
    for i in range(4):
        a = anh(26, 60)
        for k in range(4):
            y = int(54 - (k + i / 4) * 13)
            x = int(12 + 4 * math.sin((k + i / 4) * 1.4))
            r = 2 + k
            for yy in range(-r, r + 1):
                for xx in range(-r, r + 1):
                    if xx * xx + yy * yy <= r * r + 1:
                        ve(a, x + xx, y + yy, "#A1A09B" if yy > r // 3 else ("#D7D5D4" if k < 2 else "#F6F2E8"))
        ds.append(vien(a, "#878378"))
    return ds


BUOM = [["W.....W", "WW...WW", "WWWbWWW", ".WWbWW.", ".W.b.W."],
        [".......", "..W.W..", ".WWbWW.", "..WbW..", "...b..."]]


def buom(canh, sam):
    """2 khung bướm 9x7: cánh mở, cánh khép (vỗ cánh khi bay)."""
    return [vien(tu_chu(k, {"W": canh, "b": "#3F2E2B"}), sam) for k in BUOM]


# ---------------------------------------------------------------- bảng vật
# (id, ảnh nguồn trong nguon/, chỉ số vật trong ảnh, k, fps, neo, chan, mo, canh)
# neo: "day" là giữa đáy; số nguyên là giữa, cách đỉnh khung chừng ấy ô; chan: hộp chặn tính từ neo; mo: mờ khi người đi sau
# canh: căn các khung hoạt ảnh theo đáy giữa ("giua") hoặc đáy phải ("phai": con vật quay trái giữ đuôi đứng yên)
VAT_AI = [
    # cây phố (cay-pho-2.webp: dáng riêng Xóm Câu, không liễu rủ, không cây tán tròn như Bến Dừa): bằng lăng tím 2 cỡ,
    # sấu Hà Nội tán 3 tầng 2 cỡ, bàng tán tầng nhỏ
    ("bang-lang", "cay-pho-2", [0], 1, 0, "day", [-12, -8, 12, 0], True, "giua"),
    ("bang-lang-2", "cay-pho-2", [2], 1, 0, "day", [-10, -7, 10, 0], True, "giua"),
    ("cay-sau", "cay-pho-2", [1], 1, 0, "day", [-10, -7, 10, 0], True, "giua"),
    ("cay-sau-2", "cay-pho-2", [5], 1, 0, "day", [-9, -6, 9, 0], True, "giua"),
    ("cay-bang", "cay-pho-2", [3], 1, 0, "day", [-12, -8, 12, 0], True, "giua"),
    # nhà phố: nhà ống mặt tiền sát vách (biển trống, chữ do GUI), chung cư cũ 4 tầng
    ("nha-ong-thoi-trang", "nha-thoi-trang", [0], 1, 0, "day", [-99, -14, 99, 0], True, "giua"),
    ("nha-ong-thu-cung", "nha-thu-cung", [0], 1, 0, "day", [-94, -14, 94, 0], True, "giua"),
    ("nha-ong-cua-cuon", "nha-cua-cuon", [0], 1, 0, "day", [-79, -14, 79, 0], True, "giua"),
    ("nha-ong-ca-phe", "nha-ca-phe", [0], 1, 0, "day", [-98, -14, 98, 0], True, "giua"),
    ("nha-ong-do-cau", "nha-do-cau", [0], 1, 0, "day", [-89, -14, 89, 0], True, "giua"),
    ("chung-cu", "chung-cu", [0], 4.4, 0, "day", [-100, -14, 100, 0], True, "giua"),
    # đài phun nước (thân giữa, bồn nước vẽ trên nền bằng code)
    ("dai-phun", "cay-pho", [3], 1, 0, "day", [-16, -8, 16, 0], False, "giua"),
    # đồ phố
    ("bon-hoa-vuong", "do-pho", [3], 2, 0, "day", [-19, -12, 19, 0], False, "giua"),
    ("bon-hoa-tron", "do-pho", [4], 2, 0, "day", [-19, -10, 19, 0], False, "giua"),
    ("thung-rac", "do-pho", [5], 2, 0, "day", [-7, -5, 7, 0], False, "giua"),
    ("ban-ghe-nhua", "do-pho", [6], 2, 0, "day", [-21, -6, 21, 0], False, "giua"),
    ("coc-da", "do-pho", [7], 2, 0, "day", [-4, -3, 4, 0], False, "giua"),
    ("bang-thi-cau", "quay-pho", [2], 6.2, 0, "day", [-38, -8, 38, 0], True, "giua"),
    ("rao-dang-sua", "quay-pho", [3], 5.1, 0, "day", [-60, -10, 60, 0], False, "giua"),
    # xe đậu (cảnh pixel, quay trái; không phải xe mềm của game)
    ("xe-may-vang", "xe-pho", [0], 8.8, 0, "day", [-24, -8, 24, 0], False, "giua"),
    ("xe-may-xanh", "xe-pho", [1], 8.8, 0, "day", [-24, -8, 24, 0], False, "giua"),
    ("xe-dap", "xe-pho", [2], 8.9, 0, "day", [-24, -6, 24, 0], False, "giua"),
    ("xich-lo", "xe-pho", [3], 8.0, 0, "day", [-30, -10, 30, 0], False, "giua"),
    ("xe-banh-mi", "xe-pho", [4], 7.0, 0, "day", [-26, -10, 26, 0], True, "giua"),
    ("xe-dien-mini", "xe-pho", [5], 5.3, 0, "day", [-42, -14, 42, 0], False, "giua"),
    ("xe-khach", "ben-xe", [0], 5.8, 0, "day", [-128, -26, 128, 0], True, "giua"),
    # trạm xe buýt, bến xe khách, bến tàu buýt sông
    ("tram-xe-buyt", "ben-xe", [1], 4.9, 0, "day", [-54, -10, 54, 0], True, "giua"),
    ("bien-xe-buyt", "ben-xe", [2], 4.9, 0, "day", [-3, -3, 3, 0], True, "giua"),
    ("mai-cho", "ben-xe", [3], 5.3, 0, "day", [-74, -10, 74, 0], True, "giua"),
    ("mai-ben-tau", "tau-song", [1], 5.9, 0, "day", [-50, -12, 50, 0], True, "giua"),
    ("tau-buyt-song", "tau-song", [0], 5.8, 0, "day", None, False, "giua"),
    # con vật, thuyền phố
    ("thuyen-vit", "con-pho", [0, 1], 1, 1, "day", None, False, "phai"),
    ("bo-cau", "con-pho", [2, 3], 3, 2, "day", None, False, "phai"),
    ("meo-ngu", "con-pho", [4, 5], 2, 1, "day", None, False, "phai"),
    # làng (vẽ cho Bến Cây Gạo, chuyển vào thư viện giữ nguyên pixel; cây mít vẽ lại quả trên thân, cay-pho-2.webp)
    ("cay-mit", "cay-pho-2", [4], 1, 0, "day", [-12, -9, 12, 0], True, "giua"),
    ("chuoi", "vuon", [1], 1, 0, "day", [-12, -8, 12, 0], True, "giua"),
    ("dong-rom", "vuon", [2], 1, 0, "day", [-27, -15, 27, 0], True, "giua"),
    ("chuong-ga", "vuon", [3], 1, 0, "day", [-40, -20, 40, 0], True, "giua"),
    ("bui-tre-1", "tre", [0], 1, 0, "day", [-40, -14, 40, 0], True, "giua"),
    ("bui-tre-2", "tre", [1], 1, 0, "day", [-42, -14, 42, 0], True, "giua"),
    ("bui-tre-3", "tre", [2], 1, 0, "day", [-34, -12, 34, 0], True, "giua"),
    ("bui-tre-4", "tre", [3], 1, 0, "day", [-70, -14, 70, 0], True, "giua"),
    ("bui-tre-5", "tre", [4], 1, 0, "day", [-30, -12, 30, 0], True, "giua"),
    ("cay-dua", "choi-dua", [0], 1, 0, "day", [-9, -7, 9, 0], True, "giua"),
    ("gian-luoi", "choi-dua", [2], 1, 0, "day", [-30, -7, 30, 0], False, "giua"),
    ("tru-cong-tre", "choi-dua", [3], 1, 0, "day", [-8, -6, 8, 0], True, "giua"),
    ("tru-cong-tre-2", "choi-dua", [4], 1, 0, "day", [-8, -6, 8, 0], True, "giua"),
    ("gieng", "choi-dua", [5], 1, 0, "day", [-24, -16, 24, 0], True, "giua"),
    ("rao-tre", "rao-sen", [0], 1, 0, "day", [-98, -6, 98, 0], False, "giua"),
    ("sen", "rao-sen", [3], 1, 0, "day", None, False, "giua"),
    ("luc-binh", "rao-sen", [4], 1, 0, "day", None, False, "giua"),
    ("beo", "rao-sen", [5], 1, 0, "day", None, False, "giua"),
    ("bui-dam-but", "trang-tri-2", [0], 1, 0, "day", [-40, -9, 40, 0], False, "giua"),
    ("bui-hoa-giay", "trang-tri-2", [1], 1, 0, "day", [-32, -8, 32, 0], False, "giua"),
    ("bui-xanh", "trang-tri-2", [2], 1, 0, "day", [-36, -8, 36, 0], False, "giua"),
    ("bui-hoa-trang", "trang-tri-2", [3], 1, 0, "day", [-26, -7, 26, 0], False, "giua"),
    ("co-lau", "trang-tri-2", [4], 1, 0, "day", None, False, "giua"),
    ("da-tang", "trang-tri-2", [5], 1, 0, "day", [-36, -9, 36, 0], False, "giua"),
    ("gio-lo", "trang-tri-2", [6], 1, 0, "day", [-32, -7, 32, 0], False, "giua"),
    ("sen-nho", "trang-tri-2", [7], 1, 0, "day", None, False, "giua"),
    ("da-cum", "trang-tri-2", [8], 1, 0, "day", None, False, "giua"),
    ("xuong", "thuyen-3", [1], 1, 0, 14, None, False, "giua"),
    ("do-ngang", "do-trong", [0], 1, 0, "day", None, False, "giua"),  # đò trống, không người (map không vẽ người)
    ("trau", "trau", [0, 1], 1, 1, "day", None, False, "phai"),
    ("ghe-dau", "do-vat-2", [2], 1, 0, "day", [-12, -6, 12, 0], False, "giua"),
    ("ghe-dau-2", "do-vat-2", [3], 1, 0, "day", [-12, -6, 12, 0], False, "giua"),
    ("chong-tre", "do-vat-2", [4], 1, 0, "day", [-60, -12, 60, 0], False, "giua"),
    ("bang-go", "do-vat-2", [6], 1, 0, "day", [-6, -4, 6, 0], False, "giua"),
    ("bang-go-doi", "do-vat-2", [7], 1, 0, "day", [-16, -4, 16, 0], False, "giua"),
    ("keng", "do-vat-2", [10], 1, 0, "day", [-18, -4, 18, 0], False, "giua"),
    ("coc-go", "do-vat-2", [11], 1, 0, "day", [-5, -3, 5, 0], False, "giua"),
    # cao nguyên (vẽ cho Đồi Thông Thác Bạc): thông ba lá lớn, nhỏ; cây bụi, hoa; đá suối, đá kê; rào gỗ
    ("thong-lon", "thong", [0], 1, 0, "day", [-12, -8, 12, 0], True, "giua"),
    ("thong-lon-2", "thong", [1], 1, 0, "day", [-12, -8, 12, 0], True, "giua"),
    ("thong-nho", "thong", [2], 1, 0, "day", [-9, -6, 9, 0], True, "giua"),
    ("thong-nho-2", "thong", [3], 1, 0, "day", [-9, -6, 9, 0], True, "giua"),
    ("duong-xi", "cay-cao-nguyen", [0], 2, 0, "day", [-14, -6, 14, 0], False, "giua"),
    ("da-quy", "cay-cao-nguyen", [1], 2, 0, "day", [-12, -6, 12, 0], False, "giua"),
    ("co-hoa-dai", "cay-cao-nguyen", [2], 2, 0, "day", None, False, "giua"),
    ("cam-tu-cau", "cay-cao-nguyen", [3], 2, 0, "day", [-14, -6, 14, 0], False, "giua"),
    ("bui-tron-trang", "cay-cao-nguyen", [4], 2, 0, "day", [-12, -5, 12, 0], False, "giua"),
    ("da-reu-lon", "da-suoi", [0], 1, 0, "day", [-26, -12, 26, 0], False, "giua"),
    ("da-reu", "da-suoi", [1], 1, 0, "day", [-20, -10, 20, 0], False, "giua"),
    ("da-chong", "da-suoi", [2], 1, 0, "day", [-21, -10, 21, 0], False, "giua"),
    ("da-cuoi", "da-suoi", [3], 1, 0, "day", [-26, -9, 26, 0], False, "giua"),
    ("da-cuoi-nho", "da-suoi", [3], 2, 0, "day", None, False, "giua"),
    ("da-ke", "da-suoi", [4], 2, 0, "day", None, False, "giua"),      # đá kê phẳng: dán vào nền, mặt đá đi được
    ("da-ke-2", "da-suoi", [5], 2, 0, "day", None, False, "giua"),
    ("rao-go", "nha-doi-thong", [3], 5.5, 0, "day", [-55, -5, 55, 0], False, "giua"),
    ("leu-cam", "cam-trai", [0], 6.0, 0, "day", [-26, -10, 26, 0], True, "giua"),
    ("leu-be", "cam-trai", [1], 6.0, 0, "day", [-26, -10, 26, 0], True, "giua"),
    ("leu-tron", "cam-trai", [2], 6.0, 0, "day", [-28, -10, 28, 0], True, "giua"),
    ("bep-lua-trai", "cam-trai", [3], 6.3, 0, "day", [-20, -12, 20, 0], False, "giua"),
    ("ghe-goc-cay", "cam-trai", [4], 11.5, 0, "day", [-8, -5, 8, 0], False, "giua"),
    ("ghe-khuc-go", "cam-trai", [5], 10.3, 0, "day", [-20, -5, 20, 0], False, "giua"),
    ("ghe-xep", "cam-trai", [6], 12.0, 0, "day", [-10, -5, 10, 0], False, "giua"),
    ("cot-den-long", "cam-trai", [7], 6.5, 0, "day", [-3, -3, 3, 0], True, "giua"),
    ("ngua", "ngua-soc", [0, 1], 4.7, 1, "day", None, False, "phai"),  # đứng, cúi gặm cỏ
    ("mang-nuoc", "ngua-soc", [2], 6.5, 0, "day", [-21, -8, 21, 0], False, "giua"),
    ("cuon-rom", "ngua-soc", [3], 6.5, 0, "day", [-17, -8, 17, 0], False, "giua"),
    ("soc", "ngua-soc", [4, 5], 10.0, 2, "day", None, False, "giua"),   # ngồi, chạy
    ("thuyen-go", "ngua-soc", [6], 5.7, 0, "day", None, False, "giua"),
    # đồ sân làng, ruộng (vẽ cho Bến Cây Gạo lượt làm đẹp; nong ớt, cuộn dây phao dán phẳng vào nền)
    ("thung-chai", "san-lang", [0], 8.0, 0, "day", [-22, -9, 22, 0], False, "giua"),
    ("nong-ot", "san-lang", [1], 8.0, 0, "day", None, False, "giua"),
    ("bo-cui", "san-lang", [3], 8.0, 0, "day", [-14, -6, 14, 0], False, "giua"),
    ("phao-luoi", "san-lang", [4], 10.0, 0, "day", None, False, "giua"),
    ("gau-song", "san-lang", [5], 10.0, 0, "day", [-17, -4, 17, 0], True, "giua"),
    ("cong-nho", "san-lang", [6], 12.0, 0, "day", None, False, "giua"),
    # Phố Cầu Son lượt làm đẹp: chung cư dọn tường (don_tuong.py, ô 1,0 px giữ nguyên pixel), bàng tán tầng 2 kiểu, xe khách và
    # tàu buýt sông vẽ chéo 3/4 như nhà (xe-khach, tau-buyt-song, cay-bang cũ giữ cho Đồi Thông)
    ("chung-cu-2", "chung-cu-sach", [0], 1.0, 0, "day", [-100, -14, 100, 0], True, "giua"),
    ("cay-bang-2", "cay-bang-2", [0], 6.6, 0, "day", [-14, -9, 14, 0], True, "giua"),
    ("cay-bang-3", "cay-bang-2", [1], 5.2, 0, "day", [-14, -9, 14, 0], True, "giua"),
    ("xe-khach-2", "xe-khach-sach", [0], 1.0, 0, "day", [-128, -30, 128, 0], True, "giua"),
    ("tau-buyt-song-2", "tau-buyt-song-sach", [0], 1.0, 0, "day", None, False, "giua"),
    # trang trí lễ (choi-chung/du-lieu.json `leHoi.ds[].vat`): game đặt theo map khi tới dịp, bắt ở đúng ô AI vẽ (~5 px)
    ("mai-tet", "le-hoi", [0], 1, 0, "day", [-16, -8, 16, 0], True, "giua"),
    ("quat-tet", "le-hoi", [1], 1, 0, "day", [-14, -8, 14, 0], True, "giua"),
    ("cau-do-tet", "le-hoi", [2], 1, 0, "day", [-31, -4, 31, 0], False, "giua"),
    ("long-den-ong-sao", "le-hoi", [3], 1, 0, "day", [-10, -5, 10, 0], True, "giua"),
    ("den-keo-quan", "le-hoi", [4], 1, 0, "day", [-10, -5, 10, 0], True, "giua"),
    # cổng gỗ Xóm Nhà (Bến Cây Gạo, lối vào nhà riêng): bảng treo trống, chữ "Xóm Nhà" do game vẽ theo `bang` của cổng xom-nha;
    # không hộp chặn: chân cột nằm ở mép trên vùng đi được, lối giữa hai cột đi được tới vùng chạm cổng
    ("cong-xom-nha", "cong-xom-nha", [0], 9.78, 0, "day", None, True, "giua"),
]
# vật AI một khung, thêm khung "thở" bằng code (nâng nửa trên 1 ô): (id, ảnh nguồn, chỉ số, fps, chan)
VAT_THO = [
    ("cho-vang", "trang-tri-2", 9, 1, [-26, -7, 26, 0]),
    ("co", "trang-tri-2", 10, 1, None),
]
# màu bảng không dùng cho vật (ánh xạ Lab kéo xanh dương đậm của mái hiên về tím)
CAM_MAU = {"nha-ong-ca-phe": ["#B253D6", "#AB3C82"],
           # tím lạc vào tán lá, thân cây khi ánh xạ Lab
           **{id_: ["#B253D6", "#AB3C82"] for id_ in ("thong-lon", "thong-lon-2", "thong-nho", "thong-nho-2", "duong-xi",
                                                       "da-quy", "co-hoa-dai", "bui-tron-trang", "cay-bang-2", "cay-bang-3",
                                                       "cay-sau", "cay-sau-2", "cay-bang", "cay-mit")}}
# Bỏ nét Bến Dừa ở vật thư viện (nhà vàng mái ngói đỏ, Cub đỏ, xe đạp xanh): id: (bảng đổi màu, ngói âm dương | None, lỗ nền).
# Ngói: ô màu NGOI_DO ở 40% trên của hình, rãnh dọc 4 ô. Lỗ nền: nền trắng AI kẹt trong tán (bắt lưới ra #F6F2E8) thành trong
# suốt, viền 1 ô. Pixel gốc giữ trong atlas với nguồn chưa có DOI_GHI.
DOI_GHI = ", đổi màu Xóm Câu"
NGOI_DO = {"#F66335": 0, "#E63A22": 1, "#D94935": 1, "#C4623D": 1, "#AD2E21": 2, "#A84F33": 2}
MAU_NGOI = {"nau": ("#A84F33", "#804F2B", "#603820", "#382517"), "xam": ("#A1A09B", "#878378", "#69675D", "#44473A")}
_VANG_NGOC = {"#F9D78A": "#86E3D8", "#F0C254": "#3FCDC4", "#F0BE59": "#3FCDC4", "#E7AC1F": "#22AEB0", "#E5A14D": "#22AEB0"}
_VANG_HONG = {"#F9D78A": "#F1B274", "#F0C254": "#EE9A6A", "#F0BE59": "#EE9A6A", "#E7AC1F": "#D9774E", "#E5A14D": "#D9774E"}
DOI_MAU_VAT = {
    "nha-ong-ca-phe": (_VANG_NGOC, "nau", False),
    "nha-ong-thoi-trang": ({}, "xam", False),
    "nha-ong-thu-cung": (_VANG_HONG, "nau", False),
    "nha-ong-cua-cuon": (_VANG_NGOC, "nau", False),
    "nha-ong-do-cau": ({}, "xam", False),
    "chung-cu": (_VANG_HONG, None, False),
    "chung-cu-2": (_VANG_HONG, None, False),
    "xe-may-vang": ({"#F66335": "#F9D78A", "#E63A22": "#F0BE59", "#D94935": "#F0BE59", "#AD2E21": "#E7AC1F"}, None, False),
    "xe-dap": ({"#49A836": "#D94935", "#309533": "#AD2E21", "#247920": "#AD2E21", "#17773E": "#A84F33", "#5E8727": "#A84F33",
                "#0E5A2F": "#603820", "#0D3920": "#382517"}, None, False),
    **{id_: ({}, None, True) for id_ in ("bang-lang", "bang-lang-2", "cay-sau", "cay-sau-2", "cay-bang", "cay-mit")},
}


def doi_mau_vat(a, bang, ngoi, lo_nen):
    a = a.copy()
    rgb = a[..., :3]
    if lo_nen:
        nen = (rgb == M("#F6F2E8")).all(-1) & (a[..., 3] > 0)
        n, cc, tk, _ = cv2.connectedComponentsWithStats(nen.astype(np.uint8), connectivity=4)
        for i in range(1, n):
            o = cc == i
            if tk[i, cv2.CC_STAT_AREA] >= 3:
                a[o] = 0
                continue
            ke = cv2.dilate(o.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~nen & (a[..., 3] > 0)
            mau, dem = np.unique(rgb[ke].reshape(-1, 3), axis=0, return_counts=True)
            if len(mau):
                rgb[o] = mau[dem.argmax()]
        lo = a[..., 3] == 0
        canh = cv2.dilate(lo.astype(np.uint8), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)).astype(bool)
        rgb[canh & ~lo] = M("#3F2E2B")
    if ngoi:
        bac = np.full(a.shape[:2], -1)
        for h, k in NGOI_DO.items():
            bac[(rgb == M(h)).all(-1)] = k
        bac[int(a.shape[0] * 0.4):] = -1
        x = np.arange(a.shape[1])[None, :]
        la = bac >= 0
        bac = np.where(la & (x % 4 == 3), np.minimum(bac + 1, 3), bac)
        bac = np.where(la & (x % 4 == 1) & (bac > 0), bac - 1, bac)
        for k, h in enumerate(MAU_NGOI[ngoi]):
            rgb[la & (bac == k)] = M(h)
    else:
        la = np.zeros(a.shape[:2], bool)
    goc = rgb.copy()
    for cu, moi in bang.items():
        rgb[(goc == M(cu)).all(-1) & ~la & (a[..., 3] > 0)] = M(moi)
    return a


# id: (các khung, fps, neo, chan, mo)
VAT_CODE = {
    "gon-nuoc-a": (gon_nuoc(0), 3, "day", None, False),
    "gon-nuoc-b": (gon_nuoc(1), 3, "day", None, False),
    "gon-nuoc-c": (gon_nuoc(2), 2, "day", None, False),
    "chuon-chuon": (chuon_chuon(), 8, "day", None, False),
    # neo dưới hình 67 ô: đặt cùng chân với thân đài (dai-phun, cao 79) thì tia nước nằm trên bát đài, vẽ sau thân đài
    "nuoc-phun": (nuoc_phun(), 6, 33 + 67, None, False),
    "lan-can": (lan_can(), 0, "day", [-LAN_CAN_BUOC // 2, -5, LAN_CAN_BUOC // 2, 0], False),
    "cot-lan-can": (cot_lan_can(), 0, "day", [-4, -5, 4, 0], False),
    "tru-cau": (tru_cau(), 0, "day", [-7, -5, 7, 0], False),
    "den-pho": (den_pho(), 0, "day", [-3, -3, 3, 0], True),
    "den-pho-doi": (den_pho_doi(), 0, "day", [-4, -3, 4, 0], True),
    "ghe-nan": (ghe_nan(50), 0, "day", [-25, -8, 25, 0], False),
    "ghe-nan-2": (ghe_nan(38), 0, "day", [-19, -8, 19, 0], False),
    "chieu-co": (chieu_co(), 0, "day", None, False),
    "co-phuon": (co_phuon(), 3, "day", [-3, -3, 4, 0], False),
    "ga": ([vien(tu_chu(k, BANG_GA)) for k in GA], 2, "day", None, False),
    "ga-con": ([vien(tu_chu(k, BANG_GA_CON)) for k in GA_CON], 4, "day", None, False),
    "vit": (vit(), 2, "day", None, False),
    "coc-rao-go": ([coc_rao()], 0, "day", [-4, -4, 4, 0], False),
    "rao-go-doc": (rao_go_doc(), 0, "day", [-4, -RAO_DOC_CACH, 4, 0], False),
    # neo dưới hình 13 ô: đặt cùng chân với bep-lua-trai thì lửa nằm trên đống củi, vẽ sau bếp
    "lua-trai": (lua_trai(), 6, 21 + 13, None, False),
    "khoi-lua-trai": (khoi_lua_trai(), 3, "day", None, False),
    "buom-vang": (buom("#F7E82A", "#E7AC1F"), 6, "day", None, False),
    "buom-xanh": (buom("#5DC7FD", "#0EA7EA"), 6, "day", None, False),
}


# ---------------------------------------------------------------- dựng atlas
def dung_atlas(vat_ai, vat_code, vat_tho=(), giu=None, cam_mau=None):
    """Bắt lưới vật AI, thêm vật vẽ code; trả (atlas RGBA, bảng kê theo định dạng vat.json, danh sách (id, khung)).

    Bắt lưới dùng k-means có ngẫu nhiên của OpenCV: đặt hạt cố định trước mỗi vật để kết quả không phụ thuộc thứ tự dựng.
    `giu`: thư mục atlas đã dựng; vật AI (kể cả vật có khung thở) đã có ở đó với cùng nguồn thì giữ nguyên pixel cũ.
    `cam_mau`: {id: [mã hex]} màu bảng không dùng cho vật đó.
    """
    cache = {}
    muc, meta = [], {}
    cu_bang, cu_at = {}, None
    if giu and (giu / "vat.json").exists():
        cu_bang = json.loads((giu / "vat.json").read_text(encoding="utf-8"))
        cu_at = np.array(Image.open(giu / "vat.png").convert("RGBA"))

    def nguon(ten):
        if ten not in cache:
            im = tai(ten)
            cache[ten] = (im,) + cac_vat(im, nen_trang=co_nen_trang(im))
        return cache[ten]

    def cu(id_, ghi):
        v = cu_bang.get(id_)
        if v is None or v.get("nguon") != ghi:
            return None
        return [cu_at[y:y + h, x:x + w].copy() for x, y, w, h in v["khung"]]

    for id_, ten, chi_so, k, fps, neo, chan, mo, canh in vat_ai:
        cam = (cam_mau or {}).get(id_)
        ghi = f"nguon/{ten}.webp vật {chi_so}"
        if isinstance(k, float):
            ghi += f", ô {k} px"
        elif k > 1:
            ghi += f", ô x{k}"
        if cam:
            ghi += ", bỏ màu " + " ".join(cam)
        doi = DOI_MAU_VAT.get(id_)
        ds = cu(id_, ghi + DOI_GHI) if doi else cu(id_, ghi)
        if ds is None:
            ds = cu(id_, ghi)
            if ds is None:
                ds = []
                for i in chi_so:
                    im, hop, dac = nguon(ten)
                    cv2.setRNGSeed(HAT_LUOI)
                    ds.append(mot_vat(im, dac, hop[i], k, cam=cam))
                ds = dong_khung(ds, canh)
            if doi:
                ds = [doi_mau_vat(a, *doi) for a in ds]
        if doi:
            ghi += DOI_GHI
        muc.append((id_, ds))
        meta[id_] = (fps, neo, chan, mo, ghi)
    for id_, ten, i, fps, chan in vat_tho:
        ghi = f"nguon/{ten}.webp vật [{i}], khung thở vẽ code"
        ds = cu(id_, ghi)
        if ds is None:
            im, hop, dac = nguon(ten)
            cv2.setRNGSeed(HAT_LUOI)
            ds = dong_khung(tho(mot_vat(im, dac, hop[i])), "giua")
        muc.append((id_, ds))
        meta[id_] = (fps, "day", chan, False, ghi)
    for id_, (ds, fps, neo, chan, mo) in vat_code.items():
        muc.append((id_, dong_khung(ds, "giua")))
        meta[id_] = (fps, neo, chan, mo, "code")
    at, vi_tri = xep_atlas(muc)
    bang = {}
    for id_, ds in muc:
        fps, neo, chan, mo, nguon_ = meta[id_]
        h, w = ds[0].shape[:2]
        n = [w // 2, h - 1] if neo == "day" else [w // 2, neo]
        bang[id_] = {"file": "vat.png", "khung": vi_tri[id_], "fps": fps, "neo": n, "chan": chan, "mo": mo, "nguon": nguon_}
    return at, bang, muc


def ghi_atlas(thu_muc, at, bang):
    thu_muc.mkdir(parents=True, exist_ok=True)
    Image.fromarray(at).save(thu_muc / "vat.png", optimize=True)
    (thu_muc / "vat.json").write_text(json.dumps(bang, ensure_ascii=False, indent=1), encoding="utf-8")


def lay_thu_vien(ids):
    """Lấy vật thư viện theo id: [(id, các khung RGBA, mục vat.json không có khung)], cắt từ map/thu-vien/vat.png."""
    bang = json.loads((THU_VIEN / "vat.json").read_text(encoding="utf-8"))
    at = np.array(Image.open(THU_VIEN / "vat.png").convert("RGBA"))
    ra = []
    for id_ in ids:
        v = bang[id_]
        ds = [at[y:y + h, x:x + w].copy() for x, y, w, h in v["khung"]]
        ra.append((id_, ds, {k: val for k, val in v.items() if k not in ("khung", "file")}))
    return ra


def gop_atlas(vat_rieng_muc, vat_rieng_bang, ids_thu_vien):
    """Atlas của một map: vật riêng (đã bắt lưới) cộng vật thư viện theo id, xếp lại một trang."""
    muc = list(vat_rieng_muc)
    meta = {k: {kk: vv for kk, vv in v.items() if kk not in ("khung", "file")} for k, v in vat_rieng_bang.items()}
    for id_, ds, m in lay_thu_vien(ids_thu_vien):
        muc.append((id_, ds))
        meta[id_] = dict(m, nguon=f"thư viện: {m['nguon']}")
    at, vi_tri = xep_atlas(muc)
    bang = {id_: dict({"file": "vat.png", "khung": vi_tri[id_]}, **meta[id_]) for id_, _ in muc}
    return at, bang


def main():
    at, bang, _ = dung_atlas(VAT_AI, VAT_CODE, VAT_THO, giu=THU_VIEN, cam_mau=CAM_MAU)
    ghi_atlas(THU_VIEN, at, bang)
    print("thu-vien/vat.png", at.shape[1], "x", at.shape[0], "vật", len(bang))
    for id_, v in bang.items():
        print(f"  {id_}: {v['khung'][0][2]}x{v['khung'][0][3]} x{len(v['khung'])}")


if __name__ == "__main__":
    main()
