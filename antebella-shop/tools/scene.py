#!/usr/bin/env python3
"""
Antebella anasayfa sahnesi: şablonun yeşil zeminli kütük kaide sahnesi (Freshbak için üretilmişti),
öndeki çilek / ahududu / yaban mersini süsleri silinip yerine Antebella görselinden kesilen
Antep fıstıkları konur. Kaideler ve PODIUM koordinatları aynı kalır.

Girdi:  tools/.cache/src/freshbak-stage.png        şablon sahnesi (1672×941)
        tools/.cache/src/scene/pistachios.jpg      antepsanshop.com 'Antep Fıstık Ezmesi 320 g' infografiği (fıstıklar)
Çıktı:  tools/.cache/src/hero-photo.png
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from scipy import ndimage as nd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', '.cache', 'src')

# silinecek meyve kümeleri (x0, y0, x1, y1), sahne px; kaidelere değmeyecek şekilde ölçüldü
FRUIT = [(80, 828, 290, 928), (392, 836, 604, 941), (1136, 852, 1292, 941), (1388, 860, 1482, 934), (1502, 812, 1648, 912)]
BARK_X = (380, 610)   # kabuğa değen tek kutu (ikinci) bu x aralığında
BARK_Y = 858   # bu satırın üstündeki kahverengi pikseller kaide kabuğudur
# fıstıklar pistachios.jpg'nin sol üst bölgesinde (rembg ile tek tek kesilir; kenara değenler alınmaz)
P_REGION = (0, 0, 680, 920)
# yerleşim: (fıstık sırası, orta x, taban y, genişlik px, dönüş°)
PLACE = [(0, 140, 902, 64, 10), (2, 208, 897, 56, -20), (4, 255, 926, 52, 35),
         (1, 470, 934, 70, -8), (3, 535, 922, 60, 25), (5, 590, 940, 54, -30),
         (6, 1180, 930, 64, 15), (7, 1242, 938, 56, -12),
         (2, 1436, 918, 62, 160), (4, 1540, 896, 54, -25), (0, 1602, 884, 60, 200)]


def inpaint(img, mask, iters=400):
    """Maskeyi kenarlarından içeri doğru yayılan bulanıklıkla doldurur (zemin yumuşak olduğu için yeterli)."""
    a = img.astype(np.float32)
    m = mask.astype(bool)
    known = ~m
    out = a.copy()
    out[m] = 0
    w = known.astype(np.float32)
    for s in (24, 12, 6, 3):
        for _ in range(iters // 4):
            num = nd.gaussian_filter(out * w[..., None], (s, s, 0))
            den = nd.gaussian_filter(w, s)[..., None] + 1e-6
            fill = num / den
            out[m] = fill[m]
            w = np.maximum(w, (den[..., 0] > .05).astype(np.float32) * .999)
            w[known] = 1
    return out


def floor_grain(out, mask, ref, floor):
    """Doldurulan alana zeminin ince dokusu kadar gürültü ekler (temiz zeminden ölçülen genlikle)."""
    hp = ref - nd.gaussian_filter(ref, (2, 2, 0))
    sd = hp[floor & ~mask].std(0)
    rng = np.random.default_rng(7)
    nz = nd.gaussian_filter(rng.standard_normal(out.shape[:2]), .7)
    nz /= nz.std()
    out[mask] += (nz[..., None] * sd[None, None] * .9)[mask]
    return out


def cut_pistachios(src):
    from rembg import new_session, remove
    c = remove(src.crop(P_REGION), session=new_session('isnet-general-use'))
    al = np.asarray(c)[..., 3]
    m = al > 128
    lab, n = nd.label(m)
    out = []
    W, H = c.size
    for i, sl in enumerate(nd.find_objects(lab)):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if (lab[sl] == i + 1).sum() < 3000 or x0 == 0 or y0 == 0 or x1 >= W - 1 or y1 >= H - 1:
            continue
        a = al.copy(); a[lab != i + 1] = 0
        p = src.crop(P_REGION).copy(); p.putalpha(Image.fromarray(a))
        out.append(p.crop((x0, y0, x1, y1)))
    return out


def shade(rgba, k=.78, tint=(0.96, 1.0, 0.9)):
    """Sahnenin ışığına uydur: biraz karart, yeşile çek."""
    a = np.asarray(rgba).astype(np.float32)
    a[..., :3] *= k * np.array(tint)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def shadow(scene, cx, by, w, strength=.55):
    h = max(6, w * .28)
    sh = Image.new('L', scene.size, 0)
    from PIL import ImageDraw
    ImageDraw.Draw(sh).ellipse([cx - w * .55, by - h * .55, cx + w * .62, by + h * .35], fill=int(255 * strength))
    sh = sh.filter(ImageFilter.GaussianBlur(w * .12))
    dark = Image.new('RGB', scene.size, (8, 20, 8))
    scene.paste(dark, (0, 0), sh)


def main():
    base = Image.open(os.path.join(SRC, 'freshbak-stage.png')).convert('RGB')
    a = np.asarray(base).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    floor = (g >= r) & (g >= b) & (g < 112) & ((g - r) < 60)
    # kutunun tamamı doldurulur (meyve, sapı ve gölgesi birlikte gider); yalnızca kaidenin kabuğu korunur
    bark = (r > g + 4) & (np.arange(a.shape[0])[:, None] < BARK_Y)
    bark[:, :BARK_X[0]] = False; bark[:, BARK_X[1]:] = False
    mask = np.zeros(floor.shape, bool)
    for x0, y0, x1, y1 in FRUIT:
        mask[y0:y1, x0:x1] = True
    mask &= ~nd.binary_dilation(bark, iterations=2)
    Y0 = min(f[1] for f in FRUIT) - 60          # yalnızca alt şerit işlenir
    ref = a.astype(np.float32)
    out = ref.copy()
    st = inpaint(ref[Y0:], mask[Y0:], 160)
    out[Y0:] = floor_grain(st, mask[Y0:], ref[Y0:], floor[Y0:])
    scene = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    cuts = cut_pistachios(Image.open(os.path.join(SRC, 'scene', 'pistachios.jpg')).convert('RGB'))
    for k, cx, by, w, rot in sorted(PLACE, key=lambda p: p[2]):
        n = cuts[k % len(cuts)].rotate(rot, expand=True, resample=Image.BICUBIC)
        n = n.crop(n.getbbox())
        n = n.resize((round(w * .82), max(4, round(n.height * w * .82 / n.width))), Image.LANCZOS)
        n = shade(n, .74, (0.96, 1.0, 0.9))
        shadow(scene, cx + n.width * .06, by - 3, n.width * .9)
        scene.paste(n, (round(cx - n.width / 2), by - n.height), n)
    scene = ImageEnhance.Contrast(scene).enhance(1.0)
    scene.save(os.path.join(SRC, 'hero-photo.png'))
    if '--preview' in sys.argv:
        scene.crop((0, 760, 1672, 941)).save(sys.argv[-1])
    print('sahne hazır')


if __name__ == '__main__':
    main()
