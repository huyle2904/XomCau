"""Vẽ sơ đồ phác thảo layout map (khối màu có nhãn, nhìn từ trên xuống) từ map/phac-thao/<id>.json ra <id>.png.

Phác thảo là bước duyệt bố cục trước khi dựng map thật (AGENTS.md mục 7); đơn vị là ô của lưới map (1 ô = 1 pixel nhân
vật, người cao khoảng 57 ô, một màn 960x540 ô). Chạy: python ve_phac_thao.py <id> [...]

Định dạng JSON:
- id, ten, phuDe, co [rộng, cao] (ô), nen (khoá màu phủ cả map), man [x, y] (góc trên trái khung một màn để soi).
- hinh: danh sách hình vẽ theo thứ tự, mỗi hình có "mau" (khoá trong MAU) và một trong các dạng:
  rect [x0, y0, x1, y1] (thêm "bo": bán kính bo góc), elip [cx, cy, rx, ry], dagiac [[x, y], ...],
  duong [[x, y], ...] với "rong" (nét dày, đầu tròn), cay [[x, y, r], ...] (tán cây tròn có viền).
  Tuỳ chọn: "nhan" (chữ trong hộp trắng ở giữa hình hoặc ở "o" [x, y]), "dut" (viền nét đứt).
- cau: vùng câu, mỗi vùng {kieu, mau (hex), soCho, nhom, duong: [[[x, y], ...], ...]} vẽ thành dải màu dọc mép nước.
- npc [{ten, o: [x, y]}], song [{ten, o}] (con vật, chuyển động nền: tam giác trắng), cong [{nhan, rect}],
  spawn [x, y], ghiChu [{tieuDe, dong: [...]}] (cột chú giải bên phải).
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import MAP  # noqa: E402

PHAC_THAO = MAP / "phac-thao"
MAU = {  # khoá: (màu, chú giải)
    "co": ("#8FD16A", "Cỏ, công viên"),
    "cay": ("#3E8E41", "Cây, rừng (chặn mép)"),
    "gach": ("#EBCDA4", "Gạch lát, phố đi bộ"),
    "da-lat": ("#D9D2C3", "Quảng trường đá"),
    "dat": ("#D9A066", "Lối đất"),
    "dat-do": ("#C9693F", "Đường đất đỏ bazan"),
    "cay-nho": ("#6DBE4B", "Cây bóng mát (liễu, sấu, thông lẻ)"),
    "lau": ("#CFD67E", "Lau sậy ven nước"),
    "sen": ("#6FBF8E", "Sen, súng trên nước"),
    "nuoc": ("#5BC2EE", "Nước"),
    "sau": ("#2E8FD0", "Nước sâu"),
    "go": ("#A0703C", "Cầu, bến gỗ (đi được)"),
    "son": ("#D9443A", "Cầu son (đi được)"),
    "thep": ("#6FA3B5", "Cầu thép (đi được)"),
    "da": ("#BDB5A6", "Đá phẳng (đi được)"),
    "vach": ("#7C6F63", "Vách đá (chặn)"),
    "nha": ("#F2C14E", "Nhà, cửa hàng"),
    "nha-phu": ("#E8B4A0", "Nhà nền (không vào)"),
    "hoa": ("#F3A5C8", "Vườn hoa"),
    "ruong": ("#B7DC5C", "Luống, vườn trồng"),
    "rao": ("#8A5A2B", "Hàng rào"),
    "cat": ("#F2DC9B", "Bãi cát"),
}
VIEN = (63, 46, 43)
CHU = (42, 26, 20)
GIAY = (251, 243, 226)
TIM = (142, 68, 200)
FONT = "C:/Windows/Fonts/segoeui.ttf"
FONT_DAM = "C:/Windows/Fonts/segoeuib.ttf"


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font(n, dam=False):
    return ImageFont.truetype(FONT_DAM if dam else FONT, n)


class Ve:
    def __init__(self, d, k, ox, oy, rong_px):
        self.d, self.k, self.ox, self.oy, self.rong_px = d, k, ox, oy, rong_px

    def p(self, x, y):
        return (self.ox + x * self.k, self.oy + y * self.k)

    def nhan(self, txt, x, y, mau_chu=CHU, nen=(255, 255, 255), co=15, dam=True):
        """Chữ trong hộp, tâm ở (x, y) ô; hộp luôn nằm trong bề ngang map."""
        f = font(co, dam)
        cx, cy = self.p(x, y)
        w = self.d.textlength(txt, font=f)
        cx = min(max(cx, self.ox + w / 2 + 6), self.ox + self.rong_px - w / 2 - 6)
        h = co + 6
        self.d.rounded_rectangle((cx - w / 2 - 5, cy - h / 2, cx + w / 2 + 5, cy + h / 2), 5, fill=nen, outline=(120, 100, 90))
        self.d.text((cx - w / 2, cy - h / 2 + 1), txt, font=f, fill=mau_chu)


def ve_dut(d, pts, mau, w=3, dai=10):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(L // dai))
        for i in range(0, n, 2):
            a, b = i / n, min(1, (i + 1) / n)
            d.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), fill=mau, width=w)


def ve(id_):
    s = json.loads((PHAC_THAO / f"{id_}.json").read_text(encoding="utf-8"))
    W, H = s["co"]
    k = min(1280 / W, 1000 / H)
    lx, tren, cot = 40, 110, 470
    rong = int(lx + W * k + 30 + cot)
    cao = int(max(tren + H * k + 70, 1000))
    im = Image.new("RGB", (rong, cao + 600), GIAY)
    d = ImageDraw.Draw(im)
    v = Ve(d, k, lx, tren, W * k)
    d.rectangle((*v.p(0, 0), *v.p(W, H)), fill=hex_rgb(MAU[s["nen"]][0]))
    dung = [s["nen"]]
    nhan_sau = []
    for h in s["hinh"]:
        m = hex_rgb(MAU[h["mau"]][0])
        if h["mau"] not in dung:
            dung.append(h["mau"])
        tam = None
        if "rect" in h:
            x0, y0, x1, y1 = h["rect"]
            box = (*v.p(x0, y0), *v.p(x1, y1))
            if h.get("bo"):
                d.rounded_rectangle(box, h["bo"] * k, fill=m, outline=VIEN, width=2)
            else:
                d.rectangle(box, fill=m, outline=VIEN, width=2)
            tam = ((x0 + x1) / 2, (y0 + y1) / 2)
        elif "elip" in h:
            cx, cy, rx, ry = h["elip"]
            d.ellipse((*v.p(cx - rx, cy - ry), *v.p(cx + rx, cy + ry)), fill=m, outline=VIEN, width=2)
            tam = (cx, cy)
        elif "dagiac" in h:
            pts = [v.p(x, y) for x, y in h["dagiac"]]
            d.polygon(pts, fill=m, outline=VIEN, width=2)
            tam = (sum(p[0] for p in h["dagiac"]) / len(pts), sum(p[1] for p in h["dagiac"]) / len(pts))
        elif "duong" in h:
            pts = [v.p(x, y) for x, y in h["duong"]]
            r = h["rong"] * k
            d.line(pts, fill=m, width=int(r), joint="curve")
            for x, y in pts:
                d.ellipse((x - r / 2, y - r / 2, x + r / 2, y + r / 2), fill=m)
            tam = h["duong"][len(pts) // 2]
        elif "cay" in h:
            for x, y, r in h["cay"]:
                d.ellipse((*v.p(x - r, y - r), *v.p(x + r, y + r)), fill=m, outline=(36, 80, 40), width=2)
        if h.get("dut") and "rect" in h:
            x0, y0, x1, y1 = h["rect"]
            ve_dut(d, [v.p(x0, y0), v.p(x1, y0), v.p(x1, y1), v.p(x0, y1)], (255, 255, 255))
        if h.get("nhan"):
            nhan_sau.append((h["nhan"], *(h.get("o") or tam)))
    # vùng câu: dải màu dọc mép nước
    for vc in s.get("cau", []):
        m = hex_rgb(vc["mau"])
        for duong in vc["duong"]:
            pts = [v.p(x, y) for x, y in duong]
            d.line(pts, fill=VIEN, width=int(16 * k) + 4, joint="curve")
            d.line(pts, fill=m, width=int(16 * k), joint="curve")
    # cắt hình tràn ra ngoài map (hồ, tán cây sát mép), rồi mới kẻ thước và đặt chữ
    (mx0, my0), (mx1, my1) = v.p(0, 0), v.p(W, H)
    for box in ((0, 0, rong, my0 - 1), (0, my1 + 1, rong, cao + 600), (0, 0, mx0 - 1, cao + 600), (mx1 + 1, 0, rong, cao + 600)):
        d.rectangle(box, fill=GIAY)
    d.rectangle((mx0, my0, mx1, my1), outline=VIEN, width=2)
    d.text((lx, 22), s["ten"], font=font(34, True), fill=CHU)
    d.text((lx, 66), s["phuDe"], font=font(17), fill=(107, 84, 67))
    # thước
    for x in range(0, W + 1, 200):
        X, _ = v.p(x, 0)
        d.text((X - 10, tren - 22), str(x), font=font(12), fill=(107, 84, 67))
    for y in range(0, H + 1, 200):
        _, Y = v.p(0, y)
        d.text((4, Y - 8), str(y), font=font(12), fill=(107, 84, 67))
    for txt, x, y in nhan_sau:
        v.nhan(txt, x, y)
    for c in s.get("cong", []):
        x0, y0, x1, y1 = c["rect"]
        d.rectangle((*v.p(x0, y0), *v.p(x1, y1)), fill=(214, 184, 240), outline=TIM, width=3)
        v.nhan(c["nhan"], *(c.get("o") or ((x0 + x1) / 2, y0 - 18 / k)), mau_chu=(90, 30, 140), nen=(240, 225, 255))
    for a in s.get("song", []):
        x, y = v.p(*a["o"])
        d.polygon([(x, y - 9), (x - 8, y + 6), (x + 8, y + 6)], fill=(255, 255, 255), outline=CHU)
        v.nhan(a["ten"], a["o"][0], a["o"][1] + 22 / k, co=13, dam=False)
    for n in s.get("npc", []):
        x, y = v.p(*n["o"])
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=TIM, outline=(255, 255, 255), width=2)
        v.nhan(n["ten"], n["o"][0], n["o"][1] - 24 / k, mau_chu=(90, 30, 140), nen=(240, 225, 255), co=13)
    if s.get("spawn"):
        x, y = v.p(*s["spawn"])
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(230, 60, 50), outline=(255, 255, 255), width=3)
        d.line((x - 7, y, x + 7, y), fill=(255, 255, 255), width=3)
        d.line((x, y - 7, x, y + 7), fill=(255, 255, 255), width=3)
        v.nhan("spawn người mới tới", s["spawn"][0], s["spawn"][1] + 26 / k, mau_chu=(170, 30, 30), co=13)
    if s.get("man"):
        x, y = s["man"]
        ve_dut(d, [v.p(x, y), v.p(x + 960, y), v.p(x + 960, y + 540), v.p(x, y + 540)], (220, 40, 40), w=3, dai=12)
        v.nhan("một màn 960x540 ô", x + 110, y + 540 - 18, mau_chu=(200, 30, 30), co=13)
    # thước tỉ lệ
    x0, y0 = v.p(0, H)
    d.rectangle((x0, y0 + 18, x0 + 200 * k, y0 + 26), fill=CHU)
    d.text((x0 + 200 * k + 10, y0 + 12), "200 ô (người cao 57 ô; đứng cách mép nước tới 30 ô là câu được)", font=font(14), fill=CHU)
    # cột chú giải
    cx = int(lx + W * k + 30)
    y = tren - 10
    d.text((cx, y), "Chú giải", font=font(22, True), fill=CHU)
    y += 34
    for kh in dung:
        d.rectangle((cx, y + 2, cx + 26, y + 18), fill=hex_rgb(MAU[kh][0]), outline=VIEN)
        d.text((cx + 36, y), MAU[kh][1], font=font(15), fill=CHU)
        y += 23
    d.ellipse((cx + 5, y + 2, cx + 21, y + 18), fill=TIM)
    d.text((cx + 36, y), "NPC có việc làm, bán hàng", font=font(15), fill=CHU)
    y += 23
    d.polygon([(cx + 13, y + 1), (cx + 5, y + 17), (cx + 21, y + 17)], fill=(255, 255, 255), outline=CHU)
    d.text((cx + 36, y), "Con vật, chuyển động nền", font=font(15), fill=CHU)
    y += 23
    d.rectangle((cx, y + 2, cx + 26, y + 18), fill=(214, 184, 240), outline=TIM, width=2)
    d.text((cx + 36, y), "Cổng sang map khác", font=font(15), fill=CHU)
    y += 34
    cau = s.get("cau", [])
    if cau:
        tong = sum(c["soCho"] for c in cau)
        d.text((cx, y), f"Vùng câu: khoảng {tong} chỗ, {len(cau)} kiểu", font=font(20, True), fill=CHU)
        y += 30
        for c in cau:
            d.rectangle((cx, y + 4, cx + 26, y + 16), fill=hex_rgb(c["mau"]), outline=VIEN)
            d.text((cx + 36, y), f"{c['kieu']} (~{c['soCho']})", font=font(15, True), fill=CHU)
            y += 20
            d.text((cx + 36, y), c["nhom"], font=font(13), fill=(107, 84, 67))
            y += 22
        y += 8
    for g in s.get("ghiChu", []):
        d.text((cx, y), g["tieuDe"], font=font(15, True), fill=CHU)
        y += 21
        for dong in g["dong"]:
            d.text((cx, y), dong, font=font(14), fill=CHU)
            y += 19
        y += 6
    ra = PHAC_THAO / f"{id_}.png"
    im = im.crop((0, 0, rong, max(cao, y + 20)))
    im.save(ra, optimize=True)
    print(ra, im.size)


if __name__ == "__main__":
    for a in sys.argv[1:]:
        ve(a)
