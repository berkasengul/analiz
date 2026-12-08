"""Ürün fotoğraflarını yapay zekâ ile zeminden ayırır (rembg, isnet-general-use) → kaynak/ham2/<id>/kesim.png"""
import json, os, sys
from rembg import remove, new_session
from PIL import Image
K = os.path.dirname(os.path.abspath(__file__))
g = json.load(open(f'{K}/galeri.json'))
s = new_session('isnet-general-use')
for i in g:
    o = f'{K}/ham2/{i}/kesim.png'
    if os.path.exists(o) and '-f' not in sys.argv: continue
    remove(Image.open(f'{K}/ham2/{i}/00.jpg').convert('RGB'), session=s).save(o)
    print(i, flush=True)
