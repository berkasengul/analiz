"""
Ürüne özel sahne arka planları.

Her ürünün kendi fotoğrafları arasından paketin ortada durduğu, arkasında meyve
dokusu olan kareyi bulur (paket şablon eşleştirmeyle aranır), paketi fotoğraftan
siler (çevresindeki doku içe doğru yansıtılıp yumuşatılır) ve iki dosya yazar:

  img/p/<ürün>/bg.webp    3D paketin arkasına gelen net sahne
  img/p/<ürün>/bgb.webp   sayfanın geri kalanına yayılan çok bulanık ortam rengi

Uygun fotoğrafı olmayan ürünlerde paketin kendi renklerinden ortam üretilir.
"""
import os

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
from skimage.feature import match_template


def _gray(im):
    return np.asarray(im.convert('L'), dtype=np.float32) / 255


def locate(photo, cut):
    """Paketin fotoğraftaki yeri: (benzerlik, (x0, y0, x1, y1) oransal)."""
    W = 160
    ph = photo.convert('RGB').resize((W, int(W * photo.height / photo.width)))
    P = _gray(ph)
    c = cut.crop(cut.getbbox())
    rgb = Image.new('RGB', c.size, (128, 128, 128)); rgb.paste(c, (0, 0), c)
    best = (-1.0, None)
    for frac in np.linspace(0.25, 0.85, 13):
        th = int(P.shape[0] * frac); tw = max(4, int(th * c.width / c.height))
        if tw >= P.shape[1] or th >= P.shape[0]:
            continue
        r = match_template(P, _gray(rgb.resize((tw, th))))
        i = np.unravel_index(np.argmax(r), r.shape)
        if r[i] > best[0]:
            best = (float(r[i]), (i[1] / P.shape[1], i[0] / P.shape[0], (i[1] + tw) / P.shape[1], (i[0] + th) / P.shape[0]))
    return best


def scene_score(photo, box):
    """Paket dışında kalan alanın renk zenginliği (yazılı düz zeminleri eler)."""
    sm = np.asarray(photo.convert('RGB').resize((24, 24), Image.BOX), dtype=np.float32) / 255
    m = np.ones((24, 24), bool)
    x0, y0, x1, y1 = box
    m[int(y0 * 24):int(np.ceil(y1 * 24)), int(x0 * 24):int(np.ceil(x1 * 24))] = False
    if m.sum() < 20:
        return 0.0, 0.0
    px = sm[m]
    hsv = np.asarray(photo.convert('RGB').resize((24, 24), Image.BOX).convert('HSV'), dtype=np.float32)[..., 1] / 255
    # yazı sayfaları büyük düz alanlardan oluşur; meyve sahnesi her yerde dokuludur
    g = np.asarray(photo.convert('L').resize((96, 96), Image.BOX), dtype=np.float32) / 255
    gm = np.hypot(nd.sobel(g, 0), nd.sobel(g, 1))
    mb = np.ones((96, 96), bool)
    mb[int(y0 * 96):int(y1 * 96) + 1, int(x0 * 96):int(x1 * 96) + 1] = False
    return float((gm[mb] > 0.08).mean()), float(hsv[m].mean())


def pick(it, d):
    cut = Image.open(os.path.join(d, 'cut.webp')).convert('RGBA')
    best = None
    for k in range(1, it['n']):
        if k == it.get('ni', -1):
            continue
        ph = Image.open(os.path.join(d, f'{k}.webp'))
        ncc, box = locate(ph, cut)
        if ncc < 0.62:
            continue
        var, sat = scene_score(ph, box)
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        central = max(0.0, 1 - abs(cx - .5) * 3 - abs(cy - .5) * 2)
        s = ncc * var ** 1.5 * (0.4 + sat) * (0.3 + central)
        if best is None or s > best[0]:
            best = (s, k, box)
    return best


def erase(photo, box):
    """Paketi siler: elips içindeki her nokta, aynı açıdaki dış halkadan doku alır."""
    im = photo.convert('RGB')
    a = np.asarray(im, dtype=np.float32)
    H, W = a.shape[:2]
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2 * W, (y0 + y1) / 2 * H
    ax, ay = (x1 - x0) / 2 * W * 1.6, (y1 - y0) / 2 * H * 1.5
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = (xx - cx) / ax, (yy - cy) / ay
    r = np.hypot(dx, dy) + 1e-6
    inside = r < 1
    rs = np.where(inside, 1.0 + (1.0 - r) * 0.45, r)          # dışarıya yansıt
    sx = cx + dx / r * rs * ax
    sy = cy + dy / r * rs * ay
    out = np.empty_like(a)
    for ch in range(3):
        out[..., ch] = nd.map_coordinates(a[..., ch], [np.clip(sy, 0, H - 1), np.clip(sx, 0, W - 1)], order=1, mode='reflect')
    # içeriyi yumuşat, sınırı erit
    soft = np.stack([nd.gaussian_filter(out[..., ch], W / 60) for ch in range(3)], -1)
    w = np.clip((1.12 - r) / 0.2, 0, 1)[..., None]
    w = w * w * (3 - 2 * w)
    res = a * (1 - w) + soft * w
    return Image.fromarray(np.clip(res, 0, 255).astype(np.uint8))


def ambient_from_cut(cut, color):
    """Uygun fotoğraf yoksa: paketin renklerinden yumuşak ışıklı bir sahne."""
    S = 1200
    base = Image.new('RGB', (S, S), color)
    big = cut.copy(); big = big.resize((int(S * 1.5 * cut.width / cut.height), int(S * 1.5)), Image.LANCZOS)
    layer = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    layer.alpha_composite(big, (int((S - big.width) / 2), int((S - big.height) / 2)))
    base.paste(layer, (0, 0), layer)
    base = base.filter(ImageFilter.GaussianBlur(S / 14))
    # ortası açık, kenarları derin
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    r = np.hypot(xx - .5, yy - .48)
    a = np.asarray(base, dtype=np.float32)
    a = a * (1.12 - r * 0.9)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def theme_color(im):
    """Sahnenin koyu, doygun ana rengi (yazı zemini ve vurgu için)."""
    a = np.asarray(im.convert('RGB').resize((32, 32), Image.BOX), dtype=np.float32) / 255
    import colorsys
    px = a.reshape(-1, 3)
    hsv = np.array([colorsys.rgb_to_hsv(*p) for p in px])
    w = hsv[:, 1] * (0.3 + hsv[:, 2])
    # baskın tonu ağırlıklı ortalama ile bul (dairesel)
    ang = hsv[:, 0] * 2 * np.pi
    h = (np.arctan2((np.sin(ang) * w).sum(), (np.cos(ang) * w).sum()) / (2 * np.pi)) % 1
    s = float(np.clip((hsv[:, 1] * w).sum() / max(w.sum(), 1e-6), 0.25, 0.85))
    dark = colorsys.hsv_to_rgb(h, min(0.9, s * 1.05), 0.2)
    light = colorsys.hsv_to_rgb(h, s * 0.55, 0.97)
    hx = lambda c: '#%02x%02x%02x' % tuple(int(v * 255) for v in c)
    return hx(dark), hx(light)


def make(it, d, force=False):
    bg, bgb = os.path.join(d, 'bg.webp'), os.path.join(d, 'bgb.webp')
    has3d = it['k'] in ('pouch', 'kova', 'stick')
    if force or not (os.path.exists(bg) and os.path.exists(bgb)):
        src = None
        if has3d:
            p = pick(it, d)
            if p:
                src = erase(Image.open(os.path.join(d, f'{p[1]}.webp')), p[2])
            else:
                src = ambient_from_cut(Image.open(os.path.join(d, 'cut.webp')).convert('RGBA'), it.get('col_hex') or '#888888')
        else:
            src = Image.open(os.path.join(d, '0.webp')).convert('RGB')
        s = src.copy(); s.thumbnail((1400, 1400), Image.LANCZOS)
        s.save(bg, 'WEBP', quality=80, method=6)
        s.thumbnail((640, 640), Image.LANCZOS)
        s.save(os.path.join(d, 'bg-s.webp'), 'WEBP', quality=74, method=6)   # kart arka planı
        b = src.resize((48, int(48 * src.height / src.width)), Image.BOX).filter(ImageFilter.GaussianBlur(4))
        b.save(bgb, 'WEBP', quality=90)
    it['bgc'], it['bgl'] = theme_color(Image.open(bg))
    return it


def make_all(items, root, force=False):
    """Tüm ürünler. Setler, aynı meyveden bir ürünün sahnesini ödünç alır."""
    import shutil
    for it in items:
        if it['k'] != 'set':
            make(it, os.path.join(root, 'img', 'p', it['id']), force)
    donors = [i for i in items if i['k'] in ('pouch', 'kova')]
    for it in items:
        if it['k'] != 'set':
            continue
        d = os.path.join(root, 'img', 'p', it['id'])
        fr = it.get('fruit') or ''
        same = [x for x in donors if fr and x.get('fruit') == fr and x.get('b') == it.get('b')] or \
               [x for x in donors if fr and x.get('fruit') == fr] or \
               [x for x in donors if x.get('b') == it.get('b')] or donors
        dn = same[0]
        for f in ('bg.webp', 'bg-s.webp', 'bgb.webp'):
            shutil.copyfile(os.path.join(root, 'img', 'p', dn['id'], f), os.path.join(d, f))
        it['bgc'], it['bgl'] = dn['bgc'], dn['bgl']
    return items
