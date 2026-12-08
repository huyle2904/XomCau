"""Dựng bộ nhân vật 2D vẽ mềm chuẩn (Hướng A — không pixel, không răng cưa, tỉ lệ chibi ~1.7 đầu đồng tông Bãi Biển).

Nguồn trong nhan-vat/nguon/mem/:
- nam-chuan-3-huong.jpg : 3 hướng (xuống, trái, lên), tóc ngắn, áo gile san hô, quần jean lật gấu, dép da.
- nu-chuan-3-huong.jpg  : 3 hướng, tóc đuôi ngựa buộc nơ san hô, váy yếm xanh trời, dép da.
- ao-khoac-3-huong.jpg  : 3 hướng, tóc bob mái bằng, áo khoác gió xanh ngọc, quần short kaki, giày thể thao.
- bieu-cam-6.jpg        : 6 biểu cảm gương mặt chính diện (bình thường, vui, tập trung, ngạc nhiên, kéo, buồn).
- non-4-mau.jpg         : 4 nón tách rời 3 hướng (mũ rơm, mũ tai bèo, mũ lưỡi trai, mũ len).

Ra:
- nhan-vat/anh/mem/atlas-<n>.png + rig-mem.json (định dạng tương thích game/rig-mem.js)
- nhan-vat/xem/soat-rig-mem.png (bảng kiểm duyệt mảnh, biểu cảm, đồ, nón và tư thế xoay khớp)

Chạy: python nhan-vat/cong-cu/dung_mem.py
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import NHAN_VAT  # noqa: E402
import xu_ly_mem as M  # noqa: E402

NGUON = NHAN_VAT / "nguon" / "mem"
RA = NHAN_VAT / "anh" / "mem"
XEM = NHAN_VAT / "xem" / "soat-rig-mem.png"

HUONG = ("xuong", "trai", "len")
O_DO = ("toc", "ao", "quan", "dep", "non")
THU_TU_LOP = ("quan", "ao", "dep", "mat", "toc", "non")

# Khung chuẩn hoá ở độ phân giải nguồn (cao người = 746 px, chân ở y = AY_GOC)
CAN_W, CAN_H = 520, 860
AX_GOC, AY_GOC = 260, 820
CAO_GOC = 746

# Tỉ lệ chibi ~1.7 đầu (đầu phóng to hơn nhẹ so với thân, ăn khớp khối tròn với vật map Bãi Biển)
# Ở độ phân giải atlas: cao nhân vật ~360 px -> tiLeAnh = 94 / 360 = 0.26111 (đơn vị rig mỗi px atlas)
S_DAU = 0.545
S_THAN_X = 0.485
S_THAN_Y = 0.425
TI_LE_ANH = 94.0 / 360.0  # ~0.26111, khớp chiều cao nhân vật ~94 đơn vị rig (= 57 ô map)

# Mốc giải phẫu trên khung nguồn chuẩn hoá (tính từ đỉnh đầu y0 = AY_GOC - CAO_GOC = 74)
Y0_GOC = AY_GOC - CAO_GOC  # 74
Y_CO = Y0_GOC + 306        # đáy cằm / cổ (~41%)
Y_VAI = Y0_GOC + 358       # tâm khớp vai (~48%)
Y_EO = Y0_GOC + 502        # ranh dưới áo / eo (~67%)
Y_HONG = Y0_GOC + 520      # tâm khớp hông (~70%)
Y_CO_CHAN = Y0_GOC + 662   # ranh trên dép/giày (~89%)
TOI_XA = 0.84              # tay xa, chân xa ở hướng ngang tối hơn nhẹ để tách chiều sâu


# ===================================================================== tiện ích ảnh & màu
def tach_3_huong(ten_file: str) -> dict[str, np.ndarray]:
    """Tách 3 hướng (xuong, trai, len) từ sheet 3:2 nền trắng, đặt chuẩn vào khung CAN_W x CAN_H."""
    rgba = M.tach_nen_trang(Image.open(NGUON / ten_file))
    rgba = M.bo_cham_vun(rgba, ti_le_min=0.002, dt_min=30)
    mask = rgba[..., 3] > 20
    H, W = mask.shape
    col = mask.any(0)
    segs, ins = [], False
    for x in range(W):
        if col[x] and not ins:
            x0 = x
            ins = True
        elif not col[x] and ins:
            if x - x0 > 80:
                segs.append((x0, x))
            ins = False
    if ins and W - x0 > 80:
        segs.append((x0, W))
    assert len(segs) == 3, f"{ten_file}: tìm thấy {len(segs)} hình thay vì 3"

    ra = {}
    for hg, (x0, x1) in zip(HUONG, segs):
        sub = rgba[:, x0:x1]
        ys = np.where(sub[..., 3] > 20)[0]
        y0, y1 = int(ys.min()), int(ys.max()) + 1
        crop = sub[y0:y1]
        ch, cw = crop.shape[:2]
        sc = CAO_GOC / ch
        nw, nh = round(cw * sc), CAO_GOC
        im_r = np.array(M.thu_premul(crop, nw, nh))
        cv = np.zeros((CAN_H, CAN_W, 4), dtype=np.uint8)
        # Căn giữa ngang theo dải cổ chân/bàn chân (y 85%..96%) để đuôi tóc hay váy xoè không làm lệch ngang 3 phom
        m_chan = im_r[int(nh * 0.85):int(nh * 0.96), :, 3] > 20
        xs_t = np.where(m_chan.any(0))[0]
        cx_crop = int(round(0.5 * (xs_t.min() + xs_t.max()))) if len(xs_t) else nw // 2
        target_cx = (AX_GOC - 7) if hg == "trai" else AX_GOC
        dx = target_cx - cx_crop
        dy = AY_GOC - nh
        sx0, sx1 = max(0, -dx), min(nw, CAN_W - dx)
        sy0, sy1 = max(0, -dy), min(nh, CAN_H - dy)
        cv[dy + sy0:dy + sy1, dx + sx0:dx + sx1] = im_r[sy0:sy1, sx0:sx1]
        ra[hg] = cv
    return ra


def to_hsv_mask_recolor(
    rgba: np.ndarray,
    mask: np.ndarray,
    hue_target: float | None = None,
    sat_scale: float = 1.0,
    val_scale: float = 1.0,
    sat_set: float | None = None,
    val_bias: float = 0.0,
) -> np.ndarray:
    """Đổi màu vùng vải (mask) bằng HSV, giữ nguyên sáng tối cel-shaded và tuyệt đối không đụng viền nâu #3F2E2B."""
    out = rgba.copy()
    rgb = rgba[..., :3]
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
    # Không đụng pixel viền tối #3F2E2B (luma < 62) hoặc trong suốt; vẫn đổi màu nếp gấp vải tối
    luma = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    m = mask & (rgba[..., 3] > 15) & (luma > 64)
    if not m.any():
        return out
    # Mở rộng mượt nhẹ ở mép vùng vải để không lộ viền màu cũ
    w = ndimage.gaussian_filter(m.astype(np.float32), 0.8)
    w = np.clip(w, 0.0, 1.0) * (luma > 60) * (rgba[..., 3] > 10)
    h2, s2, v2 = hsv[..., 0].copy(), hsv[..., 1].copy(), hsv[..., 2].copy()
    if hue_target is not None:
        h2 = np.full_like(h2, hue_target % 180.0)
    if sat_set is not None:
        s2 = np.clip(s2 * 0.25 + sat_set * 0.75, 0, 255)
    else:
        s2 = np.clip(s2 * sat_scale, 0, 255)
    v2 = np.clip(v2 * val_scale + val_bias, 0, 255)
    hsv_new = np.stack([h2, s2, v2], axis=-1).astype(np.uint8)
    rgb_new = cv2.cvtColor(hsv_new, cv2.COLOR_HSV2RGB).astype(np.float32)
    blended = rgb.astype(np.float32) * (1.0 - w[..., None]) + rgb_new * w[..., None]
    out[..., :3] = np.clip(blended, 0, 255).astype(np.uint8)
    return out


def la_da(rgb: np.ndarray) -> np.ndarray:
    """Nhận diện vùng da ấm (#F5A85C và bóng da) chính xác."""
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    return (r > 180) & (g > 110) & (g < 215) & (b > 55) & (b < 165) & (r - b > 65) & (r - g > 25) & (r - g < 105)


def la_vien(rgb: np.ndarray) -> np.ndarray:
    luma = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    return luma < 86


def la_toc_nau(rgb: np.ndarray) -> np.ndarray:
    """Nhận diện vùng tóc nâu hạt dẻ (cả highlight tóc sáng hơn) và không bắt nhầm da sáng."""
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    luma = 0.299 * r + 0.587 * g + 0.114 * b
    return (luma >= 45) & (luma < 152) & (r >= g) & (g >= b - 8) & (r - b >= 12) & (r < 195) & (~la_da(rgb))


def la_ao_do_gile(rgb: np.ndarray) -> np.ndarray:
    """Áo gile đỏ san hô (nam-chuan, kể cả nếp gấp tối ở cổ/vai), không bắt nhầm da tay hay áo thun kem."""
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    base = (r > 120) & (g < 140) & (b < 125) & (r - g > 38) & (r - b > 48) & (~la_da(rgb))
    return base


def la_ao_thun_kem(rgb: np.ndarray) -> np.ndarray:
    """Vùng vải áo thun kem/trắng (không bắt da hay viền nâu)."""
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    return (r > 175) & (g > 160) & (b > 125) & (r - b < 85) & (~la_da(rgb))


def la_quan_jean(rgb: np.ndarray) -> np.ndarray:
    """Quần jean xanh (nam-chuan)."""
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    return (b > r + 15) & (b > 105) & (g > 85)


def la_vay_xanh(rgb: np.ndarray) -> np.ndarray:
    """Váy yếm xanh trời (nu-chuan)."""
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    return (b > r + 15) & (g > r + 5) & (b > 130)


def la_khoac_ngoc(rgb: np.ndarray) -> np.ndarray:
    """Áo khoác xanh ngọc (ao-khoac)."""
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    return (g > r + 20) & (b > r + 20) & (g > 90)


def la_kaki(rgb: np.ndarray) -> np.ndarray:
    """Quần short kaki (ao-khoac)."""
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    return (r > 130) & (r < 225) & (g > 110) & (g < 195) & (b > 75) & (b < 155) & (r - b > 35) & (r - g < 45) & (~la_da(rgb))


def la_giay_san_ho(rgb: np.ndarray) -> np.ndarray:
    """Phần vải đỏ san hô của giày thể thao (ao-khoac)."""
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    return (r > 175) & (r - g > 45) & (r - b > 55)


def la_dep_nau(rgb: np.ndarray) -> np.ndarray:
    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
    return (r > 100) & (r < 215) & (g > 60) & (g < 155) & (b > 30) & (b < 115) & (r - b > 45) & (~la_da(rgb))


def cat_va_thu(
    rgba: np.ndarray,
    sx: float,
    sy: float,
    ax: float,
    ay: float,
    vien_them: float = 0.0,
    lut: bool = True,
    giu_vun: bool = False,
) -> tuple[Image.Image, float, float]:
    """Dọn chấm vụn + áp LUT nắng ấm + gia cố viền mượt + thu premultiplied về cỡ atlas -> (ảnh cắt sát, x_rig, y_rig)."""
    clean = rgba if giu_vun else M.bo_cham_vun(rgba, ti_le_min=0.008, dt_min=55)
    sub, (x0, y0) = M.cat_sat(clean, le=10)
    if sub.shape[0] <= 2 or sub.shape[1] <= 2:
        return Image.new("RGBA", (2, 2)), 0.0, 0.0
    if lut:
        sub = M.ap_lut_nang_am(sub, cuong_do_am=0.92, bong_cheo=0.82)
    if vien_them > 0:
        pad = int(np.ceil(vien_them)) + 3
        sub = M.gia_co_vien(sub, do_day=vien_them)
        x0 -= pad
        y0 -= pad
    sub = M.khử_quang_vien(sub)
    nh = max(2, round(sub.shape[0] * sy))
    nw = max(2, round(sub.shape[1] * sx))
    im = M.thu_premul(sub, nw, nh)
    arr = np.array(im)
    if not giu_vun:
        arr = M.bo_cham_vun(arr, ti_le_min=0.006, dt_min=16)
    arr, (cx0, cy0) = M.cat_sat(arr, le=2)
    im = Image.fromarray(arr, "RGBA")
    # Toạ độ góc trên-trái theo hệ rig (gốc tại chân (ax, ay))
    rx = round((x0 * sx + cx0 - ax * sx) * TI_LE_ANH, 4)
    ry = round((y0 * sy + cy0 - ay * sy) * TI_LE_ANH, 4)
    return im, rx, ry


# ===================================================================== cắt đầu, tóc, gương mặt
def tao_dau_troc_va_toc(views_nam: dict, views_nu: dict, views_khoac: dict):
    """Tạo đầu trọc mịn (không mắt, không tóc), tóc chuẩn 3 hướng (nam, nữ, bob + biến thể màu), và mặt 7 biểu cảm."""
    dau_troc = {}
    toc = {k: {} for k in ("toc-ngan", "toc-xoan", "toc-ong-ba", "toc-duoi-ngua", "toc-no-hong", "toc-bui", "toc-bui-bac", "toc-mai-bang")}

    # --- 1. Tách đầu trọc sạch cho xuong & trai (từ nam-chuan, xoá mặt và tóc bằng inpaint mịn + sọ tròn) ---
    for hg in HUONG:
        img = views_nam[hg].copy()
        H, W = img.shape[:2]
        yy, xx = np.mgrid[0:H, 0:W]
        # Lấy vùng đầu (trên Y_CO + 18 px cổ)
        head_mask = (img[..., 3] > 15) & (yy < Y_CO + 22)
        if hg == "len":
            # Hướng sau: đầu trọc tròn đơn giản làm nền dưới tóc (cổ ngắn gọn, không viền ngang đáy cổ để không đè lên cổ áo)
            cv = np.zeros((H, W, 4), dtype=np.uint8)
            cx, cy = AX_GOC, Y0_GOC + 195
            el = (((xx - cx) / 100.0) ** 2 + ((yy - cy) / 102.0) ** 2) <= 1.0
            ear_l = (((xx - (cx - 102)) / 24.0) ** 2 + ((yy - (cy + 30)) / 30.0) ** 2) <= 1.0
            ear_r = (((xx - (cx + 102)) / 24.0) ** 2 + ((yy - (cy + 30)) / 30.0) ** 2) <= 1.0
            neck = (np.abs(xx - cx) <= 26) & (yy >= cy + 85) & (yy <= Y_CO + 26)
            shape = el | ear_l | ear_r | neck
            cv[shape] = [245, 168, 96, 255]
            cv[shape & (yy > cy + 68)] = [225, 140, 74, 255]
            cv = M.gia_co_vien(cv, do_day=6.5)
            pad = int(np.ceil(6.5)) + 3
            res_len = cv[pad:pad + H, pad:pad + W]
            # Cắt bỏ đúng dải viền ngang dưới đáy cổ (chừa đủ cổ 18px để cắn/nhún không hở và không đè vệt đen lên cổ áo khoác)
            res_len[yy > Y_CO + 18, 3] = 0
            dau_troc[hg] = res_len
        elif hg == "xuong":
            # Đầu trọc mặt trước SẠCH TUYỆT ĐỐI: chỉ giữ da đầu/má/tai/cằm và cổ da trơn — TUYỆT ĐỐI không dính cổ áo gile hay sừng tóc trên tai!
            rgb = img[..., :3].copy()
            a = img[..., 3].copy()
            cx, cy = AX_GOC, Y0_GOC + 198
            cranium = (((xx - cx) / 100.0) ** 2 + ((yy - cy) / 103.0) ** 2) <= 1.0
            jaw = (((xx - cx) / 96.0) ** 2 + ((yy - (Y0_GOC + 224)) / 80.0) ** 2) <= 1.0
            ear_l = (((xx - (cx - 101)) / 22.0) ** 2 + ((yy - (Y0_GOC + 226)) / 27.0) ** 2) <= 1.0
            ear_r = (((xx - (cx + 101)) / 22.0) ** 2 + ((yy - (Y0_GOC + 226)) / 27.0) ** 2) <= 1.0
            neck_plug = (np.abs(xx - cx) <= 24) & (yy >= Y_CO - 14) & (yy <= Y_CO + 34)
            skin_px = la_da(rgb) & (a > 120) & (yy > Y0_GOC + 145) & (yy < Y_CO - 4)
            skin_med = np.median(rgb[skin_px], axis=0).astype(np.uint8)
            skin_shade = np.clip(skin_med.astype(int) - np.array([20, 26, 22]), 0, 255).astype(np.uint8)
            out = np.zeros((H, W, 4), dtype=np.uint8)
            keep_base = cranium | jaw | ear_l | ear_r | neck_plug
            out[keep_base, :3] = skin_med
            out[keep_base, 3] = 255
            # Đổ bóng cằm & cổ dịu cel-shaded đồng tông
            out[(jaw | cranium) & (yy > Y0_GOC + 286), :3] = skin_shade
            out[neck_plug & (yy >= Y_CO - 2), :3] = skin_shade
            # Chép nét hốc tai trong mượt từ ảnh gốc (chỉ bên trong ellipse tai, bỏ sừng tóc ngoài)
            ear_inner = (
                ((((xx - (cx - 100)) / 15.0) ** 2 + ((yy - (Y0_GOC + 228)) / 18.0) ** 2) <= 1.0)
                | ((((xx - (cx + 100)) / 15.0) ** 2 + ((yy - (Y0_GOC + 228)) / 18.0) ** 2) <= 1.0)
            ) & (a > 120) & (~la_toc_nau(rgb))
            out[ear_inner, :3] = rgb[ear_inner]
            out = M.lam_muot_mep(out, sigma=0.7, doc=0.4)
            out = M.gia_co_vien(out, do_day=6.5)
            pad = int(np.ceil(6.5)) + 3
            res_x = out[pad:pad + H, pad:pad + W]
            # Cắt bỏ đúng nét viền ngang dưới đáy neck_plug, giữ đủ 24 px da cổ sạch (0 pixel cổ áo đỏ!)
            res_x[yy > Y_CO + 24, 3] = 0
            dau_troc[hg] = res_x
        else:  # trai
            # Đầu trọc hướng ngang SẠCH TUYỆT ĐỐI: giữ dáng trán/mũi/má/cằm thật (<= Y_CO - 2), bỏ hoàn toàn sừng tóc trán, nét tóc trong mặt và cổ áo gile!
            rgb = img[..., :3].copy()
            a = img[..., 3].copy()
            cx_h, cy_h = AX_GOC - 8, Y0_GOC + 198
            cranium = (((xx - cx_h) / 96.0) ** 2 + ((yy - cy_h) / 102.0) ** 2) <= 1.0
            is_hair = la_toc_nau(rgb) & (yy < Y_CO - 2)
            is_cloth = la_ao_do_gile(rgb) | ((yy >= Y_CO - 6) & la_ao_thun_kem(rgb))
            skin_px = la_da(rgb) & (a > 120) & (yy > Y0_GOC + 145) & (yy < Y_CO - 4)
            skin_med = np.median(rgb[skin_px], axis=0).astype(np.uint8)
            skin_shade = np.clip(skin_med.astype(int) - np.array([20, 26, 22]), 0, 255).astype(np.uint8)
            out = np.zeros((H, W, 4), dtype=np.uint8)
            # Chỉ lấy đúng biên mặt mũi/má/cằm phía trước (y từ 198 tới Y_CO - 2, bỏ hoàn toàn lông mày/sừng tóc ở trán)
            row_nose = np.where((la_da(rgb) & (a > 120))[Y0_GOC + 220])[0]
            nose_x = int(row_nose.min()) if len(row_nose) else AX_GOC - 110
            face_real = head_mask & (yy >= Y0_GOC + 200) & (yy <= Y_CO - 2) & (xx <= AX_GOC + 44) & (~is_hair) & (~is_cloth)
            face_real &= ~((xx > AX_GOC + 24) & (yy > Y0_GOC + 245))
            face_real &= ~((yy < Y0_GOC + 216) & (xx < nose_x + 14) & la_vien(rgb))
            neck_plug = (xx >= AX_GOC - 26) & (xx <= AX_GOC + 16) & (yy >= Y_CO - 14) & (yy <= Y_CO + 34)
            keep = cranium | face_real | neck_plug
            keep = ndimage.binary_fill_holes(keep)
            keep = ndimage.binary_opening(keep, iterations=2)
            keep = ndimage.binary_closing(keep, iterations=2)
            out[keep, :3] = skin_med
            out[keep, 3] = 255
            # Tô bóng cằm dưới & cổ
            out[keep & (yy > Y0_GOC + 286) & (yy <= Y_CO + 2), :3] = skin_shade
            out[neck_plug & (yy >= Y_CO - 2), :3] = skin_shade
            # Chép hốc tai sạch ở hướng ngang (chỉ giữ vùng da/bóng tai trong, bỏ nét tóc ngoài)
            ear_side = ((((xx - (AX_GOC + 24)) / 15.0) ** 2 + ((yy - (Y0_GOC + 230)) / 18.0) ** 2) <= 1.0) & (a > 120) & (~la_toc_nau(rgb)) & (~la_vien(rgb))
            out[ear_side, :3] = rgb[ear_side]
            out = M.lam_muot_mep(out, sigma=0.7, doc=0.4)
            out = M.gia_co_vien(out, do_day=6.5)
            pad = int(np.ceil(6.5)) + 3
            res_t = out[pad:pad + H, pad:pad + W]
            res_t[yy > Y_CO + 24, 3] = 0
            dau_troc[hg] = res_t

    # --- 2. Tách tóc cực sạch từ 3 nguồn thật (nam, nữ đuôi ngựa, bob mái bằng) ---
    def tach_toc_tu(views: dict, y_max_extra: int = 335, giu_no: bool = False) -> dict[str, np.ndarray]:
        out_t = {}
        for hg in HUONG:
            img = views[hg].copy()
            H, W = img.shape[:2]
            yy, xx = np.mgrid[0:H, 0:W]
            rgb = img[..., :3]
            a = img[..., 3] > 20
            if hg == "len":
                # Hướng sau: toàn bộ mảng tóc (và nơ buộc tóc nếu có), trừ tai và cổ da
                hair = a & (yy < Y0_GOC + y_max_extra) & (~la_da(rgb))
                # Bỏ viền áo cổ phía dưới y_co
                hair &= ~((yy > Y_CO + 2) & (np.abs(xx - AX_GOC) < 92) & (~la_toc_nau(rgb)))
            else:
                hair_core = a & (yy < Y0_GOC + y_max_extra) & la_toc_nau(rgb)
                if giu_no:
                    # Giữ thêm cục nơ san hô buộc tóc đuôi ngựa của nữ
                    r, g, b = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
                    no_hong = a & (yy > Y0_GOC + 225) & (yy < Y0_GOC + 325) & (r > 190) & (g < 145) & (b < 145) & (r - g > 65)
                    hair_core |= no_hong
                # Bỏ tuyệt đối 2 tròng mắt nâu & bóng cổ: chỉ giữ khối tóc chính lớn (>= 4500 px) + lọn tóc gáy sau tai ở hướng xuống!
                lbl, n = ndimage.label(hair_core)
                if n > 0:
                    sz = ndimage.sum_labels(np.ones_like(hair_core, int), lbl, range(1, n + 1))
                    giu = np.zeros(n + 1, bool)
                    for i, s in enumerate(sz, 1):
                        if s >= 4500:
                            giu[i] = True
                        elif hg == "xuong" and s >= 250:
                            ys_c, xs_c = np.where(lbl == i)
                            # Chỉ giữ lọn tóc gáy nằm phía dưới tai & ngoài rìa má (không bao giờ lấy mắt/mày/bóng cổ)
                            if ys_c.min() >= Y0_GOC + 245 and abs(float(xs_c.mean()) - AX_GOC) >= 68:
                                giu[i] = True
                    hair_core = giu[lbl]
                # Kéo viền nâu #3F2E2B liền kề tóc (tuyệt đối không kéo nhầm viền mắt/mày/mũi!)
                if hg == "trai":
                    fm = a & (yy >= Y0_GOC + 160) & (yy <= Y0_GOC + 270) & la_da(rgb)
                    xs_f = np.where(fm[Y0_GOC + 220])[0]
                    nx_l = int(xs_f.min()) if len(xs_f) else AX_GOC - 100
                    cam_mat = (xx < nx_l + 68) & (yy > Y0_GOC + 158) & (yy < Y0_GOC + 295)
                    hair_core &= (~cam_mat)
                    vien_ke = ndimage.binary_dilation(hair_core, iterations=6) & la_vien(rgb) & a & (yy < Y0_GOC + y_max_extra) & (~cam_mat)
                else:
                    # Vùng cấm tuyệt đối quanh 2 mắt/lông mày ở hướng chính diện
                    cam_mat = (yy >= Y0_GOC + 168) & (yy <= Y0_GOC + 252) & (np.abs(xx - AX_GOC) <= 82)
                    hair_core &= (~cam_mat)
                    vien_ke = ndimage.binary_dilation(hair_core, iterations=7) & la_vien(rgb) & a & (yy < Y0_GOC + y_max_extra) & (~cam_mat)
                hair = hair_core | vien_ke
                hair = ndimage.binary_fill_holes(hair) & a & (~la_da(rgb))
                hair &= (~cam_mat)
                # Tránh ăn xuống cổ áo nếu tóc ngắn
                if not giu_no and y_max_extra <= 350:
                    hair &= (yy < Y_CO + 18)

            res = np.zeros_like(img)
            # Làm mượt alpha biên tóc
            m_f = ndimage.gaussian_filter(hair.astype(np.float32), 0.7)
            m_f = np.clip((m_f - 0.35) / 0.45, 0.0, 1.0)
            res[..., :3] = rgb
            res[..., 3] = np.clip(img[..., 3].astype(np.float32) * m_f, 0, 255).astype(np.uint8)
            res = M.bo_cham_vun(res, ti_le_min=0.015, dt_min=80)
            res = M.khử_quang_vien(res)
            out_t[hg] = res
        return out_t

    t_nam = tach_toc_tu(views_nam, y_max_extra=325, giu_no=False)
    t_nu = tach_toc_tu(views_nu, y_max_extra=425, giu_no=True)
    t_bob = tach_toc_tu(views_khoac, y_max_extra=345, giu_no=False)

    for hg in HUONG:
        toc["toc-ngan"][hg] = t_nam[hg]
        # Tóc vàng mật ong (xoan)
        m_n = t_nam[hg][..., 3] > 20
        toc["toc-xoan"][hg] = to_hsv_mask_recolor(t_nam[hg], m_n, hue_target=21.0, sat_scale=1.15, val_scale=1.42)
        # Tóc bạc cụ ông
        toc["toc-ong-ba"][hg] = to_hsv_mask_recolor(t_nam[hg], m_n, hue_target=18.0, sat_set=14.0, val_scale=1.78, val_bias=38.0)

        # Tóc đuôi ngựa nữ + biến thể màu
        toc["toc-duoi-ngua"][hg] = t_nu[hg]
        m_nu_toc = (t_nu[hg][..., 3] > 20) & la_toc_nau(t_nu[hg][..., :3])
        toc["toc-no-hong"][hg] = to_hsv_mask_recolor(t_nu[hg], m_nu_toc, hue_target=10.0, sat_scale=0.65, val_scale=0.78)
        toc["toc-bui"][hg] = to_hsv_mask_recolor(t_nu[hg], m_nu_toc, hue_target=12.0, sat_scale=0.55, val_scale=0.72)
        toc["toc-bui-bac"][hg] = to_hsv_mask_recolor(t_nu[hg], m_nu_toc, hue_target=18.0, sat_set=14.0, val_scale=1.78, val_bias=38.0)

        # Tóc bob mái bằng
        toc["toc-mai-bang"][hg] = t_bob[hg]

    # --- 3. Tách 7 biểu cảm gương mặt siêu nét từ bieu-cam-6.jpg (xuong) + sinh khớp góc ngang (trai) ---
    mat = {hg: {} for hg in ("xuong", "trai")}
    ex_rgba = M.tach_nen_trang(Image.open(NGUON / "bieu-cam-6.jpg"))
    # Tìm đúng 6 đầu trên lưới 2 hàng x 3 cột
    ex_m = ex_rgba[..., 3] > 20
    lbl, n = ndimage.label(ex_m)
    sz = ndimage.sum_labels(np.ones_like(ex_m, int), lbl, range(1, n + 1))
    heads_raw = []
    for i, s in enumerate(sz, 1):
        if s > 5000:
            ys, xs = np.where(lbl == i)
            cy, cx = ys.mean(), xs.mean()
            heads_raw.append((int(cy > ex_rgba.shape[0] / 2), cx, ys.min(), ys.max() + 1, xs.min(), xs.max() + 1))
    heads_raw.sort(key=lambda t: (t[0], t[1]))
    assert len(heads_raw) == 6, f"bieu-cam-6: tìm thấy {len(heads_raw)} đầu"

    ten_bc = ["binh-thuong", "vui", "tap-trung", "ngac-nhien", "keo", "buon"]
    # Đo chiều cao & tâm đầu chuẩn của nam-chuan hướng xuong (từ đỉnh tóc y0 tới đáy cằm Y_CO)
    ref_h = views_nam["xuong"]
    m_ref_head = (ref_h[..., 3] > 20) & (np.arange(CAN_H)[:, None] < Y_CO + 4)
    ys_rh, xs_rh = np.where(m_ref_head)
    ref_hy0, ref_hy1 = int(ys_rh.min()), int(ys_rh.max()) + 1
    ref_h_height = ref_hy1 - ref_hy0  # ~306 px
    ref_cx = AX_GOC

    def tach_net_mat(head_crop: np.ndarray, ten: str) -> np.ndarray:
        """Đưa đầu biểu cảm về khớp toạ độ đầu nam-chuan và trích mặt nạ nét mặt (mắt, mày, miệng, má hồng, mồ hôi, nước mắt)."""
        # Bỏ phần cổ ở đáy head_crop (trên 88% chiều cao là cằm)
        ch, cw = head_crop.shape[:2]
        # Tìm đáy cằm (nơi chiều rộng co hẹp thành cổ ở 82%..95%)
        row_w = (head_crop[..., 3] > 20).sum(1)
        chin_y = int(ch * 0.88)
        for y in range(int(ch * 0.78), ch):
            if row_w[y] < cw * 0.28:
                chin_y = y
                break
        head_only = head_crop[:chin_y]
        sc = ref_h_height / head_only.shape[0]
        nw, nh = round(head_only.shape[1] * sc), ref_h_height
        hr = np.array(M.thu_premul(head_only, nw, nh))
        cv = np.zeros((CAN_H, CAN_W, 4), dtype=np.uint8)
        dx = ref_cx - nw // 2
        dy = ref_hy0 + (10 if ten != "binh-thuong" else 2)
        sx0, sx1 = max(0, -dx), min(nw, CAN_W - dx)
        sy0, sy1 = max(0, -dy), min(nh, CAN_H - dy)
        cv[dy + sy0:dy + sy1, dx + sx0:dx + sx1] = hr[sy0:sy1, sx0:sx1]

        # Chỉ giữ vùng nét mặt trong elip mặt sạch (bỏ hoàn toàn viền cằm/má ngoài để không dính vệt xám ở ngac-nhien!)
        yy, xx = np.mgrid[0:CAN_H, 0:CAN_W]
        face_oval = (((xx - ref_cx) / 80.0) ** 2 + ((yy - (Y0_GOC + 216)) / 60.0) ** 2) <= 1.0
        face_roi = face_oval & (yy >= Y0_GOC + 152) & (yy <= Y0_GOC + 270)
        rgb = cv[..., :3].astype(np.float32)
        rgb_u8 = cv[..., :3]
        # Màu da nền trung vị trong vùng mũi/má giữa
        skin_sample_roi = (xx >= ref_cx - 18) & (xx <= ref_cx + 18) & (yy >= Y0_GOC + 205) & (yy <= Y0_GOC + 235) & (cv[..., 3] > 200)
        skin_ref = np.median(rgb[skin_sample_roi], axis=0) if skin_sample_roi.any() else np.array([245.0, 168.0, 96.0])
        dist_skin = np.sqrt(((rgb - skin_ref) ** 2).sum(-1))
        a_feat = np.clip((dist_skin - 24.0) / 30.0, 0.0, 1.0)
        # Loại bỏ tóc mái nâu của chính đầu này mà KHÔNG ăn vào lông mày/mắt (lớp tóc vẽ đè trên mat nên trán luôn kín!)
        self_hair = la_toc_nau(rgb_u8) & (yy < Y0_GOC + 184)
        hair_block = self_hair | ((t_nam["xuong"][..., 3] > 210) & (yy < Y0_GOC + 166))
        # Giọt mồ hôi xanh dương ở biểu cảm kéo vẫn được giữ kể cả sát mép phải má
        r_c, g_c, b_c = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        sweat = (b_c > r_c + 25) & (b_c > 155) & (yy >= Y0_GOC + 165) & (yy <= Y0_GOC + 250) & (xx >= ref_cx + 55) & (xx <= ref_cx + 96)
        a_feat = np.where((face_roi & (~hair_block)) | sweat, a_feat, 0.0)
        out = np.zeros((CAN_H, CAN_W, 4), dtype=np.uint8)
        out[..., :3] = np.clip(rgb, 0, 255).astype(np.uint8)
        out[..., 3] = np.clip(a_feat * 255.0, 0, 255).astype(np.uint8)
        # Dọn nhiễu nhỏ < 35 px (nhưng giữ giọt nước mắt & chấm sáng)
        m_b = out[..., 3] > 35
        lb2, n2 = ndimage.label(m_b, structure=np.ones((3, 3), int))
        if n2 > 0:
            sz2 = ndimage.sum_labels(np.ones_like(m_b, int), lb2, range(1, n2 + 1))
            giu2 = np.zeros(n2 + 1, bool)
            for idx2, s2 in enumerate(sz2, 1):
                if s2 >= 35:
                    giu2[idx2] = True
            keep_m = ndimage.binary_dilation(giu2[lb2], iterations=2)
            out[~keep_m, 3] = 0
        return out

    for name, (_, _, y0, y1, x0, x1) in zip(ten_bc, heads_raw):
        mat["xuong"][name] = tach_net_mat(ex_rgba[y0:y1, x0:x1], name)

    # Tạo thêm `chop-mat` (chớp mắt) mượt: lấy nửa trên (mắt nhắm cong từ `vui`) + nửa dưới (miệng cười nhẹ từ `binh-thuong`)
    chop = mat["xuong"]["binh-thuong"].copy()
    vui = mat["xuong"]["vui"]
    y_split = Y0_GOC + 234
    chop[:y_split] = vui[:y_split]
    mat["xuong"]["chop-mat"] = chop

    # --- 4. Biểu cảm hướng ngang (`trai`): lấy trực tiếp mắt/mày/má/miệng chuẩn từ nam-chuan + biến thể sạch 4x ---
    ref_s = views_nam["trai"]
    rgb_s = ref_s[..., :3].astype(np.float32)
    yy, xx = np.mgrid[0:CAN_H, 0:CAN_W]
    face_s_mask = (ref_s[..., 3] > 20) & (yy >= Y0_GOC + 145) & (yy <= Y0_GOC + 280) & (xx <= AX_GOC + 40) & (~la_toc_nau(ref_s[..., :3]))
    row_nose = np.where(face_s_mask[Y0_GOC + 220])[0]
    nose_x = int(row_nose.min()) if len(row_nose) else AX_GOC - 110
    skin_s_roi = (xx >= nose_x + 55) & (xx <= nose_x + 95) & (yy >= Y0_GOC + 195) & (yy <= Y0_GOC + 230) & (ref_s[..., 3] > 200)
    skin_s = np.median(rgb_s[skin_s_roi], axis=0) if skin_s_roi.any() else np.array([245.0, 168.0, 96.0])
    dist_s = np.sqrt(((rgb_s - skin_s) ** 2).sum(-1))
    roi_s = (xx >= nose_x + 12) & (xx <= nose_x + 100) & (yy >= Y0_GOC + 150) & (yy <= Y0_GOC + 272) & face_s_mask
    # Bỏ viền mũi ngoài cùng bên trái
    roi_s &= ~((xx < nose_x + 18) & la_vien(ref_s[..., :3]))
    a_s = np.where(roi_s & (t_nam["trai"][..., 3] < 160), np.clip((dist_s - 22.0) / 28.0, 0.0, 1.0), 0.0)
    mat_trai_bt = np.zeros((CAN_H, CAN_W, 4), dtype=np.uint8)
    mat_trai_bt[..., :3] = ref_s[..., :3]
    mat_trai_bt[..., 3] = np.clip(a_s * 255.0, 0, 255).astype(np.uint8)
    mat["trai"]["binh-thuong"] = mat_trai_bt

    # Vẽ các biểu cảm hướng ngang mượt 4x supersampled (khử răng cưa hoàn toàn, đồng nét bieu-cam-6)
    ex_cx, ex_cy = nose_x + 48, Y0_GOC + 206
    mx_cx, mx_cy = nose_x + 28, Y0_GOC + 250
    SS = 4
    for bc in ("chop-mat", "vui", "tap-trung", "ngac-nhien", "keo", "buon"):
        cv_s = Image.new("RGBA", (CAN_W, CAN_H), (0, 0, 0, 0))
        blush = mat_trai_bt.copy()
        blush[(yy < Y0_GOC + 224) | (yy > Y0_GOC + 250) | (xx < nose_x + 44) | (xx > nose_x + 92), 3] = 0
        cv_s.alpha_composite(Image.fromarray(blush, "RGBA"))
        hi = Image.new("RGBA", (CAN_W * SS, CAN_H * SS), (0, 0, 0, 0))
        dr = ImageDraw.Draw(hi)
        ink = (63, 46, 43, 255)
        sx = lambda v: int(round(v * SS))
        if bc == "chop-mat":
            dr.arc([sx(ex_cx - 18), sx(ex_cy - 10), sx(ex_cx + 18), sx(ex_cy + 14)], 200, 340, fill=ink, width=7 * SS)
            dr.arc([sx(ex_cx - 16), sx(ex_cy - 44), sx(ex_cx + 16), sx(ex_cy - 22)], 205, 335, fill=ink, width=6 * SS)
            dr.arc([sx(mx_cx - 14), sx(mx_cy - 12), sx(mx_cx + 16), sx(mx_cy + 8)], 15, 145, fill=ink, width=6 * SS)
        elif bc == "vui":
            dr.arc([sx(ex_cx - 18), sx(ex_cy - 14), sx(ex_cx + 18), sx(ex_cy + 14)], 195, 345, fill=ink, width=8 * SS)
            dr.arc([sx(ex_cx - 16), sx(ex_cy - 44), sx(ex_cx + 16), sx(ex_cy - 22)], 200, 340, fill=ink, width=6 * SS)
            dr.chord([sx(mx_cx - 8), sx(mx_cy - 10), sx(mx_cx + 22), sx(mx_cy + 12)], 0, 180, fill=(216, 98, 92, 255), outline=ink, width=5 * SS)
        elif bc == "ngac-nhien":
            dr.ellipse([sx(ex_cx - 17), sx(ex_cy - 23), sx(ex_cx + 17), sx(ex_cy + 19)], fill=(255, 248, 236, 255), outline=ink, width=6 * SS)
            dr.ellipse([sx(ex_cx - 13), sx(ex_cy - 15), sx(ex_cx + 10), sx(ex_cy + 13)], fill=(92, 54, 34, 255))
            dr.ellipse([sx(ex_cx - 10), sx(ex_cy - 11), sx(ex_cx - 1), sx(ex_cy - 2)], fill=(255, 250, 240, 255))
            dr.arc([sx(ex_cx - 15), sx(ex_cy - 50), sx(ex_cx + 15), sx(ex_cy - 28)], 200, 340, fill=ink, width=6 * SS)
            dr.ellipse([sx(mx_cx - 4), sx(mx_cy - 9), sx(mx_cx + 12), sx(mx_cy + 11)], fill=(216, 98, 92, 255), outline=ink, width=5 * SS)
        elif bc == "keo":
            dr.line([(sx(ex_cx - 13), sx(ex_cy - 11)), (sx(ex_cx + 13), sx(ex_cy)), (sx(ex_cx - 13), sx(ex_cy + 11))], fill=ink, width=7 * SS, joint="curve")
            dr.line([(sx(ex_cx - 17), sx(ex_cy - 32)), (sx(ex_cx + 14), sx(ex_cy - 22))], fill=ink, width=6 * SS)
            dr.rounded_rectangle([sx(mx_cx - 6), sx(mx_cy - 7), sx(mx_cx + 22), sx(mx_cy + 8)], radius=5 * SS, fill=(255, 248, 236, 255), outline=ink, width=5 * SS)
            # Giọt mồ hôi xanh mềm, kích thước vừa phải
            dr.polygon([(sx(ex_cx + 38), sx(ex_cy - 34)), (sx(ex_cx + 47), sx(ex_cy - 12)), (sx(ex_cx + 29), sx(ex_cy - 12))], fill=(122, 206, 244, 255))
            dr.ellipse([sx(ex_cx + 29), sx(ex_cy - 20), sx(ex_cx + 47), sx(ex_cy - 2)], fill=(122, 206, 244, 255), outline=ink, width=4 * SS)
        elif bc == "tap-trung":
            cv_s.alpha_composite(Image.fromarray(mat_trai_bt, "RGBA"))
            dr.line([(sx(ex_cx - 17), sx(ex_cy - 30)), (sx(ex_cx + 16), sx(ex_cy - 20))], fill=ink, width=6 * SS)
        else:  # buon
            cv_s.alpha_composite(Image.fromarray(mat_trai_bt, "RGBA"))
            dr.line([(sx(ex_cx - 16), sx(ex_cy - 24)), (sx(ex_cx + 16), sx(ex_cy - 36))], fill=ink, width=6 * SS)
            dr.ellipse([sx(ex_cx - 7), sx(ex_cy + 14), sx(ex_cx + 7), sx(ex_cy + 27)], fill=(132, 214, 248, 255), outline=ink, width=3 * SS)
        cv_s.alpha_composite(M.thu_premul(hi, CAN_W, CAN_H))
        mat["trai"][bc] = np.array(cv_s)

    return dau_troc, toc, mat


# ===================================================================== cắt nón 3 hướng từ non-4-mau.jpg
def tao_non() -> dict[str, dict[str, np.ndarray]]:
    """Tách 4 nón độc lập (3 hướng mỗi nón) từ non-4-mau.jpg + biến thể màu (mũ rơm xanh, lưỡi trai rêu)."""
    ht = M.tach_nen_trang(Image.open(NGUON / "non-4-mau.jpg"), lo_trong=True)
    m = ht[..., 3] > 20
    lbl, n = ndimage.label(m)
    sz = ndimage.sum_labels(np.ones_like(m, int), lbl, range(1, n + 1))
    items = []
    for i, s in enumerate(sz, 1):
        if s > 4000:
            ys, xs = np.where(lbl == i)
            items.append((ys.mean(), xs.mean(), ys.min(), ys.max() + 1, xs.min(), xs.max() + 1))
    assert len(items) == 12, f"non-4-mau: tìm thấy {len(items)} nón thay vì 12"
    # Gom thành 4 hàng (theo y), mỗi hàng xếp 3 cột (trái -> giữa -> phải = xuong, trai, len)
    items.sort(key=lambda t: t[0])
    rows = [sorted(items[r * 3:(r + 1) * 3], key=lambda t: t[1]) for r in range(4)]

    # Mỗi nón: (id, bề rộng đích trên khung CAN_W, vị trí đáy mũ so với Y0_GOC) — hạ ôm sát trán tự nhiên
    cau_hinh = [
        ("mu-rom-luffy", 364, 188),
        ("mu-tai-beo",   306, 190),
        ("mu-luoi-trai-xanh", 276, 188),
        ("mu-len",       264, 192),
    ]
    non = {}
    for (id_n, target_w, y_day), row in zip(cau_hinh, rows):
        non[id_n] = {}
        for hg, (_, _, y0, y1, x0, x1) in zip(HUONG, row):
            crop = ht[y0:y1, x0:x1]
            ch, cw = crop.shape[:2]
            tw = target_w + (26 if (id_n == "mu-luoi-trai-xanh" and hg == "trai") else 0)
            th = round(ch * tw / cw)
            im_r = np.array(M.thu_premul(crop, tw, th))
            cv = np.zeros((CAN_H, CAN_W, 4), dtype=np.uint8)
            cx_offset = -18 if (id_n == "mu-luoi-trai-xanh" and hg == "trai") else (-6 if hg == "trai" else 0)
            dx = AX_GOC + cx_offset - tw // 2
            dy = (Y0_GOC + y_day) - th
            sx0, sx1 = max(0, -dx), min(tw, CAN_W - dx)
            sy0, sy1 = max(0, -dy), min(th, CAN_H - dy)
            cv[dy + sy0:dy + sy1, dx + sx0:dx + sx1] = im_r[sy0:sy1, sx0:sx1]
            non[id_n][hg] = cv

    # Biến thể màu nón (không đụng phần rơm/viền)
    non["mu-rom"] = {}
    non["mu-luoi-trai-reu"] = {}
    for hg in HUONG:
        # Đổi dải đỏ của mũ rơm thành xanh lá rừng
        a1 = non["mu-rom-luffy"][hg]
        r, g, b = a1[..., 0].astype(int), a1[..., 1].astype(int), a1[..., 2].astype(int)
        dai_do = (a1[..., 3] > 20) & (r > 155) & (r - g > 60) & (r - b > 60)
        non["mu-rom"][hg] = to_hsv_mask_recolor(a1, dai_do, hue_target=64.0, sat_scale=0.82, val_scale=0.78)
        # Đổi xanh trời của mũ lưỡi trai thành xanh rêu
        a2 = non["mu-luoi-trai-xanh"][hg]
        r2, g2, b2 = a2[..., 0].astype(int), a2[..., 1].astype(int), a2[..., 2].astype(int)
        xanh_troi = (a2[..., 3] > 20) & (b2 > r2 + 25) & (b2 > 130)
        non["mu-luoi-trai-reu"][hg] = to_hsv_mask_recolor(a2, xanh_troi, hue_target=46.0, sat_scale=0.65, val_scale=0.80)

    return non


# ===================================================================== cắt thân, tay, chân, đồ mặc 3 hướng
def _them_dia_khop(rgba: np.ndarray, kx: int, ky: int, r: int, y_min_cap: int | None = None) -> np.ndarray:
    """Thêm đĩa tròn chồng lấn tại khớp (kx, ky) cho mảnh vẽ sau thân (tayA, tayB, chanA, chanB, tayXa, chanXa)."""
    arr = rgba.copy().astype(np.float32)
    H, W = arr.shape[:2]
    dac = arr[..., 3] > 180
    if not dac.any():
        return rgba
    yy, xx = np.mgrid[0:H, 0:W]
    disk = np.hypot(xx - kx, yy - ky) <= r
    if y_min_cap is not None:
        disk &= (yy >= y_min_cap)
    fill = disk & (~dac)
    if not fill.any():
        return rgba
    # Lấy màu không phải viền tối gần nhất của chi để tô đĩa khớp
    rgb = arr[..., :3]
    luma = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    sang = dac & (luma > 92)
    if not sang.any():
        sang = dac
    _, (iy, ix) = ndimage.distance_transform_edt(~sang, return_indices=True)
    # Làm mềm mép đĩa khớp 1.5 px
    dist_d = np.hypot(xx - kx, yy - ky)
    a_disk = np.clip((r + 0.8 - dist_d) / 1.6, 0.0, 1.0)
    if y_min_cap is not None:
        a_disk *= np.clip((yy - y_min_cap + 1.0) / 2.0, 0.0, 1.0)
    fill_a = a_disk * (1.0 - arr[..., 3] / 255.0)
    out_a = np.clip(arr[..., 3] / 255.0 + fill_a, 0.0, 1.0)
    src_rgb = rgb[iy, ix]
    out_rgb = np.where(
        out_a[..., None] > 1e-4,
        (rgb * (arr[..., 3:4] / 255.0) + src_rgb * fill_a[..., None]) / np.maximum(out_a[..., None], 1e-4),
        0.0,
    )
    return np.dstack([np.clip(out_rgb, 0, 255), np.clip(out_a * 255.0, 0, 255)]).astype(np.uint8)


def _cat_bo_hinh(views: dict[str, np.ndarray], la_vay: bool = False) -> dict[str, dict[str, np.ndarray]]:
    """Tách 1 bộ trang phục 3 hướng thành các mảnh xương sạch: than, tayA/B (tayGan/Xa), chanA/B (chanGan/Xa), dep."""
    parts = {hg: {} for hg in HUONG}
    for hg in HUONG:
        img = views[hg].copy()
        H, W = img.shape[:2]
        yy, xx = np.mgrid[0:H, 0:W]
        a = img[..., 3] > 20
        rgb = img[..., :3]

        if hg in ("xuong", "len"):
            # --- 1. Tách 2 tay (tayA bên trái, tayB bên phải) theo đúng ranh nách -> khe trắng giữa tay và thân ---
            # Trên cả 3 phom (nam/nu/khoac), vai ở AX ± 74 (dy<=380), rồi tay xoè A-pose nên khe nách mở từ ±74 (dy=380) ra ±118 (dy=510).
            # Nhờ vậy tuyệt đối không cắt dính vạt áo gile/váy/khoác vào cánh tay khi giơ cá ±80°!
            body_m = a & (yy >= Y_CO)
            t_arm = np.clip((np.arange(H) - (Y0_GOC + 380)) / 130.0, 0.0, 1.0)
            x_cut_l = AX_GOC - (74.0 + 44.0 * t_arm)
            x_cut_r = AX_GOC + (74.0 + 44.0 * t_arm)

            # Vùng trên eo (áo + tay), bỏ đuôi tóc rủ xuống vai
            y_ao_bot = (Y0_GOC + 610) if la_vay else (Y_EO + 10)
            # Lưu ý tóc đuôi ngựa nữ ở phía phải (xuong) hoặc trái (len) nằm trong y 300..430: loại phần tóc nâu rời khỏi tay!
            hair_ex = la_toc_nau(rgb) & (yy < Y0_GOC + 445)
            lbl_h, nh = ndimage.label(hair_ex)
            if nh > 0:
                sz_h = ndimage.sum_labels(np.ones_like(hair_ex, int), lbl_h, range(1, nh + 1))
                hair_big = np.isin(lbl_h, [i for i, s in enumerate(sz_h, 1) if s > 250])
                hair_big = ndimage.binary_dilation(hair_big, iterations=7) & (la_toc_nau(rgb) | la_vien(rgb)) & (yy < Y0_GOC + 435)
            else:
                hair_big = np.zeros_like(a)

            # Loại hoàn toàn rìa quần jean/kaki và vạt gile đỏ / váy xanh khỏi tay để khi giơ cá không dính mẩu áo/quần
            pant_near = (la_quan_jean(rgb) | la_kaki(rgb)) & (yy >= Y_EO - 12)
            if not la_vay and pant_near.any():
                pant_near = ndimage.binary_dilation(pant_near, iterations=5) & (~la_da(rgb)) & (yy >= Y_EO - 14)
            else:
                pant_near = np.zeros_like(a)
            # Loại rìa vạt gile đỏ / váy xanh khỏi tay để khi giơ cá không dính mẩu vạt, NHƯNG giữ nguyên toàn bộ tay áo thun kem!
            r_c, g_c, b_c = rgb[..., 0].astype(int), rgb[..., 1].astype(int), rgb[..., 2].astype(int)
            gile_strict = (r_c > 170) & (g_c < 130) & (b_c < 115) & (r_c - g_c > 68) & (r_c - b_c > 82) & (~la_da(rgb))
            vest_skirt = gile_strict | la_vay_xanh(rgb)
            if vest_skirt.any():
                vest_skirt = ndimage.binary_dilation(vest_skirt, iterations=4) & (~la_da(rgb)) & (~la_ao_thun_kem(rgb))
            m_tay_a = body_m & (yy <= Y0_GOC + 568) & (xx <= x_cut_l[:, None]) & (~hair_big) & (~pant_near) & (~vest_skirt)
            m_tay_b = body_m & (yy <= Y0_GOC + 568) & (xx >= x_cut_r[:, None]) & (~hair_big) & (~pant_near) & (~vest_skirt)
            # Giữ thành phần lớn (tay áo + cẳng tay) cho mỗi tay, chỉ bỏ mẩu vụn < 900 px
            for tag, m_arm, kx in (("tayA", m_tay_a, AX_GOC - 82), ("tayB", m_tay_b, AX_GOC + 82)):
                lb, nb = ndimage.label(m_arm)
                if nb > 1:
                    sz = ndimage.sum_labels(np.ones_like(m_arm, int), lb, range(1, nb + 1))
                    keep_ids = [i for i, s in enumerate(sz, 1) if s >= 900]
                    if not keep_ids:
                        keep_ids = [1 + int(np.argmax(sz))]
                    m_arm = np.isin(lb, keep_ids)
                arm_im = np.zeros_like(img)
                arm_im[m_arm] = img[m_arm]
                # Thêm đĩa khớp tròn quanh vai (giấu gọn dưới vai khi đứng, vẫn lấp kín khe nách khi giơ tay ±80°)
                arm_im = _them_dia_khop(arm_im, kx, Y_VAI + 4, r=32, y_min_cap=Y0_GOC + 342)
                parts[hg][tag] = arm_im
            # Với váy hướng sau (`len`), tay trái (tayA) bị đuôi tóc che góc vai -> lật đối xứng tay phải (tayB) sạch 100%!
            if la_vay and hg == "len":
                parts[hg]["tayA"] = parts[hg]["tayB"][:, ::-1].copy()

            # --- 2. Thân áo (`than`): giữa 2 ranh tay, từ cổ tới gấu áo/váy ---
            m_than = body_m & (yy >= Y_CO - 4) & (yy <= y_ao_bot) & (xx >= (x_cut_l[:, None] - 4)) & (xx <= (x_cut_r[:, None] + 4)) & (~hair_big)
            # Nếu là áo ngắn (không phải váy), cắt gọn theo mép dưới gấu áo (bỏ vùng quần jean/kaki xanh/nâu phía dưới eo)
            if not la_vay:
                # Ở dưới Y_EO - 6, chỉ giữ vải áo (không lấy phần quần đã chuyển màu)
                is_pant = (la_quan_jean(rgb) | la_kaki(rgb)) & (yy >= Y_EO - 16)
                m_than &= (~is_pant)
                # Giữ 1 khối thân liền
                lb, nb = ndimage.label(m_than)
                if nb > 1:
                    sz = ndimage.sum_labels(np.ones_like(m_than, int), lb, range(1, nb + 1))
                    m_than = lb == (1 + int(np.argmax(sz)))
            else:
                # Váy xoè rộng hơn hông: nới ranh ngang phía dưới eo (y > Y_EO - 35) để giữ trọn chân váy xoè!
                m_skirt = body_m & (yy >= Y_EO - 40) & (yy <= Y0_GOC + 615) & (np.abs(xx - AX_GOC) <= 136) & (~la_da(rgb))
                # Tránh lấy bàn tay đang ở gần mép váy: bàn tay là da ấm
                m_than = m_than | m_skirt
                # Xoá da tay/chân lọt vào m_than phía dưới Y_EO - 25
                m_than &= ~((yy >= Y_EO - 25) & la_da(rgb))
                lb, nb = ndimage.label(m_than)
                if nb > 1:
                    sz = ndimage.sum_labels(np.ones_like(m_than, int), lb, range(1, nb + 1))
                    m_than = lb == (1 + int(np.argmax(sz)))

            than_im = np.zeros_like(img)
            than_im[m_than] = img[m_than]
            # Với váy hướng sau (`len`), lấp đối xứng mảng vai trái nếu bị đuôi tóc che mất 1 góc nhỏ
            if la_vay and hg == "len":
                left_hole = (yy >= Y_CO) & (yy <= Y0_GOC + 410) & (xx >= AX_GOC - 82) & (xx < AX_GOC - 10) & (than_im[..., 3] < 200)
                if left_hole.any():
                    mir_x = np.clip(2 * AX_GOC - xx, 0, W - 1)
                    mir_px = than_im[yy, mir_x]
                    fill_m = left_hole & (mir_px[..., 3] > 200)
                    than_im[fill_m] = mir_px[fill_m]
            parts[hg]["than"] = than_im

            # --- 3. Quần + Chân (`chanA` trái, `chanB` phải) và Dép/Giày (`depA`, `depB`) ---
            y_chan_top = (Y0_GOC + 575) if la_vay else (Y_EO - 12)
            m_lower = body_m & (yy >= y_chan_top) & (np.abs(xx - AX_GOC) <= 125)
            # Cắt bỏ bàn tay nếu còn lọt vào biên ngang ở y < Y0+565
            m_lower &= ~((yy < Y0_GOC + 565) & (np.abs(xx - AX_GOC) > 106))
            # Nếu không phải váy, giữ một mảng đai quần (quan_than) che kín khe đũng quần khi chân bước!
            if not la_vay:
                m_qthan = m_lower & (yy <= Y0_GOC + 568)
                qt_im = np.zeros_like(img)
                qt_im[m_qthan] = img[m_qthan]
                parts[hg]["quan_than"] = qt_im

            for tag_c, tag_d, cond_x, kx_h in (
                ("chanA", "depA", xx <= AX_GOC + 2, AX_GOC - 52),
                ("chanB", "depB", xx >= AX_GOC - 2, AX_GOC + 52),
            ):
                # Giữ chân sạch tới cổ chân (Y_CO_CHAN - 2), rồi kéo da cẳng chân thẳng xuống Y_CO_CHAN + 22
                # để khi đổi dép/giày (sandal <-> sneaker) tuyệt đối không thò quai hay lưỡi giày cũ!
                y_clean = Y_CO_CHAN - 4
                mc = m_lower & cond_x & (yy <= y_clean)
                c_im = np.zeros_like(img)
                c_im[mc] = img[mc]
                # Chép hàng cổ chân da sạch (y_clean - 6 .. y_clean - 2) nối xuống y_clean + 24
                ref_row = c_im[y_clean - 4]
                if (ref_row[..., 3] > 20).any():
                    for yy_f in range(y_clean + 1, min(H, Y_CO_CHAN + 22)):
                        c_im[yy_f] = ref_row
                # Nếu là váy (chân trần dưới váy), kéo dài nhẹ phần đùi da lên 35 px phía sau chân váy để bước không hở!
                if la_vay:
                    c_im = _them_dia_khop(c_im, kx_h, Y0_GOC + 578, r=36, y_min_cap=Y0_GOC + 530)
                else:
                    c_im = _them_dia_khop(c_im, kx_h, Y_HONG, r=42, y_min_cap=Y_EO - 18)
                parts[hg][tag_c] = c_im

                # Dép / giày riêng (`y >= Y_CO_CHAN - 4`, đè gọn lên cổ chân trần)
                md = m_lower & cond_x & (yy >= Y_CO_CHAN - 4)
                d_im = np.zeros_like(img)
                d_im[md] = img[md]
                parts[hg][tag_d] = d_im

        else:  # trai (hướng nhìn sang trái)
            # --- 1. Tách tay gần (`tayGan`) nằm phía trước thân theo đúng viền khép kín ---
            # Trên khung chuẩn CAN_W (AX_GOC=260), cơ thể hướng trái nằm khoảng x=150..350, tay gần nằm giữa x=205..312, y=Y0+330..Y0+565
            # Định vị chính xác tâm thân theo chiều ngang ở vùng eo (y=Y0+430..480)
            row_body = np.where(a[Y0_GOC + 440])[0]
            bx0, bx1 = (int(row_body.min()), int(row_body.max())) if len(row_body) else (AX_GOC - 80, AX_GOC + 80)
            bcx = (bx0 + bx1) // 2

            # Tìm hạt giống tay gần: vùng tay áo + cẳng tay da nằm trong hộp tay gần (bên trong viền tối)
            arm_box = (xx >= bcx - 56) & (xx <= bcx + 62) & (yy >= Y0_GOC + 328) & (yy <= Y0_GOC + 566)
            non_ink = a & (~la_vien(rgb)) & arm_box
            lb_ni, n_ni = ndimage.label(non_ink)
            # Chọn các mảng ruột tay áo + bàn tay da bên trong hộp tay gần
            arm_seeds = np.zeros_like(a)
            for idx in range(1, n_ni + 1):
                comp = lb_ni == idx
                sz_c = int(comp.sum())
                if sz_c < 220:
                    continue
                ys_c, xs_c = np.where(comp)
                cy_c, cx_c = ys_c.mean(), xs_c.mean()
                # Ruột bàn tay/cẳng tay da: luôn nằm ở dưới (y > Y0+400) và màu da ấm
                frac_skin = la_da(rgb[comp]).mean()
                # Ruột tay áo: nằm ở trên (y 335..430), gần tâm thân (cx gần bcx + 5) và không chạm mép trái ngực (xs.min() > bx0 + 28)
                is_forearm = (frac_skin > 0.55) and (cy_c > Y0_GOC + 400) and (xs_c.min() > bx0 + 18)
                is_sleeve = (cy_c >= Y0_GOC + 335) and (cy_c <= Y0_GOC + 445) and (xs_c.min() > bx0 + 26) and (xs_c.max() < bx1 - 12)
                if is_forearm or is_sleeve:
                    arm_seeds |= comp

            # Nở arm_seeds 10 px để thu trọn nét viền nâu đậm #3F2E2B quanh tay gần
            m_tay = ndimage.binary_dilation(arm_seeds, iterations=10) & a & arm_box
            # Cắt mượt nếu có pixel áo khác màu dính ngoài viền tay
            m_tay = ndimage.binary_fill_holes(m_tay) & a
            tay_im = np.zeros_like(img)
            tay_im[m_tay] = img[m_tay]
            # Thêm đĩa vai tròn cho tay gần/xa để khi xoay giơ cá hoặc vung cần không bị cắt phẳng góc vai
            tay_im = _them_dia_khop(tay_im, bcx, Y_VAI, r=28, y_min_cap=Y0_GOC + 332)
            parts[hg]["tayGan"] = tay_im

            # Tay xa (`tayXa`): bản tối nhẹ của tay gần (vẽ sau thân)
            tay_xa = tay_im.copy().astype(np.float32)
            tay_xa[..., :3] *= TOI_XA
            parts[hg]["tayXa"] = np.clip(tay_xa, 0, 255).astype(np.uint8)

            # --- 2. Thân hướng trái (`than`): giữ thân áo/váy và INPAINT sạch vùng bị tay gần che ---
            y_ao_bot = (Y0_GOC + 610) if la_vay else (Y_EO + 10)
            m_than = a & (yy >= Y_CO - 4) & (yy <= y_ao_bot)
            # Bỏ phần tóc gáy/đuôi ngựa ở phía sau lưng trên (x > bcx + 50, y < Y0 + 440)
            hair_ex = la_toc_nau(rgb) & (yy < Y0_GOC + 440)
            lbl_h, nh = ndimage.label(hair_ex)
            if nh > 0:
                sz_h = ndimage.sum_labels(np.ones_like(hair_ex, int), lbl_h, range(1, nh + 1))
                hair_big = np.isin(lbl_h, [i for i, s in enumerate(sz_h, 1) if s > 250])
                hair_big = ndimage.binary_dilation(hair_big, iterations=8) & (la_toc_nau(rgb) | la_vien(rgb))
                m_than &= (~hair_big)
            if not la_vay:
                m_than &= ~((la_quan_jean(rgb) | la_kaki(rgb)) & (yy >= Y_EO - 14))
            # Bỏ phần bàn tay thò ra dưới gấu áo và lấp phẳng bằng vải áo (loại sạch pixel da tay để không bị lem vàng lên áo)
            than_rgb = rgb.copy()
            than_erode = ndimage.binary_erosion(m_than, iterations=6)
            skin_arm = la_da(rgb) & (yy >= Y_CO + 24) & m_than
            inpaint_m = (m_tay | skin_arm) & than_erode
            if inpaint_m.any():
                inpaint_u8 = (ndimage.binary_dilation(inpaint_m, iterations=8) & than_erode).astype(np.uint8) * 255
                than_rgb = cv2.inpaint(than_rgb, inpaint_u8, 16, cv2.INPAINT_TELEA)
            than_im = np.zeros_like(img)
            than_im[m_than, :3] = than_rgb[m_than]
            than_im[m_than, 3] = img[m_than, 3]
            parts[hg]["than"] = than_im

            # --- 3. Chân gần (`chanGan`), Chân xa (`chanXa`) và Dép (`depGan`, `depXa`) ---
            y_chan_top = (Y0_GOC + 575) if la_vay else (Y_EO - 12)
            y_clean = Y_CO_CHAN - 4
            m_leg = a & (yy >= y_chan_top) & (yy <= y_clean)
            # Xoá bàn tay gần nếu thò xuống vùng quần short (y < Y0+565)
            leg_rgb = rgb.copy()
            hand_on_pant = m_tay & m_leg
            if hand_on_pant.any():
                leg_erode = ndimage.binary_erosion(m_leg, iterations=4)
                inp = (ndimage.binary_dilation(hand_on_pant, iterations=3) & leg_erode).astype(np.uint8) * 255
                if inp.any():
                    leg_rgb = cv2.inpaint(leg_rgb, inp, 12, cv2.INPAINT_TELEA)
            leg_im = np.zeros_like(img)
            leg_im[m_leg, :3] = leg_rgb[m_leg]
            leg_im[m_leg, 3] = img[m_leg, 3]
            # Kéo cổ chân trần xuống Y_CO_CHAN + 22 để mọi đôi dép/giày đè sạch không lộ lưỡi giày cũ
            ref_row = leg_im[y_clean - 4]
            if (ref_row[..., 3] > 20).any():
                for yy_f in range(y_clean + 1, min(H, Y_CO_CHAN + 22)):
                    leg_im[yy_f] = ref_row
            leg_im = _them_dia_khop(leg_im, bcx, Y0_GOC + (578 if la_vay else 518), r=44, y_min_cap=Y_EO - 22)
            parts[hg]["chanGan"] = leg_im

            leg_xa = leg_im.copy().astype(np.float32)
            leg_xa[..., :3] *= TOI_XA
            parts[hg]["chanXa"] = np.clip(leg_xa, 0, 255).astype(np.uint8)

            m_dep = a & (yy >= Y_CO_CHAN - 4)
            dep_im = np.zeros_like(img)
            dep_im[m_dep] = img[m_dep]
            parts[hg]["depGan"] = dep_im
            dep_xa = dep_im.copy().astype(np.float32)
            dep_xa[..., :3] *= TOI_XA
            parts[hg]["depXa"] = np.clip(dep_xa, 0, 255).astype(np.uint8)

    return parts


def tao_ao_thun_co_ban(p_nam: dict[str, dict[str, np.ndarray]]) -> dict[str, dict[str, np.ndarray]]:
    """Tạo bộ áo thun cộc tay trơn (màu kem #FAF0D4, đổ bóng cel-shaded) ngay trên phom p_nam khớp 100% từng pixel.
    Dùng làm thân nền mặc định & các biến thể áo thun cộc tay sạch, không cổ gile, không cộm khi mặc đồ đè lên."""
    p_thun = {hg: {} for hg in HUONG}
    cream_main = np.array([249, 240, 214], dtype=np.uint8)
    cream_shade = np.array([228, 210, 174], dtype=np.uint8)
    ink_col = np.array([63, 46, 43], dtype=np.uint8)

    for hg in HUONG:
        # Tay ngắn đã là tay áo thun kem sẵn từ p_nam! Chỉ xoá vệt đỏ gile (nếu còn sót) ở sát vai
        for k_b, arr in p_nam[hg].items():
            if k_b != "than":
                cp = arr.copy()
                red_s = (cp[..., 3] > 20) & la_ao_do_gile(cp[..., :3])
                if red_s.any():
                    cp[red_s, :3] = cream_main
                p_thun[hg][k_b] = cp

        # Thân áo thun cộc tay trơn: giữ đúng đường viền ngoài & cổ tròn sạch sẽ của p_nam["than"], thay ruột gile bằng vải thun kem
        than = p_nam[hg]["than"].copy()
        H, W = than.shape[:2]
        yy, xx = np.mgrid[0:H, 0:W]
        a = than[..., 3] > 20
        # Thu gọn nhẹ mặt nạ thân 7 px vào trong để bảo toàn trọn vẹn viền ngoài #3F2E2B của thân áo
        interior = ndimage.binary_erosion(a, iterations=7)
        dist_edge = ndimage.distance_transform_edt(a)
        if hg == "xuong":
            # Làm phẳng vai trên: bỏ 2 mấu cổ gile gồ nhẹ trên vai (trên Y_CO + 18 ở sát cổ)
            # Cổ áo thun tròn đều mượt bằng bán nguyệt chuẩn ngay dưới cổ
            collar_oval = (((xx - AX_GOC) / 38.0) ** 2 + ((yy - (Y_CO + 6)) / 30.0) ** 2) <= 1.0
            collar_ring = ((((xx - AX_GOC) / 44.0) ** 2 + ((yy - (Y_CO + 6)) / 36.0) ** 2) <= 1.0) & (~collar_oval)
            skin_px = a & (yy <= Y_CO + 26) & (np.abs(xx - AX_GOC) <= 30) & la_da(than[..., :3])
            skin_col = np.median(than[skin_px, :3], axis=0).astype(np.uint8) if skin_px.any() else np.array([232, 148, 82], dtype=np.uint8)
            fill = interior & (~collar_oval) & (~collar_ring)
            than[fill, :3] = cream_main
            # Đổ bóng cel-shaded gọn ở rìa phải (ánh sáng trên trái), dưới cổ áo và sát gấu áo
            shade_m = fill & (
                (yy >= Y_EO - 20)
                | ((xx > AX_GOC + 44) & (dist_edge < 22))
                | ((((xx - AX_GOC) / 50.0) ** 2 + ((yy - (Y_CO + 8)) / 42.0) ** 2) <= 1.0)
            )
            than[shade_m, :3] = cream_shade
            # Cổ tròn áo thun: da cổ bên trong + viền cổ tròn sắc nét
            than[collar_oval & interior, :3] = skin_col
            than[collar_ring & interior, :3] = ink_col
            # Xoá hoàn toàn mọi pixel đỏ gile bám ở biên trên vai
            edge_red = a & (~interior) & la_ao_do_gile(than[..., :3])
            than[edge_red, :3] = cream_shade
        elif hg == "trai":
            fill = interior
            than[fill, :3] = cream_main
            xs_b = np.where(a[Y0_GOC + 440])[0]
            bcx = int(0.5 * (xs_b.min() + xs_b.max())) if len(xs_b) else AX_GOC
            shade_m = fill & ((yy >= Y_EO - 20) | ((xx > bcx + 22) & (dist_edge < 28)))
            than[shade_m, :3] = cream_shade
            edge_red = a & (~interior) & la_ao_do_gile(than[..., :3])
            than[edge_red, :3] = cream_shade
        else:  # len (lưng áo thun trơn sạch)
            fill = interior
            than[fill, :3] = cream_main
            shade_m = fill & ((yy >= Y_EO - 20) | ((xx > AX_GOC + 44) & (dist_edge < 24)))
            than[shade_m, :3] = cream_shade
            # Viền cổ áo sau mềm nhẹ
            back_collar = fill & (yy >= Y_CO + 4) & (yy <= Y_CO + 14) & (np.abs(xx - AX_GOC) <= 38)
            than[back_collar, :3] = cream_shade
            edge_red = a & (~interior) & la_ao_do_gile(than[..., :3])
            than[edge_red, :3] = cream_shade

        p_thun[hg]["than"] = than
    return p_thun


def dong_goi(anh: dict[str, Image.Image], ds: list[str], canh: int = 2048, dem: int = 6):
    """Đóng gói các mảnh vào trang atlas PNG với đệm 6 px trong suốt để WebGL mipmap không lem màu."""
    ds = sorted(ds, key=lambda k: (-anh[k].height, k))
    trang, khung = [], {}
    x = y = cao = 0
    cv = None
    for k in ds:
        im = anh[k]
        if cv is not None and x + im.width + 2 * dem > canh:
            x, y, cao = 0, y + cao + dem, 0
        if cv is None or y + im.height + 2 * dem > canh:
            cv = Image.new("RGBA", (canh, canh), (0, 0, 0, 0))
            trang.append(cv)
            x = y = cao = 0
        cv.alpha_composite(im, (x + dem, y + dem))
        khung[k] = [len(trang) - 1, x + dem, y + dem, im.width, im.height]
        x += im.width + dem
        cao = max(cao, im.height)
    bb = trang[-1].getbbox()
    if bb:
        trang[-1] = trang[-1].crop((0, 0, canh, min(canh, bb[3] + dem)))
    return trang, khung


def dung():
    print("1. Nạp và tách nền 3 bộ nguồn 3 hướng...")
    v_nam = tach_3_huong("nam-chuan-3-huong.jpg")
    v_nu = tach_3_huong("nu-chuan-3-huong.jpg")
    v_khoac = tach_3_huong("ao-khoac-3-huong.jpg")

    print("2. Tách đầu trọc, 8 kiểu tóc, 7 biểu cảm mặt, 6 nón...")
    dau_troc, toc_map, mat_map = tao_dau_troc_va_toc(v_nam, v_nu, v_khoac)
    non_map = tao_non()

    print("3. Tách xương thân, tay, chân, quần, dép của 3 phom chuẩn + áo thun cộc tay nền...")
    p_nam = _cat_bo_hinh(v_nam, la_vay=False)
    p_thun = tao_ao_thun_co_ban(p_nam)
    p_nu = _cat_bo_hinh(v_nu, la_vay=True)
    p_khoac = _cat_bo_hinh(v_khoac, la_vay=False)

    # Quy đổi toạ độ khớp từ khung nguồn sang hệ toạ độ rig (chân ở (0, 0))
    # Đầu ghép vào thân tại cổ: điểm cổ trên thân = (AX_GOC, Y_CO) * S_THAN_Y
    y_co_body_atlas = (Y_CO - AY_GOC) * S_THAN_Y
    # Dịch đầu lên sao cho cằm đầu (ở S_DAU) chạm khít cổ thân (ở S_THAN_Y)
    ay_dau = Y_CO - (y_co_body_atlas / S_DAU) + 12.0  # chồng nhẹ 12 px vào cổ để xoay đầu không hở

    def pt_than(x: float, y: float) -> list[float]:
        return [round((x - AX_GOC) * S_THAN_X * TI_LE_ANH, 4), round((y - AY_GOC) * S_THAN_Y * TI_LE_ANH, 4)]

    anh: dict[str, Image.Image] = {}

    def them_manh(khoa: str, rgba: np.ndarray, la_dau: bool = False, vien: float = 0.0, lut: bool = True, giu_vun: bool = False) -> dict:
        if la_dau:
            im, rx, ry = cat_va_thu(rgba, S_DAU, S_DAU, AX_GOC, ay_dau, vien_them=vien, lut=lut, giu_vun=giu_vun)
        else:
            im, rx, ry = cat_va_thu(rgba, S_THAN_X, S_THAN_Y, AX_GOC, AY_GOC, vien_them=vien, lut=lut, giu_vun=giu_vun)
        anh[khoa] = im
        return {"anh": khoa, "x": rx, "y": ry}

    rig = {
        "tiLeAnh": round(TI_LE_ANH, 6),
        "huong": {},
        "macDinh": {
            "nam": {"toc": "toc-ngan", "ao": "ao-ba-lo-trang", "quan": "quan-dui-xanh", "dep": "dep-rom-vang", "non": None},
            "nu": {"toc": "toc-duoi-ngua", "ao": "ao-ba-lo-trang", "quan": "quan-dui-xanh", "dep": "dep-rom-vang", "non": None},
        },
        "luffy": {"toc": "toc-ngan", "ao": "ao-luffy", "quan": "quan-luffy", "dep": "dep-rom-vang", "non": "mu-rom-luffy"},
    }

    # --- Cấu hình biến thể màu áo, quần, dép ---
    # Áo thun cộc tay cơ bản (mặc định sạch, không cổ gile, tôn đồ khi thay): (id, hue, sat_scale, val_scale, sat_set)
    AO_THUN = [
        ("ao-ba-lo-trang",    None,  1.00, 1.00, None),   # áo thun kem mặc định
        ("ao-ba-lo-xanh",    104.0,  1.00, 0.90, 138.0),  # áo thun xanh trời
        ("ao-thun-ca",        88.0,  1.00, 0.88, 135.0),  # áo thun xanh ngọc biển
        ("ao-so-mi-hoa-vang", 22.0,  1.00, 0.96, 150.0),  # áo thun vàng nắng
        ("ao-thun-xam",      110.0,  1.00, 0.56, 30.0),   # áo thun xám than
    ]
    # Áo gile (phom nam): (id, hue, sat_scale, val_scale, sat_set)
    AO_GILE = [
        ("ao-luffy",          None,  1.00, 1.00, None),   # gile đỏ san hô gốc
        ("ao-gile-cau",       46.0,  0.55, 0.86, None),   # gile xanh rêu câu cá
        ("ao-kiem-lam",       55.0,  0.62, 0.74, None),   # gile xanh rừng
    ]
    # Váy yếm (phom nữ, che: ["quan"])
    AO_VAY = [
        ("vay-hoa",           None,  1.00, 1.00, None),   # xanh trời gốc
        ("ao-dai-xanh-ngoc",  88.0,  0.95, 0.96, None),   # xanh ngọc
        ("vay-yem-hong",     168.0,  0.82, 1.06, None),   # hồng đào
        ("ao-dai-do",          4.0,  1.05, 0.94, None),   # đỏ san hô
        ("ao-ba-ba-tim",     138.0,  0.65, 0.94, None),   # tím oải hương
        ("ao-thun-tap-de",    16.0,  0.72, 0.84, None),   # nâu caramel tạp dề
    ]
    # Áo khoác gió (phom khoac)
    AO_KHOAC = [
        ("ao-khoac-gio",       None, 1.00, 1.00, None),   # xanh ngọc kem gốc
        ("ao-khoac-da-ngoai",  13.0, 1.12, 1.08, None),   # cam hoàng hôn
        ("ao-dong-phuc-xanh", 106.0, 0.95, 0.90, None),   # xanh dương biển
        ("ao-so-mi-caro",       3.0, 1.05, 0.96, None),   # đỏ đô ấm
        ("ao-so-mi-hoa-do",     5.0, 1.08, 1.02, None),   # đỏ san hô tươi
        ("ao-khoac-da-nau",    15.0, 0.68, 0.72, None),   # nâu da ấm
        ("ao-so-mi-trang",     20.0, 0.22, 1.25, 24.0),   # kem cát
        ("ao-tap-trang",       20.0, 0.16, 1.32, 18.0),   # trắng kem ấm
    ]
    QUAN_JEAN = [
        ("quan-luffy",     None,  1.00, 1.00, None),
        ("quan-dui-xanh",  None,  1.00, 1.00, None),
        ("quan-jean",     106.0,  1.05, 0.88, None),
        ("quan-dui-do",     4.0,  1.05, 0.92, None),
        ("quan-dai-den",  110.0,  0.22, 0.55, 26.0),
        ("quan-tay-xam",  110.0,  0.16, 0.78, 22.0),
    ]
    QUAN_KAKI = [
        ("quan-short-kaki", None, 1.00, 1.00, None),
        ("quan-dui-kaki",   None, 1.00, 1.00, None),
        ("quan-tap-trang",  20.0, 0.25, 1.24, 24.0),
    ]
    DEP_DA = [
        ("dep-rom-vang",  None,  1.00, 1.00, None),
        ("dep-lao-xanh",  98.0,  0.90, 0.96, None),
        ("dep-lao-do",     4.0,  1.05, 0.94, None),
        ("dep-lao-hong", 168.0,  0.85, 1.08, None),
        ("dep-to-ong",    22.0,  0.30, 1.26, 28.0),
    ]
    GIAY_TT = [
        ("giay-the-thao", None,  1.00, 1.00, None),
        ("giay-da-den",  110.0,  0.18, 0.45, 20.0),
        ("giay-vai-den", 108.0,  0.22, 0.56, 26.0),
    ]

    print("4. Dựng cấu trúc rig 3 hướng & áp LUT + gia cố viền...")
    for hg in HUONG:
        nghieng = hg == "trai"
        thu_tu = ["chanXa", "chanGan", "tayXa", "than", "tayGan", "dau"] if nghieng else ["chanA", "chanB", "tayA", "tayB", "than", "dau"]
        tay_cam = "tayGan" if nghieng else "tayB"
        ban_tay = pt_than(AX_GOC - 2, Y0_GOC + 518) if nghieng else pt_than(AX_GOC + 132, Y0_GOC + 508)
        dinh_dau = [0.0, round(((Y0_GOC + 25) - ay_dau) * S_DAU * TI_LE_ANH, 4)]

        # Xương cơ sở: thân & tay dùng áo thun cộc tay trơn (p_thun), đầu trọc sạch không dính cổ áo, chân trần từ p_nu đã căn chuẩn
        xuong = {}
        xuong["dau"] = {"khop": pt_than(AX_GOC, Y_CO + 4), **them_manh(f"than/dau-{hg}", dau_troc[hg], la_dau=True, vien=2.5)}
        xuong["than"] = {"khop": pt_than(AX_GOC, Y_HONG), **them_manh(f"than/than-{hg}", p_thun[hg]["than"], vien=2.5)}
        if nghieng:
            xuong["tayGan"] = {"khop": pt_than(AX_GOC + 2, Y_VAI), **them_manh(f"than/tayGan-{hg}", p_thun[hg]["tayGan"], vien=2.5)}
            xuong["tayXa"] = {"khop": pt_than(AX_GOC + 2, Y_VAI), **them_manh(f"than/tayXa-{hg}", p_thun[hg]["tayXa"], vien=2.5)}
            xuong["chanGan"] = {"khop": pt_than(AX_GOC, Y_HONG), **them_manh(f"than/chanGan-{hg}", p_nu[hg]["chanGan"], vien=2.5)}
            xuong["chanXa"] = {"khop": pt_than(AX_GOC, Y_HONG), **them_manh(f"than/chanXa-{hg}", p_nu[hg]["chanXa"], vien=2.5)}
        else:
            xuong["tayA"] = {"khop": pt_than(AX_GOC - 82, Y_VAI), **them_manh(f"than/tayA-{hg}", p_thun[hg]["tayA"], vien=2.5)}
            xuong["tayB"] = {"khop": pt_than(AX_GOC + 82, Y_VAI), **them_manh(f"than/tayB-{hg}", p_thun[hg]["tayB"], vien=2.5)}
            xuong["chanA"] = {"khop": pt_than(AX_GOC - 52, Y_HONG), **them_manh(f"than/chanA-{hg}", p_nu[hg]["chanA"], vien=2.5)}
            xuong["chanB"] = {"khop": pt_than(AX_GOC + 52, Y_HONG), **them_manh(f"than/chanB-{hg}", p_nu[hg]["chanB"], vien=2.5)}

        # Biểu cảm mặt (xuong và trai; len không có mặt)
        mat_h = {}
        if hg in mat_map:
            for bc, m_img in mat_map[hg].items():
                mat_h[bc] = them_manh(f"mat/{bc}-{hg}", m_img, la_dau=True, vien=0.0, lut=True, giu_vun=True)

        do_h = {o: {} for o in O_DO}

        # Tóc
        for id_t, t_views in toc_map.items():
            m_t = them_manh(f"toc/{id_t}-{hg}", t_views[hg], la_dau=True, vien=2.2)
            # Đỉnh tóc để đặt tên/bóng nói
            ys_t = np.where(t_views[hg][..., 3] > 20)[0]
            dinh_t = round((int(ys_t.min()) - ay_dau) * S_DAU * TI_LE_ANH, 4) if len(ys_t) else dinh_dau[1]
            do_h["toc"][id_t] = {"dau": m_t, "dinh": dinh_t, "che": [], "anNen": []}

        # Nón + vùng cắt tóc tocHien để chỏm tóc không chọc xuyên nóc mũ
        for id_n, n_views in non_map.items():
            m_n = them_manh(f"non/{id_n}-{hg}", n_views[hg], la_dau=True, vien=2.4)
            am = n_views[hg][..., 3] > 35
            ys_n, xs_n = np.where(am)
            dinh_n = round((int(ys_n.min()) - ay_dau) * S_DAU * TI_LE_ANH, 4)
            # Tính mặt nạ tocHien: chỉ giữ tóc NẰM DƯỚI mép dưới của mũ
            x0_n, x1_n = int(xs_n.min()), int(xs_n.max())
            y_cut_l = int(np.where(am[:, x0_n])[0].max()) - 8
            y_cut_r = int(np.where(am[:, x1_n])[0].max()) - 8
            pts = []
            step = max(4, (x1_n - x0_n) // 24)
            for px in range(x0_n, x1_n + 1, step):
                col_y = np.where(am[:, px])[0]
                if len(col_y):
                    pts.append([round((px - AX_GOC) * S_DAU * TI_LE_ANH, 3), round((int(col_y.max()) - 6 - ay_dau) * S_DAU * TI_LE_ANH, 3)])
            y_bot_rig = round((CAN_H - ay_dau) * S_DAU * TI_LE_ANH, 3)
            xl_rig = round((x0_n - 80 - AX_GOC) * S_DAU * TI_LE_ANH, 3)
            xr_rig = round((x1_n + 80 - AX_GOC) * S_DAU * TI_LE_ANH, 3)
            toc_hien = [
                [xl_rig, y_bot_rig],
                [xl_rig, round((y_cut_l - ay_dau) * S_DAU * TI_LE_ANH, 3)],
                *pts,
                [xr_rig, round((y_cut_r - ay_dau) * S_DAU * TI_LE_ANH, 3)],
                [xr_rig, y_bot_rig],
            ]
            do_h["non"][id_n] = {"dau": m_n, "dinh": dinh_n, "tocHien": toc_hien, "che": [], "anNen": []}

        # Áo (áo thun cộc tay cơ bản + 3 phom gile/váy/khoác + biến thể màu sạch)
        tay_keys = ("tayGan", "tayXa") if nghieng else ("tayA", "tayB")
        for id_ao, hue, ss, vs, sset in AO_THUN:
            mon = {"che": [], "anNen": ["than", *tay_keys]}
            for k_b in ("than", *tay_keys):
                src = p_thun[hg][k_b]
                if hue is not None:
                    src = to_hsv_mask_recolor(src, la_ao_thun_kem(src[..., :3]), hue, ss, vs, sset)
                mon[k_b] = them_manh(f"ao/{id_ao}-{hg}-{k_b}", src, vien=2.5)
            do_h["ao"][id_ao] = mon

        for id_ao, hue, ss, vs, sset in AO_GILE:
            mon = {"che": [], "anNen": ["than", *tay_keys]}
            for k_b in ("than", *tay_keys):
                src = p_nam[hg][k_b]
                if hue is not None:
                    m_gile = ndimage.binary_dilation(la_ao_do_gile(src[..., :3]), iterations=2) & (~la_da(src[..., :3])) & (~la_ao_thun_kem(src[..., :3]))
                    src = to_hsv_mask_recolor(src, m_gile, hue, ss, vs, sset)
                mon[k_b] = them_manh(f"ao/{id_ao}-{hg}-{k_b}", src, vien=2.5)
            do_h["ao"][id_ao] = mon

        for id_ao, hue, ss, vs, sset in AO_VAY:
            mon = {"che": ["quan"], "anNen": ["than", *tay_keys]}
            for k_b in ("than", *tay_keys):
                src = p_nu[hg][k_b]
                if hue is not None:
                    src = to_hsv_mask_recolor(src, la_vay_xanh(src[..., :3]), hue, ss, vs, sset)
                mon[k_b] = them_manh(f"ao/{id_ao}-{hg}-{k_b}", src, vien=2.5)
            do_h["ao"][id_ao] = mon

        for id_ao, hue, ss, vs, sset in AO_KHOAC:
            mon = {"che": [], "anNen": ["than", *tay_keys]}
            for k_b in ("than", *tay_keys):
                src = p_khoac[hg][k_b]
                if hue is not None:
                    src = to_hsv_mask_recolor(src, la_khoac_ngoc(src[..., :3]), hue, ss, vs, sset)
                mon[k_b] = them_manh(f"ao/{id_ao}-{hg}-{k_b}", src, vien=2.5)
            do_h["ao"][id_ao] = mon

        # Quần (2 phom chuẩn: jean lật gấu + short kaki túi hộp)
        chan_keys = ("chanGan", "chanXa") if nghieng else ("chanA", "chanB")
        for id_q, hue, ss, vs, sset in QUAN_JEAN:
            mon = {"che": [], "anNen": list(chan_keys)}
            if not nghieng and "quan_than" in p_nam[hg]:
                qt = p_nam[hg]["quan_than"]
                if hue is not None:
                    qt = to_hsv_mask_recolor(qt, la_quan_jean(qt[..., :3]), hue, ss, vs, sset)
                mon["than"] = them_manh(f"quan/{id_q}-{hg}-than", qt, vien=2.0)
            for k_b in chan_keys:
                src = p_nam[hg][k_b]
                if hue is not None:
                    src = to_hsv_mask_recolor(src, la_quan_jean(src[..., :3]), hue, ss, vs, sset)
                mon[k_b] = them_manh(f"quan/{id_q}-{hg}-{k_b}", src, vien=2.5)
            do_h["quan"][id_q] = mon

        for id_q, hue, ss, vs, sset in QUAN_KAKI:
            mon = {"che": [], "anNen": list(chan_keys)}
            if not nghieng and "quan_than" in p_khoac[hg]:
                qt = p_khoac[hg]["quan_than"]
                if hue is not None:
                    qt = to_hsv_mask_recolor(qt, la_kaki(qt[..., :3]), hue, ss, vs, sset)
                mon["than"] = them_manh(f"quan/{id_q}-{hg}-than", qt, vien=2.0)
            for k_b in chan_keys:
                src = p_khoac[hg][k_b]
                if hue is not None:
                    src = to_hsv_mask_recolor(src, la_kaki(src[..., :3]), hue, ss, vs, sset)
                mon[k_b] = them_manh(f"quan/{id_q}-{hg}-{k_b}", src, vien=2.5)
            do_h["quan"][id_q] = mon

        # Dép / Giày (vẽ lớp trên cùng của xương chân)
        dep_pairs = (("chanGan", "depGan"), ("chanXa", "depXa")) if nghieng else (("chanA", "depA"), ("chanB", "depB"))
        for id_d, hue, ss, vs, sset in DEP_DA:
            mon = {"che": [], "anNen": []}
            for k_b, k_src in dep_pairs:
                src = p_nam[hg][k_src]
                if hue is not None:
                    src = to_hsv_mask_recolor(src, la_dep_nau(src[..., :3]), hue, ss, vs, sset)
                mon[k_b] = them_manh(f"dep/{id_d}-{hg}-{k_b}", src, vien=2.5)
            do_h["dep"][id_d] = mon

        for id_d, hue, ss, vs, sset in GIAY_TT:
            mon = {"che": [], "anNen": []}
            for k_b, k_src in dep_pairs:
                src = p_khoac[hg][k_src]
                if hue is not None:
                    src = to_hsv_mask_recolor(src, la_giay_san_ho(src[..., :3]), hue, ss, vs, sset)
                mon[k_b] = them_manh(f"dep/{id_d}-{hg}-{k_b}", src, vien=2.5)
            do_h["dep"][id_d] = mon

        rig["huong"][hg] = {
            "xuong": xuong,
            "thuTu": thu_tu,
            "tayCam": tay_cam,
            "banTay": ban_tay,
            "dinhDau": dinh_dau,
            "mat": mat_h,
            "do": do_h,
        }

    # --- Tự kiểm chất lượng mảnh (chấm vụn / quầng trắng) ---
    loi_vun = 0
    for k, im in anh.items():
        st = M.kiem_tra_manh(np.array(im), k)
        if st["cum_vun"] > 0:
            loi_vun += 1
    print(f"5. Tổng {len(anh)} mảnh (cảnh báo vụn: {loi_vun}). Đang đóng gói atlas...")

    ds = sorted(anh.keys())
    trang, khung = dong_goi(anh, ds, canh=2048, dem=6)
    if RA.exists():
        shutil.rmtree(RA)
    RA.mkdir(parents=True)
    for i, t in enumerate(trang):
        t.save(RA / f"atlas-{i}.png", optimize=True)
    rig["atlas"] = [f"atlas-{i}.png" for i in range(len(trang))]
    rig["khung"] = khung
    (RA / "rig-mem.json").write_text(json.dumps(rig, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"   Đã ghi {len(trang)} trang atlas + rig-mem.json -> {RA}")

    # --- Dựng ảnh soát trực quan (soat-rig-mem.png) ---
    ve_anh_soat(rig, anh)


def ghep_preview(rig: dict, anh: dict[str, Image.Image], hg: str, tp: dict, mat: str = "binh-thuong") -> Image.Image:
    h = rig["huong"][hg]
    tl = rig["tiLeAnh"]
    W, H = 340, 440
    ax, ay = W // 2, H - 30
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mon = {o: tp.get(o) and h["do"][o].get(tp[o]) for o in O_DO}
    che = {c for o in O_DO for c in ((mon[o] or {}).get("che") or [])}
    an_nen = {x for o in O_DO if o not in che for x in ((mon[o] or {}).get("anNen") or [])}

    def dan(p, mask=None):
        im = anh[p["anh"]]
        x, y = round(ax + p["x"] / tl), round(ay + p["y"] / tl)
        if mask is not None:
            m = Image.new("L", (W, H), 0)
            ImageDraw.Draw(m).polygon([(ax + px / tl, ay + py / tl) for px, py in mask], fill=255)
            lop = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            lop.alpha_composite(im, (x, y))
            arr = np.array(lop)
            arr[..., 3] = np.minimum(arr[..., 3], np.array(m))
            cv.alpha_composite(Image.fromarray(arr, "RGBA"))
        else:
            cv.alpha_composite(im, (x, y))

    for ten in h["thuTu"]:
        p = h["xuong"][ten]
        if "anh" in p and ten not in an_nen:
            dan(p)
        for o in THU_TU_LOP:
            if o == "mat":
                if ten == "dau" and "mat" not in che and h["mat"]:
                    dan(h["mat"].get(mat) or h["mat"]["binh-thuong"])
                continue
            if o in che or not mon[o] or ten not in mon[o]:
                continue
            m = mon["non"].get("tocHien") if (o == "toc" and mon["non"] and "toc" not in che) else None
            dan(mon[o][ten], m)
    return cv


def ve_anh_soat(rig: dict, anh: dict[str, Image.Image]) -> None:
    """Xuất nhan-vat/xem/soat-rig-mem.png: 5 bộ đồ tiêu biểu x 3 hướng + hàng 7 biểu cảm."""
    bos = [
        ("Mặc định (Thun)",  {"toc": "toc-ngan", "ao": "ao-ba-lo-trang", "quan": "quan-dui-xanh", "dep": "dep-rom-vang", "non": None}),
        ("Áo Thun + Kaki",   {"toc": "toc-ngan", "ao": "ao-ba-lo-xanh", "quan": "quan-short-kaki", "dep": "giay-the-thao", "non": "mu-tai-beo"}),
        ("Nữ Váy Yếm",       {"toc": "toc-duoi-ngua", "ao": "vay-hoa", "quan": "quan-dui-xanh", "dep": "dep-lao-hong", "non": None}),
        ("Bob Áo Khoác",     {"toc": "toc-mai-bang", "ao": "ao-khoac-gio", "quan": "quan-short-kaki", "dep": "giay-the-thao", "non": "mu-luoi-trai-xanh"}),
        ("Gile & Mũ Rơm",    {"toc": "toc-xoan", "ao": "ao-gile-cau", "quan": "quan-luffy", "dep": "dep-rom-vang", "non": "mu-rom-luffy"}),
    ]
    from PIL import ImageFont
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
    cw, ch = 220, 290
    board = Image.new("RGBA", (cw * 7 + 40, ch * 3 + 90), (242, 234, 218, 255))
    d = ImageDraw.Draw(board)
    for c, (ten, tp) in enumerate(bos):
        d.text((20 + c * cw + 20, 10), ten, font=font, fill=(63, 46, 43, 255))
        for r, hg in enumerate(HUONG):
            im = ghep_preview(rig, anh, hg, tp)
            im_s = M.thu_premul(im, cw - 12, round((cw - 12) * im.height / im.width))
            board.alpha_composite(im_s, (20 + c * cw + 6, 36 + r * ch))

    # Hàng biểu cảm (2 cột bên phải, 7 biểu cảm)
    bcs = ["binh-thuong", "chop-mat", "vui", "tap-trung", "ngac-nhien", "keo", "buon"]
    tp_ex = {"toc": "toc-ngan", "ao": "ao-ba-lo-trang", "quan": "quan-dui-xanh", "dep": "dep-rom-vang", "non": None}
    for idx, bc in enumerate(bcs):
        col = 5 + (idx % 2)
        row = idx // 2
        im = ghep_preview(rig, anh, "xuong", tp_ex, mat=bc)
        head_c = im.crop((30, 10, 310, 260))
        hs = M.thu_premul(head_c, 190, 170)
        bx = 20 + col * cw + 15
        by = 36 + row * 215
        board.alpha_composite(hs, (bx, by))
        d.text((bx + 40, by + 174), bc, font=font, fill=(63, 46, 43, 255))

    XEM.parent.mkdir(parents=True, exist_ok=True)
    board.save(XEM)
    print(f"   Ảnh soát -> {XEM}")


if __name__ == "__main__":
    dung()
