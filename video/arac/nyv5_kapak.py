# "Nasıl yapıyorum" kapakları: kullanıcının kapağına (KAMERAM BİLE YOK) HeyGen logosu eklenir, 3 türev üretilir.
# Girdi klasörü: src.jpg (orijinal kapak), plate.png (yazı ve logoları silinmiş zemin), orb.png (HeyGen'in resmi logosu,
# heygen.com'daki SVG'den), Montserrat.ttf. Logolar (YouTube, Claude) orijinal kapaktan zemin farkıyla kesilir.
# Kullanım: python3 nyv5_kapak.py <girdi klasörü> <çıktı klasörü>
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D, OUT = sys.argv[1], sys.argv[2]
WHITE, YELLOW, INK = (253, 253, 253), (252, 207, 1), (14, 12, 10)
src = cv2.cvtColor(cv2.imread(f"{D}/src.jpg"), cv2.COLOR_BGR2RGB).astype(np.float32)
plate = cv2.cvtColor(cv2.imread(f"{D}/plate.png"), cv2.COLOR_BGR2RGB)
FONT = f"{D}/Montserrat.ttf"

def font(size, w="ExtraBold"):
    f = ImageFont.truetype(FONT, size); f.set_variation_by_name(w); return f

def cut(x0, y0, x1, y1):
    """Orijinal kapaktan logo keser: kenar piksellerinden zemin rengi → alfa, rengi zeminden ayırır."""
    s = src[y0:y1, x0:x1]
    edge = np.concatenate([s[0], s[-1], s[:, 0], s[:, -1]]); bgc = np.median(edge, 0)
    a = np.clip((np.abs(s - bgc).max(2) - 22) / 60, 0, 1)
    c = np.clip((s - (1 - a[..., None]) * bgc) / np.maximum(a[..., None], 1e-3), 0, 255)
    return Image.fromarray(np.dstack([c, a * 255]).astype(np.uint8), "RGBA")

YT = cut(325, 195, 572, 380)
CL = cut(695, 185, 900, 392)
ORB = Image.open(f"{D}/orb.png").convert("RGBA")

def fit(im, h):
    bb = im.getbbox(); im = im.crop(bb); return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)

def plus(h):
    im = Image.new("RGBA", (h, h)); d = ImageDraw.Draw(im); t = max(6, h // 6); m = h // 2
    d.rectangle([m - t // 2, 4, m + t // 2, h - 4], fill=WHITE); d.rectangle([4, m - t // 2, h - 4, m + t // 2], fill=WHITE)
    return im

def logo_row(base, logos, cx, cy, h, gap=34):
    items = []
    for k, lg in enumerate(logos):
        if k: items.append(plus(int(h * .34)))
        items.append(fit(lg, h))
    W = sum(i.width for i in items) + gap * (len(items) - 1); x = cx - W // 2
    for i in items:
        base.alpha_composite(i, (int(x), int(cy - i.height / 2))); x += i.width + gap

def text(base, s, cx, y, size, color, w="ExtraBold", shadow=True, anchor="mt", track=0):
    f = font(size, w)
    if shadow:
        sh = Image.new("RGBA", base.size); ImageDraw.Draw(sh).text((cx + 6, y + 10), s, font=f, fill=(0, 0, 0, 170), anchor=anchor)
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(base).text((cx, y), s, font=f, fill=color, anchor=anchor)

def fit_size(s, maxw, size, w="ExtraBold"):
    while font(size, w).getlength(s) > maxw: size -= 4
    return size

def bg(flip=False):
    im = Image.fromarray(plate).convert("RGBA")
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

def vignette(base, left=True, strength=150):
    W, H = base.size; g = np.linspace(1, 0, W // 2) if left else np.linspace(0, 1, W // 2)
    a = np.zeros((H, W), np.float32)
    if left: a[:, :W // 2] = g
    else: a[:, W - W // 2:] = g
    v = Image.fromarray((a * strength).astype(np.uint8), "L")
    blk = Image.new("RGBA", base.size, (6, 5, 8, 255)); blk.putalpha(v); base.alpha_composite(blk)

def save(im, name):
    p = os.path.join(OUT, name); im.convert("RGB").resize((1920, 1080), Image.LANCZOS).save(p, quality=92); print(p)

# 1) Orijinal kapak + HeyGen logosu: YouTube + HeyGen + Claude
c = bg(); logo_row(c, [YT, ORB, CL], 612, 288, 160)
sz = fit_size("KAMERAM", 900, 190)
text(c, "KAMERAM", 612, 500, sz, WHITE); text(c, "BİLE YOK!", 612, 680, sz, YELLOW)
save(c, "nasil-yapiyorum-kapak-v5.jpg")

# 2) BU BEN DEĞİLİM: yüz sağda, "AI AVATAR" etiketi
c = bg(); vignette(c, True, 110); logo_row(c, [ORB, CL], 612, 270, 150)
sz = fit_size("DEĞİLİM!", 900, 200)
text(c, "BU BEN", 612, 450, sz, WHITE); text(c, "DEĞİLİM!", 612, 640, sz, YELLOW)
tag = "HeyGen AI AVATAR"; f = font(52, "Black"); tw = f.getlength(tag)
d = ImageDraw.Draw(c); x0, y0 = 612 - tw / 2 - 34, 870
d.rounded_rectangle([x0, y0, x0 + tw + 68, y0 + 96], 48, fill=YELLOW); d.text((612, y0 + 48), tag, font=f, fill=INK, anchor="mm")
save(c, "nasil-yapiyorum-kapak-v5-b.jpg")

# 3) TEK MESAJ = VİDEO: Claude sohbet balonu
c = bg(); logo_row(c, [ORB, CL], 612, 190, 130)
bw, bh, bx, by = 880, 230, 612 - 440, 300
sh = Image.new("RGBA", c.size); ImageDraw.Draw(sh).rounded_rectangle([bx + 8, by + 14, bx + bw + 8, by + bh + 14], 40, fill=(0, 0, 0, 160))
c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
d = ImageDraw.Draw(c); d.rounded_rectangle([bx, by, bx + bw, by + bh], 40, fill=(48, 46, 43, 255), outline=(90, 86, 80, 255), width=3)
f = font(54, "SemiBold")
d.text((bx + 50, by + 50), "HeyGen'de avatarımla", font=f, fill=WHITE); d.text((bx + 50, by + 125), "6 dakikalık video yap", font=f, fill=WHITE)
cx = bx + 50 + f.getlength("6 dakikalık video yap") + 14; d.rectangle([cx, by + 132, cx + 6, by + 190], fill=YELLOW)
sz = fit_size("TEK MESAJ", 900, 180)
text(c, "TEK MESAJ", 612, 600, sz, WHITE); text(c, "= VİDEO", 612, 780, sz, YELLOW)
save(c, "nasil-yapiyorum-kapak-v5-c.jpg")

# 4) Ayna: yüz solda, yazı sağda — KAMERA YOK / MİKROFON YOK
c = bg(True); vignette(c, False, 120); cxr = 2000 - 612
logo_row(c, [ORB, CL], cxr, 250, 140)
sz = fit_size("MİKROFON", 900, 190)
text(c, "KAMERA", cxr, 400, sz, WHITE); text(c, "MİKROFON", cxr, 580, sz, WHITE); text(c, "YOK!", cxr, 760, int(sz * 1.15), YELLOW)
save(c, "nasil-yapiyorum-kapak-v5-d.jpg")

# 5-6) HeyGen'de aynı kimlikle üretilen yeni pozlar (poz/sasirma.png, poz/kollar.png; 3840x2160)
def pose_canvas(path, x0, y0, h):
    im = Image.open(path).convert("RGBA"); w = h * 16 / 9
    return im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((2000, 1125), Image.LANCZOS)

if os.path.exists(f"{D}/poz/sasirma.png"):
    c = pose_canvas(f"{D}/poz/sasirma.png", 820, 120, 1500); vignette(c, True, 140)
    logo_row(c, [ORB, CL], 470, 230, 120)
    sz = fit_size("KAMERA YOK", 820, 170)
    text(c, "KAMERA YOK", 470, 360, sz, WHITE); text(c, "VİDEO VAR!", 470, 530, sz, YELLOW)
    save(c, "nasil-yapiyorum-kapak-v5-e.jpg")
if os.path.exists(f"{D}/poz/kollar.png"):
    c = pose_canvas(f"{D}/poz/kollar.png", 1060, 150, 1500); vignette(c, True, 170)
    logo_row(c, [ORB, CL], 330, 250, 110)
    sz = fit_size("BU VİDEOYU", 600, 150)
    text(c, "BU VİDEOYU", 330, 380, sz, WHITE); text(c, "CLAUDE", 330, 530, int(sz * 1.25), YELLOW); text(c, "YAPTI", 330, 710, int(sz * 1.25), YELLOW)
    save(c, "nasil-yapiyorum-kapak-v5-f.jpg")
