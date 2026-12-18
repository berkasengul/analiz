#!/usr/bin/env python3
"""
Frovia mağaza sitesi (tasarım önizlemesi): veri ve görsel üretimi.

Kaynaklar (tools/.cache/src):
  img/urunler__<ürün>__*.jpg   frovia.com.tr ürün sayfalarındaki görseller ("kopya" = poşet mockup'ı)
  logo.png                     frovia.com.tr logosu (f-logo2.png)
  hero-photo.png               anasayfa kaide sahnesi (müşteriden)
Ürün adları, fiyatlar (KDV dahil, indirimli fiyat ve eski fiyat), stok durumu ve açıklamalar
frovia.com.tr ürün sayfalarından; "x g taze meyveden üretilmiştir" ibareleri poşetin ön yüzünden;
besin değerleri yalnızca sitede tablosu olan sade dondurmada. Değer uydurulmaz.

Ürettikleri:
  js/data.js        ürün kataloğu
  tex/<ürün>.js     3D poşet: ön yüz gerçek mockup'tan, arka yüz doğrulanmış bilgilerle çizilir (fvback.py)
  img/p/<ürün>/     galeri, kesim (cut.webp), sahne (bg.webp, bgb.webp)
  img/site/         logo, favicon, kaide sahnesi (hero-photo.png → hero-stage*.webp)
Sonra: node tools/render3d.js && node tools/poster.js
"""
import json, os, sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imgkit import data_uri, save_webp, solid_face  # noqa: E402
from backdrop import theme_color  # noqa: E402
from fvcut import pouch_cut  # noqa: E402
from fvsade import make_sade  # noqa: E402
from fvback import make_back  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', '.cache', 'src')
CACHE = os.path.join(ROOT, 'tools', '.cache', 'tex')


def P(*a):
    return os.path.join(ROOT, *a)


def S(*a):
    return os.path.join(SRC, *a)


MAKER = 'Frovia'
ADDR = 'Karacaahmet Mah. Matbaacılar Sitesi F Blok No:2, Şehitkamil / Gaziantep'
FRUIT_BADGES = '%100 meyve · İlave şeker yok · Katkısız · Vegan · Glutensiz'


def tr_upper(t):
    return t.replace('i', 'İ').replace('ı', 'I').upper()


def fruit(id_, name, en, p, c_old, code, fresh, folder, front, gal, tile, c, dk, lead, about, uses, word, abl):
    """abl: ayrılma hâli, poşetteki gibi ('çilekten', 'elmadan', 'kividen', 'portakaldan')."""
    return dict(id=id_, t=f'Freeze-Dried {name} 20 g', short=name, sub=f'20 g · dondurularak kurutulmuş {word}', col='meyveler',
                p=p, c=c_old, av=True, code=code, folder=folder, front=front, gal=gal, tile=tile, c_hex=c, dk=dk, net='20 g', nut=None,
                tg=['yeni'] + (['indirimli'] if c_old else []),
                facts=[('20 g', 'net ağırlık'), (f'{fresh} g', f'taze {abl}'), ('0', 'şeker ilavesi')],
                fresh=fresh, d=[lead, about], use=uses,
                back_title=f'DONDURULARAK KURUTULMUŞ {tr_upper(name)}', back_en=f'Freeze dried {en}',
                back_rows=[('İçindekiler:', f'%100 {word}.'), ('Üretim:', f'{fresh} g taze {abl} üretilmiştir. Freeze-dry (dondurarak kurutma) yöntemiyle.'),
                           ('Özellikler:', FRUIT_BADGES), ('Kullanım:', uses[0] + ' ' + uses[1])])


ITEMS = [
    fruit('cilek', 'Çilek', 'strawberry', 169.00, 189.00, 'FRV-STR-20G', 220, 'cilek', 'cilek__çilek_kopya.jpg', ['cilek__1.jpg', 'cilek__4.jpg', 'cilek__3.jpg', 'cilek__2.jpg'],
          '#c8283a', '#d83b4b', '#4e0a14',
          '%100 gerçek çilekten üretilmiş, ilave şeker ve koruyucu içermeyen hafif ve çıtır bir freeze-dried atıştırmalık.',
          'Frovia Freeze-Dried Çilek, tam olgun mevsim çileklerinin dondurulup vakum altında kurutulmasıyla üretilir. Bu ileri teknoloji sayesinde çileğin doğal rengi, yoğun aroması ve besin değerleri korunur.',
          ['Tek başına hafif ve sağlıklı bir atıştırmalık.', 'Yoğurt, granola, smoothie ve tatlıların üzerine ekleme.', 'Pastacılık ve dekorasyon için ideal.'], 'çilek', 'çilekten'),
    fruit('elma', 'Elma', 'apple', 129.00, 139.00, 'FRV-APP-20G', 154, 'elma', 'elma__elma_kopya.jpg', ['elma__1.jpg', 'elma__3.jpg', 'elma__4.jpg', 'elma__5.jpg'],
          '#7fa82e', '#93bb3c', '#24380c',
          '%100 gerçek elmadan üretilmiş, ilave şeker ve koruyucu içermeyen hafif, çıtır ve doğal bir freeze-dried elma atıştırmalığı.',
          'Frovia Freeze-Dried Elma, özenle seçilmiş taze elmaların dondurulup vakum altında kurutulmasıyla üretilir. Bu sayede elmanın doğal rengi, aroması ve besin değerleri büyük ölçüde korunur.',
          ['Tek başına hafif ve pratik bir atıştırmalık.', 'Yoğurt, granola ve müsliye ekleyerek lezzeti artırmak.', 'Ara öğünlerde, ofiste veya okulda sağlıklı atıştırmalık alternatifi.',
           'Tatlı ve sütlü tariflerde doğal elma aroması vermek.'], 'elma', 'elmadan'),
    fruit('kivi', 'Kivi', 'kiwi', 119.00, 129.00, 'FRV-KIW-20G', 160, 'kivi', 'kivi__kivi_kopya.jpg', ['kivi__1.jpg', 'kivi__4.jpg', 'kivi__3.jpg', 'kivi__5.jpg'],
          '#5f8f22', '#73a32e', '#1c300a',
          '%100 gerçek kividen üretilmiş, yoğun aromalı, ilave şeker ve koruyucu içermeyen hafif ve çıtır bir freeze-dried atıştırmalık.',
          'Frovia Freeze-Dried Kivi, özenle seçilmiş olgun kivilerin dondurulup vakum altında kurutulmasıyla üretilir. Bu yöntem sayesinde kiviye özgü yoğun aroma, ferah ekşi lezzet ve besin değerleri korunur.',
          ['Tek başına ferahlatıcı bir atıştırmalık.', 'Granola, yoğurt ve smoothie kaselerine ekleme.', 'Tatlı ve pastalarda dekorasyon ve doğal aroma.',
           'Okulda, ofiste veya spordan sonra pratik enerji.'], 'kivi', 'kividen'),
    fruit('portakal', 'Portakal', 'orange', 119.00, 0, 'FRV-ORG-20G', 210, 'portakal', 'portakal__portakal_kopya.jpg', ['portakal__1.jpg', 'portakal__4.jpg', 'portakal__3.jpg', 'portakal__5.jpg'],
          '#e8841a', '#f09a2c', '#5a2a04',
          '%100 gerçek portakaldan üretilmiş, ilave şeker ve koruyucu içermeyen hafif, ferah ve çıtır freeze-dried portakal atıştırmalığı.',
          'Frovia Freeze-Dried Portakal, özenle seçilmiş taze portakalların dondurulup vakum altında kurutulmasıyla üretilir. Bu yöntem, portakala özgü ferah turunçgil aromasının, canlı rengin ve C vitamini değerinin büyük ölçüde korunmasını sağlar.',
          ['Tek başına hafif ve ferah bir atıştırmalık.', 'Granola, yoğurt ve smoothie kaselerine ekleme.', 'İçecek ve kokteyllerde doğal aroma olarak kullanma.',
           'Tatlı ve dekoratif sunumlarda portakal dokusu.'], 'portakal', 'portakaldan'),
    dict(id='fistikli-dondurma', t='Freeze-Dried Fıstıklı Dondurma 30 g', short='Fıstıklı Dondurma', sub='30 g · gerçek Antep fıstıklı dondurmadan', col='dondurmalar',
         p=199.00, c=209.00, av=True, code='FRV-PST-30G', folder='fıstıklı_dondurma', front='fıstıklı_dondurma__fıstıklıdondurma_kopya.jpg',
         gal=['fıstıklı_dondurma__1.jpg', 'fıstıklı_dondurma__3.jpg', 'fıstıklı_dondurma__2.jpg', 'fıstıklı_dondurma__5.jpg'],
         tile='#6f9a3c', c_hex='#86ad4e', dk='#1f3410', net='30 g', nut=None, tg=['yeni', 'indirimli'],
         facts=[('30 g', 'net ağırlık'), ('95 g', 'fıstıklı dondurmadan'), ('−40°C', 'şok dondurma')],
         d=['Gerçek Antep fıstıklı dondurmadan üretilmiş, katkısız, yoğun aromalı ve çıtır dokulu freeze-dried dondurma.',
            'Frovia Freeze-Dried Fıstıklı Dondurma, gerçek Antep fıstıklı dondurmanın özel olarak dondurulup vakum altında kurutulmasıyla üretilir. Dondurmanın aroması, yoğun fıstık lezzeti ve kremsi yapısı hafif ve çıtır bir forma dönüşür; erime derdi olmadan her ortamda tüketilir.'],
         use=['Tek başına premium bir atıştırmalık.', 'Kahve, latte veya soğuk içeceklerde aroma artırıcı.', 'Tatlı, pasta ve sunum tabaklarında dekoratif kullanım.'],
         back_title='DONDURULARAK KURUTULMUŞ FISTIKLI DONDURMA', back_en='Freeze dried pistachio ice cream',
         back_rows=[('Üretim:', '95 g premium fıstıklı dondurmadan üretilmiştir. Freeze-dry (dondurarak kurutma) yöntemiyle.'),
                    ('Özellikler:', 'Gerçek Antep fıstıklı dondurmadan · Glutensiz · Erime yok'),
                    ('Kullanım:', 'Tek başına premium bir atıştırmalık; kahve ve soğuk içeceklerde, tatlı tabaklarında.')]),
    dict(id='sade-dondurma', t='Freeze-Dried Sade Dondurma 30 g', short='Sade Dondurma', sub='30 g · gerçek sütlü dondurmadan', col='dondurmalar',
         p=179.00, c=189.00, av=True, code='FRV-ICE-30G', folder='sadedondurma', front=None,
         gal=['sadedondurma__1.jpg', 'sadedondurma__4.jpg', 'sadedondurma__5.jpg', 'sadedondurma__2.jpg'],
         tile='#b48a52', c_hex='#c79d63', dk='#3e2a12', net='30 g', tg=['yeni', 'indirimli'],
         nut=dict(kcal=468, kj=1955, yag=23, doymus='3,2', karb=65, seker=52, lif='0,8', protein=9, tuz=None,
                  kcal30='652 kJ / 141 kcal', yag30='6,9', doymus30='1', karb30='19,5', seker30='16', lif30='0,2', protein30='2,7'),
         facts=[('30 g', 'net ağırlık'), ('141 kcal', '1 paket'), ('−40°C', 'şok dondurma')],
         d=['Gerçek dondurmadan üretilmiş, katkısız ve hafif çıtır dokulu freeze-dried sade dondurma. Erime yok, her yerde tadını çıkar.',
            'Frovia Freeze-Dried Sade Dondurma, gerçek sütlü dondurmanın özel olarak dondurulup vakum altında kurutulmasıyla üretilir. Dondurmanın doğal süt aroması, hafif tatlı yapısı ve kremsi karakteri korunur; çıtır ve hafif bir forma dönüşür.'],
         use=['Tek başına hafif tatlı.', 'Çocuklar için sütlü atıştırmalık.', 'Tatlı tabaklarında dekoratif.'],
         back_title='DONDURULARAK KURUTULMUŞ SADE DONDURMA', back_en='Freeze dried plain ice cream',
         back_rows=[('İçindekiler:', 'Süt, şeker, salep.'), ('Alerjen:', 'Süt ürünü içerir. Laktoz intoleransı olan kişiler dikkatle tüketmelidir.'),
                    ('Özellikler:', 'Süt bazlı · Katkısız ve koruyucusuz · Glutensiz')]),
]
ORDER = [i['id'] for i in ITEMS]
# frovia.com.tr adresleri (portakalın adresi sitede '...-kivi-20-g-45')
SRC_SLUG = {'cilek': 'cilek-20-g', 'elma': 'elma-20-g', 'kivi': 'kivi-20-g', 'portakal': 'kivi-20-g-45',
            'fistikli-dondurma': 'fistikli-dondurma-30-g', 'sade-dondurma': 'sade-dondurma-30-g'}
COLLECTIONS = {'meyveler': 'Meyveler', 'dondurmalar': 'Dondurmalar'}
KL = {'meyveler': 'Meyve', 'dondurmalar': 'Dondurma'}


def gal_path(name):
    return S('img', f'urunler__{name}')


def front_cut(it):
    if it['front']:
        return pouch_cut(gal_path(it['front']))
    return make_sade(pouch_cut(gal_path('fıstıklı_dondurma__fıstıklıdondurma_kopya.jpg')))


# ------------------------------------------------------------------ logo
def logo_rgba(full=True):
    lg = Image.open(S('logo.png')).convert('RGBA')
    if not full:   # yalnızca yaprak + "frovia" (alttaki "FRESHNESS REINVENTED" hariç)
        a = np.asarray(lg)[..., 3]
        rows = np.where(a.max(1) > 20)[0]
        gaps = [r for r in range(rows.min(), rows.max()) if a[r].max() <= 20]
        if gaps:
            lg = lg.crop((0, 0, lg.width, gaps[-1]))
    return lg.crop(lg.getbbox())


# ------------------------------------------------------------------ dokular
def write_textures():
    os.makedirs(P('tex'), exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    logo = logo_rgba()
    info = {}
    for it in ITEMS:
        cut = front_cut(it)
        ar = cut.width / cut.height
        Wt = 1024
        front = cut.resize((Wt, round(Wt / ar)), Image.LANCZOS)
        fs = solid_face(front)
        bk = make_back(fs, logo, it)
        bk.save(os.path.join(CACHE, f'{it["id"]}-back.png'))
        bs = solid_face(bk).transpose(Image.FLIP_LEFT_RIGHT)  # viewer arka yüzü aynalı okur
        cut.save(os.path.join(CACHE, f'{it["id"]}-cut.png'))
        # gusset (alt körük) rengi: paketin alt kenarının rengi
        a = np.asarray(fs)[int(fs.height * .93):int(fs.height * .985), int(fs.width * .2):int(fs.width * .8), :3].reshape(-1, 3)
        gc = '#%02x%02x%02x' % tuple(int(x) for x in np.median(a, 0))
        tex = {'f': data_uri(fs, 88), 'b': data_uri(bs, 86), 'k': 'pouch', 'a': round(ar, 4), 'c': gc}
        with open(P('tex', f'{it["id"]}.js'), 'w') as fh:
            fh.write(f'(window.SADEF_TEX=window.SADEF_TEX||{{}})[{json.dumps(it["id"])}]={json.dumps(tex)};\n')
        info[it['id']] = dict(ar=round(ar, 4))
        print('.', end='', flush=True)
    print('\ndokular yazıldı:', ', '.join(ORDER))
    return info


# ------------------------------------------------------------------ görseller
def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def scene_bg(it):
    """Ürün sahnesi: ürün renginde yumuşak stüdyo ışığı + büyütülmüş, çok bulanık paket izi."""
    Sz = 1400
    c, dk = hexrgb(it['c_hex']), hexrgb(it['dk'])
    yy, xx = np.mgrid[0:Sz, 0:Sz].astype(np.float32) / Sz
    r = np.hypot(xx - .56, (yy - .46) * 1.1)
    t = np.clip(r / .85, 0, 1) ** 1.3
    a = c[None, None] * (1 - t[..., None]) * 1.08 + dk[None, None] * t[..., None] * 1.0
    cut = Image.open(os.path.join(CACHE, f'{it["id"]}-cut.png'))
    ghost = Image.new('RGBA', (Sz, Sz), (0, 0, 0, 0))
    g = cut.copy(); g.thumbnail((int(Sz * .9), int(Sz * .9)), Image.LANCZOS)
    ghost.paste(g, (int(Sz * .56 - g.width / 2), int(Sz * .5 - g.height / 2)), g)
    ghost = ghost.filter(ImageFilter.GaussianBlur(60))
    ga = np.asarray(ghost).astype(np.float32)
    w = ga[..., 3:4] / 255 * .3
    a = a * (1 - w) + ga[..., :3] * w
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def flat(path):
    im = Image.open(path)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGB', im.size, (255, 255, 255)); bg.paste(im, (0, 0), im); im = bg
    im = im.convert('RGB')
    w, h = im.size; s_ = max(w, h)
    sq = Image.new('RGB', (s_, s_), (255, 255, 255)); sq.paste(im, ((s_ - w) // 2, (s_ - h) // 2))
    return sq


def process_images(items):
    for it in items:
        d = P('img', 'p', it['id'])
        os.makedirs(d, exist_ok=True)
        o = next(x for x in ITEMS if x['id'] == it['id'])
        srcs = [os.path.join(CACHE, f'{it["id"]}-cut.png')] + [gal_path(g) for g in o['gal']]
        for i, k in enumerate(srcs):
            sq = flat(k)
            save_webp(sq, os.path.join(d, f'{i}.webp'), 1200, 84)
            save_webp(sq, os.path.join(d, f'{i}-s.webp'), 520, 80)
        it['n'] = len(srcs)
        it['ni'] = -1
        cut = Image.open(os.path.join(CACHE, f'{it["id"]}-cut.png'))
        c = cut.copy(); c.thumbnail((900, 900), Image.LANCZOS); c.save(os.path.join(d, 'cut.webp'), 'WEBP', quality=86, method=6)
        c = cut.copy(); c.thumbnail((420, 420), Image.LANCZOS); c.save(os.path.join(d, 'cut-s.webp'), 'WEBP', quality=82, method=6)
        src = scene_bg(o)
        src.save(os.path.join(d, 'bg.webp'), 'WEBP', quality=80, method=6)
        s2 = src.copy(); s2.thumbnail((640, 640), Image.LANCZOS); s2.save(os.path.join(d, 'bg-s.webp'), 'WEBP', quality=76, method=6)
        src.resize((48, 48), Image.BOX).filter(ImageFilter.GaussianBlur(4)).save(os.path.join(d, 'bgb.webp'), 'WEBP', quality=90)
        it['bgc'], it['bgl'] = theme_color(src)
        # yaşam fotoğrafı (kullanım panelleri için): ilk galeri görseli
        if o.get('gal'):
            sq = flat(gal_path(o['gal'][0]))
            save_webp(sq, os.path.join(d, 'life.webp'), 900, 80)
            it['life'] = 1
    print('ürün görselleri hazır')


def light_logo(im):
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3:]
    gold = (rgb[..., 0] > rgb[..., 1] + 10)[..., None]          # "FRESHNESS REINVENTED" altın kalsın
    cream = np.array([246, 241, 226], np.float32)
    out = np.where(gold, rgb, cream)
    return Image.fromarray(np.dstack([out, al]).clip(0, 255).astype(np.uint8), 'RGBA')


def site_assets():
    d = P('img', 'site')
    os.makedirs(d, exist_ok=True)
    lg = logo_rgba(False)
    lg.save(os.path.join(d, 'frovia-logo.png'))
    lg.save(os.path.join(d, 'frovia-logo.webp'), 'WEBP', quality=94)
    full = logo_rgba(True)
    full.save(os.path.join(d, 'frovia-logo-full.webp'), 'WEBP', quality=94)
    full.save(os.path.join(d, 'frovia-logo-full.png'))
    # koyu zeminler (üst menü, alt bilgi) için açık renkli sürümler: yazı krem, alt satır altın
    for name, im in (('frovia-logo-w', lg), ('frovia-logo-full-w', full)):
        w = light_logo(im)
        w.save(os.path.join(d, name + '.webp'), 'WEBP', quality=94)
    fav = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    f = lg.copy(); f.thumbnail((124, 124), Image.LANCZOS)
    fav.paste(f, ((128 - f.width) // 2, (128 - f.height) // 2), f)
    fav.save(os.path.join(d, 'favicon.png'))
    # kaide sahnesi (tools/.cache/src/hero-photo.png, müşteriden); geniş/kısa ekranlar için kenarlardan
    # yumuşakça genişletilmiş -x sürümü (tools/stage_ext.py)
    if os.path.exists(S('hero-photo.png')):
        from stage_ext import extend
        im = Image.open(S('hero-photo.png')).convert('RGB')
        im.save(os.path.join(d, 'hero-stage.webp'), 'WEBP', quality=88)
        im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(os.path.join(d, 'hero-stage-s.webp'), 'WEBP', quality=82)
        extend(im).save(os.path.join(d, 'hero-stage-x.webp'), 'WEBP', quality=84)
    else:
        print('UYARI: hero-photo.png yok, kaide sahnesi yazılmadı')
    print('site görselleri hazır')


def build_items(texinfo=None):
    out = []
    for it in ITEMS:
        x = dict(id=it['id'], handle=it['id'], t=it['t'], short=it['short'], sub=it['sub'], b='Frovia', k='pouch', kl=KL[it['col']],
                 fruit=it['short'], fk=it['id'], col=[it['col']], qty=1, p=it['p'], c=it['c'], av=it['av'], ask=False, code=it['code'],
                 created='2025-01-01', tg=list(it.get('tg', [])) + ([] if it['av'] else ['tukendi']), v=0, d=it['d'], tx=it['id'],
                 col_hex=it['c_hex'], tile=it['tile'], dk=it['dk'], facts=it['facts'], nut=it['nut'], net=it['net'], use=it['use'],
                 src='https://www.frovia.com.tr/urun/freeze-dried-dondurularak-kurutulmus-' + SRC_SLUG[it['id']])
        if texinfo:
            x['ar'] = texinfo[it['id']]['ar']
        out.append(x)
    return out


def write_data(items):
    keep = ['id', 't', 'short', 'sub', 'b', 'k', 'kl', 'fruit', 'fk', 'qty', 'p', 'c', 'v', 'av', 'ask', 'col', 'tg', 'd', 'n', 'ni', 'ar',
            'col_hex', 'created', 'bgc', 'bgl', 'tx']
    out = [{k: it.get(k) for k in keep if it.get(k) not in (None, '', [])} for it in items]
    for o, it in zip(out, items):
        o['av'] = it['av']
    fruits = {it['id']: dict(t=it['short'], col=it['c_hex'], dark=it['dk']) for it in ITEMS}
    js = ('/* Otomatik üretildi: tools/build.py — elle düzenlemeyin. */\n'
          f'window.SADEF_DATA={json.dumps({"products": out, "collections": COLLECTIONS, "fruits": fruits, "shop": ""}, ensure_ascii=False)};\n')
    open(P('js', 'data.js'), 'w', encoding='utf-8').write(js)
    cols = {h: {'title': t, 'handles': [i['id'] for i in items if h in i['col']]} for h, t in COLLECTIONS.items()}
    json.dump({'items': items, 'collections': cols, 'order': ORDER}, open(P('tools', 'catalog.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=0)
    print(f'js/data.js yazıldı ({len(out)} ürün)')


def main():
    if '--pages' not in sys.argv:
        texinfo = write_textures()
        site_assets()
        items = build_items(texinfo)
        process_images(items)
        write_data(items)
    import pages
    cat = json.load(open(P('tools', 'catalog.json'), encoding='utf-8'))
    pages.build(ROOT, cat['items'], cat['collections'])


if __name__ == '__main__':
    main()
