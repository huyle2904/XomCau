"""Pixel hoá nền Ao Làng một tấm cho trang game xem trước (21) và trang nhân vật (16), và dựng bản nền mở rộng.

1. Đọc 02-asset-goc/nen-avatar-style-goc.webp (giữ nguyên), áp chuẩn nền của src/pixel_canh.py
   (thu về 1/2, ép tối đa SO_MAU["nen"] màu không dither, phóng lại 2 lần kiểu nearest, giữ nguyên cỡ 1672x941)
   rồi ghi 03-asset-xu-ly/nen/nen-ao-lang-pixel.webp (webp không mất dữ liệu).
2. Dựng 03-asset-xu-ly/nen/nen-ao-lang-pixel-rong.webp: khung chính 1672x941 đặt giữa, thêm phần nối tiếp
   LE_X px mỗi bên trái phải và LE_Y px mỗi bên trên dưới (px thế giới) để trang vừa mọi tỉ lệ khung từ khoảng
   4:3 tới 2,4:1 mà không có viền đen. Phần nối tiếp làm ở cỡ nghệ thuật (khối 2x2):
   - trời: màu trời của nền, rải mây lấy từ chính nền;
   - dải chân trời (cây, nhà, hàng rào bụi phía trên): soi gương ngang từ mép khung chính nên liền mạch;
   - cỏ: ghép ngẫu nhiên các mảnh cỏ lấy từ vùng cỏ của nền (lật ngang ngẫu nhiên);
   - vật đang chạm mép (lối đá trái phải dưới, hàng rào, bụi): kéo dài bằng soi gương phần đang chạm mép;
   - rải cây, bụi, hoa từ thư viện vật dùng chung 03-asset-xu-ly/map/vat (chỉ đọc) lên vùng cỏ của phần thêm.
   Cuối cùng dán lại nguyên khung chính nên khung chính không đổi một điểm ảnh nào.
Chạy: python src/nen_pixel.py
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np
from PIL import Image

from pixel_canh import SO_MAU, pixel_hoa_nen

GOC = Path(__file__).resolve().parents[1]
VAO = GOC / "02-asset-goc" / "nen-avatar-style-goc.webp"
RA = GOC / "03-asset-xu-ly" / "nen" / "nen-ao-lang-pixel.webp"
RA_RONG = GOC / "03-asset-xu-ly" / "nen" / "nen-ao-lang-pixel-rong.webp"
VAT = GOC / "03-asset-xu-ly" / "map" / "vat"

HS = 2  # 1 pixel nghệ thuật của nền = 2 px thế giới
LE_X = 320  # px thế giới thêm mỗi bên trái, phải
LE_Y = 180  # px thế giới thêm mỗi bên trên, dưới
GIONG = 7  # hạt ngẫu nhiên cố định: chạy lại ra đúng ảnh cũ

MAU_TROI = (93, 199, 253)


def tao_nen() -> Image.Image:
    anh = Image.open(VAO).convert("RGB")
    ra = pixel_hoa_nen(anh, SO_MAU["nen"])
    RA.parent.mkdir(parents=True, exist_ok=True)
    ra.save(RA, "WEBP", lossless=True, quality=100, method=6)
    print(f"{VAO.relative_to(GOC)} {anh.size} -> {RA.relative_to(GOC)} {ra.size}, {RA.stat().st_size // 1024} KB")
    return ra


# ---------- phân loại điểm ảnh ở cỡ nghệ thuật ----------

def la_co(a: np.ndarray) -> np.ndarray:
    """Cỏ sáng (màu nền cỏ chủ đạo)."""
    r, g, b = (a[..., i].astype(int) for i in range(3))
    return (g >= 175) & (g - r >= 40) & (g - b >= 80)


def la_da(a: np.ndarray) -> np.ndarray:
    """Đá lối đi: kem, be và viền nâu nhạt của đá."""
    r, g, b = (a[..., i].astype(int) for i in range(3))
    kem = (r >= 200) & (g >= 185) & (b >= 150) & (r - b >= 25) & (r - b <= 70)
    vien = (r >= 170) & (r <= 215) & (g >= 145) & (g <= 190) & (b >= 105) & (b <= 150) & (r - b >= 45)
    return kem | vien


def phan_doi(i: int, w: int) -> int:
    """Chỉ số soi gương lặp: 0..w-1, w-1..0, 0..w-1, ..."""
    k = i % (2 * w)
    return k if k < w else 2 * w - 1 - k


# ---------- các bước dựng ----------

def manh_co(m: np.ndarray, co: np.ndarray, c: int = 20) -> list[np.ndarray]:
    """Mảnh c x c gần như toàn cỏ trong khung chính (nguồn để ghép cỏ)."""
    ds = []
    for y in range(0, m.shape[0] - c, c // 2):
        for x in range(0, m.shape[1] - c, c // 2):
            o = co[y:y + c, x:x + c]
            vien = np.concatenate([o[0], o[-1], o[:, 0], o[:, -1]])
            if o.mean() >= 0.93 and vien.all():  # viền mảnh toàn cỏ nền: ghép không cắt ngang bụi cỏ
                ds.append(m[y:y + c, x:x + c].copy())
    return ds


def lat_co(cv: np.ndarray, manh: list[np.ndarray], rng: random.Random) -> None:
    c = manh[0].shape[0]
    for y in range(0, cv.shape[0], c):
        for x in range(0, cv.shape[1], c):
            p = rng.choice(manh)
            if rng.random() < 0.5:
                p = p[:, ::-1]
            h, w = min(c, cv.shape[0] - y), min(c, cv.shape[1] - x)
            cv[y:y + h, x:x + w] = p[:h, :w]


def chan_troi(m: np.ndarray, co: np.ndarray, cot: slice) -> int:
    """Hàng đầu tiên (từ 60 trở xuống) mà dải cột ở mép là cỏ: hết dải chân trời (trời, cây, nhà, hàng bụi)."""
    for y in range(60, m.shape[0] // 2):
        if co[y, cot].mean() >= 0.8 and co[y + 1:y + 4, cot].mean() >= 0.8:
            return y
    return 100


def keo_ngang(cv: np.ndarray, m: np.ndarray, co: np.ndarray, ox: int, oy: int, y0: int, ben: str) -> np.ndarray:
    """Kéo dài sang trái/phải những vật đang chạm mép khung chính (hàng y0 trở xuống) bằng soi gương phần chạm mép.
    Trả về mặt nạ (cỡ canvas) những ô đã kéo dài để không rải vật lên đó."""
    H, W = m.shape[:2]
    lx = ox
    mat_na = np.zeros(cv.shape[:2], bool)
    chay = []
    for y in range(y0, H):
        hang = co[y, :] if ben == "trai" else co[y, ::-1]
        L = int(np.argmax(hang)) if hang.any() else W
        chay.append(L if L >= 6 else 0)
    # gom các hàng liền nhau có vật chạm mép thành dải, mỗi dải một chu kỳ soi gương
    y = 0
    while y < len(chay):
        if not chay[y]:
            y += 1
            continue
        y1 = y
        while y1 < len(chay) and chay[y1]:
            y1 += 1
        if y1 - y < 6:  # dải mỏng (vệt cỏ đậm, bóng): để cỏ
            y = y1
            continue
        w = int(np.clip(np.median(chay[y:y1]), 8, 96))
        for yy in range(y, y1):
            hm = y0 + yy
            for d in range(lx):
                src = phan_doi(d, w)
                if ben == "trai":
                    cv[oy + hm, ox - 1 - d] = m[hm, src]
                    mat_na[oy + hm, ox - 1 - d] = True
                else:
                    cv[oy + hm, ox + W + d] = m[hm, W - 1 - src]
                    mat_na[oy + hm, ox + W + d] = True
        y = y1
    return mat_na


def dai_cot(mk: np.ndarray, toi_thieu: int) -> list[tuple[int, int]]:
    """Các đoạn cột liền nhau có mk = True, rộng ít nhất toi_thieu."""
    ds, x = [], 0
    while x < len(mk):
        if not mk[x]:
            x += 1
            continue
        x1 = x
        while x1 < len(mk) and mk[x1]:
            x1 += 1
        if x1 - x >= toi_thieu:
            ds.append((x, x1))
        x = x1
    return ds


def keo_xuong(cv: np.ndarray, oy: int, H: int) -> np.ndarray:
    """Kéo dài xuống dưới những vật chạm mép dưới, tính trên dải đã ghép (gồm cả phần kéo ngang):
    lối đá soi gương lặp cả dải cột cùng một chu kỳ; hàng bụi soi gương đúng một lần (bụi tròn), bỏ cọc rào và cỏ."""
    day = cv[oy:oy + H]
    co = la_co(day)
    da = la_da(day)
    nau = (day[..., 0].astype(int) - day[..., 2].astype(int) >= 70) & ~da  # cọc, thanh hàng rào
    mat_na = np.zeros(cv.shape[:2], bool)
    duoi = cv.shape[0] - (oy + H)
    day_cuoi = H - 1
    from scipy import ndimage
    # nối các đoạn đá cách nhau bởi khe vữa nhỏ (đóng hình thái 7 cột); sau đó nới 2 cột mỗi bên cho lấy cả viền đá
    lo_da = ndimage.binary_closing(da[day_cuoi], structure=np.ones(7, bool))
    for x0, x1 in dai_cot(lo_da, 6):
        x0, x1 = max(0, x0 - 2), min(cv.shape[1], x1 + 2)
        chu_ky = 48
        for d in range(duoi):
            cv[oy + H + d, x0:x1] = day[day_cuoi - phan_doi(d, chu_ky), x0:x1]
            mat_na[oy + H + d, x0:x1] = True
    bui = ~co[day_cuoi] & ~da[day_cuoi]
    K = 24  # cao hàng bụi được soi xuống
    for x0, x1 in dai_cot(bui, 4):
        for d in range(min(K, duoi)):
            src = day[day_cuoi - d, x0:x1]
            giu = ~co[day_cuoi - d, x0:x1] & ~nau[day_cuoi - d, x0:x1] & ~da[day_cuoi - d, x0:x1]
            cv[oy + H + d, x0:x1][giu] = src[giu]
            mat_na[oy + H + d, x0:x1] = True
    return mat_na


def rai_vat(cv: np.ndarray, cam: np.ndarray, rng: random.Random) -> None:
    """Rải cây, bụi, hoa từ thư viện vật lên vùng cỏ được phép (cam = True là cấm)."""
    tt = json.loads((VAT / "atlas.json").read_text(encoding="utf-8"))
    trang = [np.array(Image.open(VAT / t["anh"]).convert("RGBA")) for t in tt["trang"]]
    def lay(ten):
        v = tt["vat"][ten]
        k = v["khung"]
        a = trang[v["trang"]][k["y"]:k["y"] + k["h"], k["x"]:k["x"] + k["w"]][::HS, ::HS]
        return a, v["neo"]["x"] // HS, v["neo"]["y"] // HS
    nhom = [
        (["cay-bang", "cay-xoai", "cay-chuoi-1", "cay-chuoi-2", "bui-tre-1", "bui-tre-2"], 10, 60),
        (["bui-xanh", "bui-hoa-trang", "bui-hoa-hong", "cay-lau"], 28, 24),
    ]
    co = la_co(cv)
    dat = []  # (y neo, x neo, ảnh)
    chiem = cam.copy()
    for ds, so, cach in nhom:
        thu = 0
        dat_nhom = 0
        while dat_nhom < so and thu < so * 400:
            thu += 1
            a, nx, ny = lay(rng.choice(ds))
            h, w = a.shape[:2]
            x = rng.randrange(-w // 3, cv.shape[1] - w + w // 3)
            y = rng.randrange(0, cv.shape[0] - h // 3)
            x0, y0, x1, y1 = max(0, x), max(0, y), min(cv.shape[1], x + w), min(cv.shape[0], y + h)
            if x1 - x0 < w // 2 or y1 - y0 < h // 2:
                continue
            dac = a[y0 - y:y1 - y, x0 - x:x1 - x, 3] >= 128
            # cả vật không đè vùng cấm hay vật khác (vùng chiếm đã nới rộng theo khoảng cách); chân vật (1/4 dưới) trên cỏ
            if chiem[y0:y1, x0:x1][dac].any():
                continue
            chan = slice(max(y0, y + h * 3 // 4), y1)
            if co[chan, x0:x1].mean() < 0.75:
                continue
            dat.append((y + ny, x, y, a))
            pad = cach // 2
            chiem[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad] |= True
            dat_nhom += 1
    for _, x, y, a in sorted(dat, key=lambda t: t[0]):
        h, w = a.shape[:2]
        x0, y0, x1, y1 = max(0, x), max(0, y), min(cv.shape[1], x + w), min(cv.shape[0], y + h)
        p = a[y0 - y:y1 - y, x0 - x:x1 - x]
        dac = p[..., 3] >= 128
        cv[y0:y1, x0:x1][dac] = p[..., :3][dac]


def may(m: np.ndarray) -> list[np.ndarray]:
    """Cắt các đám mây (trắng trên nền trời) ở dải trời của khung chính, kèm mặt nạ."""
    from scipy import ndimage
    vung = m[:60]
    trang = (vung[..., 0] >= 215) & (vung[..., 1] >= 225) & (vung[..., 2] >= 230)
    nhan, so = ndimage.label(ndimage.binary_dilation(trang, iterations=2))
    ds = []
    for sl in ndimage.find_objects(nhan):
        if sl is None:
            continue
        p = vung[sl]
        mk = np.any(np.abs(p.astype(int) - MAU_TROI) > 6, axis=-1)
        if p.shape[1] >= 12 and p.shape[0] >= 6:
            ds.append((p, mk))
    return ds


def tao_nen_rong(chinh: Image.Image) -> None:
    rng = random.Random(GIONG)
    M = np.array(chinh.convert("RGB"))
    m = M[::HS, ::HS].copy()  # cỡ nghệ thuật 836 x 471
    H, W = m.shape[:2]
    ox, oy = LE_X // HS, LE_Y // HS
    cv = np.zeros((H + 2 * oy, W + 2 * ox, 3), np.uint8)
    co = la_co(m)

    # cỏ khắp nơi, trời phía trên
    lat_co(cv, manh_co(m, co), rng)
    cv[:oy] = MAU_TROI

    # khung chính ở giữa
    cv[oy:oy + H, ox:ox + W] = m

    # dải chân trời hai bên: soi gương ngang (liền mạch ở mép)
    for ben, cot in (("trai", slice(0, ox)), ("phai", slice(W - ox, W))):
        y0 = chan_troi(m, co, cot)
        for y in range(y0):
            for d in range(ox):
                src = phan_doi(d, ox)
                if ben == "trai":
                    cv[oy + y, ox - 1 - d] = m[y, src]
                else:
                    cv[oy + y, ox + W + d] = m[y, W - 1 - src]
        if ben == "trai":
            cam_trai = keo_ngang(cv, m, co, ox, oy, y0, "trai")
            y_trai = y0
        else:
            cam_phai = keo_ngang(cv, m, co, ox, oy, y0, "phai")
            y_phai = y0

    # mây trên trời phần thêm
    ds_may = may(m)
    for _ in range(6 if ds_may else 0):
        p, mk = rng.choice(ds_may)
        h, w = p.shape[:2]
        y = rng.randrange(4, max(5, oy - h - 4))
        x = rng.randrange(0, cv.shape[1] - w)
        cv[y:y + h, x:x + w][mk] = p[mk]

    # kéo vật chạm mép dưới xuống dưới
    cam_duoi = keo_xuong(cv, oy, H)

    # vùng cấm rải vật: khung chính, trời và dải chân trời, những ô đã kéo dài
    cam = np.zeros(cv.shape[:2], bool)
    cam[:oy] = True
    cam[oy:oy + H, ox:ox + W] = True
    cam[:oy + y_trai, :ox] = True
    cam[:oy + y_phai, ox + W:] = True
    cam |= cam_trai | cam_phai | cam_duoi
    rai_vat(cv, cam, rng)

    # phóng về px thế giới, cắt đúng cỡ, dán lại nguyên khung chính
    to = np.repeat(np.repeat(cv, HS, 0), HS, 1)[: M.shape[0] + 2 * LE_Y, : M.shape[1] + 2 * LE_X]
    to[LE_Y:LE_Y + M.shape[0], LE_X:LE_X + M.shape[1]] = M
    ra = Image.fromarray(to, "RGB")
    ra.save(RA_RONG, "WEBP", lossless=True, quality=100, method=6)
    print(f"-> {RA_RONG.relative_to(GOC)} {ra.size} (khung chính ở {LE_X},{LE_Y}), {RA_RONG.stat().st_size // 1024} KB")


def main() -> None:
    tao_nen_rong(tao_nen())


if __name__ == "__main__":
    main()
