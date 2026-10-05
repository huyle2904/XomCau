"""Bộ người nhện: mặt nạ (non/mu-nguoi-nhen, ôm đúng dáng đầu trọc) và đồ liền (ao/do-nguoi-nhen, che quần, dép), vẽ code trên
mặt nạ vùng từng khung (GPT Image 2 chặn mọi sheet người nhện). Lưới, logo theo toạ độ neo để không trôi giữa các khung.
Nạp bởi dung_pixel.py (them(ctx))."""
import cv2
import numpy as np

MAU_CODE = {  # chỉ đồ vẽ code: sheet AI không bắt vào
    "#4F7FD9": "xanh người nhện sáng",
    "#2E5BB8": "xanh người nhện",
    "#21428A": "xanh người nhện tối",
}
DO = ("#D94935", "#AD2E21", "#AD2E21", "#E63A22")  # (giữa, tối, sau, sáng) theo doi_tong
XANH = ("#2E5BB8", "#21428A", "#21428A", "#4F7FD9")
TRUOC = ("xuong", "xuong-trai")
SAU = ("len", "len-trai")

# logo: 'k' = nét lưới (viền nâu than)
NHEN_NHO = ["k..k..k",
            ".k.k.k.",
            "..kkk..",
            "kkkkkkk",
            "..kkk..",
            ".kkkkk.",
            "k.kkk.k",
            "..k.k.."]
NHEN_LON = ["k.........k",
            ".k.......k.",
            "..k.k.k.k..",
            "...k.k.k...",
            "....kkk....",
            ".kk.kkk.kk.",
            "k..kkkkk..k",
            "..k.kkk.k..",
            ".k..kkk..k.",
            ".k...k...k.",
            "k.........k"]

dp = None


def _luoi(shape):
    return np.mgrid[0:shape[0], 0:shape[1]]


def _dan(out, m, hinh, x0, y0, mau):
    for j, hang in enumerate(hinh):
        for i, c in enumerate(hang):
            y, x = y0 + j, x0 + i
            if c != "." and 0 <= y < out.shape[0] and 0 <= x < out.shape[1] and m[y, x]:
                out[y, x] = mau


def _tia(m, cx, cy, n, lech=0.0, r0=2):
    """Tia 1 px (Bresenham) từ (cx, cy) ra mép mặt nạ m, n tia đều."""
    t = np.zeros(m.shape, np.uint8)
    R = int(max(m.shape)) * 2
    for i in range(n):
        g = lech + 2 * np.pi * i / n
        cv2.line(t, (int(round(cx + r0 * np.cos(g))), int(round(cy + r0 * np.sin(g)))),
                 (int(round(cx + R * np.cos(g))), int(round(cy + R * np.sin(g)))), 1, 1, cv2.LINE_8)
    return t.astype(bool) & m


def _vong(m, cx, cy, rs, dep=1.0):
    """Vòng 1 px (elip dẹt theo dep) quanh (cx, cy)."""
    t = np.zeros(m.shape, np.uint8)
    for r in rs:
        cv2.ellipse(t, (int(round(cx)), int(round(cy))), (int(r), max(1, int(round(r * dep)))), 0, 0, 360, 1, 1, cv2.LINE_8)
    return t.astype(bool) & m


# ---------------------------------------------------------------- mặt nạ đầu
def _dang_dau(troc):
    """Dáng mặt nạ: khối da chính của đầu trọc (bỏ tai rời, bỏ chỏm tóc ở đỉnh); elip rộng bằng hàng rộng nhất, tâm ở 60% chiều
    cao (đỉnh tròn như đầu chibi, không vượt khối tóc), cằm theo bao lồi."""
    s = (troc >= 0) & ~np.isin(troc, [dp.IV, dp.IV2])
    n, lab, st, _ = cv2.connectedComponentsWithStats(s.astype(np.uint8), connectivity=4)
    m = dp.gian(lab == 1 + np.argmax(st[1:, 4]), 1) & (troc >= 0)
    hull = np.zeros(m.shape, np.uint8)
    cv2.fillConvexPoly(hull, cv2.convexHull(np.argwhere(m)[:, ::-1].astype(np.int32)), 1)
    hull = hull.astype(bool)
    hang = np.where(hull.any(1))[0]
    y0, y1 = hang.min() + 2, hang.max()
    ye = int(round(y0 + 0.6 * (y1 - y0)))
    xw = np.where(hull[int(np.argmax(hull.sum(1)))])[0]
    cx, a = (xw.min() + xw.max()) / 2, (xw.max() - xw.min()) / 2 + 1
    ys, xs = _luoi(m.shape)
    b = np.where(ys <= ye, ye - y0, y1 - ye)
    return (((xs - cx) / a) ** 2 + ((ys - ye) / b) ** 2 <= 1) | (hull & (ys > ye))


def _mat_kinh(m, h, eyes, dang):
    """Hai mắt trắng hình giọt (đầu nhọn chụm về sống mũi, dưới), viền nâu than 2 px."""
    ys, xs = _luoi(m.shape)
    trang = np.zeros(m.shape, bool)
    cx_mid = np.mean([e[0] for e in eyes])
    for ex, ey in eyes:
        ben = -1 if ex < cx_mid else 1  # -1: mắt bên trái ảnh
        if len(eyes) == 1:
            ben = -1
        rx, ry = (5.2, 6.6) if h != "trai" else (3.6, 6.2)
        g = np.deg2rad(35) * -ben  # trục dài nghiêng: đầu trên chĩa ra ngoài
        u = (xs - ex) * np.cos(g) + (ys - ey) * np.sin(g)
        w = -(xs - ex) * np.sin(g) + (ys - ey) * np.cos(g)
        e = (u / rx) ** 2 + (w / ry) ** 2
        # giọt: nhọn về phía trong-dưới
        vao = ((xs - ex) * -ben + (ys - ey) * 0.6) > 0
        e = np.where(vao, (np.abs(u) / (rx * (1 - 0.35 * np.clip(w / ry, 0, 1)))) ** 2 + (w / (ry * 1.25)) ** 2, e)
        trang |= (e <= 1.0)
    trang &= dang & ~dp.bien_ngoai(dang)
    vien = dp.gian(trang, 2) & ~trang & dang
    # góc ô vuông của viền dày trông thô: bỏ ô viền chỉ chạm trắng theo đường chéo ở lớp ngoài
    ngoai = vien & ~dp.ke4(trang) & ~dp.ke4(dp.ke4(trang) & vien)
    vien &= ~ngoai
    return trang, vien


def mu(ctx, h):
    d = ctx.dau[h]
    troc = d["troc"]
    dang = _dang_dau(troc)
    ys, xs = _luoi(troc.shape)
    yy, xx = np.where(dang)
    y0, y1, x0, x1 = yy.min(), yy.max(), xx.min(), xx.max()
    out = np.full(troc.shape, -1, np.int32)
    # 3 tông: vành tối dưới phải (lưỡi liềm, không phủ giữa mặt), đốm sáng trên trái
    u = (xs - (x0 + x1) / 2) / max(1, (x1 - x0) / 2)
    w = (ys - (y0 + y1) / 2) / max(1, (y1 - y0) / 2)
    out[dang] = dp.I(DO[0])
    out[dang & (0.6 * u + 0.8 * w > 0.6)] = dp.I(DO[1])
    out[dang & (np.hypot(u + 0.45, w + 0.6) < 0.22)] = dp.I(DO[3])
    trong = dang & ~dp.bien_ngoai(dang)
    eyes = []
    if d["mat"] is not None:
        for _, (x, y, w, h_) in dp.nhan_mat(d["mat"])[0]:
            eyes.append((x + w / 2 - 0.5, y + h_ / 2 - 1.0))
    if eyes:
        cx = np.mean([e[0] for e in eyes]) + (1.5 if h == "trai" else 0)
        cy = np.mean([e[1] for e in eyes]) + 3
        if h == "trai":
            cx -= 3
        luoi = _tia(trong, cx, cy, 12, np.pi / 12, 7) | _vong(trong, cx, cy, (8, 15, 23, 31), 0.85)
    else:  # sau gáy: toả từ đỉnh
        cx = (x0 + x1) / 2 + (3 if h == "len-trai" else 0)
        cy = y0 + 4
        luoi = _tia(trong, cx, cy, 14, 0.0, 2) | _vong(trong, cx, cy, (8, 16, 25, 34), 0.8)
    out[luoi] = dp.IV
    if eyes:
        trang, vien = _mat_kinh(troc, h, eyes, dang)
        out[vien] = dp.IV
        out[trang] = dp.I(dp.TRANG[0])
        # bóng dưới mắt
        out[trang & ~np.roll(trang, -1, 0)] = dp.I(dp.TRANG[1])
    out[dp.bien_ngoai(dang)] = dp.IV
    return out, 0, 0


# ---------------------------------------------------------------- đồ liền
def do(AQ, than, body, v, h, k, co_x, goc):
    """Đồ liền trên lớp thân trần (than: có cả tay giơ cao mà body chỉ còn nét viền): đỏ thân, tay, găng; xanh sườn dưới nách,
    cánh tay ngoài, quần, ống chân; bốt đỏ. Bỏ nét gấu quần đùi, quai dép (đồ liền không có). Lưới đỏ: thân toả từ logo, tay, bốt
    ô 4 px; quanh logo để trống cho rõ."""
    v = AQ._sach(v)
    T, U, Q, C, Dp = v["ao"], v["tay"], v["quan"], v["chan"], v["dep"]
    if not T.any():
        return np.full(body.shape, -1, np.int32)
    ys, xs = _luoi(body.shape)
    X, Y = dp.toa_do(body, goc)
    vien = np.isin(than, [dp.IV, dp.IV2])
    ngoai = dp.gian(than < 0, 1)
    vai = (than >= 0) & ~vien
    bot = vai & (Dp | (np.isfinite(dp.dia_ly(C, C & dp.ke4(Dp), 2)) & C))
    duoi = vai & (Q | C | v["le"]) & ~bot
    # nét trong: gấu quần đùi (giữa quần và chân), quai dép (nét ngang giữa hai ô bốt trên, dưới)
    gau = vien & ~ngoai & dp.ke4(duoi & Q) & dp.ke4(duoi & C)
    quai = vien & ~ngoai & np.roll(bot, 1, 0) & np.roll(bot, -1, 0)
    duoi |= gau
    bot |= quai
    vien &= ~(gau | quai)
    tren = vai & ~duoi & ~bot
    t0 = AQ._hang(T)[0]
    eo = AQ._eo(v)
    cxt = AQ._giua(h, co_x) + (2 if h == "len-trai" else 0)
    # sườn xanh: nửa dưới thân sát mép ngang (hướng nghiêng: phía lưng), rộng dần tới eo
    suon = np.zeros_like(T)
    for y in range(t0, eo + 1):
        cot = np.where(T[y])[0]
        a = (y - t0) / max(1, eo - t0)
        if not len(cot) or a < 0.45:
            continue
        rong = 1 if a < 0.7 else 2
        if h != "trai":
            suon[y, cot.min():cot.min() + rong] = True
        suon[y, cot.max() - rong + 1:cot.max() + 1] = True
    # cánh tay ngoài xanh: 2 ô mép ngoài (xa giữa thân; nghiêng: phía lưng) của tay áo dưới vai, chừa găng
    ong = dp.tay_ao(v, co_x, "dai") & tren & ~T & (ys >= t0 + 4)
    for y in np.where(ong.any(1))[0]:
        cot = np.where(ong[y])[0]
        for d in np.split(cot, np.where(np.diff(cot) > 1)[0] + 1):
            if len(d) < 4:
                continue
            suon[y, d[-2:] if (h == "trai" or d.mean() > cxt) else d[:2]] = True
    suon &= tren
    xanh = duoi | suon
    do_ = (tren | bot) & ~xanh
    nguon = np.where(T, body, than)  # tông thân lấy từ ba lỗ (sạch), tay chân từ da
    out = dp.to_lai(nguon, do_, dp.doi_tong(*DO))
    out[vien] = than[vien]
    out[xanh] = dp.to_lai(nguon, xanh, dp.doi_tong(*XANH[:3]))[xanh]
    out[bot & dp.ke4(duoi)] = dp.IV  # cổ bốt
    # logo
    p = dp.nguc(v, h)
    logo = np.zeros_like(T)
    if h in SAU:
        cx, cy = cxt, t0 + 8
        _dan(logo, T, NHEN_LON, cx - 5, cy - 4, True)
    elif p:
        cx, cy = p[0] + (-1 if h == "trai" else 0), p[1] + 2
        if h in TRUOC:
            _dan(logo, T, NHEN_NHO, cx - 3, cy - 3, True)
    else:
        cx, cy = cxt, t0 + 6
    # lưới
    Tk = T | (AQ.khoet(body, v, h, co_x) & do_) if h != "trai" else T
    trong_logo = np.zeros_like(logo)
    if logo.any():
        ly, lx = np.where(logo)
        trong_logo[ly.min() - 1:ly.max() + 2, lx.min() - 1:lx.max() + 2] = True
    than_do = do_ & Tk & ~dp.bien_ngoai(Tk | vien) & ~trong_logo
    luoi = _tia(than_do, cx, cy, 8, np.pi / 8, 2) | _vong(than_do, cx, cy, (5, 10), 0.8)
    con = do_ & ~Tk & ~dp.bien_ngoai(do_ & ~Tk | vien)
    luoi |= con & ((Y % 4 == 0) | (X % 4 == 0))
    out[(luoi | logo) & do_] = dp.IV
    out[(do_ | xanh) & dp.ke4(than < 0)] = dp.IV  # ô vải lọt ngoài viền (lớp thân trần) thành viền
    return out


def them(ctx):
    global dp
    dp = ctx.dp
    AQ = next(m for m in dp.PLUGIN if m.__name__ == "pixel_them_ao_quan")
    ctx.dau_lop("non/mu-nguoi-nhen", lambda h: mu(ctx, h))
    ctx.khung("ao/do-nguoi-nhen", lambda body, v, h, k, co_x, goc: do(AQ, ctx.LK[(h, k)]["than"], body, v, h, k, co_x, goc))
    ctx.che("ao/do-nguoi-nhen", ["quan", "dep"])
    ctx.che("non/mu-nguoi-nhen", ["toc", "mat"])
    ctx.an_dau("non/mu-nguoi-nhen")
