#!/usr/bin/env python3
"""
Antebella'ya özel ön hazırlık: antepsanshop.com ürün görsellerinden 3D model ve galeri dosyalarını çıkarır.

Ürünler beyaz stüdyo zeminde çekilmiş. Görsellerin üstüne iki rozet basılmış: kapağın üstünde yeşil
"Aflatoksin analizleri yapılmıştır" etiketi (kavanozdan ayrı durur, en büyük parça seçilince düşer) ve
kapağın sağına taşan yıldız rozet (%70 fıstık, %50 kaju…). Yıldız kavanoza değdiği için kesimde kalır;
kavanoz eksenine göre simetrik olduğundan, yıldızın taştığı satırlarda sağ yarı sol yarının aynasıyla
değiştirilir (kapak ve boyun bölgesi; etiket bandına dokunulmaz).

Girdi:  tools/.cache/src/raw/<antepsanshop ürün adresi>__<sıra>.<uzantı>   (sitedeki görsel sırası)
Çıktı:  tools/.cache/src/img/<ürün id>.png  /  <id>-b.png  /  <id>-g<n>.jpg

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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marka import PREP  # noqa: E402


def raw(slug, k):
    f = glob.glob(os.path.join(RAW, f'{slug}__{k}.*'))
    if not f:
        raise FileNotFoundError(f'{slug}__{k}')
    im = Image.open(f[0]).convert('RGB')
    im.thumbnail((1600, 1600), Image.LANCZOS)
    return im


def largest(cut):
    a = np.asarray(cut).copy()
    m = a[..., 3] > 100
    lab, n = nd.label(m)
    if n > 1:
        k = 1 + int(np.argmax(nd.sum(m, lab, range(1, n + 1))))
        keep = nd.binary_dilation(lab == k, iterations=3)
        a[..., 3][~keep] = 0
    # rembg açık renkli etiket alanlarını bazen zemin sanıyor: silüetin içindeki delikleri geri doldur
    # kavanoz her satırda dışbükey: satırın ilk ve son dolu pikseli arası tamamen ürün
    m = a[..., 3] > 128
    for y in np.where(m.any(1))[0]:
        r = np.where(m[y])[0]
        a[y, r[0]:r[-1] + 1, 3] = 255
    return Image.fromarray(a, 'RGBA')


def unstar(cut):
    """Kapağa taşan yıldız rozeti: taşan satırlarda sağ yarıyı sol yarının aynası yap."""
    a = np.asarray(cut).copy()
    al = a[..., 3] > 128
    H, W = al.shape
    L = np.full(H, -1); R = np.full(H, -1)
    for y in range(H):
        r = np.where(al[y])[0]
        if len(r):
            L[y], R[y] = r[0], r[-1]
    body = [y for y in range(int(H * .55), int(H * .9)) if L[y] >= 0]
    ax = np.median([(L[y] + R[y]) / 2 for y in body])
    bad = np.zeros(H, bool)
    for y in range(H):
        if L[y] < 0:
            continue
        if L[y] > ax:                       # yalnızca sağda piksel var: kapağın üstündeki yıldız
            a[y, :, 3] = 0
            continue
        bad[y] = (R[y] - ax) > (ax - L[y]) + 4
    ys = np.where(bad)[0]
    ys = ys[ys < H * .5]
    if len(ys):
        y0, y1 = max(0, ys.min() - 10), min(H, ys.max() + 14)
        c = int(round(ax))
        w = min(c, W - c - 1)
        left = a[y0:y1, c - w:c + 1]
        a[y0:y1, c:c + w + 1] = left[:, ::-1]
        a[y0:y1, c + w + 1:, 3] = 0
    return Image.fromarray(a, 'RGBA')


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
                src = raw(slug, k)
                cut = src.copy(); cut.putalpha(remove(src, session=sess).getchannel('A'))   # renk özgün fotoğraftan
                cut = unstar(largest(cut))
                cut.crop(cut.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox()).save(dst)
        for n, k in enumerate(gal):
            im = raw(slug, k)
            im.thumbnail((1400, 1400), Image.LANCZOS)
            im.save(os.path.join(OUT, f'{pid}-g{n}.jpg'), quality=90)
        print('.', end='', flush=True)
    print('\nhazır:', len(PREP), 'ürün →', OUT)
    if '--sheet' in sys.argv:
        ids = [p for p in PREP] + [p + '-b' for p, v in PREP.items() if v[2] is not None]
        cols = 10
        S = Image.new('RGB', (cols * 200, ((len(ids) + cols - 1) // cols) * 260), (120, 60, 160))
        for i, pid in enumerate(ids):
            c = Image.open(os.path.join(OUT, f'{pid}.png')); c.thumbnail((190, 250))
            S.paste(c, ((i % cols) * 200 + 5, (i // cols) * 260 + 5), c)
        S.save(sys.argv[-1])


if __name__ == '__main__':
    main()
