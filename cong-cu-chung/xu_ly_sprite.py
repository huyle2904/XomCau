"""Hàm dùng chung để biến ảnh AI thành sprite pixel art cho game Xóm Câu (sinh vật, vật phẩm, nhân vật).

Quy trình:
1. Tách từng sprite ra khỏi tấm sheet (theo lưới, bỏ vệt rác nhỏ): `extract_sprites`, `tach_sheet`.
2. Thu về đúng lưới pixel mục tiêu (mỗi pixel game = 1 pixel ảnh): `pixelize`.
3. Ép màu về bảng màu chung của cả game (không hòa trộn, không dithering): `tai_bang_mau`, `nearest_palette`.
4. Alpha nhị phân (pixel art không có bán trong suốt) + viền tối 1 px: `them_vien`.
5. Gom sprite vào atlas + JSON: `pack_atlas`.
Lệnh xuất sinh vật ở sinh-vat/cong-cu/xuat_sinh_vat.py (icon GUI là ảnh mịn, dựng riêng ở gui/cong-cu/lam_icon.py).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from duong_dan import CONG_CU_CHUNG, SINH_VAT

OUTLINE = (42, 26, 20)  # nâu đen ấm, không dùng đen tuyệt đối
# Màu nhấn cho sinh vật hiếm và đồ trang trí: tím kraken, hồng, neon, đỏ, trắng sáng.
ACCENTS = [
    (58, 30, 92), (96, 52, 150), (142, 88, 204), (192, 146, 236),
    (214, 64, 142), (255, 128, 190), (255, 64, 200), (48, 196, 226),
    (140, 236, 250), (214, 40, 48), (255, 214, 64), (252, 248, 232),
]


def nearest_palette(rgb: np.ndarray, palette: np.ndarray, chunk: int = 40000) -> np.ndarray:
    """Ánh xạ từng màu về màu gần nhất trong bảng (khoảng cách 'redmean' gần với mắt người)."""
    flat = rgb.reshape(-1, 3).astype(np.float32)
    pal = palette.astype(np.float32)
    idx = np.empty(len(flat), dtype=np.int64)
    for s in range(0, len(flat), chunk):
        f = flat[s:s + chunk]
        rmean = (f[:, None, 0] + pal[None, :, 0]) / 2
        dr = f[:, None, 0] - pal[None, :, 0]
        dg = f[:, None, 1] - pal[None, :, 1]
        db = f[:, None, 2] - pal[None, :, 2]
        dist = (2 + rmean / 256) * dr * dr + 4 * dg * dg + (2 + (255 - rmean) / 256) * db * db
        idx[s:s + chunk] = np.argmin(dist, axis=1)
    return palette[idx].reshape(rgb.shape).astype(np.uint8)


def build_master_palette(scene: Image.Image, sheets: list[Image.Image], n_scene: int = 40,
                         n_extra: int = 24, min_dist: float = 18.0) -> np.ndarray:
    """Bảng màu chung: 40 màu từ cảnh mẫu + tối đa 24 màu riêng của sinh vật + dải màu nhấn."""
    base = np.array(scene.convert("RGB").quantize(colors=n_scene, method=Image.Quantize.MEDIANCUT)
                    .getpalette()[: n_scene * 3], dtype=np.uint8).reshape(-1, 3)
    pixels = []
    for sh in sheets:
        a = np.array(sh.convert("RGBA"))
        pixels.append(a[a[..., 3] >= 128][:, :3])
    extra_src = Image.fromarray(np.concatenate(pixels)[None, :, :].astype(np.uint8), "RGB")
    extra = np.array(extra_src.quantize(colors=n_extra * 2, method=Image.Quantize.MEDIANCUT)
                     .getpalette()[: n_extra * 2 * 3], dtype=np.uint8).reshape(-1, 3)
    pal = [tuple(c) for c in base]
    for c in extra:
        if len(pal) >= n_scene + n_extra:
            break
        d = np.sqrt(((np.array(pal, dtype=float) - c.astype(float)) ** 2).sum(1)).min()
        if d > min_dist:
            pal.append(tuple(c))
    for c in ACCENTS:
        d = np.sqrt(((np.array(pal, dtype=float) - np.array(c, dtype=float)) ** 2).sum(1)).min()
        if d > min_dist:
            pal.append(c)
    pal.append(OUTLINE)
    return np.array(pal, dtype=np.uint8)


def extract_sprites(sheet: Image.Image, cols: int, rows: int, min_frac: float = 0.02) -> list[Image.Image]:
    """Cắt sprite theo ô lưới; trong mỗi ô chỉ giữ các mảng đủ lớn (bỏ vệt nhiễu)."""
    a = np.array(sheet.convert("RGBA"))
    mask = a[..., 3] >= 128
    labels, n = ndimage.label(mask)
    sizes = ndimage.sum(mask, labels, range(1, n + 1))
    centers = ndimage.center_of_mass(mask, labels, range(1, n + 1))
    h, w = mask.shape
    cw, ch = w / cols, h / rows
    cells: dict[int, list[int]] = {}
    for idx, ((cy, cx), size) in enumerate(zip(centers, sizes), start=1):
        cell = int(cy // ch) * cols + int(cx // cw)
        cells.setdefault(cell, []).append((idx, size))
    out = []
    for cell in range(cols * rows):
        comps = cells.get(cell, [])
        if not comps:
            out.append(None)
            continue
        biggest = max(s for _, s in comps)
        keep = [i for i, s in comps if s >= biggest * min_frac]
        m = np.isin(labels, keep)
        ys, xs = np.nonzero(m)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        crop = a[y0:y1, x0:x1].copy()
        crop[..., 3] = np.where(m[y0:y1, x0:x1], 255, 0)
        out.append(Image.fromarray(crop, "RGBA"))
    return out


def pixelize(sprite: Image.Image, target_w: int, palette: np.ndarray, outline: bool = True) -> Image.Image:
    """Thu sprite về đúng lưới pixel mục tiêu, ép bảng màu, alpha nhị phân, thêm viền."""
    a = np.array(sprite.convert("RGBA")).astype(np.float32) / 255.0
    h, w = a.shape[:2]
    target_h = max(1, round(h * target_w / w))
    prem = a[..., :3] * a[..., 3:4]
    size = (target_w, target_h)
    rs = lambda ch: np.array(Image.fromarray((ch * 255).astype(np.uint8)).resize(size, Image.Resampling.BOX)) / 255.0
    alpha = rs(a[..., 3])
    rgb = np.stack([rs(prem[..., i]) for i in range(3)], -1) / np.maximum(alpha[..., None], 1e-6)
    solid = alpha >= 0.5
    # bỏ pixel lẻ loi (nhiễu)
    neighbors = ndimage.convolve(solid.astype(int), np.ones((3, 3), int), mode="constant") - solid
    solid &= neighbors >= 2
    q = nearest_palette(np.clip(rgb * 255, 0, 255), palette)
    out = np.zeros((target_h, target_w, 4), np.uint8)
    out[solid, :3] = q[solid]
    out[solid, 3] = 255
    return Image.fromarray(them_vien(out) if outline else out, "RGBA")


def them_vien(a: np.ndarray) -> np.ndarray:
    """Thêm viền 1 px màu OUTLINE quanh phần đặc (mảng RGBA alpha 0/255), ảnh nới 1 px mỗi bên."""
    pad = np.pad(a, ((1, 1), (1, 1), (0, 0)))
    m = pad[..., 3] == 255
    ring = ndimage.binary_dilation(m, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]]) & ~m
    pad[ring, :3] = OUTLINE
    pad[ring, 3] = 255
    return pad


def pack_atlas(sprites: dict[str, Image.Image], out_png: Path, out_json: Path, pad: int = 2,
               giu: dict[str, dict] | None = None) -> None:
    """Gom sprite vào 1 file atlas + JSON toạ độ (định dạng như TexturePacker 'hash'). `giu`: khung đã có (tên ->
    {"x", "y", "w", "h"}) giữ nguyên toạ độ; các sprite còn lại xếp kệ nối xuống dưới."""
    giu = giu or {}
    width = 256
    frames = {name: {"frame": dict(f)} for name, f in giu.items()}
    placed = [(name, sprites[name], f["x"], f["y"]) for name, f in giu.items()]
    x, y, row_h = 0, max((f["y"] + f["h"] + pad for f in giu.values()), default=0), 0
    for name, im in sorted(((n, im) for n, im in sprites.items() if n not in giu), key=lambda kv: -kv[1].height):
        if x + im.width + pad > width:
            x, y, row_h = 0, y + row_h + pad, 0
        placed.append((name, im, x, y))
        frames[name] = {"frame": {"x": x, "y": y, "w": im.width, "h": im.height}}
        x += im.width + pad
        row_h = max(row_h, im.height)
    atlas = Image.new("RGBA", (width, max(py + im.height for _, im, _, py in placed)), (0, 0, 0, 0))
    for name, im, px, py in placed:
        atlas.paste(im, (px, py))
    atlas.save(out_png)
    out_json.write_text(json.dumps({"frames": frames, "meta": {"image": out_png.name, "size": {"w": atlas.width, "h": atlas.height}}}, indent=1), encoding="utf-8")


# ---------- bảng màu chung, sheet sinh vật ----------

BANG_MAU = CONG_CU_CHUNG / "bang-mau-chung.npy"  # chỉ nối thêm màu ở cuối, không đổi thứ tự màu có sẵn
BANG_CU = 96  # số màu đầu (bảng gốc): mọi ảnh dựng trước khi nối thêm màu (sinh vật đợt đầu) dùng đúng chừng đó


def tai_bang_mau() -> np.ndarray:
    return np.load(BANG_MAU)


SHEET = {  # sheet sinh vật trong sinh-vat/nguon: (số cột, số hàng); ô đếm từ trái sang phải, từ trên xuống
    "sheet-ca-rac.webp": (3, 4),
    "sheet-sinh-vat-1.webp": (2, 5),  # đợt 1: dùng ô 4, 5 (cá linh, cá tra); các ô còn lại bị thay bằng đợt 2, 3
    "sheet-sinh-vat-2.webp": (2, 4),  # đợt 2: sinh lại các con lệch phong cách; dùng ô 0, 2, 4, 7, bỏ ô 1, 3, 5, 6
    "sheet-sinh-vat-3.webp": (2, 2),  # đợt 3: cá lia thia, cá hô, nón lá thủng sinh lại lần nữa; ô 1 bỏ
    "sheet-sinh-vat-4.webp": (2, 2),  # đợt 4: bánh xe đạp sinh lại cho rõ nan ở cỡ 38 px; dùng ô 1, bỏ ô 0, 2; ô 3 trống
    # 20 con đợt sau: mỗi sheet 4 con, prompt đòi một nét nhận diện to để đọc được ở 34-62 px
    "sheet-sinh-vat-5.webp": (2, 2),  # nòng nọc (ô 0 bỏ, quá mảnh ở 36 px), ếch, ốc bươu vàng, cà cuống
    "sheet-sinh-vat-6.webp": (2, 2),  # rác: bịch trà đá, heo đất, cặp lồng, nón bảo hiểm
    "sheet-sinh-vat-7.webp": (2, 2),  # trắm cỏ, cá vàng mắt lồi, rùa tai đỏ, cá koi
    "sheet-sinh-vat-8.webp": (2, 2),  # chép hóa rồng, cá sấu hoa cà, thuồng luồng con, cá nóc
    "sheet-sinh-vat-9.webp": (2, 2),  # thòi lòi, ba khía, cá lăng, trái dừa
    "sheet-sinh-vat-10.webp": (2, 2),  # nòng nọc sinh lại cho tròn gọn; dùng ô 1, bỏ ô 0, 2; ô 3 trống
    # đợt 3: 10 loài có thật, vẽ đúng loài (dáng, màu, hoa văn, vây, râu), không phụ kiện
    "sheet-sinh-vat-11.webp": (2, 2),  # bảy màu, lìm kìm, mè vinh, diêu hồng
    "sheet-sinh-vat-12.webp": (2, 2),  # hường (ô 0 bỏ: vẽ thêm râu sai loài), ba ba, thát lát, chạch lấu (ô 2, 3 thân trơn)
    "sheet-sinh-vat-13.webp": (2, 1),  # bống tượng thân trơn, leo không râu; hoa văn, râu đặt tay trên x1 (SUA_X1)
    "sheet-sinh-vat-14.webp": (2, 1),  # ô 0 cá hường không râu, vây tách màu thân, mắt to; ô 1 bản cũ không dùng
    # đợt 4: 3 con mới của Phố Cầu Son (nền trắng của ảnh AI đã xoá thành alpha, giữ nguyên bố cục)
    "sheet-sinh-vat-15.webp": (3, 1),  # cá lau kiếng (loài thật, thân chiếm sang cả ô 1 nhưng tâm ở ô 0), đồng xu, vé số
    # đợt 5: 10 con Đồi Thông Thác Bạc (nền trắng đã xoá thành alpha như đợt 4)
    "sheet-sinh-vat-16.webp": (2, 2),  # cá hồi vân, cá tầm; ô 2 (trắm đen thân cao như cá chép), ô 3 (chình cong gập) bỏ
    "sheet-sinh-vat-17.webp": (2, 2),  # trắm đen, chình hoa, cá mương, bống suối
    "sheet-sinh-vat-18.webp": (2, 2),  # cua đá, bình nước quân dụng, dép tông; ô 3 (Thần Thác Bạc thiếu viền) bỏ
    "sheet-sinh-vat-19.webp": (1, 1),  # Thần Thác Bạc (đã bóc dải sáng sát nền ngoài nét viền)
    # đợt 7: 2 con khe nứt mới (GPT Image 2, nền trắng đã xoá thành alpha như đợt 4)
    "sheet-sinh-vat-20.webp": (2, 1),  # Rùa Đá Sơn Tinh, Ốc Gạo Thần
    "sheet-le-hoi.webp": (3, 2),  # cá chép đỏ Tết, bao lì xì, bánh Trung Thu, đèn sao, bánh tro, lịch năm mới
    # đợt 8: mở rộng đủ bậc cho loài thật, khe nứt và rác Việt
    "sheet-mo-rong-1.webp": (4, 2),  # sấu, ô 1 đuối bỏ (sai đốm), tra dầu, chày; rô ba mắt, tép, ốc, cua
    "sheet-mo-rong-2.webp": (4, 2),  # rô phi, trắm cỏ, măng, bông lau; diếc, anh vũ, chiên, tầm beluga
    "sheet-mo-rong-3.webp": (4, 2),  # bống đuôi đèn, ô 1 bỏ (Năm Chèo sai dáng), rồng mây; 5 rác đầu
    "sheet-mo-rong-4.webp": (4, 2),  # 8 rác
    "sheet-mo-rong-5.webp": (4, 2),  # 8 rác
    "sheet-mo-rong-6.webp": (2, 2),  # 4 rác cuối
    "sheet-mo-rong-duoi.webp": (1, 1),  # đuối nâu xám đậm nhìn ngang chéo, thấy thân dày
    "sheet-mo-rong-ngoc.webp": (3, 1),  # tép rõ râu, ốc mắt ngọc, cua hai mai tách màu (thay ô 5-7 sheet 1)
    "sheet-mo-rong-nam-cheo.webp": (1, 1),  # cá sấu già thành tinh: rêu, ốc, sẹo, sống lưng to
    "sheet-mo-rong-dot-2-that-1.webp": (4, 2),  # đồng, he, chốt, lươn; bống cát, tai tượng, sặc điệp, mè
    "sheet-mo-rong-dot-2-that-2.webp": (2, 2),  # mại sọc, trôi Việt, lăng chấm, tỳ bà bướm
    "sheet-mo-rong-dot-2-khe-1.webp": (4, 2),  # rô lá, chốt râu, ốc lúa, chép rêu; bống xu, sặc quạt, mương đuôi, tép thông
    "sheet-mo-rong-dot-2-khe-2.webp": (1, 1),  # cua đá mắt sao
}
MIN_FRAC_SHEET_MOI = 0.05  # sheet AI mới có vài vệt nhiễu nhỏ ngoài vật; mảng dưới 5% mảng lớn nhất bị bỏ


def tach_sheet(ten_sheet: str) -> list[Image.Image]:
    """Tách mọi ô của một sheet sinh vật (đúng `extract_sprites`); sheet cũ giữ ngưỡng gốc."""
    cot, hang = SHEET[ten_sheet]
    min_frac = 0.02 if ten_sheet == "sheet-ca-rac.webp" else MIN_FRAC_SHEET_MOI
    return extract_sprites(Image.open(SINH_VAT / "nguon" / ten_sheet), cot, hang, min_frac)
