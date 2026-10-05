"""Gương mặt và tóc NPC (plugin của dung_pixel.py).

Đầu trọc nền: bỏ chỏm và vệt mép tóc trên trán (nền dưới mọi tóc, cũng là đầu trọc thật của NPC dau-troc).
Gương mặt (lớp mat, 3 hướng có mặt x 4 biểu cảm): nam (Tươi), nu (Xinh) lấy từ sheet AI dáng, trán để trống cho đầu nền hiện;
ong (Cụ ông), ba (Cụ bà), ngau (Giang hồ) từ sheet GPT Image 2 nguon/pixel/mat-<id>.webp (tượng bán thân bộ mặc định, 4 hàng
biểu cảm x 3 cột hướng): bắt lưới, khớp mặt nạ da vào đầu tham chiếu, lấy vùng mặt trong sọ nền (từ trên mày) và râu dưới cằm.
Tên, thứ tự gương mặt: nhan-vat/du-lieu.json mục guongMat.
Tóc NPC vẽ code: toc-ong-ba (tóc ngắn bạc, hói trán), toc-bui (tóc nữ bỏ đuôi, búi sau gáy có trâm), toc-bui-bac,
toc-no-hong (đuôi ngựa, nơ hồng), dau-troc (đầu trọc nền + vệt bóng).
"""
import cv2
import numpy as np
from scipy import ndimage

KIEU = ("binh-thuong", "vui", "ngac-nhien", "chop-mat")  # hàng sheet mặt
HUONG_MAT = ("xuong", "xuong-trai", "trai")  # cột sheet mặt
TOC_MOI = {"toc-ong-ba": "ong", "toc-bui": "nu", "toc-bui-bac": "ba", "toc-no-hong": "nu", "dau-troc": "nam"}

# ký tự mẫu -> màu (V viền, h trắng, p P k nơ, y Y vệt bóng)
HEX = {"V": "#3F2E2B", "h": "#F6F2E8", "p": "#F586BA", "P": "#F6AEE9", "k": "#E7226B", "y": "#F0C254", "Y": "#F9D78A"}
BAC = ("#D7D5D4", "#F6F2E8", "#A1A09B")  # tóc bạc: giữa, sáng, sợi tối
BAC_GIUA = "#BDBBB8"  # xám bạc: tông giữa tóc búi bạc (tóc AI hạ một bậc)
MAU_CODE = {BAC_GIUA: "xám bạc giữa tóc búi bạc (đổi tông bằng code)"}  # dung_pixel nối cuối bảng, sheet AI không bắt vào
NAU = ("#4A3A3A", "#5E4C4C", "#3F2E2B")  # tóc đen nâu (toc-bui): giữa, sáng, tối

# tâm búi toc-bui (y, x) theo toạ độ đầu nền; búi tròn 13x11 nằm ở gáy, nửa ngoài bóng đầu ở hướng nghiêng, chéo
BUI_TAM = {"xuong-trai": (31, 70), "trai": (36, 68), "len-trai": (42, 62), "len": (54, 33)}
NO = [".VV.........VV.",
      "VPPVV.....VVPPV",
      "VPpppVVVVVpppPV",
      "VPpppVkkkVpppkV",
      "VppppVkkkVppkkV",
      "VpkkVVVVVVVkkkV",
      ".VVV.VkV.VkVVV.",
      ".....VkV.VkV...",
      "......V...V...."]
BONG = [".YYY.", "YhhY.", "Yh..."]  # vệt bóng đầu trọc
YC = {"xuong": 43, "xuong-trai": 43, "trai": 43, "len-trai": 44, "len": 44}  # hàng trên tai: trên nó là sọ


def them(ctx):
    dp, B = ctx.dp, ctx.B
    I, IV, IV2 = dp.I, dp.IV, dp.IV2
    FC = [I(dp.DA[0]), I(dp.DA[1])]
    IDO = [I(x) for x in dp.DO]
    LD = ctx.LD

    def put(out, rows, x, y, lat=False):
        for dy, r in enumerate(rows):
            for dx, ch in enumerate(r[::-1] if lat else r):
                yy, xx = y + dy, x + dx
                if ch != "." and 0 <= yy < out.shape[0] and 0 <= xx < out.shape[1]:
                    out[yy, xx] = I(HEX[ch])

    def vien(t, giu=()):
        m = t >= 0
        t[dp.bien_ngoai(m) & ~np.isin(t, [IV, IV2, *giu])] = IV
        return t

    def doi_toc(img, mau):
        """Đổi 2 tông tóc; nét tối bên trong khối tóc (sợi tóc, không phải viền ngoài) thành tông tối của màu mới."""
        out = img.copy()
        out[img == dp.ITOC[0]] = I(mau[0])
        out[img == dp.ITOC[1]] = I(mau[1])
        trong = np.isin(img, [IV, IV2]) & ~dp.bien_ngoai(img >= 0) & dp.co(img >= 0, 1)
        out[trong] = I(mau[2])
        return out

    # ---- đầu trọc nền: mở hình (bỏ chỏm), trên tai bỏ vệt mép tóc, lọc tông da
    troc = {}
    for h in dp.HUONG:
        T = ctx.dau[h]["troc"]
        m = T >= 0
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
        mo = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, k).astype(bool)
        yc = YC[h]
        m[:yc] &= mo[:yc]
        out = np.where(m, T, -1)
        ys = np.arange(T.shape[0])[:, None]
        bien = dp.bien_ngoai(m)
        tren = (ys < yc) & m & ~bien
        rem = tren & ~np.isin(out, FC)
        out = dp.gan_nhat(out, np.isin(out, FC) & ~rem, rem)
        out[tren] = dp.loc_nhom(out, FC, 3)[tren]
        out[bien & (ys < yc)] = IV
        troc[h] = out
        LD[h]["dau-troc"] = (out, 0, 0)

    # ---- mặt: vị trí mắt, miệng của mặt nam theo hướng
    pos = {}
    for h in HUONG_MAT:
        M = LD[h]["mat/nam/binh-thuong"][0]
        e, mo = dp.nhan_mat(M)
        pos[h] = dict(mat=sorted(tuple(int(v) for v in b) for _, b in e), mieng=tuple(int(v) for v in mo[1]) if mo else None)

    def vua(a, shape):
        o = np.full(shape, -1, np.int32)
        hh, ww = min(shape[0], a.shape[0]), min(shape[1], a.shape[1])
        o[:hh, :ww] = a[:hh, :ww]
        return o

    def don_tran(M, h):
        """Mặt sheet AI: trán trong suốt (đầu nền hiện), vệt mép tóc sát mắt lấy màu đầu nền."""
        et = pos[h]["mat"][0][1]
        out = M.copy()
        out[:et - 2] = -1
        e, mo = dp.nhan_mat(M)
        net = np.zeros(M.shape, bool)
        for m, _ in e:
            net |= m
        if mo:
            net |= mo[0]
        toi = np.isin(out, [IV, IV2]) & ~net & (np.arange(M.shape[0])[:, None] < et + 4)
        out[toi] = vua(troc[h], M.shape)[toi]
        return out

    for h in HUONG_MAT:
        for g in ("nam", "nu"):
            M = don_tran(LD[h][f"mat/{g}/binh-thuong"][0], h)
            for kieu in KIEU:
                LD[h][f"mat/{g}/{kieu}"] = (M if kieu == "binh-thuong" else dp.bieu_cam(M, kieu), 0, 0)

    # ---- mặt từ sheet AI (nguon/pixel/mat-<id>.webp: 4 hàng biểu cảm KIEU x 3 cột hướng HUONG_MAT, tượng bán thân bộ mặc định)
    bang = dp.BANG_NGUOI + dp.DO + ["#C68236", "#F0C254", "#C4623D"]
    da_ai = [I(h) for h in dp.DA]
    vung = {}  # h -> mặt nạ vùng mặt lấy từ AI (trong sọ nền, co 1 px giữ viền nền; từ trên mày xuống)
    for h in HUONG_MAT:
        r = dp.co(troc[h] >= 0, 1)
        r[:pos[h]["mat"][0][1] - 10] = False
        vung[h] = r

    def tam_mat(G, n):
        """Tâm n mắt của lưới AI, xếp theo x: khối tối nằm trong da (cao >= 3); bỏ lông mày (khối có khối khác ngay dưới, chồng
        cột), rồi lấy n khối trên cùng (miệng, ria nằm dưới mắt)."""
        toi = np.isin(G, [IV, IV2])
        sl, lab, st, ct = cv2.connectedComponentsWithStats(toi.astype(np.uint8), connectivity=8)
        da = np.isin(G, da_ai)
        ung = []
        for i in range(1, sl):
            m = lab == i
            vien_ = dp.bien_ngoai(dp.gian(m, 1)) & ~m
            if st[i, 4] >= 6 and st[i, 3] >= 3 and da[vien_].mean() > 0.8:
                ung.append((st[i], ct[i]))
        may = [j for j, (s, _) in enumerate(ung) if any(
            0 < t[1] - s[1] <= 10 and min(s[0] + s[2], t[0] + t[2]) - max(s[0], t[0]) >= 2 for t, _ in ung)]
        con = sorted([u for j, u in enumerate(ung) if j not in may], key=lambda u: u[1][1])[:n]
        return sorted([c for _, c in con], key=lambda c: c[0])

    def tam_ref(h):
        return [(x + w / 2, y + hh / 2) for x, y, w, hh in pos[h]["mat"]]

    def lech_bong(G0, G):
        """Dời ô G về ô G0 cùng cột (cùng người, cùng tóc): khớp bóng hình nửa trên."""
        A0, A = (G0 >= 0).astype(np.int32), (G >= 0).astype(np.int32)
        n = int(A0.shape[0] * 0.6)
        tot = (-1, 0, 0)
        for dy in range(-6, 7):
            for dx in range(-6, 7):
                S = dp.dich(A, dx, dy, A0.shape, 0)[:n] > 0
                giao, hop = (S & (A0[:n] > 0)).sum(), (S | (A0[:n] > 0)).sum()
                if giao / hop > tot[0]:
                    tot = (giao / hop, dx, dy)
        return tot[1], tot[2]

    def mat_ai(ten, ncot=3, theo_mat=True, bo_toc=False):
        """Lớp mặt từ sheet AI (ncot cột hướng, 3 cột đầu là HUONG_MAT); trả mặt theo (hướng, biểu cảm).
        Cỡ khối: bắt thử ở 3,3 rồi chỉnh theo khoảng cách hai mắt (theo_mat) hoặc bề ngang da ở hàng mắt (tai tới tai) của mặt
        trước so với mặt Tươi."""
        a = dp.PL.nap_sheet(dp.NGUON / f"{ten}.webp")
        g0 = dp.ep_bang(dp.PL.bat_hinh(a, dp.PL.cat_hinh(a, ncot)[0][0], 3.3, B), bang)
        (x0, y0), (x1, _) = tam_mat(g0, 2)
        (r0, ry), (r1, _) = tam_ref("xuong")
        if theo_mat:
            ti = (x1 - x0) / (r1 - r0)
        else:
            xs_ai = np.where(np.isin(g0[int(round(y0))], da_ai))[0]
            xs_ref = np.where(np.isin(troc["xuong"][int(round(ry))], da_ai))[0]
            ti = (xs_ai.max() - xs_ai.min()) / (xs_ref.max() - xs_ref.min())
        o = ctx.sheet(ten, round(3.3 * ti, 3), bang, ncot=ncot)
        ra = {}
        for c, h in enumerate(HUONG_MAT):
            ref = tam_ref(h)
            ai = tam_mat(o[0][c], len(ref))
            dx0 = round(np.mean([p[0] for p in ref]) - np.mean([p[0] for p in ai]))
            dy0 = round(np.mean([p[1] for p in ref]) - np.mean([p[1] for p in ai]))
            for r_, kieu in enumerate(KIEU):
                ex, ey = lech_bong(o[0][c], o[r_][c]) if r_ else (0, 0)
                S = dp.dich(o[r_][c], dx0 + ex, dy0 + ey, (84, troc[h].shape[1]))  # cao hơn đầu: râu dưới cằm
                v = np.zeros(S.shape, bool)
                v[:vung[h].shape[0]] = vung[h]
                out = np.where(v & (S >= 0), S, -1)
                if bo_toc:  # tóc AI lọt vào vùng mặt (thái dương, sau tai): bỏ, chỉ giữ mày (khối bạc nhỏ nằm trọn trong da)
                    _, lab, st, _ = cv2.connectedComponentsWithStats(np.isin(out, ibac).astype(np.uint8), connectivity=8)
                    ngoai = dp.gian(out < 0, 1)
                    for l in range(1, lab.max() + 1):
                        if st[l, 4] > 40 or (ngoai & (lab == l)).any():
                            out[lab == l] = -1
                # râu (ông): khối màu râu bạc (trắng xám, xám) dưới miệng quanh giữa cằm, nối từ trong mặt hoặc mép cằm xuống,
                # viền lại 1 px; áo ba lỗ là trắng lụa nên không lẫn
                cx = int(round(np.mean([p[0] for p in ref]))) if h != "trai" else int(ref[0][0]) - 3
                y_m = pos[h]["mat"][0][1] + 9
                cot = np.zeros(S.shape, bool)
                cot[y_m:vung[h].shape[0] + 12, max(0, cx - (10 if h == "trai" else 5)):cx + 6] = True  # râu dê: hẹp, dài
                bac = np.isin(S, dp.ITRANG if h == "trai" else dp.ITRANG[1:]) & cot  # hướng ngang râu không chạm áo
                if bac.sum() >= 8:
                    _, lab = cv2.connectedComponents(bac.astype(np.uint8), connectivity=8)
                    goc = bac & (np.arange(S.shape[0])[:, None] <= vung[h].shape[0] + 4)  # râu bắt đầu quanh mép cằm
                    rau = np.isin(lab, [l for l in np.unique(lab[goc]) if l])
                    rau |= dp.co(dp.gian(rau, 1), 1) & np.isin(S, dp.ITRANG)  # lấp chấm sáng trong râu
                    for x_ in np.unique(np.where(rau)[1]):  # nối râu lên cằm (khe giữa cằm nền và râu AI)
                        yv, yr = np.where(v[:, x_])[0], np.where(rau[:, x_])[0]
                        if len(yv) and yr.min() > yv.max() + 1:
                            rau[yv.max() + 1:yr.min(), x_] = True
                            S[yv.max() + 1:yr.min(), x_] = I(dp.TRANG[1])
                    out[rau] = S[rau]
                    out[dp.ke4(rau) & ~rau & ~v & (out < 0)] = IV
                ra[(h, kieu)] = out
        return ra

    VANG = (I("#F0C254"), I("#F9D78A"))

    def ve_bui(t, cy, cx, mau, r=1.0, tho=2):
        """Búi tròn 13x11 (nhân r) tâm (cy, cx): 3 tông (sáng trên trái, tối mép dưới phải), vòng quấn 1 px, viền; trâm vàng
        ngắn cắm chéo từ trong búi ra phía trên phải, thò ngoài búi tho px (hướng sau 0: búi nằm trên tóc, trâm không chọc ra đầu)."""
        giua, sang, toi = (I(x) for x in mau)
        ys, xs = np.mgrid[0:t.shape[0], 0:t.shape[1]]
        u, v = (xs - cx) / (6.6 * r), (ys - cy) / (5.6 * r)
        m = u ** 2 + v ** 2 <= 1
        t[m] = giua
        t[m & ((xs - cx + 2.5 * r) ** 2 / (9 * r * r) + (ys - cy + 2.5 * r) ** 2 / (3.2 * r * r) <= 1)] = sang
        t[m & (u ** 2 + v ** 2 > 0.45) & (u + v > 0.55)] = toi
        quan = m & (np.abs((xs - cx) ** 2 / (16 * r * r) + (ys - cy - 2.2 * r) ** 2 / (6.5 * r * r) - 1) < 0.28) & (ys <= cy + r)
        t[quan] = toi  # vòng quấn
        t[m & dp.bien_ngoai(m)] = IV
        ra = next(k for k in range(1, 30) if (k / (6.6 * r)) ** 2 + ((1 + k // 2) / (5.6 * r)) ** 2 > 1)  # k đầu tiên ra khỏi búi
        for k in range(1, ra + tho):
            x_, y_ = cx + k, cy - 1 - k // 2
            if 0 <= y_ < t.shape[0] and 0 <= x_ < t.shape[1]:
                t[y_, x_] = VANG[1] if k == ra + tho - 1 else VANG[0]

    # ---- tóc búi bạc: sheet GPT Image 2 (nguon/pixel/toc-bui-bac.webp, 1 hàng 5 hướng, người đứng bộ mặc định). Đầu AI nhỏ
    # hơn so với thân nên không khớp theo thân (toc_ngoai để lộ sọ nền): bắt ở cỡ đầu AI rộng hơn sọ nền ~4 px, dời khớp bóng
    # đầu với đầu trọc nền; lấy ô màu bạc, trâm vàng (bạc trùng trắng áo: bỏ khối bắt đầu dưới cằm), nét tối trong tóc.
    sheet_bac = ctx.sheet("toc-bui-bac", round(dp.k_theo_than("toc-bui-bac", ctx.REF["xuong"]) * 0.93, 3), dp.BANG_RONG)[0]
    mau_bac = [I(x) for x in BAC + ("#F0C254", "#E7AC1F", "#F9D78A")]
    nau = [I(x) for x in ("#5E4C4C", "#4A3A3A", "#804F2B")]

    def toc_bac(h):
        F, T = sheet_bac[dp.HUONG.index(h)], troc[h] >= 0
        A = (F >= 0).astype(np.int32)
        tot = (-1, 0, 0)
        for dy in range(-25, 10):
            for dx in range(-20, 21):
                S = dp.dich(A, dx, dy, T.shape, 0) > 0
                hop = (S | T).sum()
                if hop and (S & T).sum() / hop > tot[0]:
                    tot = ((S & T).sum() / hop, dx, dy)
        _, dx, dy = tot
        cao = dp.CAT[h] + 14  # búi hướng sau xuống dưới cằm nền
        S = dp.dich(F, dx, dy, (cao, T.shape[1] + 16))
        m = np.isin(S, mau_bac)
        _, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
        m = np.isin(lab, [i for i in range(1, lab.max() + 1) if st[i, 4] >= 40 and st[i, 1] < dp.CAT[h] - 4])
        m = ndimage.binary_fill_holes(m | (dp.gian(m, 1) & np.isin(S, [IV, IV2]) & ~dp.gian(np.isin(S, da_ai), 0)))
        kin = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool) & ~m  # khe búi - tóc
        # sọ nền lòi ra ngoài tóc AI (đỉnh, sườn trên trán hoặc trên tai): tô tông giữa
        so = np.zeros(m.shape, bool)
        so[:T.shape[0], :T.shape[1]] = T
        so[pos[h]["mat"][0][1] - 8 if h in pos else YC[h]:] = False
        hut = so & ~m & ~kin
        # tông: AI sáng quá (bạc gần trắng phẳng) -> hạ một bậc: sáng thành giữa, giữa thành xám bạc; chấm nâu lẫn thành tối
        out = np.where(m, S, -1)
        out = np.select([out == I(BAC[1]), out == I(BAC[0]), np.isin(out, nau)], [I(BAC[0]), I(BAC_GIUA), I(BAC[2])], out)
        out[hut] = I(BAC_GIUA)
        out[kin] = I(BAC[2])
        return vien(out, mau_bac[3:]), 0, 0

    def nep_nhan(img, h):
        """Nếp nhăn 1 px (cụ ông): hai vạch ngang trán giữa hai mắt, chân chim hai vạch chéo ở đuôi mắt; chỉ vẽ trên da."""
        out = img.copy()
        n_ = I("#C68236")
        da = np.isin(out, da_ai)
        mats = pos[h]["mat"]
        et = mats[0][1]
        cx = int(round(np.mean([x + w / 2 for x, _, w, _ in mats]))) if h != "trai" else mats[0][0] + 3
        diem = [(et - 6, x) for x in range(cx - 4, cx + 4)] + [(et - 4, x) for x in range(cx - 3, cx + 3)]
        for i, (x, y, w, hh) in enumerate(mats):
            ngoai = x + w + 1 if (h == "trai" or i == 1) else x - 2  # đuôi mắt
            huong_ = 1 if (h == "trai" or i == 1) else -1
            for j in range(2):
                diem += [(y + 3 + j * 3, ngoai), (y + 4 + j * 3, ngoai + huong_)]
        for y, x in diem:
            if 0 <= y < out.shape[0] and 0 <= x < out.shape[1] and da[y, x]:
                out[y, x] = n_
        return out

    ibac = [I(x) for x in BAC]
    for id_ in ("ong", "ba", "ngau"):
        for (h, kieu), img in mat_ai(f"mat-{id_}", 5 if id_ == "ba" else 3, theo_mat=id_ != "ba", bo_toc=id_ == "ba").items():
            LD[h][f"mat/{id_}/{kieu}"] = (nep_nhan(img, h) if id_ == "ong" else img, 0, 0)

    # ---- tóc NPC
    def troc_trong(h, shape, tx, ty):
        m = np.zeros(shape, bool)
        ys, xs = np.where(troc[h] >= 0)
        y2, x2 = ys - ty, xs - tx
        ok = (y2 >= 0) & (y2 < shape[0]) & (x2 >= 0) & (x2 < shape[1])
        m[y2[ok], x2[ok]] = True
        return m

    def toc_ong(h):
        t, tx, ty = LD[h]["toc/toc-ngan"]
        t = t.copy()
        if h in pos:  # hói trán: cắt mái theo đường cong trên mắt
            p = pos[h]["mat"]
            et = p[0][1]
            x0 = min(x for x, _, _, _ in p) - 3 - tx - (6 if h == "trai" else 0)
            x1 = max(x + w for x, _, w, _ in p) + 3 - tx
            ys, xs = np.mgrid[0:t.shape[0], 0:t.shape[1]]
            t[(ys > et - 9 + (xs - (x0 + x1) / 2) ** 2 / ((x1 - x0) / 2) ** 2 * 4) & (xs >= x0) & (xs < x1)] = -1
            n, lab, st, _ = cv2.connectedComponentsWithStats((t >= 0).astype(np.uint8), connectivity=8)
            t[~np.isin(lab, [i for i in range(1, n) if st[i, 4] >= 6])] = -1
            vien(t)
        return doi_toc(t, BAC), tx, ty

    def toc_bui(h):
        t, tx, ty = LD[h]["toc/toc-duoi-ngua"]
        t = t.copy()
        buoc = np.isin(t, IDO)
        by = np.where(buoc)[0].min()
        dau = dp.gian(troc_trong(h, t.shape, tx, ty), 1)
        ngoai = (t >= 0) & ~dau & (np.arange(t.shape[0])[:, None] > by)
        n, lab = cv2.connectedComponents(ngoai.astype(np.uint8), connectivity=8)
        duoi = np.isin(lab, [l for l in np.unique(lab[dp.gian(buoc, 2) & ngoai]) if l])
        t[duoi | buoc] = -1
        n, lab, st, _ = cv2.connectedComponentsWithStats((t >= 0).astype(np.uint8), connectivity=8)
        t[~np.isin(lab, [i for i in range(1, n) if st[i, 4] >= 8])] = -1
        if h == "len":  # đuôi rủ dưới gáy
            d = troc_trong(h, t.shape, tx, ty)
            day = np.where(d.any(1))[0].max()
            t[day - 2:, 35:62] = np.where(d[day - 2:, 35:62], t[day - 2:, 35:62], -1)
        t[ndimage.binary_fill_holes(t >= 0) & (t < 0)] = I("#4A3A3A")
        if h in BUI_TAM:
            cy, cx = BUI_TAM[h]
            ve_bui(t, cy - ty, cx - tx, NAU, tho=0 if h.startswith("len") else 2)
        vien(t, VANG)
        return t, tx, ty

    def toc_no(h):
        t, tx, ty = LD[h]["toc/toc-duoi-ngua"]
        t = t.copy()
        buoc = np.isin(t, IDO)
        t[t == IDO[0]] = I("#F586BA")
        t[np.isin(t, IDO[1:])] = I("#E7226B")
        ys, xs = np.where(t >= 0)
        if h in ("xuong", "len"):  # nơ trên đỉnh
            cy, cx = ys.min() + 5, int(np.median(xs[ys < ys.min() + 6]))
        else:  # nơ ở chỗ buộc
            yy, xx = np.where(buoc)
            cy, cx = int(yy.min()) - 3, int(xx.mean())
        put(t, NO, cx - 7, cy - 4)
        return t, tx, ty

    def bong_troc(h):
        T = troc[h]
        ys, xs = np.where(T >= 0)
        y0 = ys.min()
        hang = xs[ys == y0 + 6]
        out = np.full(T.shape, -1, np.int32)
        put(out, BONG, int(hang.min() + (hang.max() - hang.min()) * 0.3), y0 + 4)
        return out, 0, 0

    for id_, f in (("toc-ong-ba", toc_ong), ("toc-bui", toc_bui), ("toc-bui-bac", toc_bac),
                   ("toc-no-hong", toc_no), ("dau-troc", bong_troc)):
        ctx.dau_lop(f"toc/{id_}", f)
        ctx.mat_toc(id_, TOC_MOI[id_])
