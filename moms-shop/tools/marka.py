"""
MARKA DOSYASI — Mom's Natural Foods (Minimal Gıda Sanayi ve Ticaret A.Ş., Gebze). Şablon: ../sablon (Freshbak tasarımı).

Kaynaklar (Aralık 2026): momsnaturalfoods.com.tr ürün sayfaları (adlar, gramajlar, fiyatlar KDV dahil, indirimli
fiyatın yanındaki eski fiyat, "İçerisinde Neler Var?" ve alerjen bilgileri), ürün görsellerindeki besin değeri
tabloları (100 g), Hikayemiz, Sıkça Sorulan Sorular, Teslimat Koşulları ve İletişim Bilgileri sayfaları.
Ücretsiz kargo eşiği sitenin üst bandında yazdığı gibi 950 TL.

Granolalar sitede yalnızca 2'li, 3'lü ve 5'li paketlerle satılıyor; burada her lezzet 2'li paketiyle (2×280 g)
ve o paketin fiyatıyla yer alır. Bites (40 g) ve cookie (50 g) tekli paket fiyatıyla.
Besin tablosu bulunmayan ürünlerde (Yer Fıstıklı Granola, Yer Fıstığı & Kakao Bites, Kakao & Ceviz Cookie) tablo boş.
Görseller: tools/prep.py (beyaz zeminden paket kesimi, 2'li görselde öndeki poşet).
Anasayfa sahnesi: şablonun kütük kaideli orman sahnesi (Freshbak), çilek ve yaban mersiniyle.
"""

# ------------------------------------------------------------------ kimlik
BRAND = "Mom's"
SITE = "Mom's Natural Foods"
WORD = "mom's"
CART_KEY = 'moms-cart-v1'
THEME_COLOR = '#123516'
FREE_SHIP = 950
FREE_SHIP_NOTE = '950 TL ve üzeri alışverişlerde kargo bedava'
SOURCE_NOTE = 'Tasarım önizlemesi: ürünler, fiyatlar ve besin değerleri momsnaturalfoods.com.tr’den alınmıştır (KDV dahil).'
ORIGIN = ('Gebze’de üretilir', 'Kocaeli')

CONTACT = {
    'tel': '0212 281 28 00', 'tel_href': 'tel:+902122812800',
    'mail': 'mom@momsnaturalfoods.com.tr', 'mail_href': 'mailto:mom@momsnaturalfoods.com.tr',
    'web': 'momsnaturalfoods.com.tr', 'web_href': 'https://momsnaturalfoods.com.tr/',
    'ig': '@momsnaturalfoods', 'ig_href': 'https://www.instagram.com/momsnaturalfoods/',
    'yt_href': 'https://www.youtube.com/channel/UC4nw8j3NUAmBuUe3gt8vc7w',
    'addr': 'Güzeller OSB, Alp Tegin Sok. No:7, Gebze / Kocaeli',
    'maker': 'Minimal Gıda Sanayi ve Ticaret A.Ş.',
    'map_q': 'Güzeller OSB Alp Tegin Sokak Gebze Kocaeli',
}
SOCIAL = [('ig_href', 'insta', 'Instagram'), ('yt_href', 'yt', 'YouTube')]

# ------------------------------------------------------------------ görseller (tools/.cache/src)
LOGO = 'logo.png'
LOGO_CROP_H = None
STAGE_EXT = 'edge'
HERO_PHOTO = 'hero-photo.png'        # şablonun kütük kaideli orman sahnesi
LOGO_W, LOGO_H = 120, 64
LOGO_FULL_W, LOGO_FULL_H = 170, 91
IMG_PATTERN = 'img/{id}--{k}'
PRODUCT_URL = 'https://momsnaturalfoods.com.tr/{slug}'

# ------------------------------------------------------------------ renk: şablonun yeşili (logodaki yaprak) korunur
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
SHARED = 'Şeker yerine elma suyuyla tatlandırılır, sızma zeytinyağıyla fırınlanır. Koruyucu, tatlandırıcı, renklendirici ve aroma kullanılmaz.'


def granola(id_, slug, name, tile, inside, allergen, nut, back, gal, tg=(), sub_word='granola'):
    ITEMS.append(dict(
        id=id_, slug=slug, t=f'{name} Granola 280 g (2’li paket)', short=name, sub=f'2×280 g · {sub_word}', col='granola',
        p=250.0, old=500.0, av=True, back=back, gal=gal, tile=tile, c=light(tile), dk=dark(tile), net='2 × 280 g', nut=nut, tg=list(tg),
        facts=[('2 × 280 g', '2’li paket'), (f'{fmt(nut["lif"])} g' if nut else 'Vegan', 'lif / 100 g' if nut else 'ambalajda'), ('0', 'şeker ilavesi')],
        d=[f'İçerisinde neler var? {inside}', f'{SHARED} {allergen}'],
        use=USE_GRANOLA))


def snack(id_, slug, t, short, g, col, tile, inside, allergen, nut, gal, word, tg=()):
    ITEMS.append(dict(
        id=id_, slug=slug, t=t, short=short, sub=f'{g} g · {word}', col=col, p=49.9, old=99.9, av=True, back=None, gal=gal,
        tile=tile, c=light(tile), dk=dark(tile), net=f'{g} g', nut=nut, tg=list(tg),
        facts=[(f'{g} g', 'tek paket'), ('Glutensiz', 'ambalajda'), ('Vegan', 'ambalajda')],
        d=[f'İçerisinde neler var? {inside}', allergen],
        use=USE_SNACK))


USE_GRANOLA = ['Kahvaltıda yoğurdun ya da sütün üzerine.', 'Smoothie kâsesine, meyve salatasına çıtırlık katar.',
               'Ara öğünde avuç avuç, paketten.', 'Tatlı yerine: akşam yemeğinden sonra bir kâse.']
USE_SNACK = ['Çantada, ofiste, okulda: tek paket, tek öğün arası.', 'Spordan önce ya da sonra.', 'Çayın, kahvenin yanında.']

granola('granola-cilek-chia', '2li-cilek-chia-granola-280g', 'Çilek & Chia', '#d23a4a',
        'Elma suyu + yulaf ezmesi + sızma zeytinyağı + çilek + badem + hindistan cevizi + ceviz.',
        'Alerjen uyarısı: gluten içerir, badem içerir.',
        N(460, 1923, 23, 6, 59, 19.3, 13.2, 12, 0.01), None, [1, 2, 3], tg=['cok-satan'])
granola('granola-kakao-findik', '2li-kakao-findik-granola-2x280g', 'Kakao & Fındık', '#5a3b2c',
        'Elma suyu + fındık + yulaf ezmesi + sızma zeytinyağı + hindistan cevizi + buğday rüşeymi + yulaf kepeği + keten tohumu + kakao.',
        'Alerjen uyarısı: gluten içerir, fındık içerir.',
        N(422, 1764, 14.2, 3.4, 68.6, 16.8, 13.8, 10.7, 0.04), 1, [2, 3], tg=['cok-satan'])
granola('granola-yaban-mersini', 'yaban-mersinli-granola-2x280g', 'Yaban Mersini', '#3550a4',
        'Elma suyu + yulaf ezmesi + kuru yaban mersini (blueberry) + hindistan cevizi + fındık + buğday rüşeymi + yulaf kepeği + badem + ceviz + ay çekirdeği + kabak çekirdeği + keten tohumu.',
        'Alerjen uyarısı: gluten içerir, fındık içerir.',
        N(458, 1914, 21.5, 4.7, 59.6, 19.6, 11, 11.9, 0.02), 1, [2, 3])
granola('granola-muz-ceviz', '2li-muz-ceviz-granola-280g', 'Muz & Ceviz', '#e0b51e',
        'Elma suyu + yulaf ezmesi + muz + ceviz + sızma zeytinyağı + hindistan cevizi + yulaf kepeği + buğday rüşeymi + ay çekirdeği + tarçın.',
        'Alerjen uyarısı: gluten içerir, ceviz içerir.',
        N(434, 1812, 15, 4, 67, 17.5, 8.4, 11, 0.01), 1, [2, 3])
granola('granola-yer-fistigi', '2li-yer-fistikli-granola-2x280g', 'Yer Fıstıklı', '#8a5a2b',
        'Elma suyu + yulaf ezmesi + sızma zeytinyağı + yer fıstığı + kakao + keten tohumu.',
        'Ambalajdaki ibare: glutensiz, yüksek proteinli. Alerjen uyarısı (ürün sayfasındaki): gluten içerir, fındık içerir.',
        None, None, [], tg=['yeni'], sub_word='yüksek proteinli granola')

snack('bites-kakao-findik', 'glutensiz-granola-bites-kakao-findik', 'Glutensiz Kakao & Fındık Granola Bites 40 g', 'Kakao & Fındık Bites', 40, 'bites', '#6b4632',
      'Glutensiz yulaf ezmesi + elma suyu konsantresi + sızma zeytinyağı + kakao + fındık + hindistan cevizi + keten tohumu.',
      'Alerjen bilgisi: fındık. İz miktarda yer fıstığı, badem, ceviz içerebilir.',
      N(482, 2024, 21.2, 5.6, 64.7, 17, 6.2, 11.2, 0.01), [1, 2, 3], 'granola bites')
snack('bites-yaban-mersini', 'glutensiz-granola-bites-yaban-mersini-yemis', 'Glutensiz Yaban Mersini & Yemiş Granola Bites 40 g', 'Yaban Mersini Bites', 40, 'bites', '#2e4d9a',
      'Glutensiz yulaf ezmesi + elma suyu konsantresi + sızma zeytinyağı + yüksek mavi yemiş + hindistan cevizi + fındık + badem + ceviz + ay çekirdeği + keten tohumu + kuş üzümü + tarçın.',
      'Alerjen bilgisi: badem, ceviz, fındık. İz miktarda yer fıstığı içerebilir.',
      N(482, 2024, 22.4, 6.2, 62.4, 18.6, 7.7, 11.5, 0.01), [1, 2, 3], 'granola bites')
snack('bites-yer-fistigi', 'glutensiz-granola-bites-yer-fistigi-kakao', 'Glutensiz Yer Fıstığı & Kakao Granola Bites 40 g', 'Yer Fıstığı Bites', 40, 'bites', '#c8643a',
      'Glutensiz yulaf ezmesi + elma suyu konsantresi + sızma zeytinyağı + yer fıstığı + kakao + keten tohumu.',
      'Alerjen bilgisi: yer fıstığı. İz miktarda badem, ceviz, fındık içerebilir.',
      None, [1, 2, 3], 'granola bites')
snack('cookie-badem-kakao', 'badem-kakaolu-cookie', 'Glutensiz Badem & Cacao Nibs Cookie 50 g', 'Badem & Cacao Nibs', 50, 'cookie', '#7a5a3a',
      'Elma suyu + yulaf unu + hindistan cevizi + sızma zeytinyağı + badem + kakao + keten tohumu + kakao nibs + vanilya yağı + tuz.',
      'Ambalajdaki ibare: rafine şeker ilavesiz, sızma zeytinyağıyla fırınlanır.',
      N(418, 1756, 20.8, 4.7, 60.4, 22.6, 10.7, 8.1, 0.5), [1, 2, 3], 'cookie')
snack('cookie-kakao-ceviz', 'glutensiz-brownie-cookie', 'Glutensiz Kakao & Ceviz Cookie 50 g', 'Kakao & Ceviz', 50, 'cookie', '#c33a26',
      'Elma suyu + yulaf unu + hindistan cevizi + sızma zeytinyağı + ceviz + kakao tozu + keten tohumu + vanilya yağı + tuz.',
      'Ambalajdaki ibare: yüksek lif (high fiber).',
      None, [], 'cookie', tg=['yeni'])
snack('cookie-limon-hindistan', 'glutensiz-hindistan-cevizli-limonlu-cookie', 'Glutensiz Limon & Hindistan Cevizi Cookie 50 g', 'Limon & Hindistan Cevizi', 50, 'cookie', '#e6c81e',
      'Elma suyu + yulaf unu + hindistan cevizi + sızma zeytinyağı + badem + chia tohumu + limon yağı + tuz.',
      'Ambalajdaki ibare: rafine şeker ilavesiz, sızma zeytinyağıyla fırınlanır.',
      N(419, 1760, 22.4, 11.6, 57.6, 24.8, 10.2, 6.9, 0.6), [1, 2, 3], 'cookie')

COLLECTIONS = {
    'granola': ('Granolalar', 'Granola', 'Elma suyuyla tatlandırılmış, sızma zeytinyağıyla fırınlanmış 280 g granolalar.'),
    'bites': ('Granola bites', 'Bites', 'Glutensiz, 40 g’lık tek paket granola ısırıkları.'),
    'cookie': ('Cookie’ler', 'Cookie', 'Glutensiz ve vegan, 50 g’lık cookie’ler.'),
}
COL_ORDER = ['granola', 'bites', 'cookie']
SERGI_GROUPS = [('tum', 'Tümü'), ('granola', 'Granola'), ('bites', 'Bites'), ('cookie', 'Cookie')]

# ------------------------------------------------------------------ menü ve arama
NAV = [('magaza.html', 'ürünler'), ('magaza.html?c=granola', 'granola'), ('magaza.html?c=bites', 'bites & cookie'),
       ('hakkimizda.html', 'hikayemiz'), ('iletisim.html', 'bize ulaşın')]
SEARCH_PH = 'Granola, glutensiz, cookie…'
SEARCH_POP = [('Granola', 'c=granola'), ('Glutensiz', 'q=glutensiz'), ('Çilek', 'q=%C3%A7ilek'), ('Bites', 'c=bites'), ('Cookie', 'c=cookie')]
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('KVKK aydınlatma metni', '#'), ('İade şartları', '#')]

FOOTER_BLURB = 'Basit, lezzetli, olduğu gibi. Şeker yerine elma suyuyla tatlandırılan, sızma zeytinyağıyla fırınlanan granola, bites ve cookie’ler. Gebze, Kocaeli.'
LOGO_ALT = "Mom's natural foods"
LOGO_FULL_ALT = "Mom's natural foods"
NEWS_H = ("Mom's bültenine katılın,", 'yeni lezzetlerden ve tariflerden ilk siz haberdar olun.')
PACK = 'paket'

# ------------------------------------------------------------------ anasayfa (şablonun orman sahnesi, ölçüler aynı)
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 470
PODIUM = [('granola-muz-ceviz', 148, 716, 292), ('granola-yaban-mersini', 452, 727, 336), ('granola-cilek-chia', 830, 742, 392),
          ('granola-kakao-findik', 1217, 727, 336), ('granola-yer-fistigi', 1523, 714, 292)]
PODIUM_LBL = [(148, 806), (452, 822), (830, 860), (1217, 822), (1523, 806)]
PODIUM_C = 2
PODIUM_RIM = '#fff3c4'
HERO_TITLE_TOP = 150
HERO_BAR_TOP = 884
HERO_BG = '#1d4a1e'

HOME_TITLE = "Mom's Natural Foods | Şeker ilavesiz granola, glutensiz bites ve cookie"
HOME_DESC = "Mom's Natural Foods: elma suyuyla tatlandırılmış, sızma zeytinyağıyla fırınlanmış granolalar; glutensiz granola bites ve vegan cookie’ler."
HERO = dict(
    l1='Basit, lezzetli,', l2='olduğu gibi.',
    sr="Mom's Natural Foods: şeker ilavesiz granola, glutensiz granola bites ve cookie.",
    hint='Elma suyuyla tatlandırılmış · sızma zeytinyağıyla fırınlanmış',
    tip_c='Fareyle çevir · tıkla, incele', tip='Fareyle çevir · tıkla, seç', tip_t='Kaydır, lezzetini değiştir',
)
CHAPTERS = [('anasayfa', 'Granolanı seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Paketi çevir', 'light'),
            ('freeze-dry', 'Nasıl yapılır?', 'light'), ('her-an', 'Her an', 'light'), ('urunler', 'Tüm ürünler', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['granola-cilek-chia', 'granola-kakao-findik', 'granola-yaban-mersini', 'granola-muz-ceviz', 'granola-yer-fistigi',
           'bites-kakao-findik', 'bites-yaban-mersini', 'cookie-kakao-ceviz', 'cookie-limon-hindistan']
TURN = dict(
    eye='Paketi çevirin', l1='Okunabilir bir reçete,', l2='bilinen malzemeler.',
    lead='Poşeti sürükleyip çevirin: arka yüzde besin değerleri ve “İçerisinde neler var?” listesi yer alır. Elma suyu, yulaf, meyve, yemiş, tohum, sızma zeytinyağı. Hepsi bu kadar.',
    ticks=[('Şeker ilavesiz', 'Rafine şeker yerine elma suyuyla tatlandırılır.'),
           ('Sızma zeytinyağı', 'Granolalar Ege’nin sızma zeytinyağıyla fırınlanır.'),
           None],
)
FD = dict(
    eye='Granola nasıl yapılır?', l1='Anne eliyle,', l2='fırından.',
    lead='Granola, yulafın kuruyemiş ve kuru meyvelerle bir arada, bir tatlandırıcıyla kıtır olana kadar fırınlanmasıdır. Mom’s’ta tatlandırıcı elma suyu, yağ sızma zeytinyağıdır; koruyucu, renklendirici ve aroma yoktur.',
    cta='Hikayemizi okuyun',
    steps=[('leaf', 'Karıştırılır', 'Yulaf; meyve, yemiş, çekirdek ve tohumlarla.'),
           ('drop', 'Tatlandırılır', 'Şeker yerine elma suyuyla.'),
           ('sun', 'Fırınlanır', 'Sızma zeytinyağıyla, kıtır olana kadar.')],
    chips=[('0', 'şeker ilavesi'), ('0', 'koruyucu')],
    big=dict(to=13.2, pre='', lbl='g lif', sub='(100 g Çilek & Chia Granola)'),
)
ANY = dict(eye='Her an yanında', l1='Kahvaltıdan', l2='ara öğüne.')
MOMENTS = [('sun', 'Kahvaltıda'), ('dumbbell', 'Sporda'), ('school', 'Okulda'), ('case', 'İşte'), ('car', 'Yolda'), ('leaf', 'Tatlı yerine')]
USES = [('granola-cilek-chia', 'Kahvaltıda', '280 g', 'Yoğurdun üzerine çilekli granola.'),
        ('bites-kakao-findik', 'Çantada', '40 g', 'Tek paket glutensiz granola bites.'),
        ('cookie-limon-hindistan', 'Çayın yanında', '50 g', 'Glutensiz, vegan cookie.'),
        ('granola-kakao-findik', 'Tatlı yerine', '280 g', 'Akşam yemeğinden sonra bir kâse kakaolu granola.')]
SETS = dict(eye='Tüm ürünler', l1='Granola, bites, cookie:', l2='{n} Mom’s lezzeti.')
END = dict(eye='Aramıza katılın', l1='Yeni lezzetlerden', l2='ilk siz haberdar olun.', wa='Sipariş, bayilik ve toptan için')

# ------------------------------------------------------------------ ürün sayfası
PDP = dict(
    head='Basit, lezzetli, <em>olduğu gibi.</em>',
    nut_tick='Besin değerleri ürün görselinde',
    nut_line=lambda n: f'100 gramında {fmt(n["kcal"])} kcal, {fmt(n["lif"])} g lif, {fmt(n["protein"])} g protein.',
    nut_src='Kaynak: momsnaturalfoods.com.tr ürün görselindeki besin değeri tablosu (100 g). Güncel değerler için lütfen ambalajı esas alın.',
    ship='Siparişler mümkün olduğunca aynı gün kargoya verilir. 950 TL ve üzeri kargo bedava.',
)
SHOP_TITLE = "Mağaza | Mom's Natural Foods"
SHOP_DESC = "Mom's Natural Foods ürünleri: şeker ilavesiz granolalar, glutensiz granola bites ve cookie’ler."

# ------------------------------------------------------------------ hikayemiz
ABOUT = dict(
    title="Hikayemiz | Mom's Natural Foods",
    desc="Mom's Natural Foods: evde yapılan granoladan bir markaya, bir annenin hikayesi.",
    eye='Bir annenin hikayesi',
    lead='“Anneee kıtır istiyorummmm…” Evde yapılan granolanın bir markaya dönüşme hikayesi 2011 sonbaharına dayanıyor.',
    jars=['granola-yaban-mersini', 'granola-cilek-chia', 'granola-kakao-findik'],
    s_eye='Farkımız', s_l1='Gerçek malzeme,', s_l2='iyi yemek.',
    prose=['Balla tatlandırıp sızma zeytinyağıyla akşamdan fırınlanan granola, rafine şekersiz, besleyici ve pratik bir öğün olarak evin vazgeçilmezi oldu. Arkadaşlar, pilates ve yoga hocaları, çocuklar… Herkes sevdi o küçücük kıtırları.',
           '2012’de kızımızın doğumuyla sağlıklı beslenme ailemizde bir kat daha önem kazandı; kızımız da ev yapımı granolaya bayılınca bu sevdayı bir işe dönüştürmeye karar verdik: <b>MOM’S natural foods</b>. 2015 başında kendi imalathanemizi kurduk.',
           'Granolamızı hazırlarken yulafın zenginliğini meyve, yemiş, çekirdek ve tohumlarla artırdık. Şeker yerine elma suyu kullandık, buğday rüşeymi ekledik, Ege’nin sızma zeytinyağıyla fırınladık. Koruyucu, tatlandırıcı, renklendirici ve aroma kullanmadık.'],
    steps=[('leaf', 'Seçilir', 'Bu topraklarda yetişen yulaf, yemiş, meyve ve tohumlar.'),
           ('drop', 'Tatlandırılır', 'Şeker yerine elma suyu.'),
           ('sun', 'Fırınlanır', 'Sızma zeytinyağıyla, kıtır kıtır.'),
           ('truck', 'Yola çıkar', 'Mümkün olduğunca aynı gün kargoda.')],
    c_eye='Ürünler', c_l1='Granola, bites', c_l2='ve cookie.',
    c_lead='Kahvaltılık granolalardan çantada taşınan glutensiz atıştırmalıklara.',
    cats=[('Granolalar', 'Çilek & chia, kakao & fındık, yaban mersini, muz & ceviz, yer fıstıklı.'),
          ('Granola bites', 'Glutensiz, 40 g: kakao & fındık, yaban mersini & yemiş, yer fıstığı & kakao.'),
          ('Cookie’ler', 'Glutensiz ve vegan, 50 g: badem & cacao nibs, kakao & ceviz, limon & hindistan cevizi.'),
          ('Paketler', 'Granolalar 2’li, 3’lü ve 5’li karışık paketlerle; bites ve cookie’ler 6’lı ve 12’li.')],
    picks=['granola-cilek-chia', 'granola-kakao-findik', 'bites-yaban-mersini', 'cookie-limon-hindistan'], picks_h='Mom’s favorileri',
)
CONTACT_LEAD = 'Sipariş, bayilik, toptan ve diğer talepleriniz için bizi arayabilir, e-posta gönderebilir ya da formu doldurabilirsiniz.'

# logo gri ve açık yeşil: koyu sahnede okunması için krem bir zemin
EXTRA_CSS = '''
.hdr__logo { background: #fbf7ec; border-radius: 999px; padding: 6px 18px; box-shadow: 0 10px 26px -12px rgba(0, 0, 0, .45); }
'''
