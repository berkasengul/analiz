"""
MARKA DOSYASI — Fındıkcım (findikcim.com.tr). Şablon: ../sablon (Freshbak tasarımı).

Kaynaklar (hepsi findikcim.com.tr, Aralık 2026): ürün adları, gramajlar, fiyatlar (KDV dahil), ürün
açıklamaları ve içerik oranları, besin değeri tabloları (sitedeki etiket görselleri, 100 g), iletişim/künye
bilgileri. Sitede ücretsiz kargo eşiği yazmadığı için sepette kargo çubuğu gösterilmez (FREE_SHIP = 0).
Görseller: tools/prep.py, sitedeki stüdyo çekimlerinden ürünü zeminden ayırır (tools/.cache/src/img).
Sahne: yeşil zeminde kütük kaideler; öndeki süs Fındıkcım fotoğraflarından kesilmiş fındıklar (tools/scene.py).
"""

# ------------------------------------------------------------------ kimlik
BRAND = 'Fındıkcım'
SITE = 'Fındıkcım'
WORD = 'fındıkcım'
CART_KEY = 'findikcim-cart-v1'
THEME_COLOR = '#0d3a1c'
FREE_SHIP = 0          # sitede ücretsiz kargo eşiği yok
FREE_SHIP_NOTE = ''
SOURCE_NOTE = 'Tasarım önizlemesi: ürünler, fiyatlar ve besin değerleri findikcim.com.tr’den alınmıştır (KDV dahil).'
ORIGIN = ('Bulancak, Giresun', 'Bulancak / Giresun')   # künyedeki adres

CONTACT = {
    'tel': '+90 454 315 18 13', 'tel_href': 'tel:+904543151813',
    'mail': 'findikcim@findikcim.com.tr', 'mail_href': 'mailto:findikcim@findikcim.com.tr',
    'web': 'findikcim.com.tr', 'web_href': 'https://www.findikcim.com.tr/',
    'ig': '@findikcim', 'ig_href': 'https://www.instagram.com/findikcim/',
    'wa': '+90 532 622 00 28', 'wa_href': 'https://wa.me/905326220028',
    'addr': 'Pazarsuyu Köyü, II. OSB Mevkii Kıyı Sk. No:1/1, 28300 Bulancak / Giresun',
    'maker': 'Fındıkcım Gıda San. Tic. A.Ş.',
    'map_q': 'Pazarsuyu Köyü II. OSB Bulancak Giresun',
}
SOCIAL = [('ig_href', 'insta', 'Instagram')]

# ------------------------------------------------------------------ görseller (tools/.cache/src)
LOGO = 'logo.png'
LOGO_CROP_H = None
STAGE_EXT = 'edge'
HERO_PHOTO = 'hero-photo.png'      # tools/scene.py üretir
LOGO_W, LOGO_H = 120, 50
LOGO_FULL_W, LOGO_FULL_H = 160, 67
IMG_PATTERN = 'img/{id}'
PRODUCT_URL = 'https://www.findikcim.com.tr/{slug}'

# ------------------------------------------------------------------ renk: Freshbak yeşili → Fındıkcım logo yeşili (#006b2d), açık zeminler fındık kreması
RECOLOR = dict(hue=142, sat=1.0, light_hue=36, light_sat=0.85)
# Freshbak'in çilek kırmızısı vurguları → kavrulmuş fındık kahvesi
OVERRIDES = {'#c8202f': '#9a4f22', '#d8333a': '#a85a28', '#e2394e': '#b8692f', '#b02a4a': '#7e4019', '#e2394e': '#b8692f'}
EXTRA_CSS = ''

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


# Besin değerleri: findikcim.com.tr ürün sayfalarındaki etiket görselleri, 100 g; etikette ne yazıyorsa o
# (tuz birimi etikette mg ya da g olarak geçiyor, olduğu gibi). Etiketi olmayan üründe tablo yok.
NUT = {
    'kakaolu': N(583.5, 39.2, 50.2, 8.2, tuz=26.2, tuz_birim='mg'),
    'sutlu': N(620, 38, 50.2, 7, tuz=26.2, tuz_birim='mg'),
    'sekerli': N(655, 45, 8, 11.3, doymus=4, tuz=0.6, tuz_birim='mg'),
    'sekersiz': N(639, 65.17, 11.69, 16.2, doymus=5.35, tuz=0.005),
    'keciboynuzu': N(477.1, 41, 25.4, 10.7, kj=1994, doymus=3.4, lif=4.3, tuz=0),
    'kitirella': N(585, 40.54, 47.35, 9.16, kj=2439.4, doymus=9.3, lif=3, tuz=0.29),
    'nuthouse': N(585, 38, 51, 9.16, kj=2439.4, doymus=9.3, lif=3, tuz=0.5),
    'krokan-250': N(537.8, 39.1, 47, 9.72, kj=2248, doymus=3.21, lif=4.14, tuz=0.66, tuz_birim='mg'),
    'krokan-90': N(537.8, 39.1, 47, 9.72, kj=2248, doymus=3.21, lif=4.14, tuz=0.66, tuz_birim='mg'),
}

# prep.py: id → (findikcim.com.tr ürün adresi, ön yüz sırası, arka yüz sırası|None, galeri sıraları)
PREP = {}
ITEMS = []


def item(id_, slug, f, b, gal, t, short, g, p, col, tile, d, facts, use, tg=(), cap=None):
    PREP[id_] = (slug, f, b, gal)
    imgs = [f'img/{id_}.png'] + ([f'img/{id_}-b.png'] if b is not None else []) + [f'img/{id_}-g{n}.jpg' for n in range(len(gal))]
    off = 2 if b is not None else 1
    jar = col == 'ezme'
    ITEMS.append(dict(id=id_, slug=slug, t=t, short=short, sub=f'{g} g · {"kavanoz" if jar else "kraft poşet"}', col=col, p=p, av=True,
                      k='jar' if jar else 'pouch', imgs=imgs, back=1 if b is not None else None, gal=list(range(off, off + len(gal))),
                      tile=tile, c=light(tile), dk=dark(tile), net=f'{g} g', nut=NUT.get(id_), tg=list(tg), cap=cap,
                      facts=facts, d=d, use=use, pack='kavanoz' if jar else 'poşet'))


USE_EZME = ['Kahvaltıda ekmeğin, krepin ya da waffle’ın üzerine sürülür.', 'Kek, kurabiye ve pasta tariflerinde dolgu ya da krema olarak kullanılır.']
USE_FINDIK = ['Çay ve kahve yanında atıştırmalık olarak.', 'Ofiste, yolda, çantada: 250 g’lık kilitli kraft poşette.']
USE_PASTA = ['Kek, kurabiye ve pasta hamurlarında.', 'Sütlü tatlıların, dondurmanın ve pastaların üzerinde.']

item('kakaolu', 'findikcim-kakaolu-findik-ezmesi-300-g-pmu23', 1, 3, [0, 2, 4], 'Kakaolu Fındık Ezmesi 300 g', 'Kakaolu ezme', 300, 250, 'ezme', '#7a4a2c',
     ['Giresun fındığının aroması kakaonun lezzetiyle buluşuyor. %30 fındık ve %4 kakao tozu içerir; Giresun fındıklarıyla hazırlanır.',
      'Taze ekmeğin üzerine sürebilir, waffle ile servis edebilir ya da kurabiyelerde dolgu olarak kullanabilirsiniz.',
      'İçindekiler: fındık (%30), şeker, bitkisel yağlar (ayçiçek, palm, pamuk), süt tozu, peyniraltı suyu tozu, kakao tozu (%4), kakao kütlesi, emülgatör (lesitin), doğala özdeş vanilya.'],
     [('%30', 'fındık'), ('%4', 'kakao tozu'), ('300 g', 'net miktar')], USE_EZME, tg=['cok-satan'])
item('sutlu', 'findikcim-sutlu-findik-ezmesi-300-g-pmu21', 1, 3, [0, 2, 4], 'Sütlü Fındık Ezmesi 300 g', 'Sütlü ezme', 300, 250, 'ezme', '#c89a62',
     ['Çifte kavrulmuş Giresun fındığının aroması sütün yumuşak lezzetiyle buluşuyor. %35 fındık ve %4 süt tozu içerir.',
      'Kreplerin arasına ekleyebilir ya da pasta kremalarına karıştırabilirsiniz.',
      'İçindekiler: fındık (%35), şeker, bitkisel yağlar (ayçiçek, palm, pamuk), peyniraltı suyu tozu, süt tozu (%4), tuz, emülgatör (lesitin), doğala özdeş vanilya.'],
     [('%35', 'fındık'), ('Çifte', 'kavrulmuş fındık'), ('300 g', 'net miktar')], USE_EZME, tg=['cok-satan'])
item('sekerli', 'findikcim-sekerli-findik-ezmesi-300-g-pmu24', 1, None, [0, 2, 3], 'Şekerli Fındık Ezmesi 300 g', 'Şekerli ezme', 300, 350, 'ezme', '#b9803e',
     ['Özenle seçilen Giresun fındıklarından, %75 fındık içeriğiyle. Çifte kavrulmuş fındığın belirgin aroması tatlı bir dokunuşla.',
      'Taze ekmeğin üzerine sürebilir, pankeklerin arasına ekleyebilir ya da keklerde dolgu olarak kullanabilirsiniz. Etikete göre palm yağı içermez.'],
     [('%75', 'fındık'), ('Palm yağı', 'içermez'), ('300 g', 'net miktar')], USE_EZME)
item('sekersiz', 'findikcim-sekersiz-100-findik-ezmesi-270-g-pmu136', 1, 2, [0, 4, 3], 'Şekersiz %100 Fındık Ezmesi 270 g', '%100 fındık ezmesi', 270, 350, 'ezme', '#a8743c',
     ['Tek bileşen: yalnızca çifte kavrulmuş Giresun tombul fındığı. Şeker, palm yağı ve koruyucu içermez.',
      'Kızarmış ekmeğin üzerine sürün, yoğurt ya da yulaf kasesine ekleyin; tatlı tariflerinde kullanın.',
      'İçindekiler: %100 çifte kavrulmuş Giresun tombul fındığı. Alerjen: fındık içerir.'],
     [('%100', 'fındık'), ('0', 'şeker ilavesi'), ('270 g', 'net miktar')], USE_EZME, tg=['cok-satan'], cap='#2f7a3a')
item('dutlu', 'findik-ezmesi-dutlu-katkisiz-270-gr-pmu138', 1, None, [0, 2, 3], 'Dutlu Fındık Ezmesi 270 g', 'Dutlu ezme', 270, 375, 'ezme', '#8a5a2e',
     ['%70 fındık, %30 dut. Çifte kavrulmuş Giresun fındığı dutla yoğrulur; katkısız, trans yağ içermez.',
      'Kahvaltıda ekmeğe sürülür; pasta ve tatlılarda kullanılır.'],
     [('%70', 'fındık'), ('%30', 'dut'), ('Katkısız', 'trans yağ yok')], USE_EZME, cap='#e7c43a')
item('keciboynuzu', 'findikcim-keciboynuzu-ozlu-findik-ezmesi-270-g-pmu141', 1, None, [0, 2, 3], 'Keçiboynuzu Özlü Fındık Ezmesi 270 g', 'Keçiboynuzlu ezme', 270, 375, 'ezme', '#5a3424',
     ['Çifte kavrulmuş Giresun tombul fındığı keçiboynuzu özüyle buluşuyor: %70 fındık, %30 keçiboynuzu özü.',
      'Kahvaltıda ekmeğe sürebilir, yulaf lapasına karıştırabilir ya da ev yapımı keklerde kullanabilirsiniz.'],
     [('%70', 'fındık'), ('%30', 'keçiboynuzu özü'), ('270 g', 'net miktar')], USE_EZME, cap='#b23a3a')
item('citirnat', 'citirnat-hindistan-cevizli-sutlu-findik-ezmesi-300-g-pmu148', 2, None, [0, 1, 5], 'Çıtırnat Hindistan Cevizli Sütlü Fındık Ezmesi 300 g', 'Çıtırnat', 300, 375, 'ezme', '#cdb38c',
     ['Sütlü fındık ezmesi Hindistan ceviziyle: %35 Giresun tombul fındığı, saf kakao yağıyla hazırlanır.',
      'Palm yağı ve koruyucu içermez. Siparişinize özel, aynı gün üretilir.'],
     [('%35', 'fındık'), ('Palm yağı', 'içermez'), ('Aynı gün', 'üretilir')], USE_EZME, tg=['yeni'], cap='#2a2a2a')
item('kitirella', 'kitirella-findik-parcacikli-cikolatali-findik-ezmesi-300-g-pmu147', 2, None, [0, 1, 3, 4], 'Kıtırella Fındık Parçacıklı Çikolatalı Ezme 300 g', 'Kıtırella', 300, 375, 'ezme', '#4f2f22',
     ['Çikolatalı fındık ezmesi bol kıyılmış fındıkla: %27 fındık içeriğine ilave %30 kıyılmış fındık. Saf kakao yağıyla hazırlanır.',
      'Palm yağı ve koruyucu içermez. Siparişinize özel, aynı gün üretilir.'],
     [('%27 + %30', 'fındık + kıyılmış fındık'), ('Palm yağı', 'içermez'), ('300 g', 'net miktar')], USE_EZME, tg=['yeni'], cap='#2f4f9a')
item('nuthouse', 'nuthouse-findik-parcacikli-sutlu-findik-ezmesi-300-g-pmu154', 1, None, [0, 2, 6], 'NutHouse Fındık Parçacıklı Sütlü Ezme 300 g', 'NutHouse', 300, 375, 'ezme', '#d9773a',
     ['Sütlü fındık ezmesi kıyılmış bütün fındık parçalarıyla: %35 fındık, ilave %6,5 kıyılmış bütün fındık.',
      'Palm yağı ve koruyucu içermez. Siparişinize özel, aynı gün üretilir.'],
     [('%35', 'fındık'), ('+%6,5', 'kıyılmış fındık'), ('Palm yağı', 'içermez')], USE_EZME, tg=['yeni'], cap='#e0662a')

item('cifte-kavrulmus', 'cifte-kavrulmus-ic-findik-250-gr-pmu54', 1, None, [0], 'Çifte Kavrulmuş İç Fındık 250 g', 'Çifte kavrulmuş', 250, 290, 'findik', '#b58a4c',
     ['Giresun fındığının en aromatik ve çıtır hali: ekstra kavrulma işlemiyle yoğun bir lezzet.',
      '250 gramlık pratik paketiyle ofiste, çantada ya da çay ve kahve saatlerinde yanınızda.'],
     [('250 g', 'net miktar'), ('Çifte', 'kavrulmuş'), ('Giresun', 'fındığı')], USE_FINDIK, tg=['cok-satan'])
item('naturel-cig', 'naturel-cig-findik-islemsiz-250-gr-pmu93', 1, None, [0], 'Naturel Çiğ Fındık 250 g', 'Naturel çiğ fındık', 250, 230, 'findik', '#8a5a36',
     ['Hiçbir ısıl işlem görmeden, en saf haliyle paketlenen naturel çiğ fındık.',
      'Ara öğünlerde ve günün temposunda yanınızda taşıyabileceğiniz 250 g’lık pratik ambalaj.'],
     [('250 g', 'net miktar'), ('İşlemsiz', 'çiğ fındık'), ('Kraft', 'kilitli poşet')], USE_FINDIK)
item('pikola', 'pikola-findik-250-gr-pmu64', 1, None, [0], 'Pikola Fındık 250 g', 'Pikola fındık', 250, 350, 'findik', '#c79a58',
     ['Fındığın en küçük, en yağlı ve aroması en yoğun hali: pikola fındık.',
      'Tatlı ve çikolata yapımında, kahve yanı sunumlarda; yüksek yağ oranıyla tariflerde yoğun aroma bırakır.'],
     [('250 g', 'net miktar'), ('Pikola', 'küçük taneli'), ('Yoğun', 'aroma')], USE_PASTA)
item('zarli-tuzlu', 'zarli-tuzlu-findik-250-gr-pmu62', 2, None, [0, 1], 'Zarlı Tuzlu Fındık 250 g', 'Zarlı tuzlu fındık', 250, 300, 'findik', '#7a4a2a',
     ['Kendi ince zarıyla birlikte kavrulup tuzla lezzetlendirilen fındık.',
      'Akşam sohbetlerinin, içecek sunumlarının ve misafir ikramlarının atıştırmalığı.'],
     [('250 g', 'net miktar'), ('Zarlı', 'kavrulmuş'), ('Tuzlu', 'atıştırmalık')], USE_FINDIK)
item('kabuklu-tuzlu', 'kabuklu-citlatilmis-tuzlu-findik-250-gr-pmu60', 2, None, [0, 1], 'Kabuklu Çıtlatılmış Tuzlu Fındık 250 g', 'Kabuklu tuzlu fındık', 250, 220, 'findik', '#6b4a32',
     ['Hafifçe çıtlatılmış kabuğu sayesinde elle kolayca açılan, tuzlu kavrulmuş fındık.',
      'Fındığın tazeliği kabuğun içinde kalır; film geceleri ve dost sohbetleri için.'],
     [('250 g', 'net miktar'), ('Çıtlatılmış', 'kabuklu'), ('Tuzlu', 'kavrulmuş')], USE_FINDIK)
item('findik-unu', 'findik-unu-glutensiz-250-gr-pmu8', 2, None, [0, 1], 'Fındık Unu (Glutensiz) 250 g', 'Fındık unu', 250, 250, 'findik', '#d1ad7c',
     ['İç fındığın öğütülmesiyle elde edilen ince yapılı fındık unu; glutensiz tarifler, kek, kurabiye ve pastacılık için.',
      'Alerjen uyarısı: doğal olarak glutensizdir; ancak üretim tesisinde gluten içeren ürünler de işlendiği için eser miktarda çapraz bulaşma riski vardır.'],
     [('250 g', 'net miktar'), ('Glutensiz', 'fındık unu'), ('İnce', 'öğütülmüş')], USE_PASTA)
item('kiyilmis', 'kiyilmis-findik-250-g-pastacilik-ve-tatlilar-ici-pmu5', 2, None, [0, 1], 'Kıyılmış Fındık 250 g', 'Kıyılmış fındık', 250, 250, 'findik', '#c49a62',
     ['Pasta, kek, kurabiye ve sütlü tatlı tariflerinde kullanılan kıyılmış fındık.',
      'Hamura ve iç harca karıştırılır ya da tatlıların üzerine serpilir.'],
     [('250 g', 'net miktar'), ('Kıyılmış', 'fındık'), ('Pasta', 've tatlılar için')], USE_PASTA)
item('krokan-250', 'findikcim-findik-krokan-bar-250-g-pmu161', 2, None, [0, 1, 3], 'Fındık Krokan Bar 250 g', 'Krokan bar', 250, 325, 'krokan', '#c07a2c',
     ['Giresun fındığının aroması krokanın tatlı ve çıtır dokusuyla buluşuyor.',
      'Çay saatinde ya da kahvenin yanında; küçük parçalar halinde dondurmanın üzerine de serpilebilir.'],
     [('250 g', 'net miktar'), ('Çıtır', 'krokan'), ('Giresun', 'fındığı')], ['Çay ve kahve yanında.', 'Dondurma ve tatlıların üzerinde, parçalanarak.'])
item('krokan-90', 'findikcim-findik-krokan-bar-90-g-pmu160', 1, None, [0, 2], 'Fındık Krokan Bar 90 g', 'Krokan bar 90 g', 90, 150, 'krokan', '#a8682a',
     ['Geleneksel fındık krokanın çıtırlığı, Giresun tombul fındığıyla.',
      '90 g’lık boyutuyla gün içindeki tatlı molalara eşlik eder.'],
     [('90 g', 'net miktar'), ('Çıtır', 'krokan'), ('Giresun', 'fındığı')], ['Türk kahvesinin yanında, küçük parçalar halinde.'])

COLLECTIONS = {
    'ezme': ('Fındık ezmeleri', 'Fındık ezmesi', 'Kakaolu, sütlü, şekerli, şekersiz %100, dutlu, keçiboynuzlu ve fındık parçacıklı ezmeler.'),
    'findik': ('Fındık', 'Fındık', 'Çifte kavrulmuş, naturel çiğ, pikola, zarlı tuzlu, kabuklu fındık; fındık unu ve kıyılmış fındık.'),
    'krokan': ('Krokan', 'Krokan', 'Giresun fındığıyla çıtır fındık krokan barlar.'),
}
COL_ORDER = ['ezme', 'findik', 'krokan']
SERGI_GROUPS = [('tum', 'Tümü'), ('ezme', 'Ezmeler'), ('findik', 'Fındık'), ('krokan', 'Krokan')]

# ------------------------------------------------------------------ menü ve arama
NAV = [('magaza.html', 'ürünler'), ('magaza.html?c=ezme', 'ezmeler'), ('magaza.html?c=findik', 'fındık'),
       ('hakkimizda.html', 'hikayemiz'), ('iletisim.html', 'bize ulaşın')]
SEARCH_PH = 'Kakaolu, şekersiz, pikola…'
SEARCH_POP = [('Kakaolu', 'q=kakaolu'), ('Şekersiz', 'q=%C5%9Fekersiz'), ('Krokan', 'c=krokan'), ('Ezmeler', 'c=ezme'), ('Fındık', 'c=findik')]
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('KVKK aydınlatma metni', '#'), ('Cayma hakkı', '#')]

FOOTER_BLURB = 'Giresun fındığından ezmeler, kavrulmuş ve naturel fındık, krokan. Bulancak, Giresun.'
LOGO_ALT = 'Fındıkcım'
LOGO_FULL_ALT = 'Fındıkcım'
NEWS_H = ('Fındıkcım bültenine katılın,', 'yeni ezmelerden ilk siz haberdar olun.')
PACK = 'kavanoz'

# ------------------------------------------------------------------ anasayfa: yeşil zeminde kütük kaideler
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 470
PODIUM = [('cifte-kavrulmus', 148, 716, 262), ('sutlu', 452, 727, 214), ('sekersiz', 830, 742, 250),
          ('kakaolu', 1217, 727, 214), ('krokan-250', 1523, 714, 262)]
PODIUM_LBL = [(148, 806), (452, 822), (830, 860), (1217, 822), (1523, 806)]
PODIUM_C = 2
PODIUM_RIM = '#fff3c4'
HERO_TITLE_TOP = 150
HERO_BAR_TOP = 884
HERO_BG = '#123a1c'

HOME_TITLE = 'Fındıkcım | Giresun fındığından fındık ezmesi, fındık ve krokan'
HOME_DESC = 'Fındıkcım: çifte kavrulmuş Giresun fındığından kakaolu, sütlü, şekerli ve şekersiz %100 fındık ezmeleri; kavrulmuş ve naturel fındık, fındık unu ve krokan.'
HERO = dict(
    l1='Giresun’dan', l2='kavanoza.',
    sr='Fındıkcım: çifte kavrulmuş Giresun fındığından fındık ezmeleri, fındık ve krokan.',
    hint='Çifte kavrulmuş · Giresun fındığı',
    tip_c='Fareyle çevir · tıkla, incele', tip='Fareyle çevir · tıkla, seç', tip_t='Kaydır, lezzetini değiştir',
)
CHAPTERS = [('anasayfa', 'Lezzetini seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Kavanozu çevir', 'light'),
            ('freeze-dry', 'Çifte kavrulmuş', 'light'), ('her-an', 'Her an', 'light'), ('urunler', 'Tüm ürünler', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['sekersiz', 'kakaolu', 'sutlu', 'kitirella', 'nuthouse', 'cifte-kavrulmus', 'krokan-250']
TURN = dict(
    eye='Kavanozu çevirin', l1='Etiketinde ne yazıyorsa,', l2='içinde o var.',
    lead='Kavanozu sürükleyip çevirin. Her ezmenin fındık oranı etiketinde yazar: kakaoluda %30, sütlüde %35, şekerlide %75, şekersizde %100.',
    ticks=[('Çifte kavrulmuş', 'Ezmeler çifte kavrulmuş Giresun fındığıyla hazırlanır.'),
           ('Palm yağı içermez', 'Şekersiz, şekerli, Çıtırnat, Kıtırella ve NutHouse ezmelerinde.'),
           ('Aynı gün üretilir', 'Çıtırnat, Kıtırella ve NutHouse siparişinize özel hazırlanır.')],
)
FD = dict(
    eye='Çifte kavrulmuş', l1='Tombul fındık,', l2='iki kez kavrulur.',
    lead='Ezmelerin ve kavrulmuş fındığın aroması buradan gelir: Giresun tombul fındığı çifte kavrulur, sonra ezilir ya da paketlenir.',
    cta='Hikayemizi okuyun',
    steps=[('leaf', 'Seçilir', 'Giresun tombul fındığı özenle seçilir.'),
           ('sun', 'Çifte kavrulur', 'İki kez kavrulan fındığın aroması belirginleşir.'),
           ('drop', 'Ezilir', 'Ezmeye ya da kilitli kraft poşete.')],
    chips=[('0', 'şeker (şekersiz ezme)'), ('0', 'palm yağı (şekersiz ezme)')],
    big=dict(to=100, pre='%', lbl='fındık', sub='(şekersiz fındık ezmesi)'),
)
ANY = dict(eye='Günün her anında', l1='Kahvaltıdan', l2='tatlıya.')
MOMENTS = [('sun', 'Kahvaltıda'), ('case', 'İşte'), ('car', 'Yolda'), ('school', 'Okulda'), ('dumbbell', 'Sporda'), ('leaf', 'Sofrada')]
USES = [('sekersiz', 'Kahvaltıda', '1 kaşık', 'Kızarmış ekmeğe %100 fındık ezmesi.'),
        ('cifte-kavrulmus', 'Çay saatinde', '250 g', 'Çifte kavrulmuş iç fındık.'),
        ('kiyilmis', 'Tatlıda', '250 g', 'Pastanın üstüne kıyılmış fındık.'),
        ('krokan-250', 'Kahve yanında', '250 g', 'Çıtır fındık krokan bar.')]
SETS = dict(eye='Tüm ürünler', l1='Ezme, fındık, krokan:', l2='{n} Giresun lezzeti.')
END = dict(eye='Aramıza katılın', l1='Yeni ezmelerden', l2='ilk siz haberdar olun.', wa='Sipariş, toptan ve iş birlikleri için')

# ------------------------------------------------------------------ ürün sayfası
PDP = dict(
    head='Giresun fındığı, <em>çifte kavrulmuş.</em>',
    nut_tick='Besin değerleri etikette',
    nut_line=lambda n: f'100 gramında {str(n["kcal"]).replace(".", ",")} kcal, {str(n["yag"]).replace(".", ",")} g yağ, {str(n["protein"]).replace(".", ",")} g protein.',
    nut_src='Kaynak: findikcim.com.tr’deki etiket görseli (100 g). Güncel değerler için lütfen ambalajı esas alın.',
    ship='Siparişler 0–1 iş günü içinde kargoya verilir.',
)
SHOP_TITLE = 'Mağaza | Fındıkcım'
SHOP_DESC = 'Fındıkcım ürünleri: fındık ezmeleri, kavrulmuş ve naturel fındık, fındık unu ve krokan.'

# ------------------------------------------------------------------ hikayemiz
ABOUT = dict(
    title='Hikayemiz | Fındıkcım',
    desc='Fındıkcım Gıda: Bulancak, Giresun. Giresun fındığından fındık ezmeleri, fındık ve krokan.',
    eye='Bulancak, Giresun',
    lead='Giresun tombul fındığından ezme, kavrulmuş fındık ve krokan.',
    jars=['sekersiz', 'kakaolu', 'cifte-kavrulmus'],
    s_eye='Farkımız', s_l1='Fındık oranı', s_l2='etikette yazar.',
    prose=['Her ezmenin fındık oranı kavanozunda yazar: kakaoluda %30, sütlüde %35, şekerlide %75. Şekersiz ezmenin içinde yalnızca çifte kavrulmuş Giresun tombul fındığı var.',
           'Çıtırnat, Kıtırella ve NutHouse saf kakao yağıyla hazırlanır; palm yağı ve koruyucu içermez, siparişe özel aynı gün üretilir.',
           'Fındık tarafında çifte kavrulmuş iç fındık, naturel çiğ fındık, pikola, zarlı tuzlu ve kabuklu çıtlatılmış fındık; mutfak için fındık unu ve kıyılmış fındık var.'],
    steps=[('leaf', 'Seçilir', 'Giresun tombul fındığı.'),
           ('sun', 'Çifte kavrulur', 'Aroma belirginleşir.'),
           ('drop', 'Ezilir', 'Kavanoza, ezme olarak.'),
           ('truck', 'Yola çıkar', 'Bulancak’tan kapınıza.')],
    c_eye='Ürünler', c_l1='Ezme, fındık', c_l2='ve krokan.',
    c_lead='Dokuz fındık ezmesi, yedi çeşit fındık ve fındık krokan.',
    cats=[('Fındık ezmeleri', 'Kakaolu, sütlü, şekerli, şekersiz %100, dutlu ve keçiboynuzlu.'),
          ('Özel ezmeler', 'Çıtırnat, Kıtırella ve NutHouse: palm yağsız, aynı gün üretim.'),
          ('Fındık', 'Çifte kavrulmuş, naturel çiğ, pikola, zarlı tuzlu, kabuklu; fındık unu ve kıyılmış fındık.'),
          ('Krokan', '90 g ve 250 g fındık krokan bar.')],
    picks=['sekersiz', 'kakaolu', 'kitirella', 'cifte-kavrulmus'], picks_h='Fındıkcım favorileri',
)
CONTACT_LEAD = 'Sipariş, toptan ve iş birliği talepleriniz için bizi arayabilir, WhatsApp’tan yazabilir, e-posta gönderebilir ya da formu doldurabilirsiniz.'
