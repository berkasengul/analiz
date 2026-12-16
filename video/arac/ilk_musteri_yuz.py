"""İLK MÜŞTERİM kapağı, 2. adım: gerçek yüz.

HeyGen create_image (nano-banana-3) ile kapak + kullanıcının gerçek fotoğrafı
referans verilip yüz yeniden üretildi (gen1.jpg, 1344x756, 2 kredi). Model site
ekranındaki yazıları bozduğu için yalnızca baş/boyun bölgesi alınır ve
ilk_musteri_kapak.py çıktısının (out.jpg) üstüne yumuşak maskeyle konur.
Kareler birebir hizalı (SIFT + RANSAC ile kontrol edildi: dönüşüm ≈ birim).

Kullanım: python3 ilk_musteri_yuz.py <klasör>   (out.jpg + gen1.jpg içinde)
"""
import sys, os
import cv2
import numpy as np

D = sys.argv[1] if len(sys.argv) > 1 else '.'
A = cv2.imread(os.path.join(D, 'out.jpg')).astype(np.float32)
B = cv2.resize(cv2.imread(os.path.join(D, 'gen1.jpg')), (1920, 1080),
               interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
# büyütme yumuşaklığını hafif netle, kapaktaki grenle eşle
bl = cv2.GaussianBlur(B, (0, 0), 1.2)
B = np.clip(B + (B - bl) * 0.6, 0, 255)
rng = np.random.default_rng(3)
B = B + (cv2.GaussianBlur(rng.normal(0, 1, B.shape[:2]).astype(np.float32), (0, 0), 0.7) * 3.2)[..., None]
m = np.zeros(A.shape[:2], np.float32)
cv2.ellipse(m, (1372, 365), (228, 318), 0, 0, 360, 1, -1)   # baş + saç
cv2.ellipse(m, (1385, 640), (170, 90), 0, 0, 360, 1, -1)    # boyun
m = cv2.GaussianBlur(m, (0, 0), 22)[..., None]
C = np.clip(A * (1 - m) + B * m, 0, 255).astype(np.uint8)
dst = os.path.join(D, 'final.jpg')
cv2.imwrite(dst, C, [cv2.IMWRITE_JPEG_QUALITY, 92])
print(dst)
