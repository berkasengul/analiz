"""Var olan poşet dokularını solid_face ile opak hale getirir (bir kez çalıştırılır; tekrar çalıştırmak zararsızdır)."""
import base64, glob, io, json, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from build import solid_face, data_uri
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for f in sorted(glob.glob(os.path.join(ROOT, 'tex', '*.js'))):
    s = open(f).read()
    if '_brand' in f:
        continue
    i = s.index(']=') + 2
    d = json.loads(s[i:].rstrip().rstrip(';'))
    if d.get('k') not in ('pouch', 'stick') or d.get('solid'):
        continue
    for k in ('f', 'b'):
        if k in d:
            im = Image.open(io.BytesIO(base64.b64decode(d[k].split(',', 1)[1])))
            d[k] = data_uri(solid_face(im), 86)
    d['solid'] = 1
    open(f, 'w').write(s[:i] + json.dumps(d) + ';\n')
    print('ok', os.path.basename(f))
