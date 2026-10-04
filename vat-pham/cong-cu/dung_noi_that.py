"""Dựng nội thất nhà riêng (tai-lieu/thiet-ke/thiet-ke-game.md mục 7.2): ảnh pixel từng món, ảnh thẻ, khoá `noiThat`.

Vào: sheet GPT Image 2 nền trong suốt vat-pham/nguon/noi-that-<n>.webp (tham chiếu map/ben-ong-ba/xem/map-toan-canh.png
và đồ của map/thu-vien), bảng MON dưới đây (sheet, số thứ tự vật trong sheet, bề rộng ô, chiều sâu hộp chân).

Cách dựng mỗi món (cùng cách vẽ vật map, map/README.md mục 5):
- Tách vật trong sheet (tach_vat.cac_vat), bắt lưới đều mỗi ô = bề rộng vật / số ô mục tiêu (tach_vat.bat_luoi_deu), ánh xạ
  Lab về 59 màu gốc của bảng chung map/cong-cu/bang-mau.json (bỏ 2 màu tím), alpha cứng, viền ngoài kín 1 ô #3F2E2B.
- 1 ô map = 1 px ảnh, cỡ theo người cao 57 ô; không phóng, không co giãn sau khi bắt lưới.
- Tivi: màn hình là hình chữ nhật tối phẳng #362824 có viền máy #44473A; `manHinh` là toạ độ màn (ô, tính từ `neo`).
- Món `xoay` có thêm ảnh lật ngang <id>-lat.png.
- Ảnh thẻ GUI anh/the/<id>.webp (cắt từ sheet AI, alpha mịn, cạnh dài tối đa 384 px) và anh/the-bong/<id>.webp.

Ra: vat-pham/anh/noi-that/<id>.png, <id>-lat.png, anh/the/<id>.webp, anh/the-bong/<id>.webp, khoá `noiThat` của
vat-pham/du-lieu.json (đặt trước khoá `xe`, giữ nguyên chữ các khoá khác), ảnh duyệt vat-pham/xem/noi-that.png.
Trường tay (ten, gia, capNha, nhom, chan, xoay, moTa) sửa trong du-lieu.json, script giữ nguyên; món mới lấy giá trị đầu
ở bảng MON. Trường script sinh: kich, neo, co, anh, anhLat, manHinh.

Chạy: python vat-pham/cong-cu/dung_noi_that.py
"""
import json
import re
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import MAP, NHAN_VAT, VAT_PHAM  # noqa: E402

sys.path.insert(0, str(MAP / "cong-cu"))
from chung import M, _lab  # noqa: E402
from tach_vat import bat_luoi_deu, cac_vat, co_nen_trang  # noqa: E402

NGUON = VAT_PHAM / "nguon"
ANH = VAT_PHAM / "anh" / "noi-that"
THE = VAT_PHAM / "anh" / "the"
THE_BONG = VAT_PHAM / "anh" / "the-bong"
XEM = VAT_PHAM / "xem" / "noi-that.png"
HAT = 20261004  # hạt k-means của OpenCV khi lấy màu đa số, đặt lại trước mỗi món
CAM = ["#B253D6", "#AB3C82"]  # tím của bảng: ánh xạ Lab kéo nâu, đỏ sẫm về tím
TAY = ("ten", "gia", "capNha", "nhom", "chan", "xoay", "moTa")


def mon(id_, nguon, so, rong, sau, ten, gia, cap, nhom, chan, xoay, mo_ta, **them):
    """Một món: sheet `nguon`, số thứ tự vật trong sheet (thứ tự của cac_vat: theo hàng rồi cột), rộng (ô), sâu hộp chân (ô;
    None là phẳng trên sàn hoặc treo tường: hộp chân bằng cả ảnh), rồi các trường tay đầu tiên. `them`: tivi (có màn
    hình), cam (thêm màu bảng không dùng cho món này)."""
    return dict(id=id_, nguon=f"noi-that-{nguon}", so=so, rong=rong, sau=sau, ten=ten, gia=gia, capNha=cap, nhom=nhom,
                chan=chan, xoay=xoay, moTa=mo_ta, **them)


# Thứ tự trong mảng là thứ tự bày ở cửa hàng, theo nhóm của thiết kế mục 7.2; nhom "tranh" là đồ treo tường sau.
MON = [
    mon("giuong-tre", 1, 2, 74, 20, "Giường tre", 800, 1, "giuong", True, True, "Nằm nghe gió đồng, mơ thấy cá chép hoá rồng."),
    mon("giuong-nem", 2, 1, 60, 34, "Giường nệm", 4500, 2, "giuong", True, False, "Nệm êm chăn hoa, ngủ một giấc tới trưa."),
    mon("ban-tra", 1, 3, 42, 16, "Bàn trà", 500, 1, "ban", True, False, "Ấm trà nóng, ngồi kể chuyện con cá sổng hôm qua."),
    mon("ban-an", 2, 3, 56, 22, "Bàn ăn", 1500, 1, "ban", True, False, "Lồng bàn đậy sẵn, chiều về là có cơm."),
    mon("ban-tho", 2, 7, 52, 14, "Bàn thờ nhỏ", 2000, 1, "ban", True, False, "Nén nhang, đĩa trái cây, nhớ ông bà tổ tiên."),
    mon("ghe-go", 1, 4, 24, 12, "Ghế gỗ", 250, 1, "ghe", True, False, "Ghế tựa gỗ mít, ngồi lâu không mỏi lưng."),
    mon("ghe-nhua", 2, 4, 18, 10, "Ghế nhựa đỏ", 60, 1, "ghe", True, False, "Ghế quốc dân, quán nào nhà nào cũng có."),
    mon("vong", 3, 7, 80, 14, "Võng xếp", 1200, 1, "ghe", True, False, "Đưa võng ầu ơ, trưa nằm nghe gió."),
    mon("ghe-sofa", 2, 2, 66, 18, "Ghế sofa", 5000, 2, "ghe", True, False, "Sofa đỏ rực, cả nhà ngồi coi tivi vừa đủ."),
    mon("tu-chen", 1, 0, 44, 14, "Tủ chén", 1200, 1, "tu", True, False, "Chén bát xếp ngay ngắn, má nhìn là khen."),
    mon("ke-sach", 1, 1, 44, 12, "Kệ sách", 900, 1, "tu", True, True, "Sách mẹo câu cá, truyện tranh và một chậu cây nhỏ."),
    mon("tu-quan-ao", 2, 0, 40, 16, "Tủ quần áo", 3000, 2, "tu", True, False, "Treo đủ áo bà ba, áo dài, đồ đi câu."),
    mon("tivi-nho", 4, 1, 32, 14, "Tivi nhỏ", 1500, 1, "dien-tu", True, False, "Tivi nhỏ xinh, coi YouTube vừa đủ.", tivi=True),
    mon("tivi-vua", 1, 8, 56, 14, "Tivi vừa", 3500, 1, "dien-tu", True, False, "Mở YouTube coi chung với bạn bè trong xóm.",
        tivi=True),
    mon("tivi-lon", 4, 2, 74, 16, "Tivi lớn", 9000, 2, "dien-tu", True, False, "Màn hình to như rạp, rủ cả xóm qua coi.",
        tivi=True),
    mon("loa-thung", 1, 9, 26, 10, "Loa thùng", 2500, 1, "dien-tu", True, False, "Loa kéo hát karaoke, cả xóm nghe chung."),
    mon("quat-cay", 3, 1, 24, 10, "Quạt cây", 800, 1, "dien-tu", True, True, "Quay qua quay lại, trưa hè mát rượi."),
    mon("bep-ga", 3, 3, 46, 14, "Bếp ga", 2000, 2, "dien-tu", True, True, "Lửa xanh nấu nhanh, chiên cá giòn rụm."),
    mon("tu-lanh", 3, 0, 30, 14, "Tủ lạnh", 4500, 2, "dien-tu", True, False, "Trữ cá tươi, nước đá, nồi chè của bà."),
    mon("may-hat", 3, 5, 30, 14, "Máy hát đĩa than", 3500, 2, "dien-tu", True, True, "Đặt đĩa than, nghe nhạc xưa tình tang."),
    mon("ban-dj", 4, 3, 62, 16, "Bàn DJ", 8000, 3, "dien-tu", True, False, "Lên nhạc đi DJ ơi, đêm nay nghỉ câu!"),
    mon("den-disco", 4, 0, 26, 10, "Đèn disco", 4000, 3, "dien-tu", True, False, "Bật lên là cả nhà quẩy, cá cũng muốn nhảy."),
    mon("den-dau", 1, 6, 16, 6, "Đèn dầu", 150, 1, "trang-tri", False, False, "Ngọn lửa nhỏ như hồi ông bà mình còn trẻ."),
    mon("den-ngu", 2, 5, 24, 12, "Đèn ngủ", 600, 2, "trang-tri", True, False, "Ánh vàng dịu, đọc truyện trước khi ngủ."),
    mon("binh-hoa", 1, 7, 30, 10, "Bình hoa sen", 350, 1, "trang-tri", True, True, "Sen hồng cắm bình sứ, thơm cả gian nhà."),
    mon("chau-kieng", 3, 4, 34, 12, "Chậu kiểng", 900, 1, "trang-tri", True, True, "Cây kiểng uốn mấy năm mới được dáng này."),
    mon("bep-cui", 3, 2, 34, 16, "Bếp củi", 600, 1, "trang-tri", True, True, "Nồi cá kho riu riu, khói thơm cả xóm."),
    mon("be-ca-mini", 3, 6, 34, 12, "Bể cá mini", 2500, 2, "trang-tri", True, False, "Nuôi hai con cá vàng, ngó cả ngày không chán."),
    mon("gio-ca", 3, 8, 18, 8, "Giỏ cá", 200, 1, "trang-tri", False, True, "Giỏ tre đựng cá, nhớ buổi câu đầu tiên."),
    mon("guong", 2, 6, 30, 10, "Gương đứng", 1200, 2, "trang-tri", True, False, "Soi coi bộ đồ đi câu hôm nay bảnh chưa."),
    mon("chieu", 1, 5, 68, None, "Chiếu cói", 300, 1, "tham", False, False, "Trải ra là có chỗ ngồi đánh cờ, ăn cơm."),
    mon("tham", 2, 8, 76, None, "Thảm hoa văn", 1500, 2, "tham", False, False, "Thảm dệt đỏ vàng, trải giữa nhà là sang."),
    mon("tranh-ca", 4, 4, 44, None, "Tranh cá chép", 800, 1, "tranh", False, True, "Cá chép vờn sen, treo lên là có lộc.",
        cam=["#44473A", "#69675D", "#0E5A2F"]),
    mon("lich", 4, 5, 18, None, "Lịch bloc", 120, 1, "tranh", False, False, "Mỗi sáng xé một tờ, coi hôm nay ngày gì."),
    mon("dong-ho", 4, 6, 22, None, "Đồng hồ quả lắc", 900, 1, "tranh", False, False, "Tích tắc tích tắc, tới giờ đi câu rồi."),
    mon("xe-dap-treo", 4, 7, 60, None, "Xe đạp treo tường", 1800, 2, "tranh", False, True,
        "Chiếc xe đạp thời đi học, treo lên làm kỷ niệm."),
]


# ---------------------------------------------------------------- ảnh pixel
def doc_sheet(ten, bo_nho={}):
    if ten not in bo_nho:
        im = np.array(Image.open(NGUON / f"{ten}.webp").convert("RGBA"))
        hop, dac = cac_vat(im, nen_trang=co_nen_trang(im))
        bo_nho[ten] = (im, hop, dac)
    return bo_nho[ten]


def lam_man_hinh(a):
    """Màn tivi: hình chữ nhật lớn nhất toàn ô tối ở nửa trên, tô phẳng #362824, viền máy 1 ô #44473A quanh màn.
    Trả [x, y, w, h] của màn trong ảnh."""
    toi = np.all(a[..., :3] == M("#362824"), -1) & (a[..., 3] > 0)
    h = a.shape[0]
    tot = None
    # hình chữ nhật lớn nhất toàn ô tối (quét theo hàng, chiều cao cột tối liên tiếp)
    cao = np.zeros(a.shape[1], int)
    for y in range(h * 2 // 3):
        cao = np.where(toi[y], cao + 1, 0)
        ngan = []  # (x bắt đầu, chiều cao)
        for x in range(len(cao) + 1):
            c = cao[x] if x < len(cao) else 0
            bat = x
            while ngan and ngan[-1][1] >= c:
                bat, ch = ngan.pop()
                dt = ch * (x - bat)
                if tot is None or dt > tot[0]:
                    tot = (dt, bat, y - ch + 1, x - bat, ch)
            ngan.append((bat, c))
    _, x, y, w, ch = (int(v) for v in tot)
    # nới ra hàng, cột kề còn quá nửa ô tối (vệt loé sáng AI vẽ ở góc màn làm hình chữ nhật toàn tối bị hụt)
    while True:
        if y > 0 and toi[y - 1, x:x + w].mean() > 0.5:
            y, ch = y - 1, ch + 1
        elif y + ch < h and toi[y + ch, x:x + w].mean() > 0.5:
            ch += 1
        elif x > 0 and toi[y:y + ch, x - 1].mean() > 0.5:
            x, w = x - 1, w + 1
        elif x + w < a.shape[1] and toi[y:y + ch, x + w].mean() > 0.5:
            w += 1
        else:
            break
    a[y:y + ch, x:x + w, :3] = M("#362824")
    for yy in range(y - 1, y + ch + 1):
        for xx in (x - 1, x + w):
            if a[yy, xx, 3]:
                a[yy, xx, :3] = M("#44473A")
    for xx in range(x - 1, x + w + 1):
        for yy in (y - 1, y + ch):
            if a[yy, xx, 3]:
                a[yy, xx, :3] = M("#44473A")
    return [x, y, w, ch]


def lam_min(a, nguong=22.0, toi_thieu=5, lan=2):
    """Bớt lấm tấm do AI tô bóng: ô đổi sang màu chiếm từ `toi_thieu` ô trở lên trong cửa sổ 3x3 quanh nó khi hai màu gần
    nhau (Lab, ΔE < nguong); viền #3F2E2B và chi tiết khác hẳn màu quanh (mắt, lửa, núm) giữ nguyên."""
    vien = tuple(M("#3F2E2B"))
    a = a.copy()
    H, W = a.shape[:2]
    for _ in range(lan):
        moi = a.copy()
        for y in range(H):
            for x in range(W):
                if not a[y, x, 3] or tuple(a[y, x, :3]) == vien:
                    continue
                o = a[max(0, y - 1):y + 2, max(0, x - 1):x + 2].reshape(-1, 4)
                o = o[o[:, 3] > 0, :3]
                mau, dem = np.unique(o, axis=0, return_counts=True)
                i = int(np.argmax(dem))
                c = mau[i]
                if dem[i] < toi_thieu or tuple(c) == vien or (c == a[y, x, :3]).all():
                    continue
                if np.sqrt(((_lab(c[None]) - _lab(a[y, x, :3][None])) ** 2).sum()) < nguong:
                    moi[y, x, :3] = c
        a = moi
    return a


def tao_the(rgba):
    """Ảnh thẻ GUI từ vật trong sheet AI: cắt sát, cạnh dài tối đa 384 px có lề, alpha mịn; bóng một màu #16262C."""
    ys, xs = np.where(rgba[..., 3] > 0)
    anh = Image.fromarray(rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
    canh = max(anh.size)
    ti_le = min(1.0, 384 / (canh * (1 + 2 * 0.03)))
    le = max(4, round(canh * ti_le * 0.03))
    if ti_le < 1:
        anh = anh.resize((max(1, round(anh.width * ti_le)), max(1, round(anh.height * ti_le))), Image.Resampling.LANCZOS)
    the = Image.new("RGBA", (anh.width + 2 * le, anh.height + 2 * le), (0, 0, 0, 0))
    the.paste(anh, (le, le))
    bong = np.array(the)
    bong[..., :3] = (22, 38, 44)
    bong[..., 3] = np.rint(bong[..., 3].astype(np.float32) * 235 / 255).astype(np.uint8)
    return the, Image.fromarray(bong, "RGBA")


def dung_mon(m):
    im, hop, dac = doc_sheet(m["nguon"])
    x0, y0, x1, y1 = hop[m["so"]]
    cv2.setRNGSeed(HAT)
    a = lam_min(bat_luoi_deu(im, dac, hop[m["so"]], (x1 - x0) / m["rong"], cam=CAM + m.get("cam", [])))
    man = lam_man_hinh(a) if m.get("tivi") else None
    h, w = a.shape[:2]
    sau = h if m["sau"] is None else m["sau"]
    ra = {"kich": [w, sau], "neo": [0, h - sau], "co": [w, h], "anh": f"vat-pham/anh/noi-that/{m['id']}.png"}
    ANH.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a).save(ANH / f"{m['id']}.png", optimize=True)
    if m["xoay"]:
        Image.fromarray(np.ascontiguousarray(a[:, ::-1])).save(ANH / f"{m['id']}-lat.png", optimize=True)
        ra["anhLat"] = f"vat-pham/anh/noi-that/{m['id']}-lat.png"
    if man:
        ra["manHinh"] = [man[0], man[1] - (h - sau), man[2], man[3]]
    # ảnh thẻ: vật trong sheet AI, alpha mịn của AI nhưng bỏ vệt bóng mờ AI vẽ xa vật (ngoài phần đặc nới 2 px)
    vung = im[y0:y1, x0:x1].copy()
    gan = cv2.dilate(dac[y0:y1, x0:x1].astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    vung[~gan, 3] = 0
    the, bong = tao_the(vung)
    THE.mkdir(parents=True, exist_ok=True)
    THE_BONG.mkdir(parents=True, exist_ok=True)
    the.save(THE / f"{m['id']}.webp", "WEBP", quality=92, alpha_quality=100, method=4)
    bong.save(THE_BONG / f"{m['id']}.webp", "WEBP", quality=92, alpha_quality=100, method=4)
    return a, ra


# ---------------------------------------------------------------- du-lieu.json
def ghi_du_lieu(ds):
    """Thay khoá `noiThat` (hoặc thêm ngay trước khoá `xe`, khoá cuối do dung_xe.py ghi), giữ nguyên chữ các khoá khác."""
    p = VAT_PHAM / "du-lieu.json"
    s = p.read_text(encoding="utf-8")
    khoi = "[\n" + ",\n".join("    " + json.dumps(x, ensure_ascii=False) for x in ds) + "\n  ]"
    m = re.search(r'"noiThat"\s*:\s*', s)
    if m:
        _, het = json.JSONDecoder().raw_decode(s[m.end():])
        s = s[:m.end()] + khoi + s[m.end() + het:]
    else:
        i = s.find(',\n  "xe": ')
        assert i >= 0, "không thấy khoá xe trong du-lieu.json"
        s = s[:i] + ',\n  "noiThat": ' + khoi + s[i:]
    d = json.loads(s)
    assert [x["id"] for x in d["noiThat"]] == [x["id"] for x in ds] and list(d)[-1] == "xe"
    p.write_text(s, encoding="utf-8")


# ---------------------------------------------------------------- ảnh duyệt
def font(co, dam=True):
    for f in (("segoeuib.ttf", "arialbd.ttf") if dam else ("segoeui.ttf", "arial.ttf")) + ("DejaVuSans.ttf",):
        try:
            return ImageFont.truetype(f, co)
        except OSError:
            continue
    return ImageFont.load_default()


def nguoi_thuoc(cao):
    """Nhân vật mềm làm thước: ảnh gốc nhan-vat/nguon/goc/nam-xuong.png thu mịn cho cao `cao` px."""
    im = Image.open(NHAN_VAT / "nguon" / "goc" / "nam-xuong.png").convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    return im.resize((round(im.width * cao / im.height), cao), Image.LANCZOS)


def anh_xem(ds, anh):
    """Các món phóng x3 trên nền kem, xếp theo nhóm thành hàng; khung đỏ là hộp chân (kich, từ neo), khung xanh là màn tivi;
    đầu mỗi hàng có người làm thước cao 57 ô."""
    S, RONG, CHU, CACH = 3, 2400, 46, 18
    nguoi = nguoi_thuoc(57 * S)
    hang, dong, x = [], [], nguoi.width + 30
    for m in ds:
        o = max(m["co"][0] * S, 150)
        if dong and x + o > RONG:
            hang.append(dong)
            dong, x = [], nguoi.width + 30
        dong.append((m, x, o))
        x += o + CACH
    hang.append(dong)
    cao_hang = [max(max(m["co"][1] for m, _, _ in h), 57) * S + 16 + CHU for h in hang]
    nen = Image.new("RGBA", (RONG, sum(cao_hang) + 10), (246, 242, 232, 255))
    d = ImageDraw.Draw(nen)
    f1, f2 = font(15), font(13, False)
    y = 6
    for h, ch in zip(hang, cao_hang):
        day = y + ch - CHU
        nen.alpha_composite(nguoi, (12, day - nguoi.height))
        for m, x, o in h:
            a = Image.fromarray(anh[m["id"]])
            a = a.resize((a.width * S, a.height * S), Image.NEAREST)
            ax, ay = x + (o - a.width) // 2, day - a.height
            nen.alpha_composite(a, (ax, ay))
            nx, ny = m["neo"]
            kw, kh = m["kich"]
            d.rectangle([ax + nx * S, ay + ny * S, ax + (nx + kw) * S - 1, ay + (ny + kh) * S - 1], outline=(220, 30, 30, 255))
            if "manHinh" in m:
                mx, my, mw, mh = m["manHinh"]
                d.rectangle([ax + (nx + mx) * S, ay + (ny + my) * S, ax + (nx + mx + mw) * S - 1,
                             ay + (ny + my + mh) * S - 1], outline=(40, 160, 255, 255))
            cx = x + o // 2
            d.text((cx, day + 6), m["ten"], font=f1, fill=(63, 46, 43, 255), anchor="ma")
            d.text((cx, day + 26), f"{m['gia']:,} xu · cấp {m['capNha']} · {kw}x{kh}".replace(",", "."), font=f2,
                   fill=(63, 46, 43, 255), anchor="ma")
        y += ch
    XEM.parent.mkdir(parents=True, exist_ok=True)
    nen.convert("RGB").save(XEM, optimize=True)


def main():
    cu = {x["id"]: x for x in json.loads((VAT_PHAM / "du-lieu.json").read_text(encoding="utf-8")).get("noiThat", [])}
    for f in ANH.glob("*.png"):
        f.unlink()
    ds, anh = [], {}
    for m in MON:
        tay = {k: cu.get(m["id"], m).get(k, m[k]) for k in TAY}
        a, sinh = dung_mon({**m, **tay})
        anh[m["id"]] = a
        ds.append({"id": m["id"], **tay, **sinh})
        print(f"{m['id']}: {sinh['co'][0]}x{sinh['co'][1]} chân {sinh['kich']} neo {sinh['neo']}"
              + (f" màn {sinh['manHinh']}" if "manHinh" in sinh else ""))
    ghi_du_lieu(ds)
    anh_xem(ds, anh)
    print(len(ds), "món ->", ANH, ";", XEM)


if __name__ == "__main__":
    main()
