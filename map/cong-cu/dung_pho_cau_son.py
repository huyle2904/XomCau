"""Đóng gói ảnh pixel Phố Cầu Son vào game: cắt nền, lớp che, vật thư viện, đa giác tương tác.

Nguồn duy nhất: map/pho-cau-son/du-lieu.json (`anh`: nguon/pho-cau-son-pixel.png do ve_pho_pixel.py vẽ); toạ độ đo trên ảnh xem
1568x896. `vatThuVien`: cây, đèn, ghế lấy từ map/thu-vien (chạy thu_vien.py trước). Không bắt lưới lại.
Chạy: python map/cong-cu/dung_pho_cau_son.py [thư mục ảnh soi ngoài repo]
"""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import MAP
from nen_chung import cat_manh, da_giac
from thu_vien import lay_thu_vien

THU_MUC = MAP / "pho-cau-son"
MAU_NUOC = {
    "ho": (40, 120, 255, 110), "quanh-dao": (255, 60, 200, 130),
    "dai-phun": (0, 230, 230, 140), "song": (40, 200, 120, 120),
    "song-sau": (20, 30, 160, 140),
}


class BoCuc:
    def __init__(self, du_lieu, kich_thuoc):
        self.d = du_lieu
        self.w, self.h = kich_thuoc
        rw, rh = du_lieu["heToaDo"]
        self.sx, self.sy = self.w / rw, self.h / rh

    def diem(self, x, y):
        return [round(x * self.sx), round(y * self.sy)]

    def poly(self, hinh):
        if "poly" in hinh:
            return [self.diem(*p) for p in hinh["poly"]]
        if "rect" in hinh:
            x0, y0, x1, y1 = hinh["rect"]
            return [self.diem(x0, y0), self.diem(x1, y0),
                    self.diem(x1, y1), self.diem(x0, y1)]
        x, y, rx, ry = hinh["ellipse"]
        return [self.diem(x + rx * math.cos(a), y + ry * math.sin(a))
                for a in np.linspace(0, 2 * math.pi, 160, endpoint=False)]

    def mat_na(self, hinh):
        m = np.zeros((self.h, self.w), np.uint8)
        cv2.fillPoly(m, [np.array(self.poly(hinh), dtype=np.int32)], 1)
        return m.astype(bool)

    def vi_tri(self, p):
        x, y = self.diem(p["x"], p["y"])
        return {**p, "x": x, "y": y}


def poly_khong_lo(mask, dx=0, dy=0):
    """Nước runtime không có lỗ: cắt tại lỗ, giữ nguyên mặt nạ, không lấp đảo.

    Chỉ tách vùng có lỗ; đa giác không lỗ giữ nguyên, không tạo một hàng mỗi ô.
    """
    out = []
    for v in da_giac(mask, eps=0.5):
        if not v["lo"]:
            out.append([[x + dx, y + dy] for x, y in v["ngoai"]])
            continue
        # Một đường cắt xuyên lỗ biến nó thành hai vết lõm ở mép mảnh.
        x0 = min(x for x, _ in v["lo"][0])
        x1 = max(x for x, _ in v["lo"][0])
        cut = (x0 + x1) // 2
        if not 0 < cut < mask.shape[1]:
            raise ValueError("Không tách được lỗ vùng nước")
        region = np.zeros(mask.shape, np.uint8)
        cv2.fillPoly(region, [np.array(v["ngoai"], np.int32)], 1)
        region = region.astype(bool) & mask
        out.extend(poly_khong_lo(region[:, :cut], dx, dy))
        out.extend(poly_khong_lo(region[:, cut:], dx + cut, dy))
    return out


def du_lieu_map(b):
    d = b.d
    ho, dao, cau = (b.mat_na(d[k]) for k in ("ho", "dao", "cauSon"))
    dai, song = (b.mat_na(d[k]) for k in ("daiPhun", "song"))
    di = np.zeros((b.h, b.w), bool)
    # Giữ cách đi trên đảo và mặt cầu đã duyệt ở bản đi thử.
    di |= b.mat_na(d["dat"][0])
    di &= ~(ho | dai)
    for hinh in d["dat"][1:]:
        di |= b.mat_na(hinh)
    for hinh in d["chan"]:
        di &= ~b.mat_na(hinh)
    gan_dao = cv2.distanceTransform((~(dao | cau)).astype(np.uint8), cv2.DIST_L2, 5)
    quanh = ho & (gan_dao <= d["banKinhQuanhDao"] * b.sx)
    # Đảo, cầu, sàn bến không là nước, kể cả các ô bị vật chặn trên đó.
    dat_noi = np.zeros(di.shape, bool)
    for hinh in d["dat"][1:]:
        dat_noi |= b.mat_na(hinh)
    sau = np.zeros(di.shape, bool)
    for hinh in d["songSau"]:
        sau |= b.mat_na(hinh)
    nuoc_mask = {
        "ho": ho & ~quanh & ~dat_noi,
        "quanh-dao": quanh & ~dat_noi,
        "dai-phun": dai,
        "song": song & ~sau & ~dat_noi,
        "song-sau": song & sau & ~dat_noi,
    }
    nuoc = [{"loai": loai, "poly": poly}
            for loai, mask in nuoc_mask.items() for poly in poly_khong_lo(mask)]
    cam = [b.poly(hinh) for hinh in d["camCau"]]
    cong = []
    for c in d["cong"]:
        x, y, w, h = c["vung"]
        x0, y0 = b.diem(x, y)
        x1, y1 = b.diem(x + w, y + h)
        cong.append({**c, "vung": [x0, y0, x1 - x0, y1 - y0],
                     "spawn": b.vi_tri(c["spawn"])})
    data = {
        "id": d["id"], "ten": d["ten"], "o": 16, "phienBan": d["phienBan"],
        "kichThuoc": {"w": b.w, "h": b.h}, "spawn": b.vi_tri(d["spawn"]),
        "diDuoc": da_giac(di, eps=0.5), "nuoc": nuoc, "camCau": cam,
        "npc": [b.vi_tri(n) for n in d["npc"]], "conVat": [], "cong": cong,
    }
    return data, di, nuoc_mask


def lop_truoc(anh, b):
    """Lớp che cắt từ ảnh theo `lopTruoc` (tháp, xe); nền giữ nguyên nên lớp mờ không thủng nền."""
    ds = []
    for lop in b.d["lopTruoc"]:
        mask = Image.new("L", anh.size)
        ImageDraw.Draw(mask).polygon([tuple(p) for p in b.poly(lop)], fill=255)
        hop = mask.getbbox()
        sp = anh.crop(hop).convert("RGBA")
        sp.putalpha(mask.crop(hop))
        nx, ny = b.diem(*lop["neo"])
        ds.append((lop["id"], [np.asarray(sp)], {"fps": 0, "neo": [nx - hop[0], ny - hop[1]], "chan": None, "mo": True,
                                                  "nguon": b.d["anh"]}, (nx, ny, False)))
    return ds


def vat_thu_vien(b):
    """`vatThuVien` (cây, đèn, ghế thay vật giống Bến Dừa): hình thư viện; chặn lấy từ `chan` du-lieu.json nên chan None."""
    hinh = {id_: (k, v) for id_, k, v in lay_thu_vien(sorted({v["id"] for v in b.d["vatThuVien"]}))}
    ds, da = [], set()
    for v in b.d["vatThuVien"]:
        khung, muc = hinh[v["id"]]
        x, y = b.diem(v["x"], v["y"])
        ds.append((v["id"], None if v["id"] in da else khung, {**muc, "chan": None, "nguon": "thư viện: " + muc["nguon"]},
                   (x, y, bool(v.get("lat")))))
        da.add(v["id"])
    return ds


def dung_atlas(ds):
    """Atlas một trang 2048 ô: mỗi id một lần; vat theo thứ tự ds."""
    muc, vat, hinh = {}, [], []
    x, y, hang = 0, 0, 0
    for id_, khung, m, (nx, ny, lat) in ds:
        vat.append({"id": id_, "x": nx, "y": ny, "lat": lat})
        if khung is None:
            continue
        o = []
        for k in khung:
            h, w = k.shape[:2]
            if x + w > 2048:
                x, y, hang = 0, y + hang, 0
            o.append([x, y, w, h])
            hinh.append((k, x, y))
            x += w
            hang = max(hang, h)
        muc[id_] = {"file": "vat.png", "khung": o, **m}
    at = np.zeros((y + hang, min(2048, max(px + k.shape[1] for k, px, _ in hinh)), 4), np.uint8)
    for k, px, py in hinh:
        at[py:py + k.shape[0], px:px + k.shape[1]] = k
    return Image.fromarray(at), muc, vat


def ghep_canh(anh, at, muc, vat):
    """Ảnh duyệt: nền cộng vật theo y (khung đầu)."""
    out = anh.convert("RGBA")
    for v in sorted(vat, key=lambda v: v["y"]):
        m = muc[v["id"]]
        x, y, w, h = m["khung"][0]
        sp = at.crop((x, y, x + w, y + h))
        nx = m["neo"][0]
        if v["lat"]:
            sp, nx = sp.transpose(Image.Transpose.FLIP_LEFT_RIGHT), w - 1 - nx
        out.paste(sp, (v["x"] - nx, v["y"] - m["neo"][1]), sp)  # alpha cứng: paste theo mặt nạ = chồng hình
    return out.convert("RGB")


def anh_va_cham(anh, data):
    ov = Image.new("RGBA", anh.size)
    g = ImageDraw.Draw(ov)
    for v in data["diDuoc"]:
        g.polygon([tuple(p) for p in v["ngoai"]], fill=(255, 240, 120, 90))
        for lo in v["lo"]:
            g.polygon([tuple(p) for p in lo], fill=(0, 0, 0, 0), outline=(255, 100, 0, 255))
    for n in data["nuoc"]:
        g.polygon([tuple(p) for p in n["poly"]], fill=MAU_NUOC[n["loai"]])
    for p in data["camCau"]:
        g.polygon([tuple(q) for q in p], fill=(220, 30, 30, 130))
    for n in data["npc"]:
        x, y = n["x"], n["y"]
        g.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(150, 60, 220, 255))
        g.text((x + 8, y), n["id"], fill=(70, 30, 100, 255))
    for c in data["cong"]:
        x, y, w, h = c["vung"]
        g.rectangle((x, y, x + w, y + h), outline=(200, 0, 255, 255), width=3)
    x, y = data["spawn"]["x"], data["spawn"]["y"]
    g.ellipse((x - 7, y - 7, x + 7, y + 7), outline=(255, 0, 0, 255), width=3)
    return Image.alpha_composite(anh.convert("RGBA"), ov)


def main(tam=None):
    d = json.loads((THU_MUC / "du-lieu.json").read_text(encoding="utf-8"))
    anh = Image.open(THU_MUC / d["anh"]).convert("RGB")
    if list(anh.size) != d["kichThuocAnh"]:
        raise ValueError("Ảnh nguồn không đúng ảnh 1659x948 đã duyệt")
    b = BoCuc(d, anh.size)
    data, di, nuoc_mask = du_lieu_map(b)
    at, muc, vat = dung_atlas(lop_truoc(anh, b) + vat_thu_vien(b))
    data["vat"] = vat
    data["nen"] = cat_manh(np.asarray(anh), THU_MUC / "nen")
    at.save(THU_MUC / "vat.png", optimize=True)
    (THU_MUC / "vat.json").write_text(json.dumps(muc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (THU_MUC / "pho-cau-son.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    xem = THU_MUC / "xem"
    xem.mkdir(exist_ok=True)
    canh = ghep_canh(anh, at, muc, vat)
    canh.save(xem / "map-toan-canh.png", optimize=True)
    x0, y0 = d["khungDuyet"]
    kx, ky = b.diem(x0, y0)
    khung = canh.crop((kx, ky, kx + 960, ky + 540))
    khung.resize((1920, 1080), Image.Resampling.NEAREST).save(xem / "map-goc-x2.png", optimize=True)
    soi = anh_va_cham(canh, data)
    soi.save(xem / "map-va-cham.png", optimize=True)
    if tam:
        tam.mkdir(parents=True, exist_ok=True)
        soi.save(tam / "pho-cau-son-va-cham.png", optimize=True)
    # Số liệu từ mặt nạ thật; không giữ số sức chứa của map đã bỏ.
    nuoc = np.logical_or.reduce(list(nuoc_mask.values()))
    for hinh in d["camCau"]:
        nuoc &= ~b.mat_na(hinh)
    kc = cv2.distanceTransform((~nuoc).astype(np.uint8), cv2.DIST_L2, 5)
    so_vung, _ = cv2.connectedComponents(di.astype(np.uint8), connectivity=4)
    print(f"Phố đã duyệt: {b.w}x{b.h}; {len(data['nen'])} mảnh nền; {len(vat)} vật ({len(muc)} hình); {len(data['npc'])} NPC")
    print("nước:", {k: int(m.sum()) for k, m in nuoc_mask.items()})
    print("ô đi được:", int(di.sum()), "; ô gần nước <=30:", int((di & (kc <= 30)).sum()), "; vùng đi liền:", so_vung - 1)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
