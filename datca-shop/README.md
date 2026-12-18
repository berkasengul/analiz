# Datça Köy Ürünleri: tam ekran 3D mağaza sitesi (tasarım önizlemesi)

Bu site Freshbak tasarımıyla, `../sablon` şablonundan kuruldu. Markaya özgü bilgiler `tools/marka.py`'de.

- **Ürünler:** 18 ürün, hepsi 3D cam kavanoz ya da şişe olarak gösterilir.
  - Ballar (6): çam, kekik, kekik & diken, çiçek, narenciye, sırlı bal.
  - Zeytinyağı (2): Soğuk Sıkım 750 ml, Memecik 750 ml.
  - Çeşnili zeytinyağları (6), 250 ml: limon, kekik, portakal, acı biber, tatlı biber, sarımsak.
  - Reçel (4): şekersiz çilek, karadut ve vişne reçeli; keçiboynuzu özü.
- **Açılış sahnesi:** denize bakan zeytinlik; beş ürün taş kaidelerin üzerinde duruyor, ortada çam balı. Sahne bu site için üretildi (yapay zekâ görseli), geniş ekranda kenarlar aynalanarak tamamlanır.
- **Slaytlar:** Yakından, Şişeyi çevir, Nasıl sıkılır? (1949'daki taş mengeneden bugünkü soğuk sıkıma), Sofrada,
  Tüm ürünler ve Bülten.
- **Diğer sayfalar:** Mağaza, 18 ürün sayfası, Hikayemiz (1948'den bu yana) ve İletişim.

## Kaynaklar (Aralık 2026)

- **ballibadem.com (markanın ikas mağazası):** ürün adları, gramajlar, fiyatlar (Soğuk Sıkım'da indirimli fiyat) ve
  ürün açıklamaları.
  - Mağazada besin değeri ve içindekiler tablosu yok. Ürün sayfalarında bu bölümler boş kalır.
  - Sağlık iddiası içeren açıklamalar alınmadı.
- **datcakoyurunleri.com:** Hakkımızda (1948 hikayesi) ve İletişim sayfaları.
- **Kapsam dışı bırakılanlar:**
  - Keçiboynuzlu süt reçeli: fotoğrafı düz bir etiket.
  - Pekmez tenekeleri: yalnızca ortam fotoğrafı var.

## Görseller

- Ürün görselleri mağazadaki sahne fotoğraflarından `tools/prep.py` ile kesilir (rembg isnet).
- Logo, koyu sahnede okunsun diye krem bir kapsülün içinde durur (`EXTRA_CSS`).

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

Kaynak görseller `tools/.cache/src` altında durur ve git'e girmez:
- `raw/`: mağaza fotoğrafları
- `img/`: kesimler
- `hero-photo.png`: zeytinlik sahnesi (bu site için üretildi)
- `logo.png`: logo

Demo özel paylaşım içindir. `robots.txt` bütün botları engeller ve her sayfada `noindex` var.
