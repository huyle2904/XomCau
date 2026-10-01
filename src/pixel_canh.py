"""Chuẩn pixel chung cho mọi hình trong cảnh (nhân vật, trang phục, nhà, cây, vật, nền) của Xóm Câu.

Mục tiêu: giống kiểu ben-dua (người cao 48 px, ảnh AI thu về cỡ thật, alpha cứng, ít màu, hiện kiểu giữ hạt)
nhưng nét hơn một chút: người cao 100 px thế giới = 50 pixel nghệ thuật, mỗi pixel nghệ thuật là khối 2x2 px.
Không làm mịn, không dither. Ảnh ra giữ nguyên cỡ ảnh vào nên neo, toạ độ, rig không phải đổi.
GUI và sinh vật không dùng file này.
"""
from __future__ import annotations

import numpy as np
from PIL import Image

HE_SO = 2  # 1 pixel nghệ thuật = 2 px thế giới

# Số màu tối đa cho mỗi ảnh (ben-dua: nhà 80, đồ nhỏ 32, khung nhân vật khoảng 200 cho cả người).
SO_MAU = {
    "nhan-vat": 40,   # mỗi mảnh rig: thân, mặt, tóc, áo, quần, dép, nón
    "vat-lon": 96,    # nhà, cổng, cây to, chòi, xuồng
    "vat-nho": 40,    # bụi, hàng rào, ghế, lu, bảng, hoa, cỏ, đá
    "nen": 128,       # nền ghép, mảnh nền 1024, nền một tấm
}

NGUONG_ALPHA = 128


def pixel_hoa(anh: Image.Image, so_mau: int, he_so: int = HE_SO) -> Image.Image:
    """Thu về 1/he_so (BOX trên kênh đã nhân alpha), alpha cứng, ép tối đa so_mau màu không dither,
    rồi phóng lại he_so lần kiểu nearest và cắt đúng cỡ ảnh vào."""
    vao = anh.convert("RGBA")
    w, h = vao.size
    nho_w, nho_h = -(-w // he_so), -(-h // he_so)
    nho = vao.convert("RGBa").resize((nho_w, nho_h), Image.Resampling.BOX).convert("RGBA")
    a = np.array(nho)
    dac = a[..., 3] >= NGUONG_ALPHA
    if not dac.any():
        return Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rgb = np.ascontiguousarray(a[..., :3])
    dai = Image.fromarray(rgb[dac][None, :, :], "RGB")
    so = max(2, min(so_mau, 256))
    bang = dai.quantize(colors=so, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    da_ep = np.array(Image.fromarray(rgb, "RGB").quantize(palette=bang, dither=Image.Dither.NONE).convert("RGB"))
    ra = np.zeros_like(a)
    ra[..., :3] = da_ep
    ra[..., 3] = np.where(dac, 255, 0)
    to = Image.fromarray(ra, "RGBA").resize((nho_w * he_so, nho_h * he_so), Image.Resampling.NEAREST)
    return to.crop((0, 0, w, h))


def pixel_hoa_nen(anh: Image.Image, so_mau: int = SO_MAU["nen"], he_so: int = HE_SO) -> Image.Image:
    """Bản cho ảnh nền không trong suốt (RGB): như pixel_hoa nhưng mọi điểm đều đặc."""
    return pixel_hoa(anh.convert("RGBA"), so_mau, he_so).convert("RGB")
