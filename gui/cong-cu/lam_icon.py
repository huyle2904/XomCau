"""Bộ icon mịn của GUI Xóm Câu: tách từ ảnh AI độ phân giải cao, không pixel hoá.

Vào (gui/nguon/), tấm sau ghi đè tên trùng của tấm trước (`TAM`):
- sheet-icon.webp, sheet-icon-2.webp: mỗi tấm 4 cột x 3 hàng icon trên nền trong suốt, nét kiểu khối (tên theo thứ tự đọc).
- sheet-icon-min.webp: 4 cột x 4 hàng, GPT Image 2 (2026-10-06) vẽ lại mịn, lấy hai tấm trên làm ảnh mẫu để giữ cùng kiểu
  (viền nâu than dày, 3 tông sáng trên trái, bảng màu ấm), cho các icon game dùng bản mịn (`ICON_MIN` của game/du-lieu.js).
  Nền trắng: bỏ bằng `bo_nen_trang`; nét đã mịn nên không qua bước 3 (`NEN_TRANG`).
- icon lẻ trên nền trong suốt (`ICON_LE`, vẽ bằng GPT Image 2 cùng kiểu với hai tấm đầu).
- `PHAI_SINH`: icon vẽ thêm bằng code lên icon mịn khác: `noi-npc` (nút Nói cạnh NPC, thay cần câu trên nút câu) là bóng
  chat ruột vàng, ba chấm nâu than, như bản pixel.

Mỗi icon:
1. Làm sạch alpha: bỏ hạt bụi alpha thấp, kéo phần thân (alpha nén webp 249 - 253) về đặc 255, mép giữ dải chuyển mịn.
2. Giữ các mảng liền (8 hướng) đủ lớn có tâm nằm trong ô của icon, bỏ hạt lẻ và phần lấn của icon bên cạnh.
3. Làm mượt mép: tranh nguồn vẽ kiểu khối nên viền ngoài và nét viền tối đi bậc thang; làm mờ rồi cắt lại mặt nạ
   bóng icon và mặt nạ nét tối (Gauss rồi dốc hẹp) để bậc thang thành đường cong, màu hai bên nét lấy từ tranh gốc.
4. Cắt sát theo alpha, đặt giữa hình vuông có lề, thu về CO x CO bằng Lanczos trên màu nhân alpha (không viền trắng,
   không viền đen quanh mép).
Ra: gui/anh/icon/<tên>.webp (CO x CO, đủ nét cho icon 52 px CSS ở DPR 3) và gui/xem/xem-icon.png (bảng xem nhanh).
Game dùng các icon mịn có tên trong `ICON_MIN` của game/du-lieu.js; icon còn lại trong game là icon pixel (lam_icon_px.py).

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
sys.path.insert(0, str(Path(__file__).resolve().parent))
from duong_dan import GUI  # noqa: E402
from lam_icon_px import DO_UONG, VE_NHA, VE_TROI, VIEN, ve_do_uong  # noqa: E402

NGUON = GUI / "nguon"
RA = GUI / "anh" / "icon"
XEM = GUI / "xem"
CO = 160  # cạnh icon xuất (px)
LE = 0.04  # lề trong suốt mỗi bên, tính theo cạnh
# tên file -> (số cột, số hàng, tên icon theo thứ tự đọc)
TAM = {
    "sheet-icon.webp": (4, 3, ["xu", "ngoc-trai", "loa-phuong", "gio-ca", "so-ca", "cho", "can-cau", "thung-da", "cai-dat", "chat", "moi-giun", "cup"]),
    "sheet-icon-2.webp": (4, 3, ["tu-do", "ban-do", "moi-cam", "moi-tep", "moi-banh-mi", "vay-ca", "day-cuoc", "phieu-giam-gia", "ho-so", "khoe", "sao", "thu"]),
    "sheet-icon-min.webp": (4, 4, ["gio-ca", "can-cau", "tu-do", "so-ca", "cho", "ban-do", "viec", "cai-dat",
                                   "thong-tin", "chat", "xe", "moi-giun", "moi-cam", "moi-tep", "moi-banh-mi", "moi-dau"]),
    "sheet-icon-min-2.webp": (4, 4, ["xu", "ngoc-trai", "loa-phuong", "sao",
                                     "bc-vay-tay", "bc-cuoi", "bc-tim", "bc-wow",
                                     "bc-buon", "bc-khoe-ca", "cup", "thung-da",
                                     "vay-ca", "day-cuoc", "khoe", "thu"]),
    "sheet-ky-vat.webp": (4, 2, ["num-ti-ha-ba", "manh-mai-da", "hat-gao-than", "vay-bong-vang", "vay-rong-chep", "bot-thac-bac", "rau-thuong-luong"]),
}
NEN_TRANG = {"sheet-icon-min.webp", "sheet-icon-min-2.webp"}
NGUONG_TRANG = 236  # kênh màu nhỏ nhất từ mức này trở lên là trắng (nền)
LO_TRONG = {"can-cau", "cho", "cai-dat", "xu", "cup", "thung-da", "day-cuoc"}  # icon có khe kín nhìn xuyên qua (trắng kín trong ô là nền), xem bo_nen_trang
LO_NHO = 120  # trắng kín nhỏ hơn (px nguồn) là vệt sáng của hình, không phải khe
ICON_LE = {"tui": "icon-tui.webp"}
ALPHA_BUI, ALPHA_DAC = 14, 236  # alpha dưới mức bụi thành 0, trên mức đặc thành 255, ở giữa kéo giãn tuyến tính
MANG_NHO = 120  # mảng liền nhỏ hơn (px ảnh nguồn) là hạt bụi
MUOT_SIGMA, MUOT_DOC = 4.0, 0.22  # làm mờ Gauss (px nguồn, khử bậc thang tranh cũ) và độ rộng dốc khi cắt lại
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


def noi_npc(f: np.ndarray) -> np.ndarray:
    """Bóng chat ruột vàng (đậm nhạt của ruột giữ nguyên, chuyển dần theo độ sáng nên mép nét viền không gợn) và ba chấm tròn
    nâu than giữa thân bóng (bỏ đuôi: chỉ các hàng ruột rộng ít nhất 60% hàng rộng nhất), như noi-npc của lam_icon_px.py."""
    f = f.copy()
    rgb, al = f[..., :3], f[..., 3]
    sang = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    ruot = (al > 0.5) & (sang > 0.6)
    rong = ruot.sum(1)
    than = np.nonzero(rong >= 0.6 * rong.max())[0]
    cy = (than.min() + than.max() + 1) / 2
    xs = np.nonzero(ruot[than].any(0))[0]
    cx = (xs.min() + xs.max() + 1) / 2
    vang_sam, vang_sang = np.array([220, 160, 60], np.float32) / 255, np.array([248, 194, 74], np.float32) / 255
    lo, hi = np.percentile(sang[ruot], 5), sang[ruot].max()
    t = np.clip((sang - lo) / max(hi - lo, 1e-3), 0, 1)[..., None] ** 0.5  # nghiêng về vàng sáng: ruột chủ yếu sáng như bản pixel
    w = np.clip((sang - 0.35) / 0.25, 0, 1)[..., None]
    rgb[:] = rgb * (1 - w) + (vang_sam + (vang_sang - vang_sam) * t) * w
    # ba chấm vẽ gấp 4 rồi thu BOX: mép chấm mịn
    d, k = (xs.max() - xs.min()) / 10.8, 4
    h, w_ = al.shape
    mat_na = Image.new("L", (w_ * k, h * k), 0)
    ve = ImageDraw.Draw(mat_na)
    for i in (-1, 0, 1):
        x, y, r = (cx + 2 * d * i) * k, cy * k, 0.6 * d * k
        ve.ellipse([x - r, y - r, x + r, y + r], fill=255)
    cham = np.asarray(mat_na.resize((w_, h), Image.Resampling.BOX), np.float32)[..., None] / 255
    rgb[:] = rgb * (1 - cham) + np.array(VIEN, np.float32) / 255 * cham
    return f


def noi_nhanh_min(f: np.ndarray) -> np.ndarray:
    """Bóng chat mịn giữ nguyên nền kem + ba chấm tròn nâu than ở giữa thân bóng."""
    f = f.copy()
    rgb, al = f[..., :3], f[..., 3]
    sang = rgb @ np.array([0.299, 0.587, 0.114], np.float32)
    ruot = (al > 0.5) & (sang > 0.6)
    rong = ruot.sum(1)
    than = np.nonzero(rong >= 0.6 * rong.max())[0]
    cy = (than.min() + than.max() + 1) / 2
    xs = np.nonzero(ruot[than].any(0))[0]
    cx = (xs.min() + xs.max() + 1) / 2
    d, k = (xs.max() - xs.min()) / 10.8, 4
    h, w_ = al.shape
    mat_na = Image.new("L", (w_ * k, h * k), 0)
    ve = ImageDraw.Draw(mat_na)
    for i in (-1, 0, 1):
        x, y, r = (cx + 2 * d * i) * k, cy * k, 0.6 * d * k
        ve.ellipse([x - r, y - r, x + r, y + r], fill=255)
    cham = np.asarray(mat_na.resize((w_, h), Image.Resampling.BOX), np.float32)[..., None] / 255
    rgb[:] = rgb * (1 - cham) + np.array(VIEN, np.float32) / 255 * cham
    return f


PHAI_SINH = {"noi-npc": ("chat", noi_npc), "noi-nhanh": ("chat", noi_nhanh_min)}


def bo_nen_trang(rgb: np.ndarray, lo: list[tuple[float, float, float, float]]) -> np.ndarray:
    """Tấm AI nền trắng -> RGBA uint8. Nền là vùng trắng liên thông với mép ảnh, cộng vùng trắng kín từ LO_NHO px có tâm nằm
    trong ô `lo` (khe nhìn xuyên qua hình: lỗ bánh răng, giữa cần và dây, khe quầy chợ); trắng kín khác là trắng của hình (chữ i,
    vệt sáng), giữ nguyên. Dải 2 px quanh ranh giới là pixel trộn giữa viền nâu than và nền trắng: alpha theo độ trắng, màu gỡ
    phần trắng đã trộn vào."""
    f = rgb.astype(np.float32)
    nho = f.min(2)
    nhan, so = ndimage.label(nho >= NGUONG_TRANG)
    mep = set(np.unique(np.concatenate([nhan[0], nhan[-1], nhan[:, 0], nhan[:, -1]])).tolist()) - {0}
    so_nhan = np.arange(1, so + 1)
    co = ndimage.sum_labels(np.ones_like(nho), nhan, so_nhan)
    tam = ndimage.center_of_mass(np.ones_like(nho), nhan, so_nhan)
    for i, s, (cy, cx) in zip(so_nhan, co, tam):
        if s >= LO_NHO and any(x0 <= cx < x1 and y0 <= cy < y1 for x0, y0, x1, y1 in lo):
            mep.add(int(i))
    nen = np.isin(nhan, list(mep))
    dai = ndimage.binary_dilation(nen, iterations=2) & ndimage.binary_dilation(~nen, iterations=2)
    al = np.where(nen, 0.0, 1.0).astype(np.float32)
    toi = min(VIEN)
    al[dai] = np.clip((255 - nho[dai]) / (255 - toi), 0, 1)
    mau = (f - (1 - al[..., None]) * 255) / np.maximum(al, 1e-3)[..., None]
    return np.dstack([np.clip(mau, 0, 255), al * 255]).round().astype(np.uint8)


def lam_icon() -> dict[str, Image.Image]:
    khung: dict[str, np.ndarray] = {}  # ảnh RGBA float 0..1 trước bước 4
    for tam, (cot, hang, ten) in TAM.items():
        anh = Image.open(NGUON / tam)
        w, h = anh.size

        def o_cua(i: int) -> tuple[float, float, float, float]:
            c, r = i % cot, i // cot
            return c * w / cot, r * h / hang, (c + 1) * w / cot, (r + 1) * h / hang

        if tam in NEN_TRANG:
            a = bo_nen_trang(np.asarray(anh.convert("RGB")), [o_cua(i) for i, t in enumerate(ten) if t in LO_TRONG])
        else:
            a = np.asarray(anh.convert("RGBA"))
        for i, t in enumerate(ten):
            s = lam_sach(a, o_cua(i))
            khung[t] = s if tam in NEN_TRANG else lam_muot(s)
    for t, f in ICON_LE.items():
        khung[t] = lam_muot(lam_sach(np.asarray(Image.open(NGUON / f).convert("RGBA"))))
    # Các icon vẽ vector 400x400 mịn (đồ uống, nhà riêng, thời tiết): thu trực tiếp sang icon mịn không qua pixel hoá
    for t in DO_UONG:
        khung[f"uong-{t}"] = np.asarray(ve_do_uong(t), np.float32) / 255.0
    for t, ve_fn in {**VE_NHA, **VE_TROI}.items():
        if t not in khung:
            khung[t] = np.asarray(ve_fn(), np.float32) / 255.0
    for t, (goc, ve) in PHAI_SINH.items():
        khung[t] = ve(khung[goc])
    ra = {t: dong_goi(f) for t, f in khung.items()}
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
