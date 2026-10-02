"""Xuất sinh vật: sheet AI trong sinh-vat/nguon -> x1, bóng, atlas trong sinh-vat/anh.

Nguồn duy nhất là sinh-vat/du-lieu.json: mỗi sinh vật có `dung` (sheet, ô, rộng x1 gồm viền 1 px mỗi bên).
Mỗi con: `pixelize` về (rộng - 2) px với bảng màu chung (viền 1 px thêm hai bên thành đúng rộng), sinh vật trong
SUA_X1 được sửa tay trên lưới trước khi kẻ viền, rồi ghi x1/<id>.png và bong/<id>.png (bóng một màu).
Con có `dung.xuatLai: false` (12 con đợt đầu, dựng bằng quy trình cũ) giữ nguyên x1, bóng, không xuất lại.
Atlas gom mọi x1 sinh vật vào anh/atlas/atlas.{png,json}; khung đã có giữ nguyên toạ độ.

Chạy: python sinh-vat/cong-cu/xuat_sinh_vat.py [id ...]   (không có id: mọi con được xuất lại, rồi đóng atlas)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import SINH_VAT  # noqa: E402
from xu_ly_sprite import BANG_CU, nearest_palette, pack_atlas, pixelize, tach_sheet, tai_bang_mau, them_vien  # noqa: E402

DU_LIEU = SINH_VAT / "du-lieu.json"
ANH = SINH_VAT / "anh"
MAU_BONG = (22, 38, 44, 235)  # bóng một màu #16262C cho mục chưa mở trong sổ cá, gallery
BANG_DOT3 = 104  # số màu `pixelize` dùng cho sheet đợt 3; màu nối sau đó chỉ để sửa tay (môi hồng đậm cá hường)
SHEET_BANG_DU = {"sheet-sinh-vat-11.webp", "sheet-sinh-vat-12.webp", "sheet-sinh-vat-13.webp", "sheet-sinh-vat-14.webp"}
NGUON_KEO_DOC = {"ca-lim-kim": 1.15}  # kéo ảnh nguồn theo chiều đứng trước khi thu: thân lìm kìm đầy hơn một chút


# ---------- sửa tay trên lưới x1 (hoa văn, râu, môi đặt từng ô) ----------

class LuoiX1:
    """Sửa tay một sinh vật trên lưới x1 trước khi kẻ viền: tô lại ô, thêm ô, nới khung; `sau_vien` là nét vẽ sau
    khi đã kẻ viền (râu mảnh 1 ô không có viền bao). Màu nào cũng về màu gần nhất của bảng màu chung."""

    def __init__(self, a: np.ndarray, bang: np.ndarray) -> None:
        self.a, self.bang, self.sau = a.copy(), bang, []

    @property
    def dac(self) -> np.ndarray:
        return self.a[..., 3] == 255

    @property
    def luoi(self) -> tuple[np.ndarray, np.ndarray]:
        return np.mgrid[0:self.a.shape[0], 0:self.a.shape[1]]

    def mau(self, rgb: tuple[int, int, int]) -> np.ndarray:
        return nearest_palette(np.array([[rgb]], np.float32), self.bang)[0, 0]

    def to(self, m: np.ndarray, rgb: tuple[int, int, int]) -> None:
        self.a[m & self.dac, :3] = self.mau(rgb)

    def them(self, m: np.ndarray, rgb: tuple[int, int, int]) -> None:
        self.a[m, :3] = self.mau(rgb)
        self.a[m, 3] = 255

    def sau_vien(self, m: np.ndarray, rgb: tuple[int, int, int]) -> None:
        self.sau.append((m, self.mau(rgb)))

    def mo_rong(self, tren: int = 0, duoi: int = 0, trai: int = 0, phai: int = 0) -> None:
        """Nới khung (ô trong suốt) để thêm phần nhô ra như môi, râu."""
        self.a = np.pad(self.a, ((tren, duoi), (trai, phai), (0, 0)))
        self.sau = [(np.pad(m, ((tren, duoi), (trai, phai))), c) for m, c in self.sau]

    def bien_cot(self) -> tuple[np.ndarray, np.ndarray]:
        """Hàng đặc trên cùng và dưới cùng của từng cột (-1 nếu cột trống)."""
        d = self.dac
        co = d.any(0)
        tren = np.where(co, np.argmax(d, 0), -1)
        duoi = np.where(co, d.shape[0] - 1 - np.argmax(d[::-1], 0), -1)
        return tren, duoi

    def nen(self, m: np.ndarray) -> np.ndarray:
        """Màu trung vị của các ô đặc trong m."""
        return np.median(self.a[m & self.dac][:, :3].astype(np.float32), 0)

    def duong(self, diem: list[tuple[int, int]]) -> np.ndarray:
        """Nét 1 ô liền (8 hướng) qua các điểm (x, y)."""
        o = np.zeros(self.a.shape[:2], bool)
        for (x0, y0), (x1, y1) in zip(diem, diem[1:]):
            n = max(abs(x1 - x0), abs(y1 - y0)) + 1
            xs, ys = np.round(np.linspace(x0, x1, n)).astype(int), np.round(np.linspace(y0, y1, n)).astype(int)
            ok = (xs >= 0) & (xs < o.shape[1]) & (ys >= 0) & (ys < o.shape[0])
            o[ys[ok], xs[ok]] = True
        return o

    def to_bac(self, m: np.ndarray, tong: int | list[tuple[int, int, int]], sigma: float = 1.0,
               ti_le: tuple[float, ...] | None = None) -> None:
        """Tô lại các ô trong m thành vài bậc màu phẳng (tối -> sáng) theo độ sáng đã làm mượt, giữ khối sáng tối
        của ảnh gốc nhưng bỏ lốm đốm. `tong` là danh sách màu từ tối tới sáng, hoặc số bậc (màu mỗi bậc là màu
        trung vị của chính các ô thuộc bậc đó, giữ sắc gốc). `ti_le`: phần diện tích mỗi bậc (mặc định chia đều)."""
        m = m & self.dac
        sang = self.a[..., :3].astype(np.float32) @ np.array([0.3, 0.59, 0.11], np.float32)
        mm = m.astype(np.float32)
        muot = ndimage.gaussian_filter(sang * mm, sigma) / np.maximum(ndimage.gaussian_filter(mm, sigma), 1e-6)
        n = tong if isinstance(tong, int) else len(tong)
        moc = np.cumsum(ti_le)[:-1] / np.sum(ti_le) if ti_le else np.linspace(0, 1, n + 1)[1:-1]
        bac = np.digitize(muot, np.quantile(muot[m], moc))
        mau = [tuple(int(v) for v in self.nen(m & (bac == i))) for i in range(n)] if isinstance(tong, int) else tong
        for i, c in enumerate(mau):
            self.to(m & (bac == i), c)


def _toi(c: np.ndarray, k: float) -> tuple[int, int, int]:
    return tuple(int(v) for v in np.clip(np.asarray(c, np.float32) * k, 0, 255))


def _tim_mat(l: LuoiX1, tu: float, den: float) -> tuple[int, int]:
    """Ô tối nhất (con ngươi) trong phần lõi thân, cột từ tỉ lệ `tu` tới `den` của chiều rộng; gọi trước khi tô bậc."""
    _, xx = l.luoi
    w = l.a.shape[1]
    sang = l.a[..., :3].astype(np.float32) @ np.array([0.3, 0.59, 0.11], np.float32)
    m = ndimage.binary_erosion(l.dac) & (xx >= tu * w) & (xx <= den * w)
    y, x = np.unravel_index(np.argmin(np.where(m, sang, 1e9)), m.shape)
    return int(x), int(y)


def _ve_mat(l: LuoiX1, x: int, y: int, co: int = 2) -> None:
    """Mắt: con ngươi nâu đen co x co, góc trên phía trước là một ô sáng (co = 2); co = 1 chỉ một ô nâu đen."""
    m = np.zeros_like(l.dac)
    m[y:y + co, x:x + co] = True
    l.to(m, (63, 29, 16))
    if co > 1:
        m[:] = False
        m[y, x + co - 1] = True
        l.to(m, (253, 230, 154))


def _do_bong(l: LuoiX1, m: np.ndarray, tong: list[tuple[int, int, int]], moc: list[float]) -> None:
    """Đổ bóng theo chiều dọc trong từng cột của m: ô ở tỉ lệ độ cao dưới moc[0] lấy tong[0] (lưng), ... (bụng)."""
    m = m & l.dac
    yy, _ = l.luoi
    co = m.any(0)
    tren = np.where(co, np.argmax(m, 0), 0)
    duoi = np.where(co, m.shape[0] - 1 - np.argmax(m[::-1], 0), 0)
    t = (yy - tren) / np.maximum(duoi - tren + 1, 1)
    bac = np.digitize(t, moc)
    for i, c in enumerate(tong):
        l.to(m & (bac == i), c)


def _cach_xa(dom: np.ndarray, o: np.ndarray) -> bool:
    """Ô mới o không chạm (8 hướng) đốm nào đã có."""
    return not (ndimage.binary_dilation(dom, structure=np.ones((3, 3), bool)) & o).any()


def sua_ba_ba(l: LuoiX1) -> None:
    """Mai: phần đặc dày nhất (bỏ đầu, cổ, chân), tô phẳng một màu mai; mép mai mềm sáng hơn mai một tông. Đốm tối hơn
    mai rải tự nhiên: lưới thưa 4 ô xê dịch ngẫu nhiên 1 ô (hạt cố định nên xuất lại y nguyên), cỡ 1 ô hoặc 2 ô
    ngang, dọc lẫn nhau, càng ra mép càng thưa, không đốm nào chạm nhau. Đầu, cổ, chân tô phẳng 3 bậc, mắt một ô."""
    mx, my = _tim_mat(l, 0.82, 0.97)
    loi = ndimage.binary_erosion(l.dac, iterations=5)
    nhan, n = ndimage.label(loi)
    loi = nhan == 1 + int(np.argmax(ndimage.sum(loi, nhan, range(1, n + 1))))
    mai = ndimage.binary_dilation(loi, iterations=5) & l.dac
    mep = mai & ~ndimage.binary_erosion(mai, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    nen = l.nen(mai & ~mep)
    l.to(mai & ~mep, _toi(nen, 1.0))
    l.to(mep, _toi(nen, 1.25))
    trong = ndimage.binary_erosion(mai, iterations=2)
    xa = ndimage.distance_transform_edt(mai)
    rng = np.random.default_rng(3)
    dom = np.zeros_like(l.dac)
    ys, xs = np.nonzero(trong)
    for hang, gy in enumerate(range(ys.min(), ys.max() + 1, 4)):
        for gx in range(xs.min() + 2 * (hang % 2), xs.max() + 1, 4):
            x, y = gx + int(rng.integers(-1, 2)), gy + int(rng.integers(-1, 2))
            kieu = int(rng.integers(0, 3))
            if rng.random() > 0.2 + 0.8 * xa[y, x] / xa.max():
                continue
            o = np.zeros_like(l.dac)
            o[y, x] = True
            if kieu == 1:
                o[y, x + 1] = True
            elif kieu == 2:
                o[y + 1, x] = True
            if (o & ~trong).any() or not _cach_xa(dom, o):
                continue
            dom |= o
    l.to(dom, _toi(nen, 0.6))
    l.to_bac(l.dac & ~mai, 3, 0.8)
    _ve_mat(l, mx, my, 1)


def sua_chach_lau(l: LuoiX1) -> None:
    """Đuôi: cắt dáng đoạn đuôi (từ mút tới 18% chiều dài) để không cột nào cao hơn cột phía trước nó, mút vát tròn
    2 cột, nên đuôi thuôn nhỏ, tròn đầu, liền thân (bỏ khối phình). Nền vàng nâu phẳng 4 bậc; hoa văn lưới nâu đậm 1 ô
    liền mạch trên lưng và hông (bụng để sáng): nút lưới hình thoi cách 6 ô, mỗi nút xê dịch ngẫu nhiên 1 ô (hạt cố
    định) rồi nối nút bằng nét 1 ô nên ô lưới lệch nhẹ, bớt cứng. Vây lưng và vây hậu môn thấp: hàng ô trên cùng và
    dưới cùng của nửa sau thân (2 hàng khi thân cao từ 10 ô) màu vây có tia 1 ô cách 3 cột, nối vào đuôi (4 cột cuối
    cùng màu vây). Gai lưng nhỏ chỉ ở nửa trước, trước vây lưng; mắt đặt lại."""
    mx, my = _tim_mat(l, 0.8, 0.95)
    tren, duoi = l.bien_cot()
    h, w = l.dac.shape
    x0, xr = int(np.nonzero(tren >= 0)[0].min()), round(0.18 * w)
    for x in range(xr - 1, x0 - 1, -1):
        tren[x], duoi[x] = max(tren[x], tren[x + 1]), min(duoi[x], duoi[x + 1])
    for x, bot in ((x0, 2), (x0 + 1, 1)):
        tren[x], duoi[x] = tren[x] + (bot + 1) // 2, duoi[x] - bot // 2
    yy, xx = l.luoi
    l.a[(xx < xr) & ((yy < tren) | (yy > duoi)), 3] = 0
    l.a[~l.dac, :3] = 0
    l.to_bac(l.dac, [(193, 139, 76), (238, 171, 71), (250, 198, 86), (239, 209, 155)], 1.2)
    tren, duoi = l.bien_cot()
    than = np.zeros_like(l.dac)
    for x in range(int(0.12 * w), int(0.82 * w)):
        if tren[x] >= 0:
            than[tren[x]:tren[x] + max(1, round(0.62 * (duoi[x] - tren[x] + 1))), x] = True
    rng = np.random.default_rng(5)
    nut = {(a, b): (3 * a + int(rng.integers(-1, 2)), 3 * b + int(rng.integers(-1, 2)))
           for a in range(-1, w // 3 + 2) for b in range(-1, h // 3 + 2) if (a + b) % 2 == 0}
    luoi = np.zeros_like(l.dac)
    for (a, b), p in nut.items():
        for q in (nut.get((a + 1, b + 1)), nut.get((a + 1, b - 1))):
            if q:
                luoi |= l.duong([p, q])
    l.to(than & luoi, (104, 51, 33))
    xg = round(0.56 * w)  # đầu trước vây lưng, vây hậu môn
    vay = np.zeros_like(l.dac)
    for x in range(x0, xg + 1):
        if x < x0 + 4:
            vay[tren[x]:duoi[x] + 1, x] = True
            continue
        n = 2 if duoi[x] - tren[x] + 1 >= 10 and x < xg - 2 else 1
        vay[tren[x]:tren[x] + n, x] = vay[duoi[x] - n + 1:duoi[x] + 1, x] = True
    l.to(vay, (238, 171, 71))
    l.to(vay & (xx % 3 == 0) & (xx >= x0 + 4), (193, 139, 76))
    gai = np.zeros_like(l.dac)
    for x in range(xg + 2, int(0.82 * w), 3):
        if tren[x] > 0:
            gai[tren[x] - 1, x] = True
    l.them(gai, (104, 51, 33))
    _ve_mat(l, mx - 1, my - 1)


def sua_bong_tuong(l: LuoiX1) -> None:
    """Nền vàng nâu phẳng 4 bậc; 4 mảng yên ngựa nâu đậm rõ khối từ lưng xuống hông (giữa mảng sâu, hai mép nông như
    yên ngựa); mắt lồi trên đỉnh đầu; miệng rộng có vạch miệng chúi xuống."""
    l.to_bac(l.dac, [(153, 94, 28), (193, 139, 76), (238, 171, 71), (239, 209, 155)], 1.5, (0.3, 0.32, 0.26, 0.12))
    tren, duoi = l.bien_cot()
    w = l.a.shape[1]
    yen = np.zeros_like(l.dac)
    for giua, sau in ((0.2, (0.3, 0.42, 0.42, 0.3)), (0.36, (0.32, 0.46, 0.55, 0.55, 0.46, 0.32)),
                      (0.52, (0.32, 0.46, 0.55, 0.55, 0.46, 0.32)), (0.67, (0.3, 0.42, 0.42, 0.3))):
        x0 = round(giua * w) - len(sau) // 2
        for x, k in zip(range(x0, x0 + len(sau)), sau):
            if tren[x] >= 0:
                yen[tren[x]:tren[x] + max(2, round(k * (duoi[x] - tren[x] + 1))), x] = True
    l.to(yen, (104, 51, 33))
    xf = int(np.nonzero(tren >= 0)[0].max())
    xm = xf - 7  # mắt: khối 4x3 nhô 1 ô trên đỉnh đầu, con ngươi 2x2
    ym = int(tren[xm - 1:xm + 3].min()) - 1
    if ym < 0:
        l.mo_rong(tren=-ym)
        tren, duoi, ym = tren - ym, duoi - ym, 0
    mat = np.zeros_like(l.dac)
    mat[ym:ym + 3, xm - 1:xm + 3] = True
    mat[ym, xm - 1] = mat[ym, xm + 2] = False
    l.them(mat, (239, 209, 155))
    con = np.zeros_like(l.dac)
    con[ym + 1:ym + 3, xm:xm + 2] = True
    l.to(con, (63, 29, 16))
    ys = np.nonzero(l.dac[:, xf])[0]
    yk = int(ys[len(ys) // 2])
    l.to(l.duong([(xf, yk), (xf - 3, yk + 1), (xf - 7, yk + 2)]), (104, 51, 33))


def sua_leo(l: LuoiX1) -> None:
    """Thân xám hồng phẳng 5 bậc, mắt đặt lại; miệng rộng rõ. Râu dài 1 ô mọc từ khoé miệng, chạy ra sau sát dọc má
    (dốc nhẹ xuống, luôn trong thân, cách viền bụng ít nhất 1 ô) tới gốc vây ngực; hai râu cằm ngắn 3 ô dưới cằm."""
    l.to_bac(l.dac, 5, 0.8)
    tren, duoi = l.bien_cot()
    xf = int(np.nonzero(tren >= 0)[0].max())
    ym = int(tren[xf] + round(0.6 * (duoi[xf] - tren[xf])))
    xk = xf - 7  # khoé miệng
    _ve_mat(l, xf - 9, int(tren[xf - 9]) + 3)
    l.to(l.duong([(xf, ym), (xk, ym)]), (62, 40, 36))
    diem = [(xk - 1, ym + 1), (xk - 5, ym + 2), (xk - 10, ym + 3), (xk - 15, ym + 5)]
    diem = [(x, min(y, int(duoi[x]) - 2)) for x, y in diem]
    rau = (66, 52, 46)
    l.to(l.duong(diem), (92, 79, 61))  # sáng hơn vạch miệng để râu tách khỏi miệng
    l.mo_rong(duoi=max(0, int(duoi[xf - 5:xf].max()) + 5 - (l.a.shape[0] - 1)))
    for x in (xf - 2, xf - 4):
        l.sau_vien(l.duong([(x, duoi[x] + 2), (x, duoi[x] + 3), (x - 1, duoi[x] + 4)]), rau)


def _dom_cuom(l: LuoiX1, x: int, y_day: int, co: int) -> None:
    """Một đốm cườm: lõi nâu đen co x co, vòng trắng sáng 1 ô (bỏ 4 góc), đáy vòng ở hàng y_day."""
    n = co + 2
    y0 = y_day - n + 1
    vong = np.zeros_like(l.dac)
    vong[y0:y0 + n, x - 1:x - 1 + n] = True
    for gx, gy in ((x - 1, y0), (x + co, y0), (x - 1, y0 + n - 1), (x + co, y0 + n - 1)):
        vong[gy, gx] = False
    loi = np.zeros_like(l.dac)
    loi[y0 + 1:y0 + 1 + co, x:x + co] = True
    l.to(vong & ~loi, (246, 242, 232))
    l.to(loi, (44, 34, 32))


def sua_that_lat(l: LuoiX1) -> None:
    """Thân bạc 2 tông (lưng đậm), mắt đặt lại; nửa sau thân thon nhọn về đuôi (dáng ảnh gốc sinh lại). Vây hậu môn
    là dải vây nhạt hơn thân dọc mép bụng từ giữa thân tới đuôi (cao 2-4 ô, đầu dải vát), tia vây 1 ô cách 4 cột, liền
    vây đuôi nhỏ nhọn (4 cột cuối cùng màu vây). 5 đốm cườm đen viền trắng ở nửa sau thân, ngay trên dải vây, nhỏ dần
    về phía đuôi."""
    mx, my = _tim_mat(l, 0.82, 0.97)
    tren, duoi = l.bien_cot()
    _, xx = l.luoi
    w = l.a.shape[1]
    xd = int(np.nonzero(tren >= 0)[0].min())  # mút đuôi
    xg = round(0.56 * w)  # đầu trước dải vây hậu môn
    vay = np.zeros_like(l.dac)
    dinh_vay = {}
    for x in range(xd, xg + 1):
        cao = int(duoi[x] - tren[x] + 1)
        hv = cao if x < xd + 4 else int(np.clip(round(0.3 * cao), 2, 4))
        hv = min(hv, max(1, xg + 1 - x))  # vát đầu trước dải
        vay[duoi[x] - hv + 1:duoi[x] + 1, x] = True
        dinh_vay[x] = int(duoi[x] - hv + 1)
    _do_bong(l, l.dac & ~vay, [(128, 134, 117), (174, 165, 154)], [0.38])
    l.to(vay, (211, 208, 204))
    l.to(vay & (xx % 4 == 0) & (xx >= xd + 4), (174, 165, 154))
    _ve_mat(l, mx, my - 1)
    for gx, co in ((0.5, 2), (0.41, 2), (0.32, 2), (0.24, 1), (0.17, 1)):
        x = round(gx * w)
        _dom_cuom(l, x, min(dinh_vay[c] for c in range(x - 1, x + co + 1)) - 1, co)


def sua_huong(l: LuoiX1) -> None:
    """Vây (vây lưng, vây hậu môn dài, vây đuôi, vây ngực) tách theo màu ảnh gốc: vây hồng cam đậm (R - G đã làm mượt
    từ 72 trở lên, trước vùng đầu), phần còn lại là thân. Thân đổ bóng 3 tông: lưng hồng, giữa hồng nhạt, bụng kem.
    Vây hồng đậm hơn thân, tia vây 1 ô đậm hơn nữa (tia dọc cách 3 cột; vây đuôi tia ngang cách 3 hàng). Mắt to: vòng
    vàng 4x4 bỏ góc, con ngươi 2x2 có điểm sáng. Môi dày chu ra 2 ô trước mõm, 3 ô cao, hồng đậm (màu nối thêm cuối
    bảng)."""
    mx, my = _tim_mat(l, 0.7, 0.92)
    yy, xx = l.luoi
    w = l.a.shape[1]
    do = l.a[..., 0].astype(np.float32) - l.a[..., 1].astype(np.float32)
    mm = l.dac.astype(np.float32)
    do = ndimage.gaussian_filter(do * mm, 0.7) / np.maximum(ndimage.gaussian_filter(mm, 0.7), 1e-6)
    vay = l.dac & (do >= 72) & (xx < 0.72 * w)
    nhan, n = ndimage.label(vay)
    vay = np.isin(nhan, [i + 1 for i, s in enumerate(ndimage.sum(vay, nhan, range(1, n + 1))) if s >= 4])
    vay = ndimage.binary_closing(vay, structure=np.ones((3, 3), bool)) & l.dac
    than = l.dac & ~vay
    nhan, n = ndimage.label(than)
    than = np.isin(nhan, [i + 1 for i, s in enumerate(ndimage.sum(than, nhan, range(1, n + 1))) if s >= 6])
    vay = l.dac & ~than
    tren, duoi = l.bien_cot()
    cao = np.where(tren >= 0, duoi - tren + 1, 999)
    xt = 2 + int(np.argmin(cao[2:round(0.3 * w)]))  # gốc đuôi: cột thấp nhất (cuống đuôi)
    _do_bong(l, than, [(247, 149, 151), (252, 188, 179), (253, 228, 194)], [0.3, 0.78])
    l.to(vay, (212, 106, 126))
    l.to(vay & (((xx % 3 == 0) & (xx > xt)) | ((yy % 3 == 0) & (xx <= xt))), (180, 70, 100))
    vong = np.zeros_like(l.dac)
    vong[my - 2:my + 2, mx - 2:mx + 2] = True
    for gx, gy in ((mx - 2, my - 2), (mx + 1, my - 2), (mx - 2, my + 1), (mx + 1, my + 1)):
        vong[gy, gx] = False
    l.to(vong, (238, 171, 71))
    _ve_mat(l, mx - 1, my - 1)
    l.mo_rong(phai=2)
    tren, duoi = l.bien_cot()
    xf = int(np.nonzero(tren >= 0)[0].max())
    ys = np.nonzero(l.dac[:, xf])[0]
    ym = int(ys[len(ys) // 2])
    moi = np.zeros_like(l.dac)
    moi[ym - 1:ym + 2, xf - 1:xf + 3] = True
    moi[ym - 1, xf + 2] = moi[ym + 1, xf + 2] = False
    l.them(moi, (180, 70, 100))
    l.to(l.duong([(xf, ym), (xf + 2, ym)]), (148, 70, 64))


def sua_lim_kim(l: LuoiX1) -> None:
    """Thân phẳng 5 bậc (bỏ lốm đốm xanh rêu), mắt đặt lại; mỏ kim hàm dưới, vây lưng lùi sau giữ nguyên dáng."""
    mx, my = _tim_mat(l, 0.55, 0.8)
    l.to_bac(l.dac, 5, 0.8)
    _ve_mat(l, mx, my - 1)


SUA_X1 = {  # sinh vật cần đặt tay hoa văn, râu, môi trên lưới x1
    "ba-ba": sua_ba_ba,
    "ca-chach-lau": sua_chach_lau,
    "ca-bong-tuong": sua_bong_tuong,
    "ca-leo": sua_leo,
    "ca-that-lat": sua_that_lat,
    "ca-huong": sua_huong,
    "ca-lim-kim": sua_lim_kim,
}


def bong_mot_mau(x1: Image.Image) -> Image.Image:
    a = np.zeros((x1.height, x1.width, 4), np.uint8)
    a[np.array(x1)[..., 3] > 0] = MAU_BONG
    return Image.fromarray(a, "RGBA")


def doc_du_lieu() -> dict[str, dict]:
    return json.loads(DU_LIEU.read_text(encoding="utf-8"))


def xuat_sinh_vat(ten_xuat: list[str] | None = None) -> dict[str, Image.Image]:
    """Xuất x1 và bóng cho các con trong `ten_xuat` (mặc định mọi con không khoá `xuatLai`). Sinh vật từ sheet trong
    SHEET_BANG_DU dùng 104 màu đầu của bảng chung, các con trước đó dùng BANG_CU màu đầu như lúc xuất. Con có trong
    SUA_X1 được sửa tay trên lưới trước khi kẻ viền (có thể nới khung nên rộng hơn `rongX1`)."""
    du_lieu = doc_du_lieu()
    bang = tai_bang_mau()
    cache: dict[str, list[Image.Image]] = {}
    ra = {}
    for ten in ten_xuat or [t for t, v in du_lieu.items() if v["dung"].get("xuatLai", True)]:
        d = du_lieu[ten]["dung"]
        if not d.get("xuatLai", True):
            raise ValueError(f"{ten}: x1 đã khoá (dung.xuatLai false), không xuất lại")
        sheet, o, rong = d["sheet"], d["o"], d["rongX1"]
        if sheet not in cache:
            cache[sheet] = tach_sheet(sheet)
        src = cache[sheet][o]
        if src is None:
            raise ValueError(f"{sheet} ô {o} ({ten}) trống")
        if ten in NGUON_KEO_DOC:
            src = src.resize((src.width, round(src.height * NGUON_KEO_DOC[ten])), Image.Resampling.BICUBIC)
        b = bang[:BANG_DOT3] if sheet in SHEET_BANG_DU else bang[:BANG_CU]
        if ten in SUA_X1:
            luoi = LuoiX1(np.array(pixelize(src, rong - 2, b, outline=False)), bang)
            SUA_X1[ten](luoi)
            a = them_vien(luoi.a)
            for m, c in luoi.sau:
                m = np.pad(m, 1)
                a[m, :3] = c
                a[m, 3] = 255
            x1 = Image.fromarray(a, "RGBA")
        else:
            x1 = pixelize(src, rong - 2, b)
        assert x1.width >= rong, (ten, x1.width, rong)
        for thu_muc, anh in (("x1", x1), ("bong", bong_mot_mau(x1))):
            (ANH / thu_muc).mkdir(parents=True, exist_ok=True)
            anh.save(ANH / thu_muc / f"{ten}.png")
        ra[ten] = x1
    return ra


def dong_atlas(xep_lai: set[str] | frozenset[str] = frozenset()) -> None:
    """Đóng atlas từ x1 của mọi sinh vật trong du-lieu.json. Khung đã có trong atlas.json (cùng cỡ, không nằm trong
    `xep_lai`) giữ nguyên toạ độ, các khung còn lại xếp nối xuống dưới, nên thêm hay sửa sinh vật không làm xê dịch
    khung cũ."""
    thu_muc = ANH / "atlas"
    thu_muc.mkdir(parents=True, exist_ok=True)
    x1 = {ten: Image.open(ANH / "x1" / f"{ten}.png").convert("RGBA") for ten in sorted(doc_du_lieu())}
    js = thu_muc / "atlas.json"
    cu = json.loads(js.read_text(encoding="utf-8"))["frames"] if js.exists() else {}
    giu = {ten: v["frame"] for ten, v in cu.items()
           if ten in x1 and ten not in xep_lai and x1[ten].size == (v["frame"]["w"], v["frame"]["h"])}
    pack_atlas(x1, thu_muc / "atlas.png", js, giu=giu)


if __name__ == "__main__":
    xuat_sinh_vat(sys.argv[1:] or None)
    dong_atlas()
