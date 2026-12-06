# ===================== TCL 2: müşteri geri döndü, sıfırdan, 30.000 TL =====================
# render_tcl.py içinde "ses efekti işaretleri" bölümünden hemen önce çalışır; önceki tanımları ezer.
def _at(r, i): return first_t(r, lambda v, i=i: v is not None and v >= i)
def _mul(st, a): return None if (st is None or a <= .01) else (st[0] * a, st[1], st[2], st[3])
def _fade(t, a, b): return 1.0 if a is None else 1 - eio(prog(t, a, b))

def sc_three(c, t, r, x, y, st, b):
    items = [("mail", "Demo ve mail"), ("repeat", "Neden sıfırdan?"), ("clock", "Teslim yarışı")]
    b2 = r["beats"][1] if len(r["beats"]) > 1 else None
    for k, (ic, s_) in enumerate(items):
        tk = (b2["t"] + b2["d"] * (.02, .38, .72)[k]) if b2 else r["t0"] + .4 + k * 1.3
        node(c, t, tk, x - 560 + k * 560, y + 20, 92, ic, ORANGE if k != 1 else NAVY, s_, lsize=34)

TALKS = {
 0: [("user", ["Yeni ürün çıkaran ama sitesi", "bunu anlatmayan markalar bul."]),
     ("ai", ["Turkish Coffee Lady: kutuda buzlu", "Türk kahvesi duyurmuşlar. 5 tat, 5 şehir."]),
     ("ai", ["Sitelerinde bu kutuları tanıtan", "bir sayfa yok."])],
 1: [("user", ["Bu siteyi markanın Shopify", "mağazasına tema olarak koyalım."]),
     ("ai", ["Shopify tek klasör istiyor, tema", "sınırı 50 MB. Bizde yüzlerce dosya var."]),
     ("ai", ["Dönüştürücü yazdım: site → Shopify", "teması. Videolar ayrı yüklenecek."])],
}
MAIL = ["Merhaba, yeni buzlu Türk kahvesi serinizi gördüm.", "Bu kutulara yakışan bir lansman sitesi hazırladım.", "Link aşağıda, bakmanızı çok isterim."]

def sc_inbox(c, t, r, x, y, st, b):
    w, h = 1300, 520; wx, wy = x - w / 2, y - 250
    t2 = r["beats"][1]["t"] if len(r["beats"]) > 1 else None
    with fx(c, st, x, y + 10, (wx - 30, wy - 30, wx + w + 30, wy + h + 30)):
        card(c, wx, wy, w, h, 28, sh=.14)
        icon(c, "mail", wx + 58, wy + 52, 34, NAVY, sw=2.2); text(c, "Gelen kutusu", wx + 96, wy + 64, "b", 32, INK)
        q = eback(prog(t, r["t0"] + .6, r["t0"] + 1.0))
        if q > 0:
            pw = tw("1 yeni ileti", "b", 24) + 44
            c.save(); c.translate(wx + w - 40 - pw / 2, wy + 52); c.scale(q, q)
            rrect(c, -pw / 2, -24, pw, 48, 24, ORANGE); text(c, "1 yeni ileti", 0, 9, "b", 24, "#FFFFFF", align="center"); c.restore()
        c.drawLine(wx, wy + 104, wx + w, wy + 104, paint("#EFEBE4", 1, 2, cap=False))
        rows = [(True, "Turkish Coffee Lady", "Re: Yeni kutularınız için lansman sitesi", "şimdi"),
                (False, "Netlify", "Siteniz yayında", "dün"), (False, "Takvim", "Haftalık özet", "pzt")]
        for i, (new, who, subj, when) in enumerate(rows):
            yy = wy + 120 + i * 128
            ps = appear(t, r["t0"] + .35, .45, rise=22) if new else (1.0, 0.0, 0.0, 1.0)
            if not ps: continue
            with fx(c, ps, x, yy + 60, (wx, yy, wx + w, yy + 124)):
                if new: rrect(c, wx + 16, yy + 6, w - 32, 112, 18, "#FFF4EA")
                c.drawCircle(wx + 56, yy + 62, 9, paint(ORANGE if new else "#E2DDD3"))
                text(c, who, wx + 90, yy + 52, "b" if new else "s", 30, INK if new else MUTED)
                text(c, subj, wx + 90, yy + 92, "s" if new else "m", 25, INK if new else MUTED)
                for j, bw in enumerate((360, 250)):   # içerik gösterilmez: gri çubuklar
                    rrect(c, wx + 640 + j * 380, yy + 76, bw, 18, 9, "#E9E4DB" if new else "#F1EEE8")
                text(c, when, wx + w - 50, yy + 52, "m", 22, MUTED, align="right")
    if t2 is not None:
        ps = appear(t, t2 + .25, .45)
        if ps:
            with fx(c, ps, x, y + 360, (x - 360, y + 310, x + 360, y + 410)): chip(c, x, y + 360, "Görüşme ayarlandı", "clock", "#2BB673", 30)

def sc_date(c, t, r, x, y, st, b):
    cx, cy = x - 420, y + 70
    with fx(c, st, cx, cy, (cx - 300, cy - 300, cx + 300, cy + 300)):
        card(c, cx - 250, cy - 260, 500, 520, 34, sh=.18)
        rrect(c, cx - 250, cy - 260, 500, 120, 34, ORANGE); rrect(c, cx - 250, cy - 190, 500, 50, 0, ORANGE)
        text(c, "ARALIK", cx, cy - 178, "b", 46, "#FFFFFF", align="center", track=4)
        s = eback(prog(t, r["t0"] + .3, r["t0"] + .8))
        c.save(); c.translate(cx, cy + 60); c.scale(s, s); text(c, "5", 0, 100, "b", 300, INK, align="center"); c.restore()
    ps = appear(t, r["t0"] + .6, .5)
    if ps:
        with fx(c, ps, x + 330, y + 40, (x - 40, y - 140, x + 760, y + 300)):
            text(c, "Dünya Türk", x - 20, y - 20, "b", 76, INK); text(c, "Kahvesi Günü", x - 20, y + 70, "i", 84, ORANGE_T)
            text(c, "Site o güne hazır olmalı", x - 20, y + 150, "m", 32, MUTED)
            q = eio(prog(t, r["t0"] + 1.2, r["t1"]))
            rrect(c, x - 20, y + 200, 640, 16, 8, "#E2DDD3"); rrect(c, x - 20, y + 200, 640 * q, 16, 8, ORANGE)
            icon(c, "clock", x + 650, y + 208, 34, ORANGE, sw=2.4)

KF = [("kf_1-gunduz-cami-galata-paket.jpg", "Kapalı paket"), ("kf_2-paket-acik-kasik.jpg", "Açık paket + kaşık"), ("kf_3-bitis-kutu-taze.jpg", "Kutu")]
def sc_frames(c, t, r, x, y, st, b):
    t1, t2 = _at(r, 1), _at(r, 2)
    a0 = _fade(t, t1, (t1 or 0) + .4)
    if a0 > .01:
        with fx(c, st, x, y + 60, (x - 520, y - 120, x + 520, y + 240)):
            card(c, x - 480, y - 80, 960, 280, 30, a=a0, sh=.14 * a0)
            icon(c, "film", x - 330, y + 60, 90, NAVY, a=a0, sw=2.2)
            text(c, "Tek seferde video", x - 240, y + 80, "b", 54, INK, a0)
            q = eback(prog(t, r["t0"] + 1.4, r["t0"] + 1.8))
            if q > 0:
                c.save(); c.translate(x + 390, y + 60); c.scale(q, q)
                c.drawCircle(0, 0, 58, paint("#E5484D", a0)); icon(c, "x", 0, 0, 62, "#FFFFFF", a=a0, sw=3.2); c.restore()
    if t1 is None: return
    cw, ch = 500, 281
    for i, (img, lab) in enumerate(KF):
        ps = appear(t, t1 + .3 + i * .55, .5, rise=24)
        if not ps: continue
        xx = x - 600 + i * 600
        with fx(c, ps, xx, y + 80, (xx - cw / 2 - 20, y - 100, xx + cw / 2 + 20, y + 320)):
            shadow(c, xx - cw / 2, y + 80 - ch / 2, cw, ch, 20, .22, 26, 12)
            draw_img(c, P(img), xx - cw / 2, y + 80 - ch / 2, cw, ch, 20, maxw=900)
            text(c, lab, xx, y + 80 + ch / 2 + 50, "s", 30, INK, align="center")
            rrect(c, xx - cw / 2 + 16, y + 80 - ch / 2 + 16, 54, 40, 12, NAVY, .9); text(c, str(i + 1), xx - cw / 2 + 43, y + 80 - ch / 2 + 46, "b", 26, "#FFFFFF", align="center")
    if t2 is None: return
    for j in range(2):
        q = eio(prog(t, t2 + .3 + j * .7, t2 + .9 + j * .7))
        if q <= 0: continue
        ax0 = x - 600 + j * 600 + cw / 2 - 30; ax1 = ax0 + (600 - cw + 60) * q; ay = y + 80
        p_ = paint(ORANGE, 1, 7); c.drawLine(ax0, ay, ax1, ay, p_)
        if q > .9:
            pth = skia.Path(); pth.moveTo(ax1 + 14, ay); pth.lineTo(ax1 - 10, ay - 16); pth.lineTo(ax1 - 10, ay + 16); pth.close(); c.drawPath(pth, paint(ORANGE))
        ps = appear(t, t2 + .7 + j * .7, .4)
        if ps:
            mx = (ax0 + ax0 + 600 - cw + 60) / 2
            with fx(c, ps, mx, ay - 190, (mx - 200, ay - 250, mx + 200, ay - 130)): chip(c, mx, ay - 190, "hareket", "film", ORANGE, 24)
    for j, (s, i) in enumerate((("başlangıç", 0), ("bitiş", 2))):
        ps = appear(t, t2 + .2 + j * 1.2, .4)
        if ps:
            xx = x - 600 + i * 600
            with fx(c, ps, xx, y - 120, (xx - 200, y - 170, xx + 200, y - 70)): chip(c, xx, y - 120, s, "pin", NAVY, 26, dark=True)

def sc_hflink(c, t, r, x, y, st, b):
    w, h = 1260, 560; wx, wy = x - w / 2, y - 250
    with fx(c, st, x, y, (wx - 30, wy - 30, wx + w + 30, wy + h + 30)):
        card(c, wx, wy, w, h, 28, sh=.14)
        text(c, "AÇIKLAMA", wx + 50, wy + 70, "b", 26, ORANGE_T, track=2)
        text(c, "Bu videoda kullandıklarım:", wx + 50, wy + 132, "s", 32, INK)
        rows = [("sparkle", "Claude", "yazılım ve kod"), ("film", "Higgsfield", "açılış videosu · ortaklık linki"), ("msg", "ElevenLabs", "seslendirme · ortaklık linki")]
        for i, (ic, a_, s_) in enumerate(rows):
            ps = appear(t, r["t0"] + .4 + i * .5, .45)
            if not ps: continue
            yy = wy + 200 + i * 104
            hi = i == (2 if len(r["beats"]) > 2 and t >= r["beats"][2]["t"] - .05 else 1)
            with fx(c, ps, x, yy + 40, (wx, yy - 10, wx + w, yy + 96)):
                rrect(c, wx + 36, yy, w - 72, 88, 22, "#FFF4EA" if hi else SOFT)
                if hi: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(wx + 36, yy, w - 72, 88), 22, 22), paint(ORANGE, 1, 3))
                c.drawCircle(wx + 92, yy + 44, 28, paint(ORANGE if hi else NAVY)); icon(c, ic, wx + 92, yy + 44, 30)
                text(c, a_, wx + 140, yy + 56, "b", 34, INK); text(c, s_, wx + 150 + tw(a_, "b", 34), yy + 56, "m", 28, MUTED)
                if hi: icon(c, "link", wx + w - 100, yy + 44, 34, ORANGE, sw=2.4)
    ps = appear(t, r["t0"] + 1.6, .45)
    if ps:
        bob = 10 * math.sin(t * 4)
        with fx(c, ps, x, y + 380, (x - 520, y + 320, x + 520, y + 450)):
            chip(c, x, y + 380 + bob, "Linkler açıklamada", "link", ORANGE, 30)

KUTU = "kutu_on.png"
def sc_shopify(c, t, r, x, y, st, b):
    k = param_at(r, t); T = [_at(r, i) for i in range(4)]
    lx, ly, lw, lh = x - 840, y - 270, 860, 720
    with fx(c, st, lx + lw / 2, ly + lh / 2, (lx - 30, ly - 30, lx + lw + 30, ly + lh + 30)):
        card(c, lx, ly, lw, lh, 26, sh=.14)
        c.drawCircle(lx + 46, ly + 48, 12, paint("#2BB673")); text(c, "Mağaza paneli · Ürün", lx + 72, ly + 58, "b", 28, INK)
        c.drawLine(lx, ly + 92, lx + lw, ly + 92, paint("#EFEBE4", 1, 2, cap=False))
        rrect(c, lx + 40, ly + 120, 220, 260, 20, SOFT); draw_img(c, P(KUTU), lx + 50, ly + 130, 200, 240, 12, fit="contain", maxw=500)
        for i, (lab, val) in enumerate((("Başlık", "Bold Istanbul"), ("Fiyat", "$21.99"), ("Stok", "48 adet"))):
            yy = ly + 150 + i * 84
            text(c, lab, lx + 300, yy, "m", 22, MUTED); text(c, val, lx + 300, yy + 40, "b", 32, INK)
            if i and T[1] is not None and t >= T[1]:
                q = eback(prog(t, T[1] + .3 + i * .3, T[1] + .6 + i * .3))
                if q > 0:
                    c.save(); c.translate(lx + lw - 90, yy + 26); c.scale(q, q); c.rotate((t * 120) % 360)
                    icon(c, "repeat", 0, 0, 34, "#2BB673", sw=2.4); c.restore()
        text(c, "Etiketler", lx + 40, ly + 440, "m", 22, MUTED)
        rrect(c, lx + 40, ly + 456, lw - 80, 70, 16, SOFT)
        if T[2] is not None and t >= T[2]:
            n = int(4 * prog(t, T[2] + .4, T[2] + 1.0)); s_ = "site"[:n]
            if n < 4: text(c, s_ + ("|" if int(t * 3) % 2 else ""), lx + 64, ly + 502, "s", 28, INK)
            else:
                q = eback(prog(t, T[2] + 1.0, T[2] + 1.3)); ww = tw("site", "b", 26) + 48
                c.save(); c.translate(lx + 64 + ww / 2, ly + 491); c.scale(q, q)
                rrect(c, -ww / 2, -24, ww, 48, 24, NAVY); text(c, "site", 0, 9, "b", 26, "#FFFFFF", align="center"); c.restore()
        text(c, "Etiket görseli (3D)", lx + 40, ly + 580, "m", 22, MUTED)
        rrect(c, lx + 40, ly + 598, lw - 80, 90, 16, SOFT)
        if T[3] is not None and t >= T[3]:
            q = eio(prog(t, T[3] + .3, T[3] + 1.4))
            rrect(c, lx + 60, ly + 660, (lw - 120) * q, 10, 5, ORANGE)
            text(c, "etiket.png", lx + 60, ly + 640, "s", 24, INK)
    # sağ: o anki anlam
    rx = x + 420; ry = y + 60
    modes = [("zip", "Tema: 14 MB", "Sınır 50 MB · videolar ayrı"), ("repeat", "Fiyat + stok canlı", "Mağazada değişir, sitede değişir"),
             ("tag", "Etiket: site", "Kendi bölümü, kendi sayfası"), ("cube", "Görsel → 3D kutu", "Etikete kendiliğinden sarılır")]
    for i, (ic, h1, h2) in enumerate(modes):
        if T[i] is None: continue
        a_in = T[i]; a_out = T[i + 1] if i + 1 < 4 else None
        ps = appear(t, a_in + .2, .45, a_out, .3)
        if not ps: continue
        with fx(c, ps, rx, ry, (rx - 380, ry - 300, rx + 380, ry + 340)):
            c.drawCircle(rx, ry - 160, 80, paint(ORANGE if i % 2 == 0 else NAVY)); icon(c, ic, rx, ry - 160, 80)
            text(c, h1, rx, ry - 20, "b", 50, INK, align="center"); text(c, h2, rx, ry + 34, "m", 30, MUTED, align="center")
            if i == 0:
                q = eio(prog(t, a_in + .5, a_in + 1.5))
                rrect(c, rx - 300, ry + 90, 600, 26, 13, "#E2DDD3"); rrect(c, rx - 300, ry + 90, 600 * 14 / 50 * q, 26, 13, "#2BB673")
                text(c, "14 MB", rx - 300 + 600 * 14 / 50 * q + 12, ry + 112, "b", 24, INK); text(c, "50 MB", rx + 300, ry + 160, "m", 22, MUTED, align="right")
            if i == 3:
                draw_img(c, P(KUTU), rx - 90, ry + 70, 180, 230, 0, fit="contain", maxw=500)

def sc_checkout(c, t, r, x, y, st, b):
    T1, T2 = _at(r, 1), _at(r, 2)
    a0 = _fade(t, T1, (T1 or 0) + .35)
    if a0 > .01:
        w, h = 1100, 520; wx, wy = x - w / 2, y - 220
        with fx(c, _mul(st, a0), x, y + 40, (wx - 30, wy - 30, wx + w + 30, wy + h + 30)):
            card(c, wx, wy, w, h, 28, sh=.14)
            icon(c, "bag", wx + 60, wy + 56, 34, NAVY, sw=2.2); text(c, "Sepet", wx + 98, wy + 68, "b", 32, INK)
            c.drawLine(wx, wy + 104, wx + w, wy + 104, paint("#EFEBE4", 1, 2, cap=False))
            rrect(c, wx + 40, wy + 140, 120, 120, 18, SOFT); icon(c, "bulb", wx + 100, wy + 200, 64, NAVY, sw=2)
            text(c, "Lamba", wx + 190, wy + 192, "b", 36, INK); text(c, "1 adet", wx + 190, wy + 236, "m", 26, MUTED)
            q = prog(t, r["t0"] + 2.2, r["t0"] + 2.5)
            rrect(c, wx + w - 380, wy + 380, 340, 84, 42, ORANGE if q < 1 else NAVY)
            text(c, "Ödemeye geç", wx + w - 210, wy + 433, "b", 30, "#FFFFFF", align="center")
            cursor(c, t, [(r["t0"] + .8, wx + w + 140, wy + 640), (r["t0"] + 2.0, wx + w - 200, wy + 425), (r["t0"] + 2.8, wx + w - 180, wy + 440)], clicks=[r["t0"] + 2.2], t_out=r["t0"] + 3.2)
    if T1 is not None and t >= T1:
        a1 = _fade(t, T2, (T2 or 0) + .35)
        if a1 > .01:
            ps = _mul(appear(t, T1, .45), a1)
            w, h = 1300, 560; wx, wy = x - w / 2, y - 230
            with fx(c, ps, x, y + 50, (wx - 30, wy - 30, wx + w + 30, wy + h + 30)):
                card(c, wx, wy, w, h, 24, color="#FFFFFF", sh=.18)
                rrect(c, wx, wy, w, 56, 24, SOFT); rrect(c, wx, wy + 30, w, 26, 0, SOFT)
                for i, col in enumerate(("#FF5F57", "#FEBC2E", "#28C840")): c.drawCircle(wx + 32 + i * 24, wy + 28, 7, paint(col))
                text(c, "checkout", wx + w / 2, wy + 36, "m", 20, MUTED, align="center")
                q = eback(prog(t, T1 + .2, T1 + .55))
                c.save(); c.translate(x, wy + 200); c.scale(q, q); c.drawCircle(0, 0, 62, paint("#E5484D")); icon(c, "x", 0, 0, 64, "#FFFFFF", sw=3.2); c.restore()
                text(c, "Link no longer exists", x, wy + 370, "b", 66, INK, align="center")
                b2 = [bb for bb in r["beats"] if len(bb["vis"]) > 1 and bb["vis"][1] == 1]
                if len(b2) > 1:
                    pc = appear(t, b2[1]["t"] + .6, .4)
                    if pc:
                        with fx(c, pc, x, wy + 470, (x - 360, wy + 420, x + 360, wy + 520)): chip(c, x, wy + 470, "Silinen ürün: lamba", "bulb", "#E5484D", 28)
    if T2 is not None and t >= T2:
        ps = appear(t, T2, .45)
        cx = x - 330
        with fx(c, ps, cx, y + 60, (cx - 330, y - 260, cx + 330, y + 400)):
            card(c, cx - 300, y - 230, 600, 620, 30, sh=.16)
            rrect(c, cx - 260, y - 190, 520, 330, 22, SOFT); draw_img(c, P(KUTU), cx - 120, y - 180, 240, 310, 0, fit="contain", maxw=500)
            text(c, "Stoğu biten ürün", cx - 260, y + 200, "b", 34, INK)
            rrect(c, cx - 260, y + 250, 520, 84, 42, "#D9D5CD"); text(c, "Tükendi", cx, y + 303, "b", 32, "#7A7468", align="center")
        for j, (ic, s_, col) in enumerate((("check", "Silinen ürün siteden kalktı", "#2BB673"), ("repeat", "Her açılışta mağaza kontrolü", NAVY))):
            pc = appear(t, T2 + .6 + j * .5, .45)
            if pc:
                yy = y - 20 + j * 140
                with fx(c, pc, x + 440, yy, (x + 60, yy - 60, x + 860, yy + 60)): chip(c, x + 440, yy, s_, ic, col, 28)

def sc_money(c, t, r, x, y, st, b):
    n = int(round(30000 * eio(prog(t, r["t0"] + .5, r["t0"] + 2.0)) / 100) * 100)
    s = f"{n:,}".replace(",", ".") + " TL"
    with fx(c, st, x, y + 60, (x - 900, y - 200, x + 900, y + 260)):
        g = paint(ORANGE, .18); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 120)); c.drawCircle(x, y + 40, 360, g)
        text(c, s, x, y + 120, "b", 230, INK, align="center", track=-4)
        text(c, "bu sitenin satış fiyatı", x, y + 200, "i", 52, ORANGE_T, align="center")
    b2 = r["beats"][1] if len(r["beats"]) > 1 else None
    if b2:
        for k, (ic, s_) in enumerate((("cube", "İşin kapsamı"), ("tag", "Marka"), ("star", "Senin deneyimin"))):
            ps = appear(t, b2["t"] + b2["d"] * .45 + k * .35, .45)
            if ps:
                xx = x - 520 + k * 520
                with fx(c, ps, xx, y + 340, (xx - 260, y + 290, xx + 260, y + 390)): chip(c, xx, y + 340, s_, ic, ORANGE if k != 1 else NAVY, 30)

RECAP = [("search", "Buldu"), ("cube", "Demo"), ("mail", "Mail"), ("users", "Dinle"), ("repeat", "Sıfırdan"), ("bag", "Bağla")]
def sc_recap(c, t, r, x, y, st, b):
    T1, T2 = _at(r, 1), _at(r, 2)
    for i, (ic, s_) in enumerate(RECAP):
        base = T1 if i < 3 else T2
        if base is None: continue
        bb = next(bb for bb in r["beats"] if len(bb["vis"]) > 1 and bb["vis"][1] == (1 if i < 3 else 2))
        tk = base + bb["d"] * (i % 3) * .3
        xx = x - 750 + i * 300
        if i:
            q = eio(prog(t, tk - .3, tk))
            if q > 0: c.drawLine(xx - 300 + 80, y + 40, xx - 300 + 80 + 140 * q, y + 40, paint(LINE, 1, 4))
        node(c, t, tk, xx, y + 40, 76, ic, ORANGE if i < 3 else NAVY, s_, lsize=32)

def sc_comment2(c, t, r, x, y, st, b):
    with fx(c, st, x, y + 40, (x - 620, y - 220, x + 620, y + 300)):
        card(c, x - 600, y - 200, 1200, 420, 30)
        c.drawCircle(x - 510, y - 110, 44, paint("#E2DDD3")); text(c, "İ", x - 510, y - 94, "b", 40, NAVY, align="center")
        text(c, "@izleyici", x - 450, y - 118, "b", 28, INK); text(c, "· şimdi", x - 450 + tw("@izleyici", "b", 28) + 12, y - 118, "m", 24, MUTED)
        s1 = "Bir de parfüm markası için yap!"; n = int(len(s1) * prog(t, r["t0"] + .6, r["t0"] + 2.2))
        text(c, s1[:n], x - 450, y - 60, "m", 36, INK)
        icon(c, "thumb", x - 430, y + 60, 40, NAVY, sw=2.2); text(c, "128", x - 395, y + 72, "s", 26, MUTED)
        rrect(c, x - 290, y + 30, 160, 60, 30, SOFT); text(c, "Yanıtla", x - 210, y + 70, "s", 24, INK, align="center")

BUGS.update({20: ("x", "Ödeme sayfası", "Link no longer exists", "r"), 21: ("check", "Çözüm", "Site her açılışta mağazayı kontrol ediyor", "g"),
             22: ("x", "1. deneme", "Kaşık kahveyi geri pakete döktü", "r"), 24: ("x", "Sonraki denemeler", "Fincan kayboldu · paket kendiliğinden kapandı", "r")})
LISTS.update({
 "istek": ("Müşterinin istekleri", [("film", "Sinematik açılış videosu"), ("cube", "3D ürünler, mağazaya bağlı"), ("store", "Kahve, kitap, çarşı, sanat, yılbaşı"),
           ("star", "Yıl dönümü öne çıksın"), ("lock", "Yasal sayfalar + harita"), ("bag", "Hepsi Shopify'ın içinde")]),
 "sen": ("Müşteri geri dönünce", [("users", "Anlatma, dinle"), ("table", "İstekleri tek listeye yaz"), ("search", "Mevcut sistemini sor"),
         ("repeat", "Gerekirse sıfırdan başla"), ("check", "Kendisi yönetebilsin"), ("bag", "Gerçek bir sipariş dene")]),
 "para": ("Para kısmı", [("star", "Demo kapıyı açar"), ("check", "Ödemeyi böl: başta, önizlemede, yayında"), ("repeat", "Aylık bakımı konuş"), ("x", "Kazanç garantisi yok")]),
})
CLIP_FALLBACK.update({"yeni_acilis": "yeni.jpg", "yeni_urun": "kutu_3d.jpg", "yeni_bolumler": "yeni.jpg", "yeni_paket": "yeni.jpg", "yeni_gecis": "yeni.jpg",
                      "yeni_yilbasi": "yeni.jpg", "yeni_menu": "yeni.jpg", "eski_site": "eski.jpg", "hf_son": "hf_gunduz.jpg", "hf_kotu": "hf_gece.jpg"})
SCENES.update({"three": sc_three, "inbox": sc_inbox, "date": sc_date, "frames": sc_frames, "hflink": sc_hflink, "shopify": sc_shopify,
               "checkout": sc_checkout, "money": sc_money, "recap": sc_recap, "comment": sc_comment2})

# ---------- kapanış: BerkAİ ----------
THUMBS = [f"/home/user/analiz/youtube/{n}" for n in ("thumbnail-3d-kutular.jpg", "thumbnail-30000tl.jpg", "thumbnail-3d-web-sitesi.jpg",
                                                   "thumbnail-bold-istanbul-kutu.jpg", "thumbnail-lale-tepe.jpg", "thumbnail-3d-kutular.jpg")]
def avatar_k(c, cx, cy, r, a=1.0):
    c.drawCircle(cx, cy, r, paint(NAVY, a)); c.drawCircle(cx, cy, r * .86, paint(ORANGE, a, max(2, r * .06)))
    text(c, "B", cx, cy + r * .36, "b", r * 1.0, "#FFFFFF", a, align="center")
def channel_page(c, a):
    c.drawRect(skia.Rect.MakeWH(W, H), paint("#0D1020", a))
    p = skia.Paint(); p.setAlphaf(a * .38); p.setImageFilter(skia.ImageFilters.Blur(9, 9)); c.saveLayer(None, p)
    avatar_k(c, 260, 170, 70); text(c, "BerkAİ", 360, 158, "b", 44, "#F3EFE7"); text(c, "Yapay zekâyla web siteleri", 360, 200, "m", 22, "#9AA0B5")
    for i, n in enumerate(THUMBS):
        xx = 190 + (i % 3) * 520; yy = 360 + (i // 3) * 360
        draw_img(c, n, xx, yy, 490, 276, 14, maxw=640)
    c.restore()
_outro_base = outro
def outro(c, t):
    global line
    L = line; line = lambda *a, **k: 0
    try: _outro_base(c, t)
    finally: line = L
    s = t - OUT0
    if s > 5.0:
        line(c, s, [("Hadi", "b", 5.15), ("görüşürüz.", "i", 5.45)], W / 2, H / 2 + 30, 110, color="#F3EFE7", acc=ORANGE)
