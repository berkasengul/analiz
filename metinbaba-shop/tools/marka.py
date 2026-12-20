"""
MARKA DOSYASI — Metin Baba 1948 (Mersin). Şablon: ../sablon (Freshbak tasarımı).

Kaynaklar (Aralık 2026): metinbaba.com.tr ürün sayfaları (adlar, gramajlar, KDV dahil fiyatlar, ürün açıklamaları,
kullanım önerileri), anasayfa ve alt bilgi. Sitede besin değeri tablosu yok; bu yüzden besin tablosu boş kalır (uydurulmaz).
Görseller: metinbaba.com.tr ürün fotoğraflarından kavanoz kesimi (silüet simetrik); kapak üstü altın renk diskle çizilir.
3D: kavanoz (tools/jar.py). Anasayfa sahnesi: Akdeniz zeytinliği (Datça demosundaki sahne).
"""

# ------------------------------------------------------------------ kimlik
BRAND = 'Metin Baba 1948'
SITE = 'Metin Baba 1948'
WORD = 'metinbaba'
CART_KEY = 'metinbaba-cart-v1'
THEME_COLOR = '#3a0f12'
FREE_SHIP = 0
FREE_SHIP_NOTE = 'Tahin, pekmez ve bal; cam kavanozda'
SOURCE_NOTE = 'Tasarım önizlemesi: ürünler ve fiyatlar metinbaba.com.tr’den alınmıştır (KDV dahil).'
ORIGIN = ('Mersin’de üretilir', 'Mersin')

CONTACT = {
    'tel': '0324 676 41 42', 'tel_href': 'tel:+903246764142',
    'mail': 'info@metinbaba.com.tr', 'mail_href': 'mailto:info@metinbaba.com.tr',
    'web': 'metinbaba.com.tr', 'web_href': 'https://www.metinbaba.com.tr/',
    'ig': '@metinbaba1948', 'ig_href': 'https://www.instagram.com/metinbaba1948/',
    'yt_href': 'https://twitter.com/metinbaba1948',
    'fb_href': 'https://twitter.com/metinbaba1948',
    'addr': 'Nacarlı OSB Mah. Cumhuriyet Blv. No: 9, Akdeniz / Mersin',
    'maker': 'Metin Baba 1948',
    'map_q': 'Nacarlı OSB Cumhuriyet Bulvarı 9 Akdeniz Mersin',
}
SOCIAL = [('ig_href', 'insta', 'Instagram')]

# ------------------------------------------------------------------ görseller (tools/.cache/src)
LOGO = 'logo.png'
LOGO_CROP_H = None
STAGE_EXT = 'mirror'
HERO_PHOTO = 'hero-photo.png'
LOGO_W, LOGO_H = 132, 39
LOGO_FULL_W, LOGO_FULL_H = 170, 50
IMG_PATTERN = 'img/{id}--{k}'
PRODUCT_URL = 'https://www.metinbaba.com.tr/'

RECOLOR = dict(hue=352, sat=1.0, light_hue=38, light_sat=0.85)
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
GOLD = '#c9a043'
USE_T = ['Tahini pekmezle karıştırın: ideali %60 tahin, %40 pekmez.', 'Oda sıcaklığında saklayın.', 'Yağ üste çıkarsa kavanozu çalkalayın.']
USE_P = ['Beyaz şeker yerine içecek ve yiyeceklere katın.', 'Tahinle karıştırıp kahvaltıda yiyin.', 'Kapağı açıldıktan sonra buzdolabında saklayın.']
USE_B = ['Kahvaltıda ekmeğe sürün.', 'Oda sıcaklığında saklayın.']
SHARED = 'Metin Baba 1948 ürünleri Mersin’de üretilir ve cam kavanozda gelir.'


def kavanoz(id_, slug, name, col, tile, net, p, d0, d1, use, facts, tg=()):
    ITEMS.append(dict(
        id=id_, slug=slug, t=f'{name} {net}', short=name, sub=f'{net} · cam kavanoz', col=col, k='jar', cap=GOLD, pack='kavanoz',
        p=p, av=True, back=None, gal=[], tile=tile, c=light(tile), dk=dark(tile), net=net, nut=None, tg=list(tg),
        facts=[(net, 'cam kavanoz')] + list(facts),
        d=[d0, d1, SHARED], use=use))


T0 = 'Metin Baba 1948 Tahin, %100 susamdan üretilmiştir ve tamamen doğaldır. Katkı maddesi içermez.'
T1 = 'Oda sıcaklığında muhafaza edildiğinde bozulmaz; yağın üste çıkması dışında bir değişikliğe uğramaz.'
P0 = ('Kıvamı yoğun, rengi koyu Metin Baba 1948 Üzüm Pekmezi, Akdeniz Bölgesi üzümlerinden üretilir. Kapalı ve vakumlu '
      'özel pişirme tekniğiyle, 70 derecenin üzerine çıkarılmayan ısıda pişirilir.')
P1 = 'Kapağı açıldıktan sonra buzdolabında saklanmalıdır.'
kavanoz('tahin-600', 'tahin-600-gr', 'Tahin', 'tahin', '#d9b26a', '600 g', 220, T0, T1, USE_T,
        [('%100', 'susam'), ('0', 'katkı maddesi')], tg=['Çok satan'])
kavanoz('tahin-300', 'tahin-300-gr', 'Tahin', 'tahin', '#e3c27c', '300 g', 115, T0, T1, USE_T,
        [('%100', 'susam'), ('0', 'katkı maddesi')])
kavanoz('pekmez-700', 'uzum-pekmezi-700-gr', 'Üzüm Pekmezi', 'pekmez', '#7a2e4a', '700 g', 160, P0, P1, USE_P,
        [('%100', 'doğal'), ('70°C', 'altında pişirme')])
kavanoz('pekmez-400', 'uzum-pekmezi-400-gr', 'Üzüm Pekmezi', 'pekmez', '#8e3a5a', '400 g', 99, P0, P1, USE_P,
        [('%100', 'doğal'), ('70°C', 'altında pişirme')])
kavanoz('bal-750', 'cicek-bali-750-gr', 'Süzme Çiçek Balı', 'bal', '#e7a22b', '750 g', 440,
        'Akdeniz ve Doğu Anadolu’nun kır çiçeklerinden elde edilen süzme çiçek balı.',
        'Oda sıcaklığında saklayın.', USE_B, [('Süzme', 'çiçek balı')])

COLLECTIONS = {
    'tahin': ('Tahinler', 'Tahin', '%100 susamdan, katkısız tahin; 300 g ve 600 g kavanoz.'),
    'pekmez': ('Pekmezler', 'Pekmez', 'Akdeniz üzümlerinden, düşük ısıda pişirilmiş üzüm pekmezi.'),
    'bal': ('Ballar', 'Bal', 'Süzme çiçek balı.'),
}
COL_ORDER = ['tahin', 'pekmez', 'bal']
SERGI_GROUPS = [('tum', 'Tümü'), ('tahin', 'Tahin'), ('pekmez', 'Pekmez'), ('bal', 'Bal')]

# ------------------------------------------------------------------ menü ve arama
NAV = [('magaza.html', 'ürünler'), ('magaza.html?c=tahin', 'tahin'), ('magaza.html?c=pekmez', 'pekmez'),
       ('magaza.html?c=bal', 'bal'), ('hakkimizda.html', 'hikayemiz'), ('iletisim.html', 'iletişim')]
SEARCH_PH = 'Tahin, pekmez, bal…'
SEARCH_POP = [('Tahin', 'c=tahin'), ('Üzüm pekmezi', 'c=pekmez'), ('Çiçek balı', 'c=bal')]
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('Kişisel veriler politikası', '#'), ('İptal ve iade şartları', '#')]

FOOTER_BLURB = '1948’den beri tahin, pekmez ve bal. Akdeniz / Mersin.'
LOGO_ALT = 'Metin Baba 1948'
LOGO_FULL_ALT = 'Metin Baba 1948'
NEWS_H = ('Metin Baba bültenine katılın,', 'kampanya ve duyurulardan ilk siz haberdar olun.')
PACK = 'kavanoz'

# ------------------------------------------------------------------ anasayfa (Akdeniz zeytinliği sahnesi)
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 470
PODIUM = [('tahin-300', 311, 700, 230), ('pekmez-400', 548, 612, 250), ('tahin-600', 835, 692, 270), ('pekmez-700', 1137, 612, 245), ('bal-750', 1370, 706, 235)]
PODIUM_LBL = [(311, 780), (548, 700), (835, 765), (1137, 700), (1370, 785)]
PODIUM_C = 2
PODIUM_RIM = '#ffd9a0'
HERO_TITLE_TOP = 150
HERO_BAR_TOP = 884
HERO_BG = '#7a6a48'

HOME_TITLE = 'Metin Baba 1948 | Tahin, pekmez ve bal'
HOME_DESC = 'Metin Baba 1948: %100 susamdan katkısız tahin, Akdeniz üzümlerinden üzüm pekmezi ve süzme çiçek balı. Mersin.'
HERO = dict(
    l1='1948’den beri,', l2='tahin ve pekmez.',
    sr='Metin Baba 1948: tahin, üzüm pekmezi ve çiçek balı.',
    hint='Tahin · üzüm pekmezi · çiçek balı',
    tip_c='Fareyle çevir · tıkla, incele', tip='Fareyle çevir · tıkla, seç', tip_t='Kaydır, kavanozunu değiştir',
)
CHAPTERS = [('anasayfa', 'Kavanozunu seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Kavanozu çevir', 'light'),
            ('freeze-dry', 'Nasıl yapılır?', 'light'), ('her-an', 'Her an', 'light'), ('urunler', 'Tüm ürünler', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['tahin-600', 'pekmez-700', 'bal-750', 'tahin-300', 'pekmez-400']
TURN = dict(
    eye='Kavanozu çevirin', l1='%100', l2='susamdan.',
    lead='Kavanozu sürükleyip çevirin. Metin Baba 1948 Tahin, %100 susamdan üretilir ve tamamen doğaldır; katkı maddesi içermez.',
    ticks=[('Katkısız', 'Katkı maddesi içermez.'),
           ('%100 susam', 'Tamamen doğal.'),
           ('Oda sıcaklığında', 'Muhafaza edildiğinde bozulmaz.')],
)
FD = dict(
    eye='Nasıl yapılır?', l1='Düşük ısıda,', l2='vakumla pişer.',
    lead='Üzüm pekmezi Akdeniz Bölgesi üzümlerinden, kapalı ve vakumlu özel pişirme tekniğiyle, 70 derecenin üzerine çıkarılmayan ısıda üretilir.',
    cta='Hikayemiz',
    steps=[('leaf', 'Seçilir', 'Akdeniz üzümleri.'),
           ('sun', 'Pişirilir', 'Kapalı, vakumlu kazanda.'),
           ('drop', 'Dolar', '70°C altında, cam kavanoza.')],
    chips=[('70°C', 'altında'), ('%100', 'doğal')],
    big=dict(to=1948, pre='', lbl='’den beri', sub='(tahin, pekmez ve bal)'),
)
ANY = dict(eye='Her an', l1='Karıştır,', l2='sür, tatlandır.')
MOMENTS = [('sun', 'Kahvaltıda'), ('leaf', 'Tatlıda'), ('school', 'Beslenmede'), ('case', 'Ofiste'), ('car', 'Yolda'), ('dumbbell', 'Sporda')]
USES = [('tahin-600', 'Tahin-pekmez', '600 g', '%60 tahin, %40 pekmez: ideal karışım.'),
        ('pekmez-700', 'Şeker yerine', '700 g', 'İçeceklere ve tatlılara bir kaşık pekmez.'),
        ('bal-750', 'Kahvaltıda', '750 g', 'Süzme çiçek balı, ekmeğin üstüne.'),
        ('tahin-300', 'Küçük kavanoz', '300 g', 'Pekmezle karıştırıp ekmeğe sürün.')]
SETS = dict(eye='Tüm ürünler', l1='Tahin, pekmez, bal:', l2='{n} kavanoz Metin Baba.')
END = dict(eye='Aramıza katılın', l1='Kampanyalardan', l2='ilk siz haberdar olun.', wa='Sipariş ve toplu alım için')

# ------------------------------------------------------------------ ürün sayfası
PDP = dict(
    head='1948’den beri, <em>tahin ve pekmez.</em>',
    nut_tick='Besin değerleri ambalajda',
    nut_line=lambda n: '',
    nut_src='Besin değerleri için lütfen ambalajı esas alın.',
    ship='Sipariş ve toplu alım için bizi arayabilirsiniz.',
)
SHOP_TITLE = 'Mağaza | Metin Baba 1948'
SHOP_DESC = 'Metin Baba 1948: tahin, üzüm pekmezi ve süzme çiçek balı; cam kavanozda.'

# ------------------------------------------------------------------ hakkımızda
ABOUT = dict(
    title='Hikayemiz | Metin Baba 1948',
    desc='Metin Baba 1948: Mersin’den tahin, pekmez ve bal.',
    eye='Mersin’den, 1948’den beri',
    lead='Tahin, pekmez, helva ve bal: Akdeniz’in tatları cam kavanozda.',
    jars=['pekmez-700', 'tahin-600', 'bal-750'],
    s_eye='Farkımız', s_l1='Az malzeme,', s_l2='doğal tat.',
    prose=['Metin Baba 1948 Tahin <b>%100 susamdan</b> üretilir ve katkı maddesi içermez.',
           'Üzüm pekmezi Akdeniz Bölgesi üzümlerinden, kapalı ve vakumlu kazanda <b>70 derecenin altında</b> pişirilir.',
           'Tahini pekmezle karıştırın: ideal karışım %60 tahin, %40 pekmezdir.'],
    steps=[('leaf', 'Seçilir', 'Susam ve Akdeniz üzümleri.'),
           ('sun', 'İşlenir', 'Düşük ısıda, vakumla.'),
           ('drop', 'Dolar', 'Cam kavanoza.'),
           ('truck', 'Yola çıkar', 'Mersin’den kapınıza.')],
    c_eye='Ürünler', c_l1='Tahin, pekmez', c_l2='ve bal.',
    c_lead='Kavanoz tahin, üzüm pekmezi ve çiçek balının yanında helvalar ve hediyelikler.',
    cats=[('Tahin', '300 g, 600 g ve 1450 g kavanoz.'),
          ('Pekmez', 'Üzüm pekmezi; 400 g, 700 g ve 1900 g.'),
          ('Bal', 'Süzme çiçek balı; 750 g ve 2000 g.'),
          ('Helva', 'Paket ve kutu helvalar.')],
    picks=['tahin-600', 'pekmez-700', 'bal-750', 'pekmez-400'], picks_h='Kavanozlar',
)
CONTACT_LEAD = 'Sipariş ve toplu alım için bizi arayabilir ya da e-posta gönderebilirsiniz.'

EXTRA_CSS = '''
.hero__title .ln span { color: #4a0d12 !important; -webkit-text-fill-color: #4a0d12 !important; text-shadow: none; } .hero__title em { color: #c8202a !important; -webkit-text-fill-color: #c8202a !important; text-shadow: none; }
.hdr__logo { background: transparent; box-shadow: none; padding: 0; }
'''
