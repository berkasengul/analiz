# Ürün fotoğraflarından 3D vitrin verisi üretir.
# Her ürün için: kesilmiş ön doku (RGBA webp), arka doku (webp), derinlik haritası (gri png) ve
# site/js/model3d.js içinde ölçü/tip bilgisi. Tenekeler (500 g, 250 g) silindir olarak ayrıca çizilir.
import json, re, os, math
import numpy as np
from PIL import Image, ImageFilter, ImageOps
from scipy import ndimage as nd

SRC = 'site/img/urun/'; OUT = 'site/img/3d/'
os.makedirs(OUT, exist_ok=True)
txt = open('site/js/urunler.js').read()
URUN = json.loads(txt[txt.index('['):txt.rindex(']') + 1])

TIN = {'turk-kahvesi-500g': 1.0, 'turk-kahvesi-250g': 0.74}
BOX = ['guatemala-kafeinsiz', 'ozel-seri', 'macerasi', '12x6g', '120x6g', '5x100g', 'turk-kahvesi-seti',
       'fincan-seti', 'kupasi', 'metal-kutu']
def kind(i):
    if i in TIN: return 'tin'
    if any(k in i for k in BOX): return 'box'
    if i.startswith('1871') or any(k in i for k in ['magnet', 'metal-levha', 'tepsi', 'izleri', 'three-cities', 'uc-sehir']): return 'flat'
    if 'cezve' in i or 'canta' in i: return 'relief'
    return 'bag'

def mask_of(rgb):
    a = rgb.astype(np.int16)
    mn = a.min(2); mx = a.max(2)
    bgish = (mn > 232) & (mx - mn < 14)

    lab, _ = nd.label(bgish)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    m = ~bg
    m = nd.binary_opening(m, iterations=2)
    m = nd.binary_fill_holes(m)
    # alttaki ince gölge çıkıntılarını (zemin gölgesi) kırp: yalnızca açık gri ve ince bölgeler
    thin = m & ~nd.binary_opening(m, iterations=7)
    light = (mn > 175) & (mx - mn < 22)
    ys = np.arange(m.shape[0])[:, None] > m.shape[0] * 0.6
    m = m & ~(thin & light & ys)
    m = nd.binary_opening(m, iterations=1)
    lab, n = nd.label(m)
    if n > 1:
        sizes = nd.sum(m, lab, range(1, n + 1))
        keep = [i + 1 for i, s in enumerate(sizes) if s > 0.012 * m.size]
        m = np.isin(lab, keep)
    return m

def depth_of(m, k):
    dt = nd.distance_transform_edt(m)
    if k == 'bag':
        r = 0.42 * max(1, dt.max())
        d = np.sqrt(np.clip(dt / r, 0, 1))                      # yastık: kenarda dik, ortada yumuşak
        d = 0.15 + 0.85 * d
    elif k == 'relief':
        r = 0.5 * max(1, dt.max()); d = np.sqrt(np.clip(dt / r, 0, 1))
    else:                                                     # kutu / düz: pahlı levha
        r = 6.0 if k == 'box' else 3.0
        d = np.sqrt(np.clip(dt / r, 0, 1))
    d = ndimage_smooth(d * m, 2.0 if k in ('box', 'flat') else 3.0) * m
    return d

def ndimage_smooth(a, s): return nd.gaussian_filter(a, s)

meta = {}
for u in URUN:
    i = u['id']; k = kind(i)
    if k == 'tin':
        meta[i] = {'k': 'tin', 's': TIN[i]}; continue
    im = Image.open(SRC + i + '.webp').convert('RGB')
    rgb = np.asarray(im)
    m = mask_of(rgb)
    ys, xs = np.where(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    pad = 6
    y0, x0 = max(0, y0 - pad), max(0, x0 - pad); y1, x1 = min(rgb.shape[0], y1 + pad), min(rgb.shape[1], x1 + pad)
    rgb = rgb[y0:y1, x0:x1]; m = m[y0:y1, x0:x1]
    # kenar yumuşatma
    alpha = nd.gaussian_filter(m.astype(float), 0.8)
    alpha = np.clip((alpha - 0.5) * 2.2 + 0.5, 0, 1)
    # kenara yakın beyaz saçağı koyulaştır (arka planın sızmasını engelle)
    inner = nd.binary_erosion(m, iterations=3)
    rim = m & ~inner
    rgbf = rgb.astype(float)
    if rim.any():
        blur = np.dstack([nd.uniform_filter(rgb[..., c].astype(float), 9) for c in range(3)])
        bright = rgbf.min(2) > 225
        sel = rim & bright
        rgbf[sel] = blur[sel] * 0.92
    front = np.dstack([np.clip(rgbf, 0, 255), alpha * 255]).astype(np.uint8)
    fi = Image.fromarray(front, 'RGBA')
    # arka yüz: aynalanmış, yumuşatılmış, biraz koyu
    back = Image.fromarray(np.clip(rgbf, 0, 255).astype(np.uint8)).transpose(Image.FLIP_LEFT_RIGHT)
    back = back.filter(ImageFilter.GaussianBlur(max(4, back.width // 60)))
    back = Image.fromarray((np.asarray(back).astype(float) * 0.86).astype(np.uint8))
    back.putalpha(Image.fromarray((alpha * 255).astype(np.uint8)).transpose(Image.FLIP_LEFT_RIGHT))
    d = depth_of(m, k)
    dmax = d.max() or 1
    di = Image.fromarray((d / dmax * 255).astype(np.uint8))
    # boyutlar: en uzun kenar 1024
    sc = min(1.0, 1024 / max(fi.size))
    sz = (max(2, round(fi.width * sc)), max(2, round(fi.height * sc)))
    fi = fi.resize(sz, Image.LANCZOS); back = back.resize(sz, Image.LANCZOS)
    dsz = (max(2, round(sz[0] / 4)), max(2, round(sz[1] / 4)))
    di = di.resize(dsz, Image.LANCZOS)
    fi.save(OUT + i + '.webp', quality=86, method=6)
    back.save(OUT + i + '-b.webp', quality=70, method=6)
    di.save(OUT + i + '-d.png', optimize=True)
    # kalınlık (genişliğe oranla)
    T = {'bag': 0.20, 'box': 0.16, 'flat': 0.035, 'relief': 0.16}[k]
    meta[i] = {'k': k, 'w': sz[0], 'h': sz[1], 't': T}
open('site/js/model3d.js', 'w').write('// Üretim: kaynak/model3d.py — 3D vitrin ölçüleri\nwindow.ME_3D = ' + json.dumps(meta, separators=(',', ':')) + ';\n')
from collections import Counter
print(Counter(v['k'] for v in meta.values()))
