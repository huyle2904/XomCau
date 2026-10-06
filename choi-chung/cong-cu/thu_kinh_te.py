"""So phân bố chọn loài của máy chủ (rieng.kt_chon_loai) với game/luat-cau.js chonLoai, và gieo đủ mọi map, loại nước.

Mỗi ngữ cảnh (map, loại nước, mồi, quăng đẹp, trời đổi) bốc N lần ở mỗi bên; báo khoảng cách biến thiên toàn phần (TVD) và
lệch lớn nhất của một loài tính theo độ lệch chuẩn của bốc mẫu (z). Hai bên cùng luật thì z thường dưới 3 (nhiều ngữ cảnh, nhiều
loài nên đôi lúc gần 4 là nhiễu); lệch luật thật cho z lớn và lặp lại khi chạy lại ngữ cảnh đó với N lớn hơn.
Rồi gọi rieng.kt_gieo ở mọi map, mọi loại nước (giờ máy chủ, không vé): loài trả về phải thuộc map hoặc lễ, không null.
Chạy lại sau khi sửa luật ở game/luat-cau.js hay migration kinh tế.
Chạy: python choi-chung/cong-cu/thu_kinh_te.py [N] [lọc tên ngữ cảnh]
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import CHOI_CHUNG, SINH_VAT  # noqa: E402
from supabase_quan_tri import sql  # noqa: E402

JS = str(CHOI_CHUNG / "cong-cu" / "thu_kinh_te.mjs")


def chay(*args: str, vao: str | None = None) -> str:
    return subprocess.run(["node", JS, *args], input=vao, capture_output=True, text=True, encoding="utf-8", check=True).stdout


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    loc = sys.argv[2] if len(sys.argv) > 2 else ""
    ngu = [c for c in json.loads(chay("ngu-canh")) if loc in c["ten"]]
    js = json.loads(chay("js", str(n), vao=json.dumps(ngu)))
    xau = 0
    for c in ngu:
        moi = f"$j${json.dumps(c['moi'])}$j$::jsonb" if c["moi"] else "null"
        q = (f"select x, count(*) so from (select rieng.kt_chon_loai($j${json.dumps(c['ds'])}$j$::jsonb, {moi}, "
             f"$j${json.dumps(c['can'])}$j$::jsonb, {'true' if c['dep'] else 'false'}) x from generate_series(1, {n})) y group by x")
        sv = {r["x"]: r["so"] for r in sql(q)}
        a = js[c["ten"]]
        ids = set(a) | set(sv)
        tvd = sum(abs(a.get(i, 0) - sv.get(i, 0)) for i in ids) / (2 * n)
        zi = {i: abs(a.get(i, 0) - sv.get(i, 0)) / max(1, a.get(i, 0) + sv.get(i, 0)) ** 0.5 for i in ids}
        lech = max(ids, key=zi.get)
        dat = zi[lech] < 4.5
        xau += not dat
        print(f"{'OK ' if dat else 'LECH'} {c['ten']:<44} TVD {tvd:.3f}  z lớn nhất {zi[lech]:.1f} "
              f"({lech}: JS {a.get(lech, 0)} / SQL {sv.get(lech, 0)})")
    if loc:
        sys.exit(1 if xau else 0)
    sv_loai = json.loads((SINH_VAT / "du-lieu.json").read_text(encoding="utf-8"))
    nuoc_map = sql("select du from public.kt_du_lieu where khoa = 'nuocMap'")[0]["du"]
    for m, ds in nuoc_map.items():
        for nuoc in ds:
            kq = sql("select (rieng.kt_gieo(row(gen_random_uuid(), 'thu', 0, 1, 0, 100, '{\"canCo\":[\"can-tre\"]}', null, now(), now())"
                     f"::public.kt_nguoi, '{m}', '{nuoc}', false, null, '{{}}', null, '{{\"hiemTroLen\":1}}')).loai "
                     "from generate_series(1, 200)")
            ra = {r["loai"] for r in kq}
            sai = [i for i in ra if i is None or sv_loai.get(i, {}).get("map") not in (m, "le-hoi")]
            xau += bool(sai)
            print(f"{'OK ' if not sai else 'SAI'} gieo {m}/{nuoc}: {len(ra)} loài khác nhau{(' sai: ' + str(sai)) if sai else ''}")
    sys.exit(1 if xau else 0)


if __name__ == "__main__":
    main()
