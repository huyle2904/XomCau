"""Bộ icon mịn của GUI Xóm Câu: tách từ ảnh AI độ phân giải cao, không pixel hoá.

Vào (gui/nguon/):
- sheet-icon.webp, sheet-icon-2.webp: mỗi tấm 4 cột x 3 hàng icon trên nền trong suốt (tên theo thứ tự đọc ở ICON).
- icon-<tên>.webp: một icon lẻ trên nền trong suốt (icon thiếu, vẽ bằng GPT Image 2 cùng kiểu với hai tấm trên).

Mỗi icon:
1. Làm sạch alpha: bỏ hạt bụi alpha thấp, kéo phần thân (alpha nén webp 249 - 253) về đặc 255, mép giữ dải chuyển mịn.
2. Giữ các mảng liền (8 hướng) đủ lớn có tâm nằm trong ô của icon, bỏ hạt lẻ và phần lấn của icon bên cạnh.
3. Làm mượt mép: tranh nguồn vẽ kiểu khối nên viền ngoài và nét viền tối đi bậc thang; làm mờ rồi cắt lại mặt nạ
   bóng icon và mặt nạ nét tối (Gauss rồi dốc hẹp) để bậc thang thành đường cong, màu hai bên nét lấy từ tranh gốc.
4. Cắt sát theo alpha, đặt giữa hình vuông có lề, thu về CO x CO bằng Lanczos trên màu nhân alpha (không viền trắng,
   không viền đen quanh mép).
Ra: gui/anh/icon/<tên>.webp (CO x CO, đủ nét cho icon 52 px CSS ở DPR 3) và gui/xem/xem-icon.png (bảng xem nhanh).

Chạy: python gui/cong-cu/lam_icon.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import GUI  # noqa: E402

NGUON = GUI / "nguon"
RA = GUI / "anh" / "icon"
XEM = GUI / "xem"
CO = 160  # cạnh icon xuất (px)
LE = 0.04  # lề trong suốt mỗi bên, tính theo cạnh
ICON = {
    "sheet-icon.webp": ["xu", "ngoc-trai", "loa-phuong", "gio-ca", "so-ca", "cho", "can-cau", "thung-da", "cai-dat", "chat", "moi-giun", "cup"],
    "sheet-icon-2.webp": ["tu-do", "ban-do", "moi-cam", "moi-tep", "moi-banh-mi", "vay-ca", "day-cuoc", "phieu-giam-gia", "ho-so", "khoe", "sao", "thu"],
}
ALPHA_BUI, ALPHA_DAC = 14, 236  # alpha dưới mức bụi thành 0, trên mức đặc thành 255, ở giữa kéo giãn tuyến tính
MANG_NHO = 120  # mảng liền nhỏ hơn (px ảnh nguồn) là hạt bụi
MUOT_SIGMA, MUOT_DOC = 2.5, 0.22  # làm mờ Gauss (px nguồn, cỡ nửa bậc thang của tranh) và độ rộng dốc khi cắt lại
NET_TOI = 0.3  # độ sáng (0..1) dưới mức này là nét viền tối


def lam_sach(a: np.ndarray, o: tuple[int, int, int, int] | None = None) -> np.ndarray:
    """Ảnh RGBA float 0..1 đã làm sạch alpha; o = (x0, y0, x1, y1) là ô của icon trong tấm (None: cả ảnh)."""
    rgb = a[..., :3].astype(np.float32) / 255
    al = np.clip((a[..., 3].astype(np.float32) - ALPHA_BUI) / (ALPHA_DAC - ALPHA_BUI), 0, 1)
    nhan, so = ndimage.label(al > 0.2, structure=np.ones((3, 3)))
    giu = np.zeros(so + 1, bool)
    if so:
        dien_tich = ndimage.sum_labels(np.ones_like(al), nhan, np.arange(1, so + 1))
        tam = ndimage.center_of_mass(al > 0.2, nhan, np.arange(1, so + 1))
        for i, (s, (cy, cx)) in enumerate(zip(dien_tich, tam), start=1):
            trong_o = o is None or (o[0] <= cx < o[2] and o[1] <= cy < o[3])
            giu[i] = s >= MANG_NHO and trong_o
    mat_na = ndimage.binary_dilation(giu[nhan], iterations=3)  # nở 3 px để giữ dải mép mờ quanh mảng
    al = al * mat_na
    ys, xs = np.nonzero(al > 0.02)
    y0, x0 = max(ys.min() - 8, 0), max(xs.min() - 8, 0)
    return np.dstack([rgb, al])[y0:ys.max() + 9, x0:xs.max() + 9]


def lam_muot(f: np.ndarray) -> np.ndarray:
    """Biến bậc thang ở bóng icon và ở nét viền tối thành đường cong mịn; màu lấy từ tranh gốc."""
    rgb, al = f[..., :3], f[..., 3]

    def cat_lai(m: np.ndarray) -> np.ndarray:
        return np.clip((ndimage.gaussian_filter(m.astype(np.float32), MUOT_SIGMA) - 0.5) / MUOT_DOC + 0.5, 0, 1)

    dac = al > 0.5
    toi = dac & (rgb @ np.array([0.299, 0.587, 0.114], np.float32) < NET_TOI)
    u8 = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
    # lớp sáng: chỗ nét tối được lấp bằng màu sáng quanh nó; lớp tối: màu nét tối lan ra hai bên
    sang = cv2.inpaint(u8, toi.astype(np.uint8) * 255, 4, cv2.INPAINT_TELEA).astype(np.float32) / 255
    lan_toi = cv2.inpaint(u8, (~toi).astype(np.uint8) * 255, 4, cv2.INPAINT_TELEA).astype(np.float32) / 255
    net = cat_lai(toi)[..., None]
    mau = sang * (1 - net) + lan_toi * net
    # bóng mới có thể nở ra ngoài bóng cũ một chút: chỗ đó lấy màu của điểm gần nhất trong bóng cũ
    gan = ndimage.distance_transform_edt(~dac, return_distances=False, return_indices=True)
    return np.dstack([mau[gan[0], gan[1]], cat_lai(dac)])


def dong_goi(f: np.ndarray) -> Image.Image:
    """Cắt sát alpha, đặt giữa hình vuông có lề, thu về CO x CO trên màu nhân alpha."""
    ys, xs = np.nonzero(f[..., 3] > 0.02)
    f = f[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = f.shape[:2]
    canh = round(max(w, h) / (1 - 2 * LE))
    vuong = np.zeros((canh, canh, 4), np.float32)
    y0, x0 = (canh - h) // 2, (canh - w) // 2
    vuong[y0:y0 + h, x0:x0 + w] = f
    nhan_alpha = np.dstack([vuong[..., :3] * vuong[..., 3:], vuong[..., 3:]])
    kenh = [Image.fromarray(nhan_alpha[..., i], "F").resize((CO, CO), Image.Resampling.LANCZOS) for i in range(4)]
    r, g, b, al = (np.asarray(k, np.float32) for k in kenh)
    al = np.clip(al, 0, 1)
    rgb = np.dstack([r, g, b]) / np.maximum(al, 1e-4)[..., None]
    rgba = np.dstack([np.clip(rgb, 0, 1), al])
    rgba[al < 1 / 255] = 0
    return Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), "RGBA")


def lam_icon() -> dict[str, Image.Image]:
    ra: dict[str, Image.Image] = {}
    for sheet, ten in ICON.items():
        a = np.asarray(Image.open(NGUON / sheet).convert("RGBA"))
        h, w = a.shape[:2]
        for i, t in enumerate(ten):
            c, hng = i % 4, i // 4
            o = (c * w / 4, hng * h / 3, (c + 1) * w / 4, (hng + 1) * h / 3)
            ra[t] = dong_goi(lam_muot(lam_sach(a, o)))
    for f in sorted(NGUON.glob("icon-*.webp")):
        ra[f.stem.removeprefix("icon-")] = dong_goi(lam_muot(lam_sach(np.asarray(Image.open(f).convert("RGBA")))))
    RA.mkdir(parents=True, exist_ok=True)
    for t, im in ra.items():
        im.save(RA / f"{t}.webp", "WEBP", quality=92, alpha_quality=100, method=6)
    return ra


def bang_xem(ra: dict[str, Image.Image]) -> Image.Image:
    """Bảng xem nhanh: mỗi icon ở cỡ gốc trên nền kem và trên nền cỏ, kèm cỡ hiển thị 24 px."""
    cot, o = 7, CO + 40
    hang = (len(ra) + cot - 1) // cot
    cv = Image.new("RGB", (cot * o, hang * (o + 30)), (246, 231, 200))
    d = ImageDraw.Draw(cv)
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except OSError:
        font = ImageFont.load_default()
    for i, (t, im) in enumerate(ra.items()):
        x, y = (i % cot) * o, (i // cot) * (o + 30)
        if (i // cot + i % cot) % 2:
            d.rectangle([x, y, x + o - 1, y + o + 29], fill=(119, 201, 71))
        cv.paste(im, (x + 20, y + 6), im)
        nho = im.resize((24 * 2, 24 * 2), Image.Resampling.LANCZOS)
        cv.paste(nho, (x + o - 52, y + o - 30), nho)
        d.text((x + 8, y + o + 4), t, fill=(42, 26, 20), font=font)
    return cv


if __name__ == "__main__":
    bo = lam_icon()
    XEM.mkdir(parents=True, exist_ok=True)
    bang_xem(bo).save(XEM / "xem-icon.png")
    print(f"{len(bo)} icon -> {RA}")
