"""Ürün sayfalarındaki tüm görselleri (ön, arka, yan) indirir → kaynak/ham2/<id>/NN.jpg + galeri.json"""
import json, re, os, subprocess, concurrent.futures as cf
K = os.path.dirname(os.path.abspath(__file__))
kat = json.load(open(f'{K}/katalog-ham.json'))
OUT = f'{K}/ham2'; os.makedirs(OUT, exist_ok=True)
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'
def get(url):
    return subprocess.run(['curl', '-s', '-L', '-A', UA, '--max-time', '60', url], capture_output=True).stdout
def one(x):
    pid = x['url'].strip('/').rstrip('-')
    html = get('https://online.mehmetefendi.com' + x['url']).decode('utf8', 'ignore')
    imgs = {}
    for m in re.finditer(r'"imageName":"([^"]+)","bigImagePath":"([^"]+)"[^{}]*?"imageOrder":(\d+)', html):
        imgs.setdefault(m.group(1), (int(m.group(3)), m.group(2)))
    lst = [v[1] for v in sorted(imgs.values())]
    d = f'{OUT}/{pid}'; os.makedirs(d, exist_ok=True)
    files = []
    for i, u in enumerate(lst):
        f = f'{d}/{i:02d}.jpg'
        if not os.path.exists(f) or os.path.getsize(f) < 1000:
            open(f, 'wb').write(get(u))
        files.append(f)
    return pid, lst
res = {}
with cf.ThreadPoolExecutor(6) as ex:
    for pid, lst in ex.map(one, kat):
        res[pid] = lst; print(pid, len(lst))
json.dump(res, open(f'{K}/galeri.json', 'w'), indent=1)
