"""Natuva demo sitesi — veri ve görsel hattı.

Kaynaklar tools/.cache/src altında (natuva.com.tr ikas mağazasından alınmış ürün fotoğrafları,
products.json, logo). Çıktılar:
  img/p/<id>-<k>.webp      ürün fotoğrafları (1200 ve 600 px)
  img/site/*.webp          logo (altın / krem), bölüm görselleri
  js/data.js               window.NATUVA_DATA (ürünler + 3D tanımları)
Etiket dokuları için: python3 tools/textures.py   ·   3D kart görselleri: node tools/render.js
Sayfalar: python3 tools/pages.py
"""
import json, sys
from pathlib import Path
from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'tools' / '.cache' / 'src'
PH = SRC / 'photos'

# 3D tanımlar (n3d.js SHAPES ile eşleşir)
P3D = {
    'suyu-720': dict(shape='b720', label='suyu-720', liquid='#3a0b1f'),
    'suyu-250': dict(shape='b250', label='suyu-250', liquid='#4d0f26'),
    'minikler': dict(shape='b250', label='minikler', liquid='#4d0f26'),
    'eksi': dict(shape='dorica', label='eksi', liquid='#c98a33', glass='#f1f5e8'),
    'marmelat': dict(shape='jarM', label='marmelat', liquid='#3b0c22'),
    'tursu-sade-500': dict(shape='jar500', label='tursu-sade-500', content='koruk'),
    'tursu-acili-500': dict(shape='jar500', label='tursu-acili-500', content='koruk-acili'),
    'tursu-sade-300': dict(shape='jar300', label='tursu-sade-300', content='koruk'),
    'tursu-acili-300': dict(shape='jar300', label='tursu-acili-300', content='koruk-acili'),
    'misir-unu': dict(shape='box', front='mu-front', back='mu-back', side='mu-side', side2='mu-side2', top='mu-top', dims=[14, 19, 5.9]),
}

CATS = [
    ('icecek', 'Üzüm Suları'),
    ('kahvalti', 'Marmelat'),
    ('tursu', 'Koruk & Turşu'),
    ('mutfak', 'Mutfak'),
    ('hediye', 'Hediye Kutuları'),
]

# (id, kaynak slug, ad, kategori, 3D, tema rengi, kısa, etiketler, foto sırası)
CATALOG = [
    ('uzum-suyu-720', '100-kokulu-uzum-suyu-720-ml', '%100 Kokulu Üzüm Suyu 720 ml', 'icecek', 'suyu-720', '#5a1a33',
     'Pestisitsiz Isabella üzümünden, şeker ve katkı eklenmeden.', ['cok-satan', 'sekersiz'], [0, 1, 2, 3]),
    ('uzum-suyu-250', '100-kokulu-uzum-suyu-250-ml', '%100 Kokulu Üzüm Suyu 250 ml', 'icecek', 'suyu-250', '#6b1f3a',
     'Tek içimlik; çantada, ofiste, yolda.', ['sekersiz'], [0, 1, 2, 3, 4]),
    ('uzum-suyu-minikler', '100-kokulu-uzum-suyu-minikler-250-ml', '%100 Kokulu Üzüm Suyu Minikler 250 ml', 'icecek', 'minikler', '#d9533f',
     'Beslenme çantalarının yeni yıldızı. Şeker ilavesiz.', ['yeni', 'sekersiz'], [4, 0, 1, 2, 3]),
    ('marmelat', 'kokulu-uzum-marmelati-250-g', 'Geleneksel Kokulu Üzüm Marmelatı 250 g', 'kahvalti', 'marmelat', '#5f4a85',
     'Buhar kazanında, katkısız pişirilen geleneksel marmelat.', ['cok-satan'], [2, 3, 0, 1, 4, 5]),
    ('koruk-eksisi', 'kokulu-uzum-koruk-eksisi-250-ml', 'Koruk Ekşisi 250 ml', 'mutfak', 'eksi', '#5f8a37',
     'Salata, sarma ve yemeklere doğal ekşilik.', [], [2, 0, 1, 3]),
    ('sade-koruk-tursusu-500', 'kokulu-uzum-koruk-tursusu-500-g', 'Sade Koruk Turşusu 500 g', 'tursu', 'tursu-sade-500', '#3f6b52',
     'Kütür kütür, geleneksel sade koruk turşusu.', ['cok-satan'], [0, 1, 2, 3, 4]),
    ('acili-koruk-tursusu-500', 'acili-koruk-tursusu-500-g', 'Acılı Koruk Turşusu 500 g', 'tursu', 'tursu-acili-500', '#c2432a',
     'Acı sevenler için Karadeniz usulü koruk turşusu.', [], [0, 1, 2, 3, 4]),
    ('sade-koruk-tursusu-300', 'sade-koruk-tursusu-300-g', 'Sade Koruk Turşusu 300 g', 'tursu', 'tursu-sade-300', '#3f6b52',
     'Tanışmalık boy: sade koruk turşusu.', ['yeni'], [0, 1, 2]),
    ('acili-koruk-tursusu-300', 'acili-koruk-tursusu-300-g', 'Acılı Koruk Turşusu 300 g', 'tursu', 'tursu-acili-300', '#c2432a',
     'Tanışmalık boy: acılı koruk turşusu.', ['yeni'], [0, 1, 2]),
    ('misir-unu', 'misir-unu-katkisiz-ata-tohum', 'Ata Tohumu Mısır Unu 1000 g', 'mutfak', 'misir-unu', '#c9902a',
     'Su değirmeninde öğütülmüş, katkısız ve glutensiz.', ['glutensiz'], [0, 1, 2, 3]),
    ('pepecura-paketi', 'kendin-yap-pepecura-paketi', 'Kendin Yap Pepeçura Paketi', 'mutfak', None, '#6b2440',
     'Kokulu üzüm suyu + ata tohumu mısır unu: pepeçura evde.', ['tarif'], [0, 1, 2]),
    ('tanisma-paketi', 'tanisma-paketi', 'Tanışma Paketi', 'hediye', None, '#9c855a',
     'Üzüm suları, marmelat ve mısır unuyla NATUVA’yı tanıyın.', ['cok-satan'], [0, 1]),
    ('lezzet-dalgalari', 'lezzet-dalgalari-hediye-paketi', 'Lezzet Dalgaları Hediye Paketi', 'hediye', None, '#9c855a',
     'Üzüm suyu, mısır unu ve marmelatlı bronz paket.', [], [0, 1, 2]),
    ('tatli-esinti', 'tatli-esinti-hediye-paketi', 'Tatlı Esinti Hediye Paketi', 'hediye', None, '#9c855a',
     'Minikler, 250 ml, Mor Meyveler ve marmelat.', [], [0, 1, 2, 3, 4]),
    ('gizemli-paket', 'gizemli-hediye-paketi', 'Gizemli Hediye Paketi', 'hediye', None, '#9c855a',
     'Fermente ve katkısız lezzetlerden bir seçki.', [], [0, 1, 2, 3]),
    ('asil-tatlar', 'asil-tatlar-hediye-paketi', 'Asil Tatlar Hediye Paketi', 'hediye', None, '#9c855a',
     'Üzüm suyu 720 ml, koruk ekşisi ve koruk turşusu.', [], [0, 1, 2, 3]),
    ('saf-enerji', 'saf-enerji-hediye-paketi', 'Saf Enerji Hediye Paketi', 'hediye', None, '#9c855a',
     '6 adet 250 ml %100 kokulu üzüm suyu.', [], [0, 1, 2, 3]),
    ('gizli-tat-hazinesi', 'gizli-tat-hazinesi-hediye-paketi1615', 'Gizli Tat Hazinesi Hediye Paketi', 'hediye', None, '#9c855a',
     'Üzüm suyu, turşu, ekşi, marmelat ve mısır unu bir arada.', ['cok-satan'], [0, 1, 2, 3]),
    ('uzum-ruzgari', 'uzum-ruzgari-hediye-kutusu', 'Üzüm Rüzgarı Kurumsal Kutu', 'hediye', None, '#9c855a',
     'Kurumsal hediye kutusu — yüksek adetlerde özel fiyat.', ['kurumsal'], [0, 1]),
    ('lezzet-harmani', 'on-siparis-lezzet-harmani-hediye-kutusu-10-adet', 'Lezzet Harmanı Kurumsal Kutu', 'hediye', None, '#9c855a',
     'En az 10 adet; üzüm suyu ve Mor Meyveler.', ['kurumsal'], [0, 1, 2, 3]),
    ('dogal-guc', 'dogal-guc-hediye-kutusu', 'Doğal Güç Kurumsal Kutu', 'hediye', None, '#9c855a',
     'Minikler ve 250 ml üzüm suyuyla kurumsal kutu.', ['kurumsal'], [0, 1, 2, 3]),
]

TAGS = {'cok-satan': 'Çok satan', 'yeni': 'Yeni', 'sekersiz': 'Şeker ilavesiz', 'glutensiz': 'Glutensiz', 'tarif': 'Tarifli', 'kurumsal': 'Kurumsal'}

LONG = {
    'uzum-suyu-720': 'Karadeniz köylerinde, evlerin önündeki asmalarda pestisitsiz yetişen kokulu üzümler (Isabella) elle toplanır, doğal yöntemle sıkılır. Şeker, tatlandırıcı ya da koruyucu eklenmez; pastörize edilmeden şişelenir. Soğuk için, buzla, bir dal biberiyeyle ya da ılık bir kış içeceği olarak.',
    'uzum-suyu-250': 'Aynı saf kokulu üzüm suyu, tek içimlik şişede. Çantaya, beslenmeye, ofis buzdolabına. Şeker ve katkı eklenmeden; içinde yalnızca üzümün kendi şekeri var.',
    'uzum-suyu-minikler': 'Minikler serisi, çocuklar için tasarlanmış neşeli etiketiyle %100 kokulu üzüm suyu. Şeker ilavesiz, koruyucusuz; beslenme çantasına gönül rahatlığıyla.',
    'marmelat': 'Kokulu üzüm ve kendi suyu, buhar kazanında yavaşça pişirilir. Katkı maddesi ve koruyucu içermez. Kahvaltıda, tahin yanında, kurabiye arasında ya da peynirle.',
    'koruk-eksisi': 'Olgunlaşmamış kokulu üzümden (koruk) elde edilen katkısız ekşi. Salatalara, yaprak sarmaya, kebaplara; limon yerine doğal bir ekşilik.',
    'sade-koruk-tursusu-500': 'Kokulu üzüm koruğu, kaya tuzu ve defne yaprağıyla Karadeniz usulü kurulur. Kütür kütür; kahvaltıda, mezelerde, sarmaların arasında.',
    'acili-koruk-tursusu-500': 'Sade koruk turşusunun acı biberle buluşan hali. Katkısız, fermente; sofraların iddialı lezzeti.',
    'sade-koruk-tursusu-300': 'Koruk turşusuyla tanışmak için ideal boy. Kaya tuzu, sarımsak ve defne yaprağı; katkı yok.',
    'acili-koruk-tursusu-300': 'Acılı koruk turşusu, tanışmalık boyda. Acı biber ve sarımsakla, katkısız.',
    'misir-unu': 'Doğu Karadeniz köylerinde ilaçsız yetişen ata tohumu mısırlar, su değirmeninde taş ile öğütülür, elenir. Katkısız ve glutensiz; mısır ekmeği, kuymak ve pepeçura için.',
    'pepecura-paketi': 'Karadeniz’in geleneksel tatlısı pepeçura için gereken her şey: %100 kokulu üzüm suyu ve ata tohumu mısır unu, tarifiyle birlikte. Tek tencere, yirmi dakika.',
}


def load_src():
    ps = {p['slug']: p for p in json.load(open(SRC / 'products.json'))}
    ps['tanisma-paketi'] = dict(slug='tanisma-paketi', name='Tanışma Paketi', price=1973, disc=1578, imgs=['', ''],
                                desc='|| Karadeniz’in bereketli topraklarında yetişen pestisitsiz kokulu üzümlerle hazırladığımız %100 doğal meyve sularımız, kokulu üzüm marmelatımız ve ata tohumu, katkısız mısır unumuzla tanışmaya ne dersiniz?')
    return ps


def clean_desc(s):
    a, _, b = s.partition('||')
    a, b = a.strip(), b.strip()
    return b or a


def photo(slug, k):
    f = PH / f'{slug}-{k}.webp'
    try:
        im = Image.open(f)
        im.load()
        return im.convert('RGB')
    except Exception:
        return None


def save_photo(im, base, sizes=(1200, 600)):
    out = []
    for s in sizes:
        x = im.copy()
        x.thumbnail((s, s), Image.LANCZOS)
        p = ROOT / 'img' / 'p' / f'{base}-{s}.webp'
        x.save(p, 'WEBP', quality=80, method=6)
        out.append(p.relative_to(ROOT).as_posix())
    return out


def recolor(im, rgb):
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    lum = a[..., :3].mean(-1, keepdims=True) / 255
    out = np.zeros_like(a)
    out[..., :3] = np.array(rgb, np.float32) * (0.75 + 0.25 * lum)
    out[..., 3] = a[..., 3]
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))


def site_assets():
    d = ROOT / 'img' / 'site'
    d.mkdir(parents=True, exist_ok=True)
    logo = Image.open(SRC / 'logo.webp').convert('RGBA')
    logo = logo.crop(logo.getbbox())
    recolor(logo, (156, 133, 90)).save(d / 'logo-gold.webp', 'WEBP', quality=92, lossless=False)
    recolor(logo, (246, 239, 226)).save(d / 'logo-cream.webp', 'WEBP', quality=92)
    mark = Image.open(SRC / 'mark.webp').convert('RGBA')
    mark = mark.crop(mark.getbbox())
    recolor(mark, (156, 133, 90)).resize((64, 64), Image.LANCZOS).save(d / 'favicon.png')
    # bölüm görselleri (ana sayfa / hikâye): ürün fotoğraflarından seçme
    picks = {
        'pour': ('100-kokulu-uzum-suyu-250-ml', 2), 'table': ('100-kokulu-uzum-suyu-250-ml', 3),
        'winter': ('saf-enerji-hediye-paketi', 3), 'cookies': ('saf-enerji-hediye-paketi', 4),
        'koruk-plate': ('kokulu-uzum-koruk-tursusu-500-g', 1), 'koruk-hand': ('kokulu-uzum-koruk-tursusu-500-g', 2),
        'koruk-pick': ('gizemli-hediye-paketi', 3), 'marmelat-bread': ('kokulu-uzum-marmelati-250-g', 0),
        'marmelat-spoon': ('kokulu-uzum-marmelati-250-g', 1), 'breakfast': ('kokulu-uzum-marmelati-250-g', 4),
        'pepecura': ('kendin-yap-pepecura-paketi', 2), 'misir': ('misir-unu-katkisiz-ata-tohum', 2),
        'apron': ('100-kokulu-uzum-suyu-720-ml', 3), 'hands': ('100-kokulu-uzum-suyu-720-ml', 2),
        'basket': ('100-kokulu-uzum-suyu-minikler-250-ml', 4), 'kids': ('100-kokulu-uzum-suyu-minikler-250-ml', 0),
        'gift-box': ('dogal-guc-hediye-kutusu', 0), 'gift-open': ('uzum-ruzgari-hediye-kutusu', 0),
        'gift-bag': ('saf-enerji-hediye-paketi', 1), 'gift-xmas': ('on-siparis-lezzet-harmani-hediye-kutusu-10-adet', 1),
        'gift-ribbon': ('on-siparis-lezzet-harmani-hediye-kutusu-10-adet', 3), 'eksi-tray': ('kokulu-uzum-koruk-eksisi-250-ml', 0),
        'eksi-ice': ('kokulu-uzum-koruk-eksisi-250-ml', 1), 'mor-glass': ('100-kokulu-uzum-suyu-minikler-250-ml', 2),
    }
    out = {}
    for k, (slug, i) in picks.items():
        im = photo(slug, i)
        if im is None:
            print('eksik görsel', k, slug, i)
            continue
        im.thumbnail((1400, 1400), Image.LANCZOS)
        im.save(d / f'{k}.webp', 'WEBP', quality=80, method=6)
        out[k] = f'img/site/{k}.webp'
    return out


def build_items():
    src = load_src()
    items = []
    for (pid, slug, name, cat, p3d, col, short, tags, order) in CATALOG:
        s = src[slug]
        photos = []
        for k in order:
            im = photo(slug, k)
            if im is None:
                continue
            big, small = save_photo(im, f'{pid}-{len(photos)}')
            photos.append(dict(b=big, s=small))
        it = dict(id=pid, name=name, cat=cat, col=col, short=short, tags=tags,
                  price=round(s['disc'] or s['price'], 2), old=s['price'] if s['disc'] and s['disc'] < s['price'] else None,
                  desc=LONG.get(pid) or clean_desc(s['desc']), photos=photos, p3d=p3d,
                  still=f'img/p/{pid}-3d.webp' if p3d else None)
        items.append(it)
    return items


def write_data(items):
    data = dict(items=items, cats=[dict(id=a, name=b) for a, b in CATS], tags=TAGS, p3d={k: dict(v, id=k) for k, v in P3D.items()})
    (ROOT / 'js' / 'data.js').write_text('window.NATUVA_DATA=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    (ROOT / 'tools' / 'catalog.json').write_text(json.dumps(data, ensure_ascii=False, indent=1))


def main():
    (ROOT / 'img' / 'p').mkdir(parents=True, exist_ok=True)
    site = site_assets()
    items = build_items()
    write_data(items)
    print(len(items), 'ürün;', sum(1 for i in items if i['p3d']), '3D;', len(site), 'bölüm görseli')


if __name__ == '__main__':
    main()
