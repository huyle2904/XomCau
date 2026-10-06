"""Bãi Biển mềm nét (1792x1024 ô, k=2 px ảnh mỗi ô): bake nền từ vân lặp GPT, mép chuyển, khối đá (kè, sân hải đăng,
ghềnh) và bến gỗ có mặt đứng, decal, bóng vật; vật lẻ lấy từ thư viện vật mềm; lớp nước động (lấp lánh, bọt sóng) xuất riêng.

Vào: map/bai-bien/du-lieu.json (nguồn duy nhất, cùng toạ độ ô với map/phac-thao/bai-bien.json), nguon/van-*.webp (vân),
     nguon/decal-*.webp, nguon/<vật riêng>.webp; map/thu-vien-mem/vat.json + vat-mem.webp (chạy thu_vien_mem.py trước).
Ra:  map/bai-bien/bai-bien.json, vat.json, vat-rieng.webp, nen/nen-<cột>-<hàng>.webp (mảnh 512 px = 256 ô, game nạp dần theo camera),
     nuoc/lap-lanh.webp, nuoc/bot-*.webp (dải bọt cắt mảnh 256 px, bỏ mảnh trống), xem/map-toan-canh.png (1 px mỗi ô).
Ảnh soi (ngoài repo): <TEMP>/xomcau-bien/va-cham.png (đi được, nước theo loại), <TEMP>/xomcau-bien/nen-k2.png (nền + vật k=2).
Chạy: python map/cong-cu/thu_vien_mem.py && python map/cong-cu/dung_bai_bien.py
"""
import json
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import MAP  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mem_chung as mc  # noqa: E402
import thu_vien_mem as tvm  # noqa: E402

THU = MAP / "bai-bien"
NGUON = THU / "nguon"
TV = MAP / "thu-vien-mem"
SOI = Path(tempfile.gettempdir()) / "xomcau-bien"
K = 2
MANH = 512
MANH_BOT = 256
CHAT_NEN = 92  # webp có mất của mảnh nền

# Vân: file nguồn, màu đích (Lab trung bình), độ lệch giữ lại, cỡ lặp (px ảnh một lần lặp), phần giữa giữ lại (ảnh GPT hay
# loang mép: đá lát mép mờ trong suốt nên chỉ lấy 70% giữa)
VAN = {
    "cat-kho": ("van-cat-kho", "#EBD29B", 0.8, 768, 0.92),
    "cat-uot": ("van-cat-uot", "#D2B27C", 0.8, 768, 0.92),
    "co": ("van-co", "#7CC64C", 0.9, 640, 0.92),
    "da-lat": ("van-da-lat", "#CFC6B2", 0.95, 420, 0.70),
    "da-mat": ("van-da-mat", "#9E8F7E", 1.0, 360, 0.90),
    "da-ghenh": ("van-da-ghenh", "#7A716A", 0.95, 480, 0.90),
    "duong": ("van-duong", "#D9C9A8", 0.85, 300, 0.90),
    "go": ("van-go", "#A9773F", 1.0, 360, 0.90),
    "nuoc-nong": ("van-nuoc-nong", "#5BD0DE", 0.85, 1024, 0.92),
    "nuoc-sau": ("van-nuoc-sau", "#3AA6E4", 0.85, 1024, 0.92),
}
VAN_KHOI = {"da-lat", "da-mat", "da-ghenh", "duong", "go"}  # vân có khối: ghép mép bằng đường cắt, không trộn mờ
MAU_BOT = mc.hex_f("#F6F2E8")
MAU_BONG = np.array([0.60, 0.62, 0.76], np.float32)  # nhân màu khi bóng đặc (ấm, không xám đen)
VIEN = np.array(mc.VIEN, np.float32) / 255
_van = {}


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def doc_van(ten, PW, PH):
    if ten not in _van:
        f, dich, lech, co, giua = VAN[ten]
        a = mc.doc(NGUON / f"{f}.webp")[..., :3]
        h, w = a.shape[:2]
        ch, cw = int(h * giua), int(w * giua)
        a = a[(h - ch) // 2:(h - ch) // 2 + ch, (w - cw) // 2:(w - cw) // 2 + cw]
        if ten in VAN_KHOI:
            a = mc.lien_mep_cat(a)
        a = cv2.resize(a, (co, co), interpolation=cv2.INTER_AREA)
        a = mc.khop_mau(a, dich, lech)
        if ten not in VAN_KHOI:
            a = mc.lien_mep(a)
        _van[ten] = a
    return mc.lap(_van[ten], PW, PH)


def bien_doi_thap(img, seed, bien=0.05):
    """Biến đổi tần số thấp (sáng tối +-bien) để lần lặp vân không giống nhau."""
    n = mc.nhieu(img.shape[0], img.shape[1], 300, seed, 2)
    return np.clip(img * (1 + (n[..., None] - 0.5) * 2 * bien), 0, 1)


def to_vien(img, m, day):
    """Tô viền nâu trong mặt nạ m, sát mép, dày `day` px, khử răng cưa."""
    d = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)
    a = np.clip(day + 0.5 - d, 0, 1) * m
    return mc.tron(img, VIEN, a)


def duong_cong(diem, vong=False, n=24):
    """Đường cong Catmull-Rom đi qua mọi điểm (ô), mỗi đoạn n điểm; vòng kín thì nối điểm cuối về điểm đầu."""
    P = np.array(diem, np.float64)
    if len(P) < 3:
        return P
    if vong:
        Q = np.vstack([P[-1:], P, P[:2]])
    else:
        Q = np.vstack([P[:1] * 2 - P[1:2], P, P[-1:] * 2 - P[-2:-1]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        out.append(0.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    if not vong:
        out.append(P[-1:])
    return np.vstack(out)


def hinh_khoi(h, PH, PW):
    """Mặt nạ bool của một hình trong khối: poly, rect, rect bo góc (`bo` ô)."""
    if "poly" in h:
        return mc.da_giac(PH, PW, h["poly"], K)
    x0, y0, x1, y1 = h["rect"]
    r = h.get("bo", 0)
    if not r:
        return mc.da_giac(PH, PW, [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], K)
    m = np.zeros((PH * 4, PW * 4), np.uint8)
    s = 4 * K
    cv2.rectangle(m, (int((x0 + r) * s), int(y0 * s)), (int((x1 - r) * s), int(y1 * s)), 1, -1)
    cv2.rectangle(m, (int(x0 * s), int((y0 + r) * s)), (int(x1 * s), int((y1 - r) * s)), 1, -1)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        cv2.circle(m, (int(cx * s), int(cy * s)), int(r * s), 1, -1)
    return cv2.resize(m.astype(np.float32), (PW, PH), interpolation=cv2.INTER_AREA) >= 0.5


def da_giac_tu_ras(ras, lo=True, eps=0.8):
    """Raster ô -> đa giác [(ngoài, [lỗ])] cho JSON map."""
    cs, hier = cv2.findContours(ras.astype(np.uint8), cv2.RETR_CCOMP if lo else cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = []
    if not cs:
        return out
    hier = hier[0]
    for i, c in enumerate(cs):
        if (lo and hier[i][3] != -1) or cv2.contourArea(c) < 40:
            continue
        p = cv2.approxPolyDP(c, eps, True)[:, 0].tolist()
        lo_ = []
        if lo:
            j = hier[i][2]
            while j != -1:
                if cv2.contourArea(cs[j]) >= 20:
                    lo_.append(cv2.approxPolyDP(cs[j], eps, True)[:, 0].tolist())
                j = hier[j][0]
        out.append((p, lo_))
    return out


def chieu_bong(a, neo, dai, ss=4):
    """Bóng chiếu của vật cao (cây) xuống đất, đổ gần thẳng xuống dưới như nhà chính diện: điểm cao v trên neo rơi về
    (x + v*dai*0.3, neo + v*dai*0.45). Chiếu ở lưới mịn ss lần rồi thu về để mép bóng không bậc thang; trả alpha bóng cùng
    gốc toạ độ với ảnh vật."""
    al = (cv2.resize(a[..., 3], None, fx=ss, fy=ss, interpolation=cv2.INTER_LINEAR) > 0.5).astype(np.float32)
    ny = neo[1] * ss
    sx, sy = dai * 0.3, dai * 0.45
    h, w = al.shape
    W = int(w + h * sx + 4 * ss) // ss * ss
    H = int(ny + (ny + 4) * sy + 4 * ss) // ss * ss
    M = np.float32([[1, -sx, sx * ny], [0, -sy, (1 + sy) * ny]])
    b = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_NEAREST)
    b[: int(ny) - 2 * ss] = 0  # bóng chỉ nằm từ chân trở xuống
    return cv2.resize(b, (W // ss, H // ss), interpolation=cv2.INTER_AREA)


def dan_max(dst, src, x, y):
    h, w = src.shape[:2]
    H, W = dst.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 > x0 and y1 > y0:
        dst[y0:y1, x0:x1] = np.maximum(dst[y0:y1, x0:x1], src[y0 - y:y1 - y, x0 - x:x1 - x])


def dan_rgba(dst, src, x, y, alpha=1.0):
    h, w = src.shape[:2]
    H, W = dst.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 > x0 and y1 > y0:
        s = src[y0 - y:y1 - y, x0 - x:x1 - x]
        a = s[..., 3:] * alpha
        dst[y0:y1, x0:x1, :3] = dst[y0:y1, x0:x1, :3] * (1 - a) + s[..., :3] * a


def poisson(mask, n, r, rng):
    """Tối đa n điểm (px) trong mặt nạ, cách nhau từ r px."""
    ys, xs = np.nonzero(mask)
    pts = []
    for _ in range(n * 80):
        if len(pts) >= n or not len(ys):
            break
        i = rng.integers(len(ys))
        p = (int(xs[i]), int(ys[i]))
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= r * r for q in pts):
            pts.append(p)
    return pts


# ---------- vật ----------
def nap_vat(D):
    tv = json.loads((TV / "vat.json").read_text(encoding="utf-8"))
    at_tv = mc.doc(TV / "vat-mem.webp")
    print("vật riêng:")
    at_r, muc_r, _ = tvm.dung_bo(D["vatRieng"], NGUON, "vat-rieng.webp")
    mc.ghi(THU / "vat-rieng.webp", at_r)
    muc = {i: {**m, "file": "../thu-vien-mem/" + m["file"], "nguon": "thư viện mềm: " + m["nguon"]} for i, m in tv.items()}
    muc.update(muc_r)

    def anh(i, lat=False):
        m = muc[i]
        x, y, w, h = m["khung"][0]
        a = (at_r if i in muc_r else at_tv)[y:y + h, x:x + w]
        neo = (m["neo"][0] * K, m["neo"][1] * K)
        if lat:
            a = a[:, ::-1]
            neo = (a.shape[1] - neo[0], neo[1])
        return a, neo
    return muc, anh


def rai_vat(D, cam, rng, PH, PW):
    """Vật rải tự động (`rai`): mỗi mục một loại hoặc nhiều loại xen nhau, Poisson trong đa giác vùng, tránh mặt nạ cam và
    cách vật đặt tay từ 50 ô."""
    c8 = cam.astype(np.uint8)
    for v in D["vat"]:
        cv2.circle(c8, (int(v["x"] * K), int(v["y"] * K)), 50 * K, 1, -1)
    cam = c8 > 0
    out = []
    for r in D.get("rai", []):
        m = np.zeros((PH, PW), bool)
        for p in r["vung"]:
            m |= mc.da_giac(PH, PW, p, K)
        m &= ~cam
        for j, (x, y) in enumerate(poisson(m, r["so"], r["cach"] * K, rng)):
            ids = r["id"] if isinstance(r["id"], list) else [r["id"]]
            out.append({"id": ids[j % len(ids)], "x": x // K, "y": y // K, "lat": bool(rng.random() < 0.5)})
    return out


# ---------- decal ----------
def cat_sheet(ten, luoi, ten_o, co, giu=0.0):
    """Cắt sheet decal (lưới cột x hàng, nền phẳng hoặc trong suốt) thành từng món, thu về k=2 theo cỡ ô của loại."""
    a = mc.doc(NGUON / f"{ten}.webp")
    rgba = a if a.shape[2] == 4 and (a[..., 3] < 0.5).mean() > 0.05 else mc.tach_nen(a[..., :3], giu_cum=giu)[0]
    al = rgba[..., 3] > 0.5
    nhan, _ = ndi.label(ndi.binary_dilation(al, iterations=6))
    h, w = al.shape
    cot, hang = luoi
    out = {}
    for i, sl in enumerate(ndi.find_objects(nhan)):
        ys, xs = sl
        if (ys.stop - ys.start) * (xs.stop - xs.start) < 1500:
            continue
        cy, cx = (ys.start + ys.stop) / 2, (xs.start + xs.stop) / 2
        loai = ten_o[min(hang - 1, int(cy / h * hang))][min(cot - 1, int(cx / w * cot))]
        m = rgba[ys, xs].copy()
        m[..., 3] *= nhan[ys, xs] == i + 1
        c = co[loai] * K
        s = max(m.shape[:2])
        m = mc.don_alpha(mc.thu_nho(m, max(2, round(m.shape[1] * c / s)), max(2, round(m.shape[0] * c / s)), 0.25))
        out.setdefault(loai, []).append(m)
    return out


def dau_chan(img, m, so, rng):
    """Một vệt dấu chân trần trên vùng m: lõm cát sẫm một bậc, mép sáng phía dưới."""
    ys, xs = np.nonzero(m)
    if not len(ys):
        return
    i = rng.integers(len(ys))
    x, y = float(xs[i]), float(ys[i])
    goc = rng.uniform(0, 2 * np.pi)
    r = int(7 * K)
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    for j in range(so):
        dx, dy = np.cos(goc), np.sin(goc)
        lech = (1 if j % 2 else -1) * 3.5 * K
        cx, cy = int(x - dy * lech), int(y + dx * lech)
        if r <= cx < m.shape[1] - r - 1 and r <= cy < m.shape[0] - r - 1 and m[cy, cx]:
            u = (xx * dx + yy * dy) / (3.4 * K)
            v = (-xx * dy + yy * dx) / (1.9 * K)
            a = mc.mep((np.sqrt(u * u + v * v) - 1) * 1.9 * K, 0.8)
            hl = mc.mep((np.sqrt((u - 0.15) ** 2 + (v + 0.25) ** 2) - 1) * 1.9 * K, 0.8) * (1 - a)
            o = img[cy - r:cy + r + 1, cx - r:cx + r + 1]
            o *= 1 - 0.13 * a[..., None]
            o += (1 - o) * 0.10 * hl[..., None]
        x += dx * 9 * K + rng.normal(0, 0.6)
        y += dy * 9 * K + rng.normal(0, 0.6)
        goc += rng.normal(0, 0.12)


def main():
    D = json.loads((THU / "du-lieu.json").read_text(encoding="utf-8"))
    W, H = D["kichThuoc"]["w"], D["kichThuoc"]["h"]
    PW, PH = W * K, H * K
    Y, X = np.mgrid[0:PH, 0:PW].astype(np.float32)
    rng = np.random.default_rng(7)
    muc, anh_vat = nap_vat(D)

    # ---------- mặt nạ đất ----------
    dat_b = mc.da_giac(PH, PW, D["bo"], K)
    sd_dat = mc.kc_co_dau(dat_b) + (mc.nhieu(PH, PW, 90, 11) - 0.5) * 6 * K
    dat_a = mc.mep(sd_dat)
    kc_nuoc = np.maximum(sd_dat, 0) / K          # ô, từ bờ ra nước
    kc_dat = np.maximum(-sd_dat, 0) / K          # ô, từ bờ vào đất
    sd_co = mc.kc_co_dau(mc.da_giac(PH, PW, D["co"], K)) + (mc.nhieu(PH, PW, 70, 12) - 0.5) * 2 * D["coGon"] * K
    co_a = mc.mep(sd_co) * dat_a
    cay_b = np.zeros((PH, PW), bool)
    for p in D["cay"]:
        cay_b |= mc.da_giac(PH, PW, p, K)
    sd_cay = mc.kc_co_dau(cay_b) + (mc.nhieu(PH, PW, 50, 14) - 0.5) * 16 * K
    cay_a = mc.mep(sd_cay, 3.0) * dat_a
    # đường: đường cong Catmull-Rom qua các điểm (vòng kín nếu `vong`), nét tròn đầu, không góc gắt; quảng trường là hình tròn
    duong_b = np.zeros((PH, PW), np.uint8)
    for d in D["duong"]:
        p = np.round(duong_cong(d["diem"], d.get("vong", False)) * K).astype(np.int32)
        cv2.polylines(duong_b, [p], bool(d.get("vong")), 1, int(d["rong"] * K), cv2.LINE_8)
        for q in (p[0], p[-1]):
            cv2.circle(duong_b, (int(q[0]), int(q[1])), int(d["rong"] * K / 2), 1, -1)
    for q in D.get("quangTruong", []):
        cv2.circle(duong_b, (int(q["tam"][0] * K), int(q["tam"][1] * K)), int(q["r"] * K), 1, -1)
    sd_duong = mc.kc_co_dau(duong_b > 0) + (mc.nhieu(PH, PW, 30, 15) - 0.5) * 5 * K
    duong_o = cv2.resize(duong_b.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA) >= 0.5
    del duong_b
    duong_a = mc.mep(sd_duong) * dat_a
    n_uot = mc.nhieu(PH, PW, 60, 13)
    gioi_uot = (D["catUot"] + (n_uot - 0.5) * 14) * K
    uot_a = mc.mep(kc_dat * K - gioi_uot, 2.0)

    # ---------- khối có mặt đứng: kè + sân hải đăng, ghềnh, bến gỗ ----------
    khoi = []
    for kb in D["khoi"]:
        T = np.zeros((PH, PW), bool)
        for h_ in kb["hinh"]:
            T |= hinh_khoi(h_, PH, PW)
        hcot = np.full(PW, kb["cao"] * K, np.float32)
        for x0, hh in kb.get("caoTheo", []):
            hcot[int(x0 * K):] = hh * K
        if "doc" in kb:
            hcot *= smooth(kb["doc"][0] * K, kb["doc"][1] * K, np.arange(PW, dtype=np.float32))
        F = np.zeros_like(T)
        for d in range(1, int(hcot.max()) + 1):
            sh = np.zeros_like(T)
            sh[d:] = T[:-d]
            F |= sh & (d <= hcot)[None, :]
        F &= ~T
        TF = T | F
        # độ sâu tương đối trên mặt đứng: 0 sát mép mặt trên, 1 ở chân (dò theo cột)
        tren = np.zeros((PH, PW), np.float32)
        acc = np.zeros(PW, np.float32)
        for y in range(PH):
            acc = np.where(T[y], 0, acc + 1)
            tren[y] = acc
        sau = np.clip(tren / np.maximum(hcot[None, :], 1), 0, 1)
        di = T if kb["diDuoc"] is True else mc.da_giac(PH, PW, kb["diDuoc"], K)
        # gốc khối vùi trong cát: cát phủ dần từ đầu khối trên bãi tới phuCat[1] (mép gợn), phủ cả nét viền
        x_phu = kb["phuCat"][1] * K + (mc.nhieu(PH, PW, 40, 61 + len(khoi)) - 0.5) * 24 * K
        TF_no = mc.mep(mc.kc_co_dau(TF) - 2.5)
        phu = mc.mep(X - x_phu, 1.2) * dat_a * TF_no * (X >= (kb["phuCat"][0] - 30) * K)
        khoi.append({**kb, "T": T, "F": F, "TF": TF, "sau": sau, "di": di, "phu": phu,
                     "T_a": mc.mep(mc.kc_co_dau(T)), "F_a": mc.mep(mc.kc_co_dau(F)), "TF_a": mc.mep(mc.kc_co_dau(TF))})
    TF_tat = np.zeros((PH, PW), bool)
    TF_a_tat = np.zeros((PH, PW), np.float32)
    T_a_tat = np.zeros((PH, PW), np.float32)
    for kb in khoi:
        TF_tat |= kb["TF"]
        TF_a_tat = np.maximum(TF_a_tat, kb["TF_a"] * (1 - kb["phu"]))
        T_a_tat = np.maximum(T_a_tat, kb["T_a"])

    # ---------- nước ----------
    nong = doc_van("nuoc-nong", PW, PH)
    sau_v = doc_van("nuoc-sau", PW, PH)
    sau_m = mc.da_giac(PH, PW, D["sau"], K).astype(np.float32)
    sau_m = cv2.GaussianBlur(sau_m, (0, 0), 70 * K)
    t = np.clip(np.maximum(smooth(8, 150, kc_nuoc) * 0.55, smooth(0.15, 0.85, sau_m)), 0, 1)[..., None]
    nuoc = nong * (1 - t) + sau_v * t
    day_a = 0.42 * (1 - smooth(0, 34, kc_nuoc))
    nuoc = mc.tron(nuoc, doc_van("cat-uot", PW, PH) * np.array([0.92, 1.02, 1.0], np.float32), day_a)
    nuoc = bien_doi_thap(nuoc, 21, 0.04)
    # rạn san hô: decal dưới nước, nhuộm màu nước, trong vùng ranSanHo
    ran = cat_sheet("decal-ran-san-ho", (4, 3), [["san-ho"] * 4, ["san-ho"] * 4, ["co-bien", "co-bien", "da-day", "so-tai-tuong"]],
                    {"san-ho": 26, "co-bien": 22, "da-day": 18, "so-tai-tuong": 16})
    vung_ran = np.zeros((PH, PW), bool)
    for p in D["ranSanHo"]:
        vung_ran |= mc.da_giac(PH, PW, p, K)
    vung_ran &= (dat_a < 0.01) & ~ndi.binary_dilation(TF_tat, iterations=12 * K)
    ds_ran = [x for v in ran.values() for x in v]
    for (x, y) in poisson(vung_ran, 40, 28 * K, rng):
        a = ds_ran[rng.integers(len(ds_ran))].copy()
        # chìm dưới nước: nhuộm nửa màu nước, nhoè nhẹ 0,6 px (khúc xạ), trong 60%
        a[..., :3] = a[..., :3] * 0.5 + nuoc[y, x] * 0.5
        a = cv2.GaussianBlur(a, (0, 0), 0.6)
        dan_rgba(nuoc, a, x - a.shape[1] // 2, y - a.shape[0] // 2, 0.6)

    # ---------- đất ----------
    cat = bien_doi_thap(doc_van("cat-kho", PW, PH), 22)
    uot = bien_doi_thap(doc_van("cat-uot", PW, PH), 23)
    co = bien_doi_thap(doc_van("co", PW, PH), 24, 0.06)
    duong = bien_doi_thap(doc_van("duong", PW, PH), 25, 0.04)
    dat_img = mc.tron(cat, uot, uot_a)
    vet = np.clip(1 - np.abs(kc_dat * K - gioi_uot) / 1.6, 0, 1) * 0.35
    dat_img = dat_img * (1 - vet[..., None] * 0.25)
    bong_co = mc.mep(sd_co - 3 * K) * (1 - co_a)
    dat_img = dat_img * (1 - 0.18 * bong_co[..., None])
    dat_img = mc.tron(dat_img, co, co_a)
    dat_img = mc.tron(dat_img, co * 0.72, np.clip(1 - np.abs(sd_co) / 1.4, 0, 1) * dat_a * 0.8)
    dat_img = mc.tron(dat_img, co * np.array([0.78, 0.84, 0.80], np.float32), cay_a)  # nền rừng phi lao sẫm hơn
    # đường dạo: đá lát, viền sẫm một bậc ở mép, bóng mảnh ra ngoài
    dat_img = dat_img * (1 - 0.16 * (mc.mep(sd_duong - 2.5 * K) * (1 - duong_a))[..., None])
    dat_img = mc.tron(dat_img, duong, duong_a)
    dat_img = mc.tron(dat_img, duong * 0.78, np.clip(1 - np.abs(sd_duong + 1.2) / 1.2, 0, 1) * duong_a)
    for q in D.get("quangTruong", []):  # vòng đá sẫm trang trí trong quảng trường
        r = np.sqrt((X - q["tam"][0] * K) ** 2 + (Y - q["tam"][1] * K) ** 2) / K
        vong = np.clip(1 - np.abs(r - (q["r"] - 24)) / 3.0, 0, 1) + np.clip(1 - np.abs(r - 40) / 3.0, 0, 1)
        dat_img = mc.tron(dat_img, duong * 0.8, np.clip(vong, 0, 1) * duong_a)
        del r
    img = mc.tron(nuoc, dat_img, dat_a)

    # ---------- mép nước tĩnh ----------
    sang = (1 - smooth(0, 10, kc_nuoc)) * (1 - dat_a)
    img = mc.tron(img, np.clip(img * 1.12 + 0.04, 0, 1), sang * 0.6)
    bot_tinh = mc.mep((kc_nuoc - (1.2 + mc.nhieu(PH, PW, 18, 31, 3) * 2.2)) * K, 0.9) * (1 - dat_a)
    img = mc.tron(img, MAU_BOT, bot_tinh * 0.9)

    # ---------- decal trên đất ----------
    dc = cat_sheet("decal-bai-bien", (4, 4), [["vo-so"] * 4, ["sao-bien", "sao-bien", "nhum", "dong-xu-bien"], ["rong"] * 4,
                                             ["da-cuoi", "da-cuoi", "hoa-muong", "reu"]],
                   {"vo-so": 7, "sao-bien": 11, "nhum": 7, "dong-xu-bien": 8, "rong": 18, "da-cuoi": 13, "hoa-muong": 20, "reu": 16})
    cam = (duong_a > 0.01) | (TF_a_tat > 0.01) | (cay_a > 0.5)
    for p in D.get("loiTrong", []):
        cam |= mc.da_giac(PH, PW, p, K)
    vung = {"catKho": (dat_a > 0.99) & (uot_a < 0.01) & (co_a < 0.01) & ~cam,
            "catUot": (dat_a > 0.99) & (uot_a > 0.9) & (co_a < 0.01) & ~cam,
            "co": (co_a > 0.99) & (cay_a < 0.3) & (duong_a < 0.01)}
    for ten_vung, ds in D["decal"].items():
        if ten_vung == "da":
            continue
        for loai, so in ds.items():
            if loai == "chan":
                for _ in range(max(1, so // 6)):
                    dau_chan(img, vung[ten_vung], 6, rng)
                continue
            for (x, y) in poisson(vung[ten_vung], so, 30 * K, rng):
                a = dc[loai][rng.integers(len(dc[loai]))]
                if rng.random() < 0.5:
                    a = a[:, ::-1]
                if loai in ("vo-so", "sao-bien", "da-cuoi"):
                    a = np.rot90(a, rng.integers(4))
                dan_rgba(img, a, x - a.shape[1] // 2, y - a.shape[0] // 2)

    # ---------- vật: danh sách cuối (đặt tay + rải), bóng ----------
    cam_rai = ndi.binary_dilation(duong_a > 0.01, iterations=30 * K) | ndi.binary_dilation(TF_tat, iterations=10 * K) | (dat_a < 0.99)
    ds_vat = D["vat"] + rai_vat(D, cam_rai, rng, PH, PW)
    # đường chính cho xe: không hộp chặn nào nằm trên đường (kể cả mép)
    for vv in ds_vat:
        ch = muc[vv["id"]].get("chan")
        for b in ([] if not ch else ch if isinstance(ch[0], list) else [ch]):
            x0, x1 = (vv["x"] - b[2], vv["x"] - b[0]) if vv.get("lat") else (vv["x"] + b[0], vv["x"] + b[2])
            y0, y1 = vv["y"] + b[1], vv["y"] + b[3]
            if duong_o[max(0, int(y0)):int(y1) + 1, max(0, int(x0)):int(x1) + 1].any():
                print(f"  ! {vv['id']} ({vv['x']}, {vv['y']}) chặn đường")
    bong = np.zeros((PH, PW), np.float32)
    for vv in ds_vat:
        b = muc[vv["id"]].get("bong") or {}
        a, neo = anh_vat(vv["id"], vv.get("lat"))
        ox, oy = int(round(vv["x"] * K - neo[0])), int(round(vv["y"] * K - neo[1]))
        if b.get("kieu") == "chieu":
            dan_max(bong, chieu_bong(a, neo, b.get("dai", 0.6)) * 0.5, ox, oy)
        elif b.get("kieu") == "duoi":
            # nhà, quầy, ghế vẽ chính diện: dải bóng bo góc ngay dưới chân, rộng bằng phần đặc ở đáy hình, sâu `cao` ô
            al = a[..., 3] > 0.5
            ys_, xs_ = np.nonzero(al)
            day = ys_.max()
            o_ = xs_[ys_ >= day - max(3, 0.08 * (day - ys_.min()))]
            x0, x1 = ox + o_.min() + 2 * K, ox + o_.max() - 2 * K
            y0, y1 = int(vv["y"] * K - 3 * K), int(vv["y"] * K + b.get("cao", 8) * K)
            r = min(6 * K, (y1 - y0) / 2)
            qx0, qx1, qy0, qy1 = max(0, x0 - 4), min(PW, x1 + 4), max(0, y0 - 4), min(PH, y1 + 4)
            xx, yy = X[qy0:qy1, qx0:qx1], Y[qy0:qy1, qx0:qx1]
            dxr = np.maximum(np.maximum(x0 + r - xx, xx - (x1 - r)), 0)
            dyr = np.maximum(np.maximum(y0 + r - yy, yy - (y1 - r)), 0)
            sd = np.sqrt(dxr ** 2 + dyr ** 2) - r
            bong[qy0:qy1, qx0:qx1] = np.maximum(bong[qy0:qy1, qx0:qx1], mc.mep(sd, 1.2) * 0.45)
        elif b.get("kieu") == "elip":
            rx, ry = b["r"]
            cx, cy = (vv["x"] + b.get("dx", 0)) * K, vv["y"] * K
            x0, x1 = int(max(0, cx - rx * K - 4)), int(min(PW, cx + rx * K + 4))
            y0, y1 = int(max(0, cy - ry * K - 4)), int(min(PH, cy + ry * K + 4))
            e = np.sqrt(((X[y0:y1, x0:x1] - cx) / (rx * K)) ** 2 + ((Y[y0:y1, x0:x1] - cy) / (ry * K)) ** 2)
            bong[y0:y1, x0:x1] = np.maximum(bong[y0:y1, x0:x1], mc.mep((e - 1) * min(rx, ry) * K, 1.2) * (0.42 if b.get("noi") or muc[vv["id"]].get("noi") else 0.5))
    # bóng khối đổ xuống phải dưới
    bong_khoi = np.zeros((PH, PW), np.float32)
    dx, dy = 7 * K, 9 * K
    bong_khoi[dy:, dx:] = TF_a_tat[:-dy, :-dx]
    bong_d = np.maximum(bong_khoi * 0.55, bong) * (1 - TF_a_tat)
    img = img * (1 - bong_d[..., None] * (1 - MAU_BONG))

    # ---------- khối: mặt đứng, mặt trên, viền, cát phủ gốc ----------
    reu = dc.get("reu", [])
    for kb in khoi:
        mat = doc_van(kb["mat"], PW, PH) * kb.get("toiMat", 1.0)
        mat = mat * (0.92 - 0.22 * kb["sau"][..., None])
        if kb["tren"] == "go":
            # bến gỗ: cột cọc sáng hơn mỗi `cot` ô trên mặt đứng
            cot = ((X / K) % kb["cot"] < 5).astype(np.float32)
            mat = mc.tron(mat, mat * 1.45, cot * 0.9)
        else:
            reu_m = (kb["sau"] > 0.72) * (mc.nhieu(PH, PW, 10, 41, 2) > 0.45)
            mat = mc.tron(mat, mc.hex_f("#4E7A4A"), reu_m.astype(np.float32) * 0.55)
        img = mc.tron(img, mat, kb["F_a"] * (1 - kb["T_a"]))
        tr = bien_doi_thap(doc_van(kb["tren"], PW, PH), 42, 0.05)
        gan_mep = cv2.distanceTransform(kb["T"].astype(np.uint8), cv2.DIST_L2, 5)
        tr = tr * (1 + 0.10 * np.clip(1 - gan_mep / (3 * K), 0, 1)[..., None])
        if kb["tren"] != "go" and reu:
            for (x, y) in poisson(kb["T_a"] > 0.99, int(kb["T"].sum() / (K * K) / 2200), 50 * K, rng):
                a = reu[rng.integers(len(reu))].copy()
                a[..., 3] *= 0.65
                dan_rgba(tr, a, x - a.shape[1] // 2, y - a.shape[0] // 2)
        tr = tr * (1 - (bong * kb["T_a"])[..., None] * (1 - MAU_BONG))
        img = mc.tron(img, tr, kb["T_a"])
        img = to_vien(img, kb["TF"], 1.5)
        net_go = np.clip(1 - np.abs(mc.kc_co_dau(kb["T"])) / 1.1, 0, 1) * ndi.binary_dilation(kb["F"], iterations=2) * kb["T_a"]
        img = mc.tron(img, VIEN, net_go * 0.85)
        phu_m = kb["phu"] > 0.5
        if phu_m.any():  # bóng mảnh trên đá ngay ngoài mép cát phủ
            bong_phu = mc.mep(mc.kc_co_dau(phu_m) - 3 * K, 1.2) * kb["TF_a"] * (1 - kb["phu"]) * dat_a
            img = img * (1 - 0.22 * bong_phu[..., None])
        img = mc.tron(img, dat_img, kb["phu"])

    # ---------- nước động ----------
    nuoc_ra = dong_nuoc(D, kc_nuoc, dat_a, TF_tat, ds_vat, muc, PW, PH)

    # ---------- va chạm, nước ----------
    o = lambda m, t=0.5: cv2.resize(np.asarray(m, np.float32), (W, H), interpolation=cv2.INTER_AREA) >= t  # noqa: E731
    o_dat = o(dat_a)
    di = o_dat & ~o(cay_a) | (o_dat & o(duong_a))
    cung = np.zeros((H, W), bool)   # khối không đi được (mặt đứng, mặt đá ngoài phần đi được)
    for kb in khoi:
        phu_o = o(kb["phu"])
        di |= o(kb["di"]) | (o(kb["T"]) & phu_o)
        cung |= (o(kb["F"], 0.3) | (o(kb["T"]) & ~o(kb["di"]))) & ~phu_o
    di &= ~cung
    le = D["camDi"]["le"]
    khung = np.zeros_like(di)
    khung[le:H - le, :W - le] = True
    di &= khung
    for c in D["cong"]:  # lối ra cổng chạm tới mép map
        x, y, w, h = c["vung"]
        di[y:y + h, x:x + w] |= o_dat[y:y + h, x:x + w]
    # nước gồm cả ô dưới mặt đứng của khối (vách kè, sân, bến nhìn 3/4 che mặt nước ở chân): đứng mép trên vẫn trong 30 ô câu
    nuoc_o = ~o_dat & ~np.any([o(kb["T"]) for kb in khoi], axis=0)
    loai_o = np.full((H, W), -1, np.int16)
    ds_loai = [D["nuocMacDinh"]] + [v["loai"] for v in D["nuocVung"]]
    loai_o[nuoc_o] = 0
    for i, v in reversed(list(enumerate(D["nuocVung"]))):  # vùng đầu danh sách ưu tiên
        m = mc.da_giac(H, W, v["poly"]) & nuoc_o
        loai_o[m] = i + 1
    ds_nuoc = []
    for li, loai in enumerate(ds_loai):
        m = loai_o == li
        if not m.any():
            continue
        for p, _ in da_giac_tu_ras(m, lo=False):
            ds_nuoc.append({"loai": loai, "poly": p})
    di_duoc = [{"ngoai": p, "lo": lo} for p, lo in da_giac_tu_ras(di)]

    # ---------- mảnh nền ----------
    (THU / "nen").mkdir(parents=True, exist_ok=True)
    for f in (THU / "nen").glob("*.webp"):
        f.unlink()
    nen = []
    for r in range(0, PH, MANH):
        for c in range(0, PW, MANH):
            m = img[r:r + MANH, c:c + MANH]
            ten = f"nen/nen-{c // MANH}-{r // MANH}.webp"
            mc.ghi(THU / ten, m, CHAT_NEN)
            nen.append({"file": ten, "x": c // K, "y": r // K, "w": m.shape[1] // K, "h": m.shape[0] // K})

    # ---------- JSON ----------
    dung = sorted({v["id"] for v in ds_vat})
    vat_json = {i: {kk: vv for kk, vv in muc[i].items() if kk != "bong"} for i in dung}
    (THU / "vat.json").write_text(json.dumps(vat_json, ensure_ascii=False, indent=1), encoding="utf-8")
    out = {
        "id": D["id"], "ten": D["ten"], "o": 16, "mem": {"k": K},
        "kichThuoc": {"w": W, "h": H}, "spawn": D["spawn"], "nen": nen, "taiNguyen": {"baoTruoc": 128},
        "vat": [{"id": v["id"], "x": v["x"], "y": v["y"], "lat": bool(v.get("lat")), **({"noi": True} if muc[v["id"]].get("noi") else {})} for v in ds_vat],
        "diDuoc": di_duoc, "nuoc": ds_nuoc, "npc": [], "conVat": [], "cong": D["cong"], "nuocMem": nuoc_ra,
    }
    (THU / "bai-bien.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # ---------- ảnh duyệt, soi ----------
    xem = img.copy()
    for vv in sorted(ds_vat, key=lambda q: q["y"]):
        a, neo = anh_vat(vv["id"], vv.get("lat"))
        dan_rgba(xem, a, int(round(vv["x"] * K - neo[0])), int(round(vv["y"] * K - neo[1])))
    SOI.mkdir(parents=True, exist_ok=True)
    mc.ghi(SOI / "nen-k2.png", xem)
    mc.ghi(THU / "xem" / "map-toan-canh.png", cv2.resize(xem, (W, H), interpolation=cv2.INTER_AREA))
    soi = cv2.resize(xem, (W, H), interpolation=cv2.INTER_AREA) * 0.55
    soi[di] = soi[di] * 0.6 + np.array([0.25, 0.6, 0.25]) * 0.4 + 0.08
    mau_loai = {"song-bo": (0.1, 0.4, 1.0), "ghenh-da": (0.6, 0.3, 0.1), "cau-cang": (0.1, 0.8, 0.3), "ran-san-ho": (0.9, 0.2, 0.6)}
    for q in ds_nuoc:
        cv2.polylines(soi, [np.array(q["poly"], np.int32)], True, mau_loai.get(q["loai"], (1, 1, 1)), 1)
    for c in D["cong"]:
        x, y, w, h = c["vung"]
        cv2.rectangle(soi, (x, y), (x + w, y + h), (0.7, 0.3, 0.9), 2)
    mc.ghi(SOI / "va-cham.png", soi)
    tong = sum((THU / x["file"]).stat().st_size for x in nen)
    print(f"nền {PW}x{PH} px, {len(nen)} mảnh, tải {tong / 2**20:.2f} MB, GPU {PW * PH * 4 / 2**20:.1f} MB; "
          f"vật {len(ds_vat)}; đi được {int(di.sum())} ô; nước {len(ds_nuoc)} đa giác")


# ---------- nước động ----------
def dong_nuoc(D, kc_nuoc, dat_a, TF, ds_vat, muc, PW, PH):
    """Lấp lánh lặp 512 px (gạch trắng ngắn bo tròn, sao lấp lánh) và dải bọt (bờ, chân khối) cắt mảnh 512 px, bỏ mảnh trống."""
    d = THU / "nuoc"
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("*.webp"):
        f.unlink()
    rng = np.random.default_rng(5)
    N, ss = 512, 4
    can = np.zeros((N * ss, N * ss), np.uint8)
    for _ in range(46):
        x, y = rng.uniform(0, N), rng.uniform(0, N)
        dai, day = rng.uniform(6, 15), rng.uniform(2.2, 3.2)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                cv2.line(can, (int((x + ox - dai / 2) * ss), int((y + oy) * ss)), (int((x + ox + dai / 2) * ss), int((y + oy) * ss)),
                         255, int(day * ss), cv2.LINE_AA)
    for _ in range(14):
        x, y, r = rng.uniform(0, N), rng.uniform(0, N), rng.uniform(3, 5)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                c = (int((x + ox) * ss), int((y + oy) * ss))
                cv2.line(can, (c[0] - int(r * ss), c[1]), (c[0] + int(r * ss), c[1]), 255, int(1.6 * ss), cv2.LINE_AA)
                cv2.line(can, (c[0], c[1] - int(r * ss)), (c[0], c[1] + int(r * ss)), 255, int(1.6 * ss), cv2.LINE_AA)
    al = cv2.resize(can.astype(np.float32) / 255, (N, N), interpolation=cv2.INTER_AREA)
    mc.ghi(d / "lap-lanh.webp", np.dstack([np.broadcast_to(MAU_BOT, (N, N, 3)), al]).astype(np.float32))

    nuoc = (1 - dat_a) * (~TF)
    kc_da = cv2.distanceTransform((~TF).astype(np.uint8), cv2.DIST_L2, 5) / K
    bot = []
    for i, (ten, kc, rong, seed) in enumerate([("bo-0", kc_nuoc, 11, 51), ("bo-1", kc_nuoc, 15, 52),
                                               ("da-0", kc_da, 9, 53)]):
        n = mc.nhieu(PH, PW, 16, seed, 3)
        nguong = 0.40 + 0.45 * np.clip(kc / rong, 0, 1)   # càng xa bờ càng thưa
        a = mc.mep((nguong - n) * 60, 0.9) * (kc < rong) * nuoc
        a = np.maximum(a, mc.mep((kc - 1.4) * K, 0.8) * nuoc * (kc < 3))
        if ten.startswith("bo"):
            a *= mc.mep(-(kc_da - 4) * K, 1)  # bọt bờ không tràn lên chân khối
        bo = ten.startswith("bo")
        for r in range(0, PH, MANH_BOT):
            for c in range(0, PW, MANH_BOT):
                m = a[r:r + MANH_BOT, c:c + MANH_BOT]
                if m.max() < 0.05:
                    continue
                f = f"nuoc/bot-{ten}-{c // MANH_BOT}-{r // MANH_BOT}.webp"
                mc.ghi(THU / f, np.dstack([np.broadcast_to(MAU_BOT, m.shape + (3,)), m]).astype(np.float32))
                bot.append({"file": f, "x": c // K, "y": r // K, "w": m.shape[1] // K, "h": m.shape[0] // K,
                            "dich": [4, 0] if bo else [0, 0], "chuKy": 4.6 if bo else 3.2, "pha": 0.5 * (i % 2)})
    # gợn quanh vật nổi: tâm ở neo, cỡ theo bề ngang vật
    gon = [[v["x"], v["y"] + 3, round(muc[v["id"]]["khung"][0][2] / K / 110, 2)] for v in ds_vat if muc[v["id"]].get("noi")]
    return {"lapLanh": {"file": "nuoc/lap-lanh.webp", "co": N // K, "alpha": 0.55, "toc": [3.0, 1.2]}, "bot": bot, "gon": gon + D.get("gon", [])}


if __name__ == "__main__":
    main()
