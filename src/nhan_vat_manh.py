"""Tách nhân vật thành mảnh + lớp đồ để ghép rig bằng code (PixiJS).

Game chỉ có một thân nhân vật. Nam và nữ dùng chung thân, tay, chân, mặt; nữ chỉ khác kiểu tóc.
Mọi tóc, áo, quần, dép, nón là lớp riêng gắn vào xương nên dùng được cho cả hai.

Vào:
- 03-asset-xu-ly/nhan-vat/goc/nam-{xuong,trai,len}.png: khung 350x395, neo chân ở giữa đáy,
  đã nâng vùng tối (ra từ nhan_vat_4_huong.py). Thân, mặt và đồ mặc định lấy từ đây.
- 03-asset-xu-ly/nhan-vat/goc/nu-{...}.png: chỉ lấy tóc đuôi ngựa, canh theo mắt vào đầu nam.
- 02-asset-goc/sheet-non.webp: 2 hàng nón (nón lá, mũ tai bèo) x 3 cột (xuống, trái, lên).
- 02-asset-goc/sheet-khan-dong.webp: 1 hàng khăn đóng đỏ x 3 cột (xuống, trái, lên).
- 02-asset-goc/sheet-ca-rac.webp: 3 cột x 4 hàng cá và rác. 02-asset-goc/sheet-sinh-vat-*.webp: 10 sinh vật của 3 map đầu
  (sheet và ô khai báo ở SINH_VAT_MOI trong xu_ly_sprite.py, bản mềm khai báo ở CA dưới đây).
Ra (03-asset-xu-ly/nhan-vat/manh/, xoá và xuất lại mỗi lần chạy):
- than/<hướng>-<xương>.png: thân nền (đầu trọc, thân trần mặc quần lót, chân trần).
- do/<ô>/<món>-<hướng>-<xương>.png: tóc, áo, quần, dép, nón. mat/<hướng>-<biểu cảm>.png. ca/<tên>.png.
- xem-nam.png, xem-nu.png: ảnh chọn nhân vật.
- rig.json: xương (ảnh nền, khớp xoay), thứ tự vẽ, đồ theo ô và theo xương, vùng tóc được hiện khi đội
  nón, ô bị che và xương bị ẩn ảnh nền khi mặc món, danh mục tủ đồ, trang phục mặc định của nam và nữ.
Mảnh nhân vật và đồ là pixel art: 1 pixel nghệ thuật = PIXEL px thế giới = 1 ô của map bản mới (1672 px thế giới = 960 ô,
người cao khoảng 57 pixel nghệ thuật), nên người và map chung một lưới.
Mỗi mảnh dựng ở độ phân giải khung gốc rồi thu thẳng về lưới nghệ thuật chung (neo chân nằm đúng góc ô), mọi màu ánh
xạ về một bảng màu nhân vật dùng chung (src/bang-mau-nhan-vat.npy) không dither, alpha cứng, bỏ điểm lẻ, viền ngoài kín
1 ô #3F2E2B; file ghi ở đúng cỡ nghệ thuật, rig.json có trường "pixel" để rig vẽ phóng PIXEL lần (nearest), toạ độ góc
mảnh và khớp nối là bội số của PIXEL px thế giới. Ảnh cá trong ca/ vẫn là bản mềm cỡ thế giới như nhan_vat_4_huong.py,
trừ các con sửa tay trên lưới x1 (SUA_X1 trong xu_ly_sprite.py: hoa văn, râu, môi) dùng thẳng ảnh x1 đó.
Toạ độ trong rig.json tính bằng px thế giới từ điểm neo chân, y hướng xuống. Hướng phải = lật hướng trái lúc chạy.

Cách tách:
1. Mảnh: đầu = mọi pixel trên đường cắt cổ; thân = áo, quần, da cổ; tay, chân = các mảng da riêng; dép
   theo chân gần nhất. Pixel viền về mảnh gần nhất, mỗi mảnh giữ thêm viền chung 4px để xoay không hở.
2. Chỗ bị che khi xoay được vá: cổ kéo dài dưới đầu, đầu đùi kéo dài dưới quần, hướng nghiêng vẽ lại
   lưng áo và quần dưới cánh tay. Tay xa, chân xa ở hướng nghiêng là bản tối của tay, chân gần.
3. Mặt: tìm mắt, miệng, má gốc rồi vá da lên; lớp mặt mọi biểu cảm vẽ bằng code trên lưới nghệ thuật tại vị trí cũ.
4. Tóc = mảng tối dày của đầu (bỏ nét viền mảnh), loang lại để lấy ngọn tóc, trừ lông mày. Chỗ tóc
   cũ trên đầu nền thay bằng sọ da + viền mới, nên kiểu tóc nào đặt lên cũng không lộ vết tóc cũ.
5. Áo, quần: pixel thân chia theo màu (trắng, xanh đậm, da), viền về vùng gần nhất. Thân nền đổi vùng
   áo thành da, vùng quần thành quần lót. Dép tương tự trên chân; chân nền là bàn chân trần.
6. Biến thể màu: đổi màu vải, giữ sáng tối nếp vải và giữ viền nâu.
7. Nón: đặt theo khung tóc; mỗi nón lưu vùng tóc được hiện (dưới mép vành) để rig cắt tóc bằng mặt nạ.
   Khăn đóng là nón dạng vòng: lỗ giữa vòng được lấp bằng màu lòng khăn.
8. Đồ vẽ bằng code (áo dài đỏ, đồ người nhện, mũ người nhện, áo bà ba, quần dài): dáng và sáng tối tô thẳng lên
   dáng mảnh thân, tay, chân, đầu nền ở cỡ lớn (khớp tuyệt đối với rig, lọc trung vị để không lộ vết đồ cũ) rồi thu về
   lưới; họa tiết nét mảnh (lưới nhện, hình nhện, mắt mặt nạ, viền kim tuyến, viền tà, khuy, đường may, ranh vải) vẽ
   sau trên lưới nghệ thuật (HoaTiet), mỗi nét 1 ô liền. Áo dài có tà sau vẽ sau hai chân ở hướng nghiêng (mảnh
   "thanSau"). Đồ liền che quần, dép; mũ trùm che tóc, mặt và thay luôn đầu nền (dáng bao lồi của đầu bỏ tai).
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw
from scipy import ndimage
from scipy.spatial import ConvexHull

from nhan_vat_4_huong import CAO_TREN_NEN, nang_vung_toi, thu_nho_khop_nen
from xu_ly_sprite import SINH_VAT_MOI, SUA_X1, extract_sprites, tach_sheet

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
MAU_MA = (250, 144, 124)  # má hồng, đo trên mặt gốc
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


def _o_moi(ten: str, *con_lai):
    """Sheet và ô của sinh vật mới lấy từ SINH_VAT_MOI (xu_ly_sprite.py): bản GUI x1 và bản mềm trong cảnh luôn cùng một hình."""
    return (*SINH_VAT_MOI[ten][:2], *con_lai)


CA = {  # tên: (sheet trong 02-asset-goc, ô trong sheet, rộng trên nền px, tên hiển thị, cỡ cm nhỏ nhất, lớn nhất)
    "ca-ro-dong": ("sheet-ca-rac.webp", 0, 44, "Cá Rô Đồng", 8, 22),
    "ca-loc": ("sheet-ca-rac.webp", 1, 58, "Cá Lóc", 25, 70),
    "ca-chep": ("sheet-ca-rac.webp", 2, 54, "Cá Chép", 20, 60),
    "ca-tre-trau": ("sheet-ca-rac.webp", 3, 56, "Cá Trê Trâu", 20, 50),
    "ca-ro-phi-cong": ("sheet-ca-rac.webp", 4, 50, "Cá Rô Phi Công", 15, 35),
    "dep-to-ong": ("sheet-ca-rac.webp", 9, 40, "Dép Tổ Ong", 0, 0),
    # 10 sinh vật cho 3 map đầu; cá thường rộng 40-60 px trên nền, Cá Hô Khổng Lồ to hẳn (96 px) cho vui
    "ca-long-tong": _o_moi("ca-long-tong", 40, "Cá Lòng Tong", 3, 7),
    "ca-lia-thia": _o_moi("ca-lia-thia", 46, "Cá Lia Thia Võ Sĩ", 4, 8),
    "ca-sac-ran": _o_moi("ca-sac-ran", 46, "Cá Sặc Rằn", 10, 20),
    "non-la-thung": _o_moi("non-la-thung", 40, "Nón Lá Thủng", 0, 0),
    "ca-linh": _o_moi("ca-linh", 42, "Cá Linh", 8, 15),
    "ca-tra": _o_moi("ca-tra", 56, "Cá Tra", 40, 90),
    "tom-cang-xanh": _o_moi("tom-cang-xanh", 54, "Tôm Càng Xanh Lực Sĩ", 15, 30),
    "ca-ho": _o_moi("ca-ho", 96, "Cá Hô Khổng Lồ", 80, 200),
    "banh-xe-dap": _o_moi("banh-xe-dap", 40, "Bánh Xe Đạp Cong", 0, 0),
    "luc-binh": _o_moi("luc-binh", 40, "Lục Bình Trôi", 0, 0),
    # 20 sinh vật đợt 2; con Quý trở lên to hẳn cho đáng khoe
    "nong-noc": _o_moi("nong-noc", 36, "Nòng Nọc Mập", 2, 5),
    "ech-ca-si": _o_moi("ech-ca-si", 44, "Ếch Ộp Ca Sĩ", 6, 14),
    "oc-buou-vang": _o_moi("oc-buou-vang", 38, "Ốc Bươu Vàng", 3, 8),
    "ca-cuong": _o_moi("ca-cuong", 44, "Cà Cuống Cay Cú", 6, 10),
    "bich-tra-da": _o_moi("bich-tra-da", 36, "Bịch Trà Đá", 0, 0),
    "heo-dat": _o_moi("heo-dat", 40, "Heo Đất Mẻ Tai", 0, 0),
    "cap-long": _o_moi("cap-long", 36, "Cặp Lồng Cơm Nhôm", 0, 0),
    "non-bao-hiem": _o_moi("non-bao-hiem", 40, "Nón Bảo Hiểm Nứt", 0, 0),
    "ca-tram-co": _o_moi("ca-tram-co", 56, "Cá Trắm Cỏ Ăn Chay", 30, 90),
    "ca-vang-mat-loi": _o_moi("ca-vang-mat-loi", 42, "Cá Vàng Mắt Lồi", 5, 15),
    "rua-tai-do": _o_moi("rua-tai-do", 48, "Rùa Tai Đỏ Lì Lợm", 12, 28),
    "ca-koi": _o_moi("ca-koi", 64, "Cá Koi Đại Gia", 30, 80),
    "ca-chep-hoa-rong": _o_moi("ca-chep-hoa-rong", 84, "Cá Chép Hóa Rồng", 60, 120),
    "ca-sau-hoa-ca": _o_moi("ca-sau-hoa-ca", 80, "Cá Sấu Hoa Cà", 60, 150),
    "thuong-luong-con": _o_moi("thuong-luong-con", 96, "Thuồng Luồng Con", 150, 400),
    "ca-noc": _o_moi("ca-noc", 42, "Cá Nóc Phồng", 8, 20),
    "ca-thoi-loi": _o_moi("ca-thoi-loi", 42, "Cá Thòi Lòi Chạy Bộ", 8, 15),
    "ba-khia": _o_moi("ba-khia", 40, "Ba Khía Muối", 3, 6),
    "ca-lang": _o_moi("ca-lang", 56, "Cá Lăng Đuôi Đỏ", 30, 90),
    "trai-dua": _o_moi("trai-dua", 38, "Trái Dừa Trôi", 0, 0),
    # 10 loài có thật (đợt 3), vẽ đúng loài, không phụ kiện; con nào sửa tay trên lưới x1 (SUA_X1) thì rộng đúng bằng x1
    "ca-bay-mau": _o_moi("ca-bay-mau", 42, "Cá Bảy Màu", 2, 5),
    "ca-lim-kim": _o_moi("ca-lim-kim", 64, "Cá Lìm Kìm", 5, 12),
    "ca-me-vinh": _o_moi("ca-me-vinh", 48, "Cá Mè Vinh", 15, 35),
    "ca-dieu-hong": _o_moi("ca-dieu-hong", 50, "Cá Diêu Hồng", 20, 40),
    "ca-huong": _o_moi("ca-huong", 50, "Cá Hường", 10, 25),
    "ba-ba": _o_moi("ba-ba", 60, "Ba Ba", 20, 50),
    "ca-that-lat": _o_moi("ca-that-lat", 60, "Cá Thát Lát Cườm", 20, 40),
    "ca-chach-lau": _o_moi("ca-chach-lau", 70, "Cá Chạch Lấu", 30, 70),
    "ca-bong-tuong": _o_moi("ca-bong-tuong", 60, "Cá Bống Tượng", 20, 50),
    "ca-leo": _o_moi("ca-leo", 70, "Cá Leo", 50, 150),
}


def anh_ca(ten: str, sheet_ca: dict[str, list]) -> Image.Image:
    """Ảnh trong cảnh của một sinh vật trong CA. Con có trong SUA_X1 dùng thẳng ảnh x1 đã sửa tay (rộng trong CA phải
    bằng rộng x1), các con khác là bản mềm thu từ ô sheet (nâng vùng tối) về đúng rộng trên nền."""
    sheet, o, rong = CA[ten][:3]
    if ten in SUA_X1:
        anh = Image.open(GOC / "03-asset-xu-ly/x1" / f"{ten}.png").convert("RGBA")
        assert anh.width == rong, (ten, anh.width, rong)
        return anh
    if sheet not in sheet_ca:
        sheet_ca[sheet] = tach_sheet(sheet)
    s = np.array(sheet_ca[sheet][o])
    s[..., :3] = nang_vung_toi(s[..., :3]).round().astype(np.uint8)
    return Image.fromarray(thu_nho_khop_nen(s, rong / s.shape[1]), "RGBA")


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


def bo_gai_lung(than: np.ndarray) -> np.ndarray:
    """Hướng nghiêng: nét viền cánh tay còn sót ở chỗ giáp áo và quần thành cái gai mảnh nhô ra sau lưng (lộ rõ khi
    mặc áo màu, nhất là lúc thân nhún lên); gai là phần bị phép mở hình thái bỏ đi, chỉ xét ở lưng."""
    yy, xx = np.mgrid[0:than.shape[0], 0:than.shape[1]]
    gai = than & ~ndimage.binary_opening(than, structure=dia(5)) & (xx >= 218) & (yy > 268) & (yy < 310)
    return than & ~gai


# ---------- mặt ----------

def tach_mat(anh: np.ndarray, dau: np.ndarray, huong: str) -> dict[int, tuple[float, float]]:
    """Tìm mắt, má, miệng gốc và vá da lên chỗ đó (lớp mặt vẽ lại trên lưới nghệ thuật). Trả về tâm từng nét."""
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
    lap_vung(anh, ndimage.binary_dilation(net, iterations=2) & dau)
    return tam


NET_MAT = {  # cỡ nét mặt gốc đo trên khung gốc (px): mắt theo hướng, má, miệng
    "mat-xuong": (25, 36), "mat-trai": (20, 36), "ma": (24, 14), "mieng": (24, 13),
}


def ve_mat_nghe_thuat(khung: Khung, huong: str, tam: dict, kieu: str, cac_may: list[tuple[float, float, int]]) -> np.ndarray:
    """Lớp mặt vẽ thẳng trên lưới nghệ thuật tại vị trí nét mặt gốc, cỡ theo nét gốc (PIXEL 1672/960: mắt 4x5, nghiêng 3x5):
    lông mày 1 ô nâu than, mắt nâu đậm bo góc có điểm sáng, má hồng, miệng cười chữ U. Vui: mắt cười hình ^, miệng mở
    có lưỡi. Ngạc nhiên: lông mày nhướn, mắt cao hơn 1 ô, miệng tròn. Chớp mắt: mắt là vạch ngang. Trả về ảnh RGBA cỡ
    lưới nghệ thuật."""
    a = np.zeros((khung.ah, khung.aw, 4), np.uint8)
    s = khung.s

    def to(x0: int, y0: int, rong: int, cao: int, mau: tuple[int, int, int]) -> None:
        a[y0:y0 + cao, x0:x0 + rong] = (*mau, 255)

    def co(ten: str, toi_thieu: tuple[int, int]) -> tuple[int, int]:
        w, h = NET_MAT[ten]
        return max(toi_thieu[0], round(w * s)), max(toi_thieu[1], round(h * s))

    def giua(x: float, y: float, w: int, h: int) -> tuple[int, int]:
        ax, ay = khung.nghe_thuat(x, y)
        return round(ax - w / 2), round(ay - h / 2)

    mw, mh = co(f"mat-{huong}", (2, 3))
    for cx, cy, rong in cac_may:
        lw = max(2, min(mw, round(rong * s * 0.8)))
        x0, y0 = giua(cx, cy, lw, 1)
        to(x0, y0 - (kieu == "ngac-nhien"), lw, 1, MAU_TOI)
    if huong == "xuong":  # má vẽ trước, mắt đè lên: ở lưới 57 ô má rộng phủ kín hàng đáy mắt, mắt còn trọn dáng bầu dục
        bw, bh = co("ma", (2, 1))
        for i in (2, 3):
            x0, y0 = giua(*tam[i], bw, bh)
            to(x0, y0, bw, 1, MAU_MA)
            if bh >= 2:
                to(x0 + 1, y0 + 1, bw - 2, bh - 1, MAU_MA)
    for cx, cy in ([tam[0], tam[1]] if huong == "xuong" else [tam[0]]):
        x0, y0 = giua(cx, cy, mw, mh)
        if kieu in ("binh-thuong", "ngac-nhien"):
            cao = mh + (kieu == "ngac-nhien")
            y0 -= cao - mh
            truoc = a.copy()
            to(x0, y0, mw, cao, MAU_MAT)
            if mw >= 3 and cao >= 4:  # bo bốn góc cho tròn; góc trả lại ô bên dưới (má) chứ không đục lỗ
                for gx, gy in ((x0, y0), (x0 + mw - 1, y0), (x0, y0 + cao - 1), (x0 + mw - 1, y0 + cao - 1)):
                    a[gy, gx] = truoc[gy, gx]
            to(x0 + (1 if mw >= 4 else 0), y0 + 1, 1, 1, MAU_SANG)
        elif kieu == "vui":  # mắt cười ^
            to(x0 + 1, y0 + mh // 2 - 1, mw - 2, 1, MAU_MAT)
            to(x0, y0 + mh // 2, 1, 1, MAU_MAT)
            to(x0 + mw - 1, y0 + mh // 2, 1, 1, MAU_MAT)
        else:  # chop-mat
            to(x0, y0 + mh // 2 + 1, mw, 1, MAU_MAT)
    if huong == "xuong":
        rw, _ = co("mieng", (3, 2))
        x0, y0 = giua(*tam[4], rw, 2)
        if kieu == "vui":  # miệng mở có lưỡi
            to(x0, y0, rw, 1, MAU_MIENG)
            to(x0, y0 + 1, rw, 1, MAU_MIENG)
            to(x0 + 1, y0 + 1, rw - 2, 1, MAU_LUOI)
            to(x0 + 1, y0 + 2, rw - 2, 1, MAU_MIENG)
        elif kieu == "ngac-nhien":
            to(x0 + rw // 2 - 1, y0, 2, 3, MAU_MIENG)
        else:  # cười chữ U
            to(x0, y0, 1, 1, MAU_MIENG)
            to(x0 + rw - 1, y0, 1, 1, MAU_MIENG)
            to(x0 + 1, y0 + 1, rw - 2, 1, MAU_MIENG)
    else:
        mx, my = (int(v) for v in khung.nghe_thuat(*MIENG_NGHIENG))
        if kieu == "vui":
            to(mx, my, 2, 1, MAU_MIENG)
            to(mx, my + 1, 1, 1, MAU_LUOI)
            to(mx + 1, my + 1, 1, 1, MAU_MIENG)
        elif kieu == "ngac-nhien":
            to(mx, my, 2, 2, MAU_MIENG)
    return a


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
DO_NHEN, XANH_NHEN, DO_THAM = (206, 36, 42), (42, 78, 168), (130, 22, 34)  # áo, quần, lưới nhện đỏ thẫm
DO_VE = {  # id: (tên, ô, các ô bị che khi mặc món này, xương có ảnh nền bị ẩn khi mặc)
    # thân nền ẩn dưới áo phủ kín thân: mép mềm màu sáng của nó không lộ thành vệt ở chỗ giáp tay
    "ao-dai-do": ("Áo dài đỏ", "ao", ["quan"], ["than"]),
    "do-nguoi-nhen": ("Đồ người nhện", "ao", ["quan", "dep"], ["than"]),
    # đồ của Ông Ba (NPC hướng dẫn); mặc được cho mọi nhân vật, không che ô nào, không ẩn ảnh nền
    "toc-ong-ba": ("Tóc bạc râu bạc", "toc", [], []),
    "ao-ba-ba-nau": ("Áo bà ba nâu", "ao", [], []),
    "quan-dai-den": ("Quần dài đen", "quan", [], []),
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


NHEN = ["X...X", ".XXX.", "XXXXX", ".XXX.", "X.X.X"]  # hình nhện 5x5 ô trên ngực, lưng


def bo_vien(m: np.ndarray) -> np.ndarray:
    """Ô mép (4 hướng) của một mặt nạ trên lưới nghệ thuật."""
    return m & ~ndimage.binary_erosion(m, structure=ndimage.generate_binary_structure(2, 1), border_value=0)


def luoi_o(ht: HoaTiet, vung: np.ndarray, so_doc: int, so_ngang: int, k: float = 1.0) -> None:
    """Lưới nhện thưa trên lưới nghệ thuật: so_doc đường dọc, so_ngang đường ngang cách đều trong vùng, nét 1 ô đỏ thẫm."""
    v = vung & ht.ruot
    if not v.any():
        return
    ys, xs = np.nonzero(v)
    o = np.zeros(v.shape, bool)
    for i in range(1, so_doc + 1):
        o[:, round(xs.min() + (xs.max() - xs.min()) * i / (so_doc + 1))] = True
    for i in range(1, so_ngang + 1):
        o[round(ys.min() + (ys.max() - ys.min()) * i / (so_ngang + 1)), :] = True
    ht.to(o & v, DO_THAM, k)


def luoi_toa(ht: HoaTiet, vung: np.ndarray, tam: tuple[int, int], so_tia: int = 8) -> None:
    """Lưới nhện toả từ một ô: so_tia tia thẳng và một vòng bầu dục giữa chừng, nét 1 ô đỏ thẫm, chỉ trong vùng."""
    v = vung & ht.ruot
    if not v.any():
        return
    cx, cy = tam
    ys, xs = np.nonzero(v)
    rx, ry = max(cx - xs.min(), xs.max() - cx, 1), max(cy - ys.min(), ys.max() - cy, 1)
    o = np.zeros(v.shape, bool)
    for i in range(so_tia):
        a = 2 * np.pi * i / so_tia + np.pi / so_tia
        o |= ht.duong((cx, cy), (round(cx + 2 * rx * np.cos(a)), round(cy + 2 * ry * np.sin(a))))
    o |= bo_vien(((ht.xx - cx) / (0.6 * rx)) ** 2 + ((ht.yy - cy) / (0.6 * ry)) ** 2 <= 1)
    ht.to(o & v, DO_THAM)


def mat_nhen(ht: HoaTiet, tam: tuple[float, float], rx: float, ry: float, nghieng: float) -> np.ndarray:
    """Mắt mặt nạ người nhện trên lưới nghệ thuật: bầu dục nghiêng trắng, viền 1 ô nâu than. Trả về ô mắt và viền."""
    ax, ay = ht.khung.nghe_thuat(*tam)
    a = np.radians(nghieng)
    dx, dy = ht.xx + 0.5 - ax, ht.yy + 0.5 - ay
    u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
    trong = ((u / (rx * ht.khung.s)) ** 2 + (v / (ry * ht.khung.s)) ** 2 <= 1) & ht.ruot
    vien = ndimage.binary_dilation(trong, structure=ndimage.generate_binary_structure(2, 1)) & ~trong & ht.ruot
    ht.to(trong, MAU_SANG, nhom="mat")
    ht.to(vien, MAU_TOI, nhom="mat")
    return trong | vien


def ve_ta(tren: tuple[float, float, float], duoi: tuple[float, float, float]) -> tuple[np.ndarray, np.ndarray]:
    """Dáng tà áo dài: từ eo (y, x trái, x phải) rủ xuống gấu (y, x trái, x phải), bo tròn góc gấu; sáng giữa
    tối mép như lụa rủ. Viền, viền gấu kim tuyến, hoa văn vẽ sau trên lưới nghệ thuật (hoa_ta)."""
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
    return a, m


def hoa_ta(ht: HoaTiet, mta: np.ndarray, hoa: list[tuple[float, float]], y_eo: float) -> None:
    """Tà áo dài trên lưới nghệ thuật: viền nâu 1 ô quanh tà (trừ mép eo liền thân áo), viền gấu kim tuyến 1 ô ngay
    trên viền gấu, hoa văn kim tuyến hình chữ thập 5 ô."""
    t = ht.vung(mta)
    mep = bo_vien(t) & (ht.yy > ht.o(0, y_eo)[1])
    ht.to(mep, MAU_VIEN)
    ht.to(ht.day(t & ~mep), VANG)
    for x, y in hoa:
        cx, cy = ht.o(x, y)
        ht.to(ht.hinh(cx - 1, cy - 1, [".X.", "XXX", ".X."]) & t & ~mep, VANG)


def chong(duoi: np.ndarray, tren: np.ndarray) -> np.ndarray:
    """Đặt lớp `tren` lên `duoi` (cả hai RGBA, alpha nhị phân)."""
    ra = duoi.copy()
    co = tren[..., 3] > 0
    ra[co] = tren[co]
    return ra


def ao_dai(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Áo dài đỏ: thân áo tới eo, tay áo dài tới cổ tay, tà trước/sau rủ tới mắt cá, quần lụa trắng lộ ở xẻ tà.
    Hướng nghiêng: tà sau nằm sau chân nên ra xương riêng 'thanSau'. Dáng và sáng tối vẽ ở cỡ lớn; ranh vải, viền
    tà, viền kim tuyến (nẹp chéo, cổ, gấu tà, cổ tay áo) và hoa văn vẽ trên lưới nghệ thuật, nét 1 ô."""
    yy = np.mgrid[0:395, 0:350][0]
    lua = than & (nhan == 2) & (yy >= 290)  # quần lụa chỉ lộ dưới eo (chỗ xẻ tà); trên eo là thân áo
    img = nhuom_phang(anh_than, than, np.where(lua[..., None], np.array(TRANG_LUA, np.float32), np.array(DO_AO_DAI, np.float32)), nhan)
    co = than & (nhan == 3) & (yy < 240)  # vùng cổ (cổ đứng của áo dài)
    m = than.copy()
    ra = {}
    if huong in ("xuong", "len"):
        ta, mta = ve_ta((286, 131, 219), (372, 122, 228))
        hoa = [(150, 345), (200, 352), (175, 325)]
        img, m = chong(img, ta), m | mta
        lua_lo = lua & ~mta
    else:  # tà trước đè lên chân; tà sau nằm sau chân, phần ngang hông phủ lên thân để chỉ lộ quần ở chỗ xẻ tà
        ta, mta = ve_ta((286, 131, 175), (372, 112, 166))
        hoa = [(140, 348)]
        sau, msau = ve_ta((286, 196, 229), (374, 204, 250))
        hong = msau & than
        img[hong] = sau[hong]
        img, m = chong(img, ta), m | mta
        lua_lo = lua & ~mta & ~hong
        ra["thanSau"] = (sau, msau, lambda ht: hoa_ta(ht, msau, [(229, 350)], 286))

    def hoa_than(ht: HoaTiet) -> None:
        ht.to(ht.bien(ht.vung(m & ~lua_lo), ht.vung(lua_lo)), MAU_VIEN)
        hoa_ta(ht, mta, hoa, 286)
        hang_co = ht.o(0, CAT_CO + 6)[1]  # viền cổ ngay dưới cằm
        ht.to(ht.vung(co) & (ht.yy == hang_co), VANG)
        if huong == "xuong":  # nẹp cài khuy chéo từ cổ sang nách phải (bên trái màn hình)
            ht.to(ht.duong(ht.o(172, 238), ht.o(136, 262)), VANG)

    ra["than"] = (img, m, hoa_than)
    for ten, (src, tm, k) in tay.items():
        co_tay = np.nonzero(tm)[0].max() - 26
        vai = tm & (yy < co_tay)
        ra[ten] = (lam_toi(nhuom_phang(src, vai, DO_AO_DAI), k), vai, lambda ht, k=k: ht.to(ht.day(ht.ruot), VANG, k))
    for ten, (src, cm, k) in chan.items():
        ong = cm & (yy < 366)
        ra[ten] = (lam_toi(nhuom_phang(src, ong, TRANG_LUA), k), ong)
    return ra


def do_nguoi_nhen(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Đồ người nhện: áo đỏ, quần xanh theo đúng dáng quần gốc, tay đỏ (cả găng), chân xanh, giày đỏ. Lưới nhện
    thưa đỏ thẫm, ranh đỏ xanh và hình nhện 5x5 ô trên ngực, lưng vẽ trên lưới nghệ thuật, nét 1 ô."""
    yy = np.mgrid[0:395, 0:350][0]
    do, xanh = than & (nhan != 2), than & (nhan == 2)
    img = nhuom_phang(anh_than, than, np.where(do[..., None], np.array(DO_NHEN, np.float32), np.array(XANH_NHEN, np.float32)), nhan)
    tam = {"xuong": (175, 256), "trai": (150, 252), "len": (175, 262)}[huong]

    def hoa_than(ht: HoaTiet) -> None:
        ranh = ht.bien(ht.vung(do), ht.vung(xanh))
        ht.to(ranh, MAU_VIEN)
        luoi_o(ht, ht.vung(do & (yy >= CAT_CO + 10)) & ~ranh, 2 if huong == "trai" else 3, 2)
        if huong != "trai":
            cx, cy = ht.o(*tam)
            ht.to(ht.hinh(cx - 2, cy - 2, NHEN), MAU_TOI)

    ra = {"than": (img, than, hoa_than)}
    for ten, (src, tm, k) in tay.items():
        ra[ten] = (lam_toi(nhuom_phang(src, tm, DO_NHEN), k), tm, lambda ht, k=k: luoi_o(ht, ht.ruot, 1, 1, k))
    for ten, (src, cm, k) in chan.items():
        giay = cm & (yy >= 354)
        img = nhuom_phang(src, cm, np.where(giay[..., None], np.array(DO_NHEN, np.float32), np.array(XANH_NHEN, np.float32)))

        def hoa_chan(ht: HoaTiet, giay=giay, cm=cm, k=k) -> None:
            g = ht.vung(giay)
            ranh = ht.bien(g, ht.vung(cm & ~giay))
            ht.to(ranh, MAU_VIEN, k)
            luoi_o(ht, g & ~ranh, 0, 1, k)

        ra[ten] = (lam_toi(img, k), cm, hoa_chan)
    return ra


def bao_loi(m: np.ndarray) -> np.ndarray:
    """Bao lồi của mặt nạ (tô kín đa giác bao)."""
    ys, xs = np.nonzero(m)
    p = np.column_stack([xs, ys])
    im = Image.new("L", (m.shape[1], m.shape[0]), 0)
    ImageDraw.Draw(im).polygon([tuple(map(int, p[i])) for i in ConvexHull(p).vertices], fill=255)
    return (np.array(im) > 0) | m


def mu_nguoi_nhen(huong: str, troc: np.ndarray, dau_nen: np.ndarray) -> tuple[np.ndarray, np.ndarray, object]:
    """Mũ trùm kín đầu, thay luôn đầu nền (rig ẩn ảnh đầu nền khi đội): dáng là bao lồi của đầu đã bỏ tai nên
    tròn trơn như đầu trùm vải. Mắt trắng viền nâu than và lưới toả từ giữa mặt vẽ trên lưới nghệ thuật, nét 1 ô.
    Trả về ảnh, mặt nạ và hàm vẽ họa tiết."""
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

    def hoa_mu(ht: HoaTiet) -> None:
        mat = np.zeros(ht.ruot.shape, bool)
        if huong == "xuong":
            mat |= mat_nhen(ht, (141, 163), 18, 24, 28) | mat_nhen(ht, (209, 163), 18, 24, -28)
        elif huong == "trai":
            mat |= mat_nhen(ht, (131, 160), 13, 22, 18)
        luoi_toa(ht, ht.ruot & ~ndimage.binary_dilation(mat), ht.o(*{"xuong": (175, 178), "trai": (134, 176), "len": (175, 118)}[huong]))

    return img, mu, hoa_mu


# ---------- Ông Ba: tóc bạc râu bạc, áo bà ba nâu, quần dài đen ----------

BAC_SANG, BAC, BAC_TOI = (238, 238, 232), (204, 207, 210), (148, 153, 163)  # tóc, râu bạc 3 tông; không trắng tinh
NAU_AO, NAU_AO_SANG, NAU_AO_TOI = (158, 100, 54), (184, 124, 68), (118, 72, 40)  # áo bà ba nâu: vải, cổ, gấu
NUT_AO = (246, 236, 208)
DEN_QUAN = (70, 64, 74)  # quần đen ấm hơi tím than: không đen tuyền, vẫn tách được khỏi viền nâu


def nhuom_bac(anh: np.ndarray, m: np.ndarray) -> np.ndarray:
    """Tóc bạc: độ sáng gốc của nếp tóc (lọc trung vị cho thành mảng gọn) kéo thành dải 3 tông bạc tối - giữa - sáng;
    dải mép ngoài tối thì về màu viền nâu."""
    ra = anh.copy()
    lum = ndimage.median_filter(anh[..., :3].astype(np.float32) @ LUM, size=7)
    lo, hi = np.percentile(lum[m], [20, 97])
    t = np.clip((lum - lo) / max(hi - lo, 1), 0, 1)[..., None]
    bac = np.array([BAC_TOI, BAC, BAC_SANG], np.float32)
    mau = np.where(t < 0.5, bac[0] + (bac[1] - bac[0]) * (t / 0.5), bac[1] + (bac[2] - bac[1]) * ((t - 0.5) / 0.5))
    vien = np.array(MAU_VIEN, np.float32)
    l_goc = anh[..., :3].astype(np.float32) @ LUM
    w = np.clip((lo - l_goc) / max(lo - float(vien @ LUM), 1), 0, 1) * vien_ngoai(m)
    ra[m, :3] = np.clip(mau * (1 - w[..., None]) + vien * w[..., None], 0, 255)[m].round().astype(np.uint8)
    return ra


def hinh_rau(huong: str) -> np.ndarray:
    """Mặt nạ râu trên khung gốc: dải ôm hàm ngay dưới miệng và chòm râu dê rủ xuống ngực.
    Miệng (cả lúc há) nằm trên mép trên của râu nên râu đè lên lớp mặt vẫn không che miệng. Hướng lên không thấy râu."""
    im = Image.new("L", (350, 395), 0)
    d = ImageDraw.Draw(im)
    if huong == "xuong":
        d.polygon([(122, 201), (150, 209), (175, 211), (200, 209), (228, 201), (232, 214), (208, 224), (175, 228), (142, 224), (118, 214)], fill=255)
        chom = ((175, 231, 29, 15), (175, 244, 19, 12), (175, 254, 9, 9))
    elif huong == "trai":
        d.polygon([(112, 207), (140, 209), (176, 207), (192, 201), (196, 212), (170, 220), (136, 222), (112, 216)], fill=255)
        chom = ((128, 227, 23, 14), (126, 240, 16, 12), (124, 251, 8, 8))
    else:
        return np.zeros((395, 350), bool)
    for cx, cy, rx, ry in chom:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    return np.array(im) > 0


def ve_rau(huong: str) -> tuple[np.ndarray, np.ndarray]:
    """Râu bạc 3 tông (sáng trên trái, tối dưới phải), vài sợi dọc tối hơn, viền nâu 5 px bao kín như viền tóc."""
    m = hinh_rau(huong)
    a = np.zeros((395, 350, 4), np.uint8)
    if not m.any():
        return a, m
    ys, xs = np.nonzero(m)
    yy, xx = np.mgrid[0:395, 0:350]
    t = (xx - xs.min()) / max(np.ptp(xs), 1) * 0.5 + (yy - ys.min()) / max(np.ptp(ys), 1) * 0.5
    a[..., :3] = np.array([BAC_SANG, BAC, BAC_TOI], np.uint8)[np.where(t < 0.34, 0, np.where(t < 0.7, 1, 2))]
    a[..., 3] = 255
    im = Image.fromarray(a, "RGBA")
    d = ImageDraw.Draw(im)
    cx, y0, y1 = float(xs.mean()), int(ys.min()) + 10, int(ys.max()) - 3
    for dx in (-16, -6, 5, 15):
        d.line([(cx + dx, y0), (cx + dx * 0.55, y1)], fill=(122, 128, 144, 255), width=3)
    a = np.array(im)
    a[~m] = 0
    a[vien_ngoai(m, 5), :3] = MAU_VIEN
    return a, m


def toc_ong_ba(huong: str, anh: np.ndarray, toc: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Tóc ngắn nhuộm bạc (cùng mặt nạ tóc ngắn nên mọi nón đều cắt đúng) kèm râu bạc đè lên lớp mặt."""
    img = nhuom_bac(anh, toc)
    rau, m_rau = ve_rau(huong)
    return chong(img, rau), toc | m_rau


def ao_ba_ba(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Áo bà ba nâu: thân áo dài tới hông, cổ áo quanh lỗ cổ, tay dài tới cổ tay có bo gấu, hàng khuy trước
    (lưng áo có đường may giữa). Gấu áo phủ lên phần trên của quần nên quần dài hay quần đùi đều mặc kèm được.
    Dáng, sáng tối, cổ áo màu sáng vẽ ở cỡ lớn; ranh cổ, bo gấu, nẹp, khuy, đường may lưng, bo tay áo vẽ trên lưới
    nghệ thuật, nét 1 ô."""
    yy, xx = np.mgrid[0:395, 0:350]
    ngang = np.nonzero(than[300])[0]
    giua, rong = float(ngang.mean()), float(np.ptp(ngang)) / 2
    gau = {"xuong": 322, "len": 322, "trai": 318}[huong] + 5 * np.clip(1 - ((xx - giua) / rong) ** 2, 0, 1)
    than_ao = (nhan == 1) | ((nhan == 2) & (yy < gau))
    quanh_co = ndimage.binary_dilation(nhan == 1, structure=dia(9)) & (nhan == 3) & (yy > 205)  # cổ áo bao lỗ cổ
    ao = than_ao | quanh_co
    img = nhuom_phang(anh_than, ao, NAU_AO)
    img[quanh_co, :3] = NAU_AO_SANG
    img[~ao] = 0
    cot = int(giua)
    y_co = int(np.nonzero(quanh_co[:, cot])[0].max()) if quanh_co[:, cot].any() else 240

    def hoa_than(ht: HoaTiet) -> None:
        than_v = ht.vung(than_ao)
        ht.to(ht.bien(ht.vung(quanh_co), than_v), MAU_VIEN)  # ranh cổ áo
        bo_gau = ht.day(than_v)
        ht.to(bo_gau, NAU_AO_TOI)
        if huong in ("xuong", "len"):
            x, y0 = ht.o(giua, y_co)
            y1 = int(np.nonzero(bo_gau[:, x])[0].min()) if bo_gau[:, x].any() else ht.o(0, gau[0, cot])[1]
            nep = (ht.xx == x) & (ht.yy > y0) & (ht.yy < y1) & than_v
            ht.to(nep, NAU_AO_TOI, nhom="nep")  # nẹp khuy trước, đường may giữa lưng
            if huong == "xuong":  # khuy cách đều 3 ô trên nẹp
                ht.to(nep & ((ht.yy - y0 - 2) % 3 == 0) & (ht.yy < y1 - 1), NUT_AO, nhom="nep")

    ra = {"than": (img, ao, hoa_than)}
    for ten, (src, tm, k) in tay.items():
        co_tay = np.nonzero(tm)[0].max() - 26
        vai = tm & (yy < co_tay)
        ra[ten] = (lam_toi(nhuom_phang(src, vai, NAU_AO), k), vai, lambda ht, k=k: ht.to(ht.day(ht.ruot), NAU_AO_TOI, k))
    return ra


def quan_dai_den(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Quần dài đen tới mắt cá: phần hông theo đúng dáng quần đùi gốc, hai ống phủ chân tới trên bàn chân
    (dép vẽ sau nên đè lên gấu quần); gấu quần là viền ngoài 1 ô của lưới nghệ thuật."""
    yy = np.mgrid[0:395, 0:350][0]
    hong = than & (nhan == 2)
    ra = {"than": (nhuom_phang(anh_than, hong, DEN_QUAN), hong)}
    for ten, (src, cm, k) in chan.items():
        ong = cm & (yy < 362)
        ra[ten] = (lam_toi(nhuom_phang(src, ong, DEN_QUAN), k), ong)
    return ra


# ---------- lưới pixel nghệ thuật ----------

PIXEL = 1672 / 960  # px thế giới cho mỗi pixel nghệ thuật (ghi ra rig.json trường "pixel"): đúng 1 ô map 960x540, người cao ~57 ô
BANG_MAU = Path(__file__).with_name("bang-mau-nhan-vat.npy")
SO_MAU_BANG = 224  # số màu nhắm tới của bảng màu nhân vật dùng chung, như nhân vật ben-dua (~200 màu), tối đa 256
SO_MAU_TOI_DA = 256
KHOANG_TRUNG = 2  # hai màu bảng gần hơn khoảng này (RGB) coi là trùng
NGUONG_LE = 48  # điểm lẻ chỉ bị thay khi khác mọi ô kề hơn khoảng này (RGB): giữ các tông chuyển sáng tối
NGUONG_PHU = 0.5  # ô nghệ thuật đặc khi ít nhất nửa số px nguồn trong ô là đặc
NGUONG_NET = 0.4  # ô có px nét tối chiếm từ tỉ lệ này lấy màu tối của nét thay vì màu trung bình
NGUONG_TOI = 100  # độ sáng dưới mức này tính là màu tối
MAU_TOI = (54, 40, 36)  # nâu than cho vùng tối
DA, DA_SANG, DA_TOI, DA_SAU = (247, 169, 92), (252, 198, 138), (222, 140, 72), (190, 110, 60)
MAU_NEO = [MAU_VIEN, MAU_TOI, DA, DA_SANG, DA_TOI, DA_SAU, TRANG_LUA, VANG, MAU_MAT, MAU_SANG, MAU_MIENG, MAU_LUOI, MAU_MA,
           DO_THAM, NUT_AO, NAU_AO_TOI]  # màu cố định (viền, da, mặt, họa tiết vẽ trên lưới nghệ thuật)
SAU_SO_MAU = 6000  # số px lấy mẫu mỗi mảnh khi lập bảng màu


class Khung:
    """Lưới pixel nghệ thuật chung của mọi mảnh. Neo chân nằm đúng góc một pixel nghệ thuật, nên góc mọi mảnh và mọi
    khớp nối là bội số của PIXEL (px thế giới) và các mảnh trùng lưới khi đứng yên."""

    def __init__(self, cao: int) -> None:
        self.s = CAO_TREN_NEN / PIXEL / cao  # pixel nghệ thuật trên 1 px khung gốc
        self.w, self.h = 350 + 2 * LE_X, 395 + LE_TREN  # khung gốc nới
        self.nx, self.ny = NEO[0] + LE_X, NEO[1] + LE_TREN  # neo chân trong khung nới
        self.ax, self.ay = int(np.ceil(self.nx * self.s)) + 1, int(np.ceil(self.ny * self.s)) + 1  # neo trên lưới nghệ thuật
        cot = np.floor((np.arange(self.w) + 0.5 - self.nx) * self.s + self.ax).astype(np.int64)
        hang = np.floor((np.arange(self.h) + 0.5 - self.ny) * self.s + self.ay).astype(np.int64)
        self.aw, self.ah = int(cot.max()) + 2, int(hang.max()) + 2
        self.o = hang[:, None] * self.aw + cot[None, :]  # ô nghệ thuật của từng px khung nới
        self.so_px = np.bincount(self.o.ravel(), minlength=self.aw * self.ah)

    @property
    def ti_le(self) -> float:
        """px thế giới trên 1 px khung gốc."""
        return PIXEL * self.s

    def diem(self, x: float, y: float) -> list[float]:
        """Điểm của khung gốc sang toạ độ rig (px thế giới, gốc tại neo chân), làm tròn về bội số của PIXEL."""
        return [PIXEL * round((x - NEO[0]) * self.s), PIXEL * round((y - NEO[1]) * self.s)]

    def nghe_thuat(self, x: float, y: float) -> tuple[float, float]:
        """Điểm của khung gốc sang toạ độ liên tục trên lưới nghệ thuật (ô i phủ [i, i + 1))."""
        return (x + LE_X + 0.5 - self.nx) * self.s + self.ax, (y + LE_TREN + 0.5 - self.ny) * self.s + self.ay

    def dat(self, anh_goc: np.ndarray, m: np.ndarray | None = None, dich: tuple[int, int] = (0, 0)) -> np.ndarray:
        """Đặt lớp (chỉ phần trong m) vào khung nới, dời `dich` px."""
        khung = np.zeros((self.h, self.w) + anh_goc.shape[2:], anh_goc.dtype)
        src = anh_goc.copy()
        if m is not None:
            src[~m] = 0
        dx, dy = dich
        khung[LE_TREN + dy:LE_TREN + dy + 395, LE_X + dx:LE_X + dx + 350] = src
        return khung

    def phu(self, m_khung: np.ndarray) -> np.ndarray:
        """Tỉ lệ px nguồn thuộc m trong từng ô nghệ thuật."""
        return (np.bincount(self.o[m_khung], minlength=self.aw * self.ah) / np.maximum(self.so_px, 1)).reshape(self.ah, self.aw)


def chi_so_mau(rgb: np.ndarray, bang: np.ndarray, khuc: int = 8192) -> np.ndarray:
    """Chỉ số màu gần nhất trong bảng (khoảng cách redmean, gần với mắt người), không dither."""
    p = bang.astype(np.float32)
    ra = np.empty(len(rgb), np.int64)
    for i in range(0, len(rgb), khuc):
        f = rgb[i:i + khuc].astype(np.float32)
        rm = (f[:, None, 0] + p[None, :, 0]) / 2
        d = ((2 + rm / 256) * (f[:, None, 0] - p[None, :, 0]) ** 2 + 4 * (f[:, None, 1] - p[None, :, 1]) ** 2
             + (2 + (255 - rm) / 256) * (f[:, None, 2] - p[None, :, 2]) ** 2)
        ra[i:i + khuc] = d.argmin(1)
    return ra


def lap_bang_mau(mau_mau: np.ndarray, so_mau: int = SO_MAU_BANG) -> np.ndarray:
    """Bảng màu nhân vật dùng chung: màu neo (viền, nâu than, da 4 tông, trắng lụa, vàng, mắt, miệng, má) cộng median
    cut trên mẫu màu của mọi mảnh, nên da, tóc, từng loại vải đều có đủ tông sáng tối; bỏ màu gần trùng và màu tối hơn
    nâu than (không đen tuyền). Tăng số ô median cut tới khi đủ khoảng `so_mau` màu, không quá SO_MAU_TOI_DA."""
    neo = np.array(MAU_NEO, np.float32)
    x = mau_mau.astype(np.float32)
    con = Image.fromarray(x[((x[:, None] - neo[None]) ** 2).sum(-1).min(1) > 8 ** 2][None].round().astype(np.uint8), "RGB")
    for k in range(min(so_mau - len(neo), 256), 257, 8):
        ra = [tuple(int(v) for v in c) for c in neo]
        them = con.quantize(colors=k, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        for c in np.array(them.getpalette()[: k * 3]).reshape(-1, 3):
            c = tuple(int(v) for v in c)
            if np.dot(c, LUM) < np.dot(MAU_TOI, LUM) or min(sum((a - b) ** 2 for a, b in zip(c, r)) for r in ra) < KHOANG_TRUNG ** 2:
                continue
            ra.append(c)
        if len(ra) >= so_mau:
            break
    return np.array(ra[:SO_MAU_TOI_DA], np.uint8)


def lang_gieng(mau: np.ndarray) -> np.ndarray:
    """Chỉ số màu của 4 ô kề (trên, dưới, trái, phải); ngoài mép là -1."""
    p = np.pad(mau, 1, constant_values=-1)
    return np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])


def lam_sach(mau: np.ndarray, bang: np.ndarray) -> np.ndarray:
    """Bỏ điểm đặc đứng một mình, lấp lỗ trống 1 ô, và thay điểm lẻ màu: ô có ít nhất 3 ô kề đặc mà khác hẳn màu mọi
    ô kề (xa hơn NGUONG_LE) lấy màu chiếm nhiều nhất trong các ô kề. Ô chỉ hơi khác tông (sáng tối chuyển) được giữ."""
    so_dac = (lang_gieng(mau) >= 0).sum(0)
    mau = np.where((mau >= 0) & (so_dac == 0), -1, mau)
    ke = lang_gieng(mau)
    so_dac = (ke >= 0).sum(0)
    sua = ((mau < 0) & (so_dac == 4)) | ((mau >= 0) & (so_dac >= 3) & ~(ke == mau).any(0))
    b = bang.astype(np.float32)
    ra = mau.copy()
    for y, x in zip(*np.nonzero(sua)):
        v = ke[:, y, x]
        v = v[v >= 0]
        if mau[y, x] >= 0 and np.sqrt(((b[v] - b[mau[y, x]]) ** 2).sum(1)).min() <= NGUONG_LE:
            continue
        ra[y, x] = np.bincount(v).argmax()
    return ra


def ke_vien(mau: np.ndarray, vien: int, noi: np.ndarray | None = None) -> np.ndarray:
    """Viền ngoài kín 1 ô màu viền. Ô mép chỉ giáp `noi` (chỗ mảnh nối liền mảnh khác: đầu nối cổ, quần nối dưới áo)
    thì không kẻ, để chỗ nối không thành vạch."""
    dac = mau >= 0
    ngoai = lang_gieng(mau) < 0
    if noi is not None:
        p = np.pad(noi & ~dac, 1, constant_values=False)
        ngoai &= ~np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]])
    ra = mau.copy()
    ra[dac & ngoai.any(0)] = vien
    return ra


def ve_nghe_thuat(khung: Khung, fr: np.ndarray, bang: np.ndarray, noi: np.ndarray | None = None) -> np.ndarray:
    """Thu một mảnh (khung nới, độ phân giải gốc) thẳng về lưới nghệ thuật. Ô đặc khi px nguồn đặc phủ quá nửa. Ô mà nét
    tối (viền, ranh vải, lông mày) chiếm từ NGUONG_NET trở lên lấy màu tối chiếm nhiều nhất cho nét gọn; ô còn lại lấy
    màu trung bình của px nguồn rồi về màu gần nhất trong bảng, giữ đủ tông sáng tối chuyển. Rồi làm sạch và kẻ viền.
    Trả về chỉ số màu (-1 = trong suốt)."""
    dac = fr[..., 3] >= 128
    n, p = khung.aw * khung.ah, len(bang)
    o = khung.o[dac]
    rgb = fr[dac][:, :3].astype(np.float64)
    idx = chi_so_mau(rgb, bang)
    toi = bang.astype(np.float32) @ LUM < NGUONG_TOI
    so = np.bincount(o, minlength=n)
    dem_toi = np.bincount(o * p + idx, weights=toi[idx].astype(np.float64), minlength=n * p).reshape(n, p)
    tb = np.stack([np.bincount(o, weights=rgb[:, k], minlength=n) for k in range(3)], 1) / np.maximum(so, 1)[:, None]
    chon = np.where(dem_toi.sum(1) >= NGUONG_NET * np.maximum(so, 1), dem_toi.argmax(1), -1)
    can_tb = (chon < 0) & (so > 0)
    chon[can_tb] = chi_so_mau(tb[can_tb], bang)
    mau = np.where(so / np.maximum(khung.so_px, 1) >= NGUONG_PHU, chon, -1).reshape(khung.ah, khung.aw)
    vien = int(np.nonzero((bang == MAU_VIEN).all(1))[0][0])
    return ke_vien(lam_sach(mau, bang), vien, None if noi is None else khung.phu(noi) >= 0.3)


def luu_nghe_thuat(mau: np.ndarray, bang: np.ndarray, khung: Khung, ten: str) -> tuple[float, float]:
    """Cắt sát mảnh nghệ thuật và ghi ở đúng cỡ nghệ thuật (rig vẽ phóng PIXEL lần); trả về góc trên trái (toạ độ rig)."""
    ys, xs = np.nonzero(mau >= 0)
    if not len(ys):
        ys, xs = np.array([khung.ay - 1]), np.array([khung.ax])
    y0, x0 = int(ys.min()), int(xs.min())
    o = mau[y0:ys.max() + 1, x0:xs.max() + 1]
    a = np.zeros(o.shape + (4,), np.uint8)
    a[o >= 0, :3] = bang[o[o >= 0]]
    a[o >= 0, 3] = 255
    Image.fromarray(a, "RGBA").save(RA / ten)
    return PIXEL * (x0 - khung.ax), PIXEL * (y0 - khung.ay)


class HoaTiet:
    """Vẽ họa tiết (lưới nhện, hình nhện, viền kim tuyến, khuy, đường may) thẳng trên lưới nghệ thuật của một mảnh,
    sau khi dáng và sáng tối đã thu về lưới: mỗi nét đúng 1 ô, chỉ trên phần ruột (không đè viền ngoài). Mỗi nét thuộc
    một nhóm (mặc định theo màu); ô không chạm ô cùng nhóm nào (8 hướng) thì trả lại màu vải, nên không có chấm lẻ."""

    def __init__(self, khung: Khung, bang: np.ndarray, mau: np.ndarray) -> None:
        self.khung, self.bang, self.goc, self.mau = khung, bang, mau, mau.copy()
        vien = int(np.nonzero((bang == MAU_VIEN).all(1))[0][0])
        self.ruot = (mau >= 0) & (mau != vien)
        self.net = np.zeros(mau.shape, np.int32)  # nhóm nét của từng ô (0 = vải)
        self.nhom: dict = {}
        self.yy, self.xx = np.mgrid[0:mau.shape[0], 0:mau.shape[1]]

    def vung(self, m: np.ndarray) -> np.ndarray:
        """Mặt nạ khung gốc (350x395) sang lưới nghệ thuật."""
        return self.khung.phu(self.khung.dat(m)) >= 0.5

    def o(self, x: float, y: float) -> tuple[int, int]:
        """Ô nghệ thuật chứa điểm (x, y) của khung gốc."""
        ax, ay = self.khung.nghe_thuat(x, y)
        return int(ax), int(ay)

    def to(self, o: np.ndarray, rgb: tuple[int, int, int], k: float = 1.0, nhom=None) -> None:
        """Tô các ô họa tiết (trong ruột) bằng màu gần nhất của bảng; k làm tối như tay, chân xa. Các nét cùng `nhom`
        (mặc định cùng màu) tính là một nét khi bỏ ô lẻ (khuy nằm trên nẹp, tròng trắng và viền mắt)."""
        o = o & self.ruot
        self.mau[o] = chi_so_mau(np.array([rgb], np.float32) * k, self.bang)[0]
        self.net[o] = self.nhom.setdefault(rgb if nhom is None else nhom, len(self.nhom) + 1)

    def duong(self, a: tuple[int, int], b: tuple[int, int]) -> np.ndarray:
        """Đường thẳng 1 ô (8 hướng liền) giữa hai ô."""
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1])) + 1
        xs = np.round(np.linspace(a[0], b[0], n)).astype(int)
        ys = np.round(np.linspace(a[1], b[1], n)).astype(int)
        o = np.zeros(self.mau.shape, bool)
        ok = (xs >= 0) & (xs < o.shape[1]) & (ys >= 0) & (ys < o.shape[0])
        o[ys[ok], xs[ok]] = True
        return o

    def bien(self, vung: np.ndarray, ke: np.ndarray) -> np.ndarray:
        """Ô của `vung` có ô kề (4 hướng) thuộc `ke`: ranh giới 1 ô giữa hai mảng."""
        p = np.pad(ke & ~vung, 1)
        return vung & (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])

    def day(self, vung: np.ndarray) -> np.ndarray:
        """Mỗi cột, ô ruột thấp nhất của `vung` (ngay trên viền gấu): đường viền gấu 1 ô."""
        v = vung & self.ruot
        o = np.zeros(v.shape, bool)
        cot = np.nonzero(v.any(0))[0]
        o[v.shape[0] - 1 - np.argmax(v[::-1, cot], 0), cot] = True
        return o

    def hinh(self, x0: int, y0: int, mau_ve: list[str]) -> np.ndarray:
        """Hình vẽ tay theo ô (dòng chữ, 'X' là ô tô), góc trên trái ở (x0, y0)."""
        o = np.zeros(self.mau.shape, bool)
        for dy, dong in enumerate(mau_ve):
            for dx, c in enumerate(dong):
                if c == "X" and 0 <= y0 + dy < o.shape[0] and 0 <= x0 + dx < o.shape[1]:
                    o[y0 + dy, x0 + dx] = True
        return o

    def xong(self) -> np.ndarray:
        for g in range(1, len(self.nhom) + 1):
            p = np.pad(self.net == g, 1)
            ke = sum(p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx]
                     for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)
            le = (self.net == g) & (ke == 0)
            self.mau[le] = self.goc[le]
        return self.mau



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


def vung_toc_hien(non: np.ndarray, khung: Khung) -> list[list[float]]:
    """Đa giác bậc thang theo lưới nghệ thuật (toạ độ rig) của vùng tóc được hiện khi đội nón: mỗi cột hiện từ hàng
    mép vành dưới cùng trở xuống (hàng đó nón đè lên); ngoài bề ngang nón giữ độ cao mép vành ở hai đầu.
    `non` là mặt nạ nghệ thuật của nón."""
    cot = non.any(0)
    day = np.where(cot, non.shape[0] - 1 - np.argmax(non[::-1], 0), 0)
    trai, phai = np.nonzero(cot)[0][[0, -1]]
    day[:trai] = day[trai]
    day[phai + 1:] = day[phai]
    diem = []
    for j, y in enumerate(day):
        if diem and diem[-1][1] == y:
            diem[-1][0] = j + 1
        else:
            diem += [[j, y], [j + 1, y]]
    diem += [[non.shape[1], non.shape[0] + 10], [0, non.shape[0] + 10]]
    return [[PIXEL * (int(x) - khung.ax), PIXEL * (int(y) - khung.ay)] for x, y in diem]


# ---------- chạy ----------

def xu_ly() -> None:
    shutil.rmtree(RA, ignore_errors=True)
    for thu_muc in ("than", "mat", "ca", *(f"do/{o}" for o in ("toc", "ao", "quan", "dep", "non"))):
        (RA / thu_muc).mkdir(parents=True, exist_ok=True)
    goc_xuong = np.array(Image.open(VAO / "nam-xuong.png").convert("RGBA"))
    cao = np.ptp(np.nonzero(goc_xuong[..., 3])[0]) + 1
    khung = Khung(cao)
    ds_non = {s: nhom_non(GOC / "02-asset-goc" / s, n) for s, n in SO_HANG_SHEET_NON.items()}
    yy = np.mgrid[0:395, 0:350][0]
    lop_xuong = phan_lop(goc_xuong)
    mau_da = np.median(goc_xuong[lop_xuong["da"] & (yy > 110) & (yy < 150), :3].astype(np.float32), 0)  # da trán
    rig = {
        "pixel": PIXEL,
        "tiLe": round(khung.ti_le, 6),
        "huong": {},
        "tuDo": {
            o: [{"id": k, "ten": v[0]} for k, v in bang.items()] + [{"id": k, "ten": v[0]} for k, v in DO_VE.items() if v[1] == o]
            for o, bang in (("toc", TOC), ("ao", AO), ("quan", QUAN), ("dep", DEP), ("non", NON))
        },
        "macDinh": MAC_DINH,
        "ca": {},
    }
    # Mảnh chỉ được ghi sau khi có bảng màu chung (lập từ mọi mảnh), nên lúc dựng chỉ ghi lại việc cần làm;
    # mục trong rig.json nhận x, y khi ghi xong.
    # (tên file, khung nới RGBA, mặt nạ nối, mục rig, hàm vẽ họa tiết trên lưới nghệ thuật hoặc None)
    viec: list[tuple[str, np.ndarray, np.ndarray | None, dict, object]] = []
    viec_mat: list[tuple[str, np.ndarray, dict]] = []  # lớp mặt vẽ sẵn trên lưới nghệ thuật
    non_cat: list[dict] = []  # nón cần vùng tóc được hiện

    def xuat(ten: str, src: np.ndarray, m: np.ndarray | None = None, dich: tuple[int, int] = (0, 0),
             noi: np.ndarray | None = None, hoa=None, **them) -> dict:
        """Ghi lại một mảnh (khung gốc, phần trong m). `noi`: vùng (khung gốc) mảnh này nối liền mà không kẻ viền.
        `hoa(ht: HoaTiet)`: họa tiết nét mảnh vẽ sau khi mảnh đã về lưới nghệ thuật."""
        muc = {"anh": ten, **them}
        viec.append((ten, khung.dat(src, m, dich), None if noi is None else khung.dat(noi), muc, hoa))
        return muc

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
            than = bo_gai_lung(ve_lai_lung_nghieng(anh_than, than & ~tay, tay))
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
        # thân nền + áo + quần; quần nối liền dưới áo nên mép trên của quần không kẻ viền
        nhan = chia_than(anh_than, than)
        vung_ao = than & (nhan == 1)
        xuong["than"] = xuat(f"than/{huong}-than.png", than_tran(anh_than, than, nhan, mau_da), than, khop=khung.diem(NEO[0], 330.0))
        for o, bang, so in (("ao", AO, 1), ("quan", QUAN, 2)):
            vai = than & (nhan == so)
            for id_, (_, mau) in bang.items():
                src = anh_than if mau is None else doi_mau(anh_than, vai, mau)
                do[o][id_] = {"than": xuat(f"do/{o}/{id_}-{huong}-than.png", src, vai, noi=vung_ao if o == "quan" else None)}
        # chân nền + dép
        chan_src = {}
        for ten, (cm, k) in chan.items():
            nc = chia_chan(anh_chan, cm)
            nen = chan_tran(anh_chan, cm, nc, mau_da)
            chan_src[ten] = (nen, cm, k)
            xuong[ten] = xuat(f"than/{huong}-{ten}.png", lam_toi(nen, k), cm, khop=khung.diem(*diem_khop(cm)))
            dep = cm & (nc == 1)
            for id_, (_, mau) in DEP.items():
                src = anh_chan if mau is None else doi_mau(anh_chan, dep, mau)
                do["dep"].setdefault(id_, {})[ten] = xuat(f"do/dep/{id_}-{huong}-{ten}.png", lam_toi(src, k), dep)
        tay_src = {}
        for ten, (tm, k) in tay_ds.items():
            tay_src[ten] = (anh, tm, k)
            xuong[ten] = xuat(f"than/{huong}-{ten}.png", lam_toi(anh, k), tm, khop=khung.diem(*diem_khop(tm)))
        # đồ vẽ bằng code phủ nhiều xương (thân, tay, chân; tà sau của áo dài nằm sau chân)
        for id_, ham in (("ao-dai-do", ao_dai), ("do-nguoi-nhen", do_nguoi_nhen), ("ao-ba-ba-nau", ao_ba_ba), ("quan-dai-den", quan_dai_den)):
            o = DO_VE[id_][1]
            manh_mon = ham(huong, anh_than, than, nhan, tay_src, chan_src)
            do[o][id_] = {ten: xuat(f"do/{o}/{id_}-{huong}-{ten}.png", manh[0], manh[1], hoa=manh[2] if len(manh) > 2 else None,
                                    noi=vung_ao if (o, ten) == ("quan", "than") else None)
                          for ten, manh in manh_mon.items()}
            do[o][id_].update(che=DO_VE[id_][2], anNen=DO_VE[id_][3])
        # đầu: lớp mặt (vẽ trên lưới nghệ thuật, cả lông mày), đầu trọc nối liền cổ (không kẻ viền ở chỗ nối), tóc
        anh_dau = anh.copy()
        mat = {}
        may = long_may(anh, huong)
        toc = mat_na_toc(anh, TOC_Y_MAX["nam"]) & ~may & dau
        if huong in MAT_HOP:
            tam = tach_mat(anh_dau, dau, huong)
            cac_may = []  # lông mày gốc: (tâm x, tâm y, rộng) ở khung gốc, vá da rồi vẽ lại trên lưới
            nhan_may, so_may = ndimage.label(may & dau)
            for i in range(1, so_may + 1):
                ys_m, xs_m = np.nonzero(nhan_may == i)
                cac_may.append((float(xs_m.mean()), float(ys_m.mean()), int(np.ptp(xs_m)) + 1))
            lap_vung(anh_dau, ndimage.binary_dilation(may, iterations=1) & dau & ~toc)
            for kieu in ("binh-thuong", "vui", "ngac-nhien", "chop-mat"):
                mat[kieu] = {"anh": f"mat/{huong}-{kieu}.png"}
                viec_mat.append((mat[kieu]["anh"], ve_mat_nghe_thuat(khung, huong, tam, kieu, cac_may), mat[kieu]))
        troc, dau_nen = dau_troc(anh_dau, dau, toc, may, huong, mau_da)
        co = than & co_cot[None, :] & (yy <= CAT_CO + 11)
        khop_dau = (NEO[0] if huong != "trai" else 178.0, float(CAT_CO))
        xuong["dau"] = xuat(f"than/{huong}-dau.png", troc, dau_nen, noi=co, khop=khung.diem(*khop_dau))
        img_mu, m_mu, hoa_mu = mu_nguoi_nhen(huong, troc, dau_nen)
        manh = xuat(f"do/non/mu-nguoi-nhen-{huong}-dau.png", img_mu, m_mu, noi=co, hoa=hoa_mu)
        do["non"]["mu-nguoi-nhen"] = {"dau": manh, "che": DO_VE["mu-nguoi-nhen"][2], "anNen": DO_VE["mu-nguoi-nhen"][3]}
        for id_, (_, gioi) in TOC.items():
            src = anh if gioi == "nam" else np.array(Image.open(VAO / f"{gioi}-{huong}.png").convert("RGBA"))
            mm = toc if gioi == "nam" else mat_na_toc(src, TOC_Y_MAX[gioi]) & ~long_may(src, huong)
            do["toc"][id_] = {"dau": xuat(f"do/toc/{id_}-{huong}-dau.png", src, mm, (0, 0) if gioi == "nam" else LECH_NU[huong])}
        manh = xuat(f"do/toc/toc-ong-ba-{huong}-dau.png", *toc_ong_ba(huong, anh, toc))
        do["toc"]["toc-ong-ba"] = {"dau": manh, "che": DO_VE["toc-ong-ba"][2], "anNen": DO_VE["toc-ong-ba"][3]}
        # nón: đặt theo khung đầu gốc (có tóc) như trước, thẳng từ sheet nón độ phân giải cao
        ys, xs = np.nonzero(dau)
        rong_dau = xs.max() - xs.min()
        for id_, (_, sheet, o_sheet, he_so, day) in NON.items():
            kn = dat_non(ds_non[sheet][o_sheet[huong]], rong_dau * he_so, day[huong], (xs.min() + xs.max()) / 2)
            muc = {"anh": f"do/non/{id_}-{huong}-dau.png"}
            viec.append((muc["anh"], kn, None, muc, None))
            do["non"][id_] = {"dau": muc}
            non_cat.append(do["non"][id_])
        rig["huong"][huong] = {
            "xuong": xuong,
            "thuTu": thu_tu,
            "tayCam": tay_cam,
            "banTay": khung.diem(*diem_khop(tay_ds[tay_cam][0], tren=False, sau=8)),
            "dinhDau": khung.diem(float((xs.min() + xs.max()) / 2), float(np.nonzero(dau_nen)[0].min())),
            "mat": mat,
            "do": do,
        }
    # bảng màu chung lập từ mọi mảnh, rồi mới đưa từng mảnh về lưới nghệ thuật và ghi
    rng = np.random.default_rng(7)
    mau_mau = []
    for _, fr, _, _, _ in viec:
        px = fr[fr[..., 3] >= 128][:, :3]
        mau_mau.append(px[rng.choice(len(px), min(SAU_SO_MAU, len(px)), replace=False)] if len(px) else px)
    bang = lap_bang_mau(np.concatenate(mau_mau))
    np.save(BANG_MAU, bang)
    nghe_thuat = {}
    for ten, fr, noi, muc, hoa in viec:
        mau = ve_nghe_thuat(khung, fr, bang, noi)
        if hoa is not None:
            ht = HoaTiet(khung, bang, mau)
            hoa(ht)
            mau = ht.xong()
        nghe_thuat[ten] = mau
        muc["x"], muc["y"] = luu_nghe_thuat(mau, bang, khung, ten)
    for ten, a, muc in viec_mat:
        mau = np.full(a.shape[:2], -1)
        dac = a[..., 3] > 0
        mau[dac] = chi_so_mau(a[dac][:, :3], bang)
        muc["x"], muc["y"] = luu_nghe_thuat(mau, bang, khung, ten)
    for h in rig["huong"].values():
        for o in ("toc", "non"):
            for mon in h["do"][o].values():
                mon["dinh"] = mon["dau"]["y"]
    for mon in non_cat:
        mon["tocHien"] = vung_toc_hien(nghe_thuat[mon["dau"]["anh"]] >= 0, khung)
    sheet_ca: dict[str, list] = {}
    for ten, (_, _, _, ten_hien, nho, lon) in CA.items():
        anh_ca(ten, sheet_ca).save(RA / "ca" / f"{ten}.png")
        rig["ca"][ten] = {"anh": f"ca/{ten}.png", "ten": ten_hien, "cm": [nho, lon]}
    for gioi, tp in MAC_DINH.items():
        anh_xem(rig, tp).save(RA / f"xem-{gioi}.png")
    (RA / "rig.json").write_text(json.dumps(rig, ensure_ascii=False, indent=1), encoding="utf-8")


def anh_xem(rig: dict, tp: dict) -> Image.Image:
    """Ảnh chọn nhân vật: hướng xuống, tư thế đứng, ghép đúng luật của rig từ mảnh nghệ thuật: lớp sau chân, thứ tự
    xương và lớp, ô bị che, ảnh nền bị ẩn, tóc cắt dưới vành nón. Ghép trên lưới nghệ thuật (khung 130x140 px thế giới)
    rồi phóng nguyên lần nearest gần gấp 2 cỡ thế giới, không làm mịn."""
    h = rig["huong"]["xuong"]
    pixel = rig["pixel"]
    cv = Image.new("RGBA", (round(130 / pixel), round(140 / pixel)), (0, 0, 0, 0))
    goc = (round(64 / pixel), round(128 / pixel))
    mon = {o: h["do"][o][i] for o, i in tp.items() if i}
    che = {c for m in mon.values() for c in m.get("che", [])}
    an_nen = {x for m in mon.values() for x in m.get("anNen", [])}

    def dan(p: dict, cat: list | None = None) -> None:
        lop = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        lop.alpha_composite(Image.open(RA / p["anh"]).convert("RGBA"), (round(goc[0] + p["x"] / pixel), round(goc[1] + p["y"] / pixel)))
        if cat:
            vung = Image.new("L", cv.size, 0)
            ImageDraw.Draw(vung).polygon([(goc[0] + x / pixel, goc[1] + y / pixel) for x, y in cat], fill=255)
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
    phong = max(1, round(2 * pixel))
    return cv.resize((cv.width * phong, cv.height * phong), Image.Resampling.NEAREST)


if __name__ == "__main__":
    xu_ly()
