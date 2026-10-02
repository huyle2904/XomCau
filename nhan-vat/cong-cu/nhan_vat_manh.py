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
from functools import partial
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont
from scipy import ndimage
from scipy.spatial import ConvexHull

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import NHAN_VAT, NPC, SINH_VAT  # noqa: E402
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
MU_LUOI_TRAI_RONG = {"xuong": 0.90, "trai": 1.08, "len": 0.95}  # bề rộng ảnh mũ / bề rộng đầu (lưỡi trai làm ảnh rộng ra)
MU_LUOI_TRAI_DAY = {"xuong": 120, "trai": 118, "len": 128}
MU_LUOI_TRAI_DOI = {"xuong": 0, "trai": -50, "len": 0}
TOC_QUA_KHE = (66, 54, 60)  # màu tóc tối thấy qua khe quai cài sau mũ lưỡi trai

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
    "dep-lao-hong": ("Dép lào hồng", (236, 120, 164)),  # bé Na
}
NON = {  # id: (tên, sheet trong nhan-vat/nguon, ô theo hướng, hệ số rộng so với tóc (1 số hoặc theo hướng), đáy vành y
    # theo hướng[, dời ngang theo hướng: tâm nón lệch tâm ảnh, như mũ lưỡi trai có lưỡi trai chìa ra trước])
    "non-la": ("Nón lá", "sheet-non.webp", {"xuong": 2, "trai": 2, "len": 2}, 1.28, {"xuong": 122, "trai": 118, "len": 124}),
    "mu-tai-beo": ("Mũ tai bèo", "sheet-non.webp", {"xuong": 3, "trai": 4, "len": 5}, 1.04, {"xuong": 134, "trai": 130, "len": 136}),
    "khan-dong-do": ("Khăn đóng đỏ", "sheet-khan-dong.webp", {"xuong": 0, "trai": 1, "len": 2}, 0.88, {"xuong": 144, "trai": 138, "len": 146}),
    # mũ lưỡi trai của anh Tuấn (rêu) và bác tài xe khách (xanh): cùng một tỉ lệ sheet ở cả 3 hướng
    "mu-luoi-trai-reu": ("Mũ lưỡi trai rêu", "sheet-mu-luoi-trai.webp", {"xuong": 0, "trai": 1, "len": 2},
                         MU_LUOI_TRAI_RONG, MU_LUOI_TRAI_DAY, MU_LUOI_TRAI_DOI),
    "mu-luoi-trai-xanh": ("Mũ lưỡi trai xanh", "sheet-mu-luoi-trai.webp", {"xuong": 3, "trai": 4, "len": 5},
                          MU_LUOI_TRAI_RONG, MU_LUOI_TRAI_DAY, MU_LUOI_TRAI_DOI),
}
SO_HANG_SHEET_NON = {"sheet-non.webp": 2, "sheet-khan-dong.webp": 1, "sheet-mu-luoi-trai.webp": 2}  # 3 cột (xuống, trái, lên) mỗi hàng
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
    # đồ riêng 9 NPC Phố Cầu Son (không bán: vat-pham/du-lieu.json mục do có phatHanh false); mặc được cho mọi nhân vật
    "ao-thun-tap-de": ("Áo thun tạp dề", "ao", [], []),  # chú Bảy
    "ao-gile-cau": ("Gile câu cá", "ao", [], []),  # anh Tuấn
    "ao-dai-xanh-ngoc": ("Áo dài xanh ngọc", "ao", ["quan"], ["than"]),  # cô Mai
    "vay-yem-hong": ("Váy yếm hồng", "ao", ["quan"], []),  # bé Na
    "ao-so-mi-trang": ("Sơ mi trắng nơ đỏ", "ao", [], []),  # chị Hai
    "ao-ba-ba-tim": ("Áo bà ba tím", "ao", [], []),  # cô Ba
    "ao-ba-ba-khan-ran": ("Áo bà ba khăn rằn", "ao", [], []),  # bà Sáu
    "ao-tap-trang": ("Áo tập trắng", "ao", [], []),  # ông Tư
    "ao-dong-phuc-xanh": ("Đồng phục tài xế", "ao", [], []),  # bác tài xe khách
    "quan-tay-xam": ("Quần tây xám", "quan", [], []),
    "quan-tap-trang": ("Quần tập trắng", "quan", [], []),
    "giay-da-den": ("Giày da đen", "dep", [], []),
    "giay-vai-den": ("Giày vải đen", "dep", [], []),
    "toc-bui": ("Tóc búi", "toc", [], []),
    "toc-bui-bac": ("Tóc búi bạc", "toc", [], []),
    "toc-no-hong": ("Tóc kẹp nơ hồng", "toc", [], []),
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


def ve_ta(tren: tuple[float, float, float], duoi: tuple[float, float, float], mau=DO_AO_DAI) -> tuple[np.ndarray, np.ndarray]:
    """Dáng tà áo dài: từ eo (y, x trái, x phải) rủ xuống gấu (y, x trái, x phải), bo tròn góc gấu; sáng giữa
    tối mép như lụa rủ. Viền, viền gấu kim tuyến, hoa văn vẽ sau bằng HoaTiet (hoa_ta)."""
    (y0, a0, b0), (y1, a1, b1) = tren, duoi
    bo = 9
    diem = [(a0, y0), (b0, y0), (b1, y1 - bo), (b1 - bo * 0.3, y1 - bo * 0.3), (b1 - bo, y1),
            (a1 + bo, y1), (a1 + bo * 0.3, y1 - bo * 0.3), (a1, y1 - bo)]
    im = Image.new("RGBA", (350, 395), (0, 0, 0, 0))
    ImageDraw.Draw(im).polygon(diem, fill=tuple(mau) + (255,))
    a = np.array(im)
    m = a[..., 3] > 0
    ys, xs = np.nonzero(m)
    for y in np.unique(ys):
        cot = xs[ys == y]
        giua, nua = (cot.min() + cot.max()) / 2, max(1.0, (cot.max() - cot.min()) / 2)
        k = 1.06 - 0.22 * (np.abs(cot - giua) / nua) ** 2
        a[y, cot, :3] = np.clip(np.array(mau, np.float32) * k[:, None], 0, 255).round().astype(np.uint8)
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


def ao_dai(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict,
           mau=DO_AO_DAI) -> dict:
    """Áo dài (mặc định đỏ): thân áo tới eo, tay áo dài tới cổ tay, tà trước/sau rủ tới mắt cá, quần lụa trắng lộ ở xẻ tà.
    Hướng nghiêng: tà sau nằm sau chân nên ra xương riêng 'thanSau'. Dáng và sáng tối tô thẳng lên mảnh; ranh vải, viền
    tà, viền kim tuyến (nẹp chéo, cổ, gấu tà, cổ tay áo) và hoa văn vẽ sau bằng HoaTiet."""
    yy = np.mgrid[0:395, 0:350][0]
    lua = than & (nhan == 2) & (yy >= 290)  # quần lụa chỉ lộ dưới eo (chỗ xẻ tà); trên eo là thân áo
    img = nhuom_phang(anh_than, than, np.where(lua[..., None], np.array(TRANG_LUA, np.float32), np.array(mau, np.float32)), nhan)
    co = than & (nhan == 3) & (yy < 240)  # vùng cổ (cổ đứng của áo dài)
    m = than.copy()
    ra = {}
    if huong in ("xuong", "len"):
        ta, mta = ve_ta((286, 131, 219), (372, 122, 228), mau)
        hoa = [(150, 345), (200, 352), (175, 325)]
        img, m = chong(img, ta), m | mta
        lua_lo = lua & ~mta
    else:  # tà trước đè lên chân; tà sau nằm sau chân, phần ngang hông phủ lên thân để chỉ lộ quần ở chỗ xẻ tà
        ta, mta = ve_ta((286, 131, 175), (372, 112, 166), mau)
        hoa = [(140, 348)]
        sau, msau = ve_ta((286, 196, 229), (374, 204, 250), mau)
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
        ra[ten] = (lam_toi(nhuom_phang(src, vai, mau), k), vai, lambda ht, k=k: ht.to(ht.day(ht.ruot), VANG, k))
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


def ao_ba_ba(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict,
             mau=(NAU_AO, NAU_AO_SANG, NAU_AO_TOI), khan: bool = False) -> dict:
    """Áo bà ba (mặc định nâu; `mau` là vải, cổ, gấu): thân áo dài tới hông, cổ áo quanh lỗ cổ, tay dài tới cổ tay có bo
    gấu, hàng khuy trước (lưng áo có đường may giữa). Gấu áo phủ lên phần trên của quần nên quần dài hay quần đùi đều
    mặc kèm được. Dáng, sáng tối, cổ áo màu sáng tô thẳng lên mảnh; ranh cổ, bo gấu, nẹp, khuy, đường may lưng, bo tay
    áo vẽ bằng HoaTiet. `khan`: quàng thêm khăn rằn (khan_ran)."""
    vai_ao, vai_sang, vai_toi = mau
    yy, xx = np.mgrid[0:395, 0:350]
    ngang = np.nonzero(than[300])[0]
    giua, rong = float(ngang.mean()), float(np.ptp(ngang)) / 2
    gau = {"xuong": 322, "len": 322, "trai": 318}[huong] + 5 * np.clip(1 - ((xx - giua) / rong) ** 2, 0, 1)
    than_ao = (nhan == 1) | ((nhan == 2) & (yy < gau))
    quanh_co = ndimage.binary_dilation(nhan == 1, structure=dia(9)) & (nhan == 3) & (yy > 205)  # cổ áo bao lỗ cổ
    ao = than_ao | quanh_co
    img = nhuom_phang(anh_than, ao, vai_ao)
    img[quanh_co, :3] = vai_sang
    img[~ao] = 0
    cot = int(giua)
    y_co = int(np.nonzero(quanh_co[:, cot])[0].max()) if quanh_co[:, cot].any() else 240
    hoa_khan = None
    if khan:
        img_k, m_k, hoa_khan = khan_ran(huong, than, nhan, giua)
        img, ao = chong(img, img_k), ao | m_k

    def hoa_than(ht: HoaTiet) -> None:
        than_v = ht.vung(than_ao)
        ht.to(ht.bien(ht.vung(quanh_co), than_v), MAU_VIEN)  # ranh cổ áo
        bo_gau = ht.day(than_v)
        ht.to(bo_gau, vai_toi)
        if huong in ("xuong", "len"):
            x, y0 = ht.o(giua, y_co)
            y1 = int(np.nonzero(bo_gau[:, x])[0].min()) if bo_gau[:, x].any() else ht.o(0, gau[0, cot])[1]
            nep = (ht.xx == x) & (ht.yy > y0) & (ht.yy < y1) & than_v
            ht.to(nep, vai_toi)  # nẹp khuy trước, đường may giữa lưng
            if huong == "xuong":  # khuy cách đều 3 ô map trên nẹp
                hang = np.round(np.arange(y0 + 2 * ht.c, y1 - ht.c, 3 * ht.c)).astype(int)
                ht.to(nep & np.isin(ht.yy, hang), NUT_AO)
        if hoa_khan is not None:
            hoa_khan(ht)

    ra = {"than": (img, ao, hoa_than)}
    for ten, (src, tm, k) in tay.items():
        co_tay = np.nonzero(tm)[0].max() - 26
        vai = tm & (yy < co_tay)
        ra[ten] = (lam_toi(nhuom_phang(src, vai, vai_ao), k), vai, lambda ht, k=k: ht.to(ht.day(ht.ruot), vai_toi, k))
    return ra


def quan_dai(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict,
             mau=DEN_QUAN, ly: tuple[int, int, int] | None = None) -> dict:
    """Quần dài (mặc định đen) tới mắt cá: phần hông theo đúng dáng quần đùi gốc, hai ống phủ chân tới trên bàn chân
    (dép vẽ sau nên đè lên gấu quần); gấu quần là dải viền ngoài của mảnh. `ly`: màu đường ly giữa ống (quần tây), vẽ ở
    hướng xuống, lên."""
    yy = np.mgrid[0:395, 0:350][0]
    hong = than & (nhan == 2)
    ra = {"than": (nhuom_phang(anh_than, hong, mau), hong)}
    for ten, (src, cm, k) in chan.items():
        ong = cm & (yy < 362)
        hoa = None
        if ly is not None and huong != "trai":
            xs = np.nonzero(ong[340])[0]
            x_ly = float(xs.mean()) if len(xs) else 175.0

            def hoa(ht: HoaTiet, x_ly=x_ly, k=k) -> None:
                x, _ = ht.o(x_ly, 0)
                ht.to((ht.xx == x) & ht.ruot & (ht.yy > ht.o(0, 330)[1]), ly, k)

        ra[ten] = (lam_toi(nhuom_phang(src, ong, mau), k), ong, hoa)
    return ra


# ---------- Phố Cầu Son: đồ riêng của 9 NPC (npc/du-lieu.json), cùng cách vẽ với đồ Ông Ba ----------

TRANG_AO = (244, 241, 234)  # áo thun, sơ mi trắng: không trắng tinh
XAM_GAU = (196, 192, 186)  # gấu, nẹp của áo trắng
NAU_TAP_DE, NAU_TAP_DE_TOI = (132, 84, 52), (98, 60, 38)  # tạp dề cà phê
XANH_KHAN, XANH_KHAN_TOI = (128, 190, 226), (84, 146, 196)  # khăn vắt vai
CAM_AO, CAM_AO_TOI = (220, 112, 62), (170, 76, 42)  # áo thun dưới gile
REU_GILE, REU_GILE_TOI = (156, 146, 94), (114, 106, 64)  # gile câu cá kaki rêu
XANH_NGOC = (32, 164, 156)  # áo dài xanh ngọc
HONG_VAY, HONG_VAY_SANG, HONG_VAY_TOI = (236, 120, 164), (252, 178, 206), (190, 78, 124)
DO_NO = (214, 52, 64)  # nơ cổ đỏ
DEN_THAT_LUNG, BAC_KHOA = (66, 54, 52), (214, 206, 190)
TIM_AO = ((146, 86, 168), (178, 122, 200), (108, 58, 128))  # áo bà ba tím: vải, cổ, gấu
NAU_DO_AO = ((150, 76, 58), (182, 104, 82), (112, 52, 40))  # áo bà ba nâu đỏ (khác áo nâu của Ông Ba)
KEM_KHAN, DEN_KHAN = (240, 234, 222), (62, 56, 62)  # khăn rằn
XANH_DP, XANH_DP_SANG, XANH_DP_TOI = (72, 124, 198), (118, 164, 226), (46, 86, 150)  # đồng phục tài xế
XAM_QUAN, XAM_QUAN_LY = (116, 120, 130), (150, 154, 164)
TRANG_QUAN_TAP = (234, 234, 228)
DEN_GIAY, DEN_GIAY_SANG, KEM_DE = (60, 56, 62), (104, 100, 110), (226, 216, 196)


def da_giac(diem: list[tuple[float, float]]) -> np.ndarray:
    im = Image.new("L", (350, 395), 0)
    ImageDraw.Draw(im).polygon([tuple(p) for p in diem], fill=255)
    return np.array(im) > 0


def elip(cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    yy, xx = np.mgrid[0:395, 0:350]
    return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1


def net_day(diem: list[tuple[float, float]], day: float) -> np.ndarray:
    """Mặt nạ đường gấp khúc dày `day` px (dây tạp dề, quai yếm), đầu tròn."""
    im = Image.new("L", (350, 395), 0)
    d = ImageDraw.Draw(im)
    d.line([tuple(p) for p in diem], fill=255, width=int(round(day)), joint="curve")
    for x, y in (diem[0], diem[-1]):
        d.ellipse([x - day / 2, y - day / 2, x + day / 2, y + day / 2], fill=255)
    return np.array(im) > 0


def phu_vai(anh: np.ndarray, m: np.ndarray, mau, nhom: np.ndarray | None = None) -> np.ndarray:
    """nhuom_phang cho vùng m có thể tràn ra ngoài dáng ảnh (váy xoè, tạp dề): px ngoài dáng mượn màu của px trong
    ruột gần nhất (bỏ dải nét viền 7 px) nên không thành mảng tối. Trả về lớp chỉ có vùng m để chồng lên áo."""
    if not m.any():
        return np.zeros_like(anh)
    src = anh.copy()
    dac = anh[..., 3] >= 128
    ruot = ndimage.binary_erosion(dac, iterations=7)
    ngoai = m & ~dac
    if ngoai.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~ruot, return_indices=True)
        src[ngoai] = anh[iy[ngoai], ix[ngoai]]
        src[ngoai, 3] = 255
    ra = nhuom_phang(src, m, mau, nhom)
    ra[~m] = 0
    return ra


def than_ao_thuong(huong: str, than: np.ndarray, nhan: np.ndarray, gau_y: dict, vong_co: int = 9):
    """Thân áo thường: vùng áo gốc + phần quần trên gấu (gấu xệ 5 px ở giữa như áo bà ba) và cổ áo bao lỗ cổ.
    Trả về (mặt nạ thân áo, mặt nạ cổ, x giữa thân, y cổ ở giữa)."""
    yy, xx = np.mgrid[0:395, 0:350]
    ngang = np.nonzero(than[300])[0]
    giua, rong = float(ngang.mean()), float(np.ptp(ngang)) / 2
    gau = gau_y[huong] + 5 * np.clip(1 - ((xx - giua) / rong) ** 2, 0, 1)
    than_ao = (nhan == 1) | ((nhan == 2) & (yy < gau))
    quanh_co = ndimage.binary_dilation(nhan == 1, structure=dia(vong_co)) & (nhan == 3) & (yy > 205)
    cot = int(giua)
    y_co = int(np.nonzero(quanh_co[:, cot])[0].max()) if quanh_co[:, cot].any() else 240
    return than_ao, quanh_co, giua, y_co


def tay_ao(tay: dict, mau, mau_gau, dai: bool, co_tay_ao=None) -> dict:
    """Tay áo trên mảnh tay: ngắn (che 33 px đầu vai, tới giữa bắp tay) hoặc dài (tới cổ tay); viền gấu tay màu mau_gau,
    tay dài có thêm măng sét (co_tay_ao) ngay trên gấu."""
    yy = np.mgrid[0:395, 0:350][0]
    ra = {}
    for ten, (src, tm, k) in tay.items():
        ys = np.nonzero(tm)[0]
        cat = ys.max() - 26 if dai else ys.min() + 33
        vai = tm & (yy < cat)

        def hoa(ht: HoaTiet, k=k) -> None:
            gau = ht.day(ht.ruot)
            if co_tay_ao is not None:
                ht.to(np.roll(gau, -int(round(1.6 * ht.c)), 0) & ht.ruot, co_tay_ao, k)
            ht.to(gau, mau_gau, k)

        ra[ten] = (lam_toi(nhuom_phang(src, vai, mau), k), vai, hoa)
    return ra


def hcn(x0: float, y0: float, x1: float, y1: float) -> np.ndarray:
    return da_giac([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def vien_vung(ht: HoaTiet, m: np.ndarray, mau=MAU_VIEN, k: float = 1.0) -> None:
    """Kẻ nét quanh một vùng (túi áo, nắp túi, cổ áo) bên trong mảnh."""
    ht.to(bo_vien(ht.vung(m)) & ht.ruot, mau, k)


def co_be(huong: str, giua: float, y_co: int) -> np.ndarray:
    """Hai vạt cổ bẻ (sơ mi, đồng phục) nhọn xuống ngực; hướng nghiêng một vạt nhọn ra trước; hướng lên không có."""
    if huong == "xuong":
        return (da_giac([(giua - 25, 219), (giua - 2, y_co - 2), (giua - 9, y_co + 13), (giua - 27, 231)])
                | da_giac([(giua + 25, 219), (giua + 2, y_co - 2), (giua + 9, y_co + 13), (giua + 27, 231)]))
    if huong == "trai":
        return da_giac([(150, 224), (166, 222), (162, 232), (147, 242)])
    return np.zeros((395, 350), bool)


def ao_thun_tap_de(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Chú Bảy (cà phê vỉa hè): áo thun trắng tay ngắn, tạp dề nâu (yếm, dây cổ, dây buộc eo, túi trước; hướng lên là
    dây chéo và nơ buộc sau lưng), khăn xanh vắt vai trái (hướng xuống bên phải màn, hướng lên bên trái, hướng nghiêng
    vắt trên vai gần)."""
    yy = np.mgrid[0:395, 0:350][0]
    than_ao, quanh_co, giua, y_co = than_ao_thuong(huong, than, nhan, {"xuong": 306, "len": 306, "trai": 304})
    img = nhuom_phang(anh_than, than_ao | quanh_co, TRANG_AO)
    img[quanh_co, :3] = XAM_GAU
    if huong == "xuong":
        yem = da_giac([(giua - 27, 246), (giua + 27, 246), (giua + 30, 289), (giua + 48, 296), (giua + 50, 338),
                       (giua - 50, 338), (giua - 48, 296), (giua - 30, 289)])
        day = net_day([(giua - 24, 248), (giua - 19, 223)], 5) | net_day([(giua + 24, 248), (giua + 19, 223)], 5)
        day |= net_day([(giua - 30, 290), (giua - 50, 293)], 5) | net_day([(giua + 30, 290), (giua + 50, 293)], 5)
        tui = hcn(giua - 15, 304, giua + 15, 322)
        khan = da_giac([(giua + 4, 220), (giua + 25, 218), (giua + 28, 274), (giua + 18, 280), (giua + 7, 274)])
    elif huong == "len":
        yem, tui = np.zeros_like(than), np.zeros_like(than)
        day = net_day([(giua - 20, 223), (giua + 20, 290)], 5) | net_day([(giua + 20, 223), (giua - 20, 290)], 5)
        day |= net_day([(giua - 56, 290), (giua + 56, 290)], 6)
        day |= elip(giua - 10, 290, 10, 6) | elip(giua + 10, 290, 10, 6) | net_day([(giua - 4, 294), (giua - 12, 312)], 5)
        day |= net_day([(giua + 4, 294), (giua + 12, 312)], 5)
        khan = da_giac([(giua - 4, 220), (giua - 25, 218), (giua - 28, 272), (giua - 18, 278), (giua - 7, 272)])
    else:  # chỉ thấy mép yếm trước ngực, dây eo vòng ra sau lưng có nơ
        yem = da_giac([(129, 246), (146, 246), (147, 289), (150, 338), (124, 338), (127, 292)])
        day = net_day([(141, 247), (160, 223)], 5) | net_day([(146, 291), (214, 291)], 6) | elip(218, 291, 7, 6)
        day |= net_day([(218, 294), (226, 310)], 5)
        tui = np.zeros_like(than)
        khan = da_giac([(148, 222), (167, 220), (168, 262), (159, 268), (149, 262)])
    yem &= than | (yy > 330)
    ao = than_ao | quanh_co | yem | day | khan
    img = chong(img, phu_vai(anh_than, yem | day, NAU_TAP_DE, nhan))
    img[day & ~yem, :3] = NAU_TAP_DE_TOI
    img = chong(img, phu_vai(anh_than, khan, XANH_KHAN))
    img[~ao] = 0

    def hoa_than(ht: HoaTiet) -> None:
        ht.to(ht.bien(ht.vung(quanh_co), ht.vung(than_ao)), MAU_VIEN)
        ht.to(ht.day(ht.vung(than_ao & ~yem)), XAM_GAU)
        for m in (yem, day & ~yem, tui, khan):
            if m.any():
                vien_vung(ht, m)
        if khan.any():  # hai sọc trắng ở đầu khăn
            ys = np.nonzero(khan)[0]
            for y in (ys.max() - 12, ys.max() - 18):
                ht.to(ht.vung(khan) & (ht.yy == ht.o(0, y)[1]), TRANG_AO)

    ra = {"than": (img, ao, hoa_than)}
    ra.update(tay_ao(tay, TRANG_AO, XAM_GAU, False))
    if huong == "trai":  # khăn vắt qua đầu vai gần
        src, tm, k = tay["tayGan"]
        img_t, vai, hoa_t = ra["tayGan"]
        cap = da_giac([(170, 214), (226, 214), (230, 236), (206, 242), (176, 240), (166, 230)]) & ndimage.binary_dilation(tm, iterations=2)
        img_t = chong(img_t, phu_vai(src, cap, XANH_KHAN))

        def hoa_tg(ht: HoaTiet, cap=cap, hoa_t=hoa_t) -> None:
            hoa_t(ht)
            vien_vung(ht, cap)
            ht.to(ht.vung(cap) & (ht.yy == ht.o(0, 233)[1]), TRANG_AO)

        ra["tayGan"] = (img_t, vai | cap, hoa_tg)
    return ra


def ao_gile_cau(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Anh Tuấn (tiệm đồ câu): áo thun cam tay ngắn, gile câu cá kaki rêu nhiều túi có nắp: trước mở giữa (thấy áo
    thun, cổ chữ V), hai túi ngực, hai túi dưới; lưng có đường cầu vai và túi lưng lớn; hướng nghiêng một túi hông."""
    yy = np.mgrid[0:395, 0:350][0]
    than_ao, quanh_co, giua, y_co = than_ao_thuong(huong, than, nhan, {"xuong": 302, "len": 302, "trai": 300})
    gile = than_ao_thuong(huong, than, nhan, {"xuong": 312, "len": 312, "trai": 310})[0] & (yy >= 216)
    tui, nap = [], []
    if huong == "xuong":
        gile &= ~da_giac([(giua - 22, 214), (giua + 22, 214), (giua + 7, 262), (giua + 7, 330), (giua - 7, 330), (giua - 7, 262)])
        for s in (-1, 1):
            for x0, y0, x1, y1 in ((12, 250, 32, 268), (13, 280, 37, 302)):
                a, b = sorted((giua + s * x0, giua + s * x1))
                tui.append(hcn(a, y0, b, y1))
                nap.append(hcn(a - 1, y0 - 1, b + 1, y0 + 5))
    elif huong == "len":
        tui.append(hcn(giua - 32, 262, giua + 32, 296))
        nap.append(hcn(giua - 33, 261, giua + 33, 267))
    else:
        gile &= ~(da_giac([(128, 214), (152, 214), (140, 262), (139, 330), (128, 330)]))
        tui.append(hcn(143, 270, 165, 292))
        nap.append(hcn(142, 269, 166, 275))
    img = nhuom_phang(anh_than, than_ao | quanh_co, CAM_AO)
    img[quanh_co, :3] = CAM_AO_TOI
    img = chong(img, phu_vai(anh_than, gile, REU_GILE, nhan))
    for n in nap:
        img[n & gile, :3] = REU_GILE_TOI
    ao = than_ao | quanh_co | gile
    img[~ao] = 0

    def hoa_than(ht: HoaTiet) -> None:
        ht.to(ht.bien(ht.vung(quanh_co), ht.vung(than_ao)), MAU_VIEN)
        vien_vung(ht, gile)
        ht.to(ht.day(ht.vung(gile)), REU_GILE_TOI)
        if huong == "len":  # đường cầu vai
            ht.to(ht.vung(gile) & (ht.yy == ht.o(0, 244)[1]), REU_GILE_TOI)
        for t, n in zip(tui, nap):
            vien_vung(ht, t & gile)
            vien_vung(ht, n & gile)

    ra = {"than": (img, ao, hoa_than)}
    ra.update(tay_ao(tay, CAM_AO, CAM_AO_TOI, False))
    return ra


def vay_yem_hong(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Bé Na (tiệm thú cưng): váy yếm hồng ngoài áo thun trắng tay ngắn: yếm ngực có túi trái tim, hai quai có khuy,
    váy xoè tới trên gối, viền ren trắng ở gấu; lưng hai quai chéo và nơ buộc. Che quần."""
    yy = np.mgrid[0:395, 0:350][0]
    than_ao, quanh_co, giua, y_co = than_ao_thuong(huong, than, nhan, {"xuong": 296, "len": 296, "trai": 294})
    if huong in ("xuong", "len"):
        vay = da_giac([(giua - 46, 284), (giua + 46, 284), (giua + 58, 318), (giua + 66, 348), (giua - 66, 348), (giua - 58, 318)])
        if huong == "xuong":
            yem = da_giac([(giua - 25, 248), (giua + 25, 248), (giua + 27, 288), (giua - 27, 288)])
            quai = net_day([(giua - 22, 251), (giua - 23, 221)], 8) | net_day([(giua + 22, 251), (giua + 23, 221)], 8)
            khuy = [(giua - 22, 253), (giua + 22, 253)]
        else:
            yem = np.zeros_like(than)
            quai = net_day([(giua - 23, 221), (giua + 20, 286)], 8) | net_day([(giua + 23, 221), (giua - 20, 286)], 8)
            quai |= elip(giua - 11, 287, 11, 7) | elip(giua + 11, 287, 11, 7)
            khuy = []
    else:
        vay = da_giac([(129, 284), (217, 284), (226, 318), (236, 348), (116, 348), (121, 318)])
        yem = da_giac([(130, 248), (146, 248), (146, 288), (129, 288)])
        quai = net_day([(141, 250), (166, 221)], 8)
        khuy = [(142, 253)]
    vay_all = vay | yem | quai
    img = nhuom_phang(anh_than, than_ao | quanh_co, TRANG_AO)
    img[quanh_co, :3] = XAM_GAU
    img = chong(img, phu_vai(anh_than, vay_all, HONG_VAY, nhan))
    img[quai & ~vay & ~yem, :3] = HONG_VAY_TOI
    ao = than_ao | quanh_co | vay_all
    img[~ao] = 0

    def hoa_than(ht: HoaTiet) -> None:
        ht.to(ht.bien(ht.vung(quanh_co), ht.vung(than_ao)), MAU_VIEN)
        vien_vung(ht, vay_all)
        if yem.any():
            vien_vung(ht, yem)
        vien_vung(ht, quai & ~yem)
        v = ht.vung(vay)
        ht.to(np.roll(ht.day(v), -int(round(1.3 * ht.c)), 0) & v, HONG_VAY_SANG)  # viền ren
        for x, y in khuy:
            ht.to(ht.duong(ht.o(x, y), ht.o(x, y)), NUT_AO)
        if huong == "xuong":
            cx, cy = ht.o(giua, 268)
            ht.to(ht.hinh(cx, cy, ["X.X", "XXX", ".X."]), HONG_VAY_SANG)

    ra = {"than": (img, ao, hoa_than)}
    ra.update(tay_ao(tay, TRANG_AO, XAM_GAU, False))
    return ra


def ve_no_co(huong: str, giua: float, y_co: int) -> np.ndarray:
    """Nơ cổ đỏ (RGBA khung gốc, vẽ mịn): hướng xuống hai cánh tam giác bo và nút giữa, nếp sáng; hướng nghiêng chỉ
    thấy một cánh và nút; hướng lên không thấy."""
    if huong == "len":
        return np.zeros((395, 350, 4), np.uint8)
    cx, cy, dx = (giua, y_co + 3, 1.0) if huong == "xuong" else (150, 236, 0.55)
    sang = tuple(min(255, int(c * 1.25)) for c in DO_NO)

    def ve(d, k):
        canh = [[(cx - 2, cy), (cx - 15 * dx, cy - 8), (cx - 15 * dx, cy + 8)],
                [(cx + 2, cy), (cx + 15 * dx, cy - 8), (cx + 15 * dx, cy + 8)]]
        for p in canh:
            q = [(x * k, y * k) for x, y in p]
            d.line(q + [q[0]], fill=MAU_VIEN + (255,), width=6 * k, joint="curve")
            d.polygon(q, fill=MAU_VIEN + (255,))
        for p in canh:
            d.polygon([(x * k, y * k) for x, y in p], fill=DO_NO + (255,))
            (x0, y0), (x1, y1) = p[0], p[1]
            d.line([x0 * k, (y0 - 1) * k, (x0 + 0.6 * (x1 - x0)) * k, (y0 - 1 + 0.6 * (y1 - y0)) * k], fill=sang + (255,), width=2 * k)
        d.ellipse([(cx - 6) * k, (cy - 6) * k, (cx + 6) * k, (cy + 6) * k], fill=MAU_VIEN + (255,))
        d.ellipse([(cx - 3.5) * k, (cy - 3.5) * k, (cx + 3.5) * k, (cy + 3.5) * k], fill=DO_NO + (255,))

    return ve_min(ve)


def ao_so_mi_trang(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Chị Hai (showroom xe): sơ mi trắng tay dài bỏ thùng, cổ bẻ, nơ cổ đỏ, nẹp khuy, măng sét, thắt lưng đen khoá bạc
    (thắt lưng là một phần của áo nên mặc với quần nào cũng không hở eo)."""
    yy = np.mgrid[0:395, 0:350][0]
    than_ao, quanh_co, giua, y_co = than_ao_thuong(huong, than, nhan, {"xuong": 301, "len": 301, "trai": 299})
    that_lung = than_ao & (yy >= {"xuong": 292, "len": 292, "trai": 290}[huong])
    co = co_be(huong, giua, y_co)
    img = nhuom_phang(anh_than, than_ao | quanh_co, TRANG_AO)
    img[quanh_co, :3] = TRANG_AO
    img = chong(img, phu_vai(anh_than, co, TRANG_AO))
    img[that_lung, :3] = DEN_THAT_LUNG
    no = ve_no_co(huong, giua, y_co)  # nơ cổ đỏ vẽ mịn (nét viền 3 px) đè lên cổ áo; nét họa tiết tránh chỗ nơ
    img = chong_mem(img, no)
    co_no = no[..., 3] > 0
    ao = than_ao | quanh_co | co | co_no
    img[~ao] = 0

    def hoa_than(ht: HoaTiet) -> None:
        ht.ruot = ht.ruot & ~ht.vung(co_no)
        ht.to(ht.bien(ht.vung(quanh_co), ht.vung(than_ao)), XAM_GAU)
        vien_vung(ht, co)
        if huong == "xuong":
            x, y0 = ht.o(giua, y_co + 8)
            y1 = ht.o(0, 291)[1]
            nep = (ht.xx == x) & (ht.yy > y0) & (ht.yy < y1) & ht.vung(than_ao)
            ht.to(nep, XAM_GAU)
            hang = np.round(np.arange(y0 + 2 * ht.c, y1 - ht.c, 3 * ht.c)).astype(int)
            ht.to(nep & np.isin(ht.yy, hang), (168, 162, 156))
            bx, by = ht.o(giua, 296)
            ht.to(ht.hinh(bx, by, ["XX", "XX"]), BAC_KHOA)
        vien_vung(ht, that_lung)

    ra = {"than": (img, ao, hoa_than)}
    ra.update(tay_ao(tay, TRANG_AO, XAM_GAU, True, XAM_GAU))
    return ra


def khan_ran(huong: str, than: np.ndarray, nhan: np.ndarray, giua: float):
    """Khăn rằn ca rô đen trắng (ô 1 ô map) quấn quanh cổ; hướng xuống thắt nút trước ngực, hai đuôi rủ xuống, hướng
    nghiêng một đuôi rủ trước ngực. Trả về ảnh, mặt nạ, hàm họa tiết (viền)."""
    yy, xx = np.mgrid[0:395, 0:350]
    m = than & (nhan == 3) & (yy >= 212) & (yy < 238) | (ndimage.binary_dilation(nhan == 1, structure=dia(6)) & (nhan == 3) & (yy > 205))
    if huong == "xuong":
        m |= elip(giua, 241, 9, 8) | da_giac([(giua - 11, 243), (giua - 2, 245), (giua - 7, 272), (giua - 17, 269)])
        m |= da_giac([(giua + 2, 245), (giua + 11, 243), (giua + 17, 268), (giua + 8, 272)])
    elif huong == "trai":
        m |= elip(150, 238, 8, 7) | da_giac([(144, 240), (154, 242), (152, 268), (142, 266)])
    o = O_MAP / (CAO_TREN_NEN / 385)  # px khung gốc của 1 ô map
    ca_ro = ((np.floor(xx / o) + np.floor(yy / o)) % 2) == 0
    img = np.zeros((395, 350, 4), np.uint8)
    img[..., :3] = np.where(ca_ro[..., None], np.array(DEN_KHAN, np.uint8), np.array(KEM_KHAN, np.uint8))
    img[..., 3] = 255
    img[~m] = 0
    return img, m, lambda ht: vien_vung(ht, m)


def ao_tap_trang(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Ông Tư (tập dưỡng sinh): áo tập trắng lụa tay dài rộng, cổ đứng, khuy tàu (vạch ngang) trên nẹp giữa, gấu dài
    phủ hông."""
    than_ao, quanh_co, giua, y_co = than_ao_thuong(huong, than, nhan, {"xuong": 316, "len": 316, "trai": 312}, 10)
    img = nhuom_phang(anh_than, than_ao | quanh_co, TRANG_LUA)
    img[quanh_co, :3] = TRANG_LUA
    ao = than_ao | quanh_co
    img[~ao] = 0

    def hoa_than(ht: HoaTiet) -> None:
        than_v = ht.vung(than_ao)
        ht.to(ht.bien(ht.vung(quanh_co), than_v), XAM_GAU)
        bo_gau = ht.day(than_v)
        ht.to(bo_gau, XAM_GAU)
        if huong == "xuong":
            x, y0 = ht.o(giua, y_co)
            y1 = int(np.nonzero(bo_gau[:, x])[0].min()) if bo_gau[:, x].any() else ht.o(0, 316)[1]
            ht.to((ht.xx == x) & (ht.yy > y0) & (ht.yy < y1) & than_v, XAM_GAU)
            for y in np.round(np.arange(y0 + 2 * ht.c, y1 - 2 * ht.c, 3.5 * ht.c)).astype(int):
                ht.to(ht.duong((x - int(ht.c), y), (x + int(ht.c), y)), (150, 146, 140))

    ra = {"than": (img, ao, hoa_than)}
    ra.update(tay_ao(tay, TRANG_LUA, XAM_GAU, True, XAM_GAU))
    return ra


def ao_dong_phuc_xanh(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Bác tài xe khách: áo đồng phục xanh tay ngắn, cổ bẻ xanh nhạt, nẹp khuy trắng, hai túi ngực có nắp, cầu vai sau
    lưng."""
    than_ao, quanh_co, giua, y_co = than_ao_thuong(huong, than, nhan, {"xuong": 306, "len": 306, "trai": 304})
    co = co_be(huong, giua, y_co)
    tui, nap = [], []
    if huong == "xuong":
        for s in (-1, 1):
            a, b = sorted((giua + s * 12, giua + s * 32))
            tui.append(hcn(a, 252, b, 272))
            nap.append(hcn(a - 1, 251, b + 1, 257))
    elif huong == "trai":
        tui.append(hcn(137, 252, 157, 270))
        nap.append(hcn(136, 251, 158, 256))
    img = nhuom_phang(anh_than, than_ao | quanh_co, XANH_DP)
    img[quanh_co, :3] = XANH_DP_SANG
    img = chong(img, phu_vai(anh_than, co, XANH_DP_SANG))
    for n in nap:
        img[n & than_ao, :3] = XANH_DP_TOI
    ao = than_ao | quanh_co | co
    img[~ao] = 0

    def hoa_than(ht: HoaTiet) -> None:
        than_v = ht.vung(than_ao)
        ht.to(ht.bien(ht.vung(quanh_co), than_v), MAU_VIEN)
        vien_vung(ht, co)
        bo_gau = ht.day(than_v)
        ht.to(bo_gau, XANH_DP_TOI)
        if huong == "xuong":
            x, y0 = ht.o(giua, y_co + 10)
            y1 = int(np.nonzero(bo_gau[:, x])[0].min()) if bo_gau[:, x].any() else ht.o(0, 306)[1]
            nep = (ht.xx == x) & (ht.yy > y0) & (ht.yy < y1) & than_v
            ht.to(nep, XANH_DP_TOI)
            hang = np.round(np.arange(y0 + 2 * ht.c, y1 - ht.c, 3 * ht.c)).astype(int)
            ht.to(nep & np.isin(ht.yy, hang), NUT_AO)
        elif huong == "len":
            ht.to(than_v & (ht.yy == ht.o(0, 242)[1]), XANH_DP_TOI)
        for t, n in zip(tui, nap):
            vien_vung(ht, t & than_ao)
            vien_vung(ht, n & than_ao)

    ra = {"than": (img, ao, hoa_than)}
    ra.update(tay_ao(tay, XANH_DP, XANH_DP_TOI, False))
    return ra


def giay(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict,
         mau_de=None) -> dict:
    """Giày kín đen trên bàn chân (từ cổ chân xuống): sáng tối theo bàn chân trần, vệt sáng mũi giày; `mau_de`: đế màu
    (giày vải đế kem), không có là đế cùng màu viền."""
    yy = np.mgrid[0:395, 0:350][0]
    ra = {}
    for ten, (src, cm, k) in chan.items():
        g = cm & (yy >= 354)
        img = nhuom_phang(src, g, DEN_GIAY)

        def hoa(ht: HoaTiet, g=g, cm=cm, k=k) -> None:
            v = ht.vung(g)
            ht.to(ht.bien(v, ht.vung(cm & ~g)), MAU_VIEN, k)
            ht.to(np.roll(ht.day(v), -int(round(0.9 * ht.c)), 0) & v, mau_de or MAU_VIEN, k)
            ys, xs = np.nonzero(v)
            x0 = xs.min()
            ht.to(v & (ht.yy == ys.min() + int(round(1.8 * ht.c))) & (ht.xx > x0 + 1.4 * ht.c) & (ht.xx < x0 + 3.4 * ht.c), DEN_GIAY_SANG, k)

        ra[ten] = (lam_toi(img, k), g, hoa)
    return ra


def mau_toc(src: np.ndarray, m: np.ndarray) -> tuple[tuple, tuple, tuple]:
    """Ba tông tóc (tối, giữa, sáng) lấy từ chính mảng tóc gốc: trung vị các px theo bách phân vị độ sáng."""
    rgb = src[..., :3].astype(np.float32)
    lum = rgb @ LUM
    v = m & (lum > 70)  # bỏ nét viền
    lo, mid, hi = np.percentile(lum[v], [15, 50, 92])
    chon = lambda a, b: tuple(int(c) for c in np.median(rgb[v & (lum >= a) & (lum <= b)], 0))
    return chon(lo - 6, lo + 6), chon(mid - 6, mid + 6), chon(hi - 8, hi + 8)


def bo_day_buoc(src: np.ndarray, m: np.ndarray) -> np.ndarray:
    """Mặt nạ dây buộc tóc đỏ của tóc nữ (trên đỉnh đầu), nới 2 px."""
    f = src[..., :3].astype(np.int32)
    yy = np.mgrid[0:395, 0:350][0]
    do = m & (f[..., 0] > 150) & (f[..., 1] < 90) & (f[..., 2] < 90) & (yy < 80)
    return ndimage.binary_dilation(do, iterations=2) & m


BUI = {"trai": (262, 168, 25, 23), "len": (177, 176, 33, 27)}  # búi tóc (khung tóc nữ): tâm, bán trục; hướng xuống khuất
NO_TOC = {"xuong": (181, 31, 1.0), "trai": (243, 44, 0.62), "len": (183, 35, 1.0)}  # nơ: tâm, độ dẹt ngang


def toc_bui(huong: str, src: np.ndarray, m: np.ndarray, bac: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """Tóc búi (cô Mai; bạc: bà Sáu) từ tóc đuôi ngựa: dây buộc đỏ thành tóc, hướng nghiêng cắt đuôi tóc thò ra sau
    gáy (mép cắt kẻ nét viền), búi tròn sau gáy có vài sợi xoắn và trâm vàng (hướng nghiêng, lên; hướng xuống búi khuất
    sau đầu). Bạc: nhuộm 3 tông bạc như tóc Ông Ba, trâm giữ màu vàng."""
    img, m = src.copy(), m.copy()
    toi, giua, sang = mau_toc(src, m)
    day = bo_day_buoc(src, m)
    img[day, :3] = giua
    lap_vung(img, day, vong_lap=30)
    if huong == "trai":
        (cx, cy), rx, ry = SO["trai"]
        cy -= LECH_NU["trai"][1]
        giu = elip(cx, cy, rx * 1.14, ry * 1.32) | (np.mgrid[0:395, 0:350][1] < cx)
        moi = m & giu
        moi = ndimage.binary_opening(moi, iterations=2) | (moi & ~ndimage.binary_dilation(m & ~giu, iterations=12))
        img[vien_ngoai(moi, 5) & ~vien_ngoai(m, 5), :3] = MAU_VIEN
        m = moi
    if huong in BUI:
        bx, by, rx, ry = BUI[huong]

        def ve(d, k):
            d.ellipse([(bx - rx - 4) * k, (by - ry - 4) * k, (bx + rx + 4) * k, (by + ry + 4) * k], fill=MAU_VIEN + (255,))
            d.ellipse([(bx - rx) * k, (by - ry) * k, (bx + rx) * k, (by + ry) * k], fill=toi + (255,))
            d.ellipse([(bx - rx) * k, (by - ry) * k, (bx + rx * 0.7) * k, (by + ry * 0.6) * k], fill=giua + (255,))
            d.arc([(bx - rx * 0.8) * k, (by - ry * 0.8) * k, (bx + rx * 0.5) * k, (by + ry * 0.3) * k], 190, 280, fill=sang + (255,), width=4 * k)
            for s in (0.55, 0.85):  # sợi xoắn
                d.arc([(bx - rx * s) * k, (by - ry * s) * k, (bx + rx * s) * k, (by + ry * s) * k], 20, 150, fill=toi + (255,), width=3 * k)

        lop = ve_min(ve)
        img = chong_mem(np.where(m[..., None], img, 0).astype(np.uint8), lop)
        m = m | (lop[..., 3] > 0)
    if bac:
        img = nhuom_bac(img, m)
    if huong in BUI:
        bx, by, rx, ry = BUI[huong]
        a, b = (bx - rx - 12, by + ry * 0.55), (bx + rx + 10, by - ry * 0.75)

        def ve_tram(d, k):
            d.line([a[0] * k, a[1] * k, b[0] * k, b[1] * k], fill=MAU_VIEN + (255,), width=9 * k)
            d.ellipse([(b[0] - 7) * k, (b[1] - 7) * k, (b[0] + 7) * k, (b[1] + 7) * k], fill=MAU_VIEN + (255,))
            d.line([a[0] * k, a[1] * k, b[0] * k, b[1] * k], fill=VANG + (255,), width=4 * k)
            d.ellipse([(b[0] - 4) * k, (b[1] - 4) * k, (b[0] + 4) * k, (b[1] + 4) * k], fill=VANG + (255,))

        lop = ve_min(ve_tram)
        img = chong_mem(np.where(m[..., None], img, 0).astype(np.uint8), lop)
        m = m | (lop[..., 3] > 0)
    img[~m] = 0
    return img, m


def toc_no_hong(huong: str, src: np.ndarray, m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Tóc kẹp nơ (bé Na): tóc đuôi ngựa, chỗ dây buộc gắn nơ hồng to hai cánh có nút giữa và hai đuôi ruy băng
    (hướng nghiêng nơ dẹt ngang vì nhìn chéo)."""
    img = src.copy()
    day = bo_day_buoc(src, m)
    img[day, :3] = HONG_VAY
    cx, cy, dx = NO_TOC[huong]

    def ve(d, k):
        def x(v):
            return (cx + (v - cx) * dx) * k

        canh = [[(cx - 3, cy - 2), (cx - 26, cy - 15), (cx - 31, cy + 2), (cx - 24, cy + 14), (cx - 3, cy + 4)],
                [(cx + 3, cy - 2), (cx + 26, cy - 15), (cx + 31, cy + 2), (cx + 24, cy + 14), (cx + 3, cy + 4)]]
        duoi = [[(cx - 4, cy + 4), (cx - 14, cy + 24), (cx - 6, cy + 26), (cx + 1, cy + 6)],
                [(cx + 4, cy + 4), (cx + 14, cy + 24), (cx + 6, cy + 26), (cx - 1, cy + 6)]]
        for nhom, mau in ((duoi, HONG_VAY_TOI), (canh, HONG_VAY)):
            for p in nhom:  # nét viền: đường khép kín dày 9 px tâm trên mép (ra ngoài 4,5 px), rồi tô kín
                q = [(x(a), b * k) for a, b in p]
                d.line(q + [q[0]], fill=MAU_VIEN + (255,), width=9 * k, joint="curve")
                d.polygon(q, fill=MAU_VIEN + (255,))
            for p in nhom:
                d.polygon([(x(a), b * k) for a, b in p], fill=mau + (255,))
        for s in (-1, 1):  # nếp sáng trên cánh
            d.line([x(cx + s * 9), (cy - 3) * k, x(cx + s * 21), (cy - 9) * k], fill=HONG_VAY_SANG + (255,), width=3 * k)
        r = 7
        d.ellipse([x(cx - r - 3), (cy - r - 3) * k, x(cx + r + 3), (cy + r + 3) * k], fill=MAU_VIEN + (255,))
        d.ellipse([x(cx - r), (cy - r) * k, x(cx + r), (cy + r) * k], fill=HONG_VAY + (255,))

    lop = ve_min(ve)
    img = chong_mem(np.where(m[..., None], img, 0).astype(np.uint8), lop)
    m = m | (lop[..., 3] > 0)
    img[~m] = 0
    return img, m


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
    """Cắt tấm nón theo lưới 3 cột (2 hàng nón thường, 1 hàng khăn). Nón lá bỏ quai; khăn vòng lấp lỗ giữa; mũ lưỡi
    trai lấp lỗ sau mũ (khe quai cài) bằng màu tóc tối, vì qua khe chỉ thấy tóc."""
    ra = []
    for i, s in enumerate(extract_sprites(Image.open(sheet), cols=3, rows=so_hang)):
        a = np.array(s)
        a[..., :3] = nang_vung_toi(a[..., :3]).round().astype(np.uint8)
        if sheet.name == "sheet-non.webp" and i < 3:  # nón lá: bỏ quai và hạt khoá quai, chỉ giữ mảng lá lớn nhất + viền của nó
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
        elif sheet.name == "sheet-mu-luoi-trai.webp":
            co = a[..., 3] > 0
            lo = ndimage.binary_fill_holes(co) & ~co
            a[lo, :3] = TOC_QUA_KHE
            a[lo, 3] = 255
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

# id món vẽ bằng code (DO_VE, trừ tóc, mũ trùm vẽ riêng ở xu_ly) -> hàm trả về mảnh theo xương
HAM_DO_VE = {
    "ao-dai-do": ao_dai, "do-nguoi-nhen": do_nguoi_nhen, "ao-ba-ba-nau": ao_ba_ba, "quan-dai-den": quan_dai,
    "ao-thun-tap-de": ao_thun_tap_de, "ao-gile-cau": ao_gile_cau, "ao-dai-xanh-ngoc": partial(ao_dai, mau=XANH_NGOC),
    "vay-yem-hong": vay_yem_hong, "ao-so-mi-trang": ao_so_mi_trang, "ao-ba-ba-tim": partial(ao_ba_ba, mau=TIM_AO),
    "ao-ba-ba-khan-ran": partial(ao_ba_ba, mau=NAU_DO_AO, khan=True), "ao-tap-trang": ao_tap_trang,
    "ao-dong-phuc-xanh": ao_dong_phuc_xanh, "quan-tay-xam": partial(quan_dai, mau=XAM_QUAN, ly=XAM_QUAN_LY),
    "quan-tap-trang": partial(quan_dai, mau=TRANG_QUAN_TAP), "giay-da-den": giay, "giay-vai-den": partial(giay, mau_de=KEM_DE),
}
TOC_VE = {"toc-bui": toc_bui, "toc-bui-bac": partial(toc_bui, bac=True), "toc-no-hong": toc_no_hong}  # từ tóc đuôi ngựa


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
        for id_, ham in HAM_DO_VE.items():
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
        nu = np.array(Image.open(VAO / f"nu-{huong}.png").convert("RGBA"))
        toc_nu = mat_na_toc(nu, TOC_Y_MAX["nu"]) & ~long_may(nu, huong)
        for id_, ham in TOC_VE.items():
            manh = xuat(f"do/toc/{id_}-{huong}-dau.png", *ham(huong, nu, toc_nu), LECH_NU[huong])
            do["toc"][id_] = {"dau": manh, "che": DO_VE[id_][2], "anNen": DO_VE[id_][3]}
        # nón: đặt theo khung đầu gốc (có tóc), thẳng từ sheet nón độ phân giải cao; tóc chỉ hiện dưới mép vành
        ys, xs = np.nonzero(dau)
        rong_dau = xs.max() - xs.min()
        for id_, (_, sheet, o_sheet, he_so, day, *doi) in NON.items():
            rong = rong_dau * (he_so[huong] if isinstance(he_so, dict) else he_so)
            giua_x = (xs.min() + xs.max()) / 2 + (doi[0][huong] if doi else 0)
            a, _ = lam_manh(dat_non(ds_non[sheet][o_sheet[huong]], rong, day[huong], giua_x), None)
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
    anh_npc(rig)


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


def anh_npc(rig: dict) -> None:
    """npc/xem/npc-trang-phuc.png: mọi NPC trong npc/du-lieu.json mặc bộ `tp` của mình, mỗi NPC một ô: tên, vai, 4 hướng
    đúng cỡ trong game (S_GAME px mỗi ô map) và hướng xuống, trái phóng to (1 px ảnh mảnh = 1 px); 2 NPC một hàng."""
    npc = json.loads((NPC / "du-lieu.json").read_text(encoding="utf-8"))
    k = S_GAME / O_MAP * rig["tiLeAnh"]
    f, f_nho = font_chuan(18), font_chuan(14)
    o = [(v["ten"], v.get("vai", ""), [ghep(rig, v["tp"], hg) for hg, _ in HUONG_CHUAN]) for v in npc.values()]
    hop = np.array([a.getchannel("A").getbbox() for *_, hang in o for a in hang])
    cat = (int(hop[:, 0].min()) - 8, int(hop[:, 1].min()) - 8, int(hop[:, 2].max()) + 8, int(hop[:, 3].max()) + 8)
    nho = [[thu(a, k) for a in hang] for *_, hang in o]
    to = [[hang[0].crop(cat), hang[1].crop(cat)] for *_, hang in o]
    cw, ch = nho[0][0].size
    tw, th = to[0][0].size
    nhan_w, le = 190, 24
    o_w = nhan_w + cw * len(HUONG_CHUAN) + 2 * tw + le
    o_h = max(ch, th) + 8
    so_cot = 2
    so_hang = -(-len(o) // so_cot)
    cv = Image.new("RGBA", (le + so_cot * o_w, le + 40 + so_hang * o_h + le), NEN_CHUAN)
    d = ImageDraw.Draw(cv)
    d.text((le, le), f"NPC mặc bộ tp (npc/du-lieu.json): 4 hướng cỡ trong game ({S_GAME} px mỗi ô map), xuống và trái "
                     "phóng to (1 px ảnh mảnh = 1 px)", font=f, fill=CHU_CHUAN)
    for i, (ten, vai, _) in enumerate(o):
        x0, y0 = le + (i % so_cot) * o_w, le + 40 + (i // so_cot) * o_h
        d.text((x0, y0 + o_h // 2 - 22), ten, font=f, fill=CHU_CHUAN)
        d.text((x0, y0 + o_h // 2 + 2), vai, font=f_nho, fill=CHU_CHUAN)
        for j, anh in enumerate(nho[i]):
            cv.alpha_composite(anh, (x0 + nhan_w + j * cw, y0 + o_h - ch - 8))
        for j, anh in enumerate(to[i]):
            cv.alpha_composite(anh, (x0 + nhan_w + cw * len(HUONG_CHUAN) + j * tw, y0))
    ra = NPC / "xem" / "npc-trang-phuc.png"
    ra.parent.mkdir(exist_ok=True)
    cv.save(ra)
    print(f"-> {ra.relative_to(NPC.parent)} {cv.size}")


if __name__ == "__main__":
    xu_ly()
