# NYV: bölüm seslerini (HeyGen TTS, kelime zamanlı) satırlara böler, satır içi uzun duraklamaları kısaltır.
# Kullanım: python3 nyv_split.py <kök>   (kök/tts/sec_N.json|wav, hazır sesler kök/tts/<x>.wav)
import json, re, sys, os, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nyv_script as scr
ROOT = sys.argv[1]
SPOKEN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nyv_spoken.json')))
MAXGAP = 0.22   # satır içi en uzun sessizlik (cümle arası); kurgu-kurallari: 0.12–0.18 hedef + doğal nefes
HEAD, TAIL = 0.04, 0.08

def toks(t): return [w for w in re.split(r'\s+', t) if re.search(r'\w', w)]
def norm(w): return re.sub(r'[^\w]', '', w.lower())
def fade(seg, sr):
    f = min(len(seg) // 4, int(0.008 * sr))
    if f > 0:
        r = np.linspace(0, 1, f); r = r[:, None] if seg.ndim > 1 else r
        seg[:f] *= r; seg[-f:] *= r[::-1]
    return seg

def cut(audio, sr, W, i0, i1, lo, hi):
    a = max(lo, W[i0]['start_time'] - HEAD); b = min(hi, W[i1]['end_time'] + TAIL)
    pieces, cur = [], a
    for k in range(i0, i1):
        e, s = W[k]['end_time'], W[k + 1]['start_time']
        if s - e > MAXGAP + 0.03:
            pieces.append((cur, e + MAXGAP / 2)); cur = s - MAXGAP / 2
    pieces.append((cur, b))
    # satır içi kelime zamanları (kesilen boşluklar düşülmüş)
    wt, acc = [], 0.0
    for x, y in pieces:
        for k in range(i0, i1 + 1):
            s0 = W[k]['start_time']
            if x <= s0 < y: wt.append((W[k]['text'], round(acc + s0 - x, 3)))
        acc += y - x
    cut.words = wt
    return np.concatenate([fade(audio[int(x * sr):int(y * sr)].copy(), sr) for x, y in pieces])

os.makedirs(f'{ROOT}/lines', exist_ok=True)
meta, L = [], scr.lines()
# kaynak: bölüm sesi (sec_N) | src="add" (sec_add, sırayla) | src="final" (sec_final) | x= hazır ses
def ranges(W, ls):
    pos, rng = 0, {}
    for l in ls:
        tk = toks(SPOKEN.get(l['text'], l['text'])); n = len(tk)
        got = [norm(w['text']) for w in W[pos:pos + n]]
        if norm(tk[0]) != got[0] or norm(tk[-1]) != got[-1]:
            sys.exit(f'UYUMSUZ {l["name"]}: {tk[0]}..{tk[-1]} <> {got[0]}..{got[-1]}')
        rng[l['name']] = (pos, pos + n - 1); pos += n
    assert pos == len(W), (pos, len(W))
    return rng
def src(l): return 'x' if 'x' in l else str(l.get('src', l['sec']))
SRC = {}
for key in sorted({src(l) for l in L} - {'x'}):
    if not os.path.exists(f'{ROOT}/tts/sec_{key}.json'): print('YOK (atlandı):', key); continue
    W = json.load(open(f'{ROOT}/tts/sec_{key}.json'))['words']; a, sr = sf.read(f'{ROOT}/tts/sec_{key}.wav')
    SRC[key] = (W, a, sr, ranges(W, [l for l in L if src(l) == key]))
for l in L:
    k = src(l)
    if k == 'x':
        clip, csr = sf.read(f'{ROOT}/tts/{l["x"]}')
        if clip.ndim > 1: clip = clip.mean(1)
    elif k in SRC:
        W, audio, sr, rng = SRC[k]; i0, i1 = rng[l['name']]
        lo = (W[i0 - 1]['end_time'] + W[i0]['start_time']) / 2 if i0 > 0 else 0
        hi = (W[i1]['end_time'] + W[i1 + 1]['start_time']) / 2 if i1 + 1 < len(W) else 1e9
        clip = cut(audio, sr, W, i0, i1, lo, hi); csr = sr; l = dict(l, words=cut.words)
    else: continue
    sf.write(f'{ROOT}/lines/{l["name"]}.wav', clip, csr)
    meta.append(dict(l, dur=round(len(clip) / csr, 3)))
json.dump(meta, open(f'{ROOT}/lines.json', 'w'), ensure_ascii=False, indent=0)
tot = sum(m['dur'] for m in meta)
print(len(meta), 'satır, ham', round(tot, 1), 'sn')
for sp in (1.0, 1.05, 1.10): print(f'  {sp}x + 0.15 sn ara: {(tot + 0.15 * len(meta)) / sp / 60:.2f} dk')
for mo in 'NAF': print(mo, round(sum(m['dur'] for m in meta if m['mode'] == mo), 1))
for m in meta:
    if m['mode'] == 'F' and m['dur'] > 4: print('UZUN F', m['name'], m['dur'])
