"""Phương tiện (diễn viên mềm, AGENTS.md mục 3, 6) và màn chuyển map.

Chạy: python vat-pham/cong-cu/dung_xe.py

Vào (GPT Image 2, nền trong suốt; tham chiếu nhan-vat/nguon/goc/nam-xuong.png, nam-trai.png cho nét, viền, màu và
ảnh xe đã duyệt ở bước trước cho dáng xe):
- vat-pham/nguon/xe-may-mem.webp, xe-dap-mem.webp, vf3-mem.webp: mỗi xe 5 hướng trên một hàng, cùng một camera hơi
  từ trên xuống: xuống, xuống trái, trái, lên trái, lên.
- vat-pham/nguon/xe-may-xuong-mem.webp: hướng xuống của xe máy vẽ lại riêng (bản trên sheet cho thấy yên cao hơn
  tay lái, lệch góc nhìn so với các hướng khác).
- vat-pham/nguon/xe-cub-mem.webp, xe-dream-mem.webp, xe-air-blade-mem.webp, xe-sh-mem.webp: 5 hướng một hàng nhưng
  gương, bánh lấn cột của nhau nên tách theo vùng liền (TACH_VAT); sieu-xe-mem.webp: 5 hướng xếp 5 hàng dọc.
  Hướng lên trái của xe cub, xe dream AI vẽ quay sang phải nên lật lại khi đọc (latNguon).
- vat-pham/nguon/xe-buyt-mem.webp, nen-duong.webp: xe buýt và cảnh xa của màn chuyển map.

Xe mềm và khớp nối (jointed rig):
- Giữ độ phân giải ảnh AI (khoảng 6-12 px ảnh mỗi ô map), không thu về lưới, không ép bảng màu.
- Tách khớp: thân xe rỗng bánh (<h>-than.png), đĩa bánh quay 129x129 px (<h>-banh<n>.png) lăn theo elip lốp
  thông qua co giãn phi đồng nhất, lớp thân phía trước che người lái (<h>-truoc.png; xe điện mini không có).
- Kích thước duyệt trong game (SCALE ô map mỗi px ảnh): xe-dap 0.085, xe-may 0.105, vf3 0.36692 / (1672/960),
  xe-cub 0.088, xe-dream 0.09, xe-air-blade 0.092, xe-sh 0.093, sieu-xe 0.15. tiLeAnh = SCALE * (1672/960).
- Ảnh thẻ GUI: vat-pham/anh/the/<id>.webp (cạnh dài tối đa 384 px) từ hướng xuống trái.

Ra:
- vat-pham/anh/xe/<id>/<h>.png (ảnh tĩnh), <h>-than.png, <h>-truoc.png, <h>-banh<n>.png;
  khoá "xe" ở cuối vat-pham/du-lieu.json (giữ nguyên các trường hand-owned id, ten, gia, tocDo, moTa, hop).
- vat-pham/anh/the/<id>.webp và the-bong/<id>.webp.
- gui/anh/chuyen-map/: xe-buyt.png, xe-buyt-banh.png, xe-buyt-khung.png, nen-xa.png, nen-gan.png, chuyen-map.json.
- Ảnh duyệt: vat-pham/xem/xe-8-huong.png (trên: 8 xe x 8 hướng ghép đủ lớp cạnh người mềm ở s = 2;
  dưới: bảng phóng s = 4 có dấu neo, ngoi, tay và elip bánh xe).
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont
from scipy import ndimage
from scipy.ndimage import map_coordinates
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import GOC, GUI, MAP, NHAN_VAT, VAT_PHAM  # noqa: E402

sys.path.insert(0, str(MAP / "cong-cu"))
from chung import M, ve_bang  # noqa: E402

NGUON = VAT_PHAM / "nguon"
ANH_XE = VAT_PHAM / "anh" / "xe"
XEM = VAT_PHAM / "xem"
CHUYEN = GUI / "anh" / "chuyen-map"
VIEN = np.array([0x3F, 0x2E, 0x2B], float)
O_THE = 1672 / 960  # px thế giới mỗi ô map

HUONG_AI = ["xuong", "xuong-trai", "trai", "len-trai", "len"]
LAT = {"xuong-phai": "xuong-trai", "phai": "trai", "len-phai": "len-trai"}
HUONG_8 = ["xuong", "xuong-trai", "trai", "len-trai", "len", "len-phai", "phai", "xuong-phai"]
SO_VAT = {"xe-may-mem.webp": 5, "xe-may-xuong-mem.webp": 1, "xe-dap-mem.webp": 5, "vf3-mem.webp": 5,
          "xe-cub-mem.webp": 5, "xe-dream-mem.webp": 5, "xe-air-blade-mem.webp": 5, "xe-sh-mem.webp": 5,
          "sieu-xe-mem.webp": 5}
# Sheet mà các xe lấn cột của nhau: tách theo vùng liền (tach_vat) thay vì dải cột trống; giá trị là chiều xếp.
TACH_VAT = {"xe-cub-mem.webp": "cot", "xe-dream-mem.webp": "cot", "xe-air-blade-mem.webp": "cot",
            "xe-sh-mem.webp": "cot", "sieu-xe-mem.webp": "hang"}
XE_HOI = {"vf3", "sieu-xe"}  # kín, không thấy người lái, không có lớp che trước

BUS_CAO = 100  # ô
CAT_NEN_XA = (16, 277)  # đoạn lặp nen-xa trên lưới 364 ô của nen-duong.webp (chốt cố định, xem nen_xa)


def banh(vong, truc=None, che=()):
    """vong: (cx, cy, u, v, R) elip vùng quay: điểm(t) = (cx + u cos t, cy + v cos t + R sin t); truc: moay-ơ;
    che: các hình con nhộng ((x1, y1), (x2, y2), bán kính) của thân xe đè lên bánh."""
    return {"vong": vong, "truc": truc or vong[:2], "che": list(che)}


def nan_dap(cx, cy, Rb, s, t, truc=None, che=()):
    """Bánh xe đạp: vùng quay tới giữa vòng lốp kem (Rb, s = u / R, t = v / R đo bằng khớp elip vòng kem)."""
    return banh((cx, cy, s * Rb, t * Rb, Rb), truc, che)


def mam(cx, cy, R, s=1.0, t=0.0, r=0.55):
    """Bánh mâm (xe máy, VF 3): R là nửa dây cung dọc của lốp qua tâm; vùng quay tới r * R (trong mép mâm)."""
    return banh((cx, cy, s * R * r, t * R * r, R * r))


XE = {
    "xe-may": {
        "ten": "Xe máy", "co": ("dai", 541 * 0.105), "chuKy": 30,  # 12 lỗ mâm
        "nguon": {"xuong": ("xe-may-xuong-mem.webp", 0, 0.3432), "xuong-trai": ("xe-may-mem.webp", 1, 1.0),
                  "trai": ("xe-may-mem.webp", 2, 1.0), "len-trai": ("xe-may-mem.webp", 3, 1.0),
                  "len": ("xe-may-mem.webp", 4, 1.0)},
        "cham": {"xuong": [151], "xuong-trai": [68, 325], "trai": [77, 440], "len-trai": [94, 280], "len": [150]},
        "tay": {"xuong": [(35, 108), (265, 108)], "xuong-trai": [(45, 108), (238, 132)], "trai": [(210, 118)],
                "len-trai": [(62, 150), (245, 92)], "len": [(42, 107), (262, 107)]},
        "ngoi": {"xuong": None, "xuong-trai": (255, 175), "trai": (315, 180), "len-trai": (205, 215), "len": (150, 195)},
        "banh": {
            "trai": [banh((78.1, 368.0, 40, 0, 40), che=[((78, 367), (104, 305), 11)]),
                     banh((444.0, 371.0, 36, 0, 36), che=[((360, 365), (428, 368), 27), ((432, 300), (440, 345), 10)])],
            "xuong-trai": [banh((93.0, 380.0, 31, -3.6, 36), truc=(100, 377), che=[((100, 378), (112, 312), 12)])],
        },
    },
    "xe-dap": {
        "ten": "Xe đạp mini", "co": ("cao", 433 * 0.085), "chuKy": 36,  # 20 nan đan chéo: hình lặp sau 2 nan
        # nan vẽ lại bằng code: từ vòng moay-ơ (rTruc) ra tới vòng lốp kem, đan chéo lệch 15 độ, lõi dày 2.4 px
        "nan": {"so": 20, "rTruc": 0.2, "lech": 15, "day": 2.4},
        "nguon": {h: ("xe-dap-mem.webp", i, 1.0) for i, h in enumerate(HUONG_AI)},
        "cham": {"xuong": [133], "xuong-trai": [78, 318], "trai": [108, 494], "len-trai": [85, 298], "len": [138]},
        "tay": {"xuong": [(30, 18), (250, 27)], "xuong-trai": [(80, 15), (290, 68)], "trai": [(215, 48)],
                "len-trai": [(50, 65), (222, 18)], "len": [(35, 28), (250, 22)]},
        "ngoi": {"xuong": None, "xuong-trai": (295, 135), "trai": (400, 116), "len-trai": (240, 140), "len": (141, 130)},
        "banh": {
            "trai": [nan_dap(108.7, 316.2, 87.2, 0.937, 0.003), nan_dap(495.9, 313.9, 89.6, 0.907, -0.009)],
            "xuong-trai": [nan_dap(94.5, 339.6, 83.1, 0.719, -0.156, truc=(103, 341)),
                           nan_dap(336.7, 310.6, 79.7, 0.504, -0.273, truc=(342, 312),
                                   che=[((262, 388), (312, 388), 13), ((276, 330), (283, 383), 10)])],
            "len-trai": [nan_dap(78.6, 309.9, 83.4, 0.652, 0.038, truc=(75, 310)),
                         nan_dap(283.2, 336.8, 85.0, 0.534, 0.130, truc=(278, 340))],
        },
    },
    "vf3": {
        "ten": "Xe điện mini", "co": ("cao", 75), "chuKy": 45,  # 8 lỗ mâm
        # chỉ có một số đo (lưng ghế lái nhìn qua kính, mờ ở hướng lên trái): ghi tỉ số nhưng giữ cỡ của sheet
        "chinhCo": False,
        "nguon": {h: ("vf3-mem.webp", i, 1.0) for i, h in enumerate(HUONG_AI)},
        "cham": {"xuong": [46, 307], "xuong-trai": [250, 405], "trai": [92, 431], "len-trai": [172, 38], "len": [38, 274]},
        "tay": {},
        "ngoi": {"xuong": (226, 85), "xuong-trai": (240, 92), "trai": (294, 87), "len-trai": (262, 72), "len": (94, 85)},
        "banh": {
            "trai": [mam(92.1, 290.1, 63.9), mam(430.9, 290.2, 63.8)],
            "xuong-trai": [mam(258.8, 312.0, 56.6, 0.461, -0.242), mam(418.3, 257.5, 53.8, 0.475, -0.250)],
            "len-trai": [mam(156.4, 297.9, 60.9, 0.481, 0.167), mam(24.4, 248.3, 51.7, 0.406, 0.209)],
        },
    },
    # Năm xe mới (GPT Image 2, tham chiếu ảnh xe thật: khung 360 độ honda.com.vn, ảnh global.honda, ảnh báo; cùng
    # xe-may-mem.webp hoặc vf3-mem.webp để giữ cỡ, nét). Không vẽ lại khung tĩnh ("banh" rỗng: ảnh tĩnh là ảnh AI);
    # khớp nối đo bằng JOINTS, CHE, HAND theo toạ độ ảnh nguồn ("toaDoNguon").
    "xe-cub": {
        "ten": "Xe Cúp 50", "chuKy": 0, "toaDoNguon": True, "latNguon": ["len-trai"],
        "nguon": {h: ("xe-cub-mem.webp", i, 1.0) for i, h in enumerate(HUONG_AI)},
        "cham": {"xuong": [148], "xuong-trai": [90, 370], "trai": [104, 515], "len-trai": [60, 265], "len": [150]},
        "tay": {"xuong": [(30, 100), (270, 100)], "xuong-trai": [(85, 105), (320, 120)], "trai": [(228, 112)],
                "len-trai": [(60, 110), (290, 100)], "len": [(50, 105), (245, 105)]},
        "ngoi": {"xuong": None, "xuong-trai": (310, 200), "trai": (400, 205), "len-trai": (175, 215), "len": (148, 205)},
        "banh": {},
    },
    "xe-dream": {
        "ten": "Xe số Giấc Mơ", "chuKy": 0, "toaDoNguon": True, "latNguon": ["len-trai"],
        "nguon": {h: ("xe-dream-mem.webp", i, 1.0) for i, h in enumerate(HUONG_AI)},
        "cham": {"xuong": [165], "xuong-trai": [85, 352], "trai": [104, 530], "len-trai": [70, 254], "len": [136]},
        "tay": {"xuong": [(45, 215), (265, 215)], "xuong-trai": [(78, 115), (260, 115)], "trai": [(205, 110)],
                "len-trai": [(50, 105), (265, 105)], "len": [(45, 110), (235, 110)]},
        "ngoi": {"xuong": None, "xuong-trai": (300, 210), "trai": (400, 210), "len-trai": (190, 215), "len": (136, 215)},
        "banh": {},
    },
    "xe-air-blade": {
        "ten": "Xe ga Lưỡi Gió", "chuKy": 0, "toaDoNguon": True,
        "nguon": {h: ("xe-air-blade-mem.webp", i, 1.0) for i, h in enumerate(HUONG_AI)},
        "cham": {"xuong": [156], "xuong-trai": [78, 347], "trai": [95, 565], "len-trai": [72, 300], "len": [159]},
        "tay": {"xuong": [(30, 110), (290, 110)], "xuong-trai": [(65, 110), (310, 130)], "trai": [(215, 115)],
                "len-trai": [(55, 115), (270, 110)], "len": [(50, 110), (265, 110)]},
        "ngoi": {"xuong": None, "xuong-trai": (270, 225), "trai": (365, 230), "len-trai": (160, 225), "len": (155, 215)},
        "banh": {},
    },
    "xe-sh": {
        "ten": "Xe ga Sang", "chuKy": 0, "toaDoNguon": True,
        "nguon": {h: ("xe-sh-mem.webp", i, 1.0) for i, h in enumerate(HUONG_AI)},
        "cham": {"xuong": [157], "xuong-trai": [85, 392], "trai": [101, 520], "len-trai": [54, 270], "len": [145]},
        "tay": {"xuong": [(30, 100), (295, 100)], "xuong-trai": [(111, 120), (316, 120)], "trai": [(261, 110)],
                "len-trai": [(40, 110), (235, 110)], "len": [(35, 100), (250, 100)]},
        "ngoi": {"xuong": None, "xuong-trai": (330, 235), "trai": (386, 230), "len-trai": (210, 240), "len": (155, 215)},
        "banh": {},
    },
    "sieu-xe": {
        "ten": "Siêu xe Bò Tót", "chuKy": 0, "toaDoNguon": True, "chinhCo": False,
        "nguon": {h: ("sieu-xe-mem.webp", i, 1.0) for i, h in enumerate(HUONG_AI)},
        "cham": {"xuong": [39, 459], "xuong-trai": [458, 735], "trai": [195, 758], "len-trai": [43, 240], "len": [52, 437]},
        "tay": {},
        "ngoi": {"xuong": (250, 70), "xuong-trai": (430, 55), "trai": (470, 70), "len-trai": (250, 55), "len": (245, 50)},
        "banh": {},
    },
}

SCALE = {
    "xe-dap": 0.085,
    "xe-may": 0.105,
    "vf3": 0.36692 / O_THE,
    "xe-cub": 0.088,
    "xe-dream": 0.09,
    "xe-air-blade": 0.092,
    "xe-sh": 0.093,
    "sieu-xe": 0.15,
}

# Elip bánh [cx, cy, rx, ry] (xe cũ: toạ độ ảnh đã đổi cỡ; xe "toaDoNguon": toạ độ ảnh nguồn, script nhân heSo).
# Tuỳ chọn thêm [a1, a2]: cung (độ, 0 là +x, 90 là xuống) bị thân xe cùng màu lốp che, không lấy vào đĩa bánh.
JOINTS = {
    "xe-may": {
        "xuong": [[154, 395, 28, 72]],
        "xuong-trai": [[80, 406, 72, 72], [365, 374, 62, 54]],
        "trai": [[78, 372, 76, 73], [445, 372, 75, 73]],
        "len-trai": [[88, 368, 56, 73], [300, 450, 62, 70]],
        "len": [[165, 426, 26, 77]],
    },
    "xe-dap": {
        "xuong": [[122, 330, 18, 83]],
        "xuong-trai": [[91, 345, 86, 113], [348, 321, 57, 103]],
        "trai": [[109, 318, 108, 112], [496, 318, 108, 112]],
        "len-trai": [[80, 320, 68, 106], [294, 350, 58, 105]],
        "len": [[138, 349, 18, 97]],
    },
    "vf3": {
        "xuong": [[35, 327, 18, 24], [316, 327, 18, 24]],
        "xuong-trai": [[259, 312, 28, 57], [418, 258, 25, 54]],
        "trai": [[92, 290, 64, 64], [431, 290, 64, 64]],
        "len-trai": [[156, 298, 30, 61], [24, 248, 22, 52]],
        "len": [[36, 325, 18, 25], [278, 325, 18, 25]],
    },
    "xe-cub": {
        "xuong": [[148, 410, 37, 100]],
        "xuong-trai": [[90, 395, 88, 112], [370, 367, 78, 103]],
        "trai": [[104, 392, 104, 109], [515, 388, 109, 113]],
        "len-trai": [[60, 424, 56, 65], [265, 423, 70, 95]],
        "len": [[150, 413, 39, 95]],
    },
    "xe-dream": {
        "xuong": [[165, 529, 27, 110]],
        "xuong-trai": [[85, 400, 85, 108], [352, 375, 60, 90]],
        "trai": [[104, 402, 103, 108], [530, 389, 110, 117]],
        "len-trai": [[70, 401, 56, 64], [254, 420, 63, 91]],
        "len": [[136, 420, 32, 95]],
    },
    "xe-air-blade": {  # thân đen cùng tông lốp: cung trên (dè, ốp) không lấy vào đĩa
        "xuong": [[156, 417, 30, 90]],
        "xuong-trai": [[78, 428, 80, 93, -160, -20], [347, 404, 59, 72, -170, -10]],
        "trai": [[95, 411, 95, 97, -165, -15], [565, 407, 99, 105, -170, -10]],
        "len-trai": [[72, 405, 56, 62, -170, -10], [300, 435, 62, 80, -170, -10]],
        "len": [[159, 419, 45, 95]],
    },
    "xe-sh": {  # thân xám đen gần tông lốp: cung trên không lấy vào đĩa
        "xuong": [[157, 386, 31, 100]],
        "xuong-trai": [[85, 408, 82, 102, -160, -20], [392, 410, 50, 85, -170, -10]],
        "trai": [[101, 403, 100, 101, -165, -15], [520, 403, 90, 100, -170, -10]],
        "len-trai": [[54, 375, 47, 84, -170, -10], [270, 418, 70, 85, -170, -10]],
        "len": [[145, 399, 33, 90]],
    },
    "sieu-xe": {
        "xuong": [[39, 263, 48, 16], [459, 263, 48, 16]],
        "xuong-trai": [[458, 203, 50, 83], [735, 170, 42, 82]],
        "trai": [[195, 180, 81, 78], [758, 182, 92, 87]],
        "len-trai": [[43, 173, 30, 69], [240, 208, 50, 84]],
        "len": [[52, 241, 53, 18], [437, 241, 53, 18]],
    },
}

CHE = {
    "xe-may": {
        "trai": [
            [((80, 372), (98, 296), 13)],
            [((350, 364), (412, 364), 33), ((440, 296), (440, 342), 14)],
        ],
        "xuong-trai": [
            [((96, 398), (110, 335), 16)],
            [((348, 370), (376, 370), 36), ((412, 332), (420, 342), 13)],
        ],
        "len-trai": [
            [((122, 335), (150, 405), 22)],
            [((205, 450), (212, 450), 50), ((240, 440), (250, 470), 14), ((305, 405), (335, 420), 16)],
        ],
    },
    "xe-dap": {
        "xuong-trai": [
            [],
            [((262, 395), (312, 395), 22)],
        ],
    },
    # Xe mới: phuộc trước, ống xả, giảm xóc (crôm, cùng màu vành) đè lên bánh; toạ độ ảnh nguồn.
    "xe-cub": {
        "trai": [[((122, 300), (108, 392), 11)],
                 [((400, 408), (560, 408), 24), ((492, 275), (486, 345), 11)]],
        "xuong-trai": [[((108, 300), (95, 395), 12), ((134, 300), (130, 375), 8)],
                       [((318, 362), (405, 372), 20), ((392, 260), (395, 340), 10)]],
        "len-trai": [[((88, 320), (78, 400), 10), ((110, 320), (104, 380), 7)],
                     [((140, 410), (250, 415), 22), ((222, 285), (226, 365), 11)]],
    },
    "xe-dream": {
        "trai": [[((118, 310), (106, 400), 11)],
                 [((405, 410), (575, 410), 24), ((498, 285), (492, 350), 11)]],
        "xuong-trai": [[((108, 310), (96, 400), 12), ((136, 310), (130, 380), 8)],
                       [((300, 370), (390, 380), 20), ((360, 255), (365, 335), 10)]],
        "len-trai": [[((96, 315), (86, 395), 9), ((118, 320), (112, 380), 7)],
                     [((135, 395), (245, 405), 22), ((210, 270), (214, 350), 11)]],
    },
    "xe-air-blade": {
        "trai": [[((118, 310), (104, 405), 12)], [((470, 400), (555, 400), 34)]],
        "xuong-trai": [[((112, 320), (98, 420), 12)], [((315, 395), (365, 405), 34)]],
        "len-trai": [[((80, 325), (72, 400), 8)], [((205, 410), (260, 420), 34)]],
        "len": [[((185, 390), (210, 390), 25)]],
    },
    "xe-sh": {
        "trai": [[((118, 300), (104, 400), 12)], [((430, 360), (500, 400), 36)]],
        "xuong-trai": [[((108, 300), (92, 405), 12)], [((330, 340), (380, 400), 36)]],
        "len-trai": [[((70, 300), (60, 370), 9)], [((200, 380), (250, 420), 36)]],
    },
}

HAND = {
    "xe-dap": {
        "xuong": [122, 30], "xuong-trai": [274, 72], "trai": [228, 54],
        "len-trai": [211, 38], "len": [139, 43],
    },
    "xe-may": {
        "xuong": [155, 140], "xuong-trai": [252, 145], "trai": [184, 122],
        "len-trai": [250, 111], "len": [165, 153],
    },
    "xe-cub": {
        "xuong": [150, 128], "xuong-trai": [200, 115], "trai": [205, 118],
        "len-trai": [170, 120], "len": [150, 130],
    },
    "xe-dream": {
        "xuong": [160, 232], "xuong-trai": [170, 120], "trai": [188, 115],
        "len-trai": [155, 118], "len": [138, 135],
    },
    "xe-air-blade": {
        "xuong": [160, 135], "xuong-trai": [185, 125], "trai": [195, 120],
        "len-trai": [160, 130], "len": [158, 135],
    },
    "xe-sh": {
        "xuong": [162, 125], "xuong-trai": [205, 125], "trai": [236, 115],
        "len-trai": [140, 118], "len": [143, 125],
    },
}

TIRE_RHO = 0.82

THONG_TIN_TAY = {
    "xe-dap": {
        "ten": "Xe đạp mini",
        "gia": 3000,
        "tocDo": 1.45,
        "moTa": "Chiếc xe đạp nhỏ gọn, bon bon quanh bờ ao đón gió chiều.",
    },
    "xe-may": {
        "ten": "Xe máy",
        "gia": 9000,
        "tocDo": 1.9,
        "moTa": "Xe máy tiện lợi, vi vu khắp các ngõ ngách xóm câu.",
    },
    "vf3": {
        "ten": "Xe điện mini",
        "gia": 36000,
        "tocDo": 2.2,
        "moTa": "Xe điện mini xinh xắn, che nắng che mưa lướt phố êm ru.",
    },
    "xe-cub": {
        "ten": "Xe Cúp 50", "gia": 5000, "tocDo": 1.6,
        "moTa": "Cúp xanh ngọc đời ông nội, nổ giòn tan, chở cả xóm đi câu không biết mệt.",
        "hop": {"ngang": [24, 5], "cheo": [19, 7], "doc": [8, 10]}, "nguoiLai": {"chom": 5, "dap": False},
    },
    "xe-dream": {
        "ten": "Xe số Giấc Mơ", "gia": 7000, "tocDo": 1.7,
        "moTa": "Xe số nâu đỏ huyền thoại, chạy bền như lời hứa ba hồi nhỏ.",
        "hop": {"ngang": [24, 5], "cheo": [19, 7], "doc": [8, 10]}, "nguoiLai": {"chom": 5, "dap": False},
    },
    "xe-air-blade": {
        "ten": "Xe ga Lưỡi Gió", "gia": 14000, "tocDo": 1.95,
        "moTa": "Xe ga đen đỏ thể thao, lướt qua là cá dưới hồ cũng phải ngoái nhìn.",
        "hop": {"ngang": [25, 5], "cheo": [20, 7], "doc": [8, 10]}, "nguoiLai": {"chom": 8, "dap": False},
    },
    "xe-sh": {
        "ten": "Xe ga Sang", "gia": 30000, "tocDo": 2.0,
        "moTa": "Xe ga xám đen bánh to, ra bến là ai cũng tưởng chủ vựa cá.",
        "hop": {"ngang": [26, 5], "cheo": [21, 7], "doc": [9, 11]}, "nguoiLai": {"chom": 4, "dap": False},
    },
    "sieu-xe": {
        "ten": "Siêu xe Bò Tót", "gia": 120000, "tocDo": 2.5,
        "moTa": "Siêu xe vàng cam gầm thấp, đi câu mà nổ máy là nửa xóm ra xem.",
        "hop": {"ngang": [66, 12], "cheo": [52, 18], "doc": [34, 16]},
    },
}


def get_body_mask(vid: str, arr: np.ndarray) -> np.ndarray:
    """Điểm ảnh của thân xe cố định theo màu: dè đỏ và yếm kem (xe máy), khung xanh bạc hà (xe đạp), thân vàng (VF 3),
    mảng bạc hà và yếm kem (xe cúp), đỏ nâu và kem (xe dream), đỏ và ốp xám sáng (xe air blade; vành đen nên xám
    sáng không lẫn), xám đen mờ (xe sh; xám trung tính sáng hơn lốp), cam (siêu xe)."""
    h, w = arr.shape[:2]
    f = arr[..., :3].astype(float)
    mx = f.max(-1)
    mn = f.min(-1)
    s = (mx - mn) / np.maximum(mx, 1e-6)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
    body = np.zeros((h, w), bool)
    if vid == "xe-may":
        body |= ((hue < 25) | (hue > 335)) & (s > 0.4) & (mx > 140)
        body |= (hue > 25) & (hue < 60) & (s > 0.4) & (mx > 150)
        body |= (mx > 205) & (r - b > 10) & (r - b < 70) & (s < 0.3)
    elif vid == "xe-dap":
        body |= (hue > 70) & (hue < 175) & (s > 0.12) & (mx > 75)
        body |= (hue > 10) & (hue < 50) & (s > 0.45) & (mx > 100)
        body |= ((hue < 25) | (hue > 335)) & (s > 0.4) & (mx > 140)
    elif vid == "vf3":
        body |= (hue > 45) & (hue < 80) & (s > 0.35) & (mx > 100)
    elif vid == "xe-cub":
        body |= (hue > 85) & (hue < 140) & (s > 0.12) & (mx > 100)
        body |= (hue > 25) & (hue < 55) & (mx > 205) & (s > 0.08) & (s < 0.3)
    elif vid == "xe-dream":
        body |= ((hue < 25) | (hue > 330)) & (s > 0.45) & (mx > 108)
        body |= (hue > 25) & (hue < 55) & (mx > 205) & (s > 0.08) & (s < 0.3)
    elif vid == "xe-air-blade":
        body |= ((hue < 20) | (hue > 340)) & (s > 0.5) & (mx > 120)
        body |= (s < 0.15) & (mx > 120) & (0.299 * r + 0.587 * g + 0.114 * b > 100)
    elif vid == "xe-sh":  # xám đen mờ: xám trung tính sáng hơn lốp, crôm; vành đen nên xám sáng không lẫn
        body |= (s < 0.3) & (mx > 62) & (0.299 * r + 0.587 * g + 0.114 * b > 58)
    elif vid == "sieu-xe":
        body |= (hue > 20) & (hue < 55) & (s > 0.45) & (mx > 140)
    return body


# ---------- ảnh mềm ----------

def nen_trang(p: Path) -> np.ndarray:
    im = Image.open(p).convert("RGBA")
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    return np.array(bg.convert("RGB")).astype(float)


def tach_nen(rgb: np.ndarray) -> np.ndarray:
    """RGB trên nền trắng -> RGBA mép mềm sạch (ảnh xe buýt)."""
    gan_trang = rgb.min(-1) > 232
    lab, _ = ndimage.label(gan_trang)
    mep = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    nen = np.isin(lab, list(mep))
    trang_tinh = rgb.min(-1) > 248
    lab2, n2 = ndimage.label(trang_tinh & ~nen)
    if n2:
        sz = ndimage.sum(np.ones_like(lab2), lab2, range(1, n2 + 1))
        nen |= np.isin(lab2, [i + 1 for i, s in enumerate(sz) if s >= 150])
    a = np.where(nen, 0.0, 1.0)
    dai = ndimage.binary_dilation(nen, iterations=3) & ~nen
    tron = (765 - rgb.sum(-1)) / (765 - VIEN.sum())
    a[dai] = np.clip(tron[dai], 0, 1)
    out = np.zeros(rgb.shape[:2] + (4,), np.uint8)
    out[..., :3] = rgb
    out[dai & (a < 0.98), :3] = VIEN
    out[..., 3] = np.round(a * 255).astype(np.uint8)
    return out


def sach_alpha(a: np.ndarray, lo: int = 10, hi: int = 248) -> np.ndarray:
    """Alpha ảnh AI nền trong suốt: nhiễu dưới lo thành 0, thân (250-254) thành 255."""
    a = a.copy()
    al = np.clip((a[..., 3].astype(float) - lo) / (hi - lo), 0, 1)
    a[..., 3] = np.round(al * 255).astype(np.uint8)
    a[a[..., 3] == 0, :3] = 0
    return a


def mep_toi(a: np.ndarray, tru: np.ndarray | None = None) -> np.ndarray:
    """Quầng mờ sáng của ảnh AI (alpha dưới 16) thành trong suốt; pixel mờ cạnh nền trong suốt (tối đa 2 px) mà sáng
    hơn nét viền thì lấy màu nét viền: mép mọi diễn viên là nét nâu, nên không còn viền sáng do ảnh AI hay do phóng
    Lanczos. tru: vùng bánh quay (nan vẽ lại có mép riêng), bỏ qua. Không cắt lại khung ảnh, toạ độ đo giữ nguyên."""
    a = a.copy()
    a[a[..., 3] < 16] = 0
    al = a[..., 3]
    tru = np.zeros(al.shape, bool) if tru is None else tru
    gan_nen = ndimage.binary_dilation((al == 0) & ~tru, iterations=2)
    lum = a[..., :3].astype(float) @ [0.299, 0.587, 0.114]
    sua = gan_nen & ~tru & (al > 0) & (al < 160) & (lum > VIEN @ [0.299, 0.587, 0.114] + 40)
    a[sua, :3] = VIEN.astype(np.uint8)
    return a


def cat_sat(a: np.ndarray) -> np.ndarray:
    ys, xs = np.where(a[..., 3] > 0)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def tach_cot(a: np.ndarray, n: int) -> list[np.ndarray]:
    """n vật xếp một hàng, cách nhau bằng dải cột trống; bỏ đốm rời nhỏ quanh mỗi vật."""
    cot = (a[..., 3] > 128).any(0)
    lab, _ = ndimage.label(cot)
    sl = [(s[0].start, s[0].stop) for s in ndimage.find_objects(lab)]
    while len(sl) > n:
        khe = [sl[i + 1][0] - sl[i][1] for i in range(len(sl) - 1)]
        i = int(np.argmin(khe))
        sl[i] = (sl[i][0], sl[i + 1][1])
        del sl[i + 1]
    ra = []
    for x0, x1 in sl:
        c = a[:, x0:x1].copy()
        lab2, k2 = ndimage.label(ndimage.binary_dilation(c[..., 3] > 40, iterations=3))
        sz = ndimage.sum(np.ones_like(lab2), lab2, range(1, k2 + 1))
        c[~np.isin(lab2, [i + 1 for i, s in enumerate(sz) if s >= 0.02 * sz.max()])] = 0
        ra.append(cat_sat(c))
    return ra


def tach_vat(a: np.ndarray, n: int, xep: str = "cot") -> list[np.ndarray]:
    """n vật xếp một hàng (xep "cot") hoặc một cột ("hang") mà gương, bánh lấn sang dải của nhau: co mặt nạ alpha
    dần tới khi còn đúng n vùng lớn (cầu mỏng chỗ chạm nhau đứt trước), rồi mỗi pixel đục về vùng gần nhất."""
    duc = a[..., 3] > 40
    for it in range(0, 40):
        lab, k = ndimage.label(ndimage.binary_erosion(duc, iterations=it) if it else duc)
        sz = ndimage.sum(np.ones_like(lab), lab, range(1, k + 1))
        lon = [i + 1 for i in np.argsort(sz)[::-1][:n] if sz[i] >= 0.05 * sz.max()]
        if len(lon) == n:
            break
    else:
        raise ValueError(f"không tách được {n} vật")
    hat = np.where(np.isin(lab, lon), lab, 0)
    _, (iy, ix) = ndimage.distance_transform_edt(hat == 0, return_indices=True)
    lab = np.where(duc, hat[iy, ix], 0)
    obj = ndimage.find_objects(lab)
    truc = 1 if xep == "cot" else 0
    ra = []
    for i in sorted(lon, key=lambda i: (obj[i - 1][truc].start + obj[i - 1][truc].stop) / 2):
        c = a.copy()
        c[lab != i] = 0
        ra.append(cat_sat(c))
    return ra


def doi_co(a: np.ndarray, f: float) -> np.ndarray:
    """Phóng/thu mịn ảnh mềm: Lanczos trên màu nhân alpha để mép không viền sáng."""
    if abs(f - 1) < 1e-6:
        return a
    pm = a.astype(float) / 255
    pm[..., :3] *= pm[..., 3:]
    size = (max(1, round(a.shape[1] * f)), max(1, round(a.shape[0] * f)))
    ch = [np.array(Image.fromarray(np.round(pm[..., i] * 255).astype(np.uint8)).resize(size, Image.LANCZOS)) / 255
          for i in range(4)]
    al = np.clip(ch[3], 0, 1)
    rgb = np.dstack([np.clip(ch[i] / np.maximum(al, 1e-6), 0, 1) for i in range(3)])
    out = np.round(np.dstack([rgb, al]) * 255).astype(np.uint8)
    out[out[..., 3] == 0, :3] = 0
    return out


def thu(im: Image.Image, f: float) -> Image.Image:
    return Image.fromarray(doi_co(np.array(im.convert("RGBA")), f))


def luu(a: np.ndarray, p: Path) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a.astype(np.uint8), "RGBA").save(p)


# ---------- đo ----------

def day_bong(a: np.ndarray) -> np.ndarray:
    duc = a[..., 3] > 128
    return np.array([np.where(duc[:, x])[0].max() if duc[:, x].any() else -1 for x in range(a.shape[1])])


def diem_cham(a: np.ndarray, x0: float, rong: int = 40) -> tuple[float, float]:
    """Điểm chạm đất của bánh quanh cột x0: hàng thấp nhất của bóng, giữa các cột chạm hàng đó (lệch tối đa 1.5 px)."""
    yb = day_bong(a).astype(float)
    lo, hi = max(0, int(x0 - rong)), min(len(yb), int(x0 + rong))
    seg = yb[lo:hi]
    cot = np.where(seg >= seg.max() - 1.5)[0] + lo
    return float(cot.mean()), float(seg.max())


def kieu_nhin(h: str) -> int:
    """+1: đầu xe hướng về người xem, -1: đuôi xe hướng về người xem, 0: nhìn ngang."""
    return {"xuong": 1, "xuong-trai": 1, "trai": 0, "len-trai": -1, "len": -1}[h]


def do_xe(id_: str, x: dict, hinh: dict) -> dict:
    """Điểm chạm, k, neo, ngồi, hệ số cỡ mỗi hướng (theo toạ độ ảnh tách từ sheet, trước khi đổi cỡ)."""
    cham = {h: sorted(diem_cham(hinh[h], c) for c in x["cham"][h]) for h in HUONG_AI}
    (xa, ya), (xb, yb) = cham["trai"]
    co_so = xb - xa
    cheo = {}
    for h in ("xuong-trai", "len-trai"):
        (x1, y1), (x2, y2) = cham[h]
        cb = abs(x2 - x1) / co_so
        sb = np.sqrt(max(1 - cb * cb, 1e-6))
        cheo[h] = (cb, sb, abs(y2 - y1) / (co_so * sb))
    k = float(np.mean([v[2] for v in cheo.values()]))
    xe_hoi = not x["tay"]
    vet = (cham["xuong"][1][0] - cham["xuong"][0][0]) if xe_hoi else 0.0

    def neo(h):
        c = cham[h]
        if h in ("xuong", "len"):
            cx, cy = np.mean([p[0] for p in c]), np.mean([p[1] for p in c])
            return [cx, cy - co_so / 2 * k]
        (x1, y1), (x2, y2) = c
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if not xe_hoi:
            return [mx, my]
        if h == "trai":
            return [mx, my - vet / 2 * k]
        cb, sb, _ = cheo[h]
        return [mx - vet / 2 * sb if h == "xuong-trai" else mx + vet / 2 * sb, my - vet / 2 * k * cb]

    neo_h = {h: neo(h) for h in HUONG_AI}
    sb_h = {"xuong": 1.0, "len": 1.0, "trai": 0.0, **{h: v[1] for h, v in cheo.items()}}
    # cao (px, từ neo) và độ lùi về sau (px, dọc trục) của tay lái và yên ở hướng trái
    nx, ny = neo_h["trai"]
    goc = {}
    if x["tay"]:
        tay = x["tay"]["trai"]
        goc["tay"] = (ny - np.mean([p[1] for p in tay]), np.mean([p[0] for p in tay]) - nx)
    goc["yen"] = (ny - x["ngoi"]["trai"][1], x["ngoi"]["trai"][0] - nx)

    def cao_kv(ten, h):  # cao biểu kiến mong đợi ở hướng h (px của hướng trái)
        z, lui = goc[ten]
        return z + kieu_nhin(h) * lui * k * sb_h[h]

    he_so, ty = {}, {}
    for h in HUONG_AI:
        nyh = neo_h[h][1]
        r = {}
        if x["tay"]:
            r["tay"] = cao_kv("tay", h) / (nyh - np.mean([p[1] for p in x["tay"][h]]))
        if x["ngoi"][h] is not None:
            r["yen"] = cao_kv("yen", h) / (nyh - x["ngoi"][h][1])
        ty[h] = r
        he_so[h] = float(np.exp(np.mean(np.log(list(r.values()))))) if x.get("chinhCo", True) else 1.0
    ngoi = {}
    for h in HUONG_AI:
        if x["ngoi"][h] is not None:
            ngoi[h] = list(x["ngoi"][h])
        else:  # yên khuất sau đầu xe: tính từ yên ở hướng trái
            ngoi[h] = [neo_h[h][0], neo_h[h][1] - cao_kv("yen", h) / he_so[h]]
    return {"cham": cham, "k": k, "coSo": co_so, "vet": vet, "neo": neo_h, "ngoi": ngoi, "heSo": he_so, "tiSo": ty}


# ---------- bánh quay ----------

def mau_than(id_: str, a: np.ndarray) -> np.ndarray:
    """Pixel thân xe (không phải bánh) theo màu: xe đạp khung xanh bạc hà, giỏ, phản quang; xe máy dè đỏ."""
    f = a[..., :3].astype(np.float32) / 255
    mx, mn = f.max(-1), f.min(-1)
    s = (mx - mn) / np.maximum(mx, 1e-6)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    hue = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
    if id_ == "xe-dap":
        return ((hue > 70) & (hue < 175) & (s > 0.12) & (mx > 0.35)) | ((hue > 10) & (hue < 50) & (s > 0.45) & (mx > 0.45))
    if id_ == "xe-may":
        return ((hue < 20) | (hue > 340)) & (s > 0.45) & (mx > 0.45)
    return np.zeros(a.shape[:2], bool)


def toa_do_banh(b: dict, shape) -> tuple:
    """Pixel trong vùng quay: (ys, xs, rho, t) với điểm = trục + rho * (vành(t) - trục)."""
    cx, cy, u, v, R = b["vong"]
    hx, hy = b["truc"]
    T = np.linspace(0, 2 * np.pi, 4096, endpoint=False)
    ex, ey = cx + u * np.cos(T) - hx, cy + v * np.cos(T) + R * np.sin(T) - hy
    al = np.unwrap(np.arctan2(ey, ex))
    if al[-1] < al[0]:
        raise ValueError("vành phải đi theo chiều kim đồng hồ quanh trục")
    al_m, T_m = np.append(al, al[0] + 2 * np.pi), np.append(T, 2 * np.pi)
    x0, x1 = int(np.floor(cx - abs(u) - abs(hx - cx) - 2)), int(np.ceil(cx + abs(u) + abs(hx - cx) + 2))
    y0 = int(np.floor(cy - np.hypot(v, R) - abs(hy - cy) - 2))
    y1 = int(np.ceil(cy + np.hypot(v, R) + abs(hy - cy) + 2))
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, shape[1] - 1), min(y1, shape[0] - 1)
    ys, xs = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    dx, dy = xs - hx, ys - hy
    ap = (np.arctan2(dy, dx) - al[0]) % (2 * np.pi) + al[0]
    t = np.interp(ap, al_m, T_m)
    rho = np.hypot(dx, dy) / np.hypot(cx + u * np.cos(t) - hx, cy + v * np.cos(t) + R * np.sin(t) - hy)
    m = rho <= 1
    return ys[m], xs[m], rho[m], t[m]


def che_con_nhong(shape, che) -> np.ndarray:
    ys, xs = np.mgrid[:shape[0], :shape[1]]
    m = np.zeros(shape[:2], bool)
    for (x1, y1), (x2, y2), r in che:
        d = np.array([x2 - x1, y2 - y1], float)
        tt = np.clip(((xs - x1) * d[0] + (ys - y1) * d[1]) / max(d @ d, 1e-6), 0, 1)
        m |= np.hypot(xs - x1 - tt * d[0], ys - y1 - tt * d[1]) <= r
    return m


def ve_nan(b: dict, ys, xs, phi: float, nan: dict, mau: np.ndarray) -> np.ndarray:
    """RGBA (0-1) của các pixel (ys, xs): nan thẳng từ vòng moay-ơ tới giữa vòng lốp kem, đan chéo (nan chẵn lệch
    +lech, nan lẻ lệch -lech độ ở đầu moay-ơ), lõi màu nan gốc, mép tối hơn, quay phi."""
    cx, cy, u, v, R = b["vong"]
    hx, hy = b["truc"]

    def diem(ts, rr):
        return np.array([hx + rr * (cx + u * np.cos(ts) - hx), hy + rr * (cy + v * np.cos(ts) + R * np.sin(ts) - hy)])

    buoc = 2 * np.pi / nan["so"]
    kc = np.full(len(ys), np.inf)
    for j in range(nan["so"]):
        tj = j * buoc + phi
        p1 = diem(tj + np.radians(nan["lech"]) * (1 if j % 2 == 0 else -1), nan["rTruc"])
        d = diem(tj, 1.0) - p1
        tt = np.clip(((xs - p1[0]) * d[0] + (ys - p1[1]) * d[1]) / (d @ d), 0, 1)
        kc = np.minimum(kc, np.hypot(xs - p1[0] - tt * d[0], ys - p1[1] - tt * d[1]))
    loi = np.clip(nan["day"] / 2 + 0.5 - kc, 0, 1)[:, None]
    mep = np.clip(nan["day"] / 2 + 1.2 - kc, 0, 1)[:, None]
    rgb = loi * mau + (1 - loi) * mep * mau * 0.62
    al = np.maximum(loi, mep)
    return np.hstack([rgb / np.maximum(al, 1e-6), al])


def khung_quay(id_: str, a: np.ndarray, banhs: list, chu_ky: float, nan: dict | None = None) -> list[np.ndarray]:
    """SO_KHUNG khung, khung i quay i * chu_ky / SO_KHUNG độ ngược chiều kim đồng hồ. Bánh mâm: xoay chính ảnh
    mâm; bánh nan (nan khác None): vẽ lại nan bằng code theo màu nan gốc, giữ moay-ơ và vành của ảnh."""
    if not banhs:
        return [a]
    than = mau_than(id_, a)
    chuan_bi = []
    for b in banhs:
        ys, xs, rho, t = toa_do_banh(b, a.shape)
        # thân đè lên bánh: màu thân, hình con nhộng che, cộng nét viền tối dính với thân (tới 6 px), để viền nâu
        # của càng, ống xả đi theo thân, không quay theo bánh; bánh mâm nới thêm 2 px (mép càng crôm)
        loi = than | che_con_nhong(a.shape, b["che"])
        f = a.astype(float)
        toi = (a[..., 3] > 128) & (0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2] < 85)
        khong_banh = ndimage.binary_dilation(loi, iterations=1 if nan else 2) | \
            (toi & ndimage.binary_dilation(loi, iterations=4 if nan else 6))
        la_banh = np.zeros(a.shape[:2], bool)
        la_banh[ys, xs] = True
        la_banh &= ~khong_banh
        # lấy mẫu song tuyến chỉ trên pixel bánh (trọng số 0 ở thân) để màu thân không loang vào nan
        w = la_banh.astype(float)
        pm = a.astype(float) / 255
        pm[..., :3] *= pm[..., 3:]
        pm *= w[..., None]
        quay = ~khong_banh[ys, xs]
        mau_nan = None
        if nan is not None:
            # vùng nan: từ vòng moay-ơ ra tới mép trong vòng lốp kem đo theo từng góc (lùi 2.5 px để giữ nét viền
            # trong của vòng); trong vùng này thay mọi pixel không phải thân bằng nan vẽ lại
            cx, cy, u, v, R = b["vong"]
            hx, hy = b["truc"]
            px = a[..., :3].astype(float) / 255
            mx, mn = px.max(-1), px.min(-1)
            hue = np.degrees(np.arctan2(np.sqrt(3) * (px[..., 1] - px[..., 2]), 2 * px[..., 0] - px[..., 1] - px[..., 2])) % 360
            kem = (a[..., 3] > 200) & (hue > 20) & (hue < 60) & ((mx - mn) / np.maximum(mx, 1e-6) > 0.06) & (mx > 0.7)
            TT = np.linspace(0, 2 * np.pi, 720, endpoint=False)
            RR = np.linspace(0.55, 1.0, 120)
            ex, ey = cx + u * np.cos(TT) - hx, cy + v * np.cos(TT) + R * np.sin(TT) - hy
            qx = np.clip(np.round(hx + RR[:, None] * ex), 0, a.shape[1] - 1).astype(int)
            qy = np.clip(np.round(hy + RR[:, None] * ey), 0, a.shape[0] - 1).astype(int)
            k_ = kem[qy, qx]
            dau = np.argmax(k_ | khong_banh[qy, qx], 0)  # gặp thân trước vòng kem: góc bị che, bỏ
            r_in = np.where(k_[dau, np.arange(len(TT))], RR[dau], np.nan)
            ok = ~np.isnan(r_in)  # góc bị thân che: nội suy vòng tròn từ hai bên
            r_in = np.interp(TT, np.concatenate([TT[ok] - 2 * np.pi, TT[ok], TT[ok] + 2 * np.pi]), np.tile(r_in[ok], 3))
            r_in = ndimage.minimum_filter1d(ndimage.median_filter(r_in, 15, mode="wrap"), 7, mode="wrap")  # mép mượt
            r_lim = np.interp(t, TT, r_in, period=2 * np.pi) - 3.5 / np.interp(t, TT, np.hypot(ex, ey), period=2 * np.pi)
            quay = quay & (rho >= nan["rTruc"]) & (rho < r_lim)
            p = a[ys, xs].astype(float) / 255
            lum = p[:, :3] @ [0.299, 0.587, 0.114]
            chon = quay & (p[:, 3] > 0.8) & (p[:, :3].max(1) - p[:, :3].min(1) < 0.08) & (lum > 0.45) & (lum < 0.8)
            mau_nan = np.median(p[chon, :3], 0)  # màu nan: trung vị pixel xám đục của nan gốc
        chuan_bi.append((b, ys, xs, rho, t, la_banh, quay, np.dstack([pm, w]), mau_nan))
    ra = []
    for i in (0,):
        out = a.copy()
        phi = 0.0
        for b, ys, xs, rho, t, la_banh, quay, pmw, mau_nan in chuan_bi:
            cx, cy, u, v, R = b["vong"]
            hx, hy = b["truc"]
            if mau_nan is not None:
                out[ys[quay], xs[quay]] = np.round(ve_nan(b, ys[quay], xs[quay], phi, nan, mau_nan) * 255).astype(np.uint8)
                continue

            def diem(ts, rr):
                return hx + rr * (cx + u * np.cos(ts) - hx), hy + rr * (cy + v * np.cos(ts) + R * np.sin(ts) - hy)

            nguon = np.full(len(ys), np.nan)
            for kk in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6):  # chỗ khuất: lấy ở góc lệch bội số chu kỳ
                ts = t + phi + kk * np.radians(chu_ky)
                qx, qy = diem(ts, rho)
                xi = np.clip(np.round(qx).astype(int), 0, a.shape[1] - 1)
                yi = np.clip(np.round(qy).astype(int), 0, a.shape[0] - 1)
                ok = np.isnan(nguon) & la_banh[yi, xi]
                nguon[ok] = ts[ok]
            co = ~np.isnan(nguon) & quay
            qx, qy = diem(nguon[co], rho[co])
            mau = np.stack([map_coordinates(pmw[..., c], [qy, qx], order=1, mode="nearest") for c in range(5)], -1)
            mau = mau[:, :4] / np.maximum(mau[:, 4:], 1e-6)
            al = np.clip(mau[:, 3:], 0, 1)
            rgb = np.clip(mau[:, :3] / np.maximum(al, 1e-6), 0, 1)
            out[ys[co], xs[co]] = np.round(np.hstack([rgb, al]) * 255).astype(np.uint8)
        out[out[..., 3] == 0, :3] = 0
        ra.append(out)
    return ra


# ---------- xe ----------

def doc_hinh(x: dict) -> dict:
    cache, hinh = {}, {}
    for h, (ten, i, f) in x["nguon"].items():
        if ten not in cache:
            a = sach_alpha(np.array(Image.open(NGUON / ten).convert("RGBA")))
            cache[ten] = tach_vat(a, SO_VAT[ten], TACH_VAT[ten]) if ten in TACH_VAT else tach_cot(a, SO_VAT[ten])
        hinh[h] = cat_sat(doi_co(cache[ten][i], f))
        if h in x.get("latNguon", ()):
            hinh[h] = hinh[h][:, ::-1].copy()
    return hinh


def nhan(p, f: float) -> list[float]:
    return [round(float(p[0]) * f, 1), round(float(p[1]) * f, 1)]


def tao_the(im: Image.Image) -> tuple[Image.Image, Image.Image]:
    """Ảnh thẻ GUI: cắt sát, cạnh dài tối đa 384 px có lề, WEBP mượt."""
    arr = np.array(im.convert("RGBA"))
    ys, xs = np.where(arr[..., 3] > 0)
    arr = arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    anh = Image.fromarray(arr)
    canh = max(anh.size)
    ti_le = min(1.0, 384 / (canh * (1 + 2 * 0.03)))
    le = max(4, round(canh * ti_le * 0.03))
    if ti_le < 1:
        anh = anh.resize((max(1, round(anh.width * ti_le)), max(1, round(anh.height * ti_le))), Image.Resampling.LANCZOS)
    khung = Image.new("RGBA", (anh.width + 2 * le, anh.height + 2 * le), (0, 0, 0, 0))
    khung.paste(anh, (le, le))
    the = khung.convert("RGBA")
    bong = np.array(the)
    bong[..., :3] = (22, 38, 44)
    bong[..., 3] = np.rint(bong[..., 3].astype(np.float32) * 235 / 255).astype(np.uint8)
    return the, Image.fromarray(bong, "RGBA")


def dung_xe() -> tuple[dict, dict, dict]:
    # Xoá các file -khung.png cũ nếu còn
    for p in ANH_XE.glob("*/*-khung.png"):
        p.unlink()

    # Đọc dữ liệu xe hiện tại để giữ các trường hand-owned
    p_dl = VAT_PHAM / "du-lieu.json"
    hien_tai = {}
    if p_dl.exists():
        try:
            dl_goc = json.loads(p_dl.read_text(encoding="utf-8"))
            hien_tai = {x["id"]: x for x in dl_goc.get("xe", [])}
        except Exception:
            pass

    du, anh, do_dac = {}, {}, {}
    for id_, x in XE.items():
        hinh = doc_hinh(x)
        d = do_xe(id_, x, hinh)
        ti_le = round(SCALE[id_] * O_THE, 5)
        huong = {}
        for h in HUONG_AI:
            f = 1.0 if h == "trai" else d["heSo"][h]
            a = doi_co(hinh[h], f)
            banhs = [{"vong": tuple(np.array(b["vong"]) * f), "truc": tuple(np.array(b["truc"]) * f),
                      "che": [((p1[0] * f, p1[1] * f), (p2[0] * f, p2[1] * f), r * f) for p1, p2, r in b["che"]]}
                     for b in x["banh"].get(h, [])]
            vung_banh = np.zeros(a.shape[:2], bool)
            for b in banhs:
                ys, xs, _, _ = toa_do_banh(b, a.shape)
                vung_banh[ys, xs] = True
            khung = [mep_toi(k, vung_banh) for k in khung_quay(id_, a, banhs, x["chuKy"], x.get("nan"))]
            im_tinh = khung[0]
            luu(im_tinh, ANH_XE / id_ / f"{h}.png")

            # --- Dựng rig khớp nối ---
            arr = im_tinh
            h_dim, w_dim = arr.shape[:2]
            ys_grid, xs_grid = np.mgrid[:h_dim, :w_dim]
            lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
            toi = (arr[..., 3] > 128) & (lum < 85)
            body_col = get_body_mask(id_, arr)

            # Xe "toaDoNguon": JOINTS, CHE, HAND đo trên ảnh nguồn, nhân hệ số cỡ f của hướng này
            fj = f if x.get("toaDoNguon") else 1.0
            wheels = [[round(cx * fj), round(cy * fj), round(rx * fj), round(ry * fj)] + list(cung)
                      for cx, cy, rx, ry, *cung in JOINTS[id_][h]]
            che_list = [[((x1 * fj, y1 * fj), (x2 * fj, y2 * fj), cr * fj) for (x1, y1), (x2, y2), cr in ds]
                        for ds in CHE.get(id_, {}).get(h, [])]
            tay_h = HAND.get(id_, {}).get(h)
            if tay_h is not None:
                tay_h = [round(tay_h[0] * fj), round(tay_h[1] * fj)]
            wheel_masks = []
            for n, (cx, cy, rx, ry, *cung) in enumerate(wheels):
                ellipse = ((xs_grid - cx) / rx) ** 2 + ((ys_grid - cy) / ry) ** 2 <= 1.0
                che_mask = np.zeros((h_dim, w_dim), bool)
                if cung:  # cung bị thân cùng màu lốp che: coi như thân
                    goc = np.degrees(np.arctan2(ys_grid - cy, xs_grid - cx))
                    che_mask |= ellipse & (goc >= cung[0]) & (goc <= cung[1])
                if n < len(che_list):
                    for (x1, y1), (x2, y2), cr in che_list[n]:
                        dvec = np.array([x2 - x1, y2 - y1], float)
                        tt = np.clip(((xs_grid - x1) * dvec[0] + (ys_grid - y1) * dvec[1]) / max(dvec @ dvec, 1e-6), 0, 1)
                        che_mask |= np.hypot(xs_grid - x1 - tt * dvec[0], ys_grid - y1 - tt * dvec[1]) <= cr
                loi = body_col | che_mask
                khong_banh = ndimage.binary_dilation(loi, iterations=2) | (toi & ndimage.binary_dilation(loi, iterations=5))
                la_banh = ellipse & (arr[..., 3] > 0) & ~khong_banh
                wheel_masks.append(la_banh)

            total_wheel_mask = np.zeros((h_dim, w_dim), bool)
            for m in wheel_masks:
                total_wheel_mask |= m

            frame_arr = arr.copy()
            frame_arr[total_wheel_mask, 3] = 0
            frame = Image.fromarray(frame_arr)
            luu(frame_arr, ANH_XE / id_ / f"{h}-than.png")

            wheel_info = []
            for n, (cx, cy, rx, ry, *_) in enumerate(wheels):
                full = np.zeros((2 * ry + 1, 2 * rx + 1, 4), np.uint8)
                src_a = np.zeros((2 * ry + 1, 2 * rx + 1), bool)
                y0, y1 = max(0, cy - ry), min(h_dim, cy + ry + 1)
                x0, x1 = max(0, cx - rx), min(w_dim, cx + rx + 1)
                off_y, off_x = y0 - (cy - ry), x0 - (cx - rx)
                src = arr[y0:y1, x0:x1]
                m_src = wheel_masks[n][y0:y1, x0:x1]
                full[off_y:off_y + src.shape[0], off_x:off_x + src.shape[1]] = src
                full[off_y:off_y + src.shape[0], off_x:off_x + src.shape[1], 3] *= m_src.astype(np.uint8)
                src_a[off_y:off_y + src.shape[0], off_x:off_x + src.shape[1]] = src[..., 3] > 0
                f_ys, f_xs = np.mgrid[:2 * ry + 1, :2 * rx + 1]
                rho = np.hypot((f_xs - rx) / rx, (f_ys - ry) / ry)
                inside = rho <= 1.0
                need = inside & (src_a | (rho > TIRE_RHO))
                crop = full.copy()
                filled = full[..., 3] > 0
                for sym_y, sym_x in ((f_ys, 2 * rx - f_xs), (2 * ry - f_ys, f_xs), (2 * ry - f_ys, 2 * rx - f_xs)) if id_ == "xe-dap" else ():
                    take = need & ~filled & filled[sym_y, sym_x]
                    crop[take] = crop[sym_y[take], sym_x[take]]
                    filled = filled | take

                bins = np.minimum((rho * 48).astype(int), 47)
                vis = full[..., 3] > 0
                gap = inside & ~src_a
                for bi in np.unique(bins[need & ~filled]):
                    for widen in range(0, 48):
                        ring = vis & (np.abs(bins - bi) <= widen)
                        if ring.any():
                            break
                    take = need & ~filled & (bins == bi)
                    so_gap = int((gap & (np.abs(bins - bi) <= widen)).sum())
                    crop[take, :3] = np.round(full[ring, :3].mean(0)).astype(np.uint8)
                    crop[take, 3] = max(1, int(round(255 * ring.sum() / (ring.sum() + so_gap))))

                disc_im = Image.fromarray(crop).resize((129, 129), Image.Resampling.LANCZOS)
                circle = Image.new("L", (129, 129))
                ImageDraw.Draw(circle).ellipse((0, 0, 128, 128), fill=255)
                disc_im.putalpha(ImageChops.multiply(disc_im.getchannel("A"), circle))
                disc_path = ANH_XE / id_ / f"{h}-banh{n}.png"
                disc_im.save(disc_path)
                wheel_info.append({
                    "file": f"vat-pham/anh/xe/{id_}/{h}-banh{n}.png",
                    "tam": [cx, cy],
                    "banKinh": [rx, ry]
                })

            neo, ngoi = nhan(d["neo"][h], f), nhan(d["ngoi"][h], f)
            front_path_str = None
            if id_ not in XE_HOI:
                mask = Image.new("L", (w_dim, h_dim))
                draw = ImageDraw.Draw(mask)
                if h == "trai":
                    draw.rectangle((0, 0, int(w_dim * 0.4), int(h_dim * 0.65)), fill=255)
                elif h == "xuong-trai":
                    draw.rectangle((0, 0, int(w_dim * 0.52), int(h_dim * 0.67)), fill=255)
                elif h == "xuong":
                    draw.rectangle((0, int(h_dim * 0.14), w_dim, int(h_dim * 0.62)), fill=255)
                elif h in ["len", "len-trai"]:
                    draw.rectangle((0, int(ngoi[1] + 45), w_dim, h_dim), fill=255)
                foreground = frame.copy()
                foreground.putalpha(ImageChops.multiply(frame.getchannel("A"), mask))
                foreground.save(ANH_XE / id_ / f"{h}-truoc.png")
                front_path_str = f"vat-pham/anh/xe/{id_}/{h}-truoc.png"

            # Ảnh thẻ (xuất từ hướng xuống-trai)
            if h == "xuong-trai":
                the, the_b = tao_the(Image.fromarray(im_tinh))
                the_dir = VAT_PHAM / "anh" / "the"
                the_b_dir = VAT_PHAM / "anh" / "the-bong"
                the_dir.mkdir(parents=True, exist_ok=True)
                the_b_dir.mkdir(parents=True, exist_ok=True)
                the.save(the_dir / f"{id_}.webp", "WEBP", quality=92, alpha_quality=100, method=4)
                the_b.save(the_b_dir / f"{id_}.webp", "WEBP", quality=92, alpha_quality=100, method=4)

            v = {
                "file": f"vat-pham/anh/xe/{id_}/{h}.png",
                "anh": [w_dim, h_dim],
                "o": [round(w_dim * SCALE[id_]), round(h_dim * SCALE[id_])],
                "neo": neo,
                "ngoi": ngoi,
                "tay": tay_h,
                "than": f"vat-pham/anh/xe/{id_}/{h}-than.png",
            }
            if front_path_str is not None:
                v["truoc"] = front_path_str
            v["banh"] = wheel_info
            huong[h] = v
            anh[(id_, h)] = (im_tinh, ti_le, neo, ngoi)

        cur = hien_tai.get(id_, {})
        def_val = THONG_TIN_TAY[id_]
        ten = cur.get("ten") if cur.get("ten") and cur.get("ten") != "VinFast VF 3" else def_val["ten"]
        gia = cur.get("gia", def_val["gia"])
        toc_do = cur.get("tocDo", def_val["tocDo"])
        mo_ta = cur.get("moTa", def_val["moTa"])

        entry = {
            "id": id_,
            "ten": ten,
            "gia": gia,
            "tocDo": toc_do,
            "moTa": mo_ta,
        }
        for k in ("hop", "nguoiLai"):  # tay sửa trong du-lieu.json; xe mới lấy từ THONG_TIN_TAY lần đầu
            if k in cur or k in def_val:
                entry[k] = cur.get(k, def_val.get(k))
        entry["mem"] = True
        entry["tiLeAnh"] = ti_le
        entry["anNguoi"] = id_ in XE_HOI
        entry["lat"] = dict(LAT)
        entry["huong"] = huong

        du[id_] = entry
        do_dac[id_] = d
    return du, anh, do_dac


def ghi_du_lieu(du: dict) -> None:
    """Thêm hoặc thay khoá "xe" ở cuối vat-pham/du-lieu.json (mỗi hướng một dòng), giữ nguyên chữ của các khoá khác."""
    p = VAT_PHAM / "du-lieu.json"
    s = p.read_text(encoding="utf-8")
    i = s.find(',\n  "xe": ')
    if i >= 0:
        s = s[:i] + "\n}\n"
    dong = []
    for x in du.values():
        huong = ",\n".join(f'      "{h}": {json.dumps(v, ensure_ascii=False)}' for h, v in x["huong"].items())
        dau = {k: v for k, v in x.items() if k != "huong"}
        dong.append("    " + json.dumps(dau, ensure_ascii=False)[:-1] + ', "huong": {\n' + huong + "\n    }}")
    s = s.rstrip().rstrip("}").rstrip() + ',\n  "xe": [\n' + ",\n".join(dong) + "\n  ]\n}\n"
    d = json.loads(s)
    assert list(d)[-1] == "xe" and len(d["xe"]) == len(du)
    p.write_text(s, encoding="utf-8")


# ---------- xe buýt mềm ----------

def banh_xe(a: np.ndarray) -> list[tuple[int, int, int]]:
    """Tâm (mâm xám) và bán kính (tới mép ngoài viền lốp, đo xuống tới nền) của hai bánh."""
    r, g, b = (a[..., i].astype(int) for i in range(3))
    L = 0.299 * r + 0.587 * g + 0.114 * b
    xam = (a[..., 3] > 250) & (abs(r - g) < 18) & (abs(g - b) < 18) & (L > 140)
    xam[: a.shape[0] * 2 // 3] = False
    lab, n = ndimage.label(xam)
    sz = ndimage.sum(xam, lab, range(1, n + 1))
    ra = []
    for k in np.argsort(-sz)[:2]:
        ys, xs = np.where(lab == k + 1)
        cx, cy = int(round(xs.mean())), int(round(ys.mean()))
        y = cy
        while y < a.shape[0] and a[y, cx, 3] > 20:
            y += 1
        ra.append((cx, cy, y - cy))
    return sorted(ra)


def xe_buyt() -> dict:
    a = cat_sat(tach_nen(nen_trang(NGUON / "xe-buyt-mem.webp")))
    h, w = a.shape[:2]
    ti_le = BUS_CAO * O_THE / h
    banh = banh_xe(a)
    luu(a, CHUYEN / "xe-buyt.png")
    cx, cy, rr = banh[0]
    yy, xx = np.mgrid[-rr:rr + 1, -rr:rr + 1]
    ap = np.pad(a, ((rr + 1, rr + 1), (rr + 1, rr + 1), (0, 0)))  # bánh có thể chạm đáy ảnh
    dia = ap[cy + 1:cy + 2 * rr + 2, cx + 1:cx + 2 * rr + 2].copy()
    ngoai = np.sqrt(xx ** 2 + yy ** 2) - rr
    dia[..., 3] = (dia[..., 3] * np.clip(0.5 - ngoai, 0, 1)).astype(np.uint8)  # cắt tròn mép mềm
    banh_im = Image.fromarray(dia)
    banh_im.save(CHUYEN / "xe-buyt-banh.png")
    # 4 khung: bánh quay 18 độ mỗi khung (mâm 5 bu lông lặp mỗi 72 độ), thân nhún 1 ô ở khung 2, 4
    nhun = max(1, round(O_THE / ti_le))
    khung = []
    for f in range(4):
        k = Image.new("RGBA", (w, h + nhun))
        k.alpha_composite(Image.fromarray(a), (0, nhun if f % 2 == 0 else 0))
        q = banh_im.rotate(-18 * f, resample=Image.BICUBIC)
        for bx, by, _ in banh:
            k.alpha_composite(q, (bx - rr, by + nhun - rr))  # bánh không nhún, đứng trên mặt đường
        khung.append(k)
    sheet = Image.new("RGBA", (w * 4, h + nhun))
    for i, k in enumerate(khung):
        sheet.alpha_composite(k, (i * w, 0))
    sheet.save(CHUYEN / "xe-buyt-khung.png")
    return {"mem": True, "tiLeAnh": round(ti_le, 5), "o": [round(w * ti_le / O_THE), BUS_CAO],
            "than": {"file": "gui/anh/chuyen-map/xe-buyt.png", "anh": [w, h]},
            "banh": {"file": "gui/anh/chuyen-map/xe-buyt-banh.png", "banKinh": rr,
                     "tam": [[bx, by] for bx, by, _ in banh], "quay": "theo chiều kim đồng hồ, góc = quãng đường / bán kính"},
            "khung": {"file": "gui/anh/chuyen-map/xe-buyt-khung.png", "co": [w, h + nhun], "so": 4, "fps": 10,
                      "ghiChu": "dùng khi không quay bánh bằng code; khung 2, 4 thân nhô lên nhun px ảnh"},
            "nhun": nhun, "neo": [w // 2, max(by + rr for _, by, rr in banh)],
            "ghiChu": "neo: đáy bánh giữa xe (px ảnh); vẽ thân rồi vẽ bánh xoay tại tâm; cỡ trên màn = px ảnh x tiLeAnh / (1672/960) x s"}


# ---------- nền chuyển map (cảnh: pixel) ----------

def nen_xa() -> dict:
    from perfect_pixel import get_perfect_pixel
    rgb = np.array(Image.open(NGUON / "nen-duong.webp").convert("RGB"))
    with contextlib.redirect_stdout(io.StringIO()):
        _, _, s = get_perfect_pixel(rgb, sample_method="majority", fix_square=False)
    s = ve_bang(np.asarray(s, np.uint8), cam=[1, 14])
    # cặp cột gần giống nhau nhất để lặp tròn; perfect_pixel lấy mẫu đa số hơi khác mỗi lần chạy nên chốt cố định
    a0, b0 = CAT_NEN_XA
    s = s[:, a0:b0]
    xam = (np.abs(s[..., 0].astype(int) - s[..., 2]) < 25).mean(1)
    day = int(np.argmax(xam > 0.8)) if (xam > 0.8).any() else s.shape[0]
    s = s[:day]  # bỏ dải đường AI, lớp gần vẽ đường riêng
    out = np.dstack([s, np.full(s.shape[:2], 255, np.uint8)])
    luu(out, CHUYEN / "nen-xa.png")
    return {"file": "gui/anh/chuyen-map/nen-xa.png", "w": out.shape[1], "h": out.shape[0], "lap": True,
            "tocDo": 30, "ghiChu": "pixel, 1 px = 1 ô; lớp xa (cảnh quê, phố xa thu nhỏ), trôi chậm"}


def nen_gan(w: int = 128) -> dict:
    """Lề cỏ 3 tông có túm cỏ, mép đường, đường nhựa có hạt, vạch giữa đứt; lặp tròn theo chu kỳ w."""
    co = [M("#98D83E"), M("#77C947"), M("#49A836")]
    nhua = [M("#878378"), M("#69675D"), M("#44473A")]
    trang = M("#F6F2E8")
    le = M("#CBB799")
    rng = np.random.default_rng(7)
    h_co, h_le, h_duong = 14, 3, 40
    H = h_co + h_le + h_duong
    a = np.zeros((H, w, 4), np.uint8)
    a[..., 3] = 255
    a[:h_co, :, :3] = co[1]
    a[:3, :, :3] = co[0]
    for x in range(0, w, 8):  # túm cỏ
        x0 = (x + rng.integers(0, 6)) % w
        for dx, hh in ((0, 3), (1, 5), (2, 3)):
            for y in range(hh):
                a[h_co - 1 - y, (x0 + dx) % w, :3] = co[2] if y < 2 else co[1]
    for x in rng.choice(w, 6, replace=False):  # hoa nhỏ
        a[4 + rng.integers(0, 5), x, :3] = trang
    a[h_co:h_co + h_le, :, :3] = le
    a[h_co + h_le - 1, :, :3] = nhua[2]
    y0 = h_co + h_le
    a[y0:, :, :3] = nhua[1]
    a[y0:y0 + 2, :, :3] = nhua[2]
    for _ in range(w * h_duong // 18):  # hạt đá
        x, y = rng.integers(0, w), rng.integers(y0 + 2, H)
        a[y, x, :3] = nhua[0] if rng.random() < 0.6 else nhua[2]
    vy = y0 + h_duong // 2 - 1
    for x in range(w):
        if (x // 16) % 2 == 0:
            a[vy:vy + 2, x, :3] = trang
    luu(a, CHUYEN / "nen-gan.png")
    return {"file": "gui/anh/chuyen-map/nen-gan.png", "w": w, "h": H, "lap": True, "tocDo": 120,
            "matDuong": y0 + h_duong // 2 + 8,
            "ghiChu": "pixel, 1 px = 1 ô; lớp gần (lề cỏ, đường), trôi nhanh; matDuong: hàng ô đặt đáy bánh xe buýt"}


# ---------- ảnh duyệt ----------

NGUOI = {"xuong": "nam-xuong", "trai": "nam-trai", "len": "nam-len"}


def nguoi(h: str, s: int) -> Image.Image:
    goc = "xuong" if h.startswith("xuong") else ("len" if h.startswith("len") else "trai")
    im = Image.open(NHAN_VAT / "nguon" / "goc" / f"{NGUOI[goc]}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    im = thu(im, 57 * s / im.height)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if h.endswith("phai") else im


def ghep_xe(id_: str, h: str, du: dict) -> tuple[Image.Image, list[float], list[float], list[float] | None, list[list[float]]]:
    goc = LAT.get(h, h)
    v = du[id_]["huong"][goc]
    w, h_img = v["anh"]
    neo, ngoi = list(v["neo"]), list(v["ngoi"])
    tay = list(v["tay"]) if v.get("tay") is not None else None

    # Ghép các lớp: đĩa bánh + thân rỗng + lớp che trước
    frame = Image.open(GOC / v["than"]).convert("RGBA")
    comp = Image.new("RGBA", (w, h_img), (0, 0, 0, 0))
    wheels_data = []
    for b in v["banh"]:
        cx, cy = b["tam"]
        rx, ry = b["banKinh"]
        disc = Image.open(GOC / b["file"]).convert("RGBA")
        scaled = disc.resize((2 * rx + 1, 2 * ry + 1), resample=Image.Resampling.BICUBIC)
        emask = Image.new("L", scaled.size)
        ImageDraw.Draw(emask).ellipse((0, 0, 2 * rx, 2 * ry), fill=255)
        scaled.putalpha(ImageChops.multiply(scaled.getchannel("A"), emask))
        comp.alpha_composite(scaled, (cx - rx, cy - ry))
        wheels_data.append([cx, cy, rx, ry])
    comp.alpha_composite(frame)
    if "truoc" in v:
        front = Image.open(GOC / v["truoc"]).convert("RGBA")
        comp.alpha_composite(front)

    if h in LAT:
        comp = comp.transpose(Image.FLIP_LEFT_RIGHT)
        neo = [w - neo[0], neo[1]]
        ngoi = [w - ngoi[0], ngoi[1]]
        if tay is not None:
            tay = [w - tay[0], tay[1]]
        wheels_data = [[w - cx, cy, rx, ry] for cx, cy, rx, ry in wheels_data]
    return comp, neo, ngoi, tay, wheels_data


def khoi(du: dict, s: int, dau: bool, nen: Image.Image, font) -> Image.Image:
    """Mỗi xe một hàng x 8 cột hướng, mỗi ô: người mềm đứng cạnh xe ghép đủ lớp, chân người và neo xe cùng hàng."""
    PAD = 6 * s
    hang = []
    ids = list(XE.keys())
    luoi = {}
    for id_ in ids:
        f = SCALE[id_] * s
        hang_xe = []
        for h in HUONG_8:
            comp, neo, ngoi, tay, wheels = ghep_xe(id_, h, du)
            w_scaled, h_scaled = max(1, round(comp.width * f)), max(1, round(comp.height * f))
            im_scaled = comp.resize((w_scaled, h_scaled), Image.Resampling.LANCZOS)
            ng = nguoi(h, s)
            neo_s = [neo[0] * f, neo[1] * f]
            ngoi_s = [ngoi[0] * f, ngoi[1] * f]
            tay_s = [tay[0] * f, tay[1] * f] if tay is not None else None
            wheels_s = [[cx * f, cy * f, rx * f, ry * f] for cx, cy, rx, ry in wheels]
            hang_xe.append((h, im_scaled, neo_s, ngoi_s, tay_s, wheels_s, ng, comp.width, comp.height))
        luoi[id_] = hang_xe

    rong = [max(luoi[id_][c][6].width + luoi[id_][c][1].width + 3 * PAD for id_ in ids) for c in range(len(HUONG_8))]
    W = sum(rong) + PAD

    for id_ in ids:
        o = luoi[id_]
        cao = max(max(neo[1] for _, _, neo, _, _, _, _, _, _ in o), max(n.height for *_, n, _, _ in o)) + PAD
        duoi = max(im.height - neo[1] for _, im, neo, _, _, _, _, _, _ in o)
        Hh = round(cao + duoi) + PAD + 10 * s
        c = Image.new("RGBA", (W, Hh))
        for x in range(0, W, nen.width):
            for y in range(0, Hh, nen.height):
                c.alpha_composite(nen, (x, y))
        d = ImageDraw.Draw(c)
        nen_y = 10 * s + cao
        x0 = PAD
        for (h, im, neo, ngoi, tay, wheels, n, orig_w, orig_h), rc in zip(o, rong):
            c.alpha_composite(n, (x0, round(nen_y - n.height)))
            x = x0 + n.width + PAD
            c.alpha_composite(im, (x, round(nen_y - neo[1])))

            v = du[id_]["huong"][LAT.get(h, h)]
            d.text((x0, 2 * s), f"{id_} {h} {v['o'][0]}x{v['o'][1]} ô", font=font, fill=(42, 26, 20))

            if dau:
                # Đánh dấu neo xanh lá, ngoi đỏ, tay xanh dương
                for (px, py), mau in [(neo, (40, 160, 50)), (ngoi, (230, 40, 40))]:
                    X, Y = x + px, nen_y - neo[1] + py
                    for mau_ve, day in (((255, 255, 255), s + 2), (mau, s)):
                        d.ellipse([(X - 3 * s, Y - 3 * s), (X + 3 * s, Y + 3 * s)], outline=mau_ve, width=day)
                        d.line([(X - 5 * s, Y), (X + 5 * s, Y)], fill=mau_ve, width=day)
                        d.line([(X, Y - 5 * s), (X, Y + 5 * s)], fill=mau_ve, width=day)

                if tay is not None:
                    px, py = tay
                    X, Y = x + px, nen_y - neo[1] + py
                    for mau_ve, day in (((255, 255, 255), s + 2), ((30, 90, 230), s)):
                        d.ellipse([(X - 3 * s, Y - 3 * s), (X + 3 * s, Y + 3 * s)], outline=mau_ve, width=day)
                        d.line([(X - 5 * s, Y), (X + 5 * s, Y)], fill=mau_ve, width=day)
                        d.line([(X, Y - 5 * s), (X, Y + 5 * s)], fill=mau_ve, width=day)

                # Vẽ elip bánh xe
                for (cx, cy, rx, ry) in wheels:
                    X, Y = x + cx, nen_y - neo[1] + cy
                    for mau_ve, day in (((255, 255, 255), max(1, s // 2 + 1)), ((220, 150, 20), max(1, s // 2))):
                        d.ellipse([(X - rx, Y - ry), (X + rx, Y + ry)], outline=mau_ve, width=day)
                    d.ellipse([(X - 1.5 * s, Y - 1.5 * s), (X + 1.5 * s, Y + 1.5 * s)], fill=(220, 150, 20))

            x0 += rc
        hang.append(c)

    out = Image.new("RGBA", (W, sum(c.height for c in hang)), (246, 231, 200, 255))
    y = 0
    for c in hang:
        out.alpha_composite(c, (0, y))
        y += c.height
    return out


def xem(du: dict) -> Path:
    """Ảnh duyệt xe-8-huong.png:
    - Trên: bảng s = 2 (cỡ duyệt thật trong game), mỗi xe x 8 hướng cạnh người mềm, ghép đủ lớp (than + banh + truoc).
    - Dưới: bảng s = 4 (phóng to) có dấu neo (xanh lá), ngoi (đỏ), tay (xanh dương) và các elip bánh xe.
    """
    map_anh = Image.open(MAP / "ben-ong-ba" / "xem" / "map-toan-canh.png").convert("RGBA")
    o = map_anh.crop((880, 440, 1000, 470))
    try:
        font2 = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 12)
        font4 = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 24)
    except OSError:
        font2 = ImageFont.load_default()
        font4 = font2

    nen2 = o.resize((o.width * 2, o.height * 2), Image.NEAREST)
    nen4 = o.resize((o.width * 4, o.height * 4), Image.NEAREST)
    b2 = khoi(du, 2, False, nen2, font2)
    b4 = khoi(du, 4, True, nen4, font4)

    GAP = 24
    W = max(b2.width, b4.width)
    H = b2.height + GAP + b4.height
    out = Image.new("RGBA", (W, H), (246, 231, 200, 255))
    out.alpha_composite(b2, (0, 0))
    out.alpha_composite(b4, (0, b2.height + GAP))

    XEM.mkdir(parents=True, exist_ok=True)
    p = XEM / "xe-8-huong.png"
    out.convert("RGB").save(p, optimize=True)
    return p


def main() -> None:
    t0 = time.time()
    du, anh, do_dac = dung_xe()
    ghi_du_lieu(du)
    for f in CHUYEN.glob("xe-buyt*.png"):
        f.unlink()
    bus = xe_buyt()
    xa = nen_xa()
    gan = nen_gan()
    (CHUYEN / "chuyen-map.json").write_text(json.dumps(
        {"ghiChu": "Màn chuyển map. Lớp xa, lớp gần là cảnh pixel (1 px = 1 ô, phóng nguyên lần s), cuộn sang trái và"
                   " lặp, tocDo tính bằng ô/giây. Xe buýt là diễn viên mềm: vẽ thân ở độ phân giải thật (px ảnh x tiLeAnh"
                   " = px thế giới), đáy bánh (neo) đặt tại hàng matDuong của lớp gần; bánh quay bằng code từ"
                   " xe-buyt-banh.png tại các tâm, hoặc dùng 4 khung xe-buyt-khung.png.",
         "xeBuyt": bus, "nenXa": xa, "nenGan": gan}, ensure_ascii=False, indent=1), encoding="utf-8")
    p = xem(du)
    for id_, x in du.items():
        d = do_dac[id_]
        print(f"{id_}: ten '{x['ten']}', gia {x['gia']}, tocDo {x['tocDo']}, tiLeAnh {x['tiLeAnh']}, anNguoi {x['anNguoi']}")
        for h, v in x["huong"].items():
            ty = " ".join(f"{t} {r:.3f}" for t, r in d["tiSo"][h].items())
            print(f"  {h:11s} {v['o'][0]:3d}x{v['o'][1]:3d} ô  heSo {d['heSo'][h]:.3f} ({ty})  neo {v['neo']}  ngoi {v['ngoi']}"
                  f"  tay {v['tay']}  banh {len(v['banh'])}")
    dt = time.time() - t0
    print(f"Hoàn thành trong {dt:.2f}s; xe buýt {bus['o']} ô; ảnh duyệt {p.relative_to(GOC)}")

if __name__ == "__main__":
    main()
