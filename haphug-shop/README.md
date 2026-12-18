# HapHug: tam ekran 3D mağaza sitesi (tasarım önizlemesi)

Bu site Freshbak tasarımıyla, `../sablon` şablonundan kuruldu. Markaya özgü bilgiler `tools/marka.py`'de.

- **Ürünler:** haphug.com.tr'deki 16 tekli paket (15 meyve, 1 sebze). Hepsi 3D poşet olarak gösterilir.
  - Meyveler: çilek, bütün çilek, yaban mersini, frambuaz, böğürtlen, mango, ananas, ejder meyvesi, portakal, elma,
    muz, incir, kayısı, şeftali, Trabzon hurması.
  - Sebze: bezelye & mısır.
  - Fiyatlar ve stok durumu haphug.com.tr'deki gibi (hepsi stokta).
- **Renkler:** şablonun yeşilleri HapHug logosunun turkuaz tonuna çevrildi (`RECOLOR`).
- **Açılış sahnesi:** şimdilik şablonun orman sahnesi; beş poşet kütük kaidelerin üzerinde, ortada çilek.
  HapHug'a özel bir sahne üretilince `tools/.cache/src/hero-photo.png` değiştirilip kaide ölçüleri (`PODIUM`) güncellenecek.
- **Slaytlar:** Yakından, Paketi çevir, Freeze dry, Her an, Tüm ürünler ve Bülten.
- **Diğer sayfalar:** Mağaza, 16 ürün sayfası, Hikayemiz ve İletişim.

## Kaynaklar (Aralık 2026)

- **haphug.com.tr ürün sayfaları:** adlar, gramajlar, fiyatlar, stok durumu, besin değeri tabloları (ürün görsellerinde).
- **Paketlerin üzerindeki yazı:** "Made from … grams of …" (kaç gram taze meyveden yapıldığı).
- **İletişim sayfası:** WhatsApp hattı, e-posta, merkez ofis adresi.
- **Mesafeli Satış Sözleşmesi:** satıcı unvanı (İnerji Mühendislik Ltd. Şti.).

## Besin değerleri

- Tablolardaki 100 g sütunundan alındı. Tabloda tuz satırı olmayan ürünlerde tuz gösterilmez.
- **Boş bırakılanlar:**
  - Mango: 100 g'da 100 g karbonhidrat, üstüne yağ ve protein; toplam 100 g'ı aşıyor.
  - Trabzon Hurması: 100 g'da 105 g karbonhidrat.
  - Şeftali, Ejder Meyvesi ve Bütün Çilek: sayfada tablo yok.
- Sağlık iddiası içeren ifadeler (vitamin deposu, besin değerinin korunması gibi) siteye alınmadı.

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
- `raw/`: ürün fotoğrafları
- `img/`: poşet kesimleri (`prep.py`; poşetin çevresinde uçuşan meyve parçaları ayıklanır)
- `hero-photo.png`: açılış sahnesi
- `logo.png`: logo

Demo özel paylaşım içindir. `robots.txt` bütün botları engeller ve her sayfada `noindex` var.
