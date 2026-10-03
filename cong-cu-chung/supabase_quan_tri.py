"""Gọi Management API của Supabase (project xom-cau) cho các script dựng: chạy SQL, đặt cấu hình Auth.

Token quản trị: biến SUPABASE_ACCESS_TOKEN, không có thì lấy token Supabase CLI đã đăng nhập trong Windows Credential
Manager ("Supabase CLI:supabase"). Token không in ra, không ghi ra file. Ref project lấy từ choi-chung/du-lieu.json (mayChu.url).
"""
from __future__ import annotations

import ctypes
import json
import os
import sys
import urllib.request

from duong_dan import CHOI_CHUNG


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


def du_lieu_choi_chung() -> dict:
    return json.loads((CHOI_CHUNG / "du-lieu.json").read_text(encoding="utf-8"))


def ref() -> str:
    return du_lieu_choi_chung()["mayChu"]["url"].split("//")[1].split(".")[0]


def goi(method: str, duong: str, than: dict | None = None):
    """Gọi https://api.supabase.com/v1/projects/<ref><duong>; trả JSON (hoặc None nếu không có thân)."""
    req = urllib.request.Request(
        f"https://api.supabase.com/v1/projects/{ref()}{duong}", method=method,
        data=json.dumps(than).encode() if than is not None else None,
        headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        noi_dung = r.read().decode()
    return json.loads(noi_dung) if noi_dung else None


def sql(cau: str):
    return goi("POST", "/database/query", {"query": cau})
