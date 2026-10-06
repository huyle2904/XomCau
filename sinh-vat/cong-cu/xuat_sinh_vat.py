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
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import SINH_VAT  # noqa: E402
from xu_ly_sprite import BANG_CU, nearest_palette, pack_atlas, pixelize, tach_sheet, tai_bang_mau, them_vien  # noqa: E402

DU_LIEU = SINH_VAT / "du-lieu.json"
ANH = SINH_VAT / "anh"
MAU_BONG = (22, 38, 44, 235)  # bóng một màu #16262C cho mục chưa mở trong sổ cá, gallery
BANG_DOT3 = 104  # số màu `pixelize` dùng cho sheet đợt 3; màu nối sau đó chỉ để sửa tay (môi hồng đậm cá hường)
SHEET_BANG_DU = {"sheet-sinh-vat-11.webp", "sheet-sinh-vat-12.webp", "sheet-sinh-vat-13.webp", "sheet-sinh-vat-14.webp",
                 "sheet-sinh-vat-15.webp", "sheet-sinh-vat-16.webp", "sheet-sinh-vat-17.webp", "sheet-sinh-vat-18.webp",
                 "sheet-sinh-vat-19.webp", "sheet-le-hoi.webp", "sheet-sinh-vat-20.webp",
                 *(f"sheet-mo-rong-{n}.webp" for n in range(1, 7)), "sheet-mo-rong-duoi.webp",
                 "sheet-mo-rong-ngoc.webp", "sheet-mo-rong-nam-cheo.webp",
                 *(f"sheet-mo-rong-dot-2-{nhom}-{n}.webp" for nhom in ("that", "khe") for n in (1, 2))}
NGUON_KEO_DOC = {"ca-lim-kim": 1.15}  # kéo ảnh nguồn theo chiều đứng trước khi thu: thân lìm kìm đầy hơn một chút
# làm mượt ảnh nguồn (Gauss trên màu đã nhân alpha, bán kính = hệ số x cỡ một ô x1) trước khi thu: sheet đợt 9 vẽ vảy
# chi tiết, thu thẳng ra lốm đốm; mượt rồi thu thì giữ khối đổ bóng như cá mè vinh
NGUON_MUOT = {i: 0.45 for i in ("ca-he-vang", "ca-tai-tuong", "ca-sac-diep", "ca-me-trang", "ca-mai-soc",
                                "ca-troi-viet", "ca-chot", "ca-lang-cham", "tep-rau-thong")}


def lam_muot(src: Image.Image, k: float) -> Image.Image:
    a = np.array(src.convert("RGBA")).astype(np.float32)
    al = a[..., 3:4] / 255
    mau = ndimage.gaussian_filter(a[..., :3] * al, (k, k, 0))
    am = ndimage.gaussian_filter(al, (k, k, 0))
    rgb = np.where(am > 1e-3, mau / np.maximum(am, 1e-3), 0)
    return Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), a[..., 3:4]], -1).astype(np.uint8), "RGBA")


# ---------- sửa tay trên lưới x1 (hoa văn, râu, môi đặt từng ô) ----------

class LuoiX1:
    """Sửa tay một sinh vật trên lưới x1 trước khi kẻ viền: tô lại ô, thêm ô, nới khung; `sau_vien` là nét vẽ sau
    khi đã kẻ viền (râu mảnh 1 ô không có viền bao). Màu nào cũng về màu gần nhất của bảng màu chung."""

    def __init__(self, a: np.ndarray, bang: np.ndarray, nguon: Image.Image | None = None) -> None:
        # nguon: ảnh ô sheet trước khi thu về x1 (để chia vùng theo màu gốc)
        self.a, self.bang, self.sau, self.nguon = a.copy(), bang, [], nguon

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
        if not m.any():
            return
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


def _da_giac(l: LuoiX1, diem: list[tuple[float, float]]) -> np.ndarray:
    """Mặt nạ đa giác, đỉnh tính bằng phần của khung (0..1)."""
    h, w = l.a.shape[:2]
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).polygon([(round(px * (w - 1)), round(py * (h - 1))) for px, py in diem], fill=1)
    return np.array(im, bool)


def _hinh(l: LuoiX1, mau_ve: list[str], cx: int, cy: int) -> np.ndarray:
    """Ô 'X' của mẫu (mỗi dòng một hàng) đặt giữa tại ô (cx, cy)."""
    m = np.zeros(l.a.shape[:2], bool)
    for dy, hang in enumerate(mau_ve):
        for dx, c in enumerate(hang):
            if c == "X":
                m[cy - len(mau_ve) // 2 + dy, cx - len(hang) // 2 + dx] = True
    return m


def sua_lau_kieng(l: LuoiX1) -> None:
    """Thân (đa giác tay theo dáng ảnh gốc) đổ bóng 3 tông nâu sô-cô-la, bụng sáng; vây (vây buồm, vây đuôi, vây ngực,
    vây bụng, vây mỡ) nâu đậm một tông, ranh vây sát thân là nét nâu than 1 ô. Đốm báo vàng nâu so le: hàng cách 2,
    cột cách 4, xê dịch ngẫu nhiên 1 ô (hạt cố định), trên thân có đốm 2 ô ngang, không đốm nào chạm nhau hay chạm mép.
    Mắt nhỏ trên cao: vòng kem chữ thập, con ngươi nâu than; miệng giác hút và 2 râu ngắn dưới mõm giữ dáng ảnh gốc."""
    tren, _ = l.bien_cot()
    h, w = l.dac.shape
    xf = int(np.nonzero(tren >= 0)[0].max())
    than = _da_giac(l, [(0.19, 0.5), (0.4, 0.46), (0.72, 0.42), (0.85, 0.47), (0.94, 0.56), (1.0, 0.64), (1.0, 0.72),
                        (0.9, 0.74), (0.72, 0.76), (0.42, 0.76), (0.19, 0.7)]) & l.dac
    vay = l.dac & ~than
    _do_bong(l, than, [(73, 50, 34), (111, 83, 58), (122, 94, 36)], [0.5, 0.82])
    l.to(vay, (61, 47, 32))
    ranh = vay & ndimage.binary_dilation(than, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    l.to(ranh, (42, 26, 20))
    xe = xf - 7
    ye = int(tren[xe]) + 2
    trong = ndimage.binary_erosion(l.dac) & ~ranh
    rng = np.random.default_rng(7)
    dom = np.zeros_like(l.dac)
    for hang, gy in enumerate(range(1, h, 2)):
        for gx in range((hang % 2) * 2, w, 4):
            x = gx + int(rng.integers(-1, 2))
            if not 0 <= x < w or abs(x - xe) + abs(gy - ye) <= 3:
                continue
            o = np.zeros_like(l.dac)
            o[gy, x] = True
            if than[gy, x] and rng.random() < 0.4 and x + 1 < w:
                o[gy, x + 1] = True
            if (o & ~trong).any() or not _cach_xa(dom, o):
                continue
            dom |= o
    l.to(dom, (238, 171, 71))
    l.to(_hinh(l, [".X.", "XXX", ".X."], xe, ye), (239, 209, 155))
    l.to(_hinh(l, ["X"], xe, ye), (42, 26, 20))


def sua_dong_xu(l: LuoiX1) -> None:
    """Vẽ lại bằng hình tròn sạch cỡ khung ảnh gốc (mép ảnh gốc lổn nhổn vì sao lấp lánh và rêu): mặt xu lệch phải 1 ô
    nên mép dày lộ bên trái (xu hơi nghiêng như ảnh gốc); vành nổi sáng nửa trên trái, tối nửa dưới phải; rãnh trong
    vành; mặt xu 2 tông; hoa sen nổi giữa mặt có bóng dưới phải; hai đốm rêu xanh trên vành."""
    h, w = l.dac.shape
    yy, xx = l.luoi
    r = min(h, w) / 2
    cx, cy = (w - 1) / 2, (h - 1) / 2
    xu = (xx - cx) ** 2 + (yy - cy) ** 2 <= (r - 0.3) ** 2
    l.a[..., 3] = 0
    l.them(xu, (205, 107, 18))
    fx = cx + 1.0
    kc = np.sqrt((xx - fx) ** 2 + (yy - cy) ** 2)
    mat = xu & (kc <= r - 1.3)
    sang = (xx - fx) + (yy - cy) < -1
    l.to(mat & (kc > r - 3.3) & sang, (253, 230, 154))
    l.to(mat & (kc > r - 3.3) & ~sang, (250, 162, 53))
    l.to(mat & (kc > r - 4.3) & (kc <= r - 3.3), (205, 107, 18))
    trong = mat & (kc <= r - 4.3)
    sang_mat = (xx - fx) * 0.8 + (yy - cy) < -2
    l.to(trong & sang_mat, (255, 214, 64))
    l.to(trong & ~sang_mat, (250, 162, 53))
    sen = _hinh(l, ["...X...", "..XXX..", "X.XXX.X", "XX.X.XX", ".XXXXX."], int(round(fx)), int(round(cy)) + 1)
    bong = (np.roll(sen, (1, 1), (0, 1)) | np.roll(sen, 1, 1)) & ~sen & trong
    l.to(bong, (205, 107, 18))
    l.to(sen, (253, 230, 154))
    reu = np.zeros_like(l.dac)
    reu[int(cy - 0.62 * r), int(fx + 0.55 * r):int(fx + 0.55 * r) + 2] = True
    reu[int(cy + 0.4 * r):int(cy + 0.4 * r) + 2, int(cx - r) + 1] = True
    l.to(reu, (86, 154, 90))


SO_3X5 = {"0": ["XXX", "X.X", "X.X", "X.X", "XXX"], "2": ["XXX", "..X", "XXX", "X..", "XXX"],
          "3": ["XXX", "..X", "XXX", "..X", "XXX"], "5": ["XXX", "X..", "XXX", "..X", "XXX"],
          "6": ["XXX", "X..", "XXX", "X.X", "XXX"], "8": ["XXX", "X.X", "XXX", "X.X", "XXX"]}


def sua_ve_so(l: LuoiX1) -> None:
    """Vẽ lại thẳng (ảnh gốc nghiêng chín độ, thu ra x1 thành mép bậc thang và số nhoè): tờ vé rộng như khung, cao 16 ô,
    góc trên phải rách răng cưa. Giấy hồng phấn, mép trên trái sáng, mép dưới phải và chỗ rách tối; khung xanh trong
    mép 1 ô (đứt ở chỗ rách); dải tiêu đề hồng đậm có hai vạch đỏ ("XỔ SỐ"); số 250683 như ảnh gốc, chữ số 3x5 ô
    cách 1 ô; vài ô vệt nước loang."""
    h, w = 16, l.a.shape[1]
    l.a = np.zeros((h, w, 4), np.uint8)
    yy, xx = l.luoi
    ve = np.ones((h, w), bool)
    for y in range(5):
        ve[y, w - 6 + y + (y % 2):] = False
    l.them(ve, (252, 188, 179))
    rach = (xx >= w - 7) & (yy <= 5)
    sat_rach = ve & ~ndimage.binary_erosion(ve, structure=np.ones((3, 3), bool), border_value=1)
    trong_mep = (yy >= 1) & (yy <= h - 2) & (xx >= 1) & (xx <= w - 2)
    khung = ve & trong_mep & ((yy == 1) | (yy == h - 2) | (xx == 1) | (xx == w - 2)) & ~sat_rach
    l.to(khung, (91, 140, 226))
    l.to(ve & (yy >= 3) & (yy <= 4) & (xx >= 3) & (xx <= w - 4), (247, 149, 151))
    giua = w // 2
    chu = np.zeros_like(ve)
    chu[4, giua - 5:giua - 1] = chu[4, giua + 1:giua + 5] = True
    l.to(chu, (197, 35, 46))
    so = np.zeros_like(ve)
    x0 = giua - (6 * 4 - 1) // 2
    for k, ch in enumerate("250683"):
        for dy, hang in enumerate(SO_3X5[ch]):
            for dx, c in enumerate(hang):
                so[7 + dy, x0 + 4 * k + dx] |= c == "X"
    l.to(so, (197, 35, 46))
    vet = np.zeros_like(ve)
    vet[h - 4, 4:6] = vet[h - 5, 5] = vet[6, w - 7:w - 5] = True
    l.to(vet & ~so & ~khung, (253, 228, 194))
    mep = ve & ~ndimage.binary_erosion(ve, structure=np.ones((3, 3), bool))
    l.to(mep & ((yy >= h - 1) | (xx >= w - 1) | rach), (247, 149, 151))
    l.to(mep & ((yy == 0) | (xx == 0)) & ~rach, (253, 228, 194))


# ---------- đợt 5: Đồi Thông Thác Bạc ----------

_LUM = np.array([0.3, 0.59, 0.11], np.float32)


def _lop_nguon(l: LuoiX1, phan_loai, k: int) -> np.ndarray:
    """Phần diện tích (nhân alpha) của từng nhãn trong mỗi ô x1: phan_loai(rgb ảnh nguồn 0..255) cho nhãn 0..k-1 trên
    từng px ảnh nguồn, thu về lưới x1 cùng cách `pixelize` (BOX). Trả mảng (h, w, k) 0..1."""
    a = np.array(l.nguon.convert("RGBA")).astype(np.float32)
    h, w = l.a.shape[:2]
    al = a[..., 3] / 255
    nhan = phan_loai(a[..., :3])

    def thu(i: int) -> np.ndarray:
        ch = Image.fromarray(((nhan == i) * al * 255).astype(np.uint8))
        return np.array(ch.resize((w, h), Image.Resampling.BOX), np.float32) / 255

    return np.stack([thu(i) for i in range(k)], -1)


def _than_vay(l: LuoiX1, r: int = 3, duoi: tuple[float, float] = (0.05, 0.35)) -> tuple[np.ndarray, np.ndarray, int]:
    """Thân = phần đặc còn lại sau phép mở bằng đĩa bán kính r (vây mỏng bị bỏ), lấy mảng lớn nhất, bỏ phần bên trái
    cuống đuôi (cột thấp nhất trong khoảng `duoi` của chiều rộng). Trả (thân, vây, cột cuống đuôi)."""
    m = l.dac
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    mo = ndimage.binary_opening(np.pad(m, r + 1), structure=x * x + y * y <= r * r + r)[r + 1:-r - 1, r + 1:-r - 1]
    nhan, n = ndimage.label(mo)
    than = nhan == 1 + int(np.argmax(ndimage.sum(mo, nhan, range(1, n + 1)))) if n else mo
    tren, duoi_ = l.bien_cot()
    cao = np.where(tren >= 0, duoi_ - tren + 1, 999)
    a0, a1 = int(duoi[0] * m.shape[1]), int(duoi[1] * m.shape[1])
    xt = a0 + int(np.argmin(cao[a0:a1]))
    than[:, :xt] = False
    than &= m
    return than, m & ~than, xt


def _t_doc(than: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Tỉ lệ độ cao trong thân của từng ô (0 ở lưng, 1 ở bụng) và hàng lưng, hàng bụng của từng cột."""
    h = than.shape[0]
    yy = np.mgrid[0:h, 0:than.shape[1]][0]
    co = than.any(0)
    t0 = np.where(co, np.argmax(than, 0), 0)
    t1 = np.where(co, h - 1 - np.argmax(than[::-1], 0), 0)
    return (yy - t0) / np.maximum(t1 - t0 + 1, 1), t0, t1


def _mat_dau(l: LuoiX1, lui: int, ti_le: float, co: int = 2,
             vong: tuple[int, int, int] | None = None) -> tuple[int, int, int]:
    """Mắt cách mút mõm `lui` cột, ở tỉ lệ `ti_le` độ cao cột đó; `vong`: vòng tròng mắt (co + 2 ô, bỏ 4 góc)."""
    tren, duoi = l.bien_cot()
    xf = int(np.nonzero(tren >= 0)[0].max())
    xe = xf - lui
    ye = int(tren[xe] + round(ti_le * (duoi[xe] - tren[xe])))
    if vong:
        v = np.zeros_like(l.dac)
        v[ye - 1:ye + co + 1, xe - 1:xe + co + 1] = True
        for gx, gy in ((xe - 1, ye - 1), (xe + co, ye - 1), (xe - 1, ye + co), (xe + co, ye + co)):
            v[gy, gx] = False
        l.to(v, vong)
    _ve_mat(l, xe, ye, co)
    return xe, ye, xf


def _dom_luoi(l: LuoiX1, vung: np.ndarray, bx: int, by: int, hat: int, mau: tuple[int, int, int],
              tranh: tuple[tuple[int, int], ...] = (), lech: int = 1) -> None:
    """Đốm 1 ô so le: hàng cách by, cột cách bx (hàng lẻ dời nửa bước), xê dịch ngẫu nhiên `lech` ô (hạt cố định), chỉ
    trong `vung`, không chạm nhau (8 hướng), cách các điểm `tranh` (mắt) hơn 3 ô."""
    h, w = l.dac.shape
    rng = np.random.default_rng(hat)
    dom = np.zeros_like(l.dac)
    for hang, y in enumerate(range(0, h, by)):
        for gx in range((hang % 2) * (bx // 2), w, bx):
            x = gx + int(rng.integers(-lech, lech + 1))
            if not 0 <= x < w or not vung[y, x] or any(abs(x - a) + abs(y - b) <= 3 for a, b in tranh):
                continue
            o = np.zeros_like(l.dac)
            o[y, x] = True
            if _cach_xa(dom, o):
                dom |= o
    l.to(dom, mau)


def _luoi_vay(l: LuoiX1, buoc: int, hat: int) -> np.ndarray:
    """Lưới thoi nét 1 ô (nút cách `buoc` ô, xê dịch ngẫu nhiên 1 ô): ranh vảy."""
    h, w = l.dac.shape
    rng = np.random.default_rng(hat)
    nut = {(a, b): (buoc * a + int(rng.integers(0, 2)), buoc * b + int(rng.integers(0, 2)))
           for a in range(-1, w // buoc + 2) for b in range(-1, h // buoc + 2) if (a + b) % 2 == 0}
    luoi = np.zeros_like(l.dac)
    for (a, b), p in nut.items():
        for q in (nut.get((a + 1, b + 1)), nut.get((a + 1, b - 1))):
            if q:
                luoi |= l.duong([p, q])
    return luoi


def sua_hoi_van(l: LuoiX1) -> None:
    """Thân đổ bóng 4 tông theo chiều dọc: lưng ô liu đậm, hông ô liu, dải hồng, bụng bạc. Vây lưng, vây mỡ, đuôi ô liu;
    vây dưới hồng nâu. Chấm đen nhỏ so le (cột cách 3, hàng cách 2) trên lưng, vây lưng, đuôi; mắt đặt lại trên đầu."""
    yy, xx = l.luoi
    m = l.dac
    than, vay, xt = _than_vay(l, 3)
    _do_bong(l, than, [(95, 103, 39), (127, 128, 61), (212, 106, 126), (211, 208, 204)], [0.25, 0.42, 0.6])
    t, t0, _ = _t_doc(than)
    vay_tren = vay & ((xx < xt) | (yy < t0))
    l.to(vay_tren, (127, 128, 61))
    l.to(vay & ~vay_tren, (192, 109, 89))
    tren, _ = l.bien_cot()
    xe = int(np.nonzero(tren >= 0)[0].max()) - 6
    vung = ndimage.binary_erosion(m) & ((than & (t < 0.42)) | vay_tren)
    _dom_luoi(l, vung, 3, 2, 11, (46, 32, 22), ((xe, int(tren[xe]) + 3),))
    _mat_dau(l, 6, 0.3)


def sua_ca_tam(l: LuoiX1) -> None:
    """Thân không vảy đổ bóng 4 tông: lưng nâu xám, hông xám, bụng kem; vây nâu xám. Hai hàng gai xương kem 1 ô cách 3
    cột: dọc lưng và dọc hông (lệch 1 cột); mắt nhỏ 1 ô xa mút mõm dài; hai râu ngắn 2 ô dưới mõm."""
    h, _ = l.dac.shape
    m = l.dac
    than, vay, xt = _than_vay(l, 2, (0.05, 0.3))
    _do_bong(l, than, [(92, 79, 61), (120, 97, 82), (174, 165, 154), (211, 184, 146)], [0.3, 0.55, 0.8])
    l.to(vay, (120, 97, 82))
    _, t0, t1 = _t_doc(than)
    tren, duoi = l.bien_cot()
    xf = int(np.nonzero(tren >= 0)[0].max())
    gai = np.zeros_like(m)
    for x in range(xt + 2, xf - 12, 3):
        if than[:, x].any():
            gai[t0[x], x] = True
            gai[t0[x] + int(round(0.45 * (t1[x] - t0[x]))), x + 1] = True
    l.to(gai, (239, 209, 155))
    _mat_dau(l, 10, 0.3, 1)
    for x in (xf - 4, xf - 6):
        l.sau_vien(l.duong([(x, duoi[x] + 2), (x, duoi[x] + 3)]), (174, 165, 154))
    l.mo_rong(duoi=max(0, int(max(duoi[xf - 4], duoi[xf - 6])) + 4 - (h - 1)))


def sua_than_thac_bac(l: LuoiX1) -> None:
    """Thân (đa giác tay theo dáng ảnh gốc) đổ bóng 4 tông: lưng xanh thép, bạc, bạc sáng, bụng trắng lụa; vảy là ô
    trắng lụa so le. Vây, đuôi, râu nước xanh lam 3 tông, mép ngoài là bọt xanh nhạt. Mắt to: tròng vàng 4x4 bỏ góc, con
    ngươi xanh đậm 2x2 có điểm sáng, nét mày thẳng xanh thép phía trên (vẻ nghiêm, có khí chất); vạch miệng."""
    yy, xx = l.luoi
    m = l.dac
    tren, _ = l.bien_cot()
    xf = int(np.nonzero(tren >= 0)[0].max())
    than = _da_giac(l, [(0.28, 0.5), (0.43, 0.27), (0.62, 0.2), (0.8, 0.3), (0.93, 0.42), (1.0, 0.55), (0.93, 0.66),
                        (0.72, 0.7), (0.48, 0.7), (0.3, 0.62)]) & m
    vay = m & ~than
    _do_bong(l, than, [(91, 140, 226), (174, 165, 154), (211, 208, 204), (252, 248, 232)], [0.18, 0.45, 0.8])
    l.to_bac(vay, [(53, 87, 183), (91, 140, 226), (110, 188, 192)], 1.4, (0.3, 0.45, 0.25))
    l.to(vay & ~ndimage.binary_erosion(m, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]]), (140, 236, 250))
    t, _, _ = _t_doc(than)
    vay_ca = ((xx + 2 * (yy // 2)) % 4 == 0) & (yy % 2 == 0) & (t > 0.25) & (t < 0.7) & (xx < xf - 9)
    l.to(than & vay_ca, (252, 248, 232))
    xe, ye = xf - 7, int(tren[xf - 7]) + 2
    vong = np.zeros_like(m)
    vong[ye - 1:ye + 3, xe - 1:xe + 3] = True
    for gx, gy in ((xe - 1, ye - 1), (xe + 2, ye - 1), (xe - 1, ye + 2), (xe + 2, ye + 2)):
        vong[gy, gx] = False
    l.to(vong, (238, 171, 71))
    con = np.zeros_like(m)
    con[ye:ye + 2, xe:xe + 2] = True
    l.to(con, (33, 55, 129))
    con[:] = False
    con[ye, xe + 1] = True
    l.to(con, (252, 248, 232))
    may = np.zeros_like(m)
    may[ye - 2, xe - 2:xe + 3] = True
    l.to(may & than, (50, 81, 100))
    ys = np.nonzero(m[:, xf])[0]
    ym = int(ys[len(ys) // 2]) + 1
    l.to(l.duong([(xf, ym), (xf - 3, ym)]), (50, 81, 100))


def sua_bong_suoi(l: LuoiX1) -> None:
    """Thân vàng nâu 3 tông (lưng đậm, bụng kem); vây cam nâu có chấm nâu 1 ô cách 2; 4 mảng nâu đậm 2x2 dọc hông và yên
    nhỏ trên lưng; mắt lồi trên đỉnh đầu (ô cao nhất của 30% cuối): tròng kem, con ngươi nâu than; đốm cam trên má."""
    m = l.dac
    w = m.shape[1]
    than, vay, _ = _than_vay(l, 2)
    _do_bong(l, than, [(153, 94, 28), (193, 139, 76), (211, 184, 146)], [0.35, 0.75])
    l.to(vay, (197, 128, 61))
    _dom_luoi(l, vay & ndimage.binary_erosion(m), 2, 2, 3, (104, 51, 33), lech=0)
    _, t0, t1 = _t_doc(than)
    tren, _ = l.bien_cot()
    xf = int(np.nonzero(tren >= 0)[0].max())
    dom = np.zeros_like(m)
    for g in (0.3, 0.42, 0.54, 0.66):
        x = round(g * w)
        if than[:, x].any():
            y = t0[x] + int(round(0.45 * (t1[x] - t0[x])))
            dom[y:y + 2, x:x + 2] = True
            dom[t0[x], x] = True
    l.to(dom & than, (73, 50, 34))
    ye, xe = min((int(tren[x]), x) for x in range(int(0.72 * w), xf) if tren[x] >= 0)
    o = np.zeros_like(m)
    o[ye:ye + 2, xe - 1:xe + 2] = True
    l.to(o, (239, 209, 155))
    o[:] = False
    o[ye + 1, xe] = True
    l.to(o, (46, 32, 22))
    o[:] = False
    o[ye + 3, xe - 1:xe + 1] = True
    l.to(o & than, (234, 123, 81))


def sua_cua_da(l: LuoiX1) -> None:
    """Mai, chân nâu đỏ tím 3 tông theo khối sáng tối ảnh gốc; càng (ô có trên 45% điểm cam đỏ ở ảnh gốc, bỏ ô lẻ) cam
    đỏ 3 tông; hai mắt trên cuống trước mai: ô nâu than, ô kem phía trên."""
    m = l.dac
    phan = _lop_nguon(l, lambda rgb: ((rgb[..., 0] > 150) & (rgb[..., 0] > rgb[..., 1] + 60)).astype(int), 2)
    cang = ndimage.binary_opening((phan[..., 1] > 0.45) & m, structure=np.ones((2, 2), bool)) & m
    l.to_bac(m & ~cang, [(104, 51, 33), (148, 70, 64), (192, 109, 89)], 1.2, (0.4, 0.4, 0.2))
    l.to_bac(cang, [(190, 82, 20), (201, 85, 39), (234, 123, 81)], 1.0)
    for x in (23, 27):
        o = np.zeros_like(m)
        o[11, x] = True
        l.to(o, (46, 32, 22))
        o[:] = False
        o[10, x] = True
        l.to(o, (239, 209, 155))


def sua_ca_muong(l: LuoiX1) -> None:
    """Thân đổ bóng 4 tông: lưng ô liu xám, hông bạc, bụng trắng lụa; vây xám nhạt; vạch tối 1 ô dọc hông từ cuống đuôi
    tới mang; mắt to 2x2 có điểm sáng."""
    m = l.dac
    than, vay, xt = _than_vay(l, 2)
    _do_bong(l, than, [(127, 128, 61), (174, 165, 154), (211, 208, 204), (252, 248, 232)], [0.28, 0.45, 0.72])
    l.to(vay, (174, 165, 154))
    _, t0, t1 = _t_doc(than)
    tren, _ = l.bien_cot()
    xf = int(np.nonzero(tren >= 0)[0].max())
    vach = np.zeros_like(m)
    for x in range(xt + 1, xf - 6):
        if than[:, x].any():
            vach[t0[x] + int(round(0.4 * (t1[x] - t0[x]))), x] = True
    l.to(vach, (69, 74, 62))
    _mat_dau(l, 5, 0.32)


def sua_binh_nuoc(l: LuoiX1) -> None:
    """Thân bi đông xanh rêu ngả kaki 4 tông theo khối sáng tối ảnh gốc (dây đeo cùng màu); nắp (ô có trên 50% điểm tối
    ở ảnh gốc) nâu than 2 tông; vết xước (trên 35% điểm sáng xám) xám bạc."""
    m = l.dac

    def phan_loai(rgb: np.ndarray) -> np.ndarray:
        lum, sat = rgb @ _LUM, rgb.max(-1) - rgb.min(-1)
        return np.where(lum < 60, 1, np.where((lum > 170) & (sat < 35), 2, 0))

    phan = _lop_nguon(l, phan_loai, 3)
    nap = (phan[..., 1] > 0.5) & m
    l.to_bac(m & ~nap, [(82, 71, 42), (95, 103, 39), (127, 128, 61), (178, 165, 110)], 1.5, (0.22, 0.33, 0.33, 0.12))
    l.to_bac(nap, [(46, 32, 22), (69, 74, 62)], 1.0)
    l.to((phan[..., 2] > 0.35) & m & ~nap, (174, 165, 154))


def sua_tram_den(l: LuoiX1) -> None:
    """Thân đổ bóng 4 tông: lưng đen ô liu, hông xám đen, bụng xám vàng; ranh vảy là lưới thoi 1 ô xám đen ở nửa trên
    thân (trước đầu 8 cột); vây đen ô liu có tia 1 ô cách 2 (đuôi tia ngang, vây khác tia dọc); mắt 2x2 trong tròng vàng
    nâu."""
    yy, xx = l.luoi
    m = l.dac
    than, vay, xt = _than_vay(l, 3)
    _do_bong(l, than, [(47, 51, 32), (69, 74, 62), (128, 134, 117), (178, 165, 110)], [0.42, 0.65, 0.84])
    l.to(vay, (47, 51, 32))
    trong = ndimage.binary_erosion(m)
    l.to(vay & trong & (((xx < xt) & (yy % 2 == 0)) | ((xx >= xt) & (xx % 2 == 0))), (69, 74, 62))
    t, _, _ = _t_doc(than)
    tren, _ = l.bien_cot()
    xf = int(np.nonzero(tren >= 0)[0].max())
    l.to(than & _luoi_vay(l, 4, 5) & (t > 0.1) & (t < 0.42) & (xx < xf - 8), (69, 74, 62))
    _mat_dau(l, 6, 0.33, 2, (193, 139, 76))


def sua_chinh_hoa(l: LuoiX1) -> None:
    """Thân lươn đổ bóng 3 tông: lưng vàng nâu đậm, hông vàng ô liu, bụng kem; viền vây lưng liền nâu đỏ ở mép trên;
    mảng hoa nâu đậm 2x2 đến 2x3 hai hàng so le (cột cách 6, xê dịch 1 ô), không chạm nhau, không xuống bụng; mắt nhỏ,
    vạch miệng."""
    yy, xx = l.luoi
    m = l.dac
    _do_bong(l, m, [(153, 94, 28), (193, 139, 76), (239, 209, 155)], [0.4, 0.8])
    tren, _ = l.bien_cot()
    xf = int(np.nonzero(tren >= 0)[0].max())
    t, t0, t1 = _t_doc(m)
    l.to(m & (yy == t0) & (xx < xf - 10), (120, 71, 38))
    trong = ndimage.binary_erosion(m) & (t > 0.08) & (t < 0.72) & (xx < xf - 5)
    rng = np.random.default_rng(13)
    dom = np.zeros_like(m)
    for hang, ty in enumerate((0.22, 0.5)):
        for gx in range(2 + hang * 3, xf - 5, 6):
            x = gx + int(rng.integers(-1, 2))
            if not trong[:, x].any():
                continue
            y = int(t0[x] + round(ty * (t1[x] - t0[x])))
            o = np.zeros_like(m)
            o[y:y + 2, x:x + 2 + int(rng.integers(0, 2))] = True
            o &= trong
            if o.sum() >= 3 and _cach_xa(dom, o):
                dom |= o
    l.to(dom, (73, 50, 34))
    _mat_dau(l, 4, 0.3, 1)
    ys = np.nonzero(m[:, xf])[0]
    ym = int(ys[len(ys) // 2]) + 1
    l.to(l.duong([(xf, ym), (xf - 3, ym)]), (104, 51, 33))


def sua_dep_tong(l: LuoiX1) -> None:
    """Đế cam 3 tông theo khối sáng tối ảnh gốc; quai (ô có trên 40% điểm sáng ở ảnh gốc) trắng lụa 2 tông; đất đỏ ở gót
    (trên 45% điểm nâu đỏ tối) 2 tông; lá thông (trên 25% điểm xanh) xanh lá."""
    m = l.dac

    def phan_loai(rgb: np.ndarray) -> np.ndarray:
        r, g = rgb[..., 0], rgb[..., 1]
        lum, sat = rgb @ _LUM, rgb.max(-1) - rgb.min(-1)
        nhan = np.zeros(rgb.shape[:2], int)
        nhan[(lum > 175) & (sat < 70)] = 1
        nhan[(r > g + 40) & (lum < 110)] = 2
        nhan[g > r + 10] = 3
        return nhan

    phan = _lop_nguon(l, phan_loai, 4)
    quai = (phan[..., 1] > 0.4) & m
    dat = (phan[..., 2] > 0.45) & m & ~quai
    l.to_bac(m & ~quai & ~dat, [(190, 82, 20), (207, 109, 43), (244, 130, 49)], 1.5, (0.3, 0.45, 0.25))
    l.to_bac(quai, [(211, 208, 204), (252, 248, 232)], 1.0)
    l.to_bac(dat, [(104, 51, 33), (148, 70, 64)], 1.0)
    l.to((phan[..., 3] > 0.25) & m, (86, 154, 90))



def sua_sau_xiem(l: LuoiX1) -> None:
    # Ô trắng trong vòng đuôi là nền bị sheet giữ kín, không phải vệt trắng trên lưng.
    yy, xx = l.luoi
    rgb = l.a[..., :3].astype(np.int16)
    trang = l.dac & (rgb.min(-1) > 185) & (rgb.max(-1) - rgb.min(-1) < 32)
    l.a[trang & (xx < l.a.shape[1] * 0.4) & (yy < l.a.shape[0] * 0.5), 3] = 0
    mat = l.dac & (xx > l.a.shape[1] * 0.8) & (yy < l.a.shape[0] * 0.6)
    l.to_bac(l.dac & ~mat, [(61, 47, 32), (95, 121, 56), (154, 139, 76), (211, 184, 146)], sigma=0.65)
    for x in range(18, 49, 5):
        t0, _ = l.bien_cot()
        y = max(0, int(t0[x])) + 3
        l.to(l.duong([(x, y), (x + 2, y)]), (61, 47, 32))


def sua_nam_cheo(l: LuoiX1) -> None:
    # X1 giữ dáng sấu nặng, hai chân và mõm dài; bỏ texture ảnh gốc bị thu thành đốm.
    l.mo_rong(duoi=max(0, 34 - l.a.shape[0]))
    l.a.fill(0)
    yy, xx = l.luoi
    def vung(diem):
        im = Image.new("1", (l.a.shape[1], l.a.shape[0]), 0)
        ImageDraw.Draw(im).polygon(diem, fill=1)
        return np.array(im, bool)
    than = vung([(0, 20), (2, 15), (7, 12), (10, 14), (6, 16), (5, 19), (13, 22),
                 (19, 15), (23, 10), (42, 9), (50, 11), (55, 12), (57, 13), (65, 13),
                 (69, 15), (68, 19), (61, 21), (55, 22), (48, 25), (25, 26), (16, 27), (7, 25)])
    l.them(than, (95, 121, 56))
    l.to(than & (yy <= 15), (178, 165, 110))
    l.to(than & (yy >= 23), (48, 69, 31))
    for x in (23, 30, 37, 44, 50):
        l.them(vung([(x - 2, 11), (x - 2, 5), (x, 1 if x == 37 else 3), (x + 2, 6), (x + 3, 11)]), (211, 184, 146))
        l.to(l.duong([(x + 1, 6), (x + 2, 10)]), (111, 83, 58))
    for x in (25, 47):
        chan = vung([(x - 3, 22), (x + 1, 22), (x + 3, 28), (x + 6, 30),
                     (x + 6, 32), (x - 1, 32), (x - 4, 29)])
        l.them(chan, (48, 69, 31))
        l.to(chan & (yy <= 27), (95, 121, 56))
        for nx in (x, x + 3):
            l.to(l.duong([(nx, 30), (nx + 1, 30)]), (211, 184, 146))
    for diem in ([(20, 11), (27, 10), (30, 12), (26, 15), (19, 15)],
                 [(38, 11), (46, 11), (49, 14), (45, 17), (39, 15)]):
        l.to(vung(diem), (86, 154, 90))
    l.to(l.duong([(55, 18), (61, 19), (67, 17)]), (42, 26, 20))
    l.to(l.duong([(60, 20), (60, 24), (59, 27)]), (86, 154, 90))
    l.to(l.duong([(64, 20), (64, 23), (63, 26)]), (86, 154, 90))
    l.them(vung([(54, 13), (58, 13), (59, 14), (58, 16), (54, 16)]), (42, 26, 20))
    l.to((xx >= 55) & (xx <= 57) & (yy >= 14) & (yy <= 15), (96, 200, 180))
    l.to((xx == 57) & (yy == 14), (253, 230, 154))
    for x in (31, 36, 41):
        l.to(l.duong([(x, 19), (x + 2, 18), (x + 3, 20)]), (48, 69, 31))


def sua_duoi_nuoc_ngot(l: LuoiX1) -> None:
    rgb = l.a[..., :3].astype(np.float32)
    yy, xx = l.luoi
    mat = l.dac & (xx > l.a.shape[1] * 0.75) & ((rgb @ _LUM) < 48)
    l.to_bac(l.dac & ~mat, [(61, 47, 32), (111, 83, 58), (174, 165, 154)], sigma=0.65)


# Đợt 9 (main không duyệt lưới vảy, mảng trắng khối, thân bậc thang): nguồn làm mượt trước khi thu (NGUON_MUOT) để giữ
# đổ bóng của sheet như cá mè vinh, cá linh; thân bạc ép 3-4 tông theo độ sáng, dọn điểm lẻ, râu và sợi vây vẽ lại 1 ô.
def _bo_rau(l: LuoiX1) -> None:
    """Bỏ hạt râu lấy mẫu dưới đầu (nửa phải, dưới bụng của phần đặc sau phép mở chữ thập) và mảng vụn dưới 5 ô."""
    yy, xx = l.luoi
    co = ndimage.binary_opening(l.dac, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool))
    duoi = np.where(co.any(0), co.shape[0] - 1 - np.argmax(co[::-1], 0), -1)
    l.a[(yy > duoi[xx]) & (xx > l.a.shape[1] * 0.55), 3] = 0
    _bo_vun(l, 5)


def _bo_vun(l: LuoiX1, nho: int) -> None:
    nhan, n = ndimage.label(l.dac, structure=np.ones((3, 3), bool))
    for k, so in enumerate(ndimage.sum(l.dac, nhan, range(1, n + 1)), 1):
        if so < nho:
            l.a[nhan == k, 3] = 0


def _lap_lo(l: LuoiX1) -> None:
    """Lỗ trong thân lấy màu ô đặc gần nhất."""
    lo = ndimage.binary_fill_holes(l.dac) & ~l.dac
    if lo.any():
        iy, ix = ndimage.distance_transform_edt(~l.dac, return_distances=False, return_indices=True)
        l.a[lo] = l.a[iy[lo], ix[lo]]


def _bo_diem_le(l: LuoiX1) -> None:
    """Ô khác màu cả 8 ô đặc kề thì lấy màu nhiều nhất trong các ô kề (bỏ chấm vụn, giữ nét 2 ô trở lên)."""
    a, d = l.a, l.dac
    h, w = d.shape
    khoa = (a[..., 0].astype(np.int32) << 16) | (a[..., 1].astype(np.int32) << 8) | a[..., 2]
    moi = a.copy()
    for y, x in zip(*np.nonzero(d)):
        ke = [(khoa[y + dy, x + dx], y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)
              if (dy or dx) and 0 <= y + dy < h and 0 <= x + dx < w and d[y + dy, x + dx]]
        if not ke or any(k == khoa[y, x] for k, _, _ in ke):
            continue
        nhieu = max(set(k for k, _, _ in ke), key=[k for k, _, _ in ke].count)
        _, ky, kx = next(v for v in ke if v[0] == nhieu)
        moi[y, x, :3] = a[ky, kx, :3]
    l.a = moi


def _ca_muot(l: LuoiX1, tong=None, ti_le=None, vay=None, vay_ti_le=None, mat: tuple[float, int] | None = None,
             rau=None, them=None) -> None:
    """Cá đợt 9: `tong`/`vay` ép thân/vây về các tông (tối -> sáng) theo độ sáng; `them(l, than, xt)` vẽ hoa văn;
    `mat` (tỉ lệ độ cao, lùi từ mút mõm) vẽ lại mắt; `rau(l, xf, ye)` vẽ râu sau viền."""
    if rau:
        _bo_rau(l)
    _lap_lo(l)
    than, _, xt = _than_vay(l, 2)
    if tong:
        l.to_bac(than, tong, 0.5, ti_le)
    if vay:
        l.to_bac(l.dac & ~than, vay, 0.5, vay_ti_le)
    if them:
        them(l, than, xt)
    for _ in range(2):
        _bo_diem_le(l)
    _, t0, t1 = _t_doc(than)
    xf = int(np.nonzero(l.dac.any(0))[0].max())
    ti, lui = mat or (0.32, 5)
    ye = int(t0[xf - lui] + round(ti * (t1[xf - lui] - t0[xf - lui])))
    if mat:
        _ve_mat(l, xf - lui, ye, 2)
    if rau:
        rau(l, xf, ye)


def _soi_bung(lui: int, dai: int, mau: tuple[int, int, int]):
    """Hai sợi vây bụng (cá sặc, tai tượng): từ bụng, cách mút mõm `lui` cột, chạy ra sau `dai` cột."""
    def ve(l: LuoiX1, xf: int, _ye: int) -> None:
        _, duoi = l.bien_cot()
        x = xf - lui
        y = int(duoi[x])
        l.mo_rong(duoi=max(0, y + 8 - l.a.shape[0]))
        for ox, oy in ((0, 0), (2, 1)):
            l.sau_vien(l.duong([(x - ox, y + 1 + oy), (x - 3 - ox, y + 4 + oy), (x - dai - ox, y + 6 + oy)]), mau)
    return ve


_BAC4 = [(69, 74, 62), (128, 134, 117), (174, 165, 154), (211, 208, 204)]
_VAY_BAC = [(69, 74, 62), (128, 134, 117), (174, 165, 154)]


def sua_ca_he_vang(l: LuoiX1) -> None:
    _ca_muot(l)


def sua_ca_mai_soc(l: LuoiX1) -> None:
    _ca_muot(l)


def sua_ca_troi_viet(l: LuoiX1) -> None:
    _ca_muot(l, _BAC4, (2, 3, 3, 2), _VAY_BAC, mat=(0.32, 5))


def sua_ca_me_trang(l: LuoiX1) -> None:
    _ca_muot(l, _BAC4, (2, 3, 4, 4), _VAY_BAC, mat=(0.6, 6))


def sua_ca_tai_tuong(l: LuoiX1) -> None:
    _ca_muot(l, [(47, 51, 32), (69, 74, 62), (128, 134, 117), (174, 165, 154)], (2, 3, 3, 2),
             [(47, 51, 32), (69, 74, 62), (128, 134, 117)], mat=(0.32, 5), rau=_soi_bung(16, 16, (127, 128, 61)))


def sua_ca_sac_diep(l: LuoiX1) -> None:
    _ca_muot(l, [(128, 134, 117), (174, 165, 154), (211, 208, 204)], (3, 4, 5), _VAY_BAC, (1, 2, 2),
             mat=(0.32, 5), rau=_soi_bung(15, 15, (128, 134, 117)))


def _rau_lien(l: LuoiX1, xf: int, y: int, dai: int) -> None:
    # Giữ thân/vây; chỉ bỏ các hạt râu lấy mẫu phía dưới rồi nối lại bằng nét 1 ô.
    yy, xx = l.luoi
    co = ndimage.binary_opening(l.dac, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool))
    duoi = np.where(co.any(0), co.shape[0] - 1 - np.argmax(co[::-1], 0), -1)
    l.a[(yy > duoi[xx] + 1) & (xx > l.a.shape[1] * 0.55), 3] = 0
    y = max(y, int(duoi[min(xf, len(duoi) - 1)]))
    l.mo_rong(duoi=max(0, y + 9 - l.a.shape[0]))
    for dx, dy in ((0, 0), (2, 2)):
        l.sau_vien(l.duong([(xf - 1 - dx, y + dy), (xf - 6 - dx, y + 4 + dy),
                            (xf - dai, y + 6 + dy)]), (42, 26, 20))


def sua_ca_chot(l: LuoiX1) -> None:
    _ca_muot(l, rau=lambda l, xf, ye: _rau_lien(l, xf, ye + 4, 18))


def _cham_lang(l: LuoiX1, than: np.ndarray, xt: int) -> None:
    """Thân vàng nâu 3 tông, hai hàng đốm 2x2 so le."""
    l.to_bac(than, [(111, 83, 58), (193, 139, 76), (239, 209, 155)], 1.0, (2, 3, 2))
    _, t0, t1 = _t_doc(than)
    for ty, dx in ((0.3, 0), (0.58, 3)):
        for x in range(xt + 3 + dx, l.a.shape[1] - 11, 6):
            if than[:, x].any():
                y = int(round(t0[x] + ty * (t1[x] - t0[x])))
                l.to(_hinh(l, ["XX", "XX"], x, y) & than, (73, 50, 34))


def sua_ca_lang_cham(l: LuoiX1) -> None:
    _ca_muot(l, them=_cham_lang, rau=lambda l, xf, ye: _rau_lien(l, xf, ye + 4, 20))


def _canh_thong(l: LuoiX1, diem: list[tuple[int, int]]) -> None:
    """Râu cành thông sau viền: cuống 1 ô xanh rêu, lá kim 1 ô hai bên mỗi 2 ô."""
    cuong = l.duong(diem)
    h, w = cuong.shape
    la = np.zeros_like(cuong)
    k = 0
    for (x0, y0), (x1, y1) in zip(diem, diem[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n):
            k += 1
            if k < 4 or k % 2:
                continue
            x, y = round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)
            for s in (-1, 1):
                ox, oy = (0, s) if abs(x1 - x0) >= abs(y1 - y0) else (s, 0)
                if 0 <= x + ox < w and 0 <= y + oy < h:
                    la[y + oy, x + ox] = True
    l.sau_vien(cuong & ~l.dac, (48, 69, 31))
    l.sau_vien(la & ~cuong & ~l.dac, (119, 201, 71))


def sua_tep_rau_thong(l: LuoiX1) -> None:
    """Bỏ râu xanh của sheet (thu nhỏ thành mảng tối), thân cam 4 tông có vạch đốt, chân nâu, mắt to viền sáng, hai
    râu cành thông vẽ lại sau viền."""
    rgb = l.a[..., :3].astype(int)
    xanh = l.dac & (rgb[..., 1] > rgb[..., 0] + 5)
    l.a[ndimage.binary_dilation(xanh) & l.dac & (rgb[..., 0] <= 150), 3] = 0
    _bo_vun(l, 6)
    _lap_lo(l)
    y, x = np.mgrid[-2:3, -2:3]
    than = ndimage.binary_opening(np.pad(l.dac, 3), structure=x * x + y * y <= 5)[3:-3, 3:-3]
    nhan, n = ndimage.label(than)
    than = nhan == 1 + int(np.argmax(ndimage.sum(than, nhan, range(1, n + 1))))
    l.to_bac(than, [(176, 91, 49), (234, 123, 81), (239, 175, 95), (253, 230, 154)], 1.0, (2, 4, 3, 1))
    l.to_bac(l.dac & ~than, [(104, 51, 33), (176, 91, 49)], 0.6)
    cot = np.nonzero(than.any(0))[0]
    x0, xf = int(cot.min()), int(cot.max())
    _, t0, t1 = _t_doc(than)
    for xs in range(x0 + 9, xf - 12, 5):
        l.to(l.duong([(xs, int(t0[xs]) + 1), (xs - 1, int(t0[xs] + 0.75 * (t1[xs] - t0[xs])))]) & than, (176, 91, 49))
    _mat_dau(l, 5, 0.25, 2, (252, 248, 232))
    t = int(t0[xf - 6])
    _canh_thong(l, [(xf - 2, t), (xf + 1, t - 5), (xf + 2, t - 9), (xf - 1, t - 12), (xf - 8, t - 13),
                    (xf - 15, t - 12), (xf - 21, t - 10)])
    _canh_thong(l, [(xf, t + 1), (xf + 5, t - 2), (xf + 8, t - 7), (xf + 7, t - 12), (xf + 4, t - 15)])


def sua_cua_da_mat_sao(l: LuoiX1) -> None:
    def phan_loai(rgb):
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        return np.where((r > 170) & (g > 0.74 * r) & (b < 130), 2,
                        np.where((g > r - 2) & (b > r - 8), 1, 0))
    phan = _lop_nguon(l, phan_loai, 3)
    mai = (phan[..., 1] > 0.35) & l.dac
    yy, xx = l.luoi
    h, w = l.a.shape[:2]
    # Chỉ mắt trên mai; phần càng vàng không phải mắt.
    mat = (phan[..., 2] > 0.2) & l.dac & (xx > 0.3 * w) & (xx < 0.7 * w) & (yy > 0.25 * h) & (yy < 0.5 * h)
    nhan, n = ndimage.label(mat)
    ids = sorted(range(1, n + 1), key=lambda i: int((nhan == i).sum()), reverse=True)[:2]
    tam = ndimage.center_of_mass(mat, nhan, ids)
    l.to_bac(l.dac & ~mai, [(104, 51, 33), (176, 91, 49), (239, 175, 95)])
    l.to_bac(mai, [(79, 94, 99), (119, 134, 139), (174, 165, 154)])
    for y, x in sorted(tam, key=lambda p: p[1]):
        x, y = round(x), round(y)
        sao = _hinh(l, ["..X..", ".XXX.", "XXXXX", ".XXX.", "X...X"], x, y)
        l.to(ndimage.binary_dilation(sao), (42, 26, 20))
        l.to(sao, (255, 214, 64))
        l.to(_hinh(l, ["X"], x, y - 1), (252, 248, 232))


SUA_X1 = {  # sinh vật cần đặt tay hoa văn, râu, môi trên lưới x1
    "ba-ba": sua_ba_ba,
    "ca-chach-lau": sua_chach_lau,
    "ca-bong-tuong": sua_bong_tuong,
    "ca-leo": sua_leo,
    "ca-that-lat": sua_that_lat,
    "ca-huong": sua_huong,
    "ca-lim-kim": sua_lim_kim,
    "ca-lau-kieng": sua_lau_kieng,
    "dong-xu-uoc-nguyen": sua_dong_xu,
    "ve-so-trat": sua_ve_so,
    "ca-hoi-van": sua_hoi_van,
    "ca-tam": sua_ca_tam,
    "than-thac-bac": sua_than_thac_bac,
    "ca-bong-suoi": sua_bong_suoi,
    "cua-da": sua_cua_da,
    "ca-muong": sua_ca_muong,
    "binh-nuoc-quan-dung": sua_binh_nuoc,
    "ca-tram-den": sua_tram_den,
    "ca-chinh-hoa": sua_chinh_hoa,
    "dep-tong-lac-trai": sua_dep_tong,
    "ca-sau-xiem": sua_sau_xiem,
    "ong-nam-cheo": sua_nam_cheo,
    "ca-duoi-nuoc-ngot": sua_duoi_nuoc_ngot,
    "ca-he-vang": sua_ca_he_vang,
    "ca-troi-viet": sua_ca_troi_viet,
    "ca-me-trang": sua_ca_me_trang,
    "ca-mai-soc": sua_ca_mai_soc,
    "ca-tai-tuong": sua_ca_tai_tuong,
    "ca-sac-diep": sua_ca_sac_diep,
    "ca-chot": sua_ca_chot,
    "ca-lang-cham": sua_ca_lang_cham,
    "tep-rau-thong": sua_tep_rau_thong,
    "cua-da-mat-sao": sua_cua_da_mat_sao,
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
        if ten in NGUON_MUOT:
            src = lam_muot(src, NGUON_MUOT[ten] * src.width / (rong - 2))
        b = bang[:BANG_DOT3] if sheet in SHEET_BANG_DU else bang[:BANG_CU]
        if ten in SUA_X1:
            luoi = LuoiX1(np.array(pixelize(src, rong - 2, b, outline=False)), bang, src)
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
