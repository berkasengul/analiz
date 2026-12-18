#!/usr/bin/env python3
"""
Antebella ürün sahneleri: her ürünün sayfasında 3D kavanozun arkasına gelen kendi arka planı.

Zemin ürünün kendi renginde yumuşak bir stüdyo ışığıdır; çevresinde ürünün içindeki kuruyemiş uçuşur
(fıstık ezmesi/kreması/sosu → Antep fıstığı, kaju kreması → kaju, badem → badem, fındık → fındık,
kakaolu ürünler → fındık + çikolata dalgası). Kuruyemişler Antebella'nın kendi infografiklerinden
rembg ile tek tek kesilir; derinliğe göre boyut, bulanıklık ve ışık verilir. Ortada kavanozun duracağı
alan boş kalır. Yerleşim ürün kimliğinden türetilen sabit tohumla yapılır: her ürünün sahnesi farklıdır.

Girdi:  tools/.cache/src/scene/{pistachios,kaju,badem,findik,kakao}.jpg
Çıktı:  tools/.cache/src/bg/<ürün id>.jpg   (1400×1400; build.py marka.BG_IMG ile okur)

  python3 tools/bgs.py [--sheet x.jpg]
"""
import os
import sys
import zlib

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', '.cache', 'src')
OUT = os.path.join(SRC, 'bg')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marka as M  # noqa: E402

FILES = {'fistik': 'pistachios.jpg', 'kaju': 'kaju.jpg', 'badem': 'badem.jpg', 'findik': 'findik.jpg', 'kakao': 'kakao.jpg'}
# ürün → (kuruyemişler, çikolata dalgası var mı)
MIX = {'kaju': (['kaju'], False), 'badem': (['badem'], False), 'findik': (['findik'], False),
       'kakaolu-findik': (['findik'], True), 'bomba': (['fistik', 'findik'], True), 'super-mix': (['fistik', 'findik'], True)}
SZ = 1400
CX, CY = .63, .5          # kavanozun ekrandaki yeri (sergi sayfasında sağ orta)


def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def cut_all(name):
    from rembg import new_session, remove
    global _S
    try:
        _S
    except NameError:
        _S = new_session('isnet-general-use')
    im = Image.open(os.path.join(SRC, 'scene', FILES[name])).convert('RGB')
    w, h = im.size
    reg = im.crop((0, 0, int(w * (.64 if name == 'kakao' else .56)), int(h * .52)))
    al = np.asarray(remove(reg, session=_S))[..., 3]
    m = al > 128
    lab, n = nd.label(m)
    nuts, splash = [], None
    W, H = reg.size
    sizes = nd.sum(m, lab, range(1, n + 1))
    for i, sl in enumerate(nd.find_objects(lab)):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        a = al.copy(); a[lab != i + 1] = 0
        p = reg.copy(); p.putalpha(Image.fromarray(a))
        p = p.crop((x0, y0, x1, y1))
        if name == 'kakao' and sizes[i] == sizes.max():
            splash = p
            continue
        if sizes[i] < 2500 or x0 == 0 or y0 == 0 or x1 >= W - 1 or y1 >= H - 1:
            continue
        nuts.append(p)
    return nuts, splash


def base(it):
    c = hexrgb(it['c']); dk = hexrgb(it['dk']); t0 = hexrgb(it['tile'])
    yy, xx = np.mgrid[0:SZ, 0:SZ].astype(np.float32) / SZ
    r = np.hypot(xx - CX, (yy - CY * .92) * 1.05)
    t = np.clip(r / .9, 0, 1) ** 1.15
    mid = (c * .55 + t0 * .45)
    a = mid[None, None] * (1 - t[..., None]) + dk[None, None] * t[..., None]
    # kavanozun altında ışık havuzu ve hafif masa yüzeyi
    pool = np.exp(-(((xx - CX) / .30) ** 2 + ((yy - .80) / .07) ** 2))
    a += (np.array([255, 248, 230], np.float32) - a) * (pool[..., None] * .22)
    floor = np.clip((yy - .74) / .26, 0, 1)
    a *= (1 - floor[..., None] * .25)
    return a


def place(scene, p, cx, cy, w, rot, blur, k):
    p = p.rotate(rot, expand=True, resample=Image.BICUBIC)
    p = p.crop(p.getbbox())
    h = max(4, round(p.height * w / p.width))
    p = p.resize((max(4, round(w)), h), Image.LANCZOS)
    a = np.asarray(p).astype(np.float32)
    a[..., :3] *= k
    p = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    # yumuşak gölge
    sh = Image.new('RGBA', p.size, (0, 0, 0, 0)); sh.putalpha(p.getchannel('A').point(lambda v: int(v * .35)))
    sh = sh.filter(ImageFilter.GaussianBlur(max(6, w * .08)))
    if blur > .4:
        p = p.filter(ImageFilter.GaussianBlur(blur))
    x, y = round(cx - p.width / 2), round(cy - p.height / 2)
    scene.alpha_composite(sh, (x + round(w * .05), y + round(w * .1)))
    scene.alpha_composite(p, (x, y))


def make(it, cuts):
    kinds, choco = MIX.get(it['id'], (['fistik'], False))
    rng = np.random.default_rng(zlib.crc32(it['id'].encode()))
    a = base(it)
    scene = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    if choco:
        sp = cuts['kakao'][1]
        side = rng.choice([-1, 1])
        place(scene, sp if side > 0 else sp.transpose(Image.FLIP_LEFT_RIGHT),
              SZ * (.5 + side * .44), SZ * .12, SZ * .62, rng.uniform(-20, 20), 3.0, .9)
        place(scene, sp.transpose(Image.FLIP_TOP_BOTTOM), SZ * (.5 - side * .46), SZ * .92, SZ * .5, rng.uniform(-25, 25), 7.0, .75)
    pool = [n for k in kinds for n in cuts[k][0]]
    pts = []
    tries = 0
    while len(pts) < 14 and tries < 4000:
        tries += 1
        # sahne ekranda ortadan kırpılır: kuruyemişler görünen şeritte, kavanozun iki yanında
        x, y = rng.uniform(-.02, 1.02), rng.uniform(.14, .9)
        if abs(x - CX) < .19 and .1 < y < .88:
            continue
        if any(np.hypot(x - px, y - py) < .14 for px, py, _ in pts):
            continue
        d = rng.uniform(0, .42) if x < .42 else rng.uniform(.15, 1)   # metnin arkası: küçük ve uzak
        pts.append((x, y, d))
    for x, y, d in sorted(pts, key=lambda p: p[2]):
        w = SZ * (.045 + d ** 1.6 * .1)
        blur = 1.6 if d < .25 else (0 if d < .7 else (d - .7) * 30)
        k = .62 + .38 * min(1, d * 1.4)
        place(scene, pool[int(rng.integers(len(pool)))], x * SZ, y * SZ, w, rng.uniform(0, 360), blur, k)
    out = np.asarray(scene.convert('RGB')).astype(np.float32)
    yy, xx = np.mgrid[0:SZ, 0:SZ].astype(np.float32) / SZ
    vig = 1 - .28 * np.clip(np.hypot(xx - .5, yy - .5) / .72, 0, 1) ** 2
    out *= vig[..., None]
    out += np.random.default_rng(3).normal(0, 2.2, out.shape[:2])[..., None]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def main():
    os.makedirs(OUT, exist_ok=True)
    cuts = {k: cut_all(k) for k in FILES}
    for it in M.ITEMS:
        make(it, cuts).save(os.path.join(OUT, f'{it["id"]}.jpg'), quality=90)
        print('.', end='', flush=True)
    print('\nsahneler:', len(M.ITEMS), '→', OUT)
    if '--sheet' in sys.argv:
        S = Image.new('RGB', (7 * 300, 2 * 300))
        for i, it in enumerate(M.ITEMS):
            im = Image.open(os.path.join(OUT, f'{it["id"]}.jpg')); im.thumbnail((300, 300))
            cut = Image.open(os.path.join(SRC, 'img', f'{it["id"]}.png')); cut.thumbnail((140, 150))
            im.paste(cut, (int(300 * CX - cut.width / 2), int(150 - cut.height / 2)), cut)
            S.paste(im, ((i % 7) * 300, (i // 7) * 300))
        S.save(sys.argv[-1])


if __name__ == '__main__':
    main()
