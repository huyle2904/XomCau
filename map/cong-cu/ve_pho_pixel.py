"""Vẽ lại Phố Cầu Son thành pixel thật (1 ô = 1 px), giữ đúng bố cục ảnh mềm đã duyệt.

Mốc bố cục: map/pho-cau-son/nguon/pho-cau-son-duyet.webp (ảnh GPT mềm 1659x948 người dùng đã duyệt).
Ảnh mềm chia 16 mảnh 512x341 ô chồng mép (cột 0, 382, 765, 1147; hàng 0, 202, 405, 607).
Mỗi mảnh phóng x3 nearest, đưa GPT Image 2 vẽ lại thành pixel kèm 2 ảnh tham chiếu cùng tỉ lệ
(sông Bến Cây Gạo; sân làng Bến Cây Gạo có thêm nhà ống cà phê của thư viện), lời nhắc ở `LOI_NHAC`.
Ảnh AI bắt lưới đều 3 px mỗi ô, mỗi ô lấy màu đa số sau khi ánh xạ Lab về bảng màu chung, bỏ ô lẻ,
lưu `nguon/pixel/o-<hàng>-<cột>.png` (ảnh màu chỉ số, 1 ô = 1 px); ghép 16 mảnh bằng đường nối ít khác nhất
trong phần chồng mép (nối các mảnh trong hàng trước, rồi nối các hàng).
Gạch lát đỏ cam và mặt nước vẽ lại bằng code trên toàn ảnh ghép (mỗi mảnh AI tô gạch, nước một tông khác nhau,
gạch loang lổ, sông có vệt tím): vùng gạch, vùng nước lấy từ ảnh mềm (màu, mở hình thái, bỏ vùng nhỏ), ô của ảnh ghép
trong vùng (nới 3 ô) mà mang màu gạch hay màu nước thì vẽ lại, vật trên đó (đèn, ghế, cây, sen, thuyền) giữ nguyên;
viền gạch dựng quanh đá lát vòng hồ, vòng đài và bóng đổ trên gạch cũng lấy chỗ từ ảnh mềm.
Sau đó bỏ nét giống Bến Dừa: thay vùng vật cũ bằng mảnh xoá (nguon/va/), đổi màu dãy nhà, vẽ cây thư viện sau dãy nhà.
Ghi `nguon/pho-cau-son-pixel.png`.

Lệnh (chạy trong map/cong-cu, sau thu_vien.py):
  python ve_pho_pixel.py vao <thư mục tạm ngoài repo>   ảnh vào cho AI vẽ lại mảnh (o-<hàng>-<cột>-vao.png, 2 ảnh tham chiếu)
  python ve_pho_pixel.py bat <thư mục ảnh AI> [h-c ...]   bắt lưới ảnh AI o-<hàng>-<cột>.png thành nguon/pixel/
  python ve_pho_pixel.py vao-xoa <thư mục tạm>           ảnh vào cho AI xoá vật (LOI_NHAC_XOA)
  python ve_pho_pixel.py bat-xoa <thư mục ảnh AI> [h-c]  bắt lưới mảnh xoá thành nguon/va/
  python ve_pho_pixel.py                                  ghép, in độ lệch từng mảnh
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from chung import BANG, BANG_LAB, PHO_CAU_SON, M, _lab
from duong_dan import MAP
from thu_vien import lay_thu_vien

NGUON = PHO_CAU_SON / "nguon"
MEM = NGUON / "pho-cau-son-duyet.webp"
MANH = NGUON / "pixel"
DICH = NGUON / "pho-cau-son-pixel.png"
COT = [0, 382, 765, 1147]
HANG = [0, 202, 405, 607]
W, H = 512, 341   # ô mỗi mảnh
K = 3             # px ảnh AI mỗi ô
LOI_NHAC = (
    "Redraw Image 1 as crisp true pixel art in exactly the art style and pixel size of Image 2 and Image 3. "
    "Keep the exact same composition: every object (buildings, windows, shop goods, trees, bushes, flowers, benches, "
    "lamp posts, railings, boats, bridges, vehicles, water edges, paving borders) stays at exactly the same position, "
    "shape and size as in Image 1, with the same colors and details. Do not add or remove anything, no people, no text, "
    "no letters. The canvas is a grid of 512 x 341 square blocks, each block 3 x 3 px; every block is one flat color. "
    "Hard edges, no anti-aliasing, no gradients, no blur. Dark warm brown 1-block outlines (#3F2E2B) around objects, "
    "each color area shaded with 2-3 flat tones, lighter on top. Water flat bright blue (#3CBBF0) with a clear darker "
    "shore line and short white horizontal ripple dashes. Roof tiles, bricks, paving stones and grass drawn as clean "
    "pixel tiles with 2-3 tones like Image 2 and Image 3. "
    "Style: top-down 3/4 view pixel art game map, Vietnamese town square, bright warm daytime."
)
# Nâu đen viền GUI không dùng cho cảnh: viền và mảng tối của cảnh là nâu than.
DOI_MAU = {"#2A1A14": "#362824"}
# Màu AI tô gạch lát và mặt nước (kể cả vệt tím AI vẽ ở mép sông): ô mang màu này trong vùng gạch, nước thì vẽ lại.
MAU_GACH = ["#C4623D", "#A84F33", "#D94935", "#D9774E", "#F66335", "#EE9A6A", "#E63A22", "#AD2E21"]
MAU_NUOC = ["#21BDFB", "#0EA7EA", "#098CD1", "#0770B1", "#3CBBF0", "#5DC7FD", "#3299C7", "#B2E7F7", "#135378",
            "#B253D6", "#AB3C82"]
MAU_GON = ["#F6F2E8", "#FFFFFF", "#D7D5D4", "#B2E7F7"]  # gợn trắng AI vẽ: chấm nhỏ trong nước thì thành nước
# Gạch xếp so le, viên 10x5 ô cộng mạch 1 ô (đúng cỡ gạch ảnh mềm); 3 tông: mặt, viên sẫm và mạch, vệt sáng đầu viên;
# vữa sẫm chỉ cho viền gạch dựng và bóng đổ. Tông trung bình gần màu gạch ảnh mềm (208,106,68), không nâu sẫm hơn.
GACH = {"dai": 11, "cao": 6, "lech": 5, "mat": "#D9774E", "sam": "#C4623D", "sang": "#EE9A6A", "vua": "#A84F33",
        "ti_sam": 0.22, "ti_sang": 0.22, "dai_sang": 7}
# Nước theo màu ảnh mềm: hồ và bồn đài (24,184,252) gần #21BDFB, sông (1,166,245) gần #0EA7EA; dải tối dưới bờ.
NUOC = {"ho": ("#21BDFB", "#0EA7EA"), "song": ("#0EA7EA", "#098CD1"), "mep_duoi": "#B2E7F7",
        "gon": ("#F6F2E8", "#B2E7F7"), "o_moi_gon": 650}

# Bỏ nét giống Bến Dừa (tai-lieu/tham-khao/ben-dua/so-sanh-khac-biet.md): mảnh xoá nguon/va/ (GPT xoá liễu, cây tán tròn, đèn xanh
# rêu, ghế), chỉ lấy trong HOP_XOA; vật mới là vật thư viện do dung_pho_cau_son.py đặt (`vatThuVien`), cây sau dãy nhà vẽ vào nền.
VA = NGUON / "va"
LOI_NHAC_XOA = (
    "Edit Image 1, a crisp pixel-art top-down game map tile drawn on a grid of 3 x 3 px blocks (every block one flat color). "
    "Redraw it exactly: same composition, same 3 x 3 px block grid, same colors, and every building, shop front, potted plant, "
    "flower bush, flower bed, white planter box, paving stone, brick, curb, road marking, vehicle, water edge, lotus leaf, chain "
    "railing, boat and bus shelter in exactly the same place and shape. The only change: completely REMOVE every tree (weeping "
    "willow trees and round leafy trees with small fruits, including trees growing in planter boxes: keep the empty planter box "
    "with soil), every dark green lamp post with yellow lanterns, and every park bench that stands in the open. Where each removed "
    "object was, continue the surrounding ground seamlessly as if it had never been there: bright green grass with small darker "
    "tufts, beige stone paving tiles following the curved edges, orange-red brick paving in the same brick pattern, grey asphalt, "
    "the same curbs, and the parts of buildings that were hidden behind trees. Hard pixel edges, no anti-aliasing, no blur, no new "
    "objects, no people, no text."
)
# Hộp xoá [x0, y0, x1, y1] ô (gồm mép) theo mảnh (hàng, cột) chứa trọn vật; dải cỏ sau nhà cắt ở thân nhà; giữ chậu hoa đỏ,
# cây cam lùn mép trái; bồn cỏ bến xe lấy ở (2, 3) vì (1, 3) xoá mất bồn.
HOP_XOA = {
    (0, 0): [[0, 0, 479, 243]],
    (0, 1): [[480, 0, 789, 243]],
    (0, 2): [[790, 0, 1159, 243]],
    (0, 3): [[1160, 0, 1658, 243]],
    (1, 0): [[77, 293, 214, 431], [86, 254, 154, 372], [374, 253, 442, 371], [189, 344, 221, 438], [0, 292, 100, 432]],
    (1, 1): [[624, 292, 755, 430], [528, 322, 592, 371], [663, 256, 731, 374]],
    (1, 2): [[1158, 404, 1220, 455], [951, 257, 1019, 375], [816, 363, 848, 457], [1165, 301, 1263, 413]],
    (1, 3): [[1264, 325, 1405, 418], [1228, 257, 1296, 375], [1546, 257, 1614, 375], [1402, 350, 1434, 444],
             [1580, 238, 1658, 435], [1411, 405, 1481, 457]],
    (2, 0): [[101, 603, 133, 697], [0, 478, 112, 599], [0, 599, 95, 619], [57, 429, 89, 523]],
    (2, 1): [[783, 593, 815, 687]],
    (2, 2): [[1001, 645, 1064, 696], [1143, 645, 1205, 696], [948, 482, 980, 576]],
    (2, 3): [[1264, 419, 1405, 481], [1254, 483, 1286, 577], [1382, 483, 1414, 577]],
    (3, 0): [[83, 622, 215, 784], [250, 645, 384, 791], [221, 717, 284, 767], [139, 759, 198, 809], [104, 729, 136, 823],
             [0, 680, 110, 830]],
    (3, 1): [[603, 642, 735, 783], [584, 717, 648, 768], [707, 763, 770, 812], [456, 677, 488, 771], [550, 732, 582, 826]],
    (3, 2): [[943, 741, 1004, 791], [906, 729, 938, 823]],
    (3, 3): [[1560, 677, 1629, 732], [1408, 753, 1469, 801], [1315, 629, 1383, 747], [1374, 730, 1406, 824],
             [1536, 732, 1568, 826], [1570, 625, 1658, 846]],
}
NGUONG_XOA = 14   # Lab trung bình 5x5 giữa mảnh xoá và ảnh pixel: hơn thế là chỗ vật đã xoá
# Nhịp màu dãy nhà (Bến Dừa: dãy vàng mái đỏ đều): đổi tường vàng, mái đỏ thành ngói âm dương (rãnh 4 ô, rêu); Cub đỏ thành vàng.
# Chỉ đổi ô mang màu trong bảng đổi, trong hộp.
TUONG_VANG = {"#F9D78A": 0, "#F0C254": 1, "#F0BE59": 1, "#E7AC1F": 2, "#E5A14D": 2}
MAU_TUONG = {"ngoc": ("#86E3D8", "#3FCDC4", "#22AEB0"), "hong": ("#F1B274", "#EE9A6A", "#D9774E")}
NGOI_DO = {"#F66335": 0, "#E63A22": 1, "#D94935": 1, "#C4623D": 1, "#AD2E21": 2, "#A84F33": 2}
MAU_MAI = {"nau": ("#A84F33", "#804F2B", "#603820", "#382517"), "xam": ("#A1A09B", "#878378", "#69675D", "#44473A"),
           "ngoc": ("#3FCDC4", "#22AEB0", "#138A93", "#135378")}
REU = "#5E8727"
DOI_TUONG = [([126, 128, 404, 240], "hong"),   # quán gốm
             ([596, 100, 754, 240], "ngoc"),   # tiệm áo
             ([1026, 2, 1214, 240], "hong")]   # chung cư
# (hộp, màu, rãnh ngói, tỉ lệ rêu, hạt)
DOI_MAI = [([133, 78, 402, 129], "nau", True, 0.04, 1),     # quán gốm
           ([750, 94, 864, 136], "nau", True, 0.04, 2),     # tiệm thú cưng
           ([883, 71, 1014, 109], "xam", True, 0.02, 3),    # nhà cửa cuốn
           ([1303, 64, 1562, 102], "nau", True, 0.04, 4),   # showroom
           ([1300, 146, 1566, 180], "ngoc", False, 0, 0)]   # dải biển showroom
CUB_DO = {"#F66335": "#F9D78A", "#E63A22": "#F0BE59", "#D94935": "#F0BE59", "#AD2E21": "#E7AC1F"}
XE_DO = [[1300, 244, 1362, 282], [1458, 696, 1512, 736]]
# Cây sau dãy nhà: vật thư viện vẽ vào nền, chỉ lên ô cỏ liền mép trên (nhà, chậu che gốc); (id, x, y chân, lật).
CAY_NEN = [("cay-sau", 80, 100, False), ("cay-bang", 34, 178, False), ("cay-sau-2", 205, 72, True), ("cay-bang", 365, 78, True),
           ("cay-sau", 590, 86, False), ("bang-lang-2", 745, 92, False), ("cay-sau-2", 870, 140, False),
           ("cay-bang", 950, 74, False), ("bang-lang", 1258, 172, False), ("cay-bang", 1420, 70, True),
           ("cay-sau", 1600, 110, True), ("bang-lang-2", 1630, 228, False)]
MAU_CO = ["#60BC29", "#49A836", "#309533", "#17773E", "#81D327", "#247920", "#ACE223", "#77C947", "#98D83E", "#F7E82A"]


def anh_mem():
    return Image.open(MEM).convert("RGB")


def ten(h, c):
    return f"o-{h}-{c}"


def x3(anh):
    """Phóng x3 nearest vào khung 1536x1024 (thừa 1 hàng trắng dưới)."""
    out = Image.new("RGB", (W * K, 1024), (255, 255, 255))
    out.paste(anh.resize((anh.width * K, anh.height * K), Image.Resampling.NEAREST), (0, 0))
    return out


def vao(tam):
    tam.mkdir(parents=True, exist_ok=True)
    mem = anh_mem()
    for h, y in enumerate(HANG):
        for c, x in enumerate(COT):
            x3(mem.crop((x, y, x + W, y + H))).save(tam / f"{ten(h, c)}-vao.png")
    ben = Image.open(MAP / "ben-ong-ba" / "xem" / "map-toan-canh.png").convert("RGBA")
    x3(ben.crop((480, 523, 480 + W, 523 + H)).convert("RGB")).save(tam / "tham-chieu-song.png")
    import json
    tv = json.loads((MAP / "thu-vien" / "vat.json").read_text(encoding="utf-8"))
    at = Image.open(MAP / "thu-vien" / "vat.png").convert("RGBA")
    san = ben.crop((150, 130, 150 + W, 130 + H))
    x, y, w, hh = tv["nha-ong-ca-phe"]["khung"][0]
    san.alpha_composite(at.crop((x, y, x + w, y + hh)), (300, 10))
    x3(san.convert("RGB")).save(tam / "tham-chieu-san.png")
    (tam / "loi-nhac.txt").write_text(LOI_NHAC + "\n", encoding="utf-8")
    print(f"Ảnh vào: Image 1 = o-<hàng>-<cột>-vao.png, Image 2 = tham-chieu-song.png, Image 3 = tham-chieu-san.png, cỡ 1536x1024; {tam}")


def anh_xa(rgb):
    """Chỉ số màu gần nhất (Lab) trong bảng chung cho từng pixel."""
    lab = _lab(rgb.reshape(-1, 3)).astype(np.float32)
    bang = BANG_LAB.astype(np.float32)
    out = np.empty(len(lab), np.int32)
    for s in range(0, len(lab), 200000):
        out[s:s + 200000] = ((lab[s:s + 200000, None] - bang[None]) ** 2).sum(-1).argmin(1)
    return out.reshape(rgb.shape[:2])


def bo_o_le(idx):
    """Ô khác màu cả 4 ô kề lấy màu nhiều nhất trong 8 ô quanh."""
    h, w = idx.shape
    p = np.pad(idx, 1, mode="edge")
    ke4 = np.stack([p[:h, 1:w + 1], p[2:, 1:w + 1], p[1:h + 1, :w], p[1:h + 1, 2:]])
    le = (ke4 != idx[None]).all(0)
    ke8 = np.stack([p[1 + dy:1 + dy + h, 1 + dx:1 + dx + w]
                    for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx])
    nhat, dem = idx.copy(), np.zeros(idx.shape, np.int32)
    for k in range(8):
        n = (ke8 == ke8[k][None]).sum(0)
        hon = n > dem
        nhat[hon], dem[hon] = ke8[k][hon], n[hon]
    return np.where(le, nhat, idx)


def bat_luoi(anh):
    """Ảnh AI 1536x1024 -> chỉ số màu W x H: mỗi ô K x K px lấy màu đa số."""
    a = np.asarray(anh.convert("RGB"))[:H * K, :W * K]
    ii = anh_xa(a)
    n = len(BANG)
    o = (np.arange(H * K) // K)[:, None] * W + (np.arange(W * K) // K)[None, :]
    dem = np.bincount((o * n + ii).ravel(), minlength=W * H * n).reshape(W * H, n)
    idx = bo_o_le(dem.argmax(1).reshape(H, W).astype(np.int32))
    for cu, moi in DOI_MAU.items():
        idx[idx == chi_so(cu)] = chi_so(moi)
    return idx


def chi_so(h):
    return int(np.flatnonzero((BANG == M(h)).all(1))[0])


def luu_manh(idx, duong):
    im = Image.fromarray(idx.astype(np.uint8), "P")
    im.putpalette(BANG.ravel().tolist())
    im.save(duong, optimize=True)


def doc_manh(h, c):
    im = Image.open(MANH / f"{ten(h, c)}.png")
    return np.asarray(im).astype(np.int32)


def bat(thu_muc, chon, dich=MANH):
    """Bắt lưới ảnh AI `thu_muc/o-<hàng>-<cột>.(png|webp)` thành ảnh màu chỉ số trong `dich` (mảnh vẽ lại hoặc mảnh xoá)."""
    dich.mkdir(parents=True, exist_ok=True)
    for h in range(len(HANG)):
        for c in range(len(COT)):
            if chon and f"{h}-{c}" not in chon:
                continue
            duong = next((p for p in (thu_muc / f"{ten(h, c)}.png", thu_muc / f"{ten(h, c)}.webp") if p.exists()), None)
            if duong is None:
                continue
            luu_manh(bat_luoi(Image.open(duong)), dich / f"{ten(h, c)}.png")
            print("bắt lưới", duong.name)


def gia_noi(a, b):
    """Giá mỗi ô cho đường nối giữa hai mảnh: khác màu (Lab, làm mờ 3x3) cộng phạt sát mép phần chồng."""
    bang = BANG_LAB.astype(np.float32)
    d = np.sqrt(((bang[a] - bang[b]) ** 2).sum(-1))
    d = cv2.blur(d, (3, 3)) + 0.5
    w = d.shape[1]
    x = np.arange(w)
    sat = np.minimum(x, w - 1 - x)
    return d + 40 * np.clip(1 - sat / 12, 0, None)[None, :]


def duong_noi(gia):
    """Đường nối trên xuống, mỗi hàng một cột, lệch tối đa 1 ô giữa hai hàng kề: cột cho từng hàng."""
    h, w = gia.shape
    tong = gia.copy()
    lui = np.zeros((h, w), np.int8)
    for y in range(1, h):
        t = tong[y - 1]
        ba = np.stack([np.r_[np.inf, t[:-1]], t, np.r_[t[1:], np.inf]])
        k = ba.argmin(0)
        tong[y] += ba[k, np.arange(w)]
        lui[y] = k - 1
    xs = np.zeros(h, int)
    xs[-1] = int(tong[-1].argmin())
    for y in range(h - 1, 0, -1):
        xs[y - 1] = xs[y] + lui[y, xs[y]]
    return xs


def noi_ngang(trai, phai, chong):
    a, b = trai[:, -chong:], phai[:, :chong]
    xs = duong_noi(gia_noi(a, b))
    giua = np.where(np.arange(chong)[None, :] < xs[:, None], a, b)
    return np.hstack([trai[:, :-chong], giua, phai[:, chong:]]), int((a != b)[np.arange(len(xs)), xs].sum())


def noi_doc(tren, duoi, chong):
    ghep, khac = noi_ngang(tren.T, duoi.T, chong)
    return ghep.T, khac


def do_lech(idx, mem_l, x0, y0, o=128, buoc=64):
    """Độ lệch (ô) của mảnh so với ảnh mềm theo từng khối o x o (phase correlation, cửa sổ Hann):
    trung vị các khối (cả mảnh) và khối lệch nhất.

    So hình khối chứ không so hoa văn: cả hai ảnh làm mờ Gauss 2,5 ô trước khi so, vì AI vẽ lại gạch, đá lát,
    gợn nước theo nhịp riêng nên so từng pixel cho độ lệch giả theo nhịp hoa văn.
    """
    a = cv2.GaussianBlur(np.asarray(Image.fromarray(BANG[idx]).convert("L")).astype(np.float32), (0, 0), 2.5)
    b = cv2.GaussianBlur(mem_l[y0:y0 + idx.shape[0], x0:x0 + idx.shape[1]], (0, 0), 2.5)
    hann = cv2.createHanningWindow((o, o), cv2.CV_32F)
    ds = []
    for by in range(0, idx.shape[0] - o + 1, buoc):
        for bx in range(0, idx.shape[1] - o + 1, buoc):
            (dx, dy), r = cv2.phaseCorrelate(b[by:by + o, bx:bx + o], a[by:by + o, bx:bx + o], hann)
            if r > 0.2:
                ds.append((dx, dy))
    ds = np.array(ds)
    return tuple(np.median(ds, 0)), float(np.abs(ds).max())


def mau_chi_so(ds):
    return np.array([chi_so(h) for h in ds])


def nong(m, r):
    return cv2.dilate(m.astype(np.uint8), np.ones((2 * r + 1, 2 * r + 1), np.uint8)) > 0


def co(m, r):
    return cv2.erode(m.astype(np.uint8), np.ones((2 * r + 1, 2 * r + 1), np.uint8)) > 0


def vung_lon(m, mo, nho_nhat):
    """Mặt nạ sau khi mở hình thái `mo` x `mo`, chỉ giữ vùng liền từ `nho_nhat` ô."""
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((mo, mo), np.uint8))
    n, cc, tk, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    giu = np.zeros(n, bool)
    giu[1:] = tk[1:, cv2.CC_STAT_AREA] >= nho_nhat
    return giu[cc]


def vung_goc(mem):
    """Vùng của ảnh mềm (lọc trung vị 5 ô cho mất hoa văn): gạch lát (ngói, cầu đỏ đỏ hơn gạch nên không lẫn), nước,
    đá lát vòng hồ và vòng đài (bỏ dải vỉa hè dẹt dưới dãy nhà), bóng đổ trên gạch (tối hơn gạch quanh đó 8 độ sáng)."""
    a = cv2.medianBlur(np.asarray(mem), 5)
    r, g, b = (a[..., i].astype(int) for i in range(3))
    gach = vung_lon((r - g > 70) & (r - g < 130) & (g > 75) & (r > 160) & (b < g), 3, 300)
    nuoc = vung_lon((b > r + 80) & (b > 200), 5, 3000)
    lat = vung_lon((r > 195) & (g > 180) & (b > 140) & (r - b < 70) & (r - b > 10), 5, 3000)
    n, cc, tk, _ = cv2.connectedComponentsWithStats(lat.astype(np.uint8), connectivity=8)
    giu = np.zeros(n, bool)
    giu[1:] = tk[1:, cv2.CC_STAT_HEIGHT] >= 40
    lat = giu[cc]
    sang = cv2.GaussianBlur(cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 1.5)
    m = gach.astype(np.float32)
    quanh = cv2.GaussianBlur(sang * m, (0, 0), 18) / np.maximum(cv2.GaussianBlur(m, (0, 0), 18), 1e-3)
    bong = vung_lon(gach & (sang < quanh - 8), 3, 25)
    return gach, nuoc, lat, bong


def lien_loi(m, loi):
    """Ô của mặt nạ `m` thuộc vùng liền (4 hướng) có chạm `loi`."""
    n, cc = cv2.connectedComponents(m.astype(np.uint8), connectivity=4)
    giu = np.zeros(n, bool)
    giu[np.unique(cc[loi & m])] = True
    giu[0] = False
    return giu[cc]


def ve_gach(idx, vung):
    """Gạch lát xếp so le trên ô `vung`, cố định theo toạ độ map nên liền mạch qua mọi mảnh."""
    h, w = idx.shape
    dai, cao = GACH["dai"], GACH["cao"]
    yy, xx = np.mgrid[0:h, 0:w]
    hang = yy // cao
    x = xx + (hang % 2) * GACH["lech"]
    ngau = np.random.default_rng(7).random((h // cao + 1, w // dai + 2))[hang, x // dai]
    mat = np.full(idx.shape, chi_so(GACH["mat"]))
    mat[ngau < GACH["ti_sam"]] = chi_so(GACH["sam"])
    mat[(ngau > 1 - GACH["ti_sang"]) & (yy % cao == 0) & (x % dai < GACH["dai_sang"])] = chi_so(GACH["sang"])
    mat[(x % dai == dai - 1) | (yy % cao == cao - 1)] = chi_so(GACH["sam"])
    out = idx.copy()
    out[vung] = mat[vung]
    return out


def vien_gach(idx, o_gach, lat):
    """Viền gạch dựng đứng 7 ô sát đá lát vòng hồ, vòng đài như ảnh mềm: viên sẫm, mạch vuông góc mép đá mỗi 5 ô,
    mạch dọc mép ngoài, vệt sáng sát mép đá."""
    mep = np.zeros(lat.shape, bool)
    cung = np.zeros(lat.shape)
    for c in cv2.findContours(lat.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
        p = c[:, 0, :]
        cung[p[:, 1], p[:, 0]] = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        mep[p[:, 1], p[:, 0]] = True
    xa, nhan = cv2.distanceTransformWithLabels((~mep).astype(np.uint8), cv2.DIST_L2, 5,
                                               labelType=cv2.DIST_LABEL_PIXEL)
    my, mx = np.nonzero(mep)  # nhãn điểm mép theo thứ tự quét hàng, từ 1
    k = cung[my[nhan - 1], mx[nhan - 1]] % 5
    vien = o_gach & ~lat & (xa <= 7.5)
    out = idx.copy()
    out[vien] = chi_so(GACH["sam"])
    out[vien & (k >= 1) & (k < 3.5) & (xa <= 1.5)] = chi_so(GACH["mat"])
    out[vien & ((k < 1) | (xa > 6.5))] = chi_so(GACH["vua"])
    return out, vien


def bong_gach(idx, o_gach, bong):
    """Bóng đổ trên gạch theo ảnh mềm: mỗi tông gạch tối một bậc."""
    toi = np.arange(len(BANG))
    for sang, sam in ((GACH["sang"], GACH["mat"]), (GACH["mat"], GACH["sam"]), (GACH["sam"], GACH["vua"])):
        toi[chi_so(sang)] = chi_so(sam)
    m = o_gach & bong
    out = idx.copy()
    out[m] = toi[idx[m]]
    return out, m


def ve_nuoc(idx, vung):
    """Mặt nước một tông mỗi nơi (hồ, bồn đài, sông), dải tối 2 ô dưới bờ và 1 ô hai bên, vệt sáng 1 ô ở mép dưới,
    gạch gợn trắng ngắn cách bờ hơn 4 ô; sen, thuyền, cầu, đài, chấm vật nhỏ khác màu nước giữ nguyên."""
    h, w = idx.shape
    trong = nong(vung, 3)
    gon = np.isin(idx, mau_chi_so(MAU_GON)) & trong
    n, cc, tk, _ = cv2.connectedComponentsWithStats(gon.astype(np.uint8), connectivity=8)
    nho = np.zeros(n, bool)
    nho[1:] = tk[1:, cv2.CC_STAT_AREA] < 40
    nuoc = lien_loi((np.isin(idx, mau_chi_so(MAU_NUOC)) & trong) | nho[cc], co(vung, 2))
    n, cc, tk, _ = cv2.connectedComponentsWithStats((~nuoc).astype(np.uint8), connectivity=4)
    lo = np.zeros(n, bool)
    lo[1:] = tk[1:, cv2.CC_STAT_AREA] < 6
    nuoc |= lo[cc]
    # Sông là vùng nước chạm mép dưới map; hồ và bồn đài cùng tông.
    _, cc = cv2.connectedComponents(nuoc.astype(np.uint8), connectivity=4)
    song = np.isin(cc, [i for i in np.unique(cc[-1]) if i])
    # Bờ đổ dải tối: vùng không phải nước từ 3000 ô (bờ, đảo, cầu, sàn bến, đài); sen, thuyền vịt thì không.
    n, cc, tk, _ = cv2.connectedComponentsWithStats((~nuoc).astype(np.uint8), connectivity=8)
    lon = np.zeros(n, bool)
    lon[1:] = tk[1:, cv2.CC_STAT_AREA] >= 3000
    bo = np.pad(lon[cc], 2)
    duoi_bo = bo[1:h + 1, 2:w + 2] | bo[:h, 2:w + 2] | bo[2:h + 2, 1:w + 1] | bo[2:h + 2, 3:w + 3]
    tren_bo = np.pad(~nuoc, 1)[2:, 1:w + 1]
    nen = np.where(song, chi_so(NUOC["song"][0]), chi_so(NUOC["ho"][0]))
    toi = np.where(song, chi_so(NUOC["song"][1]), chi_so(NUOC["ho"][1]))
    out = idx.copy()
    out[nuoc] = nen[nuoc]
    m = nuoc & duoi_bo
    out[m] = toi[m]
    out[nuoc & tren_bo & ~duoi_bo] = chi_so(NUOC["mep_duoi"])
    xa = cv2.distanceTransform(nuoc.astype(np.uint8), cv2.DIST_L2, 3) > 4
    rng = np.random.default_rng(11)
    ys, xs = np.nonzero(xa)
    can, so = int(nuoc.sum() / NUOC["o_moi_gon"]), 0
    da = np.zeros(idx.shape, bool)
    giua, dau = (chi_so(c) for c in NUOC["gon"])
    for i in rng.permutation(len(ys)):
        if so >= can:
            break
        y, x, d = ys[i], xs[i], int(rng.integers(4, 8))
        if x + d >= w or not xa[y, x:x + d].all() or da[max(y - 3, 0):y + 4, max(x - 4, 0):x + d + 4].any():
            continue
        out[y, x:x + d] = giua
        out[y, x], out[y, x + d - 1] = dau, dau
        da[y, x:x + d] = True
        so += 1
    return out, int(nuoc.sum()), so


def ve_code(anh, vung, xoa=None):
    """Gạch, viền gạch, bóng, nước vẽ code; `xoa`: ô từ mảnh xoá, màu gạch/nước gần vùng đó cũng vẽ lại (ảnh mềm có vật đứng)."""
    gach, nuoc, lat, bong = vung
    o_gach = lien_loi(np.isin(anh, mau_chi_so(MAU_GACH)) & nong(gach, 3), co(gach, 1))
    if xoa is not None:
        o_gach |= xoa & np.isin(anh, mau_chi_so(MAU_GACH)) & nong(gach, 30)
        nuoc = nuoc | (xoa & np.isin(anh, mau_chi_so(MAU_NUOC)) & nong(nuoc, 30))
    anh = ve_gach(anh, o_gach)
    anh, vien = vien_gach(anh, o_gach, lat)
    anh, o_bong = bong_gach(anh, o_gach, bong)
    anh, o_nuoc, so_gon = ve_nuoc(anh, nuoc)
    print(f"vẽ lại {int(o_gach.sum())} ô gạch lát ({int(vien.sum())} ô viền gạch dựng, {int(o_bong.sum())} ô bóng), "
          f"{o_nuoc} ô nước, {so_gon} gạch gợn")
    return anh


def mat_na_xoa(goc, vung_nuoc):
    """(ô lấy, ảnh mới): trong HOP_XOA, chỗ mảnh xoá khác `goc` (Lab 5x5), đóng, bỏ vụn, lấp lỗ, nới 2 ô; mặt nước giữ nguyên."""
    lab = BANG_LAB.astype(np.float32)
    la_nuoc = np.isin(goc, mau_chi_so(MAU_NUOC)) & nong(vung_nuoc, 3)
    lay = np.zeros(goc.shape, bool)
    moi = goc.copy()
    for (h, c), hops in HOP_XOA.items():
        x0, y0 = COT[c], HANG[h]
        va = np.asarray(Image.open(VA / f"{ten(h, c)}.png")).astype(np.int32)
        cu = goc[y0:y0 + H, x0:x0 + W]
        nuoc = la_nuoc[y0:y0 + H, x0:x0 + W]
        khac = cv2.blur(np.sqrt(((lab[va] - lab[cu]) ** 2).sum(-1)), (5, 5)) > NGUONG_XOA
        hop = np.zeros((H, W), bool)
        for a, b, cc, e in hops:
            hop[max(b - y0, 0):e - y0 + 1, max(a - x0, 0):cc - x0 + 1] = True
        m = cv2.morphologyEx((khac & hop).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        n, cn, tk, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
        m = (np.arange(n) > 0)[cn] & (tk[:, cv2.CC_STAT_AREA] >= 60)[cn]
        n, cn, tk, _ = cv2.connectedComponentsWithStats((~m).astype(np.uint8), connectivity=4)
        bien = np.unique(np.concatenate([cn[0], cn[-1], cn[:, 0], cn[:, -1]]))
        lo = (tk[:, cv2.CC_STAT_AREA] < 3000) & ~np.isin(np.arange(n), bien)
        m = (m | lo[cn]) & ~nuoc
        m = nong(m, 2) & hop & ~nuoc
        lay[y0:y0 + H, x0:x0 + W] |= m
        moi[y0:y0 + H, x0:x0 + W][m] = va[m]
    return lay, moi


def dung(xoa=True):
    """Ảnh pixel (chỉ số màu): ghép 16 mảnh, vẽ gạch, nước bằng code; `xoa`: thay vùng vật giống Bến Dừa bằng mảnh xoá."""
    mem = anh_mem()
    mem_l = np.asarray(mem.convert("L")).astype(np.float32)
    hang, khac = [], 0
    for h, y in enumerate(HANG):
        dai = None
        for c, x in enumerate(COT):
            m = doc_manh(h, c)
            (sx, sy), lon = do_lech(m, mem_l, x, y)
            canh_bao = "  LỆCH QUÁ 2 Ô" if max(abs(sx), abs(sy), lon) > 2 else ""
            print(f"{ten(h, c)}: lệch cả mảnh ({sx:+.1f}, {sy:+.1f}) ô, khối lệch nhất {lon:.1f} ô{canh_bao}")
            if dai is None:
                dai = m
            else:
                dai, k = noi_ngang(dai, m, COT[c - 1] + W - x)
                khac += k
        hang.append(dai)
    anh = hang[0]
    for h in range(1, len(HANG)):
        anh, k = noi_doc(anh, hang[h], HANG[h - 1] + H - HANG[h])
        khac += k
    print(f"ô trên đường nối khác màu giữa hai mảnh: {khac}")
    anh = bo_o_le(anh)
    vung = vung_goc(mem)
    goc = ve_code(anh, vung)
    if anh.shape != (mem.height, mem.width):
        raise ValueError(f"Ảnh ghép {anh.shape} không đúng cỡ ảnh đã duyệt")
    if not xoa:
        return goc
    lay, moi = mat_na_xoa(goc, vung[1])
    anh = np.where(lay, moi, anh)
    print(f"xoá vật: {int(lay.sum())} ô lấy từ {len(HOP_XOA)} mảnh xoá")
    return ve_cay_nen(doi_mau(ve_code(anh, vung, lay)))


def doi_mau(anh):
    """Tường vàng đổi màu theo nhà, mái ngói đỏ thành ngói âm dương nâu, xám, dải biển showroom xanh ngọc, Cub đỏ thành vàng."""
    out = anh.copy()
    for (x0, y0, x1, y1), ten_mau in DOI_TUONG:
        s = out[y0:y1 + 1, x0:x1 + 1]
        moi = MAU_TUONG[ten_mau]
        for h, k in TUONG_VANG.items():
            s[s == chi_so(h)] = chi_so(moi[k])
    for (x0, y0, x1, y1), ten_mau, ranh, reu, hat in DOI_MAI:
        s = out[y0:y1 + 1, x0:x1 + 1]
        bac = np.full(s.shape, -1)
        for h, k in NGOI_DO.items():
            bac[s == chi_so(h)] = k
        ngoi = bac >= 0
        if ranh:
            x = np.arange(x0, x1 + 1)[None, :]
            bac = np.where(ngoi & (x % 4 == 3), np.minimum(bac + 1, 3), bac)
            bac = np.where(ngoi & (x % 4 == 1) & (bac > 0), bac - 1, bac)
        mau = MAU_MAI[ten_mau]
        for k in range(4):
            s[ngoi & (bac == k)] = chi_so(mau[k])
        if reu:
            hat_reu = np.random.default_rng(hat).random(s.shape) < reu / 6
            dom = cv2.dilate(hat_reu.astype(np.uint8), np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], np.uint8)) > 0
            s[dom & ngoi & (bac <= 1)] = chi_so(REU)
    for x0, y0, x1, y1 in XE_DO:
        s = out[y0:y1 + 1, x0:x1 + 1]
        for cu, moi in CUB_DO.items():
            s[s == chi_so(cu)] = chi_so(moi)
    return out


def ve_cay_nen(anh):
    """CAY_NEN theo y tăng, chỉ lên ô cỏ liền mép trên (đốm hoa nhỏ tính là cỏ) nên nhà, chậu che gốc."""
    co = np.isin(anh, mau_chi_so(MAU_CO))
    co[245:] = False
    _, cc = cv2.connectedComponents(co.astype(np.uint8), connectivity=4)
    co = np.isin(cc, [i for i in np.unique(cc[0]) if i])
    n, cc, tk, _ = cv2.connectedComponentsWithStats((~co).astype(np.uint8), connectivity=4)
    co |= (tk[:, cv2.CC_STAT_AREA] < 150)[cc] & (np.arange(n) > 0)[cc]
    co[245:] = False
    ma = {tuple(int(v) for v in c): i for i, c in enumerate(BANG)}
    hinh = {id_: (ds[0], v["neo"]) for id_, ds, v in lay_thu_vien(sorted({c[0] for c in CAY_NEN}))}
    out = anh.copy()
    h, w = anh.shape
    for id_, x, y, lat in sorted(CAY_NEN, key=lambda c: c[2]):
        a, (nx, ny) = hinh[id_]
        if lat:
            a, nx = a[:, ::-1], a.shape[1] - 1 - nx
        ys, xs = np.nonzero(a[..., 3])
        X, Y = xs + x - nx, ys + y - ny
        ok = (X >= 0) & (X < w) & (Y >= 0) & (Y < h)
        ys, xs, X, Y = ys[ok], xs[ok], X[ok], Y[ok]
        ok = co[Y, X]
        out[Y[ok], X[ok]] = [ma[tuple(int(v) for v in a[yy, xx, :3])] for yy, xx in zip(ys[ok], xs[ok])]
    print(f"cây nền sau dãy nhà: {len(CAY_NEN)} cây")
    return out


def vao_xoa(tam):
    """Ảnh vào cho AI xoá vật: mảnh 512x341 của ảnh pixel chưa xoá, phóng x3, và lời nhắc."""
    tam.mkdir(parents=True, exist_ok=True)
    goc = Image.fromarray(BANG[dung(xoa=False)])
    for h, y in enumerate(HANG):
        for c, x in enumerate(COT):
            x3(goc.crop((x, y, x + W, y + H))).save(tam / f"{ten(h, c)}-vao.png")
    (tam / "loi-nhac.txt").write_text(LOI_NHAC_XOA + "\n", encoding="utf-8")
    print(f"Ảnh vào: o-<hàng>-<cột>-vao.png (Image 1), cỡ 1536x1024, lời nhắc loi-nhac.txt; {tam}")


def ghep():
    anh = dung()
    Image.fromarray(BANG[anh]).save(DICH, optimize=True)
    print(f"{DICH.name}: {anh.shape[1]}x{anh.shape[0]}, {len(np.unique(anh))} màu bảng chung")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "vao":
        vao(Path(sys.argv[2]))
    elif len(sys.argv) > 2 and sys.argv[1] == "bat":
        bat(Path(sys.argv[2]), set(sys.argv[3:]))
    elif len(sys.argv) > 2 and sys.argv[1] == "vao-xoa":
        vao_xoa(Path(sys.argv[2]))
    elif len(sys.argv) > 2 and sys.argv[1] == "bat-xoa":
        bat(Path(sys.argv[2]), set(sys.argv[3:]), VA)
    else:
        ghep()
