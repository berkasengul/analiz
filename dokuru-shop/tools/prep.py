#!/usr/bin/env python3
"""
Dokuru'ya özel ön hazırlık: dokuru.tr ürün görsellerinden kap kesimi.

Görseller 1080×1080, beyaz zeminde önden çekilmiş kap. Kapak beyaz olduğu için zeminden zayıf bir eşikle
(gölge ve kenar tonu) ayrılır; kap her satırda dışbükey olduğundan satırın en sol ve en sağ noktası arası
doldurulur. Alttaki ince gölge, genişliğin birden düştüğü satırlar atılarak kesilir.

Girdi:  tools/.cache/src/raw/<ürün adresi>__0.webp
Çıktı:  tools/.cache/src/img/<ürün id>--0.png

  python3 tools/prep.py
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


def tub_cut(im, thr=9):
    rgb = np.asarray(im.convert('RGB'))
    d = (255 - rgb.astype(np.int16)).max(2)
    m = nd.binary_opening(d > thr, iterations=2)
    lab, n = nd.label(m)
    if n > 1:
        m = lab == 1 + int(np.argmax(nd.sum(m, lab, range(1, n + 1))))
    out = np.zeros_like(m)
    ys = np.where(m.any(1))[0]
    W = np.zeros(m.shape[0])
    for y in ys:
        xs = np.where(m[y])[0]
        out[y, xs[0]:xs[-1] + 1] = True
        W[y] = xs[-1] - xs[0]
    y1 = ys[-1]
    while y1 > ys[0] and W[y1] < W.max() * .6:
        out[y1] = False
        y1 -= 1
    al = nd.gaussian_filter(out.astype(np.float32), .8) * 255
    o = Image.fromarray(np.dstack([rgb, al.astype(np.uint8)]), 'RGBA')
    return o.crop(o.getbbox())


def main():
    os.makedirs(OUT, exist_ok=True)
    for it in M.ITEMS:
        o = tub_cut(Image.open(os.path.join(RAW, it['slug'] + '__0.webp')))
        o.save(os.path.join(OUT, f'{it["id"]}--0.png'))
        print(it['id'], o.size)


if __name__ == '__main__':
    main()
