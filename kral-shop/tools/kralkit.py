"""Kral Pestil ambalaj dokuları: karton kutu, lokum kutusu (perspektif düzeltme), kavanoz ve şişe.

Her işlev bir ürün fotoğrafından 3D görüntüleyicinin beklediği dokuları üretir:
  kutu     → ön yüz (fotoğraf), yan yüz, arka yüz
  kavanoz  → gövde ön yüzü (fotoğraf), arka yüz, döndürme profili, kapak ölçüsü ve rengi
Arka yüzler fotoğrafın renklerinden ve markanın bilgilerinden üretilir; arkadan bakıldığında doku
dokular arkadan okunacak yönde üretilir (poşette ayrıca aynalanır).
"""
import colorsys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd
from skimage.transform import ProjectiveTransform, warp

SERIF_B = '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf'
SERIF = '/usr/share/fonts/truetype/crosextra/Caladea-Regular.ttf'
SANS = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
SANS_B = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
NAVY = (27, 52, 99)
GOLD = (201, 168, 96)
CREAM = (246, 240, 226)


def F(path, size):
    return ImageFont.truetype(path, max(8, int(size)))


def hexs(c):
    return '#%02x%02x%02x' % tuple(int(v) for v in c[:3])


def fg_mask(im, thr=30):
    """Beyaz zeminden ayrılan nesne maskesi (en büyük bileşen, delikleri dolu)."""
    a = np.asarray(im.convert('RGB')).astype(np.int16)
    m = (255 * 3 - a.sum(-1)) > thr
    m = nd.binary_opening(m, iterations=1)
    lab, n = nd.label(m)
    if n > 1:
        sizes = nd.sum(m, lab, range(1, n + 1))
        m = lab == 1 + int(np.argmax(sizes))
    return nd.binary_fill_holes(m)


def upscale(im, target_w):
    if im.size[0] >= target_w:
        return im
    s = target_w / im.size[0]
    out = im.resize((int(im.size[0] * s), int(im.size[1] * s)), Image.LANCZOS)
    return out.filter(ImageFilter.UnsharpMask(radius=1.6, percent=60, threshold=2))


def logo_mark(logo, width, color):
    """Kral logosunun (lacivert kare üzerinde altın) altın kısmını istenen renkte tek renkli işarete çevirir."""
    a = np.asarray(logo.convert('RGB')).astype(np.int16)
    gold = (a[..., 0] - a[..., 2] > 40) & (a[..., 0] > 120)
    al = Image.fromarray((gold * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    ys, xs = np.nonzero(gold)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    al = al.crop(box)
    h = int(al.size[1] * width / al.size[0])
    al = al.resize((width, h), Image.LANCZOS)
    out = Image.new('RGBA', al.size, tuple(color) + (255,))
    out.putalpha(al)
    return out


def text_c(d, y, txt, font, fill, W):
    d.text(((W - d.textlength(txt, font=font)) / 2, y), txt, font=font, fill=fill)
    return y + font.size * 1.25


def wrap(d, txt, font, maxw):
    lines, cur = [], ''
    for w in txt.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    return lines + [cur]


def back_panel(W, H, bg, ink, logo, title, lines, weight):
    """Ambalajın arka yüzü: logo, ürün adı, kısa bilgi, gramaj ve üretici."""
    im = Image.new('RGB', (int(W), int(H)), tuple(int(v) for v in bg[:3]))
    d = ImageDraw.Draw(im)
    pad = W * 0.09
    d.rectangle((pad * 0.45, pad * 0.45, W - pad * 0.45, H - pad * 0.45), outline=tuple(GOLD), width=max(2, int(W * 0.006)))
    mk = logo_mark(logo, int(min(W * 0.34, H * 0.3)), GOLD if sum(bg) < 300 else NAVY)
    y = H * 0.09
    im.paste(mk, (int((W - mk.size[0]) / 2), int(y)), mk)
    y += mk.size[1] + H * 0.035
    ft = F(SERIF_B, min(W * 0.075, H * 0.06))
    for ln in wrap(d, title, ft, W - pad * 2):
        y = text_c(d, y, ln, ft, ink, W)
    y += H * 0.015
    fs = F(SANS, min(W * 0.034, H * 0.028))
    for para in lines:
        for ln in wrap(d, para, fs, W - pad * 2.2):
            y = text_c(d, y, ln, fs, ink, W)
        y += fs.size * 0.5
        if y > H * 0.82:
            break
    fw = F(SANS_B, min(W * 0.045, H * 0.036))
    text_c(d, H * 0.86, weight, fw, ink, W)
    fm = F(SANS, min(W * 0.026, H * 0.022))
    text_c(d, H * 0.86 + fw.size * 1.5, 'Büyükbayraktar Gıda · Gümüşhane', fm, ink, W)
    return im


# ------------------------------------------------------------------ karton kutu
def carton(im, logo, title, lines, weight, depth=0.2, tex_w=900):
    """Düz ön görünüşlü karton kutu fotoğrafı → ön, yan, arka dokular."""
    m = fg_mask(im, 24)
    ys, xs = np.nonzero(m)
    # kenardaki yumuşak gölge ve yuvarlak köşe kaymasını kırp
    box = (xs.min() + 2, ys.min() + 2, xs.max() - 1, ys.max() - 1)
    front = upscale(im.convert('RGB').crop(box), tex_w)
    W, H = front.size
    a = np.asarray(front).astype(np.float32)
    # yan yüz: ön yüzün sol ve sağ kenar sütunlarının ortalaması, derinlik genişliğine yayılır
    edge = (a[:, 3:10].mean(1) + a[:, -10:-3].mean(1)) / 2
    sw = max(24, int(W * depth))
    side = np.repeat(edge[:, None, :], sw, 1)
    side *= np.linspace(0.92, 1.0, sw)[None, :, None]
    side = Image.fromarray(side.clip(0, 255).astype(np.uint8))
    bgc = np.median(a[int(H * .3):int(H * .7), 2:8].reshape(-1, 3), 0)
    lum = 0.3 * bgc[0] + 0.59 * bgc[1] + 0.11 * bgc[2]
    bg = CREAM if lum > 150 else bgc
    back = back_panel(W, H, bg, NAVY if lum > 150 else CREAM, logo, title, lines, weight)
    return dict(front=front, side=side, back=back, a=round(W / H, 4), d=depth,
                c=hexs(np.median(a[2:12, int(W * .3):int(W * .7)].reshape(-1, 3), 0)))


# ------------------------------------------------------------------ lokum kutusu (açılı çekim)
LOKUM_FRONT = [(120, 47), (486, 39), (483, 266), (121, 307)]   # sol üst, sağ üst, sağ alt, sol alt (511×335 görselde)
LOKUM_SIDE = [(94, 46), (120, 47), (121, 307), (95, 305)]
LOKUM_ASPECT = 1.56


def rectify(im, quad, W, H):
    src = np.array(quad, dtype=float)
    dst = np.array([(0, 0), (W, 0), (W, H), (0, H)], dtype=float)
    t = ProjectiveTransform.from_estimate(dst, src)
    a = warp(np.asarray(im.convert('RGB')) / 255.0, t, output_shape=(H, W), order=3, mode='edge')
    return Image.fromarray((a * 255).clip(0, 255).astype(np.uint8))


def lokum_box(im, logo, title, lines, weight, tex_w=1100):
    sx = im.size[0] / 511
    q = [(x * sx, y * sx) for x, y in LOKUM_FRONT]
    W = tex_w; H = int(W / LOKUM_ASPECT)
    # renderdeki düşük çözünürlük: önce 3 kat büyüt, sonra düzelt
    big = im.convert('RGB').resize((im.size[0] * 3, im.size[1] * 3), Image.LANCZOS)
    front = rectify(big, [(x * 3, y * 3) for x, y in q], W, H).filter(ImageFilter.UnsharpMask(1.4, 55, 2))
    sd = rectify(big, [(x * sx * 3, y * sx * 3) for x, y in LOKUM_SIDE], 60, H)
    side = sd.resize((int(W * 0.2), H), Image.LANCZOS)
    a = np.asarray(front).astype(np.float32)
    border = np.median(np.concatenate([a[2:10].reshape(-1, 3), a[-10:-2].reshape(-1, 3)]), 0)
    back = back_panel(W, H, border, CREAM, logo, title, lines, weight)
    return dict(front=front, side=side, back=back, a=round(W / H, 4), d=0.2, c=hexs(border))


# ------------------------------------------------------------------ kavanoz / şişe
def _hsv(c):
    return colorsys.rgb_to_hsv(*(np.asarray(c, dtype=float) / 255))


def jar(im, logo, title, lines, weight, bottle=False, cap_end=None, tex_h=1100):
    """Kavanoz fotoğrafı → gövde profili + kapak ölçüsü + ön/arka gövde dokusu.

    Profil sol kenardan ölçülür (sağ altta zemine düşen gölge silüete karışmasın); kapak
    satırları rengine göre (altın kapak: düşük doygunluk, parlak; şişe kapağı: koyu) bulunur."""
    rgb = im.convert('RGB')
    a = np.asarray(rgb).astype(np.float32)
    from skimage.morphology import convex_hull_image
    m = convex_hull_image(fg_mask(rgb, 40))       # beyaz etiket zemine karışsa da silüet tam kalır
    ys = np.nonzero(m.any(1))[0]
    y0, y1 = ys[0], ys[-1]
    left = np.array([np.argmax(m[y]) if m[y].any() else -1 for y in range(a.shape[0])])
    right = np.array([a.shape[1] - 1 - np.argmax(m[y][::-1]) if m[y].any() else -1 for y in range(a.shape[0])])
    # eksen: kapağın orta bölümündeki satırların ortası (kapakta gölge yok)
    mid_rows = range(y0 + int((y1 - y0) * 0.08), y0 + int((y1 - y0) * 0.14))
    cx = float(np.median([(left[y] + right[y]) / 2 for y in mid_rows]))

    def row_hsv(y):
        w = right[y] - left[y]
        return _hsv(np.median(a[y, int(cx - w / 6):int(cx + w / 6)], 0))

    # kapak sonu
    if cap_end is None:
        start = y0 + int((y1 - y0) * 0.06)
        cap_end = start
        bad = 0
        for y in range(start, y1):
            h, s, v = row_hsv(y)
            lidlike = (s < 0.36 and v > 0.55) if not bottle else (v < 0.3)
            bad = 0 if lidlike else bad + 1
            if bad >= 3:
                cap_end = y - 3
                break
    else:
        cap_end = y0 + int((y1 - y0) * cap_end)
    lid_rows = range(y0 + int((cap_end - y0) * 0.45), cap_end)
    lid_r = float(np.median([cx - left[y] for y in lid_rows]))
    lid_c = np.median(np.concatenate([a[y, int(cx - lid_r * .5):int(cx + lid_r * .5)] for y in lid_rows]), 0)
    lid_h = (cap_end - y0) * 0.62           # fotoğraftaki kapak üstten de göründüğü için yüksekliği kısaltılır
    # gövde: kapağın hemen altından, alt kenarın elips eğrisi başlayana kadar
    body0 = cap_end + 1
    r = np.array([max(0.0, cx - left[y]) for y in range(body0, y1 + 1)])
    r = nd.median_filter(r, 7, mode='nearest')
    rmax = float(np.percentile(r, 98))
    cut = len(r)
    for k in range(len(r) - 1, int(len(r) * 0.6), -1):
        if r[k] >= 0.94 * float(np.median(r[int(len(r) * .55):int(len(r) * .8)])):
            cut = k + 1
            break
    r = r[:cut]
    body1 = body0 + cut - 1
    # gövdenin üstü kapağın içine girsin: ilk satırları kapak yarıçapının hafif altına çek
    R = max(rmax, lid_r)
    step = max(1, len(r) // 70)
    prof = []
    for k in range(0, len(r), step):
        y = (body1 - (body0 + k)) / R                    # alttan yukarı
        prof.append([round(float(min(r[k], R) / R), 4), round(float(y), 4)])
    prof = prof[::-1]
    prof[-1][0] = min(prof[-1][0], lid_r / R * 0.97)
    prof.append([round(float(lid_r / R * 0.9), 4), round(float((body1 - body0 + lid_h * 0.25) / R), 4)])
    # ön doku: gövde satırları, [cx-R, cx+R] genişliğinde; zemin pikselleri en yakın gövde pikseliyle doldurulur
    x0, x1 = int(round(cx - R)), int(round(cx + R))
    crop = rgb.crop((x0, body0, x1, body1 + 1))
    cm = m[body0:body1 + 1, max(0, x0):x1]
    ca = np.asarray(crop).astype(np.uint8)
    if cm.shape[1] < ca.shape[1]:
        cm = np.pad(cm, ((0, 0), (ca.shape[1] - cm.shape[1], 0)))
    inner = nd.binary_erosion(cm, iterations=2)
    idx = nd.distance_transform_edt(~inner, return_distances=False, return_indices=True)
    ca = ca[idx[0], idx[1]]
    # gövdenin üst satırları yeni profil uzantısına da yayılsın (kapak altı)
    ext = max(2, int(lid_h * 0.25))
    ca = np.concatenate([np.repeat(ca[:1], ext, 0), ca], 0)
    front = Image.fromarray(ca)
    th = tex_h
    tw = int(front.size[0] * th / front.size[1])
    front = upscale(front, tw).resize((tw, th), Image.LANCZOS)
    # arka doku: her satırda kenar sütunlarının rengi soldan sağa harmanlanır
    fa = np.asarray(front).astype(np.float32)
    W, H = front.size
    lc = np.median(fa[:, int(W * .05):int(W * .12)], 1)
    rc = np.median(fa[:, int(W * .88):int(W * .95)], 1)
    t = np.linspace(0, 1, W)[None, :, None]
    back = lc[:, None, :] * (1 - t) + rc[:, None, :] * t
    back = nd.gaussian_filter(back, (2, 6, 0))
    bimg = Image.fromarray(back.clip(0, 255).astype(np.uint8))
    # etiket bölgesi: kenar renginin açık (krem) olduğu satırlar
    lum = (0.3 * back[:, W // 2, 0] + 0.59 * back[:, W // 2, 1] + 0.11 * back[:, W // 2, 2])
    rows = np.nonzero(lum > 175)[0]
    if len(rows) > H * 0.15:
        ly0, ly1 = rows.min(), rows.max()
        lbl_bg = tuple(int(v) for v in np.median(back[ly0:ly1, W // 2], 0))
        pw = int(W * 0.5)
        panel = back_panel(pw, ly1 - ly0, lbl_bg, NAVY, logo, title, lines[:1], weight)
        panel = panel.crop((int(pw * 0.03), int((ly1 - ly0) * 0.03), int(pw * 0.97), int((ly1 - ly0) * 0.97)))
        bimg.paste(panel, ((W - panel.size[0]) // 2, ly0 + int((ly1 - ly0) * 0.03)))
    body_c = np.median(fa[int(H * .02):int(H * .1), int(W * .3):int(W * .7)].reshape(-1, 3), 0)
    return dict(front=front, back=bimg, prof=prof,
                lid=dict(r=round(float(lid_r / R), 4), h=round(float(lid_h / R), 4), c=hexs(lid_c), m=0 if bottle else 1),
                c=hexs(body_c), a=round(float(2 * R / (body1 - y0)), 4))
