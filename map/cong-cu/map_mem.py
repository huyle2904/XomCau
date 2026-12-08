"""Hàm dùng chung cho script dựng map mềm nét (map/cong-cu/dung_bai_bien.py, dung_lang.py): hằng số lưới ảnh, đường cong,
hình khối, đa giác từ raster, bóng chiếu, dán ảnh, rải Poisson, dấu chân. Toạ độ: px ảnh (k = K px mỗi ô) trừ khi ghi ô.
"""
import cv2
import numpy as np

import mem_chung as mc

K = 2              # px ảnh mỗi ô
MANH = 512         # cạnh mảnh nền (px ảnh), game nạp dần theo camera
MANH_BOT = 256     # cạnh mảnh dải bọt
CHAT_NEN = 92      # webp có mất của mảnh nền
MAU_BOT = mc.hex_f("#F6F2E8")
MAU_BONG = np.array([0.60, 0.62, 0.76], np.float32)  # nhân màu khi bóng đặc (ấm, không xám đen)
VIEN = np.array(mc.VIEN, np.float32) / 255


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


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


def hinh_mask(ds, PH, PW):
    """Mặt nạ bool hợp các hình (ô): poly, rect (bo góc `bo`), elip [cx, cy, rx, ry], duong (điểm, `rong`, `vong`: nét tròn đầu)."""
    m = np.zeros((PH, PW), bool)
    for h in ds:
        if "elip" in h:
            cx, cy, rx, ry = h["elip"]
            e = np.zeros((PH, PW), np.uint8)
            cv2.ellipse(e, (int(cx * K), int(cy * K)), (int(rx * K), int(ry * K)), 0, 0, 360, 1, -1)
            m |= e > 0
        elif "duong" in h:
            e = np.zeros((PH, PW), np.uint8)
            p = np.round(duong_cong(h["duong"], h.get("vong", False)) * K).astype(np.int32)
            cv2.polylines(e, [p], bool(h.get("vong")), 1, int(h["rong"] * K), cv2.LINE_8)
            for q in (p[0], p[-1]):
                cv2.circle(e, (int(q[0]), int(q[1])), int(h["rong"] * K / 2), 1, -1)
            m |= e > 0
        else:
            m |= hinh_khoi(h, PH, PW)
    return m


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
