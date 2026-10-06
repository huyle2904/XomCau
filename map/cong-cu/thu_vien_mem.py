"""Thư viện vật mềm nét dùng chung mọi map (map/thu-vien-mem/, AGENTS.md mục 1, 3): mỗi vật một ảnh GPT Image 2 riêng nền phẳng, tách nền sạch,
thu về k=2 px ảnh mỗi ô, chuẩn viền và màu tối, xếp atlas.

Vào: map/thu-vien-mem/du-lieu.json (cỡ, neo, hộp chặn, bóng) + nguon/<id>.webp.
Ra:  map/thu-vien-mem/vat-mem.webp (RGBA không mất), vat.json, xem/thu-vien-mem.png (tờ duyệt: mọi vật trên cát cạnh Luffy mềm).
Chạy: python map/cong-cu/thu_vien_mem.py
Map dùng vật thư viện chép mục vat.json sang vat.json của map (đường file tính lại), như thu_vien.py của map pixel.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cong-cu-chung"))
from duong_dan import MAP, NHAN_VAT  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mem_chung as mc  # noqa: E402

K = 2            # px ảnh mỗi ô
DEM = 2          # px trong suốt quanh mỗi khung atlas
RONG_ATLAS = 2048
TV = MAP / "thu-vien-mem"


def dung_vat(c, nguon):
    """Một vật: tách nền, cắt sát, thu về cỡ đích (ô x K), dọn alpha, chuẩn viền, bỏ đen. Trả (rgba, neo px, số đo)."""
    goc = mc.doc(nguon / f"{c['id']}.webp")
    if goc.shape[2] == 4 and (goc[..., 3] < 0.5).mean() > 0.05:
        # ảnh đã có nền trong suốt (nền gốc magenta khi sinh): giữ alpha, dọn cụm rời và vụn ở bước sau; quầng đo theo magenta
        rgba, nen = goc, np.array([1.0, 0.0, 1.0], np.float32)
    else:
        rgba, nen = mc.tach_nen(goc[..., :3])
    rgba = mc.bo_cum_roi(rgba)
    ys, xs = np.nonzero(rgba[..., 3] > 0.02)
    rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    if c.get("tanNuocDay"):
        # vật có đoạn suối chảy ra ở đáy hình (cối xay): điểm nước trong tanNuocDay (phần chiều cao) dưới cùng mờ dần về đáy
        # để nước của vật tan vào suối vẽ trên nền
        h0 = rgba.shape[0]
        c3 = rgba[..., :3]
        la_nuoc = (c3[..., 2] > c3[..., 0] + 0.15) & (c3[..., 1] > c3[..., 0] + 0.08)
        doc = np.clip((h0 - 1 - np.arange(h0)) / (c["tanNuocDay"] * h0), 0, 1)[:, None]
        rgba[..., 3] = np.where(la_nuoc, rgba[..., 3] * doc, rgba[..., 3])
    if c.get("tron"):
        # vật xoay (bánh xe nước): khung vuông có tâm ở trọng tâm phần đặc để quay tại chỗ không lắc
        ys, xs = np.nonzero(rgba[..., 3] > 0.5)
        cy, cx = ys.mean(), xs.mean()
        r = int(np.ceil(max(cy, rgba.shape[0] - cy, cx, rgba.shape[1] - cx)))
        sq = np.zeros((2 * r, 2 * r, 4), np.float32)
        oy, ox = int(round(r - cy)), int(round(r - cx))
        sq[oy:oy + rgba.shape[0], ox:ox + rgba.shape[1]] = rgba[:2 * r - oy, :2 * r - ox]
        rgba = sq
    h, w = rgba.shape[:2]
    tl = (c["cao"] * K / h) if "cao" in c else (c["rong"] * K / w)
    W, H = max(1, round(w * tl)), max(1, round(h * tl))
    s = mc.thu_nho(rgba, W, H)
    s = mc.don_alpha(s)
    s = mc.vien_deu(s)
    s = mc.bo_den(s)
    # đệm DEM px trong suốt để lọc tuyến tính không kéo màu khung bên cạnh
    s = np.pad(s, ((DEM, DEM), (DEM, DEM), (0, 0)))
    al = s[..., 3]
    ys, xs = np.nonzero(al > 0.5)
    day = ys.max()
    # neo x: giữa phần đặc ở 6% dưới cùng (gốc cây nghiêng, chân giàn), neo y: cách đáy neoDay ô
    chan = ys >= day - max(2, 0.06 * (day - ys.min()))
    nx = float(xs[chan].mean())
    ny = float(day + 1 - c.get("neoDay", 3) * K)
    if c.get("tron"):
        nx, ny = s.shape[1] / 2, s.shape[0] / 2  # vật xoay: neo ở tâm khung
    so = {**mc.kiem_vat(s, nen), "thu": tl}
    return s, (nx, ny), so


def xep(ds, cu=None):
    """Xếp kệ: ds [(id, rgba)] -> (atlas, {id: [x, y, w, h]}), rộng tối đa RONG_ATLAS. `cu` (khung lần dựng trước): vật cũ
    cùng cỡ giữ nguyên chỗ, vật mới hoặc đổi cỡ xếp tiếp bên dưới, để vat.json của các map đã chép khung không bị lệch."""
    cu = cu or {}
    vi = {i: cu[i] for i, a in ds if i in cu and cu[i][2:] == [a.shape[1], a.shape[0]]}
    rong = max([RONG_ATLAS if vi else 0] + [x + w for x, _, w, _ in vi.values()]) or \
        min(RONG_ATLAS, int(np.ceil(sum(a.shape[1] for _, a in ds) / 4) * 4))  # lần đầu ít vật thì atlas hẹp lại
    x, y, cao_ke = 0, max([0] + [yy + h for _, yy, _, h in vi.values()]), 0
    for i, a in sorted(((i, a) for i, a in ds if i not in vi), key=lambda t: -t[1].shape[0]):
        h, w = a.shape[:2]
        if x + w > rong:
            x, y, cao_ke = 0, y + cao_ke, 0
        vi[i] = [x, y, w, h]
        x += w
        cao_ke = max(cao_ke, h)
    H = int(np.ceil(max(yy + h for _, yy, _, h in vi.values()) / 4) * 4)
    at = np.zeros((H, rong, 4), np.float32)
    for i, a in ds:
        x, y, w, h = vi[i]
        at[y:y + h, x:x + w] = a
    return at, vi


def moc_bien():
    """Mốc màu Bãi Biển (thong_ke) đo trên các vật thư viện không có cờ `khopBien` (bộ vật đã duyệt), đọc từ atlas đã dựng."""
    cfg = json.loads((TV / "du-lieu.json").read_text(encoding="utf-8"))["vat"]
    muc = json.loads((TV / "vat.json").read_text(encoding="utf-8"))
    at = mc.doc(TV / "vat-mem.webp")
    ds = [at[y:y + h, x:x + w] for c in cfg if not c.get("khopBien") and c["id"] in muc for x, y, w, h in [muc[c["id"]]["khung"][0]]]
    return mc.thong_ke(ds)


def chan_tu_dong(s):
    """Hộp chặn nhà, quầy vẽ chính diện: rộng 84% phần đặc ở đáy hình, sâu 22% chiều cao (tối đa 44 ô), tính từ neo đáy."""
    al = s[..., 3] > 0.5
    ys, xs = np.nonzero(al)
    day = ys.max()
    o = xs[ys >= day - max(3, 0.06 * (day - ys.min()))]
    w = (o.max() - o.min()) / K * 0.84
    h = min(44, (day - ys.min()) / K * 0.22)
    return [round(-w / 2), -round(h), round(w / 2), 0]


def dung_bo(cfg, nguon, file_atlas, cu=None, moc=None):
    """Dựng một bộ vật -> (atlas, mục vat.json {id: {...}}, ảnh từng vật {id: (rgba, neo)}); `cu`: vat.json lần trước.
    Vật có `khopBien` được kéo độ sáng, độ đậm màu về mốc `moc` (mặc định: các vật không cờ trong bộ này) cho đồng tông Bãi Biển."""
    anh, muc = {}, {}
    thieu = [c["id"] for c in cfg if not (nguon / f"{c['id']}.webp").exists()]
    if thieu:
        print(f"  ! chưa có ảnh nguồn, bỏ qua: {', '.join(thieu)}")
    cfg = [c for c in cfg if c["id"] not in thieu]
    for c in cfg:
        s, neo, so = dung_vat(c, nguon)
        anh[c["id"]] = (s, neo)
        h, w = s.shape[:2]
        print(f"  {c['id']:14s} {w / K:5.0f}x{h / K:4.0f} ô  thu {so['thu']:.2f}  cụm {so['cum']}  vụn {so['vun']}  quầng {so['quang']:.3f}  mềm mép {so['mem']:.2f}")
        if so["cum"] > 3 or so["vun"] > 0 or so["quang"] > 0.08 or so["mem"] < 0.4 or so["thu"] > 0.35:
            print(f"    ! {c['id']}: kiểm lại (tách nền, mép răng cưa, hoặc ảnh gốc nhỏ: thu > 0,35 thì sinh lại to hơn: ảnh GPT hay có viền bậc thang 2-3 px, thu ít thì bậc còn thấy)")
    khop = [c["id"] for c in cfg if c.get("khopBien")]
    if khop:
        moc = moc or mc.thong_ke([anh[c["id"]][0] for c in cfg if not c.get("khopBien")])
        print(f"  chỉnh màu theo mốc Bãi Biển (L {moc[0]:.1f} ± {moc[1]:.1f}, chroma {moc[2]:.1f}): {', '.join(khop)}")
        nguon_ = mc.thong_ke([anh[i][0] for i in khop])  # cả bộ cùng một phép biến đổi
        for i in khop:
            anh[i] = (mc.khop_thong_ke(anh[i][0], moc, 0.7, nguon_), anh[i][1])
    at, vi = xep([(i, a) for i, (a, _) in anh.items()], {i: m["khung"][0] for i, m in (cu or {}).items()})
    for c in cfg:
        s, (nx, ny) = anh[c["id"]]
        x, y, w, h = vi[c["id"]]
        # khung px atlas phải trùng lưới K để neo ô là số đẹp: neo tính bằng ô (px / K)
        muc[c["id"]] = {
            "file": file_atlas, "khung": [[x, y, w, h]], "k": K, "fps": 0,
            "neo": [round(nx / K, 2), round(ny / K, 2)], "chan": chan_tu_dong(s) if c.get("chan") == "tu-dong" else c.get("chan"), "mo": bool(c.get("mo")),
            **({"noi": True} if c.get("noi") else {}), **({"xoay": c["xoay"]} if c.get("xoay") else {}), "bong": c.get("bong"), "nguon": f"nguon/{c['id']}.webp",
        }
    return at, muc, anh


def to_duyet(anh, ra):
    """Tờ duyệt thư viện: vật trên nền cát phẳng, cạnh Luffy mềm cao 57 ô làm thước, x1 k=2."""
    luffy = mc.doc(NHAN_VAT / "nguon" / "mem" / "luffy-3-huong.webp")[..., :3]
    lr, _ = mc.tach_nen(luffy[:, :520])
    ys, xs = np.nonzero(lr[..., 3] > 0.05)
    lr = lr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    hL = 57 * K
    lr = mc.don_alpha(mc.thu_nho(lr, round(lr.shape[1] * hL / lr.shape[0]), hL))
    ds = [("luffy", lr, None)] + [(i, a, n) for i, (a, n) in anh.items()]
    cot_x, hang_y, cao_hang, W = 24, 24, 0, 1900
    pos = []
    for i, a, _ in ds:
        h, w = a.shape[:2]
        if cot_x + w > W - 24:
            cot_x, hang_y, cao_hang = 24, hang_y + cao_hang + 40, 0
        pos.append((cot_x, hang_y, h))
        cot_x += w + 30
        cao_hang = max(cao_hang, h)
    H = hang_y + cao_hang + 24
    nen = np.ones((H, W, 3), np.float32) * mc.hex_f("#EED49A")
    # căn đáy theo hàng
    hang = {}
    for (x, y, h) in pos:
        hang[y] = max(hang.get(y, 0), h)
    for (i, a, n), (x, y, h) in zip(ds, pos):
        y0 = y + hang[y] - h
        al = a[..., 3:]
        nen[y0:y0 + h, x:x + a.shape[1]] = nen[y0:y0 + h, x:x + a.shape[1]] * (1 - al) + a[..., :3] * al
        if n:
            cv2.drawMarker(nen, (int(x + n[0]), int(y0 + n[1])), (0.85, 0.2, 0.2), cv2.MARKER_CROSS, 8, 1)
    mc.ghi(ra, nen)


def main():
    cfg = json.loads((TV / "du-lieu.json").read_text(encoding="utf-8"))["vat"]
    print("thư viện vật mềm:")
    cu = json.loads((TV / "vat.json").read_text(encoding="utf-8")) if (TV / "vat.json").exists() else None
    at, muc, anh = dung_bo(cfg, TV / "nguon", "vat-mem.webp", cu)
    mc.ghi(TV / "vat-mem.webp", at)
    (TV / "vat.json").write_text(json.dumps(muc, ensure_ascii=False, indent=1), encoding="utf-8")
    to_duyet(anh, TV / "xem" / "thu-vien-mem.png")
    print(f"atlas {at.shape[1]}x{at.shape[0]} px, {at.shape[0] * at.shape[1] * 4 / 2**20:.1f} MB GPU")


if __name__ == "__main__":
    main()
