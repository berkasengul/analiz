#!/usr/bin/env python3
"""
Antalya Reçelcisi'ne özel ön hazırlık: antalyarecelcisi.com ürün görsellerinden kavanoz kesimi.

Ürün görselleri 1080×1080 infografik: solda beyaz zeminde kavanoz, sağda ikon kartı, altta renkli bant.
Kavanoz bölgesi kırpılır. Kapaktaki beyaz bez beyaz zemine karıştığı ve boyundaki sim ip ile nazar boncuğu sola
sarktığı için silüet fotoğraftan değil geometriden çıkar: gövde genişliğinde, köşeleri yuvarlatılmış bir dikdörtgen
(kavanozlar düz silindir; tools/jar.py profili satır genişliğinden okur).

Girdi:  tools/.cache/src/raw/<site adresi>.jpg
Çıktı:  tools/.cache/src/img/<ürün id>--0.png

  python3 tools/prep.py [--sheet x.jpg]
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marka as M  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'tools', '.cache', 'src', 'raw')
OUT = os.path.join(ROOT, 'tools', '.cache', 'src', 'img')
BOX = (30, 40, 505, 830)       # 1080² infografikte kavanoz bölgesi (ikon kartının solu, renkli bandın üstü)


def jar_cut(im, thr=34):
    """Kavanozlar düz silindir: silüet, gövde genişliğinde köşeleri yuvarlatılmış bir dikdörtgendir.
    Gövde (cam + etiket) yüksek eşikle bulunur; kapaktaki beyaz bez zemine karıştığı için kapak üstü, gövde
    sütunlarında beyazdan hafifçe ayrılan ilk satırdan (bezin desenli kenarı, sim ip) okunur. Alt sınır, gövde
    sütunlarının yarısından fazlasının belirgin renkli olduğu son satırdır (altındaki gölge dışarıda kalır)."""
    if im.size == (1080, 1080):
        im = im.crop(BOX)
    rgb = np.asarray(im.convert('RGB'))
    d = (255 - rgb.astype(np.int16)).max(2)
    m = nd.binary_opening(d > thr, iterations=2)
    lab, n = nd.label(m)
    if n > 1:
        m = lab == 1 + int(np.argmax(nd.sum(m, lab, range(1, n + 1))))
    ys = np.where(m.any(1))[0]
    y0, y1 = ys[0], ys[-1]
    body = range(int(y0 + (y1 - y0) * .5), int(y0 + (y1 - y0) * .9))
    L = np.array([np.where(m[y])[0][0] for y in body]); R = np.array([np.where(m[y])[0][-1] for y in body])
    l, r = int(np.median(L)), int(np.median(R))
    band = d[:, l + (r - l) // 8: r - (r - l) // 8]
    strong = (band > thr).mean(1)
    yb = int(np.where(strong > .5)[0][-1])
    weak = (band > 12).mean(1)
    yt = int(np.where(weak[:yb] > .06)[0][0])
    H, W = d.shape
    yy, xx = np.mgrid[0:H, 0:W]
    rad = (r - l) * .12
    inside = (xx >= l) & (xx <= r) & (yy >= yt) & (yy <= yb)
    for cy, sy in ((yt + rad, -1), (yb - rad, 1)):
        for cx_, sx in ((l + rad, -1), (r - rad, 1)):
            corner = (sx * (xx - cx_) > 0) & (sy * (yy - cy) > 0)
            inside &= ~(corner & ((xx - cx_) ** 2 + (yy - cy) ** 2 > rad ** 2))
    al = nd.gaussian_filter(inside.astype(np.float32), .8) * 255
    o = Image.fromarray(np.dstack([rgb, al.astype(np.uint8)]), 'RGBA')
    return o.crop(o.getbbox())


def main():
    os.makedirs(OUT, exist_ok=True)
    outs = []
    for it in M.ITEMS:
        o = jar_cut(Image.open(os.path.join(RAW, it['slug'] + '.jpg')))
        o.save(os.path.join(OUT, f'{it["id"]}--0.png'))
        outs.append(o)
        print(it['id'], o.size)
    if '--sheet' in sys.argv:
        th = [o.copy() for o in outs]
        for t in th:
            t.thumbnail((150, 260))
        W = Image.new('RGB', (150 * 10, 260 * ((len(th) + 9) // 10)), (90, 120, 90))
        for k, t in enumerate(th):
            W.paste(t, ((k % 10) * 150, (k // 10) * 260), t)
        W.save(sys.argv[sys.argv.index('--sheet') + 1])


if __name__ == '__main__':
    main()
