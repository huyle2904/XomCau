"""Dựng thú cưng mềm (4 loài) và phương tiện mềm (8 xe) từ nguồn vẽ mềm trong git (mốc 09b4d32~1),
chạy qua pipeline xu_ly_mem.py (khử quầng viền, áp LUT ánh nắng ấm đồng tông Bãi Biển, thu premultiplied Lanczos,
đóng gói atlas PNG + JSON riêng cho chế độ vẽ mềm, cập nhật ảnh thẻ sắc nét).

Ra:
- vat-pham/anh/thu-cung-mem/<id>.png + thu-cung-mem.json
- vat-pham/anh/xe-mem/<id>.png + xe-mem.json
- vat-pham/anh/the/<id>.webp + vat-pham/anh/the-bong/<id>.webp (cập nhật ảnh thẻ mịn cho 4 thú + 8 xe)
- vat-pham/xem/soat-thu-xe-mem.png (ảnh duyệt tổng hợp)

Chạy: python vat-pham/cong-cu/dung_mem_vp.py
"""
from __future__ import annotations

import io
import json
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import GOC, VAT_PHAM  # noqa: E402
import xu_ly_mem as M  # noqa: E402

REV = "09b4d32~1"
RA_THU = VAT_PHAM / "anh" / "thu-cung-mem"
RA_XE = VAT_PHAM / "anh" / "xe-mem"
THE = VAT_PHAM / "anh" / "the"
THE_BONG = VAT_PHAM / "anh" / "the-bong"
XEM = VAT_PHAM / "xem" / "soat-thu-xe-mem.png"

# Mật độ atlas mềm: 4 px ảnh mỗi ô map (sắc nét tới 200% zoom / DPR 3 điện thoại, có mipmap)
K_MEM = 4.0
TU_THE_THU = ("di-0", "di-1", "ngoi", "nam", "xin", "vui")
HUONG_THU = ("xuong", "trai", "len")


def doc_git_vp():
    """Đọc du-lieu.json và toàn bộ PNG mềm của thu-cung/ và xe/ ở mốc REV."""
    tar = subprocess.run(
        ["git", "-C", str(GOC), "archive", REV, "vat-pham/du-lieu.json", "vat-pham/anh/thu-cung", "vat-pham/anh/xe"],
        check=True,
        capture_output=True,
    ).stdout
    du, anh = None, {}
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        for m in t.getmembers():
            if not m.isfile():
                continue
            data = t.extractfile(m).read()
            if m.name == "vat-pham/du-lieu.json":
                du = json.loads(data)
            elif m.name.endswith(".png"):
                anh[m.name] = Image.open(io.BytesIO(data)).convert("RGBA")
    return du, anh


def xu_ly_sprite_mem(im: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """Làm sạch rác, khử quầng viền, áp LUT ánh nắng ấm Bãi Biển, thu premultiplied Lanczos."""
    arr = np.array(im.convert("RGBA"))
    arr = M.bo_cham_vun(arr, ti_le_min=0.004, dt_min=16)
    arr = M.khử_quang_vien(arr)
    arr = M.ap_lut_nang_am(arr, cuong_do_am=0.88, bong_cheo=0.72)
    return M.thu_premul(arr, max(2, target_w), max(2, target_h))


def luu_the(im: Image.Image, id_: str, max_canh: int = 384) -> None:
    """Xuất ảnh thẻ mềm sắc nét (the/<id>.webp) và bóng chưa mở (the-bong/<id>.webp)."""
    arr, _ = M.cat_sat(np.array(im.convert("RGBA")), le=4)
    h, w = arr.shape[:2]
    sc = min(1.0, max_canh / max(w, h))
    out = M.thu_premul(arr, round(w * sc), round(h * sc))
    THE.mkdir(parents=True, exist_ok=True)
    THE_BONG.mkdir(parents=True, exist_ok=True)
    out.save(THE / f"{id_}.webp", "WEBP", quality=92, alpha_quality=100, method=6)
    # Bóng mục chưa mở: màu #16262C, alpha nhân 235/255
    b = np.array(out)
    b[..., 0] = 0x16
    b[..., 1] = 0x26
    b[..., 2] = 0x2C
    b[..., 3] = np.round(b[..., 3].astype(np.float32) * (235.0 / 255.0)).astype(np.uint8)
    Image.fromarray(b, "RGBA").save(THE_BONG / f"{id_}.webp", "WEBP", quality=92, alpha_quality=100, method=6)


def dong_goi_1(items: list[tuple[str, Image.Image]], dem: int = 6, max_w: int = 2048):
    """Đóng gói các mảnh vào 1 trang atlas gọn, trả (atlas_im, {khoa: [x, y, w, h]})."""
    items = sorted(items, key=lambda kv: (-kv[1].height, kv[0]))
    x = y = row_h = 0
    pos = {}
    used_w = 0
    for k, im in items:
        if x > 0 and x + im.width + 2 * dem > max_w:
            x = 0
            y += row_h + dem
            row_h = 0
        pos[k] = (x + dem, y + dem, im.width, im.height)
        x += im.width + dem
        used_w = max(used_w, x + dem)
        row_h = max(row_h, im.height)
    H = y + row_h + dem
    W = min(max_w, max(64, used_w))
    cv = Image.new("RGBA", (W, max(64, H)), (0, 0, 0, 0))
    khung = {}
    for k, im in items:
        px, py, w, h = pos[k]
        cv.alpha_composite(im, (px, py))
        khung[k] = [px, py, w, h]
    return cv, khung


def dung_thu(du: dict, anh: dict[str, Image.Image]):
    """Dựng 4 atlas thú cưng mềm (K_MEM = 4 px/ô)."""
    if RA_THU.exists():
        shutil.rmtree(RA_THU)
    RA_THU.mkdir(parents=True)
    meta = {"pxMoiO": K_MEM, "loai": {}}
    preview = []
    for p in du["banDongHanh"]:
        pid = p["id"]
        cao_o = float(p["hinh"]["caoO"])
        # Đo chiều cao ảnh gốc ở khung ngồi hướng xuống để giữ nhất quán tỉ lệ giữa mọi tư thế
        ref_key = f"vat-pham/anh/thu-cung/{pid}/ngoi-xuong.png"
        ref_im = anh[ref_key]
        ref_arr, _ = M.cat_sat(np.array(ref_im), le=2)
        px_per_src = (cao_o * K_MEM) / max(1, ref_arr.shape[0])

        items = []
        neo_map = {}
        for tt in TU_THE_THU:
            for hg in HUONG_THU:
                key = f"vat-pham/anh/thu-cung/{pid}/{tt}-{hg}.png"
                if key not in anh:
                    continue
                raw = anh[key]
                arr, _ = M.cat_sat(np.array(raw), le=4)
                tw = max(4, round(arr.shape[1] * px_per_src))
                th = max(4, round(arr.shape[0] * px_per_src))
                sp = xu_ly_sprite_mem(Image.fromarray(arr, "RGBA"), tw, th)
                # Neo đất: đáy khung, ngang theo trung vị 15% hàng dưới cùng (giữa hai chân)
                sa = np.array(sp)[..., 3] > 30
                h_, w_ = sa.shape
                ys_bot, xs_bot = np.where(sa[max(0, int(h_ * 0.85)):, :])
                cx = float(np.median(xs_bot)) if len(xs_bot) else w_ / 2.0
                ox, oy = -round(cx), -h_
                k_name = f"{tt}/{hg}"
                items.append((k_name, sp))
                neo_map[k_name] = (ox, oy)
                if tt == "ngoi" and hg == "xuong":
                    # Ảnh thẻ sắc nét từ ảnh gốc đã áp LUT (không thu nhỏ quá bé)
                    the_sp = xu_ly_sprite_mem(Image.fromarray(arr, "RGBA"), arr.shape[1], arr.shape[0])
                    luu_the(the_sp, pid)
                    preview.append((pid, the_sp))

        atlas_im, khung_xy = dong_goi_1(items, dem=6)
        atlas_im.save(RA_THU / f"{pid}.png", optimize=True)
        khung_out = {}
        for tt in TU_THE_THU:
            khung_out[tt] = {}
            for hg in HUONG_THU:
                k_name = f"{tt}/{hg}"
                if k_name in khung_xy:
                    x, y, w, h = khung_xy[k_name]
                    ox, oy = neo_map[k_name]
                    khung_out[tt][hg] = [x, y, w, h, ox, oy]
            # Chéo xuống / chéo lên dùng hướng ngang (trai) mượt
            if "trai" in khung_out[tt]:
                khung_out[tt]["xuong-trai"] = khung_out[tt]["trai"]
                khung_out[tt]["len-trai"] = khung_out[tt]["trai"]
        meta["loai"][pid] = {"anh": f"vat-pham/anh/thu-cung-mem/{pid}.png", "khung": khung_out}
        print(f"  thú {pid}: {len(items)} khung -> {atlas_im.size}")

    (RA_THU / "thu-cung-mem.json").write_text(json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return preview


def dung_xe(du: dict, anh: dict[str, Image.Image]):
    """Dựng 8 atlas phương tiện mềm (K_MEM = 4 px/ô, giữ đủ lớp sau, lớp trước che người lái và trục bánh)."""
    if RA_XE.exists():
        shutil.rmtree(RA_XE)
    RA_XE.mkdir(parents=True)
    meta = {"pxMoiO": K_MEM, "xe": {}}
    preview = []
    for x in du["xe"]:
        xid = x["id"]
        items = []
        huong_meta = {}
        for hg, d in x["huong"].items():
            # Tỉ lệ px atlas (K_MEM px/ô) trên px nguồn gốc: d["o"] là [rộng ô, cao ô], d["anh"] là [w nguồn, h nguồn]
            src_w, src_h = d["anh"]
            o_w, o_h = d["o"]
            sc_x = (o_w * K_MEM) / max(1, src_w)
            sc_y = (o_h * K_MEM) / max(1, src_h)
            sc = 0.5 * (sc_x + sc_y)
            neo_x, neo_y = d["neo"]

            def them_file(f_path: str, khoa: str):
                if not f_path or f_path not in anh:
                    return None
                im = anh[f_path]
                arr = np.array(im)
                sub, (x0, y0) = M.cat_sat(arr, le=3)
                tw = max(4, round(sub.shape[1] * sc))
                th = max(4, round(sub.shape[0] * sc))
                sp = xu_ly_sprite_mem(Image.fromarray(sub, "RGBA"), tw, th)
                ox = round((x0 - neo_x) * sc)
                oy = round((y0 - neo_y) * sc)
                items.append((khoa, sp))
                return (khoa, ox, oy, sp.width, sp.height)

            # Lớp sau: thân xe gốc (file đầy đủ hoặc than)
            f_sau = d.get("file") if not d.get("truoc") else (d.get("file") or d.get("than"))
            sau_info = them_file(f_sau, f"{hg}/sau")
            truoc_info = them_file(d.get("truoc"), f"{hg}/truoc") if d.get("truoc") else None
            # Bánh rời để xoay mượt lúc chạy (nếu có)
            banh_info = []
            for bi, b in enumerate(d.get("banh") or []):
                bf = b.get("file")
                if bf and bf in anh:
                    bi_res = them_file(bf, f"{hg}/banh{bi}")
                    if bi_res:
                        tx, ty = b["tam"]
                        rx, ry = b["banKinh"]
                        banh_info.append({
                            "khoa": bi_res[0],
                            "ox": bi_res[1],
                            "oy": bi_res[2],
                            "tam": [round((tx - neo_x) * sc, 2), round((ty - neo_y) * sc, 2)],
                            "r": round(max(rx, ry) * sc, 2),
                        })

            if hg == "xuong-trai" and d.get("file") in anh:
                im_the = xu_ly_sprite_mem(anh[d["file"]], anh[d["file"]].width, anh[d["file"]].height)
                luu_the(im_the, xid)
                preview.append((xid, im_the))

            huong_meta[hg] = {
                "co": [round(o_w * K_MEM), round(o_h * K_MEM)],
                "sau_ref": sau_info,
                "truoc_ref": truoc_info,
                "banh_ref": banh_info,
                "ngoi": [round((d["ngoi"][0] - neo_x) * sc, 2), round((d["ngoi"][1] - neo_y) * sc, 2)],
                "tay": [round((d["tay"][0] - neo_x) * sc, 2), round((d["tay"][1] - neo_y) * sc, 2)] if d.get("tay") else None,
            }

        atlas_im, khung_xy = dong_goi_1(items, dem=6)
        atlas_im.save(RA_XE / f"{xid}.png", optimize=True)
        huong_out = {}
        for hg, hm in huong_meta.items():
            def pack_k(ref):
                if not ref:
                    return None
                k, ox, oy, _, _ = ref
                ax, ay, aw, ah = khung_xy[k]
                return [ax, ay, aw, ah, ox, oy]

            huong_out[hg] = {
                "co": hm["co"],
                "sau": pack_k(hm["sau_ref"]),
                "truoc": pack_k(hm["truoc_ref"]),
                "ngoi": hm["ngoi"],
                "tay": hm["tay"],
            }
        meta["xe"][xid] = {
            "anh": f"vat-pham/anh/xe-mem/{xid}.png",
            "anNguoi": bool(x.get("anNguoi")),
            "huong": huong_out,
        }
        print(f"  xe {xid}: {len(items)} mảnh -> {atlas_im.size}")

    (RA_XE / "xe-mem.json").write_text(json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return preview


def main():
    print("Đang đọc thú cưng và xe mềm từ git 09b4d32~1...")
    du, anh = doc_git_vp()
    p_thu = dung_thu(du, anh)
    p_xe = dung_xe(du, anh)

    # Ảnh duyệt tổng hợp 4 thú + 8 xe mềm
    tat = p_thu + p_xe
    cols, o = 4, 240
    rows = (len(tat) + cols - 1) // cols
    cv = Image.new("RGBA", (cols * o + 20, rows * o + 40), (242, 234, 218, 255))
    dr = ImageDraw.Draw(cv)
    for i, (tid, im) in enumerate(tat):
        c, r = i % cols, i // cols
        x0, y0 = 10 + c * o, 15 + r * o
        sc = min((o - 36) / max(1, im.width), (o - 52) / max(1, im.height))
        sp = M.thu_premul(im, round(im.width * sc), round(im.height * sc))
        cv.alpha_composite(sp, (x0 + (o - sp.width) // 2, y0 + (o - 28 - sp.height) // 2))
        dr.text((x0 + 16, y0 + o - 26), tid, fill=(63, 46, 43, 255))
    XEM.parent.mkdir(parents=True, exist_ok=True)
    cv.save(XEM)
    print(f"Hoàn tất! Ảnh duyệt -> {XEM}")


if __name__ == "__main__":
    main()
