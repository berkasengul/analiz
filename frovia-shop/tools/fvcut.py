"""Frovia poşet mockup'ları (açık gri zemin, sağda gölge) için kesim: koyu yeşil gövdeyi bulur,
krem bant satırlarını komşu satırların kenarlarından tamamlar."""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi


def pouch_cut(path):
    im = Image.open(path).convert('RGB')
    a = np.asarray(im).astype(np.int16)
    sat = a.max(2) - a.min(2)
    m = (np.abs(a - 249).max(2) > 60) & ((sat > 28) | (a.max(2) < 110))   # gölge nötr gri: renkli/koyu pikseller
    m = ndi.binary_opening(m, iterations=2)
    lab, n = ndi.label(m)
    sz = ndi.sum(m, lab, range(1, n + 1))
    m = np.isin(lab, 1 + np.where(sz > sz.max() * .12)[0])   # bant gövdeyi üst/alt iki parçaya böler
    H, W = m.shape
    rows = np.where(m.any(1))[0]
    y0, y1 = rows.min(), rows.max()
    L = np.full(H, np.nan); R = np.full(H, np.nan)
    for y in range(y0, y1 + 1):
        xs = np.where(m[y])[0]
        if len(xs):
            L[y], R[y] = xs.min(), xs.max()
    wd = R - L
    med = np.nanmedian(wd)
    bad = ~(wd > med * .94)   # bant satırlarında yalnızca ortadaki meyve kalır: dar satırları yok say
    L[bad] = np.nan; R[bad] = np.nan
    ys = np.arange(H)
    ok = ~np.isnan(L)
    Li = np.interp(ys, ys[ok], L[ok]); Ri = np.interp(ys, ys[ok], R[ok])
    # kenarı yumuşat (dikiş tırtıkları)
    Li = ndi.median_filter(Li, 9); Ri = ndi.median_filter(Ri, 9)
    full = np.zeros_like(m)
    for y in range(y0, y1 + 1):
        full[y, int(round(Li[y])):int(round(Ri[y])) + 1] = True
    # üst köşelerdeki askı delikleri ve çentikler gerçek maskeden gelsin: üst %4'te orijinal maskeyle kesiştir
    top = y0 + int((y1 - y0) * .04)
    full[:top] &= ndi.binary_closing(m, iterations=3)[:top]
    al = Image.fromarray((full * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7))
    out = im.convert('RGBA'); out.putalpha(al)
    xs = np.where(full.any(0))[0]
    return out.crop((xs.min(), y0, xs.max() + 1, y1 + 1))
