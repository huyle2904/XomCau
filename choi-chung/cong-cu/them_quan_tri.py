"""Cấp hoặc thu quyền trang quản trị (quan-tri/) cho một tài khoản game, chạy bằng quyền DB qua Management API.

    python choi-chung/cong-cu/them_quan_tri.py <ten-tai-khoan> [ghi chú]
    python choi-chung/cong-cu/them_quan_tri.py --xoa <ten-tai-khoan>
    python choi-chung/cong-cu/them_quan_tri.py --ds

Tra uid theo tên trong rieng.tai_khoan rồi ghi rieng.quan_tri. Token quản trị: cong-cu-chung/supabase_quan_tri.py.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from supabase_quan_tri import sql  # noqa: E402


def ten_hop_le(ten: str) -> str:
    ten = ten.strip().lower()
    if not re.fullmatch(r"[a-z0-9_]{3,24}", ten):
        sys.exit(f"Tên không hợp lệ: {ten!r}")
    return ten


def main() -> None:
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "--ds":
        for r in sql("select t.ten, q.ghi_chu, q.luc from rieng.quan_tri q left join rieng.tai_khoan t on t.nguoi = q.uid order by q.luc"):
            print(r["ten"], r["ghi_chu"] or "", r["luc"])
        return
    if a[0] == "--xoa":
        ten = ten_hop_le(a[1])
        r = sql(f"delete from rieng.quan_tri q using rieng.tai_khoan t where t.nguoi = q.uid and t.ten = '{ten}' returning t.ten")
        print(f"Đã thu quyền {ten}" if r else f"{ten} không có quyền quản trị")
        return
    ten = ten_hop_le(a[0])
    ghi_chu = " ".join(a[1:]).replace("'", "''")[:200]
    r = sql(f"""insert into rieng.quan_tri (uid, ghi_chu) select t.nguoi, nullif('{ghi_chu}', '') from rieng.tai_khoan t where t.ten = '{ten}'
              on conflict (uid) do update set ghi_chu = excluded.ghi_chu returning uid""")
    if not r:
        sys.exit(f"Không có tài khoản tên {ten}")
    print(f"Đã cấp quyền quản trị cho {ten} ({r[0]['uid']})")


if __name__ == "__main__":
    main()
