# TCL v3: bölüm seslerini kelime zamanlarına göre satırlara böler, uzun duraklamaları kısaltır.
import json, re, sys, importlib.util, numpy as np, soundfile as sf
ROOT = sys.argv[1]  # tclv3 klasörü (tts/ içinde sec_N.json/.wav, x_*.json/.wav)
spec = importlib.util.spec_from_file_location('scr', __file__.replace('tcl3_split.py', 'tcl3_script.py'))
scr = importlib.util.module_from_spec(spec); spec.loader.exec_module(scr)
SAY = json.load(open(__file__.replace('tcl3_split.py', 'tcl3_tts/say.json')))
MAXGAP = 0.40   # satır içi en uzun sessizlik
HEAD, TAIL = 0.05, 0.10

def say(t):
    for k in sorted(SAY, key=len, reverse=True): t = t.replace(k, SAY[k])
    return t
def toks(t): return [w for w in re.split(r'\s+', t) if re.search(r'\w', w)]
def norm(w): return re.sub(r'[^\w]', '', w.lower())

def cut(audio, sr, words, i0, i1, lo, hi):
    """words[i0..i1] arası; lo/hi komşu sınırlar. Uzun boşlukları MAXGAP'e indirir."""
    a = max(lo, words[i0]['start_time'] - HEAD); b = min(hi, words[i1]['end_time'] + TAIL)
    pieces, cur = [], a
    for k in range(i0, i1):
        e, s = words[k]['end_time'], words[k + 1]['start_time']
        if s - e > MAXGAP + 0.04:
            mid1 = e + MAXGAP / 2; mid2 = s - MAXGAP / 2
            pieces.append((cur, mid1)); cur = mid2
    pieces.append((cur, b))
    out = []
    for x, y in pieces:
        seg = audio[int(x * sr):int(y * sr)].copy()
        f = min(len(seg) // 4, int(0.008 * sr))
        if f > 0: seg[:f] *= np.linspace(0, 1, f)[:, None] if seg.ndim > 1 else np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)[:, None] if seg.ndim > 1 else np.linspace(1, 0, f)
        out.append(seg)
    return np.concatenate(out)

meta = []
for si, sec in enumerate(scr.SECTIONS):
    js = json.load(open(f'{ROOT}/tts/sec_{si}.json')); W = js['words']
    audio, sr = sf.read(f'{ROOT}/tts/sec_{si}.wav')
    plain = [ln for ln in sec if len(ln) < 6]
    # kelime aralıkları
    pos, ranges = 0, []
    for ln in plain:
        tk = toks(say(ln[1])); n = len(tk)
        got = [norm(w['text']) for w in W[pos:pos + n]]
        if norm(tk[0]) != got[0] or norm(tk[-1]) != got[-1]:
            print('UYUMSUZ', si, tk[0], tk[-1], '<>', got[0], got[-1]); sys.exit(1)
        ranges.append((pos, pos + n - 1)); pos += n
    assert pos == len(W), (si, pos, len(W))
    pi = 0
    for li, ln in enumerate(sec):
        name = f'l{si}_{li:02d}'
        if len(ln) >= 6:
            xj = json.load(open(f'{ROOT}/tts/{ln[5]}.json')); xa, xsr = sf.read(f'{ROOT}/tts/{ln[5]}.wav')
            xw = xj['words']; clip = cut(xa, xsr, xw, 0, len(xw) - 1, 0, 1e9); csr = xsr
        else:
            i0, i1 = ranges[pi]
            lo = (W[i0 - 1]['end_time'] + W[i0]['start_time']) / 2 if i0 > 0 else 0
            hi = (W[i1]['end_time'] + W[i1 + 1]['start_time']) / 2 if i1 + 1 < len(W) else 1e9
            clip = cut(audio, sr, W, i0, i1, lo, hi); csr = sr; pi += 1
        sf.write(f'{ROOT}/lines/{name}.wav', clip, csr)
        meta.append(dict(name=name, sec=si, mode=ln[0], text=ln[1], cap=ln[2], seg=ln[3], off=ln[4], dur=len(clip) / csr))
json.dump(meta, open(f'{ROOT}/lines.json', 'w'), ensure_ascii=False, indent=0)
tot = sum(m['dur'] for m in meta)
print(len(meta), 'satır, toplam', round(tot, 1), 'sn; 1.1x ile + boşluklar ~', round((tot + 0.22 * len(meta)) / 1.1, 1))
for mo in 'NAF': print(mo, round(sum(m['dur'] for m in meta if m['mode'] == mo), 1))
