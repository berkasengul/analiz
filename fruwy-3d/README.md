# Fruwy — Anasayfa v2 (sade anasayfa + 3D ürün vitrini)

fruwy.com'un mevcut sayfa düzeni korunarak yeniden tasarlanan anasayfa. Anasayfa sade tutuldu; 3D etkileşim ve geçişler **Ürünlerimizi Keşfedin** bölümünde.

## Nasıl açılır?
`index.html` dosyasına çift tıklayın. Kurulum gerekmez, internetsiz de çalışır (Google Fonts yoksa sistem yazı tipi kullanılır). Yayına almak için klasörün tamamını hostinge yükleyin.

## Sayfa düzeni (orijinal sitedeki sırayla)
1. **Hero:** "Fruwy ile Sağlıklı Atıştırmalıklar" başlığı. Altında 6 ürünün gerçek 3D paketleri yan yana duruyor. Paketler hafifçe süzülüyor; fareyle üzerine gelince öne çıkıyor, tıklayınca o ürün vitrinde açılıyor.
2. **Freeze Dry Üretim Süreci:** Fruwy'nin kendi infografiği ve 8 adımın metni.
3. **Ürünlerimizi Keşfedin (3D vitrin):**
   - Tüm Ürünler / Meyve / Sebze sekmeleri ve 16 ürünün küçük resimleri
   - Gerçek ürün görselinden 3D paket: stüdyo ışığı, parlak yansıma, zip ve yan dikiş detayları
   - Paket sürüklenerek 360° çevrilebiliyor; "Arkasını Gör" ile paketin arka yüzü görünüyor
   - Ürün değişince paket döner, **ürüne özel arka plan** yumuşakça geçer, etrafındaki birkaç freeze-dry meyve parçası da değişir
   - Net ağırlık rozeti (paket üzerinde yazan gramaj), içerik, ambalaj, özellikler, ürün sayfası bağlantısı
4. **Galeri:** fruwy.com'daki 9 ürün fotoğrafı ve "Devamını Gör" butonu.
5. **Doğallığı keşfetmeye hazır mısınız?:** sosyal medya, iletişim, kayan özellik bandı, footer.

## Ürünler (16)
Mandalina 15 g · Çilek 15 g · Şeftali 20 g · İncir 30 g · Mango 20 g · Muz 30 g · Ahududu · Böğürtlen · Elma · Kayısı · Portakal · Ananas · Ejder Meyvesi · Cennet Hurması · Muz & Çilek · Sebze Mix (son 10'u 20 g).
Açıklamalar fruwy.com ürün sayfalarından alındı. Gramajlar paket görsellerinden okundu.

## Dosyalar
- `js/products.js`: ürün verileri (isim, açıklama, gramaj, ürüne özel arka plan renkleri). Yeni ürün buradan eklenir.
- `js/pouch3d.js`: 3D paket, stüdyo ışığı ve meyve parçaları.
- `js/main.js`: sayfa, hero ve vitrin etkileşimleri.
- `js/tex/`, `js/tex-sm/`: 3D paket dokuları (büyük/küçük). İlgili ürün seçilince yükleniyor.
- `assets/img/`: küçük resimler, galeri, üretim infografiği, logolar.
- `onizleme/`: ekran görüntüleri.

## Notlar
- Ahududu, böğürtlen, elma, sebze mix, kayısı, portakal, ananas, ejder meyvesi, cennet hurması ve muz-çilek paketleri sitedeki fotoğraflardan dekupe edildi. Firmadan şeffaf arka planlı (PNG) orijinal paket dosyaları alınırsa daha da net olur.
- Paketlerin gerçek ölçüleri (cm) bilinmiyor; gelirse vitrine eklenebilir.
