"""Nhân vật 4 hướng khớp artstyle nền gốc (tai-lieu/anh-chuan/nen-avatar-style-goc.webp).

Sheet AI: 2 hàng (nam, nữ) x 4 cột (xuống, trái, phải, lên), nền trong suốt.
Nền gốc không bị ép lưới pixel, nên nhân vật cũng không ép lưới; chỉ chỉnh 2 thứ đo được:
1. Vùng tối: nền không có đen tuyền (1% pixel tối nhất vẫn sáng ~45/255), còn AI hay vẽ tóc
   và viền đen tuyền, nên vùng tối được nâng về nâu than.
2. Độ nét: thu nhỏ bằng trung bình vùng (BOX) rồi làm mềm nhẹ cho bằng độ nét của nền
   (tỉ lệ Laplacian/gradient ở mép: nền 0.102, nhân vật 0.107 với SIGMA 0.45).
`MAU_SAN` còn dùng cho ảnh thẻ sinh vật (sinh-vat/cong-cu/xuat_the.py).

Chạy: python cong-cu-chung/nhan_vat_4_huong.py nhan-vat/nguon/sheet-nhan-vat-4-huong.webp nhan-vat/nguon
Ra: goc/<giới>-<hướng>.png (cỡ gốc, nâng vùng tối) cho hướng xuống, trái, lên; rig mềm dựng từ đây đã bỏ (nhân vật là pixel B),
ảnh gốc chỉ còn làm thước người trong script dựng map, nội thất.
Mọi file cùng cỡ khung (tính trên cả 4 hướng); điểm neo là giữa chân: x = giữa khung, y = đáy khung.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from xu_ly_sprite import extract_sprites

HANG = ("nam", "nu")
COT = ("xuong", "trai", "phai", "len")
MAU_SAN = np.array([54, 40, 36], np.float32)  # đen tuyền được nâng về nâu than này
NGUONG_TOI = 100.0  # chỉ nâng pixel có độ sáng dưới ngưỡng, càng tối nâng càng nhiều
CAO_TREN_NEN = 100  # px: nhân vật nam hướng xuống trên nền rộng 1672px (tỉ lệ như phòng câu Avatar)
SIGMA = 0.45
LE_X1 = 3  # px chừa quanh sprite x1 cho mép mềm


def nang_vung_toi(rgb: np.ndarray) -> np.ndarray:
    f = rgb.astype(np.float32)
    lum = f @ np.array([0.299, 0.587, 0.114], np.float32)
    w = np.clip(1 - lum / NGUONG_TOI, 0, 1)[..., None]
    return np.clip(f + w * MAU_SAN, 0, 255)


def neo_giua_chan(sprite: np.ndarray) -> np.ndarray:
    """Đặt sprite vào khung sao cho giữa bàn chân nằm giữa khung (đổi hướng không bị giật)."""
    dac = sprite[..., 3] > 0
    h, w = dac.shape
    xs = np.nonzero(dac[int(h * 0.93):].any(axis=0))[0]
    neo = (xs.min() + xs.max()) / 2
    nua = int(np.ceil(max(neo, w - neo))) + 2
    khung = np.zeros((h, 2 * nua, 4), np.uint8)
    x0 = int(round(nua - neo))
    khung[:, x0:x0 + w] = sprite
    return khung


def thu_nho_khop_nen(sprite: np.ndarray, ti_le: float, sigma: float = SIGMA) -> np.ndarray:
    """Thu nhỏ trên kênh đã nhân alpha (mép không bị viền đen) rồi làm mềm bằng Gauss."""
    alpha = sprite[..., 3:4].astype(np.float32) / 255
    pm = np.concatenate([sprite[..., :3].astype(np.float32) * alpha, alpha * 255], axis=-1)
    h, w = sprite.shape[:2]
    co = (max(1, round(w * ti_le)), max(1, round(h * ti_le)))
    pm = np.stack([np.asarray(Image.fromarray(pm[..., k], "F").resize(co, Image.Resampling.BOX))
                   for k in range(4)], axis=-1)
    pm = np.pad(pm, ((LE_X1, LE_X1), (LE_X1, LE_X1), (0, 0)))
    pm = np.stack([ndimage.gaussian_filter(pm[..., k], sigma) for k in range(4)], axis=-1)
    alpha = pm[..., 3:4] / 255
    rgb = np.where(alpha > 1e-4, pm[..., :3] / np.maximum(alpha, 1e-4), 0)
    return np.concatenate([np.clip(rgb, 0, 255), np.clip(pm[..., 3:4], 0, 255)], axis=-1).round().astype(np.uint8)


def khung_chung(bo: dict[str, np.ndarray]) -> dict[str, Image.Image]:
    """Đưa mọi sprite về cùng cỡ khung: canh đáy, giữ điểm neo ở giữa khung."""
    rong = max(a.shape[1] for a in bo.values())
    cao = max(a.shape[0] for a in bo.values())
    ra = {}
    for ten, a in bo.items():
        khung = np.zeros((cao, rong, 4), np.uint8)
        x0 = (rong - a.shape[1]) // 2
        khung[cao - a.shape[0]:, x0:x0 + a.shape[1]] = a
        ra[ten] = Image.fromarray(khung, "RGBA")
    return ra


def xu_ly(sheet: Path, thu_muc_ra: Path) -> None:
    sprites = extract_sprites(Image.open(sheet), cols=len(COT), rows=len(HANG))
    if any(s is None for s in sprites):
        raise ValueError(f"{sheet}: thiếu ô, cần đủ {len(HANG)} hàng x {len(COT)} cột")
    goc = {}
    for i, s in enumerate(sprites):
        a = np.array(s)
        a[..., :3] = nang_vung_toi(a[..., :3]).round().astype(np.uint8)
        goc[f"{HANG[i // len(COT)]}-{COT[i % len(COT)]}"] = neo_giua_chan(a)
    thu_muc = thu_muc_ra / "goc"
    thu_muc.mkdir(parents=True, exist_ok=True)
    for ten, anh in khung_chung(goc).items():
        if not ten.endswith("-phai"):  # hướng phải = lật hướng trái lúc chạy
            anh.save(thu_muc / f"{ten}.png")


if __name__ == "__main__":
    xu_ly(Path(sys.argv[1]), Path(sys.argv[2]))
