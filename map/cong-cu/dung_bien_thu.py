"""Khung thử Bãi Biển mềm nét (960x540 ô, k=2 px ảnh mỗi ô): bake nền từ vân lặp, mép chuyển, decal, bóng vật; vật lẻ lấy từ
thư viện vật mềm; lớp nước động (lấp lánh, bọt sóng) xuất riêng cho game.

Vào: map/bai-bien-thu/du-lieu.json (nguồn duy nhất: bờ, kè, sân hải đăng, vật, decal), nguon/van-*.webp (vân GPT Image 2),
     nguon/decal-bai-bien.webp, nguon/<vật riêng>.webp; map/thu-vien-mem/vat.json + vat-mem.webp (chạy thu_vien_mem.py trước).
Ra:  map/bai-bien-thu/bai-bien-thu.json, vat.json, vat-rieng.webp, nen/nen-<cột>-<hàng>.webp (mảnh tối đa 1024 px = 512 ô),
     nuoc/lap-lanh.webp, nuoc/bot-*.webp, xem/khung-thu.png (nền + vật x1 ở k=2).
Ảnh soi va chạm (ngoài repo): <TEMP>/xomcau-bien/va-cham.png.
Chạy: python map/cong-cu/thu_vien_mem.py && python map/cong-cu/dung_bien_thu.py
"""
import json
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import MAP  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mem_chung as mc  # noqa: E402
import thu_vien_mem as tvm  # noqa: E402

THU = MAP / "bai-bien-thu"
NGUON = THU / "nguon"
TV = MAP / "thu-vien-mem"
SOI = Path(tempfile.gettempdir()) / "xomcau-bien"
K = 2
MANH = 1024
CHAT_NEN = 92  # webp có mất của mảnh nền

# Vân: file nguồn, màu đích (Lab trung bình), độ lệch giữ lại, cỡ lặp (px ảnh của một lần lặp), phần giữa giữ lại (ảnh GPT hay
# nhạt, loang ở mép: van-da-lat mép mờ trong suốt nên chỉ lấy 70% giữa)
VAN = {
    "cat-kho": ("van-cat-kho", "#EBD29B", 0.8, 768, 0.92),
    "cat-uot": ("van-cat-uot", "#D2B27C", 0.8, 768, 0.92),
    "co": ("van-co", "#7CC64C", 0.9, 640, 0.92),
    "da-lat": ("van-da-lat", "#CFC6B2", 0.95, 420, 0.70),
    "da-mat": ("van-da-mat", "#9E8F7E", 1.0, 360, 0.90),
    "nuoc-nong": ("van-nuoc-nong", "#5BD0DE", 0.85, 1024, 0.92),
    "nuoc-sau": ("van-nuoc-sau", "#3AA6E4", 0.85, 1024, 0.92),
}
VAN_KHOI = {"da-lat", "da-mat"}  # vân có khối: ghép mép bằng đường cắt, không trộn mờ
MAU_BOT = mc.hex_f("#F6F2E8")
MAU_BONG = np.array([0.60, 0.62, 0.76], np.float32)  # nhân màu khi bóng đặc (ấm, không xám đen)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def doc_van(ten, PW, PH):
    f, dich, lech, co, giua = VAN[ten]
    a = mc.doc(NGUON / f"{f}.webp")[..., :3]
    h, w = a.shape[:2]
    ch, cw = int(h * giua), int(w * giua)
    a = a[(h - ch) // 2:(h - ch) // 2 + ch, (w - cw) // 2:(w - cw) // 2 + cw]
    if ten in VAN_KHOI:
        a = mc.lien_mep_cat(a)
    a = cv2.resize(a, (co, co), interpolation=cv2.INTER_AREA)
    a = mc.khop_mau(a, dich, lech)
    if ten not in VAN_KHOI:
        a = mc.lien_mep(a)
    return mc.lap(a, PW, PH)


def bien_doi_thap(img, seed, bien=0.05):
    """Biến đổi tần số thấp (sáng tối +-bien) để lần lặp vân không giống nhau."""
    n = mc.nhieu(img.shape[0], img.shape[1], 300, seed, 2)
    return np.clip(img * (1 + (n[..., None] - 0.5) * 2 * bien), 0, 1)


def to_vien(img, m_ngoai, mau, day):
    """Tô viền ngoài (trong mặt nạ, sát mép) dày `day` px, mép khử răng cưa."""
    d = cv2.distanceTransform(m_ngoai.astype(np.uint8), cv2.DIST_L2, 5)
    a = np.clip(day + 0.5 - d, 0, 1) * m_ngoai
    return mc.tron(img, np.broadcast_to(mau, img.shape), a)


def da_giac_tu_ras(ras, lo=True, eps=0.8):
    """Raster ô -> đa giác (ngoài, lỗ) cho JSON map."""
    m = ras.astype(np.uint8)
    cs, hier = cv2.findContours(m, cv2.RETR_CCOMP if lo else cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = []
    if not cs:
        return out
    hier = hier[0]
    for i, c in enumerate(cs):
        if lo and hier[i][3] != -1:
            continue
        if cv2.contourArea(c) < 40:
            continue
        p = cv2.approxPolyDP(c, eps, True)[:, 0].tolist()
        lo_ = []
        if lo:
            j = hier[i][2]
            while j != -1:
                if cv2.contourArea(cs[j]) >= 20:
                    lo_.append(cv2.approxPolyDP(cs[j], eps, True)[:, 0].tolist())
                j = hier[j][0]
        out.append((p, lo_))
    return out


def chieu_bong(a, neo, dai, ss=4):
    """Bóng chiếu của vật xuống đất: điểm cao v trên neo rơi về (x + v*dai, neo + v*dai*0.45). Chiếu ở lưới mịn ss lần rồi
    thu về để mép bóng không bậc thang; trả alpha bóng cùng gốc toạ độ với ảnh vật."""
    al = cv2.resize(a[..., 3], None, fx=ss, fy=ss, interpolation=cv2.INTER_LINEAR)
    al = (al > 0.5).astype(np.float32)
    nx, ny = neo[0] * ss, neo[1] * ss
    sx, sy = dai, dai * 0.45
    h, w = al.shape
    W = int(w + h * sx + 4 * ss) // ss * ss
    H = int(ny + (ny + 4) * sy + 4 * ss) // ss * ss
    M = np.float32([[1, -sx, sx * ny], [0, -sy, (1 + sy) * ny]])
    b = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_NEAREST)
    b[: int(ny) - 2 * ss] = 0  # bóng chỉ nằm từ chân trở xuống
    return cv2.resize(b, (W // ss, H // ss), interpolation=cv2.INTER_AREA)


def main():
    D = json.loads((THU / "du-lieu.json").read_text(encoding="utf-8"))
    W, H = D["kichThuoc"]["w"], D["kichThuoc"]["h"]
    PW, PH = W * K, H * K
    Y, X = np.mgrid[0:PH, 0:PW].astype(np.float32)
    rng = np.random.default_rng(7)

    # ---------- vật: thư viện + vật riêng ----------
    tv = json.loads((TV / "vat.json").read_text(encoding="utf-8"))
    at_tv = mc.doc(TV / "vat-mem.webp")
    print("vật riêng:")
    at_r, muc_r, _ = tvm.dung_bo(D["vatRieng"], NGUON, "vat-rieng.webp")
    mc.ghi(THU / "vat-rieng.webp", at_r)
    muc = {}
    for v in D["vat"]:
        if v["id"] in muc_r:
            muc[v["id"]] = muc_r[v["id"]]
        else:
            muc[v["id"]] = {**tv[v["id"]], "file": "../thu-vien-mem/" + tv[v["id"]]["file"], "nguon": "thư viện mềm: " + tv[v["id"]]["nguon"]}

    def anh_vat(i):
        m = muc[i]
        x, y, w, h = m["khung"][0]
        at = at_r if i in muc_r else at_tv
        return at[y:y + h, x:x + w], (m["neo"][0] * K, m["neo"][1] * K)

    # ---------- mặt nạ ----------
    n_bo = mc.nhieu(PH, PW, 90, 11)
    dat_b = mc.da_giac(PH, PW, D["bo"], K)
    sd_dat = mc.kc_co_dau(dat_b) + (n_bo - 0.5) * 2 * 3 * K
    dat_a = mc.mep(sd_dat)
    dat = dat_a >= 0.5
    kc_nuoc = np.maximum(sd_dat, 0) / K          # ô, từ bờ ra nước
    kc_dat = np.maximum(-sd_dat, 0) / K          # ô, từ bờ vào đất

    co_ = D["co"]
    n_co = mc.nhieu(PH, PW, 70, 12)
    sd_co = X - (co_["x"] + (n_co - 0.5) * 2 * co_["gon"]) * K
    co_a = mc.mep(sd_co) * dat_a

    n_uot = mc.nhieu(PH, PW, 60, 13)
    uot_a = mc.mep(kc_dat * K - (D["catUot"] + (n_uot - 0.5) * 14) * K, 2.0)

    # kè + sân hải đăng: mặt trên T, mặt đứng F (dốc dần ở gốc kè trên cát)
    cd = D["cauDa"]
    ke = mc.da_giac(PH, PW, cd["ke"], K)
    s = cd["san"]
    u = np.abs((X / K - s["tam"][0]) / s["rx"])
    v = np.abs((Y / K - s["tam"][1]) / s["ry"])
    san = (u ** s["mu"] + v ** s["mu"]) <= 1
    T = ke | san
    san_x0 = (s["tam"][0] - s["rx"]) * K
    h_ke = cd["matKe"] * K * smooth(cd["keDoc"][0] * K, cd["keDoc"][1] * K, X[0])
    hcot = np.where(X[0] >= san_x0, cd["matSan"] * K, h_ke)
    F = np.zeros_like(T)
    for d in range(1, int(hcot.max()) + 1):
        sh = np.zeros_like(T)
        sh[d:] = T[:-d]
        F |= sh & (d <= hcot)[None, :]
    F &= ~T
    TF = T | F
    T_a = mc.mep(mc.kc_co_dau(T))
    TF_a = mc.mep(mc.kc_co_dau(TF))

    # ---------- nước ----------
    nong = doc_van("nuoc-nong", PW, PH)
    sau = doc_van("nuoc-sau", PW, PH)
    t = smooth(8, 150, kc_nuoc)[..., None]
    nuoc = nong * (1 - t) + sau * t
    cat_day = doc_van("cat-uot", PW, PH)
    day_a = (0.42 * (1 - smooth(0, 34, kc_nuoc)))
    nuoc = mc.tron(nuoc, cat_day * np.array([0.92, 1.02, 1.0], np.float32), day_a)
    nuoc = bien_doi_thap(nuoc, 21, 0.04)

    # ---------- đất ----------
    cat = bien_doi_thap(doc_van("cat-kho", PW, PH), 22)
    uot = bien_doi_thap(doc_van("cat-uot", PW, PH), 23)
    co = bien_doi_thap(doc_van("co", PW, PH), 24, 0.06)
    dat_img = mc.tron(cat, uot, uot_a)
    # vệt nước lên cao nhất: đường mảnh sẫm ở mép cát ướt
    vet = np.clip(1 - np.abs(kc_dat * K - (D["catUot"] + (n_uot - 0.5) * 14) * K) / 1.6, 0, 1) * 0.35
    dat_img = dat_img * (1 - vet[..., None] * 0.25)
    # bóng mép cỏ đổ xuống cát (cỏ cao hơn cát một chút), rồi cỏ
    bong_co = mc.mep(sd_co - 3 * K) * (1 - co_a)
    dat_img = dat_img * (1 - 0.18 * bong_co[..., None])
    dat_img = mc.tron(dat_img, co, co_a)
    vien_co = np.clip(1 - np.abs(sd_co) / 1.4, 0, 1) * dat_a
    dat_img = mc.tron(dat_img, co * 0.72, vien_co * 0.8)

    img = mc.tron(nuoc, dat_img, dat_a)

    # ---------- mép nước tĩnh: dải nước sáng + viền bọt mảnh sát bờ ----------
    sang = (1 - smooth(0, 10, kc_nuoc)) * (1 - dat_a)
    img = mc.tron(img, np.clip(img * 1.12 + 0.04, 0, 1), sang * 0.6)
    n_bot = mc.nhieu(PH, PW, 18, 31, 3)
    bot_tinh = mc.mep((kc_nuoc - (1.2 + n_bot * 2.2)) * K, 0.9) * (1 - dat_a)
    img = mc.tron(img, MAU_BOT, bot_tinh * 0.9)

    # ---------- bóng kè, sân trên nước (bake trước kè) ----------
    dx, dy = 7 * K, 9 * K
    bong_ke = np.zeros_like(TF_a)
    bong_ke[dy:, dx:] = TF_a[:-dy, :-dx]
    bong_ke = bong_ke * (1 - TF_a)

    # ---------- decal ----------
    img = rai_decal(img, D, dat_a, uot_a, co_a, T_a, rng)

    # ---------- bóng vật (gộp lấy max: không chồng đen) ----------
    bong = np.zeros_like(bong_ke)
    for vv in D["vat"]:
        a, neo = anh_vat(vv["id"])
        if vv.get("lat"):
            a = a[:, ::-1]
            neo = (a.shape[1] - neo[0], neo[1])
        b = muc[vv["id"]].get("bong") or {}
        ox, oy = vv["x"] * K - neo[0], vv["y"] * K - neo[1]
        if b.get("kieu") == "chieu":
            sb = chieu_bong(a, neo, b.get("dai", 0.6)) * 0.5
            dan(bong, sb, int(round(ox)), int(round(oy)))
        elif b.get("kieu") == "elip":
            rx, ry = b["r"]
            cx, cy = vv["x"] * K + b.get("dx", 0) * K, vv["y"] * K
            e = mc.mep((np.sqrt(((X - cx) / (rx * K)) ** 2 + ((Y - cy) / (ry * K)) ** 2) - 1) * min(rx, ry) * K, 1.2)
            bong = np.maximum(bong, e * (0.42 if vv.get("noi") else 0.5))
    bong_d = np.maximum(bong_ke * 0.55, bong) * (1 - TF_a)  # bóng trên đất, nước; mặt trên kè nhận bóng vật riêng ở dưới
    img = img * (1 - bong_d[..., None] * (1 - MAU_BONG))

    # ---------- kè và sân: mặt đứng, mặt trên, viền ----------
    mat = doc_van("da-mat", PW, PH)
    # mặt đứng tối hơn về phía chân (ẩm), chân có rêu xanh sẫm
    # độ sâu tương đối trên mặt đứng: 0 sát mép mặt trên, 1 ở chân (dò theo cột)
    hF = np.maximum(hcot[None, :], 1)
    tren = np.zeros_like(T, np.float32)
    acc = np.zeros(PW, np.float32)
    for y in range(PH):
        acc = np.where(T[y], 0, acc + 1)
        tren[y] = acc
    sauF = np.clip(tren / hF, 0, 1)
    mat = mat * (0.92 - 0.22 * sauF[..., None])
    reu = (sauF > 0.72) * (mc.nhieu(PH, PW, 10, 41, 2) > 0.45)
    mat = mc.tron(mat, mc.hex_f("#4E7A4A"), reu.astype(np.float32) * 0.55)
    img = mc.tron(img, mat, mc.mep(mc.kc_co_dau(F)) * (1 - T_a))
    da = bien_doi_thap(doc_van("da-lat", PW, PH), 42, 0.05)
    # mặt trên: gờ sáng dọc mép, rêu rải riêng trên mặt đá, bóng vật đứng trên sân
    gan_mep = cv2.distanceTransform(T.astype(np.uint8), cv2.DIST_L2, 5)
    da = da * (1 + 0.10 * np.clip(1 - gan_mep / (3 * K), 0, 1)[..., None])
    da = rai_reu(da, D, T_a, rng)
    da = da * (1 - (bong * T_a)[..., None] * (1 - MAU_BONG))
    img = mc.tron(img, da, T_a)
    # viền: nét nâu quanh cả khối, nét gờ giữa mặt trên và mặt đứng
    vien = np.array(mc.VIEN, np.float32) / 255
    img = to_vien(img, TF, vien, 1.5)
    net_go = np.clip(1 - np.abs(mc.kc_co_dau(T)) / 1.1, 0, 1) * ndi.binary_dilation(F, iterations=2) * T_a
    img = mc.tron(img, vien, net_go * 0.85)
    # gốc kè vùi trong cát: cát phủ dần lên đá ở đoạn đầu kè trên bãi, mép phủ gợn theo nhiễu, bóng mảnh dưới mép phủ;
    # phần phủ đi được như cát
    x_phu = (cd["keDoc"][0] + cd.get("phuCat", 0)) * K + (mc.nhieu(PH, PW, 40, 61) - 0.5) * 24 * K
    TF_no = mc.mep(mc.kc_co_dau(TF) - 2.5)  # khối kè nở 2,5 px: phủ cả nét viền ngoài
    phu = mc.mep(X - x_phu, 1.2) * dat_a * TF_no
    bong_phu = mc.mep(X - x_phu - 3 * K, 1.2) * dat_a * TF_a * (1 - phu)
    img = img * (1 - 0.22 * bong_phu[..., None])
    img = mc.tron(img, dat_img, phu)

    # ---------- lớp nước động: lấp lánh lặp, bọt bờ, bọt chân kè ----------
    nuoc_ra = dong_nuoc(D, kc_nuoc, dat_a, TF, PW, PH)

    # ---------- dữ liệu va chạm, nước ----------
    o_dat = cv2.resize(dat_a, (W, H), interpolation=cv2.INTER_AREA) >= 0.5
    o_T = cv2.resize(T.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA) >= 0.5
    o_F = cv2.resize(F.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA) >= 0.3
    cd_ = D["camDi"]
    o_phu = cv2.resize(phu, (W, H), interpolation=cv2.INTER_AREA) >= 0.5
    di = (o_dat | o_T) & ~(o_F & ~o_phu)
    khung = np.zeros_like(di)
    khung[cd_["tren"]:H - cd_["duoi"], cd_["trai"]:W - 2] = True
    di &= khung | o_T
    di[:, W - 2:] = False
    nuoc_o = ~(o_dat | o_T | o_F)
    nhan, n = ndi.label(nuoc_o)
    ds_nuoc = []
    tam_ke = (cd["ke"][0][1] + cd["ke"][2][1]) / 2
    for i in range(1, n + 1):
        m = nhan == i
        if m.sum() < 400:
            continue
        cy = np.nonzero(m)[0].mean()
        vung = "bac" if cy < tam_ke else "nam"
        loai = next(q["loai"] for q in D["nuoc"] if q["vung"] == vung)
        for p, _ in da_giac_tu_ras(m, lo=False):
            ds_nuoc.append({"loai": loai, "poly": p})
    di_duoc = [{"ngoai": p, "lo": lo} for p, lo in da_giac_tu_ras(di)]

    # ---------- mảnh nền ----------
    (THU / "nen").mkdir(parents=True, exist_ok=True)
    for f in (THU / "nen").glob("*.webp"):
        f.unlink()
    nen = []
    for r in range(0, PH, MANH):
        for c in range(0, PW, MANH):
            m = img[r:r + MANH, c:c + MANH]
            ten = f"nen/nen-{c // MANH}-{r // MANH}.webp"
            mc.ghi(THU / ten, m, CHAT_NEN)
            nen.append({"file": ten, "x": c // K, "y": r // K, "w": m.shape[1] // K, "h": m.shape[0] // K})

    # ---------- JSON ----------
    vat_json = {i: {kk: vv for kk, vv in m.items() if kk != "bong"} for i, m in muc.items()}
    (THU / "vat.json").write_text(json.dumps(vat_json, ensure_ascii=False, indent=1), encoding="utf-8")
    out = {
        "id": D["id"], "ten": D["ten"], "o": 16, "mem": {"k": K},
        "kichThuoc": {"w": W, "h": H}, "spawn": D["spawn"],
        "nen": nen,
        "vat": [{"id": v["id"], "x": v["x"], "y": v["y"], "lat": bool(v.get("lat")), **({"noi": True} if v.get("noi") else {})} for v in D["vat"]],
        "diDuoc": di_duoc, "nuoc": ds_nuoc, "npc": [], "conVat": [], "cong": [],
        "nuocMem": nuoc_ra,
    }
    (THU / "bai-bien-thu.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # ---------- ảnh duyệt ----------
    xem = img.copy()
    for vv in sorted(D["vat"], key=lambda q: q["y"]):
        a, neo = anh_vat(vv["id"])
        if vv.get("lat"):
            a = a[:, ::-1]
            neo = (a.shape[1] - neo[0], neo[1])
        dan_rgba(xem, a, int(round(vv["x"] * K - neo[0])), int(round(vv["y"] * K - neo[1])))
    for b in nuoc_ra["bot"][:2]:
        bb = mc.doc(THU / b["file"])
        dan_rgba(xem, bb * np.array([1, 1, 1, 0.5], np.float32), b["x"] * K, b["y"] * K)
    mc.ghi(THU / "xem" / "khung-thu.png", xem)
    SOI.mkdir(parents=True, exist_ok=True)
    soi = (xem[::K, ::K] * 0.6).copy()
    soi[di] = soi[di] * 0.6 + np.array([0.2, 0.5, 0.2]) * 0.4 + 0.1
    for q in ds_nuoc:
        cv2.polylines(soi, [np.array(q["poly"], np.int32)], True, (0.1, 0.3, 1.0), 1)
    mc.ghi(SOI / "va-cham.png", soi)
    print(f"nền {PW}x{PH} px, {len(nen)} mảnh; đi được {int(di.sum())} ô, nước {len(ds_nuoc)} đa giác")
    tong = sum((THU / x["file"]).stat().st_size for x in nen)
    print(f"tải nền {tong / 2**20:.2f} MB; GPU nền {PW * PH * 4 / 2**20:.1f} MB")


def dan(dst, src, x, y):
    """dst = max(dst, src) tại (x, y), cắt theo khung."""
    h, w = src.shape[:2]
    H, W = dst.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    dst[y0:y1, x0:x1] = np.maximum(dst[y0:y1, x0:x1], src[y0 - y:y1 - y, x0 - x:x1 - x])


def dan_rgba(dst, src, x, y):
    h, w = src.shape[:2]
    H, W = dst.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    a = s[..., 3:]
    dst[y0:y1, x0:x1, :3] = dst[y0:y1, x0:x1, :3] * (1 - a) + s[..., :3] * a


# ---------- decal ----------
TEN_DECAL = [["vo-so", "vo-so", "vo-so", "vo-so"], ["sao-bien", "sao-bien", "nhum", "dong-xu-bien"],
             ["rong", "rong", "rong", "rong"], ["da-cuoi", "da-cuoi", "hoa-muong", "reu"]]
CO_DECAL = {"vo-so": 7, "sao-bien": 11, "nhum": 7, "dong-xu-bien": 8, "rong": 18, "da-cuoi": 13, "hoa-muong": 20, "reu": 16}
_decal = None


def decal():
    """Cắt sheet decal (4x4, nền phẳng) thành từng món theo ô lưới, thu về k=2 theo cỡ ô của loại."""
    global _decal
    if _decal is None:
        a = mc.doc(NGUON / "decal-bai-bien.webp")
        rgba = a if a.shape[2] == 4 else mc.tach_nen(a, giu_cum=0.0)[0]
        al = rgba[..., 3] > 0.5
        nhan, n = ndi.label(ndi.binary_dilation(al, iterations=6))
        h, w = al.shape
        _decal = {}
        for i, sl in enumerate(ndi.find_objects(nhan)):
            ys, xs = sl
            if (ys.stop - ys.start) * (xs.stop - xs.start) < 1500:
                continue
            cy, cx = (ys.start + ys.stop) / 2, (xs.start + xs.stop) / 2
            ten = TEN_DECAL[min(3, int(cy / h * 4))][min(3, int(cx / w * 4))]
            m = rgba[ys, xs].copy()
            m[..., 3] *= (nhan[ys, xs] == i + 1)
            co = CO_DECAL[ten] * K
            s = max(m.shape[:2])
            m = mc.don_alpha(mc.thu_nho(m, max(2, round(m.shape[1] * co / s)), max(2, round(m.shape[0] * co / s)), 0.25))
            _decal.setdefault(ten, []).append(m)
    return _decal


def poisson(mask, n, r, rng, cam=None):
    """n điểm trong mặt nạ (px), cách nhau từ r px, bỏ vùng cam."""
    ys, xs = np.nonzero(mask & (~cam if cam is not None else True))
    pts = []
    for _ in range(n * 60):
        if len(pts) >= n or not len(ys):
            break
        i = rng.integers(len(ys))
        p = (xs[i], ys[i])
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= r * r for q in pts):
            pts.append(p)
    return pts


def rai_decal(img, D, dat_a, uot_a, co_a, T_a, rng):
    PH, PW = img.shape[:2]
    cam = np.zeros((PH, PW), bool)
    for p in D["loiTrong"]:
        cam |= mc.da_giac(PH, PW, p, K)
    cam |= T_a > 0.05
    dc = decal()
    kho = (dat_a > 0.99) & (uot_a < 0.01) & (co_a < 0.01)
    uot = (dat_a > 0.99) & (uot_a > 0.9) & (co_a < 0.01)
    co = co_a > 0.99
    vung = {"catKho": kho, "catUot": uot, "co": co}
    out = img.copy()
    for ten_vung, ds in D["decal"].items():
        if ten_vung == "da":
            continue
        m = vung[ten_vung]
        for loai, so in ds.items():
            if loai == "chan":
                out = dau_chan(out, m, so, rng, cam)
                continue
            for (x, y) in poisson(m, so, 40 * K, rng, cam if ten_vung != "co" else None):
                a = dc[loai][rng.integers(len(dc[loai]))]
                if rng.random() < 0.5:
                    a = a[:, ::-1]
                a = np.rot90(a, rng.integers(4)) if loai in ("vo-so", "sao-bien", "da-cuoi") else a
                dan_rgba(out, a, x - a.shape[1] // 2, y - a.shape[0] // 2)
    return out


def rai_reu(da, D, T_a, rng):
    dc = decal()
    out = da.copy()
    n = D["decal"].get("da", {}).get("reu", 0)
    for (x, y) in poisson(T_a > 0.99, n, 50 * K, rng):
        a = dc["reu"][rng.integers(len(dc["reu"]))].copy()
        a[..., 3] *= 0.65
        dan_rgba(out, a, x - a.shape[1] // 2, y - a.shape[0] // 2)
    return out


def dau_chan(img, m, so, rng, cam):
    """Một vệt dấu chân trần (cặp trái phải xen kẽ) trên vùng m: lõm cát sẫm một bậc, mép sáng phía dưới."""
    ys, xs = np.nonzero(m & ~cam)
    if not len(ys):
        return img
    i = rng.integers(len(ys))
    x, y = float(xs[i]), float(ys[i])
    goc = rng.uniform(0, 2 * np.pi)
    out = img.copy()
    for j in range(so):
        dx, dy = np.cos(goc), np.sin(goc)
        lech = (1 if j % 2 else -1) * 3.5 * K
        cx, cy = x - dy * lech, y + dx * lech
        if 0 <= int(cy) < m.shape[0] and 0 <= int(cx) < m.shape[1] and m[int(cy), int(cx)]:
            r = int(7 * K)
            yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
            u = (xx * dx + yy * dy) / (3.4 * K)
            v = (-xx * dy + yy * dx) / (1.9 * K)
            d = np.sqrt(u * u + v * v)
            a = mc.mep((d - 1) * 1.9 * K, 0.8)
            hl = mc.mep((np.sqrt((u - 0.15) ** 2 + (v + 0.25) ** 2) - 1) * 1.9 * K, 0.8) * (1 - a)
            y0, x0 = int(cy) - r, int(cx) - r
            if y0 >= 0 and x0 >= 0 and y0 + 2 * r + 1 <= out.shape[0] and x0 + 2 * r + 1 <= out.shape[1]:
                o = out[y0:y0 + 2 * r + 1, x0:x0 + 2 * r + 1]
                o *= 1 - 0.13 * a[..., None]
                o += (1 - o) * 0.10 * hl[..., None]
        x += dx * 9 * K + rng.normal(0, 0.6)
        y += dy * 9 * K + rng.normal(0, 0.6)
        goc += rng.normal(0, 0.12)
    return out


# ---------- nước động ----------
def dong_nuoc(D, kc_nuoc, dat_a, TF, PW, PH):
    (THU / "nuoc").mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(5)
    # lấp lánh: gạch trắng ngắn bo tròn (như gợn của ảnh nền gốc) và vài sao lấp lánh, lặp liền mép 512 px
    N = 512
    ss = 4
    can = np.zeros((N * ss, N * ss), np.uint8)
    for _ in range(46):
        x, y = rng.uniform(0, N), rng.uniform(0, N)
        dai, day = rng.uniform(6, 15), rng.uniform(2.2, 3.2)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                p1 = (int((x + ox - dai / 2) * ss), int((y + oy) * ss))
                p2 = (int((x + ox + dai / 2) * ss), int((y + oy) * ss))
                cv2.line(can, p1, p2, 255, int(day * ss), cv2.LINE_AA)
    for _ in range(14):
        x, y, r = rng.uniform(0, N), rng.uniform(0, N), rng.uniform(3, 5)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                c = (int((x + ox) * ss), int((y + oy) * ss))
                cv2.line(can, (c[0] - int(r * ss), c[1]), (c[0] + int(r * ss), c[1]), 255, int(1.6 * ss), cv2.LINE_AA)
                cv2.line(can, (c[0], c[1] - int(r * ss)), (c[0], c[1] + int(r * ss)), 255, int(1.6 * ss), cv2.LINE_AA)
    al = cv2.resize(can.astype(np.float32) / 255, (N, N), interpolation=cv2.INTER_AREA)
    lap = np.dstack([np.broadcast_to(MAU_BOT, (N, N, 3)), al]).astype(np.float32)
    mc.ghi(THU / "nuoc" / "lap-lanh.webp", lap)

    # bọt bờ: ren bọt trắng trên dải nước sát bờ, hai bản lệch nhau thở so le; bọt chân kè
    nuoc = (1 - dat_a) * (~TF)
    kc_da = cv2.distanceTransform((~TF).astype(np.uint8), cv2.DIST_L2, 5) / K
    bot = []
    for i, (ten, kc, rong, seed) in enumerate([("bot-bo-0", kc_nuoc, 11, 51), ("bot-bo-1", kc_nuoc, 15, 52),
                                               ("bot-ke-0", kc_da, 8, 53), ("bot-ke-1", kc_da, 10, 54)]):
        n = mc.nhieu(PH, PW, 16, seed, 3)
        nguong = 0.40 + 0.45 * np.clip(kc / rong, 0, 1)   # càng xa bờ càng thưa
        a = mc.mep((nguong - n) * 60, 0.9)
        a = a * (kc < rong) * nuoc
        a = np.maximum(a, mc.mep((kc - 1.4) * K, 0.8) * nuoc * (kc < 3))
        if ten.startswith("bot-bo"):
            a *= mc.mep(-(kc_da - 4) * K, 1)  # bọt bờ không tràn lên chân kè
        ys, xs = np.nonzero(a > 0.01)
        y0, y1 = ys.min() // K * K, (ys.max() // K + 1) * K
        x0, x1 = xs.min() // K * K, (xs.max() // K + 1) * K
        rgba = np.dstack([np.broadcast_to(MAU_BOT, (y1 - y0, x1 - x0, 3)), a[y0:y1, x0:x1]]).astype(np.float32)
        mc.ghi(THU / "nuoc" / f"{ten}.webp", rgba)
        bo = ten.startswith("bot-bo")
        bot.append({"file": f"nuoc/{ten}.webp", "x": int(x0 // K), "y": int(y0 // K), "w": int((x1 - x0) // K), "h": int((y1 - y0) // K),
                    "dich": [4, 0] if bo else [0, 0], "chuKy": 4.6 if bo else 3.2, "pha": 0.5 * (i % 2)})
    return {"lapLanh": {"file": "nuoc/lap-lanh.webp", "co": N // K, "alpha": 0.55, "toc": [3.0, 1.2]},
            "bot": bot, "gon": D["gon"]}


if __name__ == "__main__":
    main()
