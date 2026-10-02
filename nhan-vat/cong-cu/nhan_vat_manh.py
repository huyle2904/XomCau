"""Tách nhân vật thành mảnh + lớp đồ để ghép rig bằng code (PixiJS).

Game chỉ có một thân nhân vật. Nam và nữ dùng chung thân, tay, chân, mặt; nữ chỉ khác kiểu tóc.
Mọi tóc, áo, quần, dép, nón là lớp riêng gắn vào xương nên dùng được cho cả hai.

Vào:
- nhan-vat/nguon/goc/nam-{xuong,trai,len}.png: khung 350x395, neo chân ở giữa đáy,
  đã nâng vùng tối (ra từ cong-cu-chung/nhan_vat_4_huong.py). Thân, mặt và đồ mặc định lấy từ đây.
- nhan-vat/nguon/goc/nu-{...}.png: chỉ lấy tóc đuôi ngựa, canh theo mắt vào đầu nam.
- nhan-vat/nguon/sheet-non.webp: 2 hàng nón (nón lá, mũ tai bèo) x 3 cột (xuống, trái, lên).
- nhan-vat/nguon/sheet-khan-dong.webp: 1 hàng khăn đóng đỏ x 3 cột (xuống, trái, lên).
- sinh-vat/du-lieu.json: tên, cỡ cm, rộng trong cảnh (`dung.rongCanh`) của sinh vật giơ trên tay, ghi vào rig.json mục
  `ca` (ảnh trong cảnh do sinh-vat/cong-cu/xuat_the.py dựng ở sinh-vat/anh/canh/).
Ra (xoá và xuất lại mỗi lần chạy):
- nhan-vat/anh/than/<hướng>-<xương>.png: thân nền (đầu trọc, thân trần mặc quần lót, chân trần).
- nhan-vat/anh/do/<ô>/<món>-<hướng>-<xương>.png: tóc, áo, quần, dép, nón. nhan-vat/anh/mat/<hướng>-<biểu cảm>.png.
- nhan-vat/anh/xem-nam.png, xem-nu.png: ảnh chọn nhân vật.
- nhan-vat/anh/rig.json: xương (ảnh nền, khớp xoay), thứ tự vẽ, đồ theo ô và theo xương, vùng tóc được hiện khi đội
  nón, ô bị che và xương bị ẩn ảnh nền khi mặc món, danh mục tủ đồ, trang phục mặc định của nam và nữ, sinh vật trong cảnh.
- nhan-vat/xem/nhan-vat-chuan.png: ảnh duyệt chuẩn (nam, nữ, 3 hướng và hướng phải lật, vài bộ đồ, cỡ trong game và
  bản 1 px ảnh = 1 px).
Nhân vật là diễn viên mềm (AGENTS.md mục 3, 4): mảnh giữ độ phân giải, màu, nét và alpha của khung gốc (không thu về
lưới, không ép bảng màu). rig.json có "mem": true và "tiLeAnh" (px thế giới cho mỗi px ảnh mảnh, người nam hướng xuống
cao CAO_TREN_NEN px thế giới); toạ độ tính bằng px thế giới từ điểm neo chân, y hướng xuống, không làm tròn về lưới.
Hướng phải = lật hướng trái lúc chạy.

Chạy: python nhan-vat/cong-cu/nhan_vat_manh.py

Cách tách:
1. Mảnh: đầu = mọi pixel trên đường cắt cổ; thân = áo, quần, da cổ; tay, chân = các mảng da riêng; dép
   theo chân gần nhất. Pixel viền về mảnh gần nhất, mỗi mảnh giữ thêm viền chung 4px để xoay không hở.
   Dải VIEN_MANH px sát mép mảnh (trừ chỗ nối liền mảnh khác) chỗ cắt qua màu sáng chuyển dần về nâu #3F2E2B như nét
   viền gốc.
2. Chỗ bị che khi xoay được vá: cổ kéo dài dưới đầu, đầu đùi kéo dài dưới quần, hướng nghiêng vẽ lại
   lưng áo và quần dưới cánh tay. Tay xa, chân xa ở hướng nghiêng là bản tối của tay, chân gần.
3. Mặt: tìm mắt, miệng, má, lông mày gốc rồi vá da lên đầu nền; mặt bình thường dán lại đúng nét gốc, vui, ngạc nhiên,
   chớp mắt vẽ mịn ở độ phân giải khung gốc (mat_mem).
4. Tóc = mảng tối dày của đầu (bỏ nét viền mảnh), loang lại để lấy ngọn tóc, trừ lông mày. Chỗ tóc
   cũ trên đầu nền thay bằng sọ da + viền mới, nên kiểu tóc nào đặt lên cũng không lộ vết tóc cũ.
5. Áo, quần: pixel thân chia theo màu (trắng, xanh đậm, da), viền về vùng gần nhất. Thân nền đổi vùng
   áo thành da, vùng quần thành quần lót. Dép tương tự trên chân; chân nền là bàn chân trần.
6. Biến thể màu: đổi màu vải, giữ sáng tối nếp vải và giữ viền nâu.
7. Nón: đặt theo khung tóc; mỗi nón lưu vùng tóc được hiện (dưới mép vành) để rig cắt tóc bằng mặt nạ.
   Khăn đóng là nón dạng vòng: lỗ giữa vòng được lấp bằng màu lòng khăn.
8. Đồ vẽ bằng code (áo dài đỏ, đồ người nhện, mũ người nhện, áo bà ba, quần dài): dáng và sáng tối tô thẳng lên
   dáng mảnh thân, tay, chân, đầu nền (khớp tuyệt đối với rig, lọc trung vị để không lộ vết đồ cũ); họa tiết nét mảnh
   (lưới nhện, hình nhện, mắt mặt nạ, viền kim tuyến, viền tà, khuy, đường may, ranh vải) vẽ sau bằng HoaTiet: lưới mịn
   SS_MIN ô mỗi px, nét dày NET_HOA px, thu về theo tỉ lệ phủ nên khử răng cưa; cỡ hình và khoảng cách đo bằng ô map.
   Áo dài có tà sau vẽ sau hai chân ở hướng nghiêng (mảnh "thanSau"). Đồ liền che quần, dép; mũ trùm che tóc, mặt và
   thay luôn đầu nền (dáng bao lồi của đầu bỏ tai).
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont
from scipy import ndimage
from scipy.spatial import ConvexHull

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import NHAN_VAT, SINH_VAT  # noqa: E402
from nhan_vat_4_huong import CAO_TREN_NEN, nang_vung_toi  # noqa: E402
from xu_ly_sprite import extract_sprites  # noqa: E402

VAO = NHAN_VAT / "nguon/goc"
RA = NHAN_VAT / "anh"
O_MAP = 1672 / 960  # px thế giới mỗi ô map (lưới cảnh 960x540): cỡ hình họa tiết, khoảng cách khuy đo bằng ô map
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
NON = {  # id: (tên, sheet trong nhan-vat/nguon, ô theo hướng, hệ số rộng so với tóc, đáy vành y theo hướng)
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


def doc_ca() -> dict[str, dict]:
    """Mục `ca` của rig.json theo sinh-vat/du-lieu.json: id -> tên file ảnh trong cảnh (sinh-vat/anh/canh/<id>.png, dựng
    bởi sinh-vat/cong-cu/xuat_the.py), tên, cỡ cm nhỏ nhất, lớn nhất (rác là [0, 0]) và rộng trong cảnh (px thế giới)."""
    du_lieu = json.loads((SINH_VAT / "du-lieu.json").read_text(encoding="utf-8"))
    return {ten: {"anh": f"{ten}.png", "ten": v["ten"], "cm": list(v["cm"] or (0, 0)), "rong": v["dung"]["rongCanh"]}
            for ten, v in du_lieu.items()}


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

def tach_mat(anh: np.ndarray, dau: np.ndarray, huong: str) -> tuple[dict[int, tuple[float, float]], dict[int, np.ndarray]]:
    """Tìm mắt, má, miệng gốc và vá da lên chỗ đó (lớp mặt dán lại nét gốc hoặc vẽ biểu cảm khác, mat_mem).
    Trả về tâm từng nét và vùng đã vá của từng nét (khung gốc)."""
    lop = phan_lop(anh)
    net = np.zeros(dau.shape, bool)
    tam, vung = {}, {}
    for i, (x0, y0, x1, y1) in enumerate(MAT_HOP[huong]):
        hop = np.zeros_like(net)
        hop[y0:y1, x0:x1] = True
        m = hop & dau & ~lop["da"]
        m = ndimage.binary_dilation(m, iterations=1) & hop & dau
        net |= m
        ys, xs = np.nonzero(m)
        tam[i] = (float(xs.mean()), float(ys.mean()))
        vung[i] = ndimage.binary_dilation(m, iterations=2) & dau
    lap_vung(anh, ndimage.binary_dilation(net, iterations=2) & dau)
    return tam, vung


SS_MIN = 4  # vẽ nét mềm ở 4 lần độ phân giải khung gốc rồi thu về: khử răng cưa


def ve_min(ham, w: int = 350, h: int = 395) -> np.ndarray:
    """Vẽ bằng ImageDraw ở SS_MIN lần độ phân giải (ham(d, k): k là hệ số nhân toạ độ khung gốc) rồi thu về khung gốc
    bằng trung bình trên màu đã nhân alpha, nên mép nét khử răng cưa mà không viền tối. Trả về RGBA uint8."""
    im = Image.new("RGBA", (w * SS_MIN, h * SS_MIN), (0, 0, 0, 0))
    ham(ImageDraw.Draw(im), SS_MIN)
    a = np.array(im).astype(np.float32)
    a[..., :3] *= a[..., 3:] / 255
    a = a.reshape(h, SS_MIN, w, SS_MIN, 4).mean((1, 3))
    a[..., :3] /= np.maximum(a[..., 3:] / 255, 1e-6)
    return np.clip(a, 0, 255).round().astype(np.uint8)


def chong_mem(duoi: np.ndarray, tren: np.ndarray) -> np.ndarray:
    """Đặt lớp `tren` lên `duoi` (RGBA, alpha bất kỳ), phép "over" thường."""
    a, b = duoi.astype(np.float32) / 255, tren.astype(np.float32) / 255
    at = b[..., 3:] + a[..., 3:] * (1 - b[..., 3:])
    rgb = (b[..., :3] * b[..., 3:] + a[..., :3] * a[..., 3:] * (1 - b[..., 3:])) / np.maximum(at, 1e-6)
    return np.clip(np.concatenate([rgb, at], -1) * 255, 0, 255).round().astype(np.uint8)


def mat_mem(anh: np.ndarray, huong: str, tam: dict, vung: dict, vung_may: np.ndarray, kieu: str) -> np.ndarray:
    """Lớp mặt bộ mềm (khung gốc 395x350, RGBA). Bình thường: dán lại đúng nét gốc (mắt, lông mày, má, miệng) lên đúng
    vùng đã vá da, nên mặt y như ảnh gốc. Biểu cảm khác giữ má và lông mày gốc, vẽ mịn mắt, miệng ở độ phân giải khung
    gốc (khử răng cưa), cỡ theo nét gốc: vui mắt cười ^ và miệng mở có lưỡi; ngạc nhiên lông mày nhướn, mắt gốc kéo cao
    thêm, miệng tròn; chớp mắt là vạch ngang bo tròn, giữ miệng gốc."""
    lop = np.zeros_like(anh)
    xuong = huong == "xuong"
    so_mat = [0, 1] if xuong else [0]
    vung_mat = np.zeros(anh.shape[:2], bool)
    for i in so_mat:
        vung_mat |= vung[i]

    def dan(m: np.ndarray, len_tren: int = 0) -> None:
        src = np.zeros_like(anh)
        src[m] = anh[m]
        if len_tren:
            src = np.roll(src, -len_tren, 0)
        co = src[..., 3] > 0
        lop[co] = src[co]

    for i in ((2, 3) if xuong else ()):  # má gốc, trừ phần lấn vào vùng mắt
        dan(vung[i] & ~vung_mat)
    dan(vung_may, 5 if kieu == "ngac-nhien" else 0)
    if kieu == "binh-thuong":
        dan(vung_mat)
    elif kieu == "ngac-nhien":  # mắt gốc kéo cao thêm 1/5, giữ đáy mắt
        for i in so_mat:
            ys, xs = np.nonzero(vung[i])
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
            o = anh[y0:y1, x0:x1].copy()
            o[~vung[i][y0:y1, x0:x1]] = 0
            cao = round((y1 - y0) * 1.2)
            keo = np.array(Image.fromarray(o, "RGBA").convert("RGBa").resize((x1 - x0, cao), Image.Resampling.BICUBIC).convert("RGBA"))
            keo[..., 3] = np.where(keo[..., 3] >= 128, 255, 0)
            dich = np.zeros_like(anh)
            dich[y1 - cao:y1, x0:x1] = keo
            co = dich[..., 3] > 0
            lop[co] = dich[co]
    if xuong and kieu in ("binh-thuong", "chop-mat"):
        dan(vung[4])
    mx, my = tam[4] if xuong else MIENG_NGHIENG
    rm = 12 if xuong else 7  # nửa bề rộng miệng
    rx = 12 if xuong else 10  # nửa bề rộng mắt

    def ve(d: ImageDraw.ImageDraw, k: int) -> None:
        def h(*v: float) -> list[float]:
            return [x * k for x in v]
        for cx, cy in (tam[i] for i in so_mat):
            if kieu == "vui":
                d.arc(h(cx - rx, cy - 6, cx + rx, cy + 12), 200, 340, fill=MAU_MAT, width=5 * k)
            elif kieu == "chop-mat":
                d.rounded_rectangle(h(cx - rx + 2, cy + 1, cx + rx - 2, cy + 6), radius=2.5 * k, fill=MAU_MAT)
        if kieu == "vui":
            d.chord(h(mx - rm, my - 9, mx + rm, my + 13), 0, 180, fill=MAU_MIENG)
            d.chord(h(mx - rm * 0.5, my + 3, mx + rm * 0.5, my + 13), 0, 180, fill=MAU_LUOI)
        elif kieu == "ngac-nhien":
            r = 6 if xuong else 4
            d.ellipse(h(mx - r, my - 4, mx + r, my + 10), fill=MAU_MIENG)

    return chong_mem(lop, ve_min(ve))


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


NHEN = ["X...X", ".XXX.", "XXXXX", ".XXX.", "X.X.X"]  # hình nhện 5x5 ô map trên ngực, lưng


def bo_vien(m: np.ndarray) -> np.ndarray:
    """Ô mép (4 hướng) của một mặt nạ trên lưới mịn: đường viền 1 ô."""
    return m & ~ndimage.binary_erosion(m, structure=ndimage.generate_binary_structure(2, 1), border_value=0)


def luoi_o(ht: HoaTiet, vung: np.ndarray, so_doc: int, so_ngang: int, k: float = 1.0) -> None:
    """Lưới nhện thưa: so_doc đường dọc, so_ngang đường ngang cách đều trong vùng, nét đỏ thẫm."""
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
    """Lưới nhện toả từ một ô: so_tia tia thẳng và một vòng bầu dục giữa chừng, nét đỏ thẫm, chỉ trong vùng."""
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
    """Mắt mặt nạ người nhện: bầu dục nghiêng (bán trục rx, ry px khung gốc) trắng, viền nâu than. Trả về ô mắt và viền."""
    ax, ay = ht.luoi(*tam)
    a = np.radians(nghieng)
    dx, dy = ht.xx + 0.5 - ax, ht.yy + 0.5 - ay
    u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
    trong = ((u / (rx * SS_MIN)) ** 2 + (v / (ry * SS_MIN)) ** 2 <= 1) & ht.ruot
    vien = ndimage.binary_dilation(trong, structure=ndimage.generate_binary_structure(2, 1)) & ~trong & ht.ruot
    ht.to(trong, MAU_SANG)
    ht.to(vien, MAU_TOI)
    return trong | vien


def ve_ta(tren: tuple[float, float, float], duoi: tuple[float, float, float]) -> tuple[np.ndarray, np.ndarray]:
    """Dáng tà áo dài: từ eo (y, x trái, x phải) rủ xuống gấu (y, x trái, x phải), bo tròn góc gấu; sáng giữa
    tối mép như lụa rủ. Viền, viền gấu kim tuyến, hoa văn vẽ sau bằng HoaTiet (hoa_ta)."""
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
    """Tà áo dài: viền nâu quanh tà (trừ mép eo liền thân áo), viền gấu kim tuyến ngay trên viền gấu, hoa văn kim tuyến
    hình chữ thập 3x3 ô map."""
    t = ht.vung(mta)
    mep = bo_vien(t) & (ht.yy > ht.o(0, y_eo)[1])
    ht.to(mep, MAU_VIEN)
    ht.to(ht.day(t & ~mep), VANG)
    for x, y in hoa:
        cx, cy = ht.o(x, y)
        ht.to(ht.hinh(cx, cy, [".X.", "XXX", ".X."]) & t & ~mep, VANG)


def chong(duoi: np.ndarray, tren: np.ndarray) -> np.ndarray:
    """Đặt lớp `tren` lên `duoi` (cả hai RGBA, alpha nhị phân)."""
    ra = duoi.copy()
    co = tren[..., 3] > 0
    ra[co] = tren[co]
    return ra


def ao_dai(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Áo dài đỏ: thân áo tới eo, tay áo dài tới cổ tay, tà trước/sau rủ tới mắt cá, quần lụa trắng lộ ở xẻ tà.
    Hướng nghiêng: tà sau nằm sau chân nên ra xương riêng 'thanSau'. Dáng và sáng tối tô thẳng lên mảnh; ranh vải, viền
    tà, viền kim tuyến (nẹp chéo, cổ, gấu tà, cổ tay áo) và hoa văn vẽ sau bằng HoaTiet."""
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
    thưa đỏ thẫm, ranh đỏ xanh và hình nhện 5x5 ô map trên ngực, lưng vẽ bằng HoaTiet."""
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
            ht.to(ht.hinh(cx, cy, NHEN), MAU_TOI)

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
    tròn trơn như đầu trùm vải. Mắt trắng viền nâu than và lưới toả từ giữa mặt vẽ bằng HoaTiet.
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
    Dáng, sáng tối, cổ áo màu sáng tô thẳng lên mảnh; ranh cổ, bo gấu, nẹp, khuy, đường may lưng, bo tay áo vẽ bằng
    HoaTiet."""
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
            ht.to(nep, NAU_AO_TOI)  # nẹp khuy trước, đường may giữa lưng
            if huong == "xuong":  # khuy cách đều 3 ô map trên nẹp
                hang = np.round(np.arange(y0 + 2 * ht.c, y1 - ht.c, 3 * ht.c)).astype(int)
                ht.to(nep & np.isin(ht.yy, hang), NUT_AO)

    ra = {"than": (img, ao, hoa_than)}
    for ten, (src, tm, k) in tay.items():
        co_tay = np.nonzero(tm)[0].max() - 26
        vai = tm & (yy < co_tay)
        ra[ten] = (lam_toi(nhuom_phang(src, vai, NAU_AO), k), vai, lambda ht, k=k: ht.to(ht.day(ht.ruot), NAU_AO_TOI, k))
    return ra


def quan_dai_den(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Quần dài đen tới mắt cá: phần hông theo đúng dáng quần đùi gốc, hai ống phủ chân tới trên bàn chân
    (dép vẽ sau nên đè lên gấu quần); gấu quần là dải viền ngoài của mảnh."""
    yy = np.mgrid[0:395, 0:350][0]
    hong = than & (nhan == 2)
    ra = {"than": (nhuom_phang(anh_than, hong, DEN_QUAN), hong)}
    for ten, (src, cm, k) in chan.items():
        ong = cm & (yy < 362)
        ra[ten] = (lam_toi(nhuom_phang(src, ong, DEN_QUAN), k), ong)
    return ra


# ---------- khung, mảnh, họa tiết ----------

MAU_TOI = (54, 40, 36)  # nâu than cho vùng tối
VIEN_MANH = 5  # px khung gốc: dải viền ngoài của mảnh (chỗ cắt qua màu sáng được kẻ nâu như nét viền gốc)
NET_HOA = 4.5  # px khung gốc: bề dày nét họa tiết, cỡ nét mảnh của ảnh gốc


class Khung:
    """Khung gốc nới chung của mọi mảnh (khung gốc 350x395 thêm LE_X mỗi bên, LE_TREN phía trên): mảnh ghi ở độ phân giải
    khung gốc, 1 px ảnh = ti_le px thế giới; toạ độ rig tính từ neo chân, không làm tròn."""

    def __init__(self, cao: int) -> None:
        self.ti_le = CAO_TREN_NEN / cao  # px thế giới trên 1 px khung gốc (người nam hướng xuống cao CAO_TREN_NEN)
        self.o_px = O_MAP / self.ti_le  # px khung gốc của 1 ô map: thước đo cỡ họa tiết
        self.w, self.h = 350 + 2 * LE_X, 395 + LE_TREN  # khung gốc nới
        self.nx, self.ny = NEO[0] + LE_X, NEO[1] + LE_TREN  # neo chân trong khung nới

    def diem(self, x: float, y: float) -> list[float]:
        """Điểm của khung gốc sang toạ độ rig (px thế giới, gốc tại neo chân)."""
        return [round(self.ti_le * (x - NEO[0]), 4), round(self.ti_le * (y - NEO[1]), 4)]

    def rig(self, x: float, y: float) -> list[float]:
        """Góc px (x, y) của khung nới sang toạ độ rig."""
        return [round(self.ti_le * (x - self.nx), 4), round(self.ti_le * (y - self.ny), 4)]

    def dat(self, anh_goc: np.ndarray, m: np.ndarray | None = None, dich: tuple[int, int] = (0, 0)) -> np.ndarray:
        """Đặt lớp (chỉ phần trong m) vào khung nới, dời `dich` px."""
        khung = np.zeros((self.h, self.w) + anh_goc.shape[2:], anh_goc.dtype)
        src = anh_goc.copy()
        if m is not None:
            src[~m] = 0
        dx, dy = dich
        khung[LE_TREN + dy:LE_TREN + dy + 395, LE_X + dx:LE_X + dx + 350] = src
        return khung


def lam_manh(fr: np.ndarray, noi: np.ndarray | None) -> tuple[np.ndarray, np.ndarray]:
    """Mảnh từ khung nới RGBA: giữ nguyên màu và alpha gốc; dải VIEN_MANH px sát mép ngoài (trừ chỗ nối `noi` với mảnh
    khác) mà sáng (chỗ cắt qua vải, da) chuyển dần về nâu viền, chỗ đã tối (nét viền gốc) giữ nguyên. Px trong suốt mang
    màu px đặc gần nhất để lọc tuyến tính không lem viền sáng. Trả về ảnh và phần ruột (trong dải viền) cho họa tiết."""
    dac = fr[..., 3] >= 128
    kc = ndimage.distance_transform_edt(dac if noi is None else dac | noi)  # tới px trong suốt gần nhất ngoài chỗ nối
    w = np.clip(VIEN_MANH + 0.5 - kc, 0, 1) * dac
    rgb = fr[..., :3].astype(np.float32)
    w *= np.clip((rgb @ LUM - 70) / 40, 0, 1)
    rgb = rgb * (1 - w[..., None]) + np.array(MAU_VIEN, np.float32) * w[..., None]
    ra = fr.copy()
    ra[..., :3] = rgb.round().astype(np.uint8)
    if dac.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~dac, return_indices=True)
        ra[~dac, :3] = ra[iy[~dac], ix[~dac], :3]
    return ra, kc > VIEN_MANH


class HoaTiet:
    """Vẽ họa tiết (lưới nhện, hình nhện, viền kim tuyến, khuy, đường may) lên một mảnh: lưới mịn SS_MIN ô mỗi px khung
    gốc (cắt sát mảnh), chỉ trên phần ruột (không đè viền ngoài); mỗi nét 1 ô lưới được nới thành nét tròn dày NET_HOA px
    rồi thu về khung gốc theo tỉ lệ phủ, nên khử răng cưa. `c`: số ô lưới của 1 ô map, thước đo cỡ hình và khoảng cách."""

    def __init__(self, khung: Khung, anh: np.ndarray, ruot: np.ndarray) -> None:
        ys, xs = np.nonzero(anh[..., 3])
        self.y0, self.x0 = max(0, int(ys.min()) - 2), max(0, int(xs.min()) - 2)
        self.y1, self.x1 = min(anh.shape[0], int(ys.max()) + 3), min(anh.shape[1], int(xs.max()) + 3)
        self.anh, self.kn = anh, khung
        self.ruot = np.repeat(np.repeat(ruot[self.y0:self.y1, self.x0:self.x1], SS_MIN, 0), SS_MIN, 1)
        self.yy, self.xx = np.mgrid[0:self.ruot.shape[0], 0:self.ruot.shape[1]]
        self.c = SS_MIN * khung.o_px
        self.nhan = np.full(self.ruot.shape, -1, np.int32)
        self.mau_net: list[np.ndarray] = []

    def luoi(self, x: float, y: float) -> tuple[float, float]:
        """Điểm khung gốc (px, tâm px) sang toạ độ liên tục trên lưới mịn."""
        return (x + 0.5 + LE_X - self.x0) * SS_MIN, (y + 0.5 + LE_TREN - self.y0) * SS_MIN

    def vung(self, m: np.ndarray) -> np.ndarray:
        """Mặt nạ khung gốc (350x395) sang lưới mịn."""
        k = self.kn.dat(m)[self.y0:self.y1, self.x0:self.x1]
        return np.repeat(np.repeat(k, SS_MIN, 0), SS_MIN, 1)

    def o(self, x: float, y: float) -> tuple[int, int]:
        """Ô lưới mịn chứa điểm (x, y) của khung gốc."""
        ax, ay = self.luoi(x, y)
        return int(ax), int(ay)

    def to(self, o: np.ndarray, rgb: tuple[int, int, int], k: float = 1.0) -> None:
        """Tô nét (ô lưới mịn) dày NET_HOA px trong ruột; k làm tối như tay, chân xa. Nét sau đè nét trước."""
        if not o.any():
            return
        r = NET_HOA * SS_MIN / 2
        le = int(np.ceil(r)) + 1
        ys, xs = np.nonzero(o)
        a, b = max(0, ys.min() - le), min(o.shape[0], ys.max() + le + 1)
        c, d = max(0, xs.min() - le), min(o.shape[1], xs.max() + le + 1)
        net = np.zeros(o.shape, bool)
        net[a:b, c:d] = ndimage.distance_transform_edt(~o[a:b, c:d]) <= r
        net &= self.ruot
        self.nhan[net] = len(self.mau_net)
        self.mau_net.append(np.array(rgb, np.float32) * k)

    def duong(self, a: tuple[int, int], b: tuple[int, int]) -> np.ndarray:
        """Đường thẳng 1 ô (8 hướng liền) giữa hai ô."""
        n = max(abs(b[0] - a[0]), abs(b[1] - a[1])) + 1
        xs = np.round(np.linspace(a[0], b[0], n)).astype(int)
        ys = np.round(np.linspace(a[1], b[1], n)).astype(int)
        o = np.zeros(self.ruot.shape, bool)
        ok = (xs >= 0) & (xs < o.shape[1]) & (ys >= 0) & (ys < o.shape[0])
        o[ys[ok], xs[ok]] = True
        return o

    def bien(self, vung: np.ndarray, ke: np.ndarray) -> np.ndarray:
        """Ô của `vung` có ô kề (4 hướng) thuộc `ke`: ranh giới 1 ô giữa hai mảng."""
        p = np.pad(ke & ~vung, 1)
        return vung & (p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])

    def day(self, vung: np.ndarray) -> np.ndarray:
        """Mỗi cột, ô ruột thấp nhất của `vung` (ngay trên viền gấu): đường viền gấu."""
        v = vung & self.ruot
        o = np.zeros(v.shape, bool)
        cot = np.nonzero(v.any(0))[0]
        o[v.shape[0] - 1 - np.argmax(v[::-1, cot], 0), cot] = True
        return o

    def hinh(self, cx: int, cy: int, mau_ve: list[str]) -> np.ndarray:
        """Hình vẽ theo ô map (dòng chữ, 'X' là ô) thành nét nối tâm các ô 'X' kề nhau (8 hướng), ô giữa hình ở (cx, cy)."""
        h, w = len(mau_ve), len(mau_ve[0])
        tam = {(dx, dy): (round(cx + (dx - (w - 1) / 2) * self.c), round(cy + (dy - (h - 1) / 2) * self.c))
               for dy, dong in enumerate(mau_ve) for dx, ch in enumerate(dong) if ch == "X"}
        o = np.zeros(self.ruot.shape, bool)
        for (dx, dy), p in tam.items():
            o |= self.duong(p, p)
            for kx, ky in ((1, 0), (0, 1), (1, 1), (-1, 1)):
                if (dx + kx, dy + ky) in tam:
                    o |= self.duong(p, tam[(dx + kx, dy + ky)])
        return o

    def xong(self) -> np.ndarray:
        """Thu nét về khung gốc: mỗi px trộn màu nét theo tỉ lệ ô lưới mịn bị phủ."""
        sh, sw = self.y1 - self.y0, self.x1 - self.x0
        co = self.nhan >= 0
        idx = ((self.yy[co] // SS_MIN) * sw + self.xx[co] // SS_MIN).ravel()
        mau = np.array(self.mau_net, np.float32).reshape(-1, 3)[self.nhan[co]]
        n = SS_MIN * SS_MIN
        phu = (np.bincount(idx, minlength=sh * sw) / n).reshape(sh, sw, 1)
        tong = np.stack([np.bincount(idx, weights=mau[:, i], minlength=sh * sw) for i in range(3)], 1).reshape(sh, sw, 3) / n
        ra = self.anh.copy()
        cat = ra[self.y0:self.y1, self.x0:self.x1, :3].astype(np.float32)
        ra[self.y0:self.y1, self.x0:self.x1, :3] = np.clip(cat * (1 - phu) + tong, 0, 255).round().astype(np.uint8)
        return ra


def luu_manh(a: np.ndarray, khung: Khung, ten: str) -> tuple[float, float]:
    """Cắt sát mảnh (khung nới RGBA) và ghi ở độ phân giải khung gốc; trả về góc trên trái (toạ độ rig)."""
    ys, xs = np.nonzero(a[..., 3])
    if not len(ys):
        ys, xs = np.array([khung.ny - 1]), np.array([khung.nx])
    y0, x0 = int(ys.min()), int(xs.min())
    Image.fromarray(a[y0:ys.max() + 1, x0:xs.max() + 1], "RGBA").save(RA / ten)
    return tuple(khung.rig(x0, y0))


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
    """Đặt nón vào khung gốc nới (h x w): co giãn theo bề rộng (giữ alpha mềm của mép), đáy vành ở day_y, tâm ở giua_x."""
    k = rong / non.shape[1]
    anh = Image.fromarray(non, "RGBA")
    anh = anh.convert("RGBa").resize((max(1, round(non.shape[1] * k)), max(1, round(non.shape[0] * k))), Image.Resampling.BOX).convert("RGBA")
    a = np.array(anh)
    h, w = 395 + LE_TREN, 350 + 2 * LE_X
    khung = np.zeros((h, w, 4), np.uint8)
    x0 = int(round(giua_x + LE_X - a.shape[1] / 2))
    y0 = int(round(day_y + LE_TREN - a.shape[0]))
    khung[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = a
    return khung


def vung_toc_hien(non: np.ndarray, khung: Khung) -> list[list[float]]:
    """Đa giác bậc thang (toạ độ rig) của vùng tóc được hiện khi đội nón: mỗi cột hiện từ hàng mép vành dưới cùng trở
    xuống (hàng đó nón đè lên); ngoài bề ngang nón giữ độ cao mép vành ở hai đầu. `non` là mặt nạ nón trên khung nới."""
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
    return [khung.rig(x, y) for x, y in diem]


# ---------- chạy ----------

def xu_ly() -> None:
    shutil.rmtree(RA, ignore_errors=True)
    for thu_muc in ("than", "mat", *(f"do/{o}" for o in ("toc", "ao", "quan", "dep", "non"))):
        (RA / thu_muc).mkdir(parents=True, exist_ok=True)
    goc_xuong = np.array(Image.open(VAO / "nam-xuong.png").convert("RGBA"))
    cao = np.ptp(np.nonzero(goc_xuong[..., 3])[0]) + 1
    khung = Khung(cao)
    ds_non = {s: nhom_non(NHAN_VAT / "nguon" / s, n) for s, n in SO_HANG_SHEET_NON.items()}
    yy = np.mgrid[0:395, 0:350][0]
    lop_xuong = phan_lop(goc_xuong)
    mau_da = np.median(goc_xuong[lop_xuong["da"] & (yy > 110) & (yy < 150), :3].astype(np.float32), 0)  # da trán
    rig = {
        "mem": True,
        "tiLeAnh": round(khung.ti_le, 6),
        "huong": {},
        "tuDo": {
            o: [{"id": k, "ten": v[0]} for k, v in bang.items()] + [{"id": k, "ten": v[0]} for k, v in DO_VE.items() if v[1] == o]
            for o, bang in (("toc", TOC), ("ao", AO), ("quan", QUAN), ("dep", DEP), ("non", NON))
        },
        "macDinh": MAC_DINH,
        "ca": doc_ca(),
    }

    def xuat(ten: str, src: np.ndarray, m: np.ndarray | None = None, dich: tuple[int, int] = (0, 0),
             noi: np.ndarray | None = None, hoa=None, **them) -> dict:
        """Dựng và ghi một mảnh (khung gốc, phần trong m, dời `dich`). `noi`: vùng (khung gốc) mảnh này nối liền mà không
        kẻ viền. `hoa(ht: HoaTiet)`: họa tiết nét mảnh vẽ sau. Trả về mục rig (ảnh, góc trên trái, khoá thêm)."""
        a, ruot = lam_manh(khung.dat(src, m, dich), None if noi is None else khung.dat(noi))
        if hoa is not None:
            ht = HoaTiet(khung, a, ruot)
            hoa(ht)
            a = ht.xong()
        x, y = luu_manh(a, khung, ten)
        return {"anh": ten, "x": x, "y": y, **them}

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
        # đầu: lớp mặt (dán lại nét gốc, biểu cảm khác vẽ mịn), đầu trọc nối liền cổ (không kẻ viền ở chỗ nối), tóc
        anh_dau = anh.copy()
        mat = {}
        may = long_may(anh, huong)
        toc = mat_na_toc(anh, TOC_Y_MAX["nam"]) & ~may & dau
        if huong in MAT_HOP:
            tam, vung_net = tach_mat(anh_dau, dau, huong)
            vung_may = ndimage.binary_dilation(may, iterations=1) & dau & ~toc
            lap_vung(anh_dau, vung_may)
            for kieu in ("binh-thuong", "vui", "ngac-nhien", "chop-mat"):
                ten = f"mat/{huong}-{kieu}.png"
                x, y = luu_manh(khung.dat(mat_mem(anh, huong, tam, vung_net, vung_may, kieu)), khung, ten)
                mat[kieu] = {"anh": ten, "x": x, "y": y}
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
        # nón: đặt theo khung đầu gốc (có tóc), thẳng từ sheet nón độ phân giải cao; tóc chỉ hiện dưới mép vành
        ys, xs = np.nonzero(dau)
        rong_dau = xs.max() - xs.min()
        for id_, (_, sheet, o_sheet, he_so, day) in NON.items():
            a, _ = lam_manh(dat_non(ds_non[sheet][o_sheet[huong]], rong_dau * he_so, day[huong], (xs.min() + xs.max()) / 2), None)
            ten = f"do/non/{id_}-{huong}-dau.png"
            x, y = luu_manh(a, khung, ten)
            do["non"][id_] = {"dau": {"anh": ten, "x": x, "y": y}, "tocHien": vung_toc_hien(a[..., 3] >= 128, khung)}
        for o in ("toc", "non"):
            for mon in do[o].values():
                mon["dinh"] = mon["dau"]["y"]
        rig["huong"][huong] = {
            "xuong": xuong,
            "thuTu": thu_tu,
            "tayCam": tay_cam,
            "banTay": khung.diem(*diem_khop(tay_ds[tay_cam][0], tren=False, sau=8)),
            "dinhDau": khung.diem(float((xs.min() + xs.max()) / 2), float(np.nonzero(dau_nen)[0].min())),
            "mat": mat,
            "do": do,
        }
    for gioi, tp in MAC_DINH.items():
        anh_xem(rig, tp).save(RA / f"xem-{gioi}.png")
    (RA / "rig.json").write_text(json.dumps(rig, ensure_ascii=False, indent=1), encoding="utf-8")
    anh_chuan(rig)


# ---------- ghép ảnh tĩnh (ảnh chọn nhân vật, ảnh duyệt chuẩn) ----------

KHUNG_GHEP = (130, 140, 64, 128)  # khung ghép (px thế giới): rộng, cao, neo chân x, y


def ghep(rig: dict, tp: dict, huong: str = "xuong") -> Image.Image:
    """Nhân vật tư thế đứng ghép đúng luật của rig (lớp sau chân, thứ tự xương và lớp, ô bị che, ảnh nền bị ẩn, tóc
    cắt dưới vành nón) ở độ phân giải mảnh, khung KHUNG_GHEP; hướng phải là lật hướng trái."""
    h = rig["huong"]["trai" if huong == "phai" else huong]
    don_vi = rig["tiLeAnh"]  # px thế giới mỗi px ảnh mảnh
    w, cao, nx, ny = KHUNG_GHEP
    cv = Image.new("RGBA", (round(w / don_vi), round(cao / don_vi)), (0, 0, 0, 0))
    goc = (round(nx / don_vi), round(ny / don_vi))
    mon = {o: h["do"][o][i] for o, i in tp.items() if i}
    che = {c for m in mon.values() for c in m.get("che", [])}
    an_nen = {x for m in mon.values() for x in m.get("anNen", [])}

    def dan(p: dict, cat: list | None = None) -> None:
        lop = Image.new("RGBA", cv.size, (0, 0, 0, 0))
        lop.alpha_composite(Image.open(RA / p["anh"]).convert("RGBA"), (round(goc[0] + p["x"] / don_vi), round(goc[1] + p["y"] / don_vi)))
        if cat:
            vung = Image.new("L", cv.size, 0)
            ImageDraw.Draw(vung).polygon([(goc[0] + x / don_vi, goc[1] + y / don_vi) for x, y in cat], fill=255)
            lop.putalpha(ImageChops.multiply(lop.getchannel("A"), vung))
        cv.alpha_composite(lop)

    for ten in ["thanSau", *h["thuTu"]]:
        if ten in h["xuong"] and ten not in an_nen:
            dan(h["xuong"][ten])
        for o in THU_TU_LOP:
            if o in che:
                continue
            if o == "mat":
                if ten == "dau" and "binh-thuong" in h["mat"]:
                    dan(h["mat"]["binh-thuong"])
            elif o in mon and ten in mon[o]:
                dan(mon[o][ten], mon["non"].get("tocHien") if o == "toc" and "non" in mon else None)
    if huong == "phai":
        cv = cv.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transform(cv.size, Image.Transform.AFFINE, (1, 0, cv.width - 2 * goc[0], 0, 1, 0))
    return cv


def thu(anh: Image.Image, k: float) -> Image.Image:
    """Thu mịn (Lanczos trên màu đã nhân alpha) theo hệ số k."""
    return anh.convert("RGBa").resize((round(anh.width * k), round(anh.height * k)), Image.Resampling.LANCZOS).convert("RGBA")


def anh_xem(rig: dict, tp: dict) -> Image.Image:
    """Ảnh chọn nhân vật: hướng xuống, tư thế đứng, thu mịn về đúng gấp 2 cỡ thế giới."""
    return thu(ghep(rig, tp), 2 * rig["tiLeAnh"])


CHUAN = [  # ảnh duyệt chuẩn: (nhãn, bộ đồ)
    ("Nam mặc định", MAC_DINH["nam"]),
    ("Nữ mặc định", MAC_DINH["nu"]),
    ("Nam, nón lá", {"toc": "toc-ngan", "ao": "ao-ba-lo-soc", "quan": "quan-dui-kaki", "dep": "dep-lao-do", "non": "non-la"}),
    ("Nữ, áo dài", {"toc": "toc-duoi-ngua", "ao": "ao-dai-do", "quan": None, "dep": "dep-lao-do", "non": "khan-dong-do"}),
    ("Nam, mũ tai bèo", {"toc": "toc-ngan", "ao": "ao-ba-lo-xanh", "quan": "quan-dui-do", "dep": "dep-lao-xanh", "non": "mu-tai-beo"}),
    ("Ông Ba (NPC)", {"toc": "toc-ong-ba", "ao": "ao-ba-ba-nau", "quan": "quan-dai-den", "dep": "dep-lao-xanh", "non": "non-la"}),
]
HUONG_CHUAN = [("xuong", "xuống"), ("trai", "trái"), ("phai", "phải"), ("len", "lên")]
S_GAME = 2  # px màn mỗi ô map ở góc nhìn Vừa của màn 1920x1080 DPR 1 (map/README.md mục 1)
NEN_CHUAN, CHU_CHUAN = (119, 201, 71, 255), (42, 26, 20)


def font_chuan(co: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for f in ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(f, co)
        except OSError:
            continue
    return ImageFont.load_default()


def anh_chuan(rig: dict) -> None:
    """nhan-vat/xem/nhan-vat-chuan.png: trái là các bộ đồ x 4 hướng đúng cỡ trong game (người cao khoảng 57 ô map, mỗi ô
    S_GAME px, thu mịn), phải là nam, nữ mặc định 4 hướng phóng to (1 px ảnh mảnh = 1 px, đúng nét ảnh gốc)."""
    k = S_GAME / O_MAP * rig["tiLeAnh"]  # px ảnh chuẩn mỗi px ảnh mảnh ở cỡ trong game
    f = font_chuan(18)
    nho = [[thu(ghep(rig, tp, hg), k) for hg, _ in HUONG_CHUAN] for _, tp in CHUAN]
    to = [[ghep(rig, tp, hg) for hg, _ in HUONG_CHUAN] for _, tp in CHUAN[:2]]
    hop = np.array([a.getchannel("A").getbbox() for hang in to for a in hang])
    cat = (int(hop[:, 0].min()) - 12, int(hop[:, 1].min()) - 12, int(hop[:, 2].max()) + 12, int(hop[:, 3].max()) + 12)
    to = [[a.crop(cat) for a in hang] for hang in to]  # cắt chung sát mọi hình phóng to
    cw, ch = nho[0][0].size
    tw, th = to[0][0].size
    nhan_w, dau_h, le = 170, 64, 24
    trai_w = nhan_w + cw * len(HUONG_CHUAN)
    w = le + trai_w + le + tw * len(HUONG_CHUAN) + le
    h = le + dau_h + max(ch * len(CHUAN), th * len(to)) + le
    cv = Image.new("RGBA", (w, h), NEN_CHUAN)
    d = ImageDraw.Draw(cv)
    d.text((le, le), f"Cỡ trong game ({S_GAME} px mỗi ô map)", font=f, fill=CHU_CHUAN)
    d.text((le + trai_w + le, le), "Phóng to: 1 px ảnh mảnh = 1 px", font=f, fill=CHU_CHUAN)
    y0 = le + dau_h
    for i, (nhan, _) in enumerate(CHUAN):
        d.text((le, y0 + i * ch + ch // 2 - 10), nhan, font=f, fill=CHU_CHUAN)
        for j, anh in enumerate(nho[i]):
            cv.alpha_composite(anh, (le + nhan_w + j * cw, y0 + i * ch))
    for j, (_, ten) in enumerate(HUONG_CHUAN):
        d.text((le + nhan_w + j * cw + 4, y0 - 22), ten, font=f, fill=CHU_CHUAN)
    for i, hang in enumerate(to):
        for j, anh in enumerate(hang):
            cv.alpha_composite(anh, (le + trai_w + le + j * tw, y0 + i * th))
    ra = NHAN_VAT / "xem" / "nhan-vat-chuan.png"
    cv.save(ra)
    print(f"-> {ra.relative_to(NHAN_VAT.parent)} {cv.size}")


if __name__ == "__main__":
    xu_ly()
