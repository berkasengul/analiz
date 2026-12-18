"""
MARKA DOSYASI — Dokuru (Dokuru Atıştırmalık Gıda San. ve Tic. A.Ş., fabrika Milas / Muğla). Şablon: ../sablon (Freshbak).

Kaynaklar (Aralık 2026): dokuru.tr (markanın ikas mağazası) ürün sayfaları: adlar, gramajlar, fiyatlar, stok durumu,
içindekiler ("üretiminde … gram taze … kullanılmıştır") ve besin değeri tabloları; dokuru.com.tr İletişim sayfası
(şirket unvanı, fabrika ve merkez ofis adresi, telefon, e-posta); kurumsal.dokuru.com.tr Hakkımızda ("50 yıllık meyvecilik").

Besin değerleri: sitede 1 porsiyon (= 1 kap: 15/20/25/30 g) için verilir; şablonun tablosu 100 g gösterdiği için değerler
kap gramajına oranlanarak 100 g'a çevrildi (ör. çilek: 15 g'da 54 kcal → 100 g'da 360 kcal). "< 0,01 g" tuz "<0,1" yazıldı.
Böğürtlen (100 g'a çevrilince 118 g karbonhidrat), Kayısı (kJ ile makrolar uyuşmuyor) ve Kavun (değerleri Mor Ejder ile
birebir aynı) tabloları tutarsız olduğundan bu üç üründe besin değeri boş bırakıldı. Kivi yalnızca eğik açılı fotoğrafla
satıldığı için 3D'ye uygun değil, eklenmedi. Sağlık iddiası içeren açıklamalar alınmadı.
Görseller: tools/prep.py (beyaz zeminli ürün fotoğrafından kap kesimi). 3D: kap (tools/jar.py, silüetten).
"""

# ------------------------------------------------------------------ kimlik
BRAND = 'Dokuru'
SITE = 'Dokuru'
WORD = 'dokuru'
CART_KEY = 'dokuru-cart-v1'
THEME_COLOR = '#123516'
FREE_SHIP = 1000
FREE_SHIP_NOTE = '1.000 TL ve üzeri siparişlerde kargo ücretsiz'
SOURCE_NOTE = 'Tasarım önizlemesi: ürünler, fiyatlar ve stok durumu dokuru.tr’den alınmıştır.'
ORIGIN = ('Milas’ta üretilir', 'Muğla')

CONTACT = {
    'tel': '0252 606 02 26', 'tel_href': 'tel:+902526060226',
    'mail': 'bilgi@dokuru.com.tr', 'mail_href': 'mailto:bilgi@dokuru.com.tr',
    'web': 'dokuru.tr', 'web_href': 'https://dokuru.tr/',
    'ig': '@dokuru', 'ig_href': 'https://www.instagram.com/dokuru/',
    'yt_href': 'https://www.youtube.com/@dokurutr',
    'li_href': 'https://tr.linkedin.com/showcase/dokuru',
    'addr': 'Ağaçlıhüyük Mah. Hacı Hüseyinler Mevkii Sk. No:70/1, 48200 Milas / Muğla',
    'maker': 'Dokuru Atıştırmalık Gıda Sanayi ve Ticaret A.Ş.',
    'map_q': 'Ağaçlıhüyük Milas Muğla',
}
SOCIAL = [('ig_href', 'insta', 'Instagram'), ('yt_href', 'yt', 'YouTube'), ('li_href', 'li', 'LinkedIn')]

# ------------------------------------------------------------------ görseller (tools/.cache/src)
LOGO = 'logo.png'
LOGO_CROP_H = None
STAGE_EXT = 'mirror'
HERO_PHOTO = 'hero-photo.png'
LOGO_W, LOGO_H = 120, 34
LOGO_FULL_W, LOGO_FULL_H = 170, 49
IMG_PATTERN = 'img/{id}--{k}'
PRODUCT_URL = 'https://dokuru.tr/{slug}'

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
USE = ['Kaptan doğrudan, atıştırmalık olarak.', 'Yoğurdun, granolanın ve kahvaltılık gevreğin üzerine.',
       'Smoothie, dondurma ve tatlılara çıtır bir dokunuş.', 'Okul, iş ve yolculuk çantasına.']


def F(id_, slug, ad, word, g, taze, kcal, p, av, tile, nut, tg=()):
    facts = [(f'{g} g', 'net ağırlık'), (f'{taze} g', 'taze meyveden')]
    if nut:
        facts.insert(1, (f'{kcal} kcal', '1 kap'))
    else:
        facts.append(('0', 'katkı maddesi'))
    ITEMS.append(dict(
        id=id_, slug=slug, t=f'Dokuru Original {ad} {g} g', short=ad, sub=f'{g} g · çıtır {word}', col='meyveler', k='jar',
        cap='#f4f4f0', pack='kap', p=p, av=av, back=None, gal=[], tile=tile, c=light(tile), dk=dark(tile), net=f'{g} g', nut=nut, tg=list(tg),
        facts=facts,
        d=[f'Dondurularak kurutulmuş (freeze dry), çıtır Dokuru Original {ad} meyve cipsi. Üretiminde {taze} gram taze {word} kullanılır.',
           'İçindekiler kısmında tek satır yazar: meyvenin kendisi. Şeker ilavesi, katkı maddesi ve koruyucu içermez.'],
        use=USE))


F('cilek', 'dokuru-original-cilek-atistirmalik-meyve-cipsi', 'Çilek', 'çilek dilimleri', 15, 150, 54, 179.9, True, '#d8343f', N(360, 1520, 1.7, 0.6, 74.5, 56.6, 15.2, 4.0, '<0,1'), tg=[])
F('yaban-mersini', 'dokuru-original-yaban-mersini-atistirmalik-meyve-cipsi', 'Yaban Mersini', 'yaban mersini', 20, 200, 76, 219.9, True, '#4a52a8', N(380, 1625, 0.5, 0.1, 62.4, 50.4, 3.5, 4.2, '<0,1'), tg=[])
F('bogurtlen', 'dokuru-original-bogurtlen-atistirmalik-meyve-cipsi', 'Böğürtlen', 'böğürtlen', 15, 150, 51, 179.9, True, '#6a2f78', None, tg=[])
F('mango', 'dokuru-original-mango-atistirmalik-meyve-cipsi', 'Mango', 'mango dilimleri', 20, 200, 76, 179.9, True, '#e8a21c', N(380, 1615, 8.0, 4.5, 78.7, 32.5, 18.4, 16.4, 0.1), tg=[])
F('portakal', 'dokuru-original-portakal-atistirmalik-meyve-cipsi', 'Portakal', 'portakal dilimleri', 15, 150, 55, 179.9, True, '#ef8a1a', N(367, 1553, 0.0, 0.0, 79.6, 56.9, 9.5, 7.4, 0.0), tg=[])
F('elma', 'dokuru-original-elma-atistirmalik-meyve-cipsi', 'Elma', 'elma dilimleri', 20, 200, 73, 179.9, True, '#c9413b', N(365, 1555, 0.7, 0.2, 85.7, 74.5, 8.2, 0.5, '<0,1'), tg=[])
F('cennet-hurmasi', 'dokuru-original-cennet-hurmasi-atistirmalik-meyve-cipsi', 'Cennet Hurması', 'cennet hurması', 25, 250, 88, 179.9, True, '#e5781e', N(352, 1504, 1.7, 0.2, 57.4, 40.8, 12.4, 4.2, 0.0), tg=[])
F('mor-ejder', 'dokuru-original-mor-ejder-meyvesi-atistirmalik-meyve-cipsi', 'Mor Ejder Meyvesi', 'mor ejder meyvesi', 30, 300, 112, 259.9, True, '#c02a7c', N(373, 1580, 4.8, 1.5, 68.8, 37.5, 13.6, 7.2, 0.0), tg=[])
F('beyaz-ejder', 'dokuru-original-beyaz-ejder-meyvesi-atistirmalik-meyve-cipsi', 'Beyaz Ejder Meyvesi', 'beyaz ejder meyvesi', 30, 300, 117, 259.9, True, '#d6417e', N(390, 1650, 7.9, 2.2, 64.5, 47.1, 12.8, 9.3, 0.0), tg=[])
F('ananas', 'dokuru-original-ananas-atistirmalik-meyve-cipsi', 'Ananas', 'ananas', 20, 200, 73, 179.9, False, '#e0b21e', N(365, 1560, 0.5, 0.2, 84.0, 70.9, 9.3, 2.5, '<0,1'), tg=[])
F('muz', 'dokuru-original-muz-atistirmalik-meyve-cipsi', 'Muz', 'muz dilimleri', 25, 250, 90, 179.9, False, '#e6c21e', N(360, 1528, 0.4, 0.1, 63.4, 38.1, 9.5, 4.2, 0.0), tg=[])
F('incir', 'dokuru-original-incir-atistirmalik-meyve-cipsi', 'İncir', 'incir', 25, 250, 96, 179.9, False, '#7a3a6e', N(384, 1628, 4.0, 1.4, 79.1, 69.0, 10.1, 3.2, '<0,1'), tg=[])
F('kayisi', 'dokuru-original-kayisi-atistirmalik-meyve-cipsi', 'Kayısı', 'kayısı', 15, 150, 73, 179.9, False, '#ef9a2a', None, tg=[])
F('seftali', 'dokuru-original-seftali-atistirmalik-meyve-cipsi', 'Şeftali', 'şeftali', 15, 150, 48, 179.9, False, '#ec8f78', N(320, 1360, 0.5, 0.4, 69.5, 57.6, 7.8, 5.7, '<0,1'), tg=[])
F('kavun', 'dokuru-original-kavun-atistirmalik-meyve-cipsi', 'Kavun', 'kavun', 15, 150, 53, 179.9, False, '#d6c23a', None, tg=[])

COLLECTIONS = {
    'meyveler': ('Meyve cipsleri', 'Meyve', 'Çilekten ejder meyvesine, dondurularak kurutulmuş çıtır meyveler.'),
}
COL_ORDER = ['meyveler']
SERGI_GROUPS = [('tum', 'Tümü'), ('meyveler', 'Meyveler')]

# ------------------------------------------------------------------ menü ve arama
NAV = [('magaza.html', 'ürünler'), ('index.html#freeze-dry', 'freeze dry'),
       ('hakkimizda.html', 'hikayemiz'), ('iletisim.html', 'iletişim')]
SEARCH_PH = 'Çilek, mango, ejder meyvesi…'
SEARCH_POP = [('Çilek', 'q=%C3%A7ilek'), ('Yaban mersini', 'q=yaban%20mersini'), ('Mango', 'q=mango'), ('Ejder meyvesi', 'q=ejder')]
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('KVKK aydınlatma metni', '#'), ('İade ve değişim', '#')]

FOOTER_BLURB = 'Atıştırmalığın dokuru hali: dondurularak kurutulmuş, çıtır meyve cipsleri. Milas, Muğla.'
LOGO_ALT = 'Dokuru'
LOGO_FULL_ALT = 'Dokuru'
NEWS_H = ('Dokuru bültenine katılın,', 'yeni lezzetlerden ve kampanyalardan ilk siz haberdar olun.')
PACK = 'kap'

# ------------------------------------------------------------------ anasayfa (şablonun orman sahnesi, ölçüler aynı)
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 600
PODIUM = [('mango', 241, 722, 132), ('yaban-mersini', 489, 696, 180), ('cilek', 835, 662, 218), ('mor-ejder', 1183, 696, 180), ('portakal', 1431, 722, 132)]
PODIUM_LBL = [(241, 817), (489, 791), (835, 757), (1183, 791), (1431, 817)]
PODIUM_C = 2
PODIUM_RIM = '#ffffff'
HERO_TITLE_TOP = 150
HERO_BAR_TOP = 884
HERO_BG = '#dcefe2'

HOME_TITLE = 'Dokuru | Dondurularak kurutulmuş çıtır meyve cipsleri'
HOME_DESC = 'Dokuru Original: freeze dry yöntemiyle dondurularak kurutulmuş çilek, yaban mersini, mango, ejder meyvesi ve daha fazlası. Şeker ilavesiz, katkısız.'
HERO = dict(
    l1='Atıştırmalığın', l2='dokuru hali.',
    sr='Dokuru: dondurularak kurutulmuş, şeker ilavesiz ve katkısız çıtır meyve cipsleri.',
    hint='Şeker ilavesiz · katkısız · çıtır',
    tip_c='Fareyle çevir · tıkla, incele', tip='Fareyle çevir · tıkla, seç', tip_t='Kaydır, lezzetini değiştir',
)
CHAPTERS = [('anasayfa', 'Meyveni seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Kabı çevir', 'light'),
            ('freeze-dry', 'Freeze dry', 'light'), ('her-an', 'Her an', 'light'), ('urunler', 'Tüm ürünler', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['cilek', 'yaban-mersini', 'mango', 'mor-ejder', 'beyaz-ejder', 'portakal', 'elma', 'cennet-hurmasi', 'muz']
TURN = dict(
    eye='Kabı çevirin', l1='Bir kapta,', l2='bir avuç meyve.',
    lead='Kabı sürükleyip çevirin. Her kabın içinde, üretiminde kullanılan taze meyvenin onda biri ağırlığında çıtır cips var: 15 gramlık çilek kabı için 150 gram taze çilek.',
    ticks=[('Şeker ilavesiz, katkısız', 'İçindekiler kısmında yalnızca meyvenin adı yazar.'),
           ('Darbelere dayanıklı kap', 'Çıtır dilimler ezilmeden gelir.'),
           None],
)
FD = dict(
    eye='Freeze dry nedir?', l1='Meyvenin yalnızca', l2='suyunu alıyoruz.',
    lead='Dokuru’da meyve dondurulur ve donmuş haldeyken suyu alınır. Geriye meyvenin rengi, kokusu ve şekli korunmuş, çıtır çıtır bir cips kalır. 50 yıllık meyvecilik geçmişimiz bu teknolojiyle yeni bir boyuta ulaştı.',
    cta='Hikayemizi okuyun',
    steps=[('leaf', 'Taze meyve', 'Seçilen meyveler dilimlenir.'),
           ('snow', 'Dondurulur', 'Meyve hızla dondurulur.'),
           ('drop', 'Suyu alınır', 'Donmuş haldeyken suyu çekilir: çıtır kalır.')],
    chips=[('0', 'katkı'), ('0', 'şeker ilavesi')],
    big=dict(to=54, pre='~', lbl='kalori', sub='(1 kap: çilek)'),
)
ANY = dict(eye='Her an yanında', l1='Bir kap,', l2='bin bir kullanım.')
MOMENTS = [('sun', 'Kahvaltıda'), ('dumbbell', 'Sporda'), ('school', 'Okulda'), ('case', 'İşte'), ('car', 'Yolda'), ('leaf', 'Tariflerde')]
USES = [('cilek', 'Kahvaltıda', '15 g', 'Yoğurda ve granolaya çıtır çilek dilimleri.'),
        ('yaban-mersini', 'Okulda', '20 g', 'Beslenme çantasına bir kap yaban mersini.'),
        ('mango', 'Yolda', '20 g', 'Çantada taşınan çıtır mango.'),
        ('mor-ejder', 'Tariflerde', '30 g', 'Smoothie kâselerine renkli ejder meyvesi.')]
SETS = dict(eye='Tüm ürünler', l1='Çilekten ejder meyvesine,', l2='{n} çıtır lezzet.')
END = dict(eye='Aramıza katılın', l1='Yeni lezzetlerden', l2='ilk siz haberdar olun.', wa='Sipariş, toptan ve bayilik için')

# ------------------------------------------------------------------ ürün sayfası
PDP = dict(
    head='Bir kapta, <em>bir avuç meyve.</em>',
    nut_tick='Besin değerleri ürün sayfasında',
    nut_src='Kaynak: dokuru.tr ürün sayfasındaki 1 kap için verilen değerler, 100 g’a oranlanmıştır. Güncel değerler için lütfen ambalajı esas alın.',
    ship='1.000 TL ve üzeri siparişlerde kargo ücretsiz; darbelere dayanıklı özel kutuda paketlenir.',
)
SHOP_TITLE = 'Mağaza | Dokuru'
SHOP_DESC = 'Dokuru Original meyve cipsleri: çilek, yaban mersini, mango, ejder meyvesi, portakal, elma ve daha fazlası.'

# ------------------------------------------------------------------ hikayemiz
ABOUT = dict(
    title='Hikayemiz | Dokuru',
    desc='Dokuru: 50 yıllık meyvecilik geçmişi, Milas’taki fabrikada freeze dry teknolojisiyle buluşuyor.',
    eye='Sevdiğimiz ve bildiğimiz işi yapıyoruz',
    lead='50 yıllık meyvecilik mazimiz, freeze-dry teknolojisiyle artık çok daha farklı bir boyuta ulaştı.',
    jars=['yaban-mersini', 'cilek', 'mango'],
    s_eye='Dokuru hakkında', s_l1='Gıdaya değer katan', s_l2='bir üretim anlayışı.',
    prose=['Dokuru, doğal hammaddeleri yenilikçi üretim teknolojileriyle buluşturarak katma değeri yüksek atıştırmalık ürünler geliştiren bir markadır.',
           'Doğal ürünlere yalnızca bir hammadde olarak değil, doğru teknoloji ve doğru üretim anlayışıyla daha yüksek değere dönüşebilecek bir kaynak olarak bakıyoruz. Geleneksel üretim yöntemleri ile modern gıda teknolojilerini bir araya getiriyoruz.',
           'Ürünlerimizi Muğla Milas’taki fabrikamızda üretiyor; Türkiye’nin bereketli topraklarının mahsullerini yalnızca Türkiye’ye değil tüm dünyaya ulaştırmak için çalışıyoruz.'],
    steps=[('leaf', 'Meyve bahçeleri', '50 yıllık meyvecilik geçmişi.'),
           ('snow', 'Freeze dry', 'Dondurularak kurutma.'),
           ('drop', 'Suyu alınır', 'Rengi, kokusu, şekli korunur.'),
           ('sun', 'Kapta', 'Darbelere dayanıklı, yanınızda.')],
    c_eye='Ürünler', c_l1='Klasiklerden', c_l2='egzotiklere.',
    c_lead='Çilek ve elmadan mango ve ejder meyvesine, Dokuru Original serisi.',
    cats=[('Kırmızı meyveler', 'Çilek, yaban mersini, böğürtlen.'),
          ('Tropikal', 'Mango, ananas, muz, mor ve beyaz ejder meyvesi.'),
          ('Bahçeden', 'Elma, portakal, kayısı, şeftali, kavun, incir, cennet hurması.'),
          ('Toptan ve bayilik', 'İşletmeler için toptan sipariş ve distribütörlük.')],
    picks=['cilek', 'yaban-mersini', 'mango', 'mor-ejder'], picks_h='En sevilenler',
)
CONTACT_LEAD = 'Sipariş, toptan, bayilik ve iş birliği talepleriniz için bizi arayabilir, WhatsApp’tan yazabilir ya da e-posta gönderebilirsiniz. Merkez ofis: Kayabaşı Mh. Ulubatlı Hasan Cd. No:2H/10, Başakşehir / İstanbul.'

EXTRA_CSS = '''
.pg-home .hdr:not(.is-stuck) .hdr__nav a { color: #14502a !important; text-shadow: 0 1px 10px rgba(255, 255, 255, .7) !important; }
.hdr__logo { background: #fff; border-radius: 999px; padding: 8px 18px; box-shadow: 0 10px 26px -12px rgba(0, 0, 0, .45); }
'''
