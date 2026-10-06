"""Map đất liền mềm nét (làng, đồng cỏ: Làng Cối Xay Nước), k=2 px ảnh mỗi ô: bake nền từ vân lặp GPT (cỏ, đất, nước ngọt,
gỗ), đường cong, sân đất, mặt nước theo hình (ao, hồ, suối), bờ đất, khối có mặt đứng (cầu gỗ), decal, bóng vật; vật lẻ lấy
từ thư viện vật mềm và vật riêng; lớp nước động (lấp lánh trôi theo dòng, bọt chân đập, chân bánh xe) xuất riêng.

Vào: map/<id>/du-lieu.json (nguồn duy nhất; `nguon`: thư mục ảnh GPT của map), map/thu-vien-mem/vat.json + vat-mem.webp.
Ra:  map/<id>/<id>.json, vat.json, vat-rieng.webp, nuoc-truoc-*.webp (lớp nước che chân vật đứng trong nước), nen/, nuoc/,
     xem/map-toan-canh.png. Ảnh soi ngoài repo: <TEMP>/xomcau-lang/<id>-va-cham.png, <id>-nen-k2.png.
Chạy: python map/cong-cu/thu_vien_mem.py && python map/cong-cu/dung_lang.py <id>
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
from map_mem import (CHAT_NEN, K, MANH, MANH_BOT, MAU_BONG, MAU_BOT, VIEN, bien_doi_thap, chieu_bong, da_giac_tu_ras,  # noqa: E402
                     dan_max, dan_rgba, duong_cong, hinh_mask, poisson, rai_vat, smooth, to_vien)

TV = MAP / "thu-vien-mem"
SOI = Path(tempfile.gettempdir()) / "xomcau-lang"
# Vân: file, màu đích Lab, độ lệch giữ lại, cỡ lặp px, phần giữa giữ lại (van-nuoc-ngot loang trắng 4 mép: lấy 62% giữa)
VAN = {
    "co-dong": ("van-co-dong", "#7CC64C", 0.85, 640, 0.92),
    "dat": ("van-dat", "#C9A26C", 0.85, 640, 0.90),
    "nuoc-ngot": ("van-nuoc-ngot", "#4DB8DC", 0.85, 768, 0.62),
    "go": ("van-go", "#A9773F", 1.0, 360, 0.90),
    "da-lat": ("van-da-lat", "#CFC6B2", 0.95, 420, 0.70),
    "ruong": ("van-ruong", "#B9B45A", 0.95, 480, 0.90),
}
VAN_KHOI = {"go", "da-lat", "ruong"}
MAU_BO = mc.hex_f("#7A5A3A")      # đất bờ ẩm sát nước
MAU_SAU = np.array([0.80, 0.86, 0.95], np.float32)


class Van:
    def __init__(self, nguon, PW, PH):
        self.nguon, self.PW, self.PH, self.nho = nguon, PW, PH, {}

    def __call__(self, ten):
        if ten not in self.nho:
            f, dich, lech, co, giua = VAN[ten]
            if not (self.nguon / f"{f}.webp").exists():
                print(f"  ! chưa có vân {f}.webp, tạm dùng cỏ")
                return self("co-dong")
            a = mc.doc(self.nguon / f"{f}.webp")[..., :3]
            h, w = a.shape[:2]
            ch, cw = int(h * giua), int(w * giua)
            a = a[(h - ch) // 2:(h - ch) // 2 + ch, (w - cw) // 2:(w - cw) // 2 + cw]
            if ten in VAN_KHOI:
                a = mc.lien_mep_cat(a)
            a = cv2.resize(a, (co, co), interpolation=cv2.INTER_AREA)
            a = mc.khop_mau(a, dich, lech)
            if ten not in VAN_KHOI:
                a = mc.lien_mep(a)
            self.nho[ten] = a
        return mc.lap(self.nho[ten], self.PW, self.PH)


def cat_decal(nguon):
    """Tờ decal-ao-suoi 4x4: lá súng, lau sậy, đá cuội, hoa dại; thu về k=2 theo cỡ ô của loại."""
    a = mc.doc(nguon / "decal-ao-suoi.webp")
    rgba = a if a.shape[2] == 4 and (a[..., 3] < 0.5).mean() > 0.05 else mc.tach_nen(a[..., :3], giu_cum=0.0)[0]
    al = rgba[..., 3] > 0.5
    nhan, _ = ndi.label(ndi.binary_dilation(al, iterations=6))
    h, w = al.shape
    hang = ["sung", "lau", "da", "hoa"]
    co = {"sung": 26, "lau": 30, "da": 18, "hoa": 16}
    out = {}
    for i, sl in enumerate(ndi.find_objects(nhan)):
        ys, xs = sl
        if (ys.stop - ys.start) * (xs.stop - xs.start) < 1500:
            continue
        loai = hang[min(3, int((ys.start + ys.stop) / 2 / h * 4))]
        m = rgba[ys, xs].copy()
        m[..., 3] *= nhan[ys, xs] == i + 1
        c = co[loai] * K
        s = max(m.shape[:2])
        m = mc.don_alpha(mc.thu_nho(m, max(2, round(m.shape[1] * c / s)), max(2, round(m.shape[0] * c / s)), 0.25))
        out.setdefault(loai, []).append(m)
    return out


def main(id_):
    THU = MAP / id_
    D = json.loads((THU / "du-lieu.json").read_text(encoding="utf-8"))
    NGUON = MAP / D["nguon"]
    W, H = D["kichThuoc"]["w"], D["kichThuoc"]["h"]
    PW, PH = W * K, H * K
    Y, X = np.mgrid[0:PH, 0:PW].astype(np.float32)
    rng = np.random.default_rng(7)
    van = Van(NGUON, PW, PH)

    # ---------- vật: thư viện + vật riêng ----------
    tv = json.loads((TV / "vat.json").read_text(encoding="utf-8"))
    at_tv = mc.doc(TV / "vat-mem.webp")
    print("vật riêng:")
    cu_r = json.loads((THU / "vat.json").read_text(encoding="utf-8")) if (THU / "vat.json").exists() else None
    at_r, muc_r, _ = tvm.dung_bo(D["vatRieng"], NGUON, "vat-rieng.webp", {i: m for i, m in (cu_r or {}).items() if m["file"] == "vat-rieng.webp"}, tvm.moc_bien())
    mc.ghi(THU / "vat-rieng.webp", at_r)
    muc = {i: {**m, "file": "../thu-vien-mem/" + m["file"], "nguon": "thư viện mềm: " + m["nguon"]} for i, m in tv.items()}
    muc.update(muc_r)
    nuoc_truoc = {c["id"]: c["nuocTruoc"] for c in D["vatRieng"] if c.get("nuocTruoc")}

    def anh_vat(i, lat=False):
        m = muc[i]
        x, y, w, h = m["khung"][0]
        a = (at_r if i in muc_r else at_tv)[y:y + h, x:x + w]
        neo = (m["neo"][0] * K, m["neo"][1] * K)
        if lat:
            a = a[:, ::-1]
            neo = (a.shape[1] - neo[0], neo[1])
        return a, neo

    # ---------- mặt nạ ----------
    nuoc_b = hinh_mask(D["nuoc"]["hinh"], PH, PW)
    sd_nuoc = -mc.kc_co_dau(nuoc_b) + (mc.nhieu(PH, PW, 60, 11) - 0.5) * 4 * K   # dương trong nước
    nuoc_a = mc.mep(-sd_nuoc)
    kc_trong = np.maximum(sd_nuoc, 0) / K   # ô, từ bờ vào nước
    kc_ngoai = np.maximum(-sd_nuoc, 0) / K  # ô, từ bờ ra đất
    duong_b = np.zeros((PH, PW), bool)
    for d in D["duong"]:
        duong_b |= hinh_mask([{"duong": d["diem"], "rong": d["rong"], "vong": d.get("vong", False)}], PH, PW)
    for q in D.get("quangTruong", []):
        duong_b |= hinh_mask([{"elip": [q["tam"][0], q["tam"][1], q["r"], q["r"]]}], PH, PW)
    duong_o = cv2.resize(duong_b.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA) >= 0.5
    sd_duong = mc.kc_co_dau(duong_b) + (mc.nhieu(PH, PW, 30, 15) - 0.5) * 5 * K
    duong_a = mc.mep(sd_duong) * (1 - nuoc_a)
    cay_a = np.zeros((PH, PW), np.float32)
    if D.get("cay"):
        sd_cay = mc.kc_co_dau(hinh_mask(D["cay"], PH, PW)) + (mc.nhieu(PH, PW, 50, 14) - 0.5) * 16 * K
        cay_a = mc.mep(sd_cay, 3.0) * (1 - nuoc_a)

    # ---------- đất ----------
    img = bien_doi_thap(van(D["nen"]), 22, 0.06)
    img = mc.tron(img, img * np.array([0.78, 0.84, 0.80], np.float32), cay_a)  # nền rừng sẫm hơn
    for i, lp in enumerate(D.get("lop", [])):
        sd = mc.kc_co_dau(hinh_mask(lp["hinh"], PH, PW)) + (mc.nhieu(PH, PW, 30, 40 + i) - 0.5) * 2 * lp.get("gon", 4) * K
        a = mc.mep(sd)
        img = img * (1 - 0.16 * (mc.mep(sd - 2.5 * K) * (1 - a))[..., None])
        tex = bien_doi_thap(van(lp["tex"]), 50 + i, 0.05)
        img = mc.tron(img, tex, a)
        img = mc.tron(img, tex * 0.8, np.clip(1 - np.abs(sd + 1.2) / 1.2, 0, 1) * a)
    duong = bien_doi_thap(van(D.get("duongTex", "dat")), 25, 0.04)
    img = img * (1 - 0.16 * (mc.mep(sd_duong - 2.5 * K) * (1 - duong_a))[..., None])
    img = mc.tron(img, duong, duong_a)
    img = mc.tron(img, duong * 0.8, np.clip(1 - np.abs(sd_duong + 1.2) / 1.2, 0, 1) * duong_a)
    # vết bánh xe: hai rãnh sẫm mảnh chạy dọc giữa đường (đường có `vet`), đứt quãng theo nhiễu
    vet = np.zeros((PH, PW), np.float32)
    for d in D["duong"]:
        if not d.get("vet"):
            continue
        p = duong_cong(d["diem"], d.get("vong", False))
        tg = np.gradient(p, axis=0)
        pt = np.stack([-tg[:, 1], tg[:, 0]], 1) / (np.linalg.norm(tg, axis=1, keepdims=True) + 1e-6)
        for lech in (-0.2, 0.2):
            q = np.round((p + pt * lech * d["rong"]) * K).astype(np.int32)
            e = np.zeros((PH, PW), np.uint8)
            cv2.polylines(e, [q], bool(d.get("vong")), 255, int(5 * K), cv2.LINE_AA)
            vet = np.maximum(vet, e.astype(np.float32) / 255)
    vet *= (mc.nhieu(PH, PW, 60, 33, 2) > 0.32) * duong_a
    img = img * (1 - 0.13 * cv2.GaussianBlur(vet, (0, 0), 1.0)[..., None])
    # bờ: đất ẩm sẫm sát nước, cỏ ven bờ hơi sẫm
    bo_a = (1 - smooth(1.5, 7, kc_ngoai)) * (1 - nuoc_a)
    img = mc.tron(img, mc.lap(np.broadcast_to(MAU_BO, (8, 8, 3)).copy(), PW, PH) * (0.9 + 0.2 * mc.nhieu(PH, PW, 8, 61, 2)[..., None]), bo_a * 0.85)
    img = img * (1 - 0.12 * ((1 - smooth(6, 16, kc_ngoai)) * (1 - nuoc_a))[..., None])

    # ---------- nước ----------
    nuoc = bien_doi_thap(van("nuoc-ngot"), 21, 0.04)
    sau = cv2.GaussianBlur(hinh_mask(D["nuoc"].get("sau", []), PH, PW).astype(np.float32), (0, 0), 12 * K)
    nuoc = nuoc * (1 - (smooth(0.1, 0.9, sau) * 0.9)[..., None] * (1 - MAU_SAU))
    day = 0.38 * (1 - smooth(0, 16, kc_trong))
    nuoc = mc.tron(nuoc, van("dat") * np.array([0.95, 1.0, 1.0], np.float32), day)
    sang = 1 - smooth(0, 6, kc_trong)
    nuoc = mc.tron(nuoc, np.clip(nuoc * 1.1 + 0.05, 0, 1), sang * 0.5)
    img = mc.tron(img, nuoc, nuoc_a)
    img = mc.tron(img, VIEN * 1.3, np.clip(1 - np.abs(sd_nuoc) / 1.2, 0, 1) * 0.5)  # nét bờ mảnh sẫm

    # ---------- decal ----------
    dc = cat_decal(NGUON)
    dk = D.get("decal", {})
    co_m = (nuoc_a < 0.01) & (duong_a < 0.01) & (cay_a < 0.5) & (kc_ngoai > 12)
    for (x, y) in poisson(co_m, dk.get("co", {}).get("hoa", 0), 40 * K, rng):
        a = dc["hoa"][rng.integers(len(dc["hoa"]))]
        dan_rgba(img, a, x - a.shape[1] // 2, y - a.shape[0] // 2)
    bo_m = (kc_ngoai < 4) & (kc_ngoai > 0) & (duong_a < 0.01)
    for (x, y) in poisson(bo_m, dk.get("bo", {}).get("da", 0), 34 * K, rng):
        a = dc["da"][rng.integers(len(dc["da"]))]
        dan_rgba(img, a, x - a.shape[1] // 2, y - a.shape[0] // 2)
    lau_m = (kc_ngoai < 6) & (kc_ngoai > 1) & (duong_a < 0.01)
    for (x, y) in poisson(lau_m, dk.get("bo", {}).get("lau", 0), 60 * K, rng):
        a = dc["lau"][rng.integers(len(dc["lau"]))]
        dan_rgba(img, a, x - a.shape[1] // 2, y - a.shape[0])
    sen_m = hinh_mask(D.get("sen", []), PH, PW) & (kc_trong > 6)
    for (x, y) in poisson(sen_m, 40, 22 * K, rng):
        a = dc["sung"][rng.integers(len(dc["sung"]))]
        dan_rgba(img, a, x - a.shape[1] // 2, y - a.shape[0] // 2)
    for ten, loai, so, cach in (("lau", "lau", 40, 26), ("hoa", "hoa", 60, 16)):
        for z in D.get(ten, []):
            m = hinh_mask([z], PH, PW) & (nuoc_a < 0.5) & (duong_a < 0.01)
            for (x, y) in poisson(m, so, cach * K, rng):
                a = dc[loai][rng.integers(len(dc[loai]))]
                dan_rgba(img, a, x - a.shape[1] // 2, y - a.shape[0] // 2)

    # ---------- khối có mặt đứng (cầu gỗ) ----------
    khoi = []
    for kb in D.get("khoi", []):
        T = hinh_mask(kb["hinh"], PH, PW)
        hh = kb["cao"] * K
        F = np.zeros_like(T)
        for dd in range(1, int(hh) + 1):
            sh = np.zeros_like(T)
            sh[dd:] = T[:-dd]
            F |= sh
        F &= ~T
        TF = T | F
        khoi.append({**kb, "T": T, "F": F, "TF": TF, "T_a": mc.mep(mc.kc_co_dau(T)), "F_a": mc.mep(mc.kc_co_dau(F)), "TF_a": mc.mep(mc.kc_co_dau(TF))})
    TF_a_tat = np.zeros((PH, PW), np.float32)
    for kb in khoi:
        TF_a_tat = np.maximum(TF_a_tat, kb["TF_a"])

    # ---------- vật: bóng ----------
    cam_rai = (cv2.distanceTransform((duong_a <= 0.01).astype(np.uint8), cv2.DIST_L2, 5) < 30 * K) | (nuoc_a > 0.01) | (TF_a_tat > 0.01)
    # vật chưa có ảnh nguồn: dùng tạm vật thư viện cùng vai (`thayTam`), có ảnh thì dựng lại là tự thay
    tam = D.get("thayTam", {})

    def hop_anh(v):
        m = muc.get(v["id"]) or muc.get(tam.get(v["id"]))
        if not m:
            return None
        w_, h_ = m["khung"][0][2] / K, m["khung"][0][3] / K
        nx = (w_ - m["neo"][0]) if v.get("lat") else m["neo"][0]
        return (v["x"] - nx, v["y"] - m["neo"][1], v["x"] - nx + w_, v["y"] - m["neo"][1] + h_)
    # vật rải (cây rừng mép) không được che vật đặt tay: bỏ cây có hình chồng lên hình vật đặt tay
    dat = [b_ for b_ in map(hop_anh, D["vat"]) if b_]
    rai = [v for v in rai_vat(D, cam_rai, rng, PH, PW)
           if not any((h := hop_anh(v)) and h[0] < q[2] - 6 and q[0] + 6 < h[2] and h[1] < q[3] and q[1] < h[3] - 20 for q in dat)]
    ds_vat = []
    for v in D["vat"] + rai:
        if v["id"] not in muc and tam.get(v["id"]) in muc:
            print(f"  ! tạm dùng {tam[v['id']]} thay {v['id']}")
            v = {**v, "id": tam[v["id"]], "goc": v["id"]}
        if v["id"] in muc:
            ds_vat.append(v)
        else:
            print(f"  ! thiếu vật {v['id']}")
    for vv in ds_vat:
        ch = muc[vv["id"]].get("chan")
        for b in ([] if not ch else ch if isinstance(ch[0], list) else [ch]):
            x0, x1 = (vv["x"] - b[2], vv["x"] - b[0]) if vv.get("lat") else (vv["x"] + b[0], vv["x"] + b[2])
            if duong_o[max(0, int(vv["y"] + b[1])):int(vv["y"] + b[3]) + 1, max(0, int(x0)):int(x1) + 1].any():
                print(f"  ! {vv['id']} ({vv['x']}, {vv['y']}) chặn đường")
    bong = np.zeros((PH, PW), np.float32)
    for vv in ds_vat:
        b = muc[vv["id"]].get("bong") or {}
        a, neo = anh_vat(vv["id"], vv.get("lat"))
        ox, oy = int(round(vv["x"] * K - neo[0])), int(round(vv["y"] * K - neo[1]))
        if b.get("kieu") == "chieu":
            dan_max(bong, chieu_bong(a, neo, b.get("dai", 0.6)) * 0.5, ox, oy)
        elif b.get("kieu") == "duoi":
            al = a[..., 3] > 0.5
            ys_, xs_ = np.nonzero(al)
            o_ = xs_[ys_ >= ys_.max() - max(3, 0.08 * (ys_.max() - ys_.min()))]
            x0, x1 = ox + o_.min() + 2 * K, ox + o_.max() - 2 * K
            y0, y1 = int(vv["y"] * K - 3 * K), int(vv["y"] * K + b.get("cao", 8) * K)
            r = min(6 * K, (y1 - y0) / 2)
            qx0, qx1, qy0, qy1 = max(0, x0 - 4), min(PW, x1 + 4), max(0, y0 - 4), min(PH, y1 + 4)
            xx, yy = X[qy0:qy1, qx0:qx1], Y[qy0:qy1, qx0:qx1]
            sd = np.sqrt(np.maximum(np.maximum(x0 + r - xx, xx - (x1 - r)), 0) ** 2 + np.maximum(np.maximum(y0 + r - yy, yy - (y1 - r)), 0) ** 2) - r
            bong[qy0:qy1, qx0:qx1] = np.maximum(bong[qy0:qy1, qx0:qx1], mc.mep(sd, 1.2) * 0.45)
        elif b.get("kieu") == "elip":
            rx, ry = b["r"]
            cx, cy = (vv["x"] + b.get("dx", 0)) * K, vv["y"] * K
            x0, x1 = int(max(0, cx - rx * K - 4)), int(min(PW, cx + rx * K + 4))
            y0, y1 = int(max(0, cy - ry * K - 4)), int(min(PH, cy + ry * K + 4))
            e = np.sqrt(((X[y0:y1, x0:x1] - cx) / (rx * K)) ** 2 + ((Y[y0:y1, x0:x1] - cy) / (ry * K)) ** 2)
            bong[y0:y1, x0:x1] = np.maximum(bong[y0:y1, x0:x1], mc.mep((e - 1) * min(rx, ry) * K, 1.2) * 0.45)
    bong_khoi = np.zeros((PH, PW), np.float32)
    bong_khoi[9 * K:, 4 * K:] = TF_a_tat[:-9 * K, :-4 * K]
    img = img * (1 - (np.maximum(bong_khoi * 0.5, bong) * (1 - TF_a_tat))[..., None] * (1 - MAU_BONG))

    # ---------- khối: mặt đứng, mặt trên, viền ----------
    for kb in khoi:
        mat = van(kb["mat"]) * kb.get("toiMat", 0.7)
        if kb.get("cot"):
            mat = mc.tron(mat, mat * 1.45, ((X / K) % kb["cot"] < 5).astype(np.float32) * 0.9)
        img = mc.tron(img, mat, kb["F_a"] * (1 - kb["T_a"]))
        tr = bien_doi_thap(van(kb["tren"]), 42, 0.05)
        tr = tr * (1 - (bong * kb["T_a"])[..., None] * (1 - MAU_BONG))
        img = mc.tron(img, tr, kb["T_a"])
        img = to_vien(img, kb["TF"], 1.5)
        net_go = np.clip(1 - np.abs(mc.kc_co_dau(kb["T"])) / 1.1, 0, 1) * ndi.binary_dilation(kb["F"], iterations=2) * kb["T_a"]
        img = mc.tron(img, VIEN, net_go * 0.85)

    # ---------- lớp nước che chân vật đứng trong nước (bánh xe): cắt từ nền đã bake, viền bọt trên ----------
    them = {}
    for vv in ds_vat:
        h_n = nuoc_truoc.get(vv["id"])
        if not h_n:
            continue
        a, neo = anh_vat(vv["id"], vv.get("lat"))
        x0 = int(round(vv["x"] * K - neo[0])) - 8
        x1 = x0 + a.shape[1] + 16
        y1 = int(round(vv["y"] * K)) + 6 * K
        y0 = y1 - (h_n + 6) * K
        crop = img[y0:y1, x0:x1].copy()
        hh, ww = y1 - y0, x1 - x0
        # mặt nước gợn sóng nhẹ (đường cong liền, không chấm), mép trên mềm 2 ô, chỉ phủ chỗ là nước của nền
        xx = np.arange(ww, dtype=np.float32)
        song = 6 * K + 1.6 * K * np.sin(xx / (9 * K) + 0.7) + 0.8 * K * np.sin(xx / (3.7 * K))
        rr = np.arange(hh, dtype=np.float32)[:, None]
        mat = np.clip((rr - song[None, :]) / (2 * K) + 0.5, 0, 1)
        al = nuoc_a[y0:y1, x0:x1] * mat
        bot = np.clip(1 - np.abs(rr - song[None, :] - 1.2 * K) / (1.4 * K), 0, 1)
        crop = mc.tron(crop, MAU_BOT, bot * 0.95)
        rgba = np.dstack([crop, al]).astype(np.float32)
        ten = f"{vv['id']}-nuoc"
        f = f"nuoc-truoc-{len(them)}.webp"
        mc.ghi(THU / f, np.pad(rgba, ((2, 2), (2, 2), (0, 0))))
        h_, w_ = rgba.shape[0] + 4, rgba.shape[1] + 4
        muc[ten] = {"file": f, "khung": [[0, 0, w_, h_]], "k": K, "fps": 0, "neo": [round((vv["x"] * K - x0 + 2) / K, 2), round((y1 - y0 + 2 - 6 * K) / K, 2) + 0.5],
                    "chan": None, "mo": False, "nguon": f"cắt từ nền dưới {vv['id']}"}
        them[ten] = {"id": ten, "x": vv["x"], "y": vv["y"], "lat": False}
    ds_vat = ds_vat + list(them.values())

    # ---------- nước động ----------
    (THU / "nuoc").mkdir(parents=True, exist_ok=True)
    for f in (THU / "nuoc").glob("*.webp"):
        f.unlink()
    rng2 = np.random.default_rng(5)
    N, ss = 512, 4
    can = np.zeros((N * ss, N * ss), np.uint8)
    for _ in range(40):
        x, y = rng2.uniform(0, N), rng2.uniform(0, N)
        dai, day_ = rng2.uniform(6, 13), rng2.uniform(2.0, 3.0)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                cv2.line(can, (int((x + ox - dai / 2) * ss), int((y + oy) * ss)), (int((x + ox + dai / 2) * ss), int((y + oy) * ss)), 255, int(day_ * ss), cv2.LINE_AA)
    al = cv2.resize(can.astype(np.float32) / 255, (N, N), interpolation=cv2.INTER_AREA)
    mc.ghi(THU / "nuoc" / "lap-lanh.webp", np.dstack([np.broadcast_to(MAU_BOT, (N, N, 3)), al]).astype(np.float32))
    bot = []
    for i, bs in enumerate(D.get("bot", [])):
        src = hinh_mask(bs["hinh"], PH, PW)
        kc = cv2.distanceTransform((~src).astype(np.uint8), cv2.DIST_L2, 5) / K
        n = mc.nhieu(PH, PW, 12, 90 + i, 3)
        nguong = 0.38 + 0.5 * np.clip(kc / bs["rong"], 0, 1)
        a = np.maximum(mc.mep((nguong - n) * 60, 0.9) * (kc < bs["rong"]), src * (n > 0.3)) * nuoc_a
        for r in range(0, PH, MANH_BOT):
            for c in range(0, PW, MANH_BOT):
                m = a[r:r + MANH_BOT, c:c + MANH_BOT]
                if m.max() < 0.05:
                    continue
                f = f"nuoc/bot-{i}-{c // MANH_BOT}-{r // MANH_BOT}.webp"
                mc.ghi(THU / f, np.dstack([np.broadcast_to(MAU_BOT, m.shape + (3,)), m]).astype(np.float32))
                bot.append({"file": f, "x": c // K, "y": r // K, "w": m.shape[1] // K, "h": m.shape[0] // K, "dich": [0, 0], "chuKy": 1.6, "pha": 0.37 * i})

    # ---------- va chạm, nước ----------
    o = lambda m, t=0.5: cv2.resize(np.asarray(m, np.float32), (W, H), interpolation=cv2.INTER_AREA) >= t  # noqa: E731
    o_nuoc = o(nuoc_a)
    di = ~o_nuoc & ~o(cay_a)
    for kb in khoi:
        di |= o(kb["T"])
        di &= ~(o(kb["F"], 0.3) & ~o(kb["T"]))
    le = D["camDi"]["le"]
    khung = np.zeros_like(di)
    khung[le:H - le, le:W - le] = True
    di &= khung
    for c in D.get("cong", []):
        x, y, w, h = c["vung"]
        di[y:y + h, x:x + w] |= ~o_nuoc[y:y + h, x:x + w]
    nuoc_o = o_nuoc & ~np.any([o(kb["T"]) for kb in khoi] or [np.zeros((H, W), bool)], axis=0)
    loai_o = np.full((H, W), -1, np.int16)
    ds_loai = [D["nuocMacDinh"]] + [v["loai"] for v in D["nuocVung"]]
    loai_o[nuoc_o] = 0
    for i, v in reversed(list(enumerate(D["nuocVung"]))):
        loai_o[mc.da_giac(H, W, v["poly"]) & nuoc_o] = i + 1
    ds_nuoc = []
    for li, loai in enumerate(ds_loai):
        if (loai_o == li).any():
            ds_nuoc += [{"loai": loai, "poly": p} for p, _ in da_giac_tu_ras(loai_o == li, lo=False)]
    di_duoc = [{"ngoai": p, "lo": lo} for p, lo in da_giac_tu_ras(di)]

    # ---------- mảnh nền, JSON ----------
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
    dung = sorted({v["id"] for v in ds_vat})
    vat_json = {i: {kk: vv for kk, vv in muc[i].items() if kk not in ("bong", "nuocTruoc")} for i in dung}
    (THU / "vat.json").write_text(json.dumps(vat_json, ensure_ascii=False, indent=1), encoding="utf-8")
    gon = [[v["x"], v["y"] + 3, round(muc[v["id"]]["khung"][0][2] / K / 110, 2)] for v in ds_vat if muc[v["id"]].get("noi")]
    out = {
        "id": D["id"], "ten": D["ten"], "o": 16, "mem": {"k": K},
        "kichThuoc": {"w": W, "h": H}, "spawn": D["spawn"], "nen": nen, "taiNguyen": {"baoTruoc": 128},
        "vat": [{"id": v["id"], "x": v["x"], "y": v["y"] + (1 if v["id"] in them else 0), "lat": bool(v.get("lat")),
                 **({"noi": True} if muc[v["id"]].get("noi") else {})} for v in ds_vat],
        "diDuoc": di_duoc, "nuoc": ds_nuoc, "npc": [], "conVat": [], "cong": D.get("cong", []),
        "nuocMem": {"lapLanh": {"file": "nuoc/lap-lanh.webp", "co": N // K, "alpha": 0.5, "toc": D.get("lapLanh", {}).get("toc", [2, 1])},
                    "bot": bot, "gon": gon + D.get("gon", [])},
    }
    (THU / f"{id_}.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    xem = img.copy()
    for vv in sorted(ds_vat, key=lambda q: (q["y"], q["id"] in them)):
        a, neo = anh_vat(vv["id"], vv.get("lat")) if vv["id"] not in them else (mc.doc(THU / muc[vv["id"]]["file"]), (muc[vv["id"]]["neo"][0] * K, muc[vv["id"]]["neo"][1] * K))
        dan_rgba(xem, a, int(round(vv["x"] * K - neo[0])), int(round(vv["y"] * K - neo[1])))
    SOI.mkdir(parents=True, exist_ok=True)
    mc.ghi(SOI / f"{id_}-nen-k2.png", xem)
    mc.ghi(THU / "xem" / "map-toan-canh.png", cv2.resize(xem, (W, H), interpolation=cv2.INTER_AREA))
    soi = cv2.resize(xem, (W, H), interpolation=cv2.INTER_AREA) * 0.55
    soi[di] = soi[di] * 0.6 + np.array([0.25, 0.6, 0.25]) * 0.4 + 0.08
    for q in ds_nuoc:
        cv2.polylines(soi, [np.array(q["poly"], np.int32)], True, (0.1, 0.3, 1.0), 1)
    mc.ghi(SOI / f"{id_}-va-cham.png", soi)
    print(f"nền {PW}x{PH} px, {len(nen)} mảnh; vật {len(ds_vat)}; đi được {int(di.sum())} ô; nước {len(ds_nuoc)} đa giác; bọt {len(bot)} mảnh")
    if D.get("phacThao"):
        doi_chieu(D, THU, o_nuoc, duong_o, ds_vat, muc, cv2.resize(xem, (W, H), interpolation=cv2.INTER_AREA))


def doi_chieu(D, THU, o_nuoc, duong_o, ds_vat, muc, anh):
    """Chồng phác thảo (map/phac-thao/<phacThao>.json, cùng toạ độ ô) lên ảnh map 1 px mỗi ô và đo lệch: IoU mặt nước, đường;
    độ lệch tâm các vật mốc (`doiChieu`). Ra xem/chong-phac-thao.png (viền xanh nước, cam đường, đỏ hộp vật trong phác thảo)."""
    S = json.loads((MAP / "phac-thao" / f"{D['phacThao']}.json").read_text(encoding="utf-8"))
    W, H = D["kichThuoc"]["w"], D["kichThuoc"]["h"]

    def hinh(h):
        if "dagiac" in h:
            return {"poly": h["dagiac"]}
        if "duong" in h:
            return {"duong": h["duong"], "rong": h["rong"]}
        return {k: h[k] for k in ("rect", "elip", "bo") if k in h}
    o = lambda m: cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA) >= 0.5  # noqa: E731
    nuoc_s = o(hinh_mask([hinh(h) for h in S["hinh"] if h["mau"] == "nuoc"], H * K, W * K))
    duong_s = o(hinh_mask([hinh(h) for h in S["hinh"] if h["mau"] == "dat" and "duong" in h], H * K, W * K))
    iou = lambda a, b: float((a & b).sum() / max(1, (a | b).sum()))  # noqa: E731
    ket = {"iouNuoc": round(iou(o_nuoc, nuoc_s), 3), "iouDuong": round(iou(duong_o, duong_s), 3), "vat": []}
    out = anh.copy()
    for m, mau in ((nuoc_s, (0.1, 0.35, 1.0)), (duong_s, (1.0, 0.55, 0.1))):
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(out, cs, -1, mau, 2)
    for dc in D.get("doiChieu", []):
        v = next((q for q in ds_vat if q.get("goc", q["id"]) == dc["vat"]), None)
        if not v:
            continue
        m = muc[v["id"]]
        w_, h_ = m["khung"][0][2] / K, m["khung"][0][3] / K
        tam = (v["x"] - m["neo"][0] + w_ / 2, v["y"] - m["neo"][1] + h_ / 2)
        x0, y0, x1, y1 = dc["phacThao"]
        ts = ((x0 + x1) / 2, (y0 + y1) / 2)
        ket["vat"].append({"ten": dc["ten"], "lech": [round(tam[0] - ts[0]), round(tam[1] - ts[1])]})
        cv2.rectangle(out, (int(x0), int(y0)), (int(x1), int(y1)), (0.9, 0.1, 0.1), 2)
        cv2.circle(out, (int(tam[0]), int(tam[1])), 6, (0.9, 0.1, 0.1), -1)
    mc.ghi(THU / "xem" / "chong-phac-thao.png", np.clip(out, 0, 1))
    (SOI / f"{D['id']}-do-lech.json").write_text(json.dumps(ket, ensure_ascii=False, indent=1), encoding="utf-8")
    print("đối chiếu phác thảo:", json.dumps(ket, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
