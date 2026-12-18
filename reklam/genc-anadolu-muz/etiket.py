"""Gerçek paket ön yüzünü (tex) yapay zekâ karesindeki düz sarı poşetin üstüne giydirir.
Kullanım: python3 etiket.py <kare.png> <etiket.webp> <çıktı.png> x0,y0 x1,y1 x2,y2 x3,y3   (TL TR BR BL)
Poşetin görünen kısmı renkten bulunur (el, çanta önde kalır); kırışık ve parlamalar orijinal kareden taşınır."""
import sys, cv2, numpy as np
src, lab, out = sys.argv[1:4]
Q = np.float32([list(map(float, p.split(","))) for p in sys.argv[4:8]])
im = cv2.imread(src).astype(np.float32); L = cv2.imread(lab).astype(np.float32)
h, w = im.shape[:2]; lh, lw = L.shape[:2]
M = cv2.getPerspectiveTransform(np.float32([[0, 0], [lw, 0], [lw, lh], [0, lh]]), Q)
wl = cv2.warpPerspective(L, M, (w, h), flags=cv2.INTER_LANCZOS4)
quad = cv2.warpPerspective(np.ones((lh, lw), np.float32), M, (w, h))
hsv = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2HSV)
yel = cv2.inRange(hsv, (15, 90, 60), (38, 255, 255)).astype(np.float32) / 255
yel = cv2.morphologyEx(yel, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
m = cv2.GaussianBlur(np.minimum(yel, quad), (0, 0), 2.0)[..., None]
# gölge/parlama: poşetin parlaklığının yerel ortalamaya oranı
g = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
base = cv2.GaussianBlur(g, (0, 0), 60) + 1
sh = np.clip(g / base, 0.55, 1.6)[..., None]
lit = wl * np.minimum(sh, 1.0) + (255 - wl) * np.clip(sh - 1.0, 0, 1) * 0.8
res = im * (1 - m) + lit * m
cv2.imwrite(out, np.clip(res, 0, 255).astype(np.uint8))
print(out)
