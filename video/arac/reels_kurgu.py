"""Instagram Reels kurgusu, 1080x1920. Çekim planı R/plan.json'dan okunur (örnekler: reels_plan_1.json, reels_plan_2.json).

Girdi klasörü (R):
  tts.wav        HeyGen seslendirme (ses klonu, hız 1.08), tek parça
  words.json     kelime zamanları [[kelime, başlangıç, bitiş], ...]
  avatar.mp4     HeyGen dikey avatarı, sadece konuştuğu iki parça için:
                 avatar 0–av1_len = video 0–av1_len, avatar av1_len– = video av2–
  plan.json      av1_len, av2, total, shots, pops, subs, tags, end_card (isteğe bağlı)
Çekim türleri: A avatar, S ekran kaydı (nyv5/seg'den ROI ile kırpılır; ek {"zoom": [z, fx, fy]}, {"hold": true}, {"rec": true}),
M gönderilen gerçek mesajın metni (ek {"lines": [...], "marks": [[sn, "ifade"], ...]}), söylendikçe sarıyla işaretlenir.

Kullanım: REELS_MUSIC=bed.wav python3 reels_kurgu.py <R> <nyv5/seg> <fonts/Montserrat.ttf> <kapak.jpg> <çıktı.mp4>
"""
import sys, os, json, math, subprocess, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R, SEG, FONT, KAPAK, OUT = sys.argv[1:6]
W, H, FPS = 1080, 1920, 30
YEL, WHITE, INK = (252, 207, 1), (253, 253, 253), (14, 12, 10)
COL = {"Y": YEL, "W": WHITE}
PLAN = json.load(open(os.path.join(R, "plan.json")))
AV2 = PLAN["av2"]            # avatarın 2. parçasının videodaki başlangıcı
AV1_LEN = PLAN["av1_len"]    # avatarın 1. parçasının uzunluğu
TOTAL = PLAN["total"]
words = json.load(open(os.path.join(R, "words.json")))

def font(sz, w="ExtraBold"):
    f = ImageFont.truetype(FONT, sz)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f

# ------------------------------------------------------------------ çekimler
# plan.json "shots": [başlangıç, bitiş, tür A/S, kaynak, kaynak başlangıcı, ROI [x0,y0,x1,y1] (1920x1080), adım etiketi, {ek}]
# A çekiminde kaynak başlangıcı verilmez: avatarın hangi saniyesi olduğu video zamanından hesaplanır.
# ek: {"rec": true} -> sağ üstte kırmızı "● KAYIT" rozeti
SHOTS = []
for sh in PLAN["shots"]:
    st, en, kind, seg, off, roi, lab = sh[:7]
    if en == "end": en = TOTAL
    if kind == "A": off = st if st < AV1_LEN else AV1_LEN + (st - AV2)
    SHOTS.append((st, en, kind, seg, off, roi, lab, sh[7] if len(sh) > 7 else {}))

def ffread(path, ss, dur, vf, w, h):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-t", f"{dur + 0.2:.3f}", "-i", path,
           "-vf", f"{vf},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    return a

# B-roll paneli: koyu zemin + yuvarlak köşeli ekran + üstte adım etiketi
PW, BOXH, BOXTOP = 1000, 820, 400   # panel kutusu: genişlik, yükseklik, üst
def bg_dark():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-(((xx - W / 2) / 900) ** 2 + ((yy - 760) / 900) ** 2))
    base = np.float32([18, 15, 12]) + g[..., None] * np.float32([26, 20, 12])
    return base
BG = bg_dark()

def chip(text, sz=44, fg=INK, bgc=YEL, pad=(26, 14)):
    f = font(sz); x0, y0, x1, y1 = f.getbbox(text)
    w, h = x1 - x0 + pad[0] * 2, y1 - y0 + pad[1] * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 2, fill=bgc + (255,))
    d.text((pad[0] - x0, pad[1] - y0), text, font=f, fill=fg)
    return im

def paste(canvas, im, x, y, a=1.0):
    """canvas: float32 HxWx3, im: PIL RGBA; (x, y) sol üst."""
    arr = np.asarray(im).astype(np.float32); h, w = arr.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    sub = arr[y0 - y:y1 - y, x0 - x:x1 - x]
    al = sub[..., 3:4] / 255 * a
    canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1 - al) + sub[..., :3] * al

def rounded_mask(w, h, r):
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=255)
    return np.asarray(m).astype(np.float32)[..., None] / 255

def shadow(w, h, r, blur=30, op=0.55):
    pad = blur * 2
    m = Image.new("L", (w + pad * 2, h + pad * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((pad, pad + 14, pad + w, pad + h + 14), radius=r, fill=int(255 * op))
    m = m.filter(ImageFilter.GaussianBlur(blur))
    im = Image.new("RGBA", m.size, (0, 0, 0, 0)); im.putalpha(m); return im, pad

# ------------------------------------------------------------------ altyazı
def chunks():
    """Altyazı parçaları: en çok 3 kelime, ekrana sığacak genişlik (≤ 900 px), noktalama ile biter."""
    cf = font(76, "Black"); out, cur = [], []
    for w_, s, e in words:
        if cur and cf.getlength(" ".join([c[0] for c in cur] + [w_])) > 900:
            out.append(cur); cur = []
        cur.append((w_, s, e))
        if w_.endswith((".", ",")) or len(cur) >= 3:
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        st = c[0][1] - 0.05
        en = out[i + 1][0][1] - 0.05 if i + 1 < len(out) else TOTAL
        en = min(en, c[-1][2] + 0.6)
        res.append((st, en, c))
    return res
CH = chunks()
CF = font(76, "Black")

def caption_img(ch, t):
    toks = [w_ for w_, _, _ in ch]
    act = max([i for i, (_, s, _) in enumerate(ch) if t >= s - 0.03] or [0])
    sp = CF.getlength(" ")
    lens = [CF.getlength(k) for k in toks]
    wid = int(sum(lens) + sp * (len(toks) - 1)) + 40
    im = Image.new("RGBA", (wid, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 20
    for i, k in enumerate(toks):
        col = YEL if i == act else WHITE
        d.text((x, 20), k, font=CF, fill=col, stroke_width=9, stroke_fill=INK)
        x += lens[i] + sp
    return im

# ------------------------------------------------------------------ büyük yazılar (pop)
def big(lines_, sz=150):
    ims = []
    for txt, col in lines_:
        f = font(sz, "Black")
        while f.getlength(txt) > 960: sz -= 6; f = font(sz, "Black")
        x0, y0, x1, y1 = f.getbbox(txt)
        im = Image.new("RGBA", (x1 - x0 + 40, y1 - y0 + 40), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((20 - x0, 20 - y0), txt, font=f, fill=col, stroke_width=10, stroke_fill=INK)
        ims.append(im)
    w = max(i.width for i in ims); h = sum(i.height for i in ims) - 10 * (len(ims) - 1)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0)); y = 0
    for i in ims: out.alpha_composite(i, ((w - i.width) // 2, y)); y += i.height - 10
    return out

POPS = [(p[0], p[1], big([(t, COL[c]) for t, c in p[2]], p[3]), p[4]) for p in PLAN["pops"]]
SUB = [(p[0], p[1], chip(p[2], 46, WHITE, (40, 34, 28)), p[3]) for p in PLAN.get("subs", [])]
# kelimeyle gelen etiketler (ör. konu · süre · avatar · ses): [başlangıç, bitiş, metin]; panelin altında sırayla dizilir
TAGS = [(p[0], p[1], chip(p[2], 46)) for p in PLAN.get("tags", [])]
REC = chip("● KAYIT", 40, WHITE, (210, 30, 30))
END = PLAN.get("end_card", False)
kap = Image.open(KAPAK).convert("RGB").resize((900, 506), Image.LANCZOS)
km = Image.new("L", kap.size, 0); ImageDraw.Draw(km).rounded_rectangle((0, 0, 899, 505), radius=26, fill=255)
KAP = kap.convert("RGBA"); KAP.putalpha(km)
YT = chip("YouTube'da tam video", 44, WHITE, (204, 0, 0))
LINK = chip("LİNK PROFİLDE", 58)

def pop_scale(t, t0, d=0.22):
    u = (t - t0) / d   # 0 → 1.12 → 1 (hafif taşan pop)
    if u >= 1: return 1.0
    if u <= 0: return 0.0
    return u / 0.6 * 1.12 if u < 0.6 else 1.12 - 0.12 * (u - 0.6) / 0.4

def put_center(canvas, im, cx, cy, s=1.0, a=1.0):
    if s <= 0.01 or a <= 0: return
    if abs(s - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
    paste(canvas, im, int(cx - im.width / 2), int(cy - im.height / 2), a)

# ------------------------------------------------------------------ mesaj kartı (tür "M")
# Gönderilen gerçek mesajın metni, dikey ekranda okunacak büyüklükte dizilir; söylenen kısım sarıyla işaretlenir.
def msg_states(ex, pw=1000):
    f = font(37, "SemiBold"); fb = font(37, "Bold"); pad, lh, maxw = 46, 56, pw - 92
    toks = []                                          # (kelime, paragraf başı mı)
    for k, para in enumerate(ex["lines"]):
        for j, w_ in enumerate(para.split()): toks.append((w_, j == 0 and k > 0))
    pos, x, y = [], 0, 0
    for w_, newp in toks:
        if newp: x = 0; y += lh + 14
        wl = f.getlength(w_)
        if x and x + wl > maxw: x = 0; y += lh
        pos.append((x, y, wl)); x += wl + f.getlength(" ")
    ph = y + lh + pad * 2
    norm = lambda z: re.sub(r"[^\wçğıöşüâ]", "", z.lower())
    marks = []
    for t0, phrase in ex["marks"]:
        ps = [norm(z) for z in phrase.split()]
        for i in range(len(toks) - len(ps) + 1):
            if all(norm(toks[i + j][0]) == ps[j] for j in range(len(ps))):
                marks.append((t0, set(range(i, i + len(ps))))); break
        else: raise SystemExit(f"mesajda bulunamadı: {phrase}")
    states = []
    for n in range(len(marks) + 1):
        on = set().union(*[m[1] for m in marks[:n]]) if n else set()
        last = marks[n - 1][1] if n else set()
        im = Image.new("RGB", (pw, ph), (24, 21, 18)); d = ImageDraw.Draw(im)
        for i, ((w_, _), (x, y, wl)) in enumerate(zip(toks, pos)):
            X, Y = pad + x, pad + y
            if i in on:
                nxt = i + 1 in on and pos[i + 1][1] == y if i + 1 < len(pos) else False
                ext = f.getlength(" ") if nxt else 0
                col = YEL if i in last else (150, 122, 20)
                d.rounded_rectangle((X - 6, Y - 4, X + wl + ext + 6, Y + lh - 10), radius=8, fill=col)
                d.text((X, Y), w_, font=fb, fill=INK)
            else:
                d.text((X, Y), w_, font=f, fill=(232, 228, 220) if not on else (150, 145, 138))
        states.append(np.asarray(im))
    return [m[0] for m in marks], states, ph

# ------------------------------------------------------------------ kaynakları oku
print("kaynaklar okunuyor…")
src = []
for st, en, kind, seg, off, roi, lab, ex in SHOTS:
    dur = en - st
    if kind == "A":
        frames = ffread(os.path.join(R, "avatar.mp4"), off, dur, "scale=1080:1920", W, H)
        src.append(dict(frames=frames))
    elif kind == "M":
        mt, states, ph = msg_states(ex)
        src.append(dict(mt=mt, states=states, pw=1000, ph=ph, mask=rounded_mask(1000, ph, 28),
                        sh=shadow(1000, ph, 28), chip=chip(lab, 44)))
    else:
        x0, y0, x1, y1 = roi; rw, rh = x1 - x0, y1 - y0
        pw = min(PW, int(BOXH * rw / rh)) // 2 * 2; ph = int(round(pw * rh / rw)) // 2 * 2
        k = ex["zoom"][0] if "zoom" in ex else 1.0     # yakınlaşma varsa kaynağı o kadar büyük oku (bulanıklaşmasın)
        fw, fh = int(pw * k) // 2 * 2, int(ph * k) // 2 * 2
        frames = ffread(os.path.join(SEG, seg + ".mp4"), off, dur,
                        f"crop={rw}:{rh}:{x0}:{y0},scale={fw}:{fh}:flags=lanczos", fw, fh)
        if ex.get("hold"): frames = frames[:1]           # ek {"hold": true}: tek kare (kaynak kayarsa)
        src.append(dict(frames=frames, pw=pw, ph=ph, mask=rounded_mask(pw, ph, 28), sh=shadow(pw, ph, 28),
                        chip=chip(lab, 44)))

# ------------------------------------------------------------------ çiz
def render_frame(t):
    i = max(k for k, s in enumerate(SHOTS) if t >= s[0] - 1e-6)
    st, en, kind = SHOTS[i][:3]; S_ = src[i]
    fi = min(int((t - st) * FPS), len(S_["frames"]) - 1) if "frames" in S_ else 0
    if kind == "A":
        f = S_["frames"][fi].astype(np.float32)
        # yavaş yakınlaşma (yüz merkezli)
        z = 1.0 + 0.07 * (t - st) / (en - st)
        if z > 1.001:
            cx, cy = 540, 820
            M = Image.fromarray(f.astype(np.uint8)).transform(
                (W, H), Image.AFFINE, (1 / z, 0, cx - cx / z, 0, 1 / z, cy - cy / z), Image.BILINEAR)
            f = np.asarray(M).astype(np.float32)
        c = f
        # alt ve üst hafif karartma (yazılar okunsun)
        c = c * VIG
    else:
        c = BG.copy()
        u = (t - st) / (en - st)
        pw, ph = S_["pw"], S_["ph"]; top = BOXTOP + (BOXH - ph) // 2
        sh, pad = S_["sh"]; paste(c, sh, (W - pw) // 2 - pad, top - pad)
        if kind == "M":
            k = sum(1 for m in S_["mt"] if t >= m); fr = S_["states"][k].astype(np.float32); zz = 1.0
        elif "zoom" in SHOTS[i][7]:
            # ek {"zoom": [z, fx, fy]}: önce ekranın tamamı, sonra (fx, fy) noktasına z kat yakınlaş
            z, fx, fy = SHOTS[i][7]["zoom"]; e = min(1, max(0, (u - 0.25) / 0.45)); e = e * e * (3 - 2 * e)
            zc = 1 + (z - 1) * e; im = Image.fromarray(S_["frames"][fi]); fw, fh = im.size
            vw, vh = fw / zc, fh / zc
            cx = min(max(fw / 2 + (fx * fw - fw / 2) * e, vw / 2), fw - vw / 2)
            cy = min(max(fh / 2 + (fy * fh - fh / 2) * e, vh / 2), fh - vh / 2)
            fr = np.asarray(im.resize((pw, ph), Image.LANCZOS, box=(cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2))).astype(np.float32)
            zz = 1.0
        else:
            fr = S_["frames"][fi].astype(np.float32)
            zz = 1.0 + 0.06 * u      # yavaş zoom (panel içi)
        if zz > 1.001:
            im = Image.fromarray(fr.astype(np.uint8)); w0, h0 = im.size
            im = im.transform((w0, h0), Image.AFFINE, (1 / zz, 0, w0 / 2 - w0 / 2 / zz, 0, 1 / zz, h0 / 2 - h0 / 2 / zz), Image.BILINEAR)
            fr = np.asarray(im).astype(np.float32)
        m = S_["mask"]; x = (W - pw) // 2
        c[top:top + ph, x:x + pw] = c[top:top + ph, x:x + pw] * (1 - m) + fr * m
        a = min(1, (t - st) / 0.15)
        cp = S_["chip"]; paste(c, cp, (W - cp.width) // 2, top - cp.height - 34, a)
        if SHOTS[i][7].get("rec") and int(t * 2) % 2 == 0:
            paste(c, REC, x + pw - REC.width - 18, top + 18)
    # büyük yazılar
    for t0, t1, im, cy in POPS:
        if t0 <= t < t1:
            a = min(1, (t1 - t) / 0.15)
            put_center(c, im, W / 2, cy, pop_scale(t, t0), a)
    for t0, t1, im, cy in SUB:
        if t0 <= t < t1: put_center(c, im, W / 2, cy, pop_scale(t, t0), min(1, (t1 - t) / 0.15))
    # YouTube kapağı + link
    if END and t >= END["kapak"]:
        u = min(1, (t - END["kapak"]) / 0.35); e = 1 - (1 - u) ** 3
        y = int(-560 + (150 + 560) * e)
        sh, pad = shadow(900, 506, 26, 26, .6); paste(c, sh, 90 - pad, y - pad)
        paste(c, KAP, 90, y)
        paste(c, YT, (W - YT.width) // 2, y + 506 - YT.height // 2, e)
    if END and t >= END["link"]:
        put_center(c, LINK, W / 2, 1560, pop_scale(t, END["link"]), 1)
    # etiketler: o ana kadar gelenler yan yana, ortalı
    on = [(t0, im) for t0, t1, im in TAGS if t0 <= t < t1]
    if on:
        gap = 18; tw = sum(im.width for _, im in on) + gap * (len(on) - 1); x0 = (W - tw) / 2
        for t0, im in on:
            put_center(c, im, x0 + im.width / 2, 1245, pop_scale(t, t0), 1); x0 += im.width + gap
    # altyazı
    for s0, s1, ch in CH:
        if s0 <= t < s1:
            ci = caption_img(ch, t); put_center(c, ci, W / 2, 1330); break
    return np.clip(c, 0, 255).astype(np.uint8)

yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
VIG = (1 - 0.35 * np.clip((380 - yy) / 380, 0, 1) - 0.30 * np.clip((yy - 1250) / 670, 0, 1))[..., None]

tmpv = os.path.join(R, "reels_v.mp4")
N = int(TOTAL * FPS)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                      "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", tmpv],
                     stdin=subprocess.PIPE)
for n in range(N):
    p.stdin.write(render_frame(n / FPS).tobytes())
    if n % 150 == 0: print(f"  {n}/{N}")
p.stdin.close(); p.wait()

# ------------------------------------------------------------------ ses: konuşma + whoosh/pop + müzik
SR = 48000
def sfx_whoosh(d=.42):
    n = int(d * SR); x = np.random.default_rng(7).standard_normal(n)
    env = np.sin(np.linspace(0, math.pi, n)) ** 2
    y = np.zeros(n); f = 300 + 2600 * np.sin(np.linspace(0, math.pi, n)) ** 1.5; a1 = a2 = 0.0
    for k in range(n):
        w = 2 * math.pi * f[k] / SR; r = .97; b1 = 2 * r * math.cos(w); b2 = -r * r
        v = x[k] * (1 - r) + b1 * a1 + b2 * a2; a2, a1 = a1, v; y[k] = v
    return y / (np.abs(y).max() + 1e-9) * env * .20
def sfx_pop(d=.16):
    n = int(d * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 18) + 260
    return np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 26) * .28
fx = np.zeros(int((TOTAL + 1) * SR))
WH, PO = sfx_whoosh(), sfx_pop()
for st, *_ in SHOTS[1:]:
    k = int(max(0, st - .2) * SR); fx[k:k + len(WH)] += WH
for t0, *_ in POPS + SUB + TAGS + ([(END["kapak"],), (END["link"],)] if END else []):
    k = int(t0 * SR); fx[k:k + len(PO)] += PO
fxp = os.path.join(R, "fx.wav")
import wave
with wave.open(fxp, "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
    wf.writeframes((np.clip(fx, -1, 1) * 32767).astype(np.int16).tobytes())

music = os.environ.get("REELS_MUSIC")
inp = ["-i", tmpv, "-i", os.path.join(R, "tts.wav"), "-i", fxp]
fc = "[1:a]aresample=48000,apad,asplit=2[vo][sc];[2:a]aresample=48000[fx];"
if music:
    inp += ["-stream_loop", "-1", "-i", music]
    fc += (f"[3:a]aresample=48000,volume=-17dB,afade=t=in:d=1,atrim=0:{TOTAL:.2f},afade=t=out:st={TOTAL - 1.5:.2f}:d=1.5[m];"
           "[m][sc]sidechaincompress=threshold=0.02:ratio=5:attack=40:release=400[md];[vo][fx][md]amix=inputs=3:normalize=0[mx];")
else:
    fc += "[sc]anullsink;[vo][fx]amix=inputs=2:normalize=0[mx];"
fc += f"[mx]atrim=0:{TOTAL:.2f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"
subprocess.check_call(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
                       "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-shortest", "-movflags", "+faststart", OUT])
log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", OUT, "-af", "ebur128", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1]); g = -14.0 - I
if abs(g) >= .5:
    tmp = OUT + ".tmp.mp4"
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", OUT, "-c:v", "copy", "-af",
                           f"volume={g:.2f}dB,alimiter=limit=0.84:level=false", "-c:a", "aac", "-b:a", "192k",
                           "-movflags", "+faststart", tmp]); os.replace(tmp, OUT)
print("bitti", OUT, f"ses {I:+.1f} LUFS -> düzeltme {g:+.1f} dB")
