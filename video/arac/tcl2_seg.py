# TCL v2 videosu: ekran kayıtlarından B-roll parçaları (1920x1080, 30 fps)
import subprocess, sys, os, math, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

H = os.path.dirname(os.path.abspath(__file__))
SRC = f"{H}/src"; OUT = f"{H}/seg"; os.makedirs(OUT, exist_ok=True)
FPS = 30; W, HH = 1920, 1080
F = lambda n, s: ImageFont.truetype(f"{H}/fonts/{n}.ttf", s)
CREAM = (245, 235, 221); GOLD = (232, 180, 90); LIME = (214, 249, 74); INK = (21, 16, 12)

def ease(p):
    p = min(1, max(0, p)); return p * p * (3 - 2 * p)

# ---- arka plan: koyu espresso degrade + vinyet
def make_bg():
    y, x = np.mgrid[0:HH, 0:W].astype(np.float32)
    g = 1 - 0.55 * np.sqrt(((x - W / 2) / (W * .7)) ** 2 + ((y - HH * .45) / (HH * .8)) ** 2)
    base = np.array([40, 27, 18], np.float32)[None, None] * np.clip(g, .25, 1)[..., None]
    return np.clip(base, 0, 255).astype(np.uint8)
BG = make_bg()

def reader(src, t0, dur, size):
    w, h = size
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", src,
                          "-vf", f"fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = w * h * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)
    p.wait()

class Writer:
    def __init__(self, path):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}",
                                   "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                                   "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    def write(self, f): self.p.stdin.write(np.ascontiguousarray(f).tobytes())
    def close(self): self.p.stdin.close(); self.p.wait()

def probe(src):
    o = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                            "stream=width,height", "-of", "json", src]))["streams"][0]
    return o["width"], o["height"]

def rrect_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], r, fill=255)
    return np.asarray(m, np.float32)[..., None] / 255

_shadow_cache = {}
def paste_box(canvas, img, box, radius=18, shadow=True, alpha=1.0):
    """img'yi box=(x,y,w,h) alanına yuvarlak köşeli, gölgeli yapıştır."""
    x, y, w, h = [int(round(v)) for v in box]
    if w < 4 or h < 4: return
    im = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA if w < img.shape[1] else cv2.INTER_CUBIC)
    m = rrect_mask(w, h, radius) * alpha if radius > 0 else np.full((h, w, 1), alpha, np.float32)
    if shadow and radius > 0:
        key = (w, h)
        if key not in _shadow_cache:
            s = Image.new("L", (w + 120, h + 120), 0)
            ImageDraw.Draw(s).rounded_rectangle([60, 70, w + 60, h + 70], radius, fill=150)
            _shadow_cache[key] = np.asarray(s.filter(ImageFilter.GaussianBlur(28)), np.float32)[..., None] / 255
        sh = _shadow_cache[key] * alpha
        blend(canvas, np.zeros((h + 120, w + 120, 3), np.uint8), sh, x - 60, y - 60)
    blend(canvas, im, m, x, y)

def blend(canvas, im, m, x, y):
    H0, W0 = canvas.shape[:2]; h, w = im.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W0, x + w), min(H0, y + h)
    if x1 <= x0 or y1 <= y0: return
    a = m[y0 - y:y1 - y, x0 - x:x1 - x]
    c = canvas[y0:y1, x0:x1].astype(np.float32)
    canvas[y0:y1, x0:x1] = (c * (1 - a) + im[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32) * a).astype(np.uint8)

def overlay_rgba(canvas, rgba, x, y, alpha=1.0):
    a = rgba[..., 3:4].astype(np.float32) / 255 * alpha
    blend(canvas, rgba[..., :3], a, int(x), int(y))

# ---- yazı rozetleri (PIL → RGBA numpy)
def chip(text, font, fg=INK, bg=LIME, pad=(26, 14), radius=999):
    l, t, r, b = font.getbbox(text)
    w, h = r - l + pad[0] * 2, (b - t) + pad[1] * 2
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([20, 26, w + 20, h + 26], min(radius, h // 2), fill=(0, 0, 0, 120))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, w + 20, h + 20], min(radius, h // 2), fill=bg + (255,))
    d.text((20 + pad[0] - l, 20 + pad[1] - t), text, font=font, fill=fg)
    return np.asarray(im)

def credit_card(model, spec, credits, sub=None):
    """Sağ alt kredi kartı: model adı, ayar satırı, büyük kredi rakamı."""
    w, h = 520, 250 if sub is None else 290
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([30, 40, w + 30, h + 40], 26, fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(16))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 30, w + 30, h + 30], 26, fill=(18, 18, 18, 238), outline=(255, 255, 255, 40), width=2)
    d.text((62, 58), "HIGGSFIELD", font=F("InterTight800", 22), fill=LIME + (255,))
    d.text((62, 92), model, font=F("InterTight800", 40), fill=(255, 255, 255, 255))
    d.text((62, 144), spec, font=F("InterTight500", 26), fill=(200, 200, 200, 255))
    y = 186
    if sub: d.text((62, y), sub, font=F("InterTight500", 24), fill=(160, 160, 160, 255)); y += 40
    num = F("Anton", 64); txt = f"{credits}"
    d.text((62, y - 4), txt, font=num, fill=LIME + (255,))
    nx = 62 + num.getbbox(txt)[2] + 14
    d.text((nx, y + 28), "kredi", font=F("InterTight600", 30), fill=LIME + (255,))
    return np.asarray(im)

def corner_label(text, color=GOLD):
    return chip(text, F("InterTight800", 30), fg=INK, bg=color, pad=(24, 12), radius=14)

# ---------------------------------------------------------------- parçalar
WIN = (80, 48, 1760, 798)   # site penceresi: 1896x860 içerik → 1760x798

def seg_window(name, src, t0, dur, crop=(0, 100, 1896, 960), label=None, label_color=GOLD, speed=1.0, push=0.0):
    """Site kaydı: tarayıcı çubuğu kırpılmış, koyu zemin üstünde yuvarlak pencere. push>0: yavaş yakınlaşma."""
    sw, sh = probe(src); fr = reader(src, t0, dur * speed, (sw, sh))
    wr = Writer(f"{OUT}/{name}.mp4"); lab = corner_label(label, label_color) if label else None
    n_out = int(dur * FPS); frames = list(fr) if speed != 1.0 else None
    x0, y0, x1, y1 = crop
    it = iter(fr) if frames is None else None
    for i in range(n_out):
        f = frames[min(len(frames) - 1, int(i * speed))] if frames is not None else next(it, None)
        if f is None: break
        z = 1 + push * (i / max(1, n_out - 1))
        cw, ch = (x1 - x0) / z, (y1 - y0) / z; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        sub = f[int(cy - ch / 2):int(cy + ch / 2), int(cx - cw / 2):int(cx + cw / 2)]
        c = BG.copy(); paste_box(c, sub, WIN)
        if lab is not None: overlay_rgba(c, lab, WIN[0] + 4, WIN[1] - 6, ease((i / FPS - .15) / .35))
        wr.write(c)
    wr.close(); print(name, "ok")

def seg_hf(name, t0, dur, media, ui_hold, model, spec, credits, sub=None, freeze_to=None):
    """Higgsfield'da açılmış görsel/video: önce gerçek arayüz, sonra medyaya yakınlaşma + kredi kartı."""
    src = f"{SRC}/higgs_site.mp4"; frames = list(reader(src, t0, dur, (1896, 960)))
    n_out = int((freeze_to or dur) * FPS)
    full = np.array([0, 100, 1896, 960], np.float32); mr = np.array(media, np.float32)
    card = credit_card(model, spec, credits, sub)
    wr = Writer(f"{OUT}/{name}.mp4"); zd = 1.0
    for i in range(n_out):
        t = i / FPS; f = frames[min(len(frames) - 1, i)]
        p = ease((t - ui_hold) / zd)
        r = full + (mr - full) * p                                   # kaynakta görünen dikdörtgen
        win = np.array(WIN, np.float32); dst = win + (np.array([0, 0, W, HH], np.float32) - win) * p
        x0, y0, x1, y1 = [int(v) for v in r]
        c = BG.copy(); paste_box(c, f[y0:y1, x0:x1], dst, radius=int(18 * (1 - p)), shadow=p < .99)
        if t < ui_hold + .2:                                          # arayüz anında: "Higgsfield içinden" rozeti
            ch = chip("Higgsfield içinden", F("InterTight800", 28))
            overlay_rgba(c, ch, WIN[0] + 4, WIN[1] - 8, ease(t / .3) * (1 - ease((t - ui_hold + .2) / .3)))
        a = ease((t - ui_hold - zd + .1) / .45)
        if a > 0: overlay_rgba(c, card, W - card.shape[1] - 30 + int(40 * (1 - a)), HH - card.shape[0] - 230, a)
        wr.write(c)
    wr.close(); print(name, "ok")

def seg_plan(name, dur=7.0):
    src = f"{SRC}/higgs_plan.mp4"
    fr = list(reader(src, 12.2, 3.0, (1910, 958)))
    n = int(dur * FPS); wr = Writer(f"{OUT}/{name}.mp4")
    art = (744, 360, 1166, 650)       # Artı kartı (kaynak koordinat)
    lab = chip("Artı · 49 $ / ay · 1.000 kredi", F("InterTight800", 36))
    for i in range(n):
        t = i / FPS; f = fr[min(len(fr) - 1, i)]
        p = ease((t - 1.2) / 1.4) * .55
        full = np.array([0, 100, 1910, 958], np.float32); tgt = np.array([380, 230, 1530, 745], np.float32)
        r = full + (tgt - full) * p; x0, y0, x1, y1 = [int(v) for v in r]
        c = BG.copy(); paste_box(c, f[y0:y1, x0:x1], WIN)
        # Artı kartının çevresine ışık çerçeve
        k = WIN[2] / (x1 - x0); bx0 = WIN[0] + (art[0] - x0) * k; by0 = WIN[1] + (art[1] - y0) * (WIN[3] / (y1 - y0))
        bx1 = WIN[0] + (art[2] - x0) * k; by1 = WIN[1] + (art[3] - y0) * (WIN[3] / (y1 - y0))
        a = ease((t - 2.4) / .4)
        if a > 0:
            ov = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            d.rounded_rectangle([bx0 - 8, by0 - 8, bx1 + 8, by1 + 8], 22, outline=LIME + (int(255 * a),), width=6)
            overlay_rgba(c, np.asarray(ov), 0, 0)
            overlay_rgba(c, lab, (W - lab.shape[1]) / 2, HH - 250, a)
        wr.write(c)
    wr.close(); print(name, "ok")

def seg_sum(name, dur=6.5):
    """2 + 20 + 1 + 25 = 48 kredi kartı, Higgsfield'dan 4 küçük kare ile."""
    thumbs = []
    for t, r in [(20, (10, 128, 1460, 938)), (34, (108, 112, 1362, 818)), (48, (10, 128, 1460, 938)), (84, (108, 112, 1362, 818))]:
        f = next(reader(f"{SRC}/higgs_site.mp4", t, .05, (1896, 960)))
        thumbs.append(f[r[1]:r[3], r[0]:r[2]])
    vals = ["2", "20", "1", "25"]; names = ["Nano Banana 2.1", "Kling 3.0", "Seedream 5.5", "Higgsfield Isekai"]
    n = int(dur * FPS); wr = Writer(f"{OUT}/{name}.mp4")
    tw, th = 400, 225; gap = 44; X0 = (W - (4 * tw + 3 * gap)) // 2; Y0 = 250
    for i in range(n):
        t = i / FPS; c = BG.copy()
        for k in range(4):
            a = ease((t - k * .35) / .4)
            if a <= 0: continue
            x = X0 + k * (tw + gap); y = Y0 + int(30 * (1 - a))
            paste_box(c, thumbs[k], (x, y, tw, th), radius=16, alpha=a)
            nm = chip(names[k], F("InterTight600", 24), fg=CREAM, bg=(30, 24, 20), pad=(16, 8), radius=10)
            overlay_rgba(c, nm, x + (tw - nm.shape[1]) / 2, y + th + 4, a)
            v = chip(f"{vals[k]} kredi", F("InterTight800", 34), pad=(22, 10))
            overlay_rgba(c, v, x + (tw - v.shape[1]) / 2, y + th + 62, a)
            if k < 3:
                pl = chip("+", F("Anton", 44), fg=CREAM, bg=(0, 0, 0), pad=(4, 0))
        a = ease((t - 1.9) / .5)
        if a > 0:
            tot = chip("= 48 kredi  ≈ 2,4 $", F("Anton", 92), pad=(46, 22))
            overlay_rgba(c, tot, (W - tot.shape[1]) / 2, 660 + int(30 * (1 - a)), a)
        wr.write(c)
    wr.close(); print(name, "ok")

def seg_total(name):
    """Tutanlar değil, hepsi: 44 video · ~70 görsel · ~1.080 kredi."""
    n = int(6.0 * FPS); wr = Writer(f"{OUT}/{name}.mp4")
    rows = [("44", "video"), ("~70", "görsel"), ("~1.080", "kredi")]
    for i in range(n):
        t = i / FPS; c = BG.copy()
        hd = chip("Bu site için toplam", F("InterTight800", 40), fg=CREAM, bg=(30, 24, 20), pad=(28, 14), radius=14)
        overlay_rgba(c, hd, (W - hd.shape[1]) / 2, 190, ease(t / .4))
        for k, (num, lab) in enumerate(rows):
            a = ease((t - .5 - k * .45) / .45)
            if a <= 0: continue
            im = Image.new("RGBA", (520, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            fn = F("Anton", 150); bw = fn.getbbox(num)[2]
            d.text(((520 - bw) / 2, 0), num, font=fn, fill=(LIME if k == 2 else CREAM) + (255,))
            lf = F("InterTight600", 44); lw = lf.getbbox(lab)[2]
            d.text(((520 - lw) / 2, 215), lab, font=lf, fill=(200, 190, 175, 255))
            overlay_rgba(c, np.asarray(im), 140 + k * 560, 330 + int(30 * (1 - a)), a)
        wr.write(c)
    wr.close(); print(name, "ok")

def seg_three(name, dur=9.0):
    """Kapanış: şu anki site / ilk site / yeni site yan yana."""
    srcs = [(f"{SRC}/eski_site.mp4", 0.0, (0, 0, 1894, 862), "Şu anki site", (200, 60, 60)),
            (f"{SRC}/higgs_site.mp4", 155.6, (0, 100, 1896, 960), "İlk site", GOLD),
            (f"{SRC}/higgs_site.mp4", 89.6, (0, 100, 1896, 960), "Yeni site", LIME)]
    its = [reader(s, t, dur, probe(s)) for s, t, _, _, _ in srcs]
    labs = [corner_label(l, col) for *_, l, col in srcs]
    wr = Writer(f"{OUT}/{name}.mp4"); bw = 590; bh = int(bw * 860 / 1896); gap = 25; X0 = (W - 3 * bw - 2 * gap) // 2; Y0 = 330
    last = [None] * 3
    for i in range(int(dur * FPS)):
        t = i / FPS; c = BG.copy()
        for k in range(3):
            f = next(its[k], None); last[k] = f if f is not None else last[k]
            x0, y0, x1, y1 = srcs[k][2]; a = ease((t - k * .25) / .4)
            paste_box(c, last[k][y0:y1, x0:x1], (X0 + k * (bw + gap), Y0, bw, bh), radius=14, alpha=a)
            overlay_rgba(c, labs[k], X0 + k * (bw + gap) + (bw - labs[k].shape[1]) / 2, Y0 - 78, a)
        q = chip("Siz hangisini seçerdiniz?", F("InterTight800", 52), fg=INK, bg=CREAM, pad=(36, 18), radius=18)
        overlay_rgba(c, q, (W - q.shape[1]) / 2, Y0 + bh + 60, ease((t - 1.2) / .5))
        wr.write(c)
    wr.close(); print(name, "ok")

def seg_before_after(name, a_src, a_t, b_src, b_t, a_dur=2.2, b_dur=3.3, a_crop=(0, 100, 1896, 960), b_crop=(0, 100, 1896, 960)):
    """Önce ilk site (etiketli), sonra yeni site; arada yatay silme geçişi."""
    A = list(reader(a_src, a_t, a_dur + .6, probe(a_src))); B = list(reader(b_src, b_t, b_dur, probe(b_src)))
    la, lb = corner_label("İlk site", GOLD), corner_label("Yeni site", LIME)
    wr = Writer(f"{OUT}/{name}.mp4"); na = int(a_dur * FPS); nt = int(.5 * FPS); nb = int(b_dur * FPS)
    for i in range(na + nb):
        c = BG.copy()
        fa = A[min(len(A) - 1, i)]; ax0, ay0, ax1, ay1 = a_crop
        fb = B[min(len(B) - 1, max(0, i - na + nt))]; bx0, by0, bx1, by1 = b_crop
        pa = fa[ay0:ay1, ax0:ax1]; pb = fb[by0:by1, bx0:bx1]
        if i < na - nt:
            paste_box(c, pa, WIN); overlay_rgba(c, la, WIN[0] + 4, WIN[1] - 6, ease(i / FPS / .3))
        elif i < na:
            p = ease((i - (na - nt)) / nt); paste_box(c, pa, WIN)
            # sağdan sola silme
            tmp = BG.copy(); paste_box(tmp, pb, WIN)
            cut = int(WIN[0] + WIN[2] * (1 - p)); c[:, cut:] = tmp[:, cut:]
            cv2.line(c, (cut, WIN[1]), (cut, WIN[1] + WIN[3]), LIME, 4)
        else:
            paste_box(c, pb, WIN); overlay_rgba(c, lb, WIN[0] + 4, WIN[1] - 6)
        wr.write(c)
    wr.close(); print(name, "ok")

def seg_phone(name, t0, dur, side=None):
    """Mobil kayıt: durum çubuğu ve Safari çubuğu kırpılmış, telefon çerçevesi içinde ortada.
    side: (src, t, crop, label) verilirse solda masaüstü, sağda telefon."""
    src = f"{SRC}/mobil.mp4"; cy0, cy1 = 130, 2250
    fr = reader(src, t0, dur, (1180, 2556)); wr = Writer(f"{OUT}/{name}.mp4")
    ph = 900; pw = int(ph * 1180 / (cy1 - cy0)); bez = 18
    px = (W - pw) // 2 if side is None else 1290; py = 70
    lab = corner_label("Telefonda", LIME)
    sf = reader(side[0], side[1], dur, probe(side[0])) if side else None; last = None
    for i in range(int(dur * FPS)):
        f = next(fr, None)
        if f is None: break
        t = i / FPS; c = BG.copy()
        if sf is not None:
            g = next(sf, None); last = g if g is not None else last
            x0, y0, x1, y1 = side[2]; bw = 1100; bh = int(bw * (y1 - y0) / (x1 - x0))
            paste_box(c, last[y0:y1, x0:x1], (90, py + (ph - bh) // 2, bw, bh), radius=16)
            overlay_rgba(c, corner_label(side[3], LIME), 94, py + (ph - bh) // 2 - 70)
        # telefon gövdesi
        body = np.full((ph + 2 * bez, pw + 2 * bez, 3), 12, np.uint8)
        paste_box(c, body, (px - bez, py - bez, pw + 2 * bez, ph + 2 * bez), radius=58)
        paste_box(c, f[cy0:cy1], (px, py, pw, ph), radius=42, shadow=False)
        overlay_rgba(c, lab, px + (pw - lab.shape[1]) / 2, py + ph + 24, ease(t / .4))
        wr.write(c)
    wr.close(); print(name, "ok")

def seg_models(name, dur=21.0, reveal=(3.5, 7.6, 10.4, 14.4, 16.4, 18.6)):
    """Hangi model ne için: Higgsfield'da kullandığımız modeller (geçmişten sayıldı)."""
    rows = [("Nano Banana 2 / 2.1", "Ürün görselleri", "~28 görsel"),
            ("GPT Image 2.6", "Arka plan, İstanbul manzarası", "~25 görsel"),
            ("Seedream 5.5", "Küçük düzeltmeler (Türkçe komut)", "6 görsel"),
            ("Kling 3.0", "Ürün videoları", "29 video"),
            ("Magi 2", "Ürün videoları (deneme)", "13 video"),
            ("Higgsfield Isekai", "Tek parça geçiş videosu", "1 video")]
    wr = Writer(f"{OUT}/{name}.mp4")
    hd = chip("Higgsfield'da hangi model, ne için?", F("InterTight800", 44), fg=INK, bg=LIME, pad=(30, 16), radius=16)
    for i in range(int(dur * FPS)):
        t = i / FPS; c = BG.copy()
        overlay_rgba(c, hd, (W - hd.shape[1]) / 2, 60, ease(t / .4))
        for k, (m, use, cnt) in enumerate(rows):
            a = ease((t - reveal[k]) / .4)
            if a <= 0: continue
            y = 190 + k * 112
            im = Image.new("RGBA", (1500, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle([0, 0, 1499, 95], 18, fill=(255, 255, 255, 18), outline=(255, 255, 255, 30), width=2)
            d.text((34, 22), m, font=F("InterTight800", 40), fill=(LIME if k in (0, 3) else CREAM) + (255,))
            d.text((620, 30), use, font=F("InterTight500", 32), fill=(215, 205, 190, 255))
            cf = F("InterTight600", 30); cw = cf.getbbox(cnt)[2]
            d.text((1466 - cw, 32), cnt, font=cf, fill=(170, 160, 150, 255))
            overlay_rgba(c, np.asarray(im), (W - 1500) / 2 + int(40 * (1 - a)), y, a)
        wr.write(c)
    wr.close(); print(name, "ok")

def seg_tips(name, reveal=(1.64, 6.73, 12.76), dur=19.0):
    rows = [("1", "Yeni ürün çıkaran markaya bak", "Yeni ürünün sayfası yoksa orada iş var"),
            ("2", "Teklif yazma, demo gönder", "Siteyi mailin içine koy"),
            ("3", "\"Komple değiştir\" derlerse bozulma", "Telefonu açtılarsa ilgileniyorlar")]
    wr = Writer(f"{OUT}/{name}.mp4")
    hd = chip("Sen nasıl yaparsın?", F("InterTight800", 46), fg=INK, bg=LIME, pad=(30, 16), radius=16)
    for i in range(int(dur * FPS)):
        t = i / FPS; c = BG.copy()
        overlay_rgba(c, hd, (W - hd.shape[1]) / 2, 90, ease(t / .4))
        for k, (n, a1, a2) in enumerate(rows):
            a = ease((t - reveal[k]) / .45)
            if a <= 0: continue
            im = Image.new("RGBA", (1400, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle([0, 0, 1399, 169], 22, fill=(255, 255, 255, 16), outline=(255, 255, 255, 34), width=2)
            d.text((44, 18), n, font=F("Anton", 110), fill=LIME + (255,))
            d.text((170, 30), a1, font=F("InterTight800", 50), fill=CREAM + (255,))
            d.text((170, 100), a2, font=F("InterTight500", 34), fill=(190, 180, 165, 255))
            overlay_rgba(c, np.asarray(im), (W - 1400) / 2 + int(50 * (1 - a)), 230 + k * 200, a)
        wr.write(c)
    wr.close(); print(name, "ok")

if __name__ == "__main__":
    hs, es = f"{SRC}/higgs_site.mp4", f"{SRC}/eski_site.mp4"
    IMG = (10, 128, 1460, 938); VID = (108, 112, 1362, 818)
    jobs = {
      # Higgsfield: açılan 4 içerik
      "hf1_nanobanana": lambda: seg_hf("hf1_nanobanana", 13.0, 12.0, IMG, 3.0, "Nano Banana 2.1", "Görsel · 2K · 2 referans", 2),
      "hf2_kling": lambda: seg_hf("hf2_kling", 30.0, 8.0, VID, 1.6, "Kling 3.0", "Video · Pro · 8 sn · 1080p · sesli", 20),
      "hf3_seedream": lambda: seg_hf("hf3_seedream", 45.6, 5.4, IMG, 2.4, "Seedream 5.5", "Görsel · 1K · Türkçe komut", 1),
      "hf4_isekai": lambda: seg_hf("hf4_isekai", 80.2, 7.2, VID, 2.2, "Higgsfield Isekai", "Video · 10 sn · 1080p · 4 referans", 25),
      "hf_sum": lambda: seg_sum("hf_sum"),
      "hf_total": lambda: seg_total("hf_total"),
      "hf_plan": lambda: seg_plan("hf_plan"),
      # yeni site
      "new_film": lambda: seg_window("new_film", hs, 89.6, 12.6),
      "new_flavor": lambda: seg_window("new_flavor", hs, 102.4, 8.8, label="Yeni site", label_color=LIME),
      "new_shop": lambda: seg_window("new_shop", hs, 111.2, 11.0, label="Yeni site", label_color=LIME),
      "new_allprod": lambda: seg_window("new_allprod", hs, 134.0, 12.0, label="Yeni site", label_color=LIME),
      "new_product": lambda: seg_window("new_product", hs, 146.4, 5.4, label="Yeni site", label_color=LIME, push=.08),
      # ilk site
      "first_domes": lambda: seg_window("first_domes", hs, 155.6, 10.0, label="İlk site"),
      "first_quiz": lambda: seg_window("first_quiz", hs, 165.0, 11.0, label="İlk site"),
      "first_detail": lambda: seg_window("first_detail", hs, 177.0, 14.0, label="İlk site"),
      # eski (şu anki) site; 0:14–0:24 arası iletişim bilgisi olduğu için alınmadı
      "old_hero": lambda: seg_window("old_hero", es, 0.0, 9.5, crop=(0, 0, 1894, 862), label="Şu anki site", label_color=(220, 70, 70)),
      "old_shop": lambda: seg_window("old_shop", es, 24.0, 8.5, crop=(0, 0, 1894, 862), label="Şu anki site", label_color=(220, 70, 70)),
      # önce → sonra
      "ba_dark_light": lambda: seg_before_after("ba_dark_light", hs, 155.6, hs, 89.6),
      "ba_five_one": lambda: seg_before_after("ba_five_one", hs, 173.0, hs, 98.0),
      "ba_shop": lambda: seg_before_after("ba_shop", hs, 177.0, hs, 116.0),
      "three": lambda: seg_three("three"),
      # mobil
      "phone_film": lambda: seg_phone("phone_film", 0.0, 11.5),
      "phone_flavor": lambda: seg_phone("phone_flavor", 30.0, 8.0),
      "phone_side": lambda: seg_phone("phone_side", 2.0, 8.0, side=(hs, 91.5, (0, 100, 1896, 960), "Masaüstü")),
      "phone_shop": lambda: seg_phone("phone_shop", 38.5, 10.5),
      "models": lambda: seg_models("models"),
      "tips": lambda: seg_tips("tips"),
    }
    want = sys.argv[1:] or list(jobs)
    for k in want: jobs[k]()
