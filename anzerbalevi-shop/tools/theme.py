"""
Renk teması: tools/site.base.css (Freshbak yeşili) → css/site.css.

marka.RECOLOR = dict(hue=…, sat=1.0, light_hue=None, light_sat=None, band=(60, 170))
  CSS'teki tonu 'band' aralığında (yeşiller) olan her renk, açıklığı korunarak hedef tona döndürülür.
  Çok açık renkler (zemin, kart) light_hue verilirse o tona döner (ör. krem için 32).
marka.OVERRIDES = {'#eskirenk': '#yenirenk'}: base CSS'teki tek tek renkler (rgba içindekiler dahil); RECOLOR'un yerine geçer.
İkisi de boşsa CSS olduğu gibi kopyalanır.
"""
import colorsys
import os
import re

HEX = re.compile(r'#([0-9a-fA-F]{6})\b')
RGB = re.compile(r'rgba?\(\s*(\d{1,3}),\s*(\d{1,3}),\s*(\d{1,3})')


def _shift(rgb, R):
    r, g, b = (v / 255 for v in rgb)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    lo, hi = R.get('band', (60, 170))
    if s < 0.06 or not (lo <= h * 360 <= hi):
        return rgb
    if l > 0.82 and R.get('light_hue') is not None:
        nh = R['light_hue'] / 360
        s = min(1, s * R.get('light_sat', 1.0))
    else:
        nh = R['hue'] / 360
        s = min(1, s * R.get('sat', 1.0))
    l = min(1, max(0, l * R.get('light', 1.0)))
    return tuple(round(v * 255) for v in colorsys.hls_to_rgb(nh, l, s))


def recolor(css, R=None, overrides=None):
    ov = {k.lower(): v.lower() for k, v in (overrides or {}).items()}
    ovrgb = {tuple(int(k[i:i + 2], 16) for i in (1, 3, 5)): tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in ov.items()}

    def conv(rgb):
        return _shift(rgb, R) if R else rgb

    def hx(m):
        h = m.group(1).lower()
        if '#' + h in ov:
            return ov['#' + h]
        rgb = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
        return '#%02x%02x%02x' % conv(rgb)

    def rg(m):
        rgb = tuple(int(x) for x in m.groups())
        if rgb in ovrgb:
            n = ovrgb[rgb]
        else:
            n = conv(rgb)
        pre = m.group(0)[:m.group(0).index('(') + 1]
        return f'{pre}{n[0]}, {n[1]}, {n[2]}'

    if not R and not ov:
        return css
    return RGB.sub(rg, HEX.sub(hx, css))


def write(root, M):
    src = open(os.path.join(root, 'tools', 'site.base.css'), encoding='utf-8').read()
    css = recolor(src, getattr(M, 'RECOLOR', None), getattr(M, 'OVERRIDES', None))
    extra = getattr(M, 'EXTRA_CSS', '')
    if extra:
        css += '\n/* ---------- marka katmanı (marka.EXTRA_CSS) ---------- */\n' + extra.strip() + '\n'
    os.makedirs(os.path.join(root, 'css'), exist_ok=True)
    open(os.path.join(root, 'css', 'site.css'), 'w', encoding='utf-8').write(css)
