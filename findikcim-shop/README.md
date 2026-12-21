# Fındıkcım: tam ekran 3D mağaza sitesi (tasarım önizlemesi)

Bu site Freshbak tasarımıyla, `../sablon` şablonundan kuruldu. Markaya özgü bilgiler `tools/marka.py`'de.

- **Ürünler:** 18 ürün, hepsi gerçek 3D model:
  - 9 fındık ezmesi kavanozu. Kavanoz modeli fotoğraftaki silüetten çıkarılıyor; kumaş kapaklı kavanozlar da dahil.
  - 7 fındık poşeti ve 2 krokan poşeti. Hepsi kilitli kraft poşet.
- **Açılış sahnesi:** yeşil zeminde beş kütük kaide. Kaidelerde çifte kavrulmuş iç fındık, sütlü ezme,
  şekersiz %100 ezme, kakaolu ezme ve krokan bar duruyor. Karusel oklarla, kaydırmayla ya da ürüne
  tıklayarak döner.
- **Slaytlar:** Yakından, Kavanozu çevir, Çifte kavrulmuş, Her an, Tüm ürünler ve Bülten.
- **Diğer sayfalar:** mağaza (Ezmeler / Fındık / Krokan filtresi), 18 ürün sayfası, Hikayemiz ve İletişim.

## Kaynaklar (hepsi findikcim.com.tr, Aralık 2026)

- Ürün adları, gramajlar ve fiyatlar (KDV dahil).
- Ürün açıklamaları, içerik ve fındık oranları.
- Besin değeri tabloları: sitedeki etiket görselleri, 100 g. Dokuz üründe var. Tuz birimi etikette nasıl
  yazıyorsa öyle (mg ya da g).
- Künye (adres, telefon, e-posta, WhatsApp) ve Instagram.

Sitede ücretsiz kargo eşiği yazmıyor. Bu yüzden sepette kargo çubuğu gösterilmiyor.

## Görseller

- Ürün fotoğrafları düz renkli stüdyo zemininde çekilmiş. `tools/prep.py` ön ve varsa arka yüzü zeminden
  ayırır (rembg). Galeri görselleri özgün fotoğraflardır.
- Sahne `tools/scene.py` ile üretilir:
  - Taban, şablonun kütük kaideli yeşil sahnesidir.
  - Öndeki çilek, ahududu ve yaban mersinleri silindi.
  - Yerlerine Fındıkcım'ın "Kabuklu Dökme Fındık" fotoğrafından kesilmiş kabuklu fındıklar ve
    "Çifte Kavrulmuş Fındık 20 g" fotoğrafından kesilmiş fındık yaprakları kondu.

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

- `raw/`: findikcim.com.tr ürün görselleri (`<ürün adresi>__<sıra>`).
- `scene/`: sahne için fındık ve yaprak fotoğrafları.
- `freshbak-stage.png`: şablon sahnesi.
- `logo.png`: logo.

Demo özel paylaşım içindir. `robots.txt` bütün botları engeller ve her sayfada `noindex` var.
