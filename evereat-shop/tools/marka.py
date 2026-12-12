"""
MARKA DOSYASI — Ever Eat (evereat.com). Şablon: ../sablon (Freshbak tasarımı).

Kaynaklar (hepsi evereat.com, ikas mağaza verisi): ürün adları, gramajlar, fiyatlar, karışım içerikleri,
500 ₺ ücretsiz kargo, ilk alışverişe %10, SSS beyanları (vegan, glutensiz; şeker, tatlandırıcı, koruyucu,
renklendirici ilavesiz), bütün çilek besin tablosu (100 g, paket etiketi), iletişim bilgileri.
Ürün açıklamaları evereat.com'da boş; buradaki açıklamalar yalnızca bu beyanlardan kurulur.
Görseller: tools/prep.py, evereat.com ürün görsellerinden paketi meyvelerden ayırır (tools/.cache/src/img).
Sahne: müşterinin gönderdiği orman görseli (asılı beş ceviz platform).
"""

# ------------------------------------------------------------------ kimlik
BRAND = 'Ever Eat'
SITE = 'Ever Eat'
WORD = 'ever eat'
CART_KEY = 'evereat-cart-v1'
THEME_COLOR = '#3d1420'
FREE_SHIP = 500
FREE_SHIP_NOTE = 'evereat.com’daki kargo koşulu'
SOURCE_NOTE = 'Tasarım önizlemesi: ürünler ve fiyatlar evereat.com’dan alınmıştır.'
ORIGIN = None          # üretim yeri bilgisi yok; gösterilmez

CONTACT = {
    'tel': '+90 505 112 59 03', 'tel_href': 'tel:+905051125903',
    'mail': 'info@evereat.com', 'mail_href': 'mailto:info@evereat.com',
    'web': 'evereat.com', 'web_href': 'https://evereat.com/',
    'ig': '@evereat_tr', 'ig_href': 'https://www.instagram.com/evereat_tr/',
    'addr': 'Zübeyde Hanım Mah. Seçim Sok. No: 2, Altındağ / Ankara',
    'maker': 'Ever Eat',
    'map_q': 'Zübeyde Hanım Mahallesi Seçim Sokak No 2 Altındağ Ankara',
}
SOCIAL = [('ig_href', 'insta', 'Instagram')]

# ------------------------------------------------------------------ görseller (tools/.cache/src)
LOGO = 'logo.png'
LOGO_CROP_H = None
STAGE_EXT = 'mirror'   # geniş ekranda sahnenin dışı: 'edge' (kenar uzatma), 'mirror' (ayna, doğal sahneler), 'wall' (düz duvar)
HERO_PHOTO = 'forest.webp'
LOGO_W, LOGO_H = 120, 78
LOGO_FULL_W, LOGO_FULL_H = 150, 97
IMG_PATTERN = 'img/{id}'
PRODUCT_URL = ''

# ------------------------------------------------------------------ renk: Freshbak yeşili → Ever Eat şarap kırmızısı, açık zeminler krem
RECOLOR = dict(hue=350, sat=1.0, light_hue=30, light_sat=0.9)
OVERRIDES = {}
EXTRA_CSS = '''
.hero--fb .hero__title { color: #fff; text-shadow: 0 4px 30px rgba(20, 30, 10, .55); }
.hero--fb .hero__title em { color: #ffe7b0; text-shadow: 0 4px 30px rgba(20, 30, 10, .55); }
.hero__lbl b, .hero__lbl span { text-shadow: 0 2px 10px rgba(0, 0, 0, .5); }
'''

# ------------------------------------------------------------------ ürünler
def dark(h, k=.62):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % tuple(round(v * (1 - k)) for v in (r, g, b))


def light(h, k=.12):
    r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % tuple(round(v + (255 - v) * k) for v in (r, g, b))


# bütün çilek, 100 g (Evereat paket etiketi); tuz değeri etikette okunamadığı için yok
NUT_CILEK = dict(kcal=357, kj=1494, yag=0.79, doymus=0, karb=82.1, seker=53.6, lif=21.4, protein=7.14)
USE = ['Atıştırmalık olarak, paketinden tüketilir.', 'Kahvaltıda yoğurt, granola ve kasenin üstüne eklenir.',
       'Tatlı, dondurma ve smoothie süslemelerinde kullanılır.']
CLAIMS = '%100 meyve; şeker, tatlandırıcı, koruyucu ya da renklendirici eklenmez. Vegan ve glutensiz.'


def item(id_, name, g, p, tile, series, mix='', word=None, tg=(), nut=None):
    daily = series == 'daily'
    pack = 'poşet' if daily else 'teneke'
    word = word or name.lower()
    t = f'{name} {g} g' if not mix else f'{name} {g} g'
    d1 = (f'Dondurularak kurutulmuş {word}: {mix}. ' if mix else f'Dondurularak kurutulmuş {word}. ') + CLAIMS
    d2 = ('Daily serisi: her güne, poşette.' if daily else 'Premium serisi: baskılı metal tenekede.')
    return dict(id=id_, t=t, short=name, sub=f'{g} g · {"Daily poşet" if daily else "Premium teneke"}', col=series, p=p, av=True,
                k='pouch' if daily else 'jar', imgs=[f'img/{id_}.png', f'img/{id_}-orig.png'], gal=[1], back=None,
                tile=tile, c=light(tile), dk=dark(tile), net=f'{g} g', nut=nut, tg=list(tg),
                facts=[(f'{g} g', 'net ağırlık'), ('Vegan', 'glutensiz'), ('0', 'şeker ilavesi')],
                d=[d1, d2], use=USE, pack=pack)


ITEMS = [
    item('d-cilek-dilim', 'Dilim çilek', 15, 95, '#e8475a', 'daily', word='dilim çilek'),
    item('d-kavun', 'Dilim kavun', 15, 105, '#f3a65e', 'daily', word='dilim kavun'),
    item('d-cilek', 'Bütün çilek', 15, 105, '#d9344a', 'daily', word='bütün çilek', nut=NUT_CILEK, tg=['cok-satan']),
    item('d-elma', 'Dilim elma', 20, 120, '#8bbf4e', 'daily', word='dilim yeşil elma'),
    item('d-hurma', 'Dilim cennet hurması', 30, 125, '#ee7f32', 'daily', word='dilim cennet hurması'),
    item('d-ananas', 'Dilim ananas', 20, 135, '#efbf2c', 'daily', word='dilim ananas'),
    item('d-frambuaz', 'Bütün frambuaz', 20, 165, '#d23468', 'daily', word='bütün frambuaz'),
    item('d-dut', 'Bütün dut', 25, 170, '#cdb882', 'daily', word='bütün dut'),
    item('p-cilek', 'Bütün çilek', 20, 215, '#e2384b', 'premium', word='bütün çilek', nut=NUT_CILEK, tg=['cok-satan']),
    item('p-hurma', 'Dilim cennet hurması', 40, 215, '#ea7431', 'premium', word='dilim cennet hurması'),
    item('p-kavun', 'Dilim kavun', 20, 245, '#efa452', 'premium', word='dilim kavun'),
    item('p-ananas', 'Dilim ananas', 35, 270, '#d9b332', 'premium', word='dilim ananas'),
    item('p-exotic', 'Exotic Mix', 21, 270, '#f0953a', 'premium', mix='kavun, ananas, mango', word='meyve karışımı', tg=['yeni']),
    item('p-berry', 'Ever Berry Mix', 30, 270, '#5b3f86', 'premium', mix='yaban mersini, çilek, ahududu, böğürtlen', word='meyve karışımı', tg=['yeni']),
    item('p-anatolian', 'Anatolian Mix', 36, 270, '#9a6b3c', 'premium', mix='incir, dut, hurma', word='meyve karışımı', tg=['yeni']),
    item('p-frambuaz', 'Bütün frambuaz', 25, 305, '#cc2f57', 'premium', word='bütün frambuaz'),
    item('p-mersin', 'Yaban mersini', 30, 315, '#5560a8', 'premium', word='yaban mersini', tg=['cok-satan']),
    item('p-dut', 'Bütün dut', 40, 380, '#6f7fb6', 'premium', word='bütün dut'),
]
COLLECTIONS = {
    'daily': ('Daily poşetler', 'Daily poşet', 'Her güne, poşette: çilek, kavun, elma, hurma, ananas, frambuaz ve dut.'),
    'premium': ('Premium tenekeler', 'Premium teneke', 'Baskılı metal tenekede tek meyveler ve üç karışım.'),
}
COL_ORDER = ['daily', 'premium']
SERGI_GROUPS = [('tum', 'Tümü'), ('daily', 'Daily'), ('premium', 'Premium')]

# ------------------------------------------------------------------ menü ve arama
NAV = [('magaza.html', 'ürünler'), ('magaza.html?c=daily', 'daily'), ('magaza.html?c=premium', 'premium'),
       ('hakkimizda.html', 'hikayemiz'), ('iletisim.html', 'bize ulaşın')]
SEARCH_PH = 'Çilek, ananas, karışım…'
SEARCH_POP = [('Çilek', 'q=%C3%A7ilek'), ('Yaban mersini', 'q=yaban%20mersini'), ('Karışımlar', 'q=mix'), ('Premium', 'c=premium'), ('Daily', 'c=daily')]
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('KVKK aydınlatma metni', '#'), ('İade ve değişim', '#')]

FOOTER_BLURB = 'Dondurularak kurutulmuş meyve. %100 meyve, şeker ilavesiz, katkı maddesi içermez.'
LOGO_ALT = 'Ever Eat'
LOGO_FULL_ALT = 'Ever Eat'
NEWS_H = ('Ever Eat bültenine katılın,', 'yeni ürünlerden ilk siz haberdar olun.')
PACK = 'paket'

# ------------------------------------------------------------------ anasayfa: orman sahnesi
# Asılı ceviz platformların üst yüzeyinin orta x'i ve y'si görselden ölçüldü (1672×941).
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 350
PODIUM = [('d-elma', 154, 606, 222), ('p-mersin', 462, 630, 226), ('p-cilek', 833, 604, 296),
          ('p-hurma', 1209, 630, 226), ('d-ananas', 1524, 606, 222)]
PODIUM_LBL = [(154, 722), (462, 748), (833, 734), (1209, 748), (1524, 722)]
PODIUM_C = 2
PODIUM_RIM = '#ffe7b0'
HERO_TITLE_TOP = 150
HERO_BAR_TOP = 884
HERO_BG = '#25351a'

HOME_TITLE = 'Ever Eat | Dondurularak kurutulmuş çıtır meyve'
HOME_DESC = 'Ever Eat: dondurularak kurutulmuş %100 meyve. Şeker ilavesiz, katkısız, vegan ve glutensiz çilek, kavun, ananas, yaban mersini ve karışımlar.'
HERO = dict(
    l1='Doğanın en', l2='çıtır hali.',
    sr='Ever Eat: dondurularak kurutulmuş %100 meyve; şeker ilavesiz, katkısız. Daily poşetler ve Premium tenekeler.',
    hint='%100 meyve · şeker ilavesiz · katkısız',
    tip_c='Fareyle çevir · tıkla, incele', tip='Fareyle çevir · tıkla, seç', tip_t='Kaydır, lezzetini değiştir',
)
CHAPTERS = [('anasayfa', 'Meyveni seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Paketi çevir', 'light'),
            ('freeze-dry', 'Freeze dry', 'light'), ('her-an', 'Her an', 'light'), ('urunler', 'Tüm ürünler', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['p-cilek', 'p-mersin', 'p-berry', 'p-exotic', 'p-anatolian', 'p-frambuaz', 'd-cilek-dilim', 'd-elma', 'd-kavun', 'd-ananas', 'd-dut']
TURN = dict(
    eye='Paketi çevirin', l1='İçinde ne varsa,', l2='o kadar.',
    lead='Paketi sürükleyip çevirin. İçinde yalnızca dondurularak kurutulmuş meyve var: şeker, tatlandırıcı, koruyucu ya da renklendirici eklenmez.',
    ticks=[('%100 meyve', 'Meyvenin kendisi, başka bir şey değil.'),
           ('Vegan ve glutensiz', 'evereat.com sıkça sorulan sorulardaki beyan.'),
           ('İki seri', 'Daily poşetler her güne, Premium tenekeler özel anlara.')],
)
FD = dict(
    eye='Freeze dry nedir?', l1='Isıtmadan,', l2='dondurarak.',
    lead='Meyve önce kesildiği haliyle dondurulur. Düşük basınçta içindeki buz, erimeden buhara döner; şekli yerinde kalır. Geriye çıtır meyve kalır.',
    cta='Hikayemizi okuyun',
    steps=[('snow', 'Donar', 'Meyve kesildiği haliyle dondurulur.'),
           ('drop', 'Buz buhar olur', 'Düşük basınçta buz, erimeden buhara döner.'),
           ('leaf', 'Çıtır kalır', 'Şekli yerinde, içinde yalnızca meyve.')],
    chips=[('0', 'şeker ilavesi'), ('0', 'koruyucu')],
    big=dict(to=357, pre='', lbl='kcal', sub='(100 g bütün çilek)'),
)
ANY = dict(eye='Hayatın her anında', l1='Her an yanınızda,', l2='erime derdi yok.')
MOMENTS = [('sun', 'Kahvaltıda'), ('dumbbell', 'Sporda'), ('school', 'Okulda'), ('case', 'İşte'), ('car', 'Yolda'), ('leaf', 'Sofrada')]
USES = [('p-mersin', 'Kahvaltıda', '30 g', 'Kasenin üstüne yaban mersini.'),
        ('d-elma', 'Sporda', '20 g', 'Çantada dilim elma poşeti.'),
        ('p-berry', 'Kasede', '30 g', 'Dört meyveli Ever Berry Mix.'),
        ('p-kavun', 'Sofrada', '20 g', 'Akşam sofrasına dilim kavun.')]
SETS = dict(eye='Tüm ürünler', l1='Daily ve Premium,', l2='{n} çıtır lezzet.')
END = dict(eye='Aramıza katılın', l1='Yeni ürünlerden', l2='ilk siz haberdar olun.', wa='Sipariş, toptan ve iş birlikleri için')

# ------------------------------------------------------------------ ürün sayfası
PDP = dict(
    head='İçinde ne varsa, <em>o kadar.</em>',
    nut_tick='Besin değerleri paket etiketinde',
    nut_src='Kaynak: Evereat paket etiketindeki besin değeri tablosu (100 g). Güncel değerler için lütfen ambalajı esas alın.',
    ship='Siparişler 2 iş günü içinde kargoya verilir.',
)
SHOP_TITLE = 'Mağaza | Ever Eat'
SHOP_DESC = 'Ever Eat ürünleri: dondurularak kurutulmuş meyve; Daily poşetler ve Premium tenekeler.'

# ------------------------------------------------------------------ hikayemiz
ABOUT = dict(
    title='Hikayemiz | Ever Eat',
    desc='Ever Eat: dondurularak kurutulmuş %100 meyve. Şeker, tatlandırıcı, koruyucu ve renklendirici eklenmez.',
    eye='%100 meyve',
    lead='Meyveyi ısıtmadan, dondurarak kurutuyoruz. Geriye rengi, şekli ve aroması yerinde, çıtır bir atıştırmalık kalıyor.',
    jars=['p-mersin', 'p-cilek', 'd-elma'],
    s_eye='Farkımız', s_l1='Dalından,', s_l2='paketinize.',
    prose=['Ever Eat ürünlerinin içinde yalnızca meyve var: şeker, tatlandırıcı, koruyucu ya da renklendirici eklenmez. Ürünler vegan ve glutensizdir.',
           'İki seri var: her güne <b>Daily</b> poşetler, özel anlar için baskılı metal <b>Premium</b> tenekeler. Premium seride üç karışım da bulunur: Exotic, Ever Berry ve Anatolian Mix.',
           'Siparişler 2 iş günü içinde kargoya verilir; 500 ₺ ve üzeri siparişlerde kargo ücretsizdir.'],
    steps=[('leaf', 'Seçilir', 'Meyve kesildiği haliyle hazırlanır.'),
           ('snow', 'Donar', 'Dondurularak kurutmaya alınır.'),
           ('drop', 'Buz buhar olur', 'Düşük basınçta, erimeden.'),
           ('sun', 'Yanınızda', 'Kahvaltıda, sporda, sofrada.')],
    c_eye='Seriler', c_l1='Daily ve', c_l2='Premium.',
    c_lead='Tek meyveden karışımlara: 15 g poşetlerden 40 g tenekelere.',
    cats=[('Daily poşetler', 'Dilim çilek, bütün çilek, kavun, elma, cennet hurması, ananas, frambuaz ve dut.'),
          ('Premium tenekeler', 'Bütün çilek, yaban mersini, frambuaz, dut, kavun, ananas ve cennet hurması.'),
          ('Karışımlar', 'Exotic Mix, Ever Berry Mix ve Anatolian Mix.'),
          ('Beyanlar', 'Vegan, glutensiz; şeker ve katkı ilavesiz.')],
    picks=['p-cilek', 'p-mersin', 'p-berry', 'd-cilek'], picks_h='Ever Eat favorileri',
)
CONTACT_LEAD = 'Sipariş, toptan ve iş birliği talepleriniz için bizi arayabilir, e-posta gönderebilir ya da formu doldurabilirsiniz.'
