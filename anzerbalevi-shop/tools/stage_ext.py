"""Kaide sahnesini kenarlardan genişletir: geniş/kısa ekranlarda görselin dışında boş şerit kalmaz.

Orijinal görsel tam ortada (piksel piksel aynı) kalır; dışarısı en yakın kenar pikseli uzatılarak ve
kenardan uzaklaştıkça artan bulanıklıkla doldurulur. Kenar payları EXT ile CSS'te de kullanılır.
"""
import numpy as np
from PIL import Image, ImageFilter

EXT = (640, 600, 640, 200)   # sol, üst, sağ, alt (orijinal 1672×941 piksel cinsinden)


def extend(im):
    l, t, r, b = EXT
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    h, w = a.shape[:2]
    H, W = h + t + b, w + l + r
    ys = np.clip(np.arange(H) - t, 0, h - 1)
    xs = np.clip(np.arange(W) - l, 0, w - 1)
    base = a[ys][:, xs]
    # uzaklık: orijinalin dışında kenara olan mesafe (piksel)
    dy = np.maximum(np.maximum(t - np.arange(H), np.arange(H) - (t + h - 1)), 0)[:, None]
    dx = np.maximum(np.maximum(l - np.arange(W), np.arange(W) - (l + w - 1)), 0)[None, :]
    dist = np.sqrt(dx.astype(np.float32) ** 2 + dy.astype(np.float32) ** 2)
    img = Image.fromarray(base.astype(np.uint8))
    out = base.copy()
    for rad, d0, d1 in ((6, 0, 60), (24, 40, 220), (60, 180, 700)):
        bl = np.asarray(img.filter(ImageFilter.GaussianBlur(rad))).astype(np.float32)
        m = np.clip((dist - d0) / (d1 - d0), 0, 1)[..., None]
        out = out * (1 - m) + bl * m
    # bantlaşmayı önlemek için çok hafif gren
    rng = np.random.default_rng(7)
    n = rng.normal(0, 1.1, out.shape[:2])[..., None]
    out = np.where((dist > 0)[..., None], out + n, out)
    out[t:t + h, l:l + w] = a   # orijinal birebir
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))



def extend_wall(im, feather=70, sigma=110):
    """Düz duvar sahneleri (niş duvarı) için: kenar şeritlerinin kenar boyunca çok yumuşatılmış rengi
    dışarı uzatılır. Kenara değen nişlerin çizgileri sündürülmez; orijinalin kenarı yumuşakça bu renge geçer."""
    from scipy import ndimage as nd
    l, t, r, b = EXT
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    h, w = a.shape[:2]
    H, W = h + t + b, w + l + r
    band = 40

    def wall(strip):
        # strip: (band, n, 3) → her konum için duvarın aydınlık piksellerinin ortalaması (gölge ve niş içi hariç)
        L = strip.mean(2)
        thr = np.percentile(L, 75, axis=0)
        m = (L >= thr[None, :])[..., None]
        v = (strip * m).sum(0) / np.maximum(m.sum(0), 1)
        return nd.gaussian_filter1d(v, sigma, axis=0, mode='nearest')
    top = wall(a[:band])                                   # (w, 3)
    bot = wall(a[-band:])
    lef = wall(a[:, :band].transpose(1, 0, 2))             # (h, 3)
    rig = wall(a[:, -band:].transpose(1, 0, 2))
    Y = np.arange(H)[:, None] - t
    X = np.arange(W)[None, :] - l
    yc = np.clip(Y, 0, h - 1); xc = np.clip(X, 0, w - 1)
    dyt = np.maximum(-Y, 0); dyb = np.maximum(Y - (h - 1), 0)
    dxl = np.maximum(-X, 0); dxr = np.maximum(X - (w - 1), 0)
    dy = (dyt + dyb).astype(np.float32); dx = (dxl + dxr).astype(np.float32)
    vy = np.where(dyt > 0, 1, 0)[..., None] * top[np.broadcast_to(xc, (H, W))] + np.where(dyb > 0, 1, 0)[..., None] * bot[np.broadcast_to(xc, (H, W))]
    vx = np.where(dxl > 0, 1, 0)[..., None] * lef[np.broadcast_to(yc, (H, W))] + np.where(dxr > 0, 1, 0)[..., None] * rig[np.broadcast_to(yc, (H, W))]
    wy = (dy / np.maximum(dx + dy, 1e-6))[..., None]
    out = np.where((dy > 0)[..., None] & (dx > 0)[..., None], vy * wy + vx * (1 - wy),
                   np.where((dy > 0)[..., None], vy, vx))
    # orijinal: kenara yakın piksel bu yumuşak renge doğru geçer
    yy = np.arange(h)[:, None]; xx = np.arange(w)[None, :]
    d_t, d_b, d_l, d_r = yy, h - 1 - yy, xx, w - 1 - xx
    orig = a.copy()
    for d, line in ((d_t, top[None, :, :]), (d_b, bot[None, :, :]), (d_l, lef[:, None, :]), (d_r, rig[:, None, :])):
        m = np.clip(1 - d / feather, 0, 1)[..., None] ** 1.6
        orig = orig * (1 - m) + np.broadcast_to(line, a.shape) * m
    # köşelerdeki X biçimli geçişler kaybolsun: dışarısı ayrıca yumuşatılır
    sm = np.stack([nd.gaussian_filter(out[..., c], 50) for c in range(3)], -1)
    dist = np.sqrt(dx ** 2 + dy ** 2)[..., None]
    k = np.clip(dist / 160, 0, 1)
    out = out * (1 - k) + sm * k
    out[t:t + h, l:l + w] = orig
    # duvar dokusu: ince gren, orijinalin dışında
    rng = np.random.default_rng(7)
    n = nd.gaussian_filter(rng.normal(0, 3.2, (H, W)), .6)[..., None]
    outside = np.ones((H, W), bool); outside[t:t + h, l:l + w] = False
    out = np.where(outside[..., None], out + n, out)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def extend_mirror(im):
    """Doğal sahneler (orman, bahçe) için: dışarısı görselin aynası; kenardan uzaklaştıkça hafifçe bulanıklaşır.
    Kenar pikseli uzatılmadığı için çizgi çizgi sünme olmaz."""
    l, t, r, b = EXT
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    h, w = a.shape[:2]
    base = np.pad(a, ((t, b), (l, r), (0, 0)), mode='symmetric')
    H, W = base.shape[:2]
    dy = np.maximum(np.maximum(t - np.arange(H), np.arange(H) - (t + h - 1)), 0)[:, None]
    dx = np.maximum(np.maximum(l - np.arange(W), np.arange(W) - (l + w - 1)), 0)[None, :]
    dist = np.sqrt(dx.astype(np.float32) ** 2 + dy.astype(np.float32) ** 2)
    img = Image.fromarray(base.astype(np.uint8))
    out = base.copy()
    for rad, d0, d1 in ((3, 0, 80), (10, 60, 320), (26, 260, 800)):
        bl = np.asarray(img.filter(ImageFilter.GaussianBlur(rad))).astype(np.float32)
        m = np.clip((dist - d0) / (d1 - d0), 0, 1)[..., None]
        out = out * (1 - m) + bl * m
    out = out * (1 - np.clip(dist / 1400, 0, .18)[..., None])   # dışarısı biraz koyulaşır, göz ortada kalır
    out[t:t + h, l:l + w] = a
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def extend_rows(im, bands, feather=45, fall=.1):
    """Raf/tezgâh sahneleri için: yanlar, her satırın temiz bir sütun aralığındaki ortanca rengiyle yatay olarak devam eder.
    Duvar, raf kenarı, ışık şeridi ve tezgâh yatay çizgiler olduğundan sahne doğal biçimde genişler (bulanık leke kalmaz).
    bands: [(y0, y1, x0, x1), ...] — y0..y1 satırları için örnek alınacak nesnesiz sütunlar (orijinal piksel).
    Kenara değen nesneler (yaprak, kâse) feather boyunca bu renge yumuşakça karışır. Üst/alt, extend_wall ile uzatılır."""
    from scipy import ndimage as nd
    l, t, r, b = EXT
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    h, w = a.shape[:2]
    prof = np.zeros((h, 3), np.float32)
    for y0, y1, x0, x1 in bands:
        prof[y0:y1] = np.median(a[y0:y1, x0:x1], axis=1)
    prof = nd.gaussian_filter1d(prof, 2, axis=0, mode='nearest')
    W = w + l + r
    out = np.empty((h, W, 3), np.float32)
    out[:] = prof[:, None, :]
    # dışarı doğru çok hafif kararma: göz ortada kalır
    X = np.arange(W)
    d = np.maximum(np.maximum(l - X, X - (l + w - 1)), 0).astype(np.float32)
    out *= (1 - fall * np.clip(d / max(l, r), 0, 1) ** 1.4)[None, :, None]
    # taş dokusu: ince, yatayda uzun gren
    rng = np.random.default_rng(11)
    n = nd.gaussian_filter(rng.normal(0, 4.0, (h, W)), (.7, 2.2))[..., None]
    out += np.where((d > 0)[None, :, None], n, 0)
    # orijinalin kenarları profile yumuşakça geçer
    xx = np.arange(w)
    for dd in (xx, w - 1 - xx):
        m = (np.clip(1 - dd / feather, 0, 1) ** 1.5)[None, :, None]
        a = a * (1 - m) + prof[:, None, :] * m
    out[:, l:l + w] = a
    # üst ve alt: her sütunun kenar şeridindeki duvar/tezgâh rengi, yeşil yapraklar hariç, çok yumuşatılarak uzar
    def edge(strip):
        L = strip.mean(2)
        thr = np.percentile(L, 70, axis=0)
        m = (L >= thr[None, :])[..., None]
        v = (strip * m).sum(0) / np.maximum(m.sum(0), 1)
        leaf = v[:, 1] > v[:, 0] * .97                   # yaprak (yeşil) sütunları: komşu duvar rengini alır
        if leaf.any() and not leaf.all():
            idx = np.where(~leaf)[0]
            v[leaf] = v[idx[np.abs(idx[None, :] - np.where(leaf)[0][:, None]).argmin(1)]]
        return nd.gaussian_filter1d(v, 120, axis=0, mode='nearest')
    # üst: sahnenin dış duvar rengi, tek ton (yapraklı köşe ve tavandaki ışık sızmaz); alt: tezgâh önü
    top = np.broadcast_to(np.median(a[150:420, 700:1300].reshape(-1, 3), 0) * .93, (W, 3)).copy()
    bot = edge(out[-30:])
    H = h + t + b
    full = np.empty((H, W, 3), np.float32)
    yy = np.arange(t)[::-1].astype(np.float32)[:, None, None]          # orijinalden uzaklık
    full[:t] = top[None] * (1 - .08 * np.clip(yy / t, 0, 1))
    yb = np.arange(b).astype(np.float32)[:, None, None]
    full[t + h:] = bot[None] * (1 - .1 * np.clip(yb / b, 0, 1))
    # orijinalin üst/alt kenarı bu renge yumuşakça geçer (kenara değen yapraklar kesik görünmez)
    fe = 1                                   # üst kenar olduğu gibi kalır (yapraklar silikleşmez)
    mt = (np.clip(1 - np.arange(h) / fe, 0, 1) ** 1.6)[:, None, None]
    mb = (np.clip(1 - np.arange(h)[::-1] / 40, 0, 1) ** 1.6)[:, None, None]
    out = out * (1 - mt) + top[None] * mt
    out = out * (1 - mb) + bot[None] * mb
    full[t:t + h] = out
    n = nd.gaussian_filter(rng.normal(0, 3.0, (H, W)), (.7, 1.4))[..., None]
    outside = np.ones((H, W), bool); outside[t:t + h] = False
    full = np.where(outside[..., None], full + n, full)
    return Image.fromarray(np.clip(full, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    import sys
    extend(Image.open(sys.argv[1])).save(sys.argv[2], quality=88)
