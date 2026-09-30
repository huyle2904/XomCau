"""Tách nhân vật thành mảnh + lớp đồ để ghép rig bằng code (PixiJS).

Game chỉ có một thân nhân vật. Nam và nữ dùng chung thân, tay, chân, mặt; nữ chỉ khác kiểu tóc.
Mọi tóc, áo, quần, dép, nón là lớp riêng gắn vào xương nên dùng được cho cả hai.

Vào:
- 03-asset-xu-ly/nhan-vat/goc/nam-{xuong,trai,len}.png: khung 350x395, neo chân ở giữa đáy,
  đã nâng vùng tối (ra từ nhan_vat_4_huong.py). Thân, mặt và đồ mặc định lấy từ đây.
- 03-asset-xu-ly/nhan-vat/goc/nu-{...}.png: chỉ lấy tóc đuôi ngựa, canh theo mắt vào đầu nam.
- 02-asset-goc/sheet-non.webp: 2 hàng nón (nón lá, mũ tai bèo) x 3 cột (xuống, trái, lên).
- 02-asset-goc/sheet-khan-dong.webp: 1 hàng khăn đóng đỏ x 3 cột (xuống, trái, lên).
- 02-asset-goc/sheet-ca-rac.webp: 3 cột x 4 hàng cá và rác.
Ra (03-asset-xu-ly/nhan-vat/manh/, xoá và xuất lại mỗi lần chạy):
- than/<hướng>-<xương>.png: thân nền (đầu trọc, thân trần mặc quần lót, chân trần).
- do/<ô>/<món>-<hướng>-<xương>.png: tóc, áo, quần, dép, nón. mat/<hướng>-<biểu cảm>.png. ca/<tên>.png.
- xem-nam.png, xem-nu.png: ảnh chọn nhân vật.
- rig.json: xương (ảnh nền, khớp xoay), thứ tự vẽ, đồ theo ô và theo xương, vùng tóc được hiện khi đội
  nón, ô bị che và xương bị ẩn ảnh nền khi mặc món, danh mục tủ đồ, trang phục mặc định của nam và nữ.
Mọi ảnh ở cỡ trên nền 1672px, đã làm mềm như nhan_vat_4_huong.py. Toạ độ trong rig.json tính từ điểm
neo chân, y hướng xuống. Hướng phải = lật hướng trái lúc chạy.

Cách tách:
1. Mảnh: đầu = mọi pixel trên đường cắt cổ; thân = áo, quần, da cổ; tay, chân = các mảng da riêng; dép
   theo chân gần nhất. Pixel viền về mảnh gần nhất, mỗi mảnh giữ thêm viền chung 4px để xoay không hở.
2. Chỗ bị che khi xoay được vá: cổ kéo dài dưới đầu, đầu đùi kéo dài dưới quần, hướng nghiêng vẽ lại
   lưng áo và quần dưới cánh tay. Tay xa, chân xa ở hướng nghiêng là bản tối của tay, chân gần.
3. Mặt: mắt, miệng, má thành lớp mặt; biểu cảm mới vẽ bằng code theo vị trí mắt gốc.
4. Tóc = mảng tối dày của đầu (bỏ nét viền mảnh), loang lại để lấy ngọn tóc, trừ lông mày. Chỗ tóc
   cũ trên đầu nền thay bằng sọ da + viền mới, nên kiểu tóc nào đặt lên cũng không lộ vết tóc cũ.
5. Áo, quần: pixel thân chia theo màu (trắng, xanh đậm, da), viền về vùng gần nhất. Thân nền đổi vùng
   áo thành da, vùng quần thành quần lót. Dép tương tự trên chân; chân nền là bàn chân trần.
6. Biến thể màu: đổi màu vải, giữ sáng tối nếp vải và giữ viền nâu.
7. Nón: đặt theo khung tóc; mỗi nón lưu vùng tóc được hiện (dưới mép vành) để rig cắt tóc bằng mặt nạ.
   Khăn đóng là nón dạng vòng: lỗ giữa vòng được lấp bằng màu lòng khăn.
8. Đồ vẽ bằng code (áo dài đỏ, đồ người nhện, mũ người nhện): tô thẳng lên dáng mảnh thân, tay, chân, đầu
   nền nên khớp tuyệt đối với rig; sáng tối lấy từ ảnh gốc (lọc trung vị để không lộ vết đồ cũ), viền nâu
   giữ độ dày. Áo dài có tà sau vẽ sau hai chân ở hướng nghiêng (mảnh "thanSau"). Đồ liền che quần, dép;
   mũ trùm che tóc, mặt và thay luôn đầu nền (dáng bao lồi của đầu bỏ tai).
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw
from scipy import ndimage
from scipy.spatial import ConvexHull

from nhan_vat_4_huong import CAO_TREN_NEN, LE_X1, nang_vung_toi, thu_nho_khop_nen
from xu_ly_sprite import extract_sprites

GOC = Path(__file__).resolve().parents[1]
VAO = GOC / "03-asset-xu-ly/nhan-vat/goc"
RA = GOC / "03-asset-xu-ly/nhan-vat/manh"
HUONG = ("xuong", "trai", "len")
CAT_CO = 213  # y: trên đường này là đầu
NEO = (175, 395)  # neo chân trong khung gốc 350x395
LE_X, LE_TREN = 60, 110  # nới khung khi xử lý để nón, tóc, tay giơ cao không bị cắt
CHIA_CHAN = {"xuong": 175, "len": 175, "trai": 170}
VIEN_CHUNG = 4  # px: viền chung giữa 2 mảnh, mảnh nào cũng giữ

MAT_HOP = {  # hộp chứa mắt, má, miệng gốc (khung gốc)
    "xuong": [(122, 148, 149, 186), (203, 148, 229, 186), (112, 182, 138, 197), (212, 182, 238, 197), (157, 185, 192, 201)],
    "trai": [(121, 144, 146, 184)],
}
MIENG_NGHIENG = (114, 190)  # hướng nghiêng không có miệng gốc; vẽ mới ở đây

MAU_MAT = (92, 50, 34)
MAU_MIENG = (118, 56, 32)
MAU_LUOI = (226, 120, 104)
MAU_SANG = (255, 250, 240)
MAU_QUAN_LOT = (226, 218, 206)

SO = {"xuong": ((175, 128), 86, 84), "len": ((175, 128), 88, 84), "trai": ((180, 126), 80, 82)}  # sọ: tâm, bán trục
TOC_Y_MAX = {"nam": 214, "nu": 228}  # tóc không xuống dưới dòng này (tóc nữ dài tới vai)
LECH_NU = {"xuong": (-2, -4), "trai": (0, -5), "len": (-2, -1)}  # dời tóc nữ cho khớp mắt/tai của đầu nam

TOC = {"toc-ngan": ("Tóc ngắn", "nam"), "toc-duoi-ngua": ("Tóc đuôi ngựa", "nu")}  # id: (tên, lấy từ sprite)
AO = {  # id: (tên, màu vải; None = giữ màu gốc; 2 màu = sọc ngang)
    "ao-ba-lo-trang": ("Ba lỗ trắng", None),
    "ao-ba-lo-xanh": ("Ba lỗ xanh", (126, 196, 240)),
    "ao-ba-lo-soc": ("Ba lỗ sọc", ((246, 248, 252), (84, 136, 214))),
}
QUAN = {
    "quan-dui-xanh": ("Đùi xanh đậm", None),
    "quan-dui-do": ("Đùi đỏ", (206, 58, 52)),
    "quan-dui-kaki": ("Đùi kaki", (190, 160, 104)),
}
DEP = {
    "dep-lao-xanh": ("Dép lào xanh", None),
    "dep-lao-do": ("Dép lào đỏ", (206, 58, 52)),
}
NON = {  # id: (tên, sheet trong 02-asset-goc, ô theo hướng, hệ số rộng so với tóc, đáy vành y theo hướng)
    "non-la": ("Nón lá", "sheet-non.webp", {"xuong": 2, "trai": 2, "len": 2}, 1.28, {"xuong": 122, "trai": 118, "len": 124}),
    "mu-tai-beo": ("Mũ tai bèo", "sheet-non.webp", {"xuong": 3, "trai": 4, "len": 5}, 1.04, {"xuong": 134, "trai": 130, "len": 136}),
    "khan-dong-do": ("Khăn đóng đỏ", "sheet-khan-dong.webp", {"xuong": 0, "trai": 1, "len": 2}, 0.88, {"xuong": 144, "trai": 138, "len": 146}),
}
SO_HANG_SHEET_NON = {"sheet-non.webp": 2, "sheet-khan-dong.webp": 1}  # 3 cột (xuống, trái, lên) mỗi hàng
MAC_DINH = {
    "nam": {"toc": "toc-ngan", "ao": "ao-ba-lo-trang", "quan": "quan-dui-xanh", "dep": "dep-lao-xanh", "non": None},
    "nu": {"toc": "toc-duoi-ngua", "ao": "ao-ba-lo-trang", "quan": "quan-dui-xanh", "dep": "dep-lao-xanh", "non": None},
}
THU_TU_LOP = ["quan", "ao", "dep", "mat", "toc", "non"]  # thứ tự vẽ các lớp trên cùng một xương, như rig-nhan-vat.js
CA = {  # tên: (ô trong sheet-ca-rac, rộng trên nền px, tên hiển thị, cỡ cm nhỏ nhất, lớn nhất)
    "ca-ro-dong": (0, 44, "Cá Rô Đồng", 8, 22),
    "ca-loc": (1, 58, "Cá Lóc", 25, 70),
    "ca-chep": (2, 54, "Cá Chép", 20, 60),
    "ca-tre-trau": (3, 56, "Cá Trê Trâu", 20, 50),
    "ca-ro-phi-cong": (4, 50, "Cá Rô Phi Công", 15, 35),
    "dep-to-ong": (9, 40, "Dép Tổ Ong", 0, 0),
}


# ---------- phân lớp màu, tách mảnh ----------

def phan_lop(a: np.ndarray) -> dict[str, np.ndarray]:
    rgb = a[..., :3].astype(np.float32) / 255
    co = a[..., 3] > 0
    mx, mn = rgb.max(-1), rgb.min(-1)
    sang, dam = (mx + mn) / 2, mx - mn
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    c = np.maximum(dam, 1e-6)
    hue = np.where(mx == r, ((g - b) / c) % 6, np.where(mx == g, (b - r) / c + 2, (r - g) / c + 4)) * 60
    hue = np.where(dam > 1e-6, hue, 0)
    da = co & (hue > 12) & (hue < 45) & (dam > 0.25) & (sang > 0.45)
    hong = co & ((hue < 12) | (hue > 330)) & (dam > 0.15) & (sang > 0.62)
    trang = co & (sang > 0.78) & (dam < 0.2)
    xanh = co & (hue > 200) & (hue < 260) & (dam > 0.12) & (sang < 0.55) & (sang > 0.18)
    toi = co & ~da & ~hong & ~trang & ~xanh
    return {"co": co, "da": da, "hong": hong, "trang": trang, "xanh": xanh, "toi": toi}


def tach(a: np.ndarray, huong: str) -> dict[str, np.ndarray]:
    """Trả về mặt nạ từng mảnh (có viền chung)."""
    lop = phan_lop(a)
    co = lop["co"]
    h, w = co.shape
    yy, xx = np.mgrid[0:h, 0:w]
    than_duoi = co & (yy > CAT_CO)
    hat = np.zeros((h, w), np.int32)  # 1 đầu 2 thân 3 tayA 4 tayB 5 chânA 6 chânB
    hat[co & (yy <= CAT_CO)] = 1
    ao_quan = than_duoi & (lop["trang"] | (lop["xanh"] & (yy < 342)))
    nhan, n = ndimage.label(lop["da"])
    for i in range(1, n + 1):
        m = (nhan == i) & than_duoi
        if m.sum() < 60:
            continue
        ys, xs = np.nonzero(m)
        if ys.min() >= 330:
            hat[m] = 5 if xs.mean() < CHIA_CHAN[huong] else 6
        elif ys.max() <= 320 and ys.min() >= 215 and xs.max() - xs.min() < 60 and m.sum() > 1500:
            hat[m] = 3 if xs.mean() < NEO[0] else 4
        else:
            ao_quan |= m
    hat[ao_quan & (hat == 0)] = 2
    dep = than_duoi & (yy >= 352) & ~lop["da"] & (hat == 0)
    hat[dep & (xx < CHIA_CHAN[huong])] = 5
    hat[dep & (xx >= CHIA_CHAN[huong])] = 6
    _, (iy, ix) = ndimage.distance_transform_edt(hat == 0, return_indices=True)
    manh = np.where(co, hat[iy, ix], 0)
    vong = ndimage.generate_binary_structure(2, 1)
    ra = {}
    for ten, so in (("dau", 1), ("than", 2), ("tayA", 3), ("tayB", 4), ("chanA", 5), ("chanB", 6)):
        m = manh == so
        if not m.any():
            continue
        if so != 1:
            them = ndimage.binary_dilation(m, vong, iterations=VIEN_CHUNG) & lop["toi"] & (manh != 1)
            m = m | them
        ra[ten] = m
    return ra


def dia(r: int) -> np.ndarray:
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return (x * x + y * y) <= r * r


def vien_ngoai(m: np.ndarray, r: int = 4) -> np.ndarray:
    """Dải pixel sát mép ngoài của mặt nạ (nơi có nét viền bao)."""
    return m & ndimage.binary_dilation(~m, structure=dia(r))


# ---------- vá chỗ khuyết ----------

def keo_dai_len(anh: np.ndarray, m: np.ndarray, hang_mau: int, len_toi: int, cot: np.ndarray | None = None) -> None:
    """Thay các hàng trên hàng mẫu bằng hàng mẫu và kéo dài lên tới len_toi (chỉ trong các cột cho phép)."""
    cot_co = m[hang_mau] if cot is None else (m[hang_mau] & cot)
    xs = np.nonzero(cot_co)[0]
    for y in range(len_toi, hang_mau):
        m[y, xs] = True
        anh[y, xs] = anh[hang_mau, xs]


def lap_vung(anh: np.ndarray, vung: np.ndarray, vong_lap: int = 80) -> None:
    """Vá màu vùng bằng trung bình lan từ viền ngoài vào (đủ tốt cho mảng da phẳng)."""
    rgb = anh[..., :3].astype(np.float32)
    bien = ndimage.binary_dilation(vung, iterations=2) & ~vung
    rgb[vung] = rgb[bien].mean(0)
    for _ in range(vong_lap):
        tb = (np.roll(rgb, 1, 0) + np.roll(rgb, -1, 0) + np.roll(rgb, 1, 1) + np.roll(rgb, -1, 1)) / 4
        rgb[vung] = tb[vung]
    anh[vung, :3] = rgb[vung].round().astype(np.uint8)
    anh[vung, 3] = 255


def ve_lai_lung_nghieng(anh: np.ndarray, than: np.ndarray, tay: np.ndarray) -> np.ndarray:
    """Hướng nghiêng: dựng lại lưng áo và quần nằm dưới cánh tay gần."""
    lop = phan_lop(anh)
    trang = anh[than & lop["trang"], :3].astype(np.float32)
    ao = np.median(trang, 0) * 0.93
    quan = np.median(anh[than & lop["xanh"], :3].astype(np.float32), 0)
    vien = np.median(anh[than & lop["toi"], :3].astype(np.float32), 0)
    lung = np.interp(np.arange(anh.shape[0]), [218, 226, 246, 290, 294, 314, 340], [196, 202, 211, 213, 217, 221, 221])
    ra = than.copy()
    for y in range(218, 316):
        dong = np.nonzero(than[y] | tay[y])[0]
        if not len(dong):
            continue
        x_truoc = np.nonzero(than[y])[0].min() if than[y].any() else dong.min()
        for x in range(x_truoc, int(lung[y]) + 1):
            if than[y, x]:
                continue
            ra[y, x] = True
            anh[y, x, :3] = (vien if x > lung[y] - 4 else (ao if y < 292 else quan)).round().astype(np.uint8)
            anh[y, x, 3] = 255
    return ra


# ---------- mặt ----------

def tach_mat(anh: np.ndarray, dau: np.ndarray, huong: str) -> tuple[np.ndarray, dict[str, tuple[float, float]]]:
    """Tách mắt, má, miệng gốc thành lớp riêng; vá da dưới. Trả về lớp mặt gốc và tâm từng nét."""
    lop = phan_lop(anh)
    net = np.zeros(dau.shape, bool)
    tam = {}
    for i, (x0, y0, x1, y1) in enumerate(MAT_HOP[huong]):
        hop = np.zeros_like(net)
        hop[y0:y1, x0:x1] = True
        m = hop & dau & ~lop["da"]
        m = ndimage.binary_dilation(m, iterations=1) & hop & dau
        net |= m
        ys, xs = np.nonzero(m)
        tam[i] = (float(xs.mean()), float(ys.mean()))
    lop_mat = np.zeros_like(anh)
    lop_mat[net] = anh[net]
    lap_vung(anh, ndimage.binary_dilation(net, iterations=2) & dau)
    return lop_mat, tam


def ve_bieu_cam(goc_mat: np.ndarray, tam: dict, huong: str, kieu: str) -> np.ndarray:
    anh = Image.new("RGBA", (goc_mat.shape[1], goc_mat.shape[0]), (0, 0, 0, 0))
    d = ImageDraw.Draw(anh)
    if huong == "xuong":
        mat = [tam[0], tam[1]]
        mieng = tam[4]
        ma = np.zeros(goc_mat.shape[:2], bool)
        for i in (2, 3):  # giữ má hồng gốc
            x0, y0, x1, y1 = MAT_HOP["xuong"][i]
            ma[y0:y1, x0:x1] = goc_mat[y0:y1, x0:x1, 3] > 0
        nen = np.array(anh)
        nen[ma] = goc_mat[ma]
        anh = Image.fromarray(nen)
        d = ImageDraw.Draw(anh)
    else:
        mat = [tam[0]]
        mieng = MIENG_NGHIENG
    r_mieng = 15 if huong == "xuong" else 7
    for cx, cy in mat:
        if kieu == "vui":
            d.arc([cx - 12, cy - 6, cx + 12, cy + 12], 200, 340, fill=MAU_MAT, width=5)
        elif kieu == "ngac-nhien":
            d.ellipse([cx - 12, cy - 14, cx + 12, cy + 12], fill=MAU_MAT)
            d.ellipse([cx - 7, cy - 10, cx - 1, cy - 4], fill=MAU_SANG)
        elif kieu == "chop-mat":
            d.rounded_rectangle([cx - 10, cy + 1, cx + 10, cy + 6], radius=2, fill=MAU_MAT)
    mx, my = mieng
    if kieu == "vui":
        d.chord([mx - r_mieng, my - 9, mx + r_mieng, my + 13], 0, 180, fill=MAU_MIENG)
        d.chord([mx - r_mieng * 0.5, my + 3, mx + r_mieng * 0.5, my + 13], 0, 180, fill=MAU_LUOI)
    elif kieu == "ngac-nhien":
        rx = 6 if huong == "xuong" else 4
        d.ellipse([mx - rx, my - 4, mx + rx, my + 10], fill=MAU_MIENG)
    elif kieu == "chop-mat" and huong == "xuong":
        nen = np.array(anh)
        x0, y0, x1, y1 = MAT_HOP["xuong"][4]
        giu = goc_mat[y0:y1, x0:x1, 3] > 0
        nen[y0:y1, x0:x1][giu] = goc_mat[y0:y1, x0:x1][giu]
        anh = Image.fromarray(nen)
    return np.array(anh)


# ---------- tóc ----------

def mat_na_toc(a: np.ndarray, y_max: int, loang: int = 9) -> np.ndarray:
    """Tóc = mảng tối dày (mở hình thái bỏ nét viền mảnh 4px) rồi loang lại trong vùng tối để lấy ngọn
    tóc. Dây buộc tóc đỏ tính là tóc."""
    lop = phan_lop(a)
    yy = np.mgrid[0:a.shape[0], 0:a.shape[1]][0]
    rgb = a[..., :3].astype(np.int32)
    day_buoc = (a[..., 3] > 0) & (rgb[..., 0] > 150) & (rgb[..., 1] < 90) & (rgb[..., 2] < 90) & (yy < 110)
    toi = (lop["toi"] | day_buoc) & (yy < y_max)
    loi = ndimage.binary_opening(toi, structure=dia(4))
    nhan, n = ndimage.label(loi)
    co = ndimage.sum(loi, nhan, range(1, n + 1))
    toc = np.isin(nhan, [i + 1 for i, s in enumerate(co) if s > 1500])
    for _ in range(loang):
        toc = ndimage.binary_dilation(toc) & toi
    return toc


def long_may(a: np.ndarray, huong: str) -> np.ndarray:
    """Lông mày: lỗ tối dẹt nằm kín trong da mặt, phía trên mắt. Bên nào chạm tóc (không kín) thì lấy
    đối xứng bên kia qua giữa hai mắt."""
    lop = phan_lop(a)
    yy = np.mgrid[0:a.shape[0], 0:a.shape[1]][0]
    nhan, n = ndimage.label(lop["da"] & (yy < 240))
    may = np.zeros(a.shape[:2], bool)
    if not n:
        return may
    mat_da = nhan == 1 + int(np.argmax(ndimage.sum(lop["da"], nhan, range(1, n + 1))))
    lo, so_lo = ndimage.label(ndimage.binary_fill_holes(mat_da) & ~mat_da)
    mat_x = []
    for i in range(1, so_lo + 1):
        m = lo == i
        ys, xs = np.nonzero(m)
        if len(ys) < 60:
            continue
        cao, rong = np.ptp(ys), np.ptp(xs)
        if cao > 20:
            mat_x.append(xs.mean())
        elif rong > 14 and cao <= 16 and ys.mean() < 150:
            may |= m
    if huong == "xuong" and len(mat_x) == 2:
        giua = sum(mat_x) / 2
        ys, xs = np.nonzero(may)
        xd = np.round(2 * giua - xs).astype(int)
        ok = (xd >= 0) & (xd < a.shape[1])
        may[ys[ok], xd[ok]] = True
    return ndimage.binary_dilation(may, iterations=2)


def dau_troc(anh_dau: np.ndarray, dau: np.ndarray, toc: np.ndarray, may: np.ndarray, huong: str,
             mau_da: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Đầu trọc làm nền cho mọi kiểu tóc: giữ mặt, tai, viền hàm, lông mày; chỗ tóc cũ thành sọ da + viền."""
    lop = phan_lop(anh_dau)
    h, w = dau.shape
    yy, xx = np.mgrid[0:h, 0:w]
    (cx, cy), rx, ry = SO[huong]
    so = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
    giu = dau & ~toc
    goc = ndimage.binary_fill_holes(giu | (so & (yy <= CAT_CO)))
    ngoai = ~goc
    # vệt chân tóc cũ còn trên trán: sát vùng tóc, không phải lông mày, không sát viền ngoài
    vet = giu & ndimage.binary_dilation(toc, structure=dia(4)) & ~may & ~ndimage.binary_dilation(ngoai, structure=dia(6))
    vung = (goc & ~giu) | vet
    ra = anh_dau.copy()
    ra[ngoai] = 0
    ra[vung, :3] = mau_da.round().astype(np.uint8)
    ra[vung, 3] = 255
    lap_vung(ra, vung & ndimage.binary_dilation(giu & ~vet & lop["da"], iterations=8), vong_lap=40)
    mau_vien = np.median(anh_dau[giu & lop["toi"] & (yy > 160), :3].astype(np.float32), 0)
    ra[goc & ndimage.binary_dilation(ngoai, structure=dia(4)) & vung, :3] = mau_vien.round().astype(np.uint8)
    return ra, goc


# ---------- quần áo ----------

def chia_than(anh: np.ndarray, than: np.ndarray) -> np.ndarray:
    """Nhãn từng pixel thân: 1 áo, 2 quần, 3 da; viền về vùng màu gần nhất. Mảng 'xanh' lẻ nhỏ là bóng
    xám xanh trên áo trắng (vd. dưới nách), không phải quần, nên bỏ khỏi hạt giống."""
    lop = phan_lop(anh)
    hat = np.zeros(than.shape, np.int32)
    hat[than & lop["trang"]] = 1
    xanh = than & lop["xanh"]
    nhan, n = ndimage.label(xanh)
    if n:
        co = ndimage.sum(xanh, nhan, range(1, n + 1))
        xanh &= np.isin(nhan, 1 + np.nonzero(co >= 150)[0])
    hat[xanh] = 2
    hat[than & lop["da"]] = 3
    _, (iy, ix) = ndimage.distance_transform_edt(hat == 0, return_indices=True)
    return np.where(than, hat[iy, ix], 0)


def chia_chan(anh: np.ndarray, chan: np.ndarray) -> np.ndarray:
    """Nhãn pixel chân: 1 dép (đế + quai), 2 da; viền về vùng gần nhất."""
    lop = phan_lop(anh)
    yy = np.mgrid[0:chan.shape[0], 0:chan.shape[1]][0]
    hat = np.zeros(chan.shape, np.int32)
    hat[chan & (yy >= 350) & (lop["xanh"] | (lop["toi"] & (yy >= 356)))] = 1
    hat[chan & lop["da"]] = 2
    _, (iy, ix) = ndimage.distance_transform_edt(hat == 0, return_indices=True)
    return np.where(chan, hat[iy, ix], 0)


def than_tran(anh: np.ndarray, than: np.ndarray, nhan: np.ndarray, mau_da: np.ndarray) -> np.ndarray:
    """Thân nền: vùng áo thành da trần, vùng quần thành quần lót sáng; giữ viền ngoài, thêm lưng quần lót."""
    ra = anh.copy()
    ra[~than] = 0
    ngoai = vien_ngoai(than)
    lum = anh[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    ao = than & (nhan == 1) & ~ngoai
    quan = than & (nhan == 2) & ~ngoai
    if ao.any():
        # nếp vải sáng tối giữ nhẹ; nét cổ áo, mép quai (tối) thành da phẳng
        k = np.where(lum < 170, 1.0, np.clip(lum / np.percentile(lum[ao], 75), 0.9, 1.04))[..., None]
        ra[ao, :3] = np.clip(mau_da * k, 0, 255)[ao].round().astype(np.uint8)
    ra[quan, :3] = MAU_QUAN_LOT
    mau_vien = np.median(anh[vien_ngoai(than) & phan_lop(anh)["toi"], :3].astype(np.float32), 0)
    lung = quan & ndimage.binary_dilation(than & (nhan == 1), iterations=3)
    ra[lung, :3] = mau_vien.round().astype(np.uint8)
    return ra


def chan_tran(anh: np.ndarray, chan: np.ndarray, nhan: np.ndarray, mau_da: np.ndarray) -> np.ndarray:
    """Chân nền: chỗ dép thành bàn chân da, giữ viền ngoài."""
    ra = anh.copy()
    ra[~chan] = 0
    ra[chan & (nhan == 1) & ~vien_ngoai(chan), :3] = mau_da.round().astype(np.uint8)
    return ra


def doi_mau(anh: np.ndarray, m: np.ndarray, mau) -> np.ndarray:
    """Đổi màu vải trong m: giữ sáng tối của nếp vải, giữ viền nâu. `mau` là 1 màu hoặc 2 màu (sọc ngang)."""
    ra = anh.copy()
    rgb = anh[..., :3].astype(np.float32)
    lum = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    vai = m & ~((rgb[..., 0] >= rgb[..., 2]) & (lum < 95))
    k = np.clip(lum / np.percentile(lum[vai], 75), 0.35, 1.15)[..., None]
    if isinstance(mau[0], tuple):
        yy = np.mgrid[0:m.shape[0], 0:m.shape[1]][0]
        soc = ((yy - np.nonzero(m)[0].min()) // 16) % 2
        mau_px = np.where(soc[..., None] == 0, np.array(mau[0], np.float32), np.array(mau[1], np.float32))
    else:
        mau_px = np.broadcast_to(np.array(mau, np.float32), rgb.shape)
    ra[vai, :3] = np.clip(mau_px * k, 0, 255)[vai].round().astype(np.uint8)
    return ra


# ---------- đồ vẽ bằng code: vẽ thẳng lên dáng thân nền nên khớp tuyệt đối, sáng tối lấy từ ảnh gốc ----------

LUM = np.array([0.299, 0.587, 0.114], np.float32)
MAU_VIEN = (63, 46, 43)
DO_AO_DAI, VANG, TRANG_LUA = (204, 32, 44), (240, 194, 84), (246, 242, 232)
DO_NHEN, XANH_NHEN, LUOI_NHEN = (206, 36, 42), (42, 78, 168), (44, 24, 36)
DO_VE = {  # id: (tên, ô, các ô bị che khi mặc món này, xương có ảnh nền bị ẩn khi mặc)
    # thân nền ẩn dưới áo phủ kín thân: mép mềm màu sáng của nó không lộ thành vệt ở chỗ giáp tay
    "ao-dai-do": ("Áo dài đỏ", "ao", ["quan"], ["than"]),
    "do-nguoi-nhen": ("Đồ người nhện", "ao", ["quan", "dep"], ["than"]),
    "mu-nguoi-nhen": ("Mũ người nhện", "non", ["toc", "mat"], ["dau"]),
}


def nhuom_phang(anh: np.ndarray, m: np.ndarray, mau, nhom: np.ndarray | None = None) -> np.ndarray:
    """Nhuộm kín vùng m bằng màu mới. Sáng tối lấy theo độ sáng gốc, chuẩn hoá riêng từng nhóm nhãn (áo trắng,
    quần xanh, da...) rồi lọc trung vị để xoá nét mảnh và mép của đồ cũ; nét tối bên trong thành màu phẳng.
    Dải mép ngoài pha giữa màu mới và màu viền theo độ tối gốc: nét viền bao giữ nguyên độ dày, không răng cưa.
    `mau` là 1 màu hoặc ảnh màu (h, w, 3)."""
    ra = anh.copy()
    rgb = anh[..., :3].astype(np.float32)
    lum = rgb @ LUM
    nhan = nhom if nhom is not None else m.astype(np.int32)
    k = np.ones(m.shape, np.float32)
    ref = np.full(m.shape, float(lum[m].max()), np.float32)
    for g in np.unique(nhan[m]):
        vung = m & (nhan == g)
        if vung.sum() < 20:
            continue
        r = np.percentile(lum[vung], 75)
        ref[vung] = r
        kk = np.where(lum < 0.7 * r, 1.0, np.clip(lum / r, 0.82, 1.08))
        k[vung] = kk[vung]
    k = ndimage.median_filter(k, size=7)
    mau_px = np.asarray(mau, np.float32)
    if mau_px.ndim == 1:
        mau_px = np.broadcast_to(mau_px, rgb.shape)
    vien = np.array(MAU_VIEN, np.float32)
    w = np.clip((ref - lum) / np.maximum(ref - float(vien @ LUM), 1), 0, 1) * vien_ngoai(m)
    moi = mau_px * k[..., None] * (1 - w[..., None]) + vien * w[..., None]
    ra[m, :3] = np.clip(moi, 0, 255)[m].round().astype(np.uint8)
    return ra


def ve_luoi(anh: np.ndarray, m: np.ndarray, tam: tuple[float, float], so_tia: int = 10, buoc: int = 22, day: int = 3) -> None:
    """Lưới nhện: tia từ tâm + vòng đồng tâm, chỉ vẽ trong m (trừ mép ngoài)."""
    h, w = m.shape
    lop = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(lop)
    cx, cy = tam
    r_max = int(np.hypot(w, h))
    for i in range(so_tia):
        a = 2 * np.pi * i / so_tia + 0.2
        d.line([(cx, cy), (cx + r_max * np.cos(a), cy + r_max * np.sin(a))], fill=255, width=day)
    for r in range(buoc, r_max, buoc):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=day)
    anh[(np.array(lop) > 0) & m & ~vien_ngoai(m, 3), :3] = LUOI_NHEN


def ve_nhen(anh: np.ndarray, cx: float, cy: float, s: float) -> np.ndarray:
    """Biểu tượng con nhện trên ngực/lưng."""
    im = Image.fromarray(anh, "RGBA")
    d = ImageDraw.Draw(im)
    c = LUOI_NHEN + (255,)
    d.ellipse([cx - 0.15 * s, cy - 0.45 * s, cx + 0.15 * s, cy - 0.15 * s], fill=c)
    d.ellipse([cx - 0.2 * s, cy - 0.18 * s, cx + 0.2 * s, cy + 0.55 * s], fill=c)
    chan = [((0.35, -0.3), (0.5, -0.75)), ((0.4, -0.05), (0.72, -0.3)), ((0.4, 0.12), (0.72, 0.42)), ((0.35, 0.3), (0.5, 0.8))]
    for sx in (-1, 1):
        for (kx, ky), (fx, fy) in chan:
            d.line([(cx, cy), (cx + sx * kx * s, cy + ky * s), (cx + sx * fx * s, cy + fy * s)], fill=c, width=max(2, round(s / 11)), joint="curve")
    return np.array(im)


def ve_mat_nhen(anh: np.ndarray, tam: tuple[float, float], rx: float, ry: float, nghieng: float) -> np.ndarray:
    """Mắt mặt nạ người nhện: hình bầu dục nghiêng, trắng, viền đen dày."""
    im = Image.fromarray(anh, "RGBA")
    d = ImageDraw.Draw(im)
    t = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    x, y = rx * np.cos(t), ry * np.sin(t)
    a = np.radians(nghieng)
    cx, cy = tam
    diem = [(cx + xi * np.cos(a) - yi * np.sin(a), cy + xi * np.sin(a) + yi * np.cos(a)) for xi, yi in zip(x, y)]
    d.polygon(diem, fill=(250, 250, 246, 255), outline=LUOI_NHEN + (255,), width=5)
    return np.array(im)


def ve_hoa(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float) -> None:
    """Hoa văn 5 cánh màu vàng trên tà áo dài."""
    for i in range(5):
        a = -np.pi / 2 + 2 * np.pi * i / 5
        px, py = cx + r * 0.62 * np.cos(a), cy + r * 0.62 * np.sin(a)
        d.ellipse([px - r * 0.42, py - r * 0.42, px + r * 0.42, py + r * 0.42], fill=VANG + (255,))
    d.ellipse([cx - r * 0.3, cy - r * 0.3, cx + r * 0.3, cy + r * 0.3], fill=(250, 226, 150, 255))


def ve_ta(tren: tuple[float, float, float], duoi: tuple[float, float, float], hoa: list[tuple[float, float]]) -> tuple[np.ndarray, np.ndarray]:
    """Tà áo dài: từ eo (y, x trái, x phải) rủ xuống gấu (y, x trái, x phải), bo tròn góc gấu; sáng giữa
    tối mép như lụa rủ, gấu viền vàng, vài bông hoa văn, viền nâu hai bên và gấu (mép eo liền với thân áo)."""
    (y0, a0, b0), (y1, a1, b1) = tren, duoi
    bo = 9
    diem = [(a0, y0), (b0, y0), (b1, y1 - bo), (b1 - bo * 0.3, y1 - bo * 0.3), (b1 - bo, y1),
            (a1 + bo, y1), (a1 + bo * 0.3, y1 - bo * 0.3), (a1, y1 - bo)]
    im = Image.new("RGBA", (350, 395), (0, 0, 0, 0))
    ImageDraw.Draw(im).polygon(diem, fill=DO_AO_DAI + (255,))
    a = np.array(im)
    m = a[..., 3] > 0
    ys, xs = np.nonzero(m)
    for y in np.unique(ys):
        cot = xs[ys == y]
        giua, nua = (cot.min() + cot.max()) / 2, max(1.0, (cot.max() - cot.min()) / 2)
        k = 1.06 - 0.22 * (np.abs(cot - giua) / nua) ** 2
        a[y, cot, :3] = np.clip(np.array(DO_AO_DAI, np.float32) * k[:, None], 0, 255).round().astype(np.uint8)
    hang = np.mgrid[0:395, 0:350][0]
    a[m & (hang >= ys.max() - 10) & (hang <= ys.max() - 7), :3] = VANG
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    for cx, cy in hoa:
        ve_hoa(d, cx, cy, 7)
    a = np.array(im)
    a[vien_ngoai(m, 3) & (hang > y0 + 3), :3] = MAU_VIEN
    return a, m


def chong(duoi: np.ndarray, tren: np.ndarray) -> np.ndarray:
    """Đặt lớp `tren` lên `duoi` (cả hai RGBA, alpha nhị phân)."""
    ra = duoi.copy()
    co = tren[..., 3] > 0
    ra[co] = tren[co]
    return ra


def ranh_vai(anh: np.ndarray, vung: np.ndarray, ben_kia: np.ndarray) -> None:
    """Nét viền nâu 2px ở phía `vung` dọc chỗ giáp `ben_kia` (ranh giới hai mảng vải khác màu)."""
    anh[vung & ndimage.binary_dilation(ben_kia, iterations=2), :3] = MAU_VIEN


def ao_dai(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Áo dài đỏ: thân áo tới eo, tay áo dài tới cổ tay, tà trước/sau rủ tới mắt cá, quần lụa trắng lộ ở xẻ tà.
    Hướng nghiêng: tà sau nằm sau chân nên ra xương riêng 'thanSau'."""
    yy = np.mgrid[0:395, 0:350][0]
    lua = than & (nhan == 2) & (yy >= 290)  # quần lụa chỉ lộ dưới eo (chỗ xẻ tà); trên eo là thân áo
    img = nhuom_phang(anh_than, than, np.where(lua[..., None], np.array(TRANG_LUA, np.float32), np.array(DO_AO_DAI, np.float32)), nhan)
    ranh_vai(img, than & ~lua, lua)
    m = than.copy()
    ra = {}
    if huong == "xuong":  # đường cài khuy chéo từ cổ sang nách phải (bên trái màn hình)
        im = Image.fromarray(img, "RGBA")
        d = ImageDraw.Draw(im)
        duong = [(172, 238), (160, 245), (148, 252), (136, 262)]
        d.line(duong, fill=VANG + (255,), width=3, joint="curve")
        for x, y in duong[:3]:
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(250, 226, 150, 255))
        img = np.array(im)
    if huong in ("xuong", "len"):
        ta, mta = ve_ta((286, 131, 219), (372, 122, 228), [(150, 345), (200, 352), (175, 325)])
        img, m = chong(img, ta), m | mta
    else:  # tà trước đè lên chân; tà sau nằm sau chân, phần ngang hông phủ lên thân để chỉ lộ quần ở chỗ xẻ tà
        ta, mta = ve_ta((286, 131, 175), (372, 112, 166), [(140, 348)])
        sau, msau = ve_ta((286, 196, 229), (374, 204, 250), [(229, 350)])
        hong = msau & than
        img[hong] = sau[hong]
        img, m = chong(img, ta), m | mta
        ra["thanSau"] = (sau, msau)
    ra["than"] = (img, m)
    for ten, (src, tm, k) in tay.items():
        co_tay = np.nonzero(tm)[0].max() - 26
        vai = tm & (yy < co_tay)
        img = nhuom_phang(src, vai, DO_AO_DAI)
        img[vai & (yy >= co_tay - 8) & (yy < co_tay - 4), :3] = VANG
        img[vai & (yy >= co_tay - 4), :3] = MAU_VIEN
        ra[ten] = (lam_toi(img, k), vai)
    for ten, (src, cm, k) in chan.items():
        ong = cm & (yy < 366)
        img = nhuom_phang(src, ong, TRANG_LUA)
        img[ong & (yy >= 362), :3] = MAU_VIEN
        ra[ten] = (lam_toi(img, k), ong)
    return ra


def do_nguoi_nhen(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Đồ người nhện: áo đỏ có lưới và biểu tượng nhện, quần xanh theo đúng dáng quần gốc, tay đỏ (cả găng),
    chân xanh, giày đỏ có lưới."""
    yy = np.mgrid[0:395, 0:350][0]
    do, xanh = than & (nhan != 2), than & (nhan == 2)
    img = nhuom_phang(anh_than, than, np.where(do[..., None], np.array(DO_NHEN, np.float32), np.array(XANH_NHEN, np.float32)), nhan)
    tam = {"xuong": (175, 256), "trai": (150, 252), "len": (175, 262)}[huong]
    ve_luoi(img, do, tam, so_tia=8 if huong == "trai" else 10, buoc=26)
    ranh_vai(img, do, xanh)
    if huong != "trai":
        img = ve_nhen(img, *tam, 30 if huong == "xuong" else 38)
    ra = {"than": (img, than)}
    for ten, (src, tm, k) in tay.items():
        ys, xs = np.nonzero(tm)
        img = nhuom_phang(src, tm, DO_NHEN)
        ve_luoi(img, tm, (xs[ys < ys.min() + 12].mean(), ys.min()), so_tia=7, buoc=26)
        ra[ten] = (lam_toi(img, k), tm)
    for ten, (src, cm, k) in chan.items():
        giay = cm & (yy >= 354)
        img = nhuom_phang(src, cm, np.where(giay[..., None], np.array(DO_NHEN, np.float32), np.array(XANH_NHEN, np.float32)))
        ys, xs = np.nonzero(giay)
        ve_luoi(img, giay, (xs.mean(), 354), so_tia=7, buoc=20)
        ranh_vai(img, giay, cm & ~giay)
        ra[ten] = (lam_toi(img, k), cm)
    return ra


def bao_loi(m: np.ndarray) -> np.ndarray:
    """Bao lồi của mặt nạ (tô kín đa giác bao)."""
    ys, xs = np.nonzero(m)
    p = np.column_stack([xs, ys])
    im = Image.new("L", (m.shape[1], m.shape[0]), 0)
    ImageDraw.Draw(im).polygon([tuple(map(int, p[i])) for i in ConvexHull(p).vertices], fill=255)
    return (np.array(im) > 0) | m


def mu_nguoi_nhen(huong: str, troc: np.ndarray, dau_nen: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Mũ trùm kín đầu, thay luôn đầu nền (rig ẩn ảnh đầu nền khi đội): dáng là bao lồi của đầu đã bỏ tai nên
    tròn trơn như đầu trùm vải, lưới toả từ giữa mặt, mắt trắng viền đen."""
    yy, xx = np.mgrid[0:395, 0:350]
    (cx, cy), rx, ry = SO[huong]
    so = ((xx - cx) / (rx * 1.03)) ** 2 + ((yy - cy) / (ry * 1.03)) ** 2 <= 1
    tai = ~so & ((xx < 104) | (xx > 246)) if huong != "trai" else np.zeros_like(dau_nen)  # tai nghiêng nằm trong dáng đầu
    mu = bao_loi(dau_nen & ~tai)
    src = troc.copy()
    them = mu & ~dau_nen
    src[them, :3] = DO_NHEN
    src[them, 3] = 255
    img = nhuom_phang(src, mu, DO_NHEN)
    ve_luoi(img, mu, {"xuong": (175, 178), "trai": (134, 176), "len": (175, 118)}[huong], so_tia=10, buoc=28)
    img[vien_ngoai(mu, 3), :3] = MAU_VIEN
    if huong == "xuong":
        img = ve_mat_nhen(img, (141, 163), 18, 24, 28)
        img = ve_mat_nhen(img, (209, 163), 18, 24, -28)
    elif huong == "trai":
        img = ve_mat_nhen(img, (131, 160), 13, 22, 18)
    return img, mu


# ---------- chuyển về cỡ trên nền ----------

class Khung:
    """Đổi toạ độ khung gốc sang toạ độ rig (px trên nền, gốc tại neo chân)."""

    def __init__(self, ti_le: float) -> None:
        self.w, self.h = 350 + 2 * LE_X, 395 + LE_TREN
        self.ti_le = ti_le
        self.sx = round(self.w * ti_le) / self.w
        self.sy = round(self.h * ti_le) / self.h
        self.neo = ((NEO[0] + LE_X) * self.sx + LE_X1, (NEO[1] + LE_TREN) * self.sy + LE_X1)

    def diem(self, x: float, y: float) -> list[float]:
        return [round((x - NEO[0]) * self.sx, 2), round((y - NEO[1]) * self.sy, 2)]

    def lop(self, anh_goc: np.ndarray, m: np.ndarray | None = None, dich: tuple[int, int] = (0, 0)) -> tuple[Image.Image, list[float]]:
        """Đặt lớp vào khung nới (dời `dich` px), thu nhỏ + làm mềm, cắt sát; trả về ảnh và góc trên trái."""
        khung = np.zeros((self.h, self.w, 4), np.uint8)
        src = anh_goc.copy()
        if m is not None:
            src[~m] = 0
        dx, dy = dich
        khung[LE_TREN + dy:LE_TREN + dy + 395, LE_X + dx:LE_X + dx + 350] = src
        return self.lop_khung(khung)

    def lop_khung(self, khung: np.ndarray) -> tuple[Image.Image, list[float]]:
        nho = thu_nho_khop_nen(khung, self.ti_le)
        ys, xs = np.nonzero(nho[..., 3] > 2)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        return Image.fromarray(nho[y0:y1, x0:x1], "RGBA"), [round(x0 - self.neo[0], 2), round(y0 - self.neo[1], 2)]


def diem_khop(m: np.ndarray, tren: bool = True, sau: int = 12) -> tuple[float, float]:
    ys, xs = np.nonzero(m)
    if tren:
        y = ys.min()
        return float(xs[ys < y + sau].mean()), float(y + sau)
    y = ys.max()
    return float(xs[ys > y - sau].mean()), float(y - sau)


def lam_toi(anh: np.ndarray, k: float) -> np.ndarray:
    ra = anh.copy()
    ra[..., :3] = (ra[..., :3].astype(np.float32) * k).round().astype(np.uint8)
    return ra


# ---------- nón ----------

def nhom_non(sheet: Path, so_hang: int) -> list[np.ndarray]:
    """Cắt tấm nón theo lưới 3 cột (2 hàng nón thường, 1 hàng khăn). Nón lá bỏ quai; khăn vòng lấp lỗ giữa."""
    ra = []
    for i, s in enumerate(extract_sprites(Image.open(sheet), cols=3, rows=so_hang)):
        a = np.array(s)
        a[..., :3] = nang_vung_toi(a[..., :3]).round().astype(np.uint8)
        if so_hang == 2 and i < 3:  # nón lá: bỏ quai và hạt khoá quai, chỉ giữ mảng lá lớn nhất + viền của nó
            lop = phan_lop(a)
            rom = (a[..., 3] > 0) & ~lop["toi"]
            nhan, n = ndimage.label(rom)
            if n:
                lon_nhat = 1 + int(np.argmax(ndimage.sum(rom, nhan, range(1, n + 1))))
                rom = ndimage.binary_fill_holes(ndimage.binary_closing(nhan == lon_nhat, iterations=3))
            giu = ndimage.binary_dilation(rom, iterations=7)
            a[~giu] = 0
            ys, xs = np.nonzero(a[..., 3])
            a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        elif so_hang == 1:  # khăn vòng: lỗ giữa vòng lấp bằng màu vải lòng khăn để đội như mũ
            co = a[..., 3] > 0
            lo = ndimage.binary_fill_holes(co) & ~co
            if lo.any():
                lap_vung(a, lo, vong_lap=60)
        ra.append(a)
    return ra


def dat_non(non: np.ndarray, rong: float, day_y: float, giua_x: float) -> np.ndarray:
    """Đặt nón vào khung gốc nới (h x w): co giãn theo bề rộng, đáy vành ở day_y, tâm ở giua_x."""
    k = rong / non.shape[1]
    anh = Image.fromarray(non, "RGBA")
    anh = anh.convert("RGBa").resize((max(1, round(non.shape[1] * k)), max(1, round(non.shape[0] * k))), Image.Resampling.BOX).convert("RGBA")
    a = np.array(anh)
    a[..., 3] = np.where(a[..., 3] >= 128, 255, 0)
    h, w = 395 + LE_TREN, 350 + 2 * LE_X
    khung = np.zeros((h, w, 4), np.uint8)
    x0 = int(round(giua_x + LE_X - a.shape[1] / 2))
    y0 = int(round(day_y + LE_TREN - a.shape[0]))
    khung[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a
    return khung


def vung_toc_hien(kn: np.ndarray, khung: Khung) -> list[list[float]]:
    """Đa giác vùng tóc được hiện khi đội nón (toạ độ rig): mọi thứ dưới mép vành; tóc phía trên bị cắt.
    Ngoài bề ngang nón, giữ độ cao mép vành ở hai đầu."""
    vanh = kn[..., 3] > 0
    cot = vanh.any(0)
    day = np.where(cot, vanh.shape[0] - 1 - np.argmax(vanh[::-1], 0), 0)
    trai, phai = np.nonzero(cot)[0][[0, -1]]
    day[:trai] = day[trai]
    day[phai + 1:] = day[phai]
    xs = list(range(0, kn.shape[1], 6)) + [kn.shape[1] - 1]
    diem = [khung.diem(x - LE_X, day[x] - 2 - LE_TREN) for x in xs]
    return diem + [khung.diem(xs[-1] - LE_X, 395 + 80), khung.diem(xs[0] - LE_X, 395 + 80)]


# ---------- chạy ----------

def xu_ly() -> None:
    shutil.rmtree(RA, ignore_errors=True)
    for thu_muc in ("than", "mat", "ca", *(f"do/{o}" for o in ("toc", "ao", "quan", "dep", "non"))):
        (RA / thu_muc).mkdir(parents=True, exist_ok=True)
    goc_xuong = np.array(Image.open(VAO / "nam-xuong.png").convert("RGBA"))
    cao = np.ptp(np.nonzero(goc_xuong[..., 3])[0]) + 1
    khung = Khung(CAO_TREN_NEN / cao)
    ds_non = {s: nhom_non(GOC / "02-asset-goc" / s, n) for s, n in SO_HANG_SHEET_NON.items()}
    yy = np.mgrid[0:395, 0:350][0]
    lop_xuong = phan_lop(goc_xuong)
    mau_da = np.median(goc_xuong[lop_xuong["da"] & (yy > 110) & (yy < 150), :3].astype(np.float32), 0)  # da trán
    rig = {
        "tiLe": round(khung.ti_le, 6),
        "huong": {},
        "tuDo": {
            "toc": [{"id": k, "ten": v[0]} for k, v in TOC.items()],
            "ao": [{"id": k, "ten": v[0]} for k, v in AO.items()] + [{"id": k, "ten": v[0]} for k, v in DO_VE.items() if v[1] == "ao"],
            "quan": [{"id": k, "ten": v[0]} for k, v in QUAN.items()],
            "dep": [{"id": k, "ten": v[0]} for k, v in DEP.items()],
            "non": [{"id": k, "ten": v[0]} for k, v in NON.items()] + [{"id": k, "ten": v[0]} for k, v in DO_VE.items() if v[1] == "non"],
        },
        "macDinh": MAC_DINH,
        "ca": {},
    }

    def xuat(ten: str, src: np.ndarray, m: np.ndarray | None = None, dich: tuple[int, int] = (0, 0),
             thay_nen: bool = False) -> dict:
        """Xuất một mảnh. `thay_nen`: mảnh thay chỗ ảnh nền của xương (nền bị ẩn khi mặc), nên mép mềm được
        làm đặc như khi hai lớp nền + đồ chồng nhau; không thì mép mỏng hơn đồ thường và lộ nền phía sau."""
        img, xy = khung.lop(src, m, dich)
        if thay_nen:
            a = np.array(img)
            a[..., 3] = np.round(255 * (1 - (1 - a[..., 3] / 255) ** 2)).astype(np.uint8)
            img = Image.fromarray(a, "RGBA")
        img.save(RA / ten)
        return {"anh": ten, "x": xy[0], "y": xy[1]}

    for huong in HUONG:
        anh = np.array(Image.open(VAO / f"nam-{huong}.png").convert("RGBA"))
        m = tach(anh, huong)
        than, dau = m["than"], m["dau"]
        # cổ kéo dài dưới đầu (chỉ các cột cổ), ghi vào bản của thân để không đè cằm của đầu
        co_cot = np.zeros(anh.shape[1], bool)
        co_cot[np.nonzero(phan_lop(anh)["da"][CAT_CO + 11] & than[CAT_CO + 11])[0]] = True
        anh_than = anh.copy()
        keo_dai_len(anh_than, than, CAT_CO + 11, CAT_CO - 18, co_cot)
        anh_chan = anh.copy()
        if huong == "trai":
            tay = m["tayB"]
            # bỏ viền tay dính vào thân trước khi vẽ lại lưng, không thì còn bóng tay trên áo
            than = ve_lai_lung_nghieng(anh_than, than & ~tay, tay)
            gan = m["chanB"] | (m["chanA"] & (yy >= 356))
            y_dau = np.nonzero(gan)[0].min()
            keo_dai_len(anh_chan, gan, y_dau + 7, y_dau - 16)
            chan = {"chanXa": (gan, 0.82), "chanGan": (gan, 1.0)}
            tay_ds = {"tayXa": (tay, 0.8), "tayGan": (tay, 1.0)}
            thu_tu = ["chanXa", "chanGan", "tayXa", "than", "tayGan", "dau"]
            tay_cam = "tayGan"
        else:
            for ten in ("chanA", "chanB"):
                y_dau = np.nonzero(m[ten])[0].min()
                keo_dai_len(anh_chan, m[ten], y_dau + 7, y_dau - 16)
            chan = {"chanA": (m["chanA"], 1.0), "chanB": (m["chanB"], 1.0)}
            tay_ds = {"tayA": (m["tayA"], 1.0), "tayB": (m["tayB"], 1.0)}
            thu_tu = ["chanA", "chanB", "tayA", "tayB", "than", "dau"]
            tay_cam = "tayB"
        xuong = {}
        do = {o: {} for o in ("toc", "ao", "quan", "dep", "non")}
        # thân nền + áo + quần
        nhan = chia_than(anh_than, than)
        xuong["than"] = {**xuat(f"than/{huong}-than.png", than_tran(anh_than, than, nhan, mau_da), than), "khop": khung.diem(NEO[0], 330.0)}
        for o, bang, so in (("ao", AO, 1), ("quan", QUAN, 2)):
            vai = than & (nhan == so)
            for id_, (_, mau) in bang.items():
                src = anh_than if mau is None else doi_mau(anh_than, vai, mau)
                do[o][id_] = {"than": xuat(f"do/{o}/{id_}-{huong}-than.png", src, vai)}
        # chân nền + dép
        chan_src = {}
        for ten, (cm, k) in chan.items():
            nc = chia_chan(anh_chan, cm)
            nen = chan_tran(anh_chan, cm, nc, mau_da)
            chan_src[ten] = (nen, cm, k)
            xuong[ten] = {**xuat(f"than/{huong}-{ten}.png", lam_toi(nen, k), cm), "khop": khung.diem(*diem_khop(cm))}
            dep = cm & (nc == 1)
            for id_, (_, mau) in DEP.items():
                src = anh_chan if mau is None else doi_mau(anh_chan, dep, mau)
                do["dep"].setdefault(id_, {})[ten] = xuat(f"do/dep/{id_}-{huong}-{ten}.png", lam_toi(src, k), dep)
        tay_src = {}
        for ten, (tm, k) in tay_ds.items():
            tay_src[ten] = (anh, tm, k)
            xuong[ten] = {**xuat(f"than/{huong}-{ten}.png", lam_toi(anh, k), tm), "khop": khung.diem(*diem_khop(tm))}
        # đồ vẽ bằng code phủ nhiều xương (thân, tay, chân; tà sau của áo dài nằm sau chân)
        for id_, ham in (("ao-dai-do", ao_dai), ("do-nguoi-nhen", do_nguoi_nhen)):
            manh_mon = ham(huong, anh_than, than, nhan, tay_src, chan_src)
            do["ao"][id_] = {ten: xuat(f"do/ao/{id_}-{huong}-{ten}.png", img, mm, thay_nen=ten in DO_VE[id_][3])
                             for ten, (img, mm) in manh_mon.items()}
            do["ao"][id_].update(che=DO_VE[id_][2], anNen=DO_VE[id_][3])
        # đầu: lớp mặt, đầu trọc, tóc
        anh_dau = anh.copy()
        mat = {}
        if huong in MAT_HOP:
            goc_mat, tam = tach_mat(anh_dau, dau, huong)
            for kieu in ("binh-thuong", "vui", "ngac-nhien", "chop-mat"):
                lop_mat = goc_mat if kieu == "binh-thuong" else ve_bieu_cam(goc_mat, tam, huong, kieu)
                mat[kieu] = xuat(f"mat/{huong}-{kieu}.png", lop_mat)
        may = long_may(anh, huong)
        toc = mat_na_toc(anh, TOC_Y_MAX["nam"]) & ~may & dau
        troc, dau_nen = dau_troc(anh_dau, dau, toc, may, huong, mau_da)
        khop_dau = (NEO[0] if huong != "trai" else 178.0, float(CAT_CO))
        xuong["dau"] = {**xuat(f"than/{huong}-dau.png", troc, dau_nen), "khop": khung.diem(*khop_dau)}
        manh = xuat(f"do/non/mu-nguoi-nhen-{huong}-dau.png", *mu_nguoi_nhen(huong, troc, dau_nen), thay_nen=True)
        do["non"]["mu-nguoi-nhen"] = {"dau": manh, "dinh": manh["y"], "che": DO_VE["mu-nguoi-nhen"][2], "anNen": DO_VE["mu-nguoi-nhen"][3]}
        for id_, (_, gioi) in TOC.items():
            src = anh if gioi == "nam" else np.array(Image.open(VAO / f"{gioi}-{huong}.png").convert("RGBA"))
            mm = toc if gioi == "nam" else mat_na_toc(src, TOC_Y_MAX[gioi]) & ~long_may(src, huong)
            manh = xuat(f"do/toc/{id_}-{huong}-dau.png", src, mm, (0, 0) if gioi == "nam" else LECH_NU[huong])
            do["toc"][id_] = {"dau": manh, "dinh": manh["y"]}
        # nón: đặt theo khung đầu gốc (có tóc) như trước
        ys, xs = np.nonzero(dau)
        rong_dau = xs.max() - xs.min()
        for id_, (_, sheet, o_sheet, he_so, day) in NON.items():
            kn = dat_non(ds_non[sheet][o_sheet[huong]], rong_dau * he_so, day[huong], (xs.min() + xs.max()) / 2)
            img, xy = khung.lop_khung(kn)
            ten_anh = f"do/non/{id_}-{huong}-dau.png"
            img.save(RA / ten_anh)
            do["non"][id_] = {"dau": {"anh": ten_anh, "x": xy[0], "y": xy[1]}, "dinh": xy[1], "tocHien": vung_toc_hien(kn, khung)}
        rig["huong"][huong] = {
            "xuong": xuong,
            "thuTu": thu_tu,
            "tayCam": tay_cam,
            "banTay": khung.diem(*diem_khop(tay_ds[tay_cam][0], tren=False, sau=8)),
            "dinhDau": khung.diem(float((xs.min() + xs.max()) / 2), float(np.nonzero(dau_nen)[0].min())),
            "mat": mat,
            "do": do,
        }
    sheet_ca = extract_sprites(Image.open(GOC / "02-asset-goc/sheet-ca-rac.webp"), cols=3, rows=4)
    for ten, (o, rong, ten_hien, nho, lon) in CA.items():
        s = np.array(sheet_ca[o])
        s[..., :3] = nang_vung_toi(s[..., :3]).round().astype(np.uint8)
        Image.fromarray(thu_nho_khop_nen(s, rong / s.shape[1]), "RGBA").save(RA / "ca" / f"{ten}.png")
        rig["ca"][ten] = {"anh": f"ca/{ten}.png", "ten": ten_hien, "cm": [nho, lon]}
    for gioi, tp in MAC_DINH.items():
        anh_xem(rig, tp).save(RA / f"xem-{gioi}.png")
    (RA / "rig.json").write_text(json.dumps(rig, ensure_ascii=False, indent=1), encoding="utf-8")


def anh_xem(rig: dict, tp: dict, phong: int = 2) -> Image.Image:
    """Ảnh chọn nhân vật: hướng xuống, tư thế đứng, ghép đúng luật của rig: lớp sau chân, thứ tự xương và lớp,
    ô bị che, ảnh nền bị ẩn, tóc cắt dưới vành nón."""
    h = rig["huong"]["xuong"]
    cv = Image.new("RGBA", (130, 140), (0, 0, 0, 0))
    goc = (65, 128)
    mon = {o: h["do"][o][i] for o, i in tp.items() if i}
    che = {c for m in mon.values() for c in m.get("che", [])}
    an_nen = {x for m in mon.values() for x in m.get("anNen", [])}

    def dan(p: dict, cat: list | None = None) -> None:
        lop = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        lop.alpha_composite(Image.open(RA / p["anh"]).convert("RGBA"), (round(goc[0] + p["x"]), round(goc[1] + p["y"])))
        if cat:
            vung = Image.new("L", cv.size, 0)
            ImageDraw.Draw(vung).polygon([(goc[0] + x, goc[1] + y) for x, y in cat], fill=255)
            lop.putalpha(ImageChops.multiply(lop.getchannel("A"), vung))
        cv.alpha_composite(lop)

    for ten in ["thanSau", *h["thuTu"]]:
        if ten in h["xuong"] and ten not in an_nen:
            dan(h["xuong"][ten])
        for o in THU_TU_LOP:
            if o in che:
                continue
            if o == "mat":
                if ten == "dau":
                    dan(h["mat"]["binh-thuong"])
            elif o in mon and ten in mon[o]:
                dan(mon[o][ten], mon["non"].get("tocHien") if o == "toc" and "non" in mon else None)
    return cv.resize((cv.width * phong, cv.height * phong), Image.Resampling.LANCZOS)


if __name__ == "__main__":
    xu_ly()
