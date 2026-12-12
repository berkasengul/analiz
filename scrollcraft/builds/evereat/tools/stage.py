#!/usr/bin/env python3
"""Hero stage assets: forest background (user supplied) and halo-cleaned product cutouts
cropped tight to their alpha so the bottom edge sits on a platform."""
from pathlib import Path
from PIL import Image, ImageFilter, ImageChops
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'tools/.cache/src/forest.webp'
OUT = ROOT / 'assets/stage'
OUT.mkdir(exist_ok=True)

bg = Image.open(SRC).convert('RGB')
bg.save(OUT / 'forest.webp', quality=88, method=6)
bg.resize((836, 471), Image.LANCZOS).save(OUT / 'forest-s.webp', quality=82, method=6)

def clean(name):
    im = Image.open(ROOT / f'assets/obj/{name}.webp').convert('RGBA')
    a = np.asarray(im).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3]
    # white halo: light, unsaturated pixels near the edge of the alpha
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1)
    edge = np.asarray(Image.fromarray(al.astype(np.uint8)).filter(ImageFilter.MinFilter(9))) < 250
    halo = edge & (mn > 200) & (sat < 0.12)
    al = np.where(halo, 0, al)
    m = Image.fromarray(al.astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    im.putalpha(m)
    bb = m.point(lambda v: 255 if v > 24 else 0).getbbox()
    im = im.crop(bb)
    im.save(OUT / f'{name}.webp', quality=90, method=6)
    print(name, im.size)

for n in ['1-evereat-strawberry-cilek-meyveli', '1-evereat-blueberry-yaban-mersini-meyveli',
          '1-evereat-green-apple-elma-meyveli-paket', '1-evereat-persimmmon-cennet-hurmasi-meyveli',
          '1-evereat-pineapple-ananas-meyveli-paket']:
    clean(n)
