"""Pipeline xử lý ảnh 2D vẽ mềm chuẩn cho Khe Nứt Thủy Cung (AGENTS.md mục 3).

Cung cấp các bước chung cho nhân vật, trang phục, thú cưng, xe, vật phẩm và icon:
1. `tach_nen_trang` / `tach_nen_mau`: tách nền phẳng (trắng hoặc màu phẳng) bằng flood-fill từ viền + mép alpha mềm 1-2 px
   + khử ám màu viền (color decontamination / defringe), không làm mất màu trắng bên trong hình.
2. `bo_cham_vun`: loại các cụm điểm rời nhỏ quanh vật, giữ mép alpha mịn.
3. `gia_co_vien`: gia cố viền ngoài mượt bằng Euclidean distance field màu nâu đậm #3F2E2B (đồng đều nét với vật map).
4. `ap_lut_nang_am`: chỉnh tông nắng ấm ban ngày (khử trắng gắt #FFFFFF sang kem ấm, chiếu sáng nhẹ trên-trái -> dưới-phải).
5. `thu_premul`: thu nhỏ trên kênh đã nhân alpha (AREA khi thu > 2 lần rồi LANCZOS) để không viền sáng/tối.
6. `kiem_tra_manh`: tự kiểm chất lượng (số cụm rời, vệt quầng sáng, cỡ).
"""
from __future__ import annotations

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

VIEN_NAU = (63, 46, 43)       # #3F2E2B: viền chuẩn nhân vật, vật map
NAU_THAN = (54, 40, 36)       # #362824: nâu than cho vùng tối


def _to_rgba_f32(im: Image.Image | np.ndarray) -> np.ndarray:
    if isinstance(im, Image.Image):
        arr = np.array(im.convert("RGBA"), dtype=np.float32)
    else:
        arr = im.astype(np.float32)
        if arr.ndim == 2:
            arr = np.dstack([arr, arr, arr, np.full_like(arr, 255.0)])
        elif arr.shape[2] == 3:
            arr = np.dstack([arr, np.full(arr.shape[:2], 255.0, dtype=np.float32)])
    return arr


def tach_nen_trang(
    im: Image.Image | np.ndarray,
    nguong_nen: float = 36.0,
    lo_trong: bool = False,
    lo_min: int = 180,
) -> np.ndarray:
    """Tách nền trắng phẳng (#FFFFFF) thành RGBA uint8 có mép alpha mềm + khử viền trắng.

    Chỉ xoá vùng gần trắng nối thông với mép ảnh (không xoá áo trắng bên trong viền).
    Nếu `lo_trong=True`, xoá thêm các lỗ trắng kín lớn hơn `lo_min` px (ví dụ khe giữa tay và thân).
    """
    arr = _to_rgba_f32(im)
    rgb = arr[..., :3]
    dist_w = np.sqrt(((255.0 - rgb) ** 2).sum(axis=2))
    seed = dist_w < nguong_nen

    lbl, n = ndimage.label(seed)
    border_ids = set(lbl[0, :]) | set(lbl[-1, :]) | set(lbl[:, 0]) | set(lbl[:, -1])
    border_ids.discard(0)
    ext_bg = np.isin(lbl, list(border_ids))

    if lo_trong and n > 0:
        sizes = ndimage.sum_labels(np.ones_like(seed, dtype=np.int32), lbl, np.arange(1, n + 1))
        for idx, sz in enumerate(sizes, start=1):
            if idx not in border_ids and sz >= lo_min:
                # Chỉ coi là lỗ nền nếu thực sự gần trắng tinh (không phải áo kem #FFF4DF)
                mean_d = dist_w[lbl == idx].mean()
                if mean_d < 16.0:
                    ext_bg |= (lbl == idx)

    near_ext = ndimage.binary_dilation(ext_bg, iterations=2) & (dist_w < 155.0)
    fg_core = (~ext_bg) & (~near_ext)

    alpha = np.where(ext_bg, 0.0, 1.0).astype(np.float32)
    band = ndimage.binary_dilation(ext_bg, iterations=2) & (~ext_bg)
    outline_dist = float(np.sqrt(((255.0 - np.array(VIEN_NAU, dtype=np.float32)) ** 2).sum()))
    band_a = np.clip((dist_w - 10.0) / (outline_dist * 0.58), 0.0, 1.0)
    alpha = np.where(band, band_a, alpha)
    alpha = np.where(fg_core, 1.0, alpha)

    # Khử viền trắng (color decontamination): thay màu mép bán trong suốt bằng màu đặc gần nhất
    _, inds = ndimage.distance_transform_edt(~fg_core, return_indices=True)
    nearest_rgb = rgb[inds[0], inds[1]]
    rgb_clean = rgb.copy()
    semi = (alpha > 0.01) & (alpha < 0.99)
    rgb_clean[semi] = nearest_rgb[semi]
    rgb_clean[alpha <= 0.01] = 0.0

    return np.dstack([
        np.clip(rgb_clean, 0, 255).astype(np.uint8),
        np.clip(alpha * 255.0, 0, 255).astype(np.uint8),
    ])


def khử_quang_vien(rgba: np.ndarray, nguong_dac: float = 0.85) -> np.ndarray:
    """Làm sạch màu ở dải mép bán trong suốt bằng màu pixel đặc gần nhất (chống viền sáng/xám khi lọc tuyến tính)."""
    arr = _to_rgba_f32(rgba)
    a = arr[..., 3] / 255.0
    dac = a >= nguong_dac
    if not dac.any():
        return rgba.astype(np.uint8)
    _, inds = ndimage.distance_transform_edt(~dac, return_indices=True)
    nearest = arr[inds[0], inds[1], :3]
    out_rgb = arr[..., :3].copy()
    mep = (a > 0.004) & (~dac)
    out_rgb[mep] = nearest[mep]
    out_rgb[a <= 0.004] = 0.0
    return np.dstack([np.clip(out_rgb, 0, 255), np.clip(arr[..., 3], 0, 255)]).astype(np.uint8)


def bo_cham_vun(rgba: np.ndarray, ti_le_min: float = 0.01, dt_min: int = 24) -> np.ndarray:
    """Loại bỏ các chấm vụn, mảnh rác rời nhỏ hơn `max(dt_min, ti_le_min * mảng_lớn_nhất)`."""
    arr = rgba.copy()
    m = arr[..., 3] > 20
    lbl, n = ndimage.label(m, structure=np.ones((3, 3), dtype=int))
    if n <= 1:
        return arr
    sizes = ndimage.sum_labels(np.ones_like(m, dtype=np.int32), lbl, np.arange(1, n + 1))
    nguong = max(dt_min, int(sizes.max() * ti_le_min))
    giu = np.zeros(n + 1, dtype=bool)
    for i, sz in enumerate(sizes, start=1):
        if sz >= nguong:
            giu[i] = True
    mask_keep = ndimage.binary_dilation(giu[lbl], iterations=2)
    arr[~mask_keep] = 0
    return arr


def lam_muot_mep(rgba: np.ndarray, sigma: float = 0.85, doc: float = 0.35) -> np.ndarray:
    """Khử bậc thang/răng cưa trên mép alpha của ảnh cũ bằng Gauss + dốc hẹp, giữ màu không viền đen."""
    arr = _to_rgba_f32(rgba)
    a = arr[..., 3] / 255.0
    dac = a > 0.45
    if not dac.any():
        return rgba.astype(np.uint8)
    _, inds = ndimage.distance_transform_edt(~dac, return_indices=True)
    rgb = arr[inds[0], inds[1], :3]
    a_blur = ndimage.gaussian_filter(a, sigma=sigma)
    a_new = np.clip((a_blur - 0.5) / doc + 0.5, 0.0, 1.0)
    rgb[a_new <= 0.004] = 0.0
    return np.dstack([np.clip(rgb, 0, 255), np.clip(a_new * 255.0, 0, 255)]).astype(np.uint8)


def gia_co_vien(
    rgba: np.ndarray,
    do_day: float = 2.0,
    mau: tuple[int, int, int] = VIEN_NAU,
) -> np.ndarray:
    """Bọc viền ngoài mềm mượt bằng Euclidean distance field (không răng cưa) màu nâu đậm #3F2E2B."""
    if do_day <= 0:
        return rgba.astype(np.uint8)
    arr = _to_rgba_f32(rgba)
    pad = int(np.ceil(do_day)) + 3
    arr = np.pad(arr, ((pad, pad), (pad, pad), (0, 0)))
    rgb = arr[..., :3] / 255.0
    a = arr[..., 3] / 255.0

    solid = a >= 0.5
    if not solid.any():
        return rgba.astype(np.uint8)
    dist_out = ndimage.distance_transform_edt(~solid)
    out_a = np.clip((do_day + 0.65 - dist_out) / 1.3, 0.0, 1.0)

    col = np.array(mau, dtype=np.float32) / 255.0
    final_a = np.clip(a + out_a * (1.0 - a), 0.0, 1.0)
    final_rgb = np.where(
        final_a[..., None] > 1e-4,
        (rgb * a[..., None] + col * (out_a * (1.0 - a))[..., None]) / np.maximum(final_a[..., None], 1e-4),
        0.0,
    )
    return np.dstack([
        np.clip(final_rgb * 255.0, 0, 255).astype(np.uint8),
        np.clip(final_a * 255.0, 0, 255).astype(np.uint8),
    ])


def ap_lut_nang_am(
    rgba: np.ndarray,
    cuong_do_am: float = 1.0,
    bong_cheo: float = 1.0,
) -> np.ndarray:
    """Chỉnh tông ánh nắng ban ngày ấm đồng nhất với map Bãi Biển (khử trắng gắt, chiếu sáng trên-trái -> dưới-phải)."""
    arr = _to_rgba_f32(rgba)
    rgb = arr[..., :3] / 255.0
    a = arr[..., 3] / 255.0

    # 1. Nâng vùng đen tuyền về nâu than ấm (#362824) theo AGENTS.md mục 3
    luma = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    dark_w = np.clip((0.18 - luma) / 0.18, 0.0, 1.0)[..., None]
    nau = np.array(NAU_THAN, dtype=np.float32) / 255.0
    rgb = rgb * (1.0 - 0.65 * dark_w) + np.maximum(rgb, nau) * (0.65 * dark_w)

    # 2. Tông nắng ấm (hạ kênh xanh lam nhẹ để màu trắng thành kem ấm #FFF4DF)
    mult = 1.0 + cuong_do_am * np.array([0.012, -0.030, -0.110], dtype=np.float32)
    rgb = np.clip(rgb * mult, 0.0, 1.0)

    # 3. Đổ sáng/tối dịu từ trên-trái sang dưới-phải (chỉ tác động lên vùng không phải nét viền tối)
    if bong_cheo > 0:
        H, W = rgb.shape[:2]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        g = (xx / max(W - 1, 1)) * 0.55 + (yy / max(H - 1, 1)) * 0.45
        sun = 1.0 + bong_cheo * (0.035 - 0.125 * g)
        tint = np.stack([sun, sun * (1.0 - 0.012 * bong_cheo), sun * (1.0 - 0.035 * bong_cheo)], axis=-1)
        shade_mask = np.clip((luma - 0.22) / 0.14, 0.0, 1.0)[..., None]
        rgb = np.clip(rgb * (1.0 - shade_mask + shade_mask * tint), 0.0, 1.0)

    rgb[a <= 0.004] = 0.0
    return np.dstack([
        np.clip(rgb * 255.0, 0, 255).astype(np.uint8),
        np.clip(arr[..., 3], 0, 255).astype(np.uint8),
    ])


def thu_premul(im: Image.Image | np.ndarray, rong: int, cao: int) -> Image.Image:
    """Thu nhỏ (hoặc đổi cỡ) trên kênh màu đã nhân alpha: dùng INTER_AREA khi thu > 2 lần rồi LANCZOS."""
    arr = _to_rgba_f32(im) / 255.0
    h, w = arr.shape[:2]
    rong, cao = max(1, int(rong)), max(1, int(cao))
    if w == rong and h == cao:
        return Image.fromarray(np.clip(arr * 255.0, 0, 255).astype(np.uint8), "RGBA")

    pm = np.dstack([arr[..., :3] * arr[..., 3:4], arr[..., 3:4]])
    # Nếu thu mạnh (> 2.2x), hạ trung gian bằng INTER_AREA về 2x đích rồi LANCZOS để tránh răng cưa tần số cao
    if w > rong * 2.2 or h > cao * 2.2:
        mw, mh = max(rong * 2, 1), max(cao * 2, 1)
        pm = cv2.resize(pm, (mw, mh), interpolation=cv2.INTER_AREA)

    # LANCZOS từng kênh trên premultiplied float32
    def _lanczos(ch: np.ndarray) -> np.ndarray:
        return np.array(
            Image.fromarray(np.clip(ch * 255.0, 0, 255).astype(np.uint8)).resize((rong, cao), Image.Resampling.LANCZOS),
            dtype=np.float32,
        ) / 255.0

    na = _lanczos(pm[..., 3])
    nrgb = np.stack([_lanczos(pm[..., c]) for c in range(3)], axis=-1)
    nrgb = np.where(na[..., None] > 1e-4, nrgb / np.maximum(na[..., None], 1e-4), 0.0)
    out = np.dstack([
        np.clip(nrgb * 255.0, 0, 255).astype(np.uint8),
        np.clip(na * 255.0, 0, 255).astype(np.uint8),
    ])
    return Image.fromarray(out, "RGBA")


def cat_sat(rgba: np.ndarray, le: int = 2) -> tuple[np.ndarray, tuple[int, int]]:
    """Cắt sát theo alpha > 4 kèm lề `le` px; trả về (ảnh cắt, (x0, y0))."""
    H, W = rgba.shape[:2]
    ys, xs = np.where(rgba[..., 3] > 4)
    if not len(ys):
        return rgba[:1, :1], (0, 0)
    y0, y1 = max(0, int(ys.min()) - le), min(H, int(ys.max()) + 1 + le)
    x0, x1 = max(0, int(xs.min()) - le), min(W, int(xs.max()) + 1 + le)
    return rgba[y0:y1, x0:x1], (x0, y0)


def kiem_tra_manh(rgba: np.ndarray, ten: str = "") -> dict:
    """Tự kiểm chất lượng mảnh mềm: đếm cụm rời nhỏ, kiểm quầng trắng ở mép bán trong suốt."""
    a = rgba[..., 3]
    m = a > 20
    lbl, n = ndimage.label(m, structure=np.ones((3, 3), dtype=int))
    cum_vun = 0
    if n > 1:
        sizes = ndimage.sum_labels(np.ones_like(m, dtype=np.int32), lbl, np.arange(1, n + 1))
        cum_vun = int((sizes < max(12, sizes.max() * 0.008)).sum())
    semi = (a > 10) & (a < 220)
    quang_trang = 0
    if semi.any():
        rgb_s = rgba[semi, :3].astype(np.int32)
        quang_trang = int(((rgb_s[:, 0] > 235) & (rgb_s[:, 1] > 235) & (rgb_s[:, 2] > 235)).sum())
    return {"ten": ten, "co": (int(rgba.shape[1]), int(rgba.shape[0])), "cum": int(n), "cum_vun": cum_vun, "quang_trang": quang_trang}
