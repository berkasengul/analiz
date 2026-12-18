# Antebella: tam ekran 3D mağaza sitesi (tasarım önizlemesi)

Bu site Freshbak tasarımıyla, `../sablon` şablonundan kuruldu. Markaya özgü bilgiler `tools/marka.py`'de.

- **Ürünler:** 14 ürün, hepsi gerçek 3D model:
  - 3 Antep fıstığı ezmesi ve 3 Antep fıstığı kreması kavanozu.
  - Kaju, badem, fındık ve kakaolu fındık kreması.
  - Bomba ve Süper Mix çift renkli kavanozlar.
  - 320 g ve 700 g fıstıklı sos şişeleri. 700 g mağazada tükendiği için "tükendi" görünür.
  - Kavanoz ve şişe modeli fotoğraftaki silüetten çıkarılıyor.
- **Açılış sahnesi:** yeşil zeminde beş kütük kaide. Kaidelerde fıstıklı sos, fıstık kreması, fıstık
  ezmesi, kakaolu fındık kreması ve kaju kreması duruyor. Karusel oklarla, kaydırmayla ya da ürüne
  tıklayarak döner.
- **Slaytlar:** Yakından, Kavanozu çevir, Antep fıstığı, Gün boyu, Tüm ürünler ve Bülten.
- **Diğer sayfalar:**
  - Mağaza. Filtreler: Ezmeler, Kremalar, Kuruyemiş, Mix & sos.
  - 14 ürün sayfası.
  - Fıstığın hikayesi ve İletişim.

## Kaynaklar (Aralık 2026)

- **antepsanshop.com ürün sayfaları:**
  - Ürün adları, gramajlar ve fiyatlar (KDV dahil). İndirimli ürünlerde eski fiyat da var.
  - Stok durumu.
  - Ürün açıklamaları.
  - Besin değeri tabloları (100 g). Bomba'nın sayfasında tablo olmadığı için o üründe tablo yok.
  - Sos sayfalarında kJ değeri kcal ile tutmuyor, o yüzden yalnızca kcal yazıldı.
- **Ürün infografikleri:** içindekiler ve içerik oranları (%70 fıstık, %50 kaju…).
- **antebella.com.tr:** logo ve sloganlar ("Dolu dolu fıstık, dolu dolu mutluluk", "Gün boyu lezzet, gün
  boyu mutluluk").
- **Mağaza künyesi:** adres, telefon, e-posta ve WhatsApp. Instagram hesabı da eklendi.

Ücretsiz kargo eşiği mağazadaki gibi 750 TL. Sepette kargo çubuğu bunu gösterir.

## Görseller

- Ürün fotoğrafları beyaz stüdyo zemininde çekilmiş. `tools/prep.py` ön ve arka yüzü zeminden ayırır
  (rembg).
- Fotoğrafların üstüne basılmış iki rozet var:
  - "Aflatoksin" etiketi kavanozdan ayrı durur, kesimde düşer.
  - Kapağa taşan yıldız rozetin yerine kapağın simetrik yarısı konur.
- Galeri görselleri özgün fotoğraflardır.
- Sahne `tools/scene.py` ile üretilir:
  - Taban, şablonun kütük kaideli yeşil sahnesidir.
  - Öndeki meyveler silindi.
  - Yerlerine Antebella Fıstık Ezmesi infografiğinden kesilmiş Antep fıstıkları kondu.

## Üretim

```bash
python3 tools/prep.py
```

```bash
python3 tools/scene.py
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

- `raw/`: antepsanshop.com ürün görselleri (`<ürün adresi>__<sıra>`).
- `scene/`: sahne için fıstık görseli.
- `freshbak-stage.png`: şablon sahnesi.
- `logo.png`: logo (antebella.com.tr'deki SVG, krem zemin üstüne).

Demo özel paylaşım içindir. `robots.txt` bütün botları engeller ve her sayfada `noindex` var.
