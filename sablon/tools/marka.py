"""
MARKA DOSYASI: yeni bir müşteri için yalnızca bu dosya (ve tools/.cache/src içindeki görseller) değişir.

Buradaki örnek Freshbak Crispy'dir (şablonun çıktığı site). Yeni marka için:
  1. Bu dosyayı kopyalayıp değerleri değiştirin (SABLON.md adım adım anlatır).
  2. Görselleri tools/.cache/src altına koyun (logo, sahne fotoğrafı, ürün görselleri).
  3. python3 tools/build.py && node tools/render3d.js && (sunucu açıkken) node tools/poster.js

Kural: değer uydurulmaz. Fiyat, gramaj, besin değeri, adres gibi her bilgi müşterinin sitesinden ya da
ambalajından gelir; bilinmeyen alan boş bırakılır (sayfa o satırı göstermez).
"""

# ------------------------------------------------------------------ kimlik
BRAND = 'Freshbak'                 # kartlardaki marka adı, kurumsal menü başlığı
SITE = 'Freshbak Crispy'           # sayfa başlıklarının sonu, og:site_name
WORD = 'freshbak'                  # altbilgideki ve son bölümdeki büyük kelime
CART_KEY = 'freshbak-cart-v1'      # tarayıcıdaki sepet anahtarı (marka başına farklı olmalı)
THEME_COLOR = '#123516'            # mobil tarayıcı çubuğu
FREE_SHIP = 450                    # ₺; 0 ise kargo satırları gösterilmez
FREE_SHIP_NOTE = 'freshbak.com’daki kargo koşulu'
SOURCE_NOTE = 'Tasarım önizlemesi: fiyatlar ve stok durumu freshbak.com’dan alınmıştır (KDV dahil).'
ORIGIN = ('Torbalı’da üretilir', 'İzmir')   # (rozet başlığı, şehir) — üretici adının yanına eklenir; None ise gösterilmez

CONTACT = {
    'tel': '0232 864 22 00', 'tel_href': 'tel:+902328642200',
    'mail': 'info@freshbak.com', 'mail_href': 'mailto:info@freshbak.com',
    'web': 'freshbak.com', 'web_href': 'https://www.freshbak.com/',
    'ig': '@freshbakcrispy', 'ig_href': 'https://www.instagram.com/freshbakcrispy/',
    'yt_href': 'https://www.youtube.com/channel/UCTRDOtb-owMQ8A0KaqnxCXQ',
    'li_href': 'https://www.linkedin.com/company/freshbak',
    'addr': 'İzmir Pancar Organize Sanayi Bölgesi 7. Sokak No:3, 35865 Torbalı / İzmir',
    'maker': 'Freshbak Organik Doğal Gıda San. ve Tic. A.Ş.',
    'map_q': 'Pancar Organize Sanayi Bölgesi Torbalı',
}
# üst menüdeki sosyal ikonlar: (CONTACT anahtarı, ikon, ad) — anahtarı olmayanlar atlanır
SOCIAL = [('ig_href', 'insta', 'Instagram'), ('yt_href', 'yt', 'YouTube'), ('li_href', 'li', 'LinkedIn')]

# ------------------------------------------------------------------ görseller (tools/.cache/src)
LOGO = 'logo.png'          # şeffaf PNG
LOGO_CROP_H = 150          # üst menüde logonun yalnızca üst kısmı (slogan hariç); None ise tamamı
STAGE_EXT = 'edge'      # geniş ekranda sahnenin dışı: 'edge' (kenar uzatma), 'mirror' (ayna, doğal sahneler), 'wall' (düz duvar), 'rows' (raf/tezgâh: STAGE_ROWS ile satır satır yatay devam)
HERO_PHOTO = 'hero-photo.png'   # anasayfa sahnesi, 1672×941 önerilir
LOGO_W, LOGO_H = 150, 85   # üst menüde logo kutusu (oran)
LOGO_FULL_W, LOGO_FULL_H = 170, 137
# ürün görselleri: her üründe 'imgs' listesi verilmezse bu kalıpla aranır (k: 0 ön yüz, back, gal…)
IMG_PATTERN = 'img/{slug}--{k}'
PRODUCT_URL = 'https://www.freshbak.com/urun/{slug}'

# ------------------------------------------------------------------ renk
# None: tools/site.base.css olduğu gibi (Freshbak yeşili). Başka marka için ör.
# RECOLOR = dict(hue=350, sat=1.0, light_hue=32)  → yeşil tonlar şarap kırmızısına, açık zeminler kreme döner.
# OVERRIDES: tek tek renk değişimi {'#f2d31b': '#ffc94a'} (eşleme RECOLOR'dan sonra uygulanır, rgba'lar dahil)
RECOLOR = None
OVERRIDES = {}

# ------------------------------------------------------------------ ürünler
N_KEYS = ('kcal', 'kj', 'yag', 'doymus', 'karb', 'seker', 'lif', 'protein', 'tuz')


def N(kcal, kj, yag, doymus, karb, seker, lif, protein, tuz):
    return dict(zip(N_KEYS, (kcal, kj, yag, doymus, karb, seker, lif, protein, tuz)))


def fmt(v):
    return (f'{v:.1f}'.rstrip('0').rstrip('.') if isinstance(v, float) else str(v)).replace('.', ',')


USE_FRUIT = ['Kahvaltılık mısır gevreğine eklenir.', 'Tatlı, dondurma, puding, çikolata, bisküvi ve keklerin içine konulur.',
             'Yoğurt, smoothie, milkshake, waffle, pankek ve pasta süslemelerinde kullanılır.', 'Atıştırmalık olarak tüketilir.']
USE_LIME = ['İçme suyuna, sodaya eklenir.', 'Limonata yapımında kullanılır.', 'Smoothie, frozen, detoks içeceği yapımında kullanılır.',
            'Tatlı, dondurma, cheesecake yapımında ve süslemesinde kullanılır.']
USE_VEG = ['Çorbalara eklenir.', 'Pilav karışımlarının içine konulur.', 'Salata, makarna, et sunumlarında kullanılır.', 'Atıştırmalık olarak tüketilir.']


def fruit(id_, name, g, word, p, av, back, gal, tile, c, dk, nut, pack_kcal, col='meyveler', use=USE_FRUIT, tg=()):
    return dict(id=id_, t=f'Freeze-Dried {name} {g} g', short=name, sub=f'{g} g · çıtır {word}', col=col, p=p, av=av,
                slug=f'freeze-dried-{id_}-{g}g', back=back, gal=gal, tile=tile, c=c, dk=dk, net=f'{g} g', nut=nut, tg=list(tg),
                facts=[(f'{g} g', 'net ağırlık'), (f'~{pack_kcal} kcal', '1 paket'), ('0', 'şeker ilavesi')],
                d=[f'Freeze Dry metoduyla tüm besin değerleri korunarak kurutulmuş, doğal, katkısız, şeker ilavesiz çıtır {word}. 1 paket yaklaşık {pack_kcal} kalori.',
                   'Freshbak, dondurarak kurutma (freeze-dry) teknolojisiyle meyvenin yalnızca suyunu alır: çıtır çıtır, aromasından ödün vermeden ve hiçbir katkı maddesi eklemeden, yanınızda taşıyabileceğiniz paketlerde.'],
                use=use)


def powder(id_, name, p, av, back, gal, tile, c, dk, nut, tg=()):
    return dict(id=f'{id_}-tozu', t=f'Freeze-Dried {name} Tozu 60 g', short=f'{name} Tozu', sub='60 g · toz haline getirilmiş kuru meyve', col='tozlar',
                p=p, av=av, slug=f'freeze-dried-{id_}-tozu-60g', back=back, gal=gal, tile=tile, c=c, dk=dk, net='60 g', nut=nut, tg=list(tg),
                facts=[('60 g', 'net ağırlık'), (f'{fmt(nut["lif"])} g', 'lif / 100 g'), ('0', 'şeker ilavesi')],
                d=[f'Freeze dried teknolojisiyle dondurularak kurutulmuş {name.lower() if name != "İncir" else "incir"} tozu; toz haline getirilmiş kuru meyve.',
                   'Etiketindeki ibareler: katkısız, şeker ilavesiz. “Tükettiği gıdalara önem verenlere doğal bir lezzet yarattık.”'],
                use=['Smoothie, milkshake ve yoğurda karıştırılır.', 'Dondurma, muffin, kek ve tatlı tariflerinde kullanılır.', 'Hamura ve kremalara doğal renk ve aroma katar.'])


# Ürün alanları:
#   id, t (tam ad), short (kısa ad), sub (alt satır), col (koleksiyon), p (₺), av (stokta mı), tg (etiketler: cok-satan, yeni)
#   k: 'pouch' (poşet, varsayılan) ya da 'jar' (kavanoz / teneke: silüetten silindir)
#   slug ya da imgs: görseller (0 = ön yüz). back: arka yüz görselinin sırası (None: ön yüz aynalanır). gal: galeri sıraları
#   tile, c, dk: karo rengi, ürün rengi, koyu ton. net, nut (100 g, N(...)), facts [(değer, etiket)], d [paragraflar], use [maddeler]
ITEMS = [
    fruit('cilek', 'Çilek', 15, 'çilek dilimleri', 111.99, True, 4, [1, 2, 3], '#d8343f', '#e0475a', '#5e0d18',
          N(358, 1498, 0.6, 0.1, 77, 77, 13, 4.9, '< 0,0125'), 54, tg=['cok-satan']),
    fruit('ahududu', 'Ahududu', 20, 'ahududu', 124.99, True, 5, [1, 2, 3, 4], '#c8365e', '#d24c70', '#560f26',
          N(340, 1423, 4.6, 0, 78, 29, 43, 7.8, 0.02), 68, tg=['cok-satan']),
    fruit('yaban-mersini', 'Yaban Mersini', 20, 'yaban mersini', 124.99, True, 4, [1, 2, 3], '#3a4c9c', '#4a5db0', '#141c44',
          N(320, 1339, 1.7, 0, 82, 56, 14, 3.9, 0.01), 64, tg=['cok-satan']),
    fruit('muz', 'Muz', 30, 'muz', 35.00, False, 3, [1, 2], '#e2b21f', '#efc232', '#5e4506',
          N(370, 1548, '<0,5', 0.2, 84, 35, 8.2, 3.7, 0), 111),
    fruit('incir', 'İncir', 30, 'incir dilimleri', 159.98, True, 2, [1], '#a0466e', '#b35a80', '#40152a',
          N(368, 1548, 4.2, 0, 68, 67, 19, 4.9, 0.02), 110, tg=['yeni']),
    fruit('bogurtlen', 'Böğürtlen', 20, 'böğürtlen', 124.99, True, 2, [1], '#5a2d63', '#6c3a76', '#22102a',
          N(333, 1393, 3.9, 0, 79, 38, 41, 11, 0.02), 67),
    fruit('elma', 'Elma Küp', 25, 'elma küpleri', 79.99, True, 2, [1], '#c9413b', '#d4554c', '#5a1512',
          N(358, 1514, 0, 0, 79, 72, 16, 2.5, 0.02), 90),
    fruit('karadut', 'Karadut', 20, 'karadut', 99.99, True, 3, [1, 2], '#4c1e40', '#5e2a52', '#1e0a19',
          N(323, 1351, 3.0, 0, 74, 61, 13, 11, 0.04), 65),
    fruit('lime', 'Lime', 15, 'lime dilimleri', 45.00, False, 3, [1, 2], '#6aa630', '#7db83a', '#264a10',
          N(355, 1498, 1.4, 0, 71, 12, 19, 4.8, 0.04), 53, use=USE_LIME),
    fruit('misir-bezelye', 'Mısır Bezelye', 40, 'mısır ve bezelye', 45.00, True, 2, [1], '#d8a91e', '#e2b934', '#4d3a05',
          N(326, 1364, 3.1, '<0,5', 65, 21, 15, 17, 0.10), 130, col='sebzeler', use=USE_VEG),
    powder('cilek', 'Çilek', 84.99, True, 3, [1, 2], '#d8343f', '#e0475a', '#5e0d18', N(359, 1519, 0.6, 0.1, 77, 76, 13, 4.9, 0)),
    powder('ahududu', 'Ahududu', 104.00, False, 2, [1], '#c8365e', '#d24c70', '#560f26', N(414, 1738, 4, 0, 69, 25, 38, 6.9, 0)),
    powder('bogurtlen', 'Böğürtlen', 64.99, True, 1, [], '#5a2d63', '#6c3a76', '#22102a', N(348, 1462, 1.2, 0, 60, 29, 31, 8.3, 0)),
    powder('karadut', 'Karadut', 59.99, False, 1, [], '#4c1e40', '#5e2a52', '#1e0a19', N(339, 1430, 2.6, 0, 64, 53, 11, 9.2, 0.2)),
    powder('lime', 'Lime', 35.00, True, 3, [1, 2], '#6aa630', '#7db83a', '#264a10', N(354, 1492, 1.4, 0, 71, 12, 19, 4.8, 0)),
    powder('limon', 'Limon', 49.50, True, 1, [], '#e3c51f', '#ecd23a', '#5a4b05', N(383, 1609, 1.9, 0, 69, 16, 30, 7.7, 0)),
    powder('muz', 'Muz', 55.49, True, 1, [], '#e2b21f', '#efc232', '#5e4506', N(370, 1568, 0.3, 0.2, 84, 35, 8.2, 3.7, 0)),
    powder('seftali', 'Şeftali', 64.99, False, 1, [], '#ec8a3c', '#f29b50', '#6a3008', N(347, 1466, 2.1, 0, 70, 60, 11, 6.4, 0)),
    powder('incir', 'İncir', 64.99, True, None, [], '#a0466e', '#b35a80', '#40152a', N(368, 1548, 4.2, 0, 68, 67, 19, 4.9, 0.02)),
]
# koleksiyonlar (sıra = mağaza filtresi sırası): anahtar → (çoğul başlık, tekil etiket, kısa açıklama)
COLLECTIONS = {
    'meyveler': ('Çıtır meyveler', 'Meyve', 'Çilek, ahududu, yaban mersini, incir, karadut ve daha fazlası.'),
    'tozlar': ('Meyve tozları', 'Meyve tozu', 'Toz haline getirilmiş kuru meyve: smoothie, tatlı ve hamura.'),
    'sebzeler': ('Çıtır sebzeler', 'Sebze', 'Çorbaya, pilava ve salataya çıtır mısır ve bezelye.'),
}
COL_ORDER = ['meyveler', 'tozlar', 'sebzeler']        # sıralama ve mağaza filtresi
SERGI_GROUPS = [('tum', 'Tümü'), ('meyveler', 'Meyveler'), ('tozlar', 'Tozlar'), ('sebzeler', 'Sebzeler')]   # ürün sergisi alt sekmeleri

# ------------------------------------------------------------------ menü ve arama
NAV = [('magaza.html', 'ürünler'), ('magaza.html?c=meyveler', 'meyveler'), ('magaza.html?c=tozlar', 'meyve tozları'),
       ('hakkimizda.html', 'hikayemiz'), ('iletisim.html', 'bize ulaşın')]
SEARCH_PH = 'Çilek, ahududu, meyve tozu…'
SEARCH_POP = [('Çilek', 'q=%C3%A7ilek'), ('Ahududu', 'q=ahududu'), ('Yaban mersini', 'q=yaban%20mersini'), ('Meyve tozları', 'c=tozlar'), ('Lime', 'q=lime')]
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('KVKK aydınlatma metni', '#'), ('İade ve değişim', '#')]

FOOTER_BLURB = 'Doğal, katkısız, şeker ilavesiz çıtır meyveler. Freeze dry yöntemiyle dondurularak kurutulur; Torbalı, İzmir.'
LOGO_ALT = 'Freshbak Crispy Fruit'
LOGO_FULL_ALT = 'Freshbak Crispy Fruit · eat & be happy'
NEWS_H = ('Freshbak bültenine katılın,', 'yeni ürünlerden ilk siz haberdar olun.')
PACK = 'poşet'          # ürün sayfası ve 3D metinlerinde ambalajın adı (poşet, kavanoz, kutu…)

# ------------------------------------------------------------------ anasayfa
# Sahne (HERO_PHOTO, PODIUM_W×PODIUM_H px): her kaidenin üst yüzeyinin orta x'i, y'si ve ürün boyu (px)
# fotoğraftan ölçülür. Ortadaki (PODIUM_C) seçili üründür; tıklanan ürün oraya döner (karusel).
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 470       # HZ: ufuk çizgisi (kamera yüksekliği), px
PODIUM = [('ahududu', 148, 716, 292), ('yaban-mersini', 452, 727, 336), ('cilek', 830, 742, 392),
          ('incir', 1217, 727, 336), ('karadut', 1523, 714, 292)]
PODIUM_LBL = [(148, 806), (452, 822), (830, 860), (1217, 822), (1523, 806)]   # ad/fiyat etiketlerinin orta noktası
PODIUM_C = 2
PODIUM_RIM = '#fff3c4'          # 3D arka ışık rengi
HERO_TITLE_TOP = 150            # başlığın üst kenarı (sahne px)
HERO_BAR_TOP = 884              # alt düğme çubuğu (sahne px)
HERO_BG = '#1d4a1e'             # sahne yüklenene kadar zemin

HOME_TITLE = 'Freshbak Crispy | Freeze dried çıtır meyveler ve meyve tozları'
HOME_DESC = 'Freshbak Crispy: freeze dry yöntemiyle kurutulmuş doğal, katkısız, şeker ilavesiz çıtır çilek, ahududu, yaban mersini, incir, karadut ve meyve tozları.'
HERO = dict(
    l1='Doğanın', l2='çıtır hali.',
    sr='Freshbak Crispy: freeze dry yöntemiyle dondurularak kurutulmuş, doğal, katkısız, şeker ilavesiz çıtır meyveler, sebzeler ve meyve tozları.',
    hint='Doğal · katkısız · şeker ilavesiz',
    tip_c='Fareyle çevir · tıkla, incele', tip='Fareyle çevir · tıkla, seç', tip_t='Kaydır, lezzetini değiştir',
)
CHAPTERS = [('anasayfa', 'Meyveni seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Paketi çevir', 'light'),
            ('freeze-dry', 'Freeze dry', 'light'), ('her-an', 'Her an', 'light'), ('urunler', 'Tüm ürünler', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['cilek', 'ahududu', 'yaban-mersini', 'incir', 'karadut', 'bogurtlen', 'elma', 'muz', 'lime', 'misir-bezelye', 'cilek-tozu']
TURN = dict(
    eye='Paketi çevirin', l1='İçinde ne varsa,', l2='etikette yazar.',
    lead='Poşeti sürükleyip çevirin: arka etikette 100 gramdaki besin değerleri, içindekiler ve üretici bilgisi yer alır. İçindekiler kısmında tek bir şey yazar: dondurularak kurutulmuş meyve.',
    ticks=[('Katkısız, şeker ilavesiz', 'Ön yüzdeki ibare; meyvenin kendisi, başka bir şey değil.'),
           ('Kilitli poşet', 'Açtıktan sonra tekrar kapatılarak saklanır.'),
           None],       # None: ORIGIN rozeti (üretim yeri)
)
FD = dict(
    eye='Freeze dry nedir?', l1='Sadece suyunu', l2='alıyoruz.',
    lead='Freshbak, meyveyi dondurarak kurutma (freeze-dry) yöntemiyle kurutur: meyve dondurulur ve suyu alınır. Sonuç, aromasından ödün vermeyen, çıtır çıtır, hiçbir katkı maddesi eklenmemiş bir atıştırmalık.',
    cta='Hikayemizi okuyun',
    steps=[('snow', 'Dondurulur', 'Taze meyve dondurularak kurutmaya hazırlanır.'),
           ('drop', 'Suyu alınır', 'Dondurulmuş meyvenin yalnızca suyu alınır.'),
           ('leaf', 'Çıtır kalır', 'Kilitli poşette, yanınızda taşıyabileceğiniz boyda.')],
    chips=[('0', 'katkı'), ('0', 'şeker ilavesi')],
    # büyük rakam: seçili üründe "kcal" ya da "lif" bilgisi varsa onu izler (js/home.js); yoksa bu değer kalır
    big=dict(to=54, pre='~', lbl='kalori', sub='(1 paket çilek, 15 g)'),
)
ANY = dict(eye='Her an yanında', l1='Bir poşet,', l2='bin bir kullanım.')
MOMENTS = [('sun', 'Kahvaltıda'), ('dumbbell', 'Sporda'), ('school', 'Okulda'), ('case', 'İşte'), ('car', 'Yolda'), ('leaf', 'Tariflerde')]
# "Her an" panelleri: (ürün, başlık, rakam, açıklama) — en fazla 4
USES = [('cilek', 'Kahvaltıda', '15 g', 'Kahvaltılık mısır gevreğine ve yoğurda çıtır çilek dilimleri.'),
        ('lime', 'İçeceklerde', '15 g', 'İçme suyuna, sodaya ve limonataya lime dilimleri.'),
        ('misir-bezelye', 'Yemeklerde', '40 g', 'Çorbaya, pilava ve salataya çıtır mısır ve bezelye.'),
        ('cilek-tozu', 'Tariflerde', '60 g', 'Smoothie, dondurma ve tatlılara çilek tozu.')]
SETS = dict(eye='Tüm ürünler', l1='Çilekten limona,', l2='{n} çıtır lezzet.')
END = dict(eye='Aramıza katılın', l1='Yeni ürünlerden', l2='ilk siz haberdar olun.', wa='Sipariş, toptan ve ihracat için')

# ------------------------------------------------------------------ ürün sayfası
PDP = dict(
    head='Etikette yazan, <em>poşette olan.</em>',     # HTML (em vurgu)
    nut_tick='Besin değerleri arka etikette',
    nut_src='Kaynak: poşetin arka etiketindeki besin değeri tablosu (100 g). Güncel değerler için lütfen ambalajı esas alın.',
    ship='Siparişleriniz özenle paketlenip hızlıca kargoya verilir.',
)
SHOP_TITLE = 'Mağaza | Freshbak Crispy'
SHOP_DESC = 'Freshbak Crispy ürünleri: freeze dried çıtır meyveler, mısır bezelye ve meyve tozları.'

# ------------------------------------------------------------------ hikayemiz
ABOUT = dict(
    title='Hikayemiz | Freshbak Crispy',
    desc='Freshbak Crispy: İzmir Torbalı’da freeze dry yöntemiyle üretilen doğal, katkısız, şeker ilavesiz çıtır meyveler ve meyve tozları.',
    eye='eat & be happy',
    lead='Bilinçli, sağlığına önem verenler için tadına doyamayacağınız çıtır çıtır, doğal, enfes bir lezzet yarattık: katkı maddesi içermeyen, damak tadınızı şenlendirecek, sağlıklı atıştırmalığın keyfini çıkarın.',
    jars=['ahududu', 'cilek', 'yaban-mersini'],
    s_eye='Farkımız lezzetimizde', s_l1='Dalından,', s_l2='poşetinize.',
    prose=['Freshbak Organik Doğal Gıda, İzmir’in Torbalı ilçesindeki Pancar Organize Sanayi Bölgesi’nde üretim yapıyor ve ürünlerini <b>Freshbak Crispy</b> markasıyla sunuyor.',
           'Paketlerimizin arka yüzündeki ifadeyle: “Türkiye’de bir ilk, dondurularak kurutma metodu ile dalından öz besin değerlerini ve formunu kaybetmeden size ve sevdiklerinize…”',
           'Meyvenin yalnızca suyunu alıyoruz; şeker, koruyucu ya da katkı maddesi eklemiyoruz. İçindekiler kısmında tek satır yazar: dondurularak kurutulmuş meyve.'],
    steps=[('leaf', 'Dalından', 'Paketteki ifadeyle: dalından, öz besin değerleriyle.'),
           ('snow', 'Dondurulur', 'Freeze dry: dondurularak kurutma.'),
           ('drop', 'Suyu alınır', 'Aromasından ödün vermeden, çıtır çıtır.'),
           ('sun', 'Yanınızda', 'Kilitli poşette; kahvaltıda, sporda, okulda.')],
    c_eye='Ürün grupları', c_l1='Meyve, sebze', c_l2='ve meyve tozu.',
    c_lead='Atıştırmalık çıtır meyvelerden smoothie ve tatlılara katılan meyve tozlarına kadar.',
    cats=[('Çıtır meyveler', 'Çilek, ahududu, yaban mersini, böğürtlen, karadut, incir, elma, muz ve lime.'),
          ('Çıtır sebzeler', 'Çorbaya, pilava ve salataya mısır ve bezelye.'),
          ('Meyve tozları', 'Çilek, ahududu, böğürtlen, karadut, incir, muz, şeftali, lime ve limon tozu.'),
          ('Kilitli poşetler', 'Açtıktan sonra tekrar kapatılan, yanınızda taşıyabileceğiniz paketler.')],
    picks=['cilek', 'ahududu', 'yaban-mersini', 'cilek-tozu'], picks_h='Freshbak poşetleri',
)
CONTACT_LEAD = 'Sipariş, toptan, ihracat ve diğer talepleriniz için bizi arayabilir, e-posta gönderebilir ya da formu doldurabilirsiniz.'
