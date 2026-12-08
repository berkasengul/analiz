# Son sahne: Higgsfield karesindeki boş tenekenin yerine 500 g tenekeyi tam karşıdan (göz hizası) işler.
# Teneke görüntüsü sitenin 3D modelinden alınır (kaynak/higgsfield/teneke-3d.png: gerçek etiket dokusu,
# site/_render.html ile three.js çıktısı).
# Sahnenin ışığı (yatay parlaklık profili ve renk) tenekeye aktarılır, önündeki fincan tabağı korunur.
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd

S = 2                                    # 1344x752 -> 2688x1504
bg = Image.open('kaynak/higgsfield/kare-son-b.png').convert('RGB')
bg = bg.resize((bg.width * S, bg.height * S), Image.LANCZOS)
bg = bg.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
B = np.asarray(bg).astype(float)

# yer tutucu teneke (1344 karesinde) 683..901 x 202..630 (kapak taşmasın diye 3 px geniş)
X0, X1, Y0, Y1 = [v * S for v in (680, 904, 201, 631)]
tin = Image.open('kaynak/higgsfield/teneke-3d.png').convert('RGBA')
tin = tin.crop(tin.getchannel('A').getbbox())
H = Y1 - Y0; W = round(H * tin.width / tin.height)
cx = (X0 + X1) // 2; X0 = cx - W // 2; X1 = X0 + W
tin = tin.resize((W, H), Image.LANCZOS)
T = np.asarray(tin).astype(float)
rgb, a = T[..., :3], T[..., 3] / 255

# sahnedeki yer tutucunun ışığı
P = B[Y0:Y1, X0:X1]
lumP = P.mean(2)
# fincan / tabak gibi öndeki nesneler: sarı-altın olmayan pikseller (yalnızca sağ alt köşede ara)
r, g, b = P[..., 0], P[..., 1], P[..., 2]
notgold = (b > g * 0.92) | ((r - b) < 45)
occ = np.zeros_like(notgold)
yy, xx = np.mgrid[0:H, 0:W]
zone = (xx > W * 0.55) & (yy > H * 0.86)
occ = notgold & zone
occ = nd.binary_closing(occ, iterations=3 * S)
occ = nd.binary_fill_holes(occ)
occ = nd.binary_opening(occ, iterations=S)
# tabağın üst kenarı bir elips yayı: sütun başına en üst örtülü satırdan aşağısını kapat
cols = np.where(occ.any(0))[0]
occ2 = np.zeros_like(occ)
for c in cols:
    top = np.argmax(occ[:, c]); occ2[top:, c] = True
occ = nd.gaussian_filter(occ2.astype(float), 0.8 * S)

# ışık aktarımı: gövde bölgesindeki yatay profil
body = slice(int(H * 0.18), int(H * 0.92))
prof = lumP[body].mean(0)
prof = nd.gaussian_filter1d(prof, 6 * S)
prof = prof / prof[int(W * 0.25):int(W * 0.75)].mean()
tinL = rgb.mean(2)
tprof = (tinL[body] * a[body]).sum(0) / np.maximum(a[body].sum(0), 1)
tprof = nd.gaussian_filter1d(tprof, 6 * S); tprof = tprof / tprof[int(W * 0.25):int(W * 0.75)].mean()
shade = np.clip(prof / np.maximum(tprof, 0.3), 0.55, 1.35) ** 0.75
# dikey: alt kısım tepsiye yakın biraz koyu, üst kapak pencere ışığıyla hafif parlak
vert = np.linspace(1.04, 0.9, H)[:, None]
out = rgb * shade[None, :, None] * vert[..., None]
# renk: yer tutucunun gövde rengine doğru (sıcak gün batımı)
mP = P[body].reshape(-1, 3).mean(0)
mT = (rgb[body] * a[body][..., None]).reshape(-1, 3).sum(0) / a[body].sum()
gain = (mP / mT) ** 0.45
out = out * gain
# sağ ve sol kenarda gün batımı kontur ışığı
edge = np.clip(1 - np.abs((xx / W) * 2 - 1) * 1.0, 0, 1)
rim = np.clip((np.abs((xx / W) * 2 - 1) - 0.86) / 0.14, 0, 1) ** 2
out = out + rim[..., None] * np.array([70, 38, 10.]) * a[..., None]
out = np.clip(out, 0, 255)

# kenar: 1 px içe yumuşat
alpha = nd.gaussian_filter(a, 0.6) * (1 - occ)
C = B.copy()
# gerçek tenekenin dışında kalan yer tutucu kenarı: tepsi hizasının üstünde, yandaki flu arka planla doldur
M = 5 * S
cover = np.zeros((Y1 - Y0, X1 - X0 + 2 * M))
cover[:, M:M + W] = alpha
for yy_ in range(0, int(H * 0.7)):
    y = Y0 + yy_
    row = cover[yy_]
    idx = np.where(row > 0.5)[0]
    if not len(idx): continue
    l, r = idx[0] + X0 - M, idx[-1] + X0 - M
    srcL, srcR = B[y, X0 - M - 2], B[y, X1 + M + 2]
    for x in range(X0 - M, l):
        C[y, x] = srcL
    for x in range(r + 1, X1 + M):
        C[y, x] = srcR
B2 = C.copy()
# dolgu çizgilerini dikeyde hafif yumuşat
for xs_ in (slice(X0 - M, X0 + 8 * S), slice(X1 - 8 * S, X1 + M)):
    C[Y0:Y0 + int(H * 0.7), xs_] = nd.gaussian_filter(B2[Y0:Y0 + int(H * 0.7), xs_], (1.5 * S, 0.5 * S, 0))
reg = C[Y0:Y1, X0:X1]
C[Y0:Y1, X0:X1] = reg * (1 - alpha[..., None]) + out * alpha[..., None]
im = Image.fromarray(np.clip(C, 0, 255).astype(np.uint8))
im.save('kaynak/higgsfield/kare-final-teneke.png')
# kontrol kırpımı
im.crop((X0 - 120, Y0 - 80, X1 + 160, Y1 + 120)).save('/tmp/claude-0/s/759330099047/scratchpad/son-kirp.png')
print('tin box at 1920x1080 scale:', [round(v / (bg.width) , 4) for v in (X0, X1)], [round(v / bg.height, 4) for v in (Y0, Y1)])
