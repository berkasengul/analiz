#!/usr/bin/env python3
"""
Fındıkcım anasayfa sahnesi: şablonun yeşil zeminli kütük kaide sahnesi (Freshbak için üretilmişti),
öndeki çilek / ahududu / yaban mersini süsleri silinip yerine Fındıkcım fotoğraflarından kesilen
kabuklu fındıklar ve fındık yaprakları konur. Kaideler ve PODIUM koordinatları aynı kalır.

Girdi:  tools/.cache/src/freshbak-stage.png        şablon sahnesi (1672×941)
        tools/.cache/src/scene/sack.png            findikcim.com.tr 'Kabuklu Dökme Fındık' fotoğrafı (fındıklar)
        tools/.cache/src/scene/leaves.png          findikcim.com.tr 'Çifte Kavrulmuş Fındık 20 g' fotoğrafı (yapraklar)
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
# kabuklu fındıklar sack.png'de (x0, y0, x1, y1)
NUTS = {'A': (40, 862, 136, 958), 'B': (500, 881, 604, 987), 'C': (890, 878, 986, 981), 'D': (360, 834, 453, 932),
        'E': (278, 810, 367, 919), 'F': (638, 824, 732, 933), 'G': (770, 832, 868, 941), 'H': (555, 815, 652, 917)}
# yerleşim: (fındık, orta x, taban y, yükseklik px, ayna)
PLACE = [('A', 140, 902, 50, False), ('G', 205, 896, 56, True), ('B', 250, 925, 44, False),
         ('C', 470, 934, 58, False), ('E', 532, 922, 66, True), ('F', 585, 940, 50, False),
         ('D', 1182, 930, 54, False), ('H', 1240, 938, 48, True),
         ('B', 1438, 918, 52, True), ('A', 1540, 895, 48, False), ('G', 1600, 882, 56, False)]
# yapraklar leaves.png'den (kırpma kutusu), sahnede (orta x, orta y, genişlik, dönüş°, dikey basıklık)
LEAVES = [((560, 0, 1254, 420), 455, 905, 170, 200, 0.42), ((0, 700, 260, 1254), 1262, 915, 120, 70, 0.40),
          ((560, 0, 1254, 420), 186, 900, 120, 160, 0.40)]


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


def cut_nut(sack, box):
    from rembg import new_session, remove
    global _S
    try:
        _S
    except NameError:
        _S = new_session('isnet-general-use')
    c = remove(sack.crop(box), session=_S)
    a = np.asarray(c)[..., 3] > 128
    lab, n = nd.label(a)
    if n > 1:
        k = 1 + int(np.argmax(nd.sum(a, lab, range(1, n + 1))))
        al = np.asarray(c)[..., 3].copy(); al[lab != k] = 0
        al[nd.binary_dilation(lab == k, iterations=2) & (al == 0)] = 0
        c.putalpha(Image.fromarray(al))
    return c.crop(c.getchannel('A').point(lambda v: 255 if v > 30 else 0).getbbox())


def cut_leaf(src, box):
    im = src.crop(box).convert('RGB')
    a = np.asarray(im).astype(np.int16)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (g > r - 8) & (g > b + 10)
    m = nd.binary_opening(m, iterations=2)
    lab, n = nd.label(m)
    k = 1 + int(np.argmax(nd.sum(m, lab, range(1, n + 1))))
    m = nd.binary_fill_holes(lab == k)
    al = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    out = im.copy(); out.putalpha(al)
    return out.crop(out.getbbox())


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

    sack = Image.open(os.path.join(SRC, 'scene', 'sack.png')).convert('RGB')
    lsrc = Image.open(os.path.join(SRC, 'scene', 'leaves.png')).convert('RGB')
    for box_, cx, cy, w, rot, sq in LEAVES:
        lf = cut_leaf(lsrc, box_).rotate(rot, expand=True, resample=Image.BICUBIC)
        lf = lf.crop(lf.getbbox())
        lf = lf.resize((w, max(8, round(lf.height * w / lf.width * sq))), Image.LANCZOS)
        lf = shade(lf, .86, (0.95, 1.0, 0.88))
        shadow(scene, cx, cy + lf.height * .3, w * .9, .35)
        scene.paste(lf, (round(cx - lf.width / 2), round(cy - lf.height / 2)), lf)
    cuts = {k: cut_nut(sack, v) for k, v in NUTS.items()}
    for k, cx, by, h, flip in sorted(PLACE, key=lambda p: p[2]):
        n = cuts[k]
        if flip:
            n = n.transpose(Image.FLIP_LEFT_RIGHT)
        n = n.resize((max(4, round(n.width * h / n.height)), h), Image.LANCZOS)
        n = shade(n)
        shadow(scene, cx + n.width * .08, by - 3, n.width)
        scene.paste(n, (round(cx - n.width / 2), by - h), n)
    scene = ImageEnhance.Contrast(scene).enhance(1.0)
    scene.save(os.path.join(SRC, 'hero-photo.png'))
    if '--preview' in sys.argv:
        scene.crop((0, 760, 1672, 941)).save(sys.argv[-1])
    print('sahne hazır')


if __name__ == '__main__':
    main()
