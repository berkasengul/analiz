#!/usr/bin/env python3
"""
Sadef Gıda mağaza sitesi — veri ve görsel üretimi.

shop.sadefgida.com (Shopify) üzerinden ürünleri, fiyatları, koleksiyonları ve
görselleri çeker; siteye gereken her şeyi üretir:

  js/data.js            ürün kataloğu (fiyat, indirim, koleksiyon, açıklama…)
  img/p/<ürün>/         galeri görselleri (webp) + paket kesimi (cut.webp)
  tex/<ürün>.js         3D paket dokuları: ön yüz + besin değerli arka yüz
  urun/<ürün>.html      her ürün için ayrı, SEO uyumlu sayfa  (pages.py)
  index.html, magaza.html, … (pages.py)

Kullanım:
  python3 tools/build.py            # veriyi yenile + eksik görselleri üret + sayfaları yaz
  python3 tools/build.py --pages    # sadece sayfaları yeniden yaz (internet gerekmez)

Gereken: Python 3.9+, Pillow, numpy, scipy, curl.
"""
import base64, io, json, os, re, subprocess, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'tools', '.cache')
SHOP = 'https://shop.sadefgida.com'
UA = 'Mozilla/5.0 (SadefSiteBuild)'


def P(*a):
    return os.path.join(ROOT, *a)


def curl(url, out=None):
    args = ['curl', '-sfL', '-A', UA, '--retry', '3', url]
    if out:
        subprocess.run(args + ['-o', out], check=True)
        return out
    return subprocess.run(args, check=True, capture_output=True).stdout


# ---------------------------------------------------------------- yardımcılar
TR = str.maketrans('çğıöşüÇĞİÖŞÜâîû', 'cgiosuCGIOSUaiu')


def slugify(s):
    s = unicodedata.normalize('NFC', s).replace('i̇', 'i').translate(TR)
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    s = re.sub(r"[’']", '', s.lower())
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def clean_title(t):
    t = unicodedata.normalize('NFC', t).replace('İ', 'İ').strip()
    fixes = {'Mago,': 'Mango,', 'Donduralarak': 'Dondurularak', 'Şerlemesi': 'Şekerlemesi', '  ': ' '}
    for a, b in fixes.items():
        t = t.replace(a, b)
    t = re.sub(r'\s+Fruwy$', '', t)
    return t


def text_of(html):
    html = re.sub(r'<br\s*/?>', '\n', html or '')
    html = re.sub(r'</(p|div|h\d|li)>', '\n', html)
    t = re.sub(r'<[^>]+>', '', html)
    t = t.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&#39;', "'").replace('&quot;', '"')
    return [l.strip() for l in t.split('\n') if l.strip()]


def kind_of(title, brand):
    t = title.lower()
    if re.search(r"paket|lansman|tanışma|\d+\s*'\s*l[iıuü]", t):
        return 'set'
    if 'kova' in t:
        return 'kova'
    if 'şerit' in t:
        return 'stick'
    return 'pouch'


def fruit_of(title):
    t = title.lower()
    for k, v in [('trabzon', 'Trabzon Hurması'), ('ejder', 'Ejder Meyvesi'), ('dilim çilek', 'Dilim Çilek'),
                 ('muz ve çilek', 'Muz ve Çilek'), ('muz çilek', 'Muz ve Çilek'), ('sebze', 'Sebze Mix'),
                 ('hindistan', 'Hindistan Cevizi'), ('elma ve tarçın', 'Elma ve Tarçın'),
                 ('ahududu', 'Ahududu'), ('böğürtlen', 'Böğürtlen'), ('çilek', 'Çilek'), ('mango', 'Mango'),
                 ('muz', 'Muz'), ('incir', 'İncir'), ('i̇ncir', 'İncir'), ('elma', 'Elma'), ('kayısı', 'Kayısı'),
                 ('portakal', 'Portakal'), ('mandalina', 'Mandalina'), ('şeftali', 'Şeftali'), ('ananas', 'Ananas'),
                 ('vişne', 'Vişne')]:
        if k in t:
            return v
    return ''


# ---------------------------------------------------------------- veri
def fetch_data():
    os.makedirs(CACHE, exist_ok=True)
    prods = []
    for page in range(1, 6):
        d = json.loads(curl(f'{SHOP}/products.json?limit=250&page={page}'))['products']
        if not d:
            break
        prods += d
    cols = json.loads(curl(f'{SHOP}/collections.json?limit=250'))['collections']
    colmap = {}
    for c in cols:
        hs = [p['handle'] for p in json.loads(curl(f"{SHOP}/collections/{c['handle']}/products.json?limit=250"))['products']]
        colmap[c['handle']] = {'title': c['title'], 'handles': hs}
    json.dump({'products': prods, 'collections': colmap}, open(os.path.join(CACHE, 'shop.json'), 'w'), ensure_ascii=False)
    print(f'{len(prods)} ürün, {len(colmap)} koleksiyon çekildi')


def load_data():
    return json.load(open(os.path.join(CACHE, 'shop.json')))


# ---------------------------------------------------------------- görseller
def raw_path(src):
    name = re.sub(r'[^A-Za-z0-9_.-]', '_', src.split('/')[-1].split('?')[0])
    ver = re.search(r'v=(\d+)', src)
    return os.path.join(CACHE, 'raw', f"{ver.group(1) if ver else '0'}_{name}")


def download_images(items):
    os.makedirs(os.path.join(CACHE, 'raw'), exist_ok=True)
    jobs = []
    for it in items:
        for src in it['srcs']:
            out = raw_path(src)
            if not os.path.exists(out):
                jobs.append((src + ('&' if '?' in src else '?') + 'width=1400', out))
    with ThreadPoolExecutor(10) as ex:
        list(ex.map(lambda j: curl(*j), jobs))
    print(f'{len(jobs)} yeni görsel indirildi')


def save_webp(im, path, maxside, q=80):
    im = im.copy()
    im.thumbnail((maxside, maxside), Image.LANCZOS)
    im.save(path, 'WEBP', quality=q, method=6)
    return im.size


def cutout(im, thr=242):
    """Beyaz zemin üzerindeki paketi keser: kenara bağlı beyaz alanlar zemin sayılır."""
    a = np.asarray(im.convert('RGB')).astype(np.int16)
    mn, mx = a.min(2), a.max(2)
    bgish = (mn >= thr) & ((mx - mn) < 14)
    lab, _ = nd.label(bgish)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fg = ~np.isin(lab, list(border))
    fg = nd.binary_opening(fg, iterations=2)
    lab2, n2 = nd.label(fg)
    if n2 > 1:
        sizes = nd.sum(fg, lab2, range(1, n2 + 1))
        fg = lab2 == 1 + int(np.argmax(sizes))
    fg = nd.binary_fill_holes(fg)
    ys, xs = np.where(fg)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    alpha = Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))
    rgba = im.convert('RGB').copy()
    rgba.putalpha(alpha)
    return rgba.crop(box)


def pack_color(cut):
    """Paketin zemin rengi: kenarlara yakın, orta yükseklikteki şeritlerin medyanı."""
    a = np.asarray(cut).astype(np.int16)
    h, w = a.shape[:2]
    band = np.concatenate([a[int(h * .35):int(h * .7), int(w * .05):int(w * .12)].reshape(-1, 4),
                           a[int(h * .35):int(h * .7), int(w * .88):int(w * .95)].reshape(-1, 4)])
    band = band[band[:, 3] > 200][:, :3]
    c = np.median(band, 0).astype(int)
    return '#%02x%02x%02x' % tuple(c)


def hex2rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def font(size, bold=True):
    for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def back_face(front, info, color, brand, title):
    """Paketin arka yüzü: aynalanmış silüet + üst bant + ürünün besin değeri kartı."""
    # Arkadan bakıldığında doku yatay aynalanır: önce "arkadan görünüşü" kurup en sonda aynalıyoruz,
    # böylece silüet ön yüzle birebir çakışır ve yazılar arkadan doğru okunur.
    W, H = front.size
    mir = front.transpose(Image.FLIP_LEFT_RIGHT)
    alpha = mir.split()[3]
    rgb = hex2rgb(color)
    back = Image.new('RGBA', (W, H), rgb + (255,))
    top = int(H * (0.085 if brand == 'Melmond' else 0.06))
    back.paste(front.convert('RGB').crop((0, 0, W, top)), (0, 0))
    area = (0, top, W, H)
    aw, ah = area[2] - area[0], area[3] - area[1]
    if info is not None:
        iw, ih = info.size
        s = max(aw / iw, ah / ih) * 1.0
        card = info.convert('RGB').resize((int(iw * s), int(ih * s)), Image.LANCZOS)
        ox = (card.size[0] - aw) // 2
        oy = 0 if card.size[1] - ah < 40 else int((card.size[1] - ah) * 0.35)
        back.paste(card.crop((ox, oy, ox + aw, oy + ah)), (area[0], area[1]))
    else:
        d = ImageDraw.Draw(back)
        lum = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]
        ink = (255, 255, 255) if lum < 170 else (40, 26, 20)
        logo_file = P('img', 'site', 'melmond-logo.png' if brand == 'Melmond' else 'fruwy-logo.png')
        if os.path.exists(logo_file):
            lg = Image.open(logo_file).convert('RGBA')
            lw = int(W * 0.56)
            lg = lg.resize((lw, int(lg.size[1] * lw / lg.size[0])), Image.LANCZOS)
            r, g, b, a = lg.split()
            solid = Image.new('RGBA', lg.size, ink + (255,))
            solid.putalpha(a)
            back.alpha_composite(solid, ((W - lw) // 2, int(H * 0.2)))
        words, lines, cur = title.split(), [], ''
        f = font(int(W * 0.062))
        for w_ in words:
            t = (cur + ' ' + w_).strip()
            if d.textlength(t, font=f) > W * 0.78 and cur:
                lines.append(cur); cur = w_
            else:
                cur = t
        lines.append(cur)
        y = int(H * 0.42)
        for ln in lines:
            d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=ink)
            y += int(W * 0.085)
        f2 = font(int(W * 0.036), bold=False)
        extra = ['Gerçek meyve, seçkin çikolata.'] if brand == 'Melmond' else ['%100 meyve · Dondurularak kurutulmuş']
        for ln in extra + ['Serin ve kuru yerde saklayınız.', 'Sadef Gıda · Köşk / AYDIN']:
            y += int(W * 0.02)
            d.text(((W - d.textlength(ln, font=f2)) / 2, y), ln, font=f2, fill=ink)
            y += int(W * 0.05)
    # hafif silindirik gölgelendirme
    u = np.linspace(-1, 1, W)
    shade = (0.86 + 0.14 * (1 - np.abs(u) ** 2))[None, :, None]
    arr = (np.asarray(back.convert('RGB')).astype(np.float32) * shade).clip(0, 255).astype(np.uint8)
    out = Image.fromarray(arr)
    out.putalpha(alpha)
    return out.transpose(Image.FLIP_LEFT_RIGHT)


def kova_face(cut, color):
    """Kova gövdesi için opak doku: kesimin dışını paket rengiyle doldurur, kenarlardan biraz içeri alır."""
    W, H = cut.size
    bg = Image.new('RGBA', (W, H), hex2rgb(color) + (255,))
    bg.alpha_composite(cut)
    ix = int(W * 0.012)
    return bg.crop((ix, 0, W - ix, H)).convert('RGB')


def solid_face(im, radius=0.03):
    """Poşet dokusunu opak yapar: fotoğraf kesimindeki boşlukları (alt köşe, yan kenar) en yakın
    paket pikseliyle doldurur; dış hatta yalnızca hafif yuvarlatılmış köşe bırakır."""
    a = np.asarray(im.convert('RGBA'))
    W, H = im.size
    m = nd.binary_erosion(a[..., 3] > 200, iterations=3)
    idx = nd.distance_transform_edt(~m, return_distances=False, return_indices=True)
    rgb = a[..., :3][idx[0], idx[1]]
    S = 4
    big = Image.new('L', (W * S, H * S), 0)
    r = int(W * radius * S)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, W * S - 1, H * S - 1), r, fill=255)
    out = Image.fromarray(rgb.astype(np.uint8))
    out.putalpha(big.resize((W, H), Image.LANCZOS))
    return out


def data_uri(im, q=84, fmt='WEBP'):
    b = io.BytesIO()
    im.save(b, fmt, quality=q, method=6)
    return f'data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}'


def info_index(brand, kind, n):
    if kind not in ('pouch',) or n < 4:
        return -1
    return 3 if brand == 'Melmond' else n - 1


def trlower(s):
    return s.replace('İ', 'i').replace('I', 'ı').lower()


def describe(title, brand, kind, fruit):
    """Mağazada açıklaması olmayan ürünler için türüne göre kısa, olgusal açıklama."""
    t = title.lower()
    choc = 'sütlü' if 'sütlü' in t else 'bitter' if 'bitter' in t else 'beyaz' if 'beyaz' in t else ''
    fl = trlower(fruit) if fruit else 'meyve'
    if kind == 'set':
        n = re.search(r"(\d+)\s*'?\s*l[iıuü]|(\d+) adet", t)
        n = (n.group(1) or n.group(2)) if n else ''
        if brand == 'Melmond':
            return [f"{n + ' ürünlük ' if n else ''}Melmond seçkisi tek pakette. Gerçek meyve ve seçkin çikolatanın çıtır uyumunu farklı çeşitlerle deneyin.",
                    'Paket içeriği ürün adında belirtilmiştir; tekli alıma göre avantajlı fiyatlıdır.']
        return [f"{n + ' ürünlük ' if n else ''}Fruwy seçkisi tek pakette. Dondurularak kurutulmuş meyvelerin doğal tadını ve çıtırlığını farklı çeşitlerle keşfedin.",
                'Paket içeriği ürün adında belirtilmiştir; tekli alıma göre avantajlı fiyatlıdır.']
    if brand == 'Fruwy':
        what = 'sebzeler (mısır, bezelye, havuç)' if 'sebze' in t else fl
        return [f"Fruwy {fruit or 'meyve'}, ileri freeze-dry (dondurarak kurutma) teknolojisiyle işlenir: {what} önce çok düşük sıcaklıkta dondurulur, ardından vakum ortamında içindeki su uzaklaştırılır.",
                'Yüksek ısıya maruz kalmadığı için rengi, aroması ve besin değeri büyük ölçüde korunur; hafif ve çıtır bir atıştırmalığa dönüşür.']
    if kind == 'stick':
        return [f"{(choc.capitalize() + ' çikolata') if choc else 'Çikolata'} kaplı {fl} şeritleri. Meyve ve çikolatanın pratik lezzeti.",
                'Melmond, Sadef Gıda\'nın çikolatalı meyve markasıdır.']
    if 'infüze' in t or 'şekerleme' in t:
        return [f"Sütlü çikolata kaplı {fl}. Yoğun meyve aroması ve çikolatanın kusursuz buluşması.",
                'Melmond, Sadef Gıda\'nın çikolatalı meyve markasıdır.']
    return [f"{(choc.capitalize() + ' çikolata') if choc else 'Çikolata'} ile kaplanmış freeze dried {fl} draje. Gerçek meyve ve seçkin çikolatanın çıtır uyumu.",
            'İçindeki meyve dondurularak kurutulduğu için çıtır kalır; çikolata ile birlikte hem hafif hem yoğun bir tat verir.']


def build_items(data):
    prods, cols = data['products'], data['collections']
    items, seen = [], set()
    by_fruit_desc = {}
    for p in prods:
        if p['vendor'] == 'Fruwy' and kind_of(clean_title(p['title']), 'Fruwy') == 'pouch':
            d = text_of(p['body_html'])
            if d and len(d[0]) < 90 and not d[0].endswith('.'):
                d = d[1:]
            if any(len(l) > 60 for l in d):
                by_fruit_desc[fruit_of(clean_title(p['title']))] = d
    for p in prods:
        title = clean_title(p['title'])
        brand = p['vendor']
        kind = kind_of(title, brand)
        m = re.match(r'(.*?)\s*\((.*)\)\s*$', title)
        name, sub = (m.group(1), m.group(2)) if m and kind != 'set' else (title, '')
        slug = slugify(name)
        if slug in seen:
            slug = slugify(title)
        seen.add(slug)
        v = p['variants'][0]
        fruit = fruit_of(title)
        desc = text_of(p['body_html'])
        if desc and len(desc[0]) < 90 and not desc[0].endswith('.'):
            desc = desc[1:]                       # ilk satır çoğunlukla ürün adının tekrarı
        if not desc and kind == 'kova' and fruit in by_fruit_desc:
            desc = by_fruit_desc[fruit]
        if not desc or (kind != 'set' and not any(len(l) > 60 for l in desc)):
            desc = describe(title, brand, kind, fruit)
        incol = [h for h, c in cols.items() if p['handle'] in c['handles']]
        srcs = [im['src'] for im in p['images']]
        items.append(dict(
            id=slug, handle=p['handle'], t=name, sub=sub, b=brand, k=kind, fruit=fruit,
            p=float(v['price']), c=float(v['compare_at_price']) if v.get('compare_at_price') and float(v['compare_at_price']) > float(v['price']) else 0,
            v=v['id'], av=bool(v.get('available', True)), col=incol, tg=[t for t in p['tags'] if t],
            d=desc, n=len(srcs), srcs=srcs, created=p['created_at'][:10],
        ))
    return items


def process_images(items):
    os.makedirs(P('tex'), exist_ok=True)
    def one(it):
        d = P('img', 'p', it['id'])
        os.makedirs(d, exist_ok=True)
        for i, src in enumerate(it['srcs']):
            big, small = os.path.join(d, f'{i}.webp'), os.path.join(d, f'{i}-s.webp')
            if not (os.path.exists(big) and os.path.exists(small)):
                im = Image.open(raw_path(src)).convert('RGB')
                save_webp(im, big, 1200, 80)
                save_webp(im, small, 520, 78)
        it['ni'] = info_index(it['b'], it['k'], it['n'])
        if it['k'] in ('pouch', 'stick', 'kova') and it['srcs']:
            im = Image.open(raw_path(it['srcs'][0]))
            cut = cutout(im)
            it['ar'] = round(cut.size[0] / cut.size[1], 4)
            it['col_hex'] = pack_color(cut)
            cpath = os.path.join(d, 'cut.webp')
            if not os.path.exists(cpath):
                c2 = cut.copy(); c2.thumbnail((900, 900), Image.LANCZOS); c2.save(cpath, 'WEBP', quality=82, method=6)
            c3 = cut.copy(); c3.thumbnail((420, 420), Image.LANCZOS); c3.save(os.path.join(d, 'cut-s.webp'), 'WEBP', quality=80, method=6)
            tpath = P('tex', f"{it['id']}.js")
            if not os.path.exists(tpath):
                if it['k'] == 'kova':
                    f = kova_face(cut, it['col_hex']); f.thumbnail((1024, 1024), Image.LANCZOS)
                    tex = {'f': data_uri(f, 86)}
                else:
                    front = cut.copy(); front = front.resize((1024, int(1024 / it['ar'])), Image.LANCZOS)
                    info = Image.open(raw_path(it['srcs'][it['ni']])) if it['ni'] >= 0 else None
                    back = back_face(front, info, it['col_hex'], it['b'], it['t'])
                    tex = {'f': data_uri(solid_face(front), 86), 'b': data_uri(solid_face(back), 86)}
                tex.update(k=it['k'], a=it['ar'], c=it['col_hex'])
                with open(tpath, 'w') as fh:
                    fh.write(f'(window.SADEF_TEX=window.SADEF_TEX||{{}})[{json.dumps(it["id"])}]={json.dumps(tex)};\n')
        return it['id']
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(one, items))
    # kova kapağındaki beyaz Fruwy logosu
    lg = Image.open(P('img', 'site', 'fruwy-logo.png')).convert('RGBA')
    white = Image.new('RGBA', lg.size, (255, 255, 255, 255)); white.putalpha(lg.split()[3])
    white.thumbnail((420, 420), Image.LANCZOS)
    b = io.BytesIO(); white.save(b, 'PNG', optimize=True)
    open(P('tex', '_brand.js'), 'w').write('(window.SADEF_TEX=window.SADEF_TEX||{})._fruwy=' + json.dumps('data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()) + ';\n')
    print('görseller ve dokular hazır')


def write_data(items, cols):
    keep = ['id', 't', 'sub', 'b', 'k', 'fruit', 'p', 'c', 'v', 'av', 'col', 'tg', 'd', 'n', 'ni', 'ar', 'col_hex', 'created', 'bgc', 'bgl']
    out = [{k: it.get(k) for k in keep if it.get(k) not in (None, '', [])} for it in items]
    colout = {h: c['title'] for h, c in cols.items() if c['handles']}
    js = ('/* Otomatik üretildi: tools/build.py — elle düzenlemeyin. */\n'
          f'window.SADEF_DATA={json.dumps({"products": out, "collections": colout, "shop": SHOP}, ensure_ascii=False)};\n')
    open(P('js', 'data.js'), 'w', encoding='utf-8').write(js)
    json.dump({'items': items, 'collections': cols}, open(os.path.join(ROOT, 'tools', 'catalog.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=0)
    print(f'js/data.js yazıldı ({len(out)} ürün)')


def main():
    pages_only = '--pages' in sys.argv
    if not pages_only:
        if '--nofetch' not in sys.argv:
            fetch_data()
        data = load_data()
        items = build_items(data)
        download_images(items)
        process_images(items)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import backdrop
        backdrop.make_all(items, ROOT)
        write_data(items, data['collections'])
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import pages
    cat = json.load(open(os.path.join(ROOT, 'tools', 'catalog.json'), encoding='utf-8'))
    pages.build(ROOT, cat['items'], cat['collections'])


if __name__ == '__main__':
    main()
