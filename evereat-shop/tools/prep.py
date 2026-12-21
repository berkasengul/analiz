#!/usr/bin/env python3
"""
Evereat'e özel ön hazırlık: evereat.com ürün görsellerinde paketin çevresinde meyveler var.
3D modele yalnızca paket girsin diye her görselden paketi ayırır:

  teneke (Premium): fotoğraftan ölçülen kapak kutusu (sol, sağ, üst, alt; kaynak px) ve elips uçlu maske
  poşet (Daily):     fotoğraftan ölçülen gövde kutusu, yuvarlak köşeli maske

Girdi:  tools/.cache/src/raw/<evereat görseli>.webp
Çıktı:  tools/.cache/src/img/<ürün id>.png  (marka.py 'imgs' bu dosyaları okur)
        tools/.cache/src/img/<ürün id>-orig.png  (galeri için meyveli özgün görsel, beyaz zeminde)
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'tools', '.cache', 'src', 'raw')
OUT = os.path.join(ROOT, 'tools', '.cache', 'src', 'img')

# id → (görsel, kutu) ; kutu: teneke kapağının dış sınırları (sol, sağ, üst, alt) kaynak px, ölçüldü
TINS = {
    'p-anatolian': ('1-evereat-anatolian-mix-meyveli', (183, 769, 148, 787)),
    'p-mersin': ('1-evereat-blueberry-yaban-mersini-meyveli', (127, 669, 70, 764)),
    'p-berry': ('1-evereat-ever-berry-meyveli', (133, 703, 110, 777)),
    'p-exotic': ('1-evereat-exotic-bites-meyveli', (172, 725, 202, 852)),
    'p-kavun': ('1-evereat-melon-kavun-meyveli', (122, 710, 110, 788)),
    'p-dut': ('1-evereat-mulberry-dut-meyveli', (148, 731, 77, 802)),
    'p-hurma': ('1-evereat-persimmmon-cennet-hurmasi-meyveli', (124, 665, 160, 858)),
    'p-ananas': ('1-evereat-pineapple-ananas-meyveli', (188, 727, 170, 815)),
    'p-frambuaz': ('1-evereat-raspberry-ahududu-meyveli', (170, 739, 83, 773)),
    'p-cilek': ('1-evereat-strawberry-cilek-meyveli', (190, 693, 148, 774)),
}
# poşet gövdesinin dış sınırları (sol, sağ, üst, alt) kaynak px, ölçüldü
POUCHES = {
    'd-cilek-dilim': ('1-strawberry-cilek-dilim-meyveli-paket', (126, 712, 94, 1000)),
    'd-kavun': ('1-evereat-melon-kavun-meyveli-paket', (142, 761, 61, 944)),
    'd-cilek': ('1-strawberry-cilek-meyveli-pakets-1', (186, 724, 127, 920)),
    'd-elma': ('1-evereat-green-apple-elma-meyveli-paket', (206, 729, 60, 958)),
    'd-hurma': ('1-evereat-persimmon-cennet-hurmasi-meyveli-paket', (158, 750, 89, 947)),
    'd-ananas': ('1-evereat-pineapple-ananas-meyveli-paket', (160, 726, 85, 906)),
    'd-frambuaz': ('1-evereat-raspberry-frambuaz-meyveli-paket', (124, 743, 114, 1001)),
    'd-dut': ('1-evereat-mulberry-dut-meyveli-paket', (175, 759, 10, 934)),
}
ELL = 0.085      # teneke uçlarındaki elipsin yarı yüksekliği / genişlik


def load(name):
    return Image.open(os.path.join(RAW, name + '.webp')).convert('RGBA')


INSET = 0.025    # kapak gövdeden biraz geniştir: kenarlarda arka plan dokuya girmesin diye kutu daraltılır


def tin(im, box):
    L, R, T, B = box
    L, R = round(L + (R - L) * INSET), round(R - (R - L) * INSET)
    w = R - L
    b = ELL * w
    m = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(m)
    d.rectangle([L, T + b, R, B - b], fill=255)
    d.ellipse([L, T, R, T + 2 * b], fill=255)
    d.ellipse([L, B - 2 * b, R, B], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.2))
    # silüet yalnızca geometrik maskeden gelir (öndeki meyve silüeti bozmasın, profil simetrik kalsın);
    # maskenin içinde kalan saydam pikseller en yakın teneke pikseliyle doldurulur
    a = np.asarray(im).astype(np.float32)
    solid = a[..., 3] > 200
    idx = nd.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    rgb = a[..., :3][idx[0], idx[1]]
    out = Image.fromarray(np.dstack([rgb, np.asarray(m, np.float32)]).astype(np.uint8), 'RGBA')
    return out.crop((L - 2, T - 2, R + 2, B + 2))


def pouch(im, box):
    L, R, T, B = box
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([L, T, R, B], radius=round((R - L) * .045), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.0))
    a = np.minimum(np.asarray(im)[..., 3], np.asarray(m))
    out = im.copy(); out.putalpha(Image.fromarray(a))
    return out.crop((max(0, L - 2), max(0, T - 2), R + 2, B + 2))


def main():
    os.makedirs(OUT, exist_ok=True)
    for pid, (name, box) in TINS.items():
        im = load(name)
        tin(im, box).save(os.path.join(OUT, f'{pid}.png'))
        im.save(os.path.join(OUT, f'{pid}-orig.png'))
    for pid, (name, box) in POUCHES.items():
        im = load(name)
        pouch(im, box).save(os.path.join(OUT, f'{pid}.png'))
        im.save(os.path.join(OUT, f'{pid}-orig.png'))
    print('hazır:', len(TINS) + len(POUCHES), 'ürün →', OUT)
    if '--sheet' in sys.argv:
        ids = list(TINS) + list(POUCHES)
        S = Image.new('RGB', (9 * 220, 2 * 250), (120, 120, 120))
        for k, pid in enumerate(ids):
            c = Image.open(os.path.join(OUT, f'{pid}.png')); c.thumbnail((210, 240))
            S.paste(c, ((k % 9) * 220 + 5, (k // 9) * 250 + 5), c)
        S.save(sys.argv[-1])


if __name__ == '__main__':
    main()
