"""
Sadef Gıda mağaza sitesi — HTML sayfa üretimi.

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

SHOP = 'https://shop.sadefgida.com'
SITE_URL = os.environ.get('SITE_URL', '').rstrip('/')
E = html.escape
YEAR = datetime.date.today().year
FREE_SHIP = 600

CONTACT = {
    'tel': '444 97 33', 'tel_href': 'tel:4449733',
    'mail': 'info@sadefgida.com',
    'addr': 'Beyköy Mah. İstasyon Cad. No:3/1 Köşk / AYDIN',
    'map': 'https://www.google.com/maps/search/?api=1&query=Sadef+G%C4%B1da+K%C3%B6%C5%9Fk+Ayd%C4%B1n',
}
LEGAL = [
    ('Mesafeli Satış Sözleşmesi', 'mesafeli-satis-sozlesmesi'),
    ('KVKK Aydınlatma Metni', 'kisisel-verilerin-korunmasi-kvkk-aydinlatma-metni'),
    ('Gizlilik ve Güvenlik', 'gizlilik-ve-guvenlik-politikasi'),
    ('Çerez Politikası', 'cerez-politikasi'),
    ('İptal ve İade Şartları', 'iptal-ve-iade-sartlari'),
    ('Üyelik Sözleşmesi', 'uyelik-sozlesmesi'),
]

# Kategori kutuları: koleksiyon, görsel, mağazanın kendi açıklaması
CATEGORIES = [
    ('freeze-dried-meyve', 'Freeze Dried Meyve', 'cat-meyve', 'Meyvenin doğal tadını ve çıtırlığını keşfedin.'),
    ('freeze-dried-cikolatali-drajeler', 'Freeze Dried Çikolata', 'cat-cikolata', 'Gerçek meyve ve seçkin çikolatanın çıtır uyumu.'),
    ('cikolatali-infuze-drajeler', 'İnfüze Draje', 'cat-infuze', 'Yoğun meyve aroması ve çikolatanın kusursuz buluşması.'),
    ('freeze-dried-kovalar', 'Kova', 'cat-kova', 'Özel kutularda sunulan çıtır meyveler.'),
    ('stick-cikolatalar', 'Stick Çikolata', 'cat-stick', 'Meyve ve çikolatanın pratik lezzeti.'),
    ('freeze-dried-sebzeler', 'Freeze Dried Sebze', 'cat-sebze', 'Doğal sebzelerin hafif ve lezzetli atıştırmalık hali.'),
]
FILTER_COLS = ['freeze-dried-meyve', 'freeze-dried-doypack', 'freeze-dried-kovalar', 'freeze-dried-sebzeler',
               'freeze-dried-cikolatali-drajeler', 'cikolatali-infuze-drajeler', 'stick-cikolatalar',
               'sutlu-cikolata', 'bitter-cikolata', 'beyaz-cikolata']
COL_LABEL = {
    'freeze-dried-meyve': 'Freeze Dried Meyve', 'freeze-dried-doypack': 'Doypack', 'freeze-dried-kovalar': 'Kova',
    'freeze-dried-sebzeler': 'Sebze', 'freeze-dried-cikolatali-drajeler': 'Freeze Dried Draje',
    'cikolatali-infuze-drajeler': 'İnfüze Draje', 'stick-cikolatalar': 'Stick Çikolata',
    'sutlu-cikolata': 'Sütlü Çikolata', 'bitter-cikolata': 'Bitter Çikolata', 'beyaz-cikolata': 'Beyaz Çikolata',
}
TAGS = [('cok-satan', 'Çok satan'), ('yeni', 'Yeni'), ('vegan', 'Vegan'), ('indirim', 'İndirimli'), ('paket', 'Avantajlı paket')]
BRAND = {
    'Fruwy': {'logo': 'fruwy-logo.png', 'line': 'Meyvenin en çıtır hali.',
              'text': 'Dondurularak kurutulmuş %100 meyve. Şeker ve katkı maddesi eklenmez; meyvenin rengi, aroması ve besin değeri pakete olduğu gibi girer.'},
    'Melmond': {'logo': 'melmond-logo.png', 'line': 'Snap Into Pleasure.',
                'text': 'Freeze dried meyvenin çıtırlığı, sütlü, bitter ve beyaz çikolatayla buluşuyor. Drajeler, infüze şekerlemeler ve meyve şeritleri.'},
}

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
    t = it['t'].lower()
    if it['k'] == 'set':
        return 'Avantajlı paket'
    if it['k'] == 'kova':
        return 'Kova'
    if it['k'] == 'stick':
        return 'Meyve şeridi'
    if 'şekerleme' in t:
        return 'İnfüze şekerleme'
    if 'draje' in t:
        return 'İnfüze draje' if 'infüze' in t else 'Freeze dried draje'
    return 'Doypack'


def has3d(it):
    return it['k'] in ('pouch', 'kova', 'stick')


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
    order = {'pouch': 1, 'kova': 2, 'stick': 3, 'set': 4}
    return (0 if 'cok-satan' in it['tg'] else 1, it['b'] != 'Fruwy', order[it['k']], it['t'])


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
    }
    return (f'<svg class="i" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[name]}</svg>')


# ------------------------------------------------------------------ iskelet
NAV = [('magaza.html', 'Mağaza'), ('magaza.html?marka=fruwy', 'Fruwy'), ('magaza.html?marka=melmond', 'Melmond'),
       ('freeze-dry.html', 'Freeze Dry'), ('hakkimizda.html', 'Hakkımızda'), ('iletisim.html', 'İletişim')]


def head(title, desc, base, path, extra='', og_img=None):
    canon = f'<link rel="canonical" href="{SITE_URL}/{path}">' if SITE_URL else ''
    ogi = og_img or f'{base}img/site/cat-meyve.webp'
    return f'''<!doctype html>
<html lang="tr" data-base="{base}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script>document.documentElement.classList.add('js')</script>
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#120a19">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Sadef Gıda">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{E(ogi)}">
{canon}
<link rel="icon" type="image/png" href="{base}img/site/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap">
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
    <a class="hdr__logo" href="{base}index.html" aria-label="Sadef Gıda anasayfa"><img src="{base}img/site/sadef-logo-light.webp" alt="Sadef Gıda" width="128" height="64"><img class="hdr__logo-d" src="{base}img/site/sadef-logo.webp" alt="" width="128" height="64"></a>
    <nav class="hdr__nav" aria-label="Ana menü">{links}</nav>
    <div class="hdr__act">
      <button class="hdr__btn" type="button" data-search aria-label="Ürün ara">{icon('search')}</button>
      <a class="hdr__btn hdr__acc" href="{SHOP}/account" aria-label="Hesabım" rel="noopener">{icon('user')}</a>
      <button class="hdr__btn hdr__cart" type="button" data-cart aria-label="Sepeti aç">{icon('bag')}<span class="hdr__count" data-count hidden>0</span></button>
    </div>
  </div></div>
</header>
<div class="mnav" data-mnav hidden>
  <div class="mnav__panel" role="dialog" aria-modal="true" aria-label="Menü">
    <div class="mnav__top"><img src="{base}img/site/sadef-logo.webp" alt="Sadef Gıda" width="110" height="55"><button class="hdr__btn" type="button" data-close aria-label="Kapat">{icon('close')}</button></div>
    <nav>{mlinks}<a href="{SHOP}/account" rel="noopener">Hesabım</a></nav>
    <div class="mnav__foot"><a href="{CONTACT['tel_href']}">{icon('phone', 18)} {CONTACT['tel']}</a><a href="mailto:{CONTACT['mail']}">{icon('mail', 18)} {CONTACT['mail']}</a></div>
  </div>
</div>
<div class="search" data-search-panel hidden>
  <div class="search__panel" role="dialog" aria-modal="true" aria-label="Ürün ara">
    <form class="search__form" action="{base}magaza.html" role="search">
      {icon('search')}
      <input type="search" name="q" placeholder="Çilek, mango, bitter draje…" autocomplete="off" aria-label="Ürün ara" data-search-input>
      <button class="hdr__btn" type="button" data-close aria-label="Kapat">{icon('close')}</button>
    </form>
    <div class="search__res" data-search-res></div>
    <div class="search__pop"><span>Sık arananlar:</span>
      <a href="{base}magaza.html?q=%C3%A7ilek">Çilek</a><a href="{base}magaza.html?q=mango">Mango</a><a href="{base}magaza.html?c=freeze-dried-kovalar">Kova</a><a href="{base}magaza.html?q=bitter">Bitter</a><a href="{base}magaza.html?tag=paket">Paketler</a>
    </div>
  </div>
</div>
'''


def footer(base, scripts=''):
    cols = ''.join(f'<a href="{base}magaza.html?c={c}">{E(t)}</a>' for c, t, _, _ in CATEGORIES)
    legal = ''.join(f'<a href="{SHOP}/pages/{h}" rel="noopener">{E(t)}</a>' for t, h in LEGAL)
    return f'''
<footer class="ftr">
  <div class="wrap">
    <div class="ftr__news">
      <div><p class="eyebrow eyebrow--gold">Bülten</p><h2 class="ftr__h">Sadef Gıda'ya abone olun,<br>ilk siparişinize özel 25 ₺ indirim kazanın.</h2></div>
      <form class="news" action="{SHOP}/contact#newsletter" method="post" accept-charset="UTF-8">
        <input type="hidden" name="form_type" value="customer"><input type="hidden" name="utf8" value="✓">
        <input type="hidden" name="contact[tags]" value="newsletter">
        <label class="sr" for="news-mail">E-posta adresiniz</label>
        <input id="news-mail" type="email" name="contact[email]" required placeholder="E-posta adresiniz" autocomplete="email">
        <button class="btn btn--gold" type="submit">Abone ol</button>
        <p class="news__note">Kampanya ve yeni ürün duyuruları. İstediğiniz zaman ayrılabilirsiniz.</p>
      </form>
    </div>
    <div class="ftr__grid">
      <div class="ftr__brand">
        <img src="{base}img/site/sadef-logo.webp" alt="Sadef Gıda" width="150" height="75" loading="lazy">
        <p>Temiz Gıda, Sağlıklı Gelecek. Fruwy ve Melmond markalarının üreticisi.</p>
        <ul class="ftr__contact">
          <li><a href="{CONTACT['tel_href']}">{icon('phone', 18)} {CONTACT['tel']}</a></li>
          <li><a href="mailto:{CONTACT['mail']}">{icon('mail', 18)} {CONTACT['mail']}</a></li>
          <li><a href="{CONTACT['map']}" rel="noopener" target="_blank">{icon('pin', 18)} {CONTACT['addr']}</a></li>
        </ul>
      </div>
      <nav class="ftr__col" aria-label="Kategoriler"><h3>Kategoriler</h3>{cols}<a href="{base}magaza.html?tag=paket">Avantajlı Paketler</a></nav>
      <nav class="ftr__col" aria-label="Kurumsal"><h3>Kurumsal</h3>
        <a href="{base}hakkimizda.html">Hakkımızda</a><a href="{base}freeze-dry.html">Freeze Dry Nedir?</a>
        <a href="{base}iletisim.html">İletişim</a><a href="{SHOP}/pages/kampanyalar" rel="noopener">Kampanyalar</a><a href="{SHOP}/account" rel="noopener">Hesabım</a></nav>
      <nav class="ftr__col" aria-label="Yasal"><h3>Yasal</h3>{legal}</nav>
    </div>
    <p class="ftr__big" aria-hidden="true">Sadef Gıda</p>
    <div class="ftr__bottom">
      <p>© {YEAR} Sadef Gıda. Tüm hakları saklıdır.</p>
      <p class="ftr__secure">{icon('shield', 16)} Ödemeler shop.sadefgida.com üzerinden Shopify güvenli ödeme altyapısıyla alınır.</p>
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
      <a class="btn btn--primary btn--block" data-checkout href="{SHOP}/cart" rel="noopener">Güvenli ödemeye geç {icon('arrow', 18)}</a>
      <p class="cart__note">{icon('shield', 15)} Ödeme, Sadef Gıda'nın shop.sadefgida.com adresindeki Shopify ödeme sayfasında tamamlanır. Kargo ve indirim kodları orada hesaplanır.</p>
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
    return f'''<article class="{cls}" style="--c:{it.get('bgl') or '#c59cf0'}" data-id="{pid}" data-b="{it['b'].lower()}" data-col="{' '.join(it['col'])}" data-tg="{' '.join(tags_of(it))}" data-p="{it['p']}" data-d="{d}" data-new="{it['created']}" data-q="{E(q)}">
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
SHOWCASE = ['freeze-dried-mango', 'freeze-dried-cilek-kova', 'bitter-cikolatali-freeze-dried-cilek-draje',
            'freeze-dried-ejder-meyvesi-kova', 'sutlu-cikolata-kaplamali-hindistan-cevizi-sekerlemesi', 'freeze-dried-muz',
            'freeze-dried-sebze-mix']
# anasayfa podyumu: görsel (1672×941) üzerinde her paketin orta x'i, taban y'si, genişliği ve yüksekliği (px)
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 545
PODIUM = [('beyaz-cikolatali-freeze-dried-cilek-draje', 792, 568, 215, 313), ('freeze-dried-mango', 1020, 575, 240, 353),
          ('bitter-cikolatali-freeze-dried-muz-draje', 1259, 562, 218, 312), ('freeze-dried-dilim-cilek', 1478, 578, 213, 313),
          ('freeze-dried-cilek-kova', 865, 805, 226, 202), ('freeze-dried-mango-kova', 1130, 815, 236, 212),
          ('freeze-dried-portakal-kova', 1392, 805, 231, 205)]
PODIUM_FG = (641, 740, 1607, 880)   # önde duran meyvelerin kesim kutusu (img/site/hero-fruit.webp)
# kategori kutusu: koleksiyon → 3D sergilenecek temsilci ürün (None: koleksiyonun ilk 3D ürünü)
CAT_HERO = {
    'freeze-dried-meyve': 'freeze-dried-dilim-cilek', 'freeze-dried-cikolatali-drajeler': 'bitter-cikolatali-freeze-dried-cilek-draje',
    'cikolatali-infuze-drajeler': None, 'freeze-dried-kovalar': 'freeze-dried-mango-kova',
    'stick-cikolatalar': None, 'freeze-dried-sebzeler': 'freeze-dried-sebze-mix',
}
MARQUEE = [('%100', 'meyve'), ('Şeker', 'eklenmez'), (f'{FREE_SHIP} ₺ üzeri', 'ücretsiz kargo'), ('Isı korumalı', 'teslimat'),
           ('Besin değerinin', '%97’si korunur'), ('Aydın’da', 'üretilir')]


def home(items, by, base=''):
    best = sorted([i for i in items if 'cok-satan' in i['tg']], key=rank)
    news = [i for i in sorted(items, key=lambda x: x['created'], reverse=True) if i['k'] != 'set' and i not in best][:4]
    best = (best + news)[:8]
    sets = sorted([i for i in items if i['k'] == 'set'], key=lambda x: (x['b'] != 'Fruwy', -x['p']))
    fruwy = [i for i in items if i['b'] == 'Fruwy']
    melmond = [i for i in items if i['b'] == 'Melmond']
    img = lambda pid, f: f'{base}img/p/{pid}/{f}.webp'
    spots = ''
    for n, (pid, cx, by_, w, h) in enumerate(PODIUM):
        it = by[pid]
        st = f"left:{(cx - w / 2) / PODIUM_W * 100:.3f}%;top:{(by_ - h) / PODIUM_H * 100:.3f}%;width:{w / PODIUM_W * 100:.3f}%;height:{h / PODIUM_H * 100:.3f}%"
        spots += (f'<a class="hero__spot{" hero__spot--low" if by_ > 700 else ""}" href="{base}urun/{pid}.html" style="{st}" data-spot="{n}" data-id="{pid}" data-cx="{cx}" data-by="{by_}" data-h="{h}">'
                  f'<span class="hero__tag"><b>{E(it["t"])}</b><span>{it["b"]} · {money(it["p"])}</span>{icon("arrow", 16)}</span></a>')
    fx0, fy0, fx1, fy1 = PODIUM_FG
    fg_style = f"left:{fx0 / PODIUM_W * 100:.3f}%;top:{fy0 / PODIUM_H * 100:.3f}%;width:{(fx1 - fx0) / PODIUM_W * 100:.3f}%"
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
        cats += f'''<a class="cat" data-id="{r['id']}" href="{base}magaza.html?c={c}" style="--c:{r.get('bgl') or r.get('col_hex') or '#c59cf0'}" data-reveal>
      <span class="cat__n">{cnt} ürün</span>
      <span class="cat__spin" data-spin="{img(r['id'], 'spin')}" style="background-image:url({img(r['id'], 'still')});background-size:contain;background-position:center"><span class="cat__turn"></span></span>
      <span class="cat__txt"><span class="cat__t"><b>{E(t)}</b><span class="cat__l">{E(line)}</span></span><em>{icon('arrow', 20)}</em></span></a>'''
    marquee = ''.join(f'<span>{a} <em>{b}</em> {icon("snow", 18)}</span>' for a, b in MARQUEE)
    turn = by['freeze-dried-mango']
    body = f'''
<div class="annc"><p>{icon('truck', 18)} {FREE_SHIP} ₺ ve üzeri siparişlerde ücretsiz kargo</p></div>
<section class="hero" data-hero>
  <div class="hero__view">
    <div class="hero__stage" data-podium data-w="{PODIUM_W}" data-h="{PODIUM_H}" data-horizon="{PODIUM_HZ}">
      <img class="hero__bg" src="{base}img/site/hero-podium.webp" alt="" width="{PODIUM_W}" height="{PODIUM_H}" fetchpriority="high">
      <img class="hero__poster" src="{base}img/site/hero-packs.webp" alt="" width="{PODIUM_W}" height="{PODIUM_H}">
      <div class="hero__gl" data-gl aria-hidden="true"></div>
      <img class="hero__fg" src="{base}img/site/hero-fruit.webp" alt="" style="{fg_style}">
      {spots}
    </div>
  </div>
  <div class="hero__copy">
    <p class="hero__eye">Sadef Gıda · Aydın</p>
    <h1 class="hero__h">Dondurularak kurutulmuş, <em>gerçek meyve.</em></h1>
    <p class="hero__lead">Fruwy'nin çıtır meyveleri ve Melmond'un çikolatalı drajeleri Aydın'da üretiliyor.</p>
    <div class="hero__cta"><a class="btn hero__btn" href="{base}magaza.html">Mağazayı keşfet {icon('arrow', 18)}</a><a class="hero__link" href="{base}freeze-dry.html">Freeze dry nedir?</a></div>
    <p class="hero__hint">{icon('rotate', 16)} Paketlerin üzerine gelin, arkasını çevirin</p>
  </div>
</section>

<section class="sec brands brands--top">
  <div class="wrap brands__in">
    <a class="brand brand--fruwy" href="{base}magaza.html?marka=fruwy" data-reveal>
      <span class="brand__bg" style="background-image:url({img('freeze-dried-dilim-cilek', 'bg-s')})"></span>
      <img class="brand__logo" src="{base}img/site/fruwy-logo.png" alt="Fruwy" width="160" height="81" loading="lazy">
      <p class="brand__line">{BRAND['Fruwy']['line']}</p>
      <p>{BRAND['Fruwy']['text']}</p>
      <span class="brand__go">{len(fruwy)} ürünü incele {icon('arrow', 18)}</span>
      <img class="brand__img" src="{img('freeze-dried-dilim-cilek', 'still')}" alt="" loading="lazy">
      <img class="brand__img brand__img--2" src="{img('freeze-dried-mango-kova', 'still')}" alt="" loading="lazy">
    </a>
    <a class="brand brand--melmond" href="{base}magaza.html?marka=melmond" data-reveal>
      <span class="brand__bg" style="background-image:url({img('bitter-cikolatali-freeze-dried-cilek-draje', 'bg-s')})"></span>
      <img class="brand__logo" src="{base}img/site/melmond-logo.png" alt="Melmond" width="220" height="23" loading="lazy">
      <p class="brand__line">{BRAND['Melmond']['line']}</p>
      <p>{BRAND['Melmond']['text']}</p>
      <span class="brand__go">{len(melmond)} ürünü incele {icon('arrow', 18)}</span>
      <img class="brand__img" src="{img('bitter-cikolatali-freeze-dried-cilek-draje', 'still')}" alt="" loading="lazy">
      <img class="brand__img brand__img--2" src="{img('sutlu-cikolata-kaplamali-hindistan-cevizi-sekerlemesi', 'still')}" alt="" loading="lazy">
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
      <div class="v3d v3d--single" id="turn3d" data-id="{turn['id']}" role="img" aria-label="{E(turn['t'])} paketinin ön ve arka yüzü">
        <img class="v3d__fbimg" src="{img(turn['id'], 'still')}" alt="">
      </div>
      <div class="facebtns" role="group" aria-label="Paket yüzü">
        <button type="button" class="is-on" data-face="front">Ön yüz</button><button type="button" data-face="back">Arka yüz</button><button type="button" data-face="spin">{icon('rotate', 16)} 360°</button>
      </div>
    </div>
    <div class="turn__copy" data-reveal>
      <p class="eyebrow">Paketi çevirin</p>
      <h2 class="h2">Ne yediğinizi<br><em>arka yüzden okuyun.</em></h2>
      <p class="lead">Her ürün sayfasında paketi 3D olarak çevirebilirsiniz. Ön yüzde ürünü, arka yüzde paketin üzerinde yazan besin değerleri tablosunu, içindekileri ve saklama koşullarını görürsünüz.</p>
      <ul class="ticks">
        <li>{icon('check', 18)} Gerçek paket görselleriyle hazırlanmış ön ve arka yüz</li>
        <li>{icon('check', 18)} Sürükleyerek döndürün, tek dokunuşla arka yüze geçin</li>
        <li>{icon('check', 18)} Besin değerleri ayrıca ürün sayfasında görsel olarak yer alır</li>
      </ul>
      <a class="btn btn--primary" href="{base}urun/{turn['id']}.html">{E(turn['t'])} {icon('arrow', 18)}</a>
    </div>
  </div>
</section>

<section class="sec fd">
  <div class="wrap fd__in">
    <div class="fd__copy" data-reveal>
      <p class="eyebrow">Freeze dry</p>
      <h2 class="h2">Isı yok, su yok,<br><em>meyve olduğu gibi.</em></h2>
      <p class="lead">Dondurarak kurutmada meyve önce çok düşük sıcaklıkta dondurulur, ardından vakum ortamında içindeki su süblimasyonla uzaklaştırılır. Yüksek ısı kullanılmadığı için renk, tat ve besin değeri büyük ölçüde korunur.</p>
      <a class="btn btn--line" href="{base}freeze-dry.html">Süreci adım adım görün {icon('arrow', 18)}</a>
    </div>
    <ol class="steps">
      <li data-reveal><span class="steps__n">01</span>{icon('snow', 28)}<b>Dondurma</b><p>Taze meyve hasattan sonra çok düşük sıcaklıkta dondurulur.</p></li>
      <li data-reveal><span class="steps__n">02</span>{icon('drop', 28)}<b>Süblimasyon</b><p>Vakum altında buz, sıvıya dönmeden buhar olarak ayrılır.</p></li>
      <li data-reveal><span class="steps__n">03</span>{icon('leaf', 28)}<b>Çıtır meyve</b><p>Hafif, gevrek ve katkısız; besin değerinin %97'si korunur.</p></li>
    </ol>
  </div>
</section>

<section class="plant">
  <img class="plant__bg" src="{base}img/site/fab-tesis.webp" alt="Sadef Gıda'nın Aydın Köşk'teki üretim tesisi" loading="lazy">
  <div class="wrap plant__in">
    <div class="plant__card" data-reveal>
      <p class="eyebrow">Geleceğin fabrikası</p>
      <h2 class="h2">Temiz Gıda,<br><em>Sağlıklı Gelecek.</em></h2>
      <dl class="stats">
        <div><dt>112.000 m²</dt><dd>toplam tesis alanı</dd></div>
        <div><dt>60.000 m²</dt><dd>dondurularak kurutma</dd></div>
        <div><dt>İlk</dt><dd>GFSI 2020 JII uyumlu tesis</dd></div>
        <div><dt>İlk</dt><dd>PEF teknolojili freeze-dry tesisi</dd></div>
      </dl>
      <a class="btn btn--line" href="{base}hakkimizda.html">Sadef Gıda'yı tanıyın {icon('arrow', 18)}</a>
    </div>
  </div>
</section>

{rail(sets, base, 'Avantajlı paketler', 'Daha fazlası, daha uygun', f'{base}magaza.html?tag=paket', 'Tüm paketler')}
'''
    scripts = f'<script src="{base}js/vendor/three.min.js" defer></script>\n<script src="{base}js/viewer3d.js" defer></script>\n'
    return page('Sadef Gıda | Fruwy ve Melmond freeze dried meyve ve çikolata',
                'Dondurularak kurutulmuş %100 meyve (Fruwy) ve çikolatalı freeze dried drajeler (Melmond). 600 ₺ üzeri ücretsiz kargo, ısı korumalı teslimat.',
                base, '', body, scripts=scripts, cls='pg-home',
                extra_head=f'<link rel="preload" as="script" href="{base}js/vendor/three.min.js"><link rel="preload" as="image" href="{base}img/site/hero-podium.webp">')


# ------------------------------------------------------------------ mağaza
def shop(items, cols, base=''):
    cnt = lambda pred: sum(1 for i in items if pred(i))
    brand_f = ''.join(
        f'<label class="chk"><input type="checkbox" name="marka" value="{b.lower()}"><span>{b}</span><em>{cnt(lambda i, b=b: i["b"] == b)}</em></label>'
        for b in ('Fruwy', 'Melmond'))
    col_f = ''.join(
        f'<label class="chk"><input type="checkbox" name="c" value="{c}"><span>{E(COL_LABEL[c])}</span><em>{cnt(lambda i, c=c: c in i["col"])}</em></label>'
        for c in FILTER_COLS if cnt(lambda i, c=c: c in i['col']))
    tag_f = ''.join(
        f'<label class="chk"><input type="checkbox" name="tag" value="{t}"><span>{l}</span><em>{cnt(lambda i, t=t: t in tags_of(i))}</em></label>'
        for t, l in TAGS)
    cards = '\n'.join(card(it, base, lazy=n > 8) for n, it in enumerate(sorted(items, key=rank)))
    brand_heads = ''.join(f'''<div class="shead__brand" data-brand-head="{b.lower()}" hidden><img src="{base}img/site/{v['logo']}" alt="{b}" height="40"><p><b>{v['line']}</b> {v['text']}</p></div>''' for b, v in BRAND.items())
    first = pst_order(items)[0]
    body = showcase(first, items, base, shop=True) + f'''
<section class="shead shead--list" id="liste">
  <div class="wrap">
    <div class="shead__row">
      <div><p class="eyebrow">Liste görünümü</p><h2 class="h1 h1--sm" data-shop-title>Tüm ürünler</h2><p class="shead__count"><span data-shop-count>{len(items)}</span> ürün</p></div>
      {brand_heads}
    </div>
  </div>
</section>
<section class="shop wrap" id="shop">
  <aside class="filters" data-filters aria-label="Filtreler">
    <div class="filters__top"><h2>Filtrele</h2><button class="hdr__btn" type="button" data-filters-close aria-label="Filtreleri kapat">{icon('close')}</button></div>
    <div class="filters__body">
      <fieldset><legend>Marka</legend>{brand_f}</fieldset>
      <fieldset><legend>Kategori</legend>{col_f}</fieldset>
      <fieldset><legend>Öne çıkanlar</legend>{tag_f}</fieldset>
    </div>
    <div class="filters__foot"><button class="btn btn--line" type="button" data-clear>Temizle</button><button class="btn btn--primary" type="button" data-filters-close>Sonuçları gör</button></div>
  </aside>
  <div class="shop__main">
    <div class="toolbar">
      <button class="btn btn--line btn--sm toolbar__f" type="button" data-filters-open>{icon('filter', 18)} Filtrele</button>
      <label class="toolbar__q">{icon('search', 18)}<input type="search" placeholder="Ürünlerde ara" data-q aria-label="Ürünlerde ara"></label>
      <label class="toolbar__sort"><span>Sırala</span>
        <select data-sort aria-label="Sıralama">
          <option value="">Önerilen</option><option value="price-asc">Fiyat: düşükten yükseğe</option><option value="price-desc">Fiyat: yüksekten düşüğe</option>
          <option value="disc">En yüksek indirim</option><option value="new">En yeniler</option><option value="name">Ada göre (A–Z)</option>
        </select></label>
    </div>
    <div class="chips" data-chips></div>
    <div class="grid" data-grid>
{cards}
    </div>
    <div class="empty" data-empty hidden>{icon('search', 36)}<p>Bu seçimle eşleşen ürün bulunamadı.</p><button class="btn btn--line" type="button" data-clear>Filtreleri temizle</button></div>
  </div>
</section>
<div class="scrim" data-scrim hidden></div>
'''
    return page('Mağaza | Sadef Gıda — Fruwy ve Melmond ürünleri',
                'Freeze dried meyveler, kovalar, çikolatalı drajeler, meyve şeritleri ve avantajlı paketler. Tüm Fruwy ve Melmond ürünleri.',
                base, 'magaza.html', body, active='magaza.html', cls='pg-shop pg-solid',
                scripts=f'<script src="{base}js/pst-data.js"></script>\n<script src="{base}js/vendor/three.min.js" defer></script>\n<script src="{base}js/viewer3d.js" defer></script>',
                extra_head=f'<link rel="preload" as="image" href="{base}img/p/{first["id"]}/bg.webp">')


# ------------------------------------------------------------------ ürün sayfası
def related(it, items):
    pool = [i for i in items if i['id'] != it['id']]
    score = lambda i: ((i['b'] == it['b']) * 3 + bool(i['fruit'] and i['fruit'] == it['fruit']) * 2 + (i['k'] == it['k']) * 1
                       + ('cok-satan' in i['tg']) * 0.5)
    return sorted(pool, key=lambda i: (-score(i), i['t']))[:4]


# ürün sergisi (Genç Anadolu düzeni): gruplar ve sıralama
PST_GROUPS = [('tum', 'Tümü'), ('fruwy', 'Fruwy meyve'), ('kova', 'Kovalar'), ('draje', 'Melmond draje'), ('stick', 'Stick'), ('set', 'Paketler')]


def pst_group(it):
    if it['k'] == 'set':
        return 'set'
    if it['k'] in ('kova', 'stick'):
        return it['k']
    return 'draje' if it['b'] == 'Melmond' else 'fruwy'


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
    if it['k'] == 'set':
        c3 = 'Avantajlı fiyat'
    elif it['b'] == 'Fruwy':
        c3 = '%100 meyve'
    else:
        c3 = 'Çikolata kaplı' if 'ikolat' in it['t'] else 'Meyveli'
    out = [it['b'], kind_label(it), c3]
    return [x for k, x in enumerate(out) if x and x not in out[:k]]


def pst_item(it, base):
    d = disc(it)
    return {
        'id': it['id'], 't': it['t'], 'g': pst_group(it), 'k': it['k'], 'b': it['b'],
        'eye': f"{it['b']} · {kind_label(it)}", 'lead': short_lead(it), 'facts': pst_chips(it),
        'f': [it['b'].lower()] + list(it['col']) + tags_of(it),
        'p': money(it['p']), 'c': money(it['c']) if d else '', 'd': d, 'av': it['av'], 'v': it['v'],
        'bgl': it.get('bgl') or '#c59cf0', 'bgc': it.get('bgc') or '#21152c', 'd3': has3d(it),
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
    """Ürün detayı: paketin içindeki meyveyi gösteren video sütunu ve ürünün öne çıkan özellikleri."""
    pid = it['id']
    fr = (it['fruit'] or '').strip()
    fs = fruit_slug(it)
    vid = f'img/fruit/{fs}.mp4' if fs and os.path.exists(os.path.join(ROOT, 'img', 'fruit', f'{fs}.mp4')) else ''
    # video yoksa: paketin içindeki meyveyi gösteren ürün fotoğrafı (Fruwy'de genelde 2. fotoğraf), yoksa ilk fotoğraf
    ph = 1 if it['n'] > 1 else 0
    poster = f'{base}img/p/{pid}/{ph}.webp'
    if vid:
        media = (f'<video class="pin__video" muted loop playsinline preload="none" poster="{poster}" data-video="{base}{vid}" aria-label="{E(fr)} yakın çekim"></video>')
    else:
        media = f'<div class="pin__kb" aria-hidden="true"><img src="{poster}" alt="" loading="lazy"></div>'
    fruit_tr = tr_lower(fr) if fr else ''
    if it['k'] == 'set':
        head = 'Paketin <em>içinde</em> neler var?'
        ticks = [('Avantajlı fiyat', 'Ürünleri tek tek almaktan daha uygun.'), ('Karışık lezzetler', 'Farklı meyveleri ve çeşitleri bir arada deneyin.'),
                 ('Hediyelik', 'Sevdiklerinize göndermek için hazır bir paket.'), ('Aydın’da üretilir', 'Sadef Gıda’nın Köşk tesisinde, freeze dry hatlarında.')]
    elif it['b'] == 'Fruwy':
        word = 'sebze' if 'sebze' in fruit_tr else 'meyve'
        head = f'Paketin içinde <em>sadece {E(fruit_tr) if fruit_tr else word}.</em>'
        ticks = [(f'Sadece {word}', f'İçinde {word}den başka bir şey yok; katkı maddesi, koruyucu ve renklendirici içermez.'),
                 ('Şeker ilavesiz', f'Tatlılığı {word}nin kendi şekerinden gelir.' if word == 'meyve' else 'Şeker eklenmez; doğal tadı korunur.'),
                 ('Rengi ve aroması korunur', 'Dondurarak kurutmada ısıl işlem yoktur; renk, aroma ve besin değeri korunur.'),
                 ('Hafif ve çıtır', 'Suyu alındığı için hafiftir; çantada, ofiste ve yolda kolayca tüketilir.')]
    else:
        coat = 'bitter' if 'itter' in it['t'] else ('beyaz' if 'eyaz' in it['t'] else 'sütlü')
        head = f'Gerçek {E(fruit_tr) if fruit_tr else "meyve"}, <em>{coat} çikolata.</em>'
        ticks = [('Gerçek meyve', 'Çikolatanın altında freeze dry yöntemiyle kurutulmuş gerçek meyve var.'),
                 (f'{coat.capitalize()} çikolata kaplama', 'Meyvenin ekşimsi tadı çikolatanın yumuşaklığıyla dengelenir.'),
                 ('Çıtır doku', 'Isırınca çikolata erir, içindeki meyve çıtır çıtır dağılır.'),
                 ('Aydın’da üretilir', 'Sadef Gıda’nın Köşk tesisinde üretilir ve paketlenir.')]
    desc = (it['d'] or [''])[0]
    m = re.search(r'^(.{30,320}?[.!])(\s|$)', desc)
    lead = m.group(1) if m else short_lead(it)
    tick_html = ''.join(f'<li>{icon("check", 18)}<span><b>{E(a)}</b>{E(b_)}</span></li>' for a, b_ in ticks)
    label = f'Freeze dried {fruit_tr}' if fruit_tr else it['t']
    return f'''<section class="pin" style="--c:{it.get('bgl') or '#c59cf0'}">
  <div class="wrap pin__in">
    <figure class="pin__media" data-pin>
      {media}
      <figcaption class="pin__cap"><span class="pin__live"><i></i>Paketin içinden</span><b>{E(label)}</b></figcaption>
      <img class="pin__pack" src="{thumb(it, base)}" alt="" loading="lazy">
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
    trail = [('Mağaza', None)] if shop else [('Mağaza', f'{base}magaza.html'), (it['b'], f'{base}magaza.html?marka={it["b"].lower()}')]
    tag = 'h2' if shop else 'h1'
    more = f'{L}{pid}.html' if shop else '#detay'
    return f'''
<section class="pst{'' if has3d(it) else ' is-photo'}" id="pdp" data-pid="{pid}" data-link="{L}"{' data-shop' if shop else ''} style="--c:{P['bgl']};--cd:{P['bgc']}" aria-label="Ürün sergisi">
  {'<h1 class="sr-only">Mağaza — Fruwy ve Melmond ürünleri</h1>' if shop else ''}
  <div class="pst__bg" aria-hidden="true"><span class="pst__bgl is-on" style="background-image:url({img('bg')})"></span><span class="pst__bgl"></span></div>
  <div class="pst__view">
    <div class="v3d v3d--single pst__gl" id="p3d" data-id="{pid if has3d(it) else ''}" role="img" aria-label="Paketin 3D görünümü: sürükleyerek çevirin">{stage3d}</div>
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
    <div class="pst__links"><a href="{more}" data-more>Ürün detayı {icon('arrow', 16)}</a><a data-buynow href="{SHOP}/cart/{it['v']}:1" rel="noopener">Hemen satın al {icon('arrow', 16)}</a></div>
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
                   'url': canon_url or f'{SHOP}/products/{it["handle"]}'},
    }
    body = showcase(it, items, base) + f'''
<div id="detay" data-detail>
{inside(it, base)}
<section class="sec sec--tight pinfo">
  <div class="wrap pmore">
    <div>
      <p class="eyebrow">Ürün bilgisi</p><h2 class="h2">Açıklama ve <em>besin değerleri</em></h2>
      <div class="pgal">{gallery}</div>
      <ul class="assure">
        <li>{icon('truck', 20)}<span><b>{FREE_SHIP} ₺ üzeri ücretsiz kargo</b> Hızlı ve ısı korumalı teslimat</span></li>
        <li>{icon('shield', 20)}<span><b>Güvenli ödeme</b> shop.sadefgida.com Shopify ödeme sayfası</span></li>
      </ul>
    </div>
    <div class="accs">
      <details class="acc" open><summary>Ürün açıklaması{icon('plus', 18)}</summary><div class="acc__body">{desc_html}</div></details>
      {nut}
      <details class="acc"><summary>Teslimat ve iade{icon('plus', 18)}</summary><div class="acc__body">
        <p>Siparişleriniz ısı korumalı ambalajla hızlıca kargoya verilir. {FREE_SHIP} ₺ ve üzeri siparişlerde kargo ücretsizdir.</p>
        <p>İptal ve iade koşulları için <a href="{SHOP}/pages/iptal-ve-iade-sartlari" rel="noopener">İptal ve İade Şartları</a> sayfasına göz atabilirsiniz. Sorularınız için {CONTACT['tel']} veya <a href="mailto:{CONTACT['mail']}">{CONTACT['mail']}</a>.</p>
      </div></details>
    </div>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="sec__head"><div><p class="eyebrow">Bunları da sevebilirsiniz</p><h2 class="h2">Benzer ürünler</h2></div><a class="more" href="{base}magaza.html?marka={it['b'].lower()}">{it['b']} ürünleri {icon('arrow', 18)}</a></div>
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
    title = f'{it["t"]} | {it["b"]} — Sadef Gıda'
    meta = (P['lead'] or it['t'])[:155]
    return page(title, meta, base, f'urun/{pid}.html', body, extra_head=f'<script type="application/ld+json">{ldj}</script><link rel="preload" as="image" href="{img("bg")}">',
                scripts=scripts, og_img=f'{base}img/p/{pid}/0.webp', cls='pg-product pg-solid')


# ------------------------------------------------------------------ kurumsal
def about(base=''):
    firsts = [
        ('shield', 'GFSI 2020 JII standartlarına uygun ilk tesis.'),
        ('factory', 'Avrupa Hijyenik Mühendislik ve Tasarım Grubu (EHEDG) üyesi.'),
        ('sun', 'Güneş panelleri aracılığıyla yenilenebilir enerji ile çalışan bir tesis.'),
        ('bolt', 'Dondurularak kurutulmuş sektöründe PEF (Darbeli Elektrik Alanı) teknolojisi kullanılan ilk üretim tesisi.'),
        ('check', 'EHEDG ve tedarikçileri ile inşaat firmalarının iş birliği içinde olduğu dünyanın ilk üretim tesisi.'),
        ('lab', 'Tesis bünyesinde kurulu akredite bir laboratuvar ve AR-GE laboratuvarı.'),
    ]
    fl = ''.join(f'<li data-reveal>{icon(i, 26)}<p>{E(t)}</p></li>' for i, t in firsts)
    body = f'''
<section class="phero">
  <img class="phero__bg" src="{base}img/site/fab-tesis.webp" alt="Sadef Gıda üretim tesisi, Köşk / Aydın">
  <div class="wrap phero__in">
    {crumbs(base, [('Hakkımızda', None)])}
    <p class="eyebrow eyebrow--gold">Sadef Gıda</p>
    <h1 class="h1">Geleceğin Gıdasına<br><em>Sağlıklı Yolculuk</em></h1>
  </div>
</section>
<section class="sec">
  <div class="wrap split">
    <div data-reveal>
      <p class="eyebrow">Hakkımızda</p>
      <h2 class="h2">Freeze-dried ürünlerin<br>“geleceğin gıdası” olduğuna inanıyoruz.</h2>
    </div>
    <div class="prose" data-reveal>
      <p>Sadef Gıda olarak, Freeze-Dried (Dondurularak Kurutulmuş) ürünlerin "geleceğin gıdası" olduğuna inanıyoruz. Bu vizyon doğrultusunda, Türkiye ve Avrupa'nın en büyük yatırımlarından birini hayata geçirerek, küresel pazarda sektörün önde gelen üreticileri arasında yer aldık.</p>
      <p>Temel ilkemiz olan "Temiz Gıda, Sağlıklı Gelecek" anlayışımız, son teknolojinin kullanıldığı yüksek kapasiteli üretim hatlarımız, deneyimli ekibimiz ve sürdürülebilir tarım uygulamalarımızla kaliteyi sürekli ön planda tutuyoruz.</p>
      <p>Uzun vadeli iş birliği ve çözüm ortaklığı hedefimiz kapsamında, müşterilerimize her adımda güvenilirlik, kalite ve mükemmeliyet sağlama taahhüdümüzü devam ettiriyoruz.</p>
    </div>
  </div>
</section>
<section class="band">
  <div class="wrap band__in">
    <div data-reveal><b>112.000 m²</b><span>Aydın'daki üretim tesisi</span></div>
    <div data-reveal><b>60.000 m²</b><span>dondurularak kurutulmuş ürün üretimi</span></div>
    <div data-reveal><b>IQF</b><span>ile tam entegre üretim hatları</span></div>
    <div data-reveal><b>AR-GE</b><span>akredite laboratuvar, tesis bünyesinde</span></div>
  </div>
</section>
<section class="sec">
  <div class="wrap split split--img">
    <figure class="frame" data-reveal><img src="{base}img/site/fab-uretim.webp" alt="Freeze-dry hattında dondurularak kurutulmuş çilek" loading="lazy"></figure>
    <div data-reveal>
      <p class="eyebrow">Tesisimiz</p>
      <h2 class="h2">Dondurularak kurutma üretimi, geleceğin fabrikasında yeniden tanımlanıyor.</h2>
      <ul class="firsts">{fl}</ul>
    </div>
  </div>
</section>
<section class="sec sec--tint">
  <div class="wrap">
    <div class="vm">
      <article data-reveal><p class="eyebrow">Vizyonumuz</p><p>Vizyonumuz, dünyanın en büyük freeze dryer kapasitesine sahip olarak dünya ekonomisinde tanınan, güvenilir ve kaliteli bir gıda şirketi olmaktır. Kaynakları en iyi biçimde kullanıp, en uygun şartlarda ve zamanında en doğru izlenebilirlik altyapısı ile çözüm ortaklarımıza doğru hizmeti sunarak, freeze dryer gıda üretiminde dünya ölçeğinde kabul gören bir marka haline gelmektir.</p></article>
      <article data-reveal><p class="eyebrow">Misyonumuz</p><p>Misyonumuz, firmamız bütün üretim süreçlerinde izlenebilirlik ve toplam kalite bilincini hakim kılarak tedarik sağladığımız çözüm ortaklarımızın beklentilerinin üzerinde ürün ve hizmet sağlamayı kendine ilke edinmiştir.</p></article>
    </div>
    <div class="pillars">
      <article data-reveal>{icon('cube', 28)}<h3>Vizyon ve Teknoloji Odaklı</h3><p>Yeni nesil freeze-dryer üretim hatlarımız ve entegre IQF sistemlerimizle, freeze-dried ürünlerde teknolojiyi odağımıza alıyor; küresel ölçekte öncü bir üretim vizyonuyla ilerliyoruz.</p></article>
      <article data-reveal>{icon('leaf', 28)}<h3>Kaynak ve Güven Odaklı</h3><p>Sürdürülebilir tarım uygulamaları ve yüksek kalite standartlarımızla, hammaddeden nihai ürüne kadar her aşamada güvenilir ve izlenebilir üretim anlayışını benimsiyoruz.</p></article>
      <article data-reveal>{icon('factory', 28)}<h3>Verimlilik ve Çözüm Odaklı</h3><p>Yüksek kapasiteli üretim altyapımız ve deneyimli ekibimiz sayesinde, maksimum verimlilikle kesintisiz üretim sağlıyor; uzun vadeli iş ortaklıkları için çözüm odaklı yaklaşımlar sunuyoruz.</p></article>
    </div>
  </div>
</section>
<section class="sec">
  <div class="wrap gallery">
    <img src="{base}img/site/fab-tepsi.webp" alt="Freeze-dry tepsilerinde çilekler" loading="lazy" data-reveal>
    <img src="{base}img/site/meyve-kase.webp" alt="Kasede dondurularak kurutulmuş çilek" loading="lazy" data-reveal>
    <img src="{base}img/site/meyve-3.webp" alt="Dondurularak kurutulmuş meyveler" loading="lazy" data-reveal>
  </div>
</section>
{brands_cta(base)}
'''
    return page('Hakkımızda | Sadef Gıda', 'Sadef Gıda: Aydın Köşk\'te 112.000 m² alanda freeze-dried (dondurularak kurutulmuş) gıda üretimi. Temiz Gıda, Sağlıklı Gelecek.',
                base, 'hakkimizda.html', body, active='hakkimizda.html', cls='pg-about')


def brands_cta(base):
    return f'''<section class="sec">
  <div class="wrap"><div class="cta">
    <div data-reveal><p class="eyebrow">Markalarımız</p><h2 class="h2">Fruwy ve Melmond ile tanışın.</h2></div>
    <div class="cta__btns" data-reveal>
      <a class="btn btn--primary" href="{base}magaza.html?marka=fruwy">Fruwy ürünleri {icon('arrow', 18)}</a>
      <a class="btn btn--line" href="{base}magaza.html?marka=melmond">Melmond ürünleri {icon('arrow', 18)}</a>
    </div>
  </div></div>
</section>'''


def freeze(items, base=''):
    adv = [('leaf', 'Yüksek besin değeri korunumu'), ('drop', 'Doğal aroma ve lezzet'), ('shield', 'Uzun raf ömrü'),
           ('check', 'Katkı maddesi ve koruyucu içermez'), ('snow', 'Hafif ve gevrek yapı'), ('rotate', 'Su ile kolay rehidratasyon')]
    advh = ''.join(f'<li data-reveal>{icon(i, 26)}<span>{t}</span></li>' for i, t in adv)
    rows = [('Isı kullanımı', 'Çok düşük', 'Yüksek'), ('Besin değeri', 'Çok yüksek', 'Düşük'), ('Aroma', 'Korunur', 'Kaybolabilir'),
            ('Raf ömrü', 'Uzun', 'Orta'), ('Katkı maddesi', 'Gerekmez', 'Gerekebilir')]
    rowh = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td></tr>' for a, b, c in rows)
    picks = [i for i in sorted(items, key=rank) if i['b'] == 'Fruwy' and i['k'] == 'pouch'][:4]
    body = f'''
<section class="phero phero--light">
  <img class="phero__bg" src="{base}img/site/fab-tepsi.webp" alt="">
  <div class="wrap phero__in">
    {crumbs(base, [('Freeze Dry Nedir?', None)])}
    <p class="eyebrow eyebrow--gold">Dondurarak kurutma</p>
    <h1 class="h1">Freeze Dry Nedir?</h1>
    <p class="lead">Meyve, sebze ve diğer gıdaları besin değeri, aroma ve doğal yapısı korunarak uzun süre saklanabilir hale getiren, en gelişmiş kurutma yöntemlerinden biri.</p>
  </div>
</section>
<section class="sec">
  <div class="wrap split">
    <div data-reveal><p class="eyebrow">Yöntem</p><h2 class="h2">Önce dondurulur,<br><em>sonra su buz halinden uçar.</em></h2></div>
    <div class="prose" data-reveal>
      <p>Freeze dry, yani dondurarak kurutma, gıda sektöründe kullanılan en gelişmiş kurutma yöntemlerinden biridir. Bu teknoloji sayesinde meyve, sebze ve diğer gıdalar; besin değerleri, aroma ve doğal yapıları korunarak uzun süre saklanabilir.</p>
      <p>Bu yöntemde ürünler önce çok düşük sıcaklıklarda dondurulur, ardından vakum ortamında içerdikleri su <b>süblimasyon</b> yoluyla uzaklaştırılır. Ürünler yüksek ısıya maruz kalmadığı için <b>renk, tat ve besin değeri büyük ölçüde korunur.</b> Geleneksel kurutma yöntemlerine kıyasla çok daha yüksek kalite sunar.</p>
    </div>
  </div>
  <div class="wrap">
    <ol class="steps steps--4">
      <li data-reveal><span class="steps__n">01</span>{icon('leaf', 28)}<b>Taze ürün</b><p>Meyve ve sebzeler ayıklanır, yıkanır ve doğranır.</p></li>
      <li data-reveal><span class="steps__n">02</span>{icon('snow', 28)}<b>Dondurma</b><p>Ürünler çok düşük sıcaklıklarda dondurulur.</p></li>
      <li data-reveal><span class="steps__n">03</span>{icon('drop', 28)}<b>Vakum ve süblimasyon</b><p>Vakum ortamında buz, sıvıya dönüşmeden buhar olarak uzaklaşır.</p></li>
      <li data-reveal><span class="steps__n">04</span>{icon('check', 28)}<b>Çıtır sonuç</b><p>Renk, tat ve besin değeri korunmuş, hafif ve gevrek ürün.</p></li>
    </ol>
  </div>
</section>
<section class="sec sec--tint">
  <div class="wrap split">
    <div data-reveal>
      <p class="eyebrow">Avantajlar</p><h2 class="h2">Freeze dry ürünlerin avantajları</h2>
      <p class="lead">Bu özellikler sayesinde freeze dry ürünler, premium ve sağlıklı gıda kategorisinde yer alır.</p>
    </div>
    <ul class="adv">{advh}</ul>
  </div>
</section>
<section class="sec">
  <div class="wrap split">
    <div data-reveal>
      <p class="eyebrow">Karşılaştırma</p><h2 class="h2">Freeze dry ve geleneksel kurutma</h2>
      <p class="lead">Freeze dry ürünler, besin değeri en yüksek kurutulmuş gıdalar arasında yer alır. Isıya maruz kalmadan üretildikleri için vitamin ve mineral kaybı minimum seviyededir.</p>
    </div>
    <div class="tablewrap" data-reveal><table class="cmp">
      <thead><tr><th scope="col">Özellik</th><th scope="col">Freeze dry</th><th scope="col">Geleneksel kurutma</th></tr></thead>
      <tbody>{rowh}</tbody></table></div>
  </div>
</section>
<section class="sec sec--tint">
  <div class="wrap split">
    <div data-reveal><p class="eyebrow">Neler kurutulur?</p><h2 class="h2">Freeze dry ile kurutulan ürünler</h2></div>
    <div class="prose" data-reveal>
      <h3>Meyveler</h3><p>Çilek, ahududu, böğürtlen, muz, elma, ananas, mango, ejder meyvesi, yaban mersini, incir, trabzon hurması, kayısı, portakal, mandalina ve şeftali.</p>
      <h3>Sebzeler</h3><p>Bezelye, mısır ve havuç.</p>
      <h3>Diğer ürünler</h3><p>Et ve tavuk ürünleri, kahve, süt ve süt ürünleri, çikolata kaplı freeze dry meyveler.</p>
      <p class="muted">Kaynak: Sadef Gıda, “Freeze Dry Nedir? Dondurarak Kurutma Teknolojisi ve Avantajları”, 25 Mart 2026.</p>
    </div>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="sec__head"><div><p class="eyebrow">Deneyin</p><h2 class="h2">Fruwy ile freeze dry meyve</h2></div><a class="more" href="{base}magaza.html?marka=fruwy">Tüm Fruwy ürünleri {icon('arrow', 18)}</a></div>
    <div class="grid grid--4">{''.join(card(i, base) for i in picks)}</div>
  </div>
</section>
'''
    return page('Freeze Dry Nedir? Dondurarak kurutma | Sadef Gıda',
                'Freeze dry (dondurarak kurutma) nasıl yapılır, avantajları nelerdir, geleneksel kurutmadan farkı ne? Sadef Gıda anlatıyor.',
                base, 'freeze-dry.html', body, active='freeze-dry.html', cls='pg-fd')


def contact(base=''):
    body = f'''
<section class="shead">
  <div class="wrap">
    {crumbs(base, [('İletişim', None)])}
    <h1 class="h1 h1--sm">İletişime geçin</h1>
    <p class="lead">Sizden haber almaktan mutluluk duyarız. Sorunuz, siparişiniz ya da fikirleriniz için formu kullanabilir veya doğrudan bize ulaşabilirsiniz.</p>
  </div>
</section>
<section class="sec sec--tight">
  <div class="wrap contact">
    <div class="contact__cards">
      <a class="ccard" href="{CONTACT['tel_href']}">{icon('phone', 26)}<span>Telefon</span><b>{CONTACT['tel']}</b></a>
      <a class="ccard" href="mailto:{CONTACT['mail']}">{icon('mail', 26)}<span>E-posta</span><b>{CONTACT['mail']}</b></a>
      <a class="ccard" href="{CONTACT['map']}" target="_blank" rel="noopener">{icon('pin', 26)}<span>Adres</span><b>{CONTACT['addr']}</b><em>Haritada aç {icon('arrow', 16)}</em></a>
      <figure class="frame"><img src="{base}img/site/fab-tesis.webp" alt="Sadef Gıda tesisi" loading="lazy"></figure>
    </div>
    <form class="cform" action="{SHOP}/contact#contact_form" method="post" accept-charset="UTF-8">
      <input type="hidden" name="form_type" value="contact"><input type="hidden" name="utf8" value="✓">
      <h2 class="h3">Bize yazın</h2>
      <div class="cform__row">
        <label>Adınız<input name="contact[name]" autocomplete="name" required></label>
        <label>Telefon<input name="contact[phone]" type="tel" autocomplete="tel"></label>
      </div>
      <label>E-posta<input name="contact[email]" type="email" autocomplete="email" required></label>
      <label>Konu
        <select name="contact[konu]"><option>Sipariş ve kargo</option><option>Ürün bilgisi</option><option>İade ve değişim</option><option>Kurumsal / toptan</option><option>Diğer</option></select></label>
      <label>Mesajınız<textarea name="contact[body]" rows="6" required></textarea></label>
      <label class="chk chk--inline"><input type="checkbox" required><span>Kişisel verilerimin <a href="{SHOP}/pages/kisisel-verilerin-korunmasi-kvkk-aydinlatma-metni" rel="noopener" target="_blank">KVKK Aydınlatma Metni</a> kapsamında işlenmesini kabul ediyorum.</span></label>
      <button class="btn btn--primary" type="submit">Mesajı gönder {icon('arrow', 18)}</button>
      <p class="muted small">Form, Sadef Gıda mağazasının (shop.sadefgida.com) iletişim altyapısı üzerinden iletilir.</p>
    </form>
  </div>
</section>
'''
    return page('İletişim | Sadef Gıda', f'Sadef Gıda iletişim: {CONTACT["tel"]}, {CONTACT["mail"]}, {CONTACT["addr"]}.',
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
    return page('Sayfa bulunamadı | Sadef Gıda', 'Aradığınız sayfa bulunamadı.', base, '404.html', body, cls='pg-404')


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
    out('freeze-dry.html', freeze(items))
    out('iletisim.html', contact())
    out('404.html', notfound(items, '/' if SITE_URL else ''))
    for it in items:
        out(f'urun/{it["id"]}.html', product(it, items))
    out('js/pst-data.js', pst_data_js(items))
    robots = 'User-agent: *\nAllow: /\n'
    if SITE_URL:
        urls = ['', 'magaza.html', 'hakkimizda.html', 'freeze-dry.html', 'iletisim.html'] + [f'urun/{i["id"]}.html' for i in items]
        sm = ''.join(f'<url><loc>{SITE_URL}/{u}</loc></url>' for u in urls)
        out('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
        robots += f'Sitemap: {SITE_URL}/sitemap.xml\n'
    out('robots.txt', robots)
    print(f'sayfalar: 6 + {len(items)} ürün sayfası yazıldı')
