"""
Drynex mağaza sitesi (tasarım önizlemesi) — HTML sayfa üretimi.

build.py tarafından çağrılır (python3 tools/build.py --pages). Anasayfa tam ekran bölümlerden
oluşur (js/fp.js); diğer sayfalar normal kaydırmalıdır. Ürün kartları ve ürün sayfaları
arama motorları için tam içerikle gelir, JavaScript yalnızca sepet, filtre ve 3D'yi ekler.

Yayın adresi belli olduğunda: SITE_URL=https://www.ornek.com python3 tools/build.py --pages
"""
import datetime
import html
import json
from html import unescape as html_unescape
from html.parser import HTMLParser
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SHOP = ''   # önizleme: sepet demo modunda çalışır
SITE_URL = os.environ.get('SITE_URL', '').rstrip('/')
E = html.escape
YEAR = datetime.date.today().year
FREE_SHIP = 450
BRAND_NAME = 'Drynex'

CONTACT = {
    'wa': '0533 469 92 47', 'wa_href': 'https://wa.me/905334699247',
    'tel': '0533 469 92 47', 'tel_href': 'tel:+905334699247',
    'web': 'drynex.com.tr', 'web_href': 'https://drynex.com.tr/',
}
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('KVKK aydınlatma metni', '#'), ('İade ve değişim', '#')]

# Kategori kutuları: koleksiyon, başlık, (kullanılmıyor), kısa açıklama
CATEGORIES = [
    ('meyveler', 'Tekli paketler', '', 'Çilek, mango, elma ve muz; 20 gramlık paketlerde.'),
    ('paketler', '5’li ve 10’lu', '', 'Sevdiğiniz meyveden avantajlı çoklu paket.'),
    ('setler', 'Karışık setler', '', '3, 4 ve 5 meyvelik setler; her biri ayrı paket.'),
]
FILTER_COLS = ['meyveler', 'paketler', 'setler']
COL_LABEL = {'meyveler': 'Tekli paketler', 'paketler': '5’li ve 10’lu paketler', 'setler': 'Karışık setler'}
TAGS = [('cok-satan', 'Çok satan'), ('yeni', 'Yeni'), ('indirim', 'İndirimli'), ('avantajli', 'Avantajlı')]
FRUIT_ORDER = ['cilek', 'mango', 'elma', 'muz', 'portakal']
FRUITS = {
    'cilek': ('Çilek', '#e2394e', '#7d1022'), 'mango': ('Mango', '#f39a1d', '#7a3f05'), 'elma': ('Elma', '#d8443d', '#6e1a16'),
    'muz': ('Muz', '#f2c230', '#6d4d05'), 'portakal': ('Portakal', '#f47a1f', '#7a3203'),
}

def bslug(b):
    return b.lower().replace(' ', '-')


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
    return it.get('kl') or 'Paket'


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
    return list(dict.fromkeys(t))


def rank(it):
    colo = {c: k for k, c in enumerate(FILTER_COLS)}
    fo = FRUIT_ORDER.index(it.get('fk')) if it.get('fk') in FRUIT_ORDER else 9
    return (colo.get((it['col'] or ['x'])[0], 9), 0 if 'cok-satan' in it['tg'] else 1, -(it.get('qty') or 1) if it['k'] == 'set' else (it.get('qty') or 1), fo, it['t'])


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
        'wa': '<path d="M4 20l1.3-4A8 8 0 1 1 8 18.7z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1-1.5-2-1-1 .8a4 4 0 0 1-1.8-1.8l.8-1-1-2z"/>',
        'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
        'walk': '<circle cx="13" cy="4.5" r="1.7"/><path d="M9 21l2.5-6.5L14 17v4M8 11l3-3 3 2 2.5 1M11 8l-1.5 6"/>',
        'car': '<path d="M4 16v-4l2-5h12l2 5v4z"/><circle cx="7.5" cy="16.5" r="1.6"/><circle cx="16.5" cy="16.5" r="1.6"/><path d="M4 12h16"/>',
        'case': '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5h6v2M3 12h18"/>',
        'dumbbell': '<path d="M6 7v10M18 7v10M3 10v4M21 10v4M6 12h12"/>',
        'film': '<rect x="3" y="5" width="18" height="15" rx="2"/><path d="M3 9h18M8 5l-2 4M13 5l-2 4M18 5l-2 4"/>',
        'school': '<path d="M3 9l9-5 9 5-9 5z"/><path d="M7 11v5c3 2.5 7 2.5 10 0v-5"/>',
        'insta': '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".9"/>',
    }
    return (f'<svg class="i" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[name]}</svg>')


# ------------------------------------------------------------------ iskelet
NAV = [('magaza.html', 'Mağaza'), ('magaza.html?c=meyveler', 'Meyveler'), ('magaza.html?c=setler', 'Setler'),
       ('freeze-dry.html', 'Freeze Dry'), ('iletisim.html', 'İletişim')]
NAV_FR = ['cilek', 'mango', 'elma', 'muz', 'portakal']


def head(title, desc, base, path, extra='', og_img=None):
    canon = f'<link rel="canonical" href="{SITE_URL}/{path}">' if SITE_URL else ''
    ogi = og_img or f'{base}img/site/okulda.webp'
    return f'''<!doctype html>
<html lang="tr" data-base="{base}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script>document.documentElement.classList.add('js')</script>
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#17224f">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Drynex">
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
    # her menü öğesinin bir meyvesi var: üzerine gelince yazının yanında belirir (Antebella menüsündeki gibi)
    links = ''.join(
        f'<a href="{base}{h}"{" aria-current=page" if active == h else ""}><img class="hdr__fr" src="{base}img/site/fr-{fr}.webp" alt="" width="34" height="34" loading="lazy"><span>{t}</span></a>'
        for (h, t), fr in zip(NAV, NAV_FR))
    mlinks = ''.join(f'<a href="{base}{h}">{t}</a>' for h, t in NAV)
    return f'''<a class="skip" href="#main">İçeriğe geç</a>
<header class="hdr" data-hdr>
  <div class="wrap"><div class="hdr__in">
    <button class="hdr__btn hdr__burger" type="button" data-menu aria-label="Menüyü aç">{icon('menu')}</button>
    <a class="hdr__logo" href="{base}index.html" aria-label="Drynex anasayfa"><img src="{base}img/site/drynex-logo-w.webp" alt="Drynex" width="150" height="38"><img class="hdr__logo-d" src="{base}img/site/drynex-logo.webp" alt="" width="150" height="38"></a>
    <nav class="hdr__nav" aria-label="Ana menü">{links}</nav>
    <div class="hdr__act">
      <button class="hdr__btn" type="button" data-search aria-label="Ürün ara">{icon('search')}</button>
      <button class="hdr__btn hdr__cart" type="button" data-cart aria-label="Sepeti aç">{icon('bag')}<span class="hdr__cart-t">Sepet</span><span class="hdr__count" data-count hidden>0</span></button>
    </div>
  </div></div>
</header>
<div class="mnav" data-mnav hidden>
  <div class="mnav__panel" role="dialog" aria-modal="true" aria-label="Menü">
    <div class="mnav__top"><img src="{base}img/site/drynex-logo.webp" alt="Drynex" width="130" height="33"><button class="hdr__btn" type="button" data-close aria-label="Kapat">{icon('close')}</button></div>
    <nav>{mlinks}</nav>
    <div class="mnav__foot"><a href="{CONTACT['wa_href']}" target="_blank" rel="noopener">{icon('wa', 18)} WhatsApp {CONTACT['wa']}</a><a href="{CONTACT['web_href']}" target="_blank" rel="noopener">{icon('globe', 18)} {CONTACT['web']}</a></div>
  </div>
</div>
<div class="search" data-search-panel hidden>
  <div class="search__panel" role="dialog" aria-modal="true" aria-label="Ürün ara">
    <form class="search__form" action="{base}magaza.html" role="search">
      {icon('search')}
      <input type="search" name="q" placeholder="Çilek, mango, set…" autocomplete="off" aria-label="Ürün ara" data-search-input>
      <button class="hdr__btn" type="button" data-close aria-label="Kapat">{icon('close')}</button>
    </form>
    <div class="search__res" data-search-res></div>
    <div class="search__pop"><span>Sık arananlar:</span>
      <a href="{base}magaza.html?q=%C3%A7ilek">Çilek</a><a href="{base}magaza.html?q=mango">Mango</a><a href="{base}magaza.html?q=portakal">Portakal</a><a href="{base}magaza.html?c=paketler">5’li paket</a><a href="{base}magaza.html?c=setler">Setler</a>
    </div>
  </div>
</div>
'''


def tail(base, scripts=''):
    """Sepet paneli, bildirim ve betikler (tam ekran anasayfa da kullanır)."""
    return f'''<aside class="cart" data-cart-panel hidden>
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
      <p class="cart__note">{icon('shield', 15)} Bu bir tasarım önizlemesidir: ödeme adımı yayına alınırken mevcut ikas mağazasına bağlanır.</p>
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


def ftr_inner(base, big=True):
    cols = ''.join(f'<a href="{base}magaza.html?c={c}">{E(t)}</a>' for c, t, _, _ in CATEGORIES)
    legal = ''.join(f'<a href="{h}">{E(t)}</a>' for t, h in LEGAL)
    return f'''<div class="ftr__grid">
      <div class="ftr__brand">
        <img src="{base}img/site/drynex-logo-w.webp" alt="Drynex" width="160" height="40" loading="lazy">
        <p>Tazeliği dondurduk, lezzeti hapsettik. Freeze dry yöntemiyle kurutulmuş, şeker ilavesiz ve katkısız meyveler.</p>
        <ul class="ftr__contact">
          <li><a href="{CONTACT['wa_href']}" target="_blank" rel="noopener">{icon('wa', 18)} WhatsApp: {CONTACT['wa']}</a></li>
          <li><a href="{CONTACT['web_href']}" target="_blank" rel="noopener">{icon('globe', 18)} {CONTACT['web']}</a></li>
        </ul>
      </div>
      <nav class="ftr__col" aria-label="Ürünler"><h3>Ürünler</h3>{cols}</nav>
      <nav class="ftr__col" aria-label="Kurumsal"><h3>Drynex</h3>
        <a href="{base}freeze-dry.html">Freeze Dry Nedir?</a><a href="{base}iletisim.html">İletişim</a><a href="{base}magaza.html">Mağaza</a></nav>
      <nav class="ftr__col" aria-label="Yasal"><h3>Yasal</h3>{legal}</nav>
    </div>
    {'<p class="ftr__big" aria-hidden="true">Drynex</p>' if big else ''}
    <div class="ftr__bottom">
      <p>© {YEAR} Drynex · Freeze dried meyveler</p>
      <p class="ftr__secure">{icon('shield', 16)} Tasarım önizlemesi: fiyatlar drynex.com.tr’den alınmıştır.</p>
    </div>'''


def footer_html(base):
    return f'''
<footer class="ftr">
  <div class="wrap">
    <div class="ftr__news">
      <div><p class="eyebrow eyebrow--gold">Bülten</p><h2 class="ftr__h">Drynex bültenine katılın,<br>ilk alışverişinizde %10 indirim kazanın.</h2></div>
      <form class="news" action="#" method="post" data-demo accept-charset="UTF-8">
        <label class="sr" for="news-mail">E-posta adresiniz</label>
        <input id="news-mail" type="email" name="contact[email]" required placeholder="E-posta adresiniz" autocomplete="email">
        <button class="btn btn--gold" type="submit">Abone ol</button>
        <p class="news__note">Kampanya ve yeni ürün duyuruları. İstediğiniz zaman ayrılabilirsiniz.</p>
      </form>
    </div>
    {ftr_inner(base)}
  </div>
</footer>
'''


def footer(base, scripts=''):
    return footer_html(base) + tail(base, scripts)


def slug(t):
    t = t.replace('İ', 'i').lower().translate(str.maketrans('çğıöşüâî', 'cgiosuai'))
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')[:40]


class _Top(HTMLParser):
    """Gövdedeki en üst düzey öğelerin başlangıç konumlarını bulur (tam ekran bölümlere bölmek için)."""
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.depth, self.starts = 0, []

    def handle_starttag(self, tag, attrs):
        if self.depth == 0:
            self.starts.append((self.getpos(), dict(attrs)))
        if tag not in self.VOID:
            self.depth += 1

    def handle_startendtag(self, tag, attrs):
        if self.depth == 0:
            self.starts.append((self.getpos(), dict(attrs)))

    def handle_endtag(self, tag):
        if tag not in self.VOID:
            self.depth -= 1


def top_blocks(html):
    t = _Top(); t.feed(html); t.close()
    if t.depth != 0:
        raise ValueError('dengesiz HTML: bölümlere bölünemedi')
    lines = html.split('\n')
    off = [0]
    for ln in lines:
        off.append(off[-1] + len(ln) + 1)
    pos = [off[l - 1] + c for (l, c), _ in t.starts]
    return [(html[a:b].strip(), attrs) for a, b, (_, attrs) in zip(pos, pos[1:] + [len(html)], t.starts)]


def ch_label(block, attrs):
    if attrs.get('data-ch-t'):
        return attrs['data-ch-t']
    if attrs.get('aria-label'):
        return attrs['aria-label']
    m = re.search(r'<h[12][^>]*>(.*?)</h[12]>', block, re.S)
    t = re.sub(r'<[^>]+>', ' ', m.group(1)) if m else 'Bölüm'
    t = re.sub(r'\s+', ' ', html_unescape(t)).strip()
    return t[:34] + ('…' if len(t) > 34 else '')


def page(title, desc, base, path, body, active='', extra_head='', scripts='', og_img=None, cls='', fp=True):
    """fp=True: her üst düzey bölüm (ve footer) tam ekran bir bölüm olur; tekerlek / dokunma / klavye ile
    bölüm bölüm ilerlenir (js/fp.js). Ekrana sığmayan bölüm kendi içinde kayar, kenara gelince sonraki bölüme geçer."""
    if not fp:
        return (head(title, desc, base, path, extra_head, og_img) + f'<body class="{cls}">\n' + header(base, active)
                + f'<main id="main">\n{body}\n</main>' + footer(base, scripts))
    chs, outside, used = [], [], set()
    for blk, attrs in top_blocks(body) + [(footer_html(base).strip(), {'data-ch': 'bulten', 'data-ch-t': 'Bülten', 'data-theme': 'dark', 'class': 'ftr'})]:
        if 'data-fp-out' in attrs:
            outside.append(blk); continue
        name = attrs.get('data-ch') or attrs.get('id') or slug(ch_label(blk, attrs)) or 'bolum'
        while name in used:
            name += '-2'
        used.add(name)
        theme = attrs.get('data-theme') or ('dark' if re.match(r'<section class="pst\b', blk) else 'light')
        chs.append((name, ch_label(blk, attrs), theme, blk, attrs.get('class', '').split(' ')[0]))
    main = '\n'.join(f'<section class="ch ch--g ch--{c or "x"}" data-ch="{n}" data-theme="{th}" aria-label="{E(t)}"><div class="ch__in ch__in--flow"><div class="ch__body">\n{b}\n</div></div></section>'
                     for n, t, th, b, c in chs)
    dots = ''.join(f'<button data-fp-go="{k}" aria-label="{E(t)}"><span>{E(t)}</span></button>' for k, (_, t, _, _, _) in enumerate(chs))
    fp_js = f'<script src="{base}js/fp.js" defer></script>\n'
    return (head(title, desc, base, path, extra_head, og_img) + f'<body class="{cls} is-fp is-fpg">\n' + header(base, active)
            + f'<main class="fpf" id="main" data-fp-fg>\n{main}\n</main>\n' + '\n'.join(outside)
            + f'\n<nav class="fpdots" aria-label="Bölümler">{dots}</nav>\n<div class="fpcount" aria-hidden="true"><b data-fp-n>01</b><i></i><span>{len(chs):02d}</span></div>\n'
            + tail(base, fp_js + scripts))


# ------------------------------------------------------------------ parçalar
# mağaza karoları (Antebella ürünler sayfası gibi): her meyvenin düz rengi; setlerde meyvelerin geçişi
TILE = {'cilek': '#c8364a', 'mango': '#e8891f', 'elma': '#7da13a', 'muz': '#d9a91d', 'portakal': '#e5622a'}


def tile_bg(it):
    mix = it.get('mix') or {}
    ks = [k for k in sorted(mix, key=lambda k: -mix[k]) if k in TILE]
    if len(ks) > 1:
        return f"linear-gradient(140deg, {', '.join(TILE[k] for k in ks[:3])})"
    return TILE.get(it.get('fk'), '#24346f')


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
    return f'''<article class="{cls}" style="--c:{it.get('bgl') or '#c59cf0'};--tc:{tile_bg(it)}" data-id="{pid}" data-b="{bslug(it['b'])}" data-col="{' '.join(it['col'])}" data-tg="{' '.join(tags_of(it))}" data-p="{it['p']}" data-d="{d}" data-new="{it['created']}" data-q="{E(q)}">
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
# Anasayfa tam ekran bölümlerden oluşur (js/fp.js). Arka planlar (.fpb) ve içerik (.fpf) iki ayrı
# şeritte kayar; aradaki tek WebGL tuvalinde (stage3d) poşet bölümden bölüme yolculuk eder (js/home.js).
# kaide sahnesi (img/site/hero-stage.webp, 1672×941): her kaidenin orta x'i, üst yüzey y'si (paketin oturduğu yer)
# ve paket yüksekliği (px). Ortadaki altın kaide seçili üründür; tıklanan ürün oraya döner (karusel).
# Niş duvarı (img/site/hero-stage.webp, 1672×941; kaynak tools/.cache/src/hero-niche.png): her nişin
# poşet orta x'i, niş tabanının y'si ve poşet yüksekliği. Karusel halkası soldan sağa zikzak çizer:
# sol alt → sol üst → orta (daire, seçili ürün) → sağ üst → sağ alt.
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 470
PODIUM = [('portakal-5li', 290, 880, 370), ('cilek', 510, 425, 370), ('elma', 810, 876, 364),
          ('mango', 1240, 430, 370), ('muz', 1351, 876, 364)]
PODIUM_LBL = [(290, 905), (510, 448), (810, 905), (1240, 452), (1351, 905)]   # etiketlerin orta noktası
PODIUM_C = 2
# kaidenin üstünde dönen yörünge: paketin önünden geçen yay + ok (3D olduğunu belli eder)
ORB = ('<span class="hero__orb" aria-hidden="true"><svg viewBox="0 0 200 48">'
       '<path class="o-fr" d="M6 22 A94 17 0 0 0 194 22"/>'
       '<path class="o-ar" d="M183 33 L195 22 L198 38"/></svg></span>')
CHAPTERS = [('anasayfa', 'Meyveni seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Paketi çevir', 'light'),
            ('freeze-dry', 'Freeze dry', 'light'), ('her-an', 'Her an yanında', 'light'), ('setler', 'Setler', 'light'),
            ('bulten', 'Bülten', 'dark')]
SET_PICK = ['c-vitamini-seti', 'kirmizi-enerji-seti', 'sari-gunes-seti', 'tropikal-esinti-seti', 'detoks-seti', 'tadim-seti']
MOMENTS = [('walk', 'Doğada'), ('car', 'Yolda'), ('case', 'İşte'), ('dumbbell', 'Sporda'), ('film', 'Sinemada'), ('school', 'Okulda')]


def fruit_dots(it):
    mix = it.get('mix') or {it.get('fk'): it.get('qty') or 1}
    return ''.join(f'<span class="fdot" style="--c:{FRUITS[k][1]}"><i></i>{(str(mix[k]) + "× ") if len(mix) < 5 and mix[k] > 1 else ""}{FRUITS[k][0]}</span>'
                   for k in FRUIT_ORDER if k in mix)


def home(items, by, base=''):
    img = lambda pid, f: f'{base}img/p/{pid}/{f}.webp'
    # --- 1. kaideler
    pct = lambda v, t: f'{v / t * 100:.3f}%'
    hero_items, spots, lbls = [], '', ''
    for n, (pid, cx, by_, h) in enumerate(PODIUM):
        it = by[pid]
        hero_items.append({'id': pid, 'k': it['fk'], 't': FRUITS[it['fk']][0], 'p': money(it['p']), 'sub': it['sub']})
        w = h * .66
        st = f"left:{pct(cx - w / 2, PODIUM_W)};top:{pct(by_ - h, PODIUM_H)};width:{pct(w, PODIUM_W)};height:{pct(h, PODIUM_H)}"
        spots += (f'<a class="hero__spot{" is-c" if n == PODIUM_C else ""}" href="{base}urun/{pid}.html" style="{st}" data-spot="{n}" data-id="{pid}" data-cx="{cx}" data-by="{by_}" data-h="{h}" '
                  f'aria-label="{E(FRUITS[it["fk"]][0])}">{ORB}<span class="hero__tip" aria-hidden="true"><i>3D</i><span class="t-d">{"Fareyle çevir · tıkla, incele" if n == PODIUM_C else "Fareyle çevir · tıkla, seç"}</span><span class="t-t">Kaydır, meyveni değiştir</span></span></a>')
        lx, ly = PODIUM_LBL[n]
        lbls += (f'<p class="hero__lbl{" is-c" if n == PODIUM_C else ""}" data-lbl="{n}" style="left:{pct(lx, PODIUM_W)};top:{pct(ly, PODIUM_H)}">'
                 f'<b>{E(FRUITS[it["fk"]][0])}</b><span>{money(it["p"])}</span></p>')
    c0 = hero_items[PODIUM_C]
    # --- 2. meyveni seç
    fr_items = []
    for k in FRUIT_ORDER:
        it = by.get(k) or by.get(f'{k}-5li')
        fr_items.append((k, it))
    mz_data = [{'k': k, 'id': it['id'], 't': FRUITS[k][0], 'c': FRUITS[k][1], 'd': FRUITS[k][2], 'sub': it['sub'],
                'p': money(it['p']), 'o': money(it['c']) if disc(it) else '', 'line': short_lead(it), 'bg': img(it['id'], 'bg')} for k, it in fr_items]
    k0, it0 = fr_items[0]
    mz_bgs = ''.join(f'<span class="mz__bg{" is-on" if n == 0 else ""}" style="background-image:url({x["bg"]})"></span>' for n, x in enumerate(mz_data))
    mz_tabs = ''.join(f'<button type="button" class="mz__tab{" is-on" if n == 0 else ""}" data-mz="{n}" style="--c:{x["c"]}" aria-label="{E(x["t"])}">'
                      f'<img src="{img(x["id"], "cut-s")}" alt="" width="40" height="64" loading="lazy"><span>{E(x["t"])}</span></button>' for n, x in enumerate(mz_data))
    # --- 6. setler
    sets = [by[i] for i in SET_PICK if i in by]
    set_cards = ''.join(f'''<article class="sc" style="--c:{FRUITS[s_['fk']][1]}">
        <a class="sc__img" href="{base}urun/{s_['id']}.html"><img src="{img(s_['id'], '0-s')}" alt="{E(s_['t'])}" loading="lazy"><span class="sc__n">{s_['qty']} paket</span></a>
        <div class="sc__body"><h3><a href="{base}urun/{s_['id']}.html">{E(s_['t'])}</a></h3><p class="sc__mix">{fruit_dots(s_)}</p>
        <div class="sc__foot"><p class="price"><b>{money(s_['p'])}</b>{f"<s>{money(s_['c'])}</s>" if disc(s_) else ''}</p>
        <button class="sc__add" type="button" data-add="{s_['id']}" aria-label="{E(s_['t'])} sepete ekle">{icon('plus', 18)}</button></div></div></article>''' for s_ in sets)
    moments = ''.join(f'<li data-r style="--d:{n + 3}">{icon(ic, 26)}<span>{t}</span></li>' for n, (ic, t) in enumerate(MOMENTS))
    nsets = sum(1 for i in items if i['k'] == 'set')
    dots = ''.join(f'<button data-fp-go="{n}" aria-label="{E(t)}"><span>{E(t)}</span></button>' for n, (_, t, _) in enumerate(CHAPTERS))
    th = {c: t for c, _, t in CHAPTERS}
    body = f'''
<div class="fpb" data-fp-bg aria-hidden="true">
  <div class="chb chb--hero"><span class="chb__glow"></span></div>
  <div class="chb chb--mz" style="--fc:{FRUITS[k0][1]};--fd:{FRUITS[k0][2]}" data-mz-bg>{mz_bgs}<span class="mz__veil"></span><p class="mz__word" data-mz-word>{E(FRUITS[k0][0])}</p></div>
  <div class="chb chb--turn"><span class="turn__ring"></span></div>
  <div class="chb chb--fd"><span class="fd__arc"></span><span class="fd__ice"><i style="--x:24.7%;--y:37.2%;--s:0.86;--t:10.4s;--w:-1.2s"></i><i style="--x:40.6%;--y:94.3%;--s:1.22;--t:15.9s;--w:-4.0s"></i><i style="--x:53.5%;--y:49.4%;--s:0.66;--t:10.0s;--w:-3.9s"></i><i style="--x:91.0%;--y:88.0%;--s:1.23;--t:16.2s;--w:-3.5s"></i><i style="--x:31.7%;--y:73.9%;--s:1.16;--t:16.7s;--w:-15.8s"></i><i style="--x:10.3%;--y:72.4%;--s:1.10;--t:13.6s;--w:-3.2s"></i><i style="--x:47.5%;--y:36.3%;--s:1.34;--t:16.8s;--w:-9.9s"></i><i style="--x:30.8%;--y:93.6%;--s:1.02;--t:16.9s;--w:-15.3s"></i><i style="--x:50.8%;--y:59.0%;--s:1.04;--t:12.9s;--w:-2.9s"></i><i style="--x:31.3%;--y:86.9%;--s:0.54;--t:9.4s;--w:-11.3s"></i><i style="--x:28.9%;--y:67.4%;--s:0.92;--t:12.1s;--w:-18.0s"></i><i style="--x:20.8%;--y:58.9%;--s:0.68;--t:14.7s;--w:-5.0s"></i><i style="--x:36.2%;--y:82.3%;--s:0.79;--t:14.0s;--w:-16.3s"></i><i style="--x:11.7%;--y:34.3%;--s:0.71;--t:15.9s;--w:-11.1s"></i><i style="--x:24.8%;--y:53.2%;--s:0.66;--t:13.1s;--w:-0.8s"></i><i style="--x:68.9%;--y:92.7%;--s:1.36;--t:15.6s;--w:-17.3s"></i><i style="--x:3.7%;--y:50.2%;--s:1.37;--t:16.0s;--w:-7.4s"></i><i style="--x:92.6%;--y:73.4%;--s:1.24;--t:11.6s;--w:-3.4s"></i><i style="--x:44.6%;--y:39.6%;--s:0.84;--t:17.7s;--w:-6.0s"></i><i style="--x:2.9%;--y:33.1%;--s:0.65;--t:16.1s;--w:-6.5s"></i><i style="--x:29.9%;--y:36.8%;--s:1.38;--t:12.8s;--w:-3.7s"></i><i style="--x:7.7%;--y:33.9%;--s:0.65;--t:15.1s;--w:-2.7s"></i></span></div>
  <div class="chb chb--anywhere"></div>
  <div class="chb chb--sets"></div>
  <div class="chb chb--end"><p class="end__word">Drynex</p></div>
</div>
<canvas class="stage3d" data-stage aria-hidden="true"></canvas>
<main class="fpf" id="main" data-fp-fg>

<section class="ch ch--hero" data-ch="anasayfa" data-theme="light" aria-label="Meyveni seç">
  <div class="hero hero--ped hero--niche" data-hero>
    <div class="hero__stage" data-podium data-w="{PODIUM_W}" data-h="{PODIUM_H}" data-horizon="{PODIUM_HZ}" data-center="{PODIUM_C}" data-rim="#ffd9bf" data-wall>
      <img class="hero__bg" src="{base}img/site/hero-stage-x.webp" alt="" width="2952" height="1741" fetchpriority="high">
      <img class="hero__poster" src="{base}img/site/hero-packs.webp" alt="" width="{PODIUM_W}" height="{PODIUM_H}">
      <div class="hero__gl" data-gl aria-hidden="true"></div>
      {spots}
      <h1 class="hero__title" style="top:max({pct(72, PODIUM_H)}, calc(var(--hdr) + 12px))"><span class="ln"><span>Meyveni</span></span><span class="ln"><span>seç.</span></span></h1>
      <p class="hero__sub">Tazeliği dondurduk, lezzeti hapsettik.</p>
      {lbls}
      <div class="hero__bar" style="left:{pct(810, PODIUM_W)};top:{pct(908, PODIUM_H)}">
        <button class="hero__arr hero__arr--l" type="button" data-hero-step="-1" aria-label="Önceki meyve">{ARR_L}</button>
        <a class="hero__go" href="{base}urun/{c0['id']}.html" data-hero-go><b data-hero-go-n>{E(c0['t'])}</b><i data-hero-go-p>{c0['p']}</i><span data-hero-go-t>Ürünü incele</span> {icon('arrow', 20)}</a>
        <button class="hero__arr hero__arr--r" type="button" data-hero-step="1" aria-label="Sonraki meyve">{ARR_R}</button>
      </div>
    </div>
    <p class="sr">Drynex: tazeliği dondurduk, lezzeti hapsettik. Çilek, mango, elma, muz ve portakal; dondurularak kurutulmuş, şeker ilavesiz ve katkısız.</p>
    <p class="hero__hint">{icon('truck', 16)} {FREE_SHIP} ₺ üzeri ücretsiz kargo · İlk alışverişte %10 indirim</p>
  </div>
  <script type="application/json" data-hero-items>{json.dumps(hero_items, ensure_ascii=False)}</script>
  <button class="scrollcue" type="button" data-fp-next aria-label="Sonraki bölüm"><span>Kaydırın</span><i></i></button>
</section>

<section class="ch ch--mz" data-ch="yakindan" data-theme="dark" aria-label="Yakından bakın">
  <div class="ch__in mz">
    <div class="mz__txt">
      <p class="eyebrow eyebrow--w" data-r style="--d:0">Yakından bakın · <b data-mz-n>01</b> / {len(mz_data):02d}</p>
      <h2 class="mz__name" data-r style="--d:1"><span data-mz-name>{E(FRUITS[k0][0])}</span></h2>
      <p class="mz__line" data-r style="--d:2" data-mz-line>{E(mz_data[0]['line'])}</p>
      <ul class="mz__facts" data-r style="--d:3">
        <li><b>220 g</b><span>taze meyveden</span></li><li><b>20 g</b><span>çıtır paket</span></li><li><b>0</b><span>ilave şeker</span></li>
      </ul>
      <div class="mz__buy" data-r style="--d:4">
        <p class="mz__price"><b data-mz-price>{mz_data[0]['p']}</b><s data-mz-old>{mz_data[0]['o']}</s><small data-mz-sub>{E(mz_data[0]['sub'])}</small></p>
        <button class="btn mz__add" type="button" data-add="{mz_data[0]['id']}" data-mz-add>{icon('bag', 18)} Sepete ekle</button>
        <a class="mz__more" href="{base}urun/{mz_data[0]['id']}.html" data-mz-link>Ürünü incele {icon('arrow', 16)}</a>
      </div>
    </div>
    <div class="mz__nav" data-r style="--d:5">
      <button class="mz__arr" type="button" data-mz-prev aria-label="Önceki meyve">{ARR_L}</button>
      <div class="mz__tabs" role="tablist" aria-label="Meyveler">{mz_tabs}</div>
      <button class="mz__arr" type="button" data-mz-next aria-label="Sonraki meyve">{ARR_R}</button>
    </div>
    <div class="drag drag--mz" data-drag="mz" aria-hidden="true"></div>
    <p class="mz__hint" data-r style="--d:6">{icon('rotate', 15)} Sürükleyerek çevirin</p>
  </div>
  <script type="application/json" data-mz-data>{json.dumps(mz_data, ensure_ascii=False)}</script>
</section>

<section class="ch ch--turn" data-ch="paketi-cevir" data-theme="light" aria-label="Paketi çevir">
  <div class="ch__in turn">
    <div class="drag drag--turn" data-drag="turn" aria-hidden="true"></div>
    <div class="turn__copy">
      <p class="eyebrow" data-r style="--d:0">Paketi çevirin</p>
      <h2 class="h2" data-r style="--d:1"><span class="ln"><span>Arkasında ne yazıyorsa,</span></span><span class="ln"><em>içinde o var.</em></span></h2>
      <p class="lead" data-r style="--d:2">İçindekiler listesi tek satır: meyvenin kendisi. Poşeti sürükleyip çevirin; ön yüzü, arka yüzü ve kilitli ağzını her açıdan görün.</p>
      <ul class="turn__ticks">
        <li data-r style="--d:3">{icon('check', 18)}<span><b>%100 meyve</b>İlave şeker, koruyucu ve katkı maddesi yok.</span></li>
        <li data-r style="--d:4">{icon('check', 18)}<span><b>Kilitli poşet</b>Açtıktan sonra kapatın, çıtırlığı korunsun.</span></li>
        <li data-r style="--d:5">{icon('check', 18)}<span><b>20 g, çantaya sığar</b>Okul, spor ve yol için hafif bir atıştırmalık.</span></li>
      </ul>
      <div class="turn__btns" data-r style="--d:6" role="group" aria-label="Paket yüzü"><button type="button" data-face="front">Ön yüz</button><button type="button" class="is-on" data-face="back">Arka yüz</button><button type="button" data-face="spin">{icon('rotate', 15)} 360°</button></div>
    </div>
  </div>
</section>

<section class="ch ch--fd" data-ch="freeze-dry" data-theme="light" aria-label="Freeze dry">
  <div class="ch__in fd">
    <div class="fd__copy">
      <p class="eyebrow" data-r style="--d:0">Freeze dry nedir?</p>
      <h2 class="h2" data-r style="--d:1"><span class="ln"><span>Isı yok, su yok.</span></span><span class="ln"><em>Sadece meyve.</em></span></h2>
      <p class="lead" data-r style="--d:2">Meyve önce dondurulur, ardından vakum altında içindeki su buz halinden doğrudan buhara dönüşür. Yüksek ısı görmediği için rengi, aroması ve besin değeri korunur.</p>
      <a class="btn btn--primary" href="{base}freeze-dry.html" data-r style="--d:3">Süreci adım adım görün {icon('arrow', 18)}</a>
    </div>
    <ol class="fd__steps" data-r style="--d:4">
      <li><span class="fd__ic">{icon('snow', 26)}</span><span class="fd__n">01</span><b>Dondurma</b><p>Taze meyve dilimlenir, çok düşük sıcaklıkta dondurulur.</p></li>
      <li><span class="fd__ic">{icon('drop', 26)}</span><span class="fd__n">02</span><b>Süblimasyon</b><p>Vakum altında buz, sıvıya dönmeden buhar olur.</p></li>
      <li><span class="fd__ic">{icon('leaf', 26)}</span><span class="fd__n">03</span><b>Çıtır meyve</b><p>220 g taze meyve, 20 g’lık hafif bir pakete dönüşür.</p></li>
    </ol>
    <div class="fd__orbit" aria-hidden="true">
      <svg viewBox="0 0 200 200"><circle class="fd__track" cx="100" cy="100" r="94"/><circle class="fd__prog" cx="100" cy="100" r="94" pathLength="100"/></svg>
      <span class="fd__chip fd__chip--a"><b>220 g</b> taze meyve</span>
      <span class="fd__chip fd__chip--b"><b>20 g</b> çıtır paket</span>
    </div>
    <p class="fd__big"><b data-to="97">%97</b><span>besin değeri korunur <small>(Drynex verisi)</small></span></p>
  </div>
</section>

<section class="ch ch--any" data-ch="her-an" data-theme="light" aria-label="Her an yanında">
  <div class="ch__in any">
    <div class="any__copy">
      <p class="eyebrow" data-r style="--d:0">Her an yanında</p>
      <h2 class="h2" data-r style="--d:1"><span class="ln"><span>Paketin üstünde yazıyor:</span></span><span class="ln"><em>nerede olursanız.</em></span></h2>
      <ul class="any__list">{moments}</ul>
    </div>
    <div class="any__grid">
      <figure class="any__ph any__ph--a" data-r style="--d:2"><img src="{base}img/site/okulda.webp" alt="Beslenme çantasından Drynex çilek çıkaran çocuklar" loading="lazy"><figcaption>{icon('school', 16)} Okulda</figcaption></figure>
      <figure class="any__ph any__ph--b" data-r style="--d:3"><img src="{base}img/site/sporda.webp" alt="Antrenman sonrası Drynex mango" loading="lazy"><figcaption>{icon('dumbbell', 16)} Sporda</figcaption></figure>
      <figure class="any__ph any__ph--c" data-r style="--d:4"><img src="{base}img/site/dogada.webp" alt="Parkta piknikte Drynex elma" loading="lazy"><figcaption>{icon('walk', 16)} Doğada</figcaption></figure>
      <figure class="any__ph any__ph--d" data-r style="--d:5"><img src="{base}img/site/kahvalti.webp" alt="Kahvaltı sofrasında Drynex muz" loading="lazy"><figcaption>{icon('sun', 16)} Kahvaltıda</figcaption></figure>
    </div>
  </div>
</section>

<section class="ch ch--sets" data-ch="setler" data-theme="light" aria-label="Setler">
  <div class="ch__in sets">
    <div class="sets__head">
      <div><p class="eyebrow" data-r style="--d:0">Karışık setler</p>
      <h2 class="h2" data-r style="--d:1"><span class="ln"><span>Bir meyveyle</span></span><span class="ln"><em>yetinmeyenlere.</em></span></h2></div>
      <div class="sets__nav" data-r style="--d:2"><button class="mz__arr mz__arr--d" type="button" data-sets-prev aria-label="Önceki">{ARR_L}</button><button class="mz__arr mz__arr--d" type="button" data-sets-next aria-label="Sonraki">{ARR_R}</button><a class="lnk" href="{base}magaza.html?c=setler">Tüm setler ({nsets}) {icon('arrow', 16)}</a></div>
    </div>
    <div class="sets__track" data-sets data-r style="--d:3">{set_cards}</div>
  </div>
</section>

<section class="ch ch--end" data-ch="bulten" data-theme="dark" aria-label="Bülten ve iletişim">
  <div class="ch__in end ftr">
    <div class="end__top">
      <div class="end__news">
        <p class="eyebrow eyebrow--w" data-r style="--d:0">Aramıza katılın</p>
        <h2 class="h2 h2--w" data-r style="--d:1"><span class="ln"><span>İlk alışverişinizde</span></span><span class="ln"><em>%10 indirim.</em></span></h2>
        <form class="news" action="#" method="post" data-demo data-r style="--d:2">
          <label class="sr" for="news-mail">E-posta adresiniz</label>
          <input id="news-mail" type="email" required placeholder="E-posta adresiniz" autocomplete="email">
          <button class="btn btn--gold" type="submit">Abone ol</button>
        </form>
      </div>
      <a class="end__wa" href="{CONTACT['wa_href']}" target="_blank" rel="noopener" data-r style="--d:3">{icon('wa', 30)}<span><small>Sipariş ve sorularınız için</small><b>WhatsApp {CONTACT['wa']}</b></span>{icon('arrow', 20)}</a>
    </div>
    {ftr_inner(base, big=False)}
  </div>
</section>
</main>
<nav class="fpdots" aria-label="Bölümler">{dots}</nav>
<div class="fpcount" aria-hidden="true"><b data-fp-n>01</b><i></i><span>{len(CHAPTERS):02d}</span></div>
'''
    scripts = (f'<script src="{base}js/vendor/three.min.js" defer></script>\n<script src="{base}js/viewer3d.js" defer></script>\n'
               f'<script src="{base}js/fp.js" defer></script>\n<script src="{base}js/home.js" defer></script>\n')
    title = 'Drynex | Freeze dried, dondurularak kurutulmuş meyve'
    desc = 'Drynex: dondurularak kurutulmuş çilek, mango, elma, muz ve portakal. Şeker ilavesiz, katkısız; 20 gramlık paketler ve karışık setler.'
    extra = (f'<link rel="preload" as="script" href="{base}js/vendor/three.min.js"><link rel="preload" as="image" href="{base}img/site/hero-stage-x.webp">')
    return (head(title, desc, base, '', extra) + '<body class="pg-home is-fp">\n' + header(base) + body + tail(base, scripts))


# ------------------------------------------------------------------ mağaza
def shop(items, cols, base=''):
    cnt = lambda pred: sum(1 for i in items if pred(i))
    pills = [('', 'Tümü', len(items))]
    pills += [(f'c:{c}', COL_LABEL[c], cnt(lambda i, c=c: c in i['col'])) for c in FILTER_COLS if cnt(lambda i, c=c: c in i['col'])]
    pills += [(f'tag:{t}', l, cnt(lambda i, t=t: t in tags_of(i))) for t, l in TAGS if t in ('cok-satan', 'indirim')]
    pill_html = ''.join(f'<button type="button" data-f="{f}" class="{"on" if not f else ""}" aria-pressed="{"true" if not f else "false"}"><span>{E(l)}</span><small>{n}</small></button>' for f, l, n in pills)
    cards = '\n'.join(card(it, base, lazy=n > 8) for n, it in enumerate(sorted(items, key=rank)))
    first = pst_order(items)[0]
    body = showcase(first, items, base, shop=True) + f'''
<section class="slist" id="liste" data-ch-t="Tüm ürünler">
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
    <div class="grid grid--shop grid--tiles" data-grid>
{cards}
    </div>
    <div class="empty" data-empty hidden>{icon('search', 36)}<p>Bu seçimle eşleşen ürün bulunamadı.</p><button class="btn btn--line" type="button" data-clear>Tüm ürünleri göster</button></div>
  </div>
</section>
'''
    return page("Mağaza | Drynex",
                "Drynex freeze dried meyveler: tekli 20 g paketler, 5’li ve 10’lu paketler, 3, 4 ve 5 meyvelik karışık setler.",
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
PST_GROUPS = [('tum', 'Tümü'), ('meyve', 'Tekli'), ('paket', '5’li ve 10’lu'), ('set', 'Setler')]


def pst_group(it):
    c = it['col']
    if 'setler' in c:
        return 'set'
    if 'paketler' in c:
        return 'paket'
    return 'meyve'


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
    out = [kind_label(it), it['sub'].split(' · ')[0], '%100 meyve', 'Şeker ilavesiz']
    return [x for k, x in enumerate(out) if x and x not in out[:k]]


def pst_item(it, base):
    d = disc(it)
    return {
        'id': it['id'], 't': it['t'], 'g': pst_group(it), 'k': it['k'], 'b': it['b'],
        'eye': f"Drynex · {kind_label(it)}", 'lead': short_lead(it), 'facts': pst_chips(it),
        'f': list(it['col']) + tags_of(it),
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
    """Ürün detayı: paketin içi (yaşam fotoğrafı) ve öne çıkanlar; setlerde setin içindeki paketler."""
    pid = it['id']
    ph = 1 if it['n'] > 1 else 0
    poster = f'{base}img/p/{pid}/{ph}.webp'
    media = f'<div class="pin__kb" aria-hidden="true"><img src="{poster}" alt="" loading="lazy"></div>'
    if it['k'] == 'set':
        mix = it.get('mix') or {}
        head = f'Setin içinde <em>{it["qty"]} ayrı paket.</em>'
        ticks = [(f'{mix[k]} × {FRUITS[k][0]}', f'20 g Drynex {FRUITS[k][0].lower()}.') for k in FRUIT_ORDER if k in mix]
        ticks += [('Her paket ayrı kilitli', 'Açtığınız paketi kapatın, diğerleri tazeliğini korusun.')]
    else:
        word = tr_lower(FRUITS[it['fk']][0])
        head = f'Paketin içinde <em>sadece {E(word)}.</em>'
        ticks = [('%100 meyve', 'İlave şeker, koruyucu ve katkı maddesi içermez.'),
                 ('220 g taze meyveden', f'Her 20 gramlık paket 220 gram taze {word} ile hazırlanır.'),
                 ('Rengi ve aroması korunur', 'Dondurarak kurutmada yüksek ısı yoktur; renk, aroma ve besin değeri korunur.'),
                 ('Hafif ve çıtır', 'Suyu alındığı için hafiftir; okulda, sporda, yolda ve işte kolayca tüketilir.')]
    desc = (it['d'] or [''])[0]
    m = re.search(r'^(.{30,320}?[.!])(\s|$)', desc)
    lead = m.group(1) if m else short_lead(it)
    tick_html = ''.join(f'<li>{icon("check", 18)}<span><b>{E(a)}</b>{E(b_)}</span></li>' for a, b_ in ticks)
    label = it['t']
    return f'''<section class="pin" style="--c:{it.get('bgl') or '#f4d6c8'}">
  <div class="wrap pin__in">
    <figure class="pin__media" data-pin>
      {media}
      <figcaption class="pin__cap"><span class="pin__live"><i></i>Drynex</span><b>{E(label)}</b></figcaption>
      <img class="pin__pack" src="{thumb(it, base)}" alt="" loading="lazy">
    </figure>
    <div class="pin__copy" data-reveal>
      <p class="eyebrow">Drynex · {E(kind_label(it))}</p>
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
<section class="pst{'' if has3d(it) else ' is-photo'}" id="pdp" data-ch="sergi" data-pid="{pid}" data-link="{L}"{' data-shop' if shop else ''} style="--c:{P['bgl']};--cd:{P['bgc']}" aria-label="Ürün sergisi">
  {'<h1 class="sr-only">Mağaza — Drynex ürünleri</h1>' if shop else ''}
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
        'image': [f'{base}img/p/{pid}/{i}.webp' for i in range(min(4, it['n']))], 'description': ' '.join(desc)[:500] or it['t'],
        'brand': {'@type': 'Brand', 'name': it['b']}, 'sku': str(it['v']),
        'offers': {'@type': 'Offer', 'priceCurrency': 'TRY', 'price': f'{it["p"]:.2f}',
                   'availability': 'https://schema.org/' + ('InStock' if it['av'] else 'OutOfStock'),
                   'url': canon_url or it.get('url', '')},
    }
    body = showcase(it, items, base) + f'''
{inside(it, base).replace('<section class="pin"', '<section data-ch="detay" data-detail="pin" class="pin"', 1)}
<section class="sec sec--tight pinfo" data-ch="bilgi" data-detail="info">
  <div class="wrap pmore">
    <div>
      <p class="eyebrow">Ürün bilgisi</p><h2 class="h2">Açıklama ve <em>besin değerleri</em></h2>
      <div class="pgal">{gallery}</div>
      <ul class="assure">
        <li>{icon('truck', 20)}<span><b>{FREE_SHIP} ₺ üzeri ücretsiz kargo</b> Hızlı ve ısı korumalı teslimat</span></li>
        <li>{icon('leaf', 20)}<span><b>%100 meyve</b> İlave şeker, koruyucu ve katkı maddesi içermez</span></li>
      </ul>
    </div>
    <div class="accs">
      <details class="acc" open><summary>Ürün açıklaması{icon('plus', 18)}</summary><div class="acc__body">{desc_html}</div></details>
      {nut}
      <details class="acc"><summary>Teslimat ve iade{icon('plus', 18)}</summary><div class="acc__body">
        <p>Siparişleriniz özenle paketlenip hızlıca kargoya verilir. {FREE_SHIP} ₺ ve üzeri siparişlerde kargo ücretsizdir.</p>
        <p>Sorularınız için WhatsApp: <a href="{CONTACT['wa_href']}" target="_blank" rel="noopener">{CONTACT['wa']}</a>.</p>
      </div></details>
    </div>
  </div>
</section>
<section class="sec" data-ch="benzer" data-detail="rel">
  <div class="wrap">
    <div class="sec__head"><div><p class="eyebrow">Bunları da sevebilirsiniz</p><h2 class="h2">Benzer ürünler</h2></div><a class="more" href="{base}magaza.html?c={it['col'][0]}">{COL_LABEL.get(it['col'][0], it['b'])} ürünleri {icon('arrow', 18)}</a></div>
    <div class="grid grid--4 grid--tiles">{rel_html}</div>
  </div>
</section>
<div data-fp-out data-detail="buy"><div class="stickybuy" data-stickybuy hidden>
  <img src="{thumb(it, base)}" alt="" style="background-image:url({img('bgb')})"><p><b>{E(it['t'])}</b><span>{money(it['p'])}</span></p>
  {f'<button class="btn btn--primary btn--sm" type="button" data-add="{pid}">Sepete ekle</button>' if it['av'] else ''}
</div></div>
'''
    scripts = (f'<script src="{base}js/pst-data.js"></script>\n<script src="{base}js/vendor/three.min.js" defer></script>\n'
               f'<script src="{base}js/viewer3d.js" defer></script>')
    ldj = json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')
    title = f"{it['t']} | Drynex"
    meta = (P['lead'] or it['t'])[:155]
    return page(title, meta, base, f'urun/{pid}.html', body, extra_head=f'<script type="application/ld+json">{ldj}</script><link rel="preload" as="image" href="{img("bg")}">',
                scripts=scripts, og_img=f'{base}img/p/{pid}/0.webp', cls='pg-product pg-solid')


# ------------------------------------------------------------------ kurumsal
def freeze(items, by, base=''):
    adv = [('leaf', 'Besin değeri büyük ölçüde korunur'), ('drop', 'Doğal renk ve aroma'), ('shield', 'Uzun raf ömrü'),
           ('check', 'Katkı maddesi ve koruyucu gerekmez'), ('snow', 'Hafif ve çıtır yapı'), ('bolt', 'Pratik, çantada taşınır')]
    advh = ''.join(f'<li data-reveal>{icon(i, 26)}<span>{t}</span></li>' for i, t in adv)
    rows = [('Isı kullanımı', 'Yok (dondurarak)', 'Yüksek'), ('Renk ve aroma', 'Korunur', 'Kararabilir'), ('Doku', 'Çıtır, hafif', 'Sert ya da yumuşak'),
            ('Raf ömrü', 'Uzun', 'Orta'), ('Katkı maddesi', 'Gerekmez', 'Gerekebilir')]
    rowh = ''.join(f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td></tr>' for a, b, c in rows)
    picks = [by[k] for k in ['cilek', 'mango', 'elma', 'muz'] if k in by]
    body = f"""
<section class="phero phero--light">
  <img class="phero__bg" src="{base}img/site/mutfak.webp" alt="">
  <div class="wrap phero__in">
    {crumbs(base, [('Freeze Dry Nedir?', None)])}
    <p class="eyebrow eyebrow--gold">Dondurarak kurutma</p>
    <h1 class="h1">Freeze Dry Nedir?</h1>
    <p class="lead">Meyveyi önce dondurup ardından suyunu vakum altında buz halinden uzaklaştıran kurutma yöntemi. Drynex paketlerindeki her meyve bu yolla kurutulur.</p>
  </div>
</section>
<section class="sec">
  <div class="wrap split">
    <div data-reveal><p class="eyebrow">Yöntem</p><h2 class="h2">Önce dondurulur,<br><em>sonra su buz halinden uçar.</em></h2></div>
    <div class="prose" data-reveal>
      <p>Freeze dry, yani dondurarak kurutma, gıdaların besin değerini, lezzetini ve rengini korumak için kullanılan en gelişmiş kurutma yöntemlerinden biridir.</p>
      <p>Meyve önce çok düşük sıcaklıkta dondurulur, ardından vakum ortamında içindeki su <b>süblimasyon</b> yoluyla, yani sıvıya dönmeden buhar olarak uzaklaştırılır. Yüksek ısı kullanılmadığı için <b>renk, tat ve besin değeri büyük ölçüde korunur</b>; geriye hafif ve çıtır, %100 meyve kalır.</p>
      <p>Drynex paketlerinde her 20 gram meyve, 220 gram taze meyveden elde edilir.</p>
    </div>
  </div>
  <div class="wrap">
    <ol class="steps steps--4">
      <li data-reveal><span class="steps__n">01</span>{icon('leaf', 28)}<b>Taze meyve</b><p>Mevsiminde seçilen meyveler yıkanır, ayıklanır ve dilimlenir.</p></li>
      <li data-reveal><span class="steps__n">02</span>{icon('snow', 28)}<b>Dondurma</b><p>Dilimler çok düşük sıcaklıkta hızla dondurulur.</p></li>
      <li data-reveal><span class="steps__n">03</span>{icon('drop', 28)}<b>Vakum ve süblimasyon</b><p>Vakum ortamında buz, sıvıya dönüşmeden buhar olarak uzaklaşır.</p></li>
      <li data-reveal><span class="steps__n">04</span>{icon('check', 28)}<b>Çıtır sonuç</b><p>Rengi, tadı ve besin değeri korunmuş hafif ve çıtır meyve, kilitli poşette.</p></li>
    </ol>
  </div>
</section>
<section class="sec sec--tint">
  <div class="wrap split">
    <div data-reveal>
      <p class="eyebrow">Avantajlar</p><h2 class="h2">Neden freeze dry?</h2>
      <p class="lead">Bu özellikler sayesinde freeze dry meyve, cips ve şekerlemeye karşı hafif ve doğal bir atıştırmalık seçeneği sunar.</p>
    </div>
    <ul class="adv">{advh}</ul>
  </div>
</section>
<section class="sec">
  <div class="wrap split">
    <div data-reveal>
      <p class="eyebrow">Karşılaştırma</p><h2 class="h2">Freeze dry ve geleneksel kurutma</h2>
      <p class="lead">Güneşte ya da fırında kurutmada meyve uzun süre ısıya maruz kalır. Dondurarak kurutmada ısıl işlem yoktur.</p>
    </div>
    <div class="tablewrap" data-reveal><table class="cmp">
      <thead><tr><th scope="col">Özellik</th><th scope="col">Freeze dry</th><th scope="col">Geleneksel kurutma</th></tr></thead>
      <tbody>{rowh}</tbody></table></div>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="sec__head"><div><p class="eyebrow">Deneyin</p><h2 class="h2">Drynex ile freeze dry meyve</h2></div><a class="more" href="{base}magaza.html">Tüm ürünler {icon('arrow', 18)}</a></div>
    <div class="grid grid--4 grid--tiles">{''.join(card(i, base) for i in picks)}</div>
  </div>
</section>
"""
    return page("Freeze Dry Nedir? Dondurarak kurutma | Drynex",
                "Freeze dry (dondurarak kurutma) nasıl yapılır, avantajları nelerdir, geleneksel kurutmadan farkı ne? Drynex anlatıyor.",
                base, 'freeze-dry.html', body, active='freeze-dry.html', cls='pg-fd')


def contact(base=''):
    body = f"""
<section class="shead">
  <div class="wrap">
    {crumbs(base, [('İletişim', None)])}
    <h1 class="h1 h1--sm">Bize ulaşın</h1>
    <p class="lead">Görüş, öneri, sipariş ve toptan talepleriniz için WhatsApp’tan yazabilir ya da formu doldurabilirsiniz. En kısa sürede dönüş yaparız.</p>
  </div>
</section>
<section class="sec sec--tight">
  <div class="wrap contact">
    <div class="contact__cards">
      <a class="ccard" href="{CONTACT['wa_href']}" target="_blank" rel="noopener">{icon('wa', 26)}<span>WhatsApp</span><b>{CONTACT['wa']}</b><em>Sohbeti başlat {icon('arrow', 16)}</em></a>
      <a class="ccard" href="{CONTACT['web_href']}" target="_blank" rel="noopener">{icon('globe', 26)}<span>Mevcut mağaza</span><b>{CONTACT['web']}</b></a>
      <a class="ccard" href="{base}magaza.html?c=setler">{icon('gift', 26)}<span>Toplu ve kurumsal</span><b>Okul, spor salonu ve ofisler için setler</b></a>
    </div>
    <form class="cform" action="#" method="post" data-demo accept-charset="UTF-8">
      <h2 class="h3">İletişim formu</h2>
      <div class="cform__row">
        <label>Ad<input name="ad" autocomplete="given-name" required></label>
        <label>Soyad<input name="soyad" autocomplete="family-name" required></label>
      </div>
      <div class="cform__row">
        <label>E-posta<input name="eposta" type="email" autocomplete="email" required></label>
        <label>Telefon<input name="telefon" type="tel" autocomplete="tel"></label>
      </div>
      <label>Mesajınız<textarea name="mesaj" rows="6" required></textarea></label>
      <label class="chk chk--inline"><input type="checkbox" required><span>Kişisel verilerin korunması kanunu metnini okudum, onaylıyorum.</span></label>
      <button class="btn btn--primary" type="submit">Gönder {icon('arrow', 18)}</button>
      <p class="muted small">Önizleme: form yayında mevcut mağaza altyapısına bağlanır.</p>
    </form>
  </div>
</section>
"""
    return page("İletişim | Drynex", f"Drynex iletişim: WhatsApp {CONTACT['wa']}.", base, 'iletisim.html', body, active='iletisim.html', cls='pg-contact')


def notfound(items, base=''):
    picks = sorted([i for i in items if 'cok-satan' in i['tg']], key=rank)[:4]
    body = f"""
<section class="sec nf">
  <div class="wrap">
    <p class="eyebrow">404</p>
    <h1 class="h1 h1--sm">Aradığınız sayfa bulunamadı.</h1>
    <p class="lead">Sayfa taşınmış ya da kaldırılmış olabilir. Ürünlerimize göz atmak ister misiniz?</p>
    <div class="show__cta"><a class="btn btn--primary" href="{base}magaza.html">Mağazaya git</a><a class="btn btn--line" href="{base}index.html">Anasayfa</a></div>
    <div class="grid grid--4 grid--tiles">{''.join(card(i, base) for i in picks)}</div>
  </div>
</section>"""
    return page("Sayfa bulunamadı | Drynex", 'Aradığınız sayfa bulunamadı.', base, '404.html', body, cls='pg-404')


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
    out('freeze-dry.html', freeze(items, by))
    out('iletisim.html', contact())
    out('404.html', notfound(items, '/' if SITE_URL else ''))
    for it in items:
        out(f'urun/{it["id"]}.html', product(it, items))
    out('js/pst-data.js', pst_data_js(items))
    robots = 'User-agent: *\nDisallow: /\n'   # tasarım önizlemesi: arama motorlarına kapalı
    if SITE_URL:
        urls = ['', 'magaza.html', 'freeze-dry.html', 'iletisim.html'] + [f'urun/{i["id"]}.html' for i in items]
        sm = ''.join(f'<url><loc>{SITE_URL}/{u}</loc></url>' for u in urls)
        out('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
        robots += f'Sitemap: {SITE_URL}/sitemap.xml\n'
    out('robots.txt', robots)
    print(f'sayfalar: 6 + {len(items)} ürün sayfası yazıldı')
