"""PB4: 22 áo, 5 quần riêng của NPC, NPC động (pixel B), vẽ bằng code trên mặt nạ vùng từng khung (đều giữa 5 hướng x 14 khung).
Nạp bởi dung_pixel.py: MAU nối cuối bảng, them(ctx) đăng ký món. Hoạ tiết theo toạ độ neo (goc) để không trôi giữa các khung."""
import numpy as np

MAU_CODE = {  # màu vải chỉ dùng cho đồ vẽ code: dung_pixel nối cuối bảng và cấm sheet AI bắt vào
    "#9A52B8": "áo bà ba tím",
    "#6E3888": "tím tối",
    "#9A9660": "kaki ô liu sáng (áo bình chích, gile câu)",
    "#858253": "kaki ô liu",
    "#69663F": "kaki ô liu tối",
    "#6C8C42": "xanh công an sáng",
    "#577636": "xanh công an",
    "#425A2A": "xanh công an tối",
    "#83924F": "rêu kiểm lâm sáng",
    "#6D7B42": "rêu kiểm lâm",
    "#545F33": "rêu kiểm lâm tối",
    "#F7B3C9": "hồng sáng",
    "#CC6890": "hồng tối",
    "#6E96C4": "vải bò sáng",
    "#5880B0": "vải bò",
    "#3E6292": "vải bò tối",
    "#F0924A": "cam áo khoác sáng",
    "#D9732F": "cam áo khoác",
    "#A8541F": "cam áo khoác tối",
    "#5D5968": "quần đen sáng",
    "#4C4855": "quần đen",
    "#3B3742": "quần đen tối",
    "#842028": "đỏ đô tối",
}

# (giữa, tối, sau, sáng) theo doi_tong
TRANG = ("#F6F2E8", "#D7D5D4", "#A1A09B", "#F6F2E8")
XAM = ("#A1A09B", "#878378", "#69675D", "#D7D5D4")
DEN = ("#4C4855", "#3B3742", "#3B3742", "#5D5968")
TIM = ("#9A52B8", "#6E3888", "#6E3888", "#B253D6")
NAU = ("#A66E3C", "#804F2B", "#804F2B", "#C68236")
NAU_DO = ("#A84F33", "#842028", "#842028", "#C4623D")
KAKI = ("#858253", "#69663F", "#69663F", "#9A9660")
CONG_AN = ("#577636", "#425A2A", "#425A2A", "#6C8C42")
KIEM_LAM = ("#6D7B42", "#545F33", "#545F33", "#83924F")
HONG = ("#F586BA", "#CC6890", "#CC6890", "#F7B3C9")
BO = ("#5880B0", "#3E6292", "#3E6292", "#6E96C4")
CAM = ("#D9732F", "#A8541F", "#A8541F", "#F0924A")
XANH = ("#0770B1", "#135378", "#135378", "#3299C7")
DO = ("#D94935", "#AD2E21", "#AD2E21", "#E63A22")
DO_DO = ("#AD2E21", "#842028", "#842028", "#D94935")
VANG = ("#F7E82A", "#E7AC1F", "#C68236", "#F9D78A")
DA_NAU = ("#804F2B", "#603820", "#603820", "#A66E3C")
KIM = "#F0C254"
TAY_NGAN = 6  # tay áo cộc: px theo đường đi trong da tay từ vai
TRUOC = ("xuong", "xuong-trai")
SAU = ("len", "len-trai")

dp = None


def _I(h):
    return h if isinstance(h, (int, np.integer)) else dp.I(h)


# ---------------------------------------------------------------- hình học khung
def _hang(m):
    ys = np.where(m.any(1))[0]
    return (int(ys.min()), int(ys.max())) if len(ys) else (None, None)


def _giua(h, co_x):
    """Cột giữa ngực; xuong-trai lệch trái 2 px như đồ PB2."""
    return int(round((co_x[0] + co_x[1]) / 2)) - (2 if h == "xuong-trai" else 0)


def _eo(v):
    """Hàng eo: hàng đầu tiên quần phủ gần đủ bề ngang (mép trên quần đùi chỉ lộ hai bên dưới ba lỗ)."""
    Q = v["quan"]
    if not Q.any():
        return _hang(v["ao"])[1] + 1
    n = Q.sum(1)
    return int(np.where(n >= 0.6 * n.max())[0].min())


def _luoi(shape):
    return np.arange(shape[0])[:, None], np.arange(shape[1])[None, :]


def _dat(out, m, pts, mau):
    """Tô các điểm (x, y) nằm trong mặt nạ m."""
    H, W = out.shape
    c = _I(mau)
    for x, y in pts:
        if 0 <= y < H and 0 <= x < W and m[y, x]:
            out[y, x] = c


def khoet(body, v, h, co_x, sau=10):
    """Khoét cổ ba lỗ (da giữa hai dây vai dưới cổ, nối với cổ, không qua viền) cộng mép viền khoét: áo kín cổ tô lại vùng này.
    Bàn tay đặt trước ngực có viền riêng nên không bị nuốt."""
    T, U, V = v["ao"], v["tay"], v["vien"]
    t0 = _hang(T)[0]
    ys, xs = _luoi(body.shape)
    cx = _giua(h, co_x)
    cho = U & ~V & (ys >= t0 - 1) & (ys < t0 + sau) & (np.abs(xs - cx) <= 9)
    seed = cho & (ys == t0 - 1) & (np.abs(xs - cx) <= 2)
    S = np.isfinite(dp.dia_ly(cho, seed, 40)) & (ys >= t0)
    # chỉ giữ ô có ba lỗ ở cả hai bên trong cùng hàng
    for y in range(t0, t0 + sau):
        xt = np.where(T[y])[0]
        for x in np.where(S[y])[0]:
            if not ((xt < x).any() and (xt > x).any()):
                S[y, x] = False
    S |= V & dp.ke4(S) & dp.gian(T, 1) & (ys >= t0)
    return S


def ao(body, v, h, co_x, mau, dai, co=None, co_mau=None, vat=0, nhet=False):
    """Áo: ba lỗ + tay áo (dai px hoặc 'dai'), 3 tông.
    co: None (khoét ba lỗ), 'tron' (cổ tròn viền co_mau), 'be' (cổ bẻ hai vạt co_mau), 'dung' (cổ đứng co_mau quanh cổ), 'kin'
    (kín tới cổ, không viền). vat: số hàng vạt phủ xuống quần từ eo (mép dưới viền); nhet: bỏ thùng, thắt lưng ở eo.
    Trả (ảnh, vùng áo, ô vải không viền)."""
    out, vung = dp.ao_tay(body, v, co_x, dai, mau)
    if not vung.any():
        return out, vung, vung
    T, Q = v["ao"], v["quan"]
    ys, xs = _luoi(body.shape)
    t0 = _hang(T)[0]
    cx = _giua(h, co_x)
    cm = _I(co_mau or mau[1])
    if co and h != "trai":
        S = khoet(body, v, h, co_x)
        out[S] = _I(mau[0])
        vung |= S
        if co == "tron" and h in TRUOC:
            lo = S & ((((xs - cx) / 4.5) ** 2 + ((ys - t0 + 1) / 3.0) ** 2) <= 1)
        elif co == "be" and h in TRUOC:
            lo = S & (np.abs(xs - cx) <= np.maximum(0, 2 - (ys - t0) // 2)) & (ys <= t0 + 4)
        else:
            lo = np.zeros_like(S)
        out[lo] = np.where(np.isin(body[lo], dp.IDA), body[lo], _I(dp.DA[1]))
        vung &= ~lo
        if co in ("tron", "be"):
            # viền cổ: ô vải kề lỗ cổ hoặc kề da cổ phía trên
            co_tren = v["tay"] & (ys < t0) & ~vung
            ring = vung & (dp.ke4(lo) | dp.ke4(co_tren)) & (np.abs(xs - cx) <= 8) & (ys <= t0 + 4)
            out[ring] = cm
        if co == "be" and h in TRUOC:
            # hai vạt cổ bẻ: tam giác nhạt ngoài lỗ cổ, mép dưới viền
            for ben in (-1, 1):
                for dy in range(3):
                    y = t0 + dy
                    nua = max(0, 2 - dy // 2)
                    for i in range(1, 5 - dy):
                        x = cx + ben * (nua + i)
                        if vung[y, x]:
                            out[y, x] = cm
                    x = cx + ben * (nua + 4 - dy)
                    if vung[y + 1, x] and not lo[y + 1, x]:
                        out[y + 1, x] = dp.IV
                for i in range(1, 3):
                    x = cx + ben * (1 + i)
                    if vung[t0 + 3, x] and not lo[t0 + 3, x]:
                        out[t0 + 3, x] = dp.IV
    if co == "dung":
        co_m = dp.vung_co(v, co_x)[1]
        cd = co_m & (ys >= t0 - 2) & (ys < t0) & dp.gian(vung, 2)
        out[cd] = cm
        out[cd & ~np.roll(cd, 1, 0)] = dp.IV
    eo = _eo(v)
    if vat and Q.any():
        vm = Q & (ys < eo + vat)
        out = np.where(vm, dp.to_lai(body, vm, dp.doi_tong(*mau)), out)
        out[vm & (ys == eo + vat - 1)] = dp.IV
        vung |= vm
    if nhet and Q.any():
        tl = Q & (ys <= eo + 1)
        out[tl] = _I("#44473A")  # thắt lưng
        out[tl & (ys == eo + 1)] = dp.IV
        vung |= tl
        if h in TRUOC:
            _dat(out, Q, [(cx - 1, eo), (cx, eo), (cx + 1, eo)], KIM)
    trong = vung & ~np.isin(out, [dp.IV, dp.IV2])
    return out, vung, trong


def nep(out, m, h, co_x, y0, y1, mau, khuy=None, buoc=4):
    """Nẹp khuy dọc giữa ngực (hướng nhìn từ trước): đường mau, khuy mỗi buoc hàng."""
    if h not in TRUOC:
        return
    cx = _giua(h, co_x)
    for y in range(y0, y1 + 1):
        if m[y, cx]:
            out[y, cx] = _I(khuy) if khuy and (y - y0) % buoc == 1 else _I(mau)


def tui(out, m, x, y, w=5, hh=4, nap=None, khuy=None):
    """Túi: viền nâu 1 px hai bên, đáy và dưới nắp; nắp (hàng trên) màu nap, khuy giữa. Bỏ nếu không nằm trọn trong m."""
    H, W = m.shape
    pts = [(x + i, y + j) for j in range(hh) for i in range(w)]
    if not all(0 <= yy < H and 0 <= xx < W and m[yy, xx] for xx, yy in pts):
        return
    for xx, yy in pts:
        if xx in (x, x + w - 1) or yy in (y + hh - 1, y + 1):
            out[yy, xx] = dp.IV
        elif yy == y and nap:
            out[yy, xx] = _I(nap)
    if khuy:
        out[y + 1, x + w // 2] = _I(khuy)


def hai_tui(out, m, h, co_x, y, nap, khuy=None, w=5, hh=4, cach=2):
    """Hai túi ngực (xuong, xuong-trai) hoặc một túi bên (trai) ở hàng y."""
    cx = _giua(h, co_x)
    if h == "xuong":
        tui(out, m, cx - cach - w, y, w, hh, nap, khuy)
        tui(out, m, cx + cach + 1, y, w, hh, nap, khuy)
    elif h == "xuong-trai":
        tui(out, m, cx - cach - w + 1, y, w - 1, hh, nap, khuy)
        tui(out, m, cx + cach + 1, y, w, hh, nap, khuy)
    elif h == "trai":
        xs = np.where(m[y + 1])[0]
        if len(xs):
            tui(out, m, xs.min() + 2, y, w - 1, hh, nap, khuy)


def cau_vai(out, vung, v, h, co_x, mau, khuy=None):
    """Cầu vai: hai hàng trên cùng của vai (vải cách giữa ngực 6-11 px, trên ngực), khuy ở đầu trong."""
    if h == "trai":
        return
    T = v["ao"]
    t0 = _hang(T)[0]
    ys, xs = _luoi(out.shape)
    cx = (co_x[0] + co_x[1]) / 2 - (1 if h == "xuong-trai" else 0)
    vai = vung & ~np.isin(out, [dp.IV, dp.IV2]) & (ys <= t0 + 4) & (np.abs(xs - cx) >= 6) & (np.abs(xs - cx) <= 12)
    m = np.zeros_like(vai)
    for x in np.where(vai.any(0))[0]:
        yy = np.where(vai[:, x])[0]
        m[yy[:2], x] = True
    out[m] = _I(mau)
    if khuy:
        for ben in (-1, 1):
            xx = [x for x in np.where(m.any(0))[0] if (x - cx) * ben > 0]
            if xx:
                x = min(xx, key=lambda x: abs(x - cx)) + ben
                if m[:, x].any():
                    out[np.where(m[:, x])[0].max(), x] = _I(khuy)


def hoa_tiet(out, trong, goc, hinh, buoc=(6, 6), le=3):
    """Rải mẫu ký tự (dict: 'hinh' list chuỗi, màu) theo lưới neo (buoc x, y), hàng lẻ lệch le; chỉ tô trong trong."""
    X, Y = dp.toa_do(out, goc)
    H, W = out.shape
    bx, by = buoc
    hh, ww = len(hinh["hinh"]), len(hinh["hinh"][0])
    for y in range(H):
        gy = Y[y, 0]
        if gy % by:
            continue
        for x in range(W):
            if (X[0, x] + (le if (gy // by) % 2 else 0)) % bx:
                continue
            for j, r in enumerate(hinh["hinh"]):
                for i, c in enumerate(r):
                    yy, xx = y + j - hh // 2, x + i - ww // 2
                    if c != "." and 0 <= yy < H and 0 <= xx < W and trong[yy, xx]:
                        out[yy, xx] = _I(hinh[c])


# ---------------------------------------------------------------- từng áo
def ao_thun_xam(body, v, h, k, co_x, goc):
    """Thầy Lộc: áo thun xám thợ hồ cộc tay, cổ tròn."""
    return ao(body, v, h, co_x, XAM, TAY_NGAN, "tron", "#69675D", vat=1)[0]


def ao_binh_chich(body, v, h, k, co_x, goc):
    """Tư Chích: áo thun kaki rêu, hai quai đeo bình ắc quy (trước: hai quai; sau: bình xám, cọc đỏ đen, dây đỏ cuộn lên vai;
    nghiêng: bình nhô sau lưng)."""
    out, vung, trong = ao(body, v, h, co_x, KAKI, TAY_NGAN, "tron", "#69663F", vat=1)
    T = v["ao"]
    if not T.any():
        return out
    H, W = out.shape
    ys, xs = _luoi(out.shape)
    t0, t1 = _hang(T)
    cx = (co_x[0] + co_x[1]) / 2 - (1 if h == "xuong-trai" else 0)
    if h != "trai":  # hai quai nâu than 2 px
        for ben in (-1, 1):
            x = int(round(cx + ben * 6))
            for y in range(t0, t1 + 1):
                for xx, c in ((x, dp.IV2), (x + 1, _I("#603820"))):
                    if vung[y, xx]:
                        out[y, xx] = c
    if h in SAU:
        bx0, by0, bw, bh = int(round(cx)) - 7 + (1 if h == "len-trai" else 0), t0 + 5, 14, 12
        m = np.zeros((H, W), bool)
        m[by0:by0 + bh, bx0:bx0 + bw] = True
        lop = np.full((H, W), _I("#69675D"), np.int32)
        lop[by0:by0 + 3] = _I("#A1A09B")
        lop[by0 + 3] = _I("#44473A")
        lop[by0 + 6:by0 + 8, bx0 + 3:bx0 + bw - 3] = _I(KIM)  # nhãn
        lop[:, bx0 + bw - 2:] = _I("#44473A")
        out[m] = lop[m]
        out[dp.bien_ngoai(m)] = dp.IV
        for x, c in ((bx0 + 3, "#E63A22"), (bx0 + bw - 5, "#44473A")):  # cọc
            out[by0 - 1, x:x + 2] = _I(c)
            out[by0 - 2, x:x + 2] = dp.IV
        x, y = bx0 + 3, by0 - 3
        for dx, dy in ((0, 0), (-1, -1), (-2, -2), (-1, -3), (0, -4), (-1, -5), (-2, -6), (-2, -7)):  # dây đỏ cuộn lên vai
            if out[y + dy, x + dx] < 0 or vung[y + dy, x + dx]:
                out[y + dy, x + dx] = _I("#E63A22")
    elif h == "trai":  # bình nhô sau lưng (bên phải khung)
        xb = np.where((body >= 0)[t0 + 6])[0].max() - 3
        by0 = t0 + 3
        m = np.zeros((H, W), bool)
        m[by0:by0 + 13, xb:min(W - 1, xb + 7)] = True
        m &= ~(vung & np.isin(body, dp.IDA))
        lop = np.full((H, W), _I("#69675D"), np.int32)
        lop[by0:by0 + 3] = _I("#A1A09B")
        out[m] = lop[m]
        out[dp.bien_ngoai(m) & ~(vung & (xs < xb + 2))] = dp.IV
        out[by0 - 1, xb + 3] = _I("#E63A22")
        out[by0 - 2, xb + 3] = dp.IV
    return out


def ao_ba_lo_den_xich(body, v, h, k, co_x, goc):
    """Anh Lê Phú: ba lỗ đen than, dây chuyền vàng to bản rủ chữ U trước ngực, vòng sau gáy khi quay lên."""
    ba_lo = dp.lop_vung(body, v["ao"], v["vien"]) >= 0
    out = dp.to_lai(body, ba_lo, dp.doi_tong(*DEN))
    T = v["ao"]
    if not T.any():
        return out
    t0, t1 = _hang(T)
    cx = (co_x[0] + co_x[1]) / 2 - (1.5 if h == "xuong-trai" else 0)
    nen = (T | v["tay"]) & ~v["vien"]
    pts = []
    if h in TRUOC:
        rx, sau = (5, 9) if h == "xuong" else (4, 8)
        for x in range(int(cx - rx), int(cx + rx) + 1):
            y = t0 - 1 + int(round(sau * max(0, 1 - ((x - cx) / (rx + 0.5)) ** 2) ** 0.5))
            pts += [(x, y), (x, y + 1)]
    elif h == "trai":
        pts = [(int(cx) - 3 + (y - t0) // 2, y) for y in range(t0 - 2, t0 + 4)]
    else:
        pts = [(x, t0 - 3) for x in range(int(cx - 5), int(cx + 5) + 1)]
    for x, y in pts:
        if nen[y, x]:
            out[y, x] = _I(("#F9D78A", KIM, "#E7AC1F")[(x + y) % 3])
    return out


def _hoa(canh, nhuy):
    return {"hinh": [".w.", "wyw", ".w."], "w": canh, "y": nhuy}


def ao_so_mi_hoa(body, v, h, co_x, goc, mau, hoa):
    """Sơ mi hoa Hawaii cộc tay: cổ bẻ, nẹp khuy, hoa rải theo neo."""
    out, vung, trong = ao(body, v, h, co_x, mau, TAY_NGAN, "be", mau[3], vat=1)
    T = v["ao"]
    if not T.any():
        return out
    t0, t1 = _hang(T)
    ys, _ = _luoi(out.shape)
    hoa_tiet(out, trong & ~dp.bien_ngoai(vung) & (ys > t0 + 3), goc, hoa, (7, 5), 3)
    nep(out, vung, h, co_x, t0 + 5, _eo(v), mau[1])
    return out


def ao_so_mi_hoa_do(body, v, h, k, co_x, goc):
    """Bác Huấn: sơ mi hoa đỏ, hoa trắng nhuỵ vàng."""
    return ao_so_mi_hoa(body, v, h, co_x, goc, DO, _hoa("#F6F2E8", "#F7E82A"))


def ao_so_mi_hoa_vang(body, v, h, k, co_x, goc):
    """Anh Lâm Dẻ: sơ mi hoa vàng, hoa đỏ nhuỵ kem."""
    return ao_so_mi_hoa(body, v, h, co_x, goc, VANG, _hoa("#D94935", "#F6F2E8"))


def ao_so_mi_trang(body, v, h, k, co_x, goc):
    """Chị Hai: sơ mi trắng dài tay bỏ thùng, nơ cổ đỏ, thắt lưng đen khoá vàng."""
    out, vung, trong = ao(body, v, h, co_x, TRANG, "dai", "be", "#F6F2E8", nhet=True)
    T = v["ao"]
    if not T.any():
        return out
    t0, t1 = _hang(T)
    nep(out, vung, h, co_x, t0 + 6, _eo(v) - 1, "#D7D5D4")
    if h in TRUOC:  # nơ đỏ dưới cằm
        cx = _giua(h, co_x)
        no = {"hinh": ["rr.rr", "rrkrr", "r.r.r"], "r": "#D94935", "k": "#AD2E21"}
        dp.dan_mau(out, vung | (np.abs(np.arange(out.shape[1])[None, :] - cx) <= 2), no, cx - 2, t0 + 2)
    elif h == "trai":
        xs = np.where(T[t0 + 1])[0]
        if len(xs):
            _dat(out, T, [(xs.min() + 1, t0 + 1), (xs.min() + 2, t0 + 1), (xs.min() + 1, t0 + 2)], "#D94935")
    return out


def ao_tap_trang(body, v, h, k, co_x, goc):
    """Ông Tư: áo tập dưỡng sinh trắng lụa dài tay, cổ đứng, khuy tàu (vạch ngang xám) dọc nẹp."""
    out, vung, trong = ao(body, v, h, co_x, TRANG, "dai", "dung", "#F6F2E8", vat=2)
    T = v["ao"]
    if not T.any() or h not in TRUOC:
        return out
    t0, t1 = _hang(T)
    cx = _giua(h, co_x)
    for y in range(t0 + 1, _eo(v)):
        if vung[y, cx + 1]:
            out[y, cx + 1] = _I("#D7D5D4")
    for y in range(t0 + 1, _eo(v) - 1, 4):
        _dat(out, vung, [(cx - 1, y), (cx, y), (cx + 1, y), (cx + 2, y)], "#A1A09B")
    return out


def tap_de(out, v, h, co_x, mau, tui_mau, yem=True, dai=8):
    """Tạp dề: yếm trước ngực (yem) + vạt từ eo phủ quần dai hàng, túi giữa vạt; nghiêng: mép yếm; sau lưng: dây chéo, dây eo."""
    T, Q = v["ao"], v["quan"]
    H, W = out.shape
    ys, xs = _luoi(out.shape)
    t0, t1 = _hang(T)
    eo = _eo(v)
    cx = (co_x[0] + co_x[1]) / 2 - (1.5 if h == "xuong-trai" else 0)
    c_g, c_t, c_s = _I(mau[0]), _I(mau[1]), _I(mau[3])
    nen = T | Q | v["chan"] | (v["vien"] & ~dp.gian(v["tay"], 1))  # không phủ bàn tay đặt trước bụng
    if h in SAU:
        if yem:
            n = max(1, eo - t0)
            for i in range(n):
                for x in (int(round(cx - 6 + i * 12 / n)), int(round(cx + 6 - i * 12 / n))):
                    if T[t0 + i, x]:
                        out[t0 + i, x] = c_t
        out[T & (ys == eo - 1)] = c_t
        _dat(out, T | Q, [(int(cx) - 2, eo - 2), (int(cx) + 2, eo - 2), (int(cx) - 1, eo), (int(cx) + 1, eo), (int(cx), eo - 1)], c_s)
        return
    if h == "trai":
        xa = np.where(T[eo - 2])[0]
        if not len(xa):
            return
        lo, hi = xa.min() - 1, xa.min() + 4
        vlo, vhi = lo - 1, hi + 2
        y_tren = t0 + 7 if yem else eo - 1
    else:
        rx = 6 if h == "xuong" else 5
        lo, hi = cx - rx, cx + rx
        vlo, vhi = lo - 3, hi + 3  # vạt dưới rộng hơn yếm
        y_tren = t0 + 6 if yem else eo - 1
    m = (ys >= y_tren) & (ys < eo) & (xs >= lo) & (xs <= hi) & nen & ~dp.bien_ngoai(v["co"])
    xoe = (ys - eo) // 4  # vạt xoè 1 px mỗi 4 hàng
    m |= (ys >= eo) & (ys < eo + dai) & (xs >= vlo - xoe) & (xs <= vhi + xoe) & nen
    m &= ~dp.bien_ngoai(v["co"])
    out[m] = c_g
    out[m & (xs >= vhi - 1) & (ys >= eo)] = c_t
    out[m & (xs >= hi) & (ys < eo)] = c_t
    out[m & (ys == y_tren)] = c_s
    out[dp.bien_ngoai(m)] = dp.IV
    out[m & (ys == eo) & ~dp.bien_ngoai(m)] = c_t  # dây eo
    if yem and h != "trai":  # dây yếm lên cổ
        for ben in (-1, 1):
            x = int(round(cx + ben * (rx - 1)))
            for y in range(t0, y_tren):
                if T[y, x] or v["tay"][y, x]:
                    out[y, x] = c_t
    if h != "trai":  # túi giữa vạt: miệng túi tối, hai cạnh và đáy viền
        tx, ty = int(round(cx)) - 3, eo + 3
        for xx in range(tx, tx + 7):
            for yy in range(ty, ty + 3):
                if m[yy, xx] and not dp.bien_ngoai(m)[yy, xx]:
                    out[yy, xx] = _I(tui_mau) if yy == ty else dp.IV if yy == ty + 2 or xx in (tx, tx + 6) else c_g


def ao_thun_tap_de(body, v, h, k, co_x, goc):
    """Chú Bảy: áo thun trắng, tạp dề nâu có túi, khăn xanh vắt vai."""
    out, vung, trong = ao(body, v, h, co_x, TRANG, TAY_NGAN, "tron", "#D7D5D4")
    T = v["ao"]
    if not T.any():
        return out
    tap_de(out, v, h, co_x, DA_NAU, "#603820")
    t0, t1 = _hang(T)
    U = v["tay"]
    # khăn vắt vai trái của người (bên phải ảnh khi nhìn trước), rủ trước ngực hoặc sau lưng
    cx = (co_x[0] + co_x[1]) / 2
    if h == "trai":
        xs = np.where(T[t0 + 2])[0]
        x = int(xs.max()) - 2 if len(xs) else None
    else:
        x = int(round(cx + {"xuong": 7, "xuong-trai": 6, "len-trai": -9, "len": -9}[h]))
    if x is not None:
        nen = vung | U
        for y in range(t0 - 1, t0 + 11):
            for dx in (0, 1, 2):
                if nen[y, x + dx]:
                    out[y, x + dx] = _I("#F6F2E8") if dx == 1 and (y - t0) % 4 == 1 else _I("#3CBBF0") if dx < 2 else _I("#0EA7EA")
        for dx in (0, 1, 2):
            if nen[t0 + 11, x + dx]:
                out[t0 + 11, x + dx] = dp.IV
    return out


def ao_len_tap_de(body, v, h, k, co_x, goc):
    """Cô Hoa: áo len đỏ đô dài tay cổ tròn, dải răng cưa kem ngang ngực, tạp dề làm vườn xanh rêu có túi (từ eo)."""
    out, vung, trong = ao(body, v, h, co_x, DO_DO, "dai", "tron", "#842028", vat=1)
    T = v["ao"]
    if not T.any():
        return out
    t0, t1 = _hang(T)
    X, Y = dp.toa_do(out, goc)
    ys, _ = _luoi(out.shape)
    yb = t0 + 6
    trong = trong & ~dp.bien_ngoai(vung)
    out[trong & (ys >= yb - 1) & (ys <= yb + 2)] = _I("#AD2E21")
    out[trong & (ys - yb == np.abs(X % 4 - 2))] = _I("#EADBBD")
    out[trong & ((ys == yb - 2) | (ys == yb + 3))] = _I("#842028")
    tap_de(out, v, h, co_x, KIEM_LAM, "#545F33", yem=False, dai=10)
    return out


def ao_khoac(body, v, h, co_x, mau, mau_trong, vat=2, ve=False):
    """Áo khoác dài tay mở vạt: hướng trước lộ áo trong cổ tròn thành chữ V hẹp dần rồi dải 3 px tới mép vạt, ve lật tối (ve)
    hoặc nẹp sáng; hướng sau, nghiêng: cổ đứng."""
    out, vung, trong = ao(body, v, h, co_x, mau, "dai", "tron" if h in TRUOC else "dung", mau_trong[1] if h in TRUOC else
                          (mau[1] if ve else mau[3]), vat=vat)
    T = v["ao"]
    if not T.any():
        return out, vung, trong
    t0, t1 = _hang(T)
    if h in TRUOC:
        cx = _giua(h, co_x)
        yd = _eo(v) + vat - 1
        da = np.isin(out, dp.IDA)
        for y in range(t0, yd):
            nua = max(2, 6 - (y - t0) // 2)
            for x in range(cx - nua + 1, cx + nua):
                if vung[y, x] and not da[y, x] and out[y, x] != _I(mau_trong[1]):
                    out[y, x] = _I(mau_trong[0] if x < cx + nua - 1 else mau_trong[1])
            for ben in (-1, 1):
                x = cx + ben * nua
                if vung[y, x]:
                    out[y, x] = dp.IV
                if y - t0 < 9:  # ve lật (to, viền ngoài) hoặc nẹp, màu sáng bắt nắng
                    for i in (1, 2):
                        if vung[y, x + ben * i] and out[y, x + ben * i] != dp.IV:
                            out[y, x + ben * i] = _I(mau[3])
                    if ve and vung[y, x + ben * 3]:
                        out[y, x + ben * 3] = dp.IV
    return out, vung, trong


def ao_khoac_da_nau(body, v, h, k, co_x, goc):
    """Bác tài xe khách Đồi: áo khoác da nâu ve to lộ áo trong xám."""
    return ao_khoac(body, v, h, co_x, DA_NAU, ("#A1A09B", "#878378"), vat=3, ve=True)[0]


def ao_khoac_da_ngoai(body, v, h, k, co_x, goc):
    """Anh Kiệt: áo khoác dã ngoại cam mở vạt lộ áo thun xanh lá, hai túi ngực."""
    out, vung, trong = ao_khoac(body, v, h, co_x, CAM, ("#49A836", "#309533"), vat=2)
    T = v["ao"]
    if T.any():
        hai_tui(out, vung, h, co_x, _hang(T)[0] + 7, CAM[1], None, w=5, hh=4, cach=3)
    return out


def ao_khoac_hong_may_anh(body, v, h, k, co_x, goc):
    """Chị Thảo: áo khoác hồng khoá kéo cổ đứng, máy ảnh đeo cổ (hướng sau chỉ dây vắt gáy)."""
    out, vung, trong = ao(body, v, h, co_x, HONG, "dai", "dung", "#F7B3C9", vat=2)
    T = v["ao"]
    if not T.any():
        return out
    t0, t1 = _hang(T)
    cx = _giua(h, co_x)
    day = _I("#3B3742")
    may = {"hinh": ["kkkkkk", "kgggsk", "kgookk", "kgggkk", "kkkkkk"], "k": dp.V, "g": "#69675D", "o": "#3CBBF0", "s": "#D7D5D4"}
    if h in TRUOC:
        nep(out, vung, h, co_x, t0, _eo(v) + 1, "#D7D5D4")
        for i in range(7):  # dây đeo chữ V
            for x in (cx - 4 + i * 4 // 7, cx + 4 - i * 4 // 7):
                if vung[t0 + i, x]:
                    out[t0 + i, x] = day
        dp.dan_mau(out, vung, may, cx - 3, t0 + 7)
    elif h == "trai":
        xs = np.where(T[t0 + 7])[0]
        if len(xs):
            dp.dan_mau(out, np.ones_like(T), {"hinh": ["kkkk", "kggk", "kook", "kkkk"], "k": dp.V, "g": "#69675D", "o": "#3CBBF0"},
                       int(xs.min()) - 2, t0 + 6)
            for y in range(t0, t0 + 6):
                x = int(xs.min()) + 2 + (t0 + 6 - y) // 3
                if vung[y, x]:
                    out[y, x] = day
    else:
        ys, xs_ = _luoi(out.shape)
        out[vung & (ys == t0) & (np.abs(xs_ - cx) <= 5)] = day
    return out


def ao_dong_phuc(body, v, h, co_x, mau, dai, khuy=None, cau=False, quan_hieu=None, phu_hieu=None, nhet=False, vat=0, co_mau=None):
    """Áo đồng phục cổ bẻ: nẹp khuy, hai túi nắp, cầu vai (cau), quân hiệu ở hai vạt cổ, phù hiệu trên ngực và tay áo gần."""
    out, vung, trong = ao(body, v, h, co_x, mau, dai, "be", co_mau or mau[3], vat=vat, nhet=nhet)
    T = v["ao"]
    if not T.any():
        return out
    t0, t1 = _hang(T)
    cx = _giua(h, co_x)
    if cau:  # cau: True (tông tối của áo) hoặc màu cầu vai
        cau_vai(out, vung, v, h, co_x, mau[1] if cau is True else cau, khuy)
    nep(out, vung, h, co_x, t0 + 5, _eo(v) - 1, mau[1], khuy)
    hai_tui(out, vung, h, co_x, t0 + 7, mau[1], khuy, w=5, hh=4, cach=2)
    if quan_hieu and h in TRUOC:  # đầu hai vạt cổ
        for ben in (-1, 1):
            _dat(out, vung, [(cx + ben * 3, t0 + 2), (cx + ben * 4, t0 + 1)], quan_hieu)
    if phu_hieu:
        ys, xs = _luoi(out.shape)
        ta = vung & ~T & ~np.isin(out, [dp.IV]) & (ys >= t0 + 3) & (ys <= t0 + 5)
        if h in TRUOC:
            _dat(out, vung, [(cx - 6, t0 + 5), (cx - 5, t0 + 5), (cx - 6, t0 + 4), (cx - 5, t0 + 4)], phu_hieu)
        if h in ("trai", "len-trai") and ta.any():  # phù hiệu tay áo gần
            yy, xx = np.where(ta)
            sel = xx >= np.median(xx) if h == "trai" else xx <= np.median(xx)
            for y, x in list(zip(yy[sel], xx[sel]))[:4]:
                out[y, x] = _I(phu_hieu)
    return out


def ao_cong_an(body, v, h, k, co_x, goc):
    """Công an xã: xanh ô liu dài tay, cầu vai đỏ, hai túi nắp, khuy vàng, quân hiệu đỏ ở cổ, bỏ thùng thắt lưng."""
    return ao_dong_phuc(body, v, h, co_x, CONG_AN, "dai", KIM, cau="#D94935", quan_hieu="#D94935", nhet=True)


def ao_kiem_lam(body, v, h, k, co_x, goc):
    """Bác Lâm: đồng phục kiểm lâm xanh rêu, cầu vai, hai túi, phù hiệu vàng ngực và tay."""
    return ao_dong_phuc(body, v, h, co_x, KIEM_LAM, "dai", KIM, cau=True, phu_hieu=KIM, vat=2)


def ao_dong_phuc_xanh(body, v, h, k, co_x, goc):
    """Bác tài xe khách: đồng phục xanh cổ bẻ xanh đậm, hai túi ngực."""
    return ao_dong_phuc(body, v, h, co_x, XANH, TAY_NGAN, "#D7D5D4", vat=1, co_mau="#135378")


def ao_so_mi_bo(body, v, h, k, co_x, goc):
    """Chú Ba: sơ mi bò dài tay hai túi nắp, khuy bạc."""
    return ao_dong_phuc(body, v, h, co_x, BO, "dai", "#D7D5D4", vat=2)


def ao_gile_cau(body, v, h, k, co_x, goc):
    """Anh Tuấn: áo thun cam, gile câu kaki rêu mở giữa, bốn túi trước, túi lớn sau lưng."""
    out, vung, trong = ao(body, v, h, co_x, CAM, TAY_NGAN, "tron", CAM[1], vat=2)
    T = v["ao"]
    if not T.any():
        return out
    t0, t1 = _hang(T)
    ys, xs = _luoi(out.shape)
    gi = (T | (vung & v["quan"])) & ~v["vien"]
    if h in TRUOC:
        gi &= ys >= t0 + 1
    out[gi] = dp.to_lai(body, gi, dp.doi_tong(*KAKI))[gi]
    out[gi & (ys == _eo(v) + 1)] = dp.IV
    out[gi & dp.ke4(vung & ~gi & ~v["vien"] & (ys > t0))] = dp.IV  # mép nách, mép cổ gile
    if h in TRUOC:
        cx = _giua(h, co_x)
        for y in range(t0, _eo(v) + 1):
            for x in range(cx - 1, cx + 2):
                if gi[y, x]:
                    out[y, x] = _I(CAM[0] if x < cx + 1 else CAM[1])
            for x in (cx - 2, cx + 2):
                if gi[y, x]:
                    out[y, x] = dp.IV
        for dx, dy, w, hh in ((-8, 5, 5, 3), (4, 5, 5, 3), (-8, 11, 5, 4), (4, 11, 5, 4)):
            tui(out, gi, cx + dx, t0 + dy, w, hh, KAKI[1])
    elif h in SAU:
        cx = (co_x[0] + co_x[1]) // 2
        tui(out, gi, cx - 5, t0 + 9, 10, 5, KAKI[1])
    else:
        xs_ = np.where(T[t0 + 8])[0]
        if len(xs_):
            tui(out, gi, int(xs_.min()) + 1, t0 + 7, 4, 4, KAKI[1])
    return out


def ao_ba_ba(body, v, h, co_x, mau, khuy="#F6F2E8"):
    """Áo bà ba: dài tay, cổ tròn, vạt dài phủ hông xẻ tà hai bên, nẹp khuy giữa, hai túi vạt dưới."""
    VAT = 5
    out, vung, trong = ao(body, v, h, co_x, mau, "dai", "tron", mau[1], vat=VAT)
    T = v["ao"]
    if not T.any():
        return out
    t0, t1 = _hang(T)
    eo = _eo(v)
    Q = v["quan"]
    if h != "trai" and Q.any():  # xẻ tà: mép ngoài vạt khuyết 2 hàng cuối
        for y in range(eo + VAT - 3, eo + VAT - 1):
            xs = np.where(Q[y])[0]
            if len(xs):
                out[y, xs.min()] = out[y, xs.max()] = dp.IV
    if h in TRUOC:
        cx = _giua(h, co_x)
        for y in range(t0 + 2, eo + VAT - 1):
            if vung[y, cx] and out[y, cx] != dp.IV:
                out[y, cx] = _I(khuy) if (y - t0) % 4 == 0 else _I(mau[1])
        for x0 in (cx - 8, cx + 4):  # hai túi vạt dưới: miệng túi và hai cạnh
            for x in range(x0, x0 + 5):
                if vung[eo - 2, x]:
                    out[eo - 2, x] = _I(mau[1])
            for y in range(eo - 1, eo + 2):
                for x in (x0, x0 + 4):
                    if vung[y, x]:
                        out[y, x] = _I(mau[1])
    return out


def ao_ba_ba_nau(body, v, h, k, co_x, goc):
    """Ông Ba, cụ Tám, Ba Chọi: áo bà ba nâu."""
    return ao_ba_ba(body, v, h, co_x, NAU)


def ao_ba_ba_tim(body, v, h, k, co_x, goc):
    """Cô Ba: áo bà ba tím."""
    return ao_ba_ba(body, v, h, co_x, TIM)


def ao_ba_ba_khan_ran(body, v, h, k, co_x, goc):
    """Bà Sáu: bà ba nâu đỏ, khăn rằn ca rô quàng cổ (khăn của khan-ran-co)."""
    out = ao_ba_ba(body, v, h, co_x, NAU_DO)
    khan = dp.khan_ran_co(body, v, h, co_x, goc)
    return np.where(khan >= 0, khan, out)


def ao_dai_xanh_ngoc(body, v, h, k, co_x, goc):
    """Cô Mai: áo dài xanh ngọc viền kim tuyến (ao_dai đổi tông đỏ), hoa thoi kim tuyến trên tà."""
    out = dp.ao_dai(body, v, h, co_x, goc)
    for a, b in (("#D94935", "#22AEB0"), ("#AD2E21", "#138A93"), ("#E63A22", "#3FCDC4")):
        out[out == _I(a)] = _I(b)
    if h != "trai" and v["quan"].any():
        eo = _eo(v)
        ta = np.isin(out, [_I("#22AEB0"), _I("#138A93")]) & (np.arange(out.shape[0])[:, None] >= eo)
        xs = np.where(ta.any(0))[0]
        if len(xs):
            cx = (xs.min() + xs.max()) // 2
            thoi = {"hinh": [".y.", "y.y", ".y."], "y": KIM}
            for dx, dy in ((-2, 3), (1, 10)):
                dp.dan_mau(out, ta & ~dp.bien_ngoai(ta), thoi, cx + dx - 1, eo + dy)
    return out


def vay_yem_hong(body, v, h, k, co_x, goc):
    """Bé Na: áo thun trắng, váy yếm hồng (yếm ngực có túi trái tim, dây vai; sau lưng dây chéo), váy xoè trên gối, che quần."""
    out, vung, trong = ao(body, v, h, co_x, TRANG, 3, "tron", "#D7D5D4")
    T, Q = v["ao"], v["quan"]
    if not T.any():
        return out
    ys, xs = _luoi(out.shape)
    t0, t1 = _hang(T)
    eo = _eo(v)
    # váy: mỗi hàng từ eo phủ kín bề ngang quần + 4 px ống, xoè 1 px mỗi 4 hàng; không phủ bàn tay buông bên hông
    goc_vay = Q | dp.keo_chan(v, 4)
    vay = np.zeros_like(goc_vay)
    for y in range(eo, _hang(goc_vay)[1] + 1):
        x_ = np.where(goc_vay[y])[0]
        if len(x_):
            f = (y - eo) // 4
            vay[y, x_.min() - f:x_.max() + f + 1] = True
    vay &= ~(v["tay"] | (v["vien"] & dp.gian(v["tay"], 1) & ~Q))
    out = np.where(vay, dp.to_lai(body, vay, dp.doi_tong(*HONG)), out)
    out[vay & np.isin(body, [dp.IV, dp.IV2]) & ~dp.bien_ngoai(vay)] = _I(HONG[1])  # khe giữa hai chân trong váy
    out[dp.bien_ngoai(vay) & (ys > eo)] = dp.IV
    cx = (co_x[0] + co_x[1]) / 2 - (1.5 if h == "xuong-trai" else 0)
    c_g, c_t, c_s = _I(HONG[0]), _I(HONG[1]), _I(HONG[3])
    if h in TRUOC:
        rx = 5 if h == "xuong" else 4
        yem = T & (ys >= t0 + 6) & (np.abs(xs - cx) <= rx)
        out[yem] = c_g
        out[yem & (np.abs(xs - cx) >= rx)] = c_t
        out[yem & (ys == t0 + 6)] = dp.IV
        for ben in (-1, 1):  # dây vai
            x = int(round(cx + ben * (rx - 1)))
            for y in range(t0, t0 + 6):
                if vung[y, x]:
                    out[y, x] = c_t
        dp.dan_mau(out, yem, {"hinh": ["s.s", "sss", ".s."], "s": "#F7B3C9"}, int(round(cx)) - 1, t0 + 9)
    elif h in SAU:
        n = max(1, eo - t0)
        for i in range(n):
            for x in (int(round(cx - 6 + i * 12 / n)), int(round(cx + 6 - i * 12 / n))):
                if T[t0 + i, x]:
                    out[t0 + i, x] = c_t
    else:
        xa = np.where(T[t0 + 8])[0]
        if len(xa):
            yem = T & (ys >= t0 + 7) & (xs <= xa.min() + 3)
            out[yem] = c_g
            out[yem & (ys == t0 + 7)] = dp.IV
    out[vay & (ys == eo) & ~dp.bien_ngoai(vay)] = c_t  # eo váy
    out[vay & (ys == eo + 1) & ~dp.bien_ngoai(vay)] = c_s
    return out


# ---------------------------------------------------------------- quần dài
def quan_dai(body, v, h, mau, ly=False):
    """Quần dài tới mắt cá: quần đùi + ống (da chân trừ bàn chân), 3 tông, viền gấu; ly: đường ly giữa ống (trừ hướng nghiêng)."""
    Q = v["quan"]
    ong = dp.chan_tru_ban(v, 1)
    vung = Q | ong
    vung |= np.isfinite(dp.dia_ly(vung | v["le"], vung, 3)) & v["le"]  # ô màu lạ (bóng gối, đốm trắng) trong ống quần
    out = dp.to_lai(body, vung, dp.doi_tong(*mau))
    out[vung & ~np.roll(vung, -1, 0) & ong] = dp.IV
    if ly and h != "trai" and Q.any():
        trong = vung & ~np.isin(out, [dp.IV, dp.IV2]) & ~dp.bien_ngoai(vung)
        for y in range(_hang(Q)[1] - 4, out.shape[0]):
            xs = np.where(trong[y])[0]
            if not len(xs):
                continue
            doan = np.split(xs, np.where(np.diff(xs) > 1)[0] + 1)
            if len(doan) < 2:
                continue
            for d in doan:
                if len(d) >= 5:
                    out[y, d[len(d) // 2]] = _I(mau[1])
    return out


def quan_dai_den(body, v, h, k, co_x, goc):
    return quan_dai(body, v, h, DEN)


def quan_tay_xam(body, v, h, k, co_x, goc):
    return quan_dai(body, v, h, XAM, ly=True)


def quan_cong_an(body, v, h, k, co_x, goc):
    return quan_dai(body, v, h, CONG_AN, ly=True)


def quan_kiem_lam(body, v, h, k, co_x, goc):
    return quan_dai(body, v, h, KIEM_LAM)


def quan_tap_trang(body, v, h, k, co_x, goc):
    return quan_dai(body, v, h, TRANG)


AO = {
    "ao-ba-ba-khan-ran": ao_ba_ba_khan_ran, "ao-ba-ba-nau": ao_ba_ba_nau, "ao-ba-ba-tim": ao_ba_ba_tim,
    "ao-ba-lo-den-xich": ao_ba_lo_den_xich, "ao-binh-chich": ao_binh_chich, "ao-cong-an": ao_cong_an,
    "ao-dai-xanh-ngoc": ao_dai_xanh_ngoc, "ao-dong-phuc-xanh": ao_dong_phuc_xanh, "ao-gile-cau": ao_gile_cau,
    "ao-khoac-da-nau": ao_khoac_da_nau, "ao-khoac-da-ngoai": ao_khoac_da_ngoai, "ao-khoac-hong-may-anh": ao_khoac_hong_may_anh,
    "ao-kiem-lam": ao_kiem_lam, "ao-len-tap-de": ao_len_tap_de, "ao-so-mi-bo": ao_so_mi_bo, "ao-so-mi-hoa-do": ao_so_mi_hoa_do,
    "ao-so-mi-hoa-vang": ao_so_mi_hoa_vang, "ao-so-mi-trang": ao_so_mi_trang, "ao-tap-trang": ao_tap_trang,
    "ao-thun-tap-de": ao_thun_tap_de, "ao-thun-xam": ao_thun_xam, "vay-yem-hong": vay_yem_hong,
}
QUAN = {"quan-cong-an": quan_cong_an, "quan-dai-den": quan_dai_den, "quan-kiem-lam": quan_kiem_lam,
        "quan-tap-trang": quan_tap_trang, "quan-tay-xam": quan_tay_xam}
CHE = {"ao-dai-xanh-ngoc": ["quan"], "vay-yem-hong": ["quan"]}


def _sach(v):
    """Ba lỗ chỉ giữ khối thân (bỏ đốm trắng lẻ AI vẽ trên chân, kẻo áo tô màu lên chân); ô màu lạ dưới eo (không viền, da, dép,
    quần) gom vào 'le' để quần dài phủ kín."""
    T = v["ao"]
    n, lab, st, _ = dp.cv2.connectedComponentsWithStats(T.astype(np.uint8), connectivity=8)
    giu = np.isin(lab, [i for i in range(1, n) if st[i, 4] >= 12])
    v2 = dict(v, ao=giu)
    ys, _ = _luoi(T.shape)
    v2["le"] = (v["co"] & ~v["vien"] & ~v["dep"] & ~v["tay"] & ~v["chan"] & ~v["quan"] & ~giu & (ys >= _eo(v2))
                & ~dp.gian(v["dep"], 2))
    return v2


def them(ctx):
    global dp
    dp = ctx.dp
    for o, bang in (("ao", AO), ("quan", QUAN)):
        for id_, ham in bang.items():
            ctx.khung(f"{o}/{id_}", lambda body, v, h, k, co_x, goc, ham=ham: ham(body, _sach(v), h, k, co_x, goc))
    for id_, o in CHE.items():
        ctx.che(f"ao/{id_}", o)
