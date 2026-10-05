"""Dựng nhân vật pixel B (2 px mỗi ô map) từ sheet GPT Image trong nhan-vat/nguon/pixel/.

python nhan-vat/cong-cu/dung_pixel.py

Ra: nhan-vat/anh/pixel/ (atlas mỗi món một PNG, rig-pixel.json) và nhan-vat/xem/pixel-b.png.
Một thân chung theo khung (huong x khung); đầu trọc, mặt, tóc, nón theo hướng, đặt theo độ dời đầu từng khung;
áo, quần, dép theo khung, cùng neo chân. Đồ dáng thường vẽ bằng code trên mặt nạ vùng của khung.

Plugin: mọi nhan-vat/cong-cu/pixel_them_*.py được nạp; MAU = {"#HEX": "ghi chú"} ở mức module được nối vào cuối
mau-them-pixel.json trước khi dựng bảng màu; them(ctx) gọi sau khi dựng đồ có sẵn (xem class Ctx).
"""
import importlib.util
import hashlib
import json
import pickle
import shutil
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import NHAN_VAT  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pixel_luoi as PL  # noqa: E402

NGUON = NHAN_VAT / "nguon" / "pixel"
RA = NHAN_VAT / "anh" / "pixel"
XEM = NHAN_VAT / "xem" / "pixel-b.png"
DEM = Path(tempfile.gettempdir()) / "xomcau-pixel-dem.pkl"

HUONG = ["xuong", "xuong-trai", "trai", "len-trai", "len"]
# sheet nam: mỗi sheet 2 hàng (khung) x 5 cột (hướng)
SHEET_NAM = [
    ("nam-1-dung-di1", ["dung", "di1"]),
    ("nam-2-di2-di3", ["di2", "di3"]),
    ("nam-3-di4-cho", ["di4", "cho"]),
    ("nam-4-quang1-quang2", ["quang1", "quang2"]),
    ("nam-5-quang3-can", ["quang3", "can"]),
    ("nam-6-keo1-keo2", ["keo1", "keo2"]),
    ("nam-7-gioCa-ngoi", ["gioCa", "ngoi"]),
]
KHUNG = [k for _, ks in SHEET_NAM for k in ks]
TU_THE = {"dung": ["dung"], "di": ["di1", "di2", "di3", "di4"], "quang": ["quang1", "quang2", "quang3"], "cho": ["cho"],
          "can": ["can"], "keo": ["keo1", "keo2"], "gioCa": ["gioCa"], "ngoi": ["ngoi"]}
CAO = 114  # px sprite người đứng (2 px mỗi ô map, người cao 57 ô)
K_NAM = 403 / CAO  # px ảnh AI mỗi px sprite (người đứng sheet nam cao 403 px)
K_NU = 540 / CAO  # sheet 2135x736 (nữ, nón lá, Luffy)
# sheet đồ đội đầu, tóc 5 hướng (người đứng mặc bộ mặc định): (tệp, k px ảnh mỗi px sprite hoặc None = đo theo thân, bảng màu
# hoặc None = cả bảng, các hàng: (ô, id)). Hai sheet đầu là ảnh người dùng duyệt ở bản thử.
NGUON_DAU = [
    ("nu-non-la-5-huong", K_NU, "rong", [("non", "non-la")]),
    ("luffy-5-huong", K_NU, "rong", [("non", "mu-rom-luffy")]),
    ("toc-xoan-mai-bang", K_NAM, None, [("toc", "toc-xoan"), ("toc", "toc-mai-bang")]),
    ("non-tai-beo-rom", K_NAM, None, [("non", "mu-tai-beo"), ("non", "mu-rom")]),
    ("non-bao-hiem-khan-dong", K_NAM, None, [("non", "non-bao-hiem"), ("non", "khan-dong-do")]),
    ("non-ong-sao-nam-moi", K_NAM, None, [("non", "non-ong-sao"), ("non", "non-nam-moi")]),
    ("khan-ran-doan-ngo", None, None, [("non", "khan-ran-doan-ngo")]),
]
# đồ đội đầu vẽ trên chính cậu bé mặc định (sheet PB2): tách bằng phần khác đầu nam đứng; NON_GIU_TOC: giữ cả ô màu tóc (khăn ca rô
# dùng đúng màu tóc), còn lại bỏ tóc lòi dưới vành (tóc thật của người mặc vẽ riêng)
NON_KHAC = {"mu-tai-beo", "mu-rom", "non-bao-hiem", "khan-dong-do", "non-ong-sao", "non-nam-moi", "khan-ran-doan-ngo"}
NON_GIU_TOC = {"khan-ran-doan-ngo"}

# màu
V = "#3F2E2B"  # viền
V2 = "#362824"  # nâu than (mắt, nét tối)
TOC = ["#4A3A3A", "#5E4C4C"]
DA = ["#F1B274", "#F7A95C", "#EE9548", "#E5A14D"]
MA = "#F28C82"
TRANG = ["#F6F2E8", "#D7D5D4", "#A1A09B"]
XANH_THAN = ["#4E5A8C", "#3A4270", "#2C3256"]  # sáng, giữa, tối
DO = ["#E63A22", "#D94935", "#AD2E21"]
BANG_NGUOI = [V, V2] + TOC + DA + [MA] + TRANG + XANH_THAN
BANG_RONG = BANG_NGUOI + DO + ["#C68236", "#A66E3C", "#804F2B", "#F9D78A", "#F0C254", "#E7AC1F", "#CBB799", "#B49871", "#EADBBD"]

# hàng chặn cằm (đầu = các hàng < CAT) và cột cổ của khung đứng từng hướng
CAT = {"xuong": 61, "xuong-trai": 61, "trai": 60, "len-trai": 60, "len": 60}
CO = {"xuong": (31, 39), "xuong-trai": (31, 38), "trai": (31, 37), "len-trai": (28, 40), "len": (28, 42)}
# vùng (x0, y0, x1, y1, toạ độ khung đã bắt lưới) nắm tay vẽ trước đầu
TAY_TRUOC = {
    ("xuong", "quang1"): [(56, 44, 72, 64)],
    ("xuong", "quang2"): [(0, 45, 15, 64), (15, 57, 48, 64)],
    ("xuong", "keo2"): [(10, 57, 56, 65)],
    ("xuong-trai", "quang1"): [(54, 44, 72, 64)],
    ("xuong-trai", "quang2"): [(0, 45, 20, 63), (15, 58, 50, 64)],
    ("xuong-trai", "keo2"): [(10, 57, 56, 65)],
    ("trai", "quang1"): [(50, 47, 68, 64)],
    ("trai", "keo2"): [(14, 58, 52, 65)],
}


def _nap_plugin():
    """Nạp pixel_them_*.py (theo tên); nối màu MAU của chúng vào cuối mau-them-pixel.json (không trùng, không đổi thứ tự cũ)."""
    mods = []
    for p in sorted(Path(__file__).resolve().parent.glob("pixel_them_*.py")):
        spec = importlib.util.spec_from_file_location(p.stem, p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        mods.append(m)
    d = json.loads(PL.MAU_THEM.read_text(encoding="utf-8"))
    co_san = {h.upper() for h in d["mau"]} | {h.upper() for h in json.loads(PL.BANG_MAP.read_text(encoding="utf-8"))["mau"]}
    moi = {h.upper(): g for m in mods for h, g in {**getattr(m, "MAU", {}), **getattr(m, "MAU_CODE", {})}.items() if h.upper() not in co_san}
    cam = [h.upper() for m in mods for h in getattr(m, "MAU_CODE", {}) if h.upper() not in d["cam"]]  # màu chỉ cho đồ vẽ code: sheet AI không bắt vào
    if moi or cam:
        d["mau"].update(moi)
        d["cam"] += cam
        PL.MAU_THEM.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return mods


PLUGIN = _nap_plugin()
B = PL.Bang()
I = B.i
IV, IV2 = I(V), I(V2)
ITOC = [I(h) for h in TOC]
IDA = [I(h) for h in DA]
ITRANG = [I(h) for h in TRANG]
IXT = [I(h) for h in XANH_THAN]
IMA = I(MA)


# ---------------------------------------------------------------- bắt lưới, làm sạch
def ep_bang(idx, ds):
    out = idx.copy()
    m = idx >= 0
    ii = np.array([I(h) for h in dict.fromkeys(ds)])
    d = ((B.lab[idx[m]][:, None] - B.lab[ii][None]) ** 2).sum(-1)
    out[m] = ii[d.argmin(1)]
    return out


def lang8(out):
    H, W = out.shape
    p = np.pad(out, 1, constant_values=-1)
    return np.stack([p[y:y + H, x:x + W] for y in range(3) for x in range(3) if (y, x) != (1, 1)], -1)


def khu_dom(idx, lan=2):
    """Pixel không có hàng xóm cùng màu (8 hướng) lấy màu đa số của hàng xóm."""
    out = idx.copy()
    for _ in range(lan):
        nb = lang8(out)
        cand = (out >= 0) & ((nb == out[..., None]).sum(-1) == 0)
        new = out.copy()
        for y, x in zip(*np.where(cand)):
            v = nb[y, x]
            v = v[v >= 0]
            if len(v):
                new[y, x] = np.bincount(v).argmax()
        out = new
    return out


def loc_nhom(idx, nhom, lan=2):
    """Lọc đa số 3x3 trong một nhóm tông (da): bớt lốm đốm."""
    out = idx.copy()
    H, W = out.shape
    S = np.array(nhom)
    for _ in range(lan):
        p = np.pad(out, 1, constant_values=-1)
        nb = np.stack([p[y:y + H, x:x + W] for y in range(3) for x in range(3)], -1)
        cnt = np.stack([(nb == c).sum(-1) for c in S], -1)
        m = np.isin(out, S) & (cnt.max(-1) >= 5)
        out = np.where(m, S[cnt.argmax(-1)], out)
    return out


def bat_sheet(ten, k, bang, ncot=5):
    a = PL.nap_sheet(NGUON / f"{ten}.webp")
    return [[loc_nhom(khu_dom(ep_bang(PL.bat_hinh(a, hop, k, B), bang)), IDA) for hop in hang] for hang in PL.cat_hinh(a, ncot)]


def nap_tat_ca():
    tep = sorted(NGUON.glob("*.webp")) + [Path(PL.__file__), PL.MAU_THEM]
    khoa = hashlib.sha1(b"".join(f"{p.name}{p.stat().st_mtime_ns}".encode() for p in tep)).hexdigest()
    if DEM.exists():
        d = pickle.loads(DEM.read_bytes())
        if d.get("khoa") == khoa:
            return d["fr"], d["nu"], d["non"]
    fr = {}
    for ten, ks in SHEET_NAM:
        for ri, hang in enumerate(bat_sheet(ten, K_NAM, BANG_NGUOI)):
            for ci, f in enumerate(hang):
                fr[(HUONG[ci], ks[ri])] = f
    nu = dict(zip(HUONG, bat_sheet("nu-dung", K_NU, BANG_NGUOI + DO)[0]))
    dau_ref = {}
    for ten, k, bang, hang_ in NGUON_DAU:
        if k is None:
            k = k_theo_than(ten, fr[("xuong", "dung")])
        bang = BANG_RONG if bang == "rong" else B.hex
        for (o, id_), hang in zip(hang_, bat_sheet(ten, k, bang)):
            dau_ref[id_] = (o, dict(zip(HUONG, hang)))
    DEM.write_bytes(pickle.dumps({"khoa": khoa, "fr": fr, "nu": nu, "non": dau_ref}))
    return fr, nu, dau_ref


def k_theo_than(ten, R):
    """Cỡ khối của sheet khác cỡ: khoảng từ mép trên áo ba lỗ tới đáy chân (hình hướng xuống) so với khung đứng nam."""
    a = PL.nap_sheet(NGUON / f"{ten}.webp")
    x0, y0, x1, y1, giu = PL.cat_hinh(a, 5)[0][0]
    sub = a[y0:y1, x0:x1].astype(int)
    trang = giu & (sub[..., :3].min(-1) > 215) & (np.arange(sub.shape[0])[:, None] > sub.shape[0] * 0.5)  # áo, không phải mắt, đồ đội đầu
    tren_ai = np.where(trang.any(1))[0].min()
    tren_r = np.where((R == I(TRANG[0])).any(1) & (np.arange(R.shape[0]) > R.shape[0] * 0.5))[0].min()
    return (y1 - y0 - tren_ai) / (R.shape[0] - tren_r)


# biến thể thử thân Meowa (game ?than=meowa, chỉ người chơi; ghi anh/pixel/meowa/): khung đứng 5 hướng, đi trai, xuong-trai từ
# nguon/pixel/meowa/; khung khác giữ khung cũ; đầu (tóc, mặt, nón) vẫn là đầu nam tham chiếu, đặt theo mốc áo ba lỗ của khung Meowa
MEOWA = NGUON / "meowa"


def nap_meowa():
    """meowa/dung-<hướng>.png, di-<hướng>-<1..4>.png (1 px ảnh = 1 px sprite, nền đã xoá) -> {(h, k): lưới chỉ số cắt sát}."""
    out = {}
    for p in sorted(MEOWA.glob("*.png")):
        loai, _, h = p.stem.partition("-")
        k = "dung"
        if loai == "di":
            h, _, n = h.rpartition("-")
            k = f"di{n}"
        a = PL.nap_sheet(p)
        m = a[..., 3] > 0
        ys, xs = np.where(m)
        idx = np.where(m, B.chi_so(a[..., :3]), -1)[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        out[(h, k)] = loc_nhom(khu_dom(ep_bang(idx, BANG_NGUOI)), IDA)
    return out


def moc_ao(F):
    """Mốc áo ba lỗ (khối trắng lớn nhất): hàng trên cùng, x giữa 6 hàng đầu."""
    _, lab, st, _ = cv2.connectedComponentsWithStats(np.isin(F, ITRANG).astype(np.uint8), connectivity=8)
    ys, xs = np.where(lab == 1 + st[1:, 4].argmax())
    return ys.min(), xs[ys < ys.min() + 6].mean()


def than_meowa(F, R, cut):
    """Khung Meowa: đầu tham chiếu R[:cut] đặt sao cho mốc áo trùng (dx, dy); thân = khung bỏ các hàng trên cằm đầu đặt vào,
    khối tóc Meowa chạm mép cắt và mảnh rời không nối xuống thân; cổ (cằm tới đỉnh áo) lấy của R để nét cằm, gáy liền đầu."""
    (yF, xF), (yR, xR) = moc_ao(F), moc_ao(R)
    dx, dy = int(round(xF - xR)), int(yF - yR)
    c = max(cut + dy, 0)
    body = F.copy()
    body[:c] = -1
    toc = np.isin(body, ITOC)
    _, lab = cv2.connectedComponents(toc.astype(np.uint8), connectivity=8)
    cham = set(np.unique(lab[c:c + 2]).tolist()) - {0}
    body[np.isin(lab, list(cham))] = -1
    co_ = dich(np.where(np.arange(R.shape[0])[:, None] >= cut, R, -1)[:yR], dx, dy, F.shape)
    body[co_ >= 0] = co_[co_ >= 0]
    a = (body >= 0).astype(np.uint8)
    _, lab = cv2.connectedComponents(a, connectivity=4)
    duoi = set(np.unique(lab[c + 4:][a[c + 4:] > 0]).tolist()) - {0}
    return np.where(np.isin(lab, list(duoi)), body, -1), dx, dy


def chan_meowa(F):
    """x giữa vùng dép (khung bước chân: giữa hai bàn chân)."""
    xs = np.where(phan_vung(F)["dep"].any(0))[0]
    return (xs.min() + xs.max() + 1) / 2


# ---------------------------------------------------------------- tiện ích mặt nạ
def gian(m, r=1):
    return cv2.dilate(m.astype(np.uint8), np.ones((2 * r + 1, 2 * r + 1), np.uint8)).astype(bool)


def co(m, r=1):
    return cv2.erode(m.astype(np.uint8), np.ones((2 * r + 1, 2 * r + 1), np.uint8)).astype(bool)


def ke4(m):
    p = np.pad(m, 1)
    return p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]


def bien_ngoai(m):
    """Pixel của m kề ô ngoài m (4 hướng)."""
    return m & ke4(~m)


def dich(img, dx, dy, shape, fill=-1):
    out = np.full(shape, fill, img.dtype)
    H, W = img.shape
    ys, xs = np.mgrid[0:H, 0:W]
    y2, x2 = ys + dy, xs + dx
    ok = (y2 >= 0) & (y2 < shape[0]) & (x2 >= 0) & (x2 < shape[1])
    out[y2[ok], x2[ok]] = img[ok]
    return out


def gan_nhat(idx, nguon, dich_m):
    """Tô các ô dich_m bằng màu ô nguon gần nhất."""
    out = idx.copy()
    if not dich_m.any() or not nguon.any():
        return out
    _, lab = cv2.distanceTransformWithLabels((~nguon).astype(np.uint8), cv2.DIST_L2, 3, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(nguon)
    bang = np.zeros(lab.max() + 1, np.int32)
    bang[lab[ys, xs]] = idx[ys, xs]
    out[dich_m] = bang[lab[dich_m]]
    return out


def dia_ly(mask, seed, maxd):
    """Khoảng cách đi trong mask (4 hướng) từ seed, ô không tới được = inf."""
    d = np.full(mask.shape, np.inf)
    cur = seed & mask
    d[cur] = 0
    k = 0
    while cur.any() and k < maxd:
        k += 1
        nxt = ke4(cur) & mask & np.isinf(d)
        d[nxt] = k
        cur = nxt
    return d


# ---------------------------------------------------------------- khung, đầu, thân
def khop_dau(R, F, cut):
    head = R[:cut]
    hm = head >= 0
    PAD = 12
    Fp = np.full((F.shape[0] + 2 * PAD, F.shape[1] + 2 * PAD), -1, np.int32)
    Fp[PAD:PAD + F.shape[0], PAD:PAD + F.shape[1]] = F
    c0 = (F.shape[1] - R.shape[1]) // 2
    tot = None
    for dy in range(-PAD, PAD):
        for dx in range(-PAD, PAD):
            y0, x0 = PAD + dy, PAD + dx + c0
            if y0 < 0 or x0 < 0 or y0 + cut > Fp.shape[0] or x0 + R.shape[1] > Fp.shape[1]:
                continue
            sub = Fp[y0:y0 + cut, x0:x0 + R.shape[1]]
            sc = ((sub == head) & hm).sum() - 0.5 * ((sub >= 0) != hm).sum()
            if tot is None or sc > tot[0]:
                tot = (sc, dx + c0, dy)
    return tot[1], tot[2]


def mat_na_dau(R, cut, dx, dy, shape, r=1):
    m = dich((R[:cut] >= 0).astype(np.int32), dx, dy, shape, 0) > 0
    if r <= 0:
        return m
    # nở ra hai bên và lên trên, không lấn xuống cổ (đầu kết thúc ở hàng cut + dy)
    return gian(m, r) & (np.arange(shape[0])[:, None] < cut + dy)


def tach_than(F, R, cut, dx, dy, vung_truoc):
    """Thân của khung = khung bỏ vùng đầu (đầu dùng chung theo hướng); vùng tay trước đầu giữ lại, trả mặt nạ trước."""
    hm = mat_na_dau(R, cut, dx, dy, F.shape)
    truoc = np.zeros(F.shape, bool)
    for x0, y0, x1, y1 in vung_truoc:
        truoc[y0:y1, x0:x1] = True
    # tóc trong vùng nắm tay chỉ bỏ khi đầu tham chiếu cũng là tóc ở đó (viền tay tối cũng là "tóc" theo màu)
    toc_dau = dich(R[:cut], dx, dy, F.shape)
    truoc &= hm & (F >= 0) & ~(np.isin(F, ITOC) & np.isin(toc_dau, ITOC))
    body = np.where(hm & ~truoc, -1, F)
    a = (body >= 0).astype(np.uint8)
    n, lab = cv2.connectedComponents(a, connectivity=4)
    duoi = set(np.unique(lab[cut + dy + 2:][a[cut + dy + 2:] > 0]).tolist()) - {0}
    duoi |= set(np.unique(lab[truoc]).tolist()) - {0}
    body = np.where(np.isin(lab, list(duoi)), body, -1)
    return body, truoc & (body >= 0)


def phan_vung(body):
    """Nhãn vùng thân: da, ao (ba lỗ), quan, dep, vien; tay trên (da phía trên chân), chân."""
    H, W = body.shape
    co_ = body >= 0
    vien = np.isin(body, [IV, IV2])
    da = np.isin(body, IDA + [IMA])
    ao = np.isin(body, ITRANG)
    xt = np.isin(body, IXT)
    n, lab, tk, tam = cv2.connectedComponentsWithStats(xt.astype(np.uint8), connectivity=8)
    quan = np.zeros_like(xt)
    dep = np.zeros_like(xt)
    for i in range(1, n):
        c = lab == i
        if tam[i][1] > 0.86 * H or (tk[i, 4] < 90 and tam[i][1] > 0.8 * H):
            dep |= c
        else:
            quan |= c
    # da chân: thành phần da (không qua viền) chạm dép hoặc nằm dưới đáy quần
    n, lab = cv2.connectedComponents(da.astype(np.uint8), connectivity=4)
    day_quan = np.where(quan.any(1))[0].max() if quan.any() else H
    chan = np.zeros_like(da)
    for i in range(1, n):
        c = lab == i
        ys = np.where(c)[0]
        if (gian(c) & dep).any() or ys.mean() > day_quan - 2:
            chan |= c
    tay = da & ~chan
    return dict(co=co_, vien=vien, da=da, ao=ao, quan=quan, dep=dep, chan=chan, tay=tay)


def lop_vung(body, m, vien):
    """Lớp của một vùng: ô vùng + viền kề (4 hướng)."""
    keo = m | (vien & ke4(m))
    return np.where(keo, body, -1)


def than_tran(body, v):
    """Thân trần: ba lỗ, quần, dép tô da; mép trên vùng quần là quần lót trắng."""
    out = body.copy()
    out = gan_nhat(out, v["da"], v["ao"] | v["dep"] | v["quan"])
    if v["quan"].any():
        ys = np.where(v["quan"].any(1))[0]
        lot = v["quan"] & (np.arange(body.shape[0])[:, None] <= ys.min() + 5)
        out[lot] = I(TRANG[0])
        day = lot & ~np.roll(lot, -1, 0)
        out[day & v["quan"]] = I(TRANG[1])
    return out


# ---------------------------------------------------------------- đầu
def tach_toc(H0, mau=None):
    """Mặt nạ tóc: ô màu tóc (mặc định 2 tông tóc nâu đen) và viền dính tóc (8 hướng)."""
    mau = ITOC if mau is None else mau
    toc = np.isin(H0, mau) | (np.isin(H0, [IV, IV2]) & gian(np.isin(H0, mau)))
    return toc


def khop_than(Fn, R, cut):
    """Dời khung đứng của sheet khác vào khung đứng nam: khớp màu thân dưới cằm."""
    tot = None
    for dy in range(-10, 11):
        for dx in range(-14, 15):
            S = dich(Fn, dx, dy, R.shape)
            m = slice(cut + 2, None)
            sc = ((S[m] == R[m]) & (R[m] >= 0)).sum()
            if tot is None or sc > tot[0]:
                tot = (sc, dx, dy)
    return tot[1], tot[2]


def toc_ngoai(Fn, R, cut):
    """Tóc từ sheet tóc (người đứng bộ mặc định): khớp thân, màu tóc là các màu nhiều nhất ở đỉnh đầu (trừ viền), giữ khối nối
    với đỉnh. Trả (ảnh, -15): lề 15 px bên trái cho tóc tràn ra ngoài khung."""
    ndx, ndy = khop_than(Fn, R, cut)
    S = dich(Fn, ndx + 15, ndy, (R.shape[0], R.shape[1] + 30))
    dinh = S[: max(8, np.where((S >= 0).any(1))[0].min() + 14)]
    v = dinh[(dinh >= 0) & ~np.isin(dinh, [IV, IV2] + IDA + [IMA])]
    dem = np.bincount(v, minlength=len(B.hex))
    mau = [i for i in np.argsort(-dem)[:5] if dem[i] >= max(4, dem.max() * 0.04)]
    toc_m = tach_toc(S, mau) & (np.arange(S.shape[0])[:, None] < cut + 20)
    n, lab = cv2.connectedComponents(toc_m.astype(np.uint8), connectivity=8)
    tren = set(np.unique(lab[: cut - 10][toc_m[: cut - 10]]).tolist()) - {0}
    toc_m = np.isin(lab, list(tren))
    return np.where(toc_m, S, -1), -15


def dau_troc(H0, toc):
    """Đầu trọc: giữ vùng mặt, tai (ô không phải tóc, bỏ viền lẻ), sọ nhỏ hơn khối tóc tô da 2 tông, viền ngoài."""
    co_ = H0 >= 0
    so = cv2.morphologyEx(co_.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))).astype(bool)
    so = co(so, 4)
    mat = co_ & ~toc & ~np.isin(H0, [IV, IV2])
    giu = gian(mat, 1) & co_ & ~toc
    out = np.where(giu, H0, -1)
    lap = so & (out < 0)
    if lap.any():
        ys, xs = np.where(so)
        cx, y0, y1 = xs.mean(), ys.min(), ys.max()
        yy, xx = np.mgrid[0:H0.shape[0], 0:H0.shape[1]]
        toi = (xx - cx) / max(1, np.ptp(xs)) + (yy - y0) / max(1, y1 - y0) * 0.6 > 0.45
        out[lap] = np.where(toi[lap], I(DA[1]), I(DA[0]))
    m = out >= 0
    n, lab, tk, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=4)
    if n > 2:  # bỏ mảnh rời (viền tóc sót)
        m = np.isin(lab, [i for i in range(1, n) if tk[i, 4] >= 12])
        out[~m] = -1
    out[bien_ngoai(m) & ~np.isin(out, [IV, IV2])] = IV
    return out


def vung_mat(H0, toc):
    """Hộp nét mặt (mắt, mày, miệng, má) trong vùng không phải tóc; None nếu không có mặt."""
    mat = ~toc & (H0 >= 0)
    trong = co(mat, 2)
    net = trong & np.isin(H0, [IV, IV2, I(TRANG[0]), IMA])
    if net.sum() < 8:
        return None
    ys, xs = np.where(net)
    return xs.min() - 1, ys.min() - 1, xs.max() + 2, ys.max() + 2


def lop_mat(H0, toc, hop):
    x0, y0, x1, y1 = hop
    out = np.full(H0.shape, -1, np.int32)
    m = np.zeros(H0.shape, bool)
    m[y0:y1, x0:x1] = True
    m &= (H0 >= 0) & ~toc & ~bien_ngoai(H0 >= 0)
    out[m] = H0[m]
    return out


# ---------------------------------------------------------------- biểu cảm (sửa lớp mặt)
def nhan_mat(M):
    """Tách mắt (khối tối lớn) và miệng trong lớp mặt."""
    toi = np.isin(M, [IV, IV2]) | (M == I(TRANG[0]))
    ngoai = gian(M < 0, 1)
    n, lab, tk, _ = cv2.connectedComponentsWithStats(toi.astype(np.uint8), connectivity=8)
    kin = [i for i in range(1, n) if not ((lab == i) & ngoai).any()]  # nằm trọn trong da mặt (bỏ viền tai, mày sát tóc)
    khoi = sorted([(tk[i, 4], i) for i in kin], reverse=True)
    mat = [i for s, i in khoi if s >= 8 and tk[i, 3] >= 4][:2]
    if not mat:
        return [], None
    day_mat = max(tk[i, 1] + tk[i, 3] for i in mat)
    mieng = [i for s, i in khoi if i not in mat and tk[i, 1] >= day_mat - 1 and s >= 2]
    eyes = [(lab == i, tk[i, :4]) for i in mat]
    mouth = None
    if mieng:
        mm = np.isin(lab, mieng)
        ys, xs = np.where(mm)
        mouth = (mm, (xs.min(), ys.min(), xs.max() - xs.min() + 1, ys.max() - ys.min() + 1))
    return eyes, mouth


def bieu_cam(M, kieu):
    out = M.copy()
    eyes, mouth = nhan_mat(M)
    da = I(DA[0])
    if kieu in ("chop-mat", "vui"):
        for m, (x, y, w, h) in eyes:
            out[m] = da
            if kieu == "chop-mat":
                out[y + h - 2, x:x + w] = IV
            else:
                ym = y + h // 2
                out[ym, x + 1:x + w - 1] = IV
                out[ym + 1, x] = IV
                out[ym + 1, x + w - 1] = IV
    if kieu == "vui" and mouth:
        mm, (x, y, w, h) = mouth
        out[mm] = da
        cx = x + w // 2
        r = max(2, w // 2)
        for dx in range(-r, r + 1):
            sau = 2 if abs(dx) < r else 1
            out[y, cx + dx] = IV
            for k in range(1, sau + 1):
                out[y + k, cx + dx] = I(DO[2]) if abs(dx) < r - 1 and k < sau else IV
    if kieu == "ngac-nhien":
        for m, (x, y, w, h) in eyes:
            ys, xs = np.where(m)
            out[np.clip(ys - 1, 0, None), xs] = out[ys, xs]
        if mouth:
            mm, (x, y, w, h) = mouth
            out[mm] = da
            cx = x + w // 2
            for yy, xx in [(y, cx - 1), (y, cx), (y + 1, cx - 2), (y + 1, cx + 1), (y + 2, cx - 1), (y + 2, cx), (y + 1, cx - 1), (y + 1, cx)]:
                out[yy, xx] = IV if (yy, xx) not in [(y + 1, cx - 1), (y + 1, cx)] else I(DO[2])
    return out


# ---------------------------------------------------------------- đồ vẽ code
def to_lai(body, m, doi):
    """Đổi màu trong vùng theo bảng {chỉ số cũ: chỉ số mới}; màu không có trong bảng lấy doi['*']."""
    out = np.full(body.shape, -1, np.int32)
    for y, x in zip(*np.where(m)):
        out[y, x] = doi.get(body[y, x], doi["*"])
    return out


def ao_luffy(body, v, h, co_x):
    T = v["ao"]
    U = v["tay"]
    if not T.any():
        return np.full(body.shape, -1, np.int32)
    t0 = np.where(T.any(1))[0].min()
    ys = np.arange(body.shape[0])[:, None]
    xs = np.arange(body.shape[1])[None, :]
    co_m = U & (ys < t0 + 3) & (xs >= co_x[0] - 1) & (xs <= co_x[1] + 1)
    seed = U & ke4(T) & (ys <= t0 + 5) & ~co_m
    tay_ao = np.isfinite(dia_ly(U & ~co_m, seed, 7))
    vung = T | tay_ao
    d, d2, sang = I(DO[1]), I(DO[2]), I(DO[0])
    doi = {I(TRANG[0]): d, I(TRANG[1]): d2, I(TRANG[2]): d2, I(DA[0]): d, I(DA[1]): d, I(DA[2]): d2, I(DA[3]): d2, IMA: d, "*": d}
    out = to_lai(body, vung, doi)
    # cổ tay áo: ô tay áo kề da tay còn lại
    out[tay_ao & ke4(U & ~vung)] = IV
    # vạt mở trước ngực (hướng nhìn từ trước): dải da giữa, nẹp tối, cúc vàng
    if h in ("xuong", "xuong-trai"):
        cx = (co_x[0] + co_x[1]) / 2 + (0 if h == "xuong" else -2)
        y1 = np.where(T.any(1))[0].max()
        for y in range(t0, y1 + 1):
            w = 1 + (y - t0) // 6
            w = min(w, 3)
            xa, xb = int(round(cx - w)), int(round(cx + w))
            if (y - t0) > (y1 - t0) * 0.75:
                w = max(1, w - 1)
                xa, xb = int(round(cx - w)), int(round(cx + w))
            for x in range(xa, xb + 1):
                if T[y, x]:
                    out[y, x] = I(DA[0]) if x < xb else I(DA[1])
            for x in (xa - 1, xb + 1):
                if 0 <= x < body.shape[1] and T[y, x]:
                    out[y, x] = IV
            if (y - t0) % 5 == 3 and T[y, xa - 2]:
                out[y, xa - 2] = I("#F0C254")
    # cổ áo: hàng trên vùng áo quanh cổ
    tren = vung & ~np.roll(vung, 1, 0)
    out[tren & T] = sang
    return out


def quan_luffy(body, v):
    Q = v["quan"]
    if not Q.any():
        return np.full(body.shape, -1, np.int32)
    chan = v["chan"]
    keo = np.isfinite(dia_ly(chan, chan & ke4(Q), 5)) & chan
    vung = Q | keo
    sang, giua, toi = I("#3299C7"), I("#0770B1"), I("#135378")
    doi = {IXT[0]: sang, IXT[1]: giua, IXT[2]: toi, I(DA[0]): giua, I(DA[1]): giua, I(DA[2]): toi, I(DA[3]): toi, "*": giua}
    out = to_lai(body, vung, doi)
    # gấu lật trắng: 2 hàng cuối mỗi ống, viền dưới
    day = vung & ~np.roll(vung, -1, 0)
    for y, x in zip(*np.where(day & keo)):
        if out[y, x] < 0:
            continue
        out[y, x] = IV
        for k in (1, 2):
            if y - k >= 0 and vung[y - k, x] and not v["vien"][y - k, x]:
                out[y - k, x] = I(TRANG[0]) if k == 2 else I(TRANG[1])
    return out


def dep_rom(body, v):
    doi = {IXT[0]: I("#F9D78A"), IXT[1]: I("#E7AC1F"), IXT[2]: I("#C68236"), "*": I("#E7AC1F")}
    return to_lai(body, v["dep"], doi)


# ---------------------------------------------------------------- đồ bán vẽ code (PB2)
def doi_tong(giua, toi, sau, sang=None):
    """Bảng đổi màu 3 tông theo độ sáng màu cũ (trắng ba lỗ, da, xanh than); viền giữ nguyên."""
    g, t, s = I(giua), I(toi), I(sau)
    a = I(sang) if sang else g
    return {I(TRANG[0]): g, I(TRANG[1]): t, I(TRANG[2]): s, I(DA[0]): g, I(DA[1]): g, I(DA[2]): t, I(DA[3]): t, IMA: g,
            IXT[0]: a, IXT[1]: g, IXT[2]: t, IV: IV, IV2: IV2, "*": g}


def toa_do(body, goc):
    ys, xs = np.mgrid[0:body.shape[0], 0:body.shape[1]]
    return xs + goc[0], ys + goc[1]


def vung_co(v, co_x):
    """Hàng trên cùng của áo ba lỗ (t0) và mặt nạ cổ (da quanh cổ, trên t0 + 3)."""
    T, U = v["ao"], v["tay"]
    t0 = np.where(T.any(1))[0].min()
    ys = np.arange(T.shape[0])[:, None]
    xs = np.arange(T.shape[1])[None, :]
    return t0, U & (ys < t0 + 3) & (xs >= co_x[0] - 1) & (xs <= co_x[1] + 1)


def tay_ao(v, co_x, dai):
    """Tay áo theo đường đi trong da tay từ vai: dai px (số) hoặc 'dai' (tới cổ tay, chừa 3 px bàn tay)."""
    T, U = v["ao"], v["tay"]
    t0, co_m = vung_co(v, co_x)
    ys = np.arange(T.shape[0])[:, None]
    seed = U & ke4(T) & (ys <= t0 + 5) & ~co_m
    d = dia_ly(U & ~co_m, seed, 60)
    if dai != "dai":
        return np.isfinite(d) & (d <= dai)
    out = np.zeros(T.shape, bool)
    n, lab = cv2.connectedComponents((U & ~co_m & np.isfinite(d)).astype(np.uint8), connectivity=4)
    for i in range(1, n):
        c = lab == i
        out |= c & (d <= d[c].max() - 3)
    return out


def co_tay(out, ta, U):
    """Viền cổ tay áo: ô tay áo kề da tay còn lại."""
    out[ta & ke4(U & ~ta)] = IV


def ao_tay(body, v, co_x, dai, mau, co_mau=None):
    """Áo có tay: ba lỗ + vai + tay áo, 3 tông; cổ áo một màu ở hàng trên quanh cổ."""
    T, U = v["ao"], v["tay"]
    if not T.any():
        return np.full(body.shape, -1, np.int32), np.zeros(body.shape, bool)
    ta = tay_ao(v, co_x, dai)
    vung = T | ta
    out = to_lai(body, vung, doi_tong(*mau))
    co_tay(out, ta, U)
    if co_mau:
        t0, _ = vung_co(v, co_x)
        tren = vung & ~np.roll(vung, 1, 0) & (np.arange(body.shape[0])[:, None] <= t0 + 2)
        out[tren & T] = I(co_mau)
    return out, vung


def dan_mau(out, m, mau, x, y):
    """Dán mẫu ký tự (list chuỗi; '.' trống, ký tự là màu trong dict mau) với góc trái trên (x, y), chỉ trong mặt nạ m."""
    for j, hang in enumerate(mau["hinh"]):
        for i, c in enumerate(hang):
            yy, xx = y + j, x + i
            if c != "." and 0 <= yy < out.shape[0] and 0 <= xx < out.shape[1] and m[yy, xx]:
                out[yy, xx] = I(mau[c])


CA_CAM = {"hinh": ["..ooo.o", ".kyoooo", "..ooo.o"], "o": "#F66335", "y": "#F9D78A", "k": V}
MAI = {"hinh": [".y.", "yoy", ".y."], "y": "#F7E82A", "o": "#F66335"}


def nguc(v, h):
    """Toạ độ giữa ngực (x, y) trong khung, None nếu hướng không thấy ngực rõ."""
    T = v["ao"]
    ys, xs = np.where(T)
    if not len(ys):
        return None
    cx = int(round(xs.mean())) - (2 if h == "xuong-trai" else 0)
    return cx, ys.min() + 5


def ao_thun_ca(body, v, h, co_x, goc):
    out, vung = ao_tay(body, v, co_x, 5, ("#5DC7FD", "#3CBBF0", "#0EA7EA", "#B2E7F7"), "#F6F2E8")
    p = nguc(v, h)
    if p and h in ("xuong", "xuong-trai", "trai"):
        dan_mau(out, v["ao"], CA_CAM, p[0] - 3 - (1 if h == "trai" else 0), p[1] + 1)
    return out


def ao_phong_tet(body, v, h, co_x, goc):
    out, vung = ao_tay(body, v, co_x, 5, ("#D94935", "#AD2E21", "#AD2E21", "#E63A22"), "#F0C254")
    p = nguc(v, h)
    if p:
        dan_mau(out, v["ao"], MAI, p[0] - 1 + (2 if h in ("xuong", "xuong-trai") else 0), p[1] + 1)
    return out


def ao_so_mi_caro(body, v, h, co_x, goc):
    out, vung = ao_tay(body, v, co_x, 5, ("#D94935", "#AD2E21", "#AD2E21"))
    xs, ys = toa_do(body, goc)
    trong = vung & ~np.isin(out, [IV, IV2])
    sx, sy = (xs % 6) < 2, (ys % 6) < 2
    out[trong & (sx | sy)] = IXT[1]
    out[trong & sx & sy] = IXT[2]
    t0, _ = vung_co(v, co_x)
    if h in ("xuong", "xuong-trai"):
        cx = int(round((co_x[0] + co_x[1]) / 2)) - (2 if h == "xuong-trai" else 0)
        T = v["ao"]
        for y in range(t0, np.where(T.any(1))[0].max() + 1):  # nẹp khuy
            if T[y, cx]:
                out[y, cx] = IV if (y - t0) % 4 else I("#F6F2E8")
        for dx in range(-4, 5):  # cổ bẻ trắng hai bên cổ
            for dy in range(0, 2):
                x, y = cx + dx, t0 + dy
                if abs(dx) >= 1 and abs(dx) - dy >= 1 and 0 <= x < body.shape[1] and T[y, x]:
                    out[y, x] = I("#F6F2E8") if dy == 0 or abs(dx) > 2 else IV
    return out


def ao_khoac_gio(body, v, h, co_x, goc):
    out, vung = ao_tay(body, v, co_x, "dai", ("#22AEB0", "#138A93", "#138A93", "#3FCDC4"))
    T = v["ao"]
    t0, co_m = vung_co(v, co_x)
    y1 = np.where(T.any(1))[0].max()
    yb = t0 + int((y1 - t0) * 0.55)  # dải trắng ngang ngực dưới
    ys = np.arange(body.shape[0])[:, None]
    trong = vung & ~np.isin(out, [IV, IV2])
    duoi = trong & (ys > yb + 1)
    out[duoi] = np.where(np.isin(body[duoi], [I(TRANG[1]), I(TRANG[2]), I(DA[2]), I(DA[3])]), IXT[2], IXT[1])
    out[trong & ((ys == yb) | (ys == yb + 1))] = I("#F6F2E8")
    # cổ đứng trắng: da cổ ngay trên áo
    co_d = co_m & (ys >= t0 - 2) & (ys < t0) & gian(T, 2)
    out[co_d] = I("#F6F2E8")
    out[co_d & ~np.roll(co_d, 1, 0)] = IV
    if h in ("xuong", "xuong-trai"):
        cx = int(round((co_x[0] + co_x[1]) / 2)) - (2 if h == "xuong-trai" else 0)
        for y in range(t0, y1 + 1):
            if T[y, cx]:
                out[y, cx] = I(TRANG[2])
    return out


def chan_tru_ban(v, r=3):
    """Da chân trừ bàn chân (da chân cách dép không quá r px)."""
    chan = v["chan"]
    if not v["dep"].any():
        return chan
    ban = np.isfinite(dia_ly(chan, chan & ke4(v["dep"]), r)) & chan
    return chan & ~ban


def keo_chan(v, dai):
    """Phần ống quần nối dài xuống chân dai px (đường đi trong da chân), không lấn bàn chân."""
    chan = chan_tru_ban(v)
    return np.isfinite(dia_ly(chan, chan & ke4(v["quan"]), dai)) & chan


def vay_hoa(body, v, h, co_x, goc):
    out, vung = ao_tay(body, v, co_x, 3, ("#B2E7F7", "#5DC7FD", "#3CBBF0", "#F6F2E8"))
    Q = v["quan"]
    vay = Q | keo_chan(v, 4)
    out2 = to_lai(body, vay, doi_tong("#B2E7F7", "#5DC7FD", "#3CBBF0"))
    out = np.where(out2 >= 0, out2, out)
    vung |= vay
    # gấu váy: viền dưới
    day = vay & ~np.roll(vay, -1, 0)
    out[day & ~Q] = IV
    xs, ys = toa_do(body, goc)
    trong = vung & ~np.isin(out, [IV, IV2]) & ~bien_ngoai(vung)
    hoa = trong & (xs % 4 == 1) & ((ys + (xs // 4) * 2) % 4 == 1)
    out[hoa] = I("#F6F2E8")
    out[trong & (xs % 8 == 5) & ((ys + (xs // 4) * 2) % 4 == 1)] = I("#F7E82A")
    return out


def ao_dai(body, v, h, co_x, goc, mai=False):
    """Áo dài: tay dài, cổ đứng viền kim tuyến, hai tà từ eo xuống gần mắt cá, quần trắng."""
    T = v["ao"]
    if not T.any():
        return np.full(body.shape, -1, np.int32)
    H, W = body.shape
    ys = np.arange(H)[:, None]
    xs_ = np.arange(W)[None, :]
    vang = I("#F0C254")
    # quần trắng: quần đùi + chân trừ bàn chân
    quan = v["quan"] | chan_tru_ban(v, 2)
    out = to_lai(body, quan, doi_tong(TRANG[0], TRANG[1], TRANG[2]))
    dq = quan & ~np.roll(quan, -1, 0) & ~v["quan"]
    out[dq] = IV
    ao, vung = ao_tay(body, v, co_x, "dai", ("#D94935", "#AD2E21", "#AD2E21", "#E63A22"))
    out = np.where(ao >= 0, ao, out)
    ta = vung & ~T
    out[ta & ke4(v["tay"] & ~ta) & ~np.isin(out, [IV])] = vang  # cổ tay kim tuyến
    t0, co_m = vung_co(v, co_x)
    co_d = co_m & (ys >= t0 - 3) & (ys < t0) & gian(T, 2)
    out[co_d] = I(DO[1])
    out[co_d & ~np.roll(co_d, 1, 0)] = vang
    # tà: hộp từ eo (đỉnh quần) xuống cách đáy dép 6 px, rộng bằng thân ở eo, xoè 1 px mỗi 8 hàng
    if v["quan"].any():
        qy0 = np.where(v["quan"].any(1))[0].min()
        hang = np.where(T[min(qy0, H - 1) - 1])[0] if T[qy0 - 1].any() else np.where(T.any(0))[0]
        xa, xb = hang.min(), hang.max()
        # tà trước (sau) hẹp hơn thân ở hướng nhìn thẳng, chéo: hai bên lộ quần trắng; nghiêng thì tà phủ cả bề ngang
        hep = {"xuong": 0.62, "len": 0.62, "xuong-trai": 0.72, "len-trai": 0.72, "trai": 1.0}[h]
        w = (xb - xa + 1) * hep
        c = (xa + xb) / 2 - (1 if h in ("xuong-trai", "len-trai") else 0)
        xa, xb = int(round(c - w / 2)), int(round(c + w / 2)) - 1
        day = np.where((body >= 0).any(1))[0].max() - 8
        ta_m = np.zeros((H, W), bool)
        for y in range(qy0 - 1, day + 1):
            xo = (y - qy0) // 8
            ta_m[y, max(0, xa - xo):min(W, xb + xo + 1)] = True
        ta_m &= ~gian(v["dep"], 0)
        out[ta_m] = I(DO[1])
        out[ta_m & (xs_ >= xb - 1)] = I(DO[2])
        out[bien_ngoai(ta_m) & ~(ys < qy0)] = IV
        out[ta_m & (ys == day - 1)] = vang  # viền gấu tà
        if mai and h in ("xuong", "xuong-trai", "len", "len-trai"):
            cx = (xa + xb) // 2
            for dx, dy in ((-3, 5), (2, 9), (-2, 14), (3, 18)):
                dan_mau(out, ta_m & ~bien_ngoai(ta_m), MAI, cx + dx - 1, qy0 + dy)
    if mai:
        p = nguc(v, h)
        if p:
            dan_mau(out, T, MAI, p[0] - 1, p[1] + 2)
    # vạt chéo kim tuyến từ cổ xuống nách (hướng nhìn từ trước)
    if h in ("xuong", "xuong-trai"):
        cx = int(round((co_x[0] + co_x[1]) / 2)) - (2 if h == "xuong-trai" else 0)
        for k in range(7):
            x, y = cx + k, t0 + k // 2
            if 0 <= x < W and T[y, x]:
                out[y, x] = vang
    return out


def quan_mau(body, v, mau):
    return to_lai(body, v["quan"], doi_tong(*mau))


def quan_dai_jean(body, v):
    Q = v["quan"]
    ong = chan_tru_ban(v, 1)
    vung = Q | ong
    out = to_lai(body, vung, doi_tong("#0770B1", "#135378", "#135378", "#3299C7"))
    day = vung & ~np.roll(vung, -1, 0) & ong
    out[day] = IV
    gau = np.roll(day, -1, 0) & ong & ~day
    out[gau] = I("#135378")
    xs = np.arange(body.shape[1])[None, :]
    out[gau & (xs % 2 == 0)] = I("#F0C254")  # chỉ vàng ở gấu
    return out


def quan_short_kaki(body, v, h):
    Q = v["quan"]
    keo = keo_chan(v, 3)
    vung = Q | keo
    out = to_lai(body, vung, doi_tong("#CBB799", "#B49871", "#A66E3C", "#EADBBD"))
    day = vung & ~np.roll(vung, -1, 0) & keo
    out[day] = IV
    out[np.roll(day, -1, 0) & vung & ~day & ~Q] = I("#EADBBD")  # gấu xắn
    if h in ("xuong", "xuong-trai", "len", "len-trai") and Q.any():  # nắp túi hộp hai bên đùi
        ys, xs = np.where(Q)
        y = ys.min() + (ys.max() - ys.min()) // 2
        for x0 in (xs.min() + 2, xs.max() - 4):
            for dx in range(3):
                for dy in range(2):
                    if Q[y + dy, x0 + dx] and out[y + dy, x0 + dx] != IV:
                        out[y + dy, x0 + dx] = I("#A66E3C") if dy == 0 else I("#B49871")
    return out


def dep_mau(body, v, mau):
    return to_lai(body, v["dep"], doi_tong(*mau))


def giay(body, v, h, kieu):
    """Giày, dép kín: dép + bàn chân (da chân sát dép 3 px); đế xám, viền cổ giày."""
    dep = v["dep"]
    if not dep.any():
        return np.full(body.shape, -1, np.int32)
    chan = v["chan"]
    ban = np.isfinite(dia_ly(chan, chan & ke4(dep), 3)) & chan
    vung = dep | ban
    out = to_lai(body, vung, doi_tong(TRANG[0], TRANG[1], TRANG[2]))
    trong = vung & ~np.isin(out, [IV, IV2])
    co_g = ban & ke4(chan & ~ban)
    out[co_g] = IV
    ys = np.arange(body.shape[0])[:, None]
    de = trong & ~np.roll(vung & ~np.isin(body, [IV, IV2]), -1, 0)  # hàng cuối trước viền đáy
    out[de] = I("#A1A09B")
    if kieu == "the-thao":
        soc = trong & ~de & np.roll(de, -2, 0)
        out[soc] = I(DO[1])
    else:  # tổ ong: lỗ xám xanh
        xs = np.arange(body.shape[1])[None, :]
        lo = trong & ~de & ~co_g & ((xs + ys) % 3 == 0) & ~bien_ngoai(vung)
        out[lo] = I("#878378")
    return out


def khan_ran_co(body, v, h, co_x, goc):
    """Khăn rằn quàng cổ (ô nón, lớp thân): dải ca rô quanh cổ và một đầu rủ trước ngực (sau lưng khi quay lên)."""
    T, U = v["ao"], v["tay"]
    if not T.any():
        return np.full(body.shape, -1, np.int32)
    H, W = body.shape
    t0, co_m = vung_co(v, co_x)
    ys = np.arange(H)[:, None]
    xs = np.arange(W)[None, :]
    cx = (co_x[0] + co_x[1]) / 2 + {"xuong": 0, "xuong-trai": -1.5, "trai": -1, "len-trai": 1, "len": 0}[h]
    rx = {"xuong": 13, "xuong-trai": 12, "trai": 8, "len-trai": 12, "len": 13}[h]
    # vòng khăn quanh cổ: elip dẹt rx x 4 tâm ở mép trên áo, trên thân (áo, da, cổ); đầu khăn rủ trước ngực (sau lưng khi quay lên)
    vong = (((xs - cx) / rx) ** 2 + ((ys - (t0 + 1)) / 3.6) ** 2 <= 1) & (body >= 0)
    lech = {"xuong": -6, "xuong-trai": -7, "trai": -4, "len-trai": 4, "len": 5}[h]
    duoi = (body >= 0) & ~gian(U & (ys > t0 + 6), 0) & (ys >= t0 + 2) & (ys <= t0 + 15) & (np.abs(xs - (cx + lech)) <= 2.5)
    duoi &= ~bien_ngoai(body >= 0) | T
    m = vong | duoi
    X, Y = toa_do(body, goc)
    out = np.full((H, W), -1, np.int32)
    out[m] = np.where(((X // 3 + Y // 3) % 2 == 0)[m], I("#382517"), I("#EADBBD"))
    out[m & (ys == t0 + 15)] = I("#EADBBD")  # tua đầu khăn
    out[bien_ngoai(m)] = IV
    return out


# ---------------------------------------------------------------- nón từ ảnh duyệt
NAU_NON = [I(h) for h in ["#C68236", "#A66E3C", "#804F2B", "#B49871", "#CBB799"]]
NAU_DUOI = [I("#A66E3C"), I("#804F2B")]  # mặt dưới vành nón ảnh duyệt: vừa, tối


def tach_non(Fn):
    """Nón trong khung tham chiếu: vùng (không viền, không tóc) chạm mép trên, cộng mảng mặt dưới vành (nâu) kề nó, cộng viền kề.
    Mặt dưới vành nâu sẫm (NAU_DUOI) đổi sang hai tông rơm tối nhất của chính nón: nâu sẫm ở mép vành trông như tóc lòi ra."""
    vien = np.isin(Fn, [IV, IV2])
    nen = (Fn >= 0) & ~vien & ~np.isin(Fn, ITOC)
    n, lab = cv2.connectedComponents(nen.astype(np.uint8), connectivity=4)
    top = [i for i in set(np.unique(lab[:8][nen[:8]]).tolist()) if i]
    non = np.isin(lab, top)
    day = np.where(non.any(1))[0].max()
    for i in range(1, n):
        if i in top:
            continue
        c = lab == i
        if np.isin(Fn[c], NAU_NON).mean() > 0.6 and (gian(c, 3) & gian(non, 3)).any() and np.where(c)[0].min() < day + 6:
            non |= c
    non |= vien & gian(non)
    out = np.where(non, Fn, -1)
    sang = lambda m: float(np.dot(B.ra_rgba(np.array([[m]]))[0, 0, :3].astype(float), (0.3, 0.59, 0.11)))  # noqa: E731
    rom = []
    for m in np.unique(out[out >= 0]).tolist():
        r, g, b = (int(v) for v in B.ra_rgba(np.array([[m]]))[0, 0, :3])
        if m not in NAU_DUOI and m not in (IV, IV2) and r >= g >= b and r - g < 70:  # tông rơm, bỏ dải đỏ mũ Luffy
            rom.append(m)
    if len(rom) >= 2:
        toi, vua = sorted(rom, key=sang)[:2]
        out[out == NAU_DUOI[1]] = toi
        out[out == NAU_DUOI[0]] = vua
    return out


def tach_non_khac(Fn, R, ndx, ndy, cut, le=24, day=None, giu_toc=True):
    """Đồ đội đầu nhiều màu trùng màu tóc (khăn rằn ca rô): phần khung tham chiếu khác đầu nam đứng (so 3x3), khối lớn nhất
    trên mặt, lấp lỗ, cộng viền kề. Trả (ảnh, 0, -le) theo toạ độ đầu tham chiếu (lề trên le px)."""
    S = dich(Fn, ndx, ndy + le, (R.shape[0] + le, R.shape[1]))
    Rp = np.full(S.shape, -1, np.int32)
    Rp[le:] = R
    nb = lang8(Rp)
    giong = (nb == S[..., None]).any(-1) | (Rp == S)
    duoi = np.arange(S.shape[0])[:, None] < le + (day if day is not None else cut - 8)  # không xuống tới mắt
    khac = (S >= 0) & ~giong & duoi & (giu_toc | ~np.isin(S, ITOC))
    khac = cv2.morphologyEx(khac.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
    n, lab, tk, _ = cv2.connectedComponentsWithStats(khac.astype(np.uint8), connectivity=8)
    if n < 2:
        return np.full(S.shape, -1, np.int32), 0, -le
    m = (lab == 1 + tk[1:, 4].argmax())
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool)
    lo = ~m
    n, lab = cv2.connectedComponents(lo.astype(np.uint8), connectivity=4)
    ngoai = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])).tolist())
    m |= ~np.isin(lab, list(ngoai)) & (n > 1)
    m &= (S >= 0) & duoi & (giu_toc | ~np.isin(S, ITOC))
    m |= np.isin(S, [IV, IV2]) & gian(m) & ~gian(np.isin(S, IDA), 0)
    out = np.where(m, S, -1)
    out[bien_ngoai(m)] = IV
    return out, 0, -le


def cat_toc_non(toc, tgx, tgy, non, ngx, ngy, dau=None, le=3, ria=2, duoi=4, mai=8):
    """Tóc khi đội nón: bỏ ô tóc cao hơn mép trên của nón ở cùng cột (tóc lòi qua chóp, vành); `le` cột ngay ngoài hai mép nón
    cắt theo mép nón gần nhất (gai tóc cạnh vành); từ đáy nón trở lên tới `duoi` hàng dưới đáy, tóc chỉ được ra ngoài viền đầu trọc
    `dau` = (ảnh, gx, gy) tối đa `ria` cột (gai tóc lòi hai bên nón), trừ ô có nón ngay trên trong `mai` hàng (tóc trong bóng vành
    rộng như nón lá lấp khe vành - đầu, không hở nền); dưới đó giữ nguyên (tóc dài buông); rồi bỏ khối tóc rời nhỏ."""
    p = 10  # đệm để lấp dưới vành ra ngoài khung ảnh tóc gốc; trả (ảnh, gx, gy) mới
    toc = np.pad(toc, p, constant_values=-1)
    tgx, tgy = tgx - p, tgy - p
    out = toc.copy()
    tren = {}
    for x in range(toc.shape[1]):
        xn = x + tgx - ngx
        if 0 <= xn < non.shape[1]:
            ys = np.where(non[:, xn] >= 0)[0]
            if len(ys):
                tren[x] = ys.min() + ngy - tgy  # hàng mép trên nón, theo toạ độ ảnh tóc
    if not tren:
        return out, tgx, tgy
    x0, x1 = min(tren), max(tren)
    for x in range(max(0, x0 - le), min(toc.shape[1], x1 + le + 1)):
        t = tren.get(x, tren[x0] if x < x0 else tren[x1] if x > x1 else None)
        if t is not None:
            out[:max(0, t + 2), x] = -1
    if dau is not None:
        d, dgx, dgy = dau
        day = int(np.where((non >= 0).any(1))[0].max()) + ngy - tgy + duoi  # hàng cuối được kẹp, toạ độ ảnh tóc
        cn = non >= 0
        for y in range(0, min(toc.shape[0], day + 1)):
            yd = y + tgy - dgy
            if not 0 <= yd < d.shape[0]:
                continue
            xs = np.where(d[yd] >= 0)[0]
            if not len(xs):
                continue
            a, b = xs.min() + dgx - tgx - ria, xs.max() + dgx - tgx + ria
            yn = y + tgy - ngy  # hàng tương ứng trong ảnh nón
            for x in [*range(0, max(0, a)), *range(max(0, b + 1), toc.shape[1])]:
                xn = x + tgx - ngx
                if 0 <= xn < cn.shape[1] and cn[max(0, yn - mai):max(0, yn), xn].any():
                    continue  # dưới vành
                out[y, x] = -1
    n, lab, st, _ = cv2.connectedComponentsWithStats((out >= 0).astype(np.uint8), connectivity=8)
    if n > 2:
        out[np.isin(lab, [i for i in range(1, n) if st[i, 4] < 10])] = -1
    if dau is not None:
        lap_duoi_vanh(out, tgx, tgy, non, ngx, ngy, dau, 2 * mai)
    return out, tgx, tgy


def lap_duoi_vanh(out, tgx, tgy, non, ngx, ngy, dau, mai):
    """Lấp khe hở dưới vành (nón lá nhìn trước: hai chóp vành rủ thấp, giữa chóp và má hở nền): ô trống (không tóc, không đầu)
    có nón cả bên trái, bên phải cùng hàng và ngay trên trong `mai` hàng thì tô tông tối nhất (trừ viền) ở đáy nón. Ghi vào lớp tóc
    (vẽ sau đầu, mặt nhưng chỉ ở ô ngoài đầu nên không che mặt). Sửa `out` tại chỗ."""
    d, dgx, dgy = dau
    cn = non >= 0
    ys = np.where(cn.any(1))[0]
    day = non[max(0, ys.max() - 5):ys.max() + 1]
    mau = [m for m in np.unique(day[day >= 0]).tolist() if m not in (IV, IV2)]
    if not mau:
        return
    toi = min(mau, key=lambda m: float(np.dot(B.ra_rgba(np.array([[m]]))[0, 0, :3].astype(float), (0.3, 0.59, 0.11))))
    for yn in range(ys.min(), ys.max() + 1):
        y = yn + ngy - tgy
        if not 0 <= y < out.shape[0]:
            continue
        hang = np.where(cn[yn])[0]
        if len(hang) < 2:
            continue
        for xn in range(hang.min() + 1, hang.max()):
            x = xn + ngx - tgx
            if cn[yn, xn] or not 0 <= x < out.shape[1] or out[y, x] >= 0:
                continue
            yd, xd = y + tgy - dgy, x + tgx - dgx
            if 0 <= yd < d.shape[0] and 0 <= xd < d.shape[1] and d[yd, xd] >= 0:
                continue
            if cn[max(0, yn - mai):yn, xn].any():
                out[y, x] = toi


# ---------------------------------------------------------------- xếp atlas
class Atlas:
    def __init__(self):
        self.anh = []

    def them(self, idx, khoa, goc):
        """Thêm lớp (chỉ số màu, toạ độ gốc goc=(x,y) của ô [0,0] so với neo). Trả None nếu rỗng."""
        if idx is None or not (idx >= 0).any():
            return None
        ys, xs = np.where(idx >= 0)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        self.anh.append((khoa, B.ra_rgba(idx[y0:y1, x0:x1]), int(goc[0] + x0), int(goc[1] + y0)))
        return khoa

    def ghi(self, duong):
        ds = sorted(self.anh, key=lambda a: -a[1].shape[0])
        W = 1024
        x = y = hh = 0
        cho = {}
        for khoa, im, ox, oy in ds:
            h_, w_ = im.shape[:2]
            if x + w_ + 1 > W:
                x, y, hh = 0, y + hh + 1, 0
            cho[khoa] = (x, y, w_, h_, ox, oy)
            x += w_ + 1
            hh = max(hh, h_)
        H = y + hh
        out = np.zeros((H, W, 4), np.uint8)
        for khoa, im, ox, oy in ds:
            x, y, w_, h_, _, _ = cho[khoa]
            out[y:y + h_, x:x + w_] = im
        Image.fromarray(out).save(duong, optimize=True)
        return cho


# ---------------------------------------------------------------- dựng
def dung(meowa=None):
    """meowa: khung thay thế {(h, k): lưới} của biến thể Meowa (nap_meowa), None là bộ chuẩn."""
    meowa = meowa or {}
    fr, nu, non_ref = nap_tat_ca()
    # neo: x giữa bàn chân khung đứng + độ dời đầu, y đáy khung
    REF = {h: fr[(h, "dung")] for h in HUONG}

    def chan_x(F):
        ys, xs = np.where(F[-8:] >= 0)
        return (xs.min() + xs.max() + 1) / 2

    rx = {h: int(round(chan_x(REF[h]))) for h in HUONG}
    # Meowa: neo x theo giữa dép khung đứng Meowa, dời theo mốc áo như độ dời đầu của khung cũ
    mx = {h: int(round(chan_meowa(meowa[(h, "dung")]) - than_meowa(meowa[(h, "dung")], REF[h], CAT[h])[1]))
          for h in HUONG if (h, "dung") in meowa}
    dau_lech = {}  # (h, k) -> (gx, gy): góc trái trên của đầu so với neo
    than = {}  # (h, k) -> dict(body, truoc, vung, goc)

    def tach(h, k, moi):
        R = REF[h]
        if moi:
            F = meowa[(h, k)]
            body, dx, dy = than_meowa(F, R, CAT[h])
            truoc = np.zeros(F.shape, bool)
            ax = mx[h] + dx
        else:
            F = fr[(h, k)]
            dx, dy = (0, 0) if k == "dung" else khop_dau(R, F, CAT[h])
            body, truoc = tach_than(F, R, CAT[h], dx, dy, TAY_TRUOC.get((h, k), []))
            ax = rx[h] + dx
        ay = F.shape[0]
        dau_lech[(h, k)] = (dx - ax, dy - ay)
        return dict(body=body, truoc=truoc, v=phan_vung(body), goc=(-ax, -ay), dx=dx, dy=dy)

    # than_ref[h]: thân khung đứng nam (khung của REF); mẫu đồ AI khớp theo nó, cả ở biến thể Meowa
    than_ref = {h: tach(h, "dung", False) for h in HUONG}
    for h in HUONG:
        for k in KHUNG:
            than[(h, k)] = tach(h, k, True) if (h, k) in meowa else than_ref[h] if k == "dung" else tach(h, k, False)

    # đầu theo hướng
    dau = {}
    for h in HUONG:
        H0 = REF[h][:CAT[h]].copy()
        toc = tach_toc(H0)
        hop = vung_mat(H0, toc) if h in ("xuong", "xuong-trai", "trai") else None
        troc = dau_troc(H0, toc)
        M = lop_mat(H0, toc, hop) if hop else None
        dau[h] = dict(H0=H0, toc=np.where(toc, H0, -1), troc=troc, mat=M, hop=hop)

    # nữ: khớp thân khung đứng nữ vào khung đứng nam, lấy tóc và mặt
    for h in HUONG:
        Fn, R = nu[h], REF[h]
        tot = None
        for dy in range(-10, 11):
            for dx in range(-14, 15):
                S = dich(Fn, dx, dy, R.shape)
                m = slice(CAT[h] + 2, None)
                sc = ((S[m] == R[m]) & (R[m] >= 0)).sum()
                if tot is None or sc > tot[0]:
                    tot = (sc, dx, dy)
        _, ndx, ndy = tot
        S = dich(Fn, ndx + 15, ndy, (R.shape[0], R.shape[1] + 30))  # lề 15 bên trái, tóc đuôi ngựa dài
        toc_m = tach_toc(S)
        # chỉ giữ tóc nối với khối tóc trên đầu
        n, lab = cv2.connectedComponents(toc_m.astype(np.uint8), connectivity=8)
        tren = set(np.unique(lab[:CAT[h] - 10][toc_m[:CAT[h] - 10]]).tolist()) - {0}
        toc_m = np.isin(lab, list(tren))
        # dây buộc tóc (hồng, đỏ cạnh tóc) đổi sang đỏ
        buoc = np.isin(S, [IMA] + [I(x) for x in DO]) & gian(toc_m, 2) & (np.arange(S.shape[0])[:, None] < CAT[h] + 25)
        if h in ("xuong", "xuong-trai", "trai"):
            buoc &= ~gian(np.isin(S, IDA), 1) | gian(toc_m, 1)
        Sb = S.copy()
        Sb[buoc] = np.where(np.isin(S[buoc], [I(DO[0])]), I(DO[0]), I(DO[1]))
        toc_nu = np.where(toc_m | buoc, Sb, -1)
        mat_nu = None
        if dau[h]["hop"]:
            x0, y0, x1, y1 = dau[h]["hop"]
            hop2 = vung_mat(S[:CAT[h]], toc_m[:CAT[h]])
            if hop2:
                hop2 = (hop2[0] - 15, hop2[1], hop2[2] - 15, hop2[3])
                x0, y0, x1, y1 = min(x0, hop2[0]), min(y0, hop2[1]), max(x1, hop2[2]), max(y1, hop2[3])
            mat_nu = lop_mat(S[:, 15:][:CAT[h]], toc_m[:, 15:][:CAT[h]], (x0, y0, x1, y1))
        dau[h]["toc_nu"] = (toc_nu, -15)
        dau[h]["mat_nu"] = mat_nu

    # ---- lớp đầu theo hướng: tên -> (ảnh, gx, gy) so với góc trái trên đầu tham chiếu
    LD = {h: {} for h in HUONG}
    for h in HUONG:
        d = dau[h]
        LD[h]["dau-troc"] = (d["troc"], 0, 0)
        LD[h]["toc/toc-ngan"] = (d["toc"], 0, 0)
        LD[h]["toc/toc-duoi-ngua"] = (d["toc_nu"][0], d["toc_nu"][1], 0)
        for gioi, M in (("nam", d["mat"]), ("nu", d["mat_nu"])):
            if M is None:
                continue
            for kieu in ("binh-thuong", "vui", "ngac-nhien", "chop-mat"):
                LD[h][f"mat/{gioi}/{kieu}"] = (M if kieu == "binh-thuong" else bieu_cam(M, kieu), 0, 0)
        for id_, (o, Fs) in non_ref.items():
            Fn = Fs[h]
            if o == "toc":
                img, tx = toc_ngoai(Fn, REF[h], CAT[h])
                LD[h][f"toc/{id_}"] = (img, tx, 0)
            else:
                ndx, ndy = khop_non(REF[h], Fn, CAT[h])
                day = d["hop"][1] + 3 if d["hop"] else None
                LD[h][f"non/{id_}"] = (tach_non_khac(Fn, REF[h], ndx, ndy, CAT[h], day=day, giu_toc=id_ in NON_GIU_TOC)
                                       if id_ in NON_KHAC else (tach_non(Fn), ndx, ndy))

    # ---- lớp khung: (h, k) -> tên -> ảnh (toạ độ khung), cùng goc
    LK = {}
    for (h, k), t in than.items():
        body, v = t["body"], t["v"]
        LK[(h, k)] = {
            "than": than_tran(body, v),
            "ao/ao-ba-lo-trang": lop_vung(body, v["ao"], v["vien"]),
            "quan/quan-dui-xanh": lop_vung(body, v["quan"], v["vien"]),
            "dep/dep-lao-xanh": lop_vung(body, v["dep"], v["vien"]),
            "ao/ao-luffy": ao_luffy(body, v, h, (CO[h][0] + t["dx"], CO[h][1] + t["dx"])),
            "quan/quan-luffy": quan_luffy(body, v),
            "dep/dep-rom-vang": dep_rom(body, v),
        }
        cx, g = (CO[h][0] + t["dx"], CO[h][1] + t["dx"]), t["goc"]
        ba_lo = lop_vung(body, v["ao"], v["vien"]) >= 0
        quan_m = lop_vung(body, v["quan"], v["vien"]) >= 0
        dep_m = lop_vung(body, v["dep"], v["vien"]) >= 0
        soc = to_lai(body, ba_lo, doi_tong(TRANG[0], TRANG[1], TRANG[2]))
        X, Y = toa_do(body, g)
        soc[ba_lo & ~np.isin(soc, [IV, IV2]) & (Y % 4 < 2)] = IXT[1]
        DO3 = ("#D94935", "#AD2E21", "#AD2E21", "#E63A22")
        KAKI = ("#CBB799", "#B49871", "#A66E3C", "#EADBBD")
        LK[(h, k)].update({
            "ao/ao-ba-lo-xanh": to_lai(body, ba_lo, doi_tong("#3CBBF0", "#0EA7EA", "#098CD1")),
            "ao/ao-ba-lo-soc": soc,
            "ao/ao-thun-ca": ao_thun_ca(body, v, h, cx, g),
            "ao/ao-phong-tet": ao_phong_tet(body, v, h, cx, g),
            "ao/ao-so-mi-caro": ao_so_mi_caro(body, v, h, cx, g),
            "ao/ao-khoac-gio": ao_khoac_gio(body, v, h, cx, g),
            "ao/vay-hoa": vay_hoa(body, v, h, cx, g),
            "ao/ao-dai-do": ao_dai(body, v, h, cx, g),
            "ao/ao-dai-tet": ao_dai(body, v, h, cx, g, mai=True),
            "quan/quan-dui-do": to_lai(body, quan_m, doi_tong(*DO3)),
            "quan/quan-dui-kaki": to_lai(body, quan_m, doi_tong(*KAKI)),
            "quan/quan-jean": quan_dai_jean(body, v),
            "quan/quan-short-kaki": quan_short_kaki(body, v, h),
            "dep/dep-lao-do": to_lai(body, dep_m, doi_tong(*DO3)),
            "dep/dep-to-ong": giay(body, v, h, "to-ong"),
            "dep/giay-the-thao": giay(body, v, h, "the-thao"),
            "non/khan-ran-co": khan_ran_co(body, v, h, cx, g),
        })
    D = dict(fr=fr, than=than, than_ref=than_ref, dau=dau, dau_lech=dau_lech, LD=LD, LK=LK, non_ref=non_ref, REF=REF)
    ctx = Ctx(D)
    for m in PLUGIN:
        m.them(ctx)
    # tóc khi đội nón: mọi tóc x mọi nón theo hướng (gồm món plugin)
    for h in HUONG:
        nons = [k.split("/")[1] for k in LD[h] if k.startswith("non/")]
        for toc in [k.split("/")[1] for k in list(LD[h]) if k.startswith("toc/") and "@" not in k]:
            t, tx, ty = LD[h][f"toc/{toc}"]
            for mon in nons:
                n_, nx, ny = LD[h][f"non/{mon}"]
                LD[h][f"toc/{toc}@{mon}"] = cat_toc_non(t, tx, ty, n_, nx, ny, LD[h]["dau-troc"])
    return D


class Ctx:
    """Giao diện cho plugin pixel_them_*.py (them(ctx)).

    ctx.dp: module này (mọi hàm, hằng: HUONG, KHUNG, CAT, CO, I, IV, IV2, IDA, ITOC, IXT, ITRANG, V, DA, TRANG, DO, BANG_NGUOI,
        BANG_RONG, ao_tay, tay_ao, co_tay, vung_co, to_lai, doi_tong, lop_vung, dan_mau, nguc, toa_do, keo_chan, chan_tru_ban,
        giay, quan_dai_jean, quan_short_kaki, gian, co, ke4, bien_ngoai, dich, gan_nhat, dia_ly, tach_non, tach_non_khac,
        khop_non, khop_than, toc_ngoai, k_theo_than, K_NAM, K_NU, ...). B: bảng màu (B.hex, B.rgb).
    ctx.than[(h, k)]: dict(body, v (vùng: co, vien, da, ao, quan, dep, chan, tay), truoc, goc, dx, dy); ctx.co_x(h, k): cột cổ.
    ctx.dau[h]: dict(H0 đầu đứng, toc, troc, mat, hop hộp mặt); ctx.REF[h]: khung đứng nam; ctx.than_ref[h]: thân của khung đó (bằng
        ctx.than[(h, "dung")] trừ ở biến thể Meowa); ctx.LD[h], ctx.LK[(h, k)]: lớp đã có.
    ctx.sheet(ten, k, bang=None, ncot=5): bắt lưới nhan-vat/nguon/pixel/<ten>.webp (có đệm) -> [hàng][cột] lưới chỉ số màu.
    ctx.khung("ao/id", ham): ham(body, v, h, k, co_x, goc) -> ảnh khung (cỡ body, -1 trống) cho mọi (h, k).
    ctx.dau_lop("non/id", ham): ham(h) -> (ảnh, gx, gy) so góc trái trên đầu tham chiếu, cho mọi hướng (nón, tóc: dịch như LD).
    ctx.che("ao/id", ["quan", ...]); ctx.an_dau("non/id"); ctx.mat_toc("toc-id", "nam"|"nu"|id mặt).
    """

    def __init__(self, D):
        self.dp = sys.modules[__name__]
        self.B = B
        self.D = D
        self.than, self.dau, self.LD, self.LK, self.REF = D["than"], D["dau"], D["LD"], D["LK"], D["REF"]
        self.than_ref = D["than_ref"]

    def co_x(self, h, k):
        dx = self.than[(h, k)]["dx"]
        return CO[h][0] + dx, CO[h][1] + dx

    def sheet(self, ten, k, bang=None, ncot=5):
        p = NGUON / f"{ten}.webp"
        bang = B.hex if bang is None else bang
        khoa = hashlib.sha1(f"{p.stat().st_mtime_ns}{k}{bang}{ncot}{Path(PL.__file__).stat().st_mtime_ns}"
                            f"{PL.MAU_THEM.stat().st_mtime_ns}".encode()).hexdigest()
        dem = DEM.with_name(f"xomcau-pixel-dem-{ten}.pkl")
        if dem.exists():
            d = pickle.loads(dem.read_bytes())
            if d["khoa"] == khoa:
                return d["o"]
        o = bat_sheet(ten, k, bang, ncot)
        dem.write_bytes(pickle.dumps({"khoa": khoa, "o": o}))
        return o

    def khung(self, ten, ham):
        for (h, k), t in self.than.items():
            self.LK[(h, k)][ten] = ham(t["body"], t["v"], h, k, self.co_x(h, k), t["goc"])

    def dau_lop(self, ten, ham):
        for h in HUONG:
            self.LD[h][ten] = ham(h)

    def che(self, ten, o):
        CHE[ten] = list(o)

    def an_dau(self, ten):
        AN_DAU.add(ten)

    def mat_toc(self, toc, mat):
        MAT_TOC[toc] = mat


def khop_non(R, Fn, cut):
    """Dời khung tham chiếu đồ đội đầu vào khung đứng nam: khớp bóng thân dưới cằm và da mặt dưới."""
    tot = None
    m = slice(cut - 14, cut + 32)  # mặt dưới và thân (chân có thể đang bước ở sheet khác)
    for dy in range(-25, 15):
        for dx in range(-15, 16):
            S = dich(Fn, dx, dy, R.shape)
            a, b = S[m] >= 0, R[m] >= 0
            sc = (a & b).sum() - (a ^ b).sum() + 2 * ((S[m] == R[m]) & b & np.isin(R[m], IDA)).sum()
            if tot is None or sc > tot[0]:
                tot = (sc, dx, dy)
    return tot[1], tot[2]


# ---------------------------------------------------------------- tay cầm cần, chỗ ngồi xe (toạ độ so với neo, px sprite)
# nắm tay cầm cần (đo trên ảnh ghép có lưới neo); hướng lên tay khuất trước ngực, cần vẽ sau người
_TAY = {
    "xuong": {"quang1": (15, -62), "quang2": (-30, -60), "quang3": (0, -47), "cho": (0, -42), "can": (0, -45), "keo1": (0, -48), "keo2": (5, -55)},
    "xuong-trai": {"quang1": (18, -62), "quang2": (-35, -62), "quang3": (-15, -49), "cho": (-17, -38), "can": (-15, -45), "keo1": (-12, -48), "keo2": (-5, -52)},
    "trai": {"quang1": (18, -60), "quang2": (-32, -62), "quang3": (-28, -46), "cho": (-22, -40), "can": (-17, -42), "keo1": (-12, -45), "keo2": (-8, -52)},
    "len-trai": {"quang1": (22, -62), "quang2": (-38, -58), "quang3": (-32, -46), "cho": (-25, -40), "can": (-20, -43), "keo1": (-17, -46), "keo2": (-15, -50)},
    "len": {"quang1": (28, -62), "quang2": (28, -60), "quang3": (0, -45), "cho": (0, -42), "can": (0, -42), "keo1": (0, -45), "keo2": (0, -48)},
}
TAY = {(h, k): list(p) for h, d in _TAY.items() for k, p in d.items()}
# điểm ngồi (mông chạm yên) của khung ngoi
NGOI = {"xuong": [0, -28], "xuong-trai": [0, -27], "trai": [5, -27], "len-trai": [3, -27], "len": [0, -27]}
# danh mục: món theo ô (tên, thứ tự tủ đồ), gương mặt, bộ mặc định
DL = json.loads((NHAN_VAT / "du-lieu.json").read_text(encoding="utf-8"))
CHE = {"ao/vay-hoa": ["quan"], "ao/ao-dai-do": ["quan"], "ao/ao-dai-tet": ["quan"]}
AN_DAU = set()  # mũ trùm kín đầu (plugin ctx.an_dau): không vẽ đầu trọc dưới
# mặt mặc định theo tóc (bộ đồ không có `mat`: bản lưu cũ, NPC chưa gán)
MAT_TOC = {"toc-ngan": "nam", "toc-duoi-ngua": "nu", "toc-xoan": "nam", "toc-mai-bang": "nu"}
GUONG_MAT = {m["id"]: m["ten"] for m in DL["guongMat"]}


def xuat(D, ra=RA):
    if ra.exists():
        shutil.rmtree(ra)
    ra.mkdir(parents=True)
    LD, LK, dau_lech = D["LD"], D["LK"], D["dau_lech"]
    rig = {"tiLe": 0.5, "tuThe": TU_THE, "huong": HUONG, "dau": {}, "tay": {}, "ngoi": {}, "mat": {},
           "do": {o: {} for o in ("toc", "ao", "quan", "dep", "non")}}
    for h in HUONG:
        rig["dau"][h] = {k: list(map(int, dau_lech[(h, k)])) for k in KHUNG}
        rig["tay"][h] = {k: TAY[(h, k)] for k in KHUNG if (h, k) in TAY}
        if h in NGOI:
            rig["ngoi"][h] = NGOI[h]
    # gom lớp theo món (mỗi món một atlas)
    mon = {}
    for (h, k), L in LK.items():
        goc = D["than"][(h, k)]["goc"]
        tr = D["than"][(h, k)]["truoc"]
        for ten, img in L.items():
            mon.setdefault(ten, []).append((f"{h}/{k}", np.where(tr, -1, img), goc))
            mon[ten].append((f"{h}/{k}/t", np.where(tr, img, -1), goc))
    for h in HUONG:
        for ten, (img, gx, gy) in LD[h].items():
            base, _, bien = ten.partition("@")
            if ten.startswith("mat/"):
                _, id_, kieu = ten.split("/")
                mon.setdefault(f"mat/{id_}", []).append((f"{h}/{kieu}", img, (gx, gy)))
            else:
                mon.setdefault(base, []).append((f"{h}@{bien}" if bien else h, img, (gx, gy)))
    for ten, ds in mon.items():
        at = Atlas()
        for khoa, img, goc in ds:
            at.them(img, khoa, goc)
        tep = ten.replace("/", "-") + ".png"
        khung = at.ghi(ra / tep)
        # ?v=băm nội dung: dựng lại đổi chỗ khung trong atlas, trình duyệt không được dùng ảnh cũ trong đệm với toạ độ mới
        ban = hashlib.sha1((ra / tep).read_bytes()).hexdigest()[:10]
        muc = {"anh": f"{tep}?v={ban}", "khung": {k: list(map(int, v)) for k, v in khung.items()}}
        if ten in AN_DAU:
            muc["anDau"] = True
        if ten in CHE:
            muc["che"] = CHE[ten]
        o, _, id_ = ten.partition("/")
        if o in ("toc", "non") and ten in LD[HUONG[0]]:
            muc["dinh"] = {h: int(LD[h][ten][2] + np.where(LD[h][ten][0] >= 0)[0].min()) for h in HUONG}
        elif o == "non":
            muc["than"] = True  # đồ ô nón vẽ trên thân theo khung (khăn rằn quàng cổ)
        if o == "toc":
            muc["mat"] = MAT_TOC.get(id_, "nam")
        if ten in ("than", "dau-troc"):
            rig[ten] = muc
        elif o == "mat":
            rig["mat"][id_] = muc
        else:
            rig["do"][o][id_] = muc
    rig["dinhDau"] = {h: int(np.where(LD[h]["dau-troc"][0] >= 0)[0].min()) for h in HUONG}
    rig["guongMat"] = [m for m in DL["guongMat"] if m["id"] in rig["mat"]]
    rig["tuDo"] = {o: [m for m in DL["do"][o] if m["id"] in rig["do"][o]] for o in rig["do"]}
    rig["macDinh"] = DL["macDinh"]
    thieu = [f"{o}/{m['id']}" for o in DL["do"] for m in DL["do"][o] if m["id"] not in rig["do"][o]]
    thieu += [f"mat/{m['id']}" for m in DL["guongMat"] if m["id"] not in rig["mat"]]
    if thieu:
        print("chưa có bản pixel (không vào tủ đồ, game vẽ món mặc định của ô):", ", ".join(thieu))
    (ra / "rig-pixel.json").write_text(json.dumps(rig, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return rig


# ---------------------------------------------------------------- ảnh duyệt
def ghep(D, h, k, tp, kieu="binh-thuong"):
    """Ghép một khung đúng luật game, khung 120x150, neo ở (60, 135)."""
    W, H, AX, AY = 120, 150, 60, 135
    cv = np.full((H, W), -1, np.int32)

    def dan(img, gx, gy):
        ys, xs = np.where(img >= 0)
        y2, x2 = ys + AY + gy, xs + AX + gx
        ok = (y2 >= 0) & (y2 < H) & (x2 >= 0) & (x2 < W)
        cv[y2[ok], x2[ok]] = img[ys[ok], xs[ok]]

    LK, LD = D["LK"][(h, k)], D["LD"][h]
    t = D["than"][(h, k)]
    gx, gy = t["goc"]
    hx, hy = D["dau_lech"][(h, k)]
    che = set()
    for o in ("ao", "non"):
        che |= set(CHE.get(f"{o}/{tp.get(o)}", []))
    lop_than = ["than"] + [f"{o}/{tp[o]}" for o in ("quan", "ao", "dep", "non") if o not in che and tp.get(o) and f"{o}/{tp[o]}" in LK]
    for ten in lop_than:
        dan(np.where(~t["truoc"], LK[ten], -1), gx, gy)
    if f"non/{tp.get('non')}" not in AN_DAU:
        img, ax_, ay_ = LD["dau-troc"]
        dan(img, hx + ax_, hy + ay_)
    toc = tp.get("toc")
    mat = tp.get("mat") or MAT_TOC.get(toc, "nam")
    if "mat" not in che and f"mat/{mat}/{kieu}" in LD:
        img, ax_, ay_ = LD[f"mat/{mat}/{kieu}"]
        dan(img, hx + ax_, hy + ay_)
    if toc and "toc" not in che:
        key = f"toc/{toc}@{tp.get('non')}"
        img, ax_, ay_ = LD[key] if key in LD else LD[f"toc/{toc}"]
        dan(img, hx + ax_, hy + ay_)
    if tp.get("non") and f"non/{tp['non']}" in LD:
        img, ax_, ay_ = LD[f"non/{tp['non']}"]
        dan(img, hx + ax_, hy + ay_)
    for ten in lop_than:
        dan(np.where(t["truoc"], LK[ten], -1), gx, gy)
    return cv


BO_XEM = [
    {"toc": "toc-ngan", "ao": "ao-ba-lo-trang", "quan": "quan-dui-xanh", "dep": "dep-lao-xanh"},
    {"toc": "toc-duoi-ngua", "ao": "ao-ba-lo-trang", "quan": "quan-dui-xanh", "dep": "dep-lao-xanh", "non": "non-la"},
    {"toc": "toc-ngan", "ao": "ao-luffy", "quan": "quan-luffy", "dep": "dep-rom-vang", "non": "mu-rom-luffy"},
    {"toc": "toc-ngan", "ao": "do-nguoi-nhen", "quan": "quan-dui-xanh", "dep": "dep-lao-xanh", "non": "mu-nguoi-nhen"},
]


def ghi_luoi(o, duong, z=3):
    """Lưới ô 120x150 (mỗi hàng một danh sách khung ghép), nền cỏ, phóng z lần nearest."""
    W, H = 120, 150
    cot = max(len(r) for r in o)
    out = np.zeros((H * len(o), W * cot, 4), np.uint8)
    out[...] = (119, 201, 71, 255)
    for r, hang in enumerate(o):
        for c, cv in enumerate(hang):
            rgba = B.ra_rgba(cv)
            m = rgba[..., 3] > 0
            out[r * H:(r + 1) * H, c * W:(c + 1) * W][m] = rgba[m]
    duong.parent.mkdir(parents=True, exist_ok=True)
    PL.phong(out, z).save(duong, optimize=True)


def anh_duyet(D):
    """pixel-b.png: 4 bộ tiêu biểu x (5 hướng đứng, vài khung) và biểu cảm; pixel-b-dau.png: mỗi tóc, nón một hàng 5 hướng đứng (nam)
    rồi 5 hướng (nữ); pixel-b-do.png: mỗi áo, quần, dép, khăn một hàng 5 hướng đứng và khung đi, chờ, kéo, giơ cá, ngồi, quăng."""
    o = []
    for tp in BO_XEM:
        o.append([ghep(D, h, "dung", tp) for h in HUONG] + [ghep(D, "xuong", k, tp) for k in ("di1", "quang1", "keo1", "gioCa", "ngoi")]
                 + [ghep(D, "trai", k, tp) for k in ("di1", "quang2", "keo2")])
    nu = dict(BO_XEM[1], non=None)
    o.append([ghep(D, "xuong", "dung", BO_XEM[0], kieu) for kieu in ("binh-thuong", "vui", "ngac-nhien", "chop-mat")]
             + [ghep(D, "xuong-trai", "dung", nu, kieu) for kieu in ("binh-thuong", "vui", "ngac-nhien", "chop-mat")])
    ghi_luoi(o, XEM)
    nam, nu = BO_XEM[0], dict(BO_XEM[0], toc="toc-duoi-ngua")
    ids = lambda o_: sorted({k.split("/")[1].split("@")[0] for k in D["LD"]["xuong"] if k.startswith(o_ + "/")})
    o = [[ghep(D, h, "dung", dict(nam, toc=t)) for h in HUONG] + [ghep(D, h, "dung", dict(nu, toc=t)) for h in HUONG] for t in ids("toc")]
    o += [[ghep(D, h, "dung", dict(nam, non=n)) for h in HUONG] + [ghep(D, h, "dung", dict(nu, non=n)) for h in HUONG]
          for n in ids("non") + ["khan-ran-co"]]
    ghi_luoi(o, XEM.with_name("pixel-b-dau.png"), 2)
    o = []
    for ten in sorted(D["LK"][("xuong", "dung")]):
        oo, _, id_ = ten.partition("/")
        if oo not in ("ao", "quan", "dep"):
            continue
        tp = dict(nam, **{oo: id_})
        o.append([ghep(D, h, "dung", tp) for h in HUONG] + [ghep(D, "xuong", k, tp) for k in ("di1", "cho", "keo2", "gioCa", "ngoi")]
                 + [ghep(D, "trai", k, tp) for k in ("di1", "quang2")] + [ghep(D, "xuong-trai", "di3", tp), ghep(D, "len-trai", "cho", tp)])
    ghi_luoi(o, XEM.with_name("pixel-b-do.png"), 2)
    # pixel-b-mat.png: mỗi gương mặt một hàng (tóc mặc định của mặt đó): 3 hướng có mặt x 4 biểu cảm, rồi đi, giơ cá
    o = []
    for id_ in GUONG_MAT:
        toc = next((t for t, m in MAT_TOC.items() if m == id_), "toc-ngan")
        tp = dict(nam, toc=toc, mat=id_)
        o.append([ghep(D, h, "dung", tp, kieu) for h in ("xuong", "xuong-trai", "trai")
                  for kieu in ("binh-thuong", "vui", "ngac-nhien", "chop-mat")] + [ghep(D, "xuong", "di2", tp), ghep(D, "xuong", "gioCa", tp, "vui")])
    ghi_luoi(o, XEM.with_name("pixel-b-mat.png"), 2)


def anh_npc(D, z=2):
    """npc/xem/npc-trang-phuc.png: mọi NPC (npc/du-lieu.json) rồi NPC động (npc-dong.json) mặc đúng `tp` (cả mặt), mỗi người một
    hàng: tên, vai, 8 hướng đứng (3 hướng phải lật như game), đi xuống, giơ cá; hai cột, nền cỏ, phóng z lần nearest."""
    from duong_dan import NPC
    from PIL import ImageDraw, ImageFont
    npc = json.loads((NPC / "du-lieu.json").read_text(encoding="utf-8"))
    dong = json.loads((NPC / "npc-dong.json").read_text(encoding="utf-8"))["nhanVat"]
    W, H, NHAN = 120, 150, 150
    hang = []
    for v in list(npc.values()) + list(dong.values()):
        tp = {k: x for k, x in v["tp"].items() if x}
        d = {h: ghep(D, h, "dung", tp) for h in HUONG}
        o = [d[h] for h in HUONG] + [d[h][:, ::-1] for h in ("len-trai", "trai", "xuong-trai")]
        hang.append((v["ten"], v.get("vai", ""), o + [ghep(D, "xuong", "di2", tp), ghep(D, "xuong", "gioCa", tp, "vui")]))
    nua = (len(hang) + 1) // 2
    rong = NHAN + W * len(hang[0][2])
    out = np.zeros((H * nua, rong * 2, 4), np.uint8)
    out[...] = (119, 201, 71, 255)
    for i, (_, _, o) in enumerate(hang):
        x0, y0 = (i // nua) * rong + NHAN, (i % nua) * H
        for c, cv in enumerate(o):
            rgba = B.ra_rgba(cv)
            m = rgba[..., 3] > 0
            out[y0:y0 + H, x0 + c * W:x0 + (c + 1) * W][m] = rgba[m]
    im = PL.phong(out, z)
    g = ImageDraw.Draw(im)
    f, f2 = ImageFont.truetype("segoeuib.ttf", 13 * z), ImageFont.truetype("segoeui.ttf", 11 * z)
    for i, (ten, vai, _) in enumerate(hang):
        x, y = (i // nua) * rong * z + 8 * z, (i % nua) * H * z + 56 * z
        g.text((x, y), ten, font=f, fill=(63, 46, 43))
        g.text((x, y + 18 * z), vai, font=f2, fill=(63, 46, 43))
    ra = NPC / "xem" / "npc-trang-phuc.png"
    ra.parent.mkdir(parents=True, exist_ok=True)
    im.save(ra, optimize=True)


if __name__ == "__main__":
    D = dung()
    xuat(D)
    anh_duyet(D)
    anh_npc(D)
    xuat(dung(nap_meowa()), RA / "meowa")  # biến thể thử thân Meowa (game ?than=meowa)
    print("xong:", RA, XEM)
