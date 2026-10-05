"""Dựng atlas vật của map Bến Cây Gạo ở lưới 960x540 (người cao khoảng 57 ô): map/ben-ong-ba/vat.png + vat.json.

Atlas = vật riêng của Bến Cây Gạo (cây gạo, quán nước, nhà lá Ông Ba; khói bếp, hoa gạo rơi vẽ code) cộng vật dùng lại lấy từ
thư viện chung map/thu-vien/ (thu_vien.py: tre, cây vườn, bụi, sen, đồ nhỏ, xuồng, đò, gà, vịt, trâu, cò, chó, gợn nước...).
Vật riêng bắt lưới như thư viện (map/README.md mục 5) và giữ nguyên pixel cũ khi dựng lại (cùng nguồn).
Chạy sau thu_vien.py: python dung_vat.py
"""
import numpy as np

from chung import BEN_ONG_BA, M
from thu_vien import anh, dong_khung, dung_atlas, ghi_atlas, gop_atlas, hcn, ve, vien

# (id, ảnh nguồn, chỉ số vật trong ảnh, k, fps, neo, chan, mo, canh): như thu_vien.VAT_AI
VAT_RIENG = [
    ("cay-gao", "gao-lon", [0], 1, 0, "day", [-22, -12, 22, 0], True, "giua"),
    ("quan-nuoc", "quan-lon", [0], 1, 0, "day", [-150, -44, 150, 0], True, "giua"),
    ("nha-la", "nha-la", [0], 1, 0, "day", [-140, -50, 140, 0], True, "giua"),
]
# vật thư viện đặt ở Bến Cây Gạo (bo_tri, DAN, CON_VAT của dung_map.py)
VAT_THU_VIEN = [
    "cay-mit", "chuoi", "dong-rom", "chuong-ga", "bui-tre-1", "bui-tre-2", "bui-tre-3", "bui-tre-4", "bui-tre-5", "cay-dua",
    "gian-luoi", "tru-cong-tre", "tru-cong-tre-2", "gieng", "sen", "luc-binh", "beo", "bui-hoa-giay", "bui-xanh",
    "bui-hoa-trang", "co-lau", "sen-nho", "da-cum", "xuong", "do-ngang", "trau", "ghe-dau", "ghe-dau-2", "chong-tre", "bang-go",
    "bang-go-doi", "keng", "coc-go", "cho-vang", "co", "chieu-co", "gon-nuoc-a", "gon-nuoc-b", "gon-nuoc-c", "co-phuon",
    "chuon-chuon", "ga", "ga-con", "vit", "thung-chai", "nong-ot", "bo-cui", "phao-luoi", "gau-song", "cong-nho",
    "cong-xom-nha",
]


def khoi_bep():
    ds = []
    for i in range(4):
        a = anh(24, 52)
        for k in range(4):
            y = int(46 - (k + i / 4) * 12)
            x = int(10 + 4 * np.sin((k + i / 4) * 1.6))
            r = 3 + k
            for yy in range(-r, r + 1):
                for xx in range(-r, r + 1):
                    if xx * xx + yy * yy <= r * r + 1:
                        ve(a, x + xx, y + yy, "#D7D5D4" if yy > r // 3 else "#F6F2E8")
        ds.append(vien(a, "#A1A09B"))
    return ds


def hoa_gao_roi():
    ds = []
    lo = [(14, 2), (11, 9), (15, 17), (11, 25), (14, 33), (12, 40), (13, 47), (13, 47)]
    for x, y in lo:
        a = anh(30, 54)
        hcn(a, x, y, x + 2, y + 2, "#E63A22")
        ve(a, x, y, "#F66335")
        ve(a, x + 2, y + 2, "#AD2E21")
        ve(a, x + 1, y + 1, "#F7E82A")
        ds.append(vien(a))
    return ds


def ong_khoi(a):
    """Đỉnh ống khói (gạch đỏ hoặc đá xám ở 35% trên của hình nhà): (x, y) trong hình."""
    do = [tuple(M(h)) for h in ("#AD2E21", "#E63A22", "#D94935", "#878378", "#69675D", "#A1A09B")]
    h = a.shape[0]
    tren = a[: int(h * 0.35)]
    m = np.zeros(tren.shape[:2], bool)
    for c in do:
        m |= (tren[..., :3] == c).all(-1) & (tren[..., 3] > 0)
    ys, xs = np.where(m)
    if len(ys) == 0:
        return None
    return int(np.median(xs)), int(ys.min())


def main():
    _, bang, muc = dung_atlas(VAT_RIENG, {}, giu=BEN_ONG_BA)
    nha = dict(muc)["nha-la"][0]
    ok = ong_khoi(nha)
    khoi = dong_khung(khoi_bep(), "giua")
    hoa = dong_khung(hoa_gao_roi(), "giua")
    # neo khói đặt dưới hình đúng bằng khoảng từ ống khói tới chân nhà: khói đứng ở chân nhà nên vẽ sau nhà
    neo_khoi = khoi[0].shape[0] - 1 + (nha.shape[0] - 1 - ok[1])
    muc += [("khoi-bep", khoi), ("hoa-gao-roi", hoa)]
    bang["khoi-bep"] = {"fps": 3, "neo": [khoi[0].shape[1] // 2, neo_khoi], "chan": None, "mo": False, "nguon": "code"}
    bang["hoa-gao-roi"] = {"fps": 4, "neo": [hoa[0].shape[1] // 2, hoa[0].shape[0] - 1], "chan": None, "mo": False, "nguon": "code"}
    neo_nha = bang["nha-la"]["neo"]
    bang["nha-la"]["ongKhoi"] = [ok[0] - neo_nha[0], ok[1] - neo_nha[1]]
    at, bang = gop_atlas(muc, bang, VAT_THU_VIEN)
    ghi_atlas(BEN_ONG_BA, at, bang)
    print("ben-ong-ba/vat.png", at.shape[1], "x", at.shape[0], "vật", len(bang), "(riêng 5, thư viện", len(VAT_THU_VIEN), ") ống khói", ok)


if __name__ == "__main__":
    main()
