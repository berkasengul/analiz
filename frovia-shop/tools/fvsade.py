"""Sade dondurma poşeti: freshbak.com'da yalnızca afişlerde küçük göründüğü için fıstıklı poşetin
tasarımından yeniden kurulur (aynı şablon; dondurma kremleşir, yazılar 'SADE DONDURMA / PLAIN ICE CREAM')."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
import os

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'general-sans-700.ttf')


def nconv_fill(a, keep, sigma, src=None):
    """keep=False olan pikselleri çevredeki (src, varsayılan keep) piksellerin bulanık ortalamasıyla doldur."""
    w = (keep if src is None else src).astype(np.float32)
    out = a.copy()
    num = np.stack([ndi.gaussian_filter(a[..., c] * w, sigma) for c in range(3)], -1)
    den = ndi.gaussian_filter(w, sigma)[..., None]
    fill = num / np.maximum(den, 1e-4)
    out[~keep] = fill[~keep]
    return out


def make_sade(pst):
    """pst: fıstıklı poşet kesimi (RGBA, ~806×868). Aynı boyutta sade poşet döner."""
    W, H = pst.size
    sx = sy = 1.0   # fvcut.pouch_cut çıktısı (762×861) üzerinde ölçüldü
    B = lambda x0, y0, x1, y1: (int(x0 * sx), int(y0 * sy), int(x1 * sx), int(y1 * sy))
    rgba = np.asarray(pst).astype(np.float32)
    a = rgba[..., :3].copy()
    lum = a @ np.array([.299, .587, .114], np.float32)
    # 1) dondurma bölgeleri: toplar, alttaki kalıp ve sağ alttaki küçük yığın
    yy, xx = np.mgrid[0:H, 0:W]
    badge = (xx - 198 * sx) ** 2 + (yy - 602 * sy) ** 2 < (60 * sx) ** 2   # "Crispy & Crunchy" rozeti
    protect = badge.copy()
    protect[:int(292 * sy), :int(268 * sx)] = True     # "DONDURULARAK KURUTULMUŞ" yazısı
    protect[:int(300 * sy), int(512 * sx):] = True     # altın ok ve "MADE FROM" yazısı
    for box, cl, lt, span in ((B(180, 212, 592, 458), 6, 140, False), (B(205, 566, 574, 720), 16, 125, True), (B(594, 582, 704, 726), 10, 105, True)):
        x0, y0, x1, y1 = box
        sub = a[y0:y1, x0:x1]; L = lum[y0:y1, x0:x1]
        mx, mn = sub.max(2), sub.min(2)
        ice = (L > lt) & ((mx - mn) < 110) & ~protect[y0:y1, x0:x1]
        body = ndi.binary_fill_holes(ndi.binary_closing(ice, iterations=cl)) & ~protect[y0:y1, x0:x1]
        body = ndi.binary_opening(body, iterations=2)
        if span:   # kalıp ve yığın dikdörtgensi: satır satır kenardan kenara doldur (kenardaki fıstıklar da kalksın)
            sp = np.zeros_like(body)
            for r in range(body.shape[0]):
                c = np.where(body[r])[0]
                if len(c) > 4: sp[r, c.min():c.max() + 1] = True
            for c_ in range(sp.shape[1]):
                r_ = np.where(sp[:, c_])[0]
                if len(r_) > 4: sp[r_.min():min(sp.shape[0], r_.max() + 5), c_] = True   # alt kenardaki gölgeli şerit
            body = sp & ~protect[y0:y1, x0:x1]
        # parçacıkların yerine çevredeki dondurmanın aydınlığı
        w = (ice & body).astype(np.float32)
        Ls = ndi.gaussian_filter(L * w, 3) / np.maximum(ndi.gaussian_filter(w, 3), 1e-4)
        Lf = np.where(ice, L, Ls)
        ref = np.percentile(Lf[body], 97) if body.any() else 230
        cream = np.array([253, 248, 236], np.float32)
        shade = np.clip(Lf / ref, 0, 1.04)[..., None]
        cr = cream * (0.18 + 0.82 * shade)
        edge = ndi.gaussian_filter(body.astype(np.float32), 1.0)[..., None]
        a[y0:y1, x0:x1] = sub * (1 - edge) + cr * edge
    # 2) yazıları sil (krem yazı pikselleri) ve yeniden yaz
    lum = a @ np.array([.299, .587, .114], np.float32)
    txt = np.zeros(lum.shape, bool)
    for box in (B(34, 264, 262, 287), B(34, 722, 410, 770), B(386, 771, 730, 810)):
        x0, y0, x1, y1 = box
        txt[y0:y1, x0:x1] = lum[y0:y1, x0:x1] > 45
    txt = ndi.binary_dilation(txt, iterations=4)
    a = nconv_fill(a, ~txt, 10, src=~txt & (lum < 70))   # açık renkli yazılar dolguya karışmasın
    out = Image.fromarray(np.clip(np.dstack([a, rgba[..., 3:]]), 0, 255).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(out)
    ink = (244, 240, 226, 255)
    f1 = ImageFont.truetype(FONT, int(19.5 * sy))
    d.text(B(36, 262, 0, 0)[:2], 'SADE DONDURMA', font=f1, fill=ink)
    f2 = ImageFont.truetype(FONT, int(40 * sy))
    d.text(B(36, 722, 0, 0)[:2], 'DRIED PLAIN', font=f2, fill=ink)
    return out
