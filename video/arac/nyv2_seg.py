# NYV v2 görsel parçaları: kullanıcının HeyGen ekran kaydından çekimler (kırp, yakınlaş, hızı satıra sığdır)
# + Claude bölümü kartları. Yardımcılar nyv_seg.py'den gelir.
# Kullanım: python3 nyv2_seg.py <nyv2 kökü> <seg.py klasörü> <ekran kaydı.mp4> [parça adları...]
import sys, os, json, textwrap
REC = sys.argv[3]; sys.argv = sys.argv[:3] + sys.argv[4:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nyv_seg as B
from nyv_seg import S, np, cv2, W, HH, FPS, ease, LIME, CREAM, INK, RED, GREEN, GREY, txt, put, putc, ap, chip, img, box, ring, Seg, NEED, TL, LN, ROOT
import nyv2_script as scr

# ---------------------------------------------------------------- ekran kaydı çekimleri
RW, RH = S.probe(REC)                      # 1916x1026
TOP, BOT = 98, 966                         # sekme/adres çubuğu ve görev çubuğu dışarıda (hava durumu, saat vb.)
KX, KY = RW / 640, RH / 342                # kontrol kareleri 640 genişlikte ölçüldü
def rect(b):
    cx, cy, z = b; w = RW / z; h = min(BOT - TOP, w * 9 / 16)
    x0 = min(max(0, cx * KX - w / 2), RW - w); y0 = min(max(TOP, cy * KY - h / 2), BOT - h)
    return x0, y0, w, h
# ---- gizlilik: kayıtta görünen hesap adı, tarayıcı durum çubuğu linki, başka projelerin adları bulanıklaştırılır
def _frame(t):
    g = S.reader(REC, t, .1, (RW, RH)); f = next(g); g.close(); return cv2.cvtColor(np.ascontiguousarray(f), cv2.COLOR_RGB2GRAY)
WTPL = _frame(1.0)[128:178, 190:450]       # "Welcome, <hesap adı>" (ana sayfa başlığı)
PTPL = _frame(35.3)[896:922, 416:692]      # başka bir işin proje adı (projeler listesinde)
def _blur(f, y0, y1, x0, x1):
    y0, x0 = max(0, y0), max(0, x0); r = f[y0:y1, x0:x1]
    if r.size: f[y0:y1, x0:x1] = cv2.GaussianBlur(cv2.resize(cv2.resize(r, (max(1, r.shape[1] // 10), max(1, r.shape[0] // 10)), interpolation=cv2.INTER_AREA), (r.shape[1], r.shape[0]), interpolation=cv2.INTER_NEAREST), (0, 0), 3)
def privacy(fr, t):
    f = np.array(fr)
    g = cv2.cvtColor(np.ascontiguousarray(f[0:430]), cv2.COLOR_RGB2GRAY)
    r = cv2.matchTemplate(g, WTPL, cv2.TM_CCOEFF_NORMED)
    if r.max() > .5:
        y, x = np.unravel_index(r.argmax(), r.shape); _blur(f, y - 8, y + 58, x - 12, x + 275)
    col = f[946:964, 2].astype(int)                                   # Chrome durum balonu (link adresi)
    if (np.abs(col - col.mean(0)).max() < 10) and col.mean(0)[2] - col.mean(0)[0] > 15:   # mavimsi koyu balon
        ref = f[944, 2].astype(int); e = 4
        while e < RW - 1 and np.abs(f[944, e].astype(int) - ref).max() < 14: e += 1
        _blur(f, 938, 968, 0, e + 8)
    if 26.5 <= t <= 42.5:                                              # projeler listesi kayarken adı takip et
        gg = cv2.cvtColor(np.ascontiguousarray(f[98:966]), cv2.COLOR_RGB2GRAY)
        gg = np.vstack([gg, np.full((30, gg.shape[1]), int(np.median(gg[-4:])), np.uint8)])   # alt kenarda yarım görünse de bul
        r = cv2.matchTemplate(gg, PTPL, cv2.TM_CCOEFF_NORMED)
        if r.max() > .5:
            y, x = np.unravel_index(r.argmax(), r.shape); y += 98; _blur(f, y - 8, y + 34, x - 10, x + 290)
    return f

def shot(name, a, b, mode, b0, b1):
    d = NEED[name]; total = int((d + .5) * FPS)
    want = [a + (b - a) * min(1, (i / FPS) / d) if mode == "fit" else min(b, a + i / FPS) for i in range(total)]
    gen = S.reader(REC, a, b - a + .2, (RW, RH)); cur, fi = None, 0
    wr = S.Writer(f"{B.OUT}/{name}.mp4")
    for i, tw in enumerate(want):
        while cur is None or a + fi / 30 <= tw + 1e-6:
            fr = next(gen, None)
            if fr is None: break
            cur = privacy(fr, a + fi / 30); fi += 1
        u = ease(min(1, (i / FPS) / max(.5, d)))
        r0, r1 = rect(b0), rect(b1)
        x0, y0, w, h = [p + (q - p) * u for p, q in zip(r0, r1)]
        crop = cur[int(y0):int(y0 + h), int(x0):int(x0 + w)]
        c = S.BG.copy(); s = min(W / w, HH / h); ow, oh = int(w * s), int(h * s)
        c[(HH - oh) // 2:(HH - oh) // 2 + oh, (W - ow) // 2:(W - ow) // 2 + ow] = cv2.resize(crop, (ow, oh), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        wr.write(c)
    wr.close(); print(name, "ok", round(d, 1), f"{a}-{b} {mode} x{(b - a) / d:.1f}" if mode == "fit" else "")

SHOTS = {l["seg"]: l for l in scr.lines() if "rec" in l}
def render_shot(n):
    l = SHOTS[n]; a, b, mode = l["rec"]; shot(n, a, b, mode, l["box"], l.get("box2", l["box"]))

# ---------------------------------------------------------------- Claude bölümü
MONO = "JBMono"
def wrap(s, n): return textwrap.wrap(s, n)
def s_chat():
    m, _ = B.marks("chat")
    user = ("Videolarımı nasıl yaptığımı anlatan bir video yapalım. Yorumlarda soruyorlar: avatarı nasıl konuşturuyorsun, "
            "sesini nasıl hazırlıyorsun, standart HeyGen üyeliğiyle ayda kaç video çıkar? Ekranları göster, boş anlatma. "
            "Tekrar eden yerleri koyma, giriş kısa olsun.")
    plan = ["1 · Giriş: sonuç ilk cümlede", "2 · Avatar: tek fotoğraf, kıyafetler", "3 · Ses ve projeler", "4 · Plan: 600 kredi",
            "5 · Sıfırdan video, adım adım", "6 · Claude: metin, ses, kurgu", "7 · Kredi hesabı"]
    ul = wrap(user, 46)
    def fn(c, t):
        putc(c, 1300, 790, 520, 90, 1)
        put(c, txt("Claude Code · sohbet", 30, GREY, "InterTight600"), 560, 116, 1)
        put(c, chip("gerçek mesaj · kısaltıldı", 26, fg=INK, bg=CREAM), 1500, 128, ap(t, .2), center=True)
        a = ap(t, .15); putc(c, 860, 44 + 44 * len(ul), 920, 190, a, fill=(52, 44, 30, 250))
        for k, s in enumerate(ul): put(c, txt(s, 32, CREAM, "InterTight600"), 950, 210 + 44 * k, a)
        t1 = m[1] - .3 if len(m) > 1 else 2.5
        a2 = ap(t, t1); y = 300 + 44 * len(ul)
        put(c, txt("Claude · bölüm planı", 30, LIME, "InterTight800"), 560, y, a2)
        for k, s in enumerate(plan):
            put(c, txt(s, 32, CREAM, "InterTight600"), 580 + 620 * (k // 4), y + 58 + 50 * (k % 4), ap(t, t1 + .25 + .18 * k))
    Seg("chat").run(fn)

def s_scriptview():
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "nyv2_script.py"), encoding="utf-8").read().splitlines()
    i0 = next(i for i, s in enumerate(src) if "Şimdi sıfırdan bir video" in s)
    rows = [s.strip()[:96] for s in src[i0 - 1:i0 + 9]]
    def fn(c, t):
        putc(c, 1760, 760, 80, 120, 1, fill=(18, 15, 12, 250))
        put(c, txt("video/arac/nyv2_script.py", 28, GREY, "InterTight600"), 120, 146, 1)
        put(c, chip("Claude'un yazdığı senaryo dosyası", 30), 1500, 158, ap(t, .2), center=True)
        for k, s in enumerate(rows):
            a = ap(t, .1 + .12 * k); col = LIME if k in (1, 2) else CREAM
            put(c, txt(s, 25, col, MONO), 120, 220 + 60 * k, a)
        hl = int(min(1, t / 3) * 2)
        ring(c, 104, 268 + 60 * hl, 1712, 52, LIME, ap(t, .8), r=10, wd=4)
    Seg("scriptview").run(fn)

def s_toolcall():
    m, names = B.marks("toolcall"); L = LN[names[0]]
    tv = next((tt for w, tt in L["words"] if w.lower().startswith("avatar")), 1.6)
    c1 = ["HeyGen · create_speech", "ses: Berk- Voice (klon)", "dil: tr · hız: 1.08", "kelime zamanları: açık", "→ 2 dk 10 sn seslendirme"]
    c2 = ["HeyGen · create_video_from_avatar", "avatar: siyah tişört", "motor: Avatar 6 Pro", "hareket: sakin · gözler kamerada", "→ avatar videosu, 1080p"]
    def card_(c, x, y, rows, t0, t):
        a = ap(t, t0); putc(c, 640, 330, x, y, a, fill=(22, 18, 14, 250))
        for k, s in enumerate(rows):
            put(c, txt(s, 30 if k else 32, LIME if k == 0 else (GREEN if s.startswith("→") else CREAM), MONO if k else "InterTight800"),
                x + 36, y + 36 + 58 * k, ap(t, t0 + .1 + .1 * k))
    def fn(c, t):
        put(c, chip("Claude → HeyGen bağlantısı · panel açılmadı", 34), W / 2 + 160, 120, ap(t, 0), center=True)
        card_(c, 520, 230, c1, .15, t); card_(c, 1200, 230, c2, max(.6, tv - .2), t)
    Seg("toolcall").run(fn)

def s_dict2():
    rows = [f'"{k}": "/{v}/"' for k, v in list(B.__dict__.get("SAY_ALL", {}).items())] or \
           [f'"{k}": "/{v}/"' for k, v in {**{"Higgsfield": "ˈhiɡsfiːld", "Kling": "kliŋɡ"}, **scr.SAY}.items()]
    def fn(c, t):
        putc(c, 1000, 640, 460, 170, 1, fill=(18, 15, 12, 250))
        put(c, txt("okunus_sozlugu.json", 28, GREY, "InterTight600"), 500, 196, 1)
        put(c, chip("yazılış → okunuş", 32), 1300, 206, ap(t, .2), center=True)
        for k, s in enumerate(rows):
            put(c, txt(s, 34, LIME if k % 2 == 0 else CREAM, B.DJM), 510, 270 + 56 * k, ap(t, .15 + .1 * k))
    Seg("dict2").run(fn)

def s_edit2():
    it = TL["items"]; tot = TL["total"]
    def fn(c, t):
        x0, x1, y0 = 560, 1820, 200
        putc(c, x1 - x0 + 80, 600, x0 - 40, y0 - 40, 1, fill=(18, 15, 12, 250))
        put(c, chip("bu videonun kurgu zaman çizelgesi", 32), (x0 + x1) / 2, y0 - 70, ap(t, 0), center=True)
        k = min(1, t / 2.2); sx = lambda v: int(x0 + 120 + (x1 - x0 - 140) * v / tot)
        lab = [("EKRAN", 0), ("AVATAR", 1), ("SES", 2), ("YAZI", 3), ("MÜZİK", 4)]
        for nm, r in lab: put(c, txt(nm, 26, GREY, "InterTight800"), x0, y0 + 30 + 100 * r, 1)
        for i, x in enumerate(it):
            if x["t"] / tot > k: break
            a, b = sx(x["t"]), sx(x["t"] + x["d"])
            colr = (120, 110, 230) if str(x.get("seg", "")).startswith("r_") else (200, 140, 90)
            cv2.rectangle(c, (a, y0 + 20), (max(a + 3, b - 2), y0 + 70), colr, -1)
            if x["mode"] in "AF": cv2.rectangle(c, (a, y0 + 120), (max(a + 3, b - 2), y0 + 170), LIME, -1)
            cv2.rectangle(c, (a, y0 + 220), (max(a + 3, b - 2), y0 + 270), (230, 170, 90), -1)
            cv2.rectangle(c, (a, y0 + 320), (max(a + 3, b - 2), y0 + 370), (150, 140, 130), -1)
        cv2.rectangle(c, (sx(0), y0 + 420), (sx(tot * k), y0 + 470), (90, 120, 160), -1)
    Seg("edit2").run(fn)

def s_thumbs():
    V = "/home/user/analiz/video"
    ims = [f"{V}/nasil-yapiyorum-kapak.jpg", f"{V}/turkish-coffee-lady-kapak.jpg", f"{V}/nasil-yapiyorum-kapak-2.jpg"]
    def fn(c, t):
        put(c, chip("kendi fotoğrafım + 3-4 kelime", 36), W / 2, 150, ap(t, 0), center=True)
        for k, f in enumerate(ims):
            a = ap(t, .15 + .25 * k); box(c, img(f, 560, 315), 80 + 600 * k, 330 + int(30 * (1 - a)), 560, 315, a)
        ring(c, 80, 330, 560, 315, LIME, ap(t, 1.2))
    Seg("thumbs").run(fn)

def s_upload():
    rows = [("Başlık, açıklama, kapak", True), ("Değiştirilmiş veya yapay içerik: Evet", True), ("Linkler + ortaklık notu açıklamada", True)]
    def fn(c, t):
        putc(c, 1100, 420, 410, 300, 1, fill=(22, 18, 14, 250))
        put(c, txt("YÜKLEMEDEN ÖNCE", 28, GREY, "InterTight800"), 450, 330, 1)
        for k, (s, ok) in enumerate(rows):
            a = ap(t, .2 + .35 * k); y = 400 + 100 * k
            put(c, B.check(ok, 34), 470, y, a); put(c, txt(s, 40, LIME if k == 1 else CREAM, "InterTight800"), 575, y + 6, a)
        ring(c, 430, 488, 1060, 84, LIME, ap(t, 1.3), r=16, wd=5)
    Seg("upload").run(fn)

def s_eyes():
    m, _ = B.marks("eyes"); CMP = "/home/user/analiz/video/avatar-karsilastirma.mp4"
    cw, ch = S.probe(CMP); st = {"g": None, "last": None}
    def frame(t):   # sıralı okuma, sonunda başa sar (her karede yeni ffmpeg açmak belleği bitiriyordu)
        fr = next(st["g"], None) if st["g"] else None
        if fr is None:
            if st["g"]: st["g"].close()
            st["g"] = S.reader(CMP, .2, 9.4, (cw, ch)); fr = next(st["g"])
        st["last"] = fr; return fr
    t1 = m[1] if len(m) > 1 else 4
    def fn(c, t):
        fr = frame(t); pw = cw // 3
        old, new = fr[:, :pw], fr[:, 2 * pw:]
        if t < t1 - .1:
            box(c, old, 680, 130, 560, int(560 * ch / pw), ap(t, 0)); put(c, chip("ESKİ AYAR", 34, fg=(255, 255, 255), bg=RED), W / 2, 90, ap(t, .1), center=True)
        else:
            u = t - t1; hh = int(520 * ch / pw)
            box(c, old, 400, 150, 520, hh, 1); box(c, new, 1000, 150, 520, hh, ap(u, 0))
            put(c, chip("ESKİ", 32, fg=(255, 255, 255), bg=RED), 660, 110, 1, center=True)
            put(c, chip("YENİ · sakin ayar", 32), 1260, 110, ap(u, .1), center=True)
    Seg("eyes").run(fn)

def s_end2():
    def fn(c, t):
        put(c, txt("Linkler açıklamada ↓", 64, CREAM), W / 2 + 180, 300, ap(t, 0), center=True)
        for k, s in enumerate(["HeyGen", "Higgsfield", "Claude"]):
            put(c, chip(s, 44), W / 2 + 180 + (k - 1) * 330, 450, ap(t, .2 + .12 * k), center=True)
        put(c, chip("ABONE OL", 44, fg=(255, 255, 255), bg=RED), W / 2 + 180, 620, ap(t, 1.0), center=True)
    Seg("end2").run(fn)

def s_credit2():
    f = os.path.join(ROOT, "credit2.json"); d = json.load(open(f))   # {"total": n, "rows": [[ad, kredi], ...], "per_month": m}
    def fn(c, t):
        put(c, chip("BU VİDEO · HeyGen kredisi", 36), W / 2, 130, ap(t, 0), center=True)
        for k, (nm, v) in enumerate(d["rows"]):
            a = ap(t, .3 + .35 * k); y = 260 + 90 * k
            put(c, txt(nm, 44, CREAM, "InterTight600"), 560, y, a); put(c, txt(str(v), 44, LIME, "InterTight800"), 1180, y, a)
        y = 280 + 90 * len(d["rows"]); n = int(d["total"] * ease((t - 1.6) / 1.0))
        put(c, txt(f"Toplam: {n}", 90, LIME, "Anton"), W / 2, y + 40, ap(t, 1.6), center=True)
        if "per_month" in d: put(c, chip(f"600 kredi ≈ ayda {d['per_month']} video", 40, fg=INK, bg=CREAM), W / 2, y + 170, ap(t, 3.0), center=True)
    Seg("credit2").run(fn)

ALL = {k[2:]: v for k, v in globals().items() if k.startswith("s_") and callable(v)}
if __name__ == "__main__":
    names = sys.argv[3:] or (list(SHOTS) + [k for k in ALL if k != "credit2"])
    for n in names:
        if n in SHOTS: render_shot(n)
        elif n in ALL and n in NEED: ALL[n]()
        else: print("atlandı (need yok):", n)
