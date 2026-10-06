"""Bản thử nhân vật mềm (?mem=1): rig ghép mảnh cũ (trước pixel B) rút còn 3 hướng vẽ, thêm bộ Luffy mềm.

Vào:
- Rig mềm cũ lấy thẳng từ git ở mốc REV (cha của commit pixel B 09b4d32): nhan-vat/anh/rig.json, than/, mat/, do/.
  Chỉ giữ 3 hướng xuong, trai, len (phải = lật trái lúc chạy) và các món trong DO_GIU (đồ mặc định, đồ NPC Phố, vài món
  cho người câu giả).
- nhan-vat/nguon/mem/luffy-3-huong.webp: GPT Image 2 vẽ lại người mặc định 3 hướng (ảnh tham chiếu `tham-chieu`) mặc bộ
  Luffy; nhan-vat/nguon/mem/luffy-non.webp: cùng ảnh đó chỉ giữ mũ rơm (nền trong suốt), để tách mũ.
Ra (xoá và ghi lại):
- nhan-vat/anh/mem/atlas-<n>.png + rig-mem.json: định dạng như rig.json cũ (xương, thứ tự, đồ theo ô và xương, mặt), trường
  `anh` là khoá khung trong `khung` ({khoá: [trang, x, y, w, h]}); `atlas` là danh sách trang.
Lệnh:
- python nhan-vat/cong-cu/dung_mem.py tham-chieu   -> %TEMP%/xomcau-mem/tham-chieu-3-huong.png (ảnh đưa GPT Image 2)
- python nhan-vat/cong-cu/dung_mem.py              -> dựng rig-mem.json, atlas, ảnh soát %TEMP%/xomcau-mem/luffy-manh.png
"""
from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import GOC, NHAN_VAT  # noqa: E402

REV = "09b4d32^"
HUONG = ("xuong", "trai", "len")
O_DO = ("toc", "ao", "quan", "dep", "non")
DO_GIU = {
    "toc": ["toc-ngan", "toc-duoi-ngua", "toc-bui", "toc-bui-bac", "toc-no-hong", "toc-ong-ba", "toc-mai-bang", "toc-xoan"],
    "ao": ["ao-ba-lo-trang", "ao-ba-lo-xanh", "ao-thun-tap-de", "ao-gile-cau", "ao-dai-xanh-ngoc", "vay-yem-hong", "ao-so-mi-trang",
           "ao-ba-ba-tim", "ao-ba-ba-nau", "ao-ba-ba-khan-ran", "ao-tap-trang", "ao-dong-phuc-xanh", "ao-so-mi-caro", "ao-thun-ca",
           "ao-so-mi-hoa-do", "ao-thun-xam", "do-nguoi-nhen"],
    "quan": ["quan-dui-xanh", "quan-dui-do", "quan-dui-kaki", "quan-dai-den", "quan-tay-xam", "quan-tap-trang", "quan-jean"],
    "dep": ["dep-lao-xanh", "dep-lao-do", "dep-lao-hong", "giay-da-den", "giay-vai-den", "giay-the-thao"],
    "non": ["non-la", "mu-luoi-trai-reu", "mu-luoi-trai-xanh", "mu-tai-beo", "mu-rom", "mu-nguoi-nhen"],
}
THU_TU_LOP = ("quan", "ao", "dep", "mat", "toc", "non")
RA = NHAN_VAT / "anh/mem"
NGUON = NHAN_VAT / "nguon/mem"
TAM = Path(os.environ.get("TEMP", "/tmp")) / "xomcau-mem"


def doc_git() -> tuple[dict, dict[str, Image.Image]]:
    """rig.json cũ và mọi ảnh mảnh (đường tính từ nhan-vat/anh/) ở mốc REV."""
    tar = subprocess.run(["git", "-C", str(GOC), "archive", REV, "nhan-vat/anh/rig.json", "nhan-vat/anh/than", "nhan-vat/anh/mat",
                          "nhan-vat/anh/do"], check=True, capture_output=True).stdout
    rig, anh = None, {}
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        for m in t.getmembers():
            if not m.isfile():
                continue
            ten = m.name[len("nhan-vat/anh/"):]
            du = t.extractfile(m).read()
            if ten == "rig.json":
                rig = json.loads(du)
            elif ten.endswith(".png"):
                anh[ten] = Image.open(io.BytesIO(du)).convert("RGBA")
    return rig, anh


def manh_cua(mon: dict):
    return [(k, p) for k, p in mon.items() if isinstance(p, dict) and "anh" in p]


def rut_gon(rig: dict) -> dict:
    """rig.json cũ chỉ còn 3 hướng và các món DO_GIU."""
    ra = {"tiLeAnh": rig["tiLeAnh"], "huong": {}, "macDinh": rig["macDinh"]}
    for hg in HUONG:
        h = rig["huong"][hg]
        ra["huong"][hg] = {k: h[k] for k in ("xuong", "thuTu", "tayCam", "banTay", "dinhDau", "mat")}
        ra["huong"][hg]["do"] = {o: {i: h["do"][o][i] for i in DO_GIU[o] if i in h["do"][o]} for o in O_DO}
    return ra


def cac_anh(rig: dict) -> set[str]:
    ds = set()
    for h in rig["huong"].values():
        ds.update(p["anh"] for p in h["xuong"].values() if "anh" in p)
        ds.update(p["anh"] for p in h["mat"].values())
        for o in O_DO:
            for mon in h["do"][o].values():
                ds.update(p["anh"] for _, p in manh_cua(mon))
    return ds


def ghep(rig: dict, anh: dict, hg: str, tp: dict, mat: str = "binh-thuong", k: float = 1.0):
    """Người đứng ghép từ mảnh (như NhanVat của game, chưa xoay khớp). Trả (ảnh RGBA, neo x, neo y), 1 px ảnh mảnh x k."""
    h = rig["huong"][hg]
    tl = rig["tiLeAnh"] / k
    W, H = int(330 * k), int(470 * k)
    ax, ay = W // 2, H - int(20 * k)
    cv = Image.new("RGBA", (W, H))
    mon = {o: tp.get(o) and h["do"][o].get(tp[o]) for o in O_DO}
    che = {c for o in O_DO for c in ((mon[o] or {}).get("che") or [])}
    an_nen = {x for o in O_DO for x in ((mon[o] or {}).get("anNen") or [])}

    def dan(p, mask=None):
        im = anh[p["anh"]]
        if k != 1:
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        x, y = round(ax + p["x"] / tl), round(ay + p["y"] / tl)
        if mask is not None:
            m = Image.new("L", cv.size)
            ImageDraw.Draw(m).polygon([(ax + px / tl, ay + py / tl) for px, py in mask], fill=255)
            lop = Image.new("RGBA", cv.size)
            lop.alpha_composite(im, (x, y))
            a = np.minimum(np.array(lop)[..., 3], np.array(m))
            arr = np.array(lop)
            arr[..., 3] = a
            cv.alpha_composite(Image.fromarray(arr))
        else:
            cv.alpha_composite(im, (x, y))

    chans = [t for t in h["thuTu"] if t.startswith("chan")]
    khac = [t for t in h["thuTu"] if not t.startswith("chan")]
    for ten in chans + khac:
        p = h["xuong"][ten]
        if "anh" in p and ten not in an_nen:
            dan(p)
        for o in THU_TU_LOP:
            if o == "mat":
                if ten == "dau" and "mat" not in che and h["mat"]:
                    dan(h["mat"].get(mat) or h["mat"]["binh-thuong"])
                continue
            if o in che or not mon[o] or ten not in mon[o]:
                continue
            m = None
            if o == "toc" and mon["non"] and "toc" not in che:
                m = mon["non"].get("tocHien")
            dan(mon[o][ten], m)
    return cv, ax, ay


def tham_chieu():
    """Người mặc định 3 hướng (xuong, trai, len) trên nền xanh cỏ phẳng, 1536x1024, phóng 2 lần: ảnh tham chiếu cho GPT Image 2."""
    rig, anh = doc_git()
    rig = rut_gon(rig)
    tp = rig["macDinh"]["nam"]
    cv = Image.new("RGBA", (1536, 1024), (119, 201, 71, 255))
    for i, hg in enumerate(HUONG):
        im, ax, ay = ghep(rig, anh, hg, tp, k=2.0)
        cv.alpha_composite(im, (256 + 512 * i - ax, 990 - ay))
    TAM.mkdir(parents=True, exist_ok=True)
    cv.convert("RGB").save(TAM / "tham-chieu-3-huong.png")
    print(TAM / "tham-chieu-3-huong.png")


# ---------- bộ Luffy: tách mảnh từ ảnh GPT Image 2 ----------
# Ảnh luffy-3-huong vẽ lại đúng ảnh tham chiếu (3 người, cột giữa x = 256 + 512 i, neo chân y = 990, phóng K_TC lần) nên chỉ lệch
# nhẹ: tìm tỉ lệ, dời cho thân dưới cổ khớp người mặc định, rồi đưa về độ phân giải mảnh (1 px ảnh mảnh = 1/tiLeAnh px thế giới).
K_TC = 2.0
NEO_TC = 990
LUFFY = {"ao": "ao-luffy", "quan": "quan-luffy", "dep": "dep-rom-vang", "non": "mu-rom-luffy"}
TOI_XA = 0.82  # tay xa, chân xa hướng trái: bản tối của tay, chân gần (như rig cũ)
KHUNG = (330, 470, 165, 450)  # khung mảnh: rộng, cao, neo x, neo y (px ảnh mảnh)


def tach_nen(im: Image.Image, nen=None, gan=38, xa=95) -> np.ndarray:
    """RGBA từ ảnh nền phẳng: alpha theo khoảng cách màu tới nền (màu góc ảnh), RGB mép loang màu trong ra (không viền nền)."""
    a = np.array(im.convert("RGB")).astype(np.float32)
    if nen is None:
        nen = np.median(np.concatenate([a[:8, :8].reshape(-1, 3), a[:8, -8:].reshape(-1, 3)]), 0)
    d = np.sqrt(((a - np.array(nen, np.float32)) ** 2).sum(-1))
    al = np.clip((d - gan) / (xa - gan), 0, 1)
    dac = al > 0.99
    _, (iy, ix) = ndimage.distance_transform_edt(~dac, return_indices=True)
    rgb = a[iy, ix]
    return np.dstack([rgb, al * 255]).astype(np.uint8)


def nhan_xuong(rig: dict, anh: dict, hg: str) -> tuple[np.ndarray, list[str]]:
    """Bản đồ nhãn xương (chỉ số + 1) của người mặc định trong KHUNG: xương vẽ sau cùng phủ điểm đó."""
    h = rig["huong"][hg]
    tp = rig["macDinh"]["nam"]
    tl = rig["tiLeAnh"]
    W, H, ax, ay = KHUNG
    ten = [t for t in h["thuTu"] if t.startswith("chan")] + [t for t in h["thuTu"] if not t.startswith("chan")]
    L = np.zeros((H, W), np.int16)
    for i, t in enumerate(ten):
        ps = [h["xuong"][t]] + [h["do"][o][tp[o]][t] for o in ("quan", "ao", "dep") if tp.get(o) and t in h["do"][o][tp[o]]]
        for p in ps:
            if "anh" not in p:
                continue
            m = np.array(anh[p["anh"]])[..., 3] > 40
            x, y = round(ax + p["x"] / tl), round(ay + p["y"] / tl)
            L[y:y + m.shape[0], x:x + m.shape[1]][m] = i + 1
    return L, ten


def khop_khung(G: np.ndarray, R: np.ndarray, cx: int) -> tuple[float, float, float]:
    """Tỉ lệ s và dời (dx, dy) để mặt nạ ảnh vẽ lại G khớp mặt nạ tham chiếu R ở thân dưới cổ (y 620..1000), cột quanh cx.
    Điểm tham chiếu (x, y) ứng với điểm vẽ lại (cx + dx + s (x - cx), NEO_TC + dy + s (y - NEO_TC))."""
    x0, x1, y0, y1 = cx - 256, cx + 256, 620, 1000
    r = R[y0:y1, max(0, x0):x1] > 128
    r = np.pad(r, ((0, 0), (max(0, -x0), 0)))
    G = np.pad(G, 30)
    cx, x0, x1, y0, y1 = cx + 30, x0 + 30, x1 + 30, y0 + 30, y1 + 30
    tot = (-1, 1.0, 0, 0)
    for s in np.arange(0.92, 1.081, 0.01):
        g = np.array(Image.fromarray(G).transform(G.shape[::-1], Image.AFFINE,
                                                  (s, 0, cx - s * cx, 0, s, NEO_TC + 30 - s * (NEO_TC + 30)), Image.NEAREST)) > 128
        for oy in range(-22, 23):
            for ox in range(-22, 23):
                gg = g[y0 + oy:y1 + oy, x0 + ox:x1 + ox]
                iou = (gg & r).sum() / max(1, (gg | r).sum())
                if iou > tot[0]:
                    tot = (iou, float(s), ox, oy)
    iou, s, ox, oy = tot
    print(f"  khớp cx={cx}: iou={iou:.3f} s={s:.2f} dời=({ox}, {oy})")
    return s, s * ox, s * oy


def ve_lai_ve_manh(A: np.ndarray, s: float, dx: int, dy: int, cx: int) -> np.ndarray:
    """RGBA ảnh vẽ lại (đã tách nền) -> KHUNG ở độ phân giải mảnh (px mảnh = K_TC px tham chiếu)."""
    W, H, ax, ay = KHUNG
    k = s * K_TC  # px ảnh vẽ lại cho mỗi px mảnh
    ox, oy = cx + dx, NEO_TC + dy  # điểm vẽ lại của neo chân
    pre = A.astype(np.float32)
    pre[..., :3] *= pre[..., 3:4] / 255
    lon = Image.fromarray(pre.astype(np.uint8)).transform((W * 4, H * 4), Image.AFFINE,
                                                          (k / 4, 0, ox - k * ax, 0, k / 4, oy - k * ay), Image.BICUBIC)
    nho = np.array(lon.resize((W, H), Image.LANCZOS)).astype(np.float32)
    a = nho[..., 3:4]
    rgb = np.where(a > 0, nho[..., :3] * 255 / np.maximum(a, 1), 0)
    return np.dstack([np.clip(rgb, 0, 255), a]).astype(np.uint8)


def la_quan(rgb: np.ndarray) -> np.ndarray:
    """Điểm vải quần jean xanh và gấu trắng."""
    r, g, b = [rgb[..., i].astype(int) for i in range(3)]
    return ((b > r + 25) & (b > g + 5)) | ((r > 200) & (g > 200) & (b > 200))


def chia_lop(M: np.ndarray, rgb: np.ndarray) -> np.ndarray:
    """Lớp quần trong vùng M (True = quần). Điểm viền (tối) theo lớp của điểm màu gần nhất."""
    q = la_quan(rgb) & M
    mau = M & (rgb.astype(int).sum(-1) >= 260)
    if not mau.any():
        return q
    _, (iy, ix) = ndimage.distance_transform_edt(~mau, return_indices=True)
    return M & q[iy, ix]


def cat_vua(lop: np.ndarray):
    ys, xs = np.nonzero(lop[..., 3])
    return ys.min(), ys.max() + 1, xs.min(), xs.max() + 1


def luffy(rig: dict, anh: dict) -> None:
    """Thêm 4 món Luffy (áo, quần, dép, mũ) vào rig (3 hướng) và ảnh mảnh của chúng vào `anh` (khoá luffy/...)."""
    Gim = Image.open(NGUON / "luffy-3-huong.webp")
    A = tach_nen(Gim)
    N = np.array(Image.open(NGUON / "luffy-non.webp").convert("RGBA"))  # chỉ mũ, nền trong suốt
    R = Image.new("RGBA", Gim.size)
    for i, hg in enumerate(HUONG):
        im, ax, ay = ghep(rig, anh, hg, rig["macDinh"]["nam"], k=K_TC)
        R.alpha_composite(im, (256 + 512 * i - ax, NEO_TC - ay))
    R = np.array(R)[..., 3]
    # mũ: dời ảnh chỉ-mũ cho khớp phần rơm, dải đỏ của ảnh vẽ lại
    c = A[..., :3].astype(int)
    rom = (A[..., 3] > 200) & (((c[..., 0] > 180) & (c[..., 1] > 120) & (c[..., 2] < 140) & (c[..., 0] - c[..., 2] > 70))
                               | ((c[..., 0] > 160) & (c[..., 1] < 70)))
    rom[560:] = False
    mn = N[..., 3] > 128
    tot = (-1, 0, 0)
    for dy in range(-20, 21):
        for dx in range(-20, 21):
            v = (np.roll(mn, (dy, dx), (0, 1)) & rom).sum()
            if v > tot[0]:
                tot = (v, dx, dy)
    print(f"  mũ dời dx={tot[1]} dy={tot[2]}")
    mu = ndimage.binary_dilation(np.roll(mn, (tot[2], tot[1]), (0, 1)), iterations=2) & (A[..., 3] > 0)
    Amu = A.copy()
    Amu[..., 3] = np.where(mu, A[..., 3], 0)
    Athan = A.copy()
    Athan[..., 3] = np.where(mu, 0, A[..., 3])
    tl = rig["tiLeAnh"]
    W, H, AX, AY = KHUNG
    for i, hg in enumerate(HUONG):
        cx = 256 + 512 * i
        s, dx, dy = khop_khung(A[..., 3], R, cx)
        cot = np.zeros(A.shape[:2], bool)  # chỉ người của cột này (mũ, vạt của người bên cạnh không lọt vào khung)
        cot[:, cx - 256:cx + 256] = True
        G = ve_lai_ve_manh(np.where(cot[..., None], Athan, 0).astype(np.uint8), s, dx, dy, cx)
        Gm = ve_lai_ve_manh(np.where(cot[..., None], Amu, 0).astype(np.uint8), s, dx, dy, cx)
        h = rig["huong"][hg]
        L, ten = nhan_xuong(rig, anh, hg)
        co = G[..., 3] > 8
        # điểm ngoài người mặc định (vạt áo rộng hơn): về xương gần nhất
        _, (iy, ix) = ndimage.distance_transform_edt(L == 0, return_indices=True)
        Lg = np.where(co, L[iy, ix], 0)
        do = {o: {} for o in LUFFY}
        for j, t in enumerate(ten):
            if t == "dau" or t.endswith("Xa"):
                continue
            M = Lg == j + 1
            if not M.any():
                continue
            p = h["xuong"][t]
            nen = np.zeros(L.shape, bool)
            ib = np.array(anh[p["anh"]])[..., 3] > 40
            x, y = round(AX + p["x"] / tl), round(AY + p["y"] / tl)
            nen[y:y + ib.shape[0], x:x + ib.shape[1]] = ib
            q = chia_lop(M, G[..., :3])
            khac = M & ~q
            # chỗ bị che (dưới tay, dưới vạt): lấp theo dáng mảnh nền bằng màu điểm sáng (không viền) thấy được gần nhất rồi làm
            # mịn, lớp theo điểm nguồn (vải áo nối vải áo, vải quần nối vải quần). Chân: chỉ lấy nguồn da, vải không phải quần (đùi
            # dưới ống quần ra da, khỏi lòi gấu trắng khi bước).
            lap = nen & ~M & co  # chỉ chỗ có vẽ nhưng thuộc mảnh khác che (ngoài dáng người vẽ lại là nền: không lấp)
            sang = G[..., :3].astype(int).sum(-1) >= 300
            c3 = G[..., :3].astype(int)
            da = (c3[..., 0] > 190) & (c3[..., 1] > 110) & (c3[..., 2] < 160) & (c3[..., 0] - c3[..., 2] > 70)
            trang = c3.min(-1) > 190
            # thân: chỗ khuất là sườn, lưng (vải áo, quần), không lấy màu da ngực, gấu trắng làm nguồn
            nguon = (khac & sang) if t.startswith("chan") else (M & (c3.sum(-1) >= 200) & ~da & ~trang) if t == "than" else (M & sang)
            if not nguon.any():
                nguon = khac if khac.any() else M
            _, (jy, jx) = ndimage.distance_transform_edt(~nguon, return_indices=True)
            mau = G.astype(np.float32)
            mau[lap] = G[jy[lap], jx[lap]]
            min_ = np.stack([ndimage.gaussian_filter(mau[..., c], 1.6) for c in range(3)], -1)
            mau[lap, :3] = min_[lap]
            mau[lap, 3] = 255
            mau = mau.astype(np.uint8)
            q_lap = lap & q[jy, jx]
            lop_khac = mau.copy()
            lop_khac[~(khac | (lap & ~q_lap)), 3] = 0
            lop_q = mau.copy()
            lop_q[~(q | q_lap), 3] = 0
            o_khac = "dep" if t.startswith("chan") else "ao"
            for o, lop in ((o_khac, lop_khac), ("quan", lop_q)):
                if lop[..., 3].max() < 40 or (lop[..., 3] > 40).sum() < 30:
                    continue
                y0, y1, x0, x1 = cat_vua(lop)
                khoa = f"luffy/{LUFFY[o]}-{hg}-{t}"
                anh[khoa] = Image.fromarray(lop[y0:y1, x0:x1])
                do[o][t] = {"anh": khoa, "x": round((x0 - AX) * tl, 4), "y": round((y0 - AY) * tl, 4)}
        # hướng trái: tay xa, chân xa là bản tối của tay, chân gần
        for gan, xa in (("tayGan", "tayXa"), ("chanGan", "chanXa")):
            for o in do:
                if gan in do[o]:
                    a = np.array(anh[do[o][gan]["anh"]]).astype(np.float32)
                    a[..., :3] *= TOI_XA
                    khoa = do[o][gan]["anh"].replace(gan, xa)
                    anh[khoa] = Image.fromarray(a.astype(np.uint8))
                    do[o][xa] = {**do[o][gan], "anh": khoa}
        # mũ: mảnh đầu; tóc chỉ hiện dưới mép dưới của mũ ở từng cột (tocHien, toạ độ như mảnh), đỉnh mũ cho bóng nói
        nhan, so = ndimage.label(Gm[..., 3] > 8)  # chỉ giữ mảng mũ lớn nhất (bỏ vụn)
        if so > 1:
            lon = 1 + np.argmax(ndimage.sum(np.ones(nhan.shape), nhan, range(1, so + 1)))
            Gm[nhan != lon] = 0
        y0, y1, x0, x1 = cat_vua(Gm)
        khoa = f"luffy/{LUFFY['non']}-{hg}-dau"
        anh[khoa] = Image.fromarray(Gm[y0:y1, x0:x1])
        am = Gm[..., 3] > 8
        w = lambda u, v: [round((u - AX) * tl, 3), round((v - AY) * tl, 3)]  # noqa: E731
        day = [w(x, np.nonzero(am[:, x])[0].max() - 2) for x in range(x0, x1) if am[:, x].any()]
        do["non"]["dau"] = {"anh": khoa, "x": round((x0 - AX) * tl, 4), "y": round((y0 - AY) * tl, 4)}
        # ngoài bề ngang mũ: tóc cũng chỉ hiện dưới mép vành ở cột rìa (khỏi lòi chỏm tóc cạnh vành)
        do["non"]["tocHien"] = [w(x0 - 60, H), w(x0 - 60, day[0][1] / tl + AY), *day, w(x1 + 60, day[-1][1] / tl + AY), w(x1 + 60, H)]
        do["non"]["dinh"] = round((y0 - AY) * tl, 4)
        # áo, dép thay hẳn thân, tay, chân nền: mảnh vẽ lại đã có da (chỗ khuất đã lấp theo dáng mảnh nền)
        do["ao"]["anNen"] = [t for t in do["ao"] if t in h["xuong"]]
        do["dep"]["anNen"] = [t for t in do["dep"] if t in h["xuong"]]
        for o, ma in LUFFY.items():
            do[o].setdefault("che", [])
            do[o].setdefault("anNen", [])
            h["do"][o][ma] = do[o]


# ---------- atlas ----------
def dong_goi(anh: dict[str, Image.Image], ds: list[str], canh=2048, dem=4):
    """Xếp kệ theo chiều cao, cách nhau `dem` px trong suốt (mipmap không lem): trả (trang, {khoá: [trang, x, y, w, h]})."""
    ds = sorted(ds, key=lambda k: (-anh[k].height, k))
    trang, khung = [], {}
    x = y = cao = 0
    cv = None
    for k in ds:
        im = anh[k]
        if cv is not None and x + im.width + 2 * dem > canh:
            x, y, cao = 0, y + cao + dem, 0
        if cv is None or y + im.height + 2 * dem > canh:
            cv = Image.new("RGBA", (canh, canh))
            trang.append(cv)
            x = y = cao = 0
        cv.alpha_composite(im, (x + dem, y + dem))
        khung[k] = [len(trang) - 1, x + dem, y + dem, im.width, im.height]
        x += im.width + dem
        cao = max(cao, im.height)
    bb = trang[-1].getbbox()
    trang[-1] = trang[-1].crop((0, 0, canh, min(canh, bb[3] + dem)))
    return trang, khung

# ---------- chồng lấn ở khớp ----------
# Mỗi tay, chân một mảnh, xoay quanh khớp (vai, hông) đặt ở tâm đầu tròn của mảnh. Mảnh tay, chân vẽ SAU thân (thuTu đứng trước
# `than`) được thêm một đĩa đặc quanh khớp, bán kính nửa bề ngang chi ngay dưới khớp, tối đa R_DIA ô, màu từ điểm không viền gần nhất
# của chi, cắt ở đỉnh chi (không lòi trên vai): lúc đứng đĩa khuất dưới mép thân, lúc xoay thì lấp khe nách, háng. Đã thử nới thêm
# một dải dọc chi trong dáng thân: tay giơ cao thì dải lộ thành vệt loang, nên bỏ. Tay gần ở hướng trái vẽ trước thân nên không cần.
O_MAP = 1672 / 960  # px thế giới mỗi ô map
R_DIA = 5.0  # ô map


def them_khop(rig: dict, anh: dict) -> None:
    tl = rig["tiLeAnh"]
    da_lam = set()
    for hg, h in rig["huong"].items():
        i_than = h["thuTu"].index("than")
        sau = [t for t in h["thuTu"][:i_than] if t.startswith(("tay", "chan"))]
        for t in sau:
            kx, ky = h["xuong"][t]["khop"]
            ps = [h["xuong"][t]] + [mon[t] for o in O_DO for mon in h["do"][o].values() if t in mon]
            for p in ps:
                if p["anh"] in da_lam:
                    continue
                im = np.array(anh[p["anh"]]).astype(np.float32)
                dac = im[..., 3] > 200
                ys, xs = np.nonzero(dac)
                cx, cy = (kx - p["x"]) / tl, (ky - p["y"]) / tl  # khớp trong ảnh mảnh
                if not len(ys) or ys.min() > cy + 12:
                    continue  # mảnh không chạm khớp (dép, giày ở bàn chân)
                hang = slice(max(0, int(cy) + 4), int(cy) + 18)
                cot = np.nonzero(dac[hang].any(0))[0]
                r = max(10.0, 0.5 * (cot.max() - cot.min())) if len(cot) else 12.0
                r = min(r, R_DIA * O_MAP / tl)
                le = int(np.ceil(r)) + 3
                H, W = im.shape[:2]
                cv = np.zeros((H + 2 * le, W + 2 * le, 4), np.float32)
                cv[le:le + H, le:le + W] = im
                dac2 = cv[..., 3] > 200
                yy, xx = np.mgrid[0:cv.shape[0], 0:cv.shape[1]]
                E = (np.hypot(xx - (cx + le), yy - (cy + le)) <= r) & ~dac2 & (yy >= ys.min() + le + 2)
                sang = dac2 & (cv[..., :3].sum(-1) >= 200)  # không lấy màu viền
                if not E.any() or not sang.any():
                    continue
                _, (iy, ix) = ndimage.distance_transform_edt(~sang, return_indices=True)
                nen = np.zeros_like(cv)
                nen[E, :3] = cv[iy[E], ix[E], :3]
                nen[E, 3] = 255
                al = cv[..., 3:4] / 255
                a2 = al + nen[..., 3:4] / 255 * (1 - al)
                cv[..., :3] = np.where(a2 > 0, (cv[..., :3] * al + nen[..., :3] * nen[..., 3:4] / 255 * (1 - al)) / np.maximum(a2, 1e-6), 0)
                cv[..., 3:4] = a2 * 255
                ys2, xs2 = np.nonzero(cv[..., 3] > 0)
                y0, y1, x0, x1 = ys2.min(), ys2.max() + 1, xs2.min(), xs2.max() + 1
                anh[p["anh"]] = Image.fromarray(np.clip(cv[y0:y1, x0:x1], 0, 255).astype(np.uint8))
                p["x"] = round(p["x"] + (x0 - le) * tl, 4)
                p["y"] = round(p["y"] + (y0 - le) * tl, 4)
                da_lam.add(p["anh"])



def soat(rig: dict, anh: dict) -> None:
    """Ảnh soát: người mặc định cạnh người Luffy, 3 hướng, cỡ mảnh."""
    tp = {"toc": "toc-ngan", **LUFFY}
    cv = Image.new("RGBA", (KHUNG[0] * 6, KHUNG[1]), (119, 201, 71, 255))
    for i, hg in enumerate(HUONG):
        for j, t in enumerate((rig["macDinh"]["nam"], tp)):
            im, _, _ = ghep(rig, anh, hg, t)
            cv.alpha_composite(im, (KHUNG[0] * (i * 2 + j), 0))
    TAM.mkdir(parents=True, exist_ok=True)
    cv.save(TAM / "luffy-manh.png")
    print(TAM / "luffy-manh.png")


def dung():
    rig_cu, anh = doc_git()
    rig = rut_gon(rig_cu)
    luffy(rig, anh)
    them_khop(rig, anh)
    soat(rig, anh)
    ds = sorted(cac_anh(rig))
    trang, khung = dong_goi(anh, ds)
    if RA.exists():
        shutil.rmtree(RA)
    RA.mkdir(parents=True)
    for i, t in enumerate(trang):
        t.save(RA / f"atlas-{i}.png", optimize=True)
    rig["atlas"] = [f"atlas-{i}.png" for i in range(len(trang))]
    rig["khung"] = khung
    rig["luffy"] = {"toc": "toc-ngan", **LUFFY}
    (RA / "rig-mem.json").write_text(json.dumps(rig, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{len(ds)} mảnh, {len(trang)} trang atlas -> {RA}")


if __name__ == "__main__":
    if sys.argv[1:] == ["tham-chieu"]:
        tham_chieu()
    else:
        dung()
