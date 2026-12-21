"""
MARKA DOSYASI — Picus (Afyonkarahisar). Şablon: ../sablon (Freshbak tasarımı).

Kaynaklar (Aralık 2026): picusfood.com ürün sayfaları (adlar, gramajlar, KDV dahil fiyatlar, ürün açıklamaları,
kullanım önerileri), anasayfa ve İletişim sayfası. Sitede besin değeri tablosu ve içindekiler listesi yok; bu yüzden
besin tablosu boş kalır (uydurulmaz).
Görseller: picusfood.com ürün fotoğraflarından kavanoz kesimi (silüet simetrik). 3D: kavanoz (tools/jar.py).
Anasayfa sahnesi: ahşap masa sahnesi (Mom's demosundaki sahne).
"""

# ------------------------------------------------------------------ kimlik
BRAND = 'Picus'
SITE = 'Picus'
WORD = 'picus'
CART_KEY = 'picus-cart-v1'
THEME_COLOR = '#123516'
FREE_SHIP = 750
FREE_SHIP_NOTE = '750 TL ve üzeri alışverişlerde kargo ücretsiz'
SOURCE_NOTE = 'Tasarım önizlemesi: ürünler ve fiyatlar picusfood.com’dan alınmıştır (KDV dahil).'
ORIGIN = ('Afyonkarahisar’da üretilir', 'Afyonkarahisar')

CONTACT = {
    'tel': '0272 222 20 20', 'tel_href': 'tel:+902722222020',
    'mail': 'info@picusfood.com', 'mail_href': 'mailto:info@picusfood.com',
    'web': 'picusfood.com', 'web_href': 'https://picusfood.com/',
    'ig': '@picusfood', 'ig_href': 'https://www.instagram.com/picusfood/',
    'yt_href': 'https://www.youtube.com/channel/UCExZvuQhTVlINtNkpzgzAUA',
    'fb_href': 'https://www.facebook.com/picusfood',
    'addr': 'OSB Mah. 1. Cad. 7. Sok. No:5/1, Merkez / Afyonkarahisar',
    'maker': 'Picus',
    'map_q': 'OSB Mahallesi 1. Cadde 7. Sokak 5 Merkez Afyonkarahisar',
}
SOCIAL = [('ig_href', 'insta', 'Instagram'), ('yt_href', 'yt', 'YouTube')]

# ------------------------------------------------------------------ görseller (tools/.cache/src)
LOGO = 'logo.png'
LOGO_CROP_H = None
STAGE_EXT = 'edge'
HERO_PHOTO = 'hero-photo.png'
LOGO_W, LOGO_H = 118, 42
LOGO_FULL_W, LOGO_FULL_H = 150, 54
IMG_PATTERN = 'img/{id}--{k}'
PRODUCT_URL = 'https://picusfood.com/'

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
USE = ['Sadece karıştır ve kaşıkla!', 'Salata sosuna kat!', 'Ekmek, kraker ya da muzla ye!']
SHARED = ('Picus ezmeleri Afyonkarahisar’da üretilir; cam kavanozda gelir. Kavanozun üstünde yağ ayrışması doğaldır: '
          'kullanmadan önce iyice karıştırın.')


def kavanoz(id_, slug, name, col, tile, net, p, kg, d0, facts, tg=()):
    ITEMS.append(dict(
        id=id_, slug=slug, t=f'{name} {net}', short=name, sub=f'{net} · cam kavanoz', col=col, k='jar', cap='#f4f4f2', pack='kavanoz',
        p=p, av=True, back=None, gal=[], tile=tile, c=light(tile), dk=dark(tile), net=net, nut=None, tg=list(tg),
        facts=[(net, 'cam kavanoz')] + list(facts),
        d=[d0, f'Kilogram fiyatı: {kg} TL.', SHARED], use=USE))


kavanoz('yer-fistigi', 'yer-fistigi-ezmesi', 'Yer Fıstığı Ezmesi', 'ezme', '#f2b632', '300 g', 320, '696',
        'Sadece yüksek kaliteli yer fıstıklarının kendi yağıyla kavrulup öğütülmesiyle yapılır. İlave şeker, trans yağ, palm yağı, aroma verici ve emülgatör içermez; vegan ve glutensizdir.',
        [('0', 'ilave şeker'), ('0', 'palm yağı')])
kavanoz('badem', 'badem-ezmesi', 'Badem Ezmesi', 'ezme', '#e8574a', '195 g', 495, '1.750',
        'Seçilmiş yüksek kaliteli bademlerin öğütülmesiyle yapılır.', [('Öğütülmüş', 'badem')])
kavanoz('findik', 'findik-ezmesi', 'Fındık Ezmesi', 'ezme', '#3fc1b0', '195 g', 520, '1.750',
        'Fındıkların öğütülmesiyle yapılan fındık ezmesi.', [('Öğütülmüş', 'fındık')])
kavanoz('kaju', 'kaju-ezmesi', 'Kaju Ezmesi', 'ezme', '#2fb4e0', '195 g', 495, '1.750',
        'Kajuların öğütülmesiyle yapılan kaju ezmesi.', [('Öğütülmüş', 'kaju')])
kavanoz('tahin', 'tahin', 'Tahin', 'tahin', '#8ed14f', '285 g', 320, '696',
        'Kavrulmuş susamın öğütülmesiyle yapılan klasik tahin.', [('Öğütülmüş', 'susam')])
kavanoz('siyah-tahin', 'siyah-tahin', 'Siyah Tahin', 'tahin', '#f07a3c', '210 g', 430, '1.350',
        'Siyah susamdan yapılan, koyu renkli ve yoğun aromalı tahin.', [('Siyah', 'susamdan')])

COLLECTIONS = {
    'ezme': ('Kuruyemiş ezmeleri', 'Ezmeler', 'Yer fıstığı, badem, fındık ve kaju ezmesi; cam kavanozda.'),
    'tahin': ('Tahinler', 'Tahin', 'Klasik tahin ve siyah tahin.'),
}
COL_ORDER = ['ezme', 'tahin']
SERGI_GROUPS = [('tum', 'Tümü'), ('ezme', 'Ezmeler'), ('tahin', 'Tahin')]

# ------------------------------------------------------------------ menü ve arama
NAV = [('magaza.html', 'ürünler'), ('magaza.html?c=ezme', 'ezmeler'), ('magaza.html?c=tahin', 'tahin'),
       ('hakkimizda.html', 'hakkımızda'), ('iletisim.html', 'iletişim')]
SEARCH_PH = 'Fıstık, badem, tahin…'
SEARCH_POP = [('Yer fıstığı', 'q=f%C4%B1st%C4%B1k'), ('Badem', 'q=badem'), ('Kaju', 'q=kaju'), ('Tahin', 'c=tahin')]
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('Kişisel veriler politikası', '#'), ('İptal ve iade şartları', '#')]

FOOTER_BLURB = 'Katkısız, doğal beslenmenin en sade hali: kuruyemiş ezmeleri ve tahin, cam kavanozda. Afyonkarahisar.'
LOGO_ALT = 'Picus'
LOGO_FULL_ALT = 'Picus'
NEWS_H = ('Picus bültenine katılın,', 'yeni ürünlerden ve kampanyalardan ilk siz haberdar olun.')
PACK = 'kavanoz'

# ------------------------------------------------------------------ anasayfa (ahşap masa sahnesi)
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 520
PODIUM = [('kaju', 276, 667, 232), ('badem', 512, 693, 266), ('yer-fistigi', 835, 735, 300), ('findik', 1158, 693, 266), ('tahin', 1395, 667, 232)]
PODIUM_LBL = [(276, 762), (512, 788), (835, 830), (1158, 788), (1395, 762)]
PODIUM_C = 2
PODIUM_RIM = '#ffe9c2'
HERO_TITLE_TOP = 150
HERO_BAR_TOP = 884
HERO_BG = '#b08a5e'

HOME_TITLE = 'Picus | Katkısız kuruyemiş ezmeleri ve tahin'
HOME_DESC = 'Picus: yer fıstığı, badem, fındık ve kaju ezmesi, tahin ve siyah tahin. Katkısız, doğal beslenmenin en sade hali.'
HERO = dict(
    l1='Katkısız,', l2='en sade hali.',
    sr='Picus: katkısız kuruyemiş ezmeleri ve tahin.',
    hint='Yer fıstığı · badem · fındık · kaju · tahin',
    tip_c='Fareyle çevir · tıkla, incele', tip='Fareyle çevir · tıkla, seç', tip_t='Kaydır, ezmeni değiştir',
)
CHAPTERS = [('anasayfa', 'Ezmeni seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Kavanozu çevir', 'light'),
            ('freeze-dry', 'Nasıl yapılır?', 'light'), ('her-an', 'Her an', 'light'), ('urunler', 'Tüm ürünler', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['yer-fistigi', 'badem', 'findik', 'kaju', 'tahin', 'siyah-tahin']
TURN = dict(
    eye='Kavanozu çevirin', l1='Sadece', l2='kuruyemiş.',
    lead='Kavanozu sürükleyip çevirin. Picus yer fıstığı ezmesi, yer fıstıklarının kendi yağıyla kavrulup öğütülmesiyle yapılır; ilave şeker ve palm yağı içermez.',
    ticks=[('İlave şeker yok', 'Yer fıstığı ezmesinde.'),
           ('Palm yağı yok', 'Trans yağ, aroma verici, emülgatör de yok.'),
           ('Vegan', 'Ve glutensiz.')],
)
FD = dict(
    eye='Nasıl yapılır?', l1='Kavrulur,', l2='öğütülür.',
    lead='Yer fıstıkları kendi yağıyla kavrulup öğütülür; badem ezmesi seçilmiş bademlerin öğütülmesiyle yapılır. Kavanozun üstünde yağ ayrışması doğaldır, karıştırıp kullanın.',
    cta='Hakkımızda',
    steps=[('leaf', 'Seçilir', 'Yüksek kaliteli kuruyemiş.'),
           ('sun', 'Kavrulur', 'Kendi yağıyla.'),
           ('drop', 'Öğütülür', 'Cam kavanoza dolar.')],
    chips=[('0', 'ilave şeker'), ('0', 'palm yağı')],
    big=dict(to=6, pre='', lbl='çeşit', sub='(ezme ve tahin, cam kavanozda)'),
)
ANY = dict(eye='Her an', l1='Kaşıkla,', l2='sür, kat.')
MOMENTS = [('sun', 'Kahvaltıda'), ('dumbbell', 'Sporda'), ('leaf', 'Salatada'), ('school', 'Beslenmede'), ('car', 'Yolda'), ('case', 'Ofiste')]
USES = [('yer-fistigi', 'Kahvaltıda', '300 g', 'Ekmeğe, krakere ya da muza.'),
        ('tahin', 'Salatada', '285 g', 'Salata sosuna bir kaşık tahin.'),
        ('badem', 'Kaşıkla', '195 g', 'Sadece karıştır ve kaşıkla.'),
        ('kaju', 'Ara öğünde', '195 g', 'Muz dilimlerinin üzerine.')]
SETS = dict(eye='Tüm ürünler', l1='Ezme ve tahin:', l2='{n} kavanoz Picus.')
END = dict(eye='Aramıza katılın', l1='Yeni ürünlerden', l2='ilk siz haberdar olun.', wa='Sipariş ve toplu alım için')

# ------------------------------------------------------------------ ürün sayfası
PDP = dict(
    head='Katkısız, <em>en sade hali.</em>',
    nut_tick='Besin değerleri ambalajda',
    nut_line=lambda n: '',
    nut_src='Besin değerleri için lütfen ambalajı esas alın.',
    ship='750 TL ve üzeri siparişlerde kargo ücretsiz; 14 gün içinde iade.',
)
SHOP_TITLE = 'Mağaza | Picus'
SHOP_DESC = 'Picus: yer fıstığı, badem, fındık ve kaju ezmesi, tahin ve siyah tahin; cam kavanozda.'

# ------------------------------------------------------------------ hakkımızda
ABOUT = dict(
    title='Hakkımızda | Picus',
    desc='Picus: Afyonkarahisar’dan katkısız kuruyemiş ezmeleri ve tahin.',
    eye='Afyonkarahisar’dan',
    lead='Katkısız, doğal beslenmenin en sade hali: kuruyemiş ve susam, bir cam kavanozda.',
    jars=['badem', 'yer-fistigi', 'tahin'],
    s_eye='Farkımız', s_l1='Az malzeme,', s_l2='sade tat.',
    prose=['Picus ezmeleri yüksek kaliteli kuruyemişlerden yapılır.',
           'Yer fıstığı ezmesi, yer fıstıklarının <b>kendi yağıyla kavrulup öğütülmesiyle</b> elde edilir; ilave şeker, trans yağ, palm yağı, aroma verici ve emülgatör içermez.',
           'Kavanozun üstünde biriken yağ doğaldır: karıştırıp kullanmanız yeterli.'],
    steps=[('leaf', 'Seçilir', 'Yüksek kaliteli kuruyemiş.'),
           ('sun', 'Kavrulur', 'Kendi yağıyla.'),
           ('drop', 'Öğütülür', 'Cam kavanoza dolar.'),
           ('truck', 'Yola çıkar', '750 TL üzeri kargo ücretsiz.')],
    c_eye='Ürünler', c_l1='Ezmeler, tahin', c_l2='ve paketler.',
    c_lead='Kavanoz ezmelerin ve tahinlerin yanında siyah susam ve tanışma paketleri.',
    cats=[('Ezmeler', 'Yer fıstığı, badem, fındık ve kaju ezmesi.'),
          ('Tahin', 'Klasik tahin ve siyah tahin.'),
          ('Paketler', 'Tanışma paketleri ve üçlü setler.'),
          ('Siyah susam', '170 g paket.')],
    picks=['yer-fistigi', 'badem', 'tahin', 'siyah-tahin'], picks_h='Kavanozlar',
)
CONTACT_LEAD = 'Sipariş ve toplu alım için hafta içi 08:00–18:00 arası bizi arayabilir, WhatsApp’tan yazabilir ya da e-posta gönderebilirsiniz.'

EXTRA_CSS = '''
.hero__title .ln span { color: #123516 !important; -webkit-text-fill-color: #123516 !important; text-shadow: none; } .hero__title em { color: #c8452f !important; -webkit-text-fill-color: #c8452f !important; text-shadow: none; }
.hdr__logo { background: #fff; border-radius: 999px; padding: 6px 16px; box-shadow: 0 10px 26px -12px rgba(0, 0, 0, .45); }
'''
