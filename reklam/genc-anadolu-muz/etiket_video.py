"""Hareketli sarı poşete gerçek etiketi kare kare giydirir (yapay zekâ yazısı yok).
Kullanım: python3 etiket_video.py <klip.mp4> <etiket.webp> <çıktı.mp4> <bas_sn> <bit_sn> <mod> [quad0]
mod "kenar": poşetin üst/sol/sağ kenarları her karede renk maskesinden bulunur (poşet hareket ediyorsa).
mod "ecc":   ilk karedeki quad0 (x,y x,y x,y x,y = TL TR BR BL) poşet maskesinin afin takibiyle taşınır."""
import sys, os, subprocess, cv2, numpy as np
src, lab, out, t0, t1, mod = sys.argv[1:7]; t0, t1 = float(t0), float(t1)
L = cv2.imread(lab).astype(np.float32); lh, lw = L.shape[:2]
cap = cv2.VideoCapture(src); fps = cap.get(5); cap.set(1, int(round(t0 * fps)))
frames = []
for _ in range(int(round((t1 - t0) * fps))):
    ok, f = cap.read()
    if not ok: break
    frames.append(f)
H, W = frames[0].shape[:2]

def ymask(f):
    hsv = cv2.cvtColor(cv2.GaussianBlur(f, (5, 5), 0), cv2.COLOR_BGR2HSV)
    m = cv2.inRange(hsv, (15, 90, 60), (38, 255, 255))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lb, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1: m = np.where(lb == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
    return m

def fit(pts):  # returns point, direction
    vx, vy, x, y = cv2.fitLine(np.float32(pts), cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
    return np.array([x, y]), np.array([vx, vy])

def inter(p1, d1, p2, d2):
    A = np.array([d1, -d2]).T; s = np.linalg.solve(A, p2 - p1); return p1 + s[0] * d1

def quad_edges(m):
    ys, xs = np.nonzero(m); xl0, xr0 = xs.min(), xs.max()
    cols = np.arange(xl0 + 12, xr0 - 12, 3)
    top = np.array([[x, np.argmax(m[:, x] > 0)] for x in cols if m[:, x].any()])
    thr = np.percentile(top[:, 1], 35) + 14; top = top[top[:, 1] <= thr]
    pt, dt = fit(top); dt = dt if dt[0] > 0 else -dt
    yt = int(np.median(top[:, 1])); yb = min(ys.max(), yt + 330)
    rows = np.arange(yt + 25, yb, 3)
    left = np.array([[np.argmax(m[y] > 0), y] for y in rows if m[y].any()])
    rows_r = np.arange(yt + 90, yb, 3)
    right = np.array([[W - 1 - np.argmax(m[y, ::-1] > 0), y] for y in rows_r if m[y].any()])
    pl, dl = fit(left); pr, dr = fit(right)
    dl = dl if dl[1] > 0 else -dl; dr = dr if dr[1] > 0 else -dr
    TL = inter(pt, dt, pl, dl); TR = inter(pt, dt, pr, dr)
    w = np.linalg.norm(TR - TL); off = 0.07 * w * 1.5; hh = w * lh / lw
    return np.float32([TL + dl * off, TR + dr * off, TR + dr * (off + hh), TL + dl * (off + hh)])

masks = [ymask(f) for f in frames]
if mod == "kenar":
    Q = np.array([quad_edges(m) for m in masks])
    # zamanda yumuşat (5 kare)
    k = 5; pad = np.pad(Q, ((k // 2, k // 2), (0, 0), (0, 0)), mode="edge")
    Q = np.array([pad[i:i + k].mean(0) for i in range(len(Q))])
else:
    q0 = np.float32([list(map(float, p.split(","))) for p in sys.argv[7:11]])
    ref = cv2.GaussianBlur(masks[0].astype(np.float32) / 255, (0, 0), 3)
    roi = np.zeros_like(masks[0]); cv2.fillPoly(roi, [q0.astype(np.int32)], 255)
    Wp = np.eye(2, 3, dtype=np.float32); Q = []
    for m in masks:
        cur = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 3)
        try:
            _, Wp = cv2.findTransformECC(ref, cur, Wp, getattr(cv2, os.environ.get("ECC_MOD", "MOTION_AFFINE")),
                                         (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 80, 1e-5), roi, 5)
        except cv2.error: pass
        Q.append(cv2.transform(q0[None], Wp)[0])
    Q = np.array(Q)

p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps),
                      "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
S = np.float32([[0, 0], [lw, 0], [lw, lh], [0, lh]])
for f, m, q in zip(frames, masks, Q):
    M = cv2.getPerspectiveTransform(S, np.float32(q))
    wl = cv2.warpPerspective(L, M, (W, H), flags=cv2.INTER_LANCZOS4)
    quad = cv2.warpPerspective(np.ones((lh, lw), np.float32), M, (W, H))
    a = cv2.GaussianBlur(np.minimum(cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32) / 255, quad), (0, 0), 1.2)[..., None]
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
    sh = np.clip(g / (cv2.GaussianBlur(g, (0, 0), 30) + 1), 0.55, 1.6)[..., None]
    lit = wl * np.minimum(sh, 1.0) + (255 - wl) * np.clip(sh - 1.0, 0, 1) * 0.8
    r = f.astype(np.float32) * (1 - a) + lit * a
    p.stdin.write(np.clip(r, 0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print(out, len(frames))
