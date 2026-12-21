"""
Kral Pestil mağaza sitesi (demo) — HTML sayfa üretimi.

build.py tarafından çağrılır (python3 tools/build.py --pages). Bütün sayfalar
statik HTML olarak yazılır; ürün kartları ve ürün sayfaları arama motorları
için tam içerikle gelir, JavaScript yalnızca sepet, filtre ve 3D'yi ekler.

Yayın adresi belli olduğunda SITE_URL ortam değişkeniyle kanonik bağlantılar ve
sitemap.xml üretilir:  SITE_URL=https://www.ornek.com python3 tools/build.py --pages
"""
import datetime
import html
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SHOP = ''   # ödeme altyapısı henüz bağlı değil: sepet demo modunda çalışır
SITE_URL = os.environ.get('SITE_URL', '').rstrip('/')
E = html.escape
YEAR = datetime.date.today().year
FREE_SHIP = 500

CONTACT = {
    'tel': '+90 456 242 23 78', 'tel_href': 'tel:+904562422378',
    'mail': 'export@kralpestil.com',
    'addr': 'Organize Sanayi Bölgesi, Gümüşhane',
    'map': 'https://www.google.com/maps/search/?api=1&query=Kral+Pestil+G%C3%BCm%C3%BC%C5%9Fhane',
    'gsm': '+90 533 604 91 78', 'gsm_href': 'tel:+905336049178',
}
STORES = [('Trabzon', 5), ('Gümüşhane', 4), ('İstanbul', 3), ('Bodrum', 1)]
LEGAL = [
    ('Kurumsal site', 'https://www.kralpestil.com/'),
]

# Kategori kutuları: koleksiyon, başlık, (kullanılmıyor), kısa açıklama
CATEGORIES = [
    ('rulo-pestil', 'Rulo Pestil', '', 'Fıstık ya da fındık ezmesiyle sarılmış dut pestili.'),
    ('muska-pestil', 'Muska Pestil', '', 'Üçgen katlanmış, içi dolu tek lokmalar.'),
    ('kome', 'Köme', '', 'Dut pekmezine batırılmış iri cevizler.'),
    ('lokum', 'Lokum', '', 'Sultan, kuş ve gül lokumları, hediyelik kutuda.'),
    ('pekmez-marmelat', 'Pekmez & Marmelat', '', 'Dut, harnup ve üzüm pekmezi; kuşburnu, kızılcık.'),
    ('ezme-tahin', 'Ezme & Tahin', '', 'Fındık ve yer fıstığı ezmesi, %100 tahin.'),
]
FILTER_COLS = ['rulo-pestil', 'muska-pestil', 'kome', 'balli-pestil', 'yaprak-pestil', 'atistirmalik', 'lokum',
               'pekmez-marmelat', 'ezme-tahin', 'icecek', 'hediyelik']
COL_LABEL = {'rulo-pestil': 'Rulo Pestil', 'muska-pestil': 'Muska Pestil', 'kome': 'Köme', 'balli-pestil': 'Ballı Pestil',
             'yaprak-pestil': 'Yaprak Pestil', 'atistirmalik': '50 g Atıştırmalık', 'lokum': 'Lokum',
             'pekmez-marmelat': 'Pekmez & Marmelat', 'ezme-tahin': 'Ezme & Tahin', 'icecek': 'İçecek', 'hediyelik': 'Hediyelik'}
TAGS = [('cok-satan', 'Çok satan'), ('yeni', 'Yeni'), ('indirim', 'İndirimli'), ('paket', 'Avantajlı paket')]
BRAND = {
    'Pestil & Köme': {'line': 'Gümüşhane’nin imza lezzeti.',
                      'text': 'Rulo, muska, ballı ve yaprak pestil; cevizli köme. Olgun dutlar Antep fıstığı, fındık ve cevizle, geleneksel yöntemlerle kat kat hazırlanır.'},
    'Lokum': {'line': 'Anadolu’nun tatlı mirası.',
              'text': 'Antep fıstığı, fındık ve ceviz; kimi zaman çikolatayla, kimi zaman hindistan ceviziyle, kimi zaman gül yapraklarıyla buluşur.'},
}
BSLUG = {'Pestil & Köme': 'pestil-kome', 'Lokum': 'lokum', 'Kahvaltılık': 'kahvaltilik', 'İçecek': 'icecek'}


def bslug(b):
    return BSLUG.get(b) or b.lower().replace(' ', '-')


# ------------------------------------------------------------------ yardımcılar
TRMAP = str.maketrans('çğıöşüâîûÇĞİÖŞÜI', 'cgiosuaiucgiosui')


def norm(s):
    return s.replace('İ', 'i').replace('I', 'ı').lower().translate(TRMAP)


def money(v):
    s = f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    return s + ' ₺'


def disc(it):
    return round((it['c'] - it['p']) / it['c'] * 100) if it['c'] and it['c'] > it['p'] else 0


def tint(hexcol, k=0.84):
    h = (hexcol or '#e9e1f0').lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    c = (248, 244, 238)
    return '#%02x%02x%02x' % tuple(round(x * (1 - k) + y * k) for x, y in zip((r, g, b), c))


def kind_label(it):
    return it.get('kl') or 'Kutu'


def has3d(it):
    return it['k'] in ('pouch', 'kova', 'stick', 'box', 'jar', 'bottle')


def thumb(it, base, big=False):
    if has3d(it):
        return f'{base}img/p/{it["id"]}/{"cut" if big else "still"}.webp'
    return f'{base}img/p/{it["id"]}/0{"" if big else "-s"}.webp'


def tags_of(it):
    t = list(it['tg'])
    if disc(it):
        t.append('indirim')
    if it['k'] == 'set':
        t.append('paket')
    return t


def rank(it):
    order = {'box': 1, 'pouch': 2, 'jar': 3, 'bottle': 4, 'kova': 5, 'stick': 6, 'photo': 7, 'set': 8}
    colo = {c: k for k, c in enumerate(FILTER_COLS)}
    return (0 if 'cok-satan' in it['tg'] else 1, colo.get((it['col'] or ['x'])[0], 9), order[it['k']], it['t'])


# ------------------------------------------------------------------ ikonlar
def icon(name, size=22):
    paths = {
        'search': '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
        'bag': '<path d="M5 8h14l-1.2 12H6.2z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
        'user': '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
        'menu': '<path d="M4 7h16M4 12h16M4 17h10"/>',
        'close': '<path d="M6 6l12 12M18 6 6 18"/>',
        'truck': '<path d="M3 6h11v10H3z"/><path d="M14 10h4l3 3v3h-7"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>',
        'snow': '<path d="M12 3v18M4.2 7.5l15.6 9M4.2 16.5l15.6-9"/><path d="m9.5 4.5 2.5 2 2.5-2M9.5 19.5l2.5-2 2.5 2"/>',
        'gift': '<rect x="4" y="9" width="16" height="11" rx="1"/><path d="M3 9h18M12 9v11M12 9c-2-4-6-4-6-1.5S10 9 12 9zm0 0c2-4 6-4 6-1.5S14 9 12 9z"/>',
        'tag': '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.4"/>',
        'leaf': '<path d="M5 19c0-9 6-14 15-14 0 9-5 15-14 15"/><path d="M5 19 13 11"/>',
        'shield': '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
        'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a1 1 0 0 1-1 1A16 16 0 0 1 4 5a1 1 0 0 1 1-1z"/>',
        'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
        'pin': '<path d="M12 21s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
        'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
        'rotate': '<path d="M20 12a8 8 0 1 1-2.3-5.7"/><path d="M20 4v5h-5"/>',
        'cube': '<path d="m12 3 8 4.5v9L12 21l-8-4.5v-9z"/><path d="m4 7.5 8 4.5 8-4.5M12 12v9"/>',
        'filter': '<path d="M4 6h16M7 12h10M10 18h4"/>',
        'check': '<path d="m5 12 4.5 4.5L19 7"/>',
        'minus': '<path d="M6 12h12"/>', 'plus': '<path d="M12 6v12M6 12h12"/>',
        'lab': '<path d="M9 3h6M10 3v6L5 19a1.5 1.5 0 0 0 1.3 2h11.4a1.5 1.5 0 0 0 1.3-2L14 9V3"/><path d="M7.5 15h9"/>',
        'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
        'bolt': '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
        'factory': '<path d="M3 21V10l5 3V10l5 3V6h3l1 15z"/><path d="M3 21h18"/>',
        'drop': '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
        'crown': '<path d="M3 8l4.5 4L12 5l4.5 7L21 8l-2 11H5z"/><path d="M5 16h14"/>',
        'store': '<path d="M4 9l1.5-5h13L20 9"/><path d="M4 9h16v2a2.7 2.7 0 0 1-5.3 0 2.7 2.7 0 0 1-5.4 0A2.7 2.7 0 0 1 4 11z"/><path d="M5 13v7h14v-7M10 20v-4h4v4"/>',
    }
    return (f'<svg class="i" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[name]}</svg>')


# ------------------------------------------------------------------ iskelet
NAV = [('magaza.html', 'Mağaza'), ('magaza.html?marka=pestil-kome', 'Pestil & Köme'), ('magaza.html?c=lokum', 'Lokum'),
       ('pestil.html', 'Pestil Nasıl Yapılır?'), ('hakkimizda.html', 'Hakkımızda'), ('iletisim.html', 'İletişim')]


def head(title, desc, base, path, extra='', og_img=None):
    canon = f'<link rel="canonical" href="{SITE_URL}/{path}">' if SITE_URL else ''
    ogi = og_img or f'{base}img/site/kral-urunler.webp'
    return f'''<!doctype html>
<html lang="tr" data-base="{base}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script>document.documentElement.classList.add('js')</script>
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#14284d">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Kral Pestil">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{E(ogi)}">
{canon}
<link rel="icon" type="image/png" href="{base}img/site/favicon.png">
<link rel="preload" href="{base}fonts/general-sans-600.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{base}fonts/general-sans-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}css/site.css">
{extra}
</head>
'''


def header(base, active=''):
    links = ''.join(
        f'<a href="{base}{h}"{" aria-current=page" if active == h else ""}>{t}</a>' for h, t in NAV)
    mlinks = ''.join(f'<a href="{base}{h}">{t}</a>' for h, t in NAV)
    return f'''<a class="skip" href="#main">İçeriğe geç</a>
<header class="hdr" data-hdr>
  <div class="wrap"><div class="hdr__in">
    <button class="hdr__btn hdr__burger" type="button" data-menu aria-label="Menüyü aç">{icon('menu')}</button>
    <a class="hdr__logo" href="{base}index.html" aria-label="Kral Pestil anasayfa"><img src="{base}img/site/kral-logo.webp" alt="Kral Pestil · Köme" width="56" height="56"><img class="hdr__logo-d" src="{base}img/site/kral-logo.webp" alt="" width="56" height="56"></a>
    <nav class="hdr__nav" aria-label="Ana menü">{links}</nav>
    <div class="hdr__act">
      <button class="hdr__btn" type="button" data-search aria-label="Ürün ara">{icon('search')}</button>
      <button class="hdr__btn hdr__cart" type="button" data-cart aria-label="Sepeti aç">{icon('bag')}<span class="hdr__count" data-count hidden>0</span></button>
    </div>
  </div></div>
</header>
<div class="mnav" data-mnav hidden>
  <div class="mnav__panel" role="dialog" aria-modal="true" aria-label="Menü">
    <div class="mnav__top"><img src="{base}img/site/kral-logo.webp" alt="Kral Pestil" width="48" height="48"><button class="hdr__btn" type="button" data-close aria-label="Kapat">{icon('close')}</button></div>
    <nav>{mlinks}</nav>
    <div class="mnav__foot"><a href="{CONTACT['tel_href']}">{icon('phone', 18)} {CONTACT['tel']}</a><a href="mailto:{CONTACT['mail']}">{icon('mail', 18)} {CONTACT['mail']}</a></div>
  </div>
</div>
<div class="search" data-search-panel hidden>
  <div class="search__panel" role="dialog" aria-modal="true" aria-label="Ürün ara">
    <form class="search__form" action="{base}magaza.html" role="search">
      {icon('search')}
      <input type="search" name="q" placeholder="Köme, lokum, pekmez…" autocomplete="off" aria-label="Ürün ara" data-search-input>
      <button class="hdr__btn" type="button" data-close aria-label="Kapat">{icon('close')}</button>
    </form>
    <div class="search__res" data-search-res></div>
    <div class="search__pop"><span>Sık arananlar:</span>
      <a href="{base}magaza.html?c=kome">Köme</a><a href="{base}magaza.html?c=rulo-pestil">Rulo pestil</a><a href="{base}magaza.html?c=lokum">Lokum</a><a href="{base}magaza.html?q=dut%20pekmezi">Dut pekmezi</a><a href="{base}magaza.html?q=f%C4%B1nd%C4%B1k%20ezmesi">Fındık ezmesi</a>
    </div>
  </div>
</div>
'''


def footer(base, scripts=''):
    cols = ''.join(f'<a href="{base}magaza.html?c={c}">{E(t)}</a>' for c, t, _, _ in CATEGORIES)
    legal = ''.join(f'<a href="{h}" rel="noopener" target="_blank">{E(t)}</a>' for t, h in LEGAL)
    return f'''
<footer class="ftr">
  <div class="wrap">
    <div class="ftr__news">
      <div><p class="eyebrow eyebrow--gold">Bülten</p><h2 class="ftr__h">Kral Pestil bültenine katılın,<br>ilk siparişinizde %10 indirim kazanın.</h2></div>
      <form class="news" action="#" method="post" data-demo accept-charset="UTF-8">
        <label class="sr" for="news-mail">E-posta adresiniz</label>
        <input id="news-mail" type="email" name="contact[email]" required placeholder="E-posta adresiniz" autocomplete="email">
        <button class="btn btn--gold" type="submit">Abone ol</button>
        <p class="news__note">Kampanya ve yeni ürün duyuruları. İstediğiniz zaman ayrılabilirsiniz.</p>
      </form>
    </div>
    <div class="ftr__grid">
      <div class="ftr__brand">
        <img src="{base}img/site/kral-logo.webp" alt="Kral Pestil" width="72" height="72" loading="lazy">
        <p>1974’ten beri Gümüşhane’de, ailemizin reçetesiyle pestil, köme ve lokum üretiyoruz. Kral Pestil, Büyükbayraktar Gıda’nın markasıdır.</p>
        <ul class="ftr__contact">
          <li><a href="{CONTACT['tel_href']}">{icon('phone', 18)} {CONTACT['tel']}</a></li>
          <li><a href="mailto:{CONTACT['mail']}">{icon('mail', 18)} {CONTACT['mail']}</a></li>
          <li><a href="{CONTACT['map']}" rel="noopener" target="_blank">{icon('pin', 18)} {CONTACT['addr']}</a></li>
        </ul>
      </div>
      <nav class="ftr__col" aria-label="Kategoriler"><h3>Kategoriler</h3>{cols}</nav>
      <nav class="ftr__col" aria-label="Kurumsal"><h3>Kurumsal</h3>
        <a href="{base}hakkimizda.html">Hakkımızda</a><a href="{base}pestil.html">Pestil Nasıl Yapılır?</a>
        <a href="{base}iletisim.html">İletişim</a></nav>
      <nav class="ftr__col" aria-label="Mağazalar"><h3>Mağazalarımız</h3>{''.join(f'<span>{E(c)} · {n} mağaza</span>' for c, n in STORES)}{legal}</nav>
    </div>
    <p class="ftr__big" aria-hidden="true">Kral Pestil</p>
    <div class="ftr__bottom">
      <p>© {YEAR} Büyükbayraktar Gıda · Kral Pestil · 1974’ten beri</p>
      <p class="ftr__secure">{icon('shield', 16)} Tasarım önizlemesi: ödeme altyapısı yayına alınırken bağlanır.</p>
    </div>
  </div>
</footer>
<aside class="cart" data-cart-panel hidden>
  <div class="cart__panel" role="dialog" aria-modal="true" aria-labelledby="cart-h">
    <div class="cart__top"><h2 id="cart-h">Sepetim <span data-cart-n></span></h2><button class="hdr__btn" type="button" data-close aria-label="Sepeti kapat">{icon('close')}</button></div>
    <div class="ship" data-ship><p data-ship-text></p><div class="ship__bar"><span data-ship-bar></span></div></div>
    <ul class="cart__list" data-cart-list></ul>
    <div class="cart__empty" data-cart-empty>
      {icon('bag', 40)}<p>Sepetiniz şimdilik boş.</p><a class="btn btn--primary" href="{base}magaza.html">Alışverişe başla</a>
    </div>
    <div class="cart__foot" data-cart-foot>
      <div class="cart__sum"><span>Ara toplam</span><b data-cart-total>0 ₺</b></div>
      <a class="btn btn--primary btn--block" data-checkout href="#">Güvenli ödemeye geç {icon('arrow', 18)}</a>
      <p class="cart__note">{icon('shield', 15)} Bu bir tasarım önizlemesidir: ödeme adımı (iyzico / PayTR) yayına alınırken bağlanır.</p>
    </div>
  </div>
</aside>
<div class="toast" data-toast role="status" aria-live="polite"></div>
<script src="{base}js/data.js"></script>
{scripts}
<script src="{base}js/app.js"></script>
</body>
</html>
'''


def page(title, desc, base, path, body, active='', extra_head='', scripts='', og_img=None, cls=''):
    return (head(title, desc, base, path, extra_head, og_img) + f'<body class="{cls}">\n' + header(base, active)
            + f'<main id="main">\n{body}\n</main>' + footer(base, scripts))


# ------------------------------------------------------------------ parçalar
def card(it, base, lazy=True):
    d = disc(it)
    badges = ''
    if d:
        badges += f'<span class="badge badge--sale">-%{d}</span>'
    if 'yeni' in it['tg']:
        badges += '<span class="badge badge--new">Yeni</span>'
    elif 'cok-satan' in it['tg']:
        badges += '<span class="badge">Çok satan</span>'
    pid = it['id']
    cls = 'card' + ('' if has3d(it) else ' card--photo')
    q = norm(' '.join([it['t'], it['sub'], it['b'], it['fruit'], kind_label(it)]))
    href = f'{base}urun/{pid}.html'
    sub = it['sub']
    price = f'<b>{money(it["p"])}</b>' + (f'<s>{money(it["c"])}</s>' if d else '')
    add = (f'<button class="card__add" type="button" data-add="{pid}" aria-label="{E(it["t"])} sepete ekle">{icon("plus", 18)}<span>Sepete ekle</span></button>'
           if it['av'] else '<span class="card__oos">Tükendi</span>')
    lz = 'loading="lazy" ' if lazy else ''
    if has3d(it):
        # bulanık ortam rengi + üzerine gelince ürünün kendi meyve sahnesi; paket 3D render, fareyle döner
        media = (f'<span class="card__amb" style="background-image:url({base}img/p/{pid}/bgb.webp)"></span>'
                 f'<span class="card__scene" data-scene="{base}img/p/{pid}/bg-s.webp"></span>'
                 f'<img class="card__img" src="{base}img/p/{pid}/still.webp" alt="" {lz}decoding="async" width="420" height="560">'
                 f'<span class="card__spin" data-spin="{base}img/p/{pid}/spin.webp"></span><span class="card__turn"></span>')
    else:
        media = f'<img class="card__img" src="{thumb(it, base)}" alt="" {lz}decoding="async">'
    return f'''<article class="{cls}" style="--c:{it.get('bgl') or '#c59cf0'}" data-id="{pid}" data-b="{bslug(it['b'])}" data-col="{' '.join(it['col'])}" data-tg="{' '.join(tags_of(it))}" data-p="{it['p']}" data-d="{d}" data-new="{it['created']}" data-q="{E(q)}">
  <a class="card__media" href="{href}" tabindex="-1" aria-hidden="true">
    {media}
    <span class="card__badges">{badges}</span>
  </a>
  <div class="card__body">
    <p class="card__brand">{it['b']} <span>·</span> {E(kind_label(it))}</p>
    <h3 class="card__title"><a href="{href}">{E(it['t'])}</a></h3>
    {f'<p class="card__sub">{E(sub)}</p>' if sub else ''}
    <div class="card__foot"><p class="price">{price}</p>{add}</div>
  </div>
</article>'''


def rail(items, base, title, eyebrow, link=None, link_text='Tümünü gör', id_=''):
    lk = f'<a class="more" href="{link}">{link_text} {icon("arrow", 18)}</a>' if link else ''
    cards = '\n'.join(card(it, base) for it in items)
    return f'''<section class="sec"{f' id="{id_}"' if id_ else ''}>
  <div class="wrap">
    <div class="sec__head" data-reveal><div><p class="eyebrow">{eyebrow}</p><h2 class="h2">{title}</h2></div>{lk}</div>
    <div class="rail" data-rail><div class="rail__track">{cards}</div></div>
  </div>
</section>'''


def crumbs(base, trail):
    out = [f'<a href="{base}index.html">Anasayfa</a>']
    for t, h in trail:
        out.append(f'<a href="{h}">{E(t)}</a>' if h else f'<span aria-current="page">{E(t)}</span>')
    return '<nav class="crumbs" aria-label="Sayfa yolu">' + '<span class="crumbs__sep">/</span>'.join(out) + '</nav>'


# ------------------------------------------------------------------ anasayfa
# anasayfa podyumu: görsel (1672×941) üzerinde her paketin orta x'i, taban y'si, genişliği ve yüksekliği (px)
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 545
PODIUM = [('antep-fistik-ezmeli-rulo-pestil', 800, 574, 216, 278), ('cevizli-dut-kome', 1034, 574, 216, 278),
          ('dut-pekmezi', 1276, 572, 180, 222), ('mor-reyhan-suyu', 1428, 574, 96, 272),
          ('kusburnu-nektari', 1548, 576, 100, 272),
          ('nar-aromali-antep-fistikli-sultan-lokum', 830, 866, 262, 168), ('findik-ezmesi', 1066, 868, 170, 168),
          ('findikli-cokopestil', 1300, 870, 196, 252)]
PODIUM_FG = None    # önde duran ek katman yok (tools/kralhero.py --fg ile üretilebilir)
CAT_HERO = {
    'rulo-pestil': 'antep-fistik-ezmeli-rulo-pestil', 'muska-pestil': 'antep-fistik-ezmeli-muska-pestil', 'kome': 'cevizli-dut-kome',
    'lokum': 'beyaz-cikolatali-antep-fistikli-sultan-lokum', 'pekmez-marmelat': 'dut-pekmezi', 'ezme-tahin': 'findik-ezmesi',
}
MARQUEE = [('1974’ten', 'beri'), ('El yapımı,', 'katkısız'), ('Koruyucu', 'içermez'), ('Gümüşhane', 'dutu ve cevizi'),
           (f'{FREE_SHIP} ₺ üzeri', 'ücretsiz kargo'), ('ISO 22000', 've Helal belgeli')]


def home(items, by, base=''):
    best = sorted([i for i in items if 'cok-satan' in i['tg']], key=rank)
    news = [i for i in sorted(items, key=lambda x: x['created'], reverse=True) if i['k'] != 'set' and i not in best][:4]
    best = (best + news)[:8]
    fresh_new = sorted([i for i in items if 'yeni' in i['tg']], key=rank)
    pk = [i for i in items if i['b'] == 'Pestil & Köme']
    lk = [i for i in items if i['b'] == 'Lokum']
    img = lambda pid, f: f'{base}img/p/{pid}/{f}.webp'
    spots = ''
    for n, (pid, cx, by_, w, h) in enumerate(PODIUM):
        it = by[pid]
        st = f"left:{(cx - w / 2) / PODIUM_W * 100:.3f}%;top:{(by_ - h) / PODIUM_H * 100:.3f}%;width:{w / PODIUM_W * 100:.3f}%;height:{h / PODIUM_H * 100:.3f}%"
        spots += (f'<a class="hero__spot{" hero__spot--low" if by_ > 700 else ""}" href="{base}urun/{pid}.html" style="{st}" data-spot="{n}" data-id="{pid}" data-cx="{cx}" data-by="{by_}" data-h="{h}">'
                  f'<span class="hero__tag"><b>{E(it["t"])}</b><span>{E(kind_label(it))} · {money(it["p"])}</span>{icon("arrow", 16)}</span></a>')

    def cat_rep(c):
        pid = CAT_HERO.get(c)
        if not pid or pid not in by:
            pool = sorted([i for i in items if c in i['col'] and has3d(i)], key=rank)
            pid = pool[0]['id'] if pool else None
        return by.get(pid)
    cats = ''
    for c, t, _, line in CATEGORIES:
        r = cat_rep(c)
        if not r:
            continue
        cnt = sum(1 for i in items if c in i['col'])
        cats += f'''<a class="cat" data-id="{r['id']}" href="{base}magaza.html?c={c}" style="--c:{r.get('bgl') or r.get('col_hex') or '#c9b38a'}" data-reveal>
      <span class="cat__n">{cnt} ürün</span>
      <span class="cat__spin" data-spin="{img(r['id'], 'spin')}" style="background-image:url({img(r['id'], 'still')});background-size:contain;background-position:center"><span class="cat__turn"></span></span>
      <span class="cat__txt"><span class="cat__t"><b>{E(t)}</b><span class="cat__l">{E(line)}</span></span><em>{icon('arrow', 20)}</em></span></a>'''
    marquee = ''.join(f'<span>{a} <em>{b}</em> {icon("crown", 18)}</span>' for a, b in MARQUEE)
    turn = by['cevizli-dut-kome']
    n3d = sum(1 for i in items if has3d(i))
    body = f'''
<div class="annc"><p>{icon('truck', 18)} {FREE_SHIP} ₺ ve üzeri siparişlerde ücretsiz kargo</p></div>
<section class="hero" data-hero>
  <div class="hero__view">
    <div class="hero__stage" data-podium data-w="{PODIUM_W}" data-h="{PODIUM_H}" data-horizon="{PODIUM_HZ}">
      <img class="hero__bg" src="{base}img/site/hero-podium.webp" alt="" width="{PODIUM_W}" height="{PODIUM_H}" fetchpriority="high">
      <img class="hero__poster" src="{base}img/site/hero-packs.webp" alt="" width="{PODIUM_W}" height="{PODIUM_H}">
      <div class="hero__gl" data-gl aria-hidden="true"></div>
      {spots}
    </div>
  </div>
  <div class="hero__copy">
    <p class="hero__eye">Kral Pestil · Gümüşhane · 1974</p>
    <h1 class="hero__h">Pestilin kralı, <em>1974’ten beri.</em></h1>
    <p class="hero__lead">Pestil, köme ve lokum; 1974’ten beri ailemizin reçetesiyle, Gümüşhane’de el emeğiyle üretiliyor. Katkısız, koruyucusuz.</p>
    <div class="hero__cta"><a class="btn hero__btn" href="{base}magaza.html">Mağazayı keşfet {icon('arrow', 18)}</a><a class="hero__link" href="{base}pestil.html">Pestil nasıl yapılır?</a></div>
    <p class="hero__hint">{icon('rotate', 16)} Kutuların üzerine gelin, arkasını çevirin</p>
  </div>
</section>

<section class="sec brands brands--top">
  <div class="wrap brands__in">
    <a class="brand brand--fruwy" href="{base}magaza.html?marka=pestil-kome" data-reveal>
      <span class="brand__bg" style="background-image:url({img('cevizli-dut-kome', 'bg-s')})"></span>
      <p class="brand__word">Pestil & Köme</p>
      <p class="brand__line">{BRAND['Pestil & Köme']['line']}</p>
      <p>{BRAND['Pestil & Köme']['text']}</p>
      <span class="brand__go">{len(pk)} ürünü incele {icon('arrow', 18)}</span>
      <img class="brand__img" src="{img('antep-fistik-ezmeli-rulo-pestil', 'still')}" alt="" loading="lazy">
      <img class="brand__img brand__img--2" src="{img('cevizli-dut-kome', 'still')}" alt="" loading="lazy">
    </a>
    <a class="brand brand--melmond" href="{base}magaza.html?c=lokum" data-reveal>
      <span class="brand__bg" style="background-image:url({img('nar-aromali-antep-fistikli-sultan-lokum', 'bg-s')})"></span>
      <p class="brand__word">Lokum</p>
      <p class="brand__line">{BRAND['Lokum']['line']}</p>
      <p>{BRAND['Lokum']['text']}</p>
      <span class="brand__go">{len(lk)} ürünü incele {icon('arrow', 18)}</span>
      <img class="brand__img" src="{img('nar-aromali-antep-fistikli-sultan-lokum', 'still')}" alt="" loading="lazy">
      <img class="brand__img brand__img--2" src="{img('gul-aromali-pudra-sekerli-lokum', 'still')}" alt="" loading="lazy">
    </a>
  </div>
</section>

<div class="marquee" aria-hidden="true"><div class="marquee__track">{marquee}{marquee}</div></div>

<section class="sec">
  <div class="wrap">
    <div class="sec__head" data-reveal><div><p class="eyebrow">Kategoriler</p><h2 class="h2">Ne arıyorsunuz?</h2></div><a class="more" href="{base}magaza.html">Tüm ürünler {icon('arrow', 18)}</a></div>
    <div class="cats">{cats}</div>
  </div>
</section>

{rail(best, base, 'En çok tercih edilenler', 'Çok satanlar', f'{base}magaza.html?tag=cok-satan')}

<section class="sec turn">
  <div class="wrap turn__in">
    <div class="turn__stage">
      <span class="turn__bg" style="background-image:url({img(turn['id'], 'bg')})" aria-hidden="true"></span>
      <div class="v3d v3d--single" id="turn3d" data-id="{turn['id']}" role="img" aria-label="{E(turn['t'])} kutusunun ön ve arka yüzü">
        <img class="v3d__fbimg" src="{img(turn['id'], 'still')}" alt="">
      </div>
      <div class="facebtns" role="group" aria-label="Paket yüzü">
        <button type="button" class="is-on" data-face="front">Ön yüz</button><button type="button" data-face="back">Arka yüz</button><button type="button" data-face="spin">{icon('rotate', 16)} 360°</button>
      </div>
    </div>
    <div class="turn__copy" data-reveal>
      <p class="eyebrow">3D vitrin</p>
      <h2 class="h2">Kutuyu çevirin,<br><em>elinizde gibi inceleyin.</em></h2>
      <p class="lead">Mağazadaki {n3d} ürün 3D: kutuyu, kavanozu ya da şişeyi sürükleyerek her yönden görebilir, tek dokunuşla arka yüzüne geçebilirsiniz.</p>
      <ul class="ticks">
        <li>{icon('check', 18)} Kral Pestil’in gerçek ambalaj fotoğraflarıyla hazırlandı</li>
        <li>{icon('check', 18)} Karton kutu, lokum kutusu, cam kavanoz, şişe ve 50 g paket</li>
        <li>{icon('check', 18)} Her ürün sayfasında ve mağaza vitrininde</li>
      </ul>
      <a class="btn btn--primary" href="{base}urun/{turn['id']}.html">{E(turn['t'])} {icon('arrow', 18)}</a>
    </div>
  </div>
</section>

<section class="sec fd">
  <div class="wrap fd__in">
    <div class="fd__copy" data-reveal>
      <p class="eyebrow">Geleneksel yöntem</p>
      <h2 class="h2">Dut, sabır<br><em>ve güneş.</em></h2>
      <p class="lead">Olgun dutların suyu kaynatılır, koyulaştırılır ve ince tabakalar halinde serilip kurutulur. Sonra Antep fıstığı, fındık ya da cevizle sarılır, katlanır; köme için cevizler pestil şırasına defalarca batırılır.</p>
      <a class="btn btn--line" href="{base}pestil.html">Adım adım pestil {icon('arrow', 18)}</a>
    </div>
    <ol class="steps">
      <li data-reveal><span class="steps__n">01</span>{icon('drop', 28)}<b>Kaynatma</b><p>Olgun dutların suyu çıkarılır ve kaynatılır.</p></li>
      <li data-reveal><span class="steps__n">02</span>{icon('sun', 28)}<b>Serme ve kurutma</b><p>Koyulaşan dut ince tabakalar halinde serilip kurutulur.</p></li>
      <li data-reveal><span class="steps__n">03</span>{icon('leaf', 28)}<b>Sarma</b><p>Fıstık, fındık ya da cevizle sarılır, katlanır, dilimlenir.</p></li>
    </ol>
  </div>
</section>

<section class="plant">
  <img class="plant__bg" src="{base}img/site/kral-urunler.webp" alt="Kral Pestil ürünleri: pestil, köme, lokum ve baklava" loading="lazy">
  <div class="wrap plant__in">
    <div class="plant__card" data-reveal>
      <p class="eyebrow">Gümüşhane’den</p>
      <h2 class="h2">Tadına varılacak<br><em>bir gelenek.</em></h2>
      <dl class="stats">
        <div><dt>1974</dt><dd>ailemizin reçetesiyle</dd></div>
        <div><dt>126</dt><dd>çalışan</dd></div>
        <div><dt>15.000</dt><dd>kutu / gün kapasite</dd></div>
        <div><dt>13</dt><dd>mağaza</dd></div>
      </dl>
      <a class="btn btn--line" href="{base}hakkimizda.html">Kral Pestil’i tanıyın {icon('arrow', 18)}</a>
    </div>
  </div>
</section>

{rail(fresh_new, base, 'Yeni lezzetler', 'Yeni', f'{base}magaza.html?tag=yeni', 'Tüm yenileri gör')}
'''
    scripts = f'<script src="{base}js/vendor/three.min.js" defer></script>\n<script src="{base}js/viewer3d.js" defer></script>\n'
    return page("Kral Pestil | Gümüşhane pestili, köme ve lokum",
                "Kral Pestil: 1974’ten beri Gümüşhane’de üretilen rulo ve muska pestil, cevizli köme, lokum, pekmez ve ezmeler. Katkısız, koruyucusuz.",
                base, '', body, scripts=scripts, cls='pg-home',
                extra_head=f'<link rel="preload" as="script" href="{base}js/vendor/three.min.js"><link rel="preload" as="image" href="{base}img/site/hero-podium.webp">')


# ------------------------------------------------------------------ mağaza
def shop(items, cols, base=''):
    cnt = lambda pred: sum(1 for i in items if pred(i))
    pills = [('', 'Tümü', len(items))]
    pills += [(f'marka:{bslug(b)}', b, cnt(lambda i, b=b: i['b'] == b)) for b in ('Pestil & Köme', 'Kahvaltılık')]
    pills += [(f'c:{c}', COL_LABEL[c], cnt(lambda i, c=c: c in i['col'])) for c in FILTER_COLS if cnt(lambda i, c=c: c in i['col'])]
    pills += [(f'tag:{t}', l, cnt(lambda i, t=t: t in tags_of(i))) for t, l in TAGS if t in ('cok-satan', 'yeni', 'indirim') and cnt(lambda i, t=t: t in tags_of(i))]
    pill_html = ''.join(f'<button type="button" data-f="{f}" class="{"on" if not f else ""}" aria-pressed="{"true" if not f else "false"}"><span>{E(l)}</span><small>{n}</small></button>' for f, l, n in pills)
    cards = '\n'.join(card(it, base, lazy=n > 8) for n, it in enumerate(sorted(items, key=rank)))
    first = pst_order(items)[0]
    body = showcase(first, items, base, shop=True) + f'''
<section class="slist" id="liste">
  <div class="wrap" id="shop">
    <div class="slist__head">
      <div>
        <p class="eyebrow">Mağaza</p>
        <h2 class="slist__title" data-shop-title>Tüm ürünler</h2>
        <p class="slist__count"><span data-shop-count>{len(items)}</span> ürün</p>
      </div>
      <div class="slist__tools">
        <label class="slist__q">{icon('search', 18)}<input type="search" placeholder="Ürün ara" data-q aria-label="Ürünlerde ara"></label>
        <label class="slist__sort"><span class="sr">Sırala</span>
          <select data-sort aria-label="Sıralama">
            <option value="">Önerilen</option><option value="price-asc">Fiyat: artan</option><option value="price-desc">Fiyat: azalan</option>
            <option value="disc">En yüksek indirim</option><option value="new">En yeniler</option><option value="name">A–Z</option>
          </select></label>
      </div>
    </div>
    <div class="slist__pills" role="group" aria-label="Kategori" data-pills>{pill_html}</div>
    <div class="grid grid--shop" data-grid>
{cards}
    </div>
    <div class="empty" data-empty hidden>{icon('search', 36)}<p>Bu seçimle eşleşen ürün bulunamadı.</p><button class="btn btn--line" type="button" data-clear>Tüm ürünleri göster</button></div>
  </div>
</section>
'''
    return page("Mağaza | Kral Pestil",
                "Rulo, muska, ballı ve yaprak pestil; cevizli köme, lokum çeşitleri, pekmez, marmelat, fındık ezmesi ve tahin.",
                base, 'magaza.html', body, active='magaza.html', cls='pg-shop pg-solid',
                scripts=f'<script src="{base}js/pst-data.js"></script>\n<script src="{base}js/vendor/three.min.js" defer></script>\n<script src="{base}js/viewer3d.js" defer></script>',
                extra_head=f'<link rel="preload" as="image" href="{base}img/p/{first["id"]}/bg.webp">')


# ------------------------------------------------------------------ ürün sayfası
def related(it, items):
    pool = [i for i in items if i['id'] != it['id']]
    score = lambda i: ((pst_group(i) == pst_group(it)) * 3 + bool(i['fruit'] and i['fruit'] == it['fruit']) * 2 + (i['k'] == it['k']) * 1
                       + ('cok-satan' in i['tg']) * 0.5)
    return sorted(pool, key=lambda i: (-score(i), i['t']))[:4]


# ürün sergisi (Genç Anadolu düzeni): gruplar ve sıralama
PST_GROUPS = [('tum', 'Tümü'), ('pestil', 'Pestil'), ('kome', 'Köme'), ('lokum', 'Lokum'), ('kahvalti', 'Kahvaltılık'),
              ('icecek', 'İçecek'), ('hediye', 'Hediyelik')]


def pst_group(it):
    c = it['col']
    if 'kome' in c:
        return 'kome'
    if 'lokum' in c:
        return 'lokum'
    if 'pekmez-marmelat' in c or 'ezme-tahin' in c:
        return 'kahvalti'
    if 'icecek' in c:
        return 'icecek'
    if 'hediyelik' in c:
        return 'hediye'
    return 'pestil'


def pst_order(items):
    g = [k for k, _ in PST_GROUPS[1:]]
    return sorted(items, key=lambda i: (g.index(pst_group(i)), rank(i), i['t']))


def short_lead(it):
    d = it['d'] or []
    if it['k'] == 'set' and len(d) > 2 and all(len(x) < 70 for x in d):
        return f'{len(d)} kalemden oluşan avantajlı paket.'
    t = (d[0] if d else it['t']).strip()
    m = re.search(r'^(.{30,400}?[.!])(\s|$)', t)
    t = m.group(1) if m else t
    if len(t) <= 165:
        return t
    # uzun cümle: üç satıra sığsın diye anlamlı bir yerden (iki nokta, noktalı virgül, virgül) kes
    cut = t[:165]
    for sep in (': ', '; ', ' — ', ', '):
        k = cut.rfind(sep)
        if k > 60:
            return cut[:k].rstrip(',;: ') + '.'
    return cut[:cut.rfind(' ')].rstrip(',;: ') + '.'


def pst_chips(it):
    out = [it['b'], kind_label(it)] + list(it.get('facts') or [])
    if not it.get('facts') and it['b'] == 'Pestil & Köme':
        out.append('Katkısız')
    return [x for k, x in enumerate(out) if x and x not in out[:k]]


def pst_item(it, base):
    d = disc(it)
    return {
        'id': it['id'], 't': it['t'], 'g': pst_group(it), 'k': it['k'], 'b': it['b'], 'bs': bslug(it['b']),
        'eye': f"{it['b']} · {kind_label(it)}", 'lead': short_lead(it), 'facts': pst_chips(it),
        'f': [bslug(it['b'])] + list(it['col']) + tags_of(it),
        'p': money(it['p']), 'c': money(it['c']) if d else '', 'd': d, 'av': it['av'], 'v': it['v'],
        'bgl': it.get('bgl') or '#efe3c8', 'bgc': it.get('bgc') or '#2a1d10', 'd3': has3d(it),
    }


def pst_data_js(items, base='../'):
    data = [pst_item(i, base) for i in pst_order(items)]
    return ('/* Otomatik üretildi: tools/pages.py — ürün sergisi verisi */\nwindow.SADEF_PST={"groups":'
            + json.dumps(PST_GROUPS, ensure_ascii=False) + ',"items":' + json.dumps(data, ensure_ascii=False) + '};\n')


ARR_L = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ARR_R = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def pst_price(P):
    return f'<b>{P["p"]}</b>' + (f'<s>{P["c"]}</s><span class="pst__off">%{P["d"]} indirim</span>' if P['d'] else '')


FRUIT_SLUG = str.maketrans('çğıöşüÇĞİÖŞÜ ', 'cgiosuCGIOSU-')


def fruit_slug(it):
    f = (it['fruit'] or '').strip()
    return f.lower().replace('İ', 'i').translate(FRUIT_SLUG) if f else ''


def tr_lower(t):
    return t.replace('I', 'ı').replace('İ', 'i').lower()


def inside(it, base):
    """Ürün detayı: ürünün tabakta/yakından fotoğrafı ve öne çıkan özellikleri."""
    pid = it['id']
    ph = 1 if it['n'] > 1 else 0
    poster = f'{base}img/p/{pid}/{ph}.webp'
    media = f'<div class="pin__kb" aria-hidden="true"><img src="{poster}" alt="" loading="lazy"></div>'
    fr = tr_lower((it['fruit'] or '').strip())
    g = pst_group(it)
    if g == 'lokum':
        head = 'Bir lokmada <em>Anadolu.</em>'
        ticks = [('Geleneksel tarif', 'Anadolu’nun asırlık lokum geleneği, bugünün incelikleriyle.'),
                 ('Seçkin iç malzeme', 'Antep fıstığı, fındık, hindistan cevizi ve gül yaprağı.'),
                 ('Hediyelik kutu', 'Zarif kutusuyla ikram ve hediye için hazır.'),
                 ('Gümüşhane’de üretilir', 'Kral Pestil’in kendi tesislerinde, belgelenmiş standartlarla.')]
    elif g == 'kahvalti':
        head = f'Kahvaltıya <em>Gümüşhane’den.</em>'
        ticks = [('Geleneksel yöntem', 'Kaynatılarak, kıvamında hazırlanır.'),
                 ('Cam kavanoz', 'Tadını ve aromasını korur, tekrar kapanır.'),
                 ('Şeker ilavesiz' if 'Şeker ilavesiz' in (it.get('facts') or []) else 'Doğal içerik',
                  'Tatlılığını yalnızca meyveden ve kuruyemişten alır.' if 'Şeker ilavesiz' in (it.get('facts') or []) else 'Katkı maddesi ve koruyucu içermez.'),
                 ('Kral Pestil kalitesi', 'ISO 22000 gıda güvenliği ve Helal belgeli üretim.')]
    elif g == 'icecek':
        head = 'Ferah ve <em>doğal.</em>'
        ticks = [('Meyveden ve bitkiden', f'{it["fruit"]} ile hazırlanan geleneksel bir içecek.'),
                 ('Cam şişe', '250 ml, tek kişilik.'),
                 ('Soğuk servis', 'Buzla ya da buzdolabından çıkar çıkmaz.'),
                 ('Kral Pestil kalitesi', 'ISO 22000 gıda güvenliği ve Helal belgeli üretim.')]
    else:
        nut = fr if fr else 'dut'
        head = 'Dut ve <em>' + E(nut) + ',</em> kat kat.' if fr else 'Yalnızca <em>dut.</em>'
        if g == 'kome':
            head = 'Ceviz, <em>dut pekmeziyle.</em>'
        ticks = [('1974’ten beri', 'Ailemizin reçetesiyle, Gümüşhane’de üretilir.'),
                 ('El emeği', 'Geleneksel yöntemlerle, sabırla kat kat hazırlanır.'),
                 ('Katkısız', 'Koruyucu ve katkı maddesi içermez.'),
                 ('Doğal enerji', 'Demir, potasyum, kalsiyum ve lif açısından zengindir.')]
    desc = (it['d'] or [''])[0]
    m = re.search(r'^(.{30,320}?[.!])(\s|$)', desc)
    lead = m.group(1) if m else short_lead(it)
    tick_html = ''.join(f'<li>{icon("check", 18)}<span><b>{E(a)}</b>{E(b_)}</span></li>' for a, b_ in ticks)
    cap = 'Kutunun içinden' if it['k'] in ('box', 'pouch', 'photo') else 'Kral Pestil'
    return f'''<section class="pin" style="--c:{it.get('bgl') or '#efe3c8'}">
  <div class="wrap pin__in">
    <figure class="pin__media" data-pin>
      {media}
      <figcaption class="pin__cap"><span class="pin__live"><i></i>{cap}</span><b>{E(it['t'])}</b></figcaption>
      {f'<img class="pin__pack" src="{thumb(it, base)}" alt="" loading="lazy">' if has3d(it) else ''}
    </figure>
    <div class="pin__copy" data-reveal>
      <p class="eyebrow">{E(it['b'])} · {E(kind_label(it))}</p>
      <h2 class="pin__h">{head}</h2>
      <p class="pin__lead">{E(lead)}</p>
      <ul class="pin__ticks">{tick_html}</ul>
    </div>
  </div>
</section>'''


def showcase(it, items, base, shop=False):
    """Genç Anadolu düzeninde ürün sergisi. Ürün sayfası ve Mağaza aynı bileşeni kullanır."""
    pid = it['id']
    L = 'urun/' if shop else ''
    img = lambda i, p=pid: f'{base}img/p/{p}/{i}.webp'
    order = pst_order(items)
    n = next(k for k, x in enumerate(order) if x['id'] == pid)
    prv, nxt = order[n - 1], order[(n + 1) % len(order)]
    P = pst_item(it, base)
    chips = ''.join(f'<li>{E(x)}</li>' for x in P['facts'])
    buy = (f'''<div class="pst__buy" data-buy>
        <div class="pst__qty" data-qty-wrap><button type="button" data-qty-dec aria-label="Azalt">{icon('minus', 16)}</button><input type="number" min="1" max="99" value="1" data-qty aria-label="Adet"><button type="button" data-qty-inc aria-label="Arttır">{icon('plus', 16)}</button></div>
        <button class="pst__add" type="button" data-add="{pid}" data-with-qty>{icon('bag', 19)}<span>Sepete ekle</span></button>
      </div>''')
    oos = f'<p class="pst__oos" data-oos{"" if not it["av"] else " hidden"}>Bu ürün şu an stokta yok.</p>'
    thumbs = ''.join(
        f'<a href="{L}{x["id"]}.html" data-i="{k}" data-id="{x["id"]}" class="{"on" if x["id"] == pid else ""}" style="--c:{x.get("bgl") or "#c59cf0"}" aria-label="{E(x["t"])}">'
        f'<img src="{img("still" if has3d(x) else "0-s", p=x["id"])}" alt="" loading="lazy" width="48" height="64"></a>' for k, x in enumerate(order))
    dock = ''.join(f'<button type="button" data-g="{g}" class="{"on" if g == "tum" else ""}">{t} <small>{len(order) if g == "tum" else sum(1 for x in order if pst_group(x) == g)}</small></button>' for g, t in PST_GROUPS)
    stage3d = (f'<img class="v3d__fbimg" src="{img("still")}" alt="">' if has3d(it) else '')
    trail = [('Mağaza', None)] if shop else [('Mağaza', f'{base}magaza.html'), (COL_LABEL.get(it['col'][0], it['b']), f'{base}magaza.html?c={it["col"][0]}')]
    tag = 'h2' if shop else 'h1'
    more = f'{L}{pid}.html' if shop else '#detay'
    return f'''
<section class="pst{'' if has3d(it) else ' is-photo'}" id="pdp" data-pid="{pid}" data-link="{L}"{' data-shop' if shop else ''} style="--c:{P['bgl']};--cd:{P['bgc']}" aria-label="Ürün sergisi">
  {'<h1 class="sr-only">Mağaza — Kral Pestil ürünleri</h1>' if shop else ''}
  <div class="pst__bg" aria-hidden="true"><span class="pst__bgl is-on" style="background-image:url({img('bg')})"></span><span class="pst__bgl"></span></div>
  <div class="pst__view">
    <div class="v3d v3d--single pst__gl" id="p3d" data-id="{pid if has3d(it) else ''}" role="img" aria-label="Ürünün 3D görünümü: sürükleyerek çevirin">{stage3d}</div>
    <img class="pst__photo" data-photo src="{img(0) if not has3d(it) else ''}" alt="{E(it['t'])}"{'' if not has3d(it) else ' hidden'}>
  </div>
  <div class="pst__top">
    <p class="pst__count" data-pcount><b>{n + 1:02d}</b><span>/ {len(order):02d}</span></p>
    <div class="pst__tools">
      <div class="pst__faces" role="group" aria-label="Paket yüzü" data-facebtns><button type="button" class="is-on" data-face="front">Ön</button><button type="button" data-face="back">Arka</button><button type="button" data-face="spin">{icon('rotate', 15)} 360°</button></div>
      <p class="pst__hint">{icon('rotate', 16)} Sürükleyerek çevirin</p>
    </div>
  </div>
  <div class="pst__side">
    <a class="pst__arrow" href="{L}{prv['id']}.html" data-prev>{ARR_L}<span><small>Önceki</small><b>{E(prv['t'])}</b></span></a>
    <a class="pst__arrow pst__arrow--next" href="{L}{nxt['id']}.html" data-next><span><small>Sonraki</small><b>{E(nxt['t'])}</b></span>{ARR_R}</a>
  </div>
  <div class="pst__info" data-panel>
    {crumbs(base, trail)}
    <p class="pst__eye" data-eye>{E(P['eye'])}</p>
    <{tag} class="pst__name{' long' if len(it['t']) > 26 else ''}" data-name>{E(it['t'])}</{tag}>
    <p class="pst__lead" data-lead>{E(P['lead'])}</p>
    <ul class="pst__chips" data-facts>{chips}</ul>
    <p class="pst__price" data-price>{pst_price(P)}</p>
    {buy}{oos}
    <div class="pst__links"><a href="{more}" data-more>Ürün detayı {icon('arrow', 16)}</a><a data-buynow href="#">Hemen satın al {icon('arrow', 16)}</a></div>
  </div>
  <nav class="pst__thumbs" data-thumbs aria-label="Ürünler">{thumbs}</nav>
  <div class="pst__dock" role="tablist" aria-label="Kategori" data-dock>{dock}</div>
</section>'''


def product(it, items, base='../'):
    d = disc(it)
    pid = it['id']
    img = lambda i, s='', p=pid: f'{base}img/p/{p}/{i}{s}.webp'
    order = pst_order(items)
    n = next(k for k, x in enumerate(order) if x['id'] == pid)
    prv, nxt = order[n - 1], order[(n + 1) % len(order)]
    P = pst_item(it, base)
    desc = it['d'] or []
    is_list = it['k'] == 'set' and len(desc) > 2 and all(len(x) < 70 for x in desc)
    desc_html = ('<p>Paket içeriği:</p><ul class="dlist">' + ''.join(f'<li>{E(x)}</li>' for x in desc) + '</ul>') if is_list else ''.join(f'<p>{E(x)}</p>' for x in desc)
    nut = ''
    if it['ni'] >= 0:
        nut = f'''<details class="acc"><summary>Besin değerleri ve içindekiler{icon('plus', 18)}</summary><div class="acc__body">
          <p class="muted">Paketin arka yüzündeki bilgiler. Güncel değerler için lütfen ürün ambalajını esas alın.</p>
          <img class="nut" src="{img(it['ni'])}" alt="{E(it['t'])} besin değerleri ve içindekiler" loading="lazy"></div></details>'''
    gallery = ''.join(f'<button type="button" class="pgal__i" data-zoom="{img(i)}" aria-label="Fotoğraf {i + 1}"><img src="{img(i, "-s")}" alt="{E(it["t"])} fotoğraf {i + 1}" loading="lazy"></button>' for i in range(it['n']))
    rel_html = '\n'.join(card(r, base) for r in related(it, items))
    canon_url = f'{SITE_URL}/urun/{pid}.html' if SITE_URL else None
    ld = {
        '@context': 'https://schema.org', '@type': 'Product', 'name': it['t'],
        'image': it['srcs'][:4], 'description': ' '.join(desc)[:500] or it['t'],
        'brand': {'@type': 'Brand', 'name': it['b']}, 'sku': str(it['v']),
        'offers': {'@type': 'Offer', 'priceCurrency': 'TRY', 'price': f'{it["p"]:.2f}',
                   'availability': 'https://schema.org/' + ('InStock' if it['av'] else 'OutOfStock'),
                   'url': canon_url or it.get('url', '')},
    }
    body = showcase(it, items, base) + f'''
<div id="detay" data-detail>
{inside(it, base)}
<section class="sec sec--tight pinfo">
  <div class="wrap pmore">
    <div>
      <p class="eyebrow">Ürün bilgisi</p><h2 class="h2">Açıklama ve <em>saklama</em></h2>
      <div class="pgal">{gallery}</div>
      <ul class="assure">
        <li>{icon('truck', 20)}<span><b>{FREE_SHIP} ₺ üzeri ücretsiz kargo</b> Özenle paketlenir, hızlıca kargoya verilir</span></li>
        <li>{icon('shield', 20)}<span><b>ISO 22000 ve Helal belgeli</b> 1974’ten beri Gümüşhane’de, kendi tesislerimizde</span></li>
      </ul>
    </div>
    <div class="accs">
      <details class="acc" open><summary>Ürün açıklaması{icon('plus', 18)}</summary><div class="acc__body">{desc_html}</div></details>
      <details class="acc"><summary>Saklama koşulları{icon('plus', 18)}</summary><div class="acc__body">
        <p>Serin ve kuru yerde, güneş görmeyen ortamda saklayınız. Ambalaj açıldıktan sonra ağzını kapalı tutunuz.</p>
        <p class="muted">Gramaj, içindekiler ve besin değerleri için lütfen ürün ambalajını esas alın.</p></div></details>
      {nut}
      <details class="acc"><summary>Teslimat ve iade{icon('plus', 18)}</summary><div class="acc__body">
        <p>Siparişleriniz özenle paketlenip hızlıca kargoya verilir. {FREE_SHIP} ₺ ve üzeri siparişlerde kargo ücretsizdir.</p>
        <p>Sorularınız için {CONTACT['tel']} veya <a href="mailto:{CONTACT['mail']}">{CONTACT['mail']}</a>.</p>
      </div></details>
    </div>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="sec__head"><div><p class="eyebrow">Bunları da sevebilirsiniz</p><h2 class="h2">Benzer ürünler</h2></div><a class="more" href="{base}magaza.html?c={it['col'][0]}">{COL_LABEL.get(it['col'][0], it['b'])} ürünleri {icon('arrow', 18)}</a></div>
    <div class="grid grid--4">{rel_html}</div>
  </div>
</section>
<div class="stickybuy" data-stickybuy hidden>
  <img src="{thumb(it, base)}" alt="" style="background-image:url({img('bgb')})"><p><b>{E(it['t'])}</b><span>{money(it['p'])}</span></p>
  {f'<button class="btn btn--primary btn--sm" type="button" data-add="{pid}">Sepete ekle</button>' if it['av'] else ''}
</div>
</div>
'''
    scripts = (f'<script src="{base}js/pst-data.js"></script>\n<script src="{base}js/vendor/three.min.js" defer></script>\n'
               f'<script src="{base}js/viewer3d.js" defer></script>')
    ldj = json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')
    title = f"{it['t']} | Kral Pestil"
    meta = (P['lead'] or it['t'])[:155]
    return page(title, meta, base, f'urun/{pid}.html', body, extra_head=f'<script type="application/ld+json">{ldj}</script><link rel="preload" as="image" href="{img("bg")}">',
                scripts=scripts, og_img=f'{base}img/p/{pid}/0.webp', cls='pg-product pg-solid')


# ------------------------------------------------------------------ kurumsal
CERTS = [('ISO 9001', 'Kalite yönetim sistemi'), ('ISO 22000', 'Gıda güvenliği yönetim sistemi'), ('Helal', 'Helal gıda sertifikası')]


def certs_html(base):
    li = ''.join(f'<li data-reveal>{icon("shield", 40)}<b>{E(t)}</b><span>{E(d)}</span></li>' for t, d in CERTS)
    return f'<ul class="certs certs--text">{li}</ul>'


def about(base=''):
    firsts = [
        ('crown', '1974’te kurulan markamız, bir aile geleneğini güvenilir bir isme dönüştürdü.'),
        ('leaf', 'Yöremizin en seçkin dutları ve cevizleri, geleneksel yöntemlerle işlenir.'),
        ('factory', 'Gümüşhane Organize Sanayi Bölgesi’nde 20.000 m² kapalı alan, 10.000 m² üretim alanı.'),
        ('bolt', 'Günde 15.000 kutu üretim kapasitesi; 105’i üretimde 126 çalışan.'),
        ('shield', 'ISO 9001, ISO 22000 ve Helal sertifikalı, belgelenmiş üretim standartları.'),
        ('store', 'Trabzon, Gümüşhane, İstanbul ve Bodrum’da 13 mağaza.'),
    ]
    fl = ''.join(f'<li data-reveal>{icon(i, 26)}<p>{E(t)}</p></li>' for i, t in firsts)
    stores = ''.join(f'<li data-reveal><b>{n}</b><span>{E(c)}</span></li>' for c, n in STORES)
    body = f"""
<section class="phero">
  <img class="phero__bg" src="{base}img/site/kral-kome.webp" alt="Kral Pestil cevizli dut köme">
  <div class="wrap phero__in">
    {crumbs(base, [('Hakkımızda', None)])}
    <p class="eyebrow eyebrow--gold">Kral Pestil · 1974</p>
    <h1 class="h1">Gümüşhane’nin lezzet mirasını<br><em>dünyaya taşıyoruz.</em></h1>
  </div>
</section>
<section class="sec">
  <div class="wrap split">
    <div data-reveal>
      <p class="eyebrow">Hikâyemiz</p>
      <h2 class="h2">Bir ürün değil,<br>tadına varılacak bir gelenek.</h2>
    </div>
    <div class="prose" data-reveal>
      <p>Kral Pestil olarak Gümüşhane’nin zengin lezzet mirasını dünyaya taşıyoruz. 1974 yılında markamızı kurduğumuzdan bu yana bir aile geleneğini; kalite, saflık ve otantik tatla özdeşleşen güvenilir bir isme dönüştürdük.</p>
      <p>Yöremizin en seçkin dutlarını ve cevizlerini kullanarak, geleneksel yöntemlerle hazırladığımız pestil ve kömeyi kat kat seriyor, balla, meyveyle harmanlayarak sabırla kurutuyoruz.</p>
      <p>50 yılı aşkın deneyimimiz, belgelenmiş üretim standartlarımız ve köklerimize duyduğumuz derin saygıyla size yalnızca bir ürün değil, tadına varılacak bir gelenek sunuyoruz.</p>
    </div>
  </div>
</section>
<section class="band">
  <div class="wrap band__in">
    <div data-reveal><b>1974</b><span>kuruluş</span></div>
    <div data-reveal><b>126</b><span>çalışan</span></div>
    <div data-reveal><b>20.000 m²</b><span>kapalı alan</span></div>
    <div data-reveal><b>15.000</b><span>kutu / gün kapasite</span></div>
  </div>
</section>
<section class="sec">
  <div class="wrap split split--img">
    <figure class="frame" data-reveal><img src="{base}img/site/kral-kalite.webp" alt="Kral Pestil yaprak pestil ve köme sunumu" loading="lazy"></figure>
    <div data-reveal>
      <p class="eyebrow">Bahçeden kutuya</p>
      <h2 class="h2">Geleneksel tarif, belgelenmiş üretim.</h2>
      <ul class="firsts">{fl}</ul>
    </div>
  </div>
</section>
<section class="sec sec--tint">
  <div class="wrap">
    <div class="sec__head"><div><p class="eyebrow">Sertifikalar</p><h2 class="h2">Güvenle üretilir, belgelenir.</h2></div></div>
    {certs_html(base)}
  </div>
</section>
<section class="sec">
  <div class="wrap split">
    <div data-reveal><p class="eyebrow">Mağazalarımız</p><h2 class="h2">Dört şehirde<br><em>13 Kral Pestil mağazası.</em></h2>
      <p class="lead">Ürünlerimizi mağazalarımızda tadabilir, hediyelik kutularımızı yerinde seçebilirsiniz.</p></div>
    <ul class="stores">{stores}</ul>
  </div>
</section>
<section class="sec">
  <div class="wrap gallery">
    <img src="{base}img/site/kral-rulo.webp" alt="Antep fıstık ve fındık ezmeli rulo pestil" loading="lazy" data-reveal>
    <img src="{base}img/site/kral-muska.webp" alt="Muska pestil ve Türk kahvesi" loading="lazy" data-reveal>
    <img src="{base}img/site/kral-balli.webp" alt="Ballı dut pestili" loading="lazy" data-reveal>
  </div>
</section>
{brands_cta(base)}
"""
    return page("Hakkımızda | Kral Pestil", "Kral Pestil: 1974’ten beri Gümüşhane’de pestil, köme ve lokum. 126 çalışan, günde 15.000 kutu kapasite, ISO 22000 ve Helal belgeli üretim, 13 mağaza.",
                base, 'hakkimizda.html', body, active='hakkimizda.html', cls='pg-about')


def brands_cta(base):
    return f"""<section class="sec">
  <div class="wrap"><div class="cta">
    <div data-reveal><p class="eyebrow">Ürünlerimiz</p><h2 class="h2">Pestil, köme ve lokumla tanışın.</h2></div>
    <div class="cta__btns" data-reveal>
      <a class="btn btn--primary" href="{base}magaza.html?marka=pestil-kome">Pestil & Köme {icon('arrow', 18)}</a>
      <a class="btn btn--line" href="{base}magaza.html?c=lokum">Lokum çeşitleri {icon('arrow', 18)}</a>
    </div>
  </div></div>
</section>"""


def pestil(items, base=''):
    adv = [('bolt', 'Doğal ve hızlı enerji kaynağı'), ('drop', 'Demir, potasyum ve kalsiyum içerir'), ('leaf', 'Lif açısından zengindir'),
           ('shield', 'Bağışıklığı destekler'), ('check', 'Sindirimi kolaylaştırır'), ('sun', 'Tatlı ihtiyacını sağlıklı karşılar')]
    advh = ''.join(f'<li data-reveal>{icon(i, 26)}<span>{t}</span></li>' for i, t in adv)
    rows = [('Rulo pestil', 'Antep fıstığı ya da fındık ezmesi pestille sarılır; kadayıflısı tel kadayıfa bulanır.'),
            ('Muska pestil', 'Pestil üçgen biçiminde katlanır, içi fıstık ya da fındık ezmesiyle doldurulur.'),
            ('Ballı pestil', 'Pestil bal ve kuruyemişle katlanıp rulo yapılır, dilimlenir.'),
            ('Yaprak pestil', 'İnce tabakalar halinde; sade ya da fındık, fıstık, cevizle kat kat.'),
            ('Köme', 'İpe dizilen cevizler koyu dut şırasına defalarca batırılıp kurutulur.'),
            ('Çokopestil', 'Pestil hamuru top yapılır, fındık kırığına bulanır.')]
    rowh = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in rows)
    picks = [i for i in sorted(items, key=rank) if i['b'] == 'Pestil & Köme' and has3d(i) and i['k'] != 'pouch'][:4]
    body = f'''
<section class="phero phero--light">
  <img class="phero__bg" src="{base}img/site/kral-yaprak.webp" alt="">
  <div class="wrap phero__in">
    {crumbs(base, [('Pestil Nasıl Yapılır?', None)])}
    <p class="eyebrow eyebrow--gold">Geleneksel yöntem</p>
    <h1 class="h1">Pestil ve köme nasıl yapılır?</h1>
    <p class="lead">Olgun dut, sabır ve güneş: Gümüşhane’nin yüzyıllık tatlısı, bugün de aynı yöntemle, kat kat hazırlanıyor.</p>
  </div>
</section>
<section class="sec">
  <div class="wrap split">
    <div data-reveal><p class="eyebrow">Yöntem</p><h2 class="h2">Önce dut kaynar,<br><em>sonra güneşte kurur.</em></h2></div>
    <div class="prose" data-reveal>
      <p>Dut pestili, olgun dutların kaynatılıp suyunun çıkarılması ve bu suyun un ya da nişasta ile koyulaştırılarak <b>ince tabakalar halinde serilip kurutulmasıyla</b> hazırlanır.</p>
      <p>Kuruyan tabakalar fıstık ya da fındık ezmesiyle sarılarak rulo, üçgen katlanarak muska, balla katlanarak ballı pestil olur. Köme içinse iri cevizler ipe dizilir ve koyu dut şırasına defalarca batırılıp kurutulur.</p>
      <p>Kral Pestil, 1974’ten beri bu yöntemi ailemizin reçetesiyle, Gümüşhane’deki tesislerimizde uyguluyor.</p>
    </div>
  </div>
  <div class="wrap">
    <ol class="steps steps--4">
      <li data-reveal><span class="steps__n">01</span>{icon('leaf', 28)}<b>Dut</b><p>Yörenin olgun dutları toplanır, ayıklanır, suyu çıkarılır.</p></li>
      <li data-reveal><span class="steps__n">02</span>{icon('drop', 28)}<b>Kaynatma</b><p>Dut suyu kaynatılır ve nişastayla koyulaştırılır.</p></li>
      <li data-reveal><span class="steps__n">03</span>{icon('sun', 28)}<b>Serme ve kurutma</b><p>Koyu şıra ince tabakalar halinde serilip sabırla kurutulur.</p></li>
      <li data-reveal><span class="steps__n">04</span>{icon('crown', 28)}<b>Sarma ve katlama</b><p>Fıstık, fındık, ceviz ve balla rulo, muska ya da kat kat pestil olur.</p></li>
    </ol>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="ba" data-reveal>
      <figure><img src="{base}img/site/kral-rulo.webp" alt="Rulo pestil" loading="lazy"><figcaption>Rulo pestil</figcaption></figure>
      <figure><img src="{base}img/site/kral-kome.webp" alt="Cevizli dut köme" loading="lazy"><figcaption>Cevizli dut köme</figcaption></figure>
    </div>
  </div>
</section>
<section class="sec sec--tint">
  <div class="wrap split">
    <div data-reveal>
      <p class="eyebrow">Faydaları</p><h2 class="h2">Doğal ve katkısız bir enerji kaynağı</h2>
      <p class="lead">Pestil yüksek oranda karbonhidrat içerir; özellikle sporcular ve yoğun fiziksel aktivite yapanlar için hızlı enerji sağlar.</p>
    </div>
    <ul class="adv">{advh}</ul>
  </div>
</section>
<section class="sec">
  <div class="wrap split">
    <div data-reveal>
      <p class="eyebrow">Çeşitler</p><h2 class="h2">Hangi pestil hangisi?</h2>
      <p class="lead">Aynı dut tabakasından altı farklı lezzet.</p>
    </div>
    <div class="tablewrap" data-reveal><table class="cmp cmp--2">
      <thead><tr><th scope="col">Çeşit</th><th scope="col">Nasıl hazırlanır?</th></tr></thead>
      <tbody>{rowh}</tbody></table></div>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="sec__head"><div><p class="eyebrow">Deneyin</p><h2 class="h2">Kral Pestil ile tanışın</h2></div><a class="more" href="{base}magaza.html?marka=pestil-kome">Tüm pestil ve köme {icon('arrow', 18)}</a></div>
    <div class="grid grid--4">{''.join(card(i, base) for i in picks)}</div>
  </div>
</section>
'''
    return page("Pestil Nasıl Yapılır? Dut pestili ve köme | Kral Pestil",
                "Dut pestili ve köme nasıl yapılır, çeşitleri ve faydaları nelerdir? 1974’ten beri Gümüşhane’de üreten Kral Pestil anlatıyor.",
                base, 'pestil.html', body, active='pestil.html', cls='pg-fd')


def contact(base=''):
    body = f"""
<section class="shead">
  <div class="wrap">
    {crumbs(base, [('İletişim', None)])}
    <h1 class="h1 h1--sm">İletişime geçin</h1>
    <p class="lead">Sorunuz, siparişiniz, toptan, ihracat ve kurumsal hediye talepleriniz için formu kullanabilir veya doğrudan bize ulaşabilirsiniz.</p>
  </div>
</section>
<section class="sec sec--tight">
  <div class="wrap contact">
    <div class="contact__cards">
      <a class="ccard" href="{CONTACT['tel_href']}">{icon('phone', 26)}<span>Telefon</span><b>{CONTACT['tel']}</b></a>
      <a class="ccard" href="mailto:{CONTACT['mail']}">{icon('mail', 26)}<span>E-posta</span><b>{CONTACT['mail']}</b></a>
      <a class="ccard" href="{CONTACT['map']}" target="_blank" rel="noopener">{icon('pin', 26)}<span>Fabrika</span><b>{CONTACT['addr']}</b><em>Haritada aç {icon('arrow', 16)}</em></a>
      <a class="ccard" href="{CONTACT['gsm_href']}">{icon('store', 26)}<span>Mağazalar · {CONTACT['gsm']}</span><b>{', '.join(f'{c} ({n})' for c, n in STORES)}</b></a>
    </div>
    <form class="cform" action="mailto:{CONTACT['mail']}" method="post" enctype="text/plain" accept-charset="UTF-8">
      <h2 class="h3">Bize yazın</h2>
      <div class="cform__row">
        <label>Adınız<input name="ad" autocomplete="name" required></label>
        <label>Telefon<input name="telefon" type="tel" autocomplete="tel"></label>
      </div>
      <label>E-posta<input name="eposta" type="email" autocomplete="email" required></label>
      <label>Konu
        <select name="konu"><option>Sipariş ve kargo</option><option>Ürün bilgisi</option><option>Kurumsal hediye</option><option>Toptan / ihracat</option><option>Diğer</option></select></label>
      <label>Mesajınız<textarea name="mesaj" rows="6" required></textarea></label>
      <label class="chk chk--inline"><input type="checkbox" required><span>Kişisel verilerimin KVKK Aydınlatma Metni kapsamında işlenmesini kabul ediyorum.</span></label>
      <button class="btn btn--primary" type="submit">Mesajı gönder {icon('arrow', 18)}</button>
      <p class="muted small">Önizleme: form şimdilik e-posta uygulamanızı açar; yayında site altyapısına bağlanır.</p>
    </form>
  </div>
</section>
"""
    return page("İletişim | Kral Pestil", f"Kral Pestil iletişim: {CONTACT['tel']}, {CONTACT['mail']}, {CONTACT['addr']}.",
                base, 'iletisim.html', body, active='iletisim.html', cls='pg-contact')


def notfound(items, base=''):
    picks = sorted([i for i in items if 'cok-satan' in i['tg']], key=rank)[:4]
    body = f'''
<section class="sec nf">
  <div class="wrap">
    <p class="eyebrow">404</p>
    <h1 class="h1 h1--sm">Aradığınız sayfa bulunamadı.</h1>
    <p class="lead">Sayfa taşınmış ya da kaldırılmış olabilir. Ürünlerimize göz atmak ister misiniz?</p>
    <div class="show__cta"><a class="btn btn--primary" href="{base}magaza.html">Mağazaya git</a><a class="btn btn--line" href="{base}index.html">Anasayfa</a></div>
    <div class="grid grid--4">{''.join(card(i, base) for i in picks)}</div>
  </div>
</section>'''
    # 404 sayfası her yoldan açılabildiği için kök göreli yollar kullanılır
    return page("Sayfa bulunamadı | Kral Pestil", 'Aradığınız sayfa bulunamadı.', base, '404.html', body, cls='pg-404')


# ------------------------------------------------------------------ çıktı
def build(root, items, cols):
    items = [dict(i) for i in items]
    by = {i['id']: i for i in items}
    out = lambda rel, s: open(os.path.join(root, rel), 'w', encoding='utf-8').write(s)
    os.makedirs(os.path.join(root, 'urun'), exist_ok=True)
    for f in os.listdir(os.path.join(root, 'urun')):
        if f.endswith('.html') and f[:-5] not in by:
            os.remove(os.path.join(root, 'urun', f))
    out('index.html', home(items, by))
    out('magaza.html', shop(items, cols))
    out('hakkimizda.html', about())
    out('pestil.html', pestil(items))
    out('iletisim.html', contact())
    out('404.html', notfound(items, '/' if SITE_URL else ''))
    for it in items:
        out(f'urun/{it["id"]}.html', product(it, items))
    out('js/pst-data.js', pst_data_js(items))
    robots = 'User-agent: *\nAllow: /\n'
    if SITE_URL:
        urls = ['', 'magaza.html', 'hakkimizda.html', 'pestil.html', 'iletisim.html'] + [f'urun/{i["id"]}.html' for i in items]
        sm = ''.join(f'<url><loc>{SITE_URL}/{u}</loc></url>' for u in urls)
        out('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
        robots += f'Sitemap: {SITE_URL}/sitemap.xml\n'
    out('robots.txt', robots)
    print(f'sayfalar: 6 + {len(items)} ürün sayfası yazıldı')
