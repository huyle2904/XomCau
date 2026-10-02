"""Icon pixel của GUI kiểu bản cũ (commit ed8b846) nhưng gấp đôi số pixel: cùng cỡ trên màn, nét và rõ hơn.

Bản cũ: icon 12, 20, 32 px phóng x2 trong game. Bản này: 24, 40, 64 px hiện x1, nên mỗi icon có gấp đôi số pixel.
Cách làm giống `xu_ly_icon` bản cũ (cùng sheet AI, cùng `pixelize`), chỉ khác lưới gấp đôi và một bước dọn hạt:
1. Tách icon từ sheet AI (`gui/nguon/sheet-icon.webp`, `sheet-icon-2.webp`, 4 cột x 3 hàng; `sheet-bieu-cam.webp`, 3 cột x 2 hàng)
   và icon lẻ (`LE`: `icon-tui.webp`, `icon-viec.webp`).
2. `pixelize` (cong-cu-chung/xu_ly_sprite.py): thu BOX về lưới sao cho cạnh dài của hình bằng cỡ - 2,
   ép về bảng màu chung `cong-cu-chung/bang-mau-chung.npy` (có hồng, xanh dương; bỏ 3 màu gần đen tuyền có độ sáng
   dưới TOI_NHAT để không đen tuyền, ô tối rơi về nâu than), alpha cứng,
3. Dọn hạt: ô bên trong khác màu cả 4 ô kề và gần màu (tổng sai khác RGB tối đa 60) với màu nhiều nhất trong
   8 ô kề thì lấy màu đó; giữ chấm tương phản cao (mắt, điểm sáng, dấu x).
4. Đặt giữa ô vuông cỡ x cỡ, nền trong suốt.

Ra: gui/anh/icon-px/<tên>-24.png, -40.png, -64.png (32 tên) và gui/xem/xem-icon-px.png
(mỗi icon: bản cũ 20 px phóng x2, bản mới 40 px x1, icon mịn webp thu về 40 px nếu có; cùng cỡ trên màn).

Chạy: python gui/cong-cu/lam_icon_px.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from collections import Counter
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "cong-cu-chung"))
from duong_dan import GUI  # noqa: E402
from xu_ly_sprite import extract_sprites, pixelize, tai_bang_mau  # noqa: E402

NGUON = GUI / "nguon"
RA = GUI / "anh" / "icon-px"
XEM = GUI / "xem"
CO = (24, 40, 64)
VIEN = (42, 26, 20)
ICON = {
    "sheet-icon.webp": ["xu", "ngoc-trai", "loa-phuong", "gio-ca", "so-ca", "cho", "can-cau", "thung-da", "cai-dat", "chat", "moi-giun", "cup"],
    "sheet-icon-2.webp": ["tu-do", "ban-do", "moi-cam", "moi-tep", "moi-banh-mi", "vay-ca", "day-cuoc", "phieu-giam-gia", "ho-so", "khoe", "sao", "thu"],
}
# icon lẻ vẽ thêm cùng kiểu (một hình mỗi ảnh): túi (nút Túi điện thoại), việc (nhiệm vụ ngày, chuỗi người mới)
LE = {"tui": "icon-tui.webp", "viec": "icon-viec.webp"}
# 6 biểu cảm khi chơi nhiều người (choi-chung/du-lieu.json `bieuCam`), một sheet AI 3 cột x 2 hàng; ô vẫy tay ghép từ một
# ảnh AI riêng (bàn tay) vì ảnh đầu tiên vẽ người bị cắt ngang thân
BIEU_CAM = {"sheet-bieu-cam.webp": ["bc-vay-tay", "bc-cuoi", "bc-tim", "bc-wow", "bc-buon", "bc-khoe-ca"]}
DON_NGUONG = 60  # tổng sai khác RGB tối đa để coi một ô lẻ là hạt nhiễu
TOI_NHAT = 18  # bỏ màu bảng có độ sáng dưới mức này (gần đen tuyền)


def nguon() -> dict[str, Image.Image]:
    ra = {}
    for sheet, ten in ICON.items():
        for t, s in zip(ten, extract_sprites(Image.open(NGUON / sheet), cols=4, rows=3)):
            ra[t] = s
    for sheet, ten in BIEU_CAM.items():
        for t, s in zip(ten, extract_sprites(Image.open(NGUON / sheet), cols=3, rows=2)):
            ra[t] = s
    # icon lẻ: giữ mảng liền lớn nhất
    for t, f in LE.items():
        a = np.array(Image.open(NGUON / f).convert("RGBA"))
        lab, n = ndimage.label(a[..., 3] > 40)
        k = np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))) + 1
        ys, xs = np.where(lab == k)
        c = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
        c[..., 3] = np.where(lab[ys.min():ys.max() + 1, xs.min():xs.max() + 1] == k, c[..., 3], 0)
        ra[t] = Image.fromarray(c)
    return ra


def don_hat(im: Image.Image) -> Image.Image:
    a = np.array(im)
    o = a.copy()
    h, w = a.shape[:2]
    duc = a[..., 3] > 0
    vien = duc & np.all(a[..., :3] == VIEN, axis=2)
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if not duc[y, x] or vien[y, x]:
                continue
            c = tuple(a[y, x, :3])
            ke4 = [tuple(a[y + dy, x + dx, :3]) for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)) if duc[y + dy, x + dx]]
            if len(ke4) < 4 or c in ke4:
                continue
            ke = [tuple(a[y + dy, x + dx, :3]) for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                  if (dy or dx) and duc[y + dy, x + dx] and not vien[y + dy, x + dx]]
            if not ke:
                continue
            m = Counter(ke).most_common(1)[0][0]
            if np.abs(np.array(m, int) - np.array(c, int)).sum() <= DON_NGUONG:
                o[y, x, :3] = m
    return Image.fromarray(o)


def icon(s: Image.Image, co: int, bang: np.ndarray) -> Image.Image:
    w, h = s.size
    im = pixelize(s, max(1, round((co - 2) * w / max(w, h))), bang)
    if im.height > co:
        im = pixelize(s, max(1, round((co - 2) * w / h)), bang)
    im = don_hat(im)
    out = Image.new("RGBA", (co, co))
    out.alpha_composite(im, ((co - im.width) // 2, (co - im.height) // 2))
    return out


def icon_cu(ten: str) -> Image.Image | None:
    b = subprocess.run(["git", "show", f"ed8b846:gui/anh/icon/{ten}-20.png"], capture_output=True, cwd=GOC).stdout
    return Image.open(BytesIO(b)).convert("RGBA") if b else None


def bang_xem(ten: list[str]) -> Image.Image:
    giay, chu, nhat = (246, 231, 200, 255), (42, 26, 20, 255), (107, 84, 67, 255)
    f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 14)
    f_tieu = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 16)
    o_w, o_h, cot = 300, 64, 3
    hang = (len(ten) + cot - 1) // cot
    img = Image.new("RGBA", (cot * o_w + 20, 52 + hang * o_h), giay)
    d = ImageDraw.Draw(img)
    d.text((10, 6), "Icon pixel: cũ 20 px x2 | mới 40 px x1 | mịn webp thu về 40 px (cùng cỡ trên màn)", font=f_tieu, fill=chu)
    d.text((10, 28), "Mới: gấp đôi số pixel của bản cũ, bảng màu chung, alpha cứng, viền #2A1A14.", font=f, fill=nhat)
    for i, t in enumerate(ten):
        x, y = 10 + (i % cot) * o_w, 52 + (i // cot) * o_h
        cu = icon_cu(t)
        if cu is not None:
            img.alpha_composite(cu.resize((cu.width * 2, cu.height * 2), Image.NEAREST), (x, y))
        else:
            d.text((x + 6, y + 14), "mới", font=f, fill=nhat)
        img.alpha_composite(Image.open(RA / f"{t}-40.png"), (x + 52, y + 2))
        min_ = GUI / "anh" / "icon" / f"{t}.webp"
        if min_.exists():
            img.alpha_composite(Image.open(min_).convert("RGBA").resize((40, 40), Image.LANCZOS), (x + 100, y + 2))
        d.text((x + 150, y + 14), t, font=f, fill=chu)
    return img


def main() -> None:
    bang = tai_bang_mau()
    bang = bang[(bang * [0.299, 0.587, 0.114]).sum(1) >= TOI_NHAT]
    shutil.rmtree(RA, ignore_errors=True)
    RA.mkdir(parents=True)
    src = nguon()
    ten = sorted(src)
    for t in ten:
        for co in CO:
            icon(src[t], co, bang).save(RA / f"{t}-{co}.png")
    XEM.mkdir(parents=True, exist_ok=True)
    bang_xem(ten).convert("RGB").save(XEM / "xem-icon-px.png")
    print(len(ten), "icon x", len(CO), "cỡ ->", RA)


if __name__ == "__main__":
    main()
