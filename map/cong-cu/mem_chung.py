"""Hàm dùng chung cho map mềm nét (Bãi Biển, thư viện vật mềm): vân lặp, khớp màu, tách nền vật AI, mép sắc có khử răng cưa.

Quy ước: ảnh float32 0-1, RGB hoặc RGBA không nhân alpha trừ khi tên hàm ghi `nhan`; toạ độ px ảnh.
"""
import numpy as np
import cv2
from scipy import ndimage as ndi

VIEN = (0x3F, 0x2E, 0x2B)   # viền vật (AGENTS.md mục 3)
THAN = (0x36, 0x28, 0x24)   # nâu than thay cho đen


def hex_f(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def doc(p):
    """Đọc ảnh thành float RGB(A) 0-1."""
    a = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
    if a is None:
        raise FileNotFoundError(p)
    if a.ndim == 2:
        a = cv2.cvtColor(a, cv2.COLOR_GRAY2BGR)
    a = cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA if a.shape[2] == 4 else cv2.COLOR_BGR2RGB)
    return a.astype(np.float32) / 255


def ghi(p, a, chat=None):
    """Ghi ảnh float 0-1; webp: chat=None là không mất, số là chất lượng có mất."""
    b = np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)
    b = cv2.cvtColor(b, cv2.COLOR_RGBA2BGRA if b.shape[2] == 4 else cv2.COLOR_RGB2BGR)
    p.parent.mkdir(parents=True, exist_ok=True)
    if str(p).endswith(".webp"):
        opt = [cv2.IMWRITE_WEBP_QUALITY, 101 if chat is None else chat]
    else:
        opt = [cv2.IMWRITE_PNG_COMPRESSION, 9]
    if not cv2.imwrite(str(p), b, opt):
        raise OSError(p)


def lab(rgb):
    """RGB 0-1 (mọi hình dạng ..., 3) -> Lab của OpenCV."""
    a = np.clip(rgb, 0, 1).astype(np.float32)
    return cv2.cvtColor(a.reshape(-1, 1, 3), cv2.COLOR_RGB2Lab).reshape(a.shape)


def rgb(lab_):
    a = lab_.astype(np.float32)
    return np.clip(cv2.cvtColor(a.reshape(-1, 1, 3), cv2.COLOR_Lab2RGB).reshape(a.shape), 0, 1)


def khop_mau(a, dich, co_lech=0.85, w=None):
    """Kéo trung bình Lab của ảnh về màu đích (hex), độ lệch chuẩn nhân co_lech (vân dịu để vật nổi, FFF-320)."""
    L = lab(a[..., :3])
    m = L.reshape(-1, 3) if w is None else L[w > 0.5]
    tb = m.mean(0)
    d = lab(hex_f(dich)[None, None])[0, 0]
    L = (L - tb) * co_lech + d
    out = rgb(L)
    return np.concatenate([out, a[..., 3:]], -1) if a.shape[-1] == 4 else out


def lien_mep(a, bien=0.22):
    """Vân lặp liền mép cho vân ngẫu nhiên (cát, nước, cỏ): từng trục một, trộn ảnh với chính nó dời nửa cạnh theo trục đó,
    trọng số 0 ở hai mép (lấy phần giữa ảnh dời, vốn liền), 1 ở giữa. Vân có khối (đá) dùng lien_mep_cat."""
    def cua(n):
        t = np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / (n * bien), 0, 1)
        return (t * t * (3 - 2 * t)).astype(np.float32)
    h, w = a.shape[:2]
    m = cua(w)[None, :, None]
    a = a * m + np.roll(a, w // 2, 1) * (1 - m)
    m = cua(h)[:, None, None]
    return a * m + np.roll(a, h // 2, 0) * (1 - m)


def _duong_cat(e):
    """Đường cắt dọc chi phí nhỏ nhất qua bảng e (h x w): mỗi hàng một cột, lệch tối đa 1 cột giữa hai hàng."""
    h, w = e.shape
    M = e.copy()
    for y in range(1, h):
        p = M[y - 1]
        tr = np.concatenate([[np.inf], p[:-1]])
        ph = np.concatenate([p[1:], [np.inf]])
        M[y] += np.minimum(np.minimum(tr, p), ph)
    x = np.empty(h, int)
    x[-1] = int(M[-1].argmin())
    for y in range(h - 2, -1, -1):
        c = x[y + 1]
        lo, hi = max(0, c - 1), min(w, c + 2)
        x[y] = lo + int(M[y, lo:hi].argmin())
    return x


def lien_mep_cat(a, phan=0.16):
    """Vân lặp liền mép cho vân có khối (đá lát, đá hộc): ghép mép bằng đường cắt chi phí nhỏ nhất (image quilting), không
    trộn mờ nên không có bóng ma hai lớp đá. Ảnh ra nhỏ hơn mỗi cạnh `phan` phần."""
    def mot_truc(a):
        h, w = a.shape[:2]
        ov = int(w * phan)
        S = w - ov
        R, L = a[:, S:S + ov], a[:, :ov]
        x = _duong_cat(((R - L) ** 2).sum(-1))
        t = a[:, :S].copy()
        trai = np.arange(ov)[None, :] < x[:, None]  # trái đường cắt lấy R (nối tiếp cột cuối), phải lấy L
        t[:, :ov] = np.where(trai[..., None], R, L)
        return t
    a = mot_truc(a)
    return np.ascontiguousarray(mot_truc(a.transpose(1, 0, 2)).transpose(1, 0, 2))


def lap(a, w, h, x0=0, y0=0):
    """Lát vân lặp phủ khung w x h px (gốc lệch x0, y0)."""
    th, tw = a.shape[:2]
    ys = (np.arange(h) + y0) % th
    xs = (np.arange(w) + x0) % tw
    return a[ys][:, xs]


def nhieu(h, w, co, seed, quang=4):
    """Nhiễu tần số thấp mượt 0-1 (tổng vài quãng), co = cỡ hạt lớn nhất (px)."""
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    tong = 0
    for i in range(quang):
        c = max(2, co / (2 ** i))
        gh, gw = int(np.ceil(h / c)) + 3, int(np.ceil(w / c)) + 3
        g = r.random((gh, gw)).astype(np.float32)
        big = cv2.resize(g, (int(gw * c), int(gh * c)), interpolation=cv2.INTER_CUBIC)[:h, :w]
        amp = 0.5 ** i
        out += big * amp
        tong += amp
    out /= tong
    out -= out.min()
    return out / max(out.max(), 1e-6)


def kc_co_dau(m):
    """Khoảng cách có dấu (px) tới mép mặt nạ bool: âm trong, dương ngoài."""
    m8 = m.astype(np.uint8)
    ngoai = cv2.distanceTransform(1 - m8, cv2.DIST_L2, 5)
    trong = cv2.distanceTransform(m8, cv2.DIST_L2, 5)
    return np.where(m, -trong + 0.5, ngoai - 0.5).astype(np.float32)


def mep(d, rong=0.75):
    """Alpha mép sắc khử răng cưa từ khoảng cách có dấu (px): 1 trong, 0 ngoài, chuyển trong khoảng +-rong px."""
    return np.clip(0.5 - d / (2 * rong), 0, 1).astype(np.float32)


def tron(a, b, m):
    m = m[..., None] if m.ndim == 2 else m
    return a * (1 - m) + b * m


def da_giac(h, w, pts, k=1.0, ss=4):
    """Mặt nạ bool đa giác (toạ độ ô nhân k ra px), tô ở lưới mịn ss lần rồi lấy ngưỡng giữa ô."""
    p = np.round(np.array(pts, np.float64) * k * ss).astype(np.int32)
    m = np.zeros((h * ss, w * ss), np.uint8)
    cv2.fillPoly(m, [p], 1)
    return cv2.resize(m.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA) >= 0.5


def bo_cum_roi(rgba, giu_cum=0.02):
    """Bỏ cụm đặc rời nhỏ hơn giu_cum diện tích cụm lớn nhất, và mọi điểm mờ không sát cụm được giữ (vụn, quầng lẻ)."""
    al = rgba[..., 3]
    vat = al >= 0.5
    nhan, n = ndi.label(vat)
    if not n:
        return rgba
    dt = ndi.sum(vat, nhan, range(1, n + 1))
    giu = np.zeros(n + 1, bool)
    giu[1:] = dt >= dt.max() * giu_cum
    cum = giu[nhan]
    gan = ndi.binary_dilation(cum, iterations=3)
    al = np.where(gan & ~(vat & ~cum), al, 0)
    out = rgba.copy()
    out[..., 3] = al
    return out


def tach_nen(a, nguong=(0.10, 0.22), giu_cum=0.02):
    """Tách vật AI khỏi nền phẳng (màu nền đo ở mép ảnh): alpha theo khoảng cách màu, gỡ màu nền khỏi điểm mép (despill),
    bỏ cụm rời nhỏ hơn giu_cum diện tích cụm lớn nhất. Trả (RGBA float, màu nền)."""
    c = a[..., :3]
    mepa = np.concatenate([c[:6].reshape(-1, 3), c[-6:].reshape(-1, 3), c[:, :6].reshape(-1, 3), c[:, -6:].reshape(-1, 3)])
    nen = np.median(mepa, 0)
    L = lab(c)
    Ln = lab(nen[None, None])[0, 0]
    d = np.sqrt(((L - Ln) ** 2).sum(-1)) / 100
    al = np.clip((d - nguong[0]) / (nguong[1] - nguong[0]), 0, 1)
    # nền chỉ là phần liền mép ảnh: lỗ kín bên trong vật (mắt, khe) màu gần nền vẫn giữ nếu không thông ra ngoài
    nhan, _ = ndi.label(al < 0.5)
    mep_nhan = set(np.unique(np.concatenate([nhan[0], nhan[-1], nhan[:, 0], nhan[:, -1]]))) - {0}
    al = np.where(np.isin(nhan, list(mep_nhan)), al, 1.0)
    al = bo_cum_roi(np.concatenate([c, al[..., None]], -1), giu_cum)[..., 3]
    # despill: c = a*vat + (1-a)*nen
    a_ = np.maximum(al, 1e-3)[..., None]
    sach = np.clip((c - (1 - a_) * nen) / a_, 0, 1)
    sach = np.where(al[..., None] > 0.98, c, sach)
    if nen[1] < min(nen[0], nen[2]) - 0.3:
        # nền magenta: dải 3 px sát mép còn ánh hồng tím (khử răng cưa của AI pha với nền) -> cắt phần R, B vượt G
        gan = ~ndi.binary_erosion(al > 0.5, iterations=3) & (al > 0)
        m = np.minimum(sach[..., 0], sach[..., 2])
        du = np.clip(m - sach[..., 1], 0, None) * gan
        sach = sach.copy()
        sach[..., 0] -= du
        sach[..., 2] -= du
    return np.concatenate([sach, al[..., None]], -1).astype(np.float32), nen


def thu_nho(rgba, w, h, net=0.3):
    """Thu RGBA về w x h trên ảnh nhân alpha: lọc diện tích về 2 lần cỡ đích (chống răng cưa khi thu mạnh) rồi Lanczos về
    cỡ đích (giữ nét). Làm nét nhẹ chỉ phần màu, không động tới alpha: làm nét alpha làm mép cứng lại thành bậc thang
    (nguyên nhân viền hải đăng răng cưa ở khung thử)."""
    pm = rgba.astype(np.float32).copy()
    pm[..., :3] *= pm[..., 3:]
    if pm.shape[1] > 2 * w and pm.shape[0] > 2 * h:
        pm = cv2.resize(pm, (2 * w, 2 * h), interpolation=cv2.INTER_AREA)
    s = np.clip(cv2.resize(pm, (w, h), interpolation=cv2.INTER_LANCZOS4), 0, 1)
    al = s[..., 3:]
    c = np.where(al > 1e-3, s[..., :3] / np.maximum(al, 1e-3), 0)
    c = np.clip(c, 0, 1)
    if net:
        mo = cv2.GaussianBlur(c, (0, 0), 0.8)
        trong = np.clip((al - 0.9) * 10, 0, 1)  # chỉ trong phần đặc, mép giữ màu gốc
        c = np.clip(c + (c - mo) * net * trong, 0, 1)
    return np.concatenate([c, al], -1).astype(np.float32)


def don_alpha(rgba, nho=0.06):
    """Alpha sạch: bỏ vụn mờ dưới `nho`, mép 1-2 px giữ khử răng cưa, phần trong đặc; bỏ cụm rời một vài px."""
    al = rgba[..., 3].copy()
    al[al < nho] = 0
    al = np.where(al > 0.94, 1.0, al)
    vat = al > 0.5
    nhan, n = ndi.label(vat)
    if n > 1:
        dt = ndi.sum(vat, nhan, range(1, n + 1))
        bo = np.zeros(n + 1, bool)
        bo[1:] = dt < max(12, dt.max() * 0.004)
        al[bo[nhan]] = 0
        # vệt mờ không dính phần đặc nào
    dac = ndi.binary_dilation(al > 0.5, iterations=2)
    al[~dac] = 0
    out = rgba.copy()
    out[..., 3] = al
    out[..., :3] = np.where(al[..., None] > 0, out[..., :3], 0)
    return out


def vien_deu(rgba, mau=VIEN, day=1.2):
    """Kéo dải mép ngoài (trong vật, sát nền) về màu viền chung, để mọi vật cùng màu nét dù AI vẽ viền nâu hay đen."""
    al = rgba[..., 3]
    d = cv2.distanceTransform((al > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    w = np.clip(day + 0.5 - d, 0, 1)[..., None]
    c = rgba[..., :3]
    toi = (lab(c)[..., :1] < 45).astype(np.float32)  # chỉ những điểm mép đã tối (là nét viền), không tô viền lên mảng sáng
    w = w * toi
    out = rgba.copy()
    out[..., :3] = c * (1 - w) + np.array(mau, np.float32) / 255 * w
    return out


def bo_den(rgba):
    """Không đen tuyền (AGENTS.md mục 3): điểm rất tối kéo về nâu than, giữ độ sáng tương đối."""
    c = rgba[..., :3]
    L = lab(c)
    t = np.clip((28 - L[..., 0]) / 28, 0, 1)[..., None]
    than = lab(np.array(THAN, np.float32)[None, None] / 255)[0, 0]
    L2 = L.copy()
    L2[..., 1:] = L[..., 1:] * (1 - t) + than[1:] * t
    L2[..., 0] = np.maximum(L[..., 0], 12)
    out = rgba.copy()
    out[..., :3] = rgb(L2)
    return out


def kiem_vat(rgba, nen=None):
    """Số đo tự động của một vật đã tách: số cụm đặc, số điểm mờ lẻ, tỉ lệ điểm mép còn ánh màu nền (quầng), độ mềm mép
    (số điểm alpha lưng chừng trên mỗi điểm biên của phần đặc: mép khử răng cưa 1 px cho khoảng 0,8-1,5; dưới 0,6 là răng cưa)."""
    al = rgba[..., 3]
    dac = al > 0.5
    _, n = ndi.label(dac)
    mo = (al > 0) & (al < 0.5)
    le = mo & ~ndi.binary_dilation(dac, iterations=2)
    bien = dac & ~ndi.binary_erosion(dac)
    mem = float(((al > 0.1) & (al < 0.9)).sum() / max(1, bien.sum()))
    quang = 0.0
    if nen is not None:
        mepv = (al > 0.05) & (al < 0.95)
        if mepv.any():
            L = lab(rgba[..., :3][mepv])
            Ln = lab(np.array(nen, np.float32)[None, None])[0, 0]
            quang = float((np.sqrt(((L - Ln) ** 2).sum(-1)) < 18).mean())
    return {"cum": int(n), "vun": int(le.sum()), "quang": round(quang, 3), "mem": round(mem, 2)}


def thong_ke(ds):
    """Mốc màu chung của một bộ vật RGBA (phần đặc, alpha > 0,9): trung bình, độ lệch độ sáng L và độ đậm màu (chroma) trung bình."""
    L = np.concatenate([lab(a[..., :3][a[..., 3] > 0.9]) for a in ds if (a[..., 3] > 0.9).any()])
    return float(L[:, 0].mean()), float(L[:, 0].std() + 1e-6), float(np.hypot(L[:, 1], L[:, 2]).mean())


def khop_thong_ke(rgba, moc, manh=0.5, nguon=None):
    """Kéo độ sáng (trung bình, độ lệch) và độ đậm màu trung bình phần đặc của vật về mốc của bộ chuẩn (thong_ke), mạnh `manh`;
    giữ nguyên sắc (hue) nên cây vẫn xanh, mái vẫn đỏ, chỉ đồng độ sáng, tương phản, độ bão hoà với bộ chuẩn. `nguon`: thống kê
    của cả bộ vật đang chỉnh (cùng một phép biến đổi cho mọi vật trong bộ, giữ chênh lệch giữa các vật); không có thì đo trên vật."""
    dac = rgba[..., 3] > 0.9
    if not dac.any():
        return rgba
    L = lab(rgba[..., :3])
    l_tb, l_lc, c_tb = nguon or (L[dac, 0].mean(), L[dac, 0].std() + 1e-6, np.hypot(L[dac, 1], L[dac, 2]).mean() + 1e-6)
    m_tb, m_lc, m_c = moc
    L2 = L.copy()
    L2[..., 0] = L[..., 0] * (1 - manh) + ((L[..., 0] - l_tb) / l_lc * m_lc + m_tb) * manh
    k = (1 - manh) + manh * m_c / c_tb
    L2[..., 1:] = L[..., 1:] * k
    out = rgba.copy()
    out[..., :3] = rgb(L2)
    return out
