# Mom's Natural Foods: tam ekran 3D mağaza sitesi (tasarım önizlemesi)

Bu site Freshbak tasarımıyla, `../sablon` şablonundan kuruldu. Markaya özgü bilgiler `tools/marka.py`'de.

- **Ürünler:** 11 ürün, hepsi 3D poşet olarak:
  - 5 granola (2'li paket, 2 × 280 g): Çilek & Chia, Kakao & Fındık, Yaban Mersini, Muz & Ceviz, Yer Fıstıklı.
  - 3 glutensiz Granola Bites (40 g): Kakao & Fındık, Yaban Mersini, Yer Fıstığı & Kakao.
  - 3 cookie: Badem & Kakao, Kakao & Ceviz, Limon & Hindistan Cevizi.
- **Açılış sahnesi:** çiftlik mutfağı sahnesi (meşe tezgâh, pencereden bahçe ışığı); beş granola meşe kaidelerin üzerinde, ortada Çilek & Chia. Sahne bu site için üretildi (yapay zekâ görseli), geniş ekranda kenarlar uzatılarak tamamlanır.
- **Slaytlar:** Yakından, Paketi çevir, Granola nasıl yapılır?, Her an, Tüm ürünler ve Bülten.
- **Diğer sayfalar:** Mağaza (Granola, Bites, Cookie filtreleri), 11 ürün sayfası, Hikayemiz ve İletişim.

## Kaynaklar (Aralık 2026)

- **momsnaturalfoods.com.tr ürün sayfaları (ikas):**
  - Ürün adları, gramajlar, fiyatlar ve indirim öncesi fiyatlar.
  - İçindekiler ve alerjen uyarıları.
  - Besin değeri tabloları (100 g, ürün görsellerindeki tablodan okundu). Yer Fıstıklı Granola, Yer Fıstığı
    Bites ve Kakao & Ceviz Cookie için tablo bulunamadı; bu ürünlerde tablo boş bırakıldı.
- **Hikayemiz sayfası:** 2011'de başlayan hikâye, kızının doğumu (2012), kendi atölyesi (2015).
- **Künye:** Minimal Gıda Sanayi ve Ticaret A.Ş., Gebze / Kocaeli; telefon, e-posta, Instagram ve YouTube.

## Görseller

- Ürün fotoğrafları beyaz zeminde. `tools/prep.py` poşetleri beyazdan uzaklık eşiğiyle keser (`white_cut`);
  kraft poşette rembg yazı bandını tek başına bıraktığı için kullanılmadı.
- Granola görselleri "2'li paket" fotoğrafı; öndeki poşet `FRONT_2LI` kutusuyla kırpılır, "2 PAKET" rozeti dışarıda kalır.
- Logo gri olduğu için yeşil sahnede okunsun diye krem bir kapsülün içine kondu (`EXTRA_CSS`).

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

- `raw/`: momsnaturalfoods.com.tr ürün görselleri (`<ürün adresi>__<sıra>`).
- `img/`: `tools/prep.py` çıktıları.
- `hero-photo.png`: çiftlik mutfağı sahnesi; `logo.png`: Mom's logosu.

Demo özel paylaşım içindir. `robots.txt` bütün botları engeller ve her sayfada `noindex` var.
