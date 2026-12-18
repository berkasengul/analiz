"""Madame Lyras muz reklamı kurgusu (1080x1920, 30 fps).
Kullanım: python3 kurgu.py <gida klasörü> <Montserrat.ttf> <çıktı.mp4>
Klipler: klip/k1..k9 (Kling 3.0), k4e/k5e gerçek etiket giydirilmiş. Kapanış karesi gerçek paket görselinden çizilir."""
import sys, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
G, FONT, OUT = sys.argv[1:4]
W, H, FPS = 1080, 1920, 30
INK, RED, WHITE = (52, 24, 10), (150, 30, 25), (255, 255, 255)

def font(sz, w="Black"):
    f = ImageFont.truetype(FONT, sz); f.set_variation_by_name(w); return f

# (klip, kaynak başlangıç sn, süre sn)
SHOTS = [("k1", 0.0, 1.4), ("k2", 0.3, 2.0), ("k3", 0.2, 1.6), ("k4e", 1.0, 1.4), ("k5e", 0.0, 2.0),
         ("k6", 0.0, 2.4), ("k7", 0.0, 3.4), ("k9", 0.0, 3.6), ("SON", 0.0, 4.5)]
starts = np.cumsum([0] + [s[2] for s in SHOTS])[:-1]; TOTAL = float(sum(s[2] for s in SHOTS))

def read(clip, ss, dur):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-t", f"{dur + 0.1:.3f}", "-i", os.path.join(G, "klip", clip + ".mp4"),
           "-vf", f"fps={FPS},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6,eq=contrast=1.04:saturation=1.06",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)

clips = [None if c == "SON" else read(c, ss, d) for c, ss, d in SHOTS]

# ---------- kapanış: bulanık dilim zemini + gerçek paket
bg = Image.open(os.path.join(G, "sb", "s9.png")).convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(7))
bg = Image.blend(bg, Image.new("RGB", (W, H), (246, 200, 40)), 0.35)
pk = Image.open(os.path.join(G, "src", "tex_muz.webp")).convert("RGB"); pk = pk.crop((10, 0, pk.width, pk.height))
PW = 560; PH = int(pk.height * PW / pk.width); pk = pk.resize((PW, PH), Image.LANCZOS)
pm = Image.new("L", (PW, PH), 0); ImageDraw.Draw(pm).rounded_rectangle((0, 0, PW - 1, PH - 1), 24, fill=255)
def endcard(u):  # u: 0..1 kapanış içindeki zaman
    im = bg.copy()
    e = 1 - (1 - min(1, u / 0.18)) ** 3                     # paket aşağıdan gelir
    s = 1.0 + 0.04 * u                                      # yavaş yaklaşma
    pw, ph = int(PW * s), int(PH * s); p = pk.resize((pw, ph), Image.LANCZOS); m = pm.resize((pw, ph))
    x = (W - pw) // 2; y = int(700 + (1 - e) * 900)
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).rounded_rectangle((x + 26, y + 46, x + pw + 26, y + ph + 46), 28, fill=int(150 * e))
    im.paste((60, 40, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(38))); im.paste(p, (x, y), m)
    a = max(0, min(1, (u - 0.3) / 0.12))
    if a > 0:
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.text((W / 2, 1625), "Madame Lyras · Dondurularak Kurutulmuş Muz", font=font(38, "Bold"), fill=INK + (int(255 * a),), anchor="mt")
        d.text((W / 2, 1683), "Genç Anadolu Gıda", font=font(32, "SemiBold"), fill=INK + (int(255 * a),), anchor="mt")
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    return np.asarray(im).astype(np.float32)

# ---------- yazılar
def chip(text, sz=64):
    f = font(sz, "ExtraBold"); x0, y0, x1, y1 = f.getbbox(text); pw, ph = 34, 18
    im = Image.new("RGBA", (x1 - x0 + 2 * pw, y1 - y0 + 2 * ph), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=(255, 255, 255, 235))
    d.text((pw - x0, ph - y0), text, font=f, fill=INK); return im
def line(text, sz, col, w="Black", stroke=0):
    f = font(sz, w); x0, y0, x1, y1 = f.getbbox(text, stroke_width=stroke)
    im = Image.new("RGBA", (x1 - x0 + 40, y1 - y0 + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - x0, 20 - y0), text, font=f, fill=col, stroke_width=stroke, stroke_fill=(30, 18, 8))
    return im
def shadowed(im, r=10, op=110):
    a = np.asarray(im)[..., 3]; s = Image.fromarray(a).filter(ImageFilter.GaussianBlur(r))
    out = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0))
    out.paste((0, 0, 0, op), (20, 26), s); out.alpha_composite(im, (20, 20)); return out

T_0800 = shadowed(chip("08:00", 84)); T_1030 = shadowed(chip("10:30", 84))
T_DOGAL = shadowed(chip("%100 doğal · katkısız", 60))
SL1 = line("Bozulmasını bekleme,", 84, INK); SL2 = line("taze taze ye!", 128, RED)
# (başlangıç, bitiş, görsel, merkez x, merkez y, pop)
TXT = [(0.15, starts[1], T_0800, W / 2, 330, True), (starts[1] + 0.1, starts[2], T_1030, W / 2, 330, True),
       (starts[5] + 0.5, starts[6], T_DOGAL, W / 2, 1320, True),
       (starts[7] + 0.6, TOTAL, SL1, W / 2, 300, True), (starts[7] + 1.1, TOTAL, SL2, W / 2, 420, True)]

def put(c, im, cx, cy, s=1.0, a=1.0):
    if s != 1.0: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    arr = np.asarray(im).astype(np.float32); al = arr[..., 3:4] / 255 * a
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + im.width), min(H, y + im.height)
    sub = arr[y0 - y:y1 - y, x0 - x:x1 - x]; asub = al[y0 - y:y1 - y, x0 - x:x1 - x]
    c[y0:y1, x0:x1] = c[y0:y1, x0:x1] * (1 - asub) + sub[..., :3] * asub
def pop(t, t0, d=0.2):
    u = min(1, max(0, (t - t0) / d)); return 0.6 + 0.4 * (1 - (1 - u) ** 3) + 0.06 * np.sin(np.pi * u)

rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 5.5, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(8)]
def render(n):
    t = n / FPS; i = int(np.searchsorted(starts, t, side="right") - 1); st = starts[i]; lt = t - st
    if SHOTS[i][0] == "SON":
        c = endcard(lt / SHOTS[i][2])
    else:
        fr = clips[i]; c = fr[min(int(lt * FPS), len(fr) - 1)].astype(np.float32)
    # 9 → kapanış geçişi (0.3 sn)
    if i == len(SHOTS) - 1 and lt < 0.3:
        prev = clips[i - 1]; p = prev[-1].astype(np.float32); a = lt / 0.3; c = p * (1 - a) + c * a
    c = c * np.float32([1.02, 1.0, 0.96])                     # hafif sıcak renk
    g = GRAIN[n % 8]; c = c + np.kron(g, np.ones((2, 2, 1), np.float32))
    for t0, t1, im, cx, cy, pp in TXT:
        if t0 <= t < t1:
            a = min(1, (t1 - t) / 0.15) if t1 < TOTAL else 1
            put(c, im, cx, cy, pop(t, t0) if pp else 1, a)
    return np.clip(c, 0, 255).astype(np.uint8)

tmpv = OUT + ".v.mp4"; N = int(round(TOTAL * FPS))
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", tmpv], stdin=subprocess.PIPE)
for n in range(N): p.stdin.write(render(n).tobytes())
p.stdin.close(); p.wait()

# ---------- ses
SR = 48000; mix = np.zeros((int(TOTAL * SR) + SR, 2), np.float32)
def wav(name):
    w = wave.open(os.path.join(G, "ses", name + ".wav")); return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32) / 32768
def add(name, at, a, b, gain_db):
    x = wav(name)[int(a * SR):int(b * SR)].copy(); n = len(x); f = min(n // 4, int(0.02 * SR))
    x[:f] *= np.linspace(0, 1, f)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]
    i = int(at * SR); mix[i:i + n] += x * 10 ** (gain_db / 20)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "4.0", "-i", os.path.join(G, "ses", "muzik.mp3"), "-t", f"{TOTAL + 0.5}",
                "-ac", "2", "-ar", str(SR), os.path.join(G, "ses", "m.wav")], check=True)
m = wav("m")[:len(mix)]; env = np.ones(len(m), np.float32); tt = np.arange(len(m)) / SR
def ramp(t0, t1, v0, v1):
    s = (tt >= t0) & (tt < t1); env[s] = v0 + (v1 - v0) * (tt[s] - t0) / (t1 - t0)
env[:] = 0.55; ramp(starts[1] - 0.05, starts[1] + 0.25, 0.55, 0.0); env[(tt >= starts[1] + 0.25) & (tt < starts[3])] = 0.0
env[tt >= starts[3]] = 1.0                                       # ürün girince müzik tam
ramp(starts[6] + 2.45, starts[6] + 2.6, 1.0, 0.0); env[(tt >= starts[6] + 2.6) & (tt < starts[7])] = 0.0   # sessizlik anı
ramp(TOTAL - 1.2, TOTAL, 1.0, 0.0); env[tt >= TOTAL] = 0
mix[:len(m)] += m * env[:, None] * 10 ** (-9 / 20)
add("fermuar", starts[1] - 0.12, 0.75, 1.15, -6)          # çanta açılıyor
add("ezik", starts[1] + 0.35, 0.0, 0.6, -16)               # ıslak ezik muz
add("yirtma", starts[4] + 0.15, 0.0, 1.45, -4)             # paket açılıyor
add("dokme", starts[5] + 0.05, 0.25, 2.2, -2)              # dilimler avuca
add("citir", starts[6] + 0.12, 0.05, 0.55, 0)              # ısırık
add("citir", starts[6] + 2.75, 1.05, 1.5, 1)               # sessizlikte tek çıtırtı
aw = OUT + ".a.wav"; pk_ = np.abs(mix).max(); mix = mix / max(pk_, 1e-6) * 0.89
w = wave.open(aw, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(mix[:int(TOTAL * SR)], -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmpv, "-i", aw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", OUT], check=True)
os.remove(tmpv); os.remove(aw); print("bitti", OUT, TOTAL)
