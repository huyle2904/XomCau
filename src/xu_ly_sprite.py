"""Xử lý ảnh AI thành sprite pixel art thật cho game Xóm Câu.

Quy trình (đúng như khi làm game thật):
1. Tách từng sprite ra khỏi tấm sheet (theo lưới, bỏ vệt rác nhỏ).
2. Thu về đúng lưới pixel mục tiêu (mỗi pixel game = 1 pixel ảnh).
3. Ép màu về bảng màu chung của cả game (không hòa trộn, không dithering).
4. Alpha nhị phân (pixel art không có bán trong suốt) + viền tối 1px.
5. Xuất PNG 1x (dùng trong game), bản phóng to x4 để xem, và atlas + JSON.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

OUTLINE = (42, 26, 20)  # nâu đen ấm, không dùng đen tuyệt đối
# Màu nhấn cho sinh vật hiếm và đồ trang trí: tím kraken, hồng, neon, đỏ, trắng sáng.
ACCENTS = [
    (58, 30, 92), (96, 52, 150), (142, 88, 204), (192, 146, 236),
    (214, 64, 142), (255, 128, 190), (255, 64, 200), (48, 196, 226),
    (140, 236, 250), (214, 40, 48), (255, 214, 64), (252, 248, 232),
]


def _nearest_palette(rgb: np.ndarray, palette: np.ndarray, chunk: int = 40000) -> np.ndarray:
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
    q = _nearest_palette(np.clip(rgb * 255, 0, 255), palette)
    out = np.zeros((target_h, target_w, 4), np.uint8)
    out[solid, :3] = q[solid]
    out[solid, 3] = 255
    if outline:
        pad = np.pad(out, ((1, 1), (1, 1), (0, 0)))
        m = pad[..., 3] == 255
        ring = ndimage.binary_dilation(m, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]]) & ~m
        pad[ring, :3] = OUTLINE
        pad[ring, 3] = 255
        out = pad
    return Image.fromarray(out, "RGBA")


def upscale(img: Image.Image, k: int) -> Image.Image:
    return img.resize((img.width * k, img.height * k), Image.Resampling.NEAREST)


def pack_atlas(sprites: dict[str, Image.Image], out_png: Path, out_json: Path, pad: int = 2) -> None:
    """Gom sprite vào 1 file atlas + JSON toạ độ (định dạng như TexturePacker 'hash')."""
    items = sorted(sprites.items(), key=lambda kv: -kv[1].height)
    width = 256
    x = y = row_h = 0
    frames = {}
    placed = []
    for name, im in items:
        if x + im.width + pad > width:
            x, y, row_h = 0, y + row_h + pad, 0
        placed.append((name, im, x, y))
        frames[name] = {"frame": {"x": x, "y": y, "w": im.width, "h": im.height}}
        x += im.width + pad
        row_h = max(row_h, im.height)
    atlas = Image.new("RGBA", (width, y + row_h), (0, 0, 0, 0))
    for name, im, px, py in placed:
        atlas.paste(im, (px, py))
    atlas.save(out_png)
    out_json.write_text(json.dumps({"frames": frames, "meta": {"image": out_png.name, "size": {"w": atlas.width, "h": atlas.height}}}, indent=1), encoding="utf-8")


def quantize_background(img: Image.Image, size: tuple[int, int], palette: np.ndarray) -> Image.Image:
    small = img.convert("RGB").resize(size, Image.Resampling.BOX)
    return Image.fromarray(_nearest_palette(np.array(small), palette), "RGB")
