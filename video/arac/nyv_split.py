# NYV: bölüm seslerini (HeyGen TTS, kelime zamanlı) satırlara böler, satır içi uzun duraklamaları kısaltır.
# Kullanım: python3 nyv_split.py <kök> [senaryo_modülü]   (kök/tts/sec_N.json|wav, hazır sesler kök/tts/<x>.wav)
import json, re, sys, os, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
ROOT = sys.argv[1]
scr = importlib.import_module(sys.argv[2] if len(sys.argv) > 2 else 'nyv_script')
SPOKEN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nyv_spoken.json')))
MAXGAP = 0.22   # satır içi en uzun sessizlik (cümle arası); kurgu-kurallari: 0.12–0.18 hedef + doğal nefes
HEAD, TAIL = 0.03, 0.06   # sessizliğin başladığı noktaya eklenen pay (Aralık 2026: cümle sonu kesiliyordu)

def toks(t): return [w for w in re.split(r'\s+', t) if re.search(r'\w', w)]
def norm(w): return re.sub(r'[^\w]', '', w.lower())
def fade(seg, sr):
    f = min(len(seg) // 4, int(0.008 * sr))
    if f > 0:
        r = np.linspace(0, 1, f); r = r[:, None] if seg.ndim > 1 else r
        seg[:f] *= r; seg[-f:] *= r[::-1]
    return seg

# HeyGen kelime zamanları sesi erken bitiriyor (gerçek sessizlik end_time'dan 0.2–0.3 sn sonra başlıyor).
# Bu yüzden kesim noktası zaman damgasından değil, sesin gerçekten sustuğu yerden bulunur.
QUIET = 40   # tepe seviyesinin bu kadar dB altı = sessiz
def envelope(audio, sr):
    a = audio.mean(1) if audio.ndim > 1 else audio
    w = int(.01 * sr); n = len(a) // w
    e = 20 * np.log10(np.sqrt((a[:n * w].reshape(n, w) ** 2).mean(1)) + 1e-9)
    return e, np.percentile(e, 99)
def quiet_after(env, pk, t, limit):
    i0 = int(t * 100); i1 = max(i0 + 1, min(len(env), int(limit * 100)))
    for i in range(i0, i1 - 2):
        if (env[i:i + 3] < pk - QUIET).all(): return i / 100
    return (i0 + int(np.argmin(env[i0:i1]))) / 100        # hiç susmuyorsa en sessiz an
def quiet_before(env, pk, t, limit):
    i1 = int(t * 100); i0 = max(0, min(i1 - 1, int(limit * 100)))
    for i in range(i1, i0 + 2, -1):
        if (env[i - 3:i] < pk - QUIET).all(): return i / 100
    return (i0 + int(np.argmin(env[i0:i1 + 1]))) / 100

def align(W, env, pk):
    # Bazı HeyGen çıktılarında kelime zamanları sesten ~0.22 sn önde (sec_main, ilk videoda sec_3).
    # Konuşma maskesini zaman damgalarıyla en iyi örtüşen kaymayı bulup kelimelere uygular.
    sp = env > pk - 35; m = np.zeros(len(env), bool)
    for x in W: m[int(x['start_time'] * 100):int(x['end_time'] * 100)] = True
    sc = {d: (np.roll(m, d) == sp).mean() for d in range(-40, 41)}
    d = max(sc, key=sc.get) / 100
    return [dict(x, start_time=x['start_time'] + d, end_time=x['end_time'] + d) for x in W], d

def cut(audio, sr, W, i0, i1, lo, hi):
    env, pk = cut.env
    e1, s0 = W[i1]['end_time'], W[i0]['start_time']
    prev_end = quiet_after(env, pk, lo, s0) if i0 > 0 else 0          # önceki satırın sesi gerçekte burada bitiyor
    next_on = quiet_before(env, pk, hi, e1) if i1 + 1 < len(W) else len(env) / 100   # sonraki satırın sesi burada başlıyor
    a = max(prev_end, quiet_before(env, pk, s0, lo) - HEAD)
    b = min(next_on, quiet_after(env, pk, e1, hi) + TAIL)
    pieces, cur = [], a
    for k in range(i0, i1):
        e, s = W[k]['end_time'], W[k + 1]['start_time']
        if s - e > MAXGAP + 0.03:
            qe, qs = quiet_after(env, pk, e, s), quiet_before(env, pk, s, e)
            if qs - qe > MAXGAP: pieces.append((cur, qe + .07)); cur = qs - .04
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
        nt = [norm(w) for w in tk]
        def ok(p): return [norm(w['text']) for w in W[p:p + n]] == nt
        if not ok(pos):   # kaynakta bu sürümde kullanılmayan satırlar olabilir (ör. v4'te çıkarılan v2/v3 satırları): ileride ara
            p2 = next((p for p in range(pos, len(W) - n + 1) if ok(p)), None)
            if p2 is None:
                got = [norm(w['text']) for w in W[pos:pos + n]]
                sys.exit(f'UYUMSUZ {l["name"]}: {tk[0]}..{tk[-1]} <> {got[0]}..{got[-1]}')
            print(f'  {l["name"]}: kaynakta {p2 - pos} kelime atlandı'); pos = p2
        rng[l['name']] = (pos, pos + n - 1); pos += n
    if pos != len(W): print(f'  kaynağın son {len(W) - pos} kelimesi kullanılmadı')
    return rng
def src(l): return 'x' if 'x' in l else str(l.get('src', l['sec']))
SRC = {}
for key in sorted({src(l) for l in L} - {'x'}):
    if not os.path.exists(f'{ROOT}/tts/sec_{key}.json'): print('YOK (atlandı):', key); continue
    W = json.load(open(f'{ROOT}/tts/sec_{key}.json'))['words']; a, sr = sf.read(f'{ROOT}/tts/sec_{key}.wav')
    EP = envelope(a, sr); W, d = align(W, *EP); print(f'sec_{key}: kelime zamanı kayması {d:+.2f} sn')
    SRC[key] = (W, a, sr, ranges(W, [l for l in L if src(l) == key]), EP)
for l in L:
    k = src(l)
    if k == 'x':
        clip, csr = sf.read(f'{ROOT}/tts/{l["x"]}')
        if clip.ndim > 1: clip = clip.mean(1)
    elif k in SRC:
        W, audio, sr, rng, _ = SRC[k]; i0, i1 = rng[l['name']]
        lo = W[i0 - 1]['end_time'] if i0 > 0 else 0          # önceki satırın son kelimesi
        hi = W[i1 + 1]['start_time'] if i1 + 1 < len(W) else len(audio) / sr   # sonraki satırın ilk kelimesi
        cut.env = SRC[k][4]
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
