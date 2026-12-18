#!/usr/bin/env python3
"""
HapHug'a özel ön hazırlık: haphug.com.tr ürün görsellerinden poşet kesimi.

Görseller beyaz (mangoda siyah) zeminde önden çekilmiş poşet; çevresinde uçuşan meyve parçaları var. Zemin rengi köşelerden
okunur. Poşet sütunları boyunca uzun kesintisiz bir dikey parça oluşturur, meyve parçaları oluşturmaz: en uzun dikey parçası
en uzununun %80'i olan sütunlar poşetin enini, bu sütunlar arasında neredeyse tam dolu satırlar boyunu verir.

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


def runs(mat):
    out = np.zeros(mat.shape[0], int)
    for i, r in enumerate(mat):
        if r.any():
            dd = np.diff(np.concatenate([[0], r.astype(np.int8), [0]]))
            out[i] = (np.where(dd == -1)[0] - np.where(dd == 1)[0]).max()
    return out


def pouch_cut(im, thr=14):
    rgb = np.asarray(im.convert('RGB')).astype(np.int16)
    k = 8
    bg = np.median(np.concatenate([rgb[:k, :k].reshape(-1, 3), rgb[:k, -k:].reshape(-1, 3),
                                   rgb[-k:, :k].reshape(-1, 3), rgb[-k:, -k:].reshape(-1, 3)]), 0)
    fg = nd.binary_opening(np.abs(rgb - bg).max(2) > thr, iterations=2)
    lab, n = nd.label(fg)
    if n > 1:
        fg = lab == 1 + int(np.argmax(nd.sum(fg, lab, range(1, n + 1))))
    cr = runs(fg.T)
    cols = np.where(cr >= cr.max() * .8)[0]
    xl, xr = cols[0], cols[-1]
    rows = np.where(runs(fg[:, xl:xr + 1]) >= (xr - xl) * .9)[0]
    yt, yb = rows[0], rows[-1]
    m = np.zeros_like(fg)
    m[yt:yb + 1, xl:xr + 1] = fg[yt:yb + 1, xl:xr + 1]
    m = nd.binary_fill_holes(m)
    al = nd.gaussian_filter(m.astype(np.float32), .8) * 255
    o = Image.fromarray(np.dstack([rgb.astype(np.uint8), al.astype(np.uint8)]), 'RGBA')
    return o.crop(o.getbbox())


def main():
    os.makedirs(OUT, exist_ok=True)
    have = os.listdir(RAW)
    for it in M.ITEMS:
        f = next(x for x in have if x.endswith('__0.webp') and it['slug'].startswith(x[:-8]))
        o = pouch_cut(Image.open(os.path.join(RAW, f)))
        o.save(os.path.join(OUT, f'{it["id"]}--0.png'))
        print(it['id'], o.size)


if __name__ == '__main__':
    main()
