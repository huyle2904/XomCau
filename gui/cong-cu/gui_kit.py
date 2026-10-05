"""Bộ GUI pixel của Xóm Câu: khung, nút, ô, thanh, ruy băng, bóng nói, nút tròn vẽ bằng code.

Vì sao vẽ bằng code: khung, nút phải cắt 9 mảnh (CSS border-image) nên cần mép đều tuyệt đối từng pixel,
ảnh AI không làm được.

Mọi mảnh cắt 9 vẽ ở cỡ 1 pixel nghệ thuật = 1 px ảnh; CSS phóng đúng x2 với image-rendering: pixelated.
Nút tròn (nút câu, nút mồi) vẽ gấp đôi số pixel (2 px ảnh cho mỗi pixel nghệ thuật của bản gốc) nên CSS hiện ở x1:
cùng cỡ trên màn như bản cũ nhưng mép tròn và dải bóng mịn hơn (người dùng muốn nút câu "giữ nguyên bản cũ nhưng nét hơn").
Viền ngoài nâu đậm #2A1A14 như sprite sinh vật, sáng trên trái, tối dưới phải, gỗ, tre, giấy dó, sơn mài đỏ.
Icon không ở đây: icon pixel gấp đôi số pixel do gui/cong-cu/lam_icon_px.py dựng vào gui/anh/icon-px/.

Ra (gui/anh/khung/ xoá và xuất lại mỗi lần chạy; không đụng gui/anh/icon/, gui/anh/icon-px/):
- gui/anh/khung/<tên>.png: khung, nút, ô, thanh, ruy băng, bóng nói (cỡ 1x, cắt 9 mảnh theo SLICE trong file này),
  nút tròn nut-cau*.png, nut-tron.png, đế và núm cần đi de-can.png, num-can.png, mũi tên chỉ đích mui-ten-<hướng>.png (cỡ x2);
  ruy-bang-ngoc.png, khung-ngoc.png: ruy băng, ô ngọc viền vàng kim của sinh vật khe nứt (màn kết quả, game/mo-dau.js).
- gui/xem/xem-bo-gui.png: bảng xem nhanh mọi mảnh (mảnh x1 phóng x4, nút tròn x2 phóng x2 để cùng cỡ).

Chạy: python gui/cong-cu/gui_kit.py
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import GUI  # noqa: E402

RA = GUI / "anh" / "khung"
XEM = GUI / "xem"
# nút tròn vẽ gấp đôi số pixel so với các mảnh khác
X_TRON = 2

VIEN = (42, 26, 20)
# gỗ, giấy, tre khô, dây, vàng, đỏ sơn mài, xanh lá, cam, đá (tối -> sáng)
GO = [(74, 44, 26), (107, 64, 40), (148, 97, 63), (181, 122, 69), (201, 149, 79), (224, 178, 106)]
GIAY = [(184, 149, 90), (217, 189, 138), (232, 210, 166), (246, 231, 200), (255, 246, 224), (255, 250, 240)]
TRE = [(107, 74, 28), (138, 106, 42), (184, 145, 62), (216, 180, 90), (240, 215, 138)]
DAY = [(138, 106, 58), (201, 168, 106), (243, 227, 184)]
VANG = [(138, 90, 16), (201, 138, 30), (248, 194, 74), (255, 224, 138), (255, 244, 194)]
DO = [(90, 15, 24), (143, 26, 36), (179, 32, 44), (214, 40, 57), (240, 90, 90), (255, 154, 138)]
XANH = [(46, 90, 38), (63, 122, 52), (95, 166, 74), (124, 195, 106), (168, 224, 138)]
CAM = [(138, 58, 18), (196, 86, 30), (239, 138, 76), (255, 176, 112), (255, 214, 168)]
DA = [(90, 90, 96), (140, 140, 148), (190, 190, 196), (232, 232, 236)]
# ngọc của sinh vật khe nứt (4 màu ngọc nối thêm cho Đồi Thông, map/README.md; tối -> sáng) và vàng kim tuyến #F0C254
NGOC = [(12, 96, 104), (19, 138, 147), (34, 174, 176), (63, 205, 196), (134, 227, 216)]
KIM = [(168, 116, 30), (240, 194, 84), (255, 230, 150)]

# Cắt 9 mảnh: (trên, phải, dưới, trái) tính bằng pixel nghệ thuật; CSS dùng border-width gấp đôi.
SLICE = {
    "khung-go": (8, 8, 8, 8), "khung-go-mong": (5, 5, 5, 5), "khung-tre": (14, 14, 14, 14), "khung-giay": (4, 4, 4, 4),
    "khung-vang": (4, 4, 4, 4),
    "khung-toi": (4, 4, 4, 4), "khung-do": (6, 6, 6, 6), "nhan-go": (3, 3, 3, 3), "o-go": (5, 5, 7, 5), "o-go-an": (5, 5, 7, 5),
    "o-vang": (5, 5, 7, 5),
    "huy-hieu": (4, 4, 4, 4), "huy-hieu-vang": (4, 4, 4, 4), "thanh": (3, 3, 3, 3), "bong-noi": (4, 4, 5, 4),
    "ruy-bang": (0, 13, 0, 13), "ruy-bang-ngoc": (0, 13, 0, 13), "khung-ngoc": (4, 4, 4, 4),
    **{f"nut-{m}{an}": (5, 5, 7, 5) for m in ("vang", "xanh", "do", "go", "giay", "cam") for an in ("", "-an")},
    **{f"chip-{m}{an}": (3, 3, 4, 3) for m in ("vang", "xanh", "do", "go", "giay", "cam") for an in ("", "-an")},
}


def hop(w: int, h: int, cat: list[int]) -> np.ndarray:
    """Mặt nạ chữ nhật bo góc kiểu pixel: cat[i] = số pixel bỏ ở hàng thứ i tính từ góc."""
    m = np.ones((h, w), bool)
    for i, n in enumerate(cat):
        for y in (i, h - 1 - i):
            m[y, :n] = False
            m[y, w - n:] = False
    return m


def canh(x: int, y: int, i: int, w: int, h: int) -> str:
    """Pixel ở dải thứ i thuộc cạnh nào (góc chéo ưu tiên trên, dưới)."""
    d = {"t": y - i, "b": h - 1 - i - y, "l": x - i, "r": w - 1 - i - x}
    nho = min(d.values())
    for k in ("t", "b", "l", "r"):
        if d[k] == nho:
            return k
    return "t"


def khoi(w: int, h: int, cat: list[int], lop: list, ruot=None) -> np.ndarray:
    """Hộp pixel nhiều dải màu từ ngoài vào trong. Mỗi dải: 1 màu hoặc dict {t, b, l, r}; màu có thể kèm alpha."""
    con = hop(w, h, cat)
    a = np.zeros((h, w, 4), np.uint8)
    for i, spec in enumerate(lop):
        trong = ndimage.binary_erosion(con, structure=np.ones((3, 3)), border_value=0)
        for y, x in zip(*np.nonzero(con & ~trong)):
            c = spec[canh(x, y, i, w, h)] if isinstance(spec, dict) else spec
            a[y, x] = (*c[:3], c[3] if len(c) > 3 else 255)
        con = trong
    if ruot is not None:
        a[con] = (*ruot[:3], ruot[3] if len(ruot) > 3 else 255)
    return a


def anh(a: np.ndarray) -> Image.Image:
    return Image.fromarray(a, "RGBA")


def dat(a: np.ndarray, x: int, y: int, c) -> None:
    if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
        a[y, x] = (*c[:3], c[3] if len(c) > 3 else 255)


# ---------- khung ----------

def khung_go() -> np.ndarray:
    """Khung gỗ dày 6 px có đinh tán bốn góc, ruột giấy lõm: bảng HUD, bảng bên."""
    a = khoi(24, 24, [2, 1], [
        VIEN,
        {"t": GO[5], "l": GO[5], "r": GO[2], "b": GO[1]},
        GO[3], GO[3],
        {"t": GO[2], "l": GO[2], "r": GO[2], "b": GO[2]},
        VIEN,
        {"t": GIAY[1], "l": GIAY[2], "b": GIAY[4], "r": GIAY[4]},
    ], ruot=GIAY[3])
    for x in (10, 14, 18):  # vân gỗ trên dải giữa, lặp theo đoạn giữa 8 px
        dat(a, x, 2, GO[2]); dat(a, x - 2, 3, GO[2])
        dat(a, x, 21, GO[1]); dat(a, x + 1, 20, GO[2])
        dat(a, 2, x, GO[2]); dat(a, 3, x - 2, GO[2])
        dat(a, 21, x, GO[1]); dat(a, 20, x + 1, GO[2])
    for cx, cy in ((3, 3), (20, 3), (3, 20), (20, 20)):  # đinh tán
        for dx, dy, c in ((0, 0, DA[3]), (1, 0, DA[2]), (0, 1, DA[2]), (1, 1, DA[1])):
            dat(a, cx + dx - (1 if cx > 12 else 0), cy + dy - (1 if cy > 12 else 0), c)
    return a


def khung_tre() -> np.ndarray:
    """Khung tre khô buộc dây ở bốn góc, đầu cây tre thò ra ngoài: hộp thoại. Ruột giấy dó."""
    n = 40
    a = np.zeros((n, n, 4), np.uint8)
    lat = [VIEN, TRE[4], TRE[3], TRE[2], TRE[2], TRE[1], VIEN]  # mặt cắt cây tre, sáng phía trên/trái
    giua = (14, 26)  # đoạn lặp 12 px chứa một mắt tre

    def ong(doc: bool, vi_tri: int) -> None:
        for t in range(n):
            for k, c in enumerate(lat):
                x, y = (vi_tri + k, t) if doc else (t, vi_tri + k)
                dat(a, x, y, c)
            # đầu cây tre: mặt cắt sáng
            if t in (0, n - 1):
                for k in range(1, 6):
                    x, y = (vi_tri + k, t) if doc else (t, vi_tri + k)
                    dat(a, x, y, DAY[2] if k in (2, 3, 4) else VIEN)
        for t in (giua[0] + 5,):  # mắt tre ở giữa đoạn lặp
            for k in range(1, 6):
                x, y = (vi_tri + k, t) if doc else (t, vi_tri + k)
                dat(a, x, y, TRE[0])
                x2, y2 = (vi_tri + k, t + 1) if doc else (t + 1, vi_tri + k)
                if k in (2, 3, 4):
                    dat(a, x2, y2, TRE[4])

    ong(True, 3); ong(True, n - 10)  # cây dọc trước
    ong(False, 3); ong(False, n - 10)  # cây ngang đè lên
    # dây đay buộc góc: hai vòng quấn ngang, rãnh tối ở giữa, hai mép tối hơn cho ra khối tròn; nâu gỗ cho nổi trên tre vàng
    vong = [[GO[3], GO[5], GO[5], GO[4], GO[3]], [GO[1], GO[3], GO[3], GO[2], GO[1]], [VIEN, GO[0], GO[0], GO[0], VIEN]]
    hang = [vong[0], vong[1], vong[2], vong[0], vong[1]]
    for gx, gy in ((3, 3), (n - 10, 3), (3, n - 10), (n - 10, n - 10)):
        for y in range(gy, gy + 7):
            for x in range(gx, gx + 7):
                if x in (gx, gx + 6) or y in (gy, gy + 6):
                    dat(a, x, y, VIEN)
                else:
                    dat(a, x, y, hang[y - gy - 1][x - gx - 1])
    # ruột giấy dó và dải bóng dưới cây tre
    trong = np.zeros((n, n), bool)
    trong[10:n - 10, 10:n - 10] = True
    a[trong] = (*GIAY[3], 255)
    for i, c in enumerate((GIAY[1], GIAY[2])):
        a[10 + i, 10:n - 10] = (*c, 255)
        a[10:n - 10, 10 + i] = (*c, 255)
    a[n - 11, 11:n - 10] = (*GIAY[4], 255)
    a[11:n - 10, n - 11] = (*GIAY[4], 255)
    return a


def khung_giay() -> np.ndarray:
    """Ô giấy lõm trong hộp thoại: viền nâu nhạt, bóng trên trái."""
    return khoi(12, 12, [1], [GIAY[0], {"t": GIAY[1], "l": GIAY[2], "b": GIAY[5], "r": GIAY[5]}], ruot=GIAY[4])


def khung_vang() -> np.ndarray:
    """Ô đang chọn: viền vàng nổi bao quanh ruột giấy sáng."""
    return khoi(12, 12, [1], [VIEN, {"t": VANG[4], "l": VANG[3], "b": VANG[1], "r": VANG[1]}, VANG[2]], ruot=GIAY[5])


def khung_toi() -> np.ndarray:
    """Bảng gỗ tối trong mờ: khung chat, chú thích."""
    return khoi(12, 12, [2, 1], [VIEN, {"t": (122, 86, 60, 235), "l": (110, 76, 52, 235), "b": (24, 14, 10, 235), "r": (30, 18, 12, 235)}],
                ruot=(42, 26, 20, 200))


def khung_do() -> np.ndarray:
    """Bảng sơn mài đỏ viền vàng: loa phường, phần thưởng."""
    return khoi(16, 16, [2, 1], [VIEN, {"t": VANG[4], "l": VANG[3], "b": VANG[1], "r": VANG[1]}, VANG[2], VIEN,
                                 {"t": DO[4], "l": DO[4], "b": DO[1], "r": DO[2]}], ruot=DO[3])


def nhan_go() -> np.ndarray:
    """Tấm gỗ nhỏ ghi chữ: tên nút HUD, biển chỗ ở."""
    return khoi(8, 8, [1], [VIEN, {"t": GO[5], "l": GO[4], "b": GO[1], "r": GO[2]}], ruot=GO[3])


# ---------- nút ----------

NUT = {  # (sáng, mặt, tối, gờ, gờ đậm)
    "vang": (VANG[4], VANG[2], (232, 168, 50), VANG[1], VANG[0]),
    "xanh": (XANH[4], XANH[3], XANH[2], XANH[1], XANH[0]),
    "do": (DO[5], DO[3], DO[2], DO[1], DO[0]),
    "go": (GO[5], GO[4], GO[3], GO[2], GO[1]),
    "giay": (GIAY[5], GIAY[3], GIAY[2], GIAY[1], GIAY[0]),
    "cam": (CAM[4], CAM[2], (222, 112, 58), CAM[1], CAM[0]),
}


def nut(mau: tuple, an: bool = False, w: int = 16, h: int = 18) -> np.ndarray:
    """Nút nổi: viền, dải sáng trên, mặt, gờ dày 3 px phía dưới. Bản ấn: mặt tụt 2 px, gờ mỏng lại."""
    sang, mat, toi, go, go2 = mau
    a = khoi(w, h, [2, 1], [VIEN], ruot=mat)
    m = hop(w, h, [2, 1])
    trong = ndimage.binary_erosion(m, structure=np.ones((3, 3)), border_value=0)
    ys, xs = np.nonzero(trong)
    y0, y1 = ys.min(), ys.max()
    for y, x in zip(ys, xs):
        if an:
            c = go if y <= y0 + 1 else sang if y == y0 + 2 else toi if y == y1 else mat
        else:
            c = sang if y == y0 else go2 if y == y1 else go if y >= y1 - 1 else toi if y == y1 - 2 else mat
        a[y, x] = (*c, 255)
    if not an:  # đốm bóng nhỏ góc trên trái
        dat(a, 2, 2, sang); dat(a, 3, 2, sang)
    return a


def o_go(an: bool = False, vang: bool = False) -> np.ndarray:
    """Ô nút HUD: viền gỗ, mặt giấy, gờ gỗ dưới; bản ấn tụt xuống. Bản vàng: ô đang được chọn."""
    w, h = 16, 18
    t, l, r, b, than, go = (VANG[4], VANG[3], VANG[1], VANG[0], VANG[2], VANG[1]) if vang else (GO[5], GO[4], GO[2], GO[1], GO[2], GO[1])
    a = khoi(w, h, [2, 1], [VIEN, {"t": t, "l": l, "r": r, "b": b}, than], ruot=GIAY[3])
    m = hop(w, h, [2, 1])
    for _ in range(3):
        m = ndimage.binary_erosion(m, structure=np.ones((3, 3)), border_value=0)
    ys, xs = np.nonzero(m)
    y0, y1 = ys.min(), ys.max()
    for y, x in zip(ys, xs):
        if an:
            c = GIAY[1] if y <= y0 + 1 else GIAY[3]
        else:
            c = GIAY[5] if y == y0 else go if y >= y1 - 1 else GIAY[2] if y == y1 - 2 else GIAY[3]
        a[y, x] = (*c, 255)
    return a


def chip(mau: tuple, an: bool = False, w: int = 12, h: int = 12) -> np.ndarray:
    """Nút nhỏ (chip): dải sáng 1 px, gờ 2 px; bản ấn tụt 1 px."""
    sang, mat, toi, go, go2 = mau
    a = khoi(w, h, [1], [VIEN], ruot=mat)
    m = ndimage.binary_erosion(hop(w, h, [1]), structure=np.ones((3, 3)), border_value=0)
    ys, xs = np.nonzero(m)
    y0, y1 = ys.min(), ys.max()
    for y, x in zip(ys, xs):
        if an:
            c = go if y == y0 else sang if y == y0 + 1 else toi if y == y1 else mat
        else:
            c = sang if y == y0 else go if y == y1 else toi if y == y1 - 1 else mat
        a[y, x] = (*c, 255)
    return a


def khung_go_mong() -> np.ndarray:
    """Khung gỗ mỏng 3 px, ruột giấy lõm: bảng nhỏ trên HUD."""
    return khoi(12, 12, [2, 1], [VIEN, {"t": GO[5], "l": GO[4], "r": GO[2], "b": GO[1]}, GO[3], VIEN,
                                 {"t": GIAY[1], "l": GIAY[2], "b": GIAY[4], "r": GIAY[4]}], ruot=GIAY[3])


def huy_hieu(vang: bool = False) -> np.ndarray:
    m = VANG if vang else DO
    return khoi(10, 10, [2, 1], [VIEN, {"t": m[4], "l": m[3], "b": m[1], "r": m[1]}], ruot=m[2] if vang else m[3])


def thanh() -> np.ndarray:
    """Rãnh thanh tiến độ: gỗ tối lõm."""
    return khoi(10, 10, [1], [VIEN, {"t": (24, 14, 10), "l": (30, 18, 12), "b": (92, 62, 44), "r": (80, 52, 36)}], ruot=(58, 36, 24))


def thanh_day(m: list) -> np.ndarray:
    """Vệt đầy của thanh (lặp ngang): sáng trên, tối dưới, cao 6 px."""
    cot = [m[4], m[3], m[2], m[2], m[1], m[1]] if len(m) >= 5 else m
    a = np.zeros((len(cot), 2, 4), np.uint8)
    for y, c in enumerate(cot):
        a[y, :] = (*c, 255)
    return a


def bong_noi() -> np.ndarray:
    return khoi(12, 13, [2, 1], [VIEN, {"t": GIAY[5], "l": GIAY[5], "b": GIAY[2], "r": GIAY[3]}], ruot=GIAY[5])


def duoi_bong() -> np.ndarray:
    """Đuôi nhọn của bóng nói, nối liền đáy bóng (đáy bóng có viền nên đuôi chừa hàng trên)."""
    hinh = ["XXXXXXXXX", ".XooooX..", "..XooX...", "...XX....", "....X...."]
    a = np.zeros((len(hinh), len(hinh[0]), 4), np.uint8)
    for y, r in enumerate(hinh):
        for x, ch in enumerate(r):
            if ch == "X":
                a[y, x] = (*VIEN, 255)
            elif ch == "o":
                a[y, x] = (*GIAY[5], 255)
    a[0, 1:-1] = (*GIAY[2], 255)  # hàng trên trùng mép dưới bóng: tô màu ruột để liền
    a[0, 0] = a[0, -1] = (*VIEN, 255)
    return a


def duoi_bong_trai() -> np.ndarray:
    """Đuôi bóng nói chỉ sang trái (người nói đứng bên trái bóng): xoay đuôi dưới theo chiều kim đồng hồ.
    Cột phải đè lên viền trái của bóng nên tô màu dải sáng bên trái của bóng (GIAY[5]) cho liền."""
    a = np.rot90(duoi_bong(), k=-1).copy()
    a[1:-1, -1] = (*GIAY[5], 255)
    return a


def ruy_bang(duoi_mau: list | None = None, gap_mau: tuple | None = None, than_mau: list | None = None) -> np.ndarray:
    """Ruy băng đỏ viền vàng làm tiêu đề hộp thoại, hai đuôi chẻ chữ V gập ra sau. Màu đuôi, nếp gập, thân (dải trên xuống)
    đổi được cho ruy băng khác (ruy_bang_ngoc)."""
    w, h = 32, 22
    a = np.zeros((h, w, 4), np.uint8)

    def to(m: np.ndarray, hang: list) -> None:
        trong = ndimage.binary_erosion(m, structure=np.ones((3, 3)), border_value=0)
        ys = np.nonzero(m.any(axis=1))[0]
        for y, x in zip(*np.nonzero(m)):
            if not trong[y, x]:
                a[y, x] = (*VIEN, 255)
            else:
                k = (y - ys.min()) / max(1, ys.max() - ys.min())
                a[y, x] = (*hang[min(len(hang) - 1, int(k * len(hang)))], 255)

    duoi = np.zeros((h, w), bool)
    for x in range(0, 11):  # đuôi trái, chẻ V ở mép ngoài
        lo = 6 + max(0, 3 - x) if x < 4 else 6
        hi = h - 1 - (max(0, 3 - x) if x < 4 else 0)
        duoi[lo:hi + 1, x] = True
    duoi[9:h - 4, 0:3] = False
    duoi[10:h - 5, 3] = False
    duoi |= duoi[:, ::-1]
    to(duoi, duoi_mau or [DO[2], DO[1], DO[1], DO[0]])
    gap = np.zeros((h, w), bool)  # nếp gập tối nối đuôi vào thân
    gap[h - 5:h - 1, 8:11] = True
    gap |= gap[:, ::-1]
    for y, x in zip(*np.nonzero(gap)):
        a[y, x] = (*(gap_mau or DO[0]), 255)
    than = np.zeros((h, w), bool)
    than[1:h - 4, 8:w - 8] = True
    to(than, than_mau or [DO[4], VANG[3], DO[3], DO[3], DO[3], DO[2], DO[2], VANG[2], DO[1]])
    return a


def ruy_bang_ngoc() -> np.ndarray:
    """Ruy băng ngọc viền vàng kim của sinh vật khe nứt (màn kết quả): cùng dáng ruy băng đỏ, thân ngọc 3 tông sáng trên,
    hai sọc vàng kim #F0C254, đuôi ngọc sẫm."""
    return ruy_bang([NGOC[2], NGOC[1], NGOC[1], NGOC[0]], NGOC[0],
                    [NGOC[4], KIM[2], KIM[1], NGOC[3], NGOC[3], NGOC[2], NGOC[2], KIM[1], NGOC[1]])


def khung_ngoc() -> np.ndarray:
    """Ô ngọc viền vàng kim: dòng kỷ vật trên màn kết quả, sao ngọc."""
    return khoi(12, 12, [1], [VIEN, {"t": KIM[2], "l": KIM[1], "b": KIM[0], "r": KIM[0]}, NGOC[1]], ruot=NGOC[3])


def nut_tron(mat: list, r: int = 21, go: int = 3, t: int = 1, vanh: int = 3) -> np.ndarray:
    """Nút tròn lớn: viền vàng nổi, mặt sáng góc trên trái, gờ dày phía dưới.
    r, go, vanh (bề dày vành vàng) tính bằng pixel nghệ thuật của bản gốc; t: số px ảnh cho mỗi pixel đó (t = 2: cùng cỡ,
    gấp đôi số pixel, viền và vành dày t lần nên dáng như bản gốc, còn mép tròn và các dải màu mịn hơn)."""
    d = t * (2 * r + 2)
    rr = (d - 2) / 2
    go = go * t
    h = d + go
    a = np.zeros((h, d, 4), np.uint8)
    yy, xx = np.mgrid[0:h, 0:d]
    cx = cy = rr + 0.5
    dist = np.hypot(xx - cx, yy - cy)
    dist_go = np.hypot(xx - cx, yy - cy - go)
    hinh = dist <= rr + 0.5
    hinh_go = dist_go <= rr + 0.5
    k3 = np.ones((3, 3))
    # gờ dưới
    for y, x in zip(*np.nonzero(hinh_go & ~hinh)):
        a[y, x] = (*VANG[0], 255)
    vien_go = hinh_go & ~ndimage.binary_erosion(hinh_go, structure=k3, iterations=t)
    vien = hinh & ~ndimage.binary_erosion(hinh, structure=k3, iterations=t)
    ruot = ndimage.binary_erosion(hinh, structure=k3, iterations=t)
    vanh = ruot & ~ndimage.binary_erosion(ruot, structure=k3, iterations=vanh * t)
    mat_trong = ruot & ~vanh
    goc = np.arctan2(yy - cy, xx - cx)
    for y, x in zip(*np.nonzero(vanh)):
        s = -np.sin(goc[y, x] + np.pi / 4)  # sáng phía trên trái
        a[y, x] = (*(VANG[4] if s > 0.55 else VANG[3] if s > 0 else VANG[2] if s > -0.6 else VANG[1]), 255)
    for y, x in zip(*np.nonzero(mat_trong)):
        dd = np.hypot(x - cx + rr * 0.35, y - cy + rr * 0.35) / rr
        a[y, x] = (*(mat[4] if dd < 0.25 else mat[3] if dd < 0.62 else mat[2] if dd < 1.05 else mat[1]), 255)
    for y, x in zip(*np.nonzero(vien | (vien_go & ~hinh))):
        a[y, x] = (*VIEN, 255)
    return a


def de_can(r: int = 28, go: int = 2, t: int = 2) -> np.ndarray:
    """Đế cần đi (cần nổi trên điện thoại): đĩa gỗ nhạt viền nâu than, vành gỗ sáng trên trái, lòng lõm (tối trên trái),
    4 khấc tam giác chỉ lên, xuống, trái, phải; gờ gỗ tối phía dưới. r, go, t như nut_tron."""
    d = t * (2 * r + 2)
    rr = (d - 2) / 2
    go = go * t
    h = d + go
    a = np.zeros((h, d, 4), np.uint8)
    yy, xx = np.mgrid[0:h, 0:d]
    cx = cy = rr + 0.5
    hinh = np.hypot(xx - cx, yy - cy) <= rr + 0.5
    hinh_go = np.hypot(xx - cx, yy - cy - go) <= rr + 0.5
    k3 = np.ones((3, 3))
    a[hinh_go & ~hinh] = (*GO[0], 255)
    vien = hinh & ~ndimage.binary_erosion(hinh, structure=k3, iterations=t)
    vien |= hinh_go & ~hinh & ~ndimage.binary_erosion(hinh_go, structure=k3, iterations=t)
    ruot = ndimage.binary_erosion(hinh, structure=k3, iterations=t)
    vanh = ruot & ~ndimage.binary_erosion(ruot, structure=k3, iterations=3 * t)
    ranh = ndimage.binary_erosion(ruot, structure=k3, iterations=3 * t)
    long = ndimage.binary_erosion(ranh, structure=k3, iterations=t)
    ranh &= ~long
    goc = np.arctan2(yy - cy, xx - cx)
    s = -np.sin(goc + np.pi / 4)  # 1 ở trên trái
    for y, x in zip(*np.nonzero(vanh)):
        v = s[y, x]
        a[y, x] = (*(GO[5] if v > 0.55 else GO[4] if v > 0 else GO[3] if v > -0.6 else GO[2]), 255)
    rl = rr - 4 * t  # bán kính lòng; lòng lõm: vành tối hình lưỡi liềm phía trên trái
    for y, x in zip(*np.nonzero(long)):
        dd = np.hypot(x - cx - rl * 0.18, y - cy - rl * 0.18) / rl
        a[y, x] = (*(GO[5] if dd < 0.8 else GO[4] if dd < 1.02 else GO[3]), 255)
    a[ranh] = (*GO[1], 255)
    # khấc: tam giác mũi ra ngoài, cách vành 2 pixel nghệ thuật
    trong = rr - 5 * t
    for hx, hy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        for k in range(3 * t):  # hàng thứ k tính từ mũi, rộng 2k+1 px ảnh
            dd = trong - 2 * t - k
            for j in range(-k, k + 1):
                x = int(round(cx - 0.5 + hx * dd - hy * j)) if hx else int(round(cx - 0.5 + j))
                y = int(round(cy - 0.5 + hy * dd + hx * j)) if hy else int(round(cy - 0.5 + j))
                a[y, x] = (*GO[2], 255)
    a[vien] = (*VIEN, 255)
    return a


# 8 hướng của mũi tên chỉ đích: tên theo hướng mũi nhọn (x sang phải, y xuống dưới)
HUONG_MUI = {(0, 1): "xuong", (1, 1): "xuong-phai", (1, 0): "phai", (1, -1): "len-phai", (0, -1): "len",
             (-1, -1): "len-trai", (-1, 0): "trai", (-1, 1): "xuong-trai"}


def mui_ten(t: int = 2) -> dict[str, np.ndarray]:
    """Mũi tên vàng viền nâu than chỉ tới đích (chuỗi người mới, nhiệm vụ): thân rộng 5, đầu rộng 13, dài 16 pixel nghệ thuật,
    vẽ gấp đôi số pixel như nút tròn (t px ảnh mỗi pixel nghệ thuật). Mỗi hướng là đa giác xoay bội 45 độ rồi raster theo tâm
    ô (không xoay ảnh nên không nhoè); bóng tính sau khi xoay nên hướng nào cũng sáng trên trái, tối dưới phải."""
    goc = [(4, 0), (9, 0), (9, 8), (13, 8), (6.5, 16), (0, 8), (4, 8)]  # chỉ xuống, toạ độ pixel nghệ thuật
    ra = {}
    for k in range(8):
        g = np.radians(45 * k)
        c, s = np.cos(g), np.sin(g)
        p = [((x - 6.5) * c - (y - 8) * s, (x - 6.5) * s + (y - 8) * c) for x, y in goc]
        x0, y0 = min(x for x, _ in p), min(y for _, y in p)
        w = int(np.ceil(max(x for x, _ in p) - x0)) + 2
        h = int(np.ceil(max(y for _, y in p) - y0)) + 2
        im = Image.new("1", (w * t, h * t), 0)
        ImageDraw.Draw(im).polygon([((x - x0 + 1) * t, (y - y0 + 1) * t) for x, y in p], fill=1)
        m = np.array(im, bool)
        vien = m & ~ndimage.binary_erosion(m, structure=np.ones((3, 3)), iterations=t)
        ruot = m & ~vien

        def lech(dx: int, dy: int) -> np.ndarray:
            """ruot dời (dx, dy) px ảnh: ô (x, y) lấy giá trị của ô (x - dx, y - dy), ngoài ảnh là rỗng."""
            o = np.zeros_like(ruot)
            hh, ww = ruot.shape
            o[max(0, dy):hh + min(0, dy), max(0, dx):ww + min(0, dx)] = ruot[max(0, -dy):hh - max(0, dy), max(0, -dx):ww - max(0, dx)]
            return o

        a = np.zeros((*m.shape, 4), np.uint8)
        a[ruot] = (*VANG[2], 255)
        a[ruot & ~lech(2 * t, 2 * t)] = (*VANG[3], 255)
        a[ruot & ~lech(t, t)] = (*VANG[4], 255)
        a[ruot & ~lech(-t, -t)] = (*VANG[1], 255)
        a[vien] = (*VIEN, 255)
        huong = (int(round(-s)), int(round(c)))  # mũi (6.5, 16) xoay quanh tâm
        ra[HUONG_MUI[huong]] = a
    return ra


# nút tròn, mũi tên vẽ ở X_TRON (gấp đôi số pixel); mọi mảnh khác ở x1
TRON = {"nut-cau", "nut-cau-cho", "nut-cau-gap", "nut-cau-keo", "nut-tron", "de-can", "num-can",
        *(f"mui-ten-{h}" for h in HUONG_MUI.values())}


def xu_ly() -> None:
    shutil.rmtree(RA, ignore_errors=True)
    RA.mkdir(parents=True)
    bo = {
        "khung-go": khung_go(), "khung-go-mong": khung_go_mong(), "khung-tre": khung_tre(), "khung-giay": khung_giay(),
        "khung-vang": khung_vang(),
        "khung-toi": khung_toi(), "khung-do": khung_do(), "nhan-go": nhan_go(), "o-go": o_go(), "o-go-an": o_go(True),
        "o-vang": o_go(vang=True),
        "huy-hieu": huy_hieu(), "huy-hieu-vang": huy_hieu(True), "thanh": thanh(),
        "thanh-vang": thanh_day(VANG), "thanh-xanh": thanh_day(XANH), "thanh-do": thanh_day(DO[1:]),
        "bong-noi": bong_noi(), "duoi-bong": duoi_bong(), "duoi-bong-trai": duoi_bong_trai(), "ruy-bang": ruy_bang(),
        "ruy-bang-ngoc": ruy_bang_ngoc(), "khung-ngoc": khung_ngoc(),
        "nut-cau": nut_tron(CAM, t=X_TRON), "nut-cau-cho": nut_tron(GO, t=X_TRON), "nut-cau-gap": nut_tron(DO, t=X_TRON),
        "nut-cau-keo": nut_tron(XANH, t=X_TRON), "nut-tron": nut_tron(GIAY[1:], r=14, go=2, t=X_TRON),
        "de-can": de_can(t=X_TRON), "num-can": nut_tron(DO, r=11, go=2, t=X_TRON, vanh=2),
    }
    for m, mau in NUT.items():
        bo[f"nut-{m}"] = nut(mau)
        bo[f"nut-{m}-an"] = nut(mau, an=True)
        bo[f"chip-{m}"] = chip(mau)
        bo[f"chip-{m}-an"] = chip(mau, an=True)
    for h, a in mui_ten(X_TRON).items():
        bo[f"mui-ten-{h}"] = a
    for ten, a in bo.items():
        anh(a).save(RA / f"{ten}.png")
    XEM.mkdir(parents=True, exist_ok=True)
    bang_xem(bo).save(XEM / "xem-bo-gui.png")


def bang_xem(bo: dict, k: int = 4) -> Image.Image:
    """Bảng xem nhanh: mảnh x1 phóng x4, nút tròn (x2) phóng x2 cho cùng cỡ, trên nền cỏ, tên ghi ngay trên mảnh."""
    o = [(t, anh(a), k // X_TRON if t in TRON else k) for t, a in bo.items()]
    # ô vừa mảnh to nhất (đế cần đi rộng hơn nút câu)
    rong = max(46 * k, max(im.width * kk for _, im, kk in o) + 8)
    cot, cao = 10, max(52 * k, max(im.height * kk for _, im, kk in o) + 22)
    cv = Image.new("RGB", (cot * rong, ((len(o) + cot - 1) // cot) * cao), (119, 201, 71))
    d = ImageDraw.Draw(cv)
    for i, (t, im, kk) in enumerate(o):
        x, y = (i % cot) * rong, (i // cot) * cao
        lon = im.resize((im.width * kk, im.height * kk), Image.Resampling.NEAREST)
        d.text((x + 4, y + 3), t, fill=(42, 26, 20))
        cv.paste(lon, (x + (rong - lon.width) // 2, y + 18), lon)
    return cv


if __name__ == "__main__":
    xu_ly()
