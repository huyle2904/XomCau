"""Đường dẫn các thư mục phần của repo, dùng chung cho mọi script Python.

Script ở thư mục <phần>/cong-cu/ thêm cong-cu-chung vào sys.path một lần rồi import:

    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
    from duong_dan import SINH_VAT, NHAN_VAT

Không tự tính parents[n] tới gốc repo ở chỗ khác.
"""

from pathlib import Path

GOC = Path(__file__).resolve().parents[1]

GAME = GOC / "game"
NHAN_VAT = GOC / "nhan-vat"
NPC = GOC / "npc"
SINH_VAT = GOC / "sinh-vat"
VAT_PHAM = GOC / "vat-pham"
MAP = GOC / "map"
GUI = GOC / "gui"
CHOI_CHUNG = GOC / "choi-chung"
CONG_CU_CHUNG = GOC / "cong-cu-chung"
TAI_LIEU = GOC / "tai-lieu"
ANH_CHUAN = TAI_LIEU / "anh-chuan"
