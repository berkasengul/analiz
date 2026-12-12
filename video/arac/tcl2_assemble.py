# TCL v2 videosu: zaman çizelgesi + görüntü + köşe avatarı + alt yazı + ses → final mp4
import json, os, subprocess, sys, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__))
REPO = "/home/user/analiz/video/arac"; sys.path.insert(0, REPO)
from tcl2_script import BLOCKS
sys.path.insert(0, H)
import seg as S

TTS = f"{REPO}/tcl2_tts"; AV = f"{H}/avatar"; OUTD = f"{H}/final"; os.makedirs(OUTD, exist_ok=True)
SR = 44100; FPS = 30; W, HH = 1920, 1080
GAP, BGAP, START, TAIL = 0.42, 0.55, 0.25, 1.6

def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
def load(f):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]), np.int16)

# ---------------- zaman çizelgesi
ablk = json.load(open(f"{TTS}/avatar_blocks.json"))
t = START; items = []; chunks = []; avatars = []
for b, (who, lines) in enumerate(BLOCKS):
    if who == "N":
        for j, (txt, cap, segn, off) in enumerate(lines):
            a = load(f"{TTS}/n_{b}.{j}.wav"); d = len(a) / SR
            items.append(dict(t=t, d=d, cap=cap, seg=segn, off=off, who="N")); chunks.append((t, a)); t += d + GAP
    else:
        info = ablk[str(b)]; a = load(f"{TTS}/blk_{b}.wav"); chunks.append((t, a))
        avatars.append(dict(b=b, t=t, d=len(a) / SR))
        for j, (txt, cap, segn, off) in enumerate(lines):
            items.append(dict(t=t + info["lines"][j]["t"], d=info["lines"][j]["d"], cap=cap, seg=segn, off=off, who="A"))
        t += len(a) / SR + GAP
    t += BGAP - GAP
TOTAL = t + TAIL
print("toplam", round(TOTAL, 1), "sn =", round(TOTAL / 60, 2), "dk")

mix = np.zeros(int(TOTAL * SR) + SR, np.int32)
for st, a in chunks: k = int(st * SR); mix[k:k + len(a)] += a
mix = np.clip(mix, -32768, 32767).astype(np.int16)
with wave.open(f"{OUTD}/voice.wav", "wb") as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(mix.tobytes())

# ---------------- görüntü parçaları: her satır bir sonraki satıra kadar sürer
segdur = {}; play = {}; pieces = []
for i, it in enumerate(items):
    end = items[i + 1]["t"] if i + 1 < len(items) else TOTAL
    st = 0.0 if i == 0 else it["t"]; L = end - st
    f = f"{S.OUT}/{it['seg']}.mp4"; segdur.setdefault(it["seg"], dur(f))
    off = it["off"] if it["off"] is not None else play.get(it["seg"], 0.0)
    pieces.append((it["seg"], off, L)); play[it["seg"]] = off + L
json.dump(dict(items=items, avatars=avatars, total=TOTAL, pieces=pieces), open(f"{OUTD}/timeline.json", "w"), ensure_ascii=False, indent=1)

def frames_for(segn, off, L):
    """Parçadan L saniye kare; parça biterse son kare donar."""
    f = f"{S.OUT}/{segn}.mp4"; n = int(round(L * FPS)); got = 0; last = None
    for fr in S.reader(f, off, L + .1, (W, HH)):
        if got >= n: break
        last = fr; got += 1; yield fr
    if last is None:  # başlangıç parçanın sonunu geçtiyse son kareyi tut
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
        last = next(S.reader(f, max(0, d - .2), .2, (W, HH)))
    while got < n: got += 1; yield last

# ---------------- alt yazı: "metin *vurgu*"
CF = S.F("InterTight800", 52)
def cap_img(cap):
    parts = []; hl = False
    for k, p in enumerate(cap.split("*")):
        if p: parts.append((p, k % 2 == 1))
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

# ---------------- köşe avatarı: sol alt, yuvarlak, ~400 px
AD = 400
yy, xx = np.mgrid[0:AD, 0:AD]; rr = np.sqrt((xx - AD / 2 + .5) ** 2 + (yy - AD / 2 + .5) ** 2)
AMASK = np.clip(AD / 2 - rr, 0, 1).astype(np.float32)[..., None]
RING = ((rr > AD / 2 - 5) & (rr < AD / 2)).astype(np.float32)[..., None]
def av_frames(b):
    f = f"{AV}/av_{b}.mp4"; w, h = S.probe(f)
    side = int(h * 0.92); cx = w // 2; y0 = int(h * 0.04)   # geniş kadraj: baş, omuz, eller
    for fr in S.reader(f, 0, 999, (w, h)):
        sq = fr[y0:y0 + side, cx - side // 2:cx + side // 2]
        yield cv2.resize(sq, (AD, AD), interpolation=cv2.INTER_AREA)

def render(out, preview=None):
    n = int(TOTAL * FPS) if preview is None else int(preview * FPS)
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-",
                           "-i", f"{OUTD}/voice.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-shortest", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    gens = (fr for (sg, off, L) in pieces for fr in frames_for(sg, off, L))
    caps = [(it["t"], it["t"] + it["d"] + GAP * .7, cap_img(it["cap"])) for it in items]
    av_it = {a["b"]: None for a in avatars}; cur_av = None; avgen = None; ci = 0
    for i in range(n):
        tt = i / FPS; fr = next(gens, None)
        if fr is None: break
        c = fr.copy()
        # avatar
        act = next((a for a in avatars if a["t"] - .15 <= tt < a["t"] + a["d"] + .35), None)
        if act is not None:
            if cur_av is not act["b"]: cur_av = act["b"]; avgen = av_frames(act["b"]); last_av = None
            # avatar videosu ses başlangıcıyla hizalı: t<start iken ilk kare
            if tt >= act["t"]:
                g = next(avgen, None); last_av = g if g is not None else last_av
            elif last_av is None:
                last_av = next(avgen, None)
            if last_av is not None:
                fa = min(1, (tt - act["t"] + .15) / .25, (act["t"] + act["d"] + .35 - tt) / .25)
                fa = S.ease(fa); x0, y0 = 36, HH - AD - 24
                sh = np.zeros((AD + 40, AD + 40, 1), np.float32); cv2.circle(sh, (AD // 2 + 20, AD // 2 + 28), AD // 2, 1.0, -1)
                sh = cv2.GaussianBlur(sh, (0, 0), 12)[..., None] * .55 * fa
                S.blend(c, np.zeros((AD + 40, AD + 40, 3), np.uint8), sh, x0 - 20, y0 - 20)
                S.blend(c, last_av, AMASK * fa, x0, y0)
                S.blend(c, np.full((AD, AD, 3), S.LIME, np.uint8), RING * fa, x0, y0)
        else:
            cur_av = None
        # alt yazı
        for (a0, a1, im) in caps:
            if a0 <= tt < a1:
                al = S.ease(min((tt - a0) / .18, (a1 - tt) / .18))
                cx = (W + (AD + 60 if act is not None else 0)) / 2
                S.overlay_rgba(c, im, cx - im.shape[1] / 2, HH - 190 + int(10 * (1 - al)), al)
                break
        wr.stdin.write(c.tobytes())
    wr.stdin.close(); wr.wait(); print("bitti", out)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "plan": sys.exit()
    pv = float(sys.argv[2]) if len(sys.argv) > 2 else None
    render(sys.argv[1] if len(sys.argv) > 1 else f"{OUTD}/tcl2_final.mp4", pv)
