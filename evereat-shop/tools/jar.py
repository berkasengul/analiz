"""
Kavanoz ve kap dokuları: ürün fotoğrafından 3D model için ön yüz, silüet profili ve arka etiket.

Fotoğraf neredeyse dik (ortografik) çekildiği için her satırdaki genişlik kavanozun o yükseklikteki
çapıdır: profil doğrudan silüetten okunur (viewer3d.js → makeJar, LatheGeometry). Satırlar ortaya
hizalanır; böylece 3D'de u = ½ + ½·(x / Rmax) eşlemesi fotoğrafı birebir geri izdüşürür.

Arka yüz: ön fotoğrafın aynası (kapak ve cam aynı kalır), etiket bandının yerine besin değeri
tablosu, üretici ve net miktarla çizilmiş arka etiket. Değerler yalnızca doğrulanmış kaynaktan
(Migros ürün sayfası, ürün etiketi) gelir; olmayan değer uydurulmaz.
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

from imgkit import cutout


def load_cut(path):
    """Saydam PNG ise kendi alfası; değilse beyaz zeminden kesim. Kutuya kırpılmış RGBA döner."""
    im = Image.open(path)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        a = np.asarray(im)[..., 3]
        if (a < 20).mean() > 0.05:
            m = a > 128
            lab, n = nd.label(m)
            if n > 1:
                sizes = nd.sum(m, lab, range(1, n + 1))
                m = lab == 1 + int(np.argmax(sizes))
            m = nd.binary_fill_holes(m)
            ys, xs = np.where(m)
            al = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0))
            rgb = im.convert('RGB')
            # yarı saydam kenarları beyazdan arındır
            rgba = rgb.copy(); rgba.putalpha(al)
            return rgba.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    return cutout(im.convert('RGB'), thr=238)


def recenter(cut, H=1024, top_trim=0.0, bot_trim=0.0):
    """Satır satır ortaya hizalı, yüksekliği H olan doku + profil (yarıçap / Rmax, satır başına)."""
    cut = cut.copy()
    w, h = cut.size
    if top_trim or bot_trim:
        cut = cut.crop((0, int(h * top_trim), w, h - int(h * bot_trim)))
        w, h = cut.size
    s = H / h
    cut = cut.resize((max(2, round(w * s)), H), Image.LANCZOS)
    a = np.asarray(cut).astype(np.float32)
    al = a[..., 3] > 128
    W = cut.size[0]
    xs = np.arange(W)
    L = np.full(H, np.nan); R = np.full(H, np.nan)
    for y in range(H):
        r = np.where(al[y])[0]
        if len(r) > 2:
            L[y], R[y] = r[0], r[-1] + 1
    ok = ~np.isnan(L)
    yy = np.arange(H)
    L = np.interp(yy, yy[ok], L[ok]); R = np.interp(yy, yy[ok], R[ok])
    # merkez: silüet orta çizgisinin yumuşatılmış hâli (eğik çekimde de satırlar ortaya gelsin)
    C = nd.gaussian_filter1d((L + R) / 2, 25)
    half = nd.gaussian_filter1d((R - L) / 2, 1.2)
    Rm = half.max()
    OW = int(np.ceil(Rm * 2)) + 2
    out = np.zeros((H, OW, 4), np.float32)
    ox = np.arange(OW) - OW / 2 + 0.5
    for y in range(H):
        sx = C[y] + ox
        for c in range(4):
            out[y, :, c] = np.interp(sx, xs, a[y, :, c], left=0, right=0)
    tex = Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA')
    prof = half / Rm
    return tex, prof, OW / H


def opaque(tex):
    """Saydam kenarları en yakın kavanoz pikseliyle doldurur (doku kenarında beyaz hale olmasın)."""
    a = np.asarray(tex).astype(np.float32)
    m = a[..., 3] > 200
    idx = nd.distance_transform_edt(~m, return_distances=False, return_indices=True)
    rgb = a[..., :3][idx[0], idx[1]]
    return Image.fromarray(rgb.astype(np.uint8), 'RGB')


def profile_points(prof, n=72):
    """LatheGeometry için (r, y) noktaları; y ∈ [0, 1] alttan üste. Uçlar kapatılır."""
    H = len(prof)
    ys = np.linspace(H - 1, 0, n).astype(int)
    pts = [(0.0, 0.0)]
    for y in ys:
        pts.append((round(float(prof[y]), 4), round(1 - y / (H - 1), 4)))
    pts.append((0.0, 1.0))
    return pts


def label_color(tex, y0, y1):
    a = np.asarray(tex.convert('RGB')).astype(np.int16)
    H, W = a.shape[:2]
    band = a[int(y0 * H):int(y1 * H), int(W * .08):int(W * .92)].reshape(-1, 3)
    lum = band.mean(1)
    light = band[lum > np.percentile(lum, 70)]
    return tuple(int(v) for v in np.median(light, 0))


def cap_color(tex, cap):
    a = np.asarray(tex.convert('RGB')).astype(np.int16)
    H, W = a.shape[:2]
    band = a[int(H * cap * .25):int(H * cap * .8), int(W * .3):int(W * .7)].reshape(-1, 3)
    return '#%02x%02x%02x' % tuple(int(v) for v in np.median(band, 0))


NUT_ROWS = [('Enerji', 'kcal', 'kcal'), ('Enerji', 'kj', 'kJ'), ('Yağ', 'yag', 'g'), ('  Doymuş yağ', 'doymus', 'g'),
            ('Karbonhidrat', 'karb', 'g'), ('  Şekerler', 'seker', 'g'), ('Lif', 'lif', 'g'), ('Protein', 'protein', 'g'), ('Tuz', 'tuz', 'g')]


def fmt(v):
    if v is None:
        return None
    return (f'{v:.1f}' if abs(v - round(v)) > 1e-6 else f'{int(round(v))}').replace('.', ',')


def back_label(front, y0, y1, info, F, logo, bg=None):
    """front: ortaya hizalı ön doku (RGBA). Arkadan görünüş: aynası + etiket bandına çizilmiş arka etiket.
    Doku 3D'de arkada u = ½ − sx ile eşlendiği için arkadan bakınca yazılar düz okunur."""
    W, H = front.size
    back = front.transpose(Image.FLIP_LEFT_RIGHT).convert('RGBA')
    Y0, Y1 = int(y0 * H), int(y1 * H)
    bg = tuple(bg) if bg else label_color(front, y0, y1)
    lum = 0.299 * bg[0] + 0.587 * bg[1] + 0.114 * bg[2]
    ink = (40, 30, 26) if lum > 150 else (255, 255, 255)
    soft = (96, 84, 78) if lum > 150 else (235, 228, 220)
    accent = (200, 16, 46) if lum > 150 else (255, 255, 255)
    S = 2
    lw, lh = W * S, (Y1 - Y0) * S
    lab = Image.new('RGB', (lw, lh), bg)
    d = ImageDraw.Draw(lab)
    # etiketin görünen kısmı: kenarlarda silindir sıkışır, içerik orta %62'ye yerleşir
    X0, X1 = int(lw * .17), int(lw * .83)
    y = int(lh * .07)
    if logo is not None:
        lgw = int((X1 - X0) * .42)
        lg = logo.resize((lgw, int(logo.height * lgw / logo.width)), Image.LANCZOS)
        if lum <= 150:
            la = np.asarray(lg).copy(); red = la[..., 0].astype(int) > la[..., 1].astype(int) + 50
            la[~red, :3] = 255; lg = Image.fromarray(la, 'RGBA')
        lab.paste(lg, ((lw - lgw) // 2, y), lg)
        y += lg.height + int(lh * .03)
    ft = F(int(lh * .06), '600')
    name = info['label_name'].upper()
    while d.textlength(name, font=ft) > X1 - X0 and ft.size > 10:
        ft = F(ft.size - 2, '600')
    d.text(((lw - d.textlength(name, font=ft)) / 2, y), name, font=ft, fill=accent)
    y += int(ft.size * 1.5)
    nut = info.get('nut')
    if nut:
        fh = F(int(lh * .043), '600'); fb = F(int(lh * .041), '400')
        rows = [(a, nut.get(k), u) for a, k, u in NUT_ROWS if nut.get(k) is not None]
        rh = int(min(lh * .055, (lh * .8 - y) / (len(rows) + 1.6)))
        fh = F(int(rh * .78), '600'); fb = F(int(rh * .74), '400')
        d.rectangle((X0, y, X1, y + rh * 1.15), fill=ink)
        d.text((X0 + rh * .3, y + rh * .14), 'Besin değerleri', font=fh, fill=bg)
        t = '100 g için'
        d.text((X1 - rh * .3 - d.textlength(t, font=fb), y + rh * .16), t, font=fb, fill=bg)
        y += int(rh * 1.25)
        for i, (a_, v, u) in enumerate(rows):
            if i:
                d.line((X0, y - rh * .12, X1, y - rh * .12), fill=soft, width=1)
            d.text((X0 + rh * .3, y), a_.strip(), font=fb if a_.startswith(' ') else fh, fill=ink)
            vt = f'{fmt(v)} {u}'
            d.text((X1 - rh * .3 - d.textlength(vt, font=fb), y), vt, font=fb, fill=ink)
            y += rh
        d.rectangle((X0, int(lh * .07) + 0, X1, y), outline=None)
        y += int(rh * .5)
    else:
        v, l_ = info.get('claim') or ('', '')
        if v:
            fv = F(int(lh * .2), '700')
            d.text(((lw - d.textlength(v, font=fv)) / 2, y), v, font=fv, fill=accent)
            y += int(fv.size * 1.05)
            fl = F(int(lh * .06), '600')
            d.text(((lw - d.textlength(l_.upper(), font=fl)) / 2, y), l_.upper(), font=fl, fill=ink)
            y += int(fl.size * 1.9)
        fb = F(int(lh * .04), '400')
        for ln in ['Serin ve kuru yerde', 'muhafaza ediniz.']:
            d.text(((lw - d.textlength(ln, font=fb)) / 2, y), ln, font=fb, fill=soft); y += int(fb.size * 1.4)
        y += int(lh * .03)
    fs = F(int(lh * .036), '400')
    for ln in info.get('maker', []):
        tw = d.textlength(ln, font=fs)
        if y + fs.size > lh * .9:
            break
        d.text(((lw - tw) / 2, y), ln, font=fs, fill=soft); y += int(fs.size * 1.35)
    fn = F(int(lh * .07), '600')
    net = info.get('net', '')
    if net:
        d.text((X1 - d.textlength(net, font=fn), lh - fn.size * 1.45), net, font=fn, fill=ink)
    # barkod
    bx, by = X0, int(lh - fn.size * 1.5)
    rnd = np.random.default_rng(len(info['label_name']) * 13)
    xx = bx
    while xx < X0 + (X1 - X0) * .32:
        w_ = int(rnd.integers(1, 4)) * S
        d.rectangle((xx, by, xx + w_ - 1, by + fn.size * 1.1), fill=(25, 25, 25))
        xx += w_ + int(rnd.integers(1, 4)) * S
    lab = lab.resize((W, Y1 - Y0), Image.LANCZOS)
    # silindir gölgesi: ön fotoğraftaki etiket bandının yatay parlaklık eğrisi taşınır
    fa = np.asarray(front.convert('L')).astype(np.float32)[Y0:Y1]
    prof = np.median(fa, 0)
    prof = nd.gaussian_filter1d(prof, W * .02)
    mid = np.median(prof[int(W * .4):int(W * .6)])
    shade = np.clip(prof / max(mid, 1), .55, 1.08)[::-1]
    L = np.asarray(lab).astype(np.float32) * shade[None, :, None]
    lab = Image.fromarray(L.clip(0, 255).astype(np.uint8))
    # bant kenarları yumuşak geçsin
    m = np.ones((Y1 - Y0, W), np.float32)
    e = max(2, int((Y1 - Y0) * .015))
    m[:e] = np.linspace(0, 1, e)[:, None]; m[-e:] = np.linspace(1, 0, e)[:, None]
    region = np.asarray(back).astype(np.float32)[Y0:Y1]
    region[..., :3] = region[..., :3] * (1 - m[..., None]) + np.asarray(lab).astype(np.float32) * m[..., None]
    out = np.asarray(back).copy()
    out[Y0:Y1] = region.clip(0, 255).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')
