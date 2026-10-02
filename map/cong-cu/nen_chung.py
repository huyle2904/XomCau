"""Phần chung của các script dựng map v2 (map/cong-cu/dung_<map>.py): vẽ nền trên lưới ô, bóng đổ, đa giác,
ghép cảnh duyệt, cắt mảnh nền.

Mỗi map giữ phần riêng (hình dạng, bến, cầu, ruộng...) trong script của nó và kế thừa `NenGoc`.
Nhãn ô: mọi map dùng chung `CO = 0`, `DAT = 1`; nhãn khác do map tự khai.
Mọi hàm có hạt ngẫu nhiên cố định, nên dựng lại ra đúng từng pixel.
"""
import cv2
import numpy as np
from PIL import Image

from chung import M

CO, DAT = 0, 1
O = 16  # ô nền 16x16 cho túm cỏ, cụm hoa


def mau(h):
    return M(h)


def lam_mo(h, w, buoc, hat):
    """Nhiễu thấp tần 0..1 cỡ (h, w), mắt lưới `buoc` ô."""
    r = np.random.default_rng(hat).random((h // buoc + 3, w // buoc + 3)).astype(np.float32)
    im = Image.fromarray(r).resize(((w // buoc + 3) * buoc, (h // buoc + 3) * buoc), Image.BICUBIC)
    a = np.array(im)[:h, :w]
    return (a - a.min()) / (a.max() - a.min() + 1e-9)


def gan4(m):
    """Ô có ít nhất một ô kề (4 hướng) thuộc mặt nạ m."""
    p = np.pad(m, 1)
    return p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]


class NenGoc:
    """Ảnh nền RGB vẽ thẳng trên lưới ô theo bảng nhãn `lab`."""

    def __init__(s, lab, hat, chi_tiet):
        s.lab = lab
        s.H, s.W = lab.shape
        s.hat = hat
        s.chi_tiet = chi_tiet
        s.rgb = np.zeros((s.H, s.W, 3), np.uint8)
        s.rng = np.random.default_rng(hat)
        s.dem = {}  # đếm chi tiết nền đã vẽ, để báo cáo

    def dem_them(s, ten, k=1):
        s.dem[ten] = s.dem.get(ten, 0) + k

    def la(s, y, x, *nhan):
        return 0 <= y < s.H and 0 <= x < s.W and s.lab[y, x] in nhan

    def dat(s, x, y, h, *chi_tren):
        if 0 <= y < s.H and 0 <= x < s.W and (not chi_tren or s.lab[y, x] in chi_tren):
            s.rgb[y, x] = mau(h)

    def co(s, ria):
        """Cỏ 3 tông (dải `ria` ở mép map sẫm hơn), vệt lá, túm cỏ, cụm hoa, đốm sáng tối, bụi cỏ nhỏ, hoa lẻ."""
        H, W, HAT, CT = s.H, s.W, s.hat, s.chi_tiet
        n1 = lam_mo(H, W, 40, HAT + 2)
        n2 = lam_mo(H, W, 13, HAT + 3)
        g = s.lab == CO
        s.rgb[g] = mau("#77C947")
        s.rgb[g & (n1 > 0.82)] = mau("#81D327")
        s.rgb[g & (n1 < 0.2)] = mau("#60BC29")
        s.rgb[g & ria] = mau("#60BC29")
        s.rgb[g & ria & (n2 > 0.62)] = mau("#49A836")
        # vệt lá cỏ 2 ô (sẫm dưới, sáng trên)
        r = s.rng.random((H, W))
        vet = g & (r < 0.03)
        vet[0] = False
        ys, xs = np.where(vet)
        for y, x in zip(ys, xs):
            if s.lab[y - 1, x] == CO:
                toi = tuple(s.rgb[y, x]) == tuple(mau("#60BC29"))
                s.rgb[y, x] = mau("#49A836" if toi else "#60BC29")
                s.rgb[y - 1, x] = mau("#77C947" if toi else "#98D83E")
        # túm cỏ, cụm hoa theo ô 16x16
        tum = [
            [(1, 0, "#98D83E"), (0, 1, "#49A836"), (2, 1, "#49A836"), (1, 1, "#60BC29")],
            [(0, 0, "#98D83E"), (0, 1, "#49A836")],
            [(0, 0, "#49A836"), (2, 0, "#49A836"), (1, 1, "#49A836"), (1, 0, "#98D83E")],
            [(1, 0, "#ACE223"), (0, 1, "#60BC29"), (1, 1, "#49A836"), (2, 1, "#60BC29"), (3, 0, "#98D83E"), (3, 1, "#49A836")],
        ]
        for ty in range(0, H, O):
            for tx in range(0, W, O):
                for _ in range(s.rng.integers(*CT["tum"])):
                    x, y = tx + s.rng.integers(0, O - 3), ty + s.rng.integers(0, O - 2)
                    if s.lab[min(y + 1, H - 1), x] != CO:
                        continue
                    for dx, dy, h in tum[s.rng.integers(0, len(tum))]:
                        s.dat(x + dx, y + dy, h, CO)
                    s.dem_them("túm cỏ")
                if n2[min(ty + 8, H - 1), min(tx + 8, W - 1)] > 0.66 and s.rng.random() < CT["cum_hoa"]:
                    x, y = tx + s.rng.integers(1, O - 2), ty + s.rng.integers(1, O - 2)
                    canh, tam = [("#F6F2E8", "#F7E82A"), ("#F586BA", "#F9D78A"), ("#F7E82A", "#E7AC1F")][s.rng.integers(0, 3)]
                    if all(s.la(y + dy, x + dx, CO) for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]):
                        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                            s.dat(x + dx, y + dy, canh)
                        s.dat(x, y, tam)
                        s.dat(x, y + 2, "#49A836", CO)
                        s.dem_them("cụm hoa")
        r = np.random.default_rng(HAT + 101)
        # đốm sáng, đốm tối 3-5 ô
        for _ in range(int(g.sum() / CT["dom"])):
            y, x = int(r.integers(1, H - 3)), int(r.integers(1, W - 3))
            if not g[y, x]:
                continue
            s.dem_them("đốm sáng tối")
            sang = r.random() < 0.5
            for dy, dx in [(0, 0), (0, 1), (1, 0), (1, 1), (0, 2)][: int(r.integers(3, 6))]:
                s.dat(x + dx, y + dy, "#81D327" if sang else "#60BC29", CO)
        # bụi cỏ nhỏ: khóm lá tròn, chân sẫm, ngọn sáng, có khi có hoa
        for ty in range(0, H, 16):
            for tx in range(0, W, 16):
                if r.random() > CT["bui_co"]:
                    continue
                cx, cy = tx + int(r.integers(3, 13)), ty + int(r.integers(4, 13))
                rr = int(r.integers(3, 6))
                o_dat = [(cx + dx, cy + dy) for dy in range(-rr, 2) for dx in range(-rr, rr + 1)
                         if dx * dx / (rr * rr) + dy * dy / (rr * rr * 0.6) <= 1]
                if not all(0 <= x < W and 0 <= y < H and s.lab[y, x] == CO for x, y in o_dat):
                    continue
                s.dem_them("bụi cỏ nhỏ")
                for x, y in o_dat:
                    d = y - cy
                    h = "#309533" if d >= 0 else ("#49A836" if d >= -rr // 2 else "#60BC29")
                    if (x + y) % 3 == 0 and d < -1:
                        h = "#98D83E"
                    s.dat(x, y, h)
                for x, y in o_dat:
                    if (x, y + 1) not in o_dat:
                        s.dat(x, y + 1, "#247920", CO)
                if r.random() < 0.35:
                    hx, hy = cx + int(r.integers(-rr + 1, rr)), cy - int(r.integers(1, rr))
                    s.dat(hx, hy, ["#F6F2E8", "#F586BA", "#F7E82A"][int(r.integers(0, 3))])
        # hoa lẻ 1 ô
        for _ in range(int(g.sum() / CT["hoa_le"])):
            y, x = int(r.integers(1, H - 2)), int(r.integers(1, W - 2))
            if s.lab[y, x] == CO and s.lab[y + 1, x] == CO:
                s.dem_them("hoa lẻ")
                s.dat(x, y, ["#F6F2E8", "#F586BA", "#F7E82A", "#B2E7F7"][int(r.integers(0, 4))])
                s.dat(x, y + 1, "#49A836")

    def dat_loi(s):
        """Lối đất: 2 tông, sỏi, viền tối 1 ô sát cỏ, túm cỏ lấn ra mép."""
        H, W = s.H, s.W
        n = lam_mo(H, W, 6, s.hat + 4)
        d = s.lab == DAT
        s.rgb[d] = mau("#E5A14D")
        s.rgb[d & (n > 0.74)] = mau("#F1B274")
        for _ in range(int(d.sum() / s.chi_tiet["soi"])):
            y, x = s.rng.integers(1, H - 1), s.rng.integers(1, W - 2)
            if s.lab[y, x] == DAT and s.lab[y, x + 1] == DAT:
                s.dem_them("sỏi")
                k = s.rng.integers(0, 4)
                if k == 0:
                    s.dat(x, y, "#C68236")
                elif k == 1:
                    s.dat(x, y, "#B49871")
                    s.dat(x + 1, y, "#B49871")
                    s.dat(x, y - 1, "#F9D78A", DAT)
                elif k == 2:
                    s.dat(x, y, "#F9D78A")
                else:
                    s.dat(x, y, "#C68236")
                    s.dat(x + 1, y, "#F1B274", DAT)
        p = np.pad(s.lab, 1, constant_values=255)
        sat_co = np.zeros_like(d)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            sat_co |= p[1 + dy:H + 1 + dy, 1 + dx:W + 1 + dx] == CO
        s.rgb[d & sat_co] = mau("#C68236")
        ys, xs = np.where(d & sat_co)
        for i in s.rng.choice(len(ys), len(ys) // 9, replace=False):
            y, x = ys[i], xs[i]
            s.dat(x, y, "#60BC29")
            s.dat(x, y - 1, "#98D83E", DAT, CO)

    def bo(s, nuoc, khong, bun):
        """Bờ nước nhìn chéo: mặt đứng bờ đất 2 ô phía trên mặt nước, mép trái phải, vệt sáng dưới; mép cỏ, đất sát nước.
        `khong`: ô không có mặt đứng bờ (đá, cầu, ván); `bun`: ô nước màu bùn (vũng)."""
        H, W = s.H, s.W
        dat_cao = ~nuoc
        for y in range(H):
            for x in range(W):
                if not nuoc[y, x]:
                    continue
                vung = bun[y, x]
                if y >= 1 and dat_cao[y - 1, x] and not khong[y - 1, x]:
                    s.rgb[y, x] = mau("#A66E3C")
                elif y >= 2 and dat_cao[y - 2, x] and not khong[y - 2, x]:
                    s.rgb[y, x] = mau("#804F2B")
                elif y >= 3 and dat_cao[y - 3, x] and not khong[y - 3, x]:
                    s.rgb[y, x] = mau("#804F2B" if vung else "#098CD1")
                elif (x >= 1 and dat_cao[y, x - 1]) or (x < W - 1 and dat_cao[y, x + 1]):
                    s.rgb[y, x] = mau("#804F2B" if vung else "#3299C7")
                elif y < H - 1 and not nuoc[y + 1, x]:
                    s.rgb[y, x] = mau("#804F2B" if vung else "#B2E7F7")
        for y in range(H - 1):
            for x in range(W):
                if nuoc[y + 1, x] and s.lab[y, x] == CO:
                    s.rgb[y, x] = mau("#49A836")
                elif nuoc[y + 1, x] and s.lab[y, x] == DAT:
                    s.rgb[y, x] = mau("#C68236")
                elif y >= 1 and nuoc[y - 1, x] and s.lab[y, x] == CO:
                    s.rgb[y, x] = mau("#A66E3C")

    def gon_trang(s, nhan, so, y0, y1, xa_bo, dist, ten):
        """Gạch gợn trắng ngắn tĩnh trên ô nhãn `nhan`, cách bờ hơn `xa_bo` ô."""
        for _ in range(so):
            y, x = int(s.rng.integers(y0, y1)), int(s.rng.integers(4, s.W - 10))
            dai = int(s.rng.integers(4, 8))
            if all(s.la(y, x + i, nhan) for i in range(dai)) and dist[y, x] > xa_bo:
                s.dem_them(ten)
                for i in range(dai):
                    s.dat(x + i, y, "#B2E7F7" if i in (0, dai - 1) else "#F6F2E8")

    BONG = {"#77C947": "#60BC29", "#81D327": "#60BC29", "#60BC29": "#49A836", "#98D83E": "#60BC29", "#49A836": "#309533",
            "#ACE223": "#81D327", "#E5A14D": "#C68236", "#F1B274": "#E5A14D", "#C68236": "#A66E3C", "#F9D78A": "#F1B274",
            "#B49871": "#878378", "#F6F2E8": "#D7D5D4", "#F7E82A": "#E7AC1F", "#F586BA": "#F14E95", "#F0C254": "#E7AC1F",
            "#E7AC1F": "#C68236", "#309533": "#247920", "#247920": "#17773E"}

    def bong(s, x, y, rx, ry, tren=(CO, DAT), them=None):
        """Bóng đổ của vật: elip tối một bậc màu nền (không trong mờ), chỉ trên ô nhãn `tren`; `them` nối thêm cặp màu sáng -> tối."""
        bang = dict(s.BONG, **(them or {}))
        tra = {tuple(mau(k)): mau(v) for k, v in bang.items()}
        for yy in range(y - ry, y + ry + 1):
            for xx in range(x - rx, x + rx + 1):
                if 0 <= yy < s.H and 0 <= xx < s.W and ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 <= 1 and s.lab[yy, xx] in tren:
                    t = tra.get(tuple(s.rgb[yy, xx]))
                    if t is not None:
                        s.rgb[yy, xx] = t


# ---------------------------------------------------------------- dữ liệu, ảnh
def da_giac(mask, eps=1.0):
    """Đa giác ngoài và lỗ của từng vùng liền trong mặt nạ: [{"ngoai": [[x, y]...], "lo": [[[x, y]...]...]}]."""
    cs, hi = cv2.findContours(mask.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    out = []
    if hi is None:
        return out
    hi = hi[0]
    for i, c in enumerate(cs):
        if hi[i][3] != -1:
            continue
        ngoai = cv2.approxPolyDP(c, eps, True)[:, 0, :].tolist()
        lo = []
        j = hi[i][2]
        while j != -1:
            if cv2.contourArea(cs[j]) >= 4:
                lo.append(cv2.approxPolyDP(cs[j], eps, True)[:, 0, :].tolist())
            j = hi[j][0]
        if cv2.contourArea(c) >= 16:
            out.append({"ngoai": ngoai, "lo": lo})
    return out


def ghep_canh(nen, vat, vat_lib, atlas, con_vat=(), khung_so=0):
    """Ảnh cảnh duyệt: nền cộng vật và con vật (điểm đầu đường đi) xếp theo y chân."""
    im = Image.fromarray(nen).convert("RGBA")
    ds = [(o["y"], o["id"], o["x"], o.get("lat", False)) for o in vat]
    for cv_ in con_vat:
        ds.append((cv_["duong"][0][1], cv_["loai"], cv_["duong"][0][0], False))
    for y, id_, x, lat in sorted(ds, key=lambda t: t[0]):
        v = vat_lib[id_]
        fx, fy, fw, fh = v["khung"][khung_so % len(v["khung"])]
        sp = atlas.crop((fx, fy, fx + fw, fy + fh))
        nx, ny = v["neo"]
        if lat:
            sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
            nx = fw - 1 - nx
        X, Y = int(x - nx), int(y - ny)
        cx, cy = max(0, -X), max(0, -Y)
        if cx or cy:
            sp = sp.crop((cx, cy, fw, fh))
        im.alpha_composite(sp, (X + cx, Y + cy))
    return im


def dan_phang(rgb, ds, vat_lib, atlas):
    """Dán thẳng hình phẳng (lá sen, lục bình, cụm đá...) vào nền: ds = [(id, x, y, lật)]."""
    H, W = rgb.shape[:2]
    for id_, x, y, lat in ds:
        v = vat_lib[id_]
        fx, fy, fw, fh = v["khung"][0]
        sp = np.array(atlas.crop((fx, fy, fx + fw, fy + fh)))
        nx, ny = v["neo"]
        if lat:
            sp = sp[:, ::-1]
            nx = fw - 1 - nx
        x0, y0 = x - nx, y - ny
        ys, xs = np.where(sp[..., 3] > 0)
        ok = (ys + y0 >= 0) & (ys + y0 < H) & (xs + x0 >= 0) & (xs + x0 < W)
        rgb[ys[ok] + y0, xs[ok] + x0] = sp[ys[ok], xs[ok], :3]


def cat_manh(nen, thu_muc, tien_to="nen"):
    """Cắt nền thành mảnh tối đa 512x512 ô, ghi `<thu_muc>/<tien_to>-<cột>-<hàng>.png`; trả danh sách mảnh cho JSON."""
    H, W = nen.shape[:2]
    thu_muc.mkdir(parents=True, exist_ok=True)
    for f in thu_muc.glob(f"{tien_to}-*.png"):
        f.unlink()
    manh = []
    for r, y0 in enumerate(range(0, H, 512)):
        for c, x0 in enumerate(range(0, W, 512)):
            w, h = min(512, W - x0), min(512, H - y0)
            ten = f"{tien_to}-{c}-{r}.png"
            Image.fromarray(nen[y0:y0 + h, x0:x0 + w]).save(thu_muc / ten, optimize=True)
            manh.append({"file": f"{thu_muc.name}/{ten}", "x": x0, "y": y0, "w": w, "h": h})
    return manh
