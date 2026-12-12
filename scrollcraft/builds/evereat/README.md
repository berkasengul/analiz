# Ever Eat · demo site

Tam ekran slaytlı tek sayfa (Frovia / Drynex sitelerindeki gibi): her tekerlek / kaydırma / ok tuşu bir bölüm ilerletir. 8 bölüm: açılış, Daily, freeze dry, Premium, her an, besin değerleri, kutunuz, iletişim.
Açılış sahnesi müşterinin gönderdiği orman görseli (asılı 5 ceviz platform); ürünler görsel koordinatlarında platformların üst yüzeyine oturtulur, temas gölgesi, fareyle 3D eğilme ve odak dışı ön plan meyvesiyle. Telefonda seçili platform ortaya kayar (sola/sağa kaydırınca ürün değişir).

Çalıştırma: herhangi bir statik sunucu, ör. `python3 -m http.server` (klasör kökünde). `tools/build.py` index.html'i `tools/template.html` ve ürün verisinden yeniden üretir; `tools/stage.py` sahne görsellerini hazırlar.

## Dosyalar
- `index.html`, `site.css`, `site.js`: sayfa ve imza hareketi (meyve kutusu).
- `fp.js`: tam ekran bölüm motoru (önceki sitelerdekiyle aynı).
- `assets/stage`: orman görseli ve platformdaki 5 ürünün kenar halesi temizlenmiş kesimleri.
- `assets/obj`: Evereat ürün fotoğraflarından beyaz zemini temizlenmiş kesimler.
- `assets/fruit`: Evereat tema görsellerindeki meyvelerin kesimleri. Yaban mersini, mersin tenekesi fotoğrafından kırpıldı.
- `BRIEF.md`: yolculuk, duygu eğrisi, gramer seçimi, skor tablosu.

## Kaynaklar (hepsi evereat.com)
Fiyatlar, gramajlar, karışım içerikleri, 500 TL ücretsiz kargo, ilk alışverişe %10, 2 iş günü kargo, SSS beyanları (vegan, glutensiz, şeker/tatlandırıcı/koruyucu/renklendirici ilavesiz), çilek besin tablosu (100 g), iletişim bilgileri.
Dondurarak kurutmanın genel anlatımı (donma, buzun düşük basınçta buhara dönmesi) markaya özgü rakam içermez.

## Kutu
"Kutuya ekle" yalnızca bu sayfada, tarayıcının localStorage'ında tutulur. Gerçek sepete aktarılmaz; "Kutuyu evereat.com'da tamamla" mağazanın ana sayfasını açar.

## Evereat sitesinde fark edilenler (görüşmede söylenebilir)
- Çilek besin tablosunda "1 paket (20 g)" sütunundaki değerler aslında 15 g'a karşılık geliyor (ör. 357 kcal/100 g → 20 g = 71 kcal olmalı, tabloda 54).
- Daily dut poşetinde "MULLBERRY" yazım hatası var.
- Ürün açıklamaları boş.

## Not
Demo özel paylaşım içindir: `robots.txt` tüm botları engeller, sayfada `noindex` var.
