# "Videolarımı nasıl yapıyorum" v5 — "Sen de yap" bölümünün yavaşlatılmış, adım adım görsel parçaları.
# v4 parçalarının (nyv4_seg) üstüne: her ekran çekiminde "ADIM n/4" etiketi + tıklanan yerin adı,
# yeni grafikler: roller, 4 adımlı yol haritası, bağlantı şeması, uygulama/klasör, mesaj maddeleri, maliyet, özet, kredi.
# Kullanım: python3 nyv5_seg.py <nyv5 kökü> <seg.py klasörü> <v2 ekran kaydı.mp4> [parça adları...]
import sys, os, json
import numpy as np
import nyv4_seg as N4
from nyv4_seg import (V2, V3, B, S, cv2, W, HH, FPS, ease, LIME, CREAM, INK, RED, GREEN, GREY, txt, put, putc, ap, chip,
                      img, box, ring, Seg, NEED, ROOT, MONO, wt, mk, REC, r169, FULL, CHAT, AREA_FULL, AREA_TALL, still, PROMPT)
import nyv5_script as scr

V4SH = N4.SH
SH = {  # v5 satır adı → (başlangıç kadrajı, bitiş kadrajı, alan); v4'teki aynı kayıt aralıklarının kadrajları
    "l6_05": V4SH["l6_02"], "l6_06": V4SH["l6_03"], "l6_07": V4SH["l6_04"], "l6_08": V4SH["l6_05"],
    "l6_09": (r169(959, 520, 1400), r169(959, 520, 1200), AREA_FULL), "l6_10": V4SH["l6_06"],
    "l6_11": V4SH["l6_07"], "l6_12": (r169(1100, 470, 1300), r169(1100, 470, 1000), AREA_FULL), "l6_13": V4SH["l6_08"],
    "l6_16": V4SH["l6_09"], "l6_17": V4SH["l6_10"],
    "l6_19": V4SH["l6_12"], "l6_28": V4SH["l6_14"], "l6_29": V4SH["l6_15"], "l6_30": V4SH["l6_16"], "l6_31": V4SH["l6_17"],
    "l6_32": ((1196, 96, 696, 840), (1210, 300, 680, 420), AREA_TALL),       # sağdaki tarayıcı: HeyGen'de açılan video
}
LINES = {l["name"]: l for l in scr.lines()}
SHOTS = {l["seg"]: l for l in LINES.values() if "rv" in l}
N4.SH, N4.LINES, N4.SHOTS = SH, LINES, SHOTS                     # nyv4_seg.shot() bu tabloları kullanır

def _privacy(rv, f, t):
    f = _p4(rv, f, t)
    if rv == "rec4" and t >= 190: N4._blur(f, 246, 302, 1212, 1664)   # "B" rozeti + "<ad> · 16 Ara 2026" satırı
    return f
_p4 = N4.privacy; N4.privacy = _privacy

def card_txt(c, x, y, w, h, a, head, lines, hc=LIME, size=36):
    putc(c, w, h, x, y, a, fill=(18, 15, 12, 250))
    put(c, txt(head, 64, hc, "Anton"), x + 40, y + 34, a)
    for k, s in enumerate(lines): put(c, txt(s, size, CREAM, "InterTight600"), x + 40, y + 140 + 58 * k, a)

# ---------------------------------------------------------------- roller
def s_roles5():
    t1 = wt("roles5", 0, "HeyGen", default=.3) - .1; t2 = wt("roles5", 0, "Claude", default=2.8) - .1
    av = img(f"{ROOT}/looks/6305.jpg", 220, 220)
    def fn(c, t):
        put(c, chip("Kim ne yapıyor?", 36), W / 2, 110, ap(t, 0), center=True)
        a = ap(t, t1); card_txt(c, 170, 220, 720, 560, a, "HeyGen", ["yüzün (avatar)", "sesin (ses klonu)", "videoyu üretiyor"], hc=CREAM, size=40)
        box(c, av, 600, 270, 220, 220, a, r=110)
        a2 = ap(t, t2); card_txt(c, 1030, 220, 720, 560, a2, "Claude", ["metni yazıyor", "ayarları yapıyor", "işi HeyGen'e gönderiyor"], size=40)
        for k, w in enumerate(["metni", "ayarları", "gönderiyor"]):
            tk = wt("roles5", 0, w, default=t2 + 1 + k) - .1
            ring(c, 1050, 342 + 58 * k, 660, 60, LIME, ap(t, tk), r=10, wd=4)
        put(c, chip("sen sadece Claude'a yazıyorsun", 36, fg=INK, bg=CREAM), W / 2, 880, ap(t, t2 + 2.5), center=True)
    Seg("roles5").run(fn)

# ---------------------------------------------------------------- 4 adım yol haritası
STEPS = [("1", "AVATAR", "fotoğraf · video · ses"), ("2", "KIYAFET", "Add Looks · 4 kredi"),
         ("3", "BAĞLANTI", "Claude → HeyGen"), ("4", "TEK MESAJ", "her video için")]
def s_road5():
    m = mk("road5"); m1 = m[1] if len(m) > 1 else 4.0
    keys = ["avatar", "kıyafet", "bağlantı", "mesajla"]
    def fn(c, t):
        put(c, chip("Toplam 4 adım", 38), W / 2, 110, ap(t, 0), center=True)
        for k, (n, h, s) in enumerate(STEPS):
            tk = wt("road5", 0, keys[k], default=1 + .6 * k) - .2; a = ap(t, min(tk, 3.5)); x = 110 + 440 * k
            once = k < 3; hi = t > m1 + .3
            dim = .45 if (hi and once and t > m1 + 3.0) else 1.0
            putc(c, 380, 380, x, 260, a * dim, fill=(18, 15, 12, 250))
            put(c, txt(n, 150, LIME if k == 3 else CREAM, "Anton"), x + 190, 360, a * dim, center=True)
            put(c, txt(h, 52, CREAM, "Anton"), x + 190, 500, a * dim, center=True)
            put(c, txt(s, 30, GREY, "InterTight600"), x + 190, 570, a * dim, center=True)
            if k < 3: put(c, txt("›", 90, GREY, "Anton"), x + 410, 400, a, center=True)
        a = ap(t, m1 + .2)
        if a > 0:
            ring(c, 96, 246, 1300, 408, CREAM, a, r=26, wd=5)
            put(c, chip("bir kere kurulur", 36, fg=INK, bg=CREAM), 746, 730, a, center=True)
        a = ap(t, wt("road5", 1, "dördüncü", default=m1 + 3) - .2)
        if a > 0:
            ring(c, 1416, 246, 408, 408, LIME, a, r=26, wd=7)
            put(c, chip("her yeni video", 36), 1620, 730, a, center=True)
    Seg("road5").run(fn)

# ---------------------------------------------------------------- bağlantı şeması
def s_bridge5():
    m = mk("bridge5"); m1 = m[1] if len(m) > 1 else 6.0
    def node(c, x, y, title, sub, a, col):
        putc(c, 440, 230, x, y, a, fill=(18, 15, 12, 250))
        put(c, txt(title, 76, col, "Anton"), x + 220, y + 90, a, center=True)
        put(c, txt(sub, 30, GREY, "InterTight600"), x + 220, y + 175, a, center=True)
    def fn(c, t):
        put(c, chip("ADIM 3/4 · BAĞLANTI ne işe yarıyor?", 36), W / 2, 110, ap(t, 0), center=True)
        node(c, 140, 330, "SEN", "mesaj yazıyorsun", ap(t, .2), CREAM)
        node(c, 740, 330, "Claude", "anlıyor · planlıyor", ap(t, wt("bridge5", 0, "Claude'u", default=.8) - .1), LIME)
        tb = wt("bridge5", 0, "HeyGen'e", default=1.6) - .1
        node(c, 1340, 330, "HeyGen", "senin hesabın", ap(t, tb), CREAM)
        for x0, t0 in [(600, .5), (1200, tb + .3)]:
            a = ap(t, t0)
            if a <= 0: continue
            L = int(120 * ease((t - t0) / .5)); cv2.line(c, (x0 + 10, 445), (x0 + 10 + L, 445), LIME, 8)
            if L > 100: cv2.fillPoly(c, [np.array([(x0 + 130, 445), (x0 + 108, 430), (x0 + 108, 460)], np.int32)], LIME)
        put(c, chip("bağlantı = Claude'un HeyGen'de iş yapabilmesi", 34, fg=INK, bg=CREAM), 1380, 630, ap(t, tb + .6), center=True)
        a = ap(t, m1 - .1)
        if a > 0:
            put(c, txt("paneli açıp tek tek tıklamak yok", 46, GREY, "InterTight800"), W / 2, 790, a, center=True)
            cv2.line(c, (int(W / 2 - 370), 792), (int(W / 2 - 370 + 740 * ease((t - m1 - .3) / .5)), 792), RED, 5)
            put(c, txt("sen yazıyorsun → Claude yapıyor", 56, LIME, "Anton"), W / 2, 880, ap(t, wt("bridge5", 1, "yazıyorsun", default=m1 + 2.5) - .1), center=True)
    Seg("bridge5").run(fn)

# ---------------------------------------------------------------- uygulama + klasör (gerçek ekran)
def s_app5():
    ic = still(REC["rec4"], 380, 0, 530, 56, 450, 168, t=9.5, rv="rec4")             # üst çubuk: sohbet / Code simgeleri
    ui = still(REC["rec4"], 800, 400, 1660, 1010, 946, 671, t=9.5, rv="rec4")        # giriş kutusu + klasör menüsü
    tc = wt("app5", 0, "Code", default=2.5) - .2; tk = wt("app5", 1, "klasör", default=5.5) - .2; tf = wt("app5", 2, "dosyaları", default=8.5) - .2
    def fn(c, t):
        put(c, chip("Claude masaüstü uygulaması", 36), W / 2, 90, ap(t, 0), center=True)
        a = ap(t, .2); box(c, ic, 110, 250, 450, 168, a, r=14)
        put(c, txt("1 · Code sekmesi", 44, CREAM, "InterTight800"), 110, 450, ap(t, tc))
        ring(c, 380, 250, 96, 168, LIME, ap(t, tc), r=14, wd=6)
        put(c, txt("sol üstteki </> simgesi", 30, GREY, "InterTight600"), 110, 515, ap(t, tc + .2))
        box(c, ui, 860, 160, 946, 671, ap(t, .4), r=14)
        put(c, txt("2 · Klasör seç", 44, CREAM, "InterTight800"), 110, 610, ap(t, tk))
        put(c, txt("giriş kutusunun altındaki menü", 30, GREY, "InterTight600"), 110, 675, ap(t, tk + .2))
        ring(c, 860 + 28, 160 + 266, 250, 50, LIME, ap(t, tk), r=10, wd=5)
        ring(c, 860 + 26, 160 + 312, 440, 360, LIME, ap(t, tk + .5), r=14, wd=4)
        put(c, chip("Claude bu klasördeki dosyaları okuyabiliyor", 36, fg=INK, bg=CREAM), W / 2, 900, ap(t, tf), center=True)
    Seg("app5").run(fn)

# ---------------------------------------------------------------- mesaj: 4 madde tek tek
def s_prompt5():
    m = mk("prompt5")
    rows = [(1, 3), (3, 5), (5, 6), (6, 7)]        # madde k → PROMPT satır aralığı
    def fn(c, t):
        put(c, chip("ADIM 4/4 · gönderdiğim mesaj (şablonu açıklamada)", 32), W / 2, 80, ap(t, .1), center=True)
        putc(c, 1700, 120 + 70 * len(PROMPT), 150, 170, 1, fill=(18, 15, 12, 250))
        cur = max([k for k in range(4) if len(m) > k + 1 and t >= m[k + 1] - .2], default=-1)
        for k, s in enumerate(PROMPT):
            on = cur < 0 or rows[cur][0] <= k < rows[cur][1] or k == 0 and cur < 0
            col = CREAM if on else GREY
            put(c, txt(s, 31, col, "InterTight600"), 190, 210 + 70 * k, ap(t, .15 + .06 * k) * (1 if on else .55))
        if cur >= 0:
            r0, r1 = rows[cur]; ring(c, 172, 190 + 70 * r0, 1660, 70 * (r1 - r0) - 6, LIME, ap(t, m[cur + 1] - .2), r=10, wd=5)
        labs = ["1 · konu + süre", "2 · avatar + ses (sadece adı)", "3 · önce krediyi sor, onay bekle", "4 · linki ver"]
        for k in range(4):
            if len(m) > k + 1:
                a = ap(t, m[k + 1] - .2); x = 150 + 430 * k
                put(c, chip(labs[k], 26, fg=INK if k == cur else CREAM, bg=LIME if k == cur else (60, 56, 50)), x, 820, a)
    Seg("prompt5").run(fn)

# ---------------------------------------------------------------- maliyet
def s_cost5():
    t1 = wt("cost5", 0, "Pro", default=3.5) - .2; t2 = wt("cost5", 0, "Turbo'da", default=4.5) - .2
    def fn(c, t):
        put(c, chip("Kredi = videonun süresi", 38), W / 2, 120, ap(t, 0), center=True)
        put(c, txt("10 saniyelik video", 56, CREAM, "InterTight800"), W / 2, 260, ap(t, .3), center=True)
        for k, (nm, v, sub, t0) in enumerate([("Avatar Pro", "6", "en doğal · benim seçimim", t1), ("Avatar Turbo", "3", "daha ucuz · daha az doğal", t2)]):
            a = ap(t, t0); x = 330 + 680 * k
            putc(c, 580, 360, x, 360, a, fill=(18, 15, 12, 250))
            put(c, txt(nm, 48, CREAM, "Anton"), x + 290, 420, a, center=True)
            put(c, txt(v, 150, LIME, "Anton"), x + 290, 560, a, center=True)
            put(c, txt("kredi · " + sub, 30, GREY, "InterTight600"), x + 290, 680, a, center=True)
        put(c, chip("bu test: 17 sn Pro → 11 kredi", 36, fg=INK, bg=CREAM), W / 2, 860, ap(t, t2 + 1.2), center=True)
    Seg("cost5").run(fn)

# ---------------------------------------------------------------- özet
def s_recap5():
    keys = ["avatarı", "kıyafeti", "bağlantıyı", "tek"]
    def fn(c, t):
        put(c, chip("Kısaca", 40), W / 2, 120, ap(t, 0), center=True)
        for k, (n, h, s) in enumerate(STEPS):
            tk = wt("recap5", 0, keys[k], default=1 + k) - .2; a = ap(t, tk); x = 110 + 440 * k
            putc(c, 380, 300, x, 280, a, fill=(18, 15, 12, 250))
            put(c, txt(n, 110, LIME if k == 3 else CREAM, "Anton"), x + 190, 360, a, center=True)
            put(c, txt(h, 46, CREAM, "Anton"), x + 190, 480, a, center=True)
        a = ap(t, wt("recap5", 0, "bir", default=3) - .1)
        if a > 0: ring(c, 96, 266, 1300, 328, CREAM, a, r=26, wd=5); put(c, chip("bir kere kur", 38, fg=INK, bg=CREAM), 746, 680, a, center=True)
        a = ap(t, wt("recap5", 1, "her", default=4.5) - .1)
        if a > 0: ring(c, 1416, 266, 408, 328, LIME, a, r=26, wd=7); put(c, chip("her video: tek mesaj", 38), 1620, 680, a, center=True)
        put(c, txt("şablonlar ve adres açıklamada ↓", 44, GREY, "InterTight800"), W / 2, 860, ap(t, wt("recap5", 1, "mesaj", default=6) + .2), center=True)
    Seg("recap5").run(fn)

# ---------------------------------------------------------------- kredi
def s_credit5():
    d = json.load(open(f"{ROOT}/credit5.json")); m = mk("credit5")
    def fn(c, t):
        put(c, chip("Bu bölümün HeyGen kredisi (ölçülen)", 36), W / 2, 130, ap(t, 0), center=True)
        for k, (nm, v) in enumerate(d["rows"]):
            a = ap(t, (m[1] if len(m) > 1 else 3) - .2 + .55 * k if k < 3 else (m[2] if len(m) > 2 else 7) - .2); y = 250 + 84 * k
            put(c, txt(nm, 40, CREAM, "InterTight600"), 420, y, a); put(c, txt(str(v), 44, LIME, "InterTight800"), 1440, y, a)
        n = int(d["total"] * ease((t - .4) / 1.2))
        put(c, txt(f"Toplam: {n} kredi", 90, LIME, "Anton"), W / 2, 700, ap(t, .4), center=True)
        put(c, chip(f"600 kredilik planın %{d['total'] / 6:.0f}'i", 36, fg=INK, bg=CREAM), W / 2, 830, ap(t, 1.8), center=True)
    Seg("credit5").run(fn)

def s_code():
    files = ["bv_kurgu.py", "nyv_split.py", "av_hizala.py", "nyv3_seg.py", "nyv4_seg.py", "nyv5_seg.py", "nyv5_script.py"]
    cnt = [(f, sum(1 for _ in open(f"{N4.HERE}/{f}", encoding="utf-8"))) for f in files]
    src = [s.rstrip() for s in open(f"{N4.HERE}/bv_kurgu.py", encoding="utf-8").read().splitlines()[:16]]
    rows = [s[:84] + ("…" if len(s) > 84 else "") for s in src]
    hl = [i for i, s in enumerate(rows) if "pop yazı" in s or "whoosh" in s]
    t2 = wt("code", 0, "programla", default=3) - .2
    def fn(c, t):
        put(c, chip("Claude'un yazdığı kurgu programı · gerçek dosyalar", 32), W / 2, 90, ap(t, .1), center=True)
        putc(c, 480, 70 + 60 * len(cnt), 80, 170, ap(t, .1), fill=(18, 15, 12, 250))
        for k, (f, n) in enumerate(cnt):
            a = ap(t, .2 + .1 * k); put(c, txt(f, 28, CREAM, MONO), 110, 200 + 60 * k, a); put(c, txt(str(n), 28, LIME, MONO), 470, 200 + 60 * k, a)
        put(c, txt(f"toplam {sum(n for _, n in cnt)} satır", 28, GREY, "InterTight800"), 110, 220 + 60 * len(cnt), ap(t, .9))
        V3.doc(c, rows, 640, 170, 1200, t, hl=hl, hl_t=[t2] * len(hl), size=22, lh=44, title="video/arac/bv_kurgu.py", a0=.3)
    Seg("code").run(fn)

NEW = {k[2:]: v for k, v in globals().items() if k.startswith("s_") and callable(v)}
ALL = dict(N4.ALL, **NEW)
if __name__ == "__main__":
    names = sys.argv[3:] or [n for n in NEED if not os.path.exists(f"{B.OUT}/{n}.mp4")]
    for n in names:
        if n in SHOTS: N4.shot(n)
        elif n in ALL and n in NEED: ALL[n]()
        else: print("atlandı:", n)
