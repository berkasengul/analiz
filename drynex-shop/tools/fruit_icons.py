"""Menüde üzerine gelince çıkan meyve ikonları: poşet ön yüz dokusundaki meyve çiziminden kesilir.

Kenarlara bağlı beyaz zemin saydam yapılır (meyvenin içindeki beyazlar korunur) → img/site/fr-<meyve>.webp
"""
import base64, io, os, re
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

FRUITS = ['cilek', 'mango', 'elma', 'muz', 'portakal']


def front(root, k):
    s = open(os.path.join(root, 'tex', f'{k}.js')).read()
    m = re.search(r'"f":\s*"data:image/webp;base64,([^"]+)"', s)
    return Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert('RGB')


def icon(im, y0=.415):
    w, h = im.size
    a = np.asarray(im.crop((int(w * .1), int(h * y0), int(w * .9), int(h * .775)))).astype(np.float32)
    mn, sat = a.min(2), a.max(2) - a.min(2)
    lab, _ = nd.label((mn > 205) & (sat < 40))
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    soft = np.clip((250 - mn) / 55, 0, 1)
    al = np.where(bg, 0.0, np.where(nd.binary_dilation(bg, iterations=3), soft, 1.0))
    al = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6))).astype(np.float32) / 255
    rgb = np.where(al[..., None] > .02, (a - 255 * (1 - al[..., None])) / np.maximum(al[..., None], 1e-3), 255)
    arr = np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8)
    A = arr[..., 3] > 60
    lab2, n2 = nd.label(A)
    sizes = nd.sum(A, lab2, range(1, n2 + 1))
    keep = np.isin(lab2, [i + 1 for i, s in enumerate(sizes) if s >= max(sizes) * .02])
    arr[..., 3] = np.where(nd.binary_dilation(keep, iterations=2), arr[..., 3], 0)
    img = Image.fromarray(arr, 'RGBA')
    img = img.crop(img.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox())
    s = 160 / max(img.size)
    return img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)


def make(root):
    for k in FRUITS:
        icon(front(root, k), .43 if k == 'muz' else .415).save(os.path.join(root, 'img', 'site', f'fr-{k}.webp'), 'WEBP', quality=90)


if __name__ == '__main__':
    make(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
