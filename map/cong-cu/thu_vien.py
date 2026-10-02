"""Thư viện vật dùng chung mọi map (AGENTS.md mục 7): map/thu-vien/vat.png + vat.json.

Vật dùng lại được (cây, bụi, hoa, ghế, đèn, rào, con vật, gợn nước...) vẽ một lần ở đây; vật riêng một map (Cầu Son, tháp cổ,
cây gạo...) để trong script map đó. Script map lấy vật thư viện bằng `lay_thu_vien(ids)` rồi gộp với vật riêng vào atlas của
map (map/<id>/vat.png, vat.json), nên game vẫn đọc một vat.json mỗi map.

Cách dựng giống Bến Ông Ba (map/README.md mục 5): ảnh AI pixel art trong nguon/, bắt lưới riêng từng vật (perfect_pixel),
xoá nền, alpha cứng, ánh xạ 59 màu đầu của bảng màu map, viền ngoài 1 ô #3F2E2B, không phóng to, không co giãn lẻ.
`k` = 2 hoặc 3: đồ nhỏ AI vẽ to gấp đôi, gấp ba tỉ lệ thì bắt lưới ở ô gấp k lần ô AI (mỗi ô lấy màu đa số).
Chạy: python thu_vien.py
"""
import json

import cv2
import numpy as np
from PIL import Image

from chung import BEN_ONG_BA, THU_VIEN
from dung_vat import anh, chuon_chuon, dong_khung, gon_nuoc, hcn, tho, ve, xep_atlas
from tach_vat import cac_vat, co_nen_trang, mot_vat, tai

HAT_LUOI = 20261102  # hạt cho k-means trong perfect_pixel, đặt lại trước mỗi vật

# (id, ảnh nguồn trong nguon/, chỉ số vật trong ảnh, k, fps, neo, chan, mo, canh)
# neo: "day" là giữa đáy; số nguyên là giữa, cách đỉnh khung chừng ấy ô; chan: hộp chặn tính từ neo; mo: mờ khi người đi sau
# canh: căn các khung hoạt ảnh theo đáy giữa ("giua") hoặc đáy phải ("phai": con vật quay trái giữ đuôi đứng yên)
VAT_AI = [
    # cây
    ("lieu-ru", "cay-pho", [0], 1, 0, "day", [-10, -7, 10, 0], True, "giua"),
    ("lieu-ru-2", "cay-pho", [2], 1, 0, "day", [-10, -7, 10, 0], True, "giua"),
    ("cay-sau", "cay-pho", [1], 1, 0, "day", [-14, -9, 14, 0], True, "giua"),
    # phố: nhà ống mặt tiền (biển trống, chữ do GUI)
    ("nha-ong-thoi-trang", "nha-thoi-trang", [0], 1, 0, "day", [-99, -14, 99, 0], True, "giua"),
    ("nha-ong-thu-cung", "nha-thu-cung", [0], 1, 0, "day", [-94, -14, 94, 0], True, "giua"),
    ("nha-ong-cua-cuon", "nha-cua-cuon", [0], 1, 0, "day", [-79, -14, 79, 0], True, "giua"),
    # đài phun nước (thân giữa, bồn nước vẽ trên nền bằng code)
    ("dai-phun", "cay-pho", [3], 1, 0, "day", [-16, -8, 16, 0], False, "giua"),
    # đồ phố
    ("den-pho", "do-pho", [0], 1, 0, "day", [-3, -3, 3, 0], True, "giua"),
    ("den-pho-doi", "do-pho", [1], 1, 0, "day", [-4, -3, 4, 0], True, "giua"),
    ("ghe-da", "do-pho", [2], 1, 0, "day", [-26, -10, 26, 0], False, "giua"),
    ("bon-hoa-vuong", "do-pho", [3], 2, 0, "day", [-19, -12, 19, 0], False, "giua"),
    ("bon-hoa-tron", "do-pho", [4], 2, 0, "day", [-19, -10, 19, 0], False, "giua"),
    ("thung-rac", "do-pho", [5], 2, 0, "day", [-7, -5, 7, 0], False, "giua"),
    ("ban-ghe-nhua", "do-pho", [6], 2, 0, "day", [-21, -6, 21, 0], False, "giua"),
    ("coc-da", "do-pho", [7], 2, 0, "day", [-4, -3, 4, 0], False, "giua"),
    # con vật, thuyền
    ("thuyen-vit", "con-pho", [0, 1], 1, 1, "day", None, False, "phai"),
    ("bo-cau", "con-pho", [2, 3], 3, 2, "day", None, False, "phai"),
    ("meo-ngu", "con-pho", [4, 5], 2, 1, "day", None, False, "phai"),
]
# vật đã có ở Bến Ông Ba, dùng lại ở map khác: chép đúng pixel từ map/ben-ong-ba/vat.png (không bắt lưới lại)
VAT_TU_BEN_ONG_BA = ["sen", "sen-nho", "bui-hoa-giay", "bui-xanh", "bui-hoa-trang"]


def nuoc_phun():
    """4 khung tia nước phun trên đỉnh đài (vẽ trên lưới, đặt chồng lên thân đài cùng neo)."""
    ds = []
    for i in range(4):
        a = anh(40, 34)
        for k, (dx, cao) in enumerate([(-12, 10), (-6, 14), (0, 18), (6, 14), (12, 10)]):
            pha = (i + k) % 4
            for j in range(0, cao, 2):
                y = 30 - j - (pha % 2)
                x = 20 + int(dx * j / max(1, cao))
                ve(a, x, y, "#F6F2E8" if (j // 2 + pha) % 3 == 0 else "#B2E7F7")
            ve(a, 20 + dx, 31 - (pha % 2), "#5DC7FD")
        hcn(a, 19, 2 + (i % 2), 21, 4 + (i % 2), "#F6F2E8")
        ds.append(a)
    return ds


# id: (các khung, fps, neo, chan, mo)
VAT_CODE = {
    "gon-nuoc-a": (gon_nuoc(0), 3, "day", None, False),
    "gon-nuoc-b": (gon_nuoc(1), 3, "day", None, False),
    "gon-nuoc-c": (gon_nuoc(2), 2, "day", None, False),
    "chuon-chuon": (chuon_chuon(), 8, "day", None, False),
    # neo dưới hình 67 ô: đặt cùng chân với thân đài (dai-phun, cao 79) thì tia nước nằm trên bát đài, vẽ sau thân đài
    "nuoc-phun": (nuoc_phun(), 6, 33 + 67, None, False),
}


def dung_atlas(vat_ai, vat_code, vat_tho=(), giu=None, chep=()):
    """Bắt lưới vật AI, thêm vật vẽ code; trả (atlas RGBA, bảng kê theo định dạng vat.json, danh sách (id, khung)).

    Bắt lưới dùng k-means có ngẫu nhiên của OpenCV: đặt hạt cố định trước mỗi vật để kết quả không phụ thuộc thứ tự dựng.
    `giu`: thư mục atlas đã dựng; vật AI đã có ở đó với cùng nguồn thì giữ nguyên pixel cũ (không bắt lưới lại).
    `chep`: [(id, khung RGBA, mục vat.json)] chép nguyên pixel và thông số (vật lấy từ atlas khác).
    """
    cache = {}
    muc, meta = [], {}
    cu_bang, cu_at = {}, None
    if giu and (giu / "vat.json").exists():
        cu_bang = json.loads((giu / "vat.json").read_text(encoding="utf-8"))
        cu_at = np.array(Image.open(giu / "vat.png").convert("RGBA"))

    def nguon(ten):
        if ten not in cache:
            im = tai(ten)
            cache[ten] = (im,) + cac_vat(im, nen_trang=co_nen_trang(im))
        return cache[ten]

    for id_, ten, chi_so, k, fps, neo, chan, mo, canh in vat_ai:
        ghi = f"nguon/{ten}.webp vật {chi_so}" + (f", ô x{k}" if k > 1 else "")
        cu = cu_bang.get(id_)
        if cu is not None and cu.get("nguon") == ghi:
            ds = [cu_at[y:y + h, x:x + w].copy() for x, y, w, h in cu["khung"]]
        else:
            ds = []
            for i in chi_so:
                im, hop, dac = nguon(ten)
                cv2.setRNGSeed(HAT_LUOI)
                ds.append(mot_vat(im, dac, hop[i], k))
            ds = dong_khung(ds, canh)
        muc.append((id_, ds))
        meta[id_] = (fps, neo, chan, mo, ghi)
    for id_, ten, i, fps, chan in vat_tho:
        im, hop, dac = nguon(ten)
        cv2.setRNGSeed(HAT_LUOI)
        muc.append((id_, dong_khung(tho(mot_vat(im, dac, hop[i])), "giua")))
        meta[id_] = (fps, "day", chan, False, f"nguon/{ten}.webp vật [{i}], khung thở vẽ code")
    for id_, (ds, fps, neo, chan, mo) in vat_code.items():
        muc.append((id_, dong_khung(ds, "giua")))
        meta[id_] = (fps, neo, chan, mo, "code")
    at, vi_tri = xep_atlas(muc)
    bang = {}
    for id_, ds in muc:
        fps, neo, chan, mo, nguon_ = meta[id_]
        h, w = ds[0].shape[:2]
        n = [w // 2, h - 1] if neo == "day" else [w // 2, neo]
        bang[id_] = {"file": "vat.png", "khung": vi_tri[id_], "fps": fps, "neo": n, "chan": chan, "mo": mo, "nguon": nguon_}
    for id_, ds, m in chep:
        muc.append((id_, ds))
    if chep:
        at, vi_tri = xep_atlas(muc)
        for id_ in bang:
            bang[id_]["khung"] = vi_tri[id_]
        for id_, ds, m in chep:
            bang[id_] = dict({"file": "vat.png", "khung": vi_tri[id_]}, **{k: v for k, v in m.items() if k not in ("file", "khung")})
    return at, bang, muc


def ghi_atlas(thu_muc, at, bang):
    thu_muc.mkdir(parents=True, exist_ok=True)
    Image.fromarray(at).save(thu_muc / "vat.png", optimize=True)
    (thu_muc / "vat.json").write_text(json.dumps(bang, ensure_ascii=False, indent=1), encoding="utf-8")


def lay_thu_vien(ids):
    """Lấy vật thư viện theo id: [(id, các khung RGBA, mục vat.json không có khung)], cắt từ map/thu-vien/vat.png."""
    bang = json.loads((THU_VIEN / "vat.json").read_text(encoding="utf-8"))
    at = np.array(Image.open(THU_VIEN / "vat.png").convert("RGBA"))
    ra = []
    for id_ in ids:
        v = bang[id_]
        ds = [at[y:y + h, x:x + w].copy() for x, y, w, h in v["khung"]]
        ra.append((id_, ds, {k: val for k, val in v.items() if k not in ("khung", "file")}))
    return ra


def gop_atlas(vat_rieng_muc, vat_rieng_bang, ids_thu_vien):
    """Atlas của một map: vật riêng (đã bắt lưới) cộng vật thư viện theo id, xếp lại một trang."""
    muc = list(vat_rieng_muc)
    meta = {k: {kk: vv for kk, vv in v.items() if kk not in ("khung", "file")} for k, v in vat_rieng_bang.items()}
    for id_, ds, m in lay_thu_vien(ids_thu_vien):
        muc.append((id_, ds))
        meta[id_] = dict(m, nguon=f"thư viện: {m['nguon']}")
    at, vi_tri = xep_atlas(muc)
    bang = {id_: dict({"file": "vat.png", "khung": vi_tri[id_]}, **meta[id_]) for id_, _ in muc}
    return at, bang


def chep_tu(thu_muc, ids, ghi_nguon):
    """Vật lấy nguyên pixel từ atlas `thu_muc` (vat.png, vat.json) theo id."""
    bang = json.loads((thu_muc / "vat.json").read_text(encoding="utf-8"))
    at = np.array(Image.open(thu_muc / "vat.png").convert("RGBA"))
    ra = []
    for id_ in ids:
        v = bang[id_]
        ds = [at[y:y + h, x:x + w].copy() for x, y, w, h in v["khung"]]
        ra.append((id_, ds, dict(v, nguon=f"{ghi_nguon}: {v['nguon']}")))
    return ra


def main():
    at, bang, _ = dung_atlas(VAT_AI, VAT_CODE, giu=THU_VIEN, chep=chep_tu(BEN_ONG_BA, VAT_TU_BEN_ONG_BA, "chép từ ben-ong-ba"))
    ghi_atlas(THU_VIEN, at, bang)
    print("thu-vien/vat.png", at.shape[1], "x", at.shape[0], "vật", len(bang))
    for id_, v in bang.items():
        print(f"  {id_}: {v['khung'][0][2]}x{v['khung'][0][3]} x{len(v['khung'])}")


if __name__ == "__main__":
    main()
