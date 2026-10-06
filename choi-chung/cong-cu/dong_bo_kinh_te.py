"""Đồng bộ số liệu kinh tế máy chủ (tai-lieu/thiet-ke/kinh-te-may-chu.md) từ các du-lieu.json của repo.

Ghi bảng public.kt_du_lieu (mỗi khoá một jsonb) và public.kt_troi_doi (lịch Trời đổi 2 năm tới, chạy đúng hàm JS luotTroiDoi của
game/troi-doi.js qua choi-chung/cong-cu/xuat_luat.mjs). Hằng số luật câu lấy từ game/luat-cau.js, game/bac-hiem.js (node).
Chạy lại mỗi khi đổi sinh-vat, vat-pham, npc, choi-chung/du-lieu.json, ảnh cá trong cảnh (nhan-vat/anh/rig.json) hoặc nước của map.

Token quản trị: cong-cu-chung/supabase_quan_tri.py. Cần node trên PATH.
Chạy: python choi-chung/cong-cu/dong_bo_kinh_te.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import CHOI_CHUNG, MAP, NHAN_VAT, NPC, SINH_VAT, VAT_PHAM  # noqa: E402
from supabase_quan_tri import sql  # noqa: E402

TRUONG_LOAI = ["hiem", "map", "nuoc", "cm", "gia", "hiemHon", "troiDoi", "kieu", "suKien", "conNuoc", "le", "goi", "nhom", "kyVat",
               "gioCau"]
BO_NPC = ["noi", "keChuyen", "noiLe", "tp", "vai"]


def doc(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


def gon(o: dict) -> dict:
    """Bỏ trường null/false/rỗng: SQL coi thiếu khoá là không có (e -> 'le' is null)."""
    return {k: v for k, v in o.items() if v not in (None, False, "", [], {})}


def jsonb(v) -> str:
    s = json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    assert "$kt$" not in s
    return f"$kt${s}$kt$::jsonb"


def hang_js(ten: str, ma: str) -> int:
    """Số nguyên `const TEN = n;` trong mã JS (giờ đổi ngày việc của game/nhiem-vu.js), để máy chủ không chép tay."""
    m = re.search(rf"^const {ten} = (\d+);", ma, re.M)
    assert m, ten
    return int(m.group(1))


def viec(npc: dict) -> dict:
    """Mọi việc của npc/du-lieu.json đúng thứ tự file (nhiem-vu.js TAT_CA): bốc việc ngày và thứ tự chuỗi cần thứ tự này, mà
    jsonb của khoá 'npc' không giữ thứ tự khoá. Kèm giờ đổi ngày việc, số việc mỗi ngày."""
    ma = (Path(__file__).resolve().parents[2] / "game" / "nhiem-vu.js").read_text(encoding="utf-8")
    ds = [gon({"id": v["id"], "npc": k, **{a: v.get(a) for a in ("loai", "dieuKien", "thuong", "an", "le", "dip", "danhHieuDem")}})
          for k, n in npc.items() for v in n.get("nhiemVu", [])]
    return {"ds": ds, "gioVn": hang_js("GIO_VN", ma), "gioDoi": hang_js("GIO_DOI", ma), "soNgay": hang_js("SO_VIEC_NGAY", ma)}


def main() -> None:
    sv, vp, npc, cc = doc(SINH_VAT / "du-lieu.json"), doc(VAT_PHAM / "du-lieu.json"), doc(NPC / "du-lieu.json"), doc(CHOI_CHUNG / "du-lieu.json")
    anh = set(doc(NHAN_VAT / "anh" / "rig.json")["ca"])
    loai = {}
    for i, s in sv.items():
        l = gon({k: s.get(k) for k in TRUONG_LOAI})
        if not (s.get("cm") and s["cm"][1]):
            l.pop("cm", None)
        if i in anh:
            l["anh"] = True
        loai[i] = l
    maps = sorted({s["map"] for s in sv.values()})
    nuoc_map, npc_map = {}, {}
    for m in maps:
        p = MAP / m / f"{m}.json"
        if not p.exists():
            continue
        j = doc(p)
        nuoc_map[m] = sorted({n["loai"] for n in j.get("nuoc", []) if n.get("loai")})
        for n in j.get("npc", []):
            npc_map[n["id"]] = m
    ra = subprocess.run(["node", str(CHOI_CHUNG / "cong-cu" / "xuat_luat.mjs"), "1", "730"], capture_output=True, text=True,
                        encoding="utf-8", check=True)
    luat = json.loads(ra.stdout)
    du = {
        "loai": loai,
        "npc": {k: {a: b for a, b in v.items() if a not in BO_NPC} for k, v in npc.items()},
        "nuocMap": nuoc_map,
        "npcMap": npc_map,
        "viec": viec(npc),
        "hang": luat["hang"],
        **{f"vp.{k}": v for k, v in vp.items()},
        **{k: cc[k] for k in ("suKien", "conNuoc", "troiDoi", "leHoi")},
        # map đang mở lấy từ DUONG.maps của game/du-lieu.js (xuat_luat.mjs), không ghi tay lần nữa trong JSON
        "kinhTe": {**cc["kinhTe"], "mapMo": luat["mapMo"]},
    }
    cau = "".join(f"insert into public.kt_du_lieu (khoa, du) values ('{k}', {jsonb(v)}) "
                  "on conflict (khoa) do update set du = excluded.du, luc = now();\n" for k, v in du.items())
    cau += f"delete from public.kt_du_lieu where khoa not in ({', '.join(repr(k) for k in du)});"
    sql(cau)
    hang = luat["troiDoi"]
    lo = [hang[i:i + 3000] for i in range(0, len(hang), 3000)]
    sql("delete from public.kt_troi_doi;")
    for l in lo:
        sql("insert into public.kt_troi_doi (map, bao_truoc, bat_dau, ket_thuc, kieu) values "
            + ", ".join(f"('{m}', {a}, {b}, {c}, '{k}')" for m, a, b, c, k in l) + ";")
    kq = sql("select (select count(*) from public.kt_du_lieu) d, (select count(*) from public.kt_troi_doi) t")[0]
    print(f"kt_du_lieu {kq['d']} khoá ({len(loai)} loài, {sum(1 for l in loai.values() if l.get('anh'))} có ảnh), "
          f"kt_troi_doi {kq['t']} lượt, nước: {nuoc_map}")


if __name__ == "__main__":
    main()
