# Ham katalogdan (kaynak/katalog-ham.json) site verisi + webp görseller üretir.
import json, re, os
from PIL import Image
H='kaynak/ham/'; OUT='site/img/urun/'
os.makedirs(OUT, exist_ok=True)
d=json.load(open('kaynak/katalog-ham.json'))
def kat(u):
    if any(k in u for k in ['mahdum','150-years','uc-sehir','three-cities','kahvenin-izleri']): return 'kitap'
    if 'espresso' in u: return 'espresso'
    if 'turk-kahvesi' in u and 'fincan' not in u: return 'turk'
    if 'filtre' in u: return 'filtre'
    if 'cekirdek' in u: return 'cekirdek'
    return 'aksesuar'
def tidy(n):
    n=re.sub(r'\s+',' ',n).strip()
    n=n.replace('‘',"'").replace('’',"'")
    # kapanmamış tırnakları kapat
    if n.count("'")%2==1: n+="'"
    return n.replace("'",'’').replace(" ’"," ‘")
items=[]
for x in d:
    u=x['url'].strip('/'); slug=u.strip('-')
    src=H+os.path.basename(x['img'])
    im=Image.open(src).convert('RGBA')
    bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im)
    bg=bg.convert('RGB'); bg.thumbnail((900,900),Image.LANCZOS)
    bg.save(OUT+slug+'.webp',quality=84,method=6)
    price=float(x['price'].replace(' TL','').replace('.','').replace(',','.'))
    items.append(dict(id=slug,ad=tidy(x['name']),fiyat=price,kat=kat(u),img='img/urun/'+slug+'.webp',url='https://online.mehmetefendi.com'+x['url']))
open('site/js/urunler.js','w').write('// Kaynak: online.mehmetefendi.com (fiyatlar 8 Aralık 2026). Üretim: kaynak/katalog.py\nwindow.ME_URUNLER = '+json.dumps(items,ensure_ascii=False,indent=1)+';\n')
from collections import Counter; print(Counter(i['kat'] for i in items)); print(len(items))
