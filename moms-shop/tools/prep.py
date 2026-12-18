#!/usr/bin/env python3
"""
Mom's Natural Foods'a özel ön hazırlık: momsnaturalfoods.com.tr ürün görsellerinden 3D model ve galeri dosyaları.

- Granolalar sitede "2'li paket" görseliyle satılıyor: iki poşet üst üste, sağ altta "2 PAKET" rozeti. Öndeki
  poşet (sol alt) tam görünür; o bölge kırpılır, rembg ile zemin ayrılır (en büyük parça kalır).
- Granola arka yüzleri (kraft poşet arkası) ve bites/cookie paketleri beyaz zeminde tek başına çekilmiş.
- Galeri: sitedeki sahne fotoğrafları ve besin değeri tabloları olduğu gibi (JPG).

Girdi:  tools/.cache/src/raw/<site adresi>__<sıra>.webp   (sitedeki görsel sırası)
Çıktı:  tools/.cache/src/img/<ürün id>--<k>.png|jpg      (0 ön yüz, sonra arka ve galeri; marka.py'deki sırayla)

  python3 tools/prep.py [--sheet x.jpg]
"""
import glob
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'tools', '.cache', 'src', 'raw')
OUT = os.path.join(ROOT, 'tools', '.cache', 'src', 'img')

FRONT_2LI = (184, 366, 640, 1050)    # 1080×1080 "2'li paket" görselinde öndeki poşet (sol alt; sağında rozet ve arka poşet)

# ürün id → (site adresi, ön yüz: (sıra, kırpma ya da None), arka yüz sırası ya da None, galeri sıraları)
PREP = {
    'granola-cilek-chia':    ('2li-cilek-chia-granola-280g', (0, FRONT_2LI), None, [1, 2, 3]),
    'granola-kakao-findik':  ('2li-kakao-findik-granola-2x280g', (0, FRONT_2LI), 3, [1, 2]),
    'granola-yaban-mersini': ('yaban-mersinli-granola-2x280g', (0, FRONT_2LI), 3, [1, 2]),
    'granola-muz-ceviz':     ('2li-muz-ceviz-granola-280g', (0, FRONT_2LI), 3, [1, 2]),
    'granola-yer-fistigi':   ('2li-yer-fistikli-granola-2x280g', (0, FRONT_2LI), None, []),
    'bites-kakao-findik':    ('glutensiz-granola-bites-kakao-findik', (0, None), None, [1, 2, 3]),
    'bites-yaban-mersini':   ('glutensiz-granola-bites-yaban-mersini-yemis', (0, None), None, [1, 2, 3]),
    'bites-yer-fistigi':     ('glutensiz-granola-bites-yer-fistigi-kakao', (0, None), None, [1, 2, 3]),
    'cookie-badem-kakao':    ('badem-kakaolu-cookie', (0, None), None, [1, 2, 3]),
    'cookie-kakao-ceviz':    ('glutensiz-brownie-cookie', (0, None), None, []),
    'cookie-limon-hindistan': ('glutensiz-hindistan-cevizli-limonlu-cookie', (0, None), None, [1, 2, 3]),
}

_SESSION = None


def raw(slug, k):
    f = glob.glob(os.path.join(RAW, f'{slug}__{k}.*'))
    if not f:
        raise FileNotFoundError(f'{slug}__{k}')
    return Image.open(f[0]).convert('RGB')


def white_cut(im, thr=14):
    """Bembeyaz stüdyo zemini: beyazdan uzaklık eşiği, delikler dolar, en büyük parça kalır, kenar 1 px yumuşar."""
    a = np.asarray(im).astype(np.int16)
    m = (255 - a).max(2) > thr
    m = nd.binary_closing(m, iterations=2)
    m = nd.binary_fill_holes(m)
    m = nd.binary_opening(m, iterations=2)
    lab, n = nd.label(m)
    if n > 1:
        m = lab == 1 + int(np.argmax(nd.sum(m, lab, range(1, n + 1))))
    al = nd.gaussian_filter(m.astype(np.float32), .8) * 255
    o = Image.fromarray(np.dstack([np.asarray(im), al.astype(np.uint8)]), 'RGBA')
    return o.crop(o.getbbox())


def cut(im):
    """rembg ile zemin ayrılır; RGB orijinalden, alfa rembg'den. En büyük parça kalır, satır içi delikler dolar."""
    global _SESSION
    from rembg import remove, new_session
    if _SESSION is None:
        _SESSION = new_session('isnet-general-use')
    m = np.asarray(remove(im, session=_SESSION))[..., 3]
    al = m > 100
    lab, n = nd.label(al)
    if n > 1:
        k = 1 + int(np.argmax(nd.sum(al, lab, range(1, n + 1))))
        keep = nd.binary_dilation(lab == k, iterations=2)
        m = np.where(keep, m, 0)
    m = m.copy()
    full = m > 128
    for y in np.where(full.any(1))[0]:
        r = np.where(full[y])[0]
        m[y, r[0]:r[-1] + 1] = np.maximum(m[y, r[0]:r[-1] + 1], 250)
    a = np.dstack([np.asarray(im), m]).astype(np.uint8)
    o = Image.fromarray(a, 'RGBA')
    return o.crop(o.getbbox())


def main():
    os.makedirs(OUT, exist_ok=True)
    sheet = []
    for pid, (slug, (fk, box), back, gal) in PREP.items():
        im = raw(slug, fk)
        if box:
            im = im.crop(box)
        fc = white_cut(im)
        fc.save(os.path.join(OUT, f'{pid}--0.png'))
        sheet.append(fc)
        k = 1
        if back is not None:
            bc = white_cut(raw(slug, back))
            bc.save(os.path.join(OUT, f'{pid}--{k}.png'))
            sheet.append(bc)
            k += 1
        for g in gal:
            raw(slug, g).save(os.path.join(OUT, f'{pid}--{k}.jpg'), quality=88)
            k += 1
        print(pid, 'ön' + (' + arka' if back is not None else ''), f'+ {len(gal)} galeri')
    if '--sheet' in sys.argv:
        out = sys.argv[sys.argv.index('--sheet') + 1]
        T = 260
        sh = Image.new('RGB', (T * 8, T * ((len(sheet) + 7) // 8)), (60, 120, 70))
        for i, c in enumerate(sheet):
            c = c.copy(); c.thumbnail((T - 10, T - 10))
            sh.paste(c, ((i % 8) * T + 5, (i // 8) * T + 5), c)
        sh.save(out, quality=85)


if __name__ == '__main__':
    main()
