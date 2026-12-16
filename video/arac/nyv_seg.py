# NYV ("Videolarımı nasıl yapıyorum") görsel parçaları — 1920x1080, 30 fps.
# Süreler need.json'dan (bv_kurgu.py plan), madde açılışları satır/kelime zamanlarından gelir (konuşmayla eş zamanlı).
# Kullanım: python3 nyv_seg.py <nyv kökü> <seg.py klasörü> [parça adları...]
import sys, os, json, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ROOT, SEGMOD = sys.argv[1], sys.argv[2]
sys.path.insert(0, SEGMOD)
import seg as S
OUT = f"{ROOT}/seg"; os.makedirs(OUT, exist_ok=True)
F, W, HH, FPS, ease = S.F, S.W, S.HH, S.FPS, S.ease
LIME, CREAM, INK = S.LIME, S.CREAM, S.INK
RED, GREEN, GREY = (255, 92, 80), (120, 230, 140), (150, 140, 130)
NEED = json.load(open(f"{ROOT}/need.json"))
TL = json.load(open(f"{ROOT}/final/timeline.json"))
LN = {l["name"]: l for l in json.load(open(f"{ROOT}/lines.json"))}
SRC, LOOKS = f"{ROOT}/src", f"{ROOT}/looks"
SP = os.path.dirname(ROOT)   # scratchpad
VID = "/home/user/analiz/video"
DJM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"  # IPA karakterleri için

def marks(seg):
    """Parçayı kullanan satırların parça içi başlangıç zamanları (sırayla) + satır adları."""
    out = [(p["off"], p["name"]) for p in TL["pieces"] if p.get("seg") == seg]
    return [o for o, _ in out], [n for _, n in out]
def wt(seg, k, word, nth=0):
    """seg'in k'ncı satırında 'word' ile başlayan kelimenin parça içi zamanı."""
    m, names = marks(seg); hits = [t for w, t in LN[names[k]]["words"] if w.lower().startswith(word.lower())]
    return m[k] + hits[min(nth, len(hits) - 1)]
def dur(seg): return NEED[seg] + .5

# ---------------------------------------------------------------- yardımcılar
_c = {}
def txt(s, size=48, color=CREAM, font="InterTight800"):
    k = ("t", s, size, color, font)
    if k not in _c:
        f = ImageFont.truetype(font, size) if font.startswith("/") else F(font, size); l, t, r, b = f.getbbox(s)
        im = Image.new("RGBA", (r - l + 8, b - t + 12), (0, 0, 0, 0)); ImageDraw.Draw(im).text((4 - l, 6 - t), s, font=f, fill=color + (255,))
        _c[k] = np.asarray(im)
    return _c[k]
def card(w, h, fill=(26, 20, 15, 240), outline=(255, 255, 255, 34), r=26, ow=2):
    k = ("c", w, h, fill, outline, r, ow)
    if k not in _c:
        im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([40, 54, w + 40, h + 54], r, fill=(0, 0, 0, 150))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(18)))
        ImageDraw.Draw(im).rounded_rectangle([40, 40, w + 40, h + 40], r, fill=fill, outline=outline, width=ow)
        _c[k] = np.asarray(im)
    return _c[k]
def put(c, rgba, x, y, a=1.0, center=False, dy=0):
    if a <= 0: return
    if center: x -= rgba.shape[1] / 2; y -= rgba.shape[0] / 2
    S.overlay_rgba(c, rgba, x, y + dy, min(1, a))
def putc(c, w, h, x, y, a=1.0, **k):  # kart (x,y = kartın sol üstü)
    put(c, card(w, h, **k), x - 40, y - 40, a)
def ap(t, t0, d=.35): return ease((t - t0) / d)
def chip(s, size=34, fg=INK, bg=LIME):
    k = ("chip", s, size, fg, bg)
    if k not in _c: _c[k] = S.chip(s, F("InterTight800", size), fg=fg, bg=bg, pad=(24, 12))
    return _c[k]
def img(path, w=None, h=None):
    k = ("i", path, w, h)
    if k not in _c:
        im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
        if w and h:  # kırparak doldur
            ih, iw = im.shape[:2]; s = max(w / iw, h / ih); im = cv2.resize(im, (int(iw * s + .5), int(ih * s + .5)), interpolation=cv2.INTER_AREA)
            ih, iw = im.shape[:2]; im = im[(ih - h) // 2:(ih - h) // 2 + h, (iw - w) // 2:(iw - w) // 2 + w]
        _c[k] = im
    return _c[k]
def box(c, im, x, y, w, h, a=1.0, r=22, z=1.0, shadow=True):
    if a <= 0: return
    if z != 1.0:
        ih, iw = im.shape[:2]; ch, cw = int(ih / z), int(iw / z); im = im[(ih - ch) // 2:(ih - ch) // 2 + ch, (iw - cw) // 2:(iw - cw) // 2 + cw]
    S.paste_box(c, im, (x, y, w, h), radius=r, shadow=shadow, alpha=min(1, a))
def ring(c, x, y, w, h, color=LIME, a=1.0, r=24, wd=6):
    if a <= 0: return
    im = Image.new("RGBA", (w + 2 * wd, h + 2 * wd), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([wd // 2, wd // 2, w + wd * 1.5, h + wd * 1.5], r + wd, outline=color + (255,), width=wd)
    put(c, np.asarray(im), x - wd, y - wd, a)
def title(c, s, t, y=84, sub=None):
    put(c, chip(s, 40), W / 2, y, ap(t, 0, .3), center=True, dy=int(-12 * (1 - ap(t, 0, .3))))
def wave_img(wav, w, h, color, t_mark=None):
    a, sr = __import__("soundfile").read(wav)
    if a.ndim > 1: a = a.mean(1)
    n = w // 6; env = np.array([np.abs(x).max() if len(x) else 0 for x in np.array_split(a, n)]); env = env / (env.max() + 1e-9)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, e in enumerate(env):
        bh = max(4, e * h * .9); x = i * 6; d.rounded_rectangle([x, h / 2 - bh / 2, x + 3, h / 2 + bh / 2], 2, fill=color + (255,))
    return np.asarray(im), len(a) / sr
def check(ok=True, size=40):
    return txt("✓" if ok else "✗", size, GREEN if ok else RED, "InterTight800") if False else chip("✓" if ok else "✗", size, fg=INK, bg=GREEN if ok else RED)

class Seg:
    def __init__(self, name): self.name = name; self.d = dur(name); self.wr = S.Writer(f"{OUT}/{name}.mp4")
    def run(self, fn):
        for i in range(int(self.d * FPS)):
            c = S.BG.copy(); fn(c, i / FPS); self.wr.write(c)
        self.wr.close(); print(self.name, "ok", round(self.d, 1))

AV = f"{LOOKS}/6305.jpg"
YT = {k: f"{SRC}/yt_{k}.jpg" for k in ["JlufINPiNqo", "92IchGutKNw", "-N14zmewq2A", "VAe_ILYuC1U", "M2ES7PwDsVM"]}

# ================================================================ 0 · açılış
def s_prev_mix():
    m, _ = marks("prev_mix"); thumbs = list(YT.values())
    def fn(c, t):
        if t < m[1] - .2:   # 0: avatar fotoğrafı + tarama çizgisi
            z = 1.0 + .04 * t / 3; box(c, img(AV, 1280, 720), 320, 150, 1280, 720, ap(t, 0, .25), z=z)
            sy = 150 + int(720 * ((t * .55) % 1)); cv2.rectangle(c, (320, sy), (1600, sy + 4), LIME, -1)
            put(c, chip("AI AVATAR · tek fotoğraf", 32), 360, 110, ap(t, .4))
            return
        u = t - m[1]
        # duvar: 5 kapak, en çok izlenen öne çıkar
        pos = [(130, 90), (720, 50), (1310, 90), (330, 440), (1010, 440)]
        for k, (th, (x, y)) in enumerate(zip(thumbs, pos)):
            a = ap(u, .08 * k, .3); hi = (k == 0 and u < m[2] - m[1]) or (k == 4 and u >= m[2] - m[1])
            dim = 1.0 if hi or u < .9 else .45
            im = (img(th, 480, 270) * dim).astype(np.uint8)
            box(c, im, x, y + int(30 * (1 - a)), 480, 270, a)
            if hi and u > .9: ring(c, x, y, 480, 270, LIME if k == 0 else RED, ap(u, .9, .25))
        if m[1] + .9 < t < m[2]:
            put(c, chip("3.409 izlenme", 38), 130 + 240, 90 + 300, ap(u, 1.0), center=True)
            put(c, txt("11 video · hepsi avatarla", 44), W / 2, 820, ap(u, 1.2), center=True)
        if t >= m[2]:
            v = t - m[2]
            put(c, chip("138 izlenme · neden?", 38, fg=(255, 255, 255), bg=RED), 1010 + 240, 440 + 300, ap(v, .3), center=True)
            if len(m) > 3 and t >= m[3]:
                for k, s in enumerate(["YÜZ", "SES", "KURGU", "KREDİ", "DERS"]):
                    put(c, chip(s, 34), 330 + k * 300, 820, ap(t, m[3] + .12 * k), center=True)
    Seg("prev_mix").run(fn)

def s_split():
    wv, _ = wave_img(f"{ROOT}/lines/l0_02.wav", 700, 300, LIME)
    def fn(c, t):
        box(c, img(AV, 760, 560), 120, 200, 760, 560, ap(t, 0))
        put(c, chip("1 FOTOĞRAF", 36), 500, 820, ap(t, .2), center=True)
        putc(c, 800, 560, 1000, 200, ap(t, .5))
        k = min(1, max(0, (t - .6) / 2.4)); vis = wv.copy(); vis[:, int(700 * k):, 3] = (vis[:, int(700 * k):, 3] * .25).astype(np.uint8)
        put(c, vis, 1050, 330, ap(t, .5)); put(c, txt("kopya ses", 40, CREAM), 1400, 270, ap(t, .7), center=True)
        put(c, chip("BENİM SESİM (KLON)", 36), 1400, 820, ap(t, .7), center=True)
    Seg("split").run(fn)

def s_comments():
    rows = [("Sesini ve avatarını nasıl hazırlıyorsun? Nasıl konuşturuyorsun?", 0.0),
            ("Standart HeyGen üyeliğiyle ayda kaç video çıkıyor?", 1.3)]
    def fn(c, t):
        title(c, "YORUMLARDAN", t)
        for k, (s, t0) in enumerate(rows):
            a = ap(t, .25 + t0); y = 260 + k * 300
            putc(c, 1400, 230, 260, y + int(40 * (1 - a)), a)
            cv2.circle(c, (340, y + 70 + int(40 * (1 - a))), 36, (90, 80, 70), -1) if a > .5 else None
            put(c, txt("@izleyici", 30, GREY, "InterTight600"), 400, y + 45, a)
            put(c, txt(s, 40, CREAM, "InterTight600"), 400, y + 110, a)
    Seg("comments").run(fn)

# ================================================================ 1 · yüz
def s_looks():
    m, _ = marks("looks")
    def fn(c, t):
        if t < m[1] - .1:   # fotoğraf yükleme
            putc(c, 1100, 640, 410, 230, ap(t, 0))
            put(c, txt("Photo Avatar · fotoğraf yükle", 40), W / 2, 300, ap(t, .1), center=True)
            a = ap(t, .5, .6); y = int(-300 + 690 * a)
            box(c, img(AV, 640, 360), 640, max(380, y), 640, 360, a)
            if t > 1.4:
                p = min(1, (t - 1.4) / 1.6); cv2.rectangle(c, (640, 790), (640 + int(640 * p), 800), LIME, -1)
                if p >= 1: put(c, chip("hazır ✓", 34), W / 2, 850, ap(t, 3.0), center=True)
            return
        u = t - m[1]
        box(c, img(f"{LOOKS}/6305.jpg", 960, 540), 120, 260, 960, 540, ap(u, 0))
        put(c, chip("YATAY · uzun video", 34), 600, 860, ap(u, .2), center=True)
        box(c, img(f"{LOOKS}/dikey.jpg", 340, 604), 1380, 230, 340, 604, ap(u, 1.2))
        put(c, chip("DİKEY · Shorts", 34), 1550, 890, ap(u, 1.4), center=True)
    Seg("looks").run(fn)

def s_two_ways():
    m, _ = marks("two_ways")
    def fn(c, t):
        sel = t >= m[1]
        for k, (h, s, im) in enumerate([("1 · Kendini videoya çek", "Digital Twin", f"{LOOKS}/beyaz.jpg"), ("2 · Tek fotoğraf", "Photo Avatar", AV)]):
            x = 160 + k * 840; a = ap(t, .2 + .5 * k); dim = .4 if (sel and k == 0) else 1.0
            putc(c, 760, 620, x, 220, a)
            box(c, (img(im, 680, 383) * dim).astype(np.uint8), x + 40, 260, 680, 383, a)
            put(c, txt(h, 44), x + 40, 680, a * (0.5 if dim < 1 else 1)); put(c, txt(s, 32, GREY, "InterTight600"), x + 40, 745, a)
            if sel and k == 1: ring(c, x, 220, 760, 620, LIME, ap(t, m[1])); put(c, chip("BENİM SEÇİMİM", 34), x + 380, 880, ap(t, m[1] + .1), center=True)
            if sel and k == 0: put(c, chip("kamera ✗  ışık ✗", 34, fg=(255, 255, 255), bg=RED), x + 380, 880, ap(t, m[1] + .5), center=True)
        if t < m[1]: put(c, txt("HeyGen'de iki yol", 48), W / 2, 130, ap(t, 0), center=True)
    Seg("two_ways").run(fn)

def s_photo_tips():
    m, _ = marks("photo_tips")
    items = [("Yüz kameraya dönük", wt("photo_tips", 0, "Yüz")), ("Işık önden", wt("photo_tips", 0, "ışık")),
             ("Arka plan sade", wt("photo_tips", 0, "arka")), ("Ağız kapalı", wt("photo_tips", 1, "Ağız")), ("Yüz rahat", wt("photo_tips", 1, "yüz"))]
    def fn(c, t):
        box(c, img(AV, 900, 900), 140, 100, 900, 880, ap(t, 0), z=1.0 + .03 * t / 6)
        for k, (s, t0) in enumerate(items):
            a = ap(t, t0 - .1); y = 200 + k * 140
            putc(c, 700, 100, 1120, y + int(20 * (1 - a)), a)
            put(c, chip("✓", 34, bg=GREEN), 1140, y + 14, a); put(c, txt(s, 44), 1240, y + 22, a)
    Seg("photo_tips").run(fn)

def s_crop_fail():
    def fn(c, t):
        # yanlış: yatay fotoğraf dikey kadrajda kenara kaymış, yüz kesik
        a = ap(t, 0); src = img(AV, 1600, 900); ph = src[0:900, 840:840 + 506]
        box(c, ph, 420, 120, 405, 720, a); ring(c, 420, 120, 405, 720, RED, ap(t, .4))
        put(c, chip("YATAY AVATAR → DİKEY ✗", 32, fg=(255, 255, 255), bg=RED), 622, 900, ap(t, .4), center=True)
        box(c, img(f"{LOOKS}/dikey.jpg", 405, 720), 1100, 120, 405, 720, ap(t, 1.0)); ring(c, 1100, 120, 405, 720, GREEN, ap(t, 1.3))
        put(c, chip("DİKEY AVATAR ✓", 32, bg=GREEN), 1302, 900, ap(t, 1.3), center=True)
    Seg("crop_fail").run(fn)

def s_glow_fix():
    m, _ = marks("glow_fix")
    a_im = img(f"{SP}/thumb2/src.jpg", 1280, 720)[0:720, 0:640]; b_im = img(f"{VID}/turkish-coffee-lady-kapak.jpg", 1280, 720)[0:720, 0:640]
    def fn(c, t):
        p = ease((t - m[1] - .1) / .8) if t >= m[1] else 0
        x0, y0, w, h = 640, 120, 640, 720; cut = int(w * p)
        im = a_im.copy(); im[:, :cut] = b_im[:, :cut]
        box(c, im, x0, y0, w, h, ap(t, 0))
        if 0 < p < 1: cv2.rectangle(c, (x0 + cut - 3, y0), (x0 + cut + 3, y0 + h), LIME, -1)
        put(c, chip("ÖNCE · parlak, plastik", 34, fg=(255, 255, 255), bg=RED), 360, 480, ap(t, .3) * (1 - p * .6), center=True)
        put(c, chip("SONRA · gün ışığı", 34, bg=GREEN), 1560, 480, ap(t, m[1] + .5) if t >= m[1] else 0, center=True)
    Seg("glow_fix").run(fn)

def s_outfits():
    L = [(f"{LOOKS}/beyaz.jpg", "beyaz ceket"), (f"{LOOKS}/b1c7.jpg", "siyah · gözlüklü"), (AV, "siyah tişört")]
    def fn(c, t):
        for k, (p, s) in enumerate(L):
            x = 110 + k * 590; a = ap(t, .15 * k)
            box(c, img(p, 520, 520), x, 230, 520, 520, a); put(c, txt(s, 38), x + 260, 800, a, center=True)
        ring(c, 110 + 2 * 590, 230, 520, 520, LIME, ap(t, 1.0)); put(c, chip("BU VİDEO", 34), 110 + 2 * 590 + 260, 190, ap(t, 1.0), center=True)
        put(c, txt("Aynı avatar grubu · farklı kıyafet", 46), W / 2, 930, ap(t, .5), center=True)
    Seg("outfits").run(fn)

def s_pip_make():
    src = img(AV, 1280, 720)
    def fn(c, t):
        p = ease((t - .6) / 1.6)
        # tam kare → daire maske → küçülüp köşeye yaklaş
        size = int(720 - 340 * p); cx = int(W / 2 - 420 * p); cy = int(500 + 120 * p)
        sq = cv2.resize(src[:, 280:1000], (size, size), interpolation=cv2.INTER_AREA)
        yy, xx = np.mgrid[0:size, 0:size]; rr = np.sqrt((xx - size / 2) ** 2 + (yy - size / 2) ** 2)
        rad = size / 2 * (1.42 - .42 * p); mk = np.clip(rad - rr, 0, 1).astype(np.float32)[..., None]
        S.blend(c, sq, mk * ap(t, 0), cx - size // 2, cy - size // 2)
        if p > .95:
            r = ((rr > size / 2 - 7) & (rr < size / 2)).astype(np.float32)[..., None]
            S.blend(c, np.full((size, size, 3), LIME, np.uint8), r, cx - size // 2, cy - size // 2)
        putc(c, 760, 300, 1060, 330, ap(t, 1.6))
        for k, s in enumerate(["avatar.mp4  →  daire maske", "kenar: lime halka", "konum: sol alt köşe"]):
            put(c, txt(s, 38, CREAM, "JBMono"), 1100, 370 + k * 80, ap(t, 1.8 + .3 * k))
        put(c, chip("bunu Claude yapıyor", 34), 1440, 280, ap(t, 1.7), center=True)
    Seg("pip_make").run(fn)

# ================================================================ 2 · ses
def s_voice():
    m, _ = marks("voice")
    rec, rd = wave_img(f"{ROOT}/lines/l2_00.wav", 1100, 260, LIME)
    def fn(c, t):
        k = max(i for i in range(len(m)) if t >= m[i] - .05) if t >= m[0] else 0; u = t - m[k]
        if k == 0:
            putc(c, 1300, 520, 310, 260, ap(t, 0))
            cv2.circle(c, (400, 340), 14, RED if int(t * 2) % 2 == 0 else (120, 40, 40), -1)
            put(c, txt(f"KAYIT  0{int(t // 60)}:{int(t % 60):02d}", 38, CREAM, "JBMono"), 430, 318, 1)
            p = min(1, u / (m[1] - m[0])); vis = rec.copy(); vis[:, int(1100 * p):, 3] //= 5
            put(c, vis, 410, 430, ap(t, .1))
            put(c, chip("okur gibi değil · anlatır gibi", 34), W / 2, 860, ap(t, wt("voice", 0, "Okur")), center=True)
        elif k == 1:
            putc(c, 1100, 420, 410, 300, ap(u, 0))
            put(c, txt("Instant Voice Clone", 48), 470, 350, ap(u, 0)); put(c, txt("kaydı yükle → birkaç dakika", 36, GREY, "InterTight600"), 470, 420, ap(u, .1))
            p = min(1, max(0, (u - .6) / 2.2)); cv2.rectangle(c, (470, 540), (1450, 560), (70, 60, 50), -1); cv2.rectangle(c, (470, 540), (470 + int(980 * p), 560), LIME, -1)
            if p >= 1: put(c, chip("ses hazır ✓", 34, bg=GREEN), 960, 640, ap(u, 2.9), center=True)
        elif k == 2:
            for j, (s, w_) in enumerate([("Sessiz oda", "Sessiz"), ("Telefon mikrofonu yeter", "Telefon"), ("Normal ton", "Önemli")]):
                a = ap(t, wt("voice", 2, w_) - .1); putc(c, 1100, 140, 410, 240 + j * 200 + int(20 * (1 - a)), a)
                put(c, txt(s, 50), 470, 280 + j * 200, a)
        elif k == 3:
            putc(c, 1200, 360, 360, 320, ap(u, 0)); put(c, txt("Duygu (expressiveness)", 46), 410, 360, 1)
            t1, t2 = wt("voice", 3, "Biraz") - m[3], wt("voice", 3, "Fazla") - m[3]
            v = .3 + .5 * ease((u - t1) / .6) + .2 * ease((u - t2) / .6); x = 410 + int(1100 * v)
            cv2.rectangle(c, (410, 520), (1510, 532), (70, 60, 50), -1); cv2.rectangle(c, (410, 520), (x, 532), RED if u > t2 + .3 else LIME, -1)
            cv2.circle(c, (x, 526), 22, CREAM, -1)
            if u > t2 + .3: put(c, chip("fazla: abartıyor", 32, fg=(255, 255, 255), bg=RED), x, 620, ap(u, t2 + .3), center=True)
            elif u > t1 + .3: put(c, chip("biraz: canlı", 32), x, 620, ap(u, t1 + .3), center=True)
        else:
            putc(c, 1300, 260, 310, 380, ap(u, 0))
            put(c, txt("Türkçe cümle + ", 56), 360, 470, 1); put(c, chip("İngilizce kelime", 50, fg=(255, 255, 255), bg=RED), 860, 452, ap(u, 1.0))
    Seg("voice").run(fn)

def s_wave_bad():
    m, _ = marks("wave_bad")
    wv, wd = wave_img(f"{ROOT}/tts/old_hf.wav", 1200, 300, (200, 190, 180))
    def fn(c, t):
        putc(c, 1340, 560, 290, 220, ap(t, 0))
        put(c, chip("ÖNCEKİ VİDEODAN · gerçek kayıt", 32, fg=INK, bg=(232, 180, 90)), 330, 180, ap(t, 0))
        if len(m) > 1 and t >= m[1]:
            p = min(1, (t - m[1]) / wd); vis = wv.copy(); vis[:, :int(1200 * p), :3] = np.array(RED, np.uint8)
            put(c, vis, 360, 330, 1); cv2.rectangle(c, (360 + int(1200 * p), 320), (364 + int(1200 * p), 640), CREAM, -1)
            put(c, txt('Whisper duydu:  "X-File şöyle bir yer"', 44, CREAM, "InterTight600"), W / 2, 700, ap(t, m[1] + .6), center=True)
        else:
            put(c, wv, 360, 330, ap(t, .1)); put(c, txt("▶  dinleyin", 50), W / 2, 700, ap(t, .2), center=True)
    Seg("wave_bad").run(fn)

def s_errors():
    m, _ = marks("errors")
    rows = [("Higgsfield", '"X-File"', "Higgsfield"), ("Claude", '"klot"', "Claude"), ("GPT Image", '"e-mail"', "GPT")]
    def fn(c, t):
        title(c, "SES KLONU NE OKUDU?", t)
        for k, (a_, b_, w_) in enumerate(rows):
            a = ap(t, wt("errors", 0, w_) - .1); y = 250 + k * 170
            putc(c, 1300, 130, 310, y, a)
            put(c, txt(a_, 54), 360, y + 34, a); put(c, txt("→", 54, GREY), 900, y + 34, a); put(c, txt(b_, 54, RED), 1000, y + 34, a)
        if len(m) > 1 and t >= m[1]:
            u = t - m[1]; s = 1 + .5 * math.exp(-u * 8)
            st = chip("YAYINA ÇIKTI", 60, fg=(255, 255, 255), bg=RED); st = cv2.resize(st, (int(st.shape[1] * s), int(st.shape[0] * s)))
            put(c, st, W / 2, 880, ap(u, 0, .15), center=True)
    Seg("errors").run(fn)

def s_dict():
    m, _ = marks("dict")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import nyv_script as N
    rows = [f'"{k}": "/{v}/"' for k, v in N.SAY.items()]
    def fn(c, t):
        putc(c, 1240, 820, 340, 130, ap(t, 0))
        put(c, txt("okunus_sozlugu.json", 30, GREY, "JBMono"), 390, 160, ap(t, 0))
        n = int(len(rows) * min(1, max(0, (t - .4) / max(.5, m[1] - .6))))
        for k, s in enumerate(rows[:n]): put(c, txt(s, 38, LIME if k == n - 1 and t < m[1] else CREAM, DJM), 400, 230 + k * 72, 1)
        if len(m) > 1 and t >= m[1]: put(c, chip(f"{len(rows)} kelime · yeni araç → ekle", 34), 1480, 130, ap(t, m[1]), center=True)
        if len(m) > 2 and t >= m[2]:
            putc(c, 1000, 160, 460, 850, ap(t, m[2]), fill=(40, 34, 20, 250), outline=LIME + (255,))
            put(c, txt("3.400  →  üç bin dört yüz", 54), W / 2, 930, ap(t, m[2] + .1), center=True)
    Seg("dict").run(fn)

def s_wave_good():
    wv, wd = wave_img(f"{ROOT}/lines/l2_12.wav", 1400, 260, GREEN)
    pts = [("Higgsfield ✓", wt("wave_good", 0, "Higgs")), ("Claude ✓", wt("wave_good", 0, "Claude")), ("Kling ✓", wt("wave_good", 0, "Kling"))]
    def fn(c, t):
        put(c, chip("ŞİMDİ · sözlükle", 34, bg=GREEN), W / 2, 150, ap(t, 0), center=True)
        p = min(1, t / wd); vis = wv.copy(); vis[:, int(1400 * p):, 3] //= 4; put(c, vis, 260, 330, ap(t, 0))
        for s, t0 in pts:
            x = 260 + int(1400 * t0 / wd); put(c, chip(s, 36, bg=GREEN), x + 60, 700, ap(t, t0), center=True)
    Seg("wave_good").run(fn)

def s_speed():
    def fn(c, t):
        title(c, "HIZ", t)
        for k, (s, sp, col) in enumerate([("normal", 1.0, GREY), ("+%10", 1.1, LIME)]):
            y = 380 + k * 250; a = ap(t, .2 + .3 * k)
            putc(c, 1400, 150, 260, y, a); put(c, txt(s, 46, col), 300, y + 45, a)
            p = ((t * sp * .25) % 1); cv2.rectangle(c, (560, y + 70), (1620, y + 80), (70, 60, 50), -1)
            cv2.rectangle(c, (560, y + 70), (560 + int(1060 * p), y + 80), col, -1)
        put(c, txt("yavaş yapay ses = izleyici uyur", 44, CREAM, "InterTight600"), W / 2, 920, ap(t, 1.0), center=True)
    Seg("speed").run(fn)

def s_sections():
    m, _ = marks("sections")
    def fn(c, t):
        bad = len(m) > 1 and t >= wt("sections", 1, "yanlış")
        fix = len(m) > 1 and t >= wt("sections", 1, "yeniden") + .3
        for k in range(7):
            a = ap(t, .1 * k); x = 160 + k * 230; col = (70, 60, 50)
            if k == 3 and bad: col = GREEN if fix else RED
            elif bad: col = (50, 44, 38)
            putc(c, 200, 300, x, 360 + int(30 * (1 - a)), a, fill=col + (250,))
            put(c, txt(f"{k + 1}", 80, CREAM, "Anton"), x + 100, 510, a, center=True)
        put(c, txt("bölüm bölüm seslendirme", 46), W / 2, 230, ap(t, 0), center=True)
        if bad: put(c, chip("sadece bu bölüm yeniden" if fix else "yanlış kelime", 34, fg=INK if fix else (255, 255, 255), bg=GREEN if fix else RED), 160 + 3 * 230 + 100, 760, 1, center=True)
        if fix: put(c, txt("diğerlerine dokunulmuyor", 40, GREY, "InterTight600"), W / 2, 880, ap(t, wt("sections", 1, "Bütün")), center=True)
    Seg("sections").run(fn)

def s_lipsync():
    wv, _ = wave_img(f"{ROOT}/lines/l2_16.wav", 560, 200, LIME)
    def fn(c, t):
        putc(c, 600, 300, 100, 390, ap(t, 0)); put(c, wv, 120, 440, ap(t, 0)); put(c, chip("SES", 34), 400, 350, ap(t, 0), center=True)
        put(c, txt("→", 120, LIME, "Anton"), 840, 470, ap(t, .6))
        box(c, img(AV, 760, 600), 1040, 240, 760, 600, ap(t, 1.0), z=1.25)
        put(c, chip("HeyGen · dudak senkronu", 34), 1420, 200, ap(t, 1.1), center=True)
        put(c, chip("birkaç dakikada video", 34, bg=GREEN), 1420, 890, ap(t, wt("lipsync", 0, "Birkaç")), center=True)
    Seg("lipsync").run(fn)

def s_gaps():
    a, sr = __import__("soundfile").read(f"{ROOT}/tts/sec_2.wav"); a = a[int(48 * sr):int(60 * sr)]
    if a.ndim > 1: a = a.mean(1)
    n = 300; env = np.array([np.abs(x).max() for x in np.array_split(a, n)]); env /= env.max(); quiet = env < .04
    def fn(c, t):
        putc(c, 1700, 520, 110, 250, ap(t, 0)); put(c, txt("cümle araları", 40, GREY, "InterTight600"), 160, 280, ap(t, 0))
        p = ease((t - 2.2) / 1.2); x = 160.0
        for k in range(n):
            q = quiet[k]; w_ = 5.2 * (1 - .85 * p) if q else 5.2
            h = max(4, env[k] * 300); col = RED if (q and t > 1.0) else LIME
            cv2.rectangle(c, (int(x), int(530 - h / 2)), (int(x + max(1, w_ - 2)), int(530 + h / 2)), col, -1); x += w_
        if t > 1.0: put(c, chip("boşluklar", 34, fg=(255, 255, 255), bg=RED), 400, 820, ap(t, 1.0), center=True)
        if p > .9: put(c, chip("kesildi → akıcı", 34, bg=GREEN), 1200, 820, ap(t, 3.4), center=True)
    Seg("gaps").run(fn)

# ================================================================ 3 · Claude
def s_script():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import nyv_script as N
    rows = [(l[1], l[3] or "tam ekran avatar") for l in N.SECTIONS[3][:7]]
    m, _ = marks("script")
    def fn(c, t):
        putc(c, 1700, 860, 110, 120, ap(t, 0))
        put(c, txt("CÜMLE", 30, GREY), 160, 150, 1); put(c, txt("EKRANDA", 30, LIME if (len(m) > 1 and t >= m[1]) else GREY), 1440, 150, 1)
        for k, (s, v) in enumerate(rows):
            a = ap(t, .3 + .45 * k); y = 220 + k * 108
            s2 = s if len(s) < 62 else s[:60] + "…"
            put(c, txt(s2, 34, CREAM, "InterTight600"), 160, y, a); put(c, txt(v, 34, LIME, "JBMono"), 1440, y, a)
        if len(m) > 1 and t >= m[1]: ring(c, 1410, 130, 480, 840, LIME, ap(t, m[1]))
    Seg("script").run(fn)

def s_terminal():
    cmds = [("> bu video için senaryo yaz, 5-6 dakika", CREAM), ("● Write  video/arac/nyv_script.py", LIME),
            ("● Bash   python3 nyv_split.py  → 82 satır", LIME), ("● Write  video/arac/bv_kurgu.py", LIME),
            ("● Bash   python3 bv_kurgu.py ayar.json plan", LIME), ("  ham 308.5 sn → 4.94 dk", GREY)]
    def fn(c, t):
        putc(c, 1640, 820, 140, 130, ap(t, 0), fill=(12, 12, 12, 250))
        for k, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]): cv2.circle(c, (190 + k * 40, 175), 11, col, -1)
        put(c, txt("claude — terminal", 28, GREY, "JBMono"), 330, 160, 1)
        for k, (s, col) in enumerate(cmds):
            t0 = .3 + k * .75; n = int(len(s) * min(1, max(0, (t - t0) / .5)))
            if n: put(c, txt(s[:n], 36, col, "JBMono"), 190, 250 + k * 95, 1)
        put(c, chip("Claude Code", 34), 1600, 130, ap(t, .2), center=True)
    Seg("terminal").run(fn)

def s_prompt():
    m, _ = marks("prompt")
    lines_ = ["Bu konuyla 5-6 dakikalık bir YouTube videosu yaz.", "İlk cümlede sonucu söyle.",
              "Her bölümü bir merak cümlesiyle bitir.", "Liste okuma, kısa ve doğal konuş.",
              "Her cümlenin yanına ekranda ne görüneceğini yaz."]
    hit = [0, wt("prompt", 1, "İlk"), wt("prompt", 1, "Her"), wt("prompt", 1, "Liste"), wt("prompt", 2, "Bir")]
    def fn(c, t):
        putc(c, 1560, 720, 180, 200, ap(t, 0))
        put(c, txt("SENARYO PROMPTU", 32, GREY), 230, 230, 1)
        for k, s in enumerate(lines_):
            t0 = .3 + .55 * k; n = int(len(s) * min(1, max(0, (t - t0) / .5)))
            on = t >= hit[k] and k > 0
            put(c, txt(s[:n], 46, LIME if on else CREAM, "InterTight600"), 230, 310 + k * 120, 1)
            if on: put(c, chip("✓", 30, bg=GREEN), 1640, 300 + k * 120, ap(t, hit[k]))
        put(c, txt("durdur · ekran görüntüsü al", 34, GREY, "InterTight600"), W / 2, 990, ap(t, 1.0), center=True)
    Seg("prompt").run(fn)

def s_rec():
    src = f"{SP}/tclv3/seg/r_shop.mp4"; d = dur("rec"); fr = list(S.reader(src, .5, d, S.probe(src)))
    def fn(c, t):
        f = fr[min(len(fr) - 1, int(t * FPS))]; c[:] = f
        put(c, chip("● REC · Claude kaydediyor", 32, fg=(255, 255, 255), bg=RED if int(t * 2) % 2 == 0 else (150, 50, 45)), 1430, 60, 1)
    Seg("rec").run(fn)

def s_timeline():
    m, _ = marks("timeline")
    pcs = TL["pieces"]; T = TL["total"]; X0, X1 = 330, 1800
    def xs(v): return int(X0 + (X1 - X0) * v / T)
    def fn(c, t):
        putc(c, 1780, 640, 70, 230, ap(t, 0))
        for k, s in enumerate(["EKRAN", "AVATAR", "SES", "YAZI"]): put(c, txt(s, 32, GREY), 110, 290 + k * 140, 1)
        p = min(1, t / 1.6)
        for q in pcs:
            if q["st"] / T > p: break
            if q["kind"] == "S": cv2.rectangle(c, (xs(q["st"]) + 1, 290), (xs(q["end"]) - 1, 350), (90, 80, 160) if q["new"] else (70, 64, 130), -1)
            nm = q["name"]; md = next(i["mode"] for i in TL["items"] if i["name"] == nm)
            if md != "N":
                hl = len(m) > 1 and t >= m[1]
                cv2.rectangle(c, (xs(q["st"]) + 1, 430), (xs(q["end"]) - 1, 490), LIME if hl else (150, 170, 60), -1)
        for i in TL["items"]:
            if i["t"] / T > p: break
            cv2.rectangle(c, (xs(i["t"]), 580), (xs(i["t"] + i["d"]), 620), (200, 150, 90), -1)
            cv2.rectangle(c, (xs(i["t"]), 720), (xs(i["t"] + i["d"]), 760), (120, 110, 100), -1)
        if len(m) > 1 and t >= m[1]:
            av = sum(i["d"] for i in TL["items"] if i["mode"] != "N"); pc = round(100 * av / T)
            put(c, chip(f"avatar sadece sürenin %{pc}'i", 36), W / 2, 930, ap(t, m[1] + .3), center=True)
        if len(m) > 2 and t >= m[2]: put(c, chip("geri kalan: sadece ses = kredi yok", 36, bg=GREEN), W / 2, 1010, ap(t, m[2]), center=True)
    Seg("timeline").run(fn)

def s_engines():
    pro = wt("engines", 0, "Pro"); trb = wt("engines", 0, "ben")
    def fn(c, t):
        for k, (h, l1, l2) in enumerate([("Avatar 6 Turbo", "hızlı", "daha az kredi"), ("Avatar 6 Pro", "daha kaliteli", "daha çok kredi")]):
            x = 200 + k * 800; a = ap(t, .2) if k == 0 else ap(t, pro - .1)
            putc(c, 720, 480, x, 260, a); put(c, txt(h, 56), x + 50, 320, a)
            put(c, txt(l1, 44, CREAM, "InterTight600"), x + 50, 450, a); put(c, txt(l2, 44, GREEN if k == 0 else RED, "InterTight600"), x + 50, 530, a)
        if t >= trb: ring(c, 200, 260, 720, 480, LIME, ap(t, trb)); put(c, chip("BU VİDEO", 34), 560, 790, ap(t, trb), center=True)
        put(c, txt("köşedeki küçük dairede fark görünmüyor", 40, GREY, "InterTight600"), W / 2, 900, ap(t, wt("engines", 0, "Köşedeki")), center=True)
    Seg("engines").run(fn)

def s_lufs():
    def fn(c, t):
        putc(c, 900, 600, 510, 200, ap(t, 0)); cx, cy, R = 960, 640, 330
        for k in range(0, 31):
            ang = math.radians(200 - k * 220 / 30); r0 = R - (30 if k % 5 == 0 else 15)
            cv2.line(c, (int(cx + r0 * math.cos(ang)), int(cy - r0 * math.sin(ang))), (int(cx + R * math.cos(ang)), int(cy - R * math.sin(ang))), CREAM, 3)
        v = -30 + 16 * ease((t - .5) / 1.5) + .4 * math.sin(t * 7) * (t > 2)
        ang = math.radians(200 - (v + 30) / 30 * 220); cv2.line(c, (cx, cy), (int(cx + (R - 40) * math.cos(ang)), int(cy - (R - 40) * math.sin(ang))), LIME, 8)
        put(c, txt(f"{v:.0f} LUFS", 70, LIME, "Anton"), cx, 760, 1, center=True)
        put(c, chip("YouTube hedefi: -14", 34), cx, 900, ap(t, 2.0), center=True)
    Seg("lufs").run(fn)

def s_whisper():
    rows = [("l2_12", "Higgsfield'da ürettim", True), ("l3_13", "Kapak için Higgsfield'da…", True), ("old", '"X-File şöyle bir yer"', False)]
    def fn(c, t):
        title(c, "WHISPER · videoyu dinliyor", t)
        for k, (n, s, ok) in enumerate(rows):
            a = ap(t, .3 + .6 * k); y = 300 + k * 180
            putc(c, 1400, 130, 260, y, a); put(c, txt(s, 46, CREAM, "InterTight600"), 300, y + 38, a)
            put(c, chip("doğru" if ok else "YAKALANDI", 32, fg=INK if ok else (255, 255, 255), bg=GREEN if ok else RED), 1500, y + 30, a)
    Seg("whisper").run(fn)

def s_hf_grid():
    m, _ = marks("hf_grid"); bgs = [f"{SP}/thumb4/bg{k}.png" for k in range(4)]
    def fn(c, t):
        if len(m) < 2 or t < m[1] + 1.0:
            sel = len(m) > 1 and t >= m[1]
            for k, b in enumerate(bgs):
                x = 180 + (k % 2) * 800; y = 130 + (k // 2) * 450; a = ap(t, .15 * k)
                box(c, (img(b, 760, 425) * (1.0 if (not sel or k == 1) else .4)).astype(np.uint8), x, y, 760, 425, a)
            put(c, chip("Higgsfield · 4 arka plan", 34), W / 2, 100, ap(t, .2), center=True)
            if sel: ring(c, 980, 130, 760, 425, LIME, ap(t, m[1]))
        else:
            u = t - m[1] - 1.0; box(c, img(f"{VID}/turkish-coffee-lady-kapak-3.jpg", 1440, 810), 240, 130, 1440, 810, ap(u, 0, .25), z=1 + .03 * u)
            put(c, chip("yüz: gerçek fotoğraf", 32), 520, 980, ap(u, .3), center=True); put(c, chip("ekranda: gerçek site", 32), 1400, 980, ap(u, .5), center=True)
    Seg("hf_grid").run(fn)

def s_arm_fix():
    k3 = img(f"{VID}/turkish-coffee-lady-kapak-3.jpg")
    def fn(c, t):
        z = 1 + 1.1 * ease((t - .2) / .8); h, w = k3.shape[:2]; ch, cw = int(h / z), int(w / z)
        cy, cx = int(h * .78), int(w * .26); y0 = max(0, min(h - ch, cy - ch // 2)); x0 = max(0, min(w - cw, cx - cw // 2))
        box(c, k3[y0:y0 + ch, x0:x0 + cw], 240, 120, 1440, 810, 1)
        put(c, chip("ilk deneme: kol düz kesik → düzeltildi ✓", 34, bg=GREEN), W / 2, 990, ap(t, .9), center=True)
    Seg("arm_fix").run(fn)

# ================================================================ 4 · kredi
def s_credits():
    m, names = marks("credits")
    def big(c, s, sub, a, col=LIME):
        put(c, txt(s, 190, col, "Anton"), W / 2, 430, a, center=True); put(c, txt(sub, 48), W / 2, 640, a, center=True)
    def fn(c, t):
        k = max([i for i in range(len(m)) if t >= m[i] - .05] or [0]); u = t - m[k]; a = ap(u, 0, .25)
        put(c, chip("HeyGen · Creator planı", 34), W / 2, 110, 1, center=True)
        if k == 0: big(c, str(int(600 * ease(u / 1.0))), "kredi / ay", a)
        elif k == 1: big(c, "49", "9 dakikalık video", a)
        elif k == 2: big(c, "114", "denemelerle birlikte", a, RED)
        elif k == 3:
            big(c, "5–6", "uzun video / ay", a); put(c, txt("600 ÷ 114 ≈ 5,3", 44, GREY, "InterTight600"), W / 2, 760, ap(u, .5), center=True)
        elif k == 4: big(c, "?", "bu video kaç kredi? → sonda", a)
        elif k == 5:
            big(c, "30 GÜN", "her ay yenileniyor", a); put(c, txt("kalan kredi devretmiyor", 44, GREY, "InterTight600"), W / 2, 760, ap(u, .6), center=True)
        else:
            putc(c, 1100, 420, 410, 300, a)
            for j, s in enumerate(["1 · metni yaz", "2 · Claude'a son kez okut", "3 · sonra sese ver"]):
                put(c, txt(s, 52, LIME if j == 1 else CREAM), 470, 350 + j * 120, ap(u, .2 + .5 * j))
    Seg("credits").run(fn)

# ================================================================ 5 · izlenme verisi
# Grafik noktaları: YouTube Studio'da kullanıcının paylaştığı TCL videosu (9:11) verileri; ara noktalar yaklaşık.
TCL = [(0, 100), (10, 74), (28, 58.8), (39, 52.9), (60, 50), (99, 46), (110, 52), (121, 50), (160, 46), (190, 42), (220, 39.2), (245, 33), (270, 27.4),
       (330, 25), (400, 23), (479, 22), (485, 26), (500, 22), (551, 18)]
FIRST = [(0, 100), (15, 70), (30, 60), (101, 52), (165, 42), (171, 50), (225, 48), (265, 40), (270, 46), (300, 38), (336, 30)]
def chart(c, pts, T, x0, y0, w, h, p=1.0, col=LIME, avg=None):
    cv2.rectangle(c, (x0, y0), (x0 + w, y0 + h), (40, 32, 24), -1)
    for v in (25, 50, 75):
        yy = int(y0 + h * (1 - v / 100)); cv2.line(c, (x0, yy), (x0 + w, yy), (60, 50, 40), 1)
    xs = np.linspace(0, T, 400); ys = np.interp(xs, [a for a, _ in pts], [b for _, b in pts])
    P = np.array([[x0 + w * x / T, y0 + h * (1 - y / 100)] for x, y in zip(xs, ys)], np.int32)[: max(2, int(400 * p))]
    cv2.polylines(c, [P], False, col, 6, cv2.LINE_AA)
    if avg is not None and p >= 1:
        yy = int(y0 + h * (1 - avg / 100)); cv2.line(c, (x0, yy), (x0 + w, yy), (232, 180, 90), 3)
    return lambda tt, v: (int(x0 + w * tt / T), int(y0 + h * (1 - v / 100)))
def s_retention():
    m, _ = marks("retention")
    def fn(c, t):
        put(c, chip("Son video · 9:11 · izleyici tutma", 34), W / 2, 110, 1, center=True)
        p = min(1, max(0, (t - .2) / 1.4)); xy = chart(c, TCL, 551, 160, 220, 1600, 620, p, avg=34.31 if len(m) > 4 and t >= m[4] else None)
        def lab(s, tt, v, t0, col=LIME, fg=INK):
            if t >= t0: x, y = xy(tt, v); cv2.circle(c, (x, y), 14, col, -1); put(c, chip(s, 32, fg=fg, bg=col), x, y - 70, ap(t, t0), center=True)
        if len(m) > 1: lab("neredeyse kimse izlemedi", 300, 24, m[1] + .3, RED, (255, 255, 255))
        if len(m) > 2: lab("0:28 · %58,8 kaldı", 28, 58.8, wt("retention", 2, "İlk"))
        if len(m) > 3: lab("3. dakika", 180, 43, m[3] + .2, RED, (255, 255, 255))
        if len(m) > 4 and t >= m[4]: put(c, chip("ortalama %34 · üçte bir", 34, bg=(232, 180, 90)), 1450, 600, ap(t, m[4] + .3), center=True)
        put(c, txt("YouTube Studio verisi · ara noktalar yaklaşık", 26, GREY, "InterTight600"), W / 2, 900, 1, center=True)
    Seg("retention").run(fn)

def s_catalog():
    m, _ = marks("catalog"); src = f"{SP}/tclv3/final/tcl3_final.mp4"; d = dur("catalog")
    fr = list(S.reader(src, 221.0, d, S.probe(src)))
    def fn(c, t):
        f = fr[min(len(fr) - 1, int(t * FPS))]; f = (f.astype(np.float32) * .85).astype(np.uint8)
        box(c, f, 240, 110, 1440, 810, 1)
        put(c, chip("son videom · 3:40–4:30 · katalog turu", 34, fg=(255, 255, 255), bg=RED), W / 2, 70, 1, center=True)
        if len(m) > 1 and t >= m[1]:
            u = t - m[1]; put(c, chip(f"aynı ekran: {min(20, int(4 + u * 3))} sn", 36, bg=(232, 180, 90)), 520, 990, ap(u, 0), center=True)
            put(c, chip("müzik: yok", 36, fg=(255, 255, 255), bg=(80, 70, 60)), 1400, 990, ap(u, .5), center=True)
    Seg("catalog").run(fn)

def s_retention_up():
    m, _ = marks("retention_up")
    def fn(c, t):
        k = max([i for i in range(len(m)) if t >= m[i] - .05] or [0])
        if k <= 1:
            put(c, chip("Son video · nerede kaldılar?", 34), W / 2, 110, 1, center=True)
            xy = chart(c, TCL, 551, 160, 220, 1600, 620, 1.0)
            x0, _ = xy(99, 0); x1, _ = xy(121, 0); ov = c.copy(); cv2.rectangle(ov, (x0, 220), (x1, 840), GREEN, -1); c[:] = cv2.addWeighted(ov, .25, c, .75, 0)
            put(c, chip("1:39–2:01 · +%70", 34, bg=GREEN), (x0 + x1) / 2, 200, ap(t, .4), center=True)
            if k == 1: put(c, chip('müşteri: "beğenmedim"', 40, fg=(255, 255, 255), bg=RED), (x0 + x1) / 2 + 200, 420, ap(t, m[1] + .2), center=True)
        elif k == 2:
            for j, (s, ok) in enumerate([("kusursuz demo", False), ("gerçek süreç · hata · dönüş", True)]):
                a = ap(t, m[2] + .1 + (wt("retention_up", 2, "Gerçek") - m[2]) * j); putc(c, 1200, 180, 360, 300 + j * 260, a)
                put(c, txt(s, 60, CREAM if ok else GREY), 420, 350 + j * 260, a); put(c, chip("✓" if ok else "✗", 40, bg=GREEN if ok else RED), 1460, 345 + j * 260, a)
        else:
            u = t - m[3]
            for j, (s, mins, pct, col) in enumerate([("en çok izlenen · 5:36", 5.6, 39.7, GREEN), ("son video · 9:11", 9.2, 34.3, RED)]):
                y = 330 + j * 260; a = ap(u, .2 + .6 * j); wd = int(1200 * min(1, mins / 9.2) * ease((u - .2 - .6 * j) / .8))
                put(c, txt(s, 46), 260, y - 70, a); cv2.rectangle(c, (260, y), (260 + max(1, wd), y + 80), col, -1)
                put(c, txt(f"ort. %{pct:.1f}".replace(".", ","), 44), 1500, y + 14, a)
            put(c, chip("bu video: 6 dakikayı geçmiyor", 36), W / 2, 900, ap(t, wt("retention_up", 3, "Bu")), center=True)
    Seg("retention_up").run(fn)

def s_first_ret():
    t1, t2 = wt("first_ret", 0, "itiraf"), wt("first_ret", 0, "siteyi")
    def fn(c, t):
        put(c, chip("İlk video · 5:36 · izleyici tutma", 34), W / 2, 110, 1, center=True)
        xy = chart(c, FIRST, 336, 160, 220, 1600, 620, min(1, t / 1.2), col=GREEN)
        if t >= t1:
            x0, _ = xy(171, 0); x1, _ = xy(225, 0); ov = c.copy(); cv2.rectangle(ov, (x0, 220), (x1, 840), LIME, -1); c[:] = cv2.addWeighted(ov, .22, c, .78, 0)
            put(c, chip("itiraf", 36), (x0 + x1) / 2, 200, ap(t, t1), center=True)
        if t >= t2: x, y = xy(265, 46); cv2.circle(c, (x, y), 14, LIME, -1); put(c, chip('"15.000 TL\'ye sattım"', 36), x, y - 80, ap(t, t2), center=True)
        put(c, txt("YouTube Studio verisi · ara noktalar yaklaşık", 26, GREY, "InterTight600"), W / 2, 900, 1, center=True)
    Seg("first_ret").run(fn)

def s_rules():
    rs = [("Ekran en geç 8 saniyede değişir", "Ekran"), ("Tam ekran avatar ≤ 4 saniye", "Tam"), ("Abone isteği sadece sonda", "Abone")]
    def fn(c, t):
        for k, (s, w_) in enumerate(rs):
            t0 = wt("rules", 0, w_) - .1; a = ap(t, t0); y = 250 + k * 220
            putc(c, 1400, 170, 260, y + int(30 * (1 - a)), a)
            put(c, txt(str(k + 1), 110, LIME, "Anton"), 310, y + 18, a); put(c, txt(s, 58), 450, y + 50, a)
    Seg("rules").run(fn)

def s_this_fast():
    segs = [s for s in ["prev_mix", "looks", "glow_fix", "voice", "errors", "dict", "timeline", "hf_grid", "credits", "retention", "catalog", "rules"] if os.path.exists(f"{OUT}/{s}.mp4")]
    stills = []
    for s in segs:
        f = next(S.reader(f"{OUT}/{s}.mp4", 1.5, .1, (W, HH)), None)
        if f is not None: stills.append(f)
    n_new = sum(1 for p in TL["pieces"] if p["new"])
    def fn(c, t):
        for k, f in enumerate(stills):
            x = 60 + (k % 4) * 455; y = 120 + (k // 4) * 270; a = ap(t, .08 * k, .2)
            box(c, f, x, y, 430, 242, a, r=14, shadow=False)
        q = int(min(1, t / 2.0) * n_new)
        putc(c, 760, 150, 580, 900, 1, fill=(20, 16, 12, 245), outline=LIME + (255,))
        put(c, txt(f"bu videoda {q} sahne değişimi", 54), W / 2, 975, 1, center=True)
    Seg("this_fast").run(fn)

# ================================================================ 6 · kapanış
def s_three():
    m, _ = marks("three")
    st = [("Sade fotoğraf", "ışık önden, arka plan sade"), ("Anlatır gibi ses", "sessiz oda, birkaç dakika"), ("Sonuç ilk cümlede", "senaryoyu Claude'a yazdır")]
    def fn(c, t):
        put(c, txt("Kendi kanalın için sıra", 52), W / 2, 150, ap(t, 0), center=True)
        for k, (h, s) in enumerate(st):
            t0 = wt("three", k, "Bir" if k == 0 else ("İki" if k == 1 else "Üç")) - .1; a = ap(t, t0); x = 130 + k * 570
            putc(c, 520, 520, x, 280 + int(30 * (1 - a)), a, outline=(LIME + (255,)) if t >= t0 else (255, 255, 255, 34))
            put(c, txt(str(k + 1), 160, LIME, "Anton"), x + 50, 300, a); put(c, txt(h, 50), x + 50, 560, a)
            put(c, txt(s, 32, GREY, "InterTight600"), x + 50, 640, a)
    Seg("three").run(fn)

def s_end():
    m, _ = marks("end")
    def fn(c, t):
        put(c, txt("Linkler açıklamada ↓", 64), W / 2, 200, ap(t, 0), center=True)
        for k, s in enumerate(["HeyGen", "Higgsfield", "Claude"]): put(c, chip(s, 44), 560 + k * 400, 340, ap(t, .2 + .2 * k), center=True)
        if len(m) > 1 and t >= m[1]:
            u = t - m[1]; putc(c, 1200, 300, 360, 470, ap(u, 0))
            put(c, txt("SIRADAKİ VİDEO", 34, GREY), 420, 510, ap(u, 0)); put(c, txt("Bu sistemle bir firmaya site satıyorum", 54), 420, 580, ap(u, .1))
            sub = wt("end", 1, "Abone")
            if t >= sub:
                s = 1 + .25 * math.exp(-(t - sub) * 7); b = chip("ABONE OL", 48, fg=(255, 255, 255), bg=(230, 33, 23)); b = cv2.resize(b, (int(b.shape[1] * s), int(b.shape[0] * s)))
                put(c, b, W / 2, 900, ap(t, sub, .15), center=True)
    Seg("end").run(fn)

def s_credits_final():
    n = int(open(f"{ROOT}/kredi.txt").read().strip()) if os.path.exists(f"{ROOT}/kredi.txt") else 0
    def fn(c, t):
        put(c, chip("BU VİDEO · HeyGen kredisi", 36), W / 2, 150, 1, center=True)
        v = int(n * ease((t - .3) / 1.2)); put(c, txt(str(v), 260, LIME, "Anton"), W / 2, 470, 1, center=True)
        put(c, txt("ses + avatar + denemeler dahil", 44), W / 2, 700, ap(t, 1.4), center=True)
    Seg("credits_final").run(fn)

ALL = {k[2:]: v for k, v in globals().items() if k.startswith("s_") and callable(v)}
if __name__ == "__main__":
    names = sys.argv[3:] or [k for k in ALL if k not in ("this_fast", "credits_final")]
    for n in names:
        if n == "credits_final" and n not in NEED: NEED[n] = 4.0
        ALL[n]()
