# Mixmey: tam ekran 3D mağaza sitesi (tasarım önizlemesi)

Bu site Freshbak tasarımıyla, `../sablon` şablonundan kuruldu. Markaya özgü bilgiler `tools/marka.py`'de.

- **Ürünler:** 14 ürün, hepsi 3D paket olarak:
  - 7 klasik meyve bar (elma + yaban mersini, ahududu, böğürtlen, çilek, erik, vişne, şeftali), 24'lü paket.
  - 4 tropik meyve bar (elma + ananas, incir, muz, mango), 24'lü paket.
  - 3 Jelimey (klasik, ekşi, tropik), 35 g tek paket.
- **Açılış sahnesi:** elma bahçesi sahnesi; beş bar pastel kaidelerin üzerinde, ortada Çilek + Elma. Sahne bu site için üretildi (yapay zekâ görseli), geniş ekranda kenarlar aynalanarak tamamlanır.
- **Slaytlar:** Yakından, İçinde ne var?, Meyve bar nasıl yapılır?, Her an, Tüm ürünler ve Bülten.
- **Diğer sayfalar:** Mağaza (Klasik, Tropik, Jelimey filtreleri), 14 ürün sayfası, Hakkımızda ve İletişim.

## Kaynaklar (Aralık 2026)

- **mixmey.com ürün sayfaları:** adlar, satış birimi ve fiyatlar (24'lü bar paketi 957,60 TL, Jelimey 60 TL),
  içindekiler, alerjen uyarıları ve 100 g besin değeri tabloları. Sitedeki "%35 indirim" kampanyası fiyatlara
  yansıtılmadı.
- **Hakkımızda:** AR-GE hikâyesi, İlbak Holding, etik ilkeler.
- **İletişim:** genel merkez (Beşiktaş), fabrika (Ereğli / Konya), telefon, e-posta, Instagram, YouTube.
- Eski görseli düşük çözünürlüklü olduğu için Elma + Hurma bar eklenmedi.

## Görseller

- Ürün görselleri sitede zaten şeffaf zeminli. `tools/prep.py` paket kenarına kırpar ve küçültür.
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

Kaynak görseller `tools/.cache/src` altında durur ve git'e girmez (`raw/`: mixmey.com ürün görselleri, `img/`:
prep çıktıları, `hero-photo.png`: elma bahçesi sahnesi (bu site için üretildi), `logo.png`: Mixmey logosu).

Demo özel paylaşım içindir. `robots.txt` bütün botları engeller ve her sayfada `noindex` var.
