# TCL v3: görsel parçalar (1920x1080, 30 fps). v2 araçlarını (seg.py) kullanır, v3 parçalarını ekler.
# Kullanım: python3 tcl3_seg.py <tclv klasörü> <tclv3 klasörü> <kayıt klasörü> [parça adları...]
import sys, os, json, textwrap
import numpy as np, cv2
from PIL import Image, ImageDraw
TCLV, V3, REC = sys.argv[1:4]
sys.path.insert(0, TCLV)
import seg as S
S.OUT = f"{V3}/seg"; os.makedirs(S.OUT, exist_ok=True)
F, W, HH, FPS, BG, ease = S.F, S.W, S.HH, S.FPS, S.BG, S.ease
LIME, CREAM, GOLD, INK = S.LIME, S.CREAM, S.GOLD, S.INK
NEED = json.load(open(f"{V3}/need.json"))
def need(n, extra=.6): return NEED.get(n, 6.0) + extra
HS, ES = f"{S.SRC}/higgs_site.mp4", f"{S.SRC}/eski_site.mp4"
IMG = (10, 128, 1460, 938); VID = (108, 112, 1362, 818)

# ---------------------------------------------------------------- Higgsfield: uzatılmış / döngülü
def seg_hf3(name, t0, src_dur, media, ui_hold, model, spec, credits, dur, loop=False):
    """seg_hf gibi; kaynak bitince: görselde yavaş yakınlaşma (donma yok), videoda yumuşak döngü."""
    frames = list(S.reader(HS, t0, src_dur, (1896, 960))); N = len(frames)
    full = np.array([0, 100, 1896, 960], np.float32); mr = np.array(media, np.float32)
    card = S.credit_card(model, spec, credits); wr = S.Writer(f"{S.OUT}/{name}.mp4"); zd = 1.0
    zend = int((ui_hold + zd + .1) * FPS); L = max(1, N - zend); XF = 8
    n_out = int(dur * FPS)
    for i in range(n_out):
        t = i / FPS
        if i < N: f = frames[i]
        elif loop:
            k = (i - N) % L; f = frames[zend + k]
            if k < XF:  # döngü dikişinde çapraz geçiş
                a = k / XF; f = (frames[N - XF + k].astype(np.float32) * (1 - a) + f.astype(np.float32) * a).astype(np.uint8)
        else: f = frames[-1]
        p = ease((t - ui_hold) / zd)
        r = full + (mr - full) * p
        win = np.array(S.WIN, np.float32); dst = win + (np.array([0, 0, W, HH], np.float32) - win) * p
        x0, y0, x1, y1 = [int(v) for v in r]
        sub = f[y0:y1, x0:x1]
        if p >= 1:  # tam ekranda yavaş yakınlaşma
            z = 1 + .06 * min(1, (t - ui_hold - zd) / max(1, dur - ui_hold - zd))
            h, w = sub.shape[:2]; ch, cw = int(h / z), int(w / z); sub = sub[(h - ch) // 2:(h - ch) // 2 + ch, (w - cw) // 2:(w - cw) // 2 + cw]
        c = BG.copy(); S.paste_box(c, sub, dst, radius=int(18 * (1 - p)), shadow=p < .99)
        if t < ui_hold + .2:
            chp = S.chip("Higgsfield içinden", F("InterTight800", 28))
            S.overlay_rgba(c, chp, S.WIN[0] + 4, S.WIN[1] - 8, ease(t / .3) * (1 - ease((t - ui_hold + .2) / .3)))
        a = ease((t - ui_hold - zd + .1) / .45)
        if a > 0: S.overlay_rgba(c, card, W - card.shape[1] - 30 + int(40 * (1 - a)), HH - card.shape[0] - 230, a)
        wr.write(c)
    wr.close(); print(name, "ok")

# ---------------------------------------------------------------- site kayıtları (Playwright, 1920x870)
META = json.load(open(f"{REC}/meta.json")) if os.path.exists(f"{REC}/meta.json") else {}
# Kaynağın kullanılacak azami süresi (sn): alt bilgi alanına (footer) ya da kayıt sonuna girmeden
# önce durur; gereken süre daha uzunsa kayıt yavaşlatılarak doldurulur.
SMAX = {"r_cans": 12.4, "r_shop": 10.9, "r_hasan": 7.6, "r_legal": 9.4, "r_story2": 15.2,
        "r_gift": 5.0, "r_bazaar": 4.6, "f_finder": 11.4, "f_story": 4.0}

def seg_rec(name, label, color):
    src = f"{REC}/v/{name}.webm"; t0 = META[name]["t0"] + .25; d = need(name)
    sp = min(1.0, SMAX.get(name, 1e9) / d)
    S.seg_window(name, src, t0, d, crop=(0, 0, 1920, 870), label=label, label_color=color, speed=sp)

# ---------------------------------------------------------------- kartlar
def panel(w, h, r=26, fill=(22, 17, 13, 245), outline=(255, 255, 255, 38)):
    im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([40, 52, w + 40, h + 52], r, fill=(0, 0, 0, 150))
    from PIL import ImageFilter
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(im).rounded_rectangle([40, 40, w + 40, h + 40], r, fill=fill, outline=outline, width=2)
    return im

def wrap_px(text, font, maxw):
    out = []
    for para in text.split("\n"):
        line = ""
        for w_ in para.split(" "):
            t = (line + " " + w_).strip()
            if font.getbbox(t)[2] > maxw and line: out.append(line); line = w_
            else: line = t
        out.append(line)
    return out

def seg_prompt(name, title, sub, text, t_type=(.6, None), chips=None, extra=None):
    """Sohbet kutusu: başlık + daktilo ile yazılan prompt (+ altta sıra rozetleri)."""
    dur = need(name); te = t_type[1] or dur * .72
    font = F("InterTight600", 40); lines = wrap_px(text, font, 1380); LH = 58
    bw, bh = 1500, 150 + LH * len(lines) + 40
    total = sum(len(l) for l in lines)
    wr = S.Writer(f"{S.OUT}/{name}.mp4")
    hd = S.chip(title, F("InterTight800", 40), fg=INK, bg=LIME, pad=(28, 14), radius=16)
    by = max(150, (HH - bh) // 2 - 60)
    for i in range(int(dur * FPS)):
        t = i / FPS; c = BG.copy()
        S.overlay_rgba(c, hd, (W - hd.shape[1]) / 2, by - 110, ease(t / .35))
        im = panel(bw, bh); d = ImageDraw.Draw(im)
        d.text((40 + 50, 40 + 36), sub, font=F("InterTight600", 28), fill=(170, 160, 150, 255))
        n = int(total * min(1, max(0, (t - t_type[0]) / (te - t_type[0])))); y = 40 + 100
        for ln in lines:
            k = min(len(ln), n); n -= k
            d.text((40 + 50, y), ln[:k], font=font, fill=CREAM + (255,))
            if 0 < k < len(ln) or (k == len(ln) and n == 0 and k > 0 and int(t * 2) % 2 == 0 and t < te + 1.5):
                cx = 40 + 50 + font.getbbox(ln[:k])[2] + 4; d.rectangle([cx, y + 4, cx + 4, y + 46], fill=LIME + (255,))
            y += LH
            if n <= 0 and k < len(ln): break
        S.overlay_rgba(c, np.asarray(im), (W - im.size[0]) / 2, by - 40, ease(t / .35))
        if chips:
            xs = []; ims = [S.chip(cp, F("InterTight800", 32), pad=(22, 10)) for cp, _ in chips]
            tw = sum(x.shape[1] for x in ims) - 30 * (len(ims) - 1); x = (W - tw) / 2
            for (cp, ct), ci in zip(chips, ims):
                a = ease((t - ct) / .35)
                if a > 0: S.overlay_rgba(c, ci, x, by + bh + 40 + int(20 * (1 - a)), a)
                x += ci.shape[1] - 30
        if extra: extra(c, t)
        wr.write(c)
    wr.close(); print(name, "ok")

def seg_mail(name):
    """Örnek kısa mail; sonda mail adresi nereden bulunur rozeti."""
    dur = need(name); L = json.load(open(f"{V3}/lines.json"))
    ms = [m for m in L if m["seg"] == "card_mail"]; t_mail = ms[0]["dur"] + .22; t_addr = t_mail + ms[1]["dur"] + .22
    rows = [("Kime", "marka@…  (iletişim sayfası / Instagram)"), ("Konu", "Yeni ürününüz için bir demo site")]
    body = ["Merhaba,", "", "Yeni çıkardığınız ürün için bir demo site hazırladım:", "▸  demo linki", "", "Beğenirseniz konuşalım."]
    wr = S.Writer(f"{S.OUT}/{name}.mp4"); bw, bh = 1300, 640
    hd = S.chip("Kısa mail, tek link", F("InterTight800", 40), fg=INK, bg=LIME, pad=(28, 14), radius=16)
    for i in range(int(dur * FPS)):
        t = i / FPS; c = BG.copy()
        S.overlay_rgba(c, hd, (W - hd.shape[1]) / 2, 70, ease(t / .35))
        im = panel(bw, bh, fill=(245, 240, 232, 250)); d = ImageDraw.Draw(im); x0, y0 = 40, 40
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + 70], 26, fill=(30, 24, 20, 255)); d.rectangle([x0, y0 + 40, x0 + bw, y0 + 70], fill=(30, 24, 20, 255))
        for k, col in enumerate([(237, 106, 94), (245, 191, 79), (98, 197, 84)]): d.ellipse([x0 + 28 + k * 34, y0 + 24, x0 + 50 + k * 34, y0 + 46], fill=col + (255,))
        d.text((x0 + 150, y0 + 18), "Yeni mesaj", font=F("InterTight600", 28), fill=(220, 210, 200, 255))
        y = y0 + 100
        for k, (a1, a2) in enumerate(rows):
            d.text((x0 + 50, y), a1, font=F("InterTight600", 30), fill=(120, 110, 100, 255))
            hl = k == 0 and t >= t_mail
            d.text((x0 + 180, y), a2, font=F("InterTight600", 30), fill=((40, 120, 20) if hl else (40, 32, 26)) + (255,))
            y += 56; d.line([x0 + 40, y - 10, x0 + bw - 40, y - 10], fill=(210, 200, 190, 255), width=2)
        y += 20
        nshow = int(len(body) * min(1, max(0, (t - .5) / (min(t_mail, dur) * .85))) + .999)
        for k, ln in enumerate(body[:nshow]):
            if "demo linki" in ln:
                d.rounded_rectangle([x0 + 50, y - 6, x0 + 420, y + 50], 12, fill=LIME + (255,))
                d.text((x0 + 70, y + 2), ln, font=F("InterTight800", 32), fill=INK + (255,))
            else: d.text((x0 + 50, y), ln, font=F("InterTight500", 34), fill=(40, 32, 26, 255))
            y += 58
        S.overlay_rgba(c, np.asarray(im), (W - im.size[0]) / 2, 170, ease(t / .35))
        wc = S.chip(f"{sum(len(b.split()) for b in body)} kelime", F("InterTight800", 30), fg=CREAM, bg=(30, 24, 20), pad=(20, 10), radius=12)
        S.overlay_rgba(c, wc, (W + bw) / 2 - wc.shape[1] + 10, 150, ease((t - 2.5) / .4))
        a = ease((t - t_addr + .2) / .4)
        if a > 0:
            ch = S.chip("Mail adresi: sitenin iletişim sayfası ya da Instagram profili", F("InterTight800", 34), pad=(26, 12))
            S.overlay_rgba(c, ch, (W - ch.shape[1]) / 2, 880 - 40 + int(20 * (1 - a)), a)
        wr.write(c)
    wr.close(); print(name, "ok")

def seg_netlify(name):
    """Klasörü sürükle bırak → link hazır."""
    dur = need(name); wr = S.Writer(f"{S.OUT}/{name}.mp4")
    hd = S.chip("Netlify · sürükle bırak", F("InterTight800", 40), fg=INK, bg=LIME, pad=(28, 14), radius=16)
    zx, zy, zw, zh = 460, 250, 1000, 430
    for i in range(int(dur * FPS)):
        t = i / FPS; c = BG.copy()
        S.overlay_rgba(c, hd, (W - hd.shape[1]) / 2, 90, ease(t / .35))
        ov = Image.new("RGBA", (W, HH), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        drop = ease((t - 2.4) / .5); col = tuple(int(a + (b - a) * drop) for a, b in zip((200, 190, 175), LIME))
        for k in range(0, 2 * (zw + zh), 34):  # kesikli çerçeve
            def pt(s):
                if s < zw: return zx + s, zy
                s -= zw
                if s < zh: return zx + zw, zy + s
                s -= zh
                if s < zw: return zx + zw - s, zy + zh
                return zx, zy + zh - (s - zw)
            d.line([pt(k), pt(min(k + 18, 2 * (zw + zh) - 1))], fill=col + (255,), width=5)
        msg = "Site klasörünü buraya bırakın" if drop < .5 else "Yayında"
        f2 = F("InterTight600", 40); d.text((zx + (zw - f2.getbbox(msg)[2]) / 2, zy + zh - 110), msg, font=f2, fill=col + (255,))
        # klasör: soldan gelip bölgeye düşer
        p = ease((t - .6) / 1.6); fx = int(140 + (zx + zw / 2 - 110 - 140) * p); fy = int(760 - (760 - (zy + 90)) * p - 120 * np.sin(np.pi * p))
        sc = 1 - .25 * drop
        if drop < 1:
            fw, fh = int(220 * sc), int(160 * sc); al = int(255 * (1 - drop))
            d.rounded_rectangle([fx, fy, fx + int(90 * sc), fy + 30], 8, fill=GOLD + (al,))
            d.rounded_rectangle([fx, fy + 18, fx + fw, fy + fh], 14, fill=GOLD + (al,))
            d.text((fx + 20, fy + fh - 52), "site/", font=F("JBMono", int(34 * sc)), fill=INK + (al,))
        S.overlay_rgba(c, np.asarray(ov), 0, 0)
        a = ease((t - 3.0) / .45)
        if a > 0:
            lk = S.chip("turkishcoffeladyy.netlify.app", F("JBMono", 44), fg=INK, bg=LIME, pad=(30, 16), radius=16)
            S.overlay_rgba(c, lk, (W - lk.shape[1]) / 2, zy + 150 + int(20 * (1 - a)), a)
            s2 = S.chip("Ücretsiz · birkaç saniye", F("InterTight600", 30), fg=CREAM, bg=(30, 24, 20), pad=(20, 10), radius=12)
            S.overlay_rgba(c, s2, (W - s2.shape[1]) / 2, zy + zh + 50, ease((t - 3.5) / .4))
        wr.write(c)
    wr.close(); print(name, "ok")

STEPS = [("Firma belirle", "Yeni ürünü olan ama ürün sayfası olmayan marka"),
         ("Claude'a referans ver", "Firmanın sitesi + bu site (linki açıklamada)"),
         ("Görseller Higgsfield'da", "Firmanın kendi ürün fotoğrafıyla"),
         ("Teklif değil, demo", "Kısa mail + tek link"),
         ("\"Komple değiştir\" = ilgileniyor", "Bozulma, devam et")]
def seg_steps(name, cur):
    dur = need(name); wr = S.Writer(f"{S.OUT}/{name}.mp4")
    hd = S.chip("Siz nasıl yaparsınız? · 5 adım", F("InterTight800", 44), fg=INK, bg=LIME, pad=(30, 16), radius=16)
    for i in range(int(dur * FPS)):
        t = i / FPS; c = BG.copy()
        S.overlay_rgba(c, hd, (W - hd.shape[1]) / 2, 60, 1.0)
        for k, (a1, a2) in enumerate(STEPS):
            on = k == cur; done = k < cur
            if k > cur: alpha = .28
            elif on: alpha = ease(t / .4) * .72 + .28
            else: alpha = .55
            im = Image.new("RGBA", (1440, 132), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle([0, 0, 1439, 131], 22, fill=(255, 255, 255, 26 if on else 12), outline=(LIME + (200,)) if on else (255, 255, 255, 30), width=3 if on else 2)
            d.text((40, 6), str(k + 1), font=F("Anton", 96), fill=(LIME if (on or done) else CREAM) + (255,))
            d.text((150, 22), a1, font=F("InterTight800", 44), fill=CREAM + (255,))
            d.text((150, 80), a2, font=F("InterTight500", 30), fill=(190, 180, 165, 255))
            if done: d.text((1370, 34), "✓", font=F("InterTight800", 54), fill=LIME + (255,))
            dx = int(30 * (1 - ease(t / .4))) if on else 0
            S.overlay_rgba(c, np.asarray(im), (W - 1440) / 2 + dx, 180 + k * 150, alpha)
        wr.write(c)
    wr.close(); print(name, "ok")

def models_reveal():
    L = json.load(open(f"{V3}/lines.json")); ms = [m for m in L if m["seg"] == "models"]
    s = [0]
    for m in ms: s.append(s[-1] + m["dur"] + .22)
    return (s[1] + .1, s[1] + ms[1]["dur"] * .55, s[2] + .1, s[3] + .1, s[3] + ms[3]["dur"] * .4, s[3] + ms[3]["dur"] * .7)

def seg_models3(name):
    """v2 model kartı, adet sütunu olmadan (toplam sayı ima edilmesin)."""
    rows = [("Nano Banana 2 / 2.1", "Ürün görselleri"), ("GPT Image 2.6", "Arka plan, İstanbul manzarası"),
            ("Seedream 5.5", "Küçük düzeltmeler (Türkçe komut)"), ("Kling 3.0", "Ürün videoları"),
            ("Magi 2", "Ürün videoları (deneme)"), ("Higgsfield Isekai", "Tek parça geçiş videosu")]
    rv = models_reveal(); dur = need(name); wr = S.Writer(f"{S.OUT}/{name}.mp4")
    hd = S.chip("Higgsfield'da hangi model, ne için?", F("InterTight800", 44), fg=INK, bg=LIME, pad=(30, 16), radius=16)
    for i in range(int(dur * FPS)):
        t = i / FPS; c = BG.copy(); S.overlay_rgba(c, hd, (W - hd.shape[1]) / 2, 60, ease(t / .4))
        for k, (m, use) in enumerate(rows):
            a = ease((t - rv[k]) / .4)
            if a <= 0: continue
            im = Image.new("RGBA", (1500, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle([0, 0, 1499, 95], 18, fill=(255, 255, 255, 18), outline=(255, 255, 255, 30), width=2)
            d.text((34, 22), m, font=F("InterTight800", 40), fill=(LIME if k in (0, 3) else CREAM) + (255,))
            d.text((640, 30), use, font=F("InterTight500", 32), fill=(215, 205, 190, 255))
            S.overlay_rgba(c, np.asarray(im), (W - 1500) / 2 + int(40 * (1 - a)), 190 + k * 112, a)
        wr.write(c)
    wr.close(); print(name, "ok")

PROMPT = ("bir el kahve paketinin en üst kısmından düzgün şekilde kahve paketini açsın ve sonra kamera kahve paketinin "
          "içini göstersin bir el kahve kaşığı ile içinden bir kaşık kahve alsın ve ürünün sol taraf önüne masaya döksün")
JOBS = {
    "hf1_nanobanana": lambda: seg_hf3("hf1_nanobanana", 13.0, 12.0, IMG, 3.0, "Nano Banana 2.1", "Görsel · 2K · 2 referans", 2, need("hf1_nanobanana")),
    "hf2_kling": lambda: seg_hf3("hf2_kling", 30.0, 8.0, VID, 1.6, "Kling 3.0", "Video · Pro · 8 sn · 1080p · sesli", 20, need("hf2_kling"), loop=True),
    "hf3_seedream": lambda: seg_hf3("hf3_seedream", 45.6, 5.4, IMG, 2.4, "Seedream 5.5", "Görsel · 1K · Türkçe komut", 1, need("hf3_seedream")),
    "hf4_isekai": lambda: seg_hf3("hf4_isekai", 80.2, 6.85, VID, 2.2, "Higgsfield Isekai", "Video · 10 sn · 1080p · 4 referans", 25, need("hf4_isekai")),
    "hf_sum": lambda: S.seg_sum("hf_sum", need("hf_sum")),
    "hf_plan": lambda: S.seg_plan("hf_plan", need("hf_plan")),
    "models": lambda: seg_models3("models"),
    "three": lambda: S.seg_three("three", need("three")),
    "old_hero": lambda: S.seg_window("old_hero", ES, 0.0, min(12.6, need("old_hero")), crop=(0, 0, 1894, 862), label="Şu anki site", label_color=(220, 70, 70)),
    "old_shop": lambda: S.seg_window("old_shop", ES, 24.0, need("old_shop"), crop=(0, 0, 1894, 862), label="Şu anki site", label_color=(220, 70, 70)),
    "first_domes": lambda: S.seg_window("first_domes", HS, 155.95, need("first_domes"), label="İlk site"),
    "first_quiz": lambda: S.seg_window("first_quiz", HS, 165.0, need("first_quiz"), label="İlk site"),
    "first_detail": lambda: S.seg_window("first_detail", HS, 177.0, need("first_detail"), label="İlk site"),
    "ba_dark_light": lambda: S.seg_before_after("ba_dark_light", HS, 155.95, HS, 89.6),
    "ba_shop": lambda: S.seg_before_after("ba_shop", HS, 177.0, HS, 116.0),
    "new_flavor": lambda: S.seg_window("new_flavor", HS, 102.65, need("new_flavor"), label="Yeni site", label_color=LIME),
    "new_shop": lambda: S.seg_window("new_shop", HS, 111.2, need("new_shop"), label="Yeni site", label_color=LIME),
    "new_allprod": lambda: S.seg_window("new_allprod", HS, 134.0, min(7.9, need("new_allprod")), label="Yeni site", label_color=LIME),
    "phone_film": lambda: S.seg_phone("phone_film", 0.0, need("phone_film")),
    "phone_flavor": lambda: S.seg_phone("phone_flavor", 30.0, need("phone_flavor")),
    "phone_side": lambda: S.seg_phone("phone_side", 2.0, need("phone_side"), side=(HS, 91.5, (0, 100, 1896, 960), "Masaüstü")),
    "phone_shop": lambda: S.seg_phone("phone_shop", 38.5, need("phone_shop")),
    "card_prompt": lambda: seg_prompt("card_prompt", "Benim yazdığım gerçek prompt", "Higgsfield · video promptu (Türkçe)", PROMPT, (2.9, 10.2),
                                      chips=[("1 · aç", 5.3), ("2 · içini göster", 6.6), ("3 · kaşıkla al", 8.6), ("4 · masaya dök", 10.0)]),
    "card_find": lambda: seg_prompt("card_find", "Firmayı Claude bulsun", "Claude'a yazın", "Yeni ürün çıkaran markaları bul. Sitelerinde bu yeni ürünün sayfası var mı, bak.", (.8, 4.6)),
    "card_claude": lambda: seg_prompt("card_claude", "Örnek prompt", "Claude'a yazın",
                                      "Bu markanın sitesi: marka-sitesi.com\nYeni ürünü: …\nReferans sitem: turkishcoffeladyy.netlify.app\n"
                                      "Bu ürün için telefonda da düzgün çalışan bir tanıtım sitesi yap. Ürünleri ve metinleri kendi sitelerinden al.", (1.4, 9.4)),
    "card_netlify": lambda: seg_netlify("card_netlify"),
    "card_mail": lambda: seg_mail("card_mail"),
}
for k in range(5): JOBS[f"steps{k + 1}"] = (lambda k=k: seg_steps(f"steps{k + 1}", k))
for n in ["r_hero", "r_steps", "r_cans", "r_story", "r_story2", "r_shop", "r_pbold", "r_bag", "r_can", "r_bundle", "r_gift",
          "r_bazaar", "r_hasan", "r_film", "r_tr", "r_legal"]:
    JOBS[n] = (lambda n=n: seg_rec(n, "Yeni site", LIME))
for n in ["f_home", "f_finder", "f_story"]:
    JOBS[n] = (lambda n=n: seg_rec(n, "İlk site", GOLD))

if __name__ == "__main__":
    want = sys.argv[4:] or list(JOBS)
    for k in want: JOBS[k]()
