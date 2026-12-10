#!/usr/bin/env python3
"""
Pol's Freeze Fresh mağaza sitesi (demo) — veri ve görsel üretimi.

pols.com.tr'nin WooCommerce mağaza API'sinden (katalog modu) Freeze Fresh ürünlerini,
açıklamalarını ve paket fotoğraflarını çeker; siteye gereken her şeyi üretir:

  js/data.js            ürün kataloğu
  img/p/<ürün>/         galeri görselleri (webp) + paket kesimi (cut.webp) + sahne (bg.webp)
  tex/<ürün>.js         3D poşet dokuları: gerçek ön ve arka yüz fotoğrafından
  urun/<ürün>.html …    sayfalar (pages.py)

pols.com.tr fiyat göstermediği için fiyatlar PRICES tablosundan gelir (pazar yeri
fiyatlarına yakın örnek fiyatlar; yayına almadan önce firmayla güncellenmeli).

Kullanım:
  python3 tools/build.py            # veriyi yenile + eksik görselleri üret + sayfaları yaz
  python3 tools/build.py --pages    # sadece sayfaları yeniden yaz
Sonra:  node tools/render3d.js  (3D kare şeritleri: spin.webp / still.webp)
"""
import html as H
import json, os, re, subprocess, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imgkit import cutout, data_uri, pack_color, save_webp, solid_face  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'tools', '.cache')
SHOP = 'https://www.pols.com.tr'
UA = 'Mozilla/5.0 (PolsSiteBuild)'


def P(*a):
    return os.path.join(ROOT, *a)


def curl(url, out=None):
    args = ['curl', '-sfL', '-A', UA, '--retry', '3', url]
    if out:
        subprocess.run(args + ['-o', out], check=True)
        return out
    return subprocess.run(args, check=True, capture_output=True).stdout


TR = str.maketrans('çğıöşüÇĞİÖŞÜâîû', 'cgiosuCGIOSUaiu')


def slugify(s):
    s = unicodedata.normalize('NFC', s).replace('i̇', 'i').translate(TR)
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()
    s = re.sub(r"[’']", '', s.lower())
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def text_of(html):
    html = re.sub(r'<br\s*/?>', '\n', html or '')
    html = re.sub(r'</(p|div|h\d|li)>', '\n', html)
    t = H.unescape(re.sub(r'<[^>]+>', '', html))
    return [l.strip() for l in t.split('\n') if l.strip()]


# ---------------------------------------------------------------- ürün tablosu
# ad, koleksiyonlar, fiyat, eski fiyat, etiketler
PRICES = {
    'cilek': (154.90, 189.90, ['cok-satan']), 'ahududu': (164.90, 0, []), 'bogurtlen': (164.90, 0, []),
    'elma': (139.90, 0, []), 'portakal': (149.90, 174.90, []), 'kivi': (154.90, 0, []), 'visne': (159.90, 0, []),
    'incir': (154.90, 0, []), 'misir': (129.90, 0, []), 'mango': (169.90, 199.90, ['cok-satan']),
    'ananas': (169.90, 0, ['cok-satan']), 'muz': (149.90, 0, ['cok-satan']), 'berry-mix': (174.90, 0, ['cok-satan']),
    'fruit-mix': (169.90, 0, []), 'magic-cilek': (129.90, 0, ['yeni']), 'magic-ahududu': (129.90, 0, ['yeni']),
    'magic-bogurtlen': (129.90, 0, ['yeni']), 'toz-cilek': (349.90, 0, ['yeni']), 'toz-portakal': (329.90, 0, ['yeni']),
    'toz-lime': (329.90, 0, ['yeni']),
}
FRUITS = [('ahududu', 'Ahududu'), ('böğürtlen', 'Böğürtlen'), ('çilek', 'Çilek'), ('mango', 'Mango'), ('ananas', 'Ananas'),
          ('muz', 'Muz'), ('incir', 'İncir'), ('kivi', 'Kivi'), ('vişne', 'Vişne'), ('mısır', 'Mısır'), ('portakal', 'Portakal'),
          ('lime', 'Lime'), ('elma', 'Elma'), ('berry mix', 'Berry Mix'), ('fruit mix', 'Fruit Mix')]


def trl(s):
    return s.replace('İ', 'i').replace('I', 'ı').lower()


def classify(name):
    """WooCommerce ürün adından: kısa ad, marka satırı, koleksiyonlar, meyve, fiyat anahtarı."""
    n = H.unescape(name).replace('Pol’s', '').replace("Pol's", '').replace('Freeze Fresh', '').strip()
    n = re.sub(r'^Dondurularak Kurutulmuş\s+', '', n).strip()
    t = trl(n)
    fruit = next((v for k, v in FRUITS if k in t), '')
    fkey = slugify(fruit)
    if 'magic ball' in t:
        short = n.replace('Magic Ball', '').strip()
        short = re.sub(r'\s+ve\s+Elmalı Meyve Topları', ' Elma Topları', short).replace('Elmalı Topları', 'Elma Topları')
        short = short.replace('Böğürtlenli Elma', 'Böğürtlenli Elma')
        return dict(t=f'Magic Ball {short}', b='Magic Ball', col=['magic-ball'], fruit=fruit, key=f'magic-{fkey}', kind='Meyve topu')
    if 'tozu' in t:
        return dict(t=f'{fruit} Tozu', b='Freeze Fresh', col=['meyve-tozu'], fruit=fruit, key=f'toz-{fkey}', kind='Meyve tozu')
    if 'mix' in t:
        return dict(t=n, b='Freeze Fresh', col=['mix'], fruit=fruit, key=fkey, kind='Mix')
    if fkey in ('mango', 'ananas', 'muz'):
        return dict(t=fruit, b='Freeze Fresh', col=['tropikal-seri', 'meyveler'], fruit=fruit, key=fkey, kind='Tropikal seri')
    if fkey == 'misir':
        return dict(t=fruit, b='Freeze Fresh', col=['sebze'], fruit=fruit, key=fkey, kind='Sebze')
    return dict(t=fruit, b='Freeze Fresh', col=['meyveler'], fruit=fruit, key=fkey, kind='Meyve')


def fetch_data():
    os.makedirs(CACHE, exist_ok=True)
    d = json.loads(curl(f'{SHOP}/wp-json/wc/store/v1/products?per_page=100'))
    ff = [p for p in d if any('Freeze Fresh' in H.unescape(c['name']) for c in p['categories'])]
    json.dump(ff, open(os.path.join(CACHE, 'woo.json'), 'w'), ensure_ascii=False)
    print(f'{len(ff)} Freeze Fresh ürünü çekildi')


def order_images(srcs):
    """Ön yüz, yaşam fotoğrafı, arka yüz sırasına dizer."""
    back = [s for s in srcs if 'arka' in s]
    life = [s for s in srcs if 'copy' in s and s not in back]
    front = [s for s in srcs if s not in back and s not in life]
    return front[:1] + life + back + front[1:]


def describe(c):
    f = trl(c['fruit']) if c['fruit'] else 'meyve'
    if c['kind'] == 'Meyve tozu':
        return [f'Pol’s Freeze Fresh {f} tozu, dondurularak kurutulmuş {f}nin ince öğütülmesiyle elde edilir. İçinde {f}den başka bir şey yoktur.',
                'Smoothie, yoğurt, pasta ve tatlılarda doğal renk ve aroma için kullanılır. İlave şeker, koruyucu ve renklendirici içermez.']
    return [f'Pol’s Freeze Fresh {f}, freeze dry teknolojisiyle dondurularak kurutulmuş, çıtır çıtır bir atıştırmalıktır.',
            'Yüksek ısıya maruz kalmadığı için rengi, aroması ve besin değeri büyük ölçüde korunur. İlave şeker ve katkı maddesi içermez.']


def build_items(raw):
    items = []
    for p in raw:
        c = classify(p['name'])
        desc = text_of(p.get('description'))
        if desc and len(desc[0]) < 90 and not desc[0].endswith('.'):
            desc = desc[1:]
        if not any(len(x) > 60 for x in desc):
            desc = describe(c)
        facts = text_of(p.get('short_description'))
        srcs = order_images([im['src'] for im in p['images']])
        price, compare, tags = PRICES.get(c['key'], (154.90, 0, []))
        if 'Vegan' in ' '.join(facts):
            tags = tags + ['vegan']
        items.append(dict(
            id=slugify(c['t'] if c['b'] == 'Magic Ball' else 'Freeze Fresh ' + c['t']),
            handle=p['slug'], t=c['t'], sub='', b=c['b'], k='pouch', kl=c['kind'], fruit=c['fruit'],
            p=price, c=compare, v=p['id'], av=True, col=c['col'], tg=tags, d=desc, facts=facts,
            n=len(srcs), srcs=srcs, created='2024-07-01' if 'tozu' in p['slug'] else '2022-10-01',
            ni=next((k for k, s in enumerate(srcs) if 'arka' in s), -1), url=p['permalink'],
        ))
    return items


# ---------------------------------------------------------------- görseller
def raw_path(src):
    return os.path.join(CACHE, 'raw', re.sub(r'[^A-Za-z0-9_.-]', '_', src.split('/')[-1]))


def download_images(items):
    os.makedirs(os.path.join(CACHE, 'raw'), exist_ok=True)
    jobs = [(s, raw_path(s)) for it in items for s in it['srcs'] if not os.path.exists(raw_path(s))]
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda j: curl(*j), jobs))
    print(f'{len(jobs)} yeni görsel indirildi')


def rgb_of(path):
    im = Image.open(path)
    return im.convert('RGB') if im.mode != 'RGB' else im


def process_images(items):
    os.makedirs(P('tex'), exist_ok=True)

    def one(it):
        d = P('img', 'p', it['id'])
        os.makedirs(d, exist_ok=True)
        for i, src in enumerate(it['srcs']):
            big, small = os.path.join(d, f'{i}.webp'), os.path.join(d, f'{i}-s.webp')
            if not (os.path.exists(big) and os.path.exists(small)):
                im = rgb_of(raw_path(src))
                save_webp(im, big, 1200, 82)
                save_webp(im, small, 520, 80)
        cut = cutout(rgb_of(raw_path(it['srcs'][0])))
        it['ar'] = round(cut.size[0] / cut.size[1], 4)
        it['col_hex'] = pack_color(cut)
        c2 = cut.copy(); c2.thumbnail((900, 900), Image.LANCZOS); c2.save(os.path.join(d, 'cut.webp'), 'WEBP', quality=84, method=6)
        c3 = cut.copy(); c3.thumbnail((420, 420), Image.LANCZOS); c3.save(os.path.join(d, 'cut-s.webp'), 'WEBP', quality=80, method=6)
        tpath = P('tex', f"{it['id']}.js")
        if not os.path.exists(tpath):
            W = 1024
            front = cut.resize((W, int(W / it['ar'])), Image.LANCZOS)
            tex = {'f': data_uri(solid_face(front), 86)}
            if it['ni'] >= 0:
                # gerçek arka yüz fotoğrafı: ön yüzle aynı boyuta getirilir; 3D'de arkadan bakıldığında
                # doku yatay aynalandığı için burada önceden aynalanır
                bk = cutout(rgb_of(raw_path(it['srcs'][it['ni']]))).resize(front.size, Image.LANCZOS)
                tex['b'] = data_uri(solid_face(bk.transpose(Image.FLIP_LEFT_RIGHT)), 86)
            tex.update(k='pouch', a=it['ar'], c=it['col_hex'])
            with open(tpath, 'w') as fh:
                fh.write(f'(window.SADEF_TEX=window.SADEF_TEX||{{}})[{json.dumps(it["id"])}]={json.dumps(tex)};\n')
        return it['id']

    with ThreadPoolExecutor(6) as ex:
        list(ex.map(one, items))
    print('görseller ve dokular hazır')


COLLECTIONS = {
    'meyveler': 'Meyveler', 'tropikal-seri': 'Tropikal Seri', 'mix': 'Mix', 'magic-ball': 'Magic Ball',
    'meyve-tozu': 'Meyve Tozu', 'sebze': 'Sebze',
}


def write_data(items):
    keep = ['id', 't', 'sub', 'b', 'k', 'kl', 'fruit', 'p', 'c', 'v', 'av', 'col', 'tg', 'd', 'n', 'ni', 'ar', 'col_hex', 'created', 'bgc', 'bgl']
    out = [{k: it.get(k) for k in keep if it.get(k) not in (None, '', [])} for it in items]
    js = ('/* Otomatik üretildi: tools/build.py — elle düzenlemeyin. */\n'
          f'window.SADEF_DATA={json.dumps({"products": out, "collections": COLLECTIONS, "shop": ""}, ensure_ascii=False)};\n')
    open(P('js', 'data.js'), 'w', encoding='utf-8').write(js)
    cols = {h: {'title': t, 'handles': [i['handle'] for i in items if h in i['col']]} for h, t in COLLECTIONS.items()}
    json.dump({'items': items, 'collections': cols}, open(os.path.join(ROOT, 'tools', 'catalog.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=0)
    print(f'js/data.js yazıldı ({len(out)} ürün)')


def main():
    if '--pages' not in sys.argv:
        if '--nofetch' not in sys.argv or not os.path.exists(os.path.join(CACHE, 'woo.json')):
            fetch_data()
        items = build_items(json.load(open(os.path.join(CACHE, 'woo.json'))))
        download_images(items)
        process_images(items)
        import polsbg
        polsbg.make_all(items, ROOT, raw_path)
        write_data(items)
    import pages
    cat = json.load(open(os.path.join(ROOT, 'tools', 'catalog.json'), encoding='utf-8'))
    pages.build(ROOT, cat['items'], cat['collections'])


if __name__ == '__main__':
    main()
