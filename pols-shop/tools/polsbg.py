"""
Pol's ürün sahneleri: her ürünün yaşam fotoğrafındaki (renkli zemin + saçılmış meyve)
üst bölümünden, ortası 3D paket için boş kalan kare bir sahne üretir.

  img/p/<ürün>/bg.webp, bg-s.webp, bgb.webp
Yaşam fotoğrafı olmayan ürünler (meyve tozları) aynı meyvenin sahnesini ödünç alır.
"""
import os

import numpy as np
from PIL import Image, ImageFilter

from backdrop import theme_color

S = 1400
BORROW = {'freeze-fresh-cilek-tozu': 'freeze-fresh-cilek', 'freeze-fresh-portakal-tozu': 'freeze-fresh-portakal',
          'freeze-fresh-lime-tozu': 'freeze-fresh-kivi'}


def floor_color(a):
    """Fotoğrafın zemin rengi: sağ alt köşe ve alt kenarın ortası (paket ve panel dışında)."""
    H, W = a.shape[:2]
    patch = np.concatenate([a[int(H * .9):, int(W * .9):].reshape(-1, 3), a[int(H * .93):, int(W * .6):int(W * .7)].reshape(-1, 3)])
    return np.median(patch, 0)


def scene(photo):
    a = np.asarray(photo.convert('RGB').resize((1000, 1000), Image.LANCZOS), dtype=np.float32)
    col = floor_color(a)
    canvas = np.ones((S, S, 3), np.float32) * col
    # meyvelerin saçıldığı sol üst bölge: paketin ve sağdaki bilgi panelinin dışı
    crop = a[0:330, 0:640]
    cw = int(S * .82); chh = int(cw * 330 / 640)
    crop = np.asarray(Image.fromarray(crop.astype(np.uint8)).resize((cw, chh), Image.LANCZOS), dtype=np.float32)
    # kenarlara doğru zemine eriyen maske (sağ ve alt kenar)
    yy, xx = np.mgrid[0:chh, 0:cw].astype(np.float32)
    m = np.clip((chh - yy) / (chh * .5), 0, 1) * np.clip((cw - xx) / (cw * .3), 0, 1)
    m = (m * m * (3 - 2 * m))[..., None]

    def put(img, mask, x, y):
        h, w = img.shape[:2]
        reg = canvas[y:y + h, x:x + w]
        canvas[y:y + h, x:x + w] = reg * (1 - mask) + img * mask

    put(crop, m, 0, 0)
    # ortası hafif aydınlık, kenarları derin
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    r = np.hypot(xx - .55, (yy - .55) * 1.1)
    canvas *= (1.08 - r * .38)[..., None]
    return Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))


def flat(color_hex):
    c = np.array([int(color_hex[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    r = np.hypot(xx - .5, yy - .5)
    return Image.fromarray(np.clip(c * (1.12 - r * .6)[..., None], 0, 255).astype(np.uint8))


def write(src, d):
    s = src.copy()
    s.save(os.path.join(d, 'bg.webp'), 'WEBP', quality=80, method=6)
    s.thumbnail((640, 640), Image.LANCZOS)
    s.save(os.path.join(d, 'bg-s.webp'), 'WEBP', quality=76, method=6)
    b = src.resize((48, 48), Image.BOX).filter(ImageFilter.GaussianBlur(4))
    b.save(os.path.join(d, 'bgb.webp'), 'WEBP', quality=90)


def make_all(items, root, raw_path):
    by = {i['id']: i for i in items}
    for it in items:
        d = os.path.join(root, 'img', 'p', it['id'])
        life = next((s for s in it['srcs'] if 'copy' in s), None)
        donor = by.get(BORROW.get(it['id'], ''))
        if not life and donor:
            life = next((s for s in donor['srcs'] if 'copy' in s), None)
        src = scene(Image.open(raw_path(life))) if life else flat(it.get('col_hex') or '#e86a2c')
        write(src, d)
        it['bgc'], it['bgl'] = theme_color(src)
    return items
