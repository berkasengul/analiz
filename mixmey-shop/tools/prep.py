#!/usr/bin/env python3
"""
Mixmey'e özel ön hazırlık: mixmey.com ürün görselleri zaten şeffaf zeminli (RGBA). Paket kenarına kırpılır,
en büyük parça kalır, büyük olanlar küçültülür.

Girdi:  tools/.cache/src/raw/<dosya>.webp     (bar-<meyve>, jel-<çeşit>)
Çıktı:  tools/.cache/src/img/<ürün id>--0.png

  python3 tools/prep.py [--sheet x.jpg]
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'tools', '.cache', 'src', 'raw')
OUT = os.path.join(ROOT, 'tools', '.cache', 'src', 'img')

PREP = {
    'bar-yaban-mersini': 'bar-yabanmersini', 'bar-ahududu': 'bar-ahududu', 'bar-bogurtlen': 'bar-bogurtlen',
    'bar-cilek': 'bar-cilek', 'bar-erik': 'bar-erik', 'bar-visne': 'bar-visne', 'bar-seftali': 'bar-seftali',
    'bar-ananas': 'bar-ananas', 'bar-incir': 'bar-incir', 'bar-muz': 'bar-muz', 'bar-mango': 'bar-mango',
    'jelimey-klasik': 'jel-klasik', 'jelimey-eksi': 'jel-eksi', 'jelimey-tropik': 'jel-tropik',
}


def clean(im, maxh=1500):
    a = np.asarray(im.convert('RGBA')).copy()
    m = a[..., 3] > 40
    lab, n = nd.label(m)
    if n > 1:
        keep = lab == 1 + int(np.argmax(nd.sum(m, lab, range(1, n + 1))))
        a[..., 3] = np.where(nd.binary_dilation(keep, iterations=3), a[..., 3], 0)
    o = Image.fromarray(a, 'RGBA')
    o = o.crop(o.getbbox())
    if o.height > maxh:
        o = o.resize((round(o.width * maxh / o.height), maxh), Image.LANCZOS)
    return o


def main():
    os.makedirs(OUT, exist_ok=True)
    outs = []
    for pid, f in PREP.items():
        o = clean(Image.open(os.path.join(RAW, f + '.webp')))
        p = os.path.join(OUT, f'{pid}--0.png')
        o.save(p)
        outs.append(o)
        print(pid, o.size)
    if '--sheet' in sys.argv:
        th = [o.copy() for o in outs]
        for t in th:
            t.thumbnail((200, 300))
        W = Image.new('RGB', (200 * len(th), 300), (120, 120, 120))
        for k, t in enumerate(th):
            W.paste(t, (k * 200, 0), t)
        W.save(sys.argv[sys.argv.index('--sheet') + 1])


if __name__ == '__main__':
    main()
