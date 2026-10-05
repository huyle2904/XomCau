"""Dựng 3 map nhà riêng (tai-lieu/thiet-ke/thiet-ke-game.md mục 7.1): nhà lá, nhà gạch, nhà lầu.

Mỗi nhà là một phòng nhìn chéo từ trên xuống như map ngoài (lưới ô, 1 ô = 1 px, bảng màu chung): tường sau thấy mặt trước
(cửa sổ nhìn ra vườn), đầu tường hai bên và tường trước là dải gờ, cửa ra ở giữa tường trước, sàn vẽ thẳng trên lưới bằng
code (ván gỗ, gạch bông, gỗ ghép), vệt nắng qua cửa sổ, bóng chân tường. Cửa sổ và cầu thang là ảnh GPT Image 2
(cong-cu/nguon/nha-cua-so.webp, tham chiếu ben-ong-ba/xem/map-toan-canh.png và vật thư viện) bắt lưới đều rồi dán vào nền.

Ra (mỗi nhà, map/nha-cap-<n>/): nha-cap-<n>.json (định dạng map lưới ô, map/README.md mục 6, thêm khoá `nha` cho chỗ đặt nội
thất), vat.json (rỗng: nội thất do game đặt từ vat-pham/du-lieu.json `noiThat`), nen/nen-<cột>-<hàng>.png,
xem/map-toan-canh.png (x1), xem/map-va-cham.png (soi dữ liệu), xem/nha-mau-x2.png (bày thử nội thất và người làm thước).

Chạy: python dung_nha.py  (vài giây; cần vat-pham/anh/noi-that/ đã dựng cho ảnh bày thử)
"""
import json

import cv2
import numpy as np
from PIL import Image, ImageDraw

from chung import MAP, NGUON, M
from nen_chung import cat_manh, da_giac
from tach_vat import bat_luoi_deu, cac_vat, co_nen_trang

HAT = 20261004
VIEN = "#3F2E2B"

# Cửa sổ, cầu thang trong nha-cua-so.webp: tên -> (số thứ tự vật, rộng ô)
DO_TUONG = {"cua-so-tre": (0, 52), "cua-so-chop": (1, 80), "cua-so-vom": (2, 78), "cau-thang": (3, 104)}

# Hình học chung (ô): gờ tường trên, hai bên, tường trước; cửa ra ở giữa tường trước
NHA = {
    1: dict(id="nha-cap-1", ten="Nhà lá", w=480, h=320, tuong=96, go_tren=8, go_ben=12, go_duoi=16, cua=72,
            san="van", vach="phen", go="go", cua_so=[("cua-so-tre", 136), ("cua-so-tre", 344)]),
    2: dict(id="nha-cap-2", ten="Nhà gạch", w=640, h=400, tuong=104, go_tren=8, go_ben=14, go_duoi=18, cua=80,
            san="gach-bong", vach="voi", go="voi", cua_so=[("cua-so-chop", 168), ("cua-so-chop", 472)]),
    3: dict(id="nha-cap-3", ten="Nhà lầu", w=800, h=480, tuong=120, go_tren=8, go_ben=16, go_duoi=20, cua=88,
            san="go-ghep", vach="son", go="son", cua_so=[("cua-so-vom", 180), ("cua-so-vom", 420)],
            cau_thang=(660, 0)),
}

# Bậc màu cho vệt nắng (sáng hơn một bậc) và bóng (tối hơn một bậc), chỉ trong bảng chung
SANG = {"#F1B274": "#F9D78A", "#E5A14D": "#F1B274", "#C68236": "#E5A14D", "#A66E3C": "#C68236",
        "#EADBBD": "#F6F2E8", "#D9774E": "#EE9A6A", "#C4623D": "#D9774E", "#CBB799": "#EADBBD", "#A84F33": "#C4623D",
        "#F0C254": "#F9D78A", "#B49871": "#CBB799"}
TOI = {"#F9D78A": "#F1B274", "#F1B274": "#E5A14D", "#E5A14D": "#C68236", "#C68236": "#A66E3C", "#A66E3C": "#804F2B",
       "#EADBBD": "#CBB799", "#F6F2E8": "#EADBBD", "#D9774E": "#C4623D", "#C4623D": "#A84F33", "#CBB799": "#B49871",
       "#A84F33": "#804F2B", "#EE9A6A": "#D9774E", "#F0C254": "#E7AC1F", "#25986D": "#17773E", "#B49871": "#A66E3C"}


def hx(c):
    return "#%02X%02X%02X" % tuple(int(v) for v in c[:3])


class Phong:
    def __init__(s, n):
        s.n, s.c = n, NHA[n]
        c = s.c
        s.W, s.H = c["w"], c["h"]
        s.rgb = np.zeros((s.H, s.W, 3), np.uint8)
        s.r = np.random.default_rng(HAT + n)
        s.y_tuong = c["go_tren"]                     # đỉnh mặt tường sau
        s.y_san = c["go_tren"] + c["tuong"]          # mép sau của sàn (chân tường)
        s.y_truoc = s.H - c["go_duoi"]               # mép tường trước
        s.x0, s.x1 = c["go_ben"], s.W - c["go_ben"]  # mép trong hai tường bên
        s.cua = (s.W // 2 - c["cua"] // 2, s.W // 2 + c["cua"] // 2)

    def hcn(s, x0, y0, x1, y1, mau):
        s.rgb[max(0, y0):y1, max(0, x0):x1] = M(mau)

    def diem(s, x, y, mau):
        if 0 <= x < s.W and 0 <= y < s.H:
            s.rgb[y, x] = M(mau)

    # ------------------------------------------------------------ sàn
    def san_van(s):
        """Ván gỗ sáng nằm ngang: hàng ván cao 8 ô cộng khe 1 ô, ván dài 40-110 ô so le, hai tông ván, vân gỗ, đinh đầu ván."""
        y = s.y_san
        hang = 0
        while y < s.y_truoc:
            x = -int(s.r.integers(0, 60))
            while x < s.W:
                dai = int(s.r.integers(40, 111))
                mau, van = (("#F1B274", "#E5A14D") if s.r.random() < 0.62 else ("#E5A14D", "#C68236"))
                s.hcn(x, y, x + dai, y + 8, mau)
                s.hcn(x, y, x + dai, y + 1, SANG[mau])                 # mép trên bắt sáng
                for _ in range(int(dai / 22)):                           # vân gỗ
                    vx, vy, vl = x + int(s.r.integers(3, max(4, dai - 12))), y + int(s.r.integers(2, 7)), int(s.r.integers(5, 12))
                    s.hcn(vx, vy, vx + vl, vy + 1, van)
                s.hcn(x + dai - 1, y, x + dai, y + 8, "#C68236")          # đầu ván
                for dx in (2, dai - 4):
                    s.diem(x + dx, y + 2, "#A66E3C")
                    s.diem(x + dx, y + 6, "#A66E3C")
                x += dai
            s.hcn(0, y + 8, s.W, y + 9, "#C68236")                       # khe ván
            y += 9
            hang += 1

    def san_gach_bong(s):
        """Gạch bông 28x28 ô (gồm mạch 1 ô) lát xen kẽ hai kiểu như nhà phố cũ: viên hoa (bông bốn cánh đỏ gạch viền sẫm, nhuỵ
        vàng, bốn lá xanh ngọc trên đường chéo) và viên trơn kem có khung chỉ be; mạch vữa be."""
        T = 28
        n = T - 1
        c = (n - 1) / 2
        hoa = np.full((n, n), "#EADBBD", object)
        tron = np.full((n, n), "#EADBBD", object)
        for y in range(n):
            for x in range(n):
                dx, dy = x - c, y - c
                r = np.hypot(dx, dy)
                canh = min(((dx / 3.4) ** 2 + ((abs(dy) - 6) / 5.2) ** 2), (((abs(dx) - 6) / 5.2) ** 2 + (dy / 3.4) ** 2))
                if r < 2.3:
                    hoa[y, x] = "#F0C254"
                elif canh < 0.55:
                    hoa[y, x] = "#D9774E"
                elif canh < 1.0:
                    hoa[y, x] = "#C4623D"
                elif abs(abs(dx) - 7.5) < 1.6 and abs(abs(dy) - 7.5) < 1.6:
                    hoa[y, x] = "#25986D"
                if x in (3, n - 4) and 3 <= y <= n - 4 or y in (3, n - 4) and 3 <= x <= n - 4:
                    tron[y, x] = "#CBB799"
        for y in range(s.y_san, s.y_truoc):
            ty, by = (y - s.y_san) % T, (y - s.y_san) // T
            for x in range(s.W):
                lx = x - s.W // 2 + T // 2
                tx, bx = lx % T, lx // T
                if tx == n or ty == n:
                    s.rgb[y, x] = M("#CBB799")
                else:
                    s.rgb[y, x] = M((hoa if (bx + by) % 2 == 0 else tron)[ty, tx])

    def san_go_ghep(s):
        """Gỗ ghép ô cờ 18x18: mỗi ô ba thanh 6 ô, ô kề đổi hướng thanh (ngang, dọc); mỗi thanh một tông, mép trên sáng, mép
        dưới tối một bậc; mạch giữa các ô nâu gỗ."""
        T, B = 18, 6
        for y in range(s.y_san, s.y_truoc):
            ty, by = (y - s.y_san) % T, (y - s.y_san) // T
            for x in range(s.W):
                tx, bx = x % T, x // T
                ngang = (bx + by) % 2 == 0
                k = ty if ngang else tx          # vị trí trong bề ngang ba thanh
                thanh = k // B
                mau = "#F1B274" if (thanh + bx * 3 + by * 5) % 3 else "#E5A14D"
                if (ty if ngang else tx) == T - 1 or (tx if ngang else ty) == T - 1:
                    mau = "#C68236"
                elif k % B == 0:
                    mau = SANG[mau]
                elif k % B == B - 1:
                    mau = TOI[mau]
                s.rgb[y, x] = M(mau)

    # ------------------------------------------------------------ tường sau
    def vach_phen(s):
        """Vách phên tre đan nong mốt giữa các cột tre; xà gỗ trên, rèm lá mái rủ xuống, ngạch gỗ chân vách."""
        y0, y1 = s.y_tuong, s.y_san
        B = 6
        for y in range(y0, y1):
            for x in range(s.W):
                bx, by = x // B, (y - y0) // B
                ix, iy = x % B, (y - y0) % B
                if (bx + by) % 2 == 0:   # nan ngang
                    mau = "#F9D78A" if iy == 0 else ("#E7AC1F" if iy == B - 1 else "#F0BE59")
                else:                    # nan dọc
                    mau = "#F9D78A" if ix == 0 else ("#E7AC1F" if ix == B - 1 else "#F0BE59")
                s.rgb[y, x] = M(mau)
        # xà trên và rèm lá mái
        s.hcn(0, y0, s.W, y0 + 7, "#804F2B")
        s.hcn(0, y0, s.W, y0 + 1, "#A66E3C")
        s.hcn(0, y0 + 6, s.W, y0 + 7, "#603820")
        x = 0
        while x < s.W:
            dai = int(s.r.integers(3, 9))
            mau = ["#F0BE59", "#E7AC1F", "#C68236"][int(s.r.integers(0, 3))]
            s.hcn(x, y0 + 7, x + 1, y0 + 7 + dai, mau)
            s.diem(x, y0 + 7 + dai, "#A66E3C")
            x += 1
        # cột tre
        for cx in (s.x0 + 2, s.W // 2 - 4, s.x1 - 10):
            s.cot_tre(cx, y0 + 7, y1)
        # ngạch gỗ chân vách
        s.hcn(0, y1 - 6, s.W, y1, "#A66E3C")
        s.hcn(0, y1 - 6, s.W, y1 - 5, "#C68236")
        s.hcn(0, y1 - 1, s.W, y1, "#804F2B")

    def cot_tre(s, x, y0, y1):
        for y in range(y0, y1):
            for dx, mau in enumerate([VIEN, "#E5A14D", "#F0BE59", "#F0BE59", "#E5A14D", "#C68236", "#C68236", VIEN]):
                s.diem(x + dx, y, mau)
        for y in range(y0 + 14, y1 - 6, 22):  # mắt tre
            for dx in range(1, 7):
                s.diem(x + dx, y, "#A66E3C")
                s.diem(x + dx, y + 1, "#F9D78A")

    def vach_voi(s):
        """Tường quét vôi vàng: phào kem trên, vệt vôi nhạt thưa, chân tường sơn đậm có nẹp gỗ."""
        y0, y1 = s.y_tuong, s.y_san
        s.hcn(0, y0, s.W, y1, "#F9D78A")
        for _ in range(s.W * (y1 - y0) // 90):
            x, y, l = int(s.r.integers(0, s.W)), int(s.r.integers(y0 + 10, y1 - 30)), int(s.r.integers(3, 8))
            s.hcn(x, y, x + 1, y + l, "#F0C254")
        # phào trên
        s.hcn(0, y0, s.W, y0 + 8, "#F6F2E8")
        s.hcn(0, y0 + 6, s.W, y0 + 8, "#EADBBD")
        s.hcn(0, y0 + 8, s.W, y0 + 10, "#F0C254")
        # chân tường
        cao = 30
        s.hcn(0, y1 - cao, s.W, y1, "#F0C254")
        for x in range(0, s.W, 3):
            if s.r.random() < 0.25:
                s.hcn(x, y1 - cao + 3, x + 1, y1 - 3, "#E7AC1F")
        s.hcn(0, y1 - cao - 3, s.W, y1 - cao, "#A66E3C")
        s.hcn(0, y1 - cao - 3, s.W, y1 - cao - 2, "#C68236")
        s.hcn(0, y1 - cao, s.W, y1 - cao + 1, "#E7AC1F")
        s.hcn(0, y1 - 4, s.W, y1, "#C68236")
        s.hcn(0, y1 - 1, s.W, y1, "#A66E3C")

    def vach_son(s):
        """Tường sơn kem, ốp gỗ chân tường kiểu ô pa-nô, phào trắng trên."""
        y0, y1 = s.y_tuong, s.y_san
        s.hcn(0, y0, s.W, y1, "#F6F2E8")
        for x in range(0, s.W, 2):      # sọc giấy dán tường rất nhạt
            if (x // 2) % 6 == 0:
                s.hcn(x, y0 + 10, x + 1, y1, "#EADBBD")
        s.hcn(0, y0, s.W, y0 + 8, "#F6F2E8")
        s.hcn(0, y0 + 5, s.W, y0 + 8, "#D7D5D4")
        s.hcn(0, y0 + 8, s.W, y0 + 9, "#CBB799")
        cao = 40
        ya = y1 - cao
        s.hcn(0, ya, s.W, y1, "#C68236")
        s.hcn(0, ya, s.W, ya + 3, "#A66E3C")
        s.hcn(0, ya, s.W, ya + 1, "#E5A14D")
        for px in range(-20, s.W, 56):  # ô pa-nô
            x0, x1 = px + 6, px + 50
            s.hcn(x0, ya + 8, x1, y1 - 8, "#A66E3C")
            s.hcn(x0 + 1, ya + 9, x1 - 1, y1 - 9, "#C68236")
            s.hcn(x0 + 1, ya + 9, x1 - 1, ya + 10, "#E5A14D")
        s.hcn(0, y1 - 5, s.W, y1, "#804F2B")
        s.hcn(0, y1 - 5, s.W, y1 - 4, "#A66E3C")

    # ------------------------------------------------------------ gờ tường, cửa ra
    def go_tuong(s):
        c = s.c
        mat, sang, toi = {"go": ("#804F2B", "#A66E3C", "#603820"), "voi": ("#EADBBD", "#F6F2E8", "#CBB799"),
                          "son": ("#F6F2E8", "#FFFFFF", "#D7D5D4")}[c["go"]]
        if c["go"] == "son":
            sang = "#F6F2E8"
            mat = "#EADBBD"
        # gờ trên (đầu tường sau)
        s.hcn(0, 0, s.W, s.y_tuong, mat)
        s.hcn(0, 0, s.W, 2, sang)
        s.hcn(0, s.y_tuong - 1, s.W, s.y_tuong, VIEN)
        # hai bên
        for x0, x1 in ((0, s.x0), (s.x1, s.W)):
            s.hcn(x0, 0, x1, s.H, mat)
            s.hcn(x0 + 2, 0, x0 + 4, s.H, sang)
        s.hcn(s.x0 - 1, s.y_tuong, s.x0, s.H, VIEN)
        s.hcn(s.x1, s.y_tuong, s.x1 + 1, s.H, VIEN)
        # tường trước (dải gờ dưới) chừa cửa
        a, b = s.cua
        for x0, x1 in ((s.x0 - 1, a), (b, s.x1 + 1)):
            s.hcn(x0, s.y_truoc, x1, s.H, mat)
            s.hcn(x0, s.y_truoc, x1, s.y_truoc + 1, VIEN)
            s.hcn(x0, s.y_truoc + 1, x1, s.y_truoc + 3, sang)
            s.hcn(x0, s.H - 3, x1, s.H, toi)
        # góc gờ bên nối gờ dưới
        s.hcn(0, s.y_truoc + 1, s.x0, s.y_truoc + 3, sang)
        s.hcn(s.x1, s.y_truoc + 1, s.W, s.y_truoc + 3, sang)
        # má cửa: hai trụ gỗ đứng hai bên lối ra
        for x in (a - 6, b):
            s.hcn(x, s.y_truoc - 4, x + 6, s.H, toi)
            s.hcn(x + 1, s.y_truoc - 4, x + 5, s.H, mat)
            s.hcn(x + 1, s.y_truoc - 4, x + 5, s.y_truoc - 3, sang)
            s.hcn(x, s.y_truoc - 5, x + 6, s.y_truoc - 4, VIEN)
            s.hcn(x - 1, s.y_truoc - 4, x, s.H, VIEN)
            s.hcn(x + 6, s.y_truoc - 4, x + 7, s.H, VIEN)
        # ngạch cửa và sân ngoài cửa
        s.hcn(a, s.y_truoc, b, s.y_truoc + 4, "#A66E3C")
        s.hcn(a, s.y_truoc, b, s.y_truoc + 1, "#C68236")
        s.hcn(a, s.y_truoc + 4, b, s.y_truoc + 5, "#804F2B")
        ngoai = {1: ("#E5A14D", "#C68236"), 2: ("#D9774E", "#C4623D"), 3: ("#D7D5D4", "#A1A09B")}[s.n]
        s.hcn(a, s.y_truoc + 5, b, s.H, ngoai[0])
        for _ in range((b - a) * (s.H - s.y_truoc) // 30):
            s.diem(int(s.r.integers(a, b)), int(s.r.integers(s.y_truoc + 6, s.H)), ngoai[1])

    # ------------------------------------------------------------ đồ trên tường
    def dan(s, sp, x, y):
        """Dán ảnh RGBA (alpha cứng) vào nền, góc trên trái (x, y)."""
        h, w = sp.shape[:2]
        o = sp[..., 3] > 0
        s.rgb[y:y + h, x:x + w][o] = sp[..., :3][o]

    def cua_so(s, do):
        """Cửa sổ ở tường sau, đáy cửa cao hơn chân tường; trả hộp các cửa [x, y, w, h]."""
        hop = []
        for ten, cx in s.c["cua_so"]:
            sp = do[ten]
            h, w = sp.shape[:2]
            x = cx - w // 2
            y = s.y_tuong + max(12, (s.c["tuong"] - h) // 2 - 4)
            s.dan(sp, x, y)
            hop.append((ten, x, y, w, h))
        return hop

    # ------------------------------------------------------------ nắng, bóng
    def doi_mau(s, mask, bang):
        ys, xs = np.where(mask)
        for y, x in zip(ys, xs):
            k = hx(s.rgb[y, x])
            if k in bang:
                s.rgb[y, x] = M(bang[k])

    def nang(s, hop):
        """Vệt nắng qua mỗi cửa sổ: hình bình hành sáng một bậc trên sàn, lệch sang phải (nắng chiều từ trái trên)."""
        yy, xx = np.mgrid[0:s.H, 0:s.W]
        m = np.zeros((s.H, s.W), bool)
        for ten, x, y, w, h in hop:
            if ten == "cau-thang":
                continue
            dai = min(110, (s.y_truoc - s.y_san) * 2 // 3)
            lech = 0.55
            t = yy - s.y_san - 6
            m |= (t >= 0) & (t < dai) & (xx >= x + 6 + t * lech) & (xx < x + w - 6 + t * lech)
            # song cửa: dải tối mảnh trong vệt (cửa tre, cửa chớp có chấn song)
        m &= (yy < s.y_truoc - 2) & (xx > s.x0 + 2) & (xx < s.x1 - 2)
        s.doi_mau(m, SANG)

    def bong_chan_tuong(s):
        yy, xx = np.mgrid[0:s.H, 0:s.W]
        m = (yy >= s.y_san) & (yy < s.y_san + 3) & (xx >= s.x0) & (xx < s.x1)
        m |= (yy >= s.y_san) & (yy < s.y_truoc) & (((xx >= s.x0) & (xx < s.x0 + 3)) | ((xx >= s.x1 - 3) & (xx < s.x1)))
        m |= (yy >= s.y_truoc - 2) & (yy < s.y_truoc) & (xx >= s.x0) & (xx < s.x1) & ~((xx >= s.cua[0]) & (xx < s.cua[1]))
        s.doi_mau(m, TOI)

    # ------------------------------------------------------------ dựng
    def dung(s, do):
        c = s.c
        {"van": s.san_van, "gach-bong": s.san_gach_bong, "go-ghep": s.san_go_ghep}[c["san"]]()
        {"phen": s.vach_phen, "voi": s.vach_voi, "son": s.vach_son}[c["vach"]]()
        hop = s.cua_so(do)
        s.bong_chan_tuong()
        s.nang(hop)
        s.cam = []
        if "cau_thang" in c:
            sp = do["cau-thang"]
            h, w = sp.shape[:2]
            x = c["cau_thang"][0]
            y = s.y_san + 34 - h
            s.dan(sp, x, y)
            s.cam.append([x, s.y_san, w, 34])
        s.go_tuong()
        return hop


def doc_do_tuong():
    im = np.array(Image.open(NGUON / "nha-cua-so.webp").convert("RGBA"))
    hop, dac = cac_vat(im, nen_trang=co_nen_trang(im))
    do = {}
    for ten, (so, rong) in DO_TUONG.items():
        cv2.setRNGSeed(HAT)
        b = hop[so]
        do[ten] = bat_luoi_deu(im, dac, b, (b[2] - b[0]) / rong, cam=["#B253D6", "#AB3C82"])
    return do


def du_lieu(p, hop):
    """JSON map: vùng đi được là sàn (cách gờ bên 8 ô, tường trước 2 ô) cộng lối cửa, trừ chỗ cấm (cầu thang)."""
    c = p.c
    di = np.zeros((p.H, p.W), np.uint8)
    di[p.y_san + 2:p.y_truoc - 1, p.x0 + 8:p.x1 - 8] = 1
    di[p.y_truoc - 2:p.H, p.cua[0]:p.cua[1]] = 1
    for x, y, w, h in p.cam:
        di[y:y + h, x:x + w] = 0
    a, b = p.cua
    cua_vung = [a, p.H - 10, b - a, 10]
    spawn = {"x": p.W // 2, "y": p.y_truoc - 18, "huong": "len"}
    tuong_treo = []
    x = p.x0 + 4
    for ten, wx, wy, ww, wh in sorted(hop, key=lambda t: t[1]):
        if wx - 4 - x >= 16:
            tuong_treo.append([x, p.y_tuong + 14, wx - 4 - x, c["tuong"] - 14 - 8])
        x = wx + ww + 4
    if p.x1 - 4 - x >= 16:
        tuong_treo.append([x, p.y_tuong + 14, p.x1 - 4 - x, c["tuong"] - 14 - 8])
    if "cau_thang" in c:  # cầu thang che tường phải
        cx = c["cau_thang"][0]
        tuong_treo = [[tx, ty, min(tw, cx - 4 - tx), th] for tx, ty, tw, th in tuong_treo if tx < cx - 20]
    return {
        "id": c["id"], "ten": c["ten"], "o": 16, "kichThuoc": {"w": p.W, "h": p.H},
        "spawn": spawn,
        "nen": [],
        "vat": [],
        "diDuoc": da_giac(di),
        "nuoc": [],
        "npc": [],
        "conVat": [],
        "cong": [{"id": "cua", "vung": cua_vung, "den": {"map": "ben-ong-ba", "cong": "xom-nha"}, "nhan": "Bến Cây Gạo",
                  "spawn": spawn}],
        "nha": {
            "cap": p.n,
            "san": [p.x0 + 2, p.y_san + 2, p.x1 - p.x0 - 4, p.y_truoc - p.y_san - 3],
            "tuongTreo": tuong_treo,
            "camDat": [[a - 8, p.y_truoc - 44, b - a + 16, 44]] + p.cam,
        },
    }


def anh_soi(nen, d):
    soi = Image.fromarray(nen).convert("RGBA")
    ov = Image.new("RGBA", soi.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    for v in d["diDuoc"]:
        dr.polygon([tuple(q) for q in v["ngoai"]], fill=(255, 220, 0, 70), outline=(255, 200, 0, 255))
        for lo in v["lo"]:
            dr.polygon([tuple(q) for q in lo], fill=(255, 120, 0, 90))
    n = d["nha"]
    x, y, w, h = n["san"]
    dr.rectangle([x, y, x + w - 1, y + h - 1], outline=(0, 160, 255, 255))
    for x, y, w, h in n["tuongTreo"]:
        dr.rectangle([x, y, x + w - 1, y + h - 1], outline=(0, 200, 120, 255))
    for x, y, w, h in n["camDat"]:
        dr.rectangle([x, y, x + w - 1, y + h - 1], outline=(220, 0, 0, 255))
    for cg in d["cong"]:
        x, y, w, h = cg["vung"]
        dr.rectangle([x, y, x + w - 1, y + h - 1], outline=(200, 0, 255, 255), width=2)
    sp = d["spawn"]
    dr.ellipse([sp["x"] - 3, sp["y"] - 3, sp["x"] + 3, sp["y"] + 3], fill=(255, 0, 0, 255))
    soi.alpha_composite(ov)
    return soi


# Bày thử nội thất cho ảnh duyệt (không phải dữ liệu game): (id, x, y, lật), x y là góc trên trái hộp chân như S.nha.noiThat;
# người làm thước đứng ở các điểm chân NGUOI.
BAY = {
    1: [("chieu", 168, 176, False), ("ban-tra", 181, 179, False), ("tu-chen", 26, 108, False), ("ke-sach", 412, 108, False),
        ("tivi-vua", 213, 110, False), ("loa-thung", 272, 112, False), ("binh-hoa", 92, 110, False),
        ("giuong-tre", 28, 210, False), ("ghe-go", 384, 196, False), ("ghe-go", 416, 196, False),
        ("den-dau", 72, 200, False), ("tranh-ca", 220, 40, False), ("lich", 400, 50, False)],
    2: [("tham", 250, 220, False), ("ghe-sofa", 256, 196, False), ("ban-tra", 268, 222, False),
        ("tivi-lon", 244, 118, False), ("loa-thung", 320, 120, False), ("tu-quan-ao", 24, 116, False),
        ("giuong-nem", 70, 130, False), ("den-ngu", 132, 150, False), ("ban-an", 470, 230, False), ("ghe-nhua", 476, 262, False),
        ("ghe-nhua", 504, 262, False), ("tu-lanh", 580, 116, False), ("bep-ga", 530, 118, False), ("chau-kieng", 560, 330, True),
        ("be-ca-mini", 380, 120, False), ("dong-ho", 300, 30, False), ("tranh-ca", 40, 36, False)],
    3: [("tham", 300, 260, False), ("ghe-sofa", 304, 236, False), ("tivi-lon", 300, 134, False), ("ban-dj", 470, 300, False),
        ("den-disco", 560, 290, False), ("loa-thung", 440, 140, False), ("may-hat", 520, 140, False),
        ("giuong-nem", 40, 150, False), ("ban-tho", 110, 136, False), ("guong", 30, 290, False), ("vong", 120, 360, False),
        ("ke-sach", 600, 134, False), ("xe-dap-treo", 520, 40, False), ("dong-ho", 100, 40, False),
        ("binh-hoa", 690, 200, False), ("chau-kieng", 720, 400, False)],
}
NGUOI = {1: [(238, 290), (300, 236), (120, 250)], 2: [(320, 360), (420, 300), (200, 260)],
         3: [(400, 440), (520, 380), (250, 400), (680, 300)]}


def nguoi_thuoc(cao):
    """Nhân vật mềm làm thước (AGENTS.md mục 3): ảnh gốc nhan-vat/nguon/goc/nam-xuong.png thu mịn cho cao `cao` px."""
    im = Image.open(MAP.parent / "nhan-vat" / "nguon" / "goc" / "nam-xuong.png").convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    return im.resize((round(im.width * cao / im.height), cao), Image.LANCZOS)


def anh_mau(nen, n, k=2):
    """Ảnh bày thử x k: thảm, chiếu nằm dưới cùng; đồ khác và người xếp theo mép dưới hộp chân."""
    mon = {m["id"]: m for m in json.loads((MAP.parent / "vat-pham" / "du-lieu.json").read_text(encoding="utf-8"))
           .get("noiThat", [])}
    im = Image.fromarray(nen).convert("RGBA").resize((nen.shape[1] * k, nen.shape[0] * k), Image.NEAREST)
    nguoi = nguoi_thuoc(57 * k)
    ds = []
    for id_, x, y, lat in BAY.get(n, []):
        m = mon.get(id_)
        if not m:
            continue
        sp = Image.open(MAP.parent / (m["anhLat"] if lat and m.get("anhLat") else m["anh"])).convert("RGBA")
        sp = sp.resize((sp.width * k, sp.height * k), Image.NEAREST)
        lop = {"tranh": -2, "tham": -1}.get(m["nhom"], y + m["kich"][1])
        ds.append((lop, sp, (x - m["neo"][0]) * k, (y - m["neo"][1]) * k))
    for x, y in NGUOI.get(n, []):
        ds.append((y, nguoi, x * k - nguoi.width // 2, y * k - nguoi.height))
    for _, sp, x, y in sorted(ds, key=lambda t: t[0]):
        im.alpha_composite(sp, (x, y))
    return im


def main():
    do = doc_do_tuong()
    for n in NHA:
        p = Phong(n)
        hop = p.dung(do)
        d = du_lieu(p, hop)
        thu = MAP / p.c["id"]
        d["nen"] = cat_manh(p.rgb, thu / "nen")
        (thu / f"{p.c['id']}.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        (thu / "vat.json").write_text("{}\n", encoding="utf-8")
        xem = thu / "xem"
        xem.mkdir(parents=True, exist_ok=True)
        Image.fromarray(p.rgb).save(xem / "map-toan-canh.png", optimize=True)
        anh_soi(p.rgb, d).save(xem / "map-va-cham.png", optimize=True)
        anh_mau(p.rgb, n).convert("RGB").save(xem / "nha-mau-x2.png", optimize=True)
        mau = set(map(tuple, p.rgb.reshape(-1, 3)))
        print(f"{p.c['id']}: {p.W}x{p.H}, sàn {d['nha']['san']}, cửa {d['cong'][0]['vung']}, treo {len(d['nha']['tuongTreo'])}"
              f" vùng, {len(d['nen'])} mảnh nền, {len(mau)} màu")


if __name__ == "__main__":
    main()
