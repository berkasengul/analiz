import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = '/tmp/claude-0/-home-user-analiz/c729780a-c635-538d-8391-9f6c4dd511f3/scratchpad/'
W, H = 1280, 720

# --- background (Higgsfield) ---
bg = Image.open(D + 'thumb4/bg0.png').convert('RGB')
s = H / bg.height
bg = bg.resize((round(bg.width * s), H), Image.LANCZOS).crop((0, 0, W, H))
bga = np.array(bg).astype(np.float32)

# --- real site into laptop screen ---
site = Image.open(D + 'thumb/new.png').convert('RGB')
sw, sh = site.size
cw = int(sh * 1.6)
site = site.crop((720, 90, 1920, 840)); cw, sh = 1200, 750
sa = np.array(site).astype(np.float32)
src = np.float32([[0, 0], [cw, 0], [cw, sh], [0, sh]])
dst = np.float32([[980, 265], [1325, 265], [1288, 551], [938, 511]]) * s
M = cv2.getPerspectiveTransform(src, dst)
warp = cv2.warpPerspective(sa, M, (W, H), flags=cv2.INTER_AREA)
msk = cv2.warpPerspective(np.ones((sh, cw), np.float32), M, (W, H))
msk = cv2.GaussianBlur(msk, (3, 3), 0)[..., None]
warp = np.clip(warp * 1.12 + 8, 0, 255)
bga = bga * (1 - msk) + warp * msk
# screen glow onto desk/wall
glow = cv2.GaussianBlur(msk[..., 0], (0, 0), 40)[..., None]
bga = bga + glow * np.array([30, 45, 70], np.float32) * 0.6

# darken left/top for text + subject separation
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1 - 0.45 * np.clip((1 - yy / 330), 0, 1) * np.clip((1 - xx / 1400), 0.3, 1)
bga *= vig[..., None]
edge = 1 - 0.35 * (((xx - W / 2) / (W / 2)) ** 2 * 0.5 + ((yy - H / 2) / (H / 2)) ** 2 * 0.5)
bga *= np.clip(edge, 0.6, 1)[..., None]

# --- person (user's real photo) ---
per = Image.open('/home/user/analiz/video/turkish-coffee-lady-kapak-2.jpg').convert('RGB')
pm = Image.open(D + 'thumb4/pmask2.png').convert('L')
PS = 0.85
per = per.resize((round(1280 * PS), round(720 * PS)), Image.LANCZOS)
pm = pm.resize(per.size, Image.LANCZOS)
pa = np.array(per).astype(np.float32)
pma = np.array(pm).astype(np.float32) / 255
yy2, xx2 = np.mgrid[0:pa.shape[0], 0:pa.shape[1]]
yel = (pa[...,1] > 140) & (pa[...,2] < 75) & (pa[...,0] - pa[...,2] > 120) & (xx2 > 470 * PS) & (yy2 > 470 * PS)
yel = cv2.dilate(yel.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
pma[yel] = 0
lum = pa.mean(2)
pma[(lum < 55) & (xx2 < 228 * PS) & (yy2 > 240 * PS) & (yy2 < 430 * PS)] = 0
pma = cv2.morphologyEx(pma, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
# rebuild lower-right sleeve edge as a smooth curve
r0 = int(470 * PS)
hard = pma > .5
edges = []
for r in range(r0, pma.shape[0]):
    xs = np.where(hard[r, :int(700 * PS)])[0]
    edges.append(xs.max() if len(xs) else 0)
edges = np.array(edges, np.float32)
from scipy.ndimage import minimum_filter1d, gaussian_filter1d
edges = gaussian_filter1d(minimum_filter1d(edges, 61, mode='nearest'), 12, mode='nearest') - 3
for i, r in enumerate(range(r0, pma.shape[0])):
    e = edges[i]
    xs = np.arange(pma.shape[1])
    ramp = np.clip((e - xs) / 3 + .5, 0, 1)
    region = xs > 380 * PS
    pma[r, region] = ramp[region]
# fill yellow/holes inside with inpainted fleece, then desaturate fringe
hole = ((pma > .3) & ((~hard) | yel)).astype(np.uint8)
hole[:r0] = 0
pa = cv2.inpaint(np.clip(pa, 0, 255).astype(np.uint8), cv2.dilate(hole, np.ones((5, 5), np.uint8)), 6, cv2.INPAINT_TELEA).astype(np.float32)
band = (yy2 > r0) & (xx2 > 400 * PS)
g = pa.mean(2, keepdims=True)
warm = ((pa[..., 1] > pa[..., 2] + 40) & band)[..., None]
pa = np.where(warm, g * .6 + pa * .4 + np.array([8, 6, 0]), pa)
pma = cv2.GaussianBlur(pma, (3, 3), 0)
ox, oy = -45, H - per.height
# warm rim from right + slight cool fill to sit in night scene
ph, pw = pma.shape
er = cv2.erode((pma > .5).astype(np.uint8), np.ones((9, 9), np.uint8), iterations=2).astype(np.float32)
rim = np.clip(pma - cv2.GaussianBlur(er, (0, 0), 6), 0, 1)
gx = np.linspace(0, 1, pw)[None, :] ** 1.5
pa = pa * 0.94 + rim[..., None] * gx[..., None] * np.array([255, 150, 70]) * 0.55
pa = np.clip(pa, 0, 255)
canvas = bga.copy()
# drop shadow behind person
sh_m = np.zeros((H, W), np.float32)
sh_m[oy:oy + ph, max(ox, 0):ox + pw] = pma[:, -ox:] if ox < 0 else pma
sh_m = cv2.GaussianBlur(np.roll(sh_m, 14, axis=1), (0, 0), 18)
canvas *= (1 - 0.55 * sh_m)[..., None]
pm_full = np.zeros((H, W), np.float32); pfull = np.zeros((H, W, 3), np.float32)
x0 = max(ox, 0); cx = -ox if ox < 0 else 0
pm_full[oy:oy + ph, x0:x0 + pw - cx] = pma[:, cx:]
pfull[oy:oy + ph, x0:x0 + pw - cx] = pa[:, cx:]
canvas = canvas * (1 - pm_full[..., None]) + pfull * pm_full[..., None]
img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))

# --- text ---
d = ImageDraw.Draw(img)
F = '/usr/share/fonts/opentype/inter/Inter-BlackItalic.otf'

def txt(xy, t, size, fill, stroke=10, shadow=True, anchor='la'):
    f = ImageFont.truetype(F, size)
    if shadow:
        sh = Image.new('L', img.size, 0)
        ImageDraw.Draw(sh).text((xy[0] + 8, xy[1] + 10), t, font=f, fill=255, stroke_width=stroke, anchor=anchor)
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        img.paste(Image.new('RGB', img.size, (0, 0, 0)), (0, 0), sh.point(lambda v: int(v * .8)))
    d2 = ImageDraw.Draw(img)
    d2.text(xy, t, font=f, fill=fill, stroke_width=stroke, stroke_fill=(10, 10, 10), anchor=anchor)
    return d2.textbbox(xy, t, font=f, stroke_width=stroke, anchor=anchor)

# "1 SİTE =" tag
tag_f = ImageFont.truetype(F, 52)
tb = d.textbbox((0, 0), '1 SİTE =', font=tag_f)
tw, th = tb[2] - tb[0], tb[3] - tb[1]
TX, TY = 560, 34
tag = Image.new('RGBA', (tw + 44, th + 30), (0, 0, 0, 0))
ImageDraw.Draw(tag).rounded_rectangle((0, 0, tw + 43, th + 29), 12, fill=(255, 255, 255, 255))
ImageDraw.Draw(tag).text((22 - tb[0], 15 - tb[1]), '1 SİTE =', font=tag_f, fill=(15, 15, 15))
tag = tag.rotate(3, expand=True, resample=Image.BICUBIC)
img.paste(tag, (TX, TY), tag)

# big number with yellow gradient
f = ImageFont.truetype(F, 150)
L = Image.new('L', img.size, 0)
ImageDraw.Draw(L).text((W - 30, 92), '35.000 TL', font=f, fill=255, anchor='ra')
bb = L.getbbox()
sh = Image.new('L', img.size, 0)
ImageDraw.Draw(sh).text((W - 22, 104), '35.000 TL', font=f, fill=255, stroke_width=14, anchor='ra')
img.paste(Image.new('RGB', img.size, (0, 0, 0)), (0, 0), sh.filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(v * .85)))
ImageDraw.Draw(img).text((W - 30, 92), '35.000 TL', font=f, fill=(0, 0, 0), stroke_width=12, stroke_fill=(10, 10, 10), anchor='ra')
grad = np.zeros((H, W, 3), np.float32)
t = np.clip((np.arange(H) - bb[1]) / max(1, bb[3] - bb[1]), 0, 1)[:, None]
top, bot = np.array([255, 241, 90]), np.array([255, 176, 0])
grad[:] = (top * (1 - t) + bot * t)[:, None, :][:, 0][:, None, :]
img.paste(Image.fromarray(grad.astype(np.uint8)), (0, 0), L)
# underline swoosh
d = ImageDraw.Draw(img)
d.line([(bb[0] + 10, bb[3] + 30), (bb[2], bb[3] + 18)], fill=(10, 10, 10), width=16)
d.line([(bb[0] + 10, bb[3] + 30), (bb[2], bb[3] + 18)], fill=(255, 200, 0), width=8)

# --- logos (Claude + Higgsfield) near head ---
k = Image.open('/home/user/analiz/video/turkish-coffee-lady-kapak.jpg').convert('RGB').crop((449, 57, 557, 167))
hf = Image.open(D + 'thumb2/logo/apple.png').convert('RGBA')

def rounded(im, sz, r):
    im = im.convert('RGBA').resize((sz, sz), Image.LANCZOS)
    m = Image.new('L', (sz, sz), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sz - 1, sz - 1), r, fill=255)
    im.putalpha(m); return im

def place(icon, x, y, rot):
    icon = icon.rotate(rot, expand=True, resample=Image.BICUBIC)
    a = icon.split()[3]
    shd = Image.new('RGBA', icon.size, (0, 0, 0, 0)); shd.putalpha(a.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * .7)))
    img.paste(shd, (x + 6, y + 10), shd)
    img.paste(icon, (x, y), icon)

place(rounded(k, 92, 22), 455, 290, 7)
place(rounded(hf, 92, 22), 465, 398, -6)

img = img.filter(ImageFilter.UnsharpMask(1.2, 40, 2))
img.save(D + 'thumb4/out.jpg', quality=95)
