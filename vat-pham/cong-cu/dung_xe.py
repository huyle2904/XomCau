"""Xe pixel B (AGENTS.md mục 3, 6; vat-pham/README.md mục Phương tiện).

Chạy: python vat-pham/cong-cu/dung_xe.py [--do]   (--do: ghi thêm ảnh đo có lưới toạ độ vào %TEMP%/xomcau-xe-do/)

Vào: vat-pham/nguon/<id>-pixel.webp: GPT Image 2 vẽ pixel từ bản pixel trước của chính xe đó (nhận dạng xe thật, màu) với ảnh map
Bến Cây Gạo làm tham chiếu góc nhìn: camera cao nhìn chéo xuống khoảng 45 độ như map (thấy nóc, yên, sàn để chân), 5 hướng trên
lưới 3 + 2 (hàng trên xuong, xuong-trai, trai; hàng dưới len-trai, len), nền trắng hoặc trong suốt.
3 hướng phải game lật từ hướng trái.

Ra:
- vat-pham/anh/xe/<id>.png: atlas mỗi xe (khung sau, lớp trước, mảnh bánh quay theo pha).
- khoá "xe" cuối vat-pham/du-lieu.json (giữ các trường sửa tay id, ten, gia, tocDo, moTa, hop, nguoiLai).
- vat-pham/anh/the/<id>.webp, the-bong/<id>.webp: ảnh thẻ GUI từ khung pixel hướng xuống trái, phóng nguyên lần nearest.
- vat-pham/xem/xe-pixel-b.png: ảnh duyệt 8 xe x 8 hướng có người pixel ngồi, phóng 3 lần.

Cách dựng:
- Bắt lưới: cỡ khối k = rộng hình AI hướng trái / (2 x DAI) (chiều dài xe nhìn ngang, ô map); pha lưới dò từng hình; ánh xạ Lab về
  bảng chung (bảng map + màu nối của nhân vật + màu nối của xe `mau-them-xe.json`), alpha cứng, bỏ pixel lẻ, lọc đa số giữa các
  tông gần nhau (lam_sach), viền ngoài #3F2E2B.
- Bánh quay: bánh thấy rõ vành có elip lốp `BANH` (px sprite, đo tay; tâm tự chỉnh theo đối xứng tâm); PHA khung, khung i xoay
  phần trong 0,85 elip i x 360/PHA độ ngược kim đồng hồ (toạ độ chuẩn hoá theo elip, lấy mẫu nearest), trừ vùng che: đa giác
  xám `CHE` (phuộc, ống xả, giảm xóc) và mọi pixel màu thân (độ bão hoà cao); điểm nguồn bị che lấy điểm đối xứng qua tâm.
  Mảnh bánh tách phần lớp sau và lớp trước.
- Lớp trước (phần xe đè lên người lái): hộp theo điểm ngồi, tay lái và hướng (truoc_mac_dinh).
- neo (tâm mặt đất dưới xe) tính tự động; ngoi (mông người lái chạm yên), tay: `DIEM` theo hướng (px sprite trên khung).
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import NHAN_VAT, VAT_PHAM  # noqa: E402

sys.path.insert(0, str(NHAN_VAT / "cong-cu"))
import pixel_luoi as PL  # noqa: E402

NGUON = VAT_PHAM / "nguon"
ANH_XE = VAT_PHAM / "anh" / "xe"
THE = VAT_PHAM / "anh" / "the"
THE_BONG = VAT_PHAM / "anh" / "the-bong"
XEM = VAT_PHAM / "xem" / "xe-pixel-b.png"
DO = Path(tempfile.gettempdir()) / "xomcau-xe-do"
MAU_THEM_XE = VAT_PHAM / "cong-cu" / "mau-them-xe.json"

H5 = ["xuong", "xuong-trai", "trai", "len-trai", "len"]
LAT = {"xuong-phai": "xuong-trai", "phai": "trai", "len-phai": "len-trai"}
H8 = ["xuong", "xuong-trai", "trai", "len-trai", "len", "len-phai", "phai", "xuong-phai"]
PHA = 8  # khung bánh quay một vòng
XE_HOI = {"vf3", "sieu-xe"}  # kín, không thấy người lái, không có lớp trước

# xe có trong game theo thứ tự trong du-lieu.json; sheet: vat-pham/nguon/<id>-pixel.webp
XE = ["xe-dap", "xe-cub", "xe-dream", "xe-may", "xe-air-blade", "xe-sh", "vf3", "sieu-xe"]
# chiều dài xe nhìn ngang (ô map, như bản mềm đã duyệt; người cao 57 ô); px sprite = 2 x ô. NGANG: bề ngang / chiều dài xe.
DAI = {"xe-dap": 52, "xe-cub": 57, "xe-dream": 60, "xe-may": 57, "xe-air-blade": 64, "xe-sh": 63, "vf3": 112, "sieu-xe": 142}
NGANG = {"xe-dap": 0.3, "xe-cub": 0.3, "xe-dream": 0.3, "xe-may": 0.32, "xe-air-blade": 0.3, "xe-sh": 0.3, "vf3": 0.5, "sieu-xe": 0.45}
NEN_DAT = 0.65  # mặt đất co dọc chừng này lần (camera nhìn chéo xuống như map)

# Điểm đo trên khung đã bắt lưới (px sprite, gốc trên trái khung): ngoi (mông người lái chạm yên; xe kín: lưng ghế lái), tay (tay
# nắm lái, cho người lái vẽ đường mềm; null nếu không có). Đổi sheet là phải đo lại (python dung_xe.py --do ra ảnh có lưới).
# neo (tâm mặt đất dưới xe) tính tự động: giữa ngang khung, đáy khung lùi nửa chiều sâu mặt đất của xe theo hướng nhìn.
DIEM: dict[str, dict[str, dict]] = {
    "xe-may": {"xuong": {"ngoi": [31, 30], "tay": [31, 42]}, "xuong-trai": {"ngoi": [60, 42], "tay": [35, 40]},
               "trai": {"ngoi": [72, 40], "tay": [45, 40]}, "len-trai": {"ngoi": [55, 50], "tay": [22, 24]},
               "len": {"ngoi": [30, 52], "tay": [30, 22]}},
    "xe-dap": {"xuong": {"ngoi": [28, 22], "tay": [28, 32]}, "xuong-trai": {"ngoi": [58, 14], "tay": [30, 24]},
               "trai": {"ngoi": [66, 24], "tay": [35, 25]}, "len-trai": {"ngoi": [50, 32], "tay": [25, 10]},
               "len": {"ngoi": [27, 36], "tay": [27, 10]}},
    "xe-cub": {"xuong": {"ngoi": [25, 22], "tay": [25, 33]}, "xuong-trai": {"ngoi": [55, 28], "tay": [28, 22]},
               "trai": {"ngoi": [68, 36], "tay": [38, 22]}, "len-trai": {"ngoi": [35, 40], "tay": [15, 15]},
               "len": {"ngoi": [24, 35], "tay": [24, 12]}},
    "xe-dream": {"xuong": {"ngoi": [24, 34], "tay": [24, 42]}, "xuong-trai": {"ngoi": [48, 35], "tay": [20, 28]},
                 "trai": {"ngoi": [70, 38], "tay": [40, 22]}, "len-trai": {"ngoi": [45, 45], "tay": [15, 18]},
                 "len": {"ngoi": [25, 40], "tay": [25, 12]}},
    "xe-air-blade": {"xuong": {"ngoi": [29, 32], "tay": [29, 38]}, "xuong-trai": {"ngoi": [55, 32], "tay": [25, 25]},
                     "trai": {"ngoi": [72, 34], "tay": [40, 15]}, "len-trai": {"ngoi": [42, 35], "tay": [20, 12]},
                     "len": {"ngoi": [27, 30], "tay": [27, 8]}},
    "xe-sh": {"xuong": {"ngoi": [30, 30], "tay": [30, 36]}, "xuong-trai": {"ngoi": [55, 30], "tay": [25, 22]},
              "trai": {"ngoi": [72, 32], "tay": [40, 15]}, "len-trai": {"ngoi": [38, 32], "tay": [15, 10]},
              "len": {"ngoi": [25, 30], "tay": [25, 8]}},
}
# Elip lốp (cx, cy, rx, ry) theo hướng, px sprite, đo tay trên ảnh lưới (tâm tự chỉnh lại theo đối xứng tâm, tam_banh); chỉ bánh
# thấy rõ vành, nan. Phần quay là trong 0,85 elip lốp. CHE: theo hướng, mỗi bánh một danh sách đa giác che xám (càng, phuộc, ống
# xả); phần thân màu (độ bão hoà cao) tự là vùng che.
BANH: dict[str, dict[str, list]] = {
    "xe-may": {"xuong-trai": [(12, 75, 11, 12)], "trai": [(13, 67, 12, 11), (94, 69, 13, 11)],
               "len-trai": [(9, 55, 7, 13), (57, 88, 10, 11)]},
    "xe-dap": {"xuong-trai": [(17, 59, 15, 17), (69, 32, 11, 18)], "trai": [(19.5, 51.5, 18.5, 16.5), (84, 50, 16, 16)],
               "len-trai": [(13.5, 45, 12.5, 20), (61.5, 66.5, 14.5, 15.5)]},
    "xe-cub": {"xuong-trai": [(14, 64, 13.5, 17)], "trai": [(18.5, 63, 17.5, 17), (90, 63, 17, 17)],
               "len-trai": [(8.5, 46, 6.5, 16), (50, 80, 10.5, 16)]},
    "xe-dream": {"xuong-trai": [(11.5, 76.5, 11.5, 15)], "trai": [(19, 62, 18.5, 14.5), (96.5, 62, 16.5, 15.5)],
                 "len-trai": [(9, 49, 8.5, 15), (65, 82.5, 13, 14)]},
    "xe-air-blade": {"xuong-trai": [(12, 83.5, 12, 11.5)], "trai": [(16.5, 70, 15, 14.5)], "len-trai": [(9.5, 46, 8.5, 16)]},
    "xe-sh": {"xuong-trai": [(15.5, 74, 15, 15.5)], "trai": [(16, 67, 16, 16)], "len-trai": [(11, 50, 8, 16)]},
    "vf3": {"xuong-trai": [(104, 169, 17, 21), (182, 108.5, 17, 23)], "trai": [(33.5, 137.5, 24, 21), (172, 137.5, 24, 21)],
            "len-trai": [(14.5, 87, 10.5, 21), (81, 146, 16, 23)]},
    "sieu-xe": {"xuong-trai": [(132, 132, 16.5, 22.5), (214, 78, 14, 26)], "trai": [(67, 92.5, 21, 20), (228, 92.5, 21, 20)],
                "len-trai": [(17, 60, 11, 22.5), (96.5, 130, 15, 27)]},
}
CHE: dict[str, dict[str, list]] = {
    "xe-may": {"xuong-trai": [[[(14, 60), (21, 60), (17, 77), (11, 77)]]],
               "trai": [[[(15, 52), (22, 52), (15, 68), (10, 68)]], [[(76, 60), (101, 60), (101, 72), (76, 72)]]],
               "len-trai": [[], [[(38, 70), (52, 70), (52, 92), (38, 92)]]]},
    "xe-cub": {"xuong-trai": [[[(18, 45), (26, 45), (19, 64), (13, 64)]]],
               "trai": [[[(19, 40), (29, 40), (22, 63), (15, 63)]],
                        [[(70, 58), (86, 58), (86, 70), (70, 70)], [(84, 44), (91, 44), (91, 60), (84, 60)]]],
               "len-trai": [[], [[(30, 58), (45, 58), (45, 74), (30, 74)]]]},
    "xe-dream": {"xuong-trai": [[[(14, 55), (24, 55), (18, 77), (10, 77)]]],
                 "trai": [[[(19, 38), (31, 38), (22, 63), (14, 63)]],
                          [[(78, 56), (104, 56), (104, 70), (78, 70)], [(83, 40), (92, 40), (92, 58), (83, 58)]]],
                 "len-trai": [[], [[(38, 56), (58, 56), (62, 80), (45, 82)]]]},
    "xe-air-blade": {"trai": [[[(19, 45), (28, 45), (22, 70), (14, 70)]]]},
    "xe-sh": {"trai": [[[(18, 48), (27, 48), (21, 67), (13, 67)]]]},
}

# Trường sửa tay, script giữ nguyên từ du-lieu.json; xe mới thì thêm mục có các trường này vào khoá "xe" trước khi chạy.
TRUONG_TAY = ["id", "ten", "gia", "tocDo", "moTa", "hop", "nguoiLai"]


class BangXe(PL.Bang):
    """Bảng chung của nhân vật pixel nối thêm màu xe (chỉ nối cuối)."""

    def __init__(self):
        super().__init__()
        them = json.loads(MAU_THEM_XE.read_text(encoding="utf-8"))["mau"]
        self.hex += [h.upper() for h in them]
        self.rgb = np.array([PL.hex_rgb(h) for h in self.hex], np.uint8)
        self.lab = PL.lab(self.rgb).astype(np.float32)


B = BangXe()
I_V = B.i("#3F2E2B")


# ---------- tách, bắt lưới ----------

def nap(p: Path) -> np.ndarray:
    """RGBA alpha cứng; ảnh nền trắng thì xoá vùng gần trắng nối ra mép ảnh (trắng trong hình có viền kín nên giữ)."""
    a = np.array(Image.open(p).convert("RGBA"))
    if a[..., 3].min() < 255:
        a[..., 3] = np.where(a[..., 3] >= 128, 255, 0)
        return a
    trang = (a[..., :3].min(-1) > 225).astype(np.uint8)
    _, lab = cv2.connectedComponents(trang)
    mep = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    nen = np.isin(lab, mep[mep > 0])
    a[..., 3] = np.where(nen, 0, 255)
    return a


def tach(a: np.ndarray, n: int = 5) -> list:
    """n hình rời trên sheet lưới 3 + 2: nới mặt nạ tới khi còn đúng n vùng lớn (gương, chân chống rời vẫn chung hình), bỏ vết
    nhỏ; xếp theo hàng (tâm dọc trên, dưới nửa ảnh) rồi theo x."""
    dac = (a[..., 3] > 0).astype(np.uint8)
    for r in range(1, 40):
        m = cv2.dilate(dac, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
        k, lab, st, ce = cv2.connectedComponentsWithStats(m)
        lon = [i for i in range(1, k) if dac[lab == i].sum() > 2000]
        if len(lon) == n:
            break
    else:
        raise ValueError(f"không tách được {n} hình")
    lon.sort(key=lambda i: (ce[i, 1] > a.shape[0] / 2, ce[i, 0]))
    ra = []
    for i in lon:
        mm = ((lab == i) & (dac > 0)).astype(np.uint8)
        k2, l2, s2, _ = cv2.connectedComponentsWithStats(mm)
        giu = np.isin(l2, [j for j in range(1, k2) if s2[j, 4] >= 30])
        ys, xs = np.where(giu)
        ra.append((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1, giu[ys.min():ys.max() + 1, xs.min():xs.max() + 1]))
    return ra


def lam_sach(idx: np.ndarray, gan: float = 13.0) -> np.ndarray:
    """Bỏ pixel lẻ, lọc đa số 3x3 giữa các tông gần nhau (Lab dưới `gan`) cho bớt lốm đốm mà giữ nét khác màu, viền ngoài kín."""
    idx = PL.bo_le(idx, I_V)
    H, W = idx.shape
    p = np.pad(idx, 1, constant_values=-1)
    nb = np.stack([p[y:y + H, x:x + W] for y in range(3) for x in range(3)], -1)
    lab = B.lab
    m = idx >= 0
    gan_m = (nb >= 0) & m[..., None]
    d = ((lab[idx.clip(0)][..., None, :] - lab[nb.clip(0)]) ** 2).sum(-1)
    gan_m &= d < gan * gan
    out = idx.copy()
    for y, x in zip(*np.where(m)):
        v = nb[y, x][gan_m[y, x]]
        if len(v) >= 5:
            c = np.bincount(v)
            if c[idx[y, x]] < c.max():
                out[y, x] = c.argmax()
    return PL.vien_ngoai(out, I_V)


def bat_xe(id_: str) -> dict[str, np.ndarray]:
    """Khung chỉ số màu (-1 trong suốt) theo hướng."""
    a = nap(NGUON / f"{id_}-pixel.webp")
    hop = dict(zip(H5, tach(a)))
    t = hop["trai"]
    k = (t[2] - t[0]) / (2 * DAI[id_])
    return {h: lam_sach(PL.bat_hinh(a, hop[h], k, B)) for h in H5}


# ---------- bánh quay ----------

def da_giac(shape, dsdg) -> np.ndarray:
    m = Image.new("L", (shape[1], shape[0]))
    d = ImageDraw.Draw(m)
    for dg in dsdg:
        d.polygon([tuple(p) for p in dg], fill=255)
    return np.array(m) > 0


QUAY = 0.85  # phần quay: trong chừng này lần elip lốp (mép lốp, viền ngoài đứng yên cho khỏi nháy)


def che_mau(idx: np.ndarray) -> np.ndarray:
    """Pixel màu thân xe (độ bão hoà Lab trên 22): vành, nan, lốp, đĩa phanh là xám, nâu than; càng sơn, chắn bùn, kẹp phanh màu."""
    sat = np.hypot(B.lab[:, 1], B.lab[:, 2]) > 22
    return (idx >= 0) & sat[idx.clip(0)]


def tam_banh(idx: np.ndarray, elip, che: np.ndarray) -> tuple[float, float]:
    """Tâm bánh trong ±3 px quanh tâm đo tay (bước nửa px) cho phần quay trùng nhiều nhất với chính nó xoay 180 độ."""
    cx0, cy0, rx, ry = elip
    H, W = idx.shape
    tot = (-1.0, cx0, cy0)
    for cx in np.arange(cx0 - 3, cx0 + 3.01, 0.5):
        for cy in np.arange(cy0 - 3, cy0 + 3.01, 0.5):
            x0, x1 = max(0, int(cx - rx)), min(W, int(np.ceil(cx + rx)))
            y0, y1 = max(0, int(cy - ry)), min(H, int(np.ceil(cy + ry)))
            ys, xs = np.mgrid[y0:y1, x0:x1]
            u, v = (xs + 0.5 - cx) / rx, (ys + 0.5 - cy) / ry
            m = (u * u + v * v <= QUAY * QUAY) & ~che[y0:y1, x0:x1] & (idx[y0:y1, x0:x1] >= 0)
            qx, qy = np.floor(2 * cx - xs - 0.5).astype(int), np.floor(2 * cy - ys - 0.5).astype(int)
            ok = m & (qx >= 0) & (qx < W) & (qy >= 0) & (qy < H)
            qxc, qyc = qx.clip(0, W - 1), qy.clip(0, H - 1)
            ok &= ~che[qyc, qxc]
            if ok.sum() < 20:
                continue
            diem_ = (idx[ys, xs][ok] == idx[qyc, qxc][ok]).mean()
            if diem_ > tot[0]:
                tot = (diem_, cx, cy)
    return tot[1], tot[2]


def khung_banh(idx: np.ndarray, elip, che: np.ndarray) -> tuple[list[np.ndarray], tuple[int, int, int, int]]:
    """PHA khung chỉ số màu của vùng bánh (hộp elip), -1 là giữ khung tĩnh. Khung i xoay i x 360/PHA độ ngược kim đồng hồ."""
    che = che | che_mau(idx)
    cx, cy = tam_banh(idx, elip, che)
    rx, ry = elip[2] * QUAY, elip[3] * QUAY
    H, W = idx.shape
    x0, x1 = max(0, int(np.floor(cx - rx))), min(W, int(np.ceil(cx + rx)))
    y0, y1 = max(0, int(np.floor(cy - ry))), min(H, int(np.ceil(cy + ry)))
    ys, xs = np.mgrid[y0:y1, x0:x1]
    u, v = (xs + 0.5 - cx) / rx, (ys + 0.5 - cy) / ry
    trong = (u * u + v * v) <= 1
    nguon_ok = trong & ~che[y0:y1, x0:x1] & (idx[y0:y1, x0:x1] >= 0)
    dich = nguon_ok.copy()
    ra = []
    for i in range(PHA):
        t = 2 * np.pi * i / PHA
        c, s = np.cos(t), np.sin(t)
        out = np.full(u.shape, -1, np.int32)
        for dau in (1, -1):  # điểm nguồn bị che thì lấy điểm đối xứng qua tâm
            su, sv = dau * (u * c - v * s), dau * (u * s + v * c)
            sx = np.floor(cx + su * rx).astype(int)
            sy = np.floor(cy + sv * ry).astype(int)
            ok = (sx >= x0) & (sx < x1) & (sy >= y0) & (sy < y1)
            sxc, syc = sx.clip(x0, x1 - 1), sy.clip(y0, y1 - 1)
            lay = dich & (out < 0) & ok & nguon_ok[syc - y0, sxc - x0]
            out[lay] = idx[syc[lay], sxc[lay]]
        con = dich & (out < 0)
        out[con] = idx[y0:y1, x0:x1][con]
        ra.append(out)
    return ra, (x0, y0, x1 - x0, y1 - y0)


# ---------- lớp trước, điểm ----------

def truoc_mac_dinh(h: str, W: int, H: int, ngoi, tay) -> list:
    """Lớp trước theo điểm ngồi, tay lái (camera nhìn chéo xuống): xuống thì đầu xe dưới mông người lái; lên thì đuôi xe dưới
    mông; chéo xuống thì đầu xe, tay lái trước mặt; trái thì cụm tay lái quanh tay nắm; chéo lên thì đuôi xe phía sau mông."""
    nx, ny = ngoi
    tx, ty = tay or ngoi
    r = {"xuong": (0, ny + 6, W, H), "len": (0, ny + 4, W, H), "len-trai": (nx - 12, ny + 4, W, H),
         "xuong-trai": (0, ty - 8, nx - 6, H), "trai": (0, 0, tx + 5, ty + 6)}[h]
    x0, y0, x1, y1 = r
    return [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]]


def diem(id_: str, h: str, W: int, H: int) -> dict:
    L = 2 * DAI[id_]
    R = L * NGANG[id_]
    sau = {"xuong": L, "len": L, "trai": R}.get(h, (L + R) / np.sqrt(2))  # chiều sâu mặt đất (px sprite) theo hướng nhìn
    d = DIEM.get(id_, {}).get(h, {})
    return {"neo": [W // 2, int(round(H - NEN_DAT * sau / 2))], "ngoi": d.get("ngoi", [W // 2, H // 2]), "tay": d.get("tay")}


# ---------- atlas ----------

class Atlas:
    """Xếp kệ: mỗi ảnh một ô, trùng ảnh thì dùng lại ô cũ."""

    def __init__(self, rong: int = 1024):
        self.rong, self.x, self.y, self.cao_ke, self.anh, self.da = rong, 0, 0, 0, [], {}

    def them(self, rgba: np.ndarray) -> list[int]:
        khoa = (rgba.shape, rgba.tobytes())
        if khoa in self.da:
            return self.da[khoa]
        h, w = rgba.shape[:2]
        if self.x + w > self.rong:
            self.x, self.y, self.cao_ke = 0, self.y + self.cao_ke + 1, 0
        o = [self.x, self.y, w, h]
        self.anh.append((rgba, self.x, self.y))
        self.x += w + 1
        self.cao_ke = max(self.cao_ke, h)
        self.da[khoa] = o
        return o

    def luu(self, p: Path) -> None:
        H = self.y + self.cao_ke
        out = np.zeros((H, self.rong, 4), np.uint8)
        for a, x, y in self.anh:
            out[y:y + a.shape[0], x:x + a.shape[1]] = a
        xs = np.where(out[..., 3].any(0))[0]
        Image.fromarray(out[:, :xs.max() + 1]).save(p, optimize=True)


def cat_vung(rgba: np.ndarray, m: np.ndarray) -> tuple[np.ndarray, int, int] | None:
    """Phần rgba trong mặt nạ m, cắt sát; None nếu rỗng."""
    a = rgba.copy()
    a[~m] = 0
    ys, xs = np.where(a[..., 3] > 0)
    if not len(ys):
        return None
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min()), int(ys.min())


# ---------- dựng ----------

def dung_mot(id_: str) -> tuple[dict, dict]:
    """Trả (mục du-lieu cho xe, hình để duyệt theo hướng)."""
    khung = bat_xe(id_)
    at = Atlas()
    huong, hinh = {}, {}
    for h in H5:
        idx = khung[h]
        H, W = idx.shape
        rgba = B.ra_rgba(idx)
        p = diem(id_, h, W, H)
        nx, ny = p["neo"]
        rel = lambda q: [int(round(q[0] - nx)), int(round(q[1] - ny))]  # noqa: E731
        truoc_m = np.zeros((H, W), bool)
        if id_ not in XE_HOI:
            truoc_m = da_giac((H, W), truoc_mac_dinh(h, W, H, p["ngoi"], p["tay"]))
        sau = [*at.them(rgba), -int(nx), -int(ny)]
        v = {"co": [W, H], "sau": sau}
        tr = cat_vung(rgba, truoc_m) if id_ not in XE_HOI else None
        if tr:
            v["truoc"] = [*at.them(tr[0]), tr[1] - int(nx), tr[2] - int(ny)]
        banh = []
        for j, el in enumerate(BANH.get(id_, {}).get(h, [])):
            che = da_giac((H, W), CHE.get(id_, {}).get(h, [[]] * (j + 1))[j])
            ds, (bx, by, bw, bh) = khung_banh(idx, el, che)
            b = {"r": round(max(el[2], el[3]), 2)}  # bán kính lăn: lốp
            for lop, m in (("sau", ~truoc_m[by:by + bh, bx:bx + bw]), ("truoc", truoc_m[by:by + bh, bx:bx + bw])):
                pm = [np.where(m & (f >= 0), f, -1) for f in ds]
                if not any((x >= 0).any() for x in pm):
                    continue
                b[lop] = [[*at.them(B.ra_rgba(x)), bx - int(nx), by - int(ny)] for x in pm]
            if "sau" in b or "truoc" in b:
                banh.append(b)
        v["banh"] = banh
        v["ngoi"] = rel(p["ngoi"])
        v["tay"] = rel(p["tay"]) if p.get("tay") else None
        huong[h] = v
        hinh[h] = {"rgba": rgba, "idx": idx, "truoc": truoc_m, "neo": (int(nx), int(ny)), "diem": p,
                   "banh": BANH.get(id_, {}).get(h, [])}
    ANH_XE.mkdir(parents=True, exist_ok=True)
    at.luu(ANH_XE / f"{id_}.png")
    return {"pixel": True, "anh": f"vat-pham/anh/xe/{id_}.png", "pha": PHA, "anNguoi": id_ in XE_HOI, "lat": LAT,
            "huong": huong}, hinh


def ghi_du_lieu(moi: dict) -> None:
    """Thay các trường script sinh của khoá "xe" cuối vat-pham/du-lieu.json (mỗi hướng một dòng), giữ trường sửa tay."""
    p = VAT_PHAM / "du-lieu.json"
    s = p.read_text(encoding="utf-8")
    cu = {x["id"]: x for x in json.loads(s).get("xe", [])}
    i = s.find(',\n  "xe": ')
    if i >= 0:
        s = s[:i] + "\n}\n"
    dong = []
    for id_, sinh in moi.items():
        tay = {k: cu[id_][k] for k in TRUONG_TAY if k in cu.get(id_, {})}
        dau = {**tay, **{k: v for k, v in sinh.items() if k != "huong"}}
        huong = ",\n".join(f'      "{h}": {json.dumps(v, ensure_ascii=False, separators=(",", ":"))}' for h, v in sinh["huong"].items())
        dong.append("    " + json.dumps(dau, ensure_ascii=False)[:-1] + ', "huong": {\n' + huong + "\n    }}")
    s = s.rstrip().rstrip("}").rstrip() + ',\n  "xe": [\n' + ",\n".join(dong) + "\n  ]\n}\n"
    d = json.loads(s)
    assert list(d)[-1] == "xe" and len(d["xe"]) == len(moi)
    p.write_text(s, encoding="utf-8")


def the(id_: str, rgba: np.ndarray) -> None:
    """Ảnh thẻ GUI: khung pixel phóng nguyên lần nearest (cạnh dài tới 384 px), bóng một màu #16262C."""
    ys, xs = np.where(rgba[..., 3] > 0)
    a = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    n = max(1, 384 // max(a.shape[:2]))
    im = Image.fromarray(a).resize((a.shape[1] * n, a.shape[0] * n), Image.NEAREST)
    THE.mkdir(parents=True, exist_ok=True)
    THE_BONG.mkdir(parents=True, exist_ok=True)
    im.save(THE / f"{id_}.webp", "WEBP", lossless=True)
    b = np.array(im)
    b[..., :3] = (0x16, 0x26, 0x2C)
    b[..., 3] = (b[..., 3] > 0) * 235
    Image.fromarray(b).save(THE_BONG / f"{id_}.webp", "WEBP", lossless=True)


# ---------- người pixel ngồi (ảnh duyệt) ----------

class NguoiPixel:
    """Ghép khung pixel của nhân vật (bộ mặc định nam) từ nhan-vat/anh/pixel/rig-pixel.json, như lopPixel của game."""

    TP = {"quan": "quan-dui-xanh", "ao": "ao-ba-lo-trang", "dep": "dep-lao-xanh", "toc": "toc-ngan"}

    def __init__(self):
        g = NHAN_VAT / "anh" / "pixel"
        self.px = json.loads((g / "rig-pixel.json").read_text(encoding="utf-8"))
        self.anh = {}
        self.g = g

    def _a(self, f):
        if f not in self.anh:
            self.anh[f] = np.array(Image.open(self.g / f.split("?")[0]).convert("RGBA"))  # tên atlas có thể kèm ?v= chống đệm
        return self.anh[f]

    def khung(self, h: str, k: str = "ngoi") -> tuple[np.ndarray, int, int]:
        """(rgba, ax, ay): neo chân ở (ax, ay) của ảnh."""
        px = self.px
        lop = []
        kk = f"{h}/{k}"
        for m in [px["than"]] + [px["do"][o][self.TP[o]] for o in ("quan", "ao", "dep")]:
            if kk in m["khung"]:
                lop.append((m, kk, 0, 0))
        gx, gy = px["dau"][h][k]
        lop.append((px["dau-troc"], h, gx, gy))
        if f"{h}/binh-thuong" in px["mat-nam"]["khung"]:
            lop.append((px["mat-nam"], f"{h}/binh-thuong", gx, gy))
        lop.append((px["do"]["toc"][self.TP["toc"]], h, gx, gy))
        for m in [px["than"]] + [px["do"][o][self.TP[o]] for o in ("quan", "ao", "dep")]:
            if f"{kk}/t" in m["khung"]:
                lop.append((m, f"{kk}/t", 0, 0))
        out = np.zeros((300, 300, 4), np.uint8)
        A = 150
        for m, key, ox, oy in lop:
            x, y, w, hh, dx, dy = m["khung"][key]
            src = self._a(m["anh"])[y:y + hh, x:x + w]
            X, Y = A + ox + dx, A + 100 + oy + dy
            dst = out[Y:Y + hh, X:X + w]
            op = src[..., 3] > 0
            dst[op] = src[op]
        ys, xs = np.where(out[..., 3] > 0)
        y0, x0 = ys.min(), xs.min()
        return out[y0:ys.max() + 1, x0:xs.max() + 1], A - x0, A + 100 - y0


def ghep_canh(v: dict, hinh: dict, nguoi: NguoiPixel | None, lat: bool, an_nguoi: bool) -> tuple[np.ndarray, int, int]:
    """Xe hướng v (đã lật nếu lat) có người ngồi: (rgba, x neo, y neo)."""
    rgba = hinh["rgba"]
    H, W = rgba.shape[:2]
    nx, ny = hinh["neo"]
    P = 140
    out = np.zeros((H + 2 * P, W + 2 * P, 4), np.uint8)

    def dan(a, x, y):
        dst = out[y:y + a.shape[0], x:x + a.shape[1]]
        op = a[..., 3] > 0
        dst[op] = a[op]

    sau = rgba.copy()
    tr = rgba.copy()
    tr[~hinh["truoc"]] = 0
    dan(sau, P, P)
    if nguoi and not an_nguoi:
        h = v
        nk, ax, ay = nguoi.khung(h)
        n = nguoi.px["ngoi"][h]
        gx, gy = hinh["diem"]["ngoi"]
        dan(nk, int(round(P + gx - n[0] - ax)), int(round(P + gy - n[1] - ay)))
        dan(tr, P, P)
    if lat:
        out = out[:, ::-1]
        return out, out.shape[1] - 1 - (P + nx), P + ny
    return out, P + nx, P + ny


def anh_duyet(dsx: dict) -> None:
    nguoi = NguoiPixel()
    s = 3
    font = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 14)
    o_rong = {id_: max(h["rgba"].shape[1] for h in hinh.values()) + 40 for id_, hinh in dsx.items()}
    tren = {id_: max(h["neo"][1] for h in hinh.values()) + 75 for id_, hinh in dsx.items()}  # trên neo, chừa đầu người lái
    duoi = {id_: max(h["rgba"].shape[0] - h["neo"][1] for h in hinh.values()) + 4 for id_, hinh in dsx.items()}
    o_cao = {id_: tren[id_] + duoi[id_] + 8 for id_ in dsx}
    cot = max(o_rong.values())
    W = cot * 8 * s
    Ht = sum(o_cao.values()) * s + 20 * len(dsx)
    im = Image.new("RGBA", (W, Ht), (119, 201, 71, 255))
    d = ImageDraw.Draw(im)
    y = 0
    for id_, hinh in dsx.items():
        for c, h8 in enumerate(H8):
            h = LAT.get(h8, h8)
            a, ax, ay = ghep_canh(h, hinh[h], nguoi, h8 in LAT, id_ in XE_HOI)
            x0 = c * cot + cot // 2
            y0 = y // s + 8 + tren[id_]
            tile = Image.fromarray(a).resize((a.shape[1] * s, a.shape[0] * s), Image.NEAREST)
            im.paste(tile, ((x0 - ax) * s, (y0 - ay) * s), tile)
            d.text((c * cot * s + 6, y + 4), f"{id_} {h8}", font=font, fill=(42, 26, 20))
        y += o_cao[id_] * s + 20
    XEM.parent.mkdir(parents=True, exist_ok=True)
    im.save(XEM)


def anh_do(id_: str, hinh: dict) -> None:
    """Ảnh đo: mỗi hướng phóng 8 lần, lưới 10 px, dấu neo (xanh lá), ngoi (đỏ), tay (xanh dương), elip bánh, lớp trước."""
    DO.mkdir(exist_ok=True)
    s = 8
    font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 11)
    for h, x in hinh.items():
        a = x["rgba"]
        H, W = a.shape[:2]
        im = Image.new("RGBA", ((W + 4) * s, (H + 4) * s), (235, 235, 235, 255))
        im.alpha_composite(Image.fromarray(a).resize((W * s, H * s), Image.NEAREST), (2 * s, 2 * s))
        ov = Image.new("RGBA", im.size)
        d = ImageDraw.Draw(ov)
        tm = np.zeros((H + 4, W + 4), bool)
        tm[2:-2, 2:-2] = x["truoc"]
        for yy, xx in zip(*np.where(tm)):
            d.rectangle((xx * s, yy * s, xx * s + s - 1, yy * s + s - 1), fill=(255, 0, 255, 40))
        for g in range(0, max(W, H) + 1, 5):
            c = (0, 0, 0, 90) if g % 10 == 0 else (0, 0, 0, 30)
            d.line(((g + 2) * s, 0, (g + 2) * s, im.height), fill=c)
            d.line((0, (g + 2) * s, im.width, (g + 2) * s), fill=c)
            if g % 10 == 0:
                d.text(((g + 2) * s + 1, 1), str(g), font=font, fill=(200, 0, 0, 255))
                d.text((1, (g + 2) * s + 1), str(g), font=font, fill=(200, 0, 0, 255))
        p = x["diem"]
        for k, mau in (("neo", (0, 160, 0, 255)), ("ngoi", (230, 0, 0, 255)), ("tay", (0, 60, 255, 255))):
            if p.get(k):
                cx, cy = (p[k][0] + 2) * s, (p[k][1] + 2) * s
                d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), outline=mau, width=3)
        for cx, cy, rx, ry in x["banh"]:
            d.ellipse(((cx - rx + 2) * s, (cy - ry + 2) * s, (cx + rx + 2) * s, (cy + ry + 2) * s), outline=(255, 140, 0, 255), width=2)
        im.alpha_composite(ov)
        im.save(DO / f"{id_}-{h}.png")


def main() -> None:
    moi, dsx = {}, {}
    for id_ in XE:
        moi[id_], dsx[id_] = dung_mot(id_)
        the(id_, dsx[id_]["xuong-trai"]["rgba"])
        if "--do" in sys.argv:
            anh_do(id_, dsx[id_])
        print(id_, {h: v["co"] for h, v in moi[id_]["huong"].items()})
    ghi_du_lieu(moi)
    anh_duyet(dsx)


if __name__ == "__main__":
    main()
