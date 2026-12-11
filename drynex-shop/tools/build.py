#!/usr/bin/env python3
"""
Drynex mağaza sitesi (tasarım önizlemesi): veri ve görsel üretimi.

Kaynak: drynex.com.tr (ikas) ürün sayfalarından alınan ürün adları, fiyatlar ve fotoğraflar
(tools/.cache/src/products.json + orig/<imageId>.webp, theme/<id>.webp).

Ürettikleri:
  js/data.js           ürün kataloğu + doku eşlemesi
  img/p/<ürün>/        galeri (webp), paket kesimi (cut.webp), sahne (bg.webp, bgb.webp)
  tex/<meyve>.js       3D poşet dokuları: ön yüz gerçek paket fotoğrafından (x5 rozeti silinir),
                       arka yüz Drynex paket diliyle çizilir
  img/site/            logo, favicon
Sonra: python3 tools/pages.py && node tools/render3d.js
"""
import json, os, re, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imgkit import cutout, data_uri, save_webp, solid_face  # noqa: E402
from backdrop import theme_color  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', '.cache', 'src')
FONTS = os.path.join(ROOT, 'tools', 'fonts')


def P(*a):
    return os.path.join(ROOT, *a)


def orig(i):
    return os.path.join(SRC, 'orig', f'{i}.webp')


# ------------------------------------------------------------------ meyveler
# anahtar, ad, paket rengi (sahne), koyu ton, ön yüz fotoğrafı (5 adet ürününün beyaz zeminli kareleri)
FRUITS = {
    'cilek': dict(t='Çilek', col='#e2394e', dark='#7d1022', front='cdc70a46-10af-4c54-9f39-53fe4e163f41',
                  line='Dalında olgunlaşmış çilek; mayhoş, çıtır ve parlak kırmızı.'),
    'elma': dict(t='Elma', col='#d8443d', dark='#6e1a16', front='18696395-ae17-41cc-a8ef-ccdc54bde6b1',
                 line='Sulu elma dilimleri; hafif ekşi, cips gibi çıtır.'),
    'mango': dict(t='Mango', col='#f39a1d', dark='#7a3f05', front='e8a8dc0e-da15-4eb4-aec5-40c2b5a087fb',
                  line='Egzotik mango; yoğun aroması ve doğal tatlılığıyla.'),
    'muz': dict(t='Muz', col='#f2c230', dark='#6d4d05', front='202b5ccb-4a4d-424d-a0b5-1f74eba38c72',
                line='Muz dilimleri; kremamsı tadı çıtırlıkla buluşuyor.'),
    'portakal': dict(t='Portakal', col='#f47a1f', dark='#7a3203', front='59aa6f6a-76e9-4ce6-aa94-e2721a54c412',
                     line='Portakal dilimleri; ferah, hafif ekşi ve C vitamini kaynağı.'),
}
ORDER = ['cilek', 'mango', 'elma', 'muz', 'portakal']
TRF = {'çilek': 'cilek', 'elma': 'elma', 'mango': 'mango', 'muz': 'muz', 'portakal': 'portakal'}


def trl(s):
    return s.replace('İ', 'i').replace('I', 'ı').lower()


def fruits_in(text):
    t = trl(text)
    out = []
    for w, k in TRF.items():
        for m in re.finditer(w, t):
            out.append((m.start(), k))
    return [k for _, k in sorted(out)]


def counts(name):
    """'3 Çilek, 2 Portakal' gibi adetli içerik → {meyve: adet}; adet yoksa her meyveden 1."""
    t = trl(name)
    c = {}
    for n, w in re.findall(r'(\d)\s*(çilek|elma|mango|muz|portakal)', t):
        c[TRF[w]] = c.get(TRF[w], 0) + int(n)
    if not c:
        inner = re.search(r'\(([^)]*)\)', name)
        for k in fruits_in(inner.group(1) if inner else name):
            c[k] = 1
    return c


SET_NAMES = {
    'drynex-c-vitamini-seti-5li': ('C Vitamini Seti', 'Portakal ve çileğin ferah ikilisi.'),
    'drynex-kirmizi-enerji-seti-5li': ('Kırmızı Enerji Seti', 'Çilek ve elmayla kırmızı bir enerji molası.'),
    'drynex-sari-gunes-seti-5li': ('Sarı Güneş Seti', 'Muz ve mango: tatlı, tropik ve doyurucu.'),
    'drynex-tropikal-esinti-seti-5li': ('Tropikal Esinti Seti', 'Mango, portakal ve muz bir arada.'),
    'freeze-dried-meyve-5li-set-2-elma-2-portakal-1-cilek-detoks-seti': ('Detoks Seti', 'Elma, portakal ve çilekle hafif bir başlangıç.'),
    'freeze-dried-dondurularak-kurutulmus-meyve-5li-set-1-cilek-1-mango-1-portakal-1-elma-1-muz': ('Tadım Seti', 'Beş meyvenin hepsinden birer paket: favorinizi bulun.'),
}


def suf(n):
    return {3: 'lü', 4: 'lü', 5: 'li', 10: 'lu', 1: 'li'}.get(n, 'li')


def money_key(v):
    return round(float(v), 2) if v else 0


def build_items():
    raw = json.load(open(os.path.join(SRC, 'products.json')))
    items = []
    for p in raw:
        slug, name = p['slug'], p['name'].strip()
        price, disc = money_key(p['price']), money_key(p.get('disc'))
        pr, cmp_ = (disc, price) if disc and disc < price else (price, 0)
        cs = counts(name)
        fr = [k for k in ORDER if k in cs]
        it = dict(handle=slug, url=f'https://drynex.com.tr/{slug}', imgs=p['imgs'], p=pr, c=cmp_, av=True, created='2025-01-01', tg=[], v=0)
        if slug.startswith('dondurularak-kurutulmus-'):
            k = slug.rsplit('-', 1)[1]
            f = FRUITS[k]
            it.update(id=k, t=f['t'], sub='20 g · 1 paket', k='pouch', kl='Tekli paket', fruit=f['t'], fk=k, col=['meyveler'], qty=1,
                      d=[f"Drynex {f['t'].lower()}, freeze dry (dondurarak kurutma) yöntemiyle kurutulmuş %100 meyvedir. {f['line']}",
                         'Önce çok düşük sıcaklıkta dondurulur, ardından vakum altında içindeki su buhar olarak ayrılır. Yüksek ısı görmediği için rengi, aroması ve besin değeri büyük ölçüde korunur.',
                         'İlave şeker ve katkı maddesi içermez. Okulda, sporda, yolda ve işte; çantada taşınabilen hafif bir atıştırmalık.'])
            it['tg'] = ['cok-satan'] if k in ('cilek', 'mango') else []
        elif re.search(r'-(5|10)-adet$', slug):
            n = int(re.search(r'-(5|10)-adet$', slug).group(1))
            k = fruits_in(name)[0]
            f = FRUITS[k]
            it.update(id=f'{k}-{n}li', t=f"{f['t']} {n}’{suf(n)} Paket", sub=f'{n} × 20 g', k='pouch', kl=f'{n}’{suf(n)} paket', fruit=f['t'], fk=k,
                      col=['paketler'], qty=n,
                      d=[f"{n} adet Drynex {f['t'].lower()} (20 g). Evde, ofiste ve çantada her zaman bir paket bulunsun diye avantajlı fiyatla.",
                         f"{f['line']} Freeze dry yöntemiyle kurutulur; ilave şeker ve katkı maddesi içermez."])
            it['tg'] = ['avantajli'] + (['cok-satan'] if n == 5 and k in ('cilek', 'mango', 'portakal') else [])
        else:
            nm, line = SET_NAMES.get(slug, (None, None))
            total = sum(cs.values())
            parts = ', '.join(f"{cs[k]} {FRUITS[k]['t']}" if cs[k] > 1 or total == 5 and len(cs) < 5 else FRUITS[k]['t'] for k in fr)
            if not nm:
                nm = f"{total}’{suf(total)} Set: " + ', '.join((f"{cs[k]} " if total == 5 and len(cs) < 5 else '') + FRUITS[k]['t'] for k in fr)
                if total == 5 and len(cs) == 5:
                    nm = 'Beşi Bir Arada Seti'
            sub = f"{total} × 20 g · {parts}"
            if not line:
                line = f"{' · '.join(FRUITS[k]['t'] for k in fr)}: her biri ayrı paketlerde."
            it.update(id=None, t=nm, sub=sub, k='set', kl=f'{total}’{suf(total)} set', fruit='', fk=fr[0], fks=fr, mix=cs, col=['setler'], qty=total,
                      d=[f"{line} Drynex {total}’{suf(total)} set; {parts.lower()} paketlerinden oluşur (her paket 20 g).",
                         'Tüm meyveler freeze dry yöntemiyle dondurularak kurutulur; ilave şeker ve katkı maddesi içermez. Sporcular, öğrenciler ve sağlıklı atıştırmalık arayanlar için pratik bir set.'])
            it['tg'] = ['avantajli'] + (['yeni'] if total in (3, 4) else [])
            base = slug_id(nm if slug in SET_NAMES else f"set-{'-'.join(fr)}-{total}")
            if slug not in SET_NAMES and total == 5:
                base = slug_id('set-' + '-'.join(f'{cs[k]}{k}' for k in fr))
            it['id'] = base
        if it['c']:
            it['tg'] = it['tg'] + ['indirim']
        items.append(it)
    # aynı kimlik iki kez çıkarsa (ör. adı aynı set) sona sayı ekle
    seen = {}
    for it in items:
        if it['id'] in seen:
            seen[it['id']] += 1
            it['id'] += f"-{seen[it['id']]}"
        else:
            seen[it['id']] = 1
    rank = {'pouch': 0, 'set': 1}
    items.sort(key=lambda i: (rank[i['k']], i['qty'] if i['k'] == 'pouch' else -i['qty'], ORDER.index(i['fk']), i['t']))
    return items


def slug_id(s):
    tr = str.maketrans('çğıöşüÇĞİÖŞÜ’', 'cgiosuCGIOSU-')
    s = s.translate(tr).lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


# ------------------------------------------------------------------ yazı tipleri
def F(size, w='700'):
    for f in [f'general-sans-{w}.ttf', 'GeneralSans-Bold.ttf']:
        p = os.path.join(FONTS, f)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    fb = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if w >= '600' else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    return ImageFont.truetype(fb, size)


# ------------------------------------------------------------------ ön yüz: rozet silme + kesim
def badge_disc(im):
    """Sağ alttaki kırmızı 'x5' rozetinin çemberi (cx, cy, r) piksel cinsinden."""
    a = np.asarray(im.convert('RGB')).astype(np.int16)
    H, W = a.shape[:2]
    red = (a[..., 0] > 170) & (a[..., 1] < 80) & (a[..., 2] < 90)
    red[:, :int(W * .55)] = False
    red[:int(H * .55)] = False
    lab, n = nd.label(red)
    if not n:
        return None
    sizes = nd.sum(red, lab, range(1, n + 1))
    m = lab == 1 + int(np.argmax(sizes))
    ys, xs = np.where(m)
    cx, cy = xs.mean(), ys.mean()
    r = max(xs.max() - xs.min(), ys.max() - ys.min()) / 2
    return cx, cy, r * 1.1 + 6


def front_texture(k):
    im = Image.open(orig(FRUITS[k]['front'])).convert('RGB')
    disc = badge_disc(im)
    a = np.asarray(im).copy()
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    if disc:
        cx, cy, r = disc
        inside = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
        a[inside] = 255
    cut = cutout(Image.fromarray(a))
    # kesim kutusunun görüntüdeki yeri: rozet alanını paketin kendi pikselleriyle doldur
    bb = Image.fromarray(a).convert('RGB')
    ca = np.asarray(cut).copy()
    if disc:
        # kesimin sol üst köşesini bul (kesim, convex hull kutusunun kırpımıdır)
        A = np.asarray(bb).astype(np.int16)
        mn = A.min(2)
        ys, xs = np.where(mn < 242)
        # kutunun gerçek konumu: cut boyutu ve sol/üst sınır
        x0 = xs.min(); y0 = ys.min()
        ch, cw = ca.shape[:2]
        yy2, xx2 = np.mgrid[0:ch, 0:cw]
        ins = ((xx2 + x0 - cx) ** 2 + (yy2 + y0 - cy) ** 2) <= (r + 6) ** 2
        ok = (~ins) & (ca[..., 3] > 200)
        # rozetin örttüğü sağ alt köşe: paketin sol alt köşesinin aynası (alt şerit ve zemin simetrik)
        A3 = ca[..., :3].astype(np.float32)
        sm = A3[:, ::-1].copy()
        # aynadaki ince yazıları sil (gri kapanış: koyu ince çizgiler kaybolur, büyük renk alanları kalır)
        for c_ in range(3):
            sm[..., c_] = nd.grey_closing(sm[..., c_], size=(15, 15))
        sm = nd.gaussian_filter(sm, (2, 2, 0))
        # kenarı yumuşak geçiş
        dist = np.sqrt((xx2 + x0 - cx) ** 2 + (yy2 + y0 - cy) ** 2)
        w8 = np.clip((r + 6 - dist) / 18, 0, 1)[..., None]
        ca[..., :3] = (ca[..., :3].astype(np.float32) * (1 - w8) + sm * w8).astype(np.uint8)
    cut = Image.fromarray(ca)
    return cut


# ------------------------------------------------------------------ arka yüz (çizim)
def logo_rgba():
    lg = Image.open(os.path.join(SRC, 'theme', '53efaa1b-1552-4534-b412-25f9c452fe7c.webp')).convert('RGB')
    a = np.asarray(lg).astype(np.float32)
    # beyaz zemin → saydam (renkten beyazı çıkar)
    alpha = np.clip((255 - a.min(2)) * 1.6, 0, 255)
    alpha[alpha < 18] = 0
    rgb = np.clip((a - (255 - alpha[..., None])) / np.maximum(alpha[..., None] / 255, 1e-3), 0, 255)
    out = np.dstack([rgb, alpha]).astype(np.uint8)
    im = Image.fromarray(out, 'RGBA')
    return im.crop(im.getbbox())


ICONS = [('Doğada', 'Outdoors'), ('Yolda', 'On the road'), ('İşte', 'At work'), ('Sporda', 'Sports'), ('Sinemada', 'At the cinema'), ('Okulda', 'At school')]


def back_texture(k, front):
    """Ön yüzle aynı silüette arka yüz. 3D'de arkadan bakınca doku aynalandığı için sonda aynalanır."""
    f = FRUITS[k]
    W, H = front.size
    S = 2
    im = Image.new('RGB', (W * S, H * S), (250, 249, 246))
    d = ImageDraw.Draw(im)
    # üst şerit: ön yüzdeki ikon şeridi aynen (kaynak fotoğraftan)
    top = int(H * .16)
    strip = front.convert('RGB').crop((0, 0, W, top)).resize((W * S, top * S), Image.LANCZOS)
    im.paste(strip, (0, 0))
    X0, X1 = int(W * S * .1), int(W * S * .9)
    y = int(H * S * .2)
    lg = logo_rgba()
    lw = int(W * S * .5)
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    im.paste(lg, ((W * S - lw) // 2, y), lg)
    y += lg.height + int(H * S * .015)
    red = (178, 34, 40)
    ft = F(int(W * S * .052), '700')
    txt = f"DONDURULARAK KURUTULMUŞ {f['t'].upper()}"
    while d.textlength(txt, font=ft) > X1 - X0:
        ft = F(ft.size - 2, '700')
    d.text(((W * S - d.textlength(txt, font=ft)) / 2, y), txt, font=ft, fill=red)
    y += int(ft.size * 1.7)
    ink = (44, 34, 30)
    f1 = F(int(W * S * .036), '600')
    f2 = F(int(W * S * .033), '400')

    def para(title, body, y):
        d.text((X0, y), title, font=f1, fill=ink)
        y += int(f1.size * 1.35)
        words, line = body.split(), ''
        for w_ in words:
            t = (line + ' ' + w_).strip()
            if d.textlength(t, font=f2) > X1 - X0 and line:
                d.text((X0, y), line, font=f2, fill=(80, 70, 64)); y += int(f2.size * 1.38); line = w_
            else:
                line = t
        d.text((X0, y), line, font=f2, fill=(80, 70, 64))
        return y + int(f2.size * 1.9)

    y = para('İçindekiler', f"%100 {f['t'].lower()}. İlave şeker, koruyucu ve katkı maddesi içermez.", y)
    y = para('Freeze dry nedir?', 'Meyve önce dondurulur, ardından vakum altında içindeki su buhar olarak ayrılır. Yüksek ısı görmediği için rengi, aroması ve besin değeri büyük ölçüde korunur.', y)
    y = para('Saklama', 'Serin ve kuru yerde saklayınız. Açtıktan sonra kilidi kapatıp kısa sürede tüketiniz.', y)
    # rozetler
    y += int(H * S * .005)
    chips = ['%100 meyve', 'Şeker ilavesiz', 'Katkısız']
    fc = F(int(W * S * .03), '600')
    cw = [d.textlength(c, font=fc) + fc.size * 1.6 for c in chips]
    gap = fc.size * .6
    x = (W * S - sum(cw) - gap * (len(chips) - 1)) / 2
    for c, w_ in zip(chips, cw):
        d.rounded_rectangle((x, y, x + w_, y + fc.size * 2), radius=fc.size, outline=red, width=max(2, S * 2))
        d.text((x + fc.size * .8, y + fc.size * .42), c, font=fc, fill=red)
        x += w_ + gap
    y += int(fc.size * 3.2)
    # net ağırlık + barkod benzeri alan + üretici
    fn = F(int(W * S * .05), '700')
    d.text((X0, H * S * .86), 'Net 20 g', font=fn, fill=ink)
    bx, by = X1 - int(W * S * .3), int(H * S * .845)
    rnd = np.random.default_rng(len(k) * 7)
    xx = bx
    while xx < X1:
        w_ = int(rnd.integers(1, 4)) * S
        d.rectangle((xx, by, xx + w_ - 1, by + int(H * S * .07)), fill=(30, 30, 30))
        xx += w_ + int(rnd.integers(1, 4)) * S
    fs = F(int(W * S * .024), '400')
    d.text((X0, H * S * .935), 'drynex.com.tr · Türkiye’de paketlenmiştir', font=fs, fill=(110, 100, 94))
    im = im.resize((W, H), Image.LANCZOS)
    # hafif silindirik gölge
    u = np.linspace(-1, 1, W)
    shade = (0.9 + 0.1 * (1 - np.abs(u) ** 2))[None, :, None]
    arr = (np.asarray(im).astype(np.float32) * shade).clip(0, 255).astype(np.uint8)
    out = Image.fromarray(arr)
    out.putalpha(front.split()[3])
    return out.transpose(Image.FLIP_LEFT_RIGHT)


def write_textures():
    os.makedirs(P('tex'), exist_ok=True)
    os.makedirs(os.path.join(ROOT, 'tools', '.cache', 'tex'), exist_ok=True)
    info = {}
    for k in ORDER:
        cut = front_texture(k)
        ar = cut.size[0] / cut.size[1]
        Wt = 1024
        front = cut.resize((Wt, int(Wt / ar)), Image.LANCZOS)
        fs = solid_face(front)
        bk = back_texture(k, fs)
        fs.save(os.path.join(ROOT, 'tools', '.cache', 'tex', f'{k}-f.png'))
        bk.save(os.path.join(ROOT, 'tools', '.cache', 'tex', f'{k}-b.png'))
        tex = {'f': data_uri(fs, 88), 'b': data_uri(bk, 86), 'k': 'pouch', 'a': round(ar, 4), 'c': '#f4f2ee'}
        with open(P('tex', f'{k}.js'), 'w') as fh:
            fh.write(f'(window.SADEF_TEX=window.SADEF_TEX||{{}})[{json.dumps(k)}]={json.dumps(tex)};\n')
        cut.save(os.path.join(ROOT, 'tools', '.cache', 'tex', f'{k}-cut.png'))
        info[k] = dict(ar=round(ar, 4))
    print('dokular yazıldı:', ', '.join(ORDER))
    return info


# ------------------------------------------------------------------ görseller
def scene_bg(k, it):
    """Ürün sahnesi: meyvenin yaşam fotoğrafı çok bulanık + meyve rengine çekilmiş."""
    f = FRUITS[k]
    life = LIFE.get(k)
    S = 1400
    c = np.array([int(f['col'][i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    if life and os.path.exists(orig(life)):
        ph = Image.open(orig(life)).convert('RGB')
        w, h = ph.size
        s = min(w, h)
        ph = ph.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)).resize((S, S), Image.LANCZOS)
        ph = ph.filter(ImageFilter.GaussianBlur(38))
        a = np.asarray(ph).astype(np.float32)
        a = a * .55 + c * .45
    else:
        a = np.ones((S, S, 3), np.float32) * c
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    r = np.hypot(xx - .55, (yy - .5) * 1.1)
    a *= (1.1 - r * .42)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# her meyvenin sahnesi için yaşam fotoğrafı
LIFE = {'cilek': 'f306e5e5-2f11-4a4d-9d22-37f16194430b', 'elma': '62635383-ca92-4568-83a4-1bf3a0b7e4f9',
        'mango': 'a0ec6881-dead-4de3-94eb-e0cfbed1e2b0', 'muz': '415c372c-40c6-4b51-9325-d249e62602ea',
        'portakal': '0a8fadf8-520f-44fc-9841-fa8835265014'}


def is_image(path):
    try:
        Image.open(path).size
        return True
    except Exception:
        return False


def process_images(items, texinfo):
    cuts = {k: Image.open(os.path.join(ROOT, 'tools', '.cache', 'tex', f'{k}-cut.png')) for k in ORDER}
    bgs = {}
    for it in items:
        d = P('img', 'p', it['id'])
        os.makedirs(d, exist_ok=True)
        srcs = [i for i in it['imgs'] if is_image(orig(i))]
        # tekli paketlerde: önce temiz paket fotoğrafı (ikinci kare), sonra sahneler, en sonda afiş
        if it['k'] == 'pouch' and it['qty'] == 1 and len(srcs) > 2:
            srcs = [srcs[1]] + srcs[2:] + [srcs[0]]
        n = 0
        for i, s in enumerate(srcs):
            im = Image.open(orig(s)).convert('RGB')
            save_webp(im, os.path.join(d, f'{i}.webp'), 1200, 82)
            save_webp(im, os.path.join(d, f'{i}-s.webp'), 520, 78)
            n += 1
        it['n'] = n
        it['ni'] = -1
        k = it['fk']
        if it['k'] == 'pouch':
            it['tx'] = k
            it['ar'] = texinfo[k]['ar']
            c = cuts[k].copy(); c.thumbnail((900, 900), Image.LANCZOS); c.save(os.path.join(d, 'cut.webp'), 'WEBP', quality=84, method=6)
            c = cuts[k].copy(); c.thumbnail((420, 420), Image.LANCZOS); c.save(os.path.join(d, 'cut-s.webp'), 'WEBP', quality=80, method=6)
        if k not in bgs:
            bgs[k] = scene_bg(k, it)
        src = bgs[k]
        src.save(os.path.join(d, 'bg.webp'), 'WEBP', quality=80, method=6)
        s2 = src.copy(); s2.thumbnail((640, 640), Image.LANCZOS); s2.save(os.path.join(d, 'bg-s.webp'), 'WEBP', quality=76, method=6)
        src.resize((48, 48), Image.BOX).filter(ImageFilter.GaussianBlur(4)).save(os.path.join(d, 'bgb.webp'), 'WEBP', quality=90)
        it['bgc'], it['bgl'] = theme_color(src)
        it['col_hex'] = FRUITS[k]['col']
    print('ürün görselleri hazır')


def site_assets():
    d = P('img', 'site')
    os.makedirs(d, exist_ok=True)
    lg = logo_rgba()
    lg.save(os.path.join(d, 'drynex-logo.png'))
    w = 600
    lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS).save(os.path.join(d, 'drynex-logo.webp'), 'WEBP', quality=92)
    # koyu zemin için açık logo: lacivert kısımlar beyaza çekilir, altın korunur
    a = np.asarray(lg).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3]
    sat = rgb.max(-1) - rgb.min(-1)
    navy = (rgb[..., 2] > rgb[..., 0] + 8) | ((sat < 40) & (rgb.max(-1) < 140))
    out = rgb.copy(); out[navy] = [255, 255, 255]
    lw = Image.fromarray(np.dstack([out, al]).clip(0, 255).astype(np.uint8), 'RGBA')
    lw.resize((w, int(lw.height * w / lw.width)), Image.LANCZOS).save(os.path.join(d, 'drynex-logo-w.webp'), 'WEBP', quality=92)
    # favicon: X işareti (logonun son harfi)
    x = lg.crop((int(lg.width * .78), 0, lg.width, lg.height))
    fav = Image.new('RGBA', (128, 128), (255, 255, 255, 0))
    x.thumbnail((112, 112), Image.LANCZOS)
    fav.paste(x, ((128 - x.width) // 2, (128 - x.height) // 2), x)
    fav.save(os.path.join(d, 'favicon.png'))
    # yaşam fotoğrafları (anasayfa bölümleri)
    life = {
        'okulda': '18b81390-0f94-4c9f-8dee-df3ebeaa25bf', 'sporda': '95c0356a-a140-4fcd-9bbf-319cc88abfa5',
        'dogada': '166cf79c-7f68-4263-944e-5a1dbae57b42', 'mutfak': 'f306e5e5-2f11-4a4d-9d22-37f16194430b',
        'aksam': 'a0ec6881-dead-4de3-94eb-e0cfbed1e2b0', 'kahvalti': '415c372c-40c6-4b51-9325-d249e62602ea',
        'hayat': '310d553e-6920-45a1-8bc6-c0ec39af9f29',
    }
    for n, i in life.items():
        if os.path.exists(orig(i)) and is_image(orig(i)):
            im = Image.open(orig(i)).convert('RGB')
            g = np.asarray(im.convert('L'))
            rows = np.where((g < 245).mean(1) > .05)[0]          # beyaz şeritleri kırp
            im = im.crop((0, int(rows[0]), im.width, int(rows[-1]) + 1))
            im = im.crop((0, 0, im.width, int(im.height * .94)))  # sağ alttaki üretim işaretini kırp
            save_webp(im, os.path.join(d, f'{n}.webp'), 1400, 80)
    # anasayfa sahnesi (1672×941)
    # renkli niş duvarı (kullanıcının gönderdiği sahne); yoksa eski mavi kaide sahnesi
    hs = P('tools', '.cache', 'src', 'hero-niche.png')
    if not os.path.exists(hs):
        hs = P('tools', '.cache', 'src', 'hero-stage.webp')
    if os.path.exists(hs):
        im = Image.open(hs).convert('RGB')
        im.save(os.path.join(d, 'hero-stage.webp'), 'WEBP', quality=88)
        im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(os.path.join(d, 'hero-stage-s.webp'), 'WEBP', quality=82)
        # kenarlardan genişletilmiş hâli: geniş/kısa/uzun ekranlarda boş şerit kalmaz (tools/stage_ext.py)
        from stage_ext import extend, extend_wall
        (extend_wall if 'niche' in hs else extend)(im).save(os.path.join(d, 'hero-stage-x.webp'), 'WEBP', quality=84)
    # menü meyve ikonları (poşet dokularından; tex/ yazıldıktan sonra)
    if all(os.path.exists(P('tex', f'{k}.js')) for k in ('cilek', 'mango', 'elma', 'muz', 'portakal')):
        from fruit_icons import make as fruit_icons
        fruit_icons(P())
    print('site görselleri hazır')


COLLECTIONS = {'meyveler': 'Tekli paketler', 'paketler': '5’li ve 10’lu paketler', 'setler': 'Karışık setler'}


def write_data(items):
    keep = ['id', 't', 'sub', 'b', 'k', 'kl', 'fruit', 'fk', 'fks', 'mix', 'qty', 'p', 'c', 'v', 'av', 'col', 'tg', 'd', 'n', 'ni', 'ar',
            'col_hex', 'created', 'bgc', 'bgl', 'tx']
    for it in items:
        it['b'] = 'Drynex'
    out = [{k: it.get(k) for k in keep if it.get(k) not in (None, '', [])} for it in items]
    fruits = {k: dict(t=FRUITS[k]['t'], col=FRUITS[k]['col'], dark=FRUITS[k]['dark'], line=FRUITS[k]['line']) for k in ORDER}
    js = ('/* Otomatik üretildi: tools/build.py — elle düzenlemeyin. */\n'
          f'window.SADEF_DATA={json.dumps({"products": out, "collections": COLLECTIONS, "fruits": fruits, "shop": ""}, ensure_ascii=False)};\n')
    open(P('js', 'data.js'), 'w', encoding='utf-8').write(js)
    cols = {h: {'title': t, 'handles': [i['handle'] for i in items if h in i['col']]} for h, t in COLLECTIONS.items()}
    json.dump({'items': items, 'collections': cols, 'fruits': FRUITS, 'order': ORDER}, open(P('tools', 'catalog.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=0)
    print(f'js/data.js yazıldı ({len(out)} ürün)')


def main():
    items = build_items()
    if '--pages' not in sys.argv:
        texinfo = write_textures()
        site_assets()
        process_images(items, texinfo)
        write_data(items)
    import pages
    cat = json.load(open(P('tools', 'catalog.json'), encoding='utf-8'))
    pages.build(ROOT, cat['items'], cat['collections'])


if __name__ == '__main__':
    main()
