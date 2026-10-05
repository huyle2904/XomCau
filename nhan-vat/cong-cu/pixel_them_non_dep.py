"""PB4: nón, mũ riêng của NPC, NPC động (sheet GPT Image 2 vẽ trên cậu bé mặc định, tách như NON_KHAC) và dép, giày riêng
(vẽ code trên mặt nạ chân). Nạp bởi dung_pixel.py (them(ctx))."""
import copy
import hashlib
import json
import pickle

import cv2
import numpy as np

# sheet nhan-vat/nguon/pixel/<tệp>.webp: 2 hàng (món) x 5 hướng, cậu bé mặc định đội món
SHEET_NON = [
    ("npc-non-cong-an-bao-ho", ["mu-cong-an", "mu-bao-ho"]),
    ("npc-non-cao-boi-kiem-lam", ["mu-cao-boi", "mu-kiem-lam"]),
    ("npc-non-len-rong-vanh", ["mu-len", "non-rong-vanh"]),
    ("npc-non-luoi-trai", ["mu-luoi-trai-reu", "mu-luoi-trai-xanh"]),
]
LE_NGANG = 20  # px lề hai bên khung đầu: vành mũ cao bồi, mũ kiểm lâm rộng hơn khung đứng

HONG = ("#F586BA", "#CC6890", "#CC6890", "#F7B3C9")
DA_DEN = ("#5D5968", "#4C4855", "#3B3742", "#5D5968")
VAI_DEN = ("#4C4855", "#3B3742", "#3B3742", "#5D5968")


def giay_kin(dp, body, v, mau, de, sang=None):
    """Giày kín: dép + bàn chân (da chân sát dép 3 px) đổi màu 3 tông, viền cổ giày; mỗi chiếc, mỗi cột: ô dưới cùng là đế
    màu de, ô trên cùng màu sang (bóng da) nếu có."""
    dep = v["dep"]
    if not dep.any():
        return np.full(body.shape, -1, np.int32)
    chan = v["chan"]
    ban = np.isfinite(dp.dia_ly(chan, chan & dp.ke4(dep), 3)) & chan
    vung = dep | ban
    out = dp.to_lai(body, vung, dp.doi_tong(*mau))
    out[ban & dp.ke4(chan & ~ban)] = dp.IV
    trong = vung & ~np.isin(out, [dp.IV, dp.IV2])
    n, lab = cv2.connectedComponents(vung.astype(np.uint8), connectivity=8)
    for i in range(1, n):
        t = trong & (lab == i)
        for x in np.where(t.any(0))[0]:
            ys = np.where(t[:, x])[0]
            out[ys.max(), x] = dp.I(de)
            if sang and len(ys) > 2:
                out[ys.min(), x] = dp.I(sang)
    return out


def bat_sheet_non(ctx, ten):
    """Bắt lưới sheet nón NPC bằng cả bảng trừ màu cấm gốc (trong bảng map): màu vải PB4 nối thêm (cấm với sheet cũ để nón
    PB2 không đổi pixel) được dùng, nên mũ rêu, mũ công an bắt đúng xanh. Có đệm trong %TEMP%."""
    dp, PL = ctx.dp, ctx.dp.PL
    n_map = len(json.loads(PL.BANG_MAP.read_text(encoding="utf-8"))["mau"])
    B2 = copy.copy(ctx.B)
    B2.cam = [i for i in ctx.B.cam if i < n_map]
    p = dp.NGUON / f"{ten}.webp"
    k = dp.k_theo_than(ten, ctx.REF["xuong"])
    khoa = hashlib.sha1(f"{p.stat().st_mtime_ns}{k}{ctx.B.hex}{B2.cam}{PL.__file__}".encode()).hexdigest()
    dem = dp.DEM.with_name(f"xomcau-pixel-dem-{ten}.pkl")
    if dem.exists():
        d = pickle.loads(dem.read_bytes())
        if d["khoa"] == khoa:
            return d["o"]
    a = PL.nap_sheet(p)
    o = [[dp.loc_nhom(dp.khu_dom(PL.bat_hinh(a, hop, k, B2)), dp.IDA) for hop in hang] for hang in PL.cat_hinh(a, 5)]
    dem.write_bytes(pickle.dumps({"khoa": khoa, "o": o}))
    return o


def bo_vien_le(dp, img):
    """Bỏ viền không sát vải nón (viền tóc lòi dưới vành kéo theo thành tua), kẻ lại viền ngoài."""
    vien = np.isin(img, [dp.IV, dp.IV2])
    vai = (img >= 0) & ~vien
    giu = vai | (vien & dp.gian(vai, 1))
    out = np.where(giu, img, -1)
    out[dp.bien_ngoai(giu) & vai & ~dp.gian(vien & giu, 0)] = dp.IV
    return out


def lap_toc(img, co_toc):
    """Ô màu tóc (bỏ khi tách) nằm kín trong nón (dải mũ cao bồi nâu sẫm trùng màu tóc) lấy lại từ bản tách giữ tóc;
    ô tóc thông ra ngoài (tóc lòi dưới vành) vẫn bỏ."""
    trong = img < 0
    n, lab = cv2.connectedComponents(trong.astype(np.uint8), connectivity=4)
    bien = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    lo = trong & ~np.isin(lab, bien) & (co_toc >= 0)
    out = img.copy()
    out[lo] = co_toc[lo]
    return out


def them(ctx):
    dp = ctx.dp
    for ten, ids in SHEET_NON:
        hang = bat_sheet_non(ctx, ten)
        for id_, Fs in zip(ids, hang):
            def lop(h, Fs=Fs):
                R, Fn = ctx.REF[h], Fs[dp.HUONG.index(h)]
                ndx, ndy = dp.khop_non(R, Fn, dp.CAT[h])
                Rp = np.pad(R, ((0, 0), (LE_NGANG, LE_NGANG)), constant_values=-1)
                hop = ctx.dau[h]["hop"]
                tach = lambda giu: dp.tach_non_khac(Fn, Rp, ndx + LE_NGANG, ndy, dp.CAT[h], day=hop[1] + 3 if hop else None,
                                                    giu_toc=giu)
                img, gx, gy = tach(False)
                return bo_vien_le(dp, lap_toc(img, tach(True)[0])), gx - LE_NGANG, gy
            ctx.dau_lop(f"non/{id_}", lop)

    ctx.khung("dep/dep-lao-hong", lambda body, v, h, k, cx, g: dp.to_lai(body, dp.lop_vung(body, v["dep"], v["vien"]) >= 0,
                                                                          dp.doi_tong(*HONG)))
    ctx.khung("dep/giay-da-den", lambda body, v, h, k, cx, g: giay_kin(dp, body, v, DA_DEN, "#3B3742", "#878378"))
    ctx.khung("dep/giay-vai-den", lambda body, v, h, k, cx, g: giay_kin(dp, body, v, VAI_DEN, "#EADBBD"))
