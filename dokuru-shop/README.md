# Dokuru: tam ekran 3D mağaza sitesi (tasarım önizlemesi)

Bu site Freshbak tasarımıyla, `../sablon` şablonundan kuruldu. Markaya özgü bilgiler `tools/marka.py`'de.

- **Ürünler:** Dokuru Original serisinden 15 meyve cipsi. Hepsi 3D kap olarak gösterilir.
  - Çeşitler: çilek, yaban mersini, böğürtlen, mango, portakal, elma, cennet hurması, mor ejder, beyaz ejder,
    ananas, muz, incir, kayısı, şeftali, kavun.
  - Stokta olmayanlar dokuru.tr'deki gibi "tükendi" görünür.
- **Açılış sahnesi:** nane yeşili stüdyo, havada uçuşan freeze dry meyveler; beş kap beyaz kaidelerin üzerinde, ortada çilek. Sahne bu site için üretildi (yapay zekâ görseli), geniş ekranda kenarlar aynalanarak tamamlanır.
- **Slaytlar:** Yakından, Kabı çevir, Freeze dry, Her an, Tüm ürünler ve Bülten.
- **Diğer sayfalar:** Mağaza, 15 ürün sayfası, Hikayemiz ve İletişim.

## Kaynaklar (Aralık 2026)

- **dokuru.tr (ikas mağazası):** adlar, gramajlar, fiyatlar, stok durumu, "üretiminde … gram taze … kullanılmıştır"
  bilgisi ve besin değeri tabloları.
- **dokuru.com.tr İletişim:** şirket unvanı, Milas fabrika ve İstanbul ofis adresleri, telefon, e-posta.
- **kurumsal.dokuru.com.tr Hakkımızda:** "50 yıllık meyvecilik mazimiz" ve marka metni.

## Besin değerleri

- Sitede 1 kap (15/20/25/30 g) için verilir. Şablon 100 g gösterdiği için değerler kap gramajına oranlandı.
  Örnek: çilekte 15 g'da 54 kcal, 100 g'da 360 kcal.
- **Boş bırakılanlar:** üç üründe sitedeki tablo tutarsız olduğu için besin değeri boş.
  - Böğürtlen: 100 g'a çevrilince 118 g karbonhidrat çıkıyor.
  - Kayısı: kJ ile makrolar uyuşmuyor.
  - Kavun: değerler Mor Ejder'inkilerle birebir aynı.
- **Kivi eklenmedi:** yalnızca eğik açılı fotoğrafı var.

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
- `img/`: kesimler
- `hero-photo.png`: nane yeşili stüdyo sahnesi (bu site için üretildi)
- `logo.png`: logo

Demo özel paylaşım içindir. `robots.txt` bütün botları engeller ve her sayfada `noindex` var.
