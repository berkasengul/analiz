# Açılış filmi: kavurma klibi (Higgsfield) -> yoğunlaşan buhar -> buhar dağılırken son sahne
# (kare-final-teneke.png, gerçek teneke işlenmiş) üzerinde tenekeden geriye kamera hareketi.
# Kaydırmayla sarılacağı için 6 karede bir anahtar kare.  Çalıştır: python3 kaynak/film.py
import subprocess, os, tempfile, math
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
FPS, W, H = 24, 1920, 1080
CLIP = 'kaynak/higgsfield/klip-a-kavrum.mp4'
FINAL = Image.open('kaynak/higgsfield/kare-final-teneke.png').convert('RGB')
OUT = 'site/film'
DUR = 15.4
# zaman çizelgesi (sn)
STEAM_UP = (8.2, 9.6)      # buhar yoğunlaşır
XF = (9.4, 9.85)           # buharın içinde klipten son sahneye geçiş
STEAM_DOWN = (9.7, 12.2)   # buhar tutam tutam dağılır
ZOOM = (9.4, 13.7, 1.34)   # tenekeden geri çekilme: başlangıç, bitiş, ilk yakınlık
FOCUS = (0.59, 0.56)       # yakınlaşma merkezi (teneke)

def smooth(a, b, t):
    x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)
def ease_io(x):  # yumuşak başlayıp yumuşak biten
    x = min(1, max(0, x)); return 0.5 - 0.5 * math.cos(math.pi * x)

# klip kareleri
dec = subprocess.run(['ffmpeg', '-v', 'error', '-i', CLIP, '-an', '-vf',
                      f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS}',
                      '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
clip = np.frombuffer(dec, np.uint8).reshape(-1, H, W, 3)
print('klip kareleri', len(clip))

# buhar dokuları: farklı ölçeklerde yumuşak gürültü, yukarı doğru akar
rng = np.random.default_rng(7)
LW, LH = 480, 270
def layer(h, w, s):
    n = nd.gaussian_filter(rng.standard_normal((h, w)), s, mode='wrap'); return (n - n.mean()) / n.std()
L1 = layer(1400, 760, (34, 22)); L2 = layer(1400, 760, (15, 10)); L3 = layer(1400, 760, (7, 5))   # dikeyde uzun: yükselen tutamlar
def steam_field(t):
    k = t * FPS
    def win(L, vy, vx, ox):
        y = int(800 - k * vy) % (L.shape[0] - LH); x = int(ox + math.sin(t * 0.7 + ox) * 20 + k * vx) % (L.shape[1] - LW)
        return L[y:y + LH, x:x + LW]
    n = 0.68 * win(L1, 2.6, 0.3, 40) + 0.26 * win(L2, 4.2, -0.5, 130) + 0.06 * win(L3, 6.0, 0.8, 220)
    n = 0.5 + 0.24 * n
    # alttan yükselen buhar: alt kısım daha yoğun
    yy = np.linspace(0, 1, LH)[:, None]
    return np.clip(n + 0.12 * (yy - 0.5), 0, 1)
WARM_LO = np.array([232, 178, 120.]); WARM_HI = np.array([255, 242, 220.])

def final_frame(t):
    z0 = ZOOM[2]
    e = ease_io((t - ZOOM[0]) / (ZOOM[1] - ZOOM[0]))
    z = z0 + (1 - z0) * e
    Wm, Hm = FINAL.size
    fw = Hm * W / H if Wm / Hm > W / H else Wm
    fh = fw * H / W
    cw, ch = fw / z, fh / z
    bx, by = (Wm - fw) / 2, (Hm - fh) / 2
    x0 = bx + (fw - cw) * FOCUS[0]; y0 = by + (fh - ch) * FOCUS[1]
    return np.asarray(FINAL.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))).astype(np.float32)

tmp = tempfile.mkdtemp()
full = os.path.join(tmp, 'full.mp4')
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '12', '-preset', 'slow', '-pix_fmt', 'yuv420p', full], stdin=subprocess.PIPE)
N = round(DUR * FPS)
fin_cache = None
for f in range(N):
    t = f / FPS
    ci = min(f, len(clip) - 1)
    x = smooth(*XF, t)
    if x <= 0:
        img = clip[ci].astype(np.float32)
    else:
        fin = final_frame(t)
        img = fin if x >= 1 else clip[ci].astype(np.float32) * (1 - x) + fin * x
    level = smooth(*STEAM_UP, t) * (1 - smooth(*STEAM_DOWN, t))
    if level > 0.002:
        n = steam_field(t)
        w = np.clip((n - 0.28) / 0.5, 0, 1); w = w * w * (3 - 2 * w)
        a = (level ** 1.2) * (0.2 + 0.52 * w)
        col = WARM_LO[None, None] + (WARM_HI - WARM_LO)[None, None] * w[..., None]
        A = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32)[..., None] / 255
        Cc = np.asarray(Image.fromarray(col.astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32)
        # buharın arkasında hafif ışıma
        # buharın ardındaki görüntü dağılır ve ışır
        r = 15 * level ** 1.5
        if r > 0.6:
            img = np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
        glow = 1 + 0.3 * level
        img = np.clip(img * glow + 26 * level, 0, 255) * (1 - A) + Cc * A
    enc.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
    if f % 48 == 0: print('kare', f, '/', N, flush=True)
enc.stdin.close(); enc.wait()

for w_, crf in ((1920, 23), (1280, 24)):
    h_ = w_ * 9 // 16
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', full, '-vf', f'scale={w_}:{h_}:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow',
                    '-crf', str(crf), '-g', '6', '-keyint_min', '6', '-sc_threshold', '0', '-bf', '0', '-pix_fmt', 'yuv420p',
                    '-movflags', '+faststart', '-an', f'{OUT}/acilis-{w_}.mp4'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', full, '-frames:v', '1', '-q:v', '3', f'{OUT}/acilis-poster.jpg'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-sseof', '-0.1', '-i', full, '-frames:v', '1', '-q:v', '3', f'{OUT}/acilis-son.jpg'], check=True)
print('süre', subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{OUT}/acilis-1920.mp4'], capture_output=True, text=True).stdout)
