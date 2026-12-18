"""
MARKA DOSYASI — Mixmey (İlbak Holding; genel merkez Beşiktaş/İstanbul, fabrika Ereğli/Konya). Şablon: ../sablon (Freshbak tasarımı).

Kaynaklar (Aralık 2026): mixmey.com ürün sayfaları (adlar, gramajlar, satış birimi ve fiyatlar, içindekiler, alerjen
uyarıları, 100 g besin değeri tabloları), Hakkımızda ve İletişim sayfaları. Ücretsiz kargo eşiği sitenin üst bandında
yazdığı gibi 500 TL. Meyve barlar sitede 24'lü paketle (957,60 TL), Jelimey tek paket (60 TL) satılıyor; burada da öyle.
Sitedeki "%35 indirim" kampanyası fiyatlara yansıtılmadı.
Görseller: tools/prep.py (sitedeki şeffaf zeminli paket görselleri).
Anasayfa sahnesi: şablonun kütük kaideli orman sahnesi (Freshbak).
"""

# ------------------------------------------------------------------ kimlik
BRAND = 'Mixmey'
SITE = 'Mixmey'
WORD = 'mixmey'
CART_KEY = 'mixmey-cart-v1'
THEME_COLOR = '#123516'
FREE_SHIP = 500
FREE_SHIP_NOTE = '500 TL ve üzeri alışverişlerde kargo ücretsiz'
SOURCE_NOTE = 'Tasarım önizlemesi: ürünler, fiyatlar ve besin değerleri mixmey.com’dan alınmıştır.'
ORIGIN = ('Ereğli’de üretilir', 'Konya')

CONTACT = {
    'tel': '+90 212 800 52 52', 'tel_href': 'tel:+902128005252',
    'mail': 'info@mixmey.com', 'mail_href': 'mailto:info@mixmey.com',
    'web': 'mixmey.com', 'web_href': 'https://mixmey.com/',
    'ig': '@mixmeymeyvebar', 'ig_href': 'https://www.instagram.com/mixmeymeyvebar/',
    'yt_href': 'https://www.youtube.com/@mixmeytr',
    'addr': 'Balmumcu Mah. Barbaros Bulvarı Morbasan Sk. Koza İş Mrkz. C Blok No:14 K:12, Beşiktaş / İstanbul',
    'maker': 'Fabrika: Organize Sanayi Bölgesi 1. Cadde No:12, Ereğli / Konya',
    'map_q': 'Koza İş Merkezi Balmumcu Beşiktaş İstanbul',
}
SOCIAL = [('ig_href', 'insta', 'Instagram'), ('yt_href', 'yt', 'YouTube')]

# ------------------------------------------------------------------ görseller (tools/.cache/src)
LOGO = 'logo.png'
LOGO_CROP_H = None
STAGE_EXT = 'edge'
HERO_PHOTO = 'hero-photo.png'        # şablonun kütük kaideli orman sahnesi
LOGO_W, LOGO_H = 132, 44
LOGO_FULL_W, LOGO_FULL_H = 180, 60
IMG_PATTERN = 'img/{id}--{k}'
PRODUCT_URL = 'https://mixmey.com/{slug}'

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
SHARED = 'Şekeri meyvelerden gelir; tatlandırıcı, renklendirici, koruyucu ve gluten içermez. Vegandır.'
TRACE = 'Alerjen uyarısı: iz miktarda fındık, antep fıstığı, yer fıstığı, badem, ceviz ve kaju içerebilir.'
USE_BAR = ['Sporda, evde, iş yerinde, okulda: çantada tek bar.', 'Beslenme çantasına, şekerli atıştırmalık yerine.',
           'Spordan önce ya da sonra.', 'Yolculukta, uzun toplantılarda.']
USE_JEL = ['Film gecesinde, paylaşmalık.', 'Beslenme çantasına: jelatinsiz, vegan ayıcıklar.', 'Yolda, çantada.']


def bar(id_, slug, fruit, word, col, tile, inside, nut, kcal20, trace=False, tg=()):
    ITEMS.append(dict(
        id=id_, slug=slug, t=f'{fruit} + Elma Meyve Bar 20 g (24’lü paket)', short=f'{fruit} + Elma', sub=f'24 × 20 g · {word}',
        col=col, p=957.6, av=True, back=None, gal=[], tile=tile, c=light(tile), dk=dark(tile), net='24 × 20 g', nut=nut,
        tg=list(tg), facts=[('24 × 20 g', '24’lü paket'), (f'{kcal20} kcal', '1 bar (20 g)'), ('0', 'şeker ilavesi')],
        d=[f'İçindekiler: {inside}', SHARED + (' ' + TRACE if trace else '')], use=USE_BAR))


def jel(id_, slug, name, tile, desc, inside, allergen, nut, kcal, tg=()):
    ITEMS.append(dict(
        id=id_, slug=slug, t=f'{name} Jelimey 35 g', short=f'{name} Jelimey', sub='35 g · jelatinsiz ayıcık', col='jelimey',
        p=60.0, av=True, back=None, gal=[], tile=tile, c=light(tile), dk=dark(tile), net='35 g', nut=nut, tg=list(tg),
        facts=[('35 g', 'tek paket'), (f'{kcal} kcal', '1 paket'), ('Jelatinsiz', 'vegan')],
        d=[desc, f'İçindekiler: {inside}', allergen], use=USE_JEL))


bar('bar-cilek', 'elma-cilek', 'Çilek', 'klasik meyve bar', 'klasik', '#ee5d93',
    'Elma (%92,5), çilek (%5), kıvam artırıcı (pektin), limon püresi, doğal aroma verici (çilek).',
    N(328, 1392, 0, 0, 81, 56, 2.1, 1.3, 0.04), 66, tg=['cok-satan'])
bar('bar-yaban-mersini', 'elma-yaban-mersini', 'Yaban Mersini', 'klasik meyve bar', 'klasik', '#e8505b',
    'Elma (%92,5), yaban mersini (%5), limon püresi, kıvam artırıcı (pektin), doğal aroma verici (yaban mersini).',
    N(332, 1394, 0, 0, 81, 65, 3.3, 1.5, 0.05), 66)
bar('bar-ahududu', 'elma-ahududu', 'Ahududu', 'klasik meyve bar', 'klasik', '#f2a77e',
    'Elma (%92,5), ahududu (%5), limon püresi, kıvam artırıcı (pektin), doğal aroma verici (ahududu).',
    N(328, 1396, 1.4, 1.2, 80, 66, 4.5, 0.9, 0.09), 66)
bar('bar-bogurtlen', 'elma-bogurtlen', 'Böğürtlen', 'klasik meyve bar', 'klasik', '#7cc243',
    'Elma (%92,5), böğürtlen (%5), kıvam artırıcı (pektin), limon püresi, doğal aroma verici (böğürtlen).',
    N(353, 1500, 0, 0, 88, 47, 3.8, 1.4, 0.03), 71)
bar('bar-erik', 'elma-erik', 'Erik', 'klasik meyve bar', 'klasik', '#e9d630',
    'Elma (%94), erik (%5), limon püresi, kıvam artırıcı (pektin).',
    N(321, 1366, 0, 0, 79, 38, 2, 1.2, 0.03), 64, trace=True)
bar('bar-visne', 'elma-visne', 'Vişne', 'klasik meyve bar', 'klasik', '#7fd0ef',
    'Elma (%94), vişne (%5), limon püresi, kıvam arttırıcı (pektin).',
    N(352, 1495, 0, 0, 87, 36, 2.8, 1, 0.05), 70, trace=True)
bar('bar-seftali', 'elma-seftali', 'Şeftali', 'klasik meyve bar', 'klasik', '#a585d6',
    'Elma (%94), şeftali (%5), limon püresi, kıvam arttırıcı (pektin).',
    N(350, 1487, 0, 0, 87, 52, 4, 0.9, 0.04), 70, trace=True)
bar('bar-ananas', 'ananas-elma', 'Ananas', 'tropik meyve bar', 'tropik', '#2fc0a8',
    'Elma (%92,5), ananas (%5), kıvam artırıcı (pektin), limon püresi, doğal aroma verici (ananas).',
    N(336, 1411, 0, 0, 82, 58, 3.2, 1.2, 0.02), 67)
bar('bar-incir', 'incir-elma', 'İncir', 'tropik meyve bar', 'tropik', '#f2823a',
    'Elma (%88,5), incir (%9), kıvam artırıcı (pektin), limon püresi, doğal aroma verici (incir).',
    N(341, 1427, 0.6, 0.3, 82, 63, 1.2, 1.6, 0.11), 68)
bar('bar-muz', 'muz-elma', 'Muz', 'tropik meyve bar', 'tropik', '#ef62a8',
    'Elma (%92,5), muz (%5), kıvam artırıcı (pektin), limon püresi, doğal aroma verici (muz).',
    N(347, 1451, 0.7, 0.3, 84, 60, 4.6, 0.9, 0.12), 69)
bar('bar-mango', 'mango-elma', 'Mango', 'tropik meyve bar', 'tropik', '#49b8ea',
    'Elma (%92,5), mango (%5), kıvam artırıcı (pektin), limon püresi, doğal aroma verici (mango).',
    N(348, 1454, 0.6, 0.3, 84, 71, 4.2, 0.9, 0.12), 69, tg=['cok-satan'])

jel('jelimey-klasik', 'klasik-jelimey', 'Klasik', '#2aa8e0',
    'Jelatinsiz, glutensiz, tatlandırıcısız ve vegan ayıcıklar: böğürtlen, çilek, yeşil elma ve portakal.',
    'Elma suyu konsantresi (%94,2), kıvam artırıcı (pektin), asitlik düzenleyici (sitrik asit), renklendiriciler (paprika, klorofil), doğal aroma vericiler (böğürtlen, çilek, yeşil elma, portakal), çeşidine göre bitki konsantreleri (siyah havuç, kırmızı pancar).',
    'Alerjen uyarısı: iz miktarda badem, yer fıstığı, fındık, antep fıstığı, ceviz ve kaju içerebilir.',
    N(333, 1413, 0, 0, 83, 73, '<0,5', 0, 0.7), 116, tg=['cok-satan'])
jel('jelimey-eksi', 'eksi-jelimey', 'Ekşi', '#a7cf2e',
    'Ekşi kaplamalı, jelatinsiz, glutensiz ve vegan ayıcıklar: böğürtlen, çilek, yeşil elma ve portakal.',
    'Elma suyu konsantresi (%90), kıvam artırıcı (pektin), çeşidine göre meyve püresi / konsantresi (%2) (çilek konsantresi, böğürtlen püresi, elma konsantresi, portakal konsantresi), tatlandırıcı (eritritol), asitlik düzenleyici (sitrik asit), çeşidine göre bitki konsantreleri (siyah havuç suyu konsantresi, kırmızı pancar suyu konsantresi), doğal aroma vericiler (çilek, böğürtlen, yeşil elma, portakal), doğal renklendiriciler (klorofil, paprika).',
    'Tatlandırıcı içerir.', N(350, 1470, 0, 0, 86, 73, 2, 0, 0.33), 123, tg=['yeni'])
jel('jelimey-tropik', 'tropik-jelimey', 'Tropik', '#f2c21b',
    'Jelatinsiz, glutensiz, tatlandırıcısız ve vegan ayıcıklar: mango, muz, ananas ve satsuma.',
    'Elma suyu konsantresi (%94,2), kıvam artırıcı (pektin), asitlik düzenleyici (sitrik asit), renklendiriciler (paprika, kurkumin, klorofil), doğal aroma vericiler (mango, muz, ananas, satsuma).',
    'Alerjen uyarısı: iz miktarda badem, yer fıstığı, fındık, antep fıstığı, ceviz ve kaju içerebilir.',
    N(336, 1490, 0, 0, 84, 65, '<0,5', 0, 0.55), 118)

COLLECTIONS = {
    'klasik': ('Klasik meyve barlar', 'Klasik', 'Elmayla bir meyvenin buluştuğu 20 g’lık barlar, 24’lü paket.'),
    'tropik': ('Tropik meyve barlar', 'Tropik', 'Elma ve tropik meyveler: ananas, incir, muz, mango.'),
    'jelimey': ('Jelimey', 'Jelimey', 'Jelatinsiz, glutensiz, vegan meyve ayıcıkları, 35 g.'),
}
COL_ORDER = ['klasik', 'tropik', 'jelimey']
SERGI_GROUPS = [('tum', 'Tümü'), ('klasik', 'Klasik'), ('tropik', 'Tropik'), ('jelimey', 'Jelimey')]

# ------------------------------------------------------------------ menü ve arama
NAV = [('magaza.html', 'ürünler'), ('magaza.html?c=klasik', 'meyve barlar'), ('magaza.html?c=jelimey', 'jelimey'),
       ('hakkimizda.html', 'hakkımızda'), ('iletisim.html', 'iletişim')]
SEARCH_PH = 'Çilek, mango, jelimey…'
SEARCH_POP = [('Meyve bar', 'c=klasik'), ('Tropik', 'c=tropik'), ('Jelimey', 'c=jelimey'), ('Çilek', 'q=%C3%A7ilek'), ('Mango', 'q=mango')]
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('KVKK aydınlatma metni', '#'), ('İptal ve iade şartları', '#')]

FOOTER_BLURB = 'Meyvenin “bar” hali. Elmayla bir meyveyi buluşturan, şekeri meyveden gelen vegan meyve barlar ve jelatinsiz Jelimey ayıcıkları.'
LOGO_ALT = 'Mixmey'
LOGO_FULL_ALT = 'Mixmey'
NEWS_H = ('Mixmey bültenine katılın,', 'yeni lezzetlerden ve kampanyalardan ilk siz haberdar olun.')
PACK = 'paket'

# ------------------------------------------------------------------ anasayfa (şablonun orman sahnesi, ölçüler aynı)
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 470
PODIUM = [('bar-muz', 148, 716, 292), ('bar-yaban-mersini', 452, 727, 336), ('bar-cilek', 830, 742, 392),
          ('bar-ananas', 1217, 727, 336), ('bar-mango', 1523, 714, 292)]
PODIUM_LBL = [(148, 806), (452, 822), (830, 860), (1217, 822), (1523, 806)]
PODIUM_C = 2
PODIUM_RIM = '#fff3c4'
HERO_TITLE_TOP = 150
HERO_BAR_TOP = 884
HERO_BG = '#1d4a1e'

HOME_TITLE = 'Mixmey | Meyvenin “bar” hali: vegan meyve barlar ve Jelimey'
HOME_DESC = 'Mixmey: elmayla bir meyveyi buluşturan, şeker ilavesiz, vegan ve glutensiz meyve barlar; jelatinsiz Jelimey ayıcıkları.'
HERO = dict(
    l1='Meyvenin', l2='“bar” hali.',
    sr='Mixmey: şekeri meyveden gelen vegan meyve barlar ve jelatinsiz Jelimey.',
    hint='Şekeri meyveden · koruyucusuz · glutensiz · vegan',
    tip_c='Fareyle çevir · tıkla, incele', tip='Fareyle çevir · tıkla, seç', tip_t='Kaydır, meyveni değiştir',
)
CHAPTERS = [('anasayfa', 'Meyveni seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'İçinde ne var?', 'light'),
            ('freeze-dry', 'Nasıl yapılır?', 'light'), ('her-an', 'Her an', 'light'), ('urunler', 'Tüm ürünler', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['bar-cilek', 'bar-yaban-mersini', 'bar-mango', 'bar-ananas', 'bar-muz', 'bar-seftali', 'jelimey-klasik', 'jelimey-eksi', 'jelimey-tropik']
TURN = dict(
    eye='İçinde ne var?', l1='Elma, bir meyve,', l2='hepsi bu.',
    lead='Her barın %90’ından fazlası elma; yanında çilek, yaban mersini, mango ya da sevdiğiniz başka bir meyve. Kıvamı elma kabuğu lifinden (pektin), ferahlığı limon püresinden gelir.',
    ticks=[('Şekeri meyveden', 'İlave şeker ve tatlandırıcı yok.'),
           ('Koruyucusuz, renklendiricisiz', 'Rengi ve tadı meyvenin kendisinden.'),
           ('Glutensiz ve vegan', 'Hayvansal ürün içermez.')],
)
FD = dict(
    eye='Meyve bar nasıl yapılır?', l1='Elma ile meyve,', l2='bar oluyor.',
    lead='Gıda, ziraat ve endüstri mühendislerinin uzun AR-GE çalışmasının ürünü: elma ile farklı bir meyve harmanlanır, kıvamı elma kabuğu lifiyle verilir ve 20 g’lık barlar hâlinde paketlenir. Üretim Konya Ereğli’deki fabrikada.',
    cta='Hakkımızda',
    steps=[('leaf', 'Harmanlanır', 'Elma ve bir meyve: çilek, vişne, mango…'),
           ('drop', 'Kıvam verilir', 'Elma kabuğu lifi (pektin) ve limon püresiyle.'),
           ('sun', 'Paketlenir', '20 g’lık barlar, 24’lü kutular.')],
    chips=[('0', 'ilave şeker'), ('0', 'koruyucu')],
    big=dict(to=92.5, pre='%', lbl='elma', sub='(Çilek + Elma Meyve Bar)'),
)
ANY = dict(eye='Her an yanında', l1='Sporda, okulda,', l2='iş yerinde.')
MOMENTS = [('dumbbell', 'Sporda'), ('school', 'Okulda'), ('case', 'İşte'), ('car', 'Yolda'), ('sun', 'Kahvaltıda'), ('leaf', 'Tatlı yerine')]
USES = [('bar-cilek', 'Okulda', '20 g', 'Beslenme çantasına tek bar.'),
        ('bar-mango', 'Sporda', '20 g', 'Antrenman öncesi meyveli enerji.'),
        ('jelimey-klasik', 'Film gecesinde', '35 g', 'Jelatinsiz, vegan ayıcıklar.'),
        ('bar-ananas', 'Yolda', '20 g', 'Çantada taşınan tropik lezzet.')]
SETS = dict(eye='Tüm ürünler', l1='Meyve barlar ve Jelimey:', l2='{n} Mixmey lezzeti.')
END = dict(eye='Aramıza katılın', l1='Yeni lezzetlerden', l2='ilk siz haberdar olun.', wa='Sipariş, bayilik ve ihracat için')

# ------------------------------------------------------------------ ürün sayfası
PDP = dict(
    head='Meyvenin <em>“bar” hali.</em>',
    nut_tick='Besin değerleri mixmey.com’da',
    nut_line=lambda n: f'100 gramında {fmt(n["kcal"])} kcal, {fmt(n["yag"])} g yağ, {fmt(n["lif"])} g lif.',
    nut_src='Kaynak: mixmey.com ürün sayfasındaki besin değeri tablosu (100 g). Güncel değerler için lütfen ambalajı esas alın.',
    ship='500 TL ve üzeri alışverişlerde kargo ücretsiz.',
)
SHOP_TITLE = 'Mağaza | Mixmey'
SHOP_DESC = 'Mixmey ürünleri: klasik ve tropik meyve barlar, Jelimey ayıcıkları.'

# ------------------------------------------------------------------ hakkımızda
ABOUT = dict(
    title='Hakkımızda | Mixmey',
    desc='Mixmey: elmayı farklı meyvelerle buluşturan yerli meyve bar markası, İlbak Holding çatısı altında.',
    eye='Elma bizce bir ödüldür',
    lead='Adem ile Havva’dan masallara, atasözlerinden bilim tarihine… Elmanın mucizesini farklı meyvelerle buluşturup size sunuyoruz.',
    jars=['bar-yaban-mersini', 'bar-cilek', 'bar-mango'],
    s_eye='Farkımız', s_l1='Meyveden üretilir,', s_l2='meyve kadar sade.',
    prose=['Tecrübeli gıda mühendisleri, ziraat mühendisleri ve endüstri mühendislerinin uzun ve detaylı AR-GE çalışmalarından sonra; ilave şeker, koruyucu, tatlandırıcı ve renklendirici içermeyen Mixmey, elma ile farklı bir meyvenin harmanlanmasıyla oluşturuldu.',
           'Tamamen yerli sermaye ile başlayan ve büyüyen şirketimiz, bugün Mixmey markası ile <b>İlbak Holding</b> çatısı altında hızla büyümeye devam ediyor.',
           'Güven, doğruluk ve şeffaflık başta müşterilerimiz ve çalışanlarımız olmak üzere tüm paydaşlarımıza karşı vazgeçilmez değerlerimiz. Sosyal sorumluluk projeleriyle toplumsal fayda yaratmaya çalışıyoruz.'],
    steps=[('leaf', 'Seçilir', 'Elma ve eşlik edecek meyve.'),
           ('drop', 'Harmanlanır', 'İlave şeker, koruyucu, renklendirici olmadan.'),
           ('sun', 'Üretilir', 'Konya Ereğli’deki fabrikamızda.'),
           ('truck', 'Yola çıkar', 'Türkiye’ye ve dünyaya.')],
    c_eye='Ürünler', c_l1='Meyve barlar', c_l2='ve Jelimey.',
    c_lead='Klasik ve tropik meyve barlardan jelatinsiz ayıcıklara.',
    cats=[('Klasik meyve barlar', 'Elma ile yaban mersini, ahududu, böğürtlen, çilek, erik, vişne, şeftali.'),
          ('Tropik meyve barlar', 'Elma ile ananas, incir, muz, mango.'),
          ('Jelimey', 'Jelatinsiz, glutensiz, vegan ayıcıklar: klasik, ekşi, tropik.'),
          ('Paketler', 'Karma paketler, XL koliler ve kendi paketini oluştur seçenekleri.')],
    picks=['bar-cilek', 'bar-mango', 'jelimey-klasik', 'bar-visne'], picks_h='Mixmey favorileri',
)
CONTACT_LEAD = 'Sipariş, bayilik ve diğer talepleriniz için info@mixmey.com, ihracat için export@mixmey.com adresine yazabilir ya da bizi arayabilirsiniz.'

# logo beyaz zeminli tasarlanmış: koyu sahnede okunması için beyaz bir kapsül
EXTRA_CSS = '''
.hdr__logo { background: #fff; border-radius: 999px; padding: 8px 18px; box-shadow: 0 10px 26px -12px rgba(0, 0, 0, .45); }
'''
