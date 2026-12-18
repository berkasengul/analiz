"""Frovia poşet arka yüzü. frovia.com.tr'de arka yüz fotoğrafı yok; bu yüzden ön yüzün
üst şeridi (kullanım ikonları) ve yeşil zemini korunur, ortaya yalnızca doğrulanmış bilgilerle bir etiket
çizilir (ürün sayfası ve ön yüzdeki ibareler). Barkod ya da uydurma değer yok."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda w, s: ImageFont.truetype(os.path.join(HERE, 'fonts', f'general-sans-{w}.ttf'), s)
CREAM = (246, 242, 230)
INK = (16, 58, 44)
GOLD = (196, 160, 92)
ADDR = 'Karacaahmet Mah. Matbaacılar Sitesi F Blok No:2, Şehitkamil / Gaziantep'


def green_ground(front):
    """Ön yüzdeki her şeyi (meyve, bant, rozet, yazı) silip poşetin yeşil zeminini bırakır."""
    a = np.asarray(front.convert('RGB')).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = a @ np.array([.299, .587, .114], np.float32)
    keep = (g > r + 18) & (lum < 105) & (np.abs(g - b) < 45)
    keep = ndi.binary_erosion(keep, iterations=3)
    out = a.copy()
    for sig in (60, 25):
        w = keep.astype(np.float32)
        num = np.stack([ndi.gaussian_filter(a[..., c] * w, sig) for c in range(3)], -1)
        den = ndi.gaussian_filter(w, sig)[..., None]
        fill = num / np.maximum(den, 1e-4)
        out = np.where(keep[..., None], a, fill)
    # hafif gren: düz dolgu plastik gibi durmasın
    rnd = np.random.default_rng(3).normal(0, 1.6, out.shape[:2])[..., None]
    return np.clip(out + rnd, 0, 255)


def wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def make_back(front, logo, it):
    """front: düz (opak) ön yüz dokusu; logo: frovia logosu RGBA; it: ürün sözlüğü."""
    W, H = front.size
    g = green_ground(front)
    fa = np.asarray(front.convert('RGB')).astype(np.float32)
    top = int(H * .165)   # kullanım ikonları şeridi ön yüzle aynı kalır
    blend = np.clip((np.arange(H) - top) / (H * .02), 0, 1)[:, None, None]
    a = fa * (1 - blend) + g * blend
    im = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    s = W / 1000
    x0, x1 = int(W * .075), int(W * .925)
    y0, y1 = int(H * .215), int(H * .955)
    d.rounded_rectangle((x0, y0, x1, y1), radius=int(26 * s), fill=CREAM + (255,))
    px, pw = x0 + int(40 * s), (x1 - x0) - int(80 * s)
    y = y0 + int(34 * s)
    # başlık
    ft = F(700, int(44 * s))
    for ln in wrap(d, it['back_title'], ft, pw):
        d.text((px, y), ln, font=ft, fill=INK); y += int(52 * s)
    d.text((px, y), it['back_en'], font=F(400, int(28 * s)), fill=INK + (190,)); y += int(48 * s)
    d.line((px, y, px + pw, y), fill=GOLD, width=max(1, int(3 * s))); y += int(26 * s)
    fb, fr = F(600, int(27 * s)), F(400, int(27 * s))
    for k, v in it['back_rows']:
        kw = d.textlength(k + ' ', font=fb)
        lines = wrap(d, f'{k} {v}', fr, pw)
        for i, ln in enumerate(lines):
            if i == 0 and ln.startswith(k):
                d.text((px, y), k, font=fb, fill=INK); d.text((px + kw, y), ln[len(k):].strip(), font=fr, fill=INK)
            else:
                d.text((px, y), ln, font=fr, fill=INK)
            y += int(37 * s)
        y += int(12 * s)
    nut = it.get('nut')
    if nut:
        y += int(8 * s)
        rows = [('Enerji (kJ)', nut['kj'], nut['kcal30'].split(' kJ')[0]), ('Enerji (kcal)', nut['kcal'], nut['kcal30'].split('/ ')[1].replace(' kcal', '')),
                ('Yağ (g)', nut['yag'], nut['yag30']), ('Doymuş yağ (g)', nut['doymus'], nut['doymus30']), ('Karbonhidrat (g)', nut['karb'], nut['karb30']),
                ('Şeker (g)', nut['seker'], nut['seker30']), ('Lif (g)', nut['lif'], nut['lif30']), ('Protein (g)', nut['protein'], nut['protein30'])]
        rh = int(30 * s)
        c1, c2 = px + pw * .56, px + pw * .8
        th = F(600, int(21 * s))
        d.rectangle((px, y, px + pw, y + rh), fill=INK)
        d.text((px + int(14 * s), y + int(5 * s)), 'Besin değerleri', font=th, fill=CREAM)
        d.text((c1, y + int(5 * s)), '100 g', font=th, fill=CREAM)
        d.text((c2, y + int(5 * s)), '30 g', font=th, fill=CREAM)
        y += rh
        fv = F(400, int(21 * s))
        for i, (k, v, v30) in enumerate(rows):
            if i % 2: d.rectangle((px, y, px + pw, y + rh), fill=(232, 228, 214))
            d.text((px + int(14 * s), y + int(4 * s)), k, font=fv, fill=INK)
            d.text((c1, y + int(5 * s)), str(v), font=fv, fill=INK)
            d.text((c2, y + int(5 * s)), str(v30), font=fv, fill=INK)
            y += rh
        y += int(14 * s)
    # alt blok: logo + üretici
    lg = logo.copy(); lg.thumbnail((int(250 * s), int(130 * s)), Image.LANCZOS)
    by = y1 - int(36 * s) - lg.height
    im.alpha_composite(lg, (px, by))
    fs = F(400, int(21 * s))
    tx = px + lg.width + int(26 * s)
    lines = wrap(d, ADDR, fs, x1 - int(40 * s) - tx) + ['info@frovia.com.tr · frovia.com.tr', f"Net {it['net']} · Menşei: Türkiye"]
    ty = by + (lg.height - len(lines) * int(29 * s)) / 2
    for ln in lines:
        d.text((tx, ty), ln, font=fs, fill=INK); ty += int(29 * s)
    out = im.convert('RGB')
    out.putalpha(front.getchannel('A') if front.mode == 'RGBA' else Image.new('L', front.size, 255))
    return out
