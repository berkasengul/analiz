# Antalya Reçelcisi: tam ekran 3D mağaza sitesi (tasarım önizlemesi)

Bu site Freshbak tasarımıyla, `../sablon` şablonundan kuruldu. Markaya özgü bilgiler `tools/marka.py`'de.

- **Ürünler:** Gurme Serisi'nden 18 reçel, hepsi 3D cam kavanoz (bezli kapak):
  - Meyve: çilek, vişne, karadut, kayısı, ahududu, böğürtlen, yaban mersini, nar, şeftali, sarı kiraz, ayva.
  - Yöresel: gül, bergamot kabuğu, kamkat, yeşil incir, patlıcan tatlısı.
  - Gurme: acı biberli çilek, süt reçeli.
- **Açılış sahnesi:** turunç ağaçlı Akdeniz terası; beş kavanoz mermer kaidelerin üzerinde, ortada çilek reçeli. Başlık beyaz, gölgeli. Sahne bu site için üretildi (yapay zekâ görseli), geniş ekranda kenarlar aynalanarak tamamlanır.
- **Slaytlar:** Yakından, Kavanozu çevir, Reçel nasıl pişer?, Sofrada, Tüm reçeller ve Bülten.
- **Diğer sayfalar:** Mağaza (Meyve, Yöresel, Gurme), 18 ürün sayfası, Hakkımızda ve İletişim.

## Kaynaklar (Aralık 2026)

- **antalyarecelcisi.com Gurme Serisi ürün sayfaları:** adlar, fiyatlar (KDV dahil), içindekiler, meyve oranı, 100 g besin
  değerleri, alerjen uyarıları, üretim yöntemi (vakumlu kazan, 60 °C'yi aşmayan ısı).
  - Sitedeki tablolarda lif değeri yok; o satır boş.
  - Turunç Kabuğu (tablosunda tuz 3 g) ve Zeytin (kJ ile kcal uyuşmuyor) reçelleri tablolar tutarsız olduğu için eklenmedi.
- **İletişim sayfası:** ANSU Gıda, Kepez adresi, telefonlar, e-posta. Sosyal hesaplar sitenin alt kısmından.

## Görseller

- Ürün görselleri 1080×1080 infografik. `tools/prep.py` soldaki kavanozu kırpar.
- Kapaktaki beyaz bez beyaz zemine karıştığı ve boyundaki ip ile nazar boncuğu yana sarktığı için silüet geometrik
  çıkarılır: gövde genişliğinde, köşeleri yuvarlatılmış bir dikdörtgen (kavanozlar düz silindir).
- Logo beyaz zemin için tasarlandığından beyaz bir kapsülün içinde durur (`EXTRA_CSS`).

## Üretim

```bash
python3 tools/prep.py
```

```bash
python3 tools/build.py
```

```bash
node tools/render3d.js
```

```bash
python3 -m http.server 8765
```

Sunucu açıkken ikinci bir terminalde:

```bash
node tools/poster.js
```

Kaynak görseller `tools/.cache/src` altında durur ve git'e girmez (`raw/`: ürün infografikleri, `img/`: prep çıktıları,
`hero-photo.png`: turunç bahçeli teras sahnesi (bu site için üretildi), `logo.png`: logo).

Demo özel paylaşım içindir. `robots.txt` bütün botları engeller ve her sayfada `noindex` var.
