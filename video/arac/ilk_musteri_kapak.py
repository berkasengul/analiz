"""İLK MÜŞTERİM / AI BULDU! kapağı.

1) Oklu karttaki sahte "NEW CLIENT OFFER" ekranını kaldırıp yerine gerçek site
   ekran görüntüsünü (Solagron çilek sayfası) perspektifle oturtur.
2) Yüzdeki yapay görünümü azaltır: çizilmiş gibi duran gözenek kontrastını kısar, aşırı
   keskinliği alır, dudak pembeliğini kısar, yüze yandan doğal gölge verir ve
   tüm kareye aynı film grenini ekler (yüz ile arka plan aynı fotoğraf gibi olsun).

Kullanım: python3 ilk_musteri_kapak.py <klasör>   (src.jpg + site.webp içinde)
"""
import sys, os
import cv2
import numpy as np

args = [a for a in sys.argv[1:] if not a.startswith('--')]
D = args[0] if args else '.'
img = cv2.imread(os.path.join(D, 'src.jpg')).astype(np.float32)
H, W = img.shape[:2]
site = cv2.imread(os.path.join(D, 'site.webp'))

# ---------------------------------------------------------------- 1) ekran
# kartın köşeleri (kenar gradyanlarından ölçüldü, 2000x1125)
quad = np.float32([[293.5, 166.5], [815.0, 185.0], [853.0, 514.0], [319.5, 546.5]])
FW, FH = 1600, 1080            # düz kart
TB = 100                       # başlık çubuğu yüksekliği (kartın ~%9'u)
R = 30                         # köşe yarıçapı

card = np.zeros((FH, FW, 3), np.uint8)
card[:] = (49, 45, 43)          # BGR koyu gri başlık
# site: kenarlardan az kırp, içerik alanına oturt
s = site[:, 16:1656]
card[TB:] = cv2.resize(s, (FW, FH - TB), interpolation=cv2.INTER_AREA)
cv2.line(card, (0, TB - 1), (FW, TB - 1), (30, 28, 27), 3)
for i, c in enumerate([(87, 95, 255), (46, 188, 254), (64, 200, 40)]):
    cv2.circle(card, (58 + i * 46, TB // 2), 15, c, -1, cv2.LINE_AA)
cv2.rectangle(card, (560, 30), (1040, 70), (70, 66, 63), -1, cv2.LINE_AA)  # adres çubuğu
for cx in (560 + 20, 1040 - 20):
    cv2.circle(card, (cx, 50), 20, (70, 66, 63), -1, cv2.LINE_AA)

# yuvarlak köşe maskesi + ince kenar
m = np.zeros((FH, FW), np.uint8)
cv2.rectangle(m, (R, 0), (FW - R, FH), 255, -1)
cv2.rectangle(m, (0, R), (FW, FH - R), 255, -1)
for x, y in [(R, R), (FW - R, R), (R, FH - R), (FW - R, FH - R)]:
    cv2.circle(m, (x, y), R, 255, -1, cv2.LINE_AA)
edge = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((5, 5), np.uint8))
card = np.where(edge[..., None] > 0, (card * 0.4 + 150 * 0.6).astype(np.uint8), card)

# cam yansıması: sol üstten hafif beyaz
yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
gl = np.clip(1 - (xx / FW * 0.8 + yy / FH), 0, 1) ** 2 * 0.07
card = np.clip(card.astype(np.float32) * (1 - gl[..., None]) + 255 * gl[..., None], 0, 255)

# 2x tuvalde bük, sonra küçült (kenarlar yumuşak olsun)
SS = 2
small = cv2.resize(card.astype(np.uint8), (1100, int(1100 * FH / FW)), interpolation=cv2.INTER_AREA)
ms = cv2.resize(m, small.shape[1::-1], interpolation=cv2.INTER_AREA)
src_pts = np.float32([[0, 0], [small.shape[1], 0], [small.shape[1], small.shape[0]], [0, small.shape[0]]])
M = cv2.getPerspectiveTransform(src_pts, quad * SS)
wc = cv2.warpPerspective(small, M, (W * SS, H * SS), flags=cv2.INTER_LINEAR)
wa = cv2.warpPerspective(ms, M, (W * SS, H * SS), flags=cv2.INTER_LINEAR)
wc = cv2.resize(wc, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
a = cv2.resize(wa, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255

# eski kartın kenarını örtmek için altına koyu gölge, çevreye kırmızı ışık
big = cv2.GaussianBlur(a, (0, 0), 6)[..., None]
img = img * (1 - big * 0.55)
glow = cv2.GaussianBlur(a, (0, 0), 38)[..., None]
img = np.clip(img + glow * np.float32([18, 22, 95]) * (1 - a), 0, 255)
img = img * (1 - a) + wc * a

# ---------------------------------------------------------------- 2) yüz (deneysel)
# Not: filtreyle rötuş yüzü mumsu yaptı; varsayılan kapalı. Açmak için: --yuz
if '--yuz' in sys.argv:
    out = img.copy()
    # yüz + boyun bölgesi (yumuşak elips)
    fm = np.zeros((H, W), np.float32)
    cv2.ellipse(fm, (1420, 430), (205, 290), 0, 0, 360, 1, -1)
    cv2.ellipse(fm, (1440, 700), (150, 110), 0, 0, 360, 1, -1)
    fm = cv2.GaussianBlur(fm, (0, 0), 30)

    # cilt maskesi (saç/sakal/göz hariç) -> sadece burada doku yumuşatma
    hsv = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    lum = hsv[..., 2]
    skin = ((hsv[..., 0] < 22) | (hsv[..., 0] > 170)) & (lum > 95) & (hsv[..., 1] > 40)
    skin = cv2.GaussianBlur(skin.astype(np.float32), (0, 0), 4) * fm

    # a) yapay mikro-kontrast (çizilmiş gibi gözenekler): ince detayı biraz bastır
    low = cv2.GaussianBlur(out, (0, 0), 2.2)
    out = low + (out - low) * (1 - skin[..., None] * 0.35)

    # b) aşırı keskinliği al (AI netliği): yüz bölgesinde hafif bulanıklık karıştır
    soft = cv2.GaussianBlur(out, (0, 0), 0.9)
    out = out * (1 - fm[..., None] * 0.3) + soft * (fm[..., None] * 0.3)

    # c) dudak pembeliği: kırmızı/pembe doygunluğu kıs
    lip = np.zeros((H, W), np.float32)
    cv2.ellipse(lip, (1405, 548), (78, 28), 0, 0, 360, 1, -1)
    lip = cv2.GaussianBlur(lip, (0, 0), 8)
    gray = out.mean(axis=2, keepdims=True)
    desat = gray + (out - gray) * 0.8
    desat = desat * np.float32([1.0, 1.0, 0.98])
    out = out * (1 - lip[..., None]) + desat * lip[..., None]

    # d) yüzün ışığı düz (önden) -> sağ yanağa yumuşak gölge, sol tarafa sıcak lamba
    xs = (np.arange(W, dtype=np.float32) - 1290) / 330
    side = np.clip(xs, 0, 1)[None, :] ** 1.4
    out = out * (1 - (side * fm * 0.16)[..., None])
    warm = np.clip(1 - xs, 0, 1)[None, :] * fm * 0.06
    out = out + warm[..., None] * np.float32([-6, 4, 22])

    # e) yüzün renk sıcaklığını odaya yaklaştır: biraz daha az doygun ve hafif soğuk
    g2 = out.mean(axis=2, keepdims=True)
    cool = g2 + (out - g2) * 0.95
    cool = cool * np.float32([1.01, 1.0, 0.985])
    out = out * (1 - fm[..., None] * 0.7) + cool * (fm[..., None] * 0.7)

    # f) gözlerdeki aşırı parıltı / keskin kirpik
    eye = np.zeros((H, W), np.float32)
    for c in [(1330, 385), (1475, 378)]:
        cv2.ellipse(eye, c, (52, 22), 0, 0, 360, 1, -1)
    eye = cv2.GaussianBlur(eye, (0, 0), 6)
    eb = cv2.GaussianBlur(out, (0, 0), 0.9)
    out = out * (1 - eye[..., None] * 0.35) + eb * (eye[..., None] * 0.35)
    img = out

# ---------------------------------------------------------------- 3) ortak film greni
rng = np.random.default_rng(7)
n = rng.normal(0, 1, (H, W)).astype(np.float32)
n = cv2.GaussianBlur(n, (0, 0), 0.7) * 3.5
lumn = img.mean(axis=2) / 255
amp = 0.55 + 0.9 * lumn * (1 - lumn) * 4 / 4   # orta tonlarda biraz daha fazla
img = img + (n * amp)[..., None]
cn = rng.normal(0, 1, (H // 2, W // 2, 3)).astype(np.float32)
cn = cv2.resize(cv2.GaussianBlur(cn, (0, 0), 1.0), (W, H)) * 1.0
img = np.clip(img + cn, 0, 255).astype(np.uint8)

out = cv2.resize(img, (1920, 1080), interpolation=cv2.INTER_AREA)
dst = os.path.join(D, 'out.jpg')
cv2.imwrite(dst, out, [cv2.IMWRITE_JPEG_QUALITY, 92])
print(dst)
