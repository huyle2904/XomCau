"""Dựng bản mềm thử của Phố Cầu Son: nền từ ảnh duyệt mềm phóng x2 và lớp che cắt từ chính ảnh đó.

Nguồn: map/pho-cau-son/nguon/pho-cau-son-duyet.webp (1659x948 px, 1 px = 1 ô, cùng toạ độ pho-cau-son.json).
Ra: map/pho-cau-son/nen-mem/ (ghi đè tại chỗ, mem.json thay cuối cùng, file thừa xoá sau): nen-<cột>-<hàng>.webp, che.webp, mem.json.
Ảnh soi (ngoài repo): <TEMP>/xomcau-mem/che-pho.png.
Chạy: python map/cong-cu/dung_pho_mem.py
"""
import json
import os
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import MAP

THU_MUC = MAP / "pho-cau-son"
NGUON = THU_MUC / "nguon" / "pho-cau-son-duyet.webp"
RA = THU_MUC / "nen-mem"
SOI = Path(tempfile.gettempdir()) / "xomcau-mem" / "che-pho.png"
TI_LE = 2          # px ảnh mỗi ô
MANH = 1024        # cạnh mảnh nền tối đa, px ảnh (512 ô)
DEM = 2            # px trong suốt quanh mỗi khung atlas
RONG_ATLAS = 2048

# Màu cỏ (RGB) để gieo nền cho cây: mảng cỏ trơn lọt giữa cành liễu, quanh gốc.
MAU_CO = [(120, 198, 40), (82, 180, 40), (100, 190, 40), (140, 205, 60)]

# Vật lớn và cây: (id, hộp [x0, y0, x1, y1] ô, neo y ô, tuỳ chọn).
# fg: hộp chắc chắn thuộc vật (thân cây, cột, bánh xe); bg: hộp chắc chắn là nền hoặc vật khác.
# band: từ y này trở xuống, điểm gần màu nền quanh vật (cỏ, gạch, đá) bị bỏ (khe giữa cành, quanh gốc).
VAT = [
    ("thap-co", (438, 440, 532, 594), 590, {"fg": [(455, 470, 515, 560)]}),
    ("xe-banh-mi", (946, 598, 1002, 656), 654, {}),
    ("xe-khach", (1416, 568, 1659, 650), 648, {
        "fg": [(1466, 630, 1480, 646), (1589, 630, 1603, 646), (1425, 590, 1600, 628), (1458, 573, 1530, 582)],
        "bg": [(1606, 636, 1659, 652), (1416, 644, 1464, 652), (1482, 644, 1587, 652)]}),
    ("nha-cho-xe-buyt", (4, 189, 110, 250), 247, {
        "fg": [(8, 191, 105, 202), (11, 203, 17, 246), (93, 203, 99, 246), (20, 205, 90, 225)]}),
    ("mai-che-bai-xe", (1488, 380, 1634, 450), 447, {
        "fg": [(1494, 405, 1499, 445), (1557, 405, 1561, 445), (1617, 405, 1622, 445), (1500, 385, 1625, 405)]}),
    ("nha-ben-tau", (259, 802, 367, 863), 861, {
        "fg": [(262, 808, 362, 822), (285, 826, 338, 845), (286, 846, 338, 858), (268, 825, 278, 858), (346, 825, 356, 858)]}),
    ("xe-may-bai", (1415, 693, 1512, 734), 731, {
        "fg": [(1418, 708, 1505, 722), (1421, 722, 1437, 729), (1450, 722, 1468, 729), (1489, 722, 1505, 729)]}),
    ("cay-liu-1", (100, 317, 191, 407), 404, {"cay": True, "fg": [(137, 380, 146, 400)]}),
    ("cay-liu-2", (645, 310, 735, 402), 399, {"cay": True, "fg": [(685, 375, 695, 396)]}),
    ("cay-liu-3", (120, 638, 217, 754), 750, {"cay": True, "fg": [(163, 720, 177, 745)]}),
    ("cay-liu-4", (285, 665, 383, 774), 771, {"cay": True, "fg": [(325, 740, 340, 766)]}),
    ("cay-liu-5", (630, 660, 727, 762), 759, {"cay": True, "fg": [(672, 730, 688, 755)]}),
    ("cay-liu-trai-1", (0, 516, 97, 626), 622, {"cay": True, "fg": [(33, 598, 50, 617)]}),
    ("cay-liu-trai-2", (0, 713, 77, 827), 822, {"cay": True, "fg": [(31, 785, 41, 818)], "bg": [(62, 798, 78, 830)]}),
    ("cay-trai-1", (0, 303, 91, 434), 431, {"cay": True, "fg": [(10, 395, 26, 428)]}),
    ("cay-bon-1", (1170, 309, 1257, 407), 405, {"cay": True, "fg": [(1211, 365, 1219, 392), (1200, 392, 1226, 402)]}),
    ("cay-bon-2", (1270, 332, 1407, 460), 457, {"cay": True, "fg": [(1331, 435, 1341, 455)]}),
    ("cay-phai-1", (1595, 240, 1659, 333), 331, {"cay": True, "fg": [(1634, 300, 1642, 322), (1626, 322, 1655, 329)]}),
    ("cay-phai-2", (1590, 323, 1659, 425), 421, {
        "cay": True, "fg": [(1634, 385, 1642, 408), (1626, 408, 1655, 419)], "bg": [(1585, 380, 1632, 412)]}),
    ("cay-phai-3", (1572, 628, 1659, 826), 822, {
        "cay": True, "fg": [(1632, 790, 1646, 818)],
        "bg": [(1572, 800, 1630, 830), (1648, 805, 1659, 830), (1565, 688, 1596, 716)]}),
]

# Đèn đôi: (id, x cột, y đỉnh hộp, neo, tâm kính hai đầu đèn). Đèn đơn: (id, x cột, y đỉnh hộp, neo).
DEN_DOI = [
    ("den-pho-doi-1", 134, 272, 362, [(117, 299), (146, 299)]),
    ("den-pho-doi-2", 408, 272, 363, [(390, 298), (421, 298)]),
    ("den-pho-doi-3", 695, 272, 364, [(677, 299), (706, 299)]),
    ("den-pho-doi-4", 984, 272, 364, [(967, 298), (997, 299)]),
    ("den-pho-doi-5", 1263, 272, 364, [(1246, 298), (1275, 298)]),
    ("den-pho-doi-6", 1581, 273, 364, [(1564, 299), (1593, 299)]),
    ("den-pho-doi-7", 1350, 640, 736, [(1332, 667), (1365, 667)]),
]
DEN = [
    ("den-pho-1", 207, 355, 432), ("den-pho-2", 72, 438, 515), ("den-pho-3", 832, 367, 448),
    ("den-pho-4", 964, 493, 568), ("den-pho-5", 1269, 493, 568), ("den-pho-6", 1397, 492, 568),
    ("den-pho-7", 1417, 357, 434), ("den-pho-8", 117, 623, 701), ("den-pho-9", 119, 743, 817),
    ("den-pho-10", 470, 682, 757), ("den-pho-11", 799, 600, 678), ("den-pho-12", 566, 743, 815),
    ("den-pho-13", 923, 733, 815), ("den-pho-14", 1390, 733, 815), ("den-pho-15", 1551, 739, 815),
]
# Sửa riêng. "duoi": đèn đôi đứng sau liễu chỉ lấy phần trên tán, hộp và cột dừng ở y này.
# Đèn trước tán xanh hoặc cây cần gợi ý thêm đầu đèn, tay đèn.
SUA = {
    "den-pho-doi-1": {"duoi": 318},
    "den-pho-doi-3": {"duoi": 312, "bg": [(670, 309, 690, 316)]},
    "den-pho-doi-6": {"fg": [(1588, 286, 1597, 294), (1583, 284, 1590, 289)]},
    "den-pho-2": {"fg": [(69, 444, 75, 460)]},
    "den-pho-9": {"fg": [(116, 749, 122, 765)]},
}


def danh_sach_vat():
    """Trả mọi lớp che dạng (id, hộp, neo, tuỳ chọn); gợi ý đèn suy từ vị trí cột."""
    ds = [(i, h, n, dict(t)) for i, h, n, t in VAT]
    den = [(i, cx, y0, n, dau, 23, 25) for i, cx, y0, n, dau in DEN_DOI] + [(i, cx, y0, n, [], 10, 12) for i, cx, y0, n in DEN]
    for i, cx, y0, n, dau, trai, phai in den:
        s = SUA.get(i, {})
        if "duoi" in s:
            day = s["duoi"]
            fg, loi = [(cx - 1, y0 + 28, cx + 1, day)], (cx - 3, y0 + 18, cx + 3, day)
        else:
            day, tren = n + 2, y0 + int((n - y0) * 0.35)
            fg, loi = [(cx - 1, tren, cx + 1, n - 2), (cx - 2, n - 7, cx + 2, n - 1)], (cx - 3, tren, cx + 3, n)
        fg += [(x - 2, y - 3, x + 2, y + 3) for x, y in dau] or [(cx - 1, y0 + 15, cx + 1, y0 + 21)]
        t = {"fg": fg + s.get("fg", []), "bg": s.get("bg", []), "loi": loi}
        ds.append((i, (cx - trai, y0, cx + phai, day), n, t))
    return ds


class Anh:
    def __init__(self, goc):
        self.goc = goc
        h, w = goc.shape[:2]
        self.w, self.h = w, h
        self.to = np.array(Image.fromarray(goc).resize((w * TI_LE, h * TI_LE), Image.LANCZOS))
        self.lab = cv2.cvtColor(self.to, cv2.COLOR_RGB2LAB).astype(np.float32)
        g = sum(np.abs(cv2.Sobel(self.lab[..., k], cv2.CV_32F, 1, 0, ksize=3))
                + np.abs(cv2.Sobel(self.lab[..., k], cv2.CV_32F, 0, 1, ksize=3)) for k in range(3))
        self.doc = cv2.GaussianBlur(g, (0, 0), 1.0)
        self.co = cv2.cvtColor(np.array([MAU_CO], np.uint8), cv2.COLOR_RGB2LAB)[0].astype(np.float32)


def gan_nhat(lab, mau):
    return np.min(np.linalg.norm(lab[:, :, None, :] - mau[None, None], axis=3), axis=2)


def tach(anh, hop, neo, t, le=8):
    """Mặt nạ (x2) của một vật: GrabCut gieo bằng hộp, gợi ý, cỏ trơn; cây bỏ thêm khe nền ở dải dưới."""
    x0, y0, x1, y1 = hop
    X0, Y0 = max(0, x0 - le), max(0, y0 - le)
    X1, Y1 = min(anh.w, x1 + le), min(anh.h, max(y1, neo + 2) + le)
    sl = (slice(Y0 * TI_LE, Y1 * TI_LE), slice(X0 * TI_LE, X1 * TI_LE))
    c, L, G = anh.to[sl], anh.lab[sl], anh.doc[sl]
    h, w = c.shape[:2]

    def o(x, y):
        return max(0, (x - X0) * TI_LE), max(0, (y - Y0) * TI_LE)

    def phu(r, m, v):
        a, b = o(r[0], r[1])
        cc, dd = o(r[2], r[3])
        m[b:dd, a:cc] = v

    m = np.full((h, w), cv2.GC_BGD, np.uint8)
    phu(hop, m, cv2.GC_PR_FGD)
    m[min(h, (neo - Y0) * TI_LE + 2):, :] = cv2.GC_BGD
    vong = m == cv2.GC_BGD
    cay = t.get("cay", False)
    if cay:
        tron = (gan_nhat(L, anh.co) < 16) & (G < 80)
        nh, n = ndi.label(tron)
        if n:
            co = ndi.sum(tron, nh, range(1, n + 1))
            m[np.isin(nh, 1 + np.nonzero(co >= 30)[0])] = cv2.GC_BGD
    chac = np.zeros((h, w), bool)
    for r in t.get("bg", []):
        phu(r, m, cv2.GC_BGD)
    for r in t.get("fg", []):
        phu(r, m, cv2.GC_FGD)
        phu(r, chac, True)
    cv2.setRNGSeed(0)
    mb, mf = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(cv2.cvtColor(c, cv2.COLOR_RGB2BGR), m, None, mb, mf, 6, cv2.GC_INIT_WITH_MASK)
    v = (m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)
    if cay:
        cao = neo - y0
        dai = neo - int(cao * (0.3 if t["id"].startswith("cay-liu") else 0.2))
        nen = L[vong].reshape(-1, 3)
        mau = [anh.co]
        if len(nen) > 40:
            cv2.setRNGSeed(0)
            _, _, tam = cv2.kmeans(nen, 4, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.5),
                                   2, cv2.KMEANS_PP_CENTERS)
            mau.append(tam)
        d = gan_nhat(L, np.concatenate(mau))
        duoi = np.zeros((h, w), bool)
        duoi[o(0, dai)[1]:, :] = True
        v &= ~(duoi & (d < 14) & ~chac)
        v = ndi.binary_opening(v, np.ones((2, 2))) | (v & chac)
    loi = t.get("loi") or (x0 + (x1 - x0) // 3, y0 + (y1 - y0) // 3, x1 - (x1 - x0) // 3, min(y1, neo))
    lm = np.zeros((h, w), bool)
    phu(loi, lm, True)
    nh, n = ndi.label(v)
    giu = np.unique(nh[(lm | chac) & v])
    v = np.isin(nh, giu[giu > 0])
    lo = ndi.binary_fill_holes(v) & ~v
    nh, n = ndi.label(lo)
    if n:
        v |= np.isin(nh, 1 + np.nonzero(ndi.sum(lo, nh, range(1, n + 1)) < 60)[0])
    full = np.zeros((anh.h * TI_LE, anh.w * TI_LE), bool)
    full[sl] = v
    return full


def ghi(duong, ghi_vao):
    """Ghi ra file tạm cạnh đích rồi thay một lần: game đang đọc thư mục không bao giờ thấy file dở."""
    tam = duong.with_name(duong.name + ".tam")
    ghi_vao(tam)
    os.replace(tam, duong)


def cat_nen(to):
    nen = []
    H, W = to.shape[:2]
    for r, y in enumerate(range(0, H, MANH)):
        for c, x in enumerate(range(0, W, MANH)):
            ten = f"nen-{c}-{r}.webp"
            manh = to[y:y + MANH, x:x + MANH]
            ghi(RA / ten, lambda p, m=manh: Image.fromarray(m).save(p, "WEBP", lossless=True, quality=100, method=6))
            nen.append({"file": ten, "x": x // TI_LE, "y": y // TI_LE,
                        "w": manh.shape[1] // TI_LE, "h": manh.shape[0] // TI_LE})
    # Ghép lại phải đúng từng px ảnh x2.
    ghep = np.zeros_like(to)
    for m in nen:
        a = np.array(Image.open(RA / m["file"]).convert("RGB"))
        ghep[m["y"] * TI_LE:m["y"] * TI_LE + a.shape[0], m["x"] * TI_LE:m["x"] * TI_LE + a.shape[1]] = a
    assert np.array_equal(ghep, to), "mảnh nền ghép lại lệch ảnh x2"
    return nen


def xep(khung):
    """Xếp kệ theo chiều cao giảm dần; trả vị trí (x, y) từng khung và cỡ atlas."""
    thu_tu = sorted(range(len(khung)), key=lambda i: (-khung[i][1], i))
    vi_tri, x, y, cao_ke, rong = {}, DEM, DEM, 0, 0
    for i in thu_tu:
        w, h = khung[i]
        if x + w + DEM > RONG_ATLAS:
            x, y, cao_ke = DEM, y + cao_ke + DEM, 0
        vi_tri[i] = (x, y)
        x += w + DEM
        cao_ke = max(cao_ke, h)
        rong = max(rong, x)
    return vi_tri, rong, y + cao_ke + DEM


def main():
    goc = np.array(Image.open(NGUON).convert("RGB"))
    anh = Anh(goc)
    RA.mkdir(parents=True, exist_ok=True)
    nen = cat_nen(anh.to)

    ds = danh_sach_vat()
    mat = {}
    for i, hop, neo, t in ds:
        t["id"] = i
        mat[i] = tach(anh, hop, neo, t)
    # Điểm hai vật cùng nhận thuộc vật đứng trước (neo lớn hơn).
    da_lay = np.zeros_like(next(iter(mat.values())))
    for i, hop, neo, t in sorted(ds, key=lambda v: (-v[2], v[0])):
        mat[i] &= ~da_lay
        da_lay |= mat[i]

    khung, lop = [], []
    for i, hop, neo, t in ds:
        m = mat[i]
        ys, xs = np.nonzero(m)
        x0, y0 = xs.min() // TI_LE, ys.min() // TI_LE
        x1, y1 = xs.max() // TI_LE + 1, ys.max() // TI_LE + 1
        sl = (slice(y0 * TI_LE, y1 * TI_LE), slice(x0 * TI_LE, x1 * TI_LE))
        mm = m[sl].astype(np.float32)
        # Mép mềm vào trong 1-2 px: không lấn ra nền nên không có quầng màu đất.
        alpha = np.round(mm * cv2.GaussianBlur(mm, (0, 0), 0.7) * 255).astype(np.uint8)
        rgba = np.zeros(mm.shape + (4,), np.uint8)
        rgba[..., :3] = anh.to[sl]
        rgba[..., 3] = alpha
        rgba[alpha == 0] = 0
        khung.append((rgba.shape[1], rgba.shape[0]))
        lop.append((i, x0, y0, x1 - x0, y1 - y0, neo, rgba))
    vi_tri, W, H = xep(khung)
    atlas = np.zeros((H, W, 4), np.uint8)
    che = []
    for k, (i, x, y, w, h, neo, rgba) in enumerate(lop):
        ax, ay = vi_tri[k]
        atlas[ay:ay + rgba.shape[0], ax:ax + rgba.shape[1]] = rgba
        che.append({"id": i, "file": "che.webp", "khung": [ax, ay, rgba.shape[1], rgba.shape[0]],
                    "x": int(x), "y": int(y), "w": int(w), "h": int(h), "neo": int(neo), "mo": True})
    ghi(RA / "che.webp", lambda p: Image.fromarray(atlas, "RGBA").save(p, "WEBP", lossless=True, quality=100, method=6, exact=False))
    noi_dung = json.dumps({"tiLe": TI_LE, "nen": nen, "che": che}, ensure_ascii=False, indent=1) + "\n"
    ghi(RA / "mem.json", lambda p: p.write_text(noi_dung, encoding="utf-8"))
    con = {"mem.json", "che.webp"} | {m["file"] for m in nen}
    for f in RA.iterdir():
        if f.name not in con:
            f.unlink()

    # Ảnh soi x1: mặt nạ tô màu nửa trong, vạch neo đỏ.
    soi = Image.fromarray(goc).convert("RGBA")
    phu = Image.new("RGBA", soi.size, (0, 0, 0, 0))
    bang = [(255, 0, 255), (0, 220, 255), (255, 140, 0), (120, 80, 255), (0, 255, 120), (255, 60, 60)]
    for k, (i, x, y, w, h, neo, rgba) in enumerate(lop):
        a = rgba[..., 3].reshape(h, TI_LE, w, TI_LE).mean(axis=(1, 3))
        lop_mau = np.zeros((h, w, 4), np.uint8)
        lop_mau[..., :3] = bang[k % len(bang)]
        lop_mau[..., 3] = (a * 0.5).astype(np.uint8)
        phu.alpha_composite(Image.fromarray(lop_mau, "RGBA"), (x, y))
    soi = Image.alpha_composite(soi, phu)
    ve = ImageDraw.Draw(soi)
    for i, x, y, w, h, neo, rgba in lop:
        ve.line([(x, neo), (x + w - 1, neo)], fill=(255, 0, 0, 255), width=1)
        ve.text((x + 1, y - 9), i.replace("den-pho-", "d").replace("cay-", "c-"), fill=(255, 255, 255, 255))
    SOI.parent.mkdir(parents=True, exist_ok=True)
    soi.convert("RGB").save(SOI)

    tong = sum(f.stat().st_size for f in RA.iterdir())
    print(f"{len(nen)} mảnh nền, {len(che)} lớp che, atlas {W}x{H} px, tổng {tong / 1e6:.2f} MB")
    for f in sorted(RA.iterdir()):
        print(f"  {f.name}: {f.stat().st_size / 1e3:.0f} KB")
    print(f"ảnh soi: {SOI}")


if __name__ == "__main__":
    main()
