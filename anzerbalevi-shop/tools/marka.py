"""
MARKA DOSYASI — Anzer Balevi (Rize). Şablon: ../sablon (Freshbak tasarımı).

Kaynaklar (Aralık 2026): anzerbalevi.com ürün sayfaları (adlar, gramajlar, KDV dahil fiyatlar ve eski fiyatlar, ürün açıklamaları),
anasayfa ve alt bilgi. Sitede besin değeri tablosu yok; besin tablosu boş kalır.
Görseller: anzerbalevi.com ürün fotoğraflarından kavanoz kesimi. Anasayfa sahnesi: ahşap tezgâh (Mom's demosundaki sahne).
"""

# ------------------------------------------------------------------ kimlik
BRAND = 'Anzer Balevi'
SITE = 'Anzer Balevi'
WORD = 'anzer'
CART_KEY = 'anzer-cart-v1'
THEME_COLOR = '#2a1a08'
FREE_SHIP = 2500
FREE_SHIP_NOTE = 'anzerbalevi.com’daki kargo koşulu'
SOURCE_NOTE = 'Tasarım önizlemesi: ürünler ve fiyatlar anzerbalevi.com’dan alınmıştır (KDV dahil).'
ORIGIN = ('Rize’den gelir', 'Rize')

CONTACT = {
    'tel': '0533 045 46 53', 'tel_href': 'tel:+905330454653',
    'mail': 'anzerbalevi@gmail.com', 'mail_href': 'mailto:anzerbalevi@gmail.com',
    'web': 'anzerbalevi.com', 'web_href': 'https://www.anzerbalevi.com/',
    'ig': '@anzer_balevi', 'ig_href': 'https://www.instagram.com/anzer_balevi/',
    'yt_href': 'https://www.youtube.com/@anzerbalevi',
    'fb_href': 'https://www.facebook.com/anzer_balevi',
    'addr': 'Çarşı Mah. Osman Karavin Cad. No: 6/J, 53000 Merkez / Rize',
    'maker': 'Anzer Balevi',
    'map_q': 'Osman Karavin Caddesi 6 Rize',
}
SOCIAL = [('ig_href', 'insta', 'Instagram')]

# ------------------------------------------------------------------ görseller (tools/.cache/src)
LOGO = 'logo.png'
LOGO_CROP_H = None
STAGE_EXT = 'edge'
HERO_PHOTO = 'hero-photo.png'
LOGO_W, LOGO_H = 117, 45
LOGO_FULL_W, LOGO_FULL_H = 156, 60
IMG_PATTERN = 'img/{id}--{k}'
PRODUCT_URL = 'https://www.anzerbalevi.com/'

RECOLOR = dict(hue=30, sat=1.0, light_hue=38, light_sat=0.85)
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
GOLD = '#d6a23a'
USE_B = ['Kahvaltıda kaşıkla ya da ekmekle yiyin.', 'Oda sıcaklığında saklayın; kristalleşmesi doğaldır.', 'Bir yaşından küçük bebeklere verilmez.']
SHARED = 'Anzer Balevi, S.S. Anzer Balı Kooperatifi’nin resmi Anzer balı satış sitesidir.'


def kavanoz(id_, slug, name, col, tile, net, p, old, d0, d1, use, facts, tg=()):
    ITEMS.append(dict(
        id=id_, slug=slug, t=f'{name} {net}', short=name, sub=f'{net} · cam kavanoz', col=col, k='jar', cap=GOLD, pack='kavanoz',
        p=p, old=old, av=True, back=None, gal=[], tile=tile, c=light(tile), dk=dark(tile), net=net, nut=None, tg=list(tg),
        facts=[(net, 'cam kavanoz')] + list(facts),
        d=[d0, d1, SHARED], use=use))


A0 = ('Anzer balı, İkizdere’nin Ballıköy ve Çiçekli köylerinde, Anzer vadisinde 1.750 ile 3.150 metre yükseklikte '
      'açan çiçeklerden üretilen süzme çiçek balıdır.')
A1 = ('Anzer Balı menşe adıyla tescillidir (tescil no 676, 16.02.2021). Rize Arıcılar Birliği tesislerinde kavanozlanır; '
      'kavanoz anzerkontrol.com.tr üzerinden doğrulanabilir. Kristalleşebilir.')
AF = [('No 676', 'menşe adı tescili'), ('3.150 m', 'yüksekliğe kadar')]
K0 = 'Bee Macahel kestane balı Artvin Macahel’den gelir. Koyu renkli, hafif buruk tatlıdır.'
K1 = 'Geç kristalleşir.'
kavanoz('anzer970', 'anzer-bali-970-g', 'Anzer Balı', 'anzer', '#d99a2b', '970 g', 7000, 7250, A0, A1, USE_B, AF, tg=['Menşe adı tescilli'])
kavanoz('anzer250', 'anzer-bali-250-g', 'Anzer Balı', 'anzer', '#e0a83a', '250 g', 1750, 2000, A0, A1, USE_B, AF)
kavanoz('kestane970', 'bee-macahel-kestane-bali-970-g', 'Kestane Balı', 'kestane', '#5a2a14', '970 g', 2500, 2750, K0, K1, USE_B,
        [('Macahel', 'Artvin'), ('Geç', 'kristalleşir')])
kavanoz('kestane500', 'bee-macahel-kestane-bali-500-g', 'Kestane Balı', 'kestane', '#6e3418', '500 g', 1250, 1500, K0, K1, USE_B,
        [('Macahel', 'Artvin'), ('Geç', 'kristalleşir')])
kavanoz('kackar970', 'bee-kackar-cicek-bali-970-g', 'Kaçkar Çiçek Balı', 'kackar', '#e2a13a', '970 g', 1200, 1700,
        'Bee Kaçkar süzme çiçek balı.', 'Oda sıcaklığında saklayın.', USE_B,
        [('Süzme', 'çiçek balı')])

COLLECTIONS = {
    'anzer': ('Anzer balı', 'Anzer balı', 'Menşe adı tescilli Anzer balı; 250 g ve 970 g kavanoz.'),
    'kestane': ('Kestane balı', 'Kestane balı', 'Artvin Macahel’den Bee Macahel kestane balı.'),
    'kackar': ('Çiçek balı', 'Çiçek balı', 'Bee Kaçkar süzme çiçek balı.'),
}
COL_ORDER = ['anzer', 'kestane', 'kackar']
SERGI_GROUPS = [('tum', 'Tümü'), ('anzer', 'Anzer'), ('kestane', 'Kestane'), ('kackar', 'Çiçek')]

# ------------------------------------------------------------------ menü ve arama
NAV = [('magaza.html', 'ürünler'), ('magaza.html?c=anzer', 'anzer balı'), ('magaza.html?c=kestane', 'kestane balı'),
       ('magaza.html?c=kackar', 'çiçek balı'), ('hakkimizda.html', 'hikayemiz'), ('iletisim.html', 'iletişim')]
SEARCH_PH = 'Anzer balı, kestane balı…'
SEARCH_POP = [('Anzer balı', 'c=anzer'), ('Kestane balı', 'c=kestane'), ('Çiçek balı', 'c=kackar')]
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('Kişisel veriler politikası', '#'), ('İptal ve iade şartları', '#')]

FOOTER_BLURB = 'S.S. Anzer Balı Kooperatifi’nin resmi Anzer balı satış sitesi. Rize.'
LOGO_ALT = 'Anzer Balevi'
LOGO_FULL_ALT = 'Anzer Balevi'
NEWS_H = ('Anzer Balevi bültenine katılın,', 'kampanya ve duyurulardan ilk siz haberdar olun.')
PACK = 'kavanoz'

# ------------------------------------------------------------------ anasayfa (ahşap tezgâh sahnesi)
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 520
PODIUM = [('kackar970', 276, 667, 292), ('kestane500', 512, 693, 336), ('anzer970', 835, 735, 392), ('kestane970', 1158, 693, 336), ('anzer250', 1395, 667, 292)]
PODIUM_LBL = [(276, 762), (512, 788), (835, 830), (1158, 788), (1395, 762)]
PODIUM_C = 2
PODIUM_RIM = '#ffe9c2'
HERO_TITLE_TOP = 150
HERO_BAR_TOP = 884
HERO_BG = '#b08a5e'

HOME_TITLE = 'Anzer Balevi | Menşe adı tescilli Anzer balı'
HOME_DESC = 'Anzer Balevi: S.S. Anzer Balı Kooperatifi’nin resmi satış sitesi. Anzer balı, kestane balı ve çiçek balı.'
HERO = dict(
    l1='Anzer vadisinden,', l2='tescilli Anzer balı.',
    sr='Anzer Balevi: Anzer balı, kestane balı ve çiçek balı.',
    hint='Anzer balı · kestane balı · çiçek balı',
    tip_c='Fareyle çevir · tıkla, incele', tip='Fareyle çevir · tıkla, seç', tip_t='Kaydır, kavanozunu değiştir',
)
CHAPTERS = [('anasayfa', 'Kavanozunu seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Kavanozu çevir', 'light'),
            ('freeze-dry', 'Nereden gelir?', 'light'), ('her-an', 'Her an', 'light'), ('urunler', 'Tüm ürünler', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['anzer970', 'kestane970', 'kackar970', 'anzer250', 'kestane500']
TURN = dict(
    eye='Kavanozu çevirin', l1='Tescil no 676:', l2='gerçek Anzer balı.',
    lead='Kavanozu sürükleyip çevirin. Anzer balı menşe adıyla tescillidir ve her kavanoz anzerkontrol.com.tr üzerinden doğrulanabilir.',
    ticks=[('Menşe adı tescilli', '16.02.2021, no 676.'),
           ('Kooperatiften', 'S.S. Anzer Balı Kooperatifi.'),
           ('Doğrulanabilir', 'anzerkontrol.com.tr')],
)
FD = dict(
    eye='Nereden gelir?', l1='1.750 metreden,', l2='3.150 metreye.',
    lead='Anzer balı İkizdere’nin Ballıköy ve Çiçekli köylerinde, Anzer vadisinin yüksek yaylalarında açan çiçeklerden üretilir ve Rize Arıcılar Birliği tesislerinde kavanozlanır.',
    cta='Hikayemiz',
    steps=[('leaf', 'Toplanır', 'Anzer vadisi çiçeklerinden.'),
           ('sun', 'Süzülür', 'Süzme çiçek balı.'),
           ('drop', 'Dolar', 'Rize Arıcılar Birliği tesislerinde.')],
    chips=[('No 676', 'menşe adı'), ('3.150 m', 'yükseklik')],
    big=dict(to=676, pre='No ', lbl='', sub='(Anzer Balı menşe adı tescili)'),
)
ANY = dict(eye='Her an', l1='Kahvaltıda,', l2='kaşık kaşık.')
MOMENTS = [('sun', 'Kahvaltıda'), ('leaf', 'Tatlıda'), ('school', 'Beslenmede'), ('case', 'Ofiste'), ('car', 'Yolda'), ('dumbbell', 'Sporda')]
USES = [('anzer970', 'Anzer balı', '970 g', 'Menşe adı tescilli, büyük kavanoz.'),
        ('anzer250', 'Tadım boyu', '250 g', 'Anzer balını tatmak ya da hediye için.'),
        ('kestane970', 'Kestane balı', '970 g', 'Koyu renkli, hafif buruk.'),
        ('kackar970', 'Çiçek balı', '970 g', 'Bee Kaçkar süzme çiçek balı.')]
SETS = dict(eye='Tüm ürünler', l1='Anzer, kestane, çiçek:', l2='{n} kavanoz Anzer Balevi.')
END = dict(eye='Aramıza katılın', l1='Kampanyalardan', l2='ilk siz haberdar olun.', wa='Sipariş ve bilgi için')

# ------------------------------------------------------------------ ürün sayfası
PDP = dict(
    head='Anzer vadisinden, <em>tescilli bal.</em>',
    nut_tick='Besin değerleri ambalajda',
    nut_line=lambda n: '',
    nut_src='Besin değerleri için lütfen ambalajı esas alın.',
    ship='Siparişler 2 iş günü içinde kargoya verilir.',
)
SHOP_TITLE = 'Mağaza | Anzer Balevi'
SHOP_DESC = 'Anzer Balevi: Anzer balı, kestane balı ve çiçek balı; cam kavanozda.'

# ------------------------------------------------------------------ hakkımızda
ABOUT = dict(
    title='Hikayemiz | Anzer Balevi',
    desc='Anzer Balevi: S.S. Anzer Balı Kooperatifi’nin resmi Anzer balı satış sitesi.',
    eye='Rize’den, kooperatiften',
    lead='S.S. Anzer Balı Kooperatifi’nin resmi Anzer balı satış sitesi.',
    jars=['kestane970', 'anzer970', 'kackar970'],
    s_eye='Farkımız', s_l1='Tescilli,', s_l2='doğrulanabilir.',
    prose=['Anzer balı <b>menşe adıyla tescillidir</b> (tescil no 676, 16.02.2021).',
           'Bal, İkizdere’nin Ballıköy ve Çiçekli köylerinde <b>1.750 ile 3.150 metre</b> arasındaki Anzer vadisinden gelir.',
           'Kavanozlar Rize Arıcılar Birliği tesislerinde dolar ve <b>anzerkontrol.com.tr</b> üzerinden doğrulanabilir.'],
    steps=[('leaf', 'Toplanır', 'Anzer vadisinde.'),
           ('sun', 'Süzülür', 'Süzme çiçek balı.'),
           ('drop', 'Dolar', 'Rize Arıcılar Birliği.'),
           ('truck', 'Yola çıkar', '2 iş günü içinde.')],
    c_eye='Ürünler', c_l1='Anzer, kestane', c_l2='ve çiçek balı.',
    c_lead='Anzer balının yanında Bee Macahel kestane balı ve Bee Kaçkar çiçek balı.',
    cats=[('Anzer balı', '250 g, 500 g ve 970 g kavanoz.'),
          ('Kestane balı', 'Bee Macahel; 500 g ve 970 g.'),
          ('Çiçek balı', 'Bee Kaçkar; 500 g ve 970 g.')],
    picks=['anzer970', 'kestane970', 'kackar970', 'anzer250'], picks_h='Kavanozlar',
)
CONTACT_LEAD = 'Sipariş ve bilgi için bizi arayabilir, WhatsApp’tan yazabilir ya da e-posta gönderebilirsiniz.'

EXTRA_CSS = '''
.hdr__logo { background: #fbf7ec; border-radius: 999px; padding: 6px 18px; box-shadow: 0 10px 26px -12px rgba(0, 0, 0, .45); }
'''
