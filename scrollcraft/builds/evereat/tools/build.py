#!/usr/bin/env python3
"""Writes index.html from the product data below. Prices, weights and mix contents
come from evereat.com (ikas store data). Run: python3 tools/build.py"""
from pathlib import Path
from html import escape as e

ROOT = Path(__file__).resolve().parent.parent

# id, name, weight g, price TL, packshot, fruit cutout, colour (tile), mix contents
DAILY = [
    ('d-cilek-dilim', 'Dilim çilek', 15, 95, '1-strawberry-cilek-dilim-meyveli-paket', 'cilek', '#e8475a', ''),
    ('d-kavun', 'Dilim kavun', 15, 105, '1-evereat-melon-kavun-meyveli-paket', 'kavun', '#f3a65e', ''),
    ('d-cilek', 'Bütün çilek', 15, 105, '1-strawberry-cilek-meyveli-pakets-1', 'cilek', '#d9344a', ''),
    ('d-elma', 'Dilim elma', 20, 120, '1-evereat-green-apple-elma-meyveli-paket', 'elma', '#8bbf4e', ''),
    ('d-hurma', 'Dilim cennet hurması', 30, 125, '1-evereat-persimmon-cennet-hurmasi-meyveli-paket', 'hurma', '#ee7f32', ''),
    ('d-ananas', 'Dilim ananas', 20, 135, '1-evereat-pineapple-ananas-meyveli-paket', 'ananas', '#efbf2c', ''),
    ('d-frambuaz', 'Bütün frambuaz', 20, 165, '1-evereat-raspberry-frambuaz-meyveli-paket', 'ahududu', '#d23468', ''),
    ('d-dut', 'Bütün dut', 25, 170, '1-evereat-mulberry-dut-meyveli-paket', 'dut', '#cdb882', ''),
]
PREMIUM = [
    ('p-cilek', 'Bütün çilek', 20, 215, '1-evereat-strawberry-cilek-meyveli', 'cilek', '#e2384b', ''),
    ('p-hurma', 'Dilim cennet hurması', 40, 215, '1-evereat-persimmmon-cennet-hurmasi-meyveli', 'hurma', '#ea7431', ''),
    ('p-kavun', 'Dilim kavun', 20, 245, '1-evereat-melon-kavun-meyveli', 'kavun', '#efa452', ''),
    ('p-ananas', 'Dilim ananas', 35, 270, '1-evereat-pineapple-ananas-meyveli', 'ananas', '#d9b332', ''),
    ('p-exotic', 'Exotic Mix', 21, 270, '1-evereat-exotic-bites-meyveli', 'ananas', '#f0953a', 'kavun, ananas, mango'),
    ('p-berry', 'Ever Berry Mix', 30, 270, '1-evereat-ever-berry-meyveli', 'ahududu', '#5b3f86', 'yaban mersini, çilek, ahududu, böğürtlen'),
    ('p-anatolian', 'Anatolian Mix', 36, 270, '1-evereat-anatolian-mix-meyveli', 'incir', '#9a6b3c', 'incir, dut, hurma'),
    ('p-frambuaz', 'Bütün frambuaz', 25, 305, '1-evereat-raspberry-ahududu-meyveli', 'ahududu', '#cc2f57', ''),
    ('p-mersin', 'Yaban mersini', 30, 315, '1-evereat-blueberry-yaban-mersini-meyveli', 'mersin', '#5560a8', ''),
    ('p-dut', 'Bütün dut', 40, 380, '1-evereat-mulberry-dut-meyveli', 'dut', '#6f7fb6', ''),
]
ALL = {p[0]: p for p in DAILY + PREMIUM}

# hero pedestals: product id, pedestal colour (pastel), pedestal height (% of stage)
PEDS = [
    ('d-elma', '#b9dc8a', 30),
    ('p-mersin', '#b8b9ec', 38),
    ('p-cilek', '#ff9fa8', 24),
    ('p-hurma', '#ffbf8a', 36),
    ('d-ananas', '#f7df7c', 29),
]

PLUS = '<svg class="i" width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'
ARROW = '<svg class="i" width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def line_of(pid):
    return 'daily' if pid.startswith('d-') else 'premium'


def add_btn(p, cls='card__add', text='Kutuya ekle'):
    pid, name, g, tl, img, fruit, col, mix = p
    return (f'<button class="{cls}" type="button" data-add="{pid}" data-name="{e(name)}" '
            f'data-line="{line_of(pid)}" data-g="{g}" data-price="{tl}" data-fruit="{fruit}" '
            f'aria-label="{e(name)}, {g} g, kutuya ekle">{PLUS}<span>{text}</span></button>')


def card(p):
    pid, name, g, tl, img, fruit, col, mix = p
    line = line_of(pid)
    kind = 'poşet' if line == 'daily' else 'teneke'
    sub = mix[0].upper() + mix[1:] if mix else 'Dondurularak kurutulmuş'
    tilt = ' data-sc-tilt="5"' if line == 'premium' else ''
    return (f'<article class="card card--{line}" id="{pid}" data-rail-item style="--c:{col}">'
            f'<div class="card__media"{tilt}><span class="card__badge">{g} g</span>'
            f'<img class="card__img" src="assets/obj/{img}.webp" alt="Evereat {e(name)} {g} g, {kind}" loading="lazy" decoding="async"></div>'
            f'<div class="card__body"><p class="card__brand">EVER EAT · <span>{"DAILY" if line == "daily" else "PREMIUM"}</span></p>'
            f'<h3 class="card__title">{e(name)} {g} g</h3><p class="card__sub">{e(sub)}</p>'
            f'<div class="card__foot"><p class="card__price"><b class="sc-nums">{tl},00</b> ₺</p>{add_btn(p)}</div></div>'
            f'</article>')


def peds():
    out = []
    for i, (pid, col, h) in enumerate(PEDS):
        p = ALL[pid]
        load = 'fetchpriority="high"' if i == 2 else 'loading="eager"'
        out.append(
            f'<button class="ped ped--{i}" type="button" style="--pc:{col};--ph:{h}%" data-ped="{pid}" '
            f'aria-label="{e(p[1])} {p[2]} g, seç">'
            f'<img class="ped__obj" src="assets/obj/{p[4]}.webp" alt="" {load}>'
            f'<span class="ped__col" aria-hidden="true"></span></button>')
    return ''.join(out)


def index_group(title, items):
    lis = ''.join(f'<li><a href="#{p[0]}" data-jump="{p[0]}"><i style="--c:{p[6]}"></i><span>{e(p[1])}</span>'
                  f'<span class="sc-nums">{p[2]} g · {p[3]} ₺</span></a></li>' for p in items)
    return f'<div class="idx__group"><p class="eyebrow">{title}</p><ul>{lis}</ul></div>'


def main():
    hp = ALL['p-cilek']
    html = (TEMPLATE
            .replace('{{DAILY}}', ''.join(card(p) for p in DAILY))
            .replace('{{PREMIUM}}', ''.join(card(p) for p in PREMIUM))
            .replace('{{PEDS}}', peds())
            .replace('{{INDEX}}', index_group('Daily · poşet', DAILY) + index_group('Premium · teneke', PREMIUM))
            .replace('{{HERO_ADD}}', add_btn(hp, 'pill__add', 'Kutuya ekle'))
            .replace('{{PLUS}}', PLUS).replace('{{ARROW}}', ARROW))
    (ROOT / 'index.html').write_text(html, encoding='utf-8')
    print('index.html', len(html))


TEMPLATE = r'''<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Ever Eat · Doğanın en çıtır hali</title>
<meta name="description" content="Evereat dondurularak kurutulmuş meyveler: Daily poşetler ve Premium tenekeler. Şeker ilavesiz, katkısız, %100 meyve.">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#5e0915">
<link rel="icon" href="assets/logo.webp">
<link rel="preload" href="fonts/general-sans-500.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="scrollcraft.css">
<link rel="stylesheet" href="site.css">
</head>
<body>

<a class="skip" href="#kutu">Kutuya geç</a>
<span data-sc-progress></span>

<header class="hdr">
  <div class="hdr__in">
    <a class="hdr__logo" href="#top" aria-label="Ever Eat, başa dön"><img src="assets/logo.webp" alt="Ever Eat" width="110" height="71"></a>
    <nav class="hdr__nav" aria-label="Bölümler">
      <a href="#daily" data-jump="daily">daily</a>
      <a href="#premium" data-jump="premium">premium</a>
      <a href="#kesit" data-jump="kesit">freeze dry</a>
      <a href="#anlar" data-jump="anlar">her an</a>
      <a href="#iletisim" data-jump="iletisim">iletişim</a>
    </nav>
    <div class="hdr__act">
      <a class="hdr__btn hdr__ig" href="https://www.instagram.com/evereat_tr/" target="_blank" rel="noopener" aria-label="Instagram"><svg class="i" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.8"/><circle cx="17.5" cy="6.5" r="1.2" fill="currentColor"/></svg></a>
      <button class="hdr__btn hdr__idx" type="button" aria-expanded="false" aria-controls="dizin" aria-label="Ürün dizini"><svg class="i" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M16 16l4.5 4.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></button>
    </div>
  </div>
</header>

<nav class="idx" id="dizin" aria-label="Ürün dizini" hidden>
  <div class="idx__in">
    <div class="idx__top"><p class="idx__title">Tüm ürünler <span class="sc-nums">18</span></p><button class="idx__x" type="button" data-idx-close aria-label="Kapat"><svg class="i" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button></div>
    <p class="idx__links"><a href="#kesit" data-jump="kesit">Freeze dry</a><a href="#besin" data-jump="besin">Besin değerleri</a><a href="#kutu" data-jump="kutu">Kutunuz</a><a href="#iletisim" data-jump="iletisim">İletişim</a></p>
    {{INDEX}}
  </div>
</nav>

<main id="top">

  <!-- 1 · Açılış: kaideler (pin + katmanlar) -->
  <section class="hero" data-sc-act="pin" data-sc-span="1.3" aria-label="Ever Eat">
    <div class="sc-stage hero__stage">
      <div class="hero__wall" aria-hidden="true"></div>
      <div class="hero__sun" aria-hidden="true" data-sc-parallax="-0.25"></div>
      <h1 class="hero__title" data-sc-cue="0 0.9 0 0.3">Doğanın en <em>çıtır hali.</em></h1>
      <div class="hero__peds" data-sc-parallax="-0.1">{{PEDS}}</div>
      <img class="hero__fruit hero__fruit--l" src="assets/fruit/cilek.webp" alt="" data-sc-parallax="1.1">
      <img class="hero__fruit hero__fruit--r" src="assets/fruit/ananas.webp" alt="" data-sc-parallax="0.8">
      <div class="pill" data-sc-cue="0 0.9 0 0.3">
        <button class="pill__nav" type="button" data-ped-step="-1" aria-label="Önceki ürün"><svg class="i" width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6l-6 6 6 6" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/></svg></button>
        <div class="pill__in">
          <p class="pill__name"><span data-pill-name>Bütün çilek</span> <small data-pill-meta>Premium · 20 g</small></p>
          <p class="pill__price"><b class="sc-nums" data-pill-price>215,00</b> ₺</p>
          {{HERO_ADD}}
        </div>
        <button class="pill__nav" type="button" data-ped-step="1" aria-label="Sonraki ürün"><svg class="i" width="16" height="16" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 6l6 6-6 6" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round"/></svg></button>
      </div>
    </div>
  </section>

  <!-- 2 · Daily rayı (pan) -->
  <section class="rail-sec rail-sec--daily" id="daily" data-sc-act="pan" data-sc-span="2.2" aria-labelledby="daily-h">
    <div class="sc-stage rail-sec__stage">
      <div class="rail-sec__head">
        <p class="eyebrow">Daily serisi</p>
        <h2 class="h2" id="daily-h">Her gün için,<br><em>cebe sığan poşet.</em></h2>
        <p class="lead">Okul çantasına, ofis çekmecesine, spor çantasına. 15 ile 30 g, 95 ile 170 ₺.</p>
      </div>
      <div class="rail" data-sc-pan="0">{{DAILY}}</div>
    </div>
  </section>

  <!-- 3 · Tepe: freeze dry (pin + --sc-p + iris) -->
  <section class="peak" id="kesit" data-sc-act="pin" data-sc-span="3.2" aria-labelledby="kesit-h">
    <div class="sc-stage peak__stage">
      <div class="peak__room" data-sc-reveal="iris" data-sc-reveal-at="0 0.1"></div>
      <div class="peak__ring" aria-hidden="true"></div>
      <div class="peak__fruit"><img src="assets/fruit/cilek.webp" alt="Dondurularak kurutulmuş bütün ve dilim çilek" loading="lazy"></div>
      <div class="peak__copy">
        <p class="eyebrow eyebrow--light">Freeze dry nedir?</p>
        <h2 class="h2 h2--light" id="kesit-h">Isıtmadan,<br><em>dondurarak.</em></h2>
        <div class="peak__lines">
          <p class="peak__line" data-sc-cue="0.12 0.4">Meyve önce, kesildiği haliyle dondurulur.</p>
          <p class="peak__line" data-sc-cue="0.38 0.68">Düşük basınçta içindeki buz, erimeden buhara döner. Şekli yerinde kalır.</p>
          <p class="peak__line" data-sc-cue="0.66 1 0.3 0">Geriye çıtır meyve kalır. Şeker, tatlandırıcı, koruyucu ya da renklendirici eklenmez.</p>
        </div>
        <ol class="steps" data-steps>
          <li><span class="steps__ic"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2v20M4 6l16 12M20 6L4 18" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></span><b>Donar</b></li>
          <li><span class="steps__ic"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 18c-2.5 0-4-1.8-4-4s1.8-4 4-4c.5-3 3-5 6-5s5.5 2.5 5.5 5.5c1.9.3 3.5 1.9 3.5 3.8 0 2.1-1.7 3.7-3.8 3.7z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg></span><b>Buz buhar olur</b></li>
          <li><span class="steps__ic"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 19c0-8 5-14 15-14 0 9-6 14-14 14zM5 19l7-7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></span><b>Çıtır kalır</b></li>
        </ol>
      </div>
    </div>
  </section>

  <!-- 4 · Premium rayı (pan + tilt), koyu oda -->
  <section class="rail-sec rail-sec--premium" id="premium" data-sc-act="pan" data-sc-span="2.6" aria-labelledby="premium-h">
    <div class="sc-stage rail-sec__stage">
      <div class="rail-sec__head">
        <p class="eyebrow eyebrow--light">Premium serisi</p>
        <h2 class="h2 h2--light" id="premium-h">Özel anlar için,<br><em>baskılı teneke.</em></h2>
        <p class="lead lead--light">On teneke, üç karışım. 20 ile 40 g, 215 ile 380 ₺.</p>
      </div>
      <div class="rail" data-sc-pan="0">{{PREMIUM}}</div>
    </div>
  </section>

  <!-- 5 · Her an yanında (flow) -->
  <section class="moments" id="anlar" aria-labelledby="anlar-h">
    <div class="wrap moments__in">
      <div class="moments__head" data-sc-in>
        <p class="eyebrow">Hayatın her anında</p>
        <h2 class="h2" id="anlar-h">Her an yanınızda,<br><em>erime derdi yok.</em></h2>
        <p class="lead">Kahvaltıda kasenin üstünde, sofrada, sporda, çantada. Fotoğraflar Evereat'in kendi çekimleri.</p>
        <ul class="uses">
          <li><span class="uses__ic"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 8h12v11a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2zM9 8V6a3 3 0 0 1 6 0v2M9 13h6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></span>Okul çantası</li>
          <li><span class="uses__ic"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="7" width="18" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M9 7V5h6v2M3 12h18" fill="none" stroke="currentColor" stroke-width="1.8"/></svg></span>Ofis çekmecesi</li>
          <li><span class="uses__ic"><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 10v4M6 8v8M18 8v8M21 10v4M6 12h12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></span>Spor çantası</li>
        </ul>
      </div>
      <div class="moments__grid" data-sc-in data-sc-stagger="90">
        <figure class="mo" style="--c:#5560a8"><img src="assets/life/blueberry-lifestyle.jpg" alt="Yaban mersini tenekesi ve yaban mersinli kase, mutfak tezgahında" loading="lazy"><figcaption><small>Kahvaltıda</small>Yaban mersini</figcaption></figure>
        <figure class="mo" style="--c:#8bbf4e"><img src="assets/life/apple-paket-lifestyle.jpg" alt="Dilim elma poşeti spor salonunda tezgah üzerinde" loading="lazy"><figcaption><small>Sporda</small>Dilim elma</figcaption></figure>
        <figure class="mo" style="--c:#5b3f86"><img src="assets/life/ever-berry-lifestyle.jpg" alt="Ever Berry tenekesi ve meyveli kase" loading="lazy"><figcaption><small>Kasenin üstünde</small>Ever Berry Mix</figcaption></figure>
        <figure class="mo" style="--c:#efa452"><img src="assets/life/melon-lifestyle.jpg" alt="Kavun tenekesi, arkadaşlarla akşam sofrasında" loading="lazy"><figcaption><small>Sofrada</small>Dilim kavun</figcaption></figure>
      </div>
    </div>
  </section>

  <!-- 6 · Besin değerleri (flow + count) -->
  <section class="nut" id="besin" aria-labelledby="besin-h">
    <div class="wrap nut__in">
      <div class="nut__head" data-sc-in>
        <p class="eyebrow">Besin değerleri</p>
        <h2 class="h2" id="besin-h">Etikette ne varsa,<br><em>o kadar.</em></h2>
        <p class="lead">Bütün çilek, 100 g başına. Değerler Evereat paket etiketinden; şekerler meyvenin kendisinden gelir.</p>
        <div class="nut__stats">
          <div><b><span data-sc-count="0 357">357</span></b><small>kcal</small></div>
          <div><b>21,4 g</b><small>lif</small></div>
          <div><b>7,14 g</b><small>protein</small></div>
          <div><b>0 g</b><small>tuz</small></div>
        </div>
      </div>
      <div class="nut__card" data-sc-in>
        <img class="nut__fruit" src="assets/fruit/cilek.webp" alt="" loading="lazy">
        <table class="nut__t">
          <caption>Bütün çilek · 100 g</caption>
          <tbody>
            <tr><th scope="row">Enerji</th><td>357 kcal <small>/ 1494 kJ</small></td></tr>
            <tr><th scope="row">Karbonhidrat</th><td>82,1 g</td></tr>
            <tr class="sub"><th scope="row">şekerler</th><td>53,6 g</td></tr>
            <tr><th scope="row">Lif</th><td>21,4 g</td></tr>
            <tr><th scope="row">Protein</th><td>7,14 g</td></tr>
            <tr><th scope="row">Yağ</th><td>0,79 g</td></tr>
            <tr class="sub"><th scope="row">doymuş yağ</th><td>0 g</td></tr>
            <tr><th scope="row">Tuz</th><td>0 g</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- 7 · Kutunuz (flow) -->
  <section class="boxsec" id="kutu" aria-labelledby="kutu-h">
    <div class="wrap boxsec__in">
      <div class="boxsec__head" data-sc-in>
        <p class="eyebrow">Kendi kutunu oluştur</p>
        <h2 class="h2" id="kutu-h">Gezerken seçtiklerin,<br><em>tek kutuda.</em></h2>
        <p class="lead">Kartlardaki “Kutuya ekle” ile köşedeki tenekeyi doldurun. Kutu bu tarayıcıda saklanır.</p>
        <ul class="trust">
          <li>Vegan</li><li>Glutensiz</li><li>Şeker ilavesiz</li><li>2 iş gününde kargoda</li>
        </ul>
      </div>
      <div class="plate" data-sc-in>
        <div class="plate__top"><p class="plate__title">Kutunuz</p><p class="plate__meta" data-box-meta>Henüz boş</p></div>
        <ol class="plate__list" data-box-list></ol>
        <p class="plate__empty" data-box-empty>Henüz ürün eklemediniz.</p>
        <div class="plate__bar"><span data-box-bar></span></div>
        <p class="plate__ship" data-box-ship>500 ₺ ve üzeri siparişte kargo ücretsiz.</p>
        <div class="plate__sum"><span>Toplam</span><p><b class="sc-nums" data-box-total>0</b> ₺</p></div>
        <a class="btn btn--red btn--block" href="https://evereat.com/" target="_blank" rel="noopener">Kutuyu evereat.com'da tamamla {{ARROW}}</a>
        <p class="plate__fine">İlk alışverişinize %10 indirim evereat.com'da.</p>
      </div>
    </div>
  </section>

</main>

<footer class="ftr" id="iletisim">
  <div class="wrap">
    <div class="ftr__top">
      <div>
        <p class="eyebrow eyebrow--light">Bize ulaşın</p>
        <h2 class="h2 h2--light">Sipariş, toptan ve<br><em>iş birlikleri için.</em></h2>
      </div>
      <a class="ftr__mail" href="mailto:info@evereat.com"><small>E-posta</small><span>info@evereat.com</span>{{ARROW}}</a>
    </div>
    <div class="ftr__cols">
      <div class="ftr__brand">
        <img src="assets/logo-white.webp" alt="Ever Eat" width="120" height="120" loading="lazy">
        <p>Dondurularak kurutulmuş meyve. %100 meyve, şeker ilavesiz, katkı maddesi içermez.</p>
      </div>
      <div><p class="ftr__h">Ürünler</p><a href="#daily" data-jump="daily">Daily poşetler</a><a href="#premium" data-jump="premium">Premium tenekeler</a><a href="#kutu" data-jump="kutu">Kendi kutunu oluştur</a></div>
      <div><p class="ftr__h">Ever Eat</p><a href="#kesit" data-jump="kesit">Freeze dry</a><a href="#besin" data-jump="besin">Besin değerleri</a><a href="https://evereat.com/" target="_blank" rel="noopener">evereat.com</a></div>
      <address><p class="ftr__h">İletişim</p><a href="tel:+905051125903">+90 505 112 59 03</a><a href="mailto:info@evereat.com">info@evereat.com</a><a href="https://www.instagram.com/evereat_tr/" target="_blank" rel="noopener">Instagram @evereat_tr</a><span>Zübeyde Hanım Mah. Seçim Sok. No: 2, Altındağ / Ankara</span></address>
    </div>
    <p class="ftr__word" aria-hidden="true">ever eat</p>
    <p class="ftr__fine">© 2026 Ever Eat · Tasarım önizlemesi: fiyatlar ve bilgiler evereat.com'dan alınmıştır.</p>
  </div>
</footer>

<!-- İmza hareketi: meyve kutusu -->
<aside class="tin" aria-label="Meyve kutusu">
  <button class="tin__btn" type="button" data-box-open aria-describedby="tin-sum">
    <span class="tin__can" aria-hidden="true">
      <span class="tin__lid"></span>
      <span class="tin__win"><span class="tin__heap" data-box-heap></span></span>
      <span class="tin__band"><span class="tin__fill" data-box-fill></span></span>
    </span>
    <span class="tin__sum" id="tin-sum" aria-live="polite"><b class="sc-nums" data-box-count>0</b><span class="tin__tl"> ürün · <b class="sc-nums" data-box-tl>0</b> ₺</span></span>
  </button>
</aside>

<script src="scrollcraft.js"></script>
<script src="site.js"></script>
</body>
</html>
'''

if __name__ == '__main__':
    main()
