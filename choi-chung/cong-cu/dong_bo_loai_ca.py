"""Đồng bộ bảng public.loai_ca trên Supabase từ sinh-vat/du-lieu.json (nguồn duy nhất của dữ liệu loài).

Bảng "cá to nhất hôm nay" (choi-chung/README.md) chỉ nhận con cá có loài đúng map và cỡ cm trong khoảng của loài; loa toàn xóm
chỉ nhận loài Huyền Thoại trở lên (cột hiem). Máy chủ không đọc được file JSON của repo nên giữ một bản cỡ cm và bậc hiếm theo
loài ở bảng loai_ca. Chạy lại mỗi khi thêm, bỏ loài hoặc đổi cỡ, đổi bậc.
Rác (không có cm) không vào bảng. Loài bị bỏ khỏi dữ liệu thì xoá khỏi bảng (kỷ lục của loài đó xoá theo).

Token quản trị: cong-cu-chung/supabase_quan_tri.py (biến SUPABASE_ACCESS_TOKEN hoặc token Supabase CLI trong Windows
Credential Manager); token không in ra, không ghi ra file.

Chạy: python choi-chung/cong-cu/dong_bo_loai_ca.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import SINH_VAT  # noqa: E402
from supabase_quan_tri import sql  # noqa: E402


def main() -> None:
    sv = json.loads((SINH_VAT / "du-lieu.json").read_text(encoding="utf-8"))
    hang = [(i, s["map"], int(s["cm"][0]), int(s["cm"][1]), s["hiem"]) for i, s in sv.items() if s.get("cm") and s["cm"][1]]
    gia_tri = ", ".join(f"('{i}', '{m}', {a}, {b}, '{h}')" for i, m, a, b, h in hang)
    ids = ", ".join(f"'{i}'" for i, *_ in hang)
    kq = sql(
        f"insert into public.loai_ca (id, map, cm_min, cm_max, hiem) values {gia_tri} "
        "on conflict (id) do update set map = excluded.map, cm_min = excluded.cm_min, cm_max = excluded.cm_max, "
        "hiem = excluded.hiem; "
        f"delete from public.loai_ca where id not in ({ids}); "
        "select count(*) as so from public.loai_ca;"
    )
    print(f"{len(hang)} loài có cỡ cm -> loai_ca ({kq[0]['so']} dòng)")


if __name__ == "__main__":
    main()
