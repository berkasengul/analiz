"""
MARKA DOSYASI — Datça Köy Ürünleri (Reşadiye Mah., Datça / Muğla; 1948'den beri). Şablon: ../sablon (Freshbak tasarımı).

Kaynaklar (Aralık 2026): ballibadem.com (markanın ikas mağazası) ürün sayfaları: adlar, gramajlar, fiyatlar ve
indirimli fiyatlar, ürün açıklamaları; datcakoyurunleri.com Hakkımızda ve İletişim sayfaları. Ücretsiz kargo eşiği
mağazanın üst bandında yazdığı gibi 3000 TL. Mağazada besin değeri tablosu ve içindekiler listesi olmadığı için
ürün sayfalarında bu bölümler boş kalır; sağlık iddiası içeren açıklamalar alınmadı.
Görseller: tools/prep.py (mağazadaki sahne fotoğraflarından rembg ile ürün kesimi). 3D: kavanoz/şişe (tools/jar.py).
Anasayfa sahnesi: şablonun kütük kaideli orman sahnesi (Freshbak).
"""

# ------------------------------------------------------------------ kimlik
BRAND = 'Datça Köy Ürünleri'
SITE = 'Datça Köy Ürünleri'
WORD = 'datça'
CART_KEY = 'datca-cart-v1'
THEME_COLOR = '#123516'
FREE_SHIP = 3000
FREE_SHIP_NOTE = '3000 TL ve üzeri alışverişlerde kargo ücretsiz'
SOURCE_NOTE = 'Tasarım önizlemesi: ürünler ve fiyatlar ballibadem.com’dan alınmıştır.'
ORIGIN = ('Datça’da üretilir', 'Muğla')

CONTACT = {
    'tel': '0252 712 30 30', 'tel_href': 'tel:+902527123030',
    'mail': 'info@datcakoyurunleri.com.tr', 'mail_href': 'mailto:info@datcakoyurunleri.com.tr',
    'web': 'datcakoyurunleri.com', 'web_href': 'https://datcakoyurunleri.com/',
    'ig': '@datca_koy_urunleri', 'ig_href': 'https://www.instagram.com/datca_koy_urunleri/',
    'fb_href': 'https://www.facebook.com/datcakoyurunleri/',
    'addr': 'Reşadiye Mahallesi, Kazım Yılmaz Bulvarı No:240, Datça / Muğla',
    'maker': 'Datça Köy Ürünleri',
    'map_q': 'Datça Köy Ürünleri Kazım Yılmaz Bulvarı 240 Datça Muğla',
}
SOCIAL = [('ig_href', 'insta', 'Instagram')]

# ------------------------------------------------------------------ görseller (tools/.cache/src)
LOGO = 'logo.png'
LOGO_CROP_H = None
STAGE_EXT = 'mirror'
HERO_PHOTO = 'hero-photo.png'
LOGO_W, LOGO_H = 78, 56
LOGO_FULL_W, LOGO_FULL_H = 140, 101
IMG_PATTERN = 'img/{id}--{k}'
PRODUCT_URL = 'https://www.ballibadem.com/{slug}'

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
USE_BAL = ['Kahvaltıda tereyağı ve ekmekle.', 'Yoğurdun, kahvaltılık gevreğin üzerine.', 'Bitki çayına bir kaşık.']
USE_RECEL = ['Kahvaltıda ekmeğe, kaymağa, peynirin yanına.', 'Yoğurdun, krepin üzerine.']
USE_YAG = ['Salatada, mezede son dokunuş.', 'Ekmek bandırmak için bir tabak.', 'Izgara sebze, balık ve makarna üzerine.']
USE_PEK = ['Kahvaltıda tahinle karıştırarak.', 'Yoğurt ve tatlılarla.']


def P(id_, slug, src, name, col, tile, p, net, kind, d, use, old=None, cap=None, tg=(), facts=None):
    ITEMS.append(dict(
        id=id_, slug=slug, src=src, t=name, short=name.rsplit(' ', 2)[0] if net in name else name, sub=f'{net} · {kind}', col=col, k='jar',
        cap=cap, pack=kind, p=p, av=True, back=None, gal=[], tile=tile, c=light(tile), dk=dark(tile), net=net, nut=None, tg=list(tg),
        facts=facts or [(net, kind), ('Datça', 'Yarımada'), ('1948', 'den beri')], d=d, use=use, **({'old': old} if old else {})))


D_BAL = 'Datça Yarımadası’nın bitki örtüsünden, Datça Köy Ürünleri’nin 1983’ten beri sürdürdüğü bal üretiminden.'
D_YAG = 'Yarımada’da doğal koşullarda yetişen zeytinlerden, Datça’daki zeytinyağı tesislerinde soğuk sıkım; 250 ml cam şişe.'
P('cam-bali', 'cam-bali-400-gr', 1, 'Süzme Çam Balı 400 g', 'bal', '#a0521c', 310, '400 g', 'bal',
  ['Datça çam ağaçlarında oluşan salgıların bal arıları tarafından sabırla işlenmesiyle ortaya çıkan, dayanıklı bir bal türü.', D_BAL], USE_BAL, tg=['cok-satan'])
P('kekik-bali', 'kekik-bali-400-g', 0, 'Kekik Balı 400 g', 'bal', '#d98a1c', 405, '400 g', 'bal', ['Süzme kekik balı.', D_BAL], USE_BAL, tg=['cok-satan'])
P('kekik-diken-bali', 'kekik-diken-bali-400-g', 0, 'Kekik & Diken Balı 400 g', 'bal', '#8a5a9a', 365, '400 g', 'bal', ['Süzme kekik ve diken balı.', D_BAL], USE_BAL)
P('cicek-bali', 'cicek-bali-400-g', 0, 'Çiçek Balı 400 g', 'bal', '#e0a020', 310, '400 g', 'bal', ['Süzme çiçek balı.', D_BAL], USE_BAL)
P('narenciye-bali', 'narenciye-bali-400-g', 0, 'Narenciye Balı 400 g', 'bal', '#e8761c', 310, '400 g', 'bal', ['Narenciye bahçelerinden süzme bal.', D_BAL], USE_BAL)
P('sirli-bal', 'sirli-bal-600-g', 0, 'Sırlı Bal 600 g', 'bal', '#c98a1e', 455, '600 g', 'bal', ['Doğal petekli sırlı bal, cam kavanozda.', D_BAL], USE_BAL, cap='#e9e2d4')
P('cilek-receli', 'sekersiz-cilek-receli-290-g', 0, 'Şekersiz Çilek Reçeli 290 g', 'recel', '#c82a3a', 290, '290 g', 'reçel',
  ['Şeker ilavesiz çilek reçeli, cam kavanozda.'], USE_RECEL, cap='#c9a24a')
P('karadut-receli', 'sekersiz-karadut-receli-290-g', 0, 'Şekersiz Karadut Reçeli 290 g', 'recel', '#4a1a3a', 290, '290 g', 'reçel',
  ['Şeker ilavesiz karadut reçeli, cam kavanozda.'], USE_RECEL, cap='#c8323a')
P('visne-receli', 'sekersiz-visne-receli-290-g', 0, 'Şekersiz Vişne Reçeli 290 g', 'recel', '#8e1a2a', 340, '290 g', 'reçel',
  ['Şeker ilavesiz vişne reçeli, cam kavanozda.'], USE_RECEL, cap='#c9a24a')
P('keciboynuzu-ozu', 'keciboynuzu-ozu-320-g', 0, 'Keçiboynuzu Özü 320 g', 'recel', '#4a2418', 145, '320 g', 'öz',
  ['Keçiboynuzundan, doğal bir tatlandırıcı. Kahvaltıda ekmek üzerine sürülebilir, yoğurt ya da sütle karıştırılabilir.'], USE_PEK)
P('soguk-sikim', 'datca-soguk-sikim-750-ml-cam-sise', 1, 'Soğuk Sıkım Zeytinyağı 750 ml', 'zeytinyagi', '#3d4a1e', 390, '750 ml', 'zeytinyağı',
  ['Yeni hasat edilen ve günlük sıkılan zeytinler, 26 dereceyi geçmeden soğuk sıkım yöntemiyle işlenir; aroması ve tadı dengelidir.',
   'Datça yöresinde yetişen zeytinlerden, Datça Köy Ürünleri’nin zeytinyağı tesislerinde.'], USE_YAG, old=495, tg=['cok-satan'],
  facts=[('750 ml', 'cam şişe'), ('26 °C', 'altında sıkım'), ('Datça', 'zeytini')])
P('memecik', 'datca-memecik-zeytinyagi-750-ml', 0, 'Memecik Zeytinyağı 750 ml', 'zeytinyagi', '#556b1e', 662, '750 ml', 'zeytinyağı',
  ['Datça yöresine ait memecik cinsi zeytinlerden, soğuk sıkım tekniğiyle; saf ve natürel.',
   'Yüksek meyvemsi aromalı, yoğun zeytinyağı kokulu ve diğer yağlara göre daha yakıcıdır.'], USE_YAG,
  facts=[('750 ml', 'cam şişe'), ('Memecik', 'zeytini'), ('Soğuk', 'sıkım')])
P('limonlu', 'limonlu-zeytinyagi-250-ml', 1, 'Limonlu Zeytinyağı 250 ml', 'cesnili', '#c9c21e', 295, '250 ml', 'zeytinyağı', ['Limon çeşnili zeytinyağı.', D_YAG], USE_YAG)
P('kekikli', 'kekikli-zeytinyagi-250-ml', 1, 'Kekikli Zeytinyağı 250 ml', 'cesnili', '#6a7a3a', 295, '250 ml', 'zeytinyağı', ['Kekik çeşnili zeytinyağı.', D_YAG], USE_YAG)
P('portakalli', 'portakalli-zeytinyagi-250-ml', 1, 'Portakallı Zeytinyağı 250 ml', 'cesnili', '#e8861c', 246, '250 ml', 'zeytinyağı', ['Portakal çeşnili zeytinyağı.', D_YAG], USE_YAG)
P('aci-biberli', 'aci-biberli-zeytinyagi-250-ml', 2, 'Acı Biberli Zeytinyağı 250 ml', 'cesnili', '#c0302a', 276, '250 ml', 'zeytinyağı', ['Acı biber çeşnili zeytinyağı.', D_YAG], USE_YAG, tg=['yeni'])
P('tatli-biberli', 'datca-tatli-biberli-zeytinyagi-250-ml', 1, 'Tatlı Biberli Zeytinyağı 250 ml', 'cesnili', '#d8582a', 295, '250 ml', 'zeytinyağı', ['Tatlı biber çeşnili zeytinyağı.', D_YAG], USE_YAG)
P('sarimsakli', 'datca-sarimsakli-zeytinyagi-250-ml', 1, 'Sarımsaklı Zeytinyağı 250 ml', 'cesnili', '#b8a27a', 246, '250 ml', 'zeytinyağı', ['Sarımsak çeşnili zeytinyağı.', D_YAG], USE_YAG)

COLLECTIONS = {
    'bal': ('Ballar', 'Bal', 'Çam, kekik, çiçek, narenciye ve sırlı bal: Yarımada’nın balları.'),
    'recel': ('Reçel ve öz', 'Reçel', 'Şeker ilavesiz reçeller ve keçiboynuzu özü.'),
    'zeytinyagi': ('Zeytinyağı', 'Zeytinyağı', 'Datça zeytininden soğuk sıkım zeytinyağları.'),
    'cesnili': ('Çeşnili zeytinyağları', 'Çeşnili', 'Limon, kekik, portakal, biber ve sarımsak çeşnili 250 ml şişeler.'),
}
COL_ORDER = ['bal', 'zeytinyagi', 'cesnili', 'recel']
SERGI_GROUPS = [('tum', 'Tümü'), ('bal', 'Bal'), ('zeytinyagi', 'Zeytinyağı'), ('cesnili', 'Çeşnili'), ('recel', 'Reçel')]

# ------------------------------------------------------------------ menü ve arama
NAV = [('magaza.html', 'ürünler'), ('magaza.html?c=bal', 'bal'), ('magaza.html?c=zeytinyagi', 'zeytinyağı'),
       ('hakkimizda.html', 'hikayemiz'), ('iletisim.html', 'iletişim')]
SEARCH_PH = 'Çam balı, zeytinyağı, reçel…'
SEARCH_POP = [('Bal', 'c=bal'), ('Zeytinyağı', 'c=zeytinyagi'), ('Çeşnili', 'c=cesnili'), ('Reçel', 'c=recel'), ('Kekik', 'q=kekik')]
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('Gizlilik ve çerez politikası', '#'), ('İade şartları', '#')]

FOOTER_BLURB = '1948’den beri Datça Yarımadası’ndan bal, badem ve zeytinyağı. Reşadiye Mahallesi, Datça / Muğla.'
LOGO_ALT = 'Datça Köy Ürünleri'
LOGO_FULL_ALT = 'Datça Köy Ürünleri'
NEWS_H = ('Datça Köy Ürünleri bültenine katılın,', 'yeni hasattan ve kampanyalardan ilk siz haberdar olun.')
PACK = 'şişe'

# ------------------------------------------------------------------ anasayfa (şablonun orman sahnesi, ölçüler aynı)
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 470
PODIUM = [('kekik-bali', 311, 685, 280), ('limonlu', 548, 605, 290), ('cam-bali', 835, 670, 340), ('soguk-sikim', 1137, 605, 290), ('cilek-receli', 1370, 690, 215)]
PODIUM_LBL = [(311, 780), (548, 700), (835, 765), (1137, 700), (1370, 785)]
PODIUM_C = 2
PODIUM_RIM = '#ffd9a0'
HERO_TITLE_TOP = 150
HERO_BAR_TOP = 884
HERO_BG = '#7a6a48'

HOME_TITLE = 'Datça Köy Ürünleri | 1948’den beri Datça’dan bal, zeytinyağı ve reçel'
HOME_DESC = 'Datça Köy Ürünleri: Yarımada’nın çam ve kekik balları, soğuk sıkım zeytinyağları, çeşnili zeytinyağları ve şekersiz reçeller.'
HERO = dict(
    l1='Yarımada’nın', l2='bal ve zeytini.',
    sr='Datça Köy Ürünleri: 1948’den beri Datça’dan bal, zeytinyağı ve reçel.',
    hint='1948’den beri · Datça, Muğla',
    tip_c='Fareyle çevir · tıkla, incele', tip='Fareyle çevir · tıkla, seç', tip_t='Kaydır, ürünü değiştir',
)
CHAPTERS = [('anasayfa', 'Ürününü seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Şişeyi çevir', 'light'),
            ('freeze-dry', 'Nasıl sıkılır?', 'light'), ('her-an', 'Sofrada', 'light'), ('urunler', 'Tüm ürünler', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['cam-bali', 'kekik-bali', 'narenciye-bali', 'soguk-sikim', 'memecik', 'limonlu', 'aci-biberli', 'cilek-receli', 'visne-receli']
TURN = dict(
    eye='Şişeyi çevirin', l1='Datça’dan,', l2='doğrudan sofraya.',
    lead='Şişeyi ya da kavanozu sürükleyip çevirin. Bal, zeytin ve badem; 1948’den bu yana aynı Yarımada’dan, aynı ailenin tesislerinden.',
    ticks=[('Soğuk sıkım', 'Zeytinler 26 dereceyi geçmeden sıkılır.'),
           ('Yarımada’dan', 'Datça’da yetişen zeytin ve bal.'),
           ('1948’den beri', 'Sındı Köyü’ndeki taş mengeneden bugüne.')],
)
FD = dict(
    eye='Zeytinyağı nasıl sıkılır?', l1='Taş mengeneden', l2='soğuk sıkıma.',
    lead='Datça Köy Ürünleri’nde ilk zeytinyağı 1949’da, Sındı Köyü’ndeki insan gücüyle çalışan taş mengenede sıkıldı. Bugün yeni hasat edilen zeytinler günlük olarak, 26 dereceyi geçmeden soğuk sıkım yöntemiyle işleniyor.',
    cta='Hikayemiz',
    steps=[('leaf', 'Hasat edilir', 'Yarımada’da yetişen zeytinler.'),
           ('drop', 'Sıkılır', 'Aynı gün, 26 °C’yi geçmeden.'),
           ('sun', 'Şişelenir', 'Datça’daki tesislerde.')],
    chips=[('1949', 'ilk sıkım'), ('26 °C', 'altında')],
    big=dict(to=1948, pre='', lbl='’den beri', sub='(Datça, Sındı Köyü)'),
)
ANY = dict(eye='Sofrada', l1='Kahvaltıdan', l2='akşam yemeğine.')
MOMENTS = [('sun', 'Kahvaltıda'), ('leaf', 'Salatada'), ('case', 'Hediye'), ('drop', 'Çayda'), ('car', 'Yolda'), ('school', 'Beslenmede')]
USES = [('cam-bali', 'Kahvaltıda', '400 g', 'Tereyağıyla çam balı.'),
        ('soguk-sikim', 'Salatada', '750 ml', 'Soğuk sıkım Datça zeytinyağı.'),
        ('limonlu', 'Mezede', '250 ml', 'Limonlu zeytinyağıyla son dokunuş.'),
        ('cilek-receli', 'Kahvaltıda', '290 g', 'Şekersiz çilek reçeli.')]
SETS = dict(eye='Tüm ürünler', l1='Bal, zeytinyağı, reçel:', l2='{n} Datça lezzeti.')
END = dict(eye='Aramıza katılın', l1='Yeni hasattan', l2='ilk siz haberdar olun.', wa='Sipariş, toptan ve mağaza bilgisi için')

# ------------------------------------------------------------------ ürün sayfası
PDP = dict(
    head='Yarımada’nın <em>bal ve zeytini.</em>',
    nut_tick='Ürün bilgisi ambalajda',
    nut_src='Besin değerleri için lütfen ambalajı esas alın.',
    ship='3000 TL ve üzeri alışverişlerde kargo ücretsiz.',
)
SHOP_TITLE = 'Mağaza | Datça Köy Ürünleri'
SHOP_DESC = 'Datça Köy Ürünleri: ballar, zeytinyağları, çeşnili zeytinyağları ve şekersiz reçeller.'

# ------------------------------------------------------------------ hikayemiz
ABOUT = dict(
    title='Hikayemiz | Datça Köy Ürünleri',
    desc='Datça Köy Ürünleri: 1948’de Datça’da başlayan bal, badem ve zeytinyağı hikayesi.',
    eye='Bizim hikayemiz',
    lead='Hikayemiz 1948’de, Muğla’nın cennet köşesi Datça’da, nam-ı diğer Yarımada’da başladı.',
    jars=['kekik-bali', 'soguk-sikim', 'cam-bali'],
    s_eye='1948’den bugüne', s_l1='Taş mengeneden', s_l2='modern tesislere.',
    prose=['Mehmet Ünal’ın Sındı Köyü’nde temelini attığı, insan gücüyle çalışan mengen (geleneksel taş zeytinyağı işliği) tesislerinde ilk zeytinyağı üretimine <b>1949</b>’da başlandı. Sonraki yıllarda un değirmeni kuruldu; 1983-84’te badem ve bal üretimi devreye alındı.',
           '1996’ya kadar bal, badem ve zeytinyağı toptan satıldı; 1996’da ilk perakende mağaza açıldı. 2006’da taş baskı mengene yerini modern kontinü sisteme bıraktı. 2015’te Reşadiye Mahallesi’ndeki yeni üretim ve satış tesisleri, 2019’da iki yeni zeytinyağı tesisi, 2020’de Türkiye’de bir ilk olan Badem Kırma İşleme Paketleme Tesisi hizmete girdi.',
           '2010’dan bu yana e-ticaretle Türkiye’nin dört bir yanına ulaşıyoruz. Yarımada’nın bize sunduğu doğal hazineyi saygıyla ve özenle çoğaltarak paylaşmaya devam ediyoruz.'],
    steps=[('leaf', '1949', 'Sındı Köyü’nde ilk zeytinyağı.'),
           ('drop', '1983', 'Bal ve badem üretimi.'),
           ('sun', '2015', 'Reşadiye’deki yeni tesisler.'),
           ('truck', '2020', 'Badem kırma ve paketleme tesisi.')],
    c_eye='Ürünler', c_l1='Bal, badem,', c_l2='zeytin ve zeytinyağı.',
    c_lead='Ballardan zeytinyağına, bademli ürünlerden gazozlara.',
    cats=[('Ballar', 'Çam, kekik, çiçek, narenciye, kekik & diken ve sırlı bal.'),
          ('Zeytinyağı', 'Soğuk sıkım, memecik ve çeşnili zeytinyağları.'),
          ('Badem', 'Datça bademi ve bademli ürünler: kurabiye, badem şekeri.'),
          ('Reçel & pekmez', 'Şekersiz reçeller, üzüm ve karadut pekmezi, keçiboynuzu özü.')],
    picks=['cam-bali', 'soguk-sikim', 'limonlu', 'cilek-receli'], picks_h='En sevilenler',
)
CONTACT_LEAD = 'Sipariş, toptan ve mağaza bilgisi için bizi arayabilir ya da e-posta gönderebilirsiniz. Telefon: 0252 712 30 30 · 0542 712 30 30 · 0252 712 83 18 · 0541 712 83 18.'

# logo koyu sahnede okunsun diye krem bir kapsül
EXTRA_CSS = '''
.hero__title .ln span, .hero__title em { color: #fff !important; -webkit-text-fill-color: #fff !important; text-shadow: 0 2px 22px rgba(0, 0, 0, .5), 0 1px 3px rgba(0, 0, 0, .4); }
.hdr__logo { background: #fbf7ec; border-radius: 999px; padding: 4px 16px; box-shadow: 0 10px 26px -12px rgba(0, 0, 0, .45); }
'''
