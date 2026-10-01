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
    return Image.fromarray(them_vien(out) if outline else out, "RGBA")


def them_vien(a: np.ndarray) -> np.ndarray:
    """Thêm viền 1 px màu OUTLINE quanh phần đặc (mảng RGBA alpha 0/255), ảnh nới 1 px mỗi bên."""
    pad = np.pad(a, ((1, 1), (1, 1), (0, 0)))
    m = pad[..., 3] == 255
    ring = ndimage.binary_dilation(m, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]]) & ~m
    pad[ring, :3] = OUTLINE
    pad[ring, 3] = 255
    return pad


def upscale(img: Image.Image, k: int) -> Image.Image:
    return img.resize((img.width * k, img.height * k), Image.Resampling.NEAREST)


def pack_atlas(sprites: dict[str, Image.Image], out_png: Path, out_json: Path, pad: int = 2,
               giu: dict[str, dict] | None = None) -> None:
    """Gom sprite vào 1 file atlas + JSON toạ độ (định dạng như TexturePacker 'hash'). `giu`: khung đã có (tên ->
    {"x", "y", "w", "h"}) giữ nguyên toạ độ; các sprite còn lại xếp kệ nối xuống dưới."""
    giu = giu or {}
    width = 256
    frames = {name: {"frame": dict(f)} for name, f in giu.items()}
    placed = [(name, sprites[name], f["x"], f["y"]) for name, f in giu.items()]
    x, y, row_h = 0, max((f["y"] + f["h"] + pad for f in giu.values()), default=0), 0
    for name, im in sorted(((n, im) for n, im in sprites.items() if n not in giu), key=lambda kv: -kv[1].height):
        if x + im.width + pad > width:
            x, y, row_h = 0, y + row_h + pad, 0
        placed.append((name, im, x, y))
        frames[name] = {"frame": {"x": x, "y": y, "w": im.width, "h": im.height}}
        x += im.width + pad
        row_h = max(row_h, im.height)
    atlas = Image.new("RGBA", (width, max(py + im.height for _, im, _, py in placed)), (0, 0, 0, 0))
    for name, im, px, py in placed:
        atlas.paste(im, (px, py))
    atlas.save(out_png)
    out_json.write_text(json.dumps({"frames": frames, "meta": {"image": out_png.name, "size": {"w": atlas.width, "h": atlas.height}}}, indent=1), encoding="utf-8")


# ---------- sinh vật: sheet AI -> x1, x4, bóng, atlas ----------

GOC = Path(__file__).resolve().parents[1]
RA = GOC / "03-asset-xu-ly"
MAU_BONG = (22, 38, 44, 235)  # bóng một màu #16262C cho mục chưa mở trong sổ cá, gallery

SHEET = {  # sheet trong 02-asset-goc: (số cột, số hàng); ô đếm từ trái sang phải, từ trên xuống
    "sheet-ca-rac.webp": (3, 4),
    "sheet-sinh-vat-1.webp": (2, 5),  # đợt 1: dùng ô 4, 5 (cá linh, cá tra); các ô còn lại bị thay bằng đợt 2, 3
    "sheet-sinh-vat-2.webp": (2, 4),  # đợt 2: sinh lại các con lệch phong cách; dùng ô 0, 2, 4, 7, bỏ ô 1, 3, 5, 6
    "sheet-sinh-vat-3.webp": (2, 2),  # đợt 3: cá lia thia, cá hô, nón lá thủng sinh lại lần nữa; ô 1 bỏ
    "sheet-sinh-vat-4.webp": (2, 2),  # đợt 4: bánh xe đạp sinh lại cho rõ nan ở cỡ 38 px; dùng ô 1, bỏ ô 0, 2; ô 3 trống
    # 20 con đợt sau: mỗi sheet 4 con, prompt đòi một nét nhận diện to để đọc được ở 34-62 px
    "sheet-sinh-vat-5.webp": (2, 2),  # nòng nọc (ô 0 bỏ, quá mảnh ở 36 px), ếch, ốc bươu vàng, cà cuống
    "sheet-sinh-vat-6.webp": (2, 2),  # rác: bịch trà đá, heo đất, cặp lồng, nón bảo hiểm
    "sheet-sinh-vat-7.webp": (2, 2),  # trắm cỏ, cá vàng mắt lồi, rùa tai đỏ, cá koi
    "sheet-sinh-vat-8.webp": (2, 2),  # chép hóa rồng, cá sấu hoa cà, thuồng luồng con, cá nóc
    "sheet-sinh-vat-9.webp": (2, 2),  # thòi lòi, ba khía, cá lăng, trái dừa
    "sheet-sinh-vat-10.webp": (2, 2),  # nòng nọc sinh lại cho tròn gọn; dùng ô 1, bỏ ô 0, 2; ô 3 trống
    # đợt 3: 10 loài có thật, vẽ đúng loài (dáng, màu, hoa văn, vây, râu), không phụ kiện
    "sheet-sinh-vat-11.webp": (2, 2),  # bảy màu, lìm kìm, mè vinh, diêu hồng
    "sheet-sinh-vat-12.webp": (2, 2),  # hường (ô 0 bỏ: vẽ thêm râu sai loài), ba ba, thát lát, chạch lấu (ô 2, 3 thân trơn)
    "sheet-sinh-vat-13.webp": (2, 1),  # bống tượng thân trơn, leo không râu; hoa văn, râu đặt tay trên x1 (SUA_X1)
    "sheet-sinh-vat-14.webp": (2, 1),  # ô 0 cá hường không râu, vây tách màu thân, mắt to; ô 1 bản cũ không dùng
}
SINH_VAT_MOI = {  # tên: (sheet, ô, rộng x1 px gồm viền 1 px mỗi bên); cá 42-72 px, rác 34-38 px
    # đợt 1: 3 map đầu, cỡ ở mục 2.4 của 06-thiet-ke/ke-hoach-3-map.md
    "ca-long-tong": ("sheet-sinh-vat-2.webp", 0, 42),
    "ca-lia-thia": ("sheet-sinh-vat-3.webp", 0, 48),
    "ca-sac-ran": ("sheet-sinh-vat-2.webp", 2, 48),
    "non-la-thung": ("sheet-sinh-vat-3.webp", 3, 34),
    "ca-linh": ("sheet-sinh-vat-1.webp", 4, 44),
    "ca-tra": ("sheet-sinh-vat-1.webp", 5, 60),
    "tom-cang-xanh": ("sheet-sinh-vat-2.webp", 4, 58),
    "ca-ho": ("sheet-sinh-vat-3.webp", 2, 62),
    "banh-xe-dap": ("sheet-sinh-vat-4.webp", 1, 38),
    "luc-binh": ("sheet-sinh-vat-2.webp", 7, 38),
    # đợt 2: 20 con ý tưởng mới (độ hiếm, map, hành vi, meme ở src/man-hinh/sinh-vat-moi.js)
    "nong-noc": ("sheet-sinh-vat-10.webp", 1, 36),
    "ech-ca-si": ("sheet-sinh-vat-5.webp", 1, 46),
    "oc-buou-vang": ("sheet-sinh-vat-5.webp", 2, 40),
    "ca-cuong": ("sheet-sinh-vat-5.webp", 3, 46),
    "bich-tra-da": ("sheet-sinh-vat-6.webp", 0, 34),
    "heo-dat": ("sheet-sinh-vat-6.webp", 1, 38),
    "cap-long": ("sheet-sinh-vat-6.webp", 2, 34),
    "non-bao-hiem": ("sheet-sinh-vat-6.webp", 3, 36),
    "ca-tram-co": ("sheet-sinh-vat-7.webp", 0, 58),
    "ca-vang-mat-loi": ("sheet-sinh-vat-7.webp", 1, 44),
    "rua-tai-do": ("sheet-sinh-vat-7.webp", 2, 50),
    "ca-koi": ("sheet-sinh-vat-7.webp", 3, 56),
    "ca-chep-hoa-rong": ("sheet-sinh-vat-8.webp", 0, 62),
    "ca-sau-hoa-ca": ("sheet-sinh-vat-8.webp", 1, 62),
    "thuong-luong-con": ("sheet-sinh-vat-8.webp", 2, 62),
    "ca-noc": ("sheet-sinh-vat-8.webp", 3, 42),
    "ca-thoi-loi": ("sheet-sinh-vat-9.webp", 0, 44),
    "ba-khia": ("sheet-sinh-vat-9.webp", 1, 42),
    "ca-lang": ("sheet-sinh-vat-9.webp", 2, 58),
    "trai-dua": ("sheet-sinh-vat-9.webp", 3, 36),
    # đợt 3: 10 loài có thật (dùng cả bảng màu nối thêm: hồng phấn, xanh dương, xanh ngọc); cá thân dài tới 72 px
    "ca-bay-mau": ("sheet-sinh-vat-11.webp", 0, 44),
    "ca-lim-kim": ("sheet-sinh-vat-11.webp", 1, 64),
    "ca-me-vinh": ("sheet-sinh-vat-11.webp", 2, 50),
    "ca-dieu-hong": ("sheet-sinh-vat-11.webp", 3, 52),
    "ca-huong": ("sheet-sinh-vat-14.webp", 0, 48),  # môi chu nới thêm 2 px: x1 rộng 50
    "ba-ba": ("sheet-sinh-vat-12.webp", 1, 60),
    "ca-that-lat": ("sheet-sinh-vat-12.webp", 2, 60),
    "ca-chach-lau": ("sheet-sinh-vat-12.webp", 3, 70),
    "ca-bong-tuong": ("sheet-sinh-vat-13.webp", 0, 60),
    "ca-leo": ("sheet-sinh-vat-13.webp", 1, 70),
}
MIN_FRAC_SHEET_MOI = 0.05  # sheet AI mới có vài vệt nhiễu nhỏ ngoài vật; mảng dưới 5% mảng lớn nhất bị bỏ
BANG_CU = 96  # số màu đầu của bảng màu chung: mọi sinh vật xuất trước khi nối thêm màu dùng đúng chừng đó (ảnh cũ y nguyên)
BANG_DOT3 = 104  # số màu `pixelize` dùng cho sheet đợt 3; màu nối sau đó chỉ để sửa tay (môi hồng đậm cá hường)
SHEET_BANG_DU = {"sheet-sinh-vat-11.webp", "sheet-sinh-vat-12.webp", "sheet-sinh-vat-13.webp", "sheet-sinh-vat-14.webp"}
NGUON_KEO_DOC = {"ca-lim-kim": 1.15}  # kéo ảnh nguồn theo chiều đứng trước khi thu: thân lìm kìm đầy hơn một chút


# ---------- sửa tay trên lưới x1 (hoa văn, râu, môi đặt từng ô) ----------

class LuoiX1:
    """Sửa tay một sinh vật trên lưới x1 trước khi kẻ viền: tô lại ô, thêm ô, nới khung; `sau_vien` là nét vẽ sau
    khi đã kẻ viền (râu mảnh 1 ô không có viền bao). Màu nào cũng về màu gần nhất của bảng màu chung."""

    def __init__(self, a: np.ndarray, bang: np.ndarray) -> None:
        self.a, self.bang, self.sau = a.copy(), bang, []

    @property
    def dac(self) -> np.ndarray:
        return self.a[..., 3] == 255

    @property
    def luoi(self) -> tuple[np.ndarray, np.ndarray]:
        return np.mgrid[0:self.a.shape[0], 0:self.a.shape[1]]

    def mau(self, rgb: tuple[int, int, int]) -> np.ndarray:
        return _nearest_palette(np.array([[rgb]], np.float32), self.bang)[0, 0]

    def to(self, m: np.ndarray, rgb: tuple[int, int, int]) -> None:
        self.a[m & self.dac, :3] = self.mau(rgb)

    def them(self, m: np.ndarray, rgb: tuple[int, int, int]) -> None:
        self.a[m, :3] = self.mau(rgb)
        self.a[m, 3] = 255

    def sau_vien(self, m: np.ndarray, rgb: tuple[int, int, int]) -> None:
        self.sau.append((m, self.mau(rgb)))

    def mo_rong(self, tren: int = 0, duoi: int = 0, trai: int = 0, phai: int = 0) -> None:
        """Nới khung (ô trong suốt) để thêm phần nhô ra như môi, râu."""
        self.a = np.pad(self.a, ((tren, duoi), (trai, phai), (0, 0)))
        self.sau = [(np.pad(m, ((tren, duoi), (trai, phai))), c) for m, c in self.sau]

    def bien_cot(self) -> tuple[np.ndarray, np.ndarray]:
        """Hàng đặc trên cùng và dưới cùng của từng cột (-1 nếu cột trống)."""
        d = self.dac
        co = d.any(0)
        tren = np.where(co, np.argmax(d, 0), -1)
        duoi = np.where(co, d.shape[0] - 1 - np.argmax(d[::-1], 0), -1)
        return tren, duoi

    def nen(self, m: np.ndarray) -> np.ndarray:
        """Màu trung vị của các ô đặc trong m."""
        return np.median(self.a[m & self.dac][:, :3].astype(np.float32), 0)

    def duong(self, diem: list[tuple[int, int]]) -> np.ndarray:
        """Nét 1 ô liền (8 hướng) qua các điểm (x, y)."""
        o = np.zeros(self.a.shape[:2], bool)
        for (x0, y0), (x1, y1) in zip(diem, diem[1:]):
            n = max(abs(x1 - x0), abs(y1 - y0)) + 1
            xs, ys = np.round(np.linspace(x0, x1, n)).astype(int), np.round(np.linspace(y0, y1, n)).astype(int)
            ok = (xs >= 0) & (xs < o.shape[1]) & (ys >= 0) & (ys < o.shape[0])
            o[ys[ok], xs[ok]] = True
        return o

    def to_bac(self, m: np.ndarray, tong: int | list[tuple[int, int, int]], sigma: float = 1.0,
               ti_le: tuple[float, ...] | None = None) -> None:
        """Tô lại các ô trong m thành vài bậc màu phẳng (tối -> sáng) theo độ sáng đã làm mượt, giữ khối sáng tối
        của ảnh gốc nhưng bỏ lốm đốm. `tong` là danh sách màu từ tối tới sáng, hoặc số bậc (màu mỗi bậc là màu
        trung vị của chính các ô thuộc bậc đó, giữ sắc gốc). `ti_le`: phần diện tích mỗi bậc (mặc định chia đều)."""
        m = m & self.dac
        sang = self.a[..., :3].astype(np.float32) @ np.array([0.3, 0.59, 0.11], np.float32)
        mm = m.astype(np.float32)
        muot = ndimage.gaussian_filter(sang * mm, sigma) / np.maximum(ndimage.gaussian_filter(mm, sigma), 1e-6)
        n = tong if isinstance(tong, int) else len(tong)
        moc = np.cumsum(ti_le)[:-1] / np.sum(ti_le) if ti_le else np.linspace(0, 1, n + 1)[1:-1]
        bac = np.digitize(muot, np.quantile(muot[m], moc))
        mau = [tuple(int(v) for v in self.nen(m & (bac == i))) for i in range(n)] if isinstance(tong, int) else tong
        for i, c in enumerate(mau):
            self.to(m & (bac == i), c)


def _toi(c: np.ndarray, k: float) -> tuple[int, int, int]:
    return tuple(int(v) for v in np.clip(np.asarray(c, np.float32) * k, 0, 255))


def _tim_mat(l: LuoiX1, tu: float, den: float) -> tuple[int, int]:
    """Ô tối nhất (con ngươi) trong phần lõi thân, cột từ tỉ lệ `tu` tới `den` của chiều rộng; gọi trước khi tô bậc."""
    _, xx = l.luoi
    w = l.a.shape[1]
    sang = l.a[..., :3].astype(np.float32) @ np.array([0.3, 0.59, 0.11], np.float32)
    m = ndimage.binary_erosion(l.dac) & (xx >= tu * w) & (xx <= den * w)
    y, x = np.unravel_index(np.argmin(np.where(m, sang, 1e9)), m.shape)
    return int(x), int(y)


def _ve_mat(l: LuoiX1, x: int, y: int, co: int = 2) -> None:
    """Mắt: con ngươi nâu đen co x co, góc trên phía trước là một ô sáng (co = 2); co = 1 chỉ một ô nâu đen."""
    m = np.zeros_like(l.dac)
    m[y:y + co, x:x + co] = True
    l.to(m, (63, 29, 16))
    if co > 1:
        m[:] = False
        m[y, x + co - 1] = True
        l.to(m, (253, 230, 154))


def _do_bong(l: LuoiX1, m: np.ndarray, tong: list[tuple[int, int, int]], moc: list[float]) -> None:
    """Đổ bóng theo chiều dọc trong từng cột của m: ô ở tỉ lệ độ cao dưới moc[0] lấy tong[0] (lưng), ... (bụng)."""
    m = m & l.dac
    yy, _ = l.luoi
    co = m.any(0)
    tren = np.where(co, np.argmax(m, 0), 0)
    duoi = np.where(co, m.shape[0] - 1 - np.argmax(m[::-1], 0), 0)
    t = (yy - tren) / np.maximum(duoi - tren + 1, 1)
    bac = np.digitize(t, moc)
    for i, c in enumerate(tong):
        l.to(m & (bac == i), c)


def _cach_xa(dom: np.ndarray, o: np.ndarray) -> bool:
    """Ô mới o không chạm (8 hướng) đốm nào đã có."""
    return not (ndimage.binary_dilation(dom, structure=np.ones((3, 3), bool)) & o).any()


def sua_ba_ba(l: LuoiX1) -> None:
    """Mai: phần đặc dày nhất (bỏ đầu, cổ, chân), tô phẳng một màu mai; mép mai mềm sáng hơn mai một tông. Đốm tối hơn
    mai rải tự nhiên: lưới thưa 4 ô xê dịch ngẫu nhiên 1 ô (hạt cố định nên xuất lại y nguyên), cỡ 1 ô hoặc 2 ô
    ngang, dọc lẫn nhau, càng ra mép càng thưa, không đốm nào chạm nhau. Đầu, cổ, chân tô phẳng 3 bậc, mắt một ô."""
    mx, my = _tim_mat(l, 0.82, 0.97)
    loi = ndimage.binary_erosion(l.dac, iterations=5)
    nhan, n = ndimage.label(loi)
    loi = nhan == 1 + int(np.argmax(ndimage.sum(loi, nhan, range(1, n + 1))))
    mai = ndimage.binary_dilation(loi, iterations=5) & l.dac
    mep = mai & ~ndimage.binary_erosion(mai, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    nen = l.nen(mai & ~mep)
    l.to(mai & ~mep, _toi(nen, 1.0))
    l.to(mep, _toi(nen, 1.25))
    trong = ndimage.binary_erosion(mai, iterations=2)
    xa = ndimage.distance_transform_edt(mai)
    rng = np.random.default_rng(3)
    dom = np.zeros_like(l.dac)
    ys, xs = np.nonzero(trong)
    for hang, gy in enumerate(range(ys.min(), ys.max() + 1, 4)):
        for gx in range(xs.min() + 2 * (hang % 2), xs.max() + 1, 4):
            x, y = gx + int(rng.integers(-1, 2)), gy + int(rng.integers(-1, 2))
            kieu = int(rng.integers(0, 3))
            if rng.random() > 0.2 + 0.8 * xa[y, x] / xa.max():
                continue
            o = np.zeros_like(l.dac)
            o[y, x] = True
            if kieu == 1:
                o[y, x + 1] = True
            elif kieu == 2:
                o[y + 1, x] = True
            if (o & ~trong).any() or not _cach_xa(dom, o):
                continue
            dom |= o
    l.to(dom, _toi(nen, 0.6))
    l.to_bac(l.dac & ~mai, 3, 0.8)
    _ve_mat(l, mx, my, 1)


def sua_chach_lau(l: LuoiX1) -> None:
    """Đuôi: cắt dáng đoạn đuôi (từ mút tới 18% chiều dài) để không cột nào cao hơn cột phía trước nó, mút vát tròn
    2 cột, nên đuôi thuôn nhỏ, tròn đầu, liền thân (bỏ khối phình). Nền vàng nâu phẳng 4 bậc; hoa văn lưới nâu đậm 1 ô
    liền mạch trên lưng và hông (bụng để sáng): nút lưới hình thoi cách 6 ô, mỗi nút xê dịch ngẫu nhiên 1 ô (hạt cố
    định) rồi nối nút bằng nét 1 ô nên ô lưới lệch nhẹ, bớt cứng. Vây lưng và vây hậu môn thấp: hàng ô trên cùng và
    dưới cùng của nửa sau thân (2 hàng khi thân cao từ 10 ô) màu vây có tia 1 ô cách 3 cột, nối vào đuôi (4 cột cuối
    cùng màu vây). Gai lưng nhỏ chỉ ở nửa trước, trước vây lưng; mắt đặt lại."""
    mx, my = _tim_mat(l, 0.8, 0.95)
    tren, duoi = l.bien_cot()
    h, w = l.dac.shape
    x0, xr = int(np.nonzero(tren >= 0)[0].min()), round(0.18 * w)
    for x in range(xr - 1, x0 - 1, -1):
        tren[x], duoi[x] = max(tren[x], tren[x + 1]), min(duoi[x], duoi[x + 1])
    for x, bot in ((x0, 2), (x0 + 1, 1)):
        tren[x], duoi[x] = tren[x] + (bot + 1) // 2, duoi[x] - bot // 2
    yy, xx = l.luoi
    l.a[(xx < xr) & ((yy < tren) | (yy > duoi)), 3] = 0
    l.a[~l.dac, :3] = 0
    l.to_bac(l.dac, [(193, 139, 76), (238, 171, 71), (250, 198, 86), (239, 209, 155)], 1.2)
    tren, duoi = l.bien_cot()
    than = np.zeros_like(l.dac)
    for x in range(int(0.12 * w), int(0.82 * w)):
        if tren[x] >= 0:
            than[tren[x]:tren[x] + max(1, round(0.62 * (duoi[x] - tren[x] + 1))), x] = True
    rng = np.random.default_rng(5)
    nut = {(a, b): (3 * a + int(rng.integers(-1, 2)), 3 * b + int(rng.integers(-1, 2)))
           for a in range(-1, w // 3 + 2) for b in range(-1, h // 3 + 2) if (a + b) % 2 == 0}
    luoi = np.zeros_like(l.dac)
    for (a, b), p in nut.items():
        for q in (nut.get((a + 1, b + 1)), nut.get((a + 1, b - 1))):
            if q:
                luoi |= l.duong([p, q])
    l.to(than & luoi, (104, 51, 33))
    xg = round(0.56 * w)  # đầu trước vây lưng, vây hậu môn
    vay = np.zeros_like(l.dac)
    for x in range(x0, xg + 1):
        if x < x0 + 4:
            vay[tren[x]:duoi[x] + 1, x] = True
            continue
        n = 2 if duoi[x] - tren[x] + 1 >= 10 and x < xg - 2 else 1
        vay[tren[x]:tren[x] + n, x] = vay[duoi[x] - n + 1:duoi[x] + 1, x] = True
    l.to(vay, (238, 171, 71))
    l.to(vay & (xx % 3 == 0) & (xx >= x0 + 4), (193, 139, 76))
    gai = np.zeros_like(l.dac)
    for x in range(xg + 2, int(0.82 * w), 3):
        if tren[x] > 0:
            gai[tren[x] - 1, x] = True
    l.them(gai, (104, 51, 33))
    _ve_mat(l, mx - 1, my - 1)


def sua_bong_tuong(l: LuoiX1) -> None:
    """Nền vàng nâu phẳng 4 bậc; 4 mảng yên ngựa nâu đậm rõ khối từ lưng xuống hông (giữa mảng sâu, hai mép nông như
    yên ngựa); mắt lồi trên đỉnh đầu; miệng rộng có vạch miệng chúi xuống."""
    l.to_bac(l.dac, [(153, 94, 28), (193, 139, 76), (238, 171, 71), (239, 209, 155)], 1.5, (0.3, 0.32, 0.26, 0.12))
    tren, duoi = l.bien_cot()
    w = l.a.shape[1]
    yen = np.zeros_like(l.dac)
    for giua, sau in ((0.2, (0.3, 0.42, 0.42, 0.3)), (0.36, (0.32, 0.46, 0.55, 0.55, 0.46, 0.32)),
                      (0.52, (0.32, 0.46, 0.55, 0.55, 0.46, 0.32)), (0.67, (0.3, 0.42, 0.42, 0.3))):
        x0 = round(giua * w) - len(sau) // 2
        for x, k in zip(range(x0, x0 + len(sau)), sau):
            if tren[x] >= 0:
                yen[tren[x]:tren[x] + max(2, round(k * (duoi[x] - tren[x] + 1))), x] = True
    l.to(yen, (104, 51, 33))
    xf = int(np.nonzero(tren >= 0)[0].max())
    xm = xf - 7  # mắt: khối 4x3 nhô 1 ô trên đỉnh đầu, con ngươi 2x2
    ym = int(tren[xm - 1:xm + 3].min()) - 1
    if ym < 0:
        l.mo_rong(tren=-ym)
        tren, duoi, ym = tren - ym, duoi - ym, 0
    mat = np.zeros_like(l.dac)
    mat[ym:ym + 3, xm - 1:xm + 3] = True
    mat[ym, xm - 1] = mat[ym, xm + 2] = False
    l.them(mat, (239, 209, 155))
    con = np.zeros_like(l.dac)
    con[ym + 1:ym + 3, xm:xm + 2] = True
    l.to(con, (63, 29, 16))
    ys = np.nonzero(l.dac[:, xf])[0]
    yk = int(ys[len(ys) // 2])
    l.to(l.duong([(xf, yk), (xf - 3, yk + 1), (xf - 7, yk + 2)]), (104, 51, 33))


def sua_leo(l: LuoiX1) -> None:
    """Thân xám hồng phẳng 5 bậc, mắt đặt lại; miệng rộng rõ. Râu dài 1 ô mọc từ khoé miệng, chạy ra sau sát dọc má
    (dốc nhẹ xuống, luôn trong thân, cách viền bụng ít nhất 1 ô) tới gốc vây ngực; hai râu cằm ngắn 3 ô dưới cằm."""
    l.to_bac(l.dac, 5, 0.8)
    tren, duoi = l.bien_cot()
    xf = int(np.nonzero(tren >= 0)[0].max())
    ym = int(tren[xf] + round(0.6 * (duoi[xf] - tren[xf])))
    xk = xf - 7  # khoé miệng
    _ve_mat(l, xf - 9, int(tren[xf - 9]) + 3)
    l.to(l.duong([(xf, ym), (xk, ym)]), (62, 40, 36))
    diem = [(xk - 1, ym + 1), (xk - 5, ym + 2), (xk - 10, ym + 3), (xk - 15, ym + 5)]
    diem = [(x, min(y, int(duoi[x]) - 2)) for x, y in diem]
    rau = (66, 52, 46)
    l.to(l.duong(diem), (92, 79, 61))  # sáng hơn vạch miệng để râu tách khỏi miệng
    l.mo_rong(duoi=max(0, int(duoi[xf - 5:xf].max()) + 5 - (l.a.shape[0] - 1)))
    for x in (xf - 2, xf - 4):
        l.sau_vien(l.duong([(x, duoi[x] + 2), (x, duoi[x] + 3), (x - 1, duoi[x] + 4)]), rau)


def _dom_cuom(l: LuoiX1, x: int, y_day: int, co: int) -> None:
    """Một đốm cườm: lõi nâu đen co x co, vòng trắng sáng 1 ô (bỏ 4 góc), đáy vòng ở hàng y_day."""
    n = co + 2
    y0 = y_day - n + 1
    vong = np.zeros_like(l.dac)
    vong[y0:y0 + n, x - 1:x - 1 + n] = True
    for gx, gy in ((x - 1, y0), (x + co, y0), (x - 1, y0 + n - 1), (x + co, y0 + n - 1)):
        vong[gy, gx] = False
    loi = np.zeros_like(l.dac)
    loi[y0 + 1:y0 + 1 + co, x:x + co] = True
    l.to(vong & ~loi, (246, 242, 232))
    l.to(loi, (44, 34, 32))


def sua_that_lat(l: LuoiX1) -> None:
    """Thân bạc 2 tông (lưng đậm), mắt đặt lại; nửa sau thân thon nhọn về đuôi (dáng ảnh gốc sinh lại). Vây hậu môn
    là dải vây nhạt hơn thân dọc mép bụng từ giữa thân tới đuôi (cao 2-4 ô, đầu dải vát), tia vây 1 ô cách 4 cột, liền
    vây đuôi nhỏ nhọn (4 cột cuối cùng màu vây). 5 đốm cườm đen viền trắng ở nửa sau thân, ngay trên dải vây, nhỏ dần
    về phía đuôi."""
    mx, my = _tim_mat(l, 0.82, 0.97)
    tren, duoi = l.bien_cot()
    _, xx = l.luoi
    w = l.a.shape[1]
    xd = int(np.nonzero(tren >= 0)[0].min())  # mút đuôi
    xg = round(0.56 * w)  # đầu trước dải vây hậu môn
    vay = np.zeros_like(l.dac)
    dinh_vay = {}
    for x in range(xd, xg + 1):
        cao = int(duoi[x] - tren[x] + 1)
        hv = cao if x < xd + 4 else int(np.clip(round(0.3 * cao), 2, 4))
        hv = min(hv, max(1, xg + 1 - x))  # vát đầu trước dải
        vay[duoi[x] - hv + 1:duoi[x] + 1, x] = True
        dinh_vay[x] = int(duoi[x] - hv + 1)
    _do_bong(l, l.dac & ~vay, [(128, 134, 117), (174, 165, 154)], [0.38])
    l.to(vay, (211, 208, 204))
    l.to(vay & (xx % 4 == 0) & (xx >= xd + 4), (174, 165, 154))
    _ve_mat(l, mx, my - 1)
    for gx, co in ((0.5, 2), (0.41, 2), (0.32, 2), (0.24, 1), (0.17, 1)):
        x = round(gx * w)
        _dom_cuom(l, x, min(dinh_vay[c] for c in range(x - 1, x + co + 1)) - 1, co)


def sua_huong(l: LuoiX1) -> None:
    """Vây (vây lưng, vây hậu môn dài, vây đuôi, vây ngực) tách theo màu ảnh gốc: vây hồng cam đậm (R - G đã làm mượt
    từ 72 trở lên, trước vùng đầu), phần còn lại là thân. Thân đổ bóng 3 tông: lưng hồng, giữa hồng nhạt, bụng kem.
    Vây hồng đậm hơn thân, tia vây 1 ô đậm hơn nữa (tia dọc cách 3 cột; vây đuôi tia ngang cách 3 hàng). Mắt to: vòng
    vàng 4x4 bỏ góc, con ngươi 2x2 có điểm sáng. Môi dày chu ra 2 ô trước mõm, 3 ô cao, hồng đậm (màu nối thêm cuối
    bảng)."""
    mx, my = _tim_mat(l, 0.7, 0.92)
    yy, xx = l.luoi
    w = l.a.shape[1]
    do = l.a[..., 0].astype(np.float32) - l.a[..., 1].astype(np.float32)
    mm = l.dac.astype(np.float32)
    do = ndimage.gaussian_filter(do * mm, 0.7) / np.maximum(ndimage.gaussian_filter(mm, 0.7), 1e-6)
    vay = l.dac & (do >= 72) & (xx < 0.72 * w)
    nhan, n = ndimage.label(vay)
    vay = np.isin(nhan, [i + 1 for i, s in enumerate(ndimage.sum(vay, nhan, range(1, n + 1))) if s >= 4])
    vay = ndimage.binary_closing(vay, structure=np.ones((3, 3), bool)) & l.dac
    than = l.dac & ~vay
    nhan, n = ndimage.label(than)
    than = np.isin(nhan, [i + 1 for i, s in enumerate(ndimage.sum(than, nhan, range(1, n + 1))) if s >= 6])
    vay = l.dac & ~than
    tren, duoi = l.bien_cot()
    cao = np.where(tren >= 0, duoi - tren + 1, 999)
    xt = 2 + int(np.argmin(cao[2:round(0.3 * w)]))  # gốc đuôi: cột thấp nhất (cuống đuôi)
    _do_bong(l, than, [(247, 149, 151), (252, 188, 179), (253, 228, 194)], [0.3, 0.78])
    l.to(vay, (212, 106, 126))
    l.to(vay & (((xx % 3 == 0) & (xx > xt)) | ((yy % 3 == 0) & (xx <= xt))), (180, 70, 100))
    vong = np.zeros_like(l.dac)
    vong[my - 2:my + 2, mx - 2:mx + 2] = True
    for gx, gy in ((mx - 2, my - 2), (mx + 1, my - 2), (mx - 2, my + 1), (mx + 1, my + 1)):
        vong[gy, gx] = False
    l.to(vong, (238, 171, 71))
    _ve_mat(l, mx - 1, my - 1)
    l.mo_rong(phai=2)
    tren, duoi = l.bien_cot()
    xf = int(np.nonzero(tren >= 0)[0].max())
    ys = np.nonzero(l.dac[:, xf])[0]
    ym = int(ys[len(ys) // 2])
    moi = np.zeros_like(l.dac)
    moi[ym - 1:ym + 2, xf - 1:xf + 3] = True
    moi[ym - 1, xf + 2] = moi[ym + 1, xf + 2] = False
    l.them(moi, (180, 70, 100))
    l.to(l.duong([(xf, ym), (xf + 2, ym)]), (148, 70, 64))


def sua_lim_kim(l: LuoiX1) -> None:
    """Thân phẳng 5 bậc (bỏ lốm đốm xanh rêu), mắt đặt lại; mỏ kim hàm dưới, vây lưng lùi sau giữ nguyên dáng."""
    mx, my = _tim_mat(l, 0.55, 0.8)
    l.to_bac(l.dac, 5, 0.8)
    _ve_mat(l, mx, my - 1)


SUA_X1 = {  # sinh vật cần đặt tay hoa văn, râu, môi trên lưới x1
    "ba-ba": sua_ba_ba,
    "ca-chach-lau": sua_chach_lau,
    "ca-bong-tuong": sua_bong_tuong,
    "ca-leo": sua_leo,
    "ca-that-lat": sua_that_lat,
    "ca-huong": sua_huong,
    "ca-lim-kim": sua_lim_kim,
}


def tach_sheet(ten_sheet: str) -> list[Image.Image]:
    """Tách mọi ô của một sheet sinh vật (đúng `extract_sprites`); sheet cũ giữ ngưỡng gốc."""
    cot, hang = SHEET[ten_sheet]
    min_frac = 0.02 if ten_sheet == "sheet-ca-rac.webp" else MIN_FRAC_SHEET_MOI
    return extract_sprites(Image.open(GOC / "02-asset-goc" / ten_sheet), cot, hang, min_frac)


def bong_mot_mau(x1: Image.Image) -> Image.Image:
    a = np.zeros((x1.height, x1.width, 4), np.uint8)
    a[np.array(x1)[..., 3] > 0] = MAU_BONG
    return Image.fromarray(a, "RGBA")


def xuat_sinh_vat(ten_xuat: list[str] | None = None) -> dict[str, Image.Image]:
    """Mỗi sinh vật: `pixelize` về (rộng - 2) px với bảng màu chung (viền 1 px thêm hai bên thành đúng `rộng`),
    x1 = bản đó, x4 = `upscale` NEAREST, bong = bóng một màu. Sinh vật từ sheet trong SHEET_BANG_DU dùng cả bảng màu,
    các con trước đó dùng BANG_CU màu đầu như lúc xuất. Con có trong SUA_X1 được sửa tay trên lưới trước khi kẻ viền
    (có thể nới khung nên rộng hơn `rộng`). Chỉ ghi các con trong SINH_VAT_MOI; 19 file cũ (cá, rác, cần câu) xuất
    từ sheet-ca-rac.webp và sheet-can-cau.webp bằng cùng các bước này và không bị ghi đè."""
    bang = np.load(Path(__file__).with_name("bang-mau-chung.npy"))
    cache: dict[str, list[Image.Image]] = {}
    ra = {}
    for ten in ten_xuat or SINH_VAT_MOI:
        sheet, o, rong = SINH_VAT_MOI[ten]
        if sheet not in cache:
            cache[sheet] = tach_sheet(sheet)
        src = cache[sheet][o]
        if src is None:
            raise ValueError(f"{sheet} ô {o} ({ten}) trống")
        if ten in NGUON_KEO_DOC:
            src = src.resize((src.width, round(src.height * NGUON_KEO_DOC[ten])), Image.Resampling.BICUBIC)
        b = bang[:BANG_DOT3] if sheet in SHEET_BANG_DU else bang[:BANG_CU]
        if ten in SUA_X1:
            luoi = LuoiX1(np.array(pixelize(src, rong - 2, b, outline=False)), bang)
            SUA_X1[ten](luoi)
            a = them_vien(luoi.a)
            for m, c in luoi.sau:
                m = np.pad(m, 1)
                a[m, :3] = c
                a[m, 3] = 255
            x1 = Image.fromarray(a, "RGBA")
        else:
            x1 = pixelize(src, rong - 2, b)
        assert x1.width >= rong, (ten, x1.width, rong)
        for thu_muc, anh in (("x1", x1), ("x4", upscale(x1, 4)), ("bong", bong_mot_mau(x1))):
            (RA / thu_muc).mkdir(parents=True, exist_ok=True)
            anh.save(RA / thu_muc / f"{ten}.png")
        ra[ten] = x1
    return ra


def dong_atlas(xep_lai: set[str] | frozenset[str] = frozenset()) -> None:
    """Đóng atlas từ mọi file trong x1. Khung đã có trong atlas.json (cùng cỡ, không nằm trong `xep_lai`) giữ nguyên
    toạ độ, các khung còn lại xếp nối xuống dưới, nên thêm hay sửa sinh vật mới không làm xê dịch khung cũ."""
    x1 = {f.stem: Image.open(f).convert("RGBA") for f in sorted((RA / "x1").glob("*.png"), key=lambda f: f.stem)}
    cu = json.loads((RA / "atlas.json").read_text(encoding="utf-8"))["frames"] if (RA / "atlas.json").exists() else {}
    giu = {ten: v["frame"] for ten, v in cu.items()
           if ten in x1 and ten not in xep_lai and x1[ten].size == (v["frame"]["w"], v["frame"]["h"])}
    pack_atlas(x1, RA / "atlas.png", RA / "atlas.json", giu=giu)


if __name__ == "__main__":
    xuat_sinh_vat()
    dong_atlas()
