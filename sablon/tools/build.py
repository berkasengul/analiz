#!/usr/bin/env python3
"""
Mağaza sitesi şablonu: veri, görsel ve sayfa üretimi. Markaya özgü her şey tools/marka.py'de.

Kaynaklar (tools/.cache/src):
  marka.LOGO              şeffaf logo (PNG)
  marka.HERO_PHOTO        anasayfa kaide sahnesi (1672×941 önerilir)
  ürün görselleri         her üründe 'imgs' listesi ya da marka.IMG_PATTERN kalıbı (0: ön yüz)

Ürettikleri:
  css/site.css      tools/site.base.css + marka renkleri (marka.RECOLOR / OVERRIDES)
  js/data.js        ürün kataloğu
  tex/<ürün>.js     3D model dokusu: poşet (k='pouch') ya da kavanoz/teneke (k='jar', silüetten profil)
  img/p/<ürün>/     galeri, kesim (cut.webp), sahne (bg.webp, bgb.webp)
  img/site/         logo, favicon, kaide sahnesi (hero-stage*.webp)
  *.html, urun/     sayfalar (tools/pages.py)
Sonra: node tools/render3d.js && (python3 -m http.server 8765 &) node tools/poster.js

  python3 tools/build.py            hepsi
  python3 tools/build.py --pages    yalnızca HTML + CSS + veri (görseller hazırsa)
"""
import json, os, sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imgkit import cutout, data_uri, save_webp, solid_face  # noqa: E402
from backdrop import theme_color  # noqa: E402
import marka as M  # noqa: E402
import theme  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', '.cache', 'src')
CACHE = os.path.join(ROOT, 'tools', '.cache', 'tex')


def P(*a):
    return os.path.join(ROOT, *a)


def S(*a):
    return os.path.join(SRC, *a)


ITEMS = M.ITEMS
for _it in ITEMS:
    _it.setdefault('k', 'pouch')
ORDER = [i['id'] for i in ITEMS]
COLLECTIONS = {k: v[0] for k, v in M.COLLECTIONS.items()}
KL = {k: v[1] for k, v in M.COLLECTIONS.items()}


def src_img(it, k):
    """k: 0 ön yüz, ya da arka/galeri sırası. 'imgs' varsa listedeki dosya, yoksa IMG_PATTERN."""
    if it.get('imgs'):
        return S(it['imgs'][k])
    base = M.IMG_PATTERN.format(slug=it.get('slug', it['id']), id=it['id'], k=k)
    for ext in ('png', 'webp', 'jpg'):
        p = S(f'{base}.{ext}')
        if os.path.exists(p):
            return p
    raise FileNotFoundError(base)


def pack_cut(path):
    """Paket görselinin kesimi: şeffaf görsellerde alfa kutusu, beyaz zeminli JPG'de zemin kesimi."""
    im = Image.open(path)
    if im.mode in ('P', 'LA', 'RGBA') and im.convert('RGBA').getchannel('A').getextrema()[0] < 250:
        im = im.convert('RGBA')
        a = np.asarray(im).copy()
        a[..., 3] = np.where(a[..., 3] > 24, a[..., 3], 0)
        im = Image.fromarray(a, 'RGBA')
        return im.crop(im.getbbox())
    return cutout(im.convert('RGB'))


# ------------------------------------------------------------------ logo
def logo_rgba(full=False):
    lg = Image.open(S(M.LOGO)).convert('RGBA')
    if not full and M.LOGO_CROP_H:
        lg = lg.crop((0, 0, lg.width, M.LOGO_CROP_H))
    return lg.crop(lg.getbbox())


# ------------------------------------------------------------------ dokular
def pouch_tex(it):
    cut = pack_cut(src_img(it, 0))
    ar = cut.width / cut.height
    Wt = 1024 if cut.width >= 560 else 720
    front = cut.resize((Wt, round(Wt / ar)), Image.LANCZOS)
    fs = solid_face(front)
    if it.get('back') is not None:
        bc = pack_cut(src_img(it, it['back'])).resize(front.size, Image.LANCZOS)
        bs = solid_face(bc)
    else:
        bs = fs
    bs = bs.transpose(Image.FLIP_LEFT_RIGHT)  # viewer arka yüzü aynalı okur
    # gusset (alt körük) rengi: paketin alt kenarının rengi
    a = np.asarray(fs)[int(fs.height * .93):int(fs.height * .985), int(fs.width * .2):int(fs.width * .8), :3].reshape(-1, 3)
    gc = '#%02x%02x%02x' % tuple(int(x) for x in np.median(a, 0))
    return cut, {'f': data_uri(fs, 88), 'b': data_uri(bs, 86), 'k': 'pouch', 'a': round(ar, 4), 'c': gc}, ar


def jar_tex(it):
    """Kavanoz / teneke: fotoğraf neredeyse dik çekildiği için silüetin her satırı o yükseklikteki çaptır (tools/jar.py)."""
    import jar
    cut = jar.load_cut(src_img(it, 0))
    front, prof, ar = jar.recenter(cut, 1024)
    if it.get('back') is not None:
        back, _, _ = jar.recenter(jar.load_cut(src_img(it, it['back'])), 1024)
        back = back.resize(front.size, Image.LANCZOS)
    else:
        back = front   # arka yarı zaten aynalı okunur (viewer3d jarGeometry: uvb); ön görsel düz okunur
    fo, bo = jar.opaque(front), jar.opaque(back)
    capc = it.get('cap') or jar.cap_color(front, .2)
    return cut, {'f': data_uri(fo, 88), 'b': data_uri(bo, 86), 'k': 'jar', 'a': round(ar, 4), 'c': capc,
                 'pr': jar.profile_points(prof, 80)}, ar


def write_textures():
    os.makedirs(P('tex'), exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    info = {}
    for it in ITEMS:
        cut, tex, ar = (jar_tex if it['k'] == 'jar' else pouch_tex)(it)
        cut.save(os.path.join(CACHE, f'{it["id"]}-cut.png'))
        with open(P('tex', f'{it["id"]}.js'), 'w') as fh:
            fh.write(f'(window.SADEF_TEX=window.SADEF_TEX||{{}})[{json.dumps(it["id"])}]={json.dumps(tex)};\n')
        info[it['id']] = dict(ar=round(ar, 4))
        print('.', end='', flush=True)
    for f in os.listdir(P('tex')):
        if f.endswith('.js') and f[:-3] not in ORDER:
            os.remove(P('tex', f))
    print('\ndokular yazıldı:', ', '.join(ORDER))
    return info


# ------------------------------------------------------------------ görseller
def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def scene_bg(it):
    """Ürün sahnesi: ürün renginde yumuşak stüdyo ışığı + büyütülmüş, çok bulanık paket izi."""
    Sz = 1400
    c, dk = hexrgb(it['c']), hexrgb(it['dk'])
    yy, xx = np.mgrid[0:Sz, 0:Sz].astype(np.float32) / Sz
    r = np.hypot(xx - .56, (yy - .46) * 1.1)
    t = np.clip(r / .85, 0, 1) ** 1.3
    a = c[None, None] * (1 - t[..., None]) * 1.08 + dk[None, None] * t[..., None] * 1.0
    cut = Image.open(os.path.join(CACHE, f'{it["id"]}-cut.png'))
    ghost = Image.new('RGBA', (Sz, Sz), (0, 0, 0, 0))
    g = cut.copy(); g.thumbnail((int(Sz * .9), int(Sz * .9)), Image.LANCZOS)
    ghost.paste(g, (int(Sz * .56 - g.width / 2), int(Sz * .5 - g.height / 2)), g)
    ghost = ghost.filter(ImageFilter.GaussianBlur(60))
    ga = np.asarray(ghost).astype(np.float32)
    w = ga[..., 3:4] / 255 * .3
    a = a * (1 - w) + ga[..., :3] * w
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def flat(path):
    im = Image.open(path)
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGB', im.size, (255, 255, 255)); bg.paste(im, (0, 0), im); im = bg
    im = im.convert('RGB')
    w, h = im.size; s_ = max(w, h)
    sq = Image.new('RGB', (s_, s_), (255, 255, 255)); sq.paste(im, ((s_ - w) // 2, (s_ - h) // 2))
    return sq


def gallery_idx(o):
    return [0] + ([o['back']] if o.get('back') is not None else []) + list(o.get('gal', []))


def process_images(items):
    for it in items:
        d = P('img', 'p', it['id'])
        os.makedirs(d, exist_ok=True)
        o = next(x for x in ITEMS if x['id'] == it['id'])
        idx = gallery_idx(o)
        for i, k in enumerate(idx):
            sq = flat(src_img(o, k))
            save_webp(sq, os.path.join(d, f'{i}.webp'), 1200, 84)
            save_webp(sq, os.path.join(d, f'{i}-s.webp'), 520, 80)
        it['n'] = len(idx)
        it['ni'] = -1
        cut = Image.open(os.path.join(CACHE, f'{it["id"]}-cut.png'))
        c = cut.copy(); c.thumbnail((900, 900), Image.LANCZOS); c.save(os.path.join(d, 'cut.webp'), 'WEBP', quality=86, method=6)
        c = cut.copy(); c.thumbnail((420, 420), Image.LANCZOS); c.save(os.path.join(d, 'cut-s.webp'), 'WEBP', quality=82, method=6)
        bgf = getattr(M, 'BG_IMG', '') and S(M.BG_IMG.format(id=o['id']))
        if bgf and os.path.exists(bgf):   # markaya özel ürün sahnesi (ör. tools/bgs.py üretir)
            src = Image.open(bgf).convert('RGB').resize((1400, 1400), Image.LANCZOS)
        else:
            src = scene_bg(o)
        src.save(os.path.join(d, 'bg.webp'), 'WEBP', quality=80, method=6)
        s2 = src.copy(); s2.thumbnail((640, 640), Image.LANCZOS); s2.save(os.path.join(d, 'bg-s.webp'), 'WEBP', quality=76, method=6)
        src.resize((48, 48), Image.BOX).filter(ImageFilter.GaussianBlur(4)).save(os.path.join(d, 'bgb.webp'), 'WEBP', quality=90)
        it['bgc'], it['bgl'] = theme_color(src)
        if o.get('gal'):
            sq = flat(src_img(o, o['gal'][0]))
            save_webp(sq, os.path.join(d, 'life.webp'), 900, 80)
            it['life'] = 1
    print('ürün görselleri hazır')


def site_assets():
    d = P('img', 'site')
    os.makedirs(d, exist_ok=True)
    lg = logo_rgba()
    lg.save(os.path.join(d, 'logo.png'))
    lg.save(os.path.join(d, 'logo.webp'), 'WEBP', quality=94)
    logo_rgba(True).save(os.path.join(d, 'logo-full.webp'), 'WEBP', quality=94)
    fav = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    f = lg.copy(); f.thumbnail((124, 124), Image.LANCZOS)
    fav.paste(f, ((128 - f.width) // 2, (128 - f.height) // 2), f)
    fav.save(os.path.join(d, 'favicon.png'))
    # kaide sahnesi; geniş/kısa ekranlar için kenarlardan yumuşakça genişletilmiş -x sürümü (tools/stage_ext.py)
    import stage_ext
    extend = {'edge': stage_ext.extend, 'mirror': stage_ext.extend_mirror, 'wall': stage_ext.extend_wall,
              'rows': lambda im: stage_ext.extend_rows(im, M.STAGE_ROWS)}[getattr(M, 'STAGE_EXT', 'edge')]
    im = Image.open(S(M.HERO_PHOTO)).convert('RGB')
    if im.size != (M.PODIUM_W, M.PODIUM_H):
        im = im.resize((M.PODIUM_W, M.PODIUM_H), Image.LANCZOS)
    im.save(os.path.join(d, 'hero-stage.webp'), 'WEBP', quality=88)
    im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(os.path.join(d, 'hero-stage-s.webp'), 'WEBP', quality=82)
    extend(im).save(os.path.join(d, 'hero-stage-x.webp'), 'WEBP', quality=84)
    print('site görselleri hazır')


def build_items(texinfo=None):
    out = []
    for it in ITEMS:
        x = dict(id=it['id'], handle=it['id'], t=it['t'], short=it['short'], sub=it['sub'], b=M.BRAND, k=it['k'], kl=KL[it['col']],
                 fruit=it.get('fruit', it['short']), fk=it['id'], col=[it['col']], qty=1, p=it['p'], c=it.get('old', 0), av=it['av'], ask=False,
                 created='2025-01-01', tg=list(it.get('tg', [])) + ([] if it['av'] else ['tukendi']), v=0, d=it['d'], tx=it['id'],
                 col_hex=it['c'], tile=it['tile'], dk=it['dk'], facts=it['facts'], nut=it.get('nut'), net=it.get('net', ''), use=it.get('use', []),
                 src=M.PRODUCT_URL.format(slug=it.get('slug', it['id']), id=it['id']) if M.PRODUCT_URL else '')
        if texinfo:
            x['ar'] = texinfo[it['id']]['ar']
        out.append(x)
    return out


def write_data(items):
    keep = ['id', 't', 'short', 'sub', 'b', 'k', 'kl', 'fruit', 'fk', 'qty', 'p', 'c', 'v', 'av', 'ask', 'col', 'tg', 'd', 'n', 'ni', 'ar',
            'col_hex', 'created', 'bgc', 'bgl', 'tx']
    out = [{k: it.get(k) for k in keep if it.get(k) not in (None, '', [])} for it in items]
    for o, it in zip(out, items):
        o['av'] = it['av']
    fruits = {it['id']: dict(t=it['short'], col=it['c'], dark=it['dk']) for it in ITEMS}
    js = ('/* Otomatik üretildi: tools/build.py — elle düzenlemeyin. */\n'
          f'window.SADEF_DATA={json.dumps({"products": out, "collections": COLLECTIONS, "fruits": fruits, "shop": "", "site": M.SITE, "cartKey": M.CART_KEY, "freeShip": M.FREE_SHIP or 0}, ensure_ascii=False)};\n')
    open(P('js', 'data.js'), 'w', encoding='utf-8').write(js)
    cols = {h: {'title': t, 'handles': [i['id'] for i in items if h in i['col']]} for h, t in COLLECTIONS.items()}
    json.dump({'items': items, 'collections': cols, 'order': ORDER}, open(P('tools', 'catalog.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=0)
    print(f'js/data.js yazıldı ({len(out)} ürün)')


def main():
    theme.write(ROOT, M)
    if '--pages' not in sys.argv:
        texinfo = write_textures()
        site_assets()
        items = build_items(texinfo)
        process_images(items)
        write_data(items)
    import pages
    cat = json.load(open(P('tools', 'catalog.json'), encoding='utf-8'))
    pages.build(ROOT, cat['items'], cat['collections'])


if __name__ == '__main__':
    main()
