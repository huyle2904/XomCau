"""Map Xóm Câu: thư viện vật dùng chung, nền ghép và dữ liệu 3 map (Bến Ông Ba, Ao Làng, Bờ Sông).

Chạy: python src/map_xom.py            (tạo lại toàn bộ)
      python src/map_xom.py bo-song    (chỉ dựng lại một hoặc vài map, giữ thư viện vật)
Đầu ra ở 03-asset-xu-ly/map/ (chạy không tham số thì xoá rồi tạo lại toàn bộ):
  vat/atlas-<n>.webp + vat/atlas.json   thư viện vật dùng chung cho mọi map (trang tối đa 2048x2048)
  chat-lieu/<tên>.png                   ô chất liệu nền liền mạch (cỏ, đất, nước, ván gỗ, đá lát, cát, bùn)
  nen/<id>-<cột>-<hàng>.webp            nền đã ghép, cắt mảnh 1024
  <id>.json                             dữ liệu map (kiểu Map và Cong ở 06-thiet-ke/chuyen-map.md mục 4)
  xem-thu-vien.png                      ảnh xem cả thư viện cạnh người cao 100 px
Bố cục 3 map (Bến Ông Ba, Ao Làng, Bờ Sông) khai báo ở src/map_bo_cuc.py.

Chuẩn pixel của cảnh ở src/pixel_canh.py: 1 pixel nghệ thuật = khối 2x2 px thế giới, alpha cứng, ít màu, không làm mịn.
Cách làm vật: extract_sprites tách ô, nang_vung_toi nâng vùng tối về nâu than, BOX thu về cỡ thế giới
  (1 px thế giới = 1 px của nền chuẩn, người cao 100 px), pixel_hoa là bước cuối (số màu theo nhóm SO_MAU).
  Cỡ ảnh, neo, toạ độ đặt vật và vị trí trong atlas đều chẵn để khối 2x2 của vật nằm cùng lưới với nền.
Cách làm nền: ô chất liệu AI làm liền mạch bằng script, ghép theo hình khai báo trong src/map_bo_cuc.py,
  mép giữa hai chất liệu cứng có răng cưa tự nhiên (đo theo khoảng cách có dấu cộng nhiễu), viền bờ ao là chuỗi đá
  xoay theo đường viền, bóng đổ phẳng của vật và hoa cỏ nhỏ đã pixel hoá (hạt ngẫu nhiên cố định) bake vào nền,
  rồi cả nền đi qua pixel_hoa_nen (một bảng màu cho cả map để các mảnh không lệch màu ở chỗ nối) và mới cắt mảnh.
"""
from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nhan_vat_4_huong import nang_vung_toi  # noqa: E402
from pixel_canh import HE_SO, SO_MAU, pixel_hoa, pixel_hoa_nen  # noqa: E402
from map_bo_cuc import CAC_MAP  # noqa: E402
from xu_ly_sprite import extract_sprites  # noqa: E402

GOC_REPO = Path(__file__).resolve().parent.parent
GOC = GOC_REPO / "02-asset-goc" / "map"
RA = GOC_REPO / "03-asset-xu-ly" / "map"
ANH_THAM_CHIEU = "nen-avatar-style-goc.webp"
TRANG_TOI_DA = 2048  # px mỗi cạnh của trang atlas
MANH_NEN = 1024  # px mỗi cạnh của mảnh nền

# ---------------------------------------------------------------------------------------------
# Khai báo thư viện vật
# ---------------------------------------------------------------------------------------------
# Mỗi vật: id, o (ô trong sheet, đếm theo hàng), cao hoặc rong (cỡ thế giới, px), chan (hộp chặn dưới chân,
# (rộng, sâu, lệch x) hoặc danh sách), mo (mờ khi đi ra sau), bong (rx, ry, dx, dy của bóng đổ), nhom.
# nhom "vat" vào atlas; nhom "tri" chỉ dùng để bake vào nền (hoa, cỏ, đá viền, lá sen).


def V(id, o, *, cao=None, rong=None, chan=None, mo=False, bong=None, nhom="vat"):
    return dict(id=id, o=o, cao=cao, rong=rong, chan=chan, mo=mo, bong=bong, nhom=nhom)


SHEETS = [
    ("sheet-cay-bui.webp", 3, 2, [
        V("cay-dua", 0, cao=390, chan=(30, 16, 0), mo=True, bong=(54, 12, 12, -2)),
        V("cay-chuoi-1", 1, cao=195, chan=(58, 20, 0), mo=True, bong=(58, 12, 8, -2)),
        V("cay-chuoi-2", 2, cao=185, chan=(56, 20, 0), mo=True, bong=(56, 12, 8, -2)),
        V("bui-tre-1", 3, cao=265, chan=(84, 26, 0), mo=True, bong=(76, 14, 10, -2)),
        V("bui-tre-2", 4, cao=232, chan=(76, 24, 0), mo=True, bong=(70, 13, 10, -2)),
        V("cay-bang", 5, cao=335, chan=(46, 20, 0), mo=True, bong=(92, 20, 12, -2)),
    ]),
    ("sheet-nha-cong.webp", 2, 2, [
        V("nha-la-ong-ba", 0, rong=470, chan=(412, 52, 0), mo=True, bong=(252, 22, 14, -8)),
        V("nha-ngoi-do", 1, rong=440, chan=(386, 52, 0), mo=True, bong=(236, 22, 14, -8)),
        V("choi-rom", 2, rong=240, chan=(200, 40, 0), mo=True, bong=(132, 16, 10, -6)),
        V("cong-lang-ngoi", 3, rong=340, chan=[(64, 30, -118), (64, 30, 118)], mo=True, bong=(190, 18, 12, -6)),
    ]),
    ("sheet-do-nho.webp", 4, 3, [
        V("bang-chi-duong-mui-ten", 1, cao=90, chan=(24, 12, 0), bong=(26, 6, 6, -1)),
        V("lu-nuoc", 2, cao=52, chan=(40, 18, 0), bong=(30, 7, 6, -1)),
        V("tru-cong-tre", 3, cao=140, chan=(26, 14, 0), mo=True, bong=(24, 7, 7, -1)),
        V("hang-rao-tre-1", 4, cao=70, chan=(96, 12, 0), bong=(52, 6, 6, -1)),
        V("hang-rao-tre-2", 5, cao=70, chan=(96, 12, 0), bong=(52, 6, 6, -1)),
        V("ghe-bang-go", 6, rong=112, chan=(100, 18, 0), bong=(56, 7, 6, -1)),
        V("ghe-nhua-do", 7, rong=31, chan=(26, 12, 0), bong=(16, 5, 4, -1)),
        V("gieng-lang", 8, rong=104, chan=(92, 34, 0), mo=True, bong=(58, 12, 8, -2)),
        V("cot-loa-phuong", 9, cao=250, chan=(22, 12, 0), mo=True, bong=(24, 7, 7, -1)),
        V("lo-dan", 10, rong=62, chan=(48, 18, 0), bong=(34, 7, 5, -1)),
        V("bo-rom", 11, rong=74, chan=(60, 24, 0), bong=(42, 10, 6, -2)),
    ]),
    ("sheet-bang-coc.webp", 3, 2, [
        V("bang-go-huong-dan", 0, cao=84, chan=(26, 12, 0), bong=(30, 6, 6, -1)),
        V("bang-mai-rom", 1, cao=92, chan=(54, 14, 0), bong=(36, 7, 6, -1)),
        V("bang-chi-duong-go", 2, cao=92, chan=(26, 12, 0), bong=(30, 6, 6, -1)),
        V("coc-go", 3, cao=62, chan=(30, 16, 0), bong=(20, 6, 5, -1)),
        V("coc-go-doi", 4, cao=66, chan=(52, 18, 0), bong=(30, 7, 6, -1)),
        V("xo-go", 5, cao=36, chan=(26, 12, 0), bong=(18, 5, 4, -1)),
    ]),
    ("sheet-trang-tri-nen.webp", 5, 4, [
        V("hoa-trang", 0, rong=17, nhom="tri"),
        V("hoa-vang", 1, rong=14, nhom="tri"),
        V("hoa-hong", 2, rong=16, nhom="tri"),
        V("cum-hoa", 3, rong=34, nhom="tri"),
        V("co-sang", 4, rong=22, nhom="tri"),
        V("co-dam", 5, rong=26, nhom="tri"),
        V("co-ba-tro", 6, rong=32, nhom="tri"),
        V("soi", 7, rong=24, nhom="tri"),
        V("da-vien-1", 8, rong=50, nhom="tri"),
        V("da-vien-2", 9, rong=60, nhom="tri"),
        V("da-vien-3", 10, rong=38, nhom="tri"),
        V("da-goc", 11, rong=44, nhom="tri"),
        V("la-sen-lon", 12, rong=58, nhom="tri"),
        V("la-sen-nho", 13, rong=40, nhom="tri"),
        V("sen-hong", 14, rong=58, nhom="tri"),
        V("bui-hoa-trang", 15, rong=96, chan=(60, 22, 0), bong=(52, 10, 6, -1)),
        V("bui-hoa-hong", 16, rong=92, chan=(58, 22, 0), bong=(50, 10, 6, -1)),
        V("bui-xanh", 17, rong=90, chan=(58, 22, 0), bong=(50, 10, 6, -1)),
        V("cay-lau", 18, cao=78, chan=(30, 12, 0), bong=(26, 6, 5, -1)),
        V("co-mep-loi", 19, rong=64, nhom="tri"),
    ]),
    ("sheet-bo-song.webp", 3, 2, [
        V("xuong-ba-la", 0, rong=290, chan=(220, 40, 0), bong=(150, 14, 8, -4)),
        V("dua-nuoc", 1, cao=190, chan=(60, 18, 0), mo=True, bong=(60, 12, 8, -2)),
        V("cay-ban", 2, cao=300, chan=(50, 22, 0), mo=True, bong=(80, 16, 10, -2)),
        V("luc-binh", 3, rong=86, bong=None),
        V("cay-xoai", 4, cao=330, chan=(48, 22, 0), mo=True, bong=(88, 18, 12, -2)),
        V("nha-san", 5, rong=340, chan=[(40, 24, -130), (40, 24, 130), (100, 24, 0)], mo=True, bong=(190, 18, 12, -6)),
    ]),
]

# ---------------------------------------------------------------------------------------------
# Xử lý vật
# ---------------------------------------------------------------------------------------------
# Nhóm số màu (src/pixel_canh.py SO_MAU): nhà, cổng, cây to, bụi tre, chòi, xuồng là "vat-lon"; còn lại "vat-nho".
VAT_LON = {
    "nha-la-ong-ba", "nha-ngoi-do", "nha-san", "choi-rom", "cong-lang-ngoi", "tru-cong-tre", "xuong-ba-la",
    "cay-dua", "cay-bang", "cay-xoai", "cay-ban", "cay-chuoi-1", "cay-chuoi-2", "bui-tre-1", "bui-tre-2", "dua-nuoc",
}
LE = 2  # px trong suốt chừa quanh mỗi vật (chẵn để giữ lưới khối 2x2)


def chan_len(v: float) -> int:
    """Làm tròn về số chẵn gần nhất: mọi khối pixel 2x2 của vật nằm cùng lưới với nền."""
    return int(round(v / HE_SO)) * HE_SO


def nhom_mau(id_: str) -> str:
    return "vat-lon" if id_ in VAT_LON else "vat-nho"


def thu_box(a: np.ndarray, ti_le: float) -> np.ndarray:
    """Thu về cỡ thế giới bằng BOX trên kênh đã nhân alpha (không làm mịn), chừa lề LE, cỡ ảnh chẵn."""
    h, w = a.shape[:2]
    co = (max(1, round(w * ti_le)), max(1, round(h * ti_le)))
    nho = Image.fromarray(a, "RGBA").convert("RGBa").resize(co, Image.Resampling.BOX).convert("RGBA")
    rong, cao = co[0] + 2 * LE, co[1] + 2 * LE
    nen = Image.new("RGBA", (rong + rong % HE_SO, cao + cao % HE_SO), (0, 0, 0, 0))
    nen.paste(nho, (LE, LE))
    return np.array(nen)


def xu_ly_vat() -> dict[str, dict]:
    """Tách sheet, nâng vùng tối, thu về cỡ thế giới rồi pixel hoá (bước cuối).
    Trả về {id: {anh (RGBA đã pixel hoá), tho (RGBA trước pixel hoá, để xoay hoặc thu thêm), neo, spec, nguon}}."""
    ra: dict[str, dict] = {}
    for ten_sheet, cot, hang, ds in SHEETS:
        sheet = Image.open(GOC / ten_sheet)
        o_anh = extract_sprites(sheet, cot, hang)
        for spec in ds:
            s = o_anh[spec["o"]]
            if s is None:
                raise ValueError(f"{ten_sheet}: ô {spec['o']} ({spec['id']}) trống")
            a = np.array(s)
            a[..., :3] = nang_vung_toi(a[..., :3]).round().astype(np.uint8)
            h, w = a.shape[:2]
            ti_le = spec["cao"] / h if spec["cao"] else spec["rong"] / w
            tho = thu_box(a, ti_le)
            nhom = nhom_mau(spec["id"])
            x = np.array(pixel_hoa(Image.fromarray(tho, "RGBA"), SO_MAU[nhom]))
            ra[spec["id"]] = dict(anh=x, tho=tho, neo=tim_neo(x), spec=spec, nhomMau=nhom,
                                  nguon=dict(sheet=ten_sheet, o=spec["o"]), ti_le=ti_le)
    return ra


def tim_neo(a: np.ndarray) -> tuple[int, int]:
    """Điểm chân: giữa đáy phần đặc (x lấy giữa các cột đặc ở 7% hàng cuối, y là mép dưới), làm tròn về số chẵn."""
    dac = a[..., 3] >= 128
    ys = np.nonzero(dac.any(axis=1))[0]
    y0, y1 = ys.min(), ys.max() + 1
    day = dac[max(y0, y1 - max(2, round((y1 - y0) * 0.07))):y1]
    xs = np.nonzero(day.any(axis=0))[0]
    return chan_len((xs.min() + xs.max() + 1) / 2), chan_len(y1)


def hop_chan(spec: dict) -> list[dict] | None:
    ch = spec["chan"]
    if ch is None:
        return None
    ds = ch if isinstance(ch, list) else [ch]
    return [dict(x=int(round(dx - w / 2)), y=-int(d), w=int(w), h=int(d)) for (w, d, dx) in ds]


def gom_atlas(vat: dict[str, dict], pad: int = 2):
    """Xếp kệ (shelf) theo chiều cao giảm dần vào các trang <= 2048x2048. Trả về (danh sách ảnh trang, vị trí)."""
    ds = sorted(vat.items(), key=lambda kv: (-kv[1]["anh"].shape[0], -kv[1]["anh"].shape[1], kv[0]))
    trang: list[list] = [[]]
    x = y = hang_cao = 0
    for ten, v in ds:
        h, w = v["anh"].shape[:2]
        if x + w + pad > TRANG_TOI_DA:
            x, y, hang_cao = 0, y + hang_cao + pad, 0
        if y + h + pad > TRANG_TOI_DA:
            trang.append([])
            x = y = hang_cao = 0
        trang[-1].append((ten, x + pad, y + pad))
        x += w + pad
        hang_cao = max(hang_cao, h)
    anh_trang, vi_tri = [], {}
    for i, muc in enumerate(trang):
        rong = min(TRANG_TOI_DA, max(x0 + vat[t]["anh"].shape[1] + pad for t, x0, _ in muc))
        cao = max(y0 + vat[t]["anh"].shape[0] + pad for t, _, y0 in muc)
        nen = Image.new("RGBA", (rong, cao), (0, 0, 0, 0))
        for ten, x0, y0 in muc:
            nen.paste(Image.fromarray(vat[ten]["anh"], "RGBA"), (x0, y0))
            vi_tri[ten] = (i, x0, y0)
        anh_trang.append(nen)
    return anh_trang, vi_tri


def ghi_atlas(vat: dict[str, dict]) -> dict:
    """Ghi các trang atlas và atlas.json (bảng kê từng vật). Chỉ các vật nhóm "vat"."""
    dung = {k: v for k, v in vat.items() if v["spec"]["nhom"] == "vat"}
    anh_trang, vi_tri = gom_atlas(dung)
    thu_muc = RA / "vat"
    thu_muc.mkdir(parents=True, exist_ok=True)
    bang = {}
    for ten, v in sorted(dung.items()):
        trang, x0, y0 = vi_tri[ten]
        h, w = v["anh"].shape[:2]
        nx, ny = v["neo"]
        spec = v["spec"]
        alpha = v["anh"][..., 3] >= 128
        xs, ys = np.nonzero(alpha.any(axis=0))[0], np.nonzero(alpha.any(axis=1))[0]
        bang[ten] = dict(
            trang=trang,
            khung=dict(x=x0, y=y0, w=w, h=h),
            neo=dict(x=nx, y=ny),
            chan=hop_chan(spec),
            mo=bool(spec["mo"]),
            vungMo=dict(x=int(xs.min() - nx), y=int(ys.min() - ny), w=int(xs.max() + 1 - xs.min()), h=int(ys.max() + 1 - ys.min())),
            nguon=v["nguon"],
            anhThamChieu=ANH_THAM_CHIEU,
            soMau=SO_MAU[v["nhomMau"]],
            rong=int(xs.max() + 1 - xs.min()),
            cao=int(ys.max() + 1 - ys.min()),
        )
    trang_json = []
    for i, anh in enumerate(anh_trang):
        ten = f"atlas-{i}.webp"
        anh.save(thu_muc / ten, "WEBP", lossless=True, quality=100, method=6)
        trang_json.append(dict(anh=ten, w=anh.width, h=anh.height))
    atlas = dict(phienBan=1, trang=trang_json, vat=bang)
    (thu_muc / "atlas.json").write_text(json.dumps(atlas, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return atlas


# ---------------------------------------------------------------------------------------------
# Ô chất liệu liền mạch
# ---------------------------------------------------------------------------------------------
# Mỗi ô: (tên, sheet, (cột, hàng) trong lưới 2x2, tỉ lệ thu, vùng cắt (x0, y0, x1, y1) trong ô 0..1 hoặc None,
# chỉ làm liền theo trục ngang, màu trung bình đích hoặc None).
# Tool sinh ảnh xoá nền nên để alpha lốm đốm ở ô chất liệu; RGB vẫn đúng, nên bỏ alpha khi đọc.
CHAT_LIEU = [
    ("co-a", "sheet-chat-lieu-1.webp", (0, 0), 0.78, None, False, (121, 201, 73)),
    ("co-b", "sheet-chat-lieu-1.webp", (1, 0), 0.74, None, False, (138, 204, 66)),
    ("dat", "sheet-chat-lieu-1.webp", (0, 1), 0.78, None, False, None),
    ("nuoc", "sheet-chat-lieu-1.webp", (1, 1), 0.9, None, False, (60, 187, 240)),
    ("van-go", "sheet-chat-lieu-2.webp", (0, 0), 0.42, (0.11, 0.05, 0.89, 0.92), True, None),
    ("da-lat", "sheet-chat-lieu-2.webp", (1, 0), 0.78, None, False, None),
    ("cat", "sheet-chat-lieu-2.webp", (0, 1), 0.78, None, False, None),
    ("bun", "sheet-chat-lieu-2.webp", (1, 1), 0.78, None, False, None),
]


def lien_mach(t: np.ndarray, trucs=(0, 1)) -> np.ndarray:
    """Làm ô liền mạch: trộn với bản dịch nửa ô, trọng số 0 ở mép và 1 ở giữa, lần lượt từng trục."""
    for truc in trucs:
        n = t.shape[truc]
        w = 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n) / n)
        w = w.reshape(-1, 1, 1) if truc == 0 else w.reshape(1, -1, 1)
        t = w * t + (1 - w) * np.roll(t, n // 2, axis=truc)
    return t


def thu_tile(rgb: np.ndarray, ti_le: float) -> np.ndarray:
    """Thu ô lát về cỡ thế giới bằng BOX (không làm mịn), cỡ chẵn để ô lặp khớp lưới khối 2x2."""
    co = (max(2, chan_len(rgb.shape[1] * ti_le)), max(2, chan_len(rgb.shape[0] * ti_le)))
    return np.stack([np.asarray(Image.fromarray(rgb[..., k].astype(np.float32), "F").resize(co, Image.Resampling.BOX))
                     for k in range(3)], axis=-1)


def doc_chat_lieu() -> dict[str, np.ndarray]:
    ra = {}
    sheets: dict[str, np.ndarray] = {}
    for ten, sheet, (c, r), ti_le, vung, chi_ngang, dich in CHAT_LIEU:
        if sheet not in sheets:
            sheets[sheet] = np.asarray(Image.open(GOC / sheet).convert("RGBA"))[..., :3]
        n = sheets[sheet].shape[0] // 2
        v = vung or (0.0, 0.0, 1.0, 1.0)
        ins = 14
        x0, x1 = c * n + max(ins, round(v[0] * n)), c * n + min(n - ins, round(v[2] * n))
        y0, y1 = r * n + max(ins, round(v[1] * n)), r * n + min(n - ins, round(v[3] * n))
        cat = sheets[sheet][y0:y1, x0:x1].astype(np.float32)
        t = thu_tile(cat, ti_le)
        t = lien_mach(t, (1,) if chi_ngang else (0, 1))
        if dich is not None:
            t = t + (np.array(dich, np.float32) - t.reshape(-1, 3).mean(0))
        ra[ten] = np.clip(t, 0, 255)
    # cỏ: giảm tương phản chùm cỏ để nền phẳng như nền chuẩn, hoa cỏ nhỏ do script rải (thưa, không lặp)
    for k in ("co-a", "co-b"):
        thap = ndimage.gaussian_filter(ra[k], (9, 9, 0), mode="wrap")
        ra[k] = np.clip(thap + 0.5 * (ra[k] - thap), 0, 255)
    # đất: bớt chấm sỏi, vết nứt và độ bão hoà để lối đất đọc như nền phẳng 2-3 tông của nền chuẩn
    thap = ndimage.gaussian_filter(ra["dat"], (7, 7, 0), mode="wrap")
    d = thap + 0.6 * (ra["dat"] - thap)
    xam = d @ np.array([0.299, 0.587, 0.114], np.float32)
    ra["dat"] = np.clip(xam[..., None] + 0.82 * (d - xam[..., None]), 0, 255)
    return ra


def lat_gach(tile: np.ndarray, h: int, w: int, ox: int = 0, oy: int = 0) -> np.ndarray:
    ys = (np.arange(h) + oy) % tile.shape[0]
    xs = (np.arange(w) + ox) % tile.shape[1]
    return tile[np.ix_(ys, xs)]


# ---------------------------------------------------------------------------------------------
# Công cụ hình học và nhiễu
# ---------------------------------------------------------------------------------------------
def nhieu(shape: tuple[int, int], sigma: float, hat: int) -> np.ndarray:
    """Nhiễu mịn chuẩn hoá (trung bình 0, độ lệch 1), sinh ở độ phân giải thấp rồi phóng."""
    k = 4
    rng = np.random.default_rng(hat)
    n = rng.standard_normal((shape[0] // k + 2, shape[1] // k + 2)).astype(np.float32)
    n = ndimage.gaussian_filter(n, sigma / k)
    n = ndimage.zoom(n, k, order=1)[: shape[0], : shape[1]]
    return (n - n.mean()) / n.std()


def sdf(mask: np.ndarray) -> np.ndarray:
    """Khoảng cách có dấu tới mép: dương bên trong, âm bên ngoài (px)."""
    return ndimage.distance_transform_edt(mask) - ndimage.distance_transform_edt(~mask)


def mem(x: np.ndarray, rong: float = 1.0) -> np.ndarray:
    """Chuyển khoảng cách có dấu thành alpha bề rộng `rong` px (mặc định 1 px: mép cứng kiểu pixel)."""
    return np.clip(x / rong + 0.5, 0, 1)


def ve_mask(kich: tuple[int, int], viec) -> np.ndarray:
    img = Image.new("L", (kich[0], kich[1]), 0)
    viec(ImageDraw.Draw(img))
    return np.asarray(img) > 127


def noi_suy(pts, buoc: float):
    pts = np.asarray(pts, float)
    out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.hypot(*(b - a)) / buoc))
        for i in range(1, n + 1):
            out.append(a + (b - a) * i / n)
    return np.array(out)


def dien_tich(pts):
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))


def dan_anh(nen: Image.Image, anh: Image.Image, x: float, y: float) -> None:
    """Dán ảnh RGBA lên nền RGBA tại góc trên trái (x, y) làm tròn về số chẵn (cùng lưới khối 2x2), cắt theo mép nền."""
    x, y = chan_len(x), chan_len(y)
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(nen.width, x + anh.width), min(nen.height, y + anh.height)
    if x1 <= x0 or y1 <= y0:
        return
    vung = nen.crop((x0, y0, x1, y1))
    vung.alpha_composite(anh.crop((x0 - x, y0 - y, x1 - x, y1 - y)))
    nen.paste(vung, (x0, y0))


def anh_vat(lib, id_, lat=False, goc=0.0, ti_le=1.0) -> tuple[Image.Image, tuple[float, float]]:
    """Ảnh vật đã pixel hoá (có thể lật, xoay, thu) kèm điểm neo trong ảnh mới.
    Lật giữ nguyên khối; thu hoặc xoay thì biến đổi bản thô rồi pixel hoá lại để pixel_hoa vẫn là bước cuối."""
    v = lib[id_]
    bien_doi = ti_le != 1.0 or bool(goc)
    im = Image.fromarray(v["tho"] if bien_doi else v["anh"], "RGBA")
    nx, ny = v["neo"]
    if lat:
        im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        nx = im.width - nx
    if ti_le != 1.0:
        im = im.resize((max(1, round(im.width * ti_le)), max(1, round(im.height * ti_le))), Image.Resampling.BOX)
        nx, ny = nx * ti_le, ny * ti_le
    if goc:
        # xoay quanh tâm ảnh (neo ở giữa ảnh khi dùng cho đá viền)
        im = im.rotate(-goc, resample=Image.Resampling.BICUBIC, expand=True)
    if bien_doi:
        im = pixel_hoa(im, SO_MAU[v["nhomMau"]])
    return im, (chan_len(nx), chan_len(ny))


# ---------------------------------------------------------------------------------------------
# Ghép nền theo bố cục khai báo (src/map_bo_cuc.py)
# ---------------------------------------------------------------------------------------------
MAU_BONG = np.array([54, 40, 36], np.float32)  # bóng đổ: nâu than, không đen
DO_DAM_BONG = 0.18  # phần nhân với cỏ; phần cộng màu nâu than là 0.14
MAU_MAT_GO = (112, 67, 38)  # mặt đứng của cầu, bến gỗ (gỗ tối)
MAU_VIEN_GO = (63, 46, 43)


def mix(a, b, m):
    m = m.astype(np.float32)[..., None]
    return a * (1 - m) + b * m


def bong_vat(shape, ds_vat, lib) -> np.ndarray:
    """Bản đồ bóng đổ (0 hoặc 1): elip phẳng mép cứng dưới chân từng vật, lệch về phía dưới phải (sáng từ trên trái)."""
    h, w = shape
    sh = np.zeros(shape, np.float32)
    for o in ds_vat:
        b = lib[o["vat"] if "vat" in o else o["id"]]["spec"]["bong"]
        if not b:
            continue
        rx, ry, dx, dy = b
        dx = -dx if o.get("lat") else dx
        cx, cy = o["x"] + dx, o["y"] + dy
        x0, x1 = max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))
        y0, y1 = max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))
        if x1 <= x0 or y1 <= y0:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1]
        d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
        sh[y0:y1, x0:x1] = np.maximum(sh[y0:y1, x0:x1], (d < 0.9).astype(np.float32))
    return sh


def ve_hinh(kich: tuple[int, int], hinh: list[dict]) -> np.ndarray:
    """Mặt nạ (bool) của hợp các hình khai báo: poly, duong (lối có mép lượn), elip, hcn bo góc."""
    def viec(d):
        for h in hinh:
            if "poly" in h:
                d.polygon([tuple(p) for p in h["poly"]], fill=255)
            elif "duong" in h:
                lac = h.get("lac", 1.0)
                for k, (x, y) in enumerate(noi_suy(h["duong"], 5)):
                    r = h["rong"] / 2 + lac * (6 * math.sin(k * 0.045) + 4 * math.sin(k * 0.13 + 1))
                    d.ellipse((x - r, y - r, x + r, y + r), fill=255)
            elif "elip" in h:
                cx, cy, rx, ry = h["elip"]
                d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=255)
            elif "hcn" in h:
                d.rounded_rectangle(h["hcn"], radius=h.get("bo", 0), fill=255)
    return ve_mask(kich, viec)


def ghep_nen(m: dict, lib, cl) -> Image.Image:
    """Ghép nền một map: cỏ, lớp chất liệu, mặt nước, gỗ, bóng đổ, đá viền, lá sen, hoa cỏ rải. Chưa pixel hoá."""
    W, H = m["W"], m["H"]
    kich = (W, H)
    hat = m["hat"] * 100
    rng = np.random.default_rng(hat)
    # 1. cỏ: hai biến thể trộn theo mảng nhiễu thấp tần để không lộ lặp
    G = mix(lat_gach(cl["co-a"], H, W), lat_gach(cl["co-b"], H, W, 211, 97),
            np.clip((nhieu((H, W), 90, hat + 1) - 0.3) / 1.1, 0, 1) * 0.65).astype(np.float32)
    khong_co = np.zeros((H, W), bool)  # nơi không phải cỏ (không rải hoa cỏ)
    s_ven = None
    # 2. lớp chất liệu phẳng (lối đất, lối đá, cát, bùn)
    for i, lop in enumerate(m["lop"]):
        mk = ve_hinh(kich, lop["hinh"])
        s = sdf(mk) + lop["nhieu"] * nhieu((H, W), 10, hat + 10 + i)
        a = mem(s)
        tex = lat_gach(cl[lop["chat"]], H, W, 77 + 31 * i, 41 + 17 * i)
        G = mix(G, tex, a)
        vien = np.exp(-np.clip(s, 0, None) / 3.2) * (s > 0)
        G = G * (1 - lop["toi_mep"] * vien * a)[..., None]
        khong_co |= a > 0.01
        if lop.get("ven"):
            s_ven = s
    # 3. mặt nước: bờ đất ướt, nước, bóng của bờ lên nước, nước sâu
    nuoc_tat = np.zeros((H, W), bool)
    a_nuoc = np.zeros((H, W), np.float32)
    for i, n in enumerate(m["nuoc_ve"]):
        mk = ve_hinh(kich, n["hinh"])
        s_w = sdf(mk) + 2.0 * nhieu((H, W), 8, hat + 30 + i)
        if n.get("bo_dat"):
            a_b = mem(s_w + n["bo_dat"] + 2.5 * nhieu((H, W), 9, hat + 40 + i))
            G = mix(G, lat_gach(cl["dat"], H, W, 301, 17) * 0.68, a_b)
            khong_co |= a_b > 0.01
        a_w = mem(s_w)
        nuoc = lat_gach(cl["nuoc"], H, W, 33 + 13 * i, 17 + 7 * i)
        bong_bo = (mk & ~np.roll(np.roll(mk, 8, axis=0), 8, axis=1)).astype(np.float32)
        vien_nuoc = np.exp(-np.clip(s_w, 0, None) / 5.0) * (s_w > 0)
        nuoc = nuoc * (1 - 0.16 * bong_bo - 0.06 * vien_nuoc)[..., None]
        if n.get("sau"):
            nuoc = mix(nuoc, nuoc * 0.86, mem(sdf(ve_hinh(kich, n["sau"])) + 3.0 * nhieu((H, W), 12, hat + 50 + i)))
        if n.get("pha_bun"):
            nuoc = mix(nuoc, lat_gach(cl["bun"], H, W, 5, 9), np.full((H, W), n["pha_bun"], np.float32))
        G = mix(G, nuoc, a_w)
        nuoc_tat |= mk
        a_nuoc = np.maximum(a_nuoc, a_w)
    # 4. gỗ đi được: bóng trên nước, mặt đứng, ván, viền
    go_m = np.zeros((H, W), bool)
    if m["go"]:
        go_m = ve_hinh(kich, [{"poly": p} for p in m["go"]])
        dich = lambda dx, dy: ve_hinh(kich, [{"poly": [(x + dx, y + dy) for x, y in p]} for p in m["go"]])  # noqa: E731
        G = G * (1 - 0.30 * dich(10, 18) * a_nuoc)[..., None]
        mat_m = dich(0, 13) & ~go_m
        G = mix(G, np.array(MAU_MAT_GO, np.float32) * np.ones_like(G), mat_m)
        G = G * (1 - 0.22 * (mat_m & ~np.roll(mat_m, 6, axis=0)))[..., None]
        G = mix(G, lat_gach(cl["van-go"], H, W), go_m)
        vien = go_m & ~ndimage.binary_erosion(go_m, iterations=2)
        G = mix(G, np.array(MAU_VIEN_GO, np.float32) * np.ones_like(G), vien * 0.9)
    # 5. bóng đổ của vật đứng (nhạt trên mặt nước)
    ds = m["vat"] + m["bang"]
    sh = bong_vat((H, W), ds, lib) * (1 - a_nuoc * 0.85)
    G = G * (1 - DO_DAM_BONG * sh)[..., None] + MAU_BONG * (0.14 * sh)[..., None]
    cv = Image.fromarray(np.clip(G, 0, 255).round().astype(np.uint8), "RGB").convert("RGBA")
    del G
    # 6. đá viền quanh mặt nước có da_vien, lá sen
    for n in m["nuoc_ve"]:
        if n.get("da_vien"):
            chuoi_da(cv, lib, n["vien_poly"], rng, n.get("bo_qua", []))
    for id_, x, y, lat in m["la_sen"]:
        im, _ = anh_vat(lib, id_, lat=bool(lat))
        dan_anh(cv, im, x - im.width / 2, y - im.height / 2)
    # 7. hoa, cỏ, sỏi (hạt cố định), không rải lên lối, nước, gỗ, chân vật; số lượng theo diện tích
    chan_vat = np.zeros((H, W), bool)
    for o in ds:
        spec = lib[o["vat"] if "vat" in o else o["id"]]["spec"]
        for (w_, d_, dx_) in ([] if spec["chan"] is None else spec["chan"] if isinstance(spec["chan"], list) else [spec["chan"]]):
            x0 = int(o["x"] + (-dx_ if o.get("lat") else dx_) - w_ / 2 - 20)
            chan_vat[max(0, int(o["y"] - d_ - 20)):min(H, int(o["y"] + 22)), max(0, x0):max(0, min(W, x0 + int(w_) + 40))] = True
    tu_do = ~(khong_co | ndimage.binary_dilation(nuoc_tat, iterations=16) | ndimage.binary_dilation(go_m, iterations=14) | chan_vat)
    k = W * H / 3.54e6  # mật độ như bản Bến Ông Ba cũ
    rai(cv, lib, ["hoa-trang", "hoa-trang", "hoa-vang", "hoa-hong"], int(105 * k), tu_do, rng, 34)
    rai(cv, lib, ["cum-hoa", "co-ba-tro"], int(26 * k), tu_do, rng, 60)
    rai(cv, lib, ["co-sang", "co-dam", "co-dam"], int(90 * k), tu_do, rng, 26)
    if s_ven is not None:
        ven_loi = tu_do & (s_ven < -1.5) & (s_ven > -10)
        rai(cv, lib, ["co-dam", "co-sang", "co-ba-tro", "hoa-trang", "hoa-vang"], int(60 * k), ven_loi, rng, 40)
        rai(cv, lib, ["co-mep-loi"], int(16 * k), ven_loi, rng, 90, ti_le=0.7)
        rai(cv, lib, ["soi"], int(22 * k), (s_ven > 14) & ~chan_vat & ~nuoc_tat, rng, 50)
    for o in m["vat"]:
        if o["id"].startswith(("bui-hoa", "bui-xanh", "cay-chuoi")):
            for _ in range(3):
                a = rng.uniform(0, 2 * math.pi)
                r = rng.uniform(40, 80)
                px, py = int(o["x"] + r * math.cos(a)), int(o["y"] + 6 + r * math.sin(a) * 0.45)
                if 0 <= px < W and 0 <= py < H and tu_do[py, px]:
                    im, (nx, ny) = anh_vat(lib, str(rng.choice(["hoa-trang", "hoa-vang", "hoa-hong", "co-dam"])), lat=bool(rng.integers(0, 2)))
                    dan_anh(cv, im, px - nx, py - ny)
    return cv.convert("RGB")


def rai(cv, lib, ids, n, ok, rng, gian, ti_le=1.0):
    """Rải n hình nhỏ ở nơi `ok`, mỗi ô lưới `gian` px một hình để không dính cục."""
    H, W = ok.shape
    dem, thu, cac = 0, 0, set()
    while dem < n and thu < n * 80:
        thu += 1
        x, y = int(rng.integers(0, W)), int(rng.integers(0, H))
        if not ok[y, x] or (x // gian, y // gian) in cac:
            continue
        cac.add((x // gian, y // gian))
        im, (nx, ny) = anh_vat(lib, str(rng.choice(ids)), lat=bool(rng.integers(0, 2)), ti_le=ti_le)
        dan_anh(cv, im, x - nx, y - ny)
        dem += 1


def chuoi_da(cv, lib, vien, rng, bo_qua):
    """Viền bờ nước: chuỗi đá xám xoay theo tiếp tuyến, lệch ra ngoài mép nước 9 px, bỏ các hộp bo_qua (chỗ nối cầu)."""
    vien = [tuple(p) for p in vien]
    P = noi_suy(vien + [vien[0]], 1.0)
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1])))])
    huong = 1 if dien_tich(vien) > 0 else -1
    pos = float(rng.uniform(0, 20))
    while pos < s[-1] - 20:
        id_ = str(rng.choice(["da-vien-1", "da-vien-2", "da-vien-3"], p=[0.4, 0.3, 0.3]))
        w = lib[id_]["tho"].shape[1] - 2 * LE
        i = int(np.searchsorted(s, pos + w / 2))
        o_, q_ = P[max(i - 10, 0)], P[min(i + 10, len(P) - 1)]
        t = (q_ - o_) / (np.hypot(*(q_ - o_)) or 1)
        n = huong * np.array([t[1], -t[0]])
        c = P[min(i, len(P) - 1)] + n * 9
        pos += w * 0.92
        if any(x0 < c[0] < x1 and y0 < c[1] < y1 for x0, y0, x1, y1 in bo_qua):
            continue
        im, _ = anh_vat(lib, id_, goc=math.degrees(math.atan2(t[1], t[0])))
        dan_anh(cv, im, c[0] - im.width / 2, c[1] - im.height / 2)


def cat_manh(nen: Image.Image, id_map: str):
    """Cắt nền (đã pixel hoá) thành mảnh 1024, ghi webp không mất dữ liệu, trả danh sách mảnh cho JSON."""
    thu_muc = RA / "nen"
    thu_muc.mkdir(parents=True, exist_ok=True)
    ds = []
    for r in range(math.ceil(nen.height / MANH_NEN)):
        for c in range(math.ceil(nen.width / MANH_NEN)):
            x0, y0 = c * MANH_NEN, r * MANH_NEN
            m = nen.crop((x0, y0, min(nen.width, x0 + MANH_NEN), min(nen.height, y0 + MANH_NEN)))
            ten = f"{id_map}-{c}-{r}.webp"
            m.save(thu_muc / ten, "WEBP", lossless=True, quality=100, method=6)
            ds.append(dict(file=f"nen/{ten}", x=x0, y=y0, w=m.width, h=m.height))
    return ds


# ---------------------------------------------------------------------------------------------
# Dữ liệu map (JSON theo 06-thiet-ke/ke-hoach-3-map.md mục 4.4 và chuyen-map.md mục 4)
# ---------------------------------------------------------------------------------------------
def map_json(m: dict, manh_nen: list[dict]) -> dict:
    return dict(
        id=m["id"], ten=m["ten"], moTa=m["moTa"], trangThai="san-sang", an=False, cheDo="bo",
        kichThuoc=dict(w=m["W"], h=m["H"]),
        taiNguyen=dict(manifest=f"{m['id']}.json", baoTruoc=400),
        phong=dict(toiDa=20, choMem=4),
        cau=m["cau"], diemDenNhanh=m["diemDenNhanh"], spawn=m["spawn"],
        nen=manh_nen,
        vat=sorted(m["vat"], key=lambda o: (o["y"], o["x"])),
        bang=m["bang"], diDuoc=m["diDuoc"], chan=[], nuoc=m["nuoc"], choCau=m["choCau"], npc=m["npc"], cong=m["cong"],
    )


# ---------------------------------------------------------------------------------------------
# Ảnh xem thư viện (cạnh người cao 100 px) và chạy chính
# ---------------------------------------------------------------------------------------------
def anh_xem_thu_vien(lib: dict[str, dict]) -> Image.Image:
    from PIL import ImageFont

    try:
        font = ImageFont.truetype("arial.ttf", 13)
    except OSError:
        font = ImageFont.load_default()
    nguoi = Image.open(GOC_REPO / "03-asset-xu-ly" / "nhan-vat" / "x1" / "nam-xuong.png").convert("RGBA")
    ds = [(k, v) for k, v in lib.items()]
    rong, x, y, hang_cao, o = 2400, 16, 16, 0, []
    for k, v in ds:
        h, w = v["anh"].shape[:2]
        if x + w + nguoi.width + 24 > rong:
            x, y, hang_cao = 16, y + hang_cao + 34, 0
        o.append((k, v, x, y))
        x += w + nguoi.width + 24
        hang_cao = max(hang_cao, h)
    nen = Image.new("RGBA", (rong, y + hang_cao + 40), (119, 201, 71, 255))
    d = ImageDraw.Draw(nen)
    for k, v, x0, y0 in o:
        im = Image.fromarray(v["anh"], "RGBA")
        nen.alpha_composite(im, (x0, y0))
        nen.alpha_composite(nguoi, (x0 + im.width + 2, y0 + v["neo"][1] - nguoi.height + 3))
        d.text((x0, y0 + im.height + 4), f"{k} {im.width - 2 * LE}x{im.height - 2 * LE}", fill=(63, 46, 43, 255), font=font)
    return nen.convert("RGB")


def main(chi: list[str]) -> None:
    """Không có tham số: xoá rồi tạo lại toàn bộ đầu ra. Có tham số (id map): chỉ dựng lại các map đó, giữ thư viện vật."""
    lib = xu_ly_vat()
    cl = doc_chat_lieu()
    if not chi:
        if RA.exists():
            shutil.rmtree(RA)
        RA.mkdir(parents=True)
        ghi_atlas(lib)
        (RA / "chat-lieu").mkdir()
        for ten, t in cl.items():
            o = Image.fromarray(np.clip(t, 0, 255).round().astype(np.uint8), "RGB")
            pixel_hoa_nen(o, SO_MAU["nen"]).save(RA / "chat-lieu" / f"{ten}.png", optimize=True)
        anh_xem_thu_vien(lib).save(RA / "xem-thu-vien.png", optimize=True)
    for tao in CAC_MAP:
        m = tao()
        if chi and m["id"] not in chi:
            continue
        for cu in (RA / "nen").glob(f"{m['id']}-*.webp"):
            cu.unlink()
        nen = ghep_nen(m, lib, cl)
        # pixel hoá là bước cuối của nền; làm trên cả map rồi mới cắt để mọi mảnh chung một bảng màu và lưới khối
        manh = cat_manh(pixel_hoa_nen(nen, SO_MAU["nen"]), m["id"])
        (RA / f"{m['id']}.json").write_text(json.dumps(map_json(m, manh), ensure_ascii=False, indent=1), encoding="utf-8")
        print("map", m["id"], f"{m['W']}x{m['H']}", len(manh), "mảnh,", len(m["choCau"]), "chỗ câu")
    print("xong:", RA)


if __name__ == "__main__":
    main(sys.argv[1:])
