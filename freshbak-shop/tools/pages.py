"""
Freshbak Crispy mağaza sitesi (tasarım önizlemesi) — HTML sayfa üretimi.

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
BRAND_NAME = 'Freshbak'

CONTACT = {
    'tel': '0232 864 22 00', 'tel_href': 'tel:+902328642200',
    'mail': 'info@freshbak.com', 'mail_href': 'mailto:info@freshbak.com',
    'web': 'freshbak.com', 'web_href': 'https://www.freshbak.com/',
    'ig': '@freshbakcrispy', 'ig_href': 'https://www.instagram.com/freshbakcrispy/',
    'yt_href': 'https://www.youtube.com/channel/UCTRDOtb-owMQ8A0KaqnxCXQ',
    'li_href': 'https://www.linkedin.com/company/freshbak',
    'addr': 'İzmir Pancar Organize Sanayi Bölgesi 7. Sokak No:3, 35865 Torbalı / İzmir',
    'maker': 'Freshbak Organik Doğal Gıda San. ve Tic. A.Ş.',
}
LEGAL = [('Mesafeli satış sözleşmesi', '#'), ('KVKK aydınlatma metni', '#'), ('İade ve değişim', '#')]

# Kategori kutuları: koleksiyon, başlık, (kullanılmıyor), kısa açıklama
CATEGORIES = [
    ('meyveler', 'Çıtır meyveler', '', 'Çilek, ahududu, yaban mersini, incir, karadut ve daha fazlası.'),
    ('tozlar', 'Meyve tozları', '', 'Toz haline getirilmiş kuru meyve: smoothie, tatlı ve hamura.'),
    ('sebzeler', 'Çıtır sebzeler', '', 'Çorbaya, pilava ve salataya çıtır mısır ve bezelye.'),
]
FILTER_COLS = ['meyveler', 'tozlar', 'sebzeler']
COL_LABEL = {'meyveler': 'Çıtır meyveler', 'tozlar': 'Meyve tozları', 'sebzeler': 'Çıtır sebzeler'}
TAGS = [('cok-satan', 'Çok satan'), ('yeni', 'Yeni'), ('indirim', 'İndirimli'), ('avantajli', 'Avantajlı')]
ASK = 'Tükendi'

def bslug(b):
    return b.lower().replace(' ', '-')


# ------------------------------------------------------------------ yardımcılar
TRMAP = str.maketrans('çğıöşüâîûÇĞİÖŞÜI', 'cgiosuaiucgiosui')


def norm(s):
    return s.replace('İ', 'i').replace('I', 'ı').lower().translate(TRMAP)


def money(v):
    if not v:
        return ''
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
    return it['k'] in ('pouch', 'kova', 'stick', 'jar')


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
    return (colo.get((it['col'] or ['x'])[0], 9), 0 if it['av'] else 1, 0 if 'cok-satan' in it['tg'] else 1, it['t'])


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
        'yt': '<rect x="2.5" y="5.5" width="19" height="13" rx="4"/><path d="m10 9 5 3-5 3z"/>',
        'li': '<rect x="3.5" y="3.5" width="17" height="17" rx="3"/><path d="M8 10.5V16M8 7.8v.1M11.5 16v-5.5M11.5 13c0-1.6 1-2.6 2.3-2.6s2.2.9 2.2 2.6V16"/>',
        'bell': '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20a2 2 0 0 0 4 0"/>',
        'insta': '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".9"/>',
    }
    return (f'<svg class="i" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[name]}</svg>')


# ------------------------------------------------------------------ iskelet
NAV = [('magaza.html', 'ürünler'), ('magaza.html?c=meyveler', 'meyveler'), ('magaza.html?c=tozlar', 'meyve tozları'),
       ('hakkimizda.html', 'hikayemiz'), ('iletisim.html', 'bize ulaşın')]
SOCIAL = [('ig_href', 'insta', 'Instagram'), ('yt_href', 'yt', 'YouTube'), ('li_href', 'li', 'LinkedIn')]


def head(title, desc, base, path, extra='', og_img=None):
    canon = f'<link rel="canonical" href="{SITE_URL}/{path}">' if SITE_URL else ''
    ogi = og_img or f'{base}img/site/hero-stage.webp'
    return f'''<!doctype html>
<html lang="tr" data-base="{base}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script>document.documentElement.classList.add('js')</script>
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#123516">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Freshbak Crispy">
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
    # antebella düzeni: kapsül yok; büyük, kalın, küçük harfli bağlantılar ve sağda sosyal ağ ikonları
    links = ''.join(f'<a href="{base}{h}"{" aria-current=page" if active == h else ""}><span>{t}</span></a>' for h, t in NAV)
    social = ''.join(f'<a class="hdr__soc" href="{CONTACT[k]}" target="_blank" rel="noopener" aria-label="Freshbak {lab}">{icon(ic, 24)}</a>' for k, ic, lab in SOCIAL)
    mlinks = ''.join(f'<a href="{base}{h}">{t}</a>' for h, t in NAV)
    return f'''<a class="skip" href="#main">İçeriğe geç</a>
<header class="hdr" data-hdr>
  <div class="wrap"><div class="hdr__in">
    <button class="hdr__btn hdr__burger" type="button" data-menu aria-label="Menüyü aç">{icon('menu')}</button>
    <a class="hdr__logo" href="{base}index.html" aria-label="Freshbak Crispy anasayfa"><img src="{base}img/site/freshbak-logo.webp" alt="Freshbak Crispy Fruit" width="150" height="85"></a>
    <nav class="hdr__nav" aria-label="Ana menü">{links}</nav>
    <div class="hdr__act">
      <span class="hdr__socs">{social}</span>
      <button class="hdr__btn" type="button" data-search aria-label="Ürün ara">{icon('search')}</button>
      <button class="hdr__btn hdr__cart" type="button" data-cart aria-label="Sepeti aç">{icon('bag')}<span class="hdr__count" data-count hidden>0</span></button>
    </div>
  </div></div>
</header>
<div class="mnav" data-mnav hidden>
  <div class="mnav__panel" role="dialog" aria-modal="true" aria-label="Menü">
    <div class="mnav__top"><img src="{base}img/site/freshbak-logo.webp" alt="Freshbak Crispy" width="110" height="62"><button class="hdr__btn" type="button" data-close aria-label="Kapat">{icon('close')}</button></div>
    <nav>{mlinks}</nav>
    <div class="mnav__foot"><a href="{CONTACT['tel_href']}">{icon('phone', 18)} {CONTACT['tel']}</a><a href="{CONTACT['ig_href']}" target="_blank" rel="noopener">{icon('insta', 18)} {CONTACT['ig']}</a></div>
  </div>
</div>
<div class="search" data-search-panel hidden>
  <div class="search__panel" role="dialog" aria-modal="true" aria-label="Ürün ara">
    <form class="search__form" action="{base}magaza.html" role="search">
      {icon('search')}
      <input type="search" name="q" placeholder="Çilek, ahududu, meyve tozu…" autocomplete="off" aria-label="Ürün ara" data-search-input>
      <button class="hdr__btn" type="button" data-close aria-label="Kapat">{icon('close')}</button>
    </form>
    <div class="search__res" data-search-res></div>
    <div class="search__pop"><span>Sık arananlar:</span>
      <a href="{base}magaza.html?q=%C3%A7ilek">Çilek</a><a href="{base}magaza.html?q=ahududu">Ahududu</a><a href="{base}magaza.html?q=yaban%20mersini">Yaban mersini</a><a href="{base}magaza.html?c=tozlar">Meyve tozları</a><a href="{base}magaza.html?q=lime">Lime</a>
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
      <p class="cart__note">{icon('shield', 15)} Bu bir tasarım önizlemesidir: ödeme adımı yayına alınırken seçilecek ödeme altyapısına bağlanır.</p>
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
        <img src="{base}img/site/freshbak-logo-full.webp" alt="Freshbak Crispy Fruit · eat &amp; be happy" width="170" height="137" loading="lazy">
        <p>Doğal, katkısız, şeker ilavesiz çıtır meyveler. Freeze dry yöntemiyle dondurularak kurutulur; Torbalı, İzmir.</p>
        <ul class="ftr__contact">
          <li><a href="{CONTACT['tel_href']}">{icon('phone', 18)} {CONTACT['tel']}</a></li>
          <li><a href="{CONTACT['mail_href']}">{icon('mail', 18)} {CONTACT['mail']}</a></li>
          <li><a href="{CONTACT['ig_href']}" target="_blank" rel="noopener">{icon('insta', 18)} {CONTACT['ig']}</a></li>
          <li><span>{icon('pin', 18)} {CONTACT['addr']}</span></li>
        </ul>
      </div>
      <nav class="ftr__col" aria-label="Ürünler"><h3>Ürünler</h3>{cols}</nav>
      <nav class="ftr__col" aria-label="Kurumsal"><h3>Freshbak</h3>
        <a href="{base}hakkimizda.html">Hikayemiz</a><a href="{base}iletisim.html">İletişim</a><a href="{base}magaza.html">Mağaza</a></nav>
      <nav class="ftr__col" aria-label="Yasal"><h3>Yasal</h3>{legal}</nav>
    </div>
    {'<p class="ftr__big" aria-hidden="true">freshbak</p>' if big else ''}
    <div class="ftr__bottom">
      <p>© {YEAR} Freshbak Crispy · {CONTACT['maker']}</p>
      <p class="ftr__secure">{icon('shield', 16)} Tasarım önizlemesi: fiyatlar ve stok durumu freshbak.com’dan alınmıştır (KDV dahil).</p>
    </div>'''


def footer_html(base):
    return f'''
<footer class="ftr">
  <div class="wrap">
    <div class="ftr__news">
      <div><p class="eyebrow eyebrow--gold">Bülten</p><h2 class="ftr__h">Freshbak bültenine katılın,<br>yeni ürünlerden ilk siz haberdar olun.</h2></div>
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
# mağaza karoları: her poşetin kendi meyve rengi
def tile_bg(it):
    return it.get('tile') or '#2c6a2a'


def price_html(it, cls=''):
    if not it['av']:
        return f'<b class="is-out">{money(it["p"])}</b><span class="ask{cls}">{ASK}</span>'
    d = disc(it)
    return f'<b>{money(it["p"])}</b>' + (f'<s>{money(it["c"])}</s>' if d else '')


def add_btn(it, label=True):
    pid = it['id']
    if it['av']:
        return (f'<button class="card__add" type="button" data-add="{pid}" aria-label="{E(it["t"])} sepete ekle">{icon("plus", 18)}'
                f'{"<span>Sepete ekle</span>" if label else ""}</button>')
    return (f'<button class="card__add card__add--tel" type="button" data-add="{pid}" aria-label="{E(it["t"])}: gelince haber ver">{icon("bell", 17)}'
            f'{"<span>Haber ver</span>" if label else ""}</button>')


def card(it, base, lazy=True):
    d = disc(it)
    badges = ''
    if d:
        badges += f'<span class="badge badge--sale">-%{d}</span>'
    if not it['av']:
        badges += '<span class="badge badge--out">Tükendi</span>'
    elif 'yeni' in it['tg']:
        badges += '<span class="badge badge--new">Yeni</span>'
    elif 'cok-satan' in it['tg']:
        badges += '<span class="badge">Çok satan</span>'
    pid = it['id']
    cls = 'card' + ('' if has3d(it) else ' card--photo')
    q = norm(' '.join([it['t'], it['sub'], it['b'], it.get('short', ''), kind_label(it)]))
    href = f'{base}urun/{pid}.html'
    sub = it['sub']
    lz = 'loading="lazy" ' if lazy else ''
    media = (f'<span class="card__amb" style="background-image:url({base}img/p/{pid}/bgb.webp)"></span>'
             f'<span class="card__scene" data-scene="{base}img/p/{pid}/bg-s.webp"></span>'
             f'<img class="card__img" src="{base}img/p/{pid}/still.webp" alt="" {lz}decoding="async" width="420" height="560">'
             f'<span class="card__spin" data-spin="{base}img/p/{pid}/spin.webp"></span><span class="card__turn"></span>')
    return f'''<article class="{cls}" style="--c:{it.get('bgl') or '#e9c9a6'};--tc:{tile_bg(it)}" data-id="{pid}" data-b="{bslug(it['b'])}" data-col="{' '.join(it['col'])}" data-tg="{' '.join(tags_of(it))}" data-p="{it['p'] or 999999}" data-d="{d}" data-new="{it['created']}" data-q="{E(q)}">
  <a class="card__media" href="{href}" tabindex="-1" aria-hidden="true">
    {media}
    <span class="card__badges">{badges}</span>
  </a>
  <div class="card__body">
    <p class="card__brand">{it['b']} <span>·</span> {E(kind_label(it))}</p>
    <h3 class="card__title"><a href="{href}">{E(it['t'])}</a></h3>
    {f'<p class="card__sub">{E(sub)}</p>' if sub else ''}
    <div class="card__foot"><p class="price">{price_html(it)}</p>{add_btn(it)}</div>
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
# Kaide sahnesi: yeşil duvar, altın çerçeveli daire ve beş kütük (img/site/hero-stage.webp, 1672×941; kaynak
# tools/.cache/src/hero-photo.png). Her kütüğün üst yüzeyinin orta x'i ve y'si fotoğraftan ölçüldü; poşet boyu
# (px) kütüğün genişliğine göre seçildi. Ortadaki büyük kütük seçili üründür; tıklanan ürün oraya döner (karusel).
PODIUM_W, PODIUM_H, PODIUM_HZ = 1672, 941, 470
PODIUM = [('ahududu', 148, 716, 292), ('yaban-mersini', 452, 727, 336), ('cilek', 830, 742, 392),
          ('incir', 1217, 727, 336), ('karadut', 1523, 714, 292)]
PODIUM_LBL = [(148, 806), (452, 822), (830, 860), (1217, 822), (1523, 806)]   # etiketlerin orta noktası
PODIUM_C = 2
# kaidenin üstünde dönen yörünge: poşetin önünden geçen yay + ok (3D olduğunu belli eder)
ORB = ('<span class="hero__orb" aria-hidden="true"><svg viewBox="0 0 200 48">'
       '<path class="o-fr" d="M6 22 A94 17 0 0 0 194 22"/>'
       '<path class="o-ar" d="M183 33 L195 22 L198 38"/></svg></span>')
CHAPTERS = [('anasayfa', 'Meyveni seç', 'light'), ('yakindan', 'Yakından', 'dark'), ('paketi-cevir', 'Paketi çevir', 'light'),
            ('freeze-dry', 'Freeze dry', 'light'), ('her-an', 'Her an', 'light'), ('urunler', 'Tüm ürünler', 'light'),
            ('bulten', 'Bülten', 'dark')]
MZ_PICK = ['cilek', 'ahududu', 'yaban-mersini', 'incir', 'karadut', 'bogurtlen', 'elma', 'muz', 'lime', 'misir-bezelye', 'cilek-tozu']
MOMENTS = [('sun', 'Kahvaltıda'), ('dumbbell', 'Sporda'), ('school', 'Okulda'), ('case', 'İşte'), ('car', 'Yolda'), ('leaf', 'Tariflerde')]
# "Her an" panelleri: ürün, başlık, rakam (paketten), açıklama (freshbak.com kullanım önerileri)
USES = [('cilek', 'Kahvaltıda', '15 g', 'Kahvaltılık mısır gevreğine ve yoğurda çıtır çilek dilimleri.'),
        ('lime', 'İçeceklerde', '15 g', 'İçme suyuna, sodaya ve limonataya lime dilimleri.'),
        ('misir-bezelye', 'Yemeklerde', '40 g', 'Çorbaya, pilava ve salataya çıtır mısır ve bezelye.'),
        ('cilek-tozu', 'Tariflerde', '60 g', 'Smoothie, dondurma ve tatlılara çilek tozu.')]


def home(items, by, base=''):
    img = lambda pid, f: f'{base}img/p/{pid}/{f}.webp'
    # --- 1. kaideler
    pct = lambda v, t: f'{v / t * 100:.3f}%'
    hero_items, spots, lbls = [], '', ''
    for n, (pid, cx, by_, h) in enumerate(PODIUM):
        it = by[pid]
        hero_items.append({'id': pid, 'k': pid, 't': it['short'], 'p': money(it['p']), 'sub': it['sub']})
        w = h * .9
        st = f"left:{pct(cx - w / 2, PODIUM_W)};top:{pct(by_ - h, PODIUM_H)};width:{pct(w, PODIUM_W)};height:{pct(h, PODIUM_H)}"
        spots += (f'<a class="hero__spot{" is-c" if n == PODIUM_C else ""}" href="{base}urun/{pid}.html" style="{st}" data-spot="{n}" data-id="{pid}" data-cx="{cx}" data-by="{by_}" data-h="{h}" '
                  f'aria-label="{E(it["short"])}">{ORB}<span class="hero__tip" aria-hidden="true"><i>3D</i><span class="t-d">{"Fareyle çevir · tıkla, incele" if n == PODIUM_C else "Fareyle çevir · tıkla, seç"}</span><span class="t-t">Kaydır, lezzetini değiştir</span></span></a>')
        lx, ly = PODIUM_LBL[n]
        lbls += (f'<p class="hero__lbl{" is-c" if n == PODIUM_C else ""}" data-lbl="{n}" style="left:{pct(lx, PODIUM_W)};top:{pct(ly, PODIUM_H)}">'
                 f'<b>{E(it["short"])}</b><span>{money(it["p"])}</span></p>')
    c0 = hero_items[PODIUM_C]
    # --- 2. yakından
    mz_items = [by[k] for k in MZ_PICK if k in by]
    mz_data = [{'k': it['id'], 'id': it['id'], 't': it['short'], 'name': it['t'], 'c': it['col_hex'], 'd': it['dk'], 'sub': it['sub'],
                'p': money(it['p']), 'o': money(it['c']) if disc(it) else '', 'av': it['av'], 'line': short_lead(it), 'bg': img(it['id'], 'bg'),
                'f': it['facts']} for it in mz_items]
    x0 = mz_data[0]
    mz_bgs = ''.join(f'<span class="mz__bg{" is-on" if n == 0 else ""}" style="background-image:url({x["bg"]})"></span>' for n, x in enumerate(mz_data))
    mz_tabs = ''.join(f'<button type="button" class="mz__tab{" is-on" if n == 0 else ""}" data-mz="{n}" style="--c:{x["c"]}" aria-label="{E(x["t"])}">'
                      f'<img src="{img(x["id"], "cut-s")}" alt="" width="48" height="60" loading="lazy"><span>{E(x["t"])}</span></button>' for n, x in enumerate(mz_data))
    facts0 = ''.join(f'<li><b>{E(a)}</b><span>{E(b_)}</span></li>' for a, b_ in x0['f'])
    # --- 5. her öğünde
    uses = ''.join(f'''<a class="use" href="{base}urun/{pid}.html" style="--tc:{by[pid]['tile']};--d:{n + 2}" data-r>
        <span class="use__img"><img src="{img(pid, 'cut-s')}" alt="" loading="lazy"></span>
        <span class="use__t">{E(t)}</span><b class="use__n">{E(num)}</b><span class="use__d">{E(d)}</span></a>''' for n, (pid, t, num, d) in enumerate(USES) if pid in by)
    moments = ''.join(f'<li data-r style="--d:{n + 3}">{icon(ic, 26)}<span>{t}</span></li>' for n, (ic, t) in enumerate(MOMENTS))
    # --- 6. tüm ürünler
    jar_cards = ''.join(f'''<article class="sc" style="--c:{s_['tile']}">
        <a class="sc__img" href="{base}urun/{s_['id']}.html"><img src="{img(s_['id'], 'cut-s')}" alt="{E(s_['t'])}" loading="lazy"><span class="sc__n">{E(s_['sub'].split(' · ')[0])}</span></a>
        <div class="sc__body"><h3><a href="{base}urun/{s_['id']}.html">{E(s_['t'])}</a></h3><p class="sc__mix">{E(COL_LABEL[s_['col'][0]])}</p>
        <div class="sc__foot"><p class="price">{price_html(s_)}</p>
        {f"""<button class="sc__add" type="button" data-add="{s_['id']}" aria-label="{E(s_['t'])} sepete ekle">{icon('plus', 18)}</button>""" if s_['av'] else f"""<button class="sc__add" type="button" data-add="{s_['id']}" aria-label="{E(s_['t'])}: gelince haber ver">{icon('bell', 17)}</button>"""}</div></div></article>''' for s_ in sorted(items, key=rank))
    dots = ''.join(f'<button data-fp-go="{n}" aria-label="{E(t)}"><span>{E(t)}</span></button>' for n, (_, t, _) in enumerate(CHAPTERS))
    body = f'''
<div class="fpb" data-fp-bg aria-hidden="true">
  <div class="chb chb--hero"><span class="chb__glow"></span></div>
  <div class="chb chb--mz" style="--fc:{x0['c']};--fd:{x0['d']}" data-mz-bg>{mz_bgs}<span class="mz__veil"></span><p class="mz__word" data-mz-word>{E(x0['t'])}</p></div>
  <div class="chb chb--turn"><span class="turn__ring"></span></div>
  <div class="chb chb--fd"><span class="fd__arc"></span><span class="fd__nuts"></span></div>
  <div class="chb chb--anywhere"></div>
  <div class="chb chb--sets"></div>
  <div class="chb chb--end"><p class="end__word">freshbak</p></div>
</div>
<canvas class="stage3d" data-stage aria-hidden="true"></canvas>
<main class="fpf" id="main" data-fp-fg>

<section class="ch ch--hero" data-ch="anasayfa" data-theme="dark" aria-label="Meyveni seç">
  <div class="hero hero--ped hero--jar hero--fb" data-hero>
    <div class="hero__stage" data-podium data-w="{PODIUM_W}" data-h="{PODIUM_H}" data-horizon="{PODIUM_HZ}" data-center="{PODIUM_C}" data-rim="#fff3c4">
      <img class="hero__bg" src="{base}img/site/hero-stage-x.webp" alt="" width="2952" height="1741" fetchpriority="high">
      <img class="hero__poster" src="{base}img/site/hero-packs.webp" alt="" width="{PODIUM_W}" height="{PODIUM_H}">
      <div class="hero__gl" data-gl aria-hidden="true"></div>
      {spots}
      <h1 class="hero__title" style="top:max({pct(150, PODIUM_H)}, calc(var(--hdr) + 14px))"><span class="ln"><span>Doğanın</span></span><span class="ln"><span><em>çıtır hali.</em></span></span></h1>
      {lbls}
      <div class="hero__bar" style="top:{pct(884, PODIUM_H)}">
        <button class="hero__arr hero__arr--l" type="button" data-hero-step="-1" aria-label="Önceki ürün">{ARR_L}</button>
        <a class="hero__go" href="{base}urun/{c0['id']}.html" data-hero-go><b data-hero-go-n>{E(c0['t'])}</b><i data-hero-go-p>{E(c0['p'])}</i><span data-hero-go-t>Ürünü incele</span>{icon('arrow', 18)}</a>
        <button class="hero__arr hero__arr--r" type="button" data-hero-step="1" aria-label="Sonraki ürün">{ARR_R}</button>
      </div>
    </div>
    <p class="sr">Freshbak Crispy: freeze dry yöntemiyle dondurularak kurutulmuş, doğal, katkısız, şeker ilavesiz çıtır meyveler, sebzeler ve meyve tozları.</p>
    <p class="hero__hint">{icon('leaf', 16)} Doğal · katkısız · şeker ilavesiz</p>
  </div>
  <script type="application/json" data-hero-items>{json.dumps(hero_items, ensure_ascii=False)}</script>
  <button class="scrollcue" type="button" data-fp-next aria-label="Sonraki bölüm"><span>Kaydırın</span><i></i></button>
</section>

<section class="ch ch--mz" data-ch="yakindan" data-theme="dark" aria-label="Yakından bakın">
  <div class="ch__in mz">
    <div class="mz__txt">
      <p class="eyebrow eyebrow--w" data-r style="--d:0">Yakından bakın · <b data-mz-n>01</b> / {len(mz_data):02d}</p>
      <h2 class="mz__name" data-r style="--d:1"><span data-mz-name>{E(x0['t'])}</span></h2>
      <p class="mz__line" data-r style="--d:2" data-mz-line>{E(x0['line'])}</p>
      <ul class="mz__facts" data-r style="--d:3" data-mz-facts>{facts0}</ul>
      <div class="mz__buy" data-r style="--d:4">
        <p class="mz__price"><b data-mz-price>{x0['p']}</b><s data-mz-old>{x0['o']}</s><small data-mz-sub>{E(x0['sub'])}</small></p>
        <button class="btn mz__add" type="button" data-add="{x0['id']}" data-mz-add{'' if x0['av'] else ' hidden'}>{icon('bag', 18)} Sepete ekle</button>
        <a class="btn mz__add mz__tel" href="{CONTACT['tel_href']}" data-mz-tel{' hidden' if x0['av'] else ''}>{icon('phone', 18)} {CONTACT['tel']}</a>
        <a class="mz__more" href="{base}urun/{x0['id']}.html" data-mz-link>Ürünü incele {icon('arrow', 16)}</a>
      </div>
    </div>
    <div class="mz__nav" data-r style="--d:5">
      <button class="mz__arr" type="button" data-mz-prev aria-label="Önceki ürün">{ARR_L}</button>
      <div class="mz__tabs" role="tablist" aria-label="Ürünler">{mz_tabs}</div>
      <button class="mz__arr" type="button" data-mz-next aria-label="Sonraki ürün">{ARR_R}</button>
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
      <h2 class="h2" data-r style="--d:1"><span class="ln"><span>İçinde ne varsa,</span></span><span class="ln"><em>etikette yazar.</em></span></h2>
      <p class="lead" data-r style="--d:2">Poşeti sürükleyip çevirin: arka etikette 100 gramdaki besin değerleri, içindekiler ve üretici bilgisi yer alır. İçindekiler kısmında tek bir şey yazar: dondurularak kurutulmuş meyve.</p>
      <ul class="turn__ticks">
        <li data-r style="--d:3">{icon('check', 18)}<span><b>Katkısız, şeker ilavesiz</b>Ön yüzdeki ibare; meyvenin kendisi, başka bir şey değil.</span></li>
        <li data-r style="--d:4">{icon('check', 18)}<span><b>Kilitli poşet</b>Açtıktan sonra tekrar kapatılarak saklanır.</span></li>
        <li data-r style="--d:5">{icon('check', 18)}<span><b>Torbalı’da üretilir</b>{CONTACT['maker']}, İzmir.</span></li>
      </ul>
      <div class="turn__btns" data-r style="--d:6" role="group" aria-label="Paket yüzü"><button type="button" data-face="front">Ön yüz</button><button type="button" class="is-on" data-face="back">Arka yüz</button><button type="button" data-face="spin">{icon('rotate', 15)} 360°</button></div>
    </div>
  </div>
</section>

<section class="ch ch--fd" data-ch="freeze-dry" data-theme="light" aria-label="Freeze dry nedir?">
  <div class="ch__in fd">
    <div class="fd__copy">
      <p class="eyebrow" data-r style="--d:0">Freeze dry nedir?</p>
      <h2 class="h2" data-r style="--d:1"><span class="ln"><span>Sadece suyunu</span></span><span class="ln"><em>alıyoruz.</em></span></h2>
      <p class="lead" data-r style="--d:2">Freshbak, meyveyi dondurarak kurutma (freeze-dry) yöntemiyle kurutur: meyve dondurulur ve suyu alınır. Sonuç, aromasından ödün vermeyen, çıtır çıtır, hiçbir katkı maddesi eklenmemiş bir atıştırmalık.</p>
      <a class="btn btn--primary" href="{base}hakkimizda.html" data-r style="--d:3">Hikayemizi okuyun {icon('arrow', 18)}</a>
    </div>
    <ol class="fd__steps" data-r style="--d:4">
      <li><span class="fd__ic">{icon('snow', 26)}</span><span class="fd__n">01</span><b>Dondurulur</b><p>Taze meyve dondurularak kurutmaya hazırlanır.</p></li>
      <li><span class="fd__ic">{icon('drop', 26)}</span><span class="fd__n">02</span><b>Suyu alınır</b><p>Dondurulmuş meyvenin yalnızca suyu alınır.</p></li>
      <li><span class="fd__ic">{icon('leaf', 26)}</span><span class="fd__n">03</span><b>Çıtır kalır</b><p>Kilitli poşette, yanınızda taşıyabileceğiniz boyda.</p></li>
    </ol>
    <div class="fd__orbit" aria-hidden="true">
      <svg viewBox="0 0 200 200"><circle class="fd__track" cx="100" cy="100" r="94"/><circle class="fd__prog" cx="100" cy="100" r="94" pathLength="100"/></svg>
      <span class="fd__chip fd__chip--a"><b>0</b> katkı</span>
      <span class="fd__chip fd__chip--b"><b>0</b> şeker ilavesi</span>
    </div>
    <p class="fd__big"><b data-to="54" data-pre="~" data-fd-n>~54</b><span><span data-fd-lbl>kalori</span> <small data-fd-sub>(1 paket çilek, 15 g)</small></span></p>
  </div>
</section>

<section class="ch ch--any" data-ch="her-an" data-theme="light" aria-label="Her an yanında">
  <div class="ch__in any">
    <div class="any__copy">
      <p class="eyebrow" data-r style="--d:0">Her an yanında</p>
      <h2 class="h2" data-r style="--d:1"><span class="ln"><span>Bir poşet,</span></span><span class="ln"><em>bin bir kullanım.</em></span></h2>
      <ul class="any__list">{moments}</ul>
    </div>
    <div class="uses">{uses}</div>
  </div>
</section>

<section class="ch ch--sets" data-ch="urunler" data-theme="light" aria-label="Tüm ürünler">
  <div class="ch__in sets">
    <div class="sets__head">
      <div><p class="eyebrow" data-r style="--d:0">Tüm ürünler</p>
      <h2 class="h2" data-r style="--d:1"><span class="ln"><span>Çilekten limona,</span></span><span class="ln"><em>{len(items)} çıtır lezzet.</em></span></h2></div>
      <div class="sets__nav" data-r style="--d:2"><button class="mz__arr mz__arr--d" type="button" data-sets-prev aria-label="Önceki">{ARR_L}</button><button class="mz__arr mz__arr--d" type="button" data-sets-next aria-label="Sonraki">{ARR_R}</button><a class="lnk" href="{base}magaza.html">Mağazaya git {icon('arrow', 16)}</a></div>
    </div>
    <div class="sets__track" data-sets data-r style="--d:3">{jar_cards}</div>
  </div>
</section>

<section class="ch ch--end" data-ch="bulten" data-theme="dark" aria-label="Bülten ve iletişim">
  <div class="ch__in end ftr">
    <div class="end__top">
      <div class="end__news">
        <p class="eyebrow eyebrow--w" data-r style="--d:0">Aramıza katılın</p>
        <h2 class="h2 h2--w" data-r style="--d:1"><span class="ln"><span>Yeni ürünlerden</span></span><span class="ln"><em>ilk siz haberdar olun.</em></span></h2>
        <form class="news" action="#" method="post" data-demo data-r style="--d:2">
          <label class="sr" for="news-mail">E-posta adresiniz</label>
          <input id="news-mail" type="email" required placeholder="E-posta adresiniz" autocomplete="email">
          <button class="btn btn--gold" type="submit">Abone ol</button>
        </form>
      </div>
      <a class="end__wa" href="{CONTACT['tel_href']}" data-r style="--d:3">{icon('phone', 30)}<span><small>Sipariş, toptan ve ihracat için</small><b>{CONTACT['tel']}</b></span>{icon('arrow', 20)}</a>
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
    title = 'Freshbak Crispy | Freeze dried çıtır meyveler ve meyve tozları'
    desc = 'Freshbak Crispy: freeze dry yöntemiyle kurutulmuş doğal, katkısız, şeker ilavesiz çıtır çilek, ahududu, yaban mersini, incir, karadut ve meyve tozları.'
    extra = (f'<link rel="preload" as="script" href="{base}js/vendor/three.min.js"><link rel="preload" as="image" href="{base}img/site/hero-stage-x.webp">')
    return (head(title, desc, base, '', extra) + '<body class="pg-home is-fp">\n' + header(base) + body + tail(base, scripts))


# ------------------------------------------------------------------ mağaza
def shop(items, cols, base=''):
    cnt = lambda pred: sum(1 for i in items if pred(i))
    pills = [('', 'Tümü', len(items))]
    pills += [(f'c:{c}', COL_LABEL[c], cnt(lambda i, c=c: c in i['col'])) for c in FILTER_COLS if cnt(lambda i, c=c: c in i['col'])]
    pills += [(f'tag:{t}', l, cnt(lambda i, t=t: t in tags_of(i))) for t, l in TAGS if t in ('cok-satan', 'yeni')]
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
            <option value="name">A–Z</option>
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
    return page("Mağaza | Freshbak Crispy",
                "Freshbak Crispy ürünleri: freeze dried çıtır meyveler, mısır bezelye ve meyve tozları.",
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
PST_GROUPS = [('tum', 'Tümü'), ('meyveler', 'Meyveler'), ('tozlar', 'Tozlar'), ('sebzeler', 'Sebzeler')]


def pst_group(it):
    return it['col'][0]


def pst_order(items):
    g = [k for k, _ in PST_GROUPS[1:]]
    return sorted(items, key=lambda i: (g.index(pst_group(i)), rank(i), i['t']))


def short_lead(it):
    d = it['d'] or []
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
    f = it.get('facts') or []
    out = [kind_label(it)] + [f'{a} {b}' for a, b in f[:2]] + ([it['net']] if it.get('net') and it['net'] not in ' '.join(a for a, _ in f[:2]) else [])
    return [x for k, x in enumerate(out) if x and x not in out[:k]]


def pst_item(it, base):
    d = disc(it)
    return {
        'id': it['id'], 't': it['t'], 'g': pst_group(it), 'k': it['k'], 'b': it['b'],
        'eye': f"Freshbak Crispy · {COL_LABEL[it['col'][0]]}", 'lead': short_lead(it), 'facts': pst_chips(it),
        'f': list(it['col']) + tags_of(it),
        'p': money(it['p']), 'c': money(it['c']) if d else '', 'd': d, 'av': it['av'], 'v': it['v'],
        'bgl': it.get('bgl') or '#e9c9a6', 'bgc': it.get('bgc') or '#2a150d', 'd3': has3d(it),
    }


def pst_data_js(items, base='../'):
    data = [pst_item(i, base) for i in pst_order(items)]
    return ('/* Otomatik üretildi: tools/pages.py — ürün sergisi verisi */\nwindow.SADEF_PST={"groups":'
            + json.dumps(PST_GROUPS, ensure_ascii=False) + ',"items":' + json.dumps(data, ensure_ascii=False) + '};\n')


ARR_L = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
ARR_R = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def pst_price(P):
    if not P['av']:
        return f'<b class="is-out">{P["p"]}</b><span class="ask">{ASK}</span>'
    return f'<b>{P["p"]}</b>' + (f'<s>{P["c"]}</s><span class="pst__off">%{P["d"]} indirim</span>' if P['d'] else '')


FRUIT_SLUG = str.maketrans('çğıöşüÇĞİÖŞÜ ', 'cgiosuCGIOSU-')


def fruit_slug(it):
    f = (it['fruit'] or '').strip()
    return f.lower().replace('İ', 'i').translate(FRUIT_SLUG) if f else ''


def tr_lower(t):
    return t.replace('I', 'ı').replace('İ', 'i').lower()


def inside(it, base):
    """Ürün detayı: poşetin büyük kesimi kendi renginde zemin üstünde + etiketten öne çıkanlar."""
    pid = it['id']
    word = it.get('short') or it['t']
    media = f'<div class="pin__kb pin__kb--jar" aria-hidden="true" style="background-image:url({base}img/p/{pid}/bg.webp)"></div>'
    head = f'Etikette yazan, <em>poşette olan.</em>'
    ticks = [(f'{a} {b}', '') for a, b in (it.get('facts') or [])]
    nut = it.get('nut')
    if nut:
        ticks.append(('Besin değerleri arka etikette', f'100 gramında {fmt_n(nut["kcal"])} kcal, {fmt_n(nut["lif"])} g lif, {fmt_n(nut["seker"])} g şeker (meyvenin kendi şekeri).'))
    ticks.append(('Torbalı’da üretilir', f'{CONTACT["maker"]}, İzmir.'))
    desc = (it['d'] or [''])[0]
    m = re.search(r'^(.{30,320}?[.!])(\s|$)', desc)
    lead = m.group(1) if m else short_lead(it)
    tick_html = ''.join(f'<li>{icon("check", 18)}<span><b>{E(a)}</b>{E(b_)}</span></li>' for a, b_ in ticks)
    return f'''<section class="pin" style="--c:{it.get('bgl') or '#f4d6c8'}">
  <div class="wrap pin__in">
    <figure class="pin__media" data-pin>
      {media}
      <figcaption class="pin__cap"><span class="pin__live"><i></i>Freshbak Crispy</span><b>{E(it['t'])}</b></figcaption>
      <img class="pin__pack" src="{base}img/p/{pid}/cut.webp" alt="" loading="lazy">
    </figure>
    <div class="pin__copy" data-reveal>
      <p class="eyebrow">Freshbak Crispy · {E(COL_LABEL[it['col'][0]])}</p>
      <h2 class="pin__h">{head}</h2>
      <p class="pin__lead">{E(lead)}</p>
      <ul class="pin__ticks">{tick_html}</ul>
    </div>
  </div>
</section>'''


def fmt_n(v):
    return (f'{v:.1f}'.rstrip('0').rstrip('.') if isinstance(v, float) else str(v)).replace('.', ',')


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
    buy = (f'''<div class="pst__buy" data-buy{'' if it['av'] else ' hidden'}>
        <div class="pst__qty" data-qty-wrap><button type="button" data-qty-dec aria-label="Azalt">{icon('minus', 16)}</button><input type="number" min="1" max="99" value="1" data-qty aria-label="Adet"><button type="button" data-qty-inc aria-label="Arttır">{icon('plus', 16)}</button></div>
        <button class="pst__add" type="button" data-add="{pid}" data-with-qty>{icon('bag', 19)}<span>Sepete ekle</span></button>
      </div>''')
    oos = f'<p class="pst__oos" data-oos{"" if not it["av"] else " hidden"}>Bu ürün şu an tükendi. Stoğa girince haber almak için: <a href="{CONTACT["tel_href"]}">{CONTACT["tel"]}</a></p>'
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
  {'<h1 class="sr-only">Mağaza — Freshbak Crispy ürünleri</h1>' if shop else ''}
  <div class="pst__bg" aria-hidden="true"><span class="pst__bgl is-on" style="background-image:url({img('bg')})"></span><span class="pst__bgl"></span></div>
  <div class="pst__view">
    <div class="v3d v3d--single pst__gl" id="p3d" data-id="{pid if has3d(it) else ''}" role="img" aria-label="Poşetin 3D görünümü: sürükleyerek çevirin">{stage3d}</div>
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
    desc_html = ''.join(f'<p>{E(x)}</p>' for x in desc)
    nut = ''
    if it.get('nut'):
        rows = [('Enerji', f"{fmt_n(it['nut']['kcal'])} kcal / {fmt_n(it['nut']['kj'])} kJ")]
        for lab, k in [('Yağ', 'yag'), ('Doymuş yağ', 'doymus'), ('Karbonhidrat', 'karb'), ('Şekerler', 'seker'), ('Lif', 'lif'), ('Protein', 'protein'), ('Tuz', 'tuz')]:
            if k in it['nut']:
                rows.append((lab, f"{fmt_n(it['nut'][k])} g"))
        trs = ''.join(f'<tr{" class=sub" if l in ("Doymuş yağ", "Şekerler") else ""}><th scope="row">{l}</th><td>{v}</td></tr>' for l, v in rows)
        nut = f'''<details class="acc"><summary>Besin değerleri (100 g){icon('plus', 18)}</summary><div class="acc__body">
          <table class="ntab"><tbody>{trs}</tbody></table>
          <p class="muted small">Kaynak: poşetin arka etiketindeki besin değeri tablosu (100 g). Güncel değerler için lütfen ambalajı esas alın.</p></div></details>'''
    use = ''
    if it.get('use'):
        use = f'''<details class="acc"><summary>Nasıl tüketilir?{icon('plus', 18)}</summary><div class="acc__body"><ul class="uselist">{''.join(f'<li>{E(u)}</li>' for u in it['use'])}</ul></div></details>'''
    gallery = ''.join(f'<button type="button" class="pgal__i" data-zoom="{img(i)}" aria-label="Fotoğraf {i + 1}"><img src="{img(i, "-s")}" alt="{E(it["t"])} fotoğraf {i + 1}" loading="lazy"></button>' for i in range(it['n']))
    rel_html = '\n'.join(card(r, base) for r in related(it, items))
    canon_url = f'{SITE_URL}/urun/{pid}.html' if SITE_URL else None
    ld = {
        '@context': 'https://schema.org', '@type': 'Product', 'name': it['t'],
        'image': [f'{base}img/p/{pid}/{i}.webp' for i in range(min(4, it['n']))], 'description': ' '.join(desc)[:500] or it['t'],
        'brand': {'@type': 'Brand', 'name': it['b']}, 'sku': it['id'],
    }
    if it['p']:
        ld['offers'] = {'@type': 'Offer', 'priceCurrency': 'TRY', 'price': f'{it["p"]:.2f}', 'availability': 'https://schema.org/' + ('InStock' if it['av'] else 'OutOfStock'),
                        'url': canon_url or ''}
    body = showcase(it, items, base) + f'''
{inside(it, base).replace('<section class="pin"', '<section data-ch="detay" data-detail="pin" class="pin"', 1)}
<section class="sec sec--tight pinfo" data-ch="bilgi" data-detail="info">
  <div class="wrap pmore">
    <div>
      <p class="eyebrow">Ürün bilgisi</p><h2 class="h2">Açıklama ve <em>besin değerleri</em></h2>
      <div class="pgal">{gallery}</div>
      <ul class="assure">
        <li>{icon('truck', 20)}<span><b>{FREE_SHIP} ₺ ve üzeri ücretsiz kargo</b> freshbak.com’daki kargo koşulu</span></li>
        <li>{icon('factory', 20)}<span><b>Torbalı’da üretilir</b> {CONTACT['maker']}, İzmir</span></li>
      </ul>
    </div>
    <div class="accs">
      <details class="acc" open><summary>Ürün açıklaması{icon('plus', 18)}</summary><div class="acc__body">{desc_html}</div></details>
      {nut}
      {use}
      <details class="acc"><summary>Teslimat ve iade{icon('plus', 18)}</summary><div class="acc__body">
        <p>Siparişleriniz özenle paketlenip hızlıca kargoya verilir. {FREE_SHIP} ₺ ve üzeri siparişlerde kargo ücretsizdir.</p>
        <p>Sorularınız, toptan ve ihracat talepleriniz için: <a href="{CONTACT['tel_href']}">{CONTACT['tel']}</a> · <a href="{CONTACT['mail_href']}">{CONTACT['mail']}</a>.</p>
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
  {f'<button class="btn btn--primary btn--sm" type="button" data-add="{pid}">Sepete ekle</button>' if it['av'] else f'<button class="btn btn--primary btn--sm" type="button" data-add="{pid}">Gelince haber ver</button>'}
</div></div>
'''
    scripts = (f'<script src="{base}js/pst-data.js"></script>\n<script src="{base}js/vendor/three.min.js" defer></script>\n'
               f'<script src="{base}js/viewer3d.js" defer></script>')
    ldj = json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')
    title = f"{it['t']} | Freshbak Crispy"
    meta = (P['lead'] or it['t'])[:155]
    return page(title, meta, base, f'urun/{pid}.html', body, extra_head=f'<script type="application/ld+json">{ldj}</script><link rel="preload" as="image" href="{img("bg")}">',
                scripts=scripts, og_img=f'{base}img/p/{pid}/0.webp', cls='pg-product pg-solid')


# ------------------------------------------------------------------ kurumsal
def about(items, by, base=''):
    cats = [('Çıtır meyveler', 'Çilek, ahududu, yaban mersini, böğürtlen, karadut, incir, elma, muz ve lime.'),
            ('Çıtır sebzeler', 'Çorbaya, pilava ve salataya mısır ve bezelye.'),
            ('Meyve tozları', 'Çilek, ahududu, böğürtlen, karadut, incir, muz, şeftali, lime ve limon tozu.'),
            ('Kilitli poşetler', 'Açtıktan sonra tekrar kapatılan, yanınızda taşıyabileceğiniz paketler.')]
    cath = ''.join(f'<li data-reveal><b>{E(a)}</b><span>{E(b_)}</span></li>' for a, b_ in cats)
    picks = [by[k] for k in ['cilek', 'ahududu', 'yaban-mersini', 'cilek-tozu'] if k in by]
    body = f"""
<section class="phero phero--light phero--nm">
  <div class="wrap phero__in">
    {crumbs(base, [('Hikayemiz', None)])}
    <p class="eyebrow eyebrow--gold">eat &amp; be happy</p>
    <h1 class="h1">Hikayemiz</h1>
    <p class="lead">Bilinçli, sağlığına önem verenler için tadına doyamayacağınız çıtır çıtır, doğal, enfes bir lezzet yarattık: katkı maddesi içermeyen, damak tadınızı şenlendirecek, sağlıklı atıştırmalığın keyfini çıkarın.</p>
  </div>
  <div class="phero__jars" aria-hidden="true"><img src="{base}img/p/ahududu/cut.webp" alt=""><img src="{base}img/p/cilek/cut.webp" alt=""><img src="{base}img/p/yaban-mersini/cut.webp" alt=""></div>
</section>
<section class="sec">
  <div class="wrap split">
    <div data-reveal><p class="eyebrow">Farkımız lezzetimizde</p><h2 class="h2">Dalından,<br><em>poşetinize.</em></h2></div>
    <div class="prose" data-reveal>
      <p>Freshbak Organik Doğal Gıda, İzmir’in Torbalı ilçesindeki Pancar Organize Sanayi Bölgesi’nde üretim yapıyor ve ürünlerini <b>Freshbak Crispy</b> markasıyla sunuyor.</p>
      <p>Paketlerimizin arka yüzündeki ifadeyle: “Türkiye’de bir ilk, dondurularak kurutma metodu ile dalından öz besin değerlerini ve formunu kaybetmeden size ve sevdiklerinize…”</p>
      <p>Meyvenin yalnızca suyunu alıyoruz; şeker, koruyucu ya da katkı maddesi eklemiyoruz. İçindekiler kısmında tek satır yazar: dondurularak kurutulmuş meyve.</p>
    </div>
  </div>
  <div class="wrap">
    <ol class="steps steps--4">
      <li data-reveal><span class="steps__n">01</span>{icon('leaf', 28)}<b>Dalından</b><p>Paketteki ifadeyle: dalından, öz besin değerleriyle.</p></li>
      <li data-reveal><span class="steps__n">02</span>{icon('snow', 28)}<b>Dondurulur</b><p>Freeze dry: dondurularak kurutma.</p></li>
      <li data-reveal><span class="steps__n">03</span>{icon('drop', 28)}<b>Suyu alınır</b><p>Aromasından ödün vermeden, çıtır çıtır.</p></li>
      <li data-reveal><span class="steps__n">04</span>{icon('sun', 28)}<b>Yanınızda</b><p>Kilitli poşette; kahvaltıda, sporda, okulda.</p></li>
    </ol>
  </div>
</section>
<section class="sec sec--tint">
  <div class="wrap split">
    <div data-reveal>
      <p class="eyebrow">Ürün grupları</p><h2 class="h2">Meyve, sebze<br><em>ve meyve tozu.</em></h2>
      <p class="lead">Atıştırmalık çıtır meyvelerden smoothie ve tatlılara katılan meyve tozlarına kadar.</p>
    </div>
    <ul class="adv adv--cats">{cath}</ul>
  </div>
</section>
<section class="sec">
  <div class="wrap">
    <div class="sec__head"><div><p class="eyebrow">Çok satanlar</p><h2 class="h2">Freshbak poşetleri</h2></div><a class="more" href="{base}magaza.html">Tüm ürünler {icon('arrow', 18)}</a></div>
    <div class="grid grid--4 grid--tiles">{''.join(card(i, base) for i in picks)}</div>
  </div>
</section>
"""
    return page("Hikayemiz | Freshbak Crispy",
                "Freshbak Crispy: İzmir Torbalı’da freeze dry yöntemiyle üretilen doğal, katkısız, şeker ilavesiz çıtır meyveler ve meyve tozları.",
                base, 'hakkimizda.html', body, active='hakkimizda.html', cls='pg-fd')


def contact(base=''):
    body = f"""
<section class="shead">
  <div class="wrap">
    {crumbs(base, [('İletişim', None)])}
    <h1 class="h1 h1--sm">Bize ulaşın</h1>
    <p class="lead">Sipariş, toptan, ihracat ve diğer talepleriniz için bizi arayabilir, e-posta gönderebilir ya da formu doldurabilirsiniz.</p>
  </div>
</section>
<section class="sec sec--tight">
  <div class="wrap contact">
    <div class="contact__cards">
      <a class="ccard" href="{CONTACT['tel_href']}">{icon('phone', 26)}<span>Telefon</span><b>{CONTACT['tel']}</b><em>Hemen arayın {icon('arrow', 16)}</em></a>
      <a class="ccard" href="{CONTACT['mail_href']}">{icon('mail', 26)}<span>E-posta</span><b>{CONTACT['mail']}</b><em>Yazın {icon('arrow', 16)}</em></a>
      <a class="ccard" href="https://www.google.com/maps/search/?api=1&query=Pancar+Organize+Sanayi+B%C3%B6lgesi+Torbal%C4%B1" target="_blank" rel="noopener">{icon('pin', 26)}<span>Adres</span><b>{CONTACT['maker']}</b><em>{CONTACT['addr']}</em></a>
      <a class="ccard" href="{CONTACT['ig_href']}" target="_blank" rel="noopener">{icon('insta', 26)}<span>Instagram</span><b>{CONTACT['ig']}</b></a>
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
      <p class="muted small">Önizleme: form yayında e-posta altyapısına bağlanır.</p>
    </form>
  </div>
</section>
"""
    return page("İletişim | Freshbak Crispy", f"Freshbak Crispy iletişim: {CONTACT['tel']} · {CONTACT['addr']}.", base, 'iletisim.html', body, active='iletisim.html', cls='pg-contact')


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
    return page("Sayfa bulunamadı | Freshbak Crispy", 'Aradığınız sayfa bulunamadı.', base, '404.html', body, cls='pg-404')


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
    out('hakkimizda.html', about(items, by))
    out('iletisim.html', contact())
    out('404.html', notfound(items, '/' if SITE_URL else ''))
    for it in items:
        out(f'urun/{it["id"]}.html', product(it, items))
    out('js/pst-data.js', pst_data_js(items))
    robots = 'User-agent: *\nDisallow: /\n'   # tasarım önizlemesi: arama motorlarına kapalı
    if SITE_URL:
        urls = ['', 'magaza.html', 'hakkimizda.html', 'iletisim.html'] + [f'urun/{i["id"]}.html' for i in items]
        sm = ''.join(f'<url><loc>{SITE_URL}/{u}</loc></url>' for u in urls)
        out('sitemap.xml', f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
        robots += f'Sitemap: {SITE_URL}/sitemap.xml\n'
    out('robots.txt', robots)
    print(f'sayfalar: 6 + {len(items)} ürün sayfası yazıldı')
