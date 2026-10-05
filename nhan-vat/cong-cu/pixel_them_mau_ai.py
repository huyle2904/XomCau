"""DOB (cách B): vẽ lại áo, quần, váy xấu theo mẫu GPT Image 2, đè món cùng id của dung_pixel.py và pixel_them_ao_quan.py (tệp
này nạp sau theo tên). Mẫu: nguon/pixel/mau-*.webp, cậu bé mặc định đứng 5 hướng, mỗi hàng một món (SHEET).
- Thân áo (túi, cầu vai, cúc, phù hiệu, yếm, tạp dề, quai, hoa) bắt lưới từ mẫu, ép về bảng của món, khớp đầu vào khung đứng rồi
  dán lên ô vải thân của từng khung theo mốc (đỉnh ba lỗ, giữa ngực). Phần cứng (tạp dề dưới eo, tà áo dài, bình ắc quy) dán nguyên
  theo mốc thân, tà áo dài nghiêng theo chân.
- Tay áo, quần, váy vẽ code 3 tông theo bóng khung đã lọc đa số và bỏ mảng nhỏ (không lấm tấm); quần phủ mọi ô lạ trong ống."""
import copy
import hashlib
import importlib.util
import json
import pickle
from pathlib import Path

import cv2
import numpy as np

MAU_CODE = {"#4A78D0": "xanh đồng phục sáng (tài xế)"}

SHEET = {
    "mau-dong-phuc": ["ao-kiem-lam", "ao-dong-phuc-xanh", "ao-so-mi-bo"],
    "mau-vay-tap-de": ["vay-hoa", "vay-yem-hong", "ao-thun-tap-de"],
    "mau-gile-binh-ao-dai": ["ao-gile-cau", "ao-binh-chich", "ao-dai-xanh-ngoc"],
}
# mau-quan-dai.webp (công an, quần tây xám, đồ tập trắng): chỉ lấy tông quần (đã chép vào QUAN), không dán
P = 14  # lề ngang của mẫu đã khớp (váy, bình ắc quy rộng hơn thân)
V3 = {"#362824", "#382517", "#3F2E2B"}  # viền, nét tối của mẫu -> viền nhân vật

# tông (sáng, giữa, tối) lấy từ mẫu
KIEM_LAM = ("#83924F", "#6D7B42", "#545F33")
XANH = ("#4A78D0", "#2E5BB8", "#21428A")
BO = ("#5880B0", "#3E6292", "#135378")
TRANG = ("#F6F2E8", "#F6F2E8", "#D7D5D4")
HONG = ("#F7B3C9", "#F586BA", "#CC6890")
XANH_HOA = ("#B2E7F7", "#5DC7FD", "#0EA7EA")
CAM = ("#F0924A", "#D9732F", "#A8541F")
KAKI = ("#9A9660", "#858253", "#69663F")
NGOC = ("#3FCDC4", "#22AEB0", "#138A93")
NAU = ("#804F2B", "#603820", "#382517")
QUAN = {  # id: (tông, đường ly)
    "quan-cong-an": (("#6C8C42", "#577636", "#425A2A"), True),
    "quan-kiem-lam": (KIEM_LAM, False),
    "quan-tay-xam": (("#A1A09B", "#878378", "#69675D"), True),
    "quan-tap-trang": (("#F6F2E8", "#EADBBD", "#CBB799"), False),
    "quan-dai-den": (("#5D5968", "#4C4855", "#3B3742"), False),
    "quan-jean": (("#3299C7", "#0770B1", "#135378"), False),
}
KIM = "#F0C254"
# áo: tông vải, tay (px hoặc 'dai'), cổ, màu cổ, vạt, bỏ thùng, bảng mẫu (thêm tông vải, viền), màu phần cứng dán nguyên
AO = {
    "ao-kiem-lam": dict(mau=KIEM_LAM, dai="dai", co="be", co_mau=KIEM_LAM[0], nhet=True, bang=["#44473A", KIM]),
    "ao-dong-phuc-xanh": dict(mau=XANH, dai=6, co="be", co_mau="#2C3256", vat=1, bang=["#2C3256", "#D7D5D4"]),
    "ao-so-mi-bo": dict(mau=BO, dai="dai", co="be", co_mau=BO[0], vat=2, bang=["#B49871", "#D7D5D4"]),
    "vay-hoa": dict(mau=XANH_HOA, dai=4, co="tron", co_mau="#F6F2E8", bang=["#F6F2E8", "#F7E82A"], vay=XANH_HOA, hoa=True),
    "vay-yem-hong": dict(mau=TRANG, dai=4, co="tron", co_mau="#D7D5D4", bang=list(HONG) + ["#E7226B", "#E63A22"], vay=HONG),
    "ao-thun-tap-de": dict(mau=TRANG, dai=6, co="tron", co_mau="#D7D5D4", bang=list(NAU) + ["#EADBBD", "#5DC7FD", "#3CBBF0"],
                           tap_de=True),
    "ao-gile-cau": dict(mau=CAM, dai=6, co="tron", co_mau=CAM[2], vat=2, bang=list(KAKI) + ["#B49871"], cung=list(KAKI)),
    "ao-binh-chich": dict(mau=KAKI, dai=6, co="tron", co_mau=KAKI[2], bang=["#44473A", "#69675D", "#4C4855", "#E63A22"],
                          cung=["#69675D", "#4C4855", "#3B3742", "#E63A22"], sau=True),
    "ao-dai-xanh-ngoc": dict(mau=NGOC, dai="dai", co="dung", co_mau=KIM, bang=[KIM, "#F7E82A", "#E7AC1F"],
                             cung=list(NGOC) + [KIM, "#F7E82A", "#E7AC1F"], nghieng=True, quan=TRANG),
}
CHE = {"vay-hoa": ["quan"], "vay-yem-hong": ["quan"], "ao-dai-xanh-ngoc": ["quan"]}

dp = aq = None


def _I(h):
    return h if isinstance(h, (int, np.integer)) else dp.I(h)


def _nap_aq():
    """pixel_them_ao_quan (khối áo, cổ, tạp dề, _sach) nạp riêng một bản; dung_pixel nạp plugin không qua sys.modules."""
    p = Path(__file__).with_name("pixel_them_ao_quan.py")
    spec = importlib.util.spec_from_file_location("_aq_mau_ai", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.dp = dp
    return m


# ---------------------------------------------------------------- mẫu
def bat_mau(ctx, ten):
    """Bắt lưới sheet mẫu: cỡ khối theo chiều cao hình hướng xuống so khung đứng nam; bảng: cả bảng trừ màu cấm gốc của map
    (màu vải PB4 dùng được). Có đệm trong %TEMP%."""
    PL = dp.PL
    n_map = len(json.loads(PL.BANG_MAP.read_text(encoding="utf-8"))["mau"])
    B2 = copy.copy(ctx.B)
    B2.cam = [i for i in ctx.B.cam if i < n_map]
    p = dp.NGUON / f"{ten}.webp"
    khoa = hashlib.sha1(f"{p.stat().st_mtime_ns}{ctx.B.hex}{B2.cam}{Path(PL.__file__).stat().st_mtime_ns}".encode()).hexdigest()
    dem = dp.DEM.with_name(f"xomcau-pixel-dem-{ten}.pkl")
    if dem.exists():
        d = pickle.loads(dem.read_bytes())
        if d["khoa"] == khoa:
            return d["o"]
    a = PL.nap_sheet(p)
    hop = PL.cat_hinh(a, 5)
    x0, y0, x1, y1, _ = hop[0][0]
    k = (y1 - y0) / ctx.REF["xuong"].shape[0]
    o = [[dp.loc_nhom(dp.khu_dom(PL.bat_hinh(a, h_, k, B2)), dp.IDA) for h_ in hang] for hang in hop]
    dem.write_bytes(pickle.dumps({"khoa": khoa, "o": o}))
    return o


def khop_mau(G, R, cut):
    """Dời hình mẫu vào khung đứng nam (lề P hai bên): khớp đầu (cùng cậu bé mặc định)."""
    Rp = np.pad(R, ((0, 0), (P, P)), constant_values=-1)
    tot = None
    for dy in range(-12, 13):
        for dx in range(P - 16, P + 17):
            S = dp.dich(G, dx, dy, Rp.shape)
            sc = ((S[:cut] == Rp[:cut]) & (Rp[:cut] >= 0)).sum()
            if tot is None or sc > tot[0]:
                tot = (sc, dx, dy)
    return dp.dich(G, tot[1], tot[2], Rp.shape)


# ---------------------------------------------------------------- tông vải không lấm tấm
def _lop_sang(body, m):
    """Lớp sáng (0), giữa (1), tối (2) theo màu khung trong m: mỗi nhóm màu (da, xanh than, trắng ba lỗ, tóc) lấy màu nhiều nhất
    nhóm làm giữa, sáng hơn là sáng, tối hơn là tối; quần đùi và da chân cùng ra tông giữa, không lệch nhau ở gối."""
    L = np.ones(body.shape, np.int8)
    sang = dp.B.lab[:, 0]
    for nhom in (dp.IDA + [dp.IMA], dp.IXT, dp.ITRANG, dp.ITOC):
        g = m & np.isin(body, nhom)
        if not g.any():
            continue
        mau, so = np.unique(body[g], return_counts=True)
        moc = sang[mau[so.argmax()]]
        for c in mau:
            L[g & (body == c)] = 0 if sang[c] > moc + 3 else 2 if sang[c] < moc - 3 else 1
    return L


def tong(body, m, lan=2, nho=6):
    """Lớp sáng tối trong m: lọc đa số 3x3 (lan lần) rồi mảng sáng, tối nhỏ hơn nho ô về giữa."""
    L = np.where(m, _lop_sang(body, m), -1)
    for _ in range(lan):
        p = np.pad(L, 1, constant_values=-1)
        nb = np.stack([p[y:y + L.shape[0], x:x + L.shape[1]] for y in range(3) for x in range(3)], -1)
        dem = np.stack([(nb == c).sum(-1) for c in range(3)], -1)
        cu = np.take_along_axis(dem, np.clip(L, 0, 2)[..., None].astype(np.int64), -1)[..., 0]
        L = np.where(m, np.where(cu >= dem.max(-1), L, dem.argmax(-1)), -1).astype(np.int8)
    for c in (0, 2):
        n, lab, st, _ = cv2.connectedComponentsWithStats((L == c).astype(np.uint8), connectivity=4)
        L[np.isin(lab, [i for i in range(1, n) if st[i, 4] < nho])] = 1
    return L


def to3(out, body, m, mau):
    L = tong(body, m)
    for c in range(3):
        out[m & (L == c)] = _I(mau[c])


# ---------------------------------------------------------------- quần dài
def vung_quan(body, v):
    """Ống quần: quần đùi + da chân trừ bàn chân + mọi ô lạ nối với chúng (đốm trắng, nét tóc AI trên chân) + lỗ kín bên trong
    (kể cả chấm viền lẻ). Trả ô vải (không viền)."""
    Q, ong = v["quan"], dp.chan_tru_ban(v, 1)
    goc = Q | ong
    n, lab = cv2.connectedComponents((goc | v["le"]).astype(np.uint8), connectivity=4)
    vung = np.isin(lab, np.unique(lab[goc]))
    # chấm viền lẻ (<= 3 ô) nằm kín trong vải
    vien = v["vien"]
    n, lab, st, _ = cv2.connectedComponentsWithStats(vien.astype(np.uint8), connectivity=8)
    for i in range(1, n):
        if st[i, 4] <= 3:
            c = lab == i
            if (dp.ke4(c) & ~c <= vung).all():
                vung |= c
    # lỗ kín: ô không phải vải, không viền bị vải + viền bao (không thông ra nền), không phải tay, dép, áo
    kin = (vung | vien).astype(np.uint8)
    n, lab = cv2.connectedComponents(1 - kin, connectivity=4)
    bien = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    lo = ~kin.astype(bool) & ~np.isin(lab, bien) & ~v["tay"] & ~v["dep"] & ~v["ao"] & (body >= 0)
    lo &= dp.gian(vung, 1)
    return vung | lo


def quan_dai(body, v, h, mau, ly=False, gau=None):
    """Quần dài tới mắt cá: 3 tông theo bóng khung đã lọc, viền gấu; ly: đường ly tông tối giữa mỗi ống (trừ hướng nghiêng);
    gau: màu chỉ gấu (jean)."""
    vung = vung_quan(body, v)
    out = np.full(body.shape, -1, np.int32)
    to3(out, body, vung, mau)
    ong = dp.chan_tru_ban(v, 1)
    day = vung & ~np.roll(vung, -1, 0) & ong
    out[day] = dp.IV
    if gau:
        g = np.roll(day, -1, 0) & vung & ~day & ong
        out[g & (np.arange(body.shape[1])[None, :] % 2 == 0)] = _I(gau)
    Q = v["quan"]
    if ly and h != "trai" and Q.any():
        trong = vung & ~dp.bien_ngoai(vung) & ~day
        y0 = np.where(Q.any(1))[0].max() - 4
        for y in range(y0, body.shape[0]):
            xs = np.where(trong[y])[0]
            if not len(xs):
                continue
            doan = np.split(xs, np.where(np.diff(xs) > 1)[0] + 1)
            if len(doan) < 2:
                continue
            for d in doan:
                if len(d) >= 5:
                    out[y, d[len(d) // 2]] = _I(mau[2])
    return out


# ---------------------------------------------------------------- áo theo mẫu
def _co_ban(body, v, h, co_x, c):
    """Khối áo code (aq.ao) với tông vải lọc lại; trả (ảnh, vùng, ô vải, ô thân để dán mẫu, hàng eo)."""
    m = c["mau"]
    out, vung, trong = aq.ao(body, v, h, co_x, (m[1], m[2], m[2], m[0]), c["dai"], c["co"], c["co_mau"], c.get("vat", 0),
                             c.get("nhet", False))
    if not vung.any():
        return out, vung, trong, trong, 0
    vai = trong & np.isin(out, [_I(x) for x in m])
    to3(out, body, vai, m)
    ta = dp.tay_ao(v, co_x, c["dai"])
    return out, vung, trong, trong & ~ta, trong & ta, aq._eo(v)


def lam_min(g, mau, nho=3):
    """Ô tông sáng, tối của mẫu thành mảng nhỏ (< nho ô, 8 hướng) về tông giữa: hết lấm tấm mà giữ nét 1 px dài (mép túi, nẹp)."""
    ii = [_I(x) for x in mau]
    out = g.copy()
    for i in (ii[0], ii[2]):
        n, lab, st, _ = cv2.connectedComponentsWithStats((g == i).astype(np.uint8), connectivity=8)
        out[np.isin(lab, [j for j in range(1, n) if st[j, 4] < nho])] = ii[1]
    return out


def mau_mon(ctx, G, h, c):
    """Mẫu đã khớp (lề P) -> (ảnh ép bảng món, ô dán được trên thân, ô phần cứng, đỉnh ba lỗ, giữa ngực) theo khung đứng."""
    t = ctx.than[(h, "dung")]
    body, v = t["body"], aq._sach(t["v"])
    co_x = ctx.co_x(h, "dung")
    _, vung, _, than, tay, eo = _co_ban(body, v, h, co_x, c)
    bang = [dp.V] + list(c["mau"]) + c["bang"] + c.get("cung", [])
    g = np.where(np.isin(G, [_I(x) for x in V3]), dp.IV, G)
    vai = (g >= 0) & ~np.isin(g, dp.IDA + dp.ITOC)  # má (hồng) cũng là màu yếm váy: không bỏ
    g = dp.ep_bang(np.where(vai, g, -1), bang)
    # tông vải theo độ sáng màu mẫu so với màu vải nhiều nhất (mẫu sáng tối khác bảng món)
    ii = [_I(x) for x in c["mau"]]
    vm = np.isin(g, ii)
    if vm.any():
        sang = dp.B.lab[:, 0]
        mau_g, so = np.unique(G[vm], return_counts=True)
        moc = sang[mau_g[so.argmax()]]
        s = sang[G[vm]]
        g[vm] = np.where(s > moc + 4, ii[0], np.where(s < moc - 16, dp.IV, np.where(s < moc - 4, ii[2], ii[1])))
    g = lam_min(dp.khu_dom(g, 1), c["mau"])
    vai_trong = vai & ~dp.ke4(~vai)  # bỏ viền ngoài của áo mẫu
    pad = lambda a: np.pad(a, ((0, 0), (P, P)))
    trong = vai_trong & ~dp.bien_ngoai(pad(vung))
    dan, dan_tay = pad(than) & trong, pad(tay) & trong
    cung = np.zeros_like(dan)
    if c.get("cung"):
        ys = np.arange(g.shape[0])[:, None]
        day = np.where((ctx.REF[h] >= 0).any(1))[0].max()
        tren = (ys >= dp.CAT[h]) & (ys <= day - 6)  # dưới cằm, trên mắt cá (bỏ dép mẫu)
        if c.get("sau"):  # bình ắc quy: khối xám ít sắc (không viền) và dây đỏ, trên hông
            lab_ = dp.B.lab[np.clip(G, 0, None)]
            xam = (np.hypot(lab_[..., 1], lab_[..., 2]) < 10) & (lab_[..., 0] < 55) & ~np.isin(G, [_I(x) for x in V3])
            cm = (xam | np.isin(G, [_I(x) for x in ("#E63A22", "#D94935", "#AD2E21")])) & vai & tren & (ys < eo + 6)
            nho = 15
        else:
            cm = np.isin(g, [_I(x) for x in c["cung"]]) & vai & tren & (ys >= aq._hang(v["ao"])[1] - 1)
            nho = 6
        n, lab, st, _ = cv2.connectedComponentsWithStats(cm.astype(np.uint8), connectivity=8)
        cm = np.isin(lab, [i for i in range(1, n) if st[i, 4] >= nho])
        if c.get("sau"):  # khép, lấp lỗ trong bình (mặt tối bắt lưới thành màu viền)
            cm = cv2.morphologyEx(cm.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool)
            n, lab = cv2.connectedComponents((~cm).astype(np.uint8), connectivity=4)
            bien = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
            cm = (cm | ~np.isin(lab, bien)) & (G >= 0) & tren  # mặt bình tối có thể bắt thành màu tóc
        cung = cm | (dp.gian(cm, 1) & (g == dp.IV) & tren)
    # phần cứng ép riêng về bảng của nó (xám bình ắc quy không lẫn tông vải)
    gv = np.where(np.isin(G, [_I(x) for x in V3]), dp.IV, G)
    gc = dp.khu_dom(dp.ep_bang(np.where(cung, gv, -1), [dp.V] + c.get("cung", [])), 1) if cung.any() else g
    if c.get("sau") and cung.any():  # mặt bình tối (bắt thành màu viền) -> xám than, mép bình giữ viền
        gc[cung & ~dp.bien_ngoai(cung) & (gc == dp.IV)] = _I("#4C4855")
    return dict(g=g, gc=gc, dan=dan, dan_tay=dan_tay, cung=cung, t0=aq._hang(v["ao"])[0], cx=aq._giua(h, co_x),
                eo=aq._hang(v["ao"])[1])


def _chan_giua(v):
    """Cột giữa hai bàn chân (10 hàng dưới cùng của da chân, dép)."""
    m = v["chan"] | v["dep"]
    ys = np.where(m.any(1))[0]
    if not len(ys):
        return None
    return np.where(m[ys.max() - 9:].any(0))[0].mean()


def vay(body, v, h, mau, goc, hoa=False):
    """Váy từ eo phủ kín bề ngang quần + 4 px ống, xoè 1 px mỗi 4 hàng (theo dáng chân từng khung); 3 tông: sáng mép trái, tối
    mép phải và nếp xếp theo neo; hoa 3x3 trắng nhuỵ vàng rải theo neo."""
    Q = v["quan"]
    goc_vay = Q | dp.keo_chan(v, 4)
    m = np.zeros_like(goc_vay)
    if not goc_vay.any():
        return np.full(body.shape, -1, np.int32), m
    eo = aq._eo(v)
    for y in range(eo, aq._hang(goc_vay)[1] + 1):
        x_ = np.where(goc_vay[y])[0]
        if len(x_):
            f = (y - eo) // 4
            m[y, max(0, x_.min() - f):x_.max() + f + 1] = True
    m &= ~(v["tay"] | (v["vien"] & dp.gian(v["tay"], 1) & ~Q))
    out = np.full(body.shape, -1, np.int32)
    out[m] = _I(mau[1])
    X, Y = dp.toa_do(body, goc)
    ys, xs = aq._luoi(body.shape)
    for y in range(body.shape[0]):
        x_ = np.where(m[y])[0]
        if len(x_):
            out[y, x_[x_ <= x_.min() + 1]] = _I(mau[0])
            out[y, x_[x_ >= x_.max() - 1]] = _I(mau[2])
    trong = m & ~dp.bien_ngoai(m)
    if not hoa:  # váy trơn: nếp xếp; váy hoa: hoa thay nếp
        out[trong & (X % 5 == 0) & (ys >= eo + 3)] = _I(mau[2])
    out[dp.bien_ngoai(m) & (ys > eo)] = dp.IV
    out[trong & (ys == eo)] = _I(mau[2])  # eo váy
    if hoa:
        canh, nhuy = _I("#F6F2E8"), _I("#F7E82A")
        o = trong & ~dp.ke4(~trong)
        tam = o & ((Y // 6) % 2 == 0) & (X % 8 == 0) & (Y % 6 == 3) | o & ((Y // 6) % 2 == 1) & (X % 8 == 4) & (Y % 6 == 3)
        for y, x in zip(*np.where(tam)):
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                out[y + dy, x + dx] = canh
            out[y, x] = nhuy
    return out, m


def tap_de(out, v, h, co_x, dai=11):
    """Vạt tạp dề dưới eo (yếm, dây cổ, dây lưng, nơ sau lưng dán từ mẫu): hướng trước vạt từ eo tới gối rộng bằng hông, xoè
    1 px mỗi 4 hàng, 3 tông nâu (sáng mép trái, tối mép phải), túi giữa 7x4 viền chỉ kem đứt; nghiêng: mép vạt phía trước."""
    Q, T = v["quan"], v["ao"]
    if not Q.any() or h in aq.SAU:
        return
    eo = aq._eo(v)
    ys, xs = aq._luoi(out.shape)
    nen = (Q | v["chan"] | v["le"] | v["vien"] | T) & ~v["tay"] & ~dp.gian(v["tay"] & (ys >= eo - 2), 1)
    x_ = np.where(Q[eo])[0]
    if h == "trai":
        lo, hi = x_.min() - 1, x_.min() + 5
    else:
        lo, hi = x_.min() + 1, x_.max() - 1
    m = np.zeros(out.shape, bool)
    for y in range(eo, eo + dai):
        f = (y - eo) // 4
        m[y, max(0, lo - f):hi + (0 if h == "trai" else f) + 1] = True
    m &= nen
    sang, giua, toi = (_I(x) for x in NAU)
    out[m] = giua
    for y in range(eo, eo + dai):
        r = np.where(m[y])[0]
        if len(r):
            out[y, r[r <= r.min() + 1]] = sang
            out[y, r[r >= r.max() - 1]] = toi
    out[m & (ys == eo)] = toi  # dây lưng
    out[dp.bien_ngoai(m) & (ys > eo)] = dp.IV
    if h != "trai":  # túi giữa: chỉ kem đứt quanh miệng, hai cạnh, đáy
        cx = int(round((lo + hi) / 2))
        kem = _I("#EADBBD")
        for y in range(eo + 3, eo + 7):
            for x in range(cx - 3, cx + 4):
                vien = y in (eo + 3, eo + 6) or x in (cx - 3, cx + 3)
                if m[y, x] and not dp.bien_ngoai(m)[y, x] and vien and (x + y) % 2 == 0:
                    out[y, x] = kem


def ao_mau(ctx, id_, M):
    c = AO[id_]

    def ham(body, v, h, k, co_x, goc):
        v = aq._sach(v)
        out, vung, trong, than, tay, eo = _co_ban(body, v, h, co_x, c)
        if not vung.any():
            return out
        ys, xs = aq._luoi(body.shape)
        if c.get("quan"):  # áo dài: quần lụa trắng dưới tà
            q = quan_dai(body, v, h, c["quan"])
            out = np.where((q >= 0) & (out < 0), q, out)
        if c.get("vay"):
            vo, vm = vay(body, v, h, c["vay"], goc, c.get("hoa", False))
            out = np.where(vm, vo, out)
        mm = M[h]
        dx, dy = aq._giua(h, co_x) - mm["cx"], aq._hang(v["ao"])[0] - mm["t0"]
        g = dp.dich(mm["g"], dx - P, dy, body.shape)
        dd = lambda a: dp.dich(a.astype(np.uint8), dx - P, dy, body.shape, 0) > 0
        m = (dd(mm["dan"]) & than) | (dd(mm["dan_tay"]) & tay)  # thân vào thân, tay áo vào tay áo
        out[m] = g[m]
        if c.get("tap_de"):
            tap_de(out, v, h, co_x)
        if mm["cung"].any():
            dxc = dx
            if not c.get("sau"):  # phần dưới eo (tà) neo theo mép dưới ba lỗ
                dy = aq._hang(v["ao"])[1] - mm["eo"]
            if c.get("nghieng") and h != "trai":
                c0, c1 = _chan_giua(aq._sach(ctx.than[(h, "dung")]["v"])), _chan_giua(v)
                lech = 0 if c0 is None or c1 is None else c1 - c0 - dx
            cung = np.zeros(body.shape, bool)
            gc = np.full(body.shape, -1, np.int32)
            for y in range(body.shape[0]):
                sy = y - dy
                if not 0 <= sy < mm["g"].shape[0] or not mm["cung"][sy].any():
                    continue
                d = dxc
                if c.get("nghieng") and h != "trai" and sy > mm["eo"]:
                    d += int(round(lech * (sy - mm["eo"]) / max(1, mm["g"].shape[0] - mm["eo"])))
                row = np.where(mm["cung"][sy])[0]
                xx = row + d - P
                ok = (xx >= 0) & (xx < body.shape[1])
                cung[y, xx[ok]] = True
                gc[y, xx[ok]] = mm["gc"][sy, row[ok]]
            tay = v["tay"] | (v["vien"] & dp.gian(v["tay"], 1) & ~dp.gian(v["ao"], 1))
            if not (c.get("sau") and h in aq.SAU):  # bình sau lưng phủ cả vai khi nhìn từ sau
                cung &= ~tay
            cung &= ys <= np.where((body >= 0).any(1))[0].max() - 5  # không đè bàn chân khi bước
            if c.get("sau") and h in aq.TRUOC:
                cung &= body < 0
            elif not c.get("sau"):  # vạt, tà bám thân (khung xoay người không để mảnh vải lơ lửng)
                cung &= dp.gian(body >= 0, 1)
            out[cung] = gc[cung]
        return out
    return ham


def them(ctx):
    global dp, aq
    dp = ctx.dp
    aq = _nap_aq()
    for ten, ids in SHEET.items():
        hang = bat_mau(ctx, ten)
        for id_, Gs in zip(ids, hang):
            M = {h: mau_mon(ctx, khop_mau(Gs[i], ctx.REF[h], dp.CAT[h]), h, AO[id_]) for i, h in enumerate(dp.HUONG)}
            ctx.khung(f"ao/{id_}", ao_mau(ctx, id_, M))
    for id_, (mau, ly) in QUAN.items():
        gau = "#F0C254" if id_ == "quan-jean" else None
        ctx.khung(f"quan/{id_}", lambda body, v, h, k, co_x, goc, mau=mau, ly=ly, gau=gau:
                  quan_dai(body, aq._sach(v), h, mau, ly, gau))
    for id_, o in CHE.items():
        ctx.che(f"ao/{id_}", o)
