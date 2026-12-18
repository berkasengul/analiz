"""
MARKA DOSYASI — Antebella (Antepsan Kuruyemiş). Şablon: ../sablon (Freshbak tasarımı).

Kaynaklar (Aralık 2026): antepsanshop.com ürün sayfaları (adlar, gramajlar, fiyatlar KDV dahil, indirimli
fiyatın yanındaki eski fiyat, besin değeri tabloları 100 g, ürün açıklamaları, stok durumu), ürün
infografikleri (içindekiler ve içerik oranları), antebella.com.tr (logo, sloganlar), mağaza künyesi.
Ücretsiz kargo eşiği mağazada yazdığı gibi 750 TL.
Görseller: tools/prep.py, mağazadaki stüdyo çekimlerinden kavanozu zeminden ayırır (tools/.cache/src/img).
Anasayfa sahnesi: krem taş vitrin, beş mermer kaide (tools/scene.py → hero-vitrin.png).
Ürün sahneleri: tools/bgs.py, her ürünün kendi renginde zemin + içindeki kuruyemiş (Antebella infografiklerinden kesilmiş).
"""

# ------------------------------------------------------------------ kimlik
BRAND = 'Antebella'
SITE = 'Antebella'
WORD = 'antebella'
CART_KEY = 'antebella-cart-v1'
THEME_COLOR = '#22351a'
FREE_SHIP = 750
FREE_SHIP_NOTE = '750 TL üzeri kargo ücretsiz'
SOURCE_NOTE = 'Tasarım önizlemesi: ürünler, fiyatlar ve besin değerleri antepsanshop.com’dan alınmıştır (KDV dahil).'
ORIGIN = ('Şehitkamil, Gaziantep', 'Gaziantep')

CONTACT = {
    'tel': '+90 342 238 20 20', 'tel_href': 'tel:+903422382020',
    'mail': 'e-ticaret@antepsan.com.tr', 'mail_href': 'mailto:e-ticaret@antepsan.com.tr',
    'web': 'antebella.com.tr', 'web_href': 'https://antebella.com.tr/',
    'ig': '@antebella.tr', 'ig_href': 'https://www.instagram.com/antebella.tr',
    'wa': '+90 533 155 92 91', 'wa_href': 'https://wa.me/905331559291',
    'addr': 'Sanayi, 5. OSB 83524 Nolu Cd. No:14, 27600 Şehitkamil / Gaziantep',
    'maker': 'Antepsan Kuruyemiş Gıda Sanayi ve Ticaret A.Ş.',
    'map_q': 'Antepsan Kuruyemiş 5. OSB Şehitkamil Gaziantep',
}
SOCIAL = [('ig_href', 'insta', 'Instagram')]

# ------------------------------------------------------------------ görseller (tools/.cache/src)
LOGO = 'logo.png'
LOGO_CROP_H = None
STAGE_EXT = 'rows'      # yanlar raf/tezgâh satırlarıyla yatay devam eder (tools/stage_ext.py extend_rows)
STAGE_ROWS = [(0, 478, 1605, 1668), (478, 941, 2, 34)]   # (y0, y1, x0, x1): bu satırlar için nesnesiz sütunlar
HERO_PHOTO = 'hero-vitrin.png'     # tools/scene.py üretir
BG_IMG = 'bg/{id}.jpg'             # ürün sahneleri: tools/bgs.py
LOGO_W, LOGO_H = 152, 42
LOGO_FULL_W, LOGO_FULL_H = 180, 50
IMG_PATTERN = 'img/{id}'
PRODUCT_URL = 'https://www.antepsanshop.com/{slug}'

# ------------------------------------------------------------------ renk: Freshbak yeşili → Antep fıstığı yeşili, açık zeminler fıstık kabuğu kreması
RECOLOR = dict(hue=96, sat=0.9, light_hue=44, light_sat=0.7)
# Freshbak'in çilek kırmızısı → fıstık zarının mor-kırmızısı
OVERRIDES = {'#c8202f': '#9c2f45', '#d8333a': '#a8384e', '#e2394e': '#b5465a', '#b02a4a': '#7a2236'}
EXTRA_CSS = '''
/* vitrin ekran yüksekliğini tam doldurur: üstte/altta uzatma (bulanıklık) hiç görünmez; geniş ekranda yanlar
   raf/tezgâh satırlarıyla net devam eder (STAGE_EXT 'rows'), dar ekranda yanlardan kırpılır */
@media (min-width: 761px) and (min-aspect-ratio: 4/5) {
  .hero--jar .hero__stage { --sw: calc(100vh * 1.7768); bottom: 0; }
}
.hero--jar .hero__title { position: absolute !important; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
.hero--jar .hero__hint { color: rgba(80, 45, 20, .7); }
'''

# ------------------------------------------------------------------ ürünler
def dark(h, k=.62):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % tuple(round(v * (1 - k)) for v in (r, g, b))


def light(h, k=.12):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % tuple(round(v + (255 - v) * k) for v in (r, g, b))


def N(kcal, yag, karb, protein, kj=None, doymus=None, lif=None, tuz=None, tuz_birim='g'):
    d = dict(kcal=kcal, yag=yag, karb=karb, protein=protein)
    for k, v in (('kj', kj), ('doymus', doymus), ('lif', lif), ('tuz', tuz)):
        if v is not None:
            d[k] = v
    if tuz is not None:
        d['tuz_birim'] = tuz_birim
    return d


# Besin değerleri: antepsanshop.com ürün sayfalarındaki tablo, 100 g; sayfada ne yazıyorsa o. kJ değeri
# yalnızca kcal ile tutarlı olduğunda alındı (sos sayfalarındaki kJ hatalı göründüğü için yazılmadı).
# Bomba'nın sayfasında tablo yok.
EZME = N(528, 27, 42, 13, kj=2211, doymus=3.3, lif=5.2, tuz=0.1)
EZME['seker'] = 41
KREMA = N(576, 40, 40, 13, kj=2395, doymus=7.3, lif=3.5, tuz=0.26)
KREMA['seker'] = 38
SOS = N(590, 40, 47, 9.9, doymus=5.6, lif=1.4, tuz=0.26)
SOS['seker'] = 47


def NS(seker, *a, **k):
    d = N(*a, **k); d['seker'] = seker
    return d


NUT = {
    'ezme-320': EZME, 'ezme-parcacikli': EZME,
    'ezme-sekersiz': NS(27, 508, 27, 42, 13, kj=2127, doymus=2.8, lif=1.5, tuz=0.2),
    'krema-320': KREMA, 'krema-200': KREMA,
    'krema-sekersiz': NS(17, 586, 43, 31, 16, kj=2435, doymus=8.4, lif=6, tuz=0.41),
    'kaju': NS(26, 597, 44, 35, 15, kj=2496, doymus=9.6, lif=0.6, tuz=0.62),
    'kakaolu-findik': NS(33, 581, 40, 42, 13, kj=2420, doymus=6.3, lif=1.0, tuz=0.3),
    'badem': NS(28, 558, 41, 35, 17, kj=2428, doymus=6.5, lif=1.8, tuz=0.5),
    'findik': NS(19, 592, 44, 33, 13, kj=2481, doymus=5.6, lif=5.8, tuz=0.24),
    'super-mix': NS(38, 562, 36, 43, 14, kj=2340, doymus=2.9, lif=2.8, tuz=0.3),
    'sos-320': SOS, 'sos-700': SOS,
}

# prep.py: id → (antepsanshop ürün adresi, ön yüz sırası, arka yüz sırası|None, galeri sıraları)
PREP = {}
ITEMS = []


def item(id_, slug, f, b, gal, t, short, g, p, old, col, tile, d, facts, use, tg=(), cap=None, av=True, kind='kavanoz'):
    PREP[id_] = (slug, f, b, gal)
    imgs = [f'img/{id_}.png'] + ([f'img/{id_}-b.png'] if b is not None else []) + [f'img/{id_}-g{n}.jpg' for n in range(len(gal))]
    off = 2 if b is not None else 1
    ITEMS.append(dict(id=id_, slug=slug, t=t, short=short, sub=f'{g} g · {kind}', col=col, p=p, av=av,
                      k='jar', imgs=imgs, back=1 if b is not None else None, gal=list(range(off, off + len(gal))),
                      tile=tile, c=light(tile), dk=dark(tile), net=f'{g} g', nut=NUT.get(id_), tg=list(tg), cap=cap,
                      facts=facts, d=d, use=use, pack=kind, **({'old': old} if old else {})))


USE_SUR = ['Kahvaltıda ekmeğe, krepe ya da waffle’a sürülür.', 'Kek, kurabiye, cheesecake ve pasta tariflerinde dolgu ya da krema olarak.']
USE_SOS = ['Waffle, krep ve pankekin üzerine gezdirilir.', 'Dondurma, meyve ve sütlü tatlıların üzerinde.']
I_EZME = 'İçindekiler: Antep fıstığı (%70), şeker, bitkisel yağ (pamuk, ayçiçek), emülgatör (ayçiçek lesitini), aroma verici (vanilin).'
I_KREMA = 'İçindekiler: Antep fıstığı (%30), şeker, bitkisel yağ (pamuk, ayçiçek), yağsız süt tozu, emülgatör (ayçiçek lesitini), aroma verici (vanilin).'

item('ezme-320', 'fistik-ezmesi-320-gr', 0, None, [1, 2, 3], 'Antep Fıstık Ezmesi 320 g', 'Fıstık ezmesi', 320, 659.90, 0, 'ezme', '#5f7f2a',
     ['Antep fıstığının yoğun lezzeti kıvamlı ve dolgun bir yapıda: %70 Antep fıstığı.',
      'Ekmeğe sürülür; kek, kurabiye ve sütlü tatlılarda dolgu, dondurma ve meyvenin üzerinde süs olur.', I_EZME],
     [('%70', 'Antep fıstığı'), ('Aflatoksin', 'analizli'), ('320 g', 'net miktar')], USE_SUR, tg=['cok-satan'], cap='#141414')
item('ezme-parcacikli', 'fistik-ezmesi-200-gr', 0, 1, [2, 3, 4], 'Antep Fıstık Ezmesi (Parçacıklı) 200 g', 'Parçacıklı ezme', 200, 549, 0, 'ezme', '#6d8a2e',
     ['Antep fıstığı ezmesi fıstık parçacıklarıyla: her kaşıkta dolgun bir doku ve çıtır bir his.', I_EZME],
     [('%70', 'Antep fıstığı'), ('Parçacıklı', 'çıtır doku'), ('200 g', 'net miktar')], USE_SUR, cap='#141414')
item('ezme-sekersiz', 'fistik-ezmesi-200-gr-sekersiz', 0, 1, [2, 3], 'Antep Fıstık Ezmesi 200 g (İlave Şeker İçermez)', 'Şekersiz ezme', 200, 469.95, 519.95, 'ezme', '#8aa33c',
     ['İlave şeker içermeyen Antep fıstığı ezmesi: %70 Antep fıstığı ve %20 prebiyotik lif, tatlandırıcı olarak maltitol.',
      'İçindekiler: Antep fıstığı (%70), prebiyotik lif (%20), tatlandırıcı (maltitol), bitkisel yağ (pamuk, ayçiçek), emülgatör (ayçiçek lesitini), aroma verici (vanilin).'],
     [('%70', 'Antep fıstığı'), ('%20', 'prebiyotik lif'), ('0', 'ilave şeker')], USE_SUR, tg=['yeni'], cap='#141414')
item('krema-320', 'fistik-kremasi-320-gr', 0, 1, [2, 3, 4], 'Antep Fıstık Kreması 320 g', 'Fıstık kreması', 320, 399.95, 470, 'krema', '#9bb53e',
     ['Antep fıstığının lezzeti pürüzsüz, kremamsı bir dokuda: %30 Antep fıstığı.',
      'Kahvaltıda ekmeğe sürülür, krepe eşlik eder; cheesecake, kurabiye ve kekte dolgu ya da süs olur.', I_KREMA],
     [('%30', 'Antep fıstığı'), ('Kremsi', 'sürülebilir'), ('320 g', 'net miktar')], USE_SUR, tg=['cok-satan'], cap='#b8953a')
item('krema-200', 'fistik-kremasi', 0, 1, [2, 3, 5], 'Antep Fıstık Kreması 200 g', 'Fıstık kreması 200 g', 200, 269.95, 309.95, 'krema', '#a3bb48',
     ['Antep fıstığının eşsiz lezzeti kremsi ve pürüzsüz bir formda: %30 Antep fıstığı.', I_KREMA],
     [('%30', 'Antep fıstığı'), ('Kremsi', 'sürülebilir'), ('200 g', 'net miktar')], USE_SUR, cap='#b8953a')
item('krema-sekersiz', 'fistik-kremasi-200-gr-sekersiz', 0, 1, [3, 2, 4], 'Antep Fıstık Kreması 200 g (İlave Şeker İçermez)', 'Şekersiz krema', 200, 249.95, 288.95, 'krema', '#3a86b8',
     ['İlave şeker içermeyen Antep fıstığı kreması; tatlandırıcı olarak maltitol.',
      'İçindekiler: yağsız süt tozu, bitkisel yağ (pamuk, ayçiçek), Antep fıstığı (%15), tatlandırıcı (maltitol), emülgatör (ayçiçek lesitini), aroma verici (Antep fıstığı aroması, vanilin).'],
     [('%15', 'Antep fıstığı'), ('0', 'ilave şeker'), ('200 g', 'net miktar')], USE_SUR, cap='#141414')
item('kaju', 'kaju-kremasi-200-gr', 0, 1, [2, 3, 4], 'Kaju Kreması 200 g', 'Kaju kreması', 200, 189.95, 234.95, 'kuruyemis', '#c8463e',
     ['Kajunun yumuşak lezzeti sürülebilir bir kremada: %50 kaju.',
      'İçindekiler: kaju (%50), şeker, bitkisel yağ (pamuk, ayçiçek), yağsız süt tozu, emülgatör (ayçiçek lesitini), aroma verici (vanilin).'],
     [('%50', 'kaju'), ('Kremsi', 'sürülebilir'), ('200 g', 'net miktar')], USE_SUR, cap='#141414')
item('kakaolu-findik', 'kakaolu-findik-kremasi-320-gr', 0, 1, [3, 2, 4], 'Kakaolu Fındık Kreması 320 g', 'Kakaolu fındık', 320, 240, 324.95, 'kuruyemis', '#6b3a2a',
     ['Fındık ve kakao bir arada: %35 fındık, %5 kakao tozu.',
      'İçindekiler: fındık (%35), şeker, yağsız süt tozu, bitkisel yağ (pamuk, ayçiçek), kakao tozu (%5), emülgatör (ayçiçek lesitini), aroma verici (vanilin).'],
     [('%35', 'fındık'), ('%5', 'kakao'), ('320 g', 'net miktar')], USE_SUR, tg=['cok-satan'], cap='#141414')
item('badem', 'badem-kremasi-200-gr', 0, 1, [2, 3, 4], 'Badem Kreması 200 g', 'Badem kreması', 200, 189.95, 229.95, 'kuruyemis', '#2f6f95',
     ['Bademin zarif lezzeti pürüzsüz bir kremada: %40 badem.',
      'İçindekiler: badem (%40), yağsız süt tozu, şeker, bitkisel yağ (pamuk, ayçiçek), emülgatör (ayçiçek lesitini), aroma verici (vanilin).'],
     [('%40', 'badem'), ('Kremsi', 'sürülebilir'), ('200 g', 'net miktar')], USE_SUR, cap='#141414')
item('findik', 'findik-kremasi-200-gr', 0, 1, [2, 3, 4], 'Fındık Kreması 200 g', 'Fındık kreması', 200, 219.95, 274.95, 'kuruyemis', '#2e6b45',
     ['Fındığın lezzeti kremsi bir dokuda: %50 fındık.',
      'İçindekiler: fındık (%50), şeker, yağsız süt tozu, bitkisel yağ (pamuk, ayçiçek), emülgatör (ayçiçek lesitini), aroma verici (vanilin).'],
     [('%50', 'fındık'), ('Kremsi', 'sürülebilir'), ('200 g', 'net miktar')], USE_SUR, cap='#9a9a9a')
item('bomba', 'antebella-bomba-fistik-ezmesi-kakaolu-findik-kremasi-320-g', 0, 1, [], 'Bomba: Fıstık Ezmesi & Kakaolu Fındık Kreması 320 g', 'Bomba', 320, 399.95, 0, 'mix', '#7a5a2a',
     ['Aynı kavanozda iki lezzet: %70 Antep fıstığı ezmesi ile %35 fındıklı kakaolu fındık kreması, %45–%55 oranında.',
      'Kahvaltıda ekmeğe, krepe ve waffle’a sürülür.'],
     [('%45', 'fıstık ezmesi'), ('%55', 'kakaolu fındık kreması'), ('320 g', 'net miktar')], USE_SUR, tg=['yeni'], cap='#b8953a')
item('super-mix', 'antebella-super-mix-fistik-kremasi-kakaolu-findik-kremasi-320-g', 0, 1, [2, 3], 'Süper Mix: Fıstık Kreması & Kakaolu Fındık Kreması 320 g', 'Süper Mix', 320, 209.95, 0, 'mix', '#8a7a3a',
     ['Yarısı Antep fıstığı kreması, yarısı kakaolu fındık kreması: aynı kavanozda iki krema, %50–%50.',
      'Kahvaltıda ekmeğe, krepe ve waffle’a sürülür.'],
     [('%50', 'fıstık kreması'), ('%50', 'kakaolu fındık kreması'), ('320 g', 'net miktar')], USE_SUR, cap='#b8953a')
item('sos-320', 'antebella-antep-fistikli-sos-waffle-krep-pankek-sos-320-g', 0, None, [], 'Antep Fıstıklı Sos 320 g (Waffle, Krep, Pankek)', 'Fıstıklı sos', 320, 229.90, 249.90, 'mix', '#2c4a22',
     ['Waffle, krep ve pankek için akışkan Antep fıstıklı sos, şişesinden doğrudan sıkılır.',
      'İçindekiler: şeker, bitkisel yağ (pamuk, ayçiçek), Antep fıstığı (%11), peynir altı suyu tozu, yağsız süt tozu, emülgatör (ayçiçek lesitini), aroma verici (Antep fıstığı aroması, vanilin).'],
     [('%11', 'Antep fıstığı'), ('Sıkılabilir', 'şişe'), ('320 g', 'net miktar')], USE_SOS, kind='şişe', cap='#f2f2f2')
item('sos-700', 'antep-fistikli-waffle-sos-700-gr', 0, 1, [2, 3, 4], 'Antep Fıstıklı Waffle Sos 700 g', 'Waffle sos 700 g', 700, 349.95, 464.95, 'mix', '#24401c',
     ['Waffle, krep ve dondurma için Antep fıstıklı sos, 700 g’lık büyük şişede.',
      'İçindekiler: şeker, bitkisel yağ (pamuk, ayçiçek), Antep fıstığı, peynir altı suyu tozu, yağsız süt tozu, emülgatör (ayçiçek lesitini), aroma verici (Antep fıstığı aroması, vanilin).'],
     [('700 g', 'net miktar'), ('Sıkılabilir', 'şişe'), ('Waffle', 've krep için')], USE_SOS, kind='şişe', cap='#f2f2f2', av=False)

COLLECTIONS = {
    'ezme': ('Fıstık ezmeleri', 'Fıstık ezmesi', '%70 Antep fıstığıyla klasik, parçacıklı ve ilave şekersiz ezmeler.'),
    'krema': ('Fıstık kremaları', 'Fıstık kreması', 'Pürüzsüz Antep fıstığı kremaları; 200 g, 320 g ve ilave şekersiz.'),
    'kuruyemis': ('Kuruyemiş kremaları', 'Kuruyemiş kreması', 'Kaju, badem, fındık ve kakaolu fındık kremaları.'),
    'mix': ('Mix ve soslar', 'Mix ve sos', 'Bomba ve Süper Mix çift renkli kavanozlar; waffle ve krep için fıstıklı soslar.'),
}
COL_ORDER = ['ezme', 'krema', 'kuruyemis', 'mix']
SERGI_GROUPS = [('tum', 'Tümü'), ('ezme', 'Ezmeler'), ('krema', 'Kremalar'), ('kuruyemis', 'Kuruyemiş'), ('mix', 'Mix & sos')]

# ------------------------------------------------------------------ menü ve arama
NAV = [('magaza.html', 'ürünler'), ('magaza.html?c=ezme', 'ezmeler'), ('magaza.html?c=krema', 'kremalar'),
       ('hakkimizda.html', 'fıstığın hikayesi'), ('iletisim.html', 'bize ulaşın')]
SEARCH_PH = 'Fıstık ezmesi, kaju, şekersiz…'
SEARCH_POP = [('Fıstık ezmesi', 'c=ezme'), ('Şekersiz', 'q=%C5%9Fekersiz'), ('Kaju', 'q=kaju'), ('Kremalar', 'c=krema'), ('Mix & sos', 'c=mix')]
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('KVKK aydınlatma metni', '#'), ('Cayma hakkı', '#')]

FOOTER_BLURB = 'Antepsan’dan Antebella: Antep fıstığı ezmeleri ve kremaları, kuruyemiş kremaları, soslar. Gaziantep.'
LOGO_ALT = 'Antebella'
LOGO_FULL_ALT = 'Antebella'
NEWS_H = ('Antebella bültenine katılın,', 'yeni lezzetlerden ilk siz haberdar olun.')
PACK = 'kavanoz'

# ------------------------------------------------------------------ anasayfa: krem taş vitrin, kavanozlar mermer kaidelerde
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 470
# (ürün, orta x, taban y, yükseklik): kaidelerin üst yüzü (alt sol, üst sol, orta, üst sağ, alt sağ)
PODIUM = [('krema-320', 414, 800, 290), ('bomba', 376, 452, 288), ('ezme-320', 818, 792, 318),
          ('kakaolu-findik', 1268, 458, 288), ('kaju', 1236, 802, 282)]
PODIUM_LBL = [(414, 830), (376, 480), (818, 830), (1268, 480), (1236, 830)]
PODIUM_C = 2
PODIUM_RIM = '#fff3c4'
HERO_TITLE_TOP = 150
HERO_BAR_TOP = 908
HERO_BG = '#e8cdb2'

HOME_TITLE = 'Antebella | Antep fıstığı ezmesi, fıstık kreması ve kuruyemiş kremaları'
HOME_DESC = 'Antepsan’dan Antebella: %70 Antep fıstığıyla fıstık ezmeleri, Antep fıstığı kremaları, kaju, badem ve fındık kremaları, waffle sosları.'
HERO = dict(
    l1='Dolu dolu fıstık,', l2='dolu dolu mutluluk.',
    sr='Antebella: Antep fıstığı ezmeleri, kremaları ve kuruyemiş kremaları.',
    hint='Gaziantep · Aflatoksin analizli',
    tip_c='Fareyle çevir · tıkla, incele', tip='Fareyle çevir · tıkla, seç', tip_t='Kaydır, lezzetini değiştir',
)
CHAPTERS = [('anasayfa', 'Lezzetini seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Kavanozu çevir', 'light'),
            ('freeze-dry', 'Antep fıstığı', 'light'), ('her-an', 'Gün boyu', 'light'), ('urunler', 'Tüm ürünler', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['ezme-320', 'krema-320', 'ezme-sekersiz', 'kakaolu-findik', 'kaju', 'badem', 'super-mix']
TURN = dict(
    eye='Kavanozu çevirin', l1='Etiketinde ne yazıyorsa,', l2='içinde o var.',
    lead='Kavanozu sürükleyip çevirin. İçerik oranı her kavanozda yazar: fıstık ezmesinde %70 Antep fıstığı, kremada %30, kaju kremasında %50 kaju.',
    ticks=[('Aflatoksin analizli', 'Kavanozlarda “Aflatoksin analizleri yapılmıştır” ibaresi yer alır.'),
           ('İlave şekersiz seçenek', 'Fıstık ezmesi ve fıstık kremasının ilave şeker içermeyen çeşitleri var.'),
           ('24–48 saatte kargoda', 'Siparişler 24–48 saat içinde kargoya verilir.')],
)
FD = dict(
    eye='Antep fıstığı', l1='Fıstığın ana vatanından,', l2='kavanoza.',
    lead='Antep topraklarının fıstığı ezilir, kremaya dönüşür. Antebella Fıstık Ezmesi’nin %70’i Antep fıstığıdır.',
    cta='Fıstığın hikayesi',
    steps=[('leaf', 'Seçilir', 'Antep fıstığı özenle seçilir.'),
           ('sun', 'Analiz edilir', 'Aflatoksin analizleri yapılır.'),
           ('drop', 'Ezilir', 'Ezme ya da krema olarak kavanoza.')],
    chips=[('%70', 'fıstık (ezme)'), ('%30', 'fıstık (krema)')],
    big=dict(to=70, pre='%', lbl='Antep fıstığı', sub='(Antep fıstık ezmesi)'),
)
ANY = dict(eye='Gün boyu lezzet', l1='Gün boyu lezzet,', l2='gün boyu mutluluk.')
MOMENTS = [('sun', 'Kahvaltıda'), ('case', 'İşte'), ('car', 'Yolda'), ('school', 'Okulda'), ('dumbbell', 'Sporda'), ('leaf', 'Sofrada')]
USES = [('ezme-320', 'Kahvaltıda', '1 kaşık', 'Kızarmış ekmeğe fıstık ezmesi.'),
        ('krema-320', 'Tatlıda', 'dolgu', 'Cheesecake ve kurabiyeye fıstık kreması.'),
        ('sos-320', 'Waffle’da', 'sos', 'Waffle ve krepin üzerine fıstıklı sos.'),
        ('kakaolu-findik', 'Krepte', 'krema', 'Krepin arasına kakaolu fındık.')]
SETS = dict(eye='Tüm ürünler', l1='Ezme, krema, sos:', l2='{n} Antebella lezzeti.')
END = dict(eye='Aramıza katılın', l1='Yeni lezzetlerden', l2='ilk siz haberdar olun.', wa='Sipariş, toptan ve iş birlikleri için')

# ------------------------------------------------------------------ ürün sayfası
PDP = dict(
    head='Antep fıstığı, <em>sürülebilir kıvamda.</em>',
    nut_tick='Besin değerleri ürün sayfasında',
    nut_line=lambda n: f'100 gramında {str(n["kcal"]).replace(".", ",")} kcal, {str(n["yag"]).replace(".", ",")} g yağ, {str(n["protein"]).replace(".", ",")} g protein.',
    nut_src='Kaynak: antepsanshop.com ürün sayfasındaki besin değeri tablosu (100 g). Güncel değerler için lütfen ambalajı esas alın.',
    ship='Siparişler 24–48 saat içinde kargoya verilir. 750 TL üzeri kargo ücretsiz.',
)
SHOP_TITLE = 'Mağaza | Antebella'
SHOP_DESC = 'Antebella ürünleri: Antep fıstığı ezmeleri ve kremaları, kaju, badem, fındık kremaları, mix kavanozlar ve soslar.'

# ------------------------------------------------------------------ hikayemiz
ABOUT = dict(
    title='Fıstığın hikayesi | Antebella',
    desc='Antepsan’dan Antebella: Gaziantep’ten Antep fıstığı ezmeleri ve kremaları.',
    eye='Antepsan’dan Antebella',
    lead='Antep fıstığının lezzeti, sürülebilir kıvamda.',
    jars=['ezme-320', 'krema-320', 'kaju'],
    s_eye='Farkımız', s_l1='Oranı', s_l2='etikette yazar.',
    prose=['Fıstığın ana vatanı Antep topraklarından: Antebella Fıstık Ezmesi’nin %70’i, Fıstık Kreması’nın %30’u Antep fıstığıdır. Oran her kavanozun üstündeki rozette yazar.',
           'Kuruyemiş kremalarında da aynı: kaju kremasında %50 kaju, fındık kremasında %50 fındık, badem kremasında %40 badem, kakaolu fındık kremasında %35 fındık.',
           'Kavanozlarda “Aflatoksin analizleri yapılmıştır” ibaresi yer alır. Fıstık ezmesi ve kremasının ilave şeker içermeyen çeşitleri de var.'],
    steps=[('leaf', 'Seçilir', 'Antep fıstığı.'),
           ('sun', 'Analiz edilir', 'Aflatoksin analizi.'),
           ('drop', 'Ezilir', 'Ezme ya da krema.'),
           ('truck', 'Yola çıkar', '24–48 saatte kargoda.')],
    c_eye='Ürünler', c_l1='Ezme, krema', c_l2='ve sos.',
    c_lead='Antep fıstığı ezmeleri ve kremaları, kuruyemiş kremaları, mix kavanozlar ve soslar.',
    cats=[('Fıstık ezmeleri', '%70 Antep fıstığı: klasik, parçacıklı, ilave şekersiz.'),
          ('Fıstık kremaları', '%30 Antep fıstığı; 200 g, 320 g ve ilave şekersiz.'),
          ('Kuruyemiş kremaları', 'Kaju, badem, fındık ve kakaolu fındık.'),
          ('Mix ve soslar', 'Bomba, Süper Mix; waffle ve krep için fıstıklı sos.')],
    picks=['ezme-320', 'krema-320', 'kakaolu-findik', 'bomba'], picks_h='Antebella favorileri',
)
CONTACT_LEAD = 'Sipariş, toptan ve iş birliği talepleriniz için bizi arayabilir, WhatsApp’tan yazabilir, e-posta gönderebilir ya da formu doldurabilirsiniz.'
