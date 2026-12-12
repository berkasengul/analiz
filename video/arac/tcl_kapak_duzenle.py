import numpy as np, cv2
from PIL import Image, ImageFilter
img = cv2.imread('src.jpg'); H, W = img.shape[:2]

# 1) PROJE yazısını sil
b, g, r = [img[..., i].astype(int) for i in range(3)]
box = np.zeros((H, W), bool); box[176:326, 720:1162] = True
white = (np.minimum(np.minimum(r, g), b) > 120) & (np.abs(r - b) < 60)
grey = (np.minimum(np.minimum(r, g), b) > 70) & (np.abs(r - b) < 35) & (np.abs(r - g) < 35)   # yazının gri gölge/kabartması
yellow = (r > 170) & (g > 140) & (b < 120)
m = (box & (white | grey) & ~yellow).astype(np.uint8) * 255
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
m = cv2.dilate(m, np.ones((23, 23), np.uint8))
sh = np.zeros_like(m); sh[8:, 8:] = m[:-8, :-8]; m = np.maximum(m, sh)   # sağ-alta düşen gölge
# sarı alt çizgiyi koru
orig = img.copy(); ykeep = cv2.dilate(((yellow) & (np.arange(H)[:, None] < 235)).astype(np.uint8) * 255, np.ones((3, 3), np.uint8))
# zemini çevredeki halkadan 2. dereceden bir yüzeyle tahmin et (sarı ve parlak laptop kenarı hariç)
ring = cv2.dilate(m, np.ones((61, 61), np.uint8)) > 0
ring &= m == 0
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
excl = yellow | (hsv[..., 2] > 150)
excl = cv2.dilate(excl.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
ys, xs = np.where(ring & ~excl)
def A(x, y):
    x = (x - 940) / 220.0; y = (y - 250) / 80.0
    return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], 1)
coef = [np.linalg.lstsq(A(xs.astype(float), ys.astype(float)), img[ys, xs, c].astype(float), rcond=None)[0] for c in range(3)]
my, mx = np.where(m > 0)
fill = img.copy().astype(np.float32)
P = A(mx.astype(float), my.astype(float))
for c in range(3): fill[my, mx, c] = P @ coef[c]
core = (m > 0).astype(np.float32)
m = cv2.dilate(m, np.ones((15, 15), np.uint8))
my, mx = np.where(m > 0); P = A(mx.astype(float), my.astype(float))
for c in range(3): fill[my, mx, c] = P @ coef[c]
mf = np.maximum(cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 11), core)[..., None]
noise = np.random.default_rng(3).normal(0, 2.0, img.shape)
img = np.clip(img * (1 - mf) + (cv2.GaussianBlur(fill, (0, 0), 3) + noise) * mf, 0, 255).astype(np.uint8)
ya = (cv2.GaussianBlur(ykeep.astype(np.float32) / 255, (0, 0), 1.2))[..., None]
img = np.clip(img * (1 - ya) + orig * ya, 0, 255).astype(np.uint8)
cv2.imwrite('mask_proje.png', m)

# 2) kişi: doğal gün ışığı (parlamayı azalt, tonu nötrle, hafif netlik)
pm = cv2.imread('pmask.png', 0).astype(np.float32) / 255
pm = cv2.GaussianBlur(pm, (0, 0), 3)[..., None]
lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
L, A_, B_ = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
L = L + 0.55 * (L - cv2.GaussianBlur(L, (0, 0), 1.0))           # hafif netlik
L = L + 0.10 * (L - cv2.GaussianBlur(L, (0, 0), 14))            # az yerel kontrast
k = 158.0; L = np.where(L > k, k + (L - k) * 0.70, L)            # parlak alanları bastır (ceket, alın)
L = 124 + (L * 0.97 - 124) * 1.06                                                     # genel pozlama biraz aşağı
A_ = A_ * 0.88 - 1.0; B_ = B_ * 0.80 - 4.0                       # daha az sarı/turuncu, gün ışığı nötr
lab2 = np.stack([np.clip(L, 0, 255), np.clip(A_ + 128, 0, 255), np.clip(B_ + 128, 0, 255)], -1)
nat = cv2.cvtColor(lab2.astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
img = np.clip(img * (1 - pm) + nat * pm, 0, 255).astype(np.uint8)

# 3) Higgsfield logosu
pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert('RGBA')
x0, y0, x1, y1 = 466, 225, 571, 332
pad = 6; sz = max(x1 - x0, y1 - y0) + 2 * pad
# eski karonun yerini koyu zeminle kapat (parıltı dahil)
bgpatch = pil.crop((x0 - 30, y0 - 30, x1 + 30, y1 + 30)).filter(ImageFilter.GaussianBlur(40))
cover = Image.new('L', bgpatch.size, 0); from PIL import ImageDraw
ImageDraw.Draw(cover).rounded_rectangle([18, 18, bgpatch.width - 18, bgpatch.height - 18], 30, fill=255)
cover = cover.filter(ImageFilter.GaussianBlur(6))
pil.paste(bgpatch, (x0 - 30, y0 - 30), cover)
logo = Image.open('logo/apple.png').convert('RGBA').resize((sz, sz), Image.LANCZOS)
cx, cy = (x0 + x1) // 2, (y0 + y1) // 2; lx, ly = cx - sz // 2, cy - sz // 2
glow = Image.new('RGBA', (sz + 60, sz + 60), (0, 0, 0, 0))
gl = Image.new('RGBA', logo.size, (255, 255, 255, 0)); gl.putalpha(logo.getchannel('A').point(lambda a: int(a * .75)))
glow.alpha_composite(gl, (30, 30)); glow = glow.filter(ImageFilter.GaussianBlur(9))
pil.alpha_composite(glow, (lx - 30, ly - 30)); pil.alpha_composite(logo, (lx, ly))
pil.convert('RGB').save('thumb_edit.jpg', quality=95)
print('ok', sz)
