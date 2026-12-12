#!/usr/bin/env python3
"""Writes index.html from the product data below. All prices, weights and mix
contents come from evereat.com (ikas store data). Run: python3 tools/build.py"""
from pathlib import Path
from html import escape as e

ROOT = Path(__file__).resolve().parent.parent

# id, name, line, weight g, price TL, packshot, fruit cutout, contents (mixes)
DAILY = [
    ('d-cilek-dilim', 'Dilim çilek', 15, 95, '1-strawberry-cilek-dilim-meyveli-paket', 'cilek', ''),
    ('d-kavun', 'Dilim kavun', 15, 105, '1-evereat-melon-kavun-meyveli-paket', 'kavun', ''),
    ('d-cilek', 'Bütün çilek', 15, 105, '1-strawberry-cilek-meyveli-pakets-1', 'cilek', ''),
    ('d-elma', 'Dilim elma', 20, 120, '1-evereat-green-apple-elma-meyveli-paket', 'elma', ''),
    ('d-hurma', 'Dilim cennet hurması', 30, 125, '1-evereat-persimmon-cennet-hurmasi-meyveli-paket', 'hurma', ''),
    ('d-ananas', 'Dilim ananas', 20, 135, '1-evereat-pineapple-ananas-meyveli-paket', 'ananas', ''),
    ('d-frambuaz', 'Bütün frambuaz', 20, 165, '1-evereat-raspberry-frambuaz-meyveli-paket', 'ahududu', ''),
    ('d-dut', 'Bütün dut', 25, 170, '1-evereat-mulberry-dut-meyveli-paket', 'dut', ''),
]
HERO = ('p-cilek', 'Bütün çilek', 20, 215, '1-evereat-strawberry-cilek-meyveli', 'cilek', '')
PREMIUM = [
    ('p-hurma', 'Dilim cennet hurması', 40, 215, '1-evereat-persimmmon-cennet-hurmasi-meyveli', 'hurma', ''),
    ('p-kavun', 'Dilim kavun', 20, 245, '1-evereat-melon-kavun-meyveli', 'kavun', ''),
    ('p-ananas', 'Dilim ananas', 35, 270, '1-evereat-pineapple-ananas-meyveli', 'ananas', ''),
    ('p-exotic', 'Exotic Mix', 21, 270, '1-evereat-exotic-bites-meyveli', 'ananas', 'kavun, ananas, mango'),
    ('p-berry', 'Ever Berry Mix', 30, 270, '1-evereat-ever-berry-meyveli', 'ahududu', 'yaban mersini, çilek, ahududu, böğürtlen'),
    ('p-anatolian', 'Anatolian Mix', 36, 270, '1-evereat-anatolian-mix-meyveli', 'incir', 'incir, dut, hurma'),
    ('p-frambuaz', 'Bütün frambuaz', 25, 305, '1-evereat-raspberry-ahududu-meyveli', 'ahududu', ''),
    ('p-mersin', 'Yaban mersini', 30, 315, '1-evereat-blueberry-yaban-mersini-meyveli', 'mersin', ''),
    ('p-dut', 'Bütün dut', 40, 380, '1-evereat-mulberry-dut-meyveli', 'dut', ''),
]


def label(p, line, tag='h3', extra=''):
    pid, name, g, tl, img, fruit, mix = p
    fmt = 'Daily · poşet' if line == 'daily' else 'Premium · teneke'
    rows = [fmt, f'{g} g', 'Dondurularak kurutulmuş']
    if mix:
        rows.insert(1, mix[0].upper() + mix[1:])
    lis = ''.join(f'<li>{e(r)}</li>' for r in rows)
    return (f'<div class="lbl"{extra}>'
            f'<{tag} class="lbl__name">{e(name)}</{tag}>'
            f'<ul class="lbl__spec">{lis}</ul>'
            f'<p class="lbl__price"><span class="sc-nums">{tl}</span> TL</p>'
            f'<button class="lbl__add" type="button" data-add="{pid}" data-name="{e(name)}" '
            f'data-line="{line}" data-g="{g}" data-price="{tl}" data-fruit="{fruit}" '
            f'aria-label="{e(name)}, {g} g, kutuya ekle">+ kutuya</button>'
            f'</div>')


def obj(p, line, i):
    pid, name, g, tl, img, fruit, mix = p
    tilt = ' data-sc-tilt="5"' if line == 'premium' else ''
    return (f'<article class="obj obj--{line}" id="{pid}" data-rail-item>'
            f'<div class="obj__pic"{tilt}><img src="assets/obj/{img}.webp" alt="Evereat {e(name)} {g} g, '
            f'{"poşet" if line == "daily" else "teneke"}" loading="lazy" decoding="async"></div>'
            + label(p, line) + '</article>')


def index_group(title, items, line):
    lis = ''.join(f'<li><a href="#{p[0]}" data-jump="{p[0]}"><span>{e(p[1])}</span>'
                  f'<span class="sc-nums">{p[2]} g · {p[3]} TL</span></a></li>' for p in items)
    return f'<div class="idx__group"><p class="idx__head">{title}</p><ul>{lis}</ul></div>'


def main():
    daily_objs = ''.join(obj(p, 'daily', i) for i, p in enumerate(DAILY))
    prem_objs = ''.join(obj(p, 'premium', i) for i, p in enumerate(PREMIUM))
    idx = (index_group('Daily · poşet', DAILY, 'daily') +
           index_group('Premium · teneke', [HERO] + PREMIUM, 'premium'))
    html = TEMPLATE.replace('{{DAILY}}', daily_objs).replace('{{PREMIUM}}', prem_objs) \
        .replace('{{INDEX}}', idx) \
        .replace('{{HERO_LABEL}}', label(HERO, 'premium', 'h1'))
    (ROOT / 'index.html').write_text(html, encoding='utf-8')
    print('index.html', len(html))


TEMPLATE = r'''<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Ever Eat · Dondurularak kurutulmuş meyve koleksiyonu</title>
<meta name="description" content="Evereat'in 18 dondurularak kurutulmuş meyvesi: Daily poşetler ve Premium tenekeler, etiketleriyle.">
<meta name="robots" content="noindex, nofollow">
<link rel="icon" href="assets/logo.webp">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400;12..96,600;12..96,800&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="scrollcraft.css">
<link rel="stylesheet" href="site.css">
</head>
<body>

<a class="skip" href="#kutu-plaka">Kutuya geç</a>
<span data-sc-progress></span>

<header class="bar">
  <a class="bar__mark" href="#top" aria-label="Ever Eat, başa dön"><img src="assets/logo.webp" alt="Ever Eat" width="120" height="78"></a>
  <button class="bar__idx" type="button" aria-expanded="false" aria-controls="dizin">Dizin <span class="sc-nums">18</span></button>
</header>

<nav class="idx" id="dizin" aria-label="Ürün dizini" hidden>
  <div class="idx__in">
    <button class="idx__x" type="button" data-idx-close>Kapat</button>
    {{INDEX}}
    <p class="idx__foot"><a href="#besin" data-jump="besin">Besin tablosu</a><a href="#kutu-plaka" data-jump="kutu-plaka">Kutunuz</a></p>
  </div>
</nav>

<main id="top">

  <!-- Recognition: object one, already labelled. pin + independent planes -->
  <section class="hero" id="p-cilek" data-sc-act="pin" data-sc-span="1.3">
    <div class="sc-stage hero__stage">
      <img class="hero__far" src="assets/fruit/cilek.webp" alt="" data-sc-parallax="-0.35">
      <div class="hero__obj" data-sc-parallax="-0.12">
        <div class="hero__tilt" data-sc-tilt="4"><img src="assets/obj/1-evereat-strawberry-cilek-meyveli.webp" alt="Evereat Premium bütün çilek 20 g, teneke" fetchpriority="high"></div>
      </div>
      <img class="hero__near" src="assets/fruit/cilek.webp" alt="" data-sc-parallax="1.1">
      <div class="hero__lbl" data-sc-cue="0 0.92 0 0.3">
        {{HERO_LABEL}}
      </div>
    </div>
  </section>

  <!-- Range, small: Daily pouches walk past. pan -->
  <section class="room room--daily" id="daily" data-sc-act="pan" data-sc-span="2.2" aria-labelledby="daily-h">
    <div class="sc-stage room__stage">
      <div class="room__sign">
        <h2 id="daily-h">Daily</h2>
        <p>Beyaz poşet. 15 ile 30 g arası, 95 ile 170 TL.</p>
      </div>
      <div class="rail" data-sc-pan="0">
        {{DAILY}}
      </div>
    </div>
  </section>

  <!-- Turn, the peak: one strawberry until it fills the room. pin + --sc-p + iris + drift -->
  <section class="peak" id="kesit" data-sc-act="pin" data-sc-span="3.2" aria-label="Dondurarak kurutma">
    <div class="sc-stage peak__stage">
      <div class="peak__room" data-sc-reveal="iris" data-sc-reveal-at="0 0.1"></div>
      <div class="peak__fruit"><img src="assets/fruit/cilek.webp" alt="Dondurularak kurutulmuş bütün ve dilim çilek" loading="lazy"></div>
      <div class="peak__line peak__line--a" data-sc-cue="0.14 0.42">
        <h2>Önce donar.</h2>
        <p>Meyve, kesildiği haliyle dondurulur.</p>
      </div>
      <div class="peak__line peak__line--b" data-sc-cue="0.40 0.68">
        <h2>Sonra buz, su olmadan buhara döner.</h2>
        <p>Düşük basınçta içindeki buz erimeden uçar. Şekli yerinde kalır.</p>
      </div>
      <div class="peak__line peak__line--c" data-sc-cue="0.70 1 0.3 0">
        <h2>Geriye çıtır meyve kalır.</h2>
        <p>Şeker, tatlandırıcı, koruyucu ya da renklendirici eklenmez. Vegan ve glutensiz.</p>
      </div>
    </div>
  </section>

  <!-- Range, kept: Premium tins, slower. pan + tilt -->
  <section class="room room--premium" id="premium" data-sc-act="pan" data-sc-span="2.4" aria-labelledby="premium-h">
    <div class="sc-stage room__stage">
      <div class="room__sign">
        <h2 id="premium-h">Premium</h2>
        <p>Baskılı teneke. 20 ile 40 g arası, 215 ile 380 TL. Üç karışım.</p>
      </div>
      <div class="rail" data-sc-pan="0">
        {{PREMIUM}}
      </div>
    </div>
  </section>

  <!-- Substance: the real label, counted. flow + count -->
  <section class="nut" id="besin" aria-labelledby="besin-h">
    <div class="nut__pic" data-sc-in><img src="assets/fruit/cilek.webp" alt="" loading="lazy"></div>
    <div class="nut__card lbl lbl--wide" data-sc-in>
      <h2 class="lbl__name" id="besin-h">Bütün çilek, 100 g</h2>
      <ul class="lbl__spec"><li>Besin değerleri</li><li>Evereat paket etiketinden</li></ul>
      <table class="nut__t">
        <caption class="vh">Bütün çilek, 100 g başına besin değerleri</caption>
        <tbody>
          <tr><th scope="row">Enerji</th><td><span data-sc-count="0 357">357</span> kcal <small>/ <span data-sc-count="0 1494">1494</span> kJ</small></td></tr>
          <tr><th scope="row">Karbonhidrat</th><td><span data-sc-count="0 82.1">82.1</span> g</td></tr>
          <tr class="sub"><th scope="row">şekerler</th><td><span data-sc-count="0 53.6">53.6</span> g</td></tr>
          <tr><th scope="row">Lif</th><td><span data-sc-count="0 21.4">21.4</span> g</td></tr>
          <tr><th scope="row">Protein</th><td><span data-sc-count="0 7.14">7.14</span> g</td></tr>
          <tr><th scope="row">Yağ</th><td><span data-sc-count="0 0.79">0.79</span> g</td></tr>
          <tr class="sub"><th scope="row">doymuş yağ</th><td>0 g</td></tr>
          <tr><th scope="row">Tuz</th><td>0 g</td></tr>
        </tbody>
      </table>
      <p class="nut__note">Şekerler meyvenin kendisinden gelir. Şeker ilave edilmez.</p>
    </div>
  </section>

  <!-- Commitment: the box, typeset as the last label. flow -->
  <section class="close" id="kutu-plaka" aria-labelledby="kutu-h">
    <div class="plate lbl lbl--wide" data-sc-in>
      <h2 class="lbl__name" id="kutu-h">Kutunuz</h2>
      <ul class="lbl__spec"><li>Ever Eat · dondurularak kurutulmuş</li><li data-box-meta>Henüz boş</li></ul>
      <ol class="plate__list" data-box-list></ol>
      <p class="plate__empty" data-box-empty>Etiketlerdeki “+ kutuya” ile meyve ekleyin. Kutu bu tarayıcıda saklanır.</p>
      <div class="plate__sum">
        <p class="lbl__price"><span class="sc-nums" data-box-total>0</span> TL</p>
        <p class="plate__ship" data-box-ship>500 TL ve üzeri siparişte kargo ücretsiz.</p>
      </div>
      <a class="plate__go" href="https://evereat.com/" target="_blank" rel="noopener">Kutuyu evereat.com'da tamamla</a>
      <p class="plate__fine">Siparişler 2 iş günü içinde kargoya verilir. İlk alışverişe %10 indirim evereat.com'da.</p>
    </div>
    <address class="contact">
      <p class="lbl__name">Ever Eat</p>
      <ul class="lbl__spec">
        <li>Zübeyde Hanım Mah. Seçim Sok. No: 2, Altındağ / Ankara</li>
        <li><a href="tel:+905051125903">+90 505 112 59 03</a></li>
        <li><a href="mailto:info@evereat.com">info@evereat.com</a></li>
        <li><a href="https://www.instagram.com/evereat_tr/" target="_blank" rel="noopener">Instagram @evereat_tr</a></li>
      </ul>
    </address>
  </section>

</main>

<!-- Signature move: the fruit box. Fixed tin that fills as you add objects. -->
<aside class="tin" aria-label="Meyve kutusu">
  <button class="tin__btn" type="button" data-box-open aria-describedby="tin-sum">
    <span class="tin__can" aria-hidden="true">
      <span class="tin__lid"></span>
      <span class="tin__win"><span class="tin__heap" data-box-heap></span></span>
      <span class="tin__band"><span class="tin__fill" data-box-fill></span></span>
    </span>
    <span class="tin__sum" id="tin-sum" aria-live="polite"><b class="sc-nums" data-box-count>0</b><span class="tin__tl"> parça · <b class="sc-nums" data-box-tl>0</b> TL</span></span>
  </button>
</aside>

<script src="scrollcraft.js"></script>
<script src="site.js"></script>
</body>
</html>
'''

if __name__ == '__main__':
    main()
