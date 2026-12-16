# "Videolarımı nasıl yapıyorum" v4 — "Sen de yap" bölümünün görsel parçaları.
# Kaynaklar (hepsi kullanıcının gerçek ekranı): rec2 avatar oluşturma + özel bağdaştırıcı, rec3 Look Studio,
# rec4 Claude'la canlı demo, 11.png eklentiler listesi, demo.mp4 Claude'un ürettiği test videosu.
# Gizlilik: hesap adı (Welcome / "Sırada ne var"), avatar adı alanı, başka işlerin proje adları (kenar çubuğu,
# "Beklemede ..." satırı) bulanık ya da kadraj dışı. Dosya gezgini aralığı (rec2 0:27-0:34) hiç kullanılmaz.
# Kullanım: python3 nyv4_seg.py <nyv4 kökü> <seg.py klasörü> <v2 ekran kaydı.mp4> [parça adları...]
import sys, os, json, re
import numpy as np
import nyv3_seg as V3
from nyv3_seg import V2, B, S, cv2, W, HH, FPS, ease, LIME, CREAM, INK, RED, GREEN, GREY, txt, put, putc, ap, chip, img, box, ring, Seg, NEED, TL, LN, ROOT, MONO, doc, wt, mk
import nyv4_script as scr

HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(ROOT)
REC = {"rec2": f"{SP}/drive2/rec2.mp4", "rec3": f"{SP}/drive3/rec3.mp4", "rec4": f"{SP}/drive4/rec4.mp4"}
SHOT11 = os.path.join(os.path.dirname(SP), "images", "11.png")
DEMO = f"{SP}/demo5/demo.mp4"
_blur = V2._blur

# ---------------------------------------------------------------- gizlilik
def privacy(rv, f, t):
    if rv in ("rec2", "rec3"):
        f = V2.privacy(f, 0.0)                    # "Welcome, <ad>" şablonu (aynı HeyGen düzeni)
        if rv == "rec2" and 34.5 <= t <= 44.5:    # "Name your avatar" alanı: gerçek ad yazılıyor
            _blur(f, 772, 842, 622, 1282)
    else:
        f = np.array(f)
        if t >= 190: _blur(f, 262, 304, 1250, 1580)     # tarayıcı panelinde video sahibinin adı
        if t < 25: _blur(f, 412, 482, 1262, 1450)     # "Sırada ne var, <ad>?"
        if t < 16: _blur(f, 716, 754, 816, 1256)      # "Beklemede <başka bir işin adı>"
    return f

# ---------------------------------------------------------------- kayıt çekimleri
def r169(cx, cy, w, top=98, bot=966, rw=1918):
    h = min(bot - top, w * 9 / 16); x0 = min(max(0, cx - w / 2), rw - w); y0 = min(max(top, cy - h / 2), bot - h)
    return (x0, y0, w, h)
FULL = r169(959, 532, 1543)
CHAT = (540, 40, 980, 985)                       # rec4: sohbet sütunu (kenar çubuğu ve sağ panel dışarıda)
AREA_FULL = (0, 0, W, HH); AREA_TALL = (0, 8, W, 912)
SH = {
    "l6_02": (FULL, r169(959, 520, 1300), AREA_FULL),
    "l6_03": (r169(959, 540, 1400), r169(959, 560, 1200), AREA_FULL),
    "l6_04": (r169(959, 540, 1400), r169(959, 560, 1150), AREA_FULL),
    "l6_05": (r169(959, 520, 1250), r169(959, 520, 1050), AREA_FULL),
    "l6_06": (r169(959, 520, 1400), r169(959, 540, 1150), AREA_FULL),
    "l6_07": (FULL, r169(1330, 450, 950), AREA_FULL),
    "l6_08": (FULL, r169(959, 532, 1350), AREA_FULL),
    "l6_09": (FULL, r169(960, 500, 1150), AREA_FULL),
    "l6_10": (r169(960, 470, 980), r169(1010, 490, 740), AREA_FULL),
    "l6_12": ((690, 250, 1100, 619), (760, 250, 1000, 562), AREA_FULL),
    "l6_14": (CHAT, CHAT, AREA_TALL),
    "l6_15": ((540, 340, 980, 680), (540, 380, 980, 645), AREA_TALL),
    "l6_16": (CHAT, CHAT, AREA_TALL),
    "l6_17": ((540, 190, 980, 640), (540, 190, 980, 640), AREA_TALL),
}
LINES = {l["name"]: l for l in scr.lines()}
SHOTS = {l["seg"]: l for l in LINES.values() if "rv" in l}

def shot(seg):
    l = SHOTS[seg]; rv, rng = l["rv"], l["rec"]; r0, r1, area = SH[l["name"]]
    path = REC[rv]; RW_, RH_ = S.probe(path)
    d = NEED[seg]; total = int((d + .5) * FPS); L = sum(b - a for a, b in rng)
    def src_t(i):  # çıktı karesi → kayıt zamanı (aralıklar uç uca, satır süresine sığdırılır)
        u = min(1, (i / FPS) / d) * L
        for a, b in rng:
            if u <= b - a: return a + u
            u -= b - a
        return rng[-1][1]
    wr = S.Writer(f"{B.OUT}/{seg}.mp4"); gen, gk, cur, ct = None, -1, None, None
    ax, ay, aw, ah = area
    for i in range(total):
        ts = src_t(i); k = next(j for j, (a, b) in enumerate(rng) if ts <= b + 1e-6)
        if k != gk:
            if gen: gen.close()
            gen = S.reader(path, rng[k][0], rng[k][1] - rng[k][0] + .3, (RW_, RH_)); gk = k; ct = rng[k][0] - 1 / 30; cur = None
        while cur is None or ct + 1 / 30 <= ts + 1e-6:
            fr = next(gen, None)
            if fr is None: break
            ct += 1 / 30; cur = privacy(rv, fr, ct)
        u = ease(min(1, (i / FPS) / max(.5, d)))
        x0, y0, w, h = [p + (q - p) * u for p, q in zip(r0, r1)]
        crop = cur[int(y0):int(y0 + h), int(x0):int(x0 + w)]
        c = S.BG.copy(); s = min(aw / w, ah / h); ow, oh = int(w * s), int(h * s)
        ox, oy = ax + (aw - ow) // 2, ay + (ah - oh) // 2
        c[oy:oy + oh, ox:ox + ow] = cv2.resize(crop, (ow, oh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        if l.get("step"): put(c, chip(l["step"], 30), 36, 30)                                  # v5: adım etiketi
        if l.get("hint"): put(c, chip(l["hint"], 30, fg=INK, bg=CREAM), 36, 96, ap(i / FPS, .25))   # v5: tıklanan yer
        wr.write(c)
    if gen: gen.close()
    wr.close(); print(seg, "ok", round(d, 1), rv, rng, f"x{L / d:.1f}")

def still(path, x0, y0, x1, y1, w, h, t=None, rv=None):
    if t is None: f = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
    else:
        g = S.reader(path, t, .1, S.probe(path)); f = np.array(next(g)); g.close()
        if rv: f = privacy(rv, f, t)
    return cv2.resize(np.ascontiguousarray(f[y0:y1, x0:x1]), (w, h), interpolation=cv2.INTER_AREA)

# ---------------------------------------------------------------- grafikler
def s_need4():
    def fn(c, t):
        put(c, chip("Sen de yap · gereken her şey", 36), 1180, 130, ap(t, .1), center=True)
        tc = wt("need4", 0, "HeyGen", default=3.4) - .15; tl = wt("need4", 0, "Claude", default=4.2) - .15
        for k, (nm, sub, t0) in enumerate([("HeyGen", "avatar · ses · video", tc), ("Claude", "metin · ayar · kurgu", tl)]):
            a = ap(t, .3 + .3 * k); x = 560 + 640 * k
            putc(c, 560, 380, x, 280, a)
            ring(c, x - 46, 234, 572, 392, LIME, ap(t, t0), r=26, wd=6)
            put(c, txt(nm, 110, LIME if k else CREAM, "Anton"), x + 240, 420, a, center=True)
            put(c, txt(sub, 36, GREY, "InterTight600"), x + 240, 560, a, center=True)
        put(c, txt("+", 120, LIME, "Anton"), 1162, 430, ap(t, .6), center=True)
        put(c, txt("2 hesap", 64, CREAM), 1180, 800, ap(t, wt("need4", 0, "iki", default=2.6) - .1), center=True)
    Seg("need4").run(fn)

def s_plans4():
    hg = still(V2.REC, 290, 130, 1630, 900, 900, 517, t=75.0, rv="rec2")          # HeyGen "Pick your plan" (v2 kaydı)
    cl = still(REC["rec2"], 60, 200, 940, 960, 760, 657, t=123.0)                   # claude.com/pricing: Ücretsiz + Pro
    t2 = wt("plans4", 0, "Claude", default=3.0) - .2
    def fn(c, t):
        a = ap(t, .1); box(c, hg, 60, 190, 900, 517, a, r=14)
        put(c, chip("HeyGen Creator · 29$ / ay · 600 kredi", 34), 510, 770, ap(t, .4), center=True)
        a2 = ap(t, t2); box(c, cl, 1080, 110, 760, 657, a2, r=14)
        put(c, chip("Claude Pro · aylık 20$ (yıllık 17$)", 34, fg=INK, bg=CREAM), 1460, 820, ap(t, t2 + .3), center=True)
        ring(c, 1509, 328, 287, 85, LIME, ap(t, t2 + .6), r=10, wd=4)
    Seg("plans4").run(fn)

def s_conn4():
    im = still(SHOT11, 330, 64, 1600, 1000, 1270, 936)
    im = cv2.resize(im, (1100, 811), interpolation=cv2.INTER_AREA)
    def fn(c, t):
        a = ap(t, 0); box(c, im, 410, 40, 1100, 811, a, r=14)
        ring(c, 644, 353, 849, 66, LIME, ap(t, .5), r=10, wd=5)
        put(c, chip("Ayarlar › Eklentiler · HEYGEN · mcp.heygen.com", 32), W / 2, 890, ap(t, .3), center=True)
    Seg("conn4").run(fn)

PROMPT = ["HeyGen bağlantısını kullanarak benim için kısa bir test videosu yapacağız.",
          "1. Önce metni yaz. Konu: \"Kamerasız video nasıl yapılır?\" Türkçe, samimi bir dille,",
          "   20 saniyeyi geçmesin (yaklaşık 45 kelime). İlk cümle merak uyandırsın. Metni bana göster.",
          "2. HeyGen'deki \"BerkAI\" avatarımı siyah tişörtlü görünümüyle ve kendi ses klonumla kullan.",
          "   Avatar sakin dursun, gözleri kamerada olsun, el hareketi yapmasın. Video yatay (16:9), 1080p.",
          "3. Göndermeden önce bunun kaç kredi tutacağını söyle ve onayımı bekle.",
          "4. Video bitince bana linkini ver."]
def s_prompt4():
    hl = [(1, "Konuyu", 1), (2, "süreyi", 1), (3, "avatarı", 2), (5, "krediyi", 1)]
    def fn(c, t):
        put(c, chip("tek mesaj · gerçek metin (şablonu açıklamada)", 32), W / 2, 90, ap(t, .1), center=True)
        putc(c, 1700, 120 + 70 * len(PROMPT), 150, 180, 1, fill=(18, 15, 12, 250))
        for k, s in enumerate(PROMPT):
            put(c, txt(s, 31, CREAM, "InterTight600"), 190, 220 + 70 * k, ap(t, .15 + .06 * k))
        for row, word, nr in hl:
            tw = wt("prompt4", 0, word, default=1 + row) - .1
            ring(c, 172, 200 + 70 * row, 1660, 70 * nr - 6, LIME, ap(t, tw), r=10, wd=4)
    Seg("prompt4").run(fn)

def s_demo():
    d = NEED["demo"]; n = int((d + .5) * FPS)
    gen = S.reader(DEMO, 0, d + .6, (1920, 1080)); wr = S.Writer(f"{B.OUT}/demo.mp4"); fr = None
    lab = chip("Claude'un HeyGen'de ürettiği video · 16,7 sn · 11 kredi", 32)
    for i in range(n):
        f2 = next(gen, None); fr = f2 if f2 is not None else fr
        c = S.BG.copy(); v = cv2.resize(np.ascontiguousarray(fr), (1440, 810), interpolation=cv2.INTER_AREA)
        box(c, v, 240, 30, 1440, 810, 1, r=18)
        put(c, lab, W / 2, 880, ap(i / FPS, .1), center=True)
        wr.write(c)
    gen.close(); wr.close(); print("demo ok", round(d, 1))

RULES4 = [("Ses", "kendi ses klonum · hız 1.08 · sakin anlatım"),
          ("Okunuş sözlüğü", "Claude → \"klod\" · HeyGen → \"heycın\" · YouTube → \"yutub\""),
          ("Avatar", "Avatar 6 Pro · hareket: sakin · gözler kamerada · el hareketi yok"),
          ("Format", "yatay 16:9 · 1080p"),
          ("Kredi", "üretmeden önce tahmin söyle, onay bekle")]
def s_rules4():
    m = mk("rules4"); keys = ["Ses", "okunuş", "sakin"]
    def fn(c, t):
        put(c, chip("kurallar dosyası · ses-ve-avatar.md", 34), W / 2, 100, ap(t, .1), center=True)
        putc(c, 1600, 120 + 96 * len(RULES4), 200, 190, 1, fill=(18, 15, 12, 250))
        for k, (h, s) in enumerate(RULES4):
            tk = wt("rules4", 0, keys[k], default=1.5 + k) - .15 if k < 3 else (m[1] - .2 if len(m) > 1 else 6) + .2 * (k - 3)
            a = ap(t, min(tk, .3 + .15 * k + 2.5)); y = 230 + 96 * k
            put(c, txt(h, 36, LIME, "InterTight800"), 240, y, a); put(c, txt(s, 34, CREAM, "InterTight600"), 620, y + 2, a)
        if len(m) > 1:
            a = ap(t, m[1] + .2)
            put(c, chip("1 kere yaz → her video aynı ayarla", 40, fg=INK, bg=CREAM), W / 2, 770, a, center=True)
            put(c, chip("Şablon: açıklamada ↓", 38), W / 2, 860, ap(t, wt("rules4", 1, "Şablon", default=m[1] + 3) - .1), center=True)
    Seg("rules4").run(fn)

def s_code():
    files = ["bv_kurgu.py", "nyv_split.py", "av_hizala.py", "nyv2_seg.py", "nyv3_seg.py", "nyv4_seg.py", "nyv4_script.py"]
    cnt = [(f, sum(1 for _ in open(f"{HERE}/{f}", encoding="utf-8"))) for f in files]
    src = [s.rstrip() for s in open(f"{HERE}/bv_kurgu.py", encoding="utf-8").read().splitlines()[:16]]
    rows = [s[:84] + ("…" if len(s) > 84 else "") for s in src]
    hl = [i for i, s in enumerate(rows) if "pop yazı" in s or "whoosh" in s]
    t2 = wt("code", 0, "programla", default=3) - .2
    def fn(c, t):
        put(c, chip("Claude'un yazdığı kurgu programı · gerçek dosyalar", 32), W / 2, 90, ap(t, .1), center=True)
        putc(c, 480, 70 + 60 * len(cnt), 80, 170, ap(t, .1), fill=(18, 15, 12, 250))
        for k, (f, n) in enumerate(cnt):
            a = ap(t, .2 + .1 * k); put(c, txt(f, 28, CREAM, MONO), 110, 200 + 60 * k, a); put(c, txt(str(n), 28, LIME, MONO), 470, 200 + 60 * k, a)
        put(c, txt(f"toplam {sum(n for _, n in cnt)} satır", 28, GREY, "InterTight800"), 110, 220 + 60 * len(cnt), ap(t, .9))
        doc(c, rows, 640, 170, 1200, t, hl=hl, hl_t=[t2] * len(hl), size=22, lh=44, title="video/arac/bv_kurgu.py", a0=.3)
    Seg("code").run(fn)

def s_credit4():
    d = json.load(open(f"{ROOT}/credit4.json"))
    m = mk("credit4")
    def fn(c, t):
        put(c, chip("YENİ BÖLÜM · HeyGen kredisi (ölçülen)", 36), W / 2, 130, ap(t, 0), center=True)
        for k, (nm, v) in enumerate(d["rows"]):
            a = ap(t, (m[1] if len(m) > 1 else 3) - .2 + .55 * k if k < 3 else (m[2] if len(m) > 2 else 7) - .2); y = 250 + 84 * k
            put(c, txt(nm, 40, CREAM, "InterTight600"), 420, y, a); put(c, txt(str(v), 44, LIME, "InterTight800"), 1440, y, a)
        n = int(d["total"] * ease((t - .4) / 1.2))
        put(c, txt(f"Toplam: {n} kredi", 90, LIME, "Anton"), W / 2, 700, ap(t, .4), center=True)
        put(c, chip("600 kredilik planın %4,5'i", 36, fg=INK, bg=CREAM), W / 2, 830, ap(t, 1.8), center=True)
    Seg("credit4").run(fn)

NEW = {k[2:]: v for k, v in globals().items() if k.startswith("s_") and callable(v)}
ALL = dict(V3.ALL, **NEW)
if __name__ == "__main__":
    names = sys.argv[3:] or [n for n in NEED if not os.path.exists(f"{B.OUT}/{n}.mp4")]
    for n in names:
        if n in SHOTS: shot(n)
        elif n in ALL and n in NEED: ALL[n]()
        else: print("atlandı:", n)
