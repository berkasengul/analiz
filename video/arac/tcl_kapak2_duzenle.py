import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
img = cv2.imread('src.png')
# kişi: doğal gün ışığı + hafif netlik
pm = cv2.GaussianBlur(cv2.imread('pmask.png', 0).astype(np.float32) / 255, (0, 0), 3)[..., None]
lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
L, A_, B_ = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
L = L + 0.55 * (L - cv2.GaussianBlur(L, (0, 0), 1.0))
L = L + 0.10 * (L - cv2.GaussianBlur(L, (0, 0), 14))
k = 158.0; L = np.where(L > k, k + (L - k) * 0.70, L)
L = 124 + (L * 0.97 - 124) * 1.06
A_ = A_ * 0.88 - 1.0; B_ = B_ * 0.80 - 4.0
nat = cv2.cvtColor(np.stack([np.clip(L, 0, 255), np.clip(A_ + 128, 0, 255), np.clip(B_ + 128, 0, 255)], -1).astype(np.uint8), cv2.COLOR_LAB2BGR)
img = np.clip(img * (1 - pm) + nat.astype(np.float32) * pm, 0, 255).astype(np.uint8)
# Higgsfield ikonu: gerçek logo
pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert('RGBA')
x0, y0, x1, y1 = 850, 38, 928, 116; pad = 2; sz = max(x1 - x0, y1 - y0) + 1 + 2 * pad
cx, cy = (x0 + x1 + 1) // 2, (y0 + y1 + 1) // 2; lx, ly = cx - sz // 2, cy - sz // 2
bg = pil.crop((x0 - 20, y0 - 20, x1 + 20, y1 + 20)).filter(ImageFilter.GaussianBlur(30))
m = Image.new('L', bg.size, 0); ImageDraw.Draw(m).rounded_rectangle([14, 14, bg.width - 14, bg.height - 14], 18, fill=255)
pil.paste(bg, (x0 - 20, y0 - 20), m.filter(ImageFilter.GaussianBlur(3)))
logo = Image.open('../thumb2/logo/apple.png').convert('RGBA').resize((sz, sz), Image.LANCZOS)
pil.alpha_composite(logo, (lx, ly))
pil.convert('RGB').save('thumb_edit.jpg', quality=95); print('ok', sz)
