"""Dọn vật bắt lưới đều bị lấm tấm (map/README.md mục 5, 14.5): ảnh GPT Image 2 vẽ mịn nên khi bắt lưới đều, tường và mảng
lớn ra loang lổ nhiều tông. Script này bắt lưới vật từ ảnh nguồn như thu_vien.py rồi sửa trên lưới:
- bỏ ô lẻ (ô có không quá 1 hàng xóm 8 hướng cùng màu) sang màu đa số quanh nó;
- đốm màu lạ nhỏ lọt hẳn trong mảng tường thành màu tường;
- mảng tường (một bộ màu) sơn lại phẳng: một màu nền, cột trụ (cột có nhiều ô tường) sáng, dải 3 ô dưới gờ, ban công đổ bóng;
- khối gờ, mái bằng: mép trên sáng, 2 ô dưới cùng bóng, giữa nền.
Cửa sổ, cây, chậu, biển, viền giữ nguyên vì màu không thuộc bộ màu tường. Kết quả ghi nguon/<ten>-sach.webp (1 ô = 1 px, nền
trong suốt, lề 8 ô) để thu_vien.py, dung_pho_cau_son.py bắt lưới lại ở ô 1,0 px (giữ nguyên từng pixel).
Chạy (từ map/cong-cu): python don_tuong.py [tên vật ...]   (không có tên thì làm hết bảng DON)
"""
import sys

import cv2
import numpy as np
from PIL import Image

from chung import BANG, BANG_HEX, NGUON
from tach_vat import cac_vat, co_nen_trang, mot_vat

VIEN = BANG_HEX.index("#3F2E2B")
# bộ màu
VANG = ["#F0C254", "#E7AC1F", "#F9D78A", "#E5A14D", "#F1B274"]
KEM = ["#EADBBD", "#F6F2E8", "#CBB799", "#B49871", "#D7D5D4"]
DO = ["#E63A22", "#D94935", "#F66335", "#AD2E21"]
TRANG = ["#F6F2E8", "#EADBBD", "#D7D5D4", "#CBB799"]


def chi_so(a):
    """RGBA -> chỉ số màu trong bảng (-1 là trong suốt)."""
    h, w = a.shape[:2]
    flat = a[..., :3].reshape(-1, 3).astype(int)
    ix = (np.abs(flat[:, None, :] - BANG[None].astype(int)).sum(-1) == 0).argmax(1)
    return np.where(a[..., 3].reshape(-1) > 0, ix, -1).reshape(h, w)


def ra_anh(a, ix):
    out = a.copy()
    m = ix >= 0
    out[m, :3] = BANG[ix[m]]
    return out


def _hang_xom(ix, r):
    h, w = ix.shape
    p = np.pad(ix, r, constant_values=-1)
    return [p[r + dy:r + dy + h, r + dx:r + dx + w] for dy in range(-r, r + 1) for dx in range(-r, r + 1) if dy or dx]


def _da_so(ix, bo, r):
    """Màu đa số trong bộ `bo` quanh mỗi ô (cửa 2r+1), và số ô của màu đó."""
    h, w = ix.shape
    p = np.pad(ix, r, constant_values=-1)
    cnt = np.zeros((len(bo), h, w), int)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            v = p[r + dy:r + dy + h, r + dx:r + dx + w]
            for j, s in enumerate(bo):
                cnt[j] += v == s
    return np.asarray(bo)[cnt.argmax(0)], cnt.max(0)


def bo_o_le(a, nguong=5):
    """Ô lẻ bất kỳ màu (không quá 1 hàng xóm 8 hướng cùng màu) đổi sang màu đa số 3x3 nếu đa số đó có ít nhất `nguong` ô;
    không đổi ô viền."""
    ix = chi_so(a)
    nb = np.stack(_hang_xom(ix, 1), 0)
    cung = (nb == ix).sum(0)
    ung = (ix >= 0) & (cung <= 1) & (ix != VIEN)
    tot, tot_c = np.full(ix.shape, -1), np.zeros(ix.shape, int)
    for c in np.unique(nb[nb >= 0]):
        if c == VIEN:
            continue
        n = (nb == c).sum(0)
        hon = n > tot_c
        tot[hon], tot_c[hon] = c, n[hon]
    out = ix.copy()
    m = ung & (tot_c >= nguong)
    out[m] = tot[m]
    return ra_anh(a, out)


def lap_dom(a, bo, toi_da):
    """Đốm màu khác (thành phần không quá `toi_da` ô, không phải viền) lọt hẳn trong mảng màu `bo` -> màu `bo` bao quanh."""
    ix = chi_so(a)
    bi = [BANG_HEX.index(h) for h in bo]
    trong = np.isin(ix, bi)
    khac = (ix >= 0) & ~trong & (ix != VIEN)
    n, nhan, st, _ = cv2.connectedComponentsWithStats(khac.astype(np.uint8), connectivity=8)
    out = ix.copy()
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > toi_da:
            continue
        x, y, w, h = st[i, :4]
        y0, x0 = max(0, y - 1), max(0, x - 1)
        o = nhan[y0:y + h + 1, x0:x + w + 1] == i
        vanh = (cv2.dilate(o.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~o
        if trong[y0:y + h + 1, x0:x + w + 1][vanh].all():
            out[y0:y + h + 1, x0:x + w + 1][o] = np.bincount(ix[y0:y + h + 1, x0:x + w + 1][vanh]).argmax()
    return ra_anh(a, out)


def don_le_trong_bo(a, bo, lan=2):
    """Ô lẻ trong mảng `bo` (không quá 1 hàng xóm cùng màu) sang màu đa số của bộ quanh nó."""
    ix = chi_so(a)
    bi = [BANG_HEX.index(h) for h in bo]
    for _ in range(lan):
        trong = np.isin(ix, bi)
        cung = sum((n == ix) for n in _hang_xom(ix, 1))
        md, c = _da_so(ix, bi, 1)
        ix = np.where(trong & (cung <= 1) & (c > 0), md, ix)
    return ra_anh(a, ix)


def son_tuong(a, bo, nen, sang, bong, cot_min=None, day_bong=3, rong_go=6):
    """Mảng tường (màu trong `bo`) sơn lại phẳng: nền `nen`; cột trụ (cột ảnh có ít nhất `cot_min` ô tường) `sang`; dải
    `day_bong` ô ngay dưới gờ, ban công (hàng trên là vật đặc không phải tường, liền ít nhất 2*rong_go+1 ô) `bong`."""
    ix = chi_so(a)
    bi = [BANG_HEX.index(h) for h in bo]
    trong = np.isin(ix, bi)
    out = ix.copy()
    out[trong] = BANG_HEX.index(nen)
    if cot_min:
        out[trong & (trong.sum(0) >= cot_min)[None, :]] = BANG_HEX.index(sang)
    go = cv2.erode(((ix >= 0) & ~trong).astype(np.uint8), np.ones((1, 2 * rong_go + 1), np.uint8)) > 0
    bongm = np.zeros_like(trong)
    for d in range(1, day_bong + 1):
        sh = np.zeros_like(go)
        sh[d:] = go[:-d]
        ok = np.ones_like(trong)
        for e in range(1, d):
            t = np.zeros_like(trong)
            t[e:] = trong[:-e]
            ok &= t
        bongm |= sh & ok
    out[trong & bongm] = BANG_HEX.index(bong)
    return ra_anh(a, out)


def son_khoi(a, bo, nen, sang, bong, day_bong=2):
    """Khối (gờ, mái bằng) màu trong `bo`: hàng trên cùng `sang`, `day_bong` hàng dưới cùng `bong`, giữa `nen`."""
    ix = chi_so(a)
    bi = [BANG_HEX.index(h) for h in bo]
    trong = np.isin(ix, bi)
    out = ix.copy()
    out[trong] = BANG_HEX.index(nen)
    tren = np.zeros_like(trong)
    tren[1:] = ~trong[:-1]
    duoi = np.zeros_like(trong)
    for d in range(1, day_bong + 1):
        t = np.ones_like(trong)
        t[:-d] = ~trong[d:]
        ok = np.ones_like(trong)
        for e in range(1, d):
            u = np.ones_like(trong)
            u[:-e] = trong[e:]
            ok &= u
        duoi |= t & ok
    out[trong & duoi] = BANG_HEX.index(bong)
    out[trong & tren & ~duoi] = BANG_HEX.index(sang)
    return ra_anh(a, out)


def son_dai_go(a, kem, vang, nguong=0.5, sang="#F6F2E8", nen="#EADBBD", toi="#CBB799", bong="#E7AC1F"):
    """Gờ ngang chạy suốt mặt tiền (hàng có ít nhất `nguong` ô đặc là màu `kem`, gom các hàng liền, cho hở 1 hàng, dải ít nhất
    3 hàng; nối thêm hàng ngay trên nếu hàng đó phần lớn là kem, vàng): mọi ô kem, vàng trong dải sơn theo hàng, hàng trên
    cùng `sang`, hàng dưới cùng `toi`, giữa `nen`; 2 hàng tường vàng ngay dưới dải thành `bong`. Gờ AI vẽ loang vàng, kem,
    xám thành gờ đá 3 tông phẳng."""
    ix = chi_so(a)
    ki = [BANG_HEX.index(h) for h in kem]
    vi = [BANG_HEX.index(h) for h in vang]
    dac = (ix >= 0).sum(1).clip(1)
    ty_kem = np.isin(ix, ki).sum(1) / dac
    ty_kv = np.isin(ix, ki + vi).sum(1) / dac
    hang = [r for r in range(ix.shape[0]) if ty_kem[r] >= nguong]
    dai = []
    for r in hang:
        if dai and r - dai[-1][1] <= 2:
            dai[-1][1] = r
        else:
            dai.append([r, r])
    out = ix.copy()
    for r0, r1 in dai:
        if r1 - r0 < 2:
            continue
        if r0 > 0 and ty_kv[r0 - 1] >= 0.6:
            r0 -= 1
        for r in range(r0, r1 + 1):
            m = np.isin(ix[r], ki + vi)
            out[r, m] = BANG_HEX.index(sang if r == r0 else toi if r == r1 else nen)
        for r in (r1 + 1, r1 + 2):
            if r < ix.shape[0]:
                out[r, np.isin(ix[r], vi)] = BANG_HEX.index(bong)
    return ra_anh(a, out)


def chung_cu(a):
    """Chung cư cũ: tường vàng phẳng, trụ sáng, bóng dưới ban công; gờ ngang suốt mặt tiền thành dải đá kem 3 tông, bóng
    dưới gờ; đốm kem nhỏ còn lọt trong tường thành tường."""
    a = bo_o_le(a)
    a = lap_dom(a, VANG, 60)
    a = don_le_trong_bo(a, VANG)
    a = son_tuong(a, VANG, "#F0C254", "#F9D78A", "#E7AC1F", cot_min=120)
    a = lap_dom(a, VANG + KEM, 80)
    a = son_tuong(a, VANG, "#F0C254", "#F9D78A", "#E7AC1F", cot_min=120)
    a = lap_dom(a, KEM, 12)
    a = don_le_trong_bo(a, KEM)
    a = son_khoi(a, KEM, "#EADBBD", "#F6F2E8", "#CBB799")
    a = son_dai_go(a, KEM, VANG)
    a = lap_dom(a, VANG, 24)
    return bo_o_le(a)


def showroom(a):
    """Showroom xe: tường kem tầng trên phẳng, bóng dưới gờ; mái ngói, kính giữ nguyên; dải đỏ bỏ ô lẻ."""
    a = bo_o_le(a)
    a = lap_dom(a, KEM, 40)
    a = don_le_trong_bo(a, KEM)
    a = son_tuong(a, KEM, "#EADBBD", "#F6F2E8", "#CBB799")
    a = lap_dom(a, KEM, 40)
    a = son_tuong(a, KEM, "#EADBBD", "#F6F2E8", "#CBB799")
    a = don_le_trong_bo(a, DO)
    return bo_o_le(a)


def xe_khach(a):
    """Xe khách chéo 3/4: thân trắng bỏ ô lẻ, dải xanh cam bỏ ô lẻ."""
    a = bo_o_le(a)
    a = lap_dom(a, TRANG, 3)
    a = don_le_trong_bo(a, TRANG)
    a = don_le_trong_bo(a, DO)
    return bo_o_le(a)


# tên ảnh ra: (ảnh nguồn, chỉ số vật, k bắt lưới như thu_vien.py, hàm dọn)
DON = {
    "chung-cu-sach": ("chung-cu", 0, 4.4, chung_cu),
    "showroom-sach": ("showroom", 0, 4.4, showroom),
    "xe-khach-sach": ("xe-khach-tau-2", 0, 5.2, xe_khach),
    "tau-buyt-song-sach": ("xe-khach-tau-2", 1, 5.0, xe_khach),
}


def kiem(a):
    """Viền ngoài kín #3F2E2B, alpha cứng, màu trong bảng, không đen tuyền."""
    al = a[..., 3] > 0
    p = np.pad(al, 1)
    bien = al & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    vien = (a[..., :3] == BANG[VIEN]).all(-1)
    assert not (bien & ~vien).any(), "viền ngoài hở"
    assert np.isin(a[..., 3], (0, 255)).all(), "alpha không cứng"
    assert (chi_so(a)[al] >= 0).all(), "màu ngoài bảng"


def main(ten):
    for t in ten:
        nguon, i, k, ham = DON[t]
        im = np.array(Image.open(NGUON / f"{nguon}.webp").convert("RGBA"))
        hop, dac = cac_vat(im, nen_trang=co_nen_trang(im))
        cv2.setRNGSeed(20261102)
        a = ham(mot_vat(im, dac, hop[i], k))
        kiem(a)
        h, w = a.shape[:2]
        b = np.zeros((h + 16, w + 16, 4), np.uint8)
        b[8:8 + h, 8:8 + w] = a
        Image.fromarray(b).save(NGUON / f"{t}.webp", lossless=True, quality=100)
        print(t, f"{w}x{h}")


if __name__ == "__main__":
    main(sys.argv[1:] or list(DON))
