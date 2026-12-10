"""Etiket ve iç doku görsellerini tex/<ad>.js (data URI) dosyalarına yazar.
Dosyadan (file://) açıldığında da WebGL dokusu yüklenebilsin diye görseller JS içinde durur."""
import base64, io, sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import labels

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / 'tools' / '.cache' / 'labels'


def write(name, im, q=88, alpha=False):
    b = io.BytesIO()
    if alpha:
        im.save(b, 'WEBP', quality=q, method=6)
    else:
        im.convert('RGB').save(b, 'WEBP', quality=q, method=6)
    uri = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
    (ROOT / 'tex' / f'{name}.js').write_text(f'(window.NAT_TEX=window.NAT_TEX||{{}})["{name}"]="{uri}";\n')
    return len(uri)


def main():
    (ROOT / 'tex').mkdir(exist_ok=True)
    labels.build(CACHE)
    for f in sorted(CACHE.glob('[!_]*.png')):
        im = Image.open(f)
        n = write(f.stem, im, alpha=(f.stem == 'leaf'))
        print(f.stem, im.size, n // 1024, 'KB')


# ---------------------------------------------------------------- mısır unu kutusu
def rectify(im, quad, W, H):
    """quad: TL, TR, BR, BL (piksel) → W×H dikdörtgen."""
    import numpy as np
    from skimage.transform import ProjectiveTransform, warp
    src = np.array([[0, 0], [W, 0], [W, H], [0, H]], float)
    dst = np.array(quad, float)
    t = ProjectiveTransform.from_estimate(src, dst) if hasattr(ProjectiveTransform, 'from_estimate') else None
    if t is None:
        t = ProjectiveTransform(); t.estimate(src, dst)
    a = np.asarray(im.convert('RGB')).astype(float) / 255
    out = warp(a, t, output_shape=(H, W), order=3)
    return Image.fromarray((out * 255).clip(0, 255).astype('uint8'))


def box():
    from PIL import ImageDraw
    im = Image.open(ROOT / 'tools' / '.cache' / 'src' / 'misir-unu.webp')
    W, H = 1100, 1490
    front = rectify(im, [(1006, 2312), (2322, 2302), (2322, 4068), (1036, 4098)], W, H)
    raw = rectify(im, [(2540, 2168), (3782, 2194), (3776, 3706), (2552, 3762)], W, H)
    cut = 836
    back = raw.crop((0, 0, cut, H)).resize((W, H), Image.LANCZOS)
    real_side = raw.crop((cut + 6, 0, W, H))
    # yan yüz: üst sarı bant + krem gövde, dikey NATUVA
    D = int(W * .42)
    yel = front.getpixel((W // 2, 60))
    crm = front.getpixel((60, int(H * .45)))
    side = Image.new('RGB', (D, H), crm)
    d = ImageDraw.Draw(side)
    d.rectangle((0, 0, D, int(H * .245)), fill=yel)
    t = Image.new('RGBA', (int(H * .5), int(D * .5)), (0, 0, 0, 0))
    labels.spaced(ImageDraw.Draw(t), (t.size[0] / 2, t.size[1] / 2), 'NATUVA', labels.F('marc', int(D * .2)), (156, 133, 90), track=.35)
    t = t.rotate(90, expand=True)
    side.paste(t, ((D - t.size[0]) // 2, int(H * .45)), t)
    side2 = real_side.resize((D, H), Image.LANCZOS)
    write('mu-side2', side2, 88)
    top = Image.new('RGB', (W, D), yel)
    write('mu-front', front, 90)
    write('mu-back', back, 88)
    write('mu-side', side, 88)
    write('mu-top', top, 80)
    front.save(CACHE / '_mu-front.jpg')
    back.save(CACHE / '_mu-back.jpg')


if __name__ == '__main__':
    main()
    box()
