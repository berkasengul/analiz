#!/usr/bin/env python3
"""
Datça Köy Ürünleri'ne özel ön hazırlık: ballibadem.com ürün görselleri sahne fotoğrafı (ürün masada, arkada
bahçe, deniz, zeytin dalı…). Ürün rembg (isnet-general-use) ile ayrılır, en büyük parça kalır, delikler dolar.

Girdi:  tools/.cache/src/raw/<site adresi>__<sıra>.webp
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
_S = None


def cut(im):
    global _S
    from rembg import remove, new_session
    if _S is None:
        _S = new_session('isnet-general-use')
    a = np.asarray(remove(im, session=_S))[..., 3]
    m = a > 110
    lab, n = nd.label(m)
    if n > 1:
        m = lab == 1 + int(np.argmax(nd.sum(m, lab, range(1, n + 1))))
    m = nd.binary_fill_holes(m)
    al = (nd.gaussian_filter(m.astype(np.float32), .8) * 255).astype(np.uint8)
    o = Image.fromarray(np.dstack([np.asarray(im), al]), 'RGBA')
    return o.crop(o.getbbox())


def main():
    os.makedirs(OUT, exist_ok=True)
    outs = []
    for it in M.ITEMS:
        src = os.path.join(RAW, f'{it["slug"]}__{it["src"]}.webp')
        o = cut(Image.open(src).convert('RGB'))
        o.save(os.path.join(OUT, f'{it["id"]}--0.png'))
        outs.append(o)
        print(it['id'], o.size)
    if '--sheet' in sys.argv:
        th = [o.copy() for o in outs]
        for t in th:
            t.thumbnail((140, 250))
        W = Image.new('RGB', (150 * 10, 260 * ((len(th) + 9) // 10)), (60, 110, 60))
        for k, t in enumerate(th):
            W.paste(t, ((k % 10) * 150, (k // 10) * 260), t)
        W.save(sys.argv[sys.argv.index('--sheet') + 1])


if __name__ == '__main__':
    main()
