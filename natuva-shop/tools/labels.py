"""Natuva etiket dokuları — 3D şişe ve kavanozların etrafına sarılan etiketler.

Etiketler fotoğraftan kesilmez: fotoğraflardaki şişeler 3D için çok küçük (etiket ~100 px).
Bunun yerine markanın kendi etiket düzeni (krem zemin, renkli üst bant, aralıklı NATUVA yazısı,
dikey ürün adı, yuvarlak mühür) yüksek çözünürlükte yeniden çizilir.

Doku genişliği = şişenin tam çevresi. Ön yüzün ortası u=0.5'tedir; arka (u≈0 / u≈1) bileşen
listesi, besin tablosu ve barkod taşır.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

HERE = Path(__file__).resolve().parent
FD = HERE / 'fonts'
GS = HERE.parent / 'fonts'


def F(name, size, wght=None):
    p = {'marc': FD / 'Marcellus-Regular.ttf', 'script': FD / 'Allura-Regular.ttf',
         'serif': FD / 'CormorantGaramond[wght].ttf', 'serifi': FD / 'CormorantGaramond-Italic[wght].ttf',
         'jos': FD / 'JosefinSans[wght].ttf',
         'gs': GS / 'general-sans-500.woff2', 'gsb': GS / 'general-sans-600.woff2'}[name]
    f = ImageFont.truetype(str(p), size)
    if wght is not None:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f


CREAM = (244, 237, 224)
GOLD = (156, 133, 90)


def hexc(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


def spaced(d, xy, txt, font, fill, track=0.2, anchor='mm'):
    """Harf aralıklı yazı (NATUVA logosu gibi)."""
    ws = [d.textlength(ch, font=font) for ch in txt]
    tr = font.size * track
    total = sum(ws) + tr * (len(txt) - 1)
    x, y = xy
    if anchor[0] == 'm':
        x -= total / 2
    elif anchor[0] == 'r':
        x -= total
    for ch, w in zip(txt, ws):
        d.text((x, y), ch, font=font, fill=fill, anchor='l' + anchor[1])
        x += w + tr
    return total


def grape_art(size, ink, alpha=255, leaf=True, seed=3):
    """Çizgi üslubunda üzüm salkımı (özgün çizim): halka taneler + yaprak + sap."""
    S = size * 2
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = ink + (alpha,)
    lw = max(2, S // 110)
    rng = np.random.default_rng(seed)
    r = S * 0.062
    rows = [5, 6, 5, 5, 4, 3, 2, 1]
    cy = S * 0.36
    berries = []
    for i, n in enumerate(rows):
        for j in range(n):
            x = S * 0.5 + (j - (n - 1) / 2) * r * 1.78 + rng.uniform(-2, 2)
            y = cy + i * r * 1.52 + rng.uniform(-2, 2)
            berries.append((x, y))
    for x, y in berries[::-1]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=(0, 0, 0, 0), outline=col, width=lw)
        d.arc((x - r * .55, y - r * .62, x + r * .25, y + r * .2), 200, 290, fill=col, width=max(1, lw - 1))
    # sap
    d.line([(S * .5, cy - r * 1.1), (S * .53, S * .2), (S * .6, S * .1)], fill=col, width=lw + 1)
    d.arc((S * .56, S * .03, S * .76, S * .17), 120, 330, fill=col, width=lw)
    if leaf:
        # yaprak: beş loblu basit kontur
        cx, cy2, R = S * .3, S * .2, S * .16
        pts = []
        for k in range(181):
            t = k / 180 * 2 * math.pi
            rr = R * (0.72 + 0.28 * abs(math.cos(2.5 * t)))
            pts.append((cx + rr * math.cos(t) * 1.05, cy2 + rr * math.sin(t) * .85))
        d.line(pts + [pts[0]], fill=col, width=lw)
        for a in (-140, -95, -45, 0, -180):
            t = math.radians(a)
            d.line([(cx + R * .1, cy2 + R * .25), (cx + R * .75 * math.cos(t), cy2 + R * .65 * math.sin(t))], fill=col, width=max(1, lw - 1))
        d.line([(cx + R * .1, cy2 + R * .25), (S * .5, S * .2)], fill=col, width=lw)
    return im.resize((size, size), Image.LANCZOS)


def seal(size, ring, ink, bg, top='El Yapımı', bot='Katkısız', lines=('Şeker ilavesiz,', 'tatlandırıcı', 'içermez.')):
    S = size * 2
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, S - 4, S - 4), fill=bg + (255,), outline=ring + (255,), width=max(3, S // 90))
    d.ellipse((S * .17, S * .17, S * .83, S * .83), outline=ring + (255,), width=max(2, S // 160))
    f = F('script', int(S * .15))
    # çember üzerinde yazı
    def arc_text(txt, a0, a1, rr, flip=False):
        n = len(txt)
        for k, ch in enumerate(txt):
            a = math.radians(a0 + (a1 - a0) * (k + .5) / n)
            x, y = S / 2 + rr * math.cos(a), S / 2 + rr * math.sin(a)
            g = Image.new('RGBA', (int(S * .2), int(S * .2)), (0, 0, 0, 0))
            ImageDraw.Draw(g).text((g.size[0] / 2, g.size[1] / 2), ch, font=f, fill=ring + (255,), anchor='mm')
            rot = -math.degrees(a) - 90 if not flip else -math.degrees(a) + 90
            g = g.rotate(rot, resample=Image.BICUBIC)
            im.alpha_composite(g, (int(x - g.size[0] / 2), int(y - g.size[1] / 2)))
    arc_text(top, -158, -22, S * .415)
    arc_text(bot[::-1], 30, 150, S * .40, flip=True)
    m = grape_art(int(S * .3), ink, leaf=False, seed=5)
    im.alpha_composite(m, (int(S / 2 - m.size[0] / 2), int(S * .2)))
    fl = F('serifi', int(S * .085), 600)
    y = S * .52
    for ln in lines:
        d.text((S / 2, y), ln, font=fl, fill=ink + (255,), anchor='mm')
        y += S * .085
    return im.resize((size, size), Image.LANCZOS)


def barcode(w, h, ink, digits='8683851577918'):
    im = Image.new('RGBA', (w, h), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(int(digits[-6:]))
    x = w * .06
    while x < w * .94:
        bw = rng.choice([1, 1, 2, 3]) * w / 190
        if rng.random() > .42:
            d.rectangle((x, h * .06, x + bw, h * .78), fill=ink)
        x += bw
    d.text((w / 2, h * .9), digits, font=F('gs', int(h * .14)), fill=ink, anchor='mm')
    return im


def back_info(d, im, x0, x1, y0, y1, ink, name, ingr, net, lines=None):
    """Arka etiket: ad, içindekiler, besin tablosu, barkod, üretici."""
    W = x1 - x0
    cx = (x0 + x1) / 2
    fh = F('gsb', int(W * .052))
    fs = F('gs', int(W * .036))
    y = y0 + (y1 - y0) * .06
    d.text((cx, y), name, font=fh, fill=ink, anchor='mt')
    y += W * .085
    for ln in wrap(d, 'İçindekiler: ' + ingr, fs, W * .86):
        d.text((x0 + W * .07, y), ln, font=fs, fill=ink, anchor='lt')
        y += W * .05
    y += W * .03
    rows = lines or [('Enerji', '68 kcal'), ('Yağ', '0 g'), ('Karbonhidrat', '16,4 g'), ('Şekerler', '15,9 g'), ('Protein', '0,4 g'), ('Tuz', '0 g')]
    d.text((x0 + W * .07, y), 'Besin değerleri (100 ml / 100 g)', font=fs, fill=ink, anchor='lt')
    y += W * .055
    tw = max(2, int(W * .004))
    d.line((x0 + W * .07, y, x1 - W * .07, y), fill=ink, width=tw)
    y += W * .02
    for k, v in rows:
        if y > y1 - (y1 - y0) * .3:
            break
        d.text((x0 + W * .09, y), k, font=fs, fill=ink, anchor='lt')
        d.text((x1 - W * .09, y), v, font=fs, fill=ink, anchor='rt')
        y += W * .048
        d.line((x0 + W * .07, y - W * .006, x1 - W * .07, y - W * .006), fill=mix(ink, CREAM, .6), width=max(1, tw // 2))
    bh = int((y1 - y0) * .16)
    bw = int(W * .42)
    bc = barcode(bw, bh, ink)
    im.paste(bc, (int(x0 + W * .07), int(y1 - bh - (y1 - y0) * .05)))
    fs2 = F('gs', int(W * .03))
    tx = x0 + W * .55
    ty = y1 - bh - (y1 - y0) * .05
    for ln in ['Üretici: NATUVA', 'Maçka / Trabzon', 'natuva.com.tr', net]:
        d.text((tx, ty), ln, font=fs2, fill=ink, anchor='lt')
        ty += W * .042


def wrap(d, txt, font, maxw):
    out, cur = [], ''
    for w in txt.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) > maxw and cur:
            out.append(cur)
            cur = w
        else:
            cur = t
    if cur:
        out.append(cur)
    return out


def band(d, im, x0, x1, y0, y1, col, ink_on_band, script='Karadeniz', wscale=1.0):
    d.rectangle((x0, y0, x1, y1), fill=col)
    h = y1 - y0
    cx = (x0 + x1) / 2
    W = (x1 - x0)
    s = min(h, W * .45 * wscale)
    spaced(d, (cx, y0 + h * .36), 'NATUVA', F('marc', int(s * .36)), ink_on_band, track=.32)
    spaced(d, (cx, y0 + h * .66), 'KOKULU ÜZÜM', F('marc', int(s * .12)), ink_on_band, track=.42)
    if script:
        d.text((cx, y0 + h * .86), script, font=F('script', int(s * .19)), fill=ink_on_band, anchor='mm')


def label(spec, W=2560):
    """spec: kind, H (piksel), band (hex), ink (hex), name lines, extras."""
    H = int(W * spec['aspect'])
    bandc = hexc(spec['band'])
    ink = hexc(spec['ink'])
    bg = hexc(spec.get('bg', '#f4ede0'))
    im = Image.new('RGB', (W, H), bg)
    d = ImageDraw.Draw(im)
    # hafif kağıt dokusu
    n = (np.random.default_rng(1).normal(0, 3.2, (H, W, 1))).astype(np.float32)
    im = Image.fromarray(np.clip(np.asarray(im).astype(np.float32) + n, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    fw = W * spec.get('front', .31)            # ön panel genişliği (çevrenin ~%36'sı ≈ 130°)
    fx0, fx1 = W / 2 - fw / 2, W / 2 + fw / 2
    bh = H * spec.get('band_h', .27)
    onb = hexc(spec.get('onband', '#f6efe2'))
    # bant tüm çevrede
    d.rectangle((0, 0, W, bh), fill=bandc)
    band(d, im, fx0, fx1, 0, bh, bandc, onb, spec.get('script', 'Karadeniz'), spec.get('bscale', 1.0))
    # arka panelde küçük bant yazısı
    for bx in (W * .02, W * .98):
        pass
    kind = spec['kind']
    body0, body1 = bh, H
    bhh = body1 - body0
    # silik üzüm çizimi (sağ alt)
    ga = grape_art(int(min(bhh * .95, fw * .62)), mix(ink, bg, .55), alpha=120, seed=7)
    im.paste(ga, (int(fx1 - ga.size[0] * .92), int(body0 + bhh * .08)), ga)
    d = ImageDraw.Draw(im)
    if kind == 'vertical':
        # dikey ürün adı (soldan okunur, alttan yukarı)
        words = spec['name']
        fsz = int(fw * spec.get('vsize', .13))
        fb = F('jos', fsz, 700)
        tw = int(bhh * .92)
        th = int(fsz * 1.08 * len(words) + fsz * .2)
        t = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        td = ImageDraw.Draw(t)
        y = 0
        cols = spec.get('wcols') or [spec['ink']] * len(words)
        for wd, c in zip(words, cols):
            td.text((0, y), wd, font=fb, fill=hexc(c) + (255,), anchor='lt')
            y += fsz * 1.06
        t = t.crop(t.getbbox()).rotate(90, expand=True)
        im.paste(t, (int(fx0 + fw * .08), int(body0 + (bhh - t.size[1]) * spec.get('vpos', .55))), t)
        d = ImageDraw.Draw(im)
        sx = fx0 + fw * .08 + t.size[0] + fw * .07
    else:
        sx = fx0 + fw * .1
    if kind == 'horizontal':
        y = body0 + bhh * .1
        fsm = F('gsb', int(fw * .045))
        d.text((sx, y), spec.get('kicker', 'KOKULU ÜZÜM'), font=fsm, fill=ink, anchor='lt')
        y += fw * .07
        fb = F('jos', int(fw * spec.get('hsize', .1)), 700)
        for wd in spec['name']:
            d.text((sx, y), wd, font=fb, fill=ink, anchor='lt')
            y += fb.size * 1.02
        ty = y + fw * .03
    else:
        ty = body0 + bhh * .62
    # mühür
    ss = int(fw * (spec.get('seal') or .3))
    sl = None if spec.get('seal', 1) is None else seal(ss, ink, ink, bg, lines=spec.get('seal_lines', ('Şeker ilavesiz,', 'tatlandırıcı', 'içermez.')))
    sx2 = int(fx1 - ss - fw * .06)
    sy2 = int(body0 + bhh * spec.get('seal_y', .08))
    if sl is not None:
        im.paste(sl, (sx2, sy2), sl)
    d = ImageDraw.Draw(im)
    # alt satırlar
    tag = spec.get('tag', ('Daha çok üzüm,', 'Daha çok lezzet'))
    fi = F('serifi', int(fw * .055), 600)
    tx = sx if kind != 'vertical' else sx
    if kind == 'vertical':
        ty = body0 + bhh * .64
    if spec.get('notag'):
        tag = ()
    for ln in tag:
        d.text((tx, ty), ln, font=fi, fill=ink, anchor='lt')
        ty += fi.size * 1.05
    d.text((fx1 - fw * .07, H - bhh * .07), spec['net'], font=F('gs', int(fw * .045)), fill=ink, anchor='rb')
    if spec.get('pct'):
        fp = F('jos', int(fw * .16), 700)
        pc = hexc(spec.get('pct_c', spec['ink']))
        d.text((sx, body0 + bhh * spec.get('pct_y', .40)), spec['pct'], font=fp, fill=pc, anchor='lt')
    # arka bilgi paneli: u = 0..~.3 ve .7..1 → arka ortası u=0 (sarılma dikişi orada)
    bw = W * .26
    for (x0, x1) in ((W - bw / 2, W + bw / 2),):
        pass
    back = Image.new('RGB', (int(bw), int(bhh)), bg)
    bd = ImageDraw.Draw(back)
    back_info(bd, back, 0, int(bw), 0, int(bhh), ink, spec['back_name'], spec['ingr'], spec['net'], spec.get('rows'))
    # arka panel dikişe ortalanır: yarısı sağ kenarda, yarısı sol kenarda
    half = back.size[0] // 2
    im.paste(back.crop((0, 0, half, back.size[1])), (W - half, int(body0)))
    im.paste(back.crop((half, 0, back.size[0], back.size[1])), (0, int(body0)))
    d = ImageDraw.Draw(im)
    # arka bandda küçük logo
    for xx in (W * .02, W - W * .02):
        pass
    sz = int(min(bh * .2, W * .016))
    spaced(d, (W * .2, bh * .5), 'NATUVA', F('marc', sz), onb, track=.3)
    spaced(d, (W * .8, bh * .5), 'NATUVA', F('marc', sz), onb, track=.3)
    # bant altı ince altın çizgi
    d.line((0, bh, W, bh), fill=mix(bandc, (0, 0, 0), .2), width=max(2, H // 300))
    return im


def minikler(W=2560, aspect=.42):
    """Minikler: mercan bant, sevimli üzüm salkımı, renkli harfler."""
    spec = dict(kind='vertical', aspect=aspect, band='#ef5b48', ink='#5b3a7a', bg='#fbf4ea',
                name=['KOKULU', 'ÜZÜM', 'SUYU'], wcols=['#e2513e', '#4f9a6a', '#7a4fa0'],
                pct='%100', pct_c='#7a4fa0', net='250 ml ℮', back_name='%100 Kokulu Üzüm Suyu — Minikler',
                ingr='%100 kokulu üzüm (Isabella) suyu. Şeker ilavesiz, koruyucu içermez.',
                seal=None, notag=True, pct_y=.72, onband='#fff3e6')
    im = label(spec, W)
    # sevimli salkım (yüzlü taneler) ön panelde sağ altta
    H = im.size[1]
    fw = W * .31
    S = int(fw * .4)
    g = Image.new('RGBA', (S * 2, S * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    r = S * .2
    rows = [4, 3, 2, 1]
    pts = []
    for i, n in enumerate(rows):
        for j in range(n):
            pts.append((S + (j - (n - 1) / 2) * r * 1.8, S * .55 + i * r * 1.55))
    for k, (x, y) in enumerate(pts[::-1]):
        c = (150, 110, 200) if k % 2 else (126, 90, 184)
        d.ellipse((x - r, y - r, x + r, y + r), fill=c + (255,))
        d.ellipse((x - r * .6, y - r * .7, x - r * .1, y - r * .25), fill=(200, 175, 232, 255))
        d.ellipse((x - r * .32, y + r * .02, x - r * .16, y + r * .2), fill=(40, 25, 60, 255))
        d.ellipse((x + r * .16, y + r * .02, x + r * .32, y + r * .2), fill=(40, 25, 60, 255))
        d.arc((x - r * .2, y + r * .1, x + r * .2, y + r * .45), 20, 160, fill=(40, 25, 60, 255), width=max(2, int(r * .08)))
        d.ellipse((x - r * .55, y + r * .18, x - r * .35, y + r * .32), fill=(240, 140, 160, 255))
        d.ellipse((x + r * .35, y + r * .18, x + r * .55, y + r * .32), fill=(240, 140, 160, 255))
    d.polygon([(S * 1.02, S * .2), (S * 1.35, S * .05), (S * 1.25, S * .38)], fill=(90, 160, 90, 255))
    g = g.resize((S, S), Image.LANCZOS)
    bh = H * .27
    im.paste(g, (int(W / 2 + fw / 2 - S * 1.02), int(bh + (H - bh) * .1)), g)
    d = ImageDraw.Draw(im)
    fi = F('serifi', int(fw * .05), 600)
    for k, ln in enumerate(('Daha çok üzüm,', 'daha çok lezzet')):
        d.text((W / 2 + fw / 2 - S * .52, bh + (H - bh) * .1 + S * 1.02 + k * fi.size * 1.05), ln, font=fi, fill=(91, 58, 122), anchor='mt')
    return im


def berries(W, H, base=(156, 158, 62), seed=11):
    """Koruk turşusu iç dokusu: sıkışık yeşil taneler + salamura."""
    rng = np.random.default_rng(seed)
    im = Image.new('RGB', (W, H), tuple(int(c * .55) for c in base))
    d = ImageDraw.Draw(im)
    r0 = W / 17
    for _ in range(int(W * H / (r0 * r0) * .9)):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = r0 * rng.uniform(.75, 1.1)
        t = rng.uniform(-.12, .12)
        c = tuple(int(np.clip(v * (1 + t), 0, 255)) for v in base)
        for k in range(10, 0, -1):
            f = k / 10
            cc = mix(tuple(int(v * .5) for v in c), mix(c, (235, 240, 190), .35), 1 - f)
            d.ellipse((x - r * f, y - r * f, x + r * f, y + r * f), fill=cc)
        d.ellipse((x - r * .45, y - r * .55, x - r * .1, y - r * .25), fill=(240, 245, 210))
    return im.filter(ImageFilter.GaussianBlur(.6))


def lid_print(size, col, ink):
    """Marmelat kapağı üstü: lavanta zemin + NATUVA."""
    im = Image.new('RGB', (size, size), hexc(col))
    d = ImageDraw.Draw(im)
    spaced(d, (size / 2, size * .45), 'NATUVA', F('marc', int(size * .16)), hexc(ink), track=.3)
    spaced(d, (size / 2, size * .58), 'KOKULU ÜZÜM', F('marc', int(size * .05)), hexc(ink), track=.4)
    d.text((size / 2, size * .67), 'Karadeniz', font=F('script', int(size * .08)), fill=hexc(ink), anchor='mm')
    return im


def leaf(size=512, col=(92, 122, 58)):
    """Asma yaprağı (alfa kanallı) — 3D salkımın yanında düzlem olarak kullanılır."""
    S = size
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy, R = S * .5, S * .52, S * .44
    pts = []
    for k in range(361):
        t = k / 360 * 2 * math.pi
        lob = abs(math.cos(2.5 * (t + math.pi / 2)))
        rr = R * (0.62 + 0.38 * lob ** .6)
        if math.sin(t) > .92:
            rr *= .55          # sap girintisi
        pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t) * .95))
    d.polygon(pts, fill=col + (255,))
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:S, 0:S]
    shade = 1 + .18 * ((xx - cx) / S) - .12 * ((yy - cy) / S)
    a[..., :3] *= shade[..., None]
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    vein = tuple(int(c * 1.35) for c in col) + (255,)
    for ang in (-90, -35, -145, 15, -195):
        t = math.radians(ang)
        d.line([(cx, cy + R * .3), (cx + R * .85 * math.cos(t), cy + R * .85 * math.sin(t))], fill=vein, width=max(2, S // 120))
    return im.filter(ImageFilter.GaussianBlur(.5))


# ----------------------------------------------------------------- ürün etiketleri
JUICE_ROWS = [('Enerji', '68 kcal'), ('Yağ', '0 g'), ('Karbonhidrat', '16,4 g'), ('Şekerler', '15,9 g'), ('Protein', '0,4 g'), ('Tuz', '0 g')]
TURSU_ROWS = [('Enerji', '31 kcal'), ('Yağ', '0,2 g'), ('Karbonhidrat', '6,1 g'), ('Şekerler', '2,2 g'), ('Protein', '0,6 g'), ('Tuz', '2,1 g')]

SPECS = {
    'suyu-720': dict(kind='vertical', aspect=.46, band='#b3958f', ink='#6e3b4e', name=['KOKULU', 'ÜZÜM', '%100 SUYU'],
                     net='720 ml ℮', back_name='%100 Kokulu Üzüm Suyu', ingr='%100 kokulu üzüm (Isabella) suyu. Şeker ilavesiz, tatlandırıcı ve koruyucu içermez. Pastörize edilmemiştir; açıldıktan sonra buzdolabında saklayınız.', rows=JUICE_ROWS),
    'suyu-250': dict(kind='vertical', aspect=.44, band='#b3958f', ink='#6e3b4e', name=['KOKULU', 'ÜZÜM', '%100 SUYU'],
                     net='250 ml ℮', back_name='%100 Kokulu Üzüm Suyu', ingr='%100 kokulu üzüm (Isabella) suyu. Şeker ilavesiz, tatlandırıcı ve koruyucu içermez.', rows=JUICE_ROWS),
    'marmelat': dict(kind='horizontal', aspect=.265, band='#a088b8', ink='#5a3f72', name=['ÜZÜM', 'MARMELATI'], kicker='KOKULU',
                     band_h=.38, hsize=.088, seal=.22, seal_y=.05, net='250 g ℮', back_name='Kokulu Üzüm Marmelatı', bscale=.9,
                     ingr='Kokulu üzüm (Isabella), kokulu üzüm suyu. Buhar kazanında pişirilmiştir. Katkı maddesi ve koruyucu içermez.',
                     rows=[('Enerji', '182 kcal'), ('Yağ', '0,1 g'), ('Karbonhidrat', '44 g'), ('Şekerler', '41 g'), ('Protein', '0,6 g'), ('Tuz', '0 g')]),
    'eksi': dict(kind='vertical', aspect=.62, band_h=.2, band='#8fc35a', ink='#3f5f2c', name=['KORUK', 'EKŞİSİ'], onband='#fbf7e8',
                 net='250 ml ℮', back_name='Kokulu Üzüm Koruk Ekşisi', vsize=.16, tag=('Ekşinin en doğal hali,', 'Karadeniz’den.'),
                 ingr='Olgunlaşmamış kokulu üzüm (koruk) suyu. Katkı maddesi ve koruyucu içermez.',
                 rows=[('Enerji', '22 kcal'), ('Yağ', '0 g'), ('Karbonhidrat', '4,8 g'), ('Şekerler', '1,1 g'), ('Protein', '0,3 g'), ('Tuz', '0 g')]),
    'tursu-sade-500': dict(kind='horizontal', aspect=.40, band='#3f6b52', ink='#2f4f3c', name=['SADE', 'KORUK', 'TURŞUSU'],
                           net='Net 500 g ℮', back_name='Kokulu Üzüm Sade Koruk Turşusu', tag=('Her damakta', 'bir iz!'), hsize=.11,
                           ingr='Kokulu üzüm koruğu, su, kaya tuzu, sarımsak, defne yaprağı. Katkı maddesi içermez.', rows=TURSU_ROWS),
    'tursu-acili-500': dict(kind='horizontal', aspect=.40, band='#de4a2c', ink='#7a2a1c', name=['ACILI', 'KORUK', 'TURŞUSU'],
                            net='Net 500 g ℮', back_name='Kokulu Üzüm Acılı Koruk Turşusu', tag=('Her damakta', 'bir iz!'), hsize=.11,
                            ingr='Kokulu üzüm koruğu, su, kaya tuzu, acı biber, sarımsak, defne yaprağı. Katkı maddesi içermez.', rows=TURSU_ROWS),
    'tursu-sade-300': dict(kind='horizontal', aspect=.20, band='#3f6b52', ink='#2f4f3c', name=['SADE KORUK', 'TURŞUSU'], band_h=.34,
                           net='Net 300 g ℮', back_name='Sade Koruk Turşusu', tag=('Her damakta bir iz!',), hsize=.085, seal=.24, bscale=.8,
                           front=.32, ingr='Kokulu üzüm koruğu, su, kaya tuzu, sarımsak, defne yaprağı.', rows=TURSU_ROWS[:3]),
    'tursu-acili-300': dict(kind='horizontal', aspect=.20, band='#de4a2c', ink='#7a2a1c', name=['ACILI KORUK', 'TURŞUSU'], band_h=.34,
                            net='Net 300 g ℮', back_name='Acılı Koruk Turşusu', tag=('Her damakta bir iz!',), hsize=.085, seal=.24, bscale=.8,
                            front=.32, ingr='Kokulu üzüm koruğu, su, kaya tuzu, acı biber, sarımsak.', rows=TURSU_ROWS[:3]),
}


def build(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    res = {}
    for k, s in SPECS.items():
        im = label(s)
        im.save(out / f'{k}.png')
        res[k] = im
    im = minikler()
    im.save(out / 'minikler.png')
    res['minikler'] = im
    berries(1024, 1024).save(out / 'koruk.png')
    berries(1024, 1024, base=(168, 150, 60), seed=4).save(out / 'koruk-acili.png')
    lid_print(1024, '#a088b8', '#f6efe2').save(out / 'lid-marmelat.png')
    leaf().save(out / 'leaf.png')
    return res


if __name__ == '__main__':
    import sys
    build(sys.argv[1] if len(sys.argv) > 1 else '/tmp/labels')
