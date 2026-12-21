"""Natuva demo sitesi — HTML sayfa üreticisi.
python3 tools/pages.py → index, magaza, urun/*, hikaye, iletisim, 404
"""
import json, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / 'tools' / 'catalog.json').read_text())
ITEMS = DATA['items']
BY = {i['id']: i for i in ITEMS}
CATS = DATA['cats']
TAGS = DATA['tags']
E = html.escape

CONTACT = dict(
    wa='905013570661', phone='0501 357 06 61', place='Online satış deposu: Maçka / Trabzon',
    ig='https://www.instagram.com/natuvakokuluzum', fb='https://www.facebook.com/natuvakokuluzum',
    yt='https://www.youtube.com/@natuvakokuluzum', li='https://www.linkedin.com/company/natuvakokuluzum/',
)

ICON = {
    'bag': '<svg viewBox="0 0 24 24"><path d="M5 8h14l-1 12H6L5 8Z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg>',
    'arrow': '<svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    'left': '<svg viewBox="0 0 24 24"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>',
    'close': '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg>',
    'wa': '<svg viewBox="0 0 24 24"><path d="M4 20l1.3-4.2A8 8 0 1 1 8.4 19L4 20Z"/><path d="M9 9.5c.3 1.8 2.2 4 4.4 4.6l1.2-1.1 1.9.9c-.2 1-1 1.7-2 1.7-3.4-.3-6.4-3.3-6.6-6.7 0-1 .7-1.8 1.7-2l.9 1.9-1.1 1.2"/></svg>',
    'ig': '<svg viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="5"/><circle cx="12" cy="12" r="3.6"/><circle cx="17" cy="7" r=".6"/></svg>',
    'fb': '<svg viewBox="0 0 24 24"><path d="M14 8h2.5V4.5H14A4 4 0 0 0 10 8.5V11H7.5v3.5H10V21h3.5v-6.5H16l.5-3.5h-3V8.8c0-.5.3-.8.8-.8Z"/></svg>',
    'yt': '<svg viewBox="0 0 24 24"><rect x="3" y="6" width="18" height="12" rx="4"/><path d="M10.5 9.5v5l4-2.5-4-2.5Z"/></svg>',
    'li': '<svg viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="3"/><path d="M8 10.5V16M8 8v.01M11.5 16v-3.2c0-1.4 1-2.3 2.2-2.3s2 .9 2 2.3V16M11.5 10.5V16"/></svg>',
    'leaf': '<svg viewBox="0 0 48 48"><path d="M10 38c0-16 10-26 28-28-1 18-11 28-27 28"/><path d="M10 38 28 20"/></svg>',
    'drop': '<svg viewBox="0 0 48 48"><path d="M24 7c7 9 12 15.5 12 22a12 12 0 0 1-24 0c0-6.5 5-13 12-22Z"/><path d="M14 34 34 14"/></svg>',
    'shield': '<svg viewBox="0 0 48 48"><path d="M24 6 38 11v11c0 9-6 16-14 20-8-4-14-11-14-20V11l14-5Z"/><path d="m17 24 5 5 9-10"/></svg>',
    'hand': '<svg viewBox="0 0 48 48"><path d="M16 26V12a2.5 2.5 0 0 1 5 0v11M21 22V9a2.5 2.5 0 0 1 5 0v13M26 22v-10a2.5 2.5 0 0 1 5 0v14M31 24v-6a2.5 2.5 0 0 1 5 0v10c0 7-5 12-11 12h-2c-4 0-7-2-9-5l-5-8a2.5 2.5 0 0 1 4-3l3 3"/></svg>',
    'truck': '<svg viewBox="0 0 24 24"><path d="M3 7h11v9H3zM14 10h4l3 3v3h-7"/><circle cx="7" cy="17.5" r="1.6"/><circle cx="17" cy="17.5" r="1.6"/></svg>',
    'gift': '<svg viewBox="0 0 24 24"><rect x="4" y="9" width="16" height="11" rx="1"/><path d="M3 9h18M12 9v11M12 9c-2-4-6-4-6-1.5S10 9 12 9Zm0 0c2-4 6-4 6-1.5S14 9 12 9Z"/></svg>',
    'rot': '<svg viewBox="0 0 24 24"><path d="M4 12a8 8 0 0 1 14-5.3M20 12a8 8 0 0 1-14 5.3"/><path d="M18 3v4h-4M6 21v-4h4"/></svg>',
    'search': '<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="6"/><path d="m20 20-4.5-4.5"/></svg>',
    'pin': '<svg viewBox="0 0 24 24"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
}


def tl(v):
    s = f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    if s.endswith(',00'):
        s = s[:-3]
    return s + ' TL'


def head(title, desc, base, page, extra=''):
    return f'''<!doctype html>
<html lang="tr" data-base="{base}" data-page="{page}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#2a0f22">
<link rel="icon" href="{base}img/site/favicon.png">
<link rel="preload" href="{base}fonts/cormorant-garamond-600-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}fonts/fonts.css">
<link rel="stylesheet" href="{base}css/site.css">
{extra}</head>
'''


def header(base, active='', solid=False):
    nav = [('magaza.html', 'Ürünler', 'magaza'), ('magaza.html?c=hediye', 'Hediye Kutuları', 'hediye'),
           ('hikaye.html', 'Hikayemiz', 'hikaye'), ('iletisim.html', 'İletişim', 'iletisim')]
    links = ''.join(f'<a href="{base}{h}" class="{"is-on" if k == active else ""}">{t}</a>' for h, t, k in nav)
    return f'''<header class="hdr{' hdr--solid' if solid else ''}" data-hdr>
  <a class="hdr__logo" href="{base}index.html" aria-label="NATUVA ana sayfa">
    <img class="hdr__logo-c" src="{base}img/site/logo-cream.webp" alt="NATUVA" width="200" height="83">
    <img class="hdr__logo-g" src="{base}img/site/logo-gold.webp" alt="" width="200" height="83">
  </a>
  <nav class="hdr__nav" aria-label="Ana menü">{links}</nav>
  <div class="hdr__act">
    <a class="hdr__ico" href="https://wa.me/{CONTACT['wa']}" target="_blank" rel="noopener" aria-label="WhatsApp">{ICON['wa']}</a>
    <button class="hdr__cart" data-cart-open aria-label="Sepet">{ICON['bag']}<b data-cart-count>0</b></button>
    <button class="hdr__burger" data-menu aria-label="Menü"><i></i><i></i></button>
  </div>
</header>
<div class="mnav" data-mnav>
  <nav>{''.join(f'<a href="{base}{h}">{t}</a>' for h, t, k in nav)}</nav>
  <p>WhatsApp <a href="https://wa.me/{CONTACT['wa']}">{CONTACT['phone']}</a></p>
</div>
'''


def cart_drawer(base):
    return f'''<aside class="cart" data-cart aria-label="Sepet" aria-hidden="true">
  <div class="cart__bg" data-cart-close></div>
  <div class="cart__panel">
    <div class="cart__top"><h3>Sepetiniz</h3><button data-cart-close aria-label="Kapat">{ICON['close']}</button></div>
    <div class="cart__ship" data-ship></div>
    <div class="cart__list" data-cart-list></div>
    <div class="cart__foot">
      <div class="cart__sum"><span>Ara toplam</span><b data-cart-total>0 TL</b></div>
      <button class="btn btn--dark btn--block" data-checkout>Siparişi tamamla</button>
      <p class="cart__note">İlk siparişe özel %30 indirim · 2500 TL üzeri ücretsiz kargo</p>
    </div>
  </div>
</aside>
<div class="toast" data-toast></div>
'''


def footer(base, compact=False):
    cats = ''.join(f'<a href="{base}magaza.html?c={c["id"]}">{c["name"]}</a>' for c in CATS)
    soc = ''.join(f'<a href="{CONTACT[k]}" target="_blank" rel="noopener" aria-label="{n}">{ICON[k]}</a>' for k, n in (('ig', 'Instagram'), ('fb', 'Facebook'), ('yt', 'YouTube'), ('li', 'LinkedIn')))
    return f'''<footer class="ftr{' ftr--compact' if compact else ''}">
  <div class="ftr__grid">
    <div class="ftr__brand">
      <img src="{base}img/site/logo-cream.webp" alt="NATUVA" width="220" height="91" loading="lazy">
      <p>Karadeniz’in pestisitsiz kokulu üzümünden (Isabella), katkısız ve sınırlı üretim lezzetler.</p>
      <div class="ftr__soc">{soc}</div>
    </div>
    <div class="ftr__col"><h6>Ürünler</h6>{cats}</div>
    <div class="ftr__col"><h6>NATUVA</h6><a href="{base}hikaye.html">Hikayemiz</a><a href="{base}hikaye.html#baglar">Üzüm bağlarımız</a><a href="{base}hikaye.html#emanet">Bize emanet</a><a href="{base}iletisim.html">İletişim</a></div>
    <div class="ftr__col ftr__news"><h6>Aramıza hoş geldin</h6><p>E-posta adresini bırak, ilk siparişine %30 indirim kodu gelsin.</p>
      <form class="news" data-news><input type="email" required placeholder="E-posta adresiniz" aria-label="E-posta"><button class="btn btn--gold">Kayıt ol</button></form>
      <p class="ftr__wa">{ICON['wa']} <a href="https://wa.me/{CONTACT['wa']}">{CONTACT['phone']}</a></p></div>
  </div>
  <div class="ftr__bar"><span>© 2026 NATUVA · Kokulu Üzüm · Trabzon</span><span>Tasarım önizlemesidir — fiyat ve stoklar natuva.com.tr’den alınmıştır.</span></div>
</footer>
'''


def scripts(base, *extra):
    s = ['js/data.js', 'js/app.js'] + list(extra)
    return ''.join(f'<script src="{base}{x}"></script>' for x in s)


def lines(*ls):
    """Satır maskeli başlık: her satır ayrı kayar."""
    return ''.join(f'<span class="ln"><span>{l}</span></span>' for l in ls)


def chip(t):
    return f'<span class="chip">{t}</span>'


# =================================================================== ANA SAYFA
HERO = [
    dict(id='uzum-suyu-720', bg=('#5e1d3b', '#22091a'), k='Karadeniz’in kokulu üzümü',
         t=('Kokulu üzümün', '<em>en saf hali.</em>'),
         p='Sinop’tan Artvin’e, evlerin önündeki asmalardan elle toplanan pestisitsiz Isabella üzümü. Şeker yok, katkı yok; yalnızca üzüm.'),
    dict(id='uzum-suyu-minikler', bg=('#de5a44', '#7a2316'), k='Yeni · Minikler serisi',
         t=('Miniklere', '<em>%100 üzüm.</em>'),
         p='Şeker ilavesiz, koruyucusuz. Beslenme çantasının en neşeli şişesi; içinde yalnızca üzümün kendi şekeri var.'),
    dict(id='marmelat', bg=('#6f5896', '#291d3d'), k='Kahvaltının yıldızı',
         t=('Buhar kazanında,', '<em>sabırla pişti.</em>'),
         p='Kokulu üzüm ve kendi suyu; katkısız, koruyucusuz, geleneksel tarifle. Tahinle, peynirle, sıcak ekmekle.'),
    dict(id='sade-koruk-tursusu-500', bg=('#3f6b52', '#132219'), k='Fermente · Katkısız',
         t=('Kütür kütür,', '<em>Karadeniz usulü.</em>'),
         p='Kokulu üzüm koruğu, kaya tuzu ve defne yaprağı. Kahvaltıda, mezede, sarmaların arasında.'),
]

GUN = [
    ('marmelat-bread', 'Sabah', 'Marmelatlı kahvaltı'),
    ('pour', 'Öğlen', 'Buz gibi üzüm suyu'),
    ('koruk-plate', 'Akşam', 'Koruk turşusu, meze'),
    ('pepecura', 'Tatlı', 'Pepeçura'),
    ('eksi-ice', 'Mutfak', 'Koruk ekşili serinlik'),
]

REVIEWS = [
    ('Hande R.', 'Marmelat harika, çok güzel kıvamda. Şişeler, renkler… değiştirmeyin. Ben de gıda mühendisiyim; bu farkındalıkla desteklemek istedim.'),
    ('Tuğsem Y. D.', 'Denemek için tanışma paketinizi aldım. Bitmesin diye azar azar içiyorum.'),
    ('Bilge K.', 'Ürünlerin güzelliği, gönderi hızınız ve duyarlı bakış açınız için ayrı ayrı teşekkürler. Her şey çok güzeldi.'),
    ('Şule Ü.', 'Marmelatı kahvaltıda yedim, lezzeti süper. Çok teşekkür ederim.'),
]

FAV = ['uzum-suyu-720', 'uzum-suyu-minikler', 'marmelat', 'koruk-eksisi', 'sade-koruk-tursusu-500', 'acili-koruk-tursusu-500',
       'uzum-suyu-250', 'misir-unu', 'sade-koruk-tursusu-300', 'acili-koruk-tursusu-300']
FAV_BG = {'uzum-suyu-720': '#ead9dc', 'uzum-suyu-minikler': '#f7d8cc', 'marmelat': '#e3dbef', 'koruk-eksisi': '#e4efce',
          'sade-koruk-tursusu-500': '#d8e6da', 'acili-koruk-tursusu-500': '#f5d6cb', 'uzum-suyu-250': '#ecdcdc',
          'misir-unu': '#f6e5bd', 'sade-koruk-tursusu-300': '#d8e6da', 'acili-koruk-tursusu-300': '#f5d6cb'}
FAV_FACT = {'uzum-suyu-720': ['%100 üzüm', 'Şeker ilavesiz', 'Pastörize değil'], 'uzum-suyu-minikler': ['%100 üzüm', 'Şeker ilavesiz', 'Koruyucusuz'],
            'marmelat': ['Katkısız', 'Buhar kazanında', 'Koruyucusuz'], 'koruk-eksisi': ['Katkısız', 'Doğal ekşi', 'Koruk suyu'],
            'sade-koruk-tursusu-500': ['Fermente', 'Kaya tuzu', 'Katkısız'], 'acili-koruk-tursusu-500': ['Fermente', 'Acı biberli', 'Katkısız'],
            'uzum-suyu-250': ['%100 üzüm', 'Şeker ilavesiz', 'Tek içimlik'], 'misir-unu': ['Ata tohumu', 'Glutensiz', 'Su değirmeni'],
            'sade-koruk-tursusu-300': ['Fermente', 'Tanışmalık', 'Katkısız'], 'acili-koruk-tursusu-300': ['Fermente', 'Acı biberli', 'Tanışmalık']}
FAV_BADGE = {'uzum-suyu-720': ('%100', 'Isabella üzümü'), 'uzum-suyu-minikler': ('0 g', 'ilave şeker'), 'marmelat': ('%0', 'katkı maddesi'),
             'koruk-eksisi': ('%100', 'koruk suyu'), 'sade-koruk-tursusu-500': ('0', 'pestisit'), 'acili-koruk-tursusu-500': ('0', 'pestisit'),
             'uzum-suyu-250': ('%100', 'Isabella üzümü'), 'misir-unu': ('0', 'gluten'), 'sade-koruk-tursusu-300': ('0', 'pestisit'), 'acili-koruk-tursusu-300': ('0', 'pestisit')}

GIFTS = ['gizli-tat-hazinesi', 'tanisma-paketi', 'asil-tatlar', 'tatli-esinti', 'saf-enerji', 'lezzet-dalgalari']


def home():
    b = ''
    hero_slides = ''.join(f'''<div class="hs{' is-on' if k == 0 else ''}" data-hs="{k}">
        <p class="kicker">{E(s['k'])}</p>
        <h1 class="h-xl">{lines(*s['t'])}</h1>
        <p class="lead">{s['p']}</p>
        <div class="hs__buy"><span class="price">{tl(BY[s['id']]['price'])}{f' <s>{tl(BY[s["id"]]["old"])}</s>' if BY[s['id']]['old'] else ''}</span>
          <button class="btn btn--cream" data-add="{s['id']}">{ICON['bag']} Sepete ekle</button>
          <a class="btn btn--line" href="urun/{s['id']}.html">Ürünü incele</a></div>
      </div>''' for k, s in enumerate(HERO))
    hero_bgs = ''.join(f'<i class="hbg{" is-on" if k == 0 else ""}" style="--a:{s["bg"][0]};--b:{s["bg"][1]}"></i>' for k, s in enumerate(HERO))
    hero_tabs = ''.join(f'<button data-hs-go="{k}" class="{"is-on" if k == 0 else ""}"><b>0{k + 1}</b>{E(BY[s["id"]]["name"].split(" 7")[0].split(" 2")[0].replace("%100 Kokulu ", "").replace("Geleneksel Kokulu Üzüm ", ""))}</button>' for k, s in enumerate(HERO))
    gun = ''.join(f'''<figure class="gun__f gun__f--{k}" data-r style="--d:{k}"><img src="img/site/{src}.webp" alt="{E(cap)}" loading="lazy"><figcaption><b>{E(t)}</b>{E(cap)}</figcaption></figure>''' for k, (src, t, cap) in enumerate(GUN))
    fav_slides = ''.join(f'''<div class="fv{' is-on' if k == 0 else ''}" data-fv="{k}" data-id="{pid}" data-bg="{FAV_BG[pid]}" data-col="{BY[pid]['col']}">
        <p class="kicker">Favori lezzetini bul · {k + 1:02d}/{len(FAV):02d}</p>
        <h2 class="h-lg">{E(BY[pid]['name'])}</h2>
        <p class="lead">{E(BY[pid]['short'])}</p>
        <div class="chips">{''.join(chip(f) for f in FAV_FACT[pid])}</div>
        <div class="fv__buy"><span class="price">{tl(BY[pid]['price'])}{f' <s>{tl(BY[pid]["old"])}</s>' if BY[pid]['old'] else ''}</span>
          <button class="btn btn--dark" data-add="{pid}">{ICON['bag']} Sepete ekle</button></div>
      </div>''' for k, pid in enumerate(FAV))
    fav_badges = ''.join(f'<div class="fvb{" is-on" if k == 0 else ""}" data-fvb="{k}"><b>{FAV_BADGE[p][0]}</b><span>{FAV_BADGE[p][1]}</span></div>' for k, p in enumerate(FAV))
    fav_thumbs = ''.join(f'<button data-fv-go="{k}" class="{"is-on" if k == 0 else ""}" aria-label="{E(BY[p]["name"])}"><img src="{BY[p]["still"]}" alt="" loading="lazy"></button>' for k, p in enumerate(FAV))
    gifts = ''.join(f'''<article class="gf{' is-on' if k == 0 else ''}" data-gf="{k}">
        <a class="gf__img" href="urun/{g}.html"><img src="{BY[g]['photos'][0]['b']}" alt="{E(BY[g]['name'])}" loading="lazy"></a>
        <div class="gf__txt"><h3>{E(BY[g]['name'])}</h3><p>{E(BY[g]['short'])}</p>
        <div class="gf__buy"><span class="price">{tl(BY[g]['price'])}{f' <s>{tl(BY[g]["old"])}</s>' if BY[g]['old'] else ''}</span><button class="btn btn--dark btn--sm" data-add="{g}">Sepete ekle</button></div></div>
      </article>''' for k, g in enumerate(GIFTS))
    reviews = ''.join(f'<blockquote class="rv" data-r style="--d:{k}"><p>“{E(t)}”</p><cite>— {E(n)}</cite></blockquote>' for k, (n, t) in enumerate(REVIEWS))

    vals = [('leaf', 'Pestisitsiz', 'Mantara dayanıklı Isabella üzümü hiçbir ilaç kullanılmadan yetişir.'),
            ('drop', 'Şeker ilavesiz', 'İçeceklerde yalnızca meyvenin kendi şekeri var; tatlandırıcı yok.'),
            ('shield', 'Katkısız', 'Koruyucu, renklendirici, aroma yok. Pastörize edilmeden şişelenir.'),
            ('hand', 'Elle hasat', 'Haziran–Ekim arası, 150 üretici aileyle elle toplanır.')]
    valhtml = ''.join(f'<div class="val" data-r style="--d:{k}">{ICON[i]}<h4>{t}</h4><p>{p}</p></div>' for k, (i, t, p) in enumerate(vals))

    chapters = [
        ('hero', 'Kokulu üzüm', 'dark'), ('hikaye', 'Evlerin önünden', 'light'), ('gun', 'Gün boyu', 'light'),
        ('favori', 'Favori lezzet', 'light'), ('doga', 'Önce doğa', 'dark'), ('hediye', 'Hediye kutuları', 'light'), ('iletisim', 'Yorumlar', 'dark'),
    ]
    bgs = f'''<div class="fpb" data-fp-bg>
  <section class="chb chb--hero">{hero_bgs}<span class="bigword" aria-hidden="true">NATUVA</span></section>
  <section class="chb chb--hikaye"><img class="chb__img" src="img/site/basket.webp" alt=""></section>
  <section class="chb chb--gun"></section>
  <section class="chb chb--favori" data-fav-bg><svg class="topo" viewBox="0 0 800 600" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{''.join(f'<path d="M-50 {60 + k * 46} C 150 {20 + k * 46}, 300 {120 + k * 46}, 450 {70 + k * 46} S 750 {10 + k * 46}, 850 {80 + k * 46}"/>' for k in range(13))}</svg></section>
  <section class="chb chb--doga"><img class="chb__img" src="img/site/koruk-hand.webp" alt=""></section>
  <section class="chb chb--hediye"></section>
  <section class="chb chb--son"></section>
</div>'''
    fg = f'''<main class="fpf" data-fp-fg>
  <section class="ch ch--hero" data-ch="hero" data-theme="dark" aria-label="Kokulu üzüm">
    <div class="ch__in hero">
      <div class="hero__txt">{hero_slides}</div>
      <div class="drag" data-drag="hero" aria-hidden="true"><span>{ICON['rot']} Çevirmek için sürükleyin</span></div>
      <div class="hero__nav">
        <div class="hero__tabs">{hero_tabs}</div>
        <div class="hero__ctl"><button class="rbtn" data-hs-prev aria-label="Önceki">{ICON['left']}</button><i class="hero__bar"><i data-hs-bar></i></i><button class="rbtn" data-hs-next aria-label="Sonraki">{ICON['arrow']}</button></div>
      </div>
      <div class="scrollcue" aria-hidden="true"><i></i>Kaydırın</div>
    </div>
  </section>
  <section class="ch ch--hikaye" data-ch="hikaye" data-theme="light" aria-label="Hikayemiz">
    <div class="ch__in story">
      <div class="drag drag--left" data-drag="grapes" aria-hidden="true"></div>
      <div class="story__txt">
        <p class="kicker" data-r style="--d:0">Hikayemiz</p>
        <h2 class="h-lg" data-r style="--d:1">{lines('Evlerin kapısındaki', '<em>asmalardan.</em>')}</h2>
        <p class="lead" data-r style="--d:2">Kokulu üzüm, Karadeniz’de yüzyıllardır evlerin önünde bir ağaca sarılı ya da gölgelik olarak yetişir. NATUVA bu dağınık bağları üretici ailelerle buluşturdu; bugün Sinop’tan Artvin’e uzanan bölge, aslında tek bir büyük bağ.</p>
        <div class="stats" data-r style="--d:3"><div><b data-count="150">150</b><span>üretici aile</span></div><div><b data-count="40000">40.000</b><span>m² kokulu üzüm bağı</span></div><div><b>0</b><span>pestisit</span></div></div>
        <a class="btn btn--dark" href="hikaye.html" data-r style="--d:4">Hikayemizi okuyun {ICON['arrow']}</a>
      </div>
    </div>
  </section>
  <section class="ch ch--gun" data-ch="gun" data-theme="light" aria-label="Gün boyu">
    <div class="ch__in gun">
      <div class="gun__txt"><p class="kicker" data-r style="--d:0">Gün boyu kokulu üzüm</p>
        <h2 class="h-lg" data-r style="--d:1">{lines('Sabah kahvaltıda,', '<em>akşam sofrada.</em>')}</h2>
        <p class="lead" data-r style="--d:2">Üzüm suyundan marmelata, koruk turşusundan pepeçuraya: aynı üzümün gün boyu süren hikayesi.</p>
        <a class="btn btn--line-dark" href="magaza.html" data-r style="--d:3">Tüm ürünler {ICON['arrow']}</a></div>
      <div class="gun__grid">{gun}</div>
    </div>
  </section>
  <section class="ch ch--favori" data-ch="favori" data-theme="light" aria-label="Favori lezzetini bul">
    <div class="ch__in fav">
      <div class="fav__txt" data-r style="--d:0">{fav_slides}
        <div class="fav__ctl"><a class="btn btn--line-dark" href="magaza.html">Tüm ürünler</a><button class="btn btn--dark" data-fv-next>Sonraki ürün {ICON['arrow']}</button></div>
      </div>
      <div class="drag" data-drag="fav" aria-hidden="true"><span>{ICON['rot']} Sürükleyin</span></div>
      <div class="fav__badge" data-r style="--d:2"><svg viewBox="0 0 200 200" class="ring"><defs><path id="rp" d="M100 100 m-78 0 a78 78 0 1 1 156 0 a78 78 0 1 1 -156 0"/></defs><text><textPath href="#rp">KARADENİZ · KOKULU ÜZÜM · PESTİSİTSİZ · KATKISIZ · </textPath></text></svg>{fav_badges}</div>
      <div class="fav__thumbs" data-r style="--d:3">{fav_thumbs}</div>
    </div>
  </section>
  <section class="ch ch--doga" data-ch="doga" data-theme="dark" aria-label="Önce doğa">
    <div class="ch__in doga">
      <div class="doga__txt"><p class="kicker" data-r style="--d:0">Önce doğa</p>
        <h2 class="h-lg" data-r style="--d:1">{lines('Pestisitsiz bağlardan,', '<em>katkısız sofralara.</em>')}</h2>
        <div class="vals">{valhtml}</div></div>
      <blockquote class="doga__q" data-r style="--d:5"><p>“Her evin önünde birer kök olarak bulunan Karadeniz üzümünün dalında çürümeden, lezzetli ve sağlıklı gıdaya dönüşmesini sağlıyoruz.”</p><cite>NATUVA</cite></blockquote>
    </div>
  </section>
  <section class="ch ch--hediye" data-ch="hediye" data-theme="light" aria-label="Hediye kutuları">
    <div class="ch__in gift">
      <div class="gift__txt"><p class="kicker" data-r style="--d:0">Hediye kutuları</p>
        <h2 class="h-lg" data-r style="--d:1">{lines('Sevdiklerinize', '<em>Karadeniz’den.</em>')}</h2>
        <p class="lead" data-r style="--d:2">Bronz paketler, NATUVA çantası ve el yazısı kartla; kurumsal siparişlerde özel fiyat.</p>
        <p class="promo" data-r style="--d:3">{ICON['gift']} Yeni yıl kutularında <b>3 al 2 öde</b> · 1–20 Aralık</p>
        <div class="gift__ctl" data-r style="--d:4"><button class="rbtn rbtn--dark" data-gf-prev aria-label="Önceki">{ICON['left']}</button><span class="gift__n"><b data-gf-n>01</b> / {len(GIFTS):02d}</span><button class="rbtn rbtn--dark" data-gf-next aria-label="Sonraki">{ICON['arrow']}</button>
          <a class="lnk" href="magaza.html?c=hediye">Tüm hediye kutuları</a></div></div>
      <div class="gift__stage" data-r style="--d:2">{gifts}</div>
    </div>
  </section>
  <section class="ch ch--son" data-ch="iletisim" data-theme="dark" aria-label="Yorumlar ve iletişim">
    <div class="ch__in son">
      <div class="son__rv"><p class="kicker" data-r style="--d:0">Sizden gelenler</p><div class="rvs">{reviews}</div></div>
      {footer('', compact=True)}
    </div>
  </section>
</main>'''
    dots = ''.join(f'<button data-fp-go="{k}" aria-label="{E(n)}"><span>{E(n)}</span></button>' for k, (c, n, t) in enumerate(chapters))
    out = head('NATUVA · Karadeniz’in kokulu üzümü — üzüm suyu, marmelat, koruk turşusu', 'Pestisitsiz kokulu üzümden (Isabella) %100 üzüm suyu, marmelat, koruk ekşisi ve koruk turşusu. Katkısız, şeker ilavesiz; Trabzon’dan.', '', 'home')
    out += f'''<body class="is-fp">
<a class="skip" href="#icerik">İçeriğe geç</a>
{header('', '')}
{bgs}
<canvas class="stage3d" data-stage aria-hidden="true"></canvas>
<div id="icerik">{fg}</div>
<nav class="fpdots" data-fp-dots aria-label="Bölümler">{dots}</nav>
<div class="fpcount" aria-hidden="true"><b data-fp-n>01</b><i></i><span>0{len(chapters)}</span></div>
{cart_drawer('')}
<script src="js/three.min.js"></script>{scripts('', 'js/n3d.js', 'js/fp.js', 'js/home.js')}
</body></html>'''
    (ROOT / 'index.html').write_text(out)


# =================================================================== MAĞAZA
def card(i, base=''):
    tag = ''.join(f'<span class="tag tag--{t}">{TAGS[t]}</span>' for t in i['tags'][:1])
    img2 = i['photos'][0]['s'] if i['still'] else (i['photos'][1]['s'] if len(i['photos']) > 1 else i['photos'][0]['s'])
    main = i['still'] or i['photos'][0]['s']
    return f'''<article class="card{' card--3d' if i['still'] else ''}" data-card data-cat="{i['cat']}" data-tags="{' '.join(i['tags'])}" data-price="{i['price']}" data-name="{E(i['name'].lower())}" style="--c:{i['col']}">
  <a class="card__img" href="{base}urun/{i['id']}.html">{tag}
    <img class="card__a" src="{base}{main}" alt="{E(i['name'])}" loading="lazy" width="600" height="800">
    <img class="card__b" src="{base}{img2}" alt="" loading="lazy">
    {'<span class="card__3d">3D</span>' if i['still'] else ''}
  </a>
  <div class="card__txt"><h3><a href="{base}urun/{i['id']}.html">{E(i['name'])}</a></h3><p>{E(i['short'])}</p>
    <div class="card__buy"><span class="price">{tl(i['price'])}{f' <s>{tl(i["old"])}</s>' if i['old'] else ''}</span><button class="add" data-add="{i['id']}" aria-label="Sepete ekle">{ICON['bag']}</button></div></div>
</article>'''


def shop():
    pills = '<button class="pill is-on" data-c="">Tümü</button>' + ''.join(f'<button class="pill" data-c="{c["id"]}">{c["name"]}</button>' for c in CATS)
    cards = ''.join(card(i) for i in ITEMS)
    out = head('Tüm ürünler · NATUVA', 'Kokulu üzüm suyu, marmelat, koruk turşusu, koruk ekşisi, ata tohumu mısır unu ve hediye kutuları.', '', 'shop')
    out += f'''<body>
<a class="skip" href="#icerik">İçeriğe geç</a>
{header('', 'magaza', solid=True)}
<main id="icerik" class="page">
  <section class="shophero">
    <div class="shophero__in"><p class="kicker">Mağaza</p><h1 class="h-lg">Kokulu üzümün <em>tüm halleri.</em></h1>
    <p class="lead">Üzüm suyundan koruk turşusuna; hepsi pestisitsiz Isabella üzümünden, katkısız. 3D işaretli ürünleri ürün sayfasında çevirip inceleyebilirsiniz.</p></div>
    <div class="shophero__bar"><span>{ICON['truck']} 2500 TL üzeri ücretsiz kargo</span><span>{ICON['shield']} Kırılırsa aynısını hemen gönderiyoruz</span><span>{ICON['gift']} İlk siparişe %30</span></div>
  </section>
  <section class="shop">
    <div class="shop__bar"><div class="pills" data-pills>{pills}</div>
      <div class="shop__tools"><label class="search">{ICON['search']}<input type="search" placeholder="Ürün ara" data-q aria-label="Ürün ara"></label>
      <select data-sort aria-label="Sırala"><option value="">Önerilen</option><option value="asc">Fiyat: artan</option><option value="desc">Fiyat: azalan</option></select></div></div>
    <p class="shop__n" data-n></p>
    <div class="grid" data-grid>{cards}</div>
    <p class="empty" data-empty hidden>Aramanıza uygun ürün bulunamadı.</p>
  </section>
</main>
{footer('')}
{cart_drawer('')}
{scripts('', 'js/shop.js')}
</body></html>'''
    (ROOT / 'magaza.html').write_text(out)


# =================================================================== ÜRÜN
def product(i):
    base = '../'
    cat = next(c['name'] for c in CATS if c['id'] == i['cat'])
    thumbs = ''.join(f'<button data-ph="{k}" class="{"is-on" if k == 0 and not i["p3d"] else ""}"><img src="{base}{p["s"]}" alt="" loading="lazy"></button>' for k, p in enumerate(i['photos']))
    if i['p3d']:
        thumbs = f'<button data-ph="3d" class="is-on pv3d">{ICON["rot"]}<span>3D</span></button>' + thumbs
    photos = ''.join(f'<img class="pv__ph{" is-on" if k == 0 and not i["p3d"] else ""}" data-phi="{k}" src="{base}{p["b"]}" alt="{E(i["name"])} — fotoğraf {k + 1}" loading="{"eager" if k == 0 else "lazy"}">' for k, p in enumerate(i['photos']))
    facts = FAV_FACT.get(i['id']) or (['Katkısız', 'El yapımı', 'NATUVA çantasıyla'] if i['cat'] == 'hediye' else ['Katkısız', 'Ata tohumu', 'Tarifli'])
    rel = [x for x in ITEMS if x['cat'] == i['cat'] and x['id'] != i['id']][:4]
    if len(rel) < 4:
        rel += [x for x in ITEMS if x['p3d'] and x['id'] != i['id'] and x not in rel][:4 - len(rel)]
    stage = f'''<canvas class="pv__3d is-on" data-pv3d="{i['p3d']}" aria-label="{E(i['name'])} 3D görünüm"></canvas>
      <p class="pv__hint">{ICON['rot']} Sürükleyerek çevirin · etiketin arkasını görün</p>''' if i['p3d'] else ''
    out = head(f'{i["name"]} · NATUVA', i['short'], base, 'product')
    out += f'''<body>
<a class="skip" href="#icerik">İçeriğe geç</a>
{header(base, 'magaza', solid=True)}
<main id="icerik" class="page">
  <section class="pd" style="--c:{i['col']};--bg:{FAV_BG.get(i['id'], '#efe6d8')}">
    <div class="pv">
      <div class="pv__main">{stage}{photos}</div>
      <div class="pv__thumbs">{thumbs}</div>
    </div>
    <div class="pd__info">
      <nav class="crumb"><a href="{base}index.html">Ana sayfa</a> / <a href="{base}magaza.html?c={i['cat']}">{cat}</a></nav>
      <h1 class="h-md">{E(i['name'])}</h1>
      <p class="lead">{E(i['short'])}</p>
      <div class="pd__price"><span class="price price--lg">{tl(i['price'])}</span>{f'<s>{tl(i["old"])}</s><span class="off">%{round((1 - i["price"] / i["old"]) * 100)} indirim</span>' if i['old'] else ''}</div>
      <div class="chips">{''.join(chip(f) for f in facts)}</div>
      <div class="pd__buy"><div class="qty" data-qty><button data-q="-1" aria-label="Azalt">−</button><input value="1" inputmode="numeric" aria-label="Adet"><button data-q="1" aria-label="Arttır">+</button></div>
        <button class="btn btn--dark btn--grow" data-add="{i['id']}" data-add-qty>{ICON['bag']} Sepete ekle</button></div>
      <a class="pd__wa" href="https://wa.me/{CONTACT['wa']}?text={E('Merhaba, ' + i['name'] + ' hakkında bilgi almak istiyorum.')}" target="_blank" rel="noopener">{ICON['wa']} WhatsApp’tan sorun</a>
      <div class="acc">
        <details open><summary>Ürün hakkında</summary><p>{E(i['desc'])}</p></details>
        <details><summary>Bize emanet: kargo</summary><p>Cam şişeleri darbeye dayanıklı özel paketleme ile hazırlıyoruz. Kargoda hasar olursa hiç sormadan aynı ürünü ücretsiz yeniden gönderiyoruz. 2500 TL üzeri siparişlerde kargo ücretsiz.</p></details>
        <details><summary>Saklama</summary><p>Serin ve kuru yerde, güneş görmeyen bir ortamda saklayın. Pastörize edilmeyen ürünleri açtıktan sonra buzdolabında muhafaza edip kısa sürede tüketin.</p></details>
      </div>
    </div>
  </section>
  <section class="rel"><h2 class="h-md">Bunları da sevebilirsiniz</h2><div class="grid grid--4">{''.join(card(x, base) for x in rel)}</div></section>
</main>
{footer(base)}
{cart_drawer(base)}
<script src="{base}js/three.min.js"></script>{scripts(base, 'js/n3d.js', 'js/product.js')}
</body></html>'''
    (ROOT / 'urun' / f'{i["id"]}.html').write_text(out)


# =================================================================== HİKAYE (tam ekran bölümler)
STORY = [
    ('kokulu', 'apron', 'Kokulu üzüm', ('Isabella’nın', '<em>Karadeniz hali.</em>'),
     'Isabella (Vitis labrusca); ilaç üzüm, çilek üzüm, kara üzüm… Karadeniz’de ise kendine has aroması yüzünden yalnızca “kokulu üzüm”. Resveratrol ve antioksidan bakımından zengin, mantar hastalıklarına doğası gereği dayanıklı bir meyve. Bu yüzden hiçbir pestisit kullanılmadan yetişir.'),
    ('baglar', 'basket', 'Üzüm bağlarımız', ('Her yıl 150 aile,', '<em>tek bir lezzet.</em>'),
     'NATUVA kurulmadan önce kokulu üzüm yalnızca evlerin kapısında bir ağaca sarılı ya da gölgelik olarak yetişiyordu; bir dönümlük bağ bile yoktu. Bugün bölgede yaklaşık 40.000 m² kokulu üzüm bahçesi var ve hedef, önümüzdeki beş yılda kokulu üzümü bölgenin ciddi bir tarım ürünü yapmak.'),
    ('emek', 'hands', 'Kadın emeğiyle', ('Haziran’dan Ekim’e,', '<em>elle toplanır.</em>'),
     'En kaliteli kokulu üzümlerin taze yaprakları, korukları ve meyveleri elle seçilir. Doğal yöntemlerle sıkılır, geleneksel yöntemler korunarak pastörizasyon uygulanmadan saklanır. Üretimi özenle hazırlayan kadınlarımız ve gençlerimizle birlikte büyüyoruz.'),
    ('degerler', 'marmelat-spoon', 'Değerlerimiz', ('Güzel olanı', '<em>paylaş.</em>'),
     'Katkısız ve temiz içerik, güvendiğimiz hammadde, şık ve kaliteli sunum. Endemik bir gıda aracılığıyla doğayla ve insanla bağ kurmak; Karadeniz’in bu eşsiz ürününü dünyada da bir marka haline getirmek.'),
    ('emanet', 'gift-bag', 'Bize emanet', ('Size ulaşana kadar', '<em>bize emanet.</em>'),
     'Maçka’daki online satış depomuzdan çıkan her paketi darbeye dayanıklı özel ambalajla hazırlıyoruz. Kargoda bir hasar olursa, aynı ürünü hiç sormadan hemen yeniden gönderiyoruz.'),
]


def story():
    bgs = ''.join(f'<section class="chb chb--photo"><img class="chb__img" src="img/site/{img}.webp" alt=""><i class="chb__shade"></i></section>' for (_, img, *_r) in STORY)
    chs = ''.join(f'''<section class="ch ch--st" data-ch="{cid}" data-theme="dark" aria-label="{E(kick)}">
    <div class="ch__in st"><p class="kicker" data-r style="--d:0"><b>{n + 1:02d}</b> {E(kick)}</p><h2 class="h-xl" data-r style="--d:1">{lines(*t)}</h2><p class="lead" data-r style="--d:2">{p}</p></div>
  </section>''' for n, (cid, img, kick, t, p) in enumerate(STORY))
    dots = ''.join(f'<button data-fp-go="{k}" aria-label="{E(s[2])}"><span>{E(s[2])}</span></button>' for k, s in enumerate(STORY)) + f'<button data-fp-go="{len(STORY)}" aria-label="Ürünler"><span>Ürünler</span></button>'
    out = head('Hikayemiz · NATUVA', 'Karadeniz’in kokulu üzümü, 150 üretici aile, kadın emeği ve katkısız üretim: NATUVA’nın hikayesi.', '', 'story')
    out += f'''<body class="is-fp">
<a class="skip" href="#icerik">İçeriğe geç</a>
{header('', 'hikaye')}
<div class="fpb" data-fp-bg>{bgs}<section class="chb chb--son"></section></div>
<main class="fpf" id="icerik" data-fp-fg>{chs}
  <section class="ch ch--son" data-ch="urunler" data-theme="dark" aria-label="Ürünler">
    <div class="ch__in son son--story"><div class="son__rv"><p class="kicker" data-r style="--d:0">Hikayenin tadı</p><h2 class="h-lg" data-r style="--d:1">{lines('Şimdi sıra', '<em>sofranızda.</em>')}</h2>
      <div class="minis" data-r style="--d:2">{''.join(f'<a href="urun/{x}.html"><img src="{BY[x]["still"]}" alt="{E(BY[x]["name"])}" loading="lazy"><span>{E(BY[x]["name"])}</span></a>' for x in ['uzum-suyu-720', 'marmelat', 'sade-koruk-tursusu-500', 'koruk-eksisi'])}</div></div>
      {footer('', compact=True)}</div>
  </section>
</main>
<nav class="fpdots" data-fp-dots aria-label="Bölümler">{dots}</nav>
<div class="fpcount" aria-hidden="true"><b data-fp-n>01</b><i></i><span>0{len(STORY) + 1}</span></div>
{cart_drawer('')}
{scripts('', 'js/fp.js')}
</body></html>'''
    (ROOT / 'hikaye.html').write_text(out)


def contact():
    out = head('İletişim · NATUVA', 'NATUVA ile iletişim: WhatsApp, kurumsal hediye siparişleri, Maçka / Trabzon.', '', 'contact')
    out += f'''<body>
<a class="skip" href="#icerik">İçeriğe geç</a>
{header('', 'iletisim', solid=True)}
<main id="icerik" class="page">
  <section class="ct">
    <div class="ct__txt"><p class="kicker">İletişim</p><h1 class="h-lg">Bir mesaj <em>uzağınızdayız.</em></h1>
      <p class="lead">Sipariş, kurumsal hediye kutusu ya da toptan talepleriniz için en hızlı yol WhatsApp. Yüksek adetli alımlarda özel fiyat teklifi hazırlıyoruz.</p>
      <ul class="ct__list">
        <li>{ICON['wa']}<div><b>WhatsApp & telefon</b><a href="https://wa.me/{CONTACT['wa']}">{CONTACT['phone']}</a></div></li>
        <li>{ICON['pin']}<div><b>Online satış deposu</b><span>Maçka / Trabzon</span></div></li>
        <li>{ICON['ig']}<div><b>Instagram</b><a href="{CONTACT['ig']}" target="_blank" rel="noopener">@natuvakokuluzum</a></div></li>
        <li>{ICON['gift']}<div><b>Kurumsal hediye</b><span>En az 10 adet; logolu kart ve özel kutu seçenekleri</span></div></li>
      </ul></div>
    <form class="ct__form" data-contact>
      <h2 class="h-sm">Bize yazın</h2>
      <label>Adınız<input required name="ad" autocomplete="name"></label>
      <label>E-posta<input required type="email" name="eposta" autocomplete="email"></label>
      <label>Konu<select name="konu"><option>Sipariş</option><option>Kurumsal hediye</option><option>Toptan / bayilik</option><option>Diğer</option></select></label>
      <label>Mesajınız<textarea required name="mesaj" rows="5"></textarea></label>
      <button class="btn btn--dark btn--block">Gönder</button>
      <p class="ct__note">Bu bir tasarım önizlemesidir; form gönderimi canlı sitede bağlanacaktır.</p>
    </form>
  </section>
  <section class="ct__img"><img src="img/site/gift-box.webp" alt="NATUVA hediye kutusu" loading="lazy"><img src="img/site/eksi-tray.webp" alt="Koruk ekşisi" loading="lazy"><img src="img/site/kids.webp" alt="Minikler" loading="lazy"></section>
</main>
{footer('')}
{cart_drawer('')}
{scripts('')}
</body></html>'''
    (ROOT / 'iletisim.html').write_text(out)


def notfound():
    out = head('Sayfa bulunamadı · NATUVA', 'Aradığınız sayfa bulunamadı.', '/', 'nf')
    out += f'''<body>{header('/', '', solid=True)}<main class="page nf"><p class="kicker">404</p><h1 class="h-lg">Bu salkım <em>burada değil.</em></h1><a class="btn btn--dark" href="/index.html">Ana sayfaya dön</a></main>{cart_drawer('/')}{scripts('/')}</body></html>'''
    (ROOT / '404.html').write_text(out)


def main():
    (ROOT / 'urun').mkdir(exist_ok=True)
    home()
    shop()
    for i in ITEMS:
        product(i)
    story()
    contact()
    notfound()
    (ROOT / 'robots.txt').write_text('User-agent: *\nDisallow: /\n')
    print('sayfalar yazıldı:', 3 + len(ITEMS) + 3)


if __name__ == '__main__':
    main()
