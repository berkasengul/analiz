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


if __name__ == '__main__':
    import sys
    extend(Image.open(sys.argv[1])).save(sys.argv[2], quality=88)
