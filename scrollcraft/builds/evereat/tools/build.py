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

# hero: the user's forest photo (1672 x 941) with five hanging walnut platforms.
# product id, platform top-surface centre x, surface y, platform width (image px, measured), size factor
SCENE_W, SCENE_H = 1672, 941
PEDS = [
    ('d-elma', 154, 600, 264, .8),
    ('p-mersin', 462, 624, 289, .84),
    ('p-cilek', 833, 599, 402, .74),
    ('p-hurma', 1209, 624, 290, .78),
    ('d-ananas', 1524, 600, 260, .82),
]
STAGE_IMG = {  # halo-cleaned crops from tools/stage.py
    'd-elma': '1-evereat-green-apple-elma-meyveli-paket',
    'p-mersin': '1-evereat-blueberry-yaban-mersini-meyveli',
    'p-cilek': '1-evereat-strawberry-cilek-meyveli',
    'p-hurma': '1-evereat-persimmmon-cennet-hurmasi-meyveli',
    'd-ananas': '1-evereat-pineapple-ananas-meyveli-paket',
}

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
    tilt = ''
    return (f'<article class="card card--{line}" id="{pid}" data-rail-item style="--c:{col}">'
            f'<div class="card__media"{tilt}><span class="card__badge">{g} g</span>'
            f'<img class="card__img" src="assets/obj/{img}.webp" alt="Evereat {e(name)} {g} g, {kind}" loading="lazy" decoding="async"></div>'
            f'<div class="card__body"><p class="card__brand">EVER EAT · <span>{"DAILY" if line == "daily" else "PREMIUM"}</span></p>'
            f'<h3 class="card__title">{e(name)} {g} g</h3><p class="card__sub">{e(sub)}</p>'
            f'<div class="card__foot"><p class="card__price"><b class="nums">{tl},00</b> ₺</p>{add_btn(p)}</div></div>'
            f'</article>')


def peds():
    out = []
    for i, (pid, cx, sy, pw, k) in enumerate(PEDS):
        p = ALL[pid]
        w = pw * k
        st = (f'left:{(cx - w / 2) / SCENE_W * 100:.3f}%;bottom:{(SCENE_H - sy) / SCENE_H * 100:.3f}%;'
              f'width:{w / SCENE_W * 100:.3f}%;--d:{i}')
        load = 'fetchpriority="high"' if i == 2 else 'loading="eager"'
        out.append(
            f'<button class="spot" type="button" style="{st}" data-ped="{pid}" data-cx="{cx / SCENE_W:.4f}" '
            f'aria-label="{e(p[1])} {p[2]} g, seç">'
            f'<span class="spot__shadow" aria-hidden="true"></span>'
            f'<span class="spot__body"><img class="spot__img" src="assets/stage/{STAGE_IMG[pid]}.webp" alt="" {load}></span>'
            f'<span class="spot__tag" aria-hidden="true"><b>{e(p[1])}</b><i>{p[3]},00 ₺</i></span></button>')
    return ''.join(out)


def index_group(title, items):
    lis = ''.join(f'<li><a href="#{p[0]}" data-jump="{p[0]}"><i style="--c:{p[6]}"></i><span>{e(p[1])}</span>'
                  f'<span class="nums">{p[2]} g · {p[3]} ₺</span></a></li>' for p in items)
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


TEMPLATE = (ROOT / 'tools/template.html').read_text(encoding='utf-8')

if __name__ == '__main__':
    main()
