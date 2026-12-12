#!/usr/bin/env python3
"""
Freshbak Crispy mağaza sitesi (tasarım önizlemesi): veri ve görsel üretimi.

Kaynaklar (tools/.cache/src):
  img/<freshbak ürün adresi>--<n>.png|jpg   freshbak.com (IdeaSoft) ürün sayfalarındaki görseller
                                            (0: poşet önü, arka etiket ve yaşam fotoğrafları)
  logo.png                                  freshbak.com logosu
  hero-photo.png                            anasayfa kaide sahnesi (1672×941, müşteriden)
Ürün adları, fiyatlar (KDV dahil) ve stok durumu freshbak.com ürün sayfalarından; besin değerleri
poşetlerin arka etiketindeki tablodan (100 g) alındı. Değer uydurulmaz.

Ürettikleri:
  js/data.js        ürün kataloğu
  tex/<ürün>.js     3D poşet: ön yüz ve arka yüz gerçek paket görsellerinden
  img/p/<ürün>/     galeri, kesim (cut.webp), sahne (bg.webp, bgb.webp)
  img/site/         logo, favicon, kaide sahnesi (hero-photo.png → hero-stage*.webp)
Sonra: node tools/render3d.js && node tools/poster.js
"""
import json, os, sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imgkit import cutout, data_uri, save_webp, solid_face  # noqa: E402
from backdrop import theme_color  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', '.cache', 'src')
CACHE = os.path.join(ROOT, 'tools', '.cache', 'tex')


def P(*a):
    return os.path.join(ROOT, *a)


def S(*a):
    return os.path.join(SRC, *a)


MAKER = 'Freshbak Organik Doğal Gıda San. ve Tic. A.Ş.'


def N(kcal, kj, yag, doymus, karb, seker, lif, protein, tuz):
    return dict(kcal=kcal, kj=kj, yag=yag, doymus=doymus, karb=karb, seker=seker, lif=lif, protein=protein, tuz=tuz)


USE_FRUIT = ['Kahvaltılık mısır gevreğine eklenir.', 'Tatlı, dondurma, puding, çikolata, bisküvi ve keklerin içine konulur.',
             'Yoğurt, smoothie, milkshake, waffle, pankek ve pasta süslemelerinde kullanılır.', 'Atıştırmalık olarak tüketilir.']
USE_LIME = ['İçme suyuna, sodaya eklenir.', 'Limonata yapımında kullanılır.', 'Smoothie, frozen, detoks içeceği yapımında kullanılır.',
            'Tatlı, dondurma, cheesecake yapımında ve süslemesinde kullanılır.']
USE_VEG = ['Çorbalara eklenir.', 'Pilav karışımlarının içine konulur.', 'Salata, makarna, et sunumlarında kullanılır.', 'Atıştırmalık olarak tüketilir.']


def fruit(id_, name, g, word, p, av, back, gal, tile, c, dk, nut, pack_kcal, col='meyveler', use=USE_FRUIT, tg=()):
    """Tekli poşet (Crispy Fruit). word: açıklamadaki biçimi ('çilek dilimleri')."""
    return dict(id=id_, t=f'Freeze-Dried {name} {g} g', short=name, sub=f'{g} g · çıtır {word}', col=col, p=p, av=av,
                slug=f'freeze-dried-{id_}-{g}g', back=back, gal=gal, tile=tile, c=c, dk=dk, net=f'{g} g', nut=nut, tg=list(tg),
                facts=[(f'{g} g', 'net ağırlık'), (f'~{pack_kcal} kcal', '1 paket'), ('0', 'şeker ilavesi')],
                d=[f'Freeze Dry metoduyla tüm besin değerleri korunarak kurutulmuş, doğal, katkısız, şeker ilavesiz çıtır {word}. 1 paket yaklaşık {pack_kcal} kalori.',
                   'Freshbak, dondurarak kurutma (freeze-dry) teknolojisiyle meyvenin yalnızca suyunu alır: çıtır çıtır, aromasından ödün vermeden ve hiçbir katkı maddesi eklemeden, yanınızda taşıyabileceğiniz paketlerde.'],
                use=use)


def powder(id_, name, p, av, back, gal, tile, c, dk, nut, tg=()):
    return dict(id=f'{id_}-tozu', t=f'Freeze-Dried {name} Tozu 60 g', short=f'{name} Tozu', sub='60 g · toz haline getirilmiş kuru meyve', col='tozlar',
                p=p, av=av, slug=f'freeze-dried-{id_}-tozu-60g', back=back, gal=gal, tile=tile, c=c, dk=dk, net='60 g', nut=nut, tg=list(tg),
                facts=[('60 g', 'net ağırlık'), (f'{fmt(nut["lif"])} g', 'lif / 100 g'), ('0', 'şeker ilavesi')],
                d=[f'Freeze dried teknolojisiyle dondurularak kurutulmuş {name.lower() if name != "İncir" else "incir"} tozu; toz haline getirilmiş kuru meyve.',
                   'Etiketindeki ibareler: katkısız, şeker ilavesiz. “Tükettiği gıdalara önem verenlere doğal bir lezzet yarattık.”'],
                use=['Smoothie, milkshake ve yoğurda karıştırılır.', 'Dondurma, muffin, kek ve tatlı tariflerinde kullanılır.', 'Hamura ve kremalara doğal renk ve aroma katar.'])


def fmt(v):
    return (f'{v:.1f}'.rstrip('0').rstrip('.') if isinstance(v, float) else str(v)).replace('.', ',')


# Görsel dizinleri: src = 0 (ön), back = arka etiket, gal = yaşam fotoğrafları (freshbak.com ürün sayfasındaki sırayla)
ITEMS = [
    fruit('cilek', 'Çilek', 15, 'çilek dilimleri', 111.99, True, 4, [1, 2, 3], '#d8343f', '#e0475a', '#5e0d18',
          N(358, 1498, 0.6, 0.1, 77, 77, 13, 4.9, '< 0,0125'), 54, tg=['cok-satan']),
    fruit('ahududu', 'Ahududu', 20, 'ahududu', 124.99, True, 5, [1, 2, 3, 4], '#c8365e', '#d24c70', '#560f26',
          N(340, 1423, 4.6, 0, 78, 29, 43, 7.8, 0.02), 68, tg=['cok-satan']),
    fruit('yaban-mersini', 'Yaban Mersini', 20, 'yaban mersini', 124.99, True, 4, [1, 2, 3], '#3a4c9c', '#4a5db0', '#141c44',
          N(320, 1339, 1.7, 0, 82, 56, 14, 3.9, 0.01), 64, tg=['cok-satan']),
    fruit('muz', 'Muz', 30, 'muz', 35.00, False, 3, [1, 2], '#e2b21f', '#efc232', '#5e4506',
          N(370, 1548, '<0,5', 0.2, 84, 35, 8.2, 3.7, 0), 111),
    fruit('incir', 'İncir', 30, 'incir dilimleri', 159.98, True, 2, [1], '#a0466e', '#b35a80', '#40152a',
          N(368, 1548, 4.2, 0, 68, 67, 19, 4.9, 0.02), 110, tg=['yeni']),
    fruit('bogurtlen', 'Böğürtlen', 20, 'böğürtlen', 124.99, True, 2, [1], '#5a2d63', '#6c3a76', '#22102a',
          N(333, 1393, 3.9, 0, 79, 38, 41, 11, 0.02), 67),
    fruit('elma', 'Elma Küp', 25, 'elma küpleri', 79.99, True, 2, [1], '#c9413b', '#d4554c', '#5a1512',
          N(358, 1514, 0, 0, 79, 72, 16, 2.5, 0.02), 90),
    fruit('karadut', 'Karadut', 20, 'karadut', 99.99, True, 3, [1, 2], '#4c1e40', '#5e2a52', '#1e0a19',
          N(323, 1351, 3.0, 0, 74, 61, 13, 11, 0.04), 65),
    fruit('lime', 'Lime', 15, 'lime dilimleri', 45.00, False, 3, [1, 2], '#6aa630', '#7db83a', '#264a10',
          N(355, 1498, 1.4, 0, 71, 12, 19, 4.8, 0.04), 53, use=USE_LIME),
    fruit('misir-bezelye', 'Mısır Bezelye', 40, 'mısır ve bezelye', 45.00, True, 2, [1], '#d8a91e', '#e2b934', '#4d3a05',
          N(326, 1364, 3.1, '<0,5', 65, 21, 15, 17, 0.10), 130, col='sebzeler', use=USE_VEG),
    powder('cilek', 'Çilek', 84.99, True, 3, [1, 2], '#d8343f', '#e0475a', '#5e0d18', N(359, 1519, 0.6, 0.1, 77, 76, 13, 4.9, 0)),
    powder('ahududu', 'Ahududu', 104.00, False, 2, [1], '#c8365e', '#d24c70', '#560f26', N(414, 1738, 4, 0, 69, 25, 38, 6.9, 0)),
    powder('bogurtlen', 'Böğürtlen', 64.99, True, 1, [], '#5a2d63', '#6c3a76', '#22102a', N(348, 1462, 1.2, 0, 60, 29, 31, 8.3, 0)),
    powder('karadut', 'Karadut', 59.99, False, 1, [], '#4c1e40', '#5e2a52', '#1e0a19', N(339, 1430, 2.6, 0, 64, 53, 11, 9.2, 0.2)),
    powder('lime', 'Lime', 35.00, True, 3, [1, 2], '#6aa630', '#7db83a', '#264a10', N(354, 1492, 1.4, 0, 71, 12, 19, 4.8, 0)),
    powder('limon', 'Limon', 49.50, True, 1, [], '#e3c51f', '#ecd23a', '#5a4b05', N(383, 1609, 1.9, 0, 69, 16, 30, 7.7, 0)),
    powder('muz', 'Muz', 55.49, True, 1, [], '#e2b21f', '#efc232', '#5e4506', N(370, 1568, 0.3, 0.2, 84, 35, 8.2, 3.7, 0)),
    powder('seftali', 'Şeftali', 64.99, False, 1, [], '#ec8a3c', '#f29b50', '#6a3008', N(347, 1466, 2.1, 0, 70, 60, 11, 6.4, 0)),
    powder('incir', 'İncir', 64.99, True, None, [], '#a0466e', '#b35a80', '#40152a', N(368, 1548, 4.2, 0, 68, 67, 19, 4.9, 0.02)),
]
ORDER = [i['id'] for i in ITEMS]
COLLECTIONS = {'meyveler': 'Çıtır meyveler', 'sebzeler': 'Çıtır sebzeler', 'tozlar': 'Meyve tozları'}
KL = {'meyveler': 'Meyve', 'sebzeler': 'Sebze', 'tozlar': 'Meyve tozu'}


def src_img(it, k):
    for ext in ('png', 'jpg'):
        p = S('img', f'{it["slug"]}--{k}.{ext}')
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f'{it["slug"]}--{k}')


def pack_cut(path):
    """Paket görselinin kesimi: şeffaf PNG'lerde alfa kutusu, beyaz zeminli JPG'de zemin kesimi."""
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
    lg = Image.open(S('logo.png')).convert('RGBA')
    if not full:
        lg = lg.crop((0, 0, lg.width, 150))   # "eat & be happy" sloganı hariç
    return lg.crop(lg.getbbox())


# ------------------------------------------------------------------ dokular
def write_textures():
    os.makedirs(P('tex'), exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    info = {}
    for it in ITEMS:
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
        cut.save(os.path.join(CACHE, f'{it["id"]}-cut.png'))
        # gusset (alt körük) rengi: paketin alt kenarının rengi
        a = np.asarray(fs)[int(fs.height * .93):int(fs.height * .985), int(fs.width * .2):int(fs.width * .8), :3].reshape(-1, 3)
        gc = '#%02x%02x%02x' % tuple(int(x) for x in np.median(a, 0))
        tex = {'f': data_uri(fs, 88), 'b': data_uri(bs, 86), 'k': 'pouch', 'a': round(ar, 4), 'c': gc}
        with open(P('tex', f'{it["id"]}.js'), 'w') as fh:
            fh.write(f'(window.SADEF_TEX=window.SADEF_TEX||{{}})[{json.dumps(it["id"])}]={json.dumps(tex)};\n')
        info[it['id']] = dict(ar=round(ar, 4))
        print('.', end='', flush=True)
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


def process_images(items):
    for it in items:
        d = P('img', 'p', it['id'])
        os.makedirs(d, exist_ok=True)
        o = next(x for x in ITEMS if x['id'] == it['id'])
        idx = [0] + ([o['back']] if o.get('back') is not None else []) + o.get('gal', [])
        for i, k in enumerate(idx):
            sq = flat(src_img(o, k))
            save_webp(sq, os.path.join(d, f'{i}.webp'), 1200, 84)
            save_webp(sq, os.path.join(d, f'{i}-s.webp'), 520, 80)
        it['n'] = len(idx)
        it['ni'] = -1
        cut = Image.open(os.path.join(CACHE, f'{it["id"]}-cut.png'))
        c = cut.copy(); c.thumbnail((900, 900), Image.LANCZOS); c.save(os.path.join(d, 'cut.webp'), 'WEBP', quality=86, method=6)
        c = cut.copy(); c.thumbnail((420, 420), Image.LANCZOS); c.save(os.path.join(d, 'cut-s.webp'), 'WEBP', quality=82, method=6)
        src = scene_bg(o)
        src.save(os.path.join(d, 'bg.webp'), 'WEBP', quality=80, method=6)
        s2 = src.copy(); s2.thumbnail((640, 640), Image.LANCZOS); s2.save(os.path.join(d, 'bg-s.webp'), 'WEBP', quality=76, method=6)
        src.resize((48, 48), Image.BOX).filter(ImageFilter.GaussianBlur(4)).save(os.path.join(d, 'bgb.webp'), 'WEBP', quality=90)
        it['bgc'], it['bgl'] = theme_color(src)
        # yaşam fotoğrafı (kullanım panelleri için): ilk galeri görseli
        if o.get('gal'):
            sq = flat(src_img(o, o['gal'][0]))
            save_webp(sq, os.path.join(d, 'life.webp'), 900, 80)
            it['life'] = 1
    print('ürün görselleri hazır')


def site_assets():
    d = P('img', 'site')
    os.makedirs(d, exist_ok=True)
    lg = logo_rgba()
    lg.save(os.path.join(d, 'freshbak-logo.png'))
    lg.save(os.path.join(d, 'freshbak-logo.webp'), 'WEBP', quality=94)
    full = logo_rgba(True)
    full.save(os.path.join(d, 'freshbak-logo-full.webp'), 'WEBP', quality=94)
    fav = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    f = lg.copy(); f.thumbnail((124, 124), Image.LANCZOS)
    fav.paste(f, ((128 - f.width) // 2, (128 - f.height) // 2), f)
    fav.save(os.path.join(d, 'favicon.png'))
    # kaide sahnesi: yeşil duvar, altın çerçeveli daire, kütük kaideler (tools/.cache/src/hero-photo.png);
    # geniş/kısa ekranlar için kenarlardan yumuşakça genişletilmiş -x sürümü (tools/stage_ext.py)
    from stage_ext import extend
    im = Image.open(S('hero-photo.png')).convert('RGB')
    im.save(os.path.join(d, 'hero-stage.webp'), 'WEBP', quality=88)
    im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(os.path.join(d, 'hero-stage-s.webp'), 'WEBP', quality=82)
    extend(im).save(os.path.join(d, 'hero-stage-x.webp'), 'WEBP', quality=84)
    print('site görselleri hazır')


def build_items(texinfo=None):
    out = []
    for it in ITEMS:
        x = dict(id=it['id'], handle=it['id'], t=it['t'], short=it['short'], sub=it['sub'], b='Freshbak', k='pouch', kl=KL[it['col']],
                 fruit=it['short'], fk=it['id'], col=[it['col']], qty=1, p=it['p'], c=0, av=it['av'], ask=False,
                 created='2025-01-01', tg=list(it.get('tg', [])) + ([] if it['av'] else ['tukendi']), v=0, d=it['d'], tx=it['id'],
                 col_hex=it['c'], tile=it['tile'], dk=it['dk'], facts=it['facts'], nut=it['nut'], net=it['net'], use=it['use'],
                 src=f'https://www.freshbak.com/urun/{it["slug"]}')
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
          f'window.SADEF_DATA={json.dumps({"products": out, "collections": COLLECTIONS, "fruits": fruits, "shop": ""}, ensure_ascii=False)};\n')
    open(P('js', 'data.js'), 'w', encoding='utf-8').write(js)
    cols = {h: {'title': t, 'handles': [i['id'] for i in items if h in i['col']]} for h, t in COLLECTIONS.items()}
    json.dump({'items': items, 'collections': cols, 'order': ORDER}, open(P('tools', 'catalog.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=0)
    print(f'js/data.js yazıldı ({len(out)} ürün)')


def main():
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
