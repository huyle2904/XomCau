"""Đặt khoá chung giữa trigger loa (pg_net) và Worker xom-cau-realtime: sinh khoá ngẫu nhiên 256 bit, đặt secret LOA_KHOA cho
Worker (wrangler secret put, khoá qua stdin) rồi ghi Vault 'rt_loa_khoa' và URL Worker 'rt_url' (từ thoiGianThuc.url trong
choi-chung/du-lieu.json). Chạy lại để đổi khoá; khoá không in ra, không ghi ra file. Cần wrangler đã đăng nhập và token
Supabase CLI (cong-cu-chung/supabase_quan_tri.py).

    python choi-chung/cong-cu/dat_khoa_rt.py
"""
import secrets
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import CHOI_CHUNG  # noqa: E402
import supabase_quan_tri as qt  # noqa: E402


def ghi_vault(ten: str, gia_tri: str) -> None:
    g = gia_tri.replace("'", "''")
    qt.sql(
        f"select vault.update_secret(id, '{g}') from vault.secrets where name = '{ten}';"
        f"select vault.create_secret('{g}', '{ten}') where not exists (select 1 from vault.secrets where name = '{ten}');"
    )


def main() -> None:
    url = qt.du_lieu_choi_chung()["thoiGianThuc"]["url"].replace("wss://", "https://", 1).rstrip("/")
    khoa = secrets.token_hex(32)
    subprocess.run("npx --yes wrangler@latest secret put LOA_KHOA", input=khoa, text=True, check=True, shell=True,
                   cwd=CHOI_CHUNG / "cloudflare", stdout=subprocess.DEVNULL)
    ghi_vault("rt_url", url)
    ghi_vault("rt_loa_khoa", khoa)
    print(f"Đã đặt LOA_KHOA cho Worker và Vault rt_url={url}, rt_loa_khoa")


if __name__ == "__main__":
    main()
