"""Ghi nhan-vat/anh/rig.json: mục `ca` (sinh vật giơ tay trong cảnh, diễn viên mềm) theo sinh-vat/du-lieu.json.

python nhan-vat/cong-cu/xuat_ca.py

Chạy lại sau khi thêm hoặc sửa sinh vật (tên, cm, `dung.rongCanh`); ảnh trong cảnh sinh-vat/anh/canh/<id>.png do
sinh-vat/cong-cu/xuat_the.py dựng. Nhân vật là pixel B (dung_pixel.py, anh/pixel/rig-pixel.json), không nằm trong file này.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import NHAN_VAT, SINH_VAT  # noqa: E402


def doc_ca():
    """id -> tên file ảnh trong cảnh, tên, cỡ cm nhỏ nhất, lớn nhất (rác là [0, 0]), rộng trong cảnh (px thế giới)."""
    du_lieu = json.loads((SINH_VAT / "du-lieu.json").read_text(encoding="utf-8"))
    return {ten: {"anh": f"{ten}.png", "ten": v["ten"], "cm": list(v["cm"] or (0, 0)), "rong": v["dung"]["rongCanh"]}
            for ten, v in du_lieu.items()}


if __name__ == "__main__":
    ra = NHAN_VAT / "anh" / "rig.json"
    ra.write_text(json.dumps({"ca": doc_ca()}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("xong:", ra)
