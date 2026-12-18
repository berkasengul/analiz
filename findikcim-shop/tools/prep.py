#!/usr/bin/env python3
"""
Fındıkcım'a özel ön hazırlık: findikcim.com.tr ürün görsellerinden 3D model ve galeri dosyalarını çıkarır.

Ürün görselleri düz renkli stüdyo zemininde çekilmiş (kavanozlar ve poşetler). Ön (ve varsa arka) yüz
zeminden rembg ile ayrılır; galeri için özgün görseller küçültülüp kopyalanır.

Girdi:  tools/.cache/src/raw/<findikcim ürün adresi>__<sıra>.<uzantı>   (sitedeki görsel sırası)
Çıktı:  tools/.cache/src/img/<ürün id>.png        ön yüz kesimi (saydam)
        tools/.cache/src/img/<ürün id>-b.png      arka yüz kesimi (varsa)
        tools/.cache/src/img/<ürün id>-g<n>.jpg   galeri görselleri (özgün, küçültülmüş)
marka.py 'imgs' listesi bu dosyaları okur (gal_files).

  python3 tools/prep.py           hepsi
  python3 tools/prep.py --sheet x.jpg   ayrıca kesimlerin kontrol sayfası
"""
import glob
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'tools', '.cache', 'src', 'raw')
OUT = os.path.join(ROOT, 'tools', '.cache', 'src', 'img')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marka import PREP  # noqa: E402  id → (adres, ön, arka|None, [galeri sıraları])


def raw(slug, k):
    f = glob.glob(os.path.join(RAW, f'{slug}__{k}.*'))
    if not f:
        raise FileNotFoundError(f'{slug}__{k}')
    im = Image.open(f[0]).convert('RGB')
    im.thumbnail((1600, 1600), Image.LANCZOS)
    return im


def main():
    from rembg import new_session, remove
    sess = new_session('isnet-general-use')
    os.makedirs(OUT, exist_ok=True)
    for pid, (slug, f, b, gal) in PREP.items():
        for k, suf in ((f, ''), (b, '-b')):
            if k is None:
                continue
            dst = os.path.join(OUT, f'{pid}{suf}.png')
            if not os.path.exists(dst):
                cut = remove(raw(slug, k), session=sess)
                cut.crop(cut.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox()).save(dst)
        for n, k in enumerate(gal):
            im = raw(slug, k)
            im.thumbnail((1400, 1400), Image.LANCZOS)
            im.save(os.path.join(OUT, f'{pid}-g{n}.jpg'), quality=90)
        print('.', end='', flush=True)
    print('\nhazır:', len(PREP), 'ürün →', OUT)
    if '--sheet' in sys.argv:
        ids = list(PREP)
        S = Image.new('RGB', (9 * 220, 2 * 250), (110, 110, 110))
        for i, pid in enumerate(ids):
            c = Image.open(os.path.join(OUT, f'{pid}.png')); c.thumbnail((210, 240))
            S.paste(c, ((i % 9) * 220 + 5, (i // 9) * 250 + 5), c)
        S.save(sys.argv[-1])


if __name__ == '__main__':
    main()
