"""Đồng bộ bảng public.loai_ca trên Supabase từ sinh-vat/du-lieu.json (nguồn duy nhất của dữ liệu loài).

Bảng "cá to nhất hôm nay" (choi-chung/README.md) chỉ nhận con cá có loài đúng map và cỡ cm trong khoảng của loài; máy chủ
không đọc được file JSON của repo nên giữ một bản cỡ cm theo loài ở bảng loai_ca. Chạy lại mỗi khi thêm, bỏ loài hoặc đổi cỡ.
Rác (không có cm) không vào bảng. Loài bị bỏ khỏi dữ liệu thì xoá khỏi bảng (kỷ lục của loài đó xoá theo).

Token quản trị: biến SUPABASE_ACCESS_TOKEN, không có thì lấy token Supabase CLI đã đăng nhập trong Windows Credential
Manager ("Supabase CLI:supabase"). Token không in ra, không ghi ra file.

Chạy: python choi-chung/cong-cu/dong_bo_loai_ca.py
"""
from __future__ import annotations

import ctypes
import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import CHOI_CHUNG, SINH_VAT  # noqa: E402


def token() -> str:
    if os.environ.get("SUPABASE_ACCESS_TOKEN"):
        return os.environ["SUPABASE_ACCESS_TOKEN"]
    from ctypes import wintypes as wt

    class CRED(ctypes.Structure):
        _fields_ = [("Flags", wt.DWORD), ("Type", wt.DWORD), ("TargetName", wt.LPWSTR), ("Comment", wt.LPWSTR),
                    ("LastWritten", wt.FILETIME), ("CredentialBlobSize", wt.DWORD),
                    ("CredentialBlob", ctypes.POINTER(ctypes.c_byte)), ("Persist", wt.DWORD),
                    ("AttributeCount", wt.DWORD), ("Attributes", ctypes.c_void_p), ("TargetAlias", wt.LPWSTR),
                    ("UserName", wt.LPWSTR)]

    p = ctypes.POINTER(CRED)()
    if not ctypes.WinDLL("advapi32").CredReadW("Supabase CLI:supabase", 1, 0, ctypes.byref(p)):
        sys.exit("Không có SUPABASE_ACCESS_TOKEN và chưa đăng nhập Supabase CLI")
    blob = ctypes.string_at(p.contents.CredentialBlob, p.contents.CredentialBlobSize)
    return blob.decode("utf-8").strip()


def main() -> None:
    sv = json.loads((SINH_VAT / "du-lieu.json").read_text(encoding="utf-8"))
    may_chu = json.loads((CHOI_CHUNG / "du-lieu.json").read_text(encoding="utf-8"))["mayChu"]
    ref = may_chu["url"].split("//")[1].split(".")[0]
    hang = [(i, s["map"], int(s["cm"][0]), int(s["cm"][1])) for i, s in sv.items() if s.get("cm") and s["cm"][1]]
    gia_tri = ", ".join(f"('{i}', '{m}', {a}, {b})" for i, m, a, b in hang)
    ids = ", ".join(f"'{i}'" for i, *_ in hang)
    sql = (
        f"insert into public.loai_ca (id, map, cm_min, cm_max) values {gia_tri} "
        "on conflict (id) do update set map = excluded.map, cm_min = excluded.cm_min, cm_max = excluded.cm_max; "
        f"delete from public.loai_ca where id not in ({ids}); "
        "select count(*) as so from public.loai_ca;"
    )
    req = urllib.request.Request(
        f"https://api.supabase.com/v1/projects/{ref}/database/query", method="POST",
        data=json.dumps({"query": sql}).encode(),
        headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        kq = json.loads(r.read().decode())
    print(f"{len(hang)} loài có cỡ cm -> loai_ca ({kq[0]['so']} dòng)")


if __name__ == "__main__":
    main()
