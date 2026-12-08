# Ürün fotoğraflarından 3D model verisi üretir (girdi: kaynak/galeri.py ve kaynak/kesim2.py çıktıları).
# Her ürün için site/img/3d/ altında:
#   <id>.webp     ön doku (zeminden yapay zekâ ile ayrılmış, RGBA)
#   <id>-b.webp   arka doku: paketin kendi renginde temiz arka yüz + sitedeki besin değerleri etiketi + logo
#   <id>-d.png    derinlik haritası (siluetten)
# Tepsi ve metal levhalarda ön doku, sitedeki kutu görselinin penceresinden alınan tam karşıdan baskıdır;
# gövde three.js'te altın metal olarak çizilir. Ölçü/tip bilgisi site/js/model3d.js'e yazılır.
import json, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd

K = 'kaynak/'; OUT = 'site/img/3d/'
os.makedirs(OUT, exist_ok=True)
ONLY = os.environ.get('ONLY', '').split(',') if os.environ.get('ONLY') else None
if not ONLY:
    for f in os.listdir(OUT): os.remove(OUT + f)
txt = open('site/js/urunler.js').read()
URUN = json.loads(txt[txt.index('['):txt.rindex(']') + 1])
GAL = json.load(open(K + 'galeri.json'))
IDS = list(GAL)
# besin değerleri tablosu olan görsel (sitede ürünün 2./3. görseli)
NUTR = {i: 1 for i in IDS[0:6] + IDS[15:35]}; NUTR['kavrulmus-cekirdek-turk-kahvesi-500g'] = 2

TIN = {'turk-kahvesi-500g': {'s': '500', 'r': 1.0, 'h': 3.5}, 'turk-kahvesi-250g': {'s': '250', 'r': 1.12, 'h': 2.55}}
BOX = ['guatemala-kafeinsiz', 'ozel-seri', 'macerasi', '12x6g', '120x6g', '5x100g', 'turk-kahvesi-seti',
       'fincan-seti', 'kupasi', 'metal-kutu']
def kind(i):
    if i in TIN: return 'tin'
    if 'tepsi' in i: return 'tray'
    if 'metal-levha' in i or 'magnet' in i: return 'plate'
    if any(k in i for k in BOX): return 'box'
    if i.startswith('1871') or any(k in i for k in ['izleri', 'three-cities', 'uc-sehir']): return 'book'
    if 'cezve' in i: return 'relief'
    return 'bag'

FB = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 40)
LOGO = Image.open('site/img/marka/logo.png').convert('RGBA')
LOGO_K = Image.open('site/img/marka/logo-krem.png').convert('RGBA')

def lum(c): return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]

# beyaz ürünü beyaz zeminde yapay zekânın kaçırdığı durumlar: klasik zemin doldurma maskesi
FLOOD = ['retro-koleksiyon-metal-kutu-kahve-sunan-kadin', 'turk-kahvesi-120x6g']
def flood_mask(rgb):
    a = rgb.astype(np.int16); mn = a.min(2); mx = a.max(2)
    bgish = (mn > 238) & (mx - mn < 12)
    lab, _ = nd.label(bgish)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    m = ~np.isin(lab, list(edge))
    m = nd.binary_fill_holes(nd.binary_opening(m, iterations=2))
    thin = m & ~nd.binary_opening(m, iterations=7)
    light = (mn > 175) & (mx - mn < 22)
    ys = np.arange(m.shape[0])[:, None] > m.shape[0] * 0.6
    m = nd.binary_opening(m & ~(thin & light & ys), iterations=1)
    return m

def cutout(i, k):
    """yapay zekâ kesimi → (rgb float, alfa 0..1, özgün rgb), ürün sınırına kırpılmış.
    Kesimin yalnızca dış kenarı yumuşak tutulur; içerisi tam opak ve renkler özgün fotoğraftan
    (parlak folyo/beyaz kutu gibi yüzeyleri yapay zekâ yarı saydam sanabiliyor)."""
    orig = np.asarray(Image.open(f'{K}ham2/{i}/00.jpg').convert('RGB')).astype(float)
    a = np.asarray(Image.open(f'{K}ham2/{i}/kesim.png').convert('RGBA'))[..., 3].astype(float) / 255
    if i in FLOOD:
        fm = flood_mask(orig)
        a = np.clip(nd.gaussian_filter(fm.astype(float), 0.8) * 1.6 - 0.3, 0, 1)
    m = a > 0.12
    lab, n = nd.label(m)
    if n > 1:
        sizes = nd.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, [j + 1 for j, s in enumerate(sizes) if s > 0.01 * m.sum()])
    holes = nd.binary_fill_holes(m) & ~m
    if not (k == 'box' and not any(x in i for x in ['fincan', 'kupasi'])):
        hl, hn = nd.label(holes)
        if hn:
            hs = nd.sum(holes, hl, range(1, hn + 1))
            holes = np.isin(hl, [j + 1 for j, s in enumerate(hs) if s < 0.004 * m.sum()])
    m = m | holes
    inner = nd.binary_erosion(m, iterations=3)
    a = np.where(inner, 1.0, np.where(m | nd.binary_dilation(m, iterations=2), a, 0))
    ys, xs = np.where(a > 0.02)
    pad = 4
    y0, y1 = max(0, ys.min() - pad), min(a.shape[0], ys.max() + 1 + pad)
    x0, x1 = max(0, xs.min() - pad), min(a.shape[1], xs.max() + 1 + pad)
    a = a[y0:y1, x0:x1]; orig = orig[y0:y1, x0:x1]
    # kenar saçağı: yarı saydam piksellerin rengini en yakın tam opak pikselden al (beyaz zemin sızmasın)
    solid = a > 0.97
    _, (iy, ix) = nd.distance_transform_edt(~solid, return_indices=True)
    rgb = np.where(solid[..., None], orig, orig[iy, ix])
    return rgb, a, orig

def window(i, n=2):
    """kutu görselindeki pencereden tam karşıdan baskı (tepsi / levha)"""
    rgb = np.asarray(Image.open(f'{K}ham2/{i}/{n:02d}.jpg').convert('RGB')).astype(float)
    dark = rgb.max(2) < 70
    lab, nlab = nd.label(~dark)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    sizes = nd.sum(~dark, lab, range(1, nlab + 1))
    best = max((s, j + 1) for j, s in enumerate(sizes) if j + 1 not in border)[1]
    m = nd.binary_fill_holes(lab == best)
    m = nd.binary_erosion(m, iterations=3)
    ys, xs = np.where(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    rgb = rgb[y0:y1, x0:x1]; m = m[y0:y1, x0:x1]
    _, (iy, ix) = nd.distance_transform_edt(~m, return_indices=True)
    rgb = rgb[iy, ix]
    edge = m & ~nd.binary_erosion(m, iterations=int(0.03 * min(m.shape)))
    col = np.median(rgb[edge], 0)
    return Image.fromarray(rgb.astype(np.uint8)), col

def nutrition(i):
    n = NUTR.get(i)
    if n is None: return None
    im = Image.open(f'{K}ham2/{i}/{n:02d}.jpg').convert('RGB')
    a = np.asarray(im).astype(int)
    ys, xs = np.where(a.min(2) < 225)
    return im.crop((max(0, xs.min() - 18), max(0, ys.min() - 18), min(im.width, xs.max() + 18), min(im.height, ys.max() + 18)))

def gen_back(i, k, rgb, a):
    """paketin rengiyle temiz arka yüz (arkadan bakana göre düzenli; siluet aynalı)"""
    h, w = a.shape
    am = a[:, ::-1]
    solid = a > 0.9
    prof = np.full((h, 3), np.nan)
    for y in range(h):
        row = rgb[y][solid[y]]
        if len(row) > 8: prof[y] = np.median(row, 0)
    ok = ~np.isnan(prof[:, 0])
    for c in range(3): prof[:, c] = np.interp(np.arange(h), np.where(ok)[0], prof[ok, c])
    prof = nd.gaussian_filter1d(prof, max(3, h * 0.012), axis=0)
    dom = dominant(rgb[solid])
    shade = (1.05 - 0.1 * np.linspace(0, 1, h))[:, None]
    prof = dom[None, :] * shade                    # baskın renk + hafif dikey ışık
    base = np.repeat(prof[:, None, :], w, 1)
    if k == 'bag':          # üst/alt kaynak dikişlerini önden aynala (yazısız bölgeler)
        ys = np.where(am.max(1) > 0.5)[0]; top, bot = ys.min(), ys.max()
        hh = bot - top; f = rgb[:, ::-1]
        for (s, e) in [(max(0, top - 4), top + int(0.07 * hh)), (bot - int(0.04 * hh), min(h, bot + 5))]:
            base[s:e] = f[s:e]
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    xs = np.where(am.max(0) > 0.5)[0]; ys = np.where(am.max(1) > 0.5)[0]
    cx = (xs.min() + xs.max()) / 2; bw = xs.max() - xs.min(); y0, bh = ys.min(), ys.max() - ys.min()
    lab = nutrition(i)
    yl = y0 + bh * (0.13 if lab else 0.32)
    bgc = prof[int(min(h - 1, yl + bh * 0.08))]
    dark = lum(bgc) < 130
    lg = (LOGO_K if dark else LOGO).copy()
    lw = int(bw * (0.2 if lab else 0.3)); lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    img.paste(lg, (int(cx - lw / 2), int(yl)), lg)
    tc = (240, 226, 196) if dark else (92, 34, 30)
    fs = max(10, int(bw * 0.034)); font = FB.font_variant(size=fs)
    ty = yl + lg.height + fs * 0.8
    for t in ['KURUKAHVECİ MEHMET EFENDİ', 'İSTANBUL · 1871']:
        tw = d.textlength(t, font=font); d.text((cx - tw / 2, ty), t, fill=tc, font=font); ty += fs * 1.5
    if lab:
        lw2 = int(bw * 0.56); lh2 = int(lab.height * lw2 / lab.width)
        lim = int(y0 + bh * 0.9 - ty - fs)
        if lh2 > lim: lh2 = lim; lw2 = int(lab.width * lh2 / lab.height)
        lb = lab.resize((lw2, lh2), Image.LANCZOS)
        lx, ly = int(cx - lw2 / 2), int(ty + fs)
        sh = Image.new('L', (lw2 + 40, lh2 + 40), 0); ImageDraw.Draw(sh).rectangle([20, 20, lw2 + 20, lh2 + 20], fill=90)
        sh = sh.filter(ImageFilter.GaussianBlur(8))
        img.paste(Image.new('RGB', sh.size, (0, 0, 0)), (lx - 18, ly - 16), sh)
        img.paste(lb, (lx, ly))
    img.putalpha(Image.fromarray((am * 255).astype(np.uint8)))
    return img

def dominant(px, k=4):
    """basit k-ortalamalar: en kalabalık renk kümesi"""
    rng = np.random.default_rng(1)
    px = px[rng.choice(len(px), min(len(px), 20000), replace=False)]
    c = px[rng.choice(len(px), k, replace=False)]
    for _ in range(20):
        l = ((px[:, None] - c[None]) ** 2).sum(2).argmin(1)
        c = np.array([px[l == j].mean(0) if (l == j).any() else c[j] for j in range(k)])
    return c[np.bincount(l, minlength=k).argmax()]

def rectify(rgb, a):
    """eğik çekilmiş düz ürünü (kitap, levha, magnet) tam karşıdan dikdörtgene düzelt"""
    from scipy.spatial import ConvexHull
    m = a > 0.5
    ys, xs = np.where(m & ~nd.binary_erosion(m))
    P = np.stack([xs, ys], 1).astype(float)
    H = P[ConvexHull(P).vertices]
    if len(H) > 80: H = H[np.linspace(0, len(H) - 1, 80).astype(int)]
    n = len(H)
    def area(q): x, y = q[:, 0], q[:, 1]; return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
    best, bq = -1, None
    for i in range(n):
        for k in range(i + 2, n):
            j = max(range(i + 1, k), key=lambda j: area(H[[i, j, k]]), default=None)
            l = max(list(range(k + 1, n)) + list(range(0, i)), key=lambda l: area(H[[k, l, i]]), default=None)
            if j is None or l is None: continue
            q = H[[i, j, k, l]]; ar = area(q)
            if ar > best: best, bq = ar, q
    q = bq
    # sırala: sol-üst, sağ-üst, sağ-alt, sol-alt
    c = q.mean(0); ang = np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0]); q = q[np.argsort(ang)]
    s_ = q.sum(1); q = np.roll(q, -int(np.argmin(s_)), 0)
    W = int((np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / 2)
    Hh = int((np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) / 2)
    dst = np.array([[0, 0], [W, 0], [W, Hh], [0, Hh]], float)
    A = []; b = []
    for (x, y), (u, v) in zip(dst, q):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    co = np.linalg.solve(np.array(A), np.array(b))
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    out = im.transform((W, Hh), Image.PERSPECTIVE, tuple(co), Image.BICUBIC)
    return out

def depth_of(a, k):
    m = a > 0.5
    dt = nd.distance_transform_edt(m)
    if k == 'bag':
        r = 0.42 * max(1, dt.max())
        d = 0.18 + 0.82 * np.sqrt(np.clip(dt / r, 0, 1))
    elif k == 'relief':
        r = 0.5 * max(1, dt.max()); d = np.sqrt(np.clip(dt / r, 0, 1))
    else:
        r = 7.0 if k == 'box' else 4.0
        d = np.sqrt(np.clip(dt / r, 0, 1))
    d = nd.gaussian_filter(d * m, 3.0 if k in ('box', 'flat') else 4.0) * m
    return d

MAXS = 1200
meta = {}
for u in URUN:
    i = u['id']; k = kind(i)
    if ONLY and i not in ONLY: continue
    if k == 'tin':
        meta[i] = {'k': 'tin', **TIN[i]}; continue
    if k == 'tray':
        art, col = window(i)
        art.save(OUT + i + '.webp', quality=90, method=6)
        meta[i] = {'k': k, 'w': art.width, 'h': art.height, 'c': '#%02x%02x%02x' % tuple(int(v) for v in col)}
        print(i, k, flush=True); continue
    rgb, a, orig = cutout(i, k)
    if k in ('plate', 'book'):
        art = rectify(orig, a)
        sc = min(1.0, MAXS / max(art.size)); art = art.resize((round(art.width * sc), round(art.height * sc)), Image.LANCZOS)
        art.save(OUT + i + '.webp', quality=90, method=6)
        px = np.asarray(art).reshape(-1, 3).astype(float)
        col = dominant(px)
        meta[i] = {'k': k, 'w': art.width, 'h': art.height, 'c': '#%02x%02x%02x' % tuple(int(v) for v in col)}
        if k == 'book':
            b = Image.new('RGB', art.size, tuple(int(v) for v in col)); d = ImageDraw.Draw(b)
            dark = lum(col) < 130; lg = (LOGO_K if dark else LOGO).copy(); lw = int(art.width * 0.26)
            lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS); b.paste(lg, ((art.width - lw) // 2, int(art.height * 0.62)), lg)
            b.save(OUT + i + '-b.webp', quality=84)
        if 'magnet' in i: meta[i]['m'] = 1
        print(i, k, flush=True); continue
    front = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8), 'RGBA')
    if k == 'relief':
        back = Image.fromarray((np.clip(rgb[:, ::-1] * 0.94, 0, 255)).astype(np.uint8))
        back.putalpha(Image.fromarray((a[:, ::-1] * 255).astype(np.uint8)))
    else:
        back = gen_back(i, k, rgb, a)
    d = depth_of(a, k); d = d / (d.max() or 1)
    di = Image.fromarray((d * 255).astype(np.uint8))
    sc = min(1.0, MAXS / max(front.size))
    sz = (max(2, round(front.width * sc)), max(2, round(front.height * sc)))
    front = front.resize(sz, Image.LANCZOS); back = back.resize(sz, Image.LANCZOS)
    di = di.resize((max(2, round(sz[0] / 4)), max(2, round(sz[1] / 4))), Image.LANCZOS)
    front.save(OUT + i + '.webp', quality=90, method=6)
    back.save(OUT + i + '-b.webp', quality=84, method=6)
    di.save(OUT + i + '-d.png', optimize=True)
    T = {'bag': 0.20, 'box': 0.16, 'relief': 0.16}[k]
    meta[i] = {'k': k, 'w': sz[0], 'h': sz[1], 't': T}
    print(i, k, flush=True)
if not ONLY: open('site/js/model3d.js', 'w').write('// Üretim: kaynak/model3d.py — 3D model ölçüleri\nwindow.ME_3D = ' + json.dumps(meta, separators=(',', ':')) + ';\n')
from collections import Counter
print(Counter(v['k'] for v in meta.values()))
