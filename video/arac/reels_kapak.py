"""Reels kapağı (1080x1920). Profil ızgarası ortadaki 1080x1440'ı gösterir; yazılar o alanda kalır.
Kullanım: python3 reels_kapak.py <avatar.mp4> <Montserrat.ttf> <logo klasörü (yt/orb/cl png)> <çıktı.jpg> [kare sn]
Kare: ağız kapalı, gözler açık olan an (14.45 sn)."""
import sys, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
AV, FONT, LOGO, OUT = sys.argv[1:5]
TS = sys.argv[5] if len(sys.argv) > 5 else "14.45"
W, H = 1080, 1920
YEL, WHITE, INK = (252, 207, 1), (253, 253, 253), (14, 12, 10)
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", TS, "-i", AV, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                     capture_output=True, check=True).stdout
img = Image.frombytes("RGB", (W, H), raw).convert("RGBA")
yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
dark = np.clip((760 - yy) / 760, 0, 1) * 0.55
ov = Image.fromarray((np.dstack([np.zeros((H, W, 3)), dark * 255])).astype(np.uint8), "RGBA")
img.alpha_composite(ov)
def font(sz):
    f = ImageFont.truetype(FONT, sz); f.set_variation_by_name("Black"); return f
d = ImageDraw.Draw(img)
# REELS_KAPAK_YAZI="1. satır|2. satır" (varsayılan: KAMERA YOK|VİDEO VAR!), REELS_KAPAK_LOGO="orb,cl"
L1, L2 = os.environ.get("REELS_KAPAK_YAZI", "KAMERA YOK|VİDEO VAR!").split("|")
for txt, col, y, sz in [(L1, WHITE, 368, 130), (L2, YEL, 505, 150)]:
    f = font(sz)
    while f.getlength(txt) > 980: sz -= 6; f = font(sz)
    d.text((W / 2, y), txt, font=f, fill=col, anchor="mt", stroke_width=10, stroke_fill=INK)
# logolar: YouTube + HeyGen + Claude
logos = [Image.open(f"{LOGO}/{n}.png").convert("RGBA") for n in os.environ.get("REELS_KAPAK_LOGO", "yt,orb,cl").split(",")]
h = 80; logos = [l.resize((int(l.width * h / l.height), h), Image.LANCZOS) for l in logos]
pf = font(70); gap = 30; pw = pf.getlength("+")
tw = sum(l.width for l in logos) + (len(logos) - 1) * (pw + 2 * gap); x = (W - tw) / 2; y = 262
for i, l in enumerate(logos):
    img.alpha_composite(l, (int(x), y)); x += l.width
    if i < len(logos) - 1:
        d.text((x + gap, y + h / 2), "+", font=pf, fill=WHITE, anchor="lm", stroke_width=5, stroke_fill=INK); x += pw + 2 * gap
img.convert("RGB").save(OUT, quality=92)
print(OUT)
