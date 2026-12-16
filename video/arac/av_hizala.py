# Avatar videosunun sesi (av/avatar_all.wav) ile yeniden kesilmiş satır seslerini (lines/*.wav) hizalar.
# Satır sesleri değişince (ör. kesim kuralı düzeldi) avatarı yeniden üretmeden dudak senkronunu korur.
# Kullanım: python3 av_hizala.py <kök>   → av/offsets.json (eskisi av/offsets_eski.json olarak saklanır)
import json, sys, os, shutil, numpy as np, soundfile as sf
R = sys.argv[1]; OF = f'{R}/av/offsets.json'; OLD = f'{R}/av/offsets_eski.json'
if not os.path.exists(OLD): shutil.copy(OF, OLD)
O = json.load(open(OLD)); A, sr = sf.read(f'{R}/av/avatar_all.wav'); A = A.mean(1) if A.ndim > 1 else A
def best(w, centre, span=.6):
    lo = max(0, int((centre - span) * sr)); win = A[lo:int((centre + span) * sr) + len(w)]
    n = len(win) + len(w); xc = np.fft.irfft(np.fft.rfft(win, n) * np.conj(np.fft.rfft(w, n)), n)[:len(win) - len(w) + 1]
    k = int(np.argmax(xc)); seg = win[k:k + len(w)]
    return (lo + k) / sr, (np.corrcoef(seg, w)[0, 1] if seg.std() > 0 else 0)
new = {}
for name, v in O['offsets'].items():
    c, s2 = sf.read(f'{R}/lines/{name}.wav'); c = c.mean(1) if c.ndim > 1 else c; assert s2 == sr
    o0, step, pts = v[0], .2, []
    for t in np.arange(0, len(c) / sr - step, step):
        w = c[int(t * sr):int((t + step) * sr)]
        if np.sqrt((w ** 2).mean()) < 3e-3: continue
        p, q = best(w, o0 + t)
        if q > .9: pts.append((round(float(t), 2), round(p - t, 4)))
    if not pts: sys.exit(f'{name}: eşleşme yok')
    brk, cur = [], None
    for t, off in pts:
        if cur is None or abs(off - cur) > .015: brk.append([t if brk else 0.0, off]); cur = off
    new[name] = [brk[0][1], round(len(c) / sr, 4)] + ([brk[1:]] if len(brk) > 1 else [])
    print(name, 'başlangıç', brk[0][1], 'süre', new[name][1], 'kırılma', brk[1:], f'({len(pts)} pencere)')
json.dump({'sr': O['sr'], 'offsets': new}, open(OF, 'w'))
