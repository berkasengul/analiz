"""
MARKA DOSYASI — Köyceğiz Balı (Muğla). Şablon: ../sablon (Freshbak tasarımı).

Kaynaklar (Aralık 2026): koycegizbali.com ürün sayfaları (adlar, gramajlar, liste fiyatları, analiz değerleri,
ürün açıklamaları), anasayfa, koleksiyon sayfası ve alt bilgi. Sitede besin değeri tablosu yok; besin tablosu boş kalır.
Görseller: koycegizbali.com ürün fotoğraflarından kavanoz kesimi. Anasayfa sahnesi: Akdeniz terası (Antalya Reçelcisi demosundaki sahne).
"""

# ------------------------------------------------------------------ kimlik
BRAND = 'Köyceğiz Balı'
SITE = 'Köyceğiz Balı'
WORD = 'koycegiz'
CART_KEY = 'koycegiz-cart-v1'
THEME_COLOR = '#1f3f28'
FREE_SHIP = 1500
FREE_SHIP_NOTE = 'koycegizbali.com’daki kargo koşulu'
SOURCE_NOTE = 'Tasarım önizlemesi: ürünler, fiyatlar ve analiz değerleri koycegizbali.com’dan alınmıştır.'
ORIGIN = ('Köyceğiz’de üretilir', 'Muğla')

CONTACT = {
    'tel': '0 537 944 38 48', 'tel_href': 'tel:+905379443848',
    'mail': 'info@koycegizbali.com', 'mail_href': 'mailto:info@koycegizbali.com',
    'web': 'koycegizbali.com', 'web_href': 'https://www.koycegizbali.com/',
    'ig': '@koycegizbali', 'ig_href': 'https://www.instagram.com/koycegizbali/',
    'yt_href': 'https://www.youtube.com/@koycegizbali',
    'fb_href': 'https://www.facebook.com/koycegizbali',
    'addr': 'Cumhuriyet Mah. Ergüder Demir Cad. 7 Sk. No: 11, Toparlar Beldesi, Köyceğiz / Muğla',
    'maker': 'Köyceğiz Balı',
    'map_q': 'Toparlar Köyceğiz Muğla',
}
SOCIAL = [('ig_href', 'insta', 'Instagram')]

# ------------------------------------------------------------------ görseller (tools/.cache/src)
LOGO = 'logo.png'
LOGO_CROP_H = None
STAGE_EXT = 'mirror'
HERO_PHOTO = 'hero-photo.png'
LOGO_W, LOGO_H = 78, 50
LOGO_FULL_W, LOGO_FULL_H = 109, 70
IMG_PATTERN = 'img/{id}--{k}'
PRODUCT_URL = 'https://www.koycegizbali.com/'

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
GOLD = '#c9a043'
USE_C = ['Kahvaltıda ekmeğe sürün ya da yoğurda katın.', 'Oda sıcaklığında, ışık almayan bir yerde saklayın.', 'Bir yaşından küçük bebeklere verilmez.']
SHARED = 'Köyceğiz Balı 1981’den beri Köyceğiz’de, kendi kovanlarından bal üretir. Kırılmaz paketlemeyle gönderilir.'


def kavanoz(id_, slug, name, col, tile, net, p, d0, d1, use, facts, tg=()):
    ITEMS.append(dict(
        id=id_, slug=slug, t=f'{name} {net}', short=name, sub=f'{net} · cam kavanoz', col=col, k='jar', cap='#2f6b3a', pack='kavanoz',
        p=p, av=True, back=None, gal=[], tile=tile, c=light(tile), dk=dark(tile), net=net, nut=None, tg=list(tg),
        facts=[(net, 'cam kavanoz')] + list(facts),
        d=[d0, d1, SHARED], use=use))


C0 = ('Çam balı, Köyceğiz’in kızılçam ormanlarından gelen bir salgı balıdır. Arılar onu çiçek nektarından değil, basra böceğinin '
      '(Marchalina hellenica) çam ağaçlarında bıraktığı tatlı salgıdan üretir; koyu renkli ve yoğun aromalıdır.')
C1 = 'Muğla Çam Balı menşe adıyla tescillidir. Hasat 15 Ağustos ile 30 Kasım arasında yapılır.'
CF = [('436,46', 'mg/kg prolin'), ('640,9', 'mg GAE/kg fenolik')]
F0 = 'Süzme çiçek balı, arıların mevsim çiçeklerinin nektarından ürettiği baldır.'
F1 = 'Doğal ve katkısızdır; kendi kovanlarımızdan, arıcıdan doğrudan gelir.'
kavanoz('cam-850', 'cam-bali-850g', 'Süzme Çam Balı', 'cam', '#b5562a', '850 g', 850, C0, C1, USE_C, CF, tg=['Çok satan'])
kavanoz('cam-450', 'cam-bali-450g', 'Süzme Çam Balı', 'cam', '#c86a2c', '450 g', 520, C0, C1, USE_C, CF)
kavanoz('cam-250', 'cam-bali-250g', 'Süzme Çam Balı', 'cam', '#d0742e', '250 g', 330, C0, C1, USE_C, CF)
kavanoz('cam-45', 'cam-bali-45g', 'Çam Balı Deneme Boyu', 'cam', '#8a3a22', '45 g', 260, C0, C1, USE_C, CF)
kavanoz('cicek-850', 'cicek-bali-850g', 'Süzme Çiçek Balı', 'cicek', '#7a2e3a', '850 g', 850, F0, F1, USE_C,
        [('622,06', 'mg/kg prolin'), ('12,59', 'diastaz sayısı')], tg=['Çok satan'])

COLLECTIONS = {
    'cam': ('Çam balı', 'Çam balı', 'Kızılçam ormanlarından, katkısız ve soğuk süzme çam balı; 45 g’dan 850 g’a.'),
    'cicek': ('Çiçek balı', 'Çiçek balı', 'Mevsim çiçeklerinin nektarından süzme çiçek balı.'),
}
COL_ORDER = ['cam', 'cicek']
SERGI_GROUPS = [('tum', 'Tümü'), ('cam', 'Çam balı'), ('cicek', 'Çiçek balı')]

# ------------------------------------------------------------------ menü ve arama
NAV = [('magaza.html', 'ürünler'), ('magaza.html?c=cam', 'çam balı'), ('magaza.html?c=cicek', 'çiçek balı'),
       ('hakkimizda.html', 'hikayemiz'), ('iletisim.html', 'iletişim')]
SEARCH_PH = 'Çam balı, çiçek balı…'
SEARCH_POP = [('Çam balı', 'c=cam'), ('Çiçek balı', 'c=cicek')]
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('Kişisel veriler politikası', '#'), ('İptal ve iade şartları', '#')]

FOOTER_BLURB = '1981’den beri Köyceğiz’den çam balı ve çiçek balı.'
LOGO_ALT = 'Köyceğiz Balı'
LOGO_FULL_ALT = 'Köyceğiz Balı 1981'
NEWS_H = ('Köyceğiz Balı bültenine katılın,', 'kampanya ve duyurulardan ilk siz haberdar olun.')
PACK = 'kavanoz'

# ------------------------------------------------------------------ anasayfa (Akdeniz terası sahnesi)
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 500
PODIUM = [('cam-45', 252, 627, 285), ('cam-250', 503, 636, 310), ('cam-850', 836, 650, 330), ('cicek-850', 1167, 636, 310), ('cam-450', 1420, 627, 285)]
PODIUM_LBL = [(252, 722), (503, 731), (836, 745), (1167, 731), (1420, 722)]
PODIUM_C = 2
PODIUM_RIM = '#ffe2b8'
HERO_TITLE_TOP = 130
HERO_BAR_TOP = 884
HERO_BG = '#8a6a3e'

HOME_TITLE = 'Köyceğiz Balı | Çam balı ve çiçek balı'
HOME_DESC = 'Köyceğiz Balı: 1981’den beri Köyceğiz’in kızılçam ormanlarından süzme çam balı ve çiçek balı.'
HERO = dict(
    l1='1981’den beri,', l2='Köyceğiz’in balı.',
    sr='Köyceğiz Balı: süzme çam balı ve çiçek balı.',
    hint='Çam balı · çiçek balı',
    tip_c='Fareyle çevir · tıkla, incele', tip='Fareyle çevir · tıkla, seç', tip_t='Kaydır, kavanozunu değiştir',
)
CHAPTERS = [('anasayfa', 'Kavanozunu seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Kavanozu çevir', 'light'),
            ('freeze-dry', 'Nasıl oluşur?', 'light'), ('her-an', 'Her an', 'light'), ('urunler', 'Tüm ürünler', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['cam-850', 'cicek-850', 'cam-450', 'cam-250', 'cam-45']
TURN = dict(
    eye='Kavanozu çevirin', l1='Muğla Çam Balı,', l2='menşe adı tescilli.',
    lead='Kavanozu sürükleyip çevirin. Köyceğiz Balı’nın çam balı kızılçam ormanlarından gelir; doğal ve katkısızdır.',
    ticks=[('Doğal ve katkısız', 'Yerli üretim.'),
           ('Kendi kovanlarımızdan', 'Arıcıdan doğrudan.'),
           ('Salgı balı', 'Koyu renkli, yoğun aromalı.')],
)
FD = dict(
    eye='Nasıl oluşur?', l1='Çam ormanından,', l2='kavanoza.',
    lead='Arılar çam balını kızılçam ağaçlarındaki tatlı salgıdan üretir. Hasat 15 Ağustos ile 30 Kasım arasında yapılır; bal katkısız ve soğuk süzülür.',
    cta='Hikayemiz',
    steps=[('leaf', 'Toplanır', 'Kızılçam ormanlarında.'),
           ('sun', 'Hasat edilir', '15 Ağustos – 30 Kasım.'),
           ('drop', 'Süzülür', 'Soğuk süzme, cam kavanoza.')],
    chips=[('%100', 'doğal'), ('Menşe', 'adı tescilli')],
    big=dict(to=1981, pre='', lbl='’den beri', sub='(Köyceğiz’de arıcılık)'),
)
ANY = dict(eye='Her an', l1='Kahvaltıda,', l2='çayda, tatlıda.')
MOMENTS = [('sun', 'Kahvaltıda'), ('leaf', 'Tatlıda'), ('school', 'Beslenmede'), ('case', 'Ofiste'), ('car', 'Yolda'), ('dumbbell', 'Sporda')]
USES = [('cam-850', 'Büyük kavanoz', '850 g', 'Ailenin kahvaltı balı.'),
        ('cicek-850', 'Çiçek balı', '850 g', 'Mevsim çiçeklerinin nektarından.'),
        ('cam-250', 'Küçük kavanoz', '250 g', 'Tatmak ya da hediye için.'),
        ('cam-45', 'Deneme boyu', '45 g', 'Çam balını ilk kez deneyenlere.')]
SETS = dict(eye='Tüm ürünler', l1='Çam ve çiçek:', l2='{n} kavanoz Köyceğiz Balı.')
END = dict(eye='Aramıza katılın', l1='Kampanyalardan', l2='ilk siz haberdar olun.', wa='Sipariş ve toplu alım için')

# ------------------------------------------------------------------ ürün sayfası
PDP = dict(
    head='1981’den beri, <em>Köyceğiz’in balı.</em>',
    nut_tick='Analiz değerleri ürün sayfasında',
    nut_line=lambda n: '',
    nut_src='Besin değerleri için lütfen ambalajı esas alın.',
    ship='Saat 14:00’e kadar verilen siparişler aynı gün kargoya verilir.',
)
SHOP_TITLE = 'Mağaza | Köyceğiz Balı'
SHOP_DESC = 'Köyceğiz Balı: süzme çam balı ve çiçek balı; cam kavanozda.'

# ------------------------------------------------------------------ hakkımızda
ABOUT = dict(
    title='Hikayemiz | Köyceğiz Balı',
    desc='Köyceğiz Balı: 1981’den beri Köyceğiz’den çam balı.',
    eye='Köyceğiz’den, 1981’den beri',
    lead='Kaunos’un antik mirasıyla çevrili Köyceğiz’de, 1981’den beri kendi kovanlarımızdan bal.',
    jars=['cicek-850', 'cam-850', 'cam-450'],
    s_eye='Farkımız', s_l1='Katkısız,', s_l2='soğuk süzme.',
    prose=['Çam balımız Köyceğiz’in <b>kızılçam ormanlarından</b> gelir ve <b>Muğla Çam Balı</b> menşe adıyla tescillidir.',
           'Ballarımız <b>doğal ve katkısızdır</b>; kendi kovanlarımızdan, arıcıdan doğrudan gelir.',
           'Saat 14:00’e kadar verilen siparişler aynı gün kargoya verilir ve kırılmaz paketlemeyle gönderilir.'],
    steps=[('leaf', 'Toplanır', 'Kızılçam ormanlarında.'),
           ('sun', 'Hasat edilir', 'Ağustos – Kasım.'),
           ('drop', 'Süzülür', 'Soğuk süzme.'),
           ('truck', 'Yola çıkar', 'Kırılmaz paketlemeyle.')],
    c_eye='Ürünler', c_l1='Çam balı', c_l2='ve çiçek balı.',
    c_lead='Süzme çam balı, çiçek balı ve bahar çiçek balı; farklı kavanoz boylarında.',
    cats=[('Çam balı', '45 g, 250 g, 450 g ve 850 g kavanoz.'),
          ('Çiçek balı', '250 g, 450 g ve 850 g kavanoz.'),
          ('Bahar çiçek balı', '850 g kavanoz.')],
    picks=['cam-850', 'cicek-850', 'cam-450', 'cam-250'], picks_h='Kavanozlar',
)
CONTACT_LEAD = 'Sipariş ve toplu alım için bizi arayabilir ya da e-posta gönderebilirsiniz.'

EXTRA_CSS = '''
.hero__title .ln span, .hero__title em { color: #fff !important; -webkit-text-fill-color: #fff !important; text-shadow: 0 2px 22px rgba(0, 0, 0, .5), 0 1px 3px rgba(0, 0, 0, .4); }
.hdr__logo { background: transparent; box-shadow: none; padding: 0; }
'''
