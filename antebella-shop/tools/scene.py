#!/usr/bin/env python3
"""
Antebella anasayfa sahnesi: krem taş duvarlı, kemerli, ışıklı rafları olan vitrin (kullanıcının verdiği görsel).

Görselde üst rafta iki, tezgahta bir mermer kaide var. Beş ürünün hepsi kaidede dursun diye ortadaki
kaidenin temiz sağ yarısı aynalanarak tam bir kaide çıkarılır ve tezgahın sol ve sağına küçültülerek
konur (gölgesiyle). Sonra görsel şablonun sahne oranına (1672×941) kırpılıp ölçeklenir.

Girdi:  tools/.cache/src/scene/vitrin.webp   (1585×992)
Çıktı:  tools/.cache/src/hero-vitrin.png
marka.PODIUM koordinatları bu çıktıya göredir (ORJ → sahne: x·K, (y − Y0)·K).
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', '.cache', 'src')

# ortadaki kaide (özgün piksel): merkez x, yarıçap, üst elips merkezi, alt elips merkezi, elips yarı yüksekliği
PX, PR, TOP, BOT, RY = 772, 233, 771.5, 823.5, 25.5
# yeni kaideler: (merkez x, alt kenarın y'si, ölçek)
NEW = [(392, 846, .62), (1172, 846, .6)]
Y0, Y1 = 40, 932            # kırpma: 1585×892 → 1672×941
W, H = 1672, 941


def pedestal(im):
    x0, x1 = PX - PR - 2, PX + PR + 2
    y0, y1 = int(TOP - RY - 2), int(BOT + RY + 3)
    m = Image.new('L', im.size, 0)
    d = ImageDraw.Draw(m)
    d.ellipse([PX - PR, TOP - RY, PX + PR, TOP + RY], fill=255)
    d.rectangle([PX - PR, TOP, PX + PR, BOT], fill=255)
    d.ellipse([PX - PR, BOT - RY, PX + PR, BOT + RY], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.2))
    p = im.copy(); p.putalpha(m)
    p = p.crop((x0, y0, x1, y1))
    # sol yarıda fıstık ve yaprak var: temiz sağ yarıyı aynala
    a = np.asarray(p).copy()
    c = PX - x0
    right = a[:, c:]
    a[:, c - right.shape[1]:c] = right[:, ::-1]
    return Image.fromarray(a, 'RGBA')


def main():
    im = Image.open(os.path.join(SRC, 'scene', 'vitrin.webp')).convert('RGB')
    ped = pedestal(im)
    scene = im.convert('RGBA')
    for cx, by, s in NEW:
        p = ped.resize((round(ped.width * s), round(ped.height * s)), Image.LANCZOS)
        # tezgaha düşen yumuşak gölge
        sh = Image.new('L', scene.size, 0)
        ImageDraw.Draw(sh).ellipse([cx - p.width * .52, by - p.height * .32, cx + p.width * .55, by + p.height * .12], fill=110)
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        scene.paste(Image.new('RGBA', scene.size, (90, 60, 40, 255)), (0, 0), sh)
        scene.alpha_composite(p, (round(cx - p.width / 2), by - p.height))
    out = scene.convert('RGB').crop((0, Y0, im.width, Y1)).resize((W, H), Image.LANCZOS)
    out.save(os.path.join(SRC, 'hero-vitrin.png'))
    print('sahne hazır')


if __name__ == '__main__':
    main()
