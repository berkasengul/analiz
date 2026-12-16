# "Videolarımı nasıl yapıyorum" v3 — yeni görsel parçalar ("bu sistemi Claude ile nasıl kurarsın" bölümü).
# Her parça gerçek bir dosya, veri ya da kayıttan çizilir: kural dosyası, ses dalgası, zaman çizelgesi, kod, ekran kaydı.
# Kullanım: python3 nyv3_seg.py <nyv3 kökü> <seg.py klasörü> <ekran_kaydı.mp4> [parça adları...]
import sys, os, json, re, textwrap
import numpy as np, soundfile as sf
import nyv2_seg as V2
from nyv2_seg import B, S, cv2, W, HH, FPS, ease, LIME, CREAM, INK, RED, GREEN, GREY, txt, put, putc, ap, chip, img, box, ring, Seg, NEED, TL, LN, ROOT, MONO
import nyv3_script as scr

HERE = os.path.dirname(os.path.abspath(__file__)); VID = os.path.dirname(HERE)
SP = os.path.dirname(ROOT)
RULES = open(f"{VID}/kurgu-kurallari.md", encoding="utf-8").read().splitlines()
BLUE = (120, 170, 255)
def md(s): return re.sub(r"\*\*|`", "", s)
def wt(seg, k, word, nth=0, default=None):
    try: return B.wt(seg, k, word, nth)
    except Exception: return default
def mk(seg): return B.marks(seg)[0]
def wrap(s, n): return textwrap.wrap(s, n)

def wave_rgba(a, w, h, color, alpha=255):
    """Ses dalgası (tepe zarfı) RGBA görüntü."""
    n = len(a); cols = np.array_split(np.abs(a[:n - n % w] if n >= w else a), w)
    pk = np.array([c.max() if len(c) else 0 for c in cols]); pk = pk / (pk.max() + 1e-9)
    im = np.zeros((h, w, 4), np.uint8); mid = h // 2
    for x, v in enumerate(pk):
        d = max(1, int(v * (h / 2 - 2))); im[mid - d:mid + d, x] = color + (alpha,)
    return im

# ---------------------------------------------------------------- gerekenler
def s_needs():
    m = mk("needs")
    t3 = m[2] if len(m) > 2 else 6
    items = [("HeyGen hesabı", "Creator · ayda 600 kredi", "HeyGen"), ("Tek fotoğraf", "→ avatar", "fotoğraf"),
             ("Kendi sesinden kısa kayıt", "→ ses klonu", "kayıt"), ("Claude", "metin · ses · kurgu", "Claude")]
    pos = [(560, 200), (1210, 200), (560, 540), (1210, 540)]
    av = img(f"{ROOT}/looks/6305.jpg", 200, 200)
    g = V2.S.reader(V2.REC, 3.0, .1, (V2.RW, V2.RH)); f0 = V2.privacy(next(g), 3.0); g.close()
    pan = cv2.resize(np.ascontiguousarray(f0[V2.TOP:V2.BOT, 0:1543]), (560, 315), interpolation=cv2.INTER_AREA)
    t1 = m[1] if len(m) > 1 else 4
    def fn(c, t):
        if t < t1 - .25:   # l6_00: kısa test = panel, uzun video = Claude
            a = ap(t, .2); putc(c, 620, 470, 540, 190, a); box(c, pan, 570, 220, 560, 315, a, r=12)
            put(c, txt("Kısa test", 44, CREAM), 850, 580, a, center=True); put(c, txt("HeyGen paneli", 32, GREY, "InterTight600"), 850, 630, a, center=True)
            a2 = ap(t, wt("needs", 0, "uzun", default=2.0) - .1); putc(c, 620, 470, 1220, 190, a2)
            put(c, txt("Claude", 110, LIME, "Anton"), 1530, 330, a2, center=True)
            put(c, txt("Uzun video", 44, CREAM), 1530, 580, a2, center=True); put(c, txt("metin · ses · kurgu", 32, GREY, "InterTight600"), 1530, 630, a2, center=True)
            return
        put(c, chip("Sıfırdan kurulum · gerekenler", 36), 1180, 110, ap(t, m[1] - .2 if len(m) > 1 else 0), center=True)
        if t < t3 - .25:
            a = ap(t, (m[1] if len(m) > 1 else 0) + .3)
            put(c, txt("4", 300, LIME, "Anton"), 1180, 450, a, center=True)
            put(c, txt("şey lazım", 60, CREAM), 1180, 680, a, center=True)
            return
        for k, ((h, sub, word), (x, y)) in enumerate(zip(items, pos)):
            tw = wt("needs", 2, word, default=t3 + .5 * k) - .15
            a = ap(t, tw); putc(c, 600, 280, x, y, a)
            put(c, txt(f"{k + 1}", 44, LIME, "Anton"), x + 30, y + 26, a)
            put(c, txt(h, 42, CREAM), x + 90, y + 34, a)
            put(c, txt(sub, 32, GREY, "InterTight600"), x + 90, y + 100, a)
            if k == 1: box(c, av, x + 380, y + 60, 180, 180, a, r=90)
            if k == 2:
                for i in range(26):
                    hh = int(14 + 50 * abs(np.sin(i * .9 + t * 3))); cv2.rectangle(c, (x + 90 + i * 14, y + 210 - hh // 2), (x + 98 + i * 14, y + 210 + hh // 2), LIME, -1) if a > .5 else None
    Seg("needs").run(fn)

# ---------------------------------------------------------------- bağlantı
def s_connect():
    m = mk("connect"); t2 = m[1] if len(m) > 1 else 4
    tools = [("Ses", "create_speech", "seslendirme + kelime zamanları"),
             ("avatar", "create_video_from_avatar · get_video", "avatar videosu, bitince indirme"),
             ("krediye", "get_account_info", "kalan kredi")]
    def fn(c, t):
        put(c, chip("bağlayıcı (connector) · bir kere eklenir", 34), W / 2, 110, ap(t, .1), center=True)
        y = 210; a = ap(t, .2)
        putc(c, 520, 200, 260, y, a); put(c, txt("Claude", 64, CREAM), 520, y + 100, a, center=True)
        a2 = ap(t, wt("connect", 0, "HeyGen", default=1.5) - .2)
        putc(c, 520, 200, 1140, y, a2); put(c, txt("HeyGen", 64, CREAM), 1400, y + 100, a2, center=True)
        k = ease((t - wt("connect", 0, "ekliyorsun", default=2.5)) / .6)
        if k > 0:
            x1 = int(800 + (1120 - 800) * k); cv2.line(c, (800, y + 100), (x1, y + 100), LIME, 8)
            if k >= 1: cv2.fillPoly(c, [np.array([(1120, y + 82), (1140, y + 100), (1120, y + 118)])], LIME); put(c, chip("bağlı", 28), 960, y + 150, ap(t, wt("connect", 0, "ekliyorsun", default=2.5) + .5), center=True)
        for i, (word, tool, desc) in enumerate(tools):
            ta = wt("connect", 1, word, default=t2 + 1 + i) - .1; aa = ap(t, ta); yy = 520 + 120 * i
            putc(c, 1400, 96, 260, yy, aa, fill=(22, 18, 14, 250))
            put(c, txt(tool, 34, LIME, MONO), 300, yy + 28, aa); put(c, txt(desc, 32, CREAM, "InterTight600"), 1060, yy + 30, aa)
    Seg("connect").run(fn)

# ---------------------------------------------------------------- kurallar dosyası
def doc(c, rows, x, y, w, t, hl=(), size=27, lh=46, title="video/kurgu-kurallari.md", a0=0.0, hl_t=()):
    putc(c, w, lh * len(rows) + 110, x, y, 1, fill=(18, 15, 12, 250))
    put(c, txt(title, 26, GREY, "InterTight600"), x + 36, y + 26, 1)
    for k, s in enumerate(rows):
        a = ap(t, a0 + .05 * k); hot = k in hl and t >= (hl_t[hl.index(k)] if hl_t else 0)
        col = LIME if hot else (CREAM if not s.startswith("#") else (230, 190, 120))
        put(c, txt(s, size, col, "InterTight800" if s.startswith("#") else "InterTight600"), x + 36, y + 80 + lh * k, a)
        if hot: ring(c, x + 20, y + 72 + lh * k, w - 40, lh - 2, LIME, ap(t, hl_t[hl.index(k)] if hl_t else 0), r=10, wd=3)
def rule_rows(start, n, width=92):
    i0 = next(i for i, s in enumerate(RULES) if s.startswith(start)); out = []
    for s in RULES[i0:]:
        if not s.strip(): continue
        out.append(md(s)[:width] + ("…" if len(md(s)) > width else ""));
        if len(out) >= n: break
    return out
def s_rules():
    rows = rule_rows("### Göster, anlatma", 6, 100) + rule_rows("### Avatar ayarı", 3, 100)
    hl = [i for i, s in enumerate(rows) if "gerçek bir ekran" in s or "motion_expressiveness" in s]
    def fn(c, t):
        put(c, chip("kurallar dosyası · Claude her videoda okuyor", 34), W / 2, 100, ap(t, .1), center=True)
        doc(c, rows, 110, 180, 1700, t, hl=hl, hl_t=[wt("rules", 1, "gerçek", default=5), wt("rules", 1, "Avatar", default=7)], size=26, lh=58)
    Seg("rules").run(fn)
def s_rulesdata():
    rows = rule_rows("## Verilerden çıkanlar", 9, 100)
    hl = [i for i, s in enumerate(rows) if "%39,7" in s or "%34,3" in s]
    def fn(c, t):
        put(c, chip("YouTube Studio verisi → kural", 34), W / 2, 100, ap(t, .1), center=True)
        doc(c, rows, 110, 180, 1700, t, hl=hl, hl_t=[1.2, 1.8], size=26, lh=62)
    Seg("rulesdata").run(fn)
def s_rulesnew():
    new = [next(md(s) for s in RULES if "Cümle sonu kesilmez" in s), next(md(s) for s in RULES if "Ekran kaydında gizli" in s)]
    def fn(c, t):
        put(c, chip("bu videoda eklenen 2 kural", 34), W / 2, 110, ap(t, .1), center=True)
        for k, s in enumerate(new):
            tk = wt("rulesnew", 0, "cümle" if k == 0 else "ekranda", default=1.5 + 2 * k) - .2; a = ap(t, tk)
            rows = wrap(s.lstrip("- "), 86)[:4]; y = 200 + 330 * k
            putc(c, 1640, 70 + 52 * len(rows), 140, y, a, fill=(22, 18, 14, 250))
            put(c, chip("YENİ", 26, fg=INK, bg=GREEN), 180, y + 22, a)
            for i, r in enumerate(rows): put(c, txt(r, 30, LIME if i == 0 else CREAM, "InterTight600"), 330, y + 26 + 52 * i, a)
    Seg("rulesnew").run(fn)

# ---------------------------------------------------------------- geri bildirim, kısa mesajlar
def frame_at(path, t, w, h):
    g = S.reader(path, t, .1, S.probe(path)); f = next(g); g.close()
    ih, iw = f.shape[:2]; s = max(w / iw, h / ih); f = cv2.resize(np.ascontiguousarray(f), (int(iw * s + .5), int(ih * s + .5)), interpolation=cv2.INTER_AREA)
    ih, iw = f.shape[:2]; return f[(ih - h) // 2:(ih - h) // 2 + h, (iw - w) // 2:(iw - w) // 2 + w]
def s_feedback():
    msg = ("Videoda avatarla nasıl video oluşturduğumuzu göstermemişsin. HeyGen panelinin içini gösterelim. "
           "Şu an izleyiciye hiçbir şey vermiyoruz, boş anlatıyoruz. Ekranları gösterip nasıl yaptığımızı sıra sıra anlatalım.")
    v1 = frame_at(f"{SP}/nyv/final/nyv_final.mp4", 75, 640, 360)
    g = V2.S.reader(V2.REC, 101.0, .1, (V2.RW, V2.RH)); f = V2.privacy(next(g), 101.0); g.close()
    v2 = cv2.resize(np.ascontiguousarray(f[V2.TOP:V2.BOT, 0:1543]), (640, 360), interpolation=cv2.INTER_AREA)
    ul = wrap(msg, 60)
    def fn(c, t):
        put(c, chip("gerçek mesaj · kısaltıldı", 28, fg=INK, bg=CREAM), W / 2, 90, ap(t, .1), center=True)
        a = ap(t, .15); putc(c, 1120, 40 + 46 * len(ul), 400, 140, a, fill=(52, 44, 30, 250))
        for k, s in enumerate(ul): put(c, txt(s, 32, CREAM, "InterTight600"), 440, 162 + 46 * k, a)
        tb = wt("feedback", 0, "ekranları", default=4) - .6
        y = 230 + 46 * len(ul)
        box(c, v1, 300, y, 640, 360, ap(t, tb)); put(c, chip("ilk sürüm: sadece anlatım", 28, fg=(255, 255, 255), bg=RED), 620, y - 30, ap(t, tb), center=True)
        box(c, v2, 980, y, 640, 360, ap(t, tb + .6)); put(c, chip("şimdi: HeyGen ekranı, adım adım", 28), 1300, y - 30, ap(t, tb + .6), center=True)
    Seg("feedback").run(fn)
def s_msgs():
    msgs = ["HeyGen'de avatarı siyah tişörtlü görselle yap", "Seslendirmeyi de HeyGen üzerinden yapıyorsun değil mi?",
            "Bu tarz bir kapak oluştur", "2 dakika çok kısa, 5-6 dakika yapmalıyız"]
    def fn(c, t):
        put(c, chip("gerçek mesajlar · yazım düzeltildi", 28, fg=INK, bg=CREAM), W / 2, 100, ap(t, .1), center=True)
        hot = wt("msgs", 0, "siyah", default=3.5) - .1
        for k, s in enumerate(msgs):
            a = ap(t, .3 + .45 * k); tw = txt(s, 36, CREAM, "InterTight600"); w = tw.shape[1] + 70; x = 1760 - w; y = 190 + 150 * k + (110 if k else 0)
            putc(c, w, 84, x, y, a, fill=(52, 44, 30, 250)); put(c, tw, x + 35, y + 20, a)
            if k == 0: ring(c, x, y, w, 84, LIME, ap(t, hot), r=26, wd=5)
        a = ap(t, hot + .4); putc(c, 560, 84, 160, 300, a); put(c, txt("tamam, siyah tişört ✓", 34, GREEN, "InterTight800"), 195, 322, a)
    Seg("msgs").run(fn)

# ---------------------------------------------------------------- ses: kelime zamanları ve kayma hatası
def env_db(a, sr):
    w = int(.01 * sr); n = len(a) // w; e = 20 * np.log10(np.sqrt((a[:n * w].reshape(n, w) ** 2).mean(1)) + 1e-9); return e, np.percentile(e, 99)
def s_wave():
    a, sr = sf.read(f"{ROOT}/tts/sec_main2.wav"); a = a.mean(1) if a.ndim > 1 else a
    Wd = json.load(open(f"{ROOT}/tts/sec_main2.json"))["words"]; sh = .21
    full = wave_rgba(a, 1600, 120, (150, 140, 130)); z0, z1 = 0.0, 8.4
    zoom = wave_rgba(a[int(z0 * sr):int(z1 * sr)], 1600, 220, CREAM)
    sx = lambda tt: int(160 + 1600 * (tt - z0) / (z1 - z0))
    ends = [w for w in Wd if w["text"].rstrip(".,") in ("lazım", "Claude") and w["end_time"] < z1]
    def fn(c, t):
        put(c, chip(f"HeyGen'den gelen ses · tek parça · {len(a) / sr / 60:.0f} dk", 32), W / 2, 100, ap(t, .1), center=True)
        put(c, full, 160, 160, ap(t, .2)); cv2.rectangle(c, (160, 158), (160 + int(1600 * z1 / (len(a) / sr)), 282), LIME, 3) if t > 1 else None
        a2 = ap(t, 1.2); put(c, zoom, 160, 360, a2)
        for k, w in enumerate(Wd):
            s0 = w["start_time"] + sh
            if s0 > z1: break
            aa = ap(t, 1.4 + .06 * k); x = sx(s0)
            put(c, txt(w["text"], 24, LIME if k % 2 == 0 else CREAM, "InterTight600"), x, 600 + 34 * (k % 2), aa)
            cv2.line(c, (x, 585), (x, 595), GREY, 2) if aa > .5 else None
        tc = wt("wave", 1, "cümle", default=5)
        for e in ends:
            x = sx(e["end_time"] + sh + .2); aa = ap(t, tc)
            if aa > 0: cv2.line(c, (x, 340), (x, 700), LIME, 5); put(c, chip("kes", 26), x, 730, aa, center=True)
    Seg("wave").run(fn)
def s_wavebug():
    a, sr = sf.read(f"{SP}/nyv2/tts/sec_main.wav"); a = a.mean(1) if a.ndim > 1 else a
    Wd = json.load(open(f"{SP}/nyv2/tts/sec_main.json"))["words"]
    i = next(k for k, w in enumerate(Wd) if w["text"].startswith("kesiliyor") and w["start_time"] > 20)
    e = Wd[i]["end_time"]; env, pk = env_db(a, sr)
    q = next(k for k in range(int(e * 100), int(e * 100) + 60) if (env[k:k + 3] < pk - 40).all()) / 100   # sesin gerçekten sustuğu an
    z0, z1 = Wd[i - 2]["start_time"] - .1, q + .45
    wv = wave_rgba(a[int(z0 * sr):int(z1 * sr)], 1300, 300, CREAM)
    sx = lambda tt: int(520 + 1300 * (tt - z0) / (z1 - z0))
    def fn(c, t):
        put(c, chip("gerçek seslendirme · yakın plan", 30), 1170, 100, ap(t, .1), center=True)
        put(c, wv, 520, 250, ap(t, .2))
        for k in range(i - 2, i + 1):
            put(c, txt(Wd[k]["text"], 30, CREAM, "InterTight600"), sx(Wd[k]["start_time"]), 200, ap(t, .3))
        tr = wt("wavebug", 0, "önde", default=2.5) - .3; ar = ap(t, tr)
        if ar > 0:
            x = sx(e); cv2.line(c, (x, 230), (x, 580), RED, 6); put(c, chip("zaman damgası: bitti", 28, fg=(255, 255, 255), bg=RED), x, 620, ar, center=True)
            ov = c.copy(); cv2.rectangle(ov, (x, 250), (sx(q), 550), RED, -1); c[:] = (c * (1 - .28 * ar) + ov * .28 * ar).astype(np.uint8)
            put(c, chip(f"kesilen ses: {q - e:.2f} sn", 30, fg=INK, bg=CREAM), (x + sx(q)) // 2, 700, ap(t, tr + .6), center=True)
        tg = (B.marks("wavebug")[0][1] if len(B.marks("wavebug")[0]) > 1 else 6) + .3; ag = ap(t, tg)
        if ag > 0:
            x = sx(q + .06); cv2.line(c, (x, 230), (x, 580), GREEN, 6); put(c, chip("ses sustu → kesim burada", 28, fg=INK, bg=GREEN), x, 780, ag, center=True)
    Seg("wavebug").run(fn)

# ---------------------------------------------------------------- avatar planı
def s_avplan():
    m = mk("avplan"); it = TL["items"]; tot = TL["total"]
    avs = sum(x["d"] for x in it if x["mode"] in "AF")
    CMP = f"{VID}/avatar-karsilastirma.mp4"; cw, chh = S.probe(CMP); pw = cw // 3
    g = S.reader(CMP, 3.0, .1, (cw, chh)); fr = np.ascontiguousarray(next(g)); g.close()
    turbo, pro = fr[:, pw:2 * pw], fr[:, 2 * pw:]
    def fn(c, t):
        put(c, chip("bu videonun zaman çizelgesi", 32), W / 2, 100, ap(t, .1), center=True)
        x0, x1, y = 160, 1760, 190; k = min(1, t / 1.5)
        cv2.rectangle(c, (x0, y), (x0 + int((x1 - x0) * k), y + 60), (70, 62, 55), -1)
        for x in it:
            if x["mode"] in "AF" and x["t"] / tot <= k:
                cv2.rectangle(c, (x0 + int((x1 - x0) * x["t"] / tot), y), (x0 + int((x1 - x0) * (x["t"] + x["d"]) / tot), y + 60), LIME, -1)
        put(c, txt("avatar", 28, LIME, "InterTight800"), x0, y + 80, ap(t, 1)); put(c, txt("ekran kaydı · görsel", 28, GREY, "InterTight800"), x0 + 160, y + 80, ap(t, 1))
        t2 = m[1] if len(m) > 1 else 5; t3 = m[2] if len(m) > 2 else 9
        if t2 - .2 <= t < t3 - .2:
            for j, (im, lab) in enumerate(((turbo, "Turbo · 10 sn · 3 kredi"), (pro, "Pro · 10 sn · 6 kredi"))):
                a = ap(t, t2 + .2 + .4 * j); hh = int(380 * chh / pw)
                box(c, im, 470 + 600 * j, 360, 380, hh, a); put(c, chip(lab, 30, fg=INK, bg=CREAM if j == 0 else LIME), 660 + 600 * j, 360 + hh + 40, a, center=True)
            put(c, chip("önce 10 sn deneme", 30), W / 2, 330, ap(t, t2), center=True)
        if t >= t3 - .2:
            a = ap(t, t3); n = avs * ease((t - t3) / 1.0)
            put(c, txt(f"{n:.0f} sn", 200, LIME, "Anton"), W / 2, 520, a, center=True)
            put(c, txt(f"avatar · toplam {tot / 60:.0f} dakikanın içinde", 44, CREAM), W / 2, 700, a, center=True)
    Seg("avplan").run(fn)

# ---------------------------------------------------------------- kurgu kodu
def s_code():
    m = mk("code"); files = ["bv_kurgu.py", "nyv_split.py", "av_hizala.py", "nyv2_seg.py", "nyv3_seg.py", "nyv3_script.py"]
    cnt = [(f, sum(1 for _ in open(f"{HERE}/{f}", encoding="utf-8"))) for f in files]
    src = [s.rstrip() for s in open(f"{HERE}/bv_kurgu.py", encoding="utf-8").read().splitlines()[:16]]
    rows = [s[:84] + ("…" if len(s) > 84 else "") for s in src]
    hl = [i for i, s in enumerate(rows) if "pop yazı" in s or "whoosh" in s]
    def fn(c, t):
        put(c, chip("Claude'un yazdığı kurgu programı · gerçek dosyalar", 32), W / 2, 90, ap(t, .1), center=True)
        putc(c, 480, 70 + 60 * len(cnt), 80, 170, ap(t, .1), fill=(18, 15, 12, 250))
        for k, (f, n) in enumerate(cnt):
            a = ap(t, .2 + .1 * k); put(c, txt(f, 28, CREAM, MONO), 110, 200 + 60 * k, a); put(c, txt(str(n), 28, LIME, MONO), 470, 200 + 60 * k, a)
        put(c, txt(f"toplam {sum(n for _, n in cnt)} satır", 28, GREY, "InterTight800"), 110, 220 + 60 * len(cnt), ap(t, .9))
        t2 = m[1] if len(m) > 1 else 4
        doc(c, rows, 640, 170, 1200, t, hl=hl, hl_t=[t2 + .3] * len(hl), size=22, lh=44, title="video/arac/bv_kurgu.py", a0=.3)
    Seg("code").run(fn)

# ---------------------------------------------------------------- ekran kaydı haritası
def s_recmap():
    m = mk("recmap"); dur_ = S.probe(V2.REC) and float(__import__("subprocess").check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", V2.REC]))
    import subprocess
    au = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", V2.REC, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"]), np.int16).astype(np.float32) / 32768
    wv = wave_rgba(np.r_[au, 1.0], 1600, 160, CREAM)   # ölçek: tam ölçek = 1.0 (kayıt neredeyse sessiz)
    used = sorted(l["rec"][:2] for l in scr.lines() if "rec" in l)
    tot_used = sum(b - a for a, b in used)
    cuts = [(42, 57, "eski test sayfası"), (57, 66, "hesap menüsü"), (82, 96, "plan ekranı tekrarı"), (224, dur_, "indirilenler")]
    sx = lambda tt: int(160 + 1600 * tt / dur_)
    def fn(c, t):
        put(c, chip(f"ekran kaydım · {int(dur_ // 60)}:{int(dur_ % 60):02d} · konuşma yok, sadece tık", 32), W / 2, 100, ap(t, .1), center=True)
        put(c, wv, 160, 170, ap(t, .2)); put(c, txt("ses", 26, GREY, "InterTight800"), 70, 230, ap(t, .2))
        t2 = m[1] if len(m) > 1 else 5; a = ap(t, t2 - .1)
        if a <= 0: return
        y = 420; cv2.rectangle(c, (160, y), (1760, y + 70), (70, 62, 55), -1)
        for k, (s0, s1) in enumerate(used):
            if t >= t2 + .05 * k: cv2.rectangle(c, (sx(s0), y), (max(sx(s0) + 2, sx(s1)), y + 70), GREEN, -1)
        for k, (s0, s1, lab) in enumerate(cuts):
            aa = ap(t, t2 + 1.0 + .3 * k); xm = min(1690, (sx(s0) + sx(s1)) // 2)
            put(c, chip(lab, 24, fg=(255, 255, 255), bg=RED), xm, y + 120 + 52 * (k % 2), aa, center=True)
        aw = ap(t, wt("recmap", 1, "beklemeyi", default=t2 + 2.5)); xm = (sx(168) + sx(203.6)) // 2
        if aw > 0: ring(c, sx(168), y - 6, sx(203.6) - sx(168), 82, LIME, aw, r=8, wd=4); put(c, chip("bekleme: 36 sn → 1,6 sn", 26), xm, y - 50, aw, center=True)
        put(c, txt(f"{int(dur_ // 60)}:{int(dur_ % 60):02d} kayıttan ekrana giren: {int(tot_used // 60)}:{int(tot_used % 60):02d}", 40, CREAM), W / 2, 720, ap(t, t2 + 2.2), center=True)
    Seg("recmap").run(fn)

# ---------------------------------------------------------------- bulanıklaştırma
def s_blur():
    shots = []
    for tt, (y0, y1, x0, x1) in ((1.0, (98, 470, 0, 1100)), (35.3, (640, 966, 0, 1100))):
        g = V2.S.reader(V2.REC, tt, .1, (V2.RW, V2.RH)); f = V2.privacy(next(g), tt); g.close()
        shots.append(cv2.resize(np.ascontiguousarray(f[y0:y1, x0:x1]), (800, int(800 * (y1 - y0) / (x1 - x0))), interpolation=cv2.INTER_AREA))
    def fn(c, t):
        put(c, chip("kayıttan otomatik bulanıklaştırılanlar", 32), W / 2, 100, ap(t, .1), center=True)
        h0 = shots[0].shape[0]; box(c, shots[0], 120, 200, 800, h0, ap(t, .2))
        ring(c, 120 + int(800 * 180 / 1100), 200 + int(h0 * (120 - 98) / 372), int(800 * 300 / 1100), int(h0 * 66 / 372), LIME, ap(t, .8), r=10, wd=4)
        put(c, chip("hesap adı", 28), 520, 200 + h0 + 40, ap(t, .8), center=True)
        h1 = shots[1].shape[0]; box(c, shots[1], 1000, 200, 800, h1, ap(t, .5))
        ring(c, 1000, 200 + h1 - int(h1 * 34 / 326), int(800 * 520 / 1100), int(h1 * 34 / 326), LIME, ap(t, 1.2), r=6, wd=4)
        put(c, chip("link adresi", 28), 1400, 200 + h1 + 40, ap(t, 1.2), center=True)
    Seg("blur").run(fn)

# ---------------------------------------------------------------- dinleyip kontrol
def s_whisper():
    m = mk("whisper")
    rows = [("Burası HeyGen.", "Burası HeyGen."), ("Tek bir fotoğraftan yapıldı.", "Tek bir fotoğraftan yapıldı."),
            ("Video çekmedim.", "Video çekmedim."), ("Aynı yüz, farklı kıyafet, farklı ortam.", "Aynı yüz, farklı kıyafet, farklı ortam."),
            ("Yaklaşık bir dakika bekliyorsun.", "Yaklaşık bir dakika bekliyorsun."), ("Video hazır.", "Video hazır.")]
    res = json.load(open(f"{ROOT}/qa_whisper.json")) if os.path.exists(f"{ROOT}/qa_whisper.json") else None
    if res and res.get("rows"): rows = [tuple(r) for r in res["rows"]][:6]   # gerçek Whisper çıktısı
    def fn(c, t):
        put(c, chip("Whisper · videonun sesini yazıya döküyor", 30), 1180, 100, ap(t, .1), center=True)
        put(c, txt("metin", 28, GREY, "InterTight800"), 520, 170, ap(t, .2)); put(c, txt("videodan duyulan", 28, GREY, "InterTight800"), 1180, 170, ap(t, .2))
        for k, (a_, b_) in enumerate(rows):
            a = ap(t, .4 + .25 * k); y = 230 + 74 * k
            put(c, txt(a_, 30, CREAM, "InterTight600"), 520, y, a); put(c, txt(b_, 30, CREAM, "InterTight600"), 1180, y, ap(t, .7 + .25 * k))
            put(c, B.check(a_.rstrip(".").lower() == b_.rstrip(".").lower(), 26), 1770, y - 4, ap(t, .9 + .25 * k))
        t2 = m[1] if len(m) > 1 else 5
        if res: put(c, chip(f"{res['lines']} satır · yarım kalan cümle {res['cut']} · yanlış duyulan: marka adları", 32), 1180, 740, ap(t, t2), center=True)
    Seg("whisper").run(fn)

# ---------------------------------------------------------------- başlık, bölümler
CH = [(0, "Kamera yok, mikrofon yok"), (1, "HeyGen avatarı: tek fotoğraf"), (2, "Ses, projeler ve Creator planı"),
      (5, "Sıfırdan video: adım adım"), (6, "Bu sistemi Claude ile kurmak"), (7, "Bu video kaç krediye çıktı?")]
def chapters():
    first = {}
    for x in TL["items"]: first.setdefault(x["sec"], x["t"])
    out = []
    for s, lab in CH:
        tt = 0 if s == 0 else first.get(s, 0)
        out.append((f"{int(tt // 60):02d}:{int(tt % 60):02d}", lab))
    return out
def s_meta():
    ch = chapters()
    def fn(c, t):
        put(c, chip("başlık · açıklama · bölümler — kurgudan otomatik", 30), W / 2, 100, ap(t, .1), center=True)
        putc(c, 1500, 640, 210, 170, 1, fill=(18, 15, 12, 250))
        put(c, txt("Videolarımı Nasıl Yapıyorum? HeyGen + Claude, Adım Adım", 40, CREAM), 250, 210, ap(t, .2))
        for k, (ts, lab) in enumerate(ch):
            a = ap(t, wt("meta", 0, "bölüm", default=1.5) + .15 * k); y = 300 + 70 * k
            put(c, txt(ts, 34, LIME, MONO), 250, y, a); put(c, txt(lab, 34, CREAM, "InterTight600"), 420, y, a)
        ring(c, 236, 292, 150, 70 * len(ch) - 4, LIME, ap(t, wt("meta", 1, "kurgudan", default=4)), r=10, wd=4)
    Seg("meta").run(fn)

def s_recap():
    items = [("Konuyu seçmek", "Konuyu"), ("Ekranı kaydetmek", "ekranı"), ("Sonucu kontrol etmek", "sonucu")]
    def fn(c, t):
        put(c, chip("benim işim", 36), W / 2, 200, ap(t, 0), center=True)
        for k, (s, w) in enumerate(items):
            a = ap(t, wt("recap", 0, w, default=.5 + k) - .1)
            put(c, txt(f"{k + 1}", 120, LIME, "Anton"), 300 + 470 * k, 440, a, center=True)
            put(c, txt(s, 44, CREAM), 300 + 470 * k + 0, 580, a, center=True)
        put(c, txt("gerisini Claude + HeyGen yapıyor", 40, GREY, "InterTight800"), W / 2, 760, ap(t, 3.2), center=True)
    Seg("recap").run(fn)

def s_tips():
    m = mk("tips")
    tips = ["Önce panelden tek bir kısa video yap", "Sonra aynısını Claude'a yaptır, kuralları yazmaya başla", "İlk günden okunuş sözlüğü hazırla"]
    def fn(c, t):
        put(c, chip("kendin deneyeceksen", 36), W / 2, 150, ap(t, 0), center=True)
        for k, s in enumerate(tips):
            tk = m[k + 1] - .1 if len(m) > k + 1 else 1 + 3 * k; a = ap(t, tk); y = 280 + 150 * k
            putc(c, 1400, 110, 260, y, a); put(c, txt(f"{k + 1}", 60, LIME, "Anton"), 300, y + 18, a); put(c, txt(s, 42, CREAM), 380, y + 30, a)
    Seg("tips").run(fn)

def s_credit3():
    d = json.load(open(f"{ROOT}/credit3.json"))
    def fn(c, t):
        put(c, chip("BU VİDEO · HeyGen kredisi", 36), W / 2, 130, ap(t, 0), center=True)
        for k, (nm, v) in enumerate(d["rows"]):
            a = ap(t, .3 + .35 * k); y = 250 + 80 * k
            put(c, txt(nm, 42, CREAM, "InterTight600"), 520, y, a); put(c, txt(str(v), 42, LIME, "InterTight800"), 1240, y, a)
        y = 270 + 80 * len(d["rows"]); n = int(d["total"] * ease((t - 1.8) / 1.0))
        put(c, txt(f"Toplam: {n} kredi", 90, LIME, "Anton"), W / 2, y + 40, ap(t, 1.8), center=True)
        tp = (mk("credit3")[2] if len(mk("credit3")) > 2 else 6) - .1
        put(c, chip(f"600 kredi ≈ ayda {d['per_month']} video", 40, fg=INK, bg=CREAM), W / 2, y + 170, ap(t, tp), center=True)
    Seg("credit3").run(fn)

NEW = {k[2:]: v for k, v in globals().items() if k.startswith("s_") and callable(v)}
ALL = dict(V2.ALL, **NEW)
if __name__ == "__main__":
    names = sys.argv[3:] or [n for n in ALL if n in NEED]   # nyv2_seg kayıt yolunu argv'den çıkarıyor
    for n in names:
        if n in V2.SHOTS: V2.render_shot(n)
        elif n in ALL and n in NEED: ALL[n]()
        else: print("atlandı (need yok):", n)
