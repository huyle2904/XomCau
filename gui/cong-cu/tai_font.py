"""Tải font Google về gui/font/ để game không chờ fonts.googleapis.com lúc mở trang (CSS @import chặn cả script).

Lấy CSS css2 của Google (UA Chrome để có woff2), giữ subset latin, latin-ext, vietnamese, tải từng woff2 về gui/font/,
ghi gui/font/font.css trỏ tới file tại chỗ (game/tokens.css @import file này). Chạy lại khi đổi họ font hay độ đậm.

    python gui/cong-cu/tai_font.py
"""
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import GUI

CSS2 = ("https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;600;700;800"
        "&family=Nunito:wght@600;700;800;900&family=Be+Vietnam+Pro:wght@400;500;600;700;800&display=swap")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
GIU = {"latin", "latin-ext", "vietnamese"}
THU_MUC = GUI / "font"


def lay(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
        return r.read()


def main() -> None:
    css = lay(CSS2).decode("utf-8")
    THU_MUC.mkdir(exist_ok=True)
    for f in THU_MUC.glob("*.woff2"):
        f.unlink()
    ra = ["/* Dựng bởi gui/cong-cu/tai_font.py từ Google Fonts (SIL Open Font License), đừng sửa tay. */"]
    da_tai: dict[str, str] = {}
    for subset, khoi in re.findall(r"/\* ([a-z-]+) \*/\s*(@font-face \{.*?\})", css, re.S):
        if subset not in GIU:
            continue
        ho = re.search(r"font-family: '([^']+)'", khoi).group(1)
        dam = re.search(r"font-weight: (\d+)", khoi).group(1)
        url = re.search(r"url\((https://[^)]+\.woff2)\)", khoi).group(1)
        if url not in da_tai:
            # Google gộp nhiều độ đậm vào một file biến thiên: cùng url thì dùng lại file
            ten = f"{ho.lower().replace(' ', '-')}-{subset}-{dam}.woff2"
            (THU_MUC / ten).write_bytes(lay(url))
            da_tai[url] = ten
        ra.append(f"/* {subset} */\n" + khoi.replace(url, da_tai[url]))
    (THU_MUC / "font.css").write_text("\n".join(ra) + "\n", encoding="utf-8")
    tong = sum(f.stat().st_size for f in THU_MUC.glob("*.woff2"))
    print(f"{len(da_tai)} file woff2, {tong // 1024} KB, {len(ra) - 1} @font-face -> {THU_MUC / 'font.css'}")


if __name__ == "__main__":
    main()
