#!/usr/bin/env python3
"""
Kral Pestil mağaza sitesi (demo) — veri ve görsel üretimi.

Ürünler ve görseller Kral Pestil'in Aralık 2025 ürün kataloğundan (PDF) ve kralpestil.com'dan
alınmıştır; kaynak görseller tools/.cache/src/ altındadır (katalog görselleri pdfimg/i-SAYFA-NO.jpg).
Bu betik ağ bağlantısı kullanmaz; siteye gereken her şeyi yerel kaynaklardan üretir:

  js/data.js            ürün kataloğu
  img/p/<ürün>/         galeri (webp), paket kesimi (cut.webp), sahne (bg.webp, bg-s.webp, bgb.webp)
  tex/<ürün>.js         3D dokular: karton kutu, lokum kutusu, kavanoz, şişe, 50 g paket
  urun/<ürün>.html …    sayfalar (pages.py)

Katalogda fiyat olmadığı için fiyatlar örnektir; yayına almadan önce firmayla güncellenmeli.

Kullanım:
  python3 tools/build.py            # görselleri/dokuları üret (eksikse) + veri + sayfalar
  python3 tools/build.py --force    # görselleri ve dokuları baştan üret
  python3 tools/build.py --pages    # sadece sayfaları yeniden yaz
Sonra:  node tools/render3d.js  (3D kare şeritleri: spin.webp / still.webp)
"""
import json, os, sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kralkit as K  # noqa: E402
from backdrop import theme_color  # noqa: E402
from imgkit import cutout, data_uri, save_webp, solid_face  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', '.cache', 'src')
FORCE = '--force' in sys.argv


def P(*a):
    return os.path.join(ROOT, *a)


def S(name):
    """Kaynak görsel yolu: 'i-018-084' → katalog görseli, diğerleri src/ altında."""
    if name.startswith('i-'):
        return os.path.join(SRC, 'pdfimg', name + '.jpg')
    return os.path.join(SRC, name)


# ---------------------------------------------------------------- katalog
COLLECTIONS = {
    'rulo-pestil': 'Rulo Pestil', 'muska-pestil': 'Muska Pestil', 'kome': 'Köme', 'balli-pestil': 'Ballı Pestil',
    'yaprak-pestil': 'Yaprak Pestil', 'atistirmalik': '50 g Atıştırmalık', 'lokum': 'Lokum',
    'pekmez-marmelat': 'Pekmez & Marmelat', 'ezme-tahin': 'Ezme & Tahin', 'icecek': 'İçecek', 'hediyelik': 'Hediyelik',
}
# kategori sahneleri: katalogdaki kategori açılış fotoğrafları
HERO = {
    'rulo-pestil': 'i-002-010', 'muska-pestil': 'i-004-015', 'kome': 'i-006-023', 'balli-pestil': 'i-008-030',
    'yaprak-pestil': 'i-010-036', 'lokum': 'i-012-042', 'hediyelik': 'i-004-015',
}

PESTIL = ('Olgun Gümüşhane dutlarının suyu kaynatılır, koyulaştırılır ve ince tabakalar halinde serilip '
          'güneşte, sabırla kurutulur. Kral Pestil 1974’ten beri ailemizin reçetesiyle üretilir.')
ENERGY = ('Doğal bir enerji kaynağıdır: karbonhidrat bakımından zengindir; demir, potasyum, kalsiyum ve lif içerir. '
          'Çayın yanında, yolda, sporda ya da tatlı ihtiyacında hafif bir alternatif.')
LOKUM = ('Kral Lokumları, geçmişin tatlı mirasını bugünün incelikleriyle buluşturur. Antep fıstığı, fındık ve '
         'ceviz; kimi zaman çikolatayla, kimi zaman hindistan ceviziyle, kimi zaman gül yapraklarıyla buluşur.')
STORE = 'Serin ve kuru yerde, güneş görmeyen ortamda saklayınız.'

# (id, ad, koleksiyon, aile, tür, paket etiketi, ana malzeme, fiyat, etiketler, açıklama, kaynaklar, doku)
#   tür: box (karton/şeffaf kutu) · lokum (açılı lokum kutusu render'ı → box) · jar · bottle · pouch · photo
#   kaynaklar: ilk görsel paket fotoğrafı (3D dokunun kaynağı) ya da tabak fotoğrafı
CATALOG = [
    # --- rulo pestil
    ('antep-fistik-ezmeli-rulo-pestil', 'Antep Fıstık Ezmeli Rulo Pestil', 'rulo-pestil', 'Pestil & Köme', 'box', 'Karton kutu · 300 g',
     'Antep fıstığı', 429.90, ['cok-satan', 'glutensiz'],
     ['İncecik dut pestili, bol Antep fıstığı ezmesiyle sarılarak rulo yapılır. Kral Pestil’in en çok tercih edilen lezzeti.', PESTIL],
     ['i-018-084', 'i-003-013', 'i-002-010'], dict(w='300 g')),
    ('findik-ezmeli-rulo-pestil', 'Fındık Ezmeli Rulo Pestili', 'rulo-pestil', 'Pestil & Köme', 'photo', 'Kutu · 300 g',
     'Fındık', 349.90, ['glutensiz'],
     ['Karadeniz fındığından hazırlanan ezme, dut pestiliyle sarılır; dışı yumuşak, içi bol fındıklı bir rulo.', PESTIL],
     ['i-003-012', 'i-002-010'], None),
    ('findik-ezmeli-kadayifli-rulo-pestil', 'Fındık Ezmeli Kadayıflı Rulo Pestil', 'rulo-pestil', 'Pestil & Köme', 'box', 'Şeffaf kutu · 300 g',
     'Fındık', 379.90, ['yeni'],
     ['Fındık ezmeli rulo pestil, çıtır tel kadayıfa sarılarak tamamlanır: pestilin yumuşaklığı ve kadayıfın çıtırlığı bir arada.', PESTIL],
     ['i-018-079', 'i-003-014', 'i-002-010'], dict(w='300 g', d=0.16)),
    # --- muska
    ('antep-fistik-ezmeli-muska-pestil', 'Antep Fıstık Ezmeli Muska Pestil', 'muska-pestil', 'Pestil & Köme', 'box', 'Karton kutu · 300 g',
     'Antep fıstığı', 429.90, ['glutensiz'],
     ['Dut pestili üçgen muska biçiminde katlanır, içi Antep fıstığı ezmesiyle doldurulur. Tek lokmalık, çay yanına yakışan bir ikram.', PESTIL],
     ['i-018-086', 'i-005-019', 'i-004-015'], dict(w='300 g')),
    ('findik-ezmeli-muska-pestili', 'Fındık Ezmeli Muska Pestili', 'muska-pestil', 'Pestil & Köme', 'box', 'Şeffaf kutu · 300 g',
     'Fındık', 349.90, [],
     ['Fındık ezmesiyle doldurulmuş üçgen muska pestil; yumuşak dokulu, tam kıvamında tatlı.', PESTIL],
     ['i-018-078', 'i-005-018', 'i-004-015'], dict(w='300 g', d=0.16)),
    # --- köme
    ('cevizli-dut-kome', 'Cevizli Dut Köme', 'kome', 'Pestil & Köme', 'box', 'Karton kutu · 300 g',
     'Ceviz', 379.90, ['cok-satan'],
     ['İpe dizilen iri ceviz içleri, koyulaştırılmış dut pekmezine defalarca batırılıp kurutulur. Gümüşhane’nin imza lezzeti.',
      'El yapımıdır; katkı ve koruyucu içermez. 1974’ten beri ailemizin reçetesiyle üretilir.'],
     ['i-018-085', 'i-007-026', 'i-006-023'], dict(w='300 g')),
    ('pikolali-cevizli-dut-kome', 'Pikolalı Cevizli Dut Köme', 'kome', 'Pestil & Köme', 'photo', 'Kutu · 300 g',
     'Ceviz', 399.90, [],
     ['Cevizli dut kömenin üzeri pikola (fındık kırığı) ile kaplanır; her lokmada ceviz, dut ve fındık bir arada.',
      'El yapımıdır; katkı ve koruyucu içermez.'],
     ['i-007-027', 'i-006-023'], None),
    # --- ballı
    ('findikli-balli-dut-pestili', 'Fındıklı Ballı Dut Pestili', 'balli-pestil', 'Pestil & Köme', 'photo', 'Kutu · 350 g',
     'Fındık', 369.90, [],
     ['Dut pestili, bal ve fındıkla katlanıp rulo yapılır, dilimlenerek sunulur. Doğal tatlılığını baldan alır.', PESTIL],
     ['i-009-033', 'i-008-030'], None),
    ('antep-fistikli-balli-dut-pestili', 'Antep Fıstıklı Ballı Dut Pestili', 'balli-pestil', 'Pestil & Köme', 'photo', 'Kutu · 350 g',
     'Antep fıstığı', 429.90, [],
     ['Bal ve Antep fıstığıyla katlanan dut pestili, rulo yapılıp dilimlenir. Renkli kesitiyle sofraların gözdesi.', PESTIL],
     ['i-009-034', 'i-008-030'], None),
    ('findikli-cokopestil', 'Fındıklı Çokopestil', 'balli-pestil', 'Pestil & Köme', 'box', 'Karton kutu · 300 g',
     'Fındık', 369.90, ['cok-satan'],
     ['Dut pestili hamuru top yapılır ve kavrulmuş fındık kırığına bulanır. El yapımı, katkısız, koruyucusuz.', ENERGY],
     ['i-018-077', 'i-009-035', 'i-008-030'], dict(w='300 g')),
    # --- yaprak pestil
    ('findikli-dut-pestili', 'Fındıklı Dut Pestili', 'yaprak-pestil', 'Pestil & Köme', 'photo', 'Kutu · 300 g',
     'Fındık', 349.90, ['glutensiz'], ['Kat kat serilen dut pestili arasına bütün fındıklar yerleştirilir.', PESTIL, ENERGY],
     ['i-011-037', 'i-010-036'], None),
    ('antep-fistikli-dut-pestili', 'Antep Fıstıklı Dut Pestili', 'yaprak-pestil', 'Pestil & Köme', 'photo', 'Kutu · 300 g',
     'Antep fıstığı', 429.90, ['glutensiz'], ['Kat kat dut pestili, Antep fıstığıyla zenginleştirilir.', PESTIL, ENERGY],
     ['i-011-038', 'i-010-036'], None),
    ('cevizli-dut-pestili', 'Cevizli Dut Pestili', 'yaprak-pestil', 'Pestil & Köme', 'photo', 'Kutu · 300 g',
     'Ceviz', 369.90, ['glutensiz'], ['Kat kat dut pestili arasına iri ceviz içleri serilir.', PESTIL, ENERGY],
     ['i-011-039', 'i-010-036'], None),
    ('sade-dut-pestili', 'Sade Dut Pestili', 'yaprak-pestil', 'Pestil & Köme', 'photo', 'Kutu · 300 g',
     '', 299.90, ['glutensiz'], ['Yalnızca dut: geleneksel, ince yaprak pestil. Kahvaltıda, yolda, çay yanında.', PESTIL, ENERGY],
     ['i-011-040', 'i-010-036'], None),
    # --- 50 g atıştırmalık
    ('antep-fistik-ezmeli-muska-pestil-50-g', 'Antep Fıstık Ezmeli Muska Pestil 50 g', 'atistirmalik', 'Pestil & Köme', 'pouch', 'Paket · 50 g',
     'Antep fıstığı', 69.90, ['yeni', 'glutensiz'],
     ['Antep fıstığı ezmeli muska pestil, tek kişilik 50 g pakette: çantada, okulda, sporda yanınızda.', ENERGY],
     ['i-018-081', 'i-005-019'], dict(w='50 g', ink='cream')),
    ('findik-ezmeli-muska-pestil-50-g', 'Fındık Ezmeli Muska Pestil 50 g', 'atistirmalik', 'Pestil & Köme', 'pouch', 'Paket · 50 g',
     'Fındık', 59.90, ['yeni'],
     ['Fındık ezmeli muska pestil, tek kişilik 50 g pakette.', ENERGY],
     ['i-018-080', 'i-005-018'], dict(w='50 g', ink='cream')),
    ('findik-ezmeli-rulo-pestil-50-g', 'Fındık Ezmeli Rulo Pestil 50 g', 'atistirmalik', 'Pestil & Köme', 'pouch', 'Paket · 50 g',
     'Fındık', 59.90, [],
     ['Fındık ezmeli rulo pestil, tek kişilik 50 g pakette.', ENERGY],
     ['i-018-082', 'i-003-012'], dict(w='50 g', ink='cream')),
    ('antep-fistik-ezmeli-rulo-pestil-50-g', 'Antep Fıstık Ezmeli Rulo Pestil 50 g', 'atistirmalik', 'Pestil & Köme', 'pouch', 'Paket · 50 g',
     'Antep fıstığı', 69.90, ['glutensiz'],
     ['Antep fıstığı ezmeli rulo pestil, tek kişilik 50 g pakette.', ENERGY],
     ['i-018-083', 'i-003-013'], dict(w='50 g', ink='cream')),
]

LOKUMS = [
    ('i-012-043', 'Nar Aromalı Antep Fıstıklı Sultan Lokum', 'Antep fıstığı', 349.90, ['cok-satan'], 'Nar aromalı lokum, bol Antep fıstığıyla rulo yapılır.'),
    ('i-012-044', 'Beyaz Çikolatalı Antep Fıstıklı Sultan Lokum', 'Antep fıstığı', 349.90, [], 'Antep fıstıklı sultan lokum, beyaz çikolatayla buluşur.'),
    ('i-013-045', 'Beyaz Çikolatalı Fındıklı Sultan Lokum', 'Fındık', 299.90, [], 'Fındıklı sultan lokum, beyaz çikolatayla sarılır.'),
    ('i-013-046', 'Gül Kaplı Nar Aromalı Antep Fıstıklı Sultan Lokum', 'Antep fıstığı', 369.90, ['yeni'], 'Nar aromalı Antep fıstıklı lokum, gül yapraklarıyla kaplanır.'),
    ('i-013-047', 'Pudra Şekerli Kuş Lokum', '', 249.90, [], 'Renkli, küçük kesim kuş lokumu; pudra şekeriyle.'),
    ('i-013-048', 'Gül Aromalı Hindistan Cevizli Sultan Lokum', 'Hindistan cevizi', 299.90, [], 'Gül aromalı lokum, hindistan ceviziyle rulo yapılır.'),
    ('i-013-049', 'Gül Aromalı Pudra Şekerli Lokum', '', 249.90, [], 'Gül aromalı klasik lokum, pudra şekeriyle.'),
    ('i-013-050', 'Kadayıflı Çikolatalı Antep Fıstıklı Sultan Lokum', 'Antep fıstığı', 379.90, [], 'Çikolatalı, Antep fıstıklı lokum tel kadayıfa sarılır.'),
    ('i-013-051', 'Pudra Şekerli Sade Lokum', '', 229.90, [], 'Klasik sade lokum, pudra şekeriyle.'),
    ('i-013-052', 'Zereşk Kaplı Nar Aromalı Antep Fıstıklı Parmak Lokum', 'Antep fıstığı', 369.90, [], 'Nar aromalı, Antep fıstıklı parmak lokum, zereşkle kaplanır.'),
]

JARS = [
    # (görsel, ad, koleksiyon, aile, ana malzeme, gramaj, fiyat, etiketler, açıklama)
    ('i-016-062', 'Dut Pekmezi', 'pekmez-marmelat', 'dut', '400 g', 189.90, ['cok-satan'],
     'Olgun dutlardan, geleneksel yöntemle kaynatılarak hazırlanan koyu kıvamlı pekmez. Kahvaltıda tahinle, kışın bir kaşık sağlık.'),
    ('i-016-064', 'Harnup Pekmezi', 'pekmez-marmelat', 'harnup', '400 g', 189.90, [],
     'Keçiboynuzundan (harnup) hazırlanan, kendine has aromalı koyu pekmez.'),
    ('i-016-066', 'Üzüm Pekmezi', 'pekmez-marmelat', 'üzüm', '400 g', 179.90, [],
     'Üzümden kaynatılarak hazırlanan geleneksel pekmez; kahvaltıların vazgeçilmezi.'),
    ('i-016-063', 'Şeker İlavesiz Kuşburnu Marmeladı', 'pekmez-marmelat', 'kuşburnu', '380 g', 199.90, ['seker-ilavesiz'],
     'Şekerini yalnızca meyveden alan kuşburnu marmeladı. Ekşimsi, yoğun ve doğal.'),
    ('i-016-065', 'Kuşburnu Marmeladı', 'pekmez-marmelat', 'kuşburnu', '380 g', 179.90, [],
     'Kuşburnu meyvesinden hazırlanan, ekşi-tatlı dengesiyle klasik marmelat.'),
    ('i-016-067', 'Kızılcık Marmeladı', 'pekmez-marmelat', 'kızılcık', '380 g', 179.90, [],
     'Kızılcığın ferah ekşiliği, marmelat kıvamında. Kahvaltıda ve tatlılarda.'),
    ('i-017-068', 'Fındık Ezmesi', 'ezme-tahin', 'fındık', '200 g', 229.90, [],
     'Kavrulmuş fındıktan hazırlanan, pürüzsüz kıvamlı fındık ezmesi.'),
    ('i-017-073', 'Şekersiz Fındık Ezmesi', 'ezme-tahin', 'fındık', '200 g', 249.90, ['seker-ilavesiz'],
     'Yalnızca kavrulmuş fındık: şeker ilavesiz, %100 fındık ezmesi.'),
    ('i-017-074', 'Yer Fıstığı Ezmesi', 'ezme-tahin', 'yer fıstığı', '200 g', 149.90, [],
     'Kavrulmuş yer fıstığından, kremamsı kıvamda ezme.'),
    ('i-017-069', 'Şekersiz Yer Fıstığı Ezmesi', 'ezme-tahin', 'yer fıstığı', '200 g', 159.90, ['seker-ilavesiz'],
     'Şeker ilavesiz, %100 yer fıstığı ezmesi.'),
    ('i-017-070', 'Tahin', 'ezme-tahin', 'susam', '200 g', 139.90, [],
     'Kavrulmuş susamdan çekilen %100 tahin. Pekmezle buluşunca kahvaltının klasiği.'),
]

BOTTLES = [
    ('i-017-071', 'Mor Reyhan Suyu', 'Mor reyhan', 59.90, ['yeni'], 'Mor reyhan yapraklarından hazırlanan, ferahlatıcı ve hafif aromatik içecek.'),
    ('i-017-072', 'Kuşburnu Nektarı', 'Kuşburnu', 59.90, ['yeni'], 'Kuşburnu meyvesinden hazırlanan, ekşimsi ve ferah nektar.'),
]

GIFTS = [
    ('hediyelik-muska-pestil-kutusu', 'Hediyelik Muska Pestil Kutusu', 'Antep fıstığı', 649.90, ['yeni'],
     ['Desenli hediye kutusunda Antep fıstık ezmeli muska pestil. Bayram, ziyaret ve kurumsal hediyeler için.', PESTIL],
     ['i-018-075', 'i-004-015']),
    ('hediyelik-pestil-kutusu', 'Hediyelik Pestil Kutusu', 'Ceviz', 599.90, [],
     ['Desenli hediye kutusunda cevizli dut pestili. Gümüşhane’den sevdiklerinize.', PESTIL],
     ['i-018-076', 'i-010-036']),
]


def slugify(s):
    tr = str.maketrans('çğıöşüÇĞİÖŞÜâîû', 'cgiosuCGIOSUaiu')
    import re
    s = s.translate(tr).lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def build_items():
    items = []

    def add(**kw):
        kw.setdefault('sub', '')
        kw.setdefault('c', 0)
        kw.setdefault('av', True)
        kw.setdefault('created', '2025-12-01' if 'yeni' in kw['tg'] else '2024-01-01')
        kw.setdefault('ni', -1)
        kw['handle'] = kw['id']
        kw['v'] = len(items) + 1
        kw['n'] = len(kw['srcs'])
        items.append(kw)

    for (pid, t, col, fam, kind, kl, fruit, p, tg, d, srcs, tx) in CATALOG:
        add(id=pid, t=t, col=[col], b=fam, k=kind, kl=kl, fruit=fruit, p=p, tg=tg, d=d, srcs=srcs, tx=tx or {})
    for (src, t, fruit, p, tg, line) in LOKUMS:
        add(id=slugify(t), t=t, col=['lokum'], b='Lokum', k='box', kl='Lokum kutusu', fruit=fruit, p=p, tg=tg,
            d=[line, LOKUM], srcs=[src, 'i-012-042'], tx=dict(lokum=True, w='Kral Lokum'))
    for (src, t, col, fruit, w, p, tg, line) in JARS:
        tgs = [x for x in tg if x != 'seker-ilavesiz']
        add(id=slugify(t), t=t, sub=w, col=[col], b='Kahvaltılık', k='jar', kl=f'Cam kavanoz · {w}', fruit=fruit.capitalize(),
            p=p, tg=tgs, d=[line, 'Gümüşhane’de, Kral Pestil’in kendi tesislerinde üretilir. ' + STORE], srcs=[src],
            tx=dict(w=w), sf='seker-ilavesiz' in tg)
    for (src, t, fruit, p, tg, line) in BOTTLES:
        add(id=slugify(t), t=t, sub='250 ml', col=['icecek'], b='İçecek', k='bottle', kl='Cam şişe · 250 ml', fruit=fruit,
            p=p, tg=tg, d=[line, 'Soğuk servis edin. Açıldıktan sonra buzdolabında saklayınız.'], srcs=[src], tx=dict(w='250 ml'))
    for (pid, t, fruit, p, tg, d, srcs) in GIFTS:
        add(id=pid, t=t, col=['hediyelik'], b='Pestil & Köme', k='photo', kl='Hediye kutusu', fruit=fruit, p=p, tg=tg, d=d, srcs=srcs, tx={})
    for it in items:
        if 'glutensiz' in it['tg']:
            it['facts'] = ['Glutensiz', 'Şeker ilavesiz']
        elif it.get('sf'):
            it['facts'] = ['Şeker ilavesiz']
        else:
            it['facts'] = []
        it['tg'] = [x for x in it['tg'] if x != 'glutensiz']
    return items


# ---------------------------------------------------------------- görseller
def rgb_of(path):
    im = Image.open(path)
    return im.convert('RGB') if im.mode != 'RGB' else im


LOGO = None


def logo():
    global LOGO
    if LOGO is None:
        LOGO = Image.open(S('kral-logo.png')).convert('RGB')
    return LOGO


def back_lines(it):
    first = it['d'][0]
    return [first, STORE, '1974’ten beri ailemizin reçetesiyle · kralpestil.com']


def write_tex(it, d):
    t = {'k': it['k'], 'f': data_uri(d['front'], 86), 'b': data_uri(d['back'], 84), 'c': d['c'], 'a': d['a']}
    if 'side' in d:
        t['s'] = data_uri(d['side'], 84)
        t['d'] = d['d']
    if 'prof' in d:
        t['prof'] = d['prof']
        t['lid'] = d['lid']
    with open(P('tex', f"{it['id']}.js"), 'w') as fh:
        fh.write(f'(window.SADEF_TEX=window.SADEF_TEX||{{}})[{json.dumps(it["id"])}]={json.dumps(t)};\n')
    return t


def pouch_tex(it, im):
    """50 g paket: ön yüz fotoğraftan; arka yüz paket renginde bilgi paneli (poşette doku aynalandığı için aynalanır)."""
    cut = cutout(im, 236)
    W = 640
    front = K.upscale(cut, W).resize((W, int(W * cut.size[1] / cut.size[0])), Image.LANCZOS)
    a = np.asarray(front).astype(np.float32)
    H = front.size[1]
    px = a.reshape(-1, 4)
    px = px[px[:, 3] > 200][:, :3]
    lum = px @ np.array([0.3, 0.59, 0.11])
    bg = np.median(px[lum < np.percentile(lum, 30)], 0)     # paketin koyu zemin rengi (lacivert)
    back = K.back_panel(W, H, bg, K.CREAM, logo(), it['t'].replace(' 50 g', ''), [it['d'][0], STORE], '50 g')
    back = back.convert('RGBA')
    back.putalpha(front.split()[3])
    return dict(front=solid_face(front), back=solid_face(back).transpose(Image.FLIP_LEFT_RIGHT),
                a=round(W / H, 4), c=K.hexs(bg))


def make_tex(it, im):
    k, tx = it['k'], it['tx']
    title = it['t']
    if k == 'box' and tx.get('lokum'):
        return K.lokum_box(im, logo(), title, [it['d'][0], STORE], tx['w'])
    if k == 'box':
        return K.carton(im, logo(), title, back_lines(it), tx['w'], depth=tx.get('d', 0.2))
    if k == 'jar':
        return K.jar(im, logo(), title, [it['d'][0]], tx['w'])
    if k == 'bottle':
        return K.jar(im, logo(), title, [it['d'][0]], tx['w'], bottle=True)
    if k == 'pouch':
        return pouch_tex(it, im)


def studio(color, S=1400):
    """Kavanoz ve şişeler için stüdyo zemini: paketin renginde, ortası aydınlık, altta hafif zemin."""
    c = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    r = np.hypot((xx - .5) * 1.1, yy - .42)
    light = np.array([250, 244, 232], np.float32)
    mix = np.clip(0.78 - r * 0.9, 0, 1)[..., None]
    base = c * 0.55 + light * 0.45
    a = base * (1 - mix) + light * mix
    floor = np.clip((yy - 0.7) / 0.3, 0, 1)[..., None]
    a = a * (1 - floor * 0.18)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))


def scene(it, d):
    """Ürün sahnesi: kategorinin katalog fotoğrafı (hafif bulanık) ya da stüdyo zemini."""
    hero = HERO.get(it['col'][0])
    if it['k'] == 'photo':
        src = rgb_of(S(it['srcs'][-1] if len(it['srcs']) > 1 else it['srcs'][0]))
    elif hero:
        src = rgb_of(S(hero))
    else:
        src = studio(it['col_hex'])
    if it['k'] != 'photo' and hero:
        src = src.filter(ImageFilter.GaussianBlur(max(2, src.size[0] / 260)))
        src = ImageEnhance.Brightness(src).enhance(0.86)
    s = src.copy(); s.thumbnail((1400, 1400), Image.LANCZOS)
    s.save(os.path.join(d, 'bg.webp'), 'WEBP', quality=80, method=6)
    s.thumbnail((640, 640), Image.LANCZOS)
    s.save(os.path.join(d, 'bg-s.webp'), 'WEBP', quality=74, method=6)
    b = src.resize((48, int(48 * src.height / src.width)), Image.BOX).filter(ImageFilter.GaussianBlur(4))
    b.save(os.path.join(d, 'bgb.webp'), 'WEBP', quality=90)


def process(it):
    d = P('img', 'p', it['id'])
    os.makedirs(d, exist_ok=True)
    for i, src in enumerate(it['srcs']):
        big, small = os.path.join(d, f'{i}.webp'), os.path.join(d, f'{i}-s.webp')
        if FORCE or not (os.path.exists(big) and os.path.exists(small)):
            im = rgb_of(S(src))
            if im.size[0] < 900 and i == 0 and it['k'] != 'photo':
                im = K.upscale(im, 900)
            save_webp(im, big, 1200, 82)
            save_webp(im, small, 520, 80)
    first = rgb_of(S(it['srcs'][0]))
    if it['k'] == 'photo':
        it['ar'] = round(first.size[0] / first.size[1], 4)
        it['col_hex'] = '#7a4a2a'
    else:
        cut = cutout(first, 238)
        it['ar'] = round(cut.size[0] / cut.size[1], 4)
        c2 = K.upscale(cut, 900); c2.thumbnail((900, 900), Image.LANCZOS)
        c2.save(os.path.join(d, 'cut.webp'), 'WEBP', quality=84, method=6)
        c3 = cut.copy(); c3.thumbnail((420, 420), Image.LANCZOS); c3.save(os.path.join(d, 'cut-s.webp'), 'WEBP', quality=80, method=6)
        tpath = P('tex', f"{it['id']}.js")
        if FORCE or not os.path.exists(tpath):
            t = write_tex(it, make_tex(it, first))
            it['col_hex'] = t['c']
        else:
            it['col_hex'] = json.loads(open(tpath).read().split(']=', 1)[1].rstrip(';\n'))['c']
    if FORCE or not os.path.exists(os.path.join(d, 'bg.webp')):
        scene(it, d)
    it['bgc'], it['bgl'] = theme_color(Image.open(os.path.join(d, 'bg.webp')))
    return it['id']


def process_all(items):
    os.makedirs(P('tex'), exist_ok=True)
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(process, items):
            pass
    print(f'{len(items)} ürünün görselleri ve dokuları hazır')


def write_data(items):
    keep = ['id', 't', 'sub', 'b', 'k', 'kl', 'fruit', 'p', 'c', 'v', 'av', 'col', 'tg', 'd', 'n', 'ni', 'ar', 'col_hex', 'created', 'bgc', 'bgl', 'facts']
    out = [{k: it.get(k) for k in keep if it.get(k) not in (None, '', [])} for it in items]
    js = ('/* Otomatik üretildi: tools/build.py — elle düzenlemeyin. */\n'
          f'window.SADEF_DATA={json.dumps({"products": out, "collections": COLLECTIONS, "shop": ""}, ensure_ascii=False)};\n')
    open(P('js', 'data.js'), 'w', encoding='utf-8').write(js)
    cols = {h: {'title': t, 'handles': [i['handle'] for i in items if h in i['col']]} for h, t in COLLECTIONS.items()}
    slim = [{k: v for k, v in it.items() if k != 'tx'} for it in items]
    json.dump({'items': slim, 'collections': cols}, open(P('tools', 'catalog.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=0)
    print(f'js/data.js yazıldı ({len(out)} ürün)')


def main():
    if '--pages' not in sys.argv:
        items = build_items()
        ids = [i['id'] for i in items]
        assert len(ids) == len(set(ids)), 'yinelenen ürün kimliği'
        process_all(items)
        write_data(items)
    import pages
    cat = json.load(open(P('tools', 'catalog.json'), encoding='utf-8'))
    pages.build(ROOT, cat['items'], cat['collections'])


if __name__ == '__main__':
    main()
