# BerkAI video montaj aracı (tekrar kullanılabilir). kurgu-kurallari.md'deki tutma kurallarını uygular:
#   - ekran (görsel parça) + köşe avatarı (A, yuvarlak PiP) / tam ekran avatar (F, sadece geçişlerde)
#   - her yeni satırda küçük yakınlaşma sıçraması (punch-in), parça değişiminde "punch" geçişi + whoosh
#   - pop yazı (büyük yazı + ses efekti), alt yazı (*vurgu* lime), müzik yatağı (konuşmada kısılır), -14 LUFS
# Girdi: lines.json (satırlar: name, sec, mode N/A/F, cap, seg, off, dur, [zoom], [pop]); lines/<name>.wav
#        avatar: tek video + offsets.json (satır adı → [başlangıç sn, süre, ([satır sn, başlangıç sn], ...)]) — sadece A/F satırları için
# Kullanım:
#   python3 bv_kurgu.py <ayar.json> plan            → zaman çizelgesi, need.json (parça süreleri), ses karışımı
#   python3 bv_kurgu.py <ayar.json> chunk <k> <K>   → görüntüyü K parçaya bölüp k'ncısını üret (paralel çalıştırılabilir)
#   python3 bv_kurgu.py <ayar.json> final           → birleştir, müzik ekle, hızlandır, -14 LUFS
# ayar.json: {"root": klasör, "fonts_mod": seg.py'nin olduğu klasör, "speed": 1.04, "gap": .15, "sgap": .3,
#             "avatar": "av/avatar.mp4", "offsets": "av/offsets.json", "segdir": "seg", "music": "music/bed.wav"|null,
#             "music_db": -22, "out": "final/video.mp4"}
import json, os, subprocess, sys, wave, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

CFG = json.load(open(sys.argv[1])); MODE = sys.argv[2]
R = CFG["root"]; sys.path.insert(0, CFG["fonts_mod"])
import seg as S
P = lambda p: p if os.path.isabs(p) else os.path.join(R, p)
OUTD = os.path.dirname(P(CFG["out"])); os.makedirs(OUTD, exist_ok=True)
SEGD = P(CFG.get("segdir", "seg"))
SR = 44100; FPS = 30; W, HH = 1920, 1080
GAP, SGAP, START, TAIL = CFG.get("gap", .15), CFG.get("sgap", .30), .15, 1.4
SPEED = CFG.get("speed", 1.0)

def load(f):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]), np.int16)
def fdur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))

# ---------------------------------------------------------------- zaman çizelgesi
LINES = json.load(open(P("lines.json")))
OFFS = json.load(open(P(CFG["offsets"])))["offsets"] if os.path.exists(P(CFG["offsets"])) else {}

def build():
    t = START; items = []; chunks = []; prev = None
    for L in LINES:
        if prev is not None and L["sec"] != prev: t += SGAP - GAP
        prev = L["sec"]
        a = load(P(f"lines/{L['name']}.wav")); d = len(a) / SR
        items.append(dict(L, t=t, d=d)); chunks.append((t, a)); t += d + GAP
    return items, chunks, t - GAP + TAIL

items, chunks, TOTAL = build()

# görsel parçalar: her satır bir sonraki satırın başına kadar sürer
pieces = []; play = {}; zalt = 0
for i, it in enumerate(items):
    st = 0.0 if i == 0 else it["t"]
    end = items[i + 1]["t"] if i + 1 < len(items) else TOTAL
    if it["mode"] == "F":
        pieces.append(dict(st=st, end=end, kind="F", name=it["name"], z=1.0, new=True)); continue
    cont = it["off"] is None and i > 0 and items[i - 1].get("seg") == it["seg"] and items[i - 1]["mode"] != "F"
    off = it["off"] if it["off"] is not None else play.get(it["seg"], 0.0)
    if "zoom" in it: z = it["zoom"]
    elif cont: zalt ^= 1; z = 1.07 if zalt else 1.0
    else: zalt = 0; z = 1.0
    pieces.append(dict(st=st, end=end, kind="S", seg=it["seg"], off=off, z=z, new=not cont, name=it["name"]))
    play[it["seg"]] = off + (end - st)

# ses efektleri: parça değişiminde whoosh, pop yazıda pop
def sfx_whoosh(d=.42):
    n = int(d * SR); x = np.random.default_rng(7).standard_normal(n)
    env = np.sin(np.linspace(0, math.pi, n)) ** 2
    # kayan bant geçiren: basit iki kutuplu süzgeç, merkez frekansı yükselip iner
    y = np.zeros(n); f = 300 + 2600 * np.sin(np.linspace(0, math.pi, n)) ** 1.5; a1 = a2 = 0.0
    for k in range(n):
        w = 2 * math.pi * f[k] / SR; r = .97; b1 = 2 * r * math.cos(w); b2 = -r * r
        v = x[k] * (1 - r) + b1 * a1 + b2 * a2; a2, a1 = a1, v; y[k] = v
    y = y / (np.abs(y).max() + 1e-9) * env; return (y * .22 * 32767).astype(np.int32)
def sfx_pop(d=.16):
    n = int(d * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 18) + 260
    y = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 26); return (y * .30 * 32767).astype(np.int32)
WH, PO = sfx_whoosh(), sfx_pop()
events = []
for i, p in enumerate(pieces):
    if i and p["new"]: events.append((max(0, p["st"] - .18), "whoosh"))
for it in items:
    if it.get("pop"): events.append((it["t"] + .10, "pop"))

def plan():
    mix = np.zeros(int(TOTAL * SR) + SR, np.int32)
    for st, a in chunks: k = int(st * SR); mix[k:k + len(a)] += a
    sfx = np.zeros_like(mix)
    for t, kind in events:
        s = WH if kind == "whoosh" else PO; k = int(t * SR); sfx[k:k + len(s)] += s[:len(sfx) - k]
    for nm, arr in (("voice", mix), ("sfx", sfx)):
        with wave.open(f"{OUTD}/{nm}.wav", "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(np.clip(arr, -32768, 32767).astype(np.int16).tobytes())
    json.dump(dict(items=items, pieces=pieces, total=TOTAL), open(f"{OUTD}/timeline.json", "w"), ensure_ascii=False, indent=1)
    need = {}
    for p in pieces:
        if p["kind"] == "S": need[p["seg"]] = round(max(need.get(p["seg"], 0), p["off"] + p["end"] - p["st"]), 2)
    json.dump(need, open(P("need.json"), "w"), indent=0)
    by = {}
    for it in items: by[it["mode"]] = by.get(it["mode"], 0) + it["d"]
    print("ham", round(TOTAL, 1), "sn →", SPEED, "x ile", round(TOTAL / SPEED, 1), "sn =", round(TOTAL / SPEED / 60, 2), "dk", {k: round(v, 1) for k, v in by.items()})
    holds = [(p["end"] - p["st"]) / SPEED for p in pieces]
    print("ekran tutma (sn, hızlandırılmış): ort", round(np.mean(holds), 1), "en uzun", round(max(holds), 1),
          "| yeni parça sayısı", sum(p["new"] for p in pieces))
    F = [(p["name"], round((p["end"] - p["st"]) / SPEED, 1)) for p in pieces if p["kind"] == "F"]
    print("tam ekran avatar:", F)
    for s, d in need.items():
        f = f"{SEGD}/{s}.mp4"
        if not os.path.exists(f): print("  eksik parça:", s, d); continue
        if fdur(f) + .2 < d: print(f"  kısa parça: {s} {fdur(f):.1f} < {d:.1f}")

# ---------------------------------------------------------------- okuyucular
class SeqReader:
    def __init__(self, f): self.f = f; self.size = S.probe(f); self.gen = None; self.idx = -1; self.last = None
    def get(self, t):
        want = max(0, int(round(t * FPS)))
        if self.gen is None or want < self.idx or want > self.idx + 60:
            self.gen = S.reader(self.f, want / FPS, 9999, self.size); self.idx = want - 1; self.last = None
        while self.idx < want:
            fr = next(self.gen, None)
            if fr is None: break
            self.last = fr; self.idx += 1
        if self.last is None:
            d = fdur(self.f); self.last = next(S.reader(self.f, max(0, d - .2), .2, self.size)); self.idx = want
        return self.last
_readers = {}
def rd(f):
    if f not in _readers:
        while len(_readers) >= 5:
            old = next(iter(_readers)); r = _readers.pop(old)
            if r.gen is not None: r.gen.close()
        _readers[f] = SeqReader(f)
    else: _readers[f] = _readers.pop(f)
    return _readers[f]

# ---------------------------------------------------------------- alt yazı, pop yazı
CF = S.F("InterTight800", 52)
def cap_img(cap):
    parts = [(p, k % 2 == 1) for k, p in enumerate(cap.split("*")) if p]
    widths = [CF.getbbox(p)[2] - CF.getbbox(p)[0] + (12 if p.endswith(" ") else 0) for p, _ in parts]
    tw = sum(widths); hgt = 64; padx = 34
    im = Image.new("RGBA", (tw + 2 * padx + 40, hgt + 44 + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([20, 28, tw + 2 * padx + 20, hgt + 44 + 28], 20, fill=(0, 0, 0, 120))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, tw + 2 * padx + 20, hgt + 44 + 20], 20, fill=(16, 12, 9, 225))
    x = 20 + padx
    for (p, h), w in zip(parts, widths):
        d.text((x - CF.getbbox(p)[0], 20 + 22 - CF.getbbox("Ay")[1] + 2), p, font=CF, fill=(S.LIME if h else S.CREAM) + (255,))
        x += w
    return np.asarray(im)

PF = S.F("Anton", 130)
def pop_img(text):
    bb = PF.getbbox(text); tw, th = bb[2] - bb[0], bb[3] - bb[1]; pad = 44
    im = Image.new("RGBA", (tw + 2 * pad + 60, th + 2 * pad + 60), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([30, 42, tw + 2 * pad + 30, th + 2 * pad + 42], 26, fill=(0, 0, 0, 170))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(16))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 30, tw + 2 * pad + 30, th + 2 * pad + 30], 26, fill=S.LIME + (255,))
    d.text((30 + pad - bb[0], 30 + pad - bb[1]), text, font=PF, fill=S.INK + (255,))
    return np.asarray(im.rotate(-3, resample=Image.BICUBIC, expand=True))

# ---------------------------------------------------------------- avatar
AD = 380
yy, xx = np.mgrid[0:AD, 0:AD]; rr = np.sqrt((xx - AD / 2 + .5) ** 2 + (yy - AD / 2 + .5) ** 2)
AMASK = np.clip(AD / 2 - rr, 0, 1).astype(np.float32)[..., None]
RING = ((rr > AD / 2 - 6) & (rr < AD / 2)).astype(np.float32)[..., None]
SHADOW = np.zeros((AD + 40, AD + 40, 1), np.float32); cv2.circle(SHADOW, (AD // 2 + 20, AD // 2 + 28), AD // 2, 1.0, -1)
SHADOW = cv2.GaussianBlur(SHADOW, (0, 0), 12)[..., None] * .55
AVF = P(CFG["avatar"])
def av_frame(name, t_in):
    v = OFFS[name]; o, d = v[0], v[1]
    for tb, ob in (v[2] if len(v) > 2 else []):   # parçalı eşleme: satır içi duraklama kısaltılınca kayma değişir
        if t_in >= tb: o = ob
    return rd(AVF).get(o + min(max(0.0, t_in), d + .3))
FACE = CFG.get("face", [0.49, 0.30, 0.36])   # avatar karesinde yüz merkezi (x, y oranı) ve kırpma yüksekliği oranı
def corner(c, fr, fa):
    h, w = fr.shape[:2]; side = int(h * FACE[2] * 1.6); cx = int(w * FACE[0]); cy = int(h * FACE[1] + side * .18)
    y0 = max(0, min(h - side, cy - side // 2)); x0 = max(0, min(w - side, cx - side // 2))
    sq = cv2.resize(fr[y0:y0 + side, x0:x0 + side], (AD, AD), interpolation=cv2.INTER_AREA)
    X, Y = 40, HH - AD - 34
    S.blend(c, np.zeros((AD + 40, AD + 40, 3), np.uint8), SHADOW * fa, X - 20, Y - 20)
    S.blend(c, sq, AMASK * fa, X, Y)
    S.blend(c, np.full((AD, AD, 3), S.LIME, np.uint8), RING * fa, X, Y)

def zoom(fr, z, cy=.47):
    if abs(z - 1) < 1e-3: return fr
    h, w = fr.shape[:2]; ch, cw = int(h / z), int(w / z); y0 = int(min(h - ch, max(0, h * cy - ch / 2))); x0 = (w - cw) // 2
    return cv2.resize(fr[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_LINEAR)

# köşe avatarı görünürlüğü: A satırı süresince; N'ye geçişte 0.25 sn sönüm
is_av = {it["name"]: it["mode"] == "A" for it in items}
def corner_alpha(i, tt):
    p = pieces[i]
    if not is_av[p["name"]]:
        # önceki A ise kısa sönüm
        if i and is_av[pieces[i - 1]["name"]] and tt - p["st"] < .25: return 1 - S.ease((tt - p["st"]) / .25), i - 1
        return 0.0, None
    a = 1.0
    if i == 0 or not is_av[pieces[i - 1]["name"]]: a = S.ease(min(1, (tt - p["st"]) / .25))
    return a, i

def frame_at(tt, caps, pops):
    i = next((k for k, p in enumerate(pieces) if p["st"] <= tt < p["end"]), len(pieces) - 1); p = pieces[i]
    lt = tt - p["st"]
    if p["kind"] == "F":
        fr = av_frame(p["name"], lt); z = 1.0 + .05 * min(1, lt / 4)
        if lt < .22: z *= 1 + .06 * (1 - S.ease(lt / .22))
        c = zoom(fr, z, .42).copy(); full = True
    else:
        fr = rd(f"{SEGD}/{p['seg']}.mp4").get(p["off"] + lt)
        zp = pieces[i - 1]["z"] if (i and not p["new"]) else 1.0
        z = zp + (p["z"] - zp) * S.ease(min(1, lt / .22))
        if p["new"] and i and lt < .22: z *= 1 + .07 * (1 - S.ease(lt / .22))   # punch geçişi
        c = zoom(fr, z).copy(); full = False
    a, ai = (0.0, None) if full else corner_alpha(i, tt)
    if a > 0: corner(c, av_frame(pieces[ai]["name"], tt - pieces[ai]["st"]), a)
    for (a0, a1, im) in pops:
        if a0 <= tt < a1:
            u = tt - a0; s = 1.0 + .35 * math.exp(-u * 9) * math.cos(u * 22) if u < .6 else 1.0
            al = min(1.0, u / .08, (a1 - tt) / .2)
            pim = cv2.resize(im, (max(2, int(im.shape[1] * s)), max(2, int(im.shape[0] * s))), interpolation=cv2.INTER_LINEAR)
            S.overlay_rgba(c, pim, W / 2 - pim.shape[1] / 2, 250 - pim.shape[0] / 2, al)
    for (a0, a1, im) in caps:
        if a0 <= tt < a1:
            al = S.ease(min((tt - a0) / .12, (a1 - tt) / .12, 1.0))
            cx = W / 2 if a == 0 else (W + AD + 80) / 2
            S.overlay_rgba(c, im, cx - im.shape[1] / 2, HH - 180 + int(10 * (1 - al)), al)
            break
    return c

def chunk(k, K):
    n = int(TOTAL * FPS); n0 = n * k // K; n1 = n * (k + 1) // K
    caps, pops = [], []
    for i, it in enumerate(items):
        nxt = items[i + 1]["t"] if i + 1 < len(items) else TOTAL
        caps.append((it["t"], min(nxt, it["t"] + it["d"] + .12), cap_img(it["cap"])))
        if it.get("pop"): pops.append((it["t"] + .10, it["t"] + .10 + 1.5, pop_img(it["pop"])))
    out = f"{OUTD}/part{k:02d}.mp4"
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for f in range(n0, n1): wr.stdin.write(frame_at(f / FPS, caps, pops).tobytes())
    wr.stdin.close(); wr.wait(); print("parça", k, "bitti", round((n1 - n0) / FPS, 1), "sn")

def final():
    parts = sorted(f for f in os.listdir(OUTD) if f.startswith("part") and f.endswith(".mp4"))
    open(f"{OUTD}/parts.txt", "w").write("".join(f"file '{OUTD}/{p}'\n" for p in parts))
    out = P(CFG["out"]); mus = CFG.get("music"); md = CFG.get("music_db", -22)
    inp = ["-f", "concat", "-safe", "0", "-i", f"{OUTD}/parts.txt", "-i", f"{OUTD}/voice.wav", "-i", f"{OUTD}/sfx.wav"]
    fc = f"[0:v]setpts=PTS/{SPEED},fps={FPS}[v];[1:a]aresample=48000,asplit=2[vo][sc];[2:a]aresample=48000,volume=0.9[fx];"
    if mus:
        inp += ["-stream_loop", "-1", "-i", P(mus)]
        fc += (f"[3:a]aresample=48000,volume={md}dB,afade=t=in:d=1.5,atrim=0:{TOTAL:.2f},afade=t=out:st={TOTAL - 2.5:.2f}:d=2.5[m];"
               f"[m][sc]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=450[md];"
               f"[vo][fx][md]amix=inputs=3:normalize=0[mx];")
    else:
        fc += "[sc]anullsink;[vo][fx]amix=inputs=2:normalize=0[mx];"
    fc += f"[mx]atempo={SPEED},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-shortest", "-movflags", "+faststart", out])
    fix_loud(out)
    print("bitti", out, round(fdur(out), 1), "sn")

def fix_loud(out, target=-14.0):
    """Tek geçişli loudnorm konuşmada genelde 1-2 dB alçak kalır: ölç, farkı kazançla kapat (video kopyalanır)."""
    import re
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1]); g = target - I
    print(f"ses: {I} LUFS -> kazanç {g:+.1f} dB")
    if abs(g) < .5: return
    tmp = out + ".tmp.mp4"
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", out, "-map", "0:v", "-map", "0:a", "-c:v", "copy",
                           "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:level=false", "-c:a", "aac", "-b:a", "192k",
                           "-movflags", "+faststart", tmp])
    os.replace(tmp, out)

if __name__ == "__main__":
    if MODE == "plan": plan()
    elif MODE == "chunk": chunk(int(sys.argv[3]), int(sys.argv[4]))
    elif MODE == "final": final()
