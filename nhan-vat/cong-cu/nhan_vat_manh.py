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
from duong_dan import NHAN_VAT, NPC, SINH_VAT, VAT_PHAM  # noqa: E402
from nhan_vat_4_huong import CAO_TREN_NEN, nang_vung_toi  # noqa: E402
from xu_ly_sprite import extract_sprites  # noqa: E402

VAO = NHAN_VAT / "nguon/goc"
RA = NHAN_VAT / "anh"
O_MAP = 1672 / 960  # px thế giới mỗi ô map (lưới cảnh 960x540): cỡ hình họa tiết, khoảng cách khuy đo bằng ô map
HUONG = ("xuong", "xuong-trai", "trai", "len-trai", "len")
CAT_CO = 213  # y: trên đường này là đầu
NEO = (175, 395)  # neo chân trong khung gốc 350x395
LE_X, LE_TREN = 60, 110  # nới khung khi xử lý để nón, tóc, tay giơ cao không bị cắt
CHIA_CHAN = {"xuong": 175, "xuong-trai": 171, "trai": 170, "len-trai": 178, "len": 175}
VIEN_CHUNG = 4  # px: viền chung giữa 2 mảnh, mảnh nào cũng giữ

MAT_HOP = {  # hộp chứa mắt, má, miệng gốc (khung gốc)
    "xuong": [(122, 148, 149, 186), (203, 148, 229, 186), (112, 182, 138, 197), (212, 182, 238, 197), (157, 185, 192, 201)],
    "xuong-trai": [(95, 154, 118, 190), (171, 160, 197, 197), (89, 183, 108, 199), (185, 193, 208, 208), (127, 195, 160, 209)],
    "trai": [(121, 144, 146, 184)],
}
MIENG_NGHIENG = (114, 190)  # hướng nghiêng không có miệng gốc; vẽ mới ở đây

MAU_MAT = (92, 50, 34)
MAU_MIENG = (118, 56, 32)
MAU_LUOI = (226, 120, 104)
MAU_SANG = (255, 250, 240)
MAU_QUAN_LOT = (226, 218, 206)

SO = {"xuong": ((175, 128), 86, 84), "xuong-trai": ((177, 127), 84, 84), "trai": ((180, 126), 80, 82),
      "len-trai": ((177, 127), 85, 84), "len": ((175, 128), 88, 84)}  # sọ: tâm, bán trục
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
    # đồ bán: mũ rơm, nón bảo hiểm nửa đầu (để sau đi xe máy)
    "mu-rom": ("Mũ rơm", "sheet-mu-rom-bao-hiem.webp", {"xuong": 0, "trai": 1, "len": 2},
               {"xuong": 1.16, "trai": 1.16, "len": 1.16}, {"xuong": 124, "trai": 120, "len": 128}, {"xuong": 0, "trai": -8, "len": 0}),
    "non-bao-hiem": ("Nón bảo hiểm", "sheet-mu-rom-bao-hiem.webp", {"xuong": 3, "trai": 4, "len": 5},
                     {"xuong": 0.98, "trai": 1.06, "len": 1.0}, {"xuong": 140, "trai": 138, "len": 150}, {"xuong": 0, "trai": -10, "len": 0}),
    # đồ riêng NPC Đồi Thông: mũ len (anh Kiệt), nón rộng vành (cô Hoa), mũ cao bồi (chú Ba), mũ kiểm lâm (bác Lâm)
    "mu-len": ("Mũ len", "sheet-mu-len-rong-vanh.webp", {"xuong": 0, "trai": 1, "len": 2},
               {"xuong": 0.86, "trai": 0.86, "len": 0.86}, {"xuong": 132, "trai": 128, "len": 142}, {"xuong": 0, "trai": 4, "len": 0}),
    "non-rong-vanh": ("Nón rộng vành", "sheet-mu-len-rong-vanh.webp", {"xuong": 3, "trai": 4, "len": 5},
                      {"xuong": 1.42, "trai": 1.42, "len": 1.42}, {"xuong": 126, "trai": 122, "len": 130}),
    "mu-cao-boi": ("Mũ cao bồi", "sheet-mu-cao-boi-kiem-lam.webp", {"xuong": 0, "trai": 1, "len": 2},
                   {"xuong": 1.3, "trai": 1.3, "len": 1.3}, {"xuong": 122, "trai": 118, "len": 126}),
    "mu-kiem-lam": ("Mũ kiểm lâm", "sheet-mu-cao-boi-kiem-lam.webp", {"xuong": 3, "trai": 4, "len": 5},
                    {"xuong": 1.18, "trai": 1.18, "len": 1.18}, {"xuong": 126, "trai": 122, "len": 128}),
    # đồ lễ Ông Ba bán theo dịp (vat-pham/du-lieu.json `le`): nón ông sao (Trung Thu), nón giấy năm mới (Tết Dương Lịch),
    # khăn rằn quấn đầu (Đoan Ngọ); sheet GPT Image 2 theo sheet-mu-rom-bao-hiem.webp, sheet-khan-dong.webp
    "non-ong-sao": ("Nón ông sao", "sheet-non-le.webp", {"xuong": 0, "trai": 1, "len": 2},
                    {"xuong": 0.98, "trai": 0.86, "len": 0.98}, {"xuong": 140, "trai": 138, "len": 142}, {"xuong": 0, "trai": -2, "len": 0}),
    "non-nam-moi": ("Nón giấy năm mới", "sheet-non-le.webp", {"xuong": 3, "trai": 4, "len": 5},
                    {"xuong": 0.64, "trai": 0.68, "len": 0.64}, {"xuong": 128, "trai": 126, "len": 130}, {"xuong": 0, "trai": -6, "len": 0}),
    "khan-ran-doan-ngo": ("Khăn rằn quấn đầu", "sheet-khan-ran-dau.webp", {"xuong": 0, "trai": 1, "len": 2},
                          {"xuong": 1.04, "trai": 0.94, "len": 1.02}, {"xuong": 142, "trai": 140, "len": 144}, {"xuong": 4, "trai": -2, "len": -4}),
    # đồ riêng NPC động (Công an xã, Thầy Lộc)
    "mu-cong-an": ("Mũ công an xã", "sheet-mu-cong-an-bao-ho.webp", {"xuong": 0, "trai": 1, "len": 2},
                   {"xuong": 1.01, "trai": 1.07, "len": 1.01}, {"xuong": 128, "trai": 124, "len": 132}, {"xuong": 0, "trai": 2, "len": 0}),
    "mu-bao-ho": ("Mũ bảo hộ", "sheet-mu-cong-an-bao-ho.webp", {"xuong": 3, "trai": 4, "len": 5},
                  {"xuong": 1.08, "trai": 1.14, "len": 1.08}, {"xuong": 130, "trai": 126, "len": 134}, {"xuong": 0, "trai": -4, "len": 0}),
}
SO_HANG_SHEET_NON = {"sheet-non.webp": 2, "sheet-khan-dong.webp": 1, "sheet-mu-luoi-trai.webp": 2,  # 3 cột (xuống, trái,
                     "sheet-mu-rom-bao-hiem.webp": 2, "sheet-mu-len-rong-vanh.webp": 2, "sheet-mu-cao-boi-kiem-lam.webp": 2,  # lên)
                     "sheet-non-le.webp": 2, "sheet-khan-ran-dau.webp": 1, "sheet-mu-cong-an-bao-ho.webp": 2}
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
        if ys.min() >= 325:
            hat[m] = 5 if xs.mean() < CHIA_CHAN[huong] else 6
        elif ys.max() <= 320 and ys.min() >= 215 and xs.max() - xs.min() < 70 and m.sum() > 1000:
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

def ve_lai_than_cheo(anh: np.ndarray, than: np.ndarray, tay: np.ndarray, huong: str) -> np.ndarray:
    """Hướng chéo (xuong-trai, len-trai): dựng lại sườn áo và quần nằm dưới cánh tay gần (tránh bị khoét rỗng khi xoay tay)."""
    lop = phan_lop(anh)
    trang = anh[than & lop["trang"], :3].astype(np.float32)
    ao = np.median(trang, 0) * 0.95
    quan = np.median(anh[than & lop["xanh"], :3].astype(np.float32), 0)
    vien = np.median(anh[than & lop["toi"], :3].astype(np.float32), 0)
    ra = than.copy()
    if huong == "xuong-trai":
        suon = np.interp(np.arange(anh.shape[0]), [218, 230, 250, 275, 295, 320], [214, 218, 222, 226, 228, 230])
        for y in range(218, 321):
            if not than[y].any():
                continue
            x_min = np.nonzero(than[y])[0].min()
            x_max_suon = int(suon[y])
            for x in range(x_min, x_max_suon + 1):
                if ra[y, x]:
                    continue
                ra[y, x] = True
                anh[y, x, :3] = (vien if x > x_max_suon - 3 else (ao if y < 292 else quan)).round().astype(np.uint8)
                anh[y, x, 3] = 255
    elif huong == "len-trai":
        suon = np.interp(np.arange(anh.shape[0]), [218, 230, 250, 275, 295, 320], [132, 126, 122, 118, 116, 114])
        for y in range(218, 321):
            if not than[y].any():
                continue
            x_max = np.nonzero(than[y])[0].max()
            x_min_suon = int(suon[y])
            for x in range(x_min_suon, x_max + 1):
                if ra[y, x]:
                    continue
                ra[y, x] = True
                anh[y, x, :3] = (vien if x < x_min_suon + 3 else (ao if y < 292 else quan)).round().astype(np.uint8)
                anh[y, x, 3] = 255
    return ra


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
    co_hai_mat = huong in ("xuong", "xuong-trai")
    so_mat = [0, 1] if co_hai_mat else [0]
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

    for i in ((2, 3) if co_hai_mat else ()):  # má gốc, trừ phần lấn vào vùng mắt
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
    if co_hai_mat and kieu in ("binh-thuong", "chop-mat"):
        dan(vung[4])
    mx, my = tam[4] if co_hai_mat else MIENG_NGHIENG
    rm = 12 if huong == "xuong" else (10 if huong == "xuong-trai" else 7)
    rx = 12 if huong == "xuong" else 10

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
            r = 6 if huong == "xuong" else (5 if huong == "xuong-trai" else 4)
            d.ellipse(h(mx - r, my - 4, mx + r, my + 10), fill=MAU_MIENG)

    return chong_mem(lop, ve_min(ve))


# ---------- tóc ----------

def mat_na_toc(a: np.ndarray, y_max: int, loang: int = 9, dia_r: int = 4) -> np.ndarray:
    """Tóc = mảng tối dày (mở hình thái bỏ nét viền mảnh) rồi loang lại trong vùng tối để lấy ngọn
    tóc. Dây buộc tóc đỏ tính là tóc."""
    lop = phan_lop(a)
    yy = np.mgrid[0:a.shape[0], 0:a.shape[1]][0]
    rgb = a[..., :3].astype(np.int32)
    day_buoc = (a[..., 3] > 0) & (rgb[..., 0] > 150) & (rgb[..., 1] < 90) & (rgb[..., 2] < 90) & (yy < 110)
    toi = (lop["toi"] | day_buoc) & (yy < y_max)
    loi = ndimage.binary_opening(toi, structure=dia(dia_r))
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
    # đồ bán cho người chơi (vat-pham/du-lieu.json mục do có giá; cô Mai bán, vài món Ông Ba bán)
    "ao-thun-ca": ("Áo thun in cá", "ao", [], []),
    "ao-phong-tet": ("Áo phông Tết", "ao", [], []),
    "ao-so-mi-caro": ("Sơ mi ca rô", "ao", [], []),
    "ao-khoac-gio": ("Áo khoác gió", "ao", [], []),
    "vay-hoa": ("Váy hoa", "ao", ["quan"], []),
    "quan-jean": ("Quần jean", "quan", [], []),
    "quan-short-kaki": ("Short kaki túi hộp", "quan", [], []),
    "dep-to-ong": ("Dép tổ ong", "dep", [], []),
    "giay-the-thao": ("Giày thể thao", "dep", [], []),
    "toc-xoan": ("Tóc xoăn", "toc", [], []),
    "toc-mai-bang": ("Tóc mái bằng", "toc", [], []),
    "khan-ran-co": ("Khăn rằn quàng cổ", "non", [], []),  # rig chưa có ô phụ kiện: khăn đeo ở ô nón, vẽ trên xương thân
    "ao-dai-tet": ("Áo dài Tết", "ao", ["quan"], ["than"]),  # đồ lễ: Ông Ba bán dịp Tết
    # đồ riêng 6 NPC Đồi Thông (phatHanh false)
    "ao-khoac-da-ngoai": ("Áo khoác dã ngoại", "ao", [], []),  # anh Kiệt
    "ao-len-tap-de": ("Áo len tạp dề", "ao", [], []),  # cô Hoa
    "ao-so-mi-bo": ("Sơ mi bò", "ao", [], []),  # chú Ba
    "ao-kiem-lam": ("Đồng phục kiểm lâm", "ao", [], []),  # bác Lâm
    "quan-kiem-lam": ("Quần kiểm lâm", "quan", [], []),  # bác Lâm
    "ao-khoac-hong-may-anh": ("Áo khoác hồng máy ảnh", "ao", [], []),  # chị Thảo
    "ao-khoac-da-nau": ("Áo khoác da nâu", "ao", [], []),  # bác tài xe khách Đồi
    # đồ riêng NPC động (không bán: vat-pham/du-lieu.json mục do có phatHanh false)
    "dau-troc": ("Đầu trọc", "toc", [], []),  # Anh Lê Phú
    "ao-ba-lo-den-xich": ("Ba lỗ đen dây chuyền", "ao", [], []),  # Anh Lê Phú
    "ao-so-mi-hoa-do": ("Sơ mi hoa đỏ", "ao", [], []),  # Bác Huấn
    "ao-so-mi-hoa-vang": ("Sơ mi hoa vàng", "ao", [], []),  # Anh Lâm Dẻ
    "ao-binh-chich": ("Áo đeo bình ắc quy", "ao", [], []),  # Tư Chích
    "ao-thun-xam": ("Áo thun xám", "ao", [], []),  # Thầy Lộc
    "ao-cong-an": ("Áo công an xã", "ao", [], []),  # Công an xã
    "quan-cong-an": ("Quần công an xã", "quan", [], []),  # Công an xã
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


MAI_TA = {  # áo dài Tết: hoa mai (tâm, bán kính cánh) và cành trên tà trước theo hướng (hướng lên: tà sau), khung gốc
    "xuong": ([(146, 338, 7.5), (164, 354, 5.5), (156, 322, 4.5)], [(134, 364), (146, 346), (158, 332), (170, 318)]),
    "len": ([(204, 338, 7.5), (186, 354, 5.5), (194, 322, 4.5)], [(216, 364), (204, 346), (192, 332), (180, 318)]),
    "trai": ([(140, 342, 6.5), (152, 326, 4.5)], [(130, 360), (140, 346), (150, 332), (158, 318)]),
}


def cat_lop(lop: np.ndarray, m: np.ndarray) -> np.ndarray:
    """Lớp RGBA mềm chỉ giữ trong mặt nạ m (hình in không tràn ra ngoài mảnh vải)."""
    ra = lop.copy()
    ra[~m] = 0
    return ra


def ao_dai(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict,
           mau=DO_AO_DAI, mai: bool = False) -> dict:
    """Áo dài (mặc định đỏ): thân áo tới eo, tay áo dài tới cổ tay, tà trước/sau rủ tới mắt cá, quần lụa trắng lộ ở xẻ tà.
    Hướng nghiêng: tà sau nằm sau chân nên ra xương riêng 'thanSau'. Dáng và sáng tối tô thẳng lên mảnh; ranh vải, viền
    tà, viền kim tuyến (nẹp chéo, cổ, gấu tà, cổ tay áo) và hoa văn vẽ sau bằng HoaTiet.
    `mai`: áo dài Tết, in cành mai vàng trên tà (thay chữ thập kim tuyến) và một bông trước ngực (vẽ mịn, ve_hoa_mai)."""
    yy = np.mgrid[0:395, 0:350][0]
    lua = than & (nhan == 2) & (yy >= 290)  # quần lụa chỉ lộ dưới eo (chỗ xẻ tà); trên eo là thân áo
    img = nhuom_phang(anh_than, than, np.where(lua[..., None], np.array(TRANG_LUA, np.float32), np.array(mau, np.float32)), nhan)
    co = than & (nhan == 3) & (yy < 240)  # vùng cổ (cổ đứng của áo dài)
    m = than.copy()
    ra = {}
    mai_lop = np.zeros_like(img)
    if huong in ("xuong", "len"):
        ta, mta = ve_ta((286, 131, 219), (372, 122, 228), mau)
        hoa = [(150, 345), (200, 352), (175, 325)]
        img, m = chong(img, ta), m | mta
        lua_lo = lua & ~mta
        if mai:
            mai_lop = cat_lop(ve_hoa_mai(*MAI_TA[huong]), mta)
            if huong == "xuong":
                mai_lop = chong_mem(mai_lop, cat_lop(ve_hoa_mai([(198, 254, 5.5)]), than & (nhan == 1)))
    else:  # tà trước đè lên chân; tà sau nằm sau chân, phần ngang hông phủ lên thân để chỉ lộ quần ở chỗ xẻ tà
        ta, mta = ve_ta((286, 131, 175), (372, 112, 166), mau)
        hoa = [(140, 348)]
        sau, msau = ve_ta((286, 196, 229), (374, 204, 250), mau)
        hoa_sau = [(229, 350)]
        if mai:
            mai_lop = cat_lop(ve_hoa_mai(*MAI_TA[huong]), mta)
            sau_lop = cat_lop(ve_hoa_mai([(224, 344, 5.5)]), msau)
            sau, hoa_sau = chong_mem(sau, sau_lop), []
        hong = msau & than
        img[hong] = sau[hong]
        img, m = chong(img, ta), m | mta
        lua_lo = lua & ~mta & ~hong
        ra["thanSau"] = (sau, msau, lambda ht: hoa_ta(ht, msau, hoa_sau, 286))
    if mai:
        img, hoa = chong_mem(img, mai_lop), []

    def hoa_than(ht: HoaTiet) -> None:
        ht.ruot = ht.ruot & ~ht.vung(mai_lop[..., 3] > 0)  # nét họa tiết không đè lên hoa mai in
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

            def ve_ly(ht: HoaTiet, x_ly=x_ly, k=k) -> None:
                x, _ = ht.o(x_ly, 0)
                ht.to((ht.xx == x) & ht.ruot & (ht.yy > ht.o(0, 330)[1]), ly, k)

            hoa = ve_ly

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


# ---------- đồ bán cho người chơi (shop cô Mai, vài món ở Ông Ba) và đồ riêng 6 NPC Đồi Thông ----------

O_KHUNG = O_MAP / (CAO_TREN_NEN / 385)  # px khung gốc của 1 ô map (người nam hướng xuống cao 385 px khung)
XANH_TROI_AO, XANH_TROI_AO_TOI = (112, 186, 232), (70, 140, 196)  # áo thun in cá
CAM_CA, CAM_CA_TOI = (244, 150, 58), (206, 98, 40)
DO_TET, DO_TET_TOI, VANG_MAI, CAM_NHUY = (214, 44, 48), (164, 26, 36), (250, 206, 64), (232, 128, 40)
DO_CARO, XANH_CARO = (200, 62, 56), (48, 58, 104)
XANH_GIO, XANH_GIO_DUOI, XANH_GIO_TOI = (60, 176, 186), (60, 76, 146), (36, 112, 128)  # áo khoác gió phối màu
XANH_VAY, XANH_VAY_TOI = (150, 204, 238), (98, 156, 206)  # váy hoa
JEAN, JEAN_CHI = (72, 108, 170), (214, 168, 84)
KAKI_SHORT, KAKI_SHORT_TOI = (204, 176, 118), (162, 132, 80)
TRANG_DEP, LO_DEP = (232, 236, 232), (150, 170, 196)  # dép tổ ong trắng, lỗ tổ ong xanh xám
TRANG_GIAY, DO_GIAY, XAM_DE = (236, 236, 230), (214, 60, 56), (182, 184, 190)
NAU_XOAN = ((84, 54, 40), (124, 82, 56), (174, 122, 82))  # tóc xoăn nâu hạt dẻ: tối, giữa, sáng
TOC_DEN = ((58, 42, 44), (82, 66, 72), (116, 100, 110))  # tóc mái bằng nâu than: tối, giữa, sáng
# Đồi Thông
XANH_LA_AO, CAM_DA_NGOAI, CAM_DA_NGOAI_TOI = (92, 168, 82), (210, 118, 50), (156, 80, 36)
DO_LEN, DO_LEN_TOI, KEM_LEN = (178, 54, 62), (130, 34, 46), (240, 226, 196)
XANH_TAP_DE, XANH_TAP_DE_TOI = (118, 154, 96), (82, 112, 64)
BO, BO_SANG, BO_TOI = (92, 128, 176), (132, 166, 206), (62, 92, 138)  # sơ mi bò
REU_KL, REU_KL_TOI, REU_QUAN_KL = (118, 130, 74), (82, 92, 50), (96, 106, 62)  # kiểm lâm
HONG_KHOAC, HONG_KHOAC_SANG, HONG_KHOAC_TOI = (240, 142, 174), (252, 190, 210), (198, 96, 132)
XAM_MAY, XAM_MAY_SANG = (70, 70, 80), (150, 156, 170)
NAU_DA, NAU_DA_SANG, NAU_DA_TOI, XAM_TRONG = (132, 78, 46), (184, 124, 80), (92, 52, 32), (78, 74, 82)


def ao_co_ban(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, mau, mau_toi, *,
              mau_co=None, gau=None, dai: bool = False, co_tay_ao=None, vong_co: int = 9, mau_tay=None,
              ve=None, ve_tay=None) -> dict:
    """Áo thường dùng chung cho đồ bán và đồ Đồi Thông: thân áo (than_ao_thuong), cổ áo màu mau_co, bo gấu mau_toi, tay
    ngắn hoặc dài (tay_ao). `mau` là 1 màu hoặc ảnh màu khung gốc (ca rô). `ve(c)` (c: dict huong, giua, y_co, than_ao,
    quanh_co, anh_than) trả về (lớp RGBA chồng lên thân, mặt nạ thêm ngoài dáng thân, hàm họa tiết thêm, mặt nạ tránh):
    nét họa tiết không vẽ vào mặt nạ tránh (hình in, máy ảnh, phù hiệu). `ve_tay(ten, tm)` trả về lớp RGBA thêm trên tay."""
    gau = gau or {"xuong": 306, "len": 306, "trai": 304}
    than_ao, quanh_co, giua, y_co = than_ao_thuong(huong, than, nhan, gau, vong_co)
    img = nhuom_phang(anh_than, than_ao | quanh_co, mau)
    img[quanh_co, :3] = mau_co or mau_toi
    ao = than_ao | quanh_co
    c = {"huong": huong, "giua": giua, "y_co": y_co, "than_ao": than_ao, "quanh_co": quanh_co, "anh_than": anh_than}
    hoa_them, tranh = None, np.zeros_like(than)
    if ve is not None:
        lop_them, m_them, hoa_them, *du = ve(c)
        if du and du[0] is not None:
            tranh = du[0]
        if lop_them is not None:
            img = chong_mem(img, lop_them)
            ao = ao | (lop_them[..., 3] > 0)
        ao = ao | m_them
    img[~ao] = 0

    def hoa_than(ht: HoaTiet) -> None:
        ht.ruot = ht.ruot & ~ht.vung(tranh)
        than_v = ht.vung(than_ao)
        ht.to(ht.bien(ht.vung(quanh_co), than_v), MAU_VIEN)
        ht.to(ht.day(than_v), mau_toi)
        if hoa_them is not None:
            hoa_them(ht)

    ra = {"than": (img, ao, hoa_than)}
    ra.update(tay_ao(tay, mau_tay or mau, mau_toi, dai, co_tay_ao))
    if ve_tay is not None:
        for ten, (src, tm, k) in tay.items():
            img_t, vai, hoa_t = ra[ten]
            them = ve_tay(ten, tm)
            if them is not None:
                ra[ten] = (chong_mem(img_t, lam_toi(them, k)), vai | (them[..., 3] > 0), hoa_t)
    return ra


def ve_ca_in(cx: float, cy: float, s: float):
    """Hình in con cá cam quay trái (vẽ mịn, nét viền 3 px): thân bầu dục, đuôi, vây lưng, mắt, hai bọt nước."""
    def ve(d, k):
        p = lambda x, y: ((cx + x * s) * k, (cy + y * s) * k)
        vien = MAU_VIEN + (255,)
        duoi = [p(10, 0), p(22, -9), p(20, 0), p(22, 9)]
        vay = [p(-4, -7), p(4, -13), p(8, -6)]
        for poly in (duoi, vay):
            d.line(poly + [poly[0]], fill=vien, width=int(5 * s * k), joint="curve")
            d.polygon(poly, fill=CAM_CA_TOI + (255,))
        d.ellipse([*p(-17, -10), *p(14, 10)], fill=vien)
        d.ellipse([*p(-15, -8), *p(12, 8)], fill=CAM_CA + (255,))
        d.arc([*p(-12, -6), *p(8, 4)], 200, 300, fill=(252, 204, 132, 255), width=int(2 * s * k) or 1)
        d.ellipse([*p(-11, -4), *p(-5, 2)], fill=(250, 248, 240, 255))
        d.ellipse([*p(-9, -2), *p(-6, 1)], fill=MAU_VIEN + (255,))
        for bx, by, r in ((-22, -12, 3), (-27, -19, 2)):
            d.ellipse([*p(bx - r, by - r), *p(bx + r, by + r)], outline=(250, 248, 240, 255), width=int(1.6 * s * k) or 1)
    return ve_min(ve)


def ve_hoa_mai(hoa: list[tuple[float, float, float]], canh: list[tuple[float, float]] | None = None):
    """Hình in hoa mai vàng 5 cánh nhuỵ cam (tâm, bán kính cánh), cành nâu nối các bông (vẽ mịn, nét viền 3 px)."""
    def ve(d, k):
        if canh:
            d.line([(x * k, y * k) for x, y in canh], fill=MAU_VIEN + (255,), width=4 * k, joint="curve")
        for cx, cy, r in hoa:
            pts = [(cx + r * np.cos(np.radians(-90 + 72 * i)), cy + r * np.sin(np.radians(-90 + 72 * i))) for i in range(5)]
            for x, y in pts:
                d.ellipse([(x - r * 0.62 - 1.5) * k, (y - r * 0.62 - 1.5) * k, (x + r * 0.62 + 1.5) * k, (y + r * 0.62 + 1.5) * k], fill=MAU_VIEN + (255,))
            for x, y in pts:
                d.ellipse([(x - r * 0.62) * k, (y - r * 0.62) * k, (x + r * 0.62) * k, (y + r * 0.62) * k], fill=VANG_MAI + (255,))
            d.ellipse([(cx - r * 0.45) * k, (cy - r * 0.45) * k, (cx + r * 0.45) * k, (cy + r * 0.45) * k], fill=CAM_NHUY + (255,))
    return ve_min(ve)


def ao_thun_ca(huong, anh_than, than, nhan, tay, chan) -> dict:
    """Áo thun xanh trời in con cá cam trước ngực (hướng nghiêng cá nhỏ ở ngực, lưng trơn), tay ngắn."""
    def ve(c):
        if huong == "len":
            return None, np.zeros_like(than), None
        lop = ve_ca_in(c["giua"] + 2, 266, 1.0) if huong == "xuong" else ve_ca_in(151, 264, 0.62)
        return lop, np.zeros_like(than), None, lop[..., 3] > 0

    return ao_co_ban(huong, anh_than, than, nhan, tay, XANH_TROI_AO, XANH_TROI_AO_TOI, mau_co=(244, 241, 234), ve=ve)


def ao_phong_tet(huong, anh_than, than, nhan, tay, chan) -> dict:
    """Áo phông Tết đỏ: cổ và bo tay vàng, in cành mai vàng trước ngực (hướng nghiêng một bông), lưng một bông nhỏ."""
    def ve(c):
        g = c["giua"]
        if huong == "xuong":
            lop = ve_hoa_mai([(g - 10, 262, 7), (g + 10, 250, 5), (g + 14, 276, 4.5)], [(g - 22, 284), (g - 8, 266), (g + 8, 252), (g + 22, 244)])
        elif huong == "trai":
            lop = ve_hoa_mai([(150, 262, 5.5)])
        else:
            lop = ve_hoa_mai([(g + 14, 254, 4.5)])
        return lop, np.zeros_like(than), None, lop[..., 3] > 0

    return ao_co_ban(huong, anh_than, than, nhan, tay, DO_TET, DO_TET_TOI, mau_co=VANG_MAI, ve=ve)


def ca_ro_anh(nen, soc, chu_ky: float = 4.0, rong: float = 1.4) -> np.ndarray:
    """Ảnh màu ca rô (khung gốc): nền `nen`, sọc dọc và ngang màu `soc` rộng `rong` ô map mỗi `chu_ky` ô, chỗ hai sọc
    giao nhau đậm hơn; mép sọc khử răng cưa theo phần phủ."""
    yy, xx = np.mgrid[0:395, 0:350].astype(np.float32)
    p = chu_ky * O_KHUNG

    def phu(v):
        d = np.abs(((v + 0.5) % p) - p / 2)
        return np.clip(rong * O_KHUNG / 2 + 0.5 - d, 0, 1)

    a, b = phu(xx)[..., None], phu(yy)[..., None]
    nen, soc = np.array(nen, np.float32), np.array(soc, np.float32)
    mau = nen * (1 - 0.6 * a) + soc * 0.6 * a
    mau = mau * (1 - 0.6 * b) + soc * 0.6 * b
    return mau * (1 - 0.35 * a * b)


def ao_so_mi_caro(huong, anh_than, than, nhan, tay, chan) -> dict:
    """Áo sơ mi ca rô đỏ xanh than tay ngắn: cổ bẻ, nẹp khuy và túi ngực trái (hướng xuống)."""
    caro = ca_ro_anh(DO_CARO, XANH_CARO)

    def ve(c):
        co = co_be(huong, c["giua"], c["y_co"])
        lop = phu_vai(c["anh_than"], co, DO_CARO)
        tui = hcn(c["giua"] + 12, 252, c["giua"] + 30, 270) if huong == "xuong" else np.zeros_like(than)

        def hoa(ht: HoaTiet) -> None:
            vien_vung(ht, co)
            vien_vung(ht, tui)
            if huong == "xuong":
                x, y0 = ht.o(c["giua"], c["y_co"] + 8)
                y1 = ht.o(0, 300)[1]
                nep = (ht.xx == x) & (ht.yy > y0) & (ht.yy < y1) & ht.vung(c["than_ao"])
                ht.to(nep, MAU_VIEN)
                hang = np.round(np.arange(y0 + 2 * ht.c, y1 - ht.c, 3 * ht.c)).astype(int)
                ht.to(nep & np.isin(ht.yy, hang), NUT_AO)

        return lop, co, hoa

    return ao_co_ban(huong, anh_than, than, nhan, tay, caro, XANH_CARO, mau_co=DO_CARO, ve=ve)


def ao_khoac(huong, anh_than, than, nhan, tay, chan, *, mau, mau_toi, mau_sang, trong=None, ve_co: str = "dung",
             duoi=None, tui: bool = False, them=None, them_tay=None) -> dict:
    """Áo khoác dài tay tới hông, bo gấu, măng sét: `ve_co` "dung" (cổ đứng màu mau_sang) hoặc "be" (ve áo to); `trong`:
    màu áo thun bên trong lộ ở vạt mở trước ngực (hướng xuống), không có là kéo khoá kín (đường khoá giữa ngực); `duoi`:
    (màu, y) phối màu thân dưới với dải trắng ở ranh (áo khoác gió); `tui`: hai túi ngực có nắp; `them(c)` lớp vẽ thêm
    (máy ảnh); `them_tay(ten, tm)` lớp thêm trên tay."""
    gau = {"xuong": 318, "len": 318, "trai": 314}
    mau_anh = mau
    if duoi is not None:
        yy = np.mgrid[0:395, 0:350][0]
        mau_anh = np.where((yy >= duoi[1])[..., None], np.array(duoi[0], np.float32), np.array(mau, np.float32))

    def ve(c):
        g, y_co = c["giua"], c["y_co"]
        lop = np.zeros((395, 350, 4), np.uint8)
        vat = np.zeros_like(than)
        if ve_co == "be" and huong != "len":
            if huong == "xuong":
                vat = (da_giac([(g - 30, 219), (g - 4, y_co), (g - 6, 276), (g - 26, 246)])
                       | da_giac([(g + 30, 219), (g + 4, y_co), (g + 6, 276), (g + 26, 246)]))
            else:
                vat = da_giac([(146, 224), (168, 220), (160, 252), (144, 262)])
        mo = np.zeros_like(than)
        if trong is not None and huong == "xuong":
            mo = da_giac([(g - 9, y_co - 2), (g + 9, y_co - 2), (g + 7, 320), (g - 7, 320)]) & c["than_ao"]
            lop = chong(lop, phu_vai(c["anh_than"], mo, trong))
        if vat.any():
            lop = chong(lop, phu_vai(c["anh_than"], vat, mau_sang))
        lop_them, m_them = None, np.zeros_like(than)
        if them is not None:
            lop_them = them(c)
            if lop_them is not None:
                lop = chong_mem(lop, lop_them)
                m_them = lop_them[..., 3] > 0
        if not lop[..., 3].any():
            lop = None
        tui_ds = []
        if tui:
            if huong == "xuong":
                for s in (-1, 1):
                    a, b = sorted((g + s * 13, g + s * 32))
                    tui_ds.append((hcn(a, 254, b, 274), hcn(a - 1, 253, b + 1, 259)))
            elif huong == "trai":
                tui_ds.append((hcn(137, 254, 157, 272), hcn(136, 253, 158, 258)))

        def hoa(ht: HoaTiet) -> None:
            tv = ht.vung(c["than_ao"])
            if duoi is not None:
                y = ht.o(0, duoi[1])[1]
                ht.to(tv & (np.abs(ht.yy - y) <= ht.c * 0.35), (240, 240, 236))
            if trong is not None and huong == "xuong":
                vien_vung(ht, mo)
            elif huong == "xuong":  # khoá kéo giữa ngực, đầu khoá dưới cổ
                x, y0 = ht.o(g, y_co)
                ht.to((ht.xx == x) & (ht.yy > y0) & tv, MAU_VIEN)
                ht.to(ht.hinh(x, y0 + int(1.2 * ht.c), ["X", "X"]), (214, 206, 190))
            if vat.any():
                vien_vung(ht, vat)
            for t, n in tui_ds:
                vien_vung(ht, t & c["than_ao"])
                vien_vung(ht, n & c["than_ao"])

        return lop, vat | mo | m_them, hoa, m_them

    return ao_co_ban(huong, anh_than, than, nhan, tay, mau_anh, mau_toi, mau_co=mau_sang if ve_co == "dung" else mau_toi,
                     gau=gau, dai=True, co_tay_ao=mau_sang, vong_co=11 if ve_co == "dung" else 9, mau_tay=mau, ve=ve,
                     ve_tay=them_tay)


def vay_hoa(huong, anh_than, than, nhan, tay, chan) -> dict:
    """Váy hoa xanh nhạt tay ngắn, cổ tròn trắng, thân liền váy xoè tới trên gối, rải hoa nhí trắng nhuỵ vàng (3x3 ô
    map, so le mỗi 4 ô), viền gấu đậm hơn. Che quần."""
    than_ao, quanh_co, giua, y_co = than_ao_thuong(huong, than, nhan, {"xuong": 296, "len": 296, "trai": 294})
    if huong in ("xuong", "len"):
        vay = da_giac([(giua - 48, 282), (giua + 48, 282), (giua + 60, 318), (giua + 68, 350), (giua - 68, 350), (giua - 60, 318)])
    else:
        vay = da_giac([(129, 282), (217, 282), (227, 318), (237, 350), (115, 350), (120, 318)])
    img = nhuom_phang(anh_than, than_ao | quanh_co, XANH_VAY)
    img[quanh_co, :3] = (244, 241, 234)
    img = chong(img, phu_vai(anh_than, vay, XANH_VAY, nhan))
    ao = than_ao | quanh_co | vay
    img[~ao] = 0

    def hoa_than(ht: HoaTiet) -> None:
        ht.to(ht.bien(ht.vung(quanh_co), ht.vung(than_ao)), MAU_VIEN)
        vien_vung(ht, vay)
        ht.to(np.roll(ht.day(ht.vung(vay)), -int(round(1.2 * ht.c)), 0) & ht.vung(vay), XANH_VAY_TOI)
        buoc = 4 * ht.c
        trong = ht.vung((than_ao | vay) & ~quanh_co)
        for i, y in enumerate(np.arange(ht.o(0, 232)[1], trong.shape[0], buoc)):
            for x in np.arange((i % 2) * buoc / 2, trong.shape[1], buoc):
                cx, cy = int(x), int(y)
                if 0 <= cy < trong.shape[0] and 0 <= cx < trong.shape[1] and trong[cy, cx]:
                    ht.to(ht.hinh(cx, cy, [".X.", "X.X", ".X."]) & trong, (246, 244, 238))
                    ht.to(ht.duong((cx, cy), (cx, cy)) & trong, VANG_MAI)

    ra = {"than": (img, ao, hoa_than)}
    ra.update(tay_ao(tay, XANH_VAY, XANH_VAY_TOI, False))
    return ra


def quan_short(huong, anh_than, than, nhan, tay, chan, mau=KAKI_SHORT, mau_toi=KAKI_SHORT_TOI) -> dict:
    """Quần short kaki túi hộp: hông theo dáng quần gốc, ống tới trên gối (y 346) có bo gấu xắn, nắp túi hộp ở hông
    ngoài mỗi ống (hướng xuống, lên) hoặc ống gần (hướng nghiêng)."""
    yy, xx = np.mgrid[0:395, 0:350]
    hong = than & (nhan == 2)
    ra = {"than": (nhuom_phang(anh_than, hong, mau), hong)}
    for ten, (src, cm, k) in chan.items():
        ong = cm & (yy < 346)
        xs = np.nonzero(ong[330])[0]
        ngoai = (xs.min() if xs.mean() < 175 else xs.max()) if len(xs) else 175
        tui = (np.abs(xx - ngoai) < 11) & (yy > 322) & (yy < 336) & ong

        def hoa(ht: HoaTiet, k=k, tui=tui) -> None:
            v = ht.ruot
            ht.to(np.roll(ht.day(v), -int(round(1.4 * ht.c)), 0) & v, mau_toi, k)
            if huong != "trai" or ten == "chanGan":
                vien_vung(ht, tui, MAU_VIEN, k)

        ra[ten] = (lam_toi(nhuom_phang(src, ong, mau), k), ong, hoa)
    return ra


def giay_mau(huong, anh_than, than, nhan, tay, chan, *, mau, mau_de, lo=None, soc=None, mau_got=None) -> dict:
    """Giày, dép kín mũi trên bàn chân (từ cổ chân xuống) màu `mau`, đế `mau_de`; `lo`: lỗ tổ ong (chấm đều 2 ô map);
    `soc`: sọc ngang thân giày; `mau_got`: gót giày màu riêng (giày thể thao)."""
    yy, xx = np.mgrid[0:395, 0:350]
    ra = {}
    for ten, (src, cm, k) in chan.items():
        g = cm & (yy >= 354)
        img = nhuom_phang(src, g, mau)
        if mau_got is not None:
            xs = np.nonzero(g)[1]
            got = g & ((xx > xs.max() - 12) if huong == "trai" else (yy < 362))
            img = chong(img, phu_vai(src, got, mau_got))

        def hoa(ht: HoaTiet, g=g, cm=cm, k=k) -> None:
            v = ht.vung(g)
            ht.to(ht.bien(v, ht.vung(cm & ~g)), MAU_VIEN, k)
            de = np.roll(ht.day(v), -int(round(0.9 * ht.c)), 0) & v
            ht.to(de, mau_de, k)
            ys = np.nonzero(v)[0]
            if lo is not None:
                b = int(round(2 * ht.c))
                cham = (((ht.xx // b) + (ht.yy // b)) % 2 == 0) & (ht.xx % b == b // 2) & (ht.yy % b == b // 2)
                ht.to(cham & v & (ht.yy < ys.max() - 2.2 * ht.c), lo, k)
            if soc is not None:
                ht.to(v & (ht.yy == ys.min() + int(round(2.4 * ht.c))), soc, k)

        ra[ten] = (lam_toi(img, k), g, hoa)
    return ra


def cat_mai(lop: np.ndarray, cua: tuple[float, float, float, float] | None) -> np.ndarray:
    """Khoét ô mặt (hình chữ nhật bo góc x0, y0, x1, y1 khung gốc) khỏi lớp tóc vẽ mịn, mép cắt kẻ nét viền 4 px như
    viền ngoài; None là không khoét (hướng lên)."""
    if cua is None:
        return lop
    x0, y0, x1, y1 = cua
    ngoai = ve_min(lambda d, k: d.rounded_rectangle([(x0 - 4) * k, (y0 - 4) * k, (x1 + 4) * k, (y1 + 4) * k], 12 * k, fill=(0, 0, 0, 255)))
    trong = ve_min(lambda d, k: d.rounded_rectangle([x0 * k, y0 * k, x1 * k, y1 * k], 8 * k, fill=(0, 0, 0, 255)))
    vien = np.zeros_like(lop)
    vien[..., :3] = MAU_VIEN
    vien[..., 3] = (ngoai[..., 3].astype(np.float32) * lop[..., 3] / 255).round().astype(np.uint8)
    lop = chong_mem(lop, vien)
    lop[..., 3] = (lop[..., 3].astype(np.float32) * (1 - trong[..., 3] / 255)).round().astype(np.uint8)
    return lop


def kep_trong(lop: np.ndarray, khuon: np.ndarray) -> np.ndarray:
    """Giữ lớp `lop` (bóng, sợi) chỉ trong phần phủ của lớp `khuon` (lòng tóc), nhân alpha nên mép vẫn mịn."""
    lop = lop.copy()
    lop[..., 3] = (lop[..., 3].astype(np.float32) * khuon[..., 3] / 255).round().astype(np.uint8)
    return lop


CUA_MAT = {"xuong": (101, 134, 249, 420), "trai": (-40, 134, 194, 420), "len": None}  # ô mặt chừa ra dưới mái


def toc_xoan(huong: str, src: np.ndarray, m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Tóc xoăn nâu hạt dẻ (vẽ mịn): dáng theo tóc ngắn gốc mép lượn theo các lọn tròn, nét viền 4 px chỉ ở dáng ngoài;
    trong lòng mỗi lọn một nét xoắn chữ C tối và một vệt sáng trên trái; chừa ô mặt dưới mái như tóc mái bằng."""
    toi, giua, sang = NAU_XOAN
    r = 17
    trong = ndimage.binary_erosion(m, iterations=8)
    buoc = 26
    tam = [(x + (buoc // 2 if (y // buoc) % 2 else 0), y) for y in range(8, 395, buoc) for x in range(4, 350, buoc)]
    tam = [(x, y) for x, y in tam if 0 <= x < 350 and trong[y, x]]
    ys, xs = np.nonzero(vien_ngoai(ndimage.binary_erosion(m, iterations=6), 2))
    for x, y in zip(xs, ys):  # lọn ở mép: rải đều cách nhau ít nhất 0.9 bước
        if all((x - a) ** 2 + (y - b) ** 2 > (0.9 * buoc) ** 2 for a, b in tam):
            tam.append((int(x), int(y)))
    tam.sort(key=lambda p: (p[1], p[0]))
    hop = lambda x, y, rr, k: [(x - rr) * k, (y - rr) * k, (x + rr) * k, (y + rr) * k]
    vien = ve_min(lambda d, k: [d.ellipse(hop(x, y, r + 4, k), fill=MAU_VIEN + (255,)) for x, y in tam])
    long = ve_min(lambda d, k: [d.ellipse(hop(x, y, r, k), fill=giua + (255,)) for x, y in tam])

    def ve_xoan(d, k):
        for i, (x, y) in enumerate(tam):  # nét xoắn chữ C hở phía dưới phải, lọn so le hở lệch nhau cho đỡ đều
            a = 110 if i % 2 else 140
            d.arc(hop(x + 1, y + 1, r * 0.62, k), a, a + 260, fill=toi + (255,), width=3 * k)
            d.arc(hop(x - 2, y - 2, r * 0.55, k), 200, 265, fill=sang + (255,), width=3 * k)

    lop = chong_mem(chong_mem(vien, long), kep_trong(ve_min(ve_xoan), long))
    lop = cat_mai(lop, CUA_MAT[huong])
    return lop, lop[..., 3] > 0


def toc_mai_bang(huong: str, src: np.ndarray, m: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Tóc mái bằng (bob ngang cằm, vẽ mịn): vòm ôm sọ, hai bên phủ tai rủ tới cằm bo tròn đuôi, mái cắt ngang trên
    lông mày; nét viền 4 px, dải bóng sáng vòng trên đỉnh, đuôi tóc và mép dưới mái tối hơn, vài nét sợi. Màu nâu than
    như tóc ngắn gốc nhưng ba tông tách rõ hơn (tóc gốc gần như một màu, khối tóc to không có bóng thì nhìn như mũ)."""
    toi, giua, sang = TOC_DEN
    (cx, cy), rx, ry = SO[huong]
    if huong == "trai":
        vom, than_toc = (cx - 100, 30, cx + 112, 224), (cx + 8, 112, cx + 114, 208)
        soi = [((cx - 40, 66), (cx - 66, 132)), ((cx + 4, 58), (cx - 16, 132)), ((cx + 60, 82), (cx + 66, 150)),
               ((cx + 50, 150), (cx + 52, 200)), ((cx + 92, 140), (cx + 94, 198))]
        sang_hop = (cx - 82, 44, cx + 70, 140)
    else:
        vom, than_toc = (cx - 110, 30, cx + 110, 224), (cx - 112, 112, cx + 112, 208)
        soi = ([((cx - 40, 66), (cx - 48, 132)), ((cx + 8, 60), (cx + 10, 132)), ((cx + 52, 72), (cx + 60, 132)),
                ((cx - 94, 142), (cx - 92, 200)), ((cx + 94, 142), (cx + 92, 200))] if huong == "xuong" else
               [((cx + x0, y0), (cx + x1, 204)) for x0, y0, x1 in ((-70, 80, -76), (-24, 60, -26), (24, 60, 26), (70, 80, 76))])
        sang_hop = (cx - 84, 46, cx + 64, 140)
    bo = 22

    def dang(d, k, n, mau):
        d.ellipse([(vom[0] - n) * k, (vom[1] - n) * k, (vom[2] + n) * k, (vom[3] + n) * k], fill=mau + (255,))
        d.rounded_rectangle([(than_toc[0] - n) * k, (than_toc[1] - n) * k, (than_toc[2] + n) * k, (than_toc[3] + n) * k],
                            (bo + n) * k, fill=mau + (255,))

    long = ve_min(lambda d, k: dang(d, k, 0, giua))

    def bong(d, k):
        d.rectangle([0, 186 * k, 350 * k, 230 * k], fill=toi + (255,))  # đuôi tóc tối
        if CUA_MAT[huong] is not None:  # mép dưới mái (phía trên ô mặt) khuất sáng
            x0, _, x1, _ = CUA_MAT[huong]
            d.rectangle([(x0 - 8) * k, 122 * k, (x1 + 8) * k, 136 * k], fill=toi + (255,))
        d.arc([v * k for v in sang_hop], 195, 325, fill=sang + (255,), width=10 * k)
        for a, b in soi:
            d.line([a[0] * k, a[1] * k, b[0] * k, b[1] * k], fill=toi + (255,), width=3 * k)

    lop = chong_mem(chong_mem(ve_min(lambda d, k: dang(d, k, 4, MAU_VIEN)), long), kep_trong(ve_min(bong), long))
    lop = cat_mai(lop, CUA_MAT[huong])
    return lop, lop[..., 3] > 0


def may_anh(huong: str, giua: float) -> np.ndarray:
    """Máy ảnh đeo cổ (vẽ mịn, nét viền 3 px): dây chữ V từ hai bên cổ xuống thân máy xám trước ngực, ống kính tròn;
    hướng nghiêng thân máy hẹp ống kính chìa ra trước; hướng lên chỉ thấy dây vắt sau gáy."""
    def ve(d, k):
        v = MAU_VIEN + (255,)
        if huong == "len":
            d.arc([(giua - 26) * k, 212 * k, (giua + 26) * k, 236 * k], 0, 180, fill=v, width=5 * k)
            return
        if huong == "xuong":
            for s in (-1, 1):
                d.line([(giua + s * 22) * k, 220 * k, (giua + s * 10) * k, 254 * k], fill=v, width=4 * k)
            x0, y0, x1, y1 = giua - 15, 252, giua + 15, 272
            d.rounded_rectangle([(x0 - 2.5) * k, (y0 - 2.5) * k, (x1 + 2.5) * k, (y1 + 2.5) * k], 5 * k, fill=v)
            d.rounded_rectangle([x0 * k, y0 * k, x1 * k, y1 * k], 4 * k, fill=XAM_MAY + (255,))
            d.rectangle([(x0 + 3) * k, (y0 - 4) * k, (x0 + 10) * k, y0 * k], fill=v)
            d.ellipse([(giua - 8.5) * k, (262 - 8.5) * k, (giua + 8.5) * k, (262 + 8.5) * k], fill=v)
            d.ellipse([(giua - 6) * k, (262 - 6) * k, (giua + 6) * k, (262 + 6) * k], fill=XAM_MAY_SANG + (255,))
            d.ellipse([(giua - 3) * k, (262 - 3) * k, (giua + 3) * k, (262 + 3) * k], fill=(60, 64, 84, 255))
            d.ellipse([(giua - 4) * k, (259 - 1.5) * k, (giua - 1) * k, (259 + 1.5) * k], fill=(240, 244, 248, 255))
        else:
            d.line([166 * k, 222 * k, 152 * k, 254 * k], fill=v, width=4 * k)
            d.rounded_rectangle([(143 - 2.5) * k, (252 - 2.5) * k, (157 + 2.5) * k, (272 + 2.5) * k], 4 * k, fill=v)
            d.rounded_rectangle([143 * k, 252 * k, 157 * k, 272 * k], 3 * k, fill=XAM_MAY + (255,))
            d.rounded_rectangle([(132 - 2.5) * k, (256 - 2.5) * k, (144 + 2.5) * k, (268 + 2.5) * k], 3 * k, fill=v)
            d.rounded_rectangle([132 * k, 256 * k, 144 * k, 268 * k], 2 * k, fill=XAM_MAY_SANG + (255,))

    return ve_min(ve)


def ao_len_tap_de(huong, anh_than, than, nhan, tay, chan) -> dict:
    """Cô Hoa (vườn dâu): áo len đỏ đô cao nguyên tay dài, dải hoa văn len kem hình răng cưa ngang ngực, bo gấu, bo tay
    sọc len; tạp dề làm vườn xanh rêu ngang hông có túi và dây buộc (hướng lên chỉ thấy dây và nơ)."""
    def ve(c):
        g = c["giua"]
        if huong in ("xuong", "trai"):
            tap = (da_giac([(g - 46, 288), (g + 46, 288), (g + 50, 336), (g - 50, 336)]) if huong == "xuong"
                   else da_giac([(124, 288), (150, 288), (152, 336), (122, 336)]))
            day = net_day([(g - 56, 288), (g + 56, 288)], 6) if huong == "xuong" else net_day([(146, 288), (214, 288)], 6)
        else:
            tap = np.zeros_like(than)
            day = net_day([(g - 56, 288), (g + 56, 288)], 6) | elip(g - 9, 288, 9, 6) | elip(g + 9, 288, 9, 6)
        lop = phu_vai(c["anh_than"], tap | day, XANH_TAP_DE, nhan)
        lop[day & ~tap, :3] = XANH_TAP_DE_TOI
        tui = hcn(g - 18, 304, g + 18, 322) if huong == "xuong" else np.zeros_like(than)

        def hoa(ht: HoaTiet) -> None:
            tv = ht.vung(c["than_ao"] & ~(tap | day))
            y = ht.o(0, 252)[1]
            buoc = int(round(2 * ht.c))
            rang = tv & (np.abs(ht.yy - (y + np.abs((ht.xx % buoc) - buoc / 2))) < 0.6)
            ht.to(rang, KEM_LEN)
            ht.to(tv & (ht.yy == y - int(1.6 * ht.c)), KEM_LEN)
            ht.to(tv & (ht.yy == y + int(2.4 * ht.c)), KEM_LEN)
            for m in (tap, day & ~tap, tui):
                if m.any():
                    vien_vung(ht, m)

        return lop, tap | day, hoa

    return ao_co_ban(huong, anh_than, than, nhan, tay, DO_LEN, DO_LEN_TOI, mau_co=KEM_LEN,
                     gau={"xuong": 312, "len": 312, "trai": 308}, dai=True, co_tay_ao=KEM_LEN, vong_co=10, ve=ve)


def ao_so_mi_tui(huong, anh_than, than, nhan, tay, chan, *, mau, mau_sang, mau_toi, cau_vai=False, huy_hieu=False) -> dict:
    """Sơ mi dài tay có cổ bẻ, nẹp khuy, hai túi ngực nắp nhọn (sơ mi bò của chú Ba); `cau_vai`: cầu vai sẫm trên hai vai
    (kiểm lâm); `huy_hieu`: phù hiệu tròn vàng trên túi trái (không chữ)."""
    def ve(c):
        g, y_co = c["giua"], c["y_co"]
        co = co_be(huong, g, y_co)
        lop = phu_vai(c["anh_than"], co, mau_sang)
        tui = []
        if huong == "xuong":
            for s in (-1, 1):
                a, b = sorted((g + s * 12, g + s * 32))
                tui.append((hcn(a, 254, b, 274), da_giac([(a - 1, 252), (b + 1, 252), (b + 1, 258), ((a + b) / 2, 262), (a - 1, 258)])))
        elif huong == "trai":
            tui.append((hcn(137, 254, 157, 272), da_giac([(136, 252), (158, 252), (158, 257), (147, 261), (136, 257)])))
        for _, n in tui:
            lop = chong(lop, phu_vai(c["anh_than"], n & c["than_ao"], mau_toi))
        vai = np.zeros_like(than)
        if cau_vai and huong != "trai":
            vai = (da_giac([(g - 52, 224), (g - 26, 220), (g - 26, 228), (g - 52, 233)])
                   | da_giac([(g + 52, 224), (g + 26, 220), (g + 26, 228), (g + 52, 233)])) & c["than_ao"]
            lop = chong(lop, phu_vai(c["anh_than"], vai, mau_toi))
        hh = np.zeros_like(than)
        if huy_hieu and huong == "xuong":
            hx = g + 22

            def ve_hh(d, k):
                d.ellipse([(hx - 6.5) * k, (244 - 6.5) * k, (hx + 6.5) * k, (244 + 6.5) * k], fill=MAU_VIEN + (255,))
                d.ellipse([(hx - 4.5) * k, (244 - 4.5) * k, (hx + 4.5) * k, (244 + 4.5) * k], fill=VANG + (255,))

            lop_hh = ve_min(ve_hh)
            hh = lop_hh[..., 3] > 0
            lop = chong_mem(lop, lop_hh)

        def hoa(ht: HoaTiet) -> None:
            vien_vung(ht, co)
            if huong == "xuong":
                x, y0 = ht.o(g, y_co + 8)
                y1 = ht.o(0, 312)[1]
                nep = (ht.xx == x) & (ht.yy > y0) & (ht.yy < y1) & ht.vung(c["than_ao"])
                ht.to(nep, mau_toi)
                hang = np.round(np.arange(y0 + 2 * ht.c, y1 - ht.c, 3 * ht.c)).astype(int)
                ht.to(nep & np.isin(ht.yy, hang), NUT_AO)
            for t, n in tui:
                vien_vung(ht, t & c["than_ao"])
                vien_vung(ht, n & c["than_ao"])
            if vai.any():
                vien_vung(ht, vai)

        return (lop if lop[..., 3].any() else None), co, hoa, hh

    return ao_co_ban(huong, anh_than, than, nhan, tay, mau, mau_toi, mau_co=mau_sang, gau={"xuong": 312, "len": 312, "trai": 308},
                     dai=True, co_tay_ao=mau_sang, ve=ve)


def may_anh_lop(c) -> np.ndarray:
    return may_anh(c["huong"], c["giua"])


def khan_ran_co(huong, than, nhan) -> tuple[np.ndarray, np.ndarray, object]:
    """Khăn rằn quàng cổ (đồ bán; ô nón vì rig chưa có ô phụ kiện, vẽ trên xương thân): khăn to quấn một vòng dày quanh
    cổ, một đầu vắt qua vai ra sau lưng, đầu kia rủ trước ngực; ca rô đen kem mỗi ô 1,5 ô map nên ở cỡ game (2 px mỗi ô map)
    vẫn đọc rõ ô. Hướng lên thấy vòng cổ và đầu vắt vai rủ xuống lưng. Các mảng chồng theo thứ tự (vắt vai, vòng cổ, đuôi
    trước), mỗi phần thấy được kẻ viền riêng."""
    g = float(np.nonzero(than[300])[0].mean())
    yy, xx = np.mgrid[0:395, 0:350]
    tren = yy >= 206  # phần trên khuất sau cằm
    if huong == "xuong":
        # vắt qua vai phải (bên trái ảnh): trùm hẳn lên đầu vai, thò ra ngoài vòng cổ để hướng xuống đọc được "vắt vai"
        phan = [da_giac([(g - 24, 212), (g - 4, 218), (g - 38, 262), (g - 64, 254), (g - 66, 238)]),
                elip(g, 224, 44, 22),
                da_giac([(g + 4, 236), (g + 28, 234), (g + 34, 290), (g + 8, 294)])]  # đuôi rủ trước ngực
    elif huong == "trai":
        phan = [da_giac([(g + 12, 212), (g + 30, 216), (g + 40, 262), (g + 22, 266)]),  # vắt qua vai, rủ sau lưng
                elip(g + 2, 224, 30, 18),
                da_giac([(g - 26, 232), (g - 6, 234), (g - 12, 286), (g - 32, 282)])]
    else:
        phan = [np.zeros((395, 350), bool),
                elip(g, 222, 42, 20),
                da_giac([(g - 26, 226), (g - 2, 228), (g - 4, 292), (g - 28, 288)])]  # đầu vắt vai rủ xuống lưng
    phan = [p & tren for p in phan]
    m = phan[0] | phan[1] | phan[2]
    o = 1.5 * O_KHUNG
    ca_ro = ((np.floor((xx - g) / o) + np.floor(yy / o)) % 2) == 0
    img = np.zeros((395, 350, 4), np.uint8)
    img[..., :3] = np.where(ca_ro[..., None], np.array(DEN_KHAN, np.uint8), np.array(KEM_KHAN, np.uint8))
    img[..., 3] = 255
    img[~m] = 0

    def hoa(ht: HoaTiet) -> None:
        for i, p in enumerate(phan):
            thay = p & ~np.logical_or.reduce(phan[i + 1:]) if i < 2 else p
            if thay.any():
                vien_vung(ht, thay)

    return img, m, hoa


# ---------- đồ riêng NPC động (Anh Lê Phú, Bác Huấn, Anh Lâm Dẻ, Tư Chích, Thầy Lộc, Công an xã) ----------

DEN_BA_LO = (54, 46, 48)  # ba lỗ đen than: không đen tuyền, 2-3 tông

def toc_dau_troc(huong: str, src: np.ndarray, m: np.ndarray) -> tuple[np.ndarray, np.ndarray, tuple[int, int], np.ndarray]:
    """Đầu trọc (Anh Lê Phú, ô tóc): da đầu tròn trơn vẽ mịn phủ kín các lỗi của đầu nền (cánh da nhọn ngang tai hướng
    xuống, móc gáy hướng lên, vệt bóng tóc cũ trên trán), viền nâu dày như viền gốc chỉ ở mép ngoài, bóng 2-3 tông, vệt
    sáng nhỏ trên đỉnh. Mép trán và mép dưới (chỗ nối mặt, cổ) trả về làm `noi` để lam_manh không kẻ viền thành mũ."""
    da_base = (247, 169, 92)
    da_sang = (255, 218, 160)
    da_toi = (220, 142, 74)
    v = MAU_VIEN + (255,)
    (cx, cy), rx, ry = SO[huong]

    def ve(d, k):
        if huong == "len":
            # gáy: vòm elip trên, hai bên phủ kín tai và móc gáy của đầu nền, đáy bo tròn nối cổ (đáy là chỗ nối, không viền)
            pts = [(cx + 106 * np.cos(np.radians(g)), 130 - 88 * np.sin(np.radians(g))) for g in np.linspace(180, 0, 41)]
            pts.extend([(281, 175), (276, 196), (262, 212), (240, 222), (110, 222), (88, 212), (74, 196), (69, 175)])
            d.polygon([(p[0] * k, p[1] * k) for p in pts], fill=da_base + (255,))
            d.arc([74 * k, 48 * k, 276 * k, 232 * k], 15, 165, fill=da_toi + (255,), width=int(12 * k))
            d.ellipse([(cx - 26) * k, 58 * k, (cx + 26) * k, 74 * k], fill=da_sang + (255,))
            outline = [(110, 222), (88, 212), (74, 196), (69, 175)] + pts[:41] + [(281, 175), (276, 196), (262, 212), (240, 222)]
            for i in range(len(outline) - 1):
                p1, p2 = outline[i], outline[i + 1]
                d.line([(p1[0] * k, p1[1] * k), (p2[0] * k, p2[1] * k)], fill=v, width=int(5 * k), joint="curve")
        elif huong == "trai":
            # sọ nghiêng là elip (180, 126) bán trục 79 x 82 của đầu nền; chừa mặt (nêm trước, dưới đường chân tóc) và tai
            pts = [(180 + 79 * np.cos(np.radians(g)), 126 - 82 * np.sin(np.radians(g))) for g in np.linspace(165, -75, 49)]
            pts.extend([(224, 186), (224, 160), (176, 160), (150, 130)])
            d.polygon([(p[0] * k, p[1] * k) for p in pts], fill=da_base + (255,))
            d.ellipse([(186 - 20) * k, 56 * k, (186 + 20) * k, 74 * k], fill=da_sang + (255,))
            d.arc([105 * k, 48 * k, 255 * k, 204 * k], 300, 60, fill=da_toi + (255,), width=int(10 * k))
            outline = pts[:49]
            for i in range(len(outline) - 1):
                p1, p2 = outline[i], outline[i + 1]
                d.line([(p1[0] * k, p1[1] * k), (p2[0] * k, p2[1] * k)], fill=v, width=int(5 * k), joint="curve")
        else:
            arc_pts = []
            for deg in np.linspace(185, -5, 39):
                rad = np.radians(deg)
                arc_pts.append((cx + 106 * np.cos(rad), 130 - 86 * np.sin(rad)))
            # thân sọ: vòm trên, hai thuỳ bên phủ kín cánh da nhọn ngang tai, mép trán thẳng ngay trên lông mày
            pts = list(arc_pts)
            pts.extend([(282, 155), (281, 175), (275, 192), (262, 196), (258, 196), (258, 146), (232, 146), (232, 129)])
            pts.extend([(118, 129), (118, 146), (92, 146), (92, 196), (88, 196), (75, 192), (69, 175), (68, 155)])
            d.polygon([(p[0] * k, p[1] * k) for p in pts], fill=da_base + (255,))
            d.ellipse([(cx - 26) * k, 56 * k, (cx + 26) * k, 74 * k], fill=da_sang + (255,))
            d.arc([(cx - 100) * k, 48 * k, (cx + 100) * k, 180 * k], 195, 345, fill=da_sang + (255,), width=int(5 * k))
            d.arc([(cx - 102) * k, 46 * k, (cx + 102) * k, 214 * k], 150, 200, fill=da_toi + (255,), width=int(7 * k))
            d.arc([(cx - 102) * k, 46 * k, (cx + 102) * k, 214 * k], 340, 30, fill=da_toi + (255,), width=int(7 * k))
            outline_pts = [(75, 192), (69, 175), (68, 155)] + arc_pts + [(282, 155), (281, 175), (275, 192)]
            for i in range(len(outline_pts) - 1):
                p1, p2 = outline_pts[i], outline_pts[i + 1]
                d.line([(p1[0] * k, p1[1] * k), (p2[0] * k, p2[1] * k)], fill=v, width=int(5 * k), joint="curve")
            d.arc([75 * k, 162 * k, 89 * k, 186 * k], 30, 220, fill=v, width=int(2.5 * k))
            d.arc([261 * k, 162 * k, 275 * k, 186 * k], 320, 150, fill=v, width=int(2.5 * k))

    lop = ve_min(ve)
    if huong == "len":
        noi = hcn(110, 215, 240, 245)
    elif huong == "trai":
        noi = da_giac([(60, 96), (104, 104), (150, 130), (176, 160), (224, 160), (224, 186), (200, 206), (150, 240), (60, 240)])
    else:
        noi = hcn(92, 126, 258, 300)
    return lop, lop[..., 3] > 0, (0, 0), noi


def ve_day_chuyen(huong: str, giua: float) -> np.ndarray:
    """Dây chuyền vàng to bản (vẽ mịn bằng ve_min): mắt xích vàng đan nhau to cỡ 2-3 ô map kiểu đại gia; hướng xuống
    rủ trước ngực; hướng nghiêng một vòng ngắn trước cổ; hướng lên chỉ thấy vòng dây sau gáy."""
    def ve(d, k):
        v = MAU_VIEN + (255,)
        vang = VANG + (255,)
        vang_sang = (255, 236, 148, 255)
        lr_x, lr_y = 5.5, 4.5
        if huong == "len":
            pts = [(giua + t * 20, 222 + (1 - t**2) * 6) for t in np.linspace(-1, 1, 9)]
            for x, y in pts:
                d.ellipse([(x - lr_x - 1.8) * k, (y - lr_y - 1.5) * k, (x + lr_x + 1.8) * k, (y + lr_y + 1.5) * k], fill=v)
            for x, y in pts:
                d.ellipse([(x - lr_x) * k, (y - lr_y) * k, (x + lr_x) * k, (y + lr_y) * k], fill=vang)
                d.ellipse([(x - lr_x * 0.55) * k, (y - lr_y * 0.55) * k, (x + lr_x * 0.4) * k, (y + lr_y * 0.3) * k], fill=vang_sang)
                d.ellipse([(x - 2.0) * k, (y - 1.2) * k, (x + 2.0) * k, (y + 1.2) * k], fill=v)
        elif huong == "trai":
            pts = [(160 - t * 18 - np.sin(t * np.pi) * 6, 224 + t * 26) for t in np.linspace(0, 1, 8)]
            for x, y in pts:
                d.ellipse([(x - lr_x - 1.8) * k, (y - lr_y - 1.5) * k, (x + lr_x + 1.8) * k, (y + lr_y + 1.5) * k], fill=v)
            for x, y in pts:
                d.ellipse([(x - lr_x) * k, (y - lr_y) * k, (x + lr_x) * k, (y + lr_y) * k], fill=vang)
                d.ellipse([(x - lr_x * 0.55) * k, (y - lr_y * 0.55) * k, (x + lr_x * 0.4) * k, (y + lr_y * 0.3) * k], fill=vang_sang)
                d.ellipse([(x - 2.0) * k, (y - 1.2) * k, (x + 2.0) * k, (y + 1.2) * k], fill=v)
        else:
            pts = [(giua + t * 20, 224 + (1 - t**2) * 44) for t in np.linspace(-1, 1, 15)]
            for x, y in pts:
                d.ellipse([(x - lr_x - 2.0) * k, (y - lr_y - 1.8) * k, (x + lr_x + 2.0) * k, (y + lr_y + 1.8) * k], fill=v)
            for x, y in pts:
                d.ellipse([(x - lr_x) * k, (y - lr_y) * k, (x + lr_x) * k, (y + lr_y) * k], fill=vang)
                d.ellipse([(x - lr_x * 0.6) * k, (y - lr_y * 0.6) * k, (x + lr_x * 0.3) * k, (y + lr_y * 0.2) * k], fill=vang_sang)
                d.ellipse([(x - 2.2) * k, (y - 1.4) * k, (x + 2.2) * k, (y + 1.4) * k], fill=v)
    return ve_min(ve)


def ao_ba_lo_den_xich(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Anh Lê Phú: ba lỗ đen than dây chuyền vàng to bản, không tay áo."""
    vai = than & (nhan == 1)
    img = nhuom_phang(anh_than, vai, DEN_BA_LO)
    img[~vai] = 0
    ys, xs = np.nonzero(vai)
    giua = float((xs.min() + xs.max()) / 2) if len(xs) else 175.0
    lop = ve_day_chuyen(huong, giua)
    img = chong_mem(img, lop)
    m = vai | (lop[..., 3] > 0)
    return {"than": (img, m)}

DO_HOA_NEN, VANG_HOA_NEN = (206, 52, 48), (246, 216, 58)  # đỏ ấm, vàng chanh
KEM_HOA, HONG_HOA = (248, 240, 206), (232, 64, 92)        # hoa kem / hoa hồng
CAM_NHUY, VANG_NHUY = (235, 120, 35), (255, 230, 80)      # nhuỵ cam / nhuỵ vàng
XANH_LA = (76, 158, 62)                                    # lá xanh nhỏ


def tao_vai_hoa(nen, mau_hoa, mau_nhuy, mau_la, buoc_x: float = 34.0, buoc_y: float = 30.0, r: float = 6.0) -> np.ndarray:
    """Mẫu vải hoa Hawaii 350x395: hoa 5 cánh to rải rác cùng lá xanh nhỏ, nền nhiệt đới."""
    def ve(d, k):
        v = MAU_VIEN + (255,)
        hoa_fill = mau_hoa + (255,)
        nhuy_fill = mau_nhuy + (255,)
        la_fill = mau_la + (255,)
        hang = 0
        for y in np.arange(190, 395 + buoc_y, buoc_y):
            hang += 1
            x_offset = (hang % 2) * (buoc_x / 2)
            for x in np.arange(90 - buoc_x, 260 + buoc_x, buoc_x):
                cx, cy = x + x_offset, y
                seed = int(cx * 13 + cy * 7) % 360
                rot = np.radians(seed)
                for la_deg in (seed + 35, seed + 145):
                    rad = np.radians(la_deg)
                    lx, ly = cx + (r + 4.5) * np.cos(rad), cy + (r + 4.5) * np.sin(rad)
                    lr = 3.2
                    d.ellipse([(lx - lr - 1.2) * k, (ly - lr * 0.65 - 1.2) * k, (lx + lr + 1.2) * k, (ly + lr * 0.65 + 1.2) * k], fill=v)
                    d.ellipse([(lx - lr) * k, (ly - lr * 0.65) * k, (lx + lr) * k, (ly + lr * 0.65) * k], fill=la_fill)
                pts = [(cx + r * np.cos(rot + 2 * np.pi * i / 5), cy + r * np.sin(rot + 2 * np.pi * i / 5)) for i in range(5)]
                for px, py in pts:
                    pr = r * 0.65
                    d.ellipse([(px - pr - 1.4) * k, (py - pr - 1.4) * k, (px + pr + 1.4) * k, (py + pr + 1.4) * k], fill=v)
                for px, py in pts:
                    pr = r * 0.65
                    d.ellipse([(px - pr) * k, (py - pr) * k, (px + pr) * k, (py + pr) * k], fill=hoa_fill)
                nr = r * 0.48
                d.ellipse([(cx - nr - 1.0) * k, (cy - nr - 1.0) * k, (cx + nr + 1.0) * k, (cy + nr + 1.0) * k], fill=v)
                d.ellipse([(cx - nr) * k, (cy - nr) * k, (cx + nr) * k, (cy + nr) * k], fill=nhuy_fill)

    layer = ve_min(ve)
    base = np.zeros((395, 350, 3), np.float32)
    base[...] = nen
    a = layer[..., 3].astype(np.float32) / 255.0
    return base * (1.0 - a[..., None]) + layer[..., :3].astype(np.float32) * a[..., None]


def ao_so_mi_hoa(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict,
                 vai_anh: np.ndarray, mau_nen) -> dict:
    """Sơ mi hoa cộc tay kiểu Hawaii: cổ bẻ, nẹp khuy, hoa trên thân và tay áo."""
    def ve(c):
        co = co_be(huong, c["giua"], c["y_co"])
        lop = phu_vai(c["anh_than"], co, mau_nen)

        def hoa(ht: HoaTiet) -> None:
            vien_vung(ht, co)
            if huong == "xuong":
                x, y0 = ht.o(c["giua"], c["y_co"] + 8)
                y1 = ht.o(0, 300)[1]
                nep = (ht.xx == x) & (ht.yy > y0) & (ht.yy < y1) & ht.vung(c["than_ao"])
                ht.to(nep, MAU_VIEN)
                hang = np.round(np.arange(y0 + 2 * ht.c, y1 - ht.c, 3 * ht.c)).astype(int)
                ht.to(nep & np.isin(ht.yy, hang), NUT_AO)

        return lop, co, hoa

    return ao_co_ban(huong, anh_than, than, nhan, tay, vai_anh, MAU_TOI, mau_co=mau_nen, ve=ve)


KHAKI_CHICH, KHAKI_TOI, KHAKI_CO = (138, 136, 94), (96, 94, 62), (116, 114, 76)
DEN_QUAI = (48, 44, 46)
XAM_BINH, XAM_BINH_SANG = (68, 70, 76), (96, 100, 108)
DO_CUC, DEN_CUC = (218, 44, 40), (40, 38, 42)


def ve_binh_chich(huong: str, giua: float) -> np.ndarray:
    """Bình ắc quy đeo lưng (Tư Chích): hai quai đen có khoá qua vai; hướng xuống bình khuất sau lưng (mảnh thân vẽ đè
    lên tay nên phần bình thò ra sẽ nổi trước tay); hướng lên thấy bình lớn trên lưng, hai cọc đỏ đen, dây điện đỏ cuộn;
    hướng nghiêng bình chìa hẳn ra sau lưng, sau tay gần."""
    def ve(d, k):
        v = MAU_VIEN + (255,)
        quai = DEN_QUAI + (255,)
        binh = XAM_BINH + (255,)
        binh_sang = XAM_BINH_SANG + (255,)
        do_day = DO_CUC + (255,)
        den_cuc = DEN_CUC + (255,)
        if huong == "xuong":
            for s in (-1, 1):
                sx = giua + s * 22
                d.line([(sx - s * 2) * k, 218 * k, (sx + s * 1) * k, 304 * k], fill=v, width=int(6 * k))
                d.line([(sx - s * 2) * k, 218 * k, (sx + s * 1) * k, 304 * k], fill=quai, width=int(4 * k))
                by = 265
                d.rectangle([(sx - 3) * k, (by - 2) * k, (sx + 3) * k, (by + 2) * k], fill=(190, 192, 196, 255), outline=v, width=int(1.2 * k))
        elif huong == "len":
            for s in (-1, 1):
                sx = giua + s * 22
                d.line([(sx - s * 2) * k, 218 * k, (sx + s * 1) * k, 255 * k], fill=v, width=int(6 * k))
                d.line([(sx - s * 2) * k, 218 * k, (sx + s * 1) * k, 255 * k], fill=quai, width=int(4 * k))
            bx0, by0, bx1, by1 = giua - 30, 240, giua + 30, 288
            d.rounded_rectangle([(bx0 - 2) * k, (by0 - 2) * k, (bx1 + 2) * k, (by1 + 2) * k], 3 * k, fill=v)
            d.rounded_rectangle([bx0 * k, by0 * k, bx1 * k, by1 * k], 2 * k, fill=binh)
            d.rectangle([bx0 * k, by0 * k, bx1 * k, (by0 + 9) * k], fill=binh_sang)
            d.line([(bx0) * k, (by0 + 9) * k, (bx1) * k, (by0 + 9) * k], fill=v, width=int(1.5 * k))
            rx = giua - 16
            d.rectangle([(rx - 5) * k, (by0 - 8) * k, (rx + 5) * k, by0 * k], fill=v)
            d.rectangle([(rx - 4) * k, (by0 - 7) * k, (rx + 4) * k, by0 * k], fill=do_day)
            lx = giua + 16
            d.rectangle([(lx - 5) * k, (by0 - 8) * k, (lx + 5) * k, by0 * k], fill=v)
            d.rectangle([(lx - 4) * k, (by0 - 7) * k, (lx + 4) * k, by0 * k], fill=den_cuc)
            wire_pts = [
                (rx, by0 - 7), (rx - 9, by0 - 2), (rx - 14, by0 + 8),
                (rx - 8, by0 + 16), (rx - 15, by0 + 24), (rx - 8, by0 + 32),
                (rx - 14, by0 + 40), (rx - 7, by0 + 46)
            ]
            for i in range(len(wire_pts) - 1):
                p1, p2 = wire_pts[i], wire_pts[i + 1]
                d.line([(p1[0] * k, p1[1] * k), (p2[0] * k, p2[1] * k)], fill=v, width=int(5 * k), joint="curve")
            for i in range(len(wire_pts) - 1):
                p1, p2 = wire_pts[i], wire_pts[i + 1]
                d.line([(p1[0] * k, p1[1] * k), (p2[0] * k, p2[1] * k)], fill=do_day, width=int(3 * k), joint="curve")
        else:
            # tay gần (vẽ sau thân) chiếm x 173-229 ở tầm lưng, nên bình phải chìa hẳn ra sau lưng (x 214-262) mới thấy
            bx0, by0, bx1, by1 = 214, 236, 262, 286
            d.line([148 * k, 245 * k, 164 * k, 221 * k], fill=v, width=int(6 * k))
            d.line([148 * k, 245 * k, 164 * k, 221 * k], fill=quai, width=int(4 * k))
            d.line([164 * k, 221 * k, 222 * k, 240 * k], fill=v, width=int(6 * k))
            d.line([164 * k, 221 * k, 222 * k, 240 * k], fill=quai, width=int(4 * k))
            d.rounded_rectangle([(bx0 - 2) * k, (by0 - 2) * k, (bx1 + 2) * k, (by1 + 2) * k], 4 * k, fill=v)
            d.rounded_rectangle([bx0 * k, by0 * k, bx1 * k, by1 * k], 3 * k, fill=binh)
            d.rectangle([bx0 * k, by0 * k, bx1 * k, (by0 + 8) * k], fill=binh_sang)
            d.line([(bx0) * k, (by0 + 8) * k, (bx1) * k, (by0 + 8) * k], fill=v, width=int(1.5 * k))
            d.rectangle([(228 - 4) * k, (by0 - 7) * k, (228 + 4) * k, by0 * k], fill=v)
            d.rectangle([(228 - 3) * k, (by0 - 6) * k, (228 + 3) * k, by0 * k], fill=do_day)
            d.rectangle([(250 - 4) * k, (by0 - 7) * k, (250 + 4) * k, by0 * k], fill=v)
            d.rectangle([(250 - 3) * k, (by0 - 6) * k, (250 + 3) * k, by0 * k], fill=den_cuc)
            wire_pts = [
                (228, by0 - 6), (236, by0 + 4), (248, by0 + 12),
                (240, by0 + 20), (252, by0 + 28), (244, by0 + 36), (254, by0 + 44)
            ]
            for i in range(len(wire_pts) - 1):
                p1, p2 = wire_pts[i], wire_pts[i + 1]
                d.line([(p1[0] * k, p1[1] * k), (p2[0] * k, p2[1] * k)], fill=v, width=int(5 * k), joint="curve")
            for i in range(len(wire_pts) - 1):
                p1, p2 = wire_pts[i], wire_pts[i + 1]
                d.line([(p1[0] * k, p1[1] * k), (p2[0] * k, p2[1] * k)], fill=do_day, width=int(3 * k), joint="curve")
    return ve_min(ve)


def ao_binh_chich(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Tư Chích: áo thun cộc tay kaki rêu đeo bình ắc quy trên lưng."""
    def ve(c):
        lop = ve_binh_chich(huong, c["giua"])
        m_them = lop[..., 3] > 0
        return lop, m_them, None, m_them

    return ao_co_ban(huong, anh_than, than, nhan, tay, KHAKI_CHICH, KHAKI_TOI, mau_co=KHAKI_CO, ve=ve)


def ao_thun_xam(huong: str, anh_than: np.ndarray, than: np.ndarray, nhan: np.ndarray, tay: dict, chan: dict) -> dict:
    """Thầy Lộc: áo thun xám thợ hồ cổ tròn tay ngắn, cổ và bo gấu đậm hơn một chút."""
    return ao_co_ban(huong, anh_than, than, nhan, tay, XAM_THUN, XAM_THUN_TOI, mau_co=XAM_THUN_TOI)


XAM_THUN, XAM_THUN_TOI = (148, 146, 144), (108, 106, 104)  # áo thun xám thợ hồ (Thầy Lộc)
REU_CA, REU_CA_SANG, REU_CA_TOI = (94, 122, 58), (124, 154, 82), (68, 90, 40)  # đồng phục công an xã #5E7A3A
REU_CA_QUAN, REU_CA_LY = (78, 102, 48), (104, 134, 66)  # quần công an xã cùng họ màu, đậm hơn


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

def chuan_hoa_goc_cheo(a: np.ndarray, ref: np.ndarray) -> np.ndarray:
    """Chuẩn hoá ảnh gốc hướng chéo: alpha nhị phân tại ngưỡng 128; cân bằng độ sáng vùng tối (viền, tóc) và quần xanh
    về phía nam-xuong.png để khi quay hướng không bị giật màu (AGENTS.md mục 3)."""
    ra = a.copy()
    m = ra[..., 3] >= 128
    ra[~m] = 0
    ra[m, 3] = 255
    lp = phan_lop(ra)
    lp_ref = phan_lop(ref)
    rgb = ra[..., :3].astype(np.float32)
    ps = np.linspace(0, 100, 101)
    for k in ("toi", "xanh"):
        sub = ra[lp[k], :3]
        sub_ref = ref[lp_ref[k], :3]
        if len(sub) == 0 or len(sub_ref) == 0:
            continue
        qs = np.percentile(sub, ps, axis=0)
        qs_ref = np.percentile(sub_ref, ps, axis=0)
        mapped = np.zeros_like(sub, dtype=np.float32)
        for c in range(3):
            u, idx = np.unique(qs[:, c], return_index=True)
            mapped[:, c] = np.interp(sub[:, c], u, qs_ref[idx, c])
        rgb[lp[k]] = mapped
    ra[..., :3] = np.round(np.clip(rgb, 0, 255)).astype(np.uint8)
    return ra


def nap_manh_vao_khung(ten: str, rx: float, ry: float, khung: Khung) -> np.ndarray:
    """Đọc mảnh đã ghi (PNG + toạ độ rig) trở lại khung nới."""
    im = Image.open(RA / ten).convert("RGBA")
    x0 = round(rx / khung.ti_le + khung.nx)
    y0 = round(ry / khung.ti_le + khung.ny)
    canvas = np.zeros((khung.h, khung.w, 4), dtype=np.uint8)
    canvas[y0:y0 + im.height, x0:x0 + im.width] = np.array(im)
    return canvas


def tao_ban_do_uon(m_src: np.ndarray, m_dst: np.ndarray, landmarks_s: list[float], landmarks_d: list[float],
                   center_shift_d: float, khung: Khung) -> tuple[np.ndarray, np.ndarray]:
    """Tạo bản đồ toạ độ ngược (ys_grid, xs_grid) theo dáng hình thể (silhouette-to-silhouette)."""
    H, W = khung.h, khung.w
    yd_grid, xd_grid = np.mgrid[0:H, 0:W].astype(np.float32)
    ls_s = np.array(landmarks_s, dtype=np.float32)
    ls_d = np.array(landmarks_d, dtype=np.float32)
    ys_grid = np.interp(yd_grid, ls_d, ls_s)
    below = yd_grid < ls_d[0]
    scale_top = (ls_s[1] - ls_s[0]) / (ls_d[1] - ls_d[0])
    ys_grid[below] = ls_s[0] + (yd_grid[below] - ls_d[0]) * scale_top
    above = yd_grid > ls_d[-1]
    scale_bot = (ls_s[-1] - ls_s[-2]) / (ls_d[-1] - ls_d[-2])
    ys_grid[above] = ls_s[-1] + (yd_grid[above] - ls_d[-1]) * scale_bot

    def trich_bien(mask, shift=0.0):
        left = np.zeros(H, dtype=np.float32)
        center = np.zeros(H, dtype=np.float32)
        right = np.zeros(H, dtype=np.float32)
        valid = np.zeros(H, dtype=bool)
        for y in range(H):
            xs = np.nonzero(mask[y])[0]
            if len(xs) > 0:
                left[y] = xs.min()
                right[y] = xs.max()
                center[y] = (xs.min() + xs.max()) / 2.0 + shift
                valid[y] = True
        valid_ys = np.nonzero(valid)[0]
        if len(valid_ys) == 0:
            left[:] = 0
            center[:] = W / 2
            right[:] = W
            return left, center, right
        all_ys = np.arange(H)
        left = np.interp(all_ys, valid_ys, left[valid_ys])
        center = np.interp(all_ys, valid_ys, center[valid_ys])
        right = np.interp(all_ys, valid_ys, right[valid_ys])
        sigma = 2.0
        return (ndimage.gaussian_filter1d(left, sigma),
                ndimage.gaussian_filter1d(center, sigma),
                ndimage.gaussian_filter1d(right, sigma))

    left_d, center_d, right_d = trich_bien(m_dst, center_shift_d)
    left_s, center_s, right_s = trich_bien(m_src, 0.0)

    ys_clamped = np.clip(ys_grid, 0, H - 1)
    left_s_grid = ndimage.map_coordinates(left_s, [ys_clamped], order=1, mode="nearest")
    center_s_grid = ndimage.map_coordinates(center_s, [ys_clamped], order=1, mode="nearest")
    right_s_grid = ndimage.map_coordinates(right_s, [ys_clamped], order=1, mode="nearest")

    left_d_grid = left_d[yd_grid.astype(int)]
    center_d_grid = center_d[yd_grid.astype(int)]
    right_d_grid = right_d[yd_grid.astype(int)]

    scale_left = (center_s_grid - left_s_grid) / np.maximum(1e-4, center_d_grid - left_d_grid)
    scale_right = (right_s_grid - center_s_grid) / np.maximum(1e-4, right_d_grid - center_d_grid)
    xs_left = center_s_grid + (xd_grid - center_d_grid) * scale_left
    xs_right = center_s_grid + (xd_grid - center_d_grid) * scale_right
    xs_grid = np.where(xd_grid <= center_d_grid, xs_left, xs_right)
    return ys_grid, xs_grid


def uon_manh(src_canvas: np.ndarray, ys_grid: np.ndarray, xs_grid: np.ndarray) -> np.ndarray:
    """Lấy mẫu ngược song tuyến tính trên màu đã nhân alpha, cắt gọn vùng đích để chạy nhanh."""
    H, W = src_canvas.shape[:2]
    ys_nz, xs_nz = np.nonzero(src_canvas[..., 3] > 0)
    if len(ys_nz) == 0:
        return np.zeros_like(src_canvas)
    ys0, ys1 = ys_nz.min() - 2, ys_nz.max() + 3
    xs0, xs1 = xs_nz.min() - 2, xs_nz.max() + 3
    y_mid = W // 2
    ys_col = ys_grid[:, y_mid]
    yd_valid = np.nonzero((ys_col >= ys0 - 5) & (ys_col <= ys1 + 5))[0]
    if len(yd_valid) == 0:
        return np.zeros_like(src_canvas)
    yd0 = max(0, yd_valid.min() - 2)
    yd1 = min(H, yd_valid.max() + 3)
    xs_slice = xs_grid[yd0:yd1]
    xd_valid = np.nonzero(((xs_slice >= xs0 - 5) & (xs_slice <= xs1 + 5)).any(axis=0))[0]
    if len(xd_valid) == 0:
        return np.zeros_like(src_canvas)
    xd0 = max(0, xd_valid.min() - 2)
    xd1 = min(W, xd_valid.max() + 3)

    sub_ys = ys_grid[yd0:yd1, xd0:xd1]
    sub_xs = xs_grid[yd0:yd1, xd0:xd1]
    src_a = src_canvas[..., 3].astype(np.float32) / 255.0
    src_pm = np.empty((H, W, 4), dtype=np.float32)
    src_pm[..., :3] = src_canvas[..., :3].astype(np.float32) * src_a[..., None]
    src_pm[..., 3] = src_a * 255.0
    sub_coords = np.array([sub_ys, sub_xs])
    sub_dst_pm = np.empty((yd1 - yd0, xd1 - xd0, 4), dtype=np.float32)
    for c in range(4):
        sub_dst_pm[..., c] = ndimage.map_coordinates(src_pm[..., c], sub_coords, order=1, mode="constant", cval=0.0)
    sub_dst_a = sub_dst_pm[..., 3] / 255.0
    sub_dst_rgb = np.where(sub_dst_a[..., None] > 1e-4, sub_dst_pm[..., :3] / np.maximum(sub_dst_a[..., None], 1e-4), 0.0)
    sub_dst = np.concatenate([np.clip(sub_dst_rgb, 0, 255), np.clip(sub_dst_pm[..., 3:], 0, 255)], axis=-1).round().astype(np.uint8)
    dst = np.zeros_like(src_canvas)
    dst[yd0:yd1, xd0:xd1] = sub_dst
    return dst

def lam_sach_toc_uon(warped: np.ndarray) -> np.ndarray:
    """Làm sạch tóc sau khi uốn: nối liền các khe hẹp (< 5 px), vá lỗ nhỏ trong tóc, bỏ đốm li ti, giữ viền liền mạch."""
    ra = warped.copy()
    alpha = ra[..., 3] >= 128
    if not alpha.any():
        return ra
    closed = ndimage.binary_closing(alpha, structure=dia(2))
    filled = ndimage.binary_fill_holes(closed)
    holes = filled & ~closed
    lbl_h, n_h = ndimage.label(holes)
    for i in range(1, n_h + 1):
        if (lbl_h == i).sum() < 60:
            closed[lbl_h == i] = True
    lbl_s, n_s = ndimage.label(closed)
    for i in range(1, n_s + 1):
        if (lbl_s == i).sum() < 35:
            closed[lbl_s == i] = False
    added = closed & ~alpha
    if added.any() and alpha.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~alpha, return_indices=True)
        ra[added, :3] = ra[iy[added], ix[added], :3]
    ra[..., 3] = np.where(closed, 255, 0).astype(np.uint8)
    return ra


# ---------- nón ----------

XANH_DAY_MU = (86, 132, 62)  # dải mũ rơm: sheet AI vẽ dải đỏ giống mũ của nhân vật có bản quyền, đổi sang xanh lá sẫm


def doi_day_mu(a: np.ndarray) -> np.ndarray:
    """Đổi dải đỏ của mũ rơm sang XANH_DAY_MU, giữ sáng tối: dải là px đỏ tươi (hue sát 0, bão hoà, sáng), nét viền
    nâu đỏ (hue lệch cam, tối hơn) giữ nguyên."""
    hsv = np.array(Image.fromarray(a[..., :3]).convert("HSV")).astype(np.float32)
    m = (a[..., 3] > 0) & ((hsv[..., 0] <= 6) | (hsv[..., 0] >= 245)) & (hsv[..., 1] > 110) & (hsv[..., 2] > 110)
    if not m.any():
        return a
    k = np.clip(hsv[..., 2] / np.percentile(hsv[..., 2][m], 90), 0.4, 1.1)[..., None]
    ra = a.copy()
    ra[m, :3] = np.clip(np.array(XANH_DAY_MU, np.float32) * k, 0, 255)[m].round().astype(np.uint8)
    return ra


def nhom_non(sheet: Path, so_hang: int) -> list[np.ndarray]:
    """Cắt tấm nón theo lưới 3 cột (2 hàng nón thường, 1 hàng khăn). Nón lá bỏ quai; khăn vòng lấp lỗ giữa; mũ lưỡi
    trai lấp lỗ sau mũ (khe quai cài) bằng màu tóc tối, vì qua khe chỉ thấy tóc; mũ rơm đổi dải đỏ sang xanh lá."""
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
        elif sheet.name == "sheet-mu-rom-bao-hiem.webp" and i < 3:
            a = doi_day_mu(a)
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
    # đồ bán
    "ao-thun-ca": ao_thun_ca, "ao-phong-tet": ao_phong_tet, "ao-so-mi-caro": ao_so_mi_caro,
    "ao-khoac-gio": partial(ao_khoac, mau=XANH_GIO, mau_toi=XANH_GIO_TOI, mau_sang=(240, 240, 236), duoi=(XANH_GIO_DUOI, 274)),
    "vay-hoa": vay_hoa, "quan-jean": partial(quan_dai, mau=JEAN, ly=JEAN_CHI), "quan-short-kaki": quan_short,
    "dep-to-ong": partial(giay_mau, mau=TRANG_DEP, mau_de=LO_DEP, lo=LO_DEP),
    "giay-the-thao": partial(giay_mau, mau=TRANG_GIAY, mau_de=XAM_DE, soc=DO_GIAY, mau_got=DO_GIAY),
    "ao-dai-tet": partial(ao_dai, mau=DO_TET, mai=True),
    # đồ riêng NPC Đồi Thông
    "ao-khoac-da-ngoai": partial(ao_khoac, mau=CAM_DA_NGOAI, mau_toi=CAM_DA_NGOAI_TOI, mau_sang=CAM_DA_NGOAI_TOI,
                                 trong=XANH_LA_AO, tui=True),
    "ao-len-tap-de": ao_len_tap_de,
    "ao-so-mi-bo": partial(ao_so_mi_tui, mau=BO, mau_sang=BO_SANG, mau_toi=BO_TOI),
    "ao-kiem-lam": partial(ao_so_mi_tui, mau=REU_KL, mau_sang=REU_KL, mau_toi=REU_KL_TOI, cau_vai=True, huy_hieu=True),
    "quan-kiem-lam": partial(quan_dai, mau=REU_QUAN_KL),
    "ao-khoac-hong-may-anh": partial(ao_khoac, mau=HONG_KHOAC, mau_toi=HONG_KHOAC_TOI, mau_sang=HONG_KHOAC_SANG, them=may_anh_lop),
    "ao-khoac-da-nau": partial(ao_khoac, mau=NAU_DA, mau_toi=NAU_DA_TOI, mau_sang=NAU_DA_SANG, trong=XAM_TRONG, ve_co="be"),
    # đồ riêng NPC động
    "ao-ba-lo-den-xich": ao_ba_lo_den_xich,
    "ao-so-mi-hoa-do": partial(ao_so_mi_hoa, vai_anh=tao_vai_hoa(DO_HOA_NEN, KEM_HOA, CAM_NHUY, XANH_LA), mau_nen=DO_HOA_NEN),
    "ao-so-mi-hoa-vang": partial(ao_so_mi_hoa, vai_anh=tao_vai_hoa(VANG_HOA_NEN, HONG_HOA, VANG_NHUY, XANH_LA), mau_nen=VANG_HOA_NEN),
    "ao-binh-chich": ao_binh_chich,
    "ao-thun-xam": ao_thun_xam,
    "ao-cong-an": partial(ao_so_mi_tui, mau=REU_CA, mau_sang=REU_CA_SANG, mau_toi=REU_CA_TOI, cau_vai=True, huy_hieu=False),
    "quan-cong-an": partial(quan_dai, mau=REU_CA_QUAN, ly=REU_CA_LY),
}
TOC_VE = {"toc-bui": toc_bui, "toc-bui-bac": partial(toc_bui, bac=True), "toc-no-hong": toc_no_hong}  # từ tóc đuôi ngựa
TOC_VE_NAM = {"toc-xoan": toc_xoan, "toc-mai-bang": toc_mai_bang, "dau-troc": toc_dau_troc}  # dáng theo tóc ngắn (nam), không dời
TOC_KHONG_VIEN_UON = {"dau-troc"}  # mảnh tóc không kẻ lại viền mép khi uốn sang hướng chéo (mép trán, cổ là chỗ nối)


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

    m_goc = {}
    landmarks_goc = {}
    for huong in ("xuong", "trai", "len"):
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
        for id_, ham in TOC_VE_NAM.items():
            manh = xuat(f"do/toc/{id_}-{huong}-dau.png", *ham(huong, anh, toc))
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
        # khăn rằn quàng cổ: món ô nón không có mảnh đầu (vẽ trên xương thân), không cắt tóc
        img_k, m_k, hoa_k = khan_ran_co(huong, than, nhan)
        do["non"]["khan-ran-co"] = {"than": xuat(f"do/non/khan-ran-co-{huong}-than.png", img_k, m_k, hoa=hoa_k),
                                    "che": DO_VE["khan-ran-co"][2], "anNen": DO_VE["khan-ran-co"][3]}
        dinh_toc = min(mon["dau"]["y"] for mon in do["toc"].values())
        for o in ("toc", "non"):
            for mon in do[o].values():  # món ô nón không có mảnh đầu: đỉnh lấy tóc cao nhất để bong bóng nói không đè tóc
                mon["dinh"] = mon["dau"]["y"] if "dau" in mon else dinh_toc
        rig["huong"][huong] = {
            "xuong": xuong,
            "thuTu": thu_tu,
            "tayCam": tay_cam,
            "banTay": khung.diem(*diem_khop(tay_ds[tay_cam][0], tren=False, sau=8)),
            "dinhDau": khung.diem(float((xs.min() + xs.max()) / 2), float(np.nonzero(dau_nen)[0].min())),
            "mat": mat,
            "do": do,
        }
        if huong in ("xuong", "len"):
            ys_dn, xs_dn = np.nonzero(dau_nen)
            nhan_lm = chia_than(anh_than, than)
            s_ys = np.nonzero(than & (nhan_lm == 1))[0]
            q_ys = np.nonzero(than & (nhan_lm == 2))[0]
            y_eo = float((s_ys.max() + q_ys.min()) / 2) if len(s_ys) and len(q_ys) else 294.0
            landmarks_goc[huong] = {
                "dau": {"top": float(ys_dn.min() + LE_TREN), "bottom": float(CAT_CO + LE_TREN),
                        "left": float(xs_dn.min() + LE_X), "right": float(xs_dn.max() + LE_X), "cx": float(NEO[0] + LE_X)},
                "than": [float(CAT_CO + LE_TREN), float(y_eo + LE_TREN), float(np.nonzero(than)[0].max() + LE_TREN)],
            }
            m_goc[huong] = {
                "than": khung.dat(anh, than)[..., 3] > 0,
                "dau": khung.dat(anh, dau_nen)[..., 3] > 0,
            }
            for ten in ("tayA", "tayB", "chanA", "chanB"):
                m_goc[huong][ten] = khung.dat(anh, m[ten])[..., 3] > 0
                ys_l = np.nonzero(m[ten])[0]
                landmarks_goc[huong][ten] = [float(ys_l.min() + LE_TREN), float(ys_l.max() + LE_TREN)]
    for huong in ("xuong-trai", "len-trai"):
        src_huong = "xuong" if huong == "xuong-trai" else "len"
        anh = np.array(Image.open(VAO / f"nam-{huong}.png").convert("RGBA"))
        anh = chuan_hoa_goc_cheo(anh, goc_xuong)
        m = tach(anh, huong)
        than, dau = m["than"], m["dau"]
        da_than_rows = [((phan_lop(anh)["da"] & than)[y].sum(), y) for y in range(CAT_CO + 1, CAT_CO + 16)]
        _, y_mau = max(da_than_rows)
        co_cot = np.zeros(anh.shape[1], bool)
        co_cot[np.nonzero(phan_lop(anh)["da"][y_mau] & than[y_mau])[0]] = True
        anh_than = anh.copy()
        keo_dai_len(anh_than, than, y_mau, CAT_CO - 18, co_cot)
        tay_truoc = m["tayB"] if huong == "xuong-trai" else m["tayA"]
        than = ve_lai_than_cheo(anh_than, than, tay_truoc, huong)
        anh_chan = anh.copy()
        for ten in ("chanA", "chanB"):
            y_dau = np.nonzero(m[ten])[0].min()
            keo_dai_len(anh_chan, m[ten], y_dau + 7, y_dau - 16)
        chan = {"chanA": (m["chanA"], 1.0), "chanB": (m["chanB"], 1.0)}
        tay_ds = {"tayA": (m["tayA"], 1.0), "tayB": (m["tayB"], 1.0)}
        if huong == "xuong-trai":
            thu_tu = ["chanA", "chanB", "tayA", "than", "tayB", "dau"]
            tay_cam = "tayB"
        else:
            thu_tu = ["chanA", "chanB", "tayB", "than", "tayA", "dau"]
            tay_cam = "tayA"
        xuong = {}
        do = {o: {} for o in ("toc", "ao", "quan", "dep", "non")}
        nhan = chia_than(anh_than, than)
        vung_ao = than & (nhan == 1)
        xuong["than"] = xuat(f"than/{huong}-than.png", than_tran(anh_than, than, nhan, mau_da), than, khop=khung.diem(NEO[0], 330.0))
        for o, bang, so in (("ao", AO, 1), ("quan", QUAN, 2)):
            vai = than & (nhan == so)
            for id_, (_, mau) in bang.items():
                src = anh_than if mau is None else doi_mau(anh_than, vai, mau)
                do[o][id_] = {"than": xuat(f"do/{o}/{id_}-{huong}-than.png", src, vai, noi=vung_ao if o == "quan" else None)}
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
        anh_dau = anh.copy()
        mat = {}
        may = long_may(anh, huong)
        toc = mat_na_toc(anh, TOC_Y_MAX["nam"], dia_r=3 if huong == "xuong-trai" else 4) & ~may & dau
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
        khop_dau = (NEO[0], float(CAT_CO))
        xuong["dau"] = xuat(f"than/{huong}-dau.png", troc, dau_nen, noi=co, khop=khung.diem(*khop_dau))
        do["toc"]["toc-ngan"] = {"dau": xuat(f"do/toc/toc-ngan-{huong}-dau.png", anh, toc)}

        ys_dn_d, xs_dn_d = np.nonzero(dau_nen)
        m_than_d = khung.dat(anh, than)[..., 3] > 0
        s_ys_d = np.nonzero(than & (nhan == 1))[0]
        q_ys_d = np.nonzero(than & (nhan == 2))[0]
        y_eo_d = float((s_ys_d.max() + q_ys_d.min()) / 2) if len(s_ys_d) and len(q_ys_d) else 292.0
        lm_than_d = [float(CAT_CO + LE_TREN), float(y_eo_d + LE_TREN), float(np.nonzero(than)[0].max() + LE_TREN)]

        head_skull_cx = 176.0 if huong == "xuong-trai" else 175.0
        head_face_cx = 144.0 if huong == "xuong-trai" else 179.0
        torso_shift = -11.0 if huong == "xuong-trai" else 4.0

        lm_dau_s = landmarks_goc[src_huong]["dau"]
        scale_y_head = (lm_dau_s["bottom"] - lm_dau_s["top"]) / (CAT_CO + LE_TREN - (ys_dn_d.min() + LE_TREN))
        H_k, W_k = khung.h, khung.w
        yd_grid, xd_grid = np.mgrid[0:H_k, 0:W_k].astype(np.float32)
        ys_head = lm_dau_s["top"] + (yd_grid - (ys_dn_d.min() + LE_TREN)) * scale_y_head
        yg = yd_grid - LE_TREN
        t_blend = np.clip((yg - 70.0) / 80.0, 0.0, 1.0)
        t_blend = 0.5 * (1.0 - np.cos(t_blend * np.pi))
        cx_d_grid = head_skull_cx + LE_X + t_blend * (head_face_cx - head_skull_cx)
        scale_left = (lm_dau_s["cx"] - lm_dau_s["left"]) / np.maximum(1e-4, cx_d_grid - (xs_dn_d.min() + LE_X))
        scale_right = (lm_dau_s["right"] - lm_dau_s["cx"]) / np.maximum(1e-4, (xs_dn_d.max() + LE_X) - cx_d_grid)
        xs_head = np.where(xd_grid <= cx_d_grid, lm_dau_s["cx"] + (xd_grid - cx_d_grid) * scale_left,
                           lm_dau_s["cx"] + (xd_grid - cx_d_grid) * scale_right)
        warp_maps = {
            "dau": (ys_head, xs_head),
            "than": tao_ban_do_uon(m_goc[src_huong]["than"], m_than_d, landmarks_goc[src_huong]["than"], lm_than_d, torso_shift, khung),
        }
        for limb in ("tayA", "tayB", "chanA", "chanB"):
            m_l_d = khung.dat(anh, m[limb])[..., 3] > 0
            ys_l_d = np.nonzero(m[limb])[0]
            lm_l_d = [float(ys_l_d.min() + LE_TREN), float(ys_l_d.max() + LE_TREN)]
            warp_maps[limb] = tao_ban_do_uon(m_goc[src_huong][limb], m_l_d, landmarks_goc[src_huong][limb], lm_l_d, 0.0, khung)

        for o in ("toc", "ao", "quan", "dep", "non"):
            for id_, mon_src in rig["huong"][src_huong]["do"][o].items():
                if id_ in do[o]:
                    continue
                mon_dst = {}
                for ten_b, b_data in mon_src.items():
                    if ten_b in ("che", "anNen", "tocHien", "dinh"):
                        continue
                    if ten_b not in warp_maps:
                        continue
                    c_src = nap_manh_vao_khung(b_data["anh"], b_data["x"], b_data["y"], khung)
                    w_p = uon_manh(c_src, *warp_maps[ten_b])
                    orig_a = c_src[..., 3]
                    if len(np.unique(orig_a[orig_a > 0])) <= 2:
                        w_p[..., 3] = np.where(w_p[..., 3] >= 128, 255, 0)
                    if o == "toc":
                        w_p = lam_sach_toc_uon(w_p)
                    # mảnh có mép nối mặt, cổ (đầu trọc) đã kẻ viền ngoài trong ảnh: không kẻ lại viền ở mép trong khi uốn
                    a_manh, _ = lam_manh(w_p, np.ones(w_p.shape[:2], bool) if id_ in TOC_KHONG_VIEN_UON else None)
                    ten_out = f"do/{o}/{id_}-{huong}-{ten_b}.png"
                    x_rig, y_rig = luu_manh(a_manh, khung, ten_out)
                    mon_dst[ten_b] = {"anh": ten_out, "x": x_rig, "y": y_rig}
                    if o == "non" and ten_b == "dau":
                        mon_dst["tocHien"] = vung_toc_hien(a_manh[..., 3] >= 128, khung)
                if "che" in mon_src:
                    mon_dst["che"] = mon_src["che"]
                if "anNen" in mon_src:
                    mon_dst["anNen"] = mon_src["anNen"]
                do[o][id_] = mon_dst

        dinh_toc = min(mon["dau"]["y"] for mon in do["toc"].values())
        for o in ("toc", "non"):
            for mon in do[o].values():
                mon["dinh"] = mon["dau"]["y"] if "dau" in mon else dinh_toc

        ys_dau_all, xs_dau_all = np.nonzero(dau)
        rig["huong"][huong] = {
            "xuong": xuong,
            "thuTu": thu_tu,
            "tayCam": tay_cam,
            "banTay": khung.diem(*diem_khop(tay_ds[tay_cam][0], tren=False, sau=8)),
            "dinhDau": khung.diem(float((xs_dau_all.min() + xs_dau_all.max()) / 2), float(np.nonzero(dau_nen)[0].min())),
            "mat": mat,
            "do": do,
        }
    rig["huong"] = {h: rig["huong"][h] for h in ("xuong", "xuong-trai", "trai", "len-trai", "len")}
    for gioi, tp in MAC_DINH.items():
        anh_xem(rig, tp).save(RA / f"xem-{gioi}.png")
    (RA / "rig.json").write_text(json.dumps(rig, ensure_ascii=False, indent=1), encoding="utf-8")
    anh_chuan(rig)
    anh_npc(rig)
    anh_do_ban(rig)


# ---------- ghép ảnh tĩnh (ảnh chọn nhân vật, ảnh duyệt chuẩn) ----------

KHUNG_GHEP = (130, 140, 64, 128)  # khung ghép (px thế giới): rộng, cao, neo chân x, y


def ghep(rig: dict, tp: dict, huong: str = "xuong") -> Image.Image:
    """Nhân vật tư thế đứng ghép đúng luật của rig (lớp sau chân, thứ tự xương và lớp, ô bị che, ảnh nền bị ẩn, tóc
    cắt dưới vành nón) ở độ phân giải mảnh, khung KHUNG_GHEP; hướng phải là lật hướng trái."""
    h_key = huong.replace("-phai", "-trai").replace("phai", "trai")
    h = rig["huong"][h_key]
    don_vi = rig["tiLeAnh"]  # px thế giới mỗi px ảnh mảnh
    w, cao, nx, ny = KHUNG_GHEP
    cv = Image.new("RGBA", (round(w / don_vi), round(cao / don_vi)), (0, 0, 0, 0))
    goc = (round(nx / don_vi), round(ny / don_vi))
    mon = {o: h["do"][o][i] for o, i in tp.items() if i and i in h["do"][o]}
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
    if "phai" in huong:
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
HUONG_8 = [("xuong", "xuống"), ("xuong-trai", "xuống trái"), ("trai", "trái"), ("len-trai", "lên trái"),
           ("len", "lên"), ("len-phai", "lên phải"), ("phai", "phải"), ("xuong-phai", "xuống phải")]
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
    """nhan-vat/xem/nhan-vat-chuan.png: trái là các bộ đồ x 8 hướng đúng cỡ trong game (người cao khoảng 57 ô map, mỗi ô
    S_GAME px, thu mịn), phải là nam, nữ mặc định 8 hướng phóng to (1 px ảnh mảnh = 1 px, đúng nét ảnh gốc)."""
    k = S_GAME / O_MAP * rig["tiLeAnh"]  # px ảnh chuẩn mỗi px ảnh mảnh ở cỡ trong game
    f = font_chuan(18)
    nho = [[thu(ghep(rig, tp, hg), k) for hg, _ in HUONG_8] for _, tp in CHUAN]
    to = [[ghep(rig, tp, hg) for hg, _ in HUONG_8] for _, tp in CHUAN[:2]]
    hop = np.array([a.getchannel("A").getbbox() for hang in to for a in hang])
    cat = (int(hop[:, 0].min()) - 12, int(hop[:, 1].min()) - 12, int(hop[:, 2].max()) + 12, int(hop[:, 3].max()) + 12)
    to = [[a.crop(cat) for a in hang] for hang in to]  # cắt chung sát mọi hình phóng to
    cw, ch = nho[0][0].size
    tw, th = to[0][0].size
    nhan_w, dau_h, le = 170, 64, 24
    trai_w = nhan_w + cw * len(HUONG_8)
    w = le + trai_w + le + tw * len(HUONG_8) + le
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
    for j, (_, ten) in enumerate(HUONG_8):
        d.text((le + nhan_w + j * cw + 4, y0 - 22), ten, font=f, fill=CHU_CHUAN)
        d.text((le + trai_w + le + j * tw + 4, y0 - 22), ten, font=f, fill=CHU_CHUAN)
    for i, hang in enumerate(to):
        for j, anh in enumerate(hang):
            cv.alpha_composite(anh, (le + trai_w + le + j * tw, y0 + i * th))
    ra = NHAN_VAT / "xem" / "nhan-vat-chuan.png"
    cv.save(ra)
    print(f"-> {ra.relative_to(NHAN_VAT.parent)} {cv.size}")


def anh_npc(rig: dict) -> None:
    """npc/xem/npc-trang-phuc.png: mọi NPC trong npc/du-lieu.json và npc/npc-dong.json mặc bộ `tp` của mình, mỗi NPC một ô: tên, vai, 8 hướng
    đúng cỡ trong game (S_GAME px mỗi ô map) và hướng xuống, xuống-trái phóng to (1 px ảnh mảnh = 1 px); 2 NPC một hàng."""
    npc = json.loads((NPC / "du-lieu.json").read_text(encoding="utf-8"))
    npc_dong = json.loads((NPC / "npc-dong.json").read_text(encoding="utf-8"))["nhanVat"]
    ds_npc = list(npc.values()) + list(npc_dong.values())
    k = S_GAME / O_MAP * rig["tiLeAnh"]
    f, f_nho = font_chuan(18), font_chuan(14)
    o = [(v["ten"], v.get("vai", ""), [ghep(rig, v["tp"], hg) for hg, _ in HUONG_8]) for v in ds_npc]
    hop = np.array([a.getchannel("A").getbbox() for *_, hang in o for a in hang])
    cat = (int(hop[:, 0].min()) - 8, int(hop[:, 1].min()) - 8, int(hop[:, 2].max()) + 8, int(hop[:, 3].max()) + 8)
    nho = [[thu(a, k) for a in hang] for *_, hang in o]
    to = [[hang[0].crop(cat), hang[1].crop(cat)] for *_, hang in o]
    cw, ch = nho[0][0].size
    tw, th = to[0][0].size
    nhan_w, le = 190, 24
    o_w = nhan_w + cw * len(HUONG_8) + 2 * tw + le
    o_h = max(ch, th) + 8
    so_cot = 2
    so_hang = -(-len(o) // so_cot)
    cv = Image.new("RGBA", (le + so_cot * o_w, le + 40 + so_hang * o_h + le), NEN_CHUAN)
    d = ImageDraw.Draw(cv)
    d.text((le, le), f"NPC mặc bộ tp (npc/du-lieu.json và npc/npc-dong.json): 8 hướng cỡ trong game ({S_GAME} px mỗi ô map), xuống và xuống-trái "
                     "phóng to (1 px ảnh mảnh = 1 px)", font=f, fill=CHU_CHUAN)
    for i, (ten, vai, _) in enumerate(o):
        x0, y0 = le + (i % so_cot) * o_w, le + 40 + (i // so_cot) * o_h
        d.text((x0, y0 + o_h // 2 - 22), ten, font=f, fill=CHU_CHUAN)
        d.text((x0, y0 + o_h // 2 + 2), vai, font=f_nho, fill=CHU_CHUAN)
        for j, anh in enumerate(nho[i]):
            cv.alpha_composite(anh, (x0 + nhan_w + j * cw, y0 + o_h - ch - 8))
        for j, anh in enumerate(to[i]):
            cv.alpha_composite(anh, (x0 + nhan_w + cw * len(HUONG_8) + j * tw, y0))
    ra = NPC / "xem" / "npc-trang-phuc.png"
    ra.parent.mkdir(exist_ok=True)
    cv.save(ra)
    print(f"-> {ra.relative_to(NPC.parent)} {cv.size}")


def anh_do_ban(rig: dict) -> None:
    """nhan-vat/xem/do-ban.png: mọi món có giá trong vat-pham/du-lieu.json mục do (đồ bán cho người chơi), mỗi món một
    ô: tên, giá, 8 hướng đúng cỡ trong game mặc trên nam mặc định, rồi nam hướng xuống và nữ hướng xuống-trái phóng to (1 px
    ảnh mảnh = 1 px) để thấy món nào cũng mặc được cho cả hai; 3 món một hàng."""
    do = json.loads((VAT_PHAM / "du-lieu.json").read_text(encoding="utf-8"))["do"]
    ten = {m["id"]: m["ten"] for ds in rig["tuDo"].values() for m in ds}
    o_cua = {m["id"]: o for o, ds in rig["tuDo"].items() for m in ds}
    ban = [(i, v["gia"]) for i, v in do.items() if v.get("gia")]
    k = S_GAME / O_MAP * rig["tiLeAnh"]
    f, f_nho = font_chuan(18), font_chuan(14)
    o = [([ghep(rig, {**MAC_DINH["nam"], o_cua[i]: i}, hg) for hg, _ in HUONG_8],
          ghep(rig, {**MAC_DINH["nu"], o_cua[i]: i}, "xuong-trai")) for i, _ in ban]
    hop = np.array([a.getchannel("A").getbbox() for hang, nu in o for a in (*hang, nu)])
    cat = (int(hop[:, 0].min()) - 8, int(hop[:, 1].min()) - 8, int(hop[:, 2].max()) + 8, int(hop[:, 3].max()) + 8)
    nho = [[thu(a, k) for a in hang] for hang, _ in o]
    to = [[hang[0].crop(cat), nu.crop(cat)] for hang, nu in o]
    cw, ch = nho[0][0].size
    tw, th = to[0][0].size
    nhan_w, le = 170, 24
    o_w = nhan_w + cw * len(HUONG_8) + 2 * tw + le
    o_h = max(ch, th) + 8
    so_cot = 3
    so_hang = -(-len(o) // so_cot)
    cv = Image.new("RGBA", (le + so_cot * o_w, le + 40 + so_hang * o_h + le), NEN_CHUAN)
    d = ImageDraw.Draw(cv)
    d.text((le, le), f"Đồ bán (vat-pham/du-lieu.json mục do có giá): 8 hướng cỡ trong game ({S_GAME} px mỗi ô map) trên nam, "
                     "nam xuống và nữ xuống-trái phóng to (1 px ảnh mảnh = 1 px)", font=f, fill=CHU_CHUAN)
    for n, (i, gia) in enumerate(ban):
        x0, y0 = le + (n % so_cot) * o_w, le + 40 + (n // so_cot) * o_h
        d.text((x0, y0 + o_h // 2 - 22), ten[i], font=f, fill=CHU_CHUAN)
        d.text((x0, y0 + o_h // 2 + 2), f"{gia} xu, ô {o_cua[i]}", font=f_nho, fill=CHU_CHUAN)
        for j, anh in enumerate(nho[n]):
            cv.alpha_composite(anh, (x0 + nhan_w + j * cw, y0 + o_h - ch - 8))
        for j, anh in enumerate(to[n]):
            cv.alpha_composite(anh, (x0 + nhan_w + cw * len(HUONG_8) + j * tw, y0))
    ra = NHAN_VAT / "xem" / "do-ban.png"
    cv.save(ra)
    print(f"-> {ra.relative_to(NHAN_VAT.parent)} {cv.size}")

if __name__ == "__main__":
    xu_ly()
