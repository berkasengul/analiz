"""Anasayfa podyum görseli: taban görseldeki kurutulmuş meyveleri siler, rengi krem tonuna çeker
ve önde duracak fındık/fıstık katmanını (hero-fruit.webp) katalog fotoğraflarından keser.

  python3 tools/kralhero.py     → img/site/hero-podium.webp, img/site/hero-fruit.webp
Kaynak: tools/.cache/src/podium-base.webp (taban podyum), tools/.cache/src/pdfimg/*.jpg
"""
import os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', '.cache', 'src')
FG_BOX = (560, 770, 1290, 900)    # pages.py PODIUM_FG ile aynı olmalı


def podium():
    a = np.asarray(Image.open(os.path.join(SRC, 'podium-base.webp')).convert('RGB')).astype(np.float32)
    H, W, _ = a.shape
    sat = a.max(2) - a.min(2)
    m = np.zeros((H, W), bool)
    m[785:905] = sat[785:905] > 40
    m = nd.binary_dilation(m, iterations=7)
    m[:784] = False
    lab, n = nd.label(m)
    w = (~m).astype(np.float32)
    lo = np.stack([nd.gaussian_filter(a[..., c] * w, 25) / np.maximum(nd.gaussian_filter(w, 25), 1e-4) for c in range(3)], -1)
    hi = a - np.stack([nd.gaussian_filter(a[..., c], 25) for c in range(3)], -1)
    out = a.copy()
    for o in nd.find_objects(lab):
        ys, xs = o
        bw = xs.stop - xs.start
        sx = 1200                               # temiz zemin dokusu (bloklar ile portakal arası)
        mm = m[ys, xs][..., None]
        k = np.arange(bw) % 460
        cols = sx + np.where(k < 230, k, 459 - k)    # aynalı döşeme: 1200–1430 arası temiz şerit
        out[ys, xs] = np.where(mm, lo[ys, xs] + hi[ys][:, cols], a[ys, xs])
    soft = nd.gaussian_filter(m.astype(np.float32), 3)[..., None]
    out = a * (1 - soft) + out * soft
    lum = 0.3 * out[..., 0] + 0.59 * out[..., 1] + 0.11 * out[..., 2]
    graded = lum[..., None] * np.array([1.0, 0.955, 0.86])[None, None, :] * 1.02
    out = out * 0.35 + graded * 0.65
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(os.path.join(ROOT, 'img', 'site', 'hero-podium.webp'), 'WEBP', quality=86, method=6)


def nuts(f, box):
    im = Image.open(os.path.join(SRC, 'pdfimg', f + '.jpg')).convert('RGB').crop(box)
    a = np.asarray(im).astype(int)
    m = ((a.max(2) - a.min(2)) > 38) & (a.min(2) < 215)
    m = nd.binary_fill_holes(nd.binary_closing(m, iterations=2))
    m = nd.binary_opening(m, iterations=1)
    lab, n = nd.label(m)
    res = []
    for k, o in enumerate(nd.find_objects(lab)):
        s = (lab[o] == k + 1).sum()
        if not 250 < s < 6000:
            continue
        al = Image.fromarray(((lab == k + 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
        c = im.copy(); c.putalpha(al)
        res.append(c.crop((o[1].start - 2, o[0].start - 2, o[1].stop + 2, o[0].stop + 2)))
    return res


def foreground():
    hz = nuts('i-003-012', (60, 250, 560, 400))     # fındık
    ps = nuts('i-003-013', (50, 240, 600, 400))     # Antep fıstığı
    x0, y0, x1, y1 = FG_BOX
    layer = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0))
    sh = Image.new('L', layer.size, 0)
    # (görsel, x, y_alt, ölçek) kutu içinde
    plan = [(hz[1], 40, 100, 1.5), (hz[2], 95, 118, 1.45), (hz[3], 150, 96, 1.35), (ps[3], 210, 112, 1.45),
            (ps[1], 520, 108, 1.4), (hz[4], 580, 122, 1.5), (ps[4], 640, 100, 1.4), (hz[5], 330, 126, 1.3)]
    items = []
    for c, x, yb, s in plan:
        c2 = c.resize((int(c.size[0] * s), int(c.size[1] * s)), Image.LANCZOS)
        items.append((c2, x, yb - c2.size[1]))
        e = c2.split()[3].resize((c2.size[0], max(2, c2.size[1] // 4)))
        sh.paste(255, (x + 4, yb - e.size[1] // 2 + 2), e)
    sh = sh.filter(ImageFilter.GaussianBlur(5)).point(lambda v: v * 0.45)
    layer.paste((70, 50, 30, 255), (0, 0), sh)
    for c2, x, y in sorted(items, key=lambda t: t[2] + t[0].size[1]):
        layer.alpha_composite(c2, (x, y))
    layer.save(os.path.join(ROOT, 'img', 'site', 'hero-fruit.webp'), 'WEBP', quality=88, method=6)


if __name__ == '__main__':
    podium()
    if '--fg' in os.sys.argv:      # isteğe bağlı: fındık/fıstık ön katmanı (varsayılan kapalı)
        foreground()
    print('podyum yazıldı')
