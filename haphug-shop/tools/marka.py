"""
MARKA DOSYASI — HapHug (İnerji Mühendislik Ltd. Şti., Pamukkale / Denizli). Şablon: ../sablon (Freshbak).

Kaynaklar (Aralık 2026): haphug.com.tr (markanın ikas mağazası) tekli paket ürün sayfaları: adlar, gramajlar, fiyatlar,
stok durumu, besin değeri tabloları (ürün görsellerinde, 100 g sütunu); paketlerin üzerindeki "Made from … grams" yazısı;
İletişim ve Mesafeli Satış Sözleşmesi sayfaları (unvan, adres, WhatsApp, telefon, e-posta).

Besin değerleri tablolardaki 100 g sütunundan alındı. Mango (100 g'da 100 g karbonhidrat + yağ + protein) ve Trabzon
Hurması (100 g'da 105 g karbonhidrat) tabloları tutarsız olduğundan boş bırakıldı; Şeftali, Ejder Meyvesi ve Bütün Çilek
sayfalarında tablo yok. Tabloda tuz satırı olmayan ürünlerde tuz gösterilmez. Sağlık iddiası içeren ifadeler alınmadı.
Görseller: tools/prep.py (beyaz zeminli fotoğraftan poşet kesimi; poşetin etrafında uçan meyve parçaları ayıklanır).
"""

# ------------------------------------------------------------------ kimlik
BRAND = 'HapHug'
SITE = 'HapHug'
WORD = 'haphug'
CART_KEY = 'haphug-cart-v1'
THEME_COLOR = '#1f4f52'
FREE_SHIP = 500
FREE_SHIP_NOTE = '500 TL ve üzeri siparişlerde kargo ücretsiz'
SOURCE_NOTE = 'Tasarım önizlemesi: ürünler, fiyatlar ve stok durumu haphug.com.tr’den alınmıştır.'
ORIGIN = ('Denizli markası', 'Pamukkale')

CONTACT = {
    'tel': '0258 263 09 20', 'tel_href': 'tel:+902582630920',
    'wa': '0258 263 09 20', 'wa_href': 'https://wa.me/902582630920',
    'mail': 'info@haphug.com', 'mail_href': 'mailto:info@haphug.com',
    'web': 'haphug.com.tr', 'web_href': 'https://haphug.com.tr/',
    'ig': '@haphugcom', 'ig_href': 'https://www.instagram.com/haphugcom/',
    'tt_href': 'https://www.tiktok.com/@haphug',
    'yt_href': 'https://www.youtube.com/@haphug',
    'li_href': 'https://www.linkedin.com/company/82627177/',
    'addr': 'Kınıklı Mah. 6079 Sk. No:1 D:2, 20160 Pamukkale / Denizli',
    'maker': 'İnerji Mühendislik Ltd. Şti.',
    'map_q': 'Kınıklı Pamukkale Denizli',
}
SOCIAL = [('ig_href', 'insta', 'Instagram'), ('yt_href', 'yt', 'YouTube'), ('li_href', 'li', 'LinkedIn')]

# ------------------------------------------------------------------ görseller (tools/.cache/src)
LOGO = 'logo.png'
LOGO_CROP_H = None
STAGE_EXT = 'edge'
HERO_PHOTO = 'hero-photo.png'
LOGO_W, LOGO_H = 100, 29
LOGO_FULL_W, LOGO_FULL_H = 170, 49
IMG_PATTERN = 'img/{id}--{k}'
PRODUCT_URL = 'https://haphug.com.tr/{slug}'

RECOLOR = dict(hue=186, sat=0.75, light_hue=40, light_sat=0.6)
OVERRIDES = {}

# ------------------------------------------------------------------ ürünler
N_KEYS = ('kcal', 'kj', 'yag', 'doymus', 'karb', 'seker', 'lif', 'protein', 'tuz')


def N(kcal, kj, yag, doymus, karb, seker, lif, protein, tuz=None):
    return {k: v for k, v in zip(N_KEYS, (kcal, kj, yag, doymus, karb, seker, lif, protein, tuz)) if v is not None}


def fmt(v):
    return (f'{v:.1f}'.rstrip('0').rstrip('.') if isinstance(v, float) else str(v)).replace('.', ',')


def dark(h, k=.62):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % tuple(round(v * (1 - k)) for v in (r, g, b))


def light(h, k=.12):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % tuple(round(v + (255 - v) * k) for v in (r, g, b))


ITEMS = []
USE = ['Paketten doğrudan, atıştırmalık olarak.', 'Yoğurdun, granolanın ve kahvaltılık gevreğin üzerine.',
       'Smoothie, dondurma ve tatlılara çıtır bir dokunuş.', 'Okul, iş ve yolculuk çantasına.']
USE_VEG = ['Paketten doğrudan, çıtır atıştırmalık olarak.', 'Salata ve çorbaların üzerine.',
           'Pilav, makarna ve sebze yemeklerine.', 'Okul, iş ve yolculuk çantasına.']


def F(id_, slug, ad, en, word, g, taze, p, tile, nut, col='meyveler', tg=()):
    facts = [(f'{g} g', 'net ağırlık'), (taze, 'taze ürünle')]
    if nut:
        facts.insert(1, (f'{fmt(nut["kcal"])} kcal', '100 g'))
    else:
        facts.append(('0', 'şeker ilavesi'))
    veg = col == 'sebzeler'
    ITEMS.append(dict(
        id=id_, slug=slug, t=f'HapHug Freeze Dried {ad} {g} g', short=ad, sub=f'{g} g · {en}', col=col,
        p=p, av=True, back=None, gal=[], tile=tile, c=light(tile), dk=dark(tile), net=f'{g} g', nut=nut, tg=list(tg),
        facts=facts,
        d=[f'Dondurularak kurutulmuş (freeze dry), çıtır HapHug {ad}. {g} gramlık paketin yapımında {taze} taze {word} kullanılır.',
           'Paketin üzerinde üç söz yazar: vegan, %100 ' + ('sebze' if veg else 'meyve') + ', şeker ilavesiz. Katkı maddesi içermez.'],
        use=USE_VEG if veg else USE))


F('cilek', 'freeze-dried-cilek-20g', 'Çilek', 'strawberry', 'çilek', 20, '200 g', 144, '#d8434a', N(358, 1498, 0.9, '<0,2', 87, 58, 13.1, 4.9), tg=['cok-satan'])
F('yaban-mersini', 'freeze-dried-yaban-mersini-20g', 'Yaban Mersini', 'blueberry', 'yaban mersini', 20, '155 g', 152, '#3e4552', N(359, 1502, 1.4, '<0,1', 75, 51, 18, 3.7))
F('mango', 'freeze-dried-mango-20g', 'Mango', 'mango', 'mango', 20, '140 g', 144, '#e9b632', None)
F('ananas', 'freeze-dried-ananas-25g', 'Ananas', 'pineapple', 'ananas', 25, '170 g', 160, '#c9b83a', N(346, 1448, 0.62, '<0,1', 78.2, 59.1, 7.9, 2.8))
F('frambuaz', 'freeze-dried-frambuaz-20g', 'Frambuaz', 'raspberry', 'frambuaz', 20, '140 g', 152, '#a5264a', N(340, 1421, 4.4, 0.2, 57, 34, 34.3, 7.6))
F('bogurtlen', 'freeze-dried-bogurtlen-20g', 'Böğürtlen', 'blackberry', 'böğürtlen', 20, '140 g', 152, '#7a2238', N(368, 1540, 3.1, '<0,1', 79, 37, 22.4, 6.2))
F('butun-cilek', 'freeze-dried-butun-cilek-dondurularak-kurutulmus-20g', 'Bütün Çilek', 'whole strawberry', 'çilek', 20, '200 g', 144, '#e0555a', None)
F('ejder', 'freeze-dried-ejder-meyvesi-dondurularak-kurutulmus-20g', 'Ejder Meyvesi', 'dragon fruit', 'ejder meyvesi', 20, '100 g', 144, '#9a2a86', None, tg=['yeni'])
F('portakal', 'freeze-dried-portakal-20g', 'Portakal', 'orange', 'portakal', 20, '135 g', 120, '#ec8a2a', N(380, 1590, 1.3, '<0,1', 83, 58, 22, 5.6))
F('elma', 'freeze-dried-elma-20g', 'Elma', 'apple', 'elma', 20, '140 g', 120, '#b84a44', N(380, 1590, '<0,5', '<0,1', 89, 69, 11.1, 1.4, 0.02))
F('muz', 'freeze-dried-muz-30g', 'Muz', 'banana', 'muz', 30, '130 g', 144, '#d9b886', N(367, 1536, 1.2, '<0,6', 83, 59, 8.1, 3.5))
F('incir', 'freeze-dried-incir-30g', 'İncir', 'fig', 'incir', 30, '150 g', 144, '#8a4a72', N(364, 1523, 4.4, '<0,8', 65, 56, 21.2, 6.2))
F('kayisi', 'freeze-dried-kayisi-30g', 'Kayısı', 'apricot', 'kayısı', 30, '150 g', 152, '#e39a3a', N(351, 1469, '<0,5', '<0,1', 84, 45, 13.6, 3.2))
F('seftali', 'freeze-dried-seftali-20g', 'Şeftali', 'peach', 'şeftali', 20, '140 g', 144, '#ec8a6c', None, tg=['yeni'])
F('trabzon-hurmasi', 'freeze-dried-trabzon-hurmasi-30g', 'Trabzon Hurması', 'persimmon', 'Trabzon hurması', 30, '150 g', 144, '#eb8f2c', None)
F('bezelye-misir', 'freeze-dried-bezelye-misir-30g', 'Bezelye & Mısır', 'corn & pea', 'bezelye ve mısır', 30, '60 g bezelye ve 85 g mısır', 144, '#8aae3e', N(359, 1500, 3.1, 0.7, 67.5, 23.7, 18, 20.5), col='sebzeler')

COLLECTIONS = {
    'meyveler': ('Meyveler', 'Meyve', 'Çilekten ejder meyvesine, dondurularak kurutulmuş çıtır meyveler.'),
    'sebzeler': ('Sebzeler', 'Sebze', 'Dondurularak kurutulmuş çıtır bezelye ve mısır.'),
}
COL_ORDER = ['meyveler', 'sebzeler']
SERGI_GROUPS = [('tum', 'Tümü'), ('meyveler', 'Meyveler'), ('sebzeler', 'Sebzeler')]

# ------------------------------------------------------------------ menü ve arama
NAV = [('magaza.html', 'ürünler'), ('index.html#freeze-dry', 'freeze dry'),
       ('hakkimizda.html', 'hikayemiz'), ('iletisim.html', 'iletişim')]
SEARCH_PH = 'Çilek, mango, ejder meyvesi…'
SEARCH_POP = [('Çilek', 'q=%C3%A7ilek'), ('Frambuaz', 'q=frambuaz'), ('Mango', 'q=mango'), ('Ejder meyvesi', 'q=ejder')]
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('KVKK aydınlatma metni', '#'), ('İptal ve iade koşulları', '#')]

FOOTER_BLURB = 'Embrace life: dondurularak kurutulmuş, şeker ilavesiz çıtır meyveler. Pamukkale, Denizli.'
LOGO_ALT = 'HapHug'
LOGO_FULL_ALT = 'HapHug'
NEWS_H = ('HapHug bültenine katılın,', 'yeni lezzetlerden, tariflerden ve kampanyalardan ilk siz haberdar olun.')
PACK = 'poşet'

# ------------------------------------------------------------------ anasayfa
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 470
PODIUM = [('frambuaz', 148, 716, 292), ('yaban-mersini', 452, 727, 336), ('cilek', 830, 742, 392),
          ('mango', 1217, 727, 336), ('portakal', 1523, 714, 292)]
PODIUM_LBL = [(148, 806), (452, 822), (830, 860), (1217, 822), (1523, 806)]
PODIUM_C = 2
PODIUM_RIM = '#fff3c4'
HERO_TITLE_TOP = 150
HERO_BAR_TOP = 884
HERO_BG = '#1d4a1e'

HOME_TITLE = 'HapHug | Dondurularak kurutulmuş (freeze dried) meyveler'
HOME_DESC = 'HapHug freeze dried meyveler: çilek, yaban mersini, mango, frambuaz, ejder meyvesi ve daha fazlası. Vegan, %100 meyve, şeker ilavesiz.'
HERO = dict(
    l1='Meyveye', l2='sarılın.',
    sr='HapHug: dondurularak kurutulmuş, şeker ilavesiz ve katkısız çıtır meyveler.',
    hint='Vegan · %100 meyve · şeker ilavesiz',
    tip_c='Fareyle çevir · tıkla, incele', tip='Fareyle çevir · tıkla, seç', tip_t='Kaydır, lezzetini değiştir',
)
CHAPTERS = [('anasayfa', 'Meyveni seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Paketi çevir', 'light'),
            ('freeze-dry', 'Freeze dry', 'light'), ('her-an', 'Her an', 'light'), ('urunler', 'Tüm ürünler', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['cilek', 'yaban-mersini', 'mango', 'frambuaz', 'ejder', 'portakal', 'ananas', 'incir', 'muz']
TURN = dict(
    eye='Paketi çevirin', l1='Küçük bir paket,', l2='kocaman bir avuç meyve.',
    lead='Paketi sürükleyip çevirin. 20 gramlık çilek paketinin yapımında 200 gram taze çilek kullanılır: meyvenin suyu alınır, kendisi kalır.',
    ticks=[('Vegan, %100 meyve', 'Paketin içinde yalnızca meyvenin kendisi var.'),
           ('Şeker ilavesiz', 'Tatlılık meyvenin kendi tadından gelir.'),
           None],
)
FD = dict(
    eye='Freeze dry nedir?', l1='Meyvenin yalnızca', l2='suyunu alıyoruz.',
    lead='Meyve dondurulur ve donmuş haldeyken suyu alınır. Geriye rengi, kokusu ve şekli korunmuş, çıtır çıtır bir meyve kalır. Atıştırmalık olarak da tariflerde de kullanılır.',
    cta='Hikayemizi okuyun',
    steps=[('leaf', 'Taze meyve', 'Seçilen meyveler dilimlenir.'),
           ('snow', 'Dondurulur', 'Meyve hızla dondurulur.'),
           ('drop', 'Suyu alınır', 'Donmuş haldeyken suyu çekilir: çıtır kalır.')],
    chips=[('0', 'katkı'), ('0', 'şeker ilavesi')],
    big=dict(to=200, pre='', lbl='gram taze çilek', sub='(20 g’lık bir paket için)'),
)
ANY = dict(eye='Her an yanında', l1='Bir paket,', l2='bin bir kullanım.')
MOMENTS = [('sun', 'Kahvaltıda'), ('dumbbell', 'Sporda'), ('school', 'Okulda'), ('case', 'İşte'), ('car', 'Yolda'), ('leaf', 'Tariflerde')]
USES = [('cilek', 'Kahvaltıda', '20 g', 'Yoğurda ve granolaya çıtır çilek dilimleri.'),
        ('yaban-mersini', 'Okulda', '20 g', 'Beslenme çantasına bir paket yaban mersini.'),
        ('muz', 'Sporda', '30 g', 'Spor çantasında çıtır muz dilimleri.'),
        ('frambuaz', 'Tariflerde', '20 g', 'Smoothie ve dondurmalara frambuaz.')]
SETS = dict(eye='Tüm ürünler', l1='Çilekten ejder meyvesine,', l2='{n} çıtır lezzet.')
END = dict(eye='Aramıza katılın', l1='Yeni lezzetlerden', l2='ilk siz haberdar olun.', wa='Sipariş, toptan ve bayilik için')

# ------------------------------------------------------------------ ürün sayfası
PDP = dict(
    head='Küçük bir paket, <em>kocaman bir avuç meyve.</em>',
    nut_tick='Besin değerleri ürün sayfasında',
    nut_src='Kaynak: haphug.com.tr ürün sayfasındaki besin değeri tablosu (100 g). Güncel değerler için lütfen ambalajı esas alın.',
    ship='500 TL ve üzeri siparişlerde kargo ücretsiz.',
)
SHOP_TITLE = 'Mağaza | HapHug'
SHOP_DESC = 'HapHug freeze dried meyveler: çilek, yaban mersini, mango, frambuaz, böğürtlen, ejder meyvesi, portakal ve daha fazlası.'

# ------------------------------------------------------------------ hikayemiz
ABOUT = dict(
    title='Hikayemiz | HapHug',
    desc='HapHug: dondurularak kurutulmuş, vegan ve şeker ilavesiz meyveler. Pamukkale, Denizli.',
    eye='Embrace life',
    lead='Meyveye sarılın: dondurularak kurutulmuş, çıtır ve şeker ilavesiz.',
    jars=['yaban-mersini', 'cilek', 'mango'],
    s_eye='HapHug hakkında', s_l1='Meyvenin kendisi,', s_l2='çıtır haliyle.',
    prose=['HapHug, meyveyi dondurarak kurutan (freeze dry) ve pratik paketlerde sunan bir Denizli markasıdır.',
           'Paketlerimizde yalnızca meyvenin kendisi var: vegan, %100 meyve ve şeker ilavesiz. 20 gramlık bir çilek paketinin yapımında 200 gram taze çilek kullanılır.',
           'Tekli paketlerin yanında üçlü, onlu ve karışık paketler, toz karışımlar ve işletmeler için toptan satış da sunuyoruz.'],
    steps=[('leaf', 'Taze meyve', 'Olgun meyveler seçilir.'),
           ('snow', 'Freeze dry', 'Dondurularak kurutma.'),
           ('drop', 'Suyu alınır', 'Rengi, kokusu, şekli korunur.'),
           ('sun', 'Pakette', 'Pratik, yanınızda.')],
    c_eye='Ürünler', c_l1='Klasiklerden', c_l2='egzotiklere.',
    c_lead='Çilek ve elmadan mango ve ejder meyvesine, HapHug tekli paketler.',
    cats=[('Orman meyveleri', 'Çilek, yaban mersini, frambuaz, böğürtlen.'),
          ('Tropikal', 'Mango, ananas, muz, ejder meyvesi.'),
          ('Bahçeden', 'Elma, portakal, kayısı, şeftali, incir, Trabzon hurması.'),
          ('Toptan satış', 'İşletmeler için toptan meyve, sebze ve toz ürünler.')],
    picks=['cilek', 'yaban-mersini', 'mango', 'frambuaz'], picks_h='En sevilenler',
)
CONTACT_LEAD = 'Sipariş, toptan satış ve iş birliği talepleriniz için WhatsApp hattımızdan (0258 263 09 20) yazabilir ya da info@haphug.com adresine e-posta gönderebilirsiniz.'

EXTRA_CSS = '''
@media (min-width: 761px) and (min-aspect-ratio: 4/5) { .hero__title .ln > span { color: #fff !important; text-shadow: 0 2px 18px rgba(0, 0, 0, .45); } .hero__title em { text-shadow: 0 1px 14px rgba(255, 255, 255, .6); } }
.hdr__logo { background: #fff; border-radius: 999px; padding: 10px 20px; box-shadow: 0 10px 26px -12px rgba(0, 0, 0, .45); }
'''
