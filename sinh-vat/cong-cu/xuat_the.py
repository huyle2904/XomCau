"""Xuất ảnh thẻ nét cho GUI và ảnh trong cảnh (giơ trên tay): cắt thẳng ô sheet AI gốc, không pixel hoá, không ép bảng màu.

GUI vẽ mịn ở độ phân giải thật của màn (AGENTS.md mục 3, 8), nên thẻ cá, sổ cá, giỏ cá, chợ, thẻ share dùng ảnh này
thay cho sprite x1 phóng to. Sinh vật giơ trên tay là diễn viên mềm (AGENTS.md mục 3) nên bản trong cảnh cũng cắt từ ô
sheet như ảnh thẻ. Sprite x1, bóng x1 giữ nguyên, không đụng.

Mỗi ảnh:
1. Lấy ô theo `dung.sheet`, `dung.o` trong sinh-vat/du-lieu.json (vật phẩm theo `NGUON_VAT_PHAM`), chọn mảng như
   `extract_sprites` (bỏ vệt nhiễu nhỏ), nới `NO_MEP` px để giữ mép mềm.
   Ảnh nguồn nền trắng (không có kênh alpha) được xoá nền trước bằng `xoa_nen_trang`.
2. Alpha mịn: kéo [ALPHA_THAP, ALPHA_CAO] về [0, 255] (bỏ nhiễu alpha 1-2 ngoài vật, ruột vật đặc 255).
3. Khử quầng nền: điểm mép nửa trong suốt sáng hơn điểm đặc gần nhất (sót màu nền trắng) lấy màu điểm đặc đó.
4. Không đen tuyền: vùng gần đen nâng về nâu than `MAU_SAN` (độ sáng dưới `NGUONG_DEN`, càng tối nâng càng nhiều).
5. Kéo dọc như bản x1 (`NGUON_KEO_DOC`), cắt sát, chừa lề, thu về cạnh dài tối đa `CANH_TOI_DA` px trên kênh đã nhân
   alpha (LANCZOS; ảnh nhỏ hơn giữ cỡ gốc, không phóng to).
6. Ghi anh/the/<id>.webp và anh/the-bong/<id>.webp (cùng hình, một màu #16262C, alpha 235/255 như bóng x1).
7. Sinh vật: ghi thêm anh/canh/<id>.png, cắt sát không lề, rộng PX_CANH px mỗi px thế giới của `dung.rongCanh` (không
   phóng to quá ảnh gốc); game co về đúng `rongCanh` px thế giới (rig.json mục `ca`, trường `rong`) và lọc tuyến tính có
   mipmap.

Chạy: python sinh-vat/cong-cu/xuat_the.py [id ...]       (không có id: mọi sinh vật và vật phẩm có nguồn)
      python sinh-vat/cong-cu/xuat_the.py --xem          (chỉ dựng lại ảnh duyệt sinh-vat/xem/the-net.png)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import SINH_VAT, VAT_PHAM  # noqa: E402
from nhan_vat_4_huong import MAU_SAN  # noqa: E402
from xu_ly_sprite import MIN_FRAC_SHEET_MOI, SHEET  # noqa: E402
from xuat_sinh_vat import MAU_BONG, NGUON_KEO_DOC  # noqa: E402

CANH_TOI_DA = 384  # px, cạnh dài nhất của ảnh thẻ
PX_CANH = 4  # px ảnh trong cảnh mỗi px thế giới (gần bằng mảnh nhân vật, 1 / 0,26): co trên màn vẫn đủ nét
LE = 0.03  # lề quanh vật, phần của cạnh dài (ít nhất 4 px ở ảnh ra)
NO_MEP = 3  # px nới quanh mảng đặc để giữ mép mềm của ảnh gốc
ALPHA_THAP, ALPHA_CAO = 16, 240
NGUONG_TRANG = 24  # ảnh nền trắng: điểm khác trắng không quá chừng này (theo kênh lệch nhất) và nối ra mép ảnh là nền
MEP_TRANG = 3  # px: dải mép vật sát nền trắng nhận alpha theo độ khác trắng (khử răng cưa, không viền trắng)
DO_DAC_TRANG = 96.0  # độ khác trắng từ mức này trở lên là đặc hẳn
NGUONG_DEN = 56.0  # độ sáng dưới mức này được nâng về nâu than
LUM = np.array([0.299, 0.587, 0.114], np.float32)

NGUON_VAT_PHAM = {  # id -> (ảnh trong vat-pham/nguon, số cột, số hàng, ô đếm trái sang phải, trên xuống)
    "can-tre": ("sheet-can-cau-mem.webp", 3, 2, 0), "can-may": ("sheet-can-cau-mem.webp", 3, 2, 1),
    "can-nam-cham": ("sheet-can-cau-mem.webp", 3, 2, 2), "can-khuong-tu-nha": ("sheet-can-cau-mem.webp", 3, 2, 3),
    "skin-can-neon": ("sheet-can-cau-mem.webp", 3, 2, 4), "skin-can-xuong-kraken": ("sheet-can-cau-mem.webp", 3, 2, 5),
    # thú cưng, xe: ảnh thẻ dựng từ khung mềm (vat-pham/cong-cu/dung_mem_vp.py), không ở đây
}


def nguon_sinh_vat() -> dict[str, tuple[Path, int, int, int, float]]:
    """id -> (sheet, cột, hàng, ô, ngưỡng mảng nhỏ) cho mọi sinh vật trong du-lieu.json."""
    du_lieu = json.loads((SINH_VAT / "du-lieu.json").read_text(encoding="utf-8"))
    ra = {}
    for ten, v in du_lieu.items():
        sheet, o = v["dung"]["sheet"], v["dung"]["o"]
        cot, hang = SHEET[sheet]
        ra[ten] = (SINH_VAT / "nguon" / sheet, cot, hang, o, 0.02 if sheet == "sheet-ca-rac.webp" else MIN_FRAC_SHEET_MOI)
    return ra


def nguon_vat_pham() -> dict[str, tuple[Path, int, int, int, float]]:
    return {ten: (VAT_PHAM / "nguon" / f, cot, hang, o, MIN_FRAC_SHEET_MOI) for ten, (f, cot, hang, o) in NGUON_VAT_PHAM.items()}


def xoa_nen_trang(rgb: np.ndarray) -> np.ndarray:
    """Ảnh nền trắng -> RGBA: nền là vùng gần trắng nối ra mép ảnh; dải mép vật sát nền nhận alpha theo độ khác trắng."""
    xa = (255 - rgb.astype(np.float32)).max(axis=-1)
    gan_trang = xa <= NGUONG_TRANG
    nhan, _ = ndimage.label(gan_trang)
    mep_anh = np.unique(np.concatenate([nhan[0], nhan[-1], nhan[:, 0], nhan[:, -1]]))
    nen = np.isin(nhan, mep_anh[mep_anh > 0])
    al = np.where(nen, 0.0, 1.0)
    dai = ~nen & ndimage.binary_dilation(nen, iterations=MEP_TRANG)
    al[dai] = np.clip(xa[dai] / DO_DAC_TRANG, 0, 1)
    return np.dstack([rgb, np.rint(al * 255).astype(np.uint8)])


def doc_nguon(duong: Path) -> np.ndarray:
    anh = Image.open(duong)
    if "A" in anh.getbands():
        return np.array(anh.convert("RGBA"))
    return xoa_nen_trang(np.array(anh.convert("RGB")))


def cat_o(a: np.ndarray, cot: int, hang: int, o: int, min_frac: float) -> tuple[np.ndarray, np.ndarray]:
    """Ô `o` của sheet RGBA `a`: trả (rgb float, alpha 0..1) đã cắt sát, alpha mịn, khử quầng nền."""
    dac = a[..., 3] >= 128
    nhan, n = ndimage.label(dac)
    ids = np.arange(1, n + 1)
    co = ndimage.sum(dac, nhan, ids)
    tam = ndimage.center_of_mass(dac, nhan, ids)
    h, w = dac.shape
    cw, ch = w / cot, h / hang
    trong_o = [(i, s) for i, (cy, cx), s in zip(ids, tam, co) if int(cy // ch) * cot + int(cx // cw) == o]
    if not trong_o:
        raise ValueError(f"ô {o} trống")
    lon = max(s for _, s in trong_o)
    giu = np.isin(nhan, [i for i, s in trong_o if s >= lon * min_frac])
    khac = dac & ~giu
    vung = ndimage.binary_dilation(giu, iterations=NO_MEP) & ~ndimage.binary_dilation(khac, iterations=NO_MEP)
    vung |= giu
    al = np.clip((a[..., 3].astype(np.float32) - ALPHA_THAP) / (ALPHA_CAO - ALPHA_THAP), 0, 1) * vung
    ys, xs = np.nonzero(al > 0)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    al = al[y0:y1, x0:x1]
    rgb = a[y0:y1, x0:x1, :3].astype(np.float32)
    dac_c = (a[y0:y1, x0:x1, 3] >= ALPHA_CAO) & giu[y0:y1, x0:x1]
    xa, (iy, ix) = ndimage.distance_transform_edt(~dac_c, return_indices=True)
    gan = rgb[iy, ix]
    mep = (al < 1) & (xa <= NO_MEP + 1) & ((rgb @ LUM) > (gan @ LUM))
    rgb[mep] = gan[mep]
    rgb[al == 0] = gan[al == 0]  # màu dưới vùng trong suốt = màu vật gần nhất, để thu nhỏ không lem
    return rgb, al


def nang_den(rgb: np.ndarray) -> np.ndarray:
    w = np.clip(1 - (rgb @ LUM) / NGUONG_DEN, 0, 1)[..., None]
    return np.clip(rgb + w * MAU_SAN, 0, 255)


def nhan_alpha(rgb: np.ndarray, al: np.ndarray, keo_doc: float) -> Image.Image:
    """Ảnh màu đã nhân alpha (RGBa), kéo dọc `keo_doc` lần."""
    pm = np.concatenate([rgb * al[..., None], al[..., None] * 255], axis=-1)
    anh = Image.fromarray(np.clip(np.rint(pm), 0, 255).astype(np.uint8), "RGBa")
    if keo_doc != 1:
        anh = anh.resize((anh.width, round(anh.height * keo_doc)), Image.Resampling.LANCZOS)
    return anh


def thu_cho(rgb: np.ndarray, al: np.ndarray, keo_doc: float) -> Image.Image:
    """Kéo dọc, chừa lề, thu về cạnh dài tối đa CANH_TOI_DA trên kênh đã nhân alpha."""
    anh = nhan_alpha(rgb, al, keo_doc)
    canh = max(anh.size)
    ti_le = min(1.0, CANH_TOI_DA / (canh * (1 + 2 * LE)))
    le = max(4, round(canh * ti_le * LE))
    if ti_le < 1:
        anh = anh.resize((max(1, round(anh.width * ti_le)), max(1, round(anh.height * ti_le))), Image.Resampling.LANCZOS)
    khung = Image.new("RGBa", (anh.width + 2 * le, anh.height + 2 * le), (0, 0, 0, 0))
    khung.paste(anh, (le, le))
    return khung.convert("RGBA")


def thu_canh(rgb: np.ndarray, al: np.ndarray, keo_doc: float, rong: float) -> Image.Image:
    """Ảnh trong cảnh: kéo dọc, cắt sát (không lề), rộng PX_CANH * rong px (không phóng to quá ảnh gốc)."""
    anh = nhan_alpha(rgb, al, keo_doc)
    k = min(1.0, PX_CANH * rong / anh.width)
    if k < 1:
        anh = anh.resize((max(1, round(anh.width * k)), max(1, round(anh.height * k))), Image.Resampling.LANCZOS)
    return anh.convert("RGBA")


def bong(the: Image.Image) -> Image.Image:
    # Làm mượt bậc thang viền bóng (cho Sổ cá 2D mềm không lộ răng cưa pixel)
    al = np.array(the)[..., 3].astype(np.float32) / 255.0
    pad = 8
    al_p = np.pad(al, ((pad, pad), (pad, pad)), mode="constant", constant_values=0.0)
    al_s = ndimage.gaussian_filter(al_p, sigma=2.4)
    al_m = np.clip((al_s - 0.5) / 0.24 + 0.5, 0.0, 1.0)[pad:-pad, pad:-pad]
    a = np.zeros((the.height, the.width, 4), np.uint8)
    a[..., :3] = MAU_BONG[:3]
    a[..., 3] = np.rint(al_m * MAU_BONG[3]).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def luu_webp(anh: Image.Image, duong: Path) -> None:
    duong.parent.mkdir(parents=True, exist_ok=True)
    anh.save(duong, "WEBP", quality=92, alpha_quality=100, method=4)  # method 6 chậm gấp 40 lần, nhỏ hơn chưa tới 3%


def xuat(ten_xuat: list[str] | None = None) -> list[str]:
    nguon = {**{t: (SINH_VAT, *v) for t, v in nguon_sinh_vat().items()}, **{t: (VAT_PHAM, *v) for t, v in nguon_vat_pham().items()}}
    chon = ten_xuat or list(nguon)
    la = [t for t in chon if t not in nguon]
    if la:
        raise ValueError(f"không có nguồn ảnh gốc cho: {', '.join(la)}")
    rong_canh = {t: v["dung"]["rongCanh"] for t, v in json.loads((SINH_VAT / "du-lieu.json").read_text(encoding="utf-8")).items()}
    sheets: dict[Path, np.ndarray] = {}
    for ten in chon:
        phan, sheet, cot, hang, o, min_frac = nguon[ten]
        if sheet not in sheets:
            sheets[sheet] = doc_nguon(sheet)
        rgb, al = cat_o(sheets[sheet], cot, hang, o, min_frac)
        rgb, keo = nang_den(rgb), NGUON_KEO_DOC.get(ten, 1)
        the = thu_cho(rgb, al, keo)
        luu_webp(the, phan / "anh" / "the" / f"{ten}.webp")
        luu_webp(bong(the), phan / "anh" / "the-bong" / f"{ten}.webp")
        if ten in rong_canh:
            thu_canh(rgb, al, keo, rong_canh[ten]).save(SINH_VAT / "anh" / "canh" / f"{ten}.png")
    return chon


# ---------- ảnh duyệt: bản thẻ cạnh x1, tên dưới ----------

O_W, O_H, O_ANH = 300, 210, 176  # ô lưới, vùng ảnh
NEN = (246, 231, 200)  # giấy kem như GUI
CHU = (63, 46, 43)


def font(co: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for f in ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(f, co)
        except OSError:
            continue
    return ImageFont.load_default()


def o_xem(ten: str, chu: str, phan: Path) -> Image.Image:
    o = Image.new("RGBA", (O_W, O_H), NEN + (255,))
    d = ImageDraw.Draw(o)
    the = Image.open(phan / "anh" / "the" / f"{ten}.webp").convert("RGBA")
    the.thumbnail((O_ANH, O_ANH), Image.Resampling.LANCZOS)
    o.alpha_composite(the, (8 + (O_ANH - the.width) // 2, 8 + (O_ANH - the.height) // 2))
    x1 = Image.open(phan / "anh" / "x1" / f"{ten}.png").convert("RGBA")
    k = max(1, min(3, (O_W - O_ANH - 24) // x1.width, O_ANH // x1.height))
    x1 = x1.resize((x1.width * k, x1.height * k), Image.Resampling.NEAREST)
    o.alpha_composite(x1, (O_ANH + 16 + (O_W - O_ANH - 24 - x1.width) // 2, 8 + (O_ANH - x1.height) // 2))
    d.text((O_W // 2, O_H - 14), chu, fill=CHU, font=font(15), anchor="mm")
    d.text((O_W - 6, 6), f"x1 x{k}", fill=(150, 120, 100), font=font(11), anchor="ra")
    return o


def anh_xem() -> None:
    du_lieu = json.loads((SINH_VAT / "du-lieu.json").read_text(encoding="utf-8"))
    vat_pham = json.loads((VAT_PHAM / "du-lieu.json").read_text(encoding="utf-8"))
    ten_vp = {m["id"]: m["ten"] for nhom in ("can", "skin", "banDongHanh") for m in vat_pham.get(nhom, [])}
    hang_sv = [(t, v["ten"], SINH_VAT) for t, v in du_lieu.items()]
    hang_vp = [(t, ten_vp.get(t, t), VAT_PHAM) for t in NGUON_VAT_PHAM]
    cot = 8
    so_hang_sv = -(-len(hang_sv) // cot)
    so_hang_vp = -(-len(hang_vp) // cot)
    tieu_de = 56
    W = cot * O_W + (cot + 1) * 6
    H = tieu_de + (so_hang_sv + so_hang_vp) * (O_H + 6) + 6 + 40
    nen = Image.new("RGBA", (W, H), (226, 206, 168, 255))
    d = ImageDraw.Draw(nen)
    d.text((12, 14), f"Ảnh thẻ nét (trái, thu nhỏ vào ô) cạnh sprite x1 (phải): {len(hang_sv)} sinh vật, {len(hang_vp)} vật phẩm",
           fill=CHU, font=font(24))
    y = tieu_de
    for i, (ten, chu, phan) in enumerate(hang_sv):
        r, c = divmod(i, cot)
        nen.alpha_composite(o_xem(ten, chu, phan), (6 + c * (O_W + 6), y + r * (O_H + 6)))
    y += so_hang_sv * (O_H + 6) + 4
    d.text((12, y + 6), "Vật phẩm (vat-pham/nguon/sheet-can-cau-mem.webp)", fill=CHU, font=font(22))
    y += 40
    for i, (ten, chu, phan) in enumerate(hang_vp):
        r, c = divmod(i, cot)
        nen.alpha_composite(o_xem(ten, chu, phan), (6 + c * (O_W + 6), y + r * (O_H + 6)))
    ra = SINH_VAT / "xem" / "the-net.png"
    nen.convert("RGB").save(ra, optimize=True)
    print(f"-> {ra.relative_to(SINH_VAT.parent)} {nen.size}")


def anh_xem_mo_rong() -> None:
    # Bảng duyệt dùng đúng ba bản game nạp: đợt 8 (mở rộng lần đầu), đợt 9 (đợt 2).
    du_lieu = json.loads((SINH_VAT / "du-lieu.json").read_text(encoding="utf-8"))
    ids = [ten for ten, v in du_lieu.items() if v["dot"] == 8]
    ids_2 = [ten for ten, v in du_lieu.items() if v["dot"] == 9]
    bang = [(ids, "mo-rong.png")]
    if ids_2:
        bang.append((ids_2, "mo-rong-dot-2.png"))
    for chon, ten_anh in bang:
        cot, ow, oh, dau = 4, 430, 270, 54
        nen = Image.new("RGBA", (cot * (ow + 2) + 6, -(-len(chon) // cot) * (oh + 2) + dau + 4), (226, 206, 168, 255))
        ImageDraw.Draw(nen).text((12, 12), f"Mở rộng: {len(chon)} mục - thẻ nét, x1 x3, ảnh cảnh", font=font(24), fill=CHU)
        for i, ten in enumerate(chon):
            o = Image.new("RGBA", (ow, oh), NEN + (255,))
            the = Image.open(SINH_VAT / "anh" / "the" / f"{ten}.webp").convert("RGBA")
            the.thumbnail((195, 180), Image.Resampling.LANCZOS)
            o.alpha_composite(the, (8, 20))
            x1 = Image.open(SINH_VAT / "anh" / "x1" / f"{ten}.png").convert("RGBA")
            x1 = x1.resize((x1.width * 3, x1.height * 3), Image.Resampling.NEAREST)
            o.alpha_composite(x1, (210, 35))
            canh = Image.open(SINH_VAT / "anh" / "canh" / f"{ten}.png").convert("RGBA")
            canh.thumbnail((150, 55), Image.Resampling.LANCZOS)
            o.alpha_composite(canh, (220, 190))
            ImageDraw.Draw(o).text((8, 235), du_lieu[ten]["ten"], fill=CHU, font=font(16))
            nen.alpha_composite(o, (6 + i % cot * (ow + 2), dau + i // cot * (oh + 2)))
        ra = SINH_VAT / "xem" / ten_anh
        nen.convert("RGB").save(ra, optimize=True)
        print(f"-> {ra.relative_to(SINH_VAT.parent)} {nen.size}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--xem"]:
        anh_xem()
    elif sys.argv[1:] == ["--xem-mo-rong"]:
        anh_xem_mo_rong()
    else:
        da = xuat(sys.argv[1:] or None)
        print(f"{len(da)} ảnh thẻ, {len(da)} bóng")
        anh_xem()
