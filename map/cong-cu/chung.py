"""Hàm dùng chung cho script dựng map v2 (map/cong-cu/): bảng màu map, đường dẫn."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import MAP  # noqa: E402

CONG_CU = MAP / "cong-cu"
NGUON = CONG_CU / "nguon"              # ảnh AI nguồn của vật
BEN_ONG_BA = MAP / "ben-ong-ba"        # đầu ra: ben-ong-ba.json, vat.png, vat.json
NEN = BEN_ONG_BA / "nen"               # đầu ra: mảnh nền nen-<cột>-<hàng>.png
XEM = BEN_ONG_BA / "xem"               # đầu ra: ảnh duyệt
THU_VIEN = MAP / "thu-vien"            # thư viện vật dùng chung mọi map: vat.png, vat.json
PHO_CAU_SON = MAP / "pho-cau-son"      # đầu ra map Phố Cầu Son
DOI_THONG = MAP / "doi-thong-thac-bac"  # đầu ra map Đồi Thông Thác Bạc


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


BANG_HEX = json.loads((CONG_CU / "bang-mau.json").read_text(encoding="utf-8"))["mau"]
BANG = np.array([hex_rgb(h) for h in BANG_HEX], dtype=np.uint8)
# Ảnh AI của vật chỉ ánh xạ vào 59 màu đầu (bảng gốc), để nối thêm màu ở cuối không đổi pixel vật cũ khi dựng lại;
# màu nối thêm (gạch lát phố...) chỉ dùng cho nền vẽ bằng code, gọi qua M().
SO_MAU_ANH = 59


def M(h):
    """Màu theo mã hex, bắt buộc có trong bảng chung."""
    h = h.upper()
    if h not in BANG_HEX:
        raise ValueError(f"màu {h} không có trong bảng chung")
    return np.array(hex_rgb(h), dtype=np.uint8)


def _lab(rgb):
    c = rgb.astype(np.float64) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    x = c @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]])
    x /= np.array([0.95047, 1.0, 1.08883])
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


BANG_LAB = _lab(BANG)


def ve_bang(rgb, cam=None):
    """Ánh xạ từng pixel về màu gần nhất (Lab) trong bảng chung; cam là danh sách chỉ số màu không được dùng."""
    lab = _lab(rgb.reshape(-1, 3))
    d = ((lab[:, None, :] - BANG_LAB[None, :SO_MAU_ANH, :]) ** 2).sum(-1)
    if cam:
        d[:, cam] = 1e9
    return BANG[:SO_MAU_ANH][d.argmin(1)].reshape(rgb.shape)
