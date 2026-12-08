# 3D teneke dokuları (500 g ve 250 g): sitedeki 1200 px ürün fotoğrafının silindir açılımı.
# Fotoğraf hafif yukarıdan çekildiği için her sütun, o açıdaki elips eğrisi boyunca örneklenir
# (yazılar düz çıkar). Ön etiket ±78°, arka yüze aynı etiket, aradaki yan şeritler altın zemin.
import math
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter1d, map_coordinates

TIN = {
    # cx, R: gövde merkezi ve yarıçapı (px); yan çizgide gövdenin üst/alt satırı; ön/yan farkı (elips yarı ekseni) üstte/altta
    '500': dict(src='kaynak/ham2/turk-kahvesi-500g/00.jpg', cx=595.5, R=220.5, top=327, bot=1052, e0=21, e1=64),
    '250': dict(src='kaynak/ham2/turk-kahvesi-250g/00.jpg', cx=595.0, R=307.0, top=382, bot=1046, e0=40, e1=63),
}
W, H = 2048, 1024
PH = math.radians(78)

for name, p in TIN.items():
    A = np.asarray(Image.open(p['src']).convert('RGB')).astype(float)
    t = np.linspace(0, 1, H)
    yside = p['top'] + (p['bot'] - p['top']) * t
    e = p['e0'] + (p['e1'] - p['e0']) * t

    def sample(th):                      # th: fotoğraf açısı (0 = ön), dizi H uzunluğunda sütun döner
        x = np.full(H, p['cx'] + p['R'] * 0.985 * math.sin(th))
        y = yside + e * math.cos(th)
        col = np.stack([map_coordinates(A[..., c], [y, x], order=1, mode='nearest') for c in range(3)], 1)
        k = 1 / max(0.6, math.cos(th) ** 0.3)            # kenar kararmasını telafi
        return np.clip(col * k, 0, 255)

    # altın zemin profili: etiket dışındaki yan bölgelerin medyanı
    side = [sample(math.radians(d)) for d in list(range(-74, -60, 2)) + list(range(62, 76, 2))]
    gold = gaussian_filter1d(np.median(np.stack(side), 0), 25, axis=0)

    tex = np.zeros((H, W, 3))
    for i in range(W):
        th = (i / W) * 2 * math.pi - math.pi             # -pi..pi, 0 = ön
        if abs(th) <= math.pi / 2:
            ph = th
        else:
            ph = th - math.pi if th > 0 else th + math.pi  # arka yüz: aynı etiket
        a = abs(ph)
        if a <= PH:
            col = sample(ph)
            m = np.clip((a - (PH - math.radians(10))) / math.radians(10), 0, 1)  # kenarda altına karış
            col = col * (1 - m) + gold * m
        else:
            col = gold
        tex[:, i] = col
    img = Image.fromarray(np.clip(tex, 0, 255).astype(np.uint8))
    img = img.filter(ImageFilter.UnsharpMask(2, 60, 2))
    img.save(f'site/img/sahne/teneke-doku-{name}.jpg', quality=90)
    print(name, 'ok')
