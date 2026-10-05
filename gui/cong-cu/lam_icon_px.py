"""Icon pixel của GUI kiểu bản cũ (commit ed8b846) nhưng gấp đôi số pixel: cùng cỡ trên màn, nét và rõ hơn.

Bản cũ: icon 12, 20, 32 px phóng x2 trong game. Bản này: 24, 40, 64 px hiện x1, nên mỗi icon có gấp đôi số pixel.
Cách làm giống `xu_ly_icon` bản cũ (cùng sheet AI, cùng `pixelize`), chỉ khác lưới gấp đôi và một bước dọn hạt:
1. Tách icon từ sheet AI (`gui/nguon/sheet-icon.webp`, `sheet-icon-2.webp`, 4 cột x 3 hàng; `sheet-bieu-cam.webp`, 3 cột x 2 hàng;
   `sheet-ky-vat.webp`, 4 cột x 2 hàng) và icon lẻ (`LE`: `icon-tui.webp`, `icon-viec.webp`, `icon-moi-dau.webp`; nền trong suốt).
2. `pixelize` (cong-cu-chung/xu_ly_sprite.py): thu BOX về lưới sao cho cạnh dài của hình bằng cỡ - 2,
   ép về bảng màu chung `cong-cu-chung/bang-mau-chung.npy` (có hồng, xanh dương; bỏ 3 màu gần đen tuyền có độ sáng
   dưới TOI_NHAT để không đen tuyền, ô tối rơi về nâu than), alpha cứng,
3. Dọn hạt: ô bên trong khác màu cả 4 ô kề và gần màu (tổng sai khác RGB tối đa 60) với màu nhiều nhất trong
   8 ô kề thì lấy màu đó; giữ chấm tương phản cao (mắt, điểm sáng, dấu x).
4. Đặt giữa ô vuông cỡ x cỡ, nền trong suốt.

Ra: gui/anh/icon-px/<tên>-24.png, -40.png, -64.png (34 tên từ ảnh AI, 5 icon đồ uống vẽ
bằng code `DO_UONG`, 3 icon nhà riêng vẽ bằng code `VE_NHA`, 5 icon trời đổi vẽ bằng code `VE_TROI`, cộng icon phái sinh `PHAI_SINH`) và gui/xem/xem-icon-px.png (mỗi icon:
bản cũ 20 px phóng x2, bản mới 40 px x1, icon mịn webp thu về 40 px nếu có; cùng cỡ trên màn).
Icon đồ uống (quán nước chú Bảy, vat-pham/du-lieu.json `doUong`): vẽ mịn bằng code ở 400 px (ly viền nâu than, nước 3 tông sáng
trái tối phải, đá, ống hút, đồ trang trí theo món, màu lấy sẵn trong bảng màu chung) rồi đi đúng các bước 2-4 như ảnh AI.
Icon nhà riêng (game/nha-gui.js): `nha` (nhà lá mái rơm, cửa gỗ, cửa sổ), `trang-tri` (bình sứ cắm sen), `tv` (tivi khung gỗ có
râu ăng-ten); vẽ mịn ở 400 px cùng cách như đồ uống (viền nâu than, mỗi mảng 3 tông sáng phía trên) rồi đi các bước 2-4.
Icon trời đổi (game/troi-doi.js, chip trên trái): `troi-sam` (mây chàm), `troi-mua` (mây xám, hạt mưa chéo), `troi-xoay` (mặt nước
xoáy ngọc, nhánh trắng), `troi-suong` (ba dải sương ngà), `troi-giong` (mây chàm, sét vàng); vẽ mịn 400 px cùng cách icon nhà.
Icon phái sinh vẽ thêm bằng code lên icon đã có, đúng lưới của icon gốc: `noi-nhanh` (nút câu nói nhanh khi chơi chung) là
bóng chat có ba chấm nâu than ở giữa.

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
# icon lẻ vẽ thêm cùng kiểu (một hình mỗi ảnh, AI vẽ với sheet-icon-2 làm ảnh tham chiếu): túi (nút Túi điện thoại), việc
# (nhiệm vụ ngày, chuỗi người mới), mồi dâu (Cô Hoa ở Đồi Thông Thác Bạc); xe (nút lên xuống xe, màn xe) là xe máy nhìn ngang
# chép từ ảnh xe mềm cũ trước khi xe chuyển sang pixel B
LE = {"tui": "icon-tui.webp", "viec": "icon-viec.webp", "moi-dau": "icon-moi-dau.webp", "xe": "icon-xe-may.webp"}
# 6 biểu cảm khi chơi nhiều người (choi-chung/du-lieu.json `bieuCam`), một sheet AI 3 cột x 2 hàng; ô vẫy tay ghép từ một
# ảnh AI riêng (bàn tay) vì ảnh đầu tiên vẽ người bị cắt ngang thân
BIEU_CAM = {"sheet-bieu-cam.webp": ["bc-vay-tay", "bc-cuoi", "bc-tim", "bc-wow", "bc-buon", "bc-khoe-ca"]}
# 7 kỷ vật của sinh vật khe nứt (vat-pham/du-lieu.json `vatLieu`, tên icon = id), một sheet AI 4 cột x 2 hàng (ô cuối trống),
# AI vẽ với sheet-icon-2 làm ảnh tham chiếu, nền trắng đã xoá thành alpha
KY_VAT = {"sheet-ky-vat.webp": ["num-ti-ha-ba", "manh-mai-da", "hat-gao-than", "vay-bong-vang", "vay-rong-chep", "bot-thac-bac", "rau-thuong-luong"]}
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
    for sheet, ten in KY_VAT.items():
        for t, s in zip(ten, extract_sprites(Image.open(NGUON / sheet), cols=4, rows=2)):
            ra[t] = s
    # icon lẻ: giữ mảng liền lớn nhất
    for t, f in ((t, NGUON / f) for t, f in LE.items()):
        a = np.array(Image.open(f).convert("RGBA"))
        lab, n = ndimage.label(a[..., 3] > 40)
        k = np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))) + 1
        ys, xs = np.where(lab == k)
        c = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
        c[..., 3] = np.where(lab[ys.min():ys.max() + 1, xs.min():xs.max() + 1] == k, c[..., 3], 0)
        ra[t] = Image.fromarray(c)
    for t, ve in {**VE_NHA, **VE_TROI}.items():
        s = ve()
        ra[t] = s.crop(s.getbbox())
    for t in DO_UONG:
        s = ve_do_uong(t)
        ra[f"uong-{t}"] = s.crop(s.getbbox())
    return ra


# Đồ uống: thông số từng ly (màu nước 3 tông sáng, vừa, tối lấy trong bảng màu chung; mức nước; đá; ống hút; trang trí)
DO_UONG = {
    "ca-phe-sua-da": dict(mau=[(197, 128, 61), (154, 92, 68), (120, 71, 38)], muc=118, da=True, ong=(197, 35, 46), day=(104, 51, 33)),
    "tra-da": dict(mau=[(250, 162, 53), (234, 140, 15), (205, 107, 18)], muc=104, da=True, gan=True, rong=(250, 196)),
    "nuoc-mia": dict(mau=[(239, 209, 155), (211, 184, 146), (178, 165, 110)], muc=112, da=True, mia=True, tac=True),
    "sinh-to-bo": dict(mau=[(173, 172, 32), (152, 147, 38), (127, 128, 61)], muc=96, ong=(255, 128, 190), kem=True, rong=(244, 200), cao=(110, 372)),
    "rau-ma": dict(mau=[(86, 154, 90), (54, 105, 75), (30, 89, 62)], muc=112, da=True, la=True),
}
KINH = (140, 236, 250)  # thân ly và đá: xanh trong
SANG = (252, 248, 232)  # vệt sáng, sữa đặc


def ve_do_uong(loai: str) -> Image.Image:
    """Ly nước vẽ mịn 400 x 420 (ảnh nguồn như ảnh AI): thân ly hình thang viền nâu than, nước 3 tông, đá, ống hút, trang trí."""
    D = DO_UONG[loai]
    v = (*VIEN, 255)
    im = Image.new("RGBA", (400, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tren, duoi = D.get("cao", (70, 372))
    wt, wb = D.get("rong", (236, 178))
    p = [(200 - wt / 2, tren), (200 + wt / 2, tren), (200 + wb / 2, duoi), (200 - wb / 2, duoi)]
    lw = 16

    def que(x0, y0, x1, y1, mau, w=14):
        d.line([(x0, y0), (x1, y1)], fill=v, width=w + 16)
        d.line([(x0, y0), (x1, y1)], fill=(*mau, 255), width=w)

    if D.get("mia"):  # khúc mía cắm vào ly (vẽ trước để thân ly đè lên phần trong)
        que(232, D["muc"] + 40, 300, 0, (173, 172, 32), 26)
        for t in (0.35, 0.65):
            x, y = 232 + 68 * t, D["muc"] + 40 - (D["muc"] + 40) * t
            d.line([(x - 18, y + 4), (x + 18, y - 4)], fill=v, width=8)
    d.polygon(p, fill=v)
    trong = [(p[0][0] + lw, p[0][1] + lw * 0.6), (p[1][0] - lw, p[1][1] + lw * 0.6),
             (p[2][0] - lw * 0.8, p[2][1] - lw * 1.6), (p[3][0] + lw * 0.8, p[3][1] - lw * 1.6)]
    d.polygon(trong, fill=(*KINH, 255))

    def x_o(y, ben):
        t = (y - trong[0][1]) / (trong[3][1] - trong[0][1])
        return trong[0][0] + (trong[3][0] - trong[0][0]) * t if ben < 0 else trong[1][0] + (trong[2][0] - trong[1][0]) * t

    y0, y1 = D["muc"], trong[3][1]
    m0, m1, m2 = [(*c, 255) for c in D["mau"]]
    d.polygon([(x_o(y0, -1), y0), (x_o(y0, 1), y0), (x_o(y1, 1), y1), (x_o(y1, -1), y1)], fill=m1)
    d.polygon([(x_o(y0, -1), y0), (x_o(y0, -1) + 34, y0), (x_o(y1, -1) + 34, y1), (x_o(y1, -1), y1)], fill=m0)
    d.polygon([(x_o(y0, 1) - 34, y0), (x_o(y0, 1), y0), (x_o(y1, 1), y1), (x_o(y1, 1) - 34, y1)], fill=m2)
    if D.get("day"):  # cà phê lắng đáy
        yd = y1 - 70
        d.polygon([(x_o(yd, -1), yd), (x_o(yd, 1), yd), (x_o(y1, 1), y1), (x_o(y1, -1), y1)], fill=(*D["day"], 255))
    d.line([(x_o(y0, -1), y0 + 4), (x_o(y0, 1), y0 + 4)], fill=m0, width=12)
    if D.get("kem"):  # sữa đặc rưới trên mặt sinh tố
        d.ellipse([140, y0 - 34, 262, y0 + 26], fill=v)
        d.ellipse([150, y0 - 26, 252, y0 + 16], fill=(*SANG, 255))
        d.arc([176, y0 - 16, 228, y0 + 8], 200, 520, fill=(211, 184, 146, 255), width=8)
    if D.get("da"):
        for x, y, s in [(144, y0 + 10, 54), (206, y0 + 20, 56), (160, y0 + 70, 46)]:
            d.rectangle([x, y, x + s, y + s], fill=v)
            d.rectangle([x + 8, y + 8, x + s - 8, y + s - 8], fill=(*KINH, 255))
            d.rectangle([x + 14, y + 14, x + s * 0.5, y + s * 0.42], fill=(*SANG, 255))
    if D.get("gan"):  # ly nhựa trà đá có gân
        for gx in (0.3, 0.5, 0.7):
            xa = trong[0][0] + (trong[1][0] - trong[0][0]) * gx
            xb = trong[3][0] + (trong[2][0] - trong[3][0]) * gx
            d.line([(xa, trong[0][1] + 8), (xb, trong[3][1] - 8)], fill=m2, width=6)
    if D.get("ong"):
        que(236, y0 + 70, 290, 2, D["ong"])
    if D.get("tac"):  # lát tắc trên miệng ly nước mía
        d.ellipse([92, tren - 46, 172, tren + 34], fill=v)
        d.ellipse([102, tren - 36, 162, tren + 24], fill=(250, 162, 53, 255))
        d.ellipse([116, tren - 22, 148, tren + 10], fill=(255, 214, 64, 255))
    if D.get("la"):  # nhánh rau má ba lá tròn
        las = [(250, tren - 30, 34), (296, tren - 6, 30), (226, tren + 4, 26)]
        for x, y, r in las:
            d.ellipse([x - r - 8, y - r - 8, x + r + 8, y + r + 8], fill=v)
        for x, y, r in las:
            d.ellipse([x - r, y - r, x + r, y + r], fill=(86, 154, 90, 255))
            d.ellipse([x - r * 0.6, y - r * 0.7, x, y - r * 0.1], fill=(173, 172, 32, 255))
    d.line([(p[0][0] + 6, tren + 8), (p[1][0] - 6, tren + 8)], fill=(*SANG, 255), width=8)
    d.line([(trong[0][0] + 16, trong[0][1] + 26), (trong[3][0] + 12, trong[3][1] - 26)], fill=(*SANG, 255), width=10)
    return im


# ---------- icon nhà riêng: vẽ mịn 400 x 400, viền nâu than, mảng 3 tông (sáng trên/trái, tối dưới/phải) ----------
def _ve_nen() -> tuple[Image.Image, ImageDraw.ImageDraw, tuple]:
    im = Image.new("RGBA", (400, 400), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im), (*VIEN, 255)


def ve_nha() -> Image.Image:
    """Nhà lá: mái rơm vàng, vách tre, cửa gỗ, cửa sổ trời xanh."""
    im, d, v = _ve_nen()
    ram = [(248, 214, 120, 255), (240, 190, 89, 255), (205, 150, 60, 255)]
    vach = [(239, 209, 155, 255), (211, 184, 146, 255), (178, 140, 96, 255)]
    go = [(197, 128, 61, 255), (166, 110, 60, 255), (120, 71, 38, 255)]
    d.rectangle([78, 170, 322, 360], fill=v)  # vách
    d.rectangle([94, 182, 306, 346], fill=vach[1])
    d.rectangle([94, 182, 306, 214], fill=vach[0])
    d.rectangle([272, 182, 306, 346], fill=vach[2])
    for x in (140, 186, 232):  # nẹp tre dọc
        d.line([(x, 214), (x, 346)], fill=vach[2], width=6)
    d.rectangle([160, 240, 236, 360], fill=v)  # cửa gỗ
    d.rectangle([174, 254, 222, 346], fill=go[1])
    d.rectangle([174, 254, 188, 346], fill=go[0])
    d.rectangle([208, 254, 222, 346], fill=go[2])
    d.rectangle([248, 226, 304, 280], fill=v)  # cửa sổ
    d.rectangle([260, 238, 292, 268], fill=(60, 187, 240, 255))
    d.line([(276, 238), (276, 268)], fill=v, width=8)
    d.polygon([(24, 196), (200, 40), (376, 196)], fill=v)  # mái rơm
    d.polygon([(54, 182), (200, 64), (346, 182)], fill=ram[1])
    d.polygon([(54, 182), (200, 64), (210, 92), (92, 182)], fill=ram[0])
    d.polygon([(54, 182), (346, 182), (334, 170), (66, 170)], fill=ram[2])
    for x0 in (120, 170, 230, 280):  # vệt rơm
        d.line([(x0, 150), (x0 + 18, 176)], fill=ram[2], width=8)
    d.rectangle([186, 30, 214, 64], fill=v)  # chóp mái
    return im


def ve_trang_tri() -> Image.Image:
    """Bình sứ trắng hoa văn xanh cắm hai bông sen hồng và lá sen."""
    im, d, v = _ve_nen()
    la = [(140, 214, 90, 255), (119, 201, 71, 255), (63, 140, 60, 255)]
    hong = [(255, 190, 220, 255), (255, 128, 190, 255), (217, 73, 120, 255)]
    su = [(252, 248, 232, 255), (230, 228, 220, 255), (190, 196, 214, 255)]
    d.line([(200, 210), (150, 90)], fill=v, width=26)  # cuống
    d.line([(200, 210), (262, 100)], fill=v, width=26)
    d.line([(200, 210), (150, 90)], fill=la[2], width=10)
    d.line([(200, 210), (262, 100)], fill=la[2], width=10)
    d.ellipse([40, 120, 170, 190], fill=v)  # lá sen
    d.ellipse([54, 132, 158, 180], fill=la[1])
    d.ellipse([60, 134, 120, 160], fill=la[0])
    for cx, cy in ((150, 82), (262, 92)):  # bông sen
        d.polygon([(cx - 52, cy + 10), (cx, cy - 66), (cx + 52, cy + 10), (cx, cy + 42)], fill=v)
        d.polygon([(cx - 36, cy + 6), (cx, cy - 46), (cx + 36, cy + 6), (cx, cy + 28)], fill=hong[1])
        d.polygon([(cx - 36, cy + 6), (cx, cy - 46), (cx, cy + 28)], fill=hong[0])
        d.polygon([(cx, cy - 46), (cx + 36, cy + 6), (cx, cy + 28)], fill=hong[2])
    d.rectangle([160, 196, 240, 236], fill=v)  # cổ bình
    d.ellipse([96, 218, 304, 384], fill=v)  # thân bình
    d.rectangle([174, 204, 226, 240], fill=su[1])
    d.ellipse([112, 232, 288, 368], fill=su[1])
    d.ellipse([124, 240, 220, 330], fill=su[0])
    d.chord([112, 232, 288, 368], 20, 160, fill=su[2])
    d.rectangle([112, 286, 288, 306], fill=(60, 120, 200, 255))  # dải hoa văn xanh
    for x in (134, 176, 218, 260):
        d.rectangle([x, 280, x + 12, 312], fill=(60, 120, 200, 255))
    return im


def ve_tv() -> Image.Image:
    """Tivi khung gỗ, màn xanh có vệt sáng, hai núm vàng, râu ăng-ten."""
    im, d, v = _ve_nen()
    go = [(197, 128, 61, 255), (166, 110, 60, 255), (120, 71, 38, 255)]
    man = [(178, 230, 250, 255), (60, 187, 240, 255), (40, 120, 200, 255)]
    d.line([(200, 92), (126, 18)], fill=v, width=18)  # râu
    d.line([(200, 92), (286, 22)], fill=v, width=18)
    d.line([(200, 92), (126, 18)], fill=(214, 176, 122, 255), width=6)
    d.line([(200, 92), (286, 22)], fill=(214, 176, 122, 255), width=6)
    d.ellipse([110, 4, 142, 36], fill=v)
    d.ellipse([270, 6, 302, 38], fill=v)
    d.rectangle([84, 330, 124, 370], fill=v)  # chân
    d.rectangle([276, 330, 316, 370], fill=v)
    d.rounded_rectangle([36, 84, 364, 346], radius=34, fill=v)  # vỏ gỗ
    d.rounded_rectangle([52, 100, 348, 330], radius=24, fill=go[1])
    d.rounded_rectangle([52, 100, 348, 140], radius=24, fill=go[0])
    d.rectangle([52, 296, 348, 312], fill=go[2])
    d.rounded_rectangle([72, 120, 270, 306], radius=22, fill=v)  # màn
    d.rounded_rectangle([86, 134, 256, 292], radius=14, fill=man[1])
    d.polygon([(86, 220), (86, 134), (190, 134)], fill=man[0])
    d.rectangle([86, 264, 256, 292], fill=man[2])
    d.line([(110, 190), (150, 150)], fill=(252, 248, 232, 255), width=12)  # vệt sáng
    for cy in (162, 230):  # núm
        d.ellipse([280, cy - 26, 332, cy + 26], fill=v)
        d.ellipse([292, cy - 14, 320, cy + 14], fill=(240, 194, 84, 255))
    return im


def ve_thong_tin() -> Image.Image:
    """Nút Thông tin HUD điện thoại: tròn xanh nước viền nâu than, chữ i trắng lụa, sáng phía trên trái."""
    im, d, v = _ve_nen()
    xanh = [(126, 214, 246, 255), (60, 187, 240, 255), (40, 120, 200, 255)]
    trang = (252, 248, 232, 255)
    d.ellipse([20, 20, 380, 380], fill=v)
    d.ellipse([46, 46, 354, 354], fill=xanh[2])
    d.ellipse([46, 46, 334, 334], fill=xanh[1])
    d.ellipse([86, 70, 230, 190], fill=xanh[0])
    d.ellipse([162, 78, 238, 154], fill=v)  # chấm chữ i
    d.ellipse([174, 90, 226, 142], fill=trang)
    d.rounded_rectangle([156, 168, 244, 318], radius=10, fill=v)  # thân chữ i
    d.rectangle([174, 186, 226, 300], fill=trang)
    d.rectangle([148, 176, 174, 206], fill=v)  # chân mũ trái
    d.rectangle([150, 286, 252, 322], fill=v)  # đế
    d.rectangle([166, 294, 236, 310], fill=trang)
    return im


VE_NHA = {"nha": ve_nha, "trang-tri": ve_trang_tri, "tv": ve_tv, "thong-tin": ve_thong_tin}


# ---------- icon trời đổi (game/troi-doi.js, chip cạnh chip con nước): vẽ mịn 400 x 400 cùng cách icon nhà ----------
MAY_SAM = [(150, 160, 196, 255), (104, 114, 158, 255), (64, 72, 116, 255)]
MAY_MUA = [(232, 238, 246, 255), (184, 196, 216, 255), (132, 148, 176, 255)]


def _may(im: Image.Image, v: tuple, mau: list, dx: float = 0, dy: float = 0, k: float = 1.0) -> None:
    """Đám mây ba cụm tròn trên đáy phẳng (k: tỉ lệ quanh tâm ảnh): viền nâu than, mép sáng trên trái, thân vừa, đáy tối."""
    cum = [(130, 170, 70), (210, 130, 92), (292, 180, 64)]
    day = [62, 170, 348, 250]
    f = lambda x, y: (200 + (x - 200) * k + dx, 200 + (y - 200) * k + dy)  # noqa: E731

    def hinh(them: float = 0, lx: float = 0, ly: float = 0) -> np.ndarray:
        m = Image.new("L", im.size, 0)
        d = ImageDraw.Draw(m)
        for x, y, r in cum:
            cx, cy = f(x, y)
            r = r * k + them
            d.ellipse([cx - r + lx, cy - r + ly, cx + r + lx, cy + r + ly], fill=255)
        (x0, y0), (x1, y1) = f(day[0], day[1]), f(day[2], day[3])
        d.rounded_rectangle([x0 - them + lx, y0 - them + ly, x1 + them + lx, y1 + them + ly], radius=40 * k + them, fill=255)
        return np.array(m)

    than = hinh()
    vua = np.minimum(hinh(0, 16 * k, 26 * k), than)
    (x0, _), (x1, y1) = f(day[0], 0), f(day[2], day[3])
    toi = np.zeros_like(than)
    toi[max(0, int(y1 - 30 * k)):, max(0, int(x0 - 20)):int(x1 + 20)] = 255
    toi = np.minimum(toi, than)
    for mau_, m in ((v, hinh(16)), (mau[0], than), (mau[1], vua), (mau[2], toi)):
        im.paste(mau_, (0, 0, *im.size), Image.fromarray(m))


def ve_troi_sam() -> Image.Image:
    """Mây sầm: đám mây chàm xám nặng, đáy tối."""
    im, _, v = _ve_nen()
    _may(im, v, MAY_SAM, dy=20, k=1.05)
    return im


def ve_troi_mua() -> Image.Image:
    """Mưa rào: mây xám nhạt, bốn hạt mưa xanh rơi chéo."""
    im, d, v = _ve_nen()
    for x, y in ((120, 286), (190, 312), (260, 286), (330, 312)):
        d.line([(x, y), (x - 26, y + 70)], fill=v, width=34)
        d.line([(x, y), (x - 26, y + 70)], fill=(60, 187, 240, 255), width=14)
    _may(im, v, MAY_MUA, dy=-10)
    return im


def ve_troi_xoay() -> Image.Image:
    """Nước xoáy: mặt nước elip, giữa xanh ngọc sâu, hai nhánh xoắn trắng."""
    im, d, v = _ve_nen()
    d.ellipse([20, 92, 380, 320], fill=v)
    d.ellipse([36, 108, 364, 304], fill=(60, 187, 240, 255))
    d.ellipse([86, 136, 314, 276], fill=(63, 205, 196, 255))
    d.ellipse([140, 168, 260, 244], fill=(34, 174, 176, 255))
    d.ellipse([178, 190, 222, 222], fill=(19, 138, 147, 255))
    trang = (252, 248, 232, 255)
    d.arc([60, 120, 340, 292], 200, 330, fill=trang, width=16)
    d.arc([60, 120, 340, 292], 20, 150, fill=trang, width=16)
    d.arc([118, 156, 282, 256], 250, 20, fill=trang, width=12)
    d.arc([118, 156, 282, 256], 70, 200, fill=trang, width=12)
    return im


def ve_troi_suong() -> Image.Image:
    """Sương: ba dải sương trắng ngà lệch nhau, viền nâu than."""
    im, d, v = _ve_nen()
    kem = [(252, 248, 232, 255), (226, 222, 210, 255)]
    for x0, x1, y in ((40, 300, 110), (100, 370, 196), (30, 280, 282)):
        d.rounded_rectangle([x0 - 16, y - 16, x1 + 16, y + 56], radius=40, fill=v)
        d.rounded_rectangle([x0, y, x1, y + 40], radius=24, fill=kem[1])
        d.rounded_rectangle([x0 + 14, y + 4, x1 - 40, y + 18], radius=8, fill=kem[0])
    return im


def ve_troi_giong() -> Image.Image:
    """Giông: mây sầm phía trên, tia sét vàng to đánh xuống (vẽ trước, mây đè lên chân sét)."""
    im, d, v = _ve_nen()
    set_ = [(222, 200), (140, 318), (200, 318), (150, 398), (296, 270), (232, 270), (272, 200)]
    d.line([*set_, set_[0]], fill=v, width=34, joint="curve")
    d.polygon(set_, fill=(240, 194, 84, 255))
    d.line([(222, 214), (170, 300)], fill=(252, 236, 150, 255), width=12)
    _may(im, v, MAY_SAM, dy=-58, k=0.86)
    return im


VE_TROI = {"troi-sam": ve_troi_sam, "troi-mua": ve_troi_mua, "troi-xoay": ve_troi_xoay, "troi-suong": ve_troi_suong, "troi-giong": ve_troi_giong}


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


def noi_nhanh(chat: Image.Image) -> Image.Image:
    """Bóng chat + ba chấm vuông màu viền, đặt giữa thân bóng (bỏ đuôi: chỉ các hàng ruột rộng ít nhất 60% hàng rộng nhất)."""
    a = np.array(chat)
    co = a.shape[0]
    ruot = (a[..., 3] > 0) & (a[..., :3].astype(int).sum(2) > 600)
    rong = ruot.sum(1)
    than = np.where(rong >= 0.6 * rong.max())[0]
    cy = (than.min() + than.max() + 1) / 2
    xs = np.where(ruot[than].any(0))[0]
    cx = (xs.min() + xs.max() + 1) / 2
    d = max(2, round(co / 12))
    x0, y0 = round(cx - 2.5 * d), round(cy - d / 2)
    for i in range(3):
        a[y0:y0 + d, x0 + 2 * d * i:x0 + 2 * d * i + d] = (*VIEN, 255)
    return Image.fromarray(a)


def noi_npc(chat: Image.Image) -> Image.Image:
    """Bóng nói ba chấm như noi-nhanh nhưng ruột vàng (nút Nói cạnh NPC): sáng nhất thành vàng, tông ruột kế tiếp thành vàng sẫm."""
    a = np.array(noi_nhanh(chat))
    bang = tai_bang_mau()
    gan = lambda c: tuple(int(v) for v in bang[np.abs(bang - np.array(c)).sum(1).argmin()])
    mau = Counter(tuple(int(v) for v in p[:3]) for p in a.reshape(-1, 4) if p[3] and int(p[:3].astype(int).sum()) > 600)
    doi = dict(zip(sorted(mau, key=sum, reverse=True)[:2], (gan((248, 194, 74)), gan((220, 160, 60)))))
    for c, m in doi.items():
        a[(a[..., :3] == c).all(2) & (a[..., 3] > 0), :3] = m
    return Image.fromarray(a)


PHAI_SINH = {"noi-nhanh": ("chat", noi_nhanh), "noi-npc": ("chat", noi_npc)}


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
    for t, (goc, ve) in PHAI_SINH.items():
        for co in CO:
            ve(Image.open(RA / f"{goc}-{co}.png").convert("RGBA")).save(RA / f"{t}-{co}.png")
    ten = sorted([*ten, *PHAI_SINH])
    XEM.mkdir(parents=True, exist_ok=True)
    bang_xem(ten).convert("RGB").save(XEM / "xem-icon-px.png")
    print(len(ten), "icon x", len(CO), "cỡ ->", RA)


if __name__ == "__main__":
    main()
