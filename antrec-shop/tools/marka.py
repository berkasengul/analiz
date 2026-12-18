"""
MARKA DOSYASI — Antalya Reçelcisi (ANSU Gıda Pazarlama ve Tic. Ltd. Şti., Kepez / Antalya). Şablon: ../sablon (Freshbak tasarımı).

Kaynaklar (Aralık 2026): antalyarecelcisi.com "Gurme Serisi" ürün sayfaları (adlar, 290 g, fiyatlar KDV dahil,
içindekiler, meyve oranı, 100 g besin değerleri, alerjen uyarıları, üretici bilgisi, pişirme yöntemi) ve İletişim sayfası.
Sitedeki besin tablolarında lif değeri yok; o satır boş kalır. Tablosunda tutarsızlık görülen Turunç Kabuğu (tuz 3 g)
ve Zeytin (kJ/kcal uyuşmuyor) reçelleri eklenmedi.
Görseller: tools/prep.py (ürün infografiklerinden kavanoz kesimi, silüet simetrik). 3D: kavanoz (tools/jar.py).
Anasayfa sahnesi: şablonun kütük kaideli orman sahnesi (Freshbak).
"""

# ------------------------------------------------------------------ kimlik
BRAND = 'Antalya Reçelcisi'
SITE = 'Antalya Reçelcisi'
WORD = 'antalya reçelcisi'
CART_KEY = 'antrec-cart-v1'
THEME_COLOR = '#123516'
FREE_SHIP = 1000
FREE_SHIP_NOTE = '1000 TL ve üzeri alışverişlerde kargo ücretsiz'
SOURCE_NOTE = 'Tasarım önizlemesi: ürünler, fiyatlar ve besin değerleri antalyarecelcisi.com’dan alınmıştır (KDV dahil).'
ORIGIN = ('Antalya’da üretilir', 'Kepez')

CONTACT = {
    'tel': '0242 340 10 30', 'tel_href': 'tel:+902423401030',
    'mail': 'eticaret@ansugida.com', 'mail_href': 'mailto:eticaret@ansugida.com',
    'web': 'antalyarecelcisi.com', 'web_href': 'https://www.antalyarecelcisi.com/',
    'ig': '@antalya_recelcisi', 'ig_href': 'https://www.instagram.com/antalya_recelcisi/',
    'yt_href': 'https://www.youtube.com/channel/UCHYiMrQuj1ElAApryzjqsyw',
    'fb_href': 'https://tr-tr.facebook.com/AntalyaRecelleri',
    'addr': 'Altınova Sinan Mah. Serik Cad. No:145/1, Kepez / Antalya',
    'maker': 'ANSU Gıda Pazarlama ve Tic. Ltd. Şti.',
    'map_q': 'Altınova Sinan Mahallesi Serik Caddesi 145 Kepez Antalya',
}
SOCIAL = [('ig_href', 'insta', 'Instagram'), ('yt_href', 'yt', 'YouTube')]

# ------------------------------------------------------------------ görseller (tools/.cache/src)
LOGO = 'logo.png'
LOGO_CROP_H = None
STAGE_EXT = 'mirror'
HERO_PHOTO = 'hero-photo.png'
LOGO_W, LOGO_H = 170, 40
LOGO_FULL_W, LOGO_FULL_H = 200, 47
IMG_PATTERN = 'img/{id}--{k}'
PRODUCT_URL = 'https://www.antalyarecelcisi.com/urun/{slug}'

RECOLOR = None
OVERRIDES = {}

# ------------------------------------------------------------------ ürünler
N_KEYS = ('kcal', 'kj', 'yag', 'doymus', 'karb', 'seker', 'lif', 'protein', 'tuz')


def N(kcal, kj, yag, doymus, karb, seker, lif, protein, tuz):
    return dict(zip(N_KEYS, (kcal, kj, yag, doymus, karb, seker, lif, protein, tuz)))


def fmt(v):
    return (f'{v:.1f}'.rstrip('0').rstrip('.') if isinstance(v, float) else str(v)).replace('.', ',')


def dark(h, k=.62):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % tuple(round(v * (1 - k)) for v in (r, g, b))


def light(h, k=.12):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % tuple(round(v + (255 - v) * k) for v in (r, g, b))


ITEMS = []
SHARED = ('Meyveler tam olgunluk zamanında toplanır; vakumlu kazanlarda, 60 dereceyi aşmayan ısıda pişirilir. Böylece renk açık '
          've canlı kalır, tat ve aroma meyveye çok yakındır. Koruyucu içermez, vegandır, glutensizdir.')
USE = ['Kahvaltıda ekmeğe, kaymağa, peynirin yanına.', 'Yoğurdun, krepin, pankekin üzerine.', 'Tart, kek ve cheesecake tariflerinde.']
WARN = {'fc': 'Fındık ve ceviz işlenen bantta üretilmiştir; eser miktarda içerebilir.',
        'c': 'Ceviz işlenen bantta üretilmiştir; eser miktarda içerebilir.'}


def recel(id_, slug, name, col, tile, p, inside, nut, warn='fc', pct='%65', tg=(), word='reçel', d0=None):
    ITEMS.append(dict(
        id=id_, slug=slug, t=f'{name} 290 g', short=name, sub=f'290 g · {word}', col=col, k='jar', cap='#f3ece4', pack='kavanoz',
        p=p, av=True, back=None, gal=[], tile=tile, c=light(tile), dk=dark(tile), net='290 g', nut=nut, tg=list(tg),
        facts=[('290 g', 'cam kavanoz'), (pct, 'meyve' if pct.startswith('%') else 'ambalajda'), ('0', 'koruyucu')],
        d=[d0 or f'{name}: Gurme Serisi, cam kavanozda.', f'İçindekiler: {inside}', SHARED, WARN.get(warn, warn)], use=USE))




S = '290g-gurme-serisi'
recel('cilek', f'cilek-receli-{S}', 'Çilek Reçeli', 'meyve', '#c8202e', 253.25,
      'Çilek (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu), kıvam arttırıcı (pektin).',
      N(283, 1202, 0.15, 0, 70, 68, '', 0.35, 0), tg=['cok-satan'])
recel('visne', f'visne-receli-{S}', 'Vişne Reçeli', 'meyve', '#8e1426', 349.75,
      'Vişne (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu), kıvam arttırıcı (pektin).',
      N(291, 1238, 0.15, 0, 72, 69, '', 0.5, 0), tg=['cok-satan'])
recel('karadut', f'karadut-receli-{S}', 'Karadut Reçeli', 'meyve', '#4a1638', 349.75,
      'Karadut (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu), kıvam arttırıcı (pektin).',
      N(289, 1226, 0.2, 0, 71, 69, '', 0.7, 0))
recel('kayisi', f'kayisi-receli-{S}', 'Kayısı Reçeli', 'meyve', '#e88a1c', 200.25,
      'Kayısı (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu), kıvam arttırıcı (pektin).',
      N(281, 1192, 0.1, 0, 69.8, 68, '', 0.1, 0), warn='c')
recel('ahududu', f'ahududu-receli-{S}', 'Ahududu Reçeli', 'meyve', '#b51d45', 277.50,
      'Ahududu (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu), kıvam arttırıcı (pektin).',
      N(284, 1207, 0.1, 0, 70.3, 68, '', 0.5, 0))
recel('bogurtlen', f'bogurtlen-receli-{S}', 'Böğürtlen Reçeli', 'meyve', '#5b2a6e', 277.50,
      'Böğürtlen (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu), kıvam arttırıcı (pektin).',
      N(294, 1247, 0.3, 0, 71.5, 68, '', 1.2, 0))
recel('yaban-mersini', f'yaban-mersini-receli-{S}', 'Yaban Mersini Reçeli', 'meyve', '#3b3f8f', 349.75,
      'Yaban mersini (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu), kıvam arttırıcı (pektin).',
      N(283, 1203, 0.2, 0, 70, 67.6, '', 0.3, 0))
recel('nar', f'nar-receli-{S}', 'Nar Reçeli', 'meyve', '#a3162b', 253.25,
      'Nar (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu), kıvam arttırıcı (pektin).',
      N(294, 1250, 0.7, 0.1, 71, 67, '', 1, 0))
recel('seftali', f'seftali-receli-{S}', 'Şeftali Reçeli', 'meyve', '#ee7b3a', 200.25,
      'Şeftali (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu).',
      N(288, 1225, 0.2, 0, 71, 69, '', 0.6, 0))
recel('sari-kiraz', f'sari-kiraz-receli-{S}', 'Sarı Kiraz Reçeli', 'meyve', '#d9a520', 296.75,
      'Sarı kiraz (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu), kıvam artırıcı (pektin).',
      N(291, 1236, 0.1, 0, 71, 68, '', 0.5, 0))
recel('ayva', f'ayva-receli-{S}', 'Ayva Reçeli', 'meyve', '#d8a42a', 200.25,
      'Ayva (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu).',
      N(285, 1212, 0.1, 0, 71, 68, '', 0.1, 0))
recel('gul', f'gul-receli-{S}', 'Gül Reçeli', 'yoresel', '#e07a9a', 200.25,
      'Gül (%10), pancar şekeri, su, asitlik düzenleyici (limon suyu), kıvam arttırıcı (pektin).',
      N(297, 1263, 0.1, 0, 74, 68, '', 0.1, 0), warn='c', pct='%10', tg=['cok-satan'])
recel('bergamot', f'bergamot-kabugu-{S}', 'Bergamot Kabuğu Reçeli', 'yoresel', '#b9b21c', 200.25,
      'Bergamot kabuğu (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu).',
      N(288, 1223, 0.2, 0, 71.2, 68, '', 0.3, 0), warn='c')
recel('kamkat', f'kamkat-receli-{S}', 'Kamkat Reçeli', 'yoresel', '#f08a12', 259.75,
      'Kamkat (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu).',
      N(314, 1335, 0.5, 0.1, 76, 71, '', 1.2, 0.01))
recel('yesil-incir', f'yesil-incir-receli-{S}', 'Yeşil İncir Reçeli', 'yoresel', '#6f8a2a', 200.25,
      'Yeşil incir (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu).',
      N(305, 1295, 0.66, 0, 74.32, 69, '', 0.4, 0))
recel('patlican', f'patlican-receli-{S}', 'Patlıcan Tatlısı', 'yoresel', '#5a2b4a', 200.25,
      'Patlıcan (%65), pancar şekeri, su, asitlik düzenleyici (limon suyu), aroma verici (karanfil).',
      N(291, 1235, 0.1, 0, 72, 70, '', 0.4, 0), word='tatlı')
recel('aci-biberli-cilek', f'antalya-recelcisi-aci-biberli-cilek-receli-{S}', 'Acı Biberli Çilek Reçeli', 'gurme', '#9c1b22', 259.75,
      'Çilek (%45), acı biber (%20), asitlik düzenleyici (limon suyu), kıvam arttırıcı (pektin).',
      N(289, 1225, 0.225, 0, 70.75, 68, '', 0.77, 0), warn='Fındık, ceviz ve laktoz işlenen hatta üretilmiştir; eser miktarda içerebilir.',
      tg=['yeni'])
recel('sut', f'sut-receli-{S}', 'Süt Reçeli', 'gurme', '#b98a52', 259.75,
      'Pastörize süt, pancar şekeri, süt tozu, karbonat.',
      N(334, 1412, 6, 3.4, 64, 65, '', 6, 0), warn='Laktoz içermektedir.', pct='Süt', d0='Süt Reçeli: Gurme Serisi, cam kavanozda.')

COLLECTIONS = {
    'meyve': ('Meyve reçelleri', 'Meyve', 'Çilekten karaduta, %65 meyveli klasik reçeller.'),
    'yoresel': ('Yöresel reçeller', 'Yöresel', 'Gül, bergamot, kamkat, yeşil incir, patlıcan: Akdeniz’in reçelleri.'),
    'gurme': ('Gurme lezzetler', 'Gurme', 'Acı biberli çilek ve süt reçeli.'),
}
COL_ORDER = ['meyve', 'yoresel', 'gurme']
SERGI_GROUPS = [('tum', 'Tümü'), ('meyve', 'Meyve'), ('yoresel', 'Yöresel'), ('gurme', 'Gurme')]

# ------------------------------------------------------------------ menü ve arama
NAV = [('magaza.html', 'reçeller'), ('magaza.html?c=meyve', 'meyve'), ('magaza.html?c=yoresel', 'yöresel'),
       ('hakkimizda.html', 'hakkımızda'), ('iletisim.html', 'iletişim')]
SEARCH_PH = 'Çilek, gül, bergamot…'
SEARCH_POP = [('Çilek', 'q=%C3%A7ilek'), ('Vişne', 'q=vi%C5%9Fne'), ('Gül', 'q=g%C3%BCl'), ('Yöresel', 'c=yoresel'), ('Gurme', 'c=gurme')]
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('Kişisel veriler politikası', '#'), ('İptal ve iade şartları', '#')]

FOOTER_BLURB = 'Akdeniz’in meyveleri, tam olgunluk zamanında; vakumlu kazanlarda düşük ısıda pişirilen, koruyucusuz Gurme Serisi reçeller. Kepez, Antalya.'
LOGO_ALT = 'Antalya Reçelcisi'
LOGO_FULL_ALT = 'Antalya Reçelcisi'
NEWS_H = ('Antalya Reçelcisi bültenine katılın,', 'yeni reçellerden ve kampanyalardan ilk siz haberdar olun.')
PACK = 'kavanoz'

# ------------------------------------------------------------------ anasayfa (şablonun orman sahnesi, ölçüler aynı)
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 500
PODIUM = [('kayisi', 252, 627, 272), ('visne', 503, 636, 300), ('cilek', 836, 650, 322), ('gul', 1167, 636, 300), ('yaban-mersini', 1420, 627, 272)]
PODIUM_LBL = [(252, 722), (503, 731), (836, 745), (1167, 731), (1420, 722)]
PODIUM_C = 2
PODIUM_RIM = '#ffe2b8'
HERO_TITLE_TOP = 130
HERO_BAR_TOP = 884
HERO_BG = '#8a6a3e'

HOME_TITLE = 'Antalya Reçelcisi | Gurme Serisi reçeller, %65 meyve'
HOME_DESC = 'Antalya Reçelcisi: tam olgunlukta toplanan meyvelerden, vakumlu kazanlarda düşük ısıda pişirilen koruyucusuz reçeller.'
HERO = dict(
    l1='Akdeniz’in meyvesi,', l2='kavanozda.',
    sr='Antalya Reçelcisi: %65 meyveli, koruyucusuz Gurme Serisi reçeller.',
    hint='%65 meyve · koruyucusuz · 60 °C’yi aşmayan ısıda pişirilir',
    tip_c='Fareyle çevir · tıkla, incele', tip='Fareyle çevir · tıkla, seç', tip_t='Kaydır, reçelini değiştir',
)
CHAPTERS = [('anasayfa', 'Reçelini seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Kavanozu çevir', 'light'),
            ('freeze-dry', 'Nasıl pişer?', 'light'), ('her-an', 'Sofrada', 'light'), ('urunler', 'Tüm reçeller', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['cilek', 'visne', 'karadut', 'kayisi', 'gul', 'bergamot', 'kamkat', 'aci-biberli-cilek', 'sut']
TURN = dict(
    eye='Kavanozu çevirin', l1='Meyve, şeker,', l2='limon suyu.',
    lead='Kavanozu sürükleyip çevirin. Gurme Serisi’nde reçellerin %65’i meyvedir; yanında pancar şekeri, su ve limon suyu. Koruyucu yoktur.',
    ticks=[('%65 meyve', 'Her kavanozun üçte ikisi meyve.'),
           ('Koruyucu içermez', 'Vegan ve glutensiz.'),
           ('Düşük ısıda pişirilir', 'Vakumlu kazanlarda, 60 °C’yi aşmadan.')],
)
FD = dict(
    eye='Reçel nasıl pişer?', l1='Düşük ısı,', l2='canlı renk.',
    lead='Meyve ve sebzeler tam olgunluk zamanında toplanır; vakumlu kazanlarda, 60 dereceyi aşmayan ısıda pişirilir. Böylece renk açık ve canlı kalır; tat ve aroma meyveyle neredeyse aynıdır.',
    cta='Hakkımızda',
    steps=[('leaf', 'Toplanır', 'Tam olgunluk zamanında.'),
           ('drop', 'Pişirilir', 'Vakumlu kazanda, 60 °C’yi aşmadan.'),
           ('sun', 'Kavanozlanır', '290 g cam kavanoz.')],
    chips=[('%65', 'meyve'), ('0', 'koruyucu')],
    big=dict(to=60, pre='', lbl='°C’yi aşmaz', sub='(vakumlu kazanda pişirme ısısı)'),
)
ANY = dict(eye='Sofrada', l1='Kahvaltıdan', l2='tatlıya.')
MOMENTS = [('sun', 'Kahvaltıda'), ('leaf', 'Tatlıda'), ('case', 'Hediye'), ('school', 'Beslenmede'), ('car', 'Yolda'), ('dumbbell', 'Ara öğünde')]
USES = [('cilek', 'Kahvaltıda', '290 g', 'Kaymağın yanına çilek reçeli.'),
        ('gul', 'Hediye', '290 g', 'Akdeniz’den bir kavanoz gül.'),
        ('sut', 'Tatlıda', '290 g', 'Krepin, waffle’ın üzerine süt reçeli.'),
        ('aci-biberli-cilek', 'Peynir tabağında', '290 g', 'Acı biberli çilek, olgun peynirle.')]
SETS = dict(eye='Tüm reçeller', l1='Gurme Serisi:', l2='{n} kavanoz Antalya.')
END = dict(eye='Aramıza katılın', l1='Yeni reçellerden', l2='ilk siz haberdar olun.', wa='Sipariş, kurumsal hediye ve bayilik için')

# ------------------------------------------------------------------ ürün sayfası
PDP = dict(
    head='Akdeniz’in meyvesi, <em>kavanozda.</em>',
    nut_tick='Besin değerleri antalyarecelcisi.com’da',
    nut_line=lambda n: f'100 gramında {fmt(n["kcal"])} kcal, {fmt(n["seker"])} g şeker, {fmt(n["yag"])} g yağ.',
    nut_src='Kaynak: antalyarecelcisi.com ürün sayfasındaki besin değeri tablosu (100 g; lif değeri verilmemiş). Güncel değerler için lütfen ambalajı esas alın.',
    ship='Hafta sonu gelen siparişler pazartesi kargoya verilir.',
)
SHOP_TITLE = 'Mağaza | Antalya Reçelcisi'
SHOP_DESC = 'Antalya Reçelcisi Gurme Serisi: meyve reçelleri, yöresel reçeller ve gurme lezzetler, 290 g cam kavanoz.'

# ------------------------------------------------------------------ hakkımızda
ABOUT = dict(
    title='Hakkımızda | Antalya Reçelcisi',
    desc='Antalya Reçelcisi: Akdeniz’in meyvelerinden, düşük ısıda pişirilen koruyucusuz reçeller.',
    eye='Antalya’dan',
    lead='Antalya’nın bahçelerinden, tam olgunlukta toplanan meyveler; bir kavanozda, bütün tadıyla.',
    jars=['visne', 'cilek', 'kayisi'],
    s_eye='Farkımız', s_l1='Düşük ısıda,', s_l2='meyvenin kendi rengi.',
    prose=['Antalya reçelleri, meyve ve sebzelerin tam olgunluk zamanında toplanarak işlenmesiyle yapılır.',
           'Tüm ürünler vakumlu kazanlarda ve <b>60 dereceyi aşmayan ısıda</b> pişirilir; renk, tat ve aroma en yüksek oranda korunur. Böylece renk daha açık ve canlı, tat ve aroma ise meyveyle neredeyse aynıdır.',
           'Gurme Serisi reçellerde meyve oranı %65’tir; şeker olarak pancar şekeri kullanılır, koruyucu kullanılmaz.'],
    steps=[('leaf', 'Toplanır', 'Tam olgunluk zamanında.'),
           ('drop', 'Pişirilir', 'Vakumlu kazanda, düşük ısıda.'),
           ('sun', 'Kavanozlanır', '290 g cam kavanoz, bezli kapak.'),
           ('truck', 'Yola çıkar', 'Anlaşmalı kargoyla.')],
    c_eye='Ürünler', c_l1='Reçel, ezme,', c_l2='tahin ve pekmez.',
    c_lead='Gurme Serisi’nin yanında klasik ve şeker ilavesiz reçeller, ezmeler, tahin, pekmez ve hediye setleri.',
    cats=[('Gurme Serisi', 'Çilek, vişne, karadut, gül, bergamot, kamkat ve daha fazlası; 290 g.'),
          ('Şeker ilavesiz', 'Şekeri meyveden gelen sürülebilir reçeller.'),
          ('Ezmeler', 'Fındık, badem ve yer fıstığı ezmeleri.'),
          ('Hediye setleri', 'Meyvele Ye setleri ve kurumsal hediyelikler.')],
    picks=['cilek', 'visne', 'gul', 'sut'], picks_h='En sevilenler',
)
CONTACT_LEAD = 'Sipariş, kurumsal hediye ve bayilik talepleriniz için bizi arayabilir ya da e-posta gönderebilirsiniz.'

# logo beyaz zemin için tasarlanmış: koyu sahnede okunması için beyaz bir kapsül
EXTRA_CSS = '''
.hero__title .ln span, .hero__title em { color: #fff !important; -webkit-text-fill-color: #fff !important; text-shadow: 0 2px 22px rgba(0, 0, 0, .5), 0 1px 3px rgba(0, 0, 0, .4); }
.hdr__logo { background: #fff; border-radius: 999px; padding: 8px 18px; box-shadow: 0 10px 26px -12px rgba(0, 0, 0, .45); }
'''
