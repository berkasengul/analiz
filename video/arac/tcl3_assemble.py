# TCL v3 videosu: satır zaman çizelgesi + görüntü parçaları + avatar (köşe / tam ekran) + alt yazı + ses.
# Kullanım:
#   python3 tcl3_assemble.py <tclv> <tclv3> plan                 → zaman çizelgesi + voice.wav
#   python3 tcl3_assemble.py <tclv> <tclv3> chunk <k> <K>         → K parçanın k'ncısını (yalnız görüntü) üret
#   python3 tcl3_assemble.py <tclv> <tclv3> final                 → parçaları birleştir, 1.10x hızlandır, -14 LUFS
import json, os, subprocess, sys, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

TCLV, V3, MODE = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, TCLV)
import seg as S
S.OUT = f"{V3}/seg"

OUTD = f"{V3}/final"; os.makedirs(OUTD, exist_ok=True)
SR = 44100; FPS = 30; W, HH = 1920, 1080
GAP, SGAP, START, TAIL = 0.22, 0.38, 0.20, 1.2   # satır arası, bölüm arası, baş, son
SPEED = 1.10

def load(f):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]), np.int16)
def fdur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))

# ---------------------------------------------------------------- zaman çizelgesi
LINES = json.load(open(f"{V3}/lines.json")); BLOCKS = json.load(open(f"{V3}/blocks.json"))
blk_of = {ln: b for b in BLOCKS for ln in b["lines"]}

def build():
    t = START; items = []; chunks = []; avatars = []; prev_sec = None; i = 0
    while i < len(LINES):
        L = LINES[i]
        if prev_sec is not None and L["sec"] != prev_sec: t += SGAP - GAP
        prev_sec = L["sec"]
        b = blk_of.get(L["name"])
        if b is None:
            a = load(f"{V3}/lines/{L['name']}.wav"); d = len(a) / SR
            items.append(dict(L, t=t, d=d)); chunks.append((t, a)); t += d + GAP; i += 1
        else:
            a = load(f"{V3}/blocks/{b['name']}.wav"); bd = len(a) / SR; chunks.append((t, a))
            avatars.append(dict(name=b["name"], t=t, d=bd))
            lt = t
            for ln in b["lines"]:
                LL = LINES[i]; assert LL["name"] == ln, (LL["name"], ln)
                items.append(dict(LL, t=lt, d=LL["dur"], blk=b["name"], bt=t)); lt += LL["dur"] + GAP; i += 1
            t += bd + GAP
    return items, chunks, avatars, t - GAP + TAIL

items, chunks, avatars, TOTAL = build()
AVT = {a["name"]: a for a in avatars}

# görüntü parçaları: her satır bir sonraki satırın başına kadar sürer
pieces = []; play = {}
for i, it in enumerate(items):
    st = 0.0 if i == 0 else it["t"]
    end = items[i + 1]["t"] if i + 1 < len(items) else TOTAL
    if it["mode"] == "F":
        pieces.append(dict(st=st, end=end, kind="F", blk=it["blk"]))
    else:
        off = it["off"] if it["off"] is not None else play.get(it["seg"], 0.0)
        pieces.append(dict(st=st, end=end, kind="S", seg=it["seg"], off=off)); play[it["seg"]] = off + (end - st)

def plan():
    mix = np.zeros(int(TOTAL * SR) + SR, np.int32)
    for st, a in chunks: k = int(st * SR); mix[k:k + len(a)] += a
    mix = np.clip(mix, -32768, 32767).astype(np.int16)
    with wave.open(f"{OUTD}/voice.wav", "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(mix.tobytes())
    json.dump(dict(items=items, avatars=avatars, pieces=pieces, total=TOTAL), open(f"{OUTD}/timeline.json", "w"), ensure_ascii=False, indent=1)
    by = {}
    for it in items: by[it["mode"]] = by.get(it["mode"], 0) + it["d"]
    print("ham toplam", round(TOTAL, 1), "sn → 1.10x ile", round(TOTAL / SPEED, 1), "sn =", round(TOTAL / SPEED / 60, 2), "dk",
          {k: round(v, 1) for k, v in by.items()})
    segdur = {}
    for p in pieces:
        if p["kind"] != "S": continue
        f = f"{S.OUT}/{p['seg']}.mp4"
        if not os.path.exists(f): print("  eksik parça:", p["seg"]); continue
        d = segdur.setdefault(p["seg"], fdur(f))
        over = p["off"] + (p["end"] - p["st"]) - d
        if over > .25: print(f"  uyarı: {p['seg']} {over:.2f} sn eksik (son kare tutulur)")

# ---------------------------------------------------------------- okuyucular
class SeqReader:
    """Bir videodan zamanla ileri giden kare okuyucu; geri gidilirse ya da çok ileri atlanırsa yeniden açar."""
    def __init__(self, f): self.f = f; self.size = S.probe(f); self.gen = None; self.idx = -1; self.last = None; self.base = 0
    def get(self, t):
        want = max(0, int(round(t * FPS)))
        if self.gen is None or want < self.idx or want > self.idx + 60:
            self.base = want; self.gen = S.reader(self.f, want / FPS, 9999, self.size); self.idx = want - 1
        while self.idx < want:
            fr = next(self.gen, None)
            if fr is None: break
            self.last = fr; self.idx += 1
        if self.last is None:  # başlangıç dosyanın sonunu geçti → son kare
            d = fdur(self.f); self.last = next(S.reader(self.f, max(0, d - .2), .2, self.size)); self.idx = want
        return self.last

_readers = {}
def rd(f):
    """Açık okuyucu sayısını sınırla (her biri bir ffmpeg süreci): en eski kullanılanları kapat."""
    if f not in _readers:
        while len(_readers) >= 4:
            old = next(iter(_readers)); r = _readers.pop(old)
            if r.gen is not None: r.gen.close()
        _readers[f] = SeqReader(f)
    else:
        _readers[f] = _readers.pop(f)   # en son kullanılan sona
    return _readers[f]

# ---------------------------------------------------------------- alt yazı
CF = S.F("InterTight800", 52)
def cap_img(cap):
    parts = [(p, k % 2 == 1) for k, p in enumerate(cap.split("*")) if p]
    widths = [CF.getbbox(p)[2] - CF.getbbox(p)[0] + (4 if p.endswith(" ") else 0) for p, _ in parts]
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

# ---------------------------------------------------------------- köşe avatarı (sol alt, yuvarlak, 400 px)
AD = 400
yy, xx = np.mgrid[0:AD, 0:AD]; rr = np.sqrt((xx - AD / 2 + .5) ** 2 + (yy - AD / 2 + .5) ** 2)
AMASK = np.clip(AD / 2 - rr, 0, 1).astype(np.float32)[..., None]
RING = ((rr > AD / 2 - 5) & (rr < AD / 2)).astype(np.float32)[..., None]
SHADOW = np.zeros((AD + 40, AD + 40, 1), np.float32); cv2.circle(SHADOW, (AD // 2 + 20, AD // 2 + 28), AD // 2, 1.0, -1)
SHADOW = cv2.GaussianBlur(SHADOW, (0, 0), 12)[..., None] * .55

def av_frame(blk, t):
    a = AVT[blk]; return rd(f"{V3}/avatar/{blk}.mp4").get(min(max(0.0, t - a["t"]), a["d"] + 1.0))

def corner(c, fr, fa):
    h, w = fr.shape[:2]; side = int(h * 0.92); cx = w // 2; y0 = int(h * 0.04)
    sq = cv2.resize(fr[y0:y0 + side, cx - side // 2:cx + side // 2], (AD, AD), interpolation=cv2.INTER_AREA)
    x0, y0_ = 36, HH - AD - 24
    S.blend(c, np.zeros((AD + 40, AD + 40, 3), np.uint8), SHADOW * fa, x0 - 20, y0_ - 20)
    S.blend(c, sq, AMASK * fa, x0, y0_)
    S.blend(c, np.full((AD, AD, 3), S.LIME, np.uint8), RING * fa, x0, y0_)

# köşe avatarı aralıkları: aynı bloktaki ardışık A satırları tek aralık; N'ye geçişte yumuşak, F'ye geçişte kesme
cruns = []
for i, it in enumerate(items):
    if it["mode"] != "A": continue
    st = it["t"] if i else 0.0; end = items[i + 1]["t"] if i + 1 < len(items) else TOTAL
    prev = items[i - 1] if i else None; nxt = items[i + 1] if i + 1 < len(items) else None
    if cruns and cruns[-1]["blk"] == it["blk"] and prev is not None and prev["mode"] == "A":
        cruns[-1]["end"] = end; cruns[-1]["fade_out"] = not (nxt and nxt["mode"] == "F")
    else:
        cruns.append(dict(blk=it["blk"], st=st, end=end, fade_in=not (prev and prev["mode"] == "F"),
                          fade_out=not (nxt and nxt["mode"] == "F")))
for r in cruns:   # avatarın konuşması bittikten kısa süre sonra çık
    a = AVT[r["blk"]]; r["end"] = min(r["end"], a["t"] + a["d"] + .35)

def frame_at(tt, caps):
    p = next((p for p in pieces if p["st"] <= tt < p["end"]), pieces[-1])
    if p["kind"] == "F":
        c = av_frame(p["blk"], tt).copy(); full = True
    else:
        c = rd(f"{S.OUT}/{p['seg']}.mp4").get(p["off"] + tt - p["st"]).copy(); full = False
    r = next((r for r in cruns if r["st"] - (.15 if r["fade_in"] else 0) <= tt < r["end"]), None)
    if r is not None and not full:
        fa = 1.0
        if r["fade_in"]: fa = min(fa, (tt - r["st"] + .15) / .25)
        if r["fade_out"]: fa = min(fa, (r["end"] - tt) / .25)
        fa = S.ease(max(0.0, min(1.0, fa)))
        if fa > 0: corner(c, av_frame(r["blk"], tt), fa)
    for (a0, a1, im) in caps:
        if a0 <= tt < a1:
            al = S.ease(min((tt - a0) / .15, (a1 - tt) / .15, 1.0))
            cx = W / 2 if (full or r is None) else (W + AD + 60) / 2
            S.overlay_rgba(c, im, cx - im.shape[1] / 2, HH - 190 + int(10 * (1 - al)), al)
            break
    return c

def chunk(k, K):
    n = int(TOTAL * FPS); n0 = n * k // K; n1 = n * (k + 1) // K
    caps = []
    for i, it in enumerate(items):
        nxt = items[i + 1]["t"] if i + 1 < len(items) else TOTAL
        caps.append((it["t"], min(nxt, it["t"] + it["d"] + .18), cap_img(it["cap"])))
    out = f"{OUTD}/part{k:02d}.mp4"
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n0, n1):
        wr.stdin.write(frame_at(i / FPS, caps).tobytes())
    wr.stdin.close(); wr.wait(); print("parça", k, "bitti", (n1 - n0) / FPS, "sn")

def final():
    parts = sorted(f for f in os.listdir(OUTD) if f.startswith("part") and f.endswith(".mp4"))
    open(f"{OUTD}/parts.txt", "w").write("".join(f"file '{OUTD}/{p}'\n" for p in parts))
    out = f"{OUTD}/tcl3_final.mp4"
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUTD}/parts.txt", "-i", f"{OUTD}/voice.wav",
                           "-filter_complex", f"[0:v]setpts=PTS/{SPEED},fps={FPS}[v];[1:a]atempo={SPEED},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]",
                           "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-shortest", "-movflags", "+faststart", out])
    print("bitti", out, round(fdur(out), 1), "sn")

if __name__ == "__main__":
    if MODE == "plan": plan()
    elif MODE == "chunk": chunk(int(sys.argv[4]), int(sys.argv[5]))
    elif MODE == "final": final()
