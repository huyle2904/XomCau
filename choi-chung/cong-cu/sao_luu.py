"""Sao lưu dữ liệu người chơi của máy chủ Xóm Câu (choi-chung/README.md mục Sao lưu và khôi phục).

Dump dữ liệu (không schema) các bảng public, rieng và auth.users, auth.identities bằng COPY qua psycopg, ghi file SQL dạng psql
(`COPY ... FROM stdin` + setval) nén gzip ở NGOÀI repo: ~/.xomcau/sao-luu/YYYY-MM-DD.sql.gz, giữ 14 bản mới nhất, log ngắn ở
~/.xomcau/sao-luu/nhat-ky.txt. Máy không có Docker (supabase db dump cần) hay pg_dump nên dùng psycopg.
Bỏ bảng tạm, thống kê: cho_ngoi, nhip_dang_nhap, loi_js, su_kien_choi.

    python choi-chung/cong-cu/sao_luu.py                         # sao lưu hôm nay
    python choi-chung/cong-cu/sao_luu.py --khoi-phuc FILE.sql.gz --xoa-truoc --dong-y   # khôi phục (xoá dữ liệu hiện có)
    python choi-chung/cong-cu/sao_luu.py --khoi-phuc FILE.sql.gz --xoa-truoc --thu --dong-y   # thử rồi rollback
Mật khẩu DB đọc từ ~/.xomcau/supabase-db-password.txt, không in ra.
"""
from __future__ import annotations

import argparse
import datetime as dt
import gzip
import json
import re
import sys
from pathlib import Path

import psycopg

BI_MAT = Path.home() / ".xomcau"
THU_MUC = BI_MAT / "sao-luu"
GIU = 14
BO = {"public.cho_ngoi", "rieng.nhip_dang_nhap", "public.loi_js", "public.su_kien_choi"}
THEM = ["auth.users", "auth.identities"]


def ket_noi() -> psycopg.Connection:
    cfg = json.loads((BI_MAT / "supabase.json").read_text(encoding="utf-8"))
    return psycopg.connect(
        host=f"aws-0-{cfg['region']}.pooler.supabase.com", port=5432, dbname="postgres",
        user=f"postgres.{cfg['projectRef']}", password=(BI_MAT / "supabase-db-password.txt").read_text().strip(),
        sslmode="require", connect_timeout=30,
    )


def ghi_log(dong: str) -> None:
    THU_MUC.mkdir(parents=True, exist_ok=True)
    with (THU_MUC / "nhat-ky.txt").open("a", encoding="utf-8") as f:
        f.write(f"{dt.datetime.now():%Y-%m-%d %H:%M:%S} {dong}\n")


def ds_bang(cur) -> list[str]:
    cur.execute("""select n.nspname || '.' || c.relname from pg_class c join pg_namespace n on n.oid = c.relnamespace
                   where c.relkind = 'r' and n.nspname in ('public', 'rieng') order by 1""")
    return [r[0] for r in cur.fetchall() if r[0] not in BO] + THEM


def sao_luu() -> Path:
    THU_MUC.mkdir(parents=True, exist_ok=True)
    ra = THU_MUC / f"{dt.date.today():%Y-%m-%d}.sql.gz"
    tam = ra.with_suffix(".tam")
    dem = {}
    with ket_noi() as cn, cn.cursor() as cur, gzip.open(tam, "wb") as f:
        cur.execute("set transaction isolation level repeatable read, read only")
        f.write(f"-- Xóm Câu sao lưu dữ liệu {dt.datetime.now():%Y-%m-%d %H:%M}. Khôi phục: choi-chung/README.md\n".encode())
        f.write(b"SET session_replication_role = replica;\n")
        for bang in ds_bang(cur):
            sch, ten = bang.split(".")
            cur.execute("""select a.attname, pg_get_serial_sequence(%s, a.attname) from pg_attribute a
                           where a.attrelid = %s::regclass and a.attnum > 0 and not a.attisdropped and a.attgenerated = ''
                           order by a.attnum""", (bang, bang))
            cot = cur.fetchall()
            ten_cot = ", ".join(f'"{c}"' for c, _ in cot)
            f.write(f'\nCOPY "{sch}"."{ten}" ({ten_cot}) FROM stdin;\n'.encode())
            n = 0
            with cur.copy(f'COPY "{sch}"."{ten}" ({ten_cot}) TO STDOUT') as cp:
                for khoi in cp:
                    f.write(khoi)
                    n += bytes(khoi).count(b"\n")
            f.write(b"\\.\n")
            for c, seq in cot:
                if seq:
                    f.write(f"SELECT setval('{seq}', coalesce((SELECT max(\"{c}\") FROM \"{sch}\".\"{ten}\"), 0) + 1, false);\n".encode())
            dem[bang] = n
    tam.replace(ra)
    cu = sorted(THU_MUC.glob("????-??-??.sql.gz"))[:-GIU]
    for p in cu:
        p.unlink()
    tom = ", ".join(f"{k.split('.')[1]} {v}" for k, v in dem.items() if v)
    ghi_log(f"ok {ra.name} {ra.stat().st_size // 1024} KB, xoá {len(cu)} bản cũ; {tom}")
    return ra


def khoi_phuc(file: Path, xoa_truoc: bool, thu: bool = False) -> None:
    noi_dung = gzip.open(file, "rt", encoding="utf-8").read()
    khoi = re.split(r"^(COPY .+ FROM stdin;)\n", noi_dung, flags=re.M)
    bang = re.findall(r'^COPY ("[^"]+"\."[^"]+")', noi_dung, flags=re.M)
    with ket_noi() as cn, cn.cursor() as cur:
        cur.execute("SET session_replication_role = replica")
        if xoa_truoc:
            cur.execute("truncate table " + ", ".join(bang) + " cascade")
        for i in range(1, len(khoi), 2):
            du, sau = khoi[i + 1].split("\\.\n", 1)
            with cur.copy(khoi[i].rstrip(";").replace(" FROM stdin", " FROM STDIN")) as cp:
                cp.write(du)
            for lenh in sau.strip().splitlines():
                if lenh.startswith("SELECT setval"):
                    cur.execute(lenh)
        if thu:
            cur.execute("select count(*) from public.ban_luu")
            n = cur.fetchone()[0]
            cn.rollback()
            print(f"Thử khôi phục {len(bang)} bảng từ {file} được (ban_luu {n} dòng), đã rollback, DB không đổi")
            return
        cn.commit()
    ghi_log(f"khôi phục {file.name}: {len(bang)} bảng")
    print(f"Đã khôi phục {len(bang)} bảng từ {file}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--khoi-phuc", type=Path)
    ap.add_argument("--xoa-truoc", action="store_true", help="truncate các bảng có trong bản sao lưu trước khi nạp")
    ap.add_argument("--dong-y", action="store_true", help="bắt buộc khi khôi phục (ghi vào DB thật)")
    ap.add_argument("--thu", action="store_true", help="khôi phục trong một giao dịch rồi rollback (kiểm file)")
    a = ap.parse_args()
    if a.khoi_phuc:
        if not a.dong_y:
            sys.exit("Khôi phục ghi thẳng vào DB thật: chạy lại với --dong-y")
        khoi_phuc(a.khoi_phuc, a.xoa_truoc, a.thu)
        return
    try:
        p = sao_luu()
        print(f"Đã sao lưu {p}")
    except Exception as e:  # lịch chạy lúc 3h: ghi log để biết lần nào hỏng
        ghi_log(f"LỖI {type(e).__name__}: {str(e)[:200]}")
        raise


if __name__ == "__main__":
    main()
