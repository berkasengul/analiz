"""Görsel yardımcıları (Sadef hattından): kesim, paket rengi, opak doku, data URI."""
import base64, io
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def P(*a):
    return os.path.join(ROOT, *a)


def save_webp(im, path, maxside, q=80):
    im = im.copy()
    im.thumbnail((maxside, maxside), Image.LANCZOS)
    im.save(path, 'WEBP', quality=q, method=6)
    return im.size


def cutout(im, thr=242):
    """Beyaz zemin üzerindeki paketi keser: kenara bağlı beyaz alanlar zemin sayılır."""
    a = np.asarray(im.convert('RGB')).astype(np.int16)
    mn, mx = a.min(2), a.max(2)
    bgish = (mn >= thr) & ((mx - mn) < 14)
    lab, _ = nd.label(bgish)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fg = ~np.isin(lab, list(border))
    fg = nd.binary_opening(fg, iterations=2)
    lab2, n2 = nd.label(fg)
    if n2 > 1:
        sizes = nd.sum(fg, lab2, range(1, n2 + 1))
        fg = lab2 == 1 + int(np.argmax(sizes))
    fg = nd.binary_fill_holes(fg)
    # beyaz baskılı paketlerde zemine değen beyaz alanlar kesilmesin: satır ve sütun boyunca
    # ilk ve son paket pikseli arasını doldur (poşet silueti her iki yönde de dışbükeydir)
    def span(m, axis):
        idx = np.arange(m.shape[axis])
        shp = [1, 1]; shp[axis] = -1
        idx = idx.reshape(shp)
        any_ = m.any(axis)
        lo = np.where(m, idx, 10**6).min(axis); hi = np.where(m, idx, -1).max(axis)
        lo = np.expand_dims(lo, axis); hi = np.expand_dims(hi, axis)
        return (idx >= lo) & (idx <= hi) & np.expand_dims(any_, axis)
    from skimage.morphology import convex_hull_image
    fg = convex_hull_image(span(fg, 1) & span(fg, 0))
    ys, xs = np.where(fg)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    alpha = Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))
    rgba = im.convert('RGB').copy()
    rgba.putalpha(alpha)
    return rgba.crop(box)


def pack_color(cut):
    """Paketin zemin rengi: kenarlara yakın, orta yükseklikteki şeritlerin medyanı."""
    a = np.asarray(cut).astype(np.int16)
    h, w = a.shape[:2]
    band = np.concatenate([a[int(h * .35):int(h * .7), int(w * .05):int(w * .12)].reshape(-1, 4),
                           a[int(h * .35):int(h * .7), int(w * .88):int(w * .95)].reshape(-1, 4)])
    band = band[band[:, 3] > 200][:, :3]
    c = np.median(band, 0).astype(int)
    return '#%02x%02x%02x' % tuple(c)


def hex2rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def font(size, bold=True):
    for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def back_face(front, info, color, brand, title):
    """Paketin arka yüzü: aynalanmış silüet + üst bant + ürünün besin değeri kartı."""
    # Arkadan bakıldığında doku yatay aynalanır: önce "arkadan görünüşü" kurup en sonda aynalıyoruz,
    # böylece silüet ön yüzle birebir çakışır ve yazılar arkadan doğru okunur.
    W, H = front.size
    mir = front.transpose(Image.FLIP_LEFT_RIGHT)
    alpha = mir.split()[3]
    rgb = hex2rgb(color)
    back = Image.new('RGBA', (W, H), rgb + (255,))
    top = int(H * (0.085 if brand == 'Melmond' else 0.06))
    back.paste(front.convert('RGB').crop((0, 0, W, top)), (0, 0))
    area = (0, top, W, H)
    aw, ah = area[2] - area[0], area[3] - area[1]
    if info is not None:
        iw, ih = info.size
        s = max(aw / iw, ah / ih) * 1.0
        card = info.convert('RGB').resize((int(iw * s), int(ih * s)), Image.LANCZOS)
        ox = (card.size[0] - aw) // 2
        oy = 0 if card.size[1] - ah < 40 else int((card.size[1] - ah) * 0.35)
        back.paste(card.crop((ox, oy, ox + aw, oy + ah)), (area[0], area[1]))
    else:
        d = ImageDraw.Draw(back)
        lum = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]
        ink = (255, 255, 255) if lum < 170 else (40, 26, 20)
        logo_file = P('img', 'site', 'melmond-logo.png' if brand == 'Melmond' else 'fruwy-logo.png')
        if os.path.exists(logo_file):
            lg = Image.open(logo_file).convert('RGBA')
            lw = int(W * 0.56)
            lg = lg.resize((lw, int(lg.size[1] * lw / lg.size[0])), Image.LANCZOS)
            r, g, b, a = lg.split()
            solid = Image.new('RGBA', lg.size, ink + (255,))
            solid.putalpha(a)
            back.alpha_composite(solid, ((W - lw) // 2, int(H * 0.2)))
        words, lines, cur = title.split(), [], ''
        f = font(int(W * 0.062))
        for w_ in words:
            t = (cur + ' ' + w_).strip()
            if d.textlength(t, font=f) > W * 0.78 and cur:
                lines.append(cur); cur = w_
            else:
                cur = t
        lines.append(cur)
        y = int(H * 0.42)
        for ln in lines:
            d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=ink)
            y += int(W * 0.085)
        f2 = font(int(W * 0.036), bold=False)
        extra = ['Gerçek meyve, seçkin çikolata.'] if brand == 'Melmond' else ['%100 meyve · Dondurularak kurutulmuş']
        for ln in extra + ['Serin ve kuru yerde saklayınız.', 'Sadef Gıda · Köşk / AYDIN']:
            y += int(W * 0.02)
            d.text(((W - d.textlength(ln, font=f2)) / 2, y), ln, font=f2, fill=ink)
            y += int(W * 0.05)
    # hafif silindirik gölgelendirme
    u = np.linspace(-1, 1, W)
    shade = (0.86 + 0.14 * (1 - np.abs(u) ** 2))[None, :, None]
    arr = (np.asarray(back.convert('RGB')).astype(np.float32) * shade).clip(0, 255).astype(np.uint8)
    out = Image.fromarray(arr)
    out.putalpha(alpha)
    return out.transpose(Image.FLIP_LEFT_RIGHT)


def kova_face(cut, color):
    """Kova gövdesi için opak doku: kesimin dışını paket rengiyle doldurur, kenarlardan biraz içeri alır."""
    W, H = cut.size
    bg = Image.new('RGBA', (W, H), hex2rgb(color) + (255,))
    bg.alpha_composite(cut)
    ix = int(W * 0.012)
    return bg.crop((ix, 0, W - ix, H)).convert('RGB')


def solid_face(im, radius=0.03):
    """Poşet dokusunu opak yapar: fotoğraf kesimindeki boşlukları (alt köşe, yan kenar) en yakın
    paket pikseliyle doldurur; dış hatta yalnızca hafif yuvarlatılmış köşe bırakır."""
    a = np.asarray(im.convert('RGBA'))
    W, H = im.size
    m = nd.binary_erosion(a[..., 3] > 200, iterations=3)
    idx = nd.distance_transform_edt(~m, return_distances=False, return_indices=True)
    rgb = a[..., :3][idx[0], idx[1]]
    S = 4
    big = Image.new('L', (W * S, H * S), 0)
    r = int(W * radius * S)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, W * S - 1, H * S - 1), r, fill=255)
    out = Image.fromarray(rgb.astype(np.uint8))
    out.putalpha(big.resize((W, H), Image.LANCZOS))
    return out


def data_uri(im, q=84, fmt='WEBP'):
    b = io.BytesIO()
    im.save(b, fmt, quality=q, method=6)
    return f'data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}'


