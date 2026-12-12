#!/usr/bin/env python3
"""
Nutmaster mağaza sitesi (tasarım önizlemesi): veri ve görsel üretimi.

Kaynaklar (tools/.cache/src):
  mgi/   Migros ürün sayfalarındaki fotoğraflar (fiyat ve besin değerleri de o sayfalardan)
  img/   nutmaster.com.tr (Wix) ürün görselleri ve logo
Fiyatı doğrulanamayan ürünler fiyatsız ("Fiyat için arayın") listelenir; değer uydurulmaz.

Ürettikleri:
  js/data.js        ürün kataloğu
  tex/<ürün>.js     3D kavanoz: ön yüz (fotoğraf), arka yüz (etiket), silüet profili (tools/jar.py)
  img/p/<ürün>/     galeri, kesim (cut.webp), sahne (bg.webp, bgb.webp)
  img/site/         logo, favicon, menü ikonları
Sonra: node tools/stage.js (kaide sahnesi) && node tools/render3d.js && node tools/poster.js
"""
import json, os, sys

import numpy as np
from PIL import Image, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imgkit import data_uri, save_webp  # noqa: E402
from backdrop import theme_color  # noqa: E402
import jar  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'tools', '.cache', 'src')
FONTS = os.path.join(ROOT, 'tools', 'fonts')
CACHE = os.path.join(ROOT, 'tools', '.cache', 'tex')


def P(*a):
    return os.path.join(ROOT, *a)


def S(*a):
    return os.path.join(SRC, *a)


MAKER = ['Üretici: DKC Grup Gıda Sanayi A.Ş.', 'Fatsa OSB, M. Akif Beşik Sok. No:5', '52400 Fatsa / Ordu · Türkiye']

# Migros ürün sayfalarındaki besin değerleri (100 g)
NUT = {
    'k700': dict(kcal=565, kj=2365, yag=34, doymus=6.6, karb=58, seker=55, lif=1.7, protein=6.0, tuz=0.3),
    'sutlu': dict(kcal=569, kj=2380, yag=34.1, doymus=6.3, karb=56.2, seker=52.6, lif=3.4, protein=7.9, tuz=0.4),
    'f100': dict(kcal=620, kj=2591, yag=49.9, doymus=7.2, karb=12.9, seker=4.6, protein=25.4, tuz=0.0),
    'sekersiz': dict(kcal=631, kj=2631, yag=48.7, doymus=7.9, karb=20.8, seker=3.7, protein=23.8, tuz=0.4),
    'uzum': dict(kcal=577, kj=2415, yag=40.6, doymus=6.8, karb=28.8, seker=16.0, lif=7.4, protein=20.4, tuz=0.4),
    'sticks': dict(kcal=511, kj=2138, yag=27, doymus=6.1, karb=59, seker=40, lif=1.7, protein=7.1, tuz=0.4),
}

# id, ad, kısa ad, alt satır, koleksiyon, fiyat (Migros; None = doğrulanamadı), kaynak, etiket bandı (y0, y1),
# karo rengi, sahne rengi, koyu ton, etiket adı (arka yüz), açıklama
ITEMS = [
    dict(id='k700', t='Kakaolu Fındık Ezmesi 700 g', short='Kakaolu', sub='700 g · %15 fındık', col='findik', p=119.95,
         src='mgi/7151716_1-bea277.jpg', back='mgi/07151716_2-890ea7.jpg', lb=(.42, .85), tile='#6a3a26', c='#8a4a2c', dk='#2b140b',
         ln='Kakaolu Fındık Ezmesi', net='700 g', tg=['cok-satan'],
         facts=[('700 g', 'aile boyu'), ('%15', 'fındık'), ('%5', 'kakao tozu')],
         d=['Nutmaster kakaolu fındık ezmesi; %15 fındık ve %5 kakao tozuyla hazırlanır. 700 gramlık aile boyu kavanoz.',
            'İçindekiler: şeker, bitkisel yağlar (pamuk, ayçiçek, palm), fındık (%15), peynir altı suyu tozu (süt ürünü), yağsız süt tozu, kakao tozu (%5), emülgatör (ayçiçek lesitini), aroma vericiler (çikolata, fındık, vanilin).',
            'Alerjen uyarısı: fındık ve süt ürünü içerir. Eser miktarda yer fıstığı, gluten ve soya ürünü içerebilir. Serin ve kuru yerde muhafaza ediniz.']),
    dict(id='sutlu', t='Sütlü Fındık Kreması 400 g', short='Sütlü', sub='400 g · %25 fındık', col='findik', p=132.50,
         src='mgi/09024399-48c152.jpg', lb=(.30, .92), tile='#a8744d', c='#c08a5e', dk='#4a2b16', ln='Sütlü Fındık Kreması', net='400 g', tg=['cok-satan'],
         facts=[('%25', 'fındık'), ('400 g', 'kavanoz'), ('7,9 g', 'protein / 100 g')],
         d=['Nutmaster sütlü fındık kreması; %25 fındık içerir. Etiketindeki adıyla “Hazelnut cream with milk”.',
            'Kahvaltıda ekmeğe, krebe ya da waffle’a sürülür. 400 gramlık kavanoz.']),
    dict(id='f100', t='%100 Yerfıstığı Ezmesi 360 g', short='%100 Fıstık', sub='360 g · %100 yerfıstığı', col='yerfistigi', p=99.00,
         src='mgi/09024203-09fac5.jpg', lb=(.34, .86), lbg=(32, 28, 26), tile='#2a2421', c='#c58a48', dk='#2a1a0c', ln='%100 Yerfıstığı Ezmesi', net='360 g', tg=['cok-satan'],
         facts=[('%100', 'yerfıstığı'), ('25,4 g', 'protein / 100 g'), ('4,6 g', 'şeker / 100 g')],
         d=['Nutmaster %100 yerfıstığı ezmesi. 100 gramında 25,4 g protein bulunur.',
            'Sporcuların ve sade lezzet arayanların kavanozu; kahvaltıda, smoothie’de ve tariflerde kullanılır. 360 gramlık kavanoz.']),
    dict(id='sekersiz', t='Şeker İlavesiz Yerfıstığı Ezmesi 340 g', short='Şeker İlavesiz', sub='340 g · %93 yerfıstığı', col='yerfistigi', p=131.50,
         src='img/3e5334_8e31cc8e9c9e4b7bbda4e65ad7f81fa8~mv2.png', gal=['mgi/09024204-f5207d.jpg'], lb=(.38, .92), lbg=(38, 138, 60), tile='#2c8a3d', c='#3b9a4b', dk='#11391a',
         ln='Şeker İlavesiz Yerfıstığı Ezmesi', net='340 g',
         facts=[('%93', 'yerfıstığı'), ('3,7 g', 'şeker / 100 g'), ('23,8 g', 'protein / 100 g')],
         d=['Nutmaster şeker ilavesiz yerfıstığı ezmesi; %93 yerfıstığı içerir. 100 gramında 3,7 g şeker, 23,8 g protein bulunur.',
            'Etiketindeki adıyla “No sugar added peanut butter”. 340 gramlık kavanoz.']),
    dict(id='uzum', t='Kuru Üzümlü Yerfıstığı Ezmesi 360 g', short='Kuru Üzümlü', sub='360 g · %76 yerfıstığı', col='yerfistigi', p=None,
         src='mgi/09024369-44c3ff.jpg', lb=(.30, .83), lbg=(40, 76, 168), tile='#2b4eae', c='#3a5fc4', dk='#12224f', ln='Kuru Üzümlü Yerfıstığı Ezmesi', net='360 g', tg=['yeni'],
         facts=[('%76', 'yerfıstığı'), ('7,4 g', 'lif / 100 g'), ('20,4 g', 'protein / 100 g')],
         d=['Nutmaster kuru üzümlü yerfıstığı ezmesi; %76 yerfıstığı ve kuru üzüm. Etiketinde “şeker ilavesiz” ibaresi yer alır.',
            '100 gramında 7,4 g lif ve 20,4 g protein bulunur. 360 gramlık kavanoz.']),
    dict(id='sticks', t='Kakaolu Fındık Kreması & Grissini 52 g', short='Sticks', sub='52 g · kreması ve grissinisi bir arada', col='atistirmalik', p=28.95,
         src='mgi/07150044-cc1f35.jpg', lb=(.08, .97), tile='#c8102e', c='#d42a3f', dk='#4f0612', ln='Kakaolu Fındık Kreması & Grissini', net='52 g', tg=['cok-satan'],
         facts=[('52 g', 'tek kap'), ('2’si 1', 'krema + grissini'), ('7,1 g', 'protein / 100 g')],
         d=['Nutmaster Sticks: kakaolu fındık kreması ve grissini çubukları tek kapta. Çubuğu kremaya batırın, afiyetle yiyin.',
            'Okul çantasına, ofise ve yola; 52 gramlık pratik atıştırmalık.']),
    dict(id='k400', t='Şeker İlavesiz Kakaolu Fındık Ezmesi 400 g', short='Şeker İlavesiz Kakaolu', sub='400 g · %13 fındık', col='findik', p=None,
         src='img/3e5334_b5ee35d313cd47929943bd1645b0c11f~mv2.png', lb=(.35, .88), tile='#2556b6', c='#2f66cc', dk='#0e2350',
         ln='Şeker İlavesiz Kakaolu Fındık Ezmesi', net='400 g',
         facts=[('%13', 'fındık'), ('400 g', 'kavanoz'), ('0', 'ilave şeker')],
         d=['Nutmaster şeker ilavesiz kakaolu fındık ezmesi; %13 fındık içerir. Etiketindeki adıyla “No sugar added hazelnut spread with cocoa”.',
            '400 gramlık kavanoz.']),
    dict(id='mini', t='Kakaolu Fındık Ezmesi 35 g', short='Mini', sub='35 g · %15 fındık', col='findik', p=None,
         src='img/3e5334_09d177d3776849bab74df7c57c536d31~mv2.png', lb=(.35, .90), tile='#8577bd', c='#9b8dd0', dk='#2f2850',
         ln='Kakaolu Fındık Ezmesi', net='35 g',
         facts=[('35 g', 'mini kavanoz'), ('%15', 'fındık'), ('1', 'kahvaltılık')],
         d=['Nutmaster kakaolu fındık ezmesinin 35 gramlık mini kavanozu; %15 fındık içerir.',
            'Kahvaltı tabağına, otel ve kafe servislerine, beslenme çantasına uygun boy.']),
    dict(id='krokan', t='Krokantlı Fındık Kreması', short='Krokantlı', sub='%25 fındık · krokant parçacıklı', col='findik', p=None,
         src='img/3e5334_c4f91fef3bef461aa0ea40983c76fa55~mv2.jpg', lb=(.30, .93), tile='#8a5a3a', c='#a8714b', dk='#3a2213',
         ln='Krokantlı Fındık Kreması', net='',
         facts=[('%25', 'fındık'), ('krokant', 'parçacıklı'), ('Nutmaster', 'Fatsa')],
         d=['Nutmaster krokantlı fındık kreması; %25 fındık içerir. Etiketindeki adıyla “Crunchy hazelnut cream”.',
            'Kremanın yumuşaklığı ile krokant parçacıkların çıtırlığı aynı kavanozda.']),
    dict(id='f70', t='Fındık Ezmesi %70 Fındık', short='%70 Fındık', sub='Cam kavanoz · %70 fındık', col='findik', p=None,
         src='img/3e5334_2f6ef6fdd2654f6183d594f435c772dc~mv2.png', lb=(.37, .96), lbg=(46, 120, 58), tile='#3b6d2e', c='#4f8a3c', dk='#17301a',
         ln='Fındık Ezmesi', net='',
         facts=[('%70', 'fındık'), ('cam', 'kavanoz'), ('glutensiz', 'etiket ibaresi')],
         d=['Dolu dolu %70 fındık: Nutmaster fındık ezmesi, cam kavanozda. Etiketinde “gluten içermez” ibaresi yer alır.',
            'Etiketindeki adıyla “Hazelnut paste”. Kahvaltıda, tatlı ve pasta tariflerinde kullanılır.']),
    dict(id='f81', t='Yerfıstığı Ezmesi %81 Yerfıstığı', short='Yerfıstığı', sub='%81 yerfıstığı', col='yerfistigi', p=None,
         src='img/3e5334_fc02f6253f264e0895a58f782029c503~mv2.png', lb=(.35, .90), tile='#d9a91a', c='#e8bd2a', dk='#5f4a07',
         ln='Yerfıstığı Ezmesi', net='',
         facts=[('%81', 'yerfıstığı'), ('kremamsı', 'kıvam'), ('Nutmaster', 'Fatsa')],
         d=['Nutmaster yerfıstığı ezmesi; %81 yerfıstığı içerir. Etiketindeki adıyla “Peanut butter”.',
            'Ekmeğe sürülür, meyveyle ve yulafla buluşur.']),
    dict(id='tahin', t='Susam Tahinli Krema', short='Tahinli', sub='%45 tahin', col='atistirmalik', p=None,
         src='img/3e5334_effde9ef79d54a53bb5adba4a21a1496~mv2.png', lb=(.36, .95), tile='#c49b22', c='#d8b23a', dk='#5a470c',
         ln='Susam Tahinli Krema', net='',
         facts=[('%45', 'tahin'), ('susam', 'lezzeti'), ('Nutmaster', 'Fatsa')],
         d=['Nutmaster susam tahinli krema; %45 tahin içerir.',
            'Tahinin susam lezzetini sürülebilir bir kremada buluşturur; kahvaltıda ekmeğe ve tatlılara.']),
]
ORDER = [i['id'] for i in ITEMS]
COLLECTIONS = {'findik': 'Fındık ezmeleri ve kremaları', 'yerfistigi': 'Yerfıstığı ezmeleri', 'atistirmalik': 'Tahin ve atıştırmalık'}
KL = {'findik': 'Fındık', 'yerfistigi': 'Yerfıstığı', 'atistirmalik': 'Atıştırmalık'}


def F(size, w='700'):
    for f in [f'general-sans-{w}.ttf', 'GeneralSans-Bold.ttf']:
        p = os.path.join(FONTS, f)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    fb = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if w >= '600' else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    return ImageFont.truetype(fb, size)


# ------------------------------------------------------------------ logo
def logo_rgba():
    lg = Image.open(S('img', '3e5334_5c39fc57d817451ba77e131240a0cb77~mv2.png')).convert('RGBA')
    return lg.crop(lg.getbbox())


def logo_white(lg):
    """Koyu zemin için: koyu gri 'master' beyaza çekilir, kırmızı 'Nut' korunur."""
    a = np.asarray(lg).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3]
    red = (rgb[..., 0] > rgb[..., 1] + 50)
    out = rgb.copy(); out[~red] = [255, 255, 255]
    return Image.fromarray(np.dstack([out, al]).clip(0, 255).astype(np.uint8), 'RGBA')


# ------------------------------------------------------------------ dokular
def write_textures():
    os.makedirs(P('tex'), exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    logo = logo_rgba()
    info = {}
    for it in ITEMS:
        cut = jar.load_cut(S(it['src']))
        front, prof, ar = jar.recenter(cut, 1024)
        Wt, Ht = front.size
        if it.get('back'):
            bc = jar.load_cut(S(it['back']))
            back, _, _ = jar.recenter(bc, 1024)
            back = back.resize((Wt, Ht), Image.LANCZOS)
        else:
            lbl = dict(label_name=it['ln'], nut=NUT.get(it['id']), maker=MAKER, net=it['net'], claim=it['facts'][0])
            back = jar.back_label(front, *it['lb'], lbl, F, logo, bg=it.get('lbg'))
        fo, bo = jar.opaque(front), jar.opaque(back)
        capc = jar.cap_color(front, .2)
        front.save(os.path.join(CACHE, f'{it["id"]}-cut.png'))
        bo.save(os.path.join(CACHE, f'{it["id"]}-b.png'))
        tex = {'f': data_uri(fo, 88), 'b': data_uri(bo, 86), 'k': 'jar', 'a': round(ar, 4), 'c': capc,
               'pr': jar.profile_points(prof, 80)}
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
    """Ürün sahnesi: ürün renginde yumuşak stüdyo ışığı + büyütülmüş, çok bulanık kavanoz izi."""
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
    w = ga[..., 3:4] / 255 * .35
    a = a * (1 - w) + ga[..., :3] * w
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def process_images(items):
    for it in items:
        d = P('img', 'p', it['id'])
        os.makedirs(d, exist_ok=True)
        o = next(x for x in ITEMS if x['id'] == it['id'])
        srcs = [o['src']] + ([o['back']] if o.get('back') else []) + o.get('gal', [])
        for i, s in enumerate(srcs):
            im = Image.open(S(s))
            if im.mode in ('RGBA', 'LA', 'P'):
                im = im.convert('RGBA'); bg = Image.new('RGB', im.size, (255, 255, 255)); bg.paste(im, (0, 0), im); im = bg
            im = im.convert('RGB')
            # beyaz zeminde ortala, kare yap
            w, h = im.size; s_ = max(w, h)
            sq = Image.new('RGB', (s_, s_), (255, 255, 255)); sq.paste(im, ((s_ - w) // 2, (s_ - h) // 2))
            save_webp(sq, os.path.join(d, f'{i}.webp'), 1200, 84)
            save_webp(sq, os.path.join(d, f'{i}-s.webp'), 520, 80)
        it['n'] = len(srcs)
        it['ni'] = -1
        cut = Image.open(os.path.join(CACHE, f'{it["id"]}-cut.png'))
        c = cut.copy(); c.thumbnail((900, 900), Image.LANCZOS); c.save(os.path.join(d, 'cut.webp'), 'WEBP', quality=86, method=6)
        c = cut.copy(); c.thumbnail((420, 420), Image.LANCZOS); c.save(os.path.join(d, 'cut-s.webp'), 'WEBP', quality=82, method=6)
        src = scene_bg(o)
        src.save(os.path.join(d, 'bg.webp'), 'WEBP', quality=80, method=6)
        s2 = src.copy(); s2.thumbnail((640, 640), Image.LANCZOS); s2.save(os.path.join(d, 'bg-s.webp'), 'WEBP', quality=76, method=6)
        src.resize((48, 48), Image.BOX).filter(ImageFilter.GaussianBlur(4)).save(os.path.join(d, 'bgb.webp'), 'WEBP', quality=90)
        it['bgc'], it['bgl'] = theme_color(src)
    print('ürün görselleri hazır')


def site_assets():
    d = P('img', 'site')
    os.makedirs(d, exist_ok=True)
    lg = logo_rgba()
    lg.save(os.path.join(d, 'nutmaster-logo.png'))
    w = 600
    lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS).save(os.path.join(d, 'nutmaster-logo.webp'), 'WEBP', quality=92)
    lw = logo_white(lg)
    lw.resize((w, int(lw.height * w / lw.width)), Image.LANCZOS).save(os.path.join(d, 'nutmaster-logo-w.webp'), 'WEBP', quality=92)
    # favicon: kırmızı "Nut"
    a = np.asarray(lg)
    red = (a[..., 0].astype(int) > a[..., 1].astype(int) + 50) & (a[..., 3] > 60)
    ys, xs = np.where(red)
    nut = lg.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    fav = Image.new('RGBA', (128, 128), (255, 255, 255, 0))
    nut.thumbnail((120, 120), Image.LANCZOS)
    fav.paste(nut, ((128 - nut.width) // 2, (128 - nut.height) // 2), nut)
    fav.save(os.path.join(d, 'favicon.png'))
    # menü ikonları: küçük kavanoz kesimleri (üzerine gelince yazının yanında belirir)
    for k in ['k700', 'f70', 'f100', 'tahin', 'mini', 'sutlu', 'sticks']:
        p = os.path.join(CACHE, f'{k}-cut.png')
        if os.path.exists(p):
            c = Image.open(p); c.thumbnail((80, 80), Image.LANCZOS)
            sq = Image.new('RGBA', (80, 80), (0, 0, 0, 0)); sq.paste(c, ((80 - c.width) // 2, (80 - c.height) // 2), c)
            sq.save(os.path.join(d, f'fr-{k}.webp'), 'WEBP', quality=88)
    # kaide sahnesi tools/stage.js ile render edilir (tools/.cache/src/hero-stage.png ve genişletilmiş -x)
    hs = os.path.join(SRC, 'hero-stage.png')
    if os.path.exists(hs):
        im = Image.open(hs).convert('RGB')
        im.save(os.path.join(d, 'hero-stage.webp'), 'WEBP', quality=88)
        im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(os.path.join(d, 'hero-stage-s.webp'), 'WEBP', quality=82)
        Image.open(os.path.join(SRC, 'hero-stage-x.png')).convert('RGB').save(os.path.join(d, 'hero-stage-x.webp'), 'WEBP', quality=84)
    print('site görselleri hazır')


def build_items(texinfo=None):
    out = []
    for it in ITEMS:
        x = dict(id=it['id'], handle=it['id'], t=it['t'], short=it['short'], sub=it['sub'], b='Nutmaster', k='jar', kl=KL[it['col']],
                 fruit=it['short'], fk=it['id'], col=[it['col']], qty=1, p=it['p'] or 0, c=0, av=bool(it['p']), ask=not it['p'],
                 created='2025-01-01', tg=list(it.get('tg', [])), v=0, d=it['d'], tx=it['id'], col_hex=it['c'], tile=it['tile'], dk=it['dk'],
                 facts=it['facts'], nut=NUT.get(it['id']), net=it['net'])
        if texinfo:
            x['ar'] = texinfo[it['id']]['ar']
        out.append(x)
    return out


def write_data(items):
    keep = ['id', 't', 'short', 'sub', 'b', 'k', 'kl', 'fruit', 'fk', 'qty', 'p', 'c', 'v', 'av', 'ask', 'col', 'tg', 'd', 'n', 'ni', 'ar',
            'col_hex', 'created', 'bgc', 'bgl', 'tx']
    out = [{k: it.get(k) for k in keep if it.get(k) not in (None, '', [])} for it in items]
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
